# 간결한 문제설명과 정답 카드 저작 (v3)

개념을 공부한 학생이 필요한 판단만 빠르게 읽고 정확한 정답까지 확인할 수 있게 '~해요'체로 간결하게 써요. 문제 원문·조건·구할 것·그림은 문제지 payload(문제 패널)에서 바로 보이므로, 해설에서 문제를 다시 풀어쓰지 않아요.

## 1. v3 기본 구조

직계 요소는 `div.layer.formal[data-explanation="solve"]` 1개와 마지막 `div.sum[hidden]` 1개만 둬요. 기존의 7구역(`understand`, `recall`, `start`, `verify`, `pitfall`, `retry`)으로 쪼개지 않고, 필요한 설명을 한 흐름으로 쓴 뒤 마지막에 독립된 `정답` 카드를 둬요.

```html
<div class="layer formal" data-explanation="solve">
<p>첫 문장에서 바로 핵심 판단이나 원리로 들어가요. 답을 가르는 조건(엣지, active-low, 우선순위 등)만 간결하게 짚어요.</p>
<!-- 필요할 때만(disputed/unresolved는 필수) -->
<div class="note-warn"><p>실제로 답이 갈리는 치명적 주의나 답안 충돌 근거만 적어요.</p></div>
<div class="answer-card" data-explanation-answer="true">
<h4>정답</h4>
<p><strong>최종 정답만 정확하게 적어요.</strong></p>
</div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#토픽ID">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">핵심 판단 한 줄이에요.</p><p>정답: 핵심 답 한 줄</p></div>
```

## 2. 간결 해설 원칙

- **바로 핵심으로 들어가요:** 문제 재진술(`understand`), 고정 `recall` 상자, `start` 분리, 형식적인 `retry` 체크리스트는 쓰지 않아요.
- **불필요한 반복을 없애요:** 같은 규칙을 여러 문단으로 늘려 쓰지 않고, 답을 가르는 조건·극성·엣지·초기 상태·비동기 우선순위·검산 포인트를 필요한 문항에만 1~2문장으로 녹여요.
- **소문항이 여러 개면 구분해요:** `(1)`, `(2)` 또는 짧은 `<h4>`·목록으로 각 소문항의 판단을 나누고, 마지막 `answer-card`에서도 소문항 번호에 맞춰 정답을 대응해요.
- **개념 링크:** 개념 설명은 길게 복사하지 말고 필요 시 정답 카드 아래 `<p class="concept-ref"><a href="{{NOTE_HREF}}#토픽ID">관련 개념 보기</a></p>` 1줄로 연결해요.
- **실험설명↔문제설명 정합성:** 실험설명에 정의되지 않은 용어(`setup/hold` 등)를 문제설명에서 단독 전제하지 않아요. 핀 이름(`PR/CLR`↔`SET/RESET`), 물리 원인(오픈 컬렉터 내부 스위치 개방, 풀업 저항 전압 강하 등), 비트 순서 전환(MSB 앞/LSB 앞), 금지 입력 상태(완성 결선도 점퍼의 정상 대기 위치)를 실험설명 본문과 일치시켜요.

## 3. 정답 카드(`div.answer-card`) 배치 규칙

- `div.answer-card[data-explanation-answer="true"]`는 항상 펼친 상태로 둬요(`<details>`·`hidden` 금지).
- **T/F·빈칸·단답·수식·서술형:** 위 본문에서 판단 근거와 식 전개를 간결히 설명하고, 마지막 `answer-card`에는 `<h4>정답</h4>`과 정확한 최종 답만 깔끔하게 적어요(T/F는 `T` 또는 `F` 명시, 빈칸은 번호순 답, 수식은 최종 식).
- **진리표·상태표·브레드보드 결선도 문항:** 완성 진리표·완성 상태표·결선 요약표·완성 브레드보드 그림을 `answer-card` 안에 직접 배치해요. 위 풀이 본문에는 표나 완성 그림을 중복하지 않고, 출력/상태 결정 규칙·경계 행 근거·전원/극성/핀 선택 원칙만 간결하게 적어요.
- `answer-card` 안에 독립 수식(`$$...$$`)이나 `<table>`을 넣으면 렌더러가 `.equation-card`/`.table-card`로 감싸며, v3 스타일이 내부 카드 배경을 `--bg`로 대비시켜 이중 회색 박스 겹침을 막아요.

### 유형별 예시

