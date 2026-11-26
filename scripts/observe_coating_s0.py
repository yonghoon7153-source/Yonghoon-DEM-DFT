#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage S0 (cohesionless host-only Mechanofusion) observer and verdict evaluator.

Implements all author-ratified Stage S0 Rev 4 rules (D1-D7 + R1-R4 / Codex S0X-01..07)
using Python 3 stdlib only.

Modes:
  --mode dry   : Evaluate S0-0 dry technical gate (D0-T1..D0-T4) across NP 4, 10, 20.
  --mode prod  : Evaluate S0-1..S0-5 full runs (T1-T4, P1-P4, disposition S0_PASS /
                 S0_CONTACT_PARAM_SENSITIVE / S0_HOLD).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

from make_coating_s0_decks import (
    ARMS,
    BURST_EVERY,
    BURST_LEN,
    BURST_STARTS,
    D_PARTICLE,
    DT_VAL,
    DRY_BURST_LEN,
    DRY_BURST_START,
    DRY_NP_LIST,
    DRY_TOTAL_STEPS,
    HALF_STEPS,
    INNER_CENTER,
    L_Z,
    N_PARTICLES,
    R_CHAMBER,
    R_INNER,
    R_PARTICLE,
    RHO_AM,
    SCRAPER_LEN,
    SCRAPER_THICK,
    TOTAL_STEPS,
    point_to_scraper_dist_xy,
    scraper_geometry,
    sha256_file,
)

M_PARTICLE = (4.0 / 3.0) * math.pi * (R_PARTICLE ** 3) * RHO_AM
I_PARTICLE = 0.4 * M_PARTICLE * (R_PARTICLE ** 2)

# Exact 7 equal-area rings (before inner-piece subtraction) and exact free volumes (m^3)
# Verified against Codex independent recalculation (S0X-07): sum = 659.734457 mm^3
RING_RADII = [R_CHAMBER * math.sqrt(k / 7.0) for k in range(8)]
RING_FREE_VOL_M3 = [
    79.1938388774e-9,
    80.6443321975e-9,
    86.0986217120e-9,
    91.9679370006e-9,
    99.1805995830e-9,
    110.4493910939e-9,
    112.1997367231e-9,
]
RING_TOT_VOL_M3 = [(math.pi * (R_CHAMBER ** 2) / 7.0) * L_Z] * 7
V_FREE_M3 = sum(RING_FREE_VOL_M3)


def percentile_sorted(vals: List[float], q: float) -> Optional[float]:
    if not vals:
        return None
    if len(vals) == 1:
        return vals[0]
    pos = (q / 100.0) * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def summary_quantiles(vals: List[float]) -> dict:
    if not vals:
        return {'count': 0, 'mean': None, 'p50': None, 'p90': None, 'p99': None, 'p99_9': None, 'max': None}
    s = sorted(vals)
    return {
        'count': len(s),
        'mean': sum(s) / len(s),
        'p50': percentile_sorted(s, 50.0),
        'p90': percentile_sorted(s, 90.0),
        'p99': percentile_sorted(s, 99.0),
        'p99_9': percentile_sorted(s, 99.9),
        'max': s[-1],
    }


def zone_of_xy(x: float, y: float) -> int:
    """4 functional zones (chen2004 Fig. 14): theta = atan2(y, x) in (-180, +180]."""
    deg = math.degrees(math.atan2(y, x))
    if -120.0 < deg <= -60.0:
        return 1  # inner piece
    if -180.0 < deg <= -120.0 or deg == -180.0:
        return 2  # scraper
    if -60.0 < deg <= 0.0:
        return 3  # input
    return 4      # free dispersion (0, +180]


def ring_of_r(r: float) -> int:
    for k in range(7):
        if r < RING_RADII[k + 1] or k == 6:
            return k
    return 6


def parse_forces_file(path: Path, has_scraper: bool) -> List[dict]:
    rows = []
    with path.open('r', encoding='utf-8') as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith('#'):
                continue
            parts = s.split()
            step = int(parts[0])
            vals = [float(x) for x in parts[1:]]
            # InnerPiece[1..3], Chamber[1..6], optional Scraper[1..3]
            row = {
                'step': step,
                'time_s': step * DT_VAL,
                'inner_f': (vals[0], vals[1], vals[2]),
                'F_n_net': vals[1],     # +Fy_inner
                'F_t_net': -vals[0],    # -Fx_inner
                'chamber_f': (vals[3], vals[4], vals[5]),
                'chamber_m': (vals[6], vals[7], vals[8]),
                'tau_z': vals[8],
                'scraper_f': (vals[9], vals[10], vals[11]) if has_scraper and len(vals) >= 12 else None,
            }
            rows.append(row)
    return rows


def iter_atom_dump(path: Path) -> Iterable[Tuple[int, List[str], Dict[int, Tuple[float, ...]]]]:
    """Stream LIGGGHTS custom atom dump frames: yields (step, cols, {id: tuple(floats)})."""
    with path.open('r', encoding='utf-8') as f:
        while True:
            ln = f.readline()
            if not ln:
                break
            if not ln.startswith('ITEM: TIMESTEP'):
                continue
            step = int(f.readline().strip())
            hdr_n = f.readline()
            if not hdr_n.startswith('ITEM: NUMBER OF ATOMS'):
                raise ValueError(f'Unexpected dump header: {hdr_n!r}')
            n_atoms = int(f.readline().strip())
            f.readline()  # ITEM: BOX BOUNDS ...
            f.readline(); f.readline(); f.readline()
            col_hdr = f.readline().strip()
            cols = col_hdr.split()[2:]
            atoms: Dict[int, Tuple[float, ...]] = {}
            for _ in range(n_atoms):
                p = f.readline().split()
                aid = int(p[0])
                atoms[aid] = tuple(float(x) for x in p[1:])
            yield step, cols, atoms


