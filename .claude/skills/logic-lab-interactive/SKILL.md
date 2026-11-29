---
name: logic-lab-interactive
description: 논리회로실험 복습노트에 오프라인 조작 실습을 추가하거나 갱신할 때 사용한다. 진리표 추적, 파형 그리기, 회로 결선, 경계 입력 비교, 기존 핀 프로브 실습 및 /logic-lab-interactive [실험번호|토픽]에 해당한다.
---

# 논리회로실험 인터랙티브 자료

실험설명의 토픽에서 회로를 열고 학생이 직접 답을 만든다. 반례에서 어느 입력이 어떤 결과를 바꿨는지 확인한다.

## 실험 전체 요청에서 토픽 선정

1. `lessons/NN.json`과 `lessons/NN/*.json`에서 등록 원고를 확인한다. `*.verification.json`은 검증 기록이다. 실험 전체 요청에 등록 원고가 있으면 해당 원고로 진행한다. 사용자가 토픽을 지정하면 그 범위에서 저작하거나 갱신한다.
2. 등록 원고가 없으면 발행 팩의 `.pack/manifest.json`에서 토픽을 읽고 교안·명세·결선도와 대조한다. 학생이 바꿀 입력이나 조작 순서, 예측하고 관찰할 결과, 이를 검증할 근거가 갖춰진 토픽을 고른다.
3. 같은 원리를 시작 조건이나 입력값만 바꿔 비교하면 한 편의 여러 단계로 묶는다. D 추종과 Q 유지는 E의 역할을 비교하는 한 편에 넣을 수 있다.
4. 적합한 후보가 2~4개면 모두 선택한다. 5개 이상이면 교안의 핵심 실험 여부, 조작으로 드러나는 차이, 검증 근거의 구체성 순으로 4개를 고른다. 1개뿐이면 1편을 만들고 그 이유를 알린다. 0개면 조작·관찰·근거 중 부족한 항목을 알린다.
5. 선정한 편수와 토픽, 학생이 할 조작을 짧게 알리고 편마다 원고를 하나씩 작성한다.

## v2 원고와 단계

`lessons/NN/<lesson_id>.json`에 UTF-8로 작성한다. 파일 이름에는 영문 소문자·숫자와 낱말 사이의 하이픈을 쓴다. `schema_version`은 정수 `2`, `experiment`는 팩의 실험 번호다. `title`은 화면 제목, `link_label`은 실험설명에 붙일 링크 이름이다.

- `topic_id`는 기본 토픽이다. 다른 토픽에서도 같은 실습을 열 때는 `extra_topic_ids`에 그 ID들을 한 번씩 적는다.
- `target_problems`의 각 항목에 실습과 연관된 문항 `id`와 짧은 `label`을 적는다. 팩에서 상태가 `included`이고 문제설명 HTML에 실제 앵커가 있는 문항을 고른다.
- `sources`의 각 `path`에는 저장소 상대 경로를, `section`에는 교안 쪽·표 번호나 검산 함수·문항 ID를 쓴다. 활성 극성, 초기값, 유효 엣지와 금지 입력을 이 근거로 먼저 확정한다.
- `steps`의 각 단계에 고유한 `id`, `title`, `template`, `diagram`, `phase1`, `phase2`를 둔다. 회로도에는 논리 블록·포트·신호선과 극성 버블·클록 삼각형을 그린다. DIP 다리 번호나 전원 배선은 생략한다.

**Phase 1 단서 스캔.** 회로의 블록·포트·신호선에 연결된 단서 중 첫 판단에 필요한 1~2개를 `required_cues`에 적는다. 첫 단계의 `prompt`에는 누를 대상과 오른쪽 퀴즈에서 고를 것을 한 문장으로 쓴다. `start_prompt`는 오른쪽에 표시되는 질문이다. `start_options`의 정답은 0부터 세는 `start_answer`로 기록한다.