**T/F·단답형:**
```html
<div class="layer formal" data-explanation="solve">
<p>74HC76의 $\overline{PRE}$와 $\overline{CLR}$은 모두 active-low 비동기 입력이라 클럭 엣지를 기다리지 않고 즉시 $Q$를 결정해요.</p>
<div class="answer-card" data-explanation-answer="true">
<h4>정답</h4>
<p><strong>F</strong> — $\overline{PRE}$, $\overline{CLR}$은 클럭과 무관하게 즉시 동작하는 비동기(active-low) 입력이에요.</p>
</div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#t-74hc76">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">$\overline{PRE}$, $\overline{CLR}$은 클럭 없이 즉시 동작하는 active-low 비동기 입력이에요.</p><p>정답: F</p></div>
```

**진리표·결선도 문항:**
```html
<div class="layer formal" data-explanation="solve">
<p>비동기 입력이 모두 비활성($\overline{PRE}=\overline{CLR}=1$)일 때만 하강 엣지($\downarrow$)에서 $J,K$가 반영돼요. $J=K=0$은 유지, $1,0$은 Set, $0,1$은 Reset, $1,1$은 반전(Toggle)이에요.</p>
<div class="answer-card" data-explanation-answer="true">
<h4>정답</h4>
<div class="table-wrap"><table>...완성 진리표 또는 결선 요약표...</table></div>
<!-- 결선도 문항이면 완성 그림도 여기에 배치 -->
</div>
<p class="concept-ref"><a href="{{NOTE_HREF}}#t-jkff">관련 개념 보기</a></p>
</div>
<div class="sum" hidden><p class="sum-lead">비동기 입력 우선, 정상 동작 시 하강 엣지에서 $J,K$로 $Q$가 결정돼요.</p><p>정답: 완성 진리표 확인</p></div>
```

## 4. 경고·불확실성·요약

- **`disputed`/`unresolved` 문항:** `<div class="note-warn">` 안에 `'답안 충돌'`(`disputed`) 또는 `'정답 미확정'`(`unresolved`) 문구와 출처별 차이·판정 근거를 반드시 남겨요.
- **일반(`verified`) 문항:** 경고 블록은 필수가 아니에요. 실제로 답이 자주 갈리는 치명적 함정이 있을 때만 `.note-warn` 1개를 써요.
- **우측 요약(`div.sum[hidden]`):** `<p class="sum-lead">핵심 판단 한 줄</p>`과 정답 한 줄(총 1~3개 `<p>`)로 간결하게 써요. v2의 `떠올릴 것:` 접두사나 `data-summary="recall"`은 v3에서 요구하지 않아요.

## 5. 그림·수식·표 배치

새 그림은 `problem-explanations/figures/<name>.svg`에 직접 제작해요. `viewBox`/`title`, 최소 18px 라벨과 양쪽 테마 대비를 확인해요. 기존 직접 제작 SVG/PNG 재사용은 가능해요. 발행 그림 경로는 `.pack/problem-explanations/figures/..` 또는 기존 `.pack/figures/..`예요. 표는 `table-wrap` 텍스트 표로 쓰고 해석·주의 문장은 밖에 둬요. 렌더러는 표를 `table-card`로 감싸며 기존 wrap·값·빈칸·병합 셀과 명시적 카드를 보존해요.

독립 식은 설명과 문단을 분리해요. 렌더러가 식만 있는 일반 부울식/LaTeX `<p>`를 `equation-card`로 감싸요. 감지되지 않는 식은 `<div class="equation-card" role="group" aria-label="수식">`로 명시해요. 식 번호·내용은 보존하고 해석·조건·주의는 카드 밖에 써요.

### 문제설명 표 배치

`problem-explanations/table-layout.json`(version=1)에 모든 표를 `<문항ID>/<original|conditions|ask|explanation>/<0부터 순번>` key로 기록해요. 표가 v3 `answer-card` 안으로 옮겨가도 `explanation` 순번과 `expected_headers`(원래 최하위 열 머리글)는 정확히 일치해야 해요. `columns`는 role(`index`/`control`/`input`/`intermediate`/`output`/`description`), kind(`signal`/`bus`/`expression`/`text`/`connector`/`index`), 한국어 group 및 선택적 `min_rem`이에요. `boundaries`는 `left`(0부터 번호)와 `kind`(`major`/`minor`)로 명시해요.

`signal`은 같은 표에서 같은 폭(하한 3rem), `bus`/수식은 줄바꿈 없이, `text`는 가용 폭을 공유해요. 같은 열 구성의 빈 표·완성 표는 같은 `pair`를 지정해 너비를 공유해요. 겹치는 병합 셀·머리글 불일치는 빌드 오류예요. 그룹 머리글은 생성기가 추가하고 MD에는 원래 행만 내보내요.
