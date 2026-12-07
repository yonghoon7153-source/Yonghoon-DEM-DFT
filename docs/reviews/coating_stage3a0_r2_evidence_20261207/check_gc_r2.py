#!/usr/bin/env python3
"""Stage 3A-0 r2 evidence (r2-b) - G-C with L_c^jn under the real DWELL truncation, floor 0.5 % vs 2.0 %.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps (line-load spreads on the
pinned stencil, single P2G + projection operators, arithmetic).

r2 rule (C3R1-P102): L_c^jn saturation floor = 2.0 % (integral metrics I_pinch, P_W, P_dwell keep 0.5 %);
no arcsin projection.  The gate function is the r1 one (check_gc_r1.rule_r1) with the floor as an
argument: |d2| <= 5 %|x36| and ([|d1|, |d2| <= sat|x36|] or [d1 d2 > 0 and R in [0.843, 1.947]]).

The DWELL truncation = only nodes inside the analytic AM surface (dist <= R_AM) carry reaction
(impact_pilot L107 allow = max(dist - R_AM, 0)/dt; agy: one DWELL step moves a node ~0.0026h).
Four reaction models for an exact constant contact length L* (false FAIL = rule says FAIL):
  (i)   agy [3a]  : line load spread by the B-spline, exterior nodes' shares DROPPED (no force balance)
  (ii)  new       : same spread, each load point's full load shared over its interior stencil nodes
                    (force kept per load point)
  (iii) agy [3b]  : force-balanced clamped columns (column load on the top interior node, atan2 arc)
  (iv)  agy [3c]  : real one-step P2G (synthetic compressed layer) + pinned projection; roff = delta_p/h
                    of the deepest particle row; 200 L* drawn with a fixed seed per roff
Also: power (true drift), what the 2.0 % floor accepts / rejects, C3-13, the quantized L_c^theta
(record only, C3A0-P103) and the grazing-skirt divergence (C3R1-P302).
"""
from __future__ import annotations

import hashlib
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "docs/reviews/agy_coating_stage3a0_r1_recheck_evidence_20261206"))

import verify_coat3a0_r1 as agy  # noqa: E402  (agy counterexample functions, unchanged)

cgc, MAT = agy.cgc, agy.MAT
R_AM = agy.R_AM
DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
SAT_R1, SAT_R2 = 0.005, 0.020
SEED = 20261207


def gate(x18, x24, x36, sat):
    return cgc.rule_r1(x18, x24, x36, sat=sat)


def lc_jn_trunc_conserve(L, g, y_am, prof, rsh=0.0, nq=600):
    """(ii) truncated spread with the load kept per load point (shared over its interior stencil nodes
    in proportion to the B-spline weights).  Same quadrature and arc coordinate as agy [3a]."""
    h = 1.0 / g
    am_c = np.array([0.50, y_am])
    half = 0.5 * L / R_AM
    ang = np.linspace(-half, half, nq + 1)
    ang = 0.5 * (ang[1:] + ang[:-1])
    xq = am_c[None, :] + (R_AM + rsh * h) * np.column_stack((np.sin(ang), np.cos(ang)))
    pw = np.sqrt(np.maximum(0.0, 1.0 - (ang / half) ** 2)) if prof == "hertz" else np.ones_like(ang)
    nodes, w, _, _ = MAT.stencil(xq, g)
    ij = np.column_stack(np.divmod(nodes.ravel(), g + 1)).reshape(nodes.shape + (2,)) / float(g)
    inside = np.hypot(ij[..., 0] - am_c[0], ij[..., 1] - am_c[1]) <= R_AM + 1e-12
    wi = np.where(inside, w, 0.0)
    tot = wi.sum(axis=1, keepdims=True)
    if np.any(tot[:, 0] <= 0.0):
        raise RuntimeError("load point without an interior stencil node")
    wn = wi / tot
    key, inv = np.unique(nodes.ravel(), return_inverse=True)
    J = np.bincount(inv, weights=(pw[:, None] * wn).ravel(), minlength=len(key))
    keep = J > 0.0
    kij = np.column_stack(np.divmod(key[keep], g + 1)) / float(g)
    s = R_AM * np.arctan2(kij[:, 0] - am_c[0], kij[:, 1] - am_c[1])
    J = J[keep]
    m = float(np.sum(J * s) / np.sum(J))
    return math.sqrt(12.0 * float(np.sum(J * (s - m) ** 2) / np.sum(J)))


def ladder(fn, L, scale=(1.0, 1.0, 1.0)):
    return [fn(L * scale[0], 300), fn(L * scale[1], 400), fn(L * scale[2], 600)]


