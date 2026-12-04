#!/usr/bin/env python3
"""2D Coating MPM Stage 2C: Grid (12/18/24c) x Timestep (dt/2) x Pinch-Depth (0.25/0.40/0.55) Convergence Pack.

Scope: DEVELOPMENT_DATA_ONLY (study_scope=DEVELOPMENT_GRID_DT_DEPTH_CONVERGENCE,
physics_result=False, stage3_go=False, three_dimensional_go=False).

Design locks (B-01 CLOSED; R2 closures for S2C-01..S2C-07):
  - B-01: Continuous 7-SE cluster centers and curved AM coordinates are fixed at GRID_REF=200
    with exact integer-cell horizontal shift x_shift_phys=-0.15 (-30/-45/-60 cells at grid=200/300/400).
    Blade initial/terminal coordinates and phase durations are fixed in physical units with exact
    phase-aligned sub-steps dt_P = T_P / ceil(T_P / dt_nominal) <= dt_nominal. Both fixed physical
    observation width (w_phys=1.5/200) and grid-scaled observation width (w_grid=1.5/grid) are
    recorded at every step and phase snapshot.
  - B-02 (S2C-01, S2C-02, S2C-05, S2C-06): Self-contained 36-arm matrix (s202/s101 12/18/24c,
    s202 12c & 24c dt/2, s202 12c pinch_frac=0.25/0.40/0.55 with common release clearance
    y_rel_target=y_top0+0.15*H and common contact-free HOLD_FREE phase).
    * S2C-01: Strict phase-completion gating: uncompleted PINCH/common-25%/RELEASE/HOLD_FREE metrics
      are null in completed-phase columns while observed-prefix values live in separate *_observed
      columns; free-residual statistics require BOTH endpoint_complete and hold_free_contact_free.
    * S2C-02: Exact O(N) continuous supremum of the fixed physical-time window mean over [0, T-W],
      evaluating BOTH right-aligned (b=cum_t[k]) and left-aligned (a=cum_t[i]) vertices + endpoints.
    * S2C-05: Closed 5% boundary rule explicitly uses rel <= 0.05 + BOUNDARY_EPS (1e-12).
    * S2C-06: Optional Stage 2B cross-check labels whole-trace vs PINCH peaks and peak phases cleanly.
  - X-01 (S2C-03, S2C-04, S2C-07): Immutable spec_sha256, complete verification of EVERY contract-,
    trace-, and NPZ-derived field in result.json (including y_rel_target, max_load_pinch_frac, and
    mean_d_minor-backed end_of_pinch/end_of_release flattening), cross-platform OS kernel advisory
    file lock (fcntl.flock / msvcrt.locking) held across full read->publish in BOTH RUN_ALL and
    ANALYZE_ONLY with automatic kernel release on owner crash, unverified staging quarantine,
    short-override canonical arm protection, and 9.0h per-arm limit_s inside 10h Slurm window.
"""
from __future__ import annotations

import os

for _thr_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
):
    os.environ.setdefault(_thr_var, "1")

import argparse
import concurrent.futures
import contextlib
import csv
import datetime
import hashlib
import json
import math
import platform
import posixpath
import shutil
import socket
import subprocess
import sys
import tarfile
import time
import zipfile
from pathlib import Path
from typing import Any, Iterator

try:
    import resource
except ImportError:  # Windows
    resource = None  # type: ignore[assignment]

try:
    import fcntl
except ImportError:  # Windows
    fcntl = None  # type: ignore[assignment]

try:
    import msvcrt
except ImportError:  # POSIX
    msvcrt = None  # type: ignore[assignment]

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_cluster_stage2b as c2b  # noqa: E402
import coating_mpm_impact_pilot as pilot  # noqa: E402
from coating_mpm_cluster_pilot import driver  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
STUDY_SCOPE = "DEVELOPMENT_GRID_DT_DEPTH_CONVERGENCE"
REGISTRATION = "coating_mpm_cluster_stage2c_20261204"

GRID_REF = 200
H_REF = 1.0 / float(GRID_REF)  # 0.005
D_SE = 0.06
R_SE = 0.5 * D_SE  # 0.03
R_AM = 6.0 * R_SE  # 0.18
X_SHIFT_CELLS_REF = -30
X_SHIFT_PHYS = float(X_SHIFT_CELLS_REF) / float(GRID_REF)  # -0.15 (-30/-45/-60 at grid 200/300/400)
OBS_WIDTH_PHYS = 1.5 / float(GRID_REF)  # 0.0075 fixed physical observation shell
REL_CLEARANCE_FRAC = 0.15  # y_rel_target = y_top0 + 0.15 * h_clust0
HOLD_FREE_DIST_FRAC = 0.10  # T_hold_free = (0.10 * h_clust0) / v_blade
WINDOW_DIST_FRAC = 0.02  # W_win = (0.02 * h_clust0) / v_blade
COMMON_PINCH_FRAC = 0.25  # common indentation interval [0, 0.25*H + 0.8*H_REF]
DEFAULT_ARM_LIMIT_S = 32400.0  # 9.0 hours per-arm safety timeout inside 10.0h Slurm window (1.0h margin)

CONVERGENCE_REL_TOL = 0.05
BOUNDARY_EPS = 1e-12  # S2C-05: closed-boundary numerical slack for binary-float rounding at exact 5.0%
DENOM_FLOOR = 1e-6
PREC_FLOOR = 1e-9

_VALID_ARM_STATUSES = (
    "COMPLETE",
    "DOMAIN_EXIT_PINCH",
    "DOMAIN_EXIT_SHEAR",
    "DOMAIN_EXIT_RELEASE",
    "DOMAIN_EXIT_HOLD_FREE",
    "TIME_LIMIT",
)
_REUSABLE_ARM_STATUSES = (
    "COMPLETE",
    "DOMAIN_EXIT_PINCH",
    "DOMAIN_EXIT_SHEAR",
    "DOMAIN_EXIT_RELEASE",
    "DOMAIN_EXIT_HOLD_FREE",
)
_NPZ_REQUIRED_KEYS = ("se_x", "se_ids", "se_vol", "se_centers0", "am_x", "am_r")

STAGE2C_COLS = (
    "step",
    "time",
    "dt_step",
    "phase",
    "y_blade",
    "blade_x_disp_over_D",
    "p_blade_n_over_sy",
    "p_blade_t_over_sy",
    "f_am_n_over_syD",
    "cluster_ar",
    "mean_grain_ar",
    "mean_d_minor",
    "theta_cov_phys_deg",
    "n_se_touch_phys",
    "theta_cov_grid_deg",
    "n_se_touch_grid",
    "ke_se",
)

_CODE_FILES_TO_HASH = (
    "scripts/coating_mpm_cluster_stage2c.py",
    "scripts/coating_mpm_cluster_stage2b.py",
    "scripts/coating_mpm_cluster_pilot.py",
    "scripts/coating_mpm_impact_pilot.py",
)


def _is_finite_real(val: Any) -> bool:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    try:
        return math.isfinite(float(val))
    except (OverflowError, ValueError, TypeError):
        return False


def _is_strict_int(val: Any) -> bool:
    return isinstance(val, int) and (not isinstance(val, bool))


def _strict_json_equal(a: Any, b: Any) -> bool:
    if type(a) is bool or type(b) is bool:
        return type(a) is type(b) and a == b
    if isinstance(a, dict) and isinstance(b, dict):
        if a.keys() != b.keys():
            return False
        return all(_strict_json_equal(a[k], b[k]) for k in a)
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        return all(_strict_json_equal(x, y) for x, y in zip(a, b))
    if type(a) is not type(b):
        return False
    return a == b


def _canonical_json_sha256(obj: Any) -> str:
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def _code_hashes(root: Path = REPO) -> dict[str, str]:
    out: dict[str, str] = {}
    for rel in _CODE_FILES_TO_HASH:
        p = root / rel
        out[rel] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def _git_head_sha(root: Path = REPO) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        sha = proc.stdout.strip()
        return sha if len(sha) == 40 else None
    except Exception:
        return None


def _runtime_env_info() -> dict[str, Any]:
    rss_kb: int | None = None
    if resource is not None:
        try:
            rss_kb = int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        except Exception:
            rss_kb = None
    return {
        "python_version": platform.python_version(),
        "numpy_version": str(np.__version__),
        "platform": platform.platform(),
        "thread_env": {
            k: os.environ.get(k)
            for k in (
                "OMP_NUM_THREADS",
                "OPENBLAS_NUM_THREADS",
                "MKL_NUM_THREADS",
                "VECLIB_MAXIMUM_THREADS",
                "NUMEXPR_NUM_THREADS",
            )
        },
        "worker_ru_maxrss": rss_kb,
    }


def _compute_conformal_arc_deg_width(
    x: np.ndarray,
    am_center: np.ndarray,
    am_radius: float,
    obs_width: float,
) -> tuple[float, int]:
    """Angular span (deg) of SE material points within am_radius + obs_width of curved AM."""
    dx = x[:, 0] - float(am_center[0])
    dy = x[:, 1] - float(am_center[1])
    dist = np.sqrt(dx * dx + dy * dy)
    near = dist <= (float(am_radius) + float(obs_width))
    n_near = int(np.count_nonzero(near))
    if n_near < 2:
        return 0.0, n_near
    ang = np.arctan2(dx[near], dy[near])
    span_deg = float(np.degrees(np.max(ang) - np.min(ang)))
    return span_deg, n_near


def _count_se_touch_width(
    x: np.ndarray,
    se_ids: np.ndarray,
    n_disks: int,
    am_center: np.ndarray,
    am_radius: float,
    obs_width: float,
) -> int:
    cutoff = float(am_radius) + float(obs_width)
    n_touch = 0
    for b in range(int(n_disks)):
        xb = x[se_ids == b]
        d_b = np.sqrt((xb[:, 0] - float(am_center[0])) ** 2 + (xb[:, 1] - float(am_center[1])) ** 2)
        if np.any(d_b <= cutoff):
            n_touch += 1
    return n_touch


def _exact_pinch_window_stats(
    pinch_dts: list[float] | np.ndarray,
    pinch_ps: list[float] | np.ndarray,
    w_win: float,
) -> dict[str, Any]:
    """Exact O(N) continuous supremum of fixed physical-time window mean over piecewise-constant PINCH trace (S2C-02).

    Since p(t) is piecewise-constant on [cum_t[i], cum_t[i+1]], I(a) = integral_{a}^{a+W} p(tau) dtau
    is continuous and piecewise-linear on [0, T - W] with slope changes only when `a` hits cum_t[i]
    (left-aligned) or `a + W` hits cum_t[k] (right-aligned). Evaluating both families plus {0, T-W}
    recovers the exact global continuous maximum over all real a in [0, T - W].
    """
    dts = np.asarray(pinch_dts, dtype=float)
    ps = np.asarray(pinch_ps, dtype=float)
    n = len(dts)
    w = float(w_win)
    if n == 0 or w <= 0.0:
        return {
            "window_duration": w,
            "window_full_coverage": False,
            "max_p_blade_window_mean_over_sy": None,
            "max_window_start_time": None,
            "max_window_end_time": None,
            "p_blade_pinch_tail_mean_over_sy": None,
        }
    cum_t = np.zeros(n + 1, dtype=float)
    cum_imp = np.zeros(n + 1, dtype=float)
    np.cumsum(dts, out=cum_t[1:])
    np.cumsum(ps * dts, out=cum_imp[1:])
    total_t = float(cum_t[-1])
    tol = 1e-12 * max(1.0, total_t, w)
    if total_t < w - tol:
        return {
            "window_duration": w,
            "window_full_coverage": False,
            "max_p_blade_window_mean_over_sy": None,
            "max_window_start_time": None,
            "max_window_end_time": None,
            "p_blade_pinch_tail_mean_over_sy": None,
        }

    def _eval_cum_imp(t_q: float, idx_hint: int) -> tuple[float, int]:
        if t_q <= 0.0:
            return 0.0, 0
        if t_q >= total_t:
            return float(cum_imp[n]), n - 1
        idx = idx_hint
        while idx + 1 < n and float(cum_t[idx + 1]) <= t_q:
            idx += 1
        return float(cum_imp[idx]) + float(ps[idx]) * (t_q - float(cum_t[idx])), idx

    best_mean = -1.0
    best_a = 0.0
    best_b = min(total_t, w)
    tail_mean = 0.0

    # Pass 1: Right-aligned vertices b = cum_t[k] (including endpoint b = total_t for tail_mean)
    left_ptr = 0
    for k in range(1, n + 1):
        b = float(cum_t[k])
        if b < w - tol:
            continue
        a = max(0.0, b - w)
        f_a, left_ptr = _eval_cum_imp(a, left_ptr)
        f_b = float(cum_imp[k])
        span = b - a
        denom = w if abs(span - w) <= tol else span
        mean_val = (f_b - f_a) / denom
        if mean_val > best_mean:
            best_mean = mean_val
            best_a = a
            best_b = b
        if k == n:
            tail_mean = mean_val

    # Pass 2: Left-aligned vertices a = cum_t[i] (including a = 0)
    right_ptr = 0
    t_max_a = max(0.0, total_t - w)
    for i in range(n):
        a = float(cum_t[i])
        if a > t_max_a + tol:
            break
        b = min(total_t, a + w)
        f_a = float(cum_imp[i])
        f_b, right_ptr = _eval_cum_imp(b, right_ptr)
        span = b - a
        denom = w if abs(span - w) <= tol else span
        mean_val = (f_b - f_a) / denom
        if mean_val > best_mean:
            best_mean = mean_val
            best_a = a
            best_b = b

    return {
        "window_duration": w,
        "window_full_coverage": True,
        "max_p_blade_window_mean_over_sy": float(best_mean),
        "max_window_start_time": float(best_a),
        "max_window_end_time": float(best_b),
        "p_blade_pinch_tail_mean_over_sy": float(tail_mean),
    }


def _compute_pinch_impulse_common_interval(
    pinch_dts: list[float] | np.ndarray,
    pinch_ps: list[float] | np.ndarray,
    t_limit: float,
) -> tuple[float, bool]:
    """Exact piecewise-constant integral of p(t) dt over [0, min(T_pinch, t_limit)]."""
    dts = np.asarray(pinch_dts, dtype=float)
    ps = np.asarray(pinch_ps, dtype=float)
    if len(dts) == 0 or t_limit <= 0.0:
        return 0.0, False
    t_acc = 0.0
    imp = 0.0
    for dt_k, p_k in zip(dts, ps):
        dt_f = float(dt_k)
        p_f = float(p_k)
        if t_acc + dt_f <= t_limit:
            imp += p_f * dt_f
            t_acc += dt_f
        else:
            rem = max(0.0, t_limit - t_acc)
            imp += p_f * rem
            t_acc = t_limit
            return float(imp), True
    covered = t_acc >= float(t_limit) - 1e-12
    return float(imp), bool(covered)


