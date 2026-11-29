"""Executable lesson contracts for the offline digital logic workbench."""

import html
import json
import math
import re
from pathlib import Path

from .boolexpr import eval_boolean
from .review_pack.manifest import safe_relative

CELL_TOKENS = ("0", "1", "Q(t−1)", "Q′(t−1)", "X", "Z", "금지(1,1)")
LEVELS = ("0", "1", "Z")
RULE_TOKENS = (*CELL_TOKENS, "hold", "toggle")
GATE_KINDS = {
    "AND": 2, "OR": 2, "NAND": 2, "NOR": 2, "XOR": 2,
    "NOT": 1, "BUF": 1, "TRI_LOW": 2, "TRI_HIGH": 2,
}
REASONS = {
    "ok": "회로가 안정되었습니다.",
    "forbidden": "보수 출력이 같은 값이 되었습니다.",
    "short": "같은 넷의 구동기들이 0과 1을 동시에 내보냅니다.",
    "oscillation": "되먹임 회로의 값이 안정되지 않습니다.",
}


def _require(condition, field, detail):
    if not condition:
        raise ValueError(f"{field}: {detail}")


def _object(value, field):
    _require(isinstance(value, dict), field, "객체가 필요합니다.")
    return value


def _list(value, field, *, nonempty=True):
    _require(isinstance(value, list) and (value or not nonempty), field, "목록을 확인하세요.")
    return value


def _text(value, field):
    _require(isinstance(value, str) and value.strip(), field, "텍스트가 필요합니다.")
    return value


def _names(value, field, *, nonempty=True):
    names = [_text(item, field) for item in _list(value, field, nonempty=nonempty)]
    _require(len(names) == len(set(names)), field, "이름이 중복됩니다.")
    return names


def _unique_ids(items, field, *, nonempty=True):
    ids = [_text(_object(item, field).get("id"), f"{field}.id")
           for item in _list(items, field, nonempty=nonempty)]
    _require(len(ids) == len(set(ids)), field, "ID가 중복됩니다.")
    return ids


def _bit(value, field):
    _require(type(value) is int and value in (0, 1), field, "입력값은 정수 0 또는 1이어야 합니다.")
    return value


def _level(value, field, choices=LEVELS):
    if type(value) is int and value in (0, 1):
        value = str(value)
    _require(isinstance(value, str) and value in choices, field, f"허용 값은 {', '.join(choices)}입니다.")
    return value


def _values(value, field, parse):
    return {_text(k, field): parse(v, f"{field}.{k}") for k, v in _object(value, field).items()}


def _rules(rules):
    _unique_ids(rules, "rules")
    for rule in rules:
        field = f"rules.{rule['id']}"
        _values(rule.get("when"), f"{field}.when", _bit)
        _values(rule.get("when_state", {}), f"{field}.when_state",
                lambda v, f: _level(v, f, CELL_TOKENS))
        outputs = _values(rule.get("outputs"), f"{field}.outputs", lambda v, f: _level(v, f, RULE_TOKENS))
        _require(outputs, f"{field}.outputs", "출력을 지정하세요.")
        _text(rule.get("reason"), f"{field}.reason")
        if "edge" in rule:
            edge = _object(rule["edge"], f"{field}.edge")
            _text(edge.get("pin"), f"{field}.edge.pin")
            _require(edge.get("dir") in ("falling", "rising"), f"{field}.edge.dir", "엣지 방향을 확인하세요.")
        if "mark" in rule:
            _require(type(rule["mark"]) is bool, f"{field}.mark", "참/거짓 값이 필요합니다.")


def _rule_token(value, previous):
    if value == "hold":
        return previous if previous in ("0", "1", "Q′(t−1)") else "Q(t−1)"
    if value == "toggle":
        return {"0": "1", "1": "0", "Q′(t−1)": "Q(t−1)"}.get(previous, "Q′(t−1)")
    return str(value)


def _rule_at(rules, prev_state, prev_inputs, next_inputs):
    for rule in rules:
        if any(next_inputs.get(pin) != bit for pin, bit in rule["when"].items()):
            continue
        if any(prev_state.get(pin) != str(token) for pin, token in rule.get("when_state", {}).items()):
            continue
        edge = rule.get("edge")
        if edge:
            before, after = (1, 0) if edge["dir"] == "falling" else (0, 1)
            if (prev_inputs.get(edge["pin"]), next_inputs.get(edge["pin"])) != (before, after):
                continue
        outputs = {name: _rule_token(value, prev_state.get(name)) for name, value in rule["outputs"].items()}
        return rule, outputs
    raise ValueError(f"rules: 입력 {next_inputs}에 맞는 동작 규칙이 없습니다.")


