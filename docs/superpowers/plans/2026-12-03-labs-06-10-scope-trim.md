# 실험06~10 미실시 범위 제외 및 학습팩·확인문제 재정비 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 2026-2 실제 실험 수행 범위(`_350547_1` 공지 + 현장 진행 기록)에 맞춰 실험06·07·08·10의 정리노트, 워크북(기출·자체출제), 문제설명, 실험06 인터랙티브, 확인문제를 일괄 정비하고, Wave 2에서 4개 실험을 완전 병렬로 빌드·검증·발행한다.

**Architecture:** `scripts/lab/review_pack/quiz_practice.py`에 선택적 `quiz_practice_counts` 필드를 하위 호환으로 추가한 뒤(Wave 1), 각 실험의 원천 저작 디렉터리(`docs/learning-pack-source/실험NN/`)와 확인문제 원천(`.pack/자료_확인문제/`)을 실험별로 분리 수정해 `import-bank → build_run.py → review_pack build/publish → concept-check blind/build/browser_check/publish` 파이프라인으로 재발행한다(Wave 2, 4개 실험 병렬). 마지막으로 전체 팩 정합성과 회귀 테스트를 일괄 검증한다(Wave 3).

**Tech Stack:** Python 3, pytest, Playwright (`browser_check.py`, `workbook_pdf`), `scripts.lab.review_pack`, `scripts.lab.interactive`, `.agents/skills/logic-lab-concept-check/scripts/{delivery,blind,build,browser_check}.py`.

**Spec:** 대화 내 `/grill-yourself` 설계안 (확정 결정 `#1`~`#5`, 기본값 확정 `#6`=실험06 인터랙티브 2종 수정 유지, `#7`=실험10 `q-converter-roles` 유지, `#8`=실험08 확인문제 2문항 신규 보충으로 12문항 유지).

## Global Constraints

- 범위는 **실험06·07·08·10** 한정이다. `복습노트/실험09`, `복습노트/실험01~05`, `복습노트/칩 정리`, `문제은행/실험06~10`, `보고서/실험06~10`은 수정하지 않는다.
- **경계 이론은 그대로 유지한다**: 실험06 `t-sr-basic`·`q-sr-nand-00`, 실험07 `t-convert`·`q-convert`·`q-p2s`·확인문제 `q4`, 실험10 `t-network`·`q-resistor-network`·`q-qp-e10-blank-03`·확인문제 `q3` 및 `q-converter-roles`. 단, 본문 안의 미실시 소자(`74HC74`, `74HC10`, `7496`, `실험 2`)·*"시험 제외를 뜻하지 않아요"* 문구는 제거한다.
- **워크북 새 문항은 추가 생성하지 않는다.** 은행 수입 문항은 `manifest.json`에서 `status: "held"` + `reason: "2026-2 미실시 실험 범위 제외"`(및 `authoring-index.json` `authoring_status: "held"`)로 전환해 모든 사용자 출력(`기출문제/풀이.pdf`, `workbook-*.json`, `문제설명.html`, `.pack/problem-explanations/`)에서 완전 제거한다. 자체출제 `q-qp-*` 미실시 문항은 `manifest.json`과 모든 출력에서 삭제한다.
- **확인문제는 빠진 문항 수만큼 실제 수행 범위의 새 문항으로 채운다**: 실험06 8문항(`q6` 개작), 실험07 10문항(3문항 교체), 실험08 12문항(2문항 교체), 실험10 10문항(3문항 교체).
- 확인문제 신규·개작 문항은 `logic-lab-concept-check` 규칙을 반드시 만족해야 한다: 목표당 1~2문항, 워크북·이전 문항과 20자 이상 발문 겹침 금지, 부정형 문항 1/4 이하, MCQ 4문항 이상 시 A~D 정답 분포 차이 ≤ 1, 독립 블라인드 풀이(`blind.py record`) + 브라우저 검증(`browser_check.py`) 통과.
- 모든 명령은 Windows PowerShell 기준으로 실행하며, Wave 2 병렬 워커는 서로 겹치지 않는 전용 경로(`tmp/review-pack/scope-eNN`, `tmp/review-pack/stage-scope-eNN`, `tmp/concept-check/scope-eNN`)와 전용 git worktree(또는 상호 배타적 실험 디렉터리)를 사용한다.

## Review Focus

