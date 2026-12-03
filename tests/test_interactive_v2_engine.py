import json
import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import pytest

from scripts.lab import interactive_v2
from scripts.lab.boolexpr import eval_boolean

ROOT = Path(__file__).resolve().parents[1]
ENGINE = "./.claude/skills/logic-lab-interactive/assets/v2/engine.mjs"


def run_engine(code, *args):
    node = shutil.which("node")
    assert node is not None
    preamble = f"import * as engine from '{ENGINE}';"
    preamble += "const args = process.argv.slice(1).map(JSON.parse);"
    return json.loads(subprocess.check_output(
        [node, "--input-type=module", "-e", preamble + code, *map(json.dumps, args)],
        cwd=ROOT, encoding="utf-8",
    ))


def test_boolean_and_rule_table_match_between_python_and_node():
    rules = [
        {"id": "pr", "when": {"PR": 0, "CLR": 1}, "outputs": {"Q": "1"}, "reason": "PR=0 비동기 세트"},
        {"id": "clr", "when": {"PR": 1, "CLR": 0}, "outputs": {"Q": "0"}, "reason": "CLR=0 비동기 리셋"},
        {"id": "jk11", "when": {"PR": 1, "CLR": 1, "J": 1, "K": 1},
         "edge": {"pin": "CLK", "dir": "falling"}, "outputs": {"Q": "toggle"}, "reason": "하강 엣지 반전"},
        {"id": "hold", "when": {}, "outputs": {"Q": "hold"}, "reason": "유지"},
    ]
    cases = [
        ({"Q": "0"}, {"PR": 1, "CLR": 1, "CLK": 0, "J": 1, "K": 1}, {"PR": 0, "CLR": 1, "CLK": 1, "J": 0, "K": 1}),
        ({"Q": "1"}, {"PR": 1, "CLR": 1, "CLK": 0, "J": 1, "K": 1}, {"PR": 1, "CLR": 1, "CLK": 1, "J": 1, "K": 1}),
        ({"Q": "1"}, {"PR": 1, "CLR": 1, "CLK": 1, "J": 1, "K": 1}, {"PR": 1, "CLR": 1, "CLK": 0, "J": 1, "K": 1}),
        ({}, {"CLK": 0}, {"PR": 1, "CLR": 1, "CLK": 1, "J": 1, "K": 1}),
        ({"Q": "Q(t−1)"}, {"CLK": 1}, {"PR": 1, "CLR": 1, "CLK": 0, "J": 1, "K": 1}),
    ]
    expected = [
        ("1", "pr", "PR=0 비동기 세트"),
        ("1", "hold", "유지"),
        ("0", "jk11", "하강 엣지 반전"),
        ("Q(t−1)", "hold", "유지"),
        ("Q′(t−1)", "jk11", "하강 엣지 반전"),
    ]
    py_out = [interactive_v2.eval_rule_table_py(rules, s, pi, ni) for s, pi, ni in cases]
    assert py_out == [
        {"outputs": {"Q": q}, "next_state": {"Q": q}, "rule_id": rule, "reason": reason}
        for q, rule, reason in expected
    ]
    js_out, boolean = run_engine(
        "const [rules, cases, expressions] = args;"
        "console.log(JSON.stringify([cases.map(c => engine.evalRuleTable(rules, ...c)),"
        "expressions.map(exp => engine.evalBoolean(exp, {A:1,B:0,C:1}))]));",
        rules, cases, ["(A⊕B)'+C·A'", "A+B⊕C", "(A·C)''"],
    )
    assert boolean == [0, 1, 1]
    assert eval_boolean("(A⊕B)'+C·A'", {"A": 1, "B": 0, "C": 1}) == boolean[0]
    assert js_out == [
        {"outputs": {"Q": q}, "nextState": {"Q": q}, "ruleId": rule, "reason": reason}
        for q, rule, reason in expected
    ]


def test_gate_net_distinguishes_forbidden_short_oscillation_and_floating():
    sr_net = {
        "inputs": ["S", "R"],
        "gates": [
            {"id": "g1", "kind": "NAND", "in": ["S", "Qp"], "out": "Q"},
            {"id": "g2", "kind": "NAND", "in": ["R", "Q"], "out": "Qp"},
        ],
        "complement_pairs": [["Q", "Qp"]],
    }
    tri_net = {
        "inputs": ["I0", "I1", "EN0", "EN1"],
        "gates": [
            {"id": "t0", "kind": "TRI_LOW", "in": ["I0", "EN0"], "out": "Y0"},
            {"id": "t1", "kind": "TRI_HIGH", "in": ["I1", "EN1"], "out": "Y1"},
            {"id": "g", "kind": "BUF", "in": ["BUS"], "out": "Y"},
        ],
    }
    osc_net = {"inputs": ["EN"], "gates": [
        {"id": "g", "kind": "NAND", "in": ["EN", "Y"], "out": "Y"},
    ]}
    wires = [["Y0", "BUS"], ["Y1", "BUS"]]
    cases = [
        (sr_net, [], {"S": 0, "R": 0}, {"Q": 0, "Qp": 1}),
        (tri_net, wires, {"I0": 0, "I1": 1, "EN0": 0, "EN1": 1}),
        (osc_net, [], {"EN": 1}, {"Y": 0}),
        (osc_net, [], {"EN": 1}),
        (tri_net, wires, {"I0": 0, "I1": 1, "EN0": 1, "EN1": 0}),
        (tri_net, wires, {"I0": 1, "I1": 1, "EN0": 0, "EN1": 1}),
        (osc_net, [], {"EN": 0}),
    ]
    py_out = [interactive_v2.eval_gate_net_py(*case) for case in cases]
    assert [out["status"] for out in py_out] == ["forbidden", "short", "oscillation", "oscillation", "ok", "ok", "ok"]
    assert py_out[0]["nets"]["Q"] == py_out[0]["nets"]["Qp"] == "1"
    assert set(py_out[1]["conflict_nets"]) == {"Y0", "Y1", "BUS"}
    assert py_out[4]["nets"]["BUS"] == py_out[4]["nets"]["Y"] == "Z"
    assert py_out[5]["nets"]["BUS"] == py_out[5]["nets"]["Y"] == "1"
    assert py_out[6]["nets"]["Y"] == "1"
    js_out = run_engine("console.log(JSON.stringify(args[0].map(c => engine.evalGateNet(...c))));", cases)
    assert js_out == [
        {"status": d["status"], "nets": d["nets"], "conflictNets": d["conflict_nets"], "reason": d["reason"]}
        for d in py_out
    ]


@pytest.fixture
def base_lesson():
    manifest = {
        "experiment": 6,
        "topics": [{"id": "t-74hc76"}],
        "problems": [{"id": "q-74hc76", "status": "included"}, {"id": "q-old", "status": "excluded"}],
    }
    lesson = {
        "schema_version": 2,
        "experiment": 6,
        "topic_id": "t-74hc76",
        "title": "테스트",
        "link_label": "열기",
        "target_problems": [{"id": "q-74hc76", "label": "기출"}],
        "sources": [{"path": "보고서/실험06/체크리스트/명세.md", "section": "T3"}],
        "steps": [{
            "id": "s1",
            "title": "표",
            "template": "table-trace",
            "diagram": {"nodes": [], "wires": [], "cues": [{"id": "c1", "label": "버블"}]},
            "phase1": {
                "prompt": "단서 선택", "required_cues": ["c1"], "start_prompt": "첫 줄",
                "start_options": ["오답", "정답"], "start_answer": 1,
            },
            "phase2": {
                "evaluator": {
                    "kind": "rule-table",
                    "rules": [{"id": "pr", "when": {"PR": 0}, "outputs": {"Q": "1"}, "reason": "세트"}],
                },
                "columns": ["PR", "Q"], "editable_cols": ["Q"],
                "rows": [{"inputs": {"PR": 0}, "expected": {"Q": "1"}}],
            },
        }],
    }
    return lesson, manifest


def test_load_lesson_v2_rejects_excluded_problem_or_contradictory_answer(base_lesson):
    lesson, manifest = base_lesson
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson

    bad_prob = {**lesson, "target_problems": [{"id": "q-old", "label": "제외문항"}]}
    with pytest.raises(ValueError, match="q-old"):
        interactive_v2.load_lesson_v2(bad_prob, manifest)

    wrong_ans = deepcopy(lesson)
    wrong_ans["steps"][0]["phase2"]["rows"][0]["expected"]["Q"] = "0"
    with pytest.raises(ValueError, match="s1.*Q"):
        interactive_v2.load_lesson_v2(wrong_ans, manifest)


