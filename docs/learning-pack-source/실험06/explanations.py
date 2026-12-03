"""Concise v3 problem walkthroughs (문제설명) for every included 실험06 question."""
from h import p, ul, table
from sections import TOPICS
import problems as PR

TITLE = {t[0]: t[1] for t in TOPICS}


def figure(src, alt):
    return f'<figure class="figure"><img src=".pack/figures/{src}" alt="{alt}"></figure>'


def concept_ref(topics):
    if len(topics) == 1:
        return f'<p class="concept-ref"><a href="{{{{NOTE_HREF}}}}#{topics[0]}">관련 개념 보기</a></p>'
    links = ' · '.join(f'<a href="{{{{NOTE_HREF}}}}#{t}">{TITLE[t]}</a>' for t in topics)
    return f'<p class="concept-ref">관련 개념 보기: {links}</p>'


def build_v3(pid, body, answer, sum_lead, sum_answer, warn=None, topics=None):
    warn_html = f'<div class="note-warn">{warn}</div>' if warn else ''
    ref_topics = PR.PROBLEM_TOPICS[pid] if topics is None else topics
    ref_html = concept_ref(ref_topics) if ref_topics else ''
    return (
        '<div class="layer formal" data-explanation="solve">'
        f'{body}{warn_html}'
        '<div class="answer-card" data-explanation-answer="true">'
        f'<h4>정답</h4>{answer}'
        '</div>'
        f'{ref_html}'
        '</div>'
        '<div class="sum" hidden>'
        f'<p class="sum-lead">{sum_lead}</p>'
        f'<p>정답: {sum_answer}</p>'
        '</div>'
    )


SR_A = table(
    ['S', 'R', 'C', 'Q(t)', 'Q′(t)'],
    [
        ['0', '0', '1', 'Q(t−1)', 'Q′(t−1)'],
        ['0', '1', '1', '0', '1'],
        ['1', '0', '1', '1', '0'],
        ['1', '1', '1', '1', '1'],
        ['x', 'x', '0', 'Q(t−1)', 'Q′(t−1)'],
    ],
)

E = {}

E['q-diff'] = build_v3(
    'q-diff',
    p('두 소자 모두 되먹임으로 1비트(Q, Q′)를 기억하지만, 입력을 출력에 반영하는 시점이 달라요. 교안의 래치는 Enable=1인 동안 계속 입력을 받아들이고(레벨 트리거), 플립플롭은 소자에 지정된 클록 엣지 순간에만 입력을 샘플링해요(엣지 트리거).')
    + table(
        ['구분', 'Latch', 'Flip-Flop'],
        [
            ['트리거', '레벨', '엣지'],
            ['입력 반영', 'Enable=1인 동안 계속', '클록 엣지 순간에만'],
            ['분류', '비동기', '동기'],
        ],
    )
    + figure('level-vs-edge.svg', '같은 C와 D에 대해 D 래치는 C가 1인 동안 D를 따라가고 D 플립플롭은 상승 엣지에서만 D를 저장하는 타이밍도')
    + p('클록이 높은 동안 D가 0→1→0으로 바뀌면 D 래치의 Q는 그대로 따라가고, D 플립플롭은 엣지에서 저장한 값을 유지해요. 이 비교는 비동기 강제 입력을 쓰지 않는 정상 동작 기준이며 유효 엣지 방향(↑/↓)은 소자마다 지정돼요.'),
    p('<strong>Latch는 Enable이 활성(1)인 동안 입력 변화가 바로 반영되는 레벨 트리거(비동기) 기억소자이고, Flip-Flop은 지정된 클록 엣지 순간에만 입력이 반영되는 엣지 트리거(동기) 기억소자예요.</strong>'),
    '둘 다 1비트 기억소자이지만 입력을 반영하는 시점이 레벨과 엣지로 달라요.',
    'Latch=레벨 트리거(Enable 동안 반영, 비동기), Flip-Flop=엣지 트리거(클록 엣지 순간 반영, 동기)',
)

E['q-latch'] = build_v3(
    'q-latch',
    p('래치는 출력을 입력으로 되먹이는 구조로 서로 반대인 두 안정 상태(Q, Q′) 중 하나를 유지해 1비트를 저장해요. 교안의 Enable 래치는 E=1인 동안 입력 변화에 바로 반응하고, E=0이면 교차 되먹임이 직전 값 Q(t−1)을 지켜요.')
    + p('예를 들어 D 래치에 E=D=1을 넣어 Q=1로 만든 뒤 E=0으로 닫으면 D를 0으로 바꾸어도 Q=1이 유지돼요.'),
    p('<strong>Latch는 되먹임으로 1비트를 저장하는 레벨 트리거(비동기) 기억소자예요.</strong> Enable이 활성(1)인 동안 입력을 바로 반영하고, 비활성(0)이면 직전 상태를 유지해요.'),
    '되먹임으로 1비트를 기억하며 Enable=1에서 반영하고 Enable=0에서 직전 값을 유지해요.',
    '1비트 레벨 트리거(비동기) 기억소자 — Enable 활성 동안 반영, 비활성이면 유지',
    warn=p('초기 Q는 Set 또는 Reset으로 정하기 전까지 0으로 가정하지 않고 미정으로 둬요. SR 금지 입력에서는 Q와 Q′의 보수 관계가 깨져요.'),
)