def eval_rule_table_py(rules: list[dict], prev_state: dict, prev_inputs: dict, next_inputs: dict) -> dict:
    _rules(rules)
    prev_state = _values(prev_state, "prev_state", lambda v, f: _level(v, f, CELL_TOKENS))
    prev_inputs = _values(prev_inputs, "prev_inputs", _bit)
    next_inputs = _values(next_inputs, "next_inputs", _bit)
    rule, outputs = _rule_at(rules, prev_state, prev_inputs, next_inputs)
    return {"outputs": outputs, "next_state": {**prev_state, **outputs},
            "rule_id": rule["id"], "reason": rule["reason"]}


def _net_names(net):
    net = _object(net, "net")
    inputs = _names(net.get("inputs"), "net.inputs", nonempty=False)
    nets = dict.fromkeys(inputs + _names(net.get("nets", []), "net.nets", nonempty=False))
    gates = net.get("gates")
    _unique_ids(gates, "net.gates", nonempty=False)
    for gate in gates:
        field = f"net.gates.{gate['id']}"
        kind = _text(gate.get("kind"), f"{field}.kind")
        _require(kind in GATE_KINDS, f"{field}.kind", f"지원하지 않는 게이트 {kind}")
        pins = [_text(pin, f"{field}.in") for pin in _list(gate.get("in"), f"{field}.in")]
        minimum = GATE_KINDS[kind]
        _require(len(pins) == minimum if kind in ("NOT", "BUF", "TRI_LOW", "TRI_HIGH") else len(pins) >= minimum,
                 f"{field}.in", "게이트 입력 개수를 확인하세요.")
        nets.update(dict.fromkeys([*pins, _text(gate.get("out"), f"{field}.out")]))
    _pairs(net.get("complement_pairs", []), nets, "net.complement_pairs")
    return nets


def _pairs(value, nets, field):
    pairs = set()
    for item in _list(value, field, nonempty=False):
        pair = _names(item, field)
        _require(len(pair) == 2 and all(name in nets for name in pair), field, f"유효한 넷 쌍이 아닙니다. {pair}")
        key = frozenset(pair)
        _require(key not in pairs, field, f"같은 넷 쌍이 중복됩니다. {pair}")
        pairs.add(key)
    return value


def _gate_value(kind, levels):
    if kind in ("TRI_LOW", "TRI_HIGH"):
        target = "0" if kind == "TRI_LOW" else "1"
        data, enable = levels
        if enable == ("1" if target == "0" else "0"):
            return "Z"
        return data if enable == target else None
    if kind == "BUF":
        return levels[0] if levels[0] in ("0", "1") else None
    if kind in ("AND", "NAND") and "0" in levels:
        return "0" if kind == "AND" else "1"
    if kind in ("OR", "NOR") and "1" in levels:
        return "1" if kind == "OR" else "0"
    if any(level not in ("0", "1") for level in levels):
        return None
    if kind == "XOR":
        return str(levels.count("1") % 2)
    if kind == "NOT":
        return "0" if levels[0] == "1" else "1"
    # With no controlling input, AND/NAND saw all ones and OR/NOR saw all zeros.
    return "1" if kind in ("AND", "NOR") else "0"


def _unresolved_feedback(dependencies, snapshot):
    # Propagate open inputs through unknown gates before diagnosing a closed feedback loop.
    pending = set(dependencies)
    while True:
        remaining = {name for name in pending if dependencies[name] & pending
                     and all(snapshot[pin] in ("0", "1") or pin in pending for pin in dependencies[name])}
        if remaining == pending:
            return remaining
        pending = remaining


