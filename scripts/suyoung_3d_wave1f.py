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
import re
import sys
import tempfile
from typing import Any, Callable

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
REPO = _THIS_DIR.parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

WAVE1F_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
WAVE1F_DENS_GEN = "lab20261014"
WAVE1F_BC_GENERATION = "w1f_route_ii_bc_v2"
WAVE1F_PLAN_SCHEMA = "suyoung3d_wave1f_ibb_plan_v2"
WAVE1F_PREREG_PATH = "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md"

# Exact locked producer voxel phase codes (scripts/suyoung_3d_am_benchmark.py L65-68)
SID_VOID = 0
SID_AM_S = 1
SID_AM_P = 2
SID_SE = 6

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
    "v_wall_rel_max": Decimal("0.0001"),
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
    "mu_se_se": 0.0,
    "mu_am_am": 0.25,
    "e_se_gpa": 22.06,
    "nu_se": 0.36,
    "e_am_gpa": 140.0,
    "nu_am": 0.25,
    "damp_load_dev": 0.0,
    "damp_unload": 0.05,
    "hold_steps": 400,
    "max_unload_steps": 16000,
    "voxel_downsample": 1,
    "max_load_steps": 480000,
    "clock_ref_cells_per_d_se": 6,
    "detach_threshold_gpa": 1e-4,
    "dens_gen": WAVE1F_DENS_GEN,
}

# Recontact rule (na) constants (preregistration.md §3-3, matching Wave 1E §5-3)
STATUS_PASS = "AM_3WAY_PASS"
STATUS_INCOMPLETE = "AM_3WAY_INCOMPLETE"
VERDICT_KEYS = (
    "real_load_reached",
    "u4_unload_clean",
    "finite_ok",
    "detach_ok",
    "stabilization_complete",
    "recontact_free",
    "u4_real_load_verified",
)
RECONTACT_ONLY_VERDICT = dict(
    real_load_reached=True,
    u4_unload_clean=True,
    finite_ok=True,
    stabilization_complete=True,
    recontact_free=False,
    detach_ok=False,
    u4_real_load_verified=False,
)
COMPLETION_PASS = "PASS"
COMPLETION_RECONTACT_ONLY = "RECONTACT_ONLY_INCOMPLETE"
COMPLETION_TECH = "TECH_ERROR"
UNLOAD_SIDE_REPORT_ONLY = "REPORT_ONLY"
UNLOAD_RECONTACT_HOLD = "UNLOAD_RECONTACT_HOLD"
UNLOAD_SIDE_TECH = "TECH_ERROR"

_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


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

# LPT 3-GPU lane plan for ibb RTX 3090 x 3 (--time=24:00:00, max lane <= ~12.8 h worst-case)
WAVE1F_GPU_LANES: dict[int, tuple[str, ...]] = {
    0: ("w1f_m3_mu25_v00125_8c_s101", "w1f_m3_mu25_v0025_8c_s303", "w1f_m3_mu25_v0025_6c_s101"),
    1: ("w1f_m3_mu25_v0025_10c_s101", "w1f_m3_mu25_v0025_8c_s101", "w1f_gpu_bitcheck_legacy_8c_s101"),
    2: ("w1f_m3_mu00_v0025_8c_s101", "w1f_m3_mu25_v0025_8c_s202", "w1f_m3_mu25_v0025_8c_shxy"),
}

TAU2_16_OFFSETS: tuple[tuple[float, float], ...] = tuple(
    (ox, oy) for ox in (0.0, 0.25, 0.5, 0.75) for oy in (0.0, 0.25, 0.5, 0.75)
)


def _import_producer():
    import suyoung_3d_am_benchmark as bm  # noqa: PLC0415
    return bm


def _is_hex64(val: Any) -> bool:
    return isinstance(val, str) and bool(_HEX64_RE.fullmatch(val))


def _is_finite_num(val: Any) -> bool:
    if isinstance(val, bool) or val is None:
        return False
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def _dec(v: Any) -> Decimal:
    return Decimal(str(float(v)))


# ---------------------------------------------------------------------------
# 1. Atomic LF I/O (W1ES0-P301) & Integrity Guards (W1ES0-P201 #1..#6 + P2-04)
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
    """Build exact deterministic producer CLI arguments matching suyoung_3d_am_benchmark.py RUN_3WAY (W1F-TOOLS-P1-01)."""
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
        "--lx", str(c["lx_um"]),
        "--ly", str(c["ly_um"]),
        "--lz", str(c["lz_um"]),
        "--d-am", str(c["d_am_um"]),
        "--d-se", str(c["d_se_um"]),
        "--am-wt", str(c["am_wt_frac"]),
        "--n-am", str(c["n_am_target"]),
        "--mu-se-se", str(c["mu_se_se"]),
        "--mu-am-se", str(spec["mu_am_se"]),
        "--mu-am-am", str(c["mu_am_am"]),
        "--platen-mach", str(spec["platen_mach"]),
        "--cells", str(spec["cells_per_d_se"]),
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
        "gpu_lanes": {str(k): list(v) for k, v in WAVE1F_GPU_LANES.items()},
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
    """Enforce all 6 W1ES0-P201 fail-closed integrity refusals (strict hex64 & mandatory recompute_derived, P2-04)."""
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

    # #5: Non-empty inputs[], exact role match, strict lowercase hex64 pre/post sha256 == expected, sha256_ok == True, registry_sha256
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
            if not (_is_hex64(s0) and _is_hex64(se) and _is_hex64(sa) and s0 == se == sa and ok_b is True):
                reasons.append(f"W1ES0-P201#5: input_sha256_invalid_at_{idx}")
    if receipt.get("registry_sha256") != compute_registry_sha256():
        reasons.append("W1ES0-P201#5: registry_sha256_mismatch")

    # #6: Mandatory recompute_derived callback (never silently skipped when None; P2-04)
    recomputed = None
    if recompute_derived is None or not callable(recompute_derived):
        reasons.append("W1ES0-P201#6: recompute_derived_callback_missing")
    else:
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
# 2. Completion Rule (na), Split Height Check (P1-02), & Full Role Validation (P2-01)
# ---------------------------------------------------------------------------

def classify_w1f_arm_completion(tag: str, arm: Any) -> dict[str, Any]:
    """Fail-closed Rule (na) completion classification: PASS / RECONTACT_ONLY_INCOMPLETE / TECH_ERROR."""
    reasons: list[str] = []

    def _tech() -> dict[str, Any]:
        return dict(completion_class=COMPLETION_TECH, unload_side_status=UNLOAD_SIDE_TECH, tech_reasons=reasons)

    if not isinstance(arm, dict):
        reasons.append(f"invalid_receipt:{tag}")
        return _tech()
    status = arm.get("status")
    if status not in (STATUS_PASS, STATUS_INCOMPLETE) or not isinstance(status, str):
        reasons.append(f"{tag}_unknown_status:{status!r}")
    verdict = arm.get("verdict")
    vals: dict[str, bool] = {}
    if not isinstance(verdict, dict):
        reasons.append(f"missing_or_invalid:{tag}.verdict")
    else:
        for k in VERDICT_KEYS:
            if k not in verdict:
                reasons.append(f"missing:{tag}.verdict.{k}")
            elif not isinstance(verdict[k], bool):
                reasons.append(f"invalid_type:{tag}.verdict.{k}:{verdict[k]!r}")
            else:
                vals[k] = verdict[k]
    top: dict[str, Any] = {}
    for k in ("reached_target", "detached", "detach_stabilization_complete", "recontact_after_detach"):
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif not isinstance(arm[k], bool):
            reasons.append(f"invalid_type:{tag}.{k}:{arm[k]!r}")
        else:
            top[k] = arm[k]
    for k in ("recontact_event_count", "nonfinite_count"):
        val = arm.get(k)
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif isinstance(val, bool) or not isinstance(val, (int, np.integer)) or int(val) < 0:
            reasons.append(f"invalid_type:{tag}.{k}:{val!r}")
        else:
            top[k] = int(val)
    if reasons:
        return _tech()

    if status == STATUS_PASS:
        if top["recontact_after_detach"] or top["recontact_event_count"] != 0 or not vals["recontact_free"]:
            reasons.append(f"{tag}_pass_with_recontact_field")

    inc = []
    if vals["u4_real_load_verified"] != (vals["real_load_reached"] and vals["u4_unload_clean"] and vals["finite_ok"] and vals["detach_ok"]):
        inc.append("u4_real_load_verified_mismatch")
    if vals["detach_ok"] != (top["detached"] and top["detach_stabilization_complete"] and not top["recontact_after_detach"]):
        inc.append("detach_ok_mismatch")
    if vals["stabilization_complete"] != top["detach_stabilization_complete"]:
        inc.append("stabilization_complete_mismatch")
    if vals["recontact_free"] != (not top["recontact_after_detach"]):
        inc.append("recontact_free_mismatch")
    if vals["finite_ok"] != (top["nonfinite_count"] == 0):
        inc.append("finite_ok_mismatch")
    if top["recontact_after_detach"] != (top["recontact_event_count"] >= 1):
        inc.append("recontact_count_mismatch")
    if top["detached"] != top["detach_stabilization_complete"]:
        inc.append("detached_vs_stabilization_mismatch")
    if vals["real_load_reached"] and not top["reached_target"]:
        inc.append("real_load_reached_without_reached_target")
    if (status == STATUS_PASS) != vals["u4_real_load_verified"]:
        inc.append("status_vs_u4_real_load_verified_mismatch")
    if inc:
        reasons.append(f"{tag}_inconsistent_record:{'|'.join(inc)}")

    if status == STATUS_INCOMPLETE:
        mism = [f"verdict.{k}!={exp}" for k, exp in RECONTACT_ONLY_VERDICT.items() if vals[k] is not exp]
        if top["recontact_after_detach"] is not True or top["recontact_event_count"] < 1:
            mism.append("not_recontact")
        if top["detached"] is not True or top["detach_stabilization_complete"] is not True or top["nonfinite_count"] != 0:
            mism.append("incomplete_other_failure")
        if mism:
            reasons.append(f"{tag}_incomplete_not_recontact_only:{'|'.join(mism)}")

    if reasons:
        return _tech()
    if status == STATUS_PASS:
        return dict(completion_class=COMPLETION_PASS, unload_side_status=UNLOAD_SIDE_REPORT_ONLY, tech_reasons=[])
    return dict(completion_class=COMPLETION_RECONTACT_ONLY, unload_side_status=UNLOAD_RECONTACT_HOLD, tech_reasons=[])


