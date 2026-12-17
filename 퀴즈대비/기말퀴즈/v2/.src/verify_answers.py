"""Independent mathematical & logical verification for 기말퀴즈 예상문제 v2."""
from __future__ import annotations

import math
from figures import compute_q08_output, compute_q10_down


def verify_all() -> None:
    # Q02: 5-bit shift register with Dual JK F/F (74HC76)
    assert math.ceil(5 / 2) == 3

    # Q05: 3-bit AND decoder for 5 (101) & MOD-9 min pins
    matches_5 = [
        (qc, qb, qa)
        for qc in (0, 1)
        for qb in (0, 1)
        for qa in (0, 1)
        if (qc and (not qb) and qa)
    ]
    assert matches_5 == [(1, 0, 1)]
    k_mod9 = next(k for k in range(1, 10) if 2**k >= 9)
    assert k_mod9 == 4

    # Q07: 7405 1.5k pull-up + external series resistor -> total 3k, 6k, 12k, 24k
    pullup = 1.5
    totals = [3.0, 6.0, 12.0, 24.0]
    externals = [t - pullup for t in totals]
    assert externals == [1.5, 4.5, 10.5, 22.5]

    # Q08: Pure 74HC76 JK F/F waveform
    q08 = compute_q08_output()
    expected_q08 = [
        0, 0, 1, 1,   # T1: Set -> 1 at s=2
        1, 1, 1, 1,   # T2: Hold(1) at s=6
        1, 1, 0, 0,   # T3: Toggle -> 0 at s=10
        0, 0, 1, 1,   # T4: Toggle -> 1 at s=14
        1, 1, 0, 1,   # T5: Reset -> 0 at s=18, PR'=0 -> 1 at s=19
        1, 1, 1, 0,   # T6: Hold(1) at s=22, CLR'=0 -> 0 at s=23
    ]
    assert q08 == expected_q08, f"Q08 mismatch: {q08}"

    # Q09: 6-bit Shift-Right trace (init 101100, Data In = 0,1,1,0,1)
    state = [1, 0, 1, 1, 0, 0]
    inputs = [0, 1, 1, 0, 1]
    expected_states = [
        [0, 1, 0, 1, 1, 0],
        [1, 0, 1, 0, 1, 1],
        [1, 1, 0, 1, 0, 1],
        [0, 1, 1, 0, 1, 0],
        [1, 0, 1, 1, 0, 1],
    ]
    for din, exp in zip(inputs, expected_states):
        state = [din] + state[:-1]
        assert state == exp, f"Q09 mismatch: {state} != {exp}"

    # Q10: 3-stage ripple DOWN counter (init 000, 6 falling edges) & 7447 digit 9
    _, _, _, edge_states = compute_q10_down()
    assert edge_states == [
        (1, 1, 1),  # 7
        (1, 1, 0),  # 6
        (1, 0, 1),  # 5
        (1, 0, 0),  # 4
        (0, 1, 1),  # 3
        (0, 1, 0),  # 2
    ], f"Q10 down mismatch: {edge_states}"
    # 7447 digit 9 (1001): a,b,c,f,g = L(ON), d,e = H(OFF)
    seg_9 = {"a": "L", "b": "L", "c": "L", "d": "H", "e": "H", "f": "L", "g": "L"}
    assert [k for k, v in seg_9.items() if v == "L"] == ["a", "b", "c", "f", "g"]
    assert [k for k, v in seg_9.items() if v == "H"] == ["d", "e"]

    # Q11: 74670 4x4 SRAM 5-step trace
    mem = {"00": "0000", "01": "0000", "10": "0000", "11": "0000"}
    steps = [
        # (gw_n, waddr, din, gr_n, raddr, expected_out)
        (0, "01", "1010", 1, "01", "Hi-Z"),
        (0, "10", "0111", 0, "01", "1010"),
        (1, "01", "1111", 0, "10", "0111"),
        (0, "00", "1100", 0, "01", "1010"),
        (1, "11", "0001", 0, "00", "1100"),
    ]
    for gw_n, wa, din, gr_n, ra, exp_out in steps:
        if gw_n == 0:
            mem[wa] = din
        out = "Hi-Z" if gr_n == 1 else mem[ra]
        assert out == exp_out, f"Q11 mismatch: {out} != {exp_out}"
    assert mem == {"00": "1100", "01": "1010", "10": "0111", "11": "0000"}

    # Q11(b): 2bit RAM IN0=1, WR0=1, WR1=0 -> S'_A=1, R'_A=0 -> Reset Q_A=0
    in0, wr0, wr1 = 1, 1, 0
    s_n = 1 - (in0 & wr1)
    r_n = 1 - (in0 & wr0)
    assert (s_n, r_n) == (1, 0)

    # Q12: 4-bit Weighted DAC (RD=3k, RC=6k, RB=12k, RA=24k, VH=5V)
    # 1 LSB = (Rf / 24k) * 5V = 0.25V -> Rf = 1.2k
    rf = 0.25 * 24.0 / 5.0
    assert math.isclose(rf, 1.2, rel_tol=1e-9)

    def dac_vo(bits: tuple[int, int, int, int], r_vals=(3.0, 6.0, 12.0, 24.0), r_f=1.2) -> float:
        return -r_f * sum((5.0 * b) / r for b, r in zip(bits, r_vals))

    assert math.isclose(dac_vo((1, 1, 0, 1)), -3.25, rel_tol=1e-9)
    assert math.isclose(dac_vo((0, 0, 1, 1)), -0.75, rel_tol=1e-9)
    # Normal vs swapped RD/RA for 1000
    v_norm = dac_vo((1, 0, 0, 0))
    v_swap = dac_vo((1, 0, 0, 0), r_vals=(24.0, 6.0, 12.0, 3.0))
    assert math.isclose(v_norm, -2.0, rel_tol=1e-9)
    assert math.isclose(v_swap, -0.25, rel_tol=1e-9)
    assert math.isclose(abs(v_swap) / abs(v_norm), 1 / 8, rel_tol=1e-9)


if __name__ == "__main__":
    verify_all()
    print("verify_answers.py OK")
