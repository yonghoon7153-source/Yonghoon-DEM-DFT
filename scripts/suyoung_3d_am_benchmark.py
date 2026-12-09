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
  - Voxelized 3D AM-SE contact area fraction (diagnostic-only A_real/A_AM, excluded from
    SELECT_3WAY and grid/shift GO/HOLD gating), eps_voxel, eps(z), and 3D through-plane SE
    continuum tortuosity tau2_bulk via finite-volume Jacobi-CG.
"""
import argparse
from decimal import Decimal, ROUND_HALF_EVEN
import hashlib
import json
import math
from pathlib import Path
import re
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


def _resolve_benchmark_densities(dens_gen=None):
    """Resolve (rho_am_gcc, rho_se_gcc, rho_am_rel, dens_record_or_None).

    A-1/A-2/A-3 contract:
      - dens_gen is None -> legacy local constants (4.77, 1.87), bit-identical, no record keys.
      - dens_gen provided -> read strictly from canonical scripts/additives.py via dens_record().
    """
    if dens_gen is None:
        return RHO_AM_GCC, RHO_SE_GCC, RHO_AM_REL, None
    import additives  # noqa: E402
    rec = additives.dens_record(dens_gen)
    rho_am = float(rec["dens_g_cm3"]["AM"])
    rho_se = float(rec["dens_g_cm3"]["SE"])
    return rho_am, rho_se, (rho_am / rho_se), rec

# Canonical step3_sigma.py voxel phase IDs (R1-03 contract: NEVER use SE=1!)
SID_VOID = 0
SID_AM_S = 1
SID_AM_P = 2
SID_SE = 6

# Route (ii) wall-BC fix (first author 12-09 · agy W1E-HOLD-P1-01 / P1-02 = ledger W1EH-P101 / W1EH-P102).
# New arguments, default 'legacy' = the Wave 1C/1D/1E kernel unchanged.  A run with either fix on is a NEW code
# generation (BC_FIX_GENERATION in its receipt) and is never mixed with Wave 1C/1D/1E numbers.
#   floor_bc 'k_floor': the floor BC fixes the integer grid planes k <= k_floor with k_floor = z_floor_base_cells + sz
#                       computed on the host (no float32 product in the kernel predicate), so the fixed plane IS the
#                       nominal floor z_floor_box = k_floor * dx used by the voxel window, the porosity denominator and
#                       the z_bed / AM-height reports.  Only an integer sz is accepted (z alignment is out of scope).
#   lid_bc 'linear':    the lid BC acts on grid node k with the covered fraction of its cell [(k - 1/2) dx, (k + 1/2) dx]
#                       above the lid, c_k = clamp(k + 1/2 - z_lid / dx, 0, 1) (c_k = 1 is the legacy clamp), so the
#                       number of clamped layers changes continuously instead of by one whole layer at each plane.
#   lid (a′) ramp       (first author 12-09 "다 권고대로" = compare a wider / smoother lid ramp on the small CPU bed
#                       before (b)) — a sub-option of lid_bc 'linear': lid_ramp_cells W (ramp width in cells, centred on
#                       the lid) and lid_ramp_shape 'linear' | 'smoothstep':
#                         t_k = clamp((k + W/2 - z_lid / dx) / W, 0, 1),  c_k = t_k  or  t_k^2 (3 - 2 t_k).
#                       W = 1 linear is the (a) weight.  Default lid_ramp_cells=None = the (a) kernel and its receipts
#                       unchanged; the ramp adds the receipt / npz keys lid_ramp_cells, lid_ramp_shape only when on.
FLOOR_BC_MODES = ("legacy", "k_floor")
LID_BC_MODES = ("legacy", "linear")
LID_RAMP_SHAPES = ("linear", "smoothstep")
LID_RAMP_CELLS_MAX = 8.0
BC_FIX_GENERATION = "w1f_route_ii_bc_v1"
BC_FIX_GENERATION_V2 = "w1f_route_ii_bc_v2"
LID_CONTROL_MODES = ("constant_v_fixed_hold", "two_stage_servo")
LID_SLOW_TRIGGER_FRAC_DEFAULT = 0.75
LID_SLOW_FACTOR_DEFAULT = 0.25
LID_SERVO_KP_DEFAULT = 0.5


# ---------------------------------------------------------------------------
# 1. Pure-NumPy Host Helpers (100% unit-testable on CPU without Taichi)
# ---------------------------------------------------------------------------

def compute_z_floor_base_cells(lx_um, cells_per_d_se, z_floor_base_um=0.50):
    """Exact nominal integer base floor plane cells matching prepare_shifted_3way_initial_state."""
    nx = int(round(float(lx_um) * int(cells_per_d_se)))
    dx_um = float(lx_um) / float(nx)
    return max(2, int(round(float(z_floor_base_um) / dx_um)))


def validate_bc_modes(
    floor_bc="legacy",
    lid_bc="legacy",
    grid_origin_shift_dx=0.0,
    *,
    cells_per_d_se=None,
    lx_um=None,
    z_floor_base_cells=None,
    z_floor_base_um=0.50,
):
    """Fail-closed check of the route (ii) wall-BC arguments, before any packing or Taichi work.

    floor_bc='k_floor' refuses a non-integer z origin shift and (when grid info is supplied) refuses
    k_floor = z_floor_base_cells + sz < 2 before packing or Taichi import (W1E-RII-P2-01 / W1F-LRP-P2-02).
    """
    if floor_bc not in FLOOR_BC_MODES:
        raise ValueError(f"floor_bc must be one of {FLOOR_BC_MODES}, got {floor_bc!r}")
    if lid_bc not in LID_BC_MODES:
        raise ValueError(f"lid_bc must be one of {LID_BC_MODES}, got {lid_bc!r}")
    sz = parse_grid_origin_shift_dx(grid_origin_shift_dx)[2]
    if floor_bc == "k_floor":
        if sz != math.floor(sz):
            raise ValueError(
                f"floor_bc='k_floor' accepts only an integer z origin shift (got sz={sz!r} dx): a sub-cell floor is not "
                "implemented, z alignment is out of scope (route (ii), W1EH-P101)"
            )
        if z_floor_base_cells is not None:
            resolve_k_floor(int(z_floor_base_cells), sz)
        elif cells_per_d_se is not None and lx_um is not None:
            z_base = compute_z_floor_base_cells(lx_um, cells_per_d_se, z_floor_base_um=z_floor_base_um)
            resolve_k_floor(z_base, sz)
    return floor_bc, lid_bc


def resolve_k_floor(z_floor_base_cells, sz):
    """Integer floor plane fixed by floor_bc='k_floor': k_floor = z_floor_base_cells + sz (sz must be integral, >= 2)."""
    s = float(sz)
    if (not math.isfinite(s)) or s != math.floor(s):
        raise ValueError(f"k_floor needs an integer z shift, got sz={sz!r}")
    k = int(z_floor_base_cells) + int(s)
    if k < 2:
        raise ValueError(f"k_floor={k} < 2: the floor would leave less than 2 grid planes below the bed")
    return k


def lid_cover_fraction(k, z_lid, dx):
    """Covered fraction of grid node k's cell [(k - 1/2) dx, (k + 1/2) dx] that lies at or above the lid z_lid.

    Reference for the lid_bc='linear' kernel (the kernel evaluates k + 0.5 - z_lid * nx in float32).
    """
    return min(max((float(k) + 0.5) - float(z_lid) / float(dx), 0.0), 1.0)


def validate_lid_ramp(lid_bc="legacy", lid_ramp_cells=None, lid_ramp_shape="linear"):
    """Fail-closed check of the lid (a′) ramp arguments, before any packing or Taichi work.

    The ramp is a sub-option of lid_bc='linear' only.  A ramp argument that would be ignored (ramp width with the legacy
    lid, a shape without a width) is refused, not silently dropped.  Returns (width or None, shape).
    """
    if lid_ramp_shape not in LID_RAMP_SHAPES:
        raise ValueError(f"lid_ramp_shape must be one of {LID_RAMP_SHAPES}, got {lid_ramp_shape!r}")
    if lid_ramp_cells is None:
        if lid_ramp_shape != "linear":
            raise ValueError(f"lid_ramp_shape={lid_ramp_shape!r} needs lid_ramp_cells (the ramp width in cells)")
        return None, "linear"
    if lid_bc != "linear":
        raise ValueError(f"lid_ramp_cells needs lid_bc='linear' (the (a) lid), got lid_bc={lid_bc!r}")
    if isinstance(lid_ramp_cells, bool) or not isinstance(lid_ramp_cells, (int, float, np.integer, np.floating)):
        raise ValueError(f"lid_ramp_cells must be a number of cells, got {lid_ramp_cells!r}")
    w = float(lid_ramp_cells)
    if (not math.isfinite(w)) or w <= 0.0 or w > LID_RAMP_CELLS_MAX:
        raise ValueError(f"lid_ramp_cells must be finite and in (0, {LID_RAMP_CELLS_MAX:g}] cells, got {lid_ramp_cells!r}")
    return w, lid_ramp_shape


def lid_ramp_fraction(k, z_lid, dx, w=1.0, shape="linear"):
    """Lid (a′) weight of grid node k: t = clamp((k + w/2 - z_lid/dx) / w, 0, 1), c = t or t^2 (3 - 2 t).

    Reference for the lid ramp kernel (float32 there).  w = 1 linear equals lid_cover_fraction (the (a) weight).
    """
    w = float(w)
    if (not math.isfinite(w)) or w <= 0.0:
        raise ValueError(f"ramp width must be finite and > 0, got {w!r}")
    if shape not in LID_RAMP_SHAPES:
        raise ValueError(f"shape must be one of {LID_RAMP_SHAPES}, got {shape!r}")
    t = min(max((float(k) + 0.5 * w - float(z_lid) / float(dx)) / w, 0.0), 1.0)
    return t if shape == "linear" else t * t * (3.0 - 2.0 * t)


def validate_lid_control(
    lid_control="constant_v_fixed_hold",
    lid_slow_trigger_frac=LID_SLOW_TRIGGER_FRAC_DEFAULT,
    lid_slow_factor=LID_SLOW_FACTOR_DEFAULT,
    lid_servo_kp=LID_SERVO_KP_DEFAULT,
):
    """Fail-closed validation of Wave 1F v2 lid (b) temporal control arguments (prereg v2 §1-2)."""
    if lid_control not in LID_CONTROL_MODES:
        raise ValueError(f"lid_control must be one of {LID_CONTROL_MODES}, got {lid_control!r}")
    for nm, val in (
        ("lid_slow_trigger_frac", lid_slow_trigger_frac),
        ("lid_slow_factor", lid_slow_factor),
        ("lid_servo_kp", lid_servo_kp),
    ):
        if isinstance(val, bool) or not isinstance(val, (int, float, np.integer, np.floating)):
            raise ValueError(f"{nm} must be a finite number, got {val!r}")
        if not math.isfinite(float(val)):
            raise ValueError(f"{nm} must be finite, got {val!r}")
    trig = float(lid_slow_trigger_frac)
    fac = float(lid_slow_factor)
    kp = float(lid_servo_kp)
    if lid_control == "constant_v_fixed_hold":
        if (
            trig != LID_SLOW_TRIGGER_FRAC_DEFAULT
            or fac != LID_SLOW_FACTOR_DEFAULT
            or kp != LID_SERVO_KP_DEFAULT
        ):
            raise ValueError(
                "non-default lid_slow_trigger_frac/lid_slow_factor/lid_servo_kp require lid_control='two_stage_servo'"
            )
        return lid_control, trig, fac, kp
    if not (0.0 < trig < 1.0):
        raise ValueError(f"lid_slow_trigger_frac must be in (0, 1), got {trig!r}")
    if not (0.0 < fac <= 1.0):
        raise ValueError(f"lid_slow_factor must be in (0, 1], got {fac!r}")
    if not (0.0 <= kp <= 5.0):
        raise ValueError(f"lid_servo_kp must be in [0, 5], got {kp!r}")
    return lid_control, trig, fac, kp


def compute_two_stage_servo_velocity(p_top_prev, target_gpa, v_slow, lid_servo_kp=LID_SERVO_KP_DEFAULT):
    """Deterministic host-side proportional servo lid velocity for Wave 1F v2 Stage 3 hold (prereg v2 §1-2.3).

    Negative velocity moves the lid downward (compressing to raise pressure when p_top_prev < target_gpa);
    positive velocity moves the lid upward (relieving pressure when p_top_prev > target_gpa).
    Strictly clipped to [-v_slow, +v_slow] and linearly proportional to v_slow for QS invariance.
    """
    tg = float(target_gpa)
    if tg <= 0.0:
        raise ValueError(f"target_gpa must be > 0, got {target_gpa!r}")
    vs = float(v_slow)
    err = (tg - float(p_top_prev)) / tg
    v_cmd = -float(lid_servo_kp) * err * vs
    return float(max(-vs, min(vs, v_cmd)))


def make_bc_fix_meta(
    floor_bc,
    lid_bc,
    k_floor_pin,
    dx,
    lid_ramp_cells=None,
    lid_ramp_shape="linear",
    *,
    lid_control="constant_v_fixed_hold",
    lid_slow_trigger_frac=LID_SLOW_TRIGGER_FRAC_DEFAULT,
    lid_slow_factor=LID_SLOW_FACTOR_DEFAULT,
    lid_servo_kp=LID_SERVO_KP_DEFAULT,
):
    """Receipt / npz keys of the route (ii) wall-BC fix — None when no fix is on (legacy receipts stay byte-identical).

    When lid_control=='constant_v_fixed_hold', produces exact v1 keys (bc_fix_generation='w1f_route_ii_bc_v1').
    When lid_control=='two_stage_servo', produces v2 keys (bc_fix_generation='w1f_route_ii_bc_v2') synced 1:1 with .npz.
    """
    floor_k_on = (floor_bc == "k_floor")
    servo_on = (lid_control == "two_stage_servo")
    if not (floor_k_on or lid_bc == "linear" or servo_on):
        return None
    meta = dict(
        bc_fix_generation=(BC_FIX_GENERATION_V2 if servo_on else BC_FIX_GENERATION),
        floor_bc=floor_bc,
        lid_bc=lid_bc,
        floor_plane_k=(int(k_floor_pin) if floor_k_on else None),
        floor_plane_box=(round(float(k_floor_pin) * dx, 6) if floor_k_on else None),
    )
    if lid_ramp_cells is not None:
        meta["lid_ramp_cells"] = float(lid_ramp_cells)
        meta["lid_ramp_shape"] = str(lid_ramp_shape)
    if servo_on:
        meta["lid_control"] = str(lid_control)
        meta["lid_slow_trigger_frac"] = float(lid_slow_trigger_frac)
        meta["lid_slow_factor"] = float(lid_slow_factor)
        meta["lid_servo_kp"] = float(lid_servo_kp)
    return meta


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
    dens_gen=None,
):
    """Deterministic zero-overlap 3D composite packing (AM first, then SE) with periodic x, y.

    Returns exact same particle set for Models 1, 2, and 3 (verified by pack_sha256 & Z0 == 0).
    """
    rho_am_gcc, rho_se_gcc, rho_am_rel, drec = _resolve_benchmark_densities(dens_gen)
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
    m_am_tot = v_am_tot * rho_am_gcc
    m_se_tgt = m_am_tot * (1.0 - float(am_wt_frac)) / float(am_wt_frac)
    v_se_tgt = m_se_tgt / rho_se_gcc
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
    if n_se != n_se_target:
        raise RuntimeError(
            f"Placed only {n_se}/{n_se_target} SE spheres in {lx}x{ly}x{lz} um "
            f"(dens_gen={dens_gen!r}, am_wt_frac={am_wt_frac})"
        )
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
    am_wt_actual = (v_am_tot * rho_am_gcc) / (v_am_tot * rho_am_gcc + v_se_tot * rho_se_gcc)
    h = hashlib.sha256(all_c.tobytes() + all_r.tobytes()).hexdigest()

    out = dict(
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
    if drec is not None:
        out["dens_gen"] = drec["dens_gen"]
        out["dens_g_cm3"] = drec["dens_g_cm3"]
        out["dens_carried_from_gen1"] = drec["dens_carried_from_gen1"]
        out["rho_am_rel"] = float(rho_am_rel)
        out["se_vol_frac_target"] = round(v_se_tgt / (v_am_tot + v_se_tgt), 6)
        out["se_vol_frac_realized"] = round(v_se_tot / (v_am_tot + v_se_tot), 6)
    return out


def rigid_am_se_node_contact_numpy(
    m_node, v_node, x_node, m_am, I_am, x_am, v_am, w_am, r_am, mu_c, dt, beta_pos=0.15
):
    """Exact pure-NumPy reference for A'-0 rigid-AM <-> MPM-SE nodal unilateral + Coulomb contact.

    Returns (v_node_new, v_am_new, w_am_new, J_vec, active_bool).
    Boundary condition (dist <= r_am and dist > 1e-10) matches the Taichi GPU kernel identically.
    Conserves total linear & angular momentum identically; guarantees Delta KE <= 0 when beta_pos=0.
    """
    dvec = np.asarray(x_node, dtype=np.float64) - np.asarray(x_am, dtype=np.float64)
    dist = float(np.linalg.norm(dvec))
    if dist > float(r_am) or dist <= 1e-10:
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


def hard_am_am_pair_contact_numpy(
    x_a, v_a, w_a, r_a, m_a, I_a,
    x_b, v_b, w_b, r_b, m_b, I_b,
    mu_c, dt, beta_pos=0.25,
):
    """Exact pure-NumPy reference for Model 1 (hard_rigid) AM-AM unilateral + Coulomb pair impulse (R1-06).

    Applies equal-and-opposite impulses at the SHARED physical contact point along the center line:
      x_c = x_a + (alpha * dist) * n_ab = x_b - ((1 - alpha) * dist) * n_ab,  alpha = r_a / (r_a + r_b).
    Because ra_c - rb_c == x_b - x_a identically, total linear AND angular momentum are conserved
    to machine precision even for penetrated sliding (dist < r_a + r_b).
    Mirrors the Taichi GPU hard_rigid AM-AM loop operation-for-operation.
    """
    xa = np.asarray(x_a, dtype=np.float64)
    xb = np.asarray(x_b, dtype=np.float64)
    va = np.asarray(v_a, dtype=np.float64).copy()
    vb = np.asarray(v_b, dtype=np.float64).copy()
    wa = np.asarray(w_a, dtype=np.float64).copy()
    wb = np.asarray(w_b, dtype=np.float64).copy()
    dvec = xb - xa
    dist = float(np.linalg.norm(dvec))
    ra, rb = float(r_a), float(r_b)
    rsum = ra + rb
    if dist >= rsum or dist <= 1e-12:
        return va, wa, vb, wb, np.zeros(3), False
    n_ab = dvec / dist
    pen = rsum - dist
    inv_ma, inv_mb = 1.0 / float(m_a), 1.0 / float(m_b)
    inv_Ia, inv_Ib = 1.0 / float(I_a), 1.0 / float(I_b)
    w_tot = inv_ma + inv_mb
    alpha = ra / rsum
    la_c = alpha * dist
    lb_c = (1.0 - alpha) * dist
    ra_c = la_c * n_ab
    rb_c = -lb_c * n_ab
    va_c = va + np.cross(wa, ra_c)
    vb_c = vb + np.cross(wb, rb_c)
    v_rel = va_c - vb_c
    v_n = float(np.dot(v_rel, n_ab))
    v_bias = float(beta_pos) * pen / max(float(dt), 1e-12)
    if v_n + v_bias <= 0.0:
        return va, wa, vb, wb, np.zeros(3), False
    m_eff_n = 1.0 / w_tot
    j_n = m_eff_n * (v_n + v_bias)
    v_t = v_rel - v_n * n_ab
    vt_norm = float(np.linalg.norm(v_t))
    if float(mu_c) > 0.0 and vt_norm > 1e-12:
        m_eff_t = 1.0 / (w_tot + la_c * la_c * inv_Ia + lb_c * lb_c * inv_Ib)
        j_t_mag = min(float(mu_c) * j_n, m_eff_t * vt_norm)
        j_t = (j_t_mag / vt_norm) * v_t
    else:
        j_t = np.zeros(3, dtype=np.float64)
    j_vec = j_n * n_ab + j_t
    va = va - j_vec * inv_ma
    vb = vb + j_vec * inv_mb
    wa = wa - np.cross(ra_c, j_vec) * inv_Ia
    wb = wb + np.cross(rb_c, j_vec) * inv_Ib
    return va, wa, vb, wb, j_vec, True


def hertz_am_am_pair_contact_numpy(
    x_a, v_a, w_a, r_a, m_a, I_a,
    x_b, v_b, w_b, r_b, m_b, I_b,
    e_star, e_rest, mu_c, dt,
):
    """Exact pure-NumPy reference for Model 2 (hertz_rigid) AM-AM Hertz-Tsuji + Coulomb pair step (R1-06).

    Applies symmetric equal-and-opposite contact forces at the SHARED physical contact point:
      x_c = x_a - (alpha * dist) * n_ba = x_b + ((1 - alpha) * dist) * n_ba,  alpha = r_a / (r_a + r_b).
    Guarantees exact linear AND angular momentum conservation for penetrated sliding (dist < r_a + r_b).
    Mirrors the Taichi GPU hertz_rigid AM-AM loop operation-for-operation.
    """
    xa = np.asarray(x_a, dtype=np.float64)
    xb = np.asarray(x_b, dtype=np.float64)
    va = np.asarray(v_a, dtype=np.float64).copy()
    vb = np.asarray(v_b, dtype=np.float64).copy()
    wa = np.asarray(w_a, dtype=np.float64).copy()
    wb = np.asarray(w_b, dtype=np.float64).copy()
    dvec = xa - xb
    dist = float(np.linalg.norm(dvec))
    ra, rb = float(r_a), float(r_b)
    rsum = ra + rb
    if dist >= rsum or dist <= 1e-12:
        return va, wa, vb, wb, np.zeros(3), False
    n_ba = dvec / dist  # b -> a
    delta = rsum - dist
    r_star = (ra * rb) / rsum
    ma, mb = float(m_a), float(m_b)
    inv_ma, inv_mb = 1.0 / ma, 1.0 / mb
    inv_Ia, inv_Ib = 1.0 / float(I_a), 1.0 / float(I_b)
    m_star = (ma * mb) / (ma + mb)
    alpha = ra / rsum
    la_c = alpha * dist
    lb_c = (1.0 - alpha) * dist
    ra_c = -la_c * n_ba
    rb_c = lb_c * n_ba
    v_rel = (va + np.cross(wa, ra_c)) - (vb + np.cross(wb, rb_c))
    v_n = float(np.dot(v_rel, n_ba))  # < 0 approaching
    f_n = hertz_tsuji_force_numpy(delta, v_n, e_star, r_star, m_star, e_rest=e_rest)
    f_vec = f_n * n_ba
    f_t = np.zeros(3, dtype=np.float64)
    if float(mu_c) > 0.0 and f_n > 0.0:
        v_t = v_rel - v_n * n_ba
        vt_norm = float(np.linalg.norm(v_t))
        if vt_norm > 1e-12:
            m_eff_t = 1.0 / (inv_ma + inv_mb + la_c * la_c * inv_Ia + lb_c * lb_c * inv_Ib)
            f_t_mag = min(float(mu_c) * f_n, m_eff_t * vt_norm / max(float(dt), 1e-12))
            f_t = -(f_t_mag / vt_norm) * v_t
            f_vec = f_vec + f_t
    j_on_a = f_vec * float(dt)
    va = va + j_on_a * inv_ma
    vb = vb - j_on_a * inv_mb
    wa = wa + np.cross(ra_c, f_t * float(dt)) * inv_Ia
    wb = wb + np.cross(rb_c, (-f_t) * float(dt)) * inv_Ib
    return va, wa, vb, wb, f_vec, True


def decompose_periodic_rigid_ke_numpy(pa, va, mp_a, ly_box, lx_box=1.0):
    """Exact unwrapped periodic-seam rigid-body (trans, rot, internal) KE decomposition (R1-06).

    Unwraps all points of a contiguous body into the same periodic image anchored at pa[0] via
    minimum-image convention before computing exact center of mass, inertia tensor, angular
    velocity, and internal kinetic energy. Guarantees ke_int == 0 to machine precision even for
    asymmetric bodies straddling periodic x/y seams.
    """
    pts = np.asarray(pa, dtype=np.float64)
    vels = np.asarray(va, dtype=np.float64)
    n_p = len(pts)
    if n_p == 0:
        return dict(
            c_box=np.zeros(3, dtype=np.float64),
            v_cm=np.zeros(3, dtype=np.float64),
            w_a=np.zeros(3, dtype=np.float64),
            ke_trans=0.0,
            ke_rot=0.0,
            ke_int=0.0,
        )
    p0 = pts[0]
    unwrapped = p0[None, :] + mic_delta_xy(pts - p0[None, :], float(lx_box), float(ly_box))
    c_unw = np.mean(unwrapped, axis=0)
    dr = unwrapped - c_unw[None, :]
    c_box = c_unw.copy()
    c_box[0] = c_box[0] % float(lx_box)
    c_box[1] = c_box[1] % float(ly_box)

    mp = float(mp_a)
    m_tot = mp * float(n_p)
    v_cm = np.mean(vels, axis=0)
    dv = vels - v_cm[None, :]
    L_rel = mp * np.sum(np.cross(dr, dv), axis=0)
    r2_sum = float(np.sum(dr * dr))
    I_mat = mp * (r2_sum * np.eye(3) - (dr.T @ dr))
    if r2_sum <= 1e-24:
        w_a = np.zeros(3, dtype=np.float64)
    else:
        try:
            w_a = np.linalg.solve(I_mat + 1e-24 * np.eye(3), L_rel)
        except np.linalg.LinAlgError:
            w_a = np.linalg.lstsq(I_mat, L_rel, rcond=None)[0]
    v_rig_rel = np.cross(w_a[None, :], dr)
    dv_int = dv - v_rig_rel
    ke_tr = 0.5 * m_tot * float(np.dot(v_cm, v_cm))
    ke_rot = 0.5 * float(w_a @ (I_mat @ w_a))
    ke_int = 0.5 * mp * float(np.sum(dv_int * dv_int))
    return dict(c_box=c_box, v_cm=v_cm, w_a=w_a, ke_trans=ke_tr, ke_rot=ke_rot, ke_int=ke_int)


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


def compute_dimensionless_rgb(r_asr_ohm_m2, sigma_bulk_s_m, dx_um):
    """Convert physical grain-boundary area-specific resistance R_ASR [Ohm*m^2] to dimensionless grid r_gb (R1-10/R1-03).

    Exact formula: r_gb = R_ASR * sigma_bulk / dx_m, where dx_m = dx_um * 1e-6.
    Doubling resolution (halving dx_um) doubles r_gb so physical GB conductance stays grid-invariant.
    """
    r_asr = float(r_asr_ohm_m2)
    sig = float(sigma_bulk_s_m)
    dx_m = float(dx_um) * 1e-6
    if (not math.isfinite(r_asr)) or r_asr < 0.0:
        raise ValueError(f"r_asr_ohm_m2 must be finite and >= 0, got {r_asr_ohm_m2}")
    if (not math.isfinite(sig)) or sig <= 0.0:
        raise ValueError(f"sigma_bulk_s_m must be finite and > 0, got {sigma_bulk_s_m}")
    if (not math.isfinite(dx_m)) or dx_m <= 0.0:
        raise ValueError(f"dx_um must be finite and > 0, got {dx_um}")
    return float(r_asr * sig / dx_m)


def _validate_nonneg_int64_grain_ids(raw_gids, *, context, expected_len=None, expected_shape=None, allow_void_sentinel=False):
    """Validate integer SE grain IDs without int32 wraparound: reject bool/non-int/out-of-range/>int64.max (R1-03)."""
    arr = np.asarray(raw_gids)
    if expected_len is not None and (arr.ndim != 1 or len(arr) != int(expected_len)):
        raise ValueError(f"{context} length {len(arr)} != expected {int(expected_len)} (R1-03)")
    if expected_shape is not None and arr.shape != tuple(expected_shape):
        raise ValueError(f"{context} shape {arr.shape} != expected {tuple(expected_shape)} (R1-03)")
    if np.issubdtype(arr.dtype, np.bool_) or not np.issubdtype(arr.dtype, np.integer):
        raise ValueError(f"{context} must have integer dtype, got {arr.dtype} (R1-03)")
    min_ok = -1 if allow_void_sentinel else 0
    if arr.size > 0:
        if np.issubdtype(arr.dtype, np.unsignedinteger):
            if int(np.max(arr)) > int(np.iinfo(np.int64).max):
                raise ValueError(f"{context} contains unsigned grain ID > int64 max (R1-03)")
        elif np.any(arr < min_ok):
            raise ValueError(f"Invalid SE grain ID (< {min_ok}) detected in {context} (R1-03)")
    return arr.astype(np.int64, copy=False)


def assign_voxel_se_grain_ids_invariant(ix, iy, iz, gids, shape):
    """Deterministic, permutation-invariant voxel SE grain-ID assignment preserving full int64 ID width (R1-03).

    Within each voxel, selects the non-negative grain ID with the highest point count;
    ties are broken deterministically by smallest grain ID (zero dependence on point order).
    Returns int64 array of `shape`, initialized to -1 where no non-negative SE points exist.
    """
    nx, ny, nz = (int(shape[0]), int(shape[1]), int(shape[2]))
    out = np.full((nx, ny, nz), -1, dtype=np.int64)
    if len(ix) == 0:
        return out
    g_raw = np.asarray(gids)
    if np.issubdtype(g_raw.dtype, np.unsignedinteger) and g_raw.size > 0 and int(np.max(g_raw)) > int(np.iinfo(np.int64).max):
        raise ValueError("assign_voxel_se_grain_ids_invariant received unsigned grain ID > int64 max (R1-03)")
    g = np.asarray(g_raw, dtype=np.int64)
    ok = g >= 0
    if not np.any(ok):
        return out
    ix_ok = np.asarray(ix, dtype=np.int64)[ok]
    iy_ok = np.asarray(iy, dtype=np.int64)[ok]
    iz_ok = np.asarray(iz, dtype=np.int64)[ok]
    g_ok = g[ok]
    flat = (ix_ok * ny + iy_ok) * nz + iz_ok
    order = np.lexsort((g_ok, flat))
    flat_s = flat[order]
    g_s = g_ok[order]
    chg = np.empty(len(flat_s), dtype=bool)
    chg[0] = True
    chg[1:] = (flat_s[1:] != flat_s[:-1]) | (g_s[1:] != g_s[:-1])
    starts = np.nonzero(chg)[0]
    u_flat = flat_s[starts]
    u_gid = g_s[starts]
    counts = np.diff(np.append(starts, len(flat_s)))
    best_ord = np.lexsort((u_gid, -counts, u_flat))
    bf = u_flat[best_ord]
    bg = u_gid[best_ord]
    first = np.empty(len(bf), dtype=bool)
    first[0] = True
    first[1:] = bf[1:] != bf[:-1]
    out.ravel()[bf[first]] = bg[first].astype(np.int64)
    return out


def _fill_missing_se_voxel_grain_ids_bspline_invariant(
    vox,
    vox_se_gid,
    se_arr,
    g_se,
    nx_i,
    ny_i,
    nz_bed,
    dx,
    ppc_a,
    z_origin,
):
    """Deterministic, permutation-invariant B-spline N_2 grain-ID fill for SE surface overhang voxels (W1C-01).

    Resolves coarse SE voxels where B-spline N_2 sub-cell splatting produces occ_se >= occ_threshold
    while zero SE material-point centers fall strictly inside the coarse floor bin (leaving vox_se_gid == -1).
    Leaves all voxels that already have cnt_se > 0 untouched. Uses exact separable 3D quadratic B-spline N_2
    sub-cell weights matching _deposit_bspline2_sub_occ, summed per grain via math.fsum(sorted(...)) for
    bitwise permutation invariance, with deterministic tie-breaking by smallest grain ID.
    """
    miss_x, miss_y, miss_z = np.nonzero((vox == SID_SE) & (vox_se_gid < 0))
    if len(miss_x) == 0 or len(se_arr) == 0:
        return 0
    h_sub = float(dx) / float(ppc_a)
    nx_s = int(nx_i) * int(ppc_a)
    ny_s = int(ny_i) * int(ppc_a)
    nz_s = int(nz_bed) * int(ppc_a)
    lx_box = float(nx_i) * float(dx)
    ly_box = float(ny_i) * float(dx)
    sx_p = se_arr[:, 0]
    sy_p = se_arr[:, 1]
    sz_p = se_arr[:, 2]
    rad_cut = 2.5 * float(dx)
    filled = 0

    for vx_i, vy_i, vz_i in zip(miss_x.tolist(), miss_y.tolist(), miss_z.tolist()):
        cx = (float(vx_i) + 0.5) * float(dx)
        cy = (float(vy_i) + 0.5) * float(dx)
        cz = float(z_origin) + (float(vz_i) + 0.5) * float(dx)
        ddx = ((sx_p - cx + 0.5 * lx_box) % lx_box) - 0.5 * lx_box
        ddy = ((sy_p - cy + 0.5 * ly_box) % ly_box) - 0.5 * ly_box
        ddz = sz_p - cz
        near_idx = np.nonzero((np.abs(ddx) <= rad_cut) & (np.abs(ddy) <= rad_cut) & (np.abs(ddz) <= rad_cut))[0]

        tx = set(range(vx_i * int(ppc_a), (vx_i + 1) * int(ppc_a)))
        ty = set(range(vy_i * int(ppc_a), (vy_i + 1) * int(ppc_a)))
        tz = set(range(vz_i * int(ppc_a), (vz_i + 1) * int(ppc_a)))

        weights_by_gid = {}
        for idx in near_idx.tolist():
            gid_k = int(g_se[idx])
            if gid_k < 0:
                continue
            ux = float(sx_p[idx]) / h_sub - 0.5
            uy = float(sy_p[idx]) / h_sub - 0.5
            uz = (float(sz_p[idx]) - float(z_origin)) / h_sub - 0.5
            bx = int(math.floor(ux - 0.5))
            by = int(math.floor(uy - 0.5))
            bz = int(math.floor(uz - 0.5))
            fx = ux - float(bx)
            fy = uy - float(by)
            fz = uz - float(bz)
            wx = (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2)
            wy = (0.5 * (1.5 - fy) ** 2, 0.75 - (fy - 1.0) ** 2, 0.5 * (fy - 0.5) ** 2)
            wz = (0.5 * (1.5 - fz) ** 2, 0.75 - (fz - 1.0) ** 2, 0.5 * (fz - 0.5) ** 2)
            sx_w = 0.0
            for di in range(3):
                if ((bx + di) % nx_s) in tx:
                    sx_w += wx[di]
            if sx_w <= 0.0:
                continue
            sy_w = 0.0
            for dj in range(3):
                if ((by + dj) % ny_s) in ty:
                    sy_w += wy[dj]
            if sy_w <= 0.0:
                continue
            sz_w = 0.0
            for dk in range(3):
                kk = bz + dk
                if 0 <= kk < nz_s and kk in tz:
                    sz_w += wz[dk]
            if sz_w <= 0.0:
                continue
            w_val = sx_w * sy_w * sz_w
            if w_val > 0.0:
                weights_by_gid.setdefault(gid_k, []).append(w_val)

        if weights_by_gid:
            totals = [(gid_k, math.fsum(sorted(w_list))) for gid_k, w_list in weights_by_gid.items()]
            max_w = max(w for _, w in totals)
            best_gid = min(gid_k for gid_k, w in totals if w == max_w)
            vox_se_gid[vx_i, vy_i, vz_i] = np.int64(best_gid)
            filled += 1
        else:
            # Nearest valid SE point fallback (periodic x/y MIC, bounded z), exact tie-break by smallest gid
            cand = near_idx if len(near_idx) > 0 else np.arange(len(se_arr), dtype=np.int64)
            ok_g = g_se[cand] >= 0
            if np.any(ok_g):
                c_ok = cand[ok_g]
                d2 = ddx[c_ok] ** 2 + ddy[c_ok] ** 2 + ddz[c_ok] ** 2
                min_d2 = float(np.min(d2))
                best_gid = int(np.min(g_se[c_ok][d2 == min_d2]))
                vox_se_gid[vx_i, vy_i, vz_i] = np.int64(best_gid)
                filled += 1
    return filled


def _solve_tau2_fv_numpy(se_c, grain_ids=None, r_gb=0.0, rtol=1e-6, maxiter=5000, flux_tol=0.02):
    """Pure-NumPy matrix-free 3D FV Laplace Jacobi-CG solver with strict convergence & flux gate (R1-03).

    Supports per-face dimensionless grain-boundary resistance r_gb >= 0 across distinct grain_ids
    on identical geometry (face conductance g = 1 / (1 + r_gb)).
    Fails closed (raises ValueError) if r_gb > 0 with missing, shape-mismatched, or negative (< 0)
    SE grain_ids on active SE voxels; fails closed (converged=False) if CG residual or flux fails.
    """
    se_b = np.asarray(se_c, dtype=bool)
    nx_c, ny_c, nz_c = se_b.shape
    rgb_val = float(r_gb)
    if (not math.isfinite(rgb_val)) or rgb_val < 0.0:
        raise ValueError(f"r_gb must be finite and >= 0, got {r_gb}")

    gid = None
    if grain_ids is not None:
        g_raw = np.asarray(grain_ids)
        if np.issubdtype(g_raw.dtype, np.bool_) or not np.issubdtype(g_raw.dtype, np.integer):
            raise ValueError(f"grain_ids must have integer dtype, got {g_raw.dtype}")
        if np.issubdtype(g_raw.dtype, np.unsignedinteger) and g_raw.size > 0 and int(np.max(g_raw)) > int(np.iinfo(np.int64).max):
            raise ValueError("grain_ids contains unsigned ID > int64 max")
        gid = g_raw.astype(np.int64, copy=False)
        if gid.shape != se_b.shape:
            raise ValueError(f"grain_ids shape {gid.shape} != se_c shape {se_b.shape}")
    if rgb_val > 0.0:
        if gid is None:
            raise ValueError("r_gb > 0 requires explicit non-negative SE grain_ids (fail-closed R1-03)")
        if np.any(se_b) and np.any(gid[se_b] < 0):
            n_neg = int(np.sum(gid[se_b] < 0))
            raise ValueError(
                f"r_gb > 0 encountered {n_neg} active SE voxels with negative/unregistered grain_id < 0 (fail-closed R1-03)"
            )

    if nz_c < 3 or (not check_6conn_percolation_z(se_b)):
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)
    interior = se_b.copy()
    interior[:, :, 0] = False
    interior[:, :, -1] = False
    if not np.any(interior):
        return dict(sigma_rel=0.0, percolating=False, converged=True, rel_res=0.0, flux_imbalance=0.0, iters=0)

    g_gb = 1.0 / (1.0 + rgb_val)

    def _edge_cond(mask_edge, g_a, g_b):
        if gid is None or rgb_val <= 0.0:
            return mask_edge.astype(np.float64)
        diff = (g_a != g_b) & (g_a >= 0) & (g_b >= 0)
        return np.where(mask_edge, np.where(diff, g_gb, 1.0), 0.0)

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

    Unwraps periodic x/y coordinates relative to pa[0] before computing exact center of mass and
    covariance eigenvalues (a^2/5, b^2/5, c^2/5) -> sqrt(5 * eigval) (R1-01/R1-06).
    """
    ly_box = float(ly_um) / float(lx_um)
    axes_list = []
    ar_list = []
    for a in range(int(n_am)):
        pa = np.asarray(am_pts_box[am_gids == a], dtype=np.float64)
        if len(pa) < 4:
            axes_list.append([0.0, 0.0, 0.0])
            ar_list.append(1.0)
            continue
        p0 = pa[0]
        unw = p0[None, :] + mic_delta_xy(pa - p0[None, :], 1.0, ly_box)
        c_unw = np.mean(unw, axis=0)
        dr = (unw - c_unw[None, :]) * float(lx_um)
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


