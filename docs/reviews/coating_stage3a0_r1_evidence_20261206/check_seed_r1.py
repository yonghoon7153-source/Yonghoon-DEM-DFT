#!/usr/bin/env python3
"""Stage 3A-0 r1 evidence (a) - half-cell staggered 2x2 seeding with integer inclusion.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps.
Imports the pinned helpers only to call them (seed_single_se_disk, compute_shape_metrics).

Checks, for 12/18/24/36/48c:
  1. integer inclusion (2j+1)^2 + (2l+1)^2 < 4c^2 never ties (min |gap| = 2) and gives the
     same point set as the float test (no 1-ULP decision);
  2. cardinal material extent (outermost centre + s/2) = R_SE exactly on every grid
     (old seeding alternates R + s/2 / R - s/2 = 1-ULP vertex drop, COAT3A0-P1-02);
  3. initial (min delta_p - g0)/h at the r1 geometry;
  4. particle-grid alignment: every coordinate at a quarter point (stencil f in {0.75, 1.25})
     when the disc centre sits on the common node lattice (multiples of 1/100);
  5. PCA diameters (pinned compute_shape_metrics) vs D_SE;
  6. B (0.1h overlap) and D2 (10 deg) geometries.
"""
from __future__ import annotations

import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import coating_mpm_impact_pilot as pilot  # noqa: E402

R_SE, R_AM, D_SE = 0.03, 0.18, 0.06
G0 = 0.6 / 200.0                      # first surface gap (cluster pilot L47 form, GRID_REF 200)
CELLS = (12, 18, 24, 36, 48)

# r0 geometry (draft section 4-1): AM (0.50, 0.22), disc centre y = 0.22 + 0.18 + 0.003 + 0.03
AM_R0 = np.array([0.50, 0.22])
SE_R0 = np.array([0.50, 0.22 + R_AM + G0 + R_SE])
# r1 geometry: disc centre on the common node lattice (1/100), AM shifted by the same 0.003
SE_R1 = np.array([0.50, 0.43])
AM_R1 = np.array([0.50, 0.43 - (R_AM + G0 + R_SE)])


def grid_of(c: int) -> int:
    return round(c / D_SE)


def seed_halfcell_int(center, c: int):
    """Proposed r1 seeding.  c = R_SE / s must be an integer (true for 12..48c)."""
    g = grid_of(c)
    s = 0.5 / g
    assert abs(R_SE / s - c) < 1e-9, (c, R_SE / s)
    ks = np.arange(-c, c)                       # offsets (k + 1/2) s, k = -c .. c-1
    pts, odd = [], []
    for j in ks:                                # same x-major order as the pinned seeder
        for l in ks:
            q = (2 * int(j) + 1) ** 2 + (2 * int(l) + 1) ** 2 - 4 * c * c   # exact integers
            odd.append(q)
            if q < 0:
                pts.append((center[0] + (j + 0.5) * s, center[1] + (l + 0.5) * s))
    pts = np.array(pts, dtype=float)
    vols = np.full(len(pts), math.pi * R_SE ** 2 / len(pts))
    return pts, vols, np.array(odd), s


def seed_halfcell_float(center, c: int):
    """agy's float version (verify script [2]) for the decision cross-check."""
    g = grid_of(c)
    spacing = 0.5 / float(g)
    k = math.ceil(float(R_SE) / spacing)
    local = (np.arange(-k, k) + 0.5) * spacing
    return np.array([(center[0] + dx, center[1] + dy) for dx in local for dy in local
                     if dx * dx + dy * dy <= R_SE * R_SE], dtype=float)


def stencil_f(x, g):
    xg = x * g
    return xg - np.floor(xg - 0.5)