def test_table_grade_returns_first_counterexample_and_grades_bonus_overlay(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step["phase3_variant"] = {
        "prompt": "다시 풀기", "evaluator": {"kind": "boolean", "expressions": {"Q": "PR'"}},
        "rows": [{"inputs": {"PR": 1}, "expected": {"Q": "0"}}],
    }
    interactive_v2.load_lesson_v2(lesson, manifest)
    wrong, bonus = run_engine(
        "console.log(JSON.stringify([engine.gradeStep(args[0], {rows:[{Q:'0'}]}),"
        "engine.gradeStep(args[0], {rows:[{Q:'0'}]}, true)]));", step,
    )
    assert wrong == {
        "ok": False, "status": "incorrect", "firstMismatch": {"rowIndex": 0, "col": "Q", "expected": "1", "got": "0"},
        "reason": "세트", "highlightNets": {"PR": "0", "Q": "1"},
    }
    assert bonus["ok"] is True


def test_wave_checks_multiple_channels_and_marks_no_change_event(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    ff = {"kind": "rule-table", "rules": [
        {"id": "sample", "when": {"D": 0}, "edge": {"pin": "C", "dir": "rising"},
         "outputs": {"F": "0"}, "mark": True, "reason": "상승 시 표본 저장"},
        {"id": "hold", "when": {}, "outputs": {"F": "hold"}, "reason": "플립플롭 유지"},
    ]}
    latch = {"kind": "rule-table", "rules": [
        {"id": "pass", "when": {"C": 1, "D": 1}, "outputs": {"L": "1"}, "mark": True, "reason": "래치 통과"},
        {"id": "hold", "when": {}, "outputs": {"L": "hold"}, "reason": "래치 유지"},
    ]}
    step.update(template="wave-draw", phase2={
        "slots": 3, "inputs": [{"name": "C", "levels": [0, 1, 1]}, {"name": "D", "levels": [0, 0, 1]}],
        "outputs": [{"name": "F", "initial_level": 0}, {"name": "L", "initial_level": 0}],
        "evaluators": {"F": ff, "L": latch},
        "expected_markers": [1, 2], "expected_segments": {"F": [0, 0, 0], "L": [0, 0, 1]},
    })
    interactive_v2.load_lesson_v2(lesson, manifest)
    wrong, ok = run_engine(
        "const step = args[0]; const {expected_markers:markers, expected_segments:segments} = step.phase2;"
        "console.log(JSON.stringify([engine.gradeStep(step,{markers:[2],segments}),"
        "engine.gradeStep(step,{markers:[2,1],segments})]));", step,
    )
    assert wrong["firstMismatch"] == {"slotIndex": 1, "expected": True, "got": False}
    assert wrong["highlightNets"] == {"C": "1", "D": "0", "F": "0", "L": "0"}
    assert ok["ok"] is True

    step["phase2"]["expected_markers"] = [2]
    with pytest.raises(ValueError, match="s1.*expected_markers"):
        interactive_v2.load_lesson_v2(lesson, manifest)
    step["phase2"]["expected_markers"] = [1, 2]
    step["phase2"]["expected_segments"]["L"][-1] = 0
    with pytest.raises(ValueError, match="s1.*expected_segments.*L"):
        interactive_v2.load_lesson_v2(lesson, manifest)


def test_patch_uses_the_first_failed_vector_and_real_net_levels(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step["diagram"]["nodes"] = [{"id": "buf", "ports": [{"id": "D"}, {"id": "C"}, {"id": "I"}]}]
    step.update(template="block-patch", phase2={
        "candidate_ports": {"sources": ["D", "C"], "targets": ["I"]},
        "expected_wires": [["D", "I"]],
        "net": {"inputs": ["D", "C"], "gates": [{"id": "g", "kind": "BUF", "in": ["I"], "out": "Q"}]},
        "testbench": [
            {"inputs": {"D": 0, "C": 0}, "expected": {"Q": "0"}},
            {"inputs": {"D": 1, "C": 0}, "expected": {"Q": "1"}, "fail_hint": "D를 연결하세요."},
        ],
    })
    interactive_v2.load_lesson_v2(lesson, manifest)
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0], {wires:[['C','I']]})));", step)
    assert result["firstMismatch"] == {"vectorIndex": 1, "col": "Q", "expected": "1", "got": "0"}
    assert result["highlightNets"] == {"D": "1", "C": "0", "I": "0", "Q": "0"}
    assert result["reason"] == "D를 연결하세요."

    step["phase2"]["expected_wires"] = [["C", "I"]]
    with pytest.raises(ValueError, match="s1.*testbench.*Q"):
        interactive_v2.load_lesson_v2(lesson, manifest)