def eval_gate_net_py(
    net: dict,
    wires: list[list[str]],
    inputs: dict[str, int],
    prev_state: dict[str, int] | None = None,
    *,
    max_iters: int = 8,
    unknown_level: str | None = "Z",
) -> dict:
    """Resolve driver levels synchronously. Seeds are initial estimates, never drivers."""
    names = _net_names(net)
    fixed_wires = _pairs(net.get("wires", []), names, "net.wires")
    _pairs(wires, names, "wires")
    pins = _values(inputs, "inputs", _bit)
    _require(pins.keys() == set(net["inputs"]), "inputs", f"입력 핀은 {net['inputs']}입니다.")
    seeds = _values({} if prev_state is None else prev_state, "prev_state", _level)
    _require(seeds.keys() <= names.keys(), "prev_state", "등록된 넷의 초기값을 지정하세요.")
    _require(type(max_iters) is int and max_iters > 0, "max_iters", "양의 정수가 필요합니다.")

    parents = dict(zip(names, names))

    def root(name):
        while parents[name] != name:
            name = parents[name]
        return name

    for source, target in [*fixed_wires, *wires]:
        parents[root(target)] = root(source)
    groups = {name: root(name) for name in names}
    constants = {}
    for name, value in pins.items():
        constants.setdefault(groups[name], set()).add(str(value))
    guesses = {}
    for name, value in seeds.items():
        guesses.setdefault(groups[name], set()).add(value)
    gates = [(gate["kind"], [groups[name] for name in gate["in"]], groups[gate["out"]])
             for gate in net["gates"]]
    driven = {output for _, _, output in gates}
    snapshot = {}
    for group in dict.fromkeys(groups.values()):
        values = constants.get(group, guesses.get(group, set()))
        snapshot[group] = next(iter(values)) if len(values) == 1 else (None if group in driven else "Z")

    def result(status, conflicts=()):
        return {
            "status": status,
            "nets": {name: snapshot[group] if snapshot[group] is not None else unknown_level
                     for name, group in groups.items()},
            "conflict_nets": list(conflicts),
            "reason": REASONS[status],
        }

    def settled_result():
        forbidden = list(dict.fromkeys(name for a, b in net.get("complement_pairs", [])
                                       if snapshot[groups[a]] == snapshot[groups[b]]
                                       and snapshot[groups[a]] in ("0", "1")
                                       for name in (a, b)))
        return result("forbidden", forbidden) if forbidden else result("ok")

    def aliases(unstable):
        return [name for name, group in groups.items() if group in unstable]

    history = [snapshot]
    for _ in range(max_iters):
        drivers = {group: set(constants.get(group, ())) for group in snapshot}
        dependencies = {}
        for kind, gate_inputs, out in gates:
            level = _gate_value(kind, [snapshot[name] for name in gate_inputs])
            drivers[out].add(level)
            if level is None:
                dependencies.setdefault(out, set()).update(gate_inputs)
        clashes = {name for name, values in drivers.items() if {"0", "1"} <= values}
        resolved = {}
        for name, values in drivers.items():
            bits = values & {"0", "1"}
            resolved[name] = (None if None in values else next(iter(bits), "Z")) if name not in clashes else "Z"
        if clashes:
            snapshot = resolved
            return result("short", aliases(clashes))
        if resolved == snapshot:
            unresolved = _unresolved_feedback(dependencies, snapshot)
            if unresolved:
                return result("oscillation", aliases(unresolved))
            return settled_result()
        snapshot = resolved
        history.append(snapshot)
    # If a snapshot repeats, report all nets that changed during the last cycle.
    first = next((i for i, old in enumerate(history[:-1]) if old == snapshot), None)
    cycle = history[first:-1] if first is not None else history[-2:-1]
    unstable = {group for old in cycle for group in snapshot if old[group] != snapshot[group]}
    if first is not None:
        # Attribute a known/unknown cycle to an open connection only if it reaches that net.
        open_groups = snapshot.keys() - driven - constants.keys()
        uncertain = [(pins, out) for _, pins, out in gates if any(frame[out] is None for frame in cycle)]
        while True:
            downstream = {out for pins, out in uncertain if open_groups.intersection(pins)}
            if downstream <= open_groups:
                break
            open_groups.update(downstream)
        inferred = {}
        for group in unstable.copy():
            readings = {old[group] for old in cycle} - {None}
            if len(readings) != 1:
                continue
            if group in open_groups:
                snapshot[group] = None
                unstable.remove(group)
            elif readings == guesses.get(group):
                inferred[group] = next(iter(readings))
        if open_groups and unstable and inferred.keys() == unstable:
            # Confirm one inferred fixed point directly against the gate equations.
            candidate = {**snapshot, **inferred}
            if all((candidate[out] is not None or out in open_groups)
                   and _gate_value(kind, [candidate[pin] for pin in pins]) == candidate[out]
                   for kind, pins, out in gates):
                snapshot = candidate
                return settled_result()
    return result("oscillation", aliases(unstable)) if unstable else result("ok")


