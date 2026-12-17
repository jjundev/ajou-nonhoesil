"""Vector SVG generators for 기말퀴즈 예상문제 v1 (print & dark-mode HTML)."""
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
    """Build crisp digital waveform polyline across equal-width slots."""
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
# Q08: D Latch vs 74HC76 (Falling Edge + Async PR'/CLR') Timing Diagram
# 24 slots = 6 clock cycles (4 slots per cycle)
# CLK = 1 on s%4 in (0,1), CLK = 0 on s%4 in (2,3); falling edges at s=2,6,10,14,18,22
# ---------------------------------------------------------------------------
Q08_SLOTS = 24
Q08_CLK = [1 if (s % 4) < 2 else 0 for s in range(Q08_SLOTS)]
Q08_D = [
    0, 1, 1, 1,   # cycle 1 (s=0..3): D rises mid-HIGH at s=1 -> latch=1 at s=1, FF=1 at s=2
    1, 0, 0, 0,   # cycle 2 (s=4..7): D falls mid-HIGH at s=5 -> latch=0 at s=5, FF=0 at s=6
    0, 1, 1, 0,   # cycle 3 (s=8..11): D rises mid-HIGH at s=9, falls mid-LOW at s=11 -> both hold 1 at s=11
    0, 0, 0, 0,   # cycle 4 (s=12..15): CLK=1 at s=12 with D=0 -> latch=0 at s=12, FF=0 at s=14
    0, 0, 0, 0,   # cycle 5 (s=16..19): D=0, PR' pulses LOW at s=17 -> FF=1 at s=17, back to 0 at s=18
    1, 1, 1, 1,   # cycle 6 (s=20..23): D=1, CLR' pulses LOW at s=23 -> latch=1 at s=20, FF=1 at s=22, FF=0 at s=23
]
Q08_PR_N = [0 if s == 17 else 1 for s in range(Q08_SLOTS)]
Q08_CLR_N = [0 if s == 23 else 1 for s in range(Q08_SLOTS)]


def compute_q08_outputs() -> tuple[list[int], list[int]]:
    """Simulate ideal D latch (E=CLK) and falling-edge 74HC76 (J=D, K=~D, async active-low PR'/CLR')."""
    q_latch: list[int] = []
    q_ff: list[int] = []
    ql = 0
    qf = 0
    for s in range(Q08_SLOTS):
        # D latch (active-HIGH enable = CLK, no PR/CLR)
        if Q08_CLK[s] == 1:
            ql = Q08_D[s]
        q_latch.append(ql)

        # 74HC76 falling-edge JK with J=D, K=~D and async active-low PR', CLR'
        if Q08_PR_N[s] == 0 and Q08_CLR_N[s] == 1:
            qf = 1
        elif Q08_CLR_N[s] == 0 and Q08_PR_N[s] == 1:
            qf = 0
        else:
            # Check falling edge entering slot s (previous slot CLK=1, current slot CLK=0)
            if s > 0 and Q08_CLK[s - 1] == 1 and Q08_CLK[s] == 0:
                qf = Q08_D[s]
        q_ff.append(qf)
    return q_latch, q_ff