1. `quiz_practice_counts`에 `bool`(`True`/`False`), 음수, `QUIZ_COUNTS` 초과값, 누락 키 또는 알 수 없는 키가 들어올 때 검증이 통과해 버리는 경우 → **Task 1**의 `test_quiz_practice_counts_validation`에서 모든 무효 입력 거부를 고정한다.
2. 은행 문항을 `held`로 내릴 때 `problem-explanations/table-layout.json`, `figures/redraw-manifest.json`, `authoring-index.json`이 불일치해 `check_pack`/`publish`가 실패하는 경우 → **Tasks 2~5** 각각의 `review_pack build` + `check` 단계에서 0건 오류를 검증한다.
3. 실험06 인터랙티브(`latch-to-jk-patch`, `level-edge-diff`)의 `extra_topic_ids`/`target_problems`에 삭제된 `t-jk-latch`나 `held` 문항 ID가 남아 `check_attachment`가 깨지는 경우 → **Task 2**에서 레슨 JSON 정리 후 `review_pack build`/`check`로 고정한다.
4. 신규 확인문제가 워크북 문항과 20자 이상 발문이 겹치거나 MCQ A~D 정답 균형이 깨지거나, 삭제된 정리노트 토픽 앵커를 참조하는 경우 → **Tasks 2~5** 각각의 `delivery.py check` + `blind.py status` + `browser_check.py`로 고정한다.
5. Wave 2 병렬 실행 후 `publish` 백업 폴더(`복습노트/실험NN.backup-*`)가 남아 있거나, `실험NN_실험설명.html`에 *"시험 제외"* / 미실시 칩(`74HC74`, `7496`) 문구가 누락 잔존하는 경우 → **Task 6**의 전수 스캔·`check_pack`·`pytest` 게이트로 고정한다.

---

## Parallel Execution Topology

```
Wave 1 (선행 1개)
  └─ Task 1: quiz_practice.py 선택적 quiz_practice_counts 지원 + 단위 테스트

Wave 2 (4개 완전 병렬 — 수정 파일 100% 상호 배타적)
  ├─ Task 2: 실험06 (정리노트·워크북·인터랙티브 2종·확인문제 q6 개작)
  ├─ Task 3: 실험07 (정리노트·워크북·확인문제 3문항 신규 교체)
  ├─ Task 4: 실험08 (정리노트·워크북·확인문제 2문항 신규 교체)
  └─ Task 5: 실험10 (정리노트·워크북·확인문제 3문항 신규 교체)

Wave 3 (통합 검증 1개)
  └─ Task 6: 전체 실험06~10 check_pack + 잔존 문자열 감사 + pytest 전체 + 백업 정리
```

**병렬 안전성 근거:**
- **Task 2** 소유 파일: `docs/learning-pack-source/실험06/**`, `.agents/skills/logic-lab-interactive/lessons/06/**`, `복습노트/실험06/**`, `tmp/*/scope-e06*`
- **Task 3** 소유 파일: `docs/learning-pack-source/실험07/**`, `복습노트/실험07/**`, `tmp/*/scope-e07*`
- **Task 4** 소유 파일: `docs/learning-pack-source/실험08/**`, `복습노트/실험08/**`, `tmp/*/scope-e08*`
- **Task 5** 소유 파일: `docs/learning-pack-source/실험10/**`, `복습노트/실험10/**`, `tmp/*/scope-e10*`
- `복습노트/.vendor`는 `sync_shared_vendor`가 `_tree_matches` 일치 시 쓰기 없이 즉시 반환(`manifest.py:56-57`)하므로 충돌하지 않는다. `Workspace: "share"`(git worktree)를 사용하면 빌드 임시 파일까지 완전히 격리된다.

---

### Task 1: `quiz_practice.py` 선택적 `quiz_practice_counts` 지원 (Wave 1 선행)

**Files:**
- Modify: `scripts/lab/review_pack/quiz_practice.py:1-40`
- Test: `tests/test_review_pack_quiz_policy.py`

**Interfaces:**
- Consumes: `QUIZ_COUNTS = {'true_false': 4, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 2}` (`quiz_practice.py:4`)
- Produces: `validate_quiz_practice(manifest: dict) -> list[str]`가 선택적 `manifest['quiz_practice_counts']` (`dict[str, int]`, 키 집합 `== set(QUIZ_COUNTS)`, 각 값 `0 <= v <= QUIZ_COUNTS[k]`, `type(v) is int`)를 받아 기대 문항 수로 사용한다. 키가 없으면 기존 `QUIZ_COUNTS` 그대로 동작한다.

- [ ] **Step 1: 실패하는 단위 테스트 작성**

`tests/test_review_pack_quiz_policy.py`에 아래 테스트 2개를 추가한다:
```python
def test_scoped_quiz_practice_counts_accepts_exact_subset():
    m = quiz_manifest()
    # true_false 1개, short_answer 1개 제거
    removed = []
    for target in ('true_false', 'short_answer'):
        idx = next(i for i, p in enumerate(m['problems']) if p.get('question_type') == target)
        removed.append(m['problems'].pop(idx))
    m['quiz_practice_counts'] = {'true_false': 3, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 1}
    assert validate_manifest(m) == []


@pytest.mark.parametrize('override', [
    {'true_false': 5, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 2},  # 초과
    {'true_false': -1, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 2}, # 음수
    {'true_false': True, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 2}, # bool
    {'true_false': 4, 'fill_blank': 3, 'breadboard': 1},                     # 키 누락
    {'true_false': 4, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 2, 'extra': 0}, # 미등록 키
    'invalid',                                                               # dict 아님
])
def test_invalid_quiz_practice_counts_rejected(override):
    m = quiz_manifest()
    m['quiz_practice_counts'] = override
    assert validate_manifest(m)
```

