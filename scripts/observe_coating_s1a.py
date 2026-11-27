#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Stage S1-A (2-phase cohesive Mechanofusion AM_P + SE 90:10 wt%) observer and verdict evaluator.

Implements all author-ratified Stage S1-A Rev 3 rules (S1-D1..D6 + Codex COATING_S1A_1127
S1X-01..10 + S1-R1..R4) using Python 3 stdlib only.

Modes:
  --mode dry   : Evaluate S1A-0 dry technical gate (D1-T1..D1-T4) -> S1A_0_DRY_PASS /
                 S1A_DRY_BUDGET_EXCEEDED / S1A_HOLD.
  --mode prod  : Evaluate S1A-1..S1A-5 full runs (S1-T1..T5, S1-P1..P4) via the
                 7-row mutually exclusive disposition table.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from make_coating_s1a_decks import (
    ARMS,
    AVE_EVERY,
    BURST_EVERY,
    BURST_LEN,
    D_AM,
    D_SE,
    DRY_1K_BURST_LEN,
    DRY_1K_STEPS,
    DRY_10K_BURST_LEN,
    DRY_10K_STEPS,
    DRY_DISK_FREE_MAX_FRAC,
    DRY_MIN_SPS,
    DRY_NP_LIST,
    DRY_WALLCLOCK_LIMIT_H,
    DT_VAL,
    HALF_STEPS,
    INNER_CENTER,
    L_Z,
    MIN_AM_SE_SURF_GAP,
    N_AM,
    N_SE,
    N_TOTAL,
    PROD_WALLCLOCK_LIMIT_H,
    R_AM,
    R_CHAMBER,
    R_INNER,
    R_SE,
    RHO_AM,
    RHO_SE,
    SCRAPER_LEN,
    SCRAPER_THICK,
    STATIC_OVL_CEILING,
    TOTAL_STEPS,
    TYPE_AM,
    TYPE_SE,
    point_to_scraper_dist_xy,
    scraper_geometry,
    sha256_file,
)

M_AM = (4.0 / 3.0) * math.pi * (R_AM ** 3) * RHO_AM
M_SE = (4.0 / 3.0) * math.pi * (R_SE ** 3) * RHO_SE
M_TOTAL_THEORY = N_AM * M_AM + N_SE * M_SE
M_STAR_SE_AM_OVER_SE = M_AM / (M_AM + M_SE)  # 0.99953...
OMEGA_SOLID_ANGLE_FRAC = 0.00250628          # single SE solid-angle proxy on AM_P
STALL_CONSECUTIVE_FRAMES = 10                # 49.9494 ms continuous stall (S1X-06 / S1-R2)
DRY_MIN_POS_CONTACTS = 10                    # D1-T2 positive pp & pw contact floor (S1X-06)
PROD_CORE_ARMS = ('S1A-1', 'S1A-2', 'S1A-3', 'S1A-4')
PROD_ALL_ARMS = ('S1A-1', 'S1A-2', 'S1A-3', 'S1A-4', 'S1A-5')


def percentile_sorted(vals: Sequence[float], q: float) -> Optional[float]:
    if not vals:
        return None
    if len(vals) == 1:
        return float(vals[0])
    pos = (q / 100.0) * (len(vals) - 1)
    lo = int(math.floor(pos))
    hi = min(lo + 1, len(vals) - 1)
    frac = pos - lo
    return vals[lo] * (1.0 - frac) + vals[hi] * frac


def summary_quantiles(vals: Sequence[float]) -> dict:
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


def symmetric_rel_diff_status(a: float, b: float) -> Tuple[Optional[float], str]:
    """Symmetric relative diff |b-a| / (0.5*(|a|+|b|)); returns (None, 'BOTH_ZERO') if |a|+|b|==0 (S1X-02)."""
    denom = 0.5 * (abs(a) + abs(b))
    if denom <= 0.0:
        return None, 'BOTH_ZERO'
    return abs(b - a) / denom, 'OK'


def parse_forces_file(path: Path) -> List[dict]:
    rows = []
    with path.open('r', encoding='utf-8') as f:
        for ln in f:
            s = ln.strip()
            if not s or s.startswith('#'):
                continue
            parts = s.split()
            step = int(parts[0])
            vals = [float(x) for x in parts[1:]]
            # InnerPiece[1..3], Chamber[1..6], Scraper[1..3]
            rows.append({
                'step': step,
                'time_s': step * DT_VAL,
                'inner_f': (vals[0], vals[1], vals[2]),
                'F_n_net': vals[1],     # +Fy_inner
                'F_t_net': -vals[0],    # -Fx_inner
                'chamber_f': (vals[3], vals[4], vals[5]),
                'chamber_m': (vals[6], vals[7], vals[8]),
                'tau_z': vals[8],
                'scraper_f': (vals[9], vals[10], vals[11]) if len(vals) >= 12 else None,
            })
    return rows


def iter_atom_dump(path: Path) -> Iterable[Tuple[int, List[str], Dict[int, Tuple[int, float, float, float, float, float, float]]]]:
    """Stream LIGGGHTS custom dump (id type x y z vx vy vz) -> (step, cols, {id: (type, x, y, z, vx, vy, vz)})."""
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
            atoms: Dict[int, Tuple[int, float, float, float, float, float, float]] = {}
            for _ in range(n_atoms):
                p = f.readline().split()
                aid = int(p[0])
                atype = int(p[1])
                atoms[aid] = (atype, float(p[2]), float(p[3]), float(p[4]), float(p[5]), float(p[6]), float(p[7]))
            yield step, cols, atoms


def iter_local_dump(path: Path) -> Iterable[Tuple[int, List[str], List[Tuple[float, ...]]]]:
    """Stream LIGGGHTS local dump frames -> (step, cols, [tuple of floats])."""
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
            f.readline()
            f.readline(); f.readline(); f.readline()
            col_hdr = f.readline().strip()
            cols = col_hdr.split()[2:]
            entries = [tuple(float(x) for x in f.readline().split()) for _ in range(n_ent)]
            yield step, cols, entries


def check_log_health(log_path: Path, expected_steps: int, expected_atoms: int = N_TOTAL) -> dict:
    txt = log_path.read_text(encoding='utf-8', errors='replace')
    has_error = ('ERROR:' in txt) or ('ERROR on proc' in txt)
    lost_atoms = None
    dangerous_builds = None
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
        if s.startswith('Dangerous builds ='):
            try:
                dangerous_builds = int(s.split('=')[1].strip())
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
        'dangerous_builds': dangerous_builds,
        'zero_dangerous_builds': (dangerous_builds is None) or (dangerous_builds == 0),
        'last_step': last_step,
        'last_atoms': last_atoms,
        'atoms_preserved': (last_atoms == expected_atoms) and (lost_atoms is None),
        'reached_final_step': (last_step == expected_steps),
        'loop_time_s': loop_time,
    }


def _infer_wall_name_by_geometry(x: float, y: float, sg: dict) -> str:
    icx, icy = INNER_CENTER
    d_ch = abs(R_CHAMBER - math.hypot(x, y))
    d_in = abs(math.hypot(x - icx, y - icy) - R_INNER)
    d_sc = point_to_scraper_dist_xy(x, y, sg)
    best = ('Chamber', d_ch)
    if d_in < best[1]:
        best = ('InnerPiece', d_in)
    if d_sc < best[1]:
        best = ('Scraper', d_sc)
    return best[0]


# === Snapshot metrics (Phase 2 k=1..50, S1X-02 / S1X-06 / S1-R1) ===

