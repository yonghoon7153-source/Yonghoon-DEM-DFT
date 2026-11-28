#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage S1-A (2-phase cohesive Mechanofusion AM_P + SE 90:10 wt%) generator.

Implements the author-ratified Stage S1-A pre-registration Rev 3 (S1-D1..D6 +
Codex COATING_S1A_1127 S1X-01..10 + S1-R1..R4) in
docs/reviews/coating_dem_s1a_prereg_draft_20261127.md using Python 3 stdlib only.

Development data only. Zero remote execution or submission from this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from pathlib import Path
from typing import Dict, List, Tuple

# === Ratified Stage S1-A geometry & material constants (SI: m, s, kg, Pa) ===
CGF = 90.0
TYPE_AM = 1
TYPE_SE = 2
TYPE_WALL = 3

D_AM = 0.000810               # 9 um * 90 = 0.810 mm (r_AM = 0.405 mm)
R_AM = 0.5 * D_AM
D_SE = 0.000090               # 1 um * 90 = 0.090 mm (r_SE = 0.045 mm)
R_SE = 0.5 * D_SE
SKIN = 4.5e-5                 # 0.5 * D_SE = 0.045 mm

R_CHAMBER = 0.0125            # D_c = 25.00 mm
R_INNER = 0.0050              # D_in = 10.00 mm
INNER_CENTER = (0.0, -0.00525)  # e_in = 5.25 mm -> h_gap = 2.25 mm (2.7778 d_AM)
L_Z = 0.002025                # 2.50 * D_AM = 2.025 mm (> 2*(D_AM + SKIN) = 1.710 mm)
BOX_XY = 0.0135               # x, y in [-13.5, +13.5] mm
N_POLY = 120                  # 120-gon cylinders

# Scraper (Rev 4: outer root extended 0.35 mm outward along -u so BOTH outer corners c0,c3 lie strictly
# outside R_CHAMBER -> eliminates the 45 deg acute inward end-cap wedge trap that crushed SE at -149.6 deg;
# inner tip & 75 deg peeling face angle are 100% unchanged)
SCRAPER_THETA_DEG = -150.0
SCRAPER_LEN = 0.0020
SCRAPER_OUTER_EXT = 0.00035   # 0.35 mm outward extension behind R_CHAMBER (r(c0)=12.612 mm > 12.500 mm)
SCRAPER_THICK = 0.0004
SCRAPER_DIR = (math.cos(math.radians(75.0)), math.sin(math.radians(75.0)))

# Particle counts (S1-D1 ratified: 90:10 wt%, phi_free = 10.0048 %)
N_AM = 226
N_SE = 54102
N_TOTAL = N_AM + N_SE         # 54,328
INIT_SEED = 32452843
INIT_VMAX = 0.05              # m/s random perturbation |dv_i| <= 0.05 m/s
INIT_SWIRL_FRAC = 0.50        # Rev 4: initial clockwise solid-body swirl = 0.50 * omega x r for g=0 spin-up

# Segregated initial condition bounds (S1X-05 / S1-R1 ratified)
Y_AM_MIN = +0.000650          # +0.650 mm center bound
Y_SE_MAX = -0.000250          # -0.250 mm center bound
MIN_AM_SE_SURF_GAP = 0.000450 # 0.450 mm = 5.0 * D_SE guaranteed surface gap
WALL_CLEAR_AM = 0.5 * D_AM    # 0.405 mm surface gap (center >= 0.810 mm)
WALL_CLEAR_SE = 0.5 * D_SE    # 0.045 mm surface gap (center >= 0.090 mm)

# Material properties (lab20261014 densities + PRECAL_R1_B2_C / hare2026 mechanics)
RHO_AM = 4850.0               # kg/m^3
RHO_SE = 1640.0               # kg/m^3
E_AM = 1.037e9                # Pa
NU_AM = 0.25
E_SE = 2.0e8                  # Pa (200 MPa)
NU_SE = 0.30
E_WALL = 1.48e9               # Pa
NU_WALL = 0.30

COR = 0.30
MU_S = 0.90
MU_R = 0.075
CHAR_VEL = 2.0

# Cohesion (S1-D2 ratified: D2 geomean 3x3 CED_ij at Bo_g = 21.244)
G_REF = 9.81
BO_G = 21.244
RHO_UNCOATED_GAMMA = 0.1      # U: gamma_AM / gamma_SE = 0.1
GAMMA_WALL_REL = 0.0256 * RHO_UNCOATED_GAMMA  # 0.00256 (Hare 2026 tied to uncoated NCM)
STATIC_OVL_CEILING = 0.01     # delta_0 / min(r) <= 1.0 %

# Time schedule (S1-D4 / S1-R1 / S1-R2 ratified)
DT_LITERAL = '1.411e-07'
DT_VAL = 1.411e-7
TOTAL_STEPS = 3540000         # 0.499494 s
HALF_STEPS = 1770000          # 0.249747 s
AVE_EVERY = 100               # 35,400 rows (steps 100..3,540,000)
SNAP_EVERY = 35400            # 4.99494 ms -> Phase 1: 51 frames (first yes), Phase 2: 50 frames (first no)
BURST_STARTS = (1947000, 2301000, 2655000, 3009000, 3363000)
BURST_LEN = 1000              # 201 samples (k=0 seed, k=1..200)
BURST_EVERY = 5               # 0.7055 us
RESTART_EVERY = 500000

# Dry technical gate S1A-0 (D1-T1..D1-T4)
DRY_1K_STEPS = 1000
DRY_1K_BURST_START = 500
DRY_1K_BURST_LEN = 250        # 51 samples
DRY_10K_STEPS = 10000
DRY_10K_BURST_START = 9000
DRY_10K_BURST_LEN = 1000      # 201 samples
DRY_NP_LIST = (4, 10)

# Budgets (D1-T4 & S1-T1b)
DRY_WALLCLOCK_LIMIT_H = 36.0
DRY_MIN_SPS = TOTAL_STEPS / (DRY_WALLCLOCK_LIMIT_H * 3600.0)  # 27.3148148... step/s
DRY_DISK_FREE_MAX_FRAC = 0.50
PROD_WALLCLOCK_LIMIT_H = 48.0