**Phase 2 작업대와 반례.** 아래 표에서 학생이 제출할 결과에 맞는 템플릿을 고른다. 독립적으로 계산한 기대값을 실행 모델과 대조한다. 오답을 넣고 첫 불일치에서 표시한 입력·출력·신호선이 실제 오류를 설명하는지 확인한다.

중앙의 `prompt`에는 학생이 지금 할 조작을 한 문장으로 쓴다. 초기값, 생략된 엣지, 출력 판정 시점처럼 답을 결정하는 조건은 선택 필드 `detail`에 적으면 오른쪽 설명 패널에 표시된다. 재도전에서 조건이 바뀌면 `phase3_variant.detail`도 함께 바꾼다.

| 학생이 할 일 | 템플릿 | 원고에 넣을 자료 |
| --- | --- | --- |
| 입력을 한 행씩 읽어 상태표 채우기 | `table-trace` | `columns`, `editable_cols`, 입력·기대값을 담은 `rows`, `evaluator`. 엣지 직전 입력은 `prev_inputs`, 시작 상태는 `initial_state`로 명시한다. |
| 사건 시점을 표시하고 출력 파형 그리기 | `wave-draw` | `slots`, 입력열, 출력의 시작 레벨, `expected_markers`, `expected_segments`. 여러 채널이면 `outputs`와 채널별 파형을 적는다. 값이 그대로인 유효 엣지도 근거에 맞게 표시한다. |
| 출발·도착 포트를 골라 결선하기 | `block-patch` | 회로에 실제로 그린 `candidate_ports`, 게이트와 신호를 정의한 `net`, `expected_wires`, 기대 출력과 반례 힌트를 담은 `testbench`. 직전 상태가 다른 경우를 검산한다. |
| 두 회로의 출력이 갈라지는 입력과 원인 찾기 | `twin-diff` | `modelA`와 `modelB`에 같은 입력열을 넣는다. `scenarios`마다 출력열 `expectedA`·`expectedB`와 차이 여부 `differs`를 적고, 세 칸의 `chain_slots`로 원인을 묻는다. |

상태표의 모든 답을 0 또는 1로 입력하는 경우 `allowed_tokens`를 `["0", "1"]`로 지정한다. 공통 템플릿이 행 수와 열 이름에 관계없이 각 편집 칸에 두 버튼을 표시한다. 다른 값을 누르면 그 칸의 답이 바뀌고, 숫자 키로 입력하면 왼쪽에서 오른쪽으로 다음 편집 칸에 이동한다. X·Z·직전 상태처럼 다른 기호도 답으로 쓰는 표는 허용 기호를 숫자판에 함께 표시한다.

**Phase 3 선택형 재도전.** 시작 상태나 입력열을 바꿔 다시 생각할 이유가 있을 때 `phase3_variant`를 붙인다. 새 `prompt`와 달라지는 Phase 2 필드를 적는다. 기본 단계와 재도전 모두 검산한다. 학생은 기본 단계를 푼 뒤 재도전으로 들어간다.

실험06의 실제 원고는 [Enable SR에서 T FF까지 결선하기](lessons/06/latch-to-jk-patch.json), [레벨·엣지·출력 허용 비교](lessons/06/level-edge-diff.json), [74HC76 상태표와 파형](lessons/06/74hc76-trace.json)이다. 마지막 원고의 첫 단계에는 다른 초기값에서 시작하는 8행 재도전이 있다.

## 기존 v1 자료 갱신

`schema_version`을 생략하거나 정수 `1`로 둔 원고는 기존 핀 프로브 화면으로 열린다. 단일 원고 `lessons/NN.json`은 `chip`으로 HTML 이름을, `model_id`로 근거 폴더를 정한다. 이름 있는 v1 원고는 파일의 자료 ID를 두 경로에 사용한다. v2는 이름 있는 원고로 등록한다. 두 버전을 한 실험에 함께 등록할 수 있으며 자료 ID와 출력 파일 이름은 실험 안에서 고유해야 한다.