- [ ] **Step 2: 테스트 실패 확인**

Run: `pytest tests/test_review_pack_quiz_policy.py -v`
Expected: `test_scoped_quiz_practice_counts_accepts_exact_subset` FAIL (`quiz true_false: expected 4, included 3`), `test_invalid_quiz_practice_counts_rejected` 일부 FAIL.

- [ ] **Step 3: `validate_quiz_practice(manifest: dict) -> list[str]` 구현 (`scripts/lab/review_pack/quiz_practice.py`)**

- `expected_counts = QUIZ_COUNTS`를 기본값으로 둔다.
- `'quiz_practice_counts' in manifest`인 경우:
  - `isinstance(raw, dict)` 및 `set(raw.keys()) == set(QUIZ_COUNTS.keys())` 및 모든 `(k, v)`에 대해 `type(v) is int and 0 <= v <= QUIZ_COUNTS[k]`를 검사하고, 위반 시 `'quiz_practice_counts: invalid counts override'` 오류를 추가한 뒤 반환한다.
  - 유효하면 `expected_counts = raw`로 치환해 하단 `for kind, expected in expected_counts.items()` 루프에서 비교한다.
- 기존 `quiz_practice_version` 부재 시에도 `'quiz_practice_counts' in manifest`이면 오류를 반환하도록 막는다.

- [ ] **Step 4: 테스트 통과 및 회귀 확인**

Run: `pytest tests/test_review_pack_quiz_policy.py tests/test_review_pack_quiz_skill.py tests/test_review_pack_quiz_content.py tests/test_review_pack_quiz_render.py -v`
Expected: ALL PASS.

- [ ] **Step 5: 커밋**

```powershell
git add scripts/lab/review_pack/quiz_practice.py tests/test_review_pack_quiz_policy.py
git commit -m "feat(review-pack): support optional scoped quiz_practice_counts override"
```

---

### Task 2: 실험06 범위 축소·인터랙티브 수정·확인문제 `q6` 개작 (Wave 2 병렬 A)

**Files:**
- Modify: `docs/learning-pack-source/실험06/sections.py`, `docs/learning-pack-source/실험06/problems.py`, `docs/learning-pack-source/실험06/explanations.py`, `docs/learning-pack-source/실험06/figs.py`, `docs/learning-pack-source/실험06/build_run.py`, `docs/learning-pack-source/실험06/problem-explanations/table-layout.json`, `docs/learning-pack-source/실험06/검증결과.md`
- Modify: `복습노트/실험06/.pack/sections/note-summaries.json` (또는 `build_run.py`가 생성하도록 동기화)
- Modify: `.agents/skills/logic-lab-interactive/lessons/06/latch-to-jk-patch.json`, `.agents/skills/logic-lab-interactive/lessons/06/level-edge-diff.json` (및 각 `*.verification.json`)
- Modify: `복습노트/실험06/.pack/자료_확인문제/{objectives.json,items.json,blind-ledger.json,browser.json}`
- Regenerate: `복습노트/실험06/**`

**Interfaces:**
- Consumes: `scripts.lab.review_pack` (`import-bank`, `build`, `check`, `publish`), `scripts.lab.interactive` (`attach`, `check_attachment`), `logic-lab-concept-check` (`delivery.py`, `blind.py`, `browser_check.py`).
- Produces: 검증 통과된 `복습노트/실험06/` (토픽 8개, 워크북 20문항[기출/예상/연습 10 + `q-qp-*` 10], 인터랙티브 3종, 확인문제 8문항).

- [ ] **Step 1: 실험06 저작 원천에서 미실시 항목 제거**

`docs/learning-pack-source/실험06/` 수정:
- `sections.py`:
  - `TOPICS`와 `S`에서 `t-jk-latch` 제거.
  - `t-74hc76`의 `requires`를 `['t-edge']`로 수정(`t-jk-latch` 제거).
  - `t-start`, `t-basics`, `t-lab`, `t-74hc76`에서 `실험 2-2`, `실험 3-1`, `74HC74`, `74HC10`, `JK 래치`, *"2-2·3-1이 보충이라는 것은 시험 제외를 뜻하지 않아요"* 문구 제거.
  - `t-edge`는 경계 개념(레벨 vs 엣지)을 유지하되 `74HC74`·`74HC574`·JK 래치 서술을 **D 래치(실험 2-1) vs 74HC76(실험 3-2)** 대비로 고친다. (`t-sr-basic`은 경계 이론으로 유지.)