def _expected_v_wall_for_spec(spec: dict[str, Any]) -> float:
    bm = _import_producer()
    c = WAVE1F_COMMON_SPEC
    clk = bm.compute_3way_physical_clock_schedule(
        am_model=str(c["am_model"]),
        cells_per_d_se=int(spec["cells_per_d_se"]),
        lx_um=float(c["lx_um"]),
        d_se_um=float(c["d_se_um"]),
        e_se_gpa=float(c["e_se_gpa"]),
        nu_se=float(c["nu_se"]),
        e_am_gpa=float(c["e_am_gpa"]),
        nu_am=float(c["nu_am"]),
        platen_mach=float(spec["platen_mach"]),
        hold_steps=int(c["hold_steps"]),
        max_unload_steps=int(c["max_unload_steps"]),
        clock_ref_cells_per_d_se=int(c["clock_ref_cells_per_d_se"]),
        dens_gen=WAVE1F_DENS_GEN,
    )
    return float(clk["v_wall"])


def check_two_stage_servo_heights(
    receipt: dict[str, Any],
    *,
    npz_z_after_load: float | None = None,
    npz_z_min_box: float | None = None,
    tol_um: float = 1e-4,
) -> list[str]:
    """W1FV2-P2-01 + W1F-TOOLS-P1-02: Validate floor-subtracted target-reached and hold-end heights separately."""
    errs: list[str] = []
    box_um = receipt.get("box_um")
    if not isinstance(box_um, list) or len(box_um) != 3 or not all(_is_finite_num(v) for v in box_um):
        return ["missing_or_invalid_box_um"]
    lx = float(box_um[0])
    grid = receipt.get("grid")
    if not isinstance(grid, list) or len(grid) != 3 or int(grid[0]) <= 0:
        return ["missing_or_invalid_grid"]
    dx = 1.0 / float(grid[0])
    dx_um = float(receipt["dx_um"]) if _is_finite_num(receipt.get("dx_um")) else (lx * dx)
    if abs(dx_um - lx * dx) > 1e-4:
        errs.append(f"dx_um_mismatch:{dx_um:.6f}!={lx * dx:.6f}")

    if not _is_finite_num(receipt.get("z_floor_box")):
        return errs + ["missing_z_floor_box"]
    z_floor = float(receipt["z_floor_box"])
    if _is_finite_num(receipt.get("z_floor_um")):
        if abs(float(receipt["z_floor_um"]) - z_floor * lx) > 2e-4:
            errs.append(f"z_floor_um_mismatch:{float(receipt['z_floor_um']):.6f}!={z_floor * lx:.6f}")

    trace = receipt.get("trace")
    if not isinstance(trace, list) or len(trace) == 0:
        return errs + ["empty_or_missing_trace"]

    # Group A: target-reached witnesses [trace[load_target][-1], (z_at_target_box - z_floor_box) * lx]
    z_at_target_box = receipt.get("z_at_target_box")
    t_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") == "load_target"]
    if not _is_finite_num(z_at_target_box):
        errs.append("missing_z_at_target_box")
    elif not t_rows:
        errs.append("missing_trace_load_target_rows")
    else:
        z_tgt_above_um = (float(z_at_target_box) - z_floor) * lx
        z_tr_tgt = float(t_rows[-1]["z_lid_um"])
        if abs(z_tr_tgt - z_tgt_above_um) > max(tol_um, 2e-4):
            errs.append(f"target_height_mismatch: trace={z_tr_tgt:.6f} vs (z_at_target-z_floor)*lx={z_tgt_above_um:.6f}")

    # Group B: hold-end witnesses [trace[hold_servo][-1], z_after_load_box, z_lid_load_target_um, voxel_load.vox_grid[2]*dx_um, npz.z_after_load]
    z_after = receipt.get("z_after_load_box")
    z_lid_um = receipt.get("z_lid_load_target_um")
    h_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") == "hold_servo"]
    if not (_is_finite_num(z_after) and _is_finite_num(z_lid_um)):
        errs.append("missing_hold_end_height_fields")
    else:
        z_end_above_um = (float(z_after) - z_floor) * lx
        if abs(float(z_lid_um) - z_end_above_um) > max(tol_um, 1e-4):
            errs.append(f"hold_end_z_lid_mismatch: z_lid_load_target_um={float(z_lid_um):.6f} vs (z_after-z_floor)*lx={z_end_above_um:.6f}")
        if not h_rows:
            errs.append("missing_trace_hold_servo_rows")
        else:
            z_tr_hold = float(h_rows[-1]["z_lid_um"])
            if abs(z_tr_hold - z_end_above_um) > max(tol_um, 2e-4):
                errs.append(f"hold_end_trace_mismatch: trace={z_tr_hold:.6f} vs (z_after-z_floor)*lx={z_end_above_um:.6f}")
        vl = receipt.get("voxel_load") or {}
        vg = vl.get("vox_grid")
        if isinstance(vg, list) and len(vg) == 3 and int(vg[2]) > 0:
            z_vox_um = float(vg[2]) * dx_um
            if abs(z_vox_um - z_end_above_um) > 0.5 * dx_um + 1e-3:
                errs.append(f"hold_end_voxel_mismatch: vox_grid[2]*dx_um={z_vox_um:.6f} vs {z_end_above_um:.6f}")
        if npz_z_after_load is not None:
            if abs(float(npz_z_after_load) * lx - float(z_after) * lx) > max(tol_um, 1e-4):
                errs.append(f"hold_end_npz_mismatch: npz={float(npz_z_after_load)*lx:.6f} vs receipt={float(z_after)*lx:.6f}")

    # Floor plane & penetration guard
    if npz_z_min_box is not None and float(npz_z_min_box) < z_floor - 0.6 * dx:
        errs.append(f"floor_penetration: z_min={float(npz_z_min_box):.6f} < z_floor-0.6dx={z_floor - 0.6*dx:.6f}")
    return errs


def validate_w1f_arm_receipt(
    receipt: dict[str, Any],
    *,
    npz_z_after_load: float | None = None,
    npz_z_min_box: float | None = None,
    npz_path: Path | None = None,
) -> list[str]:
    """Q7 + W1FV2-P2-01/P2-03 + W1F-TOOLS-P1-02/P2-01 fail-closed validation of a Wave 1F arm receipt."""
    errs: list[str] = []
    if not isinstance(receipt, dict):
        return ["invalid_receipt_type"]
    name = str(receipt.get("name", ""))
    spec = WAVE1F_REGISTERED_ARMS.get(name)
    if spec is None:
        return [f"unregistered_arm_name={name!r}"]

    c = WAVE1F_COMMON_SPEC
    if receipt.get("label") != WAVE1F_LABEL:
        errs.append("label_mismatch")
    for flag in ("physics_result", "stage3_go", "three_dimensional_go"):
        if receipt.get(flag) is not False:
            errs.append(f"{flag}_not_false")
    if receipt.get("dens_gen") != WAVE1F_DENS_GEN:
        errs.append("dens_gen_mismatch")
    if receipt.get("am_model") != c["am_model"]:
        errs.append(f"am_model_mismatch:{receipt.get('am_model')!r}")
    box = receipt.get("box_um")
    if not (isinstance(box, list) and len(box) == 3 and all(
        _is_finite_num(box[i]) and math.isclose(float(box[i]), float(exp), abs_tol=1e-9)
        for i, exp in enumerate((c["lx_um"], c["ly_um"], c["lz_um"]))
    )):
        errs.append(f"box_um_mismatch:{box!r}")
    if receipt.get("n_am") != c["n_am_target"]:
        errs.append(f"n_am_mismatch:{receipt.get('n_am')!r}")
    if receipt.get("n_se") != c["n_se_expected"]:
        errs.append(f"n_se_mismatch:{receipt.get('n_se')!r}")
    if not (_is_finite_num(receipt.get("target_gpa")) and math.isclose(float(receipt["target_gpa"]), c["target_gpa"], abs_tol=1e-9)):
        errs.append("target_gpa_mismatch")
    if not (_is_finite_num(receipt.get("damp_load_dev_zeta")) and math.isclose(float(receipt["damp_load_dev_zeta"]), c["damp_load_dev"], abs_tol=1e-12)):
        errs.append("damp_load_dev_mismatch")
    if not (_is_finite_num(receipt.get("damp_unload_zeta")) and math.isclose(float(receipt["damp_unload_zeta"]), c["damp_unload"], abs_tol=1e-12)):
        errs.append("damp_unload_mismatch")

    # Arm-specific role binding (W1F-TOOLS-P2-01)
    if receipt.get("cells_per_d_se") != spec["cells_per_d_se"]:
        errs.append(f"cells_mismatch:{receipt.get('cells_per_d_se')!r}!={spec['cells_per_d_se']}")
    if receipt.get("seed") != spec["seed"]:
        errs.append(f"seed_mismatch:{receipt.get('seed')!r}!={spec['seed']}")
    if not (_is_finite_num(receipt.get("mu_am_se")) and math.isclose(float(receipt["mu_am_se"]), spec["mu_am_se"], abs_tol=1e-12)):
        errs.append(f"mu_am_se_mismatch:{receipt.get('mu_am_se')!r}!={spec['mu_am_se']}")
    if not (_is_finite_num(receipt.get("platen_mach")) and math.isclose(float(receipt["platen_mach"]), spec["platen_mach"], abs_tol=1e-12)):
        errs.append(f"platen_mach_mismatch:{receipt.get('platen_mach')!r}!={spec['platen_mach']}")
    sh = receipt.get("grid_origin_shift_dx")
    if not (isinstance(sh, list) and len(sh) == 3 and all(
        _is_finite_num(sh[i]) and math.isclose(float(sh[i]), spec["grid_origin_shift_dx"][i], abs_tol=1e-9)
        for i in range(3)
    )):
        errs.append(f"grid_origin_shift_mismatch:{sh!r}!={spec['grid_origin_shift_dx']!r}")

    # v_wall <= 0.01% vs producer physical clock
    vw = receipt.get("v_wall")
    if not _is_finite_num(vw) or float(vw) <= 0.0:
        errs.append(f"invalid_v_wall:{vw!r}")
    else:
        vw_exp = _expected_v_wall_for_spec(spec)
        rel_vw = abs(_dec(vw) - _dec(vw_exp)) / _dec(vw_exp)
        if rel_vw > WAVE1F_THRESHOLDS["v_wall_rel_max"]:
            errs.append(f"v_wall_clock_mismatch:rel={float(rel_vw):.6f}>0.0001")

    # state_npz_sha256 binding
    npz_sha = receipt.get("state_npz_sha256")
    if not _is_hex64(npz_sha):
        errs.append(f"invalid_state_npz_sha256:{npz_sha!r}")
    elif npz_path is not None:
        if not Path(npz_path).is_file() or sha256_file(Path(npz_path)) != npz_sha:
            errs.append("state_npz_sha256_file_mismatch")

    # Completion rule (na) (PASS or RECONTACT_ONLY_INCOMPLETE)
    comp = classify_w1f_arm_completion(name, receipt)
    errs.extend(comp["tech_reasons"])

    # Nested voxel_load checks (producer L1472: se_grain_ids_valid is INSIDE voxel_load!)
    vl = receipt.get("voxel_load")
    if not isinstance(vl, dict):
        errs.append("missing_voxel_load")
    else:
        if vl.get("se_grain_ids_valid") is not True:
            errs.append("se_grain_ids_invalid")
        if int(vl.get("downsample_used", -1)) != 1:
            errs.append("voxel_downsample_not_1")
        if vl.get("fv_converged") is not True:
            errs.append("fv_not_converged")

    if spec["bc_mode"] == "w1f_v2":
        for k, want in WAVE1F_PINNED_SERVO.items():
            got = receipt.get(k)
            if isinstance(want, float):
                if not _is_finite_num(got) or not math.isclose(float(got), want, rel_tol=0.0, abs_tol=1e-12):
                    errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
            else:
                if got != want:
                    errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
        shift = spec["grid_origin_shift_dx"]
        if shift[2] != int(shift[2]):
            errs.append("non_integer_sz")
        k_exp = int(spec["cells_per_d_se"]) // 2 + int(shift[2])
        if receipt.get("floor_plane_k") != k_exp:
            errs.append(f"floor_plane_k_mismatch:{receipt.get('floor_plane_k')}!={k_exp}")
        if not (_is_finite_num(receipt.get("floor_plane_box")) and _is_finite_num(receipt.get("z_floor_box"))
                and math.isclose(float(receipt["floor_plane_box"]), float(receipt["z_floor_box"]), abs_tol=1e-9)):
            errs.append("floor_plane_box_vs_z_floor_box_mismatch")
        w_ext = receipt.get("w_ext_load")
        if not _is_finite_num(w_ext) or float(w_ext) <= 0.0:
            errs.append(f"invalid_w_ext_load={w_ext!r}")
        errs.extend(check_two_stage_servo_heights(receipt, npz_z_after_load=npz_z_after_load, npz_z_min_box=npz_z_min_box))
    else:
        if receipt.get("bc_fix_generation") not in (None, "", "legacy"):
            errs.append("arm0_not_legacy")
    return errs