def _check_model(model, field):
    model = _object(model, field)
    kind = model.get("kind")
    try:
        if kind == "rule-table":
            _rules(model.get("rules"))
        elif kind == "boolean":
            expressions = _values(model.get("expressions"), "expressions", _text)
            _require(expressions, "expressions", "출력식을 지정하세요.")
        elif kind == "gate-net":
            _pairs(model.get("wires", []), _net_names(model.get("net")), "wires")
        else:
            raise ValueError("지원하는 평가기 kind를 지정하세요.")
    except ValueError as exc:
        raise ValueError(f"{field}: {exc}") from exc
    return model


def _initial(config, defaults=None):
    state = _values(config.get("initial_state", {}), "initial_state", lambda v, f: _level(v, f, CELL_TOKENS))
    pins = _values(config.get("initial_inputs", {}), "initial_inputs", _bit)
    return {**(defaults or {}), **state}, pins


def _evaluate(model, state, before, inputs):
    if model["kind"] == "rule-table":
        rule, outputs = _rule_at(model["rules"], state, before, inputs)
        return outputs, {**state, **outputs}, rule
    if model["kind"] == "boolean":
        outputs = {name: str(eval_boolean(expression, inputs))
                   for name, expression in model["expressions"].items()}
    else:
        result = eval_gate_net_py(model["net"], model.get("wires", []), inputs, state)
        _require(result["status"] in ("ok", "forbidden"), "gate-net", result["reason"])
        outputs = result["nets"]
    return outputs, outputs, {}


def _expect(actual, expected, field):
    _require(actual == expected, field, f"평가기 결과 {actual!r}, 원고 정답 {expected!r}")


def _validate_display(display, columns, inputs, previous, field):
    for name, label in _object(display, field).items():
        cell = f"{field}.{name}"
        _require(name in columns, cell, "표에 있는 열을 지정하세요.")
        _require(isinstance(label, str) or type(label) is int and label in (0, 1),
                 cell, "표시값은 텍스트 또는 0/1이어야 합니다.")
        if name not in inputs:
            continue
        label = str(label).strip()
        transition = re.fullmatch(r"([01])\s*→\s*([01])(?:\s*\([^()]*\))?", label)
        marker = re.fullmatch(r"([01↑↓])(?:\s*(?:\(([^()]*)\)|\[([^\[\]]*)\]|(유지|stable)))?",
                              label, re.IGNORECASE)
        before, after = previous.get(name), inputs[name]
        if transition:
            _require(tuple(map(int, transition.groups())) == (before, after),
                     cell, "표시된 전이가 실제 입력과 다릅니다.")
        elif marker:
            symbol, *notes = marker.groups()
            if symbol in ("↑", "↓"):
                edge = (0, 1) if symbol == "↑" else (1, 0)
                _require(edge == (before, after), cell, "표시된 엣지가 실제 입력과 다릅니다.")
            else:
                _require(int(symbol) == after, cell, "표시된 논리값이 실제 입력과 다릅니다.")
                note = next((note.strip().casefold() for note in notes if note), "")
                if note in ("유지", "stable"):
                    _require(before == after, cell, "유지 표시에 해당하는 직전 입력값이 필요합니다.")


def _validate_table(phase):
    model = _check_model(phase.get("evaluator"), "evaluator")
    cols = set(_names(phase.get("columns"), "columns"))
    editable = _names(phase.get("editable_cols"), "editable_cols")
    _require(set(editable) <= cols, "editable_cols", "columns에서 편집할 열을 지정하세요.")
    allowed = _names(phase.get("allowed_tokens", list(CELL_TOKENS)), "allowed_tokens")
    _require(set(allowed) <= set(CELL_TOKENS), "allowed_tokens", "등록된 표 토큰을 지정하세요.")
    state, previous = _initial(phase)
    for i, row in enumerate(_list(phase.get("rows"), "rows")):
        field = f"rows[{i}]"
        row = _object(row, field)
        inputs = _values(row.get("inputs"), f"{field}.inputs", _bit)
        state = {**state, **_values(row.get("prev", {}), f"{field}.prev", lambda v, f: _level(v, f, CELL_TOKENS))}
        before = {**previous, **_values(row.get("prev_inputs", {}), f"{field}.prev_inputs", _bit)}
        if "display" in row:
            _validate_display(row["display"], cols, inputs, before, f"{field}.display")
        expected = _values(row.get("expected"), f"{field}.expected", lambda v, f: _level(v, f, CELL_TOKENS))
        _require(set(editable) == expected.keys(), f"{field}.expected", "편집 칸 전부의 정답이 필요합니다.")
        for col, token in expected.items():
            _require(token in allowed, f"{field}.expected.{col}", f"{token} 토큰을 allowed_tokens에 추가하세요.")
        try:
            outputs, state, _ = _evaluate(model, state, before, inputs)
        except ValueError as exc:
            raise ValueError(f"{field}: {exc}") from exc
        for name in editable:
            _expect(outputs.get(name), expected[name], f"{field}.expected.{name}")
        previous = inputs