E['q-ff'] = build_v3(
    'q-ff',
    p('플립플롭은 클록에 맞춰 1비트(Q, Q′)를 저장하는 동기 기억소자예요. 상승 엣지(↑) 또는 하강 엣지(↓) 중 소자에 지정된 엣지 순간에만 입력을 샘플링하고, 엣지 사이 구간에서는 입력이 바뀌어도 저장값을 유지해요.')
    + p('교안의 74HC76은 하강 엣지(↓)를 쓰므로 J=K=1에서 클록을 한 번 내리면 Q가 한 번 반전되고, 클록이 낮은 구간에 머무는 동안은 그대로 유지돼요.'),
    p('<strong>Flip-Flop은 지정된 클록 엣지(↑ 또는 ↓) 순간에만 입력을 받아 1비트를 저장하는 엣지 트리거(동기) 기억소자예요.</strong> 엣지 사이에는 직전 상태를 유지해요.'),
    '클록 레벨이 아니라 지정된 엣지 순간에만 입력을 받아 1비트를 저장해요.',
    '1비트 엣지 트리거(동기) 기억소자 — 지정 클록 엣지 순간에만 반영, 그 밖에는 유지',
    warn=p('정상 엣지 동작은 입력의 setup/hold 조건을 전제로 해요. 비동기 PR·CLR이 활성일 때는 클록보다 그 명령이 우선해요.'),
)

E['q-sr-nand-00'] = build_v3(
    'q-sr-nand-00',
    p('Enable 앞단이 없는 교차 NAND 래치는 S·R이 0에서 활성(Active Low)이며 Q=(S·Q′)′, Q′=(R·Q)′예요. NAND는 입력 중 하나라도 0이면 출력이 1이므로 S=R=0을 넣으면 되먹임 값과 무관하게 두 출력이 모두 1이 돼요(되먹임 1을 다시 대입해도 (0·1)′=1로 유지).')
    + table(
        ['S', 'R', 'Q', 'Q′'],
        [
            ['1', '1', 'Q(t−1)', 'Q′(t−1)'],
            ['0', '1', '1', '0'],
            ['1', '0', '0', '1'],
            ['0', '0', '1', '1'],
        ],
    ),
    p('<strong>Q=1, Q′=1이에요.</strong> 두 출력이 같으므로 <strong>Q′=NOT Q 등식은 성립하지 않아요.</strong>'),
    '기본 교차 NAND 래치는 Active Low라 S=R=0이 두 출력을 모두 1로 강제해요.',
    'Q=1, Q′=1, Q′=NOT Q 성립 안 함',
    warn=p('앞단이 붙은 Enable SR 래치의 00은 유지이지만, 이 회로의 00은 금지 입력이에요. 여기서 S·R을 동시에 1로 해제하면 다음 상태는 미정이에요.'),
)

E['q-rs-latch'] = build_v3(
    'q-rs-latch',
    p('C는 두 앞단 NAND의 공통 Enable이에요. C=0이면 앞단 출력이 모두 (S·0)′=(R·0)′=1로 막혀 저장부 교차 NAND가 직전 값 Q(t−1)을 유지해요.')
    + p('C=1이면 앞단 NAND가 바깥 S·R(Active High)의 극성을 뒤집어 저장부(Active Low)로 넘겨요. (S,R)=(0,0)은 유지, (0,1)은 아래 앞단만 0이라 Reset(Q=0, Q′=1), (1,0)은 위 앞단만 0이라 Set(Q=1, Q′=(1·1)′=0)이에요. (1,1)은 두 앞단 출력이 모두 0이 되어 Q=Q′=1로 보수 관계가 깨지는 금지 상태예요.'),
    SR_A + p('(S,R,C)=(1,1,1) 행은 실제 회로 출력이 Q=Q′=1이지만 보수 관계가 깨져 사용하지 않는 금지(부정) 상태예요.'),
    'C=0은 유지이고 C=1에서는 앞단이 극성을 뒤집어 00 유지·01 Reset·10 Set·11 금지(Q=Q′=1)예요.',
    '00→Q(t−1), 01→0, 10→1, 11→1(Q′=1, 금지), C=0→Q(t−1)',
    warn=p('자료마다 S=R=1 행을 1·Invalid·대시(−)로 적지만 모두 같은 금지 행을 뜻해요. 실제 출력값(Q=Q′=1)과 금지 이유를 함께 써야 해요.'),
)