def iter_local_dump(path: Path) -> Iterable[Tuple[int, List[str], List[Tuple[float, ...]]]]:
    """Stream LIGGGHTS local dump frames: yields (step, cols, [row floats])."""
    with path.open('r', encoding='utf-8') as f:
        while True:
            ln = f.readline()
            if not ln:
                break
            if not ln.startswith('ITEM: TIMESTEP'):
                continue
            step = int(f.readline().strip())
            hdr_n = f.readline()
            if not hdr_n.startswith('ITEM: NUMBER OF ENTRIES'):
                raise ValueError(f'Unexpected local header: {hdr_n!r}')
            n_ent = int(f.readline().strip())
            f.readline()  # ITEM: BOX BOUNDS ...
            f.readline(); f.readline(); f.readline()
            col_hdr = f.readline().strip()
            cols = col_hdr.split()[2:]
            entries = []
            for _ in range(n_ent):
                entries.append(tuple(float(x) for x in f.readline().split()))
            yield step, cols, entries


def check_log_health(log_path: Path, expected_steps: int, expected_atoms: int = N_PARTICLES) -> dict:
    txt = log_path.read_text(encoding='utf-8', errors='replace')
    has_error = ('ERROR:' in txt) or ('ERROR on proc' in txt)
    lost_atoms = None
    last_step = None
    last_atoms = None
    loop_time = None
    for ln in txt.splitlines():
        s = ln.strip()
        if s.startswith('Loop time of'):
            parts = s.split()
            try:
                loop_time = float(parts[3])
            except (IndexError, ValueError):
                pass
        if 'Lost atoms' in s or 'lost atoms' in s:
            lost_atoms = s
        toks = s.split()
        if len(toks) >= 2 and toks[0].isdigit() and toks[1].isdigit():
            st_v, at_v = int(toks[0]), int(toks[1])
            if st_v <= expected_steps and at_v <= expected_atoms * 2:
                last_step, last_atoms = st_v, at_v
    return {
        'has_error': has_error,
        'lost_atoms_msg': lost_atoms,
        'last_step': last_step,
        'last_atoms': last_atoms,
        'atoms_preserved': (last_atoms == expected_atoms) and (lost_atoms is None),
        'reached_final_step': (last_step == expected_steps),
        'loop_time_s': loop_time,
    }


def compute_snapshot_metrics(atoms: Dict[int, Tuple[float, ...]], rpm: float) -> dict:
    """Compute 7-ring Er^(k), I^(k) (free & total vol), and 4-zone particle counts from snapshot."""
    omega = 2.0 * math.pi * rpm / 60.0
    # cols after id: x, y, z, vx, vy, vz, omegax, omegay, omegaz
    ring_vels: List[List[Tuple[float, float, float]]] = [[] for _ in range(7)]
    ring_er_sum = [0.0] * 7
    zone_counts = {1: 0, 2: 0, 3: 0, 4: 0}

    for _, vals in atoms.items():
        x, y, _, vx, vy, vz, wx, wy, wz = vals[:9]
        r = math.hypot(x, y)
        k = ring_of_r(r)
        zone_counts[zone_of_xy(x, y)] += 1
        if r > 1e-15:
            erx, ery = x / r, y / r
            etx, ety = -ery, erx
            vr = vx * erx + vy * ery
            vt = vx * etx + vy * ety
        else:
            vr, vt = vx, vy
        ring_vels[k].append((vr, vt, vz))
        # Clockwise chamber omega_vec = (0, 0, -omega) -> relative wz = wz - (-omega) = wz + omega
        ring_er_sum[k] += 0.5 * I_PARTICLE * (wx * wx + wy * wy + (wz + omega) ** 2)

    I_free = []
    I_tot = []
    Er_free = []
    Er_tot = []
    I_num_total = 0.0
    for k in range(7):
        vs = ring_vels[k]
        nk = len(vs)
        if nk > 0:
            mvr = sum(v[0] for v in vs) / nk
            mvt = sum(v[1] for v in vs) / nk
            mvz = sum(v[2] for v in vs) / nk
            dev_ke = 0.5 * M_PARTICLE * sum(
                (v[0] - mvr) ** 2 + (v[1] - mvt) ** 2 + (v[2] - mvz) ** 2 for v in vs
            )
        else:
            dev_ke = 0.0
        I_num_total += dev_ke
        I_free.append(dev_ke / RING_FREE_VOL_M3[k])
        I_tot.append(dev_ke / RING_TOT_VOL_M3[k])
        Er_free.append(ring_er_sum[k] / RING_FREE_VOL_M3[k])
        Er_tot.append(ring_er_sum[k] / RING_TOT_VOL_M3[k])

    return {
        'I_free_avg': I_num_total / V_FREE_M3,
        'I_ring_free': I_free,
        'I_ring_tot': I_tot,
        'Er_ring_free': Er_free,
        'Er_ring_tot': Er_tot,
        'zone_counts': zone_counts,
    }


def _analytic_wall_contact(x: float, y: float, z: float, wall_name: str, sg: dict) -> Tuple[Tuple[float, float, float], Tuple[float, float, float], float]:
    """Analytic nearest wall point x_c, outward-from-particle unit normal n_iw, and geometric overlap delta."""
    if wall_name == 'Chamber':
        r = math.hypot(x, y)
        if r <= 1e-15:
            return (R_CHAMBER, 0.0, z), (1.0, 0.0, 0.0), 0.0
        nx, ny = x / r, y / r
        xc = (R_CHAMBER * nx, R_CHAMBER * ny, z)
        delta = max(0.0, R_PARTICLE - (R_CHAMBER - r))
        return xc, (nx, ny, 0.0), delta
    if wall_name == 'InnerPiece':
        icx, icy = INNER_CENTER
        dx, dy = x - icx, y - icy
        d = math.hypot(dx, dy)
        if d <= 1e-15:
            return (icx, icy + R_INNER, z), (0.0, -1.0, 0.0), 0.0
        # particle -> wall points toward inner piece center
        nx, ny = -dx / d, -dy / d
        xc = (icx + R_INNER * (dx / d), icy + R_INNER * (dy / d), z)
        delta = max(0.0, R_PARTICLE - (d - R_INNER))
        return xc, (nx, ny, 0.0), delta
    # Scraper rectangle in xy
    ox, oy = sg['outer_tip']
    ux, uy = sg['u']
    vx, vy = sg['v']
    hw = 0.5 * SCRAPER_THICK
    dx, dy = x - ox, y - oy
    s = dx * ux + dy * uy
    t = dx * vx + dy * vy
    sc = min(max(s, 0.0), SCRAPER_LEN)
    tc = min(max(t, -hw), hw)
    cx = ox + sc * ux + tc * vx
    cy = oy + sc * uy + tc * vy
    rx, ry = cx - x, cy - y
    dist = math.hypot(rx, ry)
    if dist <= 1e-15:
        nx, ny = -vx, -vy
    else:
        nx, ny = rx / dist, ry / dist
    delta = max(0.0, R_PARTICLE - dist)
    return (cx, cy, z), (nx, ny, 0.0), delta