def _wave_levels(levels, size, field, parse):
    levels = _list(levels, field)
    _require(len(levels) == size, field, f"{size}개 구간의 값이 필요합니다.")
    return [parse(level, f"{field}[{i}]") for i, level in enumerate(levels)]


def _validate_wave(phase):
    slots = phase.get("slots")
    _require(type(slots) is int and slots > 0, "slots", "구간 개수는 양의 정수여야 합니다.")
    rows = _list(phase.get("inputs"), "inputs")
    input_names = _names([_object(row, "inputs").get("name") for row in rows], "inputs.name")
    signals = {name: _wave_levels(row.get("levels"), slots, f"inputs.{name}.levels", _bit)
               for name, row in zip(input_names, rows)}
    if "outputs" in phase:
        outputs = _list(phase["outputs"], "outputs")
        expected = _object(phase.get("expected_segments"), "expected_segments")
    else:
        outputs = [{"name": phase.get("output_name"), "initial_level": phase.get("initial_level")}]
        expected = {_text(phase.get("output_name"), "output_name"): phase.get("expected_segments")}
    output_names = _names([_object(row, "outputs").get("name") for row in outputs], "outputs.name")
    _require(expected.keys() == set(output_names), "expected_segments", "모든 출력 채널의 파형이 필요합니다.")
    initial = {name: _level(row.get("initial_level"), f"outputs.{name}.initial_level")
               for name, row in zip(output_names, outputs)}
    markers = _list(phase.get("expected_markers"), "expected_markers", nonempty=False)
    _require(all(type(slot) is int and 0 <= slot < slots for slot in markers)
             and len(markers) == len(set(markers)), "expected_markers", "중복 없는 구간 번호를 지정하세요.")
    _require(("evaluator" in phase) != ("evaluators" in phase),
             "evaluator", "공통 평가기 또는 채널별 평가기 하나를 지정하세요.")
    models = _object(phase["evaluators"], "evaluators") if "evaluators" in phase else {
        name: phase["evaluator"] for name in output_names
    }
    _require(models.keys() == set(output_names), "evaluators", "모든 출력 채널의 평가기가 필요합니다.")
    frames = [dict(zip(signals, levels)) for levels in zip(*signals.values())]
    allow_z = phase.get("allow_z", False)
    _require(type(allow_z) is bool, "allow_z", "참/거짓 값이 필요합니다.")
    actual_markers = set()
    for name in output_names:
        field = f"expected_segments.{name}"
        levels = _wave_levels(expected[name], slots, field, _level)
        _require(allow_z or "Z" not in levels, field, "Z 레벨을 그리려면 allow_z를 켜세요.")
        model = _check_model(models[name], f"evaluator.{name}")
        state, before = _initial({**phase, **model}, initial if "evaluator" in phase else {name: initial[name]})
        old_rule, old_value = None, initial[name]
        for i, inputs in enumerate(frames):
            try:
                values, state, rule = _evaluate(model, state, before, inputs)
            except ValueError as exc:
                raise ValueError(f"{field}[{i}]: {exc}") from exc
            value = values.get(name)
            _expect(value, levels[i], f"{field}[{i}]")
            if value != old_value or (rule.get("mark") and rule["id"] != old_rule):
                actual_markers.add(i)
            old_rule, old_value, before = rule.get("id"), value, inputs
    _expect(sorted(actual_markers), sorted(markers), "expected_markers")
    if "slot_reasons" in phase:
        _values(phase["slot_reasons"], "slot_reasons", _text)


