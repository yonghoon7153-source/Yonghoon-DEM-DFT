#!/usr/bin/env python3
"""Slim Plan A — Step A-2 driver and reader (Stage 3b moving rigid AM + soft SE + U7(a)).

DEVELOPMENT_DATA_ONLY. Wraps the byte-pinned registration driver and its 7
byte-pinned source files WITHOUT modifying a single byte of any pinned file.

Implements the 2D prototype of the 3D Stage 5 architecture (A + A'-0 vs A'):
  1. `generate_loose_polydisperse_packing`: deterministic zero-overlap growth
     generator for loose polydisperse beds (Phi0 = 0.70, radii in [0.8, 1.2],
     exact target soft area fraction kappa = 1.0 or 0.20).
  2. `RigidBodies` + `project_rigid_se_contacts` (A'-0 unilateral Bardenhagen
     rigid-SE grid contact with exact linear/angular momentum conservation &
     non-increasing kinetic energy, plus test-only bilateral negative control).
  3. `project_rigid_rigid_and_walls`: DEM sequential-impulse inelastic Coulomb
     contact for moving rigid AM-AM and unilateral AM-wall (recording AM vs SE
     bottom/top wall load shares separately).
  4. `run_u7a_arm`: G2 two-disk lateral push-off (moving rigid AM upper disk
     over plastic SE lower disk, A'-0 vs Bilateral-AM negative control).
  5. `run_3b_arm` + evaluators: loose polydisperse compaction for kappa = 1.0
     (S vs F(0.5) vs F(0)) and kappa = 0.20 (A(0.5) vs F(0.5) vs F(0) vs A(0)
     with optional post-compaction unloading), O10 non-affine rearrangement,
     CB20 band check (Phi_d & Phi_m), and AM load-share / rotation tracking.
"""
import argparse
import csv
from dataclasses import dataclass
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import sys
import tempfile
import time
from types import SimpleNamespace

import numpy as np


REPO = Path(__file__).resolve().parents[1]
DRIVER_PATH = REPO / "docs" / "reviews" / "suyoung_next_registrations_20261125" / "driver" / "driver.py"
STEP1_PATH = REPO / "scripts" / "suyoung_planA_step1_driver.py"
LABEL = "DEVELOPMENT_DATA_ONLY"
THETA_MPA = 0.008
U7_POWER_MPA = 0.040
CB20_BAND_K1 = (0.94, 1.00)
CB20_BAND_K02 = (0.83, 0.91)


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


driver = _load_module("suyoung_pinned_reg_driver_s2", DRIVER_PATH)
step1 = _load_module("suyoung_step1_for_s2", STEP1_PATH)


def load_engine(root=REPO):
    return driver.Engine(root)


# ---------------------------------------------------------------------------
# 1. Loose Polydisperse Asymmetric Packing Generator (Phi0 = 0.70)
# ---------------------------------------------------------------------------

def generate_loose_polydisperse_packing(
    n_disks=64,
    kappa_target=0.20,
    phi0_target=0.70,
    radius_ratio_range=(0.8, 1.2),
    lo=0.15,
    width=0.70,
    seed=101,
):
    """Generate a deterministic, strictly non-overlapping polydisperse 2D disk packing."""
    if n_disks < 4 or not (0.0 < phi0_target < 0.78):
        raise ValueError("invalid n_disks or phi0_target")
    if not (0.0 <= kappa_target <= 1.0):
        raise ValueError("kappa_target must be in [0, 1]")

    rng = np.random.default_rng(int(seed))
    u = rng.uniform(radius_ratio_range[0], radius_ratio_range[1], size=n_disks)
    area_target = phi0_target * (width * width)
    scale = math.sqrt(area_target / float(np.sum(np.pi * u * u)))
    radii = u * scale
    r_mean = scale
    areas = np.pi * radii * radii
    total_area = float(np.sum(areas))

    # Assign soft SE (~is_rigid) vs rigid AM (is_rigid) to match kappa_target closely
    if kappa_target >= 1.0 - 1e-12:
        is_rigid = np.zeros(n_disks, dtype=bool)
    elif kappa_target <= 1e-12:
        is_rigid = np.ones(n_disks, dtype=bool)
    else:
        perm = rng.permutation(n_disks)
        soft_target = kappa_target * total_area
        best_mask = np.zeros(n_disks, dtype=bool)
        acc = 0.0
        for idx in perm:
            if acc + areas[idx] <= soft_target or abs((acc + areas[idx]) - soft_target) < abs(acc - soft_target):
                best_mask[idx] = True
                acc += areas[idx]
        if not np.any(best_mask):
            best_mask[perm[0]] = True
        if np.all(best_mask):
            best_mask[perm[-1]] = False
        is_rigid = ~best_mask

    # Overdamped Lubachevsky-Stillinger growth from s=0.45 -> 1.00 (up to 8 deterministic restarts)
    r_max = float(np.max(radii))
    margin = 1e-6 * r_mean
    centers = None
    raw_ov = math.inf

    for _attempt in range(8):
        centers = np.column_stack((
            rng.uniform(lo + 0.5 * r_max, lo + width - 0.5 * r_max, size=n_disks),
            rng.uniform(lo + 0.5 * r_max, lo + width - 0.5 * r_max, size=n_disks),
        ))

        def relax(s_factor, max_iters):
            r_eff = s_factor * radii
            r_sum_mat = r_eff[:, None] + r_eff[None, :] + margin
            for _ in range(max_iters):
                np.clip(centers[:, 0], lo + r_eff + 0.5 * margin, lo + width - r_eff - 0.5 * margin, out=centers[:, 0])
                np.clip(centers[:, 1], lo + r_eff + 0.5 * margin, lo + width - r_eff - 0.5 * margin, out=centers[:, 1])
                diff = centers[:, None, :] - centers[None, :, :]
                dist = np.linalg.norm(diff, axis=2)
                np.fill_diagonal(dist, 1e9)
                ov = r_sum_mat - dist
                if float(np.max(ov)) <= 0.0:
                    return True
                mask = ov > 0.0
                inv_d = np.where(mask, 1.0 / np.maximum(dist, 1e-12), 0.0)
                push = (0.45 * np.maximum(ov, 0.0) * inv_d)[:, :, None] * diff
                centers[:] += np.sum(push, axis=1)
            return False

        for s_factor in np.linspace(0.45, 1.0, 24):
            relax(float(s_factor), 250)
        ok = relax(1.0, 3000)
        if not ok:
            r_sum_raw = radii[:, None] + radii[None, :]
            for _ in range(3000):
                np.clip(centers[:, 0], lo + radii, lo + width - radii, out=centers[:, 0])
                np.clip(centers[:, 1], lo + radii, lo + width - radii, out=centers[:, 1])
                diff = centers[:, None, :] - centers[None, :, :]
                dist = np.linalg.norm(diff, axis=2)
                np.fill_diagonal(dist, 1e9)
                ov = r_sum_raw - dist
                if float(np.max(ov)) <= 1e-12:
                    break
                inv_d = np.where(ov > 0.0, 1.0 / np.maximum(dist, 1e-12), 0.0)
                centers[:] += np.sum((0.45 * np.maximum(ov, 0.0) * inv_d)[:, :, None] * diff, axis=1)

        np.clip(centers[:, 0], lo + radii, lo + width - radii, out=centers[:, 0])
        np.clip(centers[:, 1], lo + radii, lo + width - radii, out=centers[:, 1])
        diff = centers[:, None, :] - centers[None, :, :]
        dist = np.linalg.norm(diff, axis=2)
        np.fill_diagonal(dist, 1e9)
        raw_ov = float(np.max((radii[:, None] + radii[None, :]) - dist))
        if raw_ov <= 1e-11:
            break
    if raw_ov > 1e-11:
        raise RuntimeError(f"packing failed to clear overlap after restarts: max_overlap={raw_ov:.3e}")

    kappa_actual = float(np.sum(areas[~is_rigid]) / total_area)
    return dict(
        centers=centers,
        radii=radii,
        is_rigid=is_rigid,
        lo=float(lo),
        width=float(width),
        r_mean=float(r_mean),
        r_min=float(np.min(radii)),
        r_max=float(np.max(radii)),
        phi0=float(total_area / (width * width)),
        kappa_actual=kappa_actual,
        n_disks=int(n_disks),
        n_se=int(np.count_nonzero(~is_rigid)),
        n_am=int(np.count_nonzero(is_rigid)),
        max_overlap=0.0 if raw_ov <= 0.0 else raw_ov,
        seed=int(seed),
        pack_sha256=driver.array_sha(centers, radii, is_rigid.astype(np.int64)),
    )


# ---------------------------------------------------------------------------
# 2. Moving Rigid Disks (AM) + Conservative A'-0 Rigid-SE & DEM AM-AM Contact
# ---------------------------------------------------------------------------

@dataclass
class RigidBodies:
    x: np.ndarray        # (n, 2)
    v: np.ndarray        # (n, 2)
    theta: np.ndarray    # (n,)
    omega: np.ndarray    # (n,)
    radius: np.ndarray   # (n,)
    mass: np.ndarray     # (n,)
    inertia: np.ndarray  # (n,)