E['q-dff-table'] = build_v3(
    'q-dff-table',
    p('회로에 엣지 검출부가 없으므로 C는 Enable이고 S가 데이터 입력인 D 래치예요. 위 앞단 NAND는 S·C를, 아래 앞단 NAND는 NOT을 거친 S′·C를 받아 두 명령이 동시에 1이 될 수 없어요.')
    + p('C=1, S=0이면 아래 앞단만 0이라 Reset(Q=0, Q′=1)이고, C=1, S=1이면 위 앞단만 (1·1)′=0이라 Set(Q=1, Q′=0)이에요. C=0이면 두 앞단 출력이 모두 1이라 직전 상태 Q(t−1), Q′(t−1)을 유지해요.'),
    table(
        ['S', 'C', 'Q', 'Q′'],
        [
            ['0', '1', '0', '1'],
            ['1', '1', '1', '0'],
            ['X', '0', 'Q(t−1)', 'Q′(t−1)'],
        ],
    ),
    'NOT이 S′을 아래 앞단에 보내므로 C=1에서 Q=S, Q′=S′이고 C=0에서 유지돼요.',
    'S=0,C=1→Q=0,Q′=1; S=1,C=1→Q=1,Q′=0; C=0→유지',
    warn=p('제목은 D F/F이지만 회로는 레벨 트리거 D 래치예요. 기출 단답형 답안의 둘째 행 “0 1 1”은 오기로 보이며 실제 회로 계산에서 Q=1인 행은 S=1, C=1이에요.'),
)

E['q-dff-design'] = build_v3(
    'q-dff-design',
    p('주어진 진리표는 C=1인 동안 Q=D를 따르고 C=0이면 직전 저장값 Q(t−1)을 유지하는 레벨 래치 동작이에요. Enable SR 래치(NAND 4개)에 NOT 1개를 추가해 S=D, R=D′으로 연결하고 C를 두 앞단 NAND에 공통으로 넣어요.')
    + p('D와 D′은 동시에 1이 될 수 없어 C=1, D=0이면 Reset(Q=0), C=1, D=1이면 Set(Q=1)이 되고, C=0이면 앞단 두 출력이 모두 1이라 이전 저장값 Q(t−1)이 남아요.'),
    p('<strong>S=D, R=D′으로 구성한 Enable D 래치(NOT 1개 + NAND 4개)예요.</strong>')
    + figure('solutions/q-dff-design-solution-01.svg', 'D와 D′이 C와 함께 앞단 NAND 두 개로 들어가고 교차 NAND 두 개가 Q와 Q′을 내는 D 래치'),
    '레벨 표(C=1에서 Q=D, C=0 유지)를 만족하도록 NOT 1개·NAND 4개로 S=D, R=D′인 D 래치를 설계해요.',
    'S=D, R=D′인 Enable SR 래치(NOT 1 + NAND 4)',
    warn=p('NOT 없이 D를 두 앞단에 그대로 넣으면 D=C=1에서 금지 상태가 생겨요. 엣지형 D F/F는 C=1 도중 바뀌는 D를 따라가지 못하며, Q(t−1)은 0으로 정해진 값이 아닌 이전 저장값이에요.'),
)

E['q-tff'] = build_v3(
    'q-tff',
    p('T 플립플롭은 유지(T=0)와 반전(T=1) 두 동작만 필요해요. JK 플립플롭 진리표에서 유지(J=K=0)와 Toggle(J=K=1)은 모두 J=K인 행이므로, J와 K를 하나로 묶어 T 입력으로 쓰면 돼요.')
    + p('비동기 제어가 비활성이고 T가 setup/hold 조건을 만족할 때 지정 클록 엣지(교안 74HC76은 ↓)마다 한 번 갱신해요. 예를 들어 74HC76에서 T=1, 초기 Q=0이면 세 번의 하강 엣지 뒤 Q는 1→0→1로 바뀌어요.'),
    p('<strong>J와 K를 한 선으로 묶어 입력 T로 연결해요(J=K=T).</strong> T=0이면 유지, T=1이면 지정 클록 엣지마다 Q가 반전(Toggle)돼요.')
    + '<p>$$Q(t)=T\\oplus Q(t-1)$$</p>'
    + table(
        ['T', 'J', 'K', '클록 엣지 후 Q'],
        [
            ['0', '0', '0', 'Q(t−1) 유지'],
            ['1', '1', '1', 'Q(t−1)′ Toggle'],
        ],
    )
    + figure('tff-from-jk.svg', 'T 입력이 J와 K에 함께 연결되고 CLK가 원이 붙은 클록 단자에 연결된 J-K 플립플롭'),
    'JK 표의 유지(00)와 반전(11) 행을 쓰도록 J와 K를 묶어 T로 연결해요.',
    'J와 K를 묶어 T: T=0 유지, T=1 Toggle ($Q(t)=T\\oplus Q(t-1)$)',
    warn=p('JK의 11은 SR 금지 상태와 달리 정상 Toggle이에요. 초기 Q가 없으면 기호 Q(t−1)로 남기고, 엣지형이 아닌 레벨 JK의 긴 활성 구간에서는 반복 반전할 수 있어 구분해요.'),
)