def _validate_patch(phase, diagram):
    net = phase.get("net")
    names = _net_names(net)
    ports = _object(phase.get("candidate_ports"), "candidate_ports")
    sources = set(_names(ports.get("sources"), "candidate_ports.sources"))
    targets = set(_names(ports.get("targets"), "candidate_ports.targets"))
    _require(sources | targets <= names.keys() and not sources & targets,
             "candidate_ports", "등록된 넷을 출발 또는 도착 단자로 지정하세요.")
    _, ports_in_diagram = _diagram_ids(diagram)
    missing = sorted((sources | targets) - set(ports_in_diagram))
    _require(not missing, "candidate_ports", f"다이어그램에 대응 포트가 없습니다. {', '.join(missing)}")
    wires = _pairs(phase.get("expected_wires"), names, "expected_wires")
    _require(all(a in sources and b in targets for a, b in wires), "expected_wires", "출발·도착 단자를 확인하세요.")
    for i, vector in enumerate(_list(phase.get("testbench"), "testbench")):
        field = f"testbench[{i}]"
        vector = _object(vector, field)
        expected = _values(vector.get("expected"), f"{field}.expected", _level)
        _require(expected and expected.keys() <= names.keys(), f"{field}.expected", "관측할 출력 넷을 지정하세요.")
        if "fail_hint" in vector:
            _text(vector["fail_hint"], f"{field}.fail_hint")
        try:
            result = eval_gate_net_py(net, wires, vector.get("inputs"), vector.get("prev", {}), unknown_level=None)
        except ValueError as exc:
            raise ValueError(f"{field}: {exc}") from exc
        _require(result["status"] == "ok", field, result["reason"])
        for name, level in expected.items():
            _expect(result["nets"].get(name), level, f"{field}.expected.{name}")


def _answer(options, index, field):
    values = [_text(option, f"{field}.options") for option in _list(options, f"{field}.options")]
    _require(type(index) is int and 0 <= index < len(values), f"{field}.answer", "정답 보기 번호를 확인하세요.")
    return index


def _twin_signal_names(names, field):
    reserved = sorted(name for name in names if name.startswith(("A.", "B.")))
    _require(not reserved, field, f"A.와 B. 접두사는 비교 결과 표시에 예약되어 있습니다. {', '.join(reserved)}")


def _twin_model(phase, field):
    model = _check_model(phase.get(field), field)
    output = _text(model.get("output"), f"{field}.output")
    state, inputs = _initial(model)
    names = {output, *state, *inputs}
    if model["kind"] == "boolean":
        names.update(model["expressions"])
    elif model["kind"] == "gate-net":
        names.update(_net_names(model["net"]))
    else:
        for rule in model["rules"]:
            names.update(rule["when"], rule.get("when_state", {}), rule["outputs"])
            if "edge" in rule:
                names.add(rule["edge"]["pin"])
    _twin_signal_names(names, field)
    return model, output, state, inputs


def _validate_twin(phase):
    models = [_twin_model(phase, f"model{side}") for side in ("A", "B")]
    scenarios = phase.get("scenarios")
    _unique_ids(scenarios, "scenarios")
    for scenario in scenarios:
        field = f"scenarios.{scenario['id']}"
        _text(scenario.get("label"), f"{field}.label")
        frames = [_values(inputs, f"{field}.inputs[{i}]", _bit)
                  for i, inputs in enumerate(_list(scenario.get("inputs"), f"{field}.inputs"))]
        for i, inputs in enumerate(frames):
            _twin_signal_names(inputs, f"{field}.inputs[{i}]")
        traces = []
        for side, (model, output, state, before) in zip(("A", "B"), models):
            expected = _wave_levels(scenario.get(f"expected{side}"), len(frames), f"{field}.expected{side}",
                                    lambda v, f: _level(v, f, CELL_TOKENS))
            trace = []
            for i, inputs in enumerate(frames):
                location = f"{field}.expected{side}[{i}]"
                try:
                    values, state, _ = _evaluate(model, state, before, inputs)
                except ValueError as exc:
                    raise ValueError(f"{location}: {exc}") from exc
                value = values.get(output)
                _expect(value, expected[i], location)
                trace.append(value)
                before = inputs
            traces.append(trace)
        _require(type(scenario.get("differs")) is bool, f"{field}.differs", "참/거짓 값이 필요합니다.")
        _expect(traces[0] != traces[1], scenario["differs"], f"{field}.differs")
        for name in ("hint", "stateA", "stateB"):
            if name in scenario:
                _text(scenario[name], f"{field}.{name}")
    _require(any(scenario["differs"] for scenario in scenarios), "scenarios", "두 출력이 갈라지는 경우가 필요합니다.")
    chain = _list(phase.get("chain_slots"), "chain_slots")
    _require(len(chain) == 3, "chain_slots", "인과 관계를 세 칸으로 지정하세요.")
    expected_chain = []
    for i, slot in enumerate(chain):
        field = f"chain_slots[{i}]"
        slot = _object(slot, field)
        _text(slot.get("label"), f"{field}.label")
        expected_chain.append(_answer(slot.get("options"), slot.get("answer"), field))
    if "expected_chain" in phase:
        authored = _list(phase["expected_chain"], "expected_chain")
        _require(all(type(index) is int for index in authored), "expected_chain", "보기 번호를 지정하세요.")
        _expect(expected_chain, authored, "expected_chain")


