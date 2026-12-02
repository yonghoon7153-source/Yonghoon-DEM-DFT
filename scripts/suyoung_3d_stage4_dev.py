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


def evaluate_real_load_u4_verdict(
    reached_target,
    max_p_top_load_gpa,
    target_gpa,
    u4_neg_top_steps,
    nonfinite_count,
    min_p_top_unload_gpa,
):
    """Non-vacuous Phase 0B U4/U8 verdict: rejects zero-load runs, negative unload steps, or NaN/Inf."""
    real_load = bool(reached_target) and float(max_p_top_load_gpa) >= float(target_gpa)
    u4_clean = int(u4_neg_top_steps) == 0 and float(min_p_top_unload_gpa) >= -1e-6
    finite_ok = int(nonfinite_count) == 0
    return dict(
        real_load_reached=real_load,
        u4_unload_clean=u4_clean,
        finite_ok=finite_ok,
        u4_real_load_verified=bool(real_load and u4_clean and finite_ok),
    )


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


def estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=1, fp_bytes=4):
    """Analytical lower-bound VRAM estimate (bytes) for 3D MLS-MPM fields (f32 default).

    Per particle: x(3), v(3), C(9), F(9), pvol(1), field_id(1 int) => 26 scalars.
    Per grid node per field: grid_v(3), grid_m(1) => 4 scalars.
    """
    pts_bytes = int(n_pts) * 26 * int(fp_bytes)
    grid_bytes = int(n_fields) * int(nx) * int(ny) * int(nz) * 4 * int(fp_bytes)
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
            base = ti.cast(Xp - 0.5, ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]

            Fp = (ti.Matrix.identity(ti.f32, 3) + dt * C[p]) @ F[p]
            U, sig, V = ti.svd(Fp)
            # Clamp singular values for numerical safety + Hencky J2 plastic return
            eps = ti.Vector([
                ti.log(ti.max(sig[0, 0], 1e-4)),
                ti.log(ti.max(sig[1, 1], 1e-4)),
                ti.log(ti.max(sig[2, 2], 1e-4)),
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
                ii = (base[0] + i) % nx
                jj = (base[1] + j) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (pvol * v[p] + affine @ dpos))
                ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * pvol)

        # Grid update + STRICT UNILATERAL U8 floor & top lid
        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > 0.0:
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

        # G2P
        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(Xp - 0.5, ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            new_v = ti.Vector([0.0, 0.0, 0.0])
            new_C = ti.Matrix.zero(ti.f32, 3, 3)
            fp_id = fid[p]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i) % nx
                jj = (base[1] + j) % ny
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
    seed=101,
    arch="cuda",
    gpu_mem_gb=18.0,
):
    """Real-load 3D unilateral MLS-MPM compaction to target_gpa + hold + U4/U8 unload."""
    import taichi as ti

    t_start = time.monotonic()
    nx = int(round(lx_um * cells_per_d))
    ny = int(round(ly_um * cells_per_d))
    dx = 1.0 / float(nx)
    inv_dx = float(nx)

    pack = generate_loose_3d_sphere_packing(lx_um, ly_um, lz_um, d_se_um=1.0, target_phi=0.45, seed=seed)
    colors = None
    colors_used = 1
    if n_fields > 1:
        c_raw, colors_used, _ = color_spheres_k(pack["centers_um"], pack["radii_um"], lx_um, ly_um, cutoff_extra=0.3)
        colors = (c_raw % int(n_fields)).astype(np.int32)

    pts_box, pvol, fids, m_per = seed_3d_spheres_points(
        pack["centers_um"], pack["radii_um"], lx_um, ly_um, lz_um, cells_per_d,
        ppc_axis=2, colors=colors, z_floor_pad_dx=1.5,
    )
    n_pts = len(pts_box)
    z_max_init = float(np.max(pts_box[:, 2]))
    z_lid_init = z_max_init + 0.5 * dx
    nz = max(int(round(lz_um * cells_per_d)) + 10, int(math.ceil(z_lid_init / dx)) + 10)

    est = estimate_vram_bytes(nx, ny, nz, n_pts, n_fields=n_fields, fp_bytes=4)
    cfl = compute_cfl_dt_3d(e_gpa, nu, dx, rho=1.0, cfl=0.20)
    dt = float(cfl["dt"])
    mu_val = float(cfl["mu"])
    la_val = float(cfl["lam"])
    y_val = float(sigma_y_gpa)
    vw_info = compute_quasistatic_v_wall(cfl["c_p"], cfl["c_s"], platen_mach=platen_mach, max_v_over_cs=max_v_over_cs)
    v_wall = float(vw_info["v_wall"])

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
    top_imp = ti.field(dtype=ti.f32, shape=())
    bot_imp = ti.field(dtype=ti.f32, shape=())
    nonfin_cnt = ti.field(dtype=ti.i32, shape=())
    frame_ptop_sum = ti.field(dtype=ti.f32, shape=())
    frame_pbot_sum = ti.field(dtype=ti.f32, shape=())
    max_ptop_sub = ti.field(dtype=ti.f32, shape=())
    max_pbot_sub = ti.field(dtype=ti.f32, shape=())
    min_ptop_ul_sub = ti.field(dtype=ti.f32, shape=())
    u4_neg_sub = ti.field(dtype=ti.i32, shape=())

    x.from_numpy(pts_box)
    v.fill(0.0)
    C.fill(0.0)
    fid.from_numpy(fids)
    max_ptop_sub[None] = 0.0
    max_pbot_sub[None] = 0.0
    min_ptop_ul_sub[None] = 1e9
    u4_neg_sub[None] = 0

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
        top_imp[None] = 0.0
        bot_imp[None] = 0.0

        for p in range(n_pts):
            Xp = x[p] * inv_dx
            base = ti.cast(Xp - 0.5, ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]

            Fp = (ti.Matrix.identity(ti.f32, 3) + dt * C[p]) @ F[p]
            U, sig, V = ti.svd(Fp)
            eps = ti.Vector([
                ti.log(ti.max(sig[0, 0], 1e-4)),
                ti.log(ti.max(sig[1, 1], 1e-4)),
                ti.log(ti.max(sig[2, 2], 1e-4)),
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
                ii = (base[0] + i) % nx
                jj = (base[1] + j) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                ti.atomic_add(grid_v[fp_id, ii, jj, kk], weight * (pvol * v[p] + affine @ dpos))
                ti.atomic_add(grid_m[fp_id, ii, jj, kk], weight * pvol)

        for f, i, j, k in grid_m:
            m = grid_m[f, i, j, k]
            if m > 0.0:
                gv = grid_v[f, i, j, k] / m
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
            base = ti.cast(Xp - 0.5, ti.i32)
            fx = Xp - ti.cast(base, ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            new_v = ti.Vector([0.0, 0.0, 0.0])
            new_C = ti.Matrix.zero(ti.f32, 3, 3)
            fp_id = fid[p]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                offset = ti.Vector([i, j, k])
                dpos = (ti.cast(offset, ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                ii = (base[0] + i) % nx
                jj = (base[1] + j) % ny
                kk = ti.max(0, ti.min(nz - 1, base[2] + k))
                g_v = grid_v[fp_id, ii, jj, kk]
                new_v += weight * g_v
                new_C += 4.0 * inv_dx * inv_dx * weight * g_v.outer_product(dpos)
            v[p] = new_v
            C[p] = new_C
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

    for fr in range(1, max_load_frames + 1):
        frame_ptop_sum[None] = 0.0
        frame_pbot_sum[None] = 0.0
        for _ in range(sub_n):
            z_lid = max(3.0 * dx, z_lid - v_wall * dt)
            substep_and_tally(z_lid, -v_wall, 0)
            steps_load_done += 1
        p_top_fr = float(frame_ptop_sum[None]) / sub_n
        p_bot_fr = float(frame_pbot_sum[None]) / sub_n
        por_fr = 1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx))
        if fr == 1 or fr % int(trace_every_frames) == 0:
            trace.append(dict(
                phase="load", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(p_top_fr, 5), p_bot_gpa=round(p_bot_fr, 5),
            ))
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
            trace.append(dict(
                phase="load_target", step=steps_load_done, z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(p_top_fr, 5), p_bot_gpa=round(p_bot_fr, 5),
            ))
            break

    z_after_load = z_lid
    por_after_load = 1.0 - solid_vol_box / (box_area * max(z_after_load - dx, dx))

    # Hold phase (v_plate = 0)
    hold_frames = max(1, int(math.ceil(hold_steps / sub_n)))
    p_top_hold = 0.0
    p_bot_hold = 0.0
    steps_hold_done = 0
    for fr in range(1, hold_frames + 1):
        frame_ptop_sum[None] = 0.0
        frame_pbot_sum[None] = 0.0
        for _ in range(sub_n):
            substep_and_tally(z_lid, 0.0, 2)
            steps_hold_done += 1
        p_top_hold = float(frame_ptop_sum[None]) / sub_n
        p_bot_hold = float(frame_pbot_sum[None]) / sub_n
    z_np_load = x.to_numpy()[:, 2]
    z_bed_p995_load_um = float(np.percentile(z_np_load, 99.5) - dx) * lx_um

    # Unilateral U4/U8 Unloading phase
    ul_frames = max(1, int(math.ceil(unload_steps / sub_n)))
    steps_unload_done = 0
    p_top_ul_end = 0.0
    p_bot_ul_end = 0.0
    for fr in range(1, ul_frames + 1):
        frame_ptop_sum[None] = 0.0
        frame_pbot_sum[None] = 0.0
        for _ in range(sub_n):
            z_lid = min(z_lid_init + 3.0 * dx, z_lid + v_wall * dt)
            substep_and_tally(z_lid, +v_wall, 1)
            steps_unload_done += 1
        p_top_ul_end = float(frame_ptop_sum[None]) / sub_n
        p_bot_ul_end = float(frame_pbot_sum[None]) / sub_n
        if fr == 1 or fr % int(trace_every_frames) == 0 or fr == ul_frames:
            trace.append(dict(
                phase="unload", step=steps_load_done + steps_hold_done + steps_unload_done,
                z_lid_um=round((z_lid - dx) * lx_um, 4),
                porosity=round(1.0 - solid_vol_box / (box_area * max(z_lid - dx, dx)), 5),
                p_top_gpa=round(p_top_ul_end, 5), p_bot_gpa=round(p_bot_ul_end, 5),
            ))

    ti.sync()
    z_np_ul = x.to_numpy()[:, 2]
    z_bed_p995_ul_um = float(np.percentile(z_np_ul, 99.5) - dx) * lx_um
    por_after_unload_bed = 1.0 - solid_vol_box / (box_area * max(z_bed_p995_ul_um / lx_um, dx))
    springback_pct = ((z_bed_p995_ul_um - z_bed_p995_load_um) / max(z_bed_p995_load_um, 1e-6)) * 100.0

    run_s = time.monotonic() - t_run
    mem_peak = query_gpu_mem_mb()
    tot_steps = steps_load_done + steps_hold_done + steps_unload_done
    max_ptop = float(max_ptop_sub[None])
    max_pbot = float(max_pbot_sub[None])
    min_ptop_ul = float(min_ptop_ul_sub[None])
    if min_ptop_ul > 1e8:
        min_ptop_ul = 0.0
    u4_neg = int(u4_neg_sub[None])
    nonfin = int(nonfin_cnt[None])

    verdict = evaluate_real_load_u4_verdict(
        reached_target=reached_target,
        max_p_top_load_gpa=max_ptop,
        target_gpa=target_gpa,
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        min_p_top_unload_gpa=min_ptop_ul,
    )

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
        max_p_top_load_gpa=round(max_ptop, 5),
        max_p_bot_load_gpa=round(max_pbot, 5),
        p_top_hold_end_gpa=round(p_top_hold, 5),
        p_bot_hold_end_gpa=round(p_bot_hold, 5),
        porosity_after_load=round(por_after_load, 5),
        z_bed_p995_load_um=round(z_bed_p995_load_um, 4),
        z_bed_p995_unload_um=round(z_bed_p995_ul_um, 4),
        porosity_after_unload_bed=round(por_after_unload_bed, 5),
        springback_pct=round(springback_pct, 3),
        min_p_top_unload_gpa=round(min_ptop_ul, 6),
        p_top_unload_end_gpa=round(p_top_ul_end, 6),
        p_bot_unload_end_gpa=round(p_bot_ul_end, 6),
        u4_neg_top_steps=u4_neg,
        nonfinite_count=nonfin,
        verdict=verdict,
        vram_est=est,
        gpu_mem_after_alloc=mem_after_alloc,
        gpu_mem_end=mem_peak,
        run_s=round(run_s, 3),
        total_s=round(time.monotonic() - t_start, 3),
        steps_per_sec=round(tot_steps / max(run_s, 1e-6), 2),
        status="PHASE0B_PASS" if verdict["u4_real_load_verified"] else "PHASE0B_INCOMPLETE",
        trace=trace,
    )


def main(argv=None):
    p = argparse.ArgumentParser(description="3D MPM Stage 4 Phase 0 GPU Verification & VRAM Profiler")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Pure-NumPy sanity check (0 GPU steps)")
    u8 = sub.add_parser("U8_UNIT", help="Run 3D U8 unilateral kernel check on Taichi")
    u8.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    u8.add_argument("--out", type=Path)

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
    lu.add_argument("--seed", type=int, default=101)
    lu.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    lu.add_argument("--gpu-mem", type=float, default=18.0)
    lu.add_argument("--out", type=Path)

    args = p.parse_args(argv)
    if args.cmd == "CHECK_ONLY":
        pk = generate_loose_3d_sphere_packing(25.0, 25.0, 15.0, 1.0, target_phi=0.45, seed=101)
        est8 = estimate_vram_bytes(200, 200, 126, pk["n_spheres"] * 256, n_fields=1)
        est12 = estimate_vram_bytes(300, 300, 186, pk["n_spheres"] * 864, n_fields=1)
        print(json.dumps(dict(
            label=LABEL, status="CHECK_ONLY_PASS", n_spheres=pk["n_spheres"],
            phi0=round(pk["phi0"], 4), max_overlap=pk["max_overlap"],
            est_25x25x15_8c=est8, est_25x25x15_12c=est12, gpu_steps=0,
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
            seed=args.seed, arch=args.arch, gpu_mem_gb=args.gpu_mem,
        )
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        summary = {k: v for k, v in res.items() if k != "trace"}
        summary["n_trace_points"] = len(res["trace"])
        print(json.dumps(summary, indent=2))
        return 0 if res["status"] == "PHASE0B_PASS" else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