def _expected_arm_contract(
    *,
    contact: str,
    pinch_frac: float,
    shear_over_d: float,
    mu: float,
    seed: int,
    cells: int,
    dt_scale: float = 1.0,
    x_shift_phys: float = X_SHIFT_PHYS,
    schedule_mode: str = "stage2c_exact",
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    engine: Any = None,
    n_steps_override: int | None = None,
    root: Path = REPO,
) -> dict[str, Any]:
    """Build complete physical, geometric, schedule, and spec_sha256 invariants for a Stage 2C arm."""
    driver.require(contact in ("S", "F"), f"unknown contact {contact}")
    driver.require(schedule_mode in ("stage2c_exact", "legacy_stage2b"), f"unknown schedule_mode {schedule_mode}")
    driver.require(_is_strict_int(cells) and cells > 0, f"invalid cells {cells}")
    driver.require(_is_strict_int(seed) and seed > 0, f"invalid seed {seed}")
    driver.require(_is_finite_real(dt_scale) and float(dt_scale) > 0.0, f"invalid dt_scale {dt_scale}")
    driver.require(_is_finite_real(pinch_frac) and float(pinch_frac) > 0.0, f"invalid pinch_frac {pinch_frac}")
    driver.require(_is_finite_real(shear_over_d) and float(shear_over_d) >= 0.0, f"invalid shear_over_d {shear_over_d}")
    driver.require(_is_finite_real(mu) and float(mu) >= 0.0, f"invalid mu {mu}")
    driver.require(_is_finite_real(x_shift_phys), f"invalid x_shift_phys {x_shift_phys}")
    driver.require(_is_finite_real(limit_s) and float(limit_s) > 0.0, f"invalid limit_s {limit_s}")
    if n_steps_override is not None:
        driver.require(_is_strict_int(n_steps_override) and n_steps_override > 0, f"invalid n_steps_override {n_steps_override}")

    grid = int(round(int(cells) / D_SE))
    shift_cells_exact = float(x_shift_phys) * float(grid)
    x_shift_cells = int(round(shift_cells_exact))
    if schedule_mode == "stage2c_exact":
        driver.require(
            abs(shift_cells_exact - float(x_shift_cells)) < 1e-12,
            f"x_shift_phys={x_shift_phys} is not an exact integer cell shift at grid={grid}",
        )
        geom_grid_ref = GRID_REF
        h_path_ref = H_REF
    else:
        geom_grid_ref = grid
        h_path_ref = 1.0 / float(grid)

    am_center = np.array([0.50 + float(x_shift_cells) / float(grid), 0.22], dtype=float)
    se_centers = c2b.build_7disk_se_cluster_seeded(am_center, R_AM, R_SE, geom_grid_ref, seed=int(seed))
    se_centers_sha = hashlib.sha256(np.ascontiguousarray(se_centers, dtype=np.float64).tobytes()).hexdigest()
    x0, ids0, vol0 = cl.seed_cluster_disks(se_centers, R_SE, grid)
    _, d_minor0 = c2b._grain_minor_and_ar(x0, ids0, vol0, len(se_centers), D_SE)

    y_crown = float(am_center[1]) + R_AM
    y_top0 = float(np.max(se_centers[:, 1])) + R_SE
    h_clust0 = y_top0 - y_crown
    y_blade0 = y_top0 + 0.5 * h_path_ref
    u_pinch = float(pinch_frac) * h_clust0 + 0.8 * h_path_ref
    y_pinch_end = y_blade0 - u_pinch
    u_shear = float(shear_over_d) * D_SE
    u_common_25 = COMMON_PINCH_FRAC * h_clust0 + 0.8 * h_path_ref
    if schedule_mode == "stage2c_exact":
        y_rel_target = y_top0 + REL_CLEARANCE_FRAC * h_clust0
        u_rel = y_rel_target - y_pinch_end
        driver.require(u_rel > 0.0, f"non-positive u_rel={u_rel}")
    else:
        u_rel = 0.35 * h_clust0
        y_rel_target = y_pinch_end + u_rel

    min_am_surface_gap = float(np.min(np.linalg.norm(se_centers - am_center[None, :], axis=1)) - (R_AM + R_SE))
    obs_width_grid = 1.5 / float(grid)

    dt_cfl: float | None = None
    dt_nominal: float | None = None
    v_blade: float | None = None
    t_pinch: float | None = None
    t_shear: float | None = None
    t_rel: float | None = None
    t_hold_free: float | None = None
    w_win: float | None = None
    t_common_25: float | None = None
    n_pinch: int | None = None
    n_shear: int | None = None
    n_rel: int | None = None
    n_hold: int | None = None
    dt_pinch: float | None = None
    dt_shear: float | None = None
    dt_rel: float | None = None
    dt_hold: float | None = None
    planned_steps: int | None = None
    pinch_travel_actual: float | None = None
    shear_travel_actual: float | None = None
    rel_travel_actual: float | None = None
    sources_record: dict[str, Any] | None = None

    if engine is not None:
        sources_record = engine.source_record()
        mat = engine.solver.model
        dt_cfl = float(engine.u6b.step_size(type("S", (), {"DIAMETER": D_SE, "model": mat})(), int(cells)))
        dt_nominal = float(dt_scale) * dt_cfl
        c_s = math.sqrt(mat.MU / mat.RHO)
        v_blade = float(0.03 * c_s)
        t_pinch = u_pinch / v_blade
        t_shear = (u_shear / v_blade) if u_shear > 0.0 else 0.0
        t_rel = u_rel / v_blade
        t_hold_free = ((HOLD_FREE_DIST_FRAC * h_clust0) / v_blade) if schedule_mode == "stage2c_exact" else 0.0
        w_win = (WINDOW_DIST_FRAC * h_clust0) / v_blade
        t_common_25 = u_common_25 / v_blade

        if n_steps_override is None:
            n_pinch = int(math.ceil(t_pinch / dt_nominal))
            n_shear = int(math.ceil(t_shear / dt_nominal)) if t_shear > 0.0 else 0
            n_rel = int(math.ceil(t_rel / dt_nominal))
            n_hold = int(math.ceil(t_hold_free / dt_nominal)) if t_hold_free > 0.0 else 0
            if schedule_mode == "stage2c_exact":
                dt_pinch = t_pinch / float(n_pinch)
                dt_shear = (t_shear / float(n_shear)) if n_shear > 0 else 0.0
                dt_rel = t_rel / float(n_rel)
                dt_hold = (t_hold_free / float(n_hold)) if n_hold > 0 else 0.0
            else:
                dt_pinch = dt_nominal
                dt_shear = dt_nominal if n_shear > 0 else 0.0
                dt_rel = dt_nominal
                dt_hold = 0.0
        else:
            n_pinch = int(n_steps_override)
            n_shear = int(n_steps_override) if u_shear > 0.0 else 0
            n_rel = int(n_steps_override)
            n_hold = int(n_steps_override) if schedule_mode == "stage2c_exact" else 0
            dt_pinch = dt_nominal
            dt_shear = dt_nominal if n_shear > 0 else 0.0
            dt_rel = dt_nominal
            dt_hold = dt_nominal if n_hold > 0 else 0.0

        planned_steps = n_pinch + n_shear + n_rel + n_hold
        pinch_travel_actual = float(n_pinch * v_blade * dt_pinch)
        shear_travel_actual = float(n_shear * v_blade * dt_shear)
        rel_travel_actual = float(n_rel * v_blade * dt_rel)

    code_hashes = _code_hashes(root)
    spec_payload = {
        "registration": REGISTRATION,
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "schedule_mode": schedule_mode,
        "contact": contact,
        "seed": int(seed),
        "mu": float(mu),
        "cells": int(cells),
        "grid": int(grid),
        "grid_ref": int(geom_grid_ref),
        "x_shift_phys": round(float(x_shift_cells) / float(grid), 12),
        "x_shift_cells": int(x_shift_cells),
        "pinch_frac": float(pinch_frac),
        "shear_over_d": float(shear_over_d),
        "dt_scale": float(dt_scale),
        "y_blade0": round(float(y_blade0), 12),
        "y_pinch_end": round(float(y_pinch_end), 12),
        "y_rel_target": round(float(y_rel_target), 12),
        "u_pinch": round(float(u_pinch), 12),
        "u_shear": round(float(u_shear), 12),
        "u_rel": round(float(u_rel), 12),
        "rel_clearance_frac": REL_CLEARANCE_FRAC if schedule_mode == "stage2c_exact" else 0.35,
        "hold_free_dist_frac": HOLD_FREE_DIST_FRAC if schedule_mode == "stage2c_exact" else 0.0,
        "window_dist_frac": WINDOW_DIST_FRAC,
        "common_pinch_frac": COMMON_PINCH_FRAC,
        "obs_width_phys": round(OBS_WIDTH_PHYS, 12),
        "obs_width_grid": round(obs_width_grid, 12),
        "se_centers0_sha256": se_centers_sha,
        "n_se_disks": int(len(se_centers)),
        "n_se_points": int(len(x0)),
        "limit_s": float(limit_s),
        "has_step_override": n_steps_override is not None,
        "n_steps_override": int(n_steps_override) if n_steps_override is not None else None,
        "dt_nominal": None if dt_nominal is None else round(dt_nominal, 15),
        "n_pinch": n_pinch,
        "n_shear": n_shear,
        "n_rel": n_rel,
        "n_hold": n_hold,
        "dt_pinch": None if dt_pinch is None else round(dt_pinch, 15),
        "dt_shear": None if dt_shear is None else round(dt_shear, 15),
        "dt_rel": None if dt_rel is None else round(dt_rel, 15),
        "dt_hold": None if dt_hold is None else round(dt_hold, 15),
        "pinned_sources": sources_record,
        "code_hashes": code_hashes,
    }
    spec_sha256 = _canonical_json_sha256(spec_payload)

    return {
        "registration": REGISTRATION,
        "schedule_mode": schedule_mode,
        "contact": contact,
        "pinch_frac": float(pinch_frac),
        "shear_over_d": float(shear_over_d),
        "mu": float(mu),
        "seed": int(seed),
        "cells": int(cells),
        "grid": int(grid),
        "grid_ref": int(geom_grid_ref),
        "h_path_ref": float(h_path_ref),
        "x_shift_phys": float(x_shift_cells) / float(grid),
        "x_shift_cells": int(x_shift_cells),
        "dt_scale": float(dt_scale),
        "d_se": D_SE,
        "r_se": R_SE,
        "r_am": R_AM,
        "h_clust0": float(h_clust0),
        "y_top0": float(y_top0),
        "y_blade0": float(y_blade0),
        "y_pinch_end": float(y_pinch_end),
        "y_rel_target": float(y_rel_target),
        "u_pinch": float(u_pinch),
        "u_shear": float(u_shear),
        "u_rel": float(u_rel),
        "u_common_25": float(u_common_25),
        "min_am_surface_gap": float(min_am_surface_gap),
        "obs_width_phys": OBS_WIDTH_PHYS,
        "obs_width_grid": obs_width_grid,
        "n_se_disks": int(len(se_centers)),
        "n_se_points": int(len(x0)),
        "total_se_vol": float(np.sum(vol0)),
        "d_minor0": float(d_minor0),
        "am_center": am_center,
        "se_centers0": se_centers,
        "se_centers0_sha256": se_centers_sha,
        "limit_s": float(limit_s),
        "dt_cfl": dt_cfl,
        "dt_nominal": dt_nominal,
        "v_blade": v_blade,
        "t_pinch": t_pinch,
        "t_shear": t_shear,
        "t_rel": t_rel,
        "t_hold_free": t_hold_free,
        "w_win": w_win,
        "t_common_25": t_common_25,
        "n_pinch": n_pinch,
        "n_shear": n_shear,
        "n_rel": n_rel,
        "n_hold": n_hold,
        "dt_pinch": dt_pinch,
        "dt_shear": dt_shear,
        "dt_rel": dt_rel,
        "dt_hold": dt_hold,
        "planned_steps": planned_steps,
        "pinch_travel_actual": pinch_travel_actual,
        "shear_travel_actual": shear_travel_actual,
        "rel_travel_actual": rel_travel_actual,
        "has_step_override": n_steps_override is not None,
        "n_steps_override": int(n_steps_override) if n_steps_override is not None else None,
        "pinned_sources": sources_record,
        "code_hashes": code_hashes,
        "spec_sha256": spec_sha256,
    }


def build_stage2c_specs(out_root: Path, *, limit_s: float = DEFAULT_ARM_LIMIT_S) -> list[dict[str, Any]]:
    """Build the 36 preregistered Stage 2C arms, ordered longest-first (LPT) for 20-CPU balance."""
    raw_specs: list[dict[str, Any]] = []

    def _add(
        *,
        block: str,
        seed: int,
        cells: int,
        dt_scale: float,
        pinch_frac: float,
        mu: float,
        contact: str,
    ) -> None:
        mu_tag = f"{int(round(mu * 100)):02d}"
        pf_tag = f"{int(round(pinch_frac * 100)):02d}"
        dt_tag = "DT10" if math.isclose(dt_scale, 1.0, abs_tol=1e-12) else "DT05"
        arm_id = f"C2C_{contact}_S{seed}_C{cells:02d}_MU{mu_tag}_{dt_tag}_PF{pf_tag}"
        work_score = (float(cells) ** 3) * (1.0 / float(dt_scale)) * (1.0 + float(pinch_frac))
        raw_specs.append(
            {
                "arm_id": arm_id,
                "block": block,
                "contact": contact,
                "mode": "SHEAR",
                "seed": int(seed),
                "cells": int(cells),
                "dt_scale": float(dt_scale),
                "pinch_frac": float(pinch_frac),
                "shear_over_d": 1.20,
                "mu": float(mu),
                "x_shift_phys": X_SHIFT_PHYS,
                "limit_s": float(limit_s),
                "out_root": str(out_root),
                "_work_score": work_score,
            }
        )

    for block, seed in (("A1_GRID_S202", 202), ("A2_GRID_S101", 101)):
        for cells in (12, 18, 24):
            for mu in (0.0, 0.5):
                for contact in ("F", "S"):
                    _add(block=block, seed=seed, cells=cells, dt_scale=1.0, pinch_frac=0.40, mu=mu, contact=contact)

    for block, cells in (("B1_DT_12C_S202", 12), ("B2_DT_24C_S202", 24)):
        for mu in (0.0, 0.5):
            for contact in ("F", "S"):
                _add(block=block, seed=202, cells=cells, dt_scale=0.5, pinch_frac=0.40, mu=mu, contact=contact)

    for pf in (0.25, 0.55):
        for contact in ("F", "S"):
            _add(block="C_DEPTH_12C_S202", seed=202, cells=12, dt_scale=1.0, pinch_frac=pf, mu=0.5, contact=contact)

    assert len(raw_specs) == 36
    assert len({s["arm_id"] for s in raw_specs}) == 36
    raw_specs.sort(key=lambda s: (-s["_work_score"], s["arm_id"]))
    for s in raw_specs:
        s.pop("_work_score", None)
    return raw_specs