def _coordinate(value):
    return type(value) in (int, float) and math.isfinite(value)


def _wire_point(point, field, ports):
    if isinstance(point, str):
        _require(point in ports, field, f"회로에 없는 포트 {point}")
        return
    if isinstance(point, dict):
        point = [point.get("x"), point.get("y")]
    _require(isinstance(point, list) and len(point) == 2 and all(_coordinate(n) for n in point),
             field, "포트 ID 또는 유한한 (x, y) 좌표가 필요합니다.")


def _diagram_ids(diagram):
    diagram = _object(diagram, "diagram")
    for dim in ("width", "height"):
        if dim in diagram:
            _require(type(diagram[dim]) is int and diagram[dim] > 0, f"diagram.{dim}", "양의 정수가 필요합니다.")
    nodes = _unique_ids(diagram.get("nodes"), "diagram.nodes", nonempty=False)
    for node in diagram["nodes"]:
        for key in ("x", "y", "w", "h", "width", "height"):
            if key in node:
                value = node[key]
                _require(_coordinate(value) and (key in ("x", "y") or value > 0),
                         f"diagram.nodes.{node['id']}.{key}", "좌표와 양의 크기를 확인하세요.")
    ports = [port for node in diagram["nodes"] for port in _list(node.get("ports", []), "diagram.nodes.ports", nonempty=False)]
    port_ids = _unique_ids(ports, "diagram.nodes.ports", nonempty=False)
    for port in ports:
        if "side" in port:
            _require(port["side"] in ("top", "right", "bottom", "left"), f"diagram.port.{port['id']}.side", "포트 방향을 확인하세요.")
    wire_names = []
    for index, wire in enumerate(_list(diagram.get("wires"), "diagram.wires", nonempty=False)):
        field = f"diagram.wires[{index}]"
        wire = _object(wire, field)
        for key in ("id", "net"):
            if key in wire:
                wire_names.append(_text(wire[key], f"{field}.{key}"))
        if "d" in wire:
            _text(wire["d"], field + ".d")
        if "points" in wire:
            points = _list(wire["points"], field + ".points")
            _require(len(points) >= 2, field + ".points", "시작점과 끝점이 필요합니다.")
            for point in points:
                _wire_point(point, field + ".points", port_ids)
        if "from" in wire or "to" in wire:
            for key in ("from", "to"):
                _wire_point(wire.get(key), f"{field}.{key}", port_ids)
    cues = _unique_ids(diagram.get("cues"), "diagram.cues", nonempty=False)
    for cue in diagram["cues"]:
        _text(cue.get("label"), f"diagram.cues.{cue['id']}.label")
        if "target" in cue:
            _require(cue["target"] in [*nodes, *port_ids, *wire_names], f"diagram.cues.{cue['id']}.target", "단서가 연결된 노드, 포트, 신호선을 확인하세요.")
        if "hint" in cue:
            _text(cue["hint"], f"diagram.cues.{cue['id']}.hint")
    return cues, port_ids


def validate_step_solution_py(step):
    """Validate the declared answers for the ordinary exercise and its optional overlay."""
    validators = {"table-trace": _validate_table, "wave-draw": _validate_wave, "twin-diff": _validate_twin}
    label = _text(_object(step, "step").get("id"), "step.id")
    template = step.get("template")
    _require(isinstance(template, str) and (template in validators or template == "block-patch"),
             label, "등록된 단계 template를 지정하세요.")

    def validate(phase, diagram):
        if template == "block-patch":
            _validate_patch(phase, diagram)
        else:
            validators[template](phase)

    try:
        phase = _object(step.get("phase2"), "phase2")
        diagram = step.get("diagram")
        validate(phase, diagram)
        if "phase3_variant" in step:
            variant = _object(step["phase3_variant"], "phase3_variant")
            try:
                _text(variant.get("prompt"), "prompt")
                if "diagram" in variant and template != "block-patch":
                    _diagram_ids(variant["diagram"])
                validate({**phase, **variant}, variant.get("diagram", diagram))
            except ValueError as exc:
                raise ValueError(f"phase3_variant: {exc}") from exc
    except ValueError as exc:
        raise ValueError(f"{label}: {exc}") from exc


