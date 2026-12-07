#!/usr/bin/env python3
"""Stage 3A-0 r3 evidence (r3-g) - blade DWELL face on a common 1/100 node (C3R2-S3), step counts,
G-E0 (da) window count, G-E0 surrogate refresh at the r3 length T, section 6 time estimate.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps (decimal / float64 arithmetic,
the pinned blade projection inside agy's 1D root finder, imported unchanged; closed-form Bessel modes +
modal symplectic-Euler surrogate from the r1 module; the Stage 2B arm receipts).

Every check is run on the r2 inputs (before) and on the r3 inputs (after):
  [g1] face phase phi_b = frac(y_b,end * grid) on 12 / 18 / 24 / 36 / 48c for arm A and A25: exact decimal
       and float64 (node coordinate j/grid == face double) -> r2 FAIL (non-zero, non-monotone), r3 PASS.
  [g2] 1D blade equilibrium on 18 / 24 / 36c: real pinned operator (agy blade_eq_1d_real_op, unchanged)
       and the r2 mirror model (check_gs_r2.eq_delta_1d_blade, unchanged) -> spread across grids.
  [g3] agy's P ~ u_eff^alpha G-C sensitivity model, re-implemented here (cross-checked against agy's
       printed r2 / A1 lines) and applied to A25 (r2 0.44575 vs r3 0.4500).
  [g3b] agy's staircase-stroke model (I_pinch, P-bar_W, P_dwell at alpha 0.5), re-implemented and cross-checked
       against agy's printed r2 / A1 lines, applied to A25 (r3 0.4500).
  [g4] blade position by float accumulation (stage2c L1951 form) vs the r3 rule y_blade = y_b,end.
  [g5] per-phase ceil(T/dt) step counts (A, At, A25, D1, D2, E0, E0t, B) by two float routes + ceil margins.
  [g6] G-E0 (da) windows: fixed j = 0..15 (r2 text) vs j = 0..floor(T/W_E)-1 (+ end window);
       G-theta tail window; P-bar_W window W = 0.05 T_pinch; FFT bin width 1/T.
  [g7] G-E0 surrogate at the r3 T (E-8 / E-9 refresh), r2 functions imported unchanged.
  [g8] section 6 time estimate (r1 (d) arithmetic) with the r3 step counts.
  [g9] side by side with agy's printed r3 numbers (verdict COAT3A0-R2-1207 section 1 and its output [1] [2]).
  [g10] E-10 two-face DWELL arithmetic (check_ledger_r2 [c5] formula, agy [4c]) at the r2 / r3 net compression.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
import statistics
import sys
from fractions import Fraction

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
for sub in ("docs/reviews/agy_coating_stage3a0_r2_recheck_evidence_20261207",
            "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206",
            "docs/reviews/coating_stage3a0_r1_evidence_20261206",
            "docs/reviews/coating_stage3a0_r2_evidence_20261207"):
    sys.path.insert(0, str(REPO / sub))

import verify_coat3a0_r2 as agy_r2  # noqa: E402  (agy evidence module, unchanged; main() not run)
import check_gs_r2 as gsr2  # noqa: E402  (r2 evidence, unchanged)
import check_ledger_r2 as lr2  # noqa: E402  (r2 evidence, unchanged)

agy = agy_r2.agy_r1
cs, cl, gcr1 = agy.cs, agy.cl, agy_r2.gcr1
C_P, C_S, V_B = cl.C_P, cl.C_S, cl.V_B
E_MOD, NU, RHO = cl.E, cl.NU, cl.RHO
R_SE, R_AM, D_SE, H_REF, G0 = 0.03, 0.18, 0.06, 0.005, 0.6 / 200.0
H = D_SE + G0                                    # single-disc height above the crown (0.063)
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
SE_C = np.array([0.50, 0.433])
Y_CR = 0.22 + 0.18                               # AM crown (stage2c: am_center[1] + R_AM)
Y_TOP0 = 0.433 + R_SE                            # disc top
Y_B0 = Y_TOP0 + 0.5 * H_REF                      # blade start (stage2c L458)
Y_REL_END = Y_TOP0 + 0.15 * H                    # RELEASE end (stage2c L464, REL_CLEARANCE_FRAC 0.15)
GRIDS5 = ((12, 200), (18, 300), (24, 400), (36, 600), (48, 800))
GRIDS3 = ((18, 300), (24, 400), (36, 600))

# faces: (label, decimal string of y_b,end, float route, net compression decimal)
U_P_R2_A = 0.40 * (Y_TOP0 - Y_CR) + 0.8 * H_REF    # stage2c L459 form (pinch_frac 0.40)
U_P_R2_25 = 0.25 * (Y_TOP0 - Y_CR) + 0.8 * H_REF   # pinch_frac 0.25
FACES = (
    ("r2 A   (pinch_frac 0.40)", "0.4363", Y_B0 - U_P_R2_A, "0.0237"),
    ("r2 A25 (pinch_frac 0.25)", "0.44575", Y_B0 - U_P_R2_25, "0.01425"),
    ("r3 A   (face 0.4400)    ", "0.44", 0.44, "0.02"),
    ("r3 A25 (face 0.4500)    ", "0.45", 0.45, "0.01"),
)


def dt_cfl(cells: int) -> float:
    return 0.35 / (round(cells / D_SE) * C_P)


DT36, DT24, DT12 = dt_cfl(36), dt_cfl(24), dt_cfl(12)


def face_phase_check(y_dec: str, y_f: float):
    rows, ok = [], True
    for cells, g in GRIDS5:
        exact = (Fraction(y_dec) * g) % 1
        yg = y_f * g
        j = round(yg)
        node_eq = (j / g) == y_f                      # node coordinate as the code forms it (int / grid)
        rows.append((cells, exact, yg - j, node_eq))
        ok = ok and exact == 0 and node_eq
    return rows, ok


def gc_rule(x1: float, x2: float, x3: float, sat: float, lo: float = 0.843, hi: float = 1.947) -> bool:
    """section 4-4 G-C on a grid ladder (18 / 24 / 36c)."""
    d1, d2 = x2 - x1, x3 - x2
    if abs(d2) > 0.05 * abs(x3):
        return False
    if abs(d1) <= sat * abs(x3) and abs(d2) <= sat * abs(x3):
        return True
    return d1 * d2 > 0.0 and lo <= abs(d1) / abs(d2) <= hi


C_AM_CASES = (("blade_only", (0.0, 0.0, 0.0)), ("1D_AM", (0.75, 0.75, 0.75)), ("2D_AM", (1.69, 1.67, 1.64)))
ALPHAS = (0.50, 0.75, 1.00, 1.50)


def gc_sweep(y_dec: str, u_net: float):
    """agy [2] P_dwell model: u_eff = u_net - (blade relief + AM relief)/grid, P = u_eff^alpha."""
    phis = [(Fraction(y_dec) * g) % 1 for _, g in GRIDS3]
    rel_h = [0.75 + (0.0 if p == 0 else 1.0 - float(p)) for p in phis]
    n_in, n_gc, flips, rs, half, parity, n_ga = 0, 0, 0, [], [], True, 0
    for cname, cam in C_AM_CASES:
        for alpha in ALPHAS:
            u_eff = [u_net - (rel_h[i] + cam[i]) / GRIDS3[i][1] for i in range(3)]
            v = [max(u, 1e-12) ** alpha for u in u_eff]
            d1, d2 = v[1] - v[0], v[2] - v[1]
            r = abs(d1) / abs(d2) if abs(d2) > 1e-18 else math.inf
            rs.append(r)
            same = d1 * d2 > 0.0
            flips += 0 if same else 1
            n_in += 1 if (same and 0.843 <= r <= 1.947) else 0
            ok = gc_rule(*v, sat=0.005)
            n_ga += 1 if abs(d2) > 0.05 * abs(v[2]) else 0
            parity = parity and (ok == gcr1.rule_r1(v[0], v[1], v[2], sat=0.005))
            n_gc += 1 if ok else 0
            if alpha == 0.50:
                half.append(f"{cname:10s} a=0.50: u_eff/u_net = {u_eff[0] / u_net:.3f} {u_eff[1] / u_net:.3f} {u_eff[2] / u_net:.3f}"
                            f" | d1={d1 / v[2] * 100:+6.2f}% d2={d2 / v[2] * 100:+6.2f}% R={r:5.3f} same={str(same):5s} GC={ok}")
    return [float(p) for p in phis], n_in, n_gc, flips, (min(rs), max(rs)), half, parity, n_ga


def staircase(u_pinch: float, c_am: float):
    """agy [2] staircase stroke: material top = next node above the moving face + 0.75 h, bottom = crown - c_am h,
    P = sqrt(u_eff) each PINCH step (dt36 rule) -> I_pinch, P-bar_W (W = 0.05 T_pinch), P_dwell (last step)."""
    t_p = u_pinch / V_B
    n_p = math.ceil(t_p / DT36)
    dt_ph = t_p / n_p
    w_steps = max(1, round(0.05 * t_p / dt_ph))
    yb = Y_B0 - V_B * (np.arange(1, n_p + 1) * dt_ph)
    out = {"I_pinch": [], "Pbar_W": [], "P_dwell": []}
    for _, g in GRIDS3:
        h = 1.0 / g
        top = np.ceil(yb * g - 1e-12) * h + 0.75 * h
        bot = Y_CR - c_am * h
        pp = np.sqrt(np.maximum(D_SE - (top - bot), 0.0))
        out["I_pinch"].append(float(np.sum(pp) * dt_ph))
        cs_ = np.concatenate(([0.0], np.cumsum(pp)))
        out["Pbar_W"].append(float(np.max((cs_[w_steps:] - cs_[:-w_steps]) / w_steps)))
        out["P_dwell"].append(float(pp[-1]))
    return out


def ceil_steps(T: float, dt: float):
    q = T / dt
    n = math.ceil(q)
    return n, q - math.floor(q)


def phases(y_end: float, u_p: float | None = None, shear: bool = False):
    up = (Y_B0 - y_end) if u_p is None else u_p
    ur = Y_REL_END - y_end if u_p is None else (0.15 * H - 0.5 * H_REF + u_p)
    ph = [("PINCH", up / V_B), ("SHEAR", 1.2 * D_SE / V_B) if shear else ("DWELL", 1.0),
          ("RELEASE", ur / V_B), ("HOLD_FREE", 2.0)]
    return up, ph


def steps_of(ph, dt):
    per, frac = [], []
    for _, T in ph:
        n, f = ceil_steps(T, dt)
        per.append(n)
        frac.append(f)
    return per, sum(per), min(min(f, 1.0 - f) for f in frac if f > 0.0)


def main() -> None:
    print("=== (r3-g) blade face phase, step counts, G-E0 windows, time estimate (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")
    print(f"c_p={C_P:.6f} c_s={C_S:.6f} v_b={V_B:.7f} | crown {Y_CR!r} disc top {Y_TOP0!r} blade start {Y_B0!r}"
          f" release end {Y_REL_END!r} | dt_CFL 12c {DT12:.8e} 24c {DT24:.8e} 36c {DT36:.8e}")

    # [g1] ------------------------------------------------------------------------------------------
    print("\n[g1] face phase phi_b = frac(y_b,end * grid) on 12/18/24/36/48c; test = exact 0 on all five AND node double == face double")
    for label, ydec, yf, net in FACES:
        rows, ok = face_phase_check(ydec, yf)
        u_net = Fraction(net)
        net_pct = float(u_net / Fraction("0.06") * 100)
        ph18_36 = [float(r[1]) for r in rows[1:4]]
        mono = all(a >= b for a, b in zip(ph18_36, ph18_36[1:])) or all(a <= b for a, b in zip(ph18_36, ph18_36[1:]))
        print(f"  {label}: y_b,end={ydec} (float {yf!r}) net {net} = {net_pct:.2f}% D_SE")
        print("     phi_b " + " ".join(f"{c}c={float(e):.3f}" for c, e, _, _ in rows)
              + " | float y*g - round " + " ".join(f"{d:+.1e}" for _, _, d, _ in rows)
              + " | node==face " + " ".join("T" if q else "F" for _, _, _, q in rows))
        print(f"     18/24/36c phases monotone: {mono} -> test {'PASS' if ok else 'FAIL'}")
    print(f"  gcd(300, 400, 600) = {math.gcd(math.gcd(300, 400), 600)} -> the common nodes of the three judging grids (18/24/36c)"
          " are the multiples of 0.01 only")

    # [g2] ------------------------------------------------------------------------------------------
    print("\n[g2] 1D blade equilibrium delta_top/h (18/24/36c): real pinned operator (agy, unchanged) | r2 mirror model (unchanged)")
    for label, ydec, yf, net in FACES:
        real = [agy_r2.blade_eq_1d_real_op(yf, g) for _, g in GRIDS3]
        mirror = [gsr2.eq_delta_1d_blade(c, yf) for c, _ in GRIDS3]
        mean = sum(real) / 3.0
        dev = max(abs(v - mean) / abs(mean) for v in real)
        relief = [-real[i] / g for i, (_, g) in enumerate(GRIDS3)]
        u_net = float(net)
        print(f"  {label}: real {real[0]:+.4f} {real[1]:+.4f} {real[2]:+.4f} (dev {dev * 100:.1f}%)"
              f" | mirror {mirror[0]:+.3f} {mirror[1]:+.3f} {mirror[2]:+.3f}"
              f" | blade-side relief {relief[0]:.6f} {relief[1]:.6f} {relief[2]:.6f} = "
              + " ".join(f"{x / u_net * 100:.2f}%" for x in relief) + " of u_net"
              + f" -> {'PASS (uniform)' if dev <= 1e-3 else 'FAIL (grid-dependent)'}")

    # [g3] ------------------------------------------------------------------------------------------
    print("\n[g3] agy [2] P_dwell G-C sensitivity model (re-implemented; alpha 0.50/0.75/1.00/1.50 x blade_only / 1D_AM 0.75 / 2D_AM 1.69,1.67,1.64)")
    for label, ydec, yf, net in FACES:
        phis, n_in, n_gc, flips, (rmin, rmax), half, parity, n_ga = gc_sweep(ydec, float(net))
        print(f"  {label}: phi_b(18/24/36c)={[round(p, 3) for p in phis]} R_in_gate={n_in:2d}/12 GC_pass={n_gc:2d}/12"
              f" sign_flips={flips} R_range=[{rmin:.3f}, {rmax:.3f}] | |d2| > 5% (clause ga) in {n_ga}/12"
              f" | gc_rule == rule_r1: {parity}")
        for ln in half:
            print("     " + ln)

    # [g3b] -----------------------------------------------------------------------------------------
    print("\n[g3b] agy [2] staircase-stroke model at alpha 0.5 (re-implemented), G-C rule with the 0.5 % floor")
    for label, u_p in (("r2 A   (u_pinch 0.0292)", U_P_R2_A), ("r3 A   (u_pinch 0.0255)", Y_B0 - 0.44),
                       ("r3 A25 (u_pinch 0.0155)", Y_B0 - 0.45)):
        for cname, c_am in (("1D_AM", 0.75), ("blade_only", 0.0)):
            res = staircase(u_p, c_am)
            parts = []
            for mname in ("I_pinch", "Pbar_W", "P_dwell"):
                a = res[mname]
                d1, d2 = a[1] - a[0], a[2] - a[1]
                rv = abs(d1) / abs(d2) if abs(d2) > 1e-18 else math.inf
                ok = gc_rule(*a, sat=0.005)
                parts.append(f"{mname}(d1={d1 / a[2] * 100:+.2f}%,d2={d2 / a[2] * 100:+.2f}%,R={rv:.3f},{'PASS' if ok else 'FAIL'})")
            print(f"  {label} {cname:10s}: " + " | ".join(parts))

    # [g4] ------------------------------------------------------------------------------------------
    print("\n[g4] blade position after PINCH: float accumulation y += (-v_b) * dt_ph (stage2c L1951 form) vs rule y_blade = y_b,end")
    ulp44 = math.ulp(0.44)
    for label, yf, dtn in (("r2 A   dt36", FACES[0][2], DT36), ("r3 A   dt36", 0.44, DT36), ("r3 A   dt24", 0.44, DT24),
                           ("r3 A   dt24/2", 0.44, DT24 / 2), ("r3 A   dt24/4", 0.44, DT24 / 4),
                           ("r3 A25 dt36", 0.45, DT36)):
        u = Y_B0 - yf
        t = u / V_B
        n = math.ceil(t / dtn)
        dt_ph = t / n
        y = Y_B0
        for _ in range(n):
            y += (-V_B) * dt_ph
        res = y - yf
        allow_err = max(res, 0.0) / dt_ph
        print(f"  {label:13s}: n_pinch={n:5d} | accumulated - y_b,end = {res:+.3e} ({res / math.ulp(yf):+.0f} ulp)"
              f" bit-exact {res == 0.0} | on-face node allow error {allow_err:.2e} = {allow_err / V_B:.1e} v_b"
              f" | rule y_blade = y_b,end: residual 0 (bit-exact True)")
    print(f"  ulp(0.44) = {ulp44:.3e}")

    # [g5] ------------------------------------------------------------------------------------------
    print("\n[g5] per-phase ceil(T/dt) step counts (single-phase n = ceil(T/dt) for E0 / E0t / B); min distance of T/dt to an integer")
    sets = {}
    for tag, yf, upf in (("r2", FACES[0][2], U_P_R2_A), ("r3", 0.44, None)):
        _, phA = phases(yf, upf)
        _, phD1 = phases(yf, upf, shear=True)
        if upf is None:
            u_alt = 0.0255
            _, phA_alt = phases(0.44, u_alt)
        else:
            phA_alt = phA
        y25 = FACES[1][2] if tag == "r2" else 0.45
        up25 = U_P_R2_25 if tag == "r2" else None
        _, ph25 = phases(y25, up25)
        TA = sum(T for _, T in phA)
        T25 = sum(T for _, T in ph25)
        TD1 = sum(T for _, T in phD1)
        print(f"  {tag}: u_pinch A {phA[0][1] * V_B:.5f} A25 {ph25[0][1] * V_B:.5f} | phase T A {[round(T, 5) for _, T in phA]} total {TA:.5f}"
              f" | A25 {[round(T, 5) for _, T in ph25]} total {T25:.5f} | D1 {[round(T, 5) for _, T in phD1]} total {TD1:.5f}")
        rows = [("A 12-36c dt36", phA, DT36), ("At 24c dt", phA, DT24), ("At 24c dt/2", phA, DT24 / 2),
                ("At 24c dt/4", phA, DT24 / 4), ("A25 18-36c dt36", ph25, DT36), ("D1 12/24c dt24", phD1, DT24),
                ("D2 12/24c dt24", phA, DT24)]
        out = {}
        for name, ph, dt in rows:
            per, tot, marg = steps_of(ph, dt)
            alt = ""
            if tag == "r3" and ph is phA:
                per2, tot2, _ = steps_of(phA_alt, dt)
                alt = f" | route u_pinch=0.0255 literal: {per2} = {tot2} (same {per2 == per})"
            out[name] = (per, tot)
            print(f"     {name:16s}: {per} = {tot}  (min ceil margin {marg:.4f}){alt}")
        for name, dt in (("E0 12-36c dt36", DT36), ("E0t 24c dt", DT24), ("E0t 24c dt/2", DT24 / 2), ("E0t 24c dt/4", DT24 / 4)):
            n, f = ceil_steps(TA, dt)
            out[name] = ([n], n)
            print(f"     {name:16s}: T = {TA:.5f} -> n = {n}  (ceil margin {min(f, 1 - f):.4f})")
        for name, dt in (("B 12c", DT12), ("B 24c", DT24)):
            n, f = ceil_steps(1.0, dt)
            out[name] = ([n], n)
            print(f"     {name:16s}: T = 1.0 -> n = {n}")
        pf_eq = (phA[0][1] * V_B - 0.8 * H_REF) / H
        pf25 = (ph25[0][1] * V_B - 0.8 * H_REF) / H
        print(f"     equivalent pinch_frac = (u_pinch - 0.8 H_REF)/H: A {pf_eq:.5f} A25 {pf25:.5f}")
        sets[tag] = (out, TA, T25, TD1, phA, ph25)

    # [g6] ------------------------------------------------------------------------------------------
    roots, C_m, frac, ip = cl.bessel_modes(25)
    om_all = roots * C_P / R_SE
    T1 = 2.0 * math.pi / om_all[0]
    W_E = 10.0 * T1
    print(f"\n[g6] G-E0 (da) windows (T_1 = {T1:.6f} · W_E = 10 T_1 = {W_E:.5f}); per run: n = ceil(T/dt), dt_E = T/n, n_w = round(W_E/dt_E)")
    for tag in ("r2", "r3"):
        TA = sets[tag][1]
        J = math.floor(TA / W_E)
        print(f"  {tag}: E0 length T = T_A = {TA:.5f} = {TA / W_E:.3f} W_E -> J = floor(T/W_E) = {J} -> windows j = 0..{J - 1} + end window")
        for name, dt in (("E0 dt36", DT36), ("E0t dt24", DT24), ("E0t dt24/2", DT24 / 2), ("E0t dt24/4", DT24 / 4)):
            n = math.ceil(TA / dt)
            dt_e = TA / n
            nw = round(W_E / dt_e)
            Jp = n // nw
            old_ok = 16 * nw <= n
            new_ok = J * nw <= n and J == Jp
            print(f"     {name:11s}: n={n:5d} n_w={nw:4d} | r2 text j=0..15: 16 n_w={16 * nw:5d} <= n {old_ok} ({'PASS' if old_ok else 'FAIL: window 15 runs past the end'})"
                  f" | general J={J}: J n_w={J * nw:5d} <= n and floor(n/n_w)={Jp} == J -> {'PASS' if new_ok else 'FAIL'}"
                  f" | end window [{n - nw}, {n})")
        print(f"     FFT bin width 1/T = {T1 / TA * 100:.4f}% f_1 -> period quantum +-{T1 / TA * 50:.3f}%")
    for name, dt in (("A / A25 dt36", DT36), ("At dt24", DT24), ("At dt24/2", DT24 / 2), ("At dt24/4", DT24 / 4)):
        n_hf = math.ceil(2.0 / dt)
        dt_hf = 2.0 / n_hf
        n_tail = math.ceil(5 * T1 / dt_hf)
        print(f"  G-theta tail ({name}): HOLD_FREE {n_hf} steps -> tail {n_tail} ({n_tail / n_hf * 100:.1f}%) — same in r2 and r3 (HOLD_FREE = 2.0)")
    for tag in ("r2", "r3"):
        phA, ph25 = sets[tag][4], sets[tag][5]
        print(f"  P-bar_W window W = 0.05 T_pinch ({tag}): A / At / D1 / D2 {0.05 * phA[0][1]:.5f} · A25 {0.05 * ph25[0][1]:.5f}")

    # [g7] ------------------------------------------------------------------------------------------
    print("\n[g7] G-E0 surrogate (r2 functions unchanged; modal symplectic Euler, nominal dt, n = ceil(T/dt), n_w = round(W_E/dt))")
    for tag in ("r2", "r3"):
        TA = sets[tag][1]
        print(f"  {tag} (T = {TA:.5f}):")
        rows = [(f"E0 {c}c dt36", c, DT36) for c in (12, 18, 24, 36)] + [
            ("E0t 24c dt", 24, DT24), ("E0t 24c dt/2", 24, DT24 / 2.0), ("E0t 24c dt/4", 24, DT24 / 4.0)]
        keep36 = P36 = Es36 = None
        for name, c, dt in rows:
            h = 1.0 / round(c / D_SE)
            keep = roots <= math.pi * R_SE / h
            om, fr = om_all[keep], frac[keep]
            n = math.ceil(TA / dt)
            Es, P = cl.symplectic_modal(om, np.sqrt(2.0 * fr), dt, n)
            nw = int(round(W_E / dt))
            _, n_win = lr2.windows(Es, nw)
            d2 = lr2.r2_allwin(Es, nw, Es[0])
            b = P @ ((C_m[keep] * ip[keep]) / np.sqrt(2.0 * fr))
            tf, df = lr2.t_fft_r2(b, dt)
            tol = h / R_SE
            print(f"     {name:13s}: windows {n_win}+1 of {nw} | max|<E>_j-E0|/E0 {d2 * 100:.4f}% ({'PASS' if d2 <= 0.005 else 'FAIL'})"
                  f" | FFT T/T1-1 {tf / T1 - 1:+.2e} (bin {df * T1 * 100:.2f}%) tol {tol:.3f} -> {'PASS' if abs(tf / T1 - 1) <= tol else 'FAIL'}")
            if name == "E0 36c dt36":
                keep36, P36, Es36 = keep, P, Es
        E0 = Es36[0]
        nw = int(round(W_E / DT36))
        Es_jump = Es36.copy()
        Es_jump[1:] += 0.05 * E0
        tn = np.linspace(0.0, 1.0, len(Es36))
        Es_bump = Es36 + 0.10 * E0 * np.exp(-0.5 * ((tn - 0.5) / 0.08) ** 2)
        cj, cb = lr2.r2_allwin(Es_jump, nw, E0), lr2.r2_allwin(Es_bump, nw, E0)
        b36 = P36 @ ((C_m[keep36] * ip[keep36]) / np.sqrt(2.0 * frac[keep36]))
        sgn = np.sign(b36)
        idx = np.flatnonzero(sgn[:-1] * sgn[1:] < 0)
        b_z = b36.copy()
        b_z[idx[10]] = 0.0
        tz, _ = lr2.t_fft_r2(b_z, DT36)
        rng = np.random.default_rng(42)
        t_arr = np.arange(len(b36)) * DT36
        b_dn = b36 * np.exp(-t_arr / 0.8) + 1e-3 * b36[0] * rng.normal(size=len(b36))
        td, _ = lr2.t_fft_r2(b_dn, DT36)
        c_p_ps = math.sqrt(E_MOD / (RHO * (1.0 - NU * NU)))
        om_ps = om_all[keep36] * (c_p_ps / C_P)
        _, P_ps = cl.symplectic_modal(om_ps, np.sqrt(2.0 * frac[keep36]), DT36, math.ceil(TA / DT36))
        tps, _ = lr2.t_fft_r2(P_ps @ ((C_m[keep36] * ip[keep36]) / np.sqrt(2.0 * frac[keep36])), DT36)
        tol36 = (1.0 / 600) / R_SE
        print(f"     CE-1A +5% from step 1 {cj * 100:.4f}% ({'FAIL = caught' if cj > 0.005 else 'PASS = missed'})"
              f" | CE-1B +10% mid-run {cb * 100:.4f}% ({'FAIL = caught' if cb > 0.005 else 'PASS = missed'})"
              f" | exact zero FFT {tz / T1 - 1:+.2e} | damped tau 0.8 + 0.1% noise FFT {td / T1 - 1:+.2%}"
              f" ({'PASS' if abs(td / T1 - 1) <= tol36 else 'FAIL'}) | plane-stress FFT {tps / T1 - 1:+.2%}"
              f" ({'FAIL = caught' if abs(tps / T1 - 1) > tol36 else 'PASS = missed'})")

    # [g8] ------------------------------------------------------------------------------------------
    print("\n[g8] section 6 time estimate (r1 (d) arithmetic: kappa from Stage 2B receipts, points = half-cell seeding at SE 0.433)")
    pts = {c: len(cs.seed_halfcell_int(SE_C, c)[0]) for c in (12, 18, 24, 36)}
    rec = sorted((REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts").glob("*_result.json"))
    ms = sorted(json.loads(p.read_text())["elapsed_s"] / json.loads(p.read_text())["steps_done"] * 1000.0 for p in rec)
    k_lo = 0.0092 * 1.5
    k_hi = (ms[-1] / 3087) * 2.0 * 2.0
    print(f"  points per disc {pts} | Stage 2B receipts n={len(ms)} median {statistics.median(ms):.4f} ms/step"
          f" | kappa {k_lo:.4f} .. {k_hi:.4f} ms per point-step")
    for tag in ("r2", "r3"):
        out = sets[tag][0]
        runs = []
        for c in (12, 18, 24, 36):
            runs.append(("E0", c, "dt36", out["E0 12-36c dt36"][1]))
        for k in ("E0t 24c dt", "E0t 24c dt/2", "E0t 24c dt/4"):
            runs.append(("E0t", 24, k.split()[-1], out[k][1]))
        for _mu in (0.0, 0.5):
            for c in (12, 18, 24, 36):
                runs.append(("A", c, "dt36", out["A 12-36c dt36"][1]))
            for k in ("At 24c dt", "At 24c dt/2", "At 24c dt/4"):
                runs.append(("At", 24, k.split()[-1], out[k][1]))
        for c in (18, 24, 36):
            runs.append(("A25", c, "dt36", out["A25 18-36c dt36"][1]))
        for c, k in ((12, "B 12c"), (24, "B 24c")):
            for _ in ("B1", "B2"):
                runs.append(("B", c, k, out[k][1]))
        for _mu in (0.0, 0.5):
            for c in (12, 24):
                runs.append(("D1", c, "dt24", out["D1 12/24c dt24"][1]))
                runs.append(("D2", c, "dt24", out["D2 12/24c dt24"][1]))
        groups, tot_lo, tot_hi, longest, longest_lo = {}, 0.0, 0.0, (0.0, ""), 0.0
        for g, c, lab, n in runs:
            lo, hi = n * pts[c] * k_lo / 1000.0, n * pts[c] * k_hi / 1000.0
            tot_lo += lo
            tot_hi += hi
            gg = groups.setdefault(g, [0, set(), 0.0, 0.0])
            gg[0] += 1
            gg[1].add(n)
            gg[2] += lo
            gg[3] += hi
            if hi > longest[0]:
                longest = (hi, f"{g} {c}c {lab} ({n} steps, {pts[c]} pts)")
            longest_lo = max(longest_lo, n * pts[c] * k_lo / 1000.0)
        r_lo = (16350 + 13078) * ms[0] / 1000.0 * 2.5
        r_hi = (16350 + 13078) * ms[-1] / 1000.0 * 3.0
        groups["R"] = [4, {16350, 13078}, r_lo, r_hi]
        tot_lo += r_lo
        tot_hi += r_hi
        a36 = out["A 12-36c dt36"][1] * pts[36]
        print(f"  {tag}:")
        for g, (nr, st, lo, hi) in groups.items():
            print(f"     {g:4s} {nr:2d} runs  steps {sorted(st)}  CPU {lo:8.0f} .. {hi:8.0f} s")
        print(f"     total {sum(v[0] for v in groups.values())} runs: CPU {tot_lo:.0f} .. {tot_hi:.0f} s = {tot_lo / 3600:.1f} .. {tot_hi / 3600:.1f} CPU h"
              f" | longest {longest[1]} = {longest_lo / 3600:.2f} .. {longest[0] / 3600:.2f} h"
              f" | 36c A {a36 * k_lo / 1000 / 3600:.2f} .. {a36 * k_hi / 1000 / 3600:.2f} h"
              f" | wall (10 parallel) {max(longest_lo, tot_lo / 10) / 3600:.2f} .. {max(longest[0], tot_hi / 10) / 3600:.2f} h")

    # [g9] ------------------------------------------------------------------------------------------
    print("\n[g9] side by side with agy (verdict COAT3A0-R2-1207 section 1 · its output [1] [2])")
    out3, TA3, T253 = sets["r3"][0], sets["r3"][1], sets["r3"][2]
    phA3, ph253 = sets["r3"][4], sets["r3"][5]
    J3 = math.floor(TA3 / W_E)
    J25 = math.floor(T253 / W_E)
    mine = {
        "A u_pinch": round(phA3[0][1] * V_B, 5), "A T_A": round(TA3, 5),
        "A n_A per phase": tuple(out3["A 12-36c dt36"][0]), "A n_A total": out3["A 12-36c dt36"][1],
        "A n_E0 (dt36)": out3["E0 12-36c dt36"][1], "A equiv pinch_frac": round((phA3[0][1] * V_B - 0.8 * H_REF) / H, 4),
        "A windows": f"{J3}+1", "A25 u_pinch": round(ph253[0][1] * V_B, 5), "A25 T": round(T253, 5),
        "A25 n total": out3["A25 18-36c dt36"][1], "A25 ceil(T/dt36) (agy col)": math.ceil(T253 / DT36),
        "A25 floor(T/W_E)+1 (agy col)": f"{J25}+1",
        "phi_b A 12-48c": tuple(float((Fraction("0.44") * g) % 1) for _, g in GRIDS5),
        "phi_b A25 12-48c": tuple(float((Fraction("0.45") * g) % 1) for _, g in GRIDS5),
        "real-op eq A (18/24/36c)": tuple(round(agy_r2.blade_eq_1d_real_op(0.44, g), 4) for _, g in GRIDS3),
    }
    agy_vals = {
        "A u_pinch": 0.0255, "A T_A": 6.28951, "A n_A per phase": (4833, 3339, 6150, 6678), "A n_A total": 21000,
        "A n_E0 (dt36)": 20999, "A equiv pinch_frac": 0.3413, "A windows": "15+1", "A25 u_pinch": 0.0155,
        "A25 T": 5.15422, "A25 n total": 17210, "A25 ceil(T/dt36) (agy col)": 17209, "A25 floor(T/W_E)+1 (agy col)": "12+1",
        "phi_b A 12-48c": (0.0, 0.0, 0.0, 0.0, 0.0), "phi_b A25 12-48c": (0.0, 0.0, 0.0, 0.0, 0.0),
        "real-op eq A (18/24/36c)": (-0.7499, -0.7499, -0.7499),
    }
    for k in agy_vals:
        print(f"  {k:29s}: mine {mine[k]!s:32s} agy {agy_vals[k]!s:32s} same {mine[k] == agy_vals[k]}")
    print("  (the two 'agy col' rows are columns of agy's table; in 3A-0 the E0 length follows arm A, A25 has no E0)")

    # [g10] -----------------------------------------------------------------------------------------
    print("\n[g10] E-10 two-face DWELL arithmetic (check_ledger_r2 [c5] formula: p = 0.08, L = 0.05, T_dwell 1.0, dt = dt36)")
    for tag, u_comp in (("r2", 0.0237), ("r3", 0.0200)):
        p_est, L_est, T_dwell = 0.08, 0.05, 1.0
        wb = p_est * L_est * u_comp
        t_eff = 0.5 * (u_comp / V_B) + T_dwell
        vals = []
        for c, _ in GRIDS3:
            hg = 1.0 / round(c / D_SE)
            rt = 2.0 * (L_est / hg) * (t_eff / DT36) * (DT36 * p_est * hg) ** 2 / (2.0 * 0.5 * RHO * hg * hg)
            vals.append(rt / wb)
        print(f"  {tag} (net {u_comp}): R_t_est / W_b_est = " + " · ".join(f"{v:.2f}" for v in vals) + " (18 / 24 / 36c)")


if __name__ == "__main__":
    main()