def project_rigid_se_contacts(
    xy,
    mass,
    gv,
    rigid: RigidBodies,
    dt,
    grid,
    mu=0.5,
    bilateral=False,
    bonded_rigid_ids=None,
    n_sweeps=6,
):
    """Conservative A'-0 unilateral (or test-only bilateral) rigid-disk to SE-node contact.

    Uses exact lever arm d_vec = p_k - X_r for rigid-point velocity and torque so
    linear momentum, angular momentum about origin, and kinetic energy non-increase
    hold to machine precision on every node-body update.
    """
    n_rig = len(rigid.radius)
    if n_rig == 0 or len(mass) == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_pairs=0)

    max_m = float(np.max(mass))
    if max_m <= 0.0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_pairs=0)
    active = np.flatnonzero(mass > 1e-14 * max_m)
    if len(active) == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_pairs=0)

    if bonded_rigid_ids is None:
        bonded_rigid_ids = set()

    h_cell = 1.0 / float(grid)
    pad = 1.5 * h_cell

    # Collect candidate (node_idx, rigid_idx) pairs within R_r + 1.5 h_cell
    cand_k = []
    cand_r = []
    cand_dx = []
    cand_dy = []
    cand_dist = []
    cand_allow = []
    cand_inv_n = []
    cand_inv_t = []
    cand_bonded = []

    xy_act = xy[active]
    m_act = mass[active]
    for r_idx in range(n_rig):
        rx, ry = float(rigid.x[r_idx, 0]), float(rigid.x[r_idx, 1])
        rad = float(rigid.radius[r_idx])
        cutoff = rad + pad
        dx = xy_act[:, 0] - rx
        dy = xy_act[:, 1] - ry
        d2 = dx * dx + dy * dy
        hits = np.flatnonzero(d2 <= cutoff * cutoff)
        if len(hits) == 0:
            continue
        inv_mr = 1.0 / float(rigid.mass[r_idx])
        inv_ir = 1.0 / float(rigid.inertia[r_idx])
        is_b = bool(bilateral and (r_idx in bonded_rigid_ids))
        for h_i in hits:
            k = int(active[h_i])
            dist = math.sqrt(float(d2[h_i]))
            if dist < 1e-12:
                nx, ny = 0.0, 1.0
                dist_eff = rad
            else:
                nx, ny = float(dx[h_i]) / dist, float(dy[h_i]) / dist
                dist_eff = dist
            inv_mk = 1.0 / float(m_act[h_i])
            gap = dist - rad
            allow = max(gap, 0.0) / dt
            cand_k.append(k)
            cand_r.append(r_idx)
            cand_dx.append(nx)
            cand_dy.append(ny)
            cand_dist.append(dist_eff)
            cand_allow.append(allow)
            cand_inv_n.append(inv_mk + inv_mr)
            cand_inv_t.append(inv_mk + inv_mr + (dist_eff * dist_eff) * inv_ir)
            cand_bonded.append(is_b)

    n_cand = len(cand_k)
    if n_cand == 0:
        return dict(jn_sum=0.0, jt_abs_sum=0.0, coulomb_excess=0.0, active_pairs=0)

    jn_acc = np.zeros(n_cand, dtype=float)
    jt_acc = np.zeros(n_cand, dtype=float)

    for _ in range(n_sweeps):
        for p in range(n_cand):
            k = cand_k[p]
            r = cand_r[p]
            nx, ny = cand_dx[p], cand_dy[p]
            tx, ty = -ny, nx
            dist = cand_dist[p]
            mk = float(mass[k])
            mr = float(rigid.mass[r])
            ir = float(rigid.inertia[r])

            # v_rig(p_k) = V_r + omega_r * (dist * t)
            vrx = float(rigid.v[r, 0]) + float(rigid.omega[r]) * (dist * tx)
            vry = float(rigid.v[r, 1]) + float(rigid.omega[r]) * (dist * ty)
            rel_x = float(gv[k, 0]) - vrx
            rel_y = float(gv[k, 1]) - vry

            # Normal projection
            v_n = rel_x * nx + rel_y * ny
            if cand_bonded[p]:
                djn = -v_n / cand_inv_n[p]
                jn_acc[p] += djn
            else:
                v_close = -v_n - cand_allow[p]
                jn_new = max(0.0, jn_acc[p] + v_close / cand_inv_n[p])
                djn = jn_new - jn_acc[p]
                jn_acc[p] = jn_new

            if djn != 0.0:
                gv[k, 0] += (djn / mk) * nx
                gv[k, 1] += (djn / mk) * ny
                rigid.v[r, 0] -= (djn / mr) * nx
                rigid.v[r, 1] -= (djn / mr) * ny

            # Tangential projection (orthogonal to normal)
            v_t = rel_x * tx + rel_y * ty
            if cand_bonded[p]:
                djt = -v_t / cand_inv_t[p]
                jt_acc[p] += djt
            else:
                lim = mu * jn_acc[p]
                if lim == 0.0:
                    jt_new = 0.0
                else:
                    jt_trial = jt_acc[p] - v_t / cand_inv_t[p]
                    jt_new = max(-lim, min(lim, jt_trial))
                djt = jt_new - jt_acc[p]
                jt_acc[p] = jt_new

            if djt != 0.0:
                gv[k, 0] += (djt / mk) * tx
                gv[k, 1] += (djt / mk) * ty
                rigid.v[r, 0] -= (djt / mr) * tx
                rigid.v[r, 1] -= (djt / mr) * ty
                rigid.omega[r] -= (dist * djt) / ir

    if bilateral:
        for p in range(n_cand):
            if jn_acc[p] > 0.0:
                bonded_rigid_ids.add(cand_r[p])

    excess = np.maximum(np.abs(jt_acc) - mu * np.maximum(jn_acc, 0.0), 0.0)
    return dict(
        jn_sum=float(np.sum(jn_acc)),
        jt_abs_sum=float(np.sum(np.abs(jt_acc))),
        coulomb_excess=float(np.sum(excess)),
        active_pairs=int(np.count_nonzero(jn_acc != 0.0)),
    )


def project_rigid_rigid_and_walls(
    rigid: RigidBodies,
    dt,
    lo,
    width,
    lid,
    wall_speed,
    mu=0.5,
    beta_pos=0.15,
    n_sweeps=8,
):
    """DEM sequential-impulse rigid-rigid Coulomb contact + unilateral frictionless walls.

    Returns (j_bot_AM, j_top_AM) — downward-positive top impulse, upward-positive floor impulse.
    """
    n_rig = len(rigid.radius)
    if n_rig == 0:
        return 0.0, 0.0

    # Precompute close rigid-rigid pairs
    pairs = []
    for a in range(n_rig):
        ra = float(rigid.radius[a])
        xa, ya = float(rigid.x[a, 0]), float(rigid.x[a, 1])
        for b in range(a + 1, n_rig):
            rb = float(rigid.radius[b])
            dx = float(rigid.x[b, 0]) - xa
            dy = float(rigid.x[b, 1]) - ya
            rsum = ra + rb
            cutoff = rsum + 0.5 * min(ra, rb)
            d2 = dx * dx + dy * dy
            if d2 <= cutoff * cutoff:
                dist = math.sqrt(d2)
                if dist < 1e-12:
                    nx, ny = 1.0, 0.0
                    dist_eff = rsum
                else:
                    nx, ny = dx / dist, dy / dist
                    dist_eff = dist
                la = dist_eff * (ra / rsum)
                lb = dist_eff * (rb / rsum)
                inv_ma, inv_mb = 1.0 / float(rigid.mass[a]), 1.0 / float(rigid.mass[b])
                inv_ia, inv_ib = 1.0 / float(rigid.inertia[a]), 1.0 / float(rigid.inertia[b])
                gap = dist - rsum
                allow = max(gap, 0.0) / dt
                bias = beta_pos * max(-gap, 0.0) / dt
                pairs.append((
                    a, b, nx, ny, la, lb,
                    inv_ma + inv_mb,
                    inv_ma + inv_mb + (la * la) * inv_ia + (lb * lb) * inv_ib,
                    allow, bias,
                ))

    jn_acc = np.zeros(len(pairs), dtype=float)
    jt_acc = np.zeros(len(pairs), dtype=float)
    j_bot_total = 0.0
    j_top_total = 0.0
    x_right = lo + width

    for _ in range(n_sweeps):
        # 1) Rigid-rigid contacts
        for p_idx, (a, b, nx, ny, la, lb, inv_n, inv_t, allow, bias) in enumerate(pairs):
            tx, ty = -ny, nx
            ma, mb = float(rigid.mass[a]), float(rigid.mass[b])
            ia, ib = float(rigid.inertia[a]), float(rigid.inertia[b])
            va_cx = float(rigid.v[a, 0]) + float(rigid.omega[a]) * (la * tx)
            va_cy = float(rigid.v[a, 1]) + float(rigid.omega[a]) * (la * ty)
            vb_cx = float(rigid.v[b, 0]) - float(rigid.omega[b]) * (lb * tx)
            vb_cy = float(rigid.v[b, 1]) - float(rigid.omega[b]) * (lb * ty)
            rel_x = va_cx - vb_cx
            rel_y = va_cy - vb_cy

            v_close = (rel_x * nx + rel_y * ny) - allow + bias
            jn_new = max(0.0, jn_acc[p_idx] + v_close / inv_n)
            djn = jn_new - jn_acc[p_idx]
            jn_acc[p_idx] = jn_new
            if djn != 0.0:
                rigid.v[a, 0] -= (djn / ma) * nx
                rigid.v[a, 1] -= (djn / ma) * ny
                rigid.v[b, 0] += (djn / mb) * nx
                rigid.v[b, 1] += (djn / mb) * ny

            v_slip = rel_x * tx + rel_y * ty
            lim = mu * jn_acc[p_idx]
            if lim == 0.0:
                jt_new = 0.0
            else:
                jt_new = max(-lim, min(lim, jt_acc[p_idx] + v_slip / inv_t))
            djt = jt_new - jt_acc[p_idx]
            jt_acc[p_idx] = jt_new
            if djt != 0.0:
                rigid.v[a, 0] -= (djt / ma) * tx
                rigid.v[a, 1] -= (djt / ma) * ty
                rigid.v[b, 0] += (djt / mb) * tx
                rigid.v[b, 1] += (djt / mb) * ty
                rigid.omega[a] -= (la * djt) / ia
                rigid.omega[b] -= (lb * djt) / ib

        # 2) Unilateral frictionless walls (floor, top lid, left, right)
        for r in range(n_rig):
            rad = float(rigid.radius[r])
            mr = float(rigid.mass[r])
            # Floor y = lo
            gap_b = (float(rigid.x[r, 1]) - rad) - lo
            if abs(gap_b) <= 1e-14:
                gap_b = 0.0
            req_vy_min = -max(gap_b, 0.0) / dt + beta_pos * max(-gap_b, 0.0) / dt
            if float(rigid.v[r, 1]) < req_vy_min:
                djb = mr * (req_vy_min - float(rigid.v[r, 1]))
                rigid.v[r, 1] = req_vy_min
                j_bot_total += djb
            # Top plate y = lid moving at v_plate = -wall_speed (unilateral U8!)
            gap_t = lid - (float(rigid.x[r, 1]) + rad)
            if abs(gap_t) <= 1e-14:
                gap_t = 0.0
            req_vy_max = -wall_speed + max(gap_t, 0.0) / dt - beta_pos * max(-gap_t, 0.0) / dt
            if float(rigid.v[r, 1]) > req_vy_max:
                djt_w = mr * (float(rigid.v[r, 1]) - req_vy_max)
                rigid.v[r, 1] = req_vy_max
                j_top_total += djt_w
            # Left wall x = lo
            gap_l = (float(rigid.x[r, 0]) - rad) - lo
            if abs(gap_l) <= 1e-14:
                gap_l = 0.0
            req_vx_min = -max(gap_l, 0.0) / dt + beta_pos * max(-gap_l, 0.0) / dt
            if float(rigid.v[r, 0]) < req_vx_min:
                rigid.v[r, 0] = req_vx_min
            # Right wall x = lo + width
            gap_r = x_right - (float(rigid.x[r, 0]) + rad)
            if abs(gap_r) <= 1e-14:
                gap_r = 0.0
            req_vx_max = max(gap_r, 0.0) / dt - beta_pos * max(-gap_r, 0.0) / dt
            if float(rigid.v[r, 0]) > req_vx_max:
                rigid.v[r, 0] = req_vx_max

    return j_bot_total, j_top_total


