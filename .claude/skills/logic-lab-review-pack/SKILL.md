---
name: logic-lab-review-pack
description: 논리회로실험 1~10의 실험 설명, 예습·복습 자료, 기출 풀이, 학습팩을 요청할 때 사용한다. 보고서 작성과 측정 체크리스트는 해당 전용 스킬을 사용한다.
---

# 논리회로실험 학습팩

오래전에 논리회로를 배운 학생이 기초부터 회로를 이해하고 기출을 풀 수 있게 한다.
기존 보고서에 등장하는 용어를 안다고 가정하지 않는다. 완전판 설명+앞부분 요약과 고유 기출 전체가 기본이다.
새 워크북 학습팩은 실험설명·문제설명 HTML, 기출문제·기출풀이 PDF와 MD 네 개를 만든다. 사용자에게 중간 메뉴를 반복해서 묻지 않는다.

REPO는 scripts/lab/config.py가 있는 저장소 루트. SKILL은 이 폴더. RUN은 REPO/tmp/review-pack/<실험NN>-<고유실행ID>.
셸 작업 디렉터리를 REPO로 두고 Python 모듈을 실행한다. 실제 사용 가능한 Python 실행 파일을 확인한다.
명령 예의 RUN/STAGE는 실제 경로로 치환한다. 기존 디렉터리 재사용 없이 새 stage를 쓴다.

## 1. 대상 결정

번호·번호 범위·주차를 해석해 scripts.lab.review_pack.sources.resolve_experiments를 사용한다.
아무 대상이 없거나 '다음 실험'이면 현재 날짜로 다음 실험을 선택한다. 같은 날짜에 둘이면 둘 다 만든다.
빈 목록이면 실험 없는 주차·학기 종료를 안내한다. FPGA는 이번 범위 밖이며 실험11로 바꾸지 않는다.
보고서 폴더가 없어도 진행한다. config.experiment_dir는 선택적 명세·기록의 위치를 찾을 때만 쓴다.

## 2. 자료 확인

### 완료된 문제은행을 저작에 연결

기출 원문 추출은 [문제은행 계약](references/question-bank.md)과
[새 추출 세션 절차](references/question-bank-extraction-session.md)를 따른다.
문제은행 JSON은 manifest.json과 다른 계약이다. 완료된 은행이 있으면 재추출하지 않고 새 RUN으로 가져온다.
실험 번호에 맞는 문제은행/실험NN/question-bank.json이 complete 또는 complete_with_holds인지 먼저 검사한다.

```powershell
python -m scripts.lab.review_pack.question_bank_cli check --root . --bank 문제은행/실험04/question-bank.json
python -m scripts.lab.review_pack import-bank --root . --bank 문제은행/실험04/question-bank.json --run RUN
```

import는 원문 증거·인덱스·모든 문항이 held인 manifest만 만든다. 독립 풀이와 설명은 이어서 저작한다.
RUN/evidence/question-bank.json과 authoring-index의 고정 필드는 수정하지 않는다.
기출·미확인·예상·부분 판독·후보 답안 연결을 유지하고, 예상문제 선별 이유는 index와 manifest에 남긴다.
은행이 없으면 아래 원자료 탐색 절차를 사용한다. 초안 은행(draft)을 완료 은행으로 가장하지 않는다.
문제은행 추출 요청에서는 여기의 학습팩 build/publish 절을 실행하지 않는다.
기존 임시 분석을 검증된 문제은행으로 사용하지 않는다.

[sources.md](references/sources.md)를 읽고 자료를 목록화한다.

```powershell
python -m scripts.lab.review_pack sources --root . --experiment 4
```

현재 교안 우선, 과거 판본은 명확히 표시. STT는 선택적이다.
회로·부울식·표·엣지를 PDF 이미지로 읽고 원문 페이지를 기록한다.
원문 자료, 보고서, 측정 기록, 결선도, 과거 프리뷰는 수정하지 않는다.
교안이 없으면 일반 이론임을 표시하고 실제 실험 부품·조건을 지어내지 않는다.

## 3. 문항 감사와 저작