기존 74HC76·D 래치에는 `pins`, `traces`, `presets`, `tasks`, `truth_table`과 해당 회로의 SVG·전이 모델을 사용한다. 변경 시 예측 가림·공개, 핀별 파형 및 진리표 연동, 자유 조작과 이력, 모바일 패널·노트 복귀를 점검한다. 이전 두 원고는 [v1 회귀 테스트 자료](../../../tests/fixtures/interactive-v1)에서 확인할 수 있다.

## 빌드와 검증 기록

저장소 루트에서 실행한다. `RUN/실험06`은 기존 팩과 겹치지 않는 새 경로다.

```powershell
python -m scripts.lab.interactive 6 --stage RUN/실험06
python -m pytest -q tests/test_interactive_v2_engine.py tests/test_logic_lab_interactive.py
```

1. 교안 표·수식으로 기본 단계와 재도전의 정답을 검산한다. 브라우저 테스트에 필요한 Playwright와 Chromium을 준비하고 생략된 검사가 있는지 확인한다.
2. 스테이지 HTML을 오프라인 `file://`로 연다. 1440×900·375×812 각각에서 밝은·어두운 테마로 단서 선택 → 오답 반례 → 정답 → 선택형 재도전을 실행한다. 키보드와 터치로 끝까지 풀고, 회로 라벨·강조선·파형·단계 전환·44×44px 조작 영역을 확인한다. 작은 화면에서 표와 회로는 해당 영역 안에서 스크롤하고 페이지 본문은 화면 폭에 맞아야 한다. 콘솔 오류와 외부 HTTP 요청을 확인한다.
3. 각 출발 토픽에서 작업대를 연다. 데스크톱에서는 오른쪽 퀴즈에서 바로 답을 고르고 모바일에서는 오른쪽 상단의 ‘퀴즈’ 버튼으로 패널을 연다. 퀴즈를 틀린 뒤 다시 골라 손풀이를 시작하고, 모바일에서는 패널이 닫히면서 손풀이로 포커스가 옮겨지는지 확인한다. 화면 조합별 관찰과 증거 화면을 검수 기록으로 남긴다.
4. `.pack/자료_인터랙티브/<lesson_id>/verification.json`에서 `checks`를 제외한 항목 전체를 원고 옆 `<lesson_id>.verification.json`의 `basis`로 복사한다. 바깥 `checks.logic`, `checks.browser`, `checks.visual`에 각각 실제 검사와 결과를 적고 통과한 항목에는 `status: "pass"`를 넣는다. [74HC76 검증 기록](lessons/06/74hc76-trace.verification.json)에 형식이 있다.
5. 해시는 파일의 원래 바이트로 계산한다. HTML, 원고와 발행용 `lesson.json`, 근거 텍스트의 줄바꿈이 체크아웃마다 같아야 한다. 해당 경로의 `.gitattributes`와 `git ls-files --eol`을 확인하고, UTF-8/LF로 고정할 파일은 **스테이지를 만들기 전에** Git에 저장될 LF 바이트로 준비한다. 원고·렌더링 결과·근거가 바뀌면 새 스테이지에서 해당 검사를 다시 수행한다.

## 로컬 발행과 단독본

```powershell
python -m scripts.lab.interactive 6 --install
python -m scripts.lab.review_pack check --folder 복습노트/실험06
python -m scripts.lab.standalone_note 실험06 --kind all --out RUN/단독본
```

`--install`은 팩 잠금 안에서 등록 원고 전체를 다시 빌드하고 현재 해시와 검증 기록을 대조한다. 발행한 작업대 HTML과 근거 폴더, 토픽별 실험설명 링크를 확인한다. 교체한 옛 자료의 링크와 파일은 제거된다. 인접한 문제설명 HTML·MD, 기출문제·풀이 PDF, 확인문제 HTML은 발행 전후 SHA-256을 대조한다. 단독 실험설명에서는 작업대 링크가 안내 문구로 바뀌고 단독 문제설명의 본문과 앵커가 유지된다.