def test_twin_checks_outputs_then_validates_three_causes(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step.update(template="twin-diff", phase2={
        "modelA": {"kind": "boolean", "output": "A", "expressions": {"A": "D"}},
        "modelB": {"kind": "boolean", "output": "B", "expressions": {"B": "D·C"}},
        "scenarios": [
            {"id": "same", "label": "같음", "inputs": [{"D": 0, "C": 0}], "expectedA": [0],
             "expectedB": [0], "differs": False, "hint": "아직 같아요."},
            {"id": "split", "label": "차이", "inputs": [{"D": 0, "C": 1}, {"D": 1, "C": 0}],
             "expectedA": [0, 1], "expectedB": [0, 0], "differs": True},
        ],
        "chain_slots": [{"label": item, "options": ["예", "아니오"], "answer": 0} for item in ("입력", "경계", "결과")],
    })
    interactive_v2.load_lesson_v2(lesson, manifest)
    wrong_s, wrong_c, ok = run_engine(
        "const step = args[0]; console.log(JSON.stringify(["
        "engine.gradeStep(step,{scenarioId:'same',chain:[0,0,0]}),"
        "engine.gradeStep(step,{scenarioId:'split',chain:[0,1,0]}),"
        "engine.gradeStep(step,{scenarioId:'split',chain:[0,0,0]})]));", step,
    )
    assert wrong_s["firstMismatch"]["scenarioId"] == "same"
    assert wrong_s["highlightNets"] == {"D": "0", "C": "0", "A": "0", "B": "0"}
    assert wrong_c["firstMismatch"] == {"scenarioId": "split", "chainIndex": 1, "expected": 0, "got": 1}
    assert wrong_c["highlightNets"] == {"D": "1", "C": "0", "A": "1", "B": "0"}
    assert ok["ok"] is True

    step["phase2"]["scenarios"][1]["expectedB"][1] = 1
    with pytest.raises(ValueError, match="s1.*split.*expectedB"):
        interactive_v2.load_lesson_v2(lesson, manifest)


@pytest.mark.parametrize("field,value", [("rows", [None]), ("columns", [{}]), ("evaluator", {"kind": []})])
def test_malformed_phase_reports_step_context(base_lesson, field, value):
    lesson, manifest = base_lesson
    lesson["steps"][0]["phase2"][field] = value
    with pytest.raises(ValueError, match=rf"s1.*{field}"):
        interactive_v2.load_lesson_v2(lesson, manifest)



def test_boolean_does_not_treat_operator_as_an_env_variable():
    result = run_engine(
        "try { engine.evalBoolean('+', {'+': 1}); console.log('false'); }"
        "catch { console.log('true'); }"
    )
    assert result is True


def test_table_rejects_expected_answer_unavailable_on_authored_keypad(base_lesson):
    lesson, manifest = base_lesson
    lesson["steps"][0]["phase2"]["allowed_tokens"] = ["0"]
    with pytest.raises(ValueError, match="s1.*allowed_tokens"):
        interactive_v2.load_lesson_v2(lesson, manifest)



def test_wave_rejects_unreachable_z_in_bonus_overlay(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step.update(template="wave-draw", phase2={
        "slots": 1, "inputs": [{"name": "EN", "levels": [0]}],
        "output_name": "Q", "initial_level": "0",
        "evaluator": {"kind": "rule-table", "rules": [
            {"id": "drive", "when": {"EN": 0}, "outputs": {"Q": "0"}, "reason": "출력"},
            {"id": "disable", "when": {"EN": 1}, "outputs": {"Q": "Z"}, "reason": "고임피던스"},
        ]},
        "expected_segments": [0], "expected_markers": [],
    }, phase3_variant={
        "prompt": "출력 끄기", "inputs": [{"name": "EN", "levels": [1]}],
        "expected_segments": ["Z"], "expected_markers": [0],
    })
    with pytest.raises(ValueError, match="s1.*phase3_variant.*allow_z"):
        interactive_v2.load_lesson_v2(lesson, manifest)
    step["phase3_variant"]["allow_z"] = True
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson

def test_enabled_tri_state_passes_real_z_without_masking_another_driver():
    net = {"inputs": ["D", "OFF", "ON"], "gates": [
        {"id": "disable", "kind": "TRI_HIGH", "in": ["D", "OFF"], "out": "OPEN"},
        {"id": "pass", "kind": "TRI_HIGH", "in": ["OPEN", "ON"], "out": "P"},
        {"id": "drive", "kind": "BUF", "in": ["D"], "out": "Y"},
    ]}
    wires = [["P", "Y"]]
    pins = {"D": 1, "OFF": 0, "ON": 1}
    py = interactive_v2.eval_gate_net_py(net, wires, pins)
    js = run_engine("console.log(JSON.stringify(engine.evalGateNet(...args)));", net, wires, pins)
    assert py["status"] == js["status"] == "ok"
    assert py["nets"] == js["nets"] == {"D": "1", "OFF": "0", "ON": "1", "OPEN": "Z", "P": "1", "Y": "1"}


@pytest.mark.parametrize("seed", [{}, {"Y": 0}])
def test_oscillation_reports_the_signal_and_its_patch_alias(seed):
    net = {"inputs": ["EN"], "gates": [
        {"id": "invert", "kind": "NAND", "in": ["EN", "FB"], "out": "Y"},
    ]}
    wires = [["Y", "FB"]]
    pins = {"EN": 1}
    py = interactive_v2.eval_gate_net_py(net, wires, pins, seed)
    js = run_engine("console.log(JSON.stringify(engine.evalGateNet(...args)));", net, wires, pins, seed)
    assert py["status"] == js["status"] == "oscillation"
    assert py["conflict_nets"] == js["conflictNets"] == ["FB", "Y"]


def test_patch_requires_ordinary_and_bonus_candidate_ports_in_the_diagram(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step.update(template="block-patch", phase2={
        "candidate_ports": {"sources": ["D"], "targets": ["I"]},
        "expected_wires": [["D", "I"]],
        "net": {"inputs": ["D"], "gates": [{"id": "g", "kind": "BUF", "in": ["I"], "out": "Q"}]},
        "testbench": [{"inputs": {"D": 1}, "expected": {"Q": "1"}}],
    })
    with pytest.raises(ValueError, match="s1.*candidate_ports.*D"):
        interactive_v2.load_lesson_v2(lesson, manifest)

    step["diagram"]["nodes"] = [{"id": "buf", "ports": [{"id": "D"}, {"id": "I"}]}]
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson
    step["phase3_variant"] = {"prompt": "보너스", "diagram": {**step["diagram"], "nodes": []}}
    with pytest.raises(ValueError, match="s1.*phase3_variant.*candidate_ports"):
        interactive_v2.load_lesson_v2(lesson, manifest)
    step["phase3_variant"]["diagram"]["nodes"] = step["diagram"]["nodes"]
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson


def test_twin_keeps_both_levels_when_model_outputs_share_a_name(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step.update(template="twin-diff", phase2={
        "modelA": {"kind": "boolean", "output": "Q", "expressions": {"Q": "D"}},
        "modelB": {"kind": "boolean", "output": "Q", "expressions": {"Q": "D·C"}},
        "scenarios": [{"id": "split", "label": "다름", "inputs": [{"D": 1, "C": 0}],
                       "expectedA": [1], "expectedB": [0], "differs": True}],
        "chain_slots": [{"label": item, "options": ["예", "아니오"], "answer": 0} for item in ("입력", "경계", "결과")],
    })
    interactive_v2.load_lesson_v2(lesson, manifest)
    result = run_engine(
        "console.log(JSON.stringify(engine.gradeStep(args[0],{scenarioId:'split',chain:[1,0,0]})));",
        step,
    )
    assert result["highlightNets"] == {"D": "1", "C": "0", "A.Q": "1", "B.Q": "0"}


@pytest.mark.parametrize("display", ["1", "1 (유지)", "↑", "0→1"])
def test_table_rejects_display_inconsistent_with_graded_input(base_lesson, display):
    lesson, manifest = base_lesson
    phase = lesson["steps"][0]["phase2"]
    phase["initial_inputs"] = {"PR": 0}
    phase["rows"][0]["prev_inputs"] = {"PR": 1}
    phase["rows"][0]["display"] = {"PR": display}
    with pytest.raises(ValueError, match=r"s1.*display.PR"):
        interactive_v2.load_lesson_v2(lesson, manifest)


def test_table_accepts_display_matching_effective_previous_input(base_lesson):
    lesson, manifest = base_lesson
    phase = lesson["steps"][0]["phase2"]
    phase["initial_inputs"] = {"PR": 0}
    row = phase["rows"][0]
    row["prev_inputs"] = {"PR": 1}
    for display in ("↓", "1→0", "0 (리셋)", "X", "비동기 리셋"):
        row["display"] = {"PR": display}
        assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson
    row["display"] = {"PR": "0 (유지)"}
    with pytest.raises(ValueError, match=r"s1.*display.PR"):
        interactive_v2.load_lesson_v2(lesson, manifest)
    del row["prev_inputs"]
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson


def test_boolean_matches_python_whitespace_boundaries():
    expressions = [f"A{space}· B" for space in ("\u0085", "\u001c", "\u001f", "\u202f", "\u00a0", "\ufeff", "\u200b")]

    def py_eval(expression):
        try:
            return eval_boolean(expression, {"A": 1, "B": 1})
        except ValueError:
            return None

    js = run_engine(
        "console.log(JSON.stringify(args[0].map(text=>{"
        "try { return engine.evalBoolean(text,{A:1,B:1}); } catch { return null; }})));",
        expressions,
    )
    assert [py_eval(expression) for expression in expressions] == [1, 1, 1, 1, 1, None, None]
    assert js == [1, 1, 1, 1, 1, None, None]

@pytest.mark.parametrize(
    ("location", "signal"),
    [
        ("model output", "A.Q"), ("secondary output", "B.Q"),
        ("scenario input", "A.D"), ("initial state", "B.M"),
        ("rule state", "A.M"), ("gate net", "B.R"),
    ],
)
def test_twin_reserves_counterexample_signal_prefixes(base_lesson, location, signal):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step["diagram"]["nodes"] = [
        {"id": "left", "ports": [{"id": "a-q", "net": "A.Q"}]},
        {"id": "right", "ports": [{"id": "b-q", "net": "B.Q"}]},
    ]
    left = {"kind": "boolean", "output": "L", "expressions": {"L": "D", "Q": "C"}}
    right = {"kind": "boolean", "output": "R", "expressions": {"R": "C", "Q": "D"}}
    inputs = {"D": 1, "C": 0}
    step.update(template="twin-diff", phase2={
        "modelA": left, "modelB": right,
        "scenarios": [{"id": "split", "label": "다름", "inputs": [inputs],
                       "expectedA": [1], "expectedB": [0], "differs": True}],
        "chain_slots": [{"label": item, "options": ["예", "아니오"], "answer": 0} for item in ("입력", "경계", "결과")],
    })
    assert interactive_v2.load_lesson_v2(lesson, manifest) is lesson

    if location == "model output":
        left["output"] = signal
        left["expressions"][signal] = left["expressions"].pop("L")
    elif location == "secondary output":
        left["expressions"][signal] = "C"
    elif location == "scenario input":
        inputs[signal] = 0
    elif location == "initial state":
        left["initial_state"] = {signal: 0}
    elif location == "rule state":
        left.clear()
        left.update(kind="rule-table", output="L", rules=[
            {"id": "remember", "when": {}, "when_state": {signal: "0"},
             "outputs": {"L": "0"}, "reason": "유지"},
            {"id": "pass", "when": {}, "outputs": {"L": "1"}, "reason": "설정"},
        ])
    elif location == "gate net":
        left.clear()
        left.update(kind="gate-net", output="L", net={
            "inputs": ["D", "C"], "nets": [signal],
            "gates": [{"id": "g", "kind": "BUF", "in": ["D"], "out": "L"}],
        })

    with pytest.raises(ValueError, match=rf"s1.*{signal.replace('.', '[.]')}"):
        interactive_v2.load_lesson_v2(lesson, manifest)


@pytest.fixture
def workbench_lesson(base_lesson):
    lesson, manifest = base_lesson
    lesson.update(title="74HC76의 상태 추적", extra_topic_ids=["t-edge"])
    manifest["topics"].append({"id": "t-edge"})
    table = lesson["steps"][0]
    table.update(id="s-table", title="상태표 완성")
    diagram = {
        "width": 360, "height": 210,
        "nodes": [{"id": "ff", "kind": "FF", "label": "74HC76", "x": 115, "y": 68,
                   "ports": [{"id": "PR", "side": "top", "active_low": True},
                             {"id": "CLK", "side": "left", "edge": "falling"},
                             {"id": "Q", "side": "right"}]}],
        "wires": [],
        "cues": [{"id": "cue-pr", "target": "PR", "label": "PR의 버블"},
                 {"id": "cue-clk", "target": "CLK", "label": "클록 단자"},
                 {"id": "cue-q", "target": "Q", "label": "Q 출력", "hint": "Q는 저장된 출력입니다."}],
    }
    table["diagram"] = diagram
    table["phase1"] = {
        "prompt": "비동기 입력과 클록의 활성 조건을 회로에서 찾으세요.",
        "required_cues": ["cue-pr", "cue-clk"],
        "start_prompt": "첫 행에서 Q를 어떻게 결정하나요?",
        "start_options": ["클록의 상승을 기다린다", "PR=0이므로 즉시 1"], "start_answer": 1,
    }
    table["phase2"] = {
        "evaluator": {"kind": "rule-table", "rules": [
            {"id": "pr", "when": {"PR": 0}, "outputs": {"Q": "1", "Qbar": "0"}, "reason": "PR=0 비동기 세트"},
            {"id": "rise", "when": {}, "edge": {"pin": "CLK", "dir": "rising"},
             "outputs": {"Q": "hold", "Qbar": "hold"}, "reason": "상승 엣지에서는 유지"},
        ]},
        "columns": ["PR", "CLK", "Q", "Qbar"], "editable_cols": ["Q", "Qbar"],
        "rows": [{"inputs": {"PR": 0, "CLK": 0}, "expected": {"Q": "1", "Qbar": "0"}},
                 {"inputs": {"PR": 1, "CLK": 1}, "display": {"CLK": "↑"}, "expected": {"Q": "1", "Qbar": "0"}}],
    }
    variant = deepcopy(diagram)
    variant["nodes"][0]["label"] = "변형 회로"
    table["phase3_variant"] = {
        "prompt": "변형 회로의 첫 행을 완성하세요.", "diagram": variant,
        "allowed_tokens": ["0", "1"], "rows": table["phase2"]["rows"][:1],
    }
    wave = {
        "id": "s-wave", "title": "클록과 출력 파형", "template": "wave-draw",
        "diagram": {"nodes": [], "wires": [], "cues": [{"id": "cue-fall", "label": "하강 엣지"}]},
        "phase1": {"prompt": "유효한 전이를 고르세요.", "required_cues": ["cue-fall"],
                   "start_prompt": "언제 Q가 바뀌나요?", "start_options": ["상승(↑)", "하강(↓)"], "start_answer": 1},
        "phase2": {"slots": 3, "inputs": [{"name": "CLK", "levels": [0, 1, 0]}],
                   "output_name": "Q", "initial_level": 0, "expected_markers": [2], "expected_segments": [0, 0, 1],
                   "evaluator": {"kind": "rule-table", "rules": [
                       {"id": "fall", "when": {}, "edge": {"pin": "CLK", "dir": "falling"}, "mark": True,
                        "outputs": {"Q": "toggle"}, "reason": "하강 엣지 반전"},
                       {"id": "hold", "when": {}, "outputs": {"Q": "hold"}, "reason": "유지"},
                   ]}},
    }
    lesson["steps"].append(wave)
    return interactive_v2.load_lesson_v2(lesson, manifest)


def render_workbench(lesson, folder):
    from scripts.lab import interactive

    doc = interactive_v2.render_v2(
        lesson, ROOT / interactive.SKILL / "assets",
        ROOT / interactive.FONT_VENDOR, interactive.embedded_fonts,
    )
    out = folder / "실험06_인터랙티브_test.html"
    out.write_text(doc, encoding="utf-8")
    return out


def test_render_v2_self_contained_and_escaped(workbench_lesson, tmp_path):
    from html.parser import HTMLParser

    class Structure(HTMLParser):
        def handle_starttag(self, tag, attrs):
            tags.append((tag, dict(attrs)))

    workbench_lesson["title"] += "</script><img src=x>"
    doc = render_workbench(workbench_lesson, tmp_path).read_text(encoding="utf-8")
    tags = []
    Structure().feed(doc)
    assert ("img", {"src": "x"}) not in tags
    assert r"\u003c/script>" in doc
    assert not any(tag == "script" and "src" in attrs or tag == "link" and "href" in attrs for tag, attrs in tags)
    assert sum(tag == "script" and attrs.get("type") == "module" for tag, attrs in tags) == 1
    assert any(attrs.get("id") == "t-edge" for _, attrs in tags)


def choose_quiz_answer(page, *, name=None, index=None):
    if page.locator("#toggle-right").get_attribute("aria-expanded") == "false":
        page.locator("#toggle-right").click()
    quiz = page.locator("#quiz-section")
    choice = (quiz.get_by_role("radio", name=name, exact=True) if name is not None
              else quiz.get_by_role("radio").nth(index))
    choice.check()


def choose_step(page, step_id):
    toggle = page.locator("#toggle-left")
    if toggle.get_attribute("aria-expanded") == "false":
        toggle.click()
    page.locator(f'[data-step-tab="{step_id}"]').click()


def test_workbench_docked_widths_and_mobile_drawers(workbench_lesson, tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    path = render_workbench(workbench_lesson, tmp_path)
    with pw.sync_playwright() as runner:
        if not Path(runner.chromium.executable_path).exists():
            pytest.skip("Chromium required")
        with runner.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
            page.goto(path.as_uri())
            left, right = page.locator(".panel-left"), page.locator(".panel-right")
            handle = left.get_by_role("separator")
            def left_width():
                return round(left.bounding_box()["width"])

            assert left_width() == 288
            handle.press("ArrowRight")
            assert left_width() == 304
            handle.press("Shift+ArrowRight")
            assert left_width() == 368
            page.reload()
            assert left_width() == 368
            handle.press("Home")
            assert left_width() == 288
            box = handle.bounding_box()
            x, y = box["x"] + box["width"] / 2, box["y"] + 60
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(x + 50, y)
            page.mouse.up()
            assert left_width() == 338
            handle.dblclick()
            assert left_width() == 288
            page.locator("#toggle-left").click()
            pw.expect(left).to_be_hidden()
            pw.expect(right).to_be_visible()
            page.locator("#toggle-left").click()
            page.locator("#toggle-right").click()
            pw.expect(right).to_be_hidden()
            page.get_by_role("button", name="설명", exact=True).click()
            pw.expect(right.locator("#options input").first).to_be_visible()
            page.set_viewport_size({"width": 1024, "height": 768})
            pw.expect(left).to_be_visible()
            pw.expect(right).to_be_visible()
            page.set_viewport_size({"width": 1023, "height": 768})
            pw.expect(left).to_be_hidden()
            pw.expect(right).to_be_hidden()
            page.set_viewport_size({"width": 640, "height": 768})
            pw.expect(page.locator(".brand")).to_be_hidden()
            pw.expect(page.get_by_role("heading", level=1)).to_have_accessible_name(workbench_lesson["title"])
            assert page.locator(".topbar").bounding_box()["height"] == 63
            page.locator("#toggle-right").click()
            pw.expect(right).to_be_visible()
            pw.expect(left).to_be_hidden()
            page.keyboard.press("Escape")
            pw.expect(page.locator("#toggle-right")).to_be_focused()
            quiz, opener = right.locator("#quiz-section"), page.get_by_role("button", name="퀴즈", exact=True)
            first_choice = quiz.get_by_role("radio").first
            opener.click()
            pw.expect(first_choice).to_be_visible()
            first_choice.check()
            pw.expect(quiz.locator("#phase1-submit")).to_be_disabled()
            page.locator(".scrim").click(position={"x": 30, "y": 400})
            pw.expect(right).to_be_hidden()
            pw.expect(opener).to_be_focused()
            opener.click()
            pw.expect(first_choice).to_be_checked()
            pw.expect(first_choice).to_be_visible()
            page.keyboard.press("Escape")
            page.locator("#toggle-left").click()
            pw.expect(left.get_by_role("radio")).to_have_count(0)
            left.locator("[data-close-panel]").first.click()
            pw.expect(left).to_be_hidden()


@pytest.mark.parametrize("width,theme", [(1440, "light"), (375, "dark")])
def test_render_v2_offline_grades_widgets_and_optional_bonus(workbench_lesson, tmp_path, width, theme):
    pw = pytest.importorskip("playwright.sync_api")
    if width == 375:
        wave = workbench_lesson["steps"][1]["phase2"]
        wave.update(outputs=[{"name": "Q", "initial_level": 0}, {"name": "Y", "initial_level": 0}],
                    expected_segments={"Q": [0, 0, 1], "Y": [0, 0, 0]},
                    evaluators={"Q": wave.pop("evaluator"), "Y": {"kind": "boolean", "expressions": {"Y": "CLK·CLK'"}}})
    path = render_workbench(workbench_lesson, tmp_path)
    with pw.sync_playwright() as runner:
        if not Path(runner.chromium.executable_path).exists():
            pytest.skip("Chromium required")
        with runner.chromium.launch() as browser:
            ctx = browser.new_context(offline=True, viewport={"width": width, "height": 900}, color_scheme=theme)
            ctx.add_init_script("""Object.defineProperty(window, 'localStorage', {
                get() { throw new DOMException('Blocked', 'SecurityError'); }
            });""")
            page = ctx.new_page()
            errors, remote = [], []
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            page.on("request", lambda req: remote.append(req.url) if req.url.startswith(("http:", "https:")) else None)
            page.goto(path.as_uri() + "#t-edge")
            expect = pw.expect
            root, submit = page.locator("#wb-root"), page.locator("#phase1-submit")
            expect(root).to_have_attribute("data-phase", "1")
            expect(page.locator("#phase2-pane")).to_be_hidden()
            expect(page.locator("a[href*='실험설명'], a[href*='문제설명']")).to_have_count(0)
            page.locator("#theme-toggle").click()
            expect(page.locator("html")).to_have_attribute("data-theme", "dark" if theme == "light" else "light")
            expect(submit).to_be_disabled()
            page.locator('svg [data-cue-id="cue-q"]').click()
            expect(page.get_by_role("status").filter(has_text="저장된 출력")).to_be_visible()
            for cue in ("cue-pr", "cue-clk"):
                target = page.locator(f'svg [data-cue-id="{cue}"]')
                box = target.bounding_box()
                assert box["width"] >= 44 and box["height"] >= 44
                target.press("Enter")
            choose_quiz_answer(page, name="클록의 상승을 기다린다")
            quiz = page.locator(".panel-right #quiz-section")
            expect(quiz.locator("#phase1-submit")).to_be_visible()
            choices_box = quiz.locator("#options").bounding_box()
            assert submit.bounding_box()["y"] >= choices_box["y"] + choices_box["height"]
            submit.click()
            expect(root).to_have_attribute("data-phase", "1")
            expect(quiz.locator("#phase1-feedback")).to_contain_text("다시")
            expect(quiz).to_be_visible()
            quiz.get_by_role("radio", name="PR=0이므로 즉시 1").check()
            submit.click()
            expect(root).to_have_attribute("data-phase", "2")
            expect(page.locator("#work-heading")).to_be_focused()
            if width == 375:
                expect(page.locator(".panel-right")).to_be_hidden()
            expect(page.get_by_role("button", name="금지(1,1)", exact=True)).to_be_visible()
            expect(page.locator("[data-bit]")).to_have_count(0)
            cells = page.locator("[data-cell-row]")
            cells.nth(0).click()
            page.locator(".keypad [data-token='1']").click()
            cells.nth(0).press("ArrowRight")
            expect(cells.nth(1)).to_be_focused()
            cells.nth(1).press("0")
            cells.nth(2).press("0")
            cells.nth(3).press("0")
            check = page.locator("#check-answer")
            check.click()
            banner = page.locator("#counterexample-banner")
            expect(banner).to_contain_text("상승 엣지")
            expect(banner).to_contain_text("2행")
            expect(page.locator('svg [data-net="Q"]').first).to_have_attribute("data-level", "1")
            page.keyboard.press("Escape")
            cells.nth(2).press("1")
            check.click()
            expect(page.locator("#step-complete-bar")).to_be_visible()
            expect(page.locator("a[href*='실험설명'], a[href*='문제설명']")).to_have_count(0)
            page.locator("[data-bonus-trigger]").click()
            expect(root).to_have_attribute("data-phase", "3")
            expect(page.locator("svg").filter(has_text="변형 회로")).to_be_visible()
            expect(page.locator("[data-cue-id]")).to_have_count(0)
            expect(page.get_by_role("button", name="금지(1,1)", exact=True)).to_have_count(0)
            cells.first.get_by_role("button").first.press("1")
            expect(cells.nth(1).get_by_role("button").first).to_be_focused()
            page.keyboard.press("0")
            check.click()
            expect(page.locator("#step-complete-bar")).to_contain_text("재도전 완료")

            choose_step(page, "s-wave")
            page.locator('[data-cue-id="cue-fall"]').press("Space")
            choose_quiz_answer(page, name="하강(↓)")
            submit.click()
            markers = page.locator("[data-wave-marker]")
            markers.nth(2).press("Enter")
            page.locator('[data-wave-seg="2"]').first.press("Enter")
            check.click()
            expect(page.locator("#step-complete-bar")).to_be_visible()
            choose_step(page, "s-table")
            expect(page.locator("#step-complete-bar")).to_contain_text("재도전 완료")
            assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth")
            assert errors == remote == []



def test_render_v2_repeated_target_and_path_only_wire_have_reachable_cues(workbench_lesson, tmp_path):
    pw = pytest.importorskip("playwright.sync_api")
    step = workbench_lesson["steps"][0]
    step["diagram"]["wires"] = [{"id": "wire", "net": "D", "d": "M 45 27 H 55"}]
    step["diagram"]["cues"] += [
        {"id": "wire-1", "target": "wire", "label": "데이터선"},
        {"id": "wire-2", "target": "wire", "label": "공통 데이터선"},
    ]
    step["phase1"]["required_cues"] = ["wire-1", "wire-2"]
    path = render_workbench(workbench_lesson, tmp_path)
    with pw.sync_playwright() as runner:
        if not Path(runner.chromium.executable_path).exists():
            pytest.skip("Chromium required")
        with runner.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 375, "height": 812})
            page.goto(path.as_uri() + "#unknown-origin")
            pw.expect(page.get_by_role("button", name="퀴즈", exact=True)).to_be_visible()
            for cue in ("wire-1", "wire-2"):
                control = page.locator(f'[data-cue-id="{cue}"]')
                box = control.bounding_box()
                assert box["width"] >= 44 and box["height"] >= 44
                control.click()
            choose_quiz_answer(page, name="PR=0이므로 즉시 1")
            page.locator("#phase1-submit").click()
            pw.expect(page.locator("#wb-root")).to_have_attribute("data-phase", "2")



@pytest.mark.parametrize("node_fields,wire", [
    ({"x": '0" onload="bad'}, None),
    ({"w": -4}, None),
    ({}, {"from": "PR", "to": "missing"}),
    ({}, {"points": [[0, 1], {"x": 2, "y": "3"}]}),
    ({}, {"points": [[0, 0], "misspelled-port"]}),
])
def test_render_v2_rejects_unrenderable_geometry(workbench_lesson, node_fields, wire):
    step = workbench_lesson["steps"][0]
    diagram = step["diagram"]
    diagram["nodes"][0].update(node_fields)
    if wire is not None:
        diagram["wires"].append(wire)
    manifest = {"experiment": 6, "topics": [{"id": "t-edge"}, {"id": "t-74hc76"}],
                "problems": [{"id": "q-74hc76", "status": "included"}]}
    with pytest.raises(ValueError, match=r"s-table.*diagram\.(nodes|wires)"):
        interactive_v2.load_lesson_v2(workbench_lesson, manifest)


def validated_workbench(lesson):
    manifest = {"experiment": 6, "topics": [{"id": "t-edge"}, {"id": "t-74hc76"}],
                "problems": [{"id": "q-74hc76", "status": "included"}]}
    return interactive_v2.load_lesson_v2(lesson, manifest)


@pytest.fixture
def collision_wave(workbench_lesson):
    wave = workbench_lesson["steps"][1]
    wave["phase2"] = {
        "slots": 3, "inputs": [{"name": "D", "levels": [1, 1, 0]}],
        "outputs": [{"name": "A", "initial_level": 0}, {"name": "B", "initial_level": 0}],
        "evaluators": {
            "A": {"kind": "boolean", "expressions": {"A": "D", "S": "D"}},
            "B": {"kind": "boolean", "expressions": {"B": "D'", "S": "D'"}},
        },
        "expected_segments": {"A": [1, 1, 0], "B": [0, 0, 1]}, "expected_markers": [0, 2],
    }
    validated_workbench(workbench_lesson)
    return wave


def test_wave_earliest_slot_before_later_missing_marker(collision_wave):
    segments = {"A": [0, 1, 0], "B": [0, 0, 1]}
    first, same_slot = run_engine(
        "console.log(JSON.stringify([[0],[]].map(markers=>engine.gradeStep(args[0],{markers,segments:args[1]}))));",
        collision_wave, segments,
    )
    assert first["firstMismatch"] == {"slotIndex": 0, "col": "A", "expected": "1", "got": "0"}
    assert same_slot["firstMismatch"] == {"slotIndex": 0, "expected": True, "got": False}


def test_wave_counterexample_uses_failed_channels_internal_state(collision_wave):
    results = run_engine(
        "console.log(JSON.stringify(args[1].map(segments=>engine.gradeStep(args[0],{markers:[0,2],segments}))));",
        collision_wave, [{"A": [0, 1, 0], "B": [0, 0, 1]}, {"A": [1, 1, 0], "B": [1, 0, 1]}],
    )
    assert [r["firstMismatch"]["col"] for r in results] == ["A", "B"]
    assert [r["highlightNets"] for r in results] == [
        {"D": "1", "A": "1", "B": "0", "S": "1"}, {"D": "1", "A": "1", "B": "0", "S": "0"},
    ]


@pytest.fixture
def mobile_workspace():
    pw = pytest.importorskip("playwright.sync_api")
    with pw.sync_playwright() as runner:
        if not Path(runner.chromium.executable_path).exists():
            pytest.skip("Chromium required")
        with runner.chromium.launch() as browser:
            page = browser.new_page(viewport={"width": 375, "height": 812}, has_touch=True, offline=True)
            page.set_default_timeout(2200)
            yield page, pw.expect


def test_outside_wire_is_touch_reachable_inside_scroll_tray(workbench_lesson, mobile_workspace, tmp_path):
    step = workbench_lesson["steps"][0]
    diagram = step["diagram"]
    diagram["wires"] = [{"id": "negative", "d": "M -110 -100 H -50"},
                        {"id": "elbow", "points": [[560, 260], [670, 260]]}]
    diagram["cues"] = [{"id": name, "label": name, "target": name} for name in ["negative", "elbow"]]
    step["phase1"]["required_cues"] = ["negative", "elbow"]
    page, expect = mobile_workspace
    page.goto(render_workbench(validated_workbench(workbench_lesson), tmp_path).as_uri())
    left = page.locator('[data-cue-id="negative"]')
    right = page.locator('[data-cue-id="elbow"]')
    left.tap()
    expect(left).to_have_attribute("aria-pressed", "true")
    right.tap()
    assert page.locator("#diagram-tray").evaluate("tray => tray.scrollLeft") > 0
    right.press("Enter")
    expect(right).to_have_attribute("aria-pressed", "true")
    assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth")
    choose_quiz_answer(page, name="PR=0이므로 즉시 1")
    page.locator("#phase1-submit").click()
    # The same path outside the node region still belongs to the physical drawing after unlocking.
    assert page.locator(".logic-diagram").evaluate("svg => svg.viewBox.baseVal.x <= -110 && svg.viewBox.baseVal.y <= -100")


def test_prototype_named_table_column_is_empty_editable_and_restored(workbench_lesson, mobile_workspace, tmp_path):
    step = workbench_lesson["steps"][0]
    step.pop("phase3_variant")
    step["phase2"] = {
        "columns": ["D", "__proto__"], "editable_cols": ["__proto__"],
        "evaluator": {"kind": "boolean", "expressions": {"__proto__": "D"}},
        "rows": [{"inputs": {"D": 1}, "expected": {"__proto__": "1"}}],
    }
    page, expect = mobile_workspace
    page.goto(render_workbench(validated_workbench(workbench_lesson), tmp_path).as_uri())
    for cue in ("cue-pr", "cue-clk"):
        page.locator(f'[data-cue-id="{cue}"]').press("Enter")
    choose_quiz_answer(page, name="PR=0이므로 즉시 1")
    page.locator("#phase1-submit").click()
    cell = page.locator('[data-cell-col="__proto__"]')
    expect(cell).to_have_text("·", timeout=1500)
    page.locator("#check-answer").click()
    expect(page.locator("#counterexample-banner")).to_contain_text("빈칸")
    page.keyboard.press("Escape")
    cell.press("1")
    choose_step(page, "s-wave")
    choose_step(page, "s-table")
    expect(cell).to_have_text("1")
    page.locator("#check-answer").click()
    expect(page.locator("#step-complete-bar")).to_be_visible()


def test_wave_t0_draws_edge_from_declared_initial_level(workbench_lesson, collision_wave, mobile_workspace, tmp_path):
    page, expect = mobile_workspace
    page.goto(render_workbench(workbench_lesson, tmp_path).as_uri())
    choose_step(page, "s-wave")
    page.locator('[data-cue-id="cue-fall"]').press("Enter")
    choose_quiz_answer(page, name="하강(↓)")
    page.locator("#phase1-submit").click()
    cell = page.locator('[data-wave-seg="0"][data-channel="A"]')
    cell.tap()
    geom = cell.locator("path").evaluate("""path => {
      const bounds = path.getBBox(), matrix = path.getScreenCTM();
      const left = path.closest('svg').getBoundingClientRect().left;
      return {height: bounds.height, edge: matrix.a * bounds.x + matrix.e - left};
    }""")
    assert geom["height"] > 0 and 0 < geom["edge"] < 4
    assert page.locator(".widget-scroll").evaluate("tray => tray.scrollWidth <= tray.clientWidth")
    expect(page.locator('[data-wave-seg="0"][data-channel="B"]')).to_have_attribute("aria-label", "B t0, 레벨 0")


def test_wave_observable_readings_win_over_secondary_outputs(workbench_lesson, collision_wave):
    phase = collision_wave["phase2"]
    phase["evaluators"]["A"]["expressions"].update({"B": "D", "D": "D'"})
    validated_workbench(workbench_lesson)
    results = run_engine(
        "console.log(JSON.stringify(args[1].map(answer=>engine.gradeStep(args[0],answer))));", collision_wave,
        [{"markers": [0, 2], "segments": {"A": [0, 1, 0], "B": [0, 0, 1]}},
         {"markers": [2], "segments": phase["expected_segments"]}],
    )
    assert [result["firstMismatch"].get("col") for result in results] == ["A", None]
    for result in results:
        assert result["highlightNets"] == {"D": "1", "A": "1", "B": "0", "S": "1"}


@pytest.mark.parametrize("single_channel", [True, False], ids=["single", "multiple"])
def test_wave_extra_marker_keeps_unambiguous_internal_signals(workbench_lesson, collision_wave, single_channel):
    phase = collision_wave["phase2"]
    phase["evaluators"]["A"]["expressions"]["T"] = "D"
    if single_channel:
        phase.update(evaluator=phase.pop("evaluators")["A"], output_name="A", initial_level=0,
                     expected_segments=phase["expected_segments"]["A"])
        del phase["outputs"]
    else:
        phase["evaluators"]["B"]["expressions"]["U"] = "D'"
    validated_workbench(workbench_lesson)
    result = run_engine(
        "console.log(JSON.stringify(engine.gradeStep(args[0],args[1])));", collision_wave,
        {"markers": [0, 1, 2], "segments": phase["expected_segments"]},
    )
    assert result["firstMismatch"] == {"slotIndex": 1, "expected": False, "got": True}
    expected = {"D": "1", "A": "1", "T": "1"}
    expected.update({"S": "1"} if single_channel else {"B": "0", "U": "0"})
    assert result["highlightNets"] == expected

@pytest.fixture
def patch_and_diff_lesson(base_lesson):
    lesson, manifest = base_lesson
    patch = lesson["steps"][0]
    patch.update(id="s-patch", title="JK 되먹임 결선", template="block-patch")
    patch["diagram"]["nodes"] = [
        {"id": "prev", "label": "이전 상태", "x": 65, "y": 50, "ports": [
            {"id": "Qold", "side": "right"}, {"id": "Qpold", "side": "right"}]},
        {"id": "jk", "label": "JK 앞단", "x": 345, "y": 50, "ports": [
            {"id": "J_FB"}, {"id": "K_FB"}]},
        {"id": "next", "label": "다음 상태", "x": 65, "y": 210, "ports": [
            {"id": "Q", "side": "right"}, {"id": "Qp", "side": "right"}]},
    ]
    patch["phase2"] = {
        "candidate_ports": {"sources": ["Qold", "Qpold", "Q", "Qp"], "targets": ["J_FB", "K_FB"]},
        "net": {"inputs": ["J", "K", "C", "sample", "sample_p"], "nets": ["open"], "gates": [
            {"id": "old", "kind": "BUF", "in": ["sample"], "out": "Qold"},
            {"id": "oldp", "kind": "BUF", "in": ["sample_p"], "out": "Qpold"},
            {"id": "j", "kind": "NAND", "in": ["J", "C", "J_FB"], "out": "Sn"},
            {"id": "k", "kind": "NAND", "in": ["K", "C", "K_FB"], "out": "Rn"},
            {"id": "q", "kind": "NAND", "in": ["Sn", "Qp"], "out": "Q"},
            {"id": "qp", "kind": "NAND", "in": ["Rn", "Q"], "out": "Qp"},
        ], "complement_pairs": [["Q", "Qp"]]},
        "expected_wires": [["Qpold", "J_FB"], ["Qold", "K_FB"]],
        "testbench": [
            {"inputs": {"J": 1, "K": 1, "C": 1, "sample": q, "sample_p": 1-q},
             "prev": {"Q": q, "Qp": 1-q}, "expected": {"Q": 1-q, "Qp": q},
             "fail_hint": f"Q={q}에서 J=K=1이면 반전해야 합니다."} for q in (0, 1)
        ],
    }
    patch["phase3_variant"] = {"prompt": "초기 상태를 바꾸어 다시 결선하세요.",
                               "testbench": list(reversed(patch["phase2"]["testbench"]))}
    # CP samples D on a rising edge. OE controls the pin independently of that stored value.
    models = []
    for output in ("stored", "pin"):
        rules = []
        for d in (0, 1):
            for oe in (0, 1):
                exposed = "Z" if output == "pin" and oe else str(d)
                for sample in (True, False):
                    rule = {"id": f"r{len(rules)}", "when": {"OE": oe},
                            "outputs": {"Q": str(d), output: exposed}, "reason": "핀과 저장값"}
                    if sample:
                        rule.update(edge={"pin": "CP", "dir": "rising"}, when={"OE": oe, "D": d})
                    else:
                        rule["when_state"] = {"Q": str(d)}
                    rules.append(rule)
        rules.sort(key=lambda rule: "edge" not in rule)
        models.append({"kind": "rule-table", "output": output, "initial_inputs": {"CP": 0},
                       "initial_state": {"Q": "0"}, "rules": rules})
    write = {"CP": 1, "OE": 0, "D": 1}
    diff = {"id": "s-diff", "title": "저장 셀과 출력 핀", "template": "twin-diff",
            "diagram": {"nodes": [], "wires": [], "cues": patch["diagram"]["cues"]},
            "phase1": patch["phase1"], "phase2": {
                "modelA": models[0], "modelB": models[1],
                "scenarios": [
                    {"id": "same", "label": "저장", "inputs": [write], "expectedA": [1],
                     "expectedB": ["1"], "differs": False, "hint": "두 값이 같습니다."},
                    {"id": "split", "label": "출력을 끊었다 다시 연결", "inputs": [
                        write, {"CP": 0, "D": 0, "OE": 1}, {"CP": 0, "D": 0, "OE": 0}],
                     "expectedA": [1, 1, 1], "expectedB": ["1", "Z", "1"], "differs": True},
                ], "chain_slots": [
                    {"label": "저장 시점", "options": ["CP 상승", "CP 하강"], "answer": 0},
                    {"label": "출력 차단", "options": ["삭제", "고임피던스"], "answer": 1},
                    {"label": "출력 복귀", "options": ["저장값", "항상 0"], "answer": 0},
                ],
            }}
    lesson["steps"].append(diff)
    return interactive_v2.load_lesson_v2(lesson, manifest)


def unlock_patch_or_diff(page):
    page.locator('[data-cue-id="c1"]').press("Enter")
    choose_quiz_answer(page, name="정답")
    page.locator("#phase1-submit").press("Enter")


def test_block_patch_short_reverse_and_live_feedback_in_browser(patch_and_diff_lesson, mobile_workspace, tmp_path):
    page, expect = mobile_workspace
    page.goto(render_workbench(patch_and_diff_lesson, tmp_path).as_uri())
    unlock_patch_or_diff(page)

    def connect(source, target, touch=False):
        for control in [page.locator(f'[data-patch-source="{source}"]'), page.locator(f'[data-patch-target="{target}"]')]:
            if touch:
                control.tap()
            else:
                control.press("Space")

    banner = page.locator("#counterexample-banner")
    check = page.locator("#check-answer")
    reset = page.locator("#reset-widget")
    wires = page.locator("svg .patch-wires path")
    connect("Qold", "K_FB")
    check.press("Enter")
    expect(banner).to_contain_text("연결되지 않은 도착 단자 J_FB")
    expect(page.locator("#net-readings")).to_contain_text("Q = 미정")
    expect(page.locator('[data-port="J_FB"]')).to_have_attribute("data-level", "미연결")
    expect(page.locator('[data-patch-target="J_FB"]')).to_have_attribute("data-mismatch", "")
    expect(page.locator('[data-patch-target="K_FB"]')).not_to_have_attribute("data-mismatch", "")
    page.keyboard.press("Escape")
    reset.press("Enter")
    connect("Qold", "J_FB", touch=True)
    connect("Qpold", "K_FB")
    expect(wires).to_have_count(2)
    check.press("Enter")
    expect(banner).to_contain_text("Q=0에서 J=K=1")
    expect(page.locator('[data-port="Q"]')).to_have_attribute("data-level", "0")
    page.keyboard.press("Escape")
    connect("Qpold", "J_FB")
    check.press("Enter")
    expect(banner).to_contain_text("SHORT")
    for name in ("Qold", "Qpold", "J_FB", "K_FB"):
        expect(page.locator("#net-readings")).to_contain_text(f"{name} = SHORT")
    expect(page.locator("#net-readings")).to_contain_text("open = Z")
    expect(page.locator('[data-port="J_FB"]')).to_have_attribute("data-level", "SHORT")
    assert page.locator(".patch-wires [data-conflict=short]").count() >= 2
    page.keyboard.press("Escape")
    connect("Qpold", "J_FB")
    expect(wires).to_have_count(2)
    expect(banner).to_be_hidden()
    reset.press("Enter")
    expect(wires).to_have_count(0)
    connect("Qp", "J_FB")
    connect("Q", "K_FB")
    check.press("Enter")
    expect(banner).to_contain_text("OSCILLATION")
    assert page.locator(".patch-wires [data-conflict=oscillation]").count()
    page.keyboard.press("Escape")
    reset.press("Enter")
    page.locator('[data-port="Qpold"]').tap()
    page.locator('[data-port="J_FB"]').tap()
    page.locator('[data-port="Qold"]').press("Enter")
    page.locator('[data-port="K_FB"]').press("Space")
    # Separate crossed feedback wires may cross at a point, but cannot share a drawn leg.
    assert wires.evaluate_all("""([a, b]) => {
      const samples = path => Array.from({length: Math.ceil(path.getTotalLength()/2) + 1},
        (_, i) => path.getPointAtLength(i * 2));
      const second = samples(b);
      return samples(a).filter(p => second.some(q => Math.hypot(p.x-q.x, p.y-q.y) < 2)).length < 6;
    }""")
    check.press("Enter")
    expect(page.locator("#step-complete-bar")).to_be_visible()
    page.locator("[data-bonus-trigger]").tap()
    expect(wires).to_have_count(0)
    connect("Qpold", "J_FB")
    connect("Qold", "K_FB")
    check.press("Enter")
    expect(page.locator("#complete-label")).to_contain_text("재도전 완료")
    assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth")


def test_twin_diff_browser_displays_first_divergence_and_grades_chain(patch_and_diff_lesson, mobile_workspace, tmp_path):
    page, expect = mobile_workspace
    page.goto(render_workbench(patch_and_diff_lesson, tmp_path).as_uri())
    choose_step(page, "s-diff")
    unlock_patch_or_diff(page)
    page.locator('[data-diff-scenario="same"]').tap()
    page.locator("#check-answer").press("Enter")
    expect(page.locator("#counterexample-banner")).to_contain_text("두 값이 같습니다")
    page.keyboard.press("Escape")
    page.locator('[data-diff-scenario="split"]').press("Enter")
    result = page.locator("#diff-result")
    for evidence in ("첫 차이", "t1", "stored = 1", "pin = Z"):
        expect(result).to_contain_text(evidence)
    page.locator("#check-answer").press("Enter")
    expect(page.locator('[data-chain-slot="0"]')).to_have_attribute("data-mismatch", "")
    page.keyboard.press("Escape")
    for index, option in enumerate(("0", "1", "0")):
        select = page.locator(f'[data-chain-slot="{index}"]')
        assert select.bounding_box()["height"] >= 44
        select.select_option(option)
    choose_step(page, "s-patch")
    choose_step(page, "s-diff")
    expect(result).to_contain_text("pin = Z")
    page.locator("#check-answer").press("Enter")
    expect(page.locator("#step-complete-bar")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth === document.documentElement.clientWidth")


@pytest.fixture
def legacy_d_latch():
    return {
        "experiment": 6, "topic_id": "t-d-latch", "model_id": "d-latch", "chip": "74HC00",
        "title": "래치", "link_label": "래치 열기",
        "pins": [{"number": 1, "label": "D", "role": "input"}, {"number": 2, "label": "E", "role": "input"},
                 {"number": 3, "label": "Q", "role": "output"},
                 {"number": 4, "label": "Q′", "role": "output", "complement_of": "Q"}],
        "traces": ["D", "E", "Q"], "default_probes": ["D", "Q"],
        "presets": {"follow": {"D": 0, "E": 1, "Q": 0}},
        "tasks": [{"id": "follow", "title": "입력 변경", "prompt": "출력은?",
                   "options": ["0", "1"], "answer": 1, "feedback": "D를 따릅니다.",
                   "steps": [{"pin": "D", "value": 1, "label": "D를 1로"}]}],
        "truth_table": {"title": "래치", "reference": "T2", "columns": ["D", "E", "Q"],
                        "rows": [{"id": "set", "label": "세트", "cells": ["1", "1", "1"]}]},
        "sources": [{"path": "보고서/실험06/체크리스트/명세.md", "section": "T2"}],
    }


def test_multi_topic_attach_mixed_reviewed_registry_and_standalone(base_lesson, legacy_d_latch, tmp_path):
    from scripts.lab import interactive, standalone_note

    lesson, manifest = base_lesson
    extras = ["t-edge", "t-d-latch"]
    lesson["extra_topic_ids"] = extras
    manifest["topics"].extend({"id": topic} for topic in extras)
    repo = tmp_path / "repo"
    skill = repo / interactive.SKILL
    shutil.copytree(ROOT / interactive.SKILL / "assets", skill / "assets")
    shutil.copytree(ROOT / interactive.FONT_VENDOR / "pretendard", repo / interactive.FONT_VENDOR / "pretendard")
    lessons = skill / "lessons"
    authors = lessons / "06"
    authors.mkdir(parents=True)
    legacy = {**legacy_d_latch, "schema_version": 1}
    interactive.write_json(lessons / "06.json", legacy)
    author = authors / "latch-pack.json"
    interactive.write_json(author, lesson)
    for source in legacy["sources"] + lesson["sources"]:
        dest = repo / source["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / source["path"], dest)
    folder = tmp_path / "실험06"
    folder.mkdir()
    note = folder / "실험06_실험설명.html"
    note.write_text("".join(f'<article class="topic" id="{t["id"]}"><h3>절</h3></article>'
                            for t in manifest["topics"]), encoding="utf-8")
    problems = folder / "실험06_문제설명.html"
    problems.write_bytes(b'<article id="q-74hc76">Q</article>\r\n')
    paths = interactive.attach(repo, folder, manifest)
    assert [p.name for p in paths] == ["실험06_인터랙티브_74HC00.html", "실험06_인터랙티브_latch-pack.html"]
    lab = paths[1].name
    v2_html = paths[1].read_text(encoding="utf-8")
    assert 'href="실험06_문제설명.html' not in v2_html
    assert 'href="실험06_실험설명.html' not in v2_html
    assert 'href="실험06_실험설명.html' in paths[0].read_text(encoding="utf-8")
    assert problems.read_bytes() == b'<article id="q-74hc76">Q</article>\r\n'
    initial = note.read_bytes()
    for index, article in enumerate(initial.decode().split("</article>")[:-1]):
        href = lab if index == 0 else f"{lab}#{extras[index-1]}"
        assert f'data-interactive-lab="latch-pack" href="{href}"' in article
    assert initial.count(b'data-interactive-lab=') == 4
    with pytest.raises(ValueError, match="검증 기록"):
        interactive.attach(repo, folder, manifest, reviewed_only=True)
    evidence = folder / ".pack/자료_인터랙티브"
    for manuscript, key in ((lessons / "06.json", "d-latch"), (author, "latch-pack")):
        interactive.write_json(manuscript.with_suffix(".verification.json"), {
            "basis": interactive.read_json(evidence / key / "verification.json"),
            "checks": {name: {"status": "pass"} for name in interactive.REQUIRED_CHECKS},
        })
    interactive.attach(repo, folder, manifest, reviewed_only=True)
    assert note.read_bytes() == initial
    assert interactive.check_attachment(folder, manifest, root=repo) == []
    note.write_bytes(initial.replace(b'#t-edge"', b'#t-d-latch"', 1))
    assert interactive.check_attachment(folder, manifest)
    note.write_bytes(initial)
    exported = standalone_note.build(folder, "실험설명")
    assert exported.count('<span data-interactive-lab=') == 4
    assert standalone_note.leftovers(exported) == []
    author.unlink()
    interactive.attach(repo, folder, manifest, reviewed_only=True)
    assert not paths[1].exists() and not (evidence / "latch-pack").exists()
    assert note.read_bytes().count(b'data-interactive-lab=') == 1
    assert interactive.check_attachment(folder, manifest, root=repo) == []


def test_v2_rejects_unnamed_authored_and_staged_registration(base_lesson, tmp_path):
    from scripts.lab import interactive

    lesson, manifest = base_lesson
    interactive.write_json(tmp_path / "06.json", lesson)
    with pytest.raises(ValueError, match="ID"):
        list(interactive.registered_lessons(tmp_path, manifest))
    interactive.write_json(tmp_path / "lesson.json", lesson)
    interactive.write_json(tmp_path / "verification.json", {})
    with pytest.raises(ValueError, match="ID"):
        interactive.published_attachment(tmp_path, manifest)


@pytest.mark.parametrize("version", [3, True, "2"])
def test_load_rejects_unknown_schema_even_for_valid_legacy_lesson(tmp_path, legacy_d_latch, version):
    from scripts.lab import interactive

    interactive.write_json(tmp_path / "lesson.json", {**legacy_d_latch, "schema_version": version})
    with pytest.raises(ValueError, match="schema_version"):
        interactive.load_lesson(tmp_path / "lesson.json", {"experiment": 6, "topics": [{"id": "t-d-latch"}]})

def test_load_rejects_non_object_before_dispatch(tmp_path):
    from scripts.lab import interactive

    interactive.write_json(tmp_path / "lesson.json", [])
    with pytest.raises(ValueError, match="원고"):
        interactive.load_lesson(tmp_path / "lesson.json", {"experiment": 6})


@pytest.mark.parametrize("operation", ["attach", "check"])
@pytest.mark.parametrize("replacement", [
    None,
    """<article data-inner='id="q-74hc76"' id="q-other"><!-- <section id="q-74hc76"></section> --></article>""",
    '<template><h2 id="q-74hc76">복제 전 원형</h2></template>',
], ids=["missing-file", "fake-anchor", "inert-template"])
def test_reviewed_problem_links_require_a_published_target(base_lesson, tmp_path, monkeypatch, operation, replacement):
    from scripts.lab import interactive

    lesson, manifest = base_lesson
    author = tmp_path / "indexed.json"
    interactive.write_json(author, lesson)
    monkeypatch.setattr(interactive, "registered_lessons", lambda directory, mf: [
        (author, interactive.Attachment(interactive.load_lesson(author, mf), "indexed"))])
    folder = tmp_path / "실험06"
    folder.mkdir()
    note = folder / "실험06_실험설명.html"
    note.write_text('<article class="topic" id="t-74hc76"></article>', encoding="utf-8")
    explanation = folder / "실험06_문제설명.html"
    explanation.write_text("<main><h2 id='q-74hc76'>문제</h2></main>", encoding="utf-8")
    interactive.attach(ROOT, folder, manifest)
    provenance = folder / ".pack/자료_인터랙티브/indexed/verification.json"
    interactive.write_json(author.with_suffix(".verification.json"), {
        "basis": interactive.read_json(provenance),
        "checks": {name: {"status": "pass"} for name in interactive.REQUIRED_CHECKS},
    })
    interactive.attach(ROOT, folder, manifest, reviewed_only=True)
    assert interactive.check_attachment(folder, manifest, ROOT) == []
    if replacement is None:
        explanation.unlink()
    else:
        explanation.write_text(replacement, encoding="utf-8")

    def snapshot():
        return {p: (p.stat().st_mtime_ns, interactive.digest(p)) for p in folder.rglob("*") if p.is_file()}

    before = snapshot()
    if operation == "attach":
        with pytest.raises(ValueError, match="문제설명"):
            interactive.attach(ROOT, folder, manifest, reviewed_only=True)
    else:
        errors = interactive.check_attachment(folder, manifest)
        assert errors and "문제설명" in errors[0]
    assert snapshot() == before


@pytest.mark.parametrize("kind,expected", [
    ("AND", "0001"), ("NAND", "1110"), ("OR", "0111"), ("NOR", "1000"),
    ("XOR", "0110"), ("NOT", "10"), ("BUF", "01"),
])
def test_gate_truth_rows_in_both_evaluators(kind, expected):
    # Rows are ordered 00, 01, 10, 11 for binary gates and 0, 1 for unary gates.
    names = ["A"] if len(expected) == 2 else ["A", "B"]
    net = {"inputs": names, "gates": [{"id": "gate", "kind": kind, "in": names, "out": "Y"}]}
    rows = [{"A": n} if len(names) == 1 else {"A": n >> 1, "B": n & 1} for n in range(len(expected))]
    py_levels = [interactive_v2.eval_gate_net_py(net, [], row)["nets"]["Y"] for row in rows]
    js_levels = run_engine("console.log(JSON.stringify(args[1].map(row => "
                           "engine.evalGateNet(args[0], [], row).nets.Y)));", net, rows)
    assert (py_levels, js_levels) == (list(expected), list(expected))


def pilot_lesson(name):
    return json.loads((ROOT / ".claude/skills/logic-lab-interactive/lessons/06" / f"{name}.json").read_bytes())


@pytest.mark.parametrize("lesson_id", ["74hc76-trace", "latch-to-jk-patch"])
def test_binary_trace_choices_grade_and_restore_each_cell(mobile_workspace, tmp_path, lesson_id):
    page, expect = mobile_workspace
    lesson = pilot_lesson(lesson_id)
    step = lesson["steps"][0]
    page.goto(render_workbench(lesson, tmp_path).as_uri())
    for cue in step["phase1"]["required_cues"]:
        page.locator(f'[data-cue-id="{cue}"]').tap()
    choose_quiz_answer(page, index=step["phase1"]["start_answer"])
    page.locator("#phase1-submit").tap()

    def choice(index, bit):
        return groups.nth(index).get_by_role("button", name=f" = {bit}", exact=False)

    check = page.locator("#check-answer")
    banner = page.locator("#counterexample-banner")
    groups = page.locator(".bit-choices")
    phases = [step["phase2"]]
    if "phase3_variant" in step:
        phases.append({**step["phase2"], **step["phase3_variant"]})
    for phase_no, phase in enumerate(phases, start=2):
        answers = [str(row["expected"][col]) for row in phase["rows"]
                   for col in phase["columns"] if col in phase["editable_cols"]]
        expect(page.locator("#wb-root")).to_have_attribute("data-phase", str(phase_no))
        expect(groups).to_have_count(len(answers))
        expect(page.locator("[data-bit]")).to_have_count(2 * len(answers))
        expect(page.locator(".keypad, [data-bit][aria-pressed=true]")).to_have_count(0)
        check.tap()
        expect(banner).to_contain_text("빈칸")
        expect(groups.first).to_have_attribute("data-mismatch", "")
        page.keyboard.press("Escape")

        first = answers[0]
        wrong = str(1 - int(first))
        choice(0, wrong).tap()
        expect(choice(0, wrong)).to_have_attribute("aria-pressed", "true")
        check.tap()
        expect(banner).to_contain_text(f"입력한 값 {wrong}")
        page.keyboard.press("Escape")
        choice(0, first).tap()
        expect(choice(0, first)).to_have_attribute("aria-pressed", "true")
        expect(choice(0, wrong)).to_have_attribute("aria-pressed", "false")
        choose_step(page, lesson["steps"][1]["id"])
        choose_step(page, step["id"])
        expect(choice(0, first)).to_have_attribute("aria-pressed", "true")
        expect(page.locator("[data-bit][aria-pressed=true]")).to_have_count(1)

        choice(1, "0").focus()
        for index, bit in enumerate(answers[1:], start=1):
            page.keyboard.press(bit)
            expect(choice(index, bit)).to_have_attribute("aria-pressed", "true")
            expect(choice(index + 1, "0") if index + 1 < len(answers) else choice(index, bit)).to_be_focused()
        check.tap()
        expect(page.locator("#step-complete-bar")).to_be_visible()
        if phase_no == 2 and len(phases) > 1:
            page.locator("[data-bonus-trigger]").tap()
    if len(phases) > 1:
        expect(page.locator("#step-complete-bar")).to_contain_text("재도전 완료")


def _jk_feedback_patch_step():
    return {
        "id": "jk-feedback-patch",
        "template": "block-patch",
        "phase2": {
            "candidate_ports": {"sources": ["Qold", "Qpold", "Q", "Qbar"], "targets": ["J_FB", "K_FB"]},
            "net": {
                "inputs": ["J", "K", "E", "sample", "sample_p"],
                "gates": [
                    {"id": "q-old", "kind": "BUF", "in": ["sample"], "out": "Qold"},
                    {"id": "qb-old", "kind": "BUF", "in": ["sample_p"], "out": "Qpold"},
                    {"id": "j", "kind": "NAND", "in": ["J", "E", "J_FB"], "out": "Sn"},
                    {"id": "k", "kind": "NAND", "in": ["K", "E", "K_FB"], "out": "Rn"},
                    {"id": "q", "kind": "NAND", "in": ["Sn", "Qbar"], "out": "Q"},
                    {"id": "qb", "kind": "NAND", "in": ["Rn", "Q"], "out": "Qbar"},
                ],
                "complement_pairs": [["Q", "Qbar"]],
            },
            "expected_wires": [["Qpold", "J_FB"], ["Qold", "K_FB"]],
            "testbench": [
                {"inputs": {"J": 1, "K": 1, "E": 1, "sample": 0, "sample_p": 1}, "prev": {"Q": 0, "Qbar": 1, "Sn": 1, "Rn": 1}, "expected": {"Q": 1, "Qbar": 0}},
                {"inputs": {"J": 1, "K": 1, "E": 1, "sample": 1, "sample_p": 0}, "prev": {"Q": 1, "Qbar": 0, "Sn": 1, "Rn": 1}, "expected": {"Q": 0, "Qbar": 1}},
                {"inputs": {"J": 0, "K": 0, "E": 1, "sample": 1, "sample_p": 0}, "prev": {"Q": 1, "Qbar": 0, "Sn": 1, "Rn": 1}, "expected": {"Q": 1, "Qbar": 0}},
                {"inputs": {"J": 0, "K": 1, "E": 1, "sample": 1, "sample_p": 0}, "prev": {"Q": 1, "Qbar": 0, "Sn": 1, "Rn": 1}, "expected": {"Q": 0, "Qbar": 1}},
                {"inputs": {"J": 1, "K": 0, "E": 1, "sample": 0, "sample_p": 1}, "prev": {"Q": 0, "Qbar": 1, "Sn": 1, "Rn": 1}, "expected": {"Q": 1, "Qbar": 0}},
                {"inputs": {"J": 1, "K": 1, "E": 0, "sample": 0, "sample_p": 1}, "prev": {"Q": 0, "Qbar": 1, "Sn": 1, "Rn": 1}, "expected": {"Q": 0, "Qbar": 1}},
            ],
        },
    }


@pytest.mark.parametrize("step_id,wires,missing", [
    ("jk-feedback-patch", [["Qold", "K_FB"]], ["J_FB"]),
    ("jk-feedback-patch", [], ["J_FB", "K_FB"]),
    ("d-latch-synth", [["Dbar", "R"]], ["S"]),
    ("d-latch-synth", [], ["S", "R"]),
    ("d-latch-synth", [["Dbar", "S"]], ["R"]),
    ("jk-feedback-patch", [["Qold", "J_FB"]], ["K_FB"]),
    ("t-from-jk-patch", [], ["J", "K"]),
])
def test_partial_pilot_identifies_open_terminal_and_indeterminate_output(step_id, wires, missing):
    step = _jk_feedback_patch_step() if step_id == "jk-feedback-patch" else next(
        s for s in pilot_lesson("latch-to-jk-patch")["steps"] if s["id"] == step_id
    )
    phase = step["phase2"]
    vector = phase["testbench"][0]
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0], {wires:args[1]})));", step, wires)
    assert result["status"] == "incorrect"
    assert result["firstMismatch"]["missingTargets"] == missing
    assert "연결" in result["reason"]
    assert result["highlightNets"]["Q"] == "미정"
    assert all(result["highlightNets"][target] == "미연결" for target in missing)
    assert interactive_v2.eval_gate_net_py(phase["net"], wires, vector["inputs"], vector.get("prev"))["status"] == "ok"


def test_partial_pilot_preserves_later_vector_with_physical_short():
    step = next(s for s in pilot_lesson("latch-to-jk-patch")["steps"] if s["id"] == "t-from-jk-patch")
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0], {wires:args[1]})));",
                        step, [["one", "J"], ["T", "J"]])
    assert result["status"] == "short"
    assert result["firstMismatch"]["vectorIndex"] == 2
    assert set(result["firstMismatch"]["conflictNets"]) == {"T", "one", "J"}