def _infer_wall_name_by_geometry(x: float, y: float, has_scraper: bool, sg: dict) -> str:
    icx, icy = INNER_CENTER
    d_ch = abs(R_CHAMBER - math.hypot(x, y))
    d_in = abs(math.hypot(x - icx, y - icy) - R_INNER)
    best = ('Chamber', d_ch)
    if d_in < best[1]:
        best = ('InnerPiece', d_in)
    if has_scraper:
        d_sc = point_to_scraper_dist_xy(x, y, sg)
        if d_sc < best[1]:
            best = ('Scraper', d_sc)
    return best[0]


def analyze_burst_window(atom_path: Path, pp_path: Path, pw_path: Path,
                         rpm: float, has_scraper: bool,
                         expected_samples: int,
                         mesh_id_map: Optional[Dict[int, str]] = None) -> dict:
    """Analyze one synchronized burst window (k=0 seed frame excluded per S0X-03/R2)."""
    omega = 2.0 * math.pi * rpm / 60.0
    sg = scraper_geometry()
    atom_it = iter_atom_dump(atom_path)
    pp_it = iter_local_dump(pp_path)
    pw_it = iter_local_dump(pw_path)

    prev_pp: set = set()
    prev_pw: set = set()
    active_dur_pp: Dict[Tuple[int, int], int] = {}
    active_dur_pw: Dict[Tuple[int, str], int] = {}
    completed_durations: List[int] = []

    birth_vn_all: List[float] = []
    birth_vn_pp: List[float] = []
    birth_vn_pw: List[float] = []
    birth_vt_all: List[float] = []
    birth_delta_d_all: List[float] = []
    active_delta_d_all: List[float] = []
    active_delta_d_pp: List[float] = []
    active_delta_d_pw: List[float] = []
    birth_pp_zone = {1: 0, 2: 0, 3: 0, 4: 0}
    birth_pw_zone = {1: 0, 2: 0, 3: 0, 4: 0}
    zone_pop_sum = {1: 0, 2: 0, 3: 0, 4: 0}
    pp_delta_max_diff = 0.0
    pw_delta_max_diff = 0.0
    observed_mesh_ids: set = set()
    mesh_id_wall_counts: Dict[int, Dict[str, int]] = {}
    pw_col_count = None
    frame_idx = 0
    steps_seen: List[int] = []

    for (st_a, _, atoms), (st_p, _, pp_rows), (st_w, w_cols, pw_rows) in zip(atom_it, pp_it, pw_it):
        if not (st_a == st_p == st_w):
            raise ValueError(f'Burst step desync: atoms={st_a}, pp={st_p}, pw={st_w}')
        steps_seen.append(st_a)
        if pw_col_count is None:
            pw_col_count = len(w_cols)

        cur_pp: Dict[Tuple[int, int], Tuple[float, float, float, int]] = {}
        for row in pp_rows:
            # pos(6: 0..5), id(3: 6,7,8 -> id1,id2,periodic), force(3: 9..11), contactArea(12), delta(13), contactPoint(14..16)
            id1, id2 = int(round(row[6])), int(round(row[7]))
            pair = (id1, id2) if id1 < id2 else (id2, id1)
            if pair[0] not in atoms or pair[1] not in atoms:
                continue
            x1, y1, z1, vx1, vy1, vz1 = atoms[pair[0]][:6]
            x2, y2, z2, vx2, vy2, vz2 = atoms[pair[1]][:6]
            dx = x2 - x1
            dy = y2 - y1
            dz = z2 - z1
            dz -= L_Z * round(dz / L_Z)
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist <= 1e-15:
                continue
            nx, ny, nz = dx / dist, dy / dist, dz / dist
            dvx, dvy, dvz = vx2 - vx1, vy2 - vy1, vz2 - vz1
            vn_signed = dvx * nx + dvy * ny + dvz * nz
            vn = max(0.0, -vn_signed)
            vtx = dvx - vn_signed * nx
            vty = dvy - vn_signed * ny
            vtz = dvz - vn_signed * nz
            vt = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            delta_geom = max(0.0, D_PARTICLE - dist)
            if len(row) >= 14:
                pp_delta_max_diff = max(pp_delta_max_diff, abs(delta_geom - row[13]))
            xm = x1 + 0.5 * dx
            ym = y1 + 0.5 * dy
            cur_pp[pair] = (vn, vt, delta_geom, zone_of_xy(xm, ym))

        cur_pw: Dict[Tuple[int, str], Tuple[float, float, float, int]] = {}
        for row in pw_rows:
            # Verified on LIGGGHTS-PUBLIC 3d5c00f (workstation wallprobe, 2026-11-26):
            # full (13): pos(0..2: xc,yc,zc; 3..5: xp,yp,zp), id(6:mesh_id, 7:tri_id, 8:atom_id),
            #            force_normal(9..11: fnx,fny,fnz), delta(12)
            # minimal (6): id(0:mesh_id, 1:tri_id, 2:atom_id), force_normal(3..5: fnx,fny,fnz)
            if len(row) >= 13:
                xc, yc, zc = row[0], row[1], row[2]
                mid = int(round(row[6]))
                aid = int(round(row[8]))
                delta_w = max(0.0, row[12])
                has_full_pw = True
            else:
                mid = int(round(row[0]))
                aid = int(round(row[2]))
                has_full_pw = False
            observed_mesh_ids.add(mid)
            if aid not in atoms:
                continue
            xi, yi, zi, vxi, vyi, vzi = atoms[aid][:6]
            if mesh_id_map and mid in mesh_id_map:
                wname = mesh_id_map[mid]
            else:
                # In full mode use exact wall contact point (xc, yc) for zero corner ambiguity
                wname = _infer_wall_name_by_geometry(xc if has_full_pw else xi, yc if has_full_pw else yi, has_scraper, sg)
            mc = mesh_id_wall_counts.setdefault(mid, {})
            mc[wname] = mc.get(wname, 0) + 1
            if has_full_pw:
                rx, ry, rz = xc - xi, yc - yi, zc - zi
                rz -= L_Z * round(rz / L_Z)
                dist = math.sqrt(rx * rx + ry * ry + rz * rz)
                if dist > 1e-15:
                    nx, ny, nz = rx / dist, ry / dist, rz / dist
                    pw_delta_max_diff = max(pw_delta_max_diff, abs(max(0.0, R_PARTICLE - dist) - delta_w))
                else:
                    _, (nx, ny, nz), _ = _analytic_wall_contact(xi, yi, zi, wname, sg)
            else:
                (xc, yc, zc), (nx, ny, nz), delta_w = _analytic_wall_contact(xi, yi, zi, wname, sg)
            # Wall velocity: Chamber rotates clockwise omega=(0,0,-omega) -> omega x xc = (+omega*yc, -omega*xc, 0)
            if wname == 'Chamber':
                vwx, vwy, vwz = omega * yc, -omega * xc, 0.0
            else:
                vwx, vwy, vwz = 0.0, 0.0, 0.0
            rvx, rvy, rvz = vxi - vwx, vyi - vwy, vzi - vwz
            vn_signed = rvx * nx + rvy * ny + rvz * nz
            vn = max(0.0, vn_signed)
            vtx = rvx - vn_signed * nx
            vty = rvy - vn_signed * ny
            vtz = rvz - vn_signed * nz
            vt = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            key = (aid, wname)
            # If multiple triangles of same mesh touch same atom, keep max overlap
            if key not in cur_pw or delta_w > cur_pw[key][2]:
                cur_pw[key] = (vn, vt, delta_w, zone_of_xy(xc, yc))

        if frame_idx == 0:
            # Left-censoring seed frame (k=0): record pre-existing contacts, exclude from births/metrics
            prev_pp = set(cur_pp.keys())
            prev_pw = set(cur_pw.keys())
        else:
            for _, vals in atoms.items():
                zone_pop_sum[zone_of_xy(vals[0], vals[1])] += 1

            cur_pp_keys = set(cur_pp.keys())
            cur_pw_keys = set(cur_pw.keys())

            # Close ended birth contacts
            for p in list(active_dur_pp):
                if p not in cur_pp_keys:
                    completed_durations.append(active_dur_pp.pop(p))
                else:
                    active_dur_pp[p] += 1
            for w in list(active_dur_pw):
                if w not in cur_pw_keys:
                    completed_durations.append(active_dur_pw.pop(w))
                else:
                    active_dur_pw[w] += 1

            for p, (vn, vt, d_m, z) in cur_pp.items():
                dd_pct = 100.0 * d_m / D_PARTICLE
                active_delta_d_all.append(dd_pct)
                active_delta_d_pp.append(dd_pct)
                if p not in prev_pp:
                    birth_vn_all.append(vn)
                    birth_vn_pp.append(vn)
                    birth_vt_all.append(vt)
                    birth_delta_d_all.append(dd_pct)
                    birth_pp_zone[z] += 1
                    active_dur_pp[p] = 1

            for w, (vn, vt, d_m, z) in cur_pw.items():
                dd_pct = 100.0 * d_m / D_PARTICLE
                active_delta_d_all.append(dd_pct)
                active_delta_d_pw.append(dd_pct)
                if w not in prev_pw:
                    birth_vn_all.append(vn)
                    birth_vn_pw.append(vn)
                    birth_vt_all.append(vt)
                    birth_delta_d_all.append(dd_pct)
                    birth_pw_zone[z] += 1
                    active_dur_pw[w] = 1

            prev_pp = cur_pp_keys
            prev_pw = cur_pw_keys

        frame_idx += 1

    # Include still-active births at end of window as censored durations
    completed_durations.extend(active_dur_pp.values())
    completed_durations.extend(active_dur_pw.values())

    n_eval = max(0, frame_idx - 1)
    t_win = n_eval * BURST_EVERY * DT_VAL
    n_p_zone = {z: (zone_pop_sum[z] / n_eval if n_eval > 0 else 0.0) for z in (1, 2, 3, 4)}
    nu_pp_zone = {}
    nu_pw_zone = {}
    empty_bins = []
    for z in (1, 2, 3, 4):
        if n_p_zone[z] <= 0.0 or t_win <= 0.0:
            nu_pp_zone[z] = None
            nu_pw_zone[z] = None
            empty_bins.append(z)
        else:
            # Chen 2004 eq 12: each pp collision involves 2 particles -> numerator * 2
            nu_pp_zone[z] = (2.0 * birth_pp_zone[z]) / (n_p_zone[z] * t_win)
            nu_pw_zone[z] = birth_pw_zone[z] / (n_p_zone[z] * t_win)

    tot_pp_births = sum(birth_pp_zone.values())
    tot_pw_births = sum(birth_pw_zone.values())
    tot_pop = sum(n_p_zone.values())
    nu_pp_sys = (2.0 * tot_pp_births) / (tot_pop * t_win) if (tot_pop > 0 and t_win > 0) else None
    nu_pw_sys = tot_pw_births / (tot_pop * t_win) if (tot_pop > 0 and t_win > 0) else None

    return {
        'samples_seen': frame_idx,
        'samples_expected': expected_samples,
        'eval_intervals': n_eval,
        't_win_s': t_win,
        'pw_col_count': pw_col_count,
        'observed_mesh_ids': sorted(observed_mesh_ids),
        'mesh_id_wall_counts': {str(k): v for k, v in sorted(mesh_id_wall_counts.items())},
        'pp_delta_max_diff_m': pp_delta_max_diff,
        'pw_delta_max_diff_m': pw_delta_max_diff,
        'births_pp_total': tot_pp_births,
        'births_pw_total': tot_pw_births,
        'births_pp_zone': birth_pp_zone,
        'births_pw_zone': birth_pw_zone,
        'mean_n_zone': n_p_zone,
        'empty_bins': empty_bins,
        'nu_pp_zone': nu_pp_zone,
        'nu_pw_zone': nu_pw_zone,
        'nu_pp_sys': nu_pp_sys,
        'nu_pw_sys': nu_pw_sys,
        'vn_birth_all': summary_quantiles(birth_vn_all),
        'vn_birth_pp': summary_quantiles(birth_vn_pp),
        'vn_birth_pw': summary_quantiles(birth_vn_pw),
        'vt_birth_all': summary_quantiles(birth_vt_all),
        'delta_d_active_all_pct': summary_quantiles(active_delta_d_all),
        'delta_d_active_pp_pct': summary_quantiles(active_delta_d_pp),
        'delta_d_active_pw_pct': summary_quantiles(active_delta_d_pw),
        'delta_d_birth_all_pct': summary_quantiles(birth_delta_d_all),
        'delta_r_active_all_pct': summary_quantiles([2.0 * x for x in active_delta_d_all]),
        'duration_frames_median': percentile_sorted(sorted(float(x) for x in completed_durations), 50.0),
        'raw_active_delta_d_all': active_delta_d_all,
        'raw_active_delta_d_pp': active_delta_d_pp,
        'raw_active_delta_d_pw': active_delta_d_pw,
        'raw_birth_delta_d_all': birth_delta_d_all,
        'raw_birth_vn_all': birth_vn_all,
        'raw_birth_vn_pp': birth_vn_pp,
        'raw_birth_vn_pw': birth_vn_pw,
        'raw_durations': completed_durations,
    }


