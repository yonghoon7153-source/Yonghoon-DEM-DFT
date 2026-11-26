#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage S0 (cohesionless host-only Mechanofusion) STL, initial state, LIGGGHTS deck, and runner generator.

Implements the author-ratified Stage S0 pre-registration (Rev 4: D1-D7 + R1-R4) in
docs/reviews/coating_dem_s0_prereg_draft_20261126.md using Python 3 stdlib only.

Development data only. Zero remote execution or submission from this script.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
from pathlib import Path
from typing import Dict, List, Tuple

# === Ratified S0 geometry & material constants (SI units: m, s, kg, Pa) ===
D_PARTICLE = 0.0004           # 0.400 mm (r = 0.200 mm)
R_PARTICLE = 0.0002
R_CHAMBER = 0.0125            # D_c = 25.00 mm
R_INNER = 0.0050              # D_in = 10.00 mm
INNER_CENTER = (0.0, -0.0059) # e_in = 5.90 mm -> h_gap = 1.60 mm = 4.00 d
L_Z = 0.0016                  # 4.00 d (D2 ratified)
BOX_XY = 0.0135               # x, y in [-13.5, +13.5] mm
N_POLY = 120                  # 120-gon cylinders

# Scraper (D2 + R4 ratified: embedded 0.1422 mm behind chamber wall, gap=0)
SCRAPER_THETA_DEG = -150.0
SCRAPER_LEN = 0.0020          # 5 d
SCRAPER_THICK = 0.0004        # 1 d
SCRAPER_DIR = (math.cos(math.radians(75.0)), math.sin(math.radians(75.0)))

# Particle count & initial condition (D1 ratified)
N_PARTICLES = 6000
INIT_SEED = 32452843
INIT_VMAX = 0.05              # m/s
WALL_CLEARANCE = 0.5 * D_PARTICLE  # 0.5 d clear gap from surface -> center dist >= r + 0.5 d = d

# Material properties (PRECAL_R1_B2_C/in.mixer host & wall; r=0.200 mm & cohesionless = S0 choice)
RHO_AM = 4850.0               # kg/m^3
E_AM = 1.037e9                # Pa
NU_AM = 0.25
E_WALL = 1.48e9               # Pa
NU_WALL = 0.30

# Time schedule (Codex verified)
DT_LITERAL = '4.684e-07'
DT_VAL = 4.684e-7
TOTAL_STEPS = 4270000         # 2.000068 s
HALF_STEPS = 2135000          # 1.000034 s
AVE_EVERY = 100               # 42,701 rows (step 0..4,270,000)
INIT_SNAP_EVERY = 21350       # 101 frames (0..2,135,000) (R3 ratified)
EVAL_SNAP_EVERY = 10675       # 200 frames in (2,135,000, 4,270,000] (first no) (R3 ratified)
BURST_STARTS = (2348500, 2775500, 3202500, 3629500, 4056500)
BURST_LEN = 12810             # 2,562 intervals, 2,563 samples per window (k=0..2562)
BURST_EVERY = 5               # 2.342 us
RESTART_EVERY = 500000

# Dry gate S0-0 schedule (S0X-01 / R1 ratified)
DRY_TOTAL_STEPS = 1000
DRY_BURST_START = 500
DRY_BURST_LEN = 250           # [500, 750], 51 samples
DRY_NP_LIST = (4, 10, 20)