def load_lesson_v2(lesson: dict, manifest: dict) -> dict:
    lesson = _object(lesson, "lesson")
    manifest = _object(manifest, "manifest")
    _require(type(lesson.get("schema_version")) is int and lesson["schema_version"] == 2,
             "schema_version", "버전 2의 원고가 필요합니다.")
    _require(type(lesson.get("experiment")) is int and lesson["experiment"] == manifest.get("experiment"),
             "experiment", "팩과 실험 번호가 다릅니다.")
    _text(lesson.get("title"), "title")
    _text(lesson.get("link_label"), "link_label")
    topics = _unique_ids(manifest.get("topics"), "manifest.topics")
    main = _text(lesson.get("topic_id"), "topic_id")
    extras = _names(lesson.get("extra_topic_ids", []), "extra_topic_ids", nonempty=False)
    _require(main not in extras, "extra_topic_ids", f"기본 토픽 {main}이 중복됩니다.")
    for topic_id in [main, *extras]:
        _require(topic_id in topics, "topic_id", f"팩에 없는 토픽 {topic_id}")
    problems = manifest.get("problems")
    _unique_ids(problems, "manifest.problems")
    included = {p["id"] for p in problems if p.get("status") == "included"}
    targets = lesson.get("target_problems")
    _unique_ids(targets, "target_problems")
    for problem in targets:
        _require(problem["id"] in included, "target_problems", f"팩에 포함된 문항이 아닙니다. {problem['id']}")
        _text(problem.get("label"), f"target_problems.{problem['id']}.label")
    for source in _list(lesson.get("sources"), "sources"):
        source = _object(source, "sources")
        _require(safe_relative(source.get("path")), "sources.path", "저장소 안의 상대 경로를 지정하세요.")
        _text(source.get("section"), "sources.section")
    steps = lesson.get("steps")
    _unique_ids(steps, "steps")
    for step in steps:
        try:
            _text(step.get("title"), "title")
            cues, _ = _diagram_ids(step.get("diagram"))
            phase = _object(step.get("phase1"), "phase1")
            _text(phase.get("prompt"), "phase1.prompt")
            _text(phase.get("start_prompt"), "phase1.start_prompt")
            required = _names(phase.get("required_cues"), "phase1.required_cues")
            _require(len(required) <= 2 and all(cue in cues for cue in required),
                     "phase1.required_cues", "회로의 핵심 단서 1~2개를 지정하세요.")
            _answer(phase.get("start_options"), phase.get("start_answer"), "phase1.start")
        except ValueError as exc:
            raise ValueError(f"{step['id']}: {exc}") from exc
        validate_step_solution_py(step)
    return lesson


def render_v2(lesson: dict, assets_root: Path, note_name: str, explanation_name: str,
              vendor: Path, embedded_fonts_fn) -> str:
    """Inline the workbench and its local ES module dependencies for file:// use."""
    assets = assets_root / "v2"
    modules = ["engine.mjs", "diagram.mjs", "widgets.mjs", "panels.mjs", "workbench.mjs"]
    bundle = []
    for module in modules:
        source = (assets / module).read_text(encoding="utf-8-sig")
        # These source modules use top-level named imports without aliasing.
        source = re.sub(r"^import\s*\{[\w,\s]*\}\s*from\s*['\"]\./[\w.-]+['\"];?[ \t]*$", "", source, flags=re.M)
        bundle.append(re.sub(r"^export (?=(?:function|const|let|class)\s)", "", source, flags=re.M))
    links = [
        f'<a href="{html.escape(explanation_name + "#" + item["id"])}">{html.escape(item["label"])}</a>'
        for item in lesson["target_problems"]
    ]
    values = {
        "TITLE": html.escape(lesson["title"]),
        "EXPERIMENT": f'{lesson["experiment"]:02d}',
        "NOTE": html.escape(note_name + "#" + lesson["topic_id"]),
        "ORIGINS": "\n".join(f'<span id="{html.escape(origin)}" hidden></span>'
                             for origin in lesson.get("extra_topic_ids", [])),
        "LINKS": "\n".join(links),
        "FONTS": embedded_fonts_fn(vendor),
        "CSS": (assets / "workbench.css").read_text(encoding="utf-8-sig"),
        "LESSON": json.dumps(lesson, ensure_ascii=False, separators=(",", ":")).replace("<", r"\u003c"),
        "BUNDLE": "\n".join(bundle),
    }
    template = (assets / "workbench.html").read_text(encoding="utf-8-sig")
    return re.sub(r"@@([A-Z_]+)@@", lambda match: values[match[1]], template)
