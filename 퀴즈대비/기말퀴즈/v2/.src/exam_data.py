"""Single source of truth for 기말퀴즈 예상문제 v2 (12 problems, 100 points, Labs 6-10)."""
from __future__ import annotations

EXAM_META = {
    "title": "기말퀴즈 예상문제 v2 (실험 6~10)",
    "subtitle": "2026-2 논리회로실험(ECE253) · 총 12문항 · 100점 · 브레드보드 제외 · 동형 2회차",
    "range_key": "final-quiz-v2-explain",
    "total_points": 100,
}

PROBLEMS: list[dict] = [
    # =========================================================================
    # Part I. O / X 판별 (3문항 × 4점 = 12점)
    # =========================================================================
    {
        "id": "q01",
        "number": "1",
        "part": "Part I · O / X 판별",
        "lab": 6,
        "points": 4,
        "kind": "O/X",
        "difficulty": 1,
        "section": "Part I · 실험 6 (4점)",
        "title": "D 래치의 금지 상태 제거와 JK F/F의 (1,1) 동작",
        "note_link": ("../파이널정리노트/실험06_파이널정리노트.html#t-d", "실험 6 파이널정리노트 · 2. D 래치 & 4. JK F/F"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> Enable SR 래치의 $S$ 입력과 $R$ 입력 사이에 인버터를 연결해 $R=\\overline{S}$로 만든 D 래치는 $(S, R)=(1, 1)$ 입력이 원천적으로 들어올 수 없어 부정(Invalid) 상태가 제거된다.</p>"
                "<p><b>(b)</b> 74HC76 JK Flip-Flop에서 클록 하강 엣지 순간에 $J=1$, $K=1$을 인가하면 출력 $Q$는 이전 상태와 무관하게 항상 $1$로 Set된다.</p>"
            ),
            "conditions": (
                "<p>74HC76의 비동기 핀 $\\overline{PR}, \\overline{CLR}$은 모두 HIGH(1)로 비활성 상태이다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> D 래치는 인버터 하나로 $S, R$을 항상 반대로 묶어 <b>금지 상태 $(1,1)$을 원천 차단</b>한 저장 전용 소자이며, JK F/F의 $(J, K)=(1, 1)$은 Set이 아니라 <b>반전(Toggle)</b>입니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> $S=D$, $R=\\overline{D}$로 묶으면 $D=1$일 때 $(S,R)=(1,0)$ Set, $D=0$일 때 $(S,R)=(0,1)$ Reset만 입력됩니다. 따라서 Enable SR 래치의 금지 입력인 $(S,R)=(1,1)$이 구조적으로 발생할 수 없습니다.</li>
    <li><b>(b) 판정 — X (거짓):</b> JK F/F에서 $(J,K)=(1,1)$은 출력 $Q$를 이전 값의 보수로 뒤집는 <b>Toggle($Q(t)=\\overline{Q(t-1)}$)</b> 동작입니다. 이전 상태와 무관하게 항상 $Q=1$로 Set되는 입력은 $(J,K)=(1,0)$입니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) O 2점, (b) X 1점 + “$(1,1)$은 이전 상태를 반전(Toggle)한다” 수정 1점. JK 진리표 4행(<code>00</code> 유지, <code>01</code> Reset, <code>10</code> Set, <code>11</code> Toggle)을 정확히 구분하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — $J=1, K=1$이면 출력 $Q$는 이전 상태의 보수로 <b>반전(Toggle, $Q(t)=\\overline{Q(t-1)}$)</b>된다. (항상 $1$로 Set되는 조건은 $J=1, K=0$이다.)</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험06_파이널정리노트.html#t-d">실험 6 파이널정리노트 · 2. D 래치 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (JK=1,1은 Set이 아니라 Toggle 반전)</p>
  <p>D 래치는 R=S′로 묶어 (1,1) 금지 상태를 없앴습니다. JK F/F는 (1,0)이 Set이고 (1,1)은 이전 출력 반전입니다.</p>
</div>
""",
    },
    {
        "id": "q02",
        "number": "2",
        "part": "Part I · O / X 판별",
        "lab": 7,
        "points": 4,
        "kind": "O/X",
        "difficulty": 1,
        "section": "Part I · 실험 7 (4점)",
        "title": "레지스터와 시프트 레지스터 구분 및 홀수 비트 칩 수",
        "note_link": ("../파이널정리노트/실험07_파이널정리노트.html#t-register", "실험 7 파이널정리노트 · 1. 레지스터와 칩 수"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> 일반 병렬 레지스터(Register)는 여러 비트의 데이터를 저장·유지하는 데 주로 쓰이며, 시프트 레지스터(Shift Register)는 클록 펄스마다 저장된 비트를 인접한 플립플롭 단으로 한 칸씩 이동시킨다.</p>"
                "<p><b>(b)</b> 74HC76 IC(1칩당 JK F/F 2개 내장)로 <b>5비트</b> Shift Register를 구성할 때 필요한 74HC76 칩의 최소 개수는 2개이다.</p>"
            ),
            "conditions": (
                "<p>플립플롭 1개는 1비트 정보를 저장하며, 74HC76은 1개 패키지에 독립된 JK F/F 2개가 들어 있다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> $N$비트 레지스터에는 플립플롭 $N$개가 필요하고, 74HC76은 2개 묶음이므로 <b>홀수 비트일 때는 반드시 올림($\\lceil N/2 \\rceil$)</b>해야 합니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> 레지스터는 다수 비트를 저장하는 플립플롭 집합이며, 시프트 레지스터는 각 단의 출력이 다음 단 입력으로 연결되어 클록마다 1비트씩 이동(Shift)하는 구조입니다.</li>
    <li><b>(b) 판정 — X (거짓):</b> 5비트 정보를 저장·이동하려면 플립플롭이 최소 5개 필요합니다. 74HC76 칩 2개에는 F/F가 $2 \\times 2 = 4$개뿐이라 1비트가 모자라므로, 최소 $\\lceil 5/2 \\rceil = \\mathbf{3\\text{개}}$의 칩이 필요합니다(여분 F/F 1개 발생).</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> $5 / 2 = 2.5$를 버림해 2개로 적는 실수가 대표적인 홀수 비트 함정입니다. 칩 개수는 항상 $\\lceil N/2 \\rceil$로 올림 검산하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — 5비트는 플립플롭 5개가 필요하므로 74HC76 칩은 최소 <b>3개</b>($\\lceil 5/2 \\rceil = 3$)가 필요하다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험07_파이널정리노트.html#t-register">실험 7 파이널정리노트 · 1. 레지스터와 칩 수 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (5비트 = FF 5개 → 74HC76 최소 3칩)</p>
  <p>홀수 비트는 2로 나눈 뒤 반드시 올림(⌈N/2⌉)해야 합니다. 2칩(4 FF)으로는 5비트를 담을 수 없습니다.</p>
</div>
""",
    },
    {
        "id": "q03",
        "number": "3",
        "part": "Part I · O / X 판별",
        "lab": 9,
        "points": 4,
        "kind": "O/X",
        "difficulty": 1,
        "section": "Part I · 실험 9 (4점)",
        "title": "RAM의 휘발성과 1bit RAM Selection=0 차단",
        "note_link": ("../파이널정리노트/실험09_파이널정리노트.html#t-ram-1bit", "실험 9 파이널정리노트 · 1. RAM 본질 & 1bit RAM"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> RAM(Random Access Memory)은 전원이 공급되는 동안만 저장된 데이터를 유지하며, 전원이 차단되면 내용이 사라지는 휘발성(Volatile) 메모리이다.</p>"
                "<p><b>(b)</b> 실험 9의 1bit RAM 셀에서 <code>Selection input = 0</code>, <code>Read/Write = 0</code>(Write), <code>Input = 1</code>을 인가하면 셀 내부에 즉시 <code>1</code>이 새로 저장된다.</p>"
            ),
            "conditions": (
                "<p>1bit RAM의 제어 기준은 <code>Read = 1</code>, <code>Write = 0</code>이며, <code>Selection input = 1</code>일 때 셀이 선택된다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> RAM은 전원이 꺼지면 지워지는 <b>휘발성 메모리</b>이고, 1bit RAM에서 <b><code>Selection = 0</code>은 “이 셀을 선택하지 않음(문 잠금)”</b>이므로 쓰기와 읽기가 모두 차단됩니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> 래치/플립플롭(SRAM)이나 커패시터(DRAM) 기반의 RAM은 전원이 유지되는 동안만 데이터를 보관하는 휘발성 메모리입니다. (전원이 꺼져도 유지되는 것은 ROM·Flash 등 비휘발성 메모리)</li>
    <li><b>(b) 판정 — X (거짓):</b> <code>Selection input = 0</code>이면 내부 입력 게이트와 출력 게이트가 모두 비활성화되어 <code>Read/Write</code>나 <code>Input</code> 값과 무관하게 <b>기존 저장값이 그대로 유지</b>됩니다. <code>1</code>을 새로 쓰려면 <code>Selection input = 1</code>이어야 합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> <code>Read/Write = 0</code>만 보고 쓰기가 된다고 착각하기 쉽지만, <code>Selection input = 1</code>이 최우선 전제 조건입니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — <code>Selection input = 0</code>이면 셀이 비선택 상태이므로 쓰기가 차단되어 <b>기존 저장값이 유지</b>된다. (새로 쓰려면 <code>Selection input = 1</code>이어야 한다.)</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험09_파이널정리노트.html#t-ram-1bit">실험 9 파이널정리노트 · 1. RAM 본질 &amp; 1bit RAM 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (Selection=0이면 쓰기 차단·기존 값 유지)</p>
  <p>RAM은 휘발성 메모리입니다. 1bit RAM은 Selection=1로 선택되어야만 쓰기·읽기가 동작합니다.</p>
</div>
""",
    },

    # =========================================================================
    # Part II. 빈칸 채우기 · 단답형 (4문항 × 5점 = 20점)
    # =========================================================================
    {
        "id": "q04",
        "number": "4",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 8,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 8 (5점)",
        "title": "7490 강제 9 세팅(R9), Bi-quinary 모드 및 비표준 전원핀",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-7490", "실험 8 파이널정리노트 · 3. 7490 BCD 카운터"),
        "html": {
            "original": (
                "<p><b>7490(74HC90)</b> 10진 카운터 IC의 특수 기능과 핀 배치에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> $R_{0(1)}, R_{0(2)}$가 모두 0일 때 $R_{9(1)}, R_{9(2)}$ 두 핀에 모두 [ ① ]을 인가하면, 클록과 무관하게 출력 $Q_D Q_C Q_B Q_A$가 즉시 4비트 2진수 [ ② ](10진수 9)로 고정된다. (2점)</p>"
                "<p><b>(2)</b> 외부 클록을 <code>CKB</code>(1번 핀)에 인가하고 출력 $Q_D$(11번 핀)를 <code>CKA</code>(14번 핀)에 연결해 대칭 분주(5×2)로 동작시키는 모드를 [ ③ ](Bi-quinary / BCD 중 택 1) 모드라 한다. (1점)</p>"
                "<p><b>(3)</b> 7490은 일반 14핀 로직 IC(14번 VCC, 7번 GND)와 전원 핀 위치가 다르다. 7490의 <b>VCC 핀 번호</b>와 <b>GND 핀 번호</b>를 각각 쓰시오. (2점)</p>"
            ),
            "conditions": (
                "<p>7490의 $R_0$ 쌍(2·3번)과 $R_9$ 쌍(6·7번)은 모두 Active-High 비동기 입력이다.</p>"
            ),
            "ask": (
                "<p>①, ②, ③의 값과 (3) 7490의 VCC·GND 핀 번호</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 7490은 <b>Active-High 리셋($R_0\\to 0000, R_9\\to 1001$)</b>, <b>연결 순서에 따른 BCD(2×5) vs Bi-quinary(5×2)</b>, 그리고 <b>비표준 전원핀(5=VCC, 10=GND)</b>이 실전 최다 출제 포인트입니다.</p>
  <ol class="steps">
    <li><b>$R_9$ 강제 세팅:</b> $R_{9(1)}=R_{9(2)}=\\mathbf{1}$(HIGH)을 넣으면 비동기 Set-to-9가 작동해 출력 $Q_D Q_C Q_B Q_A$가 즉시 <b><code>1001</code></b>(10진수 9)로 고정됩니다.</li>
    <li><b>Bi-quinary(5×2) 모드:</b> 외부 클록을 CKA(14)에 넣고 $Q_A\\to CKB$(12→1)로 이으면 <code>0~9</code> BCD(2×5) 모드이고, 반대로 외부 클록을 CKB(1)에 넣고 $Q_D\\to CKA$(11→14)로 이으면 출력 $Q_A$가 50% 듀티비 대칭 파형이 되는 <b>Bi-quinary(5×2)</b> 모드입니다.</li>
    <li><b>비표준 전원핀:</b> 7490은 일반 14핀 IC와 달리 <b>5번 핀이 VCC(+5V)</b>, <b>10번 핀이 GND</b>입니다. (14번이 CKA, 7번이 $R_{9(2)}$이므로 습관적으로 14/7번에 전원을 꽂으면 칩이 손상됨)</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> 7490의 VCC=5, GND=10을 일반 14핀 규칙(14, 7)과 혼동하지 않도록 반드시 암기하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>1</code> (HIGH), <b>②</b> <code>1001</code>, <b>③</b> <code>Bi-quinary</code><br>
    <b>(3)</b> <code>VCC = 5번 핀</code>, <code>GND = 10번 핀</code></p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-7490">실험 8 파이널정리노트 · 3. 7490 BCD 카운터 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">① 1 · ② 1001 · ③ Bi-quinary · 7490 전원 = 5번 VCC / 10번 GND</p>
  <p>R9 쌍이 모두 1이면 1001(9)로 고정됩니다. 7490은 14/7번이 아니라 5번 VCC, 10번 GND입니다.</p>
</div>
""",
    },
    {
        "id": "q05",
        "number": "5",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 8,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 8 (5점)",
        "title": "3비트 카운터 AND 디코더 논리식과 9진 카운터 최소 핀 수",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-decode", "실험 8 파이널정리노트 · 2. AND 디코더 & 출력핀 수"),
        "html": {
            "original": (
                "<p>이진 카운터의 상태 디코딩과 최소 출력 핀 수에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> 3비트 이진 카운터의 출력 $Q_C Q_B Q_A$($Q_C$가 MSB)가 10진수 <b>5(<code>101</code>)</b>에 도달했을 때만 출력 $Y=1$이 되도록 3입력 AND 디코더를 구성하려 한다. $Y$의 부울식을 쓰시오. (2점)</p>"
                "<p><b>(2)</b> 0부터 8까지 순환하는 <b>9진(MOD-9)</b> 카운터를 구성할 때 필요한 최소 출력 핀(플립플롭) 개수는 [ ① ]개이며, 그 이유를 $2^k$ 부등식으로 쓰시오. (3점)</p>"
            ),
            "conditions": (
                "<p>각 플립플롭은 $Q$와 반전 출력 $\\overline{Q}$($Q'$)를 모두 제공한다.</p>"
            ),
            "ask": (
                "<p>(1) $Y$의 부울식 &nbsp; (2) ①의 값과 부등식 근거</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> AND 디코더는 <b>검출할 비트가 1이면 $Q$, 0이면 $\\overline{Q}$</b>를 AND 게이트에 묶어 주는 것이 전부이고, 최소 비트 수는 <b>$2^k \\ge N$</b> 부등식으로 바로 결정됩니다.</p>
  <ol class="steps">
    <li><b>상태 5(<code>101</code>) AND 디코더:</b> $Q_C=1$, $Q_B=0$, $Q_A=1$일 때만 3입력 AND의 모든 입력이 1이 되어야 하므로 $Q_C$, $\\overline{Q_B}$, $Q_A$를 입력으로 연결합니다.
      $$Y = Q_C \\cdot \\overline{Q_B} \\cdot Q_A$$
    </li>
    <li><b>9진(MOD-9) 카운터 최소 출력핀 수:</b> 3개 핀으로는 최대 $2^3 = 8$개 상태(0~7)만 구분할 수 있어 9개 상태(0~8)를 표현할 수 없습니다. $2^3 = 8 < 9 \\le 16 = 2^4$이므로 최소 <b>4개</b>의 출력 핀(플립플롭)이 필요합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> 8진까지는 3개, <b>9진부터 16진까지는 모두 4개</b>입니다. 경계값 8($2^3$)을 넘자마자 1비트 늘어난다는 점을 기억하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(1)</b> $Y = Q_C \\cdot \\overline{Q_B} \\cdot Q_A$ (또는 $Q_C Q_B' Q_A$)<br>
    <b>(2)</b> ① <code>4</code>개 — $2^3 = 8 < 9 \\le 2^4 = 16$이므로 9개 상태를 구분하려면 최소 4개의 출력 핀(플립플롭)이 필요하다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-decode">실험 8 파이널정리노트 · 2. AND 디코더 &amp; 출력핀 수 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">Y = QC·QB′·QA · 9진 카운터 최소 출력핀 = 4개 (2³=8 &lt; 9 ≤ 2⁴=16)</p>
  <p>AND 디코더는 1인 자리에 Q, 0인 자리에 Q′를 곱합니다. 8을 넘는 순간 4비트가 필요합니다.</p>
</div>
""",
    },
    {
        "id": "q06",
        "number": "6",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 9,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 9 (5점)",
        "title": "74HC00 토템폴 출력 단락과 74HC03 오픈드레인 Wired-AND",
        "note_link": ("../파이널정리노트/실험09_파이널정리노트.html#t-74hc03", "실험 9 파이널정리노트 · 3. 74HC03 오픈드레인 & 합선"),
        "html": {
            "original": (
                "<p>일반 토템폴(Totem-Pole) 출력 게이트인 <b>74HC00</b>과 오픈 드레인(Open-Drain) 출력 게이트인 <b>74HC03</b>의 출력 연결 특성을 비교하려 한다.</p>"
                "<p><b>(1)</b> 74HC00의 두 출력 핀을 한 선에 직접 묶었을 때, 한쪽 출력은 HIGH(+5V)이고 다른 쪽 출력은 LOW(GND)가 되면 어떤 문제가 발생하는지 쓰시오. (2점)</p>"
                "<p><b>(2)</b> 반면 74HC03 두 출력 핀을 한 선에 묶고 공용 풀업 저항(+5V)을 달면 어느 하나라도 LOW로 당길 때 전체가 LOW가 되고, 둘 다 꺼졌을 때만 HIGH가 된다. 이 연결 방식을 [ ① ] 연결이라 한다. (1점)</p>"
                "<p><b>(3)</b> 위 (2)의 공용 출력 선이 HIGH(+5V)가 되기 위한 두 74HC03 내부 출력 트랜지스터(NMOS)의 상태(ON/OFF)를 쓰시오. (2점)</p>"
            ),
            "conditions": (
                "<p>74HC03은 출력단에 아래쪽(GND 방향) NMOS 트랜지스터만 있고 위쪽(+5V 방향) PMOS 트랜지스터가 없다.</p>"
            ),
            "ask": (
                "<p>(1) 74HC00 출력 직결 문제 &nbsp; (2) ① 용어 &nbsp; (3) HIGH 출력 조건</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 토템폴(74HC00)은 위(+5V)·아래(GND) 스위치가 둘 다 있어 서로 반대로 켜지면 <b>+5V와 GND가 직결(합선)</b>되지만, 오픈 드레인(74HC03)은 아래(GND) 스위치만 있어 <b>단락 없이 버스 공유(Wired-AND)</b>가 가능합니다.</p>
  <ol class="steps">
    <li><b>74HC00 출력 직결 문제:</b> 한쪽 게이트의 상단 트랜지스터(+5V)와 다른 쪽 게이트의 하단 트랜지스터(GND)가 동시에 켜지면서 <b>+5V와 GND 사이에 단락(합선) 경로</b>가 형성됩니다. 이로 인해 과전류가 흘러 논리 전압이 깨지고 IC가 발열·손상될 수 있습니다.</li>
    <li><b>Wired-AND(와이어드 앤드):</b> 오픈 드레인 출력들을 한 선에 묶고 풀업 저항을 달면, 모든 출력이 HIGH(OFF)일 때만 선이 HIGH(1)가 되고 하나라도 LOW(ON)로 당기면 선이 LOW(0)가 되어 별도 AND 게이트 없이 AND 연산처럼 동작합니다.</li>
    <li><b>HIGH 출력 조건:</b> 두 74HC03 내부 NMOS 트랜지스터가 <b>모두 OFF(차단)</b> 상태여야 GND로 빠지는 경로가 없어져 풀업 저항을 통해 출력 선이 HIGH(+5V)로 올라갑니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> “74HC03은 출력이 HIGH일 때 트랜지스터가 ON”이라고 거꾸로 쓰지 않도록 주의하세요. 오픈 드레인은 <b>NMOS ON = LOW(GND로 당김)</b>, <b>NMOS OFF = 풀업으로 HIGH</b>입니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(1)</b> +5V와 GND가 출력 트랜지스터를 통해 직접 이어져 <b>단락(합선·과전류)</b>이 발생하며, 출력 논리가 깨지고 IC가 손상될 수 있다.<br>
    <b>(2)</b> ① <code>Wired-AND</code> (와이어드 앤드)<br>
    <b>(3)</b> 두 74HC03 내부 출력 트랜지스터(NMOS)가 <b>모두 OFF(차단)</b> 상태일 때</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험09_파이널정리노트.html#t-74hc03">실험 9 파이널정리노트 · 3. 74HC03 오픈드레인 &amp; 합선 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">74HC00 직결=단락(합선) · 74HC03 묶기=Wired-AND · HIGH 조건=두 NMOS 모두 OFF</p>
  <p>오픈 드레인은 GND로 당기는 스위치만 있어 단락이 나지 않으며, 모두 꺼져야(OFF) 풀업으로 HIGH가 됩니다.</p>
</div>
""",
    },
    {
        "id": "q07",
        "number": "7",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 10,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 10 (5점)",
        "title": "7405 풀업 포함 가중 저항값과 7490 연결 시 10단계 계단파",
        "note_link": ("../파이널정리노트/실험10_파이널정리노트.html#t-pipeline", "실험 10 파이널정리노트 · 3. 7490→7404+7405 파이프라인"),
        "html": {
            "original": (
                "<p>실험 10의 4비트 DAC 파이프라인(<code>7490 → 7404 → 7405(+1.5 kΩ 풀업) → 가중 저항 → LM741</code>)에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> 각 비트에서 7405의 <b>1.5 kΩ 풀업 저항</b>과 외장 직렬 저항이 합쳐져 가중 저항 총합 $R_D = 3\\text{ k}\\Omega$, $R_C = 6\\text{ k}\\Omega$, $R_B = 12\\text{ k}\\Omega$, $R_A = 24\\text{ k}\\Omega$(1:2:4:8)을 이룬다. 실제 회로에서 MSB($D$)와 LSB($A$)에 직렬로 추가하는 외장 저항값은 각각 [ ① ] $\\text{k}\\Omega$, [ ② ] $\\text{k}\\Omega$이다. (2점)</p>"
                "<p><b>(2)</b> 4비트 DAC는 이론상 16단계를 표현할 수 있지만, 실험 10에서 앞단에 <b>7490(BCD 모드)</b>을 연결하면 오실로스코프에 관측되는 출력 계단은 총 [ ③ ]단계로 반복된다. 그 이유를 한 문장으로 쓰시오. (3점)</p>"
            ),
            "conditions": (
                "<p>7405 출력이 OFF(논리 1)일 때 +5V에서 1.5 kΩ 풀업 저항과 외장 직렬 저항을 직렬로 거쳐 Op-Amp 반전 입력($V_-$)으로 전류가 흐른다.</p>"
            ),
            "ask": (
                "<p>①, ②, ③의 값과 (2) 계단 수가 줄어드는 이유</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 7405가 HIGH를 낼 때 전류가 <b>1.5 kΩ 풀업 저항을 반드시 통과</b>하므로 외장 저항은 총합에서 $1.5\\text{ k}\\Omega$을 뺀 값이며, 7490은 16진이 아니라 <b>10진(0~9) BCD 카운터</b>입니다.</p>
  <ol class="steps">
    <li><b>외장 직렬 저항 계산:</b> 각 비트의 총 경로 저항에서 7405 풀업 저항 $1.5\\text{ k}\\Omega$을 뺍니다.
      <ul>
        <li>MSB($D$): $3 - 1.5 = \\mathbf{1.5\\text{ k}\\Omega}$</li>
        <li>$C$: $6 - 1.5 = 4.5\\text{ k}\\Omega$, &nbsp; $B$: $12 - 1.5 = 10.5\\text{ k}\\Omega$</li>
        <li>LSB($A$): $24 - 1.5 = \\mathbf{22.5\\text{ k}\\Omega}$</li>
      </ul>
    </li>
    <li><b>10단계 계단파 이유:</b> 앞단의 7490 BCD 카운터가 <code>0000</code>(0)부터 <code>1001</code>(9)까지 <b>10개 상태만 순환</b>하고 <code>1010</code>(10)~<code>1111</code>(15) 코드는 출력하지 않기 때문에 DAC 출력도 10단계 계단파로 반복됩니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> 총 경로 저항($3\\text{ k}\\Omega, 24\\text{ k}\\Omega$)을 그대로 외장 저항으로 적는 실수와, 4비트만 보고 “16단계”로 적는 실수에 주의하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>1.5</code> (kΩ), <b>②</b> <code>22.5</code> (kΩ), <b>③</b> <code>10</code>단계<br>
    <b>이유:</b> 앞단 7490(BCD 모드) 카운터가 <code>0000</code>(0)~<code>1001</code>(9)의 10개 상태만 반복 출력하고 10~15는 출력하지 않기 때문이다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험10_파이널정리노트.html#t-pipeline">실험 10 파이널정리노트 · 3. 7490→7404+7405 파이프라인 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">① 1.5 kΩ · ② 22.5 kΩ (풀업 1.5k 차감) · ③ 10단계 (7490 BCD 0~9)</p>
  <p>총합(3, 6, 12, 24k) = 풀업(1.5k) + 외장(1.5, 4.5, 10.5, 22.5k)이며, 7490은 0~9까지만 세어 10단계 계단이 나옵니다.</p>
</div>
""",
    },

    # =========================================================================
    # Part III. 표 · 파형 · 회로 분석 · 계산 · 서술형 (5문항, 총 68점)
    # =========================================================================
    {
        "id": "q08",
        "number": "8",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 6,
        "points": 13,
        "kind": "파형·서술",
        "difficulty": 3,
        "section": "Part III · 실험 6 (13점)",
        "title": "74HC76 순수 JK F/F(Hold·Set·Reset·Toggle·비동기) 파형 작도",
        "note_link": ("../파이널정리노트/실험06_파이널정리노트.html#t-jk-t", "실험 6 파이널정리노트 · 4. 74HC76 JK F/F"),
        "html": {
            "original": (
                "<p>오른쪽 그림과 같이 하강 엣지 트리거 JK Flip-Flop인 <b>74HC76</b>에 <code>CLK</code>, <code>J</code>, <code>K</code> 및 Active-Low 비동기 입력 $\\overline{PR}$, $\\overline{CLR}$을 인가하였다.</p>"
                "<p><b>(a)</b> 초기 상태 $Q=0$일 때, 6주기($T_1\\sim T_6$) 동안 출력 $Q$의 파형을 아래 격자 위에 그리시오. (9점)</p>"
                "<p><b>(b)</b> SR Flip-Flop에서 JK Flip-Flop으로 발전하면서 해결된 가장 큰 문제점이 무엇이며, JK F/F가 이를 어떤 동작으로 바꾸었는지 서술하시오. (4점)</p>"
            ),
            "conditions": (
                "<p>전파지연은 무시한다. 비동기 입력 $\\overline{PR}=0$ 또는 $\\overline{CLR}=0$은 클록보다 최우선으로 즉시 적용된다.</p>"
            ),
            "ask": (
                "<p>(a) 출력 $Q$ 파형 작도 (그림 격자 위) &nbsp; (b) SR→JK 개선점 서술</p>"
            ),
        },
        "figures": [
            {"key": "q08_jk_wave_problem", "w_mm": 165, "h_mm": 77, "alt": "74HC76 순수 JK F/F 입력 파형 및 Q 출력 작도 격자"},
        ],
        "solution_figure": {"key": "q08_jk_wave_solution", "caption": "정답 파형: T1 Set(1) → T2 Hold(1) → T3 Toggle(0) → T4 Toggle(1) → T5 Reset(0) 직후 PR′=0(1) → T6 Hold(1) 직후 CLR′=0(0)"},
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 평소에는 <b>하강 엣지(파란 점선) 순간의 $(J, K)$ 값</b>만 보고 4가지 모드(<code>00</code> 유지, <code>01</code> 0, <code>10</code> 1, <code>11</code> 반전)를 적용하되, $\\overline{PR}=0$이나 $\\overline{CLR}=0$이 들어오는 순간에는 <b>클록을 기다리지 않고 즉시</b> 1 또는 0으로 꺾습니다.</p>
  {{SOLUTION_FIGURE}}
  <ol class="steps">
    <li><b>$T_1$ 하강 엣지:</b> $(J,K)=(1,0)$ Set → $Q$가 <code>0 → 1</code>로 상승.</li>
    <li><b>$T_2$ 하강 엣지:</b> $(J,K)=(0,0)$ Hold → $Q$가 <code>1</code>을 유지.</li>
    <li><b>$T_3$ 하강 엣지:</b> $(J,K)=(1,1)$ Toggle → $Q$가 <code>1 → 0</code>으로 반전.</li>
    <li><b>$T_4$ 하강 엣지:</b> $(J,K)=(1,1)$ Toggle → $Q$가 다시 <code>0 → 1</code>로 반전.</li>
    <li><b>$T_5$ 구간:</b> 하강 엣지에서 $(J,K)=(0,1)$ Reset → $Q$가 <code>1 → 0</code>으로 하강. 그러나 직후 후반부(CLK=0 구간)에 <b>$\\overline{PR}=0$ 펄스</b>가 들어오므로 클록과 무관하게 $Q$가 <b>즉시 <code>1</code>로 상승</b>합니다.</li>
    <li><b>$T_6$ 구간:</b> 하강 엣지에서 $(J,K)=(0,0)$ Hold → 직전 $\\overline{PR}=0$으로 올라온 <code>1</code>을 그대로 유지합니다. 이어서 마지막 구간에 <b>$\\overline{CLR}=0$ 펄스</b>가 들어오자마자 $Q$가 <b>즉시 <code>0</code>으로 하강</b>합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) $T_1\\sim T_4$ 각 1.5점(6점), $T_5$ Reset + $\\overline{PR}=0$ 즉시 상승 1.5점, $T_6$ Hold(1 유지) + $\\overline{CLR}=0$ 즉시 하강 1.5점. $T_5$ 말에 $\\overline{PR}=0$으로 올라간 1이 $T_6$의 $(0,0)$ Hold에서 그대로 유지된다는 점이 핵심 변별 포인트입니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 위 정답 파형 참조 — $T_1$↓: <code>1</code>(Set) → $T_2$↓: <code>1</code>(Hold) → $T_3$↓: <code>0</code>(Toggle) → $T_4$↓: <code>1</code>(Toggle) → $T_5$↓: <code>0</code>(Reset) → $T_5$ 말($\\overline{PR}=0$): <code>1</code> → $T_6$↓: <code>1</code>(Hold) → $T_6$ 말($\\overline{CLR}=0$): <code>0</code>.<br>
    <b>(b)</b> SR F/F에서는 $S=R=1$ 입력이 출력이 불확정해지는 <b>금지(Invalid) 상태</b>였으나, JK F/F는 출력 $Q, Q'$를 입력단으로 되먹임하여 $J=K=1$ 입력을 <b>이전 출력 반전(Toggle)</b>이라는 유효한 동작으로 바꿔 금지 상태를 없앴다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험06_파이널정리노트.html#t-jk-t">실험 6 파이널정리노트 · 4. 74HC76 JK F/F 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">T1(Set 1)→T2(Hold 1)→T3(Tog 0)→T4(Tog 1)→T5(Rst 0→PR′ 1)→T6(Hold 1→CLR′ 0)</p>
  <p>T5 말 PR′=0으로 1이 된 값이 T6 하강 엣지(J=K=0)에서 그대로 유지된 뒤, T6 말 CLR′=0에서 즉시 0으로 떨어집니다.</p>
</div>
""",
    },
    {
        "id": "q09",
        "number": "9",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 7,
        "points": 13,
        "kind": "추적·서술",
        "difficulty": 2,
        "section": "Part III · 실험 7 (13점)",
        "title": "6비트 JK Shift-Right 레지스터 추적과 SIPO/Shift-Left",
        "note_link": ("../파이널정리노트/실험07_파이널정리노트.html#t-shift", "실험 7 파이널정리노트 · 2. 공통 클록 이동 & 6비트 추적"),
        "html": {
            "original": (
                "<p>오른쪽 회로는 74HC76 IC 3개(JK F/F 6개)로 구성한 <b>6비트 Shift-Right Register</b>이다.</p>"
                "<p><b>(a)</b> 초기 저장값이 $Q_5 Q_4 Q_3 Q_2 Q_1 Q_0 = 101100$이고, 1~5번째 클록 하강 엣지 직전의 <code>Data In</code> 입력이 순서대로 <code>0, 1, 1, 0, 1</code>일 때 아래 상태 추적표를 완성하시오. (8점)</p>"
                "<p><b>(b)</b> ① 이 6비트 SIPO 레지스터에 새로운 6비트 직렬 데이터 <code>110010</code>을 끝까지 모두 채워 병렬 출력으로 읽으려면 최소 몇 번의 클록이 필요한지 쓰고, ② 만약 이 회로를 <b>Shift-Left</b> 레지스터로 바꾸려면 <code>Data In</code>과 단 간 결선을 어느 방향으로 연결해야 하는지 쓰시오. (5점)</p>"
            ),
            "conditions": (
                "<p>모든 플립플롭은 동일 <code>CLK</code>를 공유하며 $\\overline{PR}=\\overline{CLR}=1$ 고정이다.</p>"
            ),
            "ask": (
                "<p>(a) 아래 6비트 상태 추적표를 채우고, (b) 필요 클록 수 및 Shift-Left 결선 방향을 서술하시오.</p>"
                '<div class="table-wrap work-table"><table>'
                "<thead><tr><th>클록(하강 엣지)</th><th>Data In</th><th>$Q_5$</th><th>$Q_4$</th><th>$Q_3$</th><th>$Q_2$</th><th>$Q_1$</th><th>$Q_0$</th></tr></thead>"
                "<tbody>"
                "<tr><td>초기 상태</td><td>—</td><td>1</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td></tr>"
                "<tr><td>1st CLK</td><td>0</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>2nd CLK</td><td>1</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>3rd CLK</td><td>1</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>4th CLK</td><td>0</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>5th CLK</td><td>1</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "</tbody></table></div>"
            ),
        },
        "figures": [
            {"key": "q09_shift6_circuit", "w_mm": 162, "h_mm": 46, "alt": "74HC76 3개로 구성한 6비트 Shift-Right 레지스터 회로도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 공통 클록 하강 엣지마다 <b>맨 왼쪽 $Q_5$로 <code>Data In</code>이 들어오고 기존 6비트는 오른쪽으로 한 칸씩 밀리며 맨 끝 $Q_0$가 탈락</b>합니다.</p>
  <div class="table-card"><table>
    <thead><tr><th>클록</th><th>Data In</th><th>$Q_5$</th><th>$Q_4$</th><th>$Q_3$</th><th>$Q_2$</th><th>$Q_1$</th><th>$Q_0$</th><th>이동 요약</th></tr></thead>
    <tbody>
      <tr><td>초기</td><td>—</td><td>1</td><td>0</td><td>1</td><td>1</td><td>0</td><td>0</td><td><code>101100</code></td></tr>
      <tr><td>1st CLK</td><td>0</td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td>0 진입, 끝 0 탈락 → <code>010110</code></td></tr>
      <tr><td>2nd CLK</td><td>1</td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td>1 진입, 끝 0 탈락 → <code>101011</code></td></tr>
      <tr><td>3rd CLK</td><td>1</td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td>1 진입, 끝 1 탈락 → <code>110101</code></td></tr>
      <tr><td>4th CLK</td><td>0</td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td>0 진입, 끝 1 탈락 → <code>011010</code></td></tr>
      <tr><td>5th CLK</td><td>1</td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td>1 진입, 끝 0 탈락 → <code>101101</code></td></tr>
    </tbody>
  </table></div>
  <ol class="steps">
    <li><b>SIPO 완전 적재 클록 수:</b> 클록 1번당 직렬 입력이 1비트씩 들어가므로 6비트 데이터를 $Q_5\\sim Q_0$ 전체에 채워 병렬로 읽으려면 최소 <b>6번</b>의 클록이 필요합니다. ($N$비트 SIPO = $N$클록)</li>
    <li><b>Shift-Left 결선 방향:</b> 비트가 오른쪽에서 왼쪽($Q_0 \\to Q_1 \\to \\cdots \\to Q_5$)으로 이동하도록, <code>Data In</code>(및 인버터)을 최하위 단 <b>$FF_0$($J_0, K_0$)</b>에 연결하고, 각 단의 출력을 왼쪽 상위 단으로 연결합니다($Q_0 \\to J_1, Q'_0 \\to K_1$, ..., $Q_4 \\to J_5, Q'_4 \\to K_5$).</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) 5개 행 각 1.6점, 앞 행의 5비트($Q_5\\sim Q_1$)가 그대로 다음 행의 $Q_4\\sim Q_0$에 복사되는지 대각선으로 검산하면 실수를 0으로 줄일 수 있습니다. (b) 6클록 2점 + Shift-Left 결선 방향 3점.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 1st: <code>010110</code> → 2nd: <code>101011</code> → 3rd: <code>110101</code> → 4th: <code>011010</code> → 5th: <code>101101</code><br>
    <b>(b)</b> ① 최소 <b>6번</b>의 클록이 필요하다. ② <code>Data In</code>을 최우측 $FF_0$에 넣고, 각 단의 출력 $(Q_k, Q'_k)$을 왼쪽 상위 단 $(J_{k+1}, K_{k+1})$으로 연결한다($Q_0 \\to Q_1 \\to \\cdots \\to Q_5$ 방향).</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험07_파이널정리노트.html#t-shift">실험 7 파이널정리노트 · 2. 공통 클록 이동 &amp; 6비트 추적 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">010110 → 101011 → 110101 → 011010 → 101101 · 6비트 SIPO = 6클록</p>
  <p>매 클록 Data In이 Q5로 들어가고 기존 비트는 오른쪽으로 한 칸씩 밀립니다. Shift-Left는 Q0→Q5 방향으로 반대로 연결합니다.</p>
</div>
""",
    },
    {
        "id": "q10",
        "number": "10",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 8,
        "points": 14,
        "kind": "회로·분석",
        "difficulty": 3,
        "section": "Part III · 실험 8 (14점)",
        "title": "3단 비동기 다운 카운터 파형과 7447 숫자 9 · LT′ 동작",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-7447-fnd", "실험 8 파이널정리노트 · 1. 리플 카운터 & 4. 7447+FND"),
        "html": {
            "original": (
                "<p><b>(a)</b> 오른쪽 회로는 74HC76(하강 엣지, $J=K=\\overline{PR}=\\overline{CLR}=1$) 3개로 구성하되 앞 단의 <b>반전 출력 $Q'$</b>을 다음 단의 <code>CLK</code>에 연결한 3단 비동기 카운터이다. 초기 상태 $Q_C Q_B Q_A = 000$에서 6번의 <code>CLK</code> 하강 엣지 동안 $Q_A, Q_B, Q_C$ 파형을 격자에 그리고, 이 회로의 동작(업/다운 및 진수)과 $Q_C$의 출력 주파수($f_{\\text{clk}}$ 대비)를 쓰시오. (6점)</p>"
                "<p><b>(b)</b> 실험 8의 <b>7447 + Common Anode FND507</b>(정정 핀맵 기준)에 BCD 입력 $DCBA = 1001_2$(숫자 9, 7447 데이터시트 기준)을 인가할 때 아래 표의 7447 출력(H/L)과 점등(ON/OFF)을 채우고, 7447의 <b>$\\overline{LT}$(Lamp Test, 3번 핀)에 LOW(<code>0</code>)</b>를 인가했을 때의 동작을 쓰시오. (8점)</p>"
            ),
            "conditions": (
                "<p>(b)의 표 작성 시 $\\overline{LT}, \\overline{BI}, \\overline{RBI}$는 모두 HIGH이며, FND507의 3·8번 핀은 $+5\\text{ V}$에 연결되어 있다.</p>"
            ),
            "ask": (
                "<p>(a) $Q_A, Q_B, Q_C$ 파형·종류·$f(Q_C)$ &nbsp; (b) 아래 표 완성 및 $\\overline{LT}=0$ 동작</p>"
                '<div class="table-wrap work-table"><table>'
                "<thead><tr><th>세그먼트</th><th>a</th><th>b</th><th>c</th><th>d</th><th>e</th><th>f</th><th>g</th></tr></thead>"
                "<tbody>"
                "<tr><td>7447 핀 → FND 핀</td><td>13→7</td><td>12→6</td><td>11→4</td><td>10→2</td><td>9→1</td><td>15→9</td><td>14→10</td></tr>"
                "<tr><td>7447 출력 (H/L)</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>점등 (ON/OFF)</td><td></td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "</tbody></table></div>"
            ),
        },
        "figures": [
            {"key": "q10_down_problem", "w_mm": 158, "h_mm": 68, "alt": "3단 비동기 다운 카운터 회로도·파형 격자 및 FND507 배치"},
        ],
        "solution_figure": {"key": "q10_down_solution", "caption": "정답: 3단 리플 다운 카운터 파형(000→111→110→101→100→011→010) 및 7447 숫자 9(a·b·c·f·g ON, d·e OFF)"},
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> (a) 하강 엣지 F/F에 <b>$Q' \\to \\text{CLK}$</b>를 연결하면, 앞 단 $Q$가 <code>0 → 1</code>로 올라갈 때 $Q'$가 <code>1 → 0</code>으로 떨어져 다음 단이 반전하므로 <b>다운(Down) 카운터</b>가 됩니다. (b) 7447 숫자 9는 <b>밑변 <code>d</code>가 꺼져</b> <code>a,b,c,f,g</code> 5개만 L(ON)입니다.</p>
  {{SOLUTION_FIGURE}}
  <ol class="steps">
    <li><b>3단 비동기 다운 카운터 추적:</b> 초기 <code>000</code>에서 1번째 하강 엣지 시 $Q_A: 0\\to 1$ ($Q'_A\\downarrow$) $\\Rightarrow Q_B: 0\\to 1$ ($Q'_B\\downarrow$) $\\Rightarrow Q_C: 0\\to 1$이 되어 즉시 <b><code>111</code>(7)</b>이 됩니다. 이후 6번째 엣지까지 <code>111(7) → 110(6) → 101(5) → 100(4) → 011(3) → 010(2)</code>로 감소하는 <b>8진(MOD-8) 다운 카운터</b>이며, 최상위 $Q_C$의 주파수는 $f(Q_C) = f_{\\text{clk}} / 8$입니다.</li>
    <li><b>7447 숫자 9(<code>1001</code>) 출력:</b> 7447은 Active-Low(켜짐=L, 꺼짐=H)이며 데이터시트 기준 숫자 9는 밑변 꼬리(<code>d</code>)가 없습니다. 따라서 <b><code>a, b, c, f, g</code> = L(ON)</b>, <b><code>d, e</code> = H(OFF)</b>입니다.</li>
    <li><b>$\\overline{LT}=0$ (Lamp Test) 동작:</b> $\\overline{BI/RBO}=1$인 상태에서 $\\overline{LT}=0$을 인가하면 BCD 입력($D,C,B,A$)과 무관하게 7447의 <b>7개 세그먼트(<code>a~g</code>) 출력이 모두 L(ON)</b>이 되어 FND에 숫자 <b><code>8</code></b>이 점등됩니다(LED 세그먼트 단선·불량 테스트 기능).</li>
  </ol>
  <div class="table-card"><table>
    <thead><tr><th>세그먼트</th><th>a (13→7)</th><th>b (12→6)</th><th>c (11→4)</th><th>d (10→2)</th><th>e (9→1)</th><th>f (15→9)</th><th>g (14→10)</th></tr></thead>
    <tbody>
      <tr><td>7447 출력</td><td><b>L</b></td><td><b>L</b></td><td><b>L</b></td><td><b>H</b></td><td><b>H</b></td><td><b>L</b></td><td><b>L</b></td></tr>
      <tr><td>점등</td><td>ON</td><td>ON</td><td>ON</td><td>OFF</td><td>OFF</td><td>ON</td><td>ON</td></tr>
    </tbody>
  </table></div>
  <p><b>채점 기준 · 함정:</b> ① $Q'\\to\\text{CLK}$를 업 카운터(`001, 010, ...`)로 그리는 실수, ② 7447 숫자 9에서 밑변 `d`를 ON(L)으로 착각하는 실수가 대표 함정입니다. (7447 규칙: 숫자 6은 `a` OFF, 숫자 9는 `d` OFF)</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 1~6번째 하강 엣지: $(Q_C Q_B Q_A) = 111 \\to 110 \\to 101 \\to 100 \\to 011 \\to 010$ / <b>8진(MOD-8) 다운 카운터</b> / $f(Q_C)=f_{\\text{clk}}/8$.<br>
    <b>(b)</b> <code>a, b, c, f, g</code>: <b>L (ON)</b> · <code>d, e</code>: <b>H (OFF)</b> / <b>$\\overline{LT}=0$ 동작:</b> BCD 입력과 무관하게 7개 세그먼트(<code>a~g</code>)가 모두 L(ON)이 되어 숫자 <code>8</code>이 점등된다(세그먼트 불량 점검).</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-7447-fnd">실험 8 파이널정리노트 · 4. 7447 + FND + 330Ω 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">Q′→CLK = 8진 다운 카운터(f/8) · 7447 숫자 9 = d·e만 H(OFF) · LT′=0 → 전 세그먼트 ON(8)</p>
  <p>하강 엣지 F/F에 Q′를 넘기면 000→111→110…으로 내려갑니다. 7447 숫자 9는 밑변 d가 꺼집니다.</p>
</div>
""",
    },
    {
        "id": "q11",
        "number": "11",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 9,
        "points": 14,
        "kind": "추적·분석",
        "difficulty": 3,
        "section": "Part III · 실험 9 (14점)",
        "title": "74670(4×4 SRAM) 동시 쓰기·읽기 추적과 2bit RAM 읽기 오류",
        "note_link": ("../파이널정리노트/실험09_파이널정리노트.html#t-74670", "실험 9 파이널정리노트 · 4. 74670 16bit RAM"),
        "html": {
            "original": (
                "<p>오른쪽 그림은 실험 9의 <b>74670(4워드 × 4비트 SRAM)</b> 구조도이다. 초기 상태에서 4개 주소(<code>00, 01, 10, 11</code>)에 저장된 값은 모두 <code>0000</code>이다.</p>"
                "<p><b>(a)</b> 아래 5단계 동작을 순서대로 수행할 때, 각 단계 직후의 <b>메모리 변경 내용(어느 주소에 무엇이 저장되는지 또는 유지)</b>과 <b>출력 $Q_4 Q_3 Q_2 Q_1$</b>(고임피던스이면 <code>Hi-Z</code> 표기)을 표에 채우시오. (10점)</p>"
                "<p><b>(b)</b> 실험 9의 <b>2bit RAM</b>에서 A칸에 <code>1</code>을 저장한 뒤, <code>IN0</code>을 0으로 내리지 않고 <code>IN0 = 1</code>인 채로 <code>WR0 = 1</code>, <code>WR1 = 0</code>, <code>OE0 = 1</code>을 인가하면 출력 <code>OUT0</code>에는 어떤 값이 나오며, 왜 저장값 읽기 절차로 부적절한지 설명하시오. (4점)</p>"
            ),
            "conditions": (
                "<p>74670의 $\\overline{G_W}, \\overline{G_R}$은 모두 Active-Low이며, 2bit RAM의 A칸 내부 래치 입력은 $S'_A=\\overline{\\mathrm{IN}_0\\cdot\\mathrm{WR}_1}$, $R'_A=\\overline{\\mathrm{IN}_0\\cdot\\mathrm{WR}_0}$이다.</p>"
            ),
            "ask": (
                "<p>(a) 아래 74670 5단계 추적표 완성 &nbsp; (b) 2bit RAM <code>IN0=1</code> 읽기 오류 진단</p>"
                '<div class="table-wrap work-table"><table>'
                "<thead><tr><th>단계</th><th>$\\overline{G_W}$</th><th>쓰기주소($W_B W_A$)</th><th>입력 $D_4\\sim D_1$</th><th>$\\overline{G_R}$</th><th>읽기주소($R_B R_A$)</th><th>메모리 변경 / 유지</th><th>출력 $Q_4\\sim Q_1$</th></tr></thead>"
                "<tbody>"
                "<tr><td>1</td><td>0</td><td>01</td><td>1010</td><td>1</td><td>01</td><td></td><td></td></tr>"
                "<tr><td>2</td><td>0</td><td>10</td><td>0111</td><td>0</td><td>01</td><td></td><td></td></tr>"
                "<tr><td>3</td><td>1</td><td>01</td><td>1111</td><td>0</td><td>10</td><td></td><td></td></tr>"
                "<tr><td>4</td><td>0</td><td>00</td><td>1100</td><td>0</td><td>01</td><td></td><td></td></tr>"
                "<tr><td>5</td><td>1</td><td>11</td><td>0001</td><td>0</td><td>00</td><td></td><td></td></tr>"
                "</tbody></table></div>"
            ),
        },
        "figures": [
            {"key": "q11_74670_block", "w_mm": 160, "h_mm": 48, "alt": "74670 4x4 16bit SRAM 독립 쓰기 읽기 포트 구조도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 74670 추적은 <b>두 줄 규칙</b>만 지키면 절대 틀리지 않습니다. ① <b>$\\overline{G_W}=0$일 때만 쓰기 주소에 저장($\\overline{G_W}=1$이면 쓰기 무시)</b>, ② <b>$\\overline{G_R}=0$일 때만 읽기 주소 출력($\\overline{G_R}=1$이면 <code>Hi-Z</code>)</b>.</p>
  <div class="table-card"><table>
    <thead><tr><th>단계</th><th>$\\overline{G_W}$</th><th>쓰기(주소←값)</th><th>$\\overline{G_R}$</th><th>읽기주소</th><th>메모리 변경 / 유지</th><th>출력 $Q_4\\sim Q_1$</th></tr></thead>
    <tbody>
      <tr><td>1</td><td>0</td><td><code>01 ← 1010</code></td><td>1</td><td>01</td><td>주소 <code>01</code>에 <code>1010</code> 저장</td><td><b><code>Hi-Z</code></b></td></tr>
      <tr><td>2</td><td>0</td><td><code>10 ← 0111</code></td><td>0</td><td>01</td><td>주소 <code>10</code>에 <code>0111</code> 저장</td><td><b><code>1010</code></b></td></tr>
      <tr><td>3</td><td>1</td><td>(무시)</td><td>0</td><td>10</td><td>쓰기 비활성 (기존 유지)</td><td><b><code>0111</code></b></td></tr>
      <tr><td>4</td><td>0</td><td><code>00 ← 1100</code></td><td>0</td><td>01</td><td>주소 <code>00</code>에 <code>1100</code> 저장</td><td><b><code>1010</code></b></td></tr>
      <tr><td>5</td><td>1</td><td>(무시)</td><td>0</td><td>00</td><td>쓰기 비활성 (기존 유지)</td><td><b><code>1100</code></b></td></tr>
    </tbody>
  </table></div>
  <ol class="steps">
    <li><b>1단계:</b> $\\overline{G_W}=0$이므로 주소 <code>01</code>에 <code>1010</code>이 저장됩니다. 그러나 $\\overline{G_R}=1$(비활성)이므로 출력은 <code>0000</code>이 아니라 <b><code>Hi-Z</code></b>입니다.</li>
    <li><b>2단계:</b> $\\overline{G_W}=0$으로 주소 <code>10</code>에 <code>0111</code>을 쓰면서 동시에 $\\overline{G_R}=0$으로 주소 <code>01</code>을 읽어 <b><code>1010</code></b>이 출력됩니다(독립 포트 장점).</li>
    <li><b>3단계:</b> $\\overline{G_W}=1$(비활성)이므로 주소 <code>01</code>에 <code>1111</code>을 쓰라는 입력은 무시되어 주소 <code>01</code>은 <code>1010</code>을 그대로 유지합니다. 읽기는 주소 <code>10</code>이므로 <b><code>0111</code></b> 출력.</li>
    <li><b>4단계:</b> 주소 <code>00</code>에 <code>1100</code> 저장 + 주소 <code>01</code> 읽기 → 3단계 쓰기가 무시되었으므로 여전히 <b><code>1010</code></b>이 출력됩니다.</li>
    <li><b>5단계:</b> $\\overline{G_W}=1$이므로 주소 <code>11</code> 쓰기 무시(<code>0000</code> 유지) + 주소 <code>00</code> 읽기 → <b><code>1100</code></b> 출력.</li>
    <li><b>(b) 2bit RAM 오류 진단:</b> <code>IN0=1, WR0=1, WR1=0</code>이면 $S'_A=\\overline{1\\cdot 0}=1$, $R'_A=\\overline{1\\cdot 1}=0$이 되어 A칸 래치가 즉시 Reset($Q_A=0$)됩니다. 따라서 <code>OUT0</code>에는 기존 저장값 <code>1</code>이 아니라 새로 덮어써진 <b><code>0</code></b>이 출력됩니다. <code>IN0=1</code>인 상태에서는 저장값이 보호되지 않고 실시간 <code>WR</code> 입력으로 파괴되므로 반드시 <code>IN0=0</code>으로 잠근 뒤 읽어야 합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) 단계당 2점(메모리 1 + 출력 1). 1단계 <code>Hi-Z</code> 대신 <code>0000</code> 적기, 3단계 $\\overline{G_W}=1$을 놓쳐 4단계 출력을 <code>1111</code>로 적는 실수가 최다 오답입니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 1: 주소 <code>01←1010</code> / <b><code>Hi-Z</code></b> · 2: 주소 <code>10←0111</code> / <b><code>1010</code></b> · 3: 유지 / <b><code>0111</code></b> · 4: 주소 <code>00←1100</code> / <b><code>1010</code></b> · 5: 유지 / <b><code>1100</code></b><br>
    <b>(b)</b> <code>OUT0 = 0</code>이 출력된다. <code>IN0 = 1</code>인 채로 <code>WR0 = 1</code>을 인가하면 $(S'_A, R'_A)=(1, 0)$이 되어 기존 저장값 <code>1</code>이 <code>0</code>으로 덮어써져(파괴되어) 정상적인 저장값 읽기가 불가능하다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험09_파이널정리노트.html#t-74670">실험 9 파이널정리노트 · 4. 74670 16bit RAM 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">출력: Hi-Z → 1010 → 0111 → 1010 → 1100 · 2bit RAM IN0=1이면 기존값 파괴(OUT0=0)</p>
  <p>GW′=1일 때 쓰기가 무시되어 4단계에서 1010이 그대로 나오는 점과, GR′=1일 때 Hi-Z인 점이 핵심입니다.</p>
</div>
""",
    },
    {
        "id": "q12",
        "number": "12",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 10,
        "points": 14,
        "kind": "계산·서술",
        "difficulty": 3,
        "section": "Part III · 실험 10 (14점)",
        "title": "4비트 가중 저항 DAC의 Rf 역산, 하강 계단파 및 오배선 분석",
        "note_link": ("../파이널정리노트/실험10_파이널정리노트.html#t-lm741", "실험 10 파이널정리노트 · 1. DAC 계산 & 4. LM741 단전원"),
        "html": {
            "original": (
                "<p>오른쪽 회로는 실험 10의 4비트 <b>가중 저항 DAC</b>(총 경로 저항 $R_D=3\\text{ k}\\Omega$, $R_C=6\\text{ k}\\Omega$, $R_B=12\\text{ k}\\Omega$, $R_A=24\\text{ k}\\Omega$, 논리 <code>1</code> = $5\\text{ V}$, 논리 <code>0</code> = $0\\text{ V}$)이다.</p>"
                "<p><b>(a)</b> 이상적 Op-Amp에서 $V_+=0\\text{ V}$(양전원 가정)일 때, <b>1 LSB 계단 크기를 $0.25\\text{ V}$</b>로 맞추기 위한 피드백 저항 $R_f$ 값을 구하고, 이 $R_f$에서 4비트 입력 <b><code>1101</code></b>과 <b><code>0011</code></b>($DCBA$ 순)에 대한 출력전압 $V_o$를 각각 구하시오. (6점)</p>"
                "<p><b>(b)</b> 실제 실험 10의 단전원 LM741(7번 $+15\\text{ V}$, 4번 GND)에서 3번 핀($V_+$)에 전압 분배기로 양의 기준전압 $V_+ > 0$을 인가하고 7490 카운터가 <code>0000</code>(0)부터 <code>1001</code>(9)까지 증가할 때, 오실로스코프 출력 $V_o$가 <b>위에서 아래로 내려가는 하강 계단파</b>로 나타나는 이유를 반전 가산증폭기 원리로 설명하시오. (4점)</p>"
                "<p><b>(c)</b> 위 (a)의 $R_f$ 조건에서 실수로 <b>MSB 저항 $R_D$와 LSB 저항 $R_A$를 서로 바꿔 연결</b>했다면, <code>1000</code> 입력 시 출력전압 크기 $|V_o|$가 정상 회로 대비 몇 V에서 몇 V로 바뀌는지 구하고 그 이유를 쓰시오. (4점)</p>"
            ),
            "conditions": (
                "<p>이상적 Op-Amp는 가상 단락($V_- = V_+$)과 입력 전류 $I_- = I_+ = 0$을 만족하며, 출력은 포화 범위 내로 가정한다.</p>"
            ),
            "ask": (
                "<p>(a) $R_f$ 값 및 <code>1101</code>·<code>0011</code> 출력전압 &nbsp; (b) 하강 계단파 이유 &nbsp; (c) $R_D \\leftrightarrow R_A$ 오배선 시 $|V_o|$ 변화</p>"
            ),
        },
        "figures": [
            {"key": "q12_dac_pipeline", "w_mm": 156, "h_mm": 54, "alt": "4비트 가중 저항 DAC 반전 가산증폭기 회로도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 1 LSB는 가장 큰 저항 $R_A=24\\text{ k}\\Omega$에 $5\\text{ V}$가 걸릴 때의 출력 크기 $\\frac{R_f}{R_A}\\times 5\\text{ V}$이며, 반전 가산증폭기의 <b>음수 부호($-$)</b> 때문에 입력 코드가 커질수록 출력 $V_o$는 아래로 계단처럼 내려갑니다.</p>
  <ol class="steps">
    <li><b>(a) $R_f$ 역산:</b> 1 LSB($A=1$ 단독) $= \\dfrac{R_f}{R_A}\\times 5\\text{ V} = \\dfrac{R_f}{24\\text{ k}\\Omega}\\times 5 = 0.25\\text{ V}$이므로
      $$R_f = \\frac{0.25 \\times 24\\text{ k}\\Omega}{5} = \\mathbf{1.2\\text{ k}\\Omega}$$
    </li>
    <li><b>(a) 출력전압 계산 ($R_f = 1.2\\text{ k}\\Omega$):</b> 각 비트 가중치는 $D = 2.0\\text{ V}$, $C = 1.0\\text{ V}$, $B = 0.5\\text{ V}$, $A = 0.25\\text{ V}$입니다.
      <ul>
        <li><b><code>1101</code></b>(13): $V_o = -(2.0 + 1.0 + 0.25) = \\mathbf{-3.25\\text{ V}}$ ($= -13 \\times 0.25\\text{ V}$)</li>
        <li><b><code>0011</code></b>(3): $V_o = -(0.5 + 0.25) = \\mathbf{-0.75\\text{ V}}$ ($= -3 \\times 0.25\\text{ V}$)</li>
      </ul>
    </li>
    <li><b>(b) 하강 계단파가 되는 이유:</b> 단전원 LM741에서 $V_+$에 양의 기준전압을 걸면 $V_- = V_+$로 유지되고, 출력은
      $$V_o = V_+\\left(1 + R_f\\sum \\frac{1}{R_i}\\right) - R_f\\sum \\frac{V_i}{R_i}$$
      형태가 됩니다. 앞의 양수 기준 높이에서 출발해 7490 입력 코드가 $0 \\to 9$로 커질수록 반전 항($-R_f\\sum V_i/R_i$)이 음의 방향으로 커지므로 출력 $V_o$가 <b>위에서 아래로 내려가는 하강 계단파</b>로 관측됩니다.</li>
    <li><b>(c) $R_D \\leftrightarrow R_A$ 오배선 분석:</b> 정상 회로에서 <code>1000</code> 입력은 $R_D = 3\\text{ k}\\Omega$을 거쳐 $|V_o| = \\frac{1.2}{3}\\times 5 = \\mathbf{2.0\\text{ V}}$($V_o = -2.0\\text{ V}$)입니다. 두 저항을 바꿔 연결하면 MSB에 $24\\text{ k}\\Omega$이 걸리므로 $|V_o| = \\frac{1.2}{24}\\times 5 = \\mathbf{0.25\\text{ V}}$($V_o = -0.25\\text{ V}$)로 <b>1/8배</b>로 줄어듭니다. MSB가 가장 큰 가중 전류를 흘리도록 가장 작은 저항이 연결되어야 하기 때문입니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) $R_f = 1.2\\text{ k}\\Omega$ 2점, <code>1101</code> = $-3.25\\text{ V}$ 2점, <code>0011</code> = $-0.75\\text{ V}$ 2점(음수 부호 누락 시 감점). (b) 반전 가산기 음의 기울기(입력 증가 → 출력 감소) 핵심 포함 4점. (c) $2.0\\text{ V} \\to 0.25\\text{ V}$(1/8배) 2점 + 이유 2점.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> $R_f = \\mathbf{1.2\\text{ k}\\Omega}$ &nbsp;|&nbsp; <code>1101</code>: <b>$-3.25\\text{ V}$</b>, <code>0011</code>: <b>$-0.75\\text{ V}$</b><br>
    <b>(b)</b> 반전 가산증폭기 구조이므로 $V_+$로 띄워 둔 양의 출발 높이에서 디지털 입력($0\\to 9$)이 커질수록 입력 전류 합이 증가해 출력 $V_o$가 음의 방향(아래쪽)으로 비례하여 내려가기 때문이다.<br>
    <b>(c)</b> $|V_o|$가 <b>$2.0\\text{ V}$에서 $0.25\\text{ V}$로(1/8배)</b> 줄어든다. MSB에는 가장 큰 전류를 흘리기 위해 가장 작은 저항($3\\text{ k}\\Omega$)이 연결되어야 하는데 가장 큰 저항($24\\text{ k}\\Omega$)이 연결되었기 때문이다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험10_파이널정리노트.html#t-lm741">실험 10 파이널정리노트 · 4. LM741 단전원 &amp; 분배기 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">Rf = 1.2 kΩ · 1101 = −3.25 V · 0011 = −0.75 V · 반전 가산기라 하강 계단파 · 오배선 시 2.0 V → 0.25 V</p>
  <p>1 LSB = (Rf/24k)×5V = 0.25V에서 Rf=1.2kΩ이 바로 나옵니다. MSB와 LSB 저항을 바꾸면 가중치가 1/8배로 뒤집힙니다.</p>
</div>
""",
    },
]
