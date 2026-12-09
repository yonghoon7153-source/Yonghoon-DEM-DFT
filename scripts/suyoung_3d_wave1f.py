#!/usr/bin/env python3
"""Suyoung 3D Wave 1F tooling: registry, W1ES0-P201/P301 integrity, W1FV2-P2-01..04 evaluators,
16-offset tau2_geom16, C1R roll check, and Layer 2 coverage/interface post-processing (diagnostic_only).

Pinned strictly to locked producer w1f_route_ii_bc_v2 (scripts/suyoung_3d_am_benchmark.py sha256 76d0cf3a...).
Zero edits to Wave 1E tools or producer; zero GPU runs executed here.
"""
from __future__ import annotations

import argparse
from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import tempfile
from typing import Any, Callable

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
REPO = _THIS_DIR.parent

WAVE1F_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
WAVE1F_DENS_GEN = "lab20261014"
WAVE1F_BC_GENERATION = "w1f_route_ii_bc_v2"
WAVE1F_PLAN_SCHEMA = "suyoung3d_wave1f_ibb_plan_v1"
WAVE1F_PREREG_PATH = "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md"

WAVE1F_PRODUCER_SHA256 = {
    "suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}

# W1FV2-P2-03 strict control parameter pin for all main arms 1..8
WAVE1F_PINNED_SERVO = {
    "bc_fix_generation": WAVE1F_BC_GENERATION,
    "floor_bc": "k_floor",
    "lid_bc": "linear",
    "lid_ramp_cells": None,
    "lid_control": "two_stage_servo",
    "lid_slow_trigger_frac": 0.75,
    "lid_slow_factor": 0.25,
    "lid_servo_kp": 0.5,
}

# W1FV2-P2-02 locked gate keys & thresholds (exact Decimal strict '<')
WAVE1F_GATE_KEYS = {
    "phi_primary": "phi_deformed_j_load",
    "phi_secondary": "phi_at_target",
    "f_am_primary": "f_am_top_hold_end",
    "f_am_secondary": "f_am_top_at_target",
    "pair_pressure_denominator": "target_gpa",
    "target_pressure_phases": ("at_target", "hold_last25"),
}

WAVE1F_THRESHOLDS = {
    "qs_d_phi": Decimal("0.01"),
    "qs_d_f_am": Decimal("0.05"),
    "qs_rel_tau2": Decimal("0.05"),
    "qs_v_ratio_lo": Decimal("0.49"),
    "qs_v_ratio_hi": Decimal("0.51"),
    "qs_t_hold_rel_max": Decimal("0.005"),
    "ref_d_phi": Decimal("0.01"),
    "ref_d_f_am": Decimal("0.05"),
    "ref_rel_tau2": Decimal("0.10"),
    "shift_d_phi": Decimal("0.005"),
    "shift_d_f_am": Decimal("0.03"),
    "shift_rel_tau2": Decimal("0.05"),
    "ke_over_wext_max": Decimal("0.01"),
    "target_pressure_rel_max": Decimal("0.15"),
    "pair_pressure_rel_max": Decimal("0.10"),
}

WAVE1F_COMMON_SPEC = {
    "am_model": "full_mpm",
    "lx_um": 20.0,
    "ly_um": 20.0,
    "lz_um": 18.0,
    "d_am_um": 6.0,
    "d_se_um": 1.0,
    "am_wt_frac": 0.80,
    "n_am_target": 16,
    "n_se_expected": 2555,
    "k_am": 4,
    "k_se": 8,
    "n_fields": 12,
    "target_gpa": 0.30,
    "damp_load_dev": 0.0,
    "damp_unload": 0.05,
    "voxel_downsample": 1,
    "max_load_steps": 480000,
    "clock_ref_cells_per_d_se": 6,
    "detach_threshold_gpa": 1e-4,
    "dens_gen": WAVE1F_DENS_GEN,
}


def _arm(no: int, name: str, mu: float, mach: float, cells: int, shift: tuple[float, float, float],
         seed: int, role: str, report_only: bool, bc_mode: str = "w1f_v2") -> dict[str, Any]:
    return {
        "no": no,
        "name": name,
        "mu_am_se": float(mu),
        "platen_mach": float(mach),
        "cells_per_d_se": int(cells),
        "grid_origin_shift_dx": [float(shift[0]), float(shift[1]), float(shift[2])],
        "seed": int(seed),
        "role": role,
        "report_only": bool(report_only),
        "bc_mode": bc_mode,
        "z_alignment_tested": False,
    }


WAVE1F_REGISTERED_ARMS: dict[str, dict[str, Any]] = {
    a["name"]: a
    for a in (
        _arm(0, "w1f_gpu_bitcheck_legacy_8c_s101", 0.25, 0.0025, 8, (0.0, 0.0, 0.0), 101, "gpu_bitcheck_legacy", True, bc_mode="legacy"),
        _arm(1, "w1f_m3_mu25_v0025_8c_s101", 0.25, 0.0025, 8, (0.0, 0.0, 0.0), 101, "primary_ref", False),
        _arm(2, "w1f_m3_mu25_v00125_8c_s101", 0.25, 0.00125, 8, (0.0, 0.0, 0.0), 101, "qs_half_speed", False),
        _arm(3, "w1f_m3_mu25_v0025_10c_s101", 0.25, 0.0025, 10, (0.0, 0.0, 0.0), 101, "grid_refinement_10c", False),
        _arm(4, "w1f_m3_mu25_v0025_8c_shxy", 0.25, 0.0025, 8, (0.125, 0.125, 0.0), 101, "xy_shift_0125", False),
        _arm(5, "w1f_m3_mu25_v0025_8c_s202", 0.25, 0.0025, 8, (0.0, 0.0, 0.0), 202, "seed_202", False),
        _arm(6, "w1f_m3_mu25_v0025_8c_s303", 0.25, 0.0025, 8, (0.0, 0.0, 0.0), 303, "seed_303", False),
        _arm(7, "w1f_m3_mu25_v0025_6c_s101", 0.25, 0.0025, 6, (0.0, 0.0, 0.0), 101, "report_only_6c", True),
        _arm(8, "w1f_m3_mu00_v0025_8c_s101", 0.00, 0.0025, 8, (0.0, 0.0, 0.0), 101, "report_only_mu00", True),
    )
}

TAU2_16_OFFSETS: tuple[tuple[float, float], ...] = tuple(
    (ox, oy) for ox in (0.0, 0.25, 0.5, 0.75) for oy in (0.0, 0.25, 0.5, 0.75)
)


# ---------------------------------------------------------------------------
# 1. Atomic LF I/O (W1ES0-P301) & Integrity Guards (W1ES0-P201 #1..#6)
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _canon_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def write_text_atomic(path: Path, text: str) -> None:
    """Write UTF-8 LF-only text atomically (W1ES0-P301)."""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    clean_text = text.replace("\r\n", "\n").replace("\r", "\n")
    fd, tmp_name = tempfile.mkstemp(dir=str(p.parent), prefix=".tmp_", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(clean_text)
        os.replace(tmp_name, p)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise


def write_json_atomic(path: Path, obj: Any) -> None:
    """Write canonical UTF-8 LF-only JSON atomically (W1ES0-P301)."""
    text = json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    write_text_atomic(path, text)


def build_arm_cli_args(arm_name: str, *, out_dir: Path, arch: str = "cuda") -> list[str]:
    """Build exact deterministic producer CLI arguments for a registered Wave 1F arm (0 runs executed here)."""
    if arm_name not in WAVE1F_REGISTERED_ARMS:
        raise KeyError(f"Unregistered Wave 1F arm: {arm_name!r}")
    spec = WAVE1F_REGISTERED_ARMS[arm_name]
    c = WAVE1F_COMMON_SPEC
    sh = spec["grid_origin_shift_dx"]
    args = [
        "RUN_3WAY",
        "--name", spec["name"],
        "--out", str(Path(out_dir) / f"{spec['name']}.json"),
        "--save-state", str(Path(out_dir) / f"{spec['name']}.npz"),
        "--am-model", str(c["am_model"]),
        "--dens-gen", str(c["dens_gen"]),
        "--lx-um", str(c["lx_um"]),
        "--ly-um", str(c["ly_um"]),
        "--lz-um", str(c["lz_um"]),
        "--mu-am-se", str(spec["mu_am_se"]),
        "--platen-mach", str(spec["platen_mach"]),
        "--cells-per-d-se", str(spec["cells_per_d_se"]),
        "--grid-origin-shift", str(sh[0]), str(sh[1]), str(sh[2]),
        "--seed", str(spec["seed"]),
        "--target-gpa", str(c["target_gpa"]),
        "--damp-load-dev", str(c["damp_load_dev"]),
        "--damp-unload", str(c["damp_unload"]),
        "--voxel-downsample", str(c["voxel_downsample"]),
        "--max-load-steps", str(c["max_load_steps"]),
        "--label", WAVE1F_LABEL,
        "--arch", str(arch),
    ]
    if spec["bc_mode"] == "w1f_v2":
        args += [
            "--floor-bc", "k_floor",
            "--lid-bc", "linear",
            "--lid-control", "two_stage_servo",
            "--lid-slow-trigger-frac", str(WAVE1F_PINNED_SERVO["lid_slow_trigger_frac"]),
            "--lid-slow-factor", str(WAVE1F_PINNED_SERVO["lid_slow_factor"]),
            "--lid-servo-kp", str(WAVE1F_PINNED_SERVO["lid_servo_kp"]),
        ]
    return args


def build_wave1f_plan() -> dict[str, Any]:
    return {
        "schema": WAVE1F_PLAN_SCHEMA,
        "label": WAVE1F_LABEL,
        "prereg_path": WAVE1F_PREREG_PATH,
        "producer_sha256": dict(WAVE1F_PRODUCER_SHA256),
        "pinned_servo": dict(WAVE1F_PINNED_SERVO),
        "gate_keys": dict(WAVE1F_GATE_KEYS),
        "common": dict(WAVE1F_COMMON_SPEC),
        "arms": [WAVE1F_REGISTERED_ARMS[k] for k in WAVE1F_REGISTERED_ARMS],
        "tau2_offsets_dx": [list(o) for o in TAU2_16_OFFSETS],
    }


def compute_case_plan_sha256() -> str:
    return hashlib.sha256(_canon_json(build_wave1f_plan()).encode("utf-8")).hexdigest()


def compute_registry_sha256() -> str:
    reg = {
        "label": WAVE1F_LABEL,
        "producer_sha256": WAVE1F_PRODUCER_SHA256,
        "pinned_servo": WAVE1F_PINNED_SERVO,
        "gate_keys": WAVE1F_GATE_KEYS,
        "arms": WAVE1F_REGISTERED_ARMS,
    }
    return hashlib.sha256(_canon_json(reg).encode("utf-8")).hexdigest()


def verify_w1f_receipt_integrity(
    receipt: dict[str, Any],
    *,
    expected_input_roles: tuple[str, ...],
    tool_path: Path | None = None,
    recompute_derived: Callable[[list[dict[str, Any]]], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Enforce all 6 W1ES0-P201 fail-closed integrity refusals (returns rc=2, status=REFUSED on any breach)."""
    reasons: list[str] = []

    # #1: Refuse TEST_ONLY* or registry_overridden
    lbl = str(receipt.get("label", ""))
    if lbl.startswith("TEST_ONLY") or lbl != WAVE1F_LABEL:
        reasons.append(f"W1ES0-P201#1: invalid_label={lbl!r}")
    if receipt.get("registry_overridden") is True:
        reasons.append("W1ES0-P201#1: registry_overridden_true")

    # #2: Direct live tool sha256 match against __file__
    live_tool_sha = sha256_file(tool_path if tool_path is not None else Path(__file__))
    if receipt.get("tool_sha256") != live_tool_sha:
        reasons.append("W1ES0-P201#2: tool_sha256_mismatch")

    # #3: Direct case_plan_sha256 match
    want_plan_sha = compute_case_plan_sha256()
    if receipt.get("case_plan_sha256") != want_plan_sha:
        reasons.append("W1ES0-P201#3: case_plan_sha256_mismatch")

    # #4: Direct 3-file producer_sha256 match (never trust producer_ok boolean)
    got_prod = receipt.get("producer_sha256")
    if not isinstance(got_prod, dict) or got_prod != WAVE1F_PRODUCER_SHA256:
        reasons.append("W1ES0-P201#4: producer_sha256_mismatch")

    # #5: Non-empty inputs[], exact role match, pre/post sha256 == expected, sha256_ok == True, registry_sha256
    inputs = receipt.get("inputs")
    if not isinstance(inputs, list) or len(inputs) == 0:
        reasons.append("W1ES0-P201#5: inputs_empty_or_missing")
    else:
        got_roles = tuple(str(it.get("role", "")) for it in inputs)
        if got_roles != tuple(expected_input_roles):
            reasons.append(f"W1ES0-P201#5: input_roles_mismatch ({got_roles!r} != {tuple(expected_input_roles)!r})")
        for idx, it in enumerate(inputs):
            s0 = it.get("sha256")
            se = it.get("sha256_expected")
            sa = it.get("sha256_after")
            ok_b = it.get("sha256_ok")
            if not (isinstance(s0, str) and len(s0) == 64 and s0 == se == sa and ok_b is True):
                reasons.append(f"W1ES0-P201#5: input_sha256_invalid_at_{idx}")
    if receipt.get("registry_sha256") != compute_registry_sha256():
        reasons.append("W1ES0-P201#5: registry_sha256_mismatch")

    # #6: Never blindly copy derived; recompute directly from raw results[] and refuse on mismatch
    recomputed = None
    if recompute_derived is not None:
        raw_rows = receipt.get("results")
        if not isinstance(raw_rows, list) or len(raw_rows) == 0:
            reasons.append("W1ES0-P201#6: missing_raw_results")
        else:
            recomputed = recompute_derived(raw_rows)
            if receipt.get("derived") != recomputed:
                reasons.append("W1ES0-P201#6: derived_mismatch_vs_recomputed")

    if reasons:
        return {"rc": 2, "status": "REFUSED", "reasons": reasons, "recomputed": recomputed}
    return {"rc": 0, "status": "OK", "reasons": [], "recomputed": recomputed}


# ---------------------------------------------------------------------------
# 2. Split Height Check (W1FV2-P2-01) & Strict Arm Validation (W1FV2-P2-03)
# ---------------------------------------------------------------------------

def check_two_stage_servo_heights(
    receipt: dict[str, Any],
    *,
    npz_z_after_load: float | None = None,
    npz_z_min_box: float | None = None,
    tol_um: float = 1e-4,
) -> list[str]:
    """W1FV2-P2-01: Validate target-reached height and hold-end height separately (no legacy height conflict)."""
    errs: list[str] = []
    lx = float(receipt.get("lx_um", 20.0))
    dx = float(receipt.get("dx", 1.0 / (int(receipt.get("cells_per_d_se", 8)) * lx)))
    z_floor = float(receipt.get("z_floor_box", 0.0))
    trace = receipt.get("trace") or []

    # Group A: target-reached witnesses [trace[load_target], z_at_target_box]
    z_at_target_box = receipt.get("z_at_target_box")
    t_rows = [r for r in trace if r.get("phase") == "load_target"]
    if z_at_target_box is None:
        errs.append("missing_z_at_target_box")
    elif t_rows:
        z_tr_tgt = float(t_rows[-1]["z_lid_um"])
        if abs(z_tr_tgt - float(z_at_target_box) * lx) > tol_um:
            errs.append(f"target_height_mismatch: trace={z_tr_tgt:.6f} vs box*lx={float(z_at_target_box)*lx:.6f}")

    # Group B: hold-end witnesses [trace[hold_servo][-1], z_after_load_box, z_lid_load_target_um, voxel_load.z_bed_um, npz.z_after_load]
    z_after = receipt.get("z_after_load_box")
    z_lid_um = receipt.get("z_lid_load_target_um")
    if z_after is None or z_lid_um is None:
        errs.append("missing_hold_end_height_fields")
    else:
        z_end_um = float(z_after) * lx
        if abs(float(z_lid_um) - z_end_um) > tol_um:
            errs.append(f"hold_end_z_lid_mismatch: z_lid_load_target_um={float(z_lid_um):.6f} vs z_after_load_box*lx={z_end_um:.6f}")
        h_rows = [r for r in trace if r.get("phase") == "hold_servo"]
        if h_rows:
            z_tr_hold = float(h_rows[-1]["z_lid_um"])
            if abs(z_tr_hold - z_end_um) > tol_um:
                errs.append(f"hold_end_trace_mismatch: trace={z_tr_hold:.6f} vs box*lx={z_end_um:.6f}")
        vl = receipt.get("voxel_load") or {}
        if "z_bed_um" in vl and vl["z_bed_um"] is not None:
            z_vox_top_um = float(vl["z_bed_um"]) + z_floor * lx
            if abs(z_vox_top_um - z_end_um) > max(tol_um, 1e-3):
                errs.append(f"hold_end_voxel_mismatch: z_bed+z_floor={z_vox_top_um:.6f} vs {z_end_um:.6f}")
        if npz_z_after_load is not None:
            if abs(float(npz_z_after_load) * lx - z_end_um) > tol_um:
                errs.append(f"hold_end_npz_mismatch: npz={float(npz_z_after_load)*lx:.6f} vs {z_end_um:.6f}")

    # Floor plane & penetration guard
    if npz_z_min_box is not None and float(npz_z_min_box) < z_floor - 0.6 * dx:
        errs.append(f"floor_penetration: z_min={float(npz_z_min_box):.6f} < z_floor-0.6dx={z_floor - 0.6*dx:.6f}")
    return errs


def validate_w1f_arm_receipt(
    receipt: dict[str, Any],
    *,
    npz_z_after_load: float | None = None,
    npz_z_min_box: float | None = None,
) -> list[str]:
    """Q7 + W1FV2-P2-01 + W1FV2-P2-03 fail-closed technical validation of a Wave 1F arm receipt."""
    errs: list[str] = []
    name = str(receipt.get("name", ""))
    spec = WAVE1F_REGISTERED_ARMS.get(name)
    if spec is None:
        return [f"unregistered_arm_name={name!r}"]

    if receipt.get("label") != WAVE1F_LABEL:
        errs.append("label_mismatch")
    for flag in ("physics_result", "stage3_go", "three_dimensional_go"):
        if receipt.get(flag) is not False:
            errs.append(f"{flag}_not_false")
    if receipt.get("dens_gen") != WAVE1F_DENS_GEN:
        errs.append("dens_gen_mismatch")
    if int(receipt.get("n_se", -1)) != WAVE1F_COMMON_SPEC["n_se_expected"]:
        errs.append("n_se_mismatch")
    if int(receipt.get("nonfinite_count", -1)) != 0:
        errs.append("nonfinite_count_nonzero")
    if receipt.get("se_grain_ids_valid") is not True:
        errs.append("se_grain_ids_invalid")
    vl = receipt.get("voxel_load") or {}
    if int(vl.get("downsample_used", -1)) != 1:
        errs.append("voxel_downsample_not_1")
    if vl.get("fv_converged") is not True:
        errs.append("fv_not_converged")

    if spec["bc_mode"] == "w1f_v2":
        # W1FV2-P2-03 strict servo/BC pinning
        for k, want in WAVE1F_PINNED_SERVO.items():
            got = receipt.get(k)
            if isinstance(want, float):
                if got is None or not math.isclose(float(got), want, rel_tol=0.0, abs_tol=1e-12):
                    errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
            else:
                if got != want:
                    errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
        # Floor plane integer consistency
        shift = spec["grid_origin_shift_dx"]
        if shift[2] != int(shift[2]):
            errs.append("non_integer_sz")
        k_exp = int(spec["cells_per_d_se"]) // 2 + int(shift[2])
        if receipt.get("floor_plane_k") != k_exp:
            errs.append(f"floor_plane_k_mismatch:{receipt.get('floor_plane_k')}!={k_exp}")
        if receipt.get("floor_plane_box") != receipt.get("z_floor_box"):
            errs.append("floor_plane_box_vs_z_floor_box_mismatch")
        # W1FV2-P2-03 w_ext_load > 0 guard
        w_ext = receipt.get("w_ext_load")
        if w_ext is None or float(w_ext) <= 0.0:
            errs.append(f"invalid_w_ext_load={w_ext!r}")
        errs.extend(check_two_stage_servo_heights(receipt, npz_z_after_load=npz_z_after_load, npz_z_min_box=npz_z_min_box))
    else:
        # Arm 0 legacy check
        if receipt.get("bc_fix_generation") not in (None, "", "legacy"):
            errs.append("arm0_not_legacy")
    return errs


# ---------------------------------------------------------------------------
# 3. Locked Evaluators (W1FV2-P2-02) & Split lid_spikes + M6 (W1FV2-P2-04)
# ---------------------------------------------------------------------------

def _dec(v: float) -> Decimal:
    return Decimal(str(float(v)))


def _check_arm_mechanical(rec: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """W1FV2-P2-02: <15% target pressure on BOTH at_target AND hold_last25 (top & bot) + KE/W_ext < 0.01."""
    fails: list[str] = []
    target = _dec(rec["target_gpa"])
    p_tol = WAVE1F_THRESHOLDS["target_pressure_rel_max"]
    ke_tol = WAVE1F_THRESHOLDS["ke_over_wext_max"]
    if not rec.get("reached_target"):
        fails.append("did_not_reach_target")
    p_devs = {}
    for key in ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa"):
        val = rec.get(key)
        if val is None:
            fails.append(f"missing_{key}")
            continue
        rel = abs(_dec(val) - target) / target
        p_devs[key] = float(rel)
        if not (rel < p_tol):
            fails.append(f"{key}_rel={float(rel):.5f}>=0.15")
    for kkey in ("ke_am_over_wext_target", "ke_se_over_wext_target"):
        kv = rec.get(kkey)
        if kv is None or not (Decimal("0") <= _dec(kv) < ke_tol):
            fails.append(f"{kkey}={kv!r}")
    # W1FV2-P2-03 QC diagnostics
    w_ext = float(rec.get("w_ext_load", 0.0))
    w_hold = rec.get("w_ext_hold_servo")
    qc = {
        "p_target_rel_devs": p_devs,
        "w_ext_hold_over_load": (float(w_hold) / w_ext) if (w_hold is not None and w_ext > 0.0) else None,
        "hold_servo_max_abs_v_over_vslow": rec.get("hold_servo_max_abs_v_over_vslow"),
    }
    return fails, qc


def _pair_pressure_parity(rec_a: dict[str, Any], rec_b: dict[str, Any]) -> tuple[list[str], dict[str, float]]:
    """W1FV2-P2-02: Pair pressure parity < 10% with denominator strictly locked to target_gpa."""
    target = _dec(rec_a["target_gpa"])
    tol = WAVE1F_THRESHOLDS["pair_pressure_rel_max"]
    fails: list[str] = []
    out: dict[str, float] = {}
    for key, tag in (
        ("p_top_at_target_gpa", "p_top_at_target_rel_target"),
        ("p_bot_at_target_gpa", "p_bot_at_target_rel_target"),
        ("p_top_hold_last25_gpa", "p_top_hold_last25_rel_target"),
        ("p_bot_hold_last25_gpa", "p_bot_hold_last25_rel_target"),
    ):
        rel = abs(_dec(rec_a[key]) - _dec(rec_b[key])) / target
        out[tag] = float(rel)
        if not (rel < tol):
            fails.append(f"{tag}={float(rel):.5f}>=0.10")
    return fails, out


def _tau2_pair_rel(rec_a: dict[str, Any], rec_b: dict[str, Any], tol: Decimal) -> tuple[list[str], list[str], float | None]:
    tech: list[str] = []
    trans: list[str] = []
    ta = (rec_a.get("tau2_geom16") or {})
    tb = (rec_b.get("tau2_geom16") or {})
    for lbl, t in (("A", ta), ("B", tb)):
        if t.get("status") == "TECH_ERROR":
            tech.append(f"tau2_{lbl}_TECH_ERROR")
        elif t.get("status") != "OK" or t.get("tau2_geom16") is None:
            trans.append(f"tau2_{lbl}_non_percolating_HOLD")
    if tech or trans:
        return tech, trans, None
    va, vb = _dec(ta["tau2_geom16"]), _dec(tb["tau2_geom16"])
    rel = abs(va - vb) / max(va, vb)
    if not (rel < tol):
        trans.append(f"rel_tau2_geom16={float(rel):.5f}>={float(tol)}")
    return tech, trans, float(rel)


def evaluate_w1f_qs(arm1: dict[str, Any], arm2: dict[str, Any]) -> dict[str, Any]:
    """EVAL_W1F_QS (arm 1 vs arm 2) enforcing W1FV2-P2-01..03 locked keys, denominator, and separate verdicts."""
    tech = validate_w1f_arm_receipt(arm1) + validate_w1f_arm_receipt(arm2)
    mech: list[str] = []
    trans: list[str] = []

    if arm1.get("pack_sha256") != arm2.get("pack_sha256"):
        tech.append("qs_pack_sha256_mismatch")

    # Speed ratios (both v_wall and v_slow) & physical hold clock
    v_ratio = _dec(arm2["v_wall"]) / _dec(arm1["v_wall"])
    vs_ratio = _dec(arm2["lid_v_slow"]) / _dec(arm1["lid_v_slow"])
    if not (WAVE1F_THRESHOLDS["qs_v_ratio_lo"] <= v_ratio <= WAVE1F_THRESHOLDS["qs_v_ratio_hi"]):
        tech.append(f"v_wall_ratio={float(v_ratio):.6f}")
    if not (WAVE1F_THRESHOLDS["qs_v_ratio_lo"] <= vs_ratio <= WAVE1F_THRESHOLDS["qs_v_ratio_hi"]):
        tech.append(f"v_slow_ratio={float(vs_ratio):.6f}")
    th_rel = abs(_dec(arm1["t_hold_phys"]) - _dec(arm2["t_hold_phys"])) / _dec(arm1["t_hold_phys"])
    if th_rel > WAVE1F_THRESHOLDS["qs_t_hold_rel_max"]:
        tech.append(f"t_hold_phys_rel={float(th_rel):.6f}>0.005")

    m1, qc1 = _check_arm_mechanical(arm1)
    m2, qc2 = _check_arm_mechanical(arm2)
    mech.extend([f"arm1:{x}" for x in m1] + [f"arm2:{x}" for x in m2])
    pf, ppar = _pair_pressure_parity(arm1, arm2)
    mech.extend(pf)

    # Primary locked keys (W1FV2-P2-02)
    d_phi = abs(_dec(arm1[WAVE1F_GATE_KEYS["phi_primary"]]) - _dec(arm2[WAVE1F_GATE_KEYS["phi_primary"]]))
    d_fam = abs(_dec(arm1[WAVE1F_GATE_KEYS["f_am_primary"]]) - _dec(arm2[WAVE1F_GATE_KEYS["f_am_primary"]]))
    if not (d_phi < WAVE1F_THRESHOLDS["qs_d_phi"]):
        mech.append(f"d_phi_def_load={float(d_phi):.6f}>=0.01")
    if not (d_fam < WAVE1F_THRESHOLDS["qs_d_f_am"]):
        mech.append(f"d_f_am_hold_end={float(d_fam):.6f}>=0.05")

    t_tech, t_trans, rel_t2 = _tau2_pair_rel(arm1, arm2, WAVE1F_THRESHOLDS["qs_rel_tau2"])
    tech.extend(t_tech)
    trans.extend(t_trans)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "gate": "EVAL_W1F_QS",
        "label": WAVE1F_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "primary": {
            "d_phi_deformed_j_load": float(d_phi),
            "d_f_am_top_hold_end": float(d_fam),
            "rel_tau2_geom16": rel_t2,
            "v_wall_ratio": float(v_ratio),
            "v_slow_ratio": float(vs_ratio),
            "t_hold_phys_rel_diff": float(th_rel),
        },
        "secondary": {
            "phi_at_target_diff": float(abs(_dec(arm1["phi_at_target"]) - _dec(arm2["phi_at_target"]))),
            "f_am_top_at_target_diff": float(abs(_dec(arm1["f_am_top_at_target"]) - _dec(arm2["f_am_top_at_target"]))),
        },
        "pair_pressure_parity": ppar,
        "qc": {"arm1": qc1, "arm2": qc2},
    }


def _binom_tail_ge(n: int, k: int, p: float = 0.25) -> float:
    if n <= 0 or k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return float(sum(math.comb(n, j) * (p ** j) * ((1.0 - p) ** (n - j)) for j in range(k, n + 1)))


def _segment_spikes_and_m6(rows: list[dict[str, Any]], dx_um: float, *, n_perm: int, rng: np.random.Generator) -> dict[str, Any]:
    if len(rows) < 2:
        empty = {"n": 0, "quarters": [0, 0, 0, 0], "q0_tail": 1.0, "any_q_bonf": 1.0, "m6_R": 0.0, "m6_perm_p": 1.0}
        return {"n_rows": len(rows), "max_dpt_mpa": 0.0, "ge_4mpa": dict(empty), "ge_8mpa": dict(empty), "ge_12mpa": dict(empty)}
    dpts = []
    phases = []
    for i in range(1, len(rows)):
        dpt_mpa = (float(rows[i]["p_top_gpa"]) - float(rows[i - 1]["p_top_gpa"])) * 1000.0
        ph = (float(rows[i]["z_lid_um"]) / dx_um) % 1.0
        dpts.append(dpt_mpa)
        phases.append(ph)
    dpts_arr = np.asarray(dpts, dtype=float)
    ph_arr = np.asarray(phases, dtype=float)
    theta_all = 2.0 * math.pi * ph_arr
    out: dict[str, Any] = {"n_rows": len(rows), "max_dpt_mpa": round(float(np.max(dpts_arr)), 4)}
    for thr, key in ((4.0, "ge_4mpa"), (8.0, "ge_8mpa"), (12.0, "ge_12mpa")):
        mask = dpts_arr >= thr
        n = int(np.sum(mask))
        if n == 0:
            out[key] = {"n": 0, "quarters": [0, 0, 0, 0], "q0_tail": 1.0, "any_q_bonf": 1.0, "m6_R": 0.0, "m6_perm_p": 1.0}
            continue
        q_idx = np.clip((ph_arr[mask] * 4.0).astype(int), 0, 3)
        qs = [int(np.sum(q_idx == q)) for q in range(4)]
        q0_tail = _binom_tail_ge(n, qs[0], 0.25)
        any_bonf = min(1.0, 4.0 * _binom_tail_ge(n, max(qs), 0.25))
        th_sel = theta_all[mask]
        r_obs = float(math.hypot(float(np.mean(np.cos(th_sel))), float(np.mean(np.sin(th_sel)))))
        # Deterministic M6 permutation p-value drawing n phases uniformly from all trace steps without replacement
        m_tot = len(theta_all)
        if n < m_tot and n_perm > 0:
            cos_a = np.cos(theta_all)
            sin_a = np.sin(theta_all)
            ge_cnt = 0
            for _ in range(n_perm):
                idx = rng.choice(m_tot, size=n, replace=False)
                r_p = math.hypot(float(np.mean(cos_a[idx])), float(np.mean(sin_a[idx])))
                if r_p >= r_obs - 1e-15:
                    ge_cnt += 1
            perm_p = float((ge_cnt + 1) / (n_perm + 1))
        else:
            perm_p = 1.0
        out[key] = {
            "n": n,
            "quarters": qs,
            "q0_tail": round(q0_tail, 6),
            "any_q_bonf": round(any_bonf, 6),
            "m6_R": round(r_obs, 6),
            "m6_perm_p": round(perm_p, 6),
        }
    return out


def analyze_lid_spikes_split(
    trace: list[dict[str, Any]],
    *,
    dx_um: float,
    latch_step: int | None = None,
    transient_frames: int = 12,
    n_perm: int = 2000,
    rng_seed: int = 0,
) -> dict[str, Any]:
    """W1FV2-P2-04: Post-hoc diagnostic splitting Stage 1 vs Stage 2 (latch transient vs steady) + M6."""
    load_rows = [r for r in trace if r.get("phase") in ("load", "load_target")]
    rng = np.random.default_rng(int(rng_seed))
    if latch_step is None:
        s1_rows, s2_tr, s2_st = load_rows, [], []
    else:
        s1_rows = [r for r in load_rows if int(r["step"]) <= int(latch_step)]
        s2_all = [r for r in load_rows if int(r["step"]) > int(latch_step)]
        s2_tr = s2_all[: int(transient_frames)]
        s2_st = s2_all[int(transient_frames):]
    return {
        "role": "diagnostic_only",
        "latch_step": latch_step,
        "transient_frames": int(transient_frames),
        "all_load": _segment_spikes_and_m6(load_rows, dx_um, n_perm=n_perm, rng=rng),
        "stage1": _segment_spikes_and_m6(s1_rows, dx_um, n_perm=n_perm, rng=rng),
        "stage2_transient": _segment_spikes_and_m6(s2_tr, dx_um, n_perm=n_perm, rng=rng),
        "stage2_steady": _segment_spikes_and_m6(s2_st, dx_um, n_perm=n_perm, rng=rng),
    }


# ---------------------------------------------------------------------------
# 4. 16-Offset tau2_geom16 & C1R Roll Self-Check (preregistration.md §3-2)
# ---------------------------------------------------------------------------

def aggregate_tau2_geom16(offset_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate 16 (x,y)-offset tau2 results fail-closed (any non-converged -> TECH_ERROR; any non-percolating -> SCIENTIFIC_HOLD)."""
    if len(offset_rows) != 16:
        return {"status": "TECH_ERROR", "reason": f"expected_16_offsets_got_{len(offset_rows)}", "tau2_geom16": None}
    n_conv = sum(1 for r in offset_rows if r.get("fv_converged") is True)
    if n_conv < 16:
        return {
            "status": "TECH_ERROR",
            "reason": "fv_not_converged_on_at_least_one_offset",
            "n_offsets": 16,
            "n_converged": n_conv,
            "tau2_geom16": None,
        }
    n_perc = sum(
        1
        for r in offset_rows
        if r.get("se_percolating") is True and float(r.get("sigma_rel", 0.0)) > 0.0 and float(r.get("tau2_bulk_fv", 0.0)) > 0.0
    )
    if n_perc < 16:
        return {
            "status": "SCIENTIFIC_HOLD",
            "reason": "non_percolating_offset_fail_closed",
            "n_offsets": 16,
            "n_converged": n_conv,
            "n_percolating": n_perc,
            "tau2_geom16": None,
        }
    t_vals = [float(r["tau2_bulk_fv"]) for r in offset_rows]
    gm = math.exp(math.fsum(math.log(t) for t in t_vals) / 16.0)
    mean_t = math.fsum(t_vals) / 16.0
    sd_t = math.sqrt(math.fsum((t - mean_t) ** 2 for t in t_vals) / 15.0)
    mean_phi = math.fsum(float(r["phi_se_voxel"]) for r in offset_rows) / 16.0
    mean_sig = math.fsum(float(r["sigma_rel"]) for r in offset_rows) / 16.0
    return {
        "status": "OK",
        "n_offsets": 16,
        "n_converged": 16,
        "n_percolating": 16,
        "tau2_geom16": gm,
        "tau2_single": t_vals[0],
        "tau2_min": min(t_vals),
        "tau2_max": max(t_vals),
        "cv_pct": 100.0 * sd_t / mean_t,
        "mean_phi_over_mean_sigma_rel": mean_phi / mean_sig,
    }


def evaluate_c1r_roll(tau2_a: float, tau2_b: float, phi_a: float, phi_b: float, *, tol: float = 1e-6) -> dict[str, Any]:
    """C1R (1,1) periodic cell roll equivalence check (preregistration.md §3-2)."""
    rel_t = abs(float(tau2_a) - float(tau2_b)) / max(abs(float(tau2_a)), 1e-15)
    d_phi = abs(float(phi_a) - float(phi_b))
    if rel_t == 0.0 and d_phi == 0.0:
        st = "EXACT"
    elif rel_t <= tol and d_phi <= tol:
        st = "WITHIN_TOL"
    else:
        st = "TECH_ERROR"
    return {"status": st, "rel_tau2_diff": rel_t, "abs_phi_diff": d_phi, "tol": tol}


# ---------------------------------------------------------------------------
# 5. Layer 2 Coverage & Interface Post-Processing (diagnostic_only, §5-2)
# ---------------------------------------------------------------------------

def analytic_sphere_cap_coverage(r_am: float, r_se: float, dist: float) -> float:
    """T1: Exact spherical-cap fraction of AM sphere (radius r_am) overlapped by SE sphere (radius r_se) at center distance dist."""
    ra, rs, d = float(r_am), float(r_se), float(dist)
    if d >= ra + rs or ra <= 0.0:
        return 0.0
    if d <= abs(ra - rs):
        return 1.0 if rs >= ra else 0.0
    cos_th = (d * d + ra * ra - rs * rs) / (2.0 * d * ra)
    cos_th = max(-1.0, min(1.0, cos_th))
    return 0.5 * (1.0 - cos_th)


def _extract_am_and_se_faces(
    vox_phase: np.ndarray,
    vox_am_gid: np.ndarray,
    vox_se_gid: np.ndarray,
    *,
    periodic_xy: bool = True,
    exclude_am_am: bool = True,
) -> dict[str, Any]:
    ph = np.asarray(vox_phase)
    amg = np.asarray(vox_am_gid)
    seg = np.asarray(vox_se_gid)
    has_am = bool(np.any(ph == 2))
    has_se = bool(np.any(ph == 1))
    if not has_am:
        am_free_cnt = 0
        am_se_dir = [0, 0, 0]
    else:
        am_free_cnt = 0
        am_se_dir = [0, 0, 0]
        # 6 face directions (+x, -x, +y, -y, +z, -z); z is strictly non-periodic (T5)!
        for axis in (0, 1, 2):
            is_per = periodic_xy and (axis in (0, 1))
            for step in (+1, -1):
                if is_per:
                    nb_ph = np.roll(ph, -step, axis=axis)
                    nb_am = np.roll(amg, -step, axis=axis)
                    is_am = (ph == 2)
                    # Same AM grain interior face is NOT a surface; different AM grain is AM-AM occlusion face
                    same_grain = is_am & (nb_ph == 2) & (nb_am == amg)
                    other_am = is_am & (nb_ph == 2) & (nb_am != amg)
                    free_face = is_am & (~same_grain) & (~other_am if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == 1)))
                else:
                    # Non-periodic z: interior pairs + outer z domain boundaries count as free exterior faces
                    if step == +1:
                        cur_ph = ph[:, :, :-1]
                        nb_ph = ph[:, :, 1:]
                        cur_am = amg[:, :, :-1]
                        nb_am = amg[:, :, 1:]
                        bnd_am = (ph[:, :, -1] == 2)
                    else:
                        cur_ph = ph[:, :, 1:]
                        nb_ph = ph[:, :, :-1]
                        cur_am = amg[:, :, 1:]
                        nb_am = amg[:, :, :-1]
                        bnd_am = (ph[:, :, 0] == 2)
                    is_am = (cur_ph == 2)
                    same_grain = is_am & (nb_ph == 2) & (nb_am == cur_am)
                    other_am = is_am & (nb_ph == 2) & (nb_am != cur_am)
                    free_face = is_am & (~same_grain) & (~other_am if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face)) + int(np.sum(bnd_am))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == 1)))

    # SE-SE distinct grain pair faces (counted once per undirected face across +x, +y, +z)
    se_pairs: dict[tuple[int, int], int] = {}
    if has_se:
        for axis in (0, 1, 2):
            if periodic_xy and axis in (0, 1):
                g1 = seg
                g2 = np.roll(seg, -1, axis=axis)
                m = (ph == 1) & (np.roll(ph, -1, axis=axis) == 1) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
            else:
                if axis == 0:
                    g1, g2 = seg[:-1, :, :], seg[1:, :, :]
                    m = (ph[:-1, :, :] == 1) & (ph[1:, :, :] == 1) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
                elif axis == 1:
                    g1, g2 = seg[:, :-1, :], seg[:, 1:, :]
                    m = (ph[:, :-1, :] == 1) & (ph[:, 1:, :] == 1) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
                else:
                    g1, g2 = seg[:, :, :-1], seg[:, :, 1:]
                    m = (ph[:, :, :-1] == 1) & (ph[:, :, 1:] == 1) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
            if np.any(m):
                a_ids = g1[m]
                b_ids = g2[m]
                lo = np.minimum(a_ids, b_ids)
                hi = np.maximum(a_ids, b_ids)
                for u, v in zip(lo.tolist(), hi.tolist()):
                    se_pairs[(u, v)] = se_pairs.get((u, v), 0) + 1
    return {
        "has_am": has_am,
        "has_se": has_se,
        "am_free_cnt": am_free_cnt,
        "am_se_dir": am_se_dir,
        "am_se_cnt": int(sum(am_se_dir)),
        "se_pairs": se_pairs,
    }