def apply_rigid_dem_forces(
    rigid: RigidBodies,
    dt,
    lo,
    width,
    lid,
    wall_speed,
    mu=0.5,
    k_n=50.0,
    zeta=0.7,
):
    """Vectorized stiff-DEM Hooke+viscous+Coulomb contact for rigid AM-AM and unilateral AM-wall.

    Avoids 1/dt Dirac spikes on rigid force chains while preserving exact linear and
    angular momentum conservation (lever arms l_a + l_b = dist) and strictly unilateral
    zero-tension walls. Returns (j_bot_AM, j_top_AM).
    """
    n_rig = len(rigid.radius)
    if n_rig == 0:
        return 0.0, 0.0

    fx = np.zeros(n_rig, dtype=float)
    fy = np.zeros(n_rig, dtype=float)
    tq = np.zeros(n_rig, dtype=float)

    # 1) Pairwise AM-AM contacts (i < j)
    if n_rig >= 2:
        ii, jj = np.triu_indices(n_rig, k=1)
        dx = rigid.x[jj, 0] - rigid.x[ii, 0]
        dy = rigid.x[jj, 1] - rigid.x[ii, 1]
        rsum = rigid.radius[ii] + rigid.radius[jj]
        d2 = dx * dx + dy * dy
        hit = d2 < (rsum * rsum)
        if np.any(hit):
            a = ii[hit]
            b = jj[hit]
            dx_h = dx[hit]
            dy_h = dy[hit]
            rsum_h = rsum[hit]
            dist = np.sqrt(np.maximum(d2[hit], 1e-24))
            nx = dx_h / dist
            ny = dy_h / dist
            tx = -ny
            ty = nx
            ov = rsum_h - dist
            la = dist * (rigid.radius[a] / rsum_h)
            lb = dist * (rigid.radius[b] / rsum_h)

            va_cx = rigid.v[a, 0] + rigid.omega[a] * (la * tx)
            va_cy = rigid.v[a, 1] + rigid.omega[a] * (la * ty)
            vb_cx = rigid.v[b, 0] - rigid.omega[b] * (lb * tx)
            vb_cy = rigid.v[b, 1] - rigid.omega[b] * (lb * ty)
            rel_x = va_cx - vb_cx
            rel_y = va_cy - vb_cy
            v_close = rel_x * nx + rel_y * ny
            v_slip = rel_x * tx + rel_y * ty

            m_eff = (rigid.mass[a] * rigid.mass[b]) / (rigid.mass[a] + rigid.mass[b])
            c_n = 2.0 * zeta * np.sqrt(k_n * m_eff)
            fn = np.maximum(0.0, k_n * ov + c_n * v_close)

            # Viscous-clamped Coulomb tangential force opposing slip (F_t applied + to b, - to a)
            inv_t = (1.0 / rigid.mass[a] + 1.0 / rigid.mass[b]
                     + (la * la) / rigid.inertia[a] + (lb * lb) / rigid.inertia[b])
            ft_stick = v_slip / (dt * inv_t)
            lim = mu * fn
            ft = np.clip(ft_stick, -lim, lim)

            f_ab_x = fn * nx + ft * tx
            f_ab_y = fn * ny + ft * ty
            np.add.at(fx, a, -f_ab_x)
            np.add.at(fy, a, -f_ab_y)
            np.add.at(fx, b, f_ab_x)
            np.add.at(fy, b, f_ab_y)
            # Exact torques conserving total angular momentum: tau_a = -la * ft, tau_b = -lb * ft
            np.add.at(tq, a, -la * ft)
            np.add.at(tq, b, -lb * ft)

    # 2) Unilateral frictionless walls (k_w = 2 * k_n for rigid-wall stiffness)
    k_w = 2.0 * k_n
    c_w = 2.0 * zeta * np.sqrt(k_w * rigid.mass)
    x_right = lo + width

    # Bottom floor y = lo (pushes upward +y)
    ov_b = lo - (rigid.x[:, 1] - rigid.radius)
    hit_b = ov_b > 0.0
    fb = np.where(hit_b, np.maximum(0.0, k_w * ov_b - c_w * rigid.v[:, 1]), 0.0)
    fy += fb

    # Top plate y = lid moving at -wall_speed (pushes downward -y, strictly unilateral!)
    ov_t = (rigid.x[:, 1] + rigid.radius) - lid
    hit_t = ov_t > 0.0
    ft_top = np.where(hit_t, np.maximum(0.0, k_w * ov_t + c_w * (rigid.v[:, 1] + wall_speed)), 0.0)
    fy -= ft_top

    # Left wall x = lo (pushes +x)
    ov_l = lo - (rigid.x[:, 0] - rigid.radius)
    hit_l = ov_l > 0.0
    fx += np.where(hit_l, np.maximum(0.0, k_w * ov_l - c_w * rigid.v[:, 0]), 0.0)

    # Right wall x = lo + width (pushes -x)
    ov_r = (rigid.x[:, 0] + rigid.radius) - x_right
    hit_r = ov_r > 0.0
    fx -= np.where(hit_r, np.maximum(0.0, k_w * ov_r + c_w * rigid.v[:, 0]), 0.0)

    # Symplectic velocity update
    rigid.v[:, 0] += dt * (fx / rigid.mass)
    rigid.v[:, 1] += dt * (fy / rigid.mass)
    rigid.omega += dt * (tq / rigid.inertia)

    return float(np.sum(fb) * dt), float(np.sum(ft_top) * dt)


# ---------------------------------------------------------------------------
# 3. Coupled 2D MPM-DEM Stepper (Soft SE + Moving Rigid AM)
# ---------------------------------------------------------------------------

def seed_polydisperse_se_disks(centers, radii, grid):
    """Seed MPM material points on each soft SE disk at 0.5/grid spacing with exact disk areas."""
    spacing = 0.5 / float(grid)
    xs, ids_l, vols = [], [], []
    for body_idx, (c, rad) in enumerate(zip(centers, radii)):
        k = math.ceil(float(rad) / spacing)
        local = np.arange(-k, k + 1) * spacing
        pts = np.array([(c[0] + dx, c[1] + dy) for dx in local for dy in local if dx * dx + dy * dy <= rad * rad])
        if len(pts) == 0:
            raise ValueError(f"SE disk {body_idx} received 0 material points")
        xs.append(pts)
        ids_l.append(np.full(len(pts), body_idx, dtype=int))
        vols.append(np.full(len(pts), math.pi * float(rad) ** 2 / len(pts), dtype=float))
    return np.vstack(xs), np.concatenate(ids_l), np.concatenate(vols)