def test_async_wave_draws_first_input_edge_only_for_declared_initial_values(mobile_workspace, tmp_path):
    page, _ = mobile_workspace
    lesson = pilot_lesson("74hc76-trace")
    step = next(s for s in lesson["steps"] if s["id"] == "async-edge-wave")
    page.goto(render_workbench(lesson, tmp_path).as_uri())
    choose_step(page, "async-edge-wave")
    for cue in step["phase1"]["required_cues"]:
        page.locator(f'[data-cue-id="{cue}"]').click()
    choose_quiz_answer(page, index=step["phase1"]["start_answer"])
    page.locator("#phase1-submit").click()

    def first_segment(pin):
        row = page.get_by_role("rowheader", name=pin, exact=True).locator("..")
        return row.locator("td").first.locator("path").evaluate("""p => {
            const start = p.getPointAtLength(0), end = p.getPointAtLength(p.getTotalLength());
            return [start.x, start.y, end.y];
        }""")

    x, start, end = first_segment("PR")
    assert 0 < x < 4 and start < end
    for pin in ("J", "K"):
        _, start, end = first_segment(pin)
        assert start == end


def test_patch_validation_and_grading_distinguish_unknown_buffer_from_disabled_driver(base_lesson):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step["diagram"]["nodes"] = [{"id": "ports", "ports": [{"id": "D"}, {"id": "I"}]}]
    step.update(template="block-patch", phase2={
        "candidate_ports": {"sources": ["D"], "targets": ["I"]}, "expected_wires": [["D", "I"]],
        "net": {"inputs": ["D"], "gates": [
            {"id": "buf", "kind": "BUF", "in": ["open"], "out": "Q"},
            {"id": "tri", "kind": "TRI_HIGH", "in": ["I", "D"], "out": "BUS"},
        ]},
        "testbench": [{"inputs": {"D": 0}, "expected": {"BUS": "Z", "Q": "Z"}}],
    })
    with pytest.raises(ValueError, match="expected.Q"):
        interactive_v2.load_lesson_v2(lesson, manifest)
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0], {wires:[['D','I']]})));", step)
    assert result["firstMismatch"]["col"] == "Q"
    assert result["highlightNets"]["BUS"] == "Z"
    assert result["highlightNets"]["Q"] == "미정"