def q08_waveform(solution: bool = False, theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 355
    x0 = 112.0
    slot_w = 25.0  # 24 * 25 = 600 -> x_end = 712
    x_end = x0 + Q08_SLOTS * slot_w
    parts: list[str] = []

    rows = [
        ("CLK", 34, 64, Q08_CLK, c["ink"]),
        ("D (J=D, K=D′)", 86, 116, Q08_D, c["ink"]),
        ("PR′ (74HC76)", 138, 168, Q08_PR_N, c["danger"]),
        ("CLR′ (74HC76)", 190, 220, Q08_CLR_N, c["danger"]),
        ("Q_latch (D 래치)", 246, 282, None, c["accent"]),
        ("Q_FF (74HC76)", 302, 338, None, c["ok"]),
    ]

    # Top cycle headers & vertical guidelines
    for cyc in range(6):
        cx = x0 + (cyc * 4 + 2) * slot_w
        parts.append(
            f'<text x="{cx:.1f}" y="18" text-anchor="middle" font-size="11" '
            f'font-weight="600" fill="{c["muted"]}">T{cyc+1}</text>'
        )
    for s in range(Q08_SLOTS + 1):
        x = x0 + s * slot_w
        is_fall = s in (2, 6, 10, 14, 18, 22)
        is_cyc = s % 4 == 0
        if is_fall:
            parts.append(
                f'<line x1="{x:.1f}" y1="26" x2="{x:.1f}" y2="344" '
                f'stroke="{c["accent"]}" stroke-width="1.1" stroke-dasharray="4 3" opacity="0.65"/>'
            )
            # Falling edge arrow on CLK
            parts.append(
                f'<polygon points="{x-4:.1f},46 {x+4:.1f},46 {x:.1f},54" fill="{c["accent"]}"/>'
            )
        elif is_cyc:
            parts.append(
                f'<line x1="{x:.1f}" y1="26" x2="{x:.1f}" y2="344" '
                f'stroke="{c["grid"]}" stroke-width="0.9"/>'
            )
        else:
            parts.append(
                f'<line x1="{x:.1f}" y1="26" x2="{x:.1f}" y2="344" '
                f'stroke="{c["grid"]}" stroke-width="0.5" stroke-dasharray="2 3" opacity="0.7"/>'
            )

    # Highlight async pulse columns lightly
    for s_async, lbl in ((17, "PR′=0"), (23, "CLR′=0")):
        xa = x0 + s_async * slot_w
        parts.append(
            f'<rect x="{xa:.1f}" y="132" width="{slot_w:.1f}" height="212" '
            f'fill="{c["danger"]}" opacity="0.08"/>'
        )
        parts.append(
            f'<text x="{xa + slot_w/2:.1f}" y="130" text-anchor="middle" font-size="9.5" '
            f'font-weight="700" fill="{c["danger"]}">{lbl}</text>'
        )

    # Answer boxes background for output rows
    for y_hi, y_lo in ((246, 282), (302, 338)):
        parts.append(
            f'<rect x="{x0:.1f}" y="{y_hi-4}" width="{x_end-x0:.1f}" height="{y_lo-y_hi+8}" '
            f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="0.9" rx="3"/>'
        )
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y_hi}" x2="{x_end:.1f}" y2="{y_hi}" '
            f'stroke="{c["grid"]}" stroke-width="0.6" stroke-dasharray="2 2"/>'
        )
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y_lo}" x2="{x_end:.1f}" y2="{y_lo}" '
            f'stroke="{c["grid"]}" stroke-width="0.6" stroke-dasharray="2 2"/>'
        )
        parts.append(f'<text x="{x0-6:.1f}" y="{y_hi+4}" text-anchor="end" font-size="9" fill="{c["muted"]}">1</text>')
        parts.append(f'<text x="{x0-6:.1f}" y="{y_lo+3}" text-anchor="end" font-size="9" fill="{c["muted"]}">0</text>')

    q_latch, q_ff = compute_q08_outputs()

    for idx, (label, y_hi, y_lo, levels, color) in enumerate(rows):
        ymid = (y_hi + y_lo) / 2 + 4
        parts.append(
            f'<text x="10" y="{ymid:.1f}" font-size="11.5" font-weight="700" fill="{c["ink"]}">{label}</text>'
        )
        if levels is not None:
            d_path = _wave_path(levels, x0, slot_w, y_hi, y_lo)
            parts.append(f'<path d="{d_path}" fill="none" stroke="{color}" stroke-width="2.1"/>')
        elif solution:
            sol_lv = q_latch if idx == 4 else q_ff
            d_path = _wave_path(sol_lv, x0, slot_w, y_hi, y_lo)
            parts.append(f'<path d="{d_path}" fill="none" stroke="{color}" stroke-width="2.4"/>')
        else:
            # Show initial level 0 at t=0
            parts.append(
                f'<text x="{x0+6:.1f}" y="{y_lo-3}" font-size="9.5" fill="{c["muted"]}">초기 0</text>'
            )

    title = "D 래치와 74HC76 출력 파형 정답" if solution else "D 래치와 74HC76 입력 파형 및 출력 작도 격자"
    return _svg_wrap(w, h, "".join(parts), title, theme)


