#!/usr/bin/env python3
"""Coating 2D MPM Stage 3A-0 (r3) — Single SE Disk W_ad=0 Baseline Module & 40-Run Runner.

Preregistration: docs/reviews/coating_stage3a0_prereg_draft_20261206.md (r3)
Independent review: docs/reviews/agy_review_coating_stage3a0_r3_recheck_20261207.md (GO narrow scope)
  - Incorporates COAT3A0-R3-P3-01 (G-E0 window slicing J_step = n // n_w, dt_E = T / n)
  - Incorporates COAT3A0-R3-P3-02 (delta_eq end-bin trim cap (2, 4) + left/right/kept_empty records)

Scope labels (mandatory on all outputs):
  DEVELOPMENT_DATA_ONLY | physics_result=False | stage3_go=False | three_dimensional_go=False
  study_scope=STAGE3A0_SINGLE_DISK_WAD0_BASELINE
  design_decision_note="S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"

Strictly read-only with respect to all pinned drivers and Stage 2C files.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import suyoung_u6_first_dev as u6  # noqa: E402

# ---------------------------------------------------------------------------
# 0. Scope Labels, Pinned Constants, and Exact r3 Geometry (§4-1)
# ---------------------------------------------------------------------------

REGISTRATION = "coating_stage3a0_r3_20261207"
LABEL = "DEVELOPMENT_DATA_ONLY"
STUDY_SCOPE = "STAGE3A0_SINGLE_DISK_WAD0_BASELINE"
DESIGN_DECISION_NOTE = "S 퇴역 · F 본선 = Stage 2C 결과를 본 뒤의 설계 결정"

THREAD_ENV_KEYS = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
)

CODE_FILES_TO_HASH = (
    "scripts/coating_mpm_stage3a.py",
    "scripts/test_coating_mpm_stage3a.py",
    "scripts/test_coating_stage3a0_amendment_and_contact.py",
    "scripts/test_coating_stage3a1_adhesion.py",
    "scripts/coating_mpm_cluster_stage2c.py",
    "scripts/coating_mpm_cluster_stage2b.py",
    "scripts/coating_mpm_cluster_pilot.py",
    "scripts/coating_mpm_impact_pilot.py",
    "docs/reviews/coating_stage3a0_prereg_draft_20261206.md",
    "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
)

_MAT = u6.load_material()
E_MOD = float(_MAT.E)
NU = float(_MAT.NU)
RHO = float(_MAT.RHO)
MU = float(_MAT.MU)
LAM = float(_MAT.LAM)
YIELD = float(_MAT.YIELD)
SIGMA_Y = 0.04 * E_MOD
DEV_STRAIN_YIELD_LIMIT = YIELD / (2.0 * MU)

C_P = math.sqrt((LAM + 2.0 * MU) / RHO)
C_S = math.sqrt(MU / RHO)
V_B = 0.03 * C_S

R_AM = 0.18
R_SE = 0.03
D_SE = 0.06
G0 = 0.6 / 200.0
H_DISC = D_SE + G0          # 0.063
H_REF = 0.005

AM_CENTER = (0.50, 0.220)   # Crown 0.400 -> exact node on 12/18/24/36/48c
SE_CENTER = (0.50, 0.433)   # 0.220 + 0.18 + 0.003 + 0.03
SE_CENTER_E0 = (0.50, 0.50)
SE_CENTER_B = (0.50, 0.430)

Y_TOP0 = SE_CENTER[1] + R_SE          # 0.463
Y_B0 = Y_TOP0 + 0.5 * H_REF           # 0.4655
Y_REL_END = Y_TOP0 + 0.15 * H_DISC    # 0.47245
Y_B_END_A = 0.44                      # exact common 1/100 node (33.33% D_SE net compression)
Y_B_END_A25 = 0.45                    # exact common 1/100 node (16.67% D_SE net compression)

U_PINCH_A = Y_B0 - Y_B_END_A          # 0.0255
U_PINCH_A25 = Y_B0 - Y_B_END_A25      # 0.0155
U_REL_A = Y_REL_END - Y_B_END_A       # 0.03245
U_REL_A25 = Y_REL_END - Y_B_END_A25   # 0.02245
U_SHEAR_D1 = 1.2 * D_SE               # 0.072

T_PINCH_A = U_PINCH_A / V_B
T_DWELL = 1.0
T_REL_A = U_REL_A / V_B
T_HOLD_FREE = 2.0
T_A_TOTAL = T_PINCH_A + T_DWELL + T_REL_A + T_HOLD_FREE
T_E0_R3 = T_A_TOTAL                   # 6.28951...

EPS_COV = 0.25 * R_SE                 # 0.0075
U_REF = (SIGMA_Y * SIGMA_Y / E_MOD) * math.pi * (R_SE * R_SE)  # 4.52389e-6

GC_SAT_INTEGRAL = 0.005
GC_SAT_INTEGRAL_POSTHOC = 0.020
GC_SAT_LC_JN = 0.020
GC_R_GRID = (0.843, 1.947)
GC_R_DT = (1.414, 8.0)
BIN_CAP_SIDE = 2
BIN_CAP_TOTAL = 4
DEFAULT_ARM_LIMIT_S = 5.0 * 3600.0
VALID_CONTACT_MODES = ("legacy_node", "particle_am")


def _solve_bessel_x1() -> float:
    """First positive root of x J_0(x) - (2*mu/(lam+2*mu)) J_1(x) = 0 (plane-strain free disk)."""
    n_q = 512
    t = np.linspace(0.0, math.pi, n_q, endpoint=False) + 0.5 * math.pi / n_q
    sin_t = np.sin(t)
    alpha = 2.0 * MU / (LAM + 2.0 * MU)

    def f(x: float) -> float:
        xs = x * sin_t
        j0 = float(np.mean(np.cos(xs)))
        j1 = float(np.mean(np.cos(t - xs)))
        return x * j0 - alpha * j1

    a, b = 2.0, 2.6
    fa = f(a)
    for _ in range(70):
        m = 0.5 * (a + b)
        fm = f(m)
        if fa * fm <= 0.0:
            b = m
        else:
            a, fa = m, fm
    return 0.5 * (a + b)


X1_BESSEL = _solve_bessel_x1()
T1_BESSEL = 2.0 * math.pi * R_SE / (X1_BESSEL * C_P)
W_E = 10.0 * T1_BESSEL


def load_engine(root: Path = REPO) -> Any:
    return pilot.load_engine(root)


def grid_of(cells: int) -> int:
    return int(round(float(cells) / D_SE))


def dt_cfl(cells: int) -> float:
    return 0.35 / (float(grid_of(cells)) * C_P)


def validate_lattice_cells(cells: int, *, require_common_100: bool = True) -> int:
    """Enforce C3R1-P303 lattice divisibility: 3 | c (integer grid), and 100 | grid (6 | c) for common 1/100 nodes."""
    if not isinstance(cells, int) or isinstance(cells, bool) or cells <= 0:
        raise ValueError(f"cells must be positive int, got {cells!r}")
    if cells % 3 != 0:
        raise ValueError(f"cells={cells} violates 3 | c (50*c/3 is not an integer grid)")
    g = (50 * cells) // 3
    if require_common_100 and (g % 100 != 0):
        raise ValueError(f"cells={cells} -> grid={g} violates 100 | grid (common 1/100 node lattice requires 6 | c)")
    return g


# ---------------------------------------------------------------------------
# 1. Seeding, Adhesion Hook (W_ad = 0 No-Op), and Exact Blade Schedule (§4-1)
# ---------------------------------------------------------------------------

def seed_single_disk_r3(center: tuple[float, float] | np.ndarray, cells: int) -> tuple[np.ndarray, np.ndarray]:
    """Half-cell staggered 2x2 seeding around `center` with exact integer inclusion (2j+1)^2 + (2l+1)^2 < 4c^2."""
    g = validate_lattice_cells(int(cells), require_common_100=False)
    s = 0.5 / float(g)
    cx, cy = float(center[0]), float(center[1])
    c = int(cells)
    limit = 4 * c * c
    pts = [
        (cx + (j + 0.5) * s, cy + (l + 0.5) * s)
        for j in range(-c, c)
        for l in range(-c, c)
        if (2 * j + 1) * (2 * j + 1) + (2 * l + 1) * (2 * l + 1) < limit
    ]
    arr = np.asarray(pts, dtype=float)
    vol = np.full(len(arr), math.pi * (R_SE * R_SE) / float(len(arr)), dtype=float)
    return arr, vol


def rotate_points_about(pts: np.ndarray, origin: tuple[float, float] | np.ndarray, angle_deg: float) -> np.ndarray:
    """Rotate 2D point cloud `pts` by `angle_deg` clockwise (towards +x from crown) about `origin`."""
    th = math.radians(float(angle_deg))
    c_th, s_th = math.cos(th), math.sin(th)
    ox, oy = float(origin[0]), float(origin[1])
    dx = pts[:, 0] - ox
    dy = pts[:, 1] - oy
    # Clockwise rotation from crown (0, +R) -> (+R sin th, +R cos th)
    rx = ox + dx * c_th + dy * s_th
    ry = oy - dx * s_th + dy * c_th
    return np.column_stack((rx, ry))


ALPHA_B_COH = 0.2
SIGMA_C_DEFAULT = 0.5 * SIGMA_Y
SIGMA_C_ALT = 1.0 * SIGMA_Y
COH_MIN_STEPS_PER_PERIOD = 20.0
STAGE3A1_REGISTRATION = "coating_stage3a1_wad_sweep_v2_gs1_1b_20261209"
STAGE3A1_STUDY_SCOPE = "STAGE3A1_SINGLE_DISK_WAD_SWEEP_V2_GS1_1B"


def compute_boundary_set_and_area(cells: int) -> tuple[np.ndarray, np.ndarray]:
    """Exact 4-neighbor integer-defect outer layer dOmega_0 of seed_single_disk_r3 (COAT3A1-P1-02, T_AD5).

    Returns (boundary_mask, A_p) where sum(A_p) == 2*pi*R_SE and interior particles have A_p == 0.0.
    Counts: 18c -> 100, 24c -> 132, 36c -> 200.
    """
    validate_lattice_cells(int(cells), require_common_100=False)
    c = int(cells)
    limit = 4 * c * c
    coords = [
        (j, l)
        for j in range(-c, c)
        for l in range(-c, c)
        if (2 * j + 1) * (2 * j + 1) + (2 * l + 1) * (2 * l + 1) < limit
    ]
    coord_set = set(coords)
    bmask = np.array(
        [
            any((j + dj, l + dl) not in coord_set for dj, dl in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            for (j, l) in coords
        ],
        dtype=bool,
    )
    n_b = int(np.sum(bmask))
    if n_b <= 0:
        raise ValueError(f"Empty boundary set for cells={cells}")
    ap = np.zeros(len(coords), dtype=float)
    ap[bmask] = (2.0 * math.pi * R_SE) / float(n_b)
    return bmask, ap


def compute_cohesive_timestep(
    cells: int,
    *,
    w_ad: float,
    sigma_c: float = SIGMA_C_DEFAULT,
    dt_base: float | None = None,
) -> dict[str, Any]:
    """Compute global subdivided dt_eff = dt_base / n_sub ensuring T_coh / dt_eff >= 20 (COAT3A1-P1-02, R2-P3-02)."""
    w_val = float(w_ad)
    sc_val = float(sigma_c)
    if w_val < 0.0:
        raise ValueError(f"w_ad must be >= 0, got {w_val}")
    dt_c = float(dt_base) if dt_base is not None else dt_cfl(int(cells))
    if dt_c <= 0.0:
        raise ValueError(f"dt_base must be > 0, got {dt_c}")
    bmask, ap = compute_boundary_set_and_area(int(cells))
    n_p = int(len(bmask))
    n_b = int(np.sum(bmask))
    m_p = math.pi * (R_SE * R_SE) / float(n_p)
    a_p = (2.0 * math.pi * R_SE) / float(n_b)
    if w_val == 0.0:
        return {
            "cells": int(cells),
            "n_particles": n_p,
            "n_boundary": n_b,
            "m_p": m_p,
            "A_p": a_p,
            "w_ad": 0.0,
            "sigma_c": sc_val,
            "delta_c": None,
            "delta_0": None,
            "K_coh": 0.0,
            "T_coh": math.inf,
            "dt_base": dt_c,
            "n_sub": 1,
            "dt_eff": dt_c,
            "T_coh_over_dt_eff": math.inf,
        }
    if sc_val <= 0.0:
        raise ValueError(f"sigma_c must be > 0 when w_ad > 0, got {sc_val}")
    delta_c = 2.0 * w_val / sc_val
    delta_0 = ALPHA_B_COH * delta_c
    k_coh = sc_val / delta_0  # = 2.5 * sigma_c^2 / w_ad
    t_coh = 2.0 * math.pi * math.sqrt(m_p / (a_p * k_coh))
    n_sub = max(1, int(math.ceil(COH_MIN_STEPS_PER_PERIOD * dt_c / t_coh)))
    dt_eff = dt_c / float(n_sub)
    ratio = t_coh / dt_eff
    if ratio < COH_MIN_STEPS_PER_PERIOD - 1e-12:
        raise ValueError(f"Cohesive stability violated: T_coh/dt_eff={ratio:.4f} < {COH_MIN_STEPS_PER_PERIOD}")
    return {
        "cells": int(cells),
        "n_particles": n_p,
        "n_boundary": n_b,
        "m_p": m_p,
        "A_p": a_p,
        "w_ad": w_val,
        "sigma_c": sc_val,
        "delta_c": delta_c,
        "delta_0": delta_0,
        "K_coh": k_coh,
        "T_coh": t_coh,
        "dt_base": dt_c,
        "n_sub": n_sub,
        "dt_eff": dt_eff,
        "T_coh_over_dt_eff": ratio,
    }


def _bilinear_traction_only(
    delta_p: np.ndarray,
    contacted: np.ndarray,
    dmg: np.ndarray,
    *,
    w_ad: float,
    sigma_c: float,
) -> np.ndarray:
    """Evaluate bilinear cohesive normal traction T_n(delta_p, D_p) without mutating history."""
    t_n = np.zeros_like(delta_p, dtype=float)
    w_val = float(w_ad)
    sc_val = float(sigma_c)
    if (not math.isfinite(w_val)) or w_val < 0.0:
        raise ValueError(f"w_ad must be finite and >= 0, got {w_val}")
    if w_val == 0.0:
        return t_n
    if (not math.isfinite(sc_val)) or sc_val <= 0.0:
        raise ValueError(f"sigma_c must be finite and > 0 when w_ad > 0, got {sc_val}")
    delta_c = 2.0 * w_val / sc_val
    delta_0 = ALPHA_B_COH * delta_c
    k_coh = sc_val / delta_0
    active = contacted & (delta_p > 0.0) & (dmg < 1.0)
    if np.any(active):
        t_n[active] = (1.0 - dmg[active]) * k_coh * delta_p[active]
    return t_n


def eval_bilinear_cohesive_step(
    delta_p: np.ndarray,
    ap: np.ndarray,
    contacted: np.ndarray,
    d_max: np.ndarray,
    dmg: np.ndarray,
    *,
    w_ad: float,
    sigma_c: float,
) -> tuple[np.ndarray, float, float, np.ndarray, np.ndarray]:
    """Update bilinear irreversible cohesive state (d_max, D_p) and compute T_n, E_coh, Delta D_coh >= 0 (C3-07)."""
    d_max_new = np.asarray(d_max, dtype=float).copy()
    dmg_new = np.asarray(dmg, dtype=float).copy()
    t_n = np.zeros(len(delta_p), dtype=float)
    w_val = float(w_ad)
    sc_val = float(sigma_c)
    if (not math.isfinite(w_val)) or w_val < 0.0:
        raise ValueError(f"w_ad must be finite and >= 0, got {w_val}")
    if w_val == 0.0:
        return t_n, 0.0, 0.0, d_max_new, dmg_new
    if (not math.isfinite(sc_val)) or sc_val <= 0.0:
        raise ValueError(f"sigma_c must be finite and > 0 when w_ad > 0, got {sc_val}")
    delta_c = 2.0 * w_val / sc_val
    delta_0 = ALPHA_B_COH * delta_c
    k_coh = sc_val / delta_0

    elig = contacted & (ap > 0.0) & (delta_p > 0.0)
    d_coh_step = 0.0
    if np.any(elig):
        d_old = d_max_new[elig]
        d_cur = delta_p[elig]
        d_upd = np.maximum(d_old, d_cur)
        d_max_new[elig] = d_upd

        # Exact irreversible dissipation increment for origin-directed bilinear softening:
        # Delta D_coh = A_p * (W_ad / (delta_c - delta_0)) * max(0, min(d_upd, delta_c) - max(d_old, delta_0))
        lo = np.maximum(d_old, delta_0)
        hi = np.minimum(d_upd, delta_c)
        inc = np.maximum(0.0, hi - lo)
        d_coh_step = float(np.sum(ap[elig] * (w_val / (delta_c - delta_0)) * inc))

        # Exact secant damage D_p in [0, 1] (monotonically non-decreasing, permanent rupture at d_upd >= delta_c)
        dmg_elig = dmg_new[elig].copy()
        soft = (d_upd > delta_0) & (d_upd < delta_c)
        if np.any(soft):
            dmg_calc = (delta_c * (d_upd[soft] - delta_0)) / (d_upd[soft] * (delta_c - delta_0))
            dmg_elig[soft] = np.maximum(dmg_elig[soft], np.clip(dmg_calc, 0.0, 1.0))
        rup = d_upd >= delta_c
        if np.any(rup):
            dmg_elig[rup] = 1.0
        dmg_new[elig] = dmg_elig

    active = contacted & (ap > 0.0) & (delta_p > 0.0) & (dmg_new < 1.0)
    e_coh = 0.0
    if np.any(active):
        stiff_eff = (1.0 - dmg_new[active]) * k_coh
        t_n[active] = stiff_eff * delta_p[active]
        e_coh = float(np.sum(ap[active] * 0.5 * stiff_eff * (delta_p[active] ** 2)))
    return t_n, e_coh, d_coh_step, d_max_new, dmg_new


def run_1dof_cohesive_pulloff(
    *,
    cells: int,
    w_ad: float,
    sigma_c: float,
    dt_step: float,
    v_pull: float = V_B,
) -> dict[str, Any]:
    """1-DOF coupled SE-spring boundary-particle symplectic Euler pull-off test (T_AD2, COAT3A1-R2-P2-01)."""
    ts = compute_cohesive_timestep(int(cells), w_ad=float(w_ad), sigma_c=float(sigma_c), dt_base=float(dt_step))
    m_p = float(ts["m_p"])
    a_p = float(ts["A_p"])
    w_val = float(w_ad)
    sc_val = float(sigma_c)
    dt = float(dt_step)
    delta_c = 2.0 * w_val / sc_val
    e_ps = E_MOD / (1.0 - NU * NU)
    k_se = e_ps * a_p / R_SE
    max_t = 2.0 * (delta_c + sc_val * R_SE / e_ps) / float(v_pull) + 0.05
    n_max = int(math.ceil(max_t / dt))

    d_cur = 0.0
    v_cur = 0.0
    t_cur = 0.0
    d_max = np.array([0.0], dtype=float)
    dmg = np.array([0.0], dtype=float)
    ap_arr = np.array([a_p], dtype=float)
    contacted = np.array([True], dtype=bool)
    ke_work_per_area = 0.0
    trap_per_area = 0.0
    left_per_area = 0.0
    cum_dcoh = 0.0
    steps = 0

    for _ in range(n_max):
        t_cur += dt
        y_p = float(v_pull) * t_cur
        t_k_arr, _, _, d_max, dmg = eval_bilinear_cohesive_step(
            np.array([d_cur], dtype=float), ap_arr, contacted, d_max, dmg, w_ad=w_val, sigma_c=sc_val
        )
        t_k = float(t_k_arr[0])
        v_next = v_cur + ((k_se * (y_p - d_cur) - a_p * t_k) / m_p) * dt
        d_next = d_cur + v_next * dt
        if d_next < 0.0:
            d_next = 0.0
            v_next = 0.0
        t_next_arr, _, dcoh_s, d_max, dmg = eval_bilinear_cohesive_step(
            np.array([d_next], dtype=float), ap_arr, contacted, d_max, dmg, w_ad=w_val, sigma_c=sc_val
        )
        t_next = float(t_next_arr[0])
        ke_work_per_area += t_k * 0.5 * (v_cur + v_next) * dt
        trap_per_area += 0.5 * (t_k + t_next) * (d_next - d_cur)
        left_per_area += t_k * (d_next - d_cur)
        cum_dcoh += dcoh_s
        d_cur = d_next
        v_cur = v_next
        steps += 1
        if d_cur >= delta_c:
            break

    t_post_arr, _, _, d_max, dmg = eval_bilinear_cohesive_step(
        np.array([delta_c * 1.1], dtype=float), ap_arr, contacted, d_max, dmg, w_ad=w_val, sigma_c=sc_val
    )
    return {
        "cells": int(cells),
        "w_ad": w_val,
        "sigma_c": sc_val,
        "dt_step": dt,
        "T_coh_over_dt": float(ts["T_coh"]) / dt,
        "steps": steps,
        "ruptured": bool(d_cur >= delta_c and float(dmg[0]) == 1.0),
        "D_end": float(dmg[0]),
        "T_n_post_rupture": float(t_post_arr[0]),
        "ke_work_per_area": ke_work_per_area,
        "trap_work_per_area": trap_per_area,
        "left_work_per_area": left_per_area,
        "rel_err_ke_work": (ke_work_per_area - w_val) / w_val,
        "rel_err_trap_quad": (trap_per_area - w_val) / w_val,
        "rel_err_left": (left_per_area - w_val) / w_val,
        "D_coh_per_area": cum_dcoh / a_p,
    }


def apply_adhesion_hook(
    xy: np.ndarray,
    mass: np.ndarray,
    gv: np.ndarray,
    am: pilot.RigidDisk,
    dt: float,
    grid: int,
    *,
    w_ad: float = 0.0,
) -> dict[str, float]:
    """Placeholder Stage 3A-1 adhesion hook: strictly NO-OP when w_ad == 0.0 (C3-07, T1)."""
    if float(w_ad) == 0.0:
        return {"adhesion_active": 0.0, "w_ad_work": 0.0}
    raise NotImplementedError("Stage 3A-0 preregistration fixes W_ad == 0.0; nonzero adhesion belongs to Stage 3A-1.")


def generate_blade_y_schedule(
    *,
    y_b0: float,
    y_b_end: float,
    n_pinch: int,
    dt_pinch: float,
    n_hold_face: int,
    n_rel: int = 0,
    dt_rel: float = 0.0,
    n_hold_free: int = 0,
    v_b: float = V_B,
) -> list[float]:
    """Generate r3 blade y-trajectory: PINCH last step overwrites y_blade = literal y_b_end (C3R2-S3, T19)."""
    out: list[float] = []
    yb = float(y_b0)
    for k in range(1, n_pinch + 1):
        if k == n_pinch:
            yb = float(y_b_end)
        else:
            yb += (-float(v_b)) * float(dt_pinch)
        out.append(yb)
    for _ in range(n_hold_face):
        yb = float(y_b_end)
        out.append(yb)
    for _ in range(n_rel):
        yb += float(v_b) * float(dt_rel)
        out.append(yb)
    for _ in range(n_hold_free):
        out.append(yb)
    return out


# ---------------------------------------------------------------------------
# 2. MPM Transfer, Energy Ledger, Per-Node Reactions, and Coverage (§4-3)
# ---------------------------------------------------------------------------

def psi_fcr_and_dev_norm(F: np.ndarray) -> tuple[np.ndarray, float]:
    """Fixed-corotated elastic energy density psi(F) matching u6_first_dev + max deviatoric log-strain norm."""
    s = np.linalg.svd(F, compute_uv=False)
    J = np.prod(s, axis=1)
    psi = MU * np.sum((s - 1.0) ** 2, axis=1) + 0.5 * LAM * (J - 1.0) ** 2
    s_pos = np.maximum(s, 1e-12)
    log_s = np.log(s_pos)
    dev = log_s - 0.5 * np.sum(log_s, axis=1, keepdims=True)
    max_dev_norm = float(np.max(np.sqrt(np.sum(dev * dev, axis=1)))) if len(s) else 0.0
    return psi, max_dev_norm


def psi_fcr(F: np.ndarray) -> np.ndarray:
    psi, _ = psi_fcr_and_dev_norm(F)
    return psi


def apic_ke(vol: np.ndarray, v: np.ndarray, C: np.ndarray, h: float) -> float:
    return 0.5 * float(vol @ (np.einsum("pi,pi->p", v, v) + 0.25 * h * h * np.einsum("pij,pij->p", C, C)))


def grid_ke(mass: np.ndarray, gv: np.ndarray) -> float:
    return 0.5 * float(mass @ np.einsum("ki,ki->k", gv, gv))


def blade_work_step(j_bn: float, j_bt: float, vx_blade: float, vy_blade: float) -> float:
    """Work done by blade on SE: J_b = (j_bt, -j_bn), so J_b . v_b = j_bt*vx - j_bn*vy (C3A0-P201, T11)."""
    return float(j_bt) * float(vx_blade) - float(j_bn) * float(vy_blade)


def p2g_step(
    mat: Any,
    x: np.ndarray,
    vol: np.ndarray,
    v: np.ndarray,
    C: np.ndarray,
    grid: int,
    *,
    stress_dt: float | None = None,
    F: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Single-field P2G matching exact operation order of pinned steppers."""
    nodes, weights, _grad, offset = mat.stencil(x, grid)
    key, slots = np.unique(nodes.ravel(), return_inverse=True)
    slots = slots.reshape(weights.shape)
    wm = vol[:, None] * weights
    if stress_dt is None:
        transfer = vol[:, None, None] * C
    else:
        transfer = vol[:, None, None] * (C - float(stress_dt) * 4.0 * grid * grid * mat.stress(F))
    mom_p = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
    flat = slots.ravel()
    mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
    mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
    gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
    nn = (grid + 1) ** 2
    xy = np.column_stack(np.divmod(key % nn, grid + 1)) / float(grid)
    return key, slots, weights, offset, mass, gv, xy


