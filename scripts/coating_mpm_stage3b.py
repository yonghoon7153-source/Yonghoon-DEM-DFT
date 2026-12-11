#!/usr/bin/env python3
"""Coating 2D MPM Stage 3B (v2.3 ratified) — 7-Disk Cluster W_ad=0 Baseline (3B-0) & W* Sweep (3B-1).

Preregistration: docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md (v2.3, 2026-12-10)
Codex reviews: COAT3A1-3BV21-1210 (GO) · COAT3B-IMPL-1210 · COAT3B-IMPL2-1210 (IM-02/03/05/07/10 closure)

Strictly imports locked Stage 3A (`scripts/coating_mpm_stage3a.py`, sha256
4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2), Stage 2C, Stage 2B,
and all 7 pinned upstream sources read-only without modifying a single byte.

Scope labels (mandatory on all outputs):
  DEVELOPMENT_DATA_ONLY | physics_result=False | stage3_go=False | three_dimensional_go=False
  design_decision_note="S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"
"""
from __future__ import annotations

import os

for _thr_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ.setdefault(_thr_var, "1")

import argparse
from collections import deque
import concurrent.futures
import csv
import hashlib
import json
import math
import platform
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_cluster_stage2b as c2b  # noqa: E402
import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import coating_mpm_impact_pilot as pilot  # noqa: E402
import coating_mpm_stage3a as cm  # noqa: E402

# ---------------------------------------------------------------------------
# 0. Scope Labels & Ratified Stage 3B v2.3 Constants (§1, §2)
# ---------------------------------------------------------------------------

LABEL = cm.LABEL
DESIGN_DECISION_NOTE = cm.DESIGN_DECISION_NOTE
STAGE3B0_REGISTRATION = "coating_stage3b0_7disk_baseline_20261210_v2_3"
STAGE3B0_STUDY_SCOPE = "STAGE3B0_7DISK_CLUSTER_BASELINE_WAD0_V2_3"
STAGE3B1_REGISTRATION = "coating_stage3b1_7disk_wad_sweep_20261210_v2_3"
STAGE3B1_STUDY_SCOPE = "STAGE3B1_7DISK_CLUSTER_WAD_SWEEP_V2_3"
SE_SE_NORMAL_MODE_STAGE3B = "com_centerline"
BOUNDARY_EPS = 1e-12
# IM-02: tight IEEE-754 accumulation rounding tolerance covering max measured 7-arm sequential
# sim_time += dt_ph drift (1.17027e-11) with >85x margin while rejecting any sub-step shift > 1e-9.
TIME_STEP_FP_TOL = 1e-9
DIAG_SAMPLE_STRIDE_STEPS = 25

LOCKED_STAGE3A_SHA256 = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"
DEFAULT_ARM_LIMIT_S = 36.0 * 3600.0  # 36h default per-arm safety budget for 7-disk 36c runs

GRID_REF = 200
AM_CENTER = np.array([0.50, 0.220], dtype=float)
X_SHIFT_PHYS = 0.0
DY_LIFT = 0.0030

Y_BLADE0 = 0.5850
Y_B_END = 0.5300
Y_REL_END = 0.6050
U_PINCH = Y_BLADE0 - Y_B_END   # 0.0550
U_REL = Y_REL_END - Y_B_END    # 0.0750
T_DWELL = 1.0
T_HOLD_FREE = 2.0
T_TOTAL_STAGE3B = U_PINCH / cm.V_B + T_DWELL + U_REL / cm.V_B + T_HOLD_FREE
W_C309 = 10.0 * cm.T1_BESSEL   # 0.4161899064319647 (fixed physical time window)
TAIL_WINDOW_TIME = 5.0 * cm.T1_BESSEL

VALID_3CAT = frozenset({"ATTACHED", "SEPARATED", "DOMAIN_EXIT"})
VALID_3B_COMPLETE_STATUSES = frozenset({"COMPLETE", "COMPLETE_ALL_EXITED"})

STAGE3B_CODE_FILES_TO_HASH = (
    "scripts/coating_mpm_stage3b.py",
    "scripts/test_coating_mpm_stage3b.py",
    "scripts/coating_mpm_stage3a.py",
    "scripts/coating_mpm_cluster_stage2c.py",
    "scripts/coating_mpm_cluster_stage2b.py",
    "scripts/coating_mpm_cluster_pilot.py",
    "scripts/coating_mpm_impact_pilot.py",
    "docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md",
)


# ---------------------------------------------------------------------------
# 1. JSON-Safe Helpers & Core Geometry / Phase / Coverage / Exit Utilities
# ---------------------------------------------------------------------------

def _safe_dict(val: Any) -> dict[str, Any]:
    return val if isinstance(val, dict) else {}


def _safe_finite_float(val: Any) -> float | None:
    if isinstance(val, bool) or val is None:
        return None
    if not isinstance(val, (int, float, np.integer, np.floating)):
        return None
    try:
        fv = float(val)
    except (TypeError, ValueError, OverflowError):
        return None
    return fv if math.isfinite(fv) else None


def _safe_exact_int(val: Any) -> int | None:
    if isinstance(val, bool) or val is None:
        return None
    if isinstance(val, (int, np.integer)):
        return int(val)
    if not isinstance(val, (float, np.floating)):
        return None
    try:
        fv = float(val)
    except (TypeError, ValueError, OverflowError):
        return None
    if not math.isfinite(fv) or not fv.is_integer():
        return None
    return int(fv)