def main() -> None:
    print("=== (a) seeding r1 vs r0 (0 MPM steps) ===")
    print(f"R_SE={R_SE} R_AM={R_AM} g0={G0} | r0: AM={AM_R0.tolist()} SE={SE_R0.tolist()}"
          f" | r1: AM=[{AM_R1[0]:.3f}, {AM_R1[1]:.3f}] SE={SE_R1.tolist()}")

    print("\n[a1] old pinned seeder (impact_pilot.seed_single_se_disk) at r0 geometry")
    print("  cells  g    n   cardinal_kept  extent+s/2 - R (in s)  (min_dp-g0)/h")
    for c in CELLS:
        g = grid_of(c)
        h = 1.0 / g
        s = 0.5 / g
        x, _ = pilot.seed_single_se_disk(SE_R0, R_SE, g)
        dy = np.abs(x[:, 1] - SE_R0[1])
        ext = float(dy.max()) + 0.5 * s
        min_dp = float(np.min(np.linalg.norm(x - AM_R0[None, :], axis=1)) - R_AM - 0.25 * h)
        kept = bool(np.any(np.isclose(dy, R_SE, rtol=0, atol=1e-12)))
        print(f"  {c:3d}c {g:4d} {len(x):5d}  {str(kept):5s}          {(ext - R_SE) / s:+.3f}"
              f"                 {(min_dp - G0) / h:+.3f}")

    print("\n[a2] r1 seeder (half-cell, integer inclusion) at r1 geometry")
    print("  cells  g    n  int==float  min|q|  margin=1/(2c^2)  extent+s/2-R (abs)  "
          "(min_dp-g0)/h  f-set(x,y)        PCA d_minor/D-1  d_major/D-1")
    ok_all = True
    for c in CELLS:
        g = grid_of(c)
        h = 1.0 / g
        x, vol, q, s = seed_halfcell_int(SE_R1, c)
        xf = seed_halfcell_float(SE_R1, c)
        same = (len(xf) == len(x)) and bool(np.array_equal(xf, x))
        minq = int(np.min(np.abs(q)))
        dy = np.abs(x[:, 1] - SE_R1[1])
        dx = np.abs(x[:, 0] - SE_R1[0])
        ext_err = max(abs(float(dy.max()) + 0.5 * s - R_SE), abs(float(dx.max()) + 0.5 * s - R_SE))
        min_dp = float(np.min(np.linalg.norm(x - AM_R1[None, :], axis=1)) - R_AM - 0.25 * h)
        fx = np.unique(np.round(stencil_f(x[:, 0], g), 9))
        fy = np.unique(np.round(stencil_f(x[:, 1], g), 9))
        sh = pilot.compute_shape_metrics(x, vol, D_SE)
        area_ok = abs(float(vol.sum()) - math.pi * R_SE ** 2) < 1e-15
        quarter = set(fx.tolist()) <= {0.75, 1.25} and set(fy.tolist()) <= {0.75, 1.25}
        ok = same and minq >= 2 and (minq % 4 == 2) and ext_err < 1e-15 and quarter and area_ok
        ok_all &= ok
        print(f"  {c:3d}c {g:4d} {len(x):5d}  {str(same):5s}      {minq:3d}    {1.0 / (2 * c * c):.3e}"
              f"        {ext_err:.1e}            {(min_dp - G0) / h:+.4f}      "
              f"{fx.tolist()},{fy.tolist()}  {sh['d_minor'] / D_SE - 1:+.5f}       {sh['d_major'] / D_SE - 1:+.5f}")
    print(f"  -> all checks (int==float, |q|>=2 and |q| = 2 mod 4 (never 0), extent exact, quarter points,"
          f" area exact): {ok_all}")

    print("\n[a2b] PCA diameters of the old seeder at the r0 geometry (diagnostic comparison)")
    for c in CELLS:
        g = grid_of(c)
        x, vol = pilot.seed_single_se_disk(SE_R0, R_SE, g)
        sh = pilot.compute_shape_metrics(x, vol, D_SE)
        print(f"  {c:3d}c: d_minor/D-1={sh['d_minor'] / D_SE - 1:+.5f}  d_major/D-1={sh['d_major'] / D_SE - 1:+.5f}")

    print("\n[a3] same r1 seeder but disc centre at the r0 height y=0.433 (not on the node lattice)")
    for c in CELLS:
        g = grid_of(c)
        x, _, _, _ = seed_halfcell_int(SE_R0, c)
        fy = np.unique(np.round(stencil_f(x[:, 1], g), 6))
        print(f"  {c:3d}c: stencil f-set in y = {fy.tolist()}  (r1 lattice centre gives [0.75, 1.25])")

    print("\n[a4] B geometry (analytic circles overlap 0.1h; disc centre on the lattice)")
    for c in (12, 24):
        g = grid_of(c)
        h = 1.0 / g
        se = np.array([0.50, 0.43])
        am = np.array([0.50, 0.43 - (R_AM + R_SE) + 0.1 * h])
        x, _, _, _ = seed_halfcell_int(se, c)
        min_dp = float(np.min(np.linalg.norm(x - am[None, :], axis=1)) - R_AM - 0.25 * h)
        print(f"  {c:3d}c: AM y={am[1]:.6f}  min delta_p/h = {min_dp / h:+.4f}  (target -0.1)")

    print("\n[a5] D2 geometry (disc 10 deg off the crown, same g0; dev arm)")
    th = math.radians(10.0)
    d = R_AM + G0 + R_SE
    se = AM_R1 + d * np.array([math.sin(th), math.cos(th)])
    rot = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])  # clockwise 10 deg
    for c in (12, 24):
        g = grid_of(c)
        h = 1.0 / g
        # (i) axis-aligned lattice re-seeded at the rotated centre
        x, _, q, _ = seed_halfcell_int(se, c)
        min_dp_i = float(np.min(np.linalg.norm(x - AM_R1[None, :], axis=1)) - R_AM - 0.25 * h)
        # (ii) arm-A point set rotated rigidly about the AM centre (disc-frame layout kept)
        xa, _, _, _ = seed_halfcell_int(SE_R1, c)
        xr = AM_R1[None, :] + (xa - AM_R1[None, :]) @ rot.T
        min_dp_ii = float(np.min(np.linalg.norm(xr - AM_R1[None, :], axis=1)) - R_AM - 0.25 * h)
        cen_ii = xr.mean(axis=0)
        print(f"  {c:3d}c: (i) re-seeded axis-aligned at ({se[0]:.5f}, {se[1]:.5f}): (min_dp-g0)/h={(min_dp_i - G0) / h:+.4f}"
              f" | (ii) arm-A set rotated: centre=({cen_ii[0]:.5f}, {cen_ii[1]:.5f}) (min_dp-g0)/h={(min_dp_ii - G0) / h:+.4f}")


if __name__ == "__main__":
    main()
