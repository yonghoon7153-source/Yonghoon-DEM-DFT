#!/usr/bin/env python3
"""Stage 3A-0 r2 evidence (r2-a) - seeding at the r2 geometry, lattice conditions, AM crown phase.

Read-only.  No file writes, no subprocess, no network.  0 MPM time steps.
Imports the pinned helpers and the r1 seeder (check_seed_r1.seed_halfcell_int) only to call them.

r2 geometry (agy COAT3A0-R1-1206 / ledger C3R1-P101): the r1 shift of the whole geometry by 0.003
is reverted -> AM (0.50, 0.220) · SE (0.50, 0.433).  The half-cell integer seeding stays, built
around the disc centre (the geometry is not moved for it).

Blocks
  [a1] exact lattice conditions (C3R1-P303): integer half-cell lattice <=> 3 | c ; common 1/100 node
       lattice <=> 100 | grid <=> 6 | c ; counterexamples c = 10, c = 15.
  [a2] fixed AM crown sub-cell phase phi_cr and the crown node gap as the pinned projection computes
       it (r1 AM 0.217 vs r2 AM 0.220).
  [a3] r2 seeder at the r2 geometry: int == float, min |q|, extent, area, (min delta_p - g0)/h,
       PCA, y stencil f-set (t = 0 alignment is no longer a quarter point), stencil tie margin.
  [a4] old pinned seeder (seed_single_se_disk) at the r2 geometry = the C3A0-P102 pattern (not used
       by r2 single-disc arms; R keeps it).
  [a5] D2 (arm-A point set rotated 10 deg about the AM centre) · B (unchanged) · E0 (unchanged).
"""
from __future__ import annotations

import hashlib
import math
import pathlib
import sys

import numpy as np

REPO = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "docs/reviews/coating_stage3a0_r1_evidence_20261206"))

import coating_mpm_impact_pilot as pilot  # noqa: E402
from check_seed_r1 import seed_halfcell_int, seed_halfcell_float, stencil_f  # noqa: E402

DRAFT = REPO / "docs/reviews/coating_stage3a0_prereg_draft_20261206.md"
R_SE, R_AM, D_SE = 0.03, 0.18, 0.06
G0 = 0.6 / 200.0
CELLS = (12, 18, 24, 36, 48)
AM_R2 = np.array([0.50, 0.220])
SE_R2 = np.array([0.50, 0.433])                 # = 0.220 + 0.18 + 0.003 + 0.03 (r0 height)
AM_R1 = np.array([0.50, 0.217])
SE_R1 = np.array([0.50, 0.430])
R1_COUNTS = {12: 448, 18: 1020, 24: 1804, 36: 4060, 48: 7232}


def grid_of(c: int) -> int:
    return round(c / D_SE)


def crown_gap_pinned(g: int, am_y: float) -> tuple[float, float]:
    """phi_cr = sub-cell phase of the AM crown; gap = dist - R_AM of the crown node as the pinned
    projection computes it (node y = k / g, dy = y_node - am_y)."""
    y_cr = am_y + R_AM
    k = int(math.floor(y_cr * g + 1e-9))
    phi = y_cr * g - k
    if abs(phi - 1.0) < 1e-9 or abs(phi) < 1e-9:
        phi = 0.0
    y_node = float(k) / float(g)
    gap = abs(y_node - am_y) - R_AM
    return phi, gap