def _count_6nbr_am_se_faces(am_mask, se_mask):
    """Count 6-neighbor AM exterior surface faces and AM-SE contact faces (periodic x, y; bounded z)."""
    n_am_surf = 0
    n_am_se = 0
    n_am_se_dir = [0, 0, 0]
    for axis, periodic in ((0, True), (1, True), (2, False)):
        if periodic:
            nb_am = np.roll(am_mask, -1, axis=axis)
            nb_se = np.roll(se_mask, -1, axis=axis)
            cur_am = am_mask
            cur_se = se_mask
        else:
            nb_am = am_mask[:, :, 1:]
            nb_se = se_mask[:, :, 1:]
            cur_am = am_mask[:, :, :-1]
            cur_se = se_mask[:, :, :-1]
        n_am_surf += int(np.sum(cur_am & (~nb_am))) + int(np.sum((~cur_am) & nb_am))
        n_dir = int(np.sum(cur_am & nb_se)) + int(np.sum(cur_se & nb_am))
        n_am_se += n_dir
        n_am_se_dir[axis] = n_dir
    return n_am_surf, n_am_se, n_am_se_dir


COMMON_CONTACT_OPERATOR_ID = "common_iso_sym_coarea_bspline2_subcell_dx2"


def _deposit_bspline2_sub_occ(pts_box, pvol_box, nx_s, ny_s, nz_s, h_sub, z_origin):
    """Deposit MPM material points onto the h_sub sub-cell grid via 3D quadratic B-spline N_2 (R1-01).

    Provides exact interior partition-of-unity volume fraction (periodic x/y; bounded z where
    stencils fully inside [0, nz_s) sum to 1 and boundary-clipped stencils truncate outside z).
    """
    n_tot = int(nx_s) * int(ny_s) * int(nz_s)
    if len(pts_box) == 0:
        return np.zeros((nx_s, ny_s, nz_s), dtype=np.float64)
    ux = pts_box[:, 0] / h_sub - 0.5
    uy = pts_box[:, 1] / h_sub - 0.5
    uz = (pts_box[:, 2] - z_origin) / h_sub - 0.5
    bx = np.floor(ux - 0.5).astype(np.int64)
    by = np.floor(uy - 0.5).astype(np.int64)
    bz = np.floor(uz - 0.5).astype(np.int64)
    fx = ux - bx
    fy = uy - by
    fz = uz - bz
    wx = (0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2)
    wy = (0.5 * (1.5 - fy) ** 2, 0.75 - (fy - 1.0) ** 2, 0.5 * (fy - 0.5) ** 2)
    wz = (0.5 * (1.5 - fz) ** 2, 0.75 - (fz - 1.0) ** 2, 0.5 * (fz - 0.5) ** 2)
    scale = float(pvol_box) / (h_sub ** 3)
    occ_flat = np.zeros(n_tot, dtype=np.float64)
    for di in range(3):
        ii = (bx + di) % nx_s
        wxi = wx[di] * scale
        for dj in range(3):
            jj = (by + dj) % ny_s
            ij = (ii * ny_s + jj) * nz_s
            wxy = wxi * wy[dj]
            for dk in range(3):
                kk = bz + dk
                ok = (kk >= 0) & (kk < nz_s)
                if np.any(ok):
                    occ_flat += np.bincount(ij[ok] + kk[ok], weights=wxy[ok] * wz[dk][ok], minlength=n_tot)
    return occ_flat.reshape((nx_s, ny_s, nz_s))


def _smooth_3tap_sub_occ(arr, w):
    """Apply separable symmetric 3-tap [w, 1-2w, w] filter (periodic x/y, zero-padded z, R1-01)."""
    c0 = 1.0 - 2.0 * float(w)
    wf = float(w)
    a = wf * np.roll(arr, -1, axis=0) + c0 * arr + wf * np.roll(arr, 1, axis=0)
    b = wf * np.roll(a, -1, axis=1) + c0 * a + wf * np.roll(a, 1, axis=1)
    c = c0 * b
    c[:, :, 1:] += wf * b[:, :, :-1]
    c[:, :, :-1] += wf * b[:, :, 1:]
    return c


def _deposit_rigid_spheres_sub_occ(am_centers_box, am_radii_box, nx_s, ny_s, nz_s, h_sub, z_origin):
    """2x2x2 sub-cell quadrature (var=h^2/16) + variance-matched 3-tap [3/32, 13/16, 3/32] (var=3h^2/16 -> total h^2/4 == N_2, R1-01)."""
    occ_raw = np.zeros((nx_s, ny_s, nz_s), dtype=np.float64)
    offs = (0.25, 0.75)
    for a in range(len(am_centers_box)):
        cx = float(am_centers_box[a][0])
        cy = float(am_centers_box[a][1])
        cz = float(am_centers_box[a][2])
        rad = float(am_radii_box[a])
        if rad <= 0.0:
            continue
        r_sub = int(math.ceil(rad / h_sub)) + 2
        ic0 = int(round(cx / h_sub))
        jc0 = int(round(cy / h_sub))
        kc0 = int(round((cz - z_origin) / h_sub))
        ii = np.arange(ic0 - r_sub, ic0 + r_sub + 1)
        jj = np.arange(jc0 - r_sub, jc0 + r_sub + 1)
        kk = np.arange(max(0, kc0 - r_sub), min(nz_s, kc0 + r_sub + 1))
        if len(kk) == 0:
            continue
        acc = np.zeros((len(ii), len(jj), len(kk)), dtype=np.float64)
        r2 = rad * rad
        for ox in offs:
            gx = (ii + ox) * h_sub - cx
            gx2 = gx * gx
            for oy in offs:
                gy = (jj + oy) * h_sub - cy
                gxy2 = gx2[:, None] + (gy * gy)[None, :]
                for oz in offs:
                    gz = z_origin + (kk + oz) * h_sub - cz
                    acc += (gxy2[:, :, None] + (gz * gz)[None, None, :]) <= r2
        acc *= 0.125
        mi, mj, mk = np.nonzero(acc > 0.0)
        if len(mi) > 0:
            idx_i = ii[mi] % nx_s
            idx_j = jj[mj] % ny_s
            idx_k = kk[mk]
            occ_raw[idx_i, idx_j, idx_k] = np.minimum(1.0, occ_raw[idx_i, idx_j, idx_k] + acc[mi, mj, mk])
    if len(am_centers_box) == 0:
        return occ_raw
    return _smooth_3tap_sub_occ(occ_raw, 3.0 / 32.0)


def _compute_coarea_contact_metrics(occ_am_sub, occ_se_sub, h_sub_um, *, band_eps=0.25, se_ramp_lo=0.35, se_ramp_hi=0.65):
    """Isotropic zero-perimeter-bias 3D Q1 trilinear Euclidean Co-Area contact integral (R1-01).

    Evaluates the Euclidean gradient norm ||grad f_a||_2 = sqrt(gx^2 + gy^2 + gz^2) at the exact
    1-point Gauss center (i+1/2, j+1/2, k+1/2) of every h_sub^3 dual cell (periodic x, y; interior z)
    directly on variance-matched N_2 sub-cell occupancy fields (NO extra tangential 3-tap blur),
    weighted by a symmetric ramp centered at w_se = 0.50 ([0.35, 0.65], se_ramp_lo + se_ramp_hi == 1.0).
    Eliminates (1) sub-voxel binary cliffs (0.25 dx gap), (2) grid-axis L1 anisotropy (common rotation),
    AND (3) first-order patch-perimeter erosion across fragmented contact patches (24/48/96 caps).
    """
    if occ_am_sub.shape[2] < 2:
        return 0.0, 0.0, [0.0, 0.0, 0.0]
    fa = np.clip((occ_am_sub - float(band_eps)) / (1.0 - 2.0 * float(band_eps)), 0.0, 1.0)
    oa = np.clip(occ_am_sub, 0.0, 1.0)
    fs = np.clip(occ_se_sub, 0.0, 1.0)

    # Exact separable 2x2x2 Q1 dual-cell gradient (periodic x/y, interior z):
    # gx = 0.25 * sum of 4 x-edges, gy = 0.25 * sum of 4 y-edges, gz = 0.25 * sum of 4 z-edges
    fa_x_avg = 0.5 * (fa + np.roll(fa, -1, axis=0))
    fa_x_dif = np.roll(fa, -1, axis=0) - fa
    fa_xy_avg = 0.5 * (fa_x_avg + np.roll(fa_x_avg, -1, axis=1))
    fa_xd_yavg = 0.5 * (fa_x_dif + np.roll(fa_x_dif, -1, axis=1))
    fa_xa_ydif = np.roll(fa_x_avg, -1, axis=1) - fa_x_avg

    gx = 0.5 * (fa_xd_yavg[:, :, :-1] + fa_xd_yavg[:, :, 1:])
    gy = 0.5 * (fa_xa_ydif[:, :, :-1] + fa_xa_ydif[:, :, 1:])
    gz = fa_xy_avg[:, :, 1:] - fa_xy_avg[:, :, :-1]
    gnorm = np.sqrt(gx * gx + gy * gy + gz * gz)
    surf_tot = float(np.sum(gnorm))

    # Collocated exact 8-corner dual-cell means of AM & SE occupancy
    oa_x = 0.5 * (oa + np.roll(oa, -1, axis=0))
    oa_xy = 0.5 * (oa_x + np.roll(oa_x, -1, axis=1))
    oa_mid = 0.5 * (oa_xy[:, :, :-1] + oa_xy[:, :, 1:])

    fs_x = 0.5 * (fs + np.roll(fs, -1, axis=0))
    fs_xy = 0.5 * (fs_x + np.roll(fs_x, -1, axis=1))
    fs_mid = 0.5 * (fs_xy[:, :, :-1] + fs_xy[:, :, 1:])

    ext_mid = np.maximum(1.0 - oa_mid, 1e-9)
    w_se = np.minimum(1.0, fs_mid / ext_mid)
    lo = float(se_ramp_lo)
    span = float(se_ramp_hi) - lo
    w_eff = np.clip((w_se - lo) / span, 0.0, 1.0)

    con_tot = float(np.sum(gnorm * w_eff))
    frac = con_tot / max(surf_tot, 1e-12) if surf_tot > 0.0 else 0.0
    h2 = float(h_sub_um) ** 2
    area_um2 = con_tot * h2
    dir_um2 = [
        round(float(np.sum(np.abs(gx) * w_eff)) * h2, 3),
        round(float(np.sum(np.abs(gy) * w_eff)) * h2, 3),
        round(float(np.sum(np.abs(gz) * w_eff)) * h2, 3),
    ]
    return float(frac), float(area_um2), dir_um2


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
    r_gb=None,
    se_grain_ids_pts=None,
    maxiter=5000,
    return_vox=False,
    pvol_se_box=None,
    pvol_am_box=None,
    ppc_axis=2,
    occ_threshold=0.5,
    r_asr_ohm_m2=None,
    sigma_bulk_s_m=None,
):
    """Common-operator variance-matched B-spline N_2 + symmetric Q1 Co-Area diagnostic contact & 3D FV transport (R1-01/R1-03).

    Uses variance-matched 3D quadratic B-spline N_2 sub-cell occupancy fields (no extra tangential blur)
    and a symmetric [0.35, 0.65] 2x2x2 Q1 Euclidean Co-Area integral for BOTH rigid spheres and deformed
    full_mpm point clouds. Because finite-width occupancy at 6c/8c (h_sub = 0.0625-0.0833 um) cannot
    separate zero-gap contact from continuously opening / curved < h_sub exterior gaps (Codex R6-A01),
    a_real_over_a_am is explicitly emitted with contact_area_role='diagnostic_only' and excluded from
    SELECT_3WAY and grid/shift GO/HOLD gating. Enforces strict R1-03 parameter & int64 grain-ID checks.
    """
    nx_i, ny_i = int(nx), int(ny)
    dx = 1.0 / float(nx_i)
    dx_um = float(lx_um) / float(nx_i)
    z_origin = float(z_floor_box)
    nz_bed = max(4, int(round((float(z_top_box) - z_origin) / dx)))
    ppc_a = max(1, int(ppc_axis))
    ppc_vol = float(ppc_a ** 3)
    vol_vox = dx ** 3
    h_sub = dx / float(ppc_a)
    nx_s, ny_s, nz_s = nx_i * ppc_a, ny_i * ppc_a, nz_bed * ppc_a

    # R1-03 strict input validation: reject partial ASR/sigma_bulk pairs, ANY simultaneous r_gb + r_asr
    # (including explicit r_gb=0.0!), boolean args, non-positive/non-int downsample, and negative/non-finite resistance!
    if isinstance(downsample, bool) or not isinstance(downsample, (int, np.integer)) or int(downsample) < 1:
        raise ValueError(f"downsample must be a positive integer >= 1, got {downsample!r} (R1-03)")
    ds = int(downsample)

    if isinstance(r_gb, bool) or isinstance(r_asr_ohm_m2, bool) or isinstance(sigma_bulk_s_m, bool):
        raise ValueError("r_gb / r_asr_ohm_m2 / sigma_bulk_s_m must not be boolean (R1-03)")
    if (r_asr_ohm_m2 is None) != (sigma_bulk_s_m is None):
        raise ValueError("Both r_asr_ohm_m2 (--r-asr) and sigma_bulk_s_m (--sigma-bulk) must be provided together (R1-03)")
    if r_asr_ohm_m2 is not None:
        if r_gb is not None:
            raise ValueError("Specify either dimensionless r_gb (--r-gb) OR physical (--r-asr, --sigma-bulk), not both (R1-03)")
        r_gb_eff = compute_dimensionless_rgb(r_asr_ohm_m2, sigma_bulk_s_m, dx_um)
    else:
        r_gb_eff = 0.0 if r_gb is None else float(r_gb)
        if (not math.isfinite(r_gb_eff)) or r_gb_eff < 0.0:
            raise ValueError(f"r_gb must be finite and >= 0, got {r_gb!r} (R1-03)")

    if r_gb_eff > 0.0 and ds != 1:
        raise ValueError("r_gb > 0 requires downsample=1 (full resolution) for registered grain-boundary transport (R1-03)")

    vox = np.zeros((nx_i, ny_i, nz_bed), dtype=np.uint8)
    vox_se_gid = None

    # 1. SE occupancy (dx/2 B-spline N_2 sub-cell & coarse voxel, identical across ALL 3 models)
    cnt_se = np.zeros((nx_i, ny_i, nz_bed), dtype=np.int32)
    se_arr = np.asarray(se_pts_box, dtype=np.float64) if se_pts_box is not None else np.zeros((0, 3), dtype=np.float64)
    if se_grain_ids_pts is not None:
        g_se = _validate_nonneg_int64_grain_ids(se_grain_ids_pts, context="se_grain_ids_pts", expected_len=len(se_arr))
    else:
        g_se = None

    if len(se_arr) > 0:
        ix = np.floor(se_arr[:, 0] * nx_i).astype(np.int32) % nx_i
        iy = np.floor(se_arr[:, 1] * nx_i).astype(np.int32) % ny_i
        iz = np.floor((se_arr[:, 2] - z_origin) / dx).astype(np.int32)
        valid = (iz >= 0) & (iz < nz_bed)
        np.add.at(cnt_se, (ix[valid], iy[valid], iz[valid]), 1)
        if g_se is not None:
            vox_se_gid = assign_voxel_se_grain_ids_invariant(
                ix[valid], iy[valid], iz[valid], g_se[valid], (nx_i, ny_i, nz_bed)
            )
        nz_c = cnt_se[cnt_se > 0]
        eff_ppc_se = ppc_vol if (len(nz_c) > 0 and float(np.percentile(nz_c, 90)) >= 4.0) else 1.0
        coarse_1pt_se = (
            (pvol_se_box is not None and float(pvol_se_box) >= 0.5 * vol_vox)
            or (pvol_se_box is None and eff_ppc_se == 1.0)
        )
        if coarse_1pt_se:
            # 1-point-per-voxel synthetic slab represents full coarse voxels
            if pvol_se_box is not None and float(pvol_se_box) > 0.0:
                occ_se = cnt_se.astype(np.float64) * (float(pvol_se_box) / vol_vox)
            else:
                occ_se = cnt_se.astype(np.float64)
            occ_se_sub = np.repeat(np.repeat(np.repeat(occ_se, ppc_a, axis=0), ppc_a, axis=1), ppc_a, axis=2)
        else:
            pv_se = float(pvol_se_box) if (pvol_se_box is not None and float(pvol_se_box) > 0.0) else (h_sub ** 3)
            occ_se_sub = _deposit_bspline2_sub_occ(se_arr, pv_se, nx_s, ny_s, nz_s, h_sub, z_origin)
            occ_se = occ_se_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
    else:
        occ_se = np.zeros((nx_i, ny_i, nz_bed), dtype=np.float64)
        occ_se_sub = np.zeros((nx_s, ny_s, nz_s), dtype=np.float64)

    # 2. AM occupancy (variance-matched dx/2 B-spline N_2 directly, NO extra tangential blur, R1-01)
    if am_pts_box is not None and len(am_pts_box) > 0:
        am_arr = np.asarray(am_pts_box, dtype=np.float64)
        cnt_am = np.zeros((nx_i, ny_i, nz_bed), dtype=np.int32)
        ix_a = np.floor(am_arr[:, 0] * nx_i).astype(np.int32) % nx_i
        iy_a = np.floor(am_arr[:, 1] * nx_i).astype(np.int32) % ny_i
        iz_a = np.floor((am_arr[:, 2] - z_origin) / dx).astype(np.int32)
        valid_a = (iz_a >= 0) & (iz_a < nz_bed)
        np.add.at(cnt_am, (ix_a[valid_a], iy_a[valid_a], iz_a[valid_a]), 1)
        nz_ca = cnt_am[cnt_am > 0]
        eff_ppc_am = ppc_vol if (len(nz_ca) > 0 and float(np.percentile(nz_ca, 90)) >= 4.0) else 1.0
        coarse_1pt_am = (
            (pvol_am_box is not None and float(pvol_am_box) >= 0.5 * vol_vox)
            or (pvol_am_box is None and eff_ppc_am == 1.0)
        )
        if coarse_1pt_am:
            if pvol_am_box is not None and float(pvol_am_box) > 0.0:
                occ_am = cnt_am.astype(np.float64) * (float(pvol_am_box) / vol_vox)
            else:
                occ_am = cnt_am.astype(np.float64)
            occ_am_sub = np.repeat(np.repeat(np.repeat(occ_am, ppc_a, axis=0), ppc_a, axis=1), ppc_a, axis=2)
        else:
            pv_am = float(pvol_am_box) if (pvol_am_box is not None and float(pvol_am_box) > 0.0) else (h_sub ** 3)
            occ_am_sub = _deposit_bspline2_sub_occ(am_arr, pv_am, nx_s, ny_s, nz_s, h_sub, z_origin)
            occ_am = occ_am_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
        am_vox_source = "deformed_mpm_points"
    else:
        occ_am_sub = _deposit_rigid_spheres_sub_occ(am_centers_box, am_radii_box, nx_s, ny_s, nz_s, h_sub, z_origin)
        occ_am = occ_am_sub.reshape(nx_i, ppc_a, ny_i, ppc_a, nz_bed, ppc_a).mean(axis=(1, 3, 5))
        am_vox_source = "common_subcell_rigid_spheres"

    # 3. COMMON coarse dx occupancy-fraction phase assignment (used for porosity & 3D FV transport)
    thr = float(occ_threshold)
    occ_tot = occ_am + occ_se
    is_solid = occ_tot >= thr
    is_am = (occ_am >= thr) | (is_solid & (occ_am >= occ_se) & (occ_am > 0.0))
    is_se = is_solid & (~is_am) & (occ_se > 0.0)
    vox[is_se] = SID_SE
    vox[is_am] = SID_AM_P
    n_se_vox_gid_bspline_filled = 0
    if vox_se_gid is not None:
        vox_se_gid[vox != SID_SE] = -1
        if len(se_arr) > 0 and g_se is not None:
            n_se_vox_gid_bspline_filled = _fill_missing_se_voxel_grain_ids_bspline_invariant(
                vox, vox_se_gid, se_arr, g_se, nx_i, ny_i, nz_bed, dx, ppc_a, z_origin
            )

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

    # 4a. Coarse dx common-occupancy voxel-face adjacency
    n_am_surf_vox, n_am_se_vox, n_am_se_vox_dir = _count_6nbr_am_se_faces(vox == SID_AM_P, vox == SID_SE)
    a_real_vox_frac = float(n_am_se_vox) / max(float(n_am_surf_vox), 1.0)
    a_real_vox_um2 = (2.0 / 3.0) * float(n_am_se_vox) * (dx_um ** 2)

    # 4b. Fine dx/2 isotropic zero-perimeter-bias Q1 Euclidean Co-Area physical contact (R1-01)
    h_sub_um = dx_um / float(ppc_a)
    a_real_phys_frac, a_real_phys_um2, am_se_face_dir_um2 = _compute_coarea_contact_metrics(
        occ_am_sub, occ_se_sub, h_sub_um
    )
    am_se_vox_face_dir_um2 = [round(float(c) * (dx_um ** 2), 3) for c in n_am_se_vox_dir]

    # Minimum SE cross-section across z-slices (residual SE neck fraction, R1-01)
    se_z_slice_fracs = np.mean(vox == SID_SE, axis=(0, 1))
    min_se_z_slice_frac = float(np.min(se_z_slice_fracs)) if se_z_slice_fracs.size > 0 else 0.0

    # 5. Full-resolution (ds=1 default, R1-03) 3D FV Laplace solve with percolation & convergence gate
    if ds == 1:
        se_c = (vox == SID_SE)
        gid_c = vox_se_gid
        nx_c, ny_c, nz_c = nx_i, ny_i, nz_bed
    else:
        nx_c, ny_c, nz_c = nx_i // ds, ny_i // ds, nz_bed // ds
        if nz_c < 4:
            se_c = (vox == SID_SE)
            gid_c = vox_se_gid
            nx_c, ny_c, nz_c = nx_i, ny_i, nz_bed
        else:
            sub = vox[:nx_c * ds, :ny_c * ds, :nz_c * ds].reshape(nx_c, ds, ny_c, ds, nz_c, ds)
            se_c = np.mean(sub == SID_SE, axis=(1, 3, 5)) >= 0.5
            gid_c = None
    phi_se_c = float(np.mean(se_c))

    se_mask_full = (vox == SID_SE)
    se_gids_valid = bool(
        vox_se_gid is not None
        and ((not np.any(se_mask_full)) or (not np.any(vox_se_gid[se_mask_full] < 0)))
    )

    fv_res = _solve_tau2_fv_numpy(se_c, grain_ids=gid_c, r_gb=r_gb_eff, rtol=1e-6, maxiter=maxiter)
    tau2_bulk = round(phi_se_c / fv_res["sigma_rel"], 4) if fv_res["percolating"] else None

    shape_stats = None
    if am_pts_box is not None and am_gids is not None and len(am_pts_box) > 0:
        n_am_eff = int(np.max(am_gids)) + 1 if len(am_gids) > 0 else 0
        shape_stats = extract_deformed_am_shape_stats(am_pts_box, am_gids, n_am_eff, lx_um, ly_um)

    out = dict(
        sid_contract=dict(void=SID_VOID, am_s=SID_AM_S, am_p=SID_AM_P, se=SID_SE),
        contact_operator=COMMON_CONTACT_OPERATOR_ID,
        contact_area_role="diagnostic_only",
        occ_threshold=thr,
        am_vox_source=am_vox_source,
        se_grain_ids_valid=se_gids_valid,
        n_se_vox_gid_bspline_filled=int(n_se_vox_gid_bspline_filled),
        eps_voxel=round(eps_vox, 5),
        phi_se_voxel=round(phi_se_vox, 5),
        phi_am_voxel=round(phi_am_vox, 5),
        eps_z_10bins=z_bins,
        a_real_over_a_am=round(a_real_phys_frac, 5),
        a_real_um2=round(a_real_phys_um2, 3),
        a_real_physical_over_a_am=round(a_real_phys_frac, 5),
        a_real_physical_um2=round(a_real_phys_um2, 3),
        a_real_voxel_adj_over_a_am=round(a_real_vox_frac, 5),
        a_real_voxel_adj_um2=round(a_real_vox_um2, 3),
        am_se_face_dir_um2=am_se_face_dir_um2,
        am_se_voxel_face_dir_um2=am_se_vox_face_dir_um2,
        min_se_z_slice_frac=round(min_se_z_slice_frac, 5),
        se_percolating=fv_res["percolating"],
        fv_converged=fv_res["converged"],
        fv_rel_res=round(fv_res["rel_res"], 8),
        fv_flux_imbalance=round(fv_res["flux_imbalance"], 6),
        fv_iters=fv_res["iters"],
        r_gb=round(r_gb_eff, 6),
        r_asr_ohm_m2=None if r_asr_ohm_m2 is None else float(r_asr_ohm_m2),
        sigma_bulk_s_m=None if sigma_bulk_s_m is None else float(sigma_bulk_s_m),
        dx_um=round(dx_um, 6),
        sigma_se_rel_fv=round(fv_res["sigma_rel"], 6),
        tau2_bulk_fv=tau2_bulk,
        vox_grid=[nx_i, ny_i, nz_bed],
        tau_grid=[nx_c, ny_c, nz_c],
        downsample_used=ds,
    )
    if shape_stats is not None:
        out["deformed_am_shape"] = shape_stats
    if return_vox:
        out["_vox"] = vox
        out["_vox_se_gid"] = vox_se_gid
    return out