# ---------------------------------------------------------------------------
# 3. Locked Evaluators: EVAL_W1F_QS, EVAL_W1F_GRID_SHIFT, EVAL_W1F_SEEDS (P2-02)
# ---------------------------------------------------------------------------

def _estimate_w_ext_hold_servo(rec: dict[str, Any]) -> float | None:
    """Estimate hold-servo lid work from trace[load_target] + trace[hold_servo] (exact producer L4971 units)."""
    trace = rec.get("trace")
    box = rec.get("box_um")
    if not (isinstance(trace, list) and isinstance(box, list) and len(box) == 3 and _is_finite_num(box[0]) and _is_finite_num(box[1])):
        return None
    lx, ly = float(box[0]), float(box[1])
    if lx <= 0.0:
        return None
    box_area = ly / lx
    t_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") == "load_target" and _is_finite_num(r.get("z_lid_um"))]
    h_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") == "hold_servo" and _is_finite_num(r.get("z_lid_um")) and _is_finite_num(r.get("p_top_gpa"))]
    if not h_rows:
        return None
    z_prev_um = float(t_rows[-1]["z_lid_um"]) if t_rows else float(h_rows[0]["z_lid_um"])
    w_hold = 0.0
    for r in h_rows:
        z_cur_um = float(r["z_lid_um"])
        dz_box = (z_prev_um - z_cur_um) / lx
        w_hold += float(r["p_top_gpa"]) * box_area * dz_box
        z_prev_um = z_cur_um
    return float(w_hold)