def extract_frame_contacts_and_stats(
    atoms: Dict[int, Tuple[int, float, float, float, float, float, float]],
    rpm: float,
    sg: dict,
) -> dict:
    """Fast O(N) spatial-grid extraction of AM-SE pairs, SE-SE clusters, wall-stuck SE, and mean speed."""
    omega = 2.0 * math.pi * rpm / 60.0
    v_wall_ref = omega * R_CHAMBER
    icx, icy = INNER_CENTER

    am_list: List[Tuple[int, float, float, float]] = []
    se_list: List[Tuple[int, float, float, float]] = []

    v_speed_sum = 0.0
    n_tot = len(atoms)
    chamber_stuck = 0
    fixed_wall_near_slow = 0

    for aid, (atype, x, y, z, vx, vy, vz) in atoms.items():
        v_speed_sum += math.sqrt(vx * vx + vy * vy + vz * vz)
        if atype == TYPE_AM:
            am_list.append((aid, x, y, z))
        elif atype == TYPE_SE:
            se_list.append((aid, x, y, z))
            # S1X-06: radial distance from rotation axis is rho_xy_i
            rho_xy = math.hypot(x, y)
            if R_CHAMBER - rho_xy <= 1.5 * R_SE:
                # Clockwise Chamber wall velocity = (+omega*y, -omega*x, 0)
                dvx = vx - omega * y
                dvy = vy + omega * x
                if math.sqrt(dvx * dvx + dvy * dvy + vz * vz) <= 0.1 * v_wall_ref:
                    chamber_stuck += 1
            else:
                d_in = math.hypot(x - icx, y - icy) - R_INNER
                d_sc = point_to_scraper_dist_xy(x, y, sg)
                if min(d_in, d_sc) <= 1.5 * R_SE:
                    if math.sqrt(vx * vx + vy * vy + vz * vz) <= 0.1 * v_wall_ref:
                        fixed_wall_near_slow += 1

    n_se_frame = len(se_list)
    n_am_frame = len(am_list)

    # 1. AM_P - SE contacts: strict d_mic < R_AM + R_SE
    r_cut_am_se = R_AM + R_SE
    r_cut_am_se_sq = r_cut_am_se * r_cut_am_se
    nz_am = max(1, int(math.floor(L_Z / r_cut_am_se)))
    cz_am = L_Z / nz_am
    se_grid_am: Dict[Tuple[int, int, int], List[int]] = {}
    for idx, (_, x, y, z) in enumerate(se_list):
        key = (int(math.floor(x / r_cut_am_se)), int(math.floor(y / r_cut_am_se)), int(math.floor(z / cz_am)) % nz_am)
        se_grid_am.setdefault(key, []).append(idx)

    am_se_pairs: Set[Tuple[int, int]] = set()  # (se_id, am_id)
    inst_se_ids: Set[int] = set()
    for am_id, ax, ay, az in am_list:
        gx = int(math.floor(ax / r_cut_am_se))
        gy = int(math.floor(ay / r_cut_am_se))
        gz = int(math.floor(az / cz_am)) % nz_am
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nb = se_grid_am.get((gx + dx, gy + dy, (gz + dz) % nz_am))
                    if not nb:
                        continue
                    for idx in nb:
                        se_id, sx, sy, sz = se_list[idx]
                        ddz = sz - az
                        ddz -= L_Z * round(ddz / L_Z)
                        if (sx - ax) ** 2 + (sy - ay) ** 2 + ddz * ddz < r_cut_am_se_sq:
                            am_se_pairs.add((se_id, am_id))
                            inst_se_ids.add(se_id)

    # 2. SE - SE clustering: strict d_mic < D_SE, union-find for components of size >= 2
    d_se_sq = D_SE * D_SE
    nz_se = max(1, int(math.floor(L_Z / D_SE)))
    cz_se = L_Z / nz_se
    se_grid: Dict[Tuple[int, int, int], List[int]] = {}
    for idx, (_, x, y, z) in enumerate(se_list):
        key = (int(math.floor(x / D_SE)), int(math.floor(y / D_SE)), int(math.floor(z / cz_se)) % nz_se)
        se_grid.setdefault(key, []).append(idx)

    parent = list(range(n_se_frame))
    size = [1] * n_se_frame

    def _find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    def _union(i: int, j: int) -> None:
        ri, rj = _find(i), _find(j)
        if ri == rj:
            return
        if size[ri] < size[rj]:
            ri, rj = rj, ri
        parent[rj] = ri
        size[ri] += size[rj]

    for idx, (_, x, y, z) in enumerate(se_list):
        gx = int(math.floor(x / D_SE))
        gy = int(math.floor(y / D_SE))
        gz = int(math.floor(z / cz_se)) % nz_se
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    nb = se_grid.get((gx + dx, gy + dy, (gz + dz) % nz_se))
                    if not nb:
                        continue
                    for j in nb:
                        if j <= idx:
                            continue
                        _, xj, yj, zj = se_list[j]
                        ddz = zj - z
                        ddz -= L_Z * round(ddz / L_Z)
                        if (xj - x) ** 2 + (yj - y) ** 2 + ddz * ddz < d_se_sq:
                            _union(idx, j)

    cluster_sizes = [size[i] for i in range(n_se_frame) if parent[i] == i and size[i] >= 2]
    se_in_clusters = sum(cluster_sizes)

    return {
        'am_ids': [aid for aid, _, _, _ in am_list],
        'n_am': n_am_frame,
        'n_se': n_se_frame,
        'am_se_pairs': am_se_pairs,
        'f_inst': (len(inst_se_ids) / n_se_frame) if n_se_frame > 0 else 0.0,
        'f_se_cluster': (se_in_clusters / n_se_frame) if n_se_frame > 0 else 0.0,
        'cluster_median_size': percentile_sorted(sorted(float(c) for c in cluster_sizes), 50.0),
        'cluster_max_size': max(cluster_sizes) if cluster_sizes else 0,
        'f_wall_stuck_chamber': (chamber_stuck / n_se_frame) if n_se_frame > 0 else 0.0,
        'f_wall_near_slow_fixed': (fixed_wall_near_slow / n_se_frame) if n_se_frame > 0 else 0.0,
        'mean_speed_m_s': (v_speed_sum / n_tot) if n_tot > 0 else 0.0,
    }


def evaluate_persistence_sequence(
    pair_sets: Sequence[Set[Tuple[int, int]]],
    am_ids: Sequence[int],
    n_se: int,
    m_values: Tuple[int, ...] = (2, 4, 7),
) -> dict:
    """Exact Phase 2 persistent attachment evaluator (S1X-02 / S1-R1).

    Evaluates strictly inside the provided sequence of length K (for Phase 2, K=50):
      - Full window valid endpoints: k in [m, K] (K - m + 1 endpoints; m=4 -> 47).
      - Half 1 (frames 1..K//2) and Half 2 (frames K//2+1..K) evaluated INDEPENDENTLY
        with streak reset at the half boundary so ZERO history crosses k=25|26
        (for K=50, m=4 -> 22 valid endpoints per half).
      - Global f_pers counts unique SE once; per-host Z_i counts all persistent SE on host i.
      - f_pers = 0 is valid; mean(Z) = 0 sets fano = None with status 'UNDEFINED_ZERO_MEAN_Z'.
    """
    K = len(pair_sets)
    am_id_list = list(am_ids)
    n_am = len(am_id_list)

    def _run_segment(seg: Sequence[Set[Tuple[int, int]]], m: int) -> dict:
        L = len(seg)
        n_valid = max(0, L - m + 1)
        if n_valid == 0:
            return {
                'n_valid_endpoints': 0,
                'f_pers_mean': None,
                'f_pers_series': [],
                'bridging_se_mean': None,
                'mean_Z': None,
                'zero_coated_frac': None,
                'theta_disc_mean': None,
                'fano': None,
                'fano_status': 'EMPTY_SEGMENT',
            }
        streak: Dict[Tuple[int, int], int] = {}
        f_series: List[float] = []
        bridge_series: List[int] = []
        mean_z_series: List[float] = []
        zero_frac_series: List[float] = []
        theta_series: List[float] = []
        host_z_accum: Dict[int, float] = {aid: 0.0 for aid in am_id_list}

        for idx, pset in enumerate(seg):
            new_streak: Dict[Tuple[int, int], int] = {}
            for pair in pset:
                new_streak[pair] = streak.get(pair, 0) + 1
            streak = new_streak

            # 1-based endpoint index k = idx + 1; valid iff k >= m
            if (idx + 1) < m:
                continue

            se_host_cnt: Dict[int, int] = {}
            host_z: Dict[int, int] = {aid: 0 for aid in am_id_list}
            for (se_id, am_id), st_len in streak.items():
                if st_len >= m:
                    se_host_cnt[se_id] = se_host_cnt.get(se_id, 0) + 1
                    if am_id in host_z:
                        host_z[am_id] += 1

            f_k = (len(se_host_cnt) / n_se) if n_se > 0 else 0.0
            f_series.append(f_k)
            bridge_series.append(sum(1 for c in se_host_cnt.values() if c >= 2))

            if n_am > 0:
                z_vals = [host_z[aid] for aid in am_id_list]
                mz = sum(z_vals) / n_am
                zf = sum(1 for z in z_vals if z == 0) / n_am
                th = sum(min(1.0, z * OMEGA_SOLID_ANGLE_FRAC) for z in z_vals) / n_am
                for aid in am_id_list:
                    host_z_accum[aid] += host_z[aid]
            else:
                mz, zf, th = 0.0, 1.0, 0.0
            mean_z_series.append(mz)
            zero_frac_series.append(zf)
            theta_series.append(th)

        mean_z_avg = sum(mean_z_series) / len(mean_z_series)
        if n_am > 0 and mean_z_avg > 0.0:
            z_host_mean = [host_z_accum[aid] / len(f_series) for aid in am_id_list]
            mu = sum(z_host_mean) / n_am
            var_z = sum((z - mu) ** 2 for z in z_host_mean) / n_am
            fano = var_z / mu
            fano_status = 'OK'
        else:
            fano = None
            fano_status = 'UNDEFINED_ZERO_MEAN_Z'

        return {
            'n_valid_endpoints': len(f_series),
            'f_pers_mean': sum(f_series) / len(f_series),
            'f_pers_series': f_series,
            'bridging_se_mean': sum(bridge_series) / len(bridge_series),
            'mean_Z': mean_z_avg,
            'zero_coated_frac': sum(zero_frac_series) / len(zero_frac_series),
            'theta_disc_mean': sum(theta_series) / len(theta_series),
            'fano': fano,
            'fano_status': fano_status,
        }

    half = K // 2
    out = {'n_frames': K, 'by_m': {}}
    for m in m_values:
        full_res = _run_segment(pair_sets, m)
        h1_res = _run_segment(pair_sets[:half], m)
        h2_res = _run_segment(pair_sets[half:], m)
        if h1_res['f_pers_mean'] is not None and h2_res['f_pers_mean'] is not None:
            rel_sym, rel_status = symmetric_rel_diff_status(h1_res['f_pers_mean'], h2_res['f_pers_mean'])
        else:
            rel_sym, rel_status = None, 'EMPTY_HALF'
        out['by_m'][str(m)] = {
            'full': {k: v for k, v in full_res.items() if k != 'f_pers_series'},
            'half1_n_valid': h1_res['n_valid_endpoints'],
            'half2_n_valid': h2_res['n_valid_endpoints'],
            'half1_f_pers': h1_res['f_pers_mean'],
            'half2_f_pers': h2_res['f_pers_mean'],
            'half_sym_rel_diff': rel_sym,
            'half_sym_rel_status': rel_status,
        }
    return out


