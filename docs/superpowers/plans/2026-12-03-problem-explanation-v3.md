# 논회실 문제설명 v3(간결 본문 + 정답 카드) 전환 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 논리회로실험 `실험NN_문제설명.html`을 기존 7구역 고정 틀(v2)에서 `전자회로2` 스타일의 단일 간결 해설 + 마지막 독립 `정답` 카드 구조(`problem_explanation_version = 3`)로 전환하고, 스킬 문서 개정 후 기말 범위(`실험06~10`, 총 86문항)를 5개 병렬 에이전트로 재저작·검토·발행한다.

**Architecture:** Wave 1에서 `scripts/lab/review_pack/`에 하위 호환 `problem_explanation_version = 3` 계약·검증·렌더·CSS 자동 동기화를 추가하고 스킬 문서를 v3 기준으로 갱신한다(Task 1~2). Wave 2에서 5개 병렬 워커가 각 실험의 상호 배타적 경로(`docs/learning-pack-source/실험NN/`, `복습노트/실험NN/`, 전용 `tmp/v3-eNN` stage)에서 v3 원고 저작·원문/내용/브라우저 검토·`explain-stage --problem-panel`·`check`·`publish`를 수행한다(Task 3~7). Wave 3에서 전체 실험01~10 정합성·회귀 테스트·백업 정리를 일괄 마감한다(Task 8).

**Tech Stack:** Python 3.11+, pytest, Playwright (`chromium`), `scripts.lab.review_pack` (`explain-stage`, `check`, `publish`, `table_layout_upgrade`), `note-template.html`, `explanation-panel.{css,js}`.

**Spec:** 대화 내 `/grill-yourself` 설계안 (확정 `#1`~`#6`, 사용자 확정 `#7`=기말 범위 `실험06~10` 우선 전환 및 병렬 수정, 기본값 확정 `#8`=진리표·결선도 문항은 마지막 `정답` 카드에 완성표·결선 요약표/완성 그림을 직접 배치하고 풀이 본문에는 중복 없이 판단 근거만 서술).

## Global Constraints

