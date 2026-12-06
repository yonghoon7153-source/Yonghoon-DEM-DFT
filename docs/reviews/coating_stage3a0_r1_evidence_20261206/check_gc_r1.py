#!/usr/bin/env python3
"""Stage 3A-0 r1 evidence (b) - quantization-aware G-C: false-FAIL rate and power.

Read-only.  0 MPM time steps.  Uses the pinned quadratic B-spline stencil (material module
from scripts/suyoung_u6_first_dev.py -> scripts/dem_suyoung_sf2d_dev.py) only to spread a
line load onto grid nodes.

Rules compared
  r0 G-C : |x24-x36| <= 5%|x36|  and same sign  and R in [0.843, 1.947];  "insensitive" only if
           both increments <= 1e-6|x36|.  (dt ladder: R in [1.414, 8].)
  r1 G-C : |x24-x36| <= 5%|x36|  and  [ both increments <= 0.5%|x36|  or
           (same sign and R in [0.843, 1.947]) ].  (dt ladder: x(dt/2), x(dt/4), R in [1.414, 8].)
           Contact length in the gate = L_c^jn = sqrt(12) * sigma_s (reaction-weighted arc spread,
           continuous).  The quantized span L_c^theta = R_AM * theta_react is recorded only.

Blocks
  [b1] agy's quantized L_c model (node h, particle h/2), 1000 exact constants L*.
  [b2] continuous L_c^jn model: uniform line load on the AM arc spread by the pinned stencil.
  [b3] integral metrics: C3-13 regression, exact/smooth/drift, random-jitter robustness.
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_u6_first_dev as u6  # noqa: E402

MAT = u6.load_material()
R_AM = 0.18
AM_C = np.array([0.50, 0.217])          # r1 geometry
GRIDS = {18: 300, 24: 400, 36: 600}
H = {c: 1.0 / g for c, g in GRIDS.items()}
R_LO, R_HI = (4 ** 0.5 - 3 ** 0.5) / (3 ** 0.5 - 2 ** 0.5), (4 ** 3 - 3 ** 3) / (3 ** 3 - 2 ** 3)
LSTAR = np.linspace(0.035, 0.065, 1000)


def rule_r0(x1, x2, x3, rlo=0.843, rhi=1.947):
    d1, d2 = x2 - x1, x3 - x2
    if abs(d1) <= 1e-6 * abs(x3) and abs(d2) <= 1e-6 * abs(x3):
        return True
    rel = abs(d2) / abs(x3)
    rr = abs(d1) / abs(d2) if d2 != 0.0 else math.inf
    return rel <= 0.05 and d1 * d2 > 0.0 and rlo <= rr <= rhi


def rule_r1(x1, x2, x3, rlo=0.843, rhi=1.947, sat=0.005, tol=0.05):
    d1, d2 = x2 - x1, x3 - x2
    if abs(d2) > tol * abs(x3):
        return False
    if abs(d1) <= sat * abs(x3) and abs(d2) <= sat * abs(x3):
        return True
    rr = abs(d1) / abs(d2) if d2 != 0.0 else math.inf
    return d1 * d2 > 0.0 and rlo <= rr <= rhi


def rule_quantum_close(x2, x3, q2, tol=0.05):
    """closeness only, widened by the measurement quantum (for the recorded L_c^theta)."""
    return abs(x3 - x2) <= tol * abs(x3) + 2.0 * q2


def quantized(L, q):
    return 2.0 * math.floor((0.5 * L) / q) * q


def lc_jn(L, g, nq=3000):
    """sqrt(12)*sigma_s of a uniform line load on the AM arc (length L, centred on the crown)
    spread onto grid nodes by the pinned quadratic B-spline stencil."""
    half = 0.5 * L / R_AM
    ang = np.linspace(-half, half, nq + 1)
    ang = 0.5 * (ang[1:] + ang[:-1])                       # midpoint rule, equal arc weights
    xq = AM_C[None, :] + R_AM * np.column_stack((np.sin(ang), np.cos(ang)))
    nodes, w, _grad, _off = MAT.stencil(xq, g)
    key, inv = np.unique(nodes.ravel(), return_inverse=True)
    J = np.bincount(inv, weights=w.ravel(), minlength=len(key))
    ij = np.column_stack(np.divmod(key, g + 1)) / float(g)
    s = R_AM * np.arctan2(ij[:, 0] - AM_C[0], ij[:, 1] - AM_C[1])
    m = float(np.sum(J * s) / np.sum(J))
    var = float(np.sum(J * (s - m) ** 2) / np.sum(J))
    return math.sqrt(12.0 * var)


def main() -> None:
    print("=== (b) G-C quantization-aware rule (0 MPM steps) ===")
    print(f"R_grid(p=0.5)={R_LO:.6f}  R_grid(p=3)={R_HI:.6f}  h18={H[18]:.6f} h24={H[24]:.6f} h36={H[36]:.6f}")

    print("\n[b1] agy quantized L_c model, 1000 exact constants L* in [0.035, 0.065]")
    for mode, fac in (("node h", 1.0), ("particle h/2", 0.5)):
        xs = np.array([[quantized(L, fac * H[c]) for c in (18, 24, 36)] for L in LSTAR])
        f0 = sum(not rule_r0(*x) for x in xs)
        f1 = sum(not rule_r1(*x) for x in xs)
        fq = sum(not rule_quantum_close(x[1], x[2], fac * H[24]) for x in xs)
        # power of the quantum-widened closeness test against a true 10 % drift (x24 = 1.10 x36)
        caught = 0
        for L in LSTAR:
            x24 = quantized(1.10 * L, fac * H[24])
            x36 = quantized(L, fac * H[36])
            caught += not rule_quantum_close(x24, x36, fac * H[24])
        print(f"  {mode:13s}: false FAIL r0 rule {f0}/1000 | r1 rule (if kept in gate) {f1}/1000 |"
              f" closeness+2q {fq}/1000 | power vs 10% drift (closeness+2q) {caught}/1000")

    print("\n[b2] continuous L_c^jn = sqrt(12)*sigma_s (line load spread by the pinned stencil)")
    lj = {c: np.array([lc_jn(L, GRIDS[c]) for L in LSTAR]) for c in (18, 24, 36)}
    for c in (18, 24, 36):
        ratio = lj[c] / LSTAR
        pred = np.sqrt(1.0 + 3.0 * H[c] ** 2 / LSTAR ** 2)
        print(f"  {c}c: L_jn/L* in [{ratio.min():.5f}, {ratio.max():.5f}]  "
              f"max|L_jn/L* - sqrt(1+3h^2/L*^2)| = {np.max(np.abs(ratio - pred)):.2e}")
    ff = sum(not rule_r1(lj[18][i], lj[24][i], lj[36][i]) for i in range(len(LSTAR)))
    print(f"  grid ladder, exact constant L*: false FAIL (r1 rule) {ff}/1000")
    for drift in (0.04, 0.06, 0.10):
        caught = 0
        for L in LSTAR:
            x = [lc_jn(L * (1.0 + 2.0 * drift), GRIDS[18]), lc_jn(L * (1.0 + drift), GRIDS[24]),
                 lc_jn(L, GRIDS[36])]
            caught += not rule_r1(*x)
        print(f"  grid ladder, true first-order drift x24/x36 = {1 + drift:.2f}: r1 FAIL {caught}/1000")
    # dt ladder at fixed 24c: the node set is fixed, so only the true L changes with dt
    for a in (0.0, 0.01, 0.04, 0.10):
        caught = 0
        for L in LSTAR:
            x = [lc_jn(L * (1.0 + 3.0 * a), 400), lc_jn(L * (1.0 + a), 400), lc_jn(L, 400)]
            caught += not rule_r1(*x, rlo=2 ** 0.5, rhi=8.0)
        print(f"  dt ladder (24c), true first-order drift x(dt/2)/x(dt/4) = {1 + a:.2f}: r1 FAIL {caught}/1000")

    print("\n[b3] integral metrics (I_pinch, P_W, P_dwell) - pure arithmetic sequences")
    seqs = {
        "C3-13 s202 mu0.5 F window (Stage 2C JSON)": (0.175815, 0.237056, 0.232132),
        "C3-13 s101 mu0.5 F peak   (Stage 2C JSON)": (0.356499, 0.395057, 0.379437),
        "exact constant": (1.0, 1.0, 1.0),
        # h18 : h24 : h36 = 4 : 3 : 2  ->  x = X(1 + A h^p)
        "first order, x36 2% above limit": (1.0 + 0.02 * 4 / 2, 1.0 + 0.02 * 3 / 2, 1.0 + 0.02),
        "second order, x36 1% above limit": (1.0 + 0.01 * 16 / 4, 1.0 + 0.01 * 9 / 4, 1.0 + 0.01),
        "true 10% drift (x24 = 1.10 x36)": (1.20, 1.10, 1.00),
    }
    for name, (a, b, c) in seqs.items():
        print(f"  {name:45s}: r0 {'PASS' if rule_r0(a, b, c) else 'FAIL'} | r1 {'PASS' if rule_r1(a, b, c) else 'FAIL'}")
    rng = np.random.default_rng(20261206)
    for amp in (0.001, 0.0025, 0.005, 0.01):
        e = rng.uniform(-amp, amp, size=(20000, 3))
        x = 1.0 + e
        f0 = sum(not rule_r0(*r) for r in x) / len(x)
        f1 = sum(not rule_r1(*r) for r in x) / len(x)
        print(f"  random jitter +-{amp * 100:.2f}% around a converged value (20000 trials):"
              f" false FAIL r0 {f0 * 100:.1f}% | r1 {f1 * 100:.1f}%")


if __name__ == "__main__":
    main()