def _extract_finite_float(d, key, tag, reasons):
    if not isinstance(d, dict) or key not in d:
        reasons.append(f"missing:{tag}.{key}")
        return None
    val = d[key]
    if isinstance(val, (bool, str)) or val is None:
        reasons.append(f"invalid_type:{tag}.{key}")
        return None
    try:
        fv = float(val)
    except (TypeError, ValueError):
        reasons.append(f"non_numeric:{tag}.{key}")
        return None
    if not math.isfinite(fv):
        reasons.append(f"nonfinite:{tag}.{key}")
        return None
    return fv


def _is_strict_nonneg_int(val, *, expected=None):
    if isinstance(val, bool) or not isinstance(val, (int, np.integer)):
        return False
    iv = int(val)
    if expected is not None:
        return iv == int(expected)
    return iv >= 0


def _dec_num(val):
    return Decimal(str(val))


def _dec_abs_diff(a, b):
    return abs(_dec_num(a) - _dec_num(b))


def _dec_abs_lt(a, b, tol):
    return _dec_abs_diff(a, b) < _dec_num(tol)


def _dec_rel_lt(a, ref, tol):
    return _dec_abs_diff(a, ref) < _dec_num(tol) * abs(_dec_num(ref))


def _dec_rel_le(a, ref, tol):
    """Exact Decimal closed relative check |a - ref| <= tol * ref for positive ref (hold-time <= 0.005, R1-06/07/10)."""
    da, dr, dt = _dec_num(a), _dec_num(ref), _dec_num(tol)
    return (da > 0) and (dr > 0) and (abs(da - dr) <= dt * dr)


def _dec_rel_max_le(a, b, tol):
    """Exact Decimal closed relative check |a - b| <= tol * max(a, b) for positive a, b (v_wall <= 0.0001, R5-B01)."""
    da, db, dt = _dec_num(a), _dec_num(b), _dec_num(tol)
    return (da > 0) and (db > 0) and (abs(da - db) <= dt * max(da, db))


def _extract_load_target_height_interval_um(tag, arm, lx_um, reasons):
    """Intersect exact Decimal rounding intervals across ALL provided load-target height witnesses (R1-07/R6-A02).

    Evaluates every provided witness independently (no elif skipping):
      1. trace[phase=='load_target'].z_lid_um (4 dp producer rounding -> +/- 5e-5 um)
      2. (z_after_load_box - z_floor_box) * lx_um (6 dp each -> +/- 1e-6 * lx_um)
      3. z_lid_load_target_um (6 dp producer rounding -> +/- 5e-7 um)
    Fails closed on missing witnesses, malformed/nonpositive values, dangling z_after_load_box without
    z_floor_box, z_floor_um vs z_floor_box mismatch, or an empty intersection across witnesses.
    """
    lx_dec = _dec_num(lx_um)
    intervals = []
    bad = False

    if "trace" in arm and arm.get("trace") is not None:
        tr = arm.get("trace")
        if not isinstance(tr, list):
            reasons.append(f"invalid:{tag}.trace")
            bad = True
        else:
            lt_rows = [row for row in tr if isinstance(row, dict) and row.get("phase") == "load_target"]
            if len(lt_rows) != 1:
                reasons.append(f"invalid:{tag}.trace.load_target_count={len(lt_rows)}")
                bad = True
            else:
                zl = _extract_finite_float(lt_rows[0], "z_lid_um", f"{tag}.trace.load_target", reasons)
                if zl is None:
                    bad = True
                elif zl <= 0.0:
                    reasons.append(f"nonpositive:{tag}.trace.load_target.z_lid_um")
                    bad = True
                else:
                    d_tr = _dec_num(zl)
                    tol_tr = Decimal("0.00005")  # producer round((z_lid - z_floor_box) * lx_um, 4)
                    intervals.append(("trace", max(Decimal("0"), d_tr - tol_tr), d_tr + tol_tr))

    has_za = "z_after_load_box" in arm
    has_zf = "z_floor_box" in arm
    zf_val = None
    floor_lo = None
    floor_hi = None
    norm_half = Decimal("0.0000005") * lx_dec  # producer round(..., 6) in box units
    if has_zf:
        zf_val = _extract_finite_float(arm, "z_floor_box", tag, reasons)
        if zf_val is None:
            bad = True
        else:
            zf_um_from_box = _dec_num(zf_val) * lx_dec
            floor_lo = zf_um_from_box - norm_half
            floor_hi = zf_um_from_box + norm_half
            if "z_floor_um" in arm:
                zf_um_val = _extract_finite_float(arm, "z_floor_um", tag, reasons)
                if zf_um_val is None:
                    bad = True
                else:
                    unit_half = Decimal("0.000005")  # producer round(..., 5) in um
                    zf_um_dec = _dec_num(zf_um_val)
                    floor_lo = max(floor_lo, zf_um_dec - unit_half)
                    floor_hi = min(floor_hi, zf_um_dec + unit_half)
                    if floor_lo > floor_hi:
                        reasons.append(f"z_floor_mismatch:{tag}:z_floor_um={zf_um_val}_vs_box={zf_val}")
                        bad = True
    if has_za:
        if not has_zf:
            reasons.append(f"missing:{tag}.z_floor_box_for_z_after_load_box")
            bad = True
        else:
            za_val = _extract_finite_float(arm, "z_after_load_box", tag, reasons)
            if za_val is None:
                bad = True
            elif zf_val is not None and floor_lo is not None and floor_hi is not None and floor_lo <= floor_hi:
                za_um = _dec_num(za_val) * lx_dec
                top_lo = za_um - norm_half
                top_hi = za_um + norm_half
                if _dec_num(za_val) - _dec_num(zf_val) <= 0 or top_hi <= floor_lo:
                    reasons.append(f"nonpositive:{tag}.z_after_load_minus_floor")
                    bad = True
                else:
                    intervals.append(("box", max(Decimal("0"), top_lo - floor_hi), top_hi - floor_lo))

    if "z_lid_load_target_um" in arm:
        zl_top = _extract_finite_float(arm, "z_lid_load_target_um", tag, reasons)
        if zl_top is None:
            bad = True
        elif zl_top <= 0.0:
            reasons.append(f"nonpositive:{tag}.z_lid_load_target_um")
            bad = True
        else:
            d_top = _dec_num(zl_top)
            tol_top = Decimal("0.0000005")  # producer round((z_after_load - z_floor_box) * lx_um, 6)
            intervals.append(("top", max(Decimal("0"), d_top - tol_top), d_top + tol_top))

    if bad:
        return None, None
    if not intervals:
        reasons.append(f"missing:{tag}.load_target_platen_height")
        return None, None

    h_lo = max(lo for _, lo, _ in intervals)
    h_hi = min(hi for _, _, hi in intervals)
    if h_lo > h_hi:
        src_desc = ",".join(f"{name}=[{float(lo):.6f},{float(hi):.6f}]" for name, lo, hi in intervals)
        reasons.append(f"load_target_height_conflict:{tag}:{src_desc}")
        return None, None
    return h_lo, h_hi


def _parse_explicit_receipt_shift_dx(arm, tag, reasons):
    """Require an explicit 3-component finite numeric grid_origin_shift_dx in a saved receipt (never default None to 0, R1-07)."""
    if not isinstance(arm, dict) or "grid_origin_shift_dx" not in arm or arm.get("grid_origin_shift_dx") is None:
        reasons.append(f"missing:{tag}.grid_origin_shift_dx")
        return None
    raw = arm["grid_origin_shift_dx"]
    if not isinstance(raw, (list, tuple)) or len(raw) != 3:
        reasons.append(f"invalid:{tag}.grid_origin_shift_dx")
        return None
    vals = []
    for comp in raw:
        if isinstance(comp, bool) or not isinstance(comp, (int, float, np.number)):
            reasons.append(f"invalid:{tag}.grid_origin_shift_dx")
            return None
        fv = float(comp)
        if (not math.isfinite(fv)) or abs(fv) > 1.0:
            reasons.append(f"invalid:{tag}.grid_origin_shift_dx")
            return None
        vals.append(fv)
    return (vals[0], vals[1], vals[2])


def _check_arm_grid_internal_consistency(tag, arm, vl, reasons):
    """Verify internal consistency between nominal cells_per_d_se, box_um, d_se_um, top-level solver grid/dx_um,
    and voxel_load vox_grid/dx_um (accounts for producer rounding: top-level 5 dp vs voxel_load 6 dp, R1-06/R1-07)."""
    box = arm.get("box_um")
    if not (
        isinstance(box, (list, tuple)) and len(box) == 3
        and all((not isinstance(x, bool)) and isinstance(x, (int, float, np.number)) and math.isfinite(float(x)) and float(x) > 0.0 for x in box)
    ):
        reasons.append(f"invalid:{tag}.box_um")
        return None
    lx, ly, lz = float(box[0]), float(box[1]), float(box[2])
    d_se = _extract_finite_float(arm, "d_se_um", tag, reasons)
    if d_se is not None and d_se <= 0.0:
        reasons.append(f"nonpositive:{tag}.d_se_um")
        d_se = None
    cells = arm.get("cells_per_d_se")
    if not (_is_strict_nonneg_int(cells) and int(cells) > 0):
        reasons.append(f"invalid:{tag}.cells_per_d_se")
        return None
    if d_se is None:
        return None

    c_i = int(cells)
    nx_exp = int(round(lx * float(c_i) / d_se))
    ny_exp = int(round(ly * float(c_i) / d_se))
    nz_box_exp = int(round(lz * float(c_i) / d_se))
    if nx_exp < 4 or ny_exp < 4 or nz_box_exp < 4:
        reasons.append(f"invalid_box_grid_resolution:{tag}:exp=({nx_exp},{ny_exp},{nz_box_exp})<4")
        return None
    dx_exp = lx / float(nx_exp)

    # Minimum physical solver z-height must cover box_um[2] (and init bed + padding when recorded in receipt, R1-07)
    nz_min_exp = max(4, nz_box_exp)
    if "z_floor_um" in arm and "h_bed_init_um" in arm and arm.get("z_floor_um") is not None and arm.get("h_bed_init_um") is not None:
        zf_u = _extract_finite_float(arm, "z_floor_um", tag, reasons)
        hb_u = _extract_finite_float(arm, "h_bed_init_um", tag, reasons)
        if zf_u is not None and hb_u is not None and zf_u >= 0.0 and hb_u > 0.0:
            nz_min_exp = max(nz_box_exp + 12, int(math.ceil((zf_u + hb_u + 5.0 * dx_exp) / dx_exp)) + 4)
    nz_max_exp = max(4 * nz_min_exp, nz_min_exp + 256)

    # Top-level solver grid & dx_um
    grd = arm.get("grid")
    nz_solver = None
    if not (isinstance(grd, (list, tuple)) and len(grd) == 3 and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in grd)):
        reasons.append(f"invalid:{tag}.grid")
    else:
        nz_solver = int(grd[2])
        if int(grd[0]) != nx_exp or int(grd[1]) != ny_exp or nz_solver < nz_min_exp or nz_solver > nz_max_exp:
            reasons.append(f"solver_grid_mismatch:{tag}:{list(grd)}!=exp({nx_exp},{ny_exp},[{nz_min_exp},{nz_max_exp}])")
    dx_top = _extract_finite_float(arm, "dx_um", tag, reasons)
    if dx_top is not None:
        if dx_top <= 0.0 or abs(dx_top - dx_exp) > 1e-5:
            reasons.append(f"solver_dx_mismatch:{tag}:{dx_top}!={dx_exp:.6f}")

    # Nested voxel_load vox_grid, tau_grid (== vox_grid at ds=1), & load-target platen height reconstruction (R1-07 / R5-A02)
    vg = vl.get("vox_grid") if isinstance(vl, dict) else None
    nz_vox = None
    if not (isinstance(vg, (list, tuple)) and len(vg) == 3 and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in vg)):
        reasons.append(f"invalid:{tag}.voxel_load.vox_grid")
    else:
        nz_vox = int(vg[2])
        if int(vg[0]) != nx_exp or int(vg[1]) != ny_exp or nz_vox < 4:
            reasons.append(f"vox_grid_mismatch:{tag}:{list(vg)}!=exp({nx_exp},{ny_exp},>=4)")
        elif nz_solver is not None and nz_vox > nz_solver:
            reasons.append(f"vox_grid_z_exceeds_solver:{tag}:vox_z={nz_vox}>solver_z={nz_solver}")

    tg = vl.get("tau_grid") if isinstance(vl, dict) else None
    if not (isinstance(tg, (list, tuple)) and len(tg) == 3 and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in tg)):
        reasons.append(f"invalid:{tag}.voxel_load.tau_grid")
    elif (
        isinstance(vg, (list, tuple)) and len(vg) == 3
        and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in vg)
        and _is_strict_nonneg_int(vl.get("downsample_used"), expected=1)
        and [int(tg[0]), int(tg[1]), int(tg[2])] != [int(vg[0]), int(vg[1]), int(vg[2])]
    ):
        reasons.append(f"tau_vs_vox_grid_mismatch:{tag}:tau={list(tg)}!=vox={list(vg)}")

    h_lo_um, h_hi_um = _extract_load_target_height_interval_um(tag, arm, lx, reasons)
    nz_bed_lo = None
    nz_bed_hi = None
    if h_lo_um is not None and h_hi_um is not None:
        lx_dec = _dec_num(lx)
        q_lo = h_lo_um * Decimal(nx_exp) / lx_dec
        q_hi = h_hi_um * Decimal(nx_exp) / lx_dec
        nz_bed_lo = max(4, int(max(Decimal("0"), q_lo).to_integral_value(rounding=ROUND_HALF_EVEN)))
        nz_bed_hi = max(4, int(max(Decimal("0"), q_hi).to_integral_value(rounding=ROUND_HALF_EVEN)))
        if nz_vox is not None and not (nz_bed_lo <= nz_vox <= nz_bed_hi):
            reasons.append(
                f"vox_grid_z_platen_mismatch:{tag}:vox_z={nz_vox}_not_in_[{nz_bed_lo},{nz_bed_hi}]_for_h=[{float(h_lo_um):.6f},{float(h_hi_um):.6f}]"
            )
    if "load_target_nz_expected" in arm:
        nz_exp_raw = arm.get("load_target_nz_expected")
        if not (_is_strict_nonneg_int(nz_exp_raw) and int(nz_exp_raw) >= 4):
            reasons.append(f"invalid:{tag}.load_target_nz_expected")
        else:
            nz_exp_rec = int(nz_exp_raw)
            if nz_bed_lo is not None and nz_bed_hi is not None and not (nz_bed_lo <= nz_exp_rec <= nz_bed_hi):
                reasons.append(
                    f"load_target_nz_expected_height_conflict:{tag}:expected={nz_exp_rec}_not_in_[{nz_bed_lo},{nz_bed_hi}]"
                )
            if nz_vox is not None and nz_vox != nz_exp_rec:
                reasons.append(f"vox_grid_z_expected_mismatch:{tag}:vox_z={nz_vox}!=expected={nz_exp_rec}")
    dx_vl = _extract_finite_float(vl, "dx_um", f"{tag}.voxel_load", reasons)
    if dx_vl is not None:
        if dx_vl <= 0.0 or abs(dx_vl - dx_exp) > 2e-6:
            reasons.append(f"vox_dx_mismatch:{tag}:{dx_vl}!={dx_exp:.6f}")
    if dx_top is not None and dx_vl is not None and abs(dx_top - dx_vl) > 1e-5:
        reasons.append(f"solver_vs_vox_dx_mismatch:{tag}:{dx_top}_vs_{dx_vl}")
    return dict(
        nx=nx_exp, ny=ny_exp, nz=nz_solver, nz_vox=nz_vox, dx_um=dx_exp,
        cells=c_i, lx_um=lx, ly_um=ly, lz_um=lz, d_se_um=d_se,
    )


def _sha256_file_hex(path):
    """Return canonical lowercase 64-hex SHA-256 digest of a closed file on disk (W1C-R2-A)."""
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _check_arm_scope_labels(tag, arm, reasons):
    """Reject explicit scope-label contradictions on input arm receipts (W1C-R2-E)."""
    if "label" in arm and arm.get("label") != LABEL_DEFAULT:
        reasons.append(f"{tag}_scope_label_violation:label={arm.get('label')!r}")
    for fk in ("physics_result", "stage3_go", "three_dimensional_go"):
        if fk in arm and arm.get(fk) is not False:
            reasons.append(f"{tag}_scope_label_violation:{fk}={arm.get(fk)!r}")


def _is_scientific_hold_reason(reason):
    """Return True iff reason is a legitimate scientific threshold/convergence HOLD on valid registered inputs (W1C-R2-B).

    Anything unrecognized or indicative of missing/malformed/unregistered/tampered data defaults fail-closed to TECH_ERROR.
    """
    if not isinstance(reason, str) or not reason:
        return False
    if "_negative" in reason:
        return False
    if re.search(r"_ke_(am|se)_over_wext=[0-9.]+_out_of_\[0,0\.01\)$", reason):
        return True
    if re.match(r"^(grid_refinement_|origin_shift_)?(d_phi|d_fam|rel_tau2)=.+>=", reason):
        return True
    if re.search(r"_(p_top_target_overshoot_or_dev|p_bot_target_dev|p_top_at_target_below_nominal):", reason):
        return True
    if re.match(r"^achieved_pressure_(top|bot|mean)_mismatch:", reason):
        return True
    if re.search(r"_(fv_not_converged|non_percolating|recontact_after_detach)$", reason):
        return True
    return False


def _extract_tau2_for_percolation(vl, tag, reasons):
    """Validate tau2_bulk_fv strictly according to se_percolating (W1C-R3-01).

    - se_percolating is True  -> tau2_bulk_fv must be a finite strictly positive float (> 0); <= 0 / missing / invalid -> TECH_ERROR.
    - se_percolating is False -> tau2_bulk_fv must be None (valid converged non-percolating state -> SCIENTIFIC_HOLD, never TECH_ERROR).
    - se_percolating non-bool -> TECH_ERROR already emitted by common QC / arm verifier.
    """
    if not isinstance(vl, dict):
        return None
    perc = vl.get("se_percolating")
    if perc is True:
        val = _extract_finite_float(vl, "tau2_bulk_fv", f"{tag}.voxel_load", reasons)
        if val is not None and val <= 0.0:
            reasons.append(f"nonpositive:{tag}.voxel_load.tau2_bulk_fv={val}")
            return None
        return val
    if perc is False:
        if "tau2_bulk_fv" not in vl:
            reasons.append(f"missing:{tag}.voxel_load.tau2_bulk_fv")
            return None
        if vl.get("tau2_bulk_fv") is not None:
            reasons.append(f"invalid_nonpercolating_tau2_not_null:{tag}.voxel_load.tau2_bulk_fv={vl.get('tau2_bulk_fv')!r}")
        return None
    return None


def _check_springback_consistency(tag, arm, reasons):
    """Recompute springback_pct from saved bed heights within exact producer rounding interval (W1C-R3-02).

    Producer writes z_bed_load_um & z_bed_unload_um rounded to 4 decimals (+/-5e-5 um) and
    springback_pct = round(100 * (z_ul - z_load) / max(z_load, 1e-6), 3) (+/-5e-4 %).
    """
    z_load = _extract_finite_float(arm, "z_bed_load_um", tag, reasons)
    z_ul = _extract_finite_float(arm, "z_bed_unload_um", tag, reasons)
    sb = _extract_finite_float(arm, "springback_pct", tag, reasons)
    if z_load is not None and z_load <= 0.0:
        reasons.append(f"nonpositive:{tag}.z_bed_load_um={z_load}")
        z_load = None
    if z_ul is not None and z_ul <= 0.0:
        reasons.append(f"nonpositive:{tag}.z_bed_unload_um={z_ul}")
        z_ul = None
    if z_load is not None and z_ul is not None and sb is not None:
        dl = _dec_num(z_load)
        du = _dec_num(z_ul)
        ds = _dec_num(sb)
        eps_z = Decimal("0.00005")
        eps_s = Decimal("0.00051")
        corners = [
            ((du_c - dl_c) / dl_c) * Decimal("100")
            for du_c in (du - eps_z, du + eps_z)
            for dl_c in (max(dl - eps_z, Decimal("1e-6")), max(dl + eps_z, Decimal("1e-6")))
        ]
        spr_lo = min(corners) - eps_s
        spr_hi = max(corners) + eps_s
        if not (spr_lo <= ds <= spr_hi):
            spr_nom = float(((du - dl) / dl) * Decimal("100"))
            reasons.append(
                f"{tag}_springback_vs_heights_mismatch:receipt={sb:.3f}_recomp={spr_nom:.3f}_zload={z_load:.4f}_zul={z_ul:.4f}"
            )
    return sb


def _classify_wave1c_fail_reasons(reasons):
    """Partition evaluator fail_reasons into technical_error_reasons vs scientific_hold_reasons (W1C-R2-B)."""
    tech = []
    sci = []
    for r in reasons:
        if _is_scientific_hold_reason(r):
            sci.append(r)
        else:
            tech.append(r)
    if not reasons:
        cls = "GO"
    elif tech:
        cls = "TECH_ERROR"
    else:
        cls = "SCIENTIFIC_HOLD"
    return cls, tech, sci


def _check_arm_common_qc(tag, arm, reasons):
    """Fail-closed per-arm QC & strict boolean/int typing shared by SELECT_3WAY and grid/shift gates (R1-06/R1-07/W1C-R2-B/E)."""
    _check_arm_scope_labels(tag, arm, reasons)
    v_dict = arm.get("verdict")
    if not isinstance(v_dict, dict) or v_dict.get("u4_real_load_verified") is not True:
        reasons.append(f"{tag}_u4_failed")
    if not _is_strict_nonneg_int(arm.get("nonfinite_count"), expected=0):
        reasons.append(f"{tag}_nonfinite_count_nonzero")
    if arm.get("detached") is not True:
        reasons.append(f"{tag}_not_detached")
    if arm.get("detach_stabilization_complete") is not True:
        reasons.append(f"{tag}_detach_stabilization_incomplete")
    rcd = arm.get("recontact_after_detach")
    if not isinstance(rcd, bool):
        reasons.append(f"invalid:{tag}.recontact_after_detach")
    elif rcd is True:
        reasons.append(f"{tag}_recontact_after_detach")
    ke_am = _extract_finite_float(arm, "ke_am_over_wext_target", tag, reasons)
    ke_se = _extract_finite_float(arm, "ke_se_over_wext_target", tag, reasons)
    if ke_am is not None:
        d_kam = _dec_num(ke_am)
        if d_kam < Decimal("0"):
            reasons.append(f"{tag}_ke_am_over_wext_negative={ke_am:.6f}_out_of_[0,0.01)")
        elif d_kam >= Decimal("0.01"):
            reasons.append(f"{tag}_ke_am_over_wext={ke_am:.6f}_out_of_[0,0.01)")
    if ke_se is not None:
        d_kse = _dec_num(ke_se)
        if d_kse < Decimal("0"):
            reasons.append(f"{tag}_ke_se_over_wext_negative={ke_se:.6f}_out_of_[0,0.01)")
        elif d_kse >= Decimal("0.01"):
            reasons.append(f"{tag}_ke_se_over_wext={ke_se:.6f}_out_of_[0,0.01)")
    vl = arm.get("voxel_load")
    if not isinstance(vl, dict):
        reasons.append(f"missing:{tag}.voxel_load")
    else:
        fvc = vl.get("fv_converged")
        if not isinstance(fvc, bool):
            reasons.append(f"invalid:{tag}.voxel_load.fv_converged")
        elif fvc is False:
            reasons.append(f"{tag}_fv_not_converged")
        sep = vl.get("se_percolating")
        if not isinstance(sep, bool):
            reasons.append(f"invalid:{tag}.voxel_load.se_percolating")
        elif sep is False:
            reasons.append(f"{tag}_non_percolating")
        if not _is_strict_nonneg_int(vl.get("downsample_used"), expected=1):
            reasons.append(f"{tag}_downsample_not_1")
        if vl.get("contact_operator") != COMMON_CONTACT_OPERATOR_ID:
            reasons.append(f"{tag}_non_common_contact_operator")
        if "contact_area_role" in vl and vl.get("contact_area_role") != "diagnostic_only":
            reasons.append(f"{tag}_invalid_contact_area_role:{vl.get('contact_area_role')!r}")
        if vl.get("se_grain_ids_valid") is not True:
            reasons.append(f"{tag}_se_grain_ids_invalid")
        ar_val = _extract_finite_float(vl, "a_real_over_a_am", f"{tag}.voxel_load", reasons)
        if ar_val is not None and not (0.0 <= ar_val <= 1.0):
            reasons.append(f"out_of_range:{tag}.voxel_load.a_real_over_a_am={ar_val}")
    return vl if isinstance(vl, dict) else {}


def _check_physical_grid_match(a_tag, a_vl, b_tag, b_vl, reasons):
    """Verify dx_um and lateral vox_grid[:2] match across compared arms (R1-06)."""
    dx_a = _extract_finite_float(a_vl, "dx_um", f"{a_tag}.voxel_load", reasons)
    dx_b = _extract_finite_float(b_vl, "dx_um", f"{b_tag}.voxel_load", reasons)
    if dx_a is not None and dx_b is not None:
        if dx_a <= 0.0 or dx_b <= 0.0 or abs(dx_a - dx_b) > 1e-6:
            reasons.append(f"grid_dx_mismatch:{a_tag}_vs_{b_tag}")
    vg_a = a_vl.get("vox_grid")
    vg_b = b_vl.get("vox_grid")
    if not (isinstance(vg_a, (list, tuple)) and len(vg_a) == 3 and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in vg_a)):
        reasons.append(f"invalid:{a_tag}.voxel_load.vox_grid")
    if not (isinstance(vg_b, (list, tuple)) and len(vg_b) == 3 and all(_is_strict_nonneg_int(x) and int(x) > 0 for x in vg_b)):
        reasons.append(f"invalid:{b_tag}.voxel_load.vox_grid")
    if (
        isinstance(vg_a, (list, tuple)) and len(vg_a) == 3
        and isinstance(vg_b, (list, tuple)) and len(vg_b) == 3
        and [int(vg_a[0]), int(vg_a[1])] != [int(vg_b[0]), int(vg_b[1])]
    ):
        reasons.append(f"vox_grid_xy_mismatch:{a_tag}_vs_{b_tag}")


def _check_same_model_contact_params(a_tag, a_rec, b_tag, b_rec, reasons):
    """Verify model-specific contact parameters match across same-model pairs (hertz_e_rest, beta_pos, R1-06/R1-07)."""
    mod = a_rec.get("am_model")
    if mod == "hertz_rigid":
        ea = _extract_finite_float(a_rec, "hertz_e_rest", a_tag, reasons)
        eb = _extract_finite_float(b_rec, "hertz_e_rest", b_tag, reasons)
        if ea is not None and not (0.0 < ea <= 1.0):
            reasons.append(f"invalid:{a_tag}.hertz_e_rest")
        if eb is not None and not (0.0 < eb <= 1.0):
            reasons.append(f"invalid:{b_tag}.hertz_e_rest")
        if ea is not None and eb is not None and abs(ea - eb) > 1e-9:
            reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.hertz_e_rest")
    if mod in ("hard_rigid", "hertz_rigid") and ("beta_pos" in a_rec or "beta_pos" in b_rec):
        ba = _extract_finite_float(a_rec, "beta_pos", a_tag, reasons)
        bb = _extract_finite_float(b_rec, "beta_pos", b_tag, reasons)
        if ba is not None and ba < 0.0:
            reasons.append(f"invalid:{a_tag}.beta_pos")
        if bb is not None and bb < 0.0:
            reasons.append(f"invalid:{b_tag}.beta_pos")
        if ba is not None and bb is not None and abs(ba - bb) > 1e-9:
            reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.beta_pos")


