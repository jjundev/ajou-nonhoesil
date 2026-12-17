"""Single source of truth for 기말퀴즈 예상문제 v1 (12 problems, 100 points, Labs 6-10)."""
from __future__ import annotations

EXAM_META = {
    "title": "기말퀴즈 예상문제 v1 (실험 6~10)",
    "subtitle": "2026-2 논리회로실험(ECE253) · 총 12문항 · 100점 · 브레드보드 제외",
    "range_key": "final-quiz-v1-explain",
    "total_points": 100,
}

# Each problem entry drives BOTH:
#   1) A4 landscape workbook PDF via workbook_render.py (problem.html snapshot)
#   2) Interactive v3 문제해설 HTML via note-template + explanation-panel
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
        "title": "기본 NAND SR 래치와 Enable SR 래치 판별",
        "note_link": ("../파이널정리노트/실험06_파이널정리노트.html#t-sr", "실험 6 파이널정리노트 · 1. SR 래치"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> Enable이 없는 기본 2-NAND SR 래치($\\overline{S}, \\overline{R}$ 입력)에 $\\overline{S}=0, \\overline{R}=0$을 동시에 인가하면 출력은 $Q=1, Q'=1$이 되어 상보 관계($Q'=\\overline{Q}$)가 깨진다.</p>"
                "<p><b>(b)</b> Enable이 있는 4-NAND SR 래치에서 $E=0$일 때 $S=1, R=0$을 인가하면 출력 $Q$는 즉시 $1$로 Set된다.</p>"
            ),
            "conditions": (
                "<p>기본 SR 래치는 Active-Low($\\overline{S}, \\overline{R}$), Enable SR 래치는 Active-High($E, S, R$) 입력 기준이다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 기본 2-NAND 래치(Enable 없음)와 4-NAND Enable 래치는 <b>입력 극성과 게이트 차단 조건</b>이 다릅니다. NAND 게이트는 입력 중 하나라도 0이면 출력이 무조건 1이 된다는 성질 하나로 두 문장을 모두 판정할 수 있습니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> 기본 2-NAND 래치는 $Q = \\overline{\\overline{S}\\cdot Q'}$, $Q' = \\overline{\\overline{R}\\cdot Q}$로 교차 연결됩니다. $\\overline{S}=0, \\overline{R}=0$을 넣으면 반대편 출력값과 무관하게 두 NAND 출력이 모두 $1$이 되므로 $Q=1, Q'=1$이 되어 $Q'=\\overline{Q}$ 상보 조건이 깨지는 부정(Invalid) 상태가 됩니다.</li>
    <li><b>(b) 판정 — X (거짓):</b> 4-NAND Enable SR 래치의 앞단 게이트는 $\\overline{S}_{\\text{int}}=\\overline{S\\cdot E}$, $\\overline{R}_{\\text{int}}=\\overline{R\\cdot E}$입니다. $E=0$이면 $S, R$이 어떤 값이든 앞단 두 출력이 모두 $1$이 되어 뒷단 기본 래치에 $(1, 1)$을 넣으므로, 출력 $Q$는 바뀌지 않고 <b>이전 상태 $Q(t-1)$을 유지(Hold)</b>합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) O 2점, (b) X 1점 + “$E=0$이면 이전 값 유지(또는 $E=1$이어야 Set)” 수정 1점. 기본 래치의 금지 입력 $(0,0)$과 Enable 래치의 금지 입력 $(E=1, S=R=1)$을 혼동하지 않도록 주의하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — $E=0$이면 $S, R$과 무관하게 이전 출력 $Q(t-1)$을 <b>유지</b>한다. ($Q=1$로 Set되려면 $E=1$이어야 한다.)</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험06_파이널정리노트.html#t-sr">실험 6 파이널정리노트 · 1. SR 래치 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (E=0이면 입력 무시하고 유지)</p>
  <p>기본 2-NAND에서 $\\overline{S}=\\overline{R}=0$이면 $Q=Q'=1$로 상보 관계가 깨집니다. Enable SR 래치에서 $E=0$은 문이 닫힌 상태이므로 이전 값을 유지합니다.</p>
