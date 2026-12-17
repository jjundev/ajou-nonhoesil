"""Vector SVG generators for 기말퀴즈 예상문제 v2 (print & dark-mode HTML)."""
from __future__ import annotations

PRINT_PALETTE = {
    "ink": "#1a1a1a",
    "muted": "#5c6470",
    "line": "#c5ccd6",
    "grid": "#d7dde6",
    "surface": "#f4f6f9",
    "bg": "#ffffff",
    "accent": "#1b64da",
    "accent_soft": "#e8f1ff",
    "danger": "#c82333",
    "danger_soft": "#fdecee",
    "ok": "#067647",
    "ok_soft": "#e8f7ef",
    "warn": "#b54708",
}

HTML_PALETTE = {
    "ink": "var(--ink, #111111)",
    "muted": "var(--ink-2, #6b7280)",
    "line": "var(--line, #d9dee7)",
    "grid": "var(--line, #d9dee7)",
    "surface": "var(--surface, #f7f8fa)",
    "bg": "var(--bg, #ffffff)",
    "accent": "var(--accent-ink, #1b64da)",
    "accent_soft": "var(--surface, #f7f8fa)",
    "danger": "var(--danger, #d92d20)",
    "danger_soft": "var(--surface, #f7f8fa)",
    "ok": "var(--supp, #067647)",
    "ok_soft": "var(--surface, #f7f8fa)",
    "warn": "var(--warn, #b54708)",
}

FONT_FAMILY = "Pretendard, -apple-system, 'Apple SD Gothic Neo', system-ui, sans-serif"


def _p(theme: str) -> dict[str, str]:
    return PRINT_PALETTE if theme == "print" else HTML_PALETTE


def _svg_wrap(w: int, h: int, body: str, title: str, theme: str = "print") -> str:
    c = _p(theme)
    bg_rect = f'<rect x="0" y="0" width="{w}" height="{h}" fill="{c["bg"]}"/>' if theme == "print" else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
        f'width="{w}" height="{h}" role="img" aria-label="{title}">'
        f"<title>{title}</title>"
        f'<style>text{{font-family:{FONT_FAMILY};}}</style>'
        f"{bg_rect}{body}</svg>"
    )


def _wave_path(levels: list[int], x0: float, slot_w: float, y_hi: float, y_lo: float) -> str:
    pts: list[str] = []
    for i, lv in enumerate(levels):
        x_start = x0 + i * slot_w
        x_end = x0 + (i + 1) * slot_w
        y = y_hi if lv else y_lo
        if i == 0:
            pts.append(f"M {x_start:.1f} {y:.1f}")
        else:
            prev_y = y_hi if levels[i - 1] else y_lo
            if prev_y != y:
                pts.append(f"L {x_start:.1f} {y:.1f}")
        pts.append(f"L {x_end:.1f} {y:.1f}")
    return " ".join(pts)


# ---------------------------------------------------------------------------
# Q08: Pure 74HC76 (Falling-Edge JK F/F + Async PR'/CLR') Timing Diagram
# 24 slots = 6 clock cycles (4 slots/cycle), falling edges at s=2,6,10,14,18,22
# ---------------------------------------------------------------------------
Q08_SLOTS = 24
Q08_CLK = [1 if (s % 4) < 2 else 0 for s in range(Q08_SLOTS)]
Q08_J = [
    1, 1, 1, 1,   # T1 (s=0..3): J=1, K=0 -> Set (Q: 0->1 at s=2)
    0, 0, 0, 0,   # T2 (s=4..7): J=0, K=0 -> Hold (Q=1 at s=6)
    1, 1, 1, 1,   # T3 (s=8..11): J=1, K=1 -> Toggle (Q: 1->0 at s=10)
    1, 1, 1, 1,   # T4 (s=12..15): J=1, K=1 -> Toggle (Q: 0->1 at s=14)
    0, 0, 0, 0,   # T5 (s=16..19): J=0, K=1 -> Reset (Q: 1->0 at s=18), PR'=0 at s=19 -> Q=1
    0, 0, 0, 0,   # T6 (s=20..23): J=0, K=0 -> Hold (Q=1 at s=22), CLR'=0 at s=23 -> Q=0
]
Q08_K = [
    0, 0, 0, 0,   # T1
    0, 0, 0, 0,   # T2
    1, 1, 1, 1,   # T3
    1, 1, 1, 1,   # T4
    1, 1, 1, 1,   # T5
    0, 0, 0, 0,   # T6
]
Q08_PR_N = [0 if s == 19 else 1 for s in range(Q08_SLOTS)]
Q08_CLR_N = [0 if s == 23 else 1 for s in range(Q08_SLOTS)]


