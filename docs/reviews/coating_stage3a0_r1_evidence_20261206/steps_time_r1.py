#!/usr/bin/env python3
"""Stage 3A-0 r1 evidence (d) - per-phase ceil(T/dt) step counts and the time estimate.

Read-only (reads the Stage 2B arm receipts).  0 MPM time steps.  Arithmetic only.
"""
from __future__ import annotations

import json
import math
import pathlib
import statistics
import sys

REPO = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(HERE))

import suyoung_u6_first_dev as u6  # noqa: E402
from check_seed_r1 import seed_halfcell_int, SE_R1  # noqa: E402

MAT = u6.load_material()
C_P = math.sqrt((MAT.LAM + 2 * MAT.MU) / MAT.RHO)
C_S = math.sqrt(MAT.MU / MAT.RHO)
V_B = 0.03 * C_S
R_SE, D_SE, H_REF, G0 = 0.03, 0.06, 0.005, 0.6 / 200.0
H = D_SE + G0                          # single-disc height above the crown


def dt_cfl(c):
    return 0.35 / (round(c / D_SE) * C_P)


def phases(pinch_frac, shear=False):
    u_p = pinch_frac * H + 0.8 * H_REF
    u_rel = 0.15 * H - 0.5 * H_REF + u_p          # release end = disc top + 0.15 H
    ph = [("PINCH", u_p / V_B)]
    ph.append(("SHEAR", 1.2 * D_SE / V_B) if shear else ("DWELL", 1.0))
    ph += [("RELEASE", u_rel / V_B), ("HOLD_FREE", 2.0)]
    return u_p, ph


def steps(ph, dt):
    per = [math.ceil(T / dt) for _, T in ph]
    return per, sum(per)