- `problems.py`, `explanations.py`, `build_run.py`:
  - `PR.ORDER`에서 `q-rs-quiz`, `q-jkff-short`, `q-jkff-design`, `q-74hc574` 4개 제거 (`q-dff-table`, `q-dff-design`은 2-1 D 래치이므로 유지, `q-sr-nand-00`은 경계 이론으로 유지).
  - `build_run.py`의 `DECISIONS`에 위 4개 문항을 `('held', '2026-2 미실시 실험 범위 제외', None, 'held')`로 등록.
  - `figs.py`: `held` 처리된 4문항의 그림이 `redraw-manifest.json`과 정합하도록 유지하거나 제외(삭제 시 `redraw-manifest.json`에서도 함께 제외).
  - `problem-explanations/table-layout.json`에서 제외된 4문항 키 제거.
  - `build_run.py`: `explanation_checks`가 `--final` 시 `CHK`와 동일하게 설정되고 `quiz.apply(RUN, manifest)`가 호출되어 10개 `q-qp-e06-*` 문항이 포함되도록 확인한다. `복습노트/실험06/.pack/sections/note-summaries.json`이 `user_files`로 남지 않도록 발행 전 확인(또는 `t-jk-latch` 제거 및 `t-start`·`t-edge`·`t-lab` 요약 동기화 후 `RUN/sections/note-summaries.json`으로 복사).

- [ ] **Step 2: 실험06 인터랙티브 레슨 2종 수정**

- `.agents/skills/logic-lab-interactive/lessons/06/latch-to-jk-patch.json`:
  - `extra_topic_ids`에서 `'t-jk-latch'` 제거 → `['t-sr-basic', 't-d-latch']`.
  - `target_problems`에서 `'q-rs-quiz'`, `'q-jkff-short'`, `'q-jkff-design'` 제거.
  - JK 래치(실험 3-1, `74HC10`) 단계·설명 제거(SR 래치 → D 래치 → 74HC76 T F/F 흐름으로 정리).
- `.agents/skills/logic-lab-interactive/lessons/06/level-edge-diff.json`:
  - `target_problems`에서 `'q-74hc574'` 제거.
  - `74HC74`(실험 2-2) 비교 문구를 **D 래치(실험 2-1) vs 74HC76 하강 엣지(실험 3-2)** 비교로 수정.
- 두 레슨의 `*.verification.json`에 갱신된 해시·검토 상태를 반영한다.

- [ ] **Step 3: 실험06 학습팩 빌드·검증·발행**

```powershell
python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험06/question-bank.json --run tmp/review-pack/scope-e06
python docs/learning-pack-source/실험06/build_run.py tmp/review-pack/scope-e06 --pass --final
python -m scripts.lab.review_pack build --root . --run tmp/review-pack/scope-e06 --stage tmp/review-pack/stage-scope-e06
python -m scripts.lab.review_pack check --folder tmp/review-pack/stage-scope-e06
python -m scripts.lab.review_pack publish --root . --experiment 6 --stage tmp/review-pack/stage-scope-e06
```
Expected: `check` 출력 `OK (mechanical checks only)`, `publish` JSON 출력, `복습노트/실험06/실험06_기출문제.pdf` 총 20문항, 인터랙티브 3종 첨부 검증 통과.

- [ ] **Step 4: 실험06 확인문제 `q6` 개작 및 블라인드·브라우저 검증·발행**

```powershell
python .agents/skills/logic-lab-concept-check/scripts/delivery.py prepare 6 --run tmp/concept-check/scope-e06
```
- `tmp/concept-check/scope-e06/source/objectives.json` 및 `items.json`에서 `o6`/`q6`의 `74HC74` 비교를 **D 래치(`E=C`) vs 74HC76(`J=D, K=D', CLK=C`, 하강 엣지)** 비교로 개작(기존 8문항 유지, MCQ A~D 정답 균형 차이 ≤ 1 확인).
- 블라인드 사본 생성 (`blind.py make ... --only q6`) → 별도 서브에이전트로 정답 미노출 블라인드 풀이 수행 → `blind.py record`로 `blind-ledger.json` 갱신 → `blind.py status` 통과 확인.
- `delivery.py check 6 --run tmp/concept-check/scope-e06` → `delivery.py build 6 --run tmp/concept-check/scope-e06` → `browser_check.py` 실행 → `delivery.py publish 6 --run tmp/concept-check/scope-e06`.
Expected: `check`, `blind status`, `browser_check`, `publish` 모두 0 오류.

- [ ] **Step 5: 실험06 커밋**

```powershell
git add docs/learning-pack-source/실험06 .agents/skills/logic-lab-interactive/lessons/06 복습노트/실험06
git commit -m "chore(exp06): trim unperformed 2-2/3-1 scope and update interactive & concept check"
```

---

### Task 3: 실험07 범위 축소 및 확인문제 3문항 신규 교체 (Wave 2 병렬 B)

**Files:**
- Modify: `docs/learning-pack-source/실험07/content.py`, `docs/learning-pack-source/실험07/quiz_content.py`, `docs/learning-pack-source/실험07/figures.py`, `docs/learning-pack-source/실험07/build_run.py`, `docs/learning-pack-source/실험07/problem-explanations/table-layout.json`, `docs/learning-pack-source/실험07/검증결과.md`
- Remove: `docs/learning-pack-source/실험07/problem-explanations/{q-ring,q-johnson-nand,q-7496-block,q-7496-circular,q-johnson,q-circular,q-qp-e07-tf-03,q-qp-e07-blank-03,q-qp-e07-short-02}.html`
- Modify: `복습노트/실험07/.pack/자료_확인문제/{objectives.json,items.json,blind-ledger.json,browser.json}`
- Regenerate: `복습노트/실험07/**`