def _check_arm_mechanical(rec: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """W1FV2-P2-02 + P2-03: <15% target pressure on at_target & hold_last25 (top & bot) + KE/W_ext < 0.01."""
    fails: list[str] = []
    if not _is_finite_num(rec.get("target_gpa")) or float(rec["target_gpa"]) <= 0.0:
        return ["missing_target_gpa"], {"p_target_rel_devs": {}, "w_ext_hold_over_load": None, "hold_servo_max_abs_v_over_vslow": None}
    target = _dec(rec["target_gpa"])
    p_tol = WAVE1F_THRESHOLDS["target_pressure_rel_max"]
    ke_tol = WAVE1F_THRESHOLDS["ke_over_wext_max"]
    if not rec.get("reached_target"):
        fails.append("did_not_reach_target")
    p_devs = {}
    for key in ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa"):
        val = rec.get(key)
        if not _is_finite_num(val):
            fails.append(f"missing_{key}")
            continue
        rel = abs(_dec(val) - target) / target
        p_devs[key] = float(rel)
        if not (rel < p_tol):
            fails.append(f"{key}_rel={float(rel):.5f}>=0.15")
    for kkey in ("ke_am_over_wext_target", "ke_se_over_wext_target"):
        kv = rec.get(kkey)
        if not _is_finite_num(kv) or not (Decimal("0") <= _dec(kv) < ke_tol):
            fails.append(f"{kkey}={kv!r}")
    w_ext = float(rec["w_ext_load"]) if _is_finite_num(rec.get("w_ext_load")) else 0.0
    w_hold = _estimate_w_ext_hold_servo(rec)
    qc = {
        "p_target_rel_devs": p_devs,
        "w_ext_hold_est": w_hold,
        "w_ext_hold_over_load": (w_hold / w_ext) if (w_hold is not None and w_ext > 0.0) else None,
        "hold_servo_max_abs_v_over_vslow": rec.get("hold_servo_max_abs_v_over_vslow"),
    }
    return fails, qc


def _pair_pressure_parity(rec_a: dict[str, Any], rec_b: dict[str, Any], *, prefix: str = "") -> tuple[list[str], dict[str, float]]:
    """W1FV2-P2-02: Pair pressure parity < 10% (p_top, p_bot, p_mean) with denominator locked to target_gpa."""
    if not (_is_finite_num(rec_a.get("target_gpa")) and float(rec_a["target_gpa"]) > 0.0):
        return [f"{prefix}missing_target_gpa"], {}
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
        va, vb = rec_a.get(key), rec_b.get(key)
        if not (_is_finite_num(va) and _is_finite_num(vb)):
            fails.append(f"{prefix}missing_{key}")
            continue
        rel = abs(_dec(va) - _dec(vb)) / target
        out[tag] = float(rel)
        if not (rel < tol):
            fails.append(f"{prefix}{tag}={float(rel):.5f}>=0.10")
    # p_mean parity for both at_target and hold_last25
    for k_top, k_bot, tag in (
        ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_mean_at_target_rel_target"),
        ("p_top_hold_last25_gpa", "p_bot_hold_last25_gpa", "p_mean_hold_last25_rel_target"),
    ):
        if all(_is_finite_num(r.get(k)) for r in (rec_a, rec_b) for k in (k_top, k_bot)):
            ma = (_dec(rec_a[k_top]) + _dec(rec_a[k_bot])) / Decimal("2")
            mb = (_dec(rec_b[k_top]) + _dec(rec_b[k_bot])) / Decimal("2")
            rel = abs(ma - mb) / target
            out[tag] = float(rel)
            if not (rel < tol):
                fails.append(f"{prefix}{tag}={float(rel):.5f}>=0.10")
    return fails, out


def _tau2_pair_rel(rec_a: dict[str, Any], rec_b: dict[str, Any], tol: Decimal, *, prefix: str = "") -> tuple[list[str], list[str], float | None]:
    tech: list[str] = []
    trans: list[str] = []
    ta = rec_a.get("tau2_geom16") or {}
    tb = rec_b.get("tau2_geom16") or {}
    for lbl, t in (("A", ta), ("B", tb)):
        if t.get("status") == "TECH_ERROR":
            tech.append(f"{prefix}tau2_{lbl}_TECH_ERROR")
        elif t.get("status") != "OK" or not _is_finite_num(t.get("tau2_geom16")):
            trans.append(f"{prefix}tau2_{lbl}_non_percolating_HOLD")
    if tech or trans:
        return tech, trans, None
    va, vb = _dec(ta["tau2_geom16"]), _dec(tb["tau2_geom16"])
    rel = abs(va - vb) / max(va, vb)
    if not (rel < tol):
        trans.append(f"{prefix}rel_tau2_geom16={float(rel):.5f}>={float(tol)}")
    return tech, trans, float(rel)


def _npz_floor_check_kwargs(npz_path: Path | None) -> dict[str, Any]:
    """Extract z_after_load and min(se_pts_load[:, 2]) from a state .npz for CLI floor-penetration validation (W1F-TOOLS2-P3-01)."""
    if npz_path is None:
        return {}
    p = Path(npz_path)
    if not p.is_file():
        return {"npz_path": p}
    with np.load(p, allow_pickle=False) as z:
        z_after = float(z["z_after_load"][0]) if "z_after_load" in z.files else None
        z_min = float(np.min(z["se_pts_load"][:, 2])) if ("se_pts_load" in z.files and z["se_pts_load"].size > 0) else None
    return {"npz_z_after_load": z_after, "npz_z_min_box": z_min, "npz_path": p}


def evaluate_w1f_qs(
    arm1: dict[str, Any],
    arm2: dict[str, Any],
    *,
    arm1_npz: Path | None = None,
    arm2_npz: Path | None = None,
) -> dict[str, Any]:
    """EVAL_W1F_QS (arm 1 vs arm 2) enforcing locked keys, role names, KE reduction ratio (<3.0), p_mean, and rule (na)."""
    tech = (
        validate_w1f_arm_receipt(arm1, **_npz_floor_check_kwargs(arm1_npz))
        + validate_w1f_arm_receipt(arm2, **_npz_floor_check_kwargs(arm2_npz))
    )
    mech: list[str] = []
    trans: list[str] = []
    c1 = classify_w1f_arm_completion("arm1", arm1)
    c2 = classify_w1f_arm_completion("arm2", arm2)

    if arm1.get("name") != "w1f_m3_mu25_v0025_8c_s101":
        tech.append(f"qs_arm1_name_mismatch:{arm1.get('name')}")
    if arm2.get("name") != "w1f_m3_mu25_v00125_8c_s101":
        tech.append(f"qs_arm2_name_mismatch:{arm2.get('name')}")

    if arm1.get("pack_sha256") != arm2.get("pack_sha256"):
        tech.append("qs_pack_sha256_mismatch")

    v_ratio = vs_ratio = th_rel = None
    if all(_is_finite_num(r.get("v_wall")) and float(r["v_wall"]) > 0.0 for r in (arm1, arm2)):
        v_ratio_d = _dec(arm2["v_wall"]) / _dec(arm1["v_wall"])
        v_ratio = float(v_ratio_d)
        if not (WAVE1F_THRESHOLDS["qs_v_ratio_lo"] <= v_ratio_d <= WAVE1F_THRESHOLDS["qs_v_ratio_hi"]):
            tech.append(f"v_wall_ratio={v_ratio:.6f}")
    else:
        tech.append("missing_v_wall")

    if all(_is_finite_num(r.get("lid_v_slow")) and float(r["lid_v_slow"]) > 0.0 for r in (arm1, arm2)):
        vs_ratio_d = _dec(arm2["lid_v_slow"]) / _dec(arm1["lid_v_slow"])
        vs_ratio = float(vs_ratio_d)
        if not (WAVE1F_THRESHOLDS["qs_v_ratio_lo"] <= vs_ratio_d <= WAVE1F_THRESHOLDS["qs_v_ratio_hi"]):
            tech.append(f"v_slow_ratio={vs_ratio:.6f}")
    else:
        tech.append("missing_lid_v_slow")

    if all(_is_finite_num(r.get("t_hold_phys")) and float(r["t_hold_phys"]) > 0.0 for r in (arm1, arm2)):
        th_rel_d = abs(_dec(arm1["t_hold_phys"]) - _dec(arm2["t_hold_phys"])) / _dec(arm1["t_hold_phys"])
        th_rel = float(th_rel_d)
        if th_rel_d > WAVE1F_THRESHOLDS["qs_t_hold_rel_max"]:
            tech.append(f"t_hold_phys_rel={th_rel:.6f}>0.005")
    else:
        tech.append("missing_t_hold_phys")

    m1, qc1 = _check_arm_mechanical(arm1)
    m2, qc2 = _check_arm_mechanical(arm2)
    mech.extend([f"arm1:{x}" for x in m1] + [f"arm2:{x}" for x in m2])
    pf, ppar = _pair_pressure_parity(arm1, arm2)
    mech.extend(pf)

    pk = WAVE1F_GATE_KEYS["phi_primary"]
    fk = WAVE1F_GATE_KEYS["f_am_primary"]
    d_phi = d_fam = None
    if _is_finite_num(arm1.get(pk)) and _is_finite_num(arm2.get(pk)):
        d_phi_d = abs(_dec(arm1[pk]) - _dec(arm2[pk]))
        d_phi = float(d_phi_d)
        if not (d_phi_d < WAVE1F_THRESHOLDS["qs_d_phi"]):
            mech.append(f"d_phi_def_load={d_phi:.6f}>=0.01")
    else:
        tech.append(f"missing_{pk}")

    if _is_finite_num(arm1.get(fk)) and _is_finite_num(arm2.get(fk)):
        d_fam_d = abs(_dec(arm1[fk]) - _dec(arm2[fk]))
        d_fam = float(d_fam_d)
        if not (d_fam_d < WAVE1F_THRESHOLDS["qs_d_f_am"]):
            mech.append(f"d_f_am_hold_end={d_fam:.6f}>=0.05")
    else:
        tech.append(f"missing_{fk}")

    # KE reduction ratio & speed exponent (Wave 1E L128/L827 & prereg §3-1: flag sliding_mixed if ratio < 3.0; W1F-TOOLS2-P1-02)
    ke_am_ratio = ke_se_ratio = ke_am_exp = ke_se_exp = None
    if _is_finite_num(arm1.get("ke_am_over_wext_target")) and _is_finite_num(arm2.get("ke_am_over_wext_target")) and float(arm2["ke_am_over_wext_target"]) > 0.0:
        ke_am_ratio = float(arm1["ke_am_over_wext_target"]) / float(arm2["ke_am_over_wext_target"])
        ke_am_exp = math.log2(ke_am_ratio) if ke_am_ratio > 0.0 else None
    if _is_finite_num(arm1.get("ke_se_over_wext_target")) and _is_finite_num(arm2.get("ke_se_over_wext_target")) and float(arm2["ke_se_over_wext_target"]) > 0.0:
        ke_se_ratio = float(arm1["ke_se_over_wext_target"]) / float(arm2["ke_se_over_wext_target"])
        ke_se_exp = math.log2(ke_se_ratio) if ke_se_ratio > 0.0 else None
    sliding_flag = bool((ke_am_ratio is not None and ke_am_ratio < 3.0) or (ke_se_ratio is not None and ke_se_ratio < 3.0))

    t_tech, t_trans, rel_t2 = _tau2_pair_rel(arm1, arm2, WAVE1F_THRESHOLDS["qs_rel_tau2"])
    tech.extend(t_tech)
    trans.extend(t_trans)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    sec_phi = float(abs(_dec(arm1["phi_at_target"]) - _dec(arm2["phi_at_target"]))) if all(_is_finite_num(r.get("phi_at_target")) for r in (arm1, arm2)) else None
    sec_fam = float(abs(_dec(arm1["f_am_top_at_target"]) - _dec(arm2["f_am_top_at_target"]))) if all(_is_finite_num(r.get("f_am_top_at_target")) for r in (arm1, arm2)) else None

    return {
        "gate": "EVAL_W1F_QS",
        "label": WAVE1F_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "completion_class": {"arm1": c1["completion_class"], "arm2": c2["completion_class"]},
        "unload_side_status": {"arm1": c1["unload_side_status"], "arm2": c2["unload_side_status"]},
        "auto_rerun_on_recontact": False,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "primary": {
            "d_phi_deformed_j_load": d_phi,
            "d_f_am_top_hold_end": d_fam,
            "rel_tau2_geom16": rel_t2,
            "v_wall_ratio": v_ratio,
            "v_slow_ratio": vs_ratio,
            "t_hold_phys_rel_diff": th_rel,
            "ke_am_reduction_ratio": ke_am_ratio,
            "ke_se_reduction_ratio": ke_se_ratio,
            "ke_am_speed_exponent": ke_am_exp,
            "ke_se_speed_exponent": ke_se_exp,
            "ke_sliding_mixed_flag": sliding_flag,
        },
        "secondary": {"phi_at_target_diff": sec_phi, "f_am_top_at_target_diff": sec_fam},
        "pair_pressure_parity": ppar,
        "qc": {"arm1": qc1, "arm2": qc2},
    }


def evaluate_w1f_grid_shift(
    arm1_8c: dict[str, Any],
    arm3_10c: dict[str, Any],
    arm4_shxy: dict[str, Any],
    *,
    arm7_6c: dict[str, Any] | None = None,
    arm1_npz: Path | None = None,
    arm3_npz: Path | None = None,
    arm4_npz: Path | None = None,
    arm7_npz: Path | None = None,
) -> dict[str, Any]:
    """EVAL_W1F_GRID_SHIFT: 8c->10c refinement (1 vs 3), 0.125 xy shift (1 vs 4), and optional report-only 6c R (7)."""
    tech = (
        validate_w1f_arm_receipt(arm1_8c, **_npz_floor_check_kwargs(arm1_npz))
        + validate_w1f_arm_receipt(arm3_10c, **_npz_floor_check_kwargs(arm3_npz))
        + validate_w1f_arm_receipt(arm4_shxy, **_npz_floor_check_kwargs(arm4_npz))
    )
    mech: list[str] = []
    trans: list[str] = []

    if arm1_8c.get("name") != "w1f_m3_mu25_v0025_8c_s101":
        tech.append(f"grid_shift_arm1_name_mismatch:{arm1_8c.get('name')}")
    if arm3_10c.get("name") != "w1f_m3_mu25_v0025_10c_s101":
        tech.append(f"grid_shift_arm3_name_mismatch:{arm3_10c.get('name')}")
    if arm4_shxy.get("name") != "w1f_m3_mu25_v0025_8c_shxy":
        tech.append(f"grid_shift_arm4_name_mismatch:{arm4_shxy.get('name')}")
    if arm7_6c is not None:
        if arm7_6c.get("name") != "w1f_m3_mu25_v0025_6c_s101":
            tech.append(f"grid_shift_arm7_name_mismatch:{arm7_6c.get('name')}")
        tech.extend([f"arm7:{e}" for e in validate_w1f_arm_receipt(arm7_6c, **_npz_floor_check_kwargs(arm7_npz))])

    if arm1_8c.get("pack_sha256") != arm3_10c.get("pack_sha256"):
        tech.append("ref_pack_sha256_mismatch")
    if arm1_8c.get("pack_sha256") != arm4_shxy.get("pack_sha256"):
        tech.append("shift_pack_sha256_mismatch")

    for tag, r in (("arm1", arm1_8c), ("arm3", arm3_10c), ("arm4", arm4_shxy)):
        mf, _ = _check_arm_mechanical(r)
        mech.extend([f"{tag}:{x}" for x in mf])

    pf_ref, ppar_ref = _pair_pressure_parity(arm1_8c, arm3_10c, prefix="ref:")
    pf_sh, ppar_sh = _pair_pressure_parity(arm1_8c, arm4_shxy, prefix="shift:")
    mech.extend(pf_ref + pf_sh)

    pk, fk = WAVE1F_GATE_KEYS["phi_primary"], WAVE1F_GATE_KEYS["f_am_primary"]
    ref_d_phi = ref_d_fam = sh_d_phi = sh_d_fam = None
    if all(_is_finite_num(r.get(pk)) for r in (arm1_8c, arm3_10c, arm4_shxy)):
        ref_d_phi_d = abs(_dec(arm1_8c[pk]) - _dec(arm3_10c[pk]))
        sh_d_phi_d = abs(_dec(arm1_8c[pk]) - _dec(arm4_shxy[pk]))
        ref_d_phi, sh_d_phi = float(ref_d_phi_d), float(sh_d_phi_d)
        if not (ref_d_phi_d < WAVE1F_THRESHOLDS["ref_d_phi"]):
            mech.append(f"ref_d_phi={ref_d_phi:.6f}>=0.01")
        if not (sh_d_phi_d < WAVE1F_THRESHOLDS["shift_d_phi"]):
            mech.append(f"shift_d_phi={sh_d_phi:.6f}>=0.005")
    else:
        tech.append(f"missing_{pk}")

    if all(_is_finite_num(r.get(fk)) for r in (arm1_8c, arm3_10c, arm4_shxy)):
        ref_d_fam_d = abs(_dec(arm1_8c[fk]) - _dec(arm3_10c[fk]))
        sh_d_fam_d = abs(_dec(arm1_8c[fk]) - _dec(arm4_shxy[fk]))
        ref_d_fam, sh_d_fam = float(ref_d_fam_d), float(sh_d_fam_d)
        if not (ref_d_fam_d < WAVE1F_THRESHOLDS["ref_d_f_am"]):
            mech.append(f"ref_d_f_am={ref_d_fam:.6f}>=0.05")
        if not (sh_d_fam_d < WAVE1F_THRESHOLDS["shift_d_f_am"]):
            mech.append(f"shift_d_f_am={sh_d_fam:.6f}>=0.03")
    else:
        tech.append(f"missing_{fk}")

    tt_r, tr_r, rel_t2_ref = _tau2_pair_rel(arm1_8c, arm3_10c, WAVE1F_THRESHOLDS["ref_rel_tau2"], prefix="ref:")
    tt_s, tr_s, rel_t2_sh = _tau2_pair_rel(arm1_8c, arm4_shxy, WAVE1F_THRESHOLDS["shift_rel_tau2"], prefix="shift:")
    tech.extend(tt_r + tt_s)
    trans.extend(tr_r + tr_s)

    # Diagnostic 8c dx shift flag (report-only; note sz==0.0 so no floor offset!)
    dh_over_dx8 = None
    shift_dx_diag_flag = False
    if all(_is_finite_num(r.get("z_lid_load_target_um")) for r in (arm1_8c, arm4_shxy)) and _is_finite_num(arm1_8c.get("dx_um")):
        dh_over_dx8 = abs(float(arm1_8c["z_lid_load_target_um"]) - float(arm4_shxy["z_lid_load_target_um"])) / float(arm1_8c["dx_um"])
        if sh_d_phi is not None and sh_d_phi >= 0.005 and 0.35 <= dh_over_dx8 <= 0.65:
            shift_dx_diag_flag = True

    # Report-only 6c -> 8c -> 10c increment ratio R (ungated!)
    report_6c_r: dict[str, float | None] = {}
    if arm7_6c is not None:
        for k in (pk, fk):
            if all(_is_finite_num(r.get(k)) for r in (arm7_6c, arm1_8c, arm3_10c)):
                d68 = abs(float(arm1_8c[k]) - float(arm7_6c[k]))
                d810 = abs(float(arm3_10c[k]) - float(arm1_8c[k]))
                report_6c_r[k] = (d68 / d810) if d810 > 0.0 else None
        t6 = (arm7_6c.get("tau2_geom16") or {}).get("tau2_geom16")
        t8 = (arm1_8c.get("tau2_geom16") or {}).get("tau2_geom16")
        t10 = (arm3_10c.get("tau2_geom16") or {}).get("tau2_geom16")
        if all(_is_finite_num(v) for v in (t6, t8, t10)):
            d68_t = abs(float(t8) - float(t6))
            d810_t = abs(float(t10) - float(t8))
            report_6c_r["tau2_geom16"] = (d68_t / d810_t) if d810_t > 0.0 else None

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "gate": "EVAL_W1F_GRID_SHIFT",
        "label": WAVE1F_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "refinement": {"d_phi_deformed_j_load": ref_d_phi, "d_f_am_top_hold_end": ref_d_fam, "rel_tau2_geom16": rel_t2_ref, "pair_pressure_parity": ppar_ref},
        "shift_xy_0125": {
            "d_phi_deformed_j_load": sh_d_phi,
            "d_f_am_top_hold_end": sh_d_fam,
            "rel_tau2_geom16": rel_t2_sh,
            "pair_pressure_parity": ppar_sh,
            "abs_dh_over_dx8": dh_over_dx8,
            "shift_dx_diag_flag": shift_dx_diag_flag,
            "note": "sz=0.0 (no floor-window offset; z_alignment_tested=False)",
        },
        "report_only_6c_R": report_6c_r,
    }


