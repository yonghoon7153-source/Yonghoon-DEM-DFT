"""cx04 — edge inputs for D1 / D2 / §4: empty band (0/0), knife-edge float order, D1 row-time
misalignment, §4-3 control quantity mismatch.  Synthetic numbers only (no run values)."""
import itertools
import math
import warnings
from fractions import Fraction

import numpy as np

import fdcommon as fc


def part_a_empty_band():
    out = ["[a] empty band / zero denominator"]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        S = np.float64(0.0) / np.float64(0.0)  # no point with 0 <= g <= 0.10 (lid lifted at hold end)
    out.append(f"  S_0.10 = 0/0 -> {S!r}; |dS| >= 0.025 -> {abs(S - 0.05) >= 0.025}; |dS| < 0.025 -> {abs(S - 0.05) < 0.025}")
    res = fc.classify(dict(dmid202=0.03, eps101=[0.0], nflip202=0, nflip101=0, dS010_202=S - 0.05,
                           dS010_101=0.0, dSR0_202=S, dSR0_101=0.0))
    out.append(f"  coded as written -> (ii) {res['ii']} · (iii) {res['iii']} · (iv) {res['iv']}  "
               "(an undefined measure silently becomes '미충족' -> (iv); the draft names no 0/0 rule)")
    try:
        _ = 0.0 / 0.0
    except ZeroDivisionError as exc:
        out.append(f"  pure-python float: ZeroDivisionError ({exc}) -> crash path instead; implementation decides")
    return out


def part_b_knife_edge():
    out = ["[b] knife edge: three 4-decimal mid rows per grid, decimal Delta_mid exactly 0.0250"]
    found = []
    base12 = [0.5300, 0.5312, 0.5291]
    for k in range(0, 400):
        d = Fraction(k, 10000)
        r12 = [Fraction(int(round(x * 10000)), 10000) for x in base12]
        r14 = [r12[0] + Fraction(250, 10000) + d, r12[1] + Fraction(250, 10000) - d, r12[2] + Fraction(250, 10000)]
        exact = (sum(r14) - sum(r12)) / 3
        assert exact == Fraction(1, 40)
        f12 = [float(x) for x in r12]
        f14 = [float(x) for x in r14]
        v1 = sum(f14) / 3 - sum(f12) / 3
        v2 = (sum(f14) - sum(f12)) / 3
        v3 = float(np.mean(f14) - np.mean(f12))
        v4 = float(np.mean(np.array(f14) - np.array(f12)))
        cls = [("충족" if abs(v) < fc.SMALL else "판단 불가") for v in (v1, v2, v3, v4)]
        if len(set(cls)) > 1:
            found.append((f14, v1, v2, v3, v4, cls))
        if len(found) >= 2:
            break
    if found:
        for f14, v1, v2, v3, v4, cls in found:
            out.append(f"  12c rows {base12} · 14c rows {[round(x, 4) for x in f14]}")
            out.append(f"    mean-mean {v1!r} -> {cls[0]} · (sum-sum)/3 {v2!r} -> {cls[1]} · "
                       f"np.mean diff {v3!r} -> {cls[2]} · mean of diffs {v4!r} -> {cls[3]}")
    else:
        out.append("  no disagreeing order found in this scan")
    out.append("  -> '문턱에 정확히 걸린 값은 위 부등호대로' does not fix one answer; fix = integer 1e-4 units "
               "(3*Delta_mid*1e4 vs 750) or Fraction/Decimal on the stored digits")
    return out


def part_c_time_misalignment():
    out = ["[c] D1 row times: 12c rows at hold fraction 0.303/0.606/0.909, 14c at 0.260/0.519/0.779"]
    t12 = np.array([300, 600, 900]) / 990.0
    t14 = np.array([300, 600, 900]) / 1155.0
    lag = float(np.mean(t14) - np.mean(t12))
    out.append(f"  mean-time offset 14c - 12c = {lag:+.4f} hold -> linear drift b adds {lag:+.4f}*b to Delta_mid")
    for true_gap, b in ((0.020, -0.07), (0.030, +0.07), (0.045, -0.07)):
        f12 = 0.53 + b * t12
        f14 = 0.53 + true_gap + b * t14
        dmid = float(np.mean(f14) - np.mean(f12))
        aligned = true_gap
        c_al = "충족" if abs(aligned) < fc.SMALL else ("미충족" if abs(aligned) >= fc.LARGE else "판단 불가")
        c_ms = "충족" if abs(dmid) < fc.SMALL else ("미충족" if abs(dmid) >= fc.LARGE else "판단 불가")
        out.append(f"  same drift b={b:+.2f}/hold, aligned gap {aligned:.3f} ({c_al}) -> measured Delta_mid {dmid:.4f} ({c_ms})")
    out.append(f"  flip needs |b| >= 0.005/{abs(lag):.4f} = {0.005 / abs(lag):.3f} per hold for a 0.020 gap "
               "(an f_AM change of ~0.06 over the hold = the size of the s202 jump itself)")
    out.append("  window asymmetry: eps_end spans the last 9.1 % of the hold in 12c (row 45 -> 50) but 22.1 % in 14c (45 -> 58)")
    return out


def part_d_control_mismatch():
    out = ["[d] §4-3 control: s202 (i) uses Delta_mid (between grids); the s101 control uses |eps_end| (within arm)"]
    # s101: mid rows 0.028 apart between grids while both end-row deviations stay < 0.025
    # (Delta_end s101 = 0.8078 - 0.8098 = -0.0020 is public; mid rows are synthetic)
    s101 = {12: dict(mid=[0.7888, 0.7908, 0.7898], end=0.8098), 14: dict(mid=[0.8168, 0.8188, 0.8178], end=0.8078)}
    eps101 = [s101[c]["end"] - float(np.mean(s101[c]["mid"])) for c in (12, 14)]
    dmid101 = float(np.mean(s101[14]["mid"]) - np.mean(s101[12]["mid"]))
    res = fc.classify(dict(dmid202=0.010, eps101=eps101, nflip202=0, nflip101=0, dS010_202=0.0,
                           dS010_101=0.0, dSR0_202=0.0, dSR0_101=0.0))
    out.append(f"  synthetic s101: eps_end 12c {eps101[0]:+.4f} · 14c {eps101[1]:+.4f} (both |.| < 0.025) · "
               f"Delta_mid(s101) {dmid101:+.4f} (>= 0.025 while Delta_end(s101) = -0.0020)")
    out.append(f"  s202 Delta_mid 0.010 -> (i) {res['i']} · tag {res.get('i_tag', '(none)')}")
    out.append("  same-definition control would say: in s101 the mid rows differ by 0.028 between grids although "
               "the end rows agree -> mid rows are not a stable cross-grid reference; the draft rule cannot see it")
    out.append("  the control never asks the s202 question of s101 ('are mid rows a stable cross-grid reference?')")
    return out


def main():
    lines = []
    for part in (part_a_empty_band, part_b_knife_edge, part_c_time_misalignment, part_d_control_mismatch):
        lines += part()
        lines.append("")
    print("\n".join(lines).rstrip())


if __name__ == "__main__":
    main()