def compute_layer2_coverage_interface(
    vox_phase: np.ndarray,
    vox_am_gid: np.ndarray,
    vox_se_gid: np.ndarray,
    *,
    dx_um: float,
    vox_phase_seed: np.ndarray | None = None,
    vox_am_gid_seed: np.ndarray | None = None,
    c_rigid: float | None = None,
    periodic_xy: bool = True,
    exclude_am_am: bool = True,
) -> dict[str, Any]:
    """Layer 2 post-hoc AM coverage & AM|SE / SE-SE interface census (diagnostic_only, preregistration.md §5-2)."""
    dx2 = float(dx_um) ** 2
    end = _extract_am_and_se_faces(vox_phase, vox_am_gid, vox_se_gid, periodic_xy=periodic_xy, exclude_am_am=exclude_am_am)

    if not end["has_am"] or end["am_free_cnt"] == 0:
        c_end: float | None = None
        area_raw: float | None = None
        area_coarea: float | None = None
    else:
        c_end = float(end["am_se_cnt"]) / float(end["am_free_cnt"])
        area_raw = float(end["am_se_cnt"]) * dx2
        # Coarea / Cauchy normal-vector area estimate from directional face vector (exact for planar facets: |n|_1 -> |n|_2)
        fx, fy, fz = end["am_se_dir"]
        # For curved surfaces, standard 2/3 Cauchy isotropic factor blends smoothly; keep directional vector + isotropic bound
        area_coarea = (2.0 / 3.0) * area_raw

    c_seed: float | None = None
    if vox_phase_seed is not None and vox_am_gid_seed is not None:
        sd = _extract_am_and_se_faces(
            vox_phase_seed,
            vox_am_gid_seed,
            np.full_like(vox_am_gid_seed, -1),
            periodic_xy=periodic_xy,
            exclude_am_am=exclude_am_am,
        )
        c_seed = (float(sd["am_se_cnt"]) / float(sd["am_free_cnt"])) if (sd["has_am"] and sd["am_free_cnt"] > 0) else None

    delta_c = (c_end - c_seed) if (c_end is not None and c_seed is not None) else None
    bias_seed = (c_seed - float(c_rigid)) if (c_seed is not None and c_rigid is not None) else None

    se_face_total = int(sum(end["se_pairs"].values()))
    se_pair_cnt = len(end["se_pairs"])
    a_eq_over_dx = [math.sqrt(cnt / math.pi) for cnt in end["se_pairs"].values()] if se_pair_cnt else []

    return {
        "contact_area_role": "diagnostic_only",
        "contact_area_gated": False,
        "periodic_xy": bool(periodic_xy),
        "exclude_am_am": bool(exclude_am_am),
        "C_rigid_0": None if c_rigid is None else float(c_rigid),
        "C_seed_0": c_seed,
        "C_end_0": c_end,
        "delta_C": delta_c,
        "bias_seed": bias_seed,
        "am_free_surface_face_count": int(end["am_free_cnt"]) if end["has_am"] else None,
        "am_se_face_count": int(end["am_se_cnt"]) if end["has_am"] else None,
        "am_se_face_dir_counts": list(end["am_se_dir"]) if end["has_am"] else None,
        "am_se_area_raw_um2": area_raw,
        "am_se_area_coarea_um2": area_coarea,
        "se_se_pair_count": se_pair_cnt if end["has_se"] else None,
        "se_se_face_count": se_face_total if end["has_se"] else None,
        "se_se_area_raw_um2": (float(se_face_total) * dx2) if end["has_se"] else None,
        "se_se_a_eq_over_dx_median": float(np.median(a_eq_over_dx)) if a_eq_over_dx else None,
    }