def symmetric_rel_diff(a: float, b: float) -> Tuple[Optional[float], Optional[float]]:
    """Return (symmetric_rel_diff, conservative_rel_diff); None if denominator == 0 or non-positive."""
    denom_sym = 0.5 * (abs(a) + abs(b))
    sym = None if denom_sym <= 0.0 else abs(b - a) / denom_sym
    cons = None if abs(a) <= 0.0 else abs(b - a) / abs(a)
    return sym, cons


def arrival_time_0p6(series: List[Tuple[float, float]], target_ref: float, tol: float = 0.05) -> Optional[float]:
    """First time t when trailing 5-point moving average stays within tol of target_ref."""
    if not series or abs(target_ref) <= 0.0:
        return None
    w = 5
    ma = []
    for i in range(len(series)):
        lo = max(0, i - w + 1)
        avg = sum(series[j][1] for j in range(lo, i + 1)) / (i - lo + 1)
        ma.append((series[i][0], avg))
    for i in range(len(ma)):
        if all(abs(v - target_ref) / abs(target_ref) <= tol for _, v in ma[i:]):
            return ma[i][0]
    return None


def evaluate_dry(bundle_dir: Path, np_list: Tuple[int, ...] = DRY_NP_LIST) -> dict:
    """Evaluate S0-0 dry technical gate (D0-T1..D0-T4) across NP 4, 10, 20."""
    results = {}
    all_pass = True
    best_np = None
    best_sps = -1.0

    for np_v in np_list:
        rdir = bundle_dir / f'S0-0_np{np_v}'
        rc_p = rdir / 'exit_rc.txt'
        el_p = rdir / 'elapsed_s.txt'
        log_p = rdir / 'log.s0'
        frc_p = rdir / 'post' / 'forces.txt'
        ba_p = rdir / 'post' / 'burst_dry_atoms.liggghts'
        pp_p = rdir / 'post' / 'burst_dry_pp.liggghts'
        pw_p = rdir / 'post' / 'burst_dry_pw.liggghts'

        if not rdir.is_dir():
            results[f'np{np_v}'] = {'status': 'MISSING_DIR'}
            all_pass = False
            continue

        rc = int(rc_p.read_text().strip()) if rc_p.exists() else None
        elapsed = float(el_p.read_text().strip()) if el_p.exists() else None
        lh = check_log_health(log_p, DRY_TOTAL_STEPS) if log_p.exists() else {'has_error': True}
        d0_t1 = (rc == 0) and (not lh.get('has_error')) and bool(lh.get('atoms_preserved')) and bool(lh.get('reached_final_step'))

        forces = parse_forces_file(frc_p, has_scraper=True) if frc_p.exists() else []
        # fix ave/time 1 100 100 writes at steps 100, 200, ..., 1000 (10 rows; step 0 not emitted)
        d0_t2 = len(forces) == (DRY_TOTAL_STEPS // 100)
        mean_fn = sum(r['F_n_net'] for r in forces) / len(forces) if forces else None
        mean_ft = sum(r['F_t_net'] for r in forces) / len(forces) if forces else None

        burst = None
        d0_t3 = False
        if ba_p.exists() and pp_p.exists() and pw_p.exists():
            try:
                burst = analyze_burst_window(
                    ba_p, pp_p, pw_p, rpm=2000, has_scraper=True,
                    expected_samples=DRY_BURST_LEN // BURST_EVERY + 1,
                )
                d0_t3 = (
                    burst['samples_seen'] == burst['samples_expected']
                    and burst['pp_delta_max_diff_m'] <= 1e-7
                )
            except Exception as exc:  # noqa: BLE001
                burst = {'error': str(exc)}

        sps = (DRY_TOTAL_STEPS / elapsed) if (elapsed and elapsed > 0) else None
        if d0_t1 and d0_t2 and d0_t3 and sps is not None and sps > best_sps:
            best_sps = sps
            best_np = np_v
        if not (d0_t1 and d0_t2 and d0_t3):
            all_pass = False

        results[f'np{np_v}'] = {
            'rc': rc,
            'elapsed_s': elapsed,
            'steps_per_s_1000step_ref': sps,
            'log_health': lh,
            'forces_rows': len(forces),
            'mean_F_n_net': mean_fn,
            'mean_F_t_net': mean_ft,
            'burst_summary': None if burst is None else {
                k: v for k, v in burst.items() if not k.startswith('raw_')
            },
            'gates': {'D0-T1': d0_t1, 'D0-T2': d0_t2, 'D0-T3': d0_t3},
        }

    return {
        'mode': 'dry',
        'disposition': 'S0_0_DRY_PASS' if all_pass else 'S0_HOLD',
        'recommended_np_D7': best_np,
        'note': '1,000-step dry step/s is a short-run reference only and does not guarantee 2.0 s steady+burst cost.',
        'runs': results,
    }


def evaluate_prod_arm(arm_id: str, arm_dir: Path, manifest: dict) -> dict:
    cfg = ARMS[arm_id]
    has_scraper = cfg['scraper']
    rpm = cfg['rpm']

    rc_p = arm_dir / 'exit_rc.txt'
    rc = int(rc_p.read_text().strip()) if rc_p.exists() else None
    lh = check_log_health(arm_dir / 'log.s0', TOTAL_STEPS) if (arm_dir / 'log.s0').exists() else {'has_error': True}
    t1 = (rc == 0) and (not lh.get('has_error')) and bool(lh.get('atoms_preserved')) and bool(lh.get('reached_final_step'))

    # 1. Forces & T2(F_n_net)
    forces = parse_forces_file(arm_dir / 'post' / 'forces.txt', has_scraper=has_scraper)
    f_half1 = [r['F_n_net'] for r in forces if HALF_STEPS < r['step'] <= HALF_STEPS + (TOTAL_STEPS - HALF_STEPS) // 2]
    f_half2 = [r['F_n_net'] for r in forces if HALF_STEPS + (TOTAL_STEPS - HALF_STEPS) // 2 < r['step'] <= TOTAL_STEPS]
    fn_a = sum(f_half1) / len(f_half1) if f_half1 else 0.0
    fn_b = sum(f_half2) / len(f_half2) if f_half2 else 0.0
    fn_eval = [r['F_n_net'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    ft_eval = [r['F_t_net'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    tau_eval = [r['tau_z'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    fn_mean = sum(fn_eval) / len(fn_eval) if fn_eval else 0.0
    ft_mean = sum(ft_eval) / len(ft_eval) if ft_eval else 0.0
    omega = 2.0 * math.pi * rpm / 60.0
    pm_mean = abs((sum(tau_eval) / len(tau_eval)) * omega) / (N_PARTICLES * M_PARTICLE) if tau_eval else 0.0
    fn_sym, fn_cons = symmetric_rel_diff(fn_a, fn_b)
    fn_arr_t = arrival_time_0p6([(r['time_s'], r['F_n_net']) for r in forces], fn_mean)

    # 2. Snapshots: eval (exact 200 left-open frames = 100 + 100) + initial (101 frames for 0.6 s)
    eval_I_h1, eval_I_h2 = [], []
    er7_all = []
    eval_steps = []
    mid_step = HALF_STEPS + (TOTAL_STEPS - HALF_STEPS) // 2  # 3,202,500
    for st, _, atoms in iter_atom_dump(arm_dir / 'post' / 'snap_eval.liggghts'):
        if st <= HALF_STEPS or st > TOTAL_STEPS:
            continue
        eval_steps.append(st)
        m = compute_snapshot_metrics(atoms, rpm)
        er7_all.append(m['Er_ring_free'][6])
        if st <= mid_step:
            eval_I_h1.append(m['I_free_avg'])
        else:
            eval_I_h2.append(m['I_free_avg'])

    I_a = sum(eval_I_h1) / len(eval_I_h1) if eval_I_h1 else 0.0
    I_b = sum(eval_I_h2) / len(eval_I_h2) if eval_I_h2 else 0.0
    I_mean = (sum(eval_I_h1) + sum(eval_I_h2)) / (len(eval_I_h1) + len(eval_I_h2)) if (eval_I_h1 or eval_I_h2) else 0.0
    er7_mean = sum(er7_all) / len(er7_all) if er7_all else 0.0
    I_sym, I_cons = symmetric_rel_diff(I_a, I_b)

    init_snap_p = arm_dir / 'post' / 'snap_init.liggghts'
    I_arr_t = None
    if init_snap_p.exists():
        init_series = []
        for st, _, atoms in iter_atom_dump(init_snap_p):
            m = compute_snapshot_metrics(atoms, rpm)
            init_series.append((st * DT_VAL, m['I_free_avg']))
        I_arr_t = arrival_time_0p6(init_series, I_mean)

    t2_valid = (
        len(eval_I_h1) == 100 and len(eval_I_h2) == 100
        and I_a > 0.0 and I_b > 0.0 and fn_a > 0.0 and fn_b > 0.0
        and I_sym is not None and fn_sym is not None
    )
    t2 = bool(t2_valid and I_sym <= 0.05 and fn_sym <= 0.05)

    # 3. 5 Burst windows (S0X-03 / R2)
    win_res = []
    all_active_dd = []
    all_active_dd_pp = []
    all_active_dd_pw = []
    all_birth_dd = []
    all_birth_vn = []
    all_birth_vn_pp = []
    all_birth_vn_pw = []
    all_durs = []
    for wi in range(1, 6):
        w = analyze_burst_window(
            arm_dir / 'post' / f'burst_w{wi}_atoms.liggghts',
            arm_dir / 'post' / f'burst_w{wi}_pp.liggghts',
            arm_dir / 'post' / f'burst_w{wi}_pw.liggghts',
            rpm=rpm, has_scraper=has_scraper,
            expected_samples=BURST_LEN // BURST_EVERY + 1,
        )
        all_active_dd.extend(w['raw_active_delta_d_all'])
        all_active_dd_pp.extend(w['raw_active_delta_d_pp'])
        all_active_dd_pw.extend(w['raw_active_delta_d_pw'])
        all_birth_dd.extend(w['raw_birth_delta_d_all'])
        all_birth_vn.extend(w['raw_birth_vn_all'])
        all_birth_vn_pp.extend(w['raw_birth_vn_pp'])
        all_birth_vn_pw.extend(w['raw_birth_vn_pw'])
        all_durs.extend(w['raw_durations'])
        win_res.append({k: v for k, v in w.items() if not k.startswith('raw_')})

    overlap_all = summary_quantiles(all_active_dd)
    vn_all = summary_quantiles(all_birth_vn)
    dur_med = percentile_sorted(sorted(float(x) for x in all_durs), 50.0)

    t3 = (overlap_all['p99'] is not None) and (overlap_all['p99'] <= 1.0)
    t4 = (dur_med is not None) and (dur_med >= 2.0)

    # Aggregate 4-zone frequencies across 5 windows
    empty_any = any(bool(w['empty_bins']) for w in win_res)
    nu_pp_zone = {}
    for z in (1, 2, 3, 4):
        vals = [w['nu_pp_zone'][z] for w in win_res if w['nu_pp_zone'][z] is not None]
        nu_pp_zone[z] = (sum(vals) / len(vals)) if len(vals) == 5 else None
    nu_pp_sys_vals = [w['nu_pp_sys'] for w in win_res if w['nu_pp_sys'] is not None]
    nu_pw_sys_vals = [w['nu_pw_sys'] for w in win_res if w['nu_pw_sys'] is not None]
    nu_pp_sys = sum(nu_pp_sys_vals) / len(nu_pp_sys_vals) if len(nu_pp_sys_vals) == 5 else None
    nu_pw_sys = sum(nu_pw_sys_vals) / len(nu_pw_sys_vals) if len(nu_pw_sys_vals) == 5 else None

    win_vn_means = [w['vn_birth_all']['mean'] for w in win_res if w['vn_birth_all']['mean'] is not None]
    vn_window_sd = statistics.stdev(win_vn_means) if len(win_vn_means) >= 2 else None

    # P4 deck hash check against manifest
    deck_sha = sha256_file(arm_dir / 'in.s0')
    deck_ok = deck_sha == manifest['arms'][arm_id]['deck_sha256']

    return {
        'arm_id': arm_id,
        'gates': {'T1': t1, 'T2': t2, 'T3': t3, 'T4': t4, 'deck_sha_match': deck_ok},
        'log_health': lh,
        'macro': {
            'F_n_net_mean': fn_mean, 'F_t_net_mean': ft_mean,
            'F_n_over_F_t': (fn_mean / ft_mean) if ft_mean > 0.0 else None,
            'P_m_W_per_kg': pm_mean,
            'F_n_half1': fn_a, 'F_n_half2': fn_b,
            'F_n_rel_sym': fn_sym, 'F_n_rel_cons': fn_cons,
            'F_n_arrival_0p6_s': fn_arr_t,
        },
        'snapshots': {
            'eval_frames_h1': len(eval_I_h1), 'eval_frames_h2': len(eval_I_h2),
            'I_free_mean': I_mean, 'I_half1': I_a, 'I_half2': I_b,
            'I_rel_sym': I_sym, 'I_rel_cons': I_cons,
            'I_arrival_0p6_s': I_arr_t,
            'Er_ring7_free_mean': er7_mean,
        },
        'burst': {
            'vn_birth_all': vn_all,
            'vn_birth_pp': summary_quantiles(all_birth_vn_pp),
            'vn_birth_pw': summary_quantiles(all_birth_vn_pw),
            'vn_window_sd': vn_window_sd,
            'delta_d_active_all_pct': overlap_all,
            'delta_d_active_pp_pct': summary_quantiles(all_active_dd_pp),
            'delta_d_active_pw_pct': summary_quantiles(all_active_dd_pw),
            'delta_d_birth_all_pct': summary_quantiles(all_birth_dd),
            'delta_r_active_all_pct': summary_quantiles([2.0 * x for x in all_active_dd]),
            'delta_r_active_pp_pct': summary_quantiles([2.0 * x for x in all_active_dd_pp]),
            'delta_r_active_pw_pct': summary_quantiles([2.0 * x for x in all_active_dd_pw]),
            'delta_r_birth_all_pct': summary_quantiles([2.0 * x for x in all_birth_dd]),
            'duration_frames_median': dur_med,
            'empty_bins_any': empty_any,
            'nu_pp_zone': nu_pp_zone,
            'nu_pp_sys': nu_pp_sys,
            'nu_pw_sys': nu_pw_sys,
            'windows': win_res,
        },
    }


def _check_p3(arm_data: dict) -> Tuple[Optional[bool], str]:
    b = arm_data['burst']
    nz = b['nu_pp_zone']
    if b['empty_bins_any'] or any(nz[z] is None for z in (1, 3, 4)) or b['nu_pp_sys'] is None or b['nu_pw_sys'] is None or b['nu_pw_sys'] <= 0.0:
        return None, 'P3_UNDEFINED'
    cond1 = max(nz[1], nz[3]) > 2.0 * nz[4]
    cond2 = (b['nu_pp_sys'] / b['nu_pw_sys']) > 1.0
    return (cond1 and cond2), ('PASS' if (cond1 and cond2) else 'FAIL')


def evaluate_prod(bundle_dir: Path, dry_report: Optional[dict] = None) -> dict:
    """Evaluate full S0-1..S0-5 runs and apply exact Rev 4 §4-5 disposition rules."""
    manifest = json.loads((bundle_dir / 's0_manifest.json').read_text(encoding='utf-8'))
    init_name = f'init_s0_N{N_PARTICLES}_seed{32452843}.data'
    init_sha_now = sha256_file(bundle_dir / 'common' / init_name)
    init_sha_ok = (init_sha_now == manifest['common_files'][init_name])

    arms_out = {}
    for aid in ('S0-1', 'S0-2', 'S0-3', 'S0-4', 'S0-5'):
        arms_out[aid] = evaluate_prod_arm(aid, bundle_dir / aid, manifest)

    # Technical gates: S0-1..5 must pass T1, T2, T4; T3 checked on S0-1 (all arms reported)
    tech_all = all(
        arms_out[a]['gates']['T1'] and arms_out[a]['gates']['T2'] and arms_out[a]['gates']['T4']
        for a in ('S0-1', 'S0-2', 'S0-3', 'S0-4', 'S0-5')
    ) and arms_out['S0-1']['gates']['T3']
    dry_ok = True if dry_report is None else (dry_report.get('disposition') == 'S0_0_DRY_PASS')

    # P1: S0-1 vs S0-2
    s1, s2 = arms_out['S0-1'], arms_out['S0-2']
    I_off = s2['snapshots']['I_free_mean']
    vn_off = s2['burst']['vn_birth_all']['mean']
    vn_on = s1['burst']['vn_birth_all']['mean']
    er7_off = s2['snapshots']['Er_ring7_free_mean']
    undefined_flags = []

    if I_off <= 0.0 or vn_off is None or vn_off <= 0.0 or vn_on is None or er7_off <= 0.0:
        p1_ok = False
        undefined_flags.append('P1_UNDEFINED')
        p1_detail = {'status': 'P1_UNDEFINED'}
    else:
        r_I = s1['snapshots']['I_free_mean'] / I_off
        r_vn = vn_on / vn_off
        r_er7 = s1['snapshots']['Er_ring7_free_mean'] / er7_off
        p1_ok = (r_I >= 1.5) and (r_vn >= 1.3) and (r_er7 >= 2.0)
        p1_detail = {'status': 'PASS' if p1_ok else 'FAIL', 'I_ratio': r_I, 'vn_ratio': r_vn, 'Er7_ratio': r_er7}

    # P2: S0-3 (1000), S0-1 (2000), S0-4 (3000) + S0-5 P2-iii
    fn1000 = arms_out['S0-3']['macro']['F_n_net_mean']
    fn2000 = arms_out['S0-1']['macro']['F_n_net_mean']
    fn3000 = arms_out['S0-4']['macro']['F_n_net_mean']
    ft2000 = arms_out['S0-1']['macro']['F_t_net_mean']
    fn_s5 = arms_out['S0-5']['macro']['F_n_net_mean']
    ft_s5 = arms_out['S0-5']['macro']['F_t_net_mean']

    if fn1000 <= 0.0 or fn2000 <= 0.0 or fn3000 <= 0.0 or ft2000 <= 0.0:
        p2_core_ok = False
        undefined_flags.append('P2_UNDEFINED')
        p2_detail = {'status': 'P2_UNDEFINED'}
    else:
        xs = [math.log(1000.0), math.log(2000.0), math.log(3000.0)]
        ys = [math.log(fn1000), math.log(fn2000), math.log(fn3000)]
        mx, my = sum(xs) / 3.0, sum(ys) / 3.0
        alpha_n = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
        mono = (0.0 < fn1000 < fn2000 < fn3000)
        ratio_s1 = fn2000 / ft2000
        p2_core_ok = mono and (1.6 <= alpha_n <= 2.3) and (ratio_s1 > 1.0)
        p2_detail = {'status': 'PASS' if p2_core_ok else 'FAIL', 'monotonic': mono,
                     'alpha_n': alpha_n, 'S0_1_Fn_over_Ft': ratio_s1}

    # S0-5 single-arm observable gates ONLY (S0X-02 / R1)
    if fn_s5 <= 0.0 or ft_s5 <= 0.0:
        s5_p2iii_ok = False
        undefined_flags.append('S0_5_P2_UNDEFINED')
        s5_ratio = None
    else:
        s5_ratio = fn_s5 / ft_s5
        s5_p2iii_ok = s5_ratio > 2.0

    p3_s1_ok, p3_s1_st = _check_p3(arms_out['S0-1'])
    if p3_s1_ok is None:
        undefined_flags.append('P3_S0_1_UNDEFINED')
        p3_s1_ok = False
    p3_s5_ok, p3_s5_st = _check_p3(arms_out['S0-5'])
    if p3_s5_ok is None:
        undefined_flags.append('P3_S0_5_UNDEFINED')
        p3_s5_ok = False

    s5_observable_ok = bool(s5_p2iii_ok and p3_s5_ok)
    p4_ok = init_sha_ok and all(arms_out[a]['gates']['deck_sha_match'] for a in arms_out)
    core_phys_ok = bool(p1_ok and p2_core_ok and p3_s1_ok and p4_ok)

    # Exact §4-5 disposition logic
    if (not dry_ok) or (not tech_all) or (not p4_ok) or bool(undefined_flags):
        disposition = 'S0_HOLD'
    elif core_phys_ok and s5_observable_ok:
        disposition = 'S0_PASS'
    elif s5_observable_ok and (not core_phys_ok):
        disposition = 'S0_CONTACT_PARAM_SENSITIVE'
    else:
        disposition = 'S0_HOLD'

    return {
        'mode': 'prod',
        'disposition': disposition,
        'undefined_flags': undefined_flags,
        'gates': {
            'dry_ok': dry_ok, 'tech_all': tech_all,
            'P1': p1_detail, 'P2_core': p2_detail,
            'P3_S0_1': p3_s1_st, 'P4': p4_ok,
            'S0_5_single_arm': {
                'P2_iii_Fn_over_Ft': s5_ratio, 'P2_iii_pass': s5_p2iii_ok,
                'P3_status': p3_s5_st, 'all_observable_pass': s5_observable_ok,
                'P1_status': 'N/A', 'P2_i_ii_status': 'N/A',
            },
        },
        'arms': arms_out,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description='Observe and evaluate Stage S0 MF host-only DEM outputs.')
    ap.add_argument('--bundle', required=True, help='Stage S0 bundle directory')
    ap.add_argument('--mode', choices=('dry', 'prod'), required=True)
    ap.add_argument('--dry-json', default=None, help='Optional dry evaluation JSON for prod disposition')
    ap.add_argument('--out', default=None, help='Optional output JSON path')
    args = ap.parse_args()

    bdir = Path(args.bundle)
    if args.mode == 'dry':
        rep = evaluate_dry(bdir)
    else:
        dry_rep = json.loads(Path(args.dry_json).read_text(encoding='utf-8')) if args.dry_json else None
        rep = evaluate_prod(bdir, dry_report=dry_rep)

    txt = json.dumps(rep, indent=2, ensure_ascii=False) + '\n'
    if args.out:
        Path(args.out).write_text(txt, encoding='utf-8', newline='\n')
    print(f"MODE={rep['mode']}  DISPOSITION={rep['disposition']}")
    if args.mode == 'dry':
        print(f"  recommended_np_D7={rep['recommended_np_D7']}")
        for k, v in rep['runs'].items():
            print(f"  {k}: rc={v.get('rc')} elapsed={v.get('elapsed_s')} sps={v.get('steps_per_s_1000step_ref')} gates={v.get('gates')}")
    else:
        print(f"  undefined={rep['undefined_flags']}  P1={rep['gates']['P1'].get('status')}  "
              f"P2={rep['gates']['P2_core'].get('status')}  P3={rep['gates']['P3_S0_1']}  "
              f"S0-5_obs={rep['gates']['S0_5_single_arm']['all_observable_pass']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