@pytest.mark.parametrize("seed", [{}, {"Y": 1}])
def test_partial_patch_preserves_an_independent_inverter_loop(seed):
    step = {"template": "block-patch", "phase2": {
        "net": {"inputs": ["D"], "gates": [
            {"id": "buffer", "kind": "BUF", "in": ["open"], "out": "Q"},
            {"id": "invert", "kind": "NOT", "in": ["Y"], "out": "Y"},
        ]},
        "candidate_ports": {"sources": ["D"], "targets": ["open"]}, "expected_wires": [["D", "open"]],
        "testbench": [{"inputs": {"D": 1}, "prev": seed, "expected": {"Q": 1}}],
    }}
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0], {wires:[]})));", step)
    assert result["status"] == "oscillation"
    assert result["firstMismatch"]["conflictNets"] == ["Y"]
    assert result["highlightNets"]["open"] == "미연결"
    assert result["highlightNets"]["Q"] == "미정"


def test_closed_feedback_stays_oscillating_with_unrelated_open_gate_input(patch_and_diff_lesson):
    step = patch_and_diff_lesson["steps"][0]
    phase = step["phase2"]
    phase["net"]["gates"].append({"id": "sense", "kind": "BUF", "in": ["open"], "out": "unused"})
    wires = [["Qp", "J_FB"], ["Q", "K_FB"]]
    vector = phase["testbench"][0]
    result = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0],{wires:args[1]})));", step, wires)
    assert result["status"] == "oscillation"
    assert {"Q", "Qp"} <= set(result["firstMismatch"]["conflictNets"])
    assert result["highlightNets"]["unused"] == "미정"
    assert interactive_v2.eval_gate_net_py(phase["net"], wires, vector["inputs"], vector["prev"])["status"] == "oscillation"