def main() -> None:
    print("=== (r2-b) G-C: L_c^jn under the DWELL truncation, floor 0.5 % (r1) vs 2.0 % (r2) (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")
    print(f"rule = check_gc_r1.rule_r1 (|d2|<=5% and [both <= sat or same sign and R in [0.843, 1.947]]); r1 sat={SAT_R1}, r2 sat={SAT_R2} (L_c^jn only)")

    print("\n[b1] (i) agy [3a] truncated B-spline spread, exterior shares dropped - 200 L* = linspace(0.035, 0.065)")
    Ls200 = np.linspace(0.035, 0.065, 200)
    for mask, prof, rsh, y_am in (
        (False, "uniform", 0.0, 0.220),
        (True, "uniform", 0.0, 0.220), (True, "uniform", -0.5, 0.220),
        (True, "hertz", 0.0, 0.220), (True, "hertz", -0.5, 0.220),
        (True, "uniform", 0.0, 0.217), (True, "uniform", -0.5, 0.217),
        (True, "hertz", 0.0, 0.217), (True, "hertz", -0.5, 0.217),
    ):
        f05 = f20 = far = 0
        mx = 0.0
        for L in Ls200:
            x = [agy.lc_jn_bspline_masked(L, g, y_am, mask, prof, rsh) for g in (300, 400, 600)]
            f05 += not gate(*x, SAT_R1)
            f20 += not gate(*x, SAT_R2)
            far += abs(x[2] - x[1]) > 0.05 * abs(x[2])
            mx = max(mx, abs(x[2] - x[1]) / x[2])
        tag = "MASK" if mask else "NO-MASK (r1 b2)"
        print(f"  {tag:15s} {prof:7s} rsh={rsh:+.1f}h AM={y_am:.3f}: false FAIL r1 {f05:3d}/200 -> r2 {f20:3d}/200"
              f" | of which |d2|>5% (no floor can pass) {far:3d} | max|d2|/x36={mx * 100:.2f}%")

    print("\n[b2] (ii) truncated spread with the load kept per load point - 200 L* = linspace(0.035, 0.065)")
    for prof in ("uniform", "hertz"):
        for rsh in (0.0, -0.5, -1.0):
            for y_am in (0.220, 0.217):
                f05 = f20 = 0
                mx = 0.0
                for L in Ls200:
                    x = [lc_jn_trunc_conserve(L, g, y_am, prof, rsh) for g in (300, 400, 600)]
                    f05 += not gate(*x, SAT_R1)
                    f20 += not gate(*x, SAT_R2)
                    mx = max(mx, abs(x[2] - x[1]) / x[2], abs(x[1] - x[0]) / x[2])
                print(f"  {prof:7s} rsh={rsh:+.1f}h AM={y_am:.3f}: false FAIL r1 {f05:3d}/200 -> r2 {f20:3d}/200 | max|d|/x36={mx * 100:.2f}%")
    # power with model (ii): true first-order drift x24/x36 = 1.06, 1.10 (x18 = 1 + 2a)
    for a in (0.06, 0.10):
        caught = 0
        for L in Ls200:
            fn = lambda LL, g: lc_jn_trunc_conserve(LL, g, 0.220, "hertz", -0.5)
            caught += not gate(*ladder(fn, L, (1.0 + 2 * a, 1.0 + a, 1.0)), SAT_R2)
        print(f"  power (ii) hertz rsh=-0.5h AM=0.220, true drift x24/x36={1 + a:.2f}: r2 FAIL {caught}/200")

    print("\n[b3] (iii) agy [3b] force-balanced clamped columns (atan2 arc) - 1000 L* = linspace(0.035, 0.065)")
    Ls1000 = np.linspace(0.035, 0.065, 1000)
    for y_am, prof, thr in ((0.220, "hertz", 0.0), (0.220, "uniform", 0.0), (0.220, "hertz", 0.05),
                            (0.217, "hertz", 0.0), (0.217, "uniform", 0.0)):
        f05 = f20 = 0
        mx = 0.0
        for L in Ls1000:
            x = [agy.lc_jn_clamped_col(L, g, y_am, prof, "atan2", thr) for g in (300, 400, 600)]
            f05 += not gate(*x, SAT_R1)
            f20 += not gate(*x, SAT_R2)
            mx = max(mx, abs(x[2] - x[1]) / x[2])
        print(f"  AM={y_am:.3f} {prof:7s} edge thr={thr:.2f}: false FAIL r1 {f05:4d}/1000 -> r2 {f20:4d}/1000 | max|d2|/x36={mx * 100:.2f}%")
    for a in (0.06, 0.10):
        caught = 0
        for L in Ls1000:
            fn = lambda LL, g: agy.lc_jn_clamped_col(LL, g, 0.220, "hertz", "atan2", 0.0)
            caught += not gate(*ladder(fn, L, (1.0 + 2 * a, 1.0 + a, 1.0)), SAT_R2)
        print(f"  power (iii) AM=0.220 hertz, true drift x24/x36={1 + a:.2f}: r2 FAIL {caught}/1000")

    print(f"\n[b4] (iv) real one-step P2G + pinned projection (agy [3c] patch) - 200 L* ~ U(0.035, 0.065), seed {SEED}, per roff")
    rng = np.random.default_rng(SEED)
    Lr = rng.uniform(0.035, 0.065, 200)
    for roff in (-0.5, -0.75, -1.0, -1.25, -1.5, -1.75):
        row = []
        for y_am in (0.220, 0.217):
            f05 = f20 = 0
            mx = 0.0
            for L in Lr:
                x = [agy.lc_jn_real_p2g_patch(L, c, y_am, roff) for c in (18, 24, 36)]
                f05 += not gate(*x, SAT_R1)
                f20 += not gate(*x, SAT_R2)
                mx = max(mx, abs(x[2] - x[1]) / x[2], abs(x[1] - x[0]) / x[2])
            row.append(f"AM={y_am:.3f}: r1 {f05:3d}/200 -> r2 {f20:3d}/200 (max|d|/x36={mx * 100:5.2f}%)")
        print(f"  roff={roff:+.2f}h (deepest row delta_p/h): " + " | ".join(row))
    for a in (0.06, 0.10):
        caught = 0
        for L in Lr:
            caught += not gate(*[agy.lc_jn_real_p2g_patch(L * s_, c, 0.220, -1.0)
                                 for s_, c in ((1.0 + 2 * a, 18), (1.0 + a, 24), (1.0, 36))], SAT_R2)
        print(f"  power (iv) roff=-1.0h AM=0.220, true drift x24/x36={1 + a:.2f}: r2 FAIL {caught}/200")
    print("  equilibrium depth for reference ([r2-e]): 1D unilateral -0.75h (all grids, AM 0.220) · 2D curved -1.51 .. -1.74h")

    print("\n[b5] what the r2 floor accepts / rejects (pure arithmetic, x36 = 1)")
    seqs = {
        "C3-13 s202 mu0.5 F window (Stage 2C JSON)": (0.175815, 0.237056, 0.232132),
        "C3-13 s101 mu0.5 F peak   (Stage 2C JSON)": (0.356499, 0.395057, 0.379437),
        "exact constant": (1.0, 1.0, 1.0),
        "first order, x36 3% above limit": (1.0 + 0.03 * 4 / 2, 1.0 + 0.03 * 3 / 2, 1.0 + 0.03),
        "non-monotone +-1.9% (inside the floor)": (1.0, 1.019, 1.0),
        "non-monotone +-3.0% (outside the floor)": (1.0, 1.030, 1.0),
        "true 6% drift (x24 = 1.06 x36)": (1.12, 1.06, 1.00),
    }
    for name, (a_, b_, c_) in seqs.items():
        print(f"  {name:42s}: sat 0.5% {'PASS' if gate(a_, b_, c_, SAT_R1) else 'FAIL'} | sat 2.0% {'PASS' if gate(a_, b_, c_, SAT_R2) else 'FAIL'}")

    print("\n[b6] quantized L_c^theta (record only in r1/r2 - C3A0-P103): if it were gated, 1000 L* (r1 [b1] model)")
    H = {18: 1 / 300, 24: 1 / 400, 36: 1 / 600}
    for mode, fac in (("node h", 1.0), ("particle h/2", 0.5)):
        xs = [[2.0 * math.floor(0.5 * L / (fac * H[c])) * fac * H[c] for c in (18, 24, 36)] for L in Ls1000]
        f05 = sum(not gate(*x, SAT_R1) for x in xs)
        f20 = sum(not gate(*x, SAT_R2) for x in xs)
        print(f"  {mode:13s}: false FAIL sat 0.5% {f05}/1000 | sat 2.0% {f20}/1000  (-> stays out of the gate)")

    print("\n[b7] grazing skirt (agy [3d], C3R1-P302): 0.2 % impulse at +-1.5a on a uniform core")
    a = 0.025
    s_core = np.linspace(-a, a, 1001)
    J_core = np.full_like(s_core, 0.998 / len(s_core))
    s_all = np.concatenate([[-1.5 * a], s_core, [1.5 * a]])
    J_all = np.concatenate([[0.001], J_core, [0.001]])
    lc0 = math.sqrt(12.0 * float(np.sum(J_core * s_core ** 2) / np.sum(J_core)))
    lc1 = math.sqrt(12.0 * float(np.sum(J_all * s_all ** 2) / np.sum(J_all)))
    print(f"  L_c^jn change = {(lc1 / lc0 - 1) * 100:+.2f}% | L_c^theta (span of reacting nodes) = {(3.0 * a) / (2.0 * a) * 100 - 100:+.2f}%")


if __name__ == "__main__":
    main()