def polydisperse_se_boundary(floor_mod, x, ids, centers, radii, merge_single_field=False):
    """256-vertex MaterialBoundary for polydisperse SE disks."""
    verts = floor_mod.DISK_BOUNDARY_VERTICES
    theta = 2.0 * np.pi * np.arange(verts) / verts
    unit_circle = np.column_stack((np.cos(theta), np.sin(theta)))
    positions, owners = [], []
    for body in range(len(centers)):
        surface = centers[body] + float(radii[body]) * unit_circle
        idx = np.flatnonzero(ids == body)
        delta = surface[:, None, :] - x[idx][None, :, :]
        closest = np.argmin(np.einsum("sqi,sqi->sq", delta, delta), axis=1)
        positions.append(surface)
        owners.append(idx[closest])
    owners = np.concatenate(owners)
    groups = np.zeros(len(owners), dtype=int) if merge_single_field else ids[owners]
    return floor_mod.MaterialBoundary(owners, np.concatenate(positions), groups)


def make_3b_elastic_material(engine, nu=0.49):
    """Fixed-corotated elastic soft SE material for Stage 3b (CB20 benchmark, E=1, nu=0.49, YIELD=inf)."""
    mat = engine.solver.load_material()
    mat.E = 1.0
    mat.NU = float(nu)
    mat.RHO = 1.0
    mat.MU = mat.E / (2.0 * (1.0 + mat.NU))
    mat.LAM = mat.E * mat.NU / ((1.0 + mat.NU) * (1.0 - 2.0 * mat.NU))
    mat.YIELD = math.inf
    return mat


class CoupledMPMDEMState:
    """Self-contained coupled 2D SE (MPM) + moving rigid AM (DEM + A'-0) stepper."""

    def __init__(
        self,
        engine,
        material,
        se_centers,
        se_radii,
        rigid: RigidBodies,
        lo,
        width,
        grid,
        dt,
        single_se_field=True,
        mu=0.5,
        bilateral_am=False,
        rigid_dem_kn=None,
    ):
        self.engine = engine
        self.material = material
        self.lo = float(lo)
        self.width = float(width)
        self.grid = int(grid)
        self.dt = float(dt)
        self.single_se_field = bool(single_se_field)
        self.mu = float(mu)
        self.bilateral_am = bool(bilateral_am)
        self.rigid_dem_kn = rigid_dem_kn
        self.bonded_rigid_ids = set()
        self.rigid = rigid

        self.floor = engine.fresh(driver.FLOOR_PATH, f"s2_floor_{id(self)}")
        self.x, self.se_ids, self.volume = seed_polydisperse_se_disks(se_centers, se_radii, self.grid)
        self.v = np.zeros_like(self.x)
        self.affine = np.zeros((len(self.x), 2, 2))
        self.elastic = np.broadcast_to(np.eye(2), self.affine.shape).copy()
        self.fields = np.zeros_like(self.se_ids) if single_se_field else self.se_ids.copy()
        self.boundary = polydisperse_se_boundary(
            self.floor, self.x, self.se_ids, se_centers, se_radii, merge_single_field=single_se_field
        )
        self.projector = None
        if not single_se_field and len(se_centers) > 1:
            kernel = engine.fresh(driver.KERNEL_PATH, f"s2_kernel_{id(self)}")
            self.projector = engine.gap.GapProjector(kernel)

        self.n_se = len(se_centers)
        self.n_am = len(rigid.radius)
        self.prev_py = 0.0
        self.max_pen = 0.0

    def step(self, height, wall_speed, anvil_y_cut=None, pusher_rigid_x=None, pusher_v=0.0):
        """Advance one coupled MPM-DEM step; returns exact force & conservation diagnostics."""
        lo, width, grid, dt = self.lo, self.width, self.grid, self.dt
        lid = lo + height
        view = SimpleNamespace(LO=lo, WIDTH=width, WALL_SPEED=wall_speed)

        nodes, weights, gradient, offset = self.material.stencil(self.x, grid)
        nn = (grid + 1) ** 2
        key, slots = np.unique((self.fields[:, None] * nn + nodes).ravel(), return_inverse=True)
        slots = slots.reshape(weights.shape)
        wm = self.volume[:, None] * weights
        transfer = self.volume[:, None, None] * (self.affine - dt * 4.0 * grid * grid * self.material.stress(self.elastic))
        momentum = wm[:, :, None] * self.v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
        flat = slots.ravel()

        def collect(a):
            return np.bincount(flat, weights=a.ravel(), minlength=len(key))

        mass = collect(wm)
        mom = np.column_stack([collect(momentum[:, :, d]) for d in range(2)])
        grad = np.column_stack([collect(-self.volume[:, None] * gradient[:, :, d]) for d in range(2)])
        gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
        node = key % nn
        xy = np.column_stack(np.divmod(node, grid + 1)) / float(grid)

        wall = self.boundary.bind(self.x, weights, offset, slots, grid, lo, dt)

        j_bot_se = 0.0
        j_top_se = 0.0
        j_bot_am = 0.0
        j_top_am = 0.0
        j_push_am = 0.0
        am_se_jn = 0.0
        am_se_jt = 0.0
        am_se_exc = 0.0

        def apply_se_walls():
            nonlocal j_bot_se, j_top_se
            j_bot_se += wall.project(mass, gv)
            before_y = gv[:, 1].copy()
            self.floor._other_walls(view, xy, gv, lid)
            j_top_se += float(mass @ (before_y - gv[:, 1]))
            if anvil_y_cut is not None:
                gv[xy[:, 1] <= anvil_y_cut, 0] = 0.0

        # Pass 1: SE walls + SE-SE contact
        apply_se_walls()
        if self.projector is not None:
            cnt = np.bincount(self.se_ids)
            se_c = np.column_stack([np.bincount(self.se_ids, weights=self.x[:, d]) / cnt for d in range(2)])
            self.projector.project(self.boundary, dt, key // nn, node, mass, grad, gv, se_c, self.mu)

        # Coupled rigid-SE (A'-0) + DEM AM-AM/wall passes
        if self.n_am > 0:
            if self.rigid_dem_kn is not None:
                # Smooth stiff-DEM AM-AM/wall forces (1 step) + A'-0 unilateral rigid-SE projection
                jb_a, jt_a = apply_rigid_dem_forces(
                    self.rigid, dt, lo, width, lid, wall_speed, mu=self.mu, k_n=self.rigid_dem_kn, zeta=0.7
                )
                j_bot_am += jb_a
                j_top_am += jt_a
                st = project_rigid_se_contacts(
                    xy, mass, gv, self.rigid, dt, grid, mu=self.mu,
                    bilateral=self.bilateral_am, bonded_rigid_ids=self.bonded_rigid_ids, n_sweeps=4,
                )
                am_se_jn += st["jn_sum"]
                am_se_jt += st["jt_abs_sum"]
                am_se_exc += st["coulomb_excess"]
                apply_se_walls()
            else:
                for _ in range(2):
                    if pusher_rigid_x is not None:
                        for r in range(self.n_am):
                            if float(self.rigid.x[r, 0]) - float(self.rigid.radius[r]) <= pusher_rigid_x:
                                if float(self.rigid.v[r, 0]) < pusher_v:
                                    j_push_am += float(self.rigid.mass[r]) * (pusher_v - float(self.rigid.v[r, 0]))
                                    self.rigid.v[r, 0] = pusher_v
                    st = project_rigid_se_contacts(
                        xy, mass, gv, self.rigid, dt, grid, mu=self.mu,
                        bilateral=self.bilateral_am, bonded_rigid_ids=self.bonded_rigid_ids, n_sweeps=6,
                    )
                    am_se_jn += st["jn_sum"]
                    am_se_jt += st["jt_abs_sum"]
                    am_se_exc += st["coulomb_excess"]
                    jb_a, jt_a = project_rigid_rigid_and_walls(
                        self.rigid, dt, lo, width, lid, wall_speed, mu=self.mu, beta_pos=0.15, n_sweeps=8,
                    )
                    j_bot_am += jb_a
                    j_top_am += jt_a
                    apply_se_walls()
        else:
            apply_se_walls()

        # G2P + SE kinematics + rigid AM kinematics
        velocity = gv[slots]
        self.v = np.einsum("pq,pqi->pi", weights, velocity)
        self.affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, velocity, offset)
        self.x = self.x + dt * self.v
        self.elastic = self.material.plastic_project((np.eye(2) + dt * self.affine) @ self.elastic)
        wall.transport(gv)

        if self.n_am > 0:
            self.rigid.x = self.rigid.x + dt * self.rigid.v
            self.rigid.theta = self.rigid.theta + dt * self.rigid.omega

        pen = max(0.0, float(lo - self.boundary.positions[:, 1].min()))
        self.max_pen = max(self.max_pen, pen)
        if not np.isfinite(self.x).all() or (self.n_am > 0 and not np.isfinite(self.rigid.x).all()):
            raise ArithmeticError("nonfinite state in coupled MPM-DEM step")

        py = float(self.volume @ self.v[:, 1]) + (float(self.rigid.mass @ self.rigid.v[:, 1]) if self.n_am > 0 else 0.0)
        mom_res = (py - self.prev_py) - ((j_bot_se + j_bot_am) - (j_top_se + j_top_am))
        self.prev_py = py

        ke_se = 0.5 * float(self.volume @ np.einsum("pi,pi->p", self.v, self.v))
        ke_am = (
            0.5 * float(self.rigid.mass @ np.einsum("ri,ri->r", self.rigid.v, self.rigid.v))
            + 0.5 * float(self.rigid.inertia @ (self.rigid.omega ** 2))
            if self.n_am > 0 else 0.0
        )

        # Deformed solid area for Phi_d
        se_vol_def = float(self.volume @ np.linalg.det(self.elastic))
        se_vol_nom = float(np.sum(self.volume))
        am_vol = float(np.sum(np.pi * self.rigid.radius ** 2)) if self.n_am > 0 else 0.0
        box_area = width * height

        return dict(
            j_bot_se=j_bot_se, j_bot_am=j_bot_am,
            j_top_se=j_top_se, j_top_am=j_top_am,
            j_push_am=j_push_am,
            am_se_jn=am_se_jn, am_se_jt=am_se_jt, am_se_exc=am_se_exc,
            phi_m=(se_vol_nom + am_vol) / box_area,
            phi_d=(se_vol_def + am_vol) / box_area,
            kinetic_energy=ke_se + ke_am,
            momentum_y_residual=mom_res,
            floor_max_penetration=self.max_pen,
        )

    def se_disk_centers(self):
        cnt = np.bincount(self.se_ids, minlength=self.n_se)
        return np.column_stack([np.bincount(self.se_ids, weights=self.x[:, d], minlength=self.n_se) / cnt for d in range(2)])


