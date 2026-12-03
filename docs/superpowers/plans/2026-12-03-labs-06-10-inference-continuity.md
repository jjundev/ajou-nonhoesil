# 실험06~10 복습노트 추론 단절 재발 방지 및 일괄 수정 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 논리회로실험 학습팩 스킬과 빌드 검사기를 강화해 추론 단절·표기 충돌·그림 괴리의 재발을 막고, 병렬 워커로 `실험06~10`의 정본 소스·SVG·문제설명·발행 HTML/MD를 새 기준에 맞게 일괄 수정·검증·발행한다.

**Architecture:** 1단계에서 스킬 정본(`.claude/skills/logic-lab-review-pack/`, `.claude/skills/logic-lab-problem-explain/`)과 `scripts/lab/review_pack/note_reading.py` 자동 검사를 선행 반영해 기준을 고정한다. 2단계에서 5개 병렬 워커가 각 실험의 독립 소스(`docs/learning-pack-source/실험06~10/`)를 수정하고 `import-bank → build_run.py → build → (06~09) explain-stage --problem-panel → check` 및 브라우저·SVG 검증을 고유 `tmp/review-pack/` 스테이지에서 병렬 완료한다. 3단계에서 메인 에이전트가 `실험06→10`을 순차 `publish`하고 전체 회귀 `pytest`를 통과시킨다.

**Tech Stack:** Python 3.14 (`.venv/bin/python`), `scripts.lab.review_pack` CLI, Playwright, pytest, SVG (`note_schematic`), KaTeX/HTML5.

