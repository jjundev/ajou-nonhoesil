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