# Arm definitions (D3 + R1 ratified)
ARMS: Dict[str, dict] = {
    'S0-0': dict(kind='dry', rpm=2000, scraper=True, cor=0.3, mu_pp=0.9, mu_pw=0.9, mu_r=0.075,
                 steps=DRY_TOTAL_STEPS, desc='Dry technical gate (1,000 step, NP 4/10/20)'),
    'S0-1': dict(kind='prod', rpm=2000, scraper=True, cor=0.3, mu_pp=0.9, mu_pw=0.9, mu_r=0.075,
                 steps=TOTAL_STEPS, desc='Primary baseline (2000 rpm, scraper ON, B2 host)'),
    'S0-2': dict(kind='prod', rpm=2000, scraper=False, cor=0.3, mu_pp=0.9, mu_pw=0.9, mu_r=0.075,
                 steps=TOTAL_STEPS, desc='Scraper OFF control (2000 rpm, B2 host)'),
    'S0-3': dict(kind='prod', rpm=1000, scraper=True, cor=0.3, mu_pp=0.9, mu_pw=0.9, mu_r=0.075,
                 steps=TOTAL_STEPS, desc='Low speed arm (1000 rpm, scraper ON, B2 host)'),
    'S0-4': dict(kind='prod', rpm=3000, scraper=True, cor=0.3, mu_pp=0.9, mu_pw=0.9, mu_r=0.075,
                 steps=TOTAL_STEPS, desc='High speed arm (3000 rpm, scraper ON, B2 host)'),
    'S0-5': dict(kind='prod', rpm=2000, scraper=True, cor=0.85, mu_pp=0.4, mu_pw=0.5, mu_r=0.0,
                 steps=TOTAL_STEPS, desc='Composite contact-param control (2000 rpm, scraper ON, Chen-like)'),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def scraper_geometry() -> dict:
    """Return exact scraper centerline endpoints, 4 corners, and verification distances."""
    th = math.radians(SCRAPER_THETA_DEG)
    ox = R_CHAMBER * math.cos(th)
    oy = R_CHAMBER * math.sin(th)
    ux, uy = SCRAPER_DIR
    vx, vy = -uy, ux  # unit perpendicular (CCW 90 deg from u)
    ix = ox + SCRAPER_LEN * ux
    iy = oy + SCRAPER_LEN * uy
    hw = 0.5 * SCRAPER_THICK
    # Ordered CCW around rectangle perimeter in xy plane:
    # c0=(0,-hw), c1=(L,-hw), c2=(L,+hw), c3=(0,+hw)
    corners = [
        (ox - hw * vx, oy - hw * vy),
        (ix - hw * vx, iy - hw * vy),
        (ix + hw * vx, iy + hw * vy),
        (ox + hw * vx, oy + hw * vy),
    ]
    icx, icy = INNER_CENTER
    r_inner_tip = math.hypot(ix, iy)
    penetration = R_CHAMBER - r_inner_tip
    cl_inner_clear = math.hypot(ix - icx, iy - icy) - R_INNER
    corner_inner_clear = min(math.hypot(cx - icx, cy - icy) - R_INNER for cx, cy in corners)
    max_corner_r = max(math.hypot(cx, cy) for cx, cy in corners)
    max_abs_xy = max(max(abs(cx), abs(cy)) for cx, cy in corners)
    return {
        'outer_tip': (ox, oy),
        'inner_tip': (ix, iy),
        'u': (ux, uy),
        'v': (vx, vy),
        'corners_ccw': corners,
        'centerline_penetration_m': penetration,
        'centerline_inner_clearance_m': cl_inner_clear,
        'closest_corner_inner_clearance_m': corner_inner_clear,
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
    """Split quad (p0,p1,p2,p3) into 2 oriented triangles whose normals align with want_normal."""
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
    # For CCW polygon in xy, outward normal of edge (c_i -> c_{i+1}) is (+dy, -dx, 0)
    for i in range(4):
        x0, y0 = corners[i]
        x1, y1 = corners[(i + 1) % 4]
        wn = (y1 - y0, -(x1 - x0), 0.0)
        tris.extend(_make_quad_triangles((x0, y0, z0), (x1, y1, z0), (x1, y1, z1), (x0, y0, z1), wn))
    return _format_stl('Scraper', tris)


def point_to_scraper_dist_xy(x: float, y: float, sg: dict) -> float:
    """Exact 2D Euclidean distance from (x, y) to the closed scraper rectangle (0 if inside)."""
    ox, oy = sg['outer_tip']
    ux, uy = sg['u']
    vx, vy = sg['v']
    dx, dy = x - ox, y - oy
    s = dx * ux + dy * uy
    t = dx * vx + dy * vy
    hw = 0.5 * SCRAPER_THICK
    ds = 0.0 if 0.0 <= s <= SCRAPER_LEN else (0.0 - s if s < 0.0 else s - SCRAPER_LEN)
    dt = 0.0 if -hw <= t <= hw else (-hw - t if t < -hw else t - hw)
    return math.hypot(ds, dt)


def generate_initial_particles(n_particles: int = N_PARTICLES, seed: int = INIT_SEED) -> Tuple[List[Tuple[float, ...]], dict]:
    """Deterministically place n_particles spheres with 0 pp overlap (z-periodic) and >= 0.5 d wall gap."""
    rng = random.Random(seed)
    sg = scraper_geometry()
    icx, icy = INNER_CENTER
    min_wall_center_dist = R_PARTICLE + WALL_CLEARANCE  # 0.400 mm = 1.0 d from wall surface

    # 4 z-layers of 2D triangular lattice (spacing a = 0.415 mm > d = 0.400 mm, dz = 0.400 mm)
    # Small bounded jitter keeps z-periodic pp distance strictly > d and wall clearance >= 0.5 d.
    a = 0.000415
    dy = a * math.sqrt(3.0) / 2.0
    z_layers = [(k + 0.5) * (L_Z / 4.0) for k in range(4)]  # 0.2, 0.6, 1.0, 1.4 mm
    # Margin against jitter: keep center distance >= d + jitter_xy and >= min_wall_center_dist + jitter_xy
    # Use small xy jitter (<= 0.004 mm) and zero z-overlap risk (dz=0.400 mm, z jitter <= 0.003 mm ->
    # min interlayer vertical gap = 0.394 mm; alternating layer xy offset gives interlayer 3D dist >= 0.410 mm > d!)
    jit_xy = 0.000004
    jit_z = 0.000003
    wall_pad = min_wall_center_dist + jit_xy + 1e-6

    candidates: List[Tuple[float, float, float]] = []
    for k, z0 in enumerate(z_layers):
        # ABAB shift across layers guarantees even neighbors across z=0/L_z wrap have large 3D separation!
        shift_x = (a * 0.5) if (k % 2 == 1) else 0.0
        shift_y = (dy / 3.0) if (k % 2 == 1) else 0.0
        ny = int(math.ceil(2.0 * R_CHAMBER / dy)) + 2
        nx = int(math.ceil(2.0 * R_CHAMBER / a)) + 2
        for iy in range(-ny, ny + 1):
            y = iy * dy + shift_y
            if abs(y) > R_CHAMBER - wall_pad:
                continue
            row_x = (a * 0.5) if (iy % 2 != 0) else 0.0
            for ix in range(-nx, nx + 1):
                x = ix * a + row_x + shift_x
                if math.hypot(x, y) > R_CHAMBER - wall_pad:
                    continue
                if math.hypot(x - icx, y - icy) < R_INNER + wall_pad:
                    continue
                if point_to_scraper_dist_xy(x, y, sg) < wall_pad:
                    continue
                jx = rng.uniform(-jit_xy, jit_xy)
                jy = rng.uniform(-jit_xy, jit_xy)
                jz = rng.uniform(-jit_z, jit_z)
                candidates.append((x + jx, y + jy, (z0 + jz) % L_Z))

    if len(candidates) < n_particles:
        raise RuntimeError(f'Not enough valid lattice sites: {len(candidates)} < {n_particles}')

    rng.shuffle(candidates)
    chosen = candidates[:n_particles]

    # Deterministic random velocities |v_i| <= INIT_VMAX with exact zero net linear momentum
    raw_v = []
    for _ in range(n_particles):
        while True:
            vx = rng.uniform(-INIT_VMAX, INIT_VMAX)
            vy = rng.uniform(-INIT_VMAX, INIT_VMAX)
            vz = rng.uniform(-INIT_VMAX, INIT_VMAX)
            if vx * vx + vy * vy + vz * vz <= INIT_VMAX * INIT_VMAX:
                raw_v.append((vx, vy, vz))
                break
    mx = sum(v[0] for v in raw_v) / n_particles
    my = sum(v[1] for v in raw_v) / n_particles
    mz = sum(v[2] for v in raw_v) / n_particles
    vels = [(v[0] - mx, v[1] - my, v[2] - mz) for v in raw_v]
    max_speed = max(math.sqrt(vx * vx + vy * vy + vz * vz) for vx, vy, vz in vels)
    if max_speed > INIT_VMAX:
        scale = (INIT_VMAX * 0.999999) / max_speed
        vels = [(vx * scale, vy * scale, vz * scale) for vx, vy, vz in vels]
        max_speed = max(math.sqrt(vx * vx + vy * vy + vz * vz) for vx, vy, vz in vels)

    # Spatial-grid exact overlap & wall-clearance verification (z-periodic minimum image)
    cell = D_PARTICLE
    grid: Dict[Tuple[int, int, int], List[int]] = {}
    for idx, (x, y, z) in enumerate(chosen):
        key = (int(math.floor(x / cell)), int(math.floor(y / cell)), int(math.floor(z / cell)))
        grid.setdefault(key, []).append(idx)

    nz_cells = int(round(L_Z / cell))
    min_pp = 1e9
    for idx, (x, y, z) in enumerate(chosen):
        gx, gy, gz = int(math.floor(x / cell)), int(math.floor(y / cell)), int(math.floor(z / cell))
        for dx in (-1, 0, 1):
            for dy_c in (-1, 0, 1):
                for dz_c in (-1, 0, 1):
                    nb = grid.get((gx + dx, gy + dy_c, (gz + dz_c) % nz_cells))
                    if not nb:
                        continue
                    for j in nb:
                        if j <= idx:
                            continue
                        xj, yj, zj = chosen[j]
                        ddz = zj - z
                        ddz -= L_Z * round(ddz / L_Z)
                        dist = math.sqrt((xj - x) ** 2 + (yj - y) ** 2 + ddz * ddz)
                        if dist < min_pp:
                            min_pp = dist
                        if dist < D_PARTICLE:
                            raise RuntimeError(f'Initial pp overlap: {idx}-{j} dist={dist:.9e} < {D_PARTICLE}')

    min_chamber_gap = min(R_CHAMBER - math.hypot(x, y) - R_PARTICLE for x, y, _ in chosen)
    min_inner_gap = min(math.hypot(x - icx, y - icy) - R_INNER - R_PARTICLE for x, y, _ in chosen)
    min_scraper_gap = min(point_to_scraper_dist_xy(x, y, sg) - R_PARTICLE for x, y, _ in chosen)
    if min(min_chamber_gap, min_inner_gap, min_scraper_gap) < WALL_CLEARANCE:
        raise RuntimeError(
            f'Initial wall clearance violation: chamber={min_chamber_gap:.6e}, '
            f'inner={min_inner_gap:.6e}, scraper={min_scraper_gap:.6e}'
        )

    particles = [(chosen[i][0], chosen[i][1], chosen[i][2], vels[i][0], vels[i][1], vels[i][2])
                 for i in range(n_particles)]
    stats = {
        'n_particles': n_particles,
        'candidate_pool': len(candidates),
        'seed': seed,
        'min_pp_center_dist_m': min_pp,
        'min_chamber_surface_gap_m': min_chamber_gap,
        'min_inner_surface_gap_m': min_inner_gap,
        'min_scraper_surface_gap_m': min_scraper_gap,
        'max_init_speed_m_s': max_speed,
        'mean_velocity_m_s': [
            sum(p[3] for p in particles) / n_particles,
            sum(p[4] for p in particles) / n_particles,
            sum(p[5] for p in particles) / n_particles,
        ],
    }
    return particles, stats


def format_read_data(particles: List[Tuple[float, ...]]) -> str:
    """Format LIGGGHTS atom_style granular read_data file (id type diameter density x y z)."""
    lines = [
        '# Stage S0 MF host-only DEM common initial state (atom_style granular, units si)',
        '',
        f'{len(particles)} atoms',
        '2 atom types',
        '',
        f'{-BOX_XY:.12g} {BOX_XY:.12g} xlo xhi',
        f'{-BOX_XY:.12g} {BOX_XY:.12g} ylo yhi',
        f'0.0 {L_Z:.12g} zlo zhi',
        '',
        'Atoms',
        '',
    ]
    for i, (x, y, z, _, _, _) in enumerate(particles, 1):
        lines.append(f'{i} 1 {D_PARTICLE:.12g} {RHO_AM:.12g} {x:.15e} {y:.15e} {z:.15e}')
    lines.extend(['', 'Velocities', ''])
    for i, (_, _, _, vx, vy, vz) in enumerate(particles, 1):
        lines.append(f'{i} {vx:.15e} {vy:.15e} {vz:.15e} 0.0 0.0 0.0')
    return '\n'.join(lines) + '\n'


def render_deck(arm_id: str, wall_local_mode: str = 'full') -> str:
    """Render deterministic LIGGGHTS input deck for arm_id (S0-0..S0-5)."""
    cfg = ARMS[arm_id]
    period = 60.0 / cfg['rpm']
    cor = cfg['cor']
    mu_pp = cfg['mu_pp']
    mu_pw = cfg['mu_pw']
    mu_r = cfg['mu_r']
    has_scraper = cfg['scraper']

    if wall_local_mode == 'full':
        wall_compute = 'compute c_pw all wall/gran/local id pos delta force_normal'
        wall_cols = ' '.join(f'c_pw[{i}]' for i in range(1, 14))
    elif wall_local_mode == 'minimal':
        wall_compute = 'compute c_pw all wall/gran/local id force_normal'
        wall_cols = ' '.join(f'c_pw[{i}]' for i in range(1, 7))
    else:
        raise ValueError(f'Unknown wall_local_mode: {wall_local_mode}')

    # compute pair/gran/local pos id force contactArea delta contactPoint -> 6+3+3+1+1+3 = 17 cols
    pp_compute = 'compute c_pp all pair/gran/local pos id force contactArea delta contactPoint'
    pp_cols = ' '.join(f'c_pp[{i}]' for i in range(1, 18))

    scraper_fix_line = (
        'fix Scraper    all mesh/surface/stress file ../common/Scraper.stl    type 2 reference_point 0.0 0.0 0.0\n'
        if has_scraper else '# S0-2: Scraper OFF (scraper mesh and force output omitted)\n'
    )
    if has_scraper:
        wall_fix_line = (
            'fix walls all wall/gran model hertz tangential history rolling_friction cdt '
            'mesh n_meshes 3 meshes Chamber InnerPiece Scraper'
        )
        ave_cols = (
            'f_InnerPiece[1] f_InnerPiece[2] f_InnerPiece[3] '
            'f_Chamber[1] f_Chamber[2] f_Chamber[3] f_Chamber[4] f_Chamber[5] f_Chamber[6] '
            'f_Scraper[1] f_Scraper[2] f_Scraper[3]'
        )
    else:
        wall_fix_line = (
            'fix walls all wall/gran model hertz tangential history rolling_friction cdt '
            'mesh n_meshes 2 meshes Chamber InnerPiece'
        )
        ave_cols = (
            'f_InnerPiece[1] f_InnerPiece[2] f_InnerPiece[3] '
            'f_Chamber[1] f_Chamber[2] f_Chamber[3] f_Chamber[4] f_Chamber[5] f_Chamber[6]'
        )

    header = f"""# Stage S0 MF host-only DEM — {arm_id}: {cfg['desc']}
# Generated by scripts/make_coating_s0_decks.py (Rev 4: D1-D7 + R1-R4 ratified)
# wall_local_mode={wall_local_mode}

atom_style      granular
atom_modify     map array sort 0 0
hard_particles  yes
boundary        f f p
newton          off
communicate     single vel yes
units           si
processors      * * 1

read_data       ../common/init_s0_N{N_PARTICLES}_seed{INIT_SEED}.data

neighbor        2.0e-4 bin
neigh_modify    delay 0 check yes

# Material properties: type 1 = AM_P host, type 2 = rigid wall mesh
fix m1 all property/global youngsModulus peratomtype {E_AM:.4g} {E_WALL:.4g}
fix m2 all property/global poissonsRatio peratomtype {NU_AM:.2f} {NU_WALL:.2f}
fix m3 all property/global coefficientRestitution peratomtypepair 2 &
    {cor:g} {cor:g} &
    {cor:g} {cor:g}
fix m4 all property/global coefficientFriction peratomtypepair 2 &
    {mu_pp:g} {mu_pw:g} &
    {mu_pw:g} {mu_pw:g}
fix m5 all property/global coefficientRollingFriction peratomtypepair 2 &
    {mu_r:g} {mu_r:g} &
    {mu_r:g} {mu_r:g}
fix m9 all property/global characteristicVelocity scalar 2.0

pair_style      gran model hertz tangential history rolling_friction cdt
pair_coeff      * *
timestep        {DT_LITERAL}

# Meshes (z in [0, 1.60 mm], periodic z, no gravity g=0)
fix Chamber    all mesh/surface/stress file ../common/Chamber.stl    type 2 reference_point 0.0 0.0 0.0
fix InnerPiece all mesh/surface/stress file ../common/InnerPiece.stl type 2 reference_point 0.0 -0.0059 0.0
{scraper_fix_line}{wall_fix_line}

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

    snap_fmt = '%d %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g %.17g'
    burst_atom_fmt = '%d %.17g %.17g %.17g %.17g %.17g %.17g'

    if cfg['kind'] == 'dry':
        body = f"""thermo          100

# S0-0 Dry technical gate (D0-T1..D0-T4): 1,000 steps total, test burst [500, 750]
dump dmp_init all custom 500 post/snap_dry.liggghts id x y z vx vy vz omegax omegay omegaz
dump_modify dmp_init format "{snap_fmt}" first yes

run {DRY_BURST_START}

dump dmp_ba all custom {BURST_EVERY} post/burst_dry_atoms.liggghts id x y z vx vy vz
dump_modify dmp_ba format "{burst_atom_fmt}" first yes
dump dmp_pp all local {BURST_EVERY} post/burst_dry_pp.liggghts {pp_cols}
dump_modify dmp_pp first yes
dump dmp_pw all local {BURST_EVERY} post/burst_dry_pw.liggghts {wall_cols}
dump_modify dmp_pw first yes

run {DRY_BURST_LEN}

undump dmp_ba
undump dmp_pp
undump dmp_pw

run {DRY_TOTAL_STEPS - DRY_BURST_START - DRY_BURST_LEN}
undump dmp_init
"""
        return header + body

    # Production arm (S0-1..S0-5): 4,270,000 steps
    lines = [
        'thermo          10000',
        f'restart         {RESTART_EVERY} restart/a.bin restart/b.bin',
        '',
        '# Phase 1 (R3 ratified): Initial snapshots 0..2,135,000 every 21,350 steps (101 frames) for 0.6 s I(t)',
        f'dump dmp_init all custom {INIT_SNAP_EVERY} post/snap_init.liggghts id x y z vx vy vz omegax omegay omegaz',
        f'dump_modify dmp_init format "{snap_fmt}" first yes',
        f'run {HALF_STEPS}',
        'undump dmp_init',
        '',
        '# Phase 2 (R3 ratified): Evaluation snapshots in left-open (2,135,000, 4,270,000] every 10,675 steps (exact 200 frames)',
        f'dump dmp_eval all custom {EVAL_SNAP_EVERY} post/snap_eval.liggghts id x y z vx vy vz omegax omegay omegaz',
        f'dump_modify dmp_eval format "{snap_fmt}" first no',
        '',
        '# Phase 2 synchronized 5 burst windows (R2 ratified): each 12,810 steps, stride 5 (2,563 samples, k=0 seed)',
    ]
    cur = HALF_STEPS
    for wi, s0 in enumerate(BURST_STARTS, 1):
        if s0 > cur:
            lines.append(f'run {s0 - cur}')
            cur = s0
        lines.extend([
            f'dump dmp_ba_{wi} all custom {BURST_EVERY} post/burst_w{wi}_atoms.liggghts id x y z vx vy vz',
            f'dump_modify dmp_ba_{wi} format "{burst_atom_fmt}" first yes',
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
    """Runner script for S0-0 dry gate across NP 4, 10, 20 on local workstation (e.g. hit2)."""
    return f"""#!/usr/bin/env bash
set -u
LMP_BIN="${{LMP_BIN:-}}"
if [ -z "$LMP_BIN" ]; then
  for cand in "{lmp_bin_expr}" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_auto" "$(command -v lmp_mpi 2>/dev/null || true)" "$(command -v lmp_novtk 2>/dev/null || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then LMP_BIN="$cand"; break; fi
  done
fi
if [ -z "$LMP_BIN" ] || [ ! -x "$LMP_BIN" ]; then
  echo "STOP: LIGGGHTS binary not found/executable (set LMP_BIN=/path/to/lmp_novtk or lmp_mpi)"
  exit 1
fi
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "=== STAGE S0-0 DRY TECHNICAL GATE (NP 4, 10, 20) ==="
echo "LMP_BIN=$LMP_BIN"
sha256sum "$LMP_BIN"
for np in 4 10 20; do
  RUN_DIR="$ROOT_DIR/S0-0_np${{np}}"
  mkdir -p "$RUN_DIR"
  cp "$ROOT_DIR/S0-0/in.s0" "$RUN_DIR/in.s0"
  echo "--- START S0-0 np=$np ($(date '+%Y-%m-%d %H:%M:%S %Z')) ---"
  t0=$(date +%s.%N)
  (cd "$RUN_DIR" && mpirun --oversubscribe --bind-to none -np "$np" "$LMP_BIN" -in in.s0 > log.s0 2>&1)
  rc=$?
  t1=$(date +%s.%N)
  el=$(python3 -c "print(f'{{float(\"$t1\")-float(\"$t0\"):.3f}}')")
  echo "$rc" > "$RUN_DIR/exit_rc.txt"
  echo "$el" > "$RUN_DIR/elapsed_s.txt"
  echo "--- END S0-0 np=$np rc=$rc elapsed=${{el}}s ---"
done
echo "S0_0_DRY_ALL_DONE"
"""


def render_local_prod_runner(lmp_bin_expr: str) -> str:
    """Runner script for S0-1..S0-5 production arms (run ONLY after S0-0 passes & NP is chosen)."""
    return f"""#!/usr/bin/env bash
set -u
NP="${{1:-}}"
if [ -z "$NP" ]; then
  echo "Usage: bash run_s0_prod_local.sh <NP_from_S0_0> [arm1 arm2 ...]"
  exit 2
fi
shift || true
ARMS=("$@")
if [ "${{#ARMS[@]}}" -eq 0 ]; then
  ARMS=(S0-1 S0-2 S0-3 S0-4 S0-5)
fi
LMP_BIN="${{LMP_BIN:-}}"
if [ -z "$LMP_BIN" ]; then
  for cand in "{lmp_bin_expr}" "$HOME/lig/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_novtk" "$HOME/LIGGGHTS-PUBLIC/src/lmp_auto" "$(command -v lmp_mpi 2>/dev/null || true)" "$(command -v lmp_novtk 2>/dev/null || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then LMP_BIN="$cand"; break; fi
  done
fi
if [ -z "$LMP_BIN" ] || [ ! -x "$LMP_BIN" ]; then
  echo "STOP: LIGGGHTS binary not found/executable (set LMP_BIN=/path/to/lmp_novtk or lmp_mpi)"
  exit 1
fi
ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
for arm in "${{ARMS[@]}}"; do
  RUN_DIR="$ROOT_DIR/$arm"
  if [ ! -f "$RUN_DIR/in.s0" ]; then
    echo "STOP: missing $RUN_DIR/in.s0"
    exit 1
  fi
  echo "=== START $arm np=$NP ($(date '+%Y-%m-%d %H:%M:%S %Z')) ==="
  t0=$(date +%s.%N)
  (cd "$RUN_DIR" && mpirun --oversubscribe --bind-to none -np "$NP" "$LMP_BIN" -in in.s0 > log.s0 2>&1)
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
echo "S0_PROD_ALL_DONE"
"""


def render_sbatch(arm_id: str, np_val: int, wall_time: str, lmp_bin_expr: str) -> str:
    return f"""#!/usr/bin/env bash
#SBATCH --job-name=s0_{arm_id}_np{np_val}
#SBATCH --output=slurm_%x_%j.out
#SBATCH --qos=cpu-60
#SBATCH --partition=cpu
#SBATCH -n {np_val}
#SBATCH --time={wall_time}

set -u
source ~/.bashrc 2>/dev/null || true
conda activate myenv 2>/dev/null || true
LMP_BIN="${{LMP_BIN:-{lmp_bin_expr}}}"
t0=$(date +%s.%N)
mpirun --oversubscribe --bind-to none -np {np_val} "$LMP_BIN" -in in.s0 > log.s0 2>&1
rc=$?
t1=$(date +%s.%N)
python3 -c "print(f'{{float(\"$t1\")-float(\"$t0\"):.3f}}')" > elapsed_s.txt
echo "$rc" > exit_rc.txt
exit "$rc"
"""


def generate_bundle(out_dir: Path, wall_local_mode: str = 'full',
                    lmp_bin_expr: str = '$HOME/LIGGGHTS-PUBLIC/src/lmp_mpi') -> dict:
    out_dir = Path(out_dir)
    common = out_dir / 'common'
    common.mkdir(parents=True, exist_ok=True)

    # 1. STL meshes
    stl_chamber = build_cylinder_stl('Chamber', R_CHAMBER, (0.0, 0.0), N_POLY, 0.0, L_Z, inward=True)
    stl_inner = build_cylinder_stl('InnerPiece', R_INNER, INNER_CENTER, N_POLY, 0.0, L_Z, inward=False)
    stl_scraper = build_scraper_stl(0.0, L_Z)
    (common / 'Chamber.stl').write_text(stl_chamber, encoding='utf-8', newline='\n')
    (common / 'InnerPiece.stl').write_text(stl_inner, encoding='utf-8', newline='\n')
    (common / 'Scraper.stl').write_text(stl_scraper, encoding='utf-8', newline='\n')

    # 2. Common initial particle file
    particles, init_stats = generate_initial_particles(N_PARTICLES, INIT_SEED)
    init_name = f'init_s0_N{N_PARTICLES}_seed{INIT_SEED}.data'
    init_path = common / init_name
    init_path.write_text(format_read_data(particles), encoding='utf-8', newline='\n')

    # 3. Decks & runner scripts for all 6 arms
    arm_meta = {}
    for arm_id, cfg in ARMS.items():
        adir = out_dir / arm_id
        adir.mkdir(parents=True, exist_ok=True)
        deck_txt = render_deck(arm_id, wall_local_mode=wall_local_mode)
        deck_path = adir / 'in.s0'
        deck_path.write_text(deck_txt, encoding='utf-8', newline='\n')
        if cfg['kind'] == 'dry':
            for np_v in DRY_NP_LIST:
                (adir / f'run_np{np_v}.sbatch').write_text(
                    render_sbatch(arm_id, np_v, '00:30:00', lmp_bin_expr),
                    encoding='utf-8', newline='\n',
                )
        else:
            for np_v in DRY_NP_LIST:
                (adir / f'run_np{np_v}.sbatch').write_text(
                    render_sbatch(arm_id, np_v, '08:00:00', lmp_bin_expr),
                    encoding='utf-8', newline='\n',
                )
        arm_meta[arm_id] = {
            **cfg,
            'deck_rel': f'{arm_id}/in.s0',
            'deck_sha256': sha256_file(deck_path),
        }

    # 4. Local workstation runners (hit2)
    dry_sh = out_dir / 'run_s0_0_dry_local.sh'
    prod_sh = out_dir / 'run_s0_prod_local.sh'
    dry_sh.write_text(render_local_dry_runner(lmp_bin_expr), encoding='utf-8', newline='\n')
    prod_sh.write_text(render_local_prod_runner(lmp_bin_expr), encoding='utf-8', newline='\n')

    # 5. Manifest JSON (for P4 provenance & observer verification)
    manifest = {
        'schema': 'coating-s0-bundle-v1',
        'prereg_ref': 'docs/reviews/coating_dem_s0_prereg_draft_20261126.md (Rev 4: D1-D7 + R1-R4)',
        'wall_local_mode': wall_local_mode,
        'geometry': {
            'd_m': D_PARTICLE, 'r_m': R_PARTICLE,
            'R_chamber_m': R_CHAMBER, 'R_inner_m': R_INNER,
            'inner_center_m': list(INNER_CENTER), 'L_z_m': L_Z,
            'n_poly': N_POLY, 'scraper': scraper_geometry(),
        },
        'schedule': {
            'dt_literal': DT_LITERAL, 'dt_s': DT_VAL,
            'total_steps': TOTAL_STEPS, 'half_steps': HALF_STEPS,
            'ave_every': AVE_EVERY, 'init_snap_every': INIT_SNAP_EVERY,
            'eval_snap_every': EVAL_SNAP_EVERY, 'burst_starts': list(BURST_STARTS),
            'burst_len': BURST_LEN, 'burst_every': BURST_EVERY,
            'dry_total_steps': DRY_TOTAL_STEPS,
            'dry_burst_start': DRY_BURST_START, 'dry_burst_len': DRY_BURST_LEN,
        },
        'common_files': {
            'Chamber.stl': sha256_file(common / 'Chamber.stl'),
            'InnerPiece.stl': sha256_file(common / 'InnerPiece.stl'),
            'Scraper.stl': sha256_file(common / 'Scraper.stl'),
            init_name: sha256_file(init_path),
        },
        'init_stats': init_stats,
        'arms': arm_meta,
    }
    (out_dir / 's0_manifest.json').write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + '\n',
        encoding='utf-8', newline='\n',
    )
    return manifest


def main() -> int:
    ap = argparse.ArgumentParser(description='Generate Stage S0 MF host-only DEM decks, STLs, and runners.')
    ap.add_argument('--out', required=True, help='Output bundle directory')
    ap.add_argument('--wall-local-mode', choices=('full', 'minimal'), default='full',
                    help='wall/gran/local columns: full (id pos delta force_normal) or minimal (id force_normal)')
    ap.add_argument('--lmp-bin', default='$HOME/LIGGGHTS-PUBLIC/src/lmp_mpi',
                    help='Default LIGGGHTS binary path expression for runner scripts')
    args = ap.parse_args()
    m = generate_bundle(Path(args.out), wall_local_mode=args.wall_local_mode, lmp_bin_expr=args.lmp_bin)
    print(f"GENERATED Stage S0 bundle at {args.out}")
    print(f"  init_file={list(m['common_files'].keys())[-1]}  sha256={list(m['common_files'].values())[-1][:16]}")
    print(f"  min_pp={m['init_stats']['min_pp_center_dist_m']*1e3:.4f} mm  "
          f"min_wall_gaps=({m['init_stats']['min_chamber_surface_gap_m']*1e3:.4f}, "
          f"{m['init_stats']['min_inner_surface_gap_m']*1e3:.4f}, "
          f"{m['init_stats']['min_scraper_surface_gap_m']*1e3:.4f}) mm")
    print(f"  arms={list(m['arms'].keys())}  wall_local_mode={args.wall_local_mode}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