# 6 Arms (S1A-0 dry + S1A-1..4 core 2x2 + S1A-5 N0 null control)
ARMS: Dict[str, dict] = {
    'S1A-0': dict(kind='dry', rpm=2000, coh_set='C', steps=DRY_10K_STEPS,
                  desc='Dry gate (2000 rpm, C, 1k + 10k cohesive contact/throughput/disk probe)'),
    'S1A-1': dict(kind='prod', rpm=1000, coh_set='U', steps=TOTAL_STEPS,
                  desc='Core 2x2 low-speed uncoated baseline (1000 rpm, U, Bo_g=21.244)'),
    'S1A-2': dict(kind='prod', rpm=1000, coh_set='C', steps=TOTAL_STEPS,
                  desc='Core 2x2 low-speed cohesive contrast (1000 rpm, C, Bo_g=21.244)'),
    'S1A-3': dict(kind='prod', rpm=2000, coh_set='U', steps=TOTAL_STEPS,
                  desc='Core 2x2 high-speed uncoated baseline (2000 rpm, U, Bo_g=21.244)'),
    'S1A-4': dict(kind='prod', rpm=2000, coh_set='C', steps=TOTAL_STEPS,
                  desc='Core 2x2 high-speed cohesive primary target (2000 rpm, C, Bo_g=21.244)'),
    'S1A-5': dict(kind='prod', rpm=2000, coh_set='N0', steps=TOTAL_STEPS,
                  desc='Null cohesionless 2-phase control (2000 rpm, N0, Bo_g=0)'),
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def froude_number(rpm: float) -> float:
    omega = 2.0 * math.pi * rpm / 60.0
    return (omega ** 2) * R_CHAMBER / G_REF


def _estar_pair(ti: str, tj: str) -> float:
    e_map = {'AM_P': E_AM, 'SE': E_SE, 'WALL': E_WALL}
    nu_map = {'AM_P': NU_AM, 'SE': NU_SE, 'WALL': NU_WALL}
    return 1.0 / ((1.0 - nu_map[ti] ** 2) / e_map[ti] + (1.0 - nu_map[tj] ** 2) / e_map[tj])


def _rstar_pair(ti: str, tj: str) -> float:
    r_map = {'AM_P': R_AM, 'SE': R_SE}
    if ti == 'WALL':
        ti, tj = tj, ti
    if tj == 'WALL':
        return r_map[ti]
    return r_map[ti] * r_map[tj] / (r_map[ti] + r_map[tj])


def static_pair_overlap(ced: float, ti: str, tj: str) -> float:
    """Equilibrium adhesion-dominated overlap delta_0 / min(r) for pair (ti, tj)."""
    if ced <= 0.0 or (ti == 'WALL' and tj == 'WALL'):
        return 0.0
    rs = _rstar_pair(ti, tj)
    es = _estar_pair(ti, tj)
    r_map = {'AM_P': R_AM, 'SE': R_SE}
    r_min = min(r_map[t] for t in (ti, tj) if t != 'WALL')
    delta0 = (3.0 * math.pi * ced * math.sqrt(rs) / (2.0 * es)) ** 2
    return delta0 / r_min


def ced_matrix_s1a(coh_set: str) -> Tuple[List[List[float]], dict]:
    """Compute exact 3x3 D2 geomean CED_ij matrix (AM_P, SE, WALL) & static overlap summary."""
    names = ('AM_P', 'SE', 'WALL')
    if coh_set == 'N0':
        M = [[0.0, 0.0, 0.0] for _ in range(3)]
        return M, {'coh_set': 'N0', 'max_static_overlap_over_r': 0.0, 'pair_overlaps': {}}
    if coh_set == 'U':
        gamma = {'AM_P': RHO_UNCOATED_GAMMA, 'SE': 1.0, 'WALL': GAMMA_WALL_REL}
    elif coh_set == 'C':
        gamma = {'AM_P': 1.0, 'SE': 1.0, 'WALL': GAMMA_WALL_REL}
    else:
        raise ValueError(f'Unknown cohesion set: {coh_set}')

    m_se = (4.0 / 3.0) * math.pi * (R_SE ** 3) * RHO_SE
    f0_ss = BO_G * m_se * G_REF
    r_ss = _rstar_pair('SE', 'SE')

    M = [[0.0, 0.0, 0.0] for _ in range(3)]
    pair_ov = {}
    max_ov = 0.0
    for i, ti in enumerate(names):
        for j in range(i, 3):
            tj = names[j]
            if ti == 'WALL' and tj == 'WALL':
                continue
            rs = _rstar_pair(ti, tj)
            es = _estar_pair(ti, tj)
            f_ij = f0_ss * math.sqrt(gamma[ti]) * math.sqrt(gamma[tj]) * (rs / r_ss)
            ced_ij = (f_ij * (es ** 2) / (4.5 * (math.pi ** 3) * (rs ** 2))) ** (1.0 / 3.0)
            M[i][j] = M[j][i] = ced_ij
            ov = static_pair_overlap(ced_ij, ti, tj)
            pair_ov[f'{ti}-{tj}'] = ov
            if ov > max_ov:
                max_ov = ov
            if ov > STATIC_OVL_CEILING * (1.0 + 1e-9):
                raise RuntimeError(f'Static overlap ceiling exceeded for {coh_set} {ti}-{tj}: {ov:.6f}')

    return M, {
        'coh_set': coh_set,
        'bo_g': BO_G,
        'gamma_rel': gamma,
        'max_static_overlap_over_r': max_ov,
        'pair_overlaps': pair_ov,
    }


def scraper_geometry() -> dict:
    """Exact scraper centerline endpoints, 4 corners, and verification clearances (Rev 4 outer-root ext)."""
    th = math.radians(SCRAPER_THETA_DEG)
    ox = R_CHAMBER * math.cos(th)
    oy = R_CHAMBER * math.sin(th)
    ux, uy = SCRAPER_DIR
    vx, vy = -uy, ux
    bx = ox - SCRAPER_OUTER_EXT * ux
    by = oy - SCRAPER_OUTER_EXT * uy
    ix = ox + SCRAPER_LEN * ux
    iy = oy + SCRAPER_LEN * uy
    hw = 0.5 * SCRAPER_THICK
    corners = [
        (bx - hw * vx, by - hw * vy),
        (ix - hw * vx, iy - hw * vy),
        (ix + hw * vx, iy + hw * vy),
        (bx + hw * vx, by + hw * vy),
    ]
    icx, icy = INNER_CENTER
    r_inner_tip = math.hypot(ix, iy)
    penetration = R_CHAMBER - r_inner_tip
    cl_inner_clear = math.hypot(ix - icx, iy - icy) - R_INNER
    corner_inner_clear = min(math.hypot(cx - icx, cy - icy) - R_INNER for cx, cy in corners)
    min_outer_corner_r = min(math.hypot(corners[0][0], corners[0][1]), math.hypot(corners[3][0], corners[3][1]))
    max_corner_r = max(math.hypot(cx, cy) for cx, cy in corners)
    max_abs_xy = max(max(abs(cx), abs(cy)) for cx, cy in corners)
    if min_outer_corner_r <= R_CHAMBER:
        raise RuntimeError(f'Scraper outer corner inside Chamber: min_r={min_outer_corner_r:.6e} <= {R_CHAMBER}')
    if max_abs_xy >= BOX_XY:
        raise RuntimeError(f'Scraper corner outside BOX_XY: {max_abs_xy:.6e} >= {BOX_XY}')
    return {
        'outer_tip': (ox, oy),
        'outer_back_center': (bx, by),
        'inner_tip': (ix, iy),
        'u': (ux, uy),
        'v': (vx, vy),
        'corners_ccw': corners,
        'centerline_penetration_m': penetration,
        'centerline_inner_clearance_m': cl_inner_clear,
        'closest_corner_inner_clearance_m': corner_inner_clear,
        'min_outer_corner_radius_m': min_outer_corner_r,
        'max_corner_radius_m': max_corner_r,
        'outer_protrusion_beyond_Rc_m': max_corner_r - R_CHAMBER,
        'max_abs_xy_m': max_abs_xy,
    }


def _cross(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> Tuple[float, float, float]:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _sub(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> Tuple[float, float, float]:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a: Tuple[float, float, float], b: Tuple[float, float, float]) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _norm(a: Tuple[float, float, float]) -> Tuple[float, float, float]:
    mag = math.sqrt(_dot(a, a))
    if mag <= 0.0:
        raise ValueError('Zero-area STL triangle')
    return (a[0] / mag, a[1] / mag, a[2] / mag)


def _format_stl(name: str, triangles: List[Tuple[Tuple[float, float, float],
                                                 Tuple[float, float, float],
                                                 Tuple[float, float, float],
                                                 Tuple[float, float, float]]]) -> str:
    lines = [f'solid {name}']
    for n, p1, p2, p3 in triangles:
        lines.append(f'  facet normal {n[0]:.12e} {n[1]:.12e} {n[2]:.12e}')
        lines.append('    outer loop')
        for p in (p1, p2, p3):
            lines.append(f'      vertex {p[0]:.12e} {p[1]:.12e} {p[2]:.12e}')
        lines.append('    endloop')
        lines.append('  endfacet')
    lines.append(f'endsolid {name}')
    return '\n'.join(lines) + '\n'


def _make_quad_triangles(p0: Tuple[float, float, float],
                         p1: Tuple[float, float, float],
                         p2: Tuple[float, float, float],
                         p3: Tuple[float, float, float],
                         want_normal: Tuple[float, float, float]):
    wn = _norm(want_normal)
    out = []
    for a, b, c in ((p0, p1, p2), (p0, p2, p3)):
        n = _norm(_cross(_sub(b, a), _sub(c, a)))
        if _dot(n, wn) < 0.0:
            b, c = c, b
            n = _norm(_cross(_sub(b, a), _sub(c, a)))
        if _dot(n, wn) <= 0.99:
            raise ValueError(f'Normal alignment failed: dot={_dot(n, wn)}')
        out.append((n, a, b, c))
    return out


def build_cylinder_stl(name: str, radius: float, center: Tuple[float, float],
                       n_poly: int, z0: float, z1: float, inward: bool) -> str:
    cx, cy = center
    tris = []
    for i in range(n_poly):
        th0 = 2.0 * math.pi * i / n_poly
        th1 = 2.0 * math.pi * ((i + 1) % n_poly) / n_poly
        x0, y0 = cx + radius * math.cos(th0), cy + radius * math.sin(th0)
        x1, y1 = cx + radius * math.cos(th1), cy + radius * math.sin(th1)
        thm = 0.5 * (th0 + th1) if i + 1 < n_poly else 2.0 * math.pi * (i + 0.5) / n_poly
        sgn = -1.0 if inward else 1.0
        wn = (sgn * math.cos(thm), sgn * math.sin(thm), 0.0)
        tris.extend(_make_quad_triangles((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), wn))
    return _format_stl(name, tris)


def build_scraper_stl(z0: float = 0.0, z1: float = L_Z) -> str:
    sg = scraper_geometry()
    corners = sg['corners_ccw']
    tris = []
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        wn = (y1 - y0, -(x1 - x0), 0.0)
        tris.extend(_make_quad_triangles((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), wn))
    return _format_stl('Scraper', tris)


def point_to_scraper_dist_xy(x: float, y: float, sg: dict) -> float:
    """Exact 2D Euclidean distance from (x, y) to the closed scraper rectangle."""
    ox, oy = sg['outer_tip']
    ux, uy = sg['u']
    vx, vy = sg['v']
    dx, dy = x - ox, y - oy
    s = dx * ux + dy * uy
    t = dx * vx + dy * vy
    hw = 0.5 * SCRAPER_THICK
    ds = 0.0 if -SCRAPER_OUTER_EXT <= s <= SCRAPER_LEN else (-SCRAPER_OUTER_EXT - s if s < -SCRAPER_OUTER_EXT else s - SCRAPER_LEN)
    dt = 0.0 if -hw <= t <= hw else (-hw - t if t < -hw else t - hw)
    return math.hypot(ds, dt)


def _check_min_pp_distance(pts: List[Tuple[float, float, float]], d_diam: float) -> float:
    """Exact z-periodic minimum-image pairwise distance check via spatial grid."""
    cell = d_diam
    nz = max(1, int(math.floor(L_Z / cell)))
    cz = L_Z / nz
    grid: Dict[Tuple[int, int, int], List[int]] = {}
    for idx, (x, y, z) in enumerate(pts):
        key = (int(math.floor(x / cell)), int(math.floor(y / cell)), int(math.floor(z / cz)) % nz)
        grid.setdefault(key, []).append(idx)

    min_dist = 1e9
    for idx, (x, y, z) in enumerate(pts):
        gx = int(math.floor(x / cell))
        gy = int(math.floor(y / cell))
        gz = int(math.floor(z / cz)) % nz
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nb = grid.get((gx + dx, gy + dy, (gz + dz) % nz))
                    if not nb:
                        continue
                    for j in nb:
                        if j <= idx:
                            continue
                        xj, yj, zj = pts[j]
                        ddz = zj - z
                        ddz -= L_Z * round(ddz / L_Z)
                        dist = math.sqrt((xj - x) ** 2 + (yj - y) ** 2 + ddz * ddz)
                        if dist < min_dist:
                            min_dist = dist
                        if dist <= d_diam:
                            raise RuntimeError(f'Initial pp overlap: {idx}-{j} dist={dist:.9e} <= {d_diam}')
    return min_dist


def generate_initial_particles(n_am: int = N_AM, n_se: int = N_SE,
                               seed: int = INIT_SEED) -> Tuple[List[Tuple[int, float, float, float, float, float, float]], dict]:
    """Deterministically generate segregated 2-phase initial state (S1X-05 / S1-R1).

    AM_P: y >= +0.650 mm, wall surface gap >= 0.5 d_AM, zero AM-AM overlap.
    SE:   y <= -0.250 mm, wall surface gap >= 0.5 d_SE, zero SE-SE overlap.
    Guarantees actual AM_P-SE surface gap >= 0.450 mm = 5.0 d_SE and exact zero total linear momentum.
    """
    rng = random.Random(seed)
    sg = scraper_geometry()
    icx, icy = INNER_CENTER

    # 1. Place AM_P (type 1) on 2 z-layers in upper region y >= Y_AM_MIN
    am_wall_center = R_AM + WALL_CLEAR_AM  # 0.810 mm
    am_jit_xy = 1.5e-5
    am_jit_z = 2.0e-5
    am_wall_pad = am_wall_center + am_jit_xy + 2e-6
    am_a = 0.000900  # > D_AM + 2*sqrt(2)*am_jit_xy
    am_dy = am_a * math.sqrt(3.0) / 2.0
    am_z_layers = [0.25 * L_Z, 0.75 * L_Z]  # dz = 1.0125 mm > D_AM = 0.810 mm

    am_cands: List[Tuple[float, float, float]] = []
    for k, z0 in enumerate(am_z_layers):
        shx = (0.5 * am_a) if (k % 2 == 1) else 0.0
        shy = (am_dy / 3.0) if (k % 2 == 1) else 0.0
        ny = int(math.ceil(R_CHAMBER / am_dy)) + 2
        nx = int(math.ceil(R_CHAMBER / am_a)) + 2
        for iy in range(0, ny + 1):
            y = iy * am_dy + shy
            if y < Y_AM_MIN + am_jit_xy + 1e-7 or y > R_CHAMBER - am_wall_pad:
                continue
            row_x = (0.5 * am_a) if (iy % 2 != 0) else 0.0
            for ix in range(-nx, nx + 1):
                x = ix * am_a + row_x + shx
                if math.hypot(x, y) > R_CHAMBER - am_wall_pad:
                    continue
                if math.hypot(x - icx, y - icy) < R_INNER + am_wall_pad:
                    continue
                if point_to_scraper_dist_xy(x, y, sg) < am_wall_pad:
                    continue
                jx = rng.uniform(-am_jit_xy, am_jit_xy)
                jy = rng.uniform(-am_jit_xy, am_jit_xy)
                jz = rng.uniform(-am_jit_z, am_jit_z)
                am_cands.append((x + jx, y + jy, (z0 + jz) % L_Z))

    if len(am_cands) < n_am:
        raise RuntimeError(f'Not enough AM_P lattice sites: {len(am_cands)} < {n_am}')
    rng.shuffle(am_cands)
    am_pts = am_cands[:n_am]

    # 2. Place SE (type 2) on 12 z-layers in lower region y <= Y_SE_MAX
    se_wall_center = R_SE + WALL_CLEAR_SE  # 0.090 mm
    se_jit_xy = 6.0e-6
    se_jit_z = 6.0e-6
    se_wall_pad = se_wall_center + se_jit_xy + 1e-6
    se_a = 0.000160  # > D_SE = 0.090 mm with wide margin
    se_dy = se_a * math.sqrt(3.0) / 2.0
    n_se_layers = 12
    se_z_layers = [(k + 0.5) * (L_Z / n_se_layers) for k in range(n_se_layers)]  # dz = 0.16875 mm

    se_cands: List[Tuple[float, float, float]] = []
    for k, z0 in enumerate(se_z_layers):
        shx = (0.5 * se_a) if (k % 2 == 1) else 0.0
        shy = (se_dy / 3.0) if (k % 2 == 1) else 0.0
        ny_max = int(math.ceil(R_CHAMBER / se_dy)) + 2
        nx_max = int(math.ceil(R_CHAMBER / se_a)) + 2
        for iy in range(-ny_max, 1):
            y = iy * se_dy + shy
            if y > Y_SE_MAX - se_jit_xy - 1e-7 or y < -(R_CHAMBER - se_wall_pad):
                continue
            row_x = (0.5 * se_a) if (iy % 2 != 0) else 0.0
            for ix in range(-nx_max, nx_max + 1):
                x = ix * se_a + row_x + shx
                if math.hypot(x, y) > R_CHAMBER - se_wall_pad:
                    continue
                if math.hypot(x - icx, y - icy) < R_INNER + se_wall_pad:
                    continue
                if point_to_scraper_dist_xy(x, y, sg) < se_wall_pad:
                    continue
                jx = rng.uniform(-se_jit_xy, se_jit_xy)
                jy = rng.uniform(-se_jit_xy, se_jit_xy)
                jz = rng.uniform(-se_jit_z, se_jit_z)
                se_cands.append((x + jx, y + jy, (z0 + jz) % L_Z))

    if len(se_cands) < n_se:
        raise RuntimeError(f'Not enough SE lattice sites: {len(se_cands)} < {n_se}')
    rng.shuffle(se_cands)
    se_pts = se_cands[:n_se]

    # 3. Deterministic velocities |v_i| <= INIT_VMAX with EXACT zero total linear momentum (mass-weighted!)
    m_am = (4.0 / 3.0) * math.pi * (R_AM ** 3) * RHO_AM
    m_se = (4.0 / 3.0) * math.pi * (R_SE ** 3) * RHO_SE
    masses = [m_am] * n_am + [m_se] * n_se
    m_tot = sum(masses)

    raw_v: List[Tuple[float, float, float]] = []
    for _ in range(n_am + n_se):
        while True:
            vx = rng.uniform(-INIT_VMAX, INIT_VMAX)
            vy = rng.uniform(-INIT_VMAX, INIT_VMAX)
            vz = rng.uniform(-INIT_VMAX, INIT_VMAX)
            if vx * vx + vy * vy + vz * vz <= INIT_VMAX * INIT_VMAX:
                raw_v.append((vx, vy, vz))
                break

    px = sum(m * v[0] for m, v in zip(masses, raw_v))
    py = sum(m * v[1] for m, v in zip(masses, raw_v))
    pz = sum(m * v[2] for m, v in zip(masses, raw_v))
    vcm_x, vcm_y, vcm_z = px / m_tot, py / m_tot, pz / m_tot
    vels = [(v[0] - vcm_x, v[1] - vcm_y, v[2] - vcm_z) for v in raw_v]
    max_speed = max(math.sqrt(vx * vx + vy * vy + vz * vz) for vx, vy, vz in vels)
    if max_speed > INIT_VMAX:
        scale = (INIT_VMAX * 0.999999) / max_speed
        vels = [(vx * scale, vy * scale, vz * scale) for vx, vy, vz in vels]
        max_speed = max(math.sqrt(vx * vx + vy * vy + vz * vz) for vx, vy, vz in vels)

    # 4. Exact post-placement verification (S1X-05 / D1-T3)
    min_am_y = min(y for _, y, _ in am_pts)
    max_se_y = max(y for _, y, _ in se_pts)
    if min_am_y < Y_AM_MIN:
        raise RuntimeError(f'AM_P y bound violated: {min_am_y:.9e} < {Y_AM_MIN}')
    if max_se_y > Y_SE_MAX:
        raise RuntimeError(f'SE y bound violated: {max_se_y:.9e} > {Y_SE_MAX}')

    am_se_y_surface_gap = (min_am_y - max_se_y) - (R_AM + R_SE)
    if am_se_y_surface_gap < MIN_AM_SE_SURF_GAP - 1e-12:
        raise RuntimeError(f'AM_P-SE surface gap violation: {am_se_y_surface_gap:.9e} < {MIN_AM_SE_SURF_GAP}')

    min_am_am_dist = _check_min_pp_distance(am_pts, D_AM)
    min_se_se_dist = _check_min_pp_distance(se_pts, D_SE)

    def _wall_gaps(pts: List[Tuple[float, float, float]], r_p: float) -> Tuple[float, float, float]:
        g_ch = min(R_CHAMBER - math.hypot(x, y) - r_p for x, y, _ in pts)
        g_in = min(math.hypot(x - icx, y - icy) - R_INNER - r_p for x, y, _ in pts)
        g_sc = min(point_to_scraper_dist_xy(x, y, sg) - r_p for x, y, _ in pts)
        return g_ch, g_in, g_sc

    am_g_ch, am_g_in, am_g_sc = _wall_gaps(am_pts, R_AM)
    se_g_ch, se_g_in, se_g_sc = _wall_gaps(se_pts, R_SE)
    if min(am_g_ch, am_g_in, am_g_sc) < WALL_CLEAR_AM:
        raise RuntimeError(f'AM_P wall clearance violated: {(am_g_ch, am_g_in, am_g_sc)}')
    if min(se_g_ch, se_g_in, se_g_sc) < WALL_CLEAR_SE:
        raise RuntimeError(f'SE wall clearance violated: {(se_g_ch, se_g_in, se_g_sc)}')

    particles: List[Tuple[int, float, float, float, float, float, float]] = []
    for i, (x, y, z) in enumerate(am_pts):
        vx, vy, vz = vels[i]
        particles.append((TYPE_AM, x, y, z, vx, vy, vz))
    for j, (x, y, z) in enumerate(se_pts):
        vx, vy, vz = vels[n_am + j]
        particles.append((TYPE_SE, x, y, z, vx, vy, vz))

    net_p = [
        sum(m * p[4] for m, p in zip(masses, particles)),
        sum(m * p[5] for m, p in zip(masses, particles)),
        sum(m * p[6] for m, p in zip(masses, particles)),
    ]
    v_free = (math.pi * (R_CHAMBER ** 2 - R_INNER ** 2)) * L_Z
    v_am_tot = n_am * (4.0 / 3.0) * math.pi * (R_AM ** 3)
    v_se_tot = n_se * (4.0 / 3.0) * math.pi * (R_SE ** 3)

    stats = {
        'n_am': n_am,
        'n_se': n_se,
        'n_total': n_am + n_se,
        'am_candidate_pool': len(am_cands),
        'se_candidate_pool': len(se_cands),
        'seed': seed,
        'total_mass_g': m_tot * 1e3,
        'se_wt_pct': 100.0 * (n_se * m_se) / m_tot,
        'phi_free_pct': 100.0 * (v_am_tot + v_se_tot) / v_free,
        'min_am_y_m': min_am_y,
        'max_se_y_m': max_se_y,
        'min_am_se_surface_gap_m': am_se_y_surface_gap,
        'min_am_am_center_dist_m': min_am_am_dist,
        'min_se_se_center_dist_m': min_se_se_dist,
        'am_wall_surface_gaps_m': {'Chamber': am_g_ch, 'InnerPiece': am_g_in, 'Scraper': am_g_sc},
        'se_wall_surface_gaps_m': {'Chamber': se_g_ch, 'InnerPiece': se_g_in, 'Scraper': se_g_sc},
        'initial_am_se_contacts': 0,
        'initial_se_se_overlaps': 0,
        'max_init_speed_m_s': max_speed,
        'net_linear_momentum_kg_m_s': net_p,
    }
    return particles, stats


def format_read_data(particles: List[Tuple[int, float, float, float, float, float, float]],
                     rpm: float = 0.0, swirl_frac: float = INIT_SWIRL_FRAC) -> str:
    """Format LIGGGHTS atom_style granular read_data file with identical positions + clockwise swirl (Rev 4)."""
    omega = 2.0 * math.pi * rpm / 60.0
    sw = swirl_frac * omega
    lines = [
        f'# Stage S1-A 2-phase cohesive MF DEM segregated initial state (rpm={rpm:g}, swirl_frac={swirl_frac:g}, units si)',
        '',
        f'{len(particles)} atoms',
        '3 atom types',
        '',
        f'{-BOX_XY:.12g} {BOX_XY:.12g} xlo xhi',
        f'{-BOX_XY:.12g} {BOX_XY:.12g} ylo yhi',
        f'0.0 {L_Z:.12g} zlo zhi',
        '',
        'Atoms',
        '',
    ]
    for i, (atype, x, y, z, _, _, _) in enumerate(particles, 1):
        diam = D_AM if atype == TYPE_AM else D_SE
        rho = RHO_AM if atype == TYPE_AM else RHO_SE
        lines.append(f'{i} {atype} {diam:.12g} {rho:.12g} {x:.15e} {y:.15e} {z:.15e}')
    lines.extend(['', 'Velocities', ''])
    for i, (_, x, y, _, vx, vy, vz) in enumerate(particles, 1):
        # Clockwise chamber omega_vec = (0, 0, -omega) -> omega_vec x r = (+omega*y, -omega*x, 0)
        vx_tot = vx + sw * y
        vy_tot = vy - sw * x
        lines.append(f'{i} {vx_tot:.15e} {vy_tot:.15e} {vz:.15e} 0.0 0.0 0.0')
    return '\n'.join(lines) + '\n'


def _format_3x3_matrix(M: List[List[float]]) -> str:
    rows = []
    for r in range(3):
        vals = ' '.join(f'{M[r][c]:.7e}' if M[r][c] != 0.0 else '0' for c in range(3))
        suffix = ' &' if r < 2 else ''
        rows.append(f'    {vals}{suffix}')
    return '\n'.join(rows)


def _format_const_3x3(val: float) -> str:
    row = f'{val:g} {val:g} {val:g}'
    return f'    {row} &\n    {row} &\n    {row}'


def render_deck(arm_id: str, wall_local_mode: str = 'full_ft',
                dry_variant: str = '10k') -> str:
    """Render deterministic LIGGGHTS input deck for Stage S1-A (S1A-0..S1A-5)."""
    cfg = ARMS[arm_id]
    period = 60.0 / cfg['rpm']
    M_ced, _ = ced_matrix_s1a(cfg['coh_set'])

    if wall_local_mode == 'full_ft':
        wall_compute = 'compute pw all wall/gran/local id pos delta force_normal force_tangential'
        wall_cols = ' '.join(f'c_pw[{i}]' for i in range(1, 17))
    elif wall_local_mode == 'full':
        wall_compute = 'compute pw all wall/gran/local id pos delta force_normal'
        wall_cols = ' '.join(f'c_pw[{i}]' for i in range(1, 14))
    else:
        raise ValueError(f'Unknown wall_local_mode: {wall_local_mode}')

    pp_compute = 'compute pp all pair/gran/local pos id force contactArea delta contactPoint'
    pp_cols = ' '.join(f'c_pp[{i}]' for i in range(1, 18))

    ave_cols = (
        'f_InnerPiece[1] f_InnerPiece[2] f_InnerPiece[3] '
        'f_Chamber[1] f_Chamber[2] f_Chamber[3] f_Chamber[4] f_Chamber[5] f_Chamber[6] '
        'f_Scraper[1] f_Scraper[2] f_Scraper[3]'
    )
    atom_fmt = '%d %d %.17g %.17g %.17g %.17g %.17g %.17g'

    header = f"""# Stage S1-A 2-phase cohesive MF DEM — {arm_id}: {cfg['desc']}
# Generated by scripts/make_coating_s1a_decks.py (Rev 4: S1A-1 scraper outer-root ext 0.35 mm + 0.5*omega swirl)
# coh_set={cfg['coh_set']}  wall_local_mode={wall_local_mode}  dry_variant={dry_variant if cfg['kind']=='dry' else 'prod'}

atom_style      granular
atom_modify     map array sort 0 0
hard_particles  yes
boundary        f f p
newton          off
communicate     single vel yes
units           si
processors      * * 1

read_data       ../common/init_s1a_N{N_TOTAL}_seed{INIT_SEED}_rpm{cfg['rpm']}.data

neighbor        {SKIN:.4g} bin
neigh_modify    delay 0 check yes

# Material properties: type 1 = AM_P (0.810 mm), type 2 = SE (0.090 mm), type 3 = rigid WALL mesh
fix m1 all property/global youngsModulus peratomtype {E_AM:.4g} {E_SE:.4g} {E_WALL:.4g}
fix m2 all property/global poissonsRatio peratomtype {NU_AM:.2f} {NU_SE:.2f} {NU_WALL:.2f}
fix m3 all property/global coefficientRestitution peratomtypepair 3 &
{_format_const_3x3(COR)}
fix m4 all property/global coefficientFriction peratomtypepair 3 &
{_format_const_3x3(MU_S)}
fix m5 all property/global coefficientRollingFriction peratomtypepair 3 &
{_format_const_3x3(MU_R)}
fix mC all property/global cohesionEnergyDensity peratomtypepair 3 &
{_format_3x3_matrix(M_ced)}
fix m9 all property/global characteristicVelocity scalar {CHAR_VEL:g}

# Keyword order fixed: tangential history -> cohesion sjkr -> rolling_friction cdt
pair_style      gran model hertz tangential history cohesion sjkr rolling_friction cdt
pair_coeff      * *
timestep        {DT_LITERAL}

# Meshes (z in [0, 2.025 mm], gap = 2.25 mm, periodic z, no gravity g=0)
fix Chamber    all mesh/surface/stress file ../common/Chamber.stl    type 3 reference_point 0.0 0.0 0.0
fix InnerPiece all mesh/surface/stress file ../common/InnerPiece.stl type 3 reference_point 0.0 -0.00525 0.0
fix Scraper    all mesh/surface/stress file ../common/Scraper.stl    type 3 reference_point 0.0 0.0 0.0
fix walls all wall/gran model hertz tangential history cohesion sjkr rolling_friction cdt &
    mesh n_meshes 3 meshes Chamber InnerPiece Scraper

# Clockwise rotation: axis 0 0 -1 at {cfg['rpm']} rpm (period = {period:.12g} s)
fix mvChamber all move/mesh mesh Chamber rotate origin 0.0 0.0 0.0 axis 0.0 0.0 -1.0 period {period:.12g}

fix integr all nve/sphere

{pp_compute}
{wall_compute}
compute rke all erotate/sphere

thermo_style    custom step atoms ke c_rke f_InnerPiece[1] f_InnerPiece[2] f_Chamber[6]
thermo_modify   lost error norm no

shell mkdir post
shell mkdir restart

fix f_ave all ave/time 1 {AVE_EVERY} {AVE_EVERY} {ave_cols} file post/forces.txt
"""

    if cfg['kind'] == 'dry':
        if dry_variant == '1k':
            tot_s, b_start, b_len, snap_ev, th_ev = DRY_1K_STEPS, DRY_1K_BURST_START, DRY_1K_BURST_LEN, 500, 100
        elif dry_variant == '10k':
            tot_s, b_start, b_len, snap_ev, th_ev = DRY_10K_STEPS, DRY_10K_BURST_START, DRY_10K_BURST_LEN, 5000, 1000
        else:
            raise ValueError(f'Unknown dry_variant: {dry_variant}')

        rem = tot_s - b_start - b_len
        lines = [
            f'thermo          {th_ev}',
            '',
            f'# S1A-0 Dry gate ({dry_variant}): {tot_s} steps, synchronized burst [{b_start}, {b_start + b_len}]',
            f'dump dmp_init all custom {snap_ev} post/snap_dry.liggghts id type x y z vx vy vz',
            f'dump_modify dmp_init format "{atom_fmt}" first yes',
            f'run {b_start}',
            f'dump dmp_ba all custom {BURST_EVERY} post/burst_dry_atoms.liggghts id type x y z vx vy vz',
            f'dump_modify dmp_ba format "{atom_fmt}" first yes',
            f'dump dmp_pp all local {BURST_EVERY} post/burst_dry_pp.liggghts {pp_cols}',
            'dump_modify dmp_pp first yes',
            f'dump dmp_pw all local {BURST_EVERY} post/burst_dry_pw.liggghts {wall_cols}',
            'dump_modify dmp_pw first yes',
            f'run {b_len}',
            'undump dmp_ba',
            'undump dmp_pp',
            'undump dmp_pw',
        ]
        if rem > 0:
            lines.append(f'run {rem}')
        lines.append('undump dmp_init')
        return header + '\n'.join(lines) + '\n'

    # Production arm (S1A-1..S1A-5): 3,540,000 steps (0.499494 s)
    lines = [
        'thermo          10000',
        f'restart         {RESTART_EVERY} restart/a.bin restart/b.bin',
        '',
        '# Phase 1: 0..1,770,000 every 35,400 steps (51 frames, first yes)',
        f'dump dmp_init all custom {SNAP_EVERY} post/snap_init.liggghts id type x y z vx vy vz',
        f'dump_modify dmp_init format "{atom_fmt}" first yes',
        f'run {HALF_STEPS}',
        'undump dmp_init',
        '',
        '# Phase 2 (S1X-02 / S1-R1): left-open (1,770,000, 3,540,000] every 35,400 steps (exact 50 frames, k=1..50)',
        f'dump dmp_eval all custom {SNAP_EVERY} post/snap_eval.liggghts id type x y z vx vy vz',
        f'dump_modify dmp_eval format "{atom_fmt}" first no',
        '',
        '# Phase 2 synchronized 5 burst windows: each 1,000 steps, stride 5 (201 samples, k=0 seed)',
    ]
    cur = HALF_STEPS
    for wi, s0 in enumerate(BURST_STARTS, 1):
        if s0 > cur:
            lines.append(f'run {s0 - cur}')
            cur = s0
        lines.extend([
            f'dump dmp_ba_{wi} all custom {BURST_EVERY} post/burst_w{wi}_atoms.liggghts id type x y z vx vy vz',
            f'dump_modify dmp_ba_{wi} format "{atom_fmt}" first yes',
            f'dump dmp_pp_{wi} all local {BURST_EVERY} post/burst_w{wi}_pp.liggghts {pp_cols}',
            f'dump_modify dmp_pp_{wi} first yes',
            f'dump dmp_pw_{wi} all local {BURST_EVERY} post/burst_w{wi}_pw.liggghts {wall_cols}',
            f'dump_modify dmp_pw_{wi} first yes',
            f'run {BURST_LEN}',
            f'undump dmp_ba_{wi}',
            f'undump dmp_pp_{wi}',
            f'undump dmp_pw_{wi}',
            '',
        ])
        cur += BURST_LEN
    if cur < TOTAL_STEPS:
        lines.append(f'run {TOTAL_STEPS - cur}')
    lines.extend([
        'undump dmp_eval',
        'write_restart restart/final.bin',
    ])
    return header + '\n'.join(lines) + '\n'


def render_local_dry_runner(lmp_bin_expr: str) -> str:
    """Runner script for S1A-0 dry technical gate (1k + 10k across NP 4, 10) on local workstation."""
    return f"""#!/usr/bin/env bash
set -u
export OMP_NUM_THREADS=1
LMP_BIN="${{LMP_BIN:-}}"
if [ -z "$LMP_BIN" ]; then
  for cand in "{lmp_bin_expr}" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_auto" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_auto" "$HOME/LIGGGHTS-PUBLIC/src/lmp_novtk" "$(command -v lmp_auto 2>/dev/null || true)" "$(command -v lmp_mpi 2>/dev/null || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then LMP_BIN="$cand"; break; fi
  done
fi
if [ -z "$LMP_BIN" ] || [ ! -x "$LMP_BIN" ]; then
  echo "STOP: LIGGGHTS binary not found/executable (set LMP_BIN=/path/to/lmp_auto)"
  exit 1
fi
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
df -B1 "$ROOT_DIR" | awk 'NR==2{{print $4}}' > "$ROOT_DIR/disk_free_bytes.txt"
echo "=== STAGE S1A-0 DRY TECHNICAL GATE (1k + 10k, NP 4 & 10) ==="
echo "LMP_BIN=$LMP_BIN"
echo "DISK_FREE_BYTES=$(cat "$ROOT_DIR/disk_free_bytes.txt")"
sha256sum "$LMP_BIN"
for variant in 1k 10k; do
  for np in 4 10; do
    RUN_DIR="$ROOT_DIR/S1A-0_${{variant}}_np${{np}}"
    mkdir -p "$RUN_DIR"
    cp "$ROOT_DIR/S1A-0/in.s1a_${{variant}}" "$RUN_DIR/in.s1a"
    echo "--- START S1A-0 ${{variant}} np=$np ($(date '+%Y-%m-%d %H:%M:%S %Z')) ---"
    t0=$(date +%s.%N)
    (cd "$RUN_DIR" && mpirun --oversubscribe --bind-to none -np "$np" "$LMP_BIN" -in in.s1a > log.s1a 2>&1)
    rc=$?
    t1=$(date +%s.%N)
    el=$(python3 -c "print(f'{{float(\"$t1\")-float(\"$t0\"):.3f}}')")
    echo "$rc" > "$RUN_DIR/exit_rc.txt"
    echo "$el" > "$RUN_DIR/elapsed_s.txt"
    echo "--- END S1A-0 ${{variant}} np=$np rc=$rc elapsed=${{el}}s ---"
  done
done
echo "S1A_0_DRY_ALL_DONE"
"""


def render_local_prod_runner(lmp_bin_expr: str) -> str:
    """Runner script for S1A-1..S1A-5 production arms (run ONLY after S1A-0 D1-T1..D1-T4 PASS)."""
    return f"""#!/usr/bin/env bash
set -u
export OMP_NUM_THREADS=1
NP="${{1:-}}"
if [ -z "$NP" ]; then
  echo "Usage: bash run_s1a_prod_local.sh <NP_from_S1A_0> [arm1 arm2 ...]"
  exit 2
fi
shift || true
ARMS=("$@")
if [ "${{#ARMS[@]}}" -eq 0 ]; then
  ARMS=(S1A-1 S1A-2 S1A-3 S1A-4 S1A-5)
fi
LMP_BIN="${{LMP_BIN:-}}"
if [ -z "$LMP_BIN" ]; then
  for cand in "{lmp_bin_expr}" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_auto" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_auto" "$HOME/LIGGGHTS-PUBLIC/src/lmp_novtk" "$(command -v lmp_auto 2>/dev/null || true)" "$(command -v lmp_mpi 2>/dev/null || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then LMP_BIN="$cand"; break; fi
  done
fi
if [ -z "$LMP_BIN" ] || [ ! -x "$LMP_BIN" ]; then
  echo "STOP: LIGGGHTS binary not found/executable (set LMP_BIN=/path/to/lmp_auto)"
  exit 1
fi
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
for arm in "${{ARMS[@]}}"; do
  RUN_DIR="$ROOT_DIR/$arm"
  if [ ! -f "$RUN_DIR/in.s1a" ]; then
    echo "STOP: missing $RUN_DIR/in.s1a"
    exit 1
  fi
  echo "=== START $arm np=$NP ($(date '+%Y-%m-%d %H:%M:%S %Z')) ==="
  t0=$(date +%s.%N)
  (cd "$RUN_DIR" && mpirun --oversubscribe --bind-to none -np "$NP" "$LMP_BIN" -in in.s1a > log.s1a 2>&1)
  rc=$?
  t1=$(date +%s.%N)
  el=$(python3 -c "print(f'{{float(\"$t1\")-float(\"$t0\"):.3f}}')")
  echo "$rc" > "$RUN_DIR/exit_rc.txt"
  echo "$el" > "$RUN_DIR/elapsed_s.txt"
  echo "=== END $arm rc=$rc elapsed=${{el}}s ==="
  if [ "$rc" -ne 0 ]; then
    echo "STOP: $arm failed with rc=$rc"
    exit "$rc"
  fi
done
echo "S1A_PROD_ALL_DONE"
"""


def generate_bundle(out_dir: Path, wall_local_mode: str = 'full_ft',
                    lmp_bin_expr: str = '$HOME/LIGGGHTS-PUBLIC/src/lmp_auto') -> dict:
    out_dir = Path(out_dir)
    common = out_dir / 'common'
    common.mkdir(parents=True, exist_ok=True)

    # 1. STL meshes (z in [0, 2.025 mm], gap = 2.25 mm)
    stl_chamber = build_cylinder_stl('Chamber', R_CHAMBER, (0.0, 0.0), N_POLY, 0.0, L_Z, inward=True)
    stl_inner = build_cylinder_stl('InnerPiece', R_INNER, INNER_CENTER, N_POLY, 0.0, L_Z, inward=False)
    stl_scraper = build_scraper_stl(0.0, L_Z)
    (common / 'Chamber.stl').write_text(stl_chamber, encoding='utf-8', newline='\n')
    (common / 'InnerPiece.stl').write_text(stl_inner, encoding='utf-8', newline='\n')
    (common / 'Scraper.stl').write_text(stl_scraper, encoding='utf-8', newline='\n')

    # 2. Common segregated initial particle positions + speed-matched 0.5*omega swirl (Rev 4)
    particles, init_stats = generate_initial_particles(N_AM, N_SE, INIT_SEED)
    init_stats['init_swirl_frac'] = INIT_SWIRL_FRAC
    init_files_sha: Dict[str, str] = {}
    for rpm_v in sorted({cfg['rpm'] for cfg in ARMS.values()}):
        init_name = f'init_s1a_N{N_TOTAL}_seed{INIT_SEED}_rpm{rpm_v}.data'
        init_path = common / init_name
        init_path.write_text(format_read_data(particles, rpm=float(rpm_v), swirl_frac=INIT_SWIRL_FRAC),
                             encoding='utf-8', newline='\n')
        init_files_sha[init_name] = sha256_file(init_path)

    # 3. Cohesion matrices & static overlap proof
    cohesion_info = {}
    for cs in ('U', 'C', 'N0'):
        M, meta = ced_matrix_s1a(cs)
        cohesion_info[cs] = {'matrix_J_m3': M, **meta}

    # 4. Decks for all 6 arms (S1A-0 has 1k + 10k; S1A-1..5 have prod)
    arm_meta = {}
    for arm_id, cfg in ARMS.items():
        adir = out_dir / arm_id
        adir.mkdir(parents=True, exist_ok=True)
        if cfg['kind'] == 'dry':
            d1k = adir / 'in.s1a_1k'
            d10k = adir / 'in.s1a_10k'
            d1k.write_text(render_deck(arm_id, wall_local_mode=wall_local_mode, dry_variant='1k'),
                           encoding='utf-8', newline='\n')
            d10k.write_text(render_deck(arm_id, wall_local_mode=wall_local_mode, dry_variant='10k'),
                            encoding='utf-8', newline='\n')
            arm_meta[arm_id] = {
                **cfg,
                'froude': froude_number(cfg['rpm']),
                'deck_1k_rel': f'{arm_id}/in.s1a_1k',
                'deck_1k_sha256': sha256_file(d1k),
                'deck_10k_rel': f'{arm_id}/in.s1a_10k',
                'deck_10k_sha256': sha256_file(d10k),
            }
        else:
            dp = adir / 'in.s1a'
            dp.write_text(render_deck(arm_id, wall_local_mode=wall_local_mode),
                          encoding='utf-8', newline='\n')
            arm_meta[arm_id] = {
                **cfg,
                'froude': froude_number(cfg['rpm']),
                'deck_rel': f'{arm_id}/in.s1a',
                'deck_sha256': sha256_file(dp),
            }

    # 5. Local workstation runners
    (out_dir / 'run_s1a_0_dry_local.sh').write_text(
        render_local_dry_runner(lmp_bin_expr), encoding='utf-8', newline='\n'
    )
    (out_dir / 'run_s1a_prod_local.sh').write_text(
        render_local_prod_runner(lmp_bin_expr), encoding='utf-8', newline='\n'
    )

    # 6. Manifest JSON
    manifest = {
        'schema': 'coating-s1a-bundle-v1',
        'prereg_ref': 'docs/reviews/coating_dem_s1a_prereg_draft_20261127.md (Rev 4: scraper outer-root ext + 0.5*omega swirl)',
        'wall_local_mode': wall_local_mode,
        'geometry': {
            'cgf': CGF, 'd_am_m': D_AM, 'd_se_m': D_SE, 'skin_m': SKIN,
            'R_chamber_m': R_CHAMBER, 'R_inner_m': R_INNER,
            'inner_center_m': list(INNER_CENTER),
            'h_gap_m': R_CHAMBER - (abs(INNER_CENTER[1]) + R_INNER),
            'L_z_m': L_Z, 'n_poly': N_POLY, 'scraper': scraper_geometry(),
        },
        'cohesion': cohesion_info,
        'schedule': {
            'dt_literal': DT_LITERAL, 'dt_s': DT_VAL,
            'total_steps': TOTAL_STEPS, 'half_steps': HALF_STEPS,
            't_phys_s': TOTAL_STEPS * DT_VAL,
            'ave_every': AVE_EVERY, 'snap_every': SNAP_EVERY,
            'burst_starts': list(BURST_STARTS), 'burst_len': BURST_LEN, 'burst_every': BURST_EVERY,
            'dry_1k_steps': DRY_1K_STEPS, 'dry_10k_steps': DRY_10K_STEPS,
            'dry_wallclock_limit_h': DRY_WALLCLOCK_LIMIT_H,
            'dry_min_sps': DRY_MIN_SPS,
            'prod_wallclock_limit_h': PROD_WALLCLOCK_LIMIT_H,
        },
        'common_files': {
            'Chamber.stl': sha256_file(common / 'Chamber.stl'),
            'InnerPiece.stl': sha256_file(common / 'InnerPiece.stl'),
            'Scraper.stl': sha256_file(common / 'Scraper.stl'),
            **init_files_sha,
        },
        'init_stats': init_stats,
        'arms': arm_meta,
    }
    (out_dir / 's1a_manifest.json').write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n',
        encoding='utf-8', newline='\n',
    )
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description='Generate Stage S1-A 2-phase cohesive MF DEM decks, STLs, and runners.')
    ap.add_argument('--out', required=True, help='Output bundle directory')
    ap.add_argument('--wall-local-mode', choices=('full_ft', 'full'), default='full_ft',
                    help='wall/gran/local columns: full_ft (with force_tangential, 16 cols) or full (13 cols)')
    ap.add_argument('--lmp-bin', default='$HOME/LIGGGHTS-PUBLIC/src/lmp_auto',
                    help='Default LIGGGHTS binary path expression for runner scripts')
    args = ap.parse_args()
    m = generate_bundle(Path(args.out), wall_local_mode=args.wall_local_mode, lmp_bin_expr=args.lmp_bin)
    st = m['init_stats']
    print(f"GENERATED Stage S1-A bundle at {args.out}")
    print(f"  N={st['n_total']} (AM_P={st['n_am']}, SE={st['n_se']}), mass={st['total_mass_g']:.7f} g, "
          f"SE_wt={st['se_wt_pct']:.4f}%, phi_free={st['phi_free_pct']:.4f}%")
    print(f"  y_AM_min={st['min_am_y_m']*1e3:.4f} mm, y_SE_max={st['max_se_y_m']*1e3:.4f} mm, "
          f"AM-SE surf gap={st['min_am_se_surface_gap_m']*1e3:.4f} mm")
    print(f"  arms={list(m['arms'].keys())}  wall_local_mode={args.wall_local_mode}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