- **하위 호환 유지:** `problem_explanation_version` 1·2(기존 `복습노트/실험01~05`)의 읽기·`check`·`publish`·회귀 테스트를 깨뜨리지 않는다. `explain-stage`의 기본 버전만 `3`으로 올린다.
- **v3 조각 계약:** 직계 `div.layer.formal[data-explanation="solve"]` 정확히 1개 + 마지막 직계 `div.sum[hidden]` 정확히 1개. `solve` 안에는 `div.answer-card[data-explanation-answer="true"]` 정확히 1개(`<h4>정답</h4>` 포함)가 있어야 하며, `answer-card` 바깥의 풀이 본문과 `answer-card` 안의 정답 본문 모두 비어 있지 않아야 한다. 중첩 `data-explanation`과 `<details>`·`<script>`·`<style>`·`on*`·인라인 `style`은 금지한다.
- **정답 카드 배치 규칙 (#8):** T/F·빈칸·단답·수식은 마지막 `정답` 카드에 정확한 답만 적는다. 진리표·상태표·브레드보드 결선도 문항은 `정답` 카드에 완성표·결선 요약표/완성 그림을 직접 두고, 위 풀이 본문에는 표/그림을 중복하지 않고 판단 근거·핵심 규칙만 간결히 서술한다.
- **불확실성 보존:** `answer_status != 'verified'`인 문항(기말 범위에서는 `실험08`의 `q-ripple-mod`, `q-mod5-pins`, `q-7447` 3문항이 `disputed`)은 `.note-warn` 또는 `warn` 클래스 블록 안에 `'답안 충돌'`(`disputed`) / `'정답 미확정'`(`unresolved`) 문구를 반드시 유지한다.
- **비수정 보호 범위:** `복습노트/실험01~05`, `복습노트/칩 정리`, `실험설명.html`, `기출문제.pdf`, `기출풀이.pdf`, `확인문제.html`, 인터랙티브 파일, `문제은행/`, `보고서/`는 건드리지 않는다. `explain-stage`는 기존 팩의 문제 패널 자산(`--problem-panel`)을 유지한다.
- **명령 실행 환경:** macOS `zsh`에서 `python3`로 저장소 루트(`/Users/hyunjun_macbook_pro/Documents/Univ/논회실`)에서 실행한다. Wave 2 병렬 워커는 서로 겹치지 않는 stage 경로(`tmp/v3-stage-e06` ~ `tmp/v3-stage-e10`)만 사용한다.

## Review Focus

1. **`answer-card` 내부에 수식(`$$...$$`) 또는 표(`<table>`)가 들어갈 때 카드 중첩 및 `table-layout.json` 불일치:** `.answer-card` 안의 `.equation-card`/`.table-card`가 `--bg` 배경으로 대비를 유지하고 `table-layout.json` 키(`<id>/explanation/<n>`)가 깨지지 않아야 한다 → **Task 1**의 `test_v3_answer_card_with_table_and_equation` 및 브라우저 테스트로 고정한다.
2. **빈 풀이 본문 또는 제목(`<h4>정답</h4>`)만 있는 빈 `answer-card` 통과 방지:** 정답 카드만 있고 풀이가 없거나 `<h4>정답</h4>`만 있고 답이 비어 있는 조각은 검증에서 거부되어야 한다 → **Task 1**의 `test_v3_empty_body_or_empty_answer_rejected`로 고정한다.
3. **`disputed`/`unresolved` 문항의 경고 누락 또는 비경고 요소 오배치:** 일반 `<p>`에만 문자열이 있고 `.note-warn`/`warn` 블록이 없는 경우 거부되어야 한다 → **Task 1**의 `test_v3_non_verified_requires_warn_block` 및 **Task 5**(`실험08` disputed 3문항)의 `check_pack`으로 고정한다.
4. **v3 CSS 자동 동기화 및 `실험설명.html` 비오염:** 기존 v2 팩을 v3로 `explain-stage`할 때 `--sync-explanation-template`을 따로 주지 않아도 `/* explanation-v3:start */.../* explanation-v3:end */`가 동봉 `note-template.html`에 들어가야 하고, `table_layout_upgrade`가 이 블록을 `실험설명.html`로 복사하지 않아야 한다 → **Task 1**의 `test_v3_stage_auto_syncs_v3_css_without_leaking_to_note_layout`으로 고정한다.
5. **Wave 2 병렬 완료 후 잔존 백업·`실험06` 원천 드리프트·패널 자산 유실:** `실험06`의 `explanations.py`와 `problem-explanations/*.html` 바이트 일치, `실험06~10` 전부 `.pack/assets/explanation-panel.{css,js}` 유지, `복습노트/실험NN.backup-*` 잔존 0건을 확인해야 한다 → **Task 3**의 바이트 일치 확인 및 **Task 8**의 전수 감사 게이트로 고정한다.

---

## Parallel Execution Topology

```
Wave 1 (선행 2개 — 순차)
  ├─ Task 1: v3 파이프라인(검증·버전 분기·렌더·템플릿 CSS·테스트) 구현
  └─ Task 2: logic-lab-problem-explain 및 logic-lab-review-pack 스킬 문서 v3 갱신

Wave 2 (5개 완전 병렬 — 수정 파일 100% 상호 배타적)
  ├─ Task 3: 실험06 (20문항, explanations.py·build_run.py 포함) v3 재저작·검토·발행
  ├─ Task 4: 실험07 (13문항) v3 재저작·검토·발행
  ├─ Task 5: 실험08 (20문항, disputed 3문항 포함) v3 재저작·검토·발행
  ├─ Task 6: 실험09 (19문항) v3 재저작·검토·발행
  └─ Task 7: 실험10 (14문항) v3 재저작·검토·발행

Wave 3 (통합 검증 1개)
  └─ Task 8: 전체 실험01~10 check_pack·패널/잔존물 감사·전체 pytest·백업 정리
```

**Wave 2 병렬 파일 소유 경계:**
- **Task 3 (실험06):** `docs/learning-pack-source/실험06/**`, `복습노트/실험06/**`, `tmp/v3-stage-e06`
- **Task 4 (실험07):** `docs/learning-pack-source/실험07/**`, `복습노트/실험07/**`, `tmp/v3-stage-e07`
- **Task 5 (실험08):** `docs/learning-pack-source/실험08/**`, `복습노트/실험08/**`, `tmp/v3-stage-e08`
- **Task 6 (실험09):** `docs/learning-pack-source/실험09/**`, `복습노트/실험09/**`, `tmp/v3-stage-e09`
- **Task 7 (실험10):** `docs/learning-pack-source/실험10/**`, `복습노트/실험10/**`, `tmp/v3-stage-e10`

---

### Task 1: `problem_explanation_version = 3` 파이프라인·템플릿 CSS·테스트 구현

**Files:**
- Modify: `scripts/lab/review_pack/manifest.py:100,146-153`
- Modify: `scripts/lab/review_pack/explanation_content.py:11-24,67-142`
- Modify: `scripts/lab/review_pack/quiz_practice.py:19-20`
- Modify: `scripts/lab/review_pack/render.py:134`
- Modify: `scripts/lab/review_pack/explanation_checks.py:14`
- Modify: `scripts/lab/review_pack/html2md.py:152`
- Modify: `scripts/lab/review_pack/publish.py:25`
- Modify: `scripts/lab/review_pack/table_layout_upgrade.py:72`
- Modify: `scripts/lab/review_pack/__main__.py:32`
- Modify: `scripts/lab/review_pack/explanation_stage.py:11,49-62`
- Modify: `scripts/lab/review_pack/explanation_render.py:86-89`
- Modify: `.claude/skills/logic-lab-review-pack/assets/note-template.html:147-154`
- Test: `tests/test_review_pack_explanation_content.py`
- Test: `tests/test_review_pack_explanation_stage.py`
- Test: `tests/test_review_pack_explanation_render.py`
- Test: `tests/test_review_pack_explanation_browser.py`
- Test: `tests/test_review_pack_explanation_published.py`
- Test: `tests/test_review_pack_problem_panel.py`
- Test: `tests/test_review_pack_quiz_policy.py`

**Interfaces:**
- Produces:
  - `manifest.EXPLANATION_VERSIONS = (1, 2, 3)`
  - `explanation_content.SECTIONS_BY_VERSION[3] = ('solve',)`
  - `explanation_content.validate_fragment(fragment: str, ident: str, state: str, *, version: int = 1) -> None` (supports `version=3`)
  - `explanation_stage.prepare_explanation_stage(folder: Path, author_root: Path, stage: Path, *, sync_explanation_template: bool = False, explanation_version: int = 3, problem_panel: bool = False) -> Path`
  - CLI: `python3 -m scripts.lab.review_pack explain-stage --explanation-version {1,2,3}` (default `3`)
  - Template block in `note-template.html`: `/* explanation-v3:start */` … `/* explanation-v3:end */`

- [ ] **Step 1: v3 계약 및 실패 모드 단위 테스트 작성**

`tests/test_review_pack_explanation_content.py`에 v3 fixture(`FRAGMENT_V3`)와 아래 테스트를 추가한다:
```python
FRAGMENT_V3 = '''<div class="layer formal" data-explanation="solve">
<p>선택선 $S=0$이면 첫 번째 입력 $I_0$이 출력으로 연결돼요.</p>
<div class="answer-card" data-explanation-answer="true"><h4>정답</h4><p><strong>$Y = I_0$</strong></p></div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#t-mux">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">선택선 값 $S$가 곧 출력 입력 번호예요.</p><p>정답: $Y=I_0$</p></div>'''

def test_v3_valid_fragment_and_manifest(tmp_path): ...
def test_v3_empty_body_or_empty_answer_rejected(tmp_path): ...
def test_v3_extra_or_nested_section_and_missing_answer_rejected(tmp_path): ...
def test_v3_non_verified_requires_warn_block(tmp_path): ...
def test_v3_answer_card_with_table_and_equation(tmp_path): ...
```
각 테스트의 핵심 단언:
- `test_v3_valid_fragment_and_manifest`: `m['problem_explanation_version'] = 3`일 때 `validate_manifest(m) == []`, `output_names(4, review_presentation_version=2, problem_explanation_version=3)['explanation_html'] == '실험04_문제설명.html'`, `load_explanations(m, data, root)` 성공.
- `test_v3_empty_body_or_empty_answer_rejected`: (a) `solve` 안에 `answer-card`·`.concept-ref`만 있고 풀이 본문이 비면 `ValueError`, (b) `answer-card` 안에 `<h4>정답</h4>`만 있고 답 내용이 비면 `ValueError`.
- `test_v3_extra_or_nested_section_and_missing_answer_rejected`: 추가 `data-explanation="recall"`, 중첩 `data-explanation`, `data-explanation-answer` 0개 또는 2개, `div.sum[hidden]`이 마지막 직계 요소가 아닌 경우 모두 `ValueError`.
- `test_v3_non_verified_requires_warn_block`: `answer_status='disputed'`/`'unresolved'`일 때 일반 `<p>답안 충돌</p>`만 있으면 `ValueError`, `<div class="note-warn"><p>답안 충돌: ...</p></div>` 또는 `<div class="warn">...</div>`가 있으면 통과.
- `test_v3_answer_card_with_table_and_equation`: `answer-card` 안에 `<table>`과 `<p>$$Y=I_0$$</p>`가 있을 때 `validate_fragment(..., version=3)` 통과 및 `separate_tables(separate_equations(...))`가 `.table-card`·`.equation-card`를 유지.

`tests/test_review_pack_quiz_policy.py`에 `m['problem_explanation_version'] = 3`일 때 `validate_manifest(m) == []`를 검증하는 `test_quiz_practice_accepts_explanation_v3` 추가.

`tests/test_review_pack_explanation_stage.py`에:
- `test_explain_stage_cli_defaults_to_v3_and_allows_v1_v2`: 기본 호출이 `problem_explanation_version == 3`, `--explanation-version 2`와 `1`이 각각 `2`, `1`을 기록함을 확인.
- `test_v3_stage_auto_syncs_v3_css_without_leaking_to_note_layout`: v3 CSS가 빠진 기존 팩에서 `sync_explanation_template=False`로 `prepare_explanation_stage(..., explanation_version=3)` 호출 시 stage의 `note-template.html`과 `실험04_문제설명.html`에 `/* explanation-v3:start */`가 자동 주입되고, `table_layout_upgrade._layout_css()` 출력에는 `explanation-v3`가 포함되지 않음을 확인.
- 기존 v2 기본값 전제 테스트(`test_v2_stage_preserves_others_and_resets_review`, `test_v2_invalid_author_does_not_write_stage_or_source`, `test_unreviewed_v2_cannot_publish`)에는 명시적으로 `explanation_version=2`를 전달하도록 보정.

- [ ] **Step 2: 새 테스트가 현재 코드에서 실패하는지 확인**

Run: `python3 -m pytest tests/test_review_pack_explanation_content.py tests/test_review_pack_explanation_stage.py tests/test_review_pack_quiz_policy.py -v`
Expected: FAIL (`Unsupported explanation version` / `problem_explanation_version requires version 1 or 2` 등)

- [ ] **Step 3: 버전 상수 확장 및 `_validate_v3` 구현**

- `scripts/lab/review_pack/manifest.py`: `EXPLANATION_VERSIONS = (1, 2, 3)` 정의 후 `output_names`와 `validate_manifest`에서 사용(에러 메시지 `'problem_explanation_version requires version 1, 2, or 3 and workbook version 2'`).
- `scripts/lab/review_pack/quiz_practice.py:19`: `manifest.get('problem_explanation_version') not in (2, 3)`으로 변경.
- `scripts/lab/review_pack/{render,explanation_checks,html2md,publish,table_layout_upgrade}.py`: `(1, 2)` 비교를 `EXPLANATION_VERSIONS`로 통일.
- `scripts/lab/review_pack/explanation_content.py`:
  - `SECTIONS_BY_VERSION[3] = ('solve',)` 추가.
  - `_has_visible_content(node, *, exclude=()) -> bool`: 텍스트 노드(`_body_text` 기준, `h1~h6`·`.layer-title`·`hidden`·`aria-hidden="true"` 제외) 또는 `img`·`svg`·`table` 요소가 있으면 `True`.
  - `_validate_v3(root, ident: str, state: str) -> None`:
    - 직계 `data-explanation`이 정확히 `('solve',)` 1개이며 중첩 `data-explanation`이 없고 `solve`가 `layer`·`formal` 클래스를 가짐.
    - 마지막 비공백 직계 요소가 `div.sum[hidden]` 1개이고 내용이 있음.
    - `solve` 안의 `[data-explanation-answer="true"]`가 정확히 1개(`div.answer-card`)이며 `_has_visible_content(answer)`가 `True`임.
    - `solve`에서 `answer`·`.concept-ref`를 제외한 풀이 본문에 `_has_visible_content`가 `True`임.
    - `state != 'verified'`이면 `solve` 안의 `warn` 또는 `note-warn` 클래스를 가진 요소 텍스트에 `'답안 충돌'`(`disputed`) / `'정답 미확정'`(`unresolved`)이 포함됨.
  - `validate_fragment`: `version == 3`일 때 공통 금지 태그/속성/URL 검사 + `_validate_v3` 수행 후 반환(v1/v2의 `eli5`/`warn` 필수, `recall cue`, `retry 1~3 li` 검사는 v1/v2 경로에만 유지).

- [ ] **Step 4: 렌더러·스테이지·CLI·템플릿 CSS 구현**

- `.claude/skills/logic-lab-review-pack/assets/note-template.html`: `/* note-reading:end */` 바로 아래에 아래 CSS 블록 추가:
  ```css
    /* explanation-v3:start */
    body[data-explanation-version="3"] details.problem-inline[hidden] + [data-explanation="solve"] { margin-top: var(--s4); padding-top: 0; border-top: 0; }
    .answer-card { margin-top: var(--s5); padding: var(--s4); background: var(--surface); border: 1px solid var(--line); border-left: 3px solid var(--accent); border-radius: var(--radius); }
    .answer-card > :first-child { margin-top: 0; }
    .answer-card > :last-child { margin-bottom: 0; }
    .answer-card > h4 { margin: 0 0 var(--s2); font-size: var(--fs-label); font-weight: 700; color: var(--accent-ink); }
    .answer-card .equation-card, .answer-card .table-card { background: var(--bg); }
    .note-warn { margin: var(--s4) 0; padding: var(--s3) var(--s4); background: var(--surface); border-left: 3px solid var(--warn); border-radius: var(--radius); font-size: var(--fs-sub); }
    .note-warn > :first-child { margin-top: 0; }
    .note-warn > :last-child { margin-bottom: 0; }
    .concept-ref { margin-top: var(--s4); font-size: var(--fs-small); color: var(--ink-2); }
    @media print { .answer-card { break-inside: avoid; } }
    /* explanation-v3:end */
  ```
- `scripts/lab/review_pack/explanation_render.py`:
  - `version = manifest['problem_explanation_version']`
  - `SUBTITLE`: `version == 3`이면 `'핵심 풀이와 정답을 간결하게 정리해요.'`, v1/v2는 기존 `'첫 줄부터 완성 답과 검산까지 함께 풀어요.'` 유지.
  - `<body` 치환 시 `f'<body data-problem-explanation="true" data-explanation-version="{version}"'` 기록(v1/v2는 기존 바이트 보존을 위해 `version == 3`일 때만 `data-explanation-version="3"`을 덧붙이거나, 기존 발행본 `check_explanations` 바이트 비교를 깨뜨리지 않도록 `version == 3` 분기로만 속성 추가!).
  - **중요:** `check_explanations`([explanation_checks.py:22](file:///Users/hyunjun_macbook_pro/Documents/Univ/논회실/scripts/lab/review_pack/explanation_checks.py#L22))가 기존 v2 팩을 다시 렌더해 바이트 비교하므로, v1/v2 출력 바이트는 단 1바이트도 바꾸지 않는다.
- `scripts/lab/review_pack/explanation_stage.py`:
  - 기본값 `explanation_version: int = 3`.
  - `explanation_version == 3`이거나 `sync_explanation_template=True`일 때 `note-template.html`에서 `/* explanation-v3:start */.../* explanation-v3:end */` 블록을 추출해 stage의 `.pack/assets/note-template.html`에 삽입/갱신(`/* 위젯 */` 앞 앵커 사용).
- `scripts/lab/review_pack/__main__.py:32`: `--explanation-version`을 `choices=(1, 2, 3), default=3`으로 변경.

- [ ] **Step 5: 발행본/브라우저/패널 회귀 테스트를 v2·v3 버전 분기로 정비하고 v3 브라우저 테스트 추가**

- `tests/test_review_pack_explanation_published.py`: `test_experiment_coverage`, `test_recall_published`, `test_published_recall`이 각 실험 `manifest['problem_explanation_version']`을 읽어 v2면 기존 7구역·`recall` 단언, v3면 단일 `solve` + `answer-card[data-explanation-answer="true"]` 단언을 수행하도록 분기.
- `tests/test_review_pack_explanation_browser.py`:
  - `test_all_published_explanations_without_js`, `test_published_recall_and_summary`도 v2/v3 버전 분기 적용(v3는 `[data-explanation-answer="true"]` 가시성 + `.sum:not([hidden])` 가시성 확인).
  - `test_generated_v3_concise_explanation_and_answer_card(browser, tmp_path, width, theme)` 추가: `FRAGMENT_V3`(+ 내부 표·수식 포함)를 375px/1280px × light/dark + no-JS로 검증(`answer-card` 가시성, 내부 `.table-card`/`.equation-card` 배경 ≠ `answer-card` 배경 & border ≥ 1px & padding ≥ 16px, 데스크톱 `solve` 상단 border 0px, `katex-error == 0`, `scrollWidth <= innerWidth`, 우측 요약 패널 표시).
- `tests/test_review_pack_problem_panel.py`:
  - `pilot`([L14-L16](file:///Users/hyunjun_macbook_pro/Documents/Univ/논회실/tests/test_review_pack_problem_panel.py#L14-L16))에서 `실험09/.pack/manifest.json`의 현재 `problem_explanation_version`을 읽어 `prepare_explanation_stage`에 넘기도록 보정(Wave 2 전 v2와 후 v3 모두 통과).
  - `test_experiment_10_gets_problem_panel_by_default`([L34](file:///Users/hyunjun_macbook_pro/Documents/Univ/논회실/tests/test_review_pack_problem_panel.py#L34)): 기본 `explain-stage` 경로는 `FRAGMENT_V3`로 테스트(기본값 v3 검증).

- [ ] **Step 6: 단위·브라우저·발행본 테스트 실행 및 통과 확인**

Run:
```bash
python3 -m pytest \
  tests/test_review_pack_explanation_content.py \
  tests/test_review_pack_explanation_recall.py \
  tests/test_review_pack_explanation_render.py \
  tests/test_review_pack_explanation_stage.py \
  tests/test_review_pack_explanation_published.py \
  tests/test_review_pack_explanation_browser.py \
  tests/test_review_pack_problem_panel.py \
  tests/test_review_pack_quiz_policy.py -v
```
Expected: ALL PASS (기존 `복습노트/실험01~10` v2 팩과 새 v3 단위·브라우저 테스트 모두 통과)

- [ ] **Step 7: 커밋**

```bash
git add scripts/lab/review_pack/ .claude/skills/logic-lab-review-pack/assets/note-template.html tests/
git commit -m "feat(review-pack): add concise problem explanation v3 with answer card"
```

---

### Task 2: `logic-lab-problem-explain` 및 `logic-lab-review-pack` 스킬 문서 v3 갱신

**Files:**
- Modify: `.claude/skills/logic-lab-problem-explain/SKILL.md`
- Modify: `.claude/skills/logic-lab-problem-explain/references/format.md`
- Modify: `.claude/skills/logic-lab-problem-explain/references/authoring.md`
- Modify: `.claude/skills/logic-lab-problem-explain/references/verification.md`
- Modify: `.claude/skills/logic-lab-review-pack/SKILL.md`
- Modify: `.claude/skills/logic-lab-review-pack/references/quiz-practice.md`

**Interfaces:**
- Consumes: Task 1의 `problem_explanation_version = 3` 계약, `div.answer-card[data-explanation-answer="true"]`, `.note-warn`, `.concept-ref`, 간결 `div.sum[hidden]`, `explain-stage --explanation-version {1,2,3}` (기본값 `3`).
- Produces: Wave 2 병렬 워커 5명이 그대로 따를 수 있는 v3 저작·검증 지침.

- [ ] **Step 1: `logic-lab-problem-explain` 스킬 본문과 3개 reference 문서 갱신**

수정할 핵심 내용(기존 v1/v2 호환 설명은 유지하되 신규·기본 저작을 v3로 전환):
1. `.claude/skills/logic-lab-problem-explain/SKILL.md`:
   - `description`과 도입 문구: 핵심 판단·필요한 풀이만 간결하게 설명하고 마지막에 정확한 정답 카드를 제시하는 v3 방식으로 갱신.
   - 7구역 전후 대조 문구([L28](file:///Users/hyunjun_macbook_pro/Documents/Univ/논회실/.claude/skills/logic-lab-problem-explain/SKILL.md#L28))를 v3 단일 `solve` + `.answer-card` + 간결 `sum` 기준으로 교체.
   - `explain-stage` 기본값이 `v3`임을 명시하고 macOS/Linux의 `python3` 실행 예시 유지.
2. `.claude/skills/logic-lab-problem-explain/references/format.md`:
   - `problem_explanation_version=3` 신규 기본 계약 명시(`solve` 1구역 + `div.answer-card[data-explanation-answer="true"]` 1개 + 마지막 `div.sum[hidden]` 1개, `explanation-v3` CSS 자동 동기화).
   - v1(6구역)·v2(7구역)는 기존 발행 팩 호환용으로 `--explanation-version 1|2` 지정 시 유지됨을 명시.
3. `.claude/skills/logic-lab-problem-explain/references/authoring.md`:
   - v3 마크업 예제(단답/T/F, 수식, 소문항 `(1)`/`(2)`, 진리표·결선도 문항)를 명시.
   - **간결 해설 원칙:** 문제 재진술(`understand`)·고정 `recall` 상자·`start` 분리·형식적 `retry`를 쓰지 않음. 첫 문장에서 바로 핵심 판단/원리로 들어가고, 답을 바꾸는 조건·검산만 필요한 문항에 1문장 이내로 녹임.
   - **정답 카드 원칙 (#8):** 마지막 `div.answer-card[data-explanation-answer="true"]` 안에 `<h4>정답</h4>`과 정확한 답만 적음. 진리표·상태표·브레드보드 결선도 문항은 완성표·결선 요약표/완성 그림을 정답 카드에 직접 배치하고 위 풀이 본문에는 표/그림을 중복하지 않음.
   - **경고·개념 링크·요약:** `disputed`/`unresolved`는 `.note-warn` 안에 `'답안 충돌'`/`'정답 미확정'` 필수. 일반 문항의 치명적 함정은 필요할 때만 `.note-warn` 1개. 개념 링크는 정답 카드 아래 `<p class="concept-ref"><a href="{{NOTE_HREF}}#토픽ID">관련 개념 보기</a></p>` 1줄. `div.sum[hidden]`은 `<p class="sum-lead">...</p>` + 1~2문장(핵심 판단 + 정답 한 줄).
   - 기존 `table-layout.json` 규칙 유지(정답 카드로 표가 옮겨가도 `<id>/explanation/<n>` 순번과 열 머리글을 맞출 것).
4. `.claude/skills/logic-lab-problem-explain/references/verification.md`:
   - 7구역 점검 문구를 v3 점검 항목(핵심 판단 충분성·군더더기 제거·`answer-card` 정확성/중복 없음·표/수식 카드 대비·`disputed`/`unresolved` 경고 보존·요약 일치·데스크톱 첫 구역 상단 구분선 없음)으로 갱신.
5. `.claude/skills/logic-lab-review-pack/SKILL.md` & `references/quiz-practice.md`:
   - 신규 학습팩 생성 시 `problem_explanation_version=3`으로 안내 갱신(`quiz-practice.md` JSON 코드 블록의 기존 `quiz_practice_version: 1`, `counts`, `apply_to`, `preserve_on`은 `test_review_pack_quiz_skill.py`가 파싱하므로 그대로 보존).

- [ ] **Step 2: 스킬 참조 링크 및 정책 테스트 확인**

Run: `python3 -m pytest tests/test_review_pack_quiz_skill.py -v`
Expected: PASS (2 passed)

- [ ] **Step 3: 커밋**

```bash
git add .claude/skills/logic-lab-problem-explain/ .claude/skills/logic-lab-review-pack/
git commit -m "docs(skills): update logic-lab problem-explain guidelines for concise v3"
```

---

### Wave 2 공통 절차 (Tasks 3~7 병렬 실행 규칙)

Tasks 3~7은 수정 파일과 stage 경로가 100% 상호 배타적이므로 **5개 서브에이전트로 동시에 실행**한다. 각 워커는 반드시 아래 공통 품질 규칙을 따른다:
1. **원문·정답 불변:** 각 문항의 사실·수치·핀 번호·진리표 값·수식·`derived_answer`·그림 경로(`.pack/figures/...`)·`table-layout.json` 열 구조를 임의로 바꾸지 않는다. 기존 v2 조각과 `복습노트/실험NN/.pack/manifest.json` 및 `workbook-question.json`을 대조하며 v3로 압축·재구성한다.
2. **정답 카드 배치 (#8):**
   - T/F·빈칸·단답·수식·서술형: 풀이 본문에 핵심 판단과 근거만 2~5문장(또는 필요한 식/소문항 전개)으로 적고, 마지막 `div.answer-card[data-explanation-answer="true"]`에 `<h4>정답</h4>`과 정확한 최종 답만 깔끔하게 적는다.
   - 진리표·상태표·브레드보드 결선도 문항: 풀이 본문에는 표/완성 그림을 중복하지 않고 핀/상태 결정 규칙·핵심 경계 행 근거만 간결히 적고, `div.answer-card` 안에 `<h4>정답</h4>`과 완성표·결선 요약표/완성 그림을 직접 배치한다.
3. **표 레이아웃 정합성:** 기존 `table-layout.json`에 등록된 `<id>/explanation/<n>` 표 개수·순서·열 머리글이 새 v3 조각과 정확히 일치하는지 확인한다.
4. **스테이징 → 검토 → 발행 순서:**
   ```bash
   python3 -m scripts.lab.review_pack explain-stage \
     --folder 복습노트/실험NN \
     --author-root docs/learning-pack-source/실험NN/problem-explanations \
     --stage tmp/v3-stage-eNN \
     --problem-panel
   ```
   - `tmp/v3-stage-eNN/.pack/problem-explanations/검증결과.md`를 v3 원문 대조·내용 검토·브라우저 검토 결과로 갱신하고 `docs/learning-pack-source/실험NN/problem-explanations/검증결과.md`에도 동일하게 반영한다.
   - Playwright(375px/1280px × light/dark)로 `tmp/v3-stage-eNN/실험NN_문제설명.html`의 전 문항을 열어 `pageerror == 0`, `katex-error == 0`, `img.naturalWidth > 0`, `scrollWidth <= innerWidth`, `[data-explanation-answer="true"]` 가시성, `#panel-prob` 동작을 실측 확인한다.
   - 검토 통과 후 `tmp/v3-stage-eNN/.pack/manifest.json`의 `explanation_checks`를 `{"source_visual": "pass", "content": "self_review", "independent": "not_run", "browser": "pass"}`로 갱신하고 `generated_files` 일치 여부를 `check`로 확인한다.
   - `python3 -m scripts.lab.review_pack check --folder tmp/v3-stage-eNN` 통과 후 `python3 -m scripts.lab.review_pack publish --root . --stage tmp/v3-stage-eNN --experiment N` 실행.
   - 발행 후 `tmp/v3-stage-eNN` 임시 폴더 정리(백업 폴더 `복습노트/실험NN.backup-*`는 Task 8 통합 검증 통과 후 제거).

---

### Task 3: [Wave 2 병렬] 실험06 문제설명 v3 전환 (20문항)

**Files:**
- Modify: `docs/learning-pack-source/실험06/explanations.py`
- Modify: `docs/learning-pack-source/실험06/build_run.py:137` (`problem_explanation_version = 3`)
- Modify: `docs/learning-pack-source/실험06/problem-explanations/*.html` (20개 included 문항)
- Modify: `docs/learning-pack-source/실험06/problem-explanations/검증결과.md`
- Output: `복습노트/실험06/실험06_문제설명.html`, `복습노트/실험06/.pack/**`

**Interfaces:**
- Consumes: Task 1의 v3 파이프라인, Task 2의 v3 저작 지침.
- Produces: `problem_explanation_version = 3`으로 발행된 `복습노트/실험06` 및 `explanations.py`와 바이트 일치하는 20개 v3 HTML 조각.

- [ ] **Step 1: 실험06 원고 20문항 v3 재저작 및 `explanations.py` 동기화**
  - 대상 20문항(`q-diff`, `q-latch`, `q-ff`, `q-sr-nand-00`, `q-rs-latch`, `q-dff-table`, `q-dff-design`, `q-tff`, `q-74hc76`, `q-p-76-trace`, `q-qp-e06-tf-01..04`, `q-qp-e06-blank-01..03`, `q-qp-e06-board-01`, `q-qp-e06-short-01..02`).
  - `docs/learning-pack-source/실험06/explanations.py`를 v3 빌더(`solve` + 선택적 `.note-warn` + `.answer-card` + `.concept-ref` + 간결 `sum`)로 개편하고, `explanations.E`에서 20개 조각을 `docs/learning-pack-source/실험06/problem-explanations/<id>.html`로 내보내 바이트 일치를 확인한다. `table-layout.json`의 8개 `*/explanation/*` 표와 일치해야 한다.
  - `docs/learning-pack-source/실험06/build_run.py`의 `manifest['problem_explanation_version'] = 3` 갱신.

- [ ] **Step 2: `explain-stage` → Playwright 브라우저 검증 → `검증결과.md`·`explanation_checks` 갱신 → `check` → `publish`**
  - stage 경로: `tmp/v3-stage-e06` (`--problem-panel` 필수).
  - Run: `python3 -m scripts.lab.review_pack check --folder 복습노트/실험06`
  - Expected: `OK (mechanical checks only)` 및 `manifest['problem_explanation_version'] == 3`.

- [ ] **Step 3: 바이트 일치 확인**
  - Run: `python3 -c "import sys, pathlib; sys.path.insert(0, 'docs/learning-pack-source/실험06'); import explanations; root=pathlib.Path('docs/learning-pack-source/실험06/problem-explanations'); assert all((root/f'{k}.html').read_text(encoding='utf-8')==v for k,v in explanations.E.items()); print('OK', len(explanations.E))"`
  - Expected: `OK 20`

---

### Task 4: [Wave 2 병렬] 실험07 문제설명 v3 전환 (13문항)

**Files:**
- Modify: `docs/learning-pack-source/실험07/build_run.py:19` (`problem_explanation_version=3`)
- Modify: `docs/learning-pack-source/실험07/problem-explanations/*.html` (13개 included 문항)
- Modify: `docs/learning-pack-source/실험07/problem-explanations/검증결과.md`
- Output: `복습노트/실험07/실험07_문제설명.html`, `복습노트/실험07/.pack/**`

**Interfaces:**
- Consumes: Task 1의 v3 파이프라인, Task 2의 v3 저작 지침.
- Produces: `problem_explanation_version = 3`으로 발행된 `복습노트/실험07` (13문항).

- [ ] **Step 1: 실험07 원고 13문항 v3 재저작**
  - 대상 13문항(`q-sr`, `q-p2s`, `q-convert`, `q-jkff`, `q-ff-design`, `q-6bit-jk`, `q-qp-e07-tf-01`, `q-qp-e07-tf-02`, `q-qp-e07-tf-04`, `q-qp-e07-blank-01`, `q-qp-e07-blank-02`, `q-qp-e07-board-01`, `q-qp-e07-short-01`).
  - `q-qp-e07-board-01/explanation/0` 결선 요약표와 완성 그림은 `answer-card`에 직접 배치하고 `table-layout.json` 열 머리글을 유지한다.
  - `docs/learning-pack-source/실험07/build_run.py`의 `problem_explanation_version=3` 갱신.

- [ ] **Step 2: `explain-stage` → Playwright 브라우저 검증 → `검증결과.md`·`explanation_checks` 갱신 → `check` → `publish`**
  - stage 경로: `tmp/v3-stage-e07` (`--problem-panel` 필수).
  - Run: `python3 -m scripts.lab.review_pack check --folder 복습노트/실험07`
  - Expected: `OK (mechanical checks only)` 및 `manifest['problem_explanation_version'] == 3`.

---

### Task 5: [Wave 2 병렬] 실험08 문제설명 v3 전환 (20문항, `disputed` 3문항 포함)

**Files:**
- Modify: `docs/learning-pack-source/실험08/build_run.py:46` (`problem_explanation_version=3`)
- Modify: `docs/learning-pack-source/실험08/problem-explanations/*.html` (20개 included 문항)
- Modify: `docs/learning-pack-source/실험08/problem-explanations/검증결과.md`
- Output: `복습노트/실험08/실험08_문제설명.html`, `복습노트/실험08/.pack/**`

**Interfaces:**
- Consumes: Task 1의 v3 파이프라인, Task 2의 v3 저작 지침.
- Produces: `problem_explanation_version = 3`으로 발행된 `복습노트/실험08` (20문항, `disputed` 3문항 `.note-warn` 경고 보존).

- [ ] **Step 1: 실험08 원고 20문항 v3 재저작**
  - 대상 20문항(`q-async-char`, `q-jk-toggle`, `q-jk-toggle-3pin`, `q-ripple-mod`, `q-xbit-ymod`, `q-ripple-wave`, `q-mod5-pins`, `q-mod5-pins-graded`, `q-and-gates`, `q-7447`, `q-qp-e08-tf-01..04`, `q-qp-e08-blank-01..03`, `q-qp-e08-board-01`, `q-qp-e08-short-01..02`).
  - **필수 확인:** `disputed` 3문항(`q-ripple-mod`, `q-mod5-pins`, `q-7447`)에 `<div class="note-warn">` 안에 `'답안 충돌'` 문구와 출처별 차이·판정 근거를 반드시 유지한다.
  - `table-layout.json`의 5개 `*/explanation/*` 표(`q-jk-toggle`, `q-xbit-ymod`, `q-ripple-wave`, `q-7447`, `q-qp-e08-board-01`)를 `answer-card`로 배치하며 열 머리글을 유지한다.
  - `docs/learning-pack-source/실험08/build_run.py`의 `problem_explanation_version=3` 갱신.

- [ ] **Step 2: `explain-stage` → Playwright 브라우저 검증 → `검증결과.md`·`explanation_checks` 갱신 → `check` → `publish`**
  - stage 경로: `tmp/v3-stage-e08` (`--problem-panel` 필수).
  - Run: `python3 -m scripts.lab.review_pack check --folder 복습노트/실험08`
  - Expected: `OK (mechanical checks only)` 및 `manifest['problem_explanation_version'] == 3`.

---

### Task 6: [Wave 2 병렬] 실험09 문제설명 v3 전환 (19문항)

**Files:**
- Modify: `docs/learning-pack-source/실험09/build_run.py` (`problem_explanation_version=3`이 있다면 갱신)
- Modify: `docs/learning-pack-source/실험09/problem-explanations/*.html` (19개 included 문항)
- Modify: `docs/learning-pack-source/실험09/problem-explanations/검증결과.md`
- Output: `복습노트/실험09/실험09_문제설명.html`, `복습노트/실험09/.pack/**`

**Interfaces:**
- Consumes: Task 1의 v3 파이프라인, Task 2의 v3 저작 지침.
- Produces: `problem_explanation_version = 3`으로 발행된 `복습노트/실험09` (19문항).

- [ ] **Step 1: 실험09 원고 19문항 v3 재저작**
  - 대상 19문항(`q-ram-role`, `q-sram-def`, `q-sram-cell`, `q-write0`, `q-write1`, `q-read-op-rw`, `q-apart1`, `q-bpart1`, `q-bpart0`, `q-qp-e09-tf-01..04`, `q-qp-e09-blank-01..03`, `q-qp-e09-board-01`, `q-qp-e09-short-01..02`).
  - `table-layout.json`의 4개 `*/explanation/*` 표(`q-apart1`, `q-bpart1`, `q-bpart0`, `q-qp-e09-board-01`)와 완성 그림을 `answer-card`에 직접 배치하며 열 머리글을 유지한다.

- [ ] **Step 2: `explain-stage` → Playwright 브라우저 검증 → `검증결과.md`·`explanation_checks` 갱신 → `check` → `publish`**
  - stage 경로: `tmp/v3-stage-e09` (`--problem-panel` 필수).
  - Run: `python3 -m scripts.lab.review_pack check --folder 복습노트/실험09`
  - Expected: `OK (mechanical checks only)` 및 `manifest['problem_explanation_version'] == 3`.

---

### Task 7: [Wave 2 병렬] 실험10 문제설명 v3 전환 (14문항)

**Files:**
- Modify: `docs/learning-pack-source/실험10/build_run.py` (`problem_explanation_version=3`)
- Modify: `docs/learning-pack-source/실험10/problem-explanations/*.html` (14개 included 문항)
- Modify: `docs/learning-pack-source/실험10/problem-explanations/검증결과.md`
- Output: `복습노트/실험10/실험10_문제설명.html`, `복습노트/실험10/.pack/**`

**Interfaces:**
- Consumes: Task 1의 v3 파이프라인, Task 2의 v3 저작 지침.
- Produces: `problem_explanation_version = 3`으로 발행된 `복습노트/실험10` (14문항).

- [ ] **Step 1: 실험10 원고 14문항 v3 재저작**
  - 대상 14문항(`q-converter-roles`, `q-summing-amp`, `q-opamp-online`, `q-resistor-network`, `q-counter-7490`, `q-dac-operation`, `q-rf-output`, `q-qp-e10-tf-02`, `q-qp-e10-tf-04`, `q-qp-e10-blank-01..03`, `q-qp-e10-board-01`, `q-qp-e10-short-01`).
  - `q-qp-e10-board-01/explanation/0` 결선 요약표와 완성 그림은 `answer-card`에 직접 배치하고 `table-layout.json` 열 머리글을 유지한다.
  - `docs/learning-pack-source/실험10/build_run.py`의 `problem_explanation_version=3` 갱신.

- [ ] **Step 2: `explain-stage` → Playwright 브라우저 검증 → `검증결과.md`·`explanation_checks` 갱신 → `check` → `publish`**
  - stage 경로: `tmp/v3-stage-e10` (실험10은 기본 문제 패널 활성화, `--problem-panel` 명시 가능).
  - Run: `python3 -m scripts.lab.review_pack check --folder 복습노트/실험10`
  - Expected: `OK (mechanical checks only)` 및 `manifest['problem_explanation_version'] == 3`.

---

### Task 8: [Wave 3] 전체 정합성 검증·회귀 테스트·백업 정리 및 커밋

**Files:**
- Check: `복습노트/실험01` ~ `복습노트/실험10`
- Clean: `복습노트/실험06.backup-*` ~ `복습노트/실험10.backup-*`, `tmp/v3-stage-e06` ~ `tmp/v3-stage-e10`

**Interfaces:**
- Consumes: Wave 1(Tasks 1~2) 및 Wave 2(Tasks 3~7)의 모든 산출물.
- Produces: 전 실험 `check_pack` 통과, 전체 `pytest` 통과, 깨끗한 워킹 트리 및 최종 커밋.

- [ ] **Step 1: 실험01~10 전수 `check_pack` 및 버전·패널·원천 동기화 감사**

Run:
```bash
python3 -c "
import json, pathlib
from scripts.lab.review_pack.checks import check_pack
root = pathlib.Path('.')
for n in range(1, 11):
    folder = root / '복습노트' / f'실험{n:02d}'
    errors = check_pack(folder)
    assert not errors, f'실험{n:02d}: {errors}'
    m = json.loads((folder / '.pack/manifest.json').read_text(encoding='utf-8'))
    expected_v = 2 if n <= 5 else 3
    assert m['problem_explanation_version'] == expected_v, (n, m['problem_explanation_version'])
    if n >= 6:
        assert (folder / '.pack/assets/explanation-panel.js').is_file(), f'실험{n:02d} missing panel js'
        assert (folder / '.pack/assets/explanation-panel.css').is_file(), f'실험{n:02d} missing panel css'
print('ALL 10 PACKS OK (01-05: v2, 06-10: v3)')
"
```
Expected: `ALL 10 PACKS OK (01-05: v2, 06-10: v3)`

- [ ] **Step 2: `table_layout_upgrade --all` 드라이런 비오염 확인**

Run: `python3 -m scripts.lab.review_pack.table_layout_upgrade --all`
Expected: 종료 코드 0 (v3 팩 및 v2 팩 모두 오류 없음)

- [ ] **Step 3: 전체 `review_pack` pytest 실행**

Run: `python3 -m pytest tests/test_review_pack_*.py -v`
Expected: ALL PASS (0 failed)

- [ ] **Step 4: 임시 stage 및 `publish` 백업 폴더 정리 후 `git status` 확인**

```bash
rm -rf tmp/v3-stage-e06 tmp/v3-stage-e07 tmp/v3-stage-e08 tmp/v3-stage-e09 tmp/v3-stage-e10
rm -rf 복습노트/실험06.backup-* 복습노트/실험07.backup-* 복습노트/실험08.backup-* 복습노트/실험09.backup-* 복습노트/실험10.backup-*
git status -s
```
Expected: `복습노트/실험01~05` 변경 없음, 백업·임시 파일 잔존 없음.

- [ ] **Step 5: Wave 2 산출물 최종 커밋**

```bash
git add docs/learning-pack-source/실험06 docs/learning-pack-source/실험07 docs/learning-pack-source/실험08 docs/learning-pack-source/실험09 docs/learning-pack-source/실험10 복습노트/실험06 복습노트/실험07 복습노트/실험08 복습노트/실험09 복습노트/실험10
git commit -m "docs(review-pack): migrate labs 06-10 problem explanations to concise v3"
```