def evaluate_3way_selection_verdict(res_cand, res_oracle, res_cand_vhalf=None):
    """Pre-registered fail-closed pairwise 3-way model-selection gate (R1-01/R1-06/R1-10).

    Requires ALL THREE valid receipts (cand in {hard_rigid, hertz_rigid}, oracle == full_mpm,
    cand_vhalf matching cand at half platen_mach), verifies internal solver-vs-voxel grid consistency
    and exact height-witness rounding-interval intersection per arm, pair identity parity, strict
    boolean/int QC fields, finiteness of all observables, common contact operator, ds==1, SE grain ID
    integrity, quasi-static KE/W_ext < 0.01, clean detach & stabilization, and exact Decimal strict
    '<' inequalities on the gated observables: phi_at_target (<0.01), f_am_top_at_target (<0.05),
    tau2_bulk_fv (<5%), and vhalf_rel_phi (<1%). Per Codex R6-A01, a_real_over_a_am is explicitly
    restricted to diagnostic_only (contact_area_gated=False, reported as d_areal_abs_diagnostic)
    because 6c/8c occupancy cannot separate zero-gap contact from curved/sloped < h_sub exterior gaps.
    """
    reasons = []
    if not isinstance(res_cand, dict):
        return dict(model_selection_go=False, contact_area_gated=False, contact_area_role="diagnostic_only", fail_reasons=["missing_cand"])
    if not isinstance(res_oracle, dict):
        return dict(model_selection_go=False, contact_area_gated=False, contact_area_role="diagnostic_only", fail_reasons=["missing_oracle"])
    if not isinstance(res_cand_vhalf, dict):
        reasons.append("missing_cand_vhalf")

    # Role & model enum enforcement BEFORE quantitative thresholds (R1-06)
    cand_model = res_cand.get("am_model")
    oracle_model = res_oracle.get("am_model")
    if cand_model not in ("hard_rigid", "hertz_rigid"):
        reasons.append(f"cand_am_model_invalid:{cand_model!r}")
    if oracle_model != "full_mpm":
        reasons.append("oracle_am_model_not_full_mpm")
    if cand_model == oracle_model:
        reasons.append("cand_and_oracle_same_am_model")

    vc = _check_arm_common_qc("cand", res_cand, reasons)
    vo = _check_arm_common_qc("oracle", res_oracle, reasons)
    vvh = _check_arm_common_qc("cand_vhalf", res_cand_vhalf, reasons) if isinstance(res_cand_vhalf, dict) else {}

    # Internal solver-grid vs voxel_load consistency + explicit origin shift on ALL 3 arms (R1-06/R1-07)
    _check_arm_grid_internal_consistency("cand", res_cand, vc, reasons)
    _check_arm_grid_internal_consistency("oracle", res_oracle, vo, reasons)
    sh_c = _parse_explicit_receipt_shift_dx(res_cand, "cand", reasons)
    sh_o = _parse_explicit_receipt_shift_dx(res_oracle, "oracle", reasons)
    if isinstance(res_cand_vhalf, dict):
        _check_arm_grid_internal_consistency("cand_vhalf", res_cand_vhalf, vvh, reasons)
        sh_vh = _parse_explicit_receipt_shift_dx(res_cand_vhalf, "cand_vhalf", reasons)
    else:
        sh_vh = None

    if vo.get("am_vox_source") != "deformed_mpm_points":
        reasons.append("oracle_missing_deformed_am_voxelization_R1_01")
    if vc.get("am_vox_source") != "common_subcell_rigid_spheres":
        reasons.append("cand_unexpected_am_vox_source")

    # Pair identity checks: cand vs oracle, and cand vs cand_vhalf
    def _check_identity(a_tag, a_rec, a_vl, a_sh, b_tag, b_rec, b_vl, b_sh, check_same_model=False):
        for k in ("pack_sha256", "seed", "box_um", "cells_per_d_se"):
            va, vb = a_rec.get(k), b_rec.get(k)
            if va is None or vb is None or va != vb:
                reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.{k}")
        if a_sh is not None and b_sh is not None and any(abs(a_sh[i] - b_sh[i]) > 1e-6 for i in range(3)):
            reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.grid_origin_shift_dx")
        if check_same_model:
            if a_rec.get("am_model") != b_rec.get("am_model"):
                reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.am_model")
            else:
                _check_same_model_contact_params(a_tag, a_rec, b_tag, b_rec, reasons)
        for k in (
            "d_am_um", "d_se_um", "mu_se_se", "mu_am_se", "mu_am_am",
            "target_gpa", "damp_load_dev_zeta", "damp_unload_zeta",
        ):
            fa = _extract_finite_float(a_rec, k, a_tag, reasons)
            fb = _extract_finite_float(b_rec, k, b_tag, reasons)
            if fa is not None and fb is not None and abs(fa - fb) > 1e-9:
                reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.{k}")
        for mk in ("e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "nu_am"):
            if mk in a_rec or mk in b_rec:
                ma = _extract_finite_float(a_rec, mk, a_tag, reasons)
                mb = _extract_finite_float(b_rec, mk, b_tag, reasons)
                if ma is not None and mb is not None and abs(ma - mb) > 1e-9:
                    reasons.append(f"pair_identity_mismatch:{a_tag}_vs_{b_tag}.{mk}")
        _check_physical_grid_match(a_tag, a_vl, b_tag, b_vl, reasons)

    # Production loading baseline requires damp_load_dev_zeta == 0.0 (DEV02 is diagnostic-only, R1-05/R1-06)
    for dtag, drec in (("cand", res_cand), ("oracle", res_oracle), ("cand_vhalf", res_cand_vhalf)):
        if isinstance(drec, dict):
            dz = _extract_finite_float(drec, "damp_load_dev_zeta", dtag, reasons)
            if dz is not None and abs(dz) > 1e-12:
                reasons.append(f"diagnostic_load_damping_not_production:{dtag}.damp_load_dev_zeta={dz}")

    _check_identity("cand", res_cand, vc, sh_c, "oracle", res_oracle, vo, sh_o, check_same_model=False)
    pm_c = _extract_finite_float(res_cand, "platen_mach", "cand", reasons)
    pm_o = _extract_finite_float(res_oracle, "platen_mach", "oracle", reasons)
    if pm_c is not None and pm_o is not None and abs(pm_c - pm_o) > 1e-9:
        reasons.append("pair_identity_mismatch:cand_vs_oracle.platen_mach")

    # Required finite positive physical wall speed v_wall on ALL 3 arms: cand == oracle, cand_vhalf == 0.5 * cand (R1-06)
    vw_c = _extract_finite_float(res_cand, "v_wall", "cand", reasons)
    vw_o = _extract_finite_float(res_oracle, "v_wall", "oracle", reasons)
    if vw_c is not None and vw_c <= 0.0:
        reasons.append("nonpositive:cand.v_wall")
        vw_c = None
    if vw_o is not None and vw_o <= 0.0:
        reasons.append("nonpositive:oracle.v_wall")
        vw_o = None
    if vw_c is not None and vw_o is not None and not _dec_rel_max_le(vw_c, vw_o, "0.0001"):
        reasons.append(f"pair_identity_mismatch:cand_vs_oracle.v_wall:{vw_c:.8g}_vs_{vw_o:.8g}")

    th_c = _extract_finite_float(res_cand, "t_hold_phys", "cand", reasons)
    th_o = _extract_finite_float(res_oracle, "t_hold_phys", "oracle", reasons)
    if th_c is not None and th_o is not None:
        if not _dec_rel_le(th_c, th_o, "0.005"):
            reasons.append(f"hold_time_mismatch:cand={th_c:.6f}_oracle={th_o:.6f}")

    if isinstance(res_cand_vhalf, dict):
        _check_identity("cand", res_cand, vc, sh_c, "cand_vhalf", res_cand_vhalf, vvh, sh_vh, check_same_model=True)
        pm_vh = _extract_finite_float(res_cand_vhalf, "platen_mach", "cand_vhalf", reasons)
        if pm_c is not None and pm_vh is not None:
            ratio = pm_vh / max(pm_c, 1e-12)
            if not (0.49 <= ratio <= 0.51):
                reasons.append(f"vhalf_platen_mach_ratio_invalid:{ratio:.4f}")
        vw_vh = _extract_finite_float(res_cand_vhalf, "v_wall", "cand_vhalf", reasons)
        if vw_vh is not None and vw_vh <= 0.0:
            reasons.append("nonpositive:cand_vhalf.v_wall")
            vw_vh = None
        if vw_c is not None and vw_vh is not None:
            v_ratio = vw_vh / vw_c
            if not (0.49 <= v_ratio <= 0.51):
                reasons.append(f"vhalf_v_wall_ratio_invalid:{v_ratio:.4f}")
        th_vh = _extract_finite_float(res_cand_vhalf, "t_hold_phys", "cand_vhalf", reasons)
        if th_vh is not None and th_o is not None:
            if not _dec_rel_le(th_vh, th_o, "0.005"):
                reasons.append(f"hold_time_mismatch:cand_vhalf={th_vh:.6f}_oracle={th_o:.6f}")
        if th_vh is not None and th_c is not None:
            if not _dec_rel_le(th_vh, th_c, "0.005"):
                reasons.append(f"hold_time_mismatch:cand_vhalf={th_vh:.6f}_cand={th_c:.6f}")

    # Quantitative observables (ALL strictly required and finite; exact Decimal '<' on gated metrics;
    # a_real_over_a_am structural finiteness/[0,1] bounds are enforced for ALL 3 arms in _check_arm_common_qc, R7-B01!)
    phi_c = _extract_finite_float(res_cand, "phi_at_target", "cand", reasons)
    phi_o = _extract_finite_float(res_oracle, "phi_at_target", "oracle", reasons)
    fam_c = _extract_finite_float(res_cand, "f_am_top_at_target", "cand", reasons)
    fam_o = _extract_finite_float(res_oracle, "f_am_top_at_target", "oracle", reasons)
    ar_c = vc.get("a_real_over_a_am") if isinstance(vc.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vc.get("a_real_over_a_am"), bool) and math.isfinite(float(vc.get("a_real_over_a_am"))) and (0.0 <= float(vc.get("a_real_over_a_am")) <= 1.0) else None
    ar_o = vo.get("a_real_over_a_am") if isinstance(vo.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vo.get("a_real_over_a_am"), bool) and math.isfinite(float(vo.get("a_real_over_a_am"))) and (0.0 <= float(vo.get("a_real_over_a_am")) <= 1.0) else None
    t_c = _extract_finite_float(vc, "tau2_bulk_fv", "cand.voxel_load", reasons)
    t_o = _extract_finite_float(vo, "tau2_bulk_fv", "oracle.voxel_load", reasons)

    d_phi = float(_dec_abs_diff(phi_c, phi_o)) if (phi_c is not None and phi_o is not None) else None
    d_fam = float(_dec_abs_diff(fam_c, fam_o)) if (fam_c is not None and fam_o is not None) else None
    d_areal = float(_dec_abs_diff(ar_c, ar_o)) if (ar_c is not None and ar_o is not None) else None
    rel_tau2 = None
    if t_c is not None and t_o is not None:
        if t_c <= 0.0 or t_o <= 0.0:
            reasons.append("tau2_nonpositive_or_nonpercolating")
        else:
            rel_tau2 = float(_dec_abs_diff(t_c, t_o) / _dec_num(t_o))
            if not _dec_rel_lt(t_c, t_o, "0.05"):
                reasons.append(f"rel_tau2={rel_tau2:.5f}>=0.05")

    # Exact Decimal strict '<' inequalities on gated observables (a_real_over_a_am is diagnostic-only, R6-A01!)
    if phi_c is not None and phi_o is not None and not _dec_abs_lt(phi_c, phi_o, "0.01"):
        reasons.append(f"d_phi={d_phi:.5f}>=0.01")
    if fam_c is not None and fam_o is not None and not _dec_abs_lt(fam_c, fam_o, "0.05"):
        reasons.append(f"d_fam={d_fam:.5f}>=0.05")

    vhalf_rel_phi = None
    if isinstance(res_cand_vhalf, dict):
        phi_vh = _extract_finite_float(res_cand_vhalf, "phi_at_target", "cand_vhalf", reasons)
        if phi_c is not None and phi_vh is not None:
            if phi_c <= 0.0:
                reasons.append("cand_phi_nonpositive")
            else:
                vhalf_rel_phi = float(_dec_abs_diff(phi_c, phi_vh) / _dec_num(phi_c))
                if not _dec_rel_lt(phi_vh, phi_c, "0.01"):
                    reasons.append(f"vhalf_rel_phi={vhalf_rel_phi:.5f}>=0.01")

    return dict(
        model_selection_go=(len(reasons) == 0),
        selection_gate_observables=["phi_at_target", "f_am_top_at_target", "tau2_bulk_fv", "vhalf_rel_phi"],
        diagnostic_only_observables=["a_real_over_a_am"],
        contact_area_gated=False,
        contact_area_role="diagnostic_only",
        d_phi_abs=round(d_phi, 5) if d_phi is not None else None,
        d_fam_abs=round(d_fam, 5) if d_fam is not None else None,
        d_areal_abs_diagnostic=round(d_areal, 5) if d_areal is not None else None,
        rel_tau2=round(rel_tau2, 5) if rel_tau2 is not None else None,
        vhalf_rel_phi=round(vhalf_rel_phi, 5) if vhalf_rel_phi is not None else None,
        fail_reasons=reasons,
    )


_HEX64_LOWER_RE = re.compile(r"\A[0-9a-f]{64}\Z")
_HEX64_ANYCASE_RE = re.compile(r"\A[0-9a-fA-F]{64}\Z")

WAVE1C_COMMON_SPEC = dict(
    am_model="full_mpm",
    am_vox_source="deformed_mpm_points",
    box_um=(20.0, 20.0, 18.0),
    d_am_um=6.0,
    d_se_um=1.0,
    target_gpa=0.30,
    mu_se_se=0.0,
    mu_am_am=0.25,
    e_se_gpa=22.06,
    nu_se=0.36,
    sigma_y_se_gpa=0.30,
    e_am_gpa=140.0,
    nu_am=0.25,
    damp_load_dev_zeta=0.0,
    damp_unload_zeta=0.05,
    k_am=4,
    k_se=8,
    n_fields=12,
)

# Registered §3 Wave 1C 9-arm table (Model 3 full_mpm qualification pack)
WAVE1C_REGISTERED_ARMS = {
    "w1c_m3_mu25_v010_s101": dict(mu_am_se=0.25, platen_mach=0.01, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu25_v005_s101": dict(mu_am_se=0.25, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu25_v0025_s101": dict(mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu00_v005_s101": dict(mu_am_se=0.0, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu00_v0025_s101": dict(mu_am_se=0.0, platen_mach=0.0025, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu25_v005_6c_sh05": dict(mu_am_se=0.25, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.5, 0.5, 0.5), seed=101),
    "w1c_m3_mu25_v005_8c": dict(mu_am_se=0.25, platen_mach=0.005, cells_per_d_se=8, shift_dx=(0.0, 0.0, 0.0), seed=101),
    "w1c_m3_mu25_v005_s202": dict(mu_am_se=0.25, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=202),
    "w1c_m3_mu25_v005_s303": dict(mu_am_se=0.25, platen_mach=0.005, cells_per_d_se=6, shift_dx=(0.0, 0.0, 0.0), seed=303),
}

# Registered Wave 1C EVAL_M3_QS pairs: role -> (arm_v_name, arm_vhalf_name, is_auxiliary)
WAVE1C_QS_REGISTERED_PAIRS = {
    "primary_mu25": ("w1c_m3_mu25_v005_s101", "w1c_m3_mu25_v0025_s101", False),
    "primary_mu00": ("w1c_m3_mu00_v005_s101", "w1c_m3_mu00_v0025_s101", False),
    "aux_mu25_v010_v005": ("w1c_m3_mu25_v010_s101", "w1c_m3_mu25_v005_s101", True),
}

WAVE1C_TARGET_PRESSURE_REL_TOL = "0.15"
WAVE1C_PAIR_PRESSURE_REL_TOL = "0.10"


def _validate_pack_sha256_strict(val, tag, reasons):
    """Validate canonical lowercase 64-hex SHA-256 and return 32-byte digest (W1C-R1-03).

    Rejects uppercase hex, trailing newlines, non-hex, and wrong lengths. For uppercase 64-hex,
    still returns the decoded 32-byte digest alongside recording the format failure so duplicate
    detection also fires simultaneously.
    """
    if not isinstance(val, str) or not val:
        reasons.append(f"missing:{tag}.pack_sha256")
        return None
    if len(val) == 64 and _HEX64_LOWER_RE.fullmatch(val):
        return bytes.fromhex(val)
    if len(val) == 64 and _HEX64_ANYCASE_RE.fullmatch(val):
        reasons.append(f"noncanonical_uppercase_pack_sha256:{tag}")
        return bytes.fromhex(val.lower())
    reasons.append(f"invalid_pack_sha256_format:{tag}")
    return None


def _check_field_counts_registered(tag, arm, reasons, *, require_wave1c=True):
    """Validate multi-field counts (k_am=4, k_se=8, n_fields=12 for Wave 1C full_mpm; W1C-R1-02)."""
    kam = arm.get("k_am")
    kse = arm.get("k_se")
    nf = arm.get("n_fields")
    if require_wave1c:
        if not _is_strict_nonneg_int(kam, expected=WAVE1C_COMMON_SPEC["k_am"]):
            reasons.append(f"{tag}_k_am_not_registered:{kam!r}!=4")
        if not _is_strict_nonneg_int(kse, expected=WAVE1C_COMMON_SPEC["k_se"]):
            reasons.append(f"{tag}_k_se_not_registered:{kse!r}!=8")
        if not _is_strict_nonneg_int(nf, expected=WAVE1C_COMMON_SPEC["n_fields"]):
            reasons.append(f"{tag}_n_fields_not_registered:{nf!r}!=12")
    else:
        for fk, fv in (("k_am", kam), ("k_se", kse), ("n_fields", nf)):
            if fk in arm and (not _is_strict_nonneg_int(fv) or int(fv) <= 0):
                reasons.append(f"invalid:{tag}.{fk}")
        if all(fk in arm for fk in ("k_am", "k_se", "n_fields")):
            if _is_strict_nonneg_int(kam) and _is_strict_nonneg_int(kse) and _is_strict_nonneg_int(nf):
                if int(kam) + int(kse) != int(nf):
                    reasons.append(f"{tag}_field_sum_mismatch:{kam}+{kse}!={nf}")


def _check_wave1c_registered_role(tag, arm, vl, expected_arm_name, reasons, *, require_exact_name=False):
    """Bind a Wave 1C receipt strictly to its registered §3 arm role (W1C-R1-02)."""
    spec = WAVE1C_REGISTERED_ARMS.get(expected_arm_name)
    if spec is None:
        reasons.append(f"{tag}_unknown_wave1c_role:{expected_arm_name!r}")
        return
    name_got = arm.get("name")
    if not isinstance(name_got, str) or not name_got.strip():
        reasons.append(f"missing:{tag}.name")
    elif require_exact_name and name_got != expected_arm_name:
        reasons.append(f"{tag}_name_mismatch:got={name_got!r}_expected={expected_arm_name!r}")
    elif name_got in WAVE1C_REGISTERED_ARMS and name_got != expected_arm_name:
        reasons.append(f"{tag}_registered_name_role_mismatch:got={name_got!r}_expected={expected_arm_name!r}")

    if arm.get("am_model") != WAVE1C_COMMON_SPEC["am_model"]:
        reasons.append(f"{tag}_am_model_not_registered:{arm.get('am_model')!r}!=full_mpm")
    if vl.get("am_vox_source") != WAVE1C_COMMON_SPEC["am_vox_source"]:
        reasons.append(f"{tag}_am_vox_source_not_registered:{vl.get('am_vox_source')!r}!=deformed_mpm_points")

    _check_field_counts_registered(tag, arm, reasons, require_wave1c=True)

    if not _is_strict_nonneg_int(arm.get("seed"), expected=spec["seed"]):
        reasons.append(f"{tag}_seed_not_registered:{arm.get('seed')!r}!={spec['seed']}")
    if not _is_strict_nonneg_int(arm.get("cells_per_d_se"), expected=spec["cells_per_d_se"]):
        reasons.append(f"{tag}_cells_not_registered:{arm.get('cells_per_d_se')!r}!={spec['cells_per_d_se']}")

    sh = _parse_explicit_receipt_shift_dx(arm, f"{tag}_role", [])
    if sh is not None and any(abs(sh[i] - spec["shift_dx"][i]) > 1e-6 for i in range(3)):
        reasons.append(f"{tag}_shift_not_registered:{sh}!={spec['shift_dx']}")

    box = arm.get("box_um")
    if not (
        isinstance(box, (list, tuple))
        and len(box) == 3
        and all(isinstance(v, (int, float)) and not isinstance(v, bool) and abs(float(v) - exp_v) <= 1e-6 for v, exp_v in zip(box, WAVE1C_COMMON_SPEC["box_um"]))
    ):
        reasons.append(f"{tag}_box_um_not_registered:{box!r}")

    for k, exp_v in (
        ("mu_am_se", spec["mu_am_se"]),
        ("platen_mach", spec["platen_mach"]),
        ("d_am_um", WAVE1C_COMMON_SPEC["d_am_um"]),
        ("d_se_um", WAVE1C_COMMON_SPEC["d_se_um"]),
        ("target_gpa", WAVE1C_COMMON_SPEC["target_gpa"]),
        ("mu_se_se", WAVE1C_COMMON_SPEC["mu_se_se"]),
        ("mu_am_am", WAVE1C_COMMON_SPEC["mu_am_am"]),
        ("e_se_gpa", WAVE1C_COMMON_SPEC["e_se_gpa"]),
        ("nu_se", WAVE1C_COMMON_SPEC["nu_se"]),
        ("sigma_y_se_gpa", WAVE1C_COMMON_SPEC["sigma_y_se_gpa"]),
        ("e_am_gpa", WAVE1C_COMMON_SPEC["e_am_gpa"]),
        ("nu_am", WAVE1C_COMMON_SPEC["nu_am"]),
        ("damp_load_dev_zeta", WAVE1C_COMMON_SPEC["damp_load_dev_zeta"]),
        ("damp_unload_zeta", WAVE1C_COMMON_SPEC["damp_unload_zeta"]),
    ):
        got_v = _extract_finite_float(arm, k, f"{tag}_role", reasons)
        if got_v is not None and abs(got_v - exp_v) > 1e-9:
            reasons.append(f"{tag}_{k}_not_registered:{got_v}!={exp_v}")

    # W1C-R2-C: verify absolute physical wall speed v_wall against compute_3way_physical_clock_schedule for this registered role!
    clk_exp = compute_3way_physical_clock_schedule(
        am_model=WAVE1C_COMMON_SPEC["am_model"],
        lx_um=WAVE1C_COMMON_SPEC["box_um"][0],
        d_se_um=WAVE1C_COMMON_SPEC["d_se_um"],
        cells_per_d_se=spec["cells_per_d_se"],
        e_se_gpa=WAVE1C_COMMON_SPEC["e_se_gpa"],
        nu_se=WAVE1C_COMMON_SPEC["nu_se"],
        e_am_gpa=WAVE1C_COMMON_SPEC["e_am_gpa"],
        nu_am=WAVE1C_COMMON_SPEC["nu_am"],
        platen_mach=spec["platen_mach"],
    )
    vw_exp = float(clk_exp["v_wall"])
    vw_got = _extract_finite_float(arm, "v_wall", f"{tag}_role", reasons)
    if vw_got is not None:
        if vw_got <= 0.0:
            reasons.append(f"nonpositive:{tag}_role.v_wall")
        elif not _dec_rel_max_le(vw_got, vw_exp, "0.0001"):
            reasons.append(f"{tag}_v_wall_not_registered:got={vw_got:.10g}_expected={vw_exp:.10g}")


def _check_arm_target_pressure_band(tag, arm, reasons, *, max_rel_dev=WAVE1C_TARGET_PRESSURE_REL_TOL):
    """Fail-closed achieved target-pressure band & trace-row consistency check (W1C-R1-04).

    Verifies that top & bottom plate achieved pressures at the load_target instant are finite,
    consistent with the recorded trace phase=='load_target' row, satisfy p_top >= target_gpa,
    and lie within strict Decimal relative band < max_rel_dev of nominal target_gpa.
    """
    tgt = _extract_finite_float(arm, "target_gpa", tag, reasons)
    pt = _extract_finite_float(arm, "p_top_at_target_gpa", tag, reasons)
    pb = _extract_finite_float(arm, "p_bot_at_target_gpa", tag, reasons)
    if tgt is None or tgt <= 0.0:
        if tgt is not None:
            reasons.append(f"nonpositive:{tag}.target_gpa")
        return None
    if pt is None or pb is None:
        return None
    d_tgt = _dec_num(tgt)
    d_pt = _dec_num(pt)
    d_pb = _dec_num(pb)
    if d_pt < d_tgt:
        reasons.append(f"{tag}_p_top_at_target_below_nominal:{pt:.5f}<{tgt:.5f}")
    if pb <= 0.0:
        reasons.append(f"nonpositive:{tag}.p_bot_at_target_gpa")
    if not _dec_rel_lt(pt, tgt, max_rel_dev):
        rel_pt = float(abs(d_pt - d_tgt) / d_tgt)
        reasons.append(f"{tag}_p_top_target_overshoot_or_dev:{pt:.5f}_vs_{tgt:.5f}_rel={rel_pt:.5f}>={max_rel_dev}")
    if not _dec_rel_lt(pb, tgt, max_rel_dev):
        rel_pb = float(abs(d_pb - d_tgt) / d_tgt)
        reasons.append(f"{tag}_p_bot_target_dev:{pb:.5f}_vs_{tgt:.5f}_rel={rel_pb:.5f}>={max_rel_dev}")

    tr = arm.get("trace")
    lt_rows = [row for row in tr if isinstance(row, dict) and row.get("phase") == "load_target"] if isinstance(tr, list) else []
    if not lt_rows:
        reasons.append(f"{tag}_missing_trace_load_target_row_for_pressure")
    else:
        row = lt_rows[-1]
        tr_pt = _extract_finite_float(row, "p_top_gpa", f"{tag}.trace.load_target", reasons)
        tr_pb = _extract_finite_float(row, "p_bot_gpa", f"{tag}.trace.load_target", reasons)
        if tr_pt is not None and _dec_abs_diff(tr_pt, pt) > Decimal("0.00002"):
            reasons.append(f"{tag}_p_top_trace_vs_receipt_mismatch:{tr_pt:.5f}_vs_{pt:.5f}")
        if tr_pb is not None and _dec_abs_diff(tr_pb, pb) > Decimal("0.00002"):
            reasons.append(f"{tag}_p_bot_trace_vs_receipt_mismatch:{tr_pb:.5f}_vs_{pb:.5f}")

    return dict(
        target_gpa=tgt,
        p_top_gpa=pt,
        p_bot_gpa=pb,
        p_mean_gpa=0.5 * (pt + pb),
    )


def _check_pair_achieved_pressure_parity(a_tag, pa, b_tag, pb, reasons, *, max_rel_diff=WAVE1C_PAIR_PRESSURE_REL_TOL):
    """Fail-closed inter-arm achieved target-pressure parity check (W1C-R1-04)."""
    if pa is None or pb is None:
        return None
    tgt = pa["target_gpa"]
    d_tgt = _dec_num(tgt)
    d_tol = Decimal(str(max_rel_diff))
    d_pt_rel = abs(_dec_num(pa["p_top_gpa"]) - _dec_num(pb["p_top_gpa"])) / d_tgt
    d_pb_rel = abs(_dec_num(pa["p_bot_gpa"]) - _dec_num(pb["p_bot_gpa"])) / d_tgt
    d_pm_rel = abs(_dec_num(pa["p_mean_gpa"]) - _dec_num(pb["p_mean_gpa"])) / d_tgt
    if not (d_pt_rel < d_tol):
        reasons.append(
            f"achieved_pressure_top_mismatch:{a_tag}={pa['p_top_gpa']:.5f}_vs_{b_tag}={pb['p_top_gpa']:.5f}_rel={float(d_pt_rel):.5f}>={max_rel_diff}"
        )
    if not (d_pb_rel < d_tol):
        reasons.append(
            f"achieved_pressure_bot_mismatch:{a_tag}={pa['p_bot_gpa']:.5f}_vs_{b_tag}={pb['p_bot_gpa']:.5f}_rel={float(d_pb_rel):.5f}>={max_rel_diff}"
        )
    if not (d_pm_rel < d_tol):
        reasons.append(
            f"achieved_pressure_mean_mismatch:{a_tag}={pa['p_mean_gpa']:.5f}_vs_{b_tag}={pb['p_mean_gpa']:.5f}_rel={float(d_pm_rel):.5f}>={max_rel_diff}"
        )
    return dict(
        d_p_top_rel_target=round(float(d_pt_rel), 5),
        d_p_bot_rel_target=round(float(d_pb_rel), 5),
        d_p_mean_rel_target=round(float(d_pm_rel), 5),
    )


def verify_wave1c_arm_bundle(arm_name, json_path, npz_path):
    """Fail-closed technical & identity verifier for one Wave 1C arm (JSON + NPZ SHA-256/metadata/height cross-binding & role required observables; W1C-R1-01..03, W1C-R2-A/B/C/D/E)."""
    reasons = []
    if arm_name not in WAVE1C_REGISTERED_ARMS:
        return dict(verified=False, arm_name=arm_name, fail_reasons=[f"unregistered_arm_name:{arm_name!r}"])
    spec = WAVE1C_REGISTERED_ARMS[arm_name]
    jp = Path(json_path)
    np_p = Path(npz_path)
    if not jp.is_file() or jp.stat().st_size == 0:
        reasons.append("missing_or_empty_json")
    if not np_p.is_file() or np_p.stat().st_size == 0:
        reasons.append("missing_or_empty_npz")
    if reasons:
        return dict(verified=False, arm_name=arm_name, fail_reasons=reasons)

    try:
        arm = json.loads(jp.read_text(encoding="utf-8"))
    except Exception as exc:
        return dict(verified=False, arm_name=arm_name, fail_reasons=[f"corrupt_json:{exc}"])
    if not isinstance(arm, dict):
        return dict(verified=False, arm_name=arm_name, fail_reasons=["json_root_not_dict"])

    _check_arm_scope_labels("arm", arm, reasons)
    if arm.get("status") != "AM_3WAY_PASS":
        reasons.append(f"arm_status_not_pass:{arm.get('status')!r}")
    v_dict = arm.get("verdict")
    if not isinstance(v_dict, dict) or v_dict.get("u4_real_load_verified") is not True:
        reasons.append("u4_real_load_verified_not_true")
    if not _is_strict_nonneg_int(arm.get("nonfinite_count"), expected=0):
        reasons.append("nonfinite_count_nonzero")
    if arm.get("reached_target") is not True:
        reasons.append("reached_target_not_true")
    if arm.get("detached") is not True:
        reasons.append("not_detached")
    if arm.get("detach_stabilization_complete") is not True:
        reasons.append("detach_stabilization_incomplete")
    if not isinstance(arm.get("recontact_after_detach"), bool):
        reasons.append("invalid:arm.recontact_after_detach")

    vl = arm.get("voxel_load")
    if not isinstance(vl, dict):
        reasons.append("missing:voxel_load")
        vl = {}
    else:
        if not _is_strict_nonneg_int(vl.get("downsample_used"), expected=1):
            reasons.append("downsample_not_1")
        if vl.get("contact_operator") != COMMON_CONTACT_OPERATOR_ID:
            reasons.append("non_common_contact_operator")
        if "contact_area_role" in vl and vl.get("contact_area_role") != "diagnostic_only":
            reasons.append(f"arm_invalid_contact_area_role:{vl.get('contact_area_role')!r}")
        if not isinstance(vl.get("fv_converged"), bool):
            reasons.append("invalid:arm.voxel_load.fv_converged")
        if not isinstance(vl.get("se_percolating"), bool):
            reasons.append("invalid:arm.voxel_load.se_percolating")
        if vl.get("se_grain_ids_valid") is not True:
            reasons.append("arm_se_grain_ids_invalid")
        ar_val = _extract_finite_float(vl, "a_real_over_a_am", "arm.voxel_load", reasons)
        if ar_val is not None and not (0.0 <= ar_val <= 1.0):
            reasons.append(f"out_of_range:arm.voxel_load.a_real_over_a_am={ar_val}")
        _extract_tau2_for_percolation(vl, "arm", reasons)

    _check_wave1c_registered_role("arm", arm, vl, arm_name, reasons, require_exact_name=True)
    _check_arm_grid_internal_consistency("arm", arm, vl, reasons)
    _parse_explicit_receipt_shift_dx(arm, "arm", reasons)
    sha_bytes = _validate_pack_sha256_strict(arm.get("pack_sha256"), "arm", reasons)

    # W1C-R2-B / W1C-R3-02: validate ALL required observables, exact springback vs heights, & trace load_target row BEFORE skip!
    for fk in (
        "phi_at_target", "f_am_top_at_target", "p_top_at_target_gpa", "p_bot_at_target_gpa",
        "ke_am_over_wext_target", "ke_se_over_wext_target",
        "t_hold_phys", "v_wall", "z_floor_box", "z_after_load_box", "z_lid_load_target_um",
    ):
        _extract_finite_float(arm, fk, "arm", reasons)
    _check_springback_consistency("arm", arm, reasons)
    if not _is_strict_nonneg_int(arm.get("load_target_nz_expected")) or int(arm.get("load_target_nz_expected", 0)) <= 0:
        reasons.append("invalid:arm.load_target_nz_expected")
    for ke_k in ("ke_am_over_wext_target", "ke_se_over_wext_target"):
        ke_v = arm.get(ke_k)
        if isinstance(ke_v, (int, float)) and not isinstance(ke_v, bool) and math.isfinite(float(ke_v)) and float(ke_v) < 0.0:
            reasons.append(f"arm_{ke_k}_negative:{ke_v}")
    # Trace load_target row presence & exact Decimal <= 2e-5 parity with receipt (W1C-R2-B/D)
    tr = arm.get("trace")
    lt_rows = [row for row in tr if isinstance(row, dict) and row.get("phase") == "load_target"] if isinstance(tr, list) else []
    if not lt_rows:
        reasons.append("arm_missing_trace_load_target_row_for_pressure")
    else:
        row_lt = lt_rows[-1]
        tr_pt = _extract_finite_float(row_lt, "p_top_gpa", "arm.trace.load_target", reasons)
        tr_pb = _extract_finite_float(row_lt, "p_bot_gpa", "arm.trace.load_target", reasons)
        pt_rec = arm.get("p_top_at_target_gpa")
        pb_rec = arm.get("p_bot_at_target_gpa")
        if tr_pt is not None and isinstance(pt_rec, (int, float)) and not isinstance(pt_rec, bool) and math.isfinite(float(pt_rec)):
            if _dec_abs_diff(tr_pt, float(pt_rec)) > Decimal("0.00002"):
                reasons.append(f"arm_p_top_trace_vs_receipt_mismatch:{tr_pt:.5f}_vs_{float(pt_rec):.5f}")
        if tr_pb is not None and isinstance(pb_rec, (int, float)) and not isinstance(pb_rec, bool) and math.isfinite(float(pb_rec)):
            if _dec_abs_diff(tr_pb, float(pb_rec)) > Decimal("0.00002"):
                reasons.append(f"arm_p_bot_trace_vs_receipt_mismatch:{tr_pb:.5f}_vs_{float(pb_rec):.5f}")

    # W1C-R2-A: cryptographic SHA-256 binding between arm receipt JSON and saved state NPZ on disk!
    rec_npz_sha = arm.get("state_npz_sha256")
    actual_npz_sha = _sha256_file_hex(np_p)
    if not isinstance(rec_npz_sha, str) or not rec_npz_sha:
        reasons.append("missing:arm.state_npz_sha256")
    elif not (len(rec_npz_sha) == 64 and _HEX64_LOWER_RE.fullmatch(rec_npz_sha)):
        reasons.append("invalid_state_npz_sha256_format:arm")
    elif rec_npz_sha != actual_npz_sha:
        reasons.append(f"npz_sha256_mismatch:receipt={rec_npz_sha[:16]}_disk={actual_npz_sha[:16]}")

    # NPZ readability, required keys, finiteness & strict metadata/height cross-binding to JSON (W1C-R2-A / W1C-R3-02)
    req_npz_keys = (
        "se_pts_load", "se_pts_ul", "se_gids", "am_pts_load", "am_pts_ul",
        "sid_vox_load", "vox_se_gid_load", "pack_sha256", "seed", "am_model",
        "grid_origin_shift_dx", "nx", "ny",
        "arm_name", "mu_am_se", "platen_mach", "cells_per_d_se",
        "z_after_load", "z_floor_box", "z_bed_load_um", "z_bed_ul_um", "dx", "lx_um", "ly_um", "lz_um",
    )
    try:
        with np.load(np_p, allow_pickle=False) as zf:
            missing_k = [k for k in req_npz_keys if k not in zf.files]
            if missing_k:
                reasons.append(f"npz_missing_keys:{','.join(missing_k)}")
            else:
                npz_arm_name = str(np.asarray(zf["arm_name"]).reshape(-1)[0])
                if npz_arm_name != arm_name:
                    reasons.append(f"npz_vs_role_arm_name_mismatch:{npz_arm_name!r}!={arm_name!r}")
                npz_mu = float(np.asarray(zf["mu_am_se"]).reshape(-1)[0])
                if not math.isfinite(npz_mu) or abs(npz_mu - float(spec["mu_am_se"])) > 1e-9:
                    reasons.append(f"npz_vs_role_mu_am_se_mismatch:{npz_mu!r}!={spec['mu_am_se']}")
                npz_mach = float(np.asarray(zf["platen_mach"]).reshape(-1)[0])
                if not math.isfinite(npz_mach) or abs(npz_mach - float(spec["platen_mach"])) > 1e-9:
                    reasons.append(f"npz_vs_role_platen_mach_mismatch:{npz_mach!r}!={spec['platen_mach']}")
                npz_cells = int(np.asarray(zf["cells_per_d_se"]).reshape(-1)[0])
                if npz_cells != int(spec["cells_per_d_se"]):
                    reasons.append(f"npz_vs_role_cells_mismatch:{npz_cells}!={spec['cells_per_d_se']}")
                npz_zal = float(np.asarray(zf["z_after_load"]).reshape(-1)[0])
                j_zal = arm.get("z_after_load_box")
                if not math.isfinite(npz_zal) or (isinstance(j_zal, (int, float)) and not isinstance(j_zal, bool) and abs(npz_zal - float(j_zal)) > 2e-6):
                    reasons.append(f"npz_vs_json_z_after_load_mismatch:{npz_zal:.8f}_vs_{j_zal!r}")
                npz_zf = float(np.asarray(zf["z_floor_box"]).reshape(-1)[0])
                j_zf = arm.get("z_floor_box")
                if not math.isfinite(npz_zf) or (isinstance(j_zf, (int, float)) and not isinstance(j_zf, bool) and abs(npz_zf - float(j_zf)) > 2e-6):
                    reasons.append(f"npz_vs_json_z_floor_box_mismatch:{npz_zf:.8f}_vs_{j_zf!r}")
                npz_zbl = float(np.asarray(zf["z_bed_load_um"]).reshape(-1)[0])
                j_zbl = arm.get("z_bed_load_um")
                if not math.isfinite(npz_zbl) or npz_zbl <= 0.0:
                    reasons.append("npz_invalid_z_bed_load_um")
                elif isinstance(j_zbl, (int, float)) and not isinstance(j_zbl, bool) and math.isfinite(float(j_zbl)):
                    if _dec_abs_diff(npz_zbl, float(j_zbl)) > Decimal("0.000051"):
                        reasons.append(f"npz_vs_json_z_bed_load_um_mismatch:{npz_zbl:.6f}_vs_{float(j_zbl):.6f}")
                npz_zbu = float(np.asarray(zf["z_bed_ul_um"]).reshape(-1)[0])
                j_zbu = arm.get("z_bed_unload_um")
                if not math.isfinite(npz_zbu) or npz_zbu <= 0.0:
                    reasons.append("npz_invalid_z_bed_ul_um")
                elif isinstance(j_zbu, (int, float)) and not isinstance(j_zbu, bool) and math.isfinite(float(j_zbu)):
                    if _dec_abs_diff(npz_zbu, float(j_zbu)) > Decimal("0.000051"):
                        reasons.append(f"npz_vs_json_z_bed_unload_um_mismatch:{npz_zbu:.6f}_vs_{float(j_zbu):.6f}")
                j_sb = arm.get("springback_pct")
                if (
                    math.isfinite(npz_zbl) and npz_zbl > 0.0
                    and math.isfinite(npz_zbu) and npz_zbu > 0.0
                    and isinstance(j_sb, (int, float)) and not isinstance(j_sb, bool) and math.isfinite(float(j_sb))
                ):
                    recomp_npz_sb = ((npz_zbu - npz_zbl) / max(npz_zbl, 1e-6)) * 100.0
                    if _dec_abs_diff(recomp_npz_sb, float(j_sb)) > Decimal("0.00051"):
                        reasons.append(f"npz_vs_json_springback_pct_mismatch:npz={recomp_npz_sb:.4f}_vs_json={float(j_sb):.3f}")
                npz_box = [float(np.asarray(zf[bk]).reshape(-1)[0]) for bk in ("lx_um", "ly_um", "lz_um")]
                if any((not math.isfinite(v)) or abs(v - exp_v) > 1e-6 for v, exp_v in zip(npz_box, WAVE1C_COMMON_SPEC["box_um"])):
                    reasons.append(f"npz_vs_role_box_um_mismatch:{npz_box!r}")
                npz_sha = str(np.asarray(zf["pack_sha256"]).reshape(-1)[0])
                if sha_bytes is not None and npz_sha != arm.get("pack_sha256"):
                    reasons.append("npz_vs_json_pack_sha256_mismatch")
                npz_seed = int(np.asarray(zf["seed"]).reshape(-1)[0])
                if _is_strict_nonneg_int(arm.get("seed")) and npz_seed != int(arm["seed"]):
                    reasons.append(f"npz_vs_json_seed_mismatch:{npz_seed}!={arm['seed']}")
                npz_mod = str(np.asarray(zf["am_model"]).reshape(-1)[0])
                if npz_mod != arm.get("am_model"):
                    reasons.append(f"npz_vs_json_am_model_mismatch:{npz_mod!r}!={arm.get('am_model')!r}")
                npz_nx = int(np.asarray(zf["nx"]).reshape(-1)[0])
                npz_ny = int(np.asarray(zf["ny"]).reshape(-1)[0])
                g_rec = arm.get("grid")
                if isinstance(g_rec, (list, tuple)) and len(g_rec) == 3:
                    if [npz_nx, npz_ny] != [int(g_rec[0]), int(g_rec[1])]:
                        reasons.append(f"npz_vs_json_grid_xy_mismatch:{[npz_nx, npz_ny]}!={list(g_rec[:2])}")
                npz_sh = np.asarray(zf["grid_origin_shift_dx"], dtype=np.float64).reshape(-1)
                j_sh = arm.get("grid_origin_shift_dx")
                if len(npz_sh) != 3 or not np.all(np.isfinite(npz_sh)):
                    reasons.append("npz_invalid_grid_origin_shift_dx")
                elif isinstance(j_sh, (list, tuple)) and len(j_sh) == 3:
                    if not np.allclose(npz_sh, np.asarray(j_sh, dtype=np.float64), atol=1e-6):
                        reasons.append("npz_vs_json_grid_origin_shift_mismatch")
                vg = vl.get("vox_grid")
                sv_shape = list(zf["sid_vox_load"].shape)
                gid_shape = list(zf["vox_se_gid_load"].shape)
                if sv_shape != gid_shape:
                    reasons.append(f"npz_sid_vs_gid_shape_mismatch:{sv_shape}!={gid_shape}")
                if isinstance(vg, (list, tuple)) and len(vg) == 3 and sv_shape != [int(x) for x in vg]:
                    reasons.append(f"npz_vs_json_vox_grid_mismatch:{sv_shape}!={list(vg)}")
                se_l = np.asarray(zf["se_pts_load"])
                am_l = np.asarray(zf["am_pts_load"])
                if se_l.ndim != 2 or se_l.shape[1] != 3 or se_l.shape[0] <= 0 or not np.all(np.isfinite(se_l)):
                    reasons.append("npz_invalid_se_pts_load")
                if am_l.ndim != 2 or am_l.shape[1] != 3 or am_l.shape[0] <= 0 or not np.all(np.isfinite(am_l)):
                    reasons.append("npz_invalid_am_pts_load")
    except Exception as exc:
        reasons.append(f"corrupt_npz:{exc}")

    return dict(
        verified=(len(reasons) == 0),
        arm_name=arm_name,
        pack_sha256=arm.get("pack_sha256"),
        state_npz_sha256=actual_npz_sha,
        fail_reasons=reasons,
    )


def verify_wave1c_eval_output(kind, json_path, rc_observed):
    """Distinguish valid scientific GO/HOLD JSON from technical/schema/missing-field errors or crashed evaluators (W1C-R1-01/W1C-R2-B)."""
    jp = Path(json_path)
    if rc_observed not in (0, 1):
        return dict(ok=False, classification="TECH_ERROR", reason=f"unexpected_rc:{rc_observed}")
    if not jp.is_file() or jp.stat().st_size == 0:
        return dict(ok=False, classification="TECH_ERROR", reason="missing_or_empty_eval_json")
    try:
        obj = json.loads(jp.read_text(encoding="utf-8"))
    except Exception as exc:
        return dict(ok=False, classification="TECH_ERROR", reason=f"corrupt_eval_json:{exc}")
    if not isinstance(obj, dict):
        return dict(ok=False, classification="TECH_ERROR", reason="eval_json_not_dict")

    key_map = {
        "qs": ("quasistatic_verdict", "m3_quasistatic_go"),
        "grid_shift": ("grid_shift_verdict", "grid_shift_gate_go"),
        "seeds": ("multiseed_summary", "m3_multiseed_valid"),
        "analyze": ("analysis", "fv_converged"),
    }
    if kind not in key_map:
        return dict(ok=False, classification="TECH_ERROR", reason=f"unknown_eval_kind:{kind!r}")
    outer_k, bool_k = key_map[kind]
    inner = obj.get(outer_k)
    if not isinstance(inner, dict) or not isinstance(inner.get(bool_k), bool):
        return dict(ok=False, classification="TECH_ERROR", reason=f"missing_bool_verdict:{outer_k}.{bool_k}")
    passed = inner[bool_k]
    if passed and rc_observed != 0:
        return dict(ok=False, classification="TECH_ERROR", reason=f"verdict_true_but_rc_{rc_observed}")
    if (not passed) and rc_observed != 1:
        return dict(ok=False, classification="TECH_ERROR", reason=f"verdict_false_but_rc_{rc_observed}")

    if kind in ("qs", "grid_shift", "seeds"):
        oc = inner.get("outcome_class")
        tech_r = inner.get("technical_error_reasons")
        sci_r = inner.get("scientific_hold_reasons")
        if oc not in ("GO", "SCIENTIFIC_HOLD", "TECH_ERROR") or not isinstance(tech_r, list) or not isinstance(sci_r, list):
            return dict(ok=False, classification="TECH_ERROR", reason=f"missing_structured_outcome_class:{outer_k}")
        if oc == "TECH_ERROR" or len(tech_r) > 0:
            return dict(
                ok=False,
                classification="TECH_ERROR",
                reason=f"evaluator_technical_error:{tech_r[0] if tech_r else 'unspecified'}",
                verdict_key=f"{outer_k}.{bool_k}",
                verdict_value=passed,
                rc_observed=rc_observed,
                technical_error_reasons=tech_r,
                scientific_hold_reasons=sci_r,
            )
        if passed:
            if oc != "GO" or len(sci_r) > 0:
                return dict(ok=False, classification="TECH_ERROR", reason="inconsistent_go_outcome_class")
            return dict(
                ok=True,
                classification="GO",
                verdict_key=f"{outer_k}.{bool_k}",
                verdict_value=True,
                rc_observed=rc_observed,
            )
        if oc != "SCIENTIFIC_HOLD" or len(sci_r) == 0:
            return dict(ok=False, classification="TECH_ERROR", reason="inconsistent_scientific_hold_outcome_class")
        return dict(
            ok=True,
            classification="SCIENTIFIC_HOLD",
            verdict_key=f"{outer_k}.{bool_k}",
            verdict_value=False,
            rc_observed=rc_observed,
            scientific_hold_reasons=sci_r,
        )

    return dict(
        ok=True,
        classification=("GO" if passed else "SCIENTIFIC_HOLD"),
        verdict_key=f"{outer_k}.{bool_k}",
        verdict_value=passed,
        rc_observed=rc_observed,
    )


def evaluate_grid_and_shift_sensitivity(
    res_base,
    res_refined=None,
    res_shifted=None,
    *,
    expected_base_cells=6,
    expected_refined_cells=8,
    expected_base_shift_dx=(0.0, 0.0, 0.0),
    expected_shift_dx=(0.5, 0.5, 0.5),
    tol_phi_grid=0.01,
    tol_fam_grid=0.05,
    tol_tau2_grid=0.10,
    tol_phi_shift=0.005,
    tol_fam_shift=0.03,
    tol_tau2_shift=0.05,
    wave1c_m3_strict=False,
    require_exact_arm_names=False,
):
    """Pre-registered per-observable grid-refinement (6c->8c) and 0.5 dx origin-shift gate (R1-01/R1-07/R1-10).

    Requires BOTH refined (6->8c) AND shifted (0->0.5 dx) arms, verifies actual solver/voxel/tau grids,
    exact platen height-witness rounding-interval intersection, explicit 3-component grid_origin_shift_dx,
    full physics/friction/damping/contact-param/target_gpa/platen_mach/v_wall/hold-time/QC parity,
    positive finite tau2, and exact Decimal strict '<' tolerances on gated observables (phi_at_target,
    f_am_top_at_target, tau2_bulk_fv). Per Codex R6-A01, a_real_over_a_am is diagnostic-only
    (contact_area_gated=False, reported as d_areal_abs_diagnostic).
    """
    reasons = []
    if not isinstance(res_base, dict):
        return dict(
            grid_shift_gate_go=False,
            outcome_class="TECH_ERROR",
            technical_error_reasons=["missing_base"],
            scientific_hold_reasons=[],
            contact_area_gated=False,
            contact_area_role="diagnostic_only",
            fail_reasons=["missing_base"],
        )
    if not isinstance(res_refined, dict):
        reasons.append("missing_refined_arm_R1_07")
    if not isinstance(res_shifted, dict):
        reasons.append("missing_shifted_arm_R1_07")

    vb = _check_arm_common_qc("base", res_base, reasons)
    gb_meta = _check_arm_grid_internal_consistency("base", res_base, vb, reasons)
    base_shift = _parse_explicit_receipt_shift_dx(res_base, "base", reasons)
    exp_base_sh = parse_grid_origin_shift_dx(expected_base_shift_dx)
    exp_alt_sh = parse_grid_origin_shift_dx(expected_shift_dx)
    if base_shift is not None and any(abs(base_shift[i] - exp_base_sh[i]) > 1e-6 for i in range(3)):
        reasons.append(f"base_origin_shift_not_registered:{base_shift}")

    c_base = res_base.get("cells_per_d_se")
    if not _is_strict_nonneg_int(c_base, expected=expected_base_cells):
        reasons.append(f"base_cells_not_registered:{c_base!r}!={expected_base_cells}")

    base_sha_b = _validate_pack_sha256_strict(res_base.get("pack_sha256"), "base", reasons)
    _check_field_counts_registered("base", res_base, reasons, require_wave1c=wave1c_m3_strict)
    if res_base.get("am_model") == "full_mpm":
        if vb.get("am_vox_source") != "deformed_mpm_points":
            reasons.append("base_missing_deformed_am_voxelization")
    elif "am_vox_source" in vb and vb.get("am_vox_source") != "common_subcell_rigid_spheres":
        reasons.append(f"base_unexpected_am_vox_source:{vb.get('am_vox_source')!r}")

    base_p_meta = None
    if wave1c_m3_strict:
        _check_wave1c_registered_role("base", res_base, vb, "w1c_m3_mu25_v005_s101", reasons, require_exact_name=require_exact_arm_names)
        base_p_meta = _check_arm_target_pressure_band("base", res_base, reasons)
    if wave1c_m3_strict or any(k in res_base for k in ("springback_pct", "z_bed_load_um", "z_bed_unload_um")):
        _check_springback_consistency("base", res_base, reasons)

    def _compare_pair(tag, ref, vref, alt, tol_phi, tol_fam, tol_tau, expect_shift=False):
        valt = _check_arm_common_qc(tag, alt, reasons)
        galt_meta = _check_arm_grid_internal_consistency(tag, alt, valt, reasons)
        alt_sha_b = _validate_pack_sha256_strict(alt.get("pack_sha256"), tag, reasons)
        if base_sha_b is not None and alt_sha_b is not None and alt_sha_b != base_sha_b:
            reasons.append(f"{tag}_identity_mismatch:pack_sha256_digest")
        _check_field_counts_registered(tag, alt, reasons, require_wave1c=wave1c_m3_strict)
        for fk in ("k_am", "k_se", "n_fields"):
            if fk in ref or fk in alt:
                if ref.get(fk) != alt.get(fk):
                    reasons.append(f"{tag}_field_config_mismatch:{fk}:{ref.get(fk)!r}_vs_{alt.get(fk)!r}")
        if alt.get("am_model") == "full_mpm":
            if valt.get("am_vox_source") != "deformed_mpm_points":
                reasons.append(f"{tag}_missing_deformed_am_voxelization")
        elif "am_vox_source" in valt and valt.get("am_vox_source") != "common_subcell_rigid_spheres":
            reasons.append(f"{tag}_unexpected_am_vox_source:{valt.get('am_vox_source')!r}")
        alt_p_parity = None
        if wave1c_m3_strict:
            exp_role = "w1c_m3_mu25_v005_6c_sh05" if expect_shift else "w1c_m3_mu25_v005_8c"
            _check_wave1c_registered_role(tag, alt, valt, exp_role, reasons, require_exact_name=require_exact_arm_names)
            alt_p_meta = _check_arm_target_pressure_band(tag, alt, reasons)
            alt_p_parity = _check_pair_achieved_pressure_parity("base", base_p_meta, tag, alt_p_meta, reasons)
        if wave1c_m3_strict or any(k in alt for k in ("springback_pct", "z_bed_load_um", "z_bed_unload_um")):
            _check_springback_consistency(tag, alt, reasons)
        for k in ("pack_sha256", "seed", "box_um", "am_model"):
            if ref.get(k) is None or ref.get(k) != alt.get(k):
                reasons.append(f"{tag}_identity_mismatch:{k}")
        if ref.get("am_model") == alt.get("am_model"):
            _check_same_model_contact_params("base", ref, tag, alt, reasons)
        for k in (
            "d_am_um", "d_se_um", "mu_se_se", "mu_am_se", "mu_am_am",
            "target_gpa", "platen_mach", "damp_load_dev_zeta", "damp_unload_zeta",
        ):
            fr = _extract_finite_float(ref, k, f"{tag}.ref", reasons)
            fa = _extract_finite_float(alt, k, f"{tag}.alt", reasons)
            if fr is not None and fa is not None and abs(fr - fa) > 1e-9:
                reasons.append(f"{tag}_physics_mismatch:{k}")
        for mk in ("e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "nu_am"):
            if mk in ref or mk in alt:
                mr = _extract_finite_float(ref, mk, f"{tag}.ref", reasons)
                ma = _extract_finite_float(alt, mk, f"{tag}.alt", reasons)
                if mr is not None and ma is not None and abs(mr - ma) > 1e-9:
                    reasons.append(f"{tag}_physics_mismatch:{mk}")
        dz_r = _extract_finite_float(ref, "damp_load_dev_zeta", f"{tag}.ref", reasons)
        dz_a = _extract_finite_float(alt, "damp_load_dev_zeta", f"{tag}.alt", reasons)
        if dz_r is not None and abs(dz_r) > 1e-12:
            reasons.append(f"diagnostic_load_damping_not_production:{tag}.ref.damp_load_dev_zeta={dz_r}")
        if dz_a is not None and abs(dz_a) > 1e-12:
            reasons.append(f"diagnostic_load_damping_not_production:{tag}.alt.damp_load_dev_zeta={dz_a}")
        vw_r = _extract_finite_float(ref, "v_wall", f"{tag}.ref", reasons)
        vw_a = _extract_finite_float(alt, "v_wall", f"{tag}.alt", reasons)
        if vw_r is not None and vw_r <= 0.0:
            reasons.append(f"nonpositive:{tag}.ref.v_wall")
            vw_r = None
        if vw_a is not None and vw_a <= 0.0:
            reasons.append(f"nonpositive:{tag}.alt.v_wall")
            vw_a = None
        if vw_r is not None and vw_a is not None and not _dec_rel_max_le(vw_r, vw_a, "0.0001"):
            reasons.append(f"{tag}_v_wall_mismatch:{vw_r:.8g}_vs_{vw_a:.8g}")
        th_r = _extract_finite_float(ref, "t_hold_phys", f"{tag}.ref", reasons)
        th_a = _extract_finite_float(alt, "t_hold_phys", f"{tag}.alt", reasons)
        if th_r is not None and th_a is not None:
            if not _dec_rel_le(th_a, th_r, "0.005"):
                reasons.append(f"{tag}_hold_time_mismatch:ref={th_r:.6f}_alt={th_a:.6f}")

        alt_shift = _parse_explicit_receipt_shift_dx(alt, tag, reasons)

        c_alt = alt.get("cells_per_d_se")
        if expect_shift:
            if not _is_strict_nonneg_int(c_alt, expected=expected_base_cells):
                reasons.append(f"{tag}_cells_mismatch:{c_alt!r}!={expected_base_cells}")
            if base_shift is not None and alt_shift is not None:
                if any(abs(alt_shift[i] - exp_alt_sh[i]) > 1e-6 for i in range(3)):
                    reasons.append(f"{tag}_origin_shift_not_registered:{alt_shift}!={exp_alt_sh}")
            _check_physical_grid_match("base", vref, tag, valt, reasons)
        else:
            if not _is_strict_nonneg_int(c_alt, expected=expected_refined_cells):
                reasons.append(f"{tag}_cells_not_registered_refinement:{c_alt!r}!={expected_refined_cells}")
            elif _is_strict_nonneg_int(c_base) and int(c_alt) <= int(c_base):
                reasons.append(f"{tag}_cells_not_strictly_refined:{c_base}->{c_alt}")
            if gb_meta is not None and galt_meta is not None:
                if (
                    galt_meta["nx"] <= gb_meta["nx"]
                    or galt_meta["ny"] <= gb_meta["ny"]
                    or (gb_meta["nz"] is not None and galt_meta["nz"] is not None and galt_meta["nz"] <= gb_meta["nz"])
                    or galt_meta["dx_um"] >= gb_meta["dx_um"]
                ):
                    reasons.append(f"{tag}_physical_grid_not_strictly_refined")
            if base_shift is not None and alt_shift is not None:
                if any(abs(alt_shift[i] - base_shift[i]) > 1e-6 for i in range(3)):
                    reasons.append(f"{tag}_origin_shift_changed:{base_shift}->{alt_shift}")

        phi_r = _extract_finite_float(ref, "phi_at_target", f"{tag}.ref", reasons)
        phi_a = _extract_finite_float(alt, "phi_at_target", f"{tag}.alt", reasons)
        fam_r = _extract_finite_float(ref, "f_am_top_at_target", f"{tag}.ref", reasons)
        fam_a = _extract_finite_float(alt, "f_am_top_at_target", f"{tag}.alt", reasons)
        ar_r = vref.get("a_real_over_a_am") if isinstance(vref.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vref.get("a_real_over_a_am"), bool) and math.isfinite(float(vref.get("a_real_over_a_am"))) and (0.0 <= float(vref.get("a_real_over_a_am")) <= 1.0) else None
        ar_a = valt.get("a_real_over_a_am") if isinstance(valt.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(valt.get("a_real_over_a_am"), bool) and math.isfinite(float(valt.get("a_real_over_a_am"))) and (0.0 <= float(valt.get("a_real_over_a_am")) <= 1.0) else None
        t_r = _extract_tau2_for_percolation(vref, f"{tag}.ref", reasons)
        t_a = _extract_tau2_for_percolation(valt, f"{tag}.alt", reasons)
        out_m = {}
        if phi_r is not None and phi_a is not None:
            dp = float(_dec_abs_diff(phi_a, phi_r))
            out_m["d_phi_abs"] = round(dp, 5)
            if not _dec_abs_lt(phi_a, phi_r, tol_phi):
                reasons.append(f"{tag}_d_phi={dp:.5f}>={tol_phi}")
        if fam_r is not None and fam_a is not None:
            df = float(_dec_abs_diff(fam_a, fam_r))
            out_m["d_fam_abs"] = round(df, 5)
            if not _dec_abs_lt(fam_a, fam_r, tol_fam):
                reasons.append(f"{tag}_d_fam={df:.5f}>={tol_fam}")
        if ar_r is not None and ar_a is not None:
            da = float(_dec_abs_diff(ar_a, ar_r))
            out_m["d_areal_abs_diagnostic"] = round(da, 5)
        if alt_p_parity is not None:
            out_m.update(alt_p_parity)
        if t_r is not None and t_a is not None:
            if t_r <= 0.0 or t_a <= 0.0:
                reasons.append(f"nonpositive:{tag}.tau2_bulk_fv")
            else:
                rt = float(_dec_abs_diff(t_a, t_r) / _dec_num(t_r))
                out_m["rel_tau2"] = round(rt, 5)
                if not _dec_rel_lt(t_a, t_r, tol_tau):
                    reasons.append(f"{tag}_rel_tau2={rt:.5f}>={tol_tau}")
        return out_m

    grid_metrics = None
    shift_metrics = None
    if isinstance(res_refined, dict):
        grid_metrics = _compare_pair(
            "grid_refinement", res_base, vb, res_refined,
            tol_phi_grid, tol_fam_grid, tol_tau2_grid, expect_shift=False,
        )
    if isinstance(res_shifted, dict):
        shift_metrics = _compare_pair(
            "origin_shift", res_base, vb, res_shifted,
            tol_phi_shift, tol_fam_shift, tol_tau2_shift, expect_shift=True,
        )
    oc_gs, tech_gs, sci_gs = _classify_wave1c_fail_reasons(reasons)
    return dict(
        grid_shift_gate_go=(len(reasons) == 0),
        outcome_class=oc_gs,
        technical_error_reasons=tech_gs,
        scientific_hold_reasons=sci_gs,
        gate_observables=["phi_at_target", "f_am_top_at_target", "tau2_bulk_fv"],
        diagnostic_only_observables=["a_real_over_a_am"],
        contact_area_gated=False,
        contact_area_role="diagnostic_only",
        grid_refinement=grid_metrics,
        origin_shift=shift_metrics,
        fail_reasons=reasons,
    )


def evaluate_m3_quasistatic_gate(
    res_v,
    res_vhalf,
    *,
    tol_phi="0.01",
    tol_fam="0.05",
    tol_tau2="0.05",
    pair_role="auto",
    require_exact_arm_names=False,
):
    """Fail-closed Wave 1C full_mpm quasi-static speed-halving gate (Mach v vs v/2; W1C-R1-02/03/04/05).

    Enforces §3 registered Wave 1C role binding (primary mu=0.25/0.0 v005->v0025 or auxiliary diagnostic
    mu=0.25 v010->v005, full_mpm, deformed_mpm_points, k_am=4/k_se=8/n_fields=12), full R1A-R8 per-arm QC
    (0 <= KE_AM/W_ext < 0.01, 0 <= KE_SE/W_ext < 0.01, se_grain_ids_valid=True, percolating & converged FV,
    ds==1, clean detach & stabilization, damp_load_dev_zeta==0, exact height-witness interval & grid consistency),
    canonical lowercase 64-hex pack_sha256 parity, achieved target-pressure band (<15% of target_gpa) &
    inter-arm achieved pressure parity (<10% of target_gpa), speed-halving parity on both platen_mach and v_wall
    ([0.49, 0.51]), and exact Decimal strict '<' tolerances on gated observables (phi_at_target < tol_phi,
    f_am_top_at_target < tol_fam, |tau2_v - tau2_vhalf| / tau2_vhalf < tol_tau2).
    Keeps a_real_over_a_am strictly diagnostic_only (contact_area_gated=False).
    """
    reasons = []
    if not isinstance(res_v, dict):
        return dict(
            m3_quasistatic_go=False,
            outcome_class="TECH_ERROR",
            technical_error_reasons=["missing_arm_v"],
            scientific_hold_reasons=[],
            contact_area_gated=False,
            contact_area_role="diagnostic_only",
            fail_reasons=["missing_arm_v"],
        )
    if not isinstance(res_vhalf, dict):
        return dict(
            m3_quasistatic_go=False,
            outcome_class="TECH_ERROR",
            technical_error_reasons=["missing_arm_vhalf"],
            scientific_hold_reasons=[],
            contact_area_gated=False,
            contact_area_role="diagnostic_only",
            fail_reasons=["missing_arm_vhalf"],
        )

    for tag, rec in (("arm_v", res_v), ("arm_vhalf", res_vhalf)):
        if rec.get("am_model") != "full_mpm":
            reasons.append(f"{tag}_am_model_not_full_mpm:{rec.get('am_model')!r}")

    vv = _check_arm_common_qc("arm_v", res_v, reasons)
    vvh = _check_arm_common_qc("arm_vhalf", res_vhalf, reasons)
    _check_arm_grid_internal_consistency("arm_v", res_v, vv, reasons)
    _check_arm_grid_internal_consistency("arm_vhalf", res_vhalf, vvh, reasons)
    sh_v = _parse_explicit_receipt_shift_dx(res_v, "arm_v", reasons)
    sh_vh = _parse_explicit_receipt_shift_dx(res_vhalf, "arm_vhalf", reasons)

    if vv.get("am_vox_source") != "deformed_mpm_points":
        reasons.append("arm_v_missing_deformed_am_voxelization")
    if vvh.get("am_vox_source") != "deformed_mpm_points":
        reasons.append("arm_vhalf_missing_deformed_am_voxelization")

    # W1C-R1-02: resolve & strictly bind §3 registered Wave 1C QS pair role (primary vs auxiliary)
    resolved_role = None
    is_aux_role = False
    if pair_role == "auto":
        mu_v_r = _extract_finite_float(res_v, "mu_am_se", "arm_v_role_detect", [])
        pm_v_r = _extract_finite_float(res_v, "platen_mach", "arm_v_role_detect", [])
        pm_vh_r = _extract_finite_float(res_vhalf, "platen_mach", "arm_vhalf_role_detect", [])
        if mu_v_r is not None and pm_v_r is not None and pm_vh_r is not None:
            for r_key, (n_v, n_vh, is_aux) in WAVE1C_QS_REGISTERED_PAIRS.items():
                sp_v = WAVE1C_REGISTERED_ARMS[n_v]
                sp_vh = WAVE1C_REGISTERED_ARMS[n_vh]
                if (
                    abs(mu_v_r - sp_v["mu_am_se"]) <= 1e-9
                    and abs(pm_v_r - sp_v["platen_mach"]) <= 1e-9
                    and abs(pm_vh_r - sp_vh["platen_mach"]) <= 1e-9
                ):
                    resolved_role = r_key
                    is_aux_role = is_aux
                    break
        if resolved_role is None:
            reasons.append(f"unregistered_wave1c_qs_pair:mu={res_v.get('mu_am_se')!r}_mach=({res_v.get('platen_mach')!r},{res_vhalf.get('platen_mach')!r})")
            _check_field_counts_registered("arm_v", res_v, reasons, require_wave1c=True)
            _check_field_counts_registered("arm_vhalf", res_vhalf, reasons, require_wave1c=True)
    elif pair_role in WAVE1C_QS_REGISTERED_PAIRS:
        resolved_role = pair_role
        is_aux_role = WAVE1C_QS_REGISTERED_PAIRS[pair_role][2]
    else:
        reasons.append(f"unknown_qs_pair_role:{pair_role!r}")

    if resolved_role is not None:
        exp_v_name, exp_vh_name, is_aux_role = WAVE1C_QS_REGISTERED_PAIRS[resolved_role]
        _check_wave1c_registered_role("arm_v", res_v, vv, exp_v_name, reasons, require_exact_name=require_exact_arm_names)
        _check_wave1c_registered_role("arm_vhalf", res_vhalf, vvh, exp_vh_name, reasons, require_exact_name=require_exact_arm_names)

    # W1C-R1-03: strict canonical lowercase 64-hex pack_sha256 & digest equality
    sha_v_b = _validate_pack_sha256_strict(res_v.get("pack_sha256"), "arm_v", reasons)
    sha_vh_b = _validate_pack_sha256_strict(res_vhalf.get("pack_sha256"), "arm_vhalf", reasons)
    if sha_v_b is not None and sha_vh_b is not None and sha_v_b != sha_vh_b:
        reasons.append("pair_identity_mismatch:arm_v_vs_arm_vhalf.pack_sha256")
    if res_v.get("pack_sha256") != res_vhalf.get("pack_sha256"):
        if "pair_identity_mismatch:arm_v_vs_arm_vhalf.pack_sha256" not in reasons:
            reasons.append("pair_identity_mismatch:arm_v_vs_arm_vhalf.pack_sha256")
    if not _is_strict_nonneg_int(res_v.get("seed")) or not _is_strict_nonneg_int(res_vhalf.get("seed")) or int(res_v["seed"]) != int(res_vhalf["seed"]):
        reasons.append("pair_identity_mismatch:arm_v_vs_arm_vhalf.seed")
    for k in ("box_um", "cells_per_d_se"):
        if res_v.get(k) is None or res_v.get(k) != res_vhalf.get(k):
            reasons.append(f"pair_identity_mismatch:arm_v_vs_arm_vhalf.{k}")
    if sh_v is not None and sh_vh is not None and any(abs(sh_v[i] - sh_vh[i]) > 1e-6 for i in range(3)):
        reasons.append("pair_identity_mismatch:arm_v_vs_arm_vhalf.grid_origin_shift_dx")
    _check_physical_grid_match("arm_v", vv, "arm_vhalf", vvh, reasons)

    # W1C-R1-04: achieved target-pressure band & inter-arm parity
    p_v_meta = _check_arm_target_pressure_band("arm_v", res_v, reasons)
    p_vh_meta = _check_arm_target_pressure_band("arm_vhalf", res_vhalf, reasons)
    p_parity = _check_pair_achieved_pressure_parity("arm_v", p_v_meta, "arm_vhalf", p_vh_meta, reasons)

    for k in ("d_am_um", "d_se_um", "mu_se_se", "mu_am_se", "mu_am_am", "target_gpa", "damp_load_dev_zeta", "damp_unload_zeta"):
        fv = _extract_finite_float(res_v, k, "arm_v", reasons)
        fvh = _extract_finite_float(res_vhalf, k, "arm_vhalf", reasons)
        if fv is not None and fvh is not None and abs(fv - fvh) > 1e-9:
            reasons.append(f"pair_identity_mismatch:arm_v_vs_arm_vhalf.{k}")
    for mk in ("e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "nu_am"):
        if mk in res_v or mk in res_vhalf:
            mv = _extract_finite_float(res_v, mk, "arm_v", reasons)
            mvh = _extract_finite_float(res_vhalf, mk, "arm_vhalf", reasons)
            if mv is not None and mvh is not None and abs(mv - mvh) > 1e-9:
                reasons.append(f"pair_identity_mismatch:arm_v_vs_arm_vhalf.{mk}")
    for dtag, drec in (("arm_v", res_v), ("arm_vhalf", res_vhalf)):
        dz = _extract_finite_float(drec, "damp_load_dev_zeta", dtag, reasons)
        if dz is not None and abs(dz) > 1e-12:
            reasons.append(f"diagnostic_load_damping_not_production:{dtag}.damp_load_dev_zeta={dz}")

    pm_v = _extract_finite_float(res_v, "platen_mach", "arm_v", reasons)
    pm_vh = _extract_finite_float(res_vhalf, "platen_mach", "arm_vhalf", reasons)
    if pm_v is not None and pm_v <= 0.0:
        reasons.append("nonpositive:arm_v.platen_mach")
        pm_v = None
    if pm_vh is not None and pm_vh <= 0.0:
        reasons.append("nonpositive:arm_vhalf.platen_mach")
        pm_vh = None
    if pm_v is not None and pm_vh is not None:
        dv, dvh = _dec_num(pm_v), _dec_num(pm_vh)
        if not (Decimal("0.49") * dv <= dvh <= Decimal("0.51") * dv):
            reasons.append(f"vhalf_platen_mach_ratio_invalid:{float(dvh / dv):.4f}")

    vw_v = _extract_finite_float(res_v, "v_wall", "arm_v", reasons)
    vw_vh = _extract_finite_float(res_vhalf, "v_wall", "arm_vhalf", reasons)
    if vw_v is not None and vw_v <= 0.0:
        reasons.append("nonpositive:arm_v.v_wall")
        vw_v = None
    if vw_vh is not None and vw_vh <= 0.0:
        reasons.append("nonpositive:arm_vhalf.v_wall")
        vw_vh = None
    if vw_v is not None and vw_vh is not None:
        dv, dvh = _dec_num(vw_v), _dec_num(vw_vh)
        if not (Decimal("0.49") * dv <= dvh <= Decimal("0.51") * dv):
            reasons.append(f"vhalf_v_wall_ratio_invalid:{float(dvh / dv):.4f}")

    th_v = _extract_finite_float(res_v, "t_hold_phys", "arm_v", reasons)
    th_vh = _extract_finite_float(res_vhalf, "t_hold_phys", "arm_vhalf", reasons)
    if th_v is not None and th_vh is not None and not _dec_rel_le(th_vh, th_v, "0.005"):
        reasons.append(f"hold_time_mismatch:arm_v={th_v:.6f}_arm_vhalf={th_vh:.6f}")

    _check_springback_consistency("arm_v", res_v, reasons)
    _check_springback_consistency("arm_vhalf", res_vhalf, reasons)
    phi_v = _extract_finite_float(res_v, "phi_at_target", "arm_v", reasons)
    phi_vh = _extract_finite_float(res_vhalf, "phi_at_target", "arm_vhalf", reasons)
    fam_v = _extract_finite_float(res_v, "f_am_top_at_target", "arm_v", reasons)
    fam_vh = _extract_finite_float(res_vhalf, "f_am_top_at_target", "arm_vhalf", reasons)
    t_v = _extract_tau2_for_percolation(vv, "arm_v", reasons)
    t_vh = _extract_tau2_for_percolation(vvh, "arm_vhalf", reasons)
    ar_v = vv.get("a_real_over_a_am") if isinstance(vv.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vv.get("a_real_over_a_am"), bool) and math.isfinite(float(vv.get("a_real_over_a_am"))) and (0.0 <= float(vv.get("a_real_over_a_am")) <= 1.0) else None
    ar_vh = vvh.get("a_real_over_a_am") if isinstance(vvh.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vvh.get("a_real_over_a_am"), bool) and math.isfinite(float(vvh.get("a_real_over_a_am"))) and (0.0 <= float(vvh.get("a_real_over_a_am")) <= 1.0) else None

    d_phi = float(_dec_abs_diff(phi_v, phi_vh)) if (phi_v is not None and phi_vh is not None) else None
    d_fam = float(_dec_abs_diff(fam_v, fam_vh)) if (fam_v is not None and fam_vh is not None) else None
    d_areal = float(_dec_abs_diff(ar_v, ar_vh)) if (ar_v is not None and ar_vh is not None) else None
    rel_tau2 = None
    if phi_v is not None and phi_vh is not None and not _dec_abs_lt(phi_v, phi_vh, tol_phi):
        reasons.append(f"d_phi={d_phi:.5f}>={tol_phi}")
    if fam_v is not None and fam_vh is not None and not _dec_abs_lt(fam_v, fam_vh, tol_fam):
        reasons.append(f"d_fam={d_fam:.5f}>={tol_fam}")
    if t_v is not None and t_vh is not None:
        if t_v <= 0.0 or t_vh <= 0.0:
            reasons.append("nonpositive:qs.tau2_bulk_fv")
        else:
            rel_tau2 = float(_dec_abs_diff(t_v, t_vh) / _dec_num(t_vh))
            if not _dec_rel_lt(t_v, t_vh, tol_tau2):
                reasons.append(f"rel_tau2={rel_tau2:.5f}>={tol_tau2}")

    oc_qs, tech_qs, sci_qs = _classify_wave1c_fail_reasons(reasons)
    return dict(
        m3_quasistatic_go=(len(reasons) == 0),
        outcome_class=oc_qs,
        technical_error_reasons=tech_qs,
        scientific_hold_reasons=sci_qs,
        qs_pair_role=resolved_role,
        is_auxiliary_pair=is_aux_role,
        gate_observables=["phi_at_target", "f_am_top_at_target", "tau2_bulk_fv"],
        diagnostic_only_observables=["a_real_over_a_am"],
        contact_area_gated=False,
        contact_area_role="diagnostic_only",
        d_phi_abs=round(d_phi, 5) if d_phi is not None else None,
        d_fam_abs=round(d_fam, 5) if d_fam is not None else None,
        rel_tau2=round(rel_tau2, 5) if rel_tau2 is not None else None,
        d_areal_abs_diagnostic=round(d_areal, 5) if d_areal is not None else None,
        achieved_pressure_parity=p_parity,
        fail_reasons=reasons,
    )


def evaluate_m3_multiseed_summary(arm_receipts, *, expected_seeds=(101, 202, 303), require_exact_arm_names=False):
    """Fail-closed Wave 1C full_mpm 3-seed dispersion evaluator (W1C-R1-02/03/04/05).

    Binds all 3 arms to §3 registered Wave 1C roles (w1c_m3_mu25_v005_s{101,202,303}: full_mpm,
    deformed_mpm_points, mu=0.25, Mach=0.005, 6c, shift=0, k_am=4/k_se=8/n_fields=12), validates
    canonical lowercase 64-hex pack_sha256 with digest-byte uniqueness, enforces achieved target
    pressure band (<15%) and pairwise pressure parity (<10%), and returns m3_multiseed_valid=False
    and summary=None on any violation.
    """
    reasons = []
    exp_seeds = tuple(int(s) for s in expected_seeds)
    if not isinstance(arm_receipts, (list, tuple)) or len(arm_receipts) != len(exp_seeds):
        r_len = [f"expected_{len(exp_seeds)}_arms_got_{0 if not isinstance(arm_receipts, (list, tuple)) else len(arm_receipts)}"]
        return dict(
            m3_multiseed_valid=False,
            outcome_class="TECH_ERROR",
            technical_error_reasons=r_len,
            scientific_hold_reasons=[],
            contact_area_gated=False,
            contact_area_role="diagnostic_only",
            n_expected_seeds=len(exp_seeds),
            n_valid_arms=0,
            per_seed=[],
            summary=None,
            fail_reasons=r_len,
        )

    seen_seeds = set()
    seen_pack_digests = set()
    per_seed_rows = []
    per_seed_p_meta = []
    ref_arm = None
    ref_vl = None
    ref_sh = None

    for idx, arm in enumerate(arm_receipts):
        tag = f"seed_arm_{idx}"
        if not isinstance(arm, dict):
            reasons.append(f"{tag}_not_dict")
            continue
        if arm.get("am_model") != "full_mpm":
            reasons.append(f"{tag}_am_model_not_full_mpm:{arm.get('am_model')!r}")
        vl = _check_arm_common_qc(tag, arm, reasons)
        _check_arm_grid_internal_consistency(tag, arm, vl, reasons)
        sh = _parse_explicit_receipt_shift_dx(arm, tag, reasons)
        if vl.get("am_vox_source") != "deformed_mpm_points":
            reasons.append(f"{tag}_missing_deformed_am_voxelization")
        dz = _extract_finite_float(arm, "damp_load_dev_zeta", tag, reasons)
        if dz is not None and abs(dz) > 1e-12:
            reasons.append(f"diagnostic_load_damping_not_production:{tag}.damp_load_dev_zeta={dz}")

        sd_raw = arm.get("seed")
        sd_val = None
        if not _is_strict_nonneg_int(sd_raw):
            reasons.append(f"invalid:{tag}.seed")
            _check_field_counts_registered(tag, arm, reasons, require_wave1c=True)
        else:
            sd_val = int(sd_raw)
            if sd_val in seen_seeds:
                reasons.append(f"duplicate_seed:{sd_val}")
            seen_seeds.add(sd_val)
            exp_role = f"w1c_m3_mu25_v005_s{sd_val}"
            if exp_role in WAVE1C_REGISTERED_ARMS:
                _check_wave1c_registered_role(tag, arm, vl, exp_role, reasons, require_exact_name=require_exact_arm_names)
            else:
                reasons.append(f"unregistered_seed_role:{sd_val}")
                _check_field_counts_registered(tag, arm, reasons, require_wave1c=True)

        psha = arm.get("pack_sha256")
        p_digest = _validate_pack_sha256_strict(psha, tag, reasons)
        if p_digest is not None:
            if p_digest in seen_pack_digests:
                reasons.append(f"duplicate_pack_sha256_digest:{p_digest.hex()[:16]}")
            seen_pack_digests.add(p_digest)

        p_meta = _check_arm_target_pressure_band(tag, arm, reasons)
        for prev_tag, prev_p in per_seed_p_meta:
            _check_pair_achieved_pressure_parity(prev_tag, prev_p, tag, p_meta, reasons)
        per_seed_p_meta.append((tag, p_meta))

        if ref_arm is None:
            ref_arm, ref_vl, ref_sh = arm, vl, sh
        else:
            for k in ("box_um", "cells_per_d_se"):
                if ref_arm.get(k) is None or ref_arm.get(k) != arm.get(k):
                    reasons.append(f"multiseed_identity_mismatch:{tag}.{k}")
            if ref_sh is not None and sh is not None and any(abs(ref_sh[i] - sh[i]) > 1e-6 for i in range(3)):
                reasons.append(f"multiseed_identity_mismatch:{tag}.grid_origin_shift_dx")
            _check_physical_grid_match("seed_arm_0", ref_vl, tag, vl, reasons)
            for k in ("d_am_um", "d_se_um", "mu_se_se", "mu_am_se", "mu_am_am", "target_gpa", "platen_mach", "damp_load_dev_zeta", "damp_unload_zeta"):
                fr = _extract_finite_float(ref_arm, k, "seed_arm_0", reasons)
                fa = _extract_finite_float(arm, k, tag, reasons)
                if fr is not None and fa is not None and abs(fr - fa) > 1e-9:
                    reasons.append(f"multiseed_physics_mismatch:{tag}.{k}")
            for mk in ("e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "nu_am"):
                if mk in ref_arm or mk in arm:
                    mr = _extract_finite_float(ref_arm, mk, "seed_arm_0", reasons)
                    ma = _extract_finite_float(arm, mk, tag, reasons)
                    if mr is not None and ma is not None and abs(mr - ma) > 1e-9:
                        reasons.append(f"multiseed_physics_mismatch:{tag}.{mk}")
            vw_r = _extract_finite_float(ref_arm, "v_wall", "seed_arm_0", reasons)
            vw_a = _extract_finite_float(arm, "v_wall", tag, reasons)
            if vw_r is not None and vw_a is not None and not _dec_rel_max_le(vw_r, vw_a, "0.0001"):
                reasons.append(f"multiseed_v_wall_mismatch:{tag}")
            th_r = _extract_finite_float(ref_arm, "t_hold_phys", "seed_arm_0", reasons)
            th_a = _extract_finite_float(arm, "t_hold_phys", tag, reasons)
            if th_r is not None and th_a is not None and not _dec_rel_le(th_a, th_r, "0.005"):
                reasons.append(f"multiseed_hold_time_mismatch:{tag}")

        phi = _extract_finite_float(arm, "phi_at_target", tag, reasons)
        fam = _extract_finite_float(arm, "f_am_top_at_target", tag, reasons)
        tau2 = _extract_tau2_for_percolation(vl, tag, reasons)
        sb = _check_springback_consistency(tag, arm, reasons)
        ke_am = _extract_finite_float(arm, "ke_am_over_wext_target", tag, reasons)
        ke_se = _extract_finite_float(arm, "ke_se_over_wext_target", tag, reasons)
        ar = vl.get("a_real_over_a_am") if isinstance(vl.get("a_real_over_a_am"), (int, float, np.number)) and not isinstance(vl.get("a_real_over_a_am"), bool) and math.isfinite(float(vl.get("a_real_over_a_am"))) else None
        per_seed_rows.append(dict(
            name=arm.get("name"),
            seed=sd_val,
            pack_sha256=psha,
            phi_at_target=phi,
            f_am_top_at_target=fam,
            tau2_bulk_fv=tau2,
            springback_pct=sb,
            ke_am_over_wext_target=ke_am,
            ke_se_over_wext_target=ke_se,
            a_real_over_a_am_diagnostic_only=ar,
        ))

    if seen_seeds != set(exp_seeds):
        reasons.append(f"seed_set_mismatch:got={sorted(seen_seeds)}_expected={sorted(exp_seeds)}")

    valid = len(reasons) == 0
    summary = None
    if valid:
        def _stats(vals):
            arr = np.asarray(vals, dtype=np.float64)
            mu = float(np.mean(arr))
            sd_s = float(np.std(arr, ddof=1)) if len(arr) >= 2 else 0.0
            cv = (sd_s / abs(mu) * 100.0) if abs(mu) > 1e-12 else None
            return dict(
                mean=round(mu, 6),
                std_sample=round(sd_s, 6),
                min=round(float(np.min(arr)), 6),
                max=round(float(np.max(arr)), 6),
                cv_pct=round(cv, 3) if cv is not None else None,
            )

        per_seed_rows.sort(key=lambda r: int(r["seed"]))
        summary = dict(
            phi_at_target=_stats([r["phi_at_target"] for r in per_seed_rows]),
            f_am_top_at_target=_stats([r["f_am_top_at_target"] for r in per_seed_rows]),
            tau2_bulk_fv=_stats([r["tau2_bulk_fv"] for r in per_seed_rows]),
            springback_pct=_stats([r["springback_pct"] for r in per_seed_rows]),
            ke_am_over_wext_target=_stats([r["ke_am_over_wext_target"] for r in per_seed_rows]),
            ke_se_over_wext_target=_stats([r["ke_se_over_wext_target"] for r in per_seed_rows]),
            a_real_over_a_am_diagnostic_only=_stats([r["a_real_over_a_am_diagnostic_only"] for r in per_seed_rows]),
        )

    oc_ms, tech_ms, sci_ms = _classify_wave1c_fail_reasons(reasons)
    return dict(
        m3_multiseed_valid=valid,
        outcome_class=oc_ms,
        technical_error_reasons=tech_ms,
        scientific_hold_reasons=sci_ms,
        gate_observables=["phi_at_target", "f_am_top_at_target", "tau2_bulk_fv"],
        diagnostic_only_observables=["a_real_over_a_am"],
        contact_area_gated=False,
        contact_area_role="diagnostic_only",
        n_expected_seeds=len(exp_seeds),
        n_valid_arms=len(per_seed_rows) if valid else 0,
        per_seed=per_seed_rows,
        summary=summary,
        fail_reasons=reasons,
    )


def parse_grid_origin_shift_dx(val):
    """Parse grid_origin_shift_dx into a validated 3-tuple (sx, sy, sz) in dx units (R1-07)."""
    if val is None:
        return (0.0, 0.0, 0.0)
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        vals = [float(val), float(val), float(val)]
    else:
        seq = list(val)
        if len(seq) == 1:
            s = float(seq[0])
            vals = [s, s, s]
        elif len(seq) == 3:
            vals = [float(seq[0]), float(seq[1]), float(seq[2])]
        else:
            raise ValueError(f"grid_origin_shift_dx must have 1 or 3 values, got {val!r}")
    for s in vals:
        if (not math.isfinite(s)) or abs(s) > 1.0:
            raise ValueError(f"Each grid_origin_shift_dx component must be finite and in [-1.0, 1.0], got {vals!r}")
    return (vals[0], vals[1], vals[2])


def prepare_shifted_3way_initial_state(
    *,
    am_model="hard_rigid",
    lx_um=20.0,
    ly_um=20.0,
    lz_um=18.0,
    d_am_um=6.0,
    d_se_um=1.0,
    am_wt_frac=0.80,
    n_am_target=16,
    cells_per_d_se=6,
    seed=101,
    grid_origin_shift_dx=0.0,
    z_floor_base_um=0.50,
    dens_gen=None,
):
    """Pure-NumPy deterministic 3-way composite packing, seeding, unique SE grain IDs, and origin shift (R1-03/R1-07).

    Applies identical physical (sx*dx, sy*dx, z_floor_box) shift to BOTH SE points AND AM centers/points,
    with z_floor_base_um=0.50 um landing on exact integer grid planes across 4c/6c/8c/12c (2/3/4/6 dx),
    preserving pack_sha256, phase masses, and initial platen height z_lid_init - z_floor_box identically.
    SE unique grain IDs (0..n_se-1) are strictly separated from SE graph colors (0..k_se-1).
    """
    if am_model not in ("hard_rigid", "hertz_rigid", "full_mpm"):
        raise ValueError(f"Unsupported am_model={am_model!r}")
    _rho_am, _rho_se, rho_am_rel, drec = _resolve_benchmark_densities(dens_gen)
    sx, sy, sz = parse_grid_origin_shift_dx(grid_origin_shift_dx)

    nx = int(round(float(lx_um) * int(cells_per_d_se)))
    ny = int(round(float(ly_um) * int(cells_per_d_se)))
    dx = 1.0 / float(nx)
    dx_um = float(lx_um) / float(nx)
    ly_box = float(ly_um) / float(lx_um)
    box_area = 1.0 * ly_box

    pack = generate_composite_3d_packing(
        lx_um=lx_um, ly_um=ly_um, lz_um=lz_um, d_am_um=d_am_um, d_se_um=d_se_um,
        am_wt_frac=am_wt_frac, n_am_target=n_am_target, seed=seed, dens_gen=dens_gen,
    )
    n_am = pack["n_am"]
    n_se = pack["n_se"]
    am_c_um = pack["am_centers_um"]
    am_r_um = pack["am_radii_um"]
    se_c_um = pack["se_centers_um"]
    se_r_um = pack["se_radii_um"]

    se_col_raw, se_colors_used, _ = s3d.color_spheres_k(
        se_c_um, se_r_um, lx_um, ly_um, cutoff_extra=0.5, periodic_xy=True
    )
    k_se = max(8, int(se_colors_used))
    if k_se > 10:
        raise RuntimeError(f"SE graph coloring exceeded 10 fields: {se_colors_used}")

    # Integer-cell physical floor base (>= 2 dx so B-spline never hits k=0 even for sz=-0.5)
    z_floor_base_cells = max(2, int(round(float(z_floor_base_um) / dx_um)))
    z_floor_box = (float(z_floor_base_cells) + sz) * dx

    # Seed SE without extra ad-hoc pad, then apply exact common shift (sx*dx, sy*dx, +z_floor_box)
    se_pts_raw, pvol_se, se_fids_local, m_per_se = s3d.seed_3d_spheres_points(
        se_c_um, se_r_um, lx_um, ly_um, lz_um, cells_per_d_se,
        ppc_axis=2, colors=se_col_raw.astype(np.int32), z_floor_pad_dx=0.0,
    )
    se_pts_box = se_pts_raw.astype(np.float64)
    se_pts_box[:, 0] = (se_pts_box[:, 0] + sx * dx) % 1.0
    se_pts_box[:, 1] = (se_pts_box[:, 1] + sy * dx) % ly_box
    se_pts_box[:, 2] = se_pts_box[:, 2] + z_floor_box
    se_pts_box = se_pts_box.astype(np.float32)
    n_pts_se = len(se_pts_box)
    # R1-03 fix: true unique per-SE-sphere grain IDs (0..n_se-1), NEVER -1 and distinct from graph colors!
    se_gid_pts = np.repeat(np.arange(n_se, dtype=np.int32), int(m_per_se))

    # Shifted AM centers/radii in box units (EXACT SAME (sx*dx, sy*dx, +z_floor_box) shift as SE!)
    am_c_box_init = (am_c_um / float(lx_um)).astype(np.float64)
    am_c_box_init[:, 0] = (am_c_box_init[:, 0] + sx * dx) % 1.0
    am_c_box_init[:, 1] = (am_c_box_init[:, 1] + sy * dx) % ly_box
    am_c_box_init[:, 2] += z_floor_box
    am_r_box = (am_r_um / float(lx_um)).astype(np.float64)
    am_vol_box = (4.0 / 3.0) * math.pi * (am_r_box ** 3)
    am_m_box = rho_am_rel * am_vol_box
    am_I_box = 0.4 * am_m_box * (am_r_box ** 2)

    if am_model == "full_mpm":
        am_col_raw, am_colors_used, _ = s3d.color_spheres_k(
            am_c_um, am_r_um, lx_um, ly_um, cutoff_extra=0.5, periodic_xy=True
        )
        k_am = max(4, int(am_colors_used))
        n_fields = k_am + k_se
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
        am_gid_pts = np.concatenate(am_gid_list).astype(np.int32)
        pts_all = np.vstack([am_pts_box, se_pts_box])
        fids_all = np.concatenate([np.concatenate(am_fid_list), (se_fids_local + k_am).astype(np.int32)])
        phase_all = np.concatenate([np.ones(n_pts_am, dtype=np.int32), np.zeros(n_pts_se, dtype=np.int32)])
        gid_all = np.concatenate([am_gid_pts, se_gid_pts])
        n_pts = len(pts_all)
    else:
        k_am = 0
        n_fields = k_se
        n_pts_am = 0
        pvol_am = 0.0
        am_gid_pts = np.zeros(0, dtype=np.int32)
        pts_all = se_pts_box
        fids_all = se_fids_local.astype(np.int32)
        phase_all = np.zeros(n_pts_se, dtype=np.int32)
        gid_all = se_gid_pts.copy()
        n_pts = n_pts_se

    z_max_se = float(np.max(se_pts_box[:, 2]))
    z_max_am = float(np.max(am_c_box_init[:, 2] + am_r_box))
    z_lid_init = max(z_max_se, z_max_am) + 0.5 * dx
    nz = max(int(round(float(lz_um) * int(cells_per_d_se))) + 12, int(math.ceil((z_lid_init + 5.0 * dx) / dx)) + 4)
    solid_vol_box = float(np.sum(am_vol_box)) + float(n_pts_se) * float(pvol_se)
    por0 = 1.0 - solid_vol_box / (box_area * max(z_lid_init - z_floor_box, dx))

    dens_meta = None
    if drec is not None:
        dens_meta = dict(
            dens_gen=drec["dens_gen"],
            dens_g_cm3=drec["dens_g_cm3"],
            dens_carried_from_gen1=drec["dens_carried_from_gen1"],
            rho_am_rel=float(rho_am_rel),
            se_vol_frac_target=pack["se_vol_frac_target"],
            se_vol_frac_realized=pack["se_vol_frac_realized"],
        )

    return dict(
        pack=pack,
        rho_am_rel=float(rho_am_rel),
        dens_meta=dens_meta,
        nx=nx,
        ny=ny,
        nz=nz,
        dx=dx,
        dx_um=dx_um,
        ly_box=ly_box,
        box_area=box_area,
        grid_origin_shift_dx=[sx, sy, sz],
        z_floor_base_cells=z_floor_base_cells,
        z_floor_box=z_floor_box,
        z_lid_init=z_lid_init,
        h_bed_init_um=round((z_lid_init - z_floor_box) * float(lx_um), 6),
        solid_vol_box=solid_vol_box,
        por0=por0,
        n_am=n_am,
        n_se=n_se,
        k_am=k_am,
        k_se=k_se,
        n_fields=n_fields,
        n_pts=n_pts,
        n_pts_se=n_pts_se,
        n_pts_am=n_pts_am,
        m_per_se=int(m_per_se),
        pvol_se=float(pvol_se),
        pvol_am=float(pvol_am),
        se_pts_box=se_pts_box,
        se_fids_local=se_fids_local.astype(np.int32),
        se_gid_pts=se_gid_pts,
        am_gid_pts=am_gid_pts,
        am_c_box_init=am_c_box_init,
        am_r_box=am_r_box,
        am_vol_box=am_vol_box,
        am_m_box=am_m_box,
        am_I_box=am_I_box,
        pts_all=pts_all,
        fids_all=fids_all,
        phase_all=phase_all,
        gid_all=gid_all,
    )


def save_benchmark_state_npz(
    save_path,
    *,
    se_pts_load,
    se_pts_ul,
    se_gids,
    se_fids,
    am_centers_load_box,
    am_centers_ul_box,
    am_radii_box,
    z_floor_box,
    z_after_load,
    z_bed_ul_um,
    z_bed_load_um=None,
    dx,
    lx_um,
    ly_um,
    lz_um,
    nx,
    ny,
    pvol_se_box,
    pvol_am_box=0.0,
    am_pts_load=None,
    am_pts_ul=None,
    am_gids=None,
    sid_vox_load=None,
    sid_vox_ul=None,
    vox_se_gid_load=None,
    vox_se_gid_ul=None,
    grid_origin_shift_dx=(0.0, 0.0, 0.0),
    pack_sha256="",
    seed=101,
    am_model="",
    arm_name="",
    mu_am_se=None,
    platen_mach=None,
    cells_per_d_se=None,
    dens_meta=None,
    bc_fix_meta=None,
):
    """Canonical production NPZ state serializer preserving SE unique grain IDs, phase geometry, and full role binding metadata (R1-01/R1-03/R1-07/W1C-R2-A).

    bc_fix_meta (route (ii) wall-BC fix) adds its keys only when given: legacy states keep the same members.
    """
    sp = Path(save_path)
    sp.parent.mkdir(parents=True, exist_ok=True)
    se_g64 = _validate_nonneg_int64_grain_ids(se_gids, context="save_benchmark_state_npz.se_gids")
    se_g = se_g64.astype(np.int32) if (se_g64.size == 0 or int(np.max(se_g64)) <= int(np.iinfo(np.int32).max)) else se_g64
    payload = dict(
        se_pts_load=np.asarray(se_pts_load, dtype=np.float32),
        se_pts_ul=np.asarray(se_pts_ul, dtype=np.float32),
        se_gids=se_g,
        se_fids=np.asarray(se_fids, dtype=np.int32),
        am_centers_load_box=np.asarray(am_centers_load_box, dtype=np.float32),
        am_centers_ul_box=np.asarray(am_centers_ul_box, dtype=np.float32),
        am_radii_box=np.asarray(am_radii_box, dtype=np.float32),
        z_floor_box=np.array([float(z_floor_box)], dtype=np.float64),
        z_after_load=np.array([float(z_after_load)], dtype=np.float64),
        z_bed_ul_um=np.array([float(z_bed_ul_um)], dtype=np.float64),
        dx=np.array([float(dx)], dtype=np.float64),
        lx_um=np.array([float(lx_um)], dtype=np.float64),
        ly_um=np.array([float(ly_um)], dtype=np.float64),
        lz_um=np.array([float(lz_um)], dtype=np.float64),
        nx=np.array([int(nx)], dtype=np.int32),
        ny=np.array([int(ny)], dtype=np.int32),
        pvol_se_box=np.array([float(pvol_se_box)], dtype=np.float64),
        pvol_am_box=np.array([float(pvol_am_box)], dtype=np.float64),
        grid_origin_shift_dx=np.asarray(parse_grid_origin_shift_dx(grid_origin_shift_dx), dtype=np.float64),
        seed=np.array([int(seed)], dtype=np.int32),
        pack_sha256=np.array(str(pack_sha256)),
        am_model=np.array(str(am_model)),
        arm_name=np.array(str(arm_name)),
    )
    if z_bed_load_um is not None:
        payload["z_bed_load_um"] = np.array([float(z_bed_load_um)], dtype=np.float64)
    if mu_am_se is not None:
        payload["mu_am_se"] = np.array([float(mu_am_se)], dtype=np.float64)
    if platen_mach is not None:
        payload["platen_mach"] = np.array([float(platen_mach)], dtype=np.float64)
    if cells_per_d_se is not None:
        payload["cells_per_d_se"] = np.array([int(cells_per_d_se)], dtype=np.int32)
    if am_pts_load is not None:
        payload["am_pts_load"] = np.asarray(am_pts_load, dtype=np.float32)
    if am_pts_ul is not None:
        payload["am_pts_ul"] = np.asarray(am_pts_ul, dtype=np.float32)
    if am_gids is not None:
        payload["am_gids"] = np.asarray(am_gids, dtype=np.int32)
    if sid_vox_load is not None:
        payload["sid_vox_load"] = np.asarray(sid_vox_load, dtype=np.uint8)
    if sid_vox_ul is not None:
        payload["sid_vox_ul"] = np.asarray(sid_vox_ul, dtype=np.uint8)
    if vox_se_gid_load is not None:
        vg_l = _validate_nonneg_int64_grain_ids(vox_se_gid_load, context="vox_se_gid_load", allow_void_sentinel=True)
        payload["vox_se_gid_load"] = vg_l.astype(np.int32) if (vg_l.size == 0 or int(np.max(vg_l)) <= int(np.iinfo(np.int32).max)) else vg_l
    if vox_se_gid_ul is not None:
        vg_u = _validate_nonneg_int64_grain_ids(vox_se_gid_ul, context="vox_se_gid_ul", allow_void_sentinel=True)
        payload["vox_se_gid_ul"] = vg_u.astype(np.int32) if (vg_u.size == 0 or int(np.max(vg_u)) <= int(np.iinfo(np.int32).max)) else vg_u
    if dens_meta is not None:
        payload["dens_gen"] = np.array(str(dens_meta["dens_gen"]))
        payload["dens_g_cm3_json"] = np.array(json.dumps(dens_meta["dens_g_cm3"], sort_keys=True))
        payload["dens_carried_from_gen1_json"] = np.array(json.dumps(dens_meta["dens_carried_from_gen1"]))
        payload["rho_am_rel"] = np.array([float(dens_meta["rho_am_rel"])], dtype=np.float64)
        payload["se_vol_frac_target"] = np.array([float(dens_meta["se_vol_frac_target"])], dtype=np.float64)
        payload["se_vol_frac_realized"] = np.array([float(dens_meta["se_vol_frac_realized"])], dtype=np.float64)
    if bc_fix_meta is not None:
        payload["bc_fix_generation"] = np.array(str(bc_fix_meta["bc_fix_generation"]))
        payload["floor_bc"] = np.array(str(bc_fix_meta["floor_bc"]))
        payload["lid_bc"] = np.array(str(bc_fix_meta["lid_bc"]))
        fk = bc_fix_meta.get("floor_plane_k")
        payload["floor_plane_k"] = np.array([-1 if fk is None else int(fk)], dtype=np.int32)
        if bc_fix_meta.get("lid_ramp_cells") is not None:
            # lid (a′) ramp members only with a ramp: (a) / k_floor states keep the same members
            payload["lid_ramp_cells"] = np.array([float(bc_fix_meta["lid_ramp_cells"])], dtype=np.float64)
            payload["lid_ramp_shape"] = np.array(str(bc_fix_meta["lid_ramp_shape"]))
        if bc_fix_meta.get("lid_control") == "two_stage_servo":
            # w1f_route_ii_bc_v2 (W1E-RII-P2-02 / W1F-LRP-P2-02): 1:1 receipt <-> .npz alignment incl. floor_plane_box
            fpb = bc_fix_meta.get("floor_plane_box")
            payload["floor_plane_box"] = np.array([float("nan") if fpb is None else float(fpb)], dtype=np.float64)
            payload["lid_control"] = np.array(str(bc_fix_meta["lid_control"]))
            payload["lid_slow_trigger_frac"] = np.array([float(bc_fix_meta["lid_slow_trigger_frac"])], dtype=np.float64)
            payload["lid_slow_factor"] = np.array([float(bc_fix_meta["lid_slow_factor"])], dtype=np.float64)
            payload["lid_servo_kp"] = np.array([float(bc_fix_meta["lid_servo_kp"])], dtype=np.float64)
    np.savez_compressed(sp, **payload)
    return sp


def analyze_saved_state_npz(
    npz_path,
    *,
    state="load",
    r_gb=None,
    r_asr_ohm_m2=None,
    sigma_bulk_s_m=None,
    downsample=1,
    maxiter=5000,
):
    """Reload a saved benchmark state NPZ and recompute common-operator voxel, contact, and GB transport metrics (R1-01/R1-03)."""
    if state not in ("load", "unload"):
        raise ValueError(f"state must be 'load' or 'unload', got {state!r}")
    if isinstance(downsample, bool) or not isinstance(downsample, (int, np.integer)) or int(downsample) < 1:
        raise ValueError(f"downsample must be a positive integer >= 1, got {downsample!r} (R1-03)")
    if isinstance(r_gb, bool) or isinstance(r_asr_ohm_m2, bool) or isinstance(sigma_bulk_s_m, bool):
        raise ValueError("r_gb / r_asr_ohm_m2 / sigma_bulk_s_m must not be boolean (R1-03)")
    if (r_asr_ohm_m2 is None) != (sigma_bulk_s_m is None):
        raise ValueError("Both --r-asr and --sigma-bulk must be provided together (R1-03)")
    if r_asr_ohm_m2 is not None and r_gb is not None:
        raise ValueError("Specify either dimensionless --r-gb OR physical (--r-asr, --sigma-bulk), not both (R1-03)")
    with np.load(Path(npz_path), allow_pickle=False) as d:
        nx = int(d["nx"][0])
        ny = int(d["ny"][0])
        lx_um = float(d["lx_um"][0])
        ly_um = float(d["ly_um"][0])
        z_floor_box = float(d["z_floor_box"][0])
        pvol_se_box = float(d["pvol_se_box"][0]) if "pvol_se_box" in d else None
        pvol_am_box = float(d["pvol_am_box"][0]) if ("pvol_am_box" in d and float(d["pvol_am_box"][0]) > 0.0) else None
        se_gids = d["se_gids"] if "se_gids" in d else None
        am_r_box = d["am_radii_box"]
        if state == "load":
            se_pts = d["se_pts_load"]
            am_c = d["am_centers_load_box"]
            z_top = float(d["z_after_load"][0])
            am_pts = d["am_pts_load"] if "am_pts_load" in d else None
            vox_gid_cache = d["vox_se_gid_load"] if "vox_se_gid_load" in d else None
        else:
            se_pts = d["se_pts_ul"]
            am_c = d["am_centers_ul_box"]
            z_top = z_floor_box + float(d["z_bed_ul_um"][0]) / lx_um
            am_pts = d["am_pts_ul"] if "am_pts_ul" in d else None
            vox_gid_cache = d["vox_se_gid_ul"] if "vox_se_gid_ul" in d else None
        am_gids = d["am_gids"] if "am_gids" in d else None
        shift = d["grid_origin_shift_dx"].tolist() if "grid_origin_shift_dx" in d else [0.0, 0.0, 0.0]
        pack_sha = str(d["pack_sha256"].item()) if "pack_sha256" in d else ""
        am_model = str(d["am_model"].item()) if "am_model" in d else ""

    if se_gids is not None:
        se_gids = _validate_nonneg_int64_grain_ids(se_gids, context="Saved NPZ se_gids", expected_len=len(se_pts))
    if vox_gid_cache is not None:
        _validate_nonneg_int64_grain_ids(
            vox_gid_cache,
            context=f"Saved NPZ vox_se_gid_{'load' if state == 'load' else 'ul'}",
            allow_void_sentinel=True,
        )

    res = compute_voxel_metrics_and_tau2(
        se_pts, am_c, am_r_box, nx, ny, z_floor_box, z_top, lx_um, ly_um,
        downsample=int(downsample),
        am_pts_box=am_pts,
        am_gids=am_gids,
        r_gb=r_gb,
        se_grain_ids_pts=se_gids,
        maxiter=int(maxiter),
        pvol_se_box=pvol_se_box,
        pvol_am_box=pvol_am_box,
        r_asr_ohm_m2=r_asr_ohm_m2,
        sigma_bulk_s_m=sigma_bulk_s_m,
    )
    res["state_loaded"] = state
    res["grid_origin_shift_dx"] = shift
    res["pack_sha256"] = pack_sha
    res["am_model"] = am_model
    return res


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

def compute_3way_physical_clock_schedule(
    *,
    am_model,
    lx_um,
    d_se_um,
    cells_per_d_se,
    e_se_gpa,
    nu_se,
    e_am_gpa,
    nu_am,
    platen_mach,
    max_v_over_cs=0.04,
    hold_steps=400,
    max_unload_steps=16000,
    detach_frames=20,
    detach_extra_steps=500,
    substeps_per_frame=20,
    clock_ref_cells_per_d_se=6,
    dens_gen=None,
):
    """Pure-NumPy resolution- & model-independent physical clock schedule for hold/unload/detach (R1-06/W1C-02).

    Uses actual grid dx for CFL stability (dt) while pinning physical hold, unload-travel, detach-confirm,
    and detach-stabilization durations to the fixed clock_ref_cells_per_d_se=6 SE reference clock (dt_clock_ref).
    Guarantees 6c, 8c, and 12c share identical physical hold/unload/detach durations (eliminating the 0.75x
    8c hold-time shrinkage observed in Wave 1B while keeping 6c bit-identical to dt_se_ref).
    """
    if am_model not in ("hard_rigid", "hertz_rigid", "full_mpm"):
        raise ValueError(f"Unsupported am_model={am_model!r}")
    _rho_am, _rho_se, rho_am_rel, _drec = _resolve_benchmark_densities(dens_gen)
    sub_n = max(1, int(substeps_per_frame))
    nx = max(4, int(round(float(lx_um) * float(cells_per_d_se) / float(d_se_um))))
    dx = 1.0 / float(nx)
    nx_clock_ref = max(4, int(round(float(lx_um) * float(clock_ref_cells_per_d_se) / float(d_se_um))))
    dx_clock_ref = 1.0 / float(nx_clock_ref)

    cfl_se = s3d.compute_cfl_dt_3d(e_se_gpa, nu_se, dx, rho=1.0, cfl=0.20)
    cfl_am = s3d.compute_cfl_dt_3d(e_am_gpa, nu_am, dx, rho=rho_am_rel, cfl=0.20)
    cfl_clock_ref = s3d.compute_cfl_dt_3d(e_se_gpa, nu_se, dx_clock_ref, rho=1.0, cfl=0.20)
    dt_se_ref = float(cfl_se["dt"])
    dt_clock_ref = float(cfl_clock_ref["dt"])
    dt = float(min(cfl_se["dt"], cfl_am["dt"]) if am_model == "full_mpm" else dt_se_ref)

    vw_ref_info = s3d.compute_quasistatic_v_wall(
        cfl_se["c_p"], cfl_se["c_s"], platen_mach=0.01, max_v_over_cs=max_v_over_cs
    )
    vw_info = s3d.compute_quasistatic_v_wall(
        cfl_se["c_p"], cfl_se["c_s"], platen_mach=platen_mach, max_v_over_cs=max_v_over_cs
    )
    v_wall = float(vw_info["v_wall"])
    hold_time_phys_target = float(hold_steps) * dt_clock_ref
    hold_steps_eff = max(1, int(round(hold_time_phys_target / dt)))
    unload_travel_box_cap = float(max_unload_steps) * dt_clock_ref * float(vw_ref_info["v_wall"])
    max_unload_steps_eff = max(int(max_unload_steps), int(round(unload_travel_box_cap / max(v_wall * dt, 1e-12))))
    detach_confirm_phys_target = float(detach_frames * sub_n) * dt_clock_ref
    detach_confirm_steps_target = max(1, int(round(detach_confirm_phys_target / dt)))
    detach_stab_phys_target = float(detach_extra_steps) * dt_clock_ref
    detach_extra_steps_target = max(1, int(round(detach_stab_phys_target / dt)))
    return dict(
        cfl_se=cfl_se,
        cfl_am=cfl_am,
        dt_se_ref=dt_se_ref,
        dt_clock_ref=dt_clock_ref,
        dt=dt,
        vw_ref_info=vw_ref_info,
        vw_info=vw_info,
        v_wall=v_wall,
        hold_time_phys_target=hold_time_phys_target,
        hold_steps_eff=hold_steps_eff,
        unload_travel_box_cap=unload_travel_box_cap,
        max_unload_steps_eff=max_unload_steps_eff,
        detach_confirm_phys_target=detach_confirm_phys_target,
        detach_confirm_steps_target=detach_confirm_steps_target,
        detach_stab_phys_target=detach_stab_phys_target,
        detach_extra_steps_target=detach_extra_steps_target,
    )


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
    grid_origin_shift_dx=0.0,
    seed=101,
    arch="cuda",
    gpu_mem_gb=18.0,
    label=None,
    dens_gen=None,
    floor_bc="legacy",
    lid_bc="legacy",
    lid_ramp_cells=None,
    lid_ramp_shape="linear",
    lid_control="constant_v_fixed_hold",
    lid_slow_trigger_frac=LID_SLOW_TRIGGER_FRAC_DEFAULT,
    lid_slow_factor=LID_SLOW_FACTOR_DEFAULT,
    lid_servo_kp=LID_SERVO_KP_DEFAULT,
):
    """Run Model 1 (hard_rigid), Model 2 (hertz_rigid), or Model 3 (full_mpm) on identical 3D packing.

    floor_bc / lid_bc = route (ii) wall-BC fix (see FLOOR_BC_MODES / LID_BC_MODES); 'legacy' keeps the old kernel.
    lid_ramp_cells / lid_ramp_shape = lid (a′) ramp, only with lid_bc='linear' (None = the (a) kernel unchanged).
    lid_control = Wave 1F v2 lid (b) temporal control ('constant_v_fixed_hold' keeps v1/legacy byte-identical).
    """
    floor_bc, lid_bc = validate_bc_modes(
        floor_bc, lid_bc, grid_origin_shift_dx, cells_per_d_se=cells_per_d_se, lx_um=lx_um
    )
    lid_ramp_cells, lid_ramp_shape = validate_lid_ramp(lid_bc, lid_ramp_cells, lid_ramp_shape)
    lid_control, lid_slow_trigger_frac, lid_slow_factor, lid_servo_kp = validate_lid_control(
        lid_control, lid_slow_trigger_frac, lid_slow_factor, lid_servo_kp
    )
    import taichi as ti

    if am_model not in ("hard_rigid", "hertz_rigid", "full_mpm"):
        raise ValueError(f"Unsupported am_model={am_model!r}")

    t_start = time.monotonic()
    init_st = prepare_shifted_3way_initial_state(
        am_model=am_model,
        lx_um=lx_um,
        ly_um=ly_um,
        lz_um=lz_um,
        d_am_um=d_am_um,
        d_se_um=d_se_um,
        am_wt_frac=am_wt_frac,
        n_am_target=n_am_target,
        cells_per_d_se=cells_per_d_se,
        seed=seed,
        grid_origin_shift_dx=grid_origin_shift_dx,
        dens_gen=dens_gen,
    )
    pack = init_st["pack"]
    rho_am_rel_val = float(init_st["rho_am_rel"])
    dens_meta = init_st["dens_meta"]
    nx = init_st["nx"]
    ny = init_st["ny"]
    nz = init_st["nz"]
    dx = init_st["dx"]
    inv_dx = float(nx)
    ly_box = init_st["ly_box"]
    box_area = init_st["box_area"]
    shift_xyz = init_st["grid_origin_shift_dx"]
    z_floor_box = init_st["z_floor_box"]
    z_lid_init = init_st["z_lid_init"]
    solid_vol_box = init_st["solid_vol_box"]
    por0 = init_st["por0"]
    n_am = init_st["n_am"]
    n_se = init_st["n_se"]
    am_c_um = pack["am_centers_um"]
    am_r_um = pack["am_radii_um"]
    k_am = init_st["k_am"]
    k_se = init_st["k_se"]
    n_fields = init_st["n_fields"]
    n_pts = init_st["n_pts"]
    n_pts_se = init_st["n_pts_se"]
    n_pts_am = init_st["n_pts_am"]
    pvol_se = init_st["pvol_se"]
    pvol_am = init_st["pvol_am"]
    se_fids_local = init_st["se_fids_local"]
    se_gid_pts = init_st["se_gid_pts"]
    am_gid_pts = init_st["am_gid_pts"]
    am_c_box_init = init_st["am_c_box_init"]
    am_r_box = init_st["am_r_box"]
    am_vol_box = init_st["am_vol_box"]
    am_m_box = init_st["am_m_box"]
    am_I_box = init_st["am_I_box"]
    pts_all = init_st["pts_all"]
    fids_all = init_st["fids_all"]
    phase_all = init_st["phase_all"]
    gid_all = init_st["gid_all"]

    # Route (ii) wall BC: host-side integer floor plane (kernel compares integers) and linear lid flag.
    floor_k_on = (floor_bc == "k_floor")
    lid_linear = (lid_bc == "linear")
    # lid (a′) ramp (sub-option of 'linear'): kernel constants half-width and 1/width (W = 1 -> 0.5 and 1.0 exactly)
    lid_ramp_on = (lid_ramp_cells is not None)
    lid_ramp_smooth = (lid_ramp_shape == "smoothstep")
    lid_ramp_half = 0.5 * float(lid_ramp_cells) if lid_ramp_on else 0.5
    lid_ramp_inv = 1.0 / float(lid_ramp_cells) if lid_ramp_on else 1.0
    k_floor_pin = -1
    if floor_k_on:
        k_floor_pin = resolve_k_floor(init_st["z_floor_base_cells"], shift_xyz[2])
        if float(k_floor_pin) * dx != float(z_floor_box):
            raise RuntimeError(
                f"k_floor plane {k_floor_pin} * dx != z_floor_box {z_floor_box!r}: fixed plane and nominal floor differ"
            )
    # Receipt / npz keys only when a fix is on: legacy receipts and states stay byte-identical.
    bc_fix_meta = make_bc_fix_meta(
        floor_bc, lid_bc, k_floor_pin, dx, lid_ramp_cells, lid_ramp_shape,
        lid_control=lid_control,
        lid_slow_trigger_frac=lid_slow_trigger_frac,
        lid_slow_factor=lid_slow_factor,
        lid_servo_kp=lid_servo_kp,
    )

    # Elastic wave speeds & CFL (identical physical v_wall & resolution-/model-independent physical hold/unload/detach clock, R1-06/W1C-02!)
    sub_n = max(1, int(substeps_per_frame))
    clk = compute_3way_physical_clock_schedule(
        am_model=am_model,
        lx_um=lx_um,
        d_se_um=d_se_um,
        cells_per_d_se=cells_per_d_se,
        e_se_gpa=e_se_gpa,
        nu_se=nu_se,
        e_am_gpa=e_am_gpa,
        nu_am=nu_am,
        platen_mach=platen_mach,
        max_v_over_cs=max_v_over_cs,
        hold_steps=hold_steps,
        max_unload_steps=max_unload_steps,
        detach_frames=detach_frames,
        detach_extra_steps=detach_extra_steps,
        substeps_per_frame=sub_n,
        clock_ref_cells_per_d_se=6,
        dens_gen=dens_gen,
    )
    cfl_se = clk["cfl_se"]
    cfl_am = clk["cfl_am"]
    dt_se_ref = clk["dt_se_ref"]
    dt_clock_ref = clk["dt_clock_ref"]
    dt = clk["dt"]
    vw_ref_info = clk["vw_ref_info"]
    vw_info = clk["vw_info"]
    v_wall = clk["v_wall"]
    hold_time_phys_target = clk["hold_time_phys_target"]
    hold_steps_eff = clk["hold_steps_eff"]
    unload_travel_box_cap = clk["unload_travel_box_cap"]
    max_unload_steps_eff = clk["max_unload_steps_eff"]
    detach_confirm_phys_target = clk["detach_confirm_phys_target"]
    detach_confirm_steps_target = clk["detach_confirm_steps_target"]
    detach_stab_phys_target = clk["detach_stab_phys_target"]
    detach_extra_steps_target = clk["detach_extra_steps_target"]
    beta_pos_val = float(beta_pos)
    h_box_ref = max(z_lid_init - z_floor_box, dx)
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
    frame_ptop_max_sub = ti.field(dtype=ti.f32, shape=())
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

    @ti.func
    def add_top_impulse(f, imp_t):
        if ti.static(is_full_mpm):
            if f < k_am:
                ti.atomic_add(top_imp_am[None], imp_t)
            else:
                ti.atomic_add(top_imp_se[None], imp_t)
        else:
            ti.atomic_add(top_imp_se[None], imp_t)

    @ti.kernel
    def init_F():
        for p in range(n_pts):
            F[p] = ti.Matrix.identity(ti.f32, 3)

    init_F()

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
            mp_p = (rho_am_rel_val * pvol_am) if is_am_p == 1 else pvol_se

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
                        h_eff = ti.max(z_lid - z_floor_box, dx)
                        frac = ti.min(ti.max((z_node - z_floor_box) / h_eff, 0.0), 1.0)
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
                pin_floor = z_node <= z_floor_box
                if ti.static(floor_k_on):
                    pin_floor = k <= k_floor_pin
                if pin_floor and gv[2] < 0.0:
                    imp_b = -m * gv[2]
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(bot_imp_am[None], imp_b)
                        else:
                            ti.atomic_add(bot_imp_se[None], imp_b)
                    else:
                        ti.atomic_add(bot_imp_se[None], imp_b)
                    gv[2] = 0.0
                if ti.static(lid_ramp_on):
                    # lid (a′): ramp of width W cells centred on the lid (W = 1 linear = the (a) weight)
                    t_lid = ti.min(ti.max((ti.cast(k, ti.f32) + lid_ramp_half - z_lid * inv_dx) * lid_ramp_inv, 0.0), 1.0)
                    c_lid = t_lid
                    if ti.static(lid_ramp_smooth):
                        c_lid = t_lid * t_lid * (3.0 - 2.0 * t_lid)
                    if c_lid > 0.0 and gv[2] > v_plate_z:
                        add_top_impulse(f, m * c_lid * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z + (1.0 - c_lid) * (gv[2] - v_plate_z)
                elif ti.static(lid_linear):
                    c_lid = ti.min(ti.max(ti.cast(k, ti.f32) + 0.5 - z_lid * inv_dx, 0.0), 1.0)
                    if c_lid > 0.0 and gv[2] > v_plate_z:
                        add_top_impulse(f, m * c_lid * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z + (1.0 - c_lid) * (gv[2] - v_plate_z)
                else:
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
                        if dist2 <= ra * ra and dist2 > 1e-20:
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
                            h_eff = ti.max(z_lid - z_floor_box, dx)
                            frac = ti.min(ti.max((am_x[a][2] - z_floor_box) / h_eff, 0.0), 1.0)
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
                    # Exact PGS unilateral velocity-impulse solver with SHARED physical contact point (R1-06)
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
                                    alpha_c = am_r[a] / rsum
                                    la_c = alpha_c * dist
                                    lb_c = (1.0 - alpha_c) * dist
                                    ra_c = la_c * n_ab
                                    rb_c = -lb_c * n_ab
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
                                            m_eff_t = 1.0 / (w_tot + la_c * la_c * am_inv_I[a] + lb_c * lb_c * am_inv_I[b])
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
                            pen_bot = (z_floor_box + ra) - am_x[a][2]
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
                    # Two-pass symmetric 140 GPa Hertz + Tsuji-Tanaka damping with SHARED physical contact point (R1-06)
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
                                    alpha_c = ra / rsum
                                    la_c = alpha_c * dist
                                    lb_c = (1.0 - alpha_c) * dist
                                    ra_c = -la_c * n_ba
                                    rb_c = lb_c * n_ba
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
                                            m_eff_t = 1.0 / (am_inv_m[a] + am_inv_m[b] + la_c * la_c * am_inv_I[a] + lb_c * lb_c * am_inv_I[b])
                                            f_t_mag = ti.min(mu_aa_c * f_n, m_eff_t * vt_norm / dt)
                                            f_t = -(f_t_mag / vt_norm) * v_t
                                            f_vec += f_t
                                            t_tot += ra_c.cross(f_t)
                                    f_tot += f_vec
                        # AM-Floor (z = z_floor_box)
                        pen_bot = (z_floor_box + ra) - am_x[a][2]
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
                pin_floor = z_node <= z_floor_box
                if ti.static(floor_k_on):
                    pin_floor = k <= k_floor_pin
                if pin_floor and gv[2] < 0.0:
                    imp_b = -m * gv[2]
                    if ti.static(is_full_mpm):
                        if f < k_am:
                            ti.atomic_add(bot_imp_am[None], imp_b)
                        else:
                            ti.atomic_add(bot_imp_se[None], imp_b)
                    else:
                        ti.atomic_add(bot_imp_se[None], imp_b)
                    gv[2] = 0.0
                if ti.static(lid_ramp_on):
                    # lid (a′): ramp of width W cells centred on the lid (W = 1 linear = the (a) weight)
                    t_lid = ti.min(ti.max((ti.cast(k, ti.f32) + lid_ramp_half - z_lid * inv_dx) * lid_ramp_inv, 0.0), 1.0)
                    c_lid = t_lid
                    if ti.static(lid_ramp_smooth):
                        c_lid = t_lid * t_lid * (3.0 - 2.0 * t_lid)
                    if c_lid > 0.0 and gv[2] > v_plate_z:
                        add_top_impulse(f, m * c_lid * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z + (1.0 - c_lid) * (gv[2] - v_plate_z)
                elif ti.static(lid_linear):
                    c_lid = ti.min(ti.max(ti.cast(k, ti.f32) + 0.5 - z_lid * inv_dx, 0.0), 1.0)
                    if c_lid > 0.0 and gv[2] > v_plate_z:
                        add_top_impulse(f, m * c_lid * (gv[2] - v_plate_z))
                        gv[2] = v_plate_z + (1.0 - c_lid) * (gv[2] - v_plate_z)
                else:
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
                    ti.atomic_add(ke_am_step[None], 0.5 * (rho_am_rel_val * pvol_am) * new_v.dot(new_v))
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
        if pt_tot > frame_ptop_max_sub[None]:
            frame_ptop_max_sub[None] = pt_tot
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
            gids = am_gid_pts
            mp_a = rho_am_rel_val * pvol_am
            ke_tr_tot = 0.0
            ke_rot_tot = 0.0
            ke_int_tot = 0.0
            for a in range(n_am):
                m = (gids == a)
                dec = decompose_periodic_rigid_ke_numpy(am_x_pts[m], am_v_pts[m], mp_a, ly_box, lx_box=1.0)
                c_box[a] = dec["c_box"]
                v_box[a] = dec["v_cm"]
                w_box[a] = dec["w_a"]
                ke_tr_tot += dec["ke_trans"]
                ke_rot_tot += dec["ke_rot"]
                ke_int_tot += dec["ke_int"]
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
    frame_ptop_max_sub[None] = 0.0
    substep_kernel(z_lid, 0.0, 2)
    ti.sync()
    mem_after_alloc = s3d.query_gpu_mem_mb()

    t_run = time.monotonic()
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

    two_stage_on = (lid_control == "two_stage_servo")
    v_slow = lid_slow_factor * v_wall
    stage2_latched = False
    stage2_latch_step = None
    steps_load_stage1 = 0
    steps_load_stage2 = 0
    last_load_pt_fr = 0.0

    for fr in range(1, max_load_frames + 1):
        frame_ptop_se_sum[None] = 0.0
        frame_ptop_am_sum[None] = 0.0
        frame_pbot_se_sum[None] = 0.0
        frame_pbot_am_sum[None] = 0.0
        frame_ptop_max_sub[None] = 0.0
        v_cur = v_slow if (two_stage_on and stage2_latched) else v_wall
        for _ in range(sub_n):
            z_lid = max(z_floor_box + 3.0 * dx, z_lid - v_cur * dt)
            substep_kernel(z_lid, -v_cur, 0)
            steps_load_done += 1
        if two_stage_on:
            if stage2_latched:
                steps_load_stage2 += sub_n
            else:
                steps_load_stage1 += sub_n
        pt_se = float(frame_ptop_se_sum[None]) / sub_n
        pt_am = float(frame_ptop_am_sum[None]) / sub_n
        pb_se = float(frame_pbot_se_sum[None]) / sub_n
        pb_am = float(frame_pbot_am_sum[None]) / sub_n
        pt_fr = pt_se + pt_am
        pb_fr = pb_se + pb_am
        last_load_pt_fr = pt_fr
        f_am_t = pt_am / max(pt_fr, 1e-12)
        f_am_b = pb_am / max(pb_fr, 1e-12)
        w_ext_load += pt_fr * box_area * (v_cur * dt * sub_n)
        max_ptop_frame = max(max_ptop_frame, pt_fr)
        por_fr = 1.0 - solid_vol_box / (box_area * max(z_lid - z_floor_box, dx))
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
            tr_row = dict(
                phase="load", step=steps_load_done, z_lid_um=round((z_lid - z_floor_box) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(pt_fr, 5), p_bot_gpa=round(pb_fr, 5),
                f_am_top=round(f_am_t, 4), f_am_bot=round(f_am_b, 4),
                max_vam_over_vw=round(mv_r, 4), rms_vam_over_vw=round(rv_r, 4), rms_wamr_over_vw=round(rw_r, 4),
                ke_am=round(ke_am_now, 8), ke_se=round(ke_se_now, 8),
            )
            if two_stage_on:
                tr_row["lid_stage"] = 2 if stage2_latched else 1
            trace.append(tr_row)

        if two_stage_on and (not stage2_latched) and (por_fr <= por0 - 0.05) and (pt_fr >= lid_slow_trigger_frac * float(target_gpa)):
            stage2_latched = True
            stage2_latch_step = steps_load_done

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
                phase="load_target", step=steps_load_done, z_lid_um=round((z_lid - z_floor_box) * lx_um, 4),
                porosity=round(por_fr, 5), p_top_gpa=round(pt_fr, 5), p_bot_gpa=round(pb_fr, 5),
                f_am_top=round(f_am_t, 4), f_am_bot=round(f_am_b, 4),
                ke_am=round(ke_am_now, 8), ke_se=round(ke_se_now, 8),
            ))
            break

    z_at_target = z_lid
    z_after_load = z_lid

    # Hold phase (R1-06 fix: exact final partial frame -> exact hold_steps_eff matching physical hold time!)
    steps_hold_done = 0
    p_top_hold = 0.0
    p_bot_hold = 0.0
    f_am_top_hold = 0.0
    hold_servo_ptop_hist = []
    hold_servo_pbot_hist = []
    hold_servo_max_abs_v_ratio = 0.0
    if not aborted_nonfinite:
        p_top_prev = last_load_pt_fr
        hold_fr_idx = 0
        while steps_hold_done < hold_steps_eff:
            hold_fr_idx += 1
            n_sub_h = min(sub_n, hold_steps_eff - steps_hold_done)
            frame_ptop_se_sum[None] = 0.0
            frame_ptop_am_sum[None] = 0.0
            frame_pbot_se_sum[None] = 0.0
            frame_pbot_am_sum[None] = 0.0
            frame_ptop_max_sub[None] = 0.0
            if two_stage_on:
                v_servo = compute_two_stage_servo_velocity(p_top_prev, target_gpa, v_slow, lid_servo_kp)
                hold_servo_max_abs_v_ratio = max(hold_servo_max_abs_v_ratio, abs(v_servo) / max(v_slow, 1e-18))
                z_before_h = z_lid
                for _ in range(n_sub_h):
                    z_next = max(z_floor_box + 3.0 * dx, min(z_lid_init, z_lid + v_servo * dt))
                    v_eff = (z_next - z_lid) / dt
                    z_lid = z_next
                    substep_kernel(z_lid, v_eff, 2)
                    steps_hold_done += 1
            else:
                for _ in range(n_sub_h):
                    substep_kernel(z_lid, 0.0, 2)
                    steps_hold_done += 1
            pt_se = float(frame_ptop_se_sum[None]) / float(n_sub_h)
            pt_am = float(frame_ptop_am_sum[None]) / float(n_sub_h)
            p_top_hold = pt_se + pt_am
            p_bot_hold = (float(frame_pbot_se_sum[None]) + float(frame_pbot_am_sum[None])) / float(n_sub_h)
            f_am_top_hold = pt_am / max(p_top_hold, 1e-12)
            if two_stage_on:
                p_top_prev = p_top_hold
                w_ext_load += p_top_hold * box_area * (z_before_h - z_lid)
                hold_servo_ptop_hist.append(p_top_hold)
                hold_servo_pbot_hist.append(p_bot_hold)
                if hold_fr_idx == 1 or hold_fr_idx % int(trace_every_frames) == 0 or steps_hold_done >= hold_steps_eff:
                    trace.append(dict(
                        phase="hold_servo", step=steps_load_done + steps_hold_done,
                        z_lid_um=round((z_lid - z_floor_box) * lx_um, 4),
                        p_top_gpa=round(p_top_hold, 5), p_bot_gpa=round(p_bot_hold, 5),
                        f_am_top=round(f_am_top_hold, 4), v_servo_over_vslow=round(v_servo / max(v_slow, 1e-18), 4),
                    ))
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break
    if two_stage_on:
        z_after_load = z_lid

    ti.sync()
    am_c_load_box, am_v_load, am_w_load, se_pts_load, am_pts_load, ke_dec_load = extract_am_kinematics()
    phi_def_load = compute_deformed_solid_vol_box() / (box_area * max(z_after_load - z_floor_box, dx))
    am_c_load_um = am_c_load_box * float(lx_um)
    am_c_load_um[:, 0] = (am_c_load_um[:, 0] - shift_xyz[0] * init_st["dx_um"]) % float(lx_um)
    am_c_load_um[:, 1] = (am_c_load_um[:, 1] - shift_xyz[1] * init_st["dx_um"]) % float(ly_um)
    am_c_load_um[:, 2] -= z_floor_box * float(lx_um)
    max_ov_load, mean_ov_load, n_am_cnt_load = compute_am_am_max_overlap_pct(am_c_load_um, am_r_um, lx_um, ly_um)
    vox_load = compute_voxel_metrics_and_tau2(
        se_pts_load, am_c_load_box, am_r_box, nx, ny, z_floor_box, z_after_load, lx_um, ly_um,
        downsample=int(voxel_downsample), am_pts_box=am_pts_load,
        am_gids=(am_gid_pts if is_full_mpm else None),
        se_grain_ids_pts=se_gid_pts,
        pvol_se_box=pvol_se,
        pvol_am_box=(pvol_am if is_full_mpm else None),
        return_vox=bool(save_state_path),
    )
    vox_load_arr = vox_load.pop("_vox", None)
    vox_load_gid_arr = vox_load.pop("_vox_se_gid", None)
    z_se_p995_load_um = float(np.percentile(se_pts_load[:, 2], 99.5) - z_floor_box) * lx_um if len(se_pts_load) > 0 else 0.0
    if is_full_mpm and am_pts_load is not None and len(am_pts_load) > 0:
        z_am_top_load_um = float(np.percentile(am_pts_load[:, 2], 99.5) - z_floor_box) * lx_um
    else:
        z_am_top_load_um = float(np.max(am_c_load_box[:, 2] + am_r_box) - z_floor_box) * lx_um
    z_bed_load_um = max(z_se_p995_load_um, z_am_top_load_um)

    # Unilateral U4/U8 Auto-Detach Unloading (R1-05/R1-06: substep-max recontact + exact physical confirm/stab windows!)
    steps_unload_done = 0
    p_top_ul_end = 0.0
    p_bot_ul_end = 0.0
    p_top_ul_max_sub_end = 0.0
    detached = False
    detach_stabilization_complete = False
    recontact_after_detach = False
    recontact_event_count = 0
    max_recontact_substep_gpa = 0.0
    detach_step = None
    extra_steps_rem = 0
    z_lid_cap = z_lid_init + 5.0 * dx
    if not aborted_nonfinite:
        consec_zero_steps = 0
        fr = 0
        while steps_unload_done < max_unload_steps_eff:
            fr += 1
            rem_budget = max_unload_steps_eff - steps_unload_done
            n_sub_u = s3d.compute_next_unload_substep_count(
                detached=detached,
                consec_zero_steps=consec_zero_steps,
                extra_steps_rem=extra_steps_rem,
                rem_budget=rem_budget,
                sub_n=sub_n,
                req_confirm_steps=detach_confirm_steps_target,
            )
            frame_ptop_se_sum[None] = 0.0
            frame_ptop_am_sum[None] = 0.0
            frame_pbot_se_sum[None] = 0.0
            frame_pbot_am_sum[None] = 0.0
            frame_ptop_max_sub[None] = 0.0
            for _ in range(n_sub_u):
                z_next = min(z_lid_cap, z_lid + v_wall * dt)
                v_plate_eff = (z_next - z_lid) / dt
                z_lid = z_next
                substep_kernel(z_lid, v_plate_eff, 1)
                steps_unload_done += 1
            p_top_ul_end = (float(frame_ptop_se_sum[None]) + float(frame_ptop_am_sum[None])) / float(n_sub_u)
            p_bot_ul_end = (float(frame_pbot_se_sum[None]) + float(frame_pbot_am_sum[None])) / float(n_sub_u)
            p_top_ul_max_sub_end = float(frame_ptop_max_sub[None])
            if int(nonfin_cnt[None]) > 0:
                aborted_nonfinite = True
                break
            st_u = s3d.advance_unload_detach_state(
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
                req_units=detach_confirm_steps_target,
                extra_units=detach_extra_steps_target,
            )
            consec_zero_steps = st_u["consec_zero"]
            detached = st_u["detached"]
            extra_steps_rem = st_u["extra_rem"]
            just_det = st_u["just_detached"]
            detach_step = st_u["detach_step"]
            recontact_after_detach = st_u["recontact_after_detach"]
            recontact_event_count = st_u["recontact_event_count"]
            max_recontact_substep_gpa = st_u["max_recontact_substep_gpa"]
            detach_stabilization_complete = st_u["stabilization_complete"]
            if fr == 1 or fr % int(trace_every_frames) == 0 or just_det or detach_stabilization_complete or steps_unload_done >= max_unload_steps_eff:
                trace.append(dict(
                    phase="unload_detach" if just_det else "unload",
                    step=steps_load_done + steps_hold_done + steps_unload_done,
                    t_phys=round((steps_load_done + steps_hold_done + steps_unload_done) * dt, 6),
                    z_lid_um=round((z_lid - z_floor_box) * lx_um, 4),
                    p_top_gpa=round(p_top_ul_end, 5),
                    p_top_max_sub_gpa=round(p_top_ul_max_sub_end, 5),
                    p_bot_gpa=round(p_bot_ul_end, 5),
                    ke_am=round(float(ke_am_step[None]), 8), ke_se=round(float(ke_se_step[None]), 8),
                ))
            if detach_stabilization_complete:
                break
        # R1-05 fail-closed: budget exhaustion before stabilization window finishes is NOT detached!
        if not detach_stabilization_complete:
            detached = False

    ti.sync()
    ke_am_ul_end = float(ke_am_step[None])
    ke_se_ul_end = float(ke_se_step[None])
    am_c_ul_box, am_v_ul, am_w_ul, se_pts_ul, am_pts_ul, ke_dec_ul = extract_am_kinematics()
    am_c_ul_um = am_c_ul_box * float(lx_um)
    am_c_ul_um[:, 0] = (am_c_ul_um[:, 0] - shift_xyz[0] * init_st["dx_um"]) % float(lx_um)
    am_c_ul_um[:, 1] = (am_c_ul_um[:, 1] - shift_xyz[1] * init_st["dx_um"]) % float(ly_um)
    am_c_ul_um[:, 2] -= z_floor_box * float(lx_um)
    max_ov_ul, mean_ov_ul, n_am_cnt_ul = compute_am_am_max_overlap_pct(am_c_ul_um, am_r_um, lx_um, ly_um)
    z_se_p995_ul_um = float(np.percentile(se_pts_ul[:, 2], 99.5) - z_floor_box) * lx_um if len(se_pts_ul) > 0 else 0.0
    if is_full_mpm and am_pts_ul is not None and len(am_pts_ul) > 0:
        z_am_top_ul_um = float(np.percentile(am_pts_ul[:, 2], 99.5) - z_floor_box) * lx_um
    else:
        z_am_top_ul_um = float(np.max(am_c_ul_box[:, 2] + am_r_box) - z_floor_box) * lx_um
    z_bed_ul_um = max(z_se_p995_ul_um, z_am_top_ul_um)
    por_ul_bed = 1.0 - solid_vol_box / (box_area * max(z_bed_ul_um / lx_um, dx))
    phi_def_ul = compute_deformed_solid_vol_box() / (box_area * max(z_bed_ul_um / lx_um, dx))
    spr_pct = ((z_bed_ul_um - z_bed_load_um) / max(z_bed_load_um, 1e-6)) * 100.0
    vox_ul = compute_voxel_metrics_and_tau2(
        se_pts_ul, am_c_ul_box, am_r_box, nx, ny, z_floor_box, z_floor_box + z_bed_ul_um / lx_um, lx_um, ly_um,
        downsample=int(voxel_downsample), am_pts_box=am_pts_ul,
        am_gids=(am_gid_pts if is_full_mpm else None),
        se_grain_ids_pts=se_gid_pts,
        pvol_se_box=pvol_se,
        pvol_am_box=(pvol_am if is_full_mpm else None),
        return_vox=bool(save_state_path),
    )
    vox_ul_arr = vox_ul.pop("_vox", None)
    vox_ul_gid_arr = vox_ul.pop("_vox_se_gid", None)

    state_npz_sha256 = None
    if save_state_path:
        saved_npz_p = save_benchmark_state_npz(
            save_state_path,
            se_pts_load=se_pts_load,
            se_pts_ul=se_pts_ul,
            se_gids=se_gid_pts,
            se_fids=se_fids_local,
            am_centers_load_box=am_c_load_box,
            am_centers_ul_box=am_c_ul_box,
            am_radii_box=am_r_box,
            z_floor_box=z_floor_box,
            z_after_load=z_after_load,
            z_bed_ul_um=z_bed_ul_um,
            z_bed_load_um=z_bed_load_um,
            dx=dx,
            lx_um=lx_um,
            ly_um=ly_um,
            lz_um=lz_um,
            nx=nx,
            ny=ny,
            pvol_se_box=pvol_se,
            pvol_am_box=(pvol_am if is_full_mpm else 0.0),
            am_pts_load=am_pts_load,
            am_pts_ul=am_pts_ul,
            am_gids=(am_gid_pts if is_full_mpm else None),
            sid_vox_load=vox_load_arr,
            sid_vox_ul=vox_ul_arr,
            vox_se_gid_load=vox_load_gid_arr,
            vox_se_gid_ul=vox_ul_gid_arr,
            grid_origin_shift_dx=shift_xyz,
            pack_sha256=pack["pack_sha256"],
            seed=seed,
            am_model=am_model,
            arm_name=name,
            mu_am_se=mu_as_c,
            platen_mach=float(platen_mach),
            cells_per_d_se=int(cells_per_d_se),
            dens_meta=dens_meta,
            bc_fix_meta=bc_fix_meta,
        )
        state_npz_sha256 = _sha256_file_hex(saved_npz_p)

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
        stabilization_complete=detach_stabilization_complete,
        recontact_after_detach=recontact_after_detach,
    )

    receipt = dict(
        label=str(label) if label else LABEL_DEFAULT,
        physics_result=False,
        stage3_go=False,
        three_dimensional_go=False,
        name=name,
        am_model=am_model,
        arch=arch,
        seed=int(seed),
        box_um=[lx_um, ly_um, lz_um],
        d_am_um=d_am_um,
        d_se_um=d_se_um,
        am_wt_actual=pack["am_wt_actual"],
        n_am=n_am,
        n_se=n_se,
        pack_sha256=pack["pack_sha256"],
        cells_per_d_se=int(cells_per_d_se),
        grid=[nx, ny, nz],
        dx_um=round(float(lx_um) / float(nx), 5),
        grid_origin_shift_dx=shift_xyz,
        z_floor_box=round(z_floor_box, 6),
        z_floor_um=round(z_floor_box * float(lx_um), 5),
        z_after_load_box=round(z_after_load, 6),
        z_lid_load_target_um=round((z_after_load - z_floor_box) * float(lx_um), 6),
        load_target_nz_expected=int(vox_load["vox_grid"][2]),
        h_bed_init_um=init_st["h_bed_init_um"],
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
        target_gpa=float(target_gpa),
        rho_am_rel=round(rho_am_rel_val, 5),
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
        dt_clock_ref=dt_clock_ref,
        v_wall=v_wall,
        steps_load=steps_load_done,
        steps_hold=steps_hold_done,
        steps_unload=steps_unload_done,
        t_load_phys=round(steps_load_done * dt, 6),
        t_hold_phys_target=round(hold_time_phys_target, 6),
        t_hold_phys=round(steps_hold_done * dt, 6),
        t_unload_phys=round(steps_unload_done * dt, 6),
        t_detach_confirm_phys_target=round(detach_confirm_phys_target, 6),
        t_detach_confirm_phys_actual=round(detach_confirm_steps_target * dt, 6),
        t_detach_stab_phys_target=round(detach_stab_phys_target, 6),
        t_detach_stab_phys_actual=round(detach_extra_steps_target * dt, 6),
        detach_confirm_steps_target=int(detach_confirm_steps_target),
        detach_extra_steps_target=int(detach_extra_steps_target),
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
        detach_stabilization_complete=detach_stabilization_complete,
        detach_extra_steps_remaining=int(extra_steps_rem),
        recontact_after_detach=recontact_after_detach,
        recontact_event_count=int(recontact_event_count),
        max_recontact_substep_gpa=round(float(max_recontact_substep_gpa), 6),
        detach_step=detach_step,
        p_top_unload_end_gpa=round(p_top_ul_end, 6),
        p_top_unload_end_max_sub_gpa=round(p_top_ul_max_sub_end, 6),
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
        state_npz_sha256=state_npz_sha256,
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
    if dens_meta is not None:
        receipt["dens_gen"] = dens_meta["dens_gen"]
        receipt["dens_g_cm3"] = dens_meta["dens_g_cm3"]
        receipt["dens_carried_from_gen1"] = dens_meta["dens_carried_from_gen1"]
        receipt["se_vol_frac_target"] = dens_meta["se_vol_frac_target"]
        receipt["se_vol_frac_realized"] = dens_meta["se_vol_frac_realized"]
    if bc_fix_meta is not None:
        receipt.update(bc_fix_meta)
    if two_stage_on:
        n_hf = len(hold_servo_ptop_hist)
        k25 = max(1, int(math.ceil(0.25 * n_hf))) if n_hf > 0 else 0
        pt_l25 = float(np.mean(hold_servo_ptop_hist[-k25:])) if k25 > 0 else 0.0
        pb_l25 = float(np.mean(hold_servo_pbot_hist[-k25:])) if k25 > 0 else 0.0
        receipt["lid_v_slow"] = v_slow
        receipt["lid_stage2_latched"] = bool(stage2_latched)
        receipt["lid_stage2_latch_step"] = stage2_latch_step
        receipt["steps_load_stage1"] = int(steps_load_stage1)
        receipt["steps_load_stage2"] = int(steps_load_stage2)
        receipt["z_at_target_box"] = round(float(z_at_target), 6)
        receipt["z_hold_servo_delta_dx"] = round(float((z_after_load - z_at_target) / dx), 5)
        receipt["hold_servo_frames"] = int(n_hf)
        receipt["hold_servo_max_abs_v_over_vslow"] = round(float(hold_servo_max_abs_v_ratio), 6)
        receipt["p_top_hold_last25_gpa"] = round(pt_l25, 5)
        receipt["p_bot_hold_last25_gpa"] = round(pb_l25, 5)
        receipt["hold_pressure_rel_err_end"] = round(abs(pt_l25 - float(target_gpa)) / max(float(target_gpa), 1e-12), 5)
    return receipt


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
    run.add_argument(
        "--grid-origin-shift", type=float, nargs="+", default=[0.0],
        help="Grid origin shift in dx units: 1 value (applied to x,y,z) or 3 values (sx sy sz), e.g. --grid-origin-shift 0.5",
    )
    run.add_argument("--seed", type=int, default=101)
    run.add_argument("--arch", default="cuda", choices=("cpu", "cuda"))
    run.add_argument("--gpu-mem", type=float, default=18.0)
    run.add_argument("--dens-gen", default=None, help="Optional density generation from scripts/additives.py (e.g. lab20261014); omit for legacy 4.77/1.87")
    run.add_argument(
        "--floor-bc", default="legacy", choices=FLOOR_BC_MODES,
        help="Floor BC: legacy (float32 node-height test, Wave 1C/1D/1E) or k_floor (host integer plane = nominal floor; integer z shift only)",
    )
    run.add_argument(
        "--lid-bc", default="legacy", choices=LID_BC_MODES,
        help="Lid BC: legacy (whole node layer at z_node >= z_lid) or linear (covered cell fraction per node layer)",
    )
    run.add_argument(
        "--lid-ramp-cells", type=float, default=None,
        help="Lid (a') ramp width in cells, centred on the lid; only with --lid-bc linear (omit = the (a) lid unchanged)",
    )
    run.add_argument(
        "--lid-ramp-shape", default="linear", choices=LID_RAMP_SHAPES,
        help="Lid (a') ramp shape (needs --lid-ramp-cells): linear or smoothstep",
    )
    run.add_argument(
        "--lid-control", default="constant_v_fixed_hold", choices=LID_CONTROL_MODES,
        help="Wave 1F v2 lid (b) temporal control: constant_v_fixed_hold (legacy/v1) or two_stage_servo",
    )
    run.add_argument("--lid-slow-trigger-frac", type=float, default=LID_SLOW_TRIGGER_FRAC_DEFAULT)
    run.add_argument("--lid-slow-factor", type=float, default=LID_SLOW_FACTOR_DEFAULT)
    run.add_argument("--lid-servo-kp", type=float, default=LID_SERVO_KP_DEFAULT)
    run.add_argument("--label", default=None)
    run.add_argument("--out", type=Path)

    sel = sub.add_parser("SELECT_3WAY", help="Evaluate fail-closed 3-way model-selection gate from 3 JSON receipts (R1-06)")
    sel.add_argument("--cand", type=Path, required=True, help="Candidate model receipt JSON (hard_rigid or hertz_rigid)")
    sel.add_argument("--oracle", type=Path, required=True, help="Oracle full_mpm receipt JSON")
    sel.add_argument("--cand-vhalf", type=Path, required=True, help="Candidate half-speed receipt JSON")
    sel.add_argument("--out", type=Path, default=None)

    anz = sub.add_parser("ANALYZE_STATE", help="Reload saved state NPZ and recompute common-operator contact & GB transport (R1-01/R1-03)")
    anz.add_argument("--state-npz", type=Path, required=True)
    anz.add_argument("--state", default="load", choices=("load", "unload"))
    anz.add_argument("--r-gb", type=float, default=None, help="Dimensionless GB resistance (mutually exclusive with --r-asr/--sigma-bulk)")
    anz.add_argument("--r-asr", type=float, default=None, help="Physical GB area-specific resistance [Ohm*m^2]")
    anz.add_argument("--sigma-bulk", type=float, default=None, help="Bulk SE ionic conductivity [S/m] for --r-asr")
    anz.add_argument("--downsample", type=int, default=1)
    anz.add_argument("--out", type=Path, default=None)

    eqs = sub.add_parser("EVAL_M3_QS", help="Evaluate fail-closed Wave 1C full_mpm quasi-static speed-halving gate (Mach v vs v/2)")
    eqs.add_argument("--arm-v", type=Path, required=True, help="full_mpm arm receipt JSON at speed v")
    eqs.add_argument("--arm-vhalf", type=Path, required=True, help="full_mpm arm receipt JSON at speed v/2")
    eqs.add_argument("--pair-role", default="auto", choices=("auto", "primary_mu25", "primary_mu00", "aux_mu25_v010_v005"))
    eqs.add_argument("--strict-arm-names", action="store_true", help="Require exact registered §3 arm names in receipts")
    eqs.add_argument("--out", type=Path, default=None)

    ems = sub.add_parser("EVAL_M3_SEEDS", help="Evaluate fail-closed Wave 1C full_mpm 3-seed dispersion summary (101/202/303)")
    ems.add_argument("--arms", type=Path, nargs="+", required=True, help="Three full_mpm arm receipt JSONs (distinct seeds 101, 202, 303)")
    ems.add_argument("--strict-arm-names", action="store_true", help="Require exact registered §3 arm names in receipts")
    ems.add_argument("--out", type=Path, default=None)

    egs = sub.add_parser("EVAL_GRID_SHIFT", help="Evaluate fail-closed Wave 1C full_mpm grid-refinement (6c->8c) and 0.5 dx origin-shift gate")
    egs.add_argument("--base", type=Path, required=True, help="6c shift=0.0 baseline receipt JSON")
    egs.add_argument("--refined", type=Path, required=True, help="8c shift=0.0 refined receipt JSON")
    egs.add_argument("--shifted", type=Path, required=True, help="6c shift=0.5 shifted receipt JSON")
    egs.add_argument("--strict-arm-names", action="store_true", help="Require exact registered §3 arm names in receipts")
    egs.add_argument("--out", type=Path, default=None)

    varm = sub.add_parser("VERIFY_WAVE1C_ARM", help="Verify one Wave 1C arm JSON + NPZ readability, registered role & cross-binding")
    varm.add_argument("--arm-name", required=True, choices=tuple(WAVE1C_REGISTERED_ARMS.keys()))
    varm.add_argument("--json", type=Path, required=True)
    varm.add_argument("--npz", type=Path, required=True)

    vev = sub.add_parser("VERIFY_WAVE1C_EVAL", help="Classify Wave 1C evaluator output into GO, SCIENTIFIC_HOLD, or TECH_ERROR")
    vev.add_argument("--kind", required=True, choices=("qs", "grid_shift", "seeds", "analyze"))
    vev.add_argument("--json", type=Path, required=True)
    vev.add_argument("--rc", type=int, required=True)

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
        shift_dx = parse_grid_origin_shift_dx(args.grid_origin_shift)
        try:
            validate_bc_modes(args.floor_bc, args.lid_bc, shift_dx, cells_per_d_se=args.cells, lx_um=args.lx)
            validate_lid_ramp(args.lid_bc, args.lid_ramp_cells, args.lid_ramp_shape)
            validate_lid_control(args.lid_control, args.lid_slow_trigger_frac, args.lid_slow_factor, args.lid_servo_kp)
        except ValueError as exc:
            print(f"RUN_3WAY refused before any work: {exc}", file=sys.stderr)
            return 2
        res = run_am_3way_benchmark(
            name=args.name, am_model=args.am_model, lx_um=args.lx, ly_um=args.ly, lz_um=args.lz,
            d_am_um=args.d_am, d_se_um=args.d_se, am_wt_frac=args.am_wt, n_am_target=args.n_am,
            cells_per_d_se=args.cells, target_gpa=args.target_gpa, platen_mach=args.platen_mach,
            mu_se_se=args.mu_se_se, mu_am_se=args.mu_am_se, mu_am_am=args.mu_am_am,
            hertz_e_rest=args.hertz_e, beta_pos=args.beta_pos, damp_load_dev=args.damp_load_dev,
            damp_unload=args.damp_unload, max_load_steps=args.max_load_steps, hold_steps=args.hold_steps,
            max_unload_steps=args.max_unload_steps, voxel_downsample=args.voxel_downsample,
            save_state_path=args.save_state, grid_origin_shift_dx=shift_dx, seed=args.seed,
            arch=args.arch, gpu_mem_gb=args.gpu_mem, label=args.label, dens_gen=args.dens_gen,
            floor_bc=args.floor_bc, lid_bc=args.lid_bc,
            lid_ramp_cells=args.lid_ramp_cells, lid_ramp_shape=args.lid_ramp_shape,
            lid_control=args.lid_control, lid_slow_trigger_frac=args.lid_slow_trigger_frac,
            lid_slow_factor=args.lid_slow_factor, lid_servo_kp=args.lid_servo_kp,
        )
        txt = json.dumps(res, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        summary = {k: v for k, v in res.items() if k not in ("trace", "am_centers_init_um", "am_centers_load_um", "am_centers_unload_um")}
        summary["n_trace_points"] = len(res["trace"])
        print(json.dumps(summary, indent=2))
        return 0 if res["verdict"]["u4_real_load_verified"] else 1
    if args.cmd == "SELECT_3WAY":
        cand_d = json.loads(args.cand.read_text(encoding="utf-8"))
        orac_d = json.loads(args.oracle.read_text(encoding="utf-8"))
        vhalf_d = json.loads(args.cand_vhalf.read_text(encoding="utf-8"))
        v_res = evaluate_3way_selection_verdict(cand_d, orac_d, vhalf_d)
        payload = dict(
            label=LABEL_DEFAULT,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            cand_name=cand_d.get("name"),
            oracle_name=orac_d.get("name"),
            cand_vhalf_name=vhalf_d.get("name"),
            selection_verdict=v_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if v_res["model_selection_go"] else 1
    if args.cmd == "ANALYZE_STATE":
        res = analyze_saved_state_npz(
            args.state_npz,
            state=args.state,
            r_gb=args.r_gb,
            r_asr_ohm_m2=args.r_asr,
            sigma_bulk_s_m=args.sigma_bulk,
            downsample=args.downsample,
        )
        payload = dict(
            label=LABEL_DEFAULT,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            analysis=res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if res["fv_converged"] else 1
    if args.cmd == "EVAL_M3_QS":
        av = json.loads(args.arm_v.read_text(encoding="utf-8"))
        avh = json.loads(args.arm_vhalf.read_text(encoding="utf-8"))
        q_res = evaluate_m3_quasistatic_gate(av, avh, pair_role=args.pair_role, require_exact_arm_names=args.strict_arm_names)
        payload = dict(
            label=LABEL_DEFAULT,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            arm_v_name=av.get("name"),
            arm_vhalf_name=avh.get("name"),
            quasistatic_verdict=q_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if q_res["m3_quasistatic_go"] else 1
    if args.cmd == "EVAL_M3_SEEDS":
        arms_d = [json.loads(p.read_text(encoding="utf-8")) for p in args.arms]
        s_res = evaluate_m3_multiseed_summary(arms_d, require_exact_arm_names=args.strict_arm_names)
        payload = dict(
            label=LABEL_DEFAULT,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            multiseed_summary=s_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if s_res["m3_multiseed_valid"] else 1
    if args.cmd == "EVAL_GRID_SHIFT":
        b_d = json.loads(args.base.read_text(encoding="utf-8"))
        r_d = json.loads(args.refined.read_text(encoding="utf-8"))
        s_d = json.loads(args.shifted.read_text(encoding="utf-8"))
        gs_res = evaluate_grid_and_shift_sensitivity(
            b_d, res_refined=r_d, res_shifted=s_d,
            wave1c_m3_strict=True,
            require_exact_arm_names=args.strict_arm_names,
        )
        payload = dict(
            label=LABEL_DEFAULT,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            base_name=b_d.get("name"),
            refined_name=r_d.get("name"),
            shifted_name=s_d.get("name"),
            grid_shift_verdict=gs_res,
        )
        txt = json.dumps(payload, indent=2)
        if args.out:
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(txt + "\n", encoding="utf-8")
        print(txt)
        return 0 if gs_res["grid_shift_gate_go"] else 1
    if args.cmd == "VERIFY_WAVE1C_ARM":
        vres = verify_wave1c_arm_bundle(args.arm_name, args.json, args.npz)
        print(json.dumps(vres, indent=2))
        return 0 if vres["verified"] else 1
    if args.cmd == "VERIFY_WAVE1C_EVAL":
        evr = verify_wave1c_eval_output(args.kind, args.json, args.rc)
        print(json.dumps(evr, indent=2))
        return 0 if evr["ok"] else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
