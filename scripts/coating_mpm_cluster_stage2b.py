#!/usr/bin/env python3
"""2D Coating MPM Stage 2B: 7-SE Cluster Friction (0.0, 0.25, 0.5) x 3-Seed Confirmatory Pack.

Scope: DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False).
Uses the 7 byte-pinned repo sources via coating_mpm_cluster_pilot without modifying any pinned source.
Adds 32 new arms (s101 @ mu={0.0,0.25} + s202,s303 @ mu={0.0,0.25,0.5}) to complete a balanced
36-arm (3-seed x 3-friction x 2-model x 2-mode) confirmatory matrix alongside Stage 2 (s101 @ mu=0.5).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
import hashlib
import json
import math
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path
from typing import Any

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_impact_pilot as pilot  # noqa: E402
from coating_mpm_cluster_pilot import driver  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY"
REGISTRATION = "coating_mpm_cluster_stage2b_20261203"
_VALID_ARM_STATUSES = ("COMPLETE", "DOMAIN_EXIT_RELEASE", "DOMAIN_EXIT_SHEAR", "DOMAIN_EXIT_PINCH")
_NPZ_REQUIRED_KEYS = ("se_x", "se_ids", "se_vol", "se_centers0", "am_x", "am_r")


def _expected_arm_contract(
    *,
    contact: str,
    pinch_frac: float,
    shear_over_d: float,
    mu: float,
    seed: int,
    cells: int,
    x_shift_cells: int,
    engine: Any = None,
    n_steps_override: int | None = None,
) -> dict[str, Any]:
    """Compute exact geometric, parameter, and step-budget invariants for checkpoint verification (R2-C02, 3B-C04)."""
    d_se = 0.06
    r_se = 0.5 * d_se
    r_am = 6.0 * r_se
    grid = round(int(cells) / d_se)
    am_center = np.array([0.50 + float(x_shift_cells) / float(grid), 0.22], dtype=float)
    se_centers = build_7disk_se_cluster_seeded(am_center, r_am, r_se, grid, seed=int(seed))
    x0, _, vol0 = cl.seed_cluster_disks(se_centers, r_se, grid)
    y_crown = am_center[1] + r_am
    y_top0 = float(np.max(se_centers[:, 1])) + r_se
    h_clust0 = y_top0 - y_crown
    y_blade0 = y_top0 + 0.5 / float(grid)
    u_pinch = float(pinch_frac) * h_clust0 + 0.8 / float(grid)
    u_shear = float(shear_over_d) * d_se
    u_rel = 0.35 * h_clust0
    dt_expected: float | None = None
    v_blade: float | None = None
    planned_steps: int | None = None
    n_pinch: int | None = None
    n_shear: int | None = None
    n_rel: int | None = None
    pinch_travel_actual: float | None = None
    shear_travel_actual: float | None = None
    if engine is not None:
        mat = engine.solver.model
        dt_expected = float(engine.u6b.step_size(type("S", (), {"DIAMETER": d_se, "model": mat})(), int(cells)))
        c_s = math.sqrt(mat.MU / mat.RHO)
        v_p = 0.03 * c_s
        v_blade = float(v_p)
        if n_steps_override is None:
            n_pinch = math.ceil(u_pinch / (v_p * dt_expected))
            n_shear = math.ceil(u_shear / (v_p * dt_expected)) if u_shear > 0.0 else 0
            n_rel = math.ceil(u_rel / (v_p * dt_expected))
        else:
            n_pinch = int(n_steps_override)
            n_shear = int(n_steps_override) if u_shear > 0.0 else 0
            n_rel = int(n_steps_override)
        planned_steps = n_pinch + n_shear + n_rel
        pinch_travel_actual = round(n_pinch * v_p * dt_expected, 6)
        shear_travel_actual = round(n_shear * v_p * dt_expected, 6)
    return {
        "contact": contact,
        "pinch_frac": float(pinch_frac),
        "shear_over_d": float(shear_over_d),
        "mu": float(mu),
        "seed": int(seed),
        "cells": int(cells),
        "grid": int(grid),
        "x_shift_cells": int(x_shift_cells),
        "d_se": d_se,
        "r_se": r_se,
        "r_am": r_am,
        "y_blade0": float(y_blade0),
        "n_se_disks": int(len(se_centers)),
        "n_se_points": int(len(x0)),
        "total_se_vol": float(np.sum(vol0)),
        "am_center": am_center,
        "se_centers0": se_centers,
        "dt_expected": dt_expected,
        "v_blade": v_blade,
        "n_pinch": n_pinch,
        "n_shear": n_shear,
        "n_rel": n_rel,
        "planned_steps": planned_steps,
        "pinch_travel_actual": pinch_travel_actual,
        "shear_travel_actual": shear_travel_actual,
        "has_step_override": n_steps_override is not None,
    }


def _strict_json_equal(a: Any, b: Any) -> bool:
    """Strict JSON value & type equality preventing Python bool==int coercion (3C-C01a)."""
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


def _is_finite_real(val: Any) -> bool:
    return (not isinstance(val, bool)) and isinstance(val, (int, float)) and math.isfinite(float(val))


def _verify_trace_phase_schedule(
    trace_path: Path,
    *,
    steps_done: int,
    status: str,
    contract: dict[str, Any] | None,
    domain_exit: dict[str, Any] | None = None,
    prev_res: dict[str, Any] | None = None,
) -> bool:
    """Verify contiguous steps, per-phase schedule, AND actual blade pinch/shear/release travel in trace.csv (3B-C04)."""
    try:
        with trace_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header or any((not isinstance(c, str)) or (not c.strip()) for c in header):
                return False
            # 3F-C01: Require globally unique CSV column names (raw and stripped) so positional & DictReader views cannot diverge!
            if len(set(header)) != len(header) or len({c.strip() for c in header}) != len(header):
                return False
            if header.count("step") != 1 or header.count("phase") != 1:
                return False
            i_step = header.index("step")
            i_phase = header.index("phase")

            has_sched = (
                contract is not None
                and contract.get("n_pinch") is not None
                and contract.get("n_shear") is not None
                and contract.get("n_rel") is not None
                and contract.get("v_blade") is not None
                and contract.get("dt_expected") is not None
            )
            if has_sched and (header.count("y_blade") != 1 or header.count("blade_x_disp_over_D") != 1):
                return False
            i_y = header.index("y_blade") if "y_blade" in header else -1
            i_x = header.index("blade_x_disp_over_D") if "blade_x_disp_over_D" in header else -1

            n_pinch = int(contract["n_pinch"]) if has_sched else 0
            n_shear = int(contract["n_shear"]) if has_sched else 0
            n_rel = int(contract["n_rel"]) if has_sched else 0
            y_blade0 = float(contract["y_blade0"]) if has_sched else 0.0
            step_disp = (float(contract["v_blade"]) * float(contract["dt_expected"])) if has_sched else 0.0
            d_se = float(contract["d_se"]) if has_sched else 1.0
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
                return None

            row_count = 0
            y_init: float | None = None
            x_init: float | None = None
            y_pinch_end: float | None = None
            x_pinch_end: float | None = None
            y_shear_end: float | None = None
            x_shear_end: float | None = None
            y_rel_end: float | None = None
            max_abs_x = 0.0
            n_pinch_seen = 0
            n_shear_seen = 0
            n_rel_seen = 0
            expected_cols = len(header)

            for expected_step, row in enumerate(reader):
                if len(row) != expected_cols:
                    return False
                if int(row[i_step]) != expected_step:
                    return False
                ph = row[i_phase]
                yv: float | None = None
                xv: float | None = None
                if i_y >= 0 and i_x >= 0:
                    yv = float(row[i_y])
                    xv = float(row[i_x])
                    if not (math.isfinite(yv) and math.isfinite(xv)):
                        return False
                    max_abs_x = max(max_abs_x, abs(xv))

                if expected_step == 0:
                    if ph != "INITIAL":
                        return False
                    y_init, x_init = yv, xv
                    if has_sched:
                        assert yv is not None and xv is not None
                        if abs(yv - y_blade0) > traj_tol or abs(xv * d_se) > traj_tol:
                            return False
                elif has_sched:
                    exp_ph = _expected_phase(expected_step)
                    if ph != exp_ph:
                        return False
                    assert yv is not None and xv is not None
                    if ph == "PINCH":
                        n_pinch_seen += 1
                        y_exp = y_blade0 - n_pinch_seen * step_disp
                        x_exp_coord = 0.0
                        y_pinch_end, x_pinch_end = yv, xv
                    elif ph == "SHEAR":
                        n_shear_seen += 1
                        y_exp = y_blade0 - n_pinch * step_disp
                        x_exp_coord = n_shear_seen * step_disp
                        y_shear_end, x_shear_end = yv, xv
                    elif ph == "RELEASE":
                        n_rel_seen += 1
                        y_exp = y_blade0 - n_pinch * step_disp + n_rel_seen * step_disp
                        x_exp_coord = n_shear * step_disp
                        y_rel_end = yv
                    else:
                        return False
                    # 3B-C04 / 3E-C01: Verify BOTH blade axes (x and y in model coordinates) at EVERY recorded step!
                    if abs(yv - y_exp) > traj_tol or abs(xv * d_se - x_exp_coord) > traj_tol:
                        return False
                row_count += 1

            if row_count != steps_done + 1:
                return False
            if has_sched:
                if status != "COMPLETE":
                    exp_exit_phase = _expected_phase(steps_done + 1)
                    if exp_exit_phase is None or status != f"DOMAIN_EXIT_{exp_exit_phase}":
                        return False
                    if isinstance(domain_exit, dict) and domain_exit.get("exit_phase") != exp_exit_phase:
                        return False

                # 3B-C04: Verify raw blade displacements in trace.csv match step kinematics & result.json travels!
                assert contract is not None and y_init is not None and x_init is not None
                step_disp = float(contract["v_blade"]) * float(contract["dt_expected"])
                d_se = float(contract["d_se"])
                if not math.isclose(y_init, float(contract["y_blade0"]), abs_tol=2e-6):
                    return False
                if abs(x_init) > 1e-12:
                    return False

                if n_pinch_seen > 0:
                    assert y_pinch_end is not None
                    pinch_disp_trace = y_init - y_pinch_end
                    if not math.isclose(pinch_disp_trace, n_pinch_seen * step_disp, abs_tol=5e-6):
                        return False
                    if n_pinch_seen == n_pinch and prev_res is not None:
                        if not _is_finite_real(prev_res.get("pinch_travel_actual")):
                            return False
                        if not math.isclose(pinch_disp_trace, float(prev_res["pinch_travel_actual"]), abs_tol=5e-6):
                            return False

                if n_shear == 0:
                    if max_abs_x > 1e-12:
                        return False
                elif n_shear_seen > 0:
                    assert x_shear_end is not None and x_pinch_end is not None
                    shear_disp_trace = (x_shear_end - x_pinch_end) * d_se
                    if not math.isclose(shear_disp_trace, n_shear_seen * step_disp, abs_tol=5e-6):
                        return False
                    if n_shear_seen == n_shear and prev_res is not None:
                        if not _is_finite_real(prev_res.get("shear_travel_actual")):
                            return False
                        if not math.isclose(shear_disp_trace, float(prev_res["shear_travel_actual"]), abs_tol=5e-6):
                            return False

                if n_rel_seen > 0:
                    y_pre_rel = y_shear_end if (n_shear_seen > 0 and y_shear_end is not None) else y_pinch_end
                    assert y_pre_rel is not None and y_rel_end is not None
                    rel_disp_trace = y_rel_end - y_pre_rel
                    if not math.isclose(rel_disp_trace, n_rel_seen * step_disp, abs_tol=5e-6):
                        return False
        return True
    except (OSError, ValueError, TypeError):
        return False


def _verify_final_state_npz(
    npz_path: Path,
    expected_sha: str | None = None,
    *,
    contract: dict[str, Any] | None = None,
    prev_res: dict[str, Any] | None = None,
) -> bool:
    """Verify final_state.npz exists, matches sha256 (if present), and satisfies shape/ID/volume/seed/endpoint/contact contracts (R2-C02)."""
    try:
        if not npz_path.is_file() or npz_path.stat().st_size <= 0:
            return False
        raw = npz_path.read_bytes()
        if expected_sha is not None and hashlib.sha256(raw).hexdigest() != expected_sha:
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

            # Strict array rank, alignment, ID range, and positive volume contracts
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

            if contract is not None:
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

            if prev_res is not None:
                if int(prev_res.get("n_se_disks", -1)) != n_disks or int(prev_res.get("n_se_points", -1)) != n_pts:
                    return False
                # R2-C02: ALL five endpoint shape/contact fields are MANDATORY (never optional!) and verified vs se_x
                d_se = contract["d_se"] if contract is not None else 0.06
                grid_eff = int(contract["grid"]) if contract is not None else int(prev_res.get("grid", 200))
                ar_npz, dmin_npz = _grain_minor_and_ar(se_x, se_ids, se_vol, n_disks, d_se)
                if not _is_finite_real(prev_res.get("mean_grain_ar_final")) or not math.isclose(
                    ar_npz, float(prev_res["mean_grain_ar_final"]), rel_tol=1e-6, abs_tol=1e-6
                ):
                    return False
                if not _is_finite_real(prev_res.get("mean_d_minor_final")) or abs(
                    round(dmin_npz, 6) - float(prev_res["mean_d_minor_final"])
                ) > 2e-6:
                    return False
                cl_ar_npz = float(pilot.compute_shape_metrics(se_x, se_vol, d_se)["aspect_ratio"])
                if not _is_finite_real(prev_res.get("cluster_ar_final")) or not math.isclose(
                    cl_ar_npz, float(prev_res["cluster_ar_final"]), rel_tol=1e-6, abs_tol=1e-6
                ):
                    return False
                raw_nt = prev_res.get("n_se_touch_final")
                if isinstance(raw_nt, bool) or not isinstance(raw_nt, int):
                    return False
                cutoff = float(am_r[0]) + 1.5 / float(grid_eff)
                n_touch_npz = 0
                for b in range(n_disks):
                    xb = se_x[se_ids == b]
                    d_b = np.sqrt((xb[:, 0] - float(am_x[0])) ** 2 + (xb[:, 1] - float(am_x[1])) ** 2)
                    if np.any(d_b <= cutoff):
                        n_touch_npz += 1
                if n_touch_npz != raw_nt:
                    return False
                cov_deg_npz, _ = pilot.compute_conformal_arc_deg(se_x, am_x, float(am_r[0]), grid_eff)
                if not _is_finite_real(prev_res.get("theta_cov_final_deg")) or not math.isclose(
                    cov_deg_npz, float(prev_res["theta_cov_final_deg"]), rel_tol=1e-6, abs_tol=1e-5
                ):
                    return False

                # R2-C02: For DOMAIN_EXIT_* arms, verify se_x actually violates pinned stencil support & matches recorded bounds!
                if str(prev_res.get("status", "")).startswith("DOMAIN_EXIT_"):
                    base = np.floor(se_x * float(grid_eff) - 0.5).astype(int)
                    left_grid = bool(np.any(base < 0) or np.any(base + 2 > grid_eff))
                    if not left_grid:
                        return False
                    de = prev_res.get("domain_exit")
                    if not isinstance(de, dict):
                        return False
                    xb_rec = de.get("x_bounds")
                    yb_rec = de.get("y_bounds")
                    if not (
                        isinstance(xb_rec, list) and len(xb_rec) == 2 and all(_is_finite_real(v) for v in xb_rec)
                        and isinstance(yb_rec, list) and len(yb_rec) == 2 and all(_is_finite_real(v) for v in yb_rec)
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
    contract: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Return verified cached arm result dict iff trace, result, receipt, per-phase schedule, parameter contract, and final_state.npz all pass."""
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
        rcpt_arm = prev_rcpt.get("arm_id")
        status = prev_res.get("status")
        if not (
            prev_res.get("arm_id") == arm_id
            and (rcpt_arm is None or rcpt_arm == arm_id)
            and prev_res.get("label") == LABEL
            and prev_res.get("physics_result") is False
            and prev_res.get("stage3_go") is False
            and prev_res.get("three_dimensional_go") is False
            and prev_res.get("registration") == REGISTRATION
            and prev_res.get("trace_sha256") == actual_trace_sha
            and prev_rcpt.get("trace_sha256") == actual_trace_sha
            and prev_rcpt.get("result_sha256") == actual_res_sha
            and status in _VALID_ARM_STATUSES
        ):
            return None

        # 3B-C04: Verify requested reproduction parameters, per-phase travels, & exact trace phase schedule
        steps_done = prev_res.get("steps_done")
        if not isinstance(steps_done, int) or isinstance(steps_done, bool) or steps_done <= 0:
            return None
        if "rows" in prev_rcpt and prev_rcpt.get("rows") != steps_done + 1:
            return None
        if contract is not None:
            if (
                prev_res.get("contact") != contract["contact"]
                or prev_res.get("seed") != contract["seed"]
                or prev_res.get("cells") != contract["cells"]
                or prev_res.get("grid") != contract["grid"]
                or not math.isclose(float(prev_res.get("mu", -1.0)), contract["mu"], abs_tol=1e-12)
                or not math.isclose(float(prev_res.get("pinch_frac", -1.0)), contract["pinch_frac"], abs_tol=1e-12)
                or not math.isclose(float(prev_res.get("shear_over_d", -1.0)), contract["shear_over_d"], abs_tol=1e-12)
            ):
                return None
            if contract["dt_expected"] is not None and not math.isclose(
                float(prev_res.get("dt", -1.0)), contract["dt_expected"], rel_tol=1e-9, abs_tol=1e-12
            ):
                return None
            if contract["pinch_travel_actual"] is not None:
                if not _is_finite_real(prev_res.get("pinch_travel_actual")) or not math.isclose(
                    float(prev_res["pinch_travel_actual"]), contract["pinch_travel_actual"], abs_tol=2e-6
                ):
                    return None
            if contract["shear_travel_actual"] is not None:
                if not _is_finite_real(prev_res.get("shear_travel_actual")) or not math.isclose(
                    float(prev_res["shear_travel_actual"]), contract["shear_travel_actual"], abs_tol=2e-6
                ):
                    return None
            if contract["planned_steps"] is not None:
                if status == "COMPLETE":
                    if steps_done != contract["planned_steps"]:
                        return None
                else:
                    de = prev_res.get("domain_exit")
                    if not (
                        0 < steps_done < contract["planned_steps"]
                        and isinstance(de, dict)
                        and de.get("exit_step") == steps_done + 1
                    ):
                        return None

        if not _verify_trace_phase_schedule(
            trace_path,
            steps_done=steps_done,
            status=status,
            contract=contract,
            domain_exit=prev_res.get("domain_exit"),
            prev_res=prev_res,
        ):
            return None

        if not _verify_final_state_npz(
            npz_path, prev_rcpt.get("final_state_sha256"), contract=contract, prev_res=prev_res
        ):
            return None
        return prev_res
    except (OSError, ValueError, KeyError, TypeError):
        return None