def compute_q08_output() -> list[int]:
    """Simulate falling-edge 74HC76 JK F/F with active-low async PR' and CLR'."""
    q_list: list[int] = []
    q = 0
    for s in range(Q08_SLOTS):
        if Q08_PR_N[s] == 0 and Q08_CLR_N[s] == 1:
            q = 1
        elif Q08_CLR_N[s] == 0 and Q08_PR_N[s] == 1:
            q = 0
        else:
            if s > 0 and Q08_CLK[s - 1] == 1 and Q08_CLK[s] == 0:
                j, k = Q08_J[s], Q08_K[s]
                if (j, k) == (0, 0):
                    q = q
                elif (j, k) == (0, 1):
                    q = 0
                elif (j, k) == (1, 0):
                    q = 1
                else:
                    q = 1 - q
        q_list.append(q)
    return q_list


def q08_jk_waveform(solution: bool = False, theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 355
    x0 = 112.0
    slot_w = 25.0  # 24 * 25 = 600 -> x_end = 712
    x_end = x0 + Q08_SLOTS * slot_w

    parts: list[str] = []
    # Vertical grid & falling-edge guides
    for s in range(Q08_SLOTS + 1):
        x = x0 + s * slot_w
        is_edge = s in (2, 6, 10, 14, 18, 22)
        is_cyc = s % 4 == 0
        if is_edge:
            parts.append(
                f'<line x1="{x:.1f}" y1="24" x2="{x:.1f}" y2="332" '
                f'stroke="{c["accent"]}" stroke-width="1.2" stroke-dasharray="4 3" opacity="0.75"/>'
            )
            parts.append(
                f'<polygon points="{x:.1f},42 {x-4:.1f},34 {x+4:.1f},34" fill="{c["accent"]}"/>'
            )
        else:
            parts.append(
                f'<line x1="{x:.1f}" y1="24" x2="{x:.1f}" y2="332" '
                f'stroke="{c["grid"]}" stroke-width="{1.0 if is_cyc else 0.55}"/>'
            )

    # Cycle headers
    for cyc in range(6):
        cx = x0 + (cyc * 4 + 2) * slot_w
        parts.append(
            f'<text x="{cx:.1f}" y="17" text-anchor="middle" font-size="11.5" '
            f'font-weight="600" fill="{c["muted"]}">T{cyc+1}</text>'
        )

    rows = [
        ("CLK", Q08_CLK, 42, 68, c["ink"], False),
        ("J", Q08_J, 88, 114, c["accent"], False),
        ("K", Q08_K, 134, 160, c["warn"], False),
        ("PR′ (Active L)", Q08_PR_N, 180, 206, c["danger"], False),
        ("CLR′ (Active L)", Q08_CLR_N, 226, 252, c["danger"], False),
    ]
    for label, levels, y_hi, y_lo, color, _ in rows:
        ym = (y_hi + y_lo) / 2 + 4
        parts.append(
            f'<text x="102" y="{ym:.1f}" text-anchor="end" font-size="12" '
            f'font-weight="700" fill="{c["ink"]}">{label}</text>'
        )
        parts.append(
            f'<text x="{x_end + 8:.1f}" y="{y_hi + 4:.1f}" font-size="10" fill="{c["muted"]}">1</text>'
            f'<text x="{x_end + 8:.1f}" y="{y_lo + 3:.1f}" font-size="10" fill="{c["muted"]}">0</text>'
        )
        d = _wave_path(levels, x0, slot_w, y_hi, y_lo)
        parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.1" stroke-linejoin="miter"/>')

    # Highlight async active-low pulses
    for s_idx, y_top, txt in [(19, 180, "PR′=0"), (23, 226, "CLR′=0")]:
        px = x0 + s_idx * slot_w
        parts.append(
            f'<rect x="{px:.1f}" y="{y_top-3}" width="{slot_w:.1f}" height="32" '
            f'fill="{c["danger"]}" opacity="0.12" rx="2"/>'
            f'<text x="{px + slot_w/2:.1f}" y="{y_top-6}" text-anchor="middle" '
            f'font-size="9.5" font-weight="700" fill="{c["danger"]}">{txt}</text>'
        )

    # Output grid for Q (initial Q=0)
    y_hi, y_lo = 282, 320
    parts.append(
        f'<rect x="{x0:.1f}" y="{y_hi - 5}" width="{x_end - x0:.1f}" height="{y_lo - y_hi + 10}" '
        f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="1" rx="3"/>'
    )
    parts.append(
        f'<line x1="{x0:.1f}" y1="{y_hi}" x2="{x_end:.1f}" y2="{y_hi}" stroke="{c["grid"]}" stroke-width="0.9" stroke-dasharray="3 3"/>'
        f'<line x1="{x0:.1f}" y1="{y_lo}" x2="{x_end:.1f}" y2="{y_lo}" stroke="{c["grid"]}" stroke-width="0.9" stroke-dasharray="3 3"/>'
    )
    parts.append(
        f'<text x="102" y="{(y_hi+y_lo)/2 + 4:.1f}" text-anchor="end" font-size="12.5" '
        f'font-weight="700" fill="{c["ok"]}">Q (74HC76)</text>'
        f'<text x="{x_end + 8:.1f}" y="{y_hi + 4:.1f}" font-size="10" fill="{c["muted"]}">1</text>'
        f'<text x="{x_end + 8:.1f}" y="{y_lo + 3:.1f}" font-size="10" fill="{c["muted"]}">0</text>'
    )
    if solution:
        q_out = compute_q08_output()
        d_q = _wave_path(q_out, x0, slot_w, y_hi, y_lo)
        parts.append(f'<path d="{d_q}" fill="none" stroke="{c["ok"]}" stroke-width="2.6"/>')
        # Mode labels along bottom
        mode_labels = [
            (2, "Set→1"), (6, "Hold(1)"), (10, "Tog→0"), (14, "Tog→1"),
            (18, "Rst→0"), (19.5, "PR′→1"), (22, "Hold(1)"), (23.5, "CLR′→0"),
        ]
        for s_pos, mtxt in mode_labels:
            mx = x0 + s_pos * slot_w
            parts.append(
                f'<text x="{mx:.1f}" y="346" text-anchor="middle" font-size="9.5" '
                f'font-weight="600" fill="{c["muted"]}">{mtxt}</text>'
            )
    else:
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y_lo}" x2="{x0 + 18:.1f}" y2="{y_lo}" stroke="{c["ok"]}" stroke-width="2.2"/>'
            f'<text x="{x0 + 24:.1f}" y="{y_lo - 4}" font-size="10.5" fill="{c["muted"]}">초기 Q=0 (작도)</text>'
        )

    return _svg_wrap(w, h, "\n".join(parts), "74HC76 순수 JK F/F 입력 및 출력 파형", theme)