def obs_p2g_ke(mat: Any, x: np.ndarray, vol: np.ndarray, v: np.ndarray, C: np.ndarray, grid: int) -> float:
    """Observation-only P2G kinetic energy K_g0 (without stress term), strictly side-effect free (T13)."""
    _, _, _, _, mass, gv0, _ = p2g_step(mat, x, vol, v, C, grid, stress_dt=None, F=None)
    return grid_ke(mass, gv0)


def g2p_step(
    gv: np.ndarray,
    slots: np.ndarray,
    weights: np.ndarray,
    offset: np.ndarray,
    grid: int,
) -> tuple[np.ndarray, np.ndarray]:
    vel_s = gv[slots]
    v1 = np.einsum("pq,pqi->pi", weights, vel_s)
    C1 = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
    return v1, C1


def project_am_with_node_jn(
    xy: np.ndarray,
    mass: np.ndarray,
    gv: np.ndarray,
    am: pilot.RigidDisk,
    dt: float,
    grid: int,
    *,
    mu: float = 0.5,
    n_sweeps: int = 6,
) -> tuple[dict[str, Any], np.ndarray]:
    """Call pinned project_disk_se_contact unchanged and recover per-node normal impulse jn_k from gv diff (T5)."""
    gv_before = gv.copy()
    st = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=n_sweeps)
    dv = gv - gv_before
    changed = (dv[:, 0] != 0.0) | (dv[:, 1] != 0.0)
    jn = np.zeros(len(mass), dtype=float)
    if np.any(changed):
        idx = np.flatnonzero(changed)
        dx = xy[idx, 0] - float(am.x[0])
        dy = xy[idx, 1] - float(am.x[1])
        dist = np.hypot(dx, dy)
        nx = np.where(dist < 1e-12, 0.0, dx / np.where(dist < 1e-12, 1.0, dist))
        ny = np.where(dist < 1e-12, 1.0, dy / np.where(dist < 1e-12, 1.0, dist))
        jn_vals = mass[idx] * (dv[idx, 0] * nx + dv[idx, 1] * ny)
        # Keep strictly positive normal impulses; tiny floating noise on tangential-only zero-jn nodes is 0
        jn[idx] = np.where(jn_vals > 0.0, jn_vals, 0.0)
    return st, jn


def project_am_particle_unilateral(
    x: np.ndarray,
    vol: np.ndarray,
    v: np.ndarray,
    am: pilot.RigidDisk,
    dt: float,
    h: float,
    *,
    mu: float = 0.5,
) -> tuple[dict[str, Any], np.ndarray]:
    """Particle-level unilateral Coulomb contact against fixed rigid AM at analytic surface delta_p = 0 (GS-1(1a)).

    Uses allow_p = max(delta_p, 0) / dt >= 0 where delta_p = |x_p - X_AM| - R_AM - 0.25*h.
    Strictly energy non-increasing (|v'_p|^2 <= |v_p|^2 per particle), zero overlap injection (G-B),
    and mathematically guarantees delta_p(x + dt*v') >= 0 for non-penetrating particles on convex AM.
    """
    n_p = len(vol)
    jn = np.zeros(n_p, dtype=float)
    if n_p == 0:
        return {"jn_sum": 0.0, "jt_abs_sum": 0.0, "active_nodes": 0, "active_particles": 0}, jn
    if not (math.isinf(am.mass) and math.isinf(am.inertia)):
        raise NotImplementedError("project_am_particle_unilateral currently supports fixed rigid AM only.")

    dx = x[:, 0] - float(am.x[0])
    dy = x[:, 1] - float(am.x[1])
    dist = np.hypot(dx, dy)
    delta_p = dist - float(am.radius) - 0.25 * float(h)
    safe_d = np.where(dist < 1e-12, 1.0, dist)
    nx = np.where(dist < 1e-12, 0.0, dx / safe_d)
    ny = np.where(dist < 1e-12, 1.0, dy / safe_d)
    tx = -ny
    ty = nx

    allow_p = np.maximum(delta_p, 0.0) / float(dt)
    v_n = v[:, 0] * nx + v[:, 1] * ny
    v_close = -v_n - allow_p
    active = v_close > 0.0
    if not np.any(active):
        return {"jn_sum": 0.0, "jt_abs_sum": 0.0, "active_nodes": 0, "active_particles": 0}, jn

    m_act = RHO * vol[active]
    jn_act = m_act * v_close[active]
    v_n_new = -allow_p[active]
    v_t = v[active, 0] * tx[active] + v[active, 1] * ty[active]
    if float(mu) > 0.0:
        lim = float(mu) * jn_act
        jt_act = np.clip(-m_act * v_t, -lim, lim)
        v_t_new = v_t + jt_act / m_act
    else:
        jt_act = np.zeros_like(jn_act)
        v_t_new = v_t

    v[active, 0] = v_n_new * nx[active] + v_t_new * tx[active]
    v[active, 1] = v_n_new * ny[active] + v_t_new * ty[active]
    jn[active] = jn_act
    n_act = int(np.count_nonzero(active))
    return {
        "jn_sum": float(np.sum(jn_act)),
        "jt_abs_sum": float(np.sum(np.abs(jt_act))),
        "active_nodes": n_act,
        "active_particles": n_act,
    }, jn


def compute_lc_jn(node_xy: np.ndarray, node_j: np.ndarray, am_center: np.ndarray, r_am: float) -> float:
    """Continuous reaction-weighted contact length L_c^jn = sqrt(12) * sigma_s (§4-3, C3A0-P103)."""
    keep = node_j > 0.0
    if not np.any(keep):
        return 0.0
    xy = node_xy[keep]
    J = node_j[keep]
    J_sum = float(np.sum(J))
    if J_sum <= 0.0:
        return 0.0
    phi = np.arctan2(xy[:, 0] - float(am_center[0]), xy[:, 1] - float(am_center[1]))
    s = float(r_am) * phi
    s_mean = float(np.sum(J * s) / J_sum)
    var_s = float(np.sum(J * (s - s_mean) ** 2) / J_sum)
    return math.sqrt(max(0.0, 12.0 * var_s))


def bins_delta_eq_r3(
    phi_nodes: np.ndarray,
    phi_p: np.ndarray,
    delta_p: np.ndarray,
    h: float,
    *,
    cap_side: int = BIN_CAP_SIDE,
    cap_total: int = BIN_CAP_TOTAL,
) -> dict[str, Any]:
    """r3 delta_eq angular bin read-out with end-bin trim cap (2, 4) (C3R2-P301, COAT3A0-R3-P3-02, T18)."""
    if len(phi_nodes) == 0:
        return {
            "n": 0, "left": 0, "right": 0, "trimmed": 0, "kept": 0, "kept_empty": 0,
            "defined": False, "reason": "NO_REACTION_NODES", "delta_eq": None,
        }
    w = float(h) / R_AM
    lo, hi = float(np.min(phi_nodes)), float(np.max(phi_nodes))
    if hi - lo < w:
        c = 0.5 * (lo + hi)
        lo, hi = c - 0.5 * w, c + 0.5 * w
    n = max(1, int(math.ceil((hi - lo) / w - 1e-12)))
    edges = np.linspace(lo, hi, n + 1)
    cnt, _ = np.histogram(phi_p, bins=edges)
    empty = cnt == 0
    if bool(empty.all()):
        return {
            "n": n, "left": n, "right": 0, "trimmed": 0, "kept": 0, "kept_empty": 0,
            "defined": False, "reason": "ALL_EMPTY", "delta_eq": None,
        }
    left = int(np.argmax(~empty))
    right = int(np.argmax(~empty[::-1]))
    if left > cap_side or right > cap_side or (left + right) > cap_total:
        return {
            "n": n, "left": left, "right": right, "trimmed": 0, "kept": n,
            "kept_empty": int(empty.sum()), "defined": False, "reason": "END_TRIM_OVER_CAP", "delta_eq": None,
        }
    kept_slice = slice(left, n - right)
    kept_empty_arr = empty[kept_slice]
    kept_n = int(len(kept_empty_arr))
    kept_empty_cnt = int(kept_empty_arr.sum())
    if kept_empty_cnt * 2 > kept_n:
        return {
            "n": n, "left": left, "right": right, "trimmed": left + right, "kept": kept_n,
            "kept_empty": kept_empty_cnt, "defined": False, "reason": "HALF_EMPTY", "delta_eq": None,
        }
    # Compute per-bin minimum delta_p over non-empty kept bins -> median
    bin_mins: list[float] = []
    for bi in range(left, n - right):
        if empty[bi]:
            continue
        if bi == n - 1:
            mask = (phi_p >= edges[bi]) & (phi_p <= edges[bi + 1])
        else:
            mask = (phi_p >= edges[bi]) & (phi_p < edges[bi + 1])
        if np.any(mask):
            bin_mins.append(float(np.min(delta_p[mask])))
    if not bin_mins:
        return {
            "n": n, "left": left, "right": right, "trimmed": left + right, "kept": kept_n,
            "kept_empty": kept_empty_cnt, "defined": False, "reason": "ALL_EMPTY", "delta_eq": None,
        }
    return {
        "n": n, "left": left, "right": right, "trimmed": left + right, "kept": kept_n,
        "kept_empty": kept_empty_cnt, "defined": True, "reason": "OK",
        "delta_eq": float(np.median(bin_mins)),
    }


def compute_coverage_angles(
    x: np.ndarray,
    am_center: np.ndarray,
    r_am: float,
    h: float,
    react_node_xy: np.ndarray,
    react_node_jn: np.ndarray,
) -> dict[str, Any]:
    """Compute theta_react(w) and theta_gap(w) in radians (and degrees) for w in {eps/2, eps, 2*eps} (§4-3)."""
    dx = x[:, 0] - float(am_center[0])
    dy = x[:, 1] - float(am_center[1])
    delta_p = np.hypot(dx, dy) - float(r_am) - 0.25 * float(h)
    phi_p = np.arctan2(dx, dy)

    widths = {"eps_half": 0.5 * EPS_COV, "eps": EPS_COV, "eps_double": 2.0 * EPS_COV}
    theta_gap_rad: dict[str, float] = {}
    theta_react_rad: dict[str, float] = {}

    has_react = len(react_node_jn) > 0 and bool(np.any(react_node_jn > 0.0))
    if has_react:
        rxy = react_node_xy[react_node_jn > 0.0]
        phi_n = np.arctan2(rxy[:, 0] - float(am_center[0]), rxy[:, 1] - float(am_center[1]))
        phi_lo, phi_hi = float(np.min(phi_n)), float(np.max(phi_n))
    else:
        phi_n = np.empty(0, dtype=float)
        phi_lo, phi_hi = 0.0, 0.0

    for k, w_val in widths.items():
        m_gap = delta_p <= w_val
        if np.any(m_gap):
            ang_g = phi_p[m_gap]
            theta_gap_rad[k] = float(np.max(ang_g) - np.min(ang_g))
        else:
            theta_gap_rad[k] = 0.0
        if has_react:
            m_react = m_gap & (phi_p >= phi_lo) & (phi_p <= phi_hi)
            if np.any(m_react):
                ang_r = phi_p[m_react]
                theta_react_rad[k] = float(np.max(ang_r) - np.min(ang_r))
            else:
                theta_react_rad[k] = 0.0
        else:
            theta_react_rad[k] = 0.0

    return {
        "delta_p": delta_p,
        "phi_p": phi_p,
        "phi_nodes": phi_n,
        "theta_gap_rad": theta_gap_rad,
        "theta_react_rad": theta_react_rad,
        "theta_gap_deg": {k: math.degrees(v) for k, v in theta_gap_rad.items()},
        "theta_react_deg": {k: math.degrees(v) for k, v in theta_react_rad.items()},
        "lc_theta": float(r_am) * theta_react_rad["eps"],
    }


def classify_separation_from_history(
    post_dwell_steps: list[dict[str, Any]],
    *,
    status: str,
    domain_exit_info: dict[str, Any] | None,
) -> dict[str, Any]:
    """Classify post-DWELL outcome into ATTACHED / SEPARATED / DOMAIN_EXIT with exact separation step (T6)."""
    if status.startswith("DOMAIN_EXIT") or domain_exit_info is not None:
        cat = "DOMAIN_EXIT"
    else:
        cat = "ATTACHED"

    # Find first post-DWELL step after which BOTH compressive AM impulse and cohesive bonding are 0 until end
    # (COAT3A1-IMPL-P2-01: pure-tension cohesive attachment must NOT be misclassified as SEPARATED)
    sep_row: dict[str, Any] | None = None
    if post_dwell_steps:
        n = len(post_dwell_steps)
        zero_from = n
        for i in range(n - 1, -1, -1):
            row_i = post_dwell_steps[i]
            no_comp = float(row_i.get("am_jn_sum", 0.0)) == 0.0
            no_coh = (
                int(row_i.get("active_coh_particles", 0)) == 0
                and float(row_i.get("e_coh", 0.0)) == 0.0
                and int(row_i.get("intact_bonded_particles", 0)) == 0
            )
            if no_comp and no_coh:
                zero_from = i
            else:
                break
        if zero_from < n:
            sep_row = post_dwell_steps[zero_from]
            if cat != "DOMAIN_EXIT":
                cat = "SEPARATED"

    return {
        "outcome_category": cat,
        "separation_step": int(sep_row["step"]) if sep_row is not None else None,
        "separation_phase": str(sep_row["phase"]) if sep_row is not None else None,
        "separation_time": float(sep_row["time"]) if sep_row is not None else None,
        "separation_com_v": list(sep_row["com_v"]) if sep_row is not None else None,
        "separation_ke": float(sep_row["ke"]) if sep_row is not None else None,
        "exit_step": int(domain_exit_info["exit_step"]) if domain_exit_info else None,
        "exit_phase": str(domain_exit_info["exit_phase"]) if domain_exit_info else None,
    }


# ---------------------------------------------------------------------------
# 3. Official Gate Evaluators (§4-4: G-R, G-E0, G-L, G-A, G-B, G-S, G-C, G-theta)
# ---------------------------------------------------------------------------

def evaluate_ge0_windows(es_plus_dxfer: np.ndarray, dt_e: float, *, e0_init: float) -> dict[str, Any]:
    """G-E0 (da): all non-overlapping W_E windows (J_step = n // n_w, COAT3A0-R3-P3-01) + trailing end window."""
    arr = np.asarray(es_plus_dxfer, dtype=float)
    n_w = max(1, int(round(W_E / float(dt_e))))
    n_samples = len(arr)
    j_step = n_samples // n_w
    if j_step < 1 or n_w > n_samples or e0_init <= 0.0:
        return {
            "pass": False, "n_w": n_w, "n_nonoverlap_windows": j_step,
            "max_rel_err": math.inf, "reason": "INSUFFICIENT_SAMPLES_OR_ZERO_E0",
        }
    win_means = [float(np.mean(arr[j * n_w:(j + 1) * n_w])) for j in range(j_step)]
    win_means.append(float(np.mean(arr[-n_w:])))
    max_rel = max(abs(v - float(e0_init)) for v in win_means) / float(e0_init)
    return {
        "pass": bool(max_rel <= 0.005),
        "n_w": n_w,
        "n_nonoverlap_windows": j_step,
        "n_total_windows": len(win_means),
        "max_rel_err": float(max_rel),
        "tol": 0.005,
    }


def evaluate_ge0_period_fft(b_series: np.ndarray, dt_e: float, *, tol: float) -> dict[str, Any]:
    """G-E0 (ra): full-length unwindowed rFFT main peak (DC excluded) + auxiliary zero-crossing count (T15)."""
    b = np.asarray(b_series, dtype=float)
    if len(b) < 4 or not np.any(b != 0.0) or not np.isfinite(b).all():
        return {"pass": False, "defined": False, "t_hat": None, "rel_err": None, "tol": float(tol), "aux_crossings": 0}
    spec = np.abs(np.fft.rfft(b))
    freqs = np.fft.rfftfreq(len(b), d=float(dt_e))
    if len(spec) < 2 or float(np.max(spec[1:])) <= 0.0:
        return {"pass": False, "defined": False, "t_hat": None, "rel_err": None, "tol": float(tol), "aux_crossings": 0}
    k = int(np.argmax(spec[1:])) + 1
    t_hat = 1.0 / float(freqs[k])
    rel_err = abs(t_hat / T1_BESSEL - 1.0)
    # Auxiliary sign-crossing count (exact zeros carry previous sign)
    sgn = np.sign(b).astype(float)
    for i in range(1, len(sgn)):
        if sgn[i] == 0.0:
            sgn[i] = sgn[i - 1]
    aux_crossings = int(np.count_nonzero(sgn[:-1] * sgn[1:] < 0.0))
    return {
        "pass": bool(rel_err <= float(tol)),
        "defined": True,
        "t_hat": float(t_hat),
        "t1_analytic": float(T1_BESSEL),
        "rel_err": float(rel_err),
        "signed_rel_err": float(t_hat / T1_BESSEL - 1.0),
        "bin_width_rel": float(freqs[1] * T1_BESSEL),
        "tol": float(tol),
        "aux_crossings": aux_crossings,
    }


def evaluate_gl_subprojections(
    subproj_rows: list[tuple[float, float, float]],
    *,
    max_w_b: float,
    is_arm_b: bool,
) -> dict[str, Any]:
    """G-L (na): sum of positive parts of W_st1, W_blade, W_st2 separately (C3R1-P202, T16)."""
    pos_st1 = sum(max(float(a), 0.0) for a, _, _ in subproj_rows)
    pos_blade = sum(max(float(b), 0.0) for _, b, _ in subproj_rows)
    pos_st2 = sum(max(float(c), 0.0) for _, _, c in subproj_rows)
    total_pos = pos_st1 + pos_blade + pos_st2
    tol = (1e-12 * U_REF) if is_arm_b else (1e-9 * float(max_w_b))
    return {
        "pass": bool(total_pos <= tol),
        "sum_pos_st1": pos_st1,
        "sum_pos_blade": pos_blade,
        "sum_pos_st2": pos_st2,
        "total_pos": total_pos,
        "tol": tol,
    }