def main() -> None:
    print("=== (d) per-phase step counts and time estimate (0 MPM steps) ===")
    print(f"c_p={C_P:.6f} c_s={C_S:.6f} v_b={V_B:.7f} H={H:.4f}")
    for c in (12, 18, 24, 36, 48):
        print(f"  dt_CFL({c}c) = {dt_cfl(c):.8e}")
    pts = {c: len(seed_halfcell_int(SE_R1, c)[0]) for c in (12, 18, 24, 36)}
    print(f"  r1 points per disc: {pts}")

    for pf in (0.40, 0.25):
        u_p, ph = phases(pf)
        net = u_p - 0.5 * H_REF - G0
        print(f"  pinch_frac {pf:.2f}: u_pinch={u_p:.5f}  net disc compression={net:.5f} = {net / D_SE * 100:.2f}% D_SE"
              f"  phase T = {[round(T, 5) for _, T in ph]}  total = {sum(T for _, T in ph):.5f}")
    _, ph_d1 = phases(0.40, shear=True)
    print(f"  D1 (shear) phase T = {[round(T, 5) for _, T in ph_d1]}  total = {sum(T for _, T in ph_d1):.5f}")

    dt36, dt24, dt12 = dt_cfl(36), dt_cfl(24), dt_cfl(12)
    _, ph40 = phases(0.40)
    _, ph25 = phases(0.25)
    T_A = sum(T for _, T in ph40)
    runs = []   # (group, cells, label, steps)
    for c in (12, 18, 24, 36):
        runs.append(("E0", c, "dt36", math.ceil(T_A / dt36)))
    for f, lab in ((1, "dt"), (0.5, "dt/2"), (0.25, "dt/4")):
        runs.append(("E0t", 24, lab, math.ceil(T_A / (dt24 * f))))
    for mu in (0.0, 0.5):
        for c in (12, 18, 24, 36):
            runs.append(("A", c, f"mu{mu}", steps(ph40, dt36)[1]))
        for f, lab in ((1, "dt"), (0.5, "dt/2"), (0.25, "dt/4")):
            runs.append(("At", 24, f"mu{mu} {lab}", steps(ph40, dt24 * f)[1]))
    for c in (18, 24, 36):
        runs.append(("A25", c, "mu0.5", steps(ph25, dt36)[1]))
    for c, dtc in ((12, dt12), (24, dt24)):
        for lab in ("B1", "B2"):
            runs.append(("B", c, lab, math.ceil(1.0 / dtc)))
    for mu in (0.0, 0.5):
        for c in (12, 24):
            runs.append(("D1", c, f"mu{mu}", steps(ph_d1, dt24)[1]))
            runs.append(("D2", c, f"mu{mu}", steps(ph40, dt24)[1]))

    print("\n  per-phase ceil detail:")
    for name, ph, dt in (("A (36c dt)", ph40, dt36), ("At (24c dt)", ph40, dt24), ("At (24c dt/2)", ph40, dt24 / 2),
                         ("At (24c dt/4)", ph40, dt24 / 4), ("A25 (36c dt)", ph25, dt36), ("D1 (24c dt)", ph_d1, dt24),
                         ("D2 (24c dt)", ph40, dt24)):
        per, tot = steps(ph, dt)
        print(f"    {name:14s}: {per} = {tot}  (ceil of total {math.ceil(sum(T for _, T in ph) / dt)})")

    # Stage 2B receipts: ms/step of 7-disc 12c (3,087 points), 32 arms
    rec = sorted((REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts").glob("*_result.json"))
    ms = sorted(json.loads(p.read_text())["elapsed_s"] / json.loads(p.read_text())["steps_done"] * 1000.0 for p in rec)
    print(f"\n  Stage 2B receipts n={len(ms)}: min {ms[0]:.4f} median {statistics.median(ms):.4f}"
          f" (middle {ms[15]:.4f}, {ms[16]:.4f}) max {ms[-1]:.4f} ms/step; max per point {ms[-1] / 3087:.5f} ms")
    k_lo = 0.0092 * 1.5                 # Stage 2C 24c dt/2 upper bound per point x ledger 1.5
    k_hi = (ms[-1] / 3087) * 2.0 * 2.0  # Stage 2B 12c max per point x fixed cost 2 x ledger 2.0
    print(f"  kappa = {k_lo:.4f} .. {k_hi:.4f} ms per point-step  [estimate]")

    tot_lo = tot_hi = 0.0
    longest = (0.0, "")
    longest_lo = 0.0
    groups = {}
    for g, c, lab, n in runs:
        lo, hi = n * pts[c] * k_lo / 1000.0, n * pts[c] * k_hi / 1000.0
        tot_lo += lo
        tot_hi += hi
        groups.setdefault(g, [0, [], 0.0, 0.0])
        groups[g][0] += 1
        groups[g][1].append(n)
        groups[g][2] += lo
        groups[g][3] += hi
        if hi > longest[0]:
            longest = (hi, f"{g} {c}c {lab} ({n} steps, {pts[c]} pts)")
        longest_lo = max(longest_lo, lo)
    # R = old runner vs new module, 7 discs, 12c (Stage 2C prereg planned steps 16,350 / 13,078)
    r_steps = 16350 + 13078
    r_lo = r_steps * ms[0] / 1000.0 * (1.0 + 1.5)
    r_hi = r_steps * ms[-1] / 1000.0 * (1.0 + 2.0)
    groups["R"] = [4, [16350, 13078], r_lo, r_hi]
    tot_lo += r_lo
    tot_hi += r_hi
    print("\n  group  runs  steps per run                       CPU s (low .. high)")
    for g, (nr, st, lo, hi) in groups.items():
        print(f"  {g:5s} {nr:4d}  {sorted(set(st))}  {lo:9.0f} .. {hi:9.0f}")
    nrun = sum(v[0] for v in groups.values())
    print(f"  total runs {nrun}: CPU {tot_lo:.0f} .. {tot_hi:.0f} s = {tot_lo / 3600:.1f} .. {tot_hi / 3600:.1f} CPU h")
    print(f"  longest run: {longest[1]} = {longest_lo / 3600:.2f} .. {longest[0] / 3600:.2f} h")
    print(f"  wall at 10 parallel = max(longest, total/10) = {max(longest_lo, tot_lo / 10) / 3600:.2f} .. "
          f"{max(longest[0], tot_hi / 10) / 3600:.2f} h (+ tests, analysis)")


if __name__ == "__main__":
    main()