# ---------------------------------------------------------------------------
# Q09: 6-bit Shift-Right Register (3 × 74HC76 = 6 JK F/Fs)
# ---------------------------------------------------------------------------
def q09_shift6_circuit(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 215
    parts: list[str] = []

    parts.append(
        f'<text x="380" y="20" text-anchor="middle" font-size="12.5" font-weight="700" fill="{c["ink"]}">'
        f'6비트 Shift-Right Register (74HC76 × 3개 = JK F/F 6단, 공통 하강 엣지 CLK)</text>'
    )

    # Data In + Inverter for FF5
    parts.append(
        f'<text x="10" y="66" font-size="11.5" font-weight="700" fill="{c["accent"]}">Data In</text>'
        f'<line x1="56" y1="62" x2="112" y2="62" stroke="{c["accent"]}" stroke-width="2"/>'
        f'<circle cx="72" cy="62" r="2.6" fill="{c["accent"]}"/>'
        f'<line x1="72" y1="62" x2="72" y2="116" stroke="{c["accent"]}" stroke-width="1.6"/>'
        f'<line x1="72" y1="116" x2="82" y2="116" stroke="{c["accent"]}" stroke-width="1.6"/>'
        # NOT gate
        f'<polygon points="82,107 82,125 97,116" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.4"/>'
        f'<circle cx="100" cy="116" r="2.8" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.4"/>'
        f'<line x1="103" y1="116" x2="112" y2="116" stroke="{c["ink"]}" stroke-width="1.6"/>'
        f'<text x="90" y="138" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">7404</text>'
    )

    # 6 FF boxes: FF5 .. FF0
    ff_w, ff_h = 74, 88
    gap = 32
    x_start = 112
    y_top = 46
    for idx in range(6):
        bit = 5 - idx
        x = x_start + idx * (ff_w + gap)
        # IC grouping bracket (2 FFs per 74HC76)
        if idx % 2 == 0:
            gx = x - 5
            gw = ff_w * 2 + gap + 10
            ic_num = idx // 2 + 1
            parts.append(
                f'<rect x="{gx}" y="30" width="{gw}" height="122" fill="none" '
                f'stroke="{c["line"]}" stroke-width="1.1" stroke-dasharray="4 3" rx="6"/>'
                f'<text x="{gx + gw/2:.1f}" y="42" text-anchor="middle" font-size="9.5" '
                f'font-weight="600" fill="{c["muted"]}">74HC76 #{ic_num}</text>'
            )

        parts.append(
            f'<rect x="{x}" y="{y_top}" width="{ff_w}" height="{ff_h}" fill="{c["surface"]}" '
            f'stroke="{c["ink"]}" stroke-width="1.6" rx="4"/>'
            f'<text x="{x + ff_w/2:.1f}" y="{y_top + 48}" text-anchor="middle" font-size="12" '
            f'font-weight="700" fill="{c["ink"]}">FF{bit}</text>'
            # Pin labels
            f'<text x="{x + 6}" y="{y_top + 20}" font-size="10.5" font-weight="600" fill="{c["ink"]}">J{bit}</text>'
            f'<text x="{x + 6}" y="{y_top + 74}" font-size="10.5" font-weight="600" fill="{c["ink"]}">K{bit}</text>'
            f'<text x="{x + ff_w - 6}" y="{y_top + 20}" text-anchor="end" font-size="10.5" font-weight="700" fill="{c["accent"]}">Q{bit}</text>'
            f'<text x="{x + ff_w - 6}" y="{y_top + 74}" text-anchor="end" font-size="10.5" font-weight="600" fill="{c["muted"]}">Q{bit}′</text>'
            # Clock triangle + bubble at bottom-left
            f'<polygon points="{x},{y_top+40} {x+9},{y_top+44} {x},{y_top+48}" fill="none" stroke="{c["ink"]}" stroke-width="1.2"/>'
            f'<circle cx="{x-3.5}" cy="{y_top+44}" r="3" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.2"/>'
        )

        # Inter-stage wires Q -> J, Q' -> K
        if idx < 5:
            x_next = x + ff_w + gap
            parts.append(
                f'<line x1="{x + ff_w}" y1="{y_top + 16}" x2="{x_next}" y2="{y_top + 16}" stroke="{c["accent"]}" stroke-width="1.7"/>'
                f'<line x1="{x + ff_w}" y1="{y_top + 70}" x2="{x_next}" y2="{y_top + 70}" stroke="{c["muted"]}" stroke-width="1.4"/>'
            )
        else:
            # Serial out from Q0
            parts.append(
                f'<line x1="{x + ff_w}" y1="{y_top + 16}" x2="{x + ff_w + 26}" y2="{y_top + 16}" stroke="{c["accent"]}" stroke-width="1.8"/>'
                f'<text x="{x + ff_w + 15}" y="{y_top + 10}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{c["accent"]}">Out</text>'
            )

        # Common CLK tap
        clk_x = x - 12
        parts.append(
            f'<line x1="{clk_x}" y1="176" x2="{clk_x}" y2="{y_top + 44}" stroke="{c["ink"]}" stroke-width="1.3"/>'
            f'<line x1="{clk_x}" y1="{y_top + 44}" x2="{x - 6.5}" y2="{y_top + 44}" stroke="{c["ink"]}" stroke-width="1.3"/>'
            f'<circle cx="{clk_x}" cy="176" r="2.3" fill="{c["ink"]}"/>'
        )

    # Common CLK bus
    last_clk_x = x_start + 5 * (ff_w + gap) - 12
    parts.append(
        f'<line x1="48" y1="176" x2="{last_clk_x}" y2="176" stroke="{c["ink"]}" stroke-width="1.7"/>'
        f'<text x="42" y="180" text-anchor="end" font-size="11.5" font-weight="700" fill="{c["ink"]}">CLK</text>'
        f'<text x="380" y="200" text-anchor="middle" font-size="10.5" fill="{c["muted"]}">'
        f'모든 단 PR′ = CLR′ = 1 (HIGH) 고정 · 시프트 방향: Q5 → Q4 → Q3 → Q2 → Q1 → Q0 (우측 이동)</text>'
    )

    return _svg_wrap(w, h, "\n".join(parts), "6비트 Shift-Right 레지스터 회로도", theme)


# ---------------------------------------------------------------------------
# Q10: 3-stage Asynchronous Down Counter (Q' -> CLK) + FND507 Digit 9
# ---------------------------------------------------------------------------
Q10_EDGES = 6  # 6 falling edges at s=1,3,5,7,9,11 -> 13 half-slots (s=0..12)
Q10_SLOTS = 13
Q10_CLK = [1 if (s % 2) == 0 else 0 for s in range(Q10_SLOTS)]


def compute_q10_down() -> tuple[list[int], list[int], list[int], list[tuple[int, int, int]]]:
    """Simulate 3-stage falling-edge ripple DOWN counter (Q'_A -> CLK_B, Q'_B -> CLK_C), init 000."""
    qa, qb, qc = 0, 0, 0
    qa_l, qb_l, qc_l = [], [], []
    edge_states: list[tuple[int, int, int]] = []
    for s in range(Q10_SLOTS):
        if s > 0 and Q10_CLK[s - 1] == 1 and Q10_CLK[s] == 0:
            prev_qa_n = 1 - qa
            qa = 1 - qa
            new_qa_n = 1 - qa
            if prev_qa_n == 1 and new_qa_n == 0:  # Q'_A falling edge
                prev_qb_n = 1 - qb
                qb = 1 - qb
                new_qb_n = 1 - qb
                if prev_qb_n == 1 and new_qb_n == 0:  # Q'_B falling edge
                    qc = 1 - qc
            edge_states.append((qc, qb, qa))
        qa_l.append(qa)
        qb_l.append(qb)
        qc_l.append(qc)
    return qa_l, qb_l, qc_l, edge_states


def q10_down_figure(solution: bool = False, theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 325
    parts: list[str] = []

    # Left-top: 3-stage down counter schematic (x=10..520, y=10..112)
    parts.append(
        f'<text x="265" y="18" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">'
        f'(a) 3단 비동기 다운 카운터 (74HC76, J=K=1, Q′ → 다음 단 CLK)</text>'
    )
    ff_w, ff_h = 84, 68
    gap = 58
    x0_ff = 68
    y_ff = 30
    names = ["A", "B", "C"]
    for i, nm in enumerate(names):
        x = x0_ff + i * (ff_w + gap)
        parts.append(
            f'<rect x="{x}" y="{y_ff}" width="{ff_w}" height="{ff_h}" fill="{c["surface"]}" '
            f'stroke="{c["ink"]}" stroke-width="1.5" rx="4"/>'
            f'<text x="{x + ff_w/2:.1f}" y="{y_ff + 38}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">FF {nm}</text>'
            f'<text x="{x + 6}" y="{y_ff + 16}" font-size="10" fill="{c["muted"]}">J=1</text>'
            f'<text x="{x + 6}" y="{y_ff + 62}" font-size="10" fill="{c["muted"]}">K=1</text>'
            f'<text x="{x + ff_w - 6}" y="{y_ff + 18}" text-anchor="end" font-size="10.5" font-weight="700" fill="{c["accent"]}">Q{nm}</text>'
            f'<text x="{x + ff_w - 6}" y="{y_ff + 58}" text-anchor="end" font-size="10.5" font-weight="700" fill="{c["danger"]}">Q{nm}′</text>'
            # CLK triangle + bubble
            f'<polygon points="{x},{y_ff+30} {x+8},{y_ff+34} {x},{y_ff+38}" fill="none" stroke="{c["ink"]}" stroke-width="1.2"/>'
            f'<circle cx="{x-3.5}" cy="{y_ff+34}" r="3" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.2"/>'
        )
        if i == 0:
            parts.append(
                f'<line x1="36" y1="{y_ff+34}" x2="{x-6.5}" y2="{y_ff+34}" stroke="{c["ink"]}" stroke-width="1.8"/>'
                f'<text x="32" y="{y_ff+38}" text-anchor="end" font-size="11" font-weight="700" fill="{c["ink"]}">CLK</text>'
            )
        if i < 2:
            nx = x + ff_w + gap
            # Wire from Q' (y_ff+54) to next CLK (y_ff+34)
            mid_x = x + ff_w + gap / 2
            parts.append(
                f'<polyline points="{x+ff_w},{y_ff+54} {mid_x:.1f},{y_ff+54} {mid_x:.1f},{y_ff+34} {nx-6.5},{y_ff+34}" '
                f'fill="none" stroke="{c["danger"]}" stroke-width="1.8"/>'
            )

    # Left-bottom: Waveform grid (CLK, QA, QB, QC)
    wx0 = 66.0
    slot_w = 34.5  # 13 * 34.5 = 448.5 -> 514.5
    wx_end = wx0 + Q10_SLOTS * slot_w
    for s in range(Q10_SLOTS + 1):
        x = wx0 + s * slot_w
        is_edge = (s % 2 == 1) and s < Q10_SLOTS
        if is_edge:
            parts.append(
                f'<line x1="{x:.1f}" y1="118" x2="{x:.1f}" y2="306" '
                f'stroke="{c["accent"]}" stroke-width="1.1" stroke-dasharray="3 3" opacity="0.75"/>'
            )
        else:
            parts.append(
                f'<line x1="{x:.1f}" y1="118" x2="{x:.1f}" y2="306" stroke="{c["grid"]}" stroke-width="0.6"/>'
            )

    # CLK wave
    parts.append(
        f'<text x="58" y="142" text-anchor="end" font-size="11.5" font-weight="700" fill="{c["ink"]}">CLK</text>'
        f'<path d="{_wave_path(Q10_CLK, wx0, slot_w, 124, 148)}" fill="none" stroke="{c["ink"]}" stroke-width="2"/>'
    )
    for k in range(1, 7):
        ex = wx0 + (2 * k - 1) * slot_w
        parts.append(f'<text x="{ex:.1f}" y="114" text-anchor="middle" font-size="9.5" fill="{c["accent"]}">↓{k}</text>')

    qa_l, qb_l, qc_l, _ = compute_q10_down()
    out_rows = [
        ("QA", qa_l, 166, 194, c["accent"]),
        ("QB", qb_l, 214, 242, c["ok"]),
        ("QC", qc_l, 262, 290, c["warn"]),
    ]
    for lbl, lv, y_hi, y_lo, col in out_rows:
        parts.append(
            f'<rect x="{wx0:.1f}" y="{y_hi-3}" width="{wx_end-wx0:.1f}" height="{y_lo-y_hi+6}" '
            f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="0.9" rx="2"/>'
            f'<text x="58" y="{(y_hi+y_lo)/2+4:.1f}" text-anchor="end" font-size="11.5" font-weight="700" fill="{col}">{lbl}</text>'
        )
        if solution:
            parts.append(f'<path d="{_wave_path(lv, wx0, slot_w, y_hi, y_lo)}" fill="none" stroke="{col}" stroke-width="2.3"/>')
        else:
            parts.append(
                f'<line x1="{wx0:.1f}" y1="{y_lo}" x2="{wx0 + 18:.1f}" y2="{y_lo}" stroke="{col}" stroke-width="2"/>'
                f'<text x="{wx0 + 22:.1f}" y="{y_lo - 4}" font-size="9.5" fill="{c["muted"]}">초기 0</text>'
            )

    if solution:
        for k, code in enumerate(["000", "111", "110", "101", "100", "011", "010"]):
            cx = wx0 + (2 * k + 0.5) * slot_w if k == 0 else wx0 + (2 * k) * slot_w
            if k == 0:
                cx = wx0 + 14
            parts.append(
                f'<text x="{cx:.1f}" y="314" text-anchor="middle" font-size="9.5" font-weight="700" fill="{c["muted"]}">{code}</text>'
            )

    # Right panel: FND507 segment layout (digit 9 in solution mode)
    fx, fy = 556, 26
    parts.append(
        f'<rect x="{fx}" y="{fy}" width="188" height="278" fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="1.2" rx="8"/>'
        f'<text x="{fx+94}" y="{fy+22}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">FND507 세그먼트 배치</text>'
        f'<text x="{fx+94}" y="{fy+38}" text-anchor="middle" font-size="10" fill="{c["muted"]}">Common Anode (3·8 = +5V)</text>'
    )
    # 7-segment drawing centered in box
    sx, sy = fx + 62, fy + 64
    seg_w, seg_h = 64, 54
    on_9 = {"a", "b", "c", "f", "g"} if solution else set()

    def seg_style(name: str) -> tuple[str, str]:
        if solution and name in on_9:
            return c["danger"], "1.0"
        return c["line"], "0.9"

    # Horizontal segments: a (top), g (mid), d (bottom)
    for name, yy, lbl_dy in [("a", sy, -7), ("g", sy + seg_h, -6), ("d", sy + 2 * seg_h, 17)]:
        col, op = seg_style(name)
        parts.append(
            f'<rect x="{sx+6}" y="{yy-4}" width="{seg_w-12}" height="8" rx="4" fill="{col}" opacity="{op}"/>'
            f'<text x="{sx+seg_w/2:.1f}" y="{yy+lbl_dy}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">{name}</text>'
        )
    # Vertical segments: f, b (top), e, c (bottom)
    vsegs = [
        ("f", sx, sy + 5, -13),
        ("b", sx + seg_w, sy + 5, 14),
        ("e", sx, sy + seg_h + 5, -13),
        ("c", sx + seg_w, sy + seg_h + 5, 14),
    ]
    for name, xx, yy, lbl_dx in vsegs:
        col, op = seg_style(name)
        parts.append(
            f'<rect x="{xx-4}" y="{yy}" width="8" height="{seg_h-10}" rx="4" fill="{col}" opacity="{op}"/>'
            f'<text x="{xx+lbl_dx}" y="{yy+(seg_h-10)/2+4:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">{name}</text>'
        )

    note_txt = "숫자 9: a·b·c·f·g ON (d·e OFF)" if solution else "7447 데이터시트 숫자 9 기준"
    parts.append(
        f'<text x="{fx+94}" y="{fy+224}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["danger"] if solution else c["muted"]}">{note_txt}</text>'
        f'<text x="{fx+94}" y="{fy+244}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">정정 핀맵: d(10→2), e(9→1)</text>'
        f'<text x="{fx+94}" y="{fy+260}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">Active-Low: ON=L, OFF=H</text>'
    )

    return _svg_wrap(w, h, "\n".join(parts), "3단 비동기 다운 카운터 및 FND507 배치", theme)


# ---------------------------------------------------------------------------
# Q11: 74670 (4x4 16bit SRAM) Dual-Port Block Diagram
# ---------------------------------------------------------------------------
def q11_74670_block(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 230
    parts: list[str] = []

    parts.append(
        f'<text x="380" y="20" text-anchor="middle" font-size="12.5" font-weight="700" fill="{c["ink"]}">'
        f'74670 (4워드 × 4비트 = 16비트 SRAM) 독립 쓰기·읽기 포트 구조</text>'
    )

    # Central IC box
    bx, by, bw, bh = 230, 36, 300, 174
    parts.append(
        f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.8" rx="8"/>'
        f'<text x="{bx+bw/2}" y="{by+24}" text-anchor="middle" font-size="13" font-weight="700" fill="{c["ink"]}">74670 (4×4 Register File)</text>'
    )

    # 4 word slots inside IC
    for row_i, addr in enumerate(["00 (Word 0)", "01 (Word 1)", "10 (Word 2)", "11 (Word 3)"]):
        ry = by + 38 + row_i * 30
        parts.append(
            f'<rect x="{bx+26}" y="{ry}" width="{bw-52}" height="24" fill="{c["bg"]}" stroke="{c["line"]}" stroke-width="1.1" rx="4"/>'
            f'<text x="{bx+36}" y="{ry+16}" font-size="10.5" font-weight="600" fill="{c["muted"]}">{addr}</text>'
            f'<text x="{bx+bw-36}" y="{ry+16}" text-anchor="end" font-size="10.5" font-weight="600" fill="{c["ink"]}">[ b4  b3  b2  b1 ]</text>'
        )

    # Left inputs: Write Port
    left_pins = [
        (by + 30, "D4~D1 (4bit 입력)", c["accent"]),
        (by + 74, "WB, WA (쓰기 주소 2bit)", c["accent"]),
        (by + 122, "GW′ (쓰기 Enable, Active-Low)", c["danger"]),
    ]
    for py, lbl, col in left_pins:
        parts.append(
            f'<line x1="172" y1="{py}" x2="{bx}" y2="{py}" stroke="{col}" stroke-width="2"/>'
            f'<polygon points="{bx},{py} {bx-7},{py-4} {bx-7},{py+4}" fill="{col}"/>'
            f'<text x="166" y="{py+4}" text-anchor="end" font-size="11" font-weight="700" fill="{col}">{lbl}</text>'
        )
    parts.append(
        f'<text x="115" y="{by+152}" text-anchor="middle" font-size="10" fill="{c["muted"]}">GW′=0: 쓰기 허용</text>'
        f'<text x="115" y="{by+167}" text-anchor="middle" font-size="10" fill="{c["muted"]}">GW′=1: 쓰기 무시(유지)</text>'
    )

    # Right outputs/controls: Read Port
    right_pins = [
        (by + 30, "Q4~Q1 (3-State 출력)", c["ok"], True),
        (by + 74, "RB, RA (읽기 주소 2bit)", c["accent"], False),
        (by + 122, "GR′ (읽기 Enable, Active-Low)", c["danger"], False),
    ]
    for py, lbl, col, is_out in right_pins:
        parts.append(f'<line x1="{bx+bw}" y1="{py}" x2="588" y2="{py}" stroke="{col}" stroke-width="2"/>')
        if is_out:
            parts.append(f'<polygon points="588,{py} 581,{py-4} 581,{py+4}" fill="{col}"/>')
        else:
            parts.append(f'<polygon points="{bx+bw},{py} {bx+bw+7},{py-4} {bx+bw+7},{py+4}" fill="{col}"/>')
        parts.append(f'<text x="594" y="{py+4}" font-size="11" font-weight="700" fill="{col}">{lbl}</text>')

    parts.append(
        f'<text x="655" y="{by+152}" text-anchor="middle" font-size="10" fill="{c["muted"]}">GR′=0: 선택 주소 출력</text>'
        f'<text x="655" y="{by+167}" text-anchor="middle" font-size="10" fill="{c["muted"]}">GR′=1: Hi-Z (고임피던스)</text>'
    )

    return _svg_wrap(w, h, "\n".join(parts), "74670 4x4 16bit SRAM 독립 쓰기 읽기 포트 구조도", theme)


# ---------------------------------------------------------------------------
# Q12: 4-bit Weighted DAC Pipeline (7490 -> 7404 -> 7405+1.5k -> Weighted -> LM741 V+)
# ---------------------------------------------------------------------------
def q12_dac_pipeline(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 240
    parts: list[str] = []

    parts.append(
        f'<text x="380" y="19" text-anchor="middle" font-size="12" font-weight="700" fill="{c["ink"]}">'
        f'실험 10 · 4비트 가중 저항 DAC (총 경로 저항 R_D=3k, R_C=6k, R_B=12k, R_A=24kΩ)</text>'
    )

    # Digital source block on far left
    parts.append(
        f'<rect x="16" y="42" width="112" height="148" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.5" rx="6"/>'
        f'<text x="72" y="96" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">7490 → 7404</text>'
        f'<text x="72" y="114" text-anchor="middle" font-size="11" font-weight="700" fill="{c["accent"]}">→ 7405</text>'
        f'<text x="72" y="134" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">(+1.5 kΩ 풀업)</text>'
        f'<text x="72" y="152" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">1=5V, 0=0V</text>'
    )

    # 4 resistor branches converging to summing node V- (x=370, y=108)
    branches = [
        ("VD (MSB)", "RD = 3 kΩ", 58),
        ("VC", "RC = 6 kΩ", 94),
        ("VB", "RB = 12 kΩ", 130),
        ("VA (LSB)", "RA = 24 kΩ", 166),
    ]
    sum_x, sum_y = 374, 108
    for lbl, rlbl, y in branches:
        parts.append(
            f'<line x1="128" y1="{y}" x2="212" y2="{y}" stroke="{c["ink"]}" stroke-width="1.6"/>'
            f'<text x="170" y="{y-5}" text-anchor="middle" font-size="10" font-weight="700" fill="{c["accent"]}">{lbl}</text>'
            f'<rect x="212" y="{y-9}" width="96" height="18" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.4" rx="3"/>'
            f'<text x="260" y="{y+4}" text-anchor="middle" font-size="10" font-weight="600" fill="{c["ink"]}">{rlbl}</text>'
            f'<line x1="308" y1="{y}" x2="{sum_x}" y2="{y}" stroke="{c["ink"]}" stroke-width="1.6"/>'
        )
    # Vertical summing bus
    parts.append(
        f'<line x1="{sum_x}" y1="58" x2="{sum_x}" y2="166" stroke="{c["ink"]}" stroke-width="1.8"/>'
        f'<circle cx="{sum_x}" cy="{sum_y}" r="3.4" fill="{c["danger"]}"/>'
        f'<text x="{sum_x+6}" y="{sum_y-8}" font-size="10.5" font-weight="700" fill="{c["danger"]}">V−</text>'
    )

    # Feedback loop Rf
    parts.append(
        f'<line x1="{sum_x}" y1="{sum_y}" x2="{sum_x}" y2="42" stroke="{c["ink"]}" stroke-width="1.6"/>'
        f'<line x1="{sum_x}" y1="42" x2="466" y2="42" stroke="{c["ink"]}" stroke-width="1.6"/>'
        f'<rect x="466" y="32" width="90" height="20" fill="{c["accent_soft"]}" stroke="{c["accent"]}" stroke-width="1.5" rx="3"/>'
        f'<text x="511" y="46" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["accent"]}">Rf = ?</text>'
        f'<line x1="556" y1="42" x2="626" y2="42" stroke="{c["ink"]}" stroke-width="1.6"/>'
        f'<line x1="626" y1="42" x2="626" y2="128" stroke="{c["ink"]}" stroke-width="1.6"/>'
    )

    # Op-Amp LM741 triangle
    ax, ay = 446, 86
    parts.append(
        f'<line x1="{sum_x}" y1="{sum_y}" x2="{ax}" y2="{sum_y}" stroke="{c["ink"]}" stroke-width="1.6"/>'
        f'<polygon points="{ax},{ay} {ax},{ay+84} {ax+118},{ay+42}" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.8"/>'
        f'<text x="{ax+12}" y="{sum_y+5}" font-size="14" font-weight="700" fill="{c["ink"]}">−</text>'
        f'<text x="{ax+12}" y="{ay+68}" font-size="14" font-weight="700" fill="{c["ink"]}">+</text>'
        f'<text x="{ax+50}" y="{ay+46}" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["ink"]}">LM741</text>'
        # Supply pins note
        f'<text x="{ax+52}" y="{ay+6}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">(7번 +15V)</text>'
        f'<text x="{ax+52}" y="{ay+90}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">(4번 GND)</text>'
        # Output Vo
        f'<line x1="{ax+118}" y1="128" x2="682" y2="128" stroke="{c["ink"]}" stroke-width="1.8"/>'
        f'<circle cx="626" cy="128" r="3" fill="{c["ink"]}"/>'
        f'<circle cx="682" cy="128" r="3.2" fill="{c["ok"]}"/>'
        f'<text x="692" y="132" font-size="13" font-weight="700" fill="{c["ok"]}">Vo</text>'
    )

    # Non-inverting V+ input (pin 3) with optional bias note
    vplus_y = ay + 62
    parts.append(
        f'<line x1="398" y1="{vplus_y}" x2="{ax}" y2="{vplus_y}" stroke="{c["warn"]}" stroke-width="1.6"/>'
        f'<line x1="398" y1="{vplus_y}" x2="398" y2="206" stroke="{c["warn"]}" stroke-width="1.6"/>'
        f'<rect x="332" y="206" width="132" height="24" fill="{c["bg"]}" stroke="{c["warn"]}" stroke-width="1.3" rx="4"/>'
        f'<text x="398" y="222" text-anchor="middle" font-size="10" font-weight="700" fill="{c["warn"]}">V+ (a: 0V / b: 분배기)</text>'
    )

    return _svg_wrap(w, h, "\n".join(parts), "4비트 가중 저항 DAC 반전 가산증폭기 회로도", theme)


ALL_FIGURES = {
    "q08_jk_wave_problem": lambda theme="print": q08_jk_waveform(solution=False, theme=theme),
    "q08_jk_wave_solution": lambda theme="print": q08_jk_waveform(solution=True, theme=theme),
    "q09_shift6_circuit": lambda theme="print": q09_shift6_circuit(theme=theme),
    "q10_down_problem": lambda theme="print": q10_down_figure(solution=False, theme=theme),
    "q10_down_solution": lambda theme="print": q10_down_figure(solution=True, theme=theme),
    "q11_74670_block": lambda theme="print": q11_74670_block(theme=theme),
    "q12_dac_pipeline": lambda theme="print": q12_dac_pipeline(theme=theme),
}