# ---------------------------------------------------------------------------
# Q09: 4-bit Shift-Right Register (4x JK F/F, 74HC76)
# ---------------------------------------------------------------------------
def q09_shift_circuit(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 230
    parts: list[str] = []

    # 4 FF boxes: FF3 (Q3) -> FF2 (Q2) -> FF1 (Q1) -> FF0 (Q0)
    xs = [170, 320, 470, 620]
    bw, bh = 86, 108
    by = 48

    # Data In + Inverter for K3
    parts.append(f'<text x="16" y="76" font-size="12" font-weight="700" fill="{c["accent"]}">Data In</text>')
    # Main line to J3
    parts.append(f'<line x1="66" y1="72" x2="{xs[0]}" y2="72" stroke="{c["ink"]}" stroke-width="1.8"/>')
    # Branch down to inverter
    parts.append(f'<circle cx="84" cy="72" r="3" fill="{c["ink"]}"/>')
    parts.append(f'<polyline points="84,72 84,132 104,132" fill="none" stroke="{c["ink"]}" stroke-width="1.8"/>')
    # Inverter triangle + bubble
    parts.append(
        f'<polygon points="104,120 104,144 128,132" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.7"/>'
    )
    parts.append(f'<circle cx="132" cy="132" r="4" fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.7"/>')
    parts.append(f'<line x1="136" y1="132" x2="{xs[0]}" y2="132" stroke="{c["ink"]}" stroke-width="1.8"/>')

    # Common CLK bus along bottom
    clk_y = 198
    parts.append(f'<text x="20" y="{clk_y+4}" font-size="12" font-weight="700" fill="{c["danger"]}">CLK</text>')
    parts.append(f'<line x1="56" y1="{clk_y}" x2="{xs[-1]-14}" y2="{clk_y}" stroke="{c["danger"]}" stroke-width="1.8"/>')

    names = [("FF3", "Q3"), ("FF2", "Q2"), ("FF1", "Q1"), ("FF0", "Q0")]
    for idx, (x, (ff_name, q_name)) in enumerate(zip(xs, names)):
        # Box
        parts.append(
            f'<rect x="{x}" y="{by}" width="{bw}" height="{bh}" rx="6" '
            f'fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.8"/>'
        )
        parts.append(
            f'<text x="{x+bw/2}" y="{by+18}" text-anchor="middle" font-size="11" '
            f'font-weight="700" fill="{c["muted"]}">{ff_name}</text>'
        )
        # J, CLK, K labels on left
        parts.append(f'<text x="{x+10}" y="76" font-size="11.5" font-weight="700" fill="{c["ink"]}">J</text>')
        parts.append(f'<text x="{x+10}" y="136" font-size="11.5" font-weight="700" fill="{c["ink"]}">K</text>')
        # Clock triangle + falling-edge bubble at left mid (y=102)
        parts.append(f'<polygon points="{x},96 {x+10},102 {x},108" fill="none" stroke="{c["danger"]}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{x-4}" cy="102" r="3.5" fill="{c["bg"]}" stroke="{c["danger"]}" stroke-width="1.5"/>')
        # Tap from CLK bus up to bubble
        tap_x = x - 14
        parts.append(f'<circle cx="{tap_x}" cy="{clk_y}" r="3" fill="{c["danger"]}"/>')
        parts.append(
            f'<polyline points="{tap_x},{clk_y} {tap_x},102 {x-7.5},102" '
            f'fill="none" stroke="{c["danger"]}" stroke-width="1.6"/>'
        )
        # Q, Q' labels on right
        parts.append(f'<text x="{x+bw-10}" y="76" text-anchor="end" font-size="11.5" font-weight="700" fill="{c["ink"]}">Q</text>')
        parts.append(f'<text x="{x+bw-10}" y="136" text-anchor="end" font-size="11.5" font-weight="700" fill="{c["ink"]}">Q′</text>')

        # Top Q tap arrow + label
        q_tap_x = x + bw + 20
        parts.append(f'<line x1="{x+bw}" y1="72" x2="{q_tap_x}" y2="72" stroke="{c["ink"]}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{q_tap_x}" cy="72" r="2.8" fill="{c["accent"]}"/>')
        parts.append(f'<line x1="{q_tap_x}" y1="72" x2="{q_tap_x}" y2="30" stroke="{c["accent"]}" stroke-width="1.6"/>')
        parts.append(
            f'<text x="{q_tap_x}" y="22" text-anchor="middle" font-size="12" font-weight="700" fill="{c["accent"]}">{q_name}</text>'
        )

        # Inter-stage Q->J and Q'->K
        if idx < 3:
            nx = xs[idx + 1]
            parts.append(f'<line x1="{q_tap_x}" y1="72" x2="{nx}" y2="72" stroke="{c["ink"]}" stroke-width="1.8"/>')
            parts.append(f'<line x1="{x+bw}" y1="132" x2="{nx}" y2="132" stroke="{c["ink"]}" stroke-width="1.8"/>')

    # Note at bottom right
    parts.append(
        f'<text x="{w-14}" y="218" text-anchor="end" font-size="10.5" fill="{c["muted"]}">'
        f'※ 모든 플립플롭은 하강 엣지 74HC76, PR′ = CLR′ = HIGH(1) 고정</text>'
    )
    return _svg_wrap(w, h, "".join(parts), "74HC76 4비트 Shift-Right 레지스터 회로도", theme)


# ---------------------------------------------------------------------------
# Q10: 2-stage Async Ripple Counter (74HC76) + Waveform + FND507 segment labels
# ---------------------------------------------------------------------------
Q10_CYCLES = 6
Q10_SLOTS = 24  # 4 slots per cycle; falling edges at s=2,6,10,14,18,22
Q10_CLK = [1 if (s % 4) < 2 else 0 for s in range(Q10_SLOTS)]


def compute_q10_outputs() -> tuple[list[int], list[int]]:
    qa_list: list[int] = []
    qb_list: list[int] = []
    qa, qb = 0, 0
    for s in range(Q10_SLOTS):
        if s > 0 and Q10_CLK[s - 1] == 1 and Q10_CLK[s] == 0:
            prev_qa = qa
            qa ^= 1
            if prev_qa == 1 and qa == 0:  # QA falling edge triggers QB
                qb ^= 1
        qa_list.append(qa)
        qb_list.append(qb)
    return qa_list, qb_list


def q10_ripple_figure(solution: bool = False, theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 325
    parts: list[str] = []

    # Top-left: 2-stage ripple counter circuit (x=10..500, y=8..132)
    # VCC rail for J=K=1
    parts.append(f'<text x="20" y="24" font-size="11" font-weight="700" fill="{c["ok"]}">+5V (HIGH)</text>')
    parts.append(f'<line x1="88" y1="20" x2="310" y2="20" stroke="{c["ok"]}" stroke-width="1.6"/>')

    # FF_A and FF_B boxes
    for i, (bx, lbl, qlbl) in enumerate([(105, "FF_A (74HC76)", "QA"), (305, "FF_B (74HC76)", "QB")]):
        parts.append(
            f'<rect x="{bx}" y="38" width="110" height="82" rx="6" '
            f'fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.7"/>'
        )
        parts.append(
            f'<text x="{bx+55}" y="54" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["muted"]}">{lbl}</text>'
        )
        # J, K tied to +5V
        parts.append(f'<text x="{bx+10}" y="66" font-size="10.5" font-weight="700" fill="{c["ink"]}">J</text>')
        parts.append(f'<text x="{bx+10}" y="108" font-size="10.5" font-weight="700" fill="{c["ink"]}">K</text>')
        parts.append(f'<polyline points="{bx-16},20 {bx-16},62 {bx},62" fill="none" stroke="{c["ok"]}" stroke-width="1.5"/>')
        parts.append(f'<polyline points="{bx-16},62 {bx-16},104 {bx},104" fill="none" stroke="{c["ok"]}" stroke-width="1.5"/>')
        parts.append(f'<circle cx="{bx-16}" cy="20" r="2.8" fill="{c["ok"]}"/>')
        parts.append(f'<circle cx="{bx-16}" cy="62" r="2.5" fill="{c["ok"]}"/>')
        # Falling edge CLK bubble at y=83
        parts.append(f'<polygon points="{bx},77 {bx+9},83 {bx},89" fill="none" stroke="{c["danger"]}" stroke-width="1.3"/>')
        parts.append(f'<circle cx="{bx-4}" cy="83" r="3.2" fill="{c["bg"]}" stroke="{c["danger"]}" stroke-width="1.4"/>')
        # Q output
        parts.append(f'<text x="{bx+100}" y="66" text-anchor="end" font-size="11" font-weight="700" fill="{c["ink"]}">Q</text>')
        parts.append(f'<line x1="{bx+110}" y1="62" x2="{bx+152}" y2="62" stroke="{c["accent"]}" stroke-width="1.8"/>')
        parts.append(f'<text x="{bx+156}" y="56" font-size="11.5" font-weight="700" fill="{c["accent"]}">{qlbl}</text>')
        if i == 0:
            # CLK input to FF_A
            parts.append(f'<text x="16" y="87" font-size="11.5" font-weight="700" fill="{c["danger"]}">CLK</text>')
            parts.append(f'<line x1="48" y1="83" x2="{bx-7.5}" y2="83" stroke="{c["danger"]}" stroke-width="1.7"/>')
            # QA -> CLK_B
            parts.append(f'<circle cx="{bx+142}" cy="62" r="3" fill="{c["accent"]}"/>')
            parts.append(
                f'<polyline points="{bx+142},62 {bx+142},83 {305-7.5},83" '
                f'fill="none" stroke="{c["accent"]}" stroke-width="1.7"/>'
            )

    # Top-right: 7-segment reference diagram (x=530..745, y=8..134)
    parts.append(
        f'<rect x="530" y="8" width="215" height="124" rx="6" '
        f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="1.2"/>'
    )
    parts.append(
        f'<text x="637" y="23" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["muted"]}">FND507 세그먼트 배치</text>'
    )
    # Draw 7 segments (for solution, highlight 6 = c,d,e,f,g!)
    on_segs = {"c", "d", "e", "f", "g"} if solution else set()
    sx, sy = 606, 44
    segs = [
        ("a", sx + 8, sy, 46, 6, sx + 31, sy - 5),
        ("b", sx + 55, sy + 6, 6, 28, sx + 70, sy + 24),
        ("c", sx + 55, sy + 40, 6, 28, sx + 70, sy + 58),
        ("d", sx + 8, sy + 68, 46, 6, sx + 31, sy + 85),
        ("e", sx, sy + 40, 6, 28, sx - 10, sy + 58),
        ("f", sx, sy + 6, 6, 28, sx - 10, sy + 24),
        ("g", sx + 8, sy + 34, 46, 6, sx + 31, sy + 31),
    ]
    for name, rx, ry, rw, rh, lx, ly in segs:
        fill = c["danger"] if name in on_segs else c["line"]
        parts.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="3" fill="{fill}"/>')
        parts.append(
            f'<text x="{lx}" y="{ly}" text-anchor="middle" font-size="10" font-weight="700" '
            f'fill="{c["danger"] if name in on_segs else c["ink"]}">{name}</text>'
        )

    # Bottom: Waveform panel (y=142..318)
    x0 = 96.0
    slot_w = 26.0  # 24 * 26 = 624 -> 720
    x_end = x0 + Q10_SLOTS * slot_w
    for cyc in range(Q10_CYCLES):
        cx = x0 + (cyc * 4 + 2) * slot_w
        parts.append(
            f'<text x="{cx:.1f}" y="154" text-anchor="middle" font-size="10.5" font-weight="600" fill="{c["muted"]}">#{cyc+1}</text>'
        )
    for s in range(Q10_SLOTS + 1):
        x = x0 + s * slot_w
        if s in (2, 6, 10, 14, 18, 22):
            parts.append(
                f'<line x1="{x:.1f}" y1="160" x2="{x:.1f}" y2="314" '
                f'stroke="{c["danger"]}" stroke-width="1.1" stroke-dasharray="4 3" opacity="0.6"/>'
            )
            parts.append(f'<polygon points="{x-3.5:.1f},176 {x+3.5:.1f},176 {x:.1f},184" fill="{c["danger"]}"/>')
        elif s % 4 == 0:
            parts.append(f'<line x1="{x:.1f}" y1="160" x2="{x:.1f}" y2="314" stroke="{c["grid"]}" stroke-width="0.8"/>')

    # CLK row
    parts.append(f'<text x="16" y="185" font-size="11.5" font-weight="700" fill="{c["ink"]}">CLK</text>')
    parts.append(
        f'<path d="{_wave_path(Q10_CLK, x0, slot_w, 166, 196)}" fill="none" stroke="{c["ink"]}" stroke-width="2.0"/>'
    )

    qa, qb = compute_q10_outputs()
    for lbl, y_hi, y_lo, lv, col in [
        ("QA (LSB)", 214, 248, qa, c["accent"]),
        ("QB (MSB)", 268, 302, qb, c["ok"]),
    ]:
        parts.append(f'<text x="16" y="{(y_hi+y_lo)/2+4:.1f}" font-size="11.5" font-weight="700" fill="{c["ink"]}">{lbl}</text>')
        parts.append(
            f'<rect x="{x0:.1f}" y="{y_hi-4}" width="{x_end-x0:.1f}" height="{y_lo-y_hi+8}" '
            f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="0.9" rx="3"/>'
        )
        parts.append(f'<text x="{x0-6:.1f}" y="{y_hi+4}" text-anchor="end" font-size="9" fill="{c["muted"]}">1</text>')
        parts.append(f'<text x="{x0-6:.1f}" y="{y_lo+3}" text-anchor="end" font-size="9" fill="{c["muted"]}">0</text>')
        if solution:
            parts.append(f'<path d="{_wave_path(lv, x0, slot_w, y_hi, y_lo)}" fill="none" stroke="{col}" stroke-width="2.4"/>')
        else:
            parts.append(f'<text x="{x0+6:.1f}" y="{y_lo-3}" font-size="9.5" fill="{c["muted"]}">초기 0</text>')

    title = "2단 비동기 카운터 파형 정답과 FND507 숫자 6 점등" if solution else "2단 비동기 카운터 회로도와 파형 격자 및 FND507 배치"
    return _svg_wrap(w, h, "".join(parts), title, theme)


# ---------------------------------------------------------------------------
# Q11: 2bit RAM (A/B part, 74HC00 + 74HC03 open-drain + 10k pull-up)
# ---------------------------------------------------------------------------
def q11_ram2bit_circuit(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 290
    parts: list[str] = []

    # Shared WR1 / WR0 buses on left
    parts.append(f'<text x="14" y="34" font-size="11" font-weight="700" fill="{c["accent"]}">WR1 (1 쓰기)</text>')
    parts.append(f'<text x="14" y="54" font-size="11" font-weight="700" fill="{c["danger"]}">WR0 (0 쓰기)</text>')
    parts.append(f'<line x1="100" y1="30" x2="100" y2="215" stroke="{c["accent"]}" stroke-width="1.8"/>')
    parts.append(f'<line x1="122" y1="50" x2="122" y2="250" stroke="{c["danger"]}" stroke-width="1.8"/>')
    parts.append(f'<line x1="88" y1="30" x2="100" y2="30" stroke="{c["accent"]}" stroke-width="1.8"/>')
    parts.append(f'<line x1="88" y1="50" x2="122" y2="50" stroke="{c["danger"]}" stroke-width="1.8"/>')

    def draw_cell(y_top: int, name: str, in_lbl: str, oe_lbl: str, out_lbl: str, q_lbl: str) -> None:
        # Outer dashed cell box
        parts.append(
            f'<rect x="148" y="{y_top}" width="594" height="114" rx="8" '
            f'fill="{c["surface"]}" stroke="{c["line"]}" stroke-width="1.2" stroke-dasharray="5 3"/>'
        )
        parts.append(
            f'<text x="160" y="{y_top+18}" font-size="11.5" font-weight="800" fill="{c["ink"]}">{name}</text>'
        )

        # IN line
        y_in = y_top + 60
        parts.append(f'<text x="14" y="{y_in+4}" font-size="11.5" font-weight="700" fill="{c["ink"]}">{in_lbl}</text>')
        parts.append(f'<line x1="56" y1="{y_in}" x2="210" y2="{y_in}" stroke="{c["ink"]}" stroke-width="1.8"/>')

        # Front gating block (74HC00 Enable NAND x2)
        parts.append(
            f'<rect x="210" y="{y_top+26}" width="116" height="72" rx="5" '
            f'fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.6"/>'
        )
        parts.append(
            f'<text x="268" y="{y_top+50}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["ink"]}">쓰기 게이트</text>'
        )
        parts.append(
            f'<text x="268" y="{y_top+66}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">S′ = (IN·WR1)′</text>'
        )
        parts.append(
            f'<text x="268" y="{y_top+81}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">R′ = (IN·WR0)′</text>'
        )

        # WR1 & WR0 taps into front gating
        y_w1 = y_top + 40
        y_w0 = y_top + 82
        parts.append(f'<circle cx="100" cy="{y_w1}" r="3" fill="{c["accent"]}"/>')
        parts.append(f'<line x1="100" y1="{y_w1}" x2="210" y2="{y_w1}" stroke="{c["accent"]}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="122" cy="{y_w0}" r="3" fill="{c["danger"]}"/>')
        parts.append(f'<line x1="122" y1="{y_w0}" x2="210" y2="{y_w0}" stroke="{c["danger"]}" stroke-width="1.6"/>')

        # S' and R' lines to SR Latch
        parts.append(f'<line x1="326" y1="{y_w1}" x2="366" y2="{y_w1}" stroke="{c["ink"]}" stroke-width="1.6"/>')
        parts.append(f'<line x1="326" y1="{y_w0}" x2="366" y2="{y_w0}" stroke="{c["ink"]}" stroke-width="1.6"/>')
        parts.append(f'<text x="346" y="{y_w1-5}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">S′</text>')
        parts.append(f'<text x="346" y="{y_w0-5}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">R′</text>')

        # NAND SR Latch block (74HC00)
        parts.append(
            f'<rect x="366" y="{y_top+26}" width="114" height="72" rx="5" '
            f'fill="{c["bg"]}" stroke="{c["ink"]}" stroke-width="1.6"/>'
        )
        parts.append(
            f'<text x="423" y="{y_top+52}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["ink"]}">NAND SR 래치</text>'
        )
        parts.append(
            f'<text x="423" y="{y_top+68}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">74HC00 (저장 {q_lbl})</text>'
        )
        parts.append(
            f'<text x="423" y="{y_top+84}" text-anchor="middle" font-size="9.5" fill="{c["accent"]}">출력: {q_lbl} / {q_lbl}′</text>'
        )

        # Output stage: 74HC03 Open-Drain + 10k pull-up
        parts.append(f'<line x1="480" y1="{y_top+52}" x2="532" y2="{y_top+52}" stroke="{c["ink"]}" stroke-width="1.6"/>')
        parts.append(f'<text x="506" y="{y_top+46}" text-anchor="middle" font-size="9.5" fill="{c["muted"]}">{q_lbl}</text>')

        parts.append(
            f'<rect x="532" y="{y_top+32}" width="108" height="60" rx="5" '
            f'fill="{c["bg"]}" stroke="{c["ok"]}" stroke-width="1.7"/>'
        )
        parts.append(
            f'<text x="586" y="{y_top+54}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["ok"]}">74HC03</text>'
        )
        parts.append(
            f'<text x="586" y="{y_top+70}" text-anchor="middle" font-size="9.2" fill="{c["muted"]}">Open-Drain</text>'
        )
        parts.append(
            f'<text x="586" y="{y_top+84}" text-anchor="middle" font-size="9" fill="{c["muted"]}">OUT = OE·Q</text>'
        )

        # OE line into bottom of 74HC03
        parts.append(f'<text x="504" y="{y_top+106}" text-anchor="end" font-size="10.5" font-weight="700" fill="{c["ok"]}">{oe_lbl}</text>')
        parts.append(
            f'<polyline points="508,{y_top+102} 520,{y_top+102} 520,{y_top+76} 532,{y_top+76}" '
            f'fill="none" stroke="{c["ok"]}" stroke-width="1.6"/>'
        )

        # Output line + 10k pull-up to +5V
        y_out = y_top + 62
        parts.append(f'<line x1="640" y1="{y_out}" x2="696" y2="{y_out}" stroke="{c["ink"]}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="670" cy="{y_out}" r="3" fill="{c["ink"]}"/>')
        # Pull-up resistor vertical
        parts.append(f'<line x1="670" y1="{y_out}" x2="670" y2="{y_top+46}" stroke="{c["ink"]}" stroke-width="1.5"/>')
        parts.append(
            f'<rect x="664" y="{y_top+24}" width="12" height="22" rx="2" '
            f'fill="{c["bg"]}" stroke="{c["warn"]}" stroke-width="1.5"/>'
        )
        parts.append(f'<line x1="670" y1="{y_top+24}" x2="670" y2="{y_top+14}" stroke="{c["ink"]}" stroke-width="1.5"/>')
        parts.append(f'<text x="670" y="{y_top+11}" text-anchor="middle" font-size="9.5" font-weight="700" fill="{c["warn"]}">+5V</text>')
        parts.append(f'<text x="680" y="{y_top+38}" font-size="9" font-weight="700" fill="{c["warn"]}">10kΩ</text>')
        parts.append(f'<text x="702" y="{y_out+4}" font-size="11.5" font-weight="800" fill="{c["ink"]}">{out_lbl}</text>')

    draw_cell(22, "A part (0번 셀)", "IN0", "OE0", "OUT0", "QA")
    draw_cell(154, "B part (1번 셀)", "IN1", "OE1", "OUT1", "QB")

    return _svg_wrap(w, h, "".join(parts), "실험 9 2bit RAM (A/B part 및 74HC03 오픈드레인 출력부) 구조도", theme)


# ---------------------------------------------------------------------------
# Q12: 4-bit Weighted Resistor DAC (Inverting Summing Amp)
# ---------------------------------------------------------------------------
def q12_dac_circuit(theme: str = "print") -> str:
    c = _p(theme)
    w, h = 760, 265
    parts: list[str] = []

    # 4 input branches: VD (MSB, 3k), VC (6k), VB (12k), VA (LSB, 24k)
    branches = [
        ("VD (MSB, 2³)", "RD = 3 kΩ", 52),
        ("VC (2²)", "RC = 6 kΩ", 102),
        ("VB (2¹)", "RB = 12 kΩ", 152),
        ("VA (LSB, 2⁰)", "RA = 24 kΩ", 202),
    ]
    x_sum = 345
    for lbl, rlbl, y in branches:
        parts.append(f'<text x="16" y="{y+4}" font-size="11.5" font-weight="700" fill="{c["ink"]}">{lbl}</text>')
        parts.append(f'<line x1="126" y1="{y}" x2="180" y2="{y}" stroke="{c["ink"]}" stroke-width="1.8"/>')
        parts.append(
            f'<rect x="180" y="{y-11}" width="92" height="22" rx="3" '
            f'fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="1.6"/>'
        )
        parts.append(
            f'<text x="226" y="{y+4}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["accent"]}">{rlbl}</text>'
        )
        parts.append(f'<line x1="272" y1="{y}" x2="{x_sum}" y2="{y}" stroke="{c["ink"]}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{x_sum}" cy="{y}" r="2.8" fill="{c["ink"]}"/>')

    # Vertical summing node bus
    parts.append(f'<line x1="{x_sum}" y1="52" x2="{x_sum}" y2="202" stroke="{c["ink"]}" stroke-width="2"/>')
    # Label virtual ground node V-
    y_inv = 127
    parts.append(f'<line x1="{x_sum}" y1="{y_inv}" x2="430" y2="{y_inv}" stroke="{c["ink"]}" stroke-width="2"/>')
    parts.append(f'<circle cx="385" cy="{y_inv}" r="3.2" fill="{c["danger"]}"/>')
    parts.append(f'<text x="385" y="{y_inv+18}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{c["danger"]}">V− (2번)</text>')

    # Feedback path over Op-Amp
    y_fb = 36
    parts.append(f'<polyline points="385,{y_inv} 385,{y_fb} 455,{y_fb}" fill="none" stroke="{c["ink"]}" stroke-width="1.8"/>')
    parts.append(
        f'<rect x="455" y="{y_fb-12}" width="104" height="24" rx="3" '
        f'fill="{c["surface"]}" stroke="{c["danger"]}" stroke-width="1.7"/>'
    )
    parts.append(
        f'<text x="507" y="{y_fb+4}" text-anchor="middle" font-size="11" font-weight="700" fill="{c["danger"]}">Rf = 2.4 kΩ</text>'
    )
    parts.append(f'<polyline points="559,{y_fb} 628,{y_fb} 628,150" fill="none" stroke="{c["ink"]}" stroke-width="1.8"/>')

    # Op-Amp triangle (LM741)
    parts.append(
        f'<polygon points="430,96 430,204 576,150" fill="{c["surface"]}" stroke="{c["ink"]}" stroke-width="2"/>'
    )
    parts.append(f'<text x="444" y="132" font-size="16" font-weight="800" fill="{c["ink"]}">−</text>')
    parts.append(f'<text x="443" y="178" font-size="15" font-weight="800" fill="{c["ink"]}">+</text>')
    parts.append(f'<text x="495" y="154" text-anchor="middle" font-size="11.5" font-weight="700" fill="{c["muted"]}">LM741</text>')

    # Non-inverting input V+ (3번) -> GND for (a)
    y_noninv = 173
    parts.append(f'<polyline points="430,{y_noninv} 395,{y_noninv} 395,222" fill="none" stroke="{c["ink"]}" stroke-width="1.8"/>')
    # GND symbol
    parts.append(f'<line x1="380" y1="222" x2="410" y2="222" stroke="{c["ink"]}" stroke-width="2"/>')
    parts.append(f'<line x1="386" y1="228" x2="404" y2="228" stroke="{c["ink"]}" stroke-width="1.7"/>')
    parts.append(f'<line x1="391" y1="234" x2="399" y2="234" stroke="{c["ink"]}" stroke-width="1.5"/>')
    parts.append(f'<text x="415" y="220" font-size="10" fill="{c["muted"]}">V+ (3번) = GND (소문항 a 기준)</text>')

    # Output Vo (6번)
    parts.append(f'<line x1="576" y1="150" x2="672" y2="150" stroke="{c["ink"]}" stroke-width="2"/>')
    parts.append(f'<circle cx="628" cy="150" r="3.2" fill="{c["ink"]}"/>')
    parts.append(f'<circle cx="672" cy="150" r="4" fill="{c["bg"]}" stroke="{c["accent"]}" stroke-width="2"/>')
    parts.append(f'<text x="684" y="155" font-size="13.5" font-weight="800" fill="{c["accent"]}">Vo (6번)</text>')

    # Bottom caption
    parts.append(
        f'<text x="{w-14}" y="254" text-anchor="end" font-size="10" fill="{c["muted"]}">'
        f'※ 논리 1 = 5 V, 논리 0 = 0 V (저항비 RD:RC:RB:RA = 1:2:4:8)</text>'
    )
    return _svg_wrap(w, h, "".join(parts), "4비트 가중 저항 DAC 반전 가산증폭기 회로도", theme)


ALL_FIGURES = {
    "q08_wave_problem": lambda theme: q08_waveform(solution=False, theme=theme),
    "q08_wave_solution": lambda theme: q08_waveform(solution=True, theme=theme),
    "q09_shift_circuit": lambda theme: q09_shift_circuit(theme=theme),
    "q10_ripple_problem": lambda theme: q10_ripple_figure(solution=False, theme=theme),
    "q10_ripple_solution": lambda theme: q10_ripple_figure(solution=True, theme=theme),
    "q11_ram2bit_circuit": lambda theme: q11_ram2bit_circuit(theme=theme),
    "q12_dac_circuit": lambda theme: q12_dac_circuit(theme=theme),
}