def main() -> None:
    print("=== (r2-a) seeding at the r2 geometry (0 MPM steps) ===")
    print(f"draft sha256 = {hashlib.sha256(DRAFT.read_bytes()).hexdigest()}  ({DRAFT.relative_to(REPO)})")
    print(f"R_SE={R_SE} R_AM={R_AM} g0={G0} | r2: AM={AM_R2.tolist()} SE={SE_R2.tolist()} | r1: AM={AM_R1.tolist()} SE={SE_R1.tolist()}")

    print("\n[a1] lattice conditions: c = R_SE/s = 0.06*grid (cells across the diameter)")
    print("  c   grid=50c/3   3|c   100|grid   6|c   crown 0.400*g   E0 0.5*g   B-SE 0.430*g")
    for c in CELLS + (10, 15):
        g_exact = 50.0 * c / 3.0
        g_int = abs(g_exact - round(g_exact)) < 1e-9
        g = round(g_exact)
        tag = "" if c in CELLS else "  <- counterexample"
        print(f"  {c:3d}  {g_exact:9.3f}  {str(c % 3 == 0):5s}  {str(g_int and g % 100 == 0):5s}  {str(c % 6 == 0):5s}"
              f"   {0.400 * g:8.3f}      {0.5 * g:7.3f}   {0.430 * g:8.3f}{tag}")
    print("  c=10: grid not an integer (round -> 167, 0.06*167 = %.4f != 10) -> half-cell lattice impossible" % (0.06 * 167))
    print("  c=15: grid 250 (3|c) but 100 does not divide 250 -> B disc centre 0.430*250 = 107.5 is not a node")

    print("\n[a2] fixed AM crown phase phi_cr = (y_crown*g) mod 1 and the crown node gap (pinned arithmetic)")
    for label, am in (("r1 AM=0.217 (crown 0.397)", AM_R1), ("r2 AM=0.220 (crown 0.400)", AM_R2)):
        parts = []
        for c in CELLS:
            phi, gap = crown_gap_pinned(grid_of(c), float(am[1]))
            parts.append(f"{c}c phi={phi:.2f} gap={gap:+.1e}")
        print(f"  {label}: " + " | ".join(parts))
    print("  (r2: the crown node sits at dist - R_AM = +2.8e-17 on every grid -> allow = gap/dt ~ 1e-13, same on all grids)")

    print("\n[a3] r2 seeder (half-cell, integer inclusion, built around the disc centre) at the r2 geometry")
    print("  cells  g     n  =r1  int==float  min|q|  |q|%4  ext_err   area_ok  (min_dp-g0)/h  PCA d/D-1   SE phase  f-set y        tie margin")
    for c in CELLS:
        g = grid_of(c)
        h = 1.0 / g
        x, vol, q, s = seed_halfcell_int(SE_R2, c)
        xf = seed_halfcell_float(SE_R2, c)
        same = (len(xf) == len(x)) and bool(np.array_equal(xf, x))
        minq = int(np.min(np.abs(q)))
        mod4 = sorted(set(int(v) for v in (np.abs(q) % 4)))
        ext_err = max(abs(float(np.abs(x[:, 1] - SE_R2[1]).max()) + 0.5 * s - R_SE),
                      abs(float(np.abs(x[:, 0] - SE_R2[0]).max()) + 0.5 * s - R_SE))
        area_ok = abs(float(vol.sum()) - math.pi * R_SE ** 2) < 1e-15
        min_dp = float(np.min(np.linalg.norm(x - AM_R2[None, :], axis=1)) - R_AM - 0.25 * h)
        sh = pilot.compute_shape_metrics(x, vol, D_SE)
        fy = np.unique(np.round(stencil_f(x[:, 1], g), 6)).tolist()
        fx = np.unique(np.round(stencil_f(x[:, 0], g), 6)).tolist()
        arg = x * g - 0.5
        tie = float(np.min(np.abs(arg - np.round(arg))))
        # literal 0.433 vs computed 0.22 + 0.18 + 0.003 + 0.03 -> same stencil base indices
        x2, _, _, _ = seed_halfcell_int(np.array([0.50, 0.22 + R_AM + G0 + R_SE]), c)
        base_same = bool(np.array_equal(np.floor(x * g - 0.5), np.floor(x2 * g - 0.5)))
        phase = (SE_R2[1] * g) % 1.0
        print(f"  {c:4d}c {g:4d} {len(x):5d} {str(len(x) == R1_COUNTS[c]):5s} {str(same):5s}      {minq:3d}    {mod4}    {ext_err:.1e}  {str(area_ok):5s}"
              f"    {(min_dp - G0) / h:+.4f}       {sh['d_minor'] / D_SE - 1:+.5f}   {phase:.2f}      {fy}  {tie:.3f}"
              f"  (x f-set {fx} · base same as computed 0.433: {base_same})")

    print("\n[a4] old pinned seeder impact_pilot.seed_single_se_disk at the r2 geometry (C3A0-P102 pattern)")
    print("  cells  g    n   cardinal_kept  extent+s/2-R (in s)  (min_dp-g0)/h")
    for c in CELLS:
        g = grid_of(c)
        h = 1.0 / g
        s = 0.5 / g
        x, _ = pilot.seed_single_se_disk(SE_R2, R_SE, g)
        dy = np.abs(x[:, 1] - SE_R2[1])
        kept = bool(np.any(np.isclose(dy, R_SE, rtol=0, atol=1e-12)))
        ext = float(dy.max()) + 0.5 * s
        min_dp = float(np.min(np.linalg.norm(x - AM_R2[None, :], axis=1)) - R_AM - 0.25 * h)
        print(f"  {c:4d}c {g:4d} {len(x):5d}  {str(kept):5s}          {(ext - R_SE) / s:+.3f}               {(min_dp - G0) / h:+.3f}")
    print("  -> the 1-ULP vertex drop (18c, 36c) comes back with the old seeder at any height; r2 single-disc arms use the r2 seeder ([a3]).")

    print("\n[a5] D2 / B / E0")
    th = math.radians(10.0)
    rot = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])   # clockwise 10 deg
    for c in (12, 24):
        g = grid_of(c)
        h = 1.0 / g
        xa, _, _, _ = seed_halfcell_int(SE_R2, c)
        xr = AM_R2[None, :] + (xa - AM_R2[None, :]) @ rot.T
        min_dp_ii = float(np.min(np.linalg.norm(xr - AM_R2[None, :], axis=1)) - R_AM - 0.25 * h)
        cen = xr.mean(axis=0)
        d = R_AM + G0 + R_SE
        se_rot = AM_R2 + d * np.array([math.sin(th), math.cos(th)])
        xi, _, _, _ = seed_halfcell_int(se_rot, c)
        min_dp_i = float(np.min(np.linalg.norm(xi - AM_R2[None, :], axis=1)) - R_AM - 0.25 * h)
        print(f"  D2 {c:2d}c: arm-A set rotated about AM (0.50, 0.220): centre=({cen[0]:.5f}, {cen[1]:.5f}) (min_dp-g0)/h={(min_dp_ii - G0) / h:+.4f}"
              f" | (re-seeded axis-aligned at the rotated centre: {(min_dp_i - G0) / h:+.4f})")
    for c in (12, 24):
        g = grid_of(c)
        h = 1.0 / g
        se = np.array([0.50, 0.430])
        am = np.array([0.50, 0.220 + 0.1 * h])
        x, _, _, _ = seed_halfcell_int(se, c)
        min_dp = float(np.min(np.linalg.norm(x - am[None, :], axis=1)) - R_AM - 0.25 * h)
        fy = np.unique(np.round(stencil_f(x[:, 1], g), 6)).tolist()
        print(f"  B  {c:2d}c (r2 unchanged: SE 0.430, AM 0.220 + 0.1h): min delta_p/h = {min_dp / h:+.4f} (target -0.1) · f-set y {fy}")
    for c in (12, 18, 24, 36):
        g = grid_of(c)
        x, _, _, _ = seed_halfcell_int(np.array([0.5, 0.5]), c)
        fy = np.unique(np.round(stencil_f(x[:, 1], g), 6)).tolist()
        fx = np.unique(np.round(stencil_f(x[:, 0], g), 6)).tolist()
        print(f"  E0 {c:2d}c (r2 unchanged: centre (0.5, 0.5)): n={len(x)} f-set x {fx} y {fy}")


if __name__ == "__main__":
    main()