# ---------------------------------------------------------------------------
# 4. O10 Rearrangement & Evaluators
# ---------------------------------------------------------------------------

def compute_o10_nonaffine_rms(c0, c1, lo, h0, h1, d0):
    """RMS non-affine displacement normalized by mean disk diameter d0 under uniaxial compression."""
    c_aff = c0.copy()
    c_aff[:, 1] = lo + (c0[:, 1] - lo) * (h1 / h0)
    disp = c1 - c_aff
    return float(math.sqrt(np.mean(np.sum(disp * disp, axis=1)))) / float(d0)


def classify_3b_delta_phi(delta_phi):
    """Pre-registered 3b kappa=0.20 delta_phi = Phi_m(F) - Phi_m(A) disposition."""
    if abs(delta_phi) <= 0.01:
        return "SLIM_3B_A_SUFFICIENT"
    if delta_phi >= 0.02:
        return "SLIM_3B_A_INSUFFICIENT"
    return "SLIM_3B_A_INTERMEDIATE"


# ---------------------------------------------------------------------------
# 5. A-2a: U7(a) Rigid AM (upper) + Plastic SE (lower) Lateral Push-Off
# ---------------------------------------------------------------------------

U7A_COLUMNS = (
    "step", "time_code", "phase", "height", "push_disp", "push_disp_over_D",
    "bottom_MPa", "top_MPa", "top_ema_MPa", "pusher_MPa",
    "f_am_se_n_MPa", "f_am_se_t_MPa", "f_am_se_coulomb_excess_MPa",
    "rigid_dx_over_D", "rigid_theta_rad", "se_dx_over_D",
    "kinetic_energy", "momentum_y_residual", "floor_max_penetration",
)


