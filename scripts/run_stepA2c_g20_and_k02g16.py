#!/usr/bin/env python3
"""Suyoung 2D Step A-2C: 19-arm Revised Development Load-Sensitivity Pack (K02 g16 x 10 + K10 g20 x 9).

Scope: DEVELOPMENT_DATA_ONLY / DEVELOPMENT_LOAD_SENSITIVITY
  (physics_result=False, slim_3b_n64=True, full_memo32_stage3_complete=False,
   stage3_go=False, three_dimensional_go=False).

Revisions locking Codex audit_prelaunch_hit2_1203 (A-01, A-02, A-03, X-01):
  - Byte-pinned 7 sources + 2 pinned drivers verified BEFORE directory creation / execution (3B-S01).
  - A-01: Label restricted to DEVELOPMENT_LOAD_SENSITIVITY; stores per-seed intervals [L, U] and
    evaluates BOTH memo_v3_2 §4 detailed interval formula AND summary mean(|Delta phi|) formula.
  - A-02: Native 25-step stopping point kept untouched; exact backward fixed physical time-window
    (0.010) step-impulse integral stored separately with explicit NOT_BRACKETED when target not
    reached; auxiliary common load readout points (0.24 for K10, 0.38 for K02) recorded separately.
  - A-03: Actual integer grid h = 1/grid Richardson 3-point helper requiring strict monotonicity
    and stable p > 0.5 (else N/A); per-seed ordering checks; CB20 boundary crossing marked INDETERMINATE.
  - X-01: Per-arm spec_sha256 binding all sources/drivers/runner/spec params, strict separation of
    file_complete vs target_reached, staging -> self-verify -> two-rename atomic publish + pre/mid
    rename crash recovery, strict JSON type-aware summary verification & atomic summary write.
  - Stage-ordered execution: short K02 g16 (10 arms) run & published first, then K10 g20 (9 arms).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
import hashlib
import io
import json
import math
import os
import platform
import shutil
import sys
import time
from pathlib import Path
from typing import Any

try:
    import resource
except ImportError:  # Windows local unit-test environment
    resource = None  # type: ignore[assignment]

import numpy as np

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import suyoung_planA_step2_driver as s2  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
STUDY_SCOPE = "DEVELOPMENT_LOAD_SENSITIVITY"
REGISTRATION = "suyoung_planA_step2c_g20_and_k02g16_20261203"
FIXED_WINDOW_TIME = 0.010
LIMIT_S_K02 = 43200.0   # 12h safety cap for K02 g16 (~0.35-2.0h typical)
LIMIT_S_K10 = 108000.0  # 30h safety cap for K10 g20 (~14.8-17.5h typical @ 9 concurrent)

DRIVER_PINS = {
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py": "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step2_driver.py": "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
}

REF_S100 = {
    "step": 100,
    "phi_m": 0.7007856531531778,
    "phi_d": 0.7007842183101668,
    "p_bot_over_E": 0.0,
    "o10_nonaff_over_d0": 0.004496871854793672,
}

# Stage 1: 10 short K02 g16 arms (recovered & summarized BEFORE launching long K10 g20!)
ARMS_K02_G16 = [
    # 4 x mu=0.5 (completes 3-seed with archived s101)
    ("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202),
    ("K02_F05_g16_s202", 0.20, "F", 0.5, 16, 202),
    ("K02_A05_g16_s303", 0.20, "A", 0.5, 16, 303),
    ("K02_F05_g16_s303", 0.20, "F", 0.5, 16, 303),
    # 6 x mu=0.0 (3-seed auxiliary control)
    ("K02_A00_g16_s101", 0.20, "A", 0.0, 16, 101),
    ("K02_F00_g16_s101", 0.20, "F", 0.0, 16, 101),
    ("K02_A00_g16_s202", 0.20, "A", 0.0, 16, 202),
    ("K02_F00_g16_s202", 0.20, "F", 0.0, 16, 202),
    ("K02_A00_g16_s303", 0.20, "A", 0.0, 16, 303),
    ("K02_F00_g16_s303", 0.20, "F", 0.0, 16, 303),
]

# Stage 2: 9 long K10 g20 arms (3-point screening ladder g12 -> g16 -> g20 across all 3 seeds)
ARMS_K10_G20 = [
    ("K10_F00_g20_s101", 1.00, "F", 0.0, 20, 101),
    ("K10_F05_g20_s101", 1.00, "F", 0.5, 20, 101),
    ("K10_S_g20_s101",   1.00, "S", 0.5, 20, 101),
    ("K10_F00_g20_s202", 1.00, "F", 0.0, 20, 202),
    ("K10_F05_g20_s202", 1.00, "F", 0.5, 20, 202),
    ("K10_S_g20_s202",   1.00, "S", 0.5, 20, 202),
    ("K10_F00_g20_s303", 1.00, "F", 0.0, 20, 303),
    ("K10_F05_g20_s303", 1.00, "F", 0.5, 20, 303),
    ("K10_S_g20_s303",   1.00, "S", 0.5, 20, 303),
]

ARMS_ALL = ARMS_K02_G16 + ARMS_K10_G20


def verify_pinned_drivers(root: Path = ROOT) -> dict[str, str]:
    """3B-S01 / X-01: Verify exact SHA-256 of both pinned drivers before any output creation or execution."""
    verified: dict[str, str] = {}
    for rel, expected in DRIVER_PINS.items():
        p = Path(root) / rel
        if not p.is_file():
            raise RuntimeError(f"Pinned driver missing: {rel}")
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"Pinned driver SHA-256 mismatch for {rel}: actual={actual} expected={expected}")
        verified[rel] = actual
    return verified


def _strict_json_equal(a: Any, b: Any) -> bool:
    """Strict JSON value & type equality preventing Python bool==int coercion (X-01)."""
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


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON to a sibling temporary file, fsync, and atomically replace target path (X-01)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.tmp.{os.getpid()}.{time.time_ns()}"
    data = (json.dumps(payload, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    try:
        with tmp_path.open("wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _publish_staged_dir(stage_dir: Path, dst_dir: Path) -> None:
    """Publish a verified staging directory via two-rename swap with rollback (X-01)."""
    stale_dir: Path | None = None
    if dst_dir.exists():
        stale_dir = dst_dir.parent / f".{dst_dir.name}.stale.{os.getpid()}.{time.time_ns()}"
        os.rename(dst_dir, stale_dir)
    try:
        os.rename(stage_dir, dst_dir)
    except Exception:
        if stale_dir is not None and stale_dir.exists() and not dst_dir.exists():
            os.rename(stale_dir, dst_dir)
        raise
    if stale_dir is not None and stale_dir.exists():
        shutil.rmtree(stale_dir, ignore_errors=True)


def _summary_matches_expected(
    summary_path: Path,
    expected: dict[str, Any],
    *,
    volatile_keys: tuple[str, ...] = ("wall_s", "timestamp_utc"),
) -> bool:
    """Strict type-aware deep equality check of existing summary JSON vs reconstructed summary (X-01)."""
    if not summary_path.is_file():
        return False
    try:
        prev = json.loads(summary_path.read_text(encoding="utf-8"))
        if not isinstance(prev, dict):
            return False
        prev_cmp = {k: v for k, v in prev.items() if k not in volatile_keys}
        exp_cmp = {k: v for k, v in expected.items() if k not in volatile_keys}
        return _strict_json_equal(prev_cmp, exp_cmp)
    except (OSError, ValueError, TypeError):
        return False


def _max_rss_mb() -> float | None:
    if resource is None:
        return None
    try:
        ru = resource.getrusage(resource.RUSAGE_SELF)
        # On Linux ru_maxrss is in KiB
        return round(float(ru.ru_maxrss) / 1024.0, 2)
    except Exception:
        return None


def build_arm_spec_contract(
    name: str,
    kappa: float,
    contact: str,
    mu: float,
    cells: int,
    seed: int,
    *,
    sources_record: dict[str, Any],
    pinned_drivers: dict[str, str],
    n_disks: int = 64,
    do_unload: bool = False,
    window_time: float = FIXED_WINDOW_TIME,
    runner_sha256: str | None = None,
) -> dict[str, Any]:
    """Build deterministic execution specification & spec_sha256 binding all sources, drivers, and run params (X-01)."""
    p_target = 0.25 if float(kappa) >= 0.99 else 0.40
    aux_p = 0.24 if float(kappa) >= 0.99 else 0.38
    limit_s = LIMIT_S_K10 if int(cells) >= 20 else LIMIT_S_K02
    r_sha = runner_sha256 if runner_sha256 is not None else hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    spec_obj = {
        "registration": REGISTRATION,
        "study_scope": STUDY_SCOPE,
        "arm_id": str(name),
        "kappa_target": float(kappa),
        "contact": str(contact),
        "mu": float(mu),
        "cells_min_d": int(cells),
        "seed": int(seed),
        "n_disks": int(n_disks),
        "do_unload": bool(do_unload),
        "p_target_over_E": float(p_target),
        "aux_p_over_E": float(aux_p),
        "fixed_window_time": float(window_time),
        "pinned_sources": sources_record,
        "pinned_drivers": pinned_drivers,
        "runner_sha256": r_sha,
    }
    canonical = json.dumps(spec_obj, sort_keys=True, separators=(",", ":")).encode("utf-8")
    spec_sha = hashlib.sha256(canonical).hexdigest()
    return {**spec_obj, "limit_s": float(limit_s), "spec_sha256": spec_sha}


# ---------------------------------------------------------------------------
# A-02: Separate native 25-step vs exact fixed-time-window (0.010) readouts
# ---------------------------------------------------------------------------

def compute_trace_readouts(
    trace_bytes: bytes,
    *,
    p_target_over_E: float,
    aux_p_over_E: float,
    window_time: float = FIXED_WINDOW_TIME,
    phi_levels: tuple[float, ...] = (0.86, 0.90, 0.94),
) -> dict[str, Any]:
    """Compute independent trace integrity, native 25-step, exact backward fixed-window (0.010),
    auxiliary common load point, and raw-curve Phi-level pressure readouts (A-02).

    Exact fixed-window formula matches Codex fixed_window.py:
      impulse = r_[0.0, cumsum(p_bot * widths)]
      fixed(t_i) = (impulse[i+1] - interp(t_i - window_time, boundary, impulse)) / window_time
    If fixed window never reaches target, explicitly returns status='NOT_BRACKETED' and None phi
    (NEVER fabricates or extrapolates!).
    """
    rows = list(csv.DictReader(io.StringIO(trace_bytes.decode("ascii"), newline="")))
    if not rows:
        raise ValueError("Empty trace.csv")

    steps_int: list[int] = []
    load_t: list[float] = []
    load_p: list[float] = []
    load_phim: list[float] = []
    load_phid: list[float] = []
    load_am_share: list[float] = []
    load_o10: list[float] = []
    load_theta: list[float] = []
    all_load_phim: list[float] = []
    all_load_p: list[float] = []
    nonfinite = 0
    max_pen = 0.0
    max_res = 0.0

    for idx_r, r in enumerate(rows):
        st_v = int(r["step"])
        if st_v != idx_r:
            raise ValueError(f"Non-contiguous step at row {idx_r}: got {st_v}")
        steps_int.append(st_v)
        # Validate finiteness across all numeric columns
        for k, v in r.items():
            if k in ("step", "phase"):
                continue
            fv = float(v)
            if not math.isfinite(fv):
                nonfinite += 1
        ph = r["phase"]
        pm = float(r["phi_m"])
        pb = float(r["p_bot_over_E"])
        if "floor_max_penetration" in r:
            max_pen = max(max_pen, float(r["floor_max_penetration"]))
        if "momentum_y_residual" in r:
            max_res = max(max_res, abs(float(r["momentum_y_residual"])))
        if ph in ("INITIAL", "LOAD"):
            all_load_phim.append(pm)
            all_load_p.append(pb)
        if ph == "LOAD":
            load_t.append(float(r["time_code"]))
            load_p.append(pb)
            load_phim.append(pm)
            load_phid.append(float(r["phi_d"]))
            load_am_share.append(float(r.get("am_load_share", 0.0)))
            load_o10.append(float(r.get("o10_nonaff_over_d0", 0.0)))
            th_val = r["mean_abs_theta_AM_rad"] if "mean_abs_theta_AM_rad" in r else r.get("mean_abs_theta_AM", 0.0)
            load_theta.append(float(th_val))

    # Raw-curve first-crossing pressure at Phi_m levels (never mixed with smoothed stopping values!)
    raw_p_at_phi: dict[str, float | None] = {}
    for phi_tgt in phi_levels:
        val_out: float | None = None
        for i in range(1, len(all_load_phim)):
            f0, p0 = all_load_phim[i - 1], all_load_p[i - 1]
            f1, p1 = all_load_phim[i], all_load_p[i]
            if f0 <= phi_tgt <= f1 and f1 > f0:
                val_out = float(p0 + (phi_tgt - f0) / (f1 - f0) * (p1 - p0))
                break
        raw_p_at_phi[f"{phi_tgt:.2f}"] = val_out

    n_load = len(load_t)
    t_arr = np.asarray(load_t, dtype=np.float64)
    p_arr = np.asarray(load_p, dtype=np.float64)
    pm_arr = np.asarray(load_phim, dtype=np.float64)
    pd_arr = np.asarray(load_phid, dtype=np.float64)

    # Native 25-step rolling average (matching driver stopping rule)
    max_native25: float | None = None
    native25_target_idx: int | None = None
    native25_aux_idx: int | None = None
    if n_load >= 25:
        csum = np.r_[0.0, np.cumsum(p_arr)]
        roll25 = (csum[25:] - csum[:-25]) / 25.0  # aligned to index 24..n_load-1
        max_native25 = float(np.max(roll25))
        hits_t = np.nonzero(roll25 >= float(p_target_over_E))[0]
        if len(hits_t) > 0:
            native25_target_idx = int(hits_t[0] + 24)
        hits_a = np.nonzero(roll25 >= float(aux_p_over_E))[0]
        if len(hits_a) > 0:
            native25_aux_idx = int(hits_a[0] + 24)

    # Exact backward fixed physical time-window (window_time = 0.010) step-impulse integral
    w_t = float(window_time)
    max_fixed: float | None = None
    fixed_target_idx: int | None = None
    fixed_aux_idx: int | None = None
    dt_step: float | None = None
    if n_load >= 1:
        boundary = np.r_[0.0, t_arr]
        widths = np.diff(boundary)
        if not np.all(widths > 0.0):
            raise ValueError("Non-positive time step in LOAD trace")
        dt_step = float(widths[0])
        impulse = np.r_[0.0, np.cumsum(p_arr * widths)]
        valid = t_arr >= w_t - 1e-15
        if np.any(valid):
            valid_idx = np.nonzero(valid)[0]
            fixed_vals = (impulse[valid_idx + 1] - np.interp(t_arr[valid_idx] - w_t, boundary, impulse)) / w_t
            max_fixed = float(np.max(fixed_vals))
            ht = np.nonzero(fixed_vals >= float(p_target_over_E))[0]
            if len(ht) > 0:
                fixed_target_idx = int(valid_idx[ht[0]])
            ha = np.nonzero(fixed_vals >= float(aux_p_over_E))[0]
            if len(ha) > 0:
                fixed_aux_idx = int(valid_idx[ha[0]])

    def _pack_hit(idx_hit: int | None, threshold: float, max_val: float | None) -> dict[str, Any]:
        if idx_hit is None:
            return {
                "status": "NOT_BRACKETED",
                "threshold_p_over_E": float(threshold),
                "max_achieved_p_over_E": max_val,
                "load_step": None,
                "time_code": None,
                "phi_m": None,
                "phi_d": None,
                "am_load_share": None,
                "o10_nonaff_over_d0": None,
                "mean_abs_theta_AM": None,
            }
        return {
            "status": "REACHED",
            "threshold_p_over_E": float(threshold),
            "max_achieved_p_over_E": max_val,
            "load_step": int(idx_hit + 1),
            "time_code": float(t_arr[idx_hit]),
            "phi_m": float(pm_arr[idx_hit]),
            "phi_d": float(pd_arr[idx_hit]),
            "am_load_share": float(load_am_share[idx_hit]),
            "o10_nonaff_over_d0": float(load_o10[idx_hit]),
            "mean_abs_theta_AM": float(load_theta[idx_hit]),
        }

    return {
        "n_rows": len(rows),
        "n_load_steps": n_load,
        "dt_trace": dt_step,
        "nonfinite_trace_entries": int(nonfinite),
        "max_floor_penetration_trace": float(max_pen),
        "max_abs_momentum_residual_trace": float(max_res),
        "window_time": w_t,
        "native25_target": _pack_hit(native25_target_idx, p_target_over_E, max_native25),
        "native25_aux": _pack_hit(native25_aux_idx, aux_p_over_E, max_native25),
        "fixed_window_target": _pack_hit(fixed_target_idx, p_target_over_E, max_fixed),
        "fixed_window_aux": _pack_hit(fixed_aux_idx, aux_p_over_E, max_fixed),
        "raw_curve_p_over_E_at_phi": raw_p_at_phi,
        "o10_note": "disk_center_nonaffine_rms_over_d0_only_no_neighbor_swap_trajectory",
    }


# ---------------------------------------------------------------------------
# A-01: Canonical memo_v3_2 §4 detailed interval vs summary formula diagnostic
# ---------------------------------------------------------------------------

def evaluate_k02_af_diagnostic(
    delta_phi_by_seed: dict[int, float],
    *,
    delta_lo_by_seed: dict[int, float] | None = None,
    delta_hi_by_seed: dict[int, float] | None = None,
) -> dict[str, Any]:
    """Evaluate K02 Delta phi = phi_m(F) - phi_m(A) under BOTH canonical memo_v3_2 §4 formulas (A-01).

    Strictly labeled DEVELOPMENT_LOAD_SENSITIVITY (never formal A/F grade on 2-grid load-only data).
    Rejects median-only classification (which misclassifies [0, 0.021, 0.021] as A_INSUFFICIENT!).
    Flags any discrepancy between §4 detailed interval formula (L453) and §summary mean(|Delta phi|) (L96).
    """
    seeds = sorted(delta_phi_by_seed.keys())
    if not seeds:
        return {"diagnostic_only": True, "status": "NO_SEEDS"}
    d_vals = [float(delta_phi_by_seed[s]) for s in seeds]
    if delta_lo_by_seed is not None and delta_hi_by_seed is not None:
        l_vals = [float(delta_lo_by_seed[s]) for s in seeds]
        u_vals = [float(delta_hi_by_seed[s]) for s in seeds]
    else:
        l_vals = list(d_vals)
        u_vals = list(d_vals)

    mean_d = float(np.mean(d_vals))
    mean_abs_d = float(np.mean([abs(v) for v in d_vals]))
    mean_l = float(np.mean(l_vals))
    mean_u = float(np.mean(u_vals))
    med_d = float(np.median(d_vals))

    # Memo v3.2 §4 L453 detailed interval rule
    if mean_l >= 0.02 and all(v >= 0.01 for v in l_vals):
        detailed = "A_INSUFFICIENT"
    elif mean_u <= -0.02 and all(v <= -0.01 for v in u_vals):
        detailed = "A_OPPOSITE"
    elif mean_l >= -0.01 and mean_u <= 0.01 and all(lv >= -0.02 and uv <= 0.02 for lv, uv in zip(l_vals, u_vals)):
        detailed = "A_SUFFICIENT"
    else:
        detailed = "INTERMEDIATE"

    # Memo v3.2 L96 summary rule (uses mean(|Delta phi|) <= 0.01 for sufficient)
    if mean_l >= 0.02 and all(v >= 0.01 for v in l_vals):
        summary_rule = "A_INSUFFICIENT"
    elif mean_u <= -0.02 and all(v <= -0.01 for v in u_vals):
        summary_rule = "A_OPPOSITE"
    elif mean_abs_d <= 0.01 and all(abs(v) <= 0.02 for v in d_vals):
        summary_rule = "A_SUFFICIENT"
    else:
        summary_rule = "INTERMEDIATE"

    return {
        "diagnostic_only": True,
        "study_scope": STUDY_SCOPE,
        "formal_grade_allowed": False,
        "seeds": seeds,
        "per_seed_delta_phi": {str(s): float(delta_phi_by_seed[s]) for s in seeds},
        "per_seed_interval_L": {str(s): float(lv) for s, lv in zip(seeds, l_vals)},
        "per_seed_interval_U": {str(s): float(uv) for s, uv in zip(seeds, u_vals)},
        "mean_delta_phi": round(mean_d, 6),
        "mean_abs_delta_phi": round(mean_abs_d, 6),
        "median_delta_phi_reference_only": round(med_d, 6),
        "mean_L": round(mean_l, 6),
        "mean_U": round(mean_u, 6),
        "memo_v32_detailed_interval_class": detailed,
        "memo_v32_summary_abs_class": summary_rule,
        "formulas_agree": (detailed == summary_rule),
    }


# ---------------------------------------------------------------------------
# A-03: Actual integer-grid 3-point Richardson helper (monotone + p > 0.5 only)
# ---------------------------------------------------------------------------

def compute_richardson_3pt(grids: tuple[int, int, int], q_vals: tuple[float, float, float]) -> dict[str, Any]:
    """Solve 3-point Richardson extrapolation on actual integer grids (h = 1/grid) (A-03).

    Returns auxiliary extrapolated limit ONLY when:
      - grids strictly increase (g0 < g1 < g2 -> h0 > h1 > h2 > 0),
      - increments dq1 = q1 - q0 and dq2 = q2 - q1 are nonzero with identical sign (monotone),
      - observed convergence ratio r = (q0 - q1)/(q1 - q2) admits a stable order p > 0.5.
    Otherwise returns status='N/A' with p_obs=None, q_extrap=None.
    """
    g0, g1, g2 = int(grids[0]), int(grids[1]), int(grids[2])
    q0, q1, q2 = float(q_vals[0]), float(q_vals[1]), float(q_vals[2])
    if not (g0 > 0 and g0 < g1 < g2):
        raise ValueError(f"Expected strictly increasing positive grids, got {grids}")
    if not all(math.isfinite(q) for q in (q0, q1, q2)):
        return {"status": "N/A_NONFINITE", "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    h0, h1, h2 = 1.0 / g0, 1.0 / g1, 1.0 / g2
    dq1 = q1 - q0
    dq2 = q2 - q1
    base = {
        "grids": [g0, g1, g2],
        "h": [h0, h1, h2],
        "q": [q0, q1, q2],
        "dq_01": dq1,
        "dq_12": dq2,
        "monotone": (dq1 * dq2 > 0.0),
        "ladder_scope": "DEVELOPMENT_3PT_SCREENING_NOT_FORMAL_12_16_24_LADDER",
    }
    if abs(dq1) <= 1e-12 or abs(dq2) <= 1e-12 or (dq1 * dq2 <= 0.0):
        return {**base, "status": "N/A_NONMONOTONE_OR_ZERO_DIFF", "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}

    ratio_obs = dq1 / dq2  # > 0

    def _f(p: float) -> float:
        return ((h0 ** p - h1 ** p) / (h1 ** p - h2 ** p)) - ratio_obs

    lo_p, hi_p = 0.5, 10.0
    f_lo, f_hi = _f(lo_p), _f(hi_p)
    if f_lo > 0.0:
        # Observed ratio is smaller than p=0.5 minimum (sub-0.5 convergence / diverging)
        return {**base, "status": "N/A_ORDER_LE_0P5", "ratio_obs": ratio_obs, "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    if f_hi < 0.0:
        return {**base, "status": "N/A_ORDER_GT_10_UNSTABLE", "ratio_obs": ratio_obs, "p_obs": None, "q_extrap": None, "extrap_error_at_finest": None}
    for _ in range(80):
        mid = 0.5 * (lo_p + hi_p)
        if _f(mid) <= 0.0:
            lo_p = mid
        else:
            hi_p = mid
    p_obs = 0.5 * (lo_p + hi_p)
    # q(h) = q_inf + C * h^p -> q2 - q1 = C * (h2^p - h1^p) -> q_inf = q2 - C * h2^p
    c_est = (q2 - q1) / (h2 ** p_obs - h1 ** p_obs)
    q_extrap = q2 - c_est * (h2 ** p_obs)
    err_finest = q_extrap - q2
    cb20_status = None
    if min(q2, q_extrap) < 0.94 <= max(q2, q_extrap):
        cb20_status = "INDETERMINATE_CROSSES_0P94"
    elif q2 >= 0.94 and q_extrap >= 0.94:
        cb20_status = "ABOVE_0P94_BOTH"
    else:
        cb20_status = "BELOW_0P94_BOTH"
    return {
        **base,
        "status": "OK_AUXILIARY_EXTRAPOLATION",
        "ratio_obs": round(ratio_obs, 6),
        "p_obs": round(p_obs, 6),
        "q_extrap": round(q_extrap, 6),
        "extrap_error_at_finest": round(err_finest, 6),
        "cb20_0p94_band_check": cb20_status,
    }


# ---------------------------------------------------------------------------
# X-01: Per-arm verification, staging, crash recovery, and resume
# ---------------------------------------------------------------------------

def _classify_arm_outcome(res: dict[str, Any]) -> tuple[bool, str]:
    """Strictly separate file_complete from target_reached (X-01)."""
    status = res.get("status")
    hit_cap = bool(res.get("hit_cap", False))
    phi_m = res.get("phi_m_at_target")
    phi_valid = (phi_m is not None) and (not isinstance(phi_m, bool)) and math.isfinite(float(phi_m))
    if status == "COMPLETE" and (not hit_cap) and phi_valid:
        return True, "TARGET_REACHED"
    if status == "COMPLETE" and hit_cap:
        return False, "HIT_PRESSURE_CAP"
    if status == "COMPLETE" and (not phi_valid):
        return False, "COMPLETE_TARGET_UNREACHED"
    return False, str(status or "INCOMPLETE")


def _try_load_verified_arm(
    arm_dir: Path,
    contract: dict[str, Any],
    *,
    expected_max_steps_override: int | None = None,
) -> dict[str, Any] | None:
    """Verify arm directory against spec_sha256, file hashes, trace integrity, and driver invariants (X-01)."""
    res_p = arm_dir / "result.json"
    rcpt_p = arm_dir / "receipt.json"
    trace_p = arm_dir / "trace.csv"
    meta_p = arm_dir / "arm_meta.json"
    if not (res_p.is_file() and rcpt_p.is_file() and trace_p.is_file() and meta_p.is_file()):
        return None
    try:
        res_bytes = res_p.read_bytes()
        rcpt_bytes = rcpt_p.read_bytes()
        trace_bytes = trace_p.read_bytes()
        res = json.loads(res_bytes.decode("utf-8"))
        rcpt = json.loads(rcpt_bytes.decode("utf-8"))
        meta = json.loads(meta_p.read_text(encoding="utf-8"))
        if not (isinstance(res, dict) and isinstance(rcpt, dict) and isinstance(meta, dict)):
            return None

        t_sha = hashlib.sha256(trace_bytes).hexdigest()
        r_sha = hashlib.sha256(res_bytes).hexdigest()
        rc_sha = hashlib.sha256(rcpt_bytes).hexdigest()

        # Check all core flags, completion status, spec_sha256, and artifact hashes
        if not (
            res.get("label") == LABEL
            and res.get("status") == "COMPLETE"
            and res.get("physics_result") is False
            and res.get("stage3_go") is False
            and res.get("three_dimensional_go") is False
            and res.get("trace_sha256") == t_sha
            and rcpt.get("trace_sha256") == t_sha
            and rcpt.get("result_sha256") == r_sha
            and meta.get("label") == LABEL
            and meta.get("study_scope") == STUDY_SCOPE
            and meta.get("registration") == REGISTRATION
            and meta.get("physics_result") is False
            and meta.get("stage3_go") is False
            and meta.get("three_dimensional_go") is False
            and meta.get("arm_id") == contract["arm_id"]
            and meta.get("spec_sha256") == contract["spec_sha256"]
            and meta.get("trace_sha256") == t_sha
            and meta.get("result_sha256") == r_sha
            and meta.get("receipt_sha256") == rc_sha
            and meta.get("file_complete") is True
            and meta.get("max_steps_override") == expected_max_steps_override
            and not isinstance(meta.get("max_steps_override"), bool)
        ):
            return None

        # Verify run parameters in driver result.json match requested contract
        if not (
            res.get("contact") == contract["contact"]
            and res.get("cells_min_d") == contract["cells_min_d"]
            and res.get("seed") == contract["seed"]
            and res.get("n_disks") == contract["n_disks"]
            and res.get("do_unload") is contract["do_unload"]
            and math.isclose(float(res.get("kappa_target", -1.0)), contract["kappa_target"], abs_tol=1e-12)
            and math.isclose(float(res.get("mu", -1.0)), contract["mu"], abs_tol=1e-12)
            and math.isclose(float(res.get("p_target_over_E", -1.0)), contract["p_target_over_E"], abs_tol=1e-12)
        ):
            return None

        steps_done = res.get("steps_done")
        if isinstance(steps_done, bool) or not isinstance(steps_done, int) or steps_done <= 0:
            return None
        if rcpt.get("rows") != steps_done + 1:
            return None

        # Re-verify trace contiguity, finiteness, and readouts independently
        readouts = compute_trace_readouts(
            trace_bytes,
            p_target_over_E=contract["p_target_over_E"],
            aux_p_over_E=contract["aux_p_over_E"],
            window_time=contract["fixed_window_time"],
        )
        if readouts["n_rows"] != steps_done + 1 or readouts["nonfinite_trace_entries"] != 0:
            return None

        target_reached, disp = _classify_arm_outcome(res)
        if meta.get("target_reached") is not target_reached or meta.get("outcome_disposition") != disp:
            return None

        # Return unified verified record (non-mutating)
        return {
            "arm_id": contract["arm_id"],
            "spec_sha256": contract["spec_sha256"],
            "file_complete": True,
            "target_reached": target_reached,
            "outcome_disposition": disp,
            "driver_result": res,
            "readouts": readouts,
            "hashes": {
                "trace_sha256": t_sha,
                "result_sha256": r_sha,
                "receipt_sha256": rc_sha,
            },
            "max_rss_mb": meta.get("max_rss_mb"),
        }
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _recover_interrupted_publish(out: Path, contract: dict[str, Any]) -> None:
    """Recover from crash BEFORE or BETWEEN publish renames and clean up orphan .staging/.stale dirs (X-01)."""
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
    out_valid = out.exists() and (_try_load_verified_arm(out, contract) is not None)
    if not out_valid:
        for cand in staging_dirs + stale_dirs:
            if _try_load_verified_arm(cand, contract) is not None:
                _publish_staged_dir(cand, out)
                break
    for orphan in staging_dirs + stale_dirs:
        if orphan.exists():
            shutil.rmtree(orphan, ignore_errors=True)


def run_one_arm_staged(
    contract: dict[str, Any],
    out_root: Path,
    *,
    engine: Any = None,
    max_steps_override: int | None = None,
) -> tuple[str, dict[str, Any]]:
    """Run or safely reuse one Step A-2C arm via staging -> self-verify -> atomic publish (X-01)."""
    name = contract["arm_id"]
    out = Path(out_root) / name
    out.parent.mkdir(parents=True, exist_ok=True)
    _recover_interrupted_publish(out, contract)
    if max_steps_override is None:
        verified = _try_load_verified_arm(out, contract)
        if verified is not None:
            dr = verified["driver_result"]
            print(
                f"[SKIP-CKPT] {name}: disp={verified['outcome_disposition']} "
                f"phi_m={dr.get('phi_m_at_target')} phi_d={dr.get('phi_d_at_target')}",
                flush=True,
            )
            return name, verified

    stage_dir = out.parent / f".{out.name}.staging.{os.getpid()}.{time.time_ns()}"
    stage_dir.parent.mkdir(parents=True, exist_ok=True)
    try:
        eng = engine if engine is not None else s2.load_engine(ROOT)
        r = s2.run_3b_arm(
            eng,
            kappa_target=contract["kappa_target"],
            contact=contract["contact"],
            mu=contract["mu"],
            cells_min_d=contract["cells_min_d"],
            n_disks=contract["n_disks"],
            seed=contract["seed"],
            out=stage_dir,
            do_unload=contract["do_unload"],
            kind="RUN",
            limit_s=contract["limit_s"],
            max_steps_override=max_steps_override,
        )
        trace_bytes = (stage_dir / "trace.csv").read_bytes()
        res_bytes = (stage_dir / "result.json").read_bytes()
        rcpt_bytes = (stage_dir / "receipt.json").read_bytes()
        readouts = compute_trace_readouts(
            trace_bytes,
            p_target_over_E=contract["p_target_over_E"],
            aux_p_over_E=contract["aux_p_over_E"],
            window_time=contract["fixed_window_time"],
        )
        target_reached, disp = _classify_arm_outcome(r)
        arm_meta = {
            "label": LABEL,
            "study_scope": STUDY_SCOPE,
            "physics_result": False,
            "slim_3b_n64": True,
            "full_memo32_stage3_complete": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "registration": REGISTRATION,
            "arm_id": name,
            "spec_sha256": contract["spec_sha256"],
            "max_steps_override": max_steps_override,
            "file_complete": (r.get("status") == "COMPLETE" and readouts["nonfinite_trace_entries"] == 0),
            "target_reached": target_reached,
            "outcome_disposition": disp,
            "trace_sha256": hashlib.sha256(trace_bytes).hexdigest(),
            "result_sha256": hashlib.sha256(res_bytes).hexdigest(),
            "receipt_sha256": hashlib.sha256(rcpt_bytes).hexdigest(),
            "readouts": readouts,
            "max_rss_mb": _max_rss_mb(),
            "env": {
                "python": platform.python_version(),
                "numpy": np.__version__,
                "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
                "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS"),
                "MKL_NUM_THREADS": os.environ.get("MKL_NUM_THREADS"),
            },
            "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        }
        _atomic_write_json(stage_dir / "arm_meta.json", arm_meta)
        verified_staged = _try_load_verified_arm(
            stage_dir, contract, expected_max_steps_override=max_steps_override
        )
        if verified_staged is None:
            raise RuntimeError(f"Staged output failed self-verification for {name} (status={r.get('status')})")
        _publish_staged_dir(stage_dir, out)
        print(
            f"[DONE] {name}: disp={disp} steps={r['steps_done']} "
            f"phi_m={r['phi_m_at_target']} phi_d={r['phi_d_at_target']} "
            f"fixed010={readouts['fixed_window_target']['status']} wall={r['elapsed_s']:.1f}s",
            flush=True,
        )
        return name, verified_staged
    except Exception:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise


def _worker_entry(args_tuple: tuple[dict[str, Any], str]) -> tuple[str, dict[str, Any]]:
    contract, out_root_str = args_tuple
    return run_one_arm_staged(contract, Path(out_root_str))


def run_crosscheck_100(eng: Any, out_root: Path) -> dict[str, Any]:
    """Run mandatory 100-step cross-machine parity gate via atomic staging (repeatable cleanly twice, X-01)."""
    xc_dir = out_root / "_crosscheck_K02_F00_100"
    stage_dir = out_root / f"._crosscheck_K02_F00_100.staging.{os.getpid()}.{time.time_ns()}"
    stage_dir.parent.mkdir(parents=True, exist_ok=True)
    try:
        s2.run_3b_arm(
            eng,
            kappa_target=0.20,
            contact="F",
            mu=0.0,
            cells_min_d=12,
            n_disks=64,
            seed=101,
            out=stage_dir,
            do_unload=False,
            kind="CROSSCHECK_100",
            max_steps_override=100,
        )
        with (stage_dir / "trace.csv").open("r", encoding="ascii", newline="") as f:
            rows = list(csv.DictReader(f))
        last = rows[-1]
        if int(last["step"]) != 100:
            raise RuntimeError(f"Crosscheck expected step 100, got {last['step']}")
        diffs = {
            "d_phi_m": abs(float(last["phi_m"]) - REF_S100["phi_m"]),
            "d_phi_d": abs(float(last["phi_d"]) - REF_S100["phi_d"]),
            "d_p_bot_over_E": abs(float(last["p_bot_over_E"]) - REF_S100["p_bot_over_E"]),
            "d_o10": abs(float(last["o10_nonaff_over_d0"]) - REF_S100["o10_nonaff_over_d0"]),
        }
        ok = max(diffs.values()) <= 1e-12
        print(f"[CROSSCHECK_100] ok={ok} diffs={diffs}", flush=True)
        if not ok:
            raise RuntimeError(f"Cross-machine 100-step parity failed: {diffs}")
        _publish_staged_dir(stage_dir, xc_dir)
        return {"crosscheck_ok": True, "diffs": diffs}
    except Exception:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise


def _write_or_reuse_summary(
    summary_path: Path,
    results: dict[str, dict[str, Any]],
    *,
    phase: str,
    xc: dict[str, Any],
    pinned_drivers: dict[str, str],
    sources_record: dict[str, Any],
    wall_s: float,
) -> dict[str, Any]:
    n_file_complete = sum(1 for v in results.values() if v.get("file_complete") is True)
    n_target_reached = sum(1 for v in results.values() if v.get("target_reached") is True)
    dispositions = {k: v.get("outcome_disposition") for k, v in results.items()}
    summary = {
        "label": LABEL,
        "study_scope": STUDY_SCOPE,
        "physics_result": False,
        "slim_3b_n64": True,
        "full_memo32_stage3_complete": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "registration": REGISTRATION,
        "phase": phase,
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "wall_s": round(float(wall_s), 2),
        "n_arms": len(results),
        "n_file_complete": n_file_complete,
        "n_target_reached": n_target_reached,
        "dispositions": dispositions,
        "pinned_drivers": pinned_drivers,
        "pinned_sources": sources_record,
        **xc,
        "arms": results,
    }
    if _summary_matches_expected(summary_path, summary):
        print(f"[REUSE-SUMMARY] {summary_path.name} already verified for {len(results)} arms", flush=True)
    else:
        _atomic_write_json(summary_path, summary)
    return summary


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Suyoung 2D Step A-2C (Revised): 19-arm Development Load-Sensitivity Pack (K02 g16 x 10 + K10 g20 x 9)."
    )
    ap.add_argument("--check-only", action="store_true", help="Verify 7 pinned sources, 2 drivers & 19-arm spec (0 MPM steps).")
    ap.add_argument("--phase", choices=("all", "k02_g16", "k10_g20"), default="all", help="Run Stage 1 (k02_g16), Stage 2 (k10_g20), or both sequentially.")
    ap.add_argument("--out", type=Path, default=ROOT / "out_stepA2c")
    ap.add_argument("--workers", type=int, default=10, help="Max concurrent workers (K02 capped at 10, K10 capped at 9).")
    args = ap.parse_args(argv)

    # 3B-S01 / X-01: Verify pinned sources & pinned drivers BEFORE creating output dirs or running crosscheck!
    eng = s2.load_engine(ROOT)
    eng.verify()
    pinned_drivers = verify_pinned_drivers(ROOT)
    sources_record = eng.source_record()
    runner_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()

    if args.phase == "k02_g16":
        stage_groups = [("k02_g16", ARMS_K02_G16)]
    elif args.phase == "k10_g20":
        stage_groups = [("k10_g20", ARMS_K10_G20)]
    else:
        stage_groups = [("k02_g16", ARMS_K02_G16), ("k10_g20", ARMS_K10_G20)]

    contracts_by_stage = [
        (
            st_name,
            [
                build_arm_spec_contract(
                    name, kappa, contact, mu, cells, seed,
                    sources_record=sources_record, pinned_drivers=pinned_drivers, runner_sha256=runner_sha,
                )
                for (name, kappa, contact, mu, cells, seed) in specs
            ],
        )
        for st_name, specs in stage_groups
    ]

    if args.check_only:
        all_c = [c for _, cs in contracts_by_stage for c in cs]
        print(
            json.dumps(
                {
                    "label": LABEL,
                    "study_scope": STUDY_SCOPE,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "registration": REGISTRATION,
                    "phase": args.phase,
                    "pinned_sources_ok": True,
                    "n_pinned_sources": len(sources_record),
                    "pinned_drivers_ok": True,
                    "pinned_drivers": pinned_drivers,
                    "n_arms": len(all_c),
                    "arms": [c["arm_id"] for c in all_c],
                    "spec_sha256_by_arm": {c["arm_id"]: c["spec_sha256"] for c in all_c},
                    "mpm_steps": 0,
                },
                indent=2,
            )
        )
        return 0

    t0 = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=True)
    print(f"[VERIFY] 7 pinned sources + 2 pinned drivers OK | phase={args.phase} | workers={args.workers}", flush=True)
    xc = run_crosscheck_100(eng, args.out)

    results: dict[str, dict[str, Any]] = {}
    for st_name, contracts in contracts_by_stage:
        st_workers = min(int(args.workers), len(contracts))
        print(f"[STAGE {st_name}] Launching {len(contracts)} arms with max_workers={st_workers}", flush=True)
        work_items = [(c, str(args.out)) for c in contracts]
        with concurrent.futures.ProcessPoolExecutor(max_workers=st_workers) as ex:
            for name, rec in ex.map(_worker_entry, work_items):
                results[name] = rec
        # Publish verified phase summary immediately so short Stage 1 (K02 g16) is safely persisted before Stage 2!
        _write_or_reuse_summary(
            args.out / f"stepA2c_{st_name}_summary.json",
            {c["arm_id"]: results[c["arm_id"]] for c in contracts},
            phase=st_name,
            xc=xc,
            pinned_drivers=pinned_drivers,
            sources_record=sources_record,
            wall_s=time.monotonic() - t0,
        )

    final_summary = _write_or_reuse_summary(
        args.out / "stepA2c_summary.json",
        results,
        phase=args.phase,
        xc=xc,
        pinned_drivers=pinned_drivers,
        sources_record=sources_record,
        wall_s=time.monotonic() - t0,
    )
    print(
        f"[STEP A-2C DONE] file_complete={final_summary['n_file_complete']}/{final_summary['n_arms']} "
        f"target_reached={final_summary['n_target_reached']}/{final_summary['n_arms']} "
        f"wall={final_summary['wall_s']}s",
        flush=True,
    )
    return 0 if final_summary["n_file_complete"] == len(results) else 1


if __name__ == "__main__":
    sys.exit(main())