**Interfaces:**
- Consumes: Task 1의 `manifest['quiz_practice_counts']` 지원 (`scripts/lab/review_pack/quiz_practice.py`), `scripts.lab.review_pack`, `logic-lab-concept-check`.
- Produces: 검증 통과된 `복습노트/실험07/` (토픽 5개, 워크북 13문항[기출/예상 6 + `q-qp-*` 7], 확인문제 10문항).

- [ ] **Step 1: 실험07 저작 원천에서 7496·순환·링·존슨 제거**

`docs/learning-pack-source/실험07/` 수정:
- `content.py`:
  - `TOPICS`에서 `t-7496`, `t-counters` 제거 (유지 5개: `t-start`, `t-memory`, `t-shift`, `t-convert`, `t-jk`).
  - `t-start`, `t-convert`, `t-jk` 본문·요약에서 `7496`, `2-1`, `2-2`, 링/존슨/순환, *"시험 제외"* 문구 제거 (`t-convert` 직렬·병렬 일반 이론은 유지).
  - `Q`에서 `q-ring`, `q-johnson-nand`, `q-7496-block`, `q-7496-circular`, `q-johnson`, `q-circular` 6개 제거 (유지 6개: `q-sr`, `q-convert`, `q-ff-design`, `q-jkff`, `q-6bit-jk`, `q-p2s`).
- `quiz_content.py`:
  - `ITEMS`에서 `tf-03`(7496 Negative LED), `blank-03`(7496 순환 핀), `short-02`(7496 LED) 3개 삭제 (유지 7개: `tf-01`, `tf-02`, `tf-04`, `blank-01`, `blank-02`, `board-01`, `short-01`).
- `build_run.py`:
  - `M['quiz_practice_counts'] = {'true_false': 3, 'fill_blank': 2, 'breadboard': 1, 'short_answer': 1}` 추가.
  - 제외된 은행 문항 6개를 `q-7496-role`과 함께 `status='held'`, `reason='2026-2 미실시 실험 범위 제외'`, `topics=[]`, `derived_answer=None`, `answer_status='unresolved'`로 설정하고 `authoring-index.json`의 `authoring_status='held'` 동기화.
  - `figures.py`에서 `ic7496-given` 등 미사용 그림이 `redraw-manifest.json` 검증(`workbook_figures.py:32-33`)에 걸리지 않도록 정리.
  - `problem-explanations/table-layout.json`에서 제외 문항 9개 키 제거 및 해당 HTML 파일 삭제.
  - `build_run.py`에 `실험08`/`실험10`과 동일하게 `reviewed` CLI 인자(원문·내용·브라우저 검토 완료 시 `checks`·`explanation_checks`를 `pass`/`self_review`로 설정하고 `검증결과.md`를 `R`에 복사)를 추가한다.

- [ ] **Step 2: 실험07 학습팩 빌드·검증·발행**

```powershell
python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험07/question-bank.json --run tmp/review-pack/scope-e07
python docs/learning-pack-source/실험07/build_run.py tmp/review-pack/scope-e07 reviewed
python -m scripts.lab.review_pack build --root . --run tmp/review-pack/scope-e07 --stage tmp/review-pack/stage-scope-e07
python -m scripts.lab.review_pack check --folder tmp/review-pack/stage-scope-e07
python -m scripts.lab.review_pack publish --root . --experiment 7 --stage tmp/review-pack/stage-scope-e07
```
Expected: `check` 출력 `OK (mechanical checks only)`, 워크북 총 13문항(`T/F 3, 빈칸 2, 작도 1, 서술 1` 포함).

- [ ] **Step 3: 실험07 확인문제 `q7·q8·q9` 삭제 및 실험 1 기반 3문항 신규 출제**

```powershell
python .agents/skills/logic-lab-concept-check/scripts/delivery.py prepare 7 --run tmp/concept-check/scope-e07
```
- `objectives.json`·`items.json`에서 `o7`/`q7`, `o8`/`q8`, `o9`/`q9`를 삭제하고, 실험 1(6비트 `74HC00`+`74HC76`×3) 범위에서 **3개 목표·3문항**을 새로 작성한다 (`q4` 경계 이론 유지, 총 10문항 유지):
  - `q7` (`short`, `t-jk`): `74HC00` NAND로 `K=D'`를 만드는 첫 단에서 `CLR=PR=1`, 초기 `BIT1~BIT6=010010`일 때 연속 두 하강 엣지에 `D=1`→`0`을 넣은 직후 6비트 출력 추적.
  - `q8` (`mcq`, `t-jk`): `CLR=0`과 `PR1=0` 해제 순서 또는 첫 단과 둘째 단 사이 `Q'`→`K` 선이 끊겨 `K=1`로 고정됐을 때 엣지 뒤 동작 판별.
  - `q9` (`short`, `t-memory` 또는 `t-shift`): 6비트 회로의 모든 `PR`을 해제하고 `BIT1=1`을 넣은 뒤 몇 번째 하강 엣지에 `BIT6` LED가 켜지는지 계산.