def run_u7a_arm(
    engine,
    mode="A_PRIME_0",
    cells=12,
    out=None,
    s_max_over_d=1.0,
    n_load_override=None,
    n_push_override=None,
    kind="RUN",
    limit_s=3600.0,
):
    """Run U7(a): upper moving rigid AM disk pushed off lower plastic SE disk."""
    driver.require(mode in ("A_PRIME_0", "BILATERAL_AM"), f"unknown U7(a) mode: {mode}")
    out = Path(out)
    out.mkdir()
    started_ns, start = time.time_ns(), time.monotonic()

    c = engine.const
    r_disk = 0.5 * c.D
    grid = round(cells / c.D)
    mat = engine.solver.model  # pinned 3a plastic material
    dt = engine.u6b.step_size(SimpleNamespace(DIAMETER=c.D, model=mat), cells)

    se_center = np.array([[driver.MINI_X, c.LO + 0.5 * c.W7]])
    am_center = np.array([[driver.MINI_X, c.LO + 1.5 * c.W7]])
    m_am = math.pi * r_disk * r_disk
    rigid = RigidBodies(
        x=am_center.copy(),
        v=np.zeros((1, 2)),
        theta=np.zeros(1),
        omega=np.zeros(1),
        radius=np.array([r_disk]),
        mass=np.array([m_am]),
        inertia=np.array([0.5 * m_am * r_disk * r_disk]),
    )
    state = CoupledMPMDEMState(
        engine=engine, material=mat, se_centers=se_center, se_radii=np.array([r_disk]),
        rigid=rigid, lo=c.LO, width=c.MINI_WIDTH, grid=grid, dt=dt,
        single_se_field=True, mu=0.5, bilateral_am=(mode == "BILATERAL_AM"),
    )

    h0 = 2.0 * c.W7
    v_load = c.V0 / 4.0
    v_push = c.V0 / 4.0
    u_press = 4.0 * c.GP + 0.12 * c.D  # close gaps + 12% plastic indentation of lower SE disk
    n_load = math.ceil(u_press / (v_load * dt)) if n_load_override is None else int(n_load_override)
    n_push = math.ceil((float(s_max_over_d) * c.D) / (v_push * dt)) if n_push_override is None else int(n_push_override)

    anvil_y_cut = c.LO + 1.5 / float(grid)
    se_x0 = float(se_center[0, 0])
    am_x0 = float(am_center[0, 0])
    height = h0
    status = "COMPLETE"
    steps_done = 0
    load_top_forces = []
    min_fn = math.inf
    max_exc = 0.0
    max_res = 0.0
    f_hold = None
    smoke_dummy = False

    with (out / "trace.csv").open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(U7A_COLUMNS)
        writer.writerow([0, 0.0, "INITIAL", h0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

        for k in range(1, n_load + 1):
            if time.monotonic() - start >= limit_s:
                status = "TIME_LIMIT"
                break
            height = h0 - dt * k * v_load
            st = state.step(height, v_load)
            steps_done = k
            f_bot = (st["j_bot_se"] + st["j_bot_am"]) / dt
            f_top = (st["j_top_se"] + st["j_top_am"]) / dt
            load_top_forces.append(f_top)
            max_res = max(max_res, abs(st["momentum_y_residual"]))
            fn_mpa = (st["am_se_jn"] / dt) / c.D * c.E_MPA
            ft_mpa = (st["am_se_jt"] / dt) / c.D * c.E_MPA
            exc_mpa = (st["am_se_exc"] / dt) / c.D * c.E_MPA
            se_dx = (float(np.mean(state.x[:, 0])) - se_x0) / c.D
            am_dx = (float(state.rigid.x[0, 0]) - am_x0) / c.D
            writer.writerow([
                k, k * dt, "LOAD", height, 0.0, 0.0,
                f_bot / c.D * c.E_MPA, f_top / c.D * c.E_MPA, f_top / c.D * c.E_MPA, 0.0,
                fn_mpa, ft_mpa, exc_mpa, am_dx, float(state.rigid.theta[0]), se_dx,
                st["kinetic_energy"], st["momentum_y_residual"], st["floor_max_penetration"],
            ])

        if status == "COMPLETE":
            tail_n = min(40, len(load_top_forces))
            f_hold = float(np.mean(load_top_forces[-tail_n:])) if tail_n > 0 else 0.0
            if f_hold <= 0.0:
                if kind == "RUN":
                    raise ValueError(f"U7(a) Phase 1 ended with non-positive F_hold={f_hold}")
                f_hold = 1e-6
                smoke_dummy = True
            servo = step1.TopPlateServo(
                f_hold=f_hold, v_max=c.V0 / 2.0, kp=4.0, ki=0.08, alpha=0.05, beta=0.20, h_min=0.95 * c.D
            )
            x_push0 = float(state.rigid.x[0, 0]) - r_disk
            for m in range(1, n_push + 1):
                if time.monotonic() - start >= limit_s:
                    status = "TIME_LIMIT"
                    break
                k = n_load + m
                disp = m * dt * v_push
                st = state.step(
                    height, servo.wall_speed, anvil_y_cut=anvil_y_cut,
                    pusher_rigid_x=x_push0 + disp, pusher_v=v_push,
                )
                steps_done = k
                f_bot = (st["j_bot_se"] + st["j_bot_am"]) / dt
                f_top = (st["j_top_se"] + st["j_top_am"]) / dt
                _, height = servo.update(f_top, height, dt)
                max_res = max(max_res, abs(st["momentum_y_residual"]))
                fn_mpa = (st["am_se_jn"] / dt) / c.D * c.E_MPA
                ft_mpa = (st["am_se_jt"] / dt) / c.D * c.E_MPA
                exc_mpa = (st["am_se_exc"] / dt) / c.D * c.E_MPA
                min_fn = min(min_fn, fn_mpa)
                max_exc = max(max_exc, exc_mpa)
                se_dx = (float(np.mean(state.x[:, 0])) - se_x0) / c.D
                am_dx = (float(state.rigid.x[0, 0]) - am_x0) / c.D
                writer.writerow([
                    k, k * dt, "PUSH", height, disp, disp / c.D,
                    f_bot / c.D * c.E_MPA, f_top / c.D * c.E_MPA, servo.f_ema / c.D * c.E_MPA,
                    (st["j_push_am"] / dt) / c.D * c.E_MPA,
                    fn_mpa, ft_mpa, exc_mpa, am_dx, float(state.rigid.theta[0]), se_dx,
                    st["kinetic_energy"], st["momentum_y_residual"], st["floor_max_penetration"],
                ])

    trace_raw = (out / "trace.csv").read_bytes()
    trace_info = _inspect_u7a_trace_bytes(
        trace_raw, expected_n_push=n_push, expected_n_load=n_load
    )
    s_rel = trace_info["s_rel"]

    if math.isinf(min_fn):
        min_fn = None
    res = dict(
        label=LABEL, physics_result=False, registration="planA_step2_u7a", mode=mode, cells=cells,
        schedule_kind=kind, status=status, steps_scheduled=n_load + n_push, steps_done=steps_done,
        n_load=n_load, n_push=n_push, elapsed_s=time.monotonic() - start,
        dt=dt, grid=grid, f_hold_MPa=None if f_hold is None else f_hold / c.D * c.E_MPA,
        smoke_dummy_f_hold=smoke_dummy, s_rel=s_rel,
        u7a_trace_valid=trace_info["valid"],
        u7a_trace_error=trace_info["reason"],
        min_f_am_se_n_MPa=min_fn,
        max_tension_MPa=None if min_fn is None else max(0.0, -min_fn),
        max_coulomb_excess_MPa=max_exc,
        end_rigid_dx_over_D=(float(state.rigid.x[0, 0]) - am_x0) / c.D,
        end_rigid_theta_rad=float(state.rigid.theta[0]),
        end_se_dx_over_D=(float(np.mean(state.x[:, 0])) - se_x0) / c.D,
        monitors=dict(max_abs_momentum_residual=max_res, max_floor_penetration=state.max_pen),
        sources=engine.source_record(), trace_sha256=driver.sha(trace_raw),
        stage3_go=False, three_dimensional_go=False,
    )
    driver.write_json(out / "result.json", res)
    driver.write_json(out / "receipt.json", dict(
        label=LABEL, trace_sha256=res["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()), rows=steps_done + 1,
    ))
    return res


def _is_finite_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _inspect_u7a_trace_bytes(raw_csv_bytes, expected_n_push=None, expected_n_load=None):
    """Inspect a U7(a) trace: required step column, continuity, finiteness, and force summary (SU13-G01)."""
    def _bad(reason, push_rows=0):
        return dict(
            valid=False, reason=reason, s_rel=None, push_rows=push_rows,
            min_f_n=None, max_tension=None, max_coulomb_excess=None,
        )

    try:
        reader = csv.DictReader(io.StringIO(raw_csv_bytes.decode("ascii"), newline=""))
        fieldnames = reader.fieldnames or []
        rows = list(reader)
    except Exception as exc:
        return _bad(f"decode_error:{exc}")
    for req_col in ("step", "phase", "push_disp", "f_am_se_n_MPa"):
        if req_col not in fieldnames:
            return _bad(f"missing_required_column:{req_col}")
    push_rows = [r for r in rows if r.get("phase") == "PUSH"]
    if len(push_rows) < 2:
        return _bad(f"insufficient_push_rows:{len(push_rows)}", push_rows=len(push_rows))
    if expected_n_push is not None and len(push_rows) != int(expected_n_push):
        return _bad(f"push_row_count_mismatch:{len(push_rows)}!={int(expected_n_push)}", push_rows=len(push_rows))
    try:
        steps = [int(r["step"]) for r in push_rows]
    except (TypeError, ValueError):
        return _bad("non_integer_push_step", push_rows=len(push_rows))
    if expected_n_load is not None and steps[0] != int(expected_n_load) + 1:
        return _bad(f"push_start_step_mismatch:{steps[0]}!={int(expected_n_load) + 1}", push_rows=len(push_rows))
    for i in range(1, len(steps)):
        if steps[i] != steps[i - 1] + 1:
            return _bad(f"non_contiguous_push_step:{steps[i - 1]}->{steps[i]}", push_rows=len(push_rows))

    has_exc = "f_am_se_coulomb_excess_MPa" in fieldnames
    vals = []
    disps = []
    excs = []
    for r in push_rows:
        try:
            v = float(r["f_am_se_n_MPa"])
            d = float(r["push_disp"])
            ex = float(r["f_am_se_coulomb_excess_MPa"]) if has_exc else None
        except (TypeError, ValueError):
            return _bad("unparseable_numeric", push_rows=len(push_rows))
        if (not math.isfinite(v)) or (not math.isfinite(d)) or (has_exc and not math.isfinite(ex)):
            return _bad("non_finite_push_value", push_rows=len(push_rows))
        vals.append(v)
        disps.append(d)
        if has_exc:
            excs.append(ex)
    for i in range(1, len(disps)):
        if disps[i] < disps[i - 1] - 1e-12:
            return _bad("non_monotonic_push_disp", push_rows=len(push_rows))

    min_fn = min(vals)
    max_tens = max(0.0, -min_fn)
    max_exc = max(excs) if has_exc else None

    n = len(vals)
    smax = [0.0] * n
    cur = -math.inf
    for i in range(n - 1, -1, -1):
        cur = max(cur, abs(vals[i]))
        smax[i] = cur
    s_rel = None
    for i in range(n):
        if smax[i] <= THETA_MPA:
            s_rel = disps[i]
            break
    return dict(
        valid=True, reason=None, s_rel=s_rel, push_rows=n,
        min_f_n=min_fn, max_tension=max_tens, max_coulomb_excess=max_exc,
    )


def evaluate_u7a_results(arms_by_key, d_disk=0.1):
    req = (("A_PRIME_0", 12), ("A_PRIME_0", 16), ("BILATERAL_AM", 12), ("BILATERAL_AM", 16))
    base = dict(label=LABEL, physics_result=False, stage3_go=False, three_dimensional_go=False)
    for k in req:
        if k not in arms_by_key or arms_by_key[k].get("status") != "COMPLETE":
            return dict(base, decision="TECHNICAL_INCOMPLETE", missing=list(k))
    a12, a16 = arms_by_key[("A_PRIME_0", 12)], arms_by_key[("A_PRIME_0", 16)]
    b12, b16 = arms_by_key[("BILATERAL_AM", 12)], arms_by_key[("BILATERAL_AM", 16)]
    for k, arm in ((("A_PRIME_0", 12), a12), (("A_PRIME_0", 16), a16),
                   (("BILATERAL_AM", 12), b12), (("BILATERAL_AM", 16), b16)):
        if arm.get("u7a_trace_valid") is False:
            return dict(base, decision="TECHNICAL_INCOMPLETE",
                        invalid_trace=dict(arm=list(k), reason=arm.get("u7a_trace_error", "invalid_trace")))
        if "n_load" in arm and "n_push" in arm and "steps_done" in arm:
            if arm["n_push"] < 2 or arm["steps_done"] != int(arm["n_load"]) + int(arm["n_push"]):
                return dict(base, decision="TECHNICAL_INCOMPLETE",
                            push_schedule_mismatch=dict(arm=list(k), n_load=arm["n_load"], n_push=arm["n_push"], steps_done=arm["steps_done"]))
        trace_bytes = arm.get("trace_bytes")
        if trace_bytes is None and arm.get("trace_path") is not None:
            tp = Path(arm["trace_path"])
            if not tp.is_file():
                return dict(base, decision="TECHNICAL_INCOMPLETE", missing_trace=dict(arm=list(k)))
            trace_bytes = tp.read_bytes()
        if trace_bytes is None and arm.get("u7a_trace_valid") is not True:
            return dict(base, decision="TECHNICAL_INCOMPLETE",
                        unverified_trace=dict(arm=list(k), reason="missing_trace_or_u7a_trace_valid_flag"))
        for fld in ("min_f_am_se_n_MPa", "max_tension_MPa", "max_coulomb_excess_MPa"):
            if not _is_finite_number(arm.get(fld)):
                return dict(base, decision="TECHNICAL_INCOMPLETE", non_finite=dict(arm=list(k), field=fld))
        if arm.get("s_rel") is not None and not _is_finite_number(arm.get("s_rel")):
            return dict(base, decision="TECHNICAL_INCOMPLETE", non_finite=dict(arm=list(k), field="s_rel"))
        if trace_bytes is not None:
            if arm.get("trace_sha256") is not None and driver.sha(trace_bytes) != arm["trace_sha256"]:
                return dict(base, decision="TECHNICAL_INCOMPLETE", trace_sha256_mismatch=dict(arm=list(k)))
            tinfo = _inspect_u7a_trace_bytes(
                trace_bytes, expected_n_push=arm.get("n_push"), expected_n_load=arm.get("n_load")
            )
            if not tinfo["valid"]:
                return dict(base, decision="TECHNICAL_INCOMPLETE",
                            invalid_trace=dict(arm=list(k), reason=tinfo["reason"]))
            if tinfo["s_rel"] != arm.get("s_rel"):
                if not (
                    _is_finite_number(tinfo["s_rel"])
                    and _is_finite_number(arm.get("s_rel"))
                    and abs(tinfo["s_rel"] - arm["s_rel"]) <= 1e-12
                ):
                    return dict(base, decision="TECHNICAL_INCOMPLETE",
                                s_rel_trace_mismatch=dict(arm=list(k), trace_s_rel=tinfo["s_rel"], arm_s_rel=arm.get("s_rel")))
            if abs(tinfo["min_f_n"] - arm["min_f_am_se_n_MPa"]) > 1e-9 or abs(tinfo["max_tension"] - arm["max_tension_MPa"]) > 1e-9:
                return dict(base, decision="TECHNICAL_INCOMPLETE",
                            force_trace_mismatch=dict(arm=list(k), trace_min_fn=tinfo["min_f_n"], arm_min_fn=arm["min_f_am_se_n_MPa"]))
            if tinfo["max_coulomb_excess"] is not None and abs(tinfo["max_coulomb_excess"] - arm["max_coulomb_excess_MPa"]) > 1e-9:
                return dict(base, decision="TECHNICAL_INCOMPLETE",
                            coulomb_trace_mismatch=dict(arm=list(k), trace_exc=tinfo["max_coulomb_excess"], arm_exc=arm["max_coulomb_excess_MPa"]))
    if a12["min_f_am_se_n_MPa"] < -THETA_MPA or a16["min_f_am_se_n_MPa"] < -THETA_MPA:
        return dict(base, decision="U7A_FAIL_TENSION")
    if a12["s_rel"] is None or a16["s_rel"] is None:
        return dict(base, decision="U7A_FAIL_NO_RELEASE")
    grid_tol = d_disk / 16.0
    gdiff = abs(a12["s_rel"] - a16["s_rel"])
    if not math.isfinite(gdiff) or gdiff > grid_tol:
        return dict(base, decision="U7A_FAIL_GRID", grid_diff=gdiff, grid_tol=grid_tol)
    pwr = {}
    for g, aa, ba in ((12, a12, b12), (16, a16, b16)):
        dtens = ba["max_tension_MPa"] - aa["max_tension_MPa"]
        texc = ba["max_coulomb_excess_MPa"]
        pwr[str(g)] = dict(tension_diff_MPa=dtens, coulomb_excess_MPa=texc,
                           power_ok=(dtens >= U7_POWER_MPA) or (texc >= U7_POWER_MPA))
    if not all(v["power_ok"] for v in pwr.values()):
        return dict(base, decision="U7A_NO_POWER", power=pwr)
    return dict(base, decision="U7A_PASS", s_rel_12=a12["s_rel"], s_rel_16=a16["s_rel"],
                grid_diff=gdiff, grid_tol=grid_tol, power=pwr)


# ---------------------------------------------------------------------------
# 6. A-2b & A-2c: Stage 3b Loose Polydisperse Compaction (+ Optional Unload)
# ---------------------------------------------------------------------------

S3B_COLUMNS = (
    "step", "time_code", "phase", "height", "phi_m", "phi_d",
    "p_bot_over_E", "p_bot_SE_over_E", "p_bot_AM_over_E", "am_load_share",
    "p_top_over_E", "p_top_SE_over_E", "p_top_AM_over_E",
    "o10_nonaff_over_d0", "mean_abs_theta_AM_rad",
    "kinetic_energy", "momentum_y_residual", "floor_max_penetration",
)


def run_3b_arm(
    engine,
    kappa_target,
    contact,
    mu,
    cells_min_d,
    n_disks=64,
    seed=101,
    out=None,
    do_unload=False,
    max_steps_override=None,
    kind="RUN",
    limit_s=7200.0,
):
    """Run one Stage 3b loose polydisperse compaction arm (kappa=1.0 or 0.20)."""
    driver.require(contact in ("S", "A", "F"), f"unknown 3b contact: {contact}")
    out = Path(out)
    out.mkdir()
    started_ns, start = time.time_ns(), time.monotonic()

    pack = generate_loose_polydisperse_packing(
        n_disks=n_disks, kappa_target=kappa_target, phi0_target=0.70, seed=seed
    )
    lo, width = pack["lo"], pack["width"]
    centers, radii, is_rigid = pack["centers"], pack["radii"], pack["is_rigid"]
    d_min = 2.0 * pack["r_min"]
    d0 = 2.0 * pack["r_mean"]
    grid = round(cells_min_d / d_min)

    mat = make_3b_elastic_material(engine, nu=0.49)
    c_p = math.sqrt(mat.LAM + 2.0 * mat.MU)
    c_s = math.sqrt(mat.MU)
    dt = 0.30 / (grid * c_p)
    v_wall = 0.034 * c_s  # V/c_S = 0.034 <= 0.05 (memo_v3_2 §4 3b)

    se_mask = ~is_rigid
    am_mask = is_rigid
    se_c0 = centers[se_mask]
    se_r = radii[se_mask]
    am_c0 = centers[am_mask]
    am_r = radii[am_mask]
    rho_am = 2.5
    am_m = rho_am * np.pi * am_r * am_r
    rigid = RigidBodies(
        x=am_c0.copy(),
        v=np.zeros((len(am_r), 2)),
        theta=np.zeros(len(am_r)),
        omega=np.zeros(len(am_r)),
        radius=am_r.copy(),
        mass=am_m,
        inertia=0.5 * am_m * am_r * am_r,
    )

    single_se = contact in ("S", "A")
    state = CoupledMPMDEMState(
        engine=engine, material=mat, se_centers=se_c0, se_radii=se_r,
        rigid=rigid, lo=lo, width=width, grid=grid, dt=dt,
        single_se_field=single_se, mu=mu, bilateral_am=False,
        rigid_dem_kn=50.0,
    )

    p_target = 0.25 if kappa_target > 0.5 else 0.40
    p_cap = 0.50
    h0 = width
    height = h0
    # Safety max load steps (to reach Phi_m ~ 0.99 or p_target)
    max_load_steps = math.ceil((0.35 * width) / (v_wall * dt)) if max_steps_override is None else int(max_steps_override)
    n_unload = math.ceil((0.15 * width) / (v_wall * dt)) if do_unload and max_steps_override is None else 0

    all_c0 = np.vstack((se_c0, am_c0)) if len(am_c0) else se_c0.copy()
    status = "COMPLETE"
    steps_done = 0
    k_u = h_u = p_u = None
    max_res = 0.0
    o10_at_086 = None
    o10_at_target = None
    theta_am_at_target = None
    phi_m_at_target = None
    phi_d_at_target = None
    am_share_at_target = None
    hit_cap = False
    u4_neg_steps = 0
    p_bot_hist = []

    with (out / "trace.csv").open("x", encoding="ascii", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(S3B_COLUMNS)
        writer.writerow([0, 0.0, "INITIAL", h0, pack["phi0"], pack["phi0"], 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])

        # Phase 1: LOAD until 25-step rolling mean of p_bot_over_E >= p_target (or safety cap)
        for k in range(1, max_load_steps + 1):
            if time.monotonic() - start >= limit_s:
                status = "TIME_LIMIT"
                break
            height = h0 - dt * k * v_wall
            st = state.step(height, v_wall)
            steps_done = k
            max_res = max(max_res, abs(st["momentum_y_residual"]))

            p_bot_se = (st["j_bot_se"] / dt) / width
            p_bot_am = (st["j_bot_am"] / dt) / width
            p_bot = p_bot_se + p_bot_am
            p_bot_hist.append(p_bot)
            p_bot_smooth = float(np.mean(p_bot_hist[-25:]))
            p_top_se = (st["j_top_se"] / dt) / width
            p_top_am = (st["j_top_am"] / dt) / width
            p_top = p_top_se + p_top_am
            am_share = (p_bot_am / p_bot) if p_bot > 1e-6 else 0.0

            cur_se_c = state.se_disk_centers()
            all_c = np.vstack((cur_se_c, state.rigid.x)) if state.n_am > 0 else cur_se_c
            o10 = compute_o10_nonaffine_rms(all_c0, all_c, lo, h0, height, d0)
            mean_th = float(np.mean(np.abs(state.rigid.theta))) if state.n_am > 0 else 0.0

            writer.writerow([
                k, k * dt, "LOAD", height, st["phi_m"], st["phi_d"],
                p_bot, p_bot_se, p_bot_am, am_share,
                p_top, p_top_se, p_top_am,
                o10, mean_th, st["kinetic_energy"], st["momentum_y_residual"], st["floor_max_penetration"],
            ])
            if not k % 50:
                stream.flush()

            if o10_at_086 is None and st["phi_m"] >= 0.86:
                o10_at_086 = o10
            if max_steps_override is None and len(p_bot_hist) >= 25:
                # SU13-04: check safety pressure cap BEFORE target arrival so p >= p_cap sets hit_cap=True
                stop_kind = check_3b_load_stop(p_bot_smooth, p_target, p_cap)
                if stop_kind == "CAP":
                    hit_cap = True
                    k_u, h_u, p_u = k, height, p_bot_smooth
                    break
                if stop_kind == "TARGET":
                    phi_m_at_target = st["phi_m"]
                    phi_d_at_target = st["phi_d"]
                    am_share_at_target = am_share
                    o10_at_target = o10
                    theta_am_at_target = mean_th
                    k_u, h_u, p_u = k, height, p_bot_smooth
                    break

        # Optional Phase 2: UNLOAD (+v_wall for 0.06 W)
        if status == "COMPLETE" and do_unload and n_unload > 0 and h_u is not None:
            for m in range(1, n_unload + 1):
                if time.monotonic() - start >= limit_s:
                    status = "TIME_LIMIT"
                    break
                k = k_u + m
                height = h_u + dt * m * v_wall
                st = state.step(height, -v_wall)
                steps_done = k
                max_res = max(max_res, abs(st["momentum_y_residual"]))

                p_bot_se = (st["j_bot_se"] / dt) / width
                p_bot_am = (st["j_bot_am"] / dt) / width
                p_bot = p_bot_se + p_bot_am
                p_top_se = (st["j_top_se"] / dt) / width
                p_top_am = (st["j_top_am"] / dt) / width
                p_top = p_top_se + p_top_am
                am_share = (p_bot_am / p_bot) if p_bot > 1e-6 else 0.0
                if p_top < -1e-4:
                    u4_neg_steps += 1

                cur_se_c = state.se_disk_centers()
                all_c = np.vstack((cur_se_c, state.rigid.x)) if state.n_am > 0 else cur_se_c
                o10 = compute_o10_nonaffine_rms(all_c0, all_c, lo, h0, height, d0)
                mean_th = float(np.mean(np.abs(state.rigid.theta))) if state.n_am > 0 else 0.0
                writer.writerow([
                    k, k * dt, "UNLOAD", height, st["phi_m"], st["phi_d"],
                    p_bot, p_bot_se, p_bot_am, am_share,
                    p_top, p_top_se, p_top_am,
                    o10, mean_th, st["kinetic_energy"], st["momentum_y_residual"], st["floor_max_penetration"],
                ])
                if not k % 50:
                    stream.flush()

    trace_raw = (out / "trace.csv").read_bytes()
    rows = list(csv.DictReader(io.StringIO(trace_raw.decode("ascii"), newline="")))
    load_rows = [r for r in rows if r["phase"] in ("INITIAL", "LOAD")]
    unload_rows = [r for r in rows if r["phase"] == "UNLOAD"]

    # Interpolate load pressures at Phi_m = 0.86, 0.90, 0.94
    def interp_p(target_phi):
        for i in range(1, len(load_rows)):
            f0, p0 = float(load_rows[i - 1]["phi_m"]), float(load_rows[i - 1]["p_bot_over_E"])
            f1, p1 = float(load_rows[i]["phi_m"]), float(load_rows[i]["p_bot_over_E"])
            if f0 <= target_phi <= f1 and f1 > f0:
                return p0 + (target_phi - f0) / (f1 - f0) * (p1 - p0)
        return None

    # Springback e = h_sep / h_u - 1 if unloaded (p_top_over_E <= 1e-3 sustained)
    e_springback = h_sep = None
    if unload_rows and h_u is not None:
        tops = [float(r["p_top_over_E"]) for r in unload_rows]
        cur = -math.inf
        smax = [0.0] * len(tops)
        for i in range(len(tops) - 1, -1, -1):
            cur = max(cur, tops[i])
            smax[i] = cur
        for i in range(len(tops)):
            if smax[i] <= 1e-3:
                h_sep = float(unload_rows[i]["height"])
                e_springback = h_sep / h_u - 1.0
                break

    res = dict(
        label=LABEL,
        physics_result=False,
        registration="planA_step2_3b",
        slim_3b_n64=(n_disks == 64),
        full_memo32_stage3_complete=False,
        kappa_target=float(kappa_target),
        kappa_actual=pack["kappa_actual"],
        contact=contact,
        mu=float(mu),
        cells_min_d=int(cells_min_d),
        n_disks=int(n_disks),
        n_se_disks=pack["n_se"],
        n_am_disks=pack["n_am"],
        n_se_points=len(state.x),
        seed=int(seed),
        pack_sha256=pack["pack_sha256"],
        phi0=pack["phi0"],
        schedule_kind=kind,
        status=status,
        steps_done=steps_done,
        elapsed_s=time.monotonic() - start,
        dt=dt,
        grid=grid,
        v_wall=v_wall,
        p_target_over_E=p_target,
        hit_cap=hit_cap,
        phi_m_at_target=phi_m_at_target,
        phi_d_at_target=phi_d_at_target,
        am_load_share_at_target=am_share_at_target,
        o10_at_086=o10_at_086,
        o10_at_target=o10_at_target,
        mean_abs_theta_AM_at_target=theta_am_at_target,
        load_p_over_E_at_phi={f"{phi:.2f}": interp_p(phi) for phi in (0.86, 0.90, 0.94)},
        do_unload=bool(do_unload),
        h_u=h_u,
        h_sep=h_sep,
        e_springback=e_springback,
        u4_neg_top_steps=u4_neg_steps,
        u4_pass=(u4_neg_steps == 0),
        monitors=dict(max_abs_momentum_residual=max_res, max_floor_penetration=state.max_pen),
        sources=engine.source_record(),
        trace_sha256=driver.sha(trace_raw),
        stage3_go=False,
        three_dimensional_go=False,
    )
    driver.write_json(out / "result.json", res)
    driver.write_json(out / "receipt.json", dict(
        label=LABEL, trace_sha256=res["trace_sha256"],
        result_sha256=driver.sha((out / "result.json").read_bytes()), rows=steps_done + 1,
    ))
    return res


def check_3b_load_stop(p_bot_smooth, p_target, p_cap):
    """Evaluate 3b loading stop condition: check cap BEFORE target (SU13-04)."""
    if p_bot_smooth >= p_cap:
        return "CAP"
    if p_bot_smooth >= p_target:
        return "TARGET"
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description="Slim Plan A Step A-2 driver (Stage 3b moving rigid AM + SE + U7(a))")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify pinned sources and packing generator (0 MPM steps)")
    u7a = sub.add_parser("RUN_U7A", help="Run U7(a) rigid-AM + plastic-SE lateral push-off")
    u7a.add_argument("--mode", required=True, choices=("A_PRIME_0", "BILATERAL_AM"))
    u7a.add_argument("--cells", required=True, type=int, choices=(8, 12, 16))
    u7a.add_argument("--out", required=True, type=Path)

    s3b = sub.add_parser("RUN_3B", help="Run one Stage 3b loose polydisperse compaction arm")
    s3b.add_argument("--kappa", required=True, type=float)
    s3b.add_argument("--contact", required=True, choices=("S", "A", "F"))
    s3b.add_argument("--mu", required=True, type=float)
    s3b.add_argument("--cells", required=True, type=int)
    s3b.add_argument("--n-disks", type=int, default=64)
    s3b.add_argument("--seed", type=int, default=101)
    s3b.add_argument("--unload", action="store_true")
    s3b.add_argument("--out", required=True, type=Path)

    args = p.parse_args(argv)
    engine = load_engine(REPO)
    if args.command == "CHECK_ONLY":
        pk1 = generate_loose_polydisperse_packing(64, 1.0, 0.70, seed=101)
        pk02 = generate_loose_polydisperse_packing(64, 0.20, 0.70, seed=101)
        print(json.dumps(dict(
            label=LABEL, pinned_sources_ok=True, n_pinned_sources=len(engine.source_record()),
            pack_k1=dict(phi0=round(pk1["phi0"], 5), kappa=round(pk1["kappa_actual"], 4), max_ov=pk1["max_overlap"]),
            pack_k02=dict(phi0=round(pk02["phi0"], 5), kappa=round(pk02["kappa_actual"], 4), n_se=pk02["n_se"], n_am=pk02["n_am"], max_ov=pk02["max_overlap"]),
            mpm_steps=0,
        ), indent=2))
        return 0
    if args.command == "RUN_U7A":
        res = run_u7a_arm(engine, mode=args.mode, cells=args.cells, out=args.out)
        print(f"U7A_DONE mode={args.mode} cells={args.cells} s_rel={res['s_rel']} min_fn={res['min_f_am_se_n_MPa']} exc={res['max_coulomb_excess_MPa']} wall={res['elapsed_s']:.1f}s")
        return 0 if res["status"] == "COMPLETE" else 3
    if args.command == "RUN_3B":
        res = run_3b_arm(
            engine, kappa_target=args.kappa, contact=args.contact, mu=args.mu,
            cells_min_d=args.cells, n_disks=args.n_disks, seed=args.seed,
            out=args.out, do_unload=args.unload,
        )
        print(f"3B_DONE k={args.kappa} c={args.contact} mu={args.mu} g={args.cells} s={args.seed} phi_m={res['phi_m_at_target']} phi_d={res['phi_d_at_target']} f_am={res['am_load_share_at_target']} e={res['e_springback']} wall={res['elapsed_s']:.1f}s")
        return 0 if res["status"] == "COMPLETE" else 3
    return 2


if __name__ == "__main__":
    sys.exit(main())