def _sanitize_json(obj: Any) -> Any:
    """Recursively replace non-finite floats with None so json.dumps(..., allow_nan=False) always succeeds."""
    if isinstance(obj, bool) or obj is None or isinstance(obj, (int, str)):
        return obj
    if isinstance(obj, float):
        return obj if math.isfinite(obj) else None
    if isinstance(obj, np.floating):
        fv = float(obj)
        return fv if math.isfinite(fv) else None
    if isinstance(obj, np.integer):
        return int(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return _sanitize_json(obj.tolist())
    if isinstance(obj, dict):
        return {str(k): _sanitize_json(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize_json(v) for v in obj]
    return obj


def _disk_intra_neighbor_pairs(cells: int) -> tuple[np.ndarray, np.ndarray]:
    """Return 4-connected orthogonal intra-disk neighbor index pairs (p1, p2) matching seed_single_disk_r3 order."""
    c = int(cells)
    limit = 4 * c * c
    coords = [
        (j, l)
        for j in range(-c, c)
        for l in range(-c, c)
        if (2 * j + 1) * (2 * j + 1) + (2 * l + 1) * (2 * l + 1) < limit
    ]
    idx_map = {pt: i for i, pt in enumerate(coords)}
    p1_list: list[int] = []
    p2_list: list[int] = []
    for i, (j, l) in enumerate(coords):
        nb_r = idx_map.get((j + 1, l))
        if nb_r is not None:
            p1_list.append(i)
            p2_list.append(nb_r)
        nb_u = idx_map.get((j, l + 1))
        if nb_u is not None:
            p1_list.append(i)
            p2_list.append(nb_u)
    return np.asarray(p1_list, dtype=int), np.asarray(p2_list, dtype=int)


def build_stage3b_cluster_geometry(seed: int, cells: int) -> dict[str, Any]:
    """Build ratified Stage 3B v2.2 7-disk geometry (x_shift_phys=0.0, dy_lift=+0.0030, independent dOmega_0,d)."""
    g = cm.validate_lattice_cells(int(cells), require_common_100=True)
    h = 1.0 / float(g)
    am_c = AM_CENTER.copy()

    se_centers_raw = c2b.build_7disk_se_cluster_seeded(am_c, cm.R_AM, cm.R_SE, GRID_REF, seed=int(seed))
    se_centers = se_centers_raw + np.array([X_SHIFT_PHYS, DY_LIFT], dtype=float)

    # Verify rigid lift preserves all 21 pairwise disk center distances to machine precision
    max_pw_err = 0.0
    for i in range(7):
        for j in range(i + 1, 7):
            d_raw = float(np.linalg.norm(se_centers_raw[i] - se_centers_raw[j]))
            d_new = float(np.linalg.norm(se_centers[i] - se_centers[j]))
            max_pw_err = max(max_pw_err, abs(d_new - d_raw))

    bmask_1, ap_1 = cm.compute_boundary_set_and_area(int(cells))
    p1_1, p2_1 = _disk_intra_neighbor_pairs(int(cells))

    xs, vols, ids, bmasks, aps = [], [], [], [], []
    per_disk_pairs: dict[int, tuple[np.ndarray, np.ndarray]] = {}
    offset_p = 0
    for d in range(7):
        xd, vd = cm.seed_single_disk_r3(se_centers[d], int(cells))
        assert len(xd) == len(bmask_1)
        xs.append(xd)
        vols.append(vd)
        ids.append(np.full(len(xd), d, dtype=int))
        bmasks.append(bmask_1.copy())
        aps.append(ap_1.copy())
        per_disk_pairs[d] = (p1_1 + offset_p, p2_1 + offset_p)
        offset_p += len(xd)

    x = np.vstack(xs)
    vol = np.concatenate(vols)
    se_ids = np.concatenate(ids)
    bmask = np.concatenate(bmasks)
    ap = np.concatenate(aps)

    dist_am = np.hypot(x[:, 0] - float(am_c[0]), x[:, 1] - float(am_c[1])) - cm.R_AM
    n_am_halo_t0 = int(np.count_nonzero(dist_am <= 1.5 * h))
    min_am_gap_h = float(np.min(dist_am) / h)

    dist_blade = float(Y_BLADE0) - x[:, 1]
    n_blade_halo_t0 = int(np.count_nonzero(dist_blade <= 1.5 * h))
    min_blade_gap_h = float(np.min(dist_blade) / h)

    phi_b_end = abs(float(Y_B_END) * float(g) - round(float(Y_B_END) * float(g)))
    y_top0 = float(np.max(se_centers[:, 1])) + cm.R_SE
    h_clust0 = y_top0 - (float(am_c[1]) + cm.R_AM)

    return {
        "seed": int(seed),
        "cells": int(cells),
        "grid": g,
        "h": h,
        "am_center": am_c,
        "se_centers": se_centers,
        "x": x,
        "vol": vol,
        "se_ids": se_ids,
        "bmask": bmask,
        "ap": ap,
        "per_disk_pairs": per_disk_pairs,
        "n_am_halo_t0": n_am_halo_t0,
        "min_am_gap_h": min_am_gap_h,
        "n_blade_halo_t0": n_blade_halo_t0,
        "min_blade_gap_h": min_blade_gap_h,
        "phi_b_end": phi_b_end,
        "max_pairwise_dist_err": max_pw_err,
        "y_top0": y_top0,
        "h_clust0": h_clust0,
    }


def build_stage3b_phases(dt_eff: float) -> list[tuple[str, int, float, float, float]]:
    """Build exact per-phase ceiling step schedule (V2-B02): n_k = ceil(T_k / dt_eff), dt_k = T_k / n_k."""
    dt_v = float(dt_eff)
    if (not math.isfinite(dt_v)) or dt_v <= 0.0:
        raise ValueError(f"dt_eff must be finite and > 0, got {dt_eff!r}")
    ph_spec = (
        ("PINCH", U_PINCH / cm.V_B, 0.0, -cm.V_B),
        ("DWELL", T_DWELL, 0.0, 0.0),
        ("RELEASE", U_REL / cm.V_B, 0.0, +cm.V_B),
        ("HOLD_FREE", T_HOLD_FREE, 0.0, 0.0),
    )
    out: list[tuple[str, int, float, float, float]] = []
    for name, t_ph, vxb, vyb in ph_spec:
        n_k = int(math.ceil(t_ph / dt_v))
        out.append((name, n_k, t_ph / float(n_k), vxb, vyb))
    return out


def compute_occupied_angular_coverage_deg(angles_rad: np.ndarray, *, gap_rad: float) -> float:
    """Occupied angular span (deg) excluding empty arcs > gap_rad, merging clusters across the +-pi seam (V2-B03)."""
    arr = np.asarray(angles_rad, dtype=float).ravel()
    arr = arr[np.isfinite(arr)]
    if len(arr) < 2:
        return 0.0
    # Wrap cleanly to (-pi, pi]
    wrapped = np.arctan2(np.sin(arr), np.cos(arr))
    ang = np.sort(wrapped)
    gaps = np.empty(len(ang), dtype=float)
    gaps[:-1] = np.diff(ang)
    gaps[-1] = (2.0 * math.pi) - (ang[-1] - ang[0])
    gaps = np.maximum(gaps, 0.0)
    # Exact circular theorem: sum of spans of all clusters separated by gaps > gap_rad equals sum(gaps <= gap_rad)
    return float(math.degrees(float(np.sum(gaps[gaps <= float(gap_rad)]))))


def classify_disk_3cat(
    exited: bool,
    tail_am_jn_tot: list[float] | np.ndarray,
    tail_active_coh: list[int] | np.ndarray,
) -> str:
    """Per-disk 3-category classifier over HOLD_FREE 5*T_1 tail window (C3-14 & V2-B03)."""
    if bool(exited):
        return "DOMAIN_EXIT"
    jn_arr = np.asarray(tail_am_jn_tot, dtype=float)
    coh_arr = np.asarray(tail_active_coh, dtype=int)
    has_comp = bool(len(jn_arr) > 0 and np.any(jn_arr > 0.0))
    has_coh = bool(len(coh_arr) > 0 and np.any(coh_arr > 0))
    if has_comp or has_coh:
        return "ATTACHED"
    return "SEPARATED"


def compute_disk_exit_energy(
    vol_d: np.ndarray,
    v_d: np.ndarray,
    affine_d: np.ndarray,
    elastic_d: np.ndarray,
    e_coh_d: float,
    h: float,
) -> dict[str, float]:
    """Exact disk exit energy without APIC affine double-counting (V2-B03): Delta E_exit = KE_apic + U_el + E_coh."""
    h_f = float(h)
    ke_trans_d = 0.5 * float(vol_d @ np.einsum("pi,pi->p", v_d, v_d))
    ke_affine_d = 0.5 * float(vol_d @ (0.25 * h_f * h_f * np.einsum("pij,pij->p", affine_d, affine_d)))
    ke_apic_d = cm.apic_ke(vol_d, v_d, affine_d, h_f)
    u_el_d = float(vol_d @ cm.psi_fcr(elastic_d))
    e_coh_f = float(e_coh_d)
    delta_e_exit_d = ke_apic_d + u_el_d + e_coh_f
    return {
        "ke_trans_d": ke_trans_d,
        "ke_affine_d": ke_affine_d,
        "ke_apic_d": ke_apic_d,
        "u_el_d": u_el_d,
        "e_coh_d": e_coh_f,
        "delta_e_exit_d": delta_e_exit_d,
    }


def _check_stencil_bounds_per_disk(x: np.ndarray, se_ids: np.ndarray, active_disk_ids: list[int], grid: int) -> list[int]:
    """Return sorted original disk IDs that have at least one particle outside mat.stencil [0.5h, 1-0.5h) support."""
    if len(x) == 0:
        return []
    base = np.floor(x * float(grid) - 0.5).astype(int)
    oob = np.any((base < 0) | (base + 2 > int(grid)), axis=1)
    if not np.any(oob):
        return []
    bad_disks = sorted(set(int(d) for d in se_ids[oob].tolist()) & set(active_disk_ids))
    return bad_disks


def _compute_internal_empty_cells_for_points(pts: np.ndarray, grid: int) -> int:
    """Count enclosed internal empty cells via 4-connected exterior BFS flood-fill (IM-08).

    Detects single-cell and multi-cell enclosed voids while treating any notch/cavity connected
    to the padded bounding-box exterior as external (0 internal empty cells).
    """
    if len(pts) == 0:
        return 0
    cx = np.floor(pts[:, 0] * float(grid)).astype(int)
    cy = np.floor(pts[:, 1] * float(grid)).astype(int)
    occ = set(zip(cx.tolist(), cy.tolist()))
    min_x, max_x = int(cx.min()), int(cx.max())
    min_y, max_y = int(cy.min()), int(cy.max())
    if (max_x - min_x) < 2 or (max_y - min_y) < 2:
        return 0
    x0, x1 = min_x - 1, max_x + 1
    y0, y1 = min_y - 1, max_y + 1
    start = (x0, y0)
    visited = {start}
    q: deque[tuple[int, int]] = deque([start])
    while q:
        ux, uy = q.popleft()
        for nx, ny in ((ux - 1, uy), (ux + 1, uy), (ux, uy - 1), (ux, uy + 1)):
            if x0 <= nx <= x1 and y0 <= ny <= y1:
                pt = (nx, ny)
                if pt not in visited and pt not in occ:
                    visited.add(pt)
                    q.append(pt)
    total_cells = (x1 - x0 + 1) * (y1 - y0 + 1)
    return int(total_cells - len(occ) - len(visited))


def _project_am_node_jn_with_raw_min(
    xy: np.ndarray,
    mass: np.ndarray,
    gv: np.ndarray,
    am: pilot.RigidDisk,
    dt: float,
    grid: int,
    *,
    mu: float = 0.5,
    n_sweeps: int = 6,
) -> tuple[dict[str, Any], np.ndarray, float]:
    """Call pinned project_disk_se_contact unchanged; return (stats, positive per-node jn, unclamped raw min jn) (IM-10)."""
    gv_before = gv.copy()
    st = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=n_sweeps)
    dv = gv - gv_before
    changed = (dv[:, 0] != 0.0) | (dv[:, 1] != 0.0)
    jn = np.zeros(len(mass), dtype=float)
    raw_min = 0.0
    if np.any(changed):
        idx = np.flatnonzero(changed)
        dx = xy[idx, 0] - float(am.x[0])
        dy = xy[idx, 1] - float(am.x[1])
        dist = np.hypot(dx, dy)
        safe_d = np.where(dist < 1e-12, 1.0, dist)
        nx = np.where(dist < 1e-12, 0.0, dx / safe_d)
        ny = np.where(dist < 1e-12, 1.0, dy / safe_d)
        jn_raw = mass[idx] * (dv[idx, 0] * nx + dv[idx, 1] * ny)
        # IM-10: report truly unclamped raw minimum (zero deadband masking!)
        raw_min = float(np.min(jn_raw))
        jn[idx] = np.where(jn_raw > 0.0, jn_raw, 0.0)
    return st, jn, raw_min


def _per_particle_cohesive_energy(
    delta_p: np.ndarray,
    ap: np.ndarray,
    contacted: np.ndarray,
    dmg: np.ndarray,
    *,
    w_ad: float,
    sigma_c: float,
) -> np.ndarray:
    """Exact per-particle stored cohesive energy matching cm.eval_bilinear_cohesive_step."""
    out = np.zeros(len(delta_p), dtype=float)
    w_val = float(w_ad)
    sc_val = float(sigma_c)
    if w_val <= 0.0:
        return out
    delta_c = 2.0 * w_val / sc_val
    delta_0 = cm.ALPHA_B_COH * delta_c
    k_coh = sc_val / delta_0
    active = contacted & (ap > 0.0) & (delta_p > 0.0) & (dmg < 1.0)
    if np.any(active):
        out[active] = ap[active] * 0.5 * (1.0 - dmg[active]) * k_coh * (delta_p[active] ** 2)
    return out


# ---------------------------------------------------------------------------
# 2. C3-07 §3-6 Normal Verification & §3-5 Uniaxial Tensile Block Stability
# ---------------------------------------------------------------------------

def check_c307_section3_6_normal_angle(
    n_calc: np.ndarray,
    n_true: np.ndarray,
    *,
    max_err_deg: float = 5.0,
) -> dict[str, Any]:
    """Check angle between calculated normal and true centerline normal against max_err_deg (C3-07 §3-6, V2-B01)."""
    a = np.asarray(n_calc, dtype=float).ravel()
    b = np.asarray(n_true, dtype=float).ravel()
    na = float(np.linalg.norm(a))
    nb = float(np.linalg.norm(b))
    if na <= 0.0 or nb <= 0.0 or (not np.isfinite(na)) or (not np.isfinite(nb)):
        return {"pass": False, "angle_err_deg": math.inf, "max_err_deg": float(max_err_deg)}
    cos_t = float(np.clip(np.dot(a / na, b / nb), -1.0, 1.0))
    err_deg = math.degrees(math.acos(cos_t))
    return {
        "pass": bool(err_deg <= float(max_err_deg)),
        "angle_err_deg": err_deg,
        "max_err_deg": float(max_err_deg),
    }


def check_c307_section3_6_normals(engine: Any, *, cells: int = 12) -> dict[str, Any]:
    """C3-07 §3-6 mandatory normal verification for Stage 3B F multi-field friction (Codex V2-B01 & IM-01).

    Verifies using Stage 3B's actual production se_se_normal_mode='com_centerline' (grad=0 fallback
    inside unmodified pinned GapProjector):
      1. SE-AM and blade-SE use exact analytic circle/plane normals (angle err <= 1e-9 deg).
      2. Static 2-disk SE-SE contact at 12c across ALL 4 angles (0, 22.5, 30, 45 deg) has:
         - net impulse normal error <= 5.0 deg,
         - EVERY local contact node impulse normal error <= 5.0 deg (0 nodes > 5 deg),
         - strictly non-positive dKE.
      3. Under mu = 0 pure normal approach across ALL 4 angles (including oblique 22.5 & 30 deg):
         - tangential impulse ratio <= 1e-12,
         - actual post-G2P relative transverse displacement per step <= 1e-12,
         - unilateral separation produces identically zero impulse.
      4. Positive-gap (+0.01 h, 19 deg, shifted 0.5 h) approaching disks produce strictly zero impulse.
    """
    g = cm.validate_lattice_cells(int(cells), require_common_100=True)
    h = 1.0 / float(g)
    dt = cm.dt_cfl(int(cells))
    mat = engine.solver.model
    nn = (g + 1) ** 2

    # 1) Analytic AM & blade normals
    am = pilot.RigidDisk(x=AM_CENTER.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=cm.R_AM, mass=math.inf, inertia=math.inf)
    max_am_analytic_err = 0.0
    for deg in (0.0, 22.5, 30.0, 45.0):
        th = math.radians(deg)
        n_true = np.array([math.sin(th), math.cos(th)], dtype=float)
        xy_test = (AM_CENTER + cm.R_AM * n_true)[None, :]
        m_test = np.array([1.0], dtype=float)
        gv_test = (-0.5 * cm.V_B * n_true)[None, :]
        gv0 = gv_test.copy()
        pilot.project_disk_se_contact(xy_test, m_test, gv_test, am, dt, g, mu=0.0, bilateral=False, n_sweeps=6)
        dv = gv_test[0] - gv0[0]
        chk = check_c307_section3_6_normal_angle(dv, n_true, max_err_deg=1e-9)
        max_am_analytic_err = max(max_am_analytic_err, float(chk["angle_err_deg"]))

    xy_b = np.array([[0.50, Y_B_END + 0.1 * h]], dtype=float)
    m_b = np.array([1.0], dtype=float)
    gv_b = np.array([[0.0, +0.5 * cm.V_B]], dtype=float)
    gv_b0 = gv_b.copy()
    pilot.project_top_blade_unilateral(xy_b, m_b, gv_b, Y_B_END, 0.0, 0.0, dt, g, mu=0.0)
    dv_b = gv_b[0] - gv_b0[0]
    chk_blade = check_c307_section3_6_normal_angle(dv_b, np.array([0.0, -1.0]), max_err_deg=1e-9)
    analytic_ok = bool(max_am_analytic_err <= 1e-9 and chk_blade["pass"])

    # 2 & 3) Static 2-disk SE-SE GapProjector at 12c across 0, 22.5, 30, 45 deg (com_centerline: grad=0)
    floor = engine.fresh(s2c.driver.FLOOR_PATH, f"s3b_c307_36_floor_{os.getpid()}_{time.time_ns()}")
    kernel = engine.fresh(s2c.driver.KERNEL_PATH, f"s3b_c307_36_kern_{os.getpid()}_{time.time_ns()}")
    projector = engine.gap.GapProjector(kernel)

    per_angle: dict[str, Any] = {}
    max_imp_err = 0.0
    max_local_err = 0.0
    local_gt_5_total = 0
    max_mu0_tan_sym = 0.0
    max_mu0_tan_all = 0.0
    max_mu0_trans_disp = 0.0
    all_dissipative = True
    sep_zero_ok = True

    for deg in (0.0, 22.5, 30.0, 45.0):
        th = math.radians(deg)
        n_true = np.array([math.cos(th), math.sin(th)], dtype=float)
        t_true = np.array([-math.sin(th), math.cos(th)], dtype=float)
        sep_dist = 2.0 * cm.R_SE - 0.1 * h
        c0 = np.array([0.50, 0.50]) - 0.5 * sep_dist * n_true
        c1 = np.array([0.50, 0.50]) + 0.5 * sep_dist * n_true
        centers = np.vstack([c0, c1])
        x0, vol0 = cm.seed_single_disk_r3(c0, int(cells))
        x1, vol1 = cm.seed_single_disk_r3(c1, int(cells))
        x = np.vstack([x0, x1])
        vol = np.concatenate([vol0, vol1])
        se_ids = np.concatenate([np.zeros(len(x0), dtype=int), np.ones(len(x1), dtype=int)])
        boundary = cl.build_cluster_boundary(floor, x, se_ids, centers, cm.R_SE, False)

        nodes, weights, _gradient, offset = mat.stencil(x, g)
        key, slots = np.unique((se_ids[:, None] * nn + nodes).ravel(), return_inverse=True)
        slots = slots.reshape(weights.shape)
        wm = vol[:, None] * weights
        flat = slots.ravel()
        mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
        grad_zero = np.zeros((len(key), 2), dtype=float)
        fids = key // nn
        node = key % nn
        cnt = np.bincount(se_ids, minlength=2)
        cur_c = np.column_stack([np.bincount(se_ids, weights=x[:, d], minlength=2) / cnt for d in range(2)])

        # (a) Pure normal approach with mu = 0.0 and mu = 0.5
        ang_rec: dict[str, Any] = {}
        for mu_tag, mu_v in (("mu00", 0.0), ("mu50", 0.5)):
            gv = np.zeros((len(key), 2), dtype=float)
            gv[fids == 0] = +0.5 * cm.V_B * n_true[None, :]
            gv[fids == 1] = -0.5 * cm.V_B * n_true[None, :]
            gv_pre = gv.copy()
            ke_pre = cm.grid_ke(mass, gv_pre)
            projector.project(boundary, dt, fids, node, mass, grad_zero, gv, cur_c, mu_v)
            ke_post = cm.grid_ke(mass, gv)
            dke = ke_post - ke_pre
            if dke > 1e-15 * max(1.0, ke_pre):
                all_dissipative = False
            f0 = fids == 0
            jn_nodes = mass[f0, None] * (gv[f0] - gv_pre[f0])
            j0 = np.sum(jn_nodes, axis=0)
            chk_n = check_c307_section3_6_normal_angle(-j0, n_true, max_err_deg=5.0)
            j0_norm = float(np.linalg.norm(j0))
            tan_ratio = abs(float(np.dot(j0, t_true))) / j0_norm if j0_norm > 0.0 else math.inf

            # Per-node local normal error check across all active contact nodes (IM-01)
            j_mags = np.linalg.norm(jn_nodes, axis=1)
            j_peak = float(np.max(j_mags)) if len(j_mags) else 0.0
            local_max_deg = 0.0
            local_gt5 = 0
            if j_peak > 0.0:
                act_idx = np.flatnonzero(j_mags > 1e-12 * j_peak)
                for ii in act_idx:
                    lchk = check_c307_section3_6_normal_angle(-jn_nodes[ii], n_true, max_err_deg=5.0)
                    ldeg = float(lchk["angle_err_deg"])
                    if ldeg > local_max_deg:
                        local_max_deg = ldeg
                    if ldeg > 5.0:
                        local_gt5 += 1
            max_local_err = max(max_local_err, local_max_deg)
            local_gt_5_total += local_gt5
            max_imp_err = max(max_imp_err, float(chk_n["angle_err_deg"]))

            # Actual G2P post-projection relative transverse displacement per step (IM-01)
            v_post = np.einsum("pq,pqi->pi", weights, gv[slots])
            v0_mean = np.mean(v_post[se_ids == 0], axis=0)
            v1_mean = np.mean(v_post[se_ids == 1], axis=0)
            rel_trans_disp = float(dt * abs(float(np.dot(v0_mean - v1_mean, t_true))))

            if mu_v == 0.0:
                max_mu0_tan_all = max(max_mu0_tan_all, tan_ratio)
                max_mu0_trans_disp = max(max_mu0_trans_disp, rel_trans_disp)
                if deg in (0.0, 45.0):
                    max_mu0_tan_sym = max(max_mu0_tan_sym, tan_ratio)
            ang_rec[mu_tag] = {
                "angle_err_deg": float(chk_n["angle_err_deg"]),
                "pass_5deg": bool(chk_n["pass"]),
                "max_local_node_err_deg": local_max_deg,
                "local_nodes_gt_5deg": local_gt5,
                "tan_over_norm": tan_ratio,
                "relative_transverse_disp_per_step": rel_trans_disp,
                "dke": dke,
            }

        # (b) Pure normal separation with mu = 0.0 -> strictly zero impulse & zero tangential slip
        gv_sep = np.zeros((len(key), 2), dtype=float)
        gv_sep[fids == 0] = -0.5 * cm.V_B * n_true[None, :]
        gv_sep[fids == 1] = +0.5 * cm.V_B * n_true[None, :]
        gv_sep0 = gv_sep.copy()
        projector.project(boundary, dt, fids, node, mass, grad_zero, gv_sep, cur_c, 0.0)
        max_sep_dv = float(np.max(np.abs(gv_sep - gv_sep0)))
        if max_sep_dv > 0.0:
            sep_zero_ok = False
        ang_rec["separation_max_dv"] = max_sep_dv
        per_angle[f"{deg:g}deg"] = ang_rec

    # 4) Positive-gap (+0.01 h, 19 deg, shifted 0.5 h) approaching disks -> strictly zero impulse (IM-01)
    th_gap = math.radians(19.0)
    n_gap = np.array([math.cos(th_gap), math.sin(th_gap)], dtype=float)
    mid_gap = np.array([0.50 + 0.5 * h, 0.50], dtype=float)
    sep_pos = 2.0 * cm.R_SE + 0.01 * h
    cg0 = mid_gap - 0.5 * sep_pos * n_gap
    cg1 = mid_gap + 0.5 * sep_pos * n_gap
    xg0, vg0 = cm.seed_single_disk_r3(cg0, int(cells))
    xg1, vg1 = cm.seed_single_disk_r3(cg1, int(cells))
    xg = np.vstack([xg0, xg1])
    vg = np.concatenate([vg0, vg1])
    sg_ids = np.concatenate([np.zeros(len(xg0), dtype=int), np.ones(len(xg1), dtype=int)])
    b_gap = cl.build_cluster_boundary(floor, xg, sg_ids, np.vstack([cg0, cg1]), cm.R_SE, False)
    ng_nodes, wg_w, _gg, _og = mat.stencil(xg, g)
    kg, sg_slots = np.unique((sg_ids[:, None] * nn + ng_nodes).ravel(), return_inverse=True)
    mg = np.bincount(sg_slots.ravel(), weights=(vg[:, None] * wg_w).ravel(), minlength=len(kg))
    fg = kg // nn
    ng_node = kg % nn
    cnt_g = np.bincount(sg_ids, minlength=2)
    cur_cg = np.column_stack([np.bincount(sg_ids, weights=xg[:, d], minlength=2) / cnt_g for d in range(2)])
    gvg = np.zeros((len(kg), 2), dtype=float)
    gvg[fg == 0] = +0.5 * cm.V_B * n_gap[None, :]
    gvg[fg == 1] = -0.5 * cm.V_B * n_gap[None, :]
    gvg_pre = gvg.copy()
    projector.project(b_gap, dt, fg, ng_node, mg, np.zeros((len(kg), 2), dtype=float), gvg, cur_cg, 0.5)
    pos_gap_max_dv = float(np.max(np.abs(gvg - gvg_pre)))
    pos_gap_ok = bool(pos_gap_max_dv == 0.0)

    mu0_ok = bool(max_mu0_tan_all <= 1e-12 and max_mu0_trans_disp <= 1e-12 and sep_zero_ok)
    passed = bool(
        analytic_ok
        and (max_imp_err <= 5.0)
        and (max_local_err <= 5.0)
        and (local_gt_5_total == 0)
        and mu0_ok
        and pos_gap_ok
        and all_dissipative
    )
    return {
        "pass": passed,
        "cells": int(cells),
        "se_se_normal_mode": SE_SE_NORMAL_MODE_STAGE3B,
        "analytic_am_blade_ok": analytic_ok,
        "max_am_analytic_err_deg": max_am_analytic_err,
        "blade_analytic_err_deg": float(chk_blade["angle_err_deg"]),
        "max_impulse_normal_err_deg": max_imp_err,
        "max_local_node_normal_err_deg": max_local_err,
        "local_nodes_gt_5deg_total": local_gt_5_total,
        "mu0_zero_tangential_slip_ok": mu0_ok,
        "max_mu0_sym_tan_ratio": max_mu0_tan_sym,
        "max_mu0_all_angles_tan_ratio": max_mu0_tan_all,
        "max_mu0_transverse_disp_per_step": max_mu0_trans_disp,
        "separation_zero_impulse_ok": sep_zero_ok,
        "positive_gap_zero_impulse_ok": pos_gap_ok,
        "positive_gap_max_dv": pos_gap_max_dv,
        "all_dissipative": all_dissipative,
        "per_angle": per_angle,
    }


def check_c307_section3_5_uniaxial_block(
    engine: Any,
    *,
    grids: tuple[int, ...] = (12, 18, 24),
) -> dict[str, Any]:
    """C3-07 §3-5 uniaxial tensile block test (sigma -> sigma_c across 3 grids) using Stage 3B P2G cohesive transfer.

    Verifies:
      1. Interior stress fluctuation (std/mean of sigma_yy) decreases monotonically as h decreases.
      2. Intra-block nearest-neighbor spacing <= 2h across all grids.
      3. Zero internal empty cells across all grids.
      4. Pulling past sigma_c (12c check) ruptures cleanly at the adhered bottom interface with 0 internal fracture.
    """
    mat = engine.solver.model
    w_ad = 3e-3 * cm.SIGMA_Y * cm.D_SE
    sigma_c = 0.5 * cm.SIGMA_Y
    sig_target = 0.85 * sigma_c
    c_s = math.sqrt(cm.MU / cm.RHO)

    def _run_block(c: int, sig_max: float, t_ramp_mult: float = 3.0, t_hold_mult: float = 1.5) -> dict[str, Any]:
        g = cm.grid_of(int(c))
        h = 1.0 / float(g)
        nx, ny = 2 * int(c), 2 * int(c)
        dx = 0.5 * h
        xs = 0.50 - 0.5 * cm.D_SE + (np.arange(nx) + 0.5) * dx
        ys = 0.40 + (np.arange(ny) + 0.5) * dx
        gx, gy = np.meshgrid(xs, ys, indexing="xy")
        x = np.column_stack([gx.ravel(), gy.ravel()])
        vol = np.full(len(x), dx * dx, dtype=float)
        v = np.zeros_like(x)
        affine = np.zeros((len(x), 2, 2), dtype=float)
        elastic = np.broadcast_to(np.eye(2), affine.shape).copy()

        iy = np.repeat(np.arange(ny), nx)
        bot_mask = iy == 0
        top_mask = iy == (ny - 1)
        ap_bot = np.zeros(len(x), dtype=float)
        ap_bot[bot_mask] = dx
        ap_top = np.zeros(len(x), dtype=float)
        ap_top[top_mask] = dx
        contacted = bot_mask.copy()
        d_max = np.zeros(len(x), dtype=float)
        dmg = np.zeros(len(x), dtype=float)

        idx_grid = np.arange(len(x)).reshape(ny, nx)
        p1 = np.concatenate([idx_grid[:, :-1].ravel(), idx_grid[:-1, :].ravel()])
        p2 = np.concatenate([idx_grid[:, 1:].ravel(), idx_grid[1:, :].ravel()])

        dt = cm.dt_cfl(int(c))
        t_ramp = t_ramp_mult * cm.D_SE / c_s
        t_hold = t_hold_mult * cm.D_SE / c_s
        n_ramp = int(math.ceil(t_ramp / dt))
        n_hold = int(math.ceil(t_hold / dt))
        max_sp_h = 0.0

        for k in range(1, n_ramp + n_hold + 1):
            s_frac = 0.5 * (1.0 - math.cos(math.pi * k / n_ramp)) if k <= n_ramp else 1.0
            sig_top = sig_max * s_frac

            nodes, weights, _grad, offset = mat.stencil(x, g)
            key, slots = np.unique(nodes.ravel(), return_inverse=True)
            slots = slots.reshape(weights.shape)
            wm = vol[:, None] * weights
            flat = slots.ravel()
            mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))

            # Weak-form P2G boundary tractions (identical cohesive transfer used in Stage 3B 7-disk solver)
            f_ext = np.zeros_like(x)
            f_ext[top_mask, 1] += ap_top[top_mask] * sig_top
            delta_cur = x[:, 1] - (0.40 + 0.25 * h)
            t_n_cur = cm._bilinear_traction_only(delta_cur, contacted, dmg, w_ad=w_ad, sigma_c=sigma_c)
            act = contacted & (ap_bot > 0.0) & (delta_cur > 0.0) & (dmg < 1.0)
            if np.any(act):
                f_ext[act, 1] -= ap_bot[act] * t_n_cur[act]

            transfer = vol[:, None, None] * (affine - dt * 4.0 * g * g * mat.stress(elastic))
            mom_p = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * (
                np.einsum("pij,pqj->pqi", transfer, offset) + dt * f_ext[:, None, :]
            )
            mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
            gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
            gv[:, 0] = 0.0

            v, affine = cm.g2p_step(gv, slots, weights, offset, g)
            v[:, 0] = 0.0
            x = x + dt * v
            f_trial = (np.eye(2)[None, :, :] + dt * affine) @ elastic
            elastic = mat.plastic_project(f_trial)

            delta_next = x[:, 1] - (0.40 + 0.25 * h)
            _, _, _, d_max, dmg = cm.eval_bilinear_cohesive_step(
                delta_next, ap_bot, contacted, d_max, dmg, w_ad=w_ad, sigma_c=sigma_c
            )
            if k == n_ramp + n_hold or (k % 50 == 0):
                cur_sp = float(np.max(np.linalg.norm(x[p1] - x[p2], axis=1))) / h
                max_sp_h = max(max_sp_h, cur_sp)

        pk = mat.stress(elastic)
        jac = np.linalg.det(elastic)
        sig_yy = pk[:, 1, 1] / jac
        core = (x[:, 1] >= 0.41) & (x[:, 1] <= 0.45)
        mean_s = float(np.mean(sig_yy[core]))
        std_s = float(np.std(sig_yy[core]))
        cv = (std_s / abs(mean_s)) if abs(mean_s) > 0.0 else math.inf
        empty_int = _compute_internal_empty_cells_for_points(x, g)
        return {
            "cells": int(c),
            "h": h,
            "steps": n_ramp + n_hold,
            "mean_sig_yy_over_sigma_c": mean_s / sigma_c,
            "stress_fluctuation_cv": cv,
            "max_neighbor_spacing_over_h": max_sp_h,
            "internal_empty_cells": empty_int,
            "bottom_ruptured_frac": float(np.mean(dmg[bot_mask] >= 1.0)),
        }

    per_grid = [_run_block(int(c), sig_target) for c in grids]
    cvs = [r["stress_fluctuation_cv"] for r in per_grid]
    fluct_dec = all(cvs[i + 1] < cvs[i] for i in range(len(cvs) - 1)) and all(math.isfinite(v) for v in cvs)
    sp_ok = all(r["max_neighbor_spacing_over_h"] <= 2.0 for r in per_grid)
    empty_tot = sum(int(r["internal_empty_cells"]) for r in per_grid)

    # Pull past sigma_c on coarsest grid (12c) -> verify clean interface debonding with 0 internal fracture
    rup_chk = _run_block(int(grids[0]), 1.35 * sigma_c, t_ramp_mult=2.5, t_hold_mult=1.5)
    interface_only_ok = bool(
        rup_chk["bottom_ruptured_frac"] >= 1.0
        and rup_chk["max_neighbor_spacing_over_h"] <= 2.0
        and rup_chk["internal_empty_cells"] == 0
    )

    passed = bool(fluct_dec and sp_ok and (empty_tot == 0) and interface_only_ok)
    return {
        "pass": passed,
        "fluctuation_decreasing": fluct_dec,
        "neighbor_spacing_le_2h": sp_ok,
        "internal_empty_cells": empty_tot,
        "interface_only_rupture_ok": interface_only_ok,
        "per_grid": per_grid,
        "rupture_check": rup_chk,
    }


# ---------------------------------------------------------------------------
# 3. Unified Multi-Field 7-Disk Step Kernel (Stage 2C Compat + Stage 3B Prod)
# ---------------------------------------------------------------------------