- `content.py` 제약 확인: 워크북 발문 20자 비중복, 부정형 ≤ 2개, MCQ A~D 정답 개수 차이 ≤ 1.
- 블라인드 사본 생성 (`blind.py make ... --only q7,q8,q9`) → 독립 서브에이전트 블라인드 풀이 → `blind.py record` → `blind.py status` → `delivery.py check` → `delivery.py build` → `browser_check.py` → `delivery.py publish`.
Expected: 모든 검증 0 오류, `복습노트/실험07/실험07_확인문제.html` 10문항 발행.

- [ ] **Step 4: 실험07 커밋**

```powershell
git add docs/learning-pack-source/실험07 복습노트/실험07
git commit -m "chore(exp07): remove 7496/ring/johnson scope and replace 3 concept-check items"
```

---

### Task 4: 실험08 범위 축소 및 확인문제 2문항 신규 교체 (Wave 2 병렬 C)

**Files:**
- Modify: `docs/learning-pack-source/실험08/content.py`, `docs/learning-pack-source/실험08/questions.py`, `docs/learning-pack-source/실험08/figures.py`, `docs/learning-pack-source/실험08/build_run.py`, `docs/learning-pack-source/실험08/problem-explanations/table-layout.json`, `docs/learning-pack-source/실험08/검증결과.md`
- Remove: `docs/learning-pack-source/실험08/problem-explanations/{q-sync-improve,q-async-sync-compare,q-sync-wave,q-mod-and-double}.html`
- Modify: `복습노트/실험08/.pack/자료_확인문제/{objectives.json,items.json,blind-ledger.json,browser.json}`
- Regenerate: `복습노트/실험08/**`

**Interfaces:**
- Consumes: `scripts.lab.review_pack`, `logic-lab-concept-check`.
- Produces: 검증 통과된 `복습노트/실험08/` (토픽 7개, 워크북 20문항[기출/예상 10 + `q-qp-*` 10], 확인문제 12문항).

- [ ] **Step 1: 실험08 저작 원천에서 실험 2(동기식 3진 카운터) 제거**

`docs/learning-pack-source/실험08/` 수정:
- `content.py`:
  - `TOPICS`에서 `t-sync` 제거 (유지 7개: `t-start`, `t-toggle`, `t-async`, `t-decode`, `t-7490`, `t-7447`, `t-fnd`).
  - `t-start`, `t-toggle`, `t-async`, `t-decode` 본문·요약에서 실험 2(동기식 3진 카운터)와 *"시험 제외"* 문구 제거.
- `questions.py`, `build_run.py`:
  - `ORDER`에서 `q-sync-improve`, `q-async-sync-compare`, `q-sync-wave`, `q-mod-and-double` 4개 제거 (유지 10개 + `q-qp-*` 10개 = 20문항; `quiz_practice_counts` 불필요).
  - 제외된 은행 문항 4개를 `manifest['problems']`에 `status='held'`, `reason='2026-2 미실시 실험 범위 제외'`, `topics=[]`, `derived_answer=None`, `answer_status='unresolved'`로 보존하고 `authoring-index.json` `authoring_status='held'` 동기화.
  - `problem-explanations/table-layout.json`에서 제외 문항 4개 키 제거 및 해당 HTML 파일 삭제.

- [ ] **Step 2: 실험08 학습팩 빌드·검증·발행**

```powershell
python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험08/question-bank.json --run tmp/review-pack/scope-e08
python docs/learning-pack-source/실험08/build_run.py tmp/review-pack/scope-e08 reviewed
python -m scripts.lab.review_pack build --root . --run tmp/review-pack/scope-e08 --stage tmp/review-pack/stage-scope-e08
python -m scripts.lab.review_pack check --folder tmp/review-pack/stage-scope-e08
python -m scripts.lab.review_pack publish --root . --experiment 8 --stage tmp/review-pack/stage-scope-e08
```
Expected: `check` 출력 `OK (mechanical checks only)`, 워크북 총 20문항.

- [ ] **Step 3: 실험08 확인문제 `q5·q6` 삭제 및 실험 1·3 기반 2문항 신규 출제**

```powershell
python .agents/skills/logic-lab-concept-check/scripts/delivery.py prepare 8 --run tmp/concept-check/scope-e08
```
- `objectives.json`·`items.json`에서 `o5`/`q5`, `o6`/`q6`(`t-sync`)를 삭제하고 실험 1·3 범위에서 **2개 목표·2문항**을 새로 작성한다 (총 12문항 유지, 결정 `#8`):
  - `q5` (`mcq`, `t-decode`): 실험 1 비동기 2단 카운터가 `AB=10`일 때 4개 AND 디코더 출력(`A'B'`, `AB'`, `A'B`, `AB`) 중 켜지는 출력 번호와 `AB=11→00` 전이 순간의 짧은 가짜 상태 판별.
  - `q6` (`short`, `t-fnd` 또는 `t-7490`): 정정 공지 기준 `7447`↔`FND507` 핀 결선(예: `3·8번 VCC`, `d(10)→2번`, `e(9)→1번`) 또는 `7490` BCD 입력에서 켜지는 세그먼트/카운트 주기 계산.
