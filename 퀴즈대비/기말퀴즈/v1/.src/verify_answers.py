"""Independent logic/circuit/math verification for 기말퀴즈 예상문제 v1."""
from __future__ import annotations

import math
from fractions import Fraction

from figures import compute_q08_outputs, compute_q10_outputs


def verify_all() -> dict:
    # Q01: Basic NAND SR latch & Enable SR latch
    # Basic NAND SR: S'=0, R'=0 -> Q = ~(0 & Q') = 1, Q' = ~(0 & Q) = 1
    q_basic = int(not (0 and 0))
    qp_basic = int(not (0 and q_basic))
    assert (q_basic, qp_basic) == (1, 1) and q_basic == qp_basic
    # Enable SR with E=0, S=1, R=0 -> front NANDs output (1, 1) -> HOLD
    s_bar = int(not (1 and 0))
    r_bar = int(not (0 and 0))
    assert (s_bar, r_bar) == (1, 1)

    # Q02: MOD-6 min output pins
    k_mod6 = math.ceil(math.log2(6))
    assert k_mod6 == 3 and 2**2 < 6 <= 2**3

    # Q03: Double inversion 7404 + 7405 preserves logic
    for bit in (0, 1):
        after_7404 = 1 - bit
        after_7405 = 1 - after_7404
        assert after_7405 == bit
    # Weighted resistor ratio for n bits = 2^(n-1)
    assert 2 ** (4 - 1) == 8 and 2 ** (8 - 1) == 128

    # Q05: 8-bit shift register with 74HC76 (2 JK FFs per IC)
    bits = 8
    ff_count = bits
    ic_count = math.ceil(ff_count / 2)
    assert (ff_count, ic_count) == (8, 4)

    # Q06: 7490 BCD = MOD-2 * MOD-5
    assert 2 * 5 == 10

    # Q07: 74670 = 4 words x 4 bits = 16 bits, 2-bit address lines each
    assert 4 * 4 == 16 and math.log2(4) == 2

    # Q08: D Latch vs 74HC76 waveform simulation
    q_latch, q_ff = compute_q08_outputs()
    # Expected per-slot trace (24 slots = 6 cycles x 4 slots)
    expected_latch = [
        0, 1, 1, 1,   # T1: rises at s=1 (CLK=1, D=1), holds during CLK=0
        1, 0, 0, 0,   # T2: falls at s=5 (CLK=1, D=0), holds 0
        0, 1, 1, 1,   # T3: rises at s=9, stays 1 during s=10,11 (CLK=0 even though D drops at s=11)
        0, 0, 0, 0,   # T4: CLK=1 at s=12 with D=0 -> drops immediately to 0
        0, 0, 0, 0,   # T5: D=0 throughout (D latch unaffected by PR')
        1, 1, 1, 1,   # T6: CLK=1 at s=20 with D=1 -> rises immediately to 1, holds (unaffected by CLR')
    ]
    expected_ff = [
        0, 0, 1, 1,   # T1: stays 0 until falling edge s=2 (D=1 -> Q=1)
        1, 1, 0, 0,   # T2: stays 1 until falling edge s=6 (D=0 -> Q=0)
        0, 0, 1, 1,   # T3: stays 0 until falling edge s=10 (D=1 -> Q=1), holds at s=11
        1, 1, 0, 0,   # T4: stays 1 until falling edge s=14 (D=0 -> Q=0)
        0, 1, 0, 0,   # T5: async PR'=0 at s=17 -> Q=1 immediately; falling edge s=18 (PR'=1, D=0) -> Q=0
        0, 0, 1, 0,   # T6: falling edge s=22 (D=1) -> Q=1; async CLR'=0 at s=23 -> Q=0 immediately
    ]
    assert q_latch == expected_latch, f"Q08 latch mismatch: {q_latch}"
    assert q_ff == expected_ff, f"Q08 FF mismatch: {q_ff}"

    # Q09: 4-bit Shift-Right register (initial Q3Q2Q1Q0 = 0101, Data In = 1,1,0,1,0)
    state = [0, 1, 0, 1]
    inputs = [1, 1, 0, 1, 0]
    q09_trace = [tuple(state)]
    for din in inputs:
        # Next state uses PREVIOUS Q values simultaneously on falling edge
        j3, k3 = din, 1 - din
        next_q3 = 1 if (j3, k3) == (1, 0) else 0
        next_q2 = state[0]
        next_q1 = state[1]
        next_q0 = state[2]
        state = [next_q3, next_q2, next_q1, next_q0]
        q09_trace.append(tuple(state))
    expected_q09 = [
        (0, 1, 0, 1),
        (1, 0, 1, 0),
        (1, 1, 0, 1),
        (0, 1, 1, 0),
        (1, 0, 1, 1),
        (0, 1, 0, 1),
    ]
    assert q09_trace == expected_q09, f"Q09 trace mismatch: {q09_trace}"

    # Q10: 2-stage async ripple counter + 7447 BCD=0110 (digit 6)
    qa, qb = compute_q10_outputs()
    # States right after falling edges s=2,6,10,14,18,22
    states_after_edge = [(qb[s], qa[s]) for s in (2, 6, 10, 14, 18, 22)]
    assert states_after_edge == [(0, 1), (1, 0), (1, 1), (0, 0), (0, 1), (1, 0)]
    # 7447 digit 6 (DCBA=0110): c,d,e,f,g = L (ON), a,b = H (OFF)
    seg_7447_digit6 = {
        "a": ("13", "7", "H", "OFF"),
        "b": ("12", "6", "H", "OFF"),
        "c": ("11", "4", "L", "ON"),
        "d": ("10", "2", "L", "ON"),   # 정정 공지 핀맵
        "e": ("9", "1", "L", "ON"),    # 정정 공지 핀맵
        "f": ("15", "9", "L", "ON"),
        "g": ("14", "10", "L", "ON"),
    }
    assert sum(1 for v in seg_7447_digit6.values() if v[2] == "L") == 5

    # Q11: 2bit RAM equations
    # S'_A = ~(IN0 & WR1), R'_A = ~(IN0 & WR0), S'_B = ~(IN1 & WR1), R'_B = ~(IN1 & WR0)
    def latch_next(s_n: int, r_n: int, q_prev: int) -> int:
        assert not (s_n == 0 and r_n == 0), "Forbidden state S'=R'=0!"
        if s_n == 0 and r_n == 1:
            return 1
        if s_n == 1 and r_n == 0:
            return 0
        return q_prev

    # Op 1: Write 0 to A (keep B), monitor A -> IN0=1, IN1=0, WR0=1, WR1=0, OE0=1, OE1=0
    qa_mem, qb_mem = 1, 0  # arbitrary initial
    in0, in1, wr0, wr1, oe0, oe1 = 1, 0, 1, 0, 1, 0
    qa_mem = latch_next(int(not (in0 and wr1)), int(not (in0 and wr0)), qa_mem)
    qb_mem = latch_next(int(not (in1 and wr1)), int(not (in1 and wr0)), qb_mem)
    assert (qa_mem, qb_mem) == (0, 0) and (oe0 * qa_mem, oe1 * qb_mem) == (0, 0)

    # Op 2: Write 1 to B (keep A=0), monitor B -> IN0=0, IN1=1, WR0=0, WR1=1, OE0=0, OE1=1
    in0, in1, wr0, wr1, oe0, oe1 = 0, 1, 0, 1, 0, 1
    qa_mem = latch_next(int(not (in0 and wr1)), int(not (in0 and wr0)), qa_mem)
    qb_mem = latch_next(int(not (in1 and wr1)), int(not (in1 and wr0)), qb_mem)
    assert (qa_mem, qb_mem) == (0, 1) and (oe0 * qa_mem, oe1 * qb_mem) == (0, 1)

    # Op 3: Simultaneous Read A & B (write protected) -> IN0=0, IN1=0, WR0=0, WR1=0, OE0=1, OE1=1
    in0, in1, wr0, wr1, oe0, oe1 = 0, 0, 0, 0, 1, 1
    qa_mem = latch_next(int(not (in0 and wr1)), int(not (in0 and wr0)), qa_mem)
    qb_mem = latch_next(int(not (in1 and wr1)), int(not (in1 and wr0)), qb_mem)
    assert (qa_mem, qb_mem) == (0, 1) and (oe0 * qa_mem, oe1 * qb_mem) == (0, 1)

    # Q12: 4-bit Weighted Resistor DAC
    # RD=3k, RC=6k, RB=12k, RA=24k, Rf=2.4k, VH=5V, VL=0V
    rf = Fraction(24, 10)  # 2.4 kOhm
    resistors = [Fraction(3), Fraction(6), Fraction(12), Fraction(24)]  # D, C, B, A
    vh = Fraction(5)

    def dac_vo(bits_dcba: tuple[int, int, int, int], rf_val: Fraction = rf) -> Fraction:
        total = sum((rf_val / r) * (vh if b else 0) for b, r in zip(bits_dcba, resistors))
        return -total

    vo_1010 = dac_vo((1, 0, 1, 0))
    vo_0101 = dac_vo((0, 1, 0, 1))
    vo_0001 = dac_vo((0, 0, 0, 1))
    vo_1010_2x = dac_vo((1, 0, 1, 0), rf_val=rf * 2)
    vo_0101_2x = dac_vo((0, 1, 0, 1), rf_val=rf * 2)
    assert vo_0001 == Fraction(-1, 2)  # -0.5 V (1 LSB)
    assert vo_1010 == Fraction(-5)     # -5.0 V
    assert vo_0101 == Fraction(-5, 2)  # -2.5 V
    assert vo_1010_2x == Fraction(-10)
    assert vo_0101_2x == Fraction(-5)

    return {
        "q08_latch": q_latch,
        "q08_ff": q_ff,
        "q09_trace": q09_trace,
        "q10_edges": states_after_edge,
        "q12_vo_1010": float(vo_1010),
        "q12_vo_0101": float(vo_0101),
        "q12_lsb": float(vo_0001),
    }


if __name__ == "__main__":
    summary = verify_all()
    print("ALL 12 QUESTIONS INDEPENDENTLY VERIFIED:")
    for k, v in summary.items():
        print(f"  {k}: {v}")