</div>
""",
    },
    {
        "id": "q02",
        "number": "2",
        "part": "Part I · O / X 판별",
        "lab": 8,
        "points": 4,
        "kind": "O/X",
        "difficulty": 1,
        "section": "Part I · 실험 8 (4점)",
        "title": "비동기 카운터 전파지연과 최소 출력핀 수",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-decode", "실험 8 파이널정리노트 · 2. 출력핀 수 함정"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> 비동기식(리플) 카운터는 앞 단 플립플롭의 출력이 다음 단의 클록으로 연결되므로 각 단의 전파지연($t_{pd}$)이 누적되어, 상태 전이 순간에 짧은 가짜 상태(글리치)가 발생할 수 있다.</p>"
                "<p><b>(b)</b> 0부터 5까지 순환하는 6진(MOD-6) 카운터를 구성할 때 필요한 최소 출력 핀(플립플롭) 개수는 2개이다.</p>"
            ),
            "conditions": (
                "<p>카운터의 각 상태는 이진 출력 핀 조합으로 서로 구분되어야 한다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 비동기 카운터의 본질은 <b>직렬 클록(리플 지연 누적)</b>이고, $N$진 카운터의 최소 비트 수는 부등식 $2^k \\ge N$으로 바로 결정됩니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> 앞 단 출력이 바뀐 뒤에야 다음 단이 반응하므로, 예를 들어 <code>011 → 100</code> 전이 시 하위 비트부터 순차적으로 뒤집히면서 <code>010</code>·<code>000</code> 같은 원치 않는 중간 상태(글리치)가 잠깐 나타납니다.</li>
    <li><b>(b) 판정 — X (거짓):</b> 출력 핀 2개로는 최대 $2^2 = 4$가지 상태(<code>00~11</code>)만 구분할 수 있어 6개 상태를 표현할 수 없습니다. $2^k \\ge 6$을 만족하는 최소 정수는 $k = 3$($2^3 = 8 \\ge 6$)이므로 최소 <b>3개</b>가 필요합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> “5진·6진·7진·8진”은 모두 $2^2=4 < N \\le 8=2^3$ 구간이므로 최소 출력핀 수가 <b>3개</b>입니다. 기출의 ‘5진 카운터 → 3개’를 그대로 외우기보다 $2^k \\ge N$ 부등식으로 검산하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — $2^2=4 < 6 \\le 2^3=8$이므로 6진 카운터의 최소 출력 핀(플립플롭) 개수는 <b>3개</b>이다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-decode">실험 8 파이널정리노트 · 2. 출력핀 수 함정 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (6진 카운터 최소 출력핀은 3개)</p>
  <p>리플 카운터는 전파지연이 누적되어 전이 중 가짜 상태가 생깁니다. 상태 $N$개를 구분하려면 $2^k \\ge N$을 만족하는 최소 $k$가 필요해 6진은 $k=3$입니다.</p>
</div>
""",
    },
    {
        "id": "q03",
        "number": "3",
        "part": "Part I · O / X 판별",
        "lab": 10,
        "points": 4,
        "kind": "O/X",
        "difficulty": 1,
        "section": "Part I · 실험 10 (4점)",
        "title": "7404+7405 이중 반전과 DAC 저항 네트워크 비교",
        "note_link": ("../파이널정리노트/실험10_파이널정리노트.html#t-network", "실험 10 파이널정리노트 · 2. 가중 저항 vs R-2R"),
        "html": {
            "original": (
                "<p>다음 두 문장의 참(O)·거짓(X)을 각각 판별하고, <b>거짓(X)인 문장은 바르게 고쳐 쓰시오.</b> (각 2점)</p>"
                "<p><b>(a)</b> 실험 10의 4비트 DAC에서 7490 출력 뒤에 인버터(7404)와 오픈 드레인 인버터(7405+풀업 저항)를 직렬로 두는 것은, 7405의 오픈 드레인 스위치 특성을 활용하면서 두 번의 반전으로 원래 논리값을 유지하기 위함이다.</p>"
                "<p><b>(b)</b> 가중 저항(Weighted Resistor) 방식 DAC는 R-2R 래더(Ladder) 방식보다 비트 수가 늘어나도 저항값의 종류가 $R, 2R$ 두 가지로 고정되어 고정밀 대비트 구현에 유리하다.</p>"
            ),
            "conditions": (
                "<p>실험 10의 7490 → 7404 → 7405(1.5 kΩ 풀업) → 가중 저항 파이프라인 및 DAC 저항 네트워크 이론 기준이다.</p>"
            ),
            "ask": (
                "<p>(a), (b) 각각의 O/X 판정 및 거짓 문장의 수정 내용</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 7404+7405는 <b>이중 NOT = 원래 논리 유지 + 깔끔한 풀업/GND 스위치</b>이고, 저항 종류가 $R, 2R$ 두 개뿐인 방식은 <b>R-2R 래더</b>입니다.</p>
  <ol class="steps">
    <li><b>(a) 판정 — O (참):</b> 7490의 토템폴 출력은 High 전압이 흔들릴 수 있어 정확한 아날로그 가중 전류를 만들기 어렵습니다. 7405(오픈 드레인 인버터)+풀업 저항으로 0V(GND)/+5V 스위칭을 깔끔히 만들고, 앞단 7404가 반전을 한 번 더 상쇄해 원래 비트를 그대로 유지합니다($\\overline{\\overline{x}}=x$).</li>
    <li><b>(b) 판정 — X (거짓):</b> 주어가 반대로 바뀌었습니다. <b>R-2R 래더 방식</b>이 $R, 2R$ 두 종류의 저항만 써서 비트 수가 늘어도 정밀 매칭에 유리합니다. 반면 가중 저항 방식은 비트 수 $n$이 증가하면 저항비가 $1 : 2^{n-1}$로 기하급수적으로 커져(예: 8비트면 128배) 정밀 구현과 고속 동작에 불리합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> “저항 개수가 적은 것 = 가중 저항”, “저항값 종류가 2개($R, 2R$)로 고정된 것 = R-2R 래더”를 반대로 외우는 실수가 가장 잦습니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a) O</b> &nbsp;|&nbsp; <b>(b) X</b> — 저항값이 $R, 2R$ 두 가지로 고정되어 고정밀 대비트 구현에 유리한 것은 <b>R-2R 래더 방식</b>이다. (가중 저항 방식은 비트 증가 시 저항비가 $2^{n-1}$배로 커져 불리하다.)</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험10_파이널정리노트.html#t-network">실험 10 파이널정리노트 · 2. 가중 저항 vs R-2R 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">(a) O · (b) X (R, 2R 2종류 고정은 R-2R 래더의 장점)</p>
  <p>7404+7405는 이중 반전으로 논리를 지키며 오픈 드레인 스위칭을 얻습니다. 가중 저항은 구조가 단순하지만 저항비가 $2^{n-1}$배로 벌어집니다.</p>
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
        "lab": 6,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 6 (5점)",
        "title": "74HC76 비동기 제어 핀(PR′, CLR′)과 T F/F 구성",
        "note_link": ("../파이널정리노트/실험06_파이널정리노트.html#t-jk-t", "실험 6 파이널정리노트 · 4. 74HC76과 T F/F"),
        "html": {
            "original": (
                "<p>하강 엣지 트리거 JK Flip-Flop인 <b>74HC76</b>에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> 클록($CLK$) 및 $J, K$ 입력과 무관하게 출력 $Q$를 즉시 $1$로 강제(Preset)하려면 $\\overline{PR} =$ [ ① ], $\\overline{CLR} =$ [ ② ]로 설정한다. (2점)</p>"
                "<p><b>(2)</b> 평소 클록 하강 엣지에 맞춰 $J, K$ 입력대로 정상 동작시키려면 $\\overline{PR}, \\overline{CLR}$ 두 핀은 모두 [ ③ ](HIGH / LOW 중 택 1)에 연결해 두어야 한다. (1점)</p>"
                "<p><b>(3)</b> 74HC76으로 <b>T Flip-Flop</b>을 만드는 연결 방법과, $T=0$ 및 $T=1$일 때의 클록 하강 엣지 동작을 각각 쓰시오. (2점)</p>"
            ),
            "conditions": (
                "<p>74HC76의 $\\overline{PR}$(Preset), $\\overline{CLR}$(Clear)은 모두 Active-Low 비동기 입력이다.</p>"
            ),
            "ask": (
                "<p>①, ②, ③의 값과 (3) T F/F 연결 방법 및 동작 설명</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 74HC76의 $\\overline{PR}$·$\\overline{CLR}$은 버블(바)이 붙은 <b>Active-Low 비동기 최우선 입력</b>입니다. 0을 넣은 쪽이 클록을 무시하고 즉시 작동하며, 둘 다 1로 꺼 두어야 $J, K$가 작동합니다.</p>
  <ol class="steps">
    <li><b>비동기 강제 Set (Preset):</b> $Q=1$로 강제하려면 $\\overline{PR}$만 활성화(<code>0</code>)하고 $\\overline{CLR}$은 비활성(<code>1</code>)으로 둡니다. (둘 다 0이면 $Q=Q'=1$ 금지 상태)</li>
    <li><b>정상 동기 동작:</b> $\\overline{PR}=1, \\overline{CLR}=1$(모두 <b>HIGH</b>)일 때만 비동기 강제가 풀려 하강 엣지에서 $J, K$ 진리표가 적용됩니다.</li>
    <li><b>JK → T F/F 변환:</b> $J$와 $K$ 핀을 하나로 묶어 공통 입력 $T$로 연결합니다($J=K=T$). 그러면 $T=0$일 때 $(J,K)=(0,0)$ → <b>이전 상태 유지(Hold)</b>, $T=1$일 때 $(J,K)=(1,1)$ → 하강 엣지마다 <b>출력 반전(Toggle, $Q(t)=\\overline{Q(t-1)}$)</b>으로 동작합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (1) ①=0(LOW), ②=1(HIGH) 각 1점 / (2) ③=HIGH(1) 1점 / (3) $J=K=T$ 묶기 1점 + $T=0$ 유지·$T=1$ 반전(Toggle) 1점. Active-Low 극성을 거꾸로 써서 “정상 동작 시 LOW”라고 적는 실수에 주의하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>0</code> (LOW), <b>②</b> <code>1</code> (HIGH), <b>③</b> <code>HIGH</code> (1)<br>
    <b>(3)</b> $J$와 $K$를 하나로 묶어 $T$ 입력으로 연결한다($J=K=T$). 클록 하강 엣지에서 $T=0$이면 출력 <b>유지</b>, $T=1$이면 출력 <b>반전(Toggle)</b>한다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험06_파이널정리노트.html#t-jk-t">실험 6 파이널정리노트 · 4. 74HC76과 T F/F 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">① 0 · ② 1 · ③ HIGH · J=K=T (T=0 유지, T=1 반전)</p>
  <p>Active-Low이므로 0이 작동, 1이 비활성입니다. JK를 묶으면 (0,0) 유지와 (1,1) 토글만 남아 T F/F가 됩니다.</p>
</div>
""",
    },
    {
        "id": "q05",
        "number": "5",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 7,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 7 (5점)",
        "title": "시프트 레지스터 칩 개수 계산과 SIPO/PISO 비교",
        "note_link": ("../파이널정리노트/실험07_파이널정리노트.html#t-register", "실험 7 파이널정리노트 · 1. 레지스터와 칩 수"),
        "html": {
            "original": (
                "<p>시프트 레지스터(Shift Register)의 구성과 직렬·병렬 변환에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> <b>8비트</b> Shift-Right Register를 74HC76 IC(1칩당 JK F/F 2개 내장)로 구현하려면, JK Flip-Flop은 최소 [ ① ]개, 74HC76 칩은 최소 [ ② ]개가 필요하다. (2점)</p>"
                "<p><b>(2)</b> 직렬로 한 비트씩 입력된 데이터를 $N$클록 동안 모두 저장한 뒤 각 단의 출력에서 한꺼번에 병렬로 읽는 변환기를 [ ③ ] 변환기라 한다. (1점)</p>"
                "<p><b>(3)</b> (2)의 반대 방향 변환기(PISO)가 데이터를 입·출력하는 방식을 한 문장으로 설명하시오. (2점)</p>"
            ),
            "conditions": (
                "<p>플립플롭 1개는 1비트 정보를 저장하며, 74HC76은 듀얼(Dual) JK Flip-Flop IC이다.</p>"
            ),
            "ask": (
                "<p>①, ②, ③의 값과 (3) PISO 동작 설명</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> <b>“1비트 = 플립플롭 1개, 74HC76 1칩 = 플립플롭 2개”</b> 공식과 SIPO/PISO 약어(Serial/Parallel + In/Out)를 정확히 구분하는 문항입니다.</p>
  <ol class="steps">
    <li><b>개수 계산:</b> 8비트를 저장·이동하려면 플립플롭이 $1\\text{ bit/FF} \\times 8 = \\mathbf{8\\text{개}}$ 필요합니다. 74HC76은 칩 하나에 JK F/F가 2개 들어 있으므로 필요한 칩 수는 $\\lceil 8 / 2 \\rceil = \\mathbf{4\\text{개}}$입니다.</li>
    <li><b>SIPO (직렬-병렬):</b> 직렬 입력(Serial-In)으로 한 비트씩 채운 뒤 병렬 출력(Parallel-Out)으로 모든 단의 값을 동시에 꺼냅니다.</li>
    <li><b>PISO (병렬-직렬):</b> 반대로 여러 비트의 정보를 각 플립플롭 단에 <b>병렬로 동시에 적재(Load)</b>한 뒤, 클록 펄스에 맞춰 한 비트씩 <b>직렬로 순차 출력</b>합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> “F/F 개수”와 “7476/74HC76 IC 칩 개수”를 뒤바꿔 적는 실수가 기출 최다 오답입니다. 질문이 <b>F/F 수</b>인지 <b>칩 수</b>인지 꼭 나눠서 확인하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>8</code>개, <b>②</b> <code>4</code>개, <b>③</b> <code>직렬-병렬 (SIPO)</code><br>
    <b>(3)</b> <b>병렬-직렬(PISO)</b> 변환기는 여러 비트의 데이터를 각 단에 동시에 병렬로 입력(저장)한 뒤, 클록에 따라 한 비트씩 차례로 직렬 출력한다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험07_파이널정리노트.html#t-register">실험 7 파이널정리노트 · 1. 레지스터와 칩 수 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">① 8개(FF) · ② 4개(74HC76) · ③ 직렬-병렬(SIPO)</p>
  <p>N비트 = FF N개 = 74HC76 ⌈N/2⌉개입니다. SIPO는 한 비트씩 모아 동시에 읽고, PISO는 동시에 실어 한 비트씩 내보냅니다.</p>
</div>
""",
    },
    {
        "id": "q06",
        "number": "6",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 8,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 8 (5점)",
        "title": "7490(74HC90) BCD 카운터 내부 구성과 점퍼·리셋",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-7490", "실험 8 파이널정리노트 · 3. 7490 BCD 카운터"),
        "html": {
            "original": (
                "<p><b>7490(74HC90)</b> IC를 0부터 9까지 세는 10진(BCD) 카운터로 구성하려 한다.</p>"
                "<p><b>(1)</b> 7490 내부는 독립된 [ ① ]진 카운터($Q_A$)와 [ ② ]진 카운터($Q_B, Q_C, Q_D$)로 나뉘어 있다. (1점)</p>"
                "<p><b>(2)</b> 이를 10진 BCD 카운터로 동작시키려면 외부 클록을 [ ③ ](14번 핀)에 인가하고, 출력 [ ④ ](12번 핀)을 입력 [ ⑤ ](1번 핀)에 점퍼로 연결해야 한다. (2점)</p>"
                "<p><b>(3)</b> 정상 카운트(0~9) 동안 리셋 핀 $R_{0(1)}, R_{0(2)}, R_{9(1)}, R_{9(2)}$는 어떻게 연결해야 하며, 만약 $R_{0(1)}=R_{0(2)}=1$을 동시에 인가하면($R_9$ 쌍은 0) 출력 $Q_D Q_C Q_B Q_A$는 어떻게 되는지 쓰시오. (2점)</p>"
            ),
            "conditions": (
                "<p>7490의 $R_{0(1)}, R_{0(2)}$(2·3번 핀)과 $R_{9(1)}, R_{9(2)}$(6·7번 핀)은 내부 AND 게이트로 묶인 Active-High 비동기 리셋 입력이다.</p>"
            ),
            "ask": (
                "<p>①~⑤의 빈칸 값과 (3) 리셋 핀 처리 및 강제 리셋 결과</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 7490은 칩 안에서 <b>MOD-2(1비트)와 MOD-5(3비트)가 끊어져</b> 있습니다. 외부 점퍼 한 가닥으로 $2 \\times 5 = 10$을 이어 주어야 비로소 0~9 BCD 카운터가 됩니다.</p>
  <ol class="steps">
    <li><b>내부 분할 구조:</b> $Q_A$ 단은 <b>2진(MOD-2)</b>, $Q_B Q_C Q_D$ 단은 <b>5진(MOD-5)</b> 카운터입니다.</li>
    <li><b>BCD 점퍼 연결:</b> 외부 클록을 <b>CKA(14번)</b>에 넣고, 첫 단 출력 <b>$Q_A$(12번)</b>를 뒤 단 클록 입력 <b>CKB(1번)</b>에 점퍼 연결하면 하강 엣지마다 <code>0000</code>(0) → <code>1001</code>(9) → <code>0000</code>(0)으로 순환합니다. (반대로 외부 클록을 CKB에 넣고 $Q_D \\to CKA$로 이으면 대칭 분주인 Bi-quinary 5×2 모드가 됨)</li>
    <li><b>리셋 핀 동작:</b> 정상 카운트하려면 $R_0$ 쌍과 $R_9$ 쌍이 작동하지 않도록 모두 <b>LOW(GND, 0)</b>에 연결합니다. $R_{0(1)}=R_{0(2)}=1$이 되면 클록과 무관하게 출력 $Q_D Q_C Q_B Q_A$가 즉시 <b><code>0000</code>(0)</b>으로 고정됩니다. (참고: $R_{9(1)}=R_{9(2)}=1$이면 <code>1001</code>(9)로 고정)</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> 7490은 전원 핀도 비표준(5번 VCC, 10번 GND)이고 리셋 핀이 <b>Active-High</b>라는 점이 74HC76(Active-Low)과 반대입니다. “정상 카운트 시 리셋 핀 = GND(0)”를 꼭 구분하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>2</code>, <b>②</b> <code>5</code>, <b>③</b> <code>CKA</code>(CLKA), <b>④</b> <code>QA</code>, <b>⑤</b> <code>CKB</code>(CLKB)<br>
    <b>(3)</b> 정상 카운트 시 네 리셋 핀은 모두 <b>GND(LOW, 0)</b>에 연결한다(최소 각 쌍 중 하나 이상 LOW). $R_{0(1)}=R_{0(2)}=1$이면 클록과 무관하게 출력이 <b><code>0000</code>(0)으로 비동기 리셋</b>된다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-7490">실험 8 파이널정리노트 · 3. 7490 BCD 카운터 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">① 2 · ② 5 · ③ CKA · ④ QA · ⑤ CKB · 정상 시 R0/R9=GND</p>
  <p>14(CKA)로 클록을 넣고 12(QA)→1(CKB)을 점퍼해야 0~9 BCD로 셉니다. R0 쌍이 모두 1이면 0000으로 즉시 초기화됩니다.</p>
</div>
""",
    },
    {
        "id": "q07",
        "number": "7",
        "part": "Part II · 빈칸 · 단답형",
        "lab": 9,
        "points": 5,
        "kind": "빈칸·단답",
        "difficulty": 2,
        "section": "Part II · 실험 9 (5점)",
        "title": "1bit RAM 제어 입력과 74670(16bit RAM) 구조",
        "note_link": ("../파이널정리노트/실험09_파이널정리노트.html#t-74670", "실험 9 파이널정리노트 · 4. 74670 16bit RAM"),
        "html": {
            "original": (
                "<p>실험 9의 1bit RAM과 <b>74670(16bit SRAM)</b>에 대한 아래 물음에 답하시오.</p>"
                "<p><b>(1)</b> 1bit RAM 셀에 데이터 <b><code>0</code>을 쓰기(Write)</b> 위한 제어 입력값은 <code>Selection input</code> = [ ① ], <code>Input</code> = [ ② ], <code>Read/Write</code> = [ ③ ]이다. (단, Read=1, Write=0 기준, 2점)</p>"
                "<p><b>(2)</b> 74670은 [ ④ ]워드 × [ ⑤ ]비트(=16비트) 구조이며, 쓰기 주소선(<code>WA, WB</code>)과 읽기 주소선(<code>RA, RB</code>)이 각각 2비트씩 분리되어 있을 때의 장점과 출력 인에이블 $\\overline{G_R}=1$(HIGH)일 때 데이터 출력 핀의 상태(용어)를 쓰시오. (3점)</p>"
            ),
            "conditions": (
                "<p>74670의 쓰기 인에이블 $\\overline{G_W}$와 읽기 인에이블 $\\overline{G_R}$은 모두 Active-Low이며, 데이터 출력은 3-State(Tri-State) 구조이다.</p>"
            ),
            "ask": (
                "<p>①~⑤의 값, 주소선 분리의 장점, $\\overline{G_R}=1$일 때의 출력 상태</p>"
            ),
        },
        "figures": [],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 1bit RAM은 <b>Selection=1로 선택</b>한 뒤 <b>Write=0</b>으로 데이터를 넣고, 74670은 <b>4×4 듀얼 포트(쓰기·읽기 주소 분리) + 3-State(Hi-Z)</b>가 핵심입니다.</p>
  <ol class="steps">
    <li><b>1bit RAM에 0 쓰기:</b> 셀을 활성화하려면 <code>Selection input = 1</code>, 저장할 데이터는 <code>Input = 0</code>, 쓰기 모드이므로 <code>Read/Write = 0</code>을 인가합니다.</li>
    <li><b>74670 구성:</b> 주소선이 2비트($2^2 = 4$개 주소)이고 데이터 입출력이 4비트($D_1\\sim D_4, Q_1\\sim Q_4$)이므로 <b>4워드 × 4비트 = 16비트</b> SRAM입니다.</li>
    <li><b>주소선 분리 장점 &amp; $\\overline{G_R}=1$ 상태:</b> 쓰기 주소(`WA, WB`)와 읽기 주소(`RA, RB`)가 분리되어 있어 <b>서로 다른 주소에 대한 쓰기와 읽기를 동시에(독립적으로) 수행</b>할 수 있습니다. 또한 $\\overline{G_R}$은 Active-Low이므로 <code>1</code>(HIGH)을 넣으면 출력이 비활성화되어 <b>고임피던스(Hi-Z, High-Impedance)</b> 상태가 됩니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> $\\overline{G_R}=1$일 때 출력이 “0(LOW)”이 아니라 <b>Hi-Z(고임피던스/플로팅)</b>임을 정확히 적어야 합니다. 버스 공유를 위해 출력을 전기적으로 끊어 주는 상태입니다.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>①</b> <code>1</code>, <b>②</b> <code>0</code>, <b>③</b> <code>0</code>, <b>④</b> <code>4</code>, <b>⑤</b> <code>4</code><br>
    <b>장점:</b> 쓰기와 읽기를 서로 다른 주소에 <b>동시에(독립적으로)</b> 수행할 수 있다.<br>
    <b>$\\overline{G_R}=1$ 출력 상태:</b> <b>고임피던스(Hi-Z)</b> 상태</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험09_파이널정리노트.html#t-74670">실험 9 파이널정리노트 · 4. 74670 16bit RAM 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">1bit(0쓰기): 1·0·0 / 74670: 4×4 · 동시 쓰기/읽기 · Hi-Z</p>
  <p>74670은 Active-Low($\\overline{G_W}, \\overline{G_R}$) 제어이며, $\\overline{G_R}=1$이면 0이 아니라 출력이 끊긴 Hi-Z 상태입니다.</p>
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
        "title": "D 래치 vs 하강 엣지 74HC76(PR′·CLR′ 포함) 파형 작도",
        "note_link": ("../파이널정리노트/실험06_파이널정리노트.html#t-edge-map", "실험 6 파이널정리노트 · 3. 레벨 vs 엣지"),
        "html": {
            "original": (
                "<p>오른쪽 그림과 같이 동일한 <code>CLK</code>와 <code>D</code> 입력을 아래 두 소자에 인가하였다.</p>"
                "<p>① <b>D 래치</b>: Enable 입력 $E = \\text{CLK}$ (Active-High 레벨 트리거, 비동기 핀 없음)</p>"
                "<p>② <b>74HC76 F/F</b>: 하강 엣지 트리거 JK F/F에 $J=D, K=\\overline{D}$를 연결하고, 그림의 Active-Low 비동기 입력 $\\overline{PR}, \\overline{CLR}$을 함께 인가</p>"
                "<p><b>(a)</b> 초기 상태 $Q_{\\text{latch}}=0, Q_{\\text{FF}}=0$일 때, 6주기($T_1\\sim T_6$) 동안 $Q_{\\text{latch}}$와 $Q_{\\text{FF}}$의 출력 파형을 격자 위에 그리시오. (9점)</p>"
                "<p><b>(b)</b> 위 파형 결과를 바탕으로 Latch와 Flip-Flop의 동작 기준 차이를 2문장 이내로 서술하시오. (4점)</p>"
            ),
            "conditions": (
                "<p>전파지연은 무시한다. 모든 입력 변화는 클록 엣지와 겹치지 않으며, 74HC76의 $\\overline{PR}, \\overline{CLR}$은 클록보다 최우선으로 적용된다.</p>"
            ),
            "ask": (
                "<p>(a) $Q_{\\text{latch}}, Q_{\\text{FF}}$ 파형 작도 (그림 격자 위) &nbsp; (b) Latch와 Flip-Flop의 차이 서술</p>"
            ),
        },
        "figures": [
            {"key": "q08_wave_problem", "w_mm": 165, "h_mm": 77, "alt": "D 래치와 74HC76 입력 파형 및 출력 작도 격자"},
        ],
        "solution_figure": {"key": "q08_wave_solution", "caption": "정답 파형: 파란선 Q_latch(레벨 투명), 초록선 Q_FF(하강 엣지 + 비동기 PR′·CLR′ 최우선)"},
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> $Q_{\\text{latch}}$는 <b>CLK=1인 동안 투명하게 D를 즉시 추적</b>하고 CLK=0에 유지합니다. 반면 $Q_{\\text{FF}}$는 평소 <b>CLK 하강 엣지(점선) 순간에만 D를 복사</b>하지만, $\\overline{PR}=0$ 또는 $\\overline{CLR}=0$이 들어오면 클록과 무관하게 그 즉시 $1$ 또는 $0$으로 꺾입니다.</p>
  {{SOLUTION_FIGURE}}
  <ol class="steps">
    <li><b>$T_1$ 구간:</b> CLK=1 중간에 $D$가 0→1로 올라가면, $Q_{\\text{latch}}$는 <b>그 즉시 1로 상승</b>하지만 $Q_{\\text{FF}}$는 0을 버티다 <b>첫 하강 엣지</b>에서 1로 올라갑니다.</li>
    <li><b>$T_2$ 구간:</b> CLK=1 중간에 $D$가 1→0으로 내려가면, $Q_{\\text{latch}}$는 즉시 0으로 내려가고 $Q_{\\text{FF}}$는 두 번째 하강 엣지에서 0이 됩니다.</li>
    <li><b>$T_3 \\to T_4$ 구간:</b> $T_3$의 CLK=1 중간에 $D=1$이 되어 $Q_{\\text{latch}}$가 즉시 1, 세 번째 하강 엣지에서 $Q_{\\text{FF}}=1$이 됩니다. 이어서 CLK=0 구간 중간에 $D$가 0으로 떨어져도 두 소자 모두 <b>1을 유지</b>합니다. $T_4$가 시작되어 CLK=1이 되자마자 $Q_{\\text{latch}}$는 0으로 떨어지고, $Q_{\\text{FF}}$는 네 번째 하강 엣지에서 0이 됩니다.</li>
    <li><b>$T_5$ 구간 ($\\overline{PR}=0$ 펄스):</b> $D=0$이지만 CLK=1 후반에 $\\overline{PR}=0$이 인가되므로 $Q_{\\text{FF}}$가 클록과 무관하게 <b>즉시 1로 솟구칩니다</b>. 직후 다섯 번째 하강 엣지에서는 $\\overline{PR}=1$로 복귀했고 $D=0$이므로 $Q_{\\text{FF}}$는 다시 0으로 내려옵니다. ($Q_{\\text{latch}}$는 계속 0)</li>
    <li><b>$T_6$ 구간 ($\\overline{CLR}=0$ 펄스):</b> $D=1$이므로 $T_6$ 시작 시 $Q_{\\text{latch}}=1$, 여섯 번째 하강 엣지에서 $Q_{\\text{FF}}=1$이 됩니다. 그러나 마지막 구간에서 $\\overline{CLR}=0$이 인가되자마자 $Q_{\\text{FF}}$는 <b>즉시 0으로 리셋</b>됩니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) $Q_{\\text{latch}}$ 투명·유지 4점, $Q_{\\text{FF}}$ 하강 엣지 3점, $T_5$ $\\overline{PR}=0$ 즉시 상승 + 하강 엣지 복귀 1점, $T_6$ $\\overline{CLR}=0$ 즉시 하강 1점. (b) 레벨 트리거(Enable 구간 전체 반영, 비동기) vs 엣지 트리거(클록 전이 순간만 반영, 동기) 키워드 포함 시 4점.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 위 정답 파형 참조 — $Q_{\\text{latch}}$: $T_1$ 중반↑, $T_2$ 중반↓, $T_3$ 중반↑, $T_4$ 시작↓, $T_6$ 시작↑ / $Q_{\\text{FF}}$: 엣지1↑, 엣지2↓, 엣지3↑, 엣지4↓, $T_5$ 중반($\\overline{PR}=0$)↑ → 엣지5↓, 엣지6↑ → $T_6$ 말($\\overline{CLR}=0$)↓.<br>
    <b>(b)</b> <b>Latch</b>는 Enable(클록) 신호가 활성 레벨을 유지하는 동안 입력 변화가 출력에 즉시 반영되는 레벨 트리거(비동기적) 기억소자이고, <b>Flip-Flop</b>은 클록의 특정 엣지(상승 또는 하강) 순간에만 입력이 출력에 반영되는 엣지 트리거(동기식) 기억소자이다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험06_파이널정리노트.html#t-edge-map">실험 6 파이널정리노트 · 3. 레벨 vs 엣지 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">래치 = CLK=1 투명 추적 / 74HC76 = 하강 엣지 + PR′·CLR′ 최우선</p>
  <p>T5의 PR′=0에서 FF만 즉시 1로 튀었다가 하강 엣지(D=0)에서 0으로 돌아오고, T6 말 CLR′=0에서 FF만 즉시 0으로 떨어지는 지점이 핵심 변별 포인트입니다.</p>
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
        "title": "4비트 JK Shift-Right 레지스터 상태 추적과 첫 단 인버터",
        "note_link": ("../파이널정리노트/실험07_파이널정리노트.html#t-jk-shift", "실험 7 파이널정리노트 · 3. JK 시프트 레지스터"),
        "html": {
            "original": (
                "<p>오른쪽 회로는 74HC76(하강 엣지 JK F/F) 4개로 구성한 4비트 <b>Shift-Right Register</b>이다.</p>"
                "<p><b>(a)</b> 초기 저장값이 $Q_3 Q_2 Q_1 Q_0 = 0101$이고, 1~5번째 클록 하강 엣지 직전의 <code>Data In</code> 입력이 순서대로 <code>1, 1, 0, 1, 0</code>일 때, 각 클록 직후의 상태 표를 완성하시오. (8점)</p>"
                "<p><b>(b)</b> 첫 번째 단($FF_3$)에 인버터를 달아 $J_3=\\text{Data In}$, $K_3=\\overline{\\text{Data In}}$으로 연결하는 이유를 JK F/F 진리표로 설명하고, 2~4번째 단에는 왜 별도의 인버터가 필요 없는지 쓰시오. (5점)</p>"
            ),
            "conditions": (
                "<p>모든 플립플롭은 동일 <code>CLK</code>를 공유하며 $\\overline{PR}=\\overline{CLR}=1$ 고정이다.</p>"
            ),
            "ask": (
                "<p>(a) 아래 상태 추적표를 채우고, (b) 인버터 필요 여부 이유를 서술하시오.</p>"
                '<div class="table-wrap work-table"><table>'
                "<thead><tr><th>클록(하강 엣지)</th><th>Data In</th><th>$Q_3$</th><th>$Q_2$</th><th>$Q_1$</th><th>$Q_0$</th></tr></thead>"
                "<tbody>"
                "<tr><td>초기 상태</td><td>—</td><td>0</td><td>1</td><td>0</td><td>1</td></tr>"
                "<tr><td>1st CLK</td><td>1</td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>2nd CLK</td><td>1</td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>3rd CLK</td><td>0</td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>4th CLK</td><td>1</td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>5th CLK</td><td>0</td><td></td><td></td><td></td><td></td></tr>"
                "</tbody></table></div>"
            ),
        },
        "figures": [
            {"key": "q09_shift_circuit", "w_mm": 156, "h_mm": 47, "alt": "74HC76 4비트 Shift-Right 레지스터 회로도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 공통 클록 하강 엣지 순간에 모든 단은 <b>“변하기 직전의 앞 단 값”</b>을 동시에 오른쪽으로 한 칸 복사합니다. 즉 $Q_3^{\\text{next}} = D_{\\text{in}}$, $Q_2^{\\text{next}} = Q_3$, $Q_1^{\\text{next}} = Q_2$, $Q_0^{\\text{next}} = Q_1$이며 맨 오른쪽 $Q_0$는 밀려 나갑니다.</p>
  <div class="table-card"><table>
    <thead><tr><th>클록</th><th>Data In</th><th>$Q_3$</th><th>$Q_2$</th><th>$Q_1$</th><th>$Q_0$</th><th>이동 요약</th></tr></thead>
    <tbody>
      <tr><td>초기</td><td>—</td><td>0</td><td>1</td><td>0</td><td>1</td><td><code>0101</code></td></tr>
      <tr><td>1st CLK</td><td>1</td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td>1 진입, 끝 1 탈락 → <code>1010</code></td></tr>
      <tr><td>2nd CLK</td><td>1</td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td>1 진입, 끝 0 탈락 → <code>1101</code></td></tr>
      <tr><td>3rd CLK</td><td>0</td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td><b>0</b></td><td>0 진입, 끝 1 탈락 → <code>0110</code></td></tr>
      <tr><td>4th CLK</td><td>1</td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>1</b></td><td>1 진입, 끝 0 탈락 → <code>1011</code></td></tr>
      <tr><td>5th CLK</td><td>0</td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td>0 진입, 끝 1 탈락 → <code>0101</code></td></tr>
    </tbody>
  </table></div>
  <ol class="steps">
    <li><b>첫 단에 인버터를 다는 이유:</b> 시프트 레지스터는 입력 비트를 그대로 복사(D F/F처럼 동작)해야 합니다. JK F/F에서 $J=D, K=\\overline{D}$로 보수 입력을 주면 $D=1$일 때 $(J,K)=(1,0)$ <b>Set($Q=1$)</b>, $D=0$일 때 $(J,K)=(0,1)$ <b>Reset($Q=0$)</b> 두 상태만 사용되어 유지(0,0)와 토글(1,1)을 원천 차단하고 입력을 정확히 복사합니다.</li>
    <li><b>2~4번째 단에 인버터가 필요 없는 이유:</b> 앞 단 플립플롭이 이미 상보 출력 <b>$Q$와 $Q'$를 동시에 제공</b>하므로, $Q_k \\to J_{k-1}$ 및 $Q'_k \\to K_{k-1}$로 직결하기만 하면 추가 인버터 없이 자동으로 보수 입력($K = \\overline{J}$)이 완성됩니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> (a) 5개 행 각 1.6점(또는 행당 부분점수), 같은 클록 안에서 방금 바뀐 $Q_3$를 $Q_2$로 또 넘기는 연쇄 오류에 주의! (b) $(1,0)$ Set / $(0,1)$ Reset 복사 원리 3점 + 앞 단 $Q, Q'$ 상보 출력 활용 2점.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 1st: <code>1010</code> → 2nd: <code>1101</code> → 3rd: <code>0110</code> → 4th: <code>1011</code> → 5th: <code>0101</code><br>
    <b>(b)</b> $J=D, K=\\overline{D}$로 묶어 $(1,0)$ Set·$(0,1)$ Reset만 사용해 입력을 그대로 복사(D F/F화)하기 위함이며, 2~4번째 단은 앞 단의 상보 출력 $Q, Q'$를 바로 $J, K$에 연결하면 되므로 별도 인버터가 필요 없다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험07_파이널정리노트.html#t-jk-shift">실험 7 파이널정리노트 · 3. JK 시프트 레지스터 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">1010 → 1101 → 0110 → 1011 → 0101 · 첫 단만 인버터(뒤 단은 Q, Q′ 직결)</p>
  <p>한 클록에 한 칸씩만 오른쪽으로 이동하며, 모든 단은 같은 엣지 직전의 앞 단 값을 읽습니다.</p>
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
        "title": "2단 비동기 카운터 파형과 7447+FND507(정정 핀맵) 출력",
        "note_link": ("../파이널정리노트/실험08_파이널정리노트.html#t-7447-fnd", "실험 8 파이널정리노트 · 4. 7447 + FND + 330Ω"),
        "html": {
            "original": (
                "<p><b>(a)</b> 오른쪽 회로는 74HC76(하강 엣지, $J=K=\\overline{PR}=\\overline{CLR}=1$) 2단 비동기 카운터이다. 초기 상태 $Q_B Q_A = 00$에서 6번의 <code>CLK</code> 하강 엣지 동안 $Q_A, Q_B$ 파형을 격자에 그리고, 이 회로의 진수(몇 진 카운터)와 $Q_A, Q_B$의 주파수 분주비($f_{\\text{clk}}$ 대비)를 구하시오. (6점)</p>"
                "<p><b>(b)</b> 실험 8의 <b>7447 + Common Anode FND507</b>(정정 공지 핀맵 기준)에 BCD 입력 $DCBA = 0110_2$(숫자 6, 7447 데이터시트 기준)을 인가할 때 아래 표의 7447 출력(H/L)과 점등(ON/OFF)을 채우고, 각 세그먼트 선에 <b>330 Ω 저항 7개</b>를 외장 직렬 연결하는 이유를 쓰시오. (8점)</p>"
            ),
            "conditions": (
                "<p>7447의 제어 핀 $\\overline{LT}$, $\\overline{BI}$, $\\overline{RBI}$는 모두 HIGH이며, FND507의 3·8번 핀은 $+5\\text{ V}$(Common Anode)에 연결되어 있다.</p>"
            ),
            "ask": (
                "<p>(a) $Q_A, Q_B$ 파형·진수·분주비 &nbsp; (b) 아래 표 완성 및 330 Ω 저항 역할</p>"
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
            {"key": "q10_ripple_problem", "w_mm": 158, "h_mm": 68, "alt": "2단 비동기 카운터 회로도와 파형 격자 및 FND507 배치"},
        ],
        "solution_figure": {"key": "q10_ripple_solution", "caption": "정답: 2단 리플 카운터 파형(QA=f/2, QB=f/4) 및 7447 숫자 6 점등(c·d·e·f·g ON, a·b OFF)"},
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> (a) 하강 엣지 리플 카운터에서 $Q_A$는 <code>CLK</code> 하강마다 반전하고, $Q_B$는 <b>$Q_A$가 1→0으로 떨어질 때만</b> 반전합니다. (b) 7447은 <b>Active-Low(켜짐=L, 꺼짐=H)</b>이며, 7447 데이터시트 기준 숫자 6은 <b>윗변 <code>a</code>가 꺼집니다</b>!</p>
  {{SOLUTION_FIGURE}}
  <ol class="steps">
    <li><b>2단 비동기 카운터 파형 &amp; 분주비:</b> 초기 $(Q_B, Q_A)=(0,0)$에서 <code>CLK</code> 하강 엣지 1~6번을 지날 때마다 <code>01 → 10 → 11 → 00 → 01 → 10</code>으로 4개 상태가 순환하므로 <b>4진(MOD-4) 업 카운터</b>입니다. $Q_A$는 주기가 2배($f(Q_A) = f_{\\text{clk}}/2$), $Q_B$는 주기가 4배($f(Q_B) = f_{\\text{clk}}/4$)가 됩니다.</li>
    <li><b>7447 숫자 6(<code>0110</code>) 출력 판정:</b> 7447은 Common Anode FND를 구동하므로 켜질 세그먼트만 <code>L(0V)</code>로 당겨 전류를 흘립니다. 7447의 숫자 6은 꼬리가 없는 형태라 <b><code>c, d, e, f, g</code> 5개만 L(ON)</b>이고 <b><code>a, b</code> 2개는 H(OFF)</b>입니다. (정정 공지 기준 7447 10번 d→FND 2번, 9번 e→FND 1번, VCC→FND 3·8번)</li>
    <li><b>330 Ω 외장 저항 7개의 이유:</b> FND507 내부 각 세그먼트는 전류 제한 저항이 없는 일반 LED입니다. 7447 출력이 L(0V)일 때 $+5\\text{ V} \\to \\text{LED} \\to 7447\\text{(L)} \\to \\text{GND}$ 경로에 과전류가 흘러 LED나 7447이 타는 것을 막기 위해 각 세그먼트 선마다 330 Ω 직렬 저항을 연결합니다.</li>
  </ol>
  <div class="table-card"><table>
    <thead><tr><th>세그먼트</th><th>a (13→7)</th><th>b (12→6)</th><th>c (11→4)</th><th>d (10→2)</th><th>e (9→1)</th><th>f (15→9)</th><th>g (14→10)</th></tr></thead>
    <tbody>
      <tr><td>7447 출력</td><td><b>H</b></td><td><b>H</b></td><td><b>L</b></td><td><b>L</b></td><td><b>L</b></td><td><b>L</b></td><td><b>L</b></td></tr>
      <tr><td>점등</td><td>OFF</td><td>OFF</td><td>ON</td><td>ON</td><td>ON</td><td>ON</td><td>ON</td></tr>
    </tbody>
  </table></div>
  <p><b>채점 기준 · 함정:</b> ① 켜짐을 <code>H</code>로 뒤집어 쓰는 실수(Active-Low 함정), ② 7447 숫자 6에서 <code>a</code>를 켜짐(L)으로 착각하는 실수가 대표 감점 요인입니다. (7447 기준 6은 <code>a</code> OFF, 9는 <code>d</code> OFF)</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> 하강 엣지 1~6: $(Q_B Q_A) = 01 \\to 10 \\to 11 \\to 00 \\to 01 \\to 10$ / <b>4진(MOD-4) 카운터</b> / $f(Q_A)=f_{\\text{clk}}/2$, $f(Q_B)=f_{\\text{clk}}/4$.<br>
    <b>(b)</b> <code>a, b</code>: <b>H (OFF)</b> · <code>c, d, e, f, g</code>: <b>L (ON)</b> / <b>330 Ω 이유:</b> Common Anode FND의 내장 저항 없는 LED 세그먼트에 과전류가 흘러 소자·IC가 손상되는 것을 방지하기 위한 전류 제한 저항이다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험08_파이널정리노트.html#t-7447-fnd">실험 8 파이널정리노트 · 4. 7447 + FND + 330Ω 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">4진(f/2, f/4) · 7447 숫자 6 = c·d·e·f·g만 L(ON), a·b는 H(OFF)</p>
  <p>7447은 Active-Low(켜짐=L)이며 숫자 6은 윗변 a가 꺼집니다. 각 세그먼트 선의 330 Ω 저항은 LED 과전류 보호용입니다.</p>
</div>
""",
    },
    {
        "id": "q11",
        "number": "11",
        "part": "Part III · 표 · 파형 · 분석 · 계산 · 서술",
        "lab": 9,
        "points": 14,
        "kind": "회로·분석",
        "difficulty": 3,
        "section": "Part III · 실험 9 (14점)",
        "title": "2bit RAM(A/B part) 제어 신호표와 74HC03 오픈드레인",
        "note_link": ("../파이널정리노트/실험09_파이널정리노트.html#t-2bit", "실험 9 파이널정리노트 · 2. 2bit RAM & 3. 74HC03"),
        "html": {
            "original": (
                "<p>오른쪽 그림은 실험 9의 <b>2bit RAM(A/B part)</b> 회로이다. 0번(<code>IN0, OE0, OUT0</code>)은 A칸, 1번(<code>IN1, OE1, OUT1</code>)은 B칸을 담당하며, <code>WR1</code>(1 쓰기)·<code>WR0</code>(0 쓰기)은 두 칸이 공용한다.</p>"
                "<p><b>(a)</b> 아래 3가지 동작을 수행하기 위한 6개 제어 입력값을 표에 채우시오. (쓰기 시 쓰지 않는 칸은 값 유지·출력은 쓰는 칸만 1로 활성화, 읽기 시에는 저장값 보호 약속 준수, 8점)</p>"
                "<p><b>(b)</b> ① 출력단의 <b>74HC03(오픈 드레인)</b> 뒤에 <b>10 kΩ 풀업 저항</b>이 반드시 필요한 이유와, ② 쓰기가 끝난 뒤 저장값을 정상 읽기 전에 <b><code>IN</code>을 0(GND)으로 내리는 이유</b>를 각각 설명하시오. (6점)</p>"
            ),
            "conditions": (
                "<p>각 칸의 내부 래치 입력은 $S'_A=\\overline{\\mathrm{IN}_0\\cdot\\mathrm{WR}_1}$, $R'_A=\\overline{\\mathrm{IN}_0\\cdot\\mathrm{WR}_0}$이며 출력은 $\\mathrm{OUT}_0=\\mathrm{OE}_0\\cdot Q_A$이다. (B칸은 첨자 1)</p>"
            ),
            "ask": (
                "<p>(a) 아래 제어 입력표 완성 &nbsp; (b) 풀업 저항 및 <code>IN=0</code> 접지 이유 서술</p>"
                '<div class="table-wrap work-table"><table>'
                "<thead><tr><th>수행 동작</th><th>IN0</th><th>IN1</th><th>WR0</th><th>WR1</th><th>OE0</th><th>OE1</th></tr></thead>"
                "<tbody>"
                "<tr><td>① A part에 0 쓰기 (B 유지, A 확인)</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>② B part에 1 쓰기 (A 유지, B 확인)</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>"
                "<tr><td>③ A·B 저장값 동시 읽기 (WR0=WR1=0)</td><td></td><td></td><td>0</td><td>0</td><td></td><td></td></tr>"
                "</tbody></table></div>"
            ),
        },
        "figures": [
            {"key": "q11_ram2bit_circuit", "w_mm": 156, "h_mm": 60, "alt": "실험 9 2bit RAM (A/B part 및 74HC03 오픈드레인 출력부) 구조도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 2bit RAM 3대 공식만 기억하면 모든 행이 3초 만에 풀립니다. ① <b>어디에 쓸지 = <code>IN</code>(1=열림, 0=잠금)</b>, ② <b>무슨 값을 쓸지 = 공용 <code>WR1=1, WR0=0</code>(1 쓰기) / <code>WR0=1, WR1=0</code>(0 쓰기)</b>, ③ <b>어디를 읽을지 = <code>OE</code>(1=출력, 동시 읽기 가능)</b>.</p>
  <div class="table-card"><table>
    <thead><tr><th>동작</th><th>IN0</th><th>IN1</th><th>WR0</th><th>WR1</th><th>OE0</th><th>OE1</th><th>내부 래치 상태</th></tr></thead>
    <tbody>
      <tr><td>① A에 0 쓰기</td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td>A: $(S',R')=(1,0)\\Rightarrow Q_A=0$ / B: $(1,1)$ 유지</td></tr>
      <tr><td>② B에 1 쓰기</td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td><b>0</b></td><td><b>1</b></td><td>A: $(1,1)$ 유지 / B: $(S',R')=(0,1)\\Rightarrow Q_B=1$</td></tr>
      <tr><td>③ A·B 동시 읽기</td><td><b>0</b></td><td><b>0</b></td><td>0</td><td>0</td><td><b>1</b></td><td><b>1</b></td><td>A·B 모두 $(1,1)$ 유지, $\\mathrm{OUT}_0=Q_A, \\mathrm{OUT}_1=Q_B$</td></tr>
    </tbody>
  </table></div>
  <ol class="steps">
    <li><b>① A에 0 쓰기:</b> A만 쓰기 허용(<code>IN0=1, IN1=0</code>), 0을 쓰므로 <code>WR0=1, WR1=0</code>, A 출력만 확인(<code>OE0=1, OE1=0</code>).</li>
    <li><b>② B에 1 쓰기:</b> B만 쓰기 허용(<code>IN0=0, IN1=1</code>), 1을 쓰므로 <code>WR1=1, WR0=0</code>, B 출력만 확인(<code>OE0=0, OE1=1</code>).</li>
    <li><b>③ A·B 동시 읽기:</b> 두 칸 모두 쓰기 잠금(<code>IN0=0, IN1=0</code>)으로 저장값을 보호한 상태에서 <code>OE0=1, OE1=1</code>로 동시에 읽습니다. (출력선이 <code>OUT0</code>·<code>OUT1</code>으로 분리되어 있어 동시 읽기가 가능함)</li>
    <li><b>(b)-① 74HC03 풀업 저항(10 kΩ) 이유:</b> 74HC03은 출력단에 위쪽(PMOS) 트랜지스터가 없는 <b>오픈 드레인(Open-Drain)</b> 구조라, 스스로 LOW(GND)로 끌어내릴 수는 있지만 HIGH(+5V)를 직접 밀어 올리지 못합니다(플로팅). 따라서 외부 풀업 저항을 +5V에 달아야 출력이 OFF일 때 안정적인 HIGH 전압이 형성됩니다.</li>
    <li><b>(b)-② 쓰기 후 <code>IN=0</code> 접지 이유:</b> <code>IN=0</code>으로 내려야 앞단 NAND 두 출력($S', R'$)이 모두 1이 되어 래치가 저장값을 유지합니다. <code>IN=1</code>인 채로 <code>OE=1</code>을 켜면 래치가 현재의 <code>WR</code> 입력을 계속 받아들이므로, 이미 저장된 값이 아니라 실시간 입력값이 그대로 통과해 보여 정상적인 저장 검증(읽기)이 불가능합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> <code>WR0</code>과 <code>WR1</code>의 역할을 A/B 선택으로 착각하는 함정(교안 p6 범례 주의)과, 0 쓰기 때 <code>WR0=1, WR1=0</code>을 거꾸로 적는 실수에 유의하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> ① <code>1, 0, 1, 0, 1, 0</code> &nbsp;|&nbsp; ② <code>0, 1, 0, 1, 0, 1</code> &nbsp;|&nbsp; ③ <code>0, 0, 0, 0, 1, 1</code> (IN0, IN1, WR0, WR1, OE0, OE1 순)<br>
    <b>(b)</b> ① 74HC03은 오픈 드레인 출력으로 자체 HIGH 구동이 불가(플로팅)하므로 외부 풀업 저항으로 안정된 HIGH(+5V)를 만들기 위해 필수다. ② <code>IN=0</code>으로 내려야 래치가 $(S',R')=(1,1)$ 유지 상태가 되어, 실시간 <code>WR</code> 입력이 아닌 <b>이미 저장된 값</b>을 정상적으로 읽을 수 있다.</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험09_파이널정리노트.html#t-2bit">실험 9 파이널정리노트 · 2. 2bit RAM &amp; 3. 74HC03 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">WR1=1쓰기 · WR0=0쓰기 · 동시읽기 OE0=OE1=1(IN=0) · 74HC03은 HIGH 불가라 풀업 필수</p>
  <p>0번=A칸(IN0·OE0), 1번=B칸(IN1·OE1)이지만 WR0·WR1만 두 칸 공용 데이터 버튼입니다.</p>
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
        "title": "4비트 가중 저항 DAC 출력전압 계산과 LM741 단전원",
        "note_link": ("../파이널정리노트/실험10_파이널정리노트.html#t-lm741", "실험 10 파이널정리노트 · 4. LM741 단전원 & 분배기"),
        "html": {
            "original": (
                "<p>오른쪽 회로는 실험 10의 4비트 <b>가중 저항 DAC</b>(반전 가산증폭기: $R_D=3\\text{ k}\\Omega$, $R_C=6\\text{ k}\\Omega$, $R_B=12\\text{ k}\\Omega$, $R_A=24\\text{ k}\\Omega$, $R_f=2.4\\text{ k}\\Omega$)이다.</p>"
                "<p><b>(a)</b> 이상적 Op-Amp에서 $V_+=0\\text{ V}$(양전원 가정)일 때 입력 $V_D, V_C, V_B, V_A$에 대한 출력 $V_o$의 일반식을 유도하고, 논리 <code>1</code> = $5\\text{ V}$, 논리 <code>0</code> = $0\\text{ V}$일 때 4비트 입력 <b><code>1010</code></b>과 <b><code>0101</code></b>($DCBA$ 순)에 대한 $V_o$를 각각 구하시오. (6점)</p>"
                "<p><b>(b)</b> ① $R_f$를 $2.4\\text{ k}\\Omega$에서 $4.8\\text{ k}\\Omega$로 2배 키우면 출력 계단 크기와 전체 출력 폭이 어떻게 변하는지 쓰고, ② 실제 실험 10의 LM741처럼 <b>단전원(7번 $+15\\text{ V}$, 4번 GND)</b>을 쓸 때 3번 핀($V_+$)을 GND 대신 <b>전압 분배기($R_9$)</b>에 연결하는 이유를 설명하시오. (5점)</p>"
                "<p><b>(c)</b> DAC와 ADC의 역할을 각각 한 문장으로 쓰고, 가중 저항 방식 대비 R-2R 래더 방식의 장·단점을 1가지씩 쓰시오. (3점)</p>"
            ),
            "conditions": (
                "<p>이상적 Op-Amp는 가상 단락($V_- = V_+$)과 입력 전류 $I_- = I_+ = 0$을 만족한다. (b)-①의 변화는 Op-Amp 출력 포화 범위 내로 가정한다.</p>"
            ),
            "ask": (
                "<p>(a) $V_o$ 일반식 및 <code>1010</code>·<code>0101</code> 출력전압 &nbsp; (b) $R_f$ 2배 영향 및 $V_+$ 분배기 이유 &nbsp; (c) DAC/ADC 역할 및 래더 장단점</p>"
            ),
        },
        "figures": [
            {"key": "q12_dac_circuit", "w_mm": 156, "h_mm": 54, "alt": "4비트 가중 저항 DAC 반전 가산증폭기 회로도"},
        ],
        "solve_html": """
<div class="layer formal" data-explanation="solve">
  <span class="layer-title">핵심 풀이</span>
  <p><b>핵심 판단:</b> 반전 입력 노드 $V_- = V_+ = 0\\text{ V}$(가상 접지)에 <b>KCL 1줄</b>만 세우면 일반식이 바로 나오고, 각 비트의 가중 전압($4\\text{ V}, 2\\text{ V}, 1\\text{ V}, 0.5\\text{ V}$)을 더한 뒤 마이너스 부호를 붙이면 됩니다.</p>
  <ol class="steps">
    <li><b>(a) $V_o$ 일반식 유도 (KCL):</b> $V_- = 0\\text{ V}$이고 Op-Amp로 들어가는 전류가 0이므로, 네 가지에서 들어오는 전류 합이 모두 피드백 저항 $R_f$로 흐릅니다.
      $$\\frac{V_D}{R_D} + \\frac{V_C}{R_C} + \\frac{V_B}{R_B} + \\frac{V_A}{R_A} + \\frac{V_o}{R_f} = 0$$
      $$\\therefore\\; V_o = -R_f\\left(\\frac{V_D}{R_D} + \\frac{V_C}{R_C} + \\frac{V_B}{R_B} + \\frac{V_A}{R_A}\\right)$$
    </li>
    <li><b>(a) 수치 대입 ($R_f=2.4\\text{ k}\\Omega$, $V_H=5\\text{ V}$):</b> 각 비트가 1일 때 기여하는 크기:
      $D(2^3)$: $\\frac{2.4}{3}\\times 5 = 4.0\\text{ V}$,
      $C(2^2)$: $\\frac{2.4}{6}\\times 5 = 2.0\\text{ V}$,
      $B(2^1)$: $\\frac{2.4}{12}\\times 5 = 1.0\\text{ V}$,
      $A(2^0)$: $\\frac{2.4}{24}\\times 5 = 0.5\\text{ V}$ (1 LSB = $0.5\\text{ V}$).<br>
      따라서 <b><code>1010</code></b>: $V_o = -(4.0 + 1.0) = \\mathbf{-5.0\\text{ V}}$ / <b><code>0101</code></b>: $V_o = -(2.0 + 0.5) = \\mathbf{-2.5\\text{ V}}$.
    </li>
    <li><b>(b) $R_f$ 2배 변화 &amp; LM741 단전원 $V_+$ 분배기:</b> ① $V_o$가 $R_f$에 정비례하므로 $R_f$를 $4.8\\text{ k}\\Omega$로 2배 키우면 <b>1 LSB 계단 크기($0.5\\text{ V} \\to 1.0\\text{ V}$)와 전체 출력 폭이 모두 2배</b>로 커집니다(출력 포화 범위 내). ② 단전원 LM741은 4번 핀이 GND($0\\text{ V}$)라 음전압을 출력할 수 없습니다. $V_+=0\\text{ V}$이면 이론 출력이 $0\\text{ V}$ 이하로 내려가려다 0V에 눌려 계단이 사라지므로, 3번 핀($V_+$)에 전압 분배기($R_9$)로 양의 기준전압(약 $7.5\\text{ V}$)을 넣어 <b>출력 출발 높이를 $0\\text{ V}$ 위로 띄워 계단 파형이 관측되게</b> 합니다.</li>
    <li><b>(c) DAC/ADC 역할 &amp; R-2R 장단점:</b> DAC는 디지털(이진) 신호를 연속적인 아날로그 전압/전류로 변환(오디오 출력·모터 제어 등), ADC는 아날로그 신호를 디지털 코드로 변환(센서 측정·디지털 녹음 등)합니다. R-2R 래더는 가중 저항 대비 <b>장점:</b> $R, 2R$ 두 값만 써서 고정밀·다비트 구현 및 스위칭 속도에 유리, <b>단점:</b> 필요한 저항 개수가 더 많고 회로 구성이 다소 복잡합니다.</li>
  </ol>
  <p><b>채점 기준 · 함정:</b> 반전 가산증폭기의 <b>음수 부호(<code>−</code>) 누락</b>이 가장 흔한 감점입니다. $V_+=0\\text{ V}$ 조건의 (a)에서는 반드시 $-5.0\\text{ V}, -2.5\\text{ V}$로 음수를 표기하세요.</p>
  <div class="answer-card" data-explanation-answer="true">
    <h4>정답</h4>
    <p><b>(a)</b> $V_o = -R_f\\left(\\dfrac{V_D}{R_D}+\\dfrac{V_C}{R_C}+\\dfrac{V_B}{R_B}+\\dfrac{V_A}{R_A}\\right)$ &nbsp;|&nbsp; <code>1010</code>: <b>$-5.0\\text{ V}$</b>, <code>0101</code>: <b>$-2.5\\text{ V}$</b><br>
    <b>(b)</b> ① 계단 크기와 전체 출력 폭이 모두 <b>2배</b>로 커진다. ② 단전원(0~15V) LM741은 음전압 출력이 불가하므로, $V_+$에 양의 기준전압을 인가해 출력 출발 높이를 0V 위로 띄워 계단 파형이 클리핑 없이 나타나도록 하기 위함이다.<br>
    <b>(c)</b> DAC: 디지털→아날로그 변환, ADC: 아날로그→디지털 변환. R-2R 래더는 $R, 2R$ 두 종류만 사용해 정밀도·다비트 확장에 유리(장점)하지만 저항 수가 많고 구성이 복잡하다(단점).</p>
  </div>
  <p class="concept-ref"><a href="../파이널정리노트/실험10_파이널정리노트.html#t-lm741">실험 10 파이널정리노트 · 4. LM741 단전원 &amp; 분배기 복습하기</a></p>
</div>
<div class="sum" hidden>
  <p class="sum-lead">1010 = −5.0 V · 0101 = −2.5 V · Rf 2배→출력폭 2배 · V+ 분배기=0V 위로 출발점 띄우기</p>
  <p>가중치(4V, 2V, 1V, 0.5V)와 마이너스 부호를 챙기세요. 단전원 LM741은 음전압을 못 내므로 V+를 올려야 계단이 보입니다.</p>
</div>
""",
    },
]