@pytest.mark.parametrize("drive_masked_input", [False, True])
def test_known_or_output_masks_open_input_before_closed_jk_loop(patch_and_diff_lesson, drive_masked_input):
    step = patch_and_diff_lesson["steps"][0]
    phase = step["phase2"]
    net, vector = phase["net"], phase["testbench"][0]
    net["gates"].append({"id": "mask", "kind": "OR", "in": ["open", "C"], "out": "alwaysOne"})
    for gate in net["gates"]:
        if gate["id"] in ("j", "k"):
            gate["in"].append("alwaysOne")
    vector["prev"]["alwaysOne"] = 1
    if drive_masked_input:
        net["wires"] = [["sample", "open"]]
    wires = [["Qp", "J_FB"], ["Q", "K_FB"]]
    args = [net, wires, vector["inputs"], vector["prev"]]
    js = run_engine("console.log(JSON.stringify(engine.evalGateNet(...args)));", *args)
    py = interactive_v2.eval_gate_net_py(*args)
    assert (js["status"], py["status"]) == ("oscillation", "oscillation")
    assert set(js["conflictNets"]) == set(py["conflict_nets"]) >= {"Q", "Qp"}
    assert js["nets"]["alwaysOne"] == py["nets"]["alwaysOne"] == "1"


@pytest.mark.parametrize("prewired", [False, True])
def test_patch_accepts_connected_passive_z_and_identifies_untouched_terminal(base_lesson, prewired):
    lesson, manifest = base_lesson
    step = lesson["steps"][0]
    step["diagram"]["nodes"] = [{"id": "ports", "ports": [{"id": pin} for pin in ("D", "FLOAT", "SENSE")]}]
    wire = [["FLOAT", "SENSE"]]
    step.update(template="block-patch", phase2={
        "net": {"inputs": ["D"], "nets": ["FLOAT", "SENSE"], "gates": [], "wires": wire if prewired else []},
        "candidate_ports": {"sources": ["FLOAT", "D"], "targets": ["SENSE"]}, "expected_wires": wire,
        "testbench": [{"inputs": {"D": 1}, "expected": {"SENSE": "Z"}}],
    })
    interactive_v2.load_lesson_v2(lesson, manifest)
    open_result, connected = run_engine(
        "console.log(JSON.stringify([[],args[1]].map(wires=>engine.gradeStep(args[0],{wires}))));", step, wire)
    if prewired:
        assert open_result["ok"]
    else:
        assert open_result["firstMismatch"]["missingTargets"] == ["SENSE"]
    assert connected["ok"]


def test_jk_hold_and_later_live_loop_are_distinct_with_an_open_target():
    step = _jk_feedback_patch_step()
    phase = step["phase2"]
    hold = phase["testbench"][4]  # J=1, K=0, Qold=0 forces both front NAND outputs to 1.
    args = [phase["net"], [["Qold", "J_FB"]], hold["inputs"], hold["prev"]]
    js = run_engine("console.log(JSON.stringify(engine.evalGateNet(...args)));", *args)
    py = interactive_v2.eval_gate_net_py(*args)
    assert js["status"] == py["status"] == "ok"
    assert (js["nets"]["Q"], js["nets"]["Qbar"]) == (py["nets"]["Q"], py["nets"]["Qbar"]) == ("0", "1")

    wires = [["Q", "J_FB"], ["Qbar", "J_FB"]]
    loop = run_engine("console.log(JSON.stringify(engine.gradeStep(args[0],{wires:args[1]})));", step, wires)
    assert loop["status"] == "oscillation"
    assert loop["firstMismatch"]["vectorIndex"] == 2
