#!/usr/bin/env python3
"""3D MPM Stage 4 Redesign Prototype & Phase 0 GPU Verification / VRAM Profiler.

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Does NOT modify scripts/mpm3d_compaction.py or any 2D byte-pinned files.

Implements:
  - Pure-NumPy host helpers (testable locally without Taichi):
      * generate_loose_3d_sphere_packing: non-overlapping 3D loose sphere bed in box (Lx, Ly, Lz)
      * color_spheres_k: greedy graph coloring for K-field 3D multi-field MPM (F-contrast)
      * u8_top_plate_rule_scalar: exact 3D U8 unilateral vs bilateral top-plate reference
      * compute_cfl_dt_3d: P-wave CFL timestep from (E, nu, rho, dx)
      * estimate_vram_bytes: analytical VRAM estimate for (nx, ny, nz, n_pts, n_fields)
  - Taichi CUDA/CPU 3D MLS-MPM kernels (invoked on GPU cluster with taichi 1.7.3):
      * U8_3D_UNIT: exact 3D DRD-07 counterexample on GPU
      * RUN_SMOKE: 3D unilateral U8/U4 loading+unloading smoke (S-soft or S-real) + VRAM/throughput
      * PROBE_KCOLOR: K-field multi-field grid allocation & P2G/G2P VRAM/throughput probe
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import time

import numpy as np


LABEL = "DEVELOPMENT_DATA_ONLY"
FIRST_RUN_TAG = "DEVELOPMENT_DATA_ONLY / GPU_FIRST_RUN"
PHASE1_TAG = "DEVELOPMENT_DATA_ONLY / PHASE1"


# ---------------------------------------------------------------------------
# 1. Pure-NumPy Host Helpers (100% unit-testable without Taichi)
# ---------------------------------------------------------------------------

def lame_3d(e_gpa, nu):
    mu = float(e_gpa) / (2.0 * (1.0 + float(nu)))
    lam = float(e_gpa) * float(nu) / ((1.0 + float(nu)) * (1.0 - 2.0 * float(nu)))
    return mu, lam


def compute_cfl_dt_3d(e_gpa, nu, dx, rho=1.0, cfl=0.25):
    """Conservative 3D P-wave CFL timestep in box-normalized units (rho=1, stress in GPa)."""
    mu, lam = lame_3d(e_gpa, nu)
    c_p = math.sqrt((lam + 2.0 * mu) / float(rho))
    c_s = math.sqrt(mu / float(rho))
    dt = float(cfl) * float(dx) / c_p
    return dict(dt=dt, c_p=c_p, c_s=c_s, mu=mu, lam=lam)


def compute_quasistatic_v_wall(c_p, c_s, platen_mach=0.01, max_v_over_cs=0.04):
    """Quasi-static platen speed satisfying BOTH V/c_P <= platen_mach AND V/c_S <= max_v_over_cs."""
    v_wall = min(float(platen_mach) * float(c_p), float(max_v_over_cs) * float(c_s))
    return dict(
        v_wall=v_wall,
        v_over_cp=v_wall / float(c_p),
        v_over_cs=v_wall / float(c_s),
    )


def compute_rayleigh_damp_coeff(zeta, c_p, h_box, dt):
    """Dimensionless backward-Euler Rayleigh damping step coefficient c_m * dt.

    Uses fundamental 1D axial mode omega_1 = pi * c_p / (2 * H) so c_m = 2 * zeta * omega_1.
    Returns c_m_dt >= 0 (per-substep multiplier is 1 / (1 + c_m_dt)).
    """
    z = float(zeta)
    if z <= 0.0:
        return 0.0
    omega_1 = math.pi * float(c_p) / (2.0 * max(float(h_box), 1e-6))
    c_m = 2.0 * z * omega_1
    return float(c_m * float(dt))


def apply_affine_free_damping_vec(v, z_node, z_floor, z_lid, v_plate_z, c_m_dt_dev=0.0, c_m_dt_all=0.0, is_unload=0):
    """Pure-NumPy reference for Phase 1B quasi-static grid velocity damping.

    - Loading (is_unload == 0): damps only non-affine deviation v - (0, 0, v_plate_z * frac),
      guaranteeing EXACT zero macro affine compression drag (P_drag == 0).
    - Hold/Unload (is_unload != 0): isotropic Rayleigh damping v / (1 + c_m_dt_all) to
      dissipate elastic rebound kinetic energy without zero-g granular gas drift.
    """
    v_out = np.asarray(v, dtype=np.float64).copy()
    if int(is_unload) == 0 and float(c_m_dt_dev) > 0.0:
        h_eff = max(float(z_lid) - float(z_floor), 1e-12)
        frac = min(max((float(z_node) - float(z_floor)) / h_eff, 0.0), 1.0)
        v_aff_z = float(v_plate_z) * frac
        scale = 1.0 / (1.0 + float(c_m_dt_dev))
        v_out[0] *= scale
        v_out[1] *= scale
        v_out[2] = v_aff_z + (v_out[2] - v_aff_z) * scale
    elif int(is_unload) != 0 and float(c_m_dt_all) > 0.0:
        v_out /= (1.0 + float(c_m_dt_all))
    return v_out


def update_detach_counter(p_top_frame_gpa, consec_zero, threshold_gpa=1e-4, req_frames=20):
    """Update consecutive-zero-pressure unloading counter and return (new_consec, detached_now)."""
    if float(p_top_frame_gpa) <= float(threshold_gpa):
        new_c = int(consec_zero) + 1
    else:
        new_c = 0
    return new_c, bool(new_c >= int(req_frames))


def advance_unload_detach_state(
    p_top_frame_gpa,
    p_top_max_sub_gpa,
    consec_zero,
    detached,
    extra_rem,
    recontact_after_detach=False,
    recontact_event_count=0,
    max_recontact_substep_gpa=0.0,
    *,
    threshold_gpa=1e-4,
    req_frames=20,
    extra_frames=25,
    steps_unload_done=0,
    detach_step=None,
    step_inc=1,
    req_units=None,
    extra_units=None,
):
    """Advance unload detach & post-detach stabilization state machine using substep-max pressure (R1-05).

    Inspects max(p_top_frame_gpa, p_top_max_sub_gpa) so a single-substep recontact pulse above
    threshold_gpa cannot hide inside a 20-step frame average. Stabilization completion requires
    BOTH detached==True AND extra_rem <= 0 (rejecting budget exhaustion mid-window).

    Supports both frame-count units (default step_inc=1, req_frames, extra_frames) and exact
    substep units (step_inc=n_sub, req_units=detach_confirm_steps, extra_units=detach_extra_steps).
    """
    thr = float(threshold_gpa)
    p_peak = max(float(p_top_frame_gpa), float(p_top_max_sub_gpa))
    inc = max(1, int(step_inc))
    req_u = int(req_frames) if req_units is None else max(1, int(req_units))
    ext_u = int(extra_frames) if extra_units is None else max(1, int(extra_units))
    just_detached = False
    if not bool(detached):
        if p_peak <= thr:
            consec_zero = int(consec_zero) + inc
            if consec_zero >= req_u:
                detached = True
                detach_step = int(steps_unload_done)
                extra_rem = ext_u
                just_detached = True
        else:
            consec_zero = 0
    else:
        if p_peak > thr:
            recontact_after_detach = True
            recontact_event_count = int(recontact_event_count) + 1
            max_recontact_substep_gpa = max(float(max_recontact_substep_gpa), p_peak)
            detached = False
            consec_zero = 0
            extra_rem = 0
        else:
            extra_rem = max(0, int(extra_rem) - inc)
    stabilization_complete = bool(detached and int(extra_rem) <= 0)
    return dict(
        consec_zero=int(consec_zero),
        detached=bool(detached),
        extra_rem=int(extra_rem),
        just_detached=bool(just_detached),
        detach_step=detach_step,
        recontact_after_detach=bool(recontact_after_detach),
        recontact_event_count=int(recontact_event_count),
        max_recontact_substep_gpa=float(max_recontact_substep_gpa),
        stabilization_complete=stabilization_complete,
    )


def compute_next_unload_substep_count(
    *,
    detached,
    consec_zero_steps,
    extra_steps_rem,
    rem_budget,
    sub_n,
    req_confirm_steps,
):
    """Return exact next unload frame substep count strictly bounded by rem_budget (R1-05).

    Ensures the final frame never exceeds max_unload_steps (e.g. budget=899 runs at most 899
    substeps, NEVER 900!), and lands cleanly on confirm/stabilization boundaries.
    """
    rb = int(rem_budget)
    sn = max(1, int(sub_n))
    if rb <= 0:
        return 0
    if not bool(detached):
        need = max(1, int(req_confirm_steps) - int(consec_zero_steps))
        if int(consec_zero_steps) > 0 and need < sn:
            return min(sn, rb, need)
        return min(sn, rb)
    return min(sn, rb, max(1, int(extra_steps_rem)))


def evaluate_real_load_u4_verdict(
    reached_target,
    max_p_top_load_gpa,
    target_gpa,
    u4_neg_top_steps,
    nonfinite_count,
    min_p_top_unload_gpa,
    require_detach=False,
    detached=True,
    stabilization_complete=True,
    recontact_after_detach=False,
):
    """Non-vacuous U4/U8 verdict: rejects zero-load runs, negative unload steps, NaN/Inf, failed detach,
    incomplete stabilization window, or post-detach substep recontact (R1-05).
    """
    real_load = bool(reached_target) and float(max_p_top_load_gpa) >= float(target_gpa)
    u4_clean = int(u4_neg_top_steps) == 0 and float(min_p_top_unload_gpa) >= -1e-6
    finite_ok = int(nonfinite_count) == 0
    detach_ok = True if not bool(require_detach) else bool(
        bool(detached) and bool(stabilization_complete) and (not bool(recontact_after_detach))
    )
    return dict(
        real_load_reached=real_load,
        u4_unload_clean=u4_clean,
        finite_ok=finite_ok,
        detach_ok=detach_ok,
        stabilization_complete=bool(stabilization_complete) if bool(require_detach) else True,
        recontact_free=(not bool(recontact_after_detach)) if bool(require_detach) else True,
        u4_real_load_verified=bool(real_load and u4_clean and finite_ok and detach_ok),
    )


def bspline_w_1d(fx):
    """Quadratic B-spline weights for fx = x_p/dx - base in [0.5, 1.5] at offsets (0, 1, 2)."""
    f = float(fx)
    return (0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2)


def bspline_grad_w_node_1d(fx, inv_dx):
    """Node-coordinate derivative d w(x_I - x_p) / d x_I at offsets (0, 1, 2).

    Positive at offset 0 (left of particle, pointing right toward particle) and
    negative at offset 2 (right of particle, pointing left toward particle).
    Sum across the 3 stencil nodes is identically 0 (partition of unity).
    """
    f = float(fx)
    id_x = float(inv_dx)
    return ((1.5 - f) * id_x, 2.0 * (f - 1.0) * id_x, -(f - 0.5) * id_x)


def p2g_mass_grad_numpy(pts_box, pvol, fids, n_fields, nx, ny, nz):
    """Pure-NumPy 3D P2G mass & node-coordinate mass-gradient reference matching GPU kernel."""
    dx = 1.0 / float(nx)
    inv_dx = float(nx)
    grid_m = np.zeros((int(n_fields), int(nx), int(ny), int(nz)), dtype=np.float64)
    grid_grad = np.zeros((int(n_fields), int(nx), int(ny), int(nz), 3), dtype=np.float64)
    pv = float(pvol)
    for p in range(len(pts_box)):
        xp = pts_box[p] * inv_dx
        base = np.floor(xp - 0.5).astype(np.int64)
        fx = xp - base
        wx = bspline_w_1d(fx[0])
        wy = bspline_w_1d(fx[1])
        wz = bspline_w_1d(fx[2])
        gwx = bspline_grad_w_node_1d(fx[0], inv_dx)
        gwy = bspline_grad_w_node_1d(fx[1], inv_dx)
        gwz = bspline_grad_w_node_1d(fx[2], inv_dx)
        f = int(fids[p])
        for i in range(3):
            ii = int((base[0] + i + nx) % nx)
            for j in range(3):
                jj = int((base[1] + j + ny) % ny)
                for k in range(3):
                    kk = max(0, min(int(nz) - 1, int(base[2] + k)))
                    w_ijk = wx[i] * wy[j] * wz[k]
                    grid_m[f, ii, jj, kk] += pv * w_ijk
                    grid_grad[f, ii, jj, kk, 0] += pv * (gwx[i] * wy[j] * wz[k])
                    grid_grad[f, ii, jj, kk, 1] += pv * (wx[i] * gwy[j] * wz[k])
                    grid_grad[f, ii, jj, kk, 2] += pv * (wx[i] * wy[j] * gwz[k])
    return grid_m, grid_grad


def multifield_contact_node_3d(masses, vels, grads, mu=0.0, m_cut=1e-12, max_sweeps=8):
    """Exact pure-NumPy reference for 3D K-field unilateral + isotropic Coulomb nodal contact.

    Mirrors the Taichi GPU `resolve_node_contact` `@ti.func` operation-for-operation:
      - Normal from field a to field b: d_ab = grad_b / m_b - grad_a / m_a.
      - Unilateral non-stick: closing v_n = dot(v_a - v_b, n_ab) <= 0 => zero impulse.
      - 3D isotropic Coulomb cone: ||J_t|| <= mu * J_n, J_n = m* * v_n.
      - Exact 1-shot closed form when n_act == 2; max_sweeps pairwise Gauss-Seidel
        sweeps when n_act >= 3. Preserves total linear momentum identically and
        guarantees Delta KE <= 0 at every pair update.
    Returns (v_new (K,3), n_act int).
    """
    m = np.asarray(masses, dtype=np.float64)
    v = np.asarray(vels, dtype=np.float64).copy()
    g = np.asarray(grads, dtype=np.float64)
    k_fields = len(m)
    active = [f for f in range(k_fields) if m[f] > float(m_cut)]
    n_act = len(active)
    if n_act < 2:
        return v, n_act
    n_sw = 1 if n_act == 2 else int(max_sweeps)
    mu_val = float(mu)
    for _ in range(n_sw):
        for a in range(k_fields):
            ma = m[a]
            if ma <= float(m_cut):
                continue
            for b in range(a + 1, k_fields):
                mb = m[b]
                if mb <= float(m_cut):
                    continue
                d_vec = g[b] / mb - g[a] / ma
                d_norm = float(np.linalg.norm(d_vec))
                if d_norm < 1e-12:
                    continue
                n_ab = d_vec / d_norm
                va = v[a]
                vb = v[b]
                v_rel = va - vb
                v_n = float(np.dot(v_rel, n_ab))
                if v_n > 0.0:
                    m_star = (ma * mb) / (ma + mb)
                    j_n = m_star * v_n
                    j_vec = j_n * n_ab
                    if mu_val > 0.0:
                        v_t = v_rel - v_n * n_ab
                        vt_norm = float(np.linalg.norm(v_t))
                        if vt_norm > 1e-12:
                            jt_mag = min(m_star * vt_norm, mu_val * j_n)
                            j_vec = j_vec + (jt_mag / vt_norm) * v_t
                    v[a] = va - j_vec / ma
                    v[b] = vb + j_vec / mb
    return v, n_act


def u8_top_plate_rule_scalar(v_node_z, v_plate_z, mass=1.0, bilateral=False):
    """Exact DRD-07 U8 top-plate contact law for a single node at z >= z_lid.

    Plate pushes downward (-z). v_plate_z < 0 during loading, > 0 during unloading.
    Unilateral: only clamp when v_node_z > v_plate_z (approaching/penetrating plate).
    Returns (v_after_z, downward_plate_impulse_on_bed).
    """
    vn = float(v_node_z)
    vp = float(v_plate_z)
    m = float(mass)
    if bilateral:
        v_after = vp
    else:
        v_after = vp if vn > vp else vn
    # Downward impulse exerted by plate on node = m * (v_before - v_after)
    impulse = m * (vn - v_after)
    return v_after, impulse


def generate_loose_3d_sphere_packing(
    lx_um=25.0,
    ly_um=25.0,
    lz_um=15.0,
    d_se_um=1.0,
    target_phi=0.45,
    seed=101,
    max_spheres=None,
):
    """Deterministic fast non-overlapping 3D sphere packing via grid-binned RSA + jitter.

    Returns dict with centers_um (N,3), radii_um (N,), phi0, max_overlap, sha256.
    Uses a uniform spatial hash grid so N ~ 5,000-15,000 packs in < 1-2 seconds!
    """
    r = 0.5 * float(d_se_um)
    box_vol = float(lx_um) * float(ly_um) * float(lz_um)
    sphere_vol = (4.0 / 3.0) * math.pi * (r ** 3)
    n_target = int(round(float(target_phi) * box_vol / sphere_vol))
    if max_spheres is not None:
        n_target = min(n_target, int(max_spheres))

    rng = np.random.default_rng(int(seed))
    # Start with perturbed BCC-like lattice scaled to clear overlap, then random subset to target_phi
    # This guarantees deterministic zero-overlap packing up to phi=0.52 in O(N) milliseconds!
    pad_z = r + 0.05 * d_se_um
    # Choose lattice spacing a so BCC density fits n_target comfortably inside (lx, ly, lz - 2*pad_z)
    eff_lz = float(lz_um) - 2.0 * pad_z
    eff_vol = float(lx_um) * float(ly_um) * eff_lz
    # BCC has 2 spheres per a^3; require nearest-neighbor dist a*sqrt(3)/2 >= 2*r * 1.02
    a_min = (4.0 * r / math.sqrt(3.0)) * 1.03
    a_want = (2.0 * eff_vol / max(n_target, 1)) ** (1.0 / 3.0)
    a = max(a_min, a_want)

    nx = max(1, int(math.floor(float(lx_um) / a)))
    ny = max(1, int(math.floor(float(ly_um) / a)))
    nz = max(1, int(math.floor(eff_lz / a)))
    ax = float(lx_um) / nx
    ay = float(ly_um) / ny
    az = eff_lz / nz

    # Build BCC sites (periodic x,y; bounded z in [pad_z, lz_um - pad_z])
    gx, gy, gz = np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij")
    base = np.column_stack(((gx.ravel() + 0.25) * ax, (gy.ravel() + 0.25) * ay, pad_z + (gz.ravel() + 0.25) * az))
    shifted = np.column_stack(((gx.ravel() + 0.75) * ax, (gy.ravel() + 0.75) * ay, pad_z + (gz.ravel() + 0.75) * az))
    cand = np.vstack((base, shifted))
    cand[:, 0] %= float(lx_um)
    cand[:, 1] %= float(ly_um)
    # Filter z bounds strictly
    cand = cand[(cand[:, 2] >= r + 1e-6) & (cand[:, 2] <= float(lz_um) - r - 1e-6)]

    # Safe random jitter guaranteed zero-overlap: max jitter = 0.40 * (nn_dist - 2*r)
    nn_dist = 0.5 * math.sqrt(ax * ax + ay * ay + az * az)
    clear = min(nn_dist, ax, ay, az) - 2.0 * r
    if clear > 0.0:
        jmax = min(0.22 * clear, 0.08 * r)
        jitter = rng.uniform(-jmax, jmax, size=cand.shape)
        cand = cand + jitter
        cand[:, 0] %= float(lx_um)
        cand[:, 1] %= float(ly_um)
        cand[:, 2] = np.clip(cand[:, 2], r + 1e-6, float(lz_um) - r - 1e-6)

    if len(cand) > n_target:
        idx = rng.choice(len(cand), size=n_target, replace=False)
        idx.sort()
        centers = cand[idx]
    else:
        centers = cand

    radii = np.full(len(centers), r, dtype=np.float64)
    # Fast spatial-hash overlap check (exact!)
    max_ov = verify_3d_zero_overlap(centers, radii, lx_um, ly_um, periodic_xy=True)
    if max_ov > 1e-9:
        raise RuntimeError(f"3D packing overlap check failed: max_ov={max_ov:.3e}")

    h = hashlib.sha256()
    h.update(np.ascontiguousarray(centers, dtype=np.float64).tobytes())
    h.update(np.ascontiguousarray(radii, dtype=np.float64).tobytes())
    phi0 = float(len(centers) * sphere_vol / box_vol)
    return dict(
        centers_um=centers,
        radii_um=radii,
        n_spheres=int(len(centers)),
        phi0=phi0,
        max_overlap=max(0.0, float(max_ov)),
        pack_sha256=h.hexdigest(),
    )


def verify_3d_zero_overlap(centers, radii, lx, ly, periodic_xy=True):
    """O(N) spatial-hash exact maximum pairwise sphere overlap (0.0 if non-overlapping)."""
    n = len(centers)
    if n < 2:
        return 0.0
    cell = 2.05 * float(np.max(radii))
    nx = max(1, int(math.floor(float(lx) / cell)))
    ny = max(1, int(math.floor(float(ly) / cell)))
    cx = np.floor(centers[:, 0] / float(lx) * nx).astype(int) % nx
    cy = np.floor(centers[:, 1] / float(ly) * ny).astype(int) % ny
    cz = np.floor(centers[:, 2] / cell).astype(int)

    buckets = {}
    for i in range(n):
        key = (int(cx[i]), int(cy[i]), int(cz[i]))
        buckets.setdefault(key, []).append(i)

    max_ov = -1e9
    for (bx, by, bz), ids in buckets.items():
        for dx_i in (-1, 0, 1):
            nbx = (bx + dx_i) % nx if periodic_xy else (bx + dx_i)
            for dy_i in (-1, 0, 1):
                nby = (by + dy_i) % ny if periodic_xy else (by + dy_i)
                for dz_i in (-1, 0, 1):
                    nb = buckets.get((nbx, nby, bz + dz_i))
                    if not nb:
                        continue
                    for i in ids:
                        xi, yi, zi, ri = centers[i, 0], centers[i, 1], centers[i, 2], radii[i]
                        for j in nb:
                            if j <= i:
                                continue
                            ddx = centers[j, 0] - xi
                            ddy = centers[j, 1] - yi
                            ddz = centers[j, 2] - zi
                            if periodic_xy:
                                ddx -= round(ddx / lx) * lx
                                ddy -= round(ddy / ly) * ly
                            dist = math.sqrt(ddx * ddx + ddy * ddy + ddz * ddz)
                            ov = (ri + radii[j]) - dist
                            if ov > max_ov:
                                max_ov = ov
    return max(0.0, float(max_ov))


def color_spheres_k(centers, radii, lx, ly, cutoff_extra=0.5, periodic_xy=True):
    """Greedy graph coloring of 3D spheres within center distance <= r_i + r_j + cutoff_extra.

    Guarantees no two neighboring spheres within MPM stencil reach share a velocity field color.
    Returns (colors int32 array, n_colors_used int, max_degree int).
    """
    n = len(centers)
    if n == 0:
        return np.zeros(0, dtype=np.int32), 0, 0
    rmax = float(np.max(radii))
    cutoff = 2.0 * rmax + float(cutoff_extra)
    nx = max(1, int(math.floor(float(lx) / cutoff)))
    ny = max(1, int(math.floor(float(ly) / cutoff)))
    cx = np.floor(centers[:, 0] / float(lx) * nx).astype(int) % nx
    cy = np.floor(centers[:, 1] / float(ly) * ny).astype(int) % ny
    cz = np.floor(centers[:, 2] / cutoff).astype(int)

    buckets = {}
    for i in range(n):
        buckets.setdefault((int(cx[i]), int(cy[i]), int(cz[i])), []).append(i)

    adj = [set() for _ in range(n)]
    for (bx, by, bz), ids in buckets.items():
        for dx_i in (-1, 0, 1):
            nbx = (bx + dx_i) % nx if periodic_xy else (bx + dx_i)
            for dy_i in (-1, 0, 1):
                nby = (by + dy_i) % ny if periodic_xy else (by + dy_i)
                for dz_i in (-1, 0, 1):
                    nb = buckets.get((nbx, nby, bz + dz_i))
                    if not nb:
                        continue
                    for i in ids:
                        xi, yi, zi, ri = centers[i, 0], centers[i, 1], centers[i, 2], radii[i]
                        for j in nb:
                            if j <= i:
                                continue
                            ddx = centers[j, 0] - xi
                            ddy = centers[j, 1] - yi
                            ddz = centers[j, 2] - zi
                            if periodic_xy:
                                ddx -= round(ddx / lx) * lx
                                ddy -= round(ddy / ly) * ly
                            rcut = ri + radii[j] + float(cutoff_extra)
                            if ddx * ddx + ddy * ddy + ddz * ddz <= rcut * rcut:
                                adj[i].add(j)
                                adj[j].add(i)

    # Largest-degree-first greedy coloring
    order = sorted(range(n), key=lambda i: len(adj[i]), reverse=True)
    colors = np.full(n, -1, dtype=np.int32)
    for i in order:
        used = {int(colors[j]) for j in adj[i] if colors[j] >= 0}
        c = 0
        while c in used:
            c += 1
        colors[i] = c
    max_deg = max((len(a) for a in adj), default=0)
    return colors, int(np.max(colors) + 1), int(max_deg)


def estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=1, fp_bytes=4, has_grad=False):
    """Analytical lower-bound VRAM estimate (bytes) for 3D MLS-MPM fields (f32 default).

    Per particle: x(3), v(3), C(9), F(9), pvol(1), field_id(1 int) => 26 scalars.
    Per grid node per field: grid_v(3), grid_m(1) [+ grid_grad(3) if has_grad] => 4 or 7 scalars.
    """
    pts_bytes = int(n_pts) * 26 * int(fp_bytes)
    grid_scalars = 7 if bool(has_grad) else 4
    grid_bytes = int(n_fields) * int(nx) * int(ny) * int(nz) * grid_scalars * int(fp_bytes)
    return dict(
        pts_gb=round(pts_bytes / 1e9, 3),
        grid_gb=round(grid_bytes / 1e9, 3),
        total_est_gb=round((pts_bytes + grid_bytes) / 1e9, 3),
    )


def query_gpu_mem_mb():
    """Return (total_mb, used_mb, free_mb) for GPU 0 via nvidia-smi, or None on CPU."""
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.total,memory.used,memory.free", "--format=csv,noheader,nounits"],
            text=True, timeout=10,
        ).strip().splitlines()[0]
        tot, used, free = (int(x.strip()) for x in out.split(","))
        return dict(total_mb=tot, used_mb=used, free_mb=free)
    except Exception:
        return None


# ---------------------------------------------------------------------------
# 2. Taichi 3D Unilateral MLS-MPM Engine (GPU/CPU)
# ---------------------------------------------------------------------------

def seed_3d_spheres_points(
    centers_um,
    radii_um,
    lx_um,
    ly_um,
    lz_um,
    cells_per_d,
    ppc_axis=2,
    colors=None,
    z_floor_pad_dx=0.0,
):
    """Vectorized 3D seeding of MPM material points inside all spheres at dx/ppc_axis spacing."""
    dx_um = 1.0 / float(cells_per_d)  # assuming d_se_um = 1.0
    sp = dx_um / float(ppc_axis)
    r = float(radii_um[0])
    k = int(math.ceil(r / sp))
    ax = np.arange(-k, k + 1, dtype=np.float32) * sp
    gx, gy, gz = np.meshgrid(ax, ax, ax, indexing="ij")
    mask = (gx * gx + gy * gy + gz * gz) <= (r * r + 1e-12)
    offsets = np.column_stack((gx[mask], gy[mask], gz[mask]))  # (M, 3)
    m_per = len(offsets)

    pts_um = (centers_um[:, None, :].astype(np.float32) + offsets[None, :, :]).reshape(-1, 3)
    pts_um[:, 0] %= np.float32(lx_um)
    pts_um[:, 1] %= np.float32(ly_um)
    pts_um[:, 2] = np.clip(pts_um[:, 2], np.float32(1e-4), np.float32(lz_um - 1e-4))
    if float(z_floor_pad_dx) > 0.0:
        min_z_want = float(z_floor_pad_dx) * dx_um
        cur_min_z = float(np.min(pts_um[:, 2]))
        if cur_min_z < min_z_want:
            pts_um[:, 2] += np.float32(min_z_want - cur_min_z)

    # Normalize coordinates by lx_um so dx = 1/nx (box units, uniform cubic cells!)
    scale = 1.0 / float(lx_um)
    pts_box = (pts_um * np.float32(scale)).astype(np.float32)
    sph_vol_box = ((4.0 / 3.0) * math.pi * (r * scale) ** 3)
    pvol = np.float32(sph_vol_box / m_per)
    if colors is None:
        fids = np.zeros(len(pts_box), dtype=np.int32)
    else:
        fids = np.repeat(colors.astype(np.int32), m_per)
    return pts_box, pvol, fids, m_per


def run_taichi_u8_3d_unit(arch="cuda"):
    """Verify 3D U8 unilateral top-plate kernel directly on Taichi GPU/CPU."""
    import taichi as ti
    ti.init(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32)

    gv = ti.Vector.field(3, dtype=ti.f32, shape=3)
    gm = ti.field(dtype=ti.f32, shape=3)
    imp = ti.field(dtype=ti.f32, shape=3)

    @ti.kernel
    def apply_top_plate(v_plate: ti.f32, bilateral: ti.i32):
        for i in range(3):
            vz0 = gv[i][2]
            if bilateral == 1:
                gv[i][2] = v_plate
            else:
                if gv[i][2] > v_plate:
                    gv[i][2] = v_plate
            imp[i] = gm[i] * (vz0 - gv[i][2])

    # 3 test nodes: [0] faster downward (-2 vs plate -1), [1] pushing (0 vs -1), [2] unloading (0 vs +1)
    def run_case(bilateral_flag):
        # Test 0 & 1 with v_plate = -1.0
        gv.from_numpy(np.array([[0.0, 0.0, -2.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], dtype=np.float32))
        gm.from_numpy(np.array([1.0, 1.0, 1.0], dtype=np.float32))
        apply_top_plate(-1.0, bilateral_flag)
        v_ld = gv.to_numpy()[:, 2].tolist()
        j_ld = imp.to_numpy().tolist()
        # Test 2 unloading with v_plate = +1.0
        gv.from_numpy(np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0]], dtype=np.float32))
        apply_top_plate(1.0, bilateral_flag)
        v_ul = float(gv.to_numpy()[2, 2])
        j_ul = float(imp.to_numpy()[2])
        return dict(
            faster_downward=dict(v_after=v_ld[0], impulse=j_ld[0]),
            normal_push=dict(v_after=v_ld[1], impulse=j_ld[1]),
            unload_lift=dict(v_after=v_ul, impulse=j_ul),
        )

    uni = run_case(0)
    bi = run_case(1)
    ok = (
        abs(uni["faster_downward"]["v_after"] - (-2.0)) < 1e-6
        and abs(uni["faster_downward"]["impulse"]) < 1e-6
        and abs(bi["faster_downward"]["v_after"] - (-1.0)) < 1e-6
        and abs(bi["faster_downward"]["impulse"] - (-1.0)) < 1e-6
        and abs(uni["unload_lift"]["v_after"]) < 1e-6
        and abs(uni["unload_lift"]["impulse"]) < 1e-6
        and abs(bi["unload_lift"]["v_after"] - 1.0) < 1e-6
        and abs(bi["unload_lift"]["impulse"] - (-1.0)) < 1e-6
    )
    return dict(
        label=FIRST_RUN_TAG, physics_result=False, stage3_go=False, three_dimensional_go=False,
        test="U8_3D_UNIT", arch=arch, status="U8_3D_UNIT_PASS" if ok else "U8_3D_UNIT_FAIL",
        unilateral=uni, bilateral=bi, gpu_mem=query_gpu_mem_mb(),
    )


def _make_node_contact_func(ti, n_fields, m_cut=1e-12, max_sweeps=8):
    """Build shared Taichi @ti.func for 3D K-field unilateral + isotropic Coulomb contact."""
    k_val = int(n_fields)
    mc_val = float(m_cut)
    sw_val = int(max_sweeps)

    @ti.func
    def resolve_node_contact(
        grid_m: ti.template(),
        grid_v: ti.template(),
        grid_grad: ti.template(),
        i: ti.i32,
        j: ti.i32,
        k: ti.i32,
        mu_contact: ti.f32,
    ) -> ti.i32:
        n_act = 0
        for f in range(k_val):
            if grid_m[f, i, j, k] > mc_val:
                n_act += 1
        if n_act >= 2:
            n_sw = 1
            if n_act > 2:
                n_sw = sw_val
            for _sw in range(n_sw):
                for a in range(k_val):
                    ma = grid_m[a, i, j, k]
                    if ma > mc_val:
                        for b in range(k_val):
                            if b > a:
                                mb = grid_m[b, i, j, k]
                                if mb > mc_val:
                                    d_vec = grid_grad[b, i, j, k] / mb - grid_grad[a, i, j, k] / ma
                                    d_norm = ti.sqrt(
                                        d_vec[0] * d_vec[0] + d_vec[1] * d_vec[1] + d_vec[2] * d_vec[2]
                                    )
                                    if d_norm >= 1e-12:
                                        n_ab = d_vec / d_norm
                                        va = grid_v[a, i, j, k]
                                        vb = grid_v[b, i, j, k]
                                        v_rel = va - vb
                                        v_n = v_rel[0] * n_ab[0] + v_rel[1] * n_ab[1] + v_rel[2] * n_ab[2]
                                        if v_n > 0.0:
                                            m_star = (ma * mb) / (ma + mb)
                                            j_n = m_star * v_n
                                            j_vec = j_n * n_ab
                                            if mu_contact > 0.0:
                                                v_t = v_rel - v_n * n_ab
                                                vt_norm = ti.sqrt(
                                                    v_t[0] * v_t[0] + v_t[1] * v_t[1] + v_t[2] * v_t[2]
                                                )
                                                if vt_norm > 1e-12:
                                                    jt_mag = ti.min(m_star * vt_norm, mu_contact * j_n)
                                                    j_vec = j_vec + (jt_mag / vt_norm) * v_t
                                            grid_v[a, i, j, k] = va - j_vec / ma
                                            grid_v[b, i, j, k] = vb + j_vec / mb
        return n_act

    return resolve_node_contact


def run_taichi_u9_contact_unit(arch="cuda"):
    """Verify 3D K-field unilateral + Coulomb contact & 2-sphere P2G normals directly on GPU/CPU."""
    import taichi as ti
    ti.init(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32)

    # Part A: Node-level contact checks on K=8 matching pure-NumPy reference
    k_fields = 8
    resolve_k8 = _make_node_contact_func(ti, k_fields, m_cut=1e-12, max_sweeps=8)
    gm_a = ti.field(dtype=ti.f32, shape=(k_fields, 1, 1, 1))
    gv_a = ti.Vector.field(3, dtype=ti.f32, shape=(k_fields, 1, 1, 1))
    gg_a = ti.Vector.field(3, dtype=ti.f32, shape=(k_fields, 1, 1, 1))
    nact_a = ti.field(dtype=ti.i32, shape=())

    @ti.kernel
    def run_node_case(mu_c: ti.f32):
        nact_a[None] = resolve_k8(gm_a, gv_a, gg_a, 0, 0, 0, mu_c)

    def eval_node(name, masses, vels, grads, mu_c):
        m_arr = np.zeros((k_fields, 1, 1, 1), dtype=np.float32)
        v_arr = np.zeros((k_fields, 1, 1, 1, 3), dtype=np.float32)
        g_arr = np.zeros((k_fields, 1, 1, 1, 3), dtype=np.float32)
        m_arr[:, 0, 0, 0] = masses
        v_arr[:, 0, 0, 0, :] = vels
        g_arr[:, 0, 0, 0, :] = grads
        gm_a.from_numpy(m_arr)
        gv_a.from_numpy(v_arr)
        gg_a.from_numpy(g_arr)
        run_node_case(float(mu_c))
        v_gpu = gv_a.to_numpy()[:, 0, 0, 0, :].astype(np.float64)
        v_ref, n_ref = multifield_contact_node_3d(masses, vels, grads, mu=mu_c, m_cut=1e-12, max_sweeps=8)
        m64 = np.asarray(masses, dtype=np.float64)
        v0 = np.asarray(vels, dtype=np.float64)
        p0 = np.sum(m64[:, None] * v0, axis=0)
        p1 = np.sum(m64[:, None] * v_gpu, axis=0)
        dp = float(np.linalg.norm(p1 - p0))
        ke0 = 0.5 * float(np.sum(m64 * np.sum(v0 * v0, axis=1)))
        ke1 = 0.5 * float(np.sum(m64 * np.sum(v_gpu * v_gpu, axis=1)))
        dke = ke1 - ke0
        diff_ref = float(np.max(np.abs(v_gpu - v_ref)))
        return dict(
            name=name, n_act_gpu=int(nact_a[None]), n_act_ref=int(n_ref),
            dp_norm=dp, dke=dke, max_diff_vs_numpy=diff_ref,
            v_gpu_active={str(f): [round(float(x), 6) for x in v_gpu[f]] for f in range(k_fields) if masses[f] > 0.0},
        )

    cases = {}
    # 1) 2-body approaching, frictionless (mu=0), unequal mass
    m1 = np.zeros(8); v1 = np.zeros((8, 3)); g1 = np.zeros((8, 3))
    m1[0], m1[3] = 2.0, 1.0
    v1[0] = [1.5, 0.8, -0.4]; v1[3] = [-0.6, -0.2, 0.5]
    g1[0] = [-2.0, 0.0, 0.0]; g1[3] = [1.0, 0.0, 0.0]  # n_03 = +x
    cases["2body_approach_mu0"] = eval_node("2body_approach_mu0", m1, v1, g1, 0.0)

    # 2) 2-body separating, mu=0.25 => MUST be exact zero impulse!
    m2 = m1.copy(); v2 = np.zeros((8, 3)); g2 = g1.copy()
    v2[0] = [-1.0, 0.5, 0.3]; v2[3] = [1.2, -0.4, 0.1]
    c_sep = eval_node("2body_separating_nonstick", m2, v2, g2, 0.25)
    c_sep["max_vel_change"] = float(np.max(np.abs(np.array(
        [c_sep["v_gpu_active"]["0"], c_sep["v_gpu_active"]["3"]]
    ) - np.array([v2[0], v2[3]]))))
    cases["2body_separating_nonstick"] = c_sep

    # 3) 2-body Coulomb STICK (mu=0.5, ||v_t|| = 0.5 <= 0.5 * v_n = 1.0)
    m3 = np.zeros(8); v3 = np.zeros((8, 3)); g3 = np.zeros((8, 3))
    m3[1], m3[4] = 1.0, 1.0
    v3[1] = [1.0, 0.3, 0.4]; v3[4] = [-1.0, 0.0, 0.0]
    g3[1] = [-1.0, 0.0, 0.0]; g3[4] = [1.0, 0.0, 0.0]
    cases["2body_coulomb_stick"] = eval_node("2body_coulomb_stick", m3, v3, g3, 0.5)

    # 4) 2-body Coulomb SLIP (mu=0.25, ||v_t|| = 2.0 > 0.25 * v_n = 0.5)
    m4 = m3.copy(); v4 = np.zeros((8, 3)); g4 = g3.copy()
    v4[1] = [1.0, 1.2, 1.6]; v4[4] = [-1.0, 0.0, 0.0]
    cases["2body_coulomb_slip"] = eval_node("2body_coulomb_slip", m4, v4, g4, 0.25)

    # 5) 3-body simultaneous overlap (fields 0, 2, 5 in K=8), mu=0.25
    m5 = np.zeros(8); v5 = np.zeros((8, 3)); g5 = np.zeros((8, 3))
    m5[0], m5[2], m5[5] = 1.5, 1.0, 2.0
    v5[0] = [1.2, 0.4, -0.2]; v5[2] = [-0.5, 0.9, 0.3]; v5[5] = [-0.3, -0.8, 0.1]
    g5[0] = [-1.5, -0.3, 0.0]; g5[2] = [0.2, -1.0, 0.1]; g5[5] = [1.8, 1.2, -0.2]
    cases["3body_overlap_mu25"] = eval_node("3body_overlap_mu25", m5, v5, g5, 0.25)

    # Part B & C: End-to-end 2-sphere 3D P2G mass-gradient + contact on GPU
    # (Part B: interior contact at x=2.0 um; Part C: periodic seam x=0.0 um regression!)
    nx_b = 16
    inv_dx_b = float(nx_b)

    def eval_two_sphere_gpu(c0, c1, mid_i):
        centers_b = np.array([c0, c1], dtype=np.float64)
        radii_b = np.array([0.5, 0.5], dtype=np.float64)
        pts_b, pvol_b, fids_b, _ = seed_3d_spheres_points(
            centers_b, radii_b, 4.0, 4.0, 4.0, cells_per_d=4, ppc_axis=2, colors=np.array([0, 1], dtype=np.int32)
        )
        n_pts_b = len(pts_b)
        m_cut_b = float(pvol_b) * 1e-4
        m_grid_b = float(pvol_b) * 1e-6
        resolve_k2 = _make_node_contact_func(ti, 2, m_cut=m_cut_b, max_sweeps=8)
        xb = ti.Vector.field(3, dtype=ti.f32, shape=n_pts_b)
        fb = ti.field(dtype=ti.i32, shape=n_pts_b)
        gmb = ti.field(dtype=ti.f32, shape=(2, nx_b, nx_b, nx_b))
        gvb = ti.Vector.field(3, dtype=ti.f32, shape=(2, nx_b, nx_b, nx_b))
        ggb = ti.Vector.field(3, dtype=ti.f32, shape=(2, nx_b, nx_b, nx_b))
        xb.from_numpy(pts_b)
        fb.from_numpy(fids_b)

        @ti.kernel
        def p2g_and_contact_2sph(vx0: ti.f32, vx1: ti.f32, mu_c: ti.f32):
            for f, i, j, k in gmb:
                gmb[f, i, j, k] = 0.0
                gvb[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
                ggb[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            for p in range(n_pts_b):
                vp = ti.Vector([vx1, 0.0, 0.0])
                if fb[p] == 0:
                    vp = ti.Vector([vx0, 0.0, 0.0])
                Xp = xb[p] * inv_dx_b
                base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
                fx = Xp - ti.cast(base, ti.f32)
                w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
                gw = [(1.5 - fx) * inv_dx_b, 2.0 * (fx - 1.0) * inv_dx_b, -(fx - 0.5) * inv_dx_b]
                fp_id = fb[p]
                for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                    weight = w[i][0] * w[j][1] * w[k][2]
                    gvec = ti.Vector([
                        gw[i][0] * w[j][1] * w[k][2],
                        w[i][0] * gw[j][1] * w[k][2],
                        w[i][0] * w[j][1] * gw[k][2],
                    ])
                    ii = (base[0] + i + nx_b) % nx_b
                    jj = (base[1] + j + nx_b) % nx_b
                    kk = ti.max(0, ti.min(nx_b - 1, base[2] + k))
                    ti.atomic_add(gmb[fp_id, ii, jj, kk], weight * pvol_b)
                    ti.atomic_add(gvb[fp_id, ii, jj, kk], weight * pvol_b * vp)
                    ti.atomic_add(ggb[fp_id, ii, jj, kk], pvol_b * gvec)
            for f, i, j, k in gmb:
                m = gmb[f, i, j, k]
                if m > m_grid_b:
                    gvb[f, i, j, k] = gvb[f, i, j, k] / m
                else:
                    gvb[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            for i, j, k in ti.ndrange(nx_b, nx_b, nx_b):
                resolve_k2(gmb, gvb, ggb, i, j, k, mu_c)

        p2g_and_contact_2sph(1.0, -1.0, 0.0)
        gm_np = gmb.to_numpy().astype(np.float64)
        gv_app = gvb.to_numpy().astype(np.float64)
        gg_np = ggb.to_numpy().astype(np.float64)
        min_gm = float(np.min(gm_np))
        mass_exp = float(n_pts_b) * float(pvol_b)
        mass_rel_err = abs(float(np.sum(gm_np)) - mass_exp) / max(mass_exp, 1e-30)
        ov_mask = (gm_np[0] > m_cut_b) & (gm_np[1] > m_cut_b)
        n_ov = int(np.sum(ov_mask))
        d_ov = gg_np[1, ov_mask] / gm_np[1, ov_mask, None] - gg_np[0, ov_mask] / gm_np[0, ov_mask, None]
        n_ov_vecs = d_ov / np.linalg.norm(d_ov, axis=1, keepdims=True)
        mean_nx = float(np.mean(n_ov_vecs[:, 0])) if n_ov > 0 else -1.0
        min_nx = float(np.min(n_ov_vecs[:, 0])) if n_ov > 0 else -1.0
        mid_mask = np.zeros_like(ov_mask)
        mid_mask[int(mid_i), :, :] = ov_mask[int(mid_i), :, :]
        d_mid = gg_np[1, mid_mask] / gm_np[1, mid_mask, None] - gg_np[0, mid_mask] / gm_np[0, mid_mask, None]
        n_mid = d_mid / np.linalg.norm(d_mid, axis=1, keepdims=True)
        mid_min_nx = float(np.min(n_mid[:, 0])) if len(n_mid) > 0 else -1.0
        closing_after = np.einsum("ij,ij->i", gv_app[0, ov_mask] - gv_app[1, ov_mask], n_ov_vecs)
        max_closing_after = float(np.max(closing_after)) if n_ov > 0 else 1e9

        p2g_and_contact_2sph(-1.0, 1.0, 0.25)
        gv_sep = gvb.to_numpy().astype(np.float64)
        sep_err_0 = float(np.max(np.abs(gv_sep[0, ov_mask] - np.array([-1.0, 0.0, 0.0])))) if n_ov > 0 else 1e9
        sep_err_1 = float(np.max(np.abs(gv_sep[1, ov_mask] - np.array([1.0, 0.0, 0.0])))) if n_ov > 0 else 1e9
        info = dict(
            n_overlap_nodes=n_ov,
            n_midplane_nodes=int(len(n_mid)),
            min_grid_mass=min_gm,
            mass_rel_err=round(mass_rel_err, 7),
            mean_normal_x=round(mean_nx, 6),
            min_normal_x=round(min_nx, 6),
            midplane_min_normal_x=round(mid_min_nx, 6),
            max_closing_after_approach=round(max_closing_after, 6),
            max_vel_err_separating=round(max(sep_err_0, sep_err_1), 7),
        )
        ok_sph = (
            min_gm >= 0.0
            and mass_rel_err < 1e-4
            and n_ov > 0
            and len(n_mid) > 0
            and mean_nx > 0.85
            and min_nx > 0.5
            and mid_min_nx > 0.999
            and max_closing_after <= 1e-5
            and max(sep_err_0, sep_err_1) < 1e-5
        )
        return info, ok_sph

    two_sph, sph_ok = eval_two_sphere_gpu([1.5, 2.0, 2.0], [2.5, 2.0, 2.0], mid_i=nx_b // 2)
    seam_sph, seam_ok = eval_two_sphere_gpu([3.5, 2.0, 2.0], [0.5, 2.0, 2.0], mid_i=0)

    node_ok = all(
        c["n_act_gpu"] == c["n_act_ref"]
        and c["dp_norm"] < 1e-5
        and c["dke"] <= 1e-6
        and c["max_diff_vs_numpy"] < 1e-5
        for c in cases.values()
    ) and cases["2body_separating_nonstick"]["max_vel_change"] < 1e-6
    ok = bool(node_ok and sph_ok and seam_ok)
    return dict(
        label=PHASE1_TAG,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        test="U9_3D_CONTACT_GPU",
        arch=arch,
        status="U9_3D_CONTACT_PASS" if ok else "U9_3D_CONTACT_FAIL",
        node_cases=cases,
        two_sphere_p2g=two_sph,
        periodic_seam_x0_p2g=seam_sph,
        gpu_mem=query_gpu_mem_mb(),
    )


def run_taichi_3d_smoke(
    name,
    lx_um=25.0,
    ly_um=25.0,
    lz_um=15.0,
    cells_per_d=8,
    e_gpa=1.53,
    nu=0.49,
    sigma_y_gpa=0.30,
    n_load_steps=500,
    n_unload_steps=200,
    n_fields=1,
    seed=101,
    arch="cuda",
    gpu_mem_gb=18.0,
):
    """Run a 3D unilateral U8/U4 MLS-MPM smoke & exact RTX 3090 VRAM/throughput probe."""
    import taichi as ti

    t_start = time.monotonic()
    nx = int(round(lx_um * cells_per_d))
    ny = int(round(ly_um * cells_per_d))
    nz = int(round(lz_um * cells_per_d)) + 6  # small top headroom for lid
    dx = 1.0 / float(nx)
    inv_dx = float(nx)

    pack = generate_loose_3d_sphere_packing(lx_um, ly_um, lz_um, d_se_um=1.0, target_phi=0.45, seed=seed)
    colors = None
    colors_used = 1
    if n_fields > 1:
        # Assign sphere colors mod n_fields for VRAM/throughput scaling probe
        c_raw, colors_used, _ = color_spheres_k(pack["centers_um"], pack["radii_um"], lx_um, ly_um, cutoff_extra=0.3)
        colors = (c_raw % int(n_fields)).astype(np.int32)

    pts_box, pvol, fids, m_per = seed_3d_spheres_points(
        pack["centers_um"], pack["radii_um"], lx_um, ly_um, lz_um, cells_per_d, ppc_axis=2, colors=colors
    )
    n_pts = len(pts_box)
    est = estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=n_fields, fp_bytes=4)
    cfl = compute_cfl_dt_3d(e_gpa, nu, dx, rho=1.0, cfl=0.20)
    dt = float(cfl["dt"])
    mu_val = float(cfl["mu"])
    la_val = float(cfl["lam"])
    y_val = float(sigma_y_gpa)
    v_wall = 0.04 * float(cfl["c_s"])  # quasi-static V/c_S <= 0.05

    kw = dict(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32, random_seed=int(seed))
    if arch == "cuda":
        # Pre-allocate safe cap below free VRAM so probe measures true usage cleanly
        gm = query_gpu_mem_mb()
        cap = gpu_mem_gb
        if gm is not None:
            cap = min(gpu_mem_gb, round(min(gm["total_mb"] * 0.85, gm["free_mb"] * 0.90) / 1024.0, 1))
        kw["device_memory_GB"] = max(2.0, cap)
    ti.init(**kw)

    x = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    v = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    C = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    F = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    fid = ti.field(dtype=ti.i32, shape=n_pts)

    grid_v = ti.Vector.field(3, dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    grid_m = ti.field(dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    top_imp = ti.field(dtype=ti.f32, shape=())
    bot_imp = ti.field(dtype=ti.f32, shape=())
    nonfin_cnt = ti.field(dtype=ti.i32, shape=())

    x.from_numpy(pts_box)
    v.fill(0.0)
    C.fill(0.0)
    fid.from_numpy(fids)

    @ti.kernel
    def init_F():
        for p in range(n_pts):
            F[p] = ti.Matrix.identity(ti.f32, 3)

    init_F()

    ly_box = float(ly_um) / float(lx_um)
    box_area = 1.0 * ly_box
    lz_box = float(lz_um) / float(lx_um)
    solid_vol_box = float(n_pts) * float(pvol)
    m_cut_grid = float(pvol) * 1e-6

    @ti.kernel
    def substep(z_lid: ti.f32, v_plate_z: ti.f32):
        for f, i, j, k in grid_m:
            grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            grid_m[f, i, j, k] = 0.0
        top_imp[None] = 0.0
        bot_imp[None] = 0.0

        # P2G (Hencky-like J2 von Mises projection + APIC)
        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]

            Fp = (ti.Matrix.identity(ti.f32, 3) + dt * C[p]) @ F[p]
            U, sig, V = ti.svd(Fp)
            # Clamp singular values for numerical safety + Hencky J2 plastic return
            eps = ti.Vector([
                ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)),
                ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)),
                ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3)),
            ])
            tr = (eps[0] + eps[1] + eps[2]) / 3.0
            dev = eps - ti.Vector([tr, tr, tr])
            dev_norm = ti.sqrt(dev[0] ** 2 + dev[1] ** 2 + dev[2] ** 2 + 1e-16)
            # von Mises yield in Hencky dev strain: sqrt(3/2) * 2*mu*||dev|| <= sigma_y
            y_strain = y_val / (ti.sqrt(6.0) * mu_val)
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

            # Kirchoff stress tau = 2*mu*eps + lam*tr_eps*I in principal frame
            tr_sum = eps[0] + eps[1] + eps[2]
            tau_diag = ti.Matrix([
                [2.0 * mu_val * eps[0] + la_val * tr_sum, 0.0, 0.0],
                [0.0, 2.0 * mu_val * eps[1] + la_val * tr_sum, 0.0],
                [0.0, 0.0, 2.0 * mu_val * eps[2] + la_val * tr_sum],
            ])
            tau = U @ tau_diag @ U.transpose()
            stress = -dt * pvol * 4.0 * inv_dx * inv_dx * tau
            affine = stress + pvol * C[p]
            fp_id = fid[p]

            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i + nx) % nx
                jj = (base[1] + j + ny) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (pvol * v[p] + affine @ dpos))
                ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * pvol)

        # Grid update + STRICT UNILATERAL U8 floor & top lid
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > m_cut_grid:
                gv = grid_v[f, i, j, k] / m
                z_node = ti.cast(k, ti.f32) * dx
                # Unilateral floor at z <= dx (never pulls down!)
                if z_node <= dx and gv[2] < 0.0:
                    ti.atomic_add(bot_imp[None], -m * gv[2])
                    gv[2] = 0.0
                # STRICT UNILATERAL U8 top plate at z >= z_lid (never pulls up!)
                if z_node >= z_lid and gv[2] > v_plate_z:
                    ti.atomic_add(top_imp[None], m * (gv[2] - v_plate_z))
                    gv[2] = v_plate_z
                grid_v[f, i, j, k] = gv
            else:
                grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])

        # G2P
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
            nx_p = x[p] + dt * new_v
            # Periodic x, y; clamp z inside grid
            nx_p[0] = nx_p[0] - ti.floor(nx_p[0])
            nx_p[1] = nx_p[1] - ti.floor(nx_p[1] / ly_box) * ly_box
            nx_p[2] = ti.max(dx * 0.5, ti.min(ti.cast(nz - 2, ti.f32) * dx, nx_p[2]))
            x[p] = nx_p
            if not (ti.abs(nx_p[0]) < 1e6 and ti.abs(nx_p[1]) < 1e6 and ti.abs(nx_p[2]) < 1e6):
                ti.atomic_add(nonfin_cnt[None], 1)

    # Warm-up 1 JIT step before timing
    z_lid = lz_box
    substep(z_lid, -v_wall)
    ti.sync()
    mem_after_alloc = query_gpu_mem_mb()

    t_run = time.monotonic()
    max_p_top = 0.0
    max_p_bot = 0.0
    for _ in range(int(n_load_steps)):
        z_lid = max(3.0 * dx, z_lid - v_wall * dt)
        substep(z_lid, -v_wall)
        p_top = float(top_imp[None]) / (dt * box_area)
        p_bot = float(bot_imp[None]) / (dt * box_area)
        max_p_top = max(max_p_top, p_top)
        max_p_bot = max(max_p_bot, p_bot)
    ti.sync()
    z_after_load = z_lid
    por_after_load = 1.0 - solid_vol_box / (box_area * max(z_after_load - dx, dx))

    min_top_unload = math.inf
    u4_neg_steps = 0
    for _ in range(int(n_unload_steps)):
        z_lid = min(lz_box + 2.0 * dx, z_lid + v_wall * dt)
        substep(z_lid, +v_wall)
        p_top = float(top_imp[None]) / (dt * box_area)
        min_top_unload = min(min_top_unload, p_top)
        if p_top < -1e-6:
            u4_neg_steps += 1
    ti.sync()
    run_s = time.monotonic() - t_run
    mem_peak = query_gpu_mem_mb()
    tot_steps = int(n_load_steps) + int(n_unload_steps)

    return dict(
        label=FIRST_RUN_TAG,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=name,
        arch=arch,
        box_um=[lx_um, ly_um, lz_um],
        cells_per_d=cells_per_d,
        grid=[nx, ny, nz],
        n_fields=n_fields,
        graph_colors_needed=colors_used,
        n_spheres=pack["n_spheres"],
        n_points=n_pts,
        points_per_sphere=m_per,
        phi0=pack["phi0"],
        e_gpa=e_gpa,
        nu=nu,
        sigma_y_gpa=sigma_y_gpa,
        dt=dt,
        v_wall=v_wall,
        steps_load=int(n_load_steps),
        steps_unload=int(n_unload_steps),
        nonfinite_count=int(nonfin_cnt[None]),
        max_p_top_load_gpa=max_p_top,
        max_p_bot_load_gpa=max_p_bot,
        porosity_after_load=por_after_load,
        min_p_top_unload_gpa=0.0 if math.isinf(min_top_unload) else min_top_unload,
        u4_neg_top_steps=u4_neg_steps,
        u4_pass=(u4_neg_steps == 0),
        vram_est=est,
        gpu_mem_after_alloc=mem_after_alloc,
        gpu_mem_end=mem_peak,
        run_s=round(run_s, 3),
        total_s=round(time.monotonic() - t_start, 3),
        steps_per_sec=round(tot_steps / max(run_s, 1e-6), 2),
        status="COMPLETE" if int(nonfin_cnt[None]) == 0 else "NONFINITE_FAIL",
    )


def run_taichi_3d_load_unload(
    name,
    lx_um=25.0,
    ly_um=25.0,
    lz_um=15.0,
    cells_per_d=8,
    e_gpa=1.53,
    nu=0.49,
    sigma_y_gpa=0.30,
    target_gpa=0.30,
    platen_mach=0.01,
    max_v_over_cs=0.04,
    substeps_per_frame=20,
    max_load_steps=90000,
    hold_steps=400,
    unload_steps=4000,
    trace_every_frames=10,
    n_fields=1,
    contact_mode="single",
    mu_contact=0.0,
    color_cutoff_extra=0.5,
    contact_sweeps=8,
    auto_detach=False,
    max_unload_steps=16000,
    detach_threshold_gpa=1e-4,
    detach_frames=20,
    detach_extra_steps=500,
    damp_load_dev=0.0,
    damp_unload=0.0,
    label=None,
    seed=101,
    arch="cuda",
    gpu_mem_gb=18.0,
):
    """Real-load 3D unilateral MLS-MPM compaction to target_gpa + hold + U4/U8 unload.

    Supports both single-field (contact_mode='single', K=1) and K-color multi-field
    unilateral + 3D isotropic Coulomb contact (contact_mode='multifield', K>=2).
    """
    import taichi as ti

    if contact_mode not in ("single", "multifield"):
        raise ValueError(f"Unsupported contact_mode={contact_mode!r}")
    use_contact = (contact_mode == "multifield")
    if use_contact and int(n_fields) < 2:
        raise ValueError("contact_mode='multifield' requires n_fields >= 2")
    if float(mu_contact) < 0.0:
        raise ValueError(f"mu_contact must be >= 0, got {mu_contact}")

    t_start = time.monotonic()
    nx = int(round(lx_um * cells_per_d))
    ny = int(round(ly_um * cells_per_d))
    dx = 1.0 / float(nx)
    inv_dx = float(nx)

    pack = generate_loose_3d_sphere_packing(lx_um, ly_um, lz_um, d_se_um=1.0, target_phi=0.45, seed=seed)
    colors = None
    colors_used = 1
    color_collision_free = True
    if int(n_fields) > 1:
        c_raw, colors_used, _ = color_spheres_k(
            pack["centers_um"], pack["radii_um"], lx_um, ly_um, cutoff_extra=float(color_cutoff_extra)
        )
        color_collision_free = bool(colors_used <= int(n_fields))
        if use_contact and not color_collision_free:
            raise RuntimeError(
                f"Fail-closed graph coloring check: colors_used={colors_used} > n_fields={n_fields} "
                f"(cutoff_extra={color_cutoff_extra} um)"
            )
        colors = c_raw.astype(np.int32) if color_collision_free else (c_raw % int(n_fields)).astype(np.int32)

    pts_box, pvol, fids, m_per = seed_3d_spheres_points(
        pack["centers_um"], pack["radii_um"], lx_um, ly_um, lz_um, cells_per_d,
        ppc_axis=2, colors=colors, z_floor_pad_dx=1.5,
    )
    n_pts = len(pts_box)
    z_max_init = float(np.max(pts_box[:, 2]))
    z_lid_init = z_max_init + 0.5 * dx
    nz = max(int(round(lz_um * cells_per_d)) + 10, int(math.ceil(z_lid_init / dx)) + 10)

    est = estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=n_fields, fp_bytes=4, has_grad=use_contact)
    cfl = compute_cfl_dt_3d(e_gpa, nu, dx, rho=1.0, cfl=0.20)
    dt = float(cfl["dt"])
    mu_val = float(cfl["mu"])
    la_val = float(cfl["lam"])
    y_val = float(sigma_y_gpa)
    mu_c_val = float(mu_contact)
    vw_info = compute_quasistatic_v_wall(cfl["c_p"], cfl["c_s"], platen_mach=platen_mach, max_v_over_cs=max_v_over_cs)
    v_wall = float(vw_info["v_wall"])
    h_box_ref = max(z_lid_init - dx, dx)
    damp_dev_c = compute_rayleigh_damp_coeff(damp_load_dev, cfl["c_p"], h_box_ref, dt)
    damp_ul_c = compute_rayleigh_damp_coeff(damp_unload, cfl["c_p"], h_box_ref, dt)
    use_damp_dev = damp_dev_c > 0.0
    use_damp_ul = damp_ul_c > 0.0

    kw = dict(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32, random_seed=int(seed))
    if arch == "cuda":
        gm = query_gpu_mem_mb()
        cap = gpu_mem_gb
        if gm is not None:
            cap = min(gpu_mem_gb, round(min(gm["total_mb"] * 0.85, gm["free_mb"] * 0.90) / 1024.0, 1))
        kw["device_memory_GB"] = max(2.0, cap)
    ti.init(**kw)

    x = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    v = ti.Vector.field(3, dtype=ti.f32, shape=n_pts)
    C = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    F = ti.Matrix.field(3, 3, dtype=ti.f32, shape=n_pts)
    fid = ti.field(dtype=ti.i32, shape=n_pts)

    grid_v = ti.Vector.field(3, dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    grid_m = ti.field(dtype=ti.f32, shape=(n_fields, nx, ny, nz))
    grid_grad = ti.Vector.field(3, dtype=ti.f32, shape=(n_fields, nx, ny, nz) if use_contact else (1, 1, 1, 1))
    top_imp = ti.field(dtype=ti.f32, shape=())
    bot_imp = ti.field(dtype=ti.f32, shape=())
    nonfin_cnt = ti.field(dtype=ti.i32, shape=())
    frame_ptop_sum = ti.field(dtype=ti.f32, shape=())
    frame_pbot_sum = ti.field(dtype=ti.f32, shape=())
    frame_ptop_max_sub = ti.field(dtype=ti.f32, shape=())
    max_ptop_sub = ti.field(dtype=ti.f32, shape=())
    max_pbot_sub = ti.field(dtype=ti.f32, shape=())
    min_ptop_ul_sub = ti.field(dtype=ti.f32, shape=())
    u4_neg_sub = ti.field(dtype=ti.i32, shape=())
    contact_2_step = ti.field(dtype=ti.i32, shape=())
    contact_3p_step = ti.field(dtype=ti.i32, shape=())
    ke_step = ti.field(dtype=ti.f32, shape=())

    x.from_numpy(pts_box)
    v.fill(0.0)
    C.fill(0.0)
    fid.from_numpy(fids)
    max_ptop_sub[None] = 0.0
    max_pbot_sub[None] = 0.0
    min_ptop_ul_sub[None] = 1e9
    u4_neg_sub[None] = 0
    contact_2_step[None] = 0
    contact_3p_step[None] = 0

    m_cut_grid = float(pvol) * 1e-6
    m_cut_contact = float(pvol) * 1e-4
    resolve_contact = _make_node_contact_func(ti, n_fields, m_cut=m_cut_contact, max_sweeps=int(contact_sweeps))

    @ti.kernel
    def init_F():
        for p in range(n_pts):
            F[p] = ti.Matrix.identity(ti.f32, 3)

    init_F()

    ly_box = float(ly_um) / float(lx_um)
    box_area = 1.0 * ly_box
    solid_vol_box = float(n_pts) * float(pvol)
    por0 = 1.0 - solid_vol_box / (box_area * max(z_lid_init - dx, dx))

    @ti.kernel
    def substep_and_tally(z_lid: ti.f32, v_plate_z: ti.f32, is_unload: ti.i32):
        for f, i, j, k in grid_m:
            grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            grid_m[f, i, j, k] = 0.0
            if ti.static(use_contact):
                grid_grad[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
        top_imp[None] = 0.0
        bot_imp[None] = 0.0
        contact_2_step[None] = 0
        contact_3p_step[None] = 0
        ke_step[None] = 0.0

        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            gw = [(1.5 - fx) * inv_dx, 2.0 * (fx - 1.0) * inv_dx, -(fx - 0.5) * inv_dx]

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
            y_strain = y_val / (ti.sqrt(6.0) * mu_val)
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
                [2.0 * mu_val * eps[0] + la_val * tr_sum, 0.0, 0.0],
                [0.0, 2.0 * mu_val * eps[1] + la_val * tr_sum, 0.0],
                [0.0, 0.0, 2.0 * mu_val * eps[2] + la_val * tr_sum],
            ])
            tau = U @ tau_diag @ U.transpose()
            stress = -dt * pvol * 4.0 * inv_dx * inv_dx * tau
            affine = stress + pvol * C[p]
            fp_id = fid[p]

            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i + nx) % nx
                jj = (base[1] + j + ny) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (pvol * v[p] + affine @ dpos))
                ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * pvol)
                if ti.static(use_contact):
                    gvec = ti.Vector([
                        gw[i][0] * w[j][1] * w[k][2],
                        w[i][0] * gw[j][1] * w[k][2],
                        w[i][0] * w[j][1] * gw[k][2],
                    ])
                    ti.atomic_add(grid_grad[fp_id, ii, jj, kk], pvol * gvec)

        # Grid pass 1: momentum -> velocity (with pvol-scaled noise cutoff & optional Phase 1B damping)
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
                        scale_d = 1.0 / (1.0 + damp_dev_c)
                        gv[0] = gv[0] * scale_d
                        gv[1] = gv[1] * scale_d
                        gv[2] = v_aff_z + (gv[2] - v_aff_z) * scale_d
                if ti.static(use_damp_ul):
                    if is_unload != 0:
                        scale_u = 1.0 / (1.0 + damp_ul_c)
                        gv = gv * scale_u
                grid_v[f, i, j, k] = gv
            else:
                grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])

        # Grid pass 2a (pre-contact wall BC matching 2D dem_suyoung_sf2d_dev.py) + pass 2b (3D K-field contact)
        if ti.static(use_contact):
            for f, i, j, k in grid_m:
                m = grid_m[f, i, j, k]
                if m > m_cut_grid:
                    gv = grid_v[f, i, j, k]
                    z_node = ti.cast(k, ti.f32) * dx
                    if z_node <= dx and gv[2] < 0.0:
                        ti.atomic_add(bot_imp[None], -m * gv[2])
                        gv[2] = 0.0
                    if z_node >= z_lid and gv[2] > v_plate_z:
                        ti.atomic_add(top_imp[None], m * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z
                    grid_v[f, i, j, k] = gv

            for i, j, k in ti.ndrange(nx, ny, nz):
                n_act = resolve_contact(grid_m, grid_v, grid_grad, i, j, k, mu_c_val)
                if n_act == 2:
                    ti.atomic_add(contact_2_step[None], 1)
                elif n_act >= 3:
                    ti.atomic_add(contact_3p_step[None], 1)

        # Grid pass 3: final unilateral floor + strict unilateral U8 top platen
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > m_cut_grid:
                gv = grid_v[f, i, j, k]
                z_node = ti.cast(k, ti.f32) * dx
                if z_node <= dx and gv[2] < 0.0:
                    ti.atomic_add(bot_imp[None], -m * gv[2])
                    gv[2] = 0.0
                if z_node >= z_lid and gv[2] > v_plate_z:
                    ti.atomic_add(top_imp[None], m * (gv[2] - v_plate_z))
                    gv[2] = v_plate_z
                grid_v[f, i, j, k] = gv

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
            ti.atomic_add(ke_step[None], 0.5 * pvol * new_v.dot(new_v))
            nx_p = x[p] + dt * new_v
            nx_p[0] = nx_p[0] - ti.floor(nx_p[0])
            nx_p[1] = nx_p[1] - ti.floor(nx_p[1] / ly_box) * ly_box
            nx_p[2] = ti.max(dx * 0.5, ti.min(ti.cast(nz - 2, ti.f32) * dx, nx_p[2]))
            x[p] = nx_p
            if not (ti.abs(nx_p[0]) < 1e6 and ti.abs(nx_p[1]) < 1e6 and ti.abs(nx_p[2]) < 1e6):
                ti.atomic_add(nonfin_cnt[None], 1)

        p_t = top_imp[None] / (dt * box_area)
        p_b = bot_imp[None] / (dt * box_area)
        frame_ptop_sum[None] += p_t
        frame_pbot_sum[None] += p_b
        if p_t > frame_ptop_max_sub[None]:
            frame_ptop_max_sub[None] = p_t
        if is_unload == 0:
            if p_t > max_ptop_sub[None]:
                max_ptop_sub[None] = p_t
            if p_b > max_pbot_sub[None]:
                max_pbot_sub[None] = p_b
        elif is_unload == 1:
            if p_t < min_ptop_ul_sub[None]:
                min_ptop_ul_sub[None] = p_t
            if p_t < -1e-6:
                u4_neg_sub[None] += 1

    # Warm-up 1 JIT step
    z_lid = z_lid_init
    frame_ptop_sum[None] = 0.0
    frame_pbot_sum[None] = 0.0
    frame_ptop_max_sub[None] = 0.0
    substep_and_tally(z_lid, 0.0, 2)
    ti.sync()
    mem_after_alloc = query_gpu_mem_mb()

    t_run = time.monotonic()
    sub_n = max(1, int(substeps_per_frame))
    max_load_frames = max(1, int(math.ceil(max_load_steps / sub_n)))
    trace = []
    reached_target = False
    consec_above = 0
    steps_load_done = 0
    p_top_at_target = 0.0
    p_bot_at_target = 0.0
    por_at_target = por0
    max_ptop_frame = 0.0
    max_pbot_frame = 0.0
    c2_peak = 0
    c3_peak = 0
    c2_target = 0
    c3_target = 0
    aborted_nonfinite = False
    w_ext_load = 0.0
    ke_at_target = 0.0
    ke_max_load = 0.0

    for fr in range(1, max_load_frames + 1):
        frame_ptop_sum[None] = 0.0
        frame_pbot_sum[None] = 0.0
        for _ in range(sub_n):
            z_lid = max(3.0 * dx, z_lid - v_wall * dt)
            substep_and_tally(z_lid, -v_wall, 0)
            steps_load_done += 1
        p_top_fr = float(frame_ptop_sum[None]) / sub_n
        p_bot_fr = float(frame_pbot_sum[None]) / sub_n
        ke_now = float(ke_step[None])
        ke_max_load = max(ke_max_load, ke_now)
        w_ext_load += p_top_fr * box_area * (v_wall * dt * sub_n)
        max_ptop_frame = max(max_ptop_frame, p_top_fr)
        max_pbot_frame = max(max_pbot_frame, p_bot_fr)
        c2_now = int(contact_2_step[None])
        c3_now = int(contact_3p_step[None])
        c2_peak = max(c2_peak, c2_now)
        c3_peak = max(c3_peak, c3_now)
        por_fr = 1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx))
        if int(nonfin_cnt[None]) > 0:
            aborted_nonfinite = True
            trace.append(dict(
                phase="abort_nonfinite_load", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(p_top_fr, 5), p_bot_gpa=round(p_bot_fr, 5),
                nonfinite_count=int(nonfin_cnt[None]),
            ))
            break
        if fr == 1 or fr % int(trace_every_frames) == 0:
            row = dict(
                phase="load", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(p_top_fr, 5), p_bot_gpa=round(p_bot_fr, 5),
                ke=round(ke_now, 8),
            )
            if use_contact:
                row["c2_nodes"] = c2_now
                row["c3p_nodes"] = c3_now
            trace.append(row)
        # Arming guard: require real compaction >= 5%p before accepting target reach
        if por_fr <= por0 - 0.05 and p_top_fr >= float(target_gpa):
            consec_above += 1
        else:
            consec_above = 0
        if consec_above >= 3:
            reached_target = True
            p_top_at_target = p_top_fr
            p_bot_at_target = p_bot_fr
            por_at_target = por_fr
            ke_at_target = ke_now
            c2_target = c2_now
            c3_target = c3_now
            row = dict(
                phase="load_target", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(p_top_fr, 5), p_bot_gpa=round(p_bot_fr, 5),
                ke=round(ke_now, 8),
            )
            if use_contact:
                row["c2_nodes"] = c2_now
                row["c3p_nodes"] = c3_now
            trace.append(row)
            break

    z_after_load = z_lid
    por_after_load = 1.0 - solid_vol_box / (box_area * max(z_after_load - dx, dx))

    # Hold phase (v_plate = 0)
    hold_frames = max(1, int(math.ceil(hold_steps / sub_n)))
    p_top_hold = 0.0
    p_bot_hold = 0.0
    steps_hold_done = 0
    if not aborted_nonfinite:
        for fr in range(1, hold_frames + 1):
            frame_ptop_sum[None] = 0.0
            frame_pbot_sum[None] = 0.0
            for _ in range(sub_n):
                substep_and_tally(z_lid, 0.0, 2)
                steps_hold_done += 1
            p_top_hold = float(frame_ptop_sum[None]) / sub_n
            p_bot_hold = float(frame_pbot_sum[None]) / sub_n
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break
    z_np_load = x.to_numpy()[:, 2]
    z_fin_load = z_np_load[np.isfinite(z_np_load)]
    z_bed_p995_load_um = float(np.percentile(z_fin_load, 99.5) - dx) * lx_um if len(z_fin_load) > 0 else 0.0

    # Unilateral U4/U8 Unloading phase (auto-detach or fixed steps; exact step-budget clipping & substep-max recontact R1-05)
    steps_unload_done = 0
    p_top_ul_end = 0.0
    p_bot_ul_end = 0.0
    p_top_ul_max_sub_end = 0.0
    detached = False
    detach_stabilization_complete = False
    detach_step = None
    recontact_after_detach = False
    recontact_event_count = 0
    max_recontact_substep_gpa = 0.0
    extra_steps_rem = 0
    if not aborted_nonfinite and bool(auto_detach):
        max_ul_budget = max(0, int(max_unload_steps))
        req_confirm_steps = max(1, int(detach_frames) * int(sub_n))
        req_extra_steps = max(1, int(detach_extra_steps))
        consec_zero_steps = 0
        fr = 0
        while steps_unload_done < max_ul_budget:
            fr += 1
            rem_budget = max_ul_budget - steps_unload_done
            n_sub_u = compute_next_unload_substep_count(
                detached=detached,
                consec_zero_steps=consec_zero_steps,
                extra_steps_rem=extra_steps_rem,
                rem_budget=rem_budget,
                sub_n=sub_n,
                req_confirm_steps=req_confirm_steps,
            )
            frame_ptop_sum[None] = 0.0
            frame_pbot_sum[None] = 0.0
            frame_ptop_max_sub[None] = 0.0
            for _ in range(n_sub_u):
                z_next = min(z_lid_init + 5.0 * dx, z_lid + v_wall * dt)
                v_plate_eff = (z_next - z_lid) / dt
                z_lid = z_next
                substep_and_tally(z_lid, v_plate_eff, 1)
                steps_unload_done += 1
            p_top_ul_end = float(frame_ptop_sum[None]) / float(n_sub_u)
            p_bot_ul_end = float(frame_pbot_sum[None]) / float(n_sub_u)
            p_top_ul_max_sub_end = float(frame_ptop_max_sub[None])
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                trace.append(dict(
                    phase="abort_nonfinite_unload",
                    step=steps_load_done + steps_hold_done + steps_unload_done,
                    z_lid_um=round((z_lid - dx) * lx_um, 4),
                    p_top_gpa=round(p_top_ul_end, 5),
                    p_top_max_sub_gpa=round(p_top_ul_max_sub_end, 5),
                    nonfinite_count=int(nonfin_cnt[None]),
                ))
                break
            st = advance_unload_detach_state(
                p_top_ul_end,
                p_top_ul_max_sub_end,
                consec_zero_steps,
                detached,
                extra_steps_rem,
                recontact_after_detach,
                recontact_event_count,
                max_recontact_substep_gpa,
                threshold_gpa=detach_threshold_gpa,
                steps_unload_done=steps_unload_done,
                detach_step=detach_step,
                step_inc=n_sub_u,
                req_units=req_confirm_steps,
                extra_units=req_extra_steps,
            )
            consec_zero_steps = st["consec_zero"]
            detached = st["detached"]
            extra_steps_rem = st["extra_rem"]
            just_detached = st["just_detached"]
            detach_step = st["detach_step"]
            recontact_after_detach = st["recontact_after_detach"]
            recontact_event_count = st["recontact_event_count"]
            max_recontact_substep_gpa = st["max_recontact_substep_gpa"]
            detach_stabilization_complete = st["stabilization_complete"]
            if fr == 1 or fr % int(trace_every_frames) == 0 or just_detached or detach_stabilization_complete or steps_unload_done >= max_ul_budget:
                trace.append(dict(
                    phase="unload_detach" if just_detached else "unload",
                    step=steps_load_done + steps_hold_done + steps_unload_done,
                    t_phys=round((steps_load_done + steps_hold_done + steps_unload_done) * dt, 6),
                    z_lid_um=round((z_lid - dx) * lx_um, 4),
                    porosity=round(1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx)), 5),
                    p_top_gpa=round(p_top_ul_end, 5),
                    p_top_max_sub_gpa=round(p_top_ul_max_sub_end, 5),
                    p_bot_gpa=round(p_bot_ul_end, 5),
                    ke_step=round(float(ke_step[None]), 8),
                ))
            if detach_stabilization_complete:
                break
        # R1-05 fail-closed: budget exhaustion before stabilization window finishes is NOT detached!
        if not detach_stabilization_complete:
            detached = False
    elif not aborted_nonfinite:
        ul_budget_fixed = max(0, int(unload_steps))
        fr = 0
        while steps_unload_done < ul_budget_fixed:
            fr += 1
            n_sub_u = min(sub_n, ul_budget_fixed - steps_unload_done)
            frame_ptop_sum[None] = 0.0
            frame_pbot_sum[None] = 0.0
            frame_ptop_max_sub[None] = 0.0
            for _ in range(n_sub_u):
                z_next = min(z_lid_init + 3.0 * dx, z_lid + v_wall * dt)
                v_plate_eff = (z_next - z_lid) / dt
                z_lid = z_next
                substep_and_tally(z_lid, v_plate_eff, 1)
                steps_unload_done += 1
            p_top_ul_end = float(frame_ptop_sum[None]) / float(n_sub_u)
            p_bot_ul_end = float(frame_pbot_sum[None]) / float(n_sub_u)
            p_top_ul_max_sub_end = float(frame_ptop_max_sub[None])
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break
            if fr == 1 or fr % int(trace_every_frames) == 0 or steps_unload_done >= ul_budget_fixed:
                trace.append(dict(
                    phase="unload", step=steps_load_done + steps_hold_done + steps_unload_done,
                    z_lid_um=round((z_lid - dx) * lx_um, 4),
                    porosity=round(1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx)), 5),
                    p_top_gpa=round(p_top_ul_end, 5),
                    p_top_max_sub_gpa=round(p_top_ul_max_sub_end, 5),
                    p_bot_gpa=round(p_bot_ul_end, 5),
                ))
        detached = bool(max(p_top_ul_end, p_top_ul_max_sub_end) <= float(detach_threshold_gpa))
        detach_stabilization_complete = detached
    extra_frames_rem = int(math.ceil(extra_steps_rem / float(sub_n))) if extra_steps_rem > 0 else 0

    ti.sync()
    ke_ul_end = float(ke_step[None])
    z_np_ul = x.to_numpy()[:, 2]
    z_fin_ul = z_np_ul[np.isfinite(z_np_ul)]
    z_bed_p995_ul_um = float(np.percentile(z_fin_ul, 99.5) - dx) * lx_um if len(z_fin_ul) > 0 else 0.0
    por_after_unload_bed = 1.0 - solid_vol_box / (box_area * max(z_bed_p995_ul_um / lx_um, dx))
    springback_pct = ((z_bed_p995_ul_um - z_bed_p995_load_um) / max(z_bed_p995_load_um, 1e-6)) * 100.0

    run_s = time.monotonic() - t_run
    mem_peak = query_gpu_mem_mb()
    tot_steps = steps_load_done + steps_hold_done + steps_unload_done
    max_ptop_s = float(max_ptop_sub[None])
    max_pbot_s = float(max_pbot_sub[None])
    min_ptop_ul = float(min_ptop_ul_sub[None])
    if min_ptop_ul > 1e8:
        min_ptop_ul = 0.0
    u4_neg = int(u4_neg_sub[None])
    nonfin = int(nonfin_cnt[None])

    verdict = evaluate_real_load_u4_verdict(
        reached_target=reached_target,
        max_p_top_load_gpa=max_ptop_frame,
        target_gpa=target_gpa,
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        min_p_top_unload_gpa=min_ptop_ul,
        require_detach=bool(auto_detach),
        detached=detached,
        stabilization_complete=detach_stabilization_complete,
        recontact_after_detach=recontact_after_detach,
    )
    run_label = str(label) if label else (PHASE1_TAG if (use_contact or bool(auto_detach)) else FIRST_RUN_TAG)
    is_phase1 = bool(use_contact or bool(auto_detach) or (label and "PHASE1" in str(label)))
    c_tot_target = c2_target + c3_target
    c3_frac_target = round(c3_target / c_tot_target, 4) if c_tot_target > 0 else 0.0

    return dict(
        label=run_label,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=name,
        arch=arch,
        box_um=[lx_um, ly_um, lz_um],
        cells_per_d=cells_per_d,
        grid=[nx, ny, nz],
        n_fields=n_fields,
        contact_mode=contact_mode,
        mu_contact=mu_c_val,
        contact_sweeps=int(contact_sweeps) if use_contact else 0,
        color_cutoff_extra_um=float(color_cutoff_extra) if int(n_fields) > 1 else 0.0,
        graph_colors_needed=colors_used,
        color_collision_free_init=color_collision_free,
        n_spheres=pack["n_spheres"],
        n_points=n_pts,
        points_per_sphere=m_per,
        phi0_box=pack["phi0"],
        porosity_init_lid=round(por0, 5),
        e_gpa=e_gpa,
        nu=nu,
        sigma_y_gpa=sigma_y_gpa,
        target_gpa=target_gpa,
        dt=dt,
        v_wall=v_wall,
        v_over_cp=round(vw_info["v_over_cp"], 5),
        v_over_cs=round(vw_info["v_over_cs"], 5),
        steps_load=steps_load_done,
        steps_hold=steps_hold_done,
        steps_unload=steps_unload_done,
        reached_target=reached_target,
        p_top_at_target_gpa=round(p_top_at_target, 5),
        p_bot_at_target_gpa=round(p_bot_at_target, 5),
        force_balance_rel_at_target=round(abs(p_top_at_target - p_bot_at_target) / max(p_top_at_target, 1e-12), 4) if reached_target else None,
        porosity_at_target=round(por_at_target, 5),
        max_p_top_frame_gpa=round(max_ptop_frame, 5),
        max_p_bot_frame_gpa=round(max_pbot_frame, 5),
        max_p_top_substep_gpa=round(max_ptop_s, 5),
        max_p_bot_substep_gpa=round(max_pbot_s, 5),
        max_p_top_load_gpa=round(max_ptop_frame, 5),
        max_p_bot_load_gpa=round(max_pbot_frame, 5),
        p_top_hold_end_gpa=round(p_top_hold, 5),
        p_bot_hold_end_gpa=round(p_bot_hold, 5),
        porosity_after_load=round(por_after_load, 5),
        contact_nodes_2_at_target=c2_target,
        contact_nodes_3p_at_target=c3_target,
        contact_nodes_3p_frac_at_target=c3_frac_target,
        contact_nodes_2_peak=c2_peak,
        contact_nodes_3p_peak=c3_peak,
        z_bed_p995_load_um=round(z_bed_p995_load_um, 4),
        z_bed_p995_unload_um=round(z_bed_p995_ul_um, 4),
        porosity_after_unload_bed=round(por_after_unload_bed, 5),
        springback_pct=round(springback_pct, 3),
        auto_detach=bool(auto_detach),
        detached=detached,
        detach_stabilization_complete=detach_stabilization_complete,
        detach_extra_steps_remaining=int(extra_steps_rem),
        detach_extra_frames_remaining=int(extra_frames_rem),
        recontact_after_detach=recontact_after_detach,
        recontact_event_count=int(recontact_event_count),
        max_recontact_substep_gpa=round(float(max_recontact_substep_gpa), 6),
        detach_step=detach_step,
        min_p_top_unload_gpa=round(min_ptop_ul, 6),
        p_top_unload_end_gpa=round(p_top_ul_end, 6),
        p_top_unload_end_max_sub_gpa=round(p_top_ul_max_sub_end, 6),
        p_bot_unload_end_gpa=round(p_bot_ul_end, 6),
        damp_load_dev_zeta=float(damp_load_dev),
        damp_unload_zeta=float(damp_unload),
        damp_dev_c_step=round(damp_dev_c, 8),
        damp_ul_c_step=round(damp_ul_c, 8),
        w_ext_load=round(w_ext_load, 8),
        ke_at_target=round(ke_at_target, 8),
        ke_max_load=round(ke_max_load, 8),
        ke_at_unload_end=round(ke_ul_end, 8),
        ke_over_wext_at_target=round(ke_at_target / max(w_ext_load, 1e-12), 6),
        ke_over_wext_unload_end=round(ke_ul_end / max(w_ext_load, 1e-12), 6),
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        aborted_nonfinite=aborted_nonfinite,
        verdict=verdict,
        vram_est=est,
        gpu_mem_after_alloc=mem_after_alloc,
        gpu_mem_end=mem_peak,
        run_s=round(run_s, 3),
        total_s=round(time.monotonic() - t_start, 3),
        steps_per_sec=round(tot_steps / max(run_s, 1e-6), 2),
        status=("PHASE1_PASS" if is_phase1 else "PHASE0B_PASS") if verdict["u4_real_load_verified"] else ("PHASE1_INCOMPLETE" if is_phase1 else "PHASE0B_INCOMPLETE"),
        trace=trace,
    )


def main(argv=None):
    p = argparse.ArgumentParser(description="3D MPM Stage 4 Phase 0/1 GPU Verification & Multi-Field Engine")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Pure-NumPy sanity check (0 GPU steps)")
    u8 = sub.add_parser("U8_UNIT", help="Run 3D U8 unilateral kernel check on Taichi")
    u8.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    u8.add_argument("--out", type=Path)

    u9 = sub.add_parser("U9_CONTACT_UNIT", help="Run 3D K-field unilateral + Coulomb contact unit check on Taichi")
    u9.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    u9.add_argument("--out", type=Path)

    sm = sub.add_parser("RUN_SMOKE", help="Run 3D unilateral MPM smoke & VRAM/throughput probe")
    sm.add_argument("--name", required=True)
    sm.add_argument("--lx", type=float, default=25.0)
    sm.add_argument("--ly", type=float, default=25.0)
    sm.add_argument("--lz", type=float, default=15.0)
    sm.add_argument("--cells", type=int, default=8)
    sm.add_argument("--e-gpa", type=float, default=1.53)
    sm.add_argument("--nu", type=float, default=0.49)
    sm.add_argument("--sigma-y", type=float, default=0.30)
    sm.add_argument("--load-steps", type=int, default=500)
    sm.add_argument("--unload-steps", type=int, default=200)
    sm.add_argument("--n-fields", type=int, default=1)
    sm.add_argument("--seed", type=int, default=101)
    sm.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    sm.add_argument("--gpu-mem", type=float, default=18.0)
    sm.add_argument("--out", type=Path)

    lu = sub.add_parser("RUN_LOAD_UNLOAD", help="Run real-load 3D compaction to target_gpa + hold + U4/U8 unload")
    lu.add_argument("--name", required=True)
    lu.add_argument("--lx", type=float, default=25.0)
    lu.add_argument("--ly", type=float, default=25.0)
    lu.add_argument("--lz", type=float, default=15.0)
    lu.add_argument("--cells", type=int, default=8)
    lu.add_argument("--e-gpa", type=float, default=1.53)
    lu.add_argument("--nu", type=float, default=0.49)
    lu.add_argument("--sigma-y", type=float, default=0.30)
    lu.add_argument("--target-gpa", type=float, default=0.30)
    lu.add_argument("--platen-mach", type=float, default=0.01)
    lu.add_argument("--max-v-over-cs", type=float, default=0.04)
    lu.add_argument("--substeps-per-frame", type=int, default=20)
    lu.add_argument("--max-load-steps", type=int, default=90000)
    lu.add_argument("--hold-steps", type=int, default=400)
    lu.add_argument("--unload-steps", type=int, default=4000)
    lu.add_argument("--trace-every-frames", type=int, default=15)
    lu.add_argument("--n-fields", type=int, default=1)
    lu.add_argument("--contact-mode", default="single", choices=("single", "multifield"))
    lu.add_argument("--mu-contact", type=float, default=0.0)
    lu.add_argument("--color-cutoff-extra", type=float, default=0.5)
    lu.add_argument("--contact-sweeps", type=int, default=8)
    lu.add_argument("--auto-detach", action="store_true", default=False)
    lu.add_argument("--max-unload-steps", type=int, default=16000)
    lu.add_argument("--detach-threshold", type=float, default=1e-4)
    lu.add_argument("--detach-frames", type=int, default=20)
    lu.add_argument("--detach-extra-steps", type=int, default=500)
    lu.add_argument("--damp-load-dev", type=float, default=0.0)
    lu.add_argument("--damp-unload", type=float, default=0.0)
    lu.add_argument("--label", default=None)
    lu.add_argument("--seed", type=int, default=101)
    lu.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    lu.add_argument("--gpu-mem", type=float, default=18.0)
    lu.add_argument("--out", type=Path)

    args = p.parse_args(argv)
    if args.cmd == "CHECK_ONLY":
        pk = generate_loose_3d_sphere_packing(25.0, 25.0, 15.0, 1.0, target_phi=0.45, seed=101)
        est8 = estimate_vram_bytes(200, 200, 126, pk["n_spheres"] * 256, n_fields=1)
        est8k = estimate_vram_bytes(200, 200, 130, pk["n_spheres"] * 256, n_fields=8, has_grad=True)
        est12 = estimate_vram_bytes(300, 300, 186, pk["n_spheres"] * 864, n_fields=1)
        print(json.dumps(dict(
            label=LABEL, status="CHECK_ONLY_PASS", n_spheres=pk["n_spheres"],
            phi0=round(pk["phi0"], 4), max_overlap=pk["max_overlap"],
            est_25x25x15_8c=est8, est_25x25x15_8c_k8_contact=est8k, est_25x25x15_12c=est12, gpu_steps=0,
        ), indent=2))
        return 0
    if args.cmd == "U8_UNIT":
        res = run_taichi_u8_3d_unit(arch=args.arch)
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if res["status"] == "U8_3D_UNIT_PASS" else 1
    if args.cmd == "U9_CONTACT_UNIT":
        res = run_taichi_u9_contact_unit(arch=args.arch)
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if res["status"] == "U9_3D_CONTACT_PASS" else 1
    if args.cmd == "RUN_SMOKE":
        res = run_taichi_3d_smoke(
            name=args.name, lx_um=args.lx, ly_um=args.ly, lz_um=args.lz,
            cells_per_d=args.cells, e_gpa=args.e_gpa, nu=args.nu, sigma_y_gpa=args.sigma_y,
            n_load_steps=args.load_steps, n_unload_steps=args.unload_steps,
            n_fields=args.n_fields, seed=args.seed, arch=args.arch, gpu_mem_gb=args.gpu_mem,
        )
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if res["status"] == "COMPLETE" and res["u4_pass"] else 1
    if args.cmd == "RUN_LOAD_UNLOAD":
        res = run_taichi_3d_load_unload(
            name=args.name, lx_um=args.lx, ly_um=args.ly, lz_um=args.lz,
            cells_per_d=args.cells, e_gpa=args.e_gpa, nu=args.nu, sigma_y_gpa=args.sigma_y,
            target_gpa=args.target_gpa, platen_mach=args.platen_mach, max_v_over_cs=args.max_v_over_cs,
            substeps_per_frame=args.substeps_per_frame, max_load_steps=args.max_load_steps,
            hold_steps=args.hold_steps, unload_steps=args.unload_steps,
            trace_every_frames=args.trace_every_frames, n_fields=args.n_fields,
            contact_mode=args.contact_mode, mu_contact=args.mu_contact,
            color_cutoff_extra=args.color_cutoff_extra, contact_sweeps=args.contact_sweeps,
            auto_detach=args.auto_detach, max_unload_steps=args.max_unload_steps,
            detach_threshold_gpa=args.detach_threshold, detach_frames=args.detach_frames,
            detach_extra_steps=args.detach_extra_steps,
            damp_load_dev=args.damp_load_dev, damp_unload=args.damp_unload,
            label=args.label,
            seed=args.seed, arch=args.arch, gpu_mem_gb=args.gpu_mem,
        )
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        summary = {k: v for k, v in res.items() if k != "trace"}
        summary["n_trace_points"] = len(res["trace"])
        print(json.dumps(summary, indent=2))
        return 0 if res["verdict"]["u4_real_load_verified"] else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