def evaluate_gate_gl(ledger_summary: dict[str, Any], *, is_arm_b: bool) -> dict[str, Any]:
    """Full G-L / G1-LEDGER gate: (ga) Pi(t), (na) subprojections, (da) D_xfer sign, (ra) D_pl sign, (ma) D_coh >= 0, (ba) id_res <= 1e-12."""
    max_wb = float(ledger_summary["max_w_b"])
    tol_pi = (1e-12 * U_REF) if is_arm_b else (0.01 * max_wb)
    tol_proj = (1e-12 * U_REF) if is_arm_b else (1e-9 * max_wb)
    ga = float(ledger_summary["max_Pi"]) <= tol_pi
    na = float(ledger_summary["sum_pos_subproj"]) <= tol_proj
    da = bool(ledger_summary["d_xfer_sign_ok"])
    ra = bool(ledger_summary["d_pl_sign_ok"])
    d_coh_val = float(ledger_summary.get("cum_D_coh", 0.0))
    ma = bool(ledger_summary.get("d_coh_sign_ok", True)) and (d_coh_val >= -1e-12 * max(U_REF, max_wb))
    id_res_val = float(ledger_summary.get("max_identity_rel_residual", 0.0))
    ba = id_res_val <= 1e-12
    return {
        "pass": bool(ga and na and da and ra and ma and ba),
        "ga_pi_ok": ga,
        "na_subproj_ok": na,
        "da_xfer_sign_ok": da,
        "ra_dpl_sign_ok": ra,
        "ma_dcoh_sign_ok": ma,
        "ba_id_res_ok": ba,
        "max_Pi": float(ledger_summary["max_Pi"]),
        "tol_pi": tol_pi,
        "sum_pos_subproj": float(ledger_summary["sum_pos_subproj"]),
        "tol_proj": tol_proj,
        "cum_D_coh": d_coh_val,
        "max_identity_rel_residual": id_res_val,
    }


def evaluate_gate_ga(arm_result: dict[str, Any]) -> dict[str, Any]:
    """G-A: E_kin(end RELEASE) <= (E_el + E_kin)(start RELEASE) + 0.01 max W_b AND max COM speed <= 2 v_b."""
    ke_end_rel = float(arm_result["ke_release_end"])
    e_start_rel = float(arm_result["e_tot_release_start"])
    max_wb = float(arm_result["ledger_summary"]["max_w_b"])
    max_com_v = float(arm_result["max_com_speed_release_hold"])
    cond_e = ke_end_rel <= e_start_rel + 0.01 * max_wb
    cond_v = max_com_v <= 2.0 * V_B
    return {
        "pass": bool(cond_e and cond_v),
        "cond_energy": cond_e,
        "cond_speed": cond_v,
        "ke_release_end": ke_end_rel,
        "e_tot_release_start": e_start_rel,
        "max_com_speed_release_hold": max_com_v,
        "speed_limit": 2.0 * V_B,
    }


def evaluate_gate_gb(arm_b1: dict[str, Any], arm_b2: dict[str, Any]) -> dict[str, Any]:
    """G-B: B1 max E_kin <= 1e-12 U_ref AND B2 max |E_kin(t)/E_kin(0) - 1| <= 1e-9."""
    b1_ok = float(arm_b1["max_ke"]) <= 1e-12 * U_REF
    ke_b2 = np.asarray(arm_b2["ke_series"], dtype=float)
    b2_rel = float(np.max(np.abs(ke_b2 / ke_b2[0] - 1.0))) if (len(ke_b2) > 0 and ke_b2[0] > 0.0) else math.inf
    b2_ok = b2_rel <= 1e-9
    return {
        "pass": bool(b1_ok and b2_ok),
        "b1_ok": b1_ok,
        "b2_ok": b2_ok,
        "b1_max_ke": float(arm_b1["max_ke"]),
        "b1_tol": 1e-12 * U_REF,
        "b2_max_rel_err": b2_rel,
    }


def evaluate_gate_gs(arm18: dict[str, Any], arm24: dict[str, Any], arm36: dict[str, Any]) -> dict[str, Any]:
    """G-S (§4-4): PASS / O(h)_OFFSET / FAIL on 18, 24, 36c signed delta_eq/h and |theta_react(eps/2)-theta_react(eps)|."""
    arms = (arm18, arm24, arm36)
    hs = (1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0)
    deqs = [a.get("delta_eq") for a in arms]
    if any(d is None or not math.isfinite(float(d)) for d in deqs):
        return {"status": "FAIL", "reason": "DELTA_EQ_UNDEFINED", "delta_eq": deqs}
    d18, d24, d36 = [float(d) for d in deqs]
    ratios = [d18 / hs[0], d24 / hs[1], d36 / hs[2]]
    abs_d = [abs(d18), abs(d24), abs(d36)]
    theta_diffs_deg = [
        abs(float(a["theta_react_dwell_end_deg"]["eps_half"]) - float(a["theta_react_dwell_end_deg"]["eps"]))
        for a in arms
    ]
    cond_small = all(abs(r) <= 0.1 for r in ratios)
    cond_noninc = (abs_d[0] >= abs_d[1] - 1e-15) and (abs_d[1] >= abs_d[2] - 1e-15)
    cond_theta = all(td <= 2.0 for td in theta_diffs_deg)
    if cond_small and cond_noninc and cond_theta:
        return {
            "status": "PASS",
            "delta_eq_over_h": ratios,
            "theta_diff_deg": theta_diffs_deg,
        }
    same_nonzero_sign = all(r > 0.0 for r in ratios) or all(r < 0.0 for r in ratios)
    mean_r = sum(ratios) / 3.0
    if same_nonzero_sign and abs(mean_r) > 0.0:
        max_dev = max(abs(r - mean_r) / abs(mean_r) for r in ratios)
        if max_dev <= 0.20:
            return {
                "status": "O(h)_OFFSET",
                "delta_eq_over_h": ratios,
                "mean_ratio": mean_r,
                "max_rel_dev_from_mean": max_dev,
                "theta_diff_deg": theta_diffs_deg,
            }
    return {
        "status": "FAIL",
        "delta_eq_over_h": ratios,
        "theta_diff_deg": theta_diffs_deg,
    }


def evaluate_gc_ladder(
    x1: float,
    x2: float,
    x3: float,
    *,
    sat: float,
    ladder: str = "grid",
) -> dict[str, Any]:
    """G-C (§4-4): |d2| <= 5%|x3| AND ([|d1|,|d2| <= sat|x3|] OR [d1*d2>0 and R in gate range]) (T4, T10)."""
    if not all(math.isfinite(float(v)) for v in (x1, x2, x3)):
        return {"pass": False, "reason": "NONFINITE"}
    x1, x2, x3 = float(x1), float(x2), float(x3)
    d1, d2 = x2 - x1, x3 - x2
    ax3 = abs(x3)
    lo, hi = GC_R_GRID if ladder == "grid" else GC_R_DT
    ga = abs(d2) <= 0.05 * ax3
    sat_ok = (abs(d1) <= sat * ax3) and (abs(d2) <= sat * ax3)
    r_val = (abs(d1) / abs(d2)) if abs(d2) > 1e-30 else (math.inf if abs(d1) > 0.0 else 0.0)
    ord_ok = (d1 * d2 > 0.0) and (lo <= r_val <= hi)
    passed = bool(ga and (sat_ok or ord_ok))
    return {
        "pass": passed,
        "x": [x1, x2, x3],
        "d1": d1,
        "d2": d2,
        "d2_rel": (abs(d2) / ax3) if ax3 > 0.0 else math.inf,
        "R": r_val,
        "ga_ok": ga,
        "sat_ok": sat_ok,
        "ord_ok": ord_ok,
        "sat": float(sat),
        "ladder": ladder,
    }