- `content.py` 제약 확인(20자 비중복, 부정형 ≤ 3개, MCQ A~D 균형 ≤ 1).
- 블라인드 사본 생성 (`blind.py make ... --only q5,q6`) → 독립 서브에이전트 블라인드 풀이 → `blind.py record` → `blind.py status` → `delivery.py check` → `delivery.py build` → `browser_check.py` → `delivery.py publish`.
Expected: 모든 검증 0 오류, `복습노트/실험08/실험08_확인문제.html` 12문항 발행.

- [ ] **Step 4: 실험08 커밋**

```powershell
git add docs/learning-pack-source/실험08 복습노트/실험08
git commit -m "chore(exp08): remove unperformed sync counter scope and replace 2 concept-check items"
```

---

### Task 5: 실험10 범위 축소 및 확인문제 3문항 신규 교체 (Wave 2 병렬 D)

**Files:**
- Modify: `docs/learning-pack-source/실험10/content.py`, `docs/learning-pack-source/실험10/questions.py`, `docs/learning-pack-source/실험10/quiz_content.py`, `docs/learning-pack-source/실험10/figures.py`, `docs/learning-pack-source/실험10/build_run.py`, `docs/learning-pack-source/실험10/problem-explanations/table-layout.json`, `docs/learning-pack-source/실험10/검증결과.md`
- Remove: `docs/learning-pack-source/실험10/problem-explanations/{q-comparator,q-adc-types,q-qp-e10-tf-01,q-qp-e10-tf-03,q-qp-e10-short-02}.html`
- Modify: `복습노트/실험10/.pack/자료_확인문제/{objectives.json,items.json,blind-ledger.json,browser.json}`
- Regenerate: `복습노트/실험10/**`

**Interfaces:**
- Consumes: Task 1의 `manifest['quiz_practice_counts']` 지원 (`scripts/lab/review_pack/quiz_practice.py`), `scripts.lab.review_pack`, `logic-lab-concept-check`.
- Produces: 검증 통과된 `복습노트/실험10/` (토픽 7개, 워크북 14문항[기출/예상 7 + `q-qp-*` 7], 확인문제 10문항).

- [ ] **Step 1: 실험10 저작 원천에서 실험 2(비교기·ADC) 및 절차 6 제거**

`docs/learning-pack-source/실험10/` 수정:
- `content.py`:
  - `TOPICS`에서 `t-comparator`, `t-adc` 제거 (유지 7개: `t-start`, `t-opamp`, `t-summing`, `t-network`, `t-7490`, `t-oc`, `t-dac`).
  - `t-start`~`t-dac` 본문·요약에서 실험 2(ADC 비교기·Flash·SAR) 언급과 *"시험 제외"* 문구 정리(`t-start`의 DAC/ADC 용어 기본 대비와 `t-network`의 R-2R 래더 저항 비교는 경계 이론으로 유지).
  - `t-dac`에서 현장 생략된 절차 6(`10.5kΩ∥68kΩ` 병렬 실험) 항목을 제거(또는 생략 반영).
- `questions.py`, `quiz_content.py`, `build_run.py`:
  - `ORDER`에서 `q-comparator`, `q-adc-types` 2개 제거 (`q-converter-roles`, `q-resistor-network` 유지, 총 7개).
  - `NOT_INCLUDED`에 `q-comparator`, `q-adc-types`를 `('held', 'held', '2026-2 미실시 실험 범위 제외')`로 등록.
  - `quiz_content.py`의 `ITEMS`에서 `tf-01`(비교기 피드백), `tf-03`(3비트 Flash), `short-02`(SAR vs Counter) 3개 삭제 (유지 7개: `tf-02`, `tf-04`, `blank-01`, `blank-02`, `blank-03`, `board-01`, `short-01`).
  - `build_run.py`에 `M['quiz_practice_counts'] = {'true_false': 2, 'fill_blank': 3, 'breadboard': 1, 'short_answer': 1}` 추가.
  - `problem-explanations/table-layout.json`에서 제외 문항 5개 키 제거 및 해당 HTML 파일 삭제.

- [ ] **Step 2: 실험10 학습팩 빌드·검증·발행**

```powershell
python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험10/question-bank.json --run tmp/review-pack/scope-e10
python docs/learning-pack-source/실험10/build_run.py tmp/review-pack/scope-e10 reviewed
python -m scripts.lab.review_pack build --root . --run tmp/review-pack/scope-e10 --stage tmp/review-pack/stage-scope-e10
python -m scripts.lab.review_pack check --folder tmp/review-pack/stage-scope-e10
python -m scripts.lab.review_pack publish --root . --experiment 10 --stage tmp/review-pack/stage-scope-e10
```
Expected: `check` 출력 `OK (mechanical checks only)`, 워크북 총 14문항(`T/F 2, 빈칸 3, 작도 1, 서술 1` 포함).