[format.md](references/format.md), [authoring.md](references/authoring.md)를 읽는다.
RUN/manifest.json에 자료·판본·토픽·문항·출처·답안 상태를 기록한다.
자료 탐색 결과를 전부 사용했다고 주장하지 말고 실제로 참조한 자료만 최종 manifest에 남긴다.
은행에서 가져온 sources와 문항·모든 원문 위치는 유지한다. 위 규칙은 추가로 탐색한 자료의 선택에 적용한다.
기출·미확인·예상·새 연습을 구분한다. 원본_docx 포함 전체 후보를 감사하고 중복·보류의 이유를 남긴다.
문항을 재정렬해도 ID를 유지한다. 예상문제는 기출의 개념 공백만 보충한다.
새 팩 생성·전체 갱신에서는 기출 선별 뒤 [퀴즈 유형 연습](references/quiz-practice.md)을 읽고 실험당 자체 출제 10문항(T/F 4·빈칸 3·작도 1·짧은 서술형 2)을 추가한다. 기출이 같은 개념을 다뤄도 유형 연습은 작성한다. manifest.quiz_practice_version=1을 지정하고 기존 기출 뒤에 둔다. 기존 팩의 부분 수정·rerender·PDF 내보내기·목차/문제설명만 갱신에는 새 문항이나 정책을 주입하지 않는다.
수입 문항의 bank_question_id/id/kind/sources는 고정이며 새 practice 문항은 별도 ID로 만든다.
부분 판독 문항은 원래 은행에서 확인을 해결한 뒤 새 import를 한다. 문제의 조건을 추측해 채우지 않는다.
원문 자산의 present/unknown 답 노출 상태를 안전으로 바꾸거나 정답을 지워 원문 증거라고 표시하지 않는다.
문제용은 role=problem/answer_exposure=none 자산만 사용한다. 답 노출 증거는 details.original/solution에 둔다.

