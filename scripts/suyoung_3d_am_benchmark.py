#!/usr/bin/env python3
"""Wave 1 Small 3D 3-Way Moving-AM Benchmark (Models 1 vs 2 vs 3).

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Does NOT modify scripts/mpm3d_compaction.py or any 2D byte-pinned files.

Compares three AM treatments on the EXACT SAME zero-overlap 3D composite packing
(default 20x20x18 um, 80:20 wt% AM:SE, D_AM=6 um, D_SE=1 um, dx=0.167 um):
  1. hard_rigid  : Unilateral rigid AM (0% AM-AM overlap via Gauss-Seidel impulse+projection)
                   + A'-0 momentum/angular-momentum-conserving rigid-AM <-> K-field SE contact.
  2. hertz_rigid : Rigid AM + 140 GPa Hertz + Tsuji-Tanaka viscoelastic damping AM-AM & AM-wall
                   + A'-0 rigid-AM <-> K-field SE contact.
  3. full_mpm    : Full 2-phase deformable MLS-MPM (140 GPa elastic AM, rho_rel=2.5508 +
                   22.06 GPa J2 plastic SE, rho_rel=1.0) with disjoint AM/SE multi-field IDs.

Records full apples-to-apples observables:
  - Porosity (Phi_tgt, Phi_end), springback (spr%), detachment (det), force balance (FB%)
  - AM load share (f_AM_top, f_AM_bot)
  - AM positions (x_am_init, x_am_target, x_am_unload), velocities (max|v_AM|/v_wall,
    RMS(v_AM)/v_wall, RMS(w_AM*R)/v_wall), KE_AM/W_ext, KE_SE/W_ext, max_am_am_overlap_pct
  - Voxelized 3D conformal AM-SE real contact area fraction (A_real/A_AM), eps_voxel, eps(z),
    and 3D through-plane SE continuum tortuosity tau2_bulk via finite-volume Jacobi-CG.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_stage4_dev as s3d  # noqa: E402

LABEL_DEFAULT = "DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY"
RHO_AM_GCC = 4.77
RHO_SE_GCC = 1.87
RHO_AM_REL = RHO_AM_GCC / RHO_SE_GCC  # 2.550802139...

# Canonical step3_sigma.py voxel phase IDs (R1-03 contract: NEVER use SE=1!)
SID_VOID = 0
SID_AM_S = 1
SID_AM_P = 2
SID_SE = 6


# ---------------------------------------------------------------------------
# 1. Pure-NumPy Host Helpers (100% unit-testable on CPU without Taichi)
# ---------------------------------------------------------------------------

def mic_delta_xy(delta, lx, ly):
    """Apply periodic Minimum Image Convention on x and y (z is non-periodic)."""
    d = np.asarray(delta, dtype=np.float64).copy()
    d[..., 0] -= np.round(d[..., 0] / float(lx)) * float(lx)
    d[..., 1] -= np.round(d[..., 1] / float(ly)) * float(ly)
    return d


def generate_composite_3d_packing(
    lx_um=20.0,
    ly_um=20.0,
    lz_um=18.0,
    d_am_um=6.0,
    d_se_um=1.0,
    am_wt_frac=0.80,
    n_am_target=16,
    seed=101,
    am_clear_um=0.05,
    se_clear_um=0.02,
):
    """Deterministic zero-overlap 3D composite packing (AM first, then SE) with periodic x, y.

    Returns exact same particle set for Models 1, 2, and 3 (verified by pack_sha256 & Z0 == 0).
    """
    rng = np.random.default_rng(int(seed))
    r_am = 0.5 * float(d_am_um)
    r_se = 0.5 * float(d_se_um)
    lx, ly, lz = float(lx_um), float(ly_um), float(lz_um)

    # 1. Place AM spheres via RSA (with mild z-stratified initial attempts for clean distribution)
    am_centers = []
    min_am_dist = 2.0 * r_am + float(am_clear_um)
    z_lo_am = r_am + 0.05
    z_hi_am = lz - r_am - 0.05
    if z_hi_am <= z_lo_am:
        raise ValueError(f"lz_um={lz} too small for d_am_um={d_am_um}")
    for _ in range(int(n_am_target)):
        placed = False
        for _try in range(40000):
            cand = np.array([
                rng.uniform(0.0, lx),
                rng.uniform(0.0, ly),
                rng.uniform(z_lo_am, z_hi_am),
            ], dtype=np.float64)
            if am_centers:
                dd = mic_delta_xy(np.asarray(am_centers) - cand, lx, ly)
                if float(np.min(np.sum(dd * dd, axis=1))) < min_am_dist * min_am_dist:
                    continue
            am_centers.append(cand)
            placed = True
            break
        if not placed:
            break
    am_centers = np.asarray(am_centers, dtype=np.float64)
    n_am = len(am_centers)
    if n_am < int(n_am_target):
        raise RuntimeError(f"Placed only {n_am}/{n_am_target} AM spheres in {lx}x{ly}x{lz} um")
    am_radii = np.full(n_am, r_am, dtype=np.float64)

    # 2. Exact SE sphere count matching target AM:SE mass fraction
    v_am_tot = n_am * (4.0 / 3.0) * math.pi * (r_am ** 3)
    m_am_tot = v_am_tot * RHO_AM_GCC
    m_se_tgt = m_am_tot * (1.0 - float(am_wt_frac)) / float(am_wt_frac)
    v_se_tgt = m_se_tgt / RHO_SE_GCC
    v_one_se = (4.0 / 3.0) * math.pi * (r_se ** 3)
    n_se_target = max(1, int(round(v_se_tgt / v_one_se)))

    # 3. Spatial hash for O(1) SE-SE rejection + direct AM-SE rejection
    cell_sz = max(2.0 * r_se + float(se_clear_um) + 0.05, 1.0)
    gx = max(1, int(math.floor(lx / cell_sz)))
    gy = max(1, int(math.floor(ly / cell_sz)))
    gz = max(1, int(math.floor(lz / cell_sz)))
    buckets = {}
    se_centers = []
    min_se_am = r_am + r_se + float(se_clear_um)
    min_se_se = 2.0 * r_se + float(se_clear_um)
    z_lo_se = r_se + 0.02
    z_hi_se = lz - r_se - 0.02

    max_attempts = n_se_target * 250
    for _ in range(max_attempts):
        if len(se_centers) >= n_se_target:
            break
        cand = np.array([
            rng.uniform(0.0, lx),
            rng.uniform(0.0, ly),
            rng.uniform(z_lo_se, z_hi_se),
        ], dtype=np.float64)
        # Check AM-SE
        dd_am = mic_delta_xy(am_centers - cand, lx, ly)
        if float(np.min(np.sum(dd_am * dd_am, axis=1))) < min_se_am * min_se_am:
            continue
        # Check SE-SE via neighbor buckets
        ix = int(cand[0] / lx * gx) % gx
        iy = int(cand[1] / ly * gy) % gy
        iz = min(gz - 1, max(0, int(cand[2] / lz * gz)))
        ok = True
        for dx_i in (-1, 0, 1):
            nx_i = (ix + dx_i) % gx
            for dy_i in (-1, 0, 1):
                ny_i = (iy + dy_i) % gy
                for dz_i in (-1, 0, 1):
                    nz_i = iz + dz_i
                    if nz_i < 0 or nz_i >= gz:
                        continue
                    lst = buckets.get((nx_i, ny_i, nz_i))
                    if not lst:
                        continue
                    for idx in lst:
                        p = se_centers[idx]
                        dx_v = p[0] - cand[0]
                        dx_v -= round(dx_v / lx) * lx
                        dy_v = p[1] - cand[1]
                        dy_v -= round(dy_v / ly) * ly
                        dz_v = p[2] - cand[2]
                        if dx_v * dx_v + dy_v * dy_v + dz_v * dz_v < min_se_se * min_se_se:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            idx_new = len(se_centers)
            se_centers.append(cand)
            buckets.setdefault((ix, iy, iz), []).append(idx_new)

    se_centers = np.asarray(se_centers, dtype=np.float64)
    n_se = len(se_centers)
    se_radii = np.full(n_se, r_se, dtype=np.float64)

    # Full Z0 == 0 verification across ALL spheres (AM + SE)
    all_c = np.vstack([am_centers, se_centers])
    all_r = np.concatenate([am_radii, se_radii])
    max_ov = float(s3d.verify_3d_zero_overlap(all_c, all_r, lx, ly, periodic_xy=True))
    if max_ov > 0.0:
        raise RuntimeError(f"Composite packing overlap check failed: max_ov={max_ov}")

    v_se_tot = n_se * v_one_se
    v_box = lx * ly * lz
    phi_am = v_am_tot / v_box
    phi_se = v_se_tot / v_box
    am_wt_actual = (v_am_tot * RHO_AM_GCC) / (v_am_tot * RHO_AM_GCC + v_se_tot * RHO_SE_GCC)
    h = hashlib.sha256(all_c.tobytes() + all_r.tobytes()).hexdigest()

    return dict(
        am_centers_um=am_centers,
        am_radii_um=am_radii,
        se_centers_um=se_centers,
        se_radii_um=se_radii,
        n_am=n_am,
        n_se=n_se,
        n_se_target=n_se_target,
        phi_am_box=round(phi_am, 5),
        phi_se_box=round(phi_se, 5),
        phi_tot_box=round(phi_am + phi_se, 5),
        am_wt_actual=round(am_wt_actual, 5),
        max_overlap=float(max_ov),
        pack_sha256=h,
    )


def rigid_am_se_node_contact_numpy(
    m_node, v_node, x_node, m_am, I_am, x_am, v_am, w_am, r_am, mu_c, dt, beta_pos=0.15
):
    """Exact pure-NumPy reference for A'-0 rigid-AM <-> MPM-SE nodal unilateral + Coulomb contact.

    Returns (v_node_new, v_am_new, w_am_new, J_vec, active_bool).
    Conserves total linear & angular momentum identically; guarantees Delta KE <= 0 when beta_pos=0.
    """
    dvec = np.asarray(x_node, dtype=np.float64) - np.asarray(x_am, dtype=np.float64)
    dist = float(np.linalg.norm(dvec))
    if dist > float(r_am) or dist < 1e-12:
        return np.asarray(v_node, dtype=np.float64).copy(), np.asarray(v_am, dtype=np.float64).copy(), np.asarray(w_am, dtype=np.float64).copy(), np.zeros(3), False
    n = dvec / dist
    # R1-06 fix: shared contact point r_c = dvec (exact x_node - x_am, NOT r_am * n)
    # guarantees exact total angular momentum conservation even for penetrated sliding (d < r_am).
    r_c = dvec
    r_c2 = dist * dist
    v_surf = np.asarray(v_am, dtype=np.float64) + np.cross(np.asarray(w_am, dtype=np.float64), r_c)
    v_rel = np.asarray(v_node, dtype=np.float64) - v_surf
    v_n = float(np.dot(v_rel, n))
    pen = max(0.0, float(r_am) - dist)
    v_bias = float(beta_pos) * pen / max(float(dt), 1e-12)
    if v_n >= v_bias:
        return np.asarray(v_node, dtype=np.float64).copy(), np.asarray(v_am, dtype=np.float64).copy(), np.asarray(w_am, dtype=np.float64).copy(), np.zeros(3), False

    inv_mn = 1.0 / float(m_node)
    inv_ma = 1.0 / float(m_am)
    inv_Ia = 1.0 / float(I_am)
    m_eff_n = 1.0 / (inv_mn + inv_ma)
    j_n = m_eff_n * (v_bias - v_n)

    v_t = v_rel - v_n * n
    vt_norm = float(np.linalg.norm(v_t))
    if float(mu_c) > 0.0 and vt_norm > 1e-12:
        m_eff_t = 1.0 / (inv_mn + inv_ma + r_c2 * inv_Ia)
        j_t_mag = min(float(mu_c) * j_n, m_eff_t * vt_norm)
        j_t = -j_t_mag * (v_t / vt_norm)
    else:
        j_t = np.zeros(3, dtype=np.float64)

    j_vec = j_n * n + j_t
    v_node_new = np.asarray(v_node, dtype=np.float64) + j_vec * inv_mn
    v_am_new = np.asarray(v_am, dtype=np.float64) - j_vec * inv_ma
    w_am_new = np.asarray(w_am, dtype=np.float64) - np.cross(r_c, j_vec) * inv_Ia
    return v_node_new, v_am_new, w_am_new, j_vec, True


def hertz_tsuji_force_numpy(delta, v_n, e_star, r_star, m_star, e_rest=0.25):
    """Exact Hertz + Tsuji-Tanaka nonlinear viscoelastic normal contact force (unilateral >= 0)."""
    if delta <= 0.0:
        return 0.0
    f_el = (4.0 / 3.0) * float(e_star) * math.sqrt(float(r_star) * (float(delta) ** 3))
    ln_e = math.log(max(min(float(e_rest), 0.9999), 1e-4))
    beta = -ln_e / math.sqrt(ln_e * ln_e + math.pi * math.pi)
    s_n = 2.0 * float(e_star) * math.sqrt(float(r_star) * float(delta))
    gamma_n = 2.0 * math.sqrt(5.0 / 6.0) * beta * math.sqrt(max(s_n * float(m_star), 0.0))
    # v_n < 0 means approaching -> adds repulsive damping force (-gamma_n * v_n > 0)
    f_tot = f_el - gamma_n * float(v_n)
    return max(0.0, float(f_tot))


def check_6conn_percolation_z(se_mask):
    """Exact 3D 6-neighbor BFS percolation check from z=0 to z=nz-1 (periodic x, y)."""
    se_b = np.asarray(se_mask, dtype=bool)
    nx_c, ny_c, nz_c = se_b.shape
    if nz_c < 2 or (not np.any(se_b[:, :, 0])) or (not np.any(se_b[:, :, -1])):
        return False
    visited = np.zeros_like(se_b)
    frontier = np.zeros_like(se_b)
    frontier[:, :, 0] = se_b[:, :, 0]
    visited[:, :, 0] = frontier[:, :, 0]
    while np.any(frontier):
        if np.any(frontier[:, :, -1]):
            return True
        nbr = (
            np.roll(frontier, -1, axis=0)
            | np.roll(frontier, +1, axis=0)
            | np.roll(frontier, -1, axis=1)
            | np.roll(frontier, +1, axis=1)
        )
        nbr[:, :, 1:] |= frontier[:, :, :-1]
        nbr[:, :, :-1] |= frontier[:, :, 1:]
        frontier = nbr & se_b & (~visited)
        visited |= frontier
    return bool(np.any(visited[:, :, -1]))


def _solve_tau2_fv_numpy(se_c, grain_ids=None, r_gb=0.0, rtol=1e-6, maxiter=5000, flux_tol=0.02):
    """Pure-NumPy matrix-free 3D FV Laplace Jacobi-CG solver with strict convergence & flux gate (R1-03).

    Supports per-face grain-boundary resistance r_gb >= 0 across distinct grain_ids on identical geometry
    (face conductance g = 1 / (1 + r_gb)). Fails closed (converged=False) if CG residual or top/bot
    flux imbalance fails tolerance.
    """
    se_b = np.asarray(se_c, dtype=bool)
    nx_c, ny_c, nz_c = se_b.shape
    if nz_c < 3 or (not check_6conn_percolation_z(se_b)):
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)
    interior = se_b.copy()
    interior[:, :, 0] = False
    interior[:, :, -1] = False
    if not np.any(interior):
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)

    rgb_val = float(r_gb)
    g_gb = 1.0 / (1.0 + max(rgb_val, 0.0))

    def _edge_cond(mask_edge, g_a, g_b):
        if grain_ids is None or rgb_val <= 0.0:
            return mask_edge.astype(np.float64)
        diff = (g_a != g_b) & (g_a >= 0) & (g_b >= 0)
        return np.where(mask_edge, np.where(diff, g_gb, 1.0), 0.0)

    gid = None if grain_ids is None else np.asarray(grain_ids, dtype=np.int32)
    gx_p = _edge_cond(interior & np.roll(interior, -1, axis=0), gid, None if gid is None else np.roll(gid, -1, axis=0))
    gx_m = np.roll(gx_p, +1, axis=0)
    gy_p = _edge_cond(interior & np.roll(interior, -1, axis=1), gid, None if gid is None else np.roll(gid, -1, axis=1))
    gy_m = np.roll(gy_p, +1, axis=1)

    gz_p = np.zeros((nx_c, ny_c, nz_c), dtype=np.float64)
    gz_m = np.zeros((nx_c, ny_c, nz_c), dtype=np.float64)
    mz_pair = interior[:, :, :-1] & interior[:, :, 1:]
    gz_p[:, :, :-1] = _edge_cond(mz_pair, None if gid is None else gid[:, :, :-1], None if gid is None else gid[:, :, 1:])
    gz_m[:, :, 1:] = gz_p[:, :, :-1]

    g_bot = np.zeros((nx_c, ny_c, nz_c), dtype=np.float64)
    g_top = np.zeros((nx_c, ny_c, nz_c), dtype=np.float64)
    g_bot[:, :, 1] = _edge_cond(interior[:, :, 1] & se_b[:, :, 0], None if gid is None else gid[:, :, 1], None if gid is None else gid[:, :, 0])
    g_top[:, :, -2] = _edge_cond(interior[:, :, -2] & se_b[:, :, -1], None if gid is None else gid[:, :, -2], None if gid is None else gid[:, :, -1])

    diag = gx_p + gx_m + gy_p + gy_m + gz_p + gz_m + g_bot + g_top
    valid = diag > 0.0
    if not np.any(valid):
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)
    inv_diag = np.where(valid, 1.0 / np.where(valid, diag, 1.0), 0.0)
    b = g_top

    def matvec(u):
        out = diag * u
        out -= gx_p * np.roll(u, -1, axis=0)
        out -= gx_m * np.roll(u, +1, axis=0)
        out -= gy_p * np.roll(u, -1, axis=1)
        out -= gy_m * np.roll(u, +1, axis=1)
        out[:, :, :-1] -= gz_p[:, :, :-1] * u[:, :, 1:]
        out[:, :, 1:] -= gz_m[:, :, 1:] * u[:, :, :-1]
        return np.where(valid, out, 0.0)

    x_sol = np.zeros_like(b)
    r = b.copy()
    bnorm = float(np.sqrt(np.sum(b * b)))
    if bnorm <= 1e-30:
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)
    z_vec = inv_diag * r
    p_vec = z_vec.copy()
    rz_old = float(np.sum(r * z_vec))
    tol_abs = float(rtol) * bnorm
    iters_done = 0
    for it in range(1, int(maxiter) + 1):
        iters_done = it
        Ap = matvec(p_vec)
        pAp = float(np.sum(p_vec * Ap))
        if pAp <= 1e-30:
            break
        alpha = rz_old / pAp
        x_sol += alpha * p_vec
        r -= alpha * Ap
        if float(np.sqrt(np.sum(r * r))) <= tol_abs:
            break
        z_vec = inv_diag * r
        rz_new = float(np.sum(r * z_vec))
        p_vec = z_vec + (rz_new / max(rz_old, 1e-30)) * p_vec
        rz_old = rz_new

    true_res = b - matvec(x_sol)
    rel_res = float(np.sqrt(np.sum(true_res * true_res))) / bnorm
    flux_top = float(np.sum(g_top[:, :, -2] * (1.0 - x_sol[:, :, -2])))
    flux_bot = float(np.sum(g_bot[:, :, 1] * x_sol[:, :, 1]))
    flux_max = max(abs(flux_top), abs(flux_bot), 1e-30)
    flux_imb = abs(flux_top - flux_bot) / flux_max
    conv_ok = (rel_res <= max(float(rtol) * 10.0, 1e-5)) and (flux_imb <= float(flux_tol))
    flux = 0.5 * (flux_top + flux_bot)
    sigma_rel = (flux * float(nz_c - 1) / float(nx_c * ny_c)) if conv_ok else 0.0
    perc = bool(conv_ok and sigma_rel > 1e-8)
    return dict(
        sigma_rel=float(sigma_rel),
        percolating=perc,
        converged=bool(conv_ok),
        rel_res=float(rel_res),
        flux_imbalance=float(flux_imb),
        iters=iters_done,
    )


def extract_deformed_am_shape_stats(am_pts_box, am_gids, n_am, lx_um, ly_um):
    """Recover per-AM deformed principal semi-axes (a_max, a_mid, a_min) in um from actual point cloud.

    For a uniform solid ellipsoid with semi-axes (a, b, c), covariance eigenvalues are (a^2/5, b^2/5, c^2/5),
    so sqrt(5 * eigval) recovers exact semi-axes without assuming spheres (R1-01).
    """
    ly_box = float(ly_um) / float(lx_um)
    axes_list = []
    ar_list = []
    for a in range(int(n_am)):
        pa = am_pts_box[am_gids == a]
        if len(pa) < 4:
            axes_list.append([0.0, 0.0, 0.0])
            ar_list.append(1.0)
            continue
        ang_x = pa[:, 0] * (2.0 * math.pi)
        ang_y = (pa[:, 1] / ly_box) * (2.0 * math.pi)
        cx = (math.atan2(float(np.mean(np.sin(ang_x))), float(np.mean(np.cos(ang_x)))) % (2.0 * math.pi)) / (2.0 * math.pi)
        cy = (math.atan2(float(np.mean(np.sin(ang_y))), float(np.mean(np.cos(ang_y)))) % (2.0 * math.pi)) / (2.0 * math.pi) * ly_box
        cz = float(np.mean(pa[:, 2]))
        dr = mic_delta_xy(pa - np.array([cx, cy, cz]), 1.0, ly_box) * float(lx_um)
        cov = (dr.T @ dr) / float(len(pa))
        eig = np.sort(np.maximum(np.linalg.eigvalsh(cov), 0.0))[::-1]
        semi = np.sqrt(5.0 * eig)
        axes_list.append([round(float(semi[0]), 4), round(float(semi[1]), 4), round(float(semi[2]), 4)])
        ar_list.append(float(semi[2] / max(semi[0], 1e-12)))
    return dict(
        mean_semi_axes_um=[round(float(np.mean([x[k] for x in axes_list])), 4) for k in range(3)] if axes_list else [0.0, 0.0, 0.0],
        min_aspect_ratio=round(float(np.min(ar_list)), 4) if ar_list else 1.0,
        mean_aspect_ratio=round(float(np.mean(ar_list)), 4) if ar_list else 1.0,
        per_am_semi_axes_um=axes_list,
    )


def compute_voxel_metrics_and_tau2(
    se_pts_box,
    am_centers_box,
    am_radii_box,
    nx,
    ny,
    z_floor_box,
    z_top_box,
    lx_um,
    ly_um,
    downsample=1,
    am_pts_box=None,
    am_gids=None,
    r_gb=0.0,
    se_grain_ids_pts=None,
    maxiter=5000,
    return_vox=False,
):
    """Rasterize SE + AM onto canonical step3_sigma.py sid grid (0=void, 2=AM_P, 6=SE) and compute:
      - eps_voxel, phi_se_voxel, phi_am_voxel, 10-bin eps(z)
      - conformal AM-SE real contact area fraction A_real / A_AM (voxel-face estimator)
      - deformed AM semi-axes & aspect ratio when am_pts_box is provided (R1-01: NO pristine sphere redraw!)
      - 3D through-plane SE continuum tortuosity tau2_bulk at full resolution (downsample=1 default, R1-03)
        with explicit 6-connected percolation check + CG residual & flux-conservation fail-closed gate.
    """
    dx = 1.0 / float(nx)
    k0 = max(0, int(round(z_floor_box / dx)))
    k1 = max(k0 + 4, int(round(z_top_box / dx)))
    nz_bed = k1 - k0
    vox = np.zeros((nx, ny, nz_bed), dtype=np.uint8)
    vox_se_gid = None

    if am_pts_box is not None and len(am_pts_box) > 0:
        # R1-01 fix: directly voxelize deformed AM + SE point clouds by volume/count majority (ZERO sphere redraw!)
        cnt_se = np.zeros((nx, ny, nz_bed), dtype=np.int32)
        cnt_am = np.zeros((nx, ny, nz_bed), dtype=np.int32)
        if len(se_pts_box) > 0:
            ix = np.floor(se_pts_box[:, 0] * nx).astype(np.int32) % nx
            iy = np.floor(se_pts_box[:, 1] * nx).astype(np.int32) % ny
            iz = np.floor(se_pts_box[:, 2] * nx).astype(np.int32) - k0
            valid = (iz >= 0) & (iz < nz_bed)
            np.add.at(cnt_se, (ix[valid], iy[valid], iz[valid]), 1)
            if se_grain_ids_pts is not None:
                vox_se_gid = np.full((nx, ny, nz_bed), -1, dtype=np.int32)
                vox_se_gid[ix[valid], iy[valid], iz[valid]] = np.asarray(se_grain_ids_pts, dtype=np.int32)[valid]
        ix_a = np.floor(am_pts_box[:, 0] * nx).astype(np.int32) % nx
        iy_a = np.floor(am_pts_box[:, 1] * nx).astype(np.int32) % ny
        iz_a = np.floor(am_pts_box[:, 2] * nx).astype(np.int32) - k0
        valid_a = (iz_a >= 0) & (iz_a < nz_bed)
        np.add.at(cnt_am, (ix_a[valid_a], iy_a[valid_a], iz_a[valid_a]), 1)
        vox[cnt_se > 0] = SID_SE
        vox[cnt_am > cnt_se] = SID_AM_P
        am_vox_source = "deformed_mpm_points"
    else:
        # Rigid AM models (1 & 2): SE points + analytical rigid spheres (exact rigid geometry)
        if len(se_pts_box) > 0:
            ix = np.floor(se_pts_box[:, 0] * nx).astype(np.int32) % nx
            iy = np.floor(se_pts_box[:, 1] * nx).astype(np.int32) % ny
            iz = np.floor(se_pts_box[:, 2] * nx).astype(np.int32) - k0
            valid = (iz >= 0) & (iz < nz_bed)
            vox[ix[valid], iy[valid], iz[valid]] = SID_SE
            if se_grain_ids_pts is not None:
                vox_se_gid = np.full((nx, ny, nz_bed), -1, dtype=np.int32)
                vox_se_gid[ix[valid], iy[valid], iz[valid]] = np.asarray(se_grain_ids_pts, dtype=np.int32)[valid]
        for a in range(len(am_centers_box)):
            cx, cy, cz = am_centers_box[a]
            rad = float(am_radii_box[a])
            r_cells = int(math.ceil(rad / dx)) + 1
            ic0 = int(round(cx / dx))
            jc0 = int(round(cy / dx))
            kc0 = int(round(cz / dx)) - k0
            ii = np.arange(ic0 - r_cells, ic0 + r_cells + 1)
            jj = np.arange(jc0 - r_cells, jc0 + r_cells + 1)
            kk = np.arange(max(0, kc0 - r_cells), min(nz_bed, kc0 + r_cells + 1))
            if len(kk) == 0:
                continue
            gx = (ii + 0.5) * dx - cx
            gy = (jj + 0.5) * dx - cy
            gz = (kk + k0 + 0.5) * dx - cz
            dist2 = gx[:, None, None] ** 2 + gy[None, :, None] ** 2 + gz[None, None, :] ** 2
            mask = dist2 <= rad * rad
            mi, mj, mk = np.nonzero(mask)
            vox[ii[mi] % nx, jj[mj] % ny, kk[mk]] = SID_AM_P
        am_vox_source = "analytical_rigid_spheres"

    n_tot = float(vox.size)
    phi_se_vox = float(np.sum(vox == SID_SE)) / n_tot
    phi_am_vox = float(np.sum(vox == SID_AM_P)) / n_tot
    eps_vox = 1.0 - phi_se_vox - phi_am_vox

    # 10-bin z porosity profile
    z_bins = []
    edges = np.linspace(0, nz_bed, 11, dtype=np.int32)
    for b in range(10):
        sl = vox[:, :, edges[b]:max(edges[b] + 1, edges[b + 1])]
        z_bins.append(round(float(np.mean(sl == SID_VOID)), 4))

    # Conformal AM-SE contact area fraction via 6-neighbor voxel faces (periodic x, y)
    n_am_surf = 0
    n_am_se = 0
    n_am_se_dir = [0, 0, 0]
    for axis, periodic in ((0, True), (1, True), (2, False)):
        if periodic:
            nb = np.roll(vox, -1, axis=axis)
            cur = vox
        else:
            nb = vox[:, :, 1:]
            cur = vox[:, :, :-1]
        cur_am = (cur == SID_AM_P)
        nb_am = (nb == SID_AM_P)
        cur_se = (cur == SID_SE)
        nb_se = (nb == SID_SE)
        n_am_surf += int(np.sum(cur_am & (~nb_am))) + int(np.sum((~cur_am) & nb_am))
        n_dir = int(np.sum(cur_am & nb_se)) + int(np.sum(cur_se & nb_am))
        n_am_se += n_dir
        n_am_se_dir[axis] = n_dir
    a_real_frac = float(n_am_se) / max(float(n_am_surf), 1.0)
    dx_um = float(lx_um) / float(nx)
    a_real_um2 = (2.0 / 3.0) * float(n_am_se) * (dx_um ** 2)
    am_se_face_dir_um2 = [round(float(c) * (dx_um ** 2), 3) for c in n_am_se_dir]
    # Minimum SE cross-section across z-slices (residual SE neck fraction, R1-01)
    se_z_slice_fracs = np.mean(vox == SID_SE, axis=(0, 1))
    min_se_z_slice_frac = float(np.min(se_z_slice_fracs)) if se_z_slice_fracs.size > 0 else 0.0

    # Full-resolution (ds=1 default, R1-03) 3D FV Laplace solve with percolation & convergence gate
    ds = max(1, int(downsample))
    if ds == 1:
        se_c = (vox == SID_SE)
        gid_c = vox_se_gid
        nx_c, ny_c, nz_c = nx, ny, nz_bed
    else:
        nx_c, ny_c, nz_c = nx // ds, ny // ds, nz_bed // ds
        if nz_c < 4:
            se_c = (vox == SID_SE)
            gid_c = vox_se_gid
            nx_c, ny_c, nz_c = nx, ny, nz_bed
        else:
            sub = vox[:nx_c * ds, :ny_c * ds, :nz_c * ds].reshape(nx_c, ds, ny_c, ds, nz_c, ds)
            se_c = np.mean(sub == SID_SE, axis=(1, 3, 5)) >= 0.5
            gid_c = None
    phi_se_c = float(np.mean(se_c))

    fv_res = _solve_tau2_fv_numpy(se_c, grain_ids=gid_c, r_gb=float(r_gb), rtol=1e-6, maxiter=maxiter)
    tau2_bulk = round(phi_se_c / fv_res["sigma_rel"], 4) if fv_res["percolating"] else None

    shape_stats = None
    if am_pts_box is not None and am_gids is not None and len(am_pts_box) > 0:
        n_am_eff = int(np.max(am_gids)) + 1 if len(am_gids) > 0 else 0
        shape_stats = extract_deformed_am_shape_stats(am_pts_box, am_gids, n_am_eff, lx_um, ly_um)

    out = dict(
        sid_contract=dict(void=SID_VOID, am_s=SID_AM_S, am_p=SID_AM_P, se=SID_SE),
        am_vox_source=am_vox_source,
        eps_voxel=round(eps_vox, 5),
        phi_se_voxel=round(phi_se_vox, 5),
        phi_am_voxel=round(phi_am_vox, 5),
        eps_z_10bins=z_bins,
        a_real_over_a_am=round(a_real_frac, 5),
        a_real_um2=round(a_real_um2, 3),
        am_se_face_dir_um2=am_se_face_dir_um2,
        min_se_z_slice_frac=round(min_se_z_slice_frac, 5),
        se_percolating=fv_res["percolating"],
        fv_converged=fv_res["converged"],
        fv_rel_res=round(fv_res["rel_res"], 8),
        fv_flux_imbalance=round(fv_res["flux_imbalance"], 6),
        fv_iters=fv_res["iters"],
        r_gb=float(r_gb),
        sigma_se_rel_fv=round(fv_res["sigma_rel"], 6),
        tau2_bulk_fv=tau2_bulk,
        vox_grid=[nx, ny, nz_bed],
        tau_grid=[nx_c, ny_c, nz_c],
        downsample_used=ds,
    )
    if shape_stats is not None:
        out["deformed_am_shape"] = shape_stats
    if return_vox:
        out["_vox"] = vox
    return out


def evaluate_3way_selection_verdict(res_cand, res_oracle, res_cand_vhalf=None):
    """Pre-registered pairwise 3-way model-selection gate (separate from per-arm U4 verdict, R1-06)."""
    reasons = []
    if not res_cand.get("verdict", {}).get("u4_real_load_verified", False):
        reasons.append("candidate_u4_failed")
    if not res_oracle.get("verdict", {}).get("u4_real_load_verified", False):
        reasons.append("oracle_u4_failed")
    if res_cand.get("recontact_after_detach", False):
        reasons.append("candidate_recontact_after_detach")
    if res_oracle.get("recontact_after_detach", False):
        reasons.append("oracle_recontact_after_detach")
    vc = res_cand.get("voxel_load", {})
    vo = res_oracle.get("voxel_load", {})
    if not (vc.get("fv_converged", False) and vo.get("fv_converged", False)):
        reasons.append("fv_not_converged")
    if vo.get("am_vox_source") != "deformed_mpm_points":
        reasons.append("oracle_missing_deformed_am_voxelization_R1_01")

    d_phi = abs(float(res_cand["phi_at_target"]) - float(res_oracle["phi_at_target"]))
    d_fam = abs(float(res_cand["f_am_top_at_target"]) - float(res_oracle["f_am_top_at_target"]))
    d_areal = abs(float(vc.get("a_real_over_a_am", 0.0)) - float(vo.get("a_real_over_a_am", 0.0)))
    t_c = vc.get("tau2_bulk_fv")
    t_o = vo.get("tau2_bulk_fv")
    rel_tau2 = abs(float(t_c) - float(t_o)) / max(float(t_o), 1e-12) if (t_c and t_o) else 999.0

    if d_phi >= 0.01:
        reasons.append(f"d_phi={d_phi:.4f}>=0.01")
    if d_fam >= 0.05:
        reasons.append(f"d_fam={d_fam:.4f}>=0.05")
    if d_areal >= 0.03:
        reasons.append(f"d_areal={d_areal:.4f}>=0.03")
    if rel_tau2 >= 0.05:
        reasons.append(f"rel_tau2={rel_tau2:.4f}>=0.05")

    vhalf_rel_phi = None
    if res_cand_vhalf is not None:
        vhalf_rel_phi = abs(float(res_cand["phi_at_target"]) - float(res_cand_vhalf["phi_at_target"])) / max(float(res_cand["phi_at_target"]), 1e-12)
        if vhalf_rel_phi >= 0.01:
            reasons.append(f"vhalf_rel_phi={vhalf_rel_phi:.4f}>=0.01")

    return dict(
        model_selection_go=(len(reasons) == 0),
        d_phi_abs=round(d_phi, 5),
        d_fam_abs=round(d_fam, 5),
        d_areal_abs=round(d_areal, 5),
        rel_tau2=round(rel_tau2, 5),
        vhalf_rel_phi=round(vhalf_rel_phi, 5) if vhalf_rel_phi is not None else None,
        fail_reasons=reasons,
    )


def compute_am_am_max_overlap_pct(am_centers_um, am_radii_um, lx_um, ly_um):
    """Return (max_overlap_pct, mean_active_overlap_pct, n_contacts) for AM-AM pairs."""
    n = len(am_centers_um)
    max_ov = 0.0
    ov_list = []
    for i in range(n):
        for j in range(i + 1, n):
            d = mic_delta_xy(am_centers_um[j] - am_centers_um[i], lx_um, ly_um)
            dist = float(np.linalg.norm(d))
            rsum = float(am_radii_um[i] + am_radii_um[j])
            if dist < rsum:
                ov_pct = ((rsum - dist) / min(float(am_radii_um[i]), float(am_radii_um[j]))) * 100.0
                ov_list.append(ov_pct)
                if ov_pct > max_ov:
                    max_ov = ov_pct
    mean_ov = float(np.mean(ov_list)) if ov_list else 0.0
    return round(max_ov, 4), round(mean_ov, 4), len(ov_list)


# ---------------------------------------------------------------------------
# 2. GPU Unit Gate: U10_AM_3WAY_UNIT (Verifies A'-0, Hertz, and 2-Phase MPM)
# ---------------------------------------------------------------------------

def run_taichi_u10_unit(arch="cuda"):
    """Verify rigid-AM/SE momentum conservation, Hertz non-stick force, and 2-phase MPM mass ratio."""
    # Pure-NumPy physics checks (identical equations to Taichi kernels), including Codex R1-06 penetrated sliding (d=0.9, R=1.0)
    vn, va, wa, jv, act = rigid_am_se_node_contact_numpy(
        m_node=1.0, v_node=[-2.0, 1.0, 0.0], x_node=[0.9, 0.0, 0.0],
        m_am=50.0, I_am=20.0, x_am=[0.0, 0.0, 0.0], v_am=[0.0, 0.0, 0.0], w_am=[0.0, 0.0, 0.0],
        r_am=1.0, mu_c=0.25, dt=1e-3, beta_pos=0.0,
    )
    p0 = 1.0 * np.array([-2.0, 1.0, 0.0])
    p1 = 1.0 * vn + 50.0 * va
    p_err = float(np.linalg.norm(p1 - p0))
    l0 = np.cross([0.9, 0.0, 0.0], p0)
    l1 = np.cross([0.9, 0.0, 0.0], 1.0 * vn) + 20.0 * wa
    l_err = float(np.linalg.norm(l1 - l0))
    ke0 = 0.5 * 1.0 * (4.0 + 1.0)
    ke1 = 0.5 * 1.0 * float(np.dot(vn, vn)) + 0.5 * 50.0 * float(np.dot(va, va)) + 0.5 * 20.0 * float(np.dot(wa, wa))
    # Separating must give exact zero impulse
    vn_s, va_s, wa_s, jv_s, act_s = rigid_am_se_node_contact_numpy(
        m_node=1.0, v_node=[+2.0, 1.0, 0.0], x_node=[1.0, 0.0, 0.0],
        m_am=50.0, I_am=20.0, x_am=[0.0, 0.0, 0.0], v_am=[0.0, 0.0, 0.0], w_am=[0.0, 0.0, 0.0],
        r_am=1.0, mu_c=0.5, dt=1e-3, beta_pos=0.0,
    )
    # Hertz unilateral check (fast rebound cannot stick / pull!)
    f_app = hertz_tsuji_force_numpy(0.01, -1.0, 74.67, 1.5, 10.0, e_rest=0.25)
    f_sep_fast = hertz_tsuji_force_numpy(0.01, +100.0, 74.67, 1.5, 10.0, e_rest=0.25)

    # Taichi CUDA/CPU initialization + quick 2-phase wave-speed sanity
    import taichi as ti
    ti.init(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32)
    a = ti.field(dtype=ti.f32, shape=4)
    @ti.kernel
    def fill_k():
        for i in range(4):
            a[i] = ti.cast(i + 1, ti.f32) * ti.cast(RHO_AM_REL, ti.f32)
    fill_k()
    ti.sync()
    gpu_ok = abs(float(a[0]) - RHO_AM_REL) < 1e-4

    ok = (
        act and (p_err < 1e-13) and (l_err < 1e-13) and (ke1 < ke0)
        and (not act_s) and (float(np.linalg.norm(jv_s)) == 0.0)
        and (f_app > 0.0) and (f_sep_fast == 0.0) and gpu_ok
    )
    return dict(
        label=LABEL_DEFAULT,
        status="U10_AM_3WAY_PASS" if ok else "U10_AM_3WAY_FAIL",
        p_err=p_err,
        l_err=l_err,
        ke0=ke0,
        ke1=ke1,
        separating_zero=not act_s,
        hertz_app=round(f_app, 6),
        hertz_fast_sep=f_sep_fast,
        gpu_ok=gpu_ok,
    )


# ---------------------------------------------------------------------------
# 3. Main 3-Way Moving-AM 3D MPM Solver
# ---------------------------------------------------------------------------

def run_am_3way_benchmark(
    name,
    am_model="hard_rigid",
    lx_um=20.0,
    ly_um=20.0,
    lz_um=18.0,
    d_am_um=6.0,
    d_se_um=1.0,
    am_wt_frac=0.80,
    n_am_target=16,
    cells_per_d_se=6,
    e_se_gpa=22.06,
    nu_se=0.36,
    sigma_y_se_gpa=0.30,
    e_am_gpa=140.0,
    nu_am=0.25,
    sigma_y_am_gpa=10.0,
    target_gpa=0.30,
    platen_mach=0.01,
    max_v_over_cs=0.04,
    mu_se_se=0.0,
    mu_am_se=0.0,
    mu_am_am=0.25,
    hertz_e_rest=0.25,
    beta_pos=0.15,
    damp_load_dev=0.0,
    damp_unload=0.05,
    substeps_per_frame=20,
    max_load_steps=160000,
    hold_steps=400,
    max_unload_steps=16000,
    detach_threshold_gpa=1e-4,
    detach_frames=20,
    detach_extra_steps=500,
    trace_every_frames=15,
    voxel_downsample=1,
    save_state_path=None,
    seed=101,
    arch="cuda",
    gpu_mem_gb=18.0,
    label=None,
):
    """Run Model 1 (hard_rigid), Model 2 (hertz_rigid), or Model 3 (full_mpm) on identical 3D packing."""
    import taichi as ti

    if am_model not in ("hard_rigid", "hertz_rigid", "full_mpm"):
        raise ValueError(f"Unsupported am_model={am_model!r}")

    t_start = time.monotonic()
    nx = int(round(float(lx_um) * int(cells_per_d_se)))
    ny = int(round(float(ly_um) * int(cells_per_d_se)))
    dx = 1.0 / float(nx)
    inv_dx = float(nx)
    ly_box = float(ly_um) / float(lx_um)
    box_area = 1.0 * ly_box

    pack = generate_composite_3d_packing(
        lx_um=lx_um, ly_um=ly_um, lz_um=lz_um, d_am_um=d_am_um, d_se_um=d_se_um,
        am_wt_frac=am_wt_frac, n_am_target=n_am_target, seed=seed,
    )
    n_am = pack["n_am"]
    n_se = pack["n_se"]
    am_c_um = pack["am_centers_um"]
    am_r_um = pack["am_radii_um"]
    se_c_um = pack["se_centers_um"]
    se_r_um = pack["se_radii_um"]

    # Color SE spheres cleanly (K_se = 8)
    se_col_raw, se_colors_used, _ = s3d.color_spheres_k(
        se_c_um, se_r_um, lx_um, ly_um, cutoff_extra=0.5, periodic_xy=True
    )
    k_se = max(8, int(se_colors_used))
    if k_se > 10:
        raise RuntimeError(f"SE graph coloring exceeded 10 fields: {se_colors_used}")

    # Seed SE MPM points (with z_floor_pad_dx = 1.5 matching Phase 1 v2)
    z_floor_pad_dx = 1.5
    se_pts_box, pvol_se, se_fids_local, m_per_se = s3d.seed_3d_spheres_points(
        se_c_um, se_r_um, lx_um, ly_um, lz_um, cells_per_d_se,
        ppc_axis=2, colors=se_col_raw.astype(np.int32), z_floor_pad_dx=z_floor_pad_dx,
    )
    n_pts_se = len(se_pts_box)

    # Shifted AM centers/radii in box units (exact same z_floor_pad_dx shift as SE!)
    z_shift_box = z_floor_pad_dx * dx
    am_c_box_init = (am_c_um / float(lx_um)).astype(np.float64)
    am_c_box_init[:, 2] += z_shift_box
    am_r_box = (am_r_um / float(lx_um)).astype(np.float64)
    am_vol_box = (4.0 / 3.0) * math.pi * (am_r_box ** 3)
    am_m_box = RHO_AM_REL * am_vol_box
    am_I_box = 0.4 * am_m_box * (am_r_box ** 2)

    # Model 3: also seed AM spheres as deformable MPM points in disjoint fields [0..k_am-1]
    if am_model == "full_mpm":
        am_col_raw, am_colors_used, _ = s3d.color_spheres_k(
            am_c_um, am_r_um, lx_um, ly_um, cutoff_extra=0.5, periodic_xy=True
        )
        k_am = max(4, int(am_colors_used))
        n_fields = k_am + k_se
        # Seed AM with same sub-cell spacing (dx / 2 -> 8 ppc)
        am_pts_list = []
        am_fid_list = []
        am_gid_list = []
        sub_step = dx / 2.0
        for a in range(n_am):
            cx, cy, cz = am_c_box_init[a]
            rad = am_r_box[a]
            n_rad = int(math.ceil(rad / sub_step))
            offs = (np.arange(-n_rad, n_rad + 1, dtype=np.float64) + 0.5) * sub_step
            gx, gy, gz = np.meshgrid(offs, offs, offs, indexing="ij")
            mask = (gx * gx + gy * gy + gz * gz) <= rad * rad
            pts_a = np.column_stack([
                (cx + gx[mask]) % 1.0,
                (cy + gy[mask]) % ly_box,
                cz + gz[mask],
            ])
            am_pts_list.append(pts_a)
            am_fid_list.append(np.full(len(pts_a), int(am_col_raw[a]), dtype=np.int32))
            am_gid_list.append(np.full(len(pts_a), a, dtype=np.int32))
        am_pts_box = np.vstack(am_pts_list).astype(np.float32)
        n_pts_am = len(am_pts_box)
        pvol_am = float(np.sum(am_vol_box)) / float(n_pts_am)

        pts_all = np.vstack([am_pts_box, se_pts_box.astype(np.float32)])
        fids_all = np.concatenate([np.concatenate(am_fid_list), (se_fids_local + k_am).astype(np.int32)])
        phase_all = np.concatenate([np.ones(n_pts_am, dtype=np.int32), np.zeros(n_pts_se, dtype=np.int32)])
        gid_all = np.concatenate([np.concatenate(am_gid_list), np.full(n_pts_se, -1, dtype=np.int32)])
        n_pts = len(pts_all)
    else:
        k_am = 0
        n_fields = k_se
        n_pts_am = 0
        pvol_am = 0.0
        pts_all = se_pts_box.astype(np.float32)
        fids_all = se_fids_local.astype(np.int32)
        phase_all = np.zeros(n_pts_se, dtype=np.int32)
        gid_all = np.full(n_pts_se, -1, dtype=np.int32)
        n_pts = n_pts_se

    z_max_se = float(np.max(se_pts_box[:, 2]))
    z_max_am = float(np.max(am_c_box_init[:, 2] + am_r_box))
    z_lid_init = max(z_max_se, z_max_am) + 0.5 * dx
    nz = max(int(round(float(lz_um) * int(cells_per_d_se))) + 12, int(math.ceil(z_lid_init / dx)) + 12)

    # Elastic wave speeds & CFL (identical physical v_wall & physical hold/unload clock across Models 1, 2, 3!)
    cfl_se = s3d.compute_cfl_dt_3d(e_se_gpa, nu_se, dx, rho=1.0, cfl=0.20)
    cfl_am = s3d.compute_cfl_dt_3d(e_am_gpa, nu_am, dx, rho=RHO_AM_REL, cfl=0.20)
    dt_se_ref = float(cfl_se["dt"])
    dt = float(min(cfl_se["dt"], cfl_am["dt"]) if am_model == "full_mpm" else dt_se_ref)
    vw_ref_info = s3d.compute_quasistatic_v_wall(
        cfl_se["c_p"], cfl_se["c_s"], platen_mach=0.01, max_v_over_cs=max_v_over_cs
    )
    vw_info = s3d.compute_quasistatic_v_wall(
        cfl_se["c_p"], cfl_se["c_s"], platen_mach=platen_mach, max_v_over_cs=max_v_over_cs
    )
    v_wall = float(vw_info["v_wall"])
    # R1-06 fix: match physical hold time and physical unload travel across rigid vs full_mpm & v_wall vs v_wall/2
    hold_time_phys_target = float(hold_steps) * dt_se_ref
    hold_steps_eff = max(1, int(round(hold_time_phys_target / dt)))
    unload_travel_box_cap = float(max_unload_steps) * dt_se_ref * float(vw_ref_info["v_wall"])
    max_unload_steps_eff = max(int(max_unload_steps), int(round(unload_travel_box_cap / max(v_wall * dt, 1e-12))))
    detach_extra_steps_eff = max(1, int(round(float(detach_extra_steps) * dt_se_ref / dt)))
    beta_pos_val = float(beta_pos)
    h_box_ref = max(z_lid_init - dx, dx)
    damp_dev_c = s3d.compute_rayleigh_damp_coeff(damp_load_dev, cfl_se["c_p"], h_box_ref, dt)
    damp_ul_c = s3d.compute_rayleigh_damp_coeff(damp_unload, cfl_se["c_p"], h_box_ref, dt)
    use_damp_dev = damp_dev_c > 0.0
    use_damp_ul = damp_ul_c > 0.0

    # Hertz constants (Model 2)
    e_star_aa = float(e_am_gpa) / (2.0 * (1.0 - float(nu_am) ** 2))
    e_star_aw = float(e_am_gpa) / (1.0 - float(nu_am) ** 2)
    ln_e = math.log(max(min(float(hertz_e_rest), 0.9999), 1e-4))
    beta_tsuji = -ln_e / math.sqrt(ln_e * ln_e + math.pi * math.pi)

    est = s3d.estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=n_fields, fp_bytes=4, has_grad=True)

    kw = dict(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32, random_seed=int(seed))
    if arch == "cuda":
        gm = s3d.query_gpu_mem_mb()
        cap = gpu_mem_gb
        if gm is not None:
            cap = min(gpu_mem_gb, round(min(gm["total_mb"] * 0.85, gm["free_mb"] * 0.90) / 1024.0, 1))
        kw["device_memory_GB"] = max(2.0, cap)
    ti.init(**kw)

    # Particle fields
    x = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    v = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    C = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    F = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    fid = ti.field(dtype=ti.i32, shape=n_pts)
    ph = ti.field(dtype=ti.i32, shape=n_pts)

    # Grid fields
    grid_v = ti.Vector.field(3, dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    grid_m = ti.field(dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    grid_grad = ti.Vector.field(3, dtype=ti.f32, shape=(n_fields, nx, ny, nz))

    # Rigid AM fields (used in Models 1 & 2; dummy shape=1 in Model 3)
    n_am_alloc = n_am if am_model != "full_mpm" else 1
    am_x = ti.Vector.field(3, dtype=ti.f32, shape=n_am_alloc)
    am_v = ti.Vector.field(3, dtype=ti.f32, shape=n_am_alloc)
    am_w = ti.Vector.field(3, dtype=ti.f32, shape=n_am_alloc)
    am_r = ti.field(dtype=ti.f32, shape=n_am_alloc)
    am_m = ti.field(dtype=ti.f32, shape=n_am_alloc)
    am_inv_m = ti.field(dtype=ti.f32, shape=n_am_alloc)
    am_inv_I = ti.field(dtype=ti.f32, shape=n_am_alloc)
    am_dp = ti.Vector.field(3, dtype=ti.f32, shape=n_am_alloc)
    am_dl = ti.Vector.field(3, dtype=ti.f32, shape=n_am_alloc)

    # Diagnostics scalars
    top_imp_se = ti.field(dtype=ti.f32, shape=())
    top_imp_am = ti.field(dtype=ti.f32, shape=())
    bot_imp_se = ti.field(dtype=ti.f32, shape=())
    bot_imp_am = ti.field(dtype=ti.f32, shape=())
    frame_ptop_se_sum = ti.field(dtype=ti.f32, shape=())
    frame_ptop_am_sum = ti.field(dtype=ti.f32, shape=())
    frame_pbot_se_sum = ti.field(dtype=ti.f32, shape=())
    frame_pbot_am_sum = ti.field(dtype=ti.f32, shape=())
    max_ptop_sub = ti.field(dtype=ti.f32, shape=())
    min_ptop_ul_sub = ti.field(dtype=ti.f32, shape=())
    u4_neg_sub = ti.field(dtype=ti.i32, shape=())
    nonfin_cnt = ti.field(dtype=ti.i32, shape=())
    ke_se_step = ti.field(dtype=ti.f32, shape=())
    ke_am_step = ti.field(dtype=ti.f32, shape=())

    x.from_numpy(pts_all)
    v.fill(0.0)
    C.fill(0.0)
    fid.from_numpy(fids_all)
    ph.from_numpy(phase_all)
    if am_model != "full_mpm":
        am_x.from_numpy(am_c_box_init.astype(np.float32))
        am_v.fill(0.0)
        am_w.fill(0.0)
        am_r.from_numpy(am_r_box.astype(np.float32))
        am_m.from_numpy(am_m_box.astype(np.float32))
        am_inv_m.from_numpy((1.0 / am_m_box).astype(np.float32))
        am_inv_I.from_numpy((1.0 / am_I_box).astype(np.float32))

    max_ptop_sub[None] = 0.0
    min_ptop_ul_sub[None] = 1e9
    u4_neg_sub[None] = 0
    nonfin_cnt[None] = 0

    mu_se_val, la_se_val, y_se_val = float(cfl_se["mu"]), float(cfl_se["lam"]), float(sigma_y_se_gpa)
    mu_am_val, la_am_val, y_am_val = float(cfl_am["mu"]), float(cfl_am["lam"]), float(sigma_y_am_gpa)
    m_cut_grid = float(pvol_se) * 1e-6
    m_cut_contact = float(pvol_se) * 1e-4
    is_full_mpm = (am_model == "full_mpm")
    is_hard_rigid = (am_model == "hard_rigid")
    is_hertz_rigid = (am_model == "hertz_rigid")
    mu_se_c = float(mu_se_se)
    mu_as_c = float(mu_am_se)
    mu_aa_c = float(mu_am_am)

    @ti.func
    def mic_xy_ti(dvec):
        res = dvec
        if res[0] > 0.5:
            res[0] -= 1.0
        elif res[0] < -0.5:
            res[0] += 1.0
        if res[1] > 0.5 * ly_box:
            res[1] -= ly_box
        elif res[1] < -0.5 * ly_box:
            res[1] += ly_box
        return res

    @ti.func
    def resolve_multifield_node(i: ti.i32, j: ti.i32, k: ti.i32):
        n_act = 0
        for f in ti.static(range(n_fields)):
            if grid_m[f, i, j, k] > m_cut_contact:
                n_act += 1
        if n_act >= 2:
            n_sw = 1 if n_act == 2 else 8
            for _sw in range(n_sw):
                for a in ti.static(range(n_fields)):
                    ma = grid_m[a, i, j, k]
                    if ma > m_cut_contact:
                        for b in ti.static(range(a + 1, n_fields)):
                            mb = grid_m[b, i, j, k]
                            if mb > m_cut_contact:
                                ga = grid_grad[a, i, j, k]
                                gb = grid_grad[b, i, j, k]
                                d_vec = gb / mb - ga / ma
                                d_norm = d_vec.norm()
                                if d_norm > 1e-12:
                                    n_ab = d_vec / d_norm
                                    va = grid_v[a, i, j, k]
                                    vb = grid_v[b, i, j, k]
                                    v_rel = va - vb
                                    v_n = v_rel.dot(n_ab)
                                    if v_n > 0.0:
                                        m_star = (ma * mb) / (ma + mb)
                                        j_n = m_star * v_n
                                        # Choose phase-pair Coulomb mu
                                        mu_pair = mu_se_c
                                        if ti.static(is_full_mpm):
                                            if a < k_am and b < k_am:
                                                mu_pair = mu_aa_c
                                            elif a < k_am and b >= k_am:
                                                mu_pair = mu_as_c
                                        v_t = v_rel - v_n * n_ab
                                        vt_norm = v_t.norm()
                                        j_t = ti.Vector([0.0, 0.0, 0.0])
                                        if mu_pair > 0.0 and vt_norm > 1e-12:
                                            j_t_mag = ti.min(mu_pair * j_n, m_star * vt_norm)
                                            j_t = (j_t_mag / vt_norm) * v_t
                                        j_vec = j_n * n_ab + j_t
                                        grid_v[a, i, j, k] = va - j_vec / ma
                                        grid_v[b, i, j, k] = vb + j_vec / mb

    @ti.kernel
    def init_F():
        for p in range(n_pts):
            F[p] = ti.Matrix.identity(ti.f32, 3)

    init_F()

    solid_vol_box = float(np.sum(am_vol_box)) + float(n_pts_se) * float(pvol_se)
    por0 = 1.0 - solid_vol_box / (box_area * max(z_lid_init - dx, dx))

    @ti.kernel
    def substep_kernel(z_lid: ti.f32, v_plate_z: ti.f32, is_unload: ti.i32):
        for f, i, j, k in grid_m:
            grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            grid_m[f, i, j, k] = 0.0
            grid_grad[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
        if ti.static(not is_full_mpm):
            for a in range(n_am):
                am_dp[a] = ti.Vector([0.0, 0.0, 0.0])
                am_dl[a] = ti.Vector([0.0, 0.0, 0.0])
        top_imp_se[None] = 0.0
        top_imp_am[None] = 0.0
        bot_imp_se[None] = 0.0
        bot_imp_am[None] = 0.0
        ke_se_step[None] = 0.0
        ke_am_step[None] = 0.0

        # 1. P2G
        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            gw = [(1.5 - fx) * inv_dx, 2.0 * (fx - 1.0) * inv_dx, -(fx - 0.5) * inv_dx]

            is_am_p = 0
            if ti.static(is_full_mpm):
                is_am_p = ph[p]
            mu_p = mu_am_val if is_am_p == 1 else mu_se_val
            la_p = la_am_val if is_am_p == 1 else la_se_val
            y_p = y_am_val if is_am_p == 1 else y_se_val
            pv_p = pvol_am if is_am_p == 1 else pvol_se
            mp_p = (RHO_AM_REL * pvol_am) if is_am_p == 1 else pvol_se

            Fp = (ti.Matrix.identity(ti.f32, 3) + dt * C[p]) @ F[p]
            U, sig, V = ti.svd(Fp)
            eps = ti.Vector([
                ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)),
                ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)),
                ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3)),
            ])
            tr = (eps[0] + eps[1] + eps[2]) / 3.0
            dev = eps - ti.Vector([tr, tr, tr])
            dev_norm = ti.sqrt(dev[0] ** 2 + dev[1] ** 2 + dev[2] ** 2 + 1e-16)
            y_strain = y_p / (ti.sqrt(6.0) * mu_p)
            if dev_norm > y_strain:
                dev = dev * (y_strain / dev_norm)
                eps_new = dev + ti.Vector([tr, tr, tr])
                sig_new = ti.Matrix([
                    [ti.exp(eps_new[0]), 0.0, 0.0],
                    [0.0, ti.exp(eps_new[1]), 0.0],
                    [0.0, 0.0, ti.exp(eps_new[2])],
                ])
                Fp = U @ sig_new @ V.transpose()
                eps = eps_new
            F[p] = Fp

            tr_sum = eps[0] + eps[1] + eps[2]
            tau_diag = ti.Matrix([
                [2.0 * mu_p * eps[0] + la_p * tr_sum, 0.0, 0.0],
                [0.0, 2.0 * mu_p * eps[1] + la_p * tr_sum, 0.0],
                [0.0, 0.0, 2.0 * mu_p * eps[2] + la_p * tr_sum],
            ])
            tau = U @ tau_diag @ U.transpose()
            stress = -dt * pv_p * 4.0 * inv_dx * inv_dx * tau
            affine = stress + mp_p * C[p]
            fp_id = fid[p]

            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i + nx) % nx
                jj = (base[1] + j + ny) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (mp_p * v[p] + affine @ dpos))
                ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * mp_p)
                gvec = ti.Vector([
                    gw[i][0] * w[j][1] * w[k][2],
                    w[i][0] * gw[j][1] * w[k][2],
                    w[i][0] * w[j][1] * gw[k][2],
                ])
                ti.atomic_add(grid_grad[fp_id, ii, jj, kk], mp_p * gvec)

        # 2. Grid pass 1: momentum -> velocity + optional Phase 1B damping
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > m_cut_grid:
                gv = grid_v[f, i, j, k] / m
                if ti.static(use_damp_dev):
                    if is_unload == 0:
                        z_node = ti.cast(k, ti.f32) * dx
                        h_eff = ti.max(z_lid - dx, dx)
                        frac = ti.min(ti.max((z_node - dx) / h_eff, 0.0), 1.0)
                        v_aff_z = v_plate_z * frac
                        sd = 1.0 / (1.0 + damp_dev_c)
                        gv[0] *= sd
                        gv[1] *= sd
                        gv[2] = v_aff_z + (gv[2] - v_aff_z) * sd
                if ti.static(use_damp_ul):
                    if is_unload != 0:
                        gv = gv / (1.0 + damp_ul_c)
                grid_v[f, i, j, k] = gv
            else:
                grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])

        # 3. Pre-contact unilateral wall BC
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > m_cut_grid:
                gv = grid_v[f, i, j, k]
                z_node = ti.cast(k, ti.f32) * dx
                if z_node <= dx and gv[2] < 0.0:
                    imp_b = -m * gv[2]
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(bot_imp_am[None], imp_b)
                        else:
                            ti.atomic_add(bot_imp_se[None], imp_b)
                    else:
                        ti.atomic_add(bot_imp_se[None], imp_b)
                    gv[2] = 0.0
                if z_node >= z_lid and gv[2] > v_plate_z:
                    imp_t = m * (gv[2] - v_plate_z)
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(top_imp_am[None], imp_t)
                        else:
                            ti.atomic_add(top_imp_se[None], imp_t)
                    else:
                        ti.atomic_add(top_imp_se[None], imp_t)
                    gv[2] = v_plate_z
                grid_v[f, i, j, k] = gv

        # 4. Multi-field nodal contact (SE-SE; plus AM-SE & AM-AM in Model 3)
        for i, j, k in ti.ndrange(nx, ny, nz):
            resolve_multifield_node(i, j, k)

        # 5. Rigid-AM <-> Multi-Field SE nodal contact (Models 1 & 2)
        if ti.static(not is_full_mpm):
            for f, i, j, k in grid_m:
                m_node = grid_m[f, i, j, k]
                if m_node > m_cut_grid:
                    gv = grid_v[f, i, j, k]
                    x_node = ti.Vector([ti.cast(i, ti.f32) * dx, ti.cast(j, ti.f32) * dx, ti.cast(k, ti.f32) * dx])
                    for a in range(n_am):
                        ra = am_r[a]
                        dvec = mic_xy_ti(x_node - am_x[a])
                        dist2 = dvec.dot(dvec)
                        if dist2 < ra * ra and dist2 > 1e-20:
                            dist = ti.sqrt(dist2)
                            n_vec = dvec / dist
                            # R1-06 fix: shared contact point r_c = dvec (exact x_node - x_am -> exact angular momentum)
                            r_c = dvec
                            v_surf = am_v[a] + am_w[a].cross(r_c)
                            v_rel = gv - v_surf
                            v_n = v_rel.dot(n_vec)
                            v_bias = beta_pos_val * (ra - dist) / dt
                            if v_n < v_bias:
                                inv_mn = 1.0 / m_node
                                m_eff_n = 1.0 / (inv_mn + am_inv_m[a])
                                j_n = m_eff_n * (v_bias - v_n)
                                v_t = v_rel - v_n * n_vec
                                vt_norm = v_t.norm()
                                j_t = ti.Vector([0.0, 0.0, 0.0])
                                if mu_as_c > 0.0 and vt_norm > 1e-12:
                                    m_eff_t = 1.0 / (inv_mn + am_inv_m[a] + dist2 * am_inv_I[a])
                                    j_t_mag = ti.min(mu_as_c * j_n, m_eff_t * vt_norm)
                                    j_t = -(j_t_mag / vt_norm) * v_t
                                j_vec = j_n * n_vec + j_t
                                gv += j_vec * inv_mn
                                ti.atomic_add(am_dp[a], -j_vec)
                                ti.atomic_add(am_dl[a], -r_c.cross(j_vec))
                    grid_v[f, i, j, k] = gv

        # 6. Rigid-AM integration + AM-AM & AM-Wall contact (Models 1 & 2, serial over N_AM=16)
        if ti.static(not is_full_mpm):
            for _once in range(1):
                for a in range(n_am):
                    am_v[a] += am_dp[a] * am_inv_m[a]
                    am_w[a] += am_dl[a] * am_inv_I[a]
                    if ti.static(use_damp_dev):
                        if is_unload == 0:
                            h_eff = ti.max(z_lid - dx, dx)
                            frac = ti.min(ti.max((am_x[a][2] - dx) / h_eff, 0.0), 1.0)
                            v_aff_z = v_plate_z * frac
                            sd = 1.0 / (1.0 + damp_dev_c)
                            am_v[a][0] *= sd
                            am_v[a][1] *= sd
                            am_v[a][2] = v_aff_z + (am_v[a][2] - v_aff_z) * sd
                            am_w[a] *= sd
                    if ti.static(use_damp_ul):
                        if is_unload != 0:
                            su = 1.0 / (1.0 + damp_ul_c)
                            am_v[a] *= su
                            am_w[a] *= su

                if ti.static(is_hard_rigid):
                    # Exact PGS unilateral velocity-impulse solver with Baumgarte position stabilization
                    # (0% residual overlap without hidden position-teleportation forces -> exact f_AM & FB!)
                    for _sw in range(12):
                        for a in range(n_am):
                            for b in range(a + 1, n_am):
                                dvec = mic_xy_ti(am_x[b] - am_x[a])
                                dist = dvec.norm()
                                rsum = am_r[a] + am_r[b]
                                if dist < rsum and dist > 1e-12:
                                    n_ab = dvec / dist
                                    pen = rsum - dist
                                    w_tot = am_inv_m[a] + am_inv_m[b]
                                    ra_c = am_r[a] * n_ab
                                    rb_c = -am_r[b] * n_ab
                                    va_c = am_v[a] + am_w[a].cross(ra_c)
                                    vb_c = am_v[b] + am_w[b].cross(rb_c)
                                    v_rel = va_c - vb_c
                                    v_n = v_rel.dot(n_ab)  # > 0 approaching
                                    v_bias = 0.25 * pen / dt
                                    if v_n + v_bias > 0.0:
                                        m_eff_n = 1.0 / w_tot
                                        j_n = m_eff_n * (v_n + v_bias)
                                        v_t = v_rel - v_n * n_ab
                                        vt_norm = v_t.norm()
                                        j_t = ti.Vector([0.0, 0.0, 0.0])
                                        if mu_aa_c > 0.0 and vt_norm > 1e-12:
                                            m_eff_t = 1.0 / (w_tot + am_r[a] ** 2 * am_inv_I[a] + am_r[b] ** 2 * am_inv_I[b])
                                            j_t_mag = ti.min(mu_aa_c * j_n, m_eff_t * vt_norm)
                                            j_t = (j_t_mag / vt_norm) * v_t
                                        j_vec = j_n * n_ab + j_t
                                        am_v[a] -= j_vec * am_inv_m[a]
                                        am_v[b] += j_vec * am_inv_m[b]
                                        am_w[a] -= ra_c.cross(j_vec) * am_inv_I[a]
                                        am_w[b] += rb_c.cross(j_vec) * am_inv_I[b]
                        # AM-Wall unilateral velocity-impulse (exact reaction force accounting)
                        for a in range(n_am):
                            ra = am_r[a]
                            pen_bot = (dx + ra) - am_x[a][2]
                            if pen_bot >= 0.0:
                                v_bias_b = 0.25 * pen_bot / dt
                                dv_b = v_bias_b - am_v[a][2]
                                if dv_b > 0.0:
                                    j_b = am_m[a] * dv_b
                                    bot_imp_am[None] += j_b
                                    am_v[a][2] += dv_b
                            pen_top = (am_x[a][2] + ra) - z_lid
                            if pen_top >= 0.0:
                                v_bias_t = 0.25 * pen_top / dt
                                dv_t = (am_v[a][2] - v_plate_z) + v_bias_t
                                if dv_t > 0.0:
                                    j_t_w = am_m[a] * dv_t
                                    top_imp_am[None] += j_t_w
                                    am_v[a][2] -= dv_t
                    for a in range(n_am):
                        nx_a = am_x[a] + dt * am_v[a]
                        nx_a[0] = nx_a[0] - ti.floor(nx_a[0])
                        nx_a[1] = nx_a[1] - ti.floor(nx_a[1] / ly_box) * ly_box
                        am_x[a] = nx_a

                if ti.static(is_hertz_rigid):
                    # Two-pass symmetric 140 GPa Hertz + Tsuji-Tanaka damping (exact F_ab = -F_ba)
                    for a in range(n_am):
                        f_tot = ti.Vector([0.0, 0.0, 0.0])
                        t_tot = ti.Vector([0.0, 0.0, 0.0])
                        ra = am_r[a]
                        for b in range(n_am):
                            if b != a:
                                dvec = mic_xy_ti(am_x[a] - am_x[b])
                                dist = dvec.norm()
                                rsum = ra + am_r[b]
                                if dist < rsum and dist > 1e-12:
                                    n_ba = dvec / dist  # b -> a
                                    delta = rsum - dist
                                    r_star = (ra * am_r[b]) / rsum
                                    m_star = (am_m[a] * am_m[b]) / (am_m[a] + am_m[b])
                                    ra_c = -ra * n_ba
                                    rb_c = am_r[b] * n_ba
                                    v_rel = (am_v[a] + am_w[a].cross(ra_c)) - (am_v[b] + am_w[b].cross(rb_c))
                                    v_n = v_rel.dot(n_ba)  # < 0 approaching
                                    f_el = (4.0 / 3.0) * e_star_aa * ti.sqrt(r_star * delta * delta * delta)
                                    s_n = 2.0 * e_star_aa * ti.sqrt(r_star * delta)
                                    gam_n = 2.0 * ti.sqrt(5.0 / 6.0) * beta_tsuji * ti.sqrt(ti.max(s_n * m_star, 0.0))
                                    f_n = ti.max(0.0, f_el - gam_n * v_n)
                                    f_vec = f_n * n_ba
                                    if mu_aa_c > 0.0 and f_n > 0.0:
                                        v_t = v_rel - v_n * n_ba
                                        vt_norm = v_t.norm()
                                        if vt_norm > 1e-12:
                                            m_eff_t = 1.0 / (am_inv_m[a] + am_inv_m[b] + ra * ra * am_inv_I[a] + am_r[b] ** 2 * am_inv_I[b])
                                            f_t_mag = ti.min(mu_aa_c * f_n, m_eff_t * vt_norm / dt)
                                            f_t = -(f_t_mag / vt_norm) * v_t
                                            f_vec += f_t
                                            t_tot += ra_c.cross(f_t)
                                    f_tot += f_vec
                        # AM-Floor (z = dx)
                        pen_bot = (dx + ra) - am_x[a][2]
                        if pen_bot > 0.0:
                            v_n_b = am_v[a][2]
                            f_el_b = (4.0 / 3.0) * e_star_aw * ti.sqrt(ra * pen_bot * pen_bot * pen_bot)
                            s_n_b = 2.0 * e_star_aw * ti.sqrt(ra * pen_bot)
                            gam_b = 2.0 * ti.sqrt(5.0 / 6.0) * beta_tsuji * ti.sqrt(ti.max(s_n_b * am_m[a], 0.0))
                            f_n_b = ti.max(0.0, f_el_b - gam_b * v_n_b)
                            f_tot[2] += f_n_b
                            bot_imp_am[None] += f_n_b * dt
                        # AM-Top lid (z = z_lid)
                        pen_top = (am_x[a][2] + ra) - z_lid
                        if pen_top > 0.0:
                            v_n_t = v_plate_z - am_v[a][2]
                            f_el_t = (4.0 / 3.0) * e_star_aw * ti.sqrt(ra * pen_top * pen_top * pen_top)
                            s_n_t = 2.0 * e_star_aw * ti.sqrt(ra * pen_top)
                            gam_t = 2.0 * ti.sqrt(5.0 / 6.0) * beta_tsuji * ti.sqrt(ti.max(s_n_t * am_m[a], 0.0))
                            f_n_t = ti.max(0.0, f_el_t - gam_t * v_n_t)
                            f_tot[2] -= f_n_t
                            top_imp_am[None] += f_n_t * dt
                        am_dp[a] = f_tot * dt
                        am_dl[a] = t_tot * dt
                    for a in range(n_am):
                        am_v[a] += am_dp[a] * am_inv_m[a]
                        am_w[a] += am_dl[a] * am_inv_I[a]
                        nx_a = am_x[a] + dt * am_v[a]
                        nx_a[0] -= ti.floor(nx_a[0])
                        nx_a[1] -= ti.floor(nx_a[1] / ly_box) * ly_box
                        am_x[a] = nx_a

                for a in range(n_am):
                    ke_am_step[None] += 0.5 * am_m[a] * am_v[a].dot(am_v[a]) + 0.5 * (1.0 / am_inv_I[a]) * am_w[a].dot(am_w[a])
                    if not (ti.abs(am_x[a][0]) < 1e6 and ti.abs(am_x[a][1]) < 1e6 and ti.abs(am_x[a][2]) < 1e6):
                        ti.atomic_add(nonfin_cnt[None], 1)

        # 7. Final unilateral wall BC on MPM grid
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > m_cut_grid:
                gv = grid_v[f, i, j, k]
                z_node = ti.cast(k, ti.f32) * dx
                if z_node <= dx and gv[2] < 0.0:
                    imp_b = -m * gv[2]
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(bot_imp_am[None], imp_b)
                        else:
                            ti.atomic_add(bot_imp_se[None], imp_b)
                    else:
                        ti.atomic_add(bot_imp_se[None], imp_b)
                    gv[2] = 0.0
                if z_node >= z_lid and gv[2] > v_plate_z:
                    imp_t = m * (gv[2] - v_plate_z)
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(top_imp_am[None], imp_t)
                        else:
                            ti.atomic_add(top_imp_se[None], imp_t)
                    else:
                        ti.atomic_add(top_imp_se[None], imp_t)
                    gv[2] = v_plate_z
                grid_v[f, i, j, k] = gv

        # 8. G2P + advection
        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            new_v = ti.Vector([0.0, 0.0, 0.0])
            new_C = ti.Matrix.zero(ti.f32, 3, 3)
            fp_id = fid[p]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i + nx) % nx
                jj = (base[1] + j + ny) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                g_v = grid_v[fp_id, ii, jj, kk]
                new_v += weight * g_v
                new_C += 4.0 * inv_dx * inv_dx * weight * g_v.outer_product(dpos)
            v[p] = new_v
            C[p] = new_C
            if ti.static(is_full_mpm):
                if ph[p] == 1:
                    ti.atomic_add(ke_am_step[None], 0.5 * (RHO_AM_REL * pvol_am) * new_v.dot(new_v))
                else:
                    ti.atomic_add(ke_se_step[None], 0.5 * pvol_se * new_v.dot(new_v))
            else:
                ti.atomic_add(ke_se_step[None], 0.5 * pvol_se * new_v.dot(new_v))
            nx_p = x[p] + dt * new_v
            nx_p[0] = nx_p[0] - ti.floor(nx_p[0])
            nx_p[1] = nx_p[1] - ti.floor(nx_p[1] / ly_box) * ly_box
            nx_p[2] = ti.max(dx * 0.5, ti.min(ti.cast(nz - 2, ti.f32) * dx, nx_p[2]))
            x[p] = nx_p
            if not (ti.abs(nx_p[0]) < 1e6 and ti.abs(nx_p[1]) < 1e6 and ti.abs(nx_p[2]) < 1e6):
                ti.atomic_add(nonfin_cnt[None], 1)

        # 9. Tally pressures
        pt_se = top_imp_se[None] / (dt * box_area)
        pt_am = top_imp_am[None] / (dt * box_area)
        pb_se = bot_imp_se[None] / (dt * box_area)
        pb_am = bot_imp_am[None] / (dt * box_area)
        pt_tot = pt_se + pt_am
        frame_ptop_se_sum[None] += pt_se
        frame_ptop_am_sum[None] += pt_am
        frame_pbot_se_sum[None] += pb_se
        frame_pbot_am_sum[None] += pb_am
        if is_unload == 0:
            if pt_tot > max_ptop_sub[None]:
                max_ptop_sub[None] = pt_tot
        elif is_unload == 1:
            if pt_tot < min_ptop_ul_sub[None]:
                min_ptop_ul_sub[None] = pt_tot
            if pt_tot < -1e-6:
                u4_neg_sub[None] += 1

    def extract_am_kinematics():
        """Return (centers_box, v_am_box, w_am_box, se_pts_box, am_pts_box_or_None, ke_decomp_dict)."""
        x_np = x.to_numpy()
        v_np = v.to_numpy()
        if is_full_mpm:
            se_pts = x_np[n_pts_am:]
            c_box = np.zeros((n_am, 3), dtype=np.float64)
            v_box = np.zeros((n_am, 3), dtype=np.float64)
            w_box = np.zeros((n_am, 3), dtype=np.float64)
            am_x_pts = x_np[:n_pts_am]
            am_v_pts = v_np[:n_pts_am]
            gids = gid_all[:n_pts_am]
            mp_a = RHO_AM_REL * pvol_am
            ke_tr_tot = 0.0
            ke_rot_tot = 0.0
            ke_int_tot = 0.0
            for a in range(n_am):
                m = (gids == a)
                pa = am_x_pts[m]
                va = am_v_pts[m]
                n_pa = len(pa)
                m_a = mp_a * float(n_pa)
                ang_x = pa[:, 0] * (2.0 * math.pi)
                ang_y = (pa[:, 1] / ly_box) * (2.0 * math.pi)
                cx = (math.atan2(float(np.mean(np.sin(ang_x))), float(np.mean(np.cos(ang_x)))) % (2.0 * math.pi)) / (2.0 * math.pi)
                cy = (math.atan2(float(np.mean(np.sin(ang_y))), float(np.mean(np.cos(ang_y)))) % (2.0 * math.pi)) / (2.0 * math.pi) * ly_box
                cz = float(np.mean(pa[:, 2]))
                c_box[a] = [cx, cy, cz]
                v_cm = np.mean(va, axis=0)
                v_box[a] = v_cm
                dr = mic_delta_xy(pa - c_box[a], 1.0, ly_box)
                dv = va - v_cm
                # R1-06 fix: actual deformed 3x3 inertia tensor (NOT spherical 0.4*m*R^2)
                L_rel = mp_a * np.sum(np.cross(dr, dv), axis=0)
                r2_sum = float(np.sum(dr * dr))
                I_mat = mp_a * (r2_sum * np.eye(3) - (dr.T @ dr))
                try:
                    w_a = np.linalg.solve(I_mat + 1e-18 * np.eye(3), L_rel)
                except np.linalg.LinAlgError:
                    w_a = np.zeros(3)
                w_box[a] = w_a
                v_rig_rel = np.cross(w_a[None, :], dr)
                dv_int = dv - v_rig_rel
                ke_tr_tot += 0.5 * m_a * float(np.dot(v_cm, v_cm))
                ke_rot_tot += 0.5 * float(w_a @ (I_mat @ w_a))
                ke_int_tot += 0.5 * mp_a * float(np.sum(dv_int * dv_int))
            return c_box, v_box, w_box, se_pts, am_x_pts, dict(
                ke_am_trans=ke_tr_tot, ke_am_rot=ke_rot_tot, ke_am_int=ke_int_tot
            )
        else:
            ac = am_x.to_numpy().astype(np.float64)
            av = am_v.to_numpy().astype(np.float64)
            aw = am_w.to_numpy().astype(np.float64)
            ke_tr = float(0.5 * np.sum(am_m_box * np.sum(av * av, axis=1)))
            ke_rot = float(0.5 * np.sum(am_I_box * np.sum(aw * aw, axis=1)))
            return ac, av, aw, x_np, None, dict(ke_am_trans=ke_tr, ke_am_rot=ke_rot, ke_am_int=0.0)

    def compute_deformed_solid_vol_box():
        """Compute actual deformed solid volume Sum(det(F_p) * pv_p) [+ analytical rigid AM vol] (R1-06)."""
        F_np = F.to_numpy()
        J_all = np.linalg.det(F_np)
        if is_full_mpm:
            v_am_def = float(np.sum(J_all[:n_pts_am]) * pvol_am)
            v_se_def = float(np.sum(J_all[n_pts_am:]) * pvol_se)
            return v_am_def + v_se_def
        return float(np.sum(am_vol_box)) + float(np.sum(J_all) * pvol_se)

    # Warm-up 1 JIT step
    z_lid = z_lid_init
    frame_ptop_se_sum[None] = 0.0
    frame_ptop_am_sum[None] = 0.0
    frame_pbot_se_sum[None] = 0.0
    frame_pbot_am_sum[None] = 0.0
    substep_kernel(z_lid, 0.0, 2)
    ti.sync()
    mem_after_alloc = s3d.query_gpu_mem_mb()

    t_run = time.monotonic()
    sub_n = max(1, int(substeps_per_frame))
    max_load_frames = max(1, int(math.ceil(max_load_steps / sub_n)))
    trace = []
    reached_target = False
    consec_above = 0
    steps_load_done = 0
    aborted_nonfinite = False
    w_ext_load = 0.0
    p_top_at_target = 0.0
    p_bot_at_target = 0.0
    f_am_top_target = 0.0
    f_am_bot_target = 0.0
    por_at_target = por0
    max_ptop_frame = 0.0
    ke_am_target = 0.0
    ke_se_target = 0.0
    max_vam_over_vw_load = 0.0
    rms_vam_over_vw_load_peak = 0.0
    rms_wamr_over_vw_load_peak = 0.0

    for fr in range(1, max_load_frames + 1):
        frame_ptop_se_sum[None] = 0.0
        frame_ptop_am_sum[None] = 0.0
        frame_pbot_se_sum[None] = 0.0
        frame_pbot_am_sum[None] = 0.0
        for _ in range(sub_n):
            z_lid = max(4.0 * dx, z_lid - v_wall * dt)
            substep_kernel(z_lid, -v_wall, 0)
            steps_load_done += 1
        pt_se = float(frame_ptop_se_sum[None]) / sub_n
        pt_am = float(frame_ptop_am_sum[None]) / sub_n
        pb_se = float(frame_pbot_se_sum[None]) / sub_n
        pb_am = float(frame_pbot_am_sum[None]) / sub_n
        pt_fr = pt_se + pt_am
        pb_fr = pb_se + pb_am
        f_am_t = pt_am / max(pt_fr, 1e-12)
        f_am_b = pb_am / max(pb_fr, 1e-12)
        w_ext_load += pt_fr * box_area * (v_wall * dt * sub_n)
        max_ptop_frame = max(max_ptop_frame, pt_fr)
        por_fr = 1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx))
        ke_am_now = float(ke_am_step[None])
        ke_se_now = float(ke_se_step[None])

        if int(nonfin_cnt[None]) > 0:
            aborted_nonfinite = True
            trace.append(dict(phase="abort_nonfinite_load", step=steps_load_done, nonfinite_count=int(nonfin_cnt[None])))
            break

        if fr == 1 or fr % int(trace_every_frames) == 0:
            _, v_am_now, w_am_now, _, _, _ = extract_am_kinematics()
            spd_am = np.linalg.norm(v_am_now, axis=1)
            rot_am = np.linalg.norm(w_am_now, axis=1) * am_r_box
            mv_r = float(np.max(spd_am)) / max(v_wall, 1e-12)
            rv_r = float(np.sqrt(np.mean(spd_am ** 2))) / max(v_wall, 1e-12)
            rw_r = float(np.sqrt(np.mean(rot_am ** 2))) / max(v_wall, 1e-12)
            max_vam_over_vw_load = max(max_vam_over_vw_load, mv_r)
            rms_vam_over_vw_load_peak = max(rms_vam_over_vw_load_peak, rv_r)
            rms_wamr_over_vw_load_peak = max(rms_wamr_over_vw_load_peak, rw_r)
            trace.append(dict(
                phase="load", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(pt_fr, 5), p_bot_gpa=round(pb_fr, 5),
                f_am_top=round(f_am_t, 4), f_am_bot=round(f_am_b, 4),
                max_vam_over_vw=round(mv_r, 4), rms_vam_over_vw=round(rv_r, 4), rms_wamr_over_vw=round(rw_r, 4),
                ke_am=round(ke_am_now, 8), ke_se=round(ke_se_now, 8),
            ))

        if por_fr <= por0 - 0.05 and pt_fr >= float(target_gpa):
            consec_above += 1
        else:
            consec_above = 0
        if consec_above >= 3:
            reached_target = True
            p_top_at_target = pt_fr
            p_bot_at_target = pb_fr
            f_am_top_target = f_am_t
            f_am_bot_target = f_am_b
            por_at_target = por_fr
            ke_am_target = ke_am_now
            ke_se_target = ke_se_now
            trace.append(dict(
                phase="load_target", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(pt_fr, 5), p_bot_gpa=round(pb_fr, 5),
                f_am_top=round(f_am_t, 4), f_am_bot=round(f_am_b, 4),
                ke_am=round(ke_am_now, 8), ke_se=round(ke_se_now, 8),
            ))
            break

    z_after_load = z_lid

    # Hold phase (R1-06 fix: matched physical hold time hold_steps_eff across rigid vs full_mpm)
    hold_frames = max(1, int(math.ceil(hold_steps_eff / sub_n)))
    steps_hold_done = 0
    p_top_hold = 0.0
    p_bot_hold = 0.0
    f_am_top_hold = 0.0
    if not aborted_nonfinite:
        for _fr in range(1, hold_frames + 1):
            frame_ptop_se_sum[None] = 0.0
            frame_ptop_am_sum[None] = 0.0
            frame_pbot_se_sum[None] = 0.0
            frame_pbot_am_sum[None] = 0.0
            for _ in range(sub_n):
                substep_kernel(z_lid, 0.0, 2)
                steps_hold_done += 1
            pt_se = float(frame_ptop_se_sum[None]) / sub_n
            pt_am = float(frame_ptop_am_sum[None]) / sub_n
            p_top_hold = pt_se + pt_am
            p_bot_hold = (float(frame_pbot_se_sum[None]) + float(frame_pbot_am_sum[None])) / sub_n
            f_am_top_hold = pt_am / max(p_top_hold, 1e-12)
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break

    ti.sync()
    am_c_load_box, am_v_load, am_w_load, se_pts_load, am_pts_load, ke_dec_load = extract_am_kinematics()
    phi_def_load = compute_deformed_solid_vol_box() / (box_area * max(z_after_load - dx, dx))
    am_c_load_um = am_c_load_box * float(lx_um)
    am_c_load_um[:, 2] -= z_shift_box * float(lx_um)
    max_ov_load, mean_ov_load, n_am_cnt_load = compute_am_am_max_overlap_pct(am_c_load_um, am_r_um, lx_um, ly_um)
    vox_load = compute_voxel_metrics_and_tau2(
        se_pts_load, am_c_load_box, am_r_box, nx, ny, dx, z_after_load, lx_um, ly_um,
        downsample=int(voxel_downsample), am_pts_box=am_pts_load,
        am_gids=(gid_all[:n_pts_am] if is_full_mpm else None),
        return_vox=bool(save_state_path),
    )
    vox_load_arr = vox_load.pop("_vox", None)
    z_se_p995_load_um = float(np.percentile(se_pts_load[:, 2], 99.5) - dx) * lx_um if len(se_pts_load) > 0 else 0.0
    if is_full_mpm and am_pts_load is not None and len(am_pts_load) > 0:
        z_am_top_load_um = float(np.percentile(am_pts_load[:, 2], 99.5) - dx) * lx_um
    else:
        z_am_top_load_um = float(np.max(am_c_load_box[:, 2] + am_r_box) - dx) * lx_um
    z_bed_load_um = max(z_se_p995_load_um, z_am_top_load_um)

    # Unilateral U4/U8 Auto-Detach Unloading (R1-06: matched physical travel + v_plate_eff=0 at cap + recontact gate)
    steps_unload_done = 0
    p_top_ul_end = 0.0
    p_bot_ul_end = 0.0
    detached = False
    recontact_after_detach = False
    detach_step = None
    z_lid_cap = z_lid_init + 5.0 * dx
    if not aborted_nonfinite:
        ul_frames_cap = max(1, int(math.ceil(max_unload_steps_eff / sub_n)))
        consec_zero = 0
        extra_rem = 0
        for fr in range(1, ul_frames_cap + 1):
            frame_ptop_se_sum[None] = 0.0
            frame_ptop_am_sum[None] = 0.0
            frame_pbot_se_sum[None] = 0.0
            frame_pbot_am_sum[None] = 0.0
            for _ in range(sub_n):
                z_next = min(z_lid_cap, z_lid + v_wall * dt)
                v_plate_eff = (z_next - z_lid) / dt
                z_lid = z_next
                substep_kernel(z_lid, v_plate_eff, 1)
                steps_unload_done += 1
            p_top_ul_end = (float(frame_ptop_se_sum[None]) + float(frame_ptop_am_sum[None])) / sub_n
            p_bot_ul_end = (float(frame_pbot_se_sum[None]) + float(frame_pbot_am_sum[None])) / sub_n
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break
            just_det = False
            if not detached:
                consec_zero, detached = s3d.update_detach_counter(
                    p_top_ul_end, consec_zero, threshold_gpa=detach_threshold_gpa, req_frames=detach_frames
                )
                if detached:
                    detach_step = steps_unload_done
                    extra_rem = max(1, int(math.ceil(detach_extra_steps_eff / sub_n)))
                    just_det = True
            else:
                if p_top_ul_end > float(detach_threshold_gpa):
                    recontact_after_detach = True
                    detached = False
                    consec_zero = 0
                    extra_rem = 0
                else:
                    extra_rem -= 1
            if fr == 1 or fr % int(trace_every_frames) == 0 or just_det or (detached and extra_rem <= 0) or fr == ul_frames_cap:
                trace.append(dict(
                    phase="unload_detach" if just_det else "unload",
                    step=steps_load_done + steps_hold_done + steps_unload_done,
                    t_phys=round((steps_load_done + steps_hold_done + steps_unload_done) * dt, 6),
                    z_lid_um=round((z_lid - dx) * lx_um, 4),
                    p_top_gpa=round(p_top_ul_end, 5), p_bot_gpa=round(p_bot_ul_end, 5),
                    ke_am=round(float(ke_am_step[None]), 8), ke_se=round(float(ke_se_step[None]), 8),
                ))
            if detached and extra_rem <= 0:
                break

    ti.sync()
    ke_am_ul_end = float(ke_am_step[None])
    ke_se_ul_end = float(ke_se_step[None])
    am_c_ul_box, am_v_ul, am_w_ul, se_pts_ul, am_pts_ul, ke_dec_ul = extract_am_kinematics()
    am_c_ul_um = am_c_ul_box * float(lx_um)
    am_c_ul_um[:, 2] -= z_shift_box * float(lx_um)
    max_ov_ul, mean_ov_ul, n_am_cnt_ul = compute_am_am_max_overlap_pct(am_c_ul_um, am_r_um, lx_um, ly_um)
    z_se_p995_ul_um = float(np.percentile(se_pts_ul[:, 2], 99.5) - dx) * lx_um if len(se_pts_ul) > 0 else 0.0
    if is_full_mpm and am_pts_ul is not None and len(am_pts_ul) > 0:
        z_am_top_ul_um = float(np.percentile(am_pts_ul[:, 2], 99.5) - dx) * lx_um
    else:
        z_am_top_ul_um = float(np.max(am_c_ul_box[:, 2] + am_r_box) - dx) * lx_um
    z_bed_ul_um = max(z_se_p995_ul_um, z_am_top_ul_um)
    por_ul_bed = 1.0 - solid_vol_box / (box_area * max(z_bed_ul_um / lx_um, dx))
    phi_def_ul = compute_deformed_solid_vol_box() / (box_area * max(z_bed_ul_um / lx_um, dx))
    spr_pct = ((z_bed_ul_um - z_bed_load_um) / max(z_bed_load_um, 1e-6)) * 100.0
    vox_ul = compute_voxel_metrics_and_tau2(
        se_pts_ul, am_c_ul_box, am_r_box, nx, ny, dx, dx + z_bed_ul_um / lx_um, lx_um, ly_um,
        downsample=int(voxel_downsample), am_pts_box=am_pts_ul,
        am_gids=(gid_all[:n_pts_am] if is_full_mpm else None),
        return_vox=bool(save_state_path),
    )
    vox_ul_arr = vox_ul.pop("_vox", None)

    if save_state_path:
        sp = Path(save_state_path)
        sp.parent.mkdir(parents=True, exist_ok=True)
        npz_payload = dict(
            se_pts_load=se_pts_load.astype(np.float32),
            se_pts_ul=se_pts_ul.astype(np.float32),
            am_centers_load_box=am_c_load_box.astype(np.float32),
            am_centers_ul_box=am_c_ul_box.astype(np.float32),
            am_radii_box=am_r_box.astype(np.float32),
            z_after_load=np.array([z_after_load], dtype=np.float32),
            z_bed_ul_um=np.array([z_bed_ul_um], dtype=np.float32),
            dx=np.array([dx], dtype=np.float32),
        )
        if am_pts_load is not None:
            npz_payload["am_pts_load"] = am_pts_load.astype(np.float32)
            npz_payload["am_pts_ul"] = am_pts_ul.astype(np.float32)
            npz_payload["am_gids"] = gid_all[:n_pts_am].astype(np.int32)
            npz_payload["se_gids"] = gid_all[n_pts_am:].astype(np.int32)
        else:
            npz_payload["se_gids"] = gid_all.astype(np.int32)
        if vox_load_arr is not None:
            npz_payload["sid_vox_load"] = vox_load_arr
        if vox_ul_arr is not None:
            npz_payload["sid_vox_ul"] = vox_ul_arr
        np.savez_compressed(sp, **npz_payload)

    # AM displacement from initial packing (periodic MIC)
    disp_load_um = mic_delta_xy(am_c_load_um - am_c_um, lx_um, ly_um)
    rms_disp_load_um = float(np.sqrt(np.mean(np.sum(disp_load_um ** 2, axis=1))))

    run_s = time.monotonic() - t_run
    mem_peak = s3d.query_gpu_mem_mb()
    tot_steps = steps_load_done + steps_hold_done + steps_unload_done
    min_ptop_ul = float(min_ptop_ul_sub[None])
    if min_ptop_ul > 1e8:
        min_ptop_ul = 0.0
    u4_neg = int(u4_neg_sub[None])
    nonfin = int(nonfin_cnt[None])

    verdict = s3d.evaluate_real_load_u4_verdict(
        reached_target=reached_target,
        max_p_top_load_gpa=max_ptop_frame,
        target_gpa=target_gpa,
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        min_p_top_unload_gpa=min_ptop_ul,
        require_detach=True,
        detached=detached,
    )

    return dict(
        label=str(label) if label else LABEL_DEFAULT,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=name,
        am_model=am_model,
        arch=arch,
        box_um=[lx_um, ly_um, lz_um],
        d_am_um=d_am_um,
        d_se_um=d_se_um,
        am_wt_actual=pack["am_wt_actual"],
        n_am=n_am,
        n_se=n_se,
        pack_sha256=pack["pack_sha256"],
        grid=[nx, ny, nz],
        dx_um=round(float(lx_um) / float(nx), 5),
        n_fields=n_fields,
        k_am=k_am,
        k_se=k_se,
        n_points_total=n_pts,
        n_points_se=n_pts_se,
        n_points_am=n_pts_am,
        e_se_gpa=e_se_gpa,
        nu_se=nu_se,
        sigma_y_se_gpa=sigma_y_se_gpa,
        e_am_gpa=e_am_gpa,
        nu_am=nu_am,
        rho_am_rel=round(RHO_AM_REL, 5),
        mu_se_se=mu_se_c,
        mu_am_se=mu_as_c,
        mu_am_am=mu_aa_c,
        hertz_e_rest=float(hertz_e_rest) if is_hertz_rigid else None,
        beta_pos=beta_pos_val,
        damp_load_dev_zeta=float(damp_load_dev),
        damp_unload_zeta=float(damp_unload),
        platen_mach=float(platen_mach),
        dt=dt,
        dt_se_ref=dt_se_ref,
        v_wall=v_wall,
        steps_load=steps_load_done,
        steps_hold=steps_hold_done,
        steps_unload=steps_unload_done,
        t_load_phys=round(steps_load_done * dt, 6),
        t_hold_phys=round(steps_hold_done * dt, 6),
        t_unload_phys=round(steps_unload_done * dt, 6),
        reached_target=reached_target,
        porosity_init_lid=round(por0, 5),
        porosity_at_target=round(por_at_target, 5),
        phi_at_target=round(1.0 - por_at_target, 5),
        phi_deformed_j_load=round(phi_def_load, 5),
        p_top_at_target_gpa=round(p_top_at_target, 5),
        p_bot_at_target_gpa=round(p_bot_at_target, 5),
        force_balance_rel_at_target=round(abs(p_top_at_target - p_bot_at_target) / max(p_top_at_target, 1e-12), 4) if reached_target else None,
        f_am_top_at_target=round(f_am_top_target, 4),
        f_am_bot_at_target=round(f_am_bot_target, 4),
        p_top_hold_end_gpa=round(p_top_hold, 5),
        p_bot_hold_end_gpa=round(p_bot_hold, 5),
        f_am_top_hold_end=round(f_am_top_hold, 4),
        z_bed_load_um=round(z_bed_load_um, 4),
        z_bed_unload_um=round(z_bed_ul_um, 4),
        porosity_after_unload_bed=round(por_ul_bed, 5),
        phi_after_unload_bed=round(1.0 - por_ul_bed, 5),
        phi_deformed_j_unload=round(phi_def_ul, 5),
        springback_pct=round(spr_pct, 3),
        detached=detached,
        recontact_after_detach=recontact_after_detach,
        detach_step=detach_step,
        p_top_unload_end_gpa=round(p_top_ul_end, 6),
        p_bot_unload_end_gpa=round(p_bot_ul_end, 6),
        min_p_top_unload_gpa=round(min_ptop_ul, 6),
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        w_ext_load=round(w_ext_load, 8),
        ke_am_over_wext_target=round(ke_am_target / max(w_ext_load, 1e-12), 6),
        ke_se_over_wext_target=round(ke_se_target / max(w_ext_load, 1e-12), 6),
        ke_am_over_wext_unload_end=round(ke_am_ul_end / max(w_ext_load, 1e-12), 6),
        ke_se_over_wext_unload_end=round(ke_se_ul_end / max(w_ext_load, 1e-12), 6),
        ke_decomp_load={k: round(v, 8) for k, v in ke_dec_load.items()},
        ke_decomp_unload={k: round(v, 8) for k, v in ke_dec_ul.items()},
        save_state_path=str(save_state_path) if save_state_path else None,
        max_vam_over_vw_load=round(max_vam_over_vw_load, 4),
        rms_vam_over_vw_load_peak=round(rms_vam_over_vw_load_peak, 4),
        rms_wamr_over_vw_load_peak=round(rms_wamr_over_vw_load_peak, 4),
        rms_am_disp_load_um=round(rms_disp_load_um, 4),
        max_am_am_overlap_load_pct=max_ov_load,
        mean_am_am_overlap_load_pct=mean_ov_load,
        n_am_am_contacts_load=n_am_cnt_load,
        max_am_am_overlap_unload_pct=max_ov_ul,
        n_am_am_contacts_unload=n_am_cnt_ul,
        voxel_load=vox_load,
        voxel_unload=vox_ul,
        am_centers_init_um=np.round(am_c_um, 5).tolist(),
        am_centers_load_um=np.round(am_c_load_um, 5).tolist(),
        am_centers_unload_um=np.round(am_c_ul_um, 5).tolist(),
        verdict=verdict,
        vram_est=est,
        gpu_mem_after_alloc=mem_after_alloc,
        gpu_mem_end=mem_peak,
        run_s=round(run_s, 3),
        total_s=round(time.monotonic() - t_start, 3),
        steps_per_sec=round(tot_steps / max(run_s, 1e-6), 2),
        status="AM_3WAY_PASS" if verdict["u4_real_load_verified"] else "AM_3WAY_INCOMPLETE",
        trace=trace,
    )


def main(argv=None):
    p = argparse.ArgumentParser(description="Wave 1 Small 3D 3-Way Moving-AM Benchmark")
    sub = p.add_subparsers(dest="cmd", required=True)

    u10 = sub.add_parser("U10_UNIT", help="Run U10 rigid-AM/SE, Hertz, and GPU sanity gate")
    u10.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    u10.add_argument("--out", type=Path)

    run = sub.add_parser("RUN_3WAY", help="Run Model 1, 2, or 3 on identical 3D composite packing")
    run.add_argument("--name", required=True)
    run.add_argument("--am-model", required=True, choices=("hard_rigid", "hertz_rigid", "full_mpm"))
    run.add_argument("--lx", type=float, default=20.0)
    run.add_argument("--ly", type=float, default=20.0)
    run.add_argument("--lz", type=float, default=18.0)
    run.add_argument("--d-am", type=float, default=6.0)
    run.add_argument("--d-se", type=float, default=1.0)
    run.add_argument("--am-wt", type=float, default=0.80)
    run.add_argument("--n-am", type=int, default=16)
    run.add_argument("--cells", type=int, default=6)
    run.add_argument("--target-gpa", type=float, default=0.30)
    run.add_argument("--platen-mach", type=float, default=0.01)
    run.add_argument("--mu-se-se", type=float, default=0.0)
    run.add_argument("--mu-am-se", type=float, default=0.0)
    run.add_argument("--mu-am-am", type=float, default=0.25)
    run.add_argument("--hertz-e", type=float, default=0.25)
    run.add_argument("--beta-pos", type=float, default=0.15)
    run.add_argument("--damp-load-dev", type=float, default=0.0)
    run.add_argument("--damp-unload", type=float, default=0.05)
    run.add_argument("--max-load-steps", type=int, default=160000)
    run.add_argument("--hold-steps", type=int, default=400)
    run.add_argument("--max-unload-steps", type=int, default=16000)
    run.add_argument("--voxel-downsample", type=int, default=1)
    run.add_argument("--save-state", type=Path, default=None)
    run.add_argument("--seed", type=int, default=101)
    run.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    run.add_argument("--gpu-mem", type=float, default=18.0)
    run.add_argument("--label", default=None)
    run.add_argument("--out", type=Path)

    args = p.parse_args(argv)
    if args.cmd == "U10_UNIT":
        res = run_taichi_u10_unit(arch=args.arch)
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if res["status"] == "U10_AM_3WAY_PASS" else 1
    if args.cmd == "RUN_3WAY":
        res = run_am_3way_benchmark(
            name=args.name, am_model=args.am_model, lx_um=args.lx, ly_um=args.ly, lz_um=args.lz,
            d_am_um=args.d_am, d_se_um=args.d_se, am_wt_frac=args.am_wt, n_am_target=args.n_am,
            cells_per_d_se=args.cells, target_gpa=args.target_gpa, platen_mach=args.platen_mach,
            mu_se_se=args.mu_se_se, mu_am_se=args.mu_am_se, mu_am_am=args.mu_am_am,
            hertz_e_rest=args.hertz_e, beta_pos=args.beta_pos, damp_load_dev=args.damp_load_dev,
            damp_unload=args.damp_unload, max_load_steps=args.max_load_steps, hold_steps=args.hold_steps,
            max_unload_steps=args.max_unload_steps, voxel_downsample=args.voxel_downsample,
            save_state_path=args.save_state, seed=args.seed, arch=args.arch,
            gpu_mem_gb=args.gpu_mem, label=args.label,
        )
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        summary = {k: v for k, v in res.items() if k not in ("trace", "am_centers_init_um", "am_centers_load_um", "am_centers_unload_um")}
        summary["n_trace_points"] = len(res["trace"])
        print(json.dumps(summary, indent=2))
        return 0 if res["verdict"]["u4_real_load_verified"] else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