def evaluate_w1f_seeds(
    arm1_s101: dict[str, Any],
    arm5_s202: dict[str, Any],
    arm6_s303: dict[str, Any],
    *,
    arm_npzs: tuple[Path | None, Path | None, Path | None] = (None, None, None),
) -> dict[str, Any]:
    """EVAL_W1F_SEEDS (arms 1, 5, 6): 3 distinct seeds & packs, role-name binding, pairwise pressure parity (<10% target_gpa), mean/SD/CV%/log-tau2."""
    arms = (arm1_s101, arm5_s202, arm6_s303)
    expected_names = ("w1f_m3_mu25_v0025_8c_s101", "w1f_m3_mu25_v0025_8c_s202", "w1f_m3_mu25_v0025_8c_s303")
    tech: list[str] = []
    mech: list[str] = []
    trans: list[str] = []
    for idx, (r, exp_nm, npz_p) in enumerate(zip(arms, expected_names, arm_npzs), 1):
        if r.get("name") != exp_nm:
            tech.append(f"s{idx}:seed_arm_name_mismatch:{r.get('name')}!={exp_nm}")
        tech.extend([f"s{idx}:{e}" for e in validate_w1f_arm_receipt(r, **_npz_floor_check_kwargs(npz_p))])
        mf, _ = _check_arm_mechanical(r)
        mech.extend([f"s{idx}:{e}" for e in mf])

    seeds = {r.get("seed") for r in arms}
    packs = {r.get("pack_sha256") for r in arms if _is_hex64(r.get("pack_sha256"))}
    if seeds != {101, 202, 303}:
        tech.append(f"seeds_not_101_202_303:{sorted(str(s) for s in seeds)}")
    if len(packs) != 3:
        tech.append(f"packs_not_3_distinct:{len(packs)}")

    pair_parities: dict[str, Any] = {}
    for (i, a), (j, b) in (((1, arm1_s101), (5, arm5_s202)), ((1, arm1_s101), (6, arm6_s303)), ((5, arm5_s202), (6, arm6_s303))):
        pf, ppar = _pair_pressure_parity(a, b, prefix=f"p{i}_{j}:")
        mech.extend(pf)
        pair_parities[f"arm{i}_arm{j}"] = ppar

    def _stats(vals: list[float]) -> dict[str, float]:
        arr = np.asarray(vals, dtype=float)
        m = float(np.mean(arr))
        sd = float(np.std(arr, ddof=1))
        return {"mean": m, "sd": sd, "cv_pct": (100.0 * sd / abs(m)) if abs(m) > 0.0 else 0.0}

    stats: dict[str, Any] = {}
    for k in ("phi_deformed_j_load", "phi_at_target", "f_am_top_hold_end", "f_am_top_at_target", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa"):
        if all(_is_finite_num(r.get(k)) for r in arms):
            stats[k] = _stats([float(r[k]) for r in arms])
        else:
            tech.append(f"missing_seed_metric:{k}")

    t2_vals: list[float] = []
    for idx, r in enumerate(arms, 1):
        t = r.get("tau2_geom16") or {}
        if t.get("status") == "TECH_ERROR":
            tech.append(f"s{idx}:tau2_TECH_ERROR")
        elif t.get("status") != "OK" or not _is_finite_num(t.get("tau2_geom16")) or float(t["tau2_geom16"]) <= 0.0:
            trans.append(f"s{idx}:tau2_non_percolating_HOLD")
        else:
            t2_vals.append(float(t["tau2_geom16"]))
    if len(t2_vals) == 3:
        stats["tau2_geom16"] = _stats(t2_vals)
        logs = [math.log(v) for v in t2_vals]
        lm = float(np.mean(logs))
        lsd = float(np.std(logs, ddof=1))
        stats["tau2_log_mean"] = lm
        stats["tau2_log_sd"] = lsd
        stats["tau2_geom_mean"] = math.exp(lm)
        stats["tau2_geom_sd_factor"] = math.exp(lsd)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "gate": "EVAL_W1F_SEEDS",
        "label": WAVE1F_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "n_distinct_packs": len(packs),
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "pair_pressure_parities": pair_parities,
        "stats": stats,
    }


# ---------------------------------------------------------------------------
# 4. Split lid_spikes + M6 (W1FV2-P2-04 + W1F-TOOLS-P2-03 boundary conservation)
# ---------------------------------------------------------------------------

def _binom_tail_ge(n: int, k: int, p: float = 0.25) -> float:
    if n <= 0 or k <= 0:
        return 1.0
    if k > n:
        return 0.0
    return float(sum(math.comb(n, j) * (p ** j) * ((1.0 - p) ** (n - j)) for j in range(k, n + 1)))


def _summarize_transitions_and_m6(
    transitions: list[tuple[float, float]],
    *,
    n_perm: int,
    rng: np.random.Generator,
) -> dict[str, Any]:
    if not transitions:
        empty = {"n": 0, "quarters": [0, 0, 0, 0], "q0_tail": 1.0, "any_q_bonf": 1.0, "m6_R": 0.0, "m6_perm_p": 1.0}
        return {"n_transitions": 0, "max_dpt_mpa": 0.0, "ge_4mpa": dict(empty), "ge_8mpa": dict(empty), "ge_12mpa": dict(empty)}
    dpts_arr = np.asarray([t[0] for t in transitions], dtype=float)
    ph_arr = np.asarray([t[1] for t in transitions], dtype=float)
    theta_all = 2.0 * math.pi * ph_arr
    out: dict[str, Any] = {"n_transitions": len(transitions), "max_dpt_mpa": round(float(np.max(dpts_arr)), 4)}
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
    """W1FV2-P2-04 + W1F-TOOLS-P2-03: Compute ALL transitions first, then partition so s1 + s2_tr + s2_st == all_load."""
    load_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") in ("load", "load_target")]
    rng = np.random.default_rng(int(rng_seed))
    all_tr: list[tuple[float, float, int]] = []
    for i in range(1, len(load_rows)):
        dpt_mpa = (float(load_rows[i]["p_top_gpa"]) - float(load_rows[i - 1]["p_top_gpa"])) * 1000.0
        ph = (float(load_rows[i]["z_lid_um"]) / float(dx_um)) % 1.0
        all_tr.append((dpt_mpa, ph, int(load_rows[i]["step"])))

    if latch_step is None:
        s1_tr = [(d, p) for d, p, _ in all_tr]
        s2_tr_list: list[tuple[float, float]] = []
        s2_st_list: list[tuple[float, float]] = []
    else:
        ls = int(latch_step)
        s1_tr = [(d, p) for d, p, st in all_tr if st <= ls]
        s2_all = [(d, p) for d, p, st in all_tr if st > ls]
        s2_tr_list = s2_all[: int(transient_frames)]
        s2_st_list = s2_all[int(transient_frames):]
    return {
        "role": "diagnostic_only",
        "latch_step": latch_step,
        "transient_frames": int(transient_frames),
        "all_load": _summarize_transitions_and_m6([(d, p) for d, p, _ in all_tr], n_perm=n_perm, rng=rng),
        "stage1": _summarize_transitions_and_m6(s1_tr, n_perm=n_perm, rng=rng),
        "stage2_transient": _summarize_transitions_and_m6(s2_tr_list, n_perm=n_perm, rng=rng),
        "stage2_steady": _summarize_transitions_and_m6(s2_st_list, n_perm=n_perm, rng=rng),
    }


# ---------------------------------------------------------------------------
# 5. 16-Offset tau2_geom16 & C1R Roll Self-Check (W1F-TOOLS-P1-03 + P2-02)
# ---------------------------------------------------------------------------