def max_consecutive_stall_frames(mean_speeds: Sequence[float], rpm: float) -> Tuple[int, int]:
    """Return (max_consecutive_low_speed_frames, count_of_runs_ge_10_frames) (S1X-06 / S1-R2)."""
    thresh = 0.05 * (2.0 * math.pi * rpm / 60.0) * R_CHAMBER
    max_run = 0
    cur_run = 0
    ge10_runs = 0
    for v in mean_speeds:
        if v < thresh:
            cur_run += 1
            if cur_run > max_run:
                max_run = cur_run
        else:
            if cur_run >= STALL_CONSECUTIVE_FRAMES:
                ge10_runs += 1
            cur_run = 0
    if cur_run >= STALL_CONSECUTIVE_FRAMES:
        ge10_runs += 1
    return max_run, ge10_runs


# === Burst window metrics (S1X-03, S1X-06, S1-R2) ===

def _detect_pw16_layout(
    samples: List[Tuple[Tuple[float, ...], Tuple[int, float, float, float, float, float, float]]],
) -> Tuple[str, float, float]:
    """Detect 16-col wall/gran/local layout ('ft_before_delta' vs 'delta_before_ft') from positive contacts.

    Returns (layout, delta_max_diff_m, max_orthogonality_cos).
    """
    if not samples:
        return 'EMPTY', 0.0, 0.0

    def _eval(mode: str) -> Tuple[float, float]:
        dmax = 0.0
        omax = 0.0
        for row, (atype, xi, yi, zi, _, _, _) in samples:
            ri = R_AM if atype == TYPE_AM else R_SE
            xc, yc, zc = row[0], row[1], row[2]
            rx, ry, rz = xc - xi, yc - yi, zc - zi
            rz -= L_Z * round(rz / L_Z)
            dist = math.sqrt(rx * rx + ry * ry + rz * rz)
            d_geom = max(0.0, ri - dist)
            fn = (row[9], row[10], row[11])
            if mode == 'ft_before_delta':
                ft = (row[12], row[13], row[14])
                d_val = row[15]
            else:
                d_val = row[12]
                ft = (row[13], row[14], row[15])
            dmax = max(dmax, abs(d_geom - d_val))
            n_mag = math.sqrt(fn[0] ** 2 + fn[1] ** 2 + fn[2] ** 2)
            t_mag = math.sqrt(ft[0] ** 2 + ft[1] ** 2 + ft[2] ** 2)
            if n_mag > 1e-18 and t_mag > 1e-18:
                cos_nt = abs(fn[0] * ft[0] + fn[1] * ft[1] + fn[2] * ft[2]) / (n_mag * t_mag)
                omax = max(omax, cos_nt)
        return dmax, omax

    da, oa = _eval('ft_before_delta')
    db, ob = _eval('delta_before_ft')
    tol_d = 1e-6
    tol_o = 1e-2
    ok_a = (da <= tol_d) and (oa <= tol_o)
    ok_b = (db <= tol_d) and (ob <= tol_o)
    if ok_a and not ok_b:
        return 'ft_before_delta', da, oa
    if ok_b and not ok_a:
        return 'delta_before_ft', db, ob
    if ok_a and ok_b:
        # Both satisfy tolerances (e.g. ft==0); choose strictly smaller delta error
        return ('ft_before_delta', da, oa) if da <= db else ('delta_before_ft', db, ob)
    return 'AMBIGUOUS', min(da, db), min(oa, ob)