@contextlib.contextmanager
def _exclusive_run_lock(run_dir: Path, *, purpose: str) -> Iterator[Path]:
    """Cross-platform OS kernel advisory exclusive file lock (S2C-04).

    Uses fcntl.flock(LOCK_EX|LOCK_NB) on POSIX and msvcrt.locking(LK_NBLCK, 1) on Windows.
    Held across the full read->verify->publish lifecycle in BOTH RUN_ALL and ANALYZE_ONLY.
    Never unlinks the lockfile (preventing inode races), and is released immediately by the
    OS kernel if the owning process terminates abnormally (e.g., SIGKILL / os._exit).
    """
    run_dir.mkdir(parents=True, exist_ok=True)
    lock_path = run_dir / ".stage2c_run.lock"
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o644)
    locked = False
    try:
        try:
            if fcntl is not None:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            elif msvcrt is not None:
                os.lseek(fd, 0, os.SEEK_SET)
                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                raise RuntimeError("no OS file-locking backend available")
            locked = True
        except OSError as exc:
            raise RuntimeError(f"active Stage 2C lock held at {lock_path}") from exc

        held_payload = (
            json.dumps(
                {
                    "pid": os.getpid(),
                    "host": socket.gethostname(),
                    "purpose": purpose,
                    "state": "HELD",
                    "acquired_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                },
                indent=2,
            )
            + "\n"
        ).encode("utf-8")
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, held_payload)
        os.ftruncate(fd, len(held_payload))
        os.fsync(fd)
        yield lock_path
    finally:
        if locked:
            try:
                rel_payload = (
                    json.dumps(
                        {
                            "pid": os.getpid(),
                            "host": socket.gethostname(),
                            "purpose": purpose,
                            "state": "RELEASED",
                            "released_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                        },
                        indent=2,
                    )
                    + "\n"
                ).encode("utf-8")
                os.lseek(fd, 0, os.SEEK_SET)
                os.write(fd, rel_payload)
                os.ftruncate(fd, len(rel_payload))
                os.fsync(fd)
            except OSError:
                pass
            try:
                if fcntl is not None:
                    fcntl.flock(fd, fcntl.LOCK_UN)
                elif msvcrt is not None:
                    os.lseek(fd, 0, os.SEEK_SET)
                    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
        os.close(fd)


def _quarantine_dir(src_dir: Path, parent_root: Path, arm_id: str, reason: str) -> Path:
    """Move an unverified/interrupted/time-limited directory into _preserved_incomplete without deleting bytes."""
    q_root = parent_root / "_preserved_incomplete"
    q_root.mkdir(parents=True, exist_ok=True)
    dst = q_root / f"{arm_id}_{time.time_ns()}_{reason}"
    orig_name = src_dir.name
    shutil.move(str(src_dir), str(dst))
    provisional_status: Any = None
    res_p = dst / "result.json"
    if res_p.is_file():
        try:
            parsed = json.loads(res_p.read_text(encoding="utf-8"))
            if isinstance(parsed, dict):
                provisional_status = parsed.get("status")
        except Exception:
            provisional_status = "UNPARSEABLE"
    file_hashes: dict[str, str] = {}
    for p in sorted(dst.iterdir()):
        if p.is_file() and p.name != "quarantine_meta.json":
            try:
                file_hashes[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
            except OSError:
                pass
    meta = {
        "arm_id": arm_id,
        "disposition": reason,
        "provisional_status": provisional_status,
        "file_complete": False,
        "endpoint_complete": False,
        "original_dir_name": orig_name,
        "preserved_file_sha256": file_hashes,
        "quarantined_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    c2b._atomic_write_json(dst / "quarantine_meta.json", meta)
    return dst


def _is_canonical_existing_arm(out: Path) -> bool:
    """Detect whether out already holds a canonical (non-override) arm regardless of its budget/contract."""
    if not out.is_dir():
        return False
    res_p = out / "result.json"
    rcpt_p = out / "receipt.json"
    if not (res_p.is_file() and rcpt_p.is_file()):
        return False
    try:
        res_obj = json.loads(res_p.read_text(encoding="utf-8"))
        rcpt_obj = json.loads(rcpt_p.read_text(encoding="utf-8"))
        if not isinstance(res_obj, dict) or not isinstance(rcpt_obj, dict):
            return False
        if res_obj.get("has_step_override") is True:
            return False
        if res_obj.get("n_steps_override") is not None:
            return False
        if res_obj.get("status") in _VALID_ARM_STATUSES:
            return True
    except Exception:
        return False
    return False


def _verify_trace_and_metrics(
    trace_path: Path,
    *,
    steps_done: int,
    status: str,
    contract: dict[str, Any],
    domain_exit: dict[str, Any] | None,
    prev_res: dict[str, Any],
) -> tuple[bool, dict[str, Any] | None]:
    """Strict trace.csv verifier (S2C-01, S2C-02, S2C-03 / R2-01).

    Verifies exact header, row width, contiguous step/time/dt/phase/blade-(x,y), non-negative
    unilateral forces, mean_d_minor, AND recomputes EVERY published scalar & phase snapshot in result.json.
    Returns (ok, final_row_shape_and_contact_snapshot) for direct parity checking against final_state.npz.
    """
    try:
        with trace_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header or any((not isinstance(c, str)) or (not c.strip()) for c in header):
                return False, None
            if len(set(header)) != len(header) or len({c.strip() for c in header}) != len(header):
                return False, None
            if tuple(header) != STAGE2C_COLS:
                return False, None
            expected_cols = len(STAGE2C_COLS)

            has_sched = (
                contract.get("n_pinch") is not None
                and contract.get("n_shear") is not None
                and contract.get("n_rel") is not None
                and contract.get("n_hold") is not None
                and contract.get("v_blade") is not None
                and contract.get("dt_pinch") is not None
            )
            n_pinch = int(contract["n_pinch"]) if has_sched else 0
            n_shear = int(contract["n_shear"]) if has_sched else 0
            n_rel = int(contract["n_rel"]) if has_sched else 0
            n_hold = int(contract["n_hold"]) if has_sched else 0
            dt_pinch = float(contract["dt_pinch"]) if has_sched else 0.0
            dt_shear = float(contract["dt_shear"]) if has_sched else 0.0
            dt_rel = float(contract["dt_rel"]) if has_sched else 0.0
            dt_hold = float(contract["dt_hold"]) if has_sched else 0.0
            v_blade = float(contract["v_blade"]) if has_sched else 0.0
            y_blade0 = float(contract["y_blade0"])
            h_path_ref = float(contract["h_path_ref"])
            h_clust0 = float(contract["h_clust0"])
            d_se = float(contract["d_se"])
            d_minor0 = float(contract["d_minor0"])
            n_disks_c = int(contract["n_se_disks"])
            traj_tol = 2e-6

            def _expected_phase(step_idx: int) -> str | None:
                if step_idx == 0:
                    return "INITIAL"
                if step_idx <= n_pinch:
                    return "PINCH"
                if step_idx <= n_pinch + n_shear:
                    return "SHEAR"
                if step_idx <= n_pinch + n_shear + n_rel:
                    return "RELEASE"
                if step_idx <= n_pinch + n_shear + n_rel + n_hold:
                    return "HOLD_FREE"
                return None

            row_count = 0
            t_exp = 0.0
            y_exp = y_blade0
            x_exp = 0.0
            pinch_dts: list[float] = []
            pinch_ps: list[float] = []
            peak_p_all = 0.0
            peak_p_pinch_obs = 0.0
            max_load_step = 0
            max_load_time = 0.0
            max_load_phase = "INITIAL"
            max_load_y_blade: float | None = None
            theta_phys_at_max = 0.0
            theta_grid_at_max = 0.0
            peak_cov_phys = 0.0
            peak_cov_grid = 0.0
            max_arc_phys_step = 0
            max_arc_grid_step = 0
            min_blade_n = math.inf
            min_am_n = math.inf
            hold_free_max_p = 0.0
            hold_free_seen = 0
            p_last_pinch_obs = 0.0
            cl_ar_init = 0.0
            gr_ar_init = 0.0
            last_row_snap: dict[str, Any] | None = None
            last_t = 0.0
            pinch_end_row: dict[str, Any] | None = None
            rel_end_row: dict[str, Any] | None = None

            for expected_step, row in enumerate(reader):
                if len(row) != expected_cols:
                    return False, None
                if row[0] != str(expected_step):
                    return False, None
                t_val = float(row[1])
                dt_val = float(row[2])
                ph = row[3]
                yv = float(row[4])
                xv_over_d = float(row[5])
                p_bn = float(row[6])
                p_bt = float(row[7])
                f_amn = float(row[8])
                cl_ar = float(row[9])
                gr_ar = float(row[10])
                dmin_val = float(row[11])
                cov_phys = float(row[12])
                nt_phys = int(row[13])
                cov_grid = float(row[14])
                nt_grid = int(row[15])
                ke_se = float(row[16])

                if not all(
                    math.isfinite(val)
                    for val in (t_val, dt_val, yv, xv_over_d, p_bn, p_bt, f_amn, cl_ar, gr_ar, dmin_val, cov_phys, cov_grid, ke_se)
                ):
                    return False, None
                if dmin_val <= 0.0 or not (0 <= nt_phys <= n_disks_c and 0 <= nt_grid <= n_disks_c):
                    return False, None
                last_row_snap = {
                    "cluster_ar": cl_ar,
                    "mean_grain_ar": gr_ar,
                    "mean_d_minor": dmin_val,
                    "theta_cov_phys_deg": cov_phys,
                    "n_se_touch_phys": nt_phys,
                    "theta_cov_grid_deg": cov_grid,
                    "n_se_touch_grid": nt_grid,
                }
                last_t = t_val

                if expected_step == 0:
                    if ph != "INITIAL" or abs(t_val) > 1e-12 or abs(dt_val) > 1e-12:
                        return False, None
                    if abs(yv - y_blade0) > traj_tol or abs(xv_over_d * d_se) > traj_tol:
                        return False, None
                    if abs(dmin_val - d_minor0) > 2e-6:
                        return False, None
                    cl_ar_init = cl_ar
                    gr_ar_init = gr_ar
                    theta_phys_at_max = cov_phys
                    theta_grid_at_max = cov_grid
                    peak_cov_phys = cov_phys
                    peak_cov_grid = cov_grid
                else:
                    if dt_val <= 0.0:
                        return False, None
                    if has_sched:
                        exp_ph = _expected_phase(expected_step)
                        if ph != exp_ph:
                            return False, None
                        if ph == "PINCH":
                            dt_e = dt_pinch
                            y_exp -= v_blade * dt_e
                        elif ph == "SHEAR":
                            dt_e = dt_shear
                            x_exp += v_blade * dt_e
                        elif ph == "RELEASE":
                            dt_e = dt_rel
                            y_exp += v_blade * dt_e
                        elif ph == "HOLD_FREE":
                            dt_e = dt_hold
                        else:
                            return False, None
                        t_exp += dt_e
                        if abs(dt_val - dt_e) > 1e-10 or abs(t_val - t_exp) > 1e-6:
                            return False, None
                        if abs(yv - y_exp) > traj_tol or abs(xv_over_d * d_se - x_exp) > traj_tol:
                            return False, None

                    min_blade_n = min(min_blade_n, p_bn)
                    min_am_n = min(min_am_n, f_amn)
                    if p_bn > peak_p_all:
                        peak_p_all = p_bn
                        max_load_step = expected_step
                        max_load_time = t_val
                        max_load_phase = ph
                        max_load_y_blade = yv
                        theta_phys_at_max = cov_phys
                        theta_grid_at_max = cov_grid
                    if ph == "PINCH":
                        pinch_dts.append(dt_val)
                        pinch_ps.append(p_bn)
                        p_last_pinch_obs = p_bn
                        if p_bn > peak_p_pinch_obs:
                            peak_p_pinch_obs = p_bn
                        if has_sched and expected_step == n_pinch:
                            pinch_end_row = {
                                "step": expected_step,
                                "time": t_val,
                                "y_blade": yv,
                                "p_blade_n_over_sy": p_bn,
                                "theta_cov_phys_deg": cov_phys,
                                "n_se_touch_phys": nt_phys,
                                "theta_cov_grid_deg": cov_grid,
                                "n_se_touch_grid": nt_grid,
                                "mean_grain_ar": gr_ar,
                                "mean_d_minor": round(dmin_val, 6),
                                "flat_pct_vs_init_discrete": round(100.0 * (1.0 - dmin_val / max(d_minor0, 1e-12)), 3),
                            }
                    elif ph == "RELEASE":
                        if has_sched and expected_step == n_pinch + n_shear + n_rel:
                            rel_end_row = {
                                "step": expected_step,
                                "time": t_val,
                                "y_blade": yv,
                                "theta_cov_phys_deg": cov_phys,
                                "n_se_touch_phys": nt_phys,
                                "theta_cov_grid_deg": cov_grid,
                                "n_se_touch_grid": nt_grid,
                                "mean_grain_ar": gr_ar,
                                "mean_d_minor": round(dmin_val, 6),
                                "flat_pct_vs_init_discrete": round(100.0 * (1.0 - dmin_val / max(d_minor0, 1e-12)), 3),
                            }
                    elif ph == "HOLD_FREE":
                        hold_free_seen += 1
                        hold_free_max_p = max(hold_free_max_p, p_bn)
                    if cov_phys > peak_cov_phys:
                        peak_cov_phys = cov_phys
                        max_arc_phys_step = expected_step
                    if cov_grid > peak_cov_grid:
                        peak_cov_grid = cov_grid
                        max_arc_grid_step = expected_step

                row_count += 1

            if row_count != steps_done + 1:
                return False, None
            if min_blade_n < 0.0 or min_am_n < 0.0:
                return False, None

            pinch_complete = bool(has_sched and steps_done >= n_pinch)
            release_complete = bool(has_sched and steps_done >= n_pinch + n_shear + n_rel)

            if has_sched:
                if status.startswith("DOMAIN_EXIT_"):
                    exp_exit_phase = _expected_phase(steps_done + 1)
                    if exp_exit_phase is None or status != f"DOMAIN_EXIT_{exp_exit_phase}":
                        return False, None
                    if not isinstance(domain_exit, dict) or domain_exit.get("exit_phase") != exp_exit_phase:
                        return False, None

            # Verify initial & end times, min forces, and peaks
            if not _is_finite_real(prev_res.get("sim_time_end")) or not math.isclose(
                last_t, float(prev_res["sim_time_end"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False, None
            if not _is_finite_real(prev_res.get("cluster_ar_initial")) or not math.isclose(
                cl_ar_init, float(prev_res["cluster_ar_initial"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False, None
            if not _is_finite_real(prev_res.get("mean_grain_ar_initial")) or not math.isclose(
                gr_ar_init, float(prev_res["mean_grain_ar_initial"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False, None
            if not _is_finite_real(prev_res.get("min_blade_n_over_sy")) or not math.isclose(
                0.0 if math.isinf(min_blade_n) else min_blade_n,
                float(prev_res["min_blade_n_over_sy"]),
                rel_tol=1e-7,
                abs_tol=1e-7,
            ):
                return False, None
            if not _is_finite_real(prev_res.get("min_am_n_over_sy")) or not math.isclose(
                0.0 if math.isinf(min_am_n) else min_am_n,
                float(prev_res["min_am_n_over_sy"]),
                rel_tol=1e-7,
                abs_tol=1e-7,
            ):
                return False, None
            if not _is_finite_real(prev_res.get("peak_p_blade_over_sy")) or not math.isclose(
                peak_p_all, float(prev_res["peak_p_blade_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
            ):
                return False, None
            if not _is_finite_real(prev_res.get("peak_p_blade_pinch_observed_over_sy")) or not math.isclose(
                peak_p_pinch_obs, float(prev_res["peak_p_blade_pinch_observed_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
            ):
                return False, None
            if pinch_complete:
                if not _is_finite_real(prev_res.get("peak_p_blade_pinch_over_sy")) or not math.isclose(
                    peak_p_pinch_obs, float(prev_res["peak_p_blade_pinch_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
            elif prev_res.get("peak_p_blade_pinch_over_sy") is not None:
                return False, None

            if not _is_strict_int(prev_res.get("max_load_step")) or prev_res["max_load_step"] != max_load_step:
                return False, None
            if prev_res.get("max_load_phase") != max_load_phase:
                return False, None
            if not _is_finite_real(prev_res.get("max_load_time")) or not math.isclose(
                max_load_time, float(prev_res["max_load_time"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False, None

            # S2C-03: Recompute and verify max_load_pinch_frac from raw trace y_blade!
            if max_load_phase == "PINCH" and max_load_y_blade is not None:
                exp_mlpf = round(((y_blade0 - max_load_y_blade) - 0.8 * h_path_ref) / h_clust0, 6)
                if not _is_finite_real(prev_res.get("max_load_pinch_frac")) or abs(
                    exp_mlpf - float(prev_res["max_load_pinch_frac"])
                ) > 2e-5:
                    return False, None
            elif prev_res.get("max_load_pinch_frac") is not None:
                return False, None

            if not _is_strict_int(prev_res.get("max_arc_phys_step")) or prev_res["max_arc_phys_step"] != max_arc_phys_step:
                return False, None
            if not _is_strict_int(prev_res.get("max_arc_grid_step")) or prev_res["max_arc_grid_step"] != max_arc_grid_step:
                return False, None
            if not _is_strict_int(prev_res.get("hold_free_steps_done")) or prev_res["hold_free_steps_done"] != hold_free_seen:
                return False, None

            # S2C-03: Verify ALL fields of end_of_pinch_snapshot & end_of_release_snapshot (including flat_pct!)
            def _check_snap(expected_row: dict[str, Any] | None, rec_snap: Any) -> bool:
                if expected_row is None:
                    return rec_snap is None
                if not isinstance(rec_snap, dict) or set(rec_snap.keys()) != set(expected_row.keys()):
                    return False
                for sk, sv in expected_row.items():
                    if isinstance(sv, int):
                        if not _is_strict_int(rec_snap.get(sk)) or rec_snap[sk] != sv:
                            return False
                    else:
                        tol_abs = 2e-3 if sk == "flat_pct_vs_init_discrete" else 1e-5
                        if not _is_finite_real(rec_snap.get(sk)) or abs(float(rec_snap[sk]) - float(sv)) > max(
                            tol_abs, 1e-6 * abs(float(sv))
                        ):
                            return False
                return True

            if not _check_snap(pinch_end_row, prev_res.get("end_of_pinch_snapshot")):
                return False, None
            if not _check_snap(rel_end_row, prev_res.get("end_of_release_snapshot")):
                return False, None

            if not _is_finite_real(prev_res.get("theta_cov_phys_at_max_load_deg")) or not math.isclose(
                theta_phys_at_max, float(prev_res["theta_cov_phys_at_max_load_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False, None
            if not _is_finite_real(prev_res.get("theta_cov_grid_at_max_load_deg")) or not math.isclose(
                theta_grid_at_max, float(prev_res["theta_cov_grid_at_max_load_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False, None
            if not _is_finite_real(prev_res.get("theta_cov_phys_whole_trace_max_deg")) or not math.isclose(
                peak_cov_phys, float(prev_res["theta_cov_phys_whole_trace_max_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False, None
            if not _is_finite_real(prev_res.get("theta_cov_grid_whole_trace_max_deg")) or not math.isclose(
                peak_cov_grid, float(prev_res["theta_cov_grid_whole_trace_max_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False, None

            # S2C-01: Verify BOTH observed-prefix and completed-phase gated PINCH impulse/work/end-pressure/window fields!
            pinch_imp_obs = (
                float(np.sum(np.asarray(pinch_ps, dtype=float) * np.asarray(pinch_dts, dtype=float))) if pinch_dts else 0.0
            )
            if not _is_finite_real(prev_res.get("pinch_impulse_observed")) or not math.isclose(
                pinch_imp_obs, float(prev_res["pinch_impulse_observed"]), rel_tol=1e-7, abs_tol=1e-7
            ):
                return False, None
            if pinch_complete:
                if not _is_finite_real(prev_res.get("pinch_impulse_total")) or not math.isclose(
                    pinch_imp_obs, float(prev_res["pinch_impulse_total"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
            elif prev_res.get("pinch_impulse_total") is not None:
                return False, None

            if not _is_finite_real(prev_res.get("p_blade_last_pinch_observed_over_sy")) or not math.isclose(
                p_last_pinch_obs, float(prev_res["p_blade_last_pinch_observed_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
            ):
                return False, None
            if pinch_complete:
                if not _is_finite_real(prev_res.get("p_blade_at_pinch_end_over_sy")) or not math.isclose(
                    p_last_pinch_obs, float(prev_res["p_blade_at_pinch_end_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
            elif prev_res.get("p_blade_at_pinch_end_over_sy") is not None:
                return False, None

            if has_sched:
                pinch_work_obs = pinch_imp_obs * v_blade / d_se
                if not _is_finite_real(prev_res.get("pinch_work_observed_norm")) or not math.isclose(
                    pinch_work_obs, float(prev_res["pinch_work_observed_norm"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
                if pinch_complete:
                    if not _is_finite_real(prev_res.get("pinch_work_norm")) or not math.isclose(
                        pinch_work_obs, float(prev_res["pinch_work_norm"]), rel_tol=1e-7, abs_tol=1e-7
                    ):
                        return False, None
                elif prev_res.get("pinch_work_norm") is not None:
                    return False, None

                imp_c25_obs, cov_c25 = _compute_pinch_impulse_common_interval(
                    pinch_dts, pinch_ps, float(contract["t_common_25"])
                )
                if prev_res.get("pinch_impulse_common_25_covered") is not cov_c25:
                    return False, None
                if not _is_finite_real(prev_res.get("pinch_impulse_common_25_observed")) or not math.isclose(
                    imp_c25_obs, float(prev_res["pinch_impulse_common_25_observed"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
                if cov_c25:
                    if not _is_finite_real(prev_res.get("pinch_impulse_common_25")) or not math.isclose(
                        imp_c25_obs, float(prev_res["pinch_impulse_common_25"]), rel_tol=1e-7, abs_tol=1e-7
                    ):
                        return False, None
                elif prev_res.get("pinch_impulse_common_25") is not None:
                    return False, None

                # S2C-02: Exact continuous fixed-window maximum mean verification
                w_stats = _exact_pinch_window_stats(pinch_dts, pinch_ps, float(contract["w_win"]))
                if prev_res.get("window_full_coverage") is not w_stats["window_full_coverage"]:
                    return False, None
                if w_stats["window_full_coverage"]:
                    if not _is_finite_real(prev_res.get("max_p_blade_window_mean_over_sy")) or not math.isclose(
                        float(w_stats["max_p_blade_window_mean_over_sy"]),
                        float(prev_res["max_p_blade_window_mean_over_sy"]),
                        rel_tol=1e-7,
                        abs_tol=1e-7,
                    ):
                        return False, None
                    if not _is_finite_real(prev_res.get("max_window_start_time")) or not math.isclose(
                        float(w_stats["max_window_start_time"]),
                        float(prev_res["max_window_start_time"]),
                        rel_tol=1e-6,
                        abs_tol=1e-6,
                    ):
                        return False, None
                    if not _is_finite_real(prev_res.get("max_window_end_time")) or not math.isclose(
                        float(w_stats["max_window_end_time"]),
                        float(prev_res["max_window_end_time"]),
                        rel_tol=1e-6,
                        abs_tol=1e-6,
                    ):
                        return False, None
                    if pinch_complete:
                        if not _is_finite_real(prev_res.get("p_blade_pinch_tail_mean_over_sy")) or not math.isclose(
                            float(w_stats["p_blade_pinch_tail_mean_over_sy"]),
                            float(prev_res["p_blade_pinch_tail_mean_over_sy"]),
                            rel_tol=1e-7,
                            abs_tol=1e-7,
                        ):
                            return False, None
                    elif prev_res.get("p_blade_pinch_tail_mean_over_sy") is not None:
                        return False, None
                else:
                    for wk in (
                        "max_p_blade_window_mean_over_sy",
                        "max_window_start_time",
                        "max_window_end_time",
                        "p_blade_pinch_tail_mean_over_sy",
                    ):
                        if prev_res.get(wk) is not None:
                            return False, None

            if hold_free_seen > 0:
                if not _is_finite_real(prev_res.get("hold_free_max_p_blade_over_sy")) or not math.isclose(
                    hold_free_max_p, float(prev_res["hold_free_max_p_blade_over_sy"]), rel_tol=1e-7, abs_tol=1e-7
                ):
                    return False, None
                if prev_res.get("hold_free_contact_free") is not (hold_free_max_p == 0.0):
                    return False, None
            else:
                if not _is_finite_real(prev_res.get("hold_free_max_p_blade_over_sy")) or float(
                    prev_res["hold_free_max_p_blade_over_sy"]
                ) != 0.0:
                    return False, None
                if prev_res.get("hold_free_contact_free") is not False:
                    return False, None

            if prev_res.get("release_complete") is not release_complete:
                return False, None
        return True, last_row_snap
    except (OSError, ValueError, TypeError, KeyError):
        return False, None


def _verify_final_state_npz_stage2c(
    npz_path: Path,
    expected_sha: str,
    *,
    contract: dict[str, Any],
    prev_res: dict[str, Any],
    trace_final_snap: dict[str, Any] | None = None,
) -> bool:
    """Verify final_state.npz SHA-256, array contracts, and ALL dual-width endpoint observables."""
    try:
        if not npz_path.is_file() or npz_path.stat().st_size <= 0:
            return False
        raw = npz_path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != expected_sha:
            return False
        with np.load(npz_path) as data:
            for k in _NPZ_REQUIRED_KEYS:
                if k not in data.files:
                    return False
                arr = data[k]
                if arr.size == 0 or not np.isfinite(arr).all():
                    return False
            se_x = data["se_x"]
            se_ids = data["se_ids"]
            se_vol = data["se_vol"]
            se_centers0 = data["se_centers0"]
            am_x = data["am_x"]
            am_r = data["am_r"]

            if se_x.ndim != 2 or se_x.shape[1] != 2:
                return False
            n_pts = int(se_x.shape[0])
            if se_ids.ndim != 1 or se_ids.shape != (n_pts,) or not np.issubdtype(se_ids.dtype, np.integer):
                return False
            if se_vol.ndim != 1 or se_vol.shape != (n_pts,) or not np.all(se_vol > 0.0):
                return False
            if se_centers0.ndim != 2 or se_centers0.shape[1] != 2 or am_x.shape != (2,) or am_r.shape != (1,):
                return False
            n_disks = int(se_centers0.shape[0])
            if set(int(v) for v in np.unique(se_ids)) != set(range(n_disks)):
                return False

            if n_disks != contract["n_se_disks"] or n_pts != contract["n_se_points"]:
                return False
            if not np.allclose(am_x, contract["am_center"], rtol=0.0, atol=1e-12):
                return False
            if not np.allclose(am_r, np.array([contract["r_am"]]), rtol=0.0, atol=1e-12):
                return False
            if not np.allclose(se_centers0, contract["se_centers0"], rtol=0.0, atol=1e-12):
                return False
            if not np.isclose(float(np.sum(se_vol)), contract["total_se_vol"], rtol=1e-6, atol=1e-12):
                return False

            if not _is_strict_int(prev_res.get("n_se_disks")) or prev_res["n_se_disks"] != n_disks:
                return False
            if not _is_strict_int(prev_res.get("n_se_points")) or prev_res["n_se_points"] != n_pts:
                return False

            d_se = float(contract["d_se"])
            grid_eff = int(contract["grid"])
            dmin_init0 = float(contract["d_minor0"])
            ar_npz, dmin_npz = c2b._grain_minor_and_ar(se_x, se_ids, se_vol, n_disks, d_se)
            if not _is_finite_real(prev_res.get("mean_d_minor_initial")) or abs(
                round(dmin_init0, 6) - float(prev_res["mean_d_minor_initial"])
            ) > 2e-6:
                return False
            if not _is_finite_real(prev_res.get("mean_grain_ar_final")) or not math.isclose(
                ar_npz, float(prev_res["mean_grain_ar_final"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False
            if not _is_finite_real(prev_res.get("mean_d_minor_final")) or abs(
                round(dmin_npz, 6) - float(prev_res["mean_d_minor_final"])
            ) > 2e-6:
                return False
            flat_init_exp = round(100.0 * (1.0 - dmin_npz / max(dmin_init0, 1e-12)), 3)
            flat_nom_exp = round(100.0 * (1.0 - dmin_npz / d_se), 3)
            if not _is_finite_real(prev_res.get("flat_pct_vs_init_discrete")) or abs(
                flat_init_exp - float(prev_res["flat_pct_vs_init_discrete"])
            ) > 2e-3:
                return False
            if not _is_finite_real(prev_res.get("flat_pct_vs_nominal_d_se")) or abs(
                flat_nom_exp - float(prev_res["flat_pct_vs_nominal_d_se"])
            ) > 2e-3:
                return False
            cl_ar_npz = float(pilot.compute_shape_metrics(se_x, se_vol, d_se)["aspect_ratio"])
            if not _is_finite_real(prev_res.get("cluster_ar_final")) or not math.isclose(
                cl_ar_npz, float(prev_res["cluster_ar_final"]), rel_tol=1e-6, abs_tol=1e-6
            ):
                return False

            cov_phys_npz, _ = _compute_conformal_arc_deg_width(se_x, am_x, float(am_r[0]), float(contract["obs_width_phys"]))
            cov_grid_npz, _ = _compute_conformal_arc_deg_width(se_x, am_x, float(am_r[0]), float(contract["obs_width_grid"]))
            nt_phys_npz = _count_se_touch_width(se_x, se_ids, n_disks, am_x, float(am_r[0]), float(contract["obs_width_phys"]))
            nt_grid_npz = _count_se_touch_width(se_x, se_ids, n_disks, am_x, float(am_r[0]), float(contract["obs_width_grid"]))

            if not _is_finite_real(prev_res.get("theta_cov_phys_final_deg")) or not math.isclose(
                cov_phys_npz, float(prev_res["theta_cov_phys_final_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False
            if not _is_finite_real(prev_res.get("theta_cov_grid_final_deg")) or not math.isclose(
                cov_grid_npz, float(prev_res["theta_cov_grid_final_deg"]), rel_tol=1e-6, abs_tol=1e-5
            ):
                return False
            if not _is_strict_int(prev_res.get("n_se_touch_phys_final")) or prev_res["n_se_touch_phys_final"] != nt_phys_npz:
                return False
            if not _is_strict_int(prev_res.get("n_se_touch_grid_final")) or prev_res["n_se_touch_grid_final"] != nt_grid_npz:
                return False

            # R2-01 (S2C-03): Direct same-instant parity between final trace.csv row and final_state.npz
            # for ALL shape & dual-width contact observables (exact int for touch counts, strict tol for floats)!
            if trace_final_snap is not None:
                if not math.isclose(float(trace_final_snap["cluster_ar"]), cl_ar_npz, rel_tol=1e-6, abs_tol=1e-6):
                    return False
                if not math.isclose(float(trace_final_snap["mean_grain_ar"]), ar_npz, rel_tol=1e-6, abs_tol=1e-6):
                    return False
                if abs(float(trace_final_snap["mean_d_minor"]) - dmin_npz) > 2e-6:
                    return False
                if not math.isclose(float(trace_final_snap["theta_cov_phys_deg"]), cov_phys_npz, rel_tol=1e-6, abs_tol=1e-5):
                    return False
                if int(trace_final_snap["n_se_touch_phys"]) != nt_phys_npz:
                    return False
                if not math.isclose(float(trace_final_snap["theta_cov_grid_deg"]), cov_grid_npz, rel_tol=1e-6, abs_tol=1e-5):
                    return False
                if int(trace_final_snap["n_se_touch_grid"]) != nt_grid_npz:
                    return False

            if str(prev_res.get("status", "")).startswith("DOMAIN_EXIT_"):
                base = np.floor(se_x * float(grid_eff) - 0.5).astype(int)
                if not bool(np.any(base < 0) or np.any(base + 2 > grid_eff)):
                    return False
                de = prev_res.get("domain_exit")
                if not isinstance(de, dict):
                    return False
                xb_rec = de.get("x_bounds")
                yb_rec = de.get("y_bounds")
                if not (
                    isinstance(xb_rec, list)
                    and len(xb_rec) == 2
                    and all(_is_finite_real(v) for v in xb_rec)
                    and isinstance(yb_rec, list)
                    and len(yb_rec) == 2
                    and all(_is_finite_real(v) for v in yb_rec)
                ):
                    return False
                if (
                    abs(round(float(se_x[:, 0].min()), 6) - float(xb_rec[0])) > 2e-6
                    or abs(round(float(se_x[:, 0].max()), 6) - float(xb_rec[1])) > 2e-6
                    or abs(round(float(se_x[:, 1].min()), 6) - float(yb_rec[0])) > 2e-6
                    or abs(round(float(se_x[:, 1].max()), 6) - float(yb_rec[1])) > 2e-6
                ):
                    return False
        return True
    except (OSError, ValueError, KeyError, TypeError, EOFError, zipfile.BadZipFile):
        return False


def _try_load_verified_arm(
    out: Path,
    arm_id: str,
    *,
    contract: dict[str, Any],
    allow_time_limit: bool = False,
) -> dict[str, Any] | None:
    """Return verified arm result dict iff spec_sha256, EVERY contract field, all 4 artifacts, trace, and NPZ pass."""
    res_path = out / "result.json"
    rcpt_path = out / "receipt.json"
    trace_path = out / "trace.csv"
    npz_path = out / "final_state.npz"
    if not (res_path.is_file() and rcpt_path.is_file() and trace_path.is_file() and npz_path.is_file()):
        return None
    try:
        res_bytes = res_path.read_bytes()
        prev_res = json.loads(res_bytes.decode("utf-8"))
        prev_rcpt = json.loads(rcpt_path.read_text(encoding="utf-8"))
        if not isinstance(prev_res, dict) or not isinstance(prev_rcpt, dict):
            return None
        actual_trace_sha = hashlib.sha256(trace_path.read_bytes()).hexdigest()
        actual_res_sha = hashlib.sha256(res_bytes).hexdigest()
        status = prev_res.get("status")
        allowed_statuses = _VALID_ARM_STATUSES if allow_time_limit else _REUSABLE_ARM_STATUSES
        if status not in allowed_statuses:
            return None
        if not (
            prev_res.get("arm_id") == arm_id
            and prev_rcpt.get("arm_id") == arm_id
            and prev_res.get("label") == LABEL
            and prev_res.get("study_scope") == STUDY_SCOPE
            and prev_res.get("physics_result") is False
            and prev_res.get("stage3_go") is False
            and prev_res.get("three_dimensional_go") is False
            and prev_res.get("registration") == REGISTRATION
            and prev_res.get("spec_sha256") == contract["spec_sha256"]
            and prev_rcpt.get("spec_sha256") == contract["spec_sha256"]
            and prev_res.get("trace_sha256") == actual_trace_sha
            and prev_rcpt.get("trace_sha256") == actual_trace_sha
            and prev_rcpt.get("result_sha256") == actual_res_sha
            and isinstance(prev_rcpt.get("final_state_sha256"), str)
        ):
            return None

        steps_done = prev_res.get("steps_done")
        if not _is_strict_int(steps_done):
            return None
        if status == "TIME_LIMIT":
            if steps_done < 0:
                return None
        elif steps_done <= 0:
            return None
        if not _is_strict_int(prev_rcpt.get("rows")) or prev_rcpt["rows"] != steps_done + 1:
            return None
        if not _is_strict_int(prev_res.get("dup_steps")) or prev_res["dup_steps"] != 0:
            return None
        if not _is_strict_int(prev_res.get("nonfinite_count")) or prev_res["nonfinite_count"] != 0:
            return None

        # S2C-03: Verify ALL contract-derived geometry, path, schedule, and provenance fields!
        if (
            prev_res.get("contact") != contract["contact"]
            or not _is_strict_int(prev_res.get("seed")) or prev_res["seed"] != contract["seed"]
            or not _is_strict_int(prev_res.get("cells")) or prev_res["cells"] != contract["cells"]
            or not _is_strict_int(prev_res.get("grid")) or prev_res["grid"] != contract["grid"]
            or not _is_strict_int(prev_res.get("grid_ref")) or prev_res["grid_ref"] != contract["grid_ref"]
            or not _is_strict_int(prev_res.get("x_shift_cells")) or prev_res["x_shift_cells"] != contract["x_shift_cells"]
            or prev_res.get("schedule_mode") != contract["schedule_mode"]
            or prev_res.get("has_step_override") is not contract["has_step_override"]
            or prev_res.get("n_steps_override") != contract["n_steps_override"]
            or prev_res.get("se_centers0_sha256") != contract["se_centers0_sha256"]
            or prev_res.get("force_norm_denom") != "sigma_y * 3 * D_SE"
            or not _is_finite_real(prev_res.get("r_am_over_r_se"))
            or not math.isclose(float(prev_res["r_am_over_r_se"]), 6.0, abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("x_shift_phys"))
            or not math.isclose(float(prev_res["x_shift_phys"]), contract["x_shift_phys"], abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("mu"))
            or not math.isclose(float(prev_res["mu"]), contract["mu"], abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("pinch_frac"))
            or not math.isclose(float(prev_res["pinch_frac"]), contract["pinch_frac"], abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("shear_over_d"))
            or not math.isclose(float(prev_res["shear_over_d"]), contract["shear_over_d"], abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("dt_scale"))
            or not math.isclose(float(prev_res["dt_scale"]), contract["dt_scale"], abs_tol=1e-12)
            or not _is_finite_real(prev_res.get("limit_s"))
            or not math.isclose(float(prev_res["limit_s"]), contract["limit_s"], abs_tol=1e-9)
            or not _is_finite_real(prev_res.get("y_blade0"))
            or abs(float(prev_res["y_blade0"]) - round(float(contract["y_blade0"]), 7)) > 2e-6
            or not _is_finite_real(prev_res.get("y_pinch_end"))
            or abs(float(prev_res["y_pinch_end"]) - round(float(contract["y_pinch_end"]), 7)) > 2e-6
            or not _is_finite_real(prev_res.get("y_rel_target"))
            or abs(float(prev_res["y_rel_target"]) - round(float(contract["y_rel_target"]), 7)) > 2e-6
            or not _is_finite_real(prev_res.get("min_am_surface_gap"))
            or abs(float(prev_res["min_am_surface_gap"]) - round(float(contract["min_am_surface_gap"]), 7)) > 2e-6
            or not _is_finite_real(prev_res.get("obs_width_phys"))
            or abs(float(prev_res["obs_width_phys"]) - round(float(contract["obs_width_phys"]), 7)) > 2e-6
            or not _is_finite_real(prev_res.get("obs_width_grid"))
            or abs(float(prev_res["obs_width_grid"]) - round(float(contract["obs_width_grid"]), 7)) > 2e-6
        ):
            return None

        if contract["code_hashes"] is not None and not _strict_json_equal(prev_res.get("code_hashes"), contract["code_hashes"]):
            return None
        if contract["pinned_sources"] is not None and not _strict_json_equal(prev_res.get("sources"), contract["pinned_sources"]):
            return None

        if contract["planned_steps"] is not None:
            for int_key, c_key in (
                ("n_pinch_planned", "n_pinch"),
                ("n_shear_planned", "n_shear"),
                ("n_rel_planned", "n_rel"),
                ("n_hold_planned", "n_hold"),
                ("planned_steps", "planned_steps"),
            ):
                if not _is_strict_int(prev_res.get(int_key)) or prev_res[int_key] != int(contract[c_key]):
                    return None
            for flt_key, c_key, atol in (
                ("dt_cfl", "dt_cfl", 1e-12),
                ("dt_nominal", "dt_nominal", 1e-12),
                ("dt_pinch", "dt_pinch", 1e-12),
                ("dt_shear", "dt_shear", 1e-12),
                ("dt_rel", "dt_rel", 1e-12),
                ("dt_hold", "dt_hold", 1e-12),
                ("window_duration", "w_win", 1e-9),
            ):
                if not _is_finite_real(prev_res.get(flt_key)) or not math.isclose(
                    float(prev_res[flt_key]), float(contract[c_key]), rel_tol=1e-9, abs_tol=atol
                ):
                    return None
            for r_key, c_key in (
                ("pinch_travel_actual", "pinch_travel_actual"),
                ("shear_travel_actual", "shear_travel_actual"),
                ("rel_travel_actual", "rel_travel_actual"),
                ("t_hold_free_planned", "t_hold_free"),
            ):
                if not _is_finite_real(prev_res.get(r_key)) or abs(
                    float(prev_res[r_key]) - round(float(contract[c_key]), 6)
                ) > 2e-5:
                    return None

            if status == "COMPLETE":
                if steps_done != contract["planned_steps"]:
                    return None
                if (
                    prev_res.get("endpoint_complete") is not True
                    or prev_res.get("pinch_complete") is not True
                    or prev_res.get("release_complete") is not True
                    or prev_res.get("time_limit_hit") is not False
                ):
                    return None
            elif status == "TIME_LIMIT":
                if not (0 <= steps_done < contract["planned_steps"]):
                    return None
                if prev_res.get("endpoint_complete") is not False or prev_res.get("time_limit_hit") is not True:
                    return None
                expected_pc = steps_done >= int(contract["n_pinch"])
                if prev_res.get("pinch_complete") is not expected_pc:
                    return None
            else:  # DOMAIN_EXIT_*
                de = prev_res.get("domain_exit")
                if not (
                    0 < steps_done < contract["planned_steps"]
                    and isinstance(de, dict)
                    and de.get("exit_step") == steps_done + 1
                    and prev_res.get("endpoint_complete") is False
                    and prev_res.get("time_limit_hit") is False
                ):
                    return None
                expected_pc = steps_done >= int(contract["n_pinch"])
                if prev_res.get("pinch_complete") is not expected_pc:
                    return None

        trace_ok, trace_final_snap = _verify_trace_and_metrics(
            trace_path,
            steps_done=steps_done,
            status=status,
            contract=contract,
            domain_exit=prev_res.get("domain_exit"),
            prev_res=prev_res,
        )
        if not trace_ok:
            return None

        if not _verify_final_state_npz_stage2c(
            npz_path,
            str(prev_rcpt["final_state_sha256"]),
            contract=contract,
            prev_res=prev_res,
            trace_final_snap=trace_final_snap,
        ):
            return None

        return prev_res
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _publish_staged_dir_safe(stage_dir: Path, dst_dir: Path) -> None:
    """Windows-safe wrapper around atomic two-rename publish retrying transient WinError 5."""
    attempts = 5 if os.name == "nt" else 1
    for i in range(attempts):
        try:
            c2b._publish_staged_dir(stage_dir, dst_dir)
            return
        except PermissionError:
            if i + 1 == attempts:
                raise
            time.sleep(0.05 * (i + 1))


def _recover_interrupted_publish(
    out: Path,
    arm_id: str,
    *,
    contract: dict[str, Any],
) -> None:
    """Recover valid staged/stale publish after a crash; quarantine unverified leftovers without deleting bytes."""
    parent = out.parent
    if not parent.is_dir():
        return
    staging_dirs = sorted(
        (p for p in parent.iterdir() if p.is_dir() and p.name.startswith(f".{out.name}.staging.")),
        key=lambda p: p.stat().st_mtime_ns,
        reverse=True,
    )
    stale_dirs = sorted(
        (p for p in parent.iterdir() if p.is_dir() and p.name.startswith(f".{out.name}.stale.")),
        key=lambda p: p.stat().st_mtime_ns,
        reverse=True,
    )
    out_valid = out.exists() and (_try_load_verified_arm(out, arm_id, contract=contract) is not None)
    if not out_valid:
        for cand in staging_dirs + stale_dirs:
            if _try_load_verified_arm(cand, arm_id, contract=contract) is not None:
                if out.exists():
                    _quarantine_dir(out, parent, arm_id, "REPLACED_INVALID_TARGET")
                _publish_staged_dir_safe(cand, out)
                out_valid = True
                break
    for orphan in staging_dirs + stale_dirs:
        if orphan.exists():
            if _try_load_verified_arm(orphan, arm_id, contract=contract) is not None:
                shutil.rmtree(orphan, ignore_errors=True)
            else:
                _quarantine_dir(orphan, parent, arm_id, "INTERRUPTED_UNVERIFIED")


def run_cluster_arm_stage2c(
    engine: Any,
    arm_id: str,
    *,
    contact: str = "F",
    pinch_frac: float = 0.40,
    shear_over_d: float = 1.20,
    mu: float = 0.5,
    seed: int = 202,
    cells: int = 12,
    dt_scale: float = 1.0,
    x_shift_phys: float = X_SHIFT_PHYS,
    schedule_mode: str = "stage2c_exact",
    limit_s: float = DEFAULT_ARM_LIMIT_S,
    out: Path | None = None,
    n_steps_override: int | None = None,
) -> dict[str, Any]:
    """Run (or verify & reuse) a single Stage 2C arm with atomic staging and full contract verification."""
    driver.require(out is not None, "out path is required")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)

    # R5-P2-01 guard: NEVER allow a short-override call to overwrite an existing canonical arm!
    if n_steps_override is not None and _is_canonical_existing_arm(out):
        raise RuntimeError(
            f"refusing to overwrite canonical arm directory {out} with short n_steps_override={n_steps_override}"
        )

    contract = _expected_arm_contract(
        contact=contact,
        pinch_frac=pinch_frac,
        shear_over_d=shear_over_d,
        mu=mu,
        seed=seed,
        cells=cells,
        dt_scale=dt_scale,
        x_shift_phys=x_shift_phys,
        schedule_mode=schedule_mode,
        limit_s=limit_s,
        engine=engine,
        n_steps_override=n_steps_override,
    )

    if n_steps_override is None:
        _recover_interrupted_publish(out, arm_id, contract=contract)
        verified = _try_load_verified_arm(out, arm_id, contract=contract, allow_time_limit=False)
        if verified is not None:
            print(f"[SKIP-CKPT] {arm_id}", flush=True)
            return verified

    driver.require(engine is not None, f"engine is required to run uncached arm {arm_id}")

    stage_dir = out.parent / f".{out.name}.staging.{os.getpid()}.{time.time_ns()}"
    stage_dir.mkdir(parents=True, exist_ok=False)
    try:
        t0 = time.monotonic()
        mat = engine.solver.model
        grid = int(contract["grid"])
        sigma_y = 0.04 * mat.E
        v_blade = float(contract["v_blade"])
        am_center = contract["am_center"].copy()
        se_centers = contract["se_centers0"].copy()
        am = pilot.RigidDisk(
            x=am_center.copy(),
            v=np.zeros(2, dtype=float),
            theta=0.0,
            omega=0.0,
            radius=R_AM,
            mass=math.inf,
            inertia=math.inf,
        )

        single_field = contact == "S"
        floor = engine.fresh(driver.FLOOR_PATH, f"cl2c_floor_{arm_id}_{os.getpid()}_{time.time_ns()}")
        x, se_ids, volume = cl.seed_cluster_disks(se_centers, R_SE, grid)
        v = np.zeros_like(x)
        affine = np.zeros((len(x), 2, 2), dtype=float)
        elastic = np.broadcast_to(np.eye(2), affine.shape).copy()
        fields = np.zeros_like(se_ids) if single_field else se_ids.copy()
        boundary = cl.build_cluster_boundary(floor, x, se_ids, se_centers, R_SE, single_field)
        projector = None
        if not single_field:
            kernel = engine.fresh(driver.KERNEL_PATH, f"cl2c_kern_{arm_id}_{os.getpid()}_{time.time_ns()}")
            projector = engine.gap.GapProjector(kernel)

        obs_w_phys = float(contract["obs_width_phys"])
        obs_w_grid = float(contract["obs_width_grid"])
        n_disks = len(se_centers)

        def diag_metrics() -> tuple[float, float, float, float, int, float, int]:
            sh_all = pilot.compute_shape_metrics(x, volume, D_SE)
            g_ars: list[float] = []
            g_dmins: list[float] = []
            for b in range(n_disks):
                sh_b = pilot.compute_shape_metrics(x[se_ids == b], volume[se_ids == b], D_SE)
                g_ars.append(float(sh_b["aspect_ratio"]))
                g_dmins.append(float(sh_b["d_minor"]))
            cov_phys, _ = _compute_conformal_arc_deg_width(x, am.x, am.radius, obs_w_phys)
            nt_phys = _count_se_touch_width(x, se_ids, n_disks, am.x, am.radius, obs_w_phys)
            cov_grid, _ = _compute_conformal_arc_deg_width(x, am.x, am.radius, obs_w_grid)
            nt_grid = _count_se_touch_width(x, se_ids, n_disks, am.x, am.radius, obs_w_grid)
            return (
                float(sh_all["aspect_ratio"]),
                float(np.mean(g_ars)),
                float(np.mean(g_dmins)),
                float(cov_phys),
                int(nt_phys),
                float(cov_grid),
                int(nt_grid),
            )

        cl_ar0, gr_ar0, d_minor0, cov_phys0, nt_phys0, cov_grid0, nt_grid0 = diag_metrics()

        y_blade = float(contract["y_blade0"])
        x_blade_disp = 0.0
        sim_time = 0.0
        steps_done = 0
        nonfinite_count = 0
        nn = (grid + 1) ** 2

        peak_p_blade = 0.0
        peak_p_blade_pinch_obs = 0.0
        max_load_step = 0
        max_load_time = 0.0
        max_load_phase = "INITIAL"
        max_load_pinch_frac: float | None = None
        theta_phys_at_max = cov_phys0
        theta_grid_at_max = cov_grid0
        peak_cov_phys = cov_phys0
        peak_cov_grid = cov_grid0
        max_arc_phys_step = 0
        max_arc_grid_step = 0
        min_blade_n = math.inf
        min_am_n = math.inf

        pinch_dts: list[float] = []
        pinch_ps: list[float] = []
        p_last_pinch_obs = 0.0
        end_pinch_snap: dict[str, Any] | None = None
        end_release_snap: dict[str, Any] | None = None
        hold_free_max_p = 0.0
        hold_free_steps_done = 0

        phases: list[tuple[str, int, float, float, float]] = [
            ("PINCH", int(contract["n_pinch"]), float(contract["dt_pinch"]), 0.0, -v_blade),
        ]
        if int(contract["n_shear"]) > 0:
            phases.append(("SHEAR", int(contract["n_shear"]), float(contract["dt_shear"]), v_blade, 0.0))
        phases.append(("RELEASE", int(contract["n_rel"]), float(contract["dt_rel"]), 0.0, v_blade))
        if int(contract["n_hold"]) > 0:
            phases.append(("HOLD_FREE", int(contract["n_hold"]), float(contract["dt_hold"]), 0.0, 0.0))

        arm_status = "COMPLETE"
        domain_exit_info: dict[str, Any] | None = None
        time_limit_hit = False
        stopped_early = False

        stage_trace = stage_dir / "trace.csv"
        with stage_trace.open("w", encoding="ascii", newline="") as f:
            w = csv.writer(f)
            w.writerow(STAGE2C_COLS)
            w.writerow(
                [
                    0,
                    0.0,
                    0.0,
                    "INITIAL",
                    y_blade,
                    0.0,
                    0.0,
                    0.0,
                    0.0,
                    cl_ar0,
                    gr_ar0,
                    d_minor0,
                    cov_phys0,
                    nt_phys0,
                    cov_grid0,
                    nt_grid0,
                    0.0,
                ]
            )

            for phase, n_ph, dt_ph, vxb, vyb in phases:
                if stopped_early:
                    break
                for ph_step in range(1, n_ph + 1):
                    if (time.monotonic() - t0) >= float(limit_s):
                        arm_status = "TIME_LIMIT"
                        time_limit_hit = True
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

                    key, slots = np.unique((fields[:, None] * nn + nodes).ravel(), return_inverse=True)
                    slots = slots.reshape(weights.shape)
                    wm = volume[:, None] * weights
                    transfer = volume[:, None, None] * (affine - dt_ph * 4.0 * grid * grid * mat.stress(elastic))
                    momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum(
                        "pij,pqj->pqi", transfer, offset
                    )
                    flat = slots.ravel()

                    mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
                    mom = np.column_stack(
                        [np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)]
                    )
                    grad = np.column_stack(
                        [
                            np.bincount(flat, weights=(-volume[:, None] * gradient[:, :, d]).ravel(), minlength=len(key))
                            for d in range(2)
                        ]
                    )
                    gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
                    node = key % nn
                    xy = np.column_stack(np.divmod(node, grid + 1)) / float(grid)

                    wall = boundary.bind(x, weights, offset, slots, grid, 0.05, dt_ph)

                    if projector is not None:
                        cnt = np.bincount(se_ids, minlength=n_disks)
                        cur_c = np.column_stack(
                            [np.bincount(se_ids, weights=x[:, d], minlength=n_disks) / cnt for d in range(2)]
                        )
                        projector.project(boundary, dt_ph, key // nn, node, mass, grad, gv, cur_c, mu)

                    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, grid, mu=mu, bilateral=False, n_sweeps=6)
                    j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt_ph, grid, mu=mu)
                    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt_ph, grid, mu=mu, bilateral=False, n_sweeps=6)

                    vel_s = gv[slots]
                    v = np.einsum("pq,pqi->pi", weights, vel_s)
                    affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
                    x = x + dt_ph * v
                    elastic = mat.plastic_project((np.eye(2) + dt_ph * affine) @ elastic)
                    wall.transport(gv)

                    if not np.isfinite(x).all():
                        raise ArithmeticError(f"nonfinite SE state in {arm_id} step {steps_done}")

                    p_bn = (j_bn / dt_ph) / (sigma_y * D_SE * 3.0)
                    p_bt = (j_bt / dt_ph) / (sigma_y * D_SE * 3.0)
                    f_amn = ((st1["jn_sum"] + st2["jn_sum"]) / dt_ph) / (sigma_y * D_SE * 3.0)
                    min_blade_n = min(min_blade_n, p_bn)
                    min_am_n = min(min_am_n, f_amn)

                    cl_ar, gr_ar, dmin_now, cov_p, nt_p, cov_g, nt_g = diag_metrics()
                    if p_bn > peak_p_blade:
                        peak_p_blade = p_bn
                        max_load_step = steps_done
                        max_load_time = sim_time
                        max_load_phase = phase
                        theta_phys_at_max = cov_p
                        theta_grid_at_max = cov_g
                        if phase == "PINCH":
                            u_now = float(contract["y_blade0"]) - y_blade
                            max_load_pinch_frac = (u_now - 0.8 * float(contract["h_path_ref"])) / float(contract["h_clust0"])
                        else:
                            max_load_pinch_frac = None

                    if phase == "PINCH":
                        pinch_dts.append(dt_ph)
                        pinch_ps.append(p_bn)
                        p_last_pinch_obs = p_bn
                        if p_bn > peak_p_blade_pinch_obs:
                            peak_p_blade_pinch_obs = p_bn
                    elif phase == "HOLD_FREE":
                        hold_free_steps_done += 1
                        hold_free_max_p = max(hold_free_max_p, p_bn)

                    if cov_p > peak_cov_phys:
                        peak_cov_phys = cov_p
                        max_arc_phys_step = steps_done
                    if cov_g > peak_cov_grid:
                        peak_cov_grid = cov_g
                        max_arc_grid_step = steps_done

                    ke_se = 0.5 * float(volume @ np.einsum("pi,pi->p", v, v))
                    row_vals = [
                        sim_time,
                        dt_ph,
                        y_blade,
                        x_blade_disp / D_SE,
                        p_bn,
                        p_bt,
                        f_amn,
                        cl_ar,
                        gr_ar,
                        dmin_now,
                        cov_p,
                        cov_g,
                        ke_se,
                    ]
                    if not all(math.isfinite(val) for val in row_vals):
                        nonfinite_count += 1
                    w.writerow(
                        [
                            steps_done,
                            sim_time,
                            dt_ph,
                            phase,
                            y_blade,
                            x_blade_disp / D_SE,
                            p_bn,
                            p_bt,
                            f_amn,
                            cl_ar,
                            gr_ar,
                            dmin_now,
                            cov_p,
                            nt_p,
                            cov_g,
                            nt_g,
                            ke_se,
                        ]
                    )

                    if ph_step == n_ph and phase == "PINCH":
                        end_pinch_snap = {
                            "step": steps_done,
                            "time": sim_time,
                            "y_blade": y_blade,
                            "p_blade_n_over_sy": p_bn,
                            "theta_cov_phys_deg": cov_p,
                            "n_se_touch_phys": nt_p,
                            "theta_cov_grid_deg": cov_g,
                            "n_se_touch_grid": nt_g,
                            "mean_grain_ar": gr_ar,
                            "mean_d_minor": round(dmin_now, 6),
                            "flat_pct_vs_init_discrete": round(100.0 * (1.0 - dmin_now / max(d_minor0, 1e-12)), 3),
                        }
                    elif ph_step == n_ph and phase == "RELEASE":
                        end_release_snap = {
                            "step": steps_done,
                            "time": sim_time,
                            "y_blade": y_blade,
                            "theta_cov_phys_deg": cov_p,
                            "n_se_touch_phys": nt_p,
                            "theta_cov_grid_deg": cov_g,
                            "n_se_touch_grid": nt_g,
                            "mean_grain_ar": gr_ar,
                            "mean_d_minor": round(dmin_now, 6),
                            "flat_pct_vs_init_discrete": round(100.0 * (1.0 - dmin_now / max(d_minor0, 1e-12)), 3),
                        }

        trace_raw = stage_trace.read_bytes()
        cl_ar_end, gr_ar_end, d_minor_end, cov_phys_end, nt_phys_end, cov_grid_end, nt_grid_end = diag_metrics()
        flat_vs_init_pct = 100.0 * (1.0 - d_minor_end / max(d_minor0, 1e-12))
        flat_vs_nom_pct = 100.0 * (1.0 - d_minor_end / D_SE)

        endpoint_complete = arm_status == "COMPLETE"
        pinch_complete = steps_done >= int(contract["n_pinch"])
        release_complete = steps_done >= int(contract["n_pinch"]) + int(contract["n_shear"]) + int(contract["n_rel"])

        pinch_imp_obs = (
            float(np.sum(np.asarray(pinch_ps, dtype=float) * np.asarray(pinch_dts, dtype=float))) if pinch_dts else 0.0
        )
        pinch_work_obs = pinch_imp_obs * v_blade / D_SE
        imp_c25_obs, imp_c25_covered = _compute_pinch_impulse_common_interval(
            pinch_dts, pinch_ps, float(contract["t_common_25"])
        )
        w_stats = _exact_pinch_window_stats(pinch_dts, pinch_ps, float(contract["w_win"]))

        res: dict[str, Any] = {
            "label": LABEL,
            "study_scope": STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "registration": REGISTRATION,
            "schedule_mode": schedule_mode,
            "spec_sha256": contract["spec_sha256"],
            "arm_id": arm_id,
            "contact": contact,
            "seed": int(seed),
            "status": arm_status,
            "endpoint_complete": bool(endpoint_complete),
            "pinch_complete": bool(pinch_complete),
            "release_complete": bool(release_complete),
            "time_limit_hit": bool(time_limit_hit),
            "domain_exit": domain_exit_info,
            "has_step_override": bool(contract["has_step_override"]),
            "n_steps_override": contract["n_steps_override"],
            "limit_s": float(limit_s),
            "n_se_disks": n_disks,
            "n_se_points": len(x),
            "r_am_over_r_se": 6.0,
            "cells": int(cells),
            "grid": grid,
            "grid_ref": int(contract["grid_ref"]),
            "x_shift_phys": float(contract["x_shift_phys"]),
            "x_shift_cells": int(contract["x_shift_cells"]),
            "min_am_surface_gap": round(float(contract["min_am_surface_gap"]), 7),
            "se_centers0_sha256": contract["se_centers0_sha256"],
            "pinch_frac": float(pinch_frac),
            "shear_over_d": float(shear_over_d),
            "mu": float(mu),
            "dt_scale": float(dt_scale),
            "dt_cfl": float(contract["dt_cfl"]),
            "dt_nominal": float(contract["dt_nominal"]),
            "dt_pinch": float(contract["dt_pinch"]),
            "dt_shear": float(contract["dt_shear"]),
            "dt_rel": float(contract["dt_rel"]),
            "dt_hold": float(contract["dt_hold"]),
            "n_pinch_planned": int(contract["n_pinch"]),
            "n_shear_planned": int(contract["n_shear"]),
            "n_rel_planned": int(contract["n_rel"]),
            "n_hold_planned": int(contract["n_hold"]),
            "planned_steps": int(contract["planned_steps"]),
            "y_blade0": round(float(contract["y_blade0"]), 7),
            "y_pinch_end": round(float(contract["y_pinch_end"]), 7),
            "y_rel_target": round(float(contract["y_rel_target"]), 7),
            "pinch_travel_actual": round(float(contract["pinch_travel_actual"]), 6),
            "shear_travel_actual": round(float(contract["shear_travel_actual"]), 6),
            "rel_travel_actual": round(float(contract["rel_travel_actual"]), 6),
            "t_hold_free_planned": round(float(contract["t_hold_free"]), 6),
            "obs_width_phys": round(obs_w_phys, 7),
            "obs_width_grid": round(obs_w_grid, 7),
            "steps_done": steps_done,
            "sim_time_end": sim_time,
            "dup_steps": 0,
            "nonfinite_count": nonfinite_count,
            "force_norm_denom": "sigma_y * 3 * D_SE",
            "elapsed_s": round(time.monotonic() - t0, 3),
            # Peak & integral load observables (completed-phase gated vs observed-prefix separated per S2C-01)
            "peak_p_blade_over_sy": peak_p_blade,
            "peak_p_blade_pinch_observed_over_sy": peak_p_blade_pinch_obs,
            "peak_p_blade_pinch_over_sy": peak_p_blade_pinch_obs if pinch_complete else None,
            "max_load_step": max_load_step,
            "max_load_time": max_load_time,
            "max_load_phase": max_load_phase,
            "max_load_pinch_frac": None if max_load_pinch_frac is None else round(float(max_load_pinch_frac), 6),
            "p_blade_last_pinch_observed_over_sy": p_last_pinch_obs,
            "p_blade_at_pinch_end_over_sy": p_last_pinch_obs if pinch_complete else None,
            "window_duration": w_stats["window_duration"],
            "window_full_coverage": w_stats["window_full_coverage"],
            "max_p_blade_window_mean_over_sy": w_stats["max_p_blade_window_mean_over_sy"],
            "max_window_start_time": w_stats["max_window_start_time"],
            "max_window_end_time": w_stats["max_window_end_time"],
            "p_blade_pinch_tail_mean_over_sy": (
                w_stats["p_blade_pinch_tail_mean_over_sy"] if (pinch_complete and w_stats["window_full_coverage"]) else None
            ),
            "pinch_impulse_observed": pinch_imp_obs,
            "pinch_impulse_total": pinch_imp_obs if pinch_complete else None,
            "pinch_impulse_common_25_observed": imp_c25_obs,
            "pinch_impulse_common_25": imp_c25_obs if imp_c25_covered else None,
            "pinch_impulse_common_25_covered": imp_c25_covered,
            "pinch_work_observed_norm": pinch_work_obs,
            "pinch_work_norm": pinch_work_obs if pinch_complete else None,
            "min_blade_n_over_sy": 0.0 if math.isinf(min_blade_n) else min_blade_n,
            "min_am_n_over_sy": 0.0 if math.isinf(min_am_n) else min_am_n,
            # Separate contact-arc & shape snapshots (never conflated)
            "theta_cov_phys_at_max_load_deg": theta_phys_at_max,
            "theta_cov_grid_at_max_load_deg": theta_grid_at_max,
            "theta_cov_phys_whole_trace_max_deg": peak_cov_phys,
            "theta_cov_grid_whole_trace_max_deg": peak_cov_grid,
            "max_arc_phys_step": max_arc_phys_step,
            "max_arc_grid_step": max_arc_grid_step,
            "end_of_pinch_snapshot": end_pinch_snap,
            "end_of_release_snapshot": end_release_snap,
            "hold_free_steps_done": hold_free_steps_done,
            "hold_free_max_p_blade_over_sy": hold_free_max_p,
            "hold_free_contact_free": bool(hold_free_steps_done > 0 and hold_free_max_p == 0.0),
            # Final (end of HOLD_FREE or exit) state
            "cluster_ar_initial": cl_ar0,
            "cluster_ar_final": cl_ar_end,
            "mean_grain_ar_initial": gr_ar0,
            "mean_grain_ar_final": gr_ar_end,
            "mean_d_minor_initial": round(d_minor0, 6),
            "mean_d_minor_final": round(d_minor_end, 6),
            "flat_pct_vs_init_discrete": round(flat_vs_init_pct, 3),
            "flat_pct_vs_nominal_d_se": round(flat_vs_nom_pct, 3),
            "theta_cov_phys_final_deg": cov_phys_end,
            "theta_cov_grid_final_deg": cov_grid_end,
            "n_se_touch_phys_final": nt_phys_end,
            "n_se_touch_grid_final": nt_grid_end,
            "sources": engine.source_record(),
            "code_hashes": contract["code_hashes"],
            "code_git_sha": _git_head_sha(REPO),
            "trace_sha256": driver.sha(trace_raw),
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        }

        stage_npz = stage_dir / "final_state.npz"
        stage_res = stage_dir / "result.json"
        stage_rcpt = stage_dir / "receipt.json"
        np.savez_compressed(
            stage_npz,
            se_x=x,
            se_ids=se_ids,
            se_vol=volume,
            se_centers0=se_centers,
            am_x=am.x,
            am_r=np.array([am.radius]),
        )
        driver.write_json(stage_res, res)
        driver.write_json(
            stage_rcpt,
            {
                "arm_id": arm_id,
                "label": LABEL,
                "study_scope": STUDY_SCOPE,
                "registration": REGISTRATION,
                "spec_sha256": contract["spec_sha256"],
                "status": arm_status,
                "endpoint_complete": bool(endpoint_complete),
                "pinch_complete": bool(pinch_complete),
                "release_complete": bool(release_complete),
                "trace_sha256": res["trace_sha256"],
                "result_sha256": driver.sha(stage_res.read_bytes()),
                "final_state_sha256": driver.sha(stage_npz.read_bytes()),
                "rows": steps_done + 1,
                "dup_steps": 0,
                "nonfinite_count": nonfinite_count,
                "code_git_sha": res["code_git_sha"],
                "runtime_env": _runtime_env_info(),
            },
        )

        if _try_load_verified_arm(stage_dir, arm_id, contract=contract, allow_time_limit=True) is None:
            raise RuntimeError(f"staged output failed self-verification for {arm_id}")

        if arm_status == "TIME_LIMIT":
            q_path = _quarantine_dir(stage_dir, out.parent, arm_id, "TIME_LIMIT")
            res["quarantined_path"] = str(q_path)
            return res

        if out.exists():
            _quarantine_dir(out, out.parent, arm_id, "REPLACED_STALE_OR_INVALID")
        _publish_staged_dir_safe(stage_dir, out)
        return res
    except Exception:
        if stage_dir.exists():
            _quarantine_dir(stage_dir, out.parent, arm_id, "RUN_EXCEPTION_PARTIAL")
        raise


# ---------------------------------------------------------------------------
# Pre-Declared Stage 2C Convergence & Sensitivity Evaluator (B-02 / Q-B3 / S2C-01,05)
# ---------------------------------------------------------------------------

def _eval_triplet_scalar(x12: Any, x18: Any, x24: Any) -> dict[str, Any]:
    if not all(_is_finite_real(v) and float(v) > DENOM_FLOOR for v in (x12, x18, x24)):
        return {
            "x12": x12,
            "x18": x18,
            "x24": x24,
            "abs_12_18": None,
            "abs_18_24": None,
            "rel_18_24": None,
            "status": "INVALID_OR_BELOW_FLOOR",
        }
    v12, v18, v24 = float(x12), float(x18), float(x24)
    d12_18 = abs(v18 - v12)
    d18_24 = abs(v24 - v18)
    rel_18_24 = d18_24 / abs(v24)
    if max(d12_18, d18_24) <= PREC_FLOOR:
        st = "CHANGE_UNRESOLVED"
    elif rel_18_24 <= CONVERGENCE_REL_TOL + BOUNDARY_EPS and d18_24 < d12_18:
        st = "STABLE_MONOTONE_LE_5PCT"
    else:
        st = "DRIFT_OR_NONMONOTONE"
    return {
        "x12": v12,
        "x18": v18,
        "x24": v24,
        "abs_12_18": d12_18,
        "abs_18_24": d18_24,
        "rel_18_24": rel_18_24,
        "status": st,
    }


def _eval_pair_dt_scalar(x_dt1: Any, x_dt05: Any) -> dict[str, Any]:
    if not all(_is_finite_real(v) and float(v) > DENOM_FLOOR for v in (x_dt1, x_dt05)):
        return {"x_dt1": x_dt1, "x_dt05": x_dt05, "rel_diff": None, "status": "INVALID_OR_BELOW_FLOOR"}
    v1, v2 = float(x_dt1), float(x_dt05)
    rel = abs(v2 - v1) / abs(v2)
    return {
        "x_dt1": v1,
        "x_dt05": v2,
        "rel_diff": rel,
        "status": "DT_STABLE_LE_5PCT" if rel <= CONVERGENCE_REL_TOL + BOUNDARY_EPS else "DT_SENSITIVE_GT_5PCT",
    }


def evaluate_stage2c_results(arms: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Evaluate all preregistered Stage 2C grid, timestep, and pinch-depth metrics honestly."""

    def _find(seed: int, cells: int, mu: float, dt_scale: float, pinch_frac: float, contact: str) -> dict[str, Any] | None:
        mu_tag = f"{int(round(mu * 100)):02d}"
        pf_tag = f"{int(round(pinch_frac * 100)):02d}"
        dt_tag = "DT10" if math.isclose(dt_scale, 1.0, abs_tol=1e-12) else "DT05"
        aid = f"C2C_{contact}_S{seed}_C{cells:02d}_MU{mu_tag}_{dt_tag}_PF{pf_tag}"
        return arms.get(aid)

    def _eval_triplet_metric(
        a12_s: dict[str, Any],
        a18_s: dict[str, Any],
        a24_s: dict[str, Any],
        a12_f: dict[str, Any],
        a18_f: dict[str, Any],
        a24_f: dict[str, Any],
        metric_key: str,
    ) -> dict[str, Any]:
        all_arms = (a12_s, a18_s, a24_s, a12_f, a18_f, a24_f)
        if not all(a.get("pinch_complete") is True for a in all_arms):
            return {"metric": metric_key, "verdict": "INCOMPLETE_OR_INVALID"}
        vals_s = [a.get(metric_key) for a in (a12_s, a18_s, a24_s)]
        vals_f = [a.get(metric_key) for a in (a12_f, a18_f, a24_f)]
        if not all(_is_finite_real(v) and float(v) > DENOM_FLOOR for v in vals_s + vals_f):
            return {"metric": metric_key, "verdict": "INCOMPLETE_OR_INVALID", "S_vals": vals_s, "F_vals": vals_f}
        s12, s18, s24 = (float(v) for v in vals_s)
        f12, f18, f24 = (float(v) for v in vals_f)
        ordering_ok = (s12 > f12) and (s18 > f18) and (s24 > f24)
        ev_s = _eval_triplet_scalar(s12, s18, s24)
        ev_f = _eval_triplet_scalar(f12, f18, f24)
        ev_r = _eval_triplet_scalar(s12 / f12, s18 / f18, s24 / f24)
        if not ordering_ok:
            verdict = "ORDERING_REVERSED"
        elif any(e["status"] == "INVALID_OR_BELOW_FLOOR" for e in (ev_s, ev_f, ev_r)):
            verdict = "INCOMPLETE_OR_INVALID"
        elif all(e["status"] == "STABLE_MONOTONE_LE_5PCT" for e in (ev_s, ev_f, ev_r)):
            verdict = "PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS"
        elif all(e["status"] in ("STABLE_MONOTONE_LE_5PCT", "CHANGE_UNRESOLVED") for e in (ev_s, ev_f, ev_r)):
            verdict = "CHANGE_UNRESOLVED_WITH_ORDERING_INTACT"
        else:
            verdict = "DRIFT_OR_UNCONVERGED"
        return {
            "metric": metric_key,
            "ordering_S_gt_F_all_grids": ordering_ok,
            "S": ev_s,
            "F": ev_f,
            "S_over_F": ev_r,
            "verdict": verdict,
        }

    # 1. Grid convergence triplets (4 conditions: s202 & s101 x mu in {0.0, 0.5})
    grid_triplets: dict[str, Any] = {}
    for seed in (202, 101):
        for mu in (0.0, 0.5):
            key = f"s{seed}_mu{int(round(mu * 100)):02d}"
            found = {
                (cells, c): _find(seed, cells, mu, 1.0, 0.40, c)
                for cells in (12, 18, 24)
                for c in ("S", "F")
            }
            if any(v is None for v in found.values()):
                grid_triplets[key] = {"verdict": "MISSING_ARMS", "present": sum(1 for v in found.values() if v is not None)}
                continue
            a12s, a18s, a24s = found[(12, "S")], found[(18, "S")], found[(24, "S")]
            a12f, a18f, a24f = found[(12, "F")], found[(18, "F")], found[(24, "F")]
            assert a12s and a18s and a24s and a12f and a18f and a24f
            m_peak = _eval_triplet_metric(a12s, a18s, a24s, a12f, a18f, a24f, "peak_p_blade_pinch_over_sy")
            m_imp = _eval_triplet_metric(a12s, a18s, a24s, a12f, a18f, a24f, "pinch_impulse_total")
            m_win = _eval_triplet_metric(a12s, a18s, a24s, a12f, a18f, a24f, "max_p_blade_window_mean_over_sy")

            ep_table: dict[str, Any] = {}
            for cells in (12, 18, 24):
                for c in ("S", "F"):
                    a = found[(cells, c)]
                    assert a is not None
                    pc_ok = a.get("pinch_complete") is True
                    rel_ok = a.get("release_complete") is True
                    ep_ok = a.get("endpoint_complete") is True
                    hf_free = a.get("hold_free_contact_free") is True
                    free_res_ok = bool(ep_ok and hf_free)
                    ep_table[f"{c}_{cells}c"] = {
                        "status": a.get("status"),
                        "pinch_complete": pc_ok,
                        "release_complete": rel_ok,
                        "endpoint_complete": ep_ok,
                        "hold_free_contact_free": hf_free if ep_ok else None,
                        "free_residual_eligible": free_res_ok,
                        "theta_cov_phys_at_max_load_deg": a.get("theta_cov_phys_at_max_load_deg") if pc_ok else None,
                        "theta_cov_grid_at_max_load_deg": a.get("theta_cov_grid_at_max_load_deg") if pc_ok else None,
                        "mean_grain_ar_final": a.get("mean_grain_ar_final") if ep_ok else None,
                        "flat_pct_vs_init_discrete": a.get("flat_pct_vs_init_discrete") if ep_ok else None,
                        "theta_cov_phys_final_deg": a.get("theta_cov_phys_final_deg") if ep_ok else None,
                        "theta_cov_grid_final_deg": a.get("theta_cov_grid_final_deg") if ep_ok else None,
                        "n_se_touch_phys_final": a.get("n_se_touch_phys_final") if ep_ok else None,
                        "n_se_touch_grid_final": a.get("n_se_touch_grid_final") if ep_ok else None,
                        "free_residual_mean_grain_ar": a.get("mean_grain_ar_final") if free_res_ok else None,
                        "free_residual_flat_pct_vs_init_discrete": a.get("flat_pct_vs_init_discrete") if free_res_ok else None,
                        "free_residual_theta_cov_phys_deg": a.get("theta_cov_phys_final_deg") if free_res_ok else None,
                    }
            grid_triplets[key] = {
                "seed": seed,
                "mu": mu,
                "primary_peak_pinch": m_peak,
                "pinch_impulse_total": m_imp,
                "max_window_mean_pinch": m_win,
                "endpoint_and_dual_width_diagnostics": ep_table,
            }

    # 2. Timestep convergence pairs (s202 @ 12c and 24c x mu in {0.0, 0.5})
    dt_pairs: dict[str, Any] = {}
    for cells in (12, 24):
        for mu in (0.0, 0.5):
            key = f"s202_c{cells:02d}_mu{int(round(mu * 100)):02d}"
            s1 = _find(202, cells, mu, 1.0, 0.40, "S")
            s05 = _find(202, cells, mu, 0.5, 0.40, "S")
            f1 = _find(202, cells, mu, 1.0, 0.40, "F")
            f05 = _find(202, cells, mu, 0.5, 0.40, "F")
            if not (s1 and s05 and f1 and f05):
                dt_pairs[key] = {"verdict": "MISSING_ARMS"}
                continue
            metric_evals: dict[str, Any] = {}
            for mkey in ("peak_p_blade_pinch_over_sy", "pinch_impulse_total", "max_p_blade_window_mean_over_sy"):
                if not all(a.get("pinch_complete") is True for a in (s1, s05, f1, f05)):
                    metric_evals[mkey] = {"verdict": "INCOMPLETE_OR_INVALID"}
                    continue
                vs1, vs05, vf1, vf05 = s1.get(mkey), s05.get(mkey), f1.get(mkey), f05.get(mkey)
                if not all(_is_finite_real(v) and float(v) > DENOM_FLOOR for v in (vs1, vs05, vf1, vf05)):
                    metric_evals[mkey] = {"verdict": "INCOMPLETE_OR_INVALID"}
                    continue
                ev_s = _eval_pair_dt_scalar(float(vs1), float(vs05))
                ev_f = _eval_pair_dt_scalar(float(vf1), float(vf05))
                ev_r = _eval_pair_dt_scalar(float(vs1) / float(vf1), float(vs05) / float(vf05))
                ord_ok = (float(vs1) > float(vf1)) and (float(vs05) > float(vf05))
                if not ord_ok:
                    verd = "ORDERING_REVERSED"
                elif all(e["status"] == "DT_STABLE_LE_5PCT" for e in (ev_s, ev_f, ev_r)):
                    verd = "DT_STABLE_ON_PAIR"
                else:
                    verd = "DT_SENSITIVE_ON_PAIR"
                metric_evals[mkey] = {"ordering_S_gt_F": ord_ok, "S": ev_s, "F": ev_f, "S_over_F": ev_r, "verdict": verd}
            dt_pairs[key] = metric_evals

    # 3. Physical pinch-depth sensitivity (s202, 12c, mu=0.5, pinch_frac in {0.25, 0.40, 0.55}) — S2C-01 gated!
    depth_table: dict[str, Any] = {}
    for pf in (0.25, 0.40, 0.55):
        pf_key = f"pf{int(round(pf * 100)):02d}"
        row_d: dict[str, Any] = {}
        for c in ("S", "F"):
            a = _find(202, 12, 0.5, 1.0, pf, c)
            if a is None:
                row_d[c] = None
                continue
            pc_ok = a.get("pinch_complete") is True
            c25_ok = a.get("pinch_impulse_common_25_covered") is True
            rel_ok = a.get("release_complete") is True
            ep_ok = a.get("endpoint_complete") is True
            hf_free = a.get("hold_free_contact_free") is True
            free_res_ok = bool(ep_ok and hf_free)
            row_d[c] = {
                "arm_id": a.get("arm_id"),
                "status": a.get("status"),
                "pinch_complete": pc_ok,
                "pinch_impulse_common_25_covered": c25_ok,
                "release_complete": rel_ok,
                "endpoint_complete": ep_ok,
                "hold_free_contact_free": hf_free if ep_ok else None,
                "free_residual_eligible": free_res_ok,
                "y_pinch_end": a.get("y_pinch_end"),
                "y_rel_target": a.get("y_rel_target"),
                # Completed-phase primary columns (strictly null when phase/interval incomplete!)
                "peak_p_blade_pinch_over_sy": a.get("peak_p_blade_pinch_over_sy") if pc_ok else None,
                "max_load_pinch_frac": a.get("max_load_pinch_frac") if pc_ok else None,
                "p_blade_at_pinch_end_over_sy": a.get("p_blade_at_pinch_end_over_sy") if pc_ok else None,
                "p_blade_pinch_tail_mean_over_sy": a.get("p_blade_pinch_tail_mean_over_sy") if pc_ok else None,
                "pinch_impulse_total": a.get("pinch_impulse_total") if pc_ok else None,
                "pinch_impulse_common_25": a.get("pinch_impulse_common_25") if c25_ok else None,
                "pinch_work_norm": a.get("pinch_work_norm") if pc_ok else None,
                # Observed-prefix preservation columns (always clearly separated from completed-phase values)
                "peak_p_blade_pinch_observed_over_sy": a.get("peak_p_blade_pinch_observed_over_sy"),
                "p_blade_last_pinch_observed_over_sy": a.get("p_blade_last_pinch_observed_over_sy"),
                "pinch_impulse_observed": a.get("pinch_impulse_observed"),
                "pinch_impulse_common_25_observed": a.get("pinch_impulse_common_25_observed"),
                "pinch_work_observed_norm": a.get("pinch_work_observed_norm"),
                # Separated contact-arc & release/residual columns
                "theta_cov_phys_at_max_load_deg": a.get("theta_cov_phys_at_max_load_deg") if pc_ok else None,
                "theta_cov_phys_whole_trace_max_deg": a.get("theta_cov_phys_whole_trace_max_deg"),
                "end_of_pinch_snapshot": a.get("end_of_pinch_snapshot") if pc_ok else None,
                "end_of_release_snapshot": a.get("end_of_release_snapshot") if rel_ok else None,
                "theta_cov_phys_final_deg": a.get("theta_cov_phys_final_deg") if ep_ok else None,
                "mean_grain_ar_final": a.get("mean_grain_ar_final") if ep_ok else None,
                "flat_pct_vs_init_discrete": a.get("flat_pct_vs_init_discrete") if ep_ok else None,
                "hold_free_max_p_blade_over_sy": a.get("hold_free_max_p_blade_over_sy") if ep_ok else None,
                # Contact-free residual columns (strictly gated on BOTH endpoint_complete and hold_free_contact_free!)
                "free_residual_theta_cov_phys_deg": a.get("theta_cov_phys_final_deg") if free_res_ok else None,
                "free_residual_mean_grain_ar": a.get("mean_grain_ar_final") if free_res_ok else None,
                "free_residual_flat_pct_vs_init_discrete": a.get("flat_pct_vs_init_discrete") if free_res_ok else None,
            }
        depth_table[pf_key] = row_d

    return {
        "scope_limitations": {
            "seed_generalization": "2-seed design-layout contrast (s101 symmetric vs s202 asymmetric); s303 and random packings are NOT tested in Stage 2C.",
            "s101_dt_half_status": "NOT_MEASURED",
            "free_residual_eligibility": "Free-residual shape/coverage statistics are populated ONLY when endpoint_complete=True AND hold_free_contact_free=True.",
            "convergence_claim_scope": "Passing triplets justify 'PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS' only, not general mesh convergence or 3D industrial validity.",
        },
        "thresholds": {
            "rel_tol": CONVERGENCE_REL_TOL,
            "boundary_eps": BOUNDARY_EPS,
            "closed_boundary_rule": "rel <= rel_tol + boundary_eps",
            "denom_floor": DENOM_FLOOR,
            "prec_floor": PREC_FLOOR,
        },
        "grid_convergence_triplets": grid_triplets,
        "timestep_convergence_pairs_s202": dt_pairs,
        "pinch_depth_sensitivity_s202_12c_mu05": depth_table,
    }


# ---------------------------------------------------------------------------
# Conflict-Checked Archive Reader for Optional Stage 2B 12c Cross-Check (R4-01, S2C-06)
# ---------------------------------------------------------------------------

def _normalize_archive_member_path(name: str) -> str:
    if not isinstance(name, str) or not name or name.startswith("/") or name.startswith("\\"):
        raise ValueError(f"unsafe or absolute archive member path: {name!r}")
    cleaned = name.replace("\\", "/")
    first_seg = cleaned.split("/", 1)[0]
    if ":" in first_seg:
        raise ValueError(f"drive-qualified archive member path: {name!r}")
    norm = posixpath.normpath(cleaned)
    if norm in ("", ".") or norm.startswith("../") or norm == "..":
        raise ValueError(f"unsafe archive member path: {name!r}")
    return norm


def _extract_stage2b_trace_peaks(trace_bytes: bytes) -> tuple[float, float, str]:
    """Compute (whole_trace_peak, pinch_peak, max_load_phase) directly from archived Stage 2B trace.csv."""
    text = trace_bytes.decode("utf-8")
    reader = csv.reader(text.splitlines())
    header = next(reader, None)
    if not header or "phase" not in header or "p_blade_n_over_sy" not in header:
        raise ValueError("missing required columns in archived Stage 2B trace.csv")
    i_ph = header.index("phase")
    i_p = header.index("p_blade_n_over_sy")
    peak_all = 0.0
    peak_pinch = 0.0
    peak_phase = "INITIAL"
    for row in reader:
        if len(row) != len(header):
            raise ValueError("malformed row width in archived Stage 2B trace.csv")
        ph = row[i_ph]
        pv = float(row[i_p])
        if not math.isfinite(pv):
            raise ValueError("nonfinite pressure in archived Stage 2B trace.csv")
        if pv > peak_all:
            peak_all = pv
            peak_phase = ph
        if ph == "PINCH" and pv > peak_pinch:
            peak_pinch = pv
    return peak_all, peak_pinch, peak_phase


def load_stage2b_archive_records_strict(archive_paths: Path | list[Path]) -> dict[str, dict[str, Any]]:
    """Load Stage 2B archived arm records from one or more tar(.gz)/directories with strict conflict rejection.

    R2-02 (S2C-06): When identical result.json records appear across multiple archives (e.g., receipts-only dir
    + raw trace tarball), trace-verified fields are merged order-independently, trace whole-trace peaks are
    verified against result.json, and conflicting trace/result bytes fail closed with ValueError.
    """
    paths = [archive_paths] if isinstance(archive_paths, Path) else list(archive_paths)
    records: dict[str, dict[str, Any]] = {}
    record_raw_bytes: dict[str, bytes] = {}
    record_trace_bytes: dict[str, bytes] = {}

    for archive_path in paths:
        member_bytes: dict[str, bytes] = {}
        if archive_path.is_file():
            with tarfile.open(archive_path, "r:*") as tf:
                for member in tf.getmembers():
                    if member.issym() or member.islnk():
                        raise ValueError(f"unsafe link member in archive {archive_path}: {member.name!r}")
                    if not member.isfile():
                        continue
                    norm = _normalize_archive_member_path(member.name)
                    fobj = tf.extractfile(member)
                    if fobj is None:
                        continue
                    data = fobj.read()
                    if norm in member_bytes:
                        if member_bytes[norm] != data:
                            raise ValueError(f"conflicting duplicate archive path in {archive_path}: {norm}")
                        continue
                    member_bytes[norm] = data
        elif archive_path.is_dir():
            for p in sorted(archive_path.rglob("*")):
                if not p.is_file():
                    continue
                rel = _normalize_archive_member_path(p.relative_to(archive_path).as_posix())
                member_bytes[rel] = p.read_bytes()
        else:
            raise ValueError(f"archive path does not exist: {archive_path}")

        groups: dict[tuple[str, str], dict[str, bytes]] = {}
        for norm, data in member_bytes.items():
            parent = posixpath.dirname(norm)
            base = posixpath.basename(norm)
            if base in ("result.json", "receipt.json", "trace.csv"):
                groups.setdefault(("dir", parent), {})[base] = data
            elif base.endswith("_result.json"):
                prefix = base[: -len("_result.json")]
                groups.setdefault(("flat", f"{parent}/{prefix}" if parent else prefix), {})["result.json"] = data
            elif base.endswith("_receipt.json"):
                prefix = base[: -len("_receipt.json")]
                groups.setdefault(("flat", f"{parent}/{prefix}" if parent else prefix), {})["receipt.json"] = data

        for gkey in sorted(groups):
            parent = gkey[1]
            bundle = groups[gkey]
            if "result.json" not in bundle or "receipt.json" not in bundle:
                continue
            res_raw = bundle["result.json"]
            rcpt_raw = bundle["receipt.json"]
            res_obj = json.loads(res_raw.decode("utf-8"))
            rcpt_obj = json.loads(rcpt_raw.decode("utf-8"))
            if not isinstance(res_obj, dict) or not isinstance(rcpt_obj, dict):
                raise ValueError(f"non-dict Stage 2B record in {archive_path}:{parent}")
            if (
                res_obj.get("label") != LABEL
                or res_obj.get("physics_result") is not False
                or res_obj.get("stage3_go") is not False
                or res_obj.get("three_dimensional_go") is not False
            ):
                raise ValueError(f"invalid scope flags in archived Stage 2B record {archive_path}:{parent}")
            if not _is_finite_real(res_obj.get("peak_p_blade_over_sy")):
                raise ValueError(f"invalid peak_p_blade_over_sy in archived Stage 2B record {archive_path}:{parent}")
            if hashlib.sha256(res_raw).hexdigest() != rcpt_obj.get("result_sha256"):
                raise ValueError(f"result_sha256 mismatch in archived Stage 2B record {archive_path}:{parent}")
            pinch_peak: float | None = None
            peak_phase: str | None = None
            phase_basis = "whole_trace_result_json_only"
            has_trace = "trace.csv" in bundle
            if has_trace:
                t_raw = bundle["trace.csv"]
                t_sha = hashlib.sha256(t_raw).hexdigest()
                if t_sha != res_obj.get("trace_sha256") or t_sha != rcpt_obj.get("trace_sha256"):
                    raise ValueError(f"trace_sha256 mismatch in archived Stage 2B record {archive_path}:{parent}")
                trace_peak_all, pinch_peak, peak_phase = _extract_stage2b_trace_peaks(t_raw)
                if not math.isclose(trace_peak_all, float(res_obj["peak_p_blade_over_sy"]), rel_tol=1e-6, abs_tol=1e-6):
                    raise ValueError(
                        f"Stage 2B trace whole-trace peak ({trace_peak_all}) mismatches result.json "
                        f"({res_obj['peak_p_blade_over_sy']}) in {archive_path}:{parent}"
                    )
                phase_basis = "verified_from_stage2b_trace_csv"

            arm_id = res_obj.get("arm_id")
            if not isinstance(arm_id, str) or not arm_id:
                raise ValueError(f"missing arm_id in archived Stage 2B record {archive_path}:{parent}")
            if arm_id in records:
                if record_raw_bytes[arm_id] != res_raw:
                    raise ValueError(f"conflicting duplicate Stage 2B arm_id across paths/archives: {arm_id}")
                if has_trace:
                    t_raw = bundle["trace.csv"]
                    if arm_id in record_trace_bytes:
                        if record_trace_bytes[arm_id] != t_raw:
                            raise ValueError(f"conflicting duplicate Stage 2B trace.csv for arm_id: {arm_id}")
                    else:
                        # Order-independent upgrade from receipts-only record to trace-verified record!
                        records[arm_id]["_stage2b_peak_pinch_over_sy"] = pinch_peak
                        records[arm_id]["_stage2b_peak_phase"] = peak_phase
                        records[arm_id]["_stage2b_peak_phase_basis"] = phase_basis
                        record_trace_bytes[arm_id] = t_raw
                continue
            enriched = dict(res_obj)
            enriched["_stage2b_peak_pinch_over_sy"] = pinch_peak
            enriched["_stage2b_peak_phase"] = peak_phase
            enriched["_stage2b_peak_phase_basis"] = phase_basis
            records[arm_id] = enriched
            record_raw_bytes[arm_id] = res_raw
            if has_trace:
                record_trace_bytes[arm_id] = bundle["trace.csv"]
    return records


def _run_one(spec: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    eng = cl.load_engine(REPO)
    arm_id = spec["arm_id"]
    r = run_cluster_arm_stage2c(
        eng,
        arm_id,
        contact=spec["contact"],
        pinch_frac=spec["pinch_frac"],
        shear_over_d=spec["shear_over_d"],
        mu=spec["mu"],
        seed=spec["seed"],
        cells=spec["cells"],
        dt_scale=spec["dt_scale"],
        x_shift_phys=spec["x_shift_phys"],
        limit_s=spec["limit_s"],
        out=Path(spec["out_root"]) / arm_id,
    )
    pk_str = f"{r['peak_p_blade_pinch_over_sy']:.4f}" if r["peak_p_blade_pinch_over_sy"] is not None else "None"
    imp_str = f"{r['pinch_impulse_total']:.4f}" if r["pinch_impulse_total"] is not None else "None"
    print(
        f"[DONE] {arm_id} [{r['status']}]: p_pk={pk_str} I_pinch={imp_str} "
        f"covP@Pmax={r['theta_cov_phys_at_max_load_deg']:.1f} gr_AR={r['mean_grain_ar_final']:.3f} "
        f"flat={r['flat_pct_vs_init_discrete']:.2f}% hold_free={r['hold_free_contact_free']} wall={r['elapsed_s']:.1f}s",
        flush=True,
    )
    return arm_id, r


def _build_qc(results: dict[str, dict[str, Any]], planned_n: int) -> dict[str, Any]:
    return {
        "n_arms_planned": planned_n,
        "n_arms_verified": len(results),
        "n_complete": sum(1 for r in results.values() if r.get("status") == "COMPLETE"),
        "n_domain_exit": sum(1 for r in results.values() if str(r.get("status", "")).startswith("DOMAIN_EXIT")),
        "n_time_limit": sum(1 for r in results.values() if r.get("status") == "TIME_LIMIT"),
        "domain_exit_arms": sorted(k for k, r in results.items() if str(r.get("status", "")).startswith("DOMAIN_EXIT")),
        "time_limit_arms": sorted(k for k, r in results.items() if r.get("status") == "TIME_LIMIT"),
        "total_dup_steps": sum(int(r.get("dup_steps", 0)) for r in results.values()),
        "total_nonfinite": sum(int(r.get("nonfinite_count", 0)) for r in results.values()),
        "min_blade_n_over_sy": min((float(r.get("min_blade_n_over_sy", 0.0)) for r in results.values()), default=0.0),
        "min_am_n_over_sy": min((float(r.get("min_am_n_over_sy", 0.0)) for r in results.values()), default=0.0),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="2D Coating MPM Stage 2C: Grid (12/18/24c) x dt/2 x Pinch-Depth Convergence Pack (36 arms)."
    )
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify 7 pinned sources, code hashes, thread env, and all 36 arm contracts (0 MPM steps).")

    ra = sub.add_parser("RUN_ALL", help="Run all 36 preregistered Stage 2C arms with atomic publish and resume.")
    ra.add_argument("--out", required=True, type=Path)
    ra.add_argument("--workers", type=int, default=20)
    ra.add_argument("--limit-s", type=float, default=DEFAULT_ARM_LIMIT_S)

    an = sub.add_parser(
        "ANALYZE_ONLY",
        help="Read-only verification & offline analysis of an existing Stage 2C output directory (never mutates stage2c_summary.json).",
    )
    an.add_argument("--dir", required=True, type=Path)
    an.add_argument("--analysis-out", type=Path, default=None)
    an.add_argument("--limit-s", type=float, default=DEFAULT_ARM_LIMIT_S)
    an.add_argument(
        "--stage2b-archive",
        action="append",
        type=Path,
        default=None,
        help="Optional Stage 2/2B archive tar/dir (may be repeated) for 12c shift/schedule cross-check.",
    )

    args = ap.parse_args(argv)
    eng = cl.load_engine(REPO)

    if args.cmd == "CHECK_ONLY":
        specs = build_stage2c_specs(Path("."))
        contracts_summary: dict[str, Any] = {}
        seed_geom_hashes: dict[int, set[str]] = {101: set(), 202: set()}
        for sp in specs:
            c = _expected_arm_contract(
                contact=sp["contact"],
                pinch_frac=sp["pinch_frac"],
                shear_over_d=sp["shear_over_d"],
                mu=sp["mu"],
                seed=sp["seed"],
                cells=sp["cells"],
                dt_scale=sp["dt_scale"],
                x_shift_phys=sp["x_shift_phys"],
                limit_s=sp["limit_s"],
                engine=eng,
            )
            seed_geom_hashes[sp["seed"]].add(c["se_centers0_sha256"])
            contracts_summary[sp["arm_id"]] = {
                "block": sp["block"],
                "grid": c["grid"],
                "x_shift_cells": c["x_shift_cells"],
                "n_se_points": c["n_se_points"],
                "n_pinch": c["n_pinch"],
                "n_shear": c["n_shear"],
                "n_rel": c["n_rel"],
                "n_hold": c["n_hold"],
                "planned_steps": c["planned_steps"],
                "spec_sha256": c["spec_sha256"],
            }
        geom_invariance_ok = all(len(hset) == 1 for hset in seed_geom_hashes.values())
        driver.require(geom_invariance_ok, f"geometry invariance failed across grids: {seed_geom_hashes}")
        env = _runtime_env_info()
        print(
            json.dumps(
                {
                    "label": LABEL,
                    "study_scope": STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "registration": REGISTRATION,
                    "pinned_sources_ok": True,
                    "n_pinned_sources": len(eng.source_record()),
                    "code_hashes": _code_hashes(REPO),
                    "code_git_sha": _git_head_sha(REPO),
                    "n_arms_planned": len(specs),
                    "default_arm_limit_s": DEFAULT_ARM_LIMIT_S,
                    "continuous_geometry_grid_invariance_ok": geom_invariance_ok,
                    "seed_se_centers0_sha256": {f"s{sd}": next(iter(hs)) for sd, hs in seed_geom_hashes.items()},
                    "thread_env": env["thread_env"],
                    "mpm_steps": 0,
                    "arms": contracts_summary,
                },
                indent=2,
            )
        )
        return 0

    if args.cmd == "RUN_ALL":
        if not (_is_finite_real(args.limit_s) and float(args.limit_s) > 0.0):
            print("ERROR: --limit-s must be a finite positive number", file=sys.stderr)
            return 1
        if not (_is_strict_int(args.workers) and args.workers > 0):
            print("ERROR: --workers must be a positive integer", file=sys.stderr)
            return 1
        t0 = time.monotonic()
        args.out.mkdir(parents=True, exist_ok=True)
        try:
            with _exclusive_run_lock(args.out, purpose="RUN_ALL"):
                specs = build_stage2c_specs(args.out, limit_s=float(args.limit_s))
                results: dict[str, dict[str, Any]] = {}
                with concurrent.futures.ProcessPoolExecutor(max_workers=int(args.workers)) as ex:
                    for arm_id, r in ex.map(_run_one, specs):
                        results[arm_id] = r
                qc = _build_qc(results, len(specs))
                evaluation = evaluate_stage2c_results(results)
                summary = {
                    "label": LABEL,
                    "study_scope": STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "registration": REGISTRATION,
                    "limit_s": float(args.limit_s),
                    "n_arms": len(results),
                    "wall_s": round(time.monotonic() - t0, 2),
                    "code_hashes": _code_hashes(REPO),
                    "code_git_sha": _git_head_sha(REPO),
                    "qc": qc,
                    "evaluation": evaluation,
                    "arms": results,
                }
                summary_path = args.out / "stage2c_summary.json"
                if c2b._summary_matches_expected(summary_path, summary, volatile_keys=("wall_s",)):
                    print(f"[REUSE-SUMMARY] {summary_path.name} already verified for {len(results)}/36 arms", flush=True)
                else:
                    c2b._atomic_write_json(summary_path, summary)
                print(f"[ALL STAGE 2C FINISHED] {len(results)}/36 arms in {summary['wall_s']}s | QC={qc}", flush=True)
                return 0 if qc["n_time_limit"] == 0 else 2
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1

    if args.cmd == "ANALYZE_ONLY":
        if not (_is_finite_real(args.limit_s) and float(args.limit_s) > 0.0):
            print("ERROR: --limit-s must be a finite positive number", file=sys.stderr)
            return 1
        in_dir = Path(args.dir)
        if not in_dir.is_dir():
            print(f"ERROR: directory not found: {in_dir}", file=sys.stderr)
            return 1
        out_path = Path(args.analysis_out) if args.analysis_out is not None else (in_dir / "stage2c_offline_analysis.json")
        if out_path.resolve() == (in_dir / "stage2c_summary.json").resolve():
            print("ERROR: --analysis-out cannot target stage2c_summary.json", file=sys.stderr)
            return 1

        # S2C-04: Hold the SAME OS kernel exclusive lock from before reading through atomic publication!
        try:
            with _exclusive_run_lock(in_dir, purpose="ANALYZE_ONLY"):
                specs = build_stage2c_specs(in_dir, limit_s=float(args.limit_s))
                verified_arms: dict[str, dict[str, Any]] = {}
                missing_or_invalid: list[str] = []
                for sp in specs:
                    c = _expected_arm_contract(
                        contact=sp["contact"],
                        pinch_frac=sp["pinch_frac"],
                        shear_over_d=sp["shear_over_d"],
                        mu=sp["mu"],
                        seed=sp["seed"],
                        cells=sp["cells"],
                        dt_scale=sp["dt_scale"],
                        x_shift_phys=sp["x_shift_phys"],
                        limit_s=sp["limit_s"],
                        engine=eng,
                    )
                    r = _try_load_verified_arm(in_dir / sp["arm_id"], sp["arm_id"], contract=c, allow_time_limit=True)
                    if r is not None:
                        verified_arms[sp["arm_id"]] = r
                    else:
                        missing_or_invalid.append(sp["arm_id"])

                stage2b_crosscheck: dict[str, Any] | None = None
                if args.stage2b_archive:
                    try:
                        s2b_recs = load_stage2b_archive_records_strict([Path(p) for p in args.stage2b_archive])
                    except Exception as exc:
                        print(f"ERROR: Stage 2B archive verification failed: {exc}", file=sys.stderr)
                        return 1
                    pairs: dict[str, Any] = {}
                    for seed in (101, 202):
                        for mu in (0.0, 0.5):
                            mu_tag = f"{int(round(mu * 100)):02d}"
                            for contact in ("S", "F"):
                                id_2c = f"C2C_{contact}_S{seed}_C12_MU{mu_tag}_DT10_PF40"
                                id_2b = f"CLUST7_{contact}_SHEAR_MU{mu_tag}_S{seed}"
                                id_2b_alt = (
                                    f"CLUST7_{contact}_SHEAR_MU05"
                                    if (seed == 101 and math.isclose(mu, 0.5, abs_tol=1e-12))
                                    else id_2b
                                )
                                r2c = verified_arms.get(id_2c)
                                r2b = s2b_recs.get(id_2b) or s2b_recs.get(id_2b_alt)
                                if r2c is not None and r2b is not None:
                                    p2c_whole = float(r2c["peak_p_blade_over_sy"])
                                    p2c_pinch = r2c.get("peak_p_blade_pinch_over_sy")
                                    p2b_whole = float(r2b["peak_p_blade_over_sy"])
                                    p2b_pinch = r2b.get("_stage2b_peak_pinch_over_sy")
                                    p2b_phase = r2b.get("_stage2b_peak_phase")
                                    p2b_basis = str(r2b.get("_stage2b_peak_phase_basis", "whole_trace_result_json_only"))
                                    abs_diff_pinch = (
                                        abs(float(p2c_pinch) - float(p2b_pinch))
                                        if (_is_finite_real(p2c_pinch) and _is_finite_real(p2b_pinch))
                                        else None
                                    )
                                    pairs[id_2c] = {
                                        "stage2b_arm_id": r2b.get("arm_id"),
                                        "stage2c_max_load_phase": r2c.get("max_load_phase"),
                                        "stage2b_peak_phase": p2b_phase,
                                        "stage2b_peak_phase_basis": p2b_basis,
                                        "stage2c_peak_whole_trace_over_sy": p2c_whole,
                                        "stage2b_peak_whole_trace_over_sy": p2b_whole,
                                        "abs_diff_whole_trace_peak": abs(p2c_whole - p2b_whole),
                                        "rel_diff_whole_trace_peak": abs(p2c_whole - p2b_whole) / max(abs(p2b_whole), DENOM_FLOOR),
                                        "stage2c_peak_pinch_over_sy": p2c_pinch,
                                        "stage2b_peak_pinch_over_sy": p2b_pinch,
                                        "abs_diff_pinch_peak": abs_diff_pinch,
                                    }
                    stage2b_crosscheck = {
                        "archive_paths": [str(p) for p in args.stage2b_archive],
                        "n_stage2b_records_loaded": len(s2b_recs),
                        "n_12c_pairs_compared": len(pairs),
                        "pairs": pairs,
                    }

                payload = {
                    "label": LABEL,
                    "study_scope": STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "registration": REGISTRATION,
                    "analysis_mode": "OFFLINE_READ_ONLY",
                    "source_dir": str(in_dir),
                    "limit_s": float(args.limit_s),
                    "qc": _build_qc(verified_arms, len(specs)),
                    "missing_or_invalid_arms": sorted(missing_or_invalid),
                    "evaluation": evaluate_stage2c_results(verified_arms),
                    "stage2b_12c_crosscheck": stage2b_crosscheck,
                    "analyzed_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                }
                c2b._atomic_write_json(out_path, payload)
                print(
                    f"[ANALYZE_ONLY OK] verified={len(verified_arms)}/{len(specs)} "
                    f"missing_or_invalid={len(missing_or_invalid)} -> {out_path}",
                    flush=True,
                )
                return 0
        except RuntimeError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1

    return 2


if __name__ == "__main__":
    sys.exit(main())