def aggregate_tau2_geom16(offset_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate 16 (x,y)-offset compute_voxel_metrics_and_tau2 outputs fail-closed using canonical sigma_se_rel_fv."""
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
    for idx, r in enumerate(offset_rows):
        if not _is_finite_num(r.get("sigma_se_rel_fv")):
            return {
                "status": "TECH_ERROR",
                "reason": f"missing_sigma_se_rel_fv_at_offset_{idx}",
                "n_offsets": 16,
                "n_converged": n_conv,
                "tau2_geom16": None,
            }
    n_perc = sum(
        1
        for r in offset_rows
        if r.get("se_percolating") is True
        and float(r["sigma_se_rel_fv"]) > 0.0
        and _is_finite_num(r.get("tau2_bulk_fv"))
        and float(r["tau2_bulk_fv"]) > 0.0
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
    mean_sig = math.fsum(float(r["sigma_se_rel_fv"]) for r in offset_rows) / 16.0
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


def _shift_xy_box(pts: np.ndarray, ox_dx: float, oy_dx: float, dx: float, ly_over_lx: float) -> np.ndarray:
    arr = np.asarray(pts, dtype=np.float64).copy()
    if arr.size == 0:
        return arr
    arr[:, 0] = (arr[:, 0] + float(ox_dx) * float(dx)) % 1.0
    arr[:, 1] = (arr[:, 1] + float(oy_dx) * float(dx)) % float(ly_over_lx)
    return arr


def run_tau2_geom16_from_npz(
    npz_path: Path,
    *,
    state: str = "load",
    r_gb: float = 0.0,
    run_c1r: bool = False,
) -> dict[str, Any]:
    """Real .npz -> 16-offset bm.compute_voxel_metrics_and_tau2() + optional C1R (1,1) roll check (P2-02)."""
    bm = _import_producer()
    with np.load(Path(npz_path), allow_pickle=False) as z:
        se_pts = np.asarray(z["se_pts_load" if state == "load" else "se_pts_ul"], dtype=np.float64)
        se_gids = np.asarray(z["se_gids"], dtype=np.int64)
        am_c = np.asarray(z["am_centers_load_box" if state == "load" else "am_centers_ul_box"], dtype=np.float64)
        am_r = np.asarray(z["am_radii_box"], dtype=np.float64)
        am_key = "am_pts_load" if state == "load" else "am_pts_ul"
        am_pts = np.asarray(z[am_key], dtype=np.float64) if am_key in z.files else None
        am_gids = np.asarray(z["am_gids"], dtype=np.int64) if "am_gids" in z.files else None
        z_floor = float(z["z_floor_box"][0])
        lx_um = float(z["lx_um"][0])
        ly_um = float(z["ly_um"][0])
        nx = int(z["nx"][0])
        ny = int(z["ny"][0])
        dx = float(z["dx"][0])
        pvol_se = float(z["pvol_se_box"][0])
        pvol_am = float(z["pvol_am_box"][0]) if "pvol_am_box" in z.files else 0.0
        z_top = float(z["z_after_load"][0]) if state == "load" else (z_floor + float(z["z_bed_ul_um"][0]) / lx_um)

    ly_over_lx = ly_um / lx_um
    rows: list[dict[str, Any]] = []
    for ox, oy in TAU2_16_OFFSETS:
        sp = _shift_xy_box(se_pts, ox, oy, dx, ly_over_lx)
        ac = _shift_xy_box(am_c, ox, oy, dx, ly_over_lx)
        ap = _shift_xy_box(am_pts, ox, oy, dx, ly_over_lx) if am_pts is not None else None
        row = bm.compute_voxel_metrics_and_tau2(
            se_pts_box=sp,
            am_centers_box=ac,
            am_radii_box=am_r,
            nx=nx,
            ny=ny,
            z_floor_box=z_floor,
            z_top_box=z_top,
            lx_um=lx_um,
            ly_um=ly_um,
            downsample=1,
            am_pts_box=ap,
            am_gids=am_gids,
            r_gb=float(r_gb),
            se_grain_ids_pts=se_gids,
            pvol_se_box=pvol_se,
            pvol_am_box=pvol_am,
        )
        rows.append(row)

    agg = aggregate_tau2_geom16(rows)
    agg["state"] = state
    agg["r_gb"] = float(r_gb)
    agg["offsets"] = [
        {
            "ox_dx": ox,
            "oy_dx": oy,
            "tau2_bulk_fv": r.get("tau2_bulk_fv"),
            "sigma_se_rel_fv": r.get("sigma_se_rel_fv"),
            "phi_se_voxel": r.get("phi_se_voxel"),
            "se_percolating": r.get("se_percolating"),
            "fv_converged": r.get("fv_converged"),
        }
        for (ox, oy), r in zip(TAU2_16_OFFSETS, rows)
    ]
    if run_c1r:
        sp1 = _shift_xy_box(se_pts, 1.0, 1.0, dx, ly_over_lx)
        ac1 = _shift_xy_box(am_c, 1.0, 1.0, dx, ly_over_lx)
        ap1 = _shift_xy_box(am_pts, 1.0, 1.0, dx, ly_over_lx) if am_pts is not None else None
        r_roll = bm.compute_voxel_metrics_and_tau2(
            se_pts_box=sp1,
            am_centers_box=ac1,
            am_radii_box=am_r,
            nx=nx,
            ny=ny,
            z_floor_box=z_floor,
            z_top_box=z_top,
            lx_um=lx_um,
            ly_um=ly_um,
            downsample=1,
            am_pts_box=ap1,
            am_gids=am_gids,
            r_gb=float(r_gb),
            se_grain_ids_pts=se_gids,
            pvol_se_box=pvol_se,
            pvol_am_box=pvol_am,
        )
        if rows[0].get("se_percolating") and r_roll.get("se_percolating") and rows[0].get("fv_converged") and r_roll.get("fv_converged"):
            agg["c1r_roll"] = evaluate_c1r_roll(
                float(rows[0]["tau2_bulk_fv"]),
                float(r_roll["tau2_bulk_fv"]),
                float(rows[0]["phi_se_voxel"]),
                float(r_roll["phi_se_voxel"]),
            )
        elif not rows[0].get("se_percolating") or not r_roll.get("se_percolating"):
            agg["c1r_roll"] = {"status": "SCIENTIFIC_HOLD_NON_PERCOLATING", "reason": "c1r_non_percolating"}
        else:
            agg["c1r_roll"] = {"status": "TECH_ERROR", "reason": "c1r_fv_unconverged"}
    return agg


# ---------------------------------------------------------------------------
# 6. Layer 2 Coverage & Interface Post-Processing (P1-04, P2-02, P3-01)
# ---------------------------------------------------------------------------

def analytic_sphere_cap_coverage(r_am: float, r_se: float, dist: float) -> float:
    """T1: Exact spherical-cap fraction of AM sphere (radius r_am) overlapped by SE sphere (radius r_se) at distance dist."""
    ra, rs, d = float(r_am), float(r_se), float(dist)
    if d >= ra + rs or ra <= 0.0:
        return 0.0
    if d <= abs(ra - rs):
        return 1.0 if rs >= ra else 0.0
    cos_th = (d * d + ra * ra - rs * rs) / (2.0 * d * ra)
    cos_th = max(-1.0, min(1.0, cos_th))
    return 0.5 * (1.0 - cos_th)


def _axis_pair_slices(arr: np.ndarray, axis: int, step: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Axis-general non-periodic slicing for axis in (0, 1, 2) and step in (+1, -1) (W1F-TOOLS-P1-04b)."""
    sl_lo = [slice(None), slice(None), slice(None)]
    sl_hi = [slice(None), slice(None), slice(None)]
    sl_bd = [slice(None), slice(None), slice(None)]
    sl_lo[axis] = slice(None, -1)
    sl_hi[axis] = slice(1, None)
    if step == +1:
        sl_bd[axis] = -1
        return arr[tuple(sl_lo)], arr[tuple(sl_hi)], arr[tuple(sl_bd)]
    sl_bd[axis] = 0
    return arr[tuple(sl_hi)], arr[tuple(sl_lo)], arr[tuple(sl_bd)]


def _compute_q1_coarea_binary(
    am_mask: np.ndarray,
    se_mask: np.ndarray,
    dx_um: float,
    *,
    periodic_xy: bool = True,
) -> float:
    """2x2x2 Q1 trilinear Euclidean coarea integral on binary AM/SE voxel masks (exact on (1,0,0)/(1,1,0)/(1,1,1) planes, T7)."""
    fa = np.asarray(am_mask, dtype=np.float64)
    fs = np.asarray(se_mask, dtype=np.float64)
    if fa.ndim != 3 or fa.shape[2] < 2 or (not periodic_xy and (fa.shape[0] < 2 or fa.shape[1] < 2)):
        return 0.0
    if periodic_xy:
        fa_x_avg = 0.5 * (fa + np.roll(fa, -1, axis=0))
        fa_x_dif = np.roll(fa, -1, axis=0) - fa
        fa_xy_avg = 0.5 * (fa_x_avg + np.roll(fa_x_avg, -1, axis=1))
        fa_xd_yavg = 0.5 * (fa_x_dif + np.roll(fa_x_dif, -1, axis=1))
        fa_xa_ydif = np.roll(fa_x_avg, -1, axis=1) - fa_x_avg

        fs_x = 0.5 * (fs + np.roll(fs, -1, axis=0))
        fs_xy = 0.5 * (fs_x + np.roll(fs_x, -1, axis=1))
    else:
        fa_x_avg = 0.5 * (fa[:-1, :, :] + fa[1:, :, :])
        fa_x_dif = fa[1:, :, :] - fa[:-1, :, :]
        fa_xy_avg = 0.5 * (fa_x_avg[:, :-1, :] + fa_x_avg[:, 1:, :])
        fa_xd_yavg = 0.5 * (fa_x_dif[:, :-1, :] + fa_x_dif[:, 1:, :])
        fa_xa_ydif = fa_x_avg[:, 1:, :] - fa_x_avg[:, :-1, :]

        fs_x = 0.5 * (fs[:-1, :, :] + fs[1:, :, :])
        fs_xy = 0.5 * (fs_x[:, :-1, :] + fs_x[:, 1:, :])

    gx = 0.5 * (fa_xd_yavg[:, :, :-1] + fa_xd_yavg[:, :, 1:])
    gy = 0.5 * (fa_xa_ydif[:, :, :-1] + fa_xa_ydif[:, :, 1:])
    gz = fa_xy_avg[:, :, 1:] - fa_xy_avg[:, :, :-1]
    gnorm = np.sqrt(gx * gx + gy * gy + gz * gz)

    oa_mid = 0.5 * (fa_xy_avg[:, :, :-1] + fa_xy_avg[:, :, 1:])
    fs_mid = 0.5 * (fs_xy[:, :, :-1] + fs_xy[:, :, 1:])
    ext_mid = np.maximum(1.0 - oa_mid, 1e-12)
    w_se = np.clip(fs_mid / ext_mid, 0.0, 1.0)
    # Symmetric ramp [0.35, 0.65] matches producer _compute_coarea_contact_metrics (1.0 on full AM|SE, 0.0 on AM|VOID)
    w_eff = np.clip((w_se - 0.35) / 0.30, 0.0, 1.0)
    return float(np.sum(gnorm * w_eff)) * (float(dx_um) ** 2)


def _extract_am_and_se_faces(
    vox_phase: np.ndarray,
    vox_am_gid: np.ndarray,
    vox_se_gid: np.ndarray,
    *,
    am_code: int = SID_AM_P,
    se_code: int = SID_SE,
    periodic_xy: bool = True,
    exclude_am_am: bool = True,
) -> dict[str, Any]:
    """Extract 6-neighbor AM free surface, AM|SE faces, and SE-SE grain pairs using producer SID_AM_P=2, SID_SE=6."""
    ph = np.asarray(vox_phase)
    amg = np.asarray(vox_am_gid)
    seg = np.asarray(vox_se_gid)
    has_am = bool(np.any(ph == am_code))
    has_se = bool(np.any(ph == se_code))
    am_free_cnt = 0
    am_se_dir = [0, 0, 0]

    if has_am:
        for axis in (0, 1, 2):
            is_per = periodic_xy and (axis in (0, 1))
            for step in (+1, -1):
                if is_per:
                    nb_ph = np.roll(ph, -step, axis=axis)
                    nb_am = np.roll(amg, -step, axis=axis)
                    is_am = (ph == am_code)
                    same_grain = is_am & (nb_ph == am_code) & (nb_am == amg)
                    other_am = is_am & (nb_ph == am_code) & (nb_am != amg)
                    free_face = is_am & (~same_grain) & ((~other_am) if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == se_code)))
                else:
                    cur_ph, nb_ph, bnd_ph = _axis_pair_slices(ph, axis, step)
                    cur_am, nb_am, _ = _axis_pair_slices(amg, axis, step)
                    is_am = (cur_ph == am_code)
                    same_grain = is_am & (nb_ph == am_code) & (nb_am == cur_am)
                    other_am = is_am & (nb_ph == am_code) & (nb_am != cur_am)
                    free_face = is_am & (~same_grain) & ((~other_am) if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face)) + int(np.sum(bnd_ph == am_code))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == se_code)))

    se_pairs: dict[tuple[int, int], int] = {}
    if has_se:
        for axis in (0, 1, 2):
            if periodic_xy and axis in (0, 1):
                g1 = seg
                g2 = np.roll(seg, -1, axis=axis)
                m = (ph == se_code) & (np.roll(ph, -1, axis=axis) == se_code) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
            else:
                p1, p2, _ = _axis_pair_slices(ph, axis, +1)
                g1, g2, _ = _axis_pair_slices(seg, axis, +1)
                m = (p1 == se_code) & (p2 == se_code) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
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
    am_code: int = SID_AM_P,
    se_code: int = SID_SE,
) -> dict[str, Any]:
    """Layer 2 post-hoc AM coverage & AM|SE / SE-SE interface census (diagnostic_only, preregistration.md §5-2)."""
    dx2 = float(dx_um) ** 2
    ph = np.asarray(vox_phase)
    end = _extract_am_and_se_faces(
        ph, vox_am_gid, vox_se_gid, am_code=am_code, se_code=se_code,
        periodic_xy=periodic_xy, exclude_am_am=exclude_am_am,
    )

    if not end["has_am"] or end["am_free_cnt"] == 0:
        c_end: float | None = None
        area_raw: float | None = None
        area_coarea: float | None = None
    else:
        c_end = float(end["am_se_cnt"]) / float(end["am_free_cnt"])
        area_raw = float(end["am_se_cnt"]) * dx2
        area_coarea = _compute_q1_coarea_binary(ph == am_code, ph == se_code, float(dx_um), periodic_xy=periodic_xy)

    c_seed: float | None = None
    if vox_phase_seed is not None and vox_am_gid_seed is not None:
        sd = _extract_am_and_se_faces(
            vox_phase_seed,
            vox_am_gid_seed,
            np.full_like(vox_am_gid_seed, -1),
            am_code=am_code,
            se_code=se_code,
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
        "sid_contract": {"void": SID_VOID, "am_s": SID_AM_S, "am_p": am_code, "se": se_code},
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
    """T13 (W1F-LRP-P2-01 + P3-01): Fail-closed seed-regeneration guard refusing any mismatch or None (rc=2, REFUSED)."""
    reasons: list[str] = []
    for k in ("pack_sha256", "n_pts_se", "n_pts_am", "se_gids_sha256"):
        if expected_meta.get(k) != regenerated_meta.get(k):
            reasons.append(f"seed_guard_mismatch:{k}")
    zf_exp = expected_meta.get("z_floor_box")
    zf_got = regenerated_meta.get("z_floor_box")
    if not (_is_finite_num(zf_exp) and _is_finite_num(zf_got)) or abs(float(zf_exp) - float(zf_got)) > tol:
        reasons.append("seed_guard_mismatch:z_floor_box")
    try:
        c_exp = np.asarray(expected_meta.get("am_centers_init_um", []), dtype=float)
        c_got = np.asarray(regenerated_meta.get("am_centers_init_um", []), dtype=float)
        if c_exp.shape != c_got.shape or not (np.all(np.isfinite(c_exp)) and np.all(np.isfinite(c_got))) or (c_exp.size > 0 and float(np.max(np.abs(c_exp - c_got))) > tol):
            reasons.append("seed_guard_mismatch:am_centers_init_um")
    except (TypeError, ValueError):
        reasons.append("seed_guard_mismatch:am_centers_init_um")
    if reasons:
        return {"rc": 2, "status": "REFUSED", "reasons": reasons}
    return {"rc": 0, "status": "OK", "reasons": []}


def _rasterize_am_gids_to_vox(
    am_pts_box: np.ndarray,
    am_gids: np.ndarray,
    vox_phase: np.ndarray,
    *,
    z_floor_box: float,
    dx: float,
    am_code: int = SID_AM_P,
    periodic_xy: bool = True,
    am_centers_box: np.ndarray | None = None,
) -> np.ndarray:
    """Rasterize particle-level am_pts_load + am_gids onto sid_vox_load grid.

    Uses periodic circular mean & minimum-image xy distance (W1F-TOOLS2-P1-01b) when periodic_xy=True
    so AM spheres wrapping across x=0/lx_box or y=0/ly_box assign missing voxels to their true grain ID.
    """
    nx, ny, nz = vox_phase.shape
    lx_box = float(nx) * float(dx)
    ly_box = float(ny) * float(dx)
    out = np.full((nx, ny, nz), -1, dtype=np.int32)
    pts = np.asarray(am_pts_box, dtype=np.float64)
    gids = np.asarray(am_gids, dtype=np.int32)
    if pts.size == 0 or gids.size == 0:
        return out
    ix = np.floor(pts[:, 0] / dx).astype(np.int64) % nx if periodic_xy else np.floor(pts[:, 0] / dx).astype(np.int64)
    iy = np.floor(pts[:, 1] / dx).astype(np.int64) % ny if periodic_xy else np.floor(pts[:, 1] / dx).astype(np.int64)
    iz = np.floor((pts[:, 2] - z_floor_box) / dx).astype(np.int64)
    valid = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny) & (iz >= 0) & (iz < nz)
    if np.any(valid):
        out[ix[valid], iy[valid], iz[valid]] = gids[valid]
    out[vox_phase != am_code] = -1
    # Fill any AM voxel without a direct point hit by nearest AM grain center (periodic xy minimum-image)
    missing = (vox_phase == am_code) & (out < 0)
    if np.any(missing):
        m_ijk = np.argwhere(missing)
        m_xyz = np.column_stack(((m_ijk[:, 0] + 0.5) * dx, (m_ijk[:, 1] + 0.5) * dx, z_floor_box + (m_ijk[:, 2] + 0.5) * dx))
        ug = np.unique(gids)
        ctrs_list = []
        c_arr = np.asarray(am_centers_box, dtype=np.float64) if am_centers_box is not None else None
        for g in ug:
            if c_arr is not None and 0 <= int(g) < len(c_arr):
                ctrs_list.append(c_arr[int(g)])
            else:
                pg = pts[gids == g]
                if periodic_xy:
                    ang_x = 2.0 * math.pi * (pg[:, 0] / lx_box)
                    ang_y = 2.0 * math.pi * (pg[:, 1] / ly_box)
                    cx = (math.atan2(float(np.mean(np.sin(ang_x))), float(np.mean(np.cos(ang_x)))) % (2.0 * math.pi)) * (lx_box / (2.0 * math.pi))
                    cy = (math.atan2(float(np.mean(np.sin(ang_y))), float(np.mean(np.cos(ang_y)))) % (2.0 * math.pi)) * (ly_box / (2.0 * math.pi))
                    cz = float(np.mean(pg[:, 2]))
                    ctrs_list.append([cx, cy, cz])
                else:
                    ctrs_list.append(np.mean(pg, axis=0))
        ctrs = np.asarray(ctrs_list, dtype=np.float64)
        for row_idx, ijk in enumerate(m_ijk):
            diff = ctrs - m_xyz[row_idx]
            if periodic_xy:
                diff[:, 0] -= lx_box * np.round(diff[:, 0] / lx_box)
                diff[:, 1] -= ly_box * np.round(diff[:, 1] / ly_box)
            d2 = np.sum(diff ** 2, axis=1)
            out[ijk[0], ijk[1], ijk[2]] = int(ug[int(np.argmin(d2))])
    return out