- [ ] **Step 3: 실험10 확인문제 `q8·q9·q10` 삭제 및 실험 1(DAC) 기반 3문항 신규 출제**

```powershell
python .agents/skills/logic-lab-concept-check/scripts/delivery.py prepare 10 --run tmp/concept-check/scope-e10
```
- `objectives.json`·`items.json`에서 `o8`/`q8`, `o9`/`q9`, `o10`/`q10`을 삭제하고 실험 1(DAC) 범위에서 **3개 목표·3문항**을 새로 작성한다 (`q3` R-2R 경계 이론 유지, 총 10문항 유지):
  - `q8` (`mcq`, `t-dac`): `7404`–`7405` 사이 한 비트 연결을 개방(선 뽑기)했을 때 오실로스코프 계단 파형에서 일어나는 변화(해당 비트가 바뀌는 자리의 단 소실/병합) 판별.
  - `q9` (`mcq`, `t-dac`): 단일 전원(`+15V`/`GND`) 반전 가산증폭기에서 `V+`를 `GND`에 둘 때 계단이 잘리고 전압 분배기로 올렸을 때 계단이 나타나는 이유(출력 스윙 하한/상한 포화).
  - `q10` (`short`, `t-summing` 또는 `t-oc`): 4비트 가중 저항 DAC에서 `QD QC QB QA = 0101`(5)과 `1000`(8)의 가산 노드 유입 전류 또는 단차 비율 계산.
- `content.py` 제약 확인(20자 비중복, 부정형 ≤ 2개, MCQ A~D 균형 ≤ 1).
- 블라인드 사본 생성 (`blind.py make ... --only q8,q9,q10`) → 독립 서브에이전트 블라인드 풀이 → `blind.py record` → `blind.py status` → `delivery.py check` → `delivery.py build` → `browser_check.py` → `delivery.py publish`.
Expected: 모든 검증 0 오류, `복습노트/실험10/실험10_확인문제.html` 10문항 발행.

- [ ] **Step 4: 실험10 커밋**

```powershell
git add docs/learning-pack-source/실험10 복습노트/실험10
git commit -m "chore(exp10): remove unperformed ADC/comparator scope and replace 3 concept-check items"
```

---

### Task 6: 통합 검증·잔존 문자열 감사·백업 정리 (Wave 3 마무리)

**Files:**
- Inspect/Verify: `복습노트/실험{06,07,08,09,10}/**`
- Clean: `복습노트/실험*.backup-*` (발행 시 자동 생성된 로컬 백업 폴더 정리)

**Interfaces:**
- Consumes: Tasks 1~5의 모든 변경 사항(worktree로 실행한 경우 4개 브랜치 머지 완료 상태).
- Produces: 전체 검증 통과 보고.

- [ ] **Step 1: 실험06~10 전체 `check_pack` 실행**

```powershell
6,7,8,9,10 | ForEach-Object {
  $n = "{0:D2}" -f $_
  python -m scripts.lab.review_pack check --folder "복습노트/실험$n"
}
```
Expected: 5개 모두 `OK (mechanical checks only)` (exit code 0).

- [ ] **Step 2: 미실시 항목 잔존 문자열 감사**

```powershell
@'
import pathlib
root = pathlib.Path('.')
forbidden = {
    '실험06': ['시험 제외를 뜻하지', '74HC74', '74HC10', '74HC574', '실험 2-2', '실험 3-1', 't-jk-latch'],
    '실험07': ['시험 제외를 뜻하지', '7496', '링 카운터', '존슨 카운터', 't-7496', 't-counters'],
    '실험08': ['시험 제외를 뜻하지', '실험 2', '동기 3진', 't-sync'],
    '실험10': ['시험 제외를 뜻하지', '실험 2', 'Flash ADC', 'SAR', 't-comparator', 't-adc'],
}
bad = []
for lab, kws in forbidden.items():
    for p in (root/'복습노트'/lab).glob('*.html'):
        txt = p.read_text(encoding='utf-8')
        for kw in kws:
            if kw in txt:
                bad.append(f'{p.name}: {kw}')
assert not bad, '\n'.join(bad)
print('CLEAN: zero forbidden scope leftovers in student HTML')
'@ | python -
```
Expected: `CLEAN: zero forbidden scope leftovers in student HTML`.

- [ ] **Step 3: 전체 회귀 테스트 실행**

Run: `pytest`
Expected: ALL PASS (0 failures).

- [ ] **Step 4: 발행 백업 폴더 정리 및 `git status` 확인**

```powershell
Get-ChildItem -Path "복습노트" -Directory -Filter "*.backup-*" | Remove-Item -Recurse -Force
git status --short
```
Expected: `복습노트/` 아래 `.backup-*` 잔여물 없음, 의도된 실험06·07·08·10 및 `quiz_practice.py` 변경만 깨끗하게 커밋됨.