def _run_multifield_7disk_core(
    engine: Any,
    *,
    arm_id: str,
    cells: int,
    seed: int,
    mu: float,
    w_ad: float,
    sigma_c: float,
    dt_nominal: float,
    phases: list[tuple[str, int, float, float, float]],
    x: np.ndarray,
    vol: np.ndarray,
    se_ids: np.ndarray,
    se_centers: np.ndarray,
    am_center: np.ndarray,
    y_blade0: float,
    y_b_end_snap: float | None,
    bmask: np.ndarray | None,
    ap: np.ndarray | None,
    per_disk_pairs: dict[int, tuple[np.ndarray, np.ndarray]] | None,
    limit_s: float,
    compat_stage2c_trace_path: Path | None = None,
    compat_contract: dict[str, Any] | None = None,
    init_disk_vel_override: dict[int, tuple[float, float]] | None = None,
    enable_ledger: bool = True,
    registration: str = STAGE3B0_REGISTRATION,
    study_scope: str = STAGE3B0_STUDY_SCOPE,
    w_star: float = 0.0,
    n_sub: int = 1,
    ts_coh: dict[str, Any] | None = None,
    _disable_p2g_coh_force_for_test: bool = False,
) -> dict[str, Any]:
    """Core Stage 3B multi-field F 7-disk stepper supporting BOTH Stage 2C W_ad=0 bit-exact compat & Stage 3B."""
    t0 = time.monotonic()
    mat = engine.solver.model
    g = cm.grid_of(int(cells))
    h = 1.0 / float(g)
    nn = (g + 1) ** 2
    sigma_y = 0.04 * mat.E
    w_ad_val = float(w_ad)
    sigma_c_val = float(sigma_c)
    use_coh = w_ad_val > 0.0
    is_compat = compat_stage2c_trace_path is not None

    x = x.copy()
    vol = vol.copy()
    se_ids = se_ids.copy()
    v = np.zeros_like(x)
    if init_disk_vel_override:
        for d_id, (vx0, vy0) in init_disk_vel_override.items():
            m_d = se_ids == int(d_id)
            v[m_d, 0] = float(vx0)
            v[m_d, 1] = float(vy0)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.eye(2), affine.shape).copy()

    n_disks_total = len(se_centers)
    active_disk_ids: list[int] = list(range(n_disks_total))
    exited: list[bool] = [False] * n_disks_total
    exited_disks: dict[str, dict[str, Any]] = {}

    am = pilot.RigidDisk(
        x=am_center.copy(),
        v=np.zeros(2, dtype=float),
        theta=0.0,
        omega=0.0,
        radius=cm.R_AM,
        mass=math.inf,
        inertia=math.inf,
    )

    floor = engine.fresh(s2c.driver.FLOOR_PATH, f"s3b_floor_{arm_id}_{os.getpid()}_{time.time_ns()}")
    boundary = cl.build_cluster_boundary(floor, x, se_ids, se_centers, cm.R_SE, False)
    kernel = engine.fresh(s2c.driver.KERNEL_PATH, f"s3b_kern_{arm_id}_{os.getpid()}_{time.time_ns()}")
    projector = engine.gap.GapProjector(kernel)

    # Cohesive state arrays (indexed in lockstep with active particles x)
    if use_coh:
        assert bmask is not None and ap is not None
        coh_bmask = bmask.copy()
        coh_ap = ap.copy()
        coh_contacted = np.zeros(len(x), dtype=bool)
        coh_d_max = np.zeros(len(x), dtype=float)
        coh_dmg = np.zeros(len(x), dtype=float)
    else:
        coh_bmask = np.zeros(len(x), dtype=bool)
        coh_ap = np.zeros(len(x), dtype=float)
        coh_contacted = np.zeros(len(x), dtype=bool)
        coh_d_max = np.zeros(len(x), dtype=float)
        coh_dmg = np.zeros(len(x), dtype=float)

    # Track active per-disk intra-neighbor pairs for C3-07 §3-5 diagnostics
    active_pairs: dict[int, tuple[np.ndarray, np.ndarray]] = (
        {d: (p1.copy(), p2.copy()) for d, (p1, p2) in per_disk_pairs.items()}
        if per_disk_pairs is not None
        else {}
    )

    # Energy ledger accumulators
    kp_cur = cm.apic_ke(vol, v, affine, h)
    el_cur = float(vol @ cm.psi_fcr(elastic))
    e_coh_cur = 0.0
    e0_init = kp_cur + el_cur
    e_scale = max(e0_init, float(n_disks_total) * cm.U_REF)
    cum_w_b = 0.0
    max_w_b = 0.0
    cum_d_p2g = 0.0
    cum_d_g2p = 0.0
    cum_d_xfer = 0.0
    cum_d_pl = 0.0
    cum_d_coh = 0.0
    cum_w_coh_open_trap = 0.0
    cum_w_coh_open_disp = 0.0
    cum_w_coh_open_ke = 0.0
    cum_e_coh_exit = 0.0
    cum_d_coh_per_disk = [0.0] * n_disks_total
    cum_e_exit = 0.0
    cum_d_c = 0.0
    cum_r_t = 0.0
    max_pi = -math.inf
    max_abs_r = 0.0
    sum_pos_se_se = 0.0
    sum_pos_st1 = 0.0
    sum_pos_blade = 0.0
    sum_pos_st2 = 0.0
    d_xfer_sign_ok = True
    d_pl_sign_ok = True
    d_coh_sign_ok = True
    max_step_id_res = 0.0
    max_cum_id_res = 0.0
    max_reg_step_id_res = 0.0
    max_reg_cum_id_res = 0.0
    plastic_step_count = 0
    max_dev_log_strain = 0.0
    min_j_bn = math.inf
    min_am_jn_node = math.inf
    min_am_jn_node_cleaned_diag = math.inf

    # Cohesive & phase observables
    contacted_particles_max = 0
    active_coh_particles_max = 0
    max_e_coh = 0.0
    pinch_dts: list[float] = []
    pinch_ps: list[float] = []
    dwell_ps: list[float] = []
    dwell_node_j_per_disk: list[dict[int, float]] = [{} for _ in range(n_disks_total)]
    dwell_end_lc_jn_per_disk: list[float] = [0.0] * n_disks_total
    theta_react_dwell_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    theta_gap_dwell_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}

    ke_release_start = 0.0
    e_tot_release_start = 0.0
    u_el_release_start_per_disk = [0.0] * n_disks_total

    tail_window_steps = 0
    disk_last_sep_event: list[dict[str, Any] | None] = [None] * n_disks_total
    hf_tail_theta_react: dict[str, list[float]] = {"eps_half": [], "eps": [], "eps_double": []}
    hf_tail_theta_comp_only: dict[str, list[float]] = {"eps_half": [], "eps": [], "eps_double": []}
    hf_tail_theta_gap: dict[str, list[float]] = {"eps_half": [], "eps": [], "eps_double": []}
    hf_tail_per_disk_theta: list[list[float]] = [[] for _ in range(n_disks_total)]
    hf_tail_am_jn_per_disk: list[list[float]] = [[] for _ in range(n_disks_total)]
    hf_tail_act_coh_per_disk: list[list[int]] = [[] for _ in range(n_disks_total)]

    max_spacing_over_h_per_disk = [0.0] * n_disks_total
    max_empty_cells_per_disk = [0] * n_disks_total
    max_abs_y_blade_err_dwell = 0.0

    y_blade = float(y_blade0)
    x_blade_disp = 0.0
    sim_time = 0.0
    steps_done = 0
    arm_status = "COMPLETE"
    pinch_dwell_completed = True
    domain_exit_info: dict[str, Any] | None = None
    stopped_early = False

    widths_map = {"eps_half": 0.5 * cm.EPS_COV, "eps": cm.EPS_COV, "eps_double": 2.0 * cm.EPS_COV}
    gap_rad = 4.0 * h / cm.R_AM

    def _compat_diag_metrics() -> tuple[float, float, float, float, int, float, int]:
        assert compat_contract is not None
        sh_all = pilot.compute_shape_metrics(x, vol, cm.D_SE)
        g_ars, g_dmins = [], []
        for b in range(n_disks_total):
            sh_b = pilot.compute_shape_metrics(x[se_ids == b], vol[se_ids == b], cm.D_SE)
            g_ars.append(float(sh_b["aspect_ratio"]))
            g_dmins.append(float(sh_b["d_minor"]))
        cov_phys, _ = s2c._compute_conformal_arc_deg_width(x, am.x, am.radius, float(compat_contract["obs_width_phys"]))
        nt_phys = s2c._count_se_touch_width(x, se_ids, n_disks_total, am.x, am.radius, float(compat_contract["obs_width_phys"]))
        cov_grid, _ = s2c._compute_conformal_arc_deg_width(x, am.x, am.radius, float(compat_contract["obs_width_grid"]))
        nt_grid = s2c._count_se_touch_width(x, se_ids, n_disks_total, am.x, am.radius, float(compat_contract["obs_width_grid"]))
        return float(sh_all["aspect_ratio"]), float(np.mean(g_ars)), float(np.mean(g_dmins)), float(cov_phys), int(nt_phys), float(cov_grid), int(nt_grid)

    def _compute_s_react_angles(
        xy_cur: np.ndarray,
        jn_tot_cur: np.ndarray,
        x_cur: np.ndarray,
        act_coh_mask: np.ndarray,
        t_n_cur_arr: np.ndarray | None,
        w_eps: float,
        *,
        include_coh: bool = True,
    ) -> np.ndarray:
        ang_parts: list[np.ndarray] = []
        if len(jn_tot_cur) > 0:
            nz = jn_tot_cur > 0.0
            if np.any(nz):
                dx_n = xy_cur[nz, 0] - float(am.x[0])
                dy_n = xy_cur[nz, 1] - float(am.x[1])
                dist_n = np.hypot(dx_n, dy_n) - cm.R_AM
                in_w = dist_n <= w_eps
                if np.any(in_w):
                    ang_parts.append(np.arctan2(dx_n[in_w], dy_n[in_w]))
        if include_coh and use_coh and len(x_cur) > 0 and t_n_cur_arr is not None:
            cmask = act_coh_mask & (t_n_cur_arr > 0.0)
            if np.any(cmask):
                dx_c = x_cur[cmask, 0] - float(am.x[0])
                dy_c = x_cur[cmask, 1] - float(am.x[1])
                dp_c = np.hypot(dx_c, dy_c) - cm.R_AM - 0.25 * h
                in_wc = dp_c <= w_eps
                if np.any(in_wc):
                    ang_parts.append(np.arctan2(dx_c[in_wc], dy_c[in_wc]))
        if not ang_parts:
            return np.empty(0, dtype=float)
        return np.concatenate(ang_parts)

    def _compute_theta_gap_total(x_cur: np.ndarray, w_eps: float) -> float:
        if len(x_cur) == 0:
            return 0.0
        dx_g = x_cur[:, 0] - float(am.x[0])
        dy_g = x_cur[:, 1] - float(am.x[1])
        dp_g = np.hypot(dx_g, dy_g) - cm.R_AM - 0.25 * h
        m_g = dp_g <= w_eps
        if not np.any(m_g):
            return 0.0
        return compute_occupied_angular_coverage_deg(np.arctan2(dx_g[m_g], dy_g[m_g]), gap_rad=gap_rad)

    def _update_tensile_diag() -> None:
        if not active_pairs:
            return
        for d_orig in active_disk_ids:
            pr = active_pairs.get(d_orig)
            if pr is not None and len(pr[0]) > 0:
                sp_h = float(np.max(np.linalg.norm(x[pr[0]] - x[pr[1]], axis=1))) / h
                if sp_h > max_spacing_over_h_per_disk[d_orig]:
                    max_spacing_over_h_per_disk[d_orig] = sp_h
            m_d = se_ids == d_orig
            if np.any(m_d):
                ec = _compute_internal_empty_cells_for_points(x[m_d], g)
                if ec > max_empty_cells_per_disk[d_orig]:
                    max_empty_cells_per_disk[d_orig] = ec

    def _isolate_exited_disks(bad_disks: list[int], pname_cur: str) -> np.ndarray:
        nonlocal x, vol, v, affine, elastic, se_ids, boundary, active_disk_ids
        nonlocal coh_bmask, coh_ap, coh_contacted, coh_d_max, coh_dmg
        nonlocal kp_cur, el_cur, e_coh_cur, cum_e_exit, cum_e_coh_exit
        nonlocal max_cum_id_res, max_reg_cum_id_res, max_pi

        # Per-particle stored cohesive energy before slicing
        if use_coh and len(x) > 0:
            dx_e = x - am.x[None, :]
            dp_e = np.hypot(dx_e[:, 0], dx_e[:, 1]) - cm.R_AM - 0.25 * h
            e_coh_p_arr = _per_particle_cohesive_energy(
                dp_e, coh_ap, coh_contacted, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val
            )
        else:
            e_coh_p_arr = np.zeros(len(x), dtype=float)

        for d_bad in bad_disks:
            m_d = se_ids == d_bad
            e_coh_d = float(np.sum(e_coh_p_arr[m_d]))
            ed = compute_disk_exit_energy(vol[m_d], v[m_d], affine[m_d], elastic[m_d], e_coh_d, h)
            cum_e_exit += ed["delta_e_exit_d"]
            cum_e_coh_exit += e_coh_d
            com_v = np.mean(v[m_d], axis=0)
            exited[d_bad] = True
            exited_disks[str(d_bad)] = {
                "disk_id": int(d_bad),
                "exit_step": int(steps_done),
                "exit_phase": str(pname_cur),
                "exit_time": float(sim_time),
                "com_v": [float(com_v[0]), float(com_v[1])],
                **ed,
            }

        bad_set = set(bad_disks)
        keep_mask = np.array([int(d) not in bad_set for d in se_ids.tolist()], dtype=bool)
        old_to_new = np.full(len(x), -1, dtype=int)
        old_to_new[keep_mask] = np.arange(int(np.count_nonzero(keep_mask)), dtype=int)

        # Slice particle arrays
        x = x[keep_mask]
        vol = vol[keep_mask]
        v = v[keep_mask]
        affine = affine[keep_mask]
        elastic = elastic[keep_mask]
        se_ids = se_ids[keep_mask]
        coh_bmask = coh_bmask[keep_mask]
        coh_ap = coh_ap[keep_mask]
        coh_contacted = coh_contacted[keep_mask]
        coh_d_max = coh_d_max[keep_mask]
        coh_dmg = coh_dmg[keep_mask]

        # Remap active intra-disk neighbor pairs
        new_pairs: dict[int, tuple[np.ndarray, np.ndarray]] = {}
        for d_orig in active_disk_ids:
            if d_orig in bad_set:
                continue
            pr = active_pairs.get(d_orig)
            if pr is not None:
                new_pairs[d_orig] = (old_to_new[pr[0]], old_to_new[pr[1]])
        active_pairs.clear()
        active_pairs.update(new_pairs)

        # Slice MaterialBoundary (256 vertices per active disk, compact group indices 0..n_act_new-1)
        old_active = list(active_disk_ids)
        new_active = [d for d in old_active if d not in bad_set]
        verts = floor.DISK_BOUNDARY_VERTICES
        if new_active:
            pos_list = []
            own_list = []
            for local_old, d_orig in enumerate(old_active):
                if d_orig in bad_set:
                    continue
                sl = slice(local_old * verts, (local_old + 1) * verts)
                pos_list.append(boundary.positions[sl])
                own_list.append(old_to_new[boundary.owners[sl]])
            new_own = np.concatenate(own_list)
            new_pos = np.vstack(pos_list)
            new_grp = np.repeat(np.arange(len(new_active), dtype=int), verts)
            boundary = floor.MaterialBoundary(new_own, new_pos, new_grp)
        else:
            boundary = None
        active_disk_ids = new_active

        # Recompute active energies and check cumulative conservation with cum_E_exit
        if len(x) > 0:
            kp_cur = cm.apic_ke(vol, v, affine, h)
            el_cur = float(vol @ cm.psi_fcr(elastic))
            e_coh_cur = float(np.sum(e_coh_p_arr[keep_mask]))
        else:
            kp_cur = 0.0
            el_cur = 0.0
            e_coh_cur = 0.0

        if enable_ledger:
            e_act = kp_cur + el_cur + e_coh_cur
            lhs_c = (e_act + cum_e_exit) - e0_init
            rhs_c = cum_w_b - cum_d_xfer - cum_d_pl - cum_d_coh - cum_d_c + cum_r_t
            sc_c = (
                abs(e_act) + abs(cum_e_exit) + abs(e0_init) + abs(cum_w_b)
                + abs(cum_d_xfer) + abs(cum_d_pl) + abs(cum_d_coh) + abs(cum_d_c) + abs(cum_r_t)
            )
            if sc_c > 0.0:
                max_cum_id_res = max(max_cum_id_res, abs(lhs_c - rhs_c) / sc_c)
            denom_reg_c = max(abs(cum_w_b), e_scale)
            max_reg_cum_id_res = max(max_reg_cum_id_res, abs(lhs_c - rhs_c) / denom_reg_c)
            pi_now = e_act + cum_e_exit + cum_d_pl + cum_d_xfer + cum_d_coh - cum_w_b - e0_init
            max_pi = max(max_pi, pi_now)
        return keep_mask

    trace_f = None
    trace_w = None
    if is_compat:
        assert compat_stage2c_trace_path is not None
        compat_stage2c_trace_path.parent.mkdir(parents=True, exist_ok=True)
        trace_f = compat_stage2c_trace_path.open("w", encoding="ascii", newline="")
        trace_w = csv.writer(trace_f)
        trace_w.writerow(s2c.STAGE2C_COLS)
        cl_ar0, gr_ar0, d_minor0, cov_phys0, nt_phys0, cov_grid0, nt_grid0 = _compat_diag_metrics()
        trace_w.writerow([0, 0.0, 0.0, "INITIAL", y_blade, 0.0, 0.0, 0.0, 0.0, cl_ar0, gr_ar0, d_minor0, cov_phys0, nt_phys0, cov_grid0, nt_grid0, 0.0])

    try:
        for pname, n_ph, dt_ph, vxb, vyb in phases:
            if stopped_early:
                break
            if pname == "RELEASE":
                ke_release_start = kp_cur
                e_tot_release_start = kp_cur + el_cur
                for d_orig in active_disk_ids:
                    m_d = se_ids == d_orig
                    if np.any(m_d):
                        u_el_release_start_per_disk[d_orig] = float(vol[m_d] @ cm.psi_fcr(elastic[m_d]))
            if pname == "HOLD_FREE":
                n_tail_hf = int(math.ceil(TAIL_WINDOW_TIME / float(dt_ph)))
                hf_tail_start = max(1, n_ph - n_tail_hf + 1)
            else:
                hf_tail_start = n_ph + 1
            dwell_half_start = (n_ph // 2) + 1

            for ph_step in range(1, n_ph + 1):
                if (time.monotonic() - t0) >= float(limit_s):
                    arm_status = "TIME_LIMIT"
                    pinch_dwell_completed = False
                    stopped_early = True
                    break

                # If all 7 disks already exited during RELEASE/HOLD_FREE, advance clock & record 0 tail observables
                if not active_disk_ids:
                    steps_done += 1
                    sim_time += dt_ph
                    y_blade += vyb * dt_ph
                    x_blade_disp += vxb * dt_ph
                    if pname == "HOLD_FREE" and (ph_step >= hf_tail_start or ph_step == n_ph):
                        tail_window_steps += 1
                        for wk in ("eps_half", "eps", "eps_double"):
                            hf_tail_theta_react[wk].append(0.0)
                            hf_tail_theta_comp_only[wk].append(0.0)
                            hf_tail_theta_gap[wk].append(0.0)
                        for d_orig in range(n_disks_total):
                            hf_tail_per_disk_theta[d_orig].append(0.0)
                            hf_tail_am_jn_per_disk[d_orig].append(0.0)
                            hf_tail_act_coh_per_disk[d_orig].append(0)
                    continue

                # Pre-step stencil safety check (for compat mode or unexpected initial OOB)
                try:
                    nodes, weights, gradient, offset = mat.stencil(x, g)
                except ValueError as exc:
                    if "left supported grid" in str(exc):
                        arm_status = f"DOMAIN_EXIT_{pname}"
                        if pname in ("PINCH", "DWELL"):
                            pinch_dwell_completed = False
                        domain_exit_info = {
                            "exit_phase": pname,
                            "exit_step": steps_done + 1,
                            "exit_reason": str(exc),
                        }
                        stopped_early = True
                        break
                    raise

                steps_done += 1
                sim_time += dt_ph
                if is_compat:
                    y_blade += vyb * dt_ph
                    x_blade_disp += vxb * dt_ph
                else:
                    if pname == "PINCH":
                        if y_b_end_snap is not None and ph_step == n_ph:
                            y_blade = float(y_b_end_snap)
                        else:
                            y_blade += vyb * dt_ph
                    elif pname == "DWELL":
                        if y_b_end_snap is not None:
                            y_blade = float(y_b_end_snap)
                    elif pname == "RELEASE":
                        y_blade += vyb * dt_ph
                    x_blade_disp += vxb * dt_ph
                    if y_b_end_snap is not None and ((pname == "PINCH" and ph_step == n_ph) or pname == "DWELL"):
                        max_abs_y_blade_err_dwell = max(max_abs_y_blade_err_dwell, abs(y_blade - float(y_b_end_snap)))

                # Compact local field IDs 0..n_act-1 for active disks
                n_act = len(active_disk_ids)
                if n_act == n_disks_total and active_disk_ids == list(range(n_disks_total)):
                    local_fields = se_ids
                else:
                    remap = np.full(n_disks_total, -1, dtype=int)
                    for lf_i, d_orig in enumerate(active_disk_ids):
                        remap[d_orig] = lf_i
                    local_fields = remap[se_ids]

                # Exact multi-field P2G operation order (matches Stage 2C F bit-exactly when w_ad == 0!)
                key, slots = np.unique((local_fields[:, None] * nn + nodes).ravel(), return_inverse=True)
                slots = slots.reshape(weights.shape)
                wm = vol[:, None] * weights
                transfer = vol[:, None, None] * (affine - dt_ph * 4.0 * g * g * mat.stress(elastic))
                f_coh_applied: np.ndarray | None = None
                if use_coh:
                    dx_c = x - am.x[None, :]
                    r_c = np.hypot(dx_c[:, 0], dx_c[:, 1])
                    delta_c_cur = r_c - cm.R_AM - 0.25 * h
                    coh_contacted |= (coh_bmask & (delta_c_cur <= 0.0))
                    contacted_particles_max = max(contacted_particles_max, int(np.count_nonzero(coh_contacted)))
                    t_n_cur = cm._bilinear_traction_only(delta_c_cur, coh_contacted, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val)
                    act_coh = coh_contacted & (coh_ap > 0.0) & (delta_c_cur > 0.0) & (coh_dmg < 1.0)
                    active_coh_particles_max = max(active_coh_particles_max, int(np.count_nonzero(act_coh)))
                    f_coh_applied = np.zeros_like(x)
                    if np.any(act_coh) and (not _disable_p2g_coh_force_for_test):
                        n_c = np.divide(dx_c, r_c[:, None], out=np.zeros_like(dx_c), where=r_c[:, None] > 0.0)
                        f_coh_applied[act_coh] = -(coh_ap[act_coh] * t_n_cur[act_coh])[:, None] * n_c[act_coh]
                        momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * (
                            np.einsum("pij,pqj->pqi", transfer, offset) + dt_ph * f_coh_applied[:, None, :]
                        )
                    else:
                        momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
                else:
                    momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)

                flat = slots.ravel()
                mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
                mom = np.column_stack([np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                grad = np.column_stack([np.bincount(flat, weights=(-vol[:, None] * gradient[:, :, d]).ravel(), minlength=len(key)) for d in range(2)])
                gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
                fids_grid = key // nn
                node = key % nn
                xy = np.column_stack(np.divmod(node, g + 1)) / float(g)

                if enable_ledger:
                    tr0 = vol[:, None, None] * affine
                    mp0 = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", tr0, offset)
                    mom0 = np.column_stack([np.bincount(flat, weights=mp0[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                    gv0 = np.divide(mom0, mass[:, None], out=np.zeros_like(mom0), where=mass[:, None] > 0.0)
                    k_g0 = cm.grid_ke(mass, gv0)
                    k_gf = cm.grid_ke(mass, gv)
                else:
                    k_g0 = 0.0
                    k_gf = 0.0

                wall = boundary.bind(x, weights, offset, slots, g, 0.05, dt_ph)
                if n_act >= 2:
                    cnt = np.bincount(local_fields, minlength=n_act)
                    cur_c = np.column_stack([np.bincount(local_fields, weights=x[:, d], minlength=n_act) / cnt for d in range(2)])
                    # IM-01: Stage 3B uses built-in pairwise COM centerline normal (grad=0); Stage 2C compat preserves raw grad
                    grad_proj = grad if is_compat else np.zeros_like(grad)
                    projector.project(boundary, dt_ph, fids_grid, node, mass, grad_proj, gv, cur_c, mu)
                k_gse = cm.grid_ke(mass, gv) if enable_ledger else 0.0

                if is_compat:
                    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, g, mu=mu, bilateral=False, n_sweeps=6)
                    jn1 = None
                else:
                    st1, jn1, raw_min1 = _project_am_node_jn_with_raw_min(xy, mass, gv, am, dt_ph, g, mu=mu, n_sweeps=6)
                    min_am_jn_node = min(min_am_jn_node, raw_min1)
                    if jn1.size > 0:
                        min_am_jn_node_cleaned_diag = min(min_am_jn_node_cleaned_diag, float(np.min(jn1)))
                k_ga = cm.grid_ke(mass, gv) if enable_ledger else 0.0

                j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt_ph, g, mu=mu)
                min_j_bn = min(min_j_bn, float(j_bn))
                k_gb = cm.grid_ke(mass, gv) if enable_ledger else 0.0
                w_b_step = cm.blade_work_step(j_bn, j_bt, vxb, vyb)

                if is_compat:
                    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, g, mu=mu, bilateral=False, n_sweeps=6)
                    jn2 = None
                else:
                    st2, jn2, raw_min2 = _project_am_node_jn_with_raw_min(xy, mass, gv, am, dt_ph, g, mu=mu, n_sweeps=6)
                    min_am_jn_node = min(min_am_jn_node, raw_min2)
                    if jn2.size > 0:
                        min_am_jn_node_cleaned_diag = min(min_am_jn_node_cleaned_diag, float(np.min(jn2)))
                k_gc = cm.grid_ke(mass, gv) if enable_ledger else 0.0

                if (not is_compat) and jn1 is not None and jn2 is not None:
                    jn_tot_step = jn1 + jn2
                else:
                    jn_tot_step = None
                    min_am_jn_node = min(min_am_jn_node, float(st1["jn_sum"]), float(st2["jn_sum"]))

                # G2P & constitutive update
                v_prev = v
                vel_s = gv[slots]
                v = np.einsum("pq,pqi->pi", weights, vel_s)
                affine = 4.0 * g * g * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
                x = x + dt_ph * v
                if use_coh and f_coh_applied is not None:
                    # IM-07: separated displacement & midpoint-velocity applied P2G cohesive work diagnostics
                    cum_w_coh_open_disp += -float(np.sum(f_coh_applied * v)) * dt_ph
                    cum_w_coh_open_ke += -float(np.sum(f_coh_applied * (0.5 * (v_prev + v)))) * dt_ph
                f_trial = (np.eye(2) + dt_ph * affine) @ elastic
                elastic = mat.plastic_project(f_trial)
                wall.transport(gv)

                if not np.isfinite(x).all():
                    raise ArithmeticError(f"nonfinite SE state in {arm_id} step={steps_done}")

                # Cohesive state update at x_{k+1}
                if use_coh:
                    dx_n = x - am.x[None, :]
                    r_n = np.hypot(dx_n[:, 0], dx_n[:, 1])
                    delta_c_next = r_n - cm.R_AM - 0.25 * h
                    coh_contacted |= (coh_bmask & (delta_c_next <= 0.0))
                    contacted_particles_max = max(contacted_particles_max, int(np.count_nonzero(coh_contacted)))
                    d_max_prev = coh_d_max.copy()
                    t_n_next, e_coh_next, d_coh_step, coh_d_max, coh_dmg = cm.eval_bilinear_cohesive_step(
                        delta_c_next, coh_ap, coh_contacted, coh_d_max, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val
                    )
                    act_coh_n = coh_contacted & (coh_ap > 0.0) & (delta_c_next > 0.0) & (coh_dmg < 1.0)
                    active_coh_particles_max = max(active_coh_particles_max, int(np.count_nonzero(act_coh_n)))
                    # IM-07 (v2.3.2 ratified IM07-Q1): vector-displacement trapezoidal work using P2G traction law
                    # cm._bilinear_traction_only (end-of-step force reconstructed at updated state before exit isolation;
                    # 0.0 discrepancy vs next step's actual f_coh_applied on shared transitions; differs from 3A scalar
                    # d_delta integral by normal-vector curvature term)
                    if f_coh_applied is not None:
                        f_coh_next_applied = np.zeros_like(x)
                        if np.any(act_coh_n) and (not _disable_p2g_coh_force_for_test):
                            t_n_next_p2g = cm._bilinear_traction_only(
                                delta_c_next, coh_contacted, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val
                            )
                            n_n_p2g = np.divide(dx_n, r_n[:, None], out=np.zeros_like(dx_n), where=r_n[:, None] > 0.0)
                            f_coh_next_applied[act_coh_n] = -(coh_ap[act_coh_n] * t_n_next_p2g[act_coh_n])[:, None] * n_n_p2g[act_coh_n]
                        cum_w_coh_open_trap += -float(np.sum(0.5 * (f_coh_applied + f_coh_next_applied) * v)) * dt_ph
                    max_e_coh = max(max_e_coh, e_coh_next)
                    if d_coh_step < -1e-12 * max(cm.U_REF, 7.0 * w_ad_val * 2.0 * math.pi * cm.R_SE):
                        d_coh_sign_ok = False
                    if d_coh_step > 0.0:
                        delta_c = 2.0 * w_ad_val / sigma_c_val
                        delta_0 = cm.ALPHA_B_COH * delta_c
                        lo_p = np.maximum(d_max_prev, delta_0)
                        hi_p = np.minimum(coh_d_max, delta_c)
                        inc_p = np.maximum(0.0, hi_p - lo_p)
                        dcoh_p = np.where(coh_contacted & (coh_ap > 0.0), coh_ap * (w_ad_val / (delta_c - delta_0)) * inc_p, 0.0)
                        for d_orig in active_disk_ids:
                            cum_d_coh_per_disk[d_orig] += float(np.sum(dcoh_p[se_ids == d_orig]))
                else:
                    t_n_next = None
                    act_coh_n = np.zeros(len(x), dtype=bool)
                    e_coh_next = 0.0
                    d_coh_step = 0.0

                # Exact extended energy ledger update (before any post-step partial disk exit isolation)
                kp_next = cm.apic_ke(vol, v, affine, h)
                if enable_ledger:
                    psi_tr, dev_n = cm.psi_fcr_and_dev_norm(f_trial)
                    u_trial = float(vol @ psi_tr)
                    el_next = float(vol @ cm.psi_fcr(elastic))
                    max_dev_log_strain = max(max_dev_log_strain, dev_n)
                    d_pl_step = u_trial - el_next
                    if dev_n >= cm.DEV_STRAIN_YIELD_LIMIT or d_pl_step > 1e-14 * max(u_trial, cm.U_REF):
                        plastic_step_count += 1
                    d_p2g_step = kp_cur - k_g0
                    d_g2p_step = k_gc - kp_next
                    w_se_se = k_gse - k_gf
                    w_st1 = k_ga - k_gse
                    w_blade = (k_gb - k_ga) - w_b_step
                    w_st2 = k_gc - k_gb
                    w_proj = w_se_se + w_st1 + w_blade + w_st2
                    w_el_coh = k_gf - k_g0
                    du_tr = u_trial - el_cur
                    r_t_coh = ((e_coh_next - e_coh_cur) + d_coh_step) if use_coh else 0.0
                    r_t_step = w_el_coh + du_tr + r_t_coh

                    lhs = (kp_next + el_next + e_coh_next) - (kp_cur + el_cur + e_coh_cur)
                    rhs = w_b_step + w_proj - d_p2g_step - d_g2p_step - d_pl_step - d_coh_step + r_t_step
                    scale_id = (
                        abs(kp_next) + abs(el_next) + abs(e_coh_next) + abs(kp_cur) + abs(el_cur) + abs(e_coh_cur)
                        + abs(w_b_step) + abs(w_proj) + abs(d_p2g_step) + abs(d_g2p_step) + abs(d_pl_step)
                        + abs(d_coh_step) + abs(r_t_step)
                    )
                    if scale_id > 0.0:
                        max_step_id_res = max(max_step_id_res, abs(lhs - rhs) / scale_id)
                    # IM-03: per-step registered residual using exact denominator max(|W_b^(k)|, E_scale)
                    denom_reg_step = max(abs(w_b_step), e_scale)
                    max_reg_step_id_res = max(max_reg_step_id_res, abs(lhs - rhs) / denom_reg_step)

                    if d_p2g_step < -1e-10 * max(kp_cur, 1e-12 * cm.U_REF) or d_g2p_step < -1e-10 * max(k_gc, 1e-12 * cm.U_REF):
                        d_xfer_sign_ok = False
                    if d_pl_step < -1e-10 * max(u_trial, cm.U_REF):
                        d_pl_sign_ok = False

                    cum_w_b += w_b_step
                    max_w_b = max(max_w_b, cum_w_b)
                    cum_d_p2g += d_p2g_step
                    cum_d_g2p += d_g2p_step
                    cum_d_xfer += d_p2g_step + d_g2p_step
                    cum_d_pl += d_pl_step
                    cum_d_coh += d_coh_step
                    cum_d_c += -w_proj
                    cum_r_t += r_t_step
                    sum_pos_se_se += max(w_se_se, 0.0)
                    sum_pos_st1 += max(w_st1, 0.0)
                    sum_pos_blade += max(w_blade, 0.0)
                    sum_pos_st2 += max(w_st2, 0.0)

                    e_act = kp_next + el_next + e_coh_next
                    lhs_cum = (e_act + cum_e_exit) - e0_init
                    rhs_cum = cum_w_b - cum_d_xfer - cum_d_pl - cum_d_coh - cum_d_c + cum_r_t
                    sc_cum = (
                        abs(e_act) + abs(cum_e_exit) + abs(e0_init) + abs(cum_w_b)
                        + abs(cum_d_xfer) + abs(cum_d_pl) + abs(cum_d_coh) + abs(cum_d_c) + abs(cum_r_t)
                    )
                    if sc_cum > 0.0:
                        max_cum_id_res = max(max_cum_id_res, abs(lhs_cum - rhs_cum) / sc_cum)
                    denom_reg = max(abs(cum_w_b), e_scale)
                    max_reg_cum_id_res = max(max_reg_cum_id_res, abs(lhs_cum - rhs_cum) / denom_reg)

                    pi_now = e_act + cum_e_exit + cum_d_pl + cum_d_xfer + cum_d_coh - cum_w_b - e0_init
                    r_now = e_act + cum_e_exit + cum_d_pl + cum_d_coh + cum_d_c - cum_w_b - e0_init
                    max_pi = max(max_pi, pi_now)
                    max_abs_r = max(max_abs_r, abs(r_now))

                    kp_cur = kp_next
                    el_cur = el_next
                    e_coh_cur = e_coh_next
                else:
                    kp_cur = kp_next
                    e_coh_cur = e_coh_next

                # Compat trace writing (exact Stage 2C format)
                if is_compat and trace_w is not None:
                    p_bn_c = (j_bn / dt_ph) / (sigma_y * cm.D_SE * 3.0)
                    p_bt_c = (j_bt / dt_ph) / (sigma_y * cm.D_SE * 3.0)
                    f_amn_c = ((st1["jn_sum"] + st2["jn_sum"]) / dt_ph) / (sigma_y * cm.D_SE * 3.0)
                    cl_ar, gr_ar, dmin_now, cov_p, nt_p, cov_g, nt_g = _compat_diag_metrics()
                    ke_se_c = 0.5 * float(vol @ np.einsum("pi,pi->p", v, v))
                    trace_w.writerow([steps_done, sim_time, dt_ph, phase_name := pname, y_blade, x_blade_disp / cm.D_SE, p_bn_c, p_bt_c, f_amn_c, cl_ar, gr_ar, dmin_now, cov_p, nt_p, cov_g, nt_g, ke_se_c])
                    continue

                # Stage 3B phase observables (IM-04 DWELL-end L_c^jn; IM-08 stride 25; IM-10 exit-before-tail)
                active_disk_ids_pre = list(active_disk_ids)
                grid_disk_orig = np.array([active_disk_ids_pre[int(lf)] for lf in fids_grid], dtype=int)
                p_bn = (j_bn / dt_ph) / (sigma_y * cm.D_SE * 3.0)
                if pname == "PINCH":
                    pinch_dts.append(dt_ph)
                    pinch_ps.append(p_bn)
                elif pname == "DWELL" and ph_step >= dwell_half_start:
                    dwell_ps.append(p_bn)
                    if jn_tot_step is not None:
                        nz = np.flatnonzero(jn_tot_step > 0.0)
                        for idx_k in nz:
                            d_orig = int(grid_disk_orig[idx_k])
                            nid = int(node[idx_k])
                            dwell_node_j_per_disk[d_orig][nid] = dwell_node_j_per_disk[d_orig].get(nid, 0.0) + float(jn_tot_step[idx_k])
                        if ph_step == n_ph:
                            # IM-04: primary L_c^jn_total strictly at DWELL final step
                            for d_orig in active_disk_ids_pre:
                                fm_d = grid_disk_orig == d_orig
                                jn_d = jn_tot_step[fm_d]
                                if np.any(jn_d > 0.0):
                                    dwell_end_lc_jn_per_disk[d_orig] = float(cm.compute_lc_jn(xy[fm_d], jn_d, am.x, cm.R_AM))
                                else:
                                    dwell_end_lc_jn_per_disk[d_orig] = 0.0
                            for wk, w_eps in widths_map.items():
                                ang_r = _compute_s_react_angles(xy, jn_tot_step, x, act_coh_n, t_n_next, w_eps, include_coh=True)
                                theta_react_dwell_end_deg[wk] = compute_occupied_angular_coverage_deg(ang_r, gap_rad=gap_rad)
                                theta_gap_dwell_end_deg[wk] = _compute_theta_gap_total(x, w_eps)

                # Periodic + phase-end C3-07 §3-5 intra-disk tensile stability check (IM-08: stride 25)
                if ph_step == n_ph or (pname in ("RELEASE", "HOLD_FREE") and ph_step % DIAG_SAMPLE_STRIDE_STEPS == 0):
                    _update_tensile_diag()

                # Post-step per-disk domain exit check BEFORE HOLD_FREE tail & separation sampling (IM-10)
                bad_disks = _check_stencil_bounds_per_disk(x, se_ids, active_disk_ids, g)
                if bad_disks:
                    if pname in ("PINCH", "DWELL"):
                        arm_status = f"DOMAIN_EXIT_{pname}"
                        pinch_dwell_completed = False
                        domain_exit_info = {
                            "exit_phase": pname,
                            "exit_step": int(steps_done),
                            "exit_disks": bad_disks,
                        }
                        stopped_early = True
                        break
                    else:
                        keep_ex = _isolate_exited_disks(bad_disks, pname)
                        act_coh_n = act_coh_n[keep_ex]
                        if t_n_next is not None:
                            t_n_next = t_n_next[keep_ex]

                # Filter grid impulse arrays to active (non-exited) disks after isolation
                assert jn_tot_step is not None
                if len(active_disk_ids) == len(active_disk_ids_pre):
                    xy_act = xy
                    jn_act = jn_tot_step
                    disk_act = grid_disk_orig
                else:
                    keep_g = np.array([not exited[int(d)] for d in grid_disk_orig], dtype=bool)
                    xy_act = xy[keep_g]
                    jn_act = jn_tot_step[keep_g]
                    disk_act = grid_disk_orig[keep_g]

                # IM-10: Per-disk separation event tracking across RELEASE & HOLD_FREE (after exit check)
                if pname in ("RELEASE", "HOLD_FREE"):
                    for d_orig in active_disk_ids:
                        fm_d = disk_act == d_orig
                        jn_sum_d = float(np.sum(jn_act[fm_d])) if np.any(fm_d) else 0.0
                        m_d = se_ids == d_orig
                        act_d_cnt = int(np.count_nonzero(act_coh_n[m_d])) if use_coh else 0
                        if jn_sum_d > 0.0 or act_d_cnt > 0:
                            disk_last_sep_event[d_orig] = None
                        elif disk_last_sep_event[d_orig] is None:
                            com_v_s = np.mean(v[m_d], axis=0)
                            ke_s = cm.apic_ke(vol[m_d], v[m_d], affine[m_d], h)
                            disk_last_sep_event[d_orig] = {
                                "separation_step": int(steps_done),
                                "separation_phase": str(pname),
                                "separation_time": float(sim_time),
                                "separation_com_v": [float(com_v_s[0]), float(com_v_s[1])],
                                "separation_ke": float(ke_s),
                            }

                # HOLD_FREE tail observables (after exit isolation so exited disks never contaminate step k)
                if pname == "HOLD_FREE" and (ph_step >= hf_tail_start or ph_step == n_ph):
                    tail_window_steps += 1
                    for wk, w_eps in widths_map.items():
                        ang_r = _compute_s_react_angles(xy_act, jn_act, x, act_coh_n, t_n_next, w_eps, include_coh=True)
                        ang_c = _compute_s_react_angles(xy_act, jn_act, x, act_coh_n, t_n_next, w_eps, include_coh=False)
                        hf_tail_theta_react[wk].append(compute_occupied_angular_coverage_deg(ang_r, gap_rad=gap_rad))
                        hf_tail_theta_comp_only[wk].append(compute_occupied_angular_coverage_deg(ang_c, gap_rad=gap_rad))
                        hf_tail_theta_gap[wk].append(_compute_theta_gap_total(x, w_eps))
                    for d_orig in range(n_disks_total):
                        if exited[d_orig]:
                            hf_tail_am_jn_per_disk[d_orig].append(0.0)
                            hf_tail_act_coh_per_disk[d_orig].append(0)
                            hf_tail_per_disk_theta[d_orig].append(0.0)
                        else:
                            fm_d = disk_act == d_orig
                            jn_d = jn_act[fm_d]
                            xy_d = xy_act[fm_d]
                            jn_sum_d = float(np.sum(jn_d)) if len(jn_d) else 0.0
                            m_d = se_ids == d_orig
                            act_d_mask = act_coh_n[m_d]
                            act_d_cnt = int(np.count_nonzero(act_d_mask))
                            t_d = t_n_next[m_d] if t_n_next is not None else None
                            ang_d = _compute_s_react_angles(xy_d, jn_d, x[m_d], act_d_mask, t_d, cm.EPS_COV, include_coh=True)
                            hf_tail_am_jn_per_disk[d_orig].append(jn_sum_d)
                            hf_tail_act_coh_per_disk[d_orig].append(act_d_cnt)
                            hf_tail_per_disk_theta[d_orig].append(compute_occupied_angular_coverage_deg(ang_d, gap_rad=gap_rad))
    finally:
        if trace_f is not None:
            trace_f.close()

    elapsed_s = time.monotonic() - t0
    if is_compat:
        assert compat_stage2c_trace_path is not None
        return {
            "registration": STAGE3B0_REGISTRATION,
            "label": LABEL,
            "study_scope": "T3B1_STAGE2C_COMPAT_REGRESSION",
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "arm_id": arm_id,
            "status": arm_status,
            "steps_done": steps_done,
            "elapsed_s": elapsed_s,
            "trace_sha256": hashlib.sha256(compat_stage2c_trace_path.read_bytes()).hexdigest(),
        }

    if arm_status == "COMPLETE" and len(active_disk_ids) == 0:
        arm_status = "COMPLETE_ALL_EXITED"

    # PINCH & DWELL integral loads (C3-09: fixed physical window W = 10*T1 plus W/2, 2W)
    i_pinch = float(np.sum(np.asarray(pinch_ps) * np.asarray(pinch_dts))) if pinch_ps else 0.0
    pbar_w = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, W_C309) if pinch_ps else {}
    pbar_half = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 0.5 * W_C309) if pinch_ps else {}
    pbar_dbl = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 2.0 * W_C309) if pinch_ps else {}
    p_dwell = float(np.mean(dwell_ps)) if dwell_ps else None

    # 7-disk L_c^jn_total strictly at DWELL final step (IM-04) + second-half diagnostic
    lc_jn_per_disk = [float(v) for v in dwell_end_lc_jn_per_disk]
    lc_jn_total = float(sum(lc_jn_per_disk))
    lc_jn_half_per_disk: list[float] = []
    for d_orig in range(n_disks_total):
        dm = dwell_node_j_per_disk[d_orig]
        if dm:
            nids = np.array(list(dm.keys()), dtype=int)
            njs = np.array([dm[int(nid)] for nid in nids], dtype=float)
            nxy = np.column_stack(np.divmod(nids, g + 1)) / float(g)
            lc_jn_half_per_disk.append(float(cm.compute_lc_jn(nxy, njs, am.x, cm.R_AM)))
        else:
            lc_jn_half_per_disk.append(0.0)
    lc_jn_dwell_half_diag = float(sum(lc_jn_half_per_disk))
    lc_theta_total = float(cm.R_AM * math.radians(theta_react_dwell_end_deg["eps"]))

    # HOLD_FREE tail median & end diagnostics
    bar_theta = {
        wk: (float(np.median(hf_tail_theta_react[wk])) if hf_tail_theta_react[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_end = {
        wk: (float(hf_tail_theta_react[wk][-1]) if hf_tail_theta_react[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_comp_med = {
        wk: (float(np.median(hf_tail_theta_comp_only[wk])) if hf_tail_theta_comp_only[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_comp_end = {
        wk: (float(hf_tail_theta_comp_only[wk][-1]) if hf_tail_theta_comp_only[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_gap_med = {
        wk: (float(np.median(hf_tail_theta_gap[wk])) if hf_tail_theta_gap[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_gap_end = {
        wk: (float(hf_tail_theta_gap[wk][-1]) if hf_tail_theta_gap[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    per_disk_theta_med = [
        (float(np.median(hf_tail_per_disk_theta[d])) if hf_tail_per_disk_theta[d] else 0.0)
        for d in range(n_disks_total)
    ]

    # Per-disk 3-category classification & separation summary (IM-10: never fabricate HOLD_FREE on early abort!)
    if tail_window_steps > 0:
        per_disk_cats = [
            classify_disk_3cat(exited[d], hf_tail_am_jn_per_disk[d], hf_tail_act_coh_per_disk[d])
            for d in range(n_disks_total)
        ]
    else:
        per_disk_cats = [
            ("DOMAIN_EXIT" if exited[d] else "UNOBSERVED")
            for d in range(n_disks_total)
        ]
    n_attached = sum(1 for c_cat in per_disk_cats if c_cat == "ATTACHED")
    n_separated = sum(1 for c_cat in per_disk_cats if c_cat == "SEPARATED")
    n_domain_exit = sum(1 for c_cat in per_disk_cats if c_cat == "DOMAIN_EXIT")
    n_unobserved = sum(1 for c_cat in per_disk_cats if c_cat == "UNOBSERVED")
    per_disk_tail_am_jn_max = [
        (float(max(hf_tail_am_jn_per_disk[d])) if hf_tail_am_jn_per_disk[d] else 0.0)
        for d in range(n_disks_total)
    ]
    per_disk_tail_act_coh_max = [
        (int(max(hf_tail_act_coh_per_disk[d])) if hf_tail_act_coh_per_disk[d] else 0)
        for d in range(n_disks_total)
    ]

    # IM-10: Per-disk separation / exit event summary (7 entries; unobserved stays None)
    per_disk_separation: list[dict[str, Any]] = []
    for d_orig in range(n_disks_total):
        cat_d = per_disk_cats[d_orig]
        if cat_d == "DOMAIN_EXIT":
            ex_d = exited_disks.get(str(d_orig), {})
            per_disk_separation.append({
                "disk_id": d_orig,
                "outcome_category": cat_d,
                "separation_step": None,
                "separation_phase": None,
                "separation_time": None,
                "separation_com_v": None,
                "separation_ke": None,
                "exit_step": ex_d.get("exit_step"),
                "exit_phase": ex_d.get("exit_phase"),
            })
        elif cat_d == "SEPARATED" and disk_last_sep_event[d_orig] is not None:
            ev_s = disk_last_sep_event[d_orig]
            assert ev_s is not None
            per_disk_separation.append({
                "disk_id": d_orig,
                "outcome_category": cat_d,
                **ev_s,
                "exit_step": None,
                "exit_phase": None,
            })
        else:
            per_disk_separation.append({
                "disk_id": d_orig,
                "outcome_category": cat_d,
                "separation_step": None,
                "separation_phase": None,
                "separation_time": None,
                "separation_com_v": None,
                "separation_ke": None,
                "exit_step": None,
                "exit_phase": None,
            })

    max_id_res = max(max_step_id_res, max_cum_id_res)
    max_reg_id_res = max(max_reg_step_id_res, max_reg_cum_id_res)
    ledger_summary = {
        "e0_init": e0_init,
        "e_scale": e_scale,
        "cum_w_b": cum_w_b,
        "max_w_b": max_w_b,
        "cum_d_p2g": cum_d_p2g,
        "cum_d_g2p": cum_d_g2p,
        "cum_D_xfer": cum_d_xfer,
        "cum_D_pl": cum_d_pl,
        "cum_D_coh": cum_d_coh,
        "e_coh_end": e_coh_cur,
        "cum_E_exit": cum_e_exit,
        "cum_D_c": cum_d_c,
        "cum_R_t": cum_r_t,
        "max_Pi": max_pi if max_pi > -math.inf else 0.0,
        "max_abs_r": max_abs_r,
        "sum_pos_se_se": sum_pos_se_se,
        "sum_pos_st1": sum_pos_st1,
        "sum_pos_blade": sum_pos_blade,
        "sum_pos_st2": sum_pos_st2,
        "sum_pos_subproj": sum_pos_se_se + sum_pos_st1 + sum_pos_blade + sum_pos_st2,
        "d_xfer_sign_ok": d_xfer_sign_ok,
        "d_pl_sign_ok": d_pl_sign_ok,
        "d_coh_sign_ok": d_coh_sign_ok,
        "max_identity_rel_residual": max_id_res,
        "max_registered_identity_rel_residual": max_reg_id_res,
        "max_registered_step_identity_rel_residual": max_reg_step_id_res,
        "max_registered_cum_identity_rel_residual": max_reg_cum_id_res,
        "max_step_identity_rel_residual": max_step_id_res,
        "max_cum_identity_rel_residual": max_cum_id_res,
        "plastic_step_count": plastic_step_count,
        "max_dev_log_strain": max_dev_log_strain,
    }

    e_coh_total_ref = e_coh_cur + cum_d_coh + cum_e_coh_exit
    def _coh_rel_err(w_val: float) -> float:
        if abs(e_coh_total_ref) <= 1e-30 and abs(w_val) <= 1e-30:
            return 0.0
        return abs(w_val - e_coh_total_ref) / max(abs(e_coh_total_ref), 1e-30)

    err_trap = _coh_rel_err(cum_w_coh_open_trap)
    err_disp = _coh_rel_err(cum_w_coh_open_disp)
    err_ke = _coh_rel_err(cum_w_coh_open_ke)

    adhesion_summary = {
        "enabled": bool(use_coh),
        "cohesive_force_transfer": "p2g_weak_form",
        "coh_work_formula": "v232_ratified_vector_trapezoidal_p2g_applied",
        "im07_status": "RATIFIED_IM07_Q1_VECTOR_TRAPEZOIDAL_20261211",
        "w_ad": w_ad_val,
        "w_star": float(w_star),
        "sigma_c": sigma_c_val,
        "sigma_c_over_sigma_y": sigma_c_val / cm.SIGMA_Y,
        "n_sub": int(n_sub),
        "dt_eff": float(ts_coh["dt_eff"]) if ts_coh is not None else float(dt_nominal),
        "T_coh": _safe_finite_float(ts_coh["T_coh"]) if ts_coh is not None else None,
        "T_coh_over_dt_eff": _safe_finite_float(ts_coh["T_coh_over_dt_eff"]) if ts_coh is not None else None,
        "contacted_particles_max": int(contacted_particles_max),
        "active_coh_particles_max": int(active_coh_particles_max),
        "ruptured_particles_end": int(np.count_nonzero(coh_dmg >= 1.0)) if use_coh else 0,
        "max_E_coh": float(max_e_coh),
        "cum_D_coh": float(cum_d_coh),
        "cum_D_coh_per_disk": [float(v) for v in cum_d_coh_per_disk],
        "cum_w_coh_open": float(cum_w_coh_open_trap),
        "cum_w_coh_open_trap_ratified": float(cum_w_coh_open_trap),
        "cum_w_coh_open_trap_proposed": float(cum_w_coh_open_trap),
        "cum_w_coh_open_registered_v22": float(cum_w_coh_open_disp),
        "cum_w_coh_open_mid_vel_diag": float(cum_w_coh_open_ke),
        "cum_w_coh_open_disp": float(cum_w_coh_open_disp),
        "cum_w_coh_open_trap": float(cum_w_coh_open_trap),
        "cum_w_coh_open_ke": float(cum_w_coh_open_ke),
        "cum_e_coh_exit": float(cum_e_coh_exit),
        "coh_work_balance_rel_err": float(err_trap),
        "coh_work_balance_trap_ratified_rel_err": float(err_trap),
        "coh_work_balance_trap_proposed_rel_err": float(err_trap),
        "coh_work_balance_registered_v22_rel_err": float(err_disp),
        "coh_work_balance_mid_vel_diag_rel_err": float(err_ke),
        "coh_work_balance_disp_rel_err": float(err_disp),
        "coh_work_balance_trap_rel_err": float(err_trap),
        "coh_work_balance_ke_rel_err": float(err_ke),
    }

    max_sp_all = max(max_spacing_over_h_per_disk) if max_spacing_over_h_per_disk else 0.0
    total_empty_int = sum(max_empty_cells_per_disk)

    res: dict[str, Any] = {
        "arm_id": arm_id,
        "registration": registration,
        "label": LABEL,
        "study_scope": study_scope,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "status": arm_status,
        "pinch_dwell_completed": bool(pinch_dwell_completed),
        "se_se_normal_mode": SE_SE_NORMAL_MODE_STAGE3B,
        "cells": int(cells),
        "grid": g,
        "h": h,
        "seed": int(seed),
        "mu": float(mu),
        "w_star": float(w_star),
        "w_ad": w_ad_val,
        "sigma_c": sigma_c_val,
        "contact_mode": "legacy_node",
        "dt_nominal": float(dt_nominal),
        "dt_eff": float(adhesion_summary["dt_eff"]),
        "steps_done": steps_done,
        "sim_time": sim_time,
        "tail_window_steps": int(tail_window_steps),
        "elapsed_s": elapsed_s,
        "ms_per_step": (1000.0 * elapsed_s / steps_done) if steps_done > 0 else 0.0,
        "max_abs_y_blade_err_dwell": max_abs_y_blade_err_dwell,
        "min_j_bn": 0.0 if min_j_bn == math.inf else float(min_j_bn),
        "min_am_jn_node": 0.0 if min_am_jn_node == math.inf else float(min_am_jn_node),
        "min_am_jn_node_raw": 0.0 if min_am_jn_node == math.inf else float(min_am_jn_node),
        "min_am_jn_node_cleaned_diag": 0.0 if min_am_jn_node_cleaned_diag == math.inf else float(min_am_jn_node_cleaned_diag),
        "p_bn_normalization": "sigma_y * D_SE * 3.0",
        "C309_window_W": float(W_C309),
        "I_pinch": i_pinch,
        "P_bar_W": pbar_w.get("max_p_blade_window_mean_over_sy"),
        "P_bar_W_half": pbar_half.get("max_p_blade_window_mean_over_sy"),
        "P_bar_W_double": pbar_dbl.get("max_p_blade_window_mean_over_sy"),
        "P_dwell": p_dwell,
        "L_c_jn_total": lc_jn_total,
        "L_c_jn_per_disk": lc_jn_per_disk,
        "L_c_jn_dwell_half_diag": lc_jn_dwell_half_diag,
        "L_c_jn_dwell_half_per_disk": lc_jn_half_per_disk,
        "L_c_theta_total": lc_theta_total,
        "L_c_theta_over_L_c_jn": (lc_theta_total / lc_jn_total) if lc_jn_total > 0.0 else None,
        "e_tot_release_start_cluster": e_tot_release_start,
        "ke_release_start_cluster": ke_release_start,
        "ke_over_e_tot_release_start": (ke_release_start / e_tot_release_start) if e_tot_release_start > 0.0 else None,
        "u_el_release_start_per_disk": u_el_release_start_per_disk,
        "Lambda_jn": (w_ad_val * lc_jn_total / e_tot_release_start) if e_tot_release_start > 0.0 else None,
        "Lambda_theta": (w_ad_val * lc_theta_total / e_tot_release_start) if e_tot_release_start > 0.0 else None,
        "theta_react_dwell_end_deg": theta_react_dwell_end_deg,
        "theta_gap_dwell_end_deg": theta_gap_dwell_end_deg,
        "bar_theta_react_total_deg": bar_theta,
        "theta_react_total_end_deg": theta_end,
        "theta_react_total_comp_only_deg": theta_comp_med,
        "theta_react_total_comp_only_end_deg": theta_comp_end,
        "theta_gap_total_deg": theta_gap_med,
        "theta_gap_total_end_deg": theta_gap_end,
        "theta_react_per_disk_tail_median_deg": per_disk_theta_med,
        "sum_per_disk_theta_react_deg": float(sum(per_disk_theta_med)),
        "n_attached": n_attached,
        "n_separated": n_separated,
        "n_domain_exit": n_domain_exit,
        "n_unobserved": n_unobserved,
        "per_disk_categories": per_disk_cats,
        "per_disk_separation": per_disk_separation,
        "per_disk_tail_am_jn_max": per_disk_tail_am_jn_max,
        "per_disk_tail_active_coh_max": per_disk_tail_act_coh_max,
        "exited_disks": exited_disks,
        "domain_exit_info": domain_exit_info,
        "adhesion": adhesion_summary,
        "tensile_stability_diag": {
            "diag_sample_stride_steps": DIAG_SAMPLE_STRIDE_STEPS,
            "max_neighbor_spacing_over_h": max_sp_all,
            "neighbor_spacing_le_2h": bool(max_sp_all <= 2.0),
            "internal_empty_cells": int(total_empty_int),
            "per_disk_max_spacing_over_h": max_spacing_over_h_per_disk,
            "per_disk_empty_cells": max_empty_cells_per_disk,
        },
        "ledger_summary": ledger_summary,
    }
    return _sanitize_json(res)


def run_stage3b_compat_stage2c_regression(
    engine: Any,
    *,
    out: Path,
    n_steps_override: int | None = 100,
) -> dict[str, Any]:
    """T_3B1: Execute Stage 3B W_ad=0 core kernel with Stage 2C compat seeding & blade path for bit-exact match."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    contract = s2c._expected_arm_contract(
        contact="F",
        pinch_frac=0.25,
        shear_over_d=1.20,
        mu=0.5,
        seed=202,
        cells=12,
        dt_scale=1.0,
        x_shift_phys=s2c.X_SHIFT_PHYS,
        schedule_mode="stage2c_exact",
        limit_s=3600.0,
        engine=engine,
        n_steps_override=n_steps_override,
    )
    v_b = float(contract["v_blade"])
    phases = [("PINCH", int(contract["n_pinch"]), float(contract["dt_pinch"]), 0.0, -v_b)]
    if int(contract["n_shear"]) > 0:
        phases.append(("SHEAR", int(contract["n_shear"]), float(contract["dt_shear"]), v_b, 0.0))
    phases.append(("RELEASE", int(contract["n_rel"]), float(contract["dt_rel"]), 0.0, v_b))
    if int(contract["n_hold"]) > 0:
        phases.append(("HOLD_FREE", int(contract["n_hold"]), float(contract["dt_hold"]), 0.0, 0.0))

    grid = int(contract["grid"])
    se_centers = contract["se_centers0"].copy()
    x, se_ids, vol = cl.seed_cluster_disks(se_centers, cm.R_SE, grid)
    return _run_multifield_7disk_core(
        engine,
        arm_id="T3B1_COMPAT",
        cells=12,
        seed=202,
        mu=0.5,
        w_ad=0.0,
        sigma_c=cm.SIGMA_C_DEFAULT,
        dt_nominal=float(contract["dt_pinch"]),
        phases=phases,
        x=x,
        vol=vol,
        se_ids=se_ids,
        se_centers=se_centers,
        am_center=contract["am_center"].copy(),
        y_blade0=float(contract["y_blade0"]),
        y_b_end_snap=None,
        bmask=None,
        ap=None,
        per_disk_pairs=None,
        limit_s=3600.0,
        compat_stage2c_trace_path=out / "trace.csv",
        compat_contract=contract,
        enable_ledger=True,
    )


def run_stage3b_cluster_arm(
    engine: Any,
    spec: dict[str, Any],
    *,
    custom_phases: list[tuple[str, int, float, float, float]] | None = None,
    n_steps_override: int | None = None,
    init_disk_vel_override: dict[int, tuple[float, float]] | None = None,
    y_blade0_override: float | None = None,
    _disable_p2g_coh_force_for_test: bool = False,
) -> dict[str, Any]:
    """Run one ratified Stage 3B v2.2 7-disk cluster arm (3B-0 W_ad=0 or 3B-1 W_ad>0)."""
    cmode = str(spec.get("contact_mode", "legacy_node"))
    if cmode != "legacy_node":
        raise ValueError(f"Stage 3B requires ratified GS-1(1b) contact_mode='legacy_node', got {cmode!r}")
    cells = int(spec["cells"])
    seed = int(spec["seed"])
    mu = float(spec["mu"])
    w_ad = float(spec["w_ad"])
    sigma_c = float(spec.get("sigma_c", cm.SIGMA_C_DEFAULT))
    dt_nom = float(spec["dt_nominal"])
    if w_ad < 0.0:
        raise ValueError(f"w_ad must be >= 0, got {w_ad}")
    ts_coh = cm.compute_cohesive_timestep(cells, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_nom)
    dt_run = float(ts_coh["dt_eff"]) if w_ad > 0.0 else dt_nom

    geom = build_stage3b_cluster_geometry(seed=seed, cells=cells)
    if custom_phases is not None:
        phases = list(custom_phases)
        y_snap = None
    else:
        phases = build_stage3b_phases(dt_run)
        y_snap = Y_B_END if n_steps_override is None else None
        if n_steps_override is not None:
            rem = int(n_steps_override)
            clipped = []
            for pname, n_ph, dt_ph, vxb, vyb in phases:
                if rem <= 0:
                    break
                take = min(n_ph, rem)
                clipped.append((pname, take, dt_ph, vxb, vyb))
                rem -= take
            phases = clipped

    return _run_multifield_7disk_core(
        engine,
        arm_id=str(spec["arm_id"]),
        cells=cells,
        seed=seed,
        mu=mu,
        w_ad=w_ad,
        sigma_c=sigma_c,
        dt_nominal=dt_nom,
        phases=phases,
        x=geom["x"],
        vol=geom["vol"],
        se_ids=geom["se_ids"],
        se_centers=geom["se_centers"],
        am_center=geom["am_center"],
        y_blade0=float(y_blade0_override) if y_blade0_override is not None else Y_BLADE0,
        y_b_end_snap=y_snap,
        bmask=geom["bmask"],
        ap=geom["ap"],
        per_disk_pairs=geom["per_disk_pairs"],
        limit_s=float(spec.get("limit_s", DEFAULT_ARM_LIMIT_S)),
        init_disk_vel_override=init_disk_vel_override,
        enable_ledger=True,
        registration=str(spec.get("registration", STAGE3B0_REGISTRATION)),
        study_scope=str(spec.get("study_scope", STAGE3B0_STUDY_SCOPE)),
        w_star=float(spec.get("w_star", w_ad / (cm.SIGMA_Y * cm.D_SE))),
        n_sub=int(ts_coh["n_sub"]) if w_ad > 0.0 else 1,
        ts_coh=ts_coh,
        _disable_p2g_coh_force_for_test=_disable_p2g_coh_force_for_test,
    )


# ---------------------------------------------------------------------------
# 4. Arm Matrices (3B-0 7 Arms, 3B-1 9+1 Arms) & Fail-Closed Evaluators (§3)
# ---------------------------------------------------------------------------

def build_stage3b0_specs(limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Build ratified Stage 3B-0 7-arm W_ad=0 matrix (§3-1, sorted LPT for parallel efficiency)."""
    dt36 = cm.dt_cfl(36)
    dt24 = cm.dt_cfl(24)
    raw = [
        ("S3B0_C36_MU50_DT36H_S202", "DT36_CHECK", 36, 0.5 * dt36, 202),
        ("S3B0_C36_MU50_DT36_S202", "GRID_LADDER_BASE", 36, dt36, 202),
        ("S3B0_C36_MU50_DT36_S101", "SEED_NEG_CTRL", 36, dt36, 101),
        ("S3B0_C24_MU50_DT24H_S202", "DT24_LADDER", 24, 0.5 * dt24, 202),
        ("S3B0_C24_MU50_DT36_S202", "GRID_LADDER", 24, dt36, 202),
        ("S3B0_C24_MU50_DT24_S202", "DT24_LADDER", 24, dt24, 202),
        ("S3B0_C18_MU50_DT36_S202", "GRID_LADDER", 18, dt36, 202),
    ]
    specs: list[dict[str, Any]] = []
    for aid, grp, c, dt_b, sd in raw:
        planned = sum(p[1] for p in build_stage3b_phases(dt_b))
        specs.append({
            "arm_id": aid,
            "group": grp,
            "registration": STAGE3B0_REGISTRATION,
            "study_scope": STAGE3B0_STUDY_SCOPE,
            "cells": int(c),
            "seed": int(sd),
            "mu": 0.5,
            "w_star": 0.0,
            "w_ad": 0.0,
            "sigma_c_over_sigma_y": 0.5,
            "sigma_c": cm.SIGMA_C_DEFAULT,
            "contact_mode": "legacy_node",
            "dt_nominal": float(dt_b),
            "dt_eff": float(dt_b),
            "n_sub": 1,
            "T_coh_over_dt_eff": None,
            "planned_steps": int(planned),
            "limit_s": float(limit_s),
        })
    assert len(specs) == 7
    return specs


def build_stage3b1_specs(
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    *,
    include_cond_w1e4: bool = False,
) -> list[dict[str, Any]]:
    """Build ratified Stage 3B-1 9-arm (or 10-arm with conditional W1e4 last) 36c W* sweep matrix (§3-2)."""
    dt36 = cm.dt_cfl(36)
    rows = [
        ("S3B1_C36_MU50_W3e4_SC05_S202", "PRIMARY_SWEEP", 3e-4, 0.5, 202, dt36),
        ("S3B1_C36_MU50_W1e3_SC05_S202", "PRIMARY_SWEEP", 1e-3, 0.5, 202, dt36),
        ("S3B1_C36_MU50_W3e3_SC05_S202", "PRIMARY_SWEEP", 3e-3, 0.5, 202, dt36),
        ("S3B1_C36_MU50_W1e2_SC05_S202", "PRIMARY_SWEEP", 1e-2, 0.5, 202, dt36),
        ("S3B1_C36_MU50_W3e2_SC05_S202", "PRIMARY_SWEEP", 3e-2, 0.5, 202, dt36),
        ("S3B1_C36_MU50_W1e3_SC10_S202", "SIGMA_C_PAIR", 1e-3, 1.0, 202, dt36),
        ("S3B1_C36_MU50_W3e3_SC10_S202", "SIGMA_C_PAIR", 3e-3, 1.0, 202, dt36),
        ("S3B1_C36_MU50_W3e3_SC05_S101", "SEED_CHECK", 3e-3, 0.5, 101, dt36),
        ("S3B1_C36_MU50_W3e3_SC05_S202_DT2", "DT36_CHECK", 3e-3, 0.5, 202, 0.5 * dt36),
    ]
    if include_cond_w1e4:
        rows.append(("S3B1_C36_MU50_W1e4_SC05_S202", "CONDITIONAL_LOWER_EXT", 1e-4, 0.5, 202, dt36))

    specs: list[dict[str, Any]] = []
    for aid, grp, w_star, sc_rat, sd, dt_b in rows:
        w_ad = float(w_star) * cm.SIGMA_Y * cm.D_SE
        sigma_c = float(sc_rat) * cm.SIGMA_Y
        ts = cm.compute_cohesive_timestep(36, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_b)
        planned = sum(p[1] for p in build_stage3b_phases(float(ts["dt_eff"])))
        specs.append({
            "arm_id": aid,
            "group": grp,
            "registration": STAGE3B1_REGISTRATION,
            "study_scope": STAGE3B1_STUDY_SCOPE,
            "cells": 36,
            "seed": int(sd),
            "mu": 0.5,
            "w_star": float(w_star),
            "w_ad": w_ad,
            "sigma_c_over_sigma_y": float(sc_rat),
            "sigma_c": sigma_c,
            "contact_mode": "legacy_node",
            "dt_nominal": float(dt_b),
            "dt_eff": float(ts["dt_eff"]),
            "n_sub": int(ts["n_sub"]),
            "T_coh_over_dt_eff": float(ts["T_coh_over_dt_eff"]),
            "planned_steps": int(planned),
            "limit_s": float(limit_s),
        })
    return specs


def _verify_finite_gl(ls: Any, *, w_ad_expected: float = 0.0) -> dict[str, Any]:
    """Fail-closed Stage 3B Gate GL check (IM-03): strict types, non-negative step & cum registered residuals, zero sum_pos."""
    if not isinstance(ls, dict):
        return {"pass": False, "errors": ["MISSING_LEDGER"]}
    errs: list[str] = []
    req_floats = (
        "max_w_b",
        "max_Pi",
        "sum_pos_subproj",
        "cum_D_xfer",
        "cum_D_pl",
        "cum_D_coh",
        "cum_E_exit",
        "max_identity_rel_residual",
        "max_registered_identity_rel_residual",
        "max_registered_step_identity_rel_residual",
        "max_registered_cum_identity_rel_residual",
    )
    vals: dict[str, float] = {}
    for k in req_floats:
        fv = _safe_finite_float(ls.get(k))
        if fv is None:
            errs.append(f"NONFINITE_OR_MISSING_{k}")
        else:
            vals[k] = fv

    for bk in ("d_xfer_sign_ok", "d_pl_sign_ok", "d_coh_sign_ok"):
        bv = ls.get(bk)
        if type(bv) is not bool or bv is not True:
            errs.append(f"INVALID_BOOL_{bk}")

    if errs:
        return {"pass": False, "errors": errs}

    max_wb = vals["max_w_b"]
    e_ref = max(max_wb, 7.0 * cm.U_REF)
    if max_wb <= 0.0:
        errs.append("max_w_b_nonpositive")
    if vals["max_Pi"] > 0.01 * max_wb:
        errs.append("max_Pi_exceeds_1pct_max_w_b")
    if vals["sum_pos_subproj"] != 0.0:
        errs.append("sum_pos_subproj_nonzero")
    for rk in (
        "max_identity_rel_residual",
        "max_registered_identity_rel_residual",
        "max_registered_step_identity_rel_residual",
        "max_registered_cum_identity_rel_residual",
    ):
        rv = vals[rk]
        if rv < 0.0:
            errs.append(f"{rk}_negative")
        elif rv > 1e-12:
            errs.append(f"{rk}_gt_1e-12")
    # I3-N01: strict bidirectional equality between aggregate registered residual and max(step, cum)
    exp_reg_max = max(
        vals["max_registered_step_identity_rel_residual"],
        vals["max_registered_cum_identity_rel_residual"],
    )
    reg_agg = vals["max_registered_identity_rel_residual"]
    if abs(reg_agg - exp_reg_max) > 1e-12 * max(abs(reg_agg), abs(exp_reg_max)):
        errs.append("max_registered_identity_rel_residual_inconsistent_with_step_cum")
    if vals["cum_D_xfer"] < -1e-10 * e_ref:
        errs.append("cum_D_xfer_negative")
    if vals["cum_D_pl"] < -1e-10 * e_ref:
        errs.append("cum_D_pl_negative")
    if vals["cum_D_coh"] < -1e-12 * e_ref:
        errs.append("cum_D_coh_negative")
    if float(w_ad_expected) == 0.0 and abs(vals["cum_D_coh"]) > 1e-15:
        errs.append("cum_D_coh_nonzero_at_wad0")
    if vals["cum_E_exit"] < 0.0:
        errs.append("cum_E_exit_negative")

    return _sanitize_json({
        "pass": bool(not errs),
        "errors": errs,
        "max_w_b": max_wb,
        "max_Pi_over_max_w_b": (vals["max_Pi"] / max_wb) if max_wb > 0.0 else None,
        "sum_pos_subproj": vals["sum_pos_subproj"],
        "max_identity_rel_residual": vals["max_identity_rel_residual"],
        "max_registered_identity_rel_residual": vals["max_registered_identity_rel_residual"],
        "max_registered_step_identity_rel_residual": vals["max_registered_step_identity_rel_residual"],
        "max_registered_cum_identity_rel_residual": vals["max_registered_cum_identity_rel_residual"],
        "cum_E_exit": vals["cum_E_exit"],
    })


def _verify_arm_spec_and_ledger(r: Any, sp: dict[str, Any], *, require_tcoh_20: bool) -> dict[str, Any]:
    if not isinstance(r, dict):
        return {"pass": False, "errors": ["missing_receipt"]}
    errs: list[str] = []

    # Exact per-phase (step_lo, step_hi, t_start_before_phase, dt_ph, t_lo, t_hi) for IM-02 exact step->time recomputation
    phase_bounds: dict[str, tuple[int, int, float, float, float, float]] = {}
    s_acc = 0
    t_acc = 0.0
    for pname_b, n_ph_b, dt_ph_b, _, _ in build_stage3b_phases(float(sp["dt_eff"])):
        phase_bounds[pname_b] = (s_acc + 1, s_acc + n_ph_b, t_acc, float(dt_ph_b), t_acc + dt_ph_b, t_acc + n_ph_b * dt_ph_b)
        s_acc += n_ph_b
        t_acc += n_ph_b * dt_ph_b

    def _expected_time_for_step(pname_q: str, step_q: int) -> float:
        s_lo_q, _, t_prev_q, dt_q, _, _ = phase_bounds[pname_q]
        return t_prev_q + (step_q - s_lo_q + 1) * dt_q

    # Metadata, identity & mandatory scope labels (IM-02 & IM-03 type-safe)
    if r.get("arm_id") != sp["arm_id"]:
        errs.append(f"arm_id:{r.get('arm_id')}!={sp['arm_id']}")
    if r.get("registration") != sp["registration"]:
        errs.append(f"registration:{r.get('registration')}!={sp['registration']}")
    if r.get("study_scope") != sp["study_scope"]:
        errs.append(f"study_scope:{r.get('study_scope')}!={sp['study_scope']}")
    if r.get("label") != LABEL:
        errs.append(f"label:{r.get('label')}!={LABEL}")
    for fk in ("physics_result", "stage3_go", "three_dimensional_go"):
        if r.get(fk) is not False:
            errs.append(f"scope_flag_{fk}_not_false")
    if r.get("se_se_normal_mode") != SE_SE_NORMAL_MODE_STAGE3B:
        errs.append(f"se_se_normal_mode:{r.get('se_se_normal_mode')}")

    status_v = r.get("status")
    if (not isinstance(status_v, str)) or (status_v not in VALID_3B_COMPLETE_STATUSES):
        errs.append(f"status:{type(status_v).__name__}")
    if r.get("pinch_dwell_completed") is not True:
        errs.append("pinch_dwell_not_completed")

    # Completeness checks (IM-02): exact planned_steps, sim_time, tail_window_steps
    steps_v = _safe_exact_int(r.get("steps_done"))
    if steps_v is None or steps_v != int(sp["planned_steps"]):
        errs.append(f"steps_done:{r.get('steps_done')}!={sp['planned_steps']}")
    sim_t = _safe_finite_float(r.get("sim_time"))
    if sim_t is None or abs(sim_t - T_TOTAL_STAGE3B) > TIME_STEP_FP_TOL:
        errs.append(f"sim_time_mismatch:{r.get('sim_time')}")
    tail_n = _safe_exact_int(r.get("tail_window_steps"))
    if tail_n is None or tail_n < 1:
        errs.append(f"tail_window_steps_invalid:{r.get('tail_window_steps')}")

    # Numerical spec matching
    c_v = _safe_exact_int(r.get("cells"))
    if c_v is None or c_v != int(sp["cells"]):
        errs.append(f"cells:{r.get('cells')}!={sp['cells']}")
    sd_v = _safe_exact_int(r.get("seed"))
    if sd_v is None or sd_v != int(sp["seed"]):
        errs.append(f"seed:{r.get('seed')}!={sp['seed']}")
    mu_v = _safe_finite_float(r.get("mu"))
    if mu_v is None or abs(mu_v - float(sp["mu"])) > 1e-12:
        errs.append("mu_mismatch_or_nonfinite")
    w_v = _safe_finite_float(r.get("w_ad"))
    if w_v is None or abs(w_v - float(sp["w_ad"])) > 1e-15 * max(1.0, abs(float(sp["w_ad"]))):
        errs.append("w_ad_mismatch_or_nonfinite")
    sc_v = _safe_finite_float(r.get("sigma_c"))
    if sc_v is None or abs(sc_v - float(sp["sigma_c"])) > 1e-15 * max(1.0, abs(float(sp["sigma_c"]))):
        errs.append("sigma_c_mismatch_or_nonfinite")
    cmode_v = r.get("contact_mode")
    if (not isinstance(cmode_v, str)) or (cmode_v != "legacy_node"):
        errs.append(f"contact_mode_invalid")
    dtn_v = _safe_finite_float(r.get("dt_nominal"))
    if dtn_v is None or abs(dtn_v - float(sp["dt_nominal"])) > 1e-15 * max(1.0, abs(float(sp["dt_nominal"]))):
        errs.append("dt_nominal_mismatch_or_nonfinite")
    dte_v = _safe_finite_float(r.get("dt_eff"))
    if dte_v is None or abs(dte_v - float(sp["dt_eff"])) > 1e-15 * max(1.0, abs(float(sp["dt_eff"]))):
        errs.append("dt_eff_mismatch_or_nonfinite")

    adh = _safe_dict(r.get("adhesion"))
    nsub_v = _safe_exact_int(adh.get("n_sub"))
    if nsub_v is None or nsub_v != int(sp["n_sub"]):
        errs.append(f"n_sub:{adh.get('n_sub')}!={sp['n_sub']}")
    if require_tcoh_20:
        tr = _safe_finite_float(adh.get("T_coh_over_dt_eff"))
        if tr is None or tr < 20.0:
            errs.append("T_coh_over_dt_eff_lt_20")

    jbn_v = _safe_finite_float(r.get("min_j_bn"))
    jbn_ok = (jbn_v is not None) and (jbn_v >= 0.0)
    if not jbn_ok:
        errs.append("min_j_bn_invalid")
    amjn_v = _safe_finite_float(r.get("min_am_jn_node"))
    amjn_ok = (amjn_v is not None) and (amjn_v >= 0.0)
    # I3-N02: if producer duplicate alias min_am_jn_node_raw is present, enforce strict equality with min_am_jn_node
    if "min_am_jn_node_raw" in r:
        amjn_raw_v = _safe_finite_float(r.get("min_am_jn_node_raw"))
        if (
            amjn_raw_v is None
            or amjn_raw_v < 0.0
            or (amjn_v is not None and abs(amjn_raw_v - amjn_v) > 1e-12 * max(abs(amjn_raw_v), abs(amjn_v)))
        ):
            amjn_ok = False
    if not amjn_ok:
        errs.append("min_am_jn_node_invalid")

    # bar_theta_react_total_deg domain check in [0, 360] (IM-03)
    bth = r.get("bar_theta_react_total_deg")
    if not isinstance(bth, dict):
        errs.append("bar_theta_react_total_deg_missing")
    else:
        for wk in ("eps_half", "eps", "eps_double"):
            tv = _safe_finite_float(bth.get(wk))
            if tv is None or tv < 0.0 or tv > 360.0:
                errs.append(f"bar_theta_{wk}_out_of_range")

    # 3-category counts (type-safe against unhashable entries IM-03) & COMPLETE_ALL_EXITED consistency
    na = _safe_exact_int(r.get("n_attached"))
    ns = _safe_exact_int(r.get("n_separated"))
    ne = _safe_exact_int(r.get("n_domain_exit"))
    cats = r.get("per_disk_categories")
    cats_ok = (
        na is not None and ns is not None and ne is not None
        and (na >= 0 and ns >= 0 and ne >= 0)
        and (na + ns + ne == 7)
        and isinstance(cats, list) and len(cats) == 7
        and all(isinstance(c_cat, str) and (c_cat in VALID_3CAT) for c_cat in cats)
        and sum(1 for c_cat in cats if c_cat == "ATTACHED") == na
        and sum(1 for c_cat in cats if c_cat == "SEPARATED") == ns
        and sum(1 for c_cat in cats if c_cat == "DOMAIN_EXIT") == ne
    )
    if not cats_ok:
        errs.append("3cat_count_or_labels_invalid")
    else:
        if (status_v == "COMPLETE_ALL_EXITED") != (ne == 7):
            errs.append("status_all_exited_mismatch")

    gl = _verify_finite_gl(r.get("ledger_summary"), w_ad_expected=float(sp["w_ad"]))
    if not gl.get("pass"):
        errs.append("gate_GL_failed")

    # Cross-check exited_disks <-> DOMAIN_EXIT categories <-> phase bounds <-> exit_time/com_v <-> cum_E_exit (IM-02)
    ex_disks = r.get("exited_disks")
    if cats_ok:
        expected_ex_keys = {str(d) for d, c_cat in enumerate(cats) if c_cat == "DOMAIN_EXIT"}
        if not isinstance(ex_disks, dict) or set(ex_disks.keys()) != expected_ex_keys:
            errs.append("exited_disks_keys_mismatch")
        else:
            sum_ex_e = 0.0
            for dk, ed in ex_disks.items():
                if not isinstance(ed, dict):
                    errs.append(f"exited_disk_{dk}_not_dict")
                    continue
                if _safe_exact_int(ed.get("disk_id")) != int(dk):
                    errs.append(f"exited_disk_{dk}_id_mismatch")
                ex_ph = ed.get("exit_phase")
                ex_st = _safe_exact_int(ed.get("exit_step"))
                ex_tm = _safe_finite_float(ed.get("exit_time"))
                ex_cv = ed.get("com_v")
                ex_cv_ok = isinstance(ex_cv, list) and len(ex_cv) == 2 and all(_safe_finite_float(v) is not None for v in ex_cv)
                if not ex_cv_ok:
                    errs.append(f"exited_disk_{dk}_com_v_invalid")
                if (not isinstance(ex_ph, str)) or (ex_ph not in ("RELEASE", "HOLD_FREE")):
                    errs.append(f"exited_disk_{dk}_phase_invalid")
                else:
                    s_lo, s_hi, _, dt_ph_e, t_lo, t_hi = phase_bounds[ex_ph]
                    if ex_st is None or ex_st < s_lo or ex_st > s_hi:
                        errs.append(f"exited_disk_{dk}_step_out_of_phase_bounds")
                    else:
                        t_exp_e = _expected_time_for_step(ex_ph, ex_st)
                        if (
                            ex_tm is None
                            or ex_tm < t_lo - TIME_STEP_FP_TOL
                            or ex_tm > t_hi + TIME_STEP_FP_TOL
                            or abs(ex_tm - t_exp_e) > TIME_STEP_FP_TOL
                        ):
                            errs.append(f"exited_disk_{dk}_time_mismatch_for_step")
                kt = _safe_finite_float(ed.get("ke_trans_d"))
                ka = _safe_finite_float(ed.get("ke_affine_d"))
                kap = _safe_finite_float(ed.get("ke_apic_d"))
                uel = _safe_finite_float(ed.get("u_el_d"))
                eco = _safe_finite_float(ed.get("e_coh_d"))
                de = _safe_finite_float(ed.get("delta_e_exit_d"))
                if any(v is None for v in (kt, ka, kap, uel, eco, de)):
                    errs.append(f"exited_disk_{dk}_nonfinite_energy")
                else:
                    assert kt is not None and ka is not None and kap is not None
                    assert uel is not None and eco is not None and de is not None
                    if kt < 0.0 or ka < 0.0 or kap < 0.0 or uel < -1e-15 or eco < -1e-15 or de < 0.0:
                        errs.append(f"exited_disk_{dk}_negative_energy")
                    if abs(kap - (kt + ka)) > 1e-12 * max(1.0, abs(kap)):
                        errs.append(f"exited_disk_{dk}_apic_sum_mismatch")
                    if abs(de - (kap + uel + eco)) > 1e-12 * max(1.0, abs(de)):
                        errs.append(f"exited_disk_{dk}_delta_e_mismatch")
                    sum_ex_e += de
            cum_ex = _safe_finite_float(_safe_dict(r.get("ledger_summary")).get("cum_E_exit"))
            if cum_ex is None or abs(cum_ex - sum_ex_e) > 1e-12 * max(1.0, abs(cum_ex), abs(sum_ex_e)):
                errs.append("cum_E_exit_sum_mismatch")

    # Verify per_disk_separation schema & phase/time/exit cross-consistency (IM-02 & IM-10)
    psep = r.get("per_disk_separation")
    if cats_ok:
        if not isinstance(psep, list) or len(psep) != 7:
            errs.append("per_disk_separation_missing_or_len")
        else:
            for d, entry in enumerate(psep):
                if not isinstance(entry, dict) or _safe_exact_int(entry.get("disk_id")) != d or entry.get("outcome_category") != cats[d]:
                    errs.append(f"per_disk_separation_{d}_mismatch")
                    continue
                if cats[d] == "SEPARATED":
                    s_st = _safe_exact_int(entry.get("separation_step"))
                    s_ph = entry.get("separation_phase")
                    s_tm = _safe_finite_float(entry.get("separation_time"))
                    s_ke = _safe_finite_float(entry.get("separation_ke"))
                    s_cv = entry.get("separation_com_v")
                    cv_ok = isinstance(s_cv, list) and len(s_cv) == 2 and all(_safe_finite_float(x_v) is not None for x_v in s_cv)
                    if (not isinstance(s_ph, str)) or (s_ph not in ("RELEASE", "HOLD_FREE")):
                        errs.append(f"per_disk_separation_{d}_phase_invalid")
                    else:
                        s_lo, s_hi, _, dt_ph_s, t_lo, t_hi = phase_bounds[s_ph]
                        if s_st is None or s_st < s_lo or s_st > s_hi:
                            errs.append(f"per_disk_separation_{d}_step_out_of_phase_bounds")
                        else:
                            t_exp_s = _expected_time_for_step(s_ph, s_st)
                            if (
                                s_tm is None
                                or s_tm < t_lo - TIME_STEP_FP_TOL
                                or s_tm > t_hi + TIME_STEP_FP_TOL
                                or abs(s_tm - t_exp_s) > TIME_STEP_FP_TOL
                            ):
                                errs.append(f"per_disk_separation_{d}_time_mismatch_for_step")
                    if s_ke is None or s_ke < 0.0 or not cv_ok:
                        errs.append(f"per_disk_separation_{d}_kinematics_invalid")
                    if entry.get("exit_step") is not None or entry.get("exit_phase") is not None:
                        errs.append(f"per_disk_separation_{d}_unexpected_exit_fields")
                elif cats[d] == "DOMAIN_EXIT":
                    if not (isinstance(ex_disks, dict) and str(d) in ex_disks and isinstance(ex_disks[str(d)], dict)):
                        errs.append(f"per_disk_separation_{d}_missing_exited_disk")
                    else:
                        ed_d = ex_disks[str(d)]
                        if _safe_exact_int(entry.get("exit_step")) != _safe_exact_int(ed_d.get("exit_step")):
                            errs.append(f"per_disk_separation_{d}_exit_step_mismatch")
                        ep_e = entry.get("exit_phase")
                        if (not isinstance(ep_e, str)) or ep_e != ed_d.get("exit_phase"):
                            errs.append(f"per_disk_separation_{d}_exit_phase_mismatch")
                    for sk in ("separation_step", "separation_phase", "separation_time", "separation_com_v", "separation_ke"):
                        if entry.get(sk) is not None:
                            errs.append(f"per_disk_separation_{d}_unexpected_{sk}")
                else:  # ATTACHED
                    for sk in ("separation_step", "separation_phase", "separation_time", "separation_com_v", "separation_ke", "exit_step", "exit_phase"):
                        if entry.get(sk) is not None:
                            errs.append(f"per_disk_separation_{d}_unexpected_{sk}")

    return {
        "pass": bool(not errs),
        "errors": errs,
        "gate_GL": gl,
        "min_j_bn_ok": jbn_ok,
        "min_am_jn_node_ok": amjn_ok,
        "cats_ok": cats_ok,
    }


def evaluate_stage3b0_suite(arm_results: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Fail-closed Stage 3B-0 evaluator (§3-1, Codex V2-B03 & IM-02/03/04): 3B0_PASS <=> G3B0-L & G3B0-NEG & G3B0-C."""
    specs = build_stage3b0_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_ids = [sp["arm_id"] for sp in specs]
    arms_map = arm_results if isinstance(arm_results, dict) else {}
    missing = [aid for aid in req_ids if aid not in arms_map]
    if missing:
        return {
            "registration": STAGE3B0_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B0_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "verdict": "3B0_HOLD",
            "reason": "MISSING_ARMS",
            "missing_arms": missing,
            "gates": {"G3B0-L": False, "G3B0-NEG": False, "G3B0-C": False},
        }

    # 1) G3B0-L (7/7)
    l_per_arm = {
        aid: _verify_arm_spec_and_ledger(arms_map.get(aid), spec_by_id[aid], require_tcoh_20=False)
        for aid in req_ids
    }
    g3b0_l_ok = all(v["pass"] for v in l_per_arm.values())

    # 2) G3B0-NEG (36c s202 & 36c s101)
    neg_details: dict[str, Any] = {}
    g3b0_neg_ok = True
    for aid in ("S3B0_C36_MU50_DT36_S202", "S3B0_C36_MU50_DT36_S101"):
        r = _safe_dict(arms_map.get(aid))
        na = _safe_exact_int(r.get("n_attached"))
        ns = _safe_exact_int(r.get("n_separated"))
        ne = _safe_exact_int(r.get("n_domain_exit"))
        bar_eps = _safe_finite_float(_safe_dict(r.get("bar_theta_react_total_deg")).get("eps"))
        tail_jns = r.get("per_disk_tail_am_jn_max")
        jn_zero_ok = (
            isinstance(tail_jns, list)
            and len(tail_jns) == 7
            and all(_safe_finite_float(v) == 0.0 for v in tail_jns)
        )
        ok_a = bool(
            na == 0
            and ns is not None and ne is not None and (ns + ne == 7)
            and bar_eps == 0.0
            and jn_zero_ok
        )
        neg_details[aid] = {
            "pass": ok_a,
            "n_attached": na,
            "n_separated": ns,
            "n_domain_exit": ne,
            "bar_theta_react_total_eps_deg": bar_eps,
            "all_disk_tail_am_jn_zero": jn_zero_ok,
        }
        g3b0_neg_ok = g3b0_neg_ok and ok_a

    # 3) G3B0-C (I_pinch, P_bar_W, P_dwell: 36c dt pair, 24c dt pair, 18->24->36c GC-1; closed <=0.05 IM-04)
    metrics = ("I_pinch", "P_bar_W", "P_dwell")
    dt36_res: dict[str, Any] = {}
    dt24_res: dict[str, Any] = {}
    grid_res: dict[str, Any] = {}
    g3b0_c_ok = True

    def _rel_dt_pair(v_base: Any, v_fine: Any) -> dict[str, Any]:
        fb = _safe_finite_float(v_base)
        ff = _safe_finite_float(v_fine)
        if fb is None or ff is None or abs(ff) <= 0.0:
            return {"pass": False, "base": fb, "fine": ff, "rel_diff": None}
        rel = abs(ff - fb) / abs(ff)
        return {"pass": bool(rel <= 0.05 + BOUNDARY_EPS), "base": fb, "fine": ff, "rel_diff": rel}

    for m in metrics:
        r36 = _rel_dt_pair(
            _safe_dict(arms_map.get("S3B0_C36_MU50_DT36_S202")).get(m),
            _safe_dict(arms_map.get("S3B0_C36_MU50_DT36H_S202")).get(m),
        )
        r24 = _rel_dt_pair(
            _safe_dict(arms_map.get("S3B0_C24_MU50_DT24_S202")).get(m),
            _safe_dict(arms_map.get("S3B0_C24_MU50_DT24H_S202")).get(m),
        )
        v18 = _safe_finite_float(_safe_dict(arms_map.get("S3B0_C18_MU50_DT36_S202")).get(m))
        v24 = _safe_finite_float(_safe_dict(arms_map.get("S3B0_C24_MU50_DT36_S202")).get(m))
        v36 = _safe_finite_float(_safe_dict(arms_map.get("S3B0_C36_MU50_DT36_S202")).get(m))
        if v18 is None or v24 is None or v36 is None:
            rg = {"pass": False, "reason": "MISSING_OR_NONFINITE"}
        else:
            rg = _sanitize_json(cm.evaluate_gc_ladder_posthoc(v18, v24, v36, sat=cm.GC_SAT_INTEGRAL_POSTHOC, ladder="grid"))
        dt36_res[m] = r36
        dt24_res[m] = r24
        grid_res[m] = rg
        g3b0_c_ok = g3b0_c_ok and bool(r36["pass"] and r24["pass"] and rg.get("pass"))

    # Record & validate C3-09 W/2, W, 2W sensitivity & L_c ratio for all 7 arms (IM-04)
    c309_sens = {}
    c309_windows_complete = True
    for aid in req_ids:
        r = _safe_dict(arms_map.get(aid))
        p_half = _safe_finite_float(r.get("P_bar_W_half"))
        p_w = _safe_finite_float(r.get("P_bar_W"))
        p_dbl = _safe_finite_float(r.get("P_bar_W_double"))
        lc_jn = _safe_finite_float(r.get("L_c_jn_total"))
        lc_th = _safe_finite_float(r.get("L_c_theta_total"))
        win_ok = (p_half is not None) and (p_w is not None) and (p_dbl is not None)
        if not win_ok:
            c309_windows_complete = False
        c309_sens[aid] = {
            "windows_complete": win_ok,
            "P_bar_W_half": p_half,
            "P_bar_W": p_w,
            "P_bar_W_double": p_dbl,
            "L_c_jn_total": lc_jn,
            "L_c_theta_total": lc_th,
            "L_c_theta_over_L_c_jn": (lc_th / lc_jn) if (lc_th is not None and lc_jn is not None and lc_jn > 0.0) else None,
        }
    g3b0_c_ok = g3b0_c_ok and c309_windows_complete

    gates = {
        "G3B0-L": g3b0_l_ok,
        "G3B0-NEG": g3b0_neg_ok,
        "G3B0-C": g3b0_c_ok,
    }
    verdict = "3B0_PASS" if all(gates.values()) else "3B0_HOLD"
    return _sanitize_json({
        "registration": STAGE3B0_REGISTRATION,
        "label": LABEL,
        "study_scope": STAGE3B0_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "verdict": verdict,
        "gates": gates,
        "details": {
            "G3B0-L": l_per_arm,
            "G3B0-NEG": neg_details,
            "G3B0-C": {
                "dt36_pair": dt36_res,
                "dt24_pair": dt24_res,
                "grid_18_24_36": grid_res,
                "c309_windows_complete": c309_windows_complete,
                "c309_sensitivity_and_lc": c309_sens,
            },
        },
    })


def verify_stage3b0_summary_consistency(summary: Any, recomputed: Any) -> dict[str, Any]:
    """IM-05 strict summary validator for verified_complete bundle export (blocks contradictory flags/gates)."""
    errs: list[str] = []
    if not isinstance(summary, dict):
        return {"pass": False, "errors": ["summary_not_dict"]}
    if not isinstance(recomputed, dict):
        return {"pass": False, "errors": ["recomputed_not_dict"]}

    if summary.get("registration") != STAGE3B0_REGISTRATION or summary.get("registration") != recomputed.get("registration"):
        errs.append("registration_mismatch")
    if summary.get("label") != LABEL or summary.get("label") != recomputed.get("label"):
        errs.append("label_mismatch")
    if summary.get("study_scope") != STAGE3B0_STUDY_SCOPE or summary.get("study_scope") != recomputed.get("study_scope"):
        errs.append("study_scope_mismatch")
    if summary.get("design_decision_note") != DESIGN_DECISION_NOTE or summary.get("design_decision_note") != recomputed.get("design_decision_note"):
        errs.append("design_decision_note_mismatch")

    for fk in ("physics_result", "stage3_go", "three_dimensional_go"):
        if summary.get(fk) is not False:
            errs.append(f"scope_flag_{fk}_not_false")
        if recomputed.get(fk) is not False:
            errs.append(f"recomputed_flag_{fk}_not_false")

    sv = summary.get("verdict")
    rv = recomputed.get("verdict")
    if (not isinstance(sv, str)) or (sv not in ("3B0_PASS", "3B0_HOLD")) or (sv != rv):
        errs.append("verdict_mismatch")

    req_gates = {"G3B0-L", "G3B0-NEG", "G3B0-C"}
    sg = summary.get("gates")
    rg = recomputed.get("gates")
    if (not isinstance(sg, dict)) or (set(sg.keys()) != req_gates):
        errs.append("summary_gates_invalid")
    elif (not isinstance(rg, dict)) or (set(rg.keys()) != req_gates):
        errs.append("recomputed_gates_invalid")
    else:
        for gk in sorted(req_gates):
            if type(sg[gk]) is not bool:
                errs.append(f"summary_gate_{gk}_not_bool")
            elif type(rg[gk]) is not bool or sg[gk] is not rg[gk]:
                errs.append(f"gate_{gk}_mismatch")
        if rg.get("G3B0-L") is not True:
            errs.append("recomputed_G3B0_L_not_true")
        if isinstance(sv, str) and all(type(sg[k]) is bool for k in req_gates):
            if (sv == "3B0_PASS") != all(sg.values()):
                errs.append("verdict_contradicts_gates")

    if "arm_statuses" in summary:
        ast = summary.get("arm_statuses")
        req_ids = {sp["arm_id"] for sp in build_stage3b0_specs()}
        if (not isinstance(ast, dict)) or (set(ast.keys()) != req_ids):
            errs.append("arm_statuses_keys_mismatch")
        else:
            for aid in sorted(req_ids):
                st_v = ast.get(aid)
                if (not isinstance(st_v, str)) or (st_v not in VALID_3B_COMPLETE_STATUSES):
                    errs.append(f"arm_status_{aid}_invalid")

    return {"pass": bool(not errs), "errors": errs, "verdict": rv if not errs else None}


def evaluate_stage3b1_suite(
    arm_results: dict[str, dict[str, Any]],
    base_3b0_results: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Fail-closed Stage 3B-1 evaluator (§3-2 & IM-06): G3B0-PREREQ, G3B1-LEDGER, G3B1-SIGMA, G3B1-DT36, G3B1-MONO."""
    specs = build_stage3b1_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_ids = [sp["arm_id"] for sp in specs]
    arms_map = arm_results if isinstance(arm_results, dict) else {}
    base_map = base_3b0_results if isinstance(base_3b0_results, dict) else {}

    # IM-06: Always enforce full Stage 3B-0 suite verdict == 3B0_PASS as prerequisite gate
    ev_3b0 = evaluate_stage3b0_suite(base_map)
    g3b0_prereq_ok = bool(ev_3b0.get("verdict") == "3B0_PASS")

    missing_3b1 = [aid for aid in req_ids if aid not in arms_map]
    w0_id = "S3B0_C36_MU50_DT36_S202"
    missing_3b0 = [] if w0_id in base_map else [w0_id]
    if missing_3b1 or missing_3b0:
        return _sanitize_json({
            "registration": STAGE3B1_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B1_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "verdict": "3B1_HOLD",
            "reason": "MISSING_ARMS",
            "missing_3b1_arms": missing_3b1,
            "missing_3b0_arms": missing_3b0,
            "gates": {
                "G3B0-PREREQ": g3b0_prereq_ok,
                "G3B1-LEDGER": False,
                "G3B1-SIGMA": False,
                "G3B1-DT36": False,
                "G3B1-MONO": False,
            },
            "details": {"G3B0-PREREQ": {"verdict": ev_3b0.get("verdict"), "gates": ev_3b0.get("gates")}},
        })

    # 1) G3B1-LEDGER (9/9)
    l_per_arm = {
        aid: _verify_arm_spec_and_ledger(arms_map.get(aid), spec_by_id[aid], require_tcoh_20=True)
        for aid in req_ids
    }
    g_ledger_ok = all(v["pass"] for v in l_per_arm.values())

    # 2) G3B1-SIGMA (W1e3 & W3e3: n_attached match + |Delta bar_theta(eps)| <= 3.0 deg + verified sigma_c)
    sigma_details: dict[str, Any] = {}
    g_sigma_ok = True
    for tag in ("W1e3", "W3e3"):
        id05 = f"S3B1_C36_MU50_{tag}_SC05_S202"
        id10 = f"S3B1_C36_MU50_{tag}_SC10_S202"
        r05, r10 = _safe_dict(arms_map.get(id05)), _safe_dict(arms_map.get(id10))
        sc05 = _safe_finite_float(r05.get("sigma_c"))
        sc10 = _safe_finite_float(r10.get("sigma_c"))
        sc_ok = (
            sc05 is not None and abs(sc05 - spec_by_id[id05]["sigma_c"]) <= 1e-12
            and sc10 is not None and abs(sc10 - spec_by_id[id10]["sigma_c"]) <= 1e-12
        )
        na05 = _safe_exact_int(r05.get("n_attached"))
        na10 = _safe_exact_int(r10.get("n_attached"))
        t05 = _safe_finite_float(_safe_dict(r05.get("bar_theta_react_total_deg")).get("eps"))
        t10 = _safe_finite_float(_safe_dict(r10.get("bar_theta_react_total_deg")).get("eps"))
        dth = abs(t10 - t05) if (t05 is not None and t10 is not None) else None
        ok_p = bool(sc_ok and na05 is not None and na10 is not None and (na05 == na10) and dth is not None and dth <= 3.0 + BOUNDARY_EPS)
        sigma_details[tag] = {
            "pass": ok_p,
            "sigma_c_verified": sc_ok,
            "n_attached_sc05": na05,
            "n_attached_sc10": na10,
            "delta_bar_theta_eps_deg": dth,
        }
        g_sigma_ok = g_sigma_ok and ok_p

    # 3) G3B1-DT36 (W3e3 base vs DT2)
    r_b = _safe_dict(arms_map.get("S3B1_C36_MU50_W3e3_SC05_S202"))
    r_d = _safe_dict(arms_map.get("S3B1_C36_MU50_W3e3_SC05_S202_DT2"))
    na_b = _safe_exact_int(r_b.get("n_attached"))
    na_d = _safe_exact_int(r_d.get("n_attached"))
    th_b = _safe_finite_float(_safe_dict(r_b.get("bar_theta_react_total_deg")).get("eps"))
    th_d = _safe_finite_float(_safe_dict(r_d.get("bar_theta_react_total_deg")).get("eps"))
    gap_b = _safe_finite_float(_safe_dict(r_b.get("theta_gap_total_deg")).get("eps"))
    gap_d = _safe_finite_float(_safe_dict(r_d.get("theta_gap_total_deg")).get("eps"))
    dth_dt = abs(th_d - th_b) if (th_b is not None and th_d is not None) else None
    g_dt36_ok = bool(na_b is not None and na_d is not None and (na_b == na_d) and dth_dt is not None and dth_dt <= 3.0 + BOUNDARY_EPS)

    # 4) G3B1-MONO (6 ascending points: W0 from 3B-0 + W3e4..W3e2; bar_theta -1.0 deg tol on 3 widths + n_attached non-dec + transition)
    sweep_6 = [
        (w0_id, 0.0, _safe_dict(base_map.get(w0_id))),
        ("S3B1_C36_MU50_W3e4_SC05_S202", 3e-4, _safe_dict(arms_map.get("S3B1_C36_MU50_W3e4_SC05_S202"))),
        ("S3B1_C36_MU50_W1e3_SC05_S202", 1e-3, _safe_dict(arms_map.get("S3B1_C36_MU50_W1e3_SC05_S202"))),
        ("S3B1_C36_MU50_W3e3_SC05_S202", 3e-3, _safe_dict(arms_map.get("S3B1_C36_MU50_W3e3_SC05_S202"))),
        ("S3B1_C36_MU50_W1e2_SC05_S202", 1e-2, _safe_dict(arms_map.get("S3B1_C36_MU50_W1e2_SC05_S202"))),
        ("S3B1_C36_MU50_W3e2_SC05_S202", 3e-2, _safe_dict(arms_map.get("S3B1_C36_MU50_W3e2_SC05_S202"))),
    ]
    n_atts = [_safe_exact_int(rec.get("n_attached")) for _, _, rec in sweep_6]
    att_valid = all(v is not None and 0 <= v <= 7 for v in n_atts)
    att_nondec = att_valid and all(int(n_atts[i + 1]) >= int(n_atts[i]) for i in range(len(n_atts) - 1))  # type: ignore[arg-type]
    transition_obs = att_valid and (n_atts[0] == 0) and (int(n_atts[-1]) >= 1)  # type: ignore[arg-type]

    mono_widths: dict[str, bool] = {}
    min_delta_by_width: dict[str, float | None] = {}
    for wk in ("eps_half", "eps", "eps_double"):
        vals = [_safe_finite_float(_safe_dict(rec.get("bar_theta_react_total_deg")).get(wk)) for _, _, rec in sweep_6]
        if any(v is None for v in vals):
            mono_widths[wk] = False
            min_delta_by_width[wk] = None
        else:
            fvals = [float(v) for v in vals if v is not None]
            deltas = [fvals[i + 1] - fvals[i] for i in range(len(fvals) - 1)]
            mono_widths[wk] = all(d >= -1.0 - BOUNDARY_EPS for d in deltas)
            min_delta_by_width[wk] = min(deltas)
    g_mono_ok = bool(att_nondec and transition_obs and all(mono_widths.values()))

    # Dual Lambda table & conditional 3B-1b trigger
    lambda_dual: dict[str, Any] = {}
    for aid, rec in [(w0_id, _safe_dict(base_map.get(w0_id)))] + [(a, _safe_dict(arms_map.get(a))) for a in req_ids]:
        w_ad_a = _safe_finite_float(rec.get("w_ad"))
        e_rel = _safe_finite_float(rec.get("e_tot_release_start_cluster"))
        ke_rel = _safe_finite_float(rec.get("ke_release_start_cluster"))
        lc_jn = _safe_finite_float(rec.get("L_c_jn_total"))
        lc_th = _safe_finite_float(rec.get("L_c_theta_total"))
        lambda_dual[aid] = {
            "n_attached": _safe_exact_int(rec.get("n_attached")),
            "n_separated": _safe_exact_int(rec.get("n_separated")),
            "n_domain_exit": _safe_exact_int(rec.get("n_domain_exit")),
            "Lambda_jn": (w_ad_a * lc_jn / e_rel) if (w_ad_a is not None and lc_jn is not None and e_rel is not None and e_rel > 0.0) else None,
            "Lambda_theta": (w_ad_a * lc_th / e_rel) if (w_ad_a is not None and lc_th is not None and e_rel is not None and e_rel > 0.0) else None,
            "L_c_theta_over_L_c_jn": (lc_th / lc_jn) if (lc_th is not None and lc_jn is not None and lc_jn > 0.0) else None,
            "ke_over_e_tot_release_start": (ke_rel / e_rel) if (ke_rel is not None and e_rel is not None and e_rel > 0.0) else None,
            "bar_theta_react_total_deg": rec.get("bar_theta_react_total_deg"),
        }

    w3e4_att = _safe_exact_int(_safe_dict(arms_map.get("S3B1_C36_MU50_W3e4_SC05_S202")).get("n_attached"))
    cond_w1e4_triggered = bool(w3e4_att is not None and w3e4_att > 0)

    gates = {
        "G3B0-PREREQ": g3b0_prereq_ok,
        "G3B1-LEDGER": g_ledger_ok,
        "G3B1-SIGMA": g_sigma_ok,
        "G3B1-DT36": g_dt36_ok,
        "G3B1-MONO": g_mono_ok,
    }
    verdict = "3B1_PASS" if all(gates.values()) else "3B1_HOLD"
    return _sanitize_json({
        "registration": STAGE3B1_REGISTRATION,
        "label": LABEL,
        "study_scope": STAGE3B1_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "verdict": verdict,
        "cond_3b1b_w1e4_triggered": cond_w1e4_triggered,
        "gates": gates,
        "details": {
            "G3B0-PREREQ": {
                "verdict": ev_3b0.get("verdict"),
                "gates": ev_3b0.get("gates"),
            },
            "G3B1-LEDGER": l_per_arm,
            "G3B1-SIGMA": sigma_details,
            "G3B1-DT36": {
                "n_attached_base": na_b,
                "n_attached_dt2": na_d,
                "bar_theta_base_eps_deg": th_b,
                "bar_theta_dt2_eps_deg": th_d,
                "delta_bar_theta_eps_deg": dth_dt,
                "delta_theta_gap_eps_deg": abs(gap_d - gap_b) if (gap_b is not None and gap_d is not None) else None,
                "cum_D_coh_base": _safe_finite_float(_safe_dict(r_b.get("adhesion")).get("cum_D_coh")),
                "cum_D_coh_dt2": _safe_finite_float(_safe_dict(r_d.get("adhesion")).get("cum_D_coh")),
            },
            "G3B1-MONO": {
                "n_attached_sweep": {aid: _safe_exact_int(rec.get("n_attached")) for aid, _, rec in sweep_6},
                "n_attached_nondecreasing": att_nondec,
                "transition_observed": transition_obs,
                "monotonic_by_width": mono_widths,
                "min_step_delta_by_width_deg": min_delta_by_width,
            },
            "lambda_dual": lambda_dual,
        },
    })


# ---------------------------------------------------------------------------
# 5. Two-Stage Non-Contact + Contact-Active Dry Timing Benchmark (Codex V2-B02 & IM-05)
# ---------------------------------------------------------------------------

def run_stage3b_dry_timing(
    engine: Any,
    *,
    n_noncontact: int = 30,
    n_contact_12c: int = 60,
    n_contact_36c: int = 30,
) -> dict[str, Any]:
    """Two-stage pre-launch timing benchmark (V2-B02 & IM-05): fail-closed validation on all 4 probes."""
    dt36 = cm.dt_cfl(36)
    dt12 = cm.dt_cfl(12)

    # 1) 36c non-contact 30 steps
    sp36_nc = {
        "arm_id": "DRY_36C_NONCONTACT",
        "cells": 36, "seed": 202, "mu": 0.5, "w_star": 0.0, "w_ad": 0.0,
        "sigma_c": cm.SIGMA_C_DEFAULT, "contact_mode": "legacy_node",
        "dt_nominal": dt36, "limit_s": 600.0,
    }
    r36_nc = run_stage3b_cluster_arm(engine, sp36_nc, n_steps_override=int(n_noncontact))

    # 2) 12c fast contact-active benchmark
    sp12_c = {
        "arm_id": "DRY_12C_CONTACT",
        "cells": 12, "seed": 202, "mu": 0.5, "w_star": 0.0, "w_ad": 0.0,
        "sigma_c": cm.SIGMA_C_DEFAULT, "contact_mode": "legacy_node",
        "dt_nominal": dt12, "limit_s": 600.0,
    }
    r12_nc = run_stage3b_cluster_arm(engine, sp12_c, n_steps_override=30)
    n_12ct = int(n_contact_12c) + 120
    r12_ct = run_stage3b_cluster_arm(
        engine, sp12_c,
        custom_phases=[("PINCH", n_12ct, dt12, 0.0, -cm.V_B * 10.0)],
    )

    # 3) 36c contact-active probe
    geom36 = build_stage3b_cluster_geometry(seed=202, cells=36)
    sp36_ct = dict(sp36_nc, arm_id="DRY_36C_CONTACT")
    r36_ct = run_stage3b_cluster_arm(
        engine, sp36_ct,
        custom_phases=[("PINCH", int(n_contact_36c), dt36, 0.0, -cm.V_B)],
        y_blade0_override=float(geom36["y_top0"]),
    )

    # IM-05: Fail-closed probe validation (status, exact steps_done, positive timing, active contact on contact probes)
    probe_errors: list[str] = []
    probes = (
        ("r36_nc", r36_nc, int(n_noncontact), False),
        ("r12_nc", r12_nc, 30, False),
        ("r12_ct", r12_ct, n_12ct, True),
        ("r36_ct", r36_ct, int(n_contact_36c), True),
    )
    for tag, rec, want_steps, need_contact in probes:
        if not isinstance(rec, dict):
            probe_errors.append(f"{tag}:not_dict")
            continue
        if rec.get("status") != "COMPLETE":
            probe_errors.append(f"{tag}:status={rec.get('status')}")
        st_done = _safe_exact_int(rec.get("steps_done"))
        if st_done is None or st_done != want_steps:
            probe_errors.append(f"{tag}:steps_done={rec.get('steps_done')}!={want_steps}")
        el_s = _safe_finite_float(rec.get("elapsed_s"))
        ms_s = _safe_finite_float(rec.get("ms_per_step"))
        if el_s is None or el_s <= 0.0 or ms_s is None or ms_s <= 0.0:
            probe_errors.append(f"{tag}:invalid_timing")
        if need_contact:
            ip = _safe_finite_float(rec.get("I_pinch"))
            if ip is None or ip <= 0.0:
                probe_errors.append(f"{tag}:no_contact_I_pinch={rec.get('I_pinch')}")

    if probe_errors:
        return _sanitize_json({
            "status": "DRY_BENCH_FAIL",
            "fits_36h_budget": False,
            "probe_errors": probe_errors,
            "n_noncontact_36c": int(n_noncontact),
        })

    ms_36_nc = float(r36_nc["ms_per_step"])
    ms_36_ct = float(r36_ct["ms_per_step"])
    ms_12_nc = float(r12_nc["ms_per_step"])
    ms_12_ct = float(r12_ct["ms_per_step"])
    ratio_12c = ms_12_ct / max(ms_12_nc, 1e-9)
    est_ms_36c = max(ms_36_ct, ms_36_nc * max(1.0, ratio_12c))
    est_h_36c_1x = (est_ms_36c * 1e-3 * 34656.0) / 3600.0
    est_h_36c_dt2 = (est_ms_36c * 1e-3 * 69310.0) / 3600.0
    return _sanitize_json({
        "status": "DRY_BENCH_OK",
        "probe_errors": [],
        "n_noncontact_36c": int(n_noncontact),
        "ms_per_step_36c_noncontact": ms_36_nc,
        "ms_per_step_36c_contact_probe": ms_36_ct,
        "ms_per_step_12c_noncontact": ms_12_nc,
        "ms_per_step_12c_contact": ms_12_ct,
        "contact_over_noncontact_ratio_12c": ratio_12c,
        "conservative_ms_per_step_36c": est_ms_36c,
        "est_hours_36c_1x_34656": round(est_h_36c_1x, 2),
        "est_hours_36c_dt2_69310": round(est_h_36c_dt2, 2),
        "fits_36h_budget": bool(est_h_36c_dt2 < 36.0),
    })


# ---------------------------------------------------------------------------
# 6. Parallel Worker Runner, Provenance, and CLI
# ---------------------------------------------------------------------------

def collect_stage3b_provenance(root: Path = REPO, *, allow_no_git: bool = False) -> dict[str, Any]:
    prov = cm.collect_provenance(root, allow_no_git=allow_no_git)
    prov["stage3b_code_hashes"] = {
        rel: hashlib.sha256((root / rel).read_bytes()).hexdigest()
        for rel in STAGE3B_CODE_FILES_TO_HASH
        if (root / rel).is_file()
    }
    return prov


def _run_one_3b_worker(task: tuple[dict[str, Any], str]) -> tuple[str, dict[str, Any]]:
    spec, out_root_s = task
    for k in cm.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    out_root = Path(out_root_s)
    aid = str(spec["arm_id"])
    arm_dir = out_root / aid
    rec_path = arm_dir / "arm_receipt.json"

    # Strict verified cache skip (matches cells, seed, mu, w_ad, sigma_c, dt_eff, n_sub, contact_mode)
    if rec_path.is_file():
        try:
            cached = json.loads(rec_path.read_text(encoding="utf-8"))
            chk = _verify_arm_spec_and_ledger(cached, spec, require_tcoh_20=(float(spec["w_ad"]) > 0.0))
            if cached.get("arm_id") == aid and chk["pass"]:
                print(f"[SKIP-VERIFIED] {aid} status={cached['status']}", flush=True)
                return aid, cached
        except Exception:
            pass

    eng = cm.load_engine(REPO)
    print(f"[START] {aid} (c={spec['cells']} seed={spec['seed']} W*={spec['w_star']} n_sub={spec['n_sub']})", flush=True)
    res = run_stage3b_cluster_arm(eng, spec)
    arm_dir.mkdir(parents=True, exist_ok=True)
    tmp_p = arm_dir / f".arm_receipt.{os.getpid()}.tmp"
    tmp_p.write_text(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp_p.replace(rec_path)
    print(
        f"[DONE] {aid} status={res['status']} steps={res['steps_done']} wall={res['elapsed_s']:.1f}s "
        f"att={res['n_attached']}/7 exit={res['n_domain_exit']}/7",
        flush=True,
    )
    return aid, res


def _load_arm_receipts(root: Path, prefix: str) -> dict[str, Any]:
    out: dict[str, Any] = {}
    if not root.is_dir():
        return out
    for p in sorted(root.glob(f"{prefix}*/arm_receipt.json")):
        try:
            out[p.parent.name] = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            out[p.parent.name] = None
    return out


def _safe_arm_statuses(receipts: dict[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for aid in sorted(receipts):
        rec = receipts[aid]
        if isinstance(rec, dict):
            st_v = rec.get("status")
            out[aid] = st_v if isinstance(st_v, str) else f"INVALID_STATUS_{type(st_v).__name__}"
        else:
            out[aid] = "INVALID_RECEIPT"
    return out


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    tmp_p = path.parent / f".{path.name}.{os.getpid()}.tmp"
    tmp_p.write_text(json.dumps(_sanitize_json(payload), indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp_p.replace(path)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coating 2D MPM Stage 3B v2.3 (7-disk cluster 3B-0 / 3B-1)")
    ap.add_argument("--check-3b0", action="store_true", help="Dry spec/geometry/pin check for 3B-0 (0 MPM steps)")
    ap.add_argument("--check-3b1", action="store_true", help="Dry spec/pin check for 3B-1 (0 MPM steps)")
    ap.add_argument("--dry-bench", action="store_true", help="Run 2-stage non-contact + contact-active dry timing benchmark")
    ap.add_argument("--run-3b0", action="store_true", help="Run Stage 3B-0 7-arm W_ad=0 baseline")
    ap.add_argument("--run-3b1", action="store_true", help="Run Stage 3B-1 9-arm W* sweep")
    ap.add_argument("--evaluate-only", action="store_true", help="Evaluate existing receipts in --out without running MPM")
    ap.add_argument("--out", type=Path, default=None, help="Output directory")
    ap.add_argument("--base-3b0-dir", type=Path, default=None, help="Sealed 3B-0 receipt dir (for 3B-1 evaluation)")
    ap.add_argument("--workers", type=int, default=7, help="Parallel worker count (default 7)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_ARM_LIMIT_S, help="Per-arm wall timeout (s)")
    ap.add_argument("--allow-no-git", action="store_true", help="Allow running from unpacked code tarball without .git")
    args = ap.parse_args(argv)

    got_3a = hashlib.sha256((REPO / "scripts/coating_mpm_stage3a.py").read_bytes()).hexdigest()
    if got_3a != LOCKED_STAGE3A_SHA256:
        # IM-03: never leave a stale PASS summary on disk if lock verification fails during --run-3b0 / --run-3b1
        if (args.run_3b0 or args.run_3b1) and args.out is not None:
            args.out.mkdir(parents=True, exist_ok=True)
            if args.run_3b0:
                _atomic_write_json(args.out / "stage3b0_summary.json", {
                    "registration": STAGE3B0_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B0_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "verdict": "3B0_HOLD",
                    "reason": "LOCKED_STAGE3A_SHA256_MISMATCH",
                    "gates": {"G3B0-L": False, "G3B0-NEG": False, "G3B0-C": False},
                    "wall_s": 0.0,
                })
            if args.run_3b1:
                _atomic_write_json(args.out / "stage3b1_summary.json", {
                    "registration": STAGE3B1_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B1_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "verdict": "3B1_HOLD",
                    "reason": "LOCKED_STAGE3A_SHA256_MISMATCH",
                    "gates": {"G3B0-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
                    "wall_s": 0.0,
                })
            print(
                f"STOP locked coating_mpm_stage3a.py sha256 mismatch: {got_3a} != {LOCKED_STAGE3A_SHA256}",
                file=sys.stderr,
            )
            return 2
        raise RuntimeError(f"Locked coating_mpm_stage3a.py sha256 mismatch: {got_3a} != {LOCKED_STAGE3A_SHA256}")

    if args.check_3b0:
        specs0 = build_stage3b0_specs(limit_s=args.limit_s)
        halo_ok = True
        for sd in (202, 101):
            for c in (18, 24, 36):
                gm = build_stage3b_cluster_geometry(seed=sd, cells=c)
                if gm["n_am_halo_t0"] != 0 or gm["n_blade_halo_t0"] != 0 or gm["phi_b_end"] != 0.0:
                    halo_ok = False
        chk = {
            "status": "CHECK_3B0_OK" if halo_ok else "CHECK_3B0_FAIL",
            "registration": STAGE3B0_REGISTRATION,
            "n_arms": len(specs0),
            "arm_ids": [sp["arm_id"] for sp in specs0],
            "planned_steps": {sp["arm_id"]: sp["planned_steps"] for sp in specs0},
            "contact_mode": "legacy_node",
            "zero_t0_halo_all": halo_ok,
            "locked_stage3a_sha256_ok": True,
        }
        print(json.dumps(chk, indent=2))
        return 0 if halo_ok else 2

    if args.check_3b1:
        specs1 = build_stage3b1_specs(limit_s=args.limit_s)
        chk = {
            "status": "CHECK_3B1_OK",
            "registration": STAGE3B1_REGISTRATION,
            "n_arms": len(specs1),
            "max_n_sub": max(sp["n_sub"] for sp in specs1),
            "min_T_coh_over_dt_eff": min(sp["T_coh_over_dt_eff"] for sp in specs1),
            "contact_mode": "legacy_node",
            "locked_stage3a_sha256_ok": True,
        }
        print(json.dumps(chk, indent=2))
        return 0

    if args.dry_bench:
        eng = cm.load_engine(REPO)
        res_dry = run_stage3b_dry_timing(eng)
        print(json.dumps(res_dry, indent=2))
        return 0 if res_dry.get("status") == "DRY_BENCH_OK" else 2

    if not (args.run_3b0 or args.run_3b1):
        raise SystemExit("ERROR: pass one of --check-3b0, --check-3b1, --dry-bench, --run-3b0, --run-3b1")
    if args.out is None:
        raise SystemExit("ERROR: --out is required for --run-3b0 / --run-3b1")

    args.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()

    if args.run_3b0:
        out_s = args.out / "stage3b0_summary.json"
        try:
            specs = build_stage3b0_specs(limit_s=args.limit_s)
            if args.evaluate_only:
                receipts = _load_arm_receipts(args.out, "S3B0_")
            else:
                tasks = [(sp, str(args.out)) for sp in specs]
                receipts = {}
                w = max(1, min(int(args.workers), len(tasks)))
                if w == 1:
                    for t in tasks:
                        aid, rec = _run_one_3b_worker(t)
                        receipts[aid] = rec
                else:
                    with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
                        for aid, rec in ex.map(_run_one_3b_worker, tasks):
                            receipts[aid] = rec
            summary = evaluate_stage3b0_suite(receipts)
            summary["wall_s"] = round(time.perf_counter() - t0, 2)
            summary["provenance"] = collect_stage3b_provenance(REPO, allow_no_git=args.allow_no_git)
            summary["arm_statuses"] = _safe_arm_statuses(receipts)
            _atomic_write_json(out_s, summary)
            print(f"STAGE3B0_DONE verdict={summary['verdict']} wall_s={summary['wall_s']}", flush=True)
            return 0
        except Exception as exc:
            # IM-03: never leave a stale PASS summary on disk after an unexpected evaluation exception
            hold_s = {
                "registration": STAGE3B0_REGISTRATION,
                "label": LABEL,
                "study_scope": STAGE3B0_STUDY_SCOPE,
                "physics_result": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "design_decision_note": DESIGN_DECISION_NOTE,
                "verdict": "3B0_HOLD",
                "reason": f"EVALUATION_EXCEPTION:{type(exc).__name__}",
                "gates": {"G3B0-L": False, "G3B0-NEG": False, "G3B0-C": False},
                "wall_s": round(time.perf_counter() - t0, 2),
            }
            _atomic_write_json(out_s, hold_s)
            print(f"STAGE3B0_DONE verdict=3B0_HOLD reason={hold_s['reason']}", flush=True)
            return 2

    # --run-3b1 (IM-06 & IM-03: require verified 3B0_PASS inside try/except so any prereq exception overwrites stale PASS)
    out_s = args.out / "stage3b1_summary.json"
    try:
        base_3b0 = _load_arm_receipts(args.base_3b0_dir, "S3B0_") if args.base_3b0_dir else {}
        if not args.evaluate_only:
            ev_pre_3b0 = evaluate_stage3b0_suite(base_3b0)
            if ev_pre_3b0.get("verdict") != "3B0_PASS":
                hold_pre = {
                    "registration": STAGE3B1_REGISTRATION,
                    "label": LABEL,
                    "study_scope": STAGE3B1_STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "design_decision_note": DESIGN_DECISION_NOTE,
                    "verdict": "3B1_HOLD",
                    "reason": "PREREQ_3B0_HOLD",
                    "gates": {"G3B0-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
                    "prereq_3b0_verdict": ev_pre_3b0.get("verdict"),
                    "prereq_3b0_gates": ev_pre_3b0.get("gates"),
                    "wall_s": round(time.perf_counter() - t0, 2),
                }
                _atomic_write_json(out_s, hold_pre)
                print(
                    f"STOP Stage 3B-1 launch refused: prerequisite Stage 3B-0 verdict={ev_pre_3b0.get('verdict')} "
                    f"(gates={ev_pre_3b0.get('gates')}; pass --base-3b0-dir with verified 3B0_PASS receipts)",
                    file=sys.stderr,
                )
                return 2
        specs = build_stage3b1_specs(limit_s=args.limit_s)
        if args.evaluate_only:
            receipts = _load_arm_receipts(args.out, "S3B1_")
        else:
            tasks = [(sp, str(args.out)) for sp in specs]
            receipts = {}
            w = max(1, min(int(args.workers), len(tasks)))
            if w == 1:
                for t in tasks:
                    aid, rec = _run_one_3b_worker(t)
                    receipts[aid] = rec
            else:
                with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
                    for aid, rec in ex.map(_run_one_3b_worker, tasks):
                        receipts[aid] = rec
        summary = evaluate_stage3b1_suite(receipts, base_3b0)
        summary["wall_s"] = round(time.perf_counter() - t0, 2)
        summary["provenance"] = collect_stage3b_provenance(REPO, allow_no_git=args.allow_no_git)
        summary["arm_statuses"] = _safe_arm_statuses(receipts)
        _atomic_write_json(out_s, summary)
        print(f"STAGE3B1_DONE verdict={summary['verdict']} wall_s={summary['wall_s']}", flush=True)
        return 0
    except Exception as exc:
        hold_s = {
            "registration": STAGE3B1_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3B1_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "design_decision_note": DESIGN_DECISION_NOTE,
            "verdict": "3B1_HOLD",
            "reason": f"EVALUATION_EXCEPTION:{type(exc).__name__}",
            "gates": {"G3B0-PREREQ": False, "G3B1-LEDGER": False, "G3B1-SIGMA": False, "G3B1-DT36": False, "G3B1-MONO": False},
            "wall_s": round(time.perf_counter() - t0, 2),
        }
        _atomic_write_json(out_s, hold_s)
        print(f"STAGE3B1_DONE verdict=3B1_HOLD reason={hold_s['reason']}", flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