def compute_layer2_from_npz(
    npz_path: Path,
    receipt_path: Path,
    *,
    periodic_xy: bool = True,
    exclude_am_am: bool = True,
) -> dict[str, Any]:
    """Real .npz + receipt JSON Layer 2 pipeline with T13 seed regeneration guard (W1F-LRP-P2-01 + W1F-TOOLS2-P1-01)."""
    bm = _import_producer()
    rec = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
    with np.load(Path(npz_path), allow_pickle=False) as z:
        sid_load = np.asarray(z["sid_vox_load"], dtype=np.int32)
        vox_se_gid = np.asarray(z["vox_se_gid_load"], dtype=np.int32)
        am_pts_load = np.asarray(z["am_pts_load"], dtype=np.float64)
        am_c_load = np.asarray(z["am_centers_load_box"], dtype=np.float64) if "am_centers_load_box" in z.files else None
        am_gids = np.asarray(z["am_gids"], dtype=np.int32)
        se_gids = np.asarray(z["se_gids"], dtype=np.int64)
        z_floor = float(z["z_floor_box"][0])
        dx = float(z["dx"][0])
        lx_um = float(z["lx_um"][0])
        ly_um = float(z["ly_um"][0])
        lz_um = float(z["lz_um"][0])
        nx = int(z["nx"][0])
        ny = int(z["ny"][0])
        shift_dx = [float(v) for v in z["grid_origin_shift_dx"]]
        seed = int(z["seed"][0])
        pvol_se = float(z["pvol_se_box"][0])
        pvol_am = float(z["pvol_am_box"][0]) if "pvol_am_box" in z.files else 0.0
        pack_sha = str(z["pack_sha256"])

    c = WAVE1F_COMMON_SPEC
    init_st = bm.prepare_shifted_3way_initial_state(
        am_model=str(rec.get("am_model", c["am_model"])),
        lx_um=lx_um,
        ly_um=ly_um,
        lz_um=lz_um,
        d_am_um=float(rec.get("d_am_um", c["d_am_um"])),
        d_se_um=float(rec.get("d_se_um", c["d_se_um"])),
        am_wt_frac=float(c["am_wt_frac"]),
        n_am_target=int(rec.get("n_am", c["n_am_target"])),
        cells_per_d_se=int(rec.get("cells_per_d_se", round(nx / lx_um))),
        grid_origin_shift_dx=shift_dx,
        seed=seed,
        dens_gen=rec.get("dens_gen", WAVE1F_DENS_GEN),
    )
    # Canonical producer keys from bm.prepare_shifted_3way_initial_state() (W1F-TOOLS2-P1-01a)
    init_se_gids = np.asarray(init_st["se_gid_pts"], dtype=np.int64)
    init_am_gids = np.asarray(init_st["am_gid_pts"], dtype=np.int32)
    init_n_pts_am = int(init_st["n_pts_am"])
    init_am_pts_box = np.asarray(init_st["pts_all"][:init_n_pts_am], dtype=np.float64) if init_n_pts_am > 0 else np.zeros((0, 3), dtype=np.float64)
    init_am_c_um = np.asarray(init_st["pack"]["am_centers_um"], dtype=np.float64)
    init_am_c_box = np.asarray(init_st["am_c_box_init"], dtype=np.float64)
    init_am_r_box = np.asarray(init_st["am_r_box"], dtype=np.float64)

    se_gids_sha_exp = hashlib.sha256(np.ascontiguousarray(se_gids, dtype=np.int64).tobytes()).hexdigest()
    se_gids_sha_reg = hashlib.sha256(np.ascontiguousarray(init_se_gids, dtype=np.int64).tobytes()).hexdigest()
    exp_meta = {
        "pack_sha256": pack_sha,
        "n_pts_se": int(len(se_gids)),
        "n_pts_am": int(len(am_gids)),
        "se_gids_sha256": se_gids_sha_exp,
        "z_floor_box": z_floor,
        "am_centers_init_um": rec.get("am_centers_init_um", []),
    }
    reg_meta = {
        "pack_sha256": str(init_st["pack"]["pack_sha256"]),
        "n_pts_se": int(len(init_se_gids)),
        "n_pts_am": int(len(init_am_gids)),
        "se_gids_sha256": se_gids_sha_reg,
        "z_floor_box": float(init_st["z_floor_box"]),
        "am_centers_init_um": np.round(init_am_c_um, 5).tolist(),
    }
    guard = verify_layer2_seed_guard(exp_meta, reg_meta, tol=1e-4)
    if guard["rc"] != 0:
        return {"rc": 2, "status": "REFUSED", "reasons": guard["reasons"], "contact_area_role": "diagnostic_only", "contact_area_gated": False}

    # Rasterize end AM grain IDs and regenerated seed state (periodic xy minimum-image)
    vox_am_gid_load = _rasterize_am_gids_to_vox(
        am_pts_load, am_gids, sid_load, z_floor_box=z_floor, dx=dx, periodic_xy=periodic_xy, am_centers_box=am_c_load
    )
    z_top_seed = float(init_st["z_lid_init"])
    vox_seed_res = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=init_st["se_pts_box"],
        am_centers_box=init_am_c_box,
        am_radii_box=init_am_r_box,
        nx=nx,
        ny=ny,
        z_floor_box=z_floor,
        z_top_box=z_top_seed,
        lx_um=lx_um,
        ly_um=ly_um,
        downsample=1,
        am_pts_box=init_am_pts_box if init_n_pts_am > 0 else None,
        am_gids=init_am_gids if init_n_pts_am > 0 else None,
        r_gb=0.0,
        se_grain_ids_pts=init_se_gids.astype(np.int32),
        return_vox=True,
        pvol_se_box=pvol_se,
        pvol_am_box=pvol_am,
    )
    sid_seed = vox_seed_res["_vox"]
    vox_am_gid_seed = _rasterize_am_gids_to_vox(
        init_am_pts_box, init_am_gids, sid_seed, z_floor_box=z_floor, dx=dx, periodic_xy=periodic_xy, am_centers_box=init_am_c_box
    )

    # Analytic C_rigid(0) on initial rigid spheres (periodic xy minimum image)
    am_c0 = np.asarray(init_st["pack"]["am_centers_um"], dtype=np.float64)
    am_r0 = np.asarray(init_st["pack"]["am_radii_um"], dtype=np.float64)
    se_c0 = np.asarray(init_st["pack"]["se_centers_um"], dtype=np.float64)
    se_r0 = np.asarray(init_st["pack"]["se_radii_um"], dtype=np.float64)
    c_rig_list = []
    for i in range(len(am_c0)):
        dxyz = se_c0 - am_c0[i]
        if periodic_xy:
            dxyz[:, 0] -= lx_um * np.round(dxyz[:, 0] / lx_um)
            dxyz[:, 1] -= ly_um * np.round(dxyz[:, 1] / ly_um)
        dists = np.linalg.norm(dxyz, axis=1)
        cov_i = sum(analytic_sphere_cap_coverage(am_r0[i], se_r0[j], dists[j]) for j in np.flatnonzero(dists < am_r0[i] + se_r0))
        c_rig_list.append(min(1.0, cov_i))
    c_rigid_val = float(np.mean(c_rig_list)) if c_rig_list else 0.0

    out = compute_layer2_coverage_interface(
        sid_load,
        vox_am_gid_load,
        vox_se_gid,
        dx_um=lx_um / float(nx),
        vox_phase_seed=sid_seed,
        vox_am_gid_seed=vox_am_gid_seed,
        c_rigid=c_rigid_val,
        periodic_xy=periodic_xy,
        exclude_am_am=exclude_am_am,
    )
    out["rc"] = 0
    out["status"] = "OK"
    out["seed_guard"] = guard
    return out