E['q-74hc76'] = build_v3(
    'q-74hc76',
    p('74HC76의 PR(Preset, 교안 SET, 2번 핀 1PR)과 CLR(Clear, 교안 RESET, 3번 핀 1CLR)은 회로 기호에 반전 버블이 붙은 Active Low 비동기 입력이에요(전원: 5번 VCC, 13번 GND). 클록과 J·K보다 우선해 즉시 Q를 정하므로 초기화에 쓰이고, 정상적인 하강 엣지(↓) J·K 동작을 볼 때는 둘 다 1(HIGH)로 비활성화해요.')
    + figure('hc76-pinout.svg', '74HC76 16핀 배치. 2번 1PR, 3번 1CLR, 5번 VCC, 13번 GND'),
    p('<strong>PR은 0일 때 Q=1(Preset), CLR은 0일 때 Q=0(Clear)을 만드는 Active Low 비동기 우선 입력이에요.</strong> 평소 J·K 동작 시에는 둘 다 HIGH(1)로 둬요.')
    + table(
        ['PR', 'CLR', 'Q'],
        [
            ['0', '1', '1 (Preset)'],
            ['1', '0', '0 (Clear)'],
            ['1', '1', '클록·J·K에 따라 동작'],
            ['0', '0', '사용하지 않음'],
        ],
    ),
    'PR·CLR은 클록보다 우선하는 Active Low 비동기 입력이라 평소 HIGH로 둬요.',
    'PR=0→Q=1, CLR=0→Q=0, Active Low 비동기 우선, 평소 HIGH',
    warn=p('PR=CLR=0 동시 입력은 피하고 동시 해제 뒤의 Q도 보장하지 않아요. 기존 제공 답안 중 종합본은 PR·CLR 결과를 반대로, 기출 단답형은 둘 다 Q=0으로 적었으나 교안 11쪽과 데이터시트 기준은 PR=0→Q=1, CLR=0→Q=0이에요.'),
)

TR = PR.TRACE
E['q-p-76-trace'] = build_v3(
    'q-p-76-trace',
    p('각 단계에서 Active Low 비동기 제어(PR·CLR)를 최우선으로 보고, 둘 다 1일 때만 하강 엣지(↓)에서 J·K(00 유지, 01 Reset, 10 Set, 11 Toggle)를 적용해요.')
    + ul([
        '<strong>1단계:</strong> 처음 Q는 미정이지만 PR=0, CLR=1이라 클록과 무관하게 즉시 Q=1로 정해져요.',
        '<strong>2~4단계:</strong> 2단계(↓, J=K=0) 유지 1 → 3단계(↑)는 74HC76이 반응하지 않아 1 유지 → 4단계(↓, J=0, K=1) Reset 0.',
        '<strong>5~7단계:</strong> 5단계(↓, J=K=1) Toggle 1 → 6단계(↓, J=K=1) 다시 Toggle 0 → 7단계(↓, J=1, K=0) Set 1.',
        '<strong>8단계:</strong> J=K=1이어도 CLR=0이 최우선이므로 즉시 Q=0이에요(직전 Q=0과 ↓를 가정해도 Toggle 결과 1이 아니라 Q=0).',
    ]),
    p('<strong>단계 1~8의 출력 Q는 차례로 1, 1, 1, 0, 1, 0, 1, 0이에요.</strong>')
    + table(
        ['단계', 'PR', 'CLR', 'CLK', 'J', 'K', 'Q'],
        [
            [str(n), str(pr), str(clr), PR.CLK_TXT[e], str(j), str(k), str(q)]
            for (n, pr, clr, e, j, k), q in zip(TR, PR.TRACE_Q)
        ],
    ),
    '비동기 PR·CLR을 먼저 적용하고 둘 다 1일 때만 ↓에서 J·K를 반영해요.',
    'Q=1,1,1,0,1,0,1,0 (1단계 Preset 확정, 3단계 ↑ 유지, 8단계 Clear 우선)',
    warn=p('연속된 ↓ 사이의 ↑는 문제 표에서 생략돼 있으며, 3단계 같은 ↑에서는 J·K로 Q를 갱신하지 않아요.'),
)

assert set(E) == set(PR.P)

# 전체 갱신의 자체 출제 문항도 같은 정본 E에서 내보내요.
from quiz import E as QUIZ_E
E.update(QUIZ_E)