RUN/sections/<id>.html, RUN/workbook/<id>.json, RUN/figures/를 작성한다. 실험설명에 표가 있으면 RUN/sections/table-layout.json에 모든 표의 열 배치(key `<토픽ID>/<순번>`, [형식](references/format.md))를 함께 쓴다. 발행한 팩은 이 파일이 있어야 `table_layout_upgrade --all`이 통과한다. 문제설명 원고는 [전용 스킬](../logic-lab-problem-explain/SKILL.md)을 읽고 같은 실행에서 RUN/problem-explanations/<id>.html에 저작한다. 새 manifest.problem_explanation_version=3과 별도 explanation_checks를 지정한다. 전용 스킬의 전체팩 진입 지침을 따라 대상·출처·문항 선택은 이 흐름을 유지한다. 새 문제지·해설지는 manifest.review_presentation_version=2로 지정하고 [문제지·해설지 계약](references/workbook.md)을 따른다. 기존 표시 버전 없는 팩은 RUN/problems/<id>.html을 쓰는 legacy 형식으로 계속 읽을 수 있다.
새 실험설명에는 manifest.note_presentation_version=2, note_summary_version=2, note_reading_version=1을 지정한다. 본문·요약·힌트·그림 설명을 생명과학 정리노트처럼 짧고 다정한 ‘~해요’체로 쓴다. 정의·성립 조건·인과는 줄이지 않는다.
개념 토픽은 결론부터 쓴다: 결론(또는 결론을 묻는 질문) 소제목 → 굵은 핵심 문장(p.gist) → 필요한 용어·신호 → 식과 ‘왜 이 값인가요’ 열이 있는 추적표(비교 행은 tr[data-row=compare], 피할 행은 avoid). 「한눈에 보기」 규칙표·절차형 소제목·군말 문장·본문 출처 표식은 쓰지 않는다. 기준은 authoring.md의 ‘개념 토픽 안의 순서’와 ‘추론 연속성 4대 규칙’ 절이고, 순방향 참조 금지·표/수식 앞 4대 전제·본문↔요약↔그림 3자 정합성을 지킨다(`note_reading.py`가 요약 전용 신호·키워드·오버바 누락까지 함께 검사한다). 결론-먼저 순서는 새 팩과 전체 갱신에만 적용하고 기존 팩의 부분 수정에는 소급하지 않지만, 추론 연속성 규칙은 수정한 토픽에도 적용한다.
첫 토픽은 `t-start`, 제목은 ‘왜 이 회로를 쓰는지 먼저 알아봐요’로 둔다. 해결할 문제 → 회로가 필요한 이유 → 작은 입력·출력 예 → 이번 실험과 연결 순서로 약 2~4개 짧은 문단을 쓴다. 기존 수행 범위·주의 사항은 이어서 보존한다. 정의나 ‘시험에 나와요’만으로 동기를 대신하지 않는다. 상황 예시는 ‘이해를 위한 예시’, 교안 밖 설명은 ‘보충’으로 표시하고 실제 실험 조건과 구분한다. 자세한 기준은 authoring.md를 따른다.
실험설명 HTML에는 출처와 ‘이 개념으로 풀 문제’를 넣지 않는다. 출처는 topics[].sources, 연결 문제는 included 문항의 topics에서 MD에 자동으로 붙인다. 추가 판본·재제작 근거는 topics[].md_notes에 Markdown으로 기록한다.
실험설명의 모든 설명 그림은 원문을 읽어 직접 SVG로 다시 제작하고 진리표는 텍스트 표로 쓴다. 회로와 배선 블록도는 [회로도 작도](references/authoring.md#회로도-작도)의 기호·노드·첨자·테마 기준을 적용한다. 원문·문제은행 증거와 기출풀이 원본 이미지는 보존한다.
설명은 완성 예제→일부 단계 연습→기출 풀이로 이어진다. legacy 문제에는 필요한 개념으로 돌아가는 링크를 넣는다. 워크북 v2의 문제 본문·힌트에는 링크를 넣지 않고 문제설명 문서에서 개념을 풀어 설명한다.
실험설명은 생명과학 note-template.html에서 가져온 논회실 로컬 템플릿을 사용한다. upstream 원본은 보존하고 논회실의 탐색 개선은 로컬 템플릿·생성기·검사기에 함께 반영한다. 문제지·해설지는 전자회로2 workbook/templates의 problem.html·answer.html 스냅샷(해시 고정)을 쓰고, 생성 시 workbook_render의 LOCAL_PATCHES와 TEMPLATE_PATCHES(문제지의 work-table을 중앙 풀이 칸으로 이동)를 덧씌운다. quiz_practice_version=1인 payload에만 quiz_practice_patches를 추가해 빈 보드를 중앙에 배치하고 해설에서 빈 보드를 숨긴다. 워크북 템플릿 디자인을 재작성하지 않는다. 기출의 회로·블록도는 문제용과 풀이용을 구분하여 별도 SVG와 300dpi PNG로 직접 재작성하고, 원문 증거는 evidence/에 보존한다.

**탐색 계약.** 실험설명과 legacy 기출풀이의 왼쪽 패널에는 현재 문서 목차만 둔다. `자료 이동` 제목·문서 링크·pack-nav·구분선을 추가하지 않는다. 패널의 `목차` 제목 바로 아래에 토픽/문항 목록만 둔다. `실험 이해` 등 섹션 링크를 목차에 넣지 않는다. `이 페이지 목차` 소제목, 읽은 토픽/푼 문제 합계와 진행 막대를 표시하지 않는다. `<nav class="toc" aria-label="이 페이지 목차">` 안에 `<ol class="toc-list">`와 토픽/문항 hash 링크를 정적으로 생성한다. 들여쓰기는 0이며 JS는 기존 링크를 화면·읽음 체크와 연결한다. JS 비활성에서도 전체 토픽 링크를 제공한다. 문서 링크를 TOC에 혼합하거나 모든 링크를 section으로 해석하지 않는다. 잘못된 hash 인코딩은 예외를 처리한다. 개별 토픽/문항의 읽음·풂 체크는 유지하되 진행 합계는 표시하지 않는다. 현재 토픽의 기존 `aria-current="true"`와 읽음/풂 저장 키·IDs를 유지한다. 모바일에서는 목차 선택 후 drawer를 닫는다. 별도 A4 워크북은 이 패널 계약의 대상이 아니다.
우측 요약은 div.sum(외울 규칙·이유·헷갈리지 마요 세 칸), 도움말은 details.hint/solution을 사용한다. 실험01~06의 요약 정본은 `.pack/sections/note-summaries.json`이고, 발행본 요약은 `python -m scripts.lab.review_pack.summary_upgrade`로 고친다. 자세한 마크업은 authoring.md.

## 4. 조립과 MD 생성

```powershell
python -m scripts.lab.review_pack build --root . --run RUN --stage STAGE
python -m scripts.lab.review_pack check --folder STAGE
```

build는 새 워크북의 실험설명·문제설명 HTML과 기출문제·기출풀이 PDF를 stage 루트에 만든다. 네 MD와 워크북 원고 `workbook-problems.json`·`workbook-answers.json`, 출처와_문항목록.md·검증결과.md·manifest.json·figures/·assets/는 `.pack/`에 둔다. 인쇄용 워크북 HTML은 임시 작업 폴더에서 렌더링하고 PDF 검사 후 정리한다.
은행 수입 팩에는 원문과_저작안내.md와 evidence/·authoring-index.json도 `.pack/`에 복사한다.
RUN(저작 작업 폴더)은 이 규칙의 대상이 아니다. RUN 안에서는 manifest.json·figures/·evidence/·검증결과.md를 예전처럼 RUN 루트에 둔다. build가 `.pack/` 로 옮긴다.
build/publish는 원래 은행·원문·자산 해시를 대조한다. 변경 시 새 import 후 관련 내용을 재검토한다.
생명과학 저장소의 원본 템플릿은 그대로 보존하고, 논회실 로컬 템플릿으로 생성한 결과에서 CDN URL을 번들된 로컬 자원으로 바꾼다.
MD에는 힌트·풀이·정적 위젯 설명을 모두 남긴다. 오류가 나면 fragment를 수정하고 새 stage로 다시 build한다.

## 5. 검증

[verification.md](references/verification.md)를 따른다.
원문 대조·독립 계산·노트의 풀이 충분성을 확인한다. 수정·신규 토픽은 모든 표·수식·그림·`div.sum`·연결 문항을 위에서 아래로 읽는 **토픽 전체 블라인드 통독 감사**를 수행해 순방향 참조·전제 누락·그림/요약 불일치 0건을 확인하고 `검증결과.md`에 남긴다. 정답지와 충돌하면 양쪽을 재검토하고 미확정이면 그대로 표시한다.
독립 리뷰어가 실제로 검토하지 않았으면 independent=pass를 쓰지 않는다.
실험설명은 브라우저에서 375px/1280px, 다크모드, 이전/다음, 목차, 우측 요약과 위젯을 확인한다. 새 문제지·해설지는 전자회로2의 A4 가로 페이지·화면 축소·Hint 링크·인쇄 동작을 검증한다. data-ready=true, data-overflow 빈 문자열, 깨진 그림·수식 오류 0, 표와 마지막 답의 잘림 없음을 확인한다. raw HTML에 문항 article가 없는 것은 JS 템플릿의 정상 동작이며 payload와 실제 DOM을 모두 확인한다.
RUN/검증결과.md에 확인한 대상·결과·미해결을 남기고 manifest.checks를 실제 결과로 갱신한다.
업데이트 후 새 stage로 build한다. 최종 stage와 검사 대상이 같아야 한다. 검토 후 내용 변경은 관련 검토를 다시 수행한다.
수정은 최대 2회. 이후 남은 결함은 정직하게 보고하고 검증되지 않은 초안으로 기존 팩을 교체하지 않는다.

## 6. 저장과 보고

```powershell
python -m scripts.lab.review_pack publish --root . --stage STAGE --experiment 4
```

**저장 규칙.** `복습노트/실험NN/` 루트에는 학생이 여는 `.html`·`.pdf` 와 숨김 폴더 `.pack/` 만 둔다.
나머지는 모두 `.pack/` 안에 둔다: MD 문서(실험설명·기출문제·기출풀이·문제설명·출처와_문항목록·원문과_저작안내·검증결과), 워크북 원고 JSON 두 개, manifest.json, authoring-index.json, assets/, evidence/, figures/, problem-explanations/.
HTML이 이 파일을 부를 때는 루트 기준 상대경로 `.pack/figures/..`, 공유 벤더는 `../.vendor/..` (`복습노트/.vendor/`) 로 쓴다. MD는 `.pack/` 안에 있으므로 `figures/..`, 형제 MD는 이름 그대로, 저장소 원문은 `../../../강의노트/..` 로 부른다.
MD 작성기는 루트 기준으로 본문을 만들고 `scripts/lab/review_pack/pack_md.py` 의 `write_pack_md` 로 쓴다(쓰는 순간 `.pack/` 기준으로 바뀐다). 새 MD도 이 함수로 쓴다. 폴더 이름은 `scripts/lab/config.py` 의 `PACK_DATA_DIR` 한 곳에서 정한다.
manifest 안의 경로(figure_manifest, snapshot_path, workbook_fragment)는 `.pack/` 기준 상대경로 그대로 둔다(`figures/redraw-manifest.json`). generated_files 만 실험 폴더 루트 기준이라 `.pack/figures/..`, `.pack/실험NN_실험설명.md` 로 적힌다.
RUN 의 저작 조각(sections·workbook JSON)은 `figures/..` 라고 쓰면 build 가 `.pack/figures/..` 로 바꾼다. 문제설명 조각(problem-explanations/*.html)은 루트 기준 `.pack/figures/..` 로 직접 쓴다.
`check` 는 루트에 `.html`·`.pdf`·`.pack/` 밖의 항목(MD·JSON·사용자 메모·옛 `자료/`)이 있으면 오류로 본다. 점으로 시작하는 다른 항목(.DS_Store)만 무시한다. 사용자 메모도 `.pack/` 에 둔다.
옛 구조(`자료/` 와 루트 MD 를 쓰던 팩, 2026-10-13 이전)는 읽지 않는다. 옮기는 1회성 도구 `migrate_pack_layout` 는 적용을 마치고 지웠다(필요하면 git `8553b66` 에서 꺼낸다).

저장은 복습노트/실험NN. 교체 전 원문 해시·검증 상태를 확인하고 기존 팩을 백업한다.
사용자 추가 파일이 생성 파일과 충돌하면 덮어쓰지 않는다. 백업은 삭제하지 않는다.
최종 경로에서 문항 링크·원문 PDF 링크를 다시 확인한다.
build가 생성한 A4 가로 기출문제·기출풀이 PDF를 publish 전에 전 페이지 눈으로 검수한다. 쪽 수·크기·넘침 검사와 인쇄 결과의 원문 LaTeX 및 답 상자 밑 그림은 자동으로도 검사한다. 기존 두 PDF를 다시 만들 때는 `python -m scripts.lab.workbook_pdf 실험NN`을 실행한다. 검토용 별도 출력은 `--out DIR`를 붙이고 stage가 입력이면 `--folder STAGE`로 지정한다.
**신규 학습팩 확인문제.** 새 학습팩의 publish와 기출 PDF까지 통과했으면 [logic-lab-concept-check](../logic-lab-concept-check/SKILL.md)의 준비·저작·블라인드 풀이·브라우저 검사·발행 절차를 이 실험 번호로 이어서 실행한다. 여러 신규 팩이면 각 팩마다 실행한다. 확인문제의 RUN은 학습팩의 RUN과 따로 두고, 이미 발행된 실험설명과 manifest를 근거로 쓴다. 기존 팩의 부분·전체 갱신, rerender, PDF 재생성 또는 문제은행 실행에서는 이 단계를 호출하지 않는다.

확인문제를 발행했으면 HTML·문항 수·검사 결과를 함께 보고한다. 근거 누락이나 최종 검사 미통과면 “학습팩 생성됨 / 확인문제 보류”와 이유를 보고한다. 이미 발행된 학습팩·기출 PDF와 이전 확인문제는 계속 이용할 수 있다.

보고: 문제설명 포함 여덟 학습 파일 링크(기존 워크북은 여섯 개, legacy는 네 개), 판본, 포함·중복·보류 수, 답안 충돌, 검토 종류, 미해결, 백업 경로.
파일 생성 완료를 학생의 이해 완료라고 표현하지 않는다.

## 요약과 패널 계약

요약은 본문의 핵심 개념·작동 원리·성립 조건·혼동 구분을 항목 수 상한 없이 압축하되, 한 문단으로 잇지 않고 외울 규칙 목록·이유·헷갈리지 마요 목록으로 나눈다. 본문에 없는 사실을 요약에만 추가하지 않고 보충의 범위·출처·불확실성을 보존한다. 중앙 제목과 고정 패널 제목을 유지하며 우측 중복 토픽·문항 제목은 만들지 않는다. sum-for는 .sums 컨테이너의 유일한 ID로 보존한다. 기존 동반 MD와 실제 생성 원고를 동기화하고 [본문–요약 감사와 패널 검증](references/verification.md#본문요약-감사와-패널-검증)을 수행한다.

## 후속 요청과 경계

특정 부분에 대한 질문은 기존 팩을 읽고 설명한다. 질문만으로 파일을 수정하지 않는다.
'고쳐줘/보충해줘'는 같은 팩을 갱신한다. PDF 요청은 위 workbook_pdf 스크립트로 만든다. **워크북** 템플릿 패치나 해설 단계를 바꾼 뒤 이미 저장된 팩에 반영할 때는 `python -m scripts.lab.review_pack rerender --folder 복습노트/실험NN`(워크북 원고·MD·PDF 쌍 검증 후 교체)을 쓴다. 이 명령은 실험설명을 재생성하지 않는다. 카드 서식(표·수식) 도입 전에 발행한 실험설명은 `python -m scripts.lab.review_pack.card_upgrade --all`로 점검하고 `--apply --backup-dir <팩 밖 새 폴더>`로 제자리 업그레이드한다. 다시 실행하면 변경이 0건이어야 한다. 실험설명 표 열 배치는 `.pack/sections/table-layout.json`을 쓴 뒤 `python -m scripts.lab.review_pack.table_layout_upgrade --all`로 점검하고 `--apply --backup-dir <팩 밖 새 폴더>`로 적용한다. 이 명령은 동봉 note 템플릿을 스킬과 맞추고, 그 템플릿으로 문제설명도 다시 그린다.

**기존 목차 일괄 갱신.** `python -m scripts.lab.review_pack.navigation_upgrade --all`로 dry-run 목록을 확인하고 `python -m scripts.lab.review_pack.navigation_upgrade --all --apply --backup-dir <새 백업 폴더>`로 적용한다. 한 팩은 `--all` 대신 `--folder 복습노트/실험NN`을 쓴다. 명령은 모든 대상의 구조를 사전 검사하고 전체 팩을 백업한 뒤 탐색 부분과 동봉 note/review 템플릿만 바꾼다. 알 수 없는 HTML은 쓰기 전에 실패하며 본문·IDs·워크북 payload는 보존한다. 재실행의 변경 목록은 0이어야 한다. 적용 후 각 팩의 check와 브라우저 검증을 수행한다. 이미 내보낸 standalone HTML이 있으면 갱신한 원본으로 다시 내보낸다.
보고서·체크리스트·노션 업로드·FPGA 프로젝트를 자동으로 시작하지 않는다.

## 문제풀이 입문 설명 연결

문제설명만·핵심 개념 보충 요청은 [logic-lab-problem-explain](../logic-lab-problem-explain/SKILL.md)으로 진행한다. 전체 학습팩도 같은 실행에서 이 스킬로 모든 included explanations를 저작한 뒤 위 build/check/publish로 돌아온다. 새 manifest는 v3이며 기존 v1·v2 읽기와 저장·검토 계약은 [전용 형식](../logic-lab-problem-explain/references/format.md)을 따른다. 기존 팩의 설명만 갱신할 때는 전용 스킬의 보존 stage 절차를 사용하고 워크북 원고·MD·PDF를 재생성하지 않는다. 전체팩의 두 HTML·두 PDF·네 MD 및 여덟 링크 보고 규칙을 유지한다.