**Spec:** 대화 내 `/grill-yourself` 설계 확정본 (결정 #1~#5 확정, #6=`상+중 전체 수정`, #7=`스킬 문서 + note_reading.py 자동 검사`, #8=`기존 review_pack build 파이프라인 사용` 기본 확정).

## Global Constraints

- 모든 Python CLI·테스트는 저장소 루트(`/Users/hyunjun_macbook_pro/Documents/Univ/논회실`)에서 `.venv/bin/python`으로 실행한다.
- `.agents/skills/logic-lab-review-pack`과 `.agents/skills/logic-lab-problem-explain`은 `../../.claude/skills/*` 심볼릭 링크이므로 `.claude/skills/` 정본만 편집한다.
- HTML(`복습노트/실험NN/*.html`)만 직접 수정하지 않고 반드시 정본 소스(`docs/learning-pack-source/실험NN/`)와 SVG 생성기를 수정한 뒤 파이프라인으로 재빌드한다.
- `실험06~09`는 `explanation_render.py:16`(`PROBLEM_PANEL_FIRST_EXPERIMENT = 10`) 때문에 `review_pack build` 직후 반드시 `explain-stage --problem-panel`로 2차 스테이지를 만들어 문제 패널 자산(`explanation-panel.css`/`.js`)을 유지한다.
- `실험06`의 요약 정본은 `복습노트/실험06/.pack/sections/note-summaries.json`, 문제설명 정본은 `docs/learning-pack-source/실험06/explanations.py`다.
- `실험08`은 직전 커밋 `75ee3f5d`(`T=0`/`T=1`, `J=K=T` 보강)이 `docs/learning-pack-source/실험08/content.py`에 미반영이므로 수정 시작 시 반드시 먼저 역반영한다.
- 모든 `RUN`·`STAGE`는 기존 폴더를 재사용하지 않고 고유 경로(`tmp/review-pack/실험NN-cont-r1`, `...-s1`, `...-s2`)를 쓴다.
- 원문 자료(`강의노트/`, `문제은행/`, `보고서/`)와 기존 `실험NN_확인문제.html`, `실험06_인터랙티브_*.html`은 훼손하지 않는다.
- 5개 워커는 수정·빌드·검증까지만 병렬 실행하고, `publish`는 공유 `복습노트/.vendor/` 경합 방지를 위해 메인 에이전트가 순차 실행한다.

## Review Focus

- **한글 조사가 붙은 신호명(`PR과`, `LT는`)과 LaTeX 매크로(`\mathrm{PR}`, `\overline{LT}`, `R_0`) 오탐/미탐:** `note_reading.py`가 ASCII 경계와 LaTeX 정규화를 쓰지 않으면 정상 본문을 누락으로 오탐하거나 실제 누락을 놓친다 → Task 2 단위 테스트로 고정.
- **`헷갈리지 마요`(`ul.sum-traps`) 대비 용어 오탐:** `Active High` 같은 대비 주의 문구는 `ul.sum-traps`에 본문과 다른 극성으로 등장할 수 있으므로 검사는 `ul.sum-rules`에만 적용해야 한다 → Task 2 단위 테스트로 고정.
- **`실험08` `75ee3f5d` 회귀 유실:** `content.py`에서 재빌드할 때 `J=K=T`·`T=0` 보강 문장이 빠질 수 있다 → Task 5 빌드 산출물 검증 단계에서 명시 확인.
- **`실험06~09` 문제 패널 자산 탈락:** `build`만 실행하고 `explain-stage --problem-panel`을 생략하면 `explanation-panel.css`/`.js`가 사라진다 → Tasks 3~6의 2차 스테이지 단계와 Task 8 `test_review_pack_problem_panel.py`로 고정.
- **발행 시 보조 파일(`실험NN_확인문제.html`, `실험06_인터랙티브_*.html`) 및 `실험06` `note-summaries.json` 정합성 유실:** 요약 JSON과 `sections.py`가 어긋나거나 `publish` 후 사용자 파일이 누락될 수 있다 → Task 3 요약 동기화와 Task 8 발행 후 파일·`check_pack`·`pytest` 검증으로 고정.

---

## File Structure

- **스킬 정본 (Task 1)**
  - `.claude/skills/logic-lab-review-pack/references/authoring.md` — 4대 추론 연속성 규칙 및 회로도 대조 기준 추가
  - `.claude/skills/logic-lab-review-pack/references/verification.md` — 토픽 전체 블라인드 통독 감사 체크리스트 추가
  - `.claude/skills/logic-lab-review-pack/SKILL.md` — 추론 연속성·통독 감사 규칙 요약 연결
  - `.claude/skills/logic-lab-problem-explain/references/authoring.md` — 실험설명↔문제설명 용어·극성·모델 일관성 규칙 추가
  - `.claude/skills/logic-lab-problem-explain/references/verification.md` — 실험설명과 물리 원인/용어 대조 항목 추가
- **기계적 검사기 & 테스트 (Task 2)**
  - `scripts/lab/review_pack/note_reading.py` — `reading_structure_errors`에 요약↔본문 신호·키워드·오버바 표기 검사 추가
  - `tests/test_review_pack_note_reading.py` — 신규 규칙의 양성/음성/경계 테스트 추가
- **실험06~10 정본 소스 (Tasks 3~7, 병렬 소유권 완전 분리)**
  - Task 3 (`실험06`): `docs/learning-pack-source/실험06/{sections.py,figs.py,explanations.py,problem-explanations/*.html,검증결과.md}` + `복습노트/실험06/.pack/sections/note-summaries.json`
  - Task 4 (`실험07`): `docs/learning-pack-source/실험07/{content.py,figures.py,problem-explanations/q-jkff.html,problem-explanations/q-qp-e07-tf-04.html,검증결과.md}`
  - Task 5 (`실험08`): `docs/learning-pack-source/실험08/{content.py,figures.py,problem-explanations/q-xbit-ymod.html,problem-explanations/q-qp-e08-short-02.html,검증결과.md}`
  - Task 6 (`실험09`): `docs/learning-pack-source/실험09/{content.py,figures.py,questions.py,problem-explanations/q-apart1.html,problem-explanations/q-bpart1.html,problem-explanations/q-bpart0.html,problem-explanations/q-qp-e09-board-01.html,검증결과.md}`
  - Task 7 (`실험10`): `docs/learning-pack-source/실험10/{content.py,figures.py,problem-explanations/q-dac-operation.html,problem-explanations/q-qp-e10-tf-04.html,검증결과.md}`
- **발행 산출물 (Task 8, 순차 실행)**
  - `복습노트/실험06~10/` (HTML, `.pack/*.md`, `.pack/figures/*.svg`, `.pack/manifest.json`, `.pack/검증결과.md` 등)

---

### Task 1: 재발 방지 스킬 규칙 및 통독 감사 게이트 개정

**Files:**
- Modify: `.claude/skills/logic-lab-review-pack/references/authoring.md:33-43,73-77,90-97`
- Modify: `.claude/skills/logic-lab-review-pack/references/verification.md:7-13,26-31`
- Modify: `.claude/skills/logic-lab-review-pack/SKILL.md:70-75,95-103`
- Modify: `.claude/skills/logic-lab-problem-explain/references/authoring.md:23-35`
- Modify: `.claude/skills/logic-lab-problem-explain/references/verification.md:5-11`

**Interfaces:**
- Consumes: 없음 (독립 선행 작업)
- Produces: Tasks 3~7 워커가 준수하고 `검증결과.md`에 기록할 **추론 연속성 4대 규칙**과 **토픽 전체 블라인드 통독 감사** 계약.

- [ ] **Step 1: `logic-lab-review-pack/references/authoring.md` 보강**

`## 독자가 재현할 한 단계` 아래에 **추론 연속성 4대 규칙**을 명시한다:
1. **토픽 간 순방향 참조 금지:** 앞 토픽 본문·표·연습문제에서 뒤 토픽에 처음 정의되는 소자·핀·특성식·연결 구조를 전제하지 않는다(뒤에서 다룬다는 짧은 예고만 허용).
2. **동작 표·일반식 앞 4대 전제 필수:** 표·수식 **앞**에 ① 트리거 조건(상승/하강 엣지·레벨), ② 비트 순서(LSB/MSB 방향 — 같은 팩 안에서 방향이 바뀔 때 즉시 명시), ③ 내부 기본 동작·설계 동기(예: 5진 단 0~4 복귀, 2핀 AND 제어 구조, 7404+7405 채택 이유, JK 기본 4행 진리표와 $\overline{Q}$ 내장, wired-AND·드모르간), ④ 기초 행(`0→1→2` 등) 우선 전개 후 고난도 행·일반식 유도를 둔다.
3. **본문↔요약(`div.sum`)↔그림(SVG) 3자 정합성:** `ul.sum-rules`에 적는 모든 신호·핀·엣지·결론은 같은 토픽 본문에 먼저 근거가 있어야 하며, 본문에 "이름 위에 줄/윗줄"을 언급하면 실제 오버바/보수 표기를 함께 쓴다. 한 팩 안에서 동일 용어를 두 뜻으로 쓰지 않는다(예: `양전원`, `Set/Reset` vs `PR/CLR`).
4. `## 회로도 작도` 항목 1·5에 **SVG↔본문 1:1 대조 규칙** 추가: 본문 신호명과 그림 라벨 일치, 전원 핀 상하 방향 일치, 엣지 버블 표시, 외부 점퍼선과 칩 내부 배선의 시각적 구분, `칸` 같은 개념 용어 일치.

- [ ] **Step 2: `logic-lab-review-pack/references/verification.md` 및 `SKILL.md` 보강**

- `verification.md` 5번(`설명 충분성`)의 대표 행 1개 검수를 **토픽 전체 블라인드 통독 감사**로 확장한다: 수정·신규 토픽의 **모든 표·수식·그림·`div.sum`·연결 문항**을 위에서 아래로 읽으며 ① 앞 토픽 순방향 참조 0건, ② 표·수식 앞 4대 전제 구비, ③ 요약 전용 신호/조건 0건, ④ 그림 라벨·전원 방향·외부 결선 일치를 확인하고 `검증결과.md`에 기록한다.
- `verification.md` `## 실험설명 회로도 검증`에 전원 핀 상하 배치·외부 점퍼선 구분·미정의 라벨 0건 확인을 추가한다.
- `SKILL.md` 3절·5절에 위 규칙과 통독 감사 의무를 각 1~2문장으로 연결한다.

- [ ] **Step 3: `logic-lab-problem-explain/references/{authoring,verification}.md` 보강**

- `authoring.md` 2절에 **실험설명↔문제설명 정합성** 항목 추가: 실험설명에 정의되지 않은 용어(`setup/hold` 등)를 문제설명에서 단독 전제하지 않으며, 핀 이름(`PR/CLR`↔`SET/RESET`), 물리 원인(오픈 컬렉터 개방, 풀업 전압 강하), 비트 순서 전환, 금지 입력 상태(완성 결선도 점퍼 대기 위치)를 실험설명과 일치시킨다.
- `verification.md` 3절에 실험설명 본문과 용어·극성·물리 원인 충돌 여부 대조 항목을 추가한다.

- [ ] **Step 4: 심볼릭 링크 및 수정 내용 확인**

Run: `ls -l .agents/skills/logic-lab-review-pack .agents/skills/logic-lab-problem-explain && git diff --stat .claude/skills/`
Expected: 두 `.agents/skills/*`가 `../../.claude/skills/*`를 가리키며 5개 마크다운 파일만 수정됨.

- [ ] **Step 5: Commit**

```bash
git add .claude/skills/logic-lab-review-pack/ .claude/skills/logic-lab-problem-explain/
git commit -m "docs(skills): enforce inference continuity and cold-read audit rules"
```

---

### Task 2: `note_reading.py` 요약↔본문 정합성 및 오버바 자동 검사 추가 (TDD)

**Files:**
- Modify: `scripts/lab/review_pack/note_reading.py:1-61`
- Test: `tests/test_review_pack_note_reading.py:1-102`

**Interfaces:**
- Consumes: `scripts.lab.review_pack.html2md.Parser`, `reading_structure_errors(topic_id: str, html_text: str) -> list[str]` (호출처 `scripts/lab/review_pack/render.py:71`).
- Produces: 기존 `reading_structure_errors(topic_id: str, html_text: str) -> list[str]` 시그니처를 그대로 유지하면서 3가지 새 오류를 반환:
  1. `ul.sum-rules` `<b>...</b>`에 대입된 2자 이상 대문자 제어/핀 신호가 `div.layer` 본문에 없음 (`summary-only signal ...`)
  2. `ul.sum-rules`에 `SUMMARY_REQUIRED_TERMS = ('하강 엣지', '상승 엣지', 'Active Low', 'Active High', '오픈 컬렉터', '오픈 드레인', 'wired-AND')`가 등장했으나 `div.layer` 본문에 없음 (`summary-only term ...`)
  3. `div.layer` 본문에 `'이름 위에 줄'` 또는 `'윗줄'`이 등장했으나 같은 본문에 오버바/보수 표기(`\overline`, `\bar`, `′`, `\u0304`)가 없음 (`overbar mentioned without overbar/prime markup`)

- [ ] **Step 1: 실패하는 단위 테스트 작성**

`tests/test_review_pack_note_reading.py`에 아래 4개 테스트를 추가한다:

```python
def test_rejects_summary_only_signal_and_term():
    bad_sig = layer('제어 핀', GIST) + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>LT=L</b> → 전체 ON</li></ul></div>'
    assert any('LT' in e for e in reading_structure_errors('t', bad_sig))

    bad_term = layer('Toggle 동작', GIST) + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>하강 엣지</b> → 반전</li></ul></div>'
    assert any('하강 엣지' in e for e in reading_structure_errors('t', bad_term))


def test_summary_body_signal_normalization_and_korean_particles():
    ok = (
        layer('비동기 제어', '<p class="gist"><strong>PR과 CLR은 1로 둬요.</strong> R0(1)과 R0(2)도 해제해요.</p>')
        + '<div class="sum" hidden><p class="sum-label">외울 규칙</p>'
        + '<ul class="sum-rules"><li><b>$\\mathrm{PR}=1$, $\\overline{\\mathrm{CLR}}=1$, $R_0(1)=\\mathrm{H}$</b> → 동작</li></ul></div>'
    )
    assert reading_structure_errors('t', ok) == []


def test_traps_contrast_terms_do_not_trigger_rule_error():
    ok = (
        layer('래치', '<p class="gist"><strong>Active Low로 동작해요.</strong> S=0이면 켜져요.</p>')
        + '<div class="sum" hidden><p class="sum-label">외울 규칙</p><ul class="sum-rules"><li><b>Active Low</b> → 0에서 동작</li></ul>'
        + '<p class="sum-label sum-label-warn">헷갈리지 마요</p><ul class="sum-traps"><li>Active High와 헷갈리지 마요.</li></ul></div>'
    )
    assert reading_structure_errors('t', ok) == []


def test_rejects_overbar_claim_without_markup_and_accepts_with_markup():
    bad = layer('제어 핀', '<p class="gist"><strong>LT는 이름 위에 줄이 있어서 L일 때 눌려요.</strong></p>') + SUM.replace('S=0', 'LT=L')
    assert any('overbar' in e for e in reading_structure_errors('t', bad))

    ok = layer('제어 핀', '<p class="gist"><strong>$\\overline{\\mathrm{LT}}$는 이름 위에 줄이 있어서 L일 때 눌려요.</strong></p>') + SUM.replace('S=0', '$\\overline{\\mathrm{LT}}=\\mathrm{L}$')
    assert reading_structure_errors('t', ok) == []
```

- [ ] **Step 2: 테스트가 실패하는지 확인**

Run: `.venv/bin/python -m pytest tests/test_review_pack_note_reading.py -v`
Expected: `test_rejects_summary_only_signal_and_term`, `test_rejects_overbar_claim_without_markup_and_accepts_with_markup` FAIL.

- [ ] **Step 3: `scripts/lab/review_pack/note_reading.py` 최소 구현**

`note_reading.py`에 아래 상수·정규화 헬퍼와 `_summary_body_errors(topic_id: str, layers: list[Node], root: Node) -> list[str]`를 추가하고 `reading_structure_errors` 끝에서 호출한다:
- `SUMMARY_REQUIRED_TERMS = ('하강 엣지', '상승 엣지', 'Active Low', 'Active High', '오픈 컬렉터', '오픈 드레인', 'wired-AND')`
- `OVERBAR_CLAIMS = ('이름 위에 줄', '윗줄')`
- `OVERBAR_MARKS = ('\\overline', '\\bar', '′', '\u0304')`
- `_normalize_math(text: str) -> str`: `\mathrm{X}`·`\text{X}`·`\overline{X}`·`\bar{X}`를 반복 언래핑(`X`)하고 `([A-Za-z])_\{?([A-Za-z0-9]+)\}?` → `\1\2`로 평탄화.
- `ASSIGN_SIGNAL = re.compile(r'(?<![A-Za-z0-9])([A-Z][A-Za-z0-9]{1,5})(?:[′\']|\([0-9]+\))?\s*=')`
- `ul.sum-rules` 안의 `<b>` 텍스트에서만 `ASSIGN_SIGNAL`을 추출해 `(?<![A-Za-z0-9])TOKEN(?![A-Za-z0-9])`로 정규화된 `layers` 본문에서 검사하고, `ul.sum-rules` 전체 텍스트에 대해 `SUMMARY_REQUIRED_TERMS`를 본문 원문과 대조한다. `ul.sum-traps`는 검사 대상에서 제외한다.

- [ ] **Step 4: 단위 테스트 통과 확인**

Run: `.venv/bin/python -m pytest tests/test_review_pack_note_reading.py tests/test_review_pack_note_summary.py -v`
Expected: 전체 PASS.

- [ ] **Step 5: Commit**

```bash
git add scripts/lab/review_pack/note_reading.py tests/test_review_pack_note_reading.py
git commit -m "feat(review-pack): check summary-only signals, terms, and overbar markup"
```

---

### Task 3 (병렬 워커 A): `실험06` 추론 단절 수정 및 검증 스테이지 생성

**Files:**
- Modify: `docs/learning-pack-source/실험06/sections.py`
- Modify: `docs/learning-pack-source/실험06/figs.py` (6p NOT 지연 펄스 회로 미니 도식 추가 시)
- Modify: `docs/learning-pack-source/실험06/explanations.py`
- Modify: `docs/learning-pack-source/실험06/problem-explanations/q-p-76-trace.html` (및 `explanations.py` 동기화)
- Modify: `docs/learning-pack-source/실험06/검증결과.md`
- Modify: `복습노트/실험06/.pack/sections/note-summaries.json`

**Interfaces:**
- Consumes: Task 1 스킬 규칙, Task 2 `reading_structure_errors`.
- Produces: 검증 완료 스테이지 `tmp/review-pack/실험06-cont-s2` (Task 8 순차 `publish` 입력).

- [ ] **Step 1: `sections.py` 및 `note-summaries.json` 수정 (감사 발견 1~4 해소)**

1. **2페이지(`t-basics`)**: 아직 배우지 않은 D/JK/T 특성식(`Q(t)=J\overline{Q}+\overline{K}Q`)과 74HC76 강제 입력·유효 엣지 조건을 2페이지에서 제거하고, 해당 특성식과 유도 연결은 7페이지(`t-74hc76`) JK 진리표 아래로 이동한다. 2페이지는 NAND 진리표와 출력 되먹임 개념에 집중한다.
2. **6페이지(`t-level-edge`)**:
   - 시점별 표(`D F/F (↑)`) **앞**에 상승 엣지(`↑`, `0→1`)·하강 엣지(`↓`, `1→0`) 기호와 `setup/hold`(엣지 직전·직후 입력 안정 유지) 정의를 먼저 소개한다.
   - 7페이지에 나올 `74HC76 표의 CLK=0 행`·`PR=CLR=1`·`J=D, K=D'` 선행 참조를 제거하고, 6페이지 연습문제는 D 래치 vs 상승 엣지 D F/F 비교 문제로 자족화한다.
   - `race-around` 설명에서 JK 레벨 래치의 `Q→K쪽 3입력 NAND`, `Q'→J쪽 3입력 NAND` 되먹임 경로를 명시해 SR 래치와 왜 다른지 원리를 잇는다.
   - 교안 p5의 `CLK·NOT·게이트` 펄스 회로 설명이 그림 없이 부유하지 않도록 `figs.py`에 미니 블록 SVG를 추가해 삽입(또는 게이트 입출력 연결식을 명시)한다.
3. 수정한 토픽의 `복습노트/실험06/.pack/sections/note-summaries.json`을 `sections.py` 본문과 1:1 일치시킨다.

- [ ] **Step 2: `explanations.py` 및 `problem-explanations/q-p-76-trace.html` 동기화**

- `explanations.py`의 `q-p-76-trace` 8단계에서 직전 7단계 답(`Q=1`)과 혼선을 주는 괄호(`직전 Q=0과 ↓를 가정해도...`)를 `직전 상태가 무엇이든 CLR=0이면 즉시 Q=0`으로 명확히 고치고, standalone import로 `docs/learning-pack-source/실험06/problem-explanations/q-p-76-trace.html`과 바이트 일치하게 내보낸다(`logic-lab-problem-explain/SKILL.md:26`).

- [ ] **Step 3: 2단 빌드(문제 패널 보존) 및 `check_pack` 실행**

```bash
.venv/bin/python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험06/question-bank.json --run tmp/review-pack/실험06-cont-r1
.venv/bin/python docs/learning-pack-source/실험06/build_run.py tmp/review-pack/실험06-cont-r1 --pass --final
.venv/bin/python -m scripts.lab.review_pack build --root . --run tmp/review-pack/실험06-cont-r1 --stage tmp/review-pack/실험06-cont-s1
.venv/bin/python -m scripts.lab.review_pack explain-stage --folder tmp/review-pack/실험06-cont-s1 --author-root docs/learning-pack-source/실험06/problem-explanations --stage tmp/review-pack/실험06-cont-s2 --problem-panel
```
이후 `tmp/review-pack/실험06-cont-s2/.pack/manifest.json`의 `explanation_checks`를 실제 검토 후 `source_visual=pass, content=self_review, independent=not_run, browser=pass`로 기록하고, `검증결과.md`(및 `problem-explanations/검증결과.md`)에 통독 감사 기록을 남긴 뒤:
Run: `.venv/bin/python -m scripts.lab.review_pack check --folder tmp/review-pack/실험06-cont-s2`
Expected: `OK (mechanical checks only)` (exit 0).

- [ ] **Step 4: Playwright 브라우저·SVG 시각 검증**

`tmp/review-pack/실험06-cont-s2`를 로컬 HTTP로 열어 375px/1280px × light/dark에서 `실험06_실험설명.html`(2p, 6p, 7p)과 `실험06_문제설명.html`(문제 3, 8, 10, 13, `#panel-prob` 존재 확인)의 `pageerror=0`, `katex-error=0`, `naturalWidth > 0`, `scrollWidth <= innerWidth`를 확인한다.

---

### Task 4 (병렬 워커 B): `실험07` 추론 단절 수정 및 검증 스테이지 생성

**Files:**
- Modify: `docs/learning-pack-source/실험07/content.py`
- Modify: `docs/learning-pack-source/실험07/figures.py`
- Modify: `docs/learning-pack-source/실험07/problem-explanations/q-jkff.html`
- Modify: `docs/learning-pack-source/실험07/problem-explanations/q-qp-e07-tf-04.html`
- Modify: `docs/learning-pack-source/실험07/검증결과.md`

**Interfaces:**
- Consumes: Task 1 스킬 규칙, Task 2 `reading_structure_errors`.
- Produces: 검증 완료 스테이지 `tmp/review-pack/실험07-cont-s2` (Task 8 순차 `publish` 입력).

- [ ] **Step 1: `content.py` 및 `figures.py` 수정 (감사 발견 1~6 해소)**

1. **1~2페이지(`t-start`, `t-memory`)**: 직렬 입력 `S`와 비트 표기 방향(`Q0`가 왼쪽·첫 칸)을 처음 표에 등장하기 전에 먼저 정의한다. 2페이지 3비트 이동표 **앞**에 "모든 칸이 같은 CLK 선을 공유하고 앞 칸 Q가 다음 칸 입력으로 이어진다"는 연결 전제와 `setup/hold` 한 줄 설명을 넣는다.
2. **3페이지(`t-shift`) & `figures.py`(`shift.svg`)**:
   - `shift.svg`의 미정의 출력 라벨 `P0~P3`를 본문과 일치하는 `Q0~Q3`로 통일한다(또는 캡션과 함께 `Q0~Q3`를 주 라벨로 표기).
   - D F/F 기본 규칙(`유효 엣지마다 입력 D를 그대로 Q에 복사`)과 클록 삼각형(`>`)의 버블 유무로 상승/하강 엣지를 구분하는 법을 표·그림 앞에 명시한다.
3. **5페이지(`t-jk`)**:
   - `J=D, K=NOT D` 설명 **앞**에 JK 플립플롭 기본 4행 동작(00 유지, 01 Reset, 10 Set, 11 Toggle)을 먼저 제시한다.
   - JK 플립플롭에 보수 출력 $\overline{Q}$ 핀이 내장되어 있어 **2번째 칸부터는 별도 NOT 게이트 없이 앞 칸 $Q \to J$, $\overline{Q} \to K$로 직접 잇는다**는 구조와 추적 중간 단계($Q_0=1 \Rightarrow \overline{Q}_0=0 \Rightarrow J_1K_1=10$)를 명시한다.
   - 비동기 강제 입력의 명칭 대응 **`PR = $\overline{\text{SET}}$, CLR = $\overline{\text{RESET}}$`**을 명시하고, 동기 JK 동작(`Set`/`Reset`)과 비동기 강제 입력(`PR=0`/`CLR=0`)을 명확히 구분하며 `PR1·PR2`가 74HC76 1칩 내 2개 F/F의 핀 이름임을 밝힌다.

- [ ] **Step 2: `problem-explanations/{q-jkff,q-qp-e07-tf-04}.html` 용어 통일**

- 두 문항에서 74HC76 비동기 입력을 `PR($\overline{\text{SET}}$)·CLR($\overline{\text{RESET}}$)`로 실험설명 5페이지와 통일한다.

- [ ] **Step 3: 2단 빌드(문제 패널 보존) 및 `check_pack` 실행**

```bash
.venv/bin/python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험07/question-bank.json --run tmp/review-pack/실험07-cont-r1
.venv/bin/python docs/learning-pack-source/실험07/build_run.py tmp/review-pack/실험07-cont-r1 reviewed
.venv/bin/python -m scripts.lab.review_pack build --root . --run tmp/review-pack/실험07-cont-r1 --stage tmp/review-pack/실험07-cont-s1
.venv/bin/python -m scripts.lab.review_pack explain-stage --folder tmp/review-pack/실험07-cont-s1 --author-root docs/learning-pack-source/실험07/problem-explanations --stage tmp/review-pack/실험07-cont-s2 --problem-panel
```
`explanation_checks`와 `검증결과.md`를 실제 검증 결과로 갱신한 뒤:
Run: `.venv/bin/python -m scripts.lab.review_pack check --folder tmp/review-pack/실험07-cont-s2`
Expected: `OK (mechanical checks only)` (exit 0).

- [ ] **Step 4: Playwright 브라우저·SVG 시각 검증**

375px/1280px × light/dark에서 `실험07_실험설명.html`(2p, 3p `shift.svg`, 5p)과 `실험07_문제설명.html`(문제 4, 9, `#panel-prob`)의 렌더링·SVG 라벨·오류 0을 확인한다.

---

### Task 5 (병렬 워커 C): `실험08` 추론 단절 수정(5페이지 전면 재구성 포함) 및 검증 스테이지 생성

**Files:**
- Modify: `docs/learning-pack-source/실험08/content.py`
- Modify: `docs/learning-pack-source/실험08/figures.py`
- Modify: `docs/learning-pack-source/실험08/problem-explanations/q-xbit-ymod.html`
- Modify: `docs/learning-pack-source/실험08/problem-explanations/q-qp-e08-short-02.html`
- Modify: `docs/learning-pack-source/실험08/검증결과.md`

**Interfaces:**
- Consumes: Task 1 스킬 규칙, Task 2 `reading_structure_errors`, 커밋 `75ee3f5d` 내용.
- Produces: 검증 완료 스테이지 `tmp/review-pack/실험08-cont-s2` (Task 8 순차 `publish` 입력).

- [ ] **Step 1: `75ee3f5d` 역반영 및 `content.py` 1·2·3·4·6페이지 수정**

1. **커밋 `75ee3f5d` 역반영 (`t-toggle`)**: `git show 75ee3f5d`의 `T F/F`(`J=K=T`, `T=0` 유지, `T=1` Toggle) 본문 보강과 `외울 규칙` 줄을 `content.py` `t-toggle`에 정확히 반영한다.
2. **1페이지(`t-start`)**: 아직 배우지 않은 `A 하강에 B가 반전` 같은 내부 연결 이유 대신 "2진수 한 자리씩 올라가며 0→1→2→3을 세고 다시 0으로 돌아가는 예시(자세한 연결 원리는 3페이지)"로 순방향 점프를 제거한다.
3. **2페이지(`t-toggle`)**: `00→01→10→00`을 1·3페이지와 동일한 `A부터` 순서(또는 `BA=` 명시)로 맞추고, 74HC76이 하강 엣지 소자라는 전제를 본문에도 1문장 넣어 `외울 규칙`의 `하강 엣지`와 일치시킨다.
4. **3페이지(`t-async`)**: `t-async` 본문에도 `상승 엣지(0→1)` 용어를 명시해 `ul.sum-rules`의 `상승 엣지`와 일치시킨다.
5. **4페이지(`t-decode`)**: `AND 16개(4입력 기준)` 경고 **앞**에 "`n`단 2진 카운터의 $2^n$개 상태를 모두 구분하려면 `n`개 비트를 받는 `n`입력 AND가 $2^n$개 필요(예: 4단이면 4입력 AND 16개)" 일반화 문장을 본문에 추가한다.
6. **6페이지(`t-7447`)**: 본문에 **$\overline{\mathrm{LT}}$(Lamp Test, L이면 모든 세그먼트 강제 ON)**와 **$\overline{\mathrm{BI}}$(Blanking Input, L이면 모든 세그먼트 강제 OFF)**의 동작을 명시하고, 본문·요약의 `LT`, `BI/RBO`, `RBI`에 실제 오버바(`$\overline{\mathrm{LT}}$`, `$\overline{\mathrm{BI}}/\overline{\mathrm{RBO}}$`, `$\overline{\mathrm{RBI}}$`)를 적용한다.

- [ ] **Step 2: `content.py` 5페이지(`t-7490`) 전면 재구성 및 `figures.py`(`7490-block.svg`) 수정**

1. **5페이지 본문 흐름 재정렬**:
   - **전제 1 (엣지 & 내부 구성)**: 7490 내부에는 독립된 2진 단(`QA`, 1비트)과 5진 단(`QD QC QB`, 3비트)이 들어 있고, **두 클럭 입력(`INPUT A` 14번, `INPUT B` 1번) 모두 하강 엣지(H→L)에서 동작**한다. 5진 단은 3비트지만 내부 피드백으로 `000(0)→001(1)→010(2)→011(3)→100(4)→000(0)`까지만 세고 0으로 돌아가도록 설계돼 있다.
   - **전제 2 (비트 순서 전환 명시)**: 1~4페이지의 `AB(A부터)`와 달리 7490 표에서는 일반 이진수처럼 **오른쪽 `QA`가 1의 자리(LSB), 왼쪽 `QD`가 8의 자리(MSB)**임을 표와 수식 **앞**에 먼저 알린다.
   - **원리 연결 (기초 `0→1→2` → 자릿값 식 → `7→8` → `9→0`)**: 외부 점퍼로 `QA(12번) → INPUT B(1번)`을 이으면 `QA`가 `0→1`일 때는 5진 단이 유지되고 `1→0`으로 떨어질 때만 5진 단이 1씩 올라간다(`0000→0001→0010`). 5진 단(`QD QC QB`)이 한 칸 왼쪽($2^1, 2^2, 2^3$ 자리)이므로 전체 값은 `2×(QD QC QB) + QA`가 되어 `0~9`를 순서대로 세며, `9(1001)` 다음 하강에서 5진 단이 `100→000`으로 돌아가 `0000`이 된다.
   - **R0·R9 제어 핀**: `R0(1)·R0(2)`와 `R9(1)·R9(2)`가 각각 내부 2입력 AND 구조라 **둘 다 H일 때만** 눌리고 **둘 중 하나만 L이어도** 해제(나머지 핀은 `X`)됨을 7줄 진리표 앞에 명시한다. 표기와 본문도 `H/L` 기준을 일관되게 맞춘다.
2. **`figures.py`(`7490-block.svg`)**:
   - 라벨 `CLK` → `INPUT A`, `CLKB` → `INPUT B`로 본문과 통일.
   - 14번(`INPUT A`)과 1번(`INPUT B`) 입력에 하강 엣지 버블(○) 추가.
   - `QA(12번) → INPUT B(1번)` 연결선을 칩 테두리 **바깥쪽**으로 뽑아 되돌아 들어가게 그려 외부 점퍼 배선임을 시각적으로 명확히 한다.

- [ ] **Step 3: `problem-explanations/{q-xbit-ymod,q-qp-e08-short-02}.html` 수정**

- `q-xbit-ymod.html`: `CBA`가 MSB 앞 표기임을 먼저 밝히고, 상승 엣지일 때 왜 감소 순서(`000→111→110…`)가 되는지(`000`에서 첫 상승 엣지에 A가 `0→1` 상승 → 그 상승이 B·C를 연쇄 트리거해 `111`) 중간 추론 1문장을 추가한다.
- `q-qp-e08-short-02.html`: 꺼짐(`H`) 이유를 실험설명 6~7페이지와 일치하게 "오픈 컬렉터 내부 스위치가 열려 GND로 흐르는 전류 경로가 끊겨(전위차 0으로) 꺼진다"로 맞춘다.

- [ ] **Step 4: 2단 빌드(문제 패널 보존), `75ee3f5d` 유지 확인, `check_pack` 실행**

```bash
.venv/bin/python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험08/question-bank.json --run tmp/review-pack/실험08-cont-r1
.venv/bin/python docs/learning-pack-source/실험08/build_run.py tmp/review-pack/실험08-cont-r1 reviewed
.venv/bin/python -m scripts.lab.review_pack build --root . --run tmp/review-pack/실험08-cont-r1 --stage tmp/review-pack/실험08-cont-s1
.venv/bin/python -m scripts.lab.review_pack explain-stage --folder tmp/review-pack/실험08-cont-s1 --author-root docs/learning-pack-source/실험08/problem-explanations --stage tmp/review-pack/실험08-cont-s2 --problem-panel
```
`explanation_checks`와 `검증결과.md`를 갱신한 뒤:
Run: `grep -q "J=K=T" tmp/review-pack/실험08-cont-s2/실험08_실험설명.html && .venv/bin/python -m scripts.lab.review_pack check --folder tmp/review-pack/실험08-cont-s2`
Expected: `OK (mechanical checks only)` (exit 0).

- [ ] **Step 5: Playwright 브라우저·SVG 시각 검증**

375px/1280px × light/dark에서 `실험08_실험설명.html`(5p `7490-block.svg`, 6p 오버바·LT/BI)과 `실험08_문제설명.html`(문제 4, 20, `#panel-prob`)을 확인한다.

---

### Task 6 (병렬 워커 D): `실험09` 추론 단절 수정 및 검증 스테이지 생성

**Files:**
- Modify: `docs/learning-pack-source/실험09/content.py`
- Modify: `docs/learning-pack-source/실험09/figures.py`
- Modify: `docs/learning-pack-source/실험09/questions.py`
- Modify: `docs/learning-pack-source/실험09/problem-explanations/q-apart1.html`
- Modify: `docs/learning-pack-source/실험09/problem-explanations/q-bpart1.html`
- Modify: `docs/learning-pack-source/실험09/problem-explanations/q-bpart0.html`
- Modify: `docs/learning-pack-source/실험09/problem-explanations/q-qp-e09-board-01.html`
- Modify: `docs/learning-pack-source/실험09/검증결과.md`

**Interfaces:**
- Consumes: Task 1 스킬 규칙, Task 2 `reading_structure_errors`.
- Produces: 검증 완료 스테이지 `tmp/review-pack/실험09-cont-s2` (Task 8 순차 `publish` 입력).

- [ ] **Step 1: `content.py` 및 `figures.py` 수정 (감사 발견 1~5 해소)**

1. **5페이지(`t-2bit`)**: 추적표 `R4` 행의 잘못된 이유 `"R2와 입력이 같고 A만 0"`을 `"R2와 입력은 같지만 저장값이 (1,0)에서 (0,1)로 둘 다 바뀌어 OUT도 (0,1)"`로 수정해 본문과 일치시킨다.
2. **7페이지(`t-opendrain`)**:
   - 열린 드레인 두 핀(`A의 3번`과 `B의 6번` — 6번이 칸 B의 출력 NAND 핀임을 명시)을 한 선에 묶으면 **왜 wired-AND가 되는지**(둘 중 하나라도 0이면 스위치가 닫혀 선을 0V로 당기고, 둘 다 1로 열려야만 풀업이 +5V로 끌어올림) 1~2문장으로 추가한다.
   - 인버터 통과 시 **드모르간 법칙**($\overline{\overline{X}\cdot\overline{Y}}=X+Y$)을 중간 단계로 적어 $\cdot$가 $+$로 바뀌는 과정을 잇는다.
   - `330Ω`이 외부 LED 직렬 보호저항임을 표 앞에서 소개하고, `0.5mA`가 74HC00이 0을 내며 +5V 풀업과 맞물려도 `10kΩ` 덕분에 단락·파손 없이 버틸 수 있는 근거임을 연결한다.
3. **8페이지(`t-74670`) & `figures.py`(`block670.svg`)**:
   - 주소·데이터 비트 순서(`WB WA`, `RB RA`, `D4~D1`, `Q4~Q1`) 안내를 첫 표 **앞**에 배치하고, `block670.svg`·비교표·추적표의 순서를 통일한다.
   - `block670.svg` 내부의 `"칸 하나가 1비트, 줄 하나가 4비트 워드"`와 본문의 `"4비트 칸 네 개"` 용어 충돌을 해소한다(예: `1비트 셀 4개가 모여 4비트 워드(주소 1칸)를 이룸`).
   - `WE=0`인 채 주소·데이터를 바꾸면 안 되는 이유(`WE=0` 동안 쓰기 문이 열려 있어 전환 도중 기존 주소나 새 주소에 엉뚱한 값이 덮어써짐)를 본문과 `이유`에 명시한다.
4. **문제 17 완성 결선도(`figures.py`의 `latch-complete`)**: `S'`, `R'` 점퍼를 금지 상태인 `GND(0V)` 대신 정상 대기 상태인 **`+5V(1)` 레일**에 꽂은 그림으로 수정하고, `q-qp-e09-board-01.html` 경고 문구도 일치시킨다.

- [ ] **Step 2: `questions.py` 및 `problem-explanations/q-{apart1,bpart1,bpart0}.html` 정리**

- `questions.py`의 `q-bpart1` 조건문 모순(`"다시 그린 그림이에요"` vs `"원문 그림은 다시 싣지 않았어요"`)을 정리한다.
- `q-apart1`, `q-bpart1`, `q-bpart0`에서 기출 답안의 `OE=1, IN=1` 동시 설정과 실험설명 6페이지 약속 3(`저장값 확인 읽기는 IN=0으로 내린 뒤 OE=1`)의 관계를 한 문장으로 명시한다.

- [ ] **Step 3: 2단 빌드(문제 패널 보존), `check_pack`, 문제 17 PDF 시각 확인**

```bash
.venv/bin/python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험09/question-bank.json --run tmp/review-pack/실험09-cont-r1
.venv/bin/python docs/learning-pack-source/실험09/build_run.py tmp/review-pack/실험09-cont-r1 reviewed
.venv/bin/python -m scripts.lab.review_pack build --root . --run tmp/review-pack/실험09-cont-r1 --stage tmp/review-pack/실험09-cont-s1
.venv/bin/python -m scripts.lab.review_pack explain-stage --folder tmp/review-pack/실험09-cont-s1 --author-root docs/learning-pack-source/실험09/problem-explanations --stage tmp/review-pack/실험09-cont-s2 --problem-panel
```
`explanation_checks`와 `검증결과.md`를 갱신한 뒤:
Run: `.venv/bin/python -m scripts.lab.review_pack check --folder tmp/review-pack/실험09-cont-s2`
Expected: `OK (mechanical checks only)` (exit 0).
- 추가로 `실험09_기출풀이.pdf`의 문제 17 페이지를 PNG로 렌더링해 `latch-complete.png` 점퍼가 `+5V` 레일에 cleanly 표시되고 잘림이 없는지 확인한다.

- [ ] **Step 4: Playwright 브라우저·SVG 시각 검증**

375px/1280px × light/dark에서 `실험09_실험설명.html`(5p, 7p, 8p `block670.svg`)과 `실험09_문제설명.html`(문제 7~9, 17, `#panel-prob`)을 확인한다.

---

### Task 7 (병렬 워커 E): `실험10` 추론 단절 수정(`dac-block.svg` 전원 핀 수정 포함) 및 검증 스테이지 생성

**Files:**
- Modify: `docs/learning-pack-source/실험10/content.py`
- Modify: `docs/learning-pack-source/실험10/figures.py`
- Modify: `docs/learning-pack-source/실험10/problem-explanations/q-dac-operation.html`
- Modify: `docs/learning-pack-source/실험10/problem-explanations/q-qp-e10-tf-04.html`
- Modify: `docs/learning-pack-source/실험10/검증결과.md`

**Interfaces:**
- Consumes: Task 1 스킬 규칙, Task 2 `reading_structure_errors`.
- Produces: 검증 완료 스테이지 `tmp/review-pack/실험10-cont-s1` (실험10은 `PROBLEM_PANEL_FIRST_EXPERIMENT=10`이라 `build`가 문제 패널을 자동 포함, Task 8 순차 `publish` 입력).

- [ ] **Step 1: `content.py` 수정 (감사 발견 1~6 해소)**

1. **3페이지(`t-summing`) & 7페이지(`t-dac`) 용어 분리**: 3페이지의 `양전원`(dual supply)을 **`± 양쪽 전원(±15V)`**으로, 7페이지 7번 핀의 `양전원`을 **`+15V 양의 전원(V+ 전원)`**으로 명확히 구분한다.
2. **4페이지(`t-network`)**: R-2R 래더에서 `D2`가 `VR/4`, `D3`가 `VR/8`이 되는 이유("오른쪽 끝 `2R∥2R=R`에 직렬 `R`이 더해져 매 마디마다 다시 `2R:2R` 절반 분압이 반복된다") 1문장을 추가한다.
3. **5페이지(`t-7490`)**: 카운트 표 **앞**에 7490의 `CLKA`·`CLKB`가 하강 엣지(`1→0`) 동작이며 `QA(12번)`를 `CLKB(1번)`에 이어 2진 단+5진 단을 직렬 연결한다는 전제를 먼저 배치한다.
4. **6페이지(`t-oc`)**: 본문 도입부에 **7404+7405+1.5kΩ 풀업 3단계를 쓰는 설계 동기**(7490 High 출력 전압은 부하에 따라 흔들려 정확한 가중 전류를 만들기 어렵기 때문에, 오픈 컬렉터 7405와 정해진 1.5kΩ 풀업으로 일정한 GND/+5V 경로를 만들고, 7405의 반전을 7404로 미리 뒤집어 논리를 유지함)를 명시한다.
5. **7페이지(`t-dac`)**:
   - `+15V — R10(1kΩ) — R9(330Ω 가변저항) — R11(1kΩ) — GND` 전압 분배기 구조를 먼저 설명하고, 대칭 분배기의 중간값이 **`15V ÷ 2 = 7.5V`**임을 밝혀 뒤의 `"7.5V 가산 노드"` 출처를 잇는다.
   - 기준 `V+` 이동 예시(`V+=2V→3V`일 때 $R_f=R_1$에서 $V_{\text{out}} = 2V_+ - V_{\text{in}}$이므로 `4V→6V`, 입력 `0V→5V`에서 `6V→1V`)와 KCL 한 줄 유도($(V_+ - V_{\text{out}})/R_f = \sum (V_i - V_+)/R_i$)를 일반식 **앞**에 배치한다.
   - 미제시된 `절차 2~5`와 `사진 두 장` 참조 앞에 실험 절차 2~5가 각각 무엇을 바꾸는 단계인지 1~2문장(또는 짧은 요약 표)으로 맥락을 준다.

- [ ] **Step 2: `figures.py`(`dac-block.svg`) 전원 핀 방향 및 라벨 수정**

- `dac-block.svg`의 LM741 전원 핀 배치에서 **7번 핀(`+15V`)을 위쪽, 4번 핀(`GND`, 정상 방향 접지 기호)을 아래쪽**으로 바로잡아 본문 설명("아래 전원 핀 4번은 GND")과 일치시킨다.
- 3번 핀 입력 라벨 `Vref`를 본문과 일치하는 `V+`(또는 `V+ (3번)`)로 통일한다.

- [ ] **Step 3: `problem-explanations/{q-dac-operation,q-qp-e10-tf-04}.html` 정리**

- 두 문항에서 `"정확한 0V 또는 5V"`, `"풀업이 5V(1)를 만들고"` 표현에 "무부하 기준 +5V이며 실제 가중 저항 연결 시 1.5kΩ 풀업이 가지 저항에 직렬로 합산된다"는 연결 1문장을 보강해 실험설명 6페이지와 모순을 없앤다.

- [ ] **Step 4: 빌드 및 `check_pack` 실행**

```bash
.venv/bin/python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험10/question-bank.json --run tmp/review-pack/실험10-cont-r1
.venv/bin/python docs/learning-pack-source/실험10/build_run.py tmp/review-pack/실험10-cont-r1 reviewed
.venv/bin/python -m scripts.lab.review_pack build --root . --run tmp/review-pack/실험10-cont-r1 --stage tmp/review-pack/실험10-cont-s1
```
Run: `.venv/bin/python -m scripts.lab.review_pack check --folder tmp/review-pack/실험10-cont-s1`
Expected: `OK (mechanical checks only)` (exit 0).

- [ ] **Step 5: Playwright 브라우저·SVG 시각 검증**

375px/1280px × light/dark에서 `실험10_실험설명.html`(3p, 5p, 6p, 7p `dac-block.svg`의 7번 위/4번 아래 배치 육안 확인)과 `실험10_문제설명.html`(문제 6, 9, `#panel-prob`)을 확인한다.

---

### Task 8 (순차 통합): `실험06~10` 순차 발행 및 전체 회귀 테스트

**Files:**
- Modify (via `publish`): `복습노트/실험06/`, `복습노트/실험07/`, `복습노트/실험08/`, `복습노트/실험09/`, `복습노트/실험10/`

**Interfaces:**
- Consumes: Tasks 3~7의 검증 완료 스테이지 (`tmp/review-pack/실험06-cont-s2`, `실험07-cont-s2`, `실험08-cont-s2`, `실험09-cont-s2`, `실험10-cont-s1`).
- Produces: 검증·발행 완료된 `복습노트/실험06~10/` 및 백업 경로 목록.

- [ ] **Step 1: `실험06→10` 순차 `publish` 실행**

```bash
.venv/bin/python -m scripts.lab.review_pack publish --root . --stage tmp/review-pack/실험06-cont-s2 --experiment 6
.venv/bin/python -m scripts.lab.review_pack publish --root . --stage tmp/review-pack/실험07-cont-s2 --experiment 7
.venv/bin/python -m scripts.lab.review_pack publish --root . --stage tmp/review-pack/실험08-cont-s2 --experiment 8
.venv/bin/python -m scripts.lab.review_pack publish --root . --stage tmp/review-pack/실험09-cont-s2 --experiment 9
.venv/bin/python -m scripts.lab.review_pack publish --root . --stage tmp/review-pack/실험10-cont-s1 --experiment 10
```
Expected: 5개 모두 `{"output": ".../복습노트/실험NN", "backup": "..."}` JSON 출력 후 exit 0.

- [ ] **Step 2: 발행본 5팩 `check_pack` 및 보조 파일(`확인문제`, `인터랙티브`, `문제 패널`) 보존 확인**

```bash
for n in 06 07 08 09 10; do
  .venv/bin/python -m scripts.lab.review_pack check --folder "복습노트/실험$n" || exit 1
  test -f "복습노트/실험$n/실험${n}_확인문제.html" || exit 1
  test -f "복습노트/실험$n/.pack/assets/explanation-panel.js" || exit 1
done
ls 복습노트/실험06/실험06_인터랙티브_*.html
```
Expected: 5개 팩 모두 `OK (mechanical checks only)`, `확인문제.html`·`explanation-panel.js`·`실험06_인터랙티브_*.html` 3종 모두 존재.

- [ ] **Step 3: 통합 회귀 `pytest` 실행**

Run:
```bash
.venv/bin/python -m pytest \
  tests/test_review_pack_note_reading.py \
  tests/test_review_pack_note_summary.py \
  tests/test_review_pack_checks.py \
  tests/test_review_pack_problem_panel.py \
  tests/test_review_pack_note_schematic_style.py \
  tests/test_review_pack_explanation_published.py -v
```
Expected: 전체 PASS (0 failed).

- [ ] **Step 4: Commit 및 백업 경로 보고**

```bash
git add docs/learning-pack-source/실험0{6,7,8,9}/ docs/learning-pack-source/실험10/ 복습노트/실험0{6,7,8,9}/ 복습노트/실험10/
git commit -m "docs(review-pack): fix inference gaps and figure mismatches in labs 06-10"
```
(주의: `복습노트/실험NN.backup-*` 백업 폴더는 삭제하지 않고 git untracked 상태로 보존하며 경로를 최종 보고에 남긴다.)