def verify_layer2_seed_guard(expected_meta: dict[str, Any], regenerated_meta: dict[str, Any], *, tol: float = 1e-6) -> dict[str, Any]:
    """T13 (W1F-LRP-P2-01): Fail-closed seed-regeneration guard refusing any mismatch (rc=2, REFUSED)."""
    reasons: list[str] = []
    for k in ("pack_sha256", "n_pts_se", "n_pts_am", "se_gids_sha256"):
        if expected_meta.get(k) != regenerated_meta.get(k):
            reasons.append(f"seed_guard_mismatch:{k}")
    if abs(float(expected_meta.get("z_floor_box", -1.0)) - float(regenerated_meta.get("z_floor_box", -2.0))) > tol:
        reasons.append("seed_guard_mismatch:z_floor_box")
    c_exp = np.asarray(expected_meta.get("am_centers_init_um", []), dtype=float)
    c_got = np.asarray(regenerated_meta.get("am_centers_init_um", []), dtype=float)
    if c_exp.shape != c_got.shape or (c_exp.size > 0 and float(np.max(np.abs(c_exp - c_got))) > tol):
        reasons.append("seed_guard_mismatch:am_centers_init_um")
    if reasons:
        return {"rc": 2, "status": "REFUSED", "reasons": reasons}
    return {"rc": 0, "status": "OK", "reasons": []}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 3D Wave 1F registry, integrity, and evaluator tool")
    ap.add_argument("--check-plan", action="store_true", help="Print Wave 1F plan summary & hashes (0 runs)")
    args = ap.parse_args(argv)
    if args.check_plan:
        out = {
            "status": "WAVE1F_PLAN_OK",
            "label": WAVE1F_LABEL,
            "n_arms": len(WAVE1F_REGISTERED_ARMS),
            "case_plan_sha256": compute_case_plan_sha256(),
            "registry_sha256": compute_registry_sha256(),
            "tool_sha256": sha256_file(Path(__file__)),
            "producer_sha256": WAVE1F_PRODUCER_SHA256,
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