def analyze_burst_window(
    atom_path: Path,
    pp_path: Path,
    pw_path: Path,
    rpm: float,
    expected_samples: int,
    pw16_layout: Optional[str] = None,
) -> dict:
    """Analyze one synchronized 2-phase burst window (k=0 seed excluded per S1X-03 / S1-R2)."""
    omega = 2.0 * math.pi * rpm / 60.0
    sg = scraper_geometry()

    atom_it = iter_atom_dump(atom_path)
    pp_it = iter_local_dump(pp_path)
    pw_it = iter_local_dump(pw_path)

    prev_se_am: Set[Tuple[int, int]] = set()
    prev_se_se: Set[Tuple[int, int]] = set()
    prev_se_wall: Set[Tuple[int, str]] = set()
    prev_pinch: Set[Tuple[int, int, str]] = set()
    prev_pinch_se: Set[int] = set()

    dur_se_se: Dict[Tuple[int, int], int] = {}
    dur_se_am: Dict[Tuple[int, int], int] = {}
    done_dur_se_se: List[int] = []
    done_dur_se_am: List[int] = []

    # Pairwise birth observables
    birth_se_am_vn: List[float] = []
    birth_se_am_vn_abs: List[float] = []
    birth_se_am_vt: List[float] = []
    birth_se_am_si: List[float] = []
    birth_se_am_zone = {1: 0, 2: 0, 3: 0, 4: 0}

    birth_se_se_vn: List[float] = []
    birth_se_se_si: List[float] = []
    birth_se_se_zone = {1: 0, 2: 0, 3: 0, 4: 0}

    birth_se_wall_vn: List[float] = []
    birth_se_wall_vt: List[float] = []
    birth_se_wall_si: List[float] = []
    birth_se_wall_zone = {1: 0, 2: 0, 3: 0, 4: 0}

    # 3-body pinch births (key = (se_id, am_id, wall_name)) + MPM handoff tuple (S1X-03)
    pinch_zone = {1: 0, 2: 0, 3: 0, 4: 0}
    pinch_unique_se_births = 0
    pinch_active_end_count = 0
    pinch_tuples: List[dict] = []

    # Active overlaps (% of min(d))
    act_dd_all: List[float] = []
    act_dd_se_se: List[float] = []
    act_dd_se_am: List[float] = []
    act_dd_am_am: List[float] = []
    act_dd_se_wall: List[float] = []
    act_dd_am_wall: List[float] = []

    # Local InnerPiece force ratio accumulators (S1X-04 / S1X-06)
    inner_fn_loc_sum = 0.0
    inner_ft_loc_sum = 0.0
    inner_loc_count = 0
    has_ft_cols = False

    pp_delta_max_diff = 0.0
    pw_delta_max_diff = 0.0
    pw_orth_max = 0.0
    pp_positive_rows = 0
    pw_positive_rows = 0
    pw_col_count: Optional[int] = None
    detected_layout = pw16_layout
    mesh_id_wall_counts: Dict[int, Dict[str, int]] = {}
    frame_idx = 0

    for (st_a, _, atoms), (st_p, _, pp_rows), (st_w, w_cols, pw_rows) in zip(atom_it, pp_it, pw_it):
        if not (st_a == st_p == st_w):
            raise ValueError(f'Burst step desync: atoms={st_a}, pp={st_p}, pw={st_w}')
        if pw_col_count is None:
            pw_col_count = len(w_cols)
        if pw_rows and pw_col_count == 16 and detected_layout is None:
            probe = []
            for row in pw_rows[:200]:
                aid = int(round(row[8]))
                if aid in atoms:
                    probe.append((row, atoms[aid]))
            if probe:
                detected_layout, _, _ = _detect_pw16_layout(probe)

        # --- Parse pp contacts ---
        cur_se_am: Dict[Tuple[int, int], Tuple[float, float, float, float, float, int, Tuple[float, float, float]]] = {}
        cur_se_se: Dict[Tuple[int, int], Tuple[float, float, float, float, int]] = {}
        cur_am_am: Dict[Tuple[int, int], float] = {}

        for row in pp_rows:
            id1, id2 = int(round(row[6])), int(round(row[7]))
            if id1 not in atoms or id2 not in atoms:
                continue
            t1, x1, y1, z1, vx1, vy1, vz1 = atoms[id1]
            t2, x2, y2, z2, vx2, vy2, vz2 = atoms[id2]
            r1 = R_AM if t1 == TYPE_AM else R_SE
            r2 = R_AM if t2 == TYPE_AM else R_SE

            dx, dy, dz = x2 - x1, y2 - y1, z2 - z1
            dz -= L_Z * round(dz / L_Z)
            dist = math.sqrt(dx * dx + dy * dy + dz * dz)
            if dist <= 1e-15:
                continue
            nx, ny, nz = dx / dist, dy / dist, dz / dist
            delta_geom = max(0.0, (r1 + r2) - dist)
            if len(row) >= 14:
                pp_delta_max_diff = max(pp_delta_max_diff, abs(delta_geom - row[13]))
            pp_positive_rows += 1

            dvx, dvy, dvz = vx2 - vx1, vy2 - vy1, vz2 - vz1
            vn_signed = dvx * nx + dvy * ny + dvz * nz  # < 0 when approaching
            v_app = -vn_signed
            vn = max(0.0, v_app)
            vn_abs = abs(v_app)
            vtx = dvx - vn_signed * nx
            vty = dvy - vn_signed * ny
            vtz = dvz - vn_signed * nz
            vt = math.sqrt(vtx * vtx + vty * vty + vtz * vtz)
            xm, ym = x1 + 0.5 * dx, y1 + 0.5 * dy
            zbin = zone_of_xy(xm, ym)

            if (t1 == TYPE_SE and t2 == TYPE_AM) or (t1 == TYPE_AM and t2 == TYPE_SE):
                if t1 == TYPE_SE:
                    se_id, am_id = id1, id2
                    n_se_to_am = (nx, ny, nz)
                else:
                    se_id, am_id = id2, id1
                    n_se_to_am = (-nx, -ny, -nz)
                si = 0.5 * M_STAR_SE_AM_OVER_SE * (vn ** 2)
                cur_se_am[(se_id, am_id)] = (vn, vn_abs, vt, delta_geom, si, zbin, n_se_to_am)
            elif t1 == TYPE_SE and t2 == TYPE_SE:
                key = (id1, id2) if id1 < id2 else (id2, id1)
                si = 0.25 * (vn ** 2)
                cur_se_se[key] = (vn, vt, delta_geom, si, zbin)
            elif t1 == TYPE_AM and t2 == TYPE_AM:
                key = (id1, id2) if id1 < id2 else (id2, id1)
                cur_am_am[key] = delta_geom

        # --- Parse pw contacts (same-mesh multi-triangle merged by max delta per S1X-03) ---
        cur_se_wall: Dict[Tuple[int, str], Tuple[float, float, float, float, int, Tuple[float, float, float]]] = {}
        cur_am_wall: Dict[Tuple[int, str], float] = {}

        for row in pw_rows:
            if len(row) < 13:
                raise ValueError(f'Unsupported wall/gran/local column count: {len(row)} (expected 13 or 16)')
            xc, yc, zc = row[0], row[1], row[2]
            mid = int(round(row[6]))
            aid = int(round(row[8]))
            if aid not in atoms:
                continue
            atype, xi, yi, zi, vxi, vyi, vzi = atoms[aid]
            ri = R_AM if atype == TYPE_AM else R_SE
            fn = (row[9], row[10], row[11])
            if len(row) >= 16:
                has_ft_cols = True
                if detected_layout == 'delta_before_ft':
                    delta_w = max(0.0, row[12])
                    ft = (row[13], row[14], row[15])
                else:
                    ft = (row[12], row[13], row[14])
                    delta_w = max(0.0, row[15])
                n_mag = math.sqrt(fn[0] ** 2 + fn[1] ** 2 + fn[2] ** 2)
                t_mag = math.sqrt(ft[0] ** 2 + ft[1] ** 2 + ft[2] ** 2)
                if n_mag > 1e-18 and t_mag > 1e-18:
                    pw_orth_max = max(pw_orth_max, abs(fn[0] * ft[0] + fn[1] * ft[1] + fn[2] * ft[2]) / (n_mag * t_mag))
            else:
                delta_w = max(0.0, row[12])
                ft = None

            wname = _infer_wall_name_by_geometry(xc, yc, sg)
            mc = mesh_id_wall_counts.setdefault(mid, {})
            mc[wname] = mc.get(wname, 0) + 1

            rx, ry, rz = xc - xi, yc - yi, zc - zi
            rz -= L_Z * round(rz / L_Z)
            dist = math.sqrt(rx * rx + ry * ry + rz * rz)
            if dist <= 1e-15:
                continue
            nx, ny, nz = rx / dist, ry / dist, rz / dist  # unit vector particle -> wall contact
            pw_delta_max_diff = max(pw_delta_max_diff, abs(max(0.0, ri - dist) - delta_w))
            pw_positive_rows += 1

            # Accumulate local InnerPiece normal/tangential force ratio for k >= 1
            if frame_idx >= 1 and wname == 'InnerPiece' and ft is not None:
                inner_fn_loc_sum += math.sqrt(fn[0] ** 2 + fn[1] ** 2 + fn[2] ** 2)
                inner_ft_loc_sum += math.sqrt(ft[0] ** 2 + ft[1] ** 2 + ft[2] ** 2)
                inner_loc_count += 1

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
            zbin = zone_of_xy(xc, yc)

            if atype == TYPE_SE:
                key = (aid, wname)
                si = 0.5 * (vn ** 2)
                if key not in cur_se_wall or delta_w > cur_se_wall[key][2]:
                    cur_se_wall[key] = (vn, vt, delta_w, si, zbin, (nx, ny, nz))
            elif atype == TYPE_AM:
                key = (aid, wname)
                if key not in cur_am_wall or delta_w > cur_am_wall[key]:
                    cur_am_wall[key] = delta_w

        # --- Build active 3-body pinch set: key = (se_id, am_id, wall_name) ---
        se_to_walls: Dict[int, List[str]] = {}
        for se_id, wname in cur_se_wall:
            se_to_walls.setdefault(se_id, []).append(wname)
        cur_pinch: Set[Tuple[int, int, str]] = set()
        cur_pinch_se: Set[int] = set()
        for se_id, am_id in cur_se_am:
            wlist = se_to_walls.get(se_id)
            if wlist:
                cur_pinch_se.add(se_id)
                for wname in wlist:
                    cur_pinch.add((se_id, am_id, wname))

        if frame_idx == 0:
            # Left-censoring seed frame (k=0) excluded from births, active overlaps, and durations
            prev_se_am = set(cur_se_am.keys())
            prev_se_se = set(cur_se_se.keys())
            prev_se_wall = set(cur_se_wall.keys())
            prev_pinch = set(cur_pinch)
            prev_pinch_se = set(cur_pinch_se)
        else:
            cur_se_am_keys = set(cur_se_am.keys())
            cur_se_se_keys = set(cur_se_se.keys())
            cur_se_wall_keys = set(cur_se_wall.keys())

            # Update durations
            for k in list(dur_se_se):
                if k not in cur_se_se_keys:
                    done_dur_se_se.append(dur_se_se.pop(k))
                else:
                    dur_se_se[k] += 1
            for k in list(dur_se_am):
                if k not in cur_se_am_keys:
                    done_dur_se_am.append(dur_se_am.pop(k))
                else:
                    dur_se_am[k] += 1

            # Active overlaps & pairwise births
            for k, (vn, vn_abs, vt, dm, si, zbin, _) in cur_se_am.items():
                dd = 100.0 * dm / D_SE
                act_dd_all.append(dd)
                act_dd_se_am.append(dd)
                if k not in prev_se_am:
                    birth_se_am_vn.append(vn)
                    birth_se_am_vn_abs.append(vn_abs)
                    birth_se_am_vt.append(vt)
                    birth_se_am_si.append(si)
                    birth_se_am_zone[zbin] += 1
                    dur_se_am[k] = 1

            for k, (vn, vt, dm, si, zbin) in cur_se_se.items():
                dd = 100.0 * dm / D_SE
                act_dd_all.append(dd)
                act_dd_se_se.append(dd)
                if k not in prev_se_se:
                    birth_se_se_vn.append(vn)
                    birth_se_se_si.append(si)
                    birth_se_se_zone[zbin] += 1
                    dur_se_se[k] = 1

            for _, dm in cur_am_am.items():
                dd = 100.0 * dm / D_AM
                act_dd_all.append(dd)
                act_dd_am_am.append(dd)

            for k, (vn, vt, dm, si, zbin, _) in cur_se_wall.items():
                dd = 100.0 * dm / D_SE
                act_dd_all.append(dd)
                act_dd_se_wall.append(dd)
                if k not in prev_se_wall:
                    birth_se_wall_vn.append(vn)
                    birth_se_wall_vt.append(vt)
                    birth_se_wall_si.append(si)
                    birth_se_wall_zone[zbin] += 1

            for _, dm in cur_am_wall.items():
                dd = 100.0 * dm / D_AM
                act_dd_all.append(dd)
                act_dd_am_wall.append(dd)

            # 3-body pinch births (S1X-03)
            for se_id in (cur_pinch_se - prev_pinch_se):
                pinch_unique_se_births += 1

            for key in (cur_pinch - prev_pinch):
                se_id, am_id, wname = key
                vn_am, _, vt_am, dm_am, si_am, _, n_am = cur_se_am[(se_id, am_id)]
                vn_w, vt_w, dm_w, si_w, _, n_w = cur_se_wall[(se_id, wname)]
                dot_nw = max(-1.0, min(1.0, n_am[0] * n_w[0] + n_am[1] * n_w[1] + n_am[2] * n_w[2]))
                alpha_deg = math.degrees(math.acos(dot_nw))
                _, sx, sy, _, _, _, _ = atoms[se_id]
                pz = zone_of_xy(sx, sy)
                pinch_zone[pz] += 1
                pinch_tuples.append({
                    'zone': pz,
                    'v_n_se_am': vn_am, 'v_t_se_am': vt_am, 'delta_se_am': dm_am, 'si_se_am': si_am,
                    'v_n_se_wall': vn_w, 'v_t_se_wall': vt_w, 'delta_se_wall': dm_w, 'si_se_wall': si_w,
                    'si_pair_sum': si_am + si_w,
                    'alpha_pinch_deg': alpha_deg,
                })

            prev_se_am = cur_se_am_keys
            prev_se_se = cur_se_se_keys
            prev_se_wall = cur_se_wall_keys
            prev_pinch = cur_pinch
            prev_pinch_se = cur_pinch_se

        frame_idx += 1

    # Right-censored tracking at k = end
    se_se_right_censored = len(dur_se_se)
    se_am_right_censored = len(dur_se_am)
    pinch_active_end_count = len(prev_pinch)
    done_dur_se_se.extend(dur_se_se.values())
    done_dur_se_am.extend(dur_se_am.values())

    if inner_loc_count == 0 or inner_ft_loc_sum <= 0.0:
        inner_fn_ft_loc = None
        inner_fn_ft_status = 'UNDEFINED_ZERO_FT_LOC'
    else:
        inner_fn_ft_loc = inner_fn_loc_sum / inner_ft_loc_sum
        inner_fn_ft_status = 'OK'

    return {
        'samples_seen': frame_idx,
        'samples_expected': expected_samples,
        'pw_col_count': pw_col_count,
        'pw16_layout': detected_layout,
        'has_ft_cols': has_ft_cols,
        'pp_positive_rows': pp_positive_rows,
        'pw_positive_rows': pw_positive_rows,
        'pp_delta_max_diff_m': pp_delta_max_diff,
        'pw_delta_max_diff_m': pw_delta_max_diff,
        'pw_orth_max': pw_orth_max,
        'mesh_id_wall_counts': {str(k): v for k, v in sorted(mesh_id_wall_counts.items())},
        'births_se_am_zone': birth_se_am_zone,
        'births_se_se_zone': birth_se_se_zone,
        'births_se_wall_zone': birth_se_wall_zone,
        'births_pinch_zone': pinch_zone,
        'births_pinch_unique_se': pinch_unique_se_births,
        'pinch_right_censored': pinch_active_end_count,
        'se_se_right_censored': se_se_right_censored,
        'se_am_right_censored': se_am_right_censored,
        'inner_fn_loc_sum': inner_fn_loc_sum,
        'inner_ft_loc_sum': inner_ft_loc_sum,
        'inner_fn_ft_loc': inner_fn_ft_loc,
        'inner_fn_ft_status': inner_fn_ft_status,
        # Raw arrays for exact 5-window pooling
        'raw_se_am_vn': birth_se_am_vn,
        'raw_se_am_vn_abs': birth_se_am_vn_abs,
        'raw_se_am_vt': birth_se_am_vt,
        'raw_se_am_si': birth_se_am_si,
        'raw_se_se_vn': birth_se_se_vn,
        'raw_se_se_si': birth_se_se_si,
        'raw_se_wall_vn': birth_se_wall_vn,
        'raw_se_wall_vt': birth_se_wall_vt,
        'raw_se_wall_si': birth_se_wall_si,
        'raw_pinch_tuples': pinch_tuples,
        'raw_act_dd_all': act_dd_all,
        'raw_act_dd_se_se': act_dd_se_se,
        'raw_act_dd_se_am': act_dd_se_am,
        'raw_act_dd_am_am': act_dd_am_am,
        'raw_act_dd_se_wall': act_dd_se_wall,
        'raw_act_dd_am_wall': act_dd_am_wall,
        'raw_dur_se_se': done_dur_se_se,
        'raw_dur_se_am': done_dur_se_am,
    }