# ---------------------------------------------------------------------------
# 7. CLI Entry Point
# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 3D Wave 1F registry, integrity, and evaluator tool")
    ap.add_argument("--check-plan", action="store_true", help="Print Wave 1F plan summary & hashes (0 runs)")
    sub = ap.add_subparsers(dest="cmd")

    p_qs = sub.add_parser("EVAL_W1F_QS", help="Evaluate Wave 1F QS gate (arm 1 vs arm 2)")
    p_qs.add_argument("--arm1", type=Path, required=True)
    p_qs.add_argument("--arm2", type=Path, required=True)
    p_qs.add_argument("--arm1-npz", type=Path, default=None)
    p_qs.add_argument("--arm2-npz", type=Path, default=None)
    p_qs.add_argument("--out", type=Path, default=None)

    p_gs = sub.add_parser("EVAL_W1F_GRID_SHIFT", help="Evaluate Wave 1F refinement (1 vs 3) & shift (1 vs 4)")
    p_gs.add_argument("--base", type=Path, required=True)
    p_gs.add_argument("--refined", type=Path, required=True)
    p_gs.add_argument("--shifted", type=Path, required=True)
    p_gs.add_argument("--arm6c", type=Path, default=None)
    p_gs.add_argument("--base-npz", type=Path, default=None)
    p_gs.add_argument("--refined-npz", type=Path, default=None)
    p_gs.add_argument("--shifted-npz", type=Path, default=None)
    p_gs.add_argument("--arm6c-npz", type=Path, default=None)
    p_gs.add_argument("--out", type=Path, default=None)

    p_sd = sub.add_parser("EVAL_W1F_SEEDS", help="Evaluate Wave 1F 3-seed dispersion (arms 1, 5, 6)")
    p_sd.add_argument("--arms", type=Path, nargs=3, required=True)
    p_sd.add_argument("--arm-npzs", type=Path, nargs=3, default=None)
    p_sd.add_argument("--out", type=Path, default=None)

    p_t2 = sub.add_parser("COMPUTE_TAU2_16", help="Compute 16-offset tau2_geom16 & optional C1R from state .npz")
    p_t2.add_argument("--npz", type=Path, required=True)
    p_t2.add_argument("--state", default="load", choices=("load", "unload"))
    p_t2.add_argument("--r-gb", type=float, default=0.0)
    p_t2.add_argument("--c1r", action="store_true")
    p_t2.add_argument("--out", type=Path, default=None)

    p_l2 = sub.add_parser("COMPUTE_LAYER2", help="Compute Layer 2 diagnostic coverage/interface from .npz + receipt JSON")
    p_l2.add_argument("--npz", type=Path, required=True)
    p_l2.add_argument("--receipt", type=Path, required=True)
    p_l2.add_argument("--out", type=Path, default=None)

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
            "gpu_lanes": {str(k): list(v) for k, v in WAVE1F_GPU_LANES.items()},
        }
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "EVAL_W1F_QS":
        res = evaluate_w1f_qs(
            json.loads(args.arm1.read_text(encoding="utf-8")),
            json.loads(args.arm2.read_text(encoding="utf-8")),
            arm1_npz=args.arm1_npz,
            arm2_npz=args.arm2_npz,
        )
        if args.out:
            write_json_atomic(args.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["mechanical_verdict"] != "TECH_ERROR" and res["transport_verdict"] != "TECH_ERROR" else 2

    if args.cmd == "EVAL_W1F_GRID_SHIFT":
        a7 = json.loads(args.arm6c.read_text(encoding="utf-8")) if args.arm6c else None
        res = evaluate_w1f_grid_shift(
            json.loads(args.base.read_text(encoding="utf-8")),
            json.loads(args.refined.read_text(encoding="utf-8")),
            json.loads(args.shifted.read_text(encoding="utf-8")),
            arm7_6c=a7,
            arm1_npz=args.base_npz,
            arm3_npz=args.refined_npz,
            arm4_npz=args.shifted_npz,
            arm7_npz=args.arm6c_npz,
        )
        if args.out:
            write_json_atomic(args.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["mechanical_verdict"] != "TECH_ERROR" and res["transport_verdict"] != "TECH_ERROR" else 2

    if args.cmd == "EVAL_W1F_SEEDS":
        d = [json.loads(p.read_text(encoding="utf-8")) for p in args.arms]
        npzs = tuple(args.arm_npzs) if args.arm_npzs else (None, None, None)
        res = evaluate_w1f_seeds(d[0], d[1], d[2], arm_npzs=npzs)
        if args.out:
            write_json_atomic(args.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["mechanical_verdict"] != "TECH_ERROR" and res["transport_verdict"] != "TECH_ERROR" else 2

    if args.cmd == "COMPUTE_TAU2_16":
        res = run_tau2_geom16_from_npz(args.npz, state=args.state, r_gb=args.r_gb, run_c1r=args.c1r)
        if args.out:
            write_json_atomic(args.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") != "TECH_ERROR" else 2

    if args.cmd == "COMPUTE_LAYER2":
        res = compute_layer2_from_npz(args.npz, args.receipt)
        if args.out:
            write_json_atomic(args.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res.get("rc", 0))

    ap.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