def evaluate_ge0_posthoc_e01(arm_results: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Post-hoc amendment E0-1 (12-09 disposition): O(dt) monotone convergence + upper bound, preserving r3 NOT_MET."""
    e0_ids = ("E0_C12_DT36", "E0_C18_DT36", "E0_C24_DT36", "E0_C36_DT36")
    e0t_ids = ("E0t_C24_DT10", "E0t_C24_DT05", "E0t_C24_DT025")
    all_ids = e0_ids + e0t_ids
    if not all(aid in arm_results for aid in all_ids):
        return {
            "posthoc_amendment": True, "amendment_id": "E0-1", "pass": False,
            "r3_pass": False, "reason": "MISSING_E0_ARMS",
        }
    r3_pass = all(bool(arm_results[a].get("gate_GE0", {}).get("pass")) for a in all_ids)
    no_plastic_all = all(bool(arm_results[a]["gate_GE0"]["ga_no_plastic"]) for a in all_ids)
    xfer_sign_all = all(bool(arm_results[a]["gate_GE0"]["na_xfer_sign"]) for a in all_ids)
    period_fft_all = all(
        bool(arm_results[a]["gate_GE0"]["ra_period_fft"]["pass"])
        for a in all_ids if arm_results[a]["gate_GE0"].get("period_required", True)
    )
    pi_ratios = [
        float(arm_results[a]["ledger_summary"]["max_Pi"]) / float(arm_results[a]["ledger_summary"]["e0_init"])
        for a in e0t_ids
    ]
    e0_pi_ratios = {
        a: float(arm_results[a]["ledger_summary"]["max_Pi"]) / float(arm_results[a]["ledger_summary"]["e0_init"])
        for a in e0_ids
    }
    id_res_all = {
        a: float(arm_results[a]["ledger_summary"]["max_identity_rel_residual"])
        for a in all_ids
    }
    da_e0t = [float(arm_results[a]["gate_GE0"]["da_windows"]["max_rel_err"]) for a in e0t_ids]
    da_all = {a: float(arm_results[a]["gate_GE0"]["da_windows"]["max_rel_err"]) for a in all_ids}

    e0_max_pi_ok = all(v <= 0.030 for v in e0_pi_ratios.values())
    id_res_all_ok = all(v <= 1e-12 for v in id_res_all.values())
    e0t_decay_ratio = (pi_ratios[0] / pi_ratios[2]) if pi_ratios[2] > 0.0 else math.inf
    e0t_decay_ratio_ok = bool(e0t_decay_ratio >= 2.5)

    dt_monotone_max_pi = (pi_ratios[0] > pi_ratios[1] > pi_ratios[2]) and (pi_ratios[2] <= 0.010)
    dt_monotone_da_win = da_e0t[0] > da_e0t[1] > da_e0t[2]
    da_upper_bound = all(v <= 0.030 for v in da_all.values()) and (da_all["E0_C36_DT36"] <= 0.015)
    passed = bool(
        no_plastic_all and xfer_sign_all and period_fft_all
        and e0_max_pi_ok and id_res_all_ok and e0t_decay_ratio_ok
        and dt_monotone_max_pi and dt_monotone_da_win and da_upper_bound
    )
    return {
        "posthoc_amendment": True,
        "amendment_id": "E0-1",
        "r3_pass": r3_pass,
        "pass": passed,
        "no_plastic_all": no_plastic_all,
        "xfer_sign_all": xfer_sign_all,
        "period_fft_all": period_fft_all,
        "e0_max_pi_ok": e0_max_pi_ok,
        "id_res_all_ok": id_res_all_ok,
        "e0t_decay_ratio": e0t_decay_ratio,
        "e0t_decay_ratio_ok": e0t_decay_ratio_ok,
        "dt_monotone_max_pi": dt_monotone_max_pi,
        "dt_monotone_da_win": dt_monotone_da_win,
        "da_upper_bound": da_upper_bound,
        "e0_max_pi_over_e0": e0_pi_ratios,
        "id_res_all": id_res_all,
        "e0t_max_pi_over_e0": pi_ratios,
        "dt025_max_pi_over_e0": pi_ratios[2],
        "e0t_da_windows": da_e0t,
        "da_windows_all": da_all,
    }


def evaluate_gate_gs_posthoc(arm18: dict[str, Any], arm24: dict[str, Any], arm36: dict[str, Any]) -> dict[str, Any]:
    """Post-hoc amendment GS-1: adds o(h) super-linear convergence branch (36c <= 0.1h & strictly decreasing |deq/h|)."""
    r3 = evaluate_gate_gs(arm18, arm24, arm36)
    r3_status = str(r3["status"])
    if r3_status == "PASS":
        return {**r3, "r3_status": r3_status, "posthoc_amendment": False, "posthoc_branch": "r3_PASS"}
    ratios = r3.get("delta_eq_over_h")
    th_diffs = r3.get("theta_diff_deg")
    if ratios is None or th_diffs is None:
        return {**r3, "r3_status": r3_status, "posthoc_amendment": True, "posthoc_branch": "r3_UNDEFINED"}
    abs_r = [abs(float(v)) for v in ratios]
    hs = (1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0)
    abs_d = [abs_r[i] * hs[i] for i in range(3)]
    cond_36 = abs_r[2] <= 0.1
    cond_mono_r = (abs_r[0] > abs_r[1]) and (abs_r[1] > abs_r[2])
    cond_noninc_d = (abs_d[0] >= abs_d[1] - 1e-15) and (abs_d[1] >= abs_d[2] - 1e-15)
    cond_th = all(float(td) <= 2.0 for td in th_diffs)
    if cond_36 and cond_mono_r and cond_noninc_d and cond_th:
        return {
            **r3,
            "status": "PASS_OH_CONVERGENT",
            "r3_status": r3_status,
            "posthoc_amendment": True,
            "posthoc_branch": "GS-1_o(h)_convergent",
        }
    return {
        **r3,
        "status": r3_status,
        "r3_status": r3_status,
        "posthoc_amendment": True,
        "posthoc_branch": f"unchanged_{r3_status}",
    }


def evaluate_gc_ladder_posthoc(
    x1: float,
    x2: float,
    x3: float,
    *,
    sat: float = GC_SAT_INTEGRAL_POSTHOC,
    ladder: str = "grid",
) -> dict[str, Any]:
    """Post-hoc amendment GC-1: sat=2.0% floor and grid R upper cap removed (R >= 0.843); C3-13 counterexamples stay FAIL."""
    if not all(math.isfinite(float(v)) for v in (x1, x2, x3)):
        return {"pass": False, "posthoc_amendment": True, "amendment_id": "GC-1", "reason": "NONFINITE"}
    x1, x2, x3 = float(x1), float(x2), float(x3)
    d1, d2 = x2 - x1, x3 - x2
    ax3 = abs(x3)
    d1_rel = (abs(d1) / ax3) if ax3 > 0.0 else math.inf
    d2_rel = (abs(d2) / ax3) if ax3 > 0.0 else math.inf
    ga = abs(d2) <= 0.05 * ax3
    sat_ok = (abs(d1) <= sat * ax3) and (abs(d2) <= sat * ax3)
    r_val = (abs(d1) / abs(d2)) if abs(d2) > 1e-30 else (math.inf if abs(d1) > 0.0 else 0.0)
    # COAT3A1-P2-01: cap 1st-step relative jump at <= 15% when accepting via ord_ok
    if ladder == "grid":
        ord_ok = (d1 * d2 > 0.0) and (r_val >= GC_R_GRID[0]) and (d1_rel <= 0.15)
    else:
        lo, hi = GC_R_DT
        ord_ok = (d1 * d2 > 0.0) and (lo <= r_val <= hi) and (d1_rel <= 0.15)
    passed = bool(ga and (sat_ok or ord_ok))
    sat_only_no_order_proof = bool(passed and sat_ok and not ord_ok)
    r_below_one_diag = bool(math.isfinite(r_val) and r_val < 1.0)
    return {
        "pass": passed,
        "posthoc_amendment": True,
        "amendment_id": "GC-1",
        "x": [x1, x2, x3],
        "d1": d1,
        "d2": d2,
        "d1_rel": d1_rel,
        "d2_rel": d2_rel,
        "R": r_val,
        "ga_ok": ga,
        "sat_ok": sat_ok,
        "ord_ok": ord_ok,
        "sat_only_no_order_proof": sat_only_no_order_proof,
        "r_below_one_diag": r_below_one_diag,
        "sat": float(sat),
        "ladder": ladder,
    }


def evaluate_contact_cal_6arms(arm_results_cc: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Evaluate 6-arm GS-1(1a) contact calibration results (COAT3A1-P2-04 & R2-P3-02: missing-key HOLD guard)."""
    required_ids = [
        f"CC_A_C{c:02d}_{mtag}_DT36"
        for c in (18, 24, 36)
        for mtag in ("MU00", "MU50")
    ]
    missing_arms = [aid for aid in required_ids if aid not in arm_results_cc]
    if missing_arms:
        return {
            "registration": "coating_stage3a1_precheck_contact_cal_20261209",
            "label": LABEL,
            "study_scope": "STAGE3A1_PRECHECK_CONTACT_CALIBRATION_WAD0",
            "contact_mode": "particle_am",
            "particle_am_status": "QUARANTINED_COAT3A1_P1_01",
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "verdict": "CONTACT_CAL_HOLD",
            "missing_arms": missing_arms,
            "gates": {
                "all_complete": False,
                "G-L": False,
                "G-A": False,
                "G-theta": False,
                "G-S_both": False,
                "G-C_grid_all": False,
            },
            "details": {"G-S": {}, "G-C": {}},
            "arm_statuses": {k: arm_results_cc[k].get("status") for k in sorted(arm_results_cc)},
        }
    gs_cc, gc_cc = {}, {}
    for mtag in ("MU00", "MU50"):
        ids = (f"CC_A_C18_{mtag}_DT36", f"CC_A_C24_{mtag}_DT36", f"CC_A_C36_{mtag}_DT36")
        gs_cc[mtag] = evaluate_gate_gs_posthoc(*(arm_results_cc[i] for i in ids))
        gc_cc[mtag] = {
            m: evaluate_gc_ladder_posthoc(*(arm_results_cc[i][m] for i in ids), sat=GC_SAT_INTEGRAL_POSTHOC, ladder="grid")
            for m in ("I_pinch", "P_bar_W", "P_dwell", "L_c_jn")
        }
    all_complete = len(arm_results_cc) == 6 and all(arm_results_cc[a].get("status") == "COMPLETE" for a in required_ids)
    gl_cc = all(bool(arm_results_cc[a]["gate_GL"]["pass"]) for a in required_ids)
    ga_cc = all(bool(arm_results_cc[a]["gate_GA"]["pass"]) for a in required_ids)
    gth_cc = all(bool(arm_results_cc[a]["gate_Gtheta"]["pass"]) for a in required_ids)
    gs_ok_cc = all(gs_cc[m]["status"] in ("PASS", "PASS_OH_CONVERGENT") for m in ("MU00", "MU50"))
    gc_ok_cc = all(gc_cc[m][k]["pass"] for m in ("MU00", "MU50") for k in ("I_pinch", "P_bar_W", "P_dwell", "L_c_jn"))
    verdict = "CONTACT_CAL_PASS" if (all_complete and gl_cc and ga_cc and gth_cc and gs_ok_cc and gc_ok_cc) else "CONTACT_CAL_HOLD"
    return {
        "registration": "coating_stage3a1_precheck_contact_cal_20261209",
        "label": LABEL,
        "study_scope": "STAGE3A1_PRECHECK_CONTACT_CALIBRATION_WAD0",
        "contact_mode": "particle_am",
        "particle_am_status": "QUARANTINED_COAT3A1_P1_01",
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "verdict": verdict,
        "missing_arms": [],
        "gates": {
            "all_complete": all_complete,
            "G-L": gl_cc,
            "G-A": ga_cc,
            "G-theta": gth_cc,
            "G-S_both": gs_ok_cc,
            "G-C_grid_all": gc_ok_cc,
        },
        "details": {"G-S": gs_cc, "G-C": gc_cc},
        "arm_statuses": {k: arm_results_cc[k].get("status") for k in sorted(arm_results_cc)},
    }


def evaluate_stage3a0_posthoc_amendment(
    arm_results: dict[str, dict[str, Any]],
    out_root: Path,
    *,
    adopt_gs1_1b_fallback: bool = False,
) -> dict[str, Any]:
    """Evaluate Stage 3A-0 post-hoc amendments (E0-1, GS-1, GC-1) while permanently preserving official r3 HOLD."""
    r3 = evaluate_stage3a0_suite(arm_results, out_root)
    ge0_ph = evaluate_ge0_posthoc_e01(arm_results)

    gs_ph: dict[str, Any] = {}
    for mtag in ("MU00", "MU50"):
        ids = (f"A_C18_{mtag}_DT36", f"A_C24_{mtag}_DT36", f"A_C36_{mtag}_DT36")
        if all(i in arm_results for i in ids):
            gs_ph[mtag] = evaluate_gate_gs_posthoc(*(arm_results[i] for i in ids))
        else:
            gs_ph[mtag] = {"status": "FAIL", "r3_status": "FAIL", "posthoc_amendment": True, "reason": "MISSING_ARM"}

    gc_ph: dict[str, Any] = {"grid": {}, "dt": {}}
    integral_metrics = ("I_pinch", "P_bar_W", "P_dwell")
    integral_all_ok = True
    lc_jn_grid_ok = True
    lc_jn_dt_ok = True
    for mtag in ("MU00", "MU50"):
        ids_g = (f"A_C18_{mtag}_DT36", f"A_C24_{mtag}_DT36", f"A_C36_{mtag}_DT36")
        gc_ph["grid"][mtag] = {}
        for mname in integral_metrics + ("L_c_jn",):
            vals = [arm_results.get(i, {}).get(mname) for i in ids_g]
            ev = (
                evaluate_gc_ladder_posthoc(*vals, sat=GC_SAT_INTEGRAL_POSTHOC, ladder="grid")
                if all(v is not None for v in vals)
                else {"pass": False, "posthoc_amendment": True, "reason": "MISSING"}
            )
            gc_ph["grid"][mtag][mname] = ev
            if mname == "L_c_jn":
                lc_jn_grid_ok = lc_jn_grid_ok and bool(ev["pass"])
            else:
                integral_all_ok = integral_all_ok and bool(ev["pass"])

        ids_t = (f"At_C24_{mtag}_DT10", f"At_C24_{mtag}_DT05", f"At_C24_{mtag}_DT025")
        gc_ph["dt"][mtag] = {}
        for mname in integral_metrics + ("L_c_jn",):
            vals = [arm_results.get(i, {}).get(mname) for i in ids_t]
            ev = (
                evaluate_gc_ladder_posthoc(*vals, sat=GC_SAT_INTEGRAL_POSTHOC, ladder="dt")
                if all(v is not None for v in vals)
                else {"pass": False, "posthoc_amendment": True, "reason": "MISSING"}
            )
            gc_ph["dt"][mtag][mname] = ev
            if mname == "L_c_jn":
                lc_jn_dt_ok = lc_jn_dt_ok and bool(ev["pass"])
            else:
                integral_all_ok = integral_all_ok and bool(ev["pass"])

    base_r3_ok = all(bool(r3["gates"][g]) for g in ("G-R", "G-L", "G-A", "G-B", "G-theta"))
    mu50_gs_ok = gs_ph["MU50"]["status"] in ("PASS", "PASS_OH_CONVERGENT")
    mu00_gs_ok = gs_ph["MU00"]["status"] in ("PASS", "PASS_OH_CONVERGENT")
    mu00_st = gs_ph["MU00"]["status"]
    if adopt_gs1_1b_fallback and base_r3_ok and ge0_ph["pass"] and integral_all_ok and lc_jn_dt_ok and mu50_gs_ok:
        overall = "READY_STAGE3A1_MU50_36C_GS1_1B"
    elif base_r3_ok and ge0_ph["pass"] and integral_all_ok and lc_jn_grid_ok and lc_jn_dt_ok and mu50_gs_ok and mu00_gs_ok:
        overall = "PASS_POSTHOC_ALL"
    elif base_r3_ok and ge0_ph["pass"] and integral_all_ok and lc_jn_dt_ok and mu50_gs_ok and (
        mu00_st in ("PASS", "PASS_OH_CONVERGENT", "O(h)_OFFSET")
        and (mu00_st == "O(h)_OFFSET" or not lc_jn_grid_ok)
    ):
        overall = "REQUIRES_CONTACT_CALIBRATION_CHECK"
    else:
        overall = "HOLD_POSTHOC"

    return {
        "registration": REGISTRATION,
        "posthoc_amendment": True,
        "amendment_basis": "docs/reviews/coating_stage3a0_disposition_20261209.md",
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "r3_official_verdict": r3["verdict"],
        "r3_official_gates": r3["gates"],
        "overall_posthoc_status": overall,
        "adopt_gs1_1b_fallback": bool(adopt_gs1_1b_fallback),
        "contact_mode_selected": "legacy_node" if adopt_gs1_1b_fallback else "pending_contact_cal_or_fallback",
        "mu00_excluded": bool(adopt_gs1_1b_fallback),
        "particle_am_status": "QUARANTINED_COAT3A1_P1_01",
        "posthoc_gates": {
            "G-R": r3["gates"]["G-R"],
            "G-L": r3["gates"]["G-L"],
            "G-A": r3["gates"]["G-A"],
            "G-B": r3["gates"]["G-B"],
            "G-theta": r3["gates"]["G-theta"],
            "G-E0": "PASS_POSTHOC" if ge0_ph["pass"] else "FAIL_POSTHOC",
            "G-S": {"MU00": gs_ph["MU00"]["status"], "MU50": gs_ph["MU50"]["status"]},
            "G-C": {
                "integral_loads_all_pass": integral_all_ok,
                "lc_jn_grid_all_pass": lc_jn_grid_ok,
                "lc_jn_dt_all_pass": lc_jn_dt_ok,
            },
        },
        "details_posthoc": {"G-E0": ge0_ph, "G-S": gs_ph, "G-C": gc_ph},
    }


def evaluate_gate_gtheta(
    hold_free_active_nodes: np.ndarray,
    dt_hf: float,
    *,
    theta_gap_deg_series: np.ndarray,
) -> dict[str, Any]:
    """G-theta (§4-4, C3R1-P204, T17): tail window last ceil(5 T1 / dt_HF) steps of HOLD_FREE must have 0 active nodes."""
    act = np.asarray(hold_free_active_nodes, dtype=int)
    n_hf = len(act)
    n_tail = int(math.ceil(5.0 * T1_BESSEL / float(dt_hf)))
    if n_hf == 0:
        return {"pass": False, "reason": "EMPTY_HOLD_FREE", "n_tail": n_tail}
    tail = act[-min(n_tail, n_hf):]
    active_tail_steps = int(np.count_nonzero(tail > 0))
    frac_tail = float(active_tail_steps) / float(len(tail))

    # recontact_steps_in_hold_free: active steps AFTER first zero-reaction step in HOLD_FREE
    zeros = np.flatnonzero(act == 0)
    if len(zeros) > 0:
        first_zero = int(zeros[0])
        recontact = int(np.count_nonzero(act[first_zero + 1:] > 0))
    else:
        recontact = n_hf

    tg = np.asarray(theta_gap_deg_series, dtype=float)
    if len(tg) >= 2:
        mid = len(tg) // 2
        d_tg = float(tg[-1] - tg[mid])
        if d_tg < -1.0:
            tg_flag = "THETA_GAP_SETTLING"
        elif d_tg > 1.0:
            tg_flag = "THETA_GAP_RISING"
        else:
            tg_flag = None
    else:
        d_tg = 0.0
        tg_flag = None

    return {
        "pass": bool(active_tail_steps == 0),
        "n_hold_free": n_hf,
        "n_tail": n_tail,
        "active_tail_steps": active_tail_steps,
        "active_step_frac_tail": frac_tail,
        "recontact_steps_in_hold_free": recontact,
        "theta_gap_end_deg": float(tg[-1]) if len(tg) else 0.0,
        "theta_gap_second_half_delta_deg": d_tg,
        "theta_gap_flag": tg_flag,
    }


def compare_stage2c_traces(old_csv: Path, new_csv: Path) -> dict[str, Any]:
    """Compare old Stage 2C vs new Stage 3A 7-disk trace CSVs across all 17 columns (G-R, T1)."""
    with old_csv.open("r", encoding="ascii", newline="") as f1, new_csv.open("r", encoding="ascii", newline="") as f2:
        r1 = list(csv.reader(f1))
        r2 = list(csv.reader(f2))
    if not r1 or not r2 or r1[0] != r2[0]:
        return {"bit_exact": False, "within_1e9": False, "n_rows_old": len(r1), "n_rows_new": len(r2), "max_rel_diff": math.inf}
    rows1, rows2 = r1[1:], r2[1:]
    if len(rows1) != len(rows2):
        return {"bit_exact": False, "within_1e9": False, "n_rows_old": len(rows1), "n_rows_new": len(rows2), "max_rel_diff": math.inf}
    bit_exact = True
    max_rel = 0.0
    for a, b in zip(rows1, rows2):
        if a != b:
            bit_exact = False
        for ci, (va, vb) in enumerate(zip(a, b)):
            if ci in (0, 3, 13, 15):
                if va != vb:
                    return {"bit_exact": False, "within_1e9": False, "n_rows_old": len(rows1), "n_rows_new": len(rows2), "max_rel_diff": math.inf}
            else:
                fa, fb = float(va), float(vb)
                if fa != fb:
                    rel = abs(fa - fb) / max(abs(fa), abs(fb), 1e-15)
                    max_rel = max(max_rel, rel)
    return {
        "bit_exact": bit_exact,
        "within_1e9": bool(max_rel <= 1e-9),
        "n_rows_old": len(rows1),
        "n_rows_new": len(rows2),
        "max_rel_diff": float(max_rel),
    }


# ---------------------------------------------------------------------------
# 4. Single-Disk Arm Stepper & 7-Disk Regression Arm Stepper
# ---------------------------------------------------------------------------

def _hash_state(x: np.ndarray, v: np.ndarray, affine: np.ndarray, elastic: np.ndarray) -> str:
    h = hashlib.sha256()
    for arr in (x, v, affine, elastic):
        h.update(np.ascontiguousarray(arr, dtype=np.float64).tobytes())
    return h.hexdigest()


def _build_single_disk_phases(arm_kind: str, dt_nominal: float) -> tuple[list[tuple[str, int, float, float, float]], float | None]:
    """Return (phases, y_b_end) where each phase is (name, n_steps, dt_ph, vxb, vyb)."""
    if arm_kind == "E0" or arm_kind == "E0t":
        n = int(math.ceil(T_E0_R3 / float(dt_nominal)))
        return [("FREE", n, T_E0_R3 / float(n), 0.0, 0.0)], None
    if arm_kind in ("B1", "B2", "FREE_TRANS"):
        n = int(math.ceil(1.0 / float(dt_nominal)))
        return [("HOLD", n, 1.0 / float(n), 0.0, 0.0)], None
    if arm_kind in ("A", "At", "D2"):
        y_end = Y_B_END_A
        up, ur = U_PINCH_A, U_REL_A
        ph_spec = [("PINCH", up / V_B, 0.0, -V_B), ("DWELL", T_DWELL, 0.0, 0.0),
                   ("RELEASE", ur / V_B, 0.0, V_B), ("HOLD_FREE", T_HOLD_FREE, 0.0, 0.0)]
    elif arm_kind == "A25":
        y_end = Y_B_END_A25
        up, ur = U_PINCH_A25, U_REL_A25
        ph_spec = [("PINCH", up / V_B, 0.0, -V_B), ("DWELL", T_DWELL, 0.0, 0.0),
                   ("RELEASE", ur / V_B, 0.0, V_B), ("HOLD_FREE", T_HOLD_FREE, 0.0, 0.0)]
    elif arm_kind == "D1":
        y_end = Y_B_END_A
        up, ur = U_PINCH_A, U_REL_A
        ph_spec = [("PINCH", up / V_B, 0.0, -V_B), ("SHEAR", U_SHEAR_D1 / V_B, V_B, 0.0),
                   ("RELEASE", ur / V_B, 0.0, V_B), ("HOLD_FREE", T_HOLD_FREE, 0.0, 0.0)]
    else:
        raise ValueError(f"Unknown arm_kind={arm_kind!r}")
    out = []
    for name, T_ph, vxb, vyb in ph_spec:
        n = int(math.ceil(T_ph / float(dt_nominal)))
        out.append((name, n, T_ph / float(n), vxb, vyb))
    return out, y_end


def run_single_disk_steps(
    engine: Any,
    *,
    arm_kind: str,
    cells: int,
    dt_nominal: float,
    mu: float = 0.5,
    w_ad: float = 0.0,
    sigma_c: float = SIGMA_C_DEFAULT,
    enable_ledger: bool = True,
    n_steps_override: int | None = None,
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    contact_mode: str = "legacy_node",
    registration: str | None = None,
    study_scope: str | None = None,
) -> dict[str, Any]:
    """Run a single-disk Stage 3A-0/3A-1 arm with exact r3 physics & optional C3-07 bilinear adhesion (W_ad > 0)."""
    if contact_mode not in VALID_CONTACT_MODES:
        raise ValueError(f"Unknown contact_mode={contact_mode!r}; expected one of {VALID_CONTACT_MODES}")
    w_ad_val = float(w_ad)
    sigma_c_val = float(sigma_c)
    if w_ad_val < 0.0:
        raise ValueError(f"w_ad must be >= 0, got {w_ad_val}")
    if w_ad_val > 0.0 and contact_mode != "legacy_node":
        raise ValueError("Stage 3A-1 W_ad > 0 requires ratified GS-1(1b) contact_mode='legacy_node' (particle_am quarantined)")
    use_part_am = (contact_mode == "particle_am")
    use_coh = (w_ad_val > 0.0)
    ts_coh = compute_cohesive_timestep(int(cells), w_ad=w_ad_val, sigma_c=sigma_c_val, dt_base=float(dt_nominal))
    dt_run = float(ts_coh["dt_eff"]) if use_coh else float(dt_nominal)
    t0 = time.monotonic()
    mat = engine.solver.model
    g = validate_lattice_cells(int(cells), require_common_100=True)
    h = 1.0 / float(g)
    nn = (g + 1) ** 2

    has_am = arm_kind not in ("E0", "E0t", "FREE_TRANS")
    has_blade = arm_kind in ("A", "At", "A25", "D1", "D2")

    if arm_kind in ("E0", "E0t", "FREE_TRANS"):
        se_c = np.array(SE_CENTER_E0, dtype=float)
        am_c = np.array(AM_CENTER, dtype=float)
    elif arm_kind in ("B1", "B2"):
        se_c = np.array(SE_CENTER_B, dtype=float)
        am_c = np.array([AM_CENTER[0], AM_CENTER[1] + 0.1 * h], dtype=float)
    else:
        se_c = np.array(SE_CENTER, dtype=float)
        am_c = np.array(AM_CENTER, dtype=float)

    x, vol = seed_single_disk_r3(se_c, cells)
    if arm_kind == "D2":
        x = rotate_points_about(x, am_c, 10.0)

    v = np.zeros_like(x)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.eye(2), affine.shape).copy()

    if arm_kind in ("E0", "E0t"):
        rate = V_B / R_SE
        v = rate * (x - se_c[None, :])
        affine = np.broadcast_to(rate * np.eye(2), affine.shape).copy()
    elif arm_kind == "B2":
        v[:, 1] = 0.5 * V_B
    elif arm_kind == "FREE_TRANS":
        v[:, 0] = 0.5 * V_B
        v[:, 1] = 0.25 * V_B

    am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)

    phases, y_b_end = _build_single_disk_phases(arm_kind, dt_run)
    if n_steps_override is not None:
        # Run first `n_steps_override` steps sequentially across phases (preserving exact dt_ph!)
        rem = int(n_steps_override)
        clipped = []
        for pname, n_ph, dt_ph, vxb, vyb in phases:
            if rem <= 0:
                break
            take = min(n_ph, rem)
            clipped.append((pname, take, dt_ph, vxb, vyb))
            rem -= take
        phases = clipped

    y_blade = float(Y_B0)
    sim_time = 0.0
    steps_done = 0

    kp_cur = apic_ke(vol, v, affine, h)
    e0_affine_ke_init = 0.5 * float(vol @ (0.25 * h * h * np.einsum("pij,pij->p", affine, affine)))
    el_cur = float(vol @ psi_fcr(elastic))
    e0_init = kp_cur + el_cur

    ke_series: list[float] = [kp_cur]
    es_plus_dxfer_series: list[float] = [e0_init]
    e_total_series: list[float] = [e0_init]
    b_moment_series: list[float] = []
    if arm_kind in ("E0", "E0t"):
        b_moment_series.append(float(np.sum(vol * np.sum((x - se_c[None, :]) * v, axis=1))))

    cum_w_b = 0.0
    max_w_b = 0.0
    cum_d_p2g = 0.0
    cum_d_g2p = 0.0
    cum_d_xfer = 0.0
    cum_d_pl = 0.0
    cum_d_c = 0.0
    cum_d_coh = 0.0
    cum_r_t = 0.0
    e_coh_cur = 0.0
    max_e_coh = 0.0
    d_coh_sign_ok = True
    contacted_particles_max = 0
    active_coh_particles_max = 0
    min_j_bn = math.inf
    if use_coh:
        coh_bmask, coh_ap = compute_boundary_set_and_area(int(cells))
        coh_contacted = np.zeros(len(x), dtype=bool)
        coh_d_max = np.zeros(len(x), dtype=float)
        coh_dmg = np.zeros(len(x), dtype=float)
    else:
        coh_bmask = None
        coh_ap = None
        coh_contacted = None
        coh_d_max = None
        coh_dmg = None
    max_pi = -math.inf
    max_abs_r = 0.0
    sum_pos_st1 = 0.0
    sum_pos_blade = 0.0
    sum_pos_st2 = 0.0
    sum_pos_am_part = 0.0
    min_d_p2g = math.inf
    min_d_g2p = math.inf
    d_xfer_sign_ok = True
    d_pl_sign_ok = True
    max_id_rel_res = 0.0
    plastic_step_count = 0
    max_dev_log_strain = 0.0

    pinch_dts: list[float] = []
    pinch_ps: list[float] = []
    dwell_ps: list[float] = []
    dwell_half_deqs: list[float] = []
    dwell_half_bin_undef = 0
    dwell_half_bin_total = 0
    dwell_half_max_left = 0
    dwell_half_max_right = 0
    dwell_half_max_kept_empty = 0
    dwell_half_undef_reasons: dict[str, int] = {}
    dwell_half_lc_theta: list[float] = []
    dwell_half_node_j: dict[int, float] = {}
    dwell_part_sum_j = 0.0
    dwell_part_sum_js = 0.0
    dwell_part_sum_js2 = 0.0
    theta_react_dwell_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    theta_gap_dwell_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    theta_react_hold_free_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    theta_gap_hold_free_end_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    theta_react_hold_free_end_comp_only_deg = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
    lc_theta_hold_free_end = 0.0
    lc_jn_hold_free_end = 0.0
    hf_tail_theta_react: dict[str, list[float]] = {"eps_half": [], "eps": [], "eps_double": []}
    hf_tail_theta_gap: dict[str, list[float]] = {"eps_half": [], "eps": [], "eps_double": []}
    hf_tail_lc_theta: list[float] = []
    hf_tail_lc_jn: list[float] = []

    peak_p_blade = 0.0
    ke_release_start = 0.0
    e_tot_release_start = 0.0
    ke_release_end = 0.0
    max_com_speed_rel_hold = 0.0
    post_dwell_history: list[dict[str, Any]] = []
    hold_free_active_nodes: list[int] = []
    hold_free_theta_gap_deg: list[float] = []
    dt_hold_free_actual = dt_nominal
    max_abs_y_blade_err = 0.0
    max_ke = kp_cur

    arm_status = "COMPLETE"
    domain_exit_info: dict[str, Any] | None = None
    stopped_early = False

    for pname, n_ph, dt_ph, vxb, vyb in phases:
        if stopped_early:
            break
        if pname == "RELEASE":
            ke_release_start = kp_cur
            e_tot_release_start = kp_cur + el_cur
        if pname == "HOLD_FREE":
            dt_hold_free_actual = dt_ph
            n_tail_hf = int(math.ceil(5.0 * T1_BESSEL / float(dt_ph)))
            hf_tail_start = max(1, n_ph - n_tail_hf + 1)
        else:
            hf_tail_start = n_ph + 1
        dwell_half_start = (n_ph // 2) + 1

        for ph_step in range(1, n_ph + 1):
            if (time.monotonic() - t0) >= float(limit_s):
                arm_status = "TIME_LIMIT"
                stopped_early = True
                break
            try:
                nodes, weights, _grad, offset = mat.stencil(x, g)
            except ValueError as exc:
                if "left supported grid" in str(exc):
                    arm_status = f"DOMAIN_EXIT_{pname}"
                    domain_exit_info = {
                        "exit_phase": pname,
                        "exit_step": steps_done + 1,
                        "exit_reason": str(exc),
                        "x_bounds": [round(float(x[:, 0].min()), 6), round(float(x[:, 0].max()), 6)],
                        "y_bounds": [round(float(x[:, 1].min()), 6), round(float(x[:, 1].max()), 6)],
                    }
                    stopped_early = True
                    break
                raise

            steps_done += 1
            sim_time += dt_ph
            if has_blade:
                if pname == "PINCH":
                    if y_b_end is not None and ph_step == n_ph and n_steps_override is None:
                        y_blade = float(y_b_end)
                    else:
                        y_blade += vyb * dt_ph
                elif pname in ("DWELL", "SHEAR"):
                    if y_b_end is not None:
                        y_blade = float(y_b_end)
                elif pname == "RELEASE":
                    y_blade += vyb * dt_ph
                if y_b_end is not None and ((pname == "PINCH" and ph_step == n_ph and n_steps_override is None) or pname in ("DWELL", "SHEAR")):
                    max_abs_y_blade_err = max(max_abs_y_blade_err, abs(y_blade - float(y_b_end)))

            # P2G (exact stage2c op order; reuse slots/mass for observation-only K_g0!)
            key, slots = np.unique(nodes.ravel(), return_inverse=True)
            slots = slots.reshape(weights.shape)
            wm = vol[:, None] * weights
            flat = slots.ravel()
            mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))

            if enable_ledger:
                tr0 = vol[:, None, None] * affine
                mp0 = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", tr0, offset)
                mom0 = np.column_stack([np.bincount(flat, weights=mp0[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                gv0 = np.divide(mom0, mass[:, None], out=np.zeros_like(mom0), where=mass[:, None] > 0.0)
                k_g0 = grid_ke(mass, gv0)
            else:
                k_g0 = 0.0

            transfer = vol[:, None, None] * (affine - dt_ph * 4.0 * g * g * mat.stress(elastic))
            mom_p = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
            mom = np.column_stack([np.bincount(flat, weights=mom_p[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
            gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
            node = key % nn
            xy = np.column_stack(np.divmod(node, g + 1)) / float(g)

            k_gf = grid_ke(mass, gv) if enable_ledger else 0.0

            # Adhesion hook (W_ad = 0 strict no-op; W_ad > 0 uses particle-level C3-07 bilinear law post-G2P)
            if has_am and not use_coh:
                apply_adhesion_hook(xy, mass, gv, am, dt_ph, g, w_ad=w_ad_val)

            # Subprojection 1: AM (grid node in legacy_node mode; deferred to post-G2P particle projection in particle_am)
            if has_am and not use_part_am:
                need_jn = (pname == "DWELL" and ph_step >= dwell_half_start) or (pname == "HOLD_FREE")
                if need_jn:
                    st1, jn1 = project_am_with_node_jn(xy, mass, gv, am, dt_ph, g, mu=mu, n_sweeps=6)
                else:
                    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, g, mu=mu, bilateral=False, n_sweeps=6)
                    jn1 = None
            else:
                st1 = {"jn_sum": 0.0, "active_nodes": 0}
                jn1 = None
            k_ga = grid_ke(mass, gv) if enable_ledger else 0.0

            # Subprojection 2: Blade
            if has_blade:
                j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt_ph, g, mu=mu)
            else:
                j_bn, j_bt = 0.0, 0.0
            min_j_bn = min(min_j_bn, float(j_bn))
            k_gb = grid_ke(mass, gv) if enable_ledger else 0.0
            w_b_step = blade_work_step(j_bn, j_bt, vxb, vyb)

            # Subprojection 3: AM (only when both AM and blade are present in legacy_node mode)
            if has_am and has_blade and not use_part_am:
                if need_jn:
                    st2, jn2 = project_am_with_node_jn(xy, mass, gv, am, dt_ph, g, mu=mu, n_sweeps=6)
                else:
                    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, g, mu=mu, bilateral=False, n_sweeps=6)
                    jn2 = None
            else:
                st2 = {"jn_sum": 0.0, "active_nodes": 0}
                jn2 = None
            k_gc = grid_ke(mass, gv) if enable_ledger else 0.0

            # G2P & constitutive update
            v, affine = g2p_step(gv, slots, weights, offset, g)
            kp_before_coh = 0.0
            w_coh_ke = 0.0
            if use_part_am:
                kp_g2p = apic_ke(vol, v, affine, h) if enable_ledger else 0.0
                if has_am:
                    st_am_p, jn_part = project_am_particle_unilateral(x, vol, v, am, dt_ph, h, mu=mu)
                else:
                    st_am_p = {"jn_sum": 0.0, "active_nodes": 0, "active_particles": 0}
                    jn_part = np.zeros(len(vol), dtype=float)
            elif use_coh and has_am:
                kp_g2p = 0.0
                st_am_p = {"jn_sum": 0.0, "active_nodes": 0, "active_particles": 0}
                jn_part = None
                kp_before_coh = apic_ke(vol, v, affine, h) if enable_ledger else 0.0
                dx_c = x - am.x[None, :]
                r_c = np.hypot(dx_c[:, 0], dx_c[:, 1])
                delta_c_cur = r_c - R_AM - 0.25 * h
                # COAT3A1-R2-P3-01: legacy_node single activation rule delta_p <= 0 on dOmega_0
                coh_contacted |= (coh_bmask & (delta_c_cur <= 0.0))
                contacted_particles_max = max(contacted_particles_max, int(np.sum(coh_contacted)))
                t_n_cur = _bilinear_traction_only(delta_c_cur, coh_contacted, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val)
                act_coh = coh_contacted & (coh_ap > 0.0) & (delta_c_cur > 0.0) & (coh_dmg < 1.0)
                active_coh_particles_max = max(active_coh_particles_max, int(np.sum(act_coh)))
                if np.any(act_coh):
                    n_c = np.divide(dx_c, r_c[:, None], out=np.zeros_like(dx_c), where=r_c[:, None] > 0.0)
                    dv_coh = -((coh_ap * t_n_cur * dt_ph) / vol)[:, None] * n_c
                    v = v + dv_coh
            else:
                kp_g2p = 0.0
                st_am_p = {"jn_sum": 0.0, "active_nodes": 0, "active_particles": 0}
                jn_part = None
            x = x + dt_ph * v
            f_trial = (np.eye(2)[None, :, :] + dt_ph * affine) @ elastic
            elastic = mat.plastic_project(f_trial)

            if not np.isfinite(x).all():
                raise ArithmeticError(f"nonfinite state in {arm_kind} c={cells} step={steps_done}")

            # Update cohesive state at x_{k+1} (symplectic Euler)
            if use_coh and has_am:
                dx_n = x - am.x[None, :]
                r_n = np.hypot(dx_n[:, 0], dx_n[:, 1])
                delta_c_next = r_n - R_AM - 0.25 * h
                coh_contacted |= (coh_bmask & (delta_c_next <= 0.0))
                contacted_particles_max = max(contacted_particles_max, int(np.sum(coh_contacted)))
                t_n_next, e_coh_next, d_coh_step, coh_d_max, coh_dmg = eval_bilinear_cohesive_step(
                    delta_c_next, coh_ap, coh_contacted, coh_d_max, coh_dmg, w_ad=w_ad_val, sigma_c=sigma_c_val
                )
                act_coh_n = coh_contacted & (coh_ap > 0.0) & (delta_c_next > 0.0) & (coh_dmg < 1.0)
                act_coh_cnt_n = int(np.sum(act_coh_n))
                intact_bonded_cnt_n = int(np.sum(coh_contacted & (coh_ap > 0.0) & (coh_dmg < 1.0)))
                active_coh_particles_max = max(active_coh_particles_max, act_coh_cnt_n)
                max_e_coh = max(max_e_coh, e_coh_next)
                if d_coh_step < -1e-12 * max(U_REF, w_ad_val * 2.0 * math.pi * R_SE):
                    d_coh_sign_ok = False
            else:
                t_n_next = None
                act_coh_n = None
                act_coh_cnt_n = 0
                intact_bonded_cnt_n = 0
                e_coh_next = 0.0
                d_coh_step = 0.0

            # Ledger update (read-only)
            kp_next = apic_ke(vol, v, affine, h)
            max_ke = max(max_ke, kp_next)
            if enable_ledger:
                psi_tr, dev_n = psi_fcr_and_dev_norm(f_trial)
                u_trial = float(vol @ psi_tr)
                el_next = float(vol @ psi_fcr(elastic))
                max_dev_log_strain = max(max_dev_log_strain, dev_n)
                d_pl_step = u_trial - el_next
                if dev_n >= DEV_STRAIN_YIELD_LIMIT or d_pl_step > 1e-14 * max(u_trial, U_REF):
                    plastic_step_count += 1
                d_p2g_step = kp_cur - k_g0
                if use_part_am:
                    d_g2p_step = k_gc - kp_g2p
                elif use_coh and has_am:
                    d_g2p_step = k_gc - kp_before_coh
                    w_coh_ke = kp_next - kp_before_coh
                else:
                    d_g2p_step = k_gc - kp_next
                w_st1 = k_ga - k_gf
                w_blade = (k_gb - k_ga) - w_b_step
                w_st2 = k_gc - k_gb
                w_am_part = (kp_next - kp_g2p) if use_part_am else 0.0
                w_proj = w_st1 + w_blade + w_st2 + w_am_part
                w_el = k_gf - k_g0
                du_tr = u_trial - el_cur
                r_t_coh = (w_coh_ke + (e_coh_next - e_coh_cur) + d_coh_step) if (use_coh and has_am) else 0.0
                r_t_step = w_el + du_tr + r_t_coh

                lhs = (kp_next + el_next + e_coh_next) - (kp_cur + el_cur + e_coh_cur)
                rhs = w_b_step + w_proj - d_p2g_step - d_g2p_step - d_pl_step - d_coh_step + r_t_step
                scale_id = (
                    abs(kp_next) + abs(el_next) + abs(e_coh_next) + abs(kp_cur) + abs(el_cur) + abs(e_coh_cur)
                    + abs(w_b_step) + abs(w_proj) + abs(d_p2g_step) + abs(d_g2p_step) + abs(d_pl_step)
                    + abs(d_coh_step) + abs(r_t_step)
                )
                if scale_id > 0.0:
                    max_id_rel_res = max(max_id_rel_res, abs(lhs - rhs) / scale_id)

                min_d_p2g = min(min_d_p2g, d_p2g_step)
                min_d_g2p = min(min_d_g2p, d_g2p_step)
                if d_p2g_step < -1e-10 * max(kp_cur, 1e-12 * U_REF) or d_g2p_step < -1e-10 * max(k_gc, 1e-12 * U_REF):
                    d_xfer_sign_ok = False
                if d_pl_step < -1e-10 * max(u_trial, U_REF):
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
                sum_pos_st1 += max(w_st1, 0.0)
                sum_pos_blade += max(w_blade, 0.0)
                sum_pos_st2 += max(w_st2, 0.0)
                sum_pos_am_part += max(w_am_part, 0.0)

                pi_now = kp_next + el_next + e_coh_next + cum_d_pl + cum_d_xfer + cum_d_coh - cum_w_b - e0_init
                r_now = kp_next + el_next + e_coh_next + cum_d_pl + cum_d_coh + cum_d_c - cum_w_b - e0_init
                max_pi = max(max_pi, pi_now)
                max_abs_r = max(max_abs_r, abs(r_now))

                kp_cur = kp_next
                el_cur = el_next
                e_coh_cur = e_coh_next
                if arm_kind in ("E0", "E0t"):
                    es_plus_dxfer_series.append(kp_cur + el_cur + cum_d_xfer)
                    e_total_series.append(kp_cur + el_cur)
                    b_moment_series.append(float(np.sum(vol * np.sum((x - se_c[None, :]) * v, axis=1))))
            else:
                kp_cur = kp_next
                e_coh_cur = e_coh_next

            if arm_kind in ("B1", "B2", "FREE_TRANS") or n_steps_override is not None:
                ke_series.append(kp_cur)

            # Blade pressure & phase observables
            p_bn = (j_bn / dt_ph) / (SIGMA_Y * D_SE)
            peak_p_blade = max(peak_p_blade, p_bn)
            if pname == "PINCH":
                pinch_dts.append(dt_ph)
                pinch_ps.append(p_bn)
            elif pname == "DWELL" and ph_step >= dwell_half_start:
                dwell_ps.append(p_bn)
                if use_part_am and jn_part is not None:
                    nz_p = np.flatnonzero(jn_part > 0.0)
                    if len(nz_p):
                        jp = jn_part[nz_p]
                        sp = float(R_AM) * np.arctan2(x[nz_p, 0] - float(am.x[0]), x[nz_p, 1] - float(am.x[1]))
                        dwell_part_sum_j += float(np.sum(jp))
                        dwell_part_sum_js += float(np.sum(jp * sp))
                        dwell_part_sum_js2 += float(np.sum(jp * sp * sp))
                    cov = compute_coverage_angles(x, am.x, R_AM, h, x, jn_part)
                else:
                    jn_tot = (jn1 if jn1 is not None else np.zeros(len(mass))) + (jn2 if jn2 is not None else np.zeros(len(mass)))
                    nz = np.flatnonzero(jn_tot > 0.0)
                    for idx_k in nz:
                        nid = int(node[idx_k])
                        dwell_half_node_j[nid] = dwell_half_node_j.get(nid, 0.0) + float(jn_tot[idx_k])
                    cov = compute_coverage_angles(x, am.x, R_AM, h, xy, jn_tot)
                dwell_half_lc_theta.append(float(cov["lc_theta"]))
                b_res = bins_delta_eq_r3(cov["phi_nodes"], cov["phi_p"], cov["delta_p"], h)
                dwell_half_bin_total += 1
                dwell_half_max_left = max(dwell_half_max_left, int(b_res["left"]))
                dwell_half_max_right = max(dwell_half_max_right, int(b_res["right"]))
                dwell_half_max_kept_empty = max(dwell_half_max_kept_empty, int(b_res["kept_empty"]))
                if b_res["defined"]:
                    dwell_half_deqs.append(float(b_res["delta_eq"]))
                else:
                    dwell_half_bin_undef += 1
                    rsn = str(b_res["reason"])
                    dwell_half_undef_reasons[rsn] = dwell_half_undef_reasons.get(rsn, 0) + 1
                if ph_step == n_ph:
                    theta_react_dwell_end_deg = cov["theta_react_deg"]
                    theta_gap_dwell_end_deg = cov["theta_gap_deg"]
            elif pname in ("RELEASE", "HOLD_FREE"):
                com_v = np.mean(v, axis=0)
                max_com_speed_rel_hold = max(max_com_speed_rel_hold, float(np.hypot(com_v[0], com_v[1])))
                am_jn_tot = float(st_am_p["jn_sum"]) if use_part_am else (float(st1["jn_sum"]) + float(st2["jn_sum"]))
                post_dwell_history.append({
                    "step": steps_done,
                    "phase": pname,
                    "time": sim_time,
                    "am_jn_sum": am_jn_tot,
                    "active_coh_particles": act_coh_cnt_n,
                    "e_coh": float(e_coh_next),
                    "intact_bonded_particles": intact_bonded_cnt_n,
                    "com_v": [float(com_v[0]), float(com_v[1])],
                    "ke": kp_cur,
                })
                if pname == "RELEASE" and ph_step == n_ph:
                    ke_release_end = kp_cur
                if pname == "HOLD_FREE":
                    act_cnt = (int(st_am_p["active_particles"]) if use_part_am else (int(st1["active_nodes"]) + int(st2["active_nodes"]))) + act_coh_cnt_n
                    hold_free_active_nodes.append(act_cnt)
                    # theta_gap(eps) for diagnostic trend
                    dx_h = x[:, 0] - float(am.x[0])
                    dy_h = x[:, 1] - float(am.x[1])
                    dp_h = np.hypot(dx_h, dy_h) - R_AM - 0.25 * h
                    mg_h = dp_h <= EPS_COV
                    if np.any(mg_h):
                        ang_h = np.arctan2(dx_h[mg_h], dy_h[mg_h])
                        hold_free_theta_gap_deg.append(math.degrees(float(np.max(ang_h) - np.min(ang_h))))
                    else:
                        hold_free_theta_gap_deg.append(0.0)

                    # COAT3A1-IMPL-P1-03: HOLD_FREE tail-window & end theta_react(eps/2, eps, 2*eps)
                    # Reactive support = compressive AM nodes (jn > 0) union active tensile cohesive particles (T_n > 0)
                    if ph_step >= hf_tail_start or ph_step == n_ph:
                        if use_part_am and jn_part is not None:
                            comp_xy = x
                            comp_w = jn_part
                        else:
                            comp_xy = xy
                            comp_w = (jn1 if jn1 is not None else np.zeros(len(mass))) + (jn2 if jn2 is not None else np.zeros(len(mass)))
                        nz_c = np.flatnonzero(comp_w > 0.0)
                        r_xys = [comp_xy[nz_c]] if len(nz_c) else []
                        r_ws = [comp_w[nz_c]] if len(nz_c) else []
                        if use_coh and has_am and act_coh_n is not None and t_n_next is not None and np.any(act_coh_n):
                            coh_w = coh_ap[act_coh_n] * t_n_next[act_coh_n] * dt_ph
                            nz_coh = coh_w > 0.0
                            if np.any(nz_coh):
                                r_xys.append(x[act_coh_n][nz_coh])
                                r_ws.append(coh_w[nz_coh])
                        if r_xys:
                            react_xy = np.vstack(r_xys)
                            react_w = np.concatenate(r_ws)
                        else:
                            react_xy = np.empty((0, 2), dtype=float)
                            react_w = np.empty(0, dtype=float)
                        cov_hf = compute_coverage_angles(x, am.x, R_AM, h, react_xy, react_w)
                        lc_jn_hf = compute_lc_jn(react_xy, react_w, am.x, R_AM) if len(react_w) else 0.0
                        for wk in ("eps_half", "eps", "eps_double"):
                            hf_tail_theta_react[wk].append(float(cov_hf["theta_react_deg"][wk]))
                            hf_tail_theta_gap[wk].append(float(cov_hf["theta_gap_deg"][wk]))
                        hf_tail_lc_theta.append(float(cov_hf["lc_theta"]))
                        hf_tail_lc_jn.append(float(lc_jn_hf))
                        if ph_step == n_ph:
                            theta_react_hold_free_end_deg = dict(cov_hf["theta_react_deg"])
                            theta_gap_hold_free_end_deg = dict(cov_hf["theta_gap_deg"])
                            cov_hf_comp = compute_coverage_angles(x, am.x, R_AM, h, comp_xy, comp_w)
                            theta_react_hold_free_end_comp_only_deg = dict(cov_hf_comp["theta_react_deg"])
                            lc_theta_hold_free_end = float(cov_hf["lc_theta"])
                            lc_jn_hold_free_end = float(lc_jn_hf)

    elapsed_s = time.monotonic() - t0
    final_shape = pilot.compute_shape_metrics(x, vol, D_SE)

    # PINCH metrics: I_pinch, P_bar_W (exact continuous supremum from Stage 2C), plus W/2 and 2W sensitivity
    i_pinch = float(np.sum(np.asarray(pinch_ps) * np.asarray(pinch_dts))) if pinch_ps else 0.0
    t_pinch_actual = float(np.sum(pinch_dts)) if pinch_dts else 0.0
    w_pinch = 0.05 * t_pinch_actual
    pbar_w = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, w_pinch) if pinch_ps else {}
    pbar_half = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 0.5 * w_pinch) if pinch_ps else {}
    pbar_dbl = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 2.0 * w_pinch) if pinch_ps else {}
    p_dwell = float(np.mean(dwell_ps)) if dwell_ps else None

    # DWELL L_c^jn and delta_eq
    if use_part_am:
        if dwell_part_sum_j > 0.0:
            s_mean_p = dwell_part_sum_js / dwell_part_sum_j
            var_s_p = max(0.0, dwell_part_sum_js2 / dwell_part_sum_j - s_mean_p * s_mean_p)
            lc_jn = math.sqrt(12.0 * var_s_p)
        else:
            lc_jn = 0.0
    elif dwell_half_node_j:
        nids = np.array(list(dwell_half_node_j.keys()), dtype=int)
        njs = np.array([dwell_half_node_j[int(nid)] for nid in nids], dtype=float)
        nxy = np.column_stack(np.divmod(nids, g + 1)) / float(g)
        lc_jn = compute_lc_jn(nxy, njs, am.x, R_AM)
    else:
        lc_jn = 0.0
    lc_theta = float(np.median(dwell_half_lc_theta)) if dwell_half_lc_theta else 0.0

    if dwell_half_bin_total > 0 and dwell_half_bin_undef * 2 <= dwell_half_bin_total and dwell_half_deqs:
        delta_eq_val: float | None = float(np.median(dwell_half_deqs))
    else:
        delta_eq_val = None

    ledger_summary = {
        "e0_init": e0_init,
        "e0_affine_ke_init": e0_affine_ke_init,
        "cum_w_b": cum_w_b,
        "max_w_b": max_w_b,
        "cum_d_p2g": cum_d_p2g,
        "cum_d_g2p": cum_d_g2p,
        "cum_D_xfer": cum_d_xfer,
        "cum_D_pl": cum_d_pl,
        "cum_D_coh": cum_d_coh,
        "e_coh_end": e_coh_cur,
        "cum_D_c": cum_d_c,
        "cum_R_t": cum_r_t,
        "max_Pi": max_pi if max_pi > -math.inf else 0.0,
        "max_abs_r": max_abs_r,
        "sum_pos_st1": sum_pos_st1,
        "sum_pos_blade": sum_pos_blade,
        "sum_pos_st2": sum_pos_st2,
        "sum_pos_am_part": sum_pos_am_part,
        "sum_pos_subproj": sum_pos_st1 + sum_pos_blade + sum_pos_st2 + sum_pos_am_part,
        "min_D_P2G": min_d_p2g if min_d_p2g < math.inf else 0.0,
        "min_D_G2P": min_d_g2p if min_d_g2p < math.inf else 0.0,
        "d_xfer_sign_ok": d_xfer_sign_ok,
        "d_pl_sign_ok": d_pl_sign_ok,
        "d_coh_sign_ok": d_coh_sign_ok,
        "max_identity_rel_residual": max_id_rel_res,
        "plastic_step_count": plastic_step_count,
        "max_dev_log_strain": max_dev_log_strain,
    }

    adhesion_summary = {
        "enabled": bool(use_coh and has_am),
        "w_ad": w_ad_val,
        "w_star": w_ad_val / (SIGMA_Y * D_SE),
        "sigma_c": sigma_c_val,
        "sigma_c_over_sigma_y": sigma_c_val / SIGMA_Y,
        "alpha_b": ALPHA_B_COH,
        "n_boundary": int(ts_coh["n_boundary"]),
        "A_p": float(ts_coh["A_p"]),
        "n_sub": int(ts_coh["n_sub"]),
        "dt_eff": float(dt_run),
        "T_coh": None if not math.isfinite(float(ts_coh["T_coh"])) else float(ts_coh["T_coh"]),
        "T_coh_over_dt_eff": None if not math.isfinite(float(ts_coh["T_coh_over_dt_eff"])) else float(ts_coh["T_coh_over_dt_eff"]),
        "contacted_particles_max": int(contacted_particles_max),
        "active_coh_particles_max": int(active_coh_particles_max),
        "ruptured_particles_end": int(np.sum(coh_dmg >= 1.0)) if (use_coh and coh_dmg is not None) else 0,
        "max_E_coh": float(max_e_coh),
        "cum_D_coh": float(cum_d_coh),
    }

    theta_react_hf_tail_med = {
        wk: (float(np.median(hf_tail_theta_react[wk])) if hf_tail_theta_react[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    theta_gap_hf_tail_med = {
        wk: (float(np.median(hf_tail_theta_gap[wk])) if hf_tail_theta_gap[wk] else 0.0)
        for wk in ("eps_half", "eps", "eps_double")
    }
    lc_theta_hf_tail_med = float(np.median(hf_tail_lc_theta)) if hf_tail_lc_theta else 0.0
    lc_jn_hf_tail_med = float(np.median(hf_tail_lc_jn)) if hf_tail_lc_jn else 0.0

    reg_val = str(registration) if registration is not None else (STAGE3A1_REGISTRATION if use_coh else REGISTRATION)
    scope_val = str(study_scope) if study_scope is not None else (STAGE3A1_STUDY_SCOPE if use_coh else STUDY_SCOPE)

    res: dict[str, Any] = {
        "registration": reg_val,
        "label": LABEL,
        "study_scope": scope_val,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "arm_kind": arm_kind,
        "contact_mode": contact_mode,
        "cells": int(cells),
        "grid": g,
        "h": h,
        "n_particles": int(len(x)),
        "dt_nominal": float(dt_nominal),
        "dt_eff": float(dt_run),
        "mu": float(mu),
        "w_ad": w_ad_val,
        "sigma_c": sigma_c_val,
        "min_j_bn": 0.0 if min_j_bn == math.inf else float(min_j_bn),
        "adhesion": adhesion_summary,
        "status": arm_status,
        "steps_done": steps_done,
        "sim_time": sim_time,
        "elapsed_s": elapsed_s,
        "ms_per_step": (1000.0 * elapsed_s / steps_done) if steps_done > 0 else 0.0,
        "y_b_end": y_b_end,
        "max_abs_y_blade_err_dwell": max_abs_y_blade_err,
        "final_state_sha256": _hash_state(x, v, affine, elastic),
        "max_ke": max_ke,
        "ke_release_start": ke_release_start,
        "e_tot_release_start": e_tot_release_start,
        "ke_release_end": ke_release_end,
        "max_com_speed_release_hold": max_com_speed_rel_hold,
        "I_pinch": i_pinch,
        "P_bar_W": pbar_w.get("max_p_blade_window_mean_over_sy"),
        "P_bar_W_half": pbar_half.get("max_p_blade_window_mean_over_sy"),
        "P_bar_W_double": pbar_dbl.get("max_p_blade_window_mean_over_sy"),
        "P_dwell": p_dwell,
        "peak_p_blade_step": peak_p_blade,
        "L_c_jn": lc_jn,
        "L_c_theta": lc_theta,
        "delta_eq": delta_eq_val,
        "delta_eq_over_h": (delta_eq_val / h) if delta_eq_val is not None else None,
        "delta_eq_bin_diag": {
            "n_steps_total": dwell_half_bin_total,
            "n_steps_undef": dwell_half_bin_undef,
            "max_left": dwell_half_max_left,
            "max_right": dwell_half_max_right,
            "max_kept_empty": dwell_half_max_kept_empty,
            "undef_reasons": dwell_half_undef_reasons,
        },
        "theta_react_dwell_end_deg": theta_react_dwell_end_deg,
        "theta_gap_dwell_end_deg": theta_gap_dwell_end_deg,
        "theta_react_hold_free_end_deg": theta_react_hold_free_end_deg,
        "theta_gap_hold_free_end_deg": theta_gap_hold_free_end_deg,
        "theta_react_hold_free_end_comp_only_deg": theta_react_hold_free_end_comp_only_deg,
        "theta_react_hold_free_tail_median_deg": theta_react_hf_tail_med,
        "theta_gap_hold_free_tail_median_deg": theta_gap_hf_tail_med,
        "L_c_theta_hold_free_end": lc_theta_hold_free_end,
        "L_c_jn_hold_free_end": lc_jn_hold_free_end,
        "L_c_theta_hold_free_tail_median": lc_theta_hf_tail_med,
        "L_c_jn_hold_free_tail_median": lc_jn_hf_tail_med,
        "theta_react_hold_free_definition": "compressive_am_nodes_union_active_cohesive_particles",
        "final_shape": {k: float(val) for k, val in final_shape.items()},
        "separation": classify_separation_from_history(post_dwell_history, status=arm_status, domain_exit_info=domain_exit_info),
        "domain_exit_info": domain_exit_info,
        "ledger_summary": ledger_summary,
    }

    # Gate evaluations per arm
    if arm_kind in ("E0", "E0t"):
        dt_e = phases[0][2]
        ge0_win = evaluate_ge0_windows(np.asarray(es_plus_dxfer_series), dt_e, e0_init=e0_init)
        ge0_per = evaluate_ge0_period_fft(np.asarray(b_moment_series), dt_e, tol=h / R_SE)
        e_arr = np.asarray(e_total_series, dtype=float)
        max_rel_e_r0 = float(np.max(np.abs(e_arr - e0_init)) / e0_init) if e0_init > 0.0 else math.inf
        ga_e0 = (plastic_step_count == 0) and (max_dev_log_strain < DEV_STRAIN_YIELD_LIMIT)
        na_e0 = d_xfer_sign_ok
        # 12c period is record-only per §4-4 G-E0 (ra)
        period_required = (cells != 12) or (arm_kind == "E0t")
        res["gate_GE0"] = {
            "pass": bool(ga_e0 and na_e0 and ge0_win["pass"] and (ge0_per["pass"] if period_required else True)),
            "ga_no_plastic": ga_e0,
            "na_xfer_sign": na_e0,
            "da_windows": ge0_win,
            "ra_period_fft": ge0_per,
            "period_required": period_required,
            "diag_max_abs_E_minus_E0_rel": max_rel_e_r0,
            "diag_D_xfer_over_E0": (cum_d_xfer / e0_init) if e0_init > 0.0 else None,
        }
    else:
        res["gate_GL"] = evaluate_gate_gl(ledger_summary, is_arm_b=(arm_kind in ("B1", "B2")))

    if arm_kind in ("A", "At", "A25") and n_steps_override is None:
        res["gate_GA"] = evaluate_gate_ga(res)
        res["gate_Gtheta"] = evaluate_gate_gtheta(
            np.asarray(hold_free_active_nodes, dtype=int),
            dt_hold_free_actual,
            theta_gap_deg_series=np.asarray(hold_free_theta_gap_deg, dtype=float),
        )

    if arm_kind in ("B1", "B2", "FREE_TRANS") or n_steps_override is not None:
        res["ke_series"] = ke_series

    return res


def run_regression_7disk_arm(
    engine: Any,
    arm_id: str,
    *,
    contact: str = "F",
    pinch_frac: float = 0.25,
    shear_over_d: float = 1.20,
    mu: float = 0.5,
    seed: int = 202,
    cells: int = 12,
    dt_scale: float = 1.0,
    w_ad: float = 0.0,
    enable_ledger: bool = True,
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    out: Path,
    n_steps_override: int | None = None,
) -> dict[str, Any]:
    """Run 7-disk regression arm (G-R) through Stage 3A module with W_ad=0 hook, ledger, & per-disk separation (T1)."""
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    contract = s2c._expected_arm_contract(
        contact=contact,
        pinch_frac=pinch_frac,
        shear_over_d=shear_over_d,
        mu=mu,
        seed=seed,
        cells=cells,
        dt_scale=dt_scale,
        x_shift_phys=s2c.X_SHIFT_PHYS,
        schedule_mode="stage2c_exact",
        limit_s=limit_s,
        engine=engine,
        n_steps_override=n_steps_override,
    )
    t0 = time.monotonic()
    mat = engine.solver.model
    grid = int(contract["grid"])
    h = 1.0 / float(grid)
    sigma_y = 0.04 * mat.E
    v_blade = float(contract["v_blade"])
    am_center = contract["am_center"].copy()
    se_centers = contract["se_centers0"].copy()
    am = pilot.RigidDisk(x=am_center.copy(), v=np.zeros(2, dtype=float), theta=0.0, omega=0.0, radius=R_AM, mass=math.inf, inertia=math.inf)

    single_field = contact == "S"
    floor = engine.fresh(s2c.driver.FLOOR_PATH, f"s3a_reg_floor_{arm_id}_{os.getpid()}_{time.time_ns()}")
    x, se_ids, volume = cl.seed_cluster_disks(se_centers, R_SE, grid)
    v = np.zeros_like(x)
    affine = np.zeros((len(x), 2, 2), dtype=float)
    elastic = np.broadcast_to(np.eye(2), affine.shape).copy()
    fields = np.zeros_like(se_ids) if single_field else se_ids.copy()
    boundary = cl.build_cluster_boundary(floor, x, se_ids, se_centers, R_SE, single_field)
    projector = None
    if not single_field:
        kernel = engine.fresh(s2c.driver.KERNEL_PATH, f"s3a_reg_kern_{arm_id}_{os.getpid()}_{time.time_ns()}")
        projector = engine.gap.GapProjector(kernel)

    obs_w_phys = float(contract["obs_width_phys"])
    obs_w_grid = float(contract["obs_width_grid"])
    n_disks = len(se_centers)

    def diag_metrics():
        sh_all = pilot.compute_shape_metrics(x, volume, D_SE)
        g_ars, g_dmins = [], []
        for b in range(n_disks):
            sh_b = pilot.compute_shape_metrics(x[se_ids == b], volume[se_ids == b], D_SE)
            g_ars.append(float(sh_b["aspect_ratio"]))
            g_dmins.append(float(sh_b["d_minor"]))
        cov_phys, _ = s2c._compute_conformal_arc_deg_width(x, am.x, am.radius, obs_w_phys)
        nt_phys = s2c._count_se_touch_width(x, se_ids, n_disks, am.x, am.radius, obs_w_phys)
        cov_grid, _ = s2c._compute_conformal_arc_deg_width(x, am.x, am.radius, obs_w_grid)
        nt_grid = s2c._count_se_touch_width(x, se_ids, n_disks, am.x, am.radius, obs_w_grid)
        return float(sh_all["aspect_ratio"]), float(np.mean(g_ars)), float(np.mean(g_dmins)), float(cov_phys), int(nt_phys), float(cov_grid), int(nt_grid)

    cl_ar0, gr_ar0, d_minor0, cov_phys0, nt_phys0, cov_grid0, nt_grid0 = diag_metrics()
    y_blade = float(contract["y_blade0"])
    x_blade_disp = 0.0
    sim_time = 0.0
    steps_done = 0
    nn = (grid + 1) ** 2

    phases = [("PINCH", int(contract["n_pinch"]), float(contract["dt_pinch"]), 0.0, -v_blade)]
    if int(contract["n_shear"]) > 0:
        phases.append(("SHEAR", int(contract["n_shear"]), float(contract["dt_shear"]), v_blade, 0.0))
    phases.append(("RELEASE", int(contract["n_rel"]), float(contract["dt_rel"]), 0.0, v_blade))
    if int(contract["n_hold"]) > 0:
        phases.append(("HOLD_FREE", int(contract["n_hold"]), float(contract["dt_hold"]), 0.0, 0.0))

    arm_status = "COMPLETE"
    domain_exit_info = None
    stopped_early = False
    per_disk_hist: list[list[dict[str, Any]]] = [[] for _ in range(n_disks)]
    cum_w_b = 0.0
    cum_d_xfer = 0.0
    cum_d_pl = 0.0
    sum_pos_subproj = 0.0
    kp_cur = apic_ke(volume, v, affine, h)
    el_cur = float(volume @ psi_fcr(elastic))
    e0_init = kp_cur + el_cur
    max_pi = -math.inf

    trace_path = out / "trace.csv"
    with trace_path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(s2c.STAGE2C_COLS)
        w.writerow([0, 0.0, 0.0, "INITIAL", y_blade, 0.0, 0.0, 0.0, 0.0, cl_ar0, gr_ar0, d_minor0, cov_phys0, nt_phys0, cov_grid0, nt_grid0, 0.0])

        for phase, n_ph, dt_ph, vxb, vyb in phases:
            if stopped_early:
                break
            for _ in range(1, n_ph + 1):
                if (time.monotonic() - t0) >= float(limit_s):
                    arm_status = "TIME_LIMIT"
                    stopped_early = True
                    break
                try:
                    nodes, weights, gradient, offset = mat.stencil(x, grid)
                except ValueError as exc:
                    if "left supported grid" in str(exc):
                        arm_status = f"DOMAIN_EXIT_{phase}"
                        domain_exit_info = {
                            "exit_phase": phase,
                            "exit_step": steps_done + 1,
                            "exit_reason": str(exc),
                            "x_bounds": [round(float(x[:, 0].min()), 6), round(float(x[:, 0].max()), 6)],
                            "y_bounds": [round(float(x[:, 1].min()), 6), round(float(x[:, 1].max()), 6)],
                        }
                        stopped_early = True
                        break
                    raise

                steps_done += 1
                sim_time += dt_ph
                y_blade += vyb * dt_ph
                x_blade_disp += vxb * dt_ph

                # EXACT Stage 2C P2G order (bit-exact!)
                key, slots = np.unique((fields[:, None] * nn + nodes).ravel(), return_inverse=True)
                slots = slots.reshape(weights.shape)
                wm = volume[:, None] * weights
                transfer = volume[:, None, None] * (affine - dt_ph * 4.0 * grid * grid * mat.stress(elastic))
                momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
                flat = slots.ravel()
                mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
                mom = np.column_stack([np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                grad = np.column_stack([np.bincount(flat, weights=(-volume[:, None] * gradient[:, :, d]).ravel(), minlength=len(key)) for d in range(2)])
                gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
                node = key % nn
                xy = np.column_stack(np.divmod(node, grid + 1)) / float(grid)

                if enable_ledger:
                    tr0 = volume[:, None, None] * affine
                    mp0 = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", tr0, offset)
                    mom0 = np.column_stack([np.bincount(flat, weights=mp0[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                    gv0 = np.divide(mom0, mass[:, None], out=np.zeros_like(mom0), where=mass[:, None] > 0.0)
                    k_g0 = grid_ke(mass, gv0)
                else:
                    k_g0 = 0.0

                wall = boundary.bind(x, weights, offset, slots, grid, 0.05, dt_ph)
                if projector is not None:
                    cnt = np.bincount(se_ids, minlength=n_disks)
                    cur_c = np.column_stack([np.bincount(se_ids, weights=x[:, d], minlength=n_disks) / cnt for d in range(2)])
                    projector.project(boundary, dt_ph, key // nn, node, mass, grad, gv, cur_c, mu)

                k_gf = grid_ke(mass, gv) if enable_ledger else 0.0
                apply_adhesion_hook(xy, mass, gv, am, dt_ph, grid, w_ad=w_ad)

                gv_pre1 = gv.copy() if phase in ("RELEASE", "HOLD_FREE") else None
                st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, grid, mu=mu, bilateral=False, n_sweeps=6)
                k_ga = grid_ke(mass, gv) if enable_ledger else 0.0
                j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt_ph, grid, mu=mu)
                k_gb = grid_ke(mass, gv) if enable_ledger else 0.0
                gv_pre2 = gv.copy() if phase in ("RELEASE", "HOLD_FREE") else None
                st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, grid, mu=mu, bilateral=False, n_sweeps=6)
                k_gc = grid_ke(mass, gv) if enable_ledger else 0.0

                vel_s = gv[slots]
                v = np.einsum("pq,pqi->pi", weights, vel_s)
                affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
                x = x + dt_ph * v
                f_trial = (np.eye(2) + dt_ph * affine) @ elastic
                elastic = mat.plastic_project(f_trial)
                wall.transport(gv)

                if enable_ledger:
                    w_b_step = blade_work_step(j_bn, j_bt, vxb, vyb)
                    kp_next = apic_ke(volume, v, affine, h)
                    u_trial = float(volume @ psi_fcr(f_trial))
                    el_next = float(volume @ psi_fcr(elastic))
                    cum_w_b += w_b_step
                    cum_d_xfer += (kp_cur - k_g0) + (k_gc - kp_next)
                    cum_d_pl += (u_trial - el_next)
                    sum_pos_subproj += max(k_ga - k_gf, 0.0) + max((k_gb - k_ga) - w_b_step, 0.0) + max(k_gc - k_gb, 0.0)
                    max_pi = max(max_pi, kp_next + el_next + cum_d_pl + cum_d_xfer - cum_w_b - e0_init)
                    kp_cur, el_cur = kp_next, el_next

                if phase in ("RELEASE", "HOLD_FREE") and gv_pre1 is not None and gv_pre2 is not None:
                    dv_am = (gv - gv_pre2) + (gv_pre1 * 0.0)  # track per-field AM contact reaction
                    fid_arr = key // nn
                    # Also include st1 impulse magnitude per disk field
                    for b in range(n_disks):
                        m_b = se_ids == b
                        com_vb = np.mean(v[m_b], axis=0)
                        ke_b = apic_ke(volume[m_b], v[m_b], affine[m_b], h)
                        f_mask = (fid_arr == b) if not single_field else np.ones(len(key), dtype=bool)
                        jn_b = float(np.sum(np.hypot(dv_am[f_mask, 0], dv_am[f_mask, 1]) * mass[f_mask]))
                        per_disk_hist[b].append({
                            "step": steps_done, "phase": phase, "time": sim_time,
                            "am_jn_sum": jn_b, "com_v": [float(com_vb[0]), float(com_vb[1])], "ke": ke_b,
                        })

                p_bn = (j_bn / dt_ph) / (sigma_y * D_SE * 3.0)
                p_bt = (j_bt / dt_ph) / (sigma_y * D_SE * 3.0)
                f_amn = ((st1["jn_sum"] + st2["jn_sum"]) / dt_ph) / (sigma_y * D_SE * 3.0)
                cl_ar, gr_ar, dmin_now, cov_p, nt_p, cov_g, nt_g = diag_metrics()
                ke_se = 0.5 * float(volume @ np.einsum("pi,pi->p", v, v))
                w.writerow([steps_done, sim_time, dt_ph, phase, y_blade, x_blade_disp / D_SE, p_bn, p_bt, f_amn, cl_ar, gr_ar, dmin_now, cov_p, nt_p, cov_g, nt_g, ke_se])

    per_disk_sep = [
        classify_separation_from_history(per_disk_hist[b], status=arm_status, domain_exit_info=domain_exit_info)
        for b in range(n_disks)
    ]
    return {
        "registration": REGISTRATION,
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "arm_id": arm_id,
        "status": arm_status,
        "steps_done": steps_done,
        "elapsed_s": time.monotonic() - t0,
        "domain_exit_info": domain_exit_info,
        "trace_sha256": hashlib.sha256(trace_path.read_bytes()).hexdigest(),
        "per_disk_separation": per_disk_sep,
        "ledger_diag": {"cum_w_b": cum_w_b, "cum_D_xfer": cum_d_xfer, "cum_D_pl": cum_d_pl, "max_Pi": max_pi, "sum_pos_subproj": sum_pos_subproj},
    }


# ---------------------------------------------------------------------------
# 5. 40-Run Specification, Full Evaluation, Receipts, and CLI (§4-2, §4-4, §5)
# ---------------------------------------------------------------------------

def build_stage3a0_specs(limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Build exact 40 preregistered Stage 3A-0 r3 runs sorted LPT (longest first)."""
    dt36 = dt_cfl(36)
    dt24 = dt_cfl(24)
    specs: list[dict[str, Any]] = []

    def add(arm_id: str, group: str, kind: str, cells: int, dt_nom: float, mu: float, extra: dict[str, Any] | None = None):
        work = (cells ** 2) * (1.0 / dt_nom) * (7.0 if group == "R" else 1.0)
        d = {
            "arm_id": arm_id, "group": group, "arm_kind": kind, "cells": cells,
            "dt_nominal": dt_nom, "mu": mu, "limit_s": float(limit_s), "_work": work,
        }
        if extra:
            d.update(extra)
        specs.append(d)

    # R (4 runs = 2 pairs old vs new)
    for tag, pf, mu in (("MU00_PF40", 0.40, 0.0), ("MU50_PF25", 0.25, 0.5)):
        c2c_id = f"C2C_F_S202_C12_{tag.split('_')[0]}_DT10_{tag.split('_')[1]}"
        add(f"R_OLD_{tag}", "R", "R_OLD", 12, dt_cfl(12), mu, {"pinch_frac": pf, "c2c_arm_id": c2c_id, "pair_key": tag})
        add(f"R_NEW_{tag}", "R", "R_NEW", 12, dt_cfl(12), mu, {"pinch_frac": pf, "c2c_arm_id": c2c_id, "pair_key": tag})

    # E0 (4 runs) & E0t (3 runs)
    for c in (12, 18, 24, 36):
        add(f"E0_C{c:02d}_DT36", "E0", "E0", c, dt36, 0.0)
    for dtag, dsc in (("DT10", 1.0), ("DT05", 0.5), ("DT025", 0.25)):
        add(f"E0t_C24_{dtag}", "E0t", "E0t", 24, dt24 * dsc, 0.0, {"dt_tag": dtag})

    # A (8 runs) & At (6 runs) & A25 (3 runs)
    for c in (12, 18, 24, 36):
        for mu, mtag in ((0.0, "MU00"), (0.5, "MU50")):
            add(f"A_C{c:02d}_{mtag}_DT36", "A", "A", c, dt36, mu)
    for dtag, dsc in (("DT10", 1.0), ("DT05", 0.5), ("DT025", 0.25)):
        for mu, mtag in ((0.0, "MU00"), (0.5, "MU50")):
            add(f"At_C24_{mtag}_{dtag}", "At", "At", 24, dt24 * dsc, mu, {"dt_tag": dtag})
    for c in (18, 24, 36):
        add(f"A25_C{c:02d}_MU50_DT36", "A25", "A25", c, dt36, 0.5)

    # B (4 runs)
    for c in (12, 24):
        add(f"B1_C{c:02d}_STATIC", "B", "B1", c, dt_cfl(c), 0.0)
        add(f"B2_C{c:02d}_UPWARD", "B", "B2", c, dt_cfl(c), 0.0)

    # D1 (4 runs) & D2 (4 runs)
    for c in (12, 24):
        for mu, mtag in ((0.0, "MU00"), (0.5, "MU50")):
            add(f"D1_C{c:02d}_{mtag}_DT24", "D1", "D1", c, dt24, mu)
            add(f"D2_C{c:02d}_{mtag}_DT24", "D2", "D2", c, dt24, mu)

    assert len(specs) == 40, f"expected 40 runs, got {len(specs)}"
    specs.sort(key=lambda s: (-s["_work"], s["arm_id"]))
    for s in specs:
        s.pop("_work", None)
    return specs


def build_contact_cal_6arm_specs(limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Pre-Stage 3A-1 6-arm particle-AM contact calibration check matrix (GS-1(1a): 18/24/36c x MU00/MU50, W_ad=0)."""
    dt36 = dt_cfl(36)
    specs: list[dict[str, Any]] = []
    for c in (36, 24, 18):
        for mu, mtag in ((0.5, "MU50"), (0.0, "MU00")):
            specs.append({
                "arm_id": f"CC_A_C{c:02d}_{mtag}_DT36",
                "group": "CC",
                "arm_kind": "A",
                "contact_mode": "particle_am",
                "cells": c,
                "dt_nominal": dt36,
                "mu": mu,
                "w_ad": 0.0,
                "limit_s": float(limit_s),
            })
    assert len(specs) == 6, f"expected 6 contact-cal runs, got {len(specs)}"
    return specs


def build_stage3a1_specs(limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Ratified Stage 3A-1 11-arm W_ad sweep matrix (GS-1(1b) legacy_node, MU50 only, dt_eff <= T_coh/20)."""
    dt36 = dt_cfl(36)
    specs: list[dict[str, Any]] = []

    def _add(arm_id: str, group: str, cells: int, dt_base: float, w_star: float, sc_ratio: float) -> None:
        w_ad = float(w_star) * SIGMA_Y * D_SE
        sigma_c = float(sc_ratio) * SIGMA_Y
        ts = compute_cohesive_timestep(cells, w_ad=w_ad, sigma_c=sigma_c, dt_base=dt_base)
        specs.append({
            "arm_id": arm_id,
            "group": group,
            "arm_kind": "A",
            "contact_mode": "legacy_node",
            "registration": STAGE3A1_REGISTRATION,
            "study_scope": STAGE3A1_STUDY_SCOPE,
            "cells": int(cells),
            "dt_nominal": float(dt_base),
            "dt_eff": float(ts["dt_eff"]),
            "n_sub": int(ts["n_sub"]),
            "T_coh_over_dt_eff": float(ts["T_coh_over_dt_eff"]),
            "mu": 0.5,
            "w_star": float(w_star),
            "w_ad": w_ad,
            "sigma_c_over_sigma_y": float(sc_ratio),
            "sigma_c": sigma_c,
            "limit_s": float(limit_s),
        })

    # 1) Primary W* sweep (6 arms @ 36c, MU50, sigma_c = 0.5*sigma_y)
    for w_star, tag in (
        (0.0, "W0"),
        (1e-4, "W1e4"),
        (3e-4, "W3e4"),
        (1e-3, "W1e3"),
        (3e-3, "W3e3"),
        (1e-2, "W1e2"),
    ):
        _add(f"S3A1_C36_MU50_{tag}_SC05", "PRIMARY_SWEEP", 36, dt36, w_star, 0.5)

    # 2) Strength-insensitivity 2x sigma_c pairs (2 arms @ 36c, MU50, sigma_c = 1.0*sigma_y)
    for w_star, tag in ((1e-3, "W1e3"), (3e-3, "W3e3")):
        _add(f"S3A1_C36_MU50_{tag}_SC10", "SIGMA_C_PAIR", 36, dt36, w_star, 1.0)

    # 3) Grid & dt convergence check at representative transition point W*=3e-3 (3 arms)
    _add("S3A1_C18_MU50_W3e3_SC05", "GRID_DT_CHECK", 18, dt36, 3e-3, 0.5)
    _add("S3A1_C24_MU50_W3e3_SC05", "GRID_DT_CHECK", 24, dt36, 3e-3, 0.5)
    _add("S3A1_C24_MU50_W3e3_SC05_DT2", "GRID_DT_CHECK", 24, 0.5 * dt36, 3e-3, 0.5)

    assert len(specs) == 11, f"expected 11 Stage 3A-1 runs, got {len(specs)}"
    return specs


def evaluate_stage3a1_suite(arm_results: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Evaluate all 5 preregistered Stage 3A-1 gates (G1-NEG, G1-LEDGER, G1-SIGMA, G1-H, G1-MONO) fail-closed."""
    specs = build_stage3a1_specs()
    spec_by_id = {sp["arm_id"]: sp for sp in specs}
    req_ids = [sp["arm_id"] for sp in specs]
    missing = [aid for aid in req_ids if aid not in arm_results]
    if missing:
        return {
            "registration": STAGE3A1_REGISTRATION,
            "label": LABEL,
            "study_scope": STAGE3A1_STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "verdict": "3A1_HOLD",
            "reason": "MISSING_ARMS",
            "missing_arms": missing,
            "gates": {
                "G1-NEG": False,
                "G1-LEDGER": False,
                "G1-SIGMA": False,
                "G1-H": False,
                "G1-MONO": False,
            },
        }

    # Check statuses and spec consistency
    valid_statuses = {
        "COMPLETE",
        "DOMAIN_EXIT_PINCH",
        "DOMAIN_EXIT_DWELL",
        "DOMAIN_EXIT_RELEASE",
        "DOMAIN_EXIT_HOLD_FREE",
    }
    bad_status = [aid for aid in req_ids if arm_results[aid].get("status") not in valid_statuses]

    # COAT3A1-IMPL2-P2-02: fail-closed spec <-> receipt verification across all 11 arms
    bad_spec_arms: dict[str, list[str]] = {}
    for aid in req_ids:
        r = arm_results[aid]
        sp = spec_by_id[aid]
        errs: list[str] = []
        if r.get("cells") is None or int(r["cells"]) != int(sp["cells"]):
            errs.append(f"cells:{r.get('cells')}!={sp['cells']}")
        if r.get("mu") is None or not math.isfinite(float(r["mu"])) or abs(float(r["mu"]) - float(sp["mu"])) > 1e-12:
            errs.append(f"mu:{r.get('mu')}!={sp['mu']}")
        if r.get("w_ad") is None or not math.isfinite(float(r["w_ad"])) or abs(float(r["w_ad"]) - float(sp["w_ad"])) > 1e-15 * max(1.0, abs(float(sp["w_ad"]))):
            errs.append(f"w_ad:{r.get('w_ad')}!={sp['w_ad']}")
        if r.get("sigma_c") is None or not math.isfinite(float(r["sigma_c"])) or abs(float(r["sigma_c"]) - float(sp["sigma_c"])) > 1e-15 * max(1.0, abs(float(sp["sigma_c"]))):
            errs.append(f"sigma_c:{r.get('sigma_c')}!={sp['sigma_c']}")
        if str(r.get("contact_mode")) != str(sp["contact_mode"]):
            errs.append(f"contact_mode:{r.get('contact_mode')}!={sp['contact_mode']}")
        adh = r.get("adhesion") if isinstance(r.get("adhesion"), dict) else {}
        if adh.get("n_sub") is None or int(adh["n_sub"]) != int(sp["n_sub"]):
            errs.append(f"n_sub:{adh.get('n_sub')}!={sp['n_sub']}")
        if r.get("dt_eff") is None or not math.isfinite(float(r["dt_eff"])) or abs(float(r["dt_eff"]) - float(sp["dt_eff"])) > 1e-15 * max(1.0, abs(float(sp["dt_eff"]))):
            errs.append(f"dt_eff:{r.get('dt_eff')}!={sp['dt_eff']}")
        if errs:
            bad_spec_arms[aid] = errs

    # G1-NEG (W*=0 negative control; COAT3A1-IMPL2-P2-01 JSON-safe guard for missing/None)
    r_w0 = arm_results["S3A1_C36_MU50_W0_SC05"]
    w0_cat = r_w0.get("separation", {}).get("outcome_category")
    w0_gth = bool(r_w0.get("gate_Gtheta", {}).get("pass", False))
    w0_th_dict = r_w0.get("theta_react_hold_free_end_deg")
    w0_th_raw = w0_th_dict.get("eps") if isinstance(w0_th_dict, dict) else None
    try:
        w0_th_val = float(w0_th_raw) if w0_th_raw is not None else math.inf
    except (TypeError, ValueError):
        w0_th_val = math.inf
    w0_th_json: float | None = w0_th_val if math.isfinite(w0_th_val) else None
    g1_neg_ok = bool((w0_cat in ("SEPARATED", "DOMAIN_EXIT")) and w0_gth and (w0_th_json == 0.0))

    # G1-LEDGER (all 11 arms: extended G-L + blade adhesion 0 + spec match)
    gl_per_arm = {}
    g1_ledger_ok = (not bad_status) and (not bad_spec_arms)
    for aid in req_ids:
        r = arm_results[aid]
        ls = r.get("ledger_summary")
        gl = evaluate_gate_gl(ls, is_arm_b=False) if isinstance(ls, dict) else {"pass": False, "reason": "MISSING_LEDGER"}
        jbn_ok = float(r.get("min_j_bn", -1.0)) >= 0.0
        spec_ok = aid not in bad_spec_arms
        arm_ok = bool(gl.get("pass") and jbn_ok and spec_ok)
        gl_per_arm[aid] = {"pass": arm_ok, "gate_GL": gl, "min_j_bn_ok": jbn_ok, "spec_ok": spec_ok}
        g1_ledger_ok = g1_ledger_ok and arm_ok

    # G1-SIGMA (2x sigma_c pairs at W*=1e-3, 3e-3; anti-forgery check on actual sigma_c)
    sigma_pairs = {}
    g1_sigma_ok = True
    for tag in ("W1e3", "W3e3"):
        id05 = f"S3A1_C36_MU50_{tag}_SC05"
        id10 = f"S3A1_C36_MU50_{tag}_SC10"
        r05, r10 = arm_results[id05], arm_results[id10]
        sc05_ok = abs(float(r05.get("sigma_c", -1.0)) - spec_by_id[id05]["sigma_c"]) <= 1e-12
        sc10_ok = abs(float(r10.get("sigma_c", -1.0)) - spec_by_id[id10]["sigma_c"]) <= 1e-12
        cat05 = r05.get("separation", {}).get("outcome_category")
        cat10 = r10.get("separation", {}).get("outcome_category")
        th05 = r05.get("theta_react_hold_free_end_deg", {}).get("eps")
        th10 = r10.get("theta_react_hold_free_end_deg", {}).get("eps")
        if th05 is None or th10 is None:
            dth = math.inf
            th_ok = False
        else:
            dth = abs(float(th10) - float(th05))
            th_ok = dth <= 2.0
        ok_p = bool(sc05_ok and sc10_ok and (cat05 == cat10) and th_ok)
        sigma_pairs[tag] = {
            "pass": ok_p,
            "sigma_c_verified": bool(sc05_ok and sc10_ok),
            "cat_sc05": cat05,
            "cat_sc10": cat10,
            "delta_theta_deg": None if not math.isfinite(dth) else dth,
        }
        g1_sigma_ok = g1_sigma_ok and ok_p

    # G1-H (24c vs 36c at W*=3e-3, SC05)
    r24 = arm_results["S3A1_C24_MU50_W3e3_SC05"]
    r36 = arm_results["S3A1_C36_MU50_W3e3_SC05"]
    c24 = r24.get("separation", {}).get("outcome_category")
    c36 = r36.get("separation", {}).get("outcome_category")
    th24 = r24.get("theta_react_hold_free_end_deg", {}).get("eps")
    th36 = r36.get("theta_react_hold_free_end_deg", {}).get("eps")
    if th24 is None or th36 is None:
        dh = math.inf
        g1_h_ok = False
    else:
        dh = abs(float(th36) - float(th24))
        g1_h_ok = bool((c24 == c36) and (dh <= 3.0))

    # G1-MONO (primary 6 arms W* ascending; all 3 widths non-decreasing within 1 deg + transition observed)
    prim_ids = [
        "S3A1_C36_MU50_W0_SC05",
        "S3A1_C36_MU50_W1e4_SC05",
        "S3A1_C36_MU50_W3e4_SC05",
        "S3A1_C36_MU50_W1e3_SC05",
        "S3A1_C36_MU50_W3e3_SC05",
        "S3A1_C36_MU50_W1e2_SC05",
    ]
    mono_widths: dict[str, bool] = {}
    for wk in ("eps_half", "eps", "eps_double"):
        vals = [arm_results[aid].get("theta_react_hold_free_end_deg", {}).get(wk) for aid in prim_ids]
        if any(v is None for v in vals):
            mono_widths[wk] = False
        else:
            fvals = [float(v) for v in vals]
            mono_widths[wk] = all(fvals[i + 1] >= fvals[i] - 1.0 for i in range(len(fvals) - 1))
    prim_cats = [arm_results[aid].get("separation", {}).get("outcome_category") for aid in prim_ids]
    transition_obs = (prim_cats[0] in ("SEPARATED", "DOMAIN_EXIT")) and any(c == "ATTACHED" for c in prim_cats[1:])
    # COAT3A1-IMPL2-P3-01: once ATTACHED appears along ascending W*, later higher W* may not revert
    seen_attached = False
    cat_mono = True
    for c_cat in prim_cats:
        if c_cat == "ATTACHED":
            seen_attached = True
        elif seen_attached:
            cat_mono = False
            break
    g1_mono_ok = bool(all(mono_widths.values()) and transition_obs and cat_mono)

    # Dual Lambda_jn / Lambda_theta reporting per C3R1-P302 / GC-1(2b)
    lambda_table = {}
    for aid in req_ids:
        r = arm_results[aid]
        w_ad_a = float(r.get("w_ad", 0.0))
        u_el = float(r.get("e_tot_release_start", 0.0))
        lc_jn_a = float(r.get("L_c_jn", 0.0))
        lc_th_a = float(r.get("L_c_theta", 0.0))
        lambda_table[aid] = {
            "outcome_category": r.get("separation", {}).get("outcome_category"),
            "Lambda_jn": (w_ad_a * lc_jn_a / u_el) if u_el > 0.0 else None,
            "Lambda_theta": (w_ad_a * lc_th_a / u_el) if u_el > 0.0 else None,
            "L_c_theta_over_L_c_jn": (lc_th_a / lc_jn_a) if lc_jn_a > 0.0 else None,
            "theta_react_hold_free_end_deg": r.get("theta_react_hold_free_end_deg"),
        }

    gates = {
        "G1-NEG": g1_neg_ok,
        "G1-LEDGER": g1_ledger_ok,
        "G1-SIGMA": g1_sigma_ok,
        "G1-H": g1_h_ok,
        "G1-MONO": g1_mono_ok,
    }
    if all(gates.values()):
        verdict = "3A1_PASS"
    elif (not transition_obs) and cat_mono and all(gates[k] for k in ("G1-NEG", "G1-LEDGER", "G1-SIGMA", "G1-H")) and all(mono_widths.values()):
        verdict = "3A1_EXTEND_UPPER_SWEEP_NEEDED"
    else:
        verdict = "3A1_HOLD"

    return {
        "registration": STAGE3A1_REGISTRATION,
        "label": LABEL,
        "study_scope": STAGE3A1_STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "verdict": verdict,
        "bad_status_arms": bad_status,
        "bad_spec_arms": bad_spec_arms,
        "gates": gates,
        "details": {
            "G1-NEG": {"outcome_category": w0_cat, "gate_Gtheta_pass": w0_gth, "theta_react_eps_deg": w0_th_json},
            "G1-LEDGER": gl_per_arm,
            "G1-SIGMA": sigma_pairs,
            "G1-H": {"cat_24c": c24, "cat_36c": c36, "delta_theta_deg": None if not math.isfinite(dh) else dh},
            "G1-MONO": {
                "monotonic_by_width": mono_widths,
                "primary_categories": dict(zip(prim_ids, prim_cats)),
                "transition_observed": transition_obs,
                "category_monotonic": cat_mono,
            },
            "lambda_dual": lambda_table,
        },
    }


def evaluate_stage3a0_suite(arm_results: dict[str, dict[str, Any]], out_root: Path) -> dict[str, Any]:
    """Evaluate all 8 preregistered Stage 3A-0 gates and overall verdict (§4-4)."""
    # G-R
    gr_pairs = {}
    gr_ok = True
    for pkey in ("MU00_PF40", "MU50_PF25"):
        old_id, new_id = f"R_OLD_{pkey}", f"R_NEW_{pkey}"
        if old_id in arm_results and new_id in arm_results:
            old_csv, new_csv = out_root / old_id / "trace.csv", out_root / new_id / "trace.csv"
            if old_csv.is_file() and new_csv.is_file():
                cmp_r = compare_stage2c_traces(old_csv, new_csv)
            else:
                h_old = arm_results[old_id].get("trace_sha256")
                h_new = arm_results[new_id].get("trace_sha256")
                exact = bool(h_old and h_new and h_old == h_new)
                cmp_r = {
                    "bit_exact": exact,
                    "within_1e9": exact,
                    "max_rel_diff": 0.0 if exact else math.inf,
                    "source": "receipt_trace_sha256",
                }
            st_ok = arm_results[old_id]["status"] == arm_results[new_id]["status"]
            ok = bool(st_ok and (cmp_r["bit_exact"] or cmp_r["within_1e9"]))
            gr_pairs[pkey] = {"pass": ok, "status_match": st_ok, **cmp_r}
            gr_ok = gr_ok and ok
        else:
            gr_pairs[pkey] = {"pass": False, "reason": "MISSING_ARM"}
            gr_ok = False

    # G-E0
    ge0_arms = [aid for aid, r in arm_results.items() if r.get("arm_kind") in ("E0", "E0t")]
    ge0_ok = len(ge0_arms) == 7 and all(bool(arm_results[a].get("gate_GE0", {}).get("pass")) for a in ge0_arms)

    # G-L
    gl_arms = [aid for aid, r in arm_results.items() if r.get("arm_kind") in ("A", "At", "A25", "B1", "B2", "D1", "D2")]
    gl_ok = len(gl_arms) == 29 and all(bool(arm_results[a].get("gate_GL", {}).get("pass")) for a in gl_arms)

    # G-A & G-theta
    ga_arms = [aid for aid, r in arm_results.items() if r.get("arm_kind") in ("A", "At", "A25")]
    ga_ok = len(ga_arms) == 17 and all(bool(arm_results[a].get("gate_GA", {}).get("pass")) for a in ga_arms)
    gtheta_ok = len(ga_arms) == 17 and all(bool(arm_results[a].get("gate_Gtheta", {}).get("pass")) for a in ga_arms)

    # G-B
    gb_res = {}
    gb_ok = True
    for c in (12, 24):
        b1_id, b2_id = f"B1_C{c:02d}_STATIC", f"B2_C{c:02d}_UPWARD"
        if b1_id in arm_results and b2_id in arm_results:
            ev = evaluate_gate_gb(arm_results[b1_id], arm_results[b2_id])
            gb_res[f"{c}c"] = ev
            gb_ok = gb_ok and ev["pass"]
        else:
            gb_res[f"{c}c"] = {"pass": False, "reason": "MISSING_ARM"}
            gb_ok = False

    # G-S (A per mu)
    gs_res = {}
    for mtag in ("MU00", "MU50"):
        ids = (f"A_C18_{mtag}_DT36", f"A_C24_{mtag}_DT36", f"A_C36_{mtag}_DT36")
        if all(i in arm_results for i in ids):
            gs_res[mtag] = evaluate_gate_gs(*(arm_results[i] for i in ids))
        else:
            gs_res[mtag] = {"status": "FAIL", "reason": "MISSING_ARM"}
    gs_statuses = [v["status"] for v in gs_res.values()]
    if all(s == "PASS" for s in gs_statuses):
        gs_overall = "PASS"
    elif all(s in ("PASS", "O(h)_OFFSET") for s in gs_statuses) and any(s == "O(h)_OFFSET" for s in gs_statuses):
        gs_overall = "O(h)_OFFSET"
    else:
        gs_overall = "FAIL"

    # G-C (A grid per mu, At dt per mu; A25 record-only)
    gc_res: dict[str, Any] = {"grid": {}, "dt": {}, "A25_record": {}, "prod_dt_cfl_ok": {}}
    gc_ok = True
    metrics = (("I_pinch", GC_SAT_INTEGRAL), ("P_bar_W", GC_SAT_INTEGRAL), ("P_dwell", GC_SAT_INTEGRAL), ("L_c_jn", GC_SAT_LC_JN))
    for mtag in ("MU00", "MU50"):
        ids_g = (f"A_C18_{mtag}_DT36", f"A_C24_{mtag}_DT36", f"A_C36_{mtag}_DT36")
        gc_res["grid"][mtag] = {}
        for mname, sat in metrics:
            vals = [arm_results.get(i, {}).get(mname) for i in ids_g]
            ev = evaluate_gc_ladder(*vals, sat=sat, ladder="grid") if all(v is not None for v in vals) else {"pass": False, "reason": "MISSING"}
            gc_res["grid"][mtag][mname] = ev
            gc_ok = gc_ok and ev["pass"]
        ids_t = (f"At_C24_{mtag}_DT10", f"At_C24_{mtag}_DT05", f"At_C24_{mtag}_DT025")
        gc_res["dt"][mtag] = {}
        prod_ok = True
        for mname, sat in metrics:
            vals = [arm_results.get(i, {}).get(mname) for i in ids_t]
            ev = evaluate_gc_ladder(*vals, sat=sat, ladder="dt") if all(v is not None for v in vals) else {"pass": False, "reason": "MISSING"}
            gc_res["dt"][mtag][mname] = ev
            gc_ok = gc_ok and ev["pass"]
            if all(v is not None for v in vals[:2]) and abs(float(vals[1])) > 0.0:
                if abs(float(vals[0]) - float(vals[1])) / abs(float(vals[1])) > 0.05:
                    prod_ok = False
            else:
                prod_ok = False
        gc_res["prod_dt_cfl_ok"][mtag] = prod_ok

    # A25 record-only G-C and G-S
    ids_a25 = ("A25_C18_MU50_DT36", "A25_C24_MU50_DT36", "A25_C36_MU50_DT36")
    if all(i in arm_results for i in ids_a25):
        for mname, sat in metrics:
            vals = [arm_results[i].get(mname) for i in ids_a25]
            gc_res["A25_record"][mname] = evaluate_gc_ladder(*vals, sat=sat, ladder="grid") if all(v is not None for v in vals) else {"pass": False}
        gc_res["A25_record"]["GS_record"] = evaluate_gate_gs(*(arm_results[i] for i in ids_a25))

    non_gs_gates = {"G-R": gr_ok, "G-E0": ge0_ok, "G-L": gl_ok, "G-A": ga_ok, "G-B": gb_ok, "G-C": gc_ok, "G-theta": gtheta_ok}
    failed = [k for k, v in non_gs_gates.items() if not v]
    if not failed and gs_overall == "PASS":
        verdict = "3A0_PASS"
    elif not failed and gs_overall == "O(h)_OFFSET":
        verdict = "3A0_PASS_WITH_OFFSET"
    else:
        if gs_overall == "FAIL":
            failed.append("G-S")
        verdict = f"3A0_HOLD ({', '.join(failed)})"

    return {
        "registration": REGISTRATION,
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": DESIGN_DECISION_NOTE,
        "verdict": verdict,
        "gates": {**non_gs_gates, "G-S": gs_overall},
        "details": {"G-R": gr_pairs, "G-B": gb_res, "G-S": gs_res, "G-C": gc_res},
        "production_dt_recommendation": "dt_CFL" if all(gc_res["prod_dt_cfl_ok"].values()) else "dt_CFL/2",
    }


def collect_provenance(root: Path = REPO, *, allow_no_git: bool = False) -> dict[str, Any]:
    """C3-19 receipt provenance: git commit (required for full runs), pinned 7 + driver hashes, env, 6 thread vars."""
    git_sha = s2c._git_head_sha(root)
    if git_sha is None and not allow_no_git:
        raise RuntimeError("C3-19 refusal: git HEAD commit SHA unavailable")
    engine = load_engine(root)
    code_hashes = {rel: hashlib.sha256((root / rel).read_bytes()).hexdigest() for rel in CODE_FILES_TO_HASH if (root / rel).is_file()}
    return {
        "git_head_sha": git_sha,
        "pinned_7_sources": engine.source_record(),
        "code_hashes": code_hashes,
        "python_version": platform.python_version(),
        "numpy_version": str(np.__version__),
        "thread_env": {k: os.environ.get(k) for k in THREAD_ENV_KEYS},
    }


def _run_one_worker(task: tuple[dict[str, Any], str]) -> tuple[str, dict[str, Any]]:
    spec, out_root_s = task
    for k in THREAD_ENV_KEYS:
        os.environ[k] = "1"
    out_root = Path(out_root_s)
    arm_id = spec["arm_id"]
    arm_dir = out_root / arm_id
    rec_path = arm_dir / "arm_receipt.json"
    if rec_path.is_file() and spec.get("n_steps_override") is None:
        try:
            cached = json.loads(rec_path.read_text(encoding="utf-8"))
            want_w = float(spec.get("w_ad", 0.0))
            want_sc = float(spec.get("sigma_c", SIGMA_C_DEFAULT))
            want_cm = str(spec.get("contact_mode", "legacy_node"))
            want_cells = int(spec["cells"])
            want_mu = float(spec["mu"])
            same_params = (
                cached.get("cells") is not None
                and int(cached["cells"]) == want_cells
                and cached.get("mu") is not None
                and math.isfinite(float(cached["mu"]))
                and abs(float(cached["mu"]) - want_mu) <= 1e-12
                and (
                    ("dt_eff" not in spec)
                    or (
                        cached.get("dt_eff") is not None
                        and math.isfinite(float(cached["dt_eff"]))
                        and abs(float(cached["dt_eff"]) - float(spec["dt_eff"])) <= 1e-15 * max(1.0, abs(float(spec["dt_eff"])))
                    )
                )
                and abs(float(cached.get("w_ad", 0.0)) - want_w) <= 1e-15 * max(1.0, abs(want_w))
                and abs(float(cached.get("sigma_c", SIGMA_C_DEFAULT)) - want_sc) <= 1e-15 * max(1.0, abs(want_sc))
                and str(cached.get("contact_mode", "legacy_node")) == want_cm
                and (("n_sub" not in spec) or int(cached.get("adhesion", {}).get("n_sub", -1)) == int(spec["n_sub"]))
            )
            if same_params and cached.get("arm_id") == arm_id and cached.get("status") in ("COMPLETE", "DOMAIN_EXIT_PINCH", "DOMAIN_EXIT_DWELL", "DOMAIN_EXIT_SHEAR", "DOMAIN_EXIT_RELEASE", "DOMAIN_EXIT_HOLD_FREE"):
                print(f"[SKIP-VERIFIED] {arm_id} status={cached['status']}", flush=True)
                return arm_id, cached
        except Exception:
            pass

    engine = load_engine(REPO)
    print(f"[START] {arm_id} ({spec['group']} c={spec['cells']} mu={spec['mu']})", flush=True)
    if spec["arm_kind"] == "R_OLD":
        res = s2c.run_cluster_arm_stage2c(
            engine,
            spec["c2c_arm_id"],
            contact="F",
            pinch_frac=float(spec["pinch_frac"]),
            shear_over_d=1.20,
            mu=float(spec["mu"]),
            seed=202,
            cells=12,
            dt_scale=1.0,
            limit_s=float(spec["limit_s"]),
            out=arm_dir,
        )
        res["arm_id"] = arm_id
        res["arm_kind"] = "R_OLD"
    elif spec["arm_kind"] == "R_NEW":
        res = run_regression_7disk_arm(
            engine,
            arm_id,
            contact="F",
            pinch_frac=float(spec["pinch_frac"]),
            shear_over_d=1.20,
            mu=float(spec["mu"]),
            seed=202,
            cells=12,
            dt_scale=1.0,
            w_ad=0.0,
            enable_ledger=True,
            limit_s=float(spec["limit_s"]),
            out=arm_dir,
        )
    else:
        want_w_ad = float(spec.get("w_ad", 0.0))
        want_sigma_c = float(spec.get("sigma_c", SIGMA_C_DEFAULT))
        want_cm = str(spec.get("contact_mode", "legacy_node"))
        res = run_single_disk_steps(
            engine,
            arm_kind=spec["arm_kind"],
            cells=int(spec["cells"]),
            dt_nominal=float(spec["dt_nominal"]),
            mu=float(spec["mu"]),
            w_ad=want_w_ad,
            sigma_c=want_sigma_c,
            enable_ledger=True,
            n_steps_override=spec.get("n_steps_override"),
            limit_s=float(spec["limit_s"]),
            contact_mode=want_cm,
            registration=spec.get("registration"),
            study_scope=spec.get("study_scope"),
        )
        # COAT3A1-IMPL-P1-02: fail-closed spec <-> receipt consistency guard
        if abs(float(res["w_ad"]) - want_w_ad) > 1e-15 * max(1.0, abs(want_w_ad)):
            raise RuntimeError(f"Spec/receipt w_ad mismatch for {arm_id}: {res['w_ad']} != {want_w_ad}")
        if abs(float(res["sigma_c"]) - want_sigma_c) > 1e-15 * max(1.0, abs(want_sigma_c)):
            raise RuntimeError(f"Spec/receipt sigma_c mismatch for {arm_id}: {res['sigma_c']} != {want_sigma_c}")
        if str(res["contact_mode"]) != want_cm:
            raise RuntimeError(f"Spec/receipt contact_mode mismatch for {arm_id}: {res['contact_mode']} != {want_cm}")
        if "n_sub" in spec and int(res["adhesion"]["n_sub"]) != int(spec["n_sub"]):
            raise RuntimeError(f"Spec/receipt n_sub mismatch for {arm_id}: {res['adhesion']['n_sub']} != {spec['n_sub']}")
        if "dt_eff" in spec and abs(float(res["dt_eff"]) - float(spec["dt_eff"])) > 1e-15 * max(1.0, abs(float(spec["dt_eff"]))):
            raise RuntimeError(f"Spec/receipt dt_eff mismatch for {arm_id}: {res['dt_eff']} != {spec['dt_eff']}")
        res["arm_id"] = arm_id
        arm_dir.mkdir(parents=True, exist_ok=True)
    # Strip large arrays from JSON receipt (keep B1/B2 summary stats already in res, keep ke_series for B2 check)
    if spec["arm_kind"] not in ("B1", "B2"):
        res.pop("ke_series", None)
    tmp_p = arm_dir / f".arm_receipt.{os.getpid()}.tmp"
    tmp_p.write_text(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    tmp_p.replace(rec_path)
    print(f"[DONE] {arm_id} status={res['status']} steps={res.get('steps_done')} elapsed={res.get('elapsed_s', 0.0):.1f}s", flush=True)
    return arm_id, res


def run_dry_30_benchmark(root: Path = REPO) -> dict[str, Any]:
    """§4-7 dry-run: measure 30-step wall time on 12/18/24/36c Arm A + E0 + R and refresh §6 time estimates."""
    engine = load_engine(root)
    rows = []
    for c in (12, 18, 24, 36):
        r_a = run_single_disk_steps(engine, arm_kind="A", cells=c, dt_nominal=dt_cfl(36), mu=0.5, n_steps_override=30, enable_ledger=True)
        rows.append({
            "case": f"A_C{c:02d}_30steps", "cells": c, "n_particles": r_a["n_particles"],
            "ms_per_step": round(r_a["ms_per_step"], 3),
            "kappa_ms_per_pt_step": round(r_a["ms_per_step"] / r_a["n_particles"], 6),
            "max_id_rel_res": r_a["ledger_summary"]["max_identity_rel_residual"],
        })
    r_e0 = run_single_disk_steps(engine, arm_kind="E0", cells=24, dt_nominal=dt_cfl(36), mu=0.0, n_steps_override=30, enable_ledger=True)
    rows.append({
        "case": "E0_C24_30steps", "cells": 24, "n_particles": r_e0["n_particles"],
        "ms_per_step": round(r_e0["ms_per_step"], 3),
        "kappa_ms_per_pt_step": round(r_e0["ms_per_step"] / r_e0["n_particles"], 6),
        "max_id_rel_res": r_e0["ledger_summary"]["max_identity_rel_residual"],
    })
    # Estimate 40-run total CPU hours from measured 12/18/24/36c ms/step
    ms_by_c = {r["cells"]: r["ms_per_step"] for r in rows if r["case"].startswith("A_")}
    specs = build_stage3a0_specs()
    est_cpu_s = 0.0
    max_arm_s = 0.0
    for sp in specs:
        if sp["group"] == "R":
            n_st = 16350 if sp["pinch_frac"] == 0.40 else 13078
            arm_s = n_st * (ms_by_c[12] * 7.0) / 1000.0
        else:
            ph, _ = _build_single_disk_phases(sp["arm_kind"], sp["dt_nominal"])
            n_st = sum(p[1] for p in ph)
            arm_s = n_st * ms_by_c[sp["cells"]] / 1000.0
        est_cpu_s += arm_s
        max_arm_s = max(max_arm_s, arm_s)
    return {
        "registration": REGISTRATION,
        "label": LABEL,
        "dry_run_rows": rows,
        "estimated_40run_cpu_h": round(est_cpu_s / 3600.0, 2),
        "estimated_longest_arm_h": round(max_arm_s / 3600.0, 2),
        "estimated_wall_10workers_h": round(max(max_arm_s, est_cpu_s / 10.0) / 3600.0, 2),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coating 2D MPM Stage 3A-0 (r3) single-disk W_ad=0 baseline runner")
    ap.add_argument("--check-only", action="store_true", help="Verify pins, lattice, blade faces, and 40-run specs (0 MPM steps)")
    ap.add_argument("--check-contact-cal", action="store_true", help="Verify 6-arm GS-1(1a) particle-AM contact calibration specs (0 MPM steps)")
    ap.add_argument("--check-stage3a1", action="store_true", help="Verify 11-arm Stage 3A-1 GS-1(1b) W_ad sweep specs & T_coh/dt_eff >= 20 (0 MPM steps)")
    ap.add_argument("--dry-run-30", action="store_true", help="Run 30-step timing check across 12/18/24/36c")
    ap.add_argument("--run-all", action="store_true", help="Execute all 40 Stage 3A-0 runs and evaluate gates")
    ap.add_argument("--run-stage3a1", action="store_true", help="Execute all 11 Stage 3A-1 GS-1(1b) W_ad sweep runs and evaluate G1-* gates")
    ap.add_argument("--run-contact-cal", action="store_true", help="Execute 6-arm GS-1(1a) particle-AM contact calibration check (QUARANTINED by COAT3A1-P1-01)")
    ap.add_argument("--allow-quarantined-particle-am", action="store_true", help="Explicit diagnostic override for quarantined particle_am contact calibration")
    ap.add_argument("--evaluate-only", action="store_true", help="Evaluate all 8 gates from existing arm receipts")
    ap.add_argument("--evaluate-posthoc", action="store_true", help="Evaluate post-hoc amendments (E0-1, GS-1, GC-1) preserving r3 HOLD")
    ap.add_argument("--evaluate-stage3a1", action="store_true", help="Evaluate all 5 Stage 3A-1 gates (G1-NEG/LEDGER/SIGMA/H/MONO) from existing receipts")
    ap.add_argument("--adopt-gs1-1b-fallback", action="store_true", help="Apply ratified GS-1(1b) fallback (legacy_node, MU50 36c only, particle_am quarantined)")
    ap.add_argument("--out", type=str, default=None, help="Output directory outside repository")
    ap.add_argument("--workers", type=int, default=10, help="Parallel worker count (default 10 physical cores)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_ARM_LIMIT_S, help="Per-arm wall limit in seconds (default 18000)")
    ap.add_argument("--allow-no-git", action="store_true", help="Allow running from standalone archive without .git (records code sha256)")
    args = ap.parse_args(argv)

    for k in THREAD_ENV_KEYS:
        cur = os.environ.get(k)
        if cur is None or cur == "":
            os.environ[k] = "1"
        elif cur != "1":
            print(f"[STOP] {k}={cur!r} != '1' (prereg §5 requires all 6 thread env vars == 1)", file=sys.stderr)
            return 2

    if args.check_only:
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        specs = build_stage3a0_specs(limit_s=args.limit_s)
        summary = {
            "status": "CHECK_ONLY_OK",
            "registration": REGISTRATION,
            "n_arms": len(specs),
            "groups": {g: sum(1 for s in specs if s["group"] == g) for g in ("R", "E0", "E0t", "A", "At", "A25", "B", "D1", "D2")},
            "T1_BESSEL": round(T1_BESSEL, 8),
            "W_E": round(W_E, 6),
            "T_E0_R3": round(T_E0_R3, 6),
            "y_b_end_A": Y_B_END_A,
            "y_b_end_A25": Y_B_END_A25,
            "provenance": prov,
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.check_contact_cal:
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        specs = build_contact_cal_6arm_specs(limit_s=args.limit_s)
        summary = {
            "status": "CHECK_CONTACT_CAL_OK",
            "registration": "coating_stage3a1_precheck_contact_cal_20261209",
            "contact_mode": "particle_am",
            "particle_am_status": "QUARANTINED_COAT3A1_P1_01",
            "n_arms": len(specs),
            "arm_ids": [s["arm_id"] for s in specs],
            "provenance": prov,
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.check_stage3a1:
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        specs = build_stage3a1_specs(limit_s=args.limit_s)
        summary = {
            "status": "CHECK_STAGE3A1_OK",
            "registration": STAGE3A1_REGISTRATION,
            "study_scope": STAGE3A1_STUDY_SCOPE,
            "contact_mode": "legacy_node",
            "particle_am_status": "QUARANTINED_COAT3A1_P1_01",
            "n_arms": len(specs),
            "min_T_coh_over_dt_eff": min(s["T_coh_over_dt_eff"] for s in specs if s["w_ad"] > 0.0),
            "arms": [
                {
                    "arm_id": s["arm_id"],
                    "group": s["group"],
                    "cells": s["cells"],
                    "w_star": s["w_star"],
                    "sigma_c_over_sigma_y": s["sigma_c_over_sigma_y"],
                    "n_sub": s["n_sub"],
                    "dt_eff": s["dt_eff"],
                    "T_coh_over_dt_eff": None if not math.isfinite(s["T_coh_over_dt_eff"]) else round(s["T_coh_over_dt_eff"], 3),
                }
                for s in specs
            ],
            "provenance": prov,
        }
        print(json.dumps(summary, indent=2, ensure_ascii=False))
        return 0

    if args.dry_run_30:
        out_d = run_dry_30_benchmark(REPO)
        print(json.dumps(out_d, indent=2, ensure_ascii=False))
        return 0

    if not args.out:
        print("[STOP] --out <dir> is required for --run-all / --run-stage3a1 / --run-contact-cal / --evaluate-only / --evaluate-posthoc / --evaluate-stage3a1", file=sys.stderr)
        return 2
    out_root = Path(args.out).resolve()

    if args.evaluate_only or args.evaluate_posthoc or args.evaluate_stage3a1:
        arm_results = {}
        for rec in sorted(out_root.glob("*/arm_receipt.json")):
            d = json.loads(rec.read_text(encoding="utf-8"))
            arm_results[d["arm_id"]] = d
        if args.evaluate_stage3a1:
            ev = evaluate_stage3a1_suite(arm_results)
        elif args.evaluate_posthoc:
            ev = evaluate_stage3a0_posthoc_amendment(arm_results, out_root, adopt_gs1_1b_fallback=bool(args.adopt_gs1_1b_fallback))
        else:
            ev = evaluate_stage3a0_suite(arm_results, out_root)
        print(json.dumps(ev, indent=2, ensure_ascii=False, allow_nan=False))
        return 0

    if REPO in out_root.parents or out_root == REPO:
        print(f"[STOP] --out must be OUTSIDE repository ({out_root})", file=sys.stderr)
        return 2

    if args.run_contact_cal:
        if not args.allow_quarantined_particle_am:
            print(
                "[STOP] REFUSED_QUARANTINED_PARTICLE_AM_COAT3A1_P1_01: particle_am is quarantined due to "
                "unprojected-affine stress leak (COAT3A1-P1-01). Use ratified GS-1(1b) fallback (legacy_node, MU50 36c) "
                "or pass --allow-quarantined-particle-am only for diagnostic ablation.",
                file=sys.stderr,
            )
            return 2
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        out_root.mkdir(parents=True, exist_ok=True)
        specs = build_contact_cal_6arm_specs(limit_s=args.limit_s)
        t_start = time.monotonic()
        print(f"[CONTACT-CAL] START GS-1(1a) particle_am | n_arms={len(specs)} workers={args.workers} limit_s={args.limit_s}", flush=True)
        arm_results_cc: dict[str, dict[str, Any]] = {}
        if args.workers <= 1:
            for sp in specs:
                aid, r = _run_one_worker((sp, str(out_root)))
                arm_results_cc[aid] = r
        else:
            with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
                for aid, r in ex.map(_run_one_worker, [(sp, str(out_root)) for sp in specs]):
                    arm_results_cc[aid] = r
        ev_cc = evaluate_contact_cal_6arms(arm_results_cc)
        ev_cc["wall_s"] = round(time.monotonic() - t_start, 2)
        ev_cc["provenance"] = prov
        summ_p = out_root / "contact_cal_summary.json"
        summ_p.write_text(json.dumps(ev_cc, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        print(f"[CONTACT-CAL] DONE verdict={ev_cc['verdict']} wall_s={ev_cc['wall_s']}", flush=True)
        return 0

    if args.run_stage3a1:
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        out_root.mkdir(parents=True, exist_ok=True)
        specs = build_stage3a1_specs(limit_s=args.limit_s)
        t_start = time.monotonic()
        print(f"[STAGE3A1] START {STAGE3A1_REGISTRATION} | n_arms={len(specs)} workers={args.workers} limit_s={args.limit_s}", flush=True)
        arm_results_3a1: dict[str, dict[str, Any]] = {}
        if args.workers <= 1:
            for sp in specs:
                aid, r = _run_one_worker((sp, str(out_root)))
                arm_results_3a1[aid] = r
        else:
            with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
                for aid, r in ex.map(_run_one_worker, [(sp, str(out_root)) for sp in specs]):
                    arm_results_3a1[aid] = r
        ev_3a1 = evaluate_stage3a1_suite(arm_results_3a1)
        ev_3a1["wall_s"] = round(time.monotonic() - t_start, 2)
        ev_3a1["provenance"] = prov
        ev_3a1["arm_statuses"] = {k: arm_results_3a1[k]["status"] for k in sorted(arm_results_3a1)}
        summ_p = out_root / "stage3a1_summary.json"
        summ_p.write_text(json.dumps(ev_3a1, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
        print(f"[STAGE3A1] DONE verdict={ev_3a1['verdict']} wall_s={ev_3a1['wall_s']} summary={summ_p.name}", flush=True)
        return 0

    if args.run_all:
        prov = collect_provenance(REPO, allow_no_git=args.allow_no_git)
        out_root.mkdir(parents=True, exist_ok=True)
        specs = build_stage3a0_specs(limit_s=args.limit_s)
        t_start = time.monotonic()
        print(f"[STAGE3A0] START {REGISTRATION} | n_arms={len(specs)} workers={args.workers} limit_s={args.limit_s}", flush=True)
        arm_results: dict[str, dict[str, Any]] = {}
        if args.workers <= 1:
            for sp in specs:
                aid, r = _run_one_worker((sp, str(out_root)))
                arm_results[aid] = r
        else:
            with concurrent.futures.ProcessPoolExecutor(max_workers=args.workers) as ex:
                for aid, r in ex.map(_run_one_worker, [(sp, str(out_root)) for sp in specs]):
                    arm_results[aid] = r
        ev = evaluate_stage3a0_suite(arm_results, out_root)
        ev["wall_s"] = round(time.monotonic() - t_start, 2)
        ev["provenance"] = prov
        ev["arm_statuses"] = {k: arm_results[k]["status"] for k in sorted(arm_results)}
        summ_p = out_root / "stage3a0_summary.json"
        summ_p.write_text(json.dumps(ev, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")
        print(f"[STAGE3A0] DONE verdict={ev['verdict']} wall_s={ev['wall_s']} summary={summ_p.name}", flush=True)
        return 0

    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