def summarize_pinch_tuples(tuples: Sequence[dict]) -> dict:
    """Summarize MPM handoff table for 3-body pinch births (all + alpha_pinch > 120 deg subset)."""
    n_tot = len(tuples)
    opp = [t for t in tuples if t['alpha_pinch_deg'] > 120.0]

    def _pack(sub: Sequence[dict]) -> dict:
        return {
            'count': len(sub),
            'v_n_se_am': summary_quantiles([t['v_n_se_am'] for t in sub]),
            'v_t_se_am': summary_quantiles([t['v_t_se_am'] for t in sub]),
            'v_n_se_wall': summary_quantiles([t['v_n_se_wall'] for t in sub]),
            'v_t_se_wall': summary_quantiles([t['v_t_se_wall'] for t in sub]),
            'si_se_am': summary_quantiles([t['si_se_am'] for t in sub]),
            'si_se_wall': summary_quantiles([t['si_se_wall'] for t in sub]),
            'si_pair_sum': summary_quantiles([t['si_pair_sum'] for t in sub]),
            'alpha_pinch_deg': summary_quantiles([t['alpha_pinch_deg'] for t in sub]),
        }

    return {
        'total_births': n_tot,
        'opposing_gt120_count': len(opp),
        'opposing_gt120_frac': (len(opp) / n_tot) if n_tot > 0 else None,
        'all': _pack(tuples),
        'opposing_gt120': _pack(opp),
    }


# === Dry gate evaluator (S1A-0, D1-T1..D1-T4, Rows 1-2 of §5-4) ===