def _recover_interrupted_publish(
    out: Path,
    arm_id: str,
    *,
    contract: dict[str, Any] | None = None,
) -> None:
    """Recover from a crash before OR between publish renames and clean up orphan .staging/.stale dirs (3B-C03, 3C-C03a)."""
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
                _publish_staged_dir(cand, out)
                break
    for orphan in staging_dirs + stale_dirs:
        if orphan.exists():
            shutil.rmtree(orphan, ignore_errors=True)


def _atomic_write_json(path: Path, payload: dict[str, Any]) -> None:
    """Write JSON to a sibling temporary file, fsync, and atomically replace target path (R2-C01)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.parent / f".{path.name}.tmp.{os.getpid()}.{time.time_ns()}"
    data = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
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
    """Publish a verified staging directory to dst_dir via two-rename swap with rollback and restart recovery (3B-C03)."""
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
    volatile_keys: tuple[str, ...] = (),
) -> bool:
    """Strict type-aware deep equality check of existing summary JSON against reconstructed summary (R2-C01, 3C-C01a)."""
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


def build_7disk_se_cluster_seeded(
    am_center: np.ndarray,
    r_am: float,
    r_se: float,
    grid: int,
    seed: int = 101,
) -> np.ndarray:
    """Deterministic strictly non-overlapping 7-disk SE cluster for seed in {101, 202, 303}.

    seed == 101 matches Stage 2 baseline bit-for-bit.
    Other seeds apply a small crown-angle offset (breaking exact mirror symmetry) and bounded
    packing jitter with iterative non-overlap projection so initial Z0 == 0 strictly.
    """
    base = cl.build_7disk_se_cluster(am_center, r_am, r_se, grid)
    if int(seed) == 101:
        return base

    rng = np.random.default_rng(int(seed))
    # 1) Small rigid rotation around AM center (3.0 to 5.0 deg, alternating sign by seed parity)
    deg = float(rng.uniform(3.0, 5.0)) * (1.0 if int(seed) % 2 == 0 else -1.0)
    ang = math.radians(deg)
    ca, sa = math.cos(ang), math.sin(ang)
    rot = np.array([[ca, -sa], [sa, ca]], dtype=float)
    centers = am_center[None, :] + (base - am_center[None, :]) @ rot.T

    # 2) Bounded per-disk packing jitter (+-0.08 * r_se)
    jitter = rng.uniform(-0.08 * r_se, 0.08 * r_se, size=centers.shape)
    centers = centers + jitter

    # 3) Strict non-overlap projection (AM clearance + disk-disk clearance)
    min_am = r_am + r_se + 0.55 / float(grid)
    min_dd = 2.0 * r_se + 0.0022
    for _ in range(120):
        changed = False
        # Push clear of AM circle
        for i in range(len(centers)):
            dv = centers[i] - am_center
            dist = float(np.linalg.norm(dv))
            if dist < min_am:
                n = dv / max(dist, 1e-12)
                centers[i] = am_center + n * (min_am + 1e-4)
                changed = True
        # Push overlapping disk pairs apart symmetrically
        for i in range(len(centers)):
            for j in range(i + 1, len(centers)):
                dv = centers[j] - centers[i]
                dist = float(np.linalg.norm(dv))
                if dist < min_dd:
                    n = dv / max(dist, 1e-12)
                    push = 0.5 * (min_dd - dist + 1e-4) * n
                    centers[i] -= push
                    centers[j] += push
                    changed = True
        if not changed:
            break

    # Final strict verification (zero overlap, inside simulation box)
    for i in range(len(centers)):
        d_am = float(np.linalg.norm(centers[i] - am_center))
        if d_am < r_am + r_se + 0.50 / float(grid):
            raise ValueError(f"seed={seed} disk {i} too close to AM: {d_am}")
        if not (0.12 <= centers[i, 0] <= 0.88 and 0.20 <= centers[i, 1] <= 0.88):
            raise ValueError(f"seed={seed} disk {i} out of bounds: {centers[i]}")
        for j in range(i + 1, len(centers)):
            d_ij = float(np.linalg.norm(centers[i] - centers[j]))
            if d_ij < 2.0 * r_se + 0.0018:
                raise ValueError(f"seed={seed} disks {i},{j} too close: {d_ij}")
    return centers


def _grain_minor_and_ar(x: np.ndarray, se_ids: np.ndarray, volume: np.ndarray, n_disks: int, d_se: float) -> tuple[float, float]:
    """Compute mean grain PCA aspect ratio and mean equivalent minor axis d_minor across all SE disks."""
    ars: list[float] = []
    d_minors: list[float] = []
    for b in range(n_disks):
        m = se_ids == b
        xb = x[m]
        vb = volume[m]
        sh = pilot.compute_shape_metrics(xb, vb, d_se)
        ars.append(float(sh["aspect_ratio"]))
        # Equivalent ellipse minor diameter from mass-weighted covariance eigenvalues: d_minor = 4 * sqrt(lambda_min)
        w = vb / np.sum(vb)
        mu = np.sum(xb * w[:, None], axis=0)
        dx = xb - mu[None, :]
        cov = (dx * w[:, None]).T @ dx
        evals = np.linalg.eigvalsh(cov)
        d_minors.append(float(4.0 * math.sqrt(max(float(evals[0]), 0.0))))
    return float(np.mean(ars)), float(np.mean(d_minors))


def build_stage2b_specs(out_root: Path) -> list[dict[str, Any]]:
    """Build 32 preregistered Stage 2B arms (SHEAR scheduled first for load balance)."""
    specs: list[dict[str, Any]] = []
    grid_plan = [
        (101, (0.0, 0.25)),
        (202, (0.0, 0.25, 0.5)),
        (303, (0.0, 0.25, 0.5)),
    ]
    # Schedule SHEAR (longer, ~10m) before NORM (~6.5m) for better parallel finish balance
    for mode, shear_d in (("SHEAR", 1.20), ("NORM", 0.00)):
        for seed, mus in grid_plan:
            for mu in mus:
                mu_tag = f"{int(round(mu * 100)):02d}"
                for contact in ("F", "S"):
                    arm_id = f"CLUST7_{contact}_{mode}_MU{mu_tag}_S{seed}"
                    specs.append(
                        {
                            "arm_id": arm_id,
                            "contact": contact,
                            "mode": mode,
                            "pinch_frac": 0.40,
                            "shear_over_d": shear_d,
                            "mu": float(mu),
                            "seed": int(seed),
                            "cells": 12,
                            "out_root": str(out_root),
                        }
                    )
    assert len(specs) == 32
    return specs


def run_cluster_arm_seeded(
    engine: Any,
    arm_id: str,
    *,
    contact: str = "F",
    pinch_frac: float = 0.40,
    shear_over_d: float = 1.20,
    mu: float = 0.5,
    seed: int = 101,
    cells: int = 12,
    out: Path | None = None,
    n_steps_override: int | None = None,
    x_shift_cells: int = 0,
) -> dict[str, Any]:
    driver.require(contact in ("S", "F"), f"unknown contact {contact}")
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    contract = _expected_arm_contract(
        contact=contact,
        pinch_frac=pinch_frac,
        shear_over_d=shear_over_d,
        mu=mu,
        seed=seed,
        cells=cells,
        x_shift_cells=x_shift_cells,
        engine=engine,
        n_steps_override=n_steps_override,
    )
    _recover_interrupted_publish(out, arm_id, contract=contract)
    if n_steps_override is None:
        verified = _try_load_verified_arm(out, arm_id, contract=contract)
        if verified is not None:
            print(f"[SKIP-CKPT] {arm_id}", flush=True)
            return verified

    stage_dir = out.parent / f".{out.name}.staging.{os.getpid()}.{time.time_ns()}"
    stage_dir.mkdir(parents=True, exist_ok=False)
    try:
        t0 = time.monotonic()
        mat = engine.solver.model  # byte-pinned 3a J2 plastic SE (E=1, nu=0.45, sigma_y=0.04)
        d_se = 0.06
        r_se = 0.5 * d_se
        r_am = 6.0 * r_se  # 0.18 (6:1 curved AM)
        grid = round(cells / d_se)  # 200 at 12 cells/D_SE
        dt = engine.u6b.step_size(type("S", (), {"DIAMETER": d_se, "model": mat})(), cells)
        c_s = math.sqrt(mat.MU / mat.RHO)
        sigma_y = 0.04 * mat.E

        am_center = np.array([0.50 + float(x_shift_cells) / float(grid), 0.22], dtype=float)
        am = pilot.RigidDisk(
            x=am_center.copy(), v=np.zeros(2, dtype=float), theta=0.0, omega=0.0,
            radius=r_am, mass=math.inf, inertia=math.inf,
        )
        se_centers = build_7disk_se_cluster_seeded(am_center, r_am, r_se, grid, seed=seed)
        single_field = contact == "S"
        floor = engine.fresh(driver.FLOOR_PATH, f"cl2b_floor_{arm_id}_{id(out)}")
        x, se_ids, volume = cl.seed_cluster_disks(se_centers, r_se, grid)
        v = np.zeros_like(x)
        affine = np.zeros((len(x), 2, 2), dtype=float)
        elastic = np.broadcast_to(np.eye(2), affine.shape).copy()
        fields = np.zeros_like(se_ids) if single_field else se_ids.copy()
        boundary = cl.build_cluster_boundary(floor, x, se_ids, se_centers, r_se, single_field)
        projector = None
        if not single_field:
            kernel = engine.fresh(driver.KERNEL_PATH, f"cl2b_kern_{arm_id}_{id(out)}")
            projector = engine.gap.GapProjector(kernel)

        y_crown = am_center[1] + r_am  # 0.40
        y_top0 = float(np.max(se_centers[:, 1])) + r_se
        h_clust0 = y_top0 - y_crown
        y_blade0 = y_top0 + 0.5 / float(grid)

        v_pinch = 0.03 * c_s
        v_shear = 0.03 * c_s
        u_pinch = float(pinch_frac) * h_clust0 + 0.8 / float(grid)
        u_shear = float(shear_over_d) * d_se
        u_rel = 0.35 * h_clust0

        if n_steps_override is None:
            n_pinch = math.ceil(u_pinch / (v_pinch * dt))
            n_shear = math.ceil(u_shear / (v_shear * dt)) if u_shear > 0.0 else 0
            n_rel = math.ceil(u_rel / (v_pinch * dt))
        else:
            n_pinch = int(n_steps_override)
            n_shear = int(n_steps_override) if u_shear > 0.0 else 0
            n_rel = int(n_steps_override)

        def diag_metrics() -> tuple[float, float, float, int]:
            sh_all = pilot.compute_shape_metrics(x, volume, d_se)
            g_ars = []
            n_touch = 0
            cutoff = r_am + 1.5 / float(grid)
            for b in range(len(se_centers)):
                m = se_ids == b
                xb = x[m]
                g_ars.append(pilot.compute_shape_metrics(xb, volume[m], d_se)["aspect_ratio"])
                d_b = np.sqrt((xb[:, 0] - am.x[0]) ** 2 + (xb[:, 1] - am.x[1]) ** 2)
                if np.any(d_b <= cutoff):
                    n_touch += 1
            cov_deg, _ = pilot.compute_conformal_arc_deg(x, am.x, am.radius, grid)
            return float(sh_all["aspect_ratio"]), float(np.mean(g_ars)), float(cov_deg), int(n_touch)

        cl_ar0, gr_ar0, cov0, nt0 = diag_metrics()
        _, d_minor0 = _grain_minor_and_ar(x, se_ids, volume, len(se_centers), d_se)
        y_blade = y_blade0
        x_blade_disp = 0.0
        peak_p_blade = 0.0
        max_load_step = 0
        theta_at_max_load = cov0
        min_blade_n = math.inf
        min_am_n = math.inf
        peak_cov = cov0
        max_arc_step = 0
        steps_done = 0
        nonfinite_count = 0
        nn = (grid + 1) ** 2

        phases = [("PINCH", n_pinch, 0.0, -v_pinch)]
        if n_shear > 0:
            phases.append(("SHEAR", n_shear, v_shear, 0.0))
        phases.append(("RELEASE", n_rel, 0.0, v_pinch))

        arm_status = "COMPLETE"
        domain_exit_info: dict[str, Any] | None = None

        stage_trace = stage_dir / "trace.csv"
        with stage_trace.open("w", encoding="ascii", newline="") as f:
            w = csv.writer(f)
            w.writerow(cl.CLUSTER_COLS)
            w.writerow([0, 0.0, "INITIAL", y_blade, 0.0, 0.0, 0.0, 0.0, cl_ar0, gr_ar0, cov0, nt0, 0.0])

            exited = False
            for phase, n_ph, vxb, vyb in phases:
                if exited:
                    break
                for _ in range(n_ph):
                    try:
                        nodes, weights, gradient, offset = mat.stencil(x, grid)
                    except ValueError as exc:
                        if "left supported grid" in str(exc):
                            arm_status = f"DOMAIN_EXIT_{phase}"
                            domain_exit_info = dict(
                                exit_phase=phase,
                                exit_step=steps_done + 1,
                                exit_reason=str(exc),
                                x_bounds=[round(float(x[:, 0].min()), 6), round(float(x[:, 0].max()), 6)],
                                y_bounds=[round(float(x[:, 1].min()), 6), round(float(x[:, 1].max()), 6)],
                            )
                            exited = True
                            break
                        raise

                    steps_done += 1
                    y_blade += vyb * dt
                    x_blade_disp += vxb * dt

                    key, slots = np.unique((fields[:, None] * nn + nodes).ravel(), return_inverse=True)
                    slots = slots.reshape(weights.shape)
                    wm = volume[:, None] * weights
                    transfer = volume[:, None, None] * (affine - dt * 4.0 * grid * grid * mat.stress(elastic))
                    momentum = wm[:, :, None] * v[:, None, :] + weights[:, :, None] * np.einsum("pij,pqj->pqi", transfer, offset)
                    flat = slots.ravel()

                    mass = np.bincount(flat, weights=wm.ravel(), minlength=len(key))
                    mom = np.column_stack([np.bincount(flat, weights=momentum[:, :, d].ravel(), minlength=len(key)) for d in range(2)])
                    grad = np.column_stack([np.bincount(flat, weights=(-volume[:, None] * gradient[:, :, d]).ravel(), minlength=len(key)) for d in range(2)])
                    gv = np.divide(mom, mass[:, None], out=np.zeros_like(mom), where=mass[:, None] > 0.0)
                    node = key % nn
                    xy = np.column_stack(np.divmod(node, grid + 1)) / float(grid)

                    wall = boundary.bind(x, weights, offset, slots, grid, 0.05, dt)

                    if projector is not None:
                        cnt = np.bincount(se_ids, minlength=len(se_centers))
                        cur_c = np.column_stack([np.bincount(se_ids, weights=x[:, d], minlength=len(se_centers)) / cnt for d in range(2)])
                        projector.project(boundary, dt, key // nn, node, mass, grad, gv, cur_c, mu)

                    st1 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=6)
                    j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, y_blade, vxb, vyb, dt, grid, mu=mu)
                    st2 = pilot.project_disk_se_contact(xy, mass, gv, am, dt, grid, mu=mu, bilateral=False, n_sweeps=6)

                    vel_s = gv[slots]
                    v = np.einsum("pq,pqi->pi", weights, vel_s)
                    affine = 4.0 * grid * grid * np.einsum("pq,pqi,pqj->pij", weights, vel_s, offset)
                    x = x + dt * v
                    elastic = mat.plastic_project((np.eye(2) + dt * affine) @ elastic)
                    wall.transport(gv)

                    if not np.isfinite(x).all():
                        raise ArithmeticError(f"nonfinite SE state in {arm_id} step {steps_done}")

                    p_bn = (j_bn / dt) / (sigma_y * d_se * 3.0)
                    p_bt = (j_bt / dt) / (sigma_y * d_se * 3.0)
                    f_amn = ((st1["jn_sum"] + st2["jn_sum"]) / dt) / (sigma_y * d_se * 3.0)
                    min_blade_n = min(min_blade_n, p_bn)
                    min_am_n = min(min_am_n, f_amn)

                    cl_ar, gr_ar, cov_d, nt = diag_metrics()
                    if p_bn > peak_p_blade:
                        peak_p_blade = p_bn
                        max_load_step = steps_done
                        theta_at_max_load = cov_d
                    if cov_d > peak_cov:
                        peak_cov = cov_d
                        max_arc_step = steps_done
                    ke_se = 0.5 * float(volume @ np.einsum("pi,pi->p", v, v))
                    row_vals = [y_blade, x_blade_disp / d_se, p_bn, p_bt, f_amn, cl_ar, gr_ar, cov_d, ke_se]
                    if not all(math.isfinite(val) for val in row_vals):
                        nonfinite_count += 1
                    w.writerow([steps_done, steps_done * dt, phase, y_blade, x_blade_disp / d_se,
                                p_bn, p_bt, f_amn, cl_ar, gr_ar, cov_d, nt, ke_se])

        trace_raw = stage_trace.read_bytes()
        cl_ar_end, gr_ar_end, cov_end, nt_end = diag_metrics()
        _, d_minor_end = _grain_minor_and_ar(x, se_ids, volume, len(se_centers), d_se)
        flat_vs_init_pct = 100.0 * (1.0 - d_minor_end / max(d_minor0, 1e-12))
        flat_vs_nom_pct = 100.0 * (1.0 - d_minor_end / d_se)

        res = dict(
            label=LABEL,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            registration=REGISTRATION,
            arm_id=arm_id,
            contact=contact,
            seed=int(seed),
            status=arm_status,
            domain_exit=domain_exit_info,
            n_se_disks=len(se_centers),
            n_se_points=len(x),
            r_am_over_r_se=6.0,
            pinch_frac=float(pinch_frac),
            pinch_travel_actual=round(n_pinch * v_pinch * dt, 6),
            shear_over_d=float(shear_over_d),
            shear_travel_actual=round(n_shear * v_shear * dt, 6),
            mu=float(mu),
            cells=int(cells),
            grid=grid,
            dt=dt,
            steps_done=steps_done,
            dup_steps=0,
            nonfinite_count=nonfinite_count,
            force_norm_denom="sigma_y * 3 * D_SE",
            elapsed_s=round(time.monotonic() - t0, 3),
            cluster_ar_initial=cl_ar0,
            cluster_ar_final=cl_ar_end,
            mean_grain_ar_initial=gr_ar0,
            mean_grain_ar_final=gr_ar_end,
            mean_d_minor_initial=round(d_minor0, 6),
            mean_d_minor_final=round(d_minor_end, 6),
            flat_pct_vs_init_discrete=round(flat_vs_init_pct, 3),
            flat_pct_vs_nominal_d_se=round(flat_vs_nom_pct, 3),
            max_load_step=max_load_step,
            max_arc_step=max_arc_step,
            theta_cov_at_max_load_deg=theta_at_max_load,
            theta_cov_whole_trace_max_deg=peak_cov,
            theta_cov_peak_deg=peak_cov,
            theta_cov_final_deg=cov_end,
            n_se_touch_final=nt_end,
            peak_p_blade_over_sy=peak_p_blade,
            min_blade_n_over_sy=0.0 if math.isinf(min_blade_n) else min_blade_n,
            min_am_n_over_sy=0.0 if math.isinf(min_am_n) else min_am_n,
            sources=engine.source_record(),
            trace_sha256=driver.sha(trace_raw),
            timestamp_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        )
        stage_npz = stage_dir / "final_state.npz"
        stage_res = stage_dir / "result.json"
        stage_rcpt = stage_dir / "receipt.json"
        np.savez_compressed(
            stage_npz,
            se_x=x, se_ids=se_ids, se_vol=volume, se_centers0=se_centers, am_x=am.x, am_r=np.array([am.radius]),
        )
        driver.write_json(stage_res, res)
        driver.write_json(
            stage_rcpt,
            dict(
                arm_id=arm_id,
                label=LABEL,
                registration=REGISTRATION,
                trace_sha256=res["trace_sha256"],
                result_sha256=driver.sha(stage_res.read_bytes()),
                final_state_sha256=driver.sha(stage_npz.read_bytes()),
                rows=steps_done + 1,
                dup_steps=0,
                nonfinite_count=nonfinite_count,
            ),
        )
        if _try_load_verified_arm(stage_dir, arm_id, contract=contract) is None:
            raise RuntimeError(f"staged output failed self-verification for {arm_id}")
        _publish_staged_dir(stage_dir, out)
        return res
    except Exception:
        shutil.rmtree(stage_dir, ignore_errors=True)
        raise


def _run_one(spec: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    eng = cl.load_engine(REPO)
    arm_id = spec["arm_id"]
    r = run_cluster_arm_seeded(
        eng,
        arm_id,
        contact=spec["contact"],
        pinch_frac=spec["pinch_frac"],
        shear_over_d=spec["shear_over_d"],
        mu=spec["mu"],
        seed=spec["seed"],
        cells=spec["cells"],
        out=Path(spec["out_root"]) / arm_id,
    )
    print(
        f"[DONE] {arm_id} [{r['status']}]: cov@Pmax={r['theta_cov_at_max_load_deg']:.1f} "
        f"cov_end={r['theta_cov_final_deg']:.1f} touch={r['n_se_touch_final']}/7 "
        f"p_pk={r['peak_p_blade_over_sy']:.3f} gr_AR={r['mean_grain_ar_final']:.3f} "
        f"flat={r['flat_pct_vs_init_discrete']:.2f}% nf={r['nonfinite_count']} "
        f"wall={r['elapsed_s']:.1f}s",
        flush=True,
    )
    return arm_id, r


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="2D Coating MPM Stage 2B: 7-SE Cluster Friction x 3-Seed Pack (32 arms).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("CHECK_ONLY", help="Verify 7 pinned sources and all 3 seeded cluster geometries (0 MPM steps).")
    ra = sub.add_parser("RUN_ALL", help="Run all 32 preregistered Stage 2B arms in parallel.")
    ra.add_argument("--out", required=True, type=Path)
    ra.add_argument("--workers", type=int, default=6)
    rw = sub.add_parser("RUN_S303_WIDE", help="Rerun CLUST7_S_SHEAR_MU00_S303 with integer-cell x-shift for full 13,060-step RELEASE completion")
    rw.add_argument("--out", required=True, type=Path)
    rw.add_argument("--x-shift-cells", type=int, default=-30)
    args = ap.parse_args(argv)

    eng = cl.load_engine(REPO)
    if args.cmd == "CHECK_ONLY":
        am_c = np.array([0.50, 0.22])
        seed_info = {}
        for sd in (101, 202, 303):
            c7 = build_7disk_se_cluster_seeded(am_c, 0.18, 0.03, 200, seed=sd)
            seed_info[f"s{sd}"] = {
                "n_disks": len(c7),
                "x_span": [round(float(c7[:, 0].min()), 5), round(float(c7[:, 0].max()), 5)],
                "y_span": [round(float(c7[:, 1].min()), 5), round(float(c7[:, 1].max()), 5)],
            }
        print(
            json.dumps(
                dict(
                    label=LABEL,
                    registration=REGISTRATION,
                    pinned_sources_ok=True,
                    n_pinned_sources=len(eng.source_record()),
                    n_arms_planned=len(build_stage2b_specs(Path("."))),
                    seeds=seed_info,
                    mpm_steps=0,
                ),
                indent=2,
            )
        )
        return 0

    if args.cmd == "RUN_ALL":
        t0 = time.monotonic()
        args.out.mkdir(parents=True, exist_ok=True)
        specs = build_stage2b_specs(args.out)
        results: dict[str, dict[str, Any]] = {}
        with concurrent.futures.ProcessPoolExecutor(max_workers=int(args.workers)) as ex:
            for arm_id, r in ex.map(_run_one, specs):
                results[arm_id] = r
        qc = {
            "n_arms": len(results),
            "n_complete": sum(1 for r in results.values() if r.get("status") == "COMPLETE"),
            "n_domain_exit": sum(1 for r in results.values() if str(r.get("status", "")).startswith("DOMAIN_EXIT")),
            "domain_exit_arms": [k for k, r in results.items() if str(r.get("status", "")).startswith("DOMAIN_EXIT")],
            "total_dup_steps": sum(int(r.get("dup_steps", 0)) for r in results.values()),
            "total_nonfinite": sum(int(r.get("nonfinite_count", 0)) for r in results.values()),
            "min_blade_n_over_sy": min(float(r.get("min_blade_n_over_sy", 0.0)) for r in results.values()),
            "min_am_n_over_sy": min(float(r.get("min_am_n_over_sy", 0.0)) for r in results.values()),
        }
        summary = dict(
            label=LABEL,
            physics_result=False,
            stage3_go=False,
            three_dimensional_go=False,
            registration=REGISTRATION,
            n_arms=len(results),
            wall_s=round(time.monotonic() - t0, 2),
            qc=qc,
            arms=results,
        )
        summary_path = args.out / "stage2b_summary.json"
        if _summary_matches_expected(summary_path, summary, volatile_keys=("wall_s",)):
            print(f"[REUSE-SUMMARY] {summary_path.name} already verified for {len(results)}/32 arms", flush=True)
        else:
            _atomic_write_json(summary_path, summary)
        print(f"[ALL STAGE 2B COMPLETE] {len(results)}/32 arms in {summary['wall_s']}s | QC={qc}", flush=True)
        return 0

    if args.cmd == "RUN_S303_WIDE":
        args.out.mkdir(parents=True, exist_ok=True)
        arm_id = f"CLUST7_S_SHEAR_MU00_S303_XSHIFT{int(args.x_shift_cells)}"
        r = run_cluster_arm_seeded(
            eng,
            arm_id,
            contact="S",
            pinch_frac=0.40,
            shear_over_d=1.20,
            mu=0.0,
            seed=303,
            cells=12,
            out=args.out / arm_id,
            x_shift_cells=int(args.x_shift_cells),
        )
        summary_r = dict(r, x_shift_cells=int(args.x_shift_cells))
        summary_path = args.out / f"{arm_id}_summary.json"
        if _summary_matches_expected(summary_path, summary_r, volatile_keys=()):
            print(f"[REUSE-SUMMARY] {summary_path.name} already verified", flush=True)
        else:
            _atomic_write_json(summary_path, summary_r)
        print(f"[S303 WIDE DONE] {arm_id}: status={r['status']} steps={r['steps_done']} p_pk={r['peak_p_blade_over_sy']:.6f}", flush=True)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