def evaluate_dry(bundle_dir: Path, np_list: Tuple[int, ...] = DRY_NP_LIST) -> dict:
    """Evaluate S1A-0 dry gate (1k + 10k) and classify S1A_0_DRY_PASS / S1A_DRY_BUDGET_EXCEEDED / S1A_HOLD."""
    manifest_p = bundle_dir / 's1a_manifest.json'
    if not manifest_p.exists():
        return {'mode': 'dry', 'disposition': 'S1A_HOLD', 'rule_row': 1, 'error': 'MISSING_MANIFEST'}
    manifest = json.loads(manifest_p.read_text(encoding='utf-8'))

    # D1-T3: segregated initial state + static overlap ceiling
    ist = manifest.get('init_stats', {})
    coh = manifest.get('cohesion', {})
    d1_t3 = (
        ist.get('n_total') == N_TOTAL
        and ist.get('initial_am_se_contacts') == 0
        and ist.get('initial_se_se_overlaps') == 0
        and (ist.get('min_am_se_surface_gap_m', 0.0) >= MIN_AM_SE_SURF_GAP - 1e-12)
        and all(coh[c]['max_static_overlap_over_r'] < STATIC_OVL_CEILING for c in ('U', 'C', 'N0') if c in coh)
    )

    disk_free_p = bundle_dir / 'disk_free_bytes.txt'
    disk_free_bytes = int(disk_free_p.read_text().strip()) if disk_free_p.exists() else None

    runs: Dict[str, dict] = {}
    any_t123_pass = False
    best_np = None
    best_sps = -1.0

    for np_v in np_list:
        d1k = bundle_dir / f'S1A-0_1k_np{np_v}'
        d10k = bundle_dir / f'S1A-0_10k_np{np_v}'
        if not (d1k.is_dir() and d10k.is_dir()):
            runs[f'np{np_v}'] = {'status': 'MISSING_DIR'}
            continue

        def _read_rc_el(rdir: Path, exp_steps: int) -> Tuple[Optional[int], Optional[float], dict]:
            rc = int((rdir / 'exit_rc.txt').read_text().strip()) if (rdir / 'exit_rc.txt').exists() else None
            el = float((rdir / 'elapsed_s.txt').read_text().strip()) if (rdir / 'elapsed_s.txt').exists() else None
            lh = check_log_health(rdir / 'log.s1a', exp_steps) if (rdir / 'log.s1a').exists() else {'has_error': True}
            return rc, el, lh

        rc1, el1, lh1 = _read_rc_el(d1k, DRY_1K_STEPS)
        rc10, el10, lh10 = _read_rc_el(d10k, DRY_10K_STEPS)
        f1 = parse_forces_file(d1k / 'post' / 'forces.txt') if (d1k / 'post' / 'forces.txt').exists() else []
        f10 = parse_forces_file(d10k / 'post' / 'forces.txt') if (d10k / 'post' / 'forces.txt').exists() else []

        d1_t1 = (
            rc1 == 0 and rc10 == 0
            and (not lh1.get('has_error')) and (not lh10.get('has_error'))
            and bool(lh1.get('atoms_preserved')) and bool(lh10.get('atoms_preserved'))
            and bool(lh1.get('reached_final_step')) and bool(lh10.get('reached_final_step'))
            and bool(lh1.get('zero_dangerous_builds')) and bool(lh10.get('zero_dangerous_builds'))
            and len(f1) == (DRY_1K_STEPS // AVE_EVERY)
            and len(f10) == (DRY_10K_STEPS // AVE_EVERY)
        )

        # D1-T2 on 10k probe (S1X-06: requires >= 10 positive pp AND >= 10 positive pw contacts!)
        ba_p = d10k / 'post' / 'burst_dry_atoms.liggghts'
        pp_p = d10k / 'post' / 'burst_dry_pp.liggghts'
        pw_p = d10k / 'post' / 'burst_dry_pw.liggghts'
        burst10 = None
        d1_t2 = False
        if ba_p.exists() and pp_p.exists() and pw_p.exists():
            try:
                burst10 = analyze_burst_window(
                    ba_p, pp_p, pw_p, rpm=2000,
                    expected_samples=DRY_10K_BURST_LEN // BURST_EVERY + 1,
                )
                d1_t2 = (
                    burst10['samples_seen'] == burst10['samples_expected']
                    and burst10['has_ft_cols']
                    and burst10['pw16_layout'] in ('ft_before_delta', 'delta_before_ft')
                    and burst10['pp_positive_rows'] >= DRY_MIN_POS_CONTACTS
                    and burst10['pw_positive_rows'] >= DRY_MIN_POS_CONTACTS
                    and burst10['pp_delta_max_diff_m'] <= 1e-6
                    and burst10['pw_delta_max_diff_m'] <= 1e-6
                    and burst10['pw_orth_max'] <= 1e-2
                )
            except Exception as exc:  # noqa: BLE001
                burst10 = {'error': str(exc)}

        # D1-T4: projected 3,540,000-step wallclock <= 36 h/arm AND projected 5-arm disk <= 50% free
        sps10 = (DRY_10K_STEPS / el10) if (el10 and el10 > 0.0) else None
        proj_h_per_arm = (TOTAL_STEPS / sps10 / 3600.0) if sps10 else None
        # Exact measured burst size for 1 window (201 samples) -> 5 windows + 101 snapshots + overhead
        burst_1win_bytes = sum(p.stat().st_size for p in (ba_p, pp_p, pw_p) if p.exists())
        snap_dry_p = d10k / 'post' / 'snap_dry.liggghts'
        snap_1frame_bytes = (snap_dry_p.stat().st_size / 3.0) if snap_dry_p.exists() else 0.0  # steps 0, 5000, 10000
        proj_bytes_per_arm = int(round(5.0 * burst_1win_bytes + 101.0 * snap_1frame_bytes + 6e6))
        proj_5arm_bytes = 5 * proj_bytes_per_arm
        disk_ok = (
            disk_free_bytes is not None
            and disk_free_bytes > 0
            and proj_5arm_bytes <= DRY_DISK_FREE_MAX_FRAC * disk_free_bytes
        )
        time_ok = (sps10 is not None) and (sps10 >= DRY_MIN_SPS)
        d1_t4 = bool(time_ok and disk_ok)

        if d1_t1 and d1_t2 and d1_t3:
            any_t123_pass = True
            if d1_t4 and sps10 is not None and sps10 > best_sps:
                best_sps = sps10
                best_np = np_v

        runs[f'np{np_v}'] = {
            'rc_1k': rc1, 'elapsed_1k_s': el1,
            'rc_10k': rc10, 'elapsed_10k_s': el10,
            'sps_10k': sps10,
            'projected_h_per_arm': proj_h_per_arm,
            'measured_1win_burst_bytes': burst_1win_bytes,
            'projected_gb_per_arm': proj_bytes_per_arm / 1e9,
            'projected_gb_5arms': proj_5arm_bytes / 1e9,
            'disk_free_gb': (disk_free_bytes / 1e9) if disk_free_bytes is not None else None,
            'burst_10k': None if burst10 is None else {k: v for k, v in burst10.items() if not k.startswith('raw_')},
            'gates': {'D1-T1': d1_t1, 'D1-T2': d1_t2, 'D1-T3': d1_t3, 'D1-T4': d1_t4,
                      'D1-T4_time': time_ok, 'D1-T4_disk': disk_ok},
        }

    # §5-4 Rows 1-2 mutually exclusive dry disposition
    if best_np is not None:
        disp, row_id = 'S1A_0_DRY_PASS', 0
    elif any_t123_pass:
        disp, row_id = 'S1A_DRY_BUDGET_EXCEEDED', 2
    else:
        disp, row_id = 'S1A_HOLD', 1

    return {
        'mode': 'dry',
        'disposition': disp,
        'rule_row': row_id,
        'recommended_np': best_np,
        'D1-T3': d1_t3,
        'disk_free_bytes': disk_free_bytes,
        'runs': runs,
    }


# === Production evaluator (S1A-1..5, S1-T1..T5, S1-P1..P4, 7-row §5-4) ===

def evaluate_prod_arm(arm_id: str, arm_dir: Path, manifest: dict) -> dict:
    cfg = ARMS[arm_id]
    rpm = cfg['rpm']
    omega = 2.0 * math.pi * rpm / 60.0
    sg = scraper_geometry()
    undef: List[str] = []

    deck_p = arm_dir / 'in.s1a'
    deck_sha_match = deck_p.exists() and (sha256_file(deck_p) == manifest['arms'][arm_id]['deck_sha256'])
    rc = int((arm_dir / 'exit_rc.txt').read_text().strip()) if (arm_dir / 'exit_rc.txt').exists() else None
    el_p = arm_dir / 'elapsed_s.txt'
    elapsed_s = float(el_p.read_text().strip()) if el_p.exists() else None
    lh = check_log_health(arm_dir / 'log.s1a', TOTAL_STEPS) if (arm_dir / 'log.s1a').exists() else {'has_error': True}

    t1a = (
        rc == 0
        and deck_sha_match
        and (not lh.get('has_error'))
        and bool(lh.get('atoms_preserved'))
        and bool(lh.get('reached_final_step'))
    )
    if elapsed_s is None:
        undef.append(f'{arm_id}:MISSING_ELAPSED_S')
        t1b = False
    else:
        t1b = (elapsed_s / 3600.0) <= PROD_WALLCLOCK_LIMIT_H

    # 1. Forces (S1-T3 macro spike + S1-T5 half trend)
    frc_p = arm_dir / 'post' / 'forces.txt'
    if not frc_p.exists():
        undef.append(f'{arm_id}:MISSING_FORCES')
        forces = []
    else:
        forces = parse_forces_file(frc_p)

    fn_eval = [r['F_n_net'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    ft_eval = [r['F_t_net'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    tau_eval = [r['tau_z'] for r in forces if HALF_STEPS < r['step'] <= TOTAL_STEPS]
    mid_step = HALF_STEPS + (TOTAL_STEPS - HALF_STEPS) // 2
    fn_h1 = [r['F_n_net'] for r in forces if HALF_STEPS < r['step'] <= mid_step]
    fn_h2 = [r['F_n_net'] for r in forces if mid_step < r['step'] <= TOTAL_STEPS]

    fn_med = percentile_sorted(sorted(fn_eval), 50.0)
    fn_p999 = percentile_sorted(sorted(fn_eval), 99.9)
    if fn_med is None or fn_med <= 0.0:
        undef.append(f'{arm_id}:UNDEFINED_NONPOSITIVE_FN_MED')
        spike_ratio = None
        t3_spike_ok = False
    else:
        spike_ratio = fn_p999 / fn_med if fn_p999 is not None else None
        t3_spike_ok = (spike_ratio is not None) and (spike_ratio <= 15.0)

    fn_h1_mean = (sum(fn_h1) / len(fn_h1)) if fn_h1 else 0.0
    fn_h2_mean = (sum(fn_h2) / len(fn_h2)) if fn_h2 else 0.0
    fn_half_sym, fn_half_status = symmetric_rel_diff_status(fn_h1_mean, fn_h2_mean)
    pm_mean = (abs((sum(tau_eval) / len(tau_eval)) * omega) / M_TOTAL_THEORY) if tau_eval else None

    # 2. Phase 2 snapshots (exact 50 frames k=1..50, S1X-02 / S1X-06)
    eval_snap_p = arm_dir / 'post' / 'snap_eval.liggghts'
    pair_sets: List[Set[Tuple[int, int]]] = []
    f_inst_series: List[float] = []
    f_clus_series: List[float] = []
    clus_med_series: List[float] = []
    clus_max_series: List[int] = []
    f_wall_ch_series: List[float] = []
    f_wall_fix_series: List[float] = []
    mean_speeds: List[float] = []
    am_ids_ref: List[int] = []

    if not eval_snap_p.exists():
        undef.append(f'{arm_id}:MISSING_SNAP_EVAL')
    else:
        for st, _, atoms in iter_atom_dump(eval_snap_p):
            if st <= HALF_STEPS or st > TOTAL_STEPS:
                continue
            fr = extract_frame_contacts_and_stats(atoms, rpm=rpm, sg=sg)
            if not am_ids_ref:
                am_ids_ref = fr['am_ids']
            pair_sets.append(fr['am_se_pairs'])
            f_inst_series.append(fr['f_inst'])
            f_clus_series.append(fr['f_se_cluster'])
            if fr['cluster_median_size'] is not None:
                clus_med_series.append(fr['cluster_median_size'])
            clus_max_series.append(fr['cluster_max_size'])
            f_wall_ch_series.append(fr['f_wall_stuck_chamber'])
            f_wall_fix_series.append(fr['f_wall_near_slow_fixed'])
            mean_speeds.append(fr['mean_speed_m_s'])

    if len(pair_sets) != 50:
        undef.append(f'{arm_id}:BAD_EVAL_SNAP_COUNT_{len(pair_sets)}')

    pers = evaluate_persistence_sequence(pair_sets, am_ids_ref, N_SE, m_values=(2, 4, 7))
    max_stall_len, stall_ge10 = max_consecutive_stall_frames(mean_speeds, rpm=rpm)
    t3 = bool(t3_spike_ok and stall_ge10 == 0)

    # 3. 5 Burst windows (k=0..200)
    win_summaries = []
    all_se_am_vn: List[float] = []
    all_se_am_vn_abs: List[float] = []
    all_se_am_vt: List[float] = []
    all_se_am_si: List[float] = []
    all_se_se_vn: List[float] = []
    all_se_se_si: List[float] = []
    all_se_wall_vn: List[float] = []
    all_se_wall_vt: List[float] = []
    all_se_wall_si: List[float] = []
    all_pinch_tuples: List[dict] = []
    all_act_dd: List[float] = []
    all_act_dd_se_se: List[float] = []
    all_act_dd_se_am: List[float] = []
    all_act_dd_am_am: List[float] = []
    all_act_dd_se_wall: List[float] = []
    all_act_dd_am_wall: List[float] = []
    all_dur_se_se: List[int] = []
    all_dur_se_am: List[int] = []

    z_se_am = {1: 0, 2: 0, 3: 0, 4: 0}
    z_se_se = {1: 0, 2: 0, 3: 0, 4: 0}
    z_se_wall = {1: 0, 2: 0, 3: 0, 4: 0}
    z_pinch = {1: 0, 2: 0, 3: 0, 4: 0}
    pinch_unique_se_tot = 0
    pinch_rc_tot = 0
    se_se_rc_tot = 0
    se_am_rc_tot = 0
    inner_fn_tot = 0.0
    inner_ft_tot = 0.0

    for wi in range(1, 6):
        ba_p = arm_dir / 'post' / f'burst_w{wi}_atoms.liggghts'
        pp_p = arm_dir / 'post' / f'burst_w{wi}_pp.liggghts'
        pw_p = arm_dir / 'post' / f'burst_w{wi}_pw.liggghts'
        if not (ba_p.exists() and pp_p.exists() and pw_p.exists()):
            undef.append(f'{arm_id}:MISSING_BURST_W{wi}')
            continue
        w = analyze_burst_window(ba_p, pp_p, pw_p, rpm=rpm, expected_samples=BURST_LEN // BURST_EVERY + 1)
        if w['samples_seen'] != w['samples_expected']:
            undef.append(f'{arm_id}:BAD_BURST_SAMPLES_W{wi}')
        all_se_am_vn.extend(w['raw_se_am_vn'])
        all_se_am_vn_abs.extend(w['raw_se_am_vn_abs'])
        all_se_am_vt.extend(w['raw_se_am_vt'])
        all_se_am_si.extend(w['raw_se_am_si'])
        all_se_se_vn.extend(w['raw_se_se_vn'])
        all_se_se_si.extend(w['raw_se_se_si'])
        all_se_wall_vn.extend(w['raw_se_wall_vn'])
        all_se_wall_vt.extend(w['raw_se_wall_vt'])
        all_se_wall_si.extend(w['raw_se_wall_si'])
        all_pinch_tuples.extend(w['raw_pinch_tuples'])
        all_act_dd.extend(w['raw_act_dd_all'])
        all_act_dd_se_se.extend(w['raw_act_dd_se_se'])
        all_act_dd_se_am.extend(w['raw_act_dd_se_am'])
        all_act_dd_am_am.extend(w['raw_act_dd_am_am'])
        all_act_dd_se_wall.extend(w['raw_act_dd_se_wall'])
        all_act_dd_am_wall.extend(w['raw_act_dd_am_wall'])
        all_dur_se_se.extend(w['raw_dur_se_se'])
        all_dur_se_am.extend(w['raw_dur_se_am'])
        for z in (1, 2, 3, 4):
            z_se_am[z] += w['births_se_am_zone'][z]
            z_se_se[z] += w['births_se_se_zone'][z]
            z_se_wall[z] += w['births_se_wall_zone'][z]
            z_pinch[z] += w['births_pinch_zone'][z]
        pinch_unique_se_tot += w['births_pinch_unique_se']
        pinch_rc_tot += w['pinch_right_censored']
        se_se_rc_tot += w['se_se_right_censored']
        se_am_rc_tot += w['se_am_right_censored']
        inner_fn_tot += w['inner_fn_loc_sum']
        inner_ft_tot += w['inner_ft_loc_sum']
        win_summaries.append({k: v for k, v in w.items() if not k.startswith('raw_')})

    # S1-T2: active overlap p99 <= 1.0 % (sample count > 0 required)
    ov_all = summary_quantiles(all_act_dd)
    if ov_all['count'] == 0:
        undef.append(f'{arm_id}:UNDEFINED_EMPTY_OVERLAP')
        t2 = False
    else:
        t2 = bool(ov_all['p99'] is not None and ov_all['p99'] <= 1.0)

    # S1-T4: SE-SE and SE-AM_P median durations both >= 2 frames (count > 0 required)
    dur_med_se_se = percentile_sorted(sorted(float(x) for x in all_dur_se_se), 50.0)
    dur_med_se_am = percentile_sorted(sorted(float(x) for x in all_dur_se_am), 50.0)
    if dur_med_se_se is None or dur_med_se_am is None:
        undef.append(f'{arm_id}:UNDEFINED_NO_BIRTH')
        t4 = False
    else:
        t4 = bool(dur_med_se_se >= 2.0 and dur_med_se_am >= 2.0)

    if inner_ft_tot <= 0.0:
        local_fn_ft_ratio = None
        local_fn_ft_status = 'UNDEFINED_ZERO_FT_LOC'
    else:
        local_fn_ft_ratio = inner_fn_tot / inner_ft_tot
        local_fn_ft_status = 'OK'

    p4_se_am_z12 = z_se_am[1] + z_se_am[2]
    p4_se_wall_z12 = z_se_wall[1] + z_se_wall[2]
    p4_pinch_z12 = z_pinch[1] + z_pinch[2]

    m4 = pers['by_m']['4']['full']
    p3_ok = (
        m4['mean_Z'] is not None
        and m4['fano_status'] in ('OK', 'UNDEFINED_ZERO_MEAN_Z')
        and m4['zero_coated_frac'] is not None
        and m4['theta_disc_mean'] is not None
        and local_fn_ft_status in ('OK', 'UNDEFINED_ZERO_FT_LOC')
    )
    if not p3_ok:
        undef.append(f'{arm_id}:P3_MISSING')

    return {
        'arm_id': arm_id,
        'rpm': rpm,
        'coh_set': cfg['coh_set'],
        'elapsed_s': elapsed_s,
        'elapsed_h': (elapsed_s / 3600.0) if elapsed_s is not None else None,
        'undefined_flags': undef,
        'gates': {
            'S1-T1a': t1a,
            'S1-T1b': t1b,
            'S1-T2': t2,
            'S1-T3': t3,
            'S1-T4': t4,
            'S1-P3_arm': p3_ok,
            'S1-P4_arm': (p4_se_am_z12 >= 100 and p4_se_wall_z12 >= 100 and p4_pinch_z12 >= 100),
            'deck_sha_match': deck_sha_match,
        },
        'macro': {
            'F_n_net_mean': (sum(fn_eval) / len(fn_eval)) if fn_eval else None,
            'F_t_net_mean': (sum(ft_eval) / len(ft_eval)) if ft_eval else None,
            'F_n_net_median': fn_med,
            'F_n_net_p99_9': fn_p999,
            'F_n_spike_ratio': spike_ratio,
            'F_n_half_sym_rel_diff': fn_half_sym,
            'F_n_half_sym_rel_status': fn_half_status,
            'P_m_W_per_kg': pm_mean,
            'local_Fn_over_Ft_InnerPiece': local_fn_ft_ratio,
            'local_Fn_over_Ft_status': local_fn_ft_status,
        },
        'snapshots': {
            'eval_frames': len(pair_sets),
            'f_inst_mean': (sum(f_inst_series) / len(f_inst_series)) if f_inst_series else None,
            'f_se_cluster_mean': (sum(f_clus_series) / len(f_clus_series)) if f_clus_series else None,
            'cluster_median_size_mean': (sum(clus_med_series) / len(clus_med_series)) if clus_med_series else None,
            'cluster_max_size_max': max(clus_max_series) if clus_max_series else 0,
            'f_wall_stuck_chamber_mean': (sum(f_wall_ch_series) / len(f_wall_ch_series)) if f_wall_ch_series else None,
            'f_wall_near_slow_fixed_mean': (sum(f_wall_fix_series) / len(f_wall_fix_series)) if f_wall_fix_series else None,
            'max_consecutive_stall_frames': max_stall_len,
            'stall_runs_ge10': stall_ge10,
            'persistence': pers,
        },
        'burst': {
            'se_am_vn': summary_quantiles(all_se_am_vn),
            'se_am_vn_abs': summary_quantiles(all_se_am_vn_abs),
            'se_am_vt': summary_quantiles(all_se_am_vt),
            'se_am_si': summary_quantiles(all_se_am_si),
            'se_se_vn': summary_quantiles(all_se_se_vn),
            'se_se_si': summary_quantiles(all_se_se_si),
            'se_wall_vn': summary_quantiles(all_se_wall_vn),
            'se_wall_vt': summary_quantiles(all_se_wall_vt),
            'se_wall_si': summary_quantiles(all_se_wall_si),
            'births_se_am_zone': z_se_am,
            'births_se_se_zone': z_se_se,
            'births_se_wall_zone': z_se_wall,
            'births_pinch_zone': z_pinch,
            'zone12_counts': {
                'se_am': p4_se_am_z12,
                'se_wall': p4_se_wall_z12,
                'pinch': p4_pinch_z12,
            },
            'births_pinch_unique_se_total': pinch_unique_se_tot,
            'pinch_right_censored_total': pinch_rc_tot,
            'pinch_mpm_handoff': summarize_pinch_tuples(all_pinch_tuples),
            'overlap_d_all_pct': ov_all,
            'overlap_r_all_pct': summary_quantiles([2.0 * x for x in all_act_dd]),
            'overlap_d_decomp_pct': {
                'SE-SE': summary_quantiles(all_act_dd_se_se),
                'SE-AM_P': summary_quantiles(all_act_dd_se_am),
                'AM_P-AM_P': summary_quantiles(all_act_dd_am_am),
                'SE-wall': summary_quantiles(all_act_dd_se_wall),
                'AM_P-wall': summary_quantiles(all_act_dd_am_wall),
            },
            'duration_se_se_median': dur_med_se_se,
            'duration_se_se_right_censored': se_se_rc_tot,
            'duration_se_am_median': dur_med_se_am,
            'duration_se_am_right_censored': se_am_rc_tot,
            'windows': win_summaries,
        },
    }


def classify_prod_disposition(
    arms: Dict[str, dict],
    missing_required: bool = False,
) -> dict:
    """Pure mutually exclusive 5-row production classifier (§5-4 Rows 3-7, S1X-01 / S1X-07 / S1-R3..R4)."""
    undef: List[str] = []
    for aid in PROD_ALL_ARMS:
        if aid not in arms:
            missing_required = True
            undef.append(f'MISSING_ARM:{aid}')
        else:
            undef.extend(arms[aid].get('undefined_flags', []))

    if missing_required:
        return {
            'disposition': 'S1A_HOLD',
            'rule_row': 3,
            'undefined_flags': sorted(set(undef)),
            'gates': {'P1': False, 'P2': False, 'P3': False, 'P4': False},
        }

    all_t1a = all(arms[a]['gates']['S1-T1a'] for a in PROD_ALL_ARMS)
    all_t1b = all(arms[a]['gates']['S1-T1b'] for a in PROD_ALL_ARMS)
    all_t2 = all(arms[a]['gates']['S1-T2'] for a in PROD_ALL_ARMS)
    all_t3 = all(arms[a]['gates']['S1-T3'] for a in PROD_ALL_ARMS)
    all_t4 = all(arms[a]['gates']['S1-T4'] for a in PROD_ALL_ARMS)

    # S1-P1: U (S1A-3 > S1A-1) AND C (S1A-4 > S1A-2) strict increase on p50/p90/p99 of vn & SI, AND f_cluster decrease
    def _p1_pair(hi_id: str, lo_id: str) -> Tuple[bool, bool]:
        hi_vn = arms[hi_id]['burst']['se_am_vn']
        lo_vn = arms[lo_id]['burst']['se_am_vn']
        hi_si = arms[hi_id]['burst']['se_am_si']
        lo_si = arms[lo_id]['burst']['se_am_si']
        hi_cl = arms[hi_id]['snapshots']['f_se_cluster_mean']
        lo_cl = arms[lo_id]['snapshots']['f_se_cluster_mean']
        req = [hi_vn[q] for q in ('p50', 'p90', 'p99')] + [lo_vn[q] for q in ('p50', 'p90', 'p99')] + \
              [hi_si[q] for q in ('p50', 'p90', 'p99')] + [lo_si[q] for q in ('p50', 'p90', 'p99')] + [hi_cl, lo_cl]
        if any(v is None for v in req):
            return False, True  # missing
        ok = (
            all(hi_vn[q] > lo_vn[q] for q in ('p50', 'p90', 'p99'))
            and all(hi_si[q] > lo_si[q] for q in ('p50', 'p90', 'p99'))
            and (hi_cl < lo_cl)
        )
        return ok, False

    p1_u, p1_u_miss = _p1_pair('S1A-3', 'S1A-1')
    p1_c, p1_c_miss = _p1_pair('S1A-4', 'S1A-2')
    if p1_u_miss or p1_c_miss:
        undef.append('P1_MISSING')
    p1 = bool(p1_u and p1_c)

    # S1-P2 (S1X-07): MANDATORY high-speed C > N0 (S1A-4 > S1A-5) AND same-rpm C>U & f_cluster(C)<f_cluster(U)
    def _fpers4(aid: str) -> Optional[float]:
        return arms[aid]['snapshots']['persistence']['by_m']['4']['full']['f_pers_mean']

    fp = {a: _fpers4(a) for a in PROD_ALL_ARMS}
    fc = {a: arms[a]['snapshots']['f_se_cluster_mean'] for a in PROD_ALL_ARMS}
    if any(fp[a] is None for a in PROD_ALL_ARMS) or any(fc[a] is None for a in PROD_CORE_ARMS):
        undef.append('P2_MISSING')
        p2_null = False
        p2_1000 = False
        p2_2000 = False
        p2 = False
    else:
        p2_null = bool(fp['S1A-4'] > fp['S1A-5'])
        p2_1000 = bool((fp['S1A-2'] > fp['S1A-1']) and (fc['S1A-2'] < fc['S1A-1']))
        p2_2000 = bool((fp['S1A-4'] > fp['S1A-3']) and (fc['S1A-4'] < fc['S1A-3']))
        p2 = bool(p2_null and (p2_1000 or p2_2000))

    # S1-P3: all 5 arms complete
    p3 = all(arms[a]['gates']['S1-P3_arm'] for a in PROD_ALL_ARMS)
    if not p3:
        undef.append('P3_MISSING')

    # S1-P4 (S1X-03): each of the 4 core arms independently has >= 100 unique births in Zone 1 U Zone 2
    p4 = all(arms[a]['gates']['S1-P4_arm'] for a in PROD_CORE_ARMS)

    undef_sorted = sorted(set(undef))

    # Mutually exclusive first-match cascade (§5-4 Rows 3..7)
    if missing_required or bool(undef_sorted) or (not all_t1a) or (not all_t2) or (not all_t4):
        disp, row_id = 'S1A_HOLD', 3
    elif (not all_t1b) or (not all_t3):
        disp, row_id = 'S1A_PIVOT_HOST_TO_MPM', 4
    elif p1 and p2 and p3 and p4:
        disp, row_id = 'S1A_PASS', 5
    elif p1 and p3 and p4 and (not p2):
        disp, row_id = 'S1A_COHESION_OR_TIME_TUNING', 6
    else:
        disp, row_id = 'S1A_HOLD', 7

    return {
        'disposition': disp,
        'rule_row': row_id,
        'undefined_flags': undef_sorted,
        'gates': {
            'S1-T1a_all': all_t1a,
            'S1-T1b_all': all_t1b,
            'S1-T2_all': all_t2,
            'S1-T3_all': all_t3,
            'S1-T4_all': all_t4,
            'S1-P1': p1, 'S1-P1_U': p1_u, 'S1-P1_C': p1_c,
            'S1-P2': p2, 'S1-P2_null_high': p2_null, 'S1-P2_1000': p2_1000, 'S1-P2_2000': p2_2000,
            'S1-P3': p3,
            'S1-P4': p4,
        },
    }


def evaluate_prod(bundle_dir: Path) -> dict:
    manifest_p = bundle_dir / 's1a_manifest.json'
    if not manifest_p.exists():
        return {'mode': 'prod', 'disposition': 'S1A_HOLD', 'rule_row': 3, 'undefined_flags': ['MISSING_MANIFEST']}
    manifest = json.loads(manifest_p.read_text(encoding='utf-8'))

    arms_out: Dict[str, dict] = {}
    missing = False
    for aid in PROD_ALL_ARMS:
        adir = bundle_dir / aid
        if not adir.is_dir():
            missing = True
            continue
        arms_out[aid] = evaluate_prod_arm(aid, adir, manifest)

    verdict = classify_prod_disposition(arms_out, missing_required=missing)
    return {
        'mode': 'prod',
        **verdict,
        'arms': arms_out,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description='Stage S1-A 2-phase cohesive MF DEM observer and evaluator.')
    ap.add_argument('--bundle', required=True, help='Bundle root directory containing s1a_manifest.json')
    ap.add_argument('--mode', choices=('dry', 'prod'), required=True)
    ap.add_argument('--out', help='Optional JSON output report path')
    args = ap.parse_args()

    bdir = Path(args.bundle)
    report = evaluate_dry(bdir) if args.mode == 'dry' else evaluate_prod(bdir)
    txt = json.dumps(report, indent=2, ensure_ascii=False) + '\n'
    if args.out:
        Path(args.out).write_text(txt, encoding='utf-8', newline='\n')
    print(f"STAGE_S1A_{args.mode.upper()}_DISPOSITION={report['disposition']} (rule_row={report.get('rule_row')})")
    if args.mode == 'dry':
        print(f"  recommended_np={report.get('recommended_np')}  D1-T3={report.get('D1-T3')}")
    else:
        print(f"  undefined_flags={report.get('undefined_flags')}  gates={report.get('gates')}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
