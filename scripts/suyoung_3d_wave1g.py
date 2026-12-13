#!/usr/bin/env python3
"""Suyoung 3D Wave 1G qualification tooling (v2.2, 10c<->12c convergence & 10c qualification).

Implements:
  - Locked producer 3-file SHA-256 verification (zero edits to w1f_route_ii_bc_v2 producer or Wave 1F tool).
  - W1G-01: Origin CPU/GPU parity & C1R non-percolating disposition table + TECH_ERROR > SCIENTIFIC_HOLD > GO.
  - W1G-02: 4-term fail-closed CPU RAM preflight (MemAvailable, cgroup, Slurm-VmRSS, RLIMIT_AS-VmSize).
  - W1G-03: Wave 1F G0 composite-key unique extraction, triple SHA-256 pin, & signed G0 C1R+floor evidence.
  - W1G-04: Full-precision float64 C1R primary check + 4dp/5dp receipt-display secondary record.
  - W1G-05: Conditional path-specific CPU decomposition T(p, v) + reverse T(10, 12) + non-percolating nulls.
  - W1G-06: Assigned-device GPU VRAM preflight (rejecting wrong/low assigned device before allocation).
  - W1G-07: Load FV TECH_ERROR vs unload FV UNLOAD_FV_NONCONVERGED_REPORT_ONLY separation + max_load_steps=600000.
  - W1F-TOOLS3-P3-01: Floor penetration check covering BOTH SE and AM particles (>= z_floor_box - 0.6 * dx).
  - W1ES0-P201 (6 fail-closed integrity refusals), W1ES0-P301 (atomic LF writes), W1F-05 Layer 2 scope flags.
  - W1F-06 / Codex P5: Comprehensive tree + tarball member name + content + log + SHA256SUMS hygiene scanner.
"""
from __future__ import annotations

import argparse
from decimal import Decimal, localcontext
from fractions import Fraction
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import re
try:
    import resource
except ImportError:  # pragma: no cover - non-POSIX fallback
    resource = None  # type: ignore[assignment]
import subprocess
import sys
import tarfile
import tempfile
from typing import Any, Callable

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
REPO = _THIS_DIR.parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

GIB = 1024 ** 3
MIB = 1024 ** 2

WAVE1G_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014"
WAVE1F_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014"
WAVE1G_DENS_GEN = "lab20261014"
WAVE1G_BC_GENERATION = "w1f_route_ii_bc_v2"
WAVE1G_PLAN_SCHEMA = "suyoung3d_wave1g_plan_v2_2"
WAVE1G_PREREG_PATH = "docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md"

# Exact locked producer voxel phase codes (scripts/suyoung_3d_am_benchmark.py)
SID_VOID = 0
SID_AM_S = 1
SID_AM_P = 2
SID_SE = 6

WAVE1G_PRODUCER_SHA256: dict[str, str] = {
    "suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}

WAVE1G_PINNED_SERVO: dict[str, Any] = {
    "bc_fix_generation": WAVE1G_BC_GENERATION,
    "floor_bc": "k_floor",
    "lid_bc": "linear",
    "lid_ramp_cells": None,
    "lid_control": "two_stage_servo",
    "lid_slow_trigger_frac": 0.75,
    "lid_slow_factor": 0.25,
    "lid_servo_kp": 0.5,
}

WAVE1G_GATE_KEYS: dict[str, Any] = {
    "phi_primary": "phi_deformed_j_load",
    "phi_secondary": "phi_at_target",
    "f_am_primary": "f_am_top_hold_end",
    "f_am_secondary": "f_am_top_at_target",
    "pair_pressure_denominator": "target_gpa",
    "target_pressure_phases": ("at_target", "hold_last25"),
}

WAVE1G_THRESHOLDS: dict[str, Decimal] = {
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

WAVE1G_COMMON_SPEC: dict[str, Any] = {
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
    "max_load_steps": 600000,
    "gpu_mem_gb": 18.0,
    "clock_ref_cells_per_d_se": 6,
    "detach_threshold_gpa": 1e-4,
    "dens_gen": WAVE1G_DENS_GEN,
}

# W1G-03 triple SHA-256 whitelist for read-only Wave 1F G0 reuse
WAVE1G_G0_PIN: dict[str, Any] = {
    "arm": "w1f_m3_mu25_v0025_10c_s101",
    "cells_per_d_se": 10,
    "seed": 101,
    "platen_mach": 0.0025,
    "expected_label": WAVE1F_LABEL,
    "expected_pack_sha256": "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
    "receipt_sha256": "496f5f2cd4890197d59f9794921ae4d7a84de520b9383f913bd972bba0b4e656",
    "aggregate_sha256": "1c00450fd57b1c37bc6d9d2e0621cab754ad805aff2f3d0a1e9132a7e7323f9e",
    "npz_bytes": 520283381,
    "npz_sha256": "0d6edd8d57e9050eb26cf36c4e0f2503fc2c60cc5a796d984e6299f400c1c3a1",
    "expected_tau2_geom16": 5.588107571809236,
    "receipt_canonical_json_sha256": "952350663f69516f4996eddde293b8ae1b2cdb3ea8164ce8c38b6108e6a0ca3b",
    "tau2_offsets_canonical_sha256": "0af4ebc6559f003106211bfe561c613761bd9335fe2da5fd49c3cd03b3654964",
    "sealed_receipt_relpath": "docs/data/suyoung_3d_wave1f_20261211/return_402802/out/w1f_m3_mu25_v0025_10c_s101.json",
    "sealed_aggregate_relpath": "docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json",
}

WAVE1G_SEED_PACK_SHA256: dict[int, str] = {
    101: "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
    202: "99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68",
    303: "55ca334789c3980137893007cb19023c52f81aba06ae608e0f86833172b0a6ad",
}

# W1G-02 workload pre-allocation RAM thresholds (GiB)
WAVE1G_RAM_MIN_GIB: dict[str, int] = {
    "10c_compacted": 16,
    "10c_layer2": 28,
    "12c_compacted": 32,
    "12c_layer2": 48,
}

# W1G-06 assigned-device free VRAM minimums (MiB) & locked-producer field floors (GiB, W1GT-05)
WAVE1G_VRAM_MIN_MIB: dict[int, int] = {
    10: 10240,
    12: 16384,
}
WAVE1G_VRAM_FIELD_FLOOR_GIB: dict[int, float] = {
    10: 4.875,
    12: 8.373,
}

# W1F-05 explicit Layer 2 non-included scope
LAYER2_UNREPORTED_SCOPE_V2_2: tuple[str, ...] = (
    "C_end_rigid_proxy",
    "coverage_interface_16phase_cv",
    "contact_radius_full_distribution",
)

# Completion rule (na) constants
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

TAU2_16_OFFSETS: tuple[tuple[float, float], ...] = tuple(
    (ox, oy) for ox in (0.0, 0.25, 0.5, 0.75) for oy in (0.0, 0.25, 0.5, 0.75)
)

_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


def _arm(
    role_id: str,
    name: str,
    stage: int,
    reuse_pinned: bool,
    mu: float,
    mach: float,
    cells: int,
    shift: tuple[float, float, float],
    seed: int,
    role: str,
) -> dict[str, Any]:
    return {
        "role_id": role_id,
        "name": name,
        "stage": int(stage),
        "reuse_pinned": bool(reuse_pinned),
        "mu_am_se": float(mu),
        "platen_mach": float(mach),
        "cells_per_d_se": int(cells),
        "grid_origin_shift_dx": [float(shift[0]), float(shift[1]), float(shift[2])],
        "seed": int(seed),
        "role": role,
        "bc_mode": "w1f_v2",
        "z_alignment_tested": False,
    }


WAVE1G_REGISTERED_ARMS: dict[str, dict[str, Any]] = {
    a["name"]: a
    for a in (
        _arm("G0", "w1f_m3_mu25_v0025_10c_s101", 1, True, 0.25, 0.0025, 10, (0.0, 0.0, 0.0), 101, "stage1_s101_10c_ref"),
        _arm("G1", "w1g_m3_mu25_v0025_12c_s101", 1, False, 0.25, 0.0025, 12, (0.0, 0.0, 0.0), 101, "stage1_s101_12c_refine"),
        _arm("G2", "w1g_m3_mu25_v0025_10c_s202", 1, False, 0.25, 0.0025, 10, (0.0, 0.0, 0.0), 202, "stage1_s202_10c_ref"),
        _arm("G3", "w1g_m3_mu25_v0025_12c_s202", 1, False, 0.25, 0.0025, 12, (0.0, 0.0, 0.0), 202, "stage1_s202_12c_refine"),
        _arm("G4", "w1g_m3_mu25_v00125_10c_s101", 2, False, 0.25, 0.00125, 10, (0.0, 0.0, 0.0), 101, "stage2_10c_qs_half_speed"),
        _arm("G5", "w1g_m3_mu25_v0025_10c_shxy", 2, False, 0.25, 0.0025, 10, (0.125, 0.125, 0.0), 101, "stage2_10c_xy_shift_0125"),
        _arm("G6", "w1g_m3_mu25_v0025_10c_s303", 2, False, 0.25, 0.0025, 10, (0.0, 0.0, 0.0), 303, "stage2_10c_seed_303"),
    )
}

WAVE1G_STAGE1_2GPU_LANES: dict[int, tuple[str, ...]] = {
    0: ("w1g_m3_mu25_v0025_12c_s202",),
    1: ("w1g_m3_mu25_v0025_12c_s101", "w1g_m3_mu25_v0025_10c_s202"),
}

WAVE1G_STAGE1_3GPU_LANES: dict[int, tuple[str, ...]] = {
    0: ("w1g_m3_mu25_v0025_12c_s202",),
    1: ("w1g_m3_mu25_v0025_12c_s101",),
    2: ("w1g_m3_mu25_v0025_10c_s202",),
}

WAVE1G_STAGE2_2GPU_LANES: dict[int, tuple[str, ...]] = {
    0: ("w1g_m3_mu25_v00125_10c_s101",),
    1: ("w1g_m3_mu25_v0025_10c_s303", "w1g_m3_mu25_v0025_10c_shxy"),
}

WAVE1G_STAGE2_3GPU_LANES: dict[int, tuple[str, ...]] = {
    0: ("w1g_m3_mu25_v00125_10c_s101",),
    1: ("w1g_m3_mu25_v0025_10c_s303",),
    2: ("w1g_m3_mu25_v0025_10c_shxy",),
}


def _import_producer():
    import suyoung_3d_am_benchmark as bm  # noqa: PLC0415
    return bm


def _is_hex64(val: Any) -> bool:
    return isinstance(val, str) and bool(_HEX64_RE.fullmatch(val))


def _is_finite_num(val: Any) -> bool:
    if isinstance(val, bool) or val is None:
        return False
    if isinstance(val, (str, bytes)):
        return False
    try:
        return math.isfinite(float(val))
    except (TypeError, ValueError):
        return False


def _is_nonneg_int(val: Any) -> bool:
    return (not isinstance(val, bool)) and isinstance(val, (int, np.integer)) and int(val) >= 0


def _dec(v: Any) -> Decimal:
    return Decimal(str(float(v)))


def _combine_verdicts(verdicts: list[str]) -> str:
    """Total order W1G-01: TECH_ERROR > SCIENTIFIC_HOLD > GO."""
    if not verdicts:
        return "TECH_ERROR"
    if any(v == "TECH_ERROR" for v in verdicts):
        return "TECH_ERROR"
    if any(v in ("SCIENTIFIC_HOLD", "SCIENTIFIC_HOLD_NON_PERCOLATING") for v in verdicts):
        return "SCIENTIFIC_HOLD"
    if all(v in ("GO", "OK") for v in verdicts):
        return "GO"
    return "TECH_ERROR"


# ---------------------------------------------------------------------------
# 1. Atomic LF I/O (W1ES0-P301), Plan/Registry Hashes, & W1ES0-P201 Integrity
# ---------------------------------------------------------------------------

def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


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


def build_wave1g_plan() -> dict[str, Any]:
    return {
        "schema": WAVE1G_PLAN_SCHEMA,
        "label": WAVE1G_LABEL,
        "prereg_path": WAVE1G_PREREG_PATH,
        "producer_sha256": dict(WAVE1G_PRODUCER_SHA256),
        "g0_pin": dict(WAVE1G_G0_PIN),
        "pinned_servo": dict(WAVE1G_PINNED_SERVO),
        "gate_keys": dict(WAVE1G_GATE_KEYS),
        "common": dict(WAVE1G_COMMON_SPEC),
        "ram_min_gib": dict(WAVE1G_RAM_MIN_GIB),
        "vram_min_mib": {str(k): v for k, v in WAVE1G_VRAM_MIN_MIB.items()},
        "arms": [WAVE1G_REGISTERED_ARMS[k] for k in WAVE1G_REGISTERED_ARMS],
        "stage1_2gpu_lanes": {str(k): list(v) for k, v in WAVE1G_STAGE1_2GPU_LANES.items()},
        "stage1_3gpu_lanes": {str(k): list(v) for k, v in WAVE1G_STAGE1_3GPU_LANES.items()},
        "stage2_2gpu_lanes": {str(k): list(v) for k, v in WAVE1G_STAGE2_2GPU_LANES.items()},
        "stage2_3gpu_lanes": {str(k): list(v) for k, v in WAVE1G_STAGE2_3GPU_LANES.items()},
        "tau2_offsets_dx": [list(o) for o in TAU2_16_OFFSETS],
        "layer2_unreported_scope_v2_2": list(LAYER2_UNREPORTED_SCOPE_V2_2),
    }


def wave1g_plan_sha256() -> str:
    return hashlib.sha256(_canon_json(build_wave1g_plan()).encode("utf-8")).hexdigest()


def wave1g_registry_sha256() -> str:
    reg = {
        "label": WAVE1G_LABEL,
        "producer_sha256": WAVE1G_PRODUCER_SHA256,
        "g0_pin": WAVE1G_G0_PIN,
        "pinned_servo": WAVE1G_PINNED_SERVO,
        "gate_keys": WAVE1G_GATE_KEYS,
        "arms": WAVE1G_REGISTERED_ARMS,
    }
    return hashlib.sha256(_canon_json(reg).encode("utf-8")).hexdigest()


def build_arm_cli_args(arm_name: str, *, out_dir: Path, arch: str = "cuda") -> list[str]:
    """Build exact deterministic producer RUN_3WAY arguments for new Wave 1G arms (G1..G6)."""
    if arm_name not in WAVE1G_REGISTERED_ARMS:
        raise KeyError(f"Unregistered Wave 1G arm: {arm_name!r}")
    spec = WAVE1G_REGISTERED_ARMS[arm_name]
    if spec.get("reuse_pinned"):
        raise ValueError(f"Arm {arm_name!r} is read-only Wave 1F G0 reuse and must not be re-launched")
    c = WAVE1G_COMMON_SPEC
    sh = spec["grid_origin_shift_dx"]
    return [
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
        "--gpu-mem", str(c["gpu_mem_gb"]),
        "--floor-bc", str(WAVE1G_PINNED_SERVO["floor_bc"]),
        "--lid-bc", str(WAVE1G_PINNED_SERVO["lid_bc"]),
        "--lid-control", str(WAVE1G_PINNED_SERVO["lid_control"]),
        "--lid-slow-trigger-frac", str(WAVE1G_PINNED_SERVO["lid_slow_trigger_frac"]),
        "--lid-slow-factor", str(WAVE1G_PINNED_SERVO["lid_slow_factor"]),
        "--lid-servo-kp", str(WAVE1G_PINNED_SERVO["lid_servo_kp"]),
        "--label", WAVE1G_LABEL,
        "--arch", str(arch),
    ]


def verify_producer_pins(scripts_dir: Path | None = None) -> tuple[bool, dict[str, str], list[str]]:
    sd = Path(scripts_dir) if scripts_dir is not None else _THIS_DIR
    got: dict[str, str] = {}
    errs: list[str] = []
    for fn, want in WAVE1G_PRODUCER_SHA256.items():
        fp = sd / fn
        if not fp.is_file():
            errs.append(f"missing_producer_file:{fn}")
            got[fn] = ""
            continue
        h = sha256_file(fp)
        got[fn] = h
        if h != want:
            errs.append(f"producer_sha256_mismatch:{fn}")
    return (len(errs) == 0), got, errs


def run_self_check(scripts_dir: Path | None = None) -> dict[str, Any]:
    pins_ok, _, pin_errs = verify_producer_pins(scripts_dir)
    stage1_new = [k for k, v in WAVE1G_REGISTERED_ARMS.items() if v["stage"] == 1 and not v["reuse_pinned"]]
    stage2_new = [k for k, v in WAVE1G_REGISTERED_ARMS.items() if v["stage"] == 2 and not v["reuse_pinned"]]
    return {
        "status": "CHECK_W1G_OK" if pins_ok else "CHECK_W1G_FAIL",
        "schema": WAVE1G_PLAN_SCHEMA,
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "contact_area_role": "diagnostic_only",
        "contact_area_gated": False,
        "unreported_scope_v2_2": list(LAYER2_UNREPORTED_SCOPE_V2_2),
        "n_arms_total": len(WAVE1G_REGISTERED_ARMS),
        "n_arms_stage1_new": len(stage1_new),
        "n_arms_stage2_new": len(stage2_new),
        "producer_pins_ok": pins_ok,
        "producer_pin_errors": pin_errs,
        "plan_sha256": wave1g_plan_sha256(),
        "registry_sha256": wave1g_registry_sha256(),
        "tool_sha256": sha256_file(Path(__file__)),
    }


def verify_w1g_receipt_integrity(
    receipt: dict[str, Any],
    *,
    expected_roles: tuple[str, ...],
    tool_path: Path | None = None,
    recompute_derived: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Enforce all 6 W1ES0-P201 fail-closed integrity refusals (strict hex64 & mandatory recompute_derived)."""
    reasons: list[str] = []
    if not isinstance(receipt, dict):
        return {"rc": 2, "status": "REFUSED", "reasons": ["W1ES0-P201#0: invalid_receipt_type"], "recomputed": None}

    # #1: Refuse TEST_ONLY* or wrong label or registry_overridden
    lbl = str(receipt.get("label", ""))
    if lbl.startswith("TEST_ONLY") or lbl != WAVE1G_LABEL:
        reasons.append(f"W1ES0-P201#1: invalid_label={lbl!r}")
    if receipt.get("registry_overridden") is True:
        reasons.append("W1ES0-P201#1: registry_overridden_true")

    # #2: Live tool sha256 match
    live_tool_sha = sha256_file(tool_path if tool_path is not None else Path(__file__))
    if receipt.get("tool_sha256") != live_tool_sha:
        reasons.append("W1ES0-P201#2: tool_sha256_mismatch")

    # #3: case_plan_sha256 match
    if receipt.get("case_plan_sha256") != wave1g_plan_sha256():
        reasons.append("W1ES0-P201#3: case_plan_sha256_mismatch")

    # #4: 3-file producer_sha256 exact match
    got_prod = receipt.get("producer_sha256")
    if not isinstance(got_prod, dict) or got_prod != WAVE1G_PRODUCER_SHA256:
        reasons.append("W1ES0-P201#4: producer_sha256_mismatch")

    # #5: Non-empty inputs[], exact role match, strict hex64 pre/post sha256 == expected, sha256_ok == True, registry_sha256
    inputs = receipt.get("inputs")
    if not isinstance(inputs, list) or len(inputs) == 0:
        reasons.append("W1ES0-P201#5: inputs_empty_or_missing")
    else:
        got_roles = tuple(str(it.get("role", "")) if isinstance(it, dict) else "" for it in inputs)
        if got_roles != tuple(expected_roles):
            reasons.append(f"W1ES0-P201#5: input_roles_mismatch ({got_roles!r} != {tuple(expected_roles)!r})")
        for idx, it in enumerate(inputs):
            if not isinstance(it, dict):
                reasons.append(f"W1ES0-P201#5: input_not_dict_at_{idx}")
                continue
            s0, se, sa, ok_b = it.get("sha256"), it.get("sha256_expected"), it.get("sha256_after"), it.get("sha256_ok")
            if not (_is_hex64(s0) and _is_hex64(se) and _is_hex64(sa) and s0 == se == sa and ok_b is True):
                reasons.append(f"W1ES0-P201#5: input_sha256_invalid_at_{idx}")
    if receipt.get("registry_sha256") != wave1g_registry_sha256():
        reasons.append("W1ES0-P201#5: registry_sha256_mismatch")

    # #6: Mandatory recompute_derived callback
    recomputed = None
    if recompute_derived is None or not callable(recompute_derived):
        reasons.append("W1ES0-P201#6: recompute_derived_callback_missing")
    else:
        raw_rows = receipt.get("results")
        if not isinstance(raw_rows, list) or len(raw_rows) == 0:
            reasons.append("W1ES0-P201#6: missing_raw_results")
        else:
            try:
                recomputed = recompute_derived(receipt)
            except Exception as exc:
                reasons.append(f"W1ES0-P201#6: recompute_derived_error:{type(exc).__name__}")
            else:
                if receipt.get("derived") != recomputed:
                    reasons.append("W1ES0-P201#6: derived_mismatch_vs_recomputed")

    if reasons:
        return {"rc": 2, "status": "REFUSED", "reasons": reasons, "recomputed": recomputed}
    return {"rc": 0, "status": "OK", "reasons": [], "recomputed": recomputed}


# ---------------------------------------------------------------------------
# 2. W1G-02 (4-Term Fail-Closed RAM Preflight) & W1G-06 (Assigned GPU VRAM)
# ---------------------------------------------------------------------------

def _read_proc_meminfo_available_bytes() -> int | None:
    p = Path("/proc/meminfo")
    if not p.is_file():
        return None
    try:
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("MemAvailable:"):
                parts = ln.split()
                if len(parts) >= 2:
                    return int(parts[1]) * 1024
    except OSError:
        return None
    return None


def _read_proc_self_status_bytes() -> tuple[int | None, int | None]:
    """Return (VmRSS_bytes, VmSize_bytes) from /proc/self/status."""
    p = Path("/proc/self/status")
    if not p.is_file():
        return None, None
    rss: int | None = None
    vmsz: int | None = None
    try:
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if ln.startswith("VmRSS:"):
                parts = ln.split()
                if len(parts) >= 2:
                    rss = int(parts[1]) * 1024
            elif ln.startswith("VmSize:"):
                parts = ln.split()
                if len(parts) >= 2:
                    vmsz = int(parts[1]) * 1024
    except (OSError, ValueError):
        return None, None
    return rss, vmsz


def _read_cgroup_avail_bytes() -> int | None:
    """Read tightest finite cgroup v2 or v1 remaining memory headroom along process cgroup hierarchy."""
    avail_candidates: list[int] = []
    # 1. Resolve cgroup v2 hierarchy from /proc/self/cgroup
    cg_proc = Path("/proc/self/cgroup")
    v2_rel: str | None = None
    v1_rel: str | None = None
    if cg_proc.is_file():
        try:
            for ln in cg_proc.read_text(encoding="utf-8", errors="ignore").splitlines():
                parts = ln.split(":", 2)
                if len(parts) == 3:
                    if parts[0] == "0" and parts[1] == "":
                        v2_rel = parts[2].lstrip("/")
                    elif "memory" in parts[1].split(","):
                        v1_rel = parts[2].lstrip("/")
        except OSError:
            pass

    # Check cgroup v2 chain from process cgroup up to /sys/fs/cgroup (W1GT-04: fail-closed if finite limit has unreadable/missing usage!)
    v2_root = Path("/sys/fs/cgroup")
    if (v2_root / "cgroup.controllers").is_file():
        cur = v2_root / v2_rel if v2_rel else v2_root
        while True:
            m_max = cur / "memory.max"
            m_cur = cur / "memory.current"
            if m_max.is_file():
                try:
                    raw_max = m_max.read_text(encoding="utf-8").strip()
                except OSError:
                    return -1
                if raw_max != "max":
                    if not raw_max.isdigit():
                        return -1
                    lim = int(raw_max)
                    if not m_cur.is_file():
                        return -1
                    try:
                        raw_cur = m_cur.read_text(encoding="utf-8").strip()
                    except OSError:
                        return -1
                    if not raw_cur.isdigit():
                        return -1
                    avail_candidates.append(max(0, lim - int(raw_cur)))
            if cur == v2_root or cur.parent == cur:
                break
            cur = cur.parent

    # Check cgroup v1 fallback (W1GT-04: fail-closed when finite limit has unreadable/missing usage)
    v1_root = Path("/sys/fs/cgroup/memory")
    if v1_root.is_dir():
        cur = v1_root / v1_rel if v1_rel else v1_root
        while True:
            f_lim = cur / "memory.limit_in_bytes"
            f_use = cur / "memory.usage_in_bytes"
            if f_lim.is_file():
                try:
                    raw_lim = f_lim.read_text(encoding="utf-8").strip()
                except OSError:
                    return -1
                if not raw_lim.isdigit():
                    return -1
                lim = int(raw_lim)
                # Kernel uses ~2^63-4096 when unlimited
                if 0 <= lim < (1 << 60):
                    if not f_use.is_file():
                        return -1
                    try:
                        raw_use = f_use.read_text(encoding="utf-8").strip()
                    except OSError:
                        return -1
                    if not raw_use.isdigit():
                        return -1
                    avail_candidates.append(max(0, lim - int(raw_use)))
            if cur == v1_root or cur.parent == cur:
                break
            cur = cur.parent

    return min(avail_candidates) if avail_candidates else None


def _parse_slurm_mem_str_to_bytes(raw: str) -> int:
    """Parse Slurm mem string (bare MiB or K/M/G/T suffix). Returns -1 if malformed (fail-closed)."""
    s = raw.strip()
    m = re.fullmatch(r"([0-9]+)([KMGTkmgt])?", s)
    if not m:
        return -1
    val = int(m.group(1))
    if val <= 0:
        return -1
    unit = (m.group(2) or "M").upper()
    mult = {"K": 1024, "M": MIB, "G": GIB, "T": 1024 ** 4}[unit]
    return val * mult


def _read_slurm_limit_bytes() -> int | None:
    mpn = os.environ.get("SLURM_MEM_PER_NODE", "").strip()
    if mpn:
        return _parse_slurm_mem_str_to_bytes(mpn)
    mpc = os.environ.get("SLURM_MEM_PER_CPU", "").strip()
    if mpc:
        per_cpu = _parse_slurm_mem_str_to_bytes(mpc)
        if per_cpu < 0:
            return -1
        cpt = os.environ.get("SLURM_CPUS_PER_TASK", "").strip()
        if cpt:
            if not cpt.isdigit() or int(cpt) <= 0:
                return -1
            cpus = int(cpt)
        else:
            cpus = 1
        return per_cpu * cpus
    return None


def _read_rlimit_as_soft_bytes() -> int | None:
    if resource is None or not hasattr(resource, "RLIMIT_AS"):
        return None
    try:
        soft, _ = resource.getrlimit(resource.RLIMIT_AS)
    except (OSError, ValueError):
        return None
    if soft == resource.RLIM_INFINITY or soft < 0:
        return None
    return int(soft)


def probe_live_ram_budget() -> dict[str, int | None]:
    rss, vmsz = _read_proc_self_status_bytes()
    return {
        "host_mem_avail_bytes": _read_proc_meminfo_available_bytes(),
        "cgroup_avail_bytes": _read_cgroup_avail_bytes(),
        "slurm_limit_bytes": _read_slurm_limit_bytes(),
        "current_rss_bytes": rss,
        "rlimit_as_soft_bytes": _read_rlimit_as_soft_bytes(),
        "current_virtual_bytes": vmsz,
    }


def evaluate_cpu_ram_preflight(
    workload: str,
    *,
    host_mem_avail_bytes: int | None = None,
    cgroup_avail_bytes: int | None = None,
    slurm_limit_bytes: int | None = None,
    current_rss_bytes: int | None = None,
    rlimit_as_soft_bytes: int | None = None,
    current_virtual_bytes: int | None = None,
) -> dict[str, Any]:
    """W1G-02 (v2.2) 4-term fail-closed CPU RAM preflight before any array allocation."""
    if workload not in WAVE1G_RAM_MIN_GIB:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_RAM",
            "workload": workload,
            "reason": f"unknown_workload:{workload!r}",
            "eff_avail_bytes": 0,
            "required_bytes": None,
        }

    req_gib = WAVE1G_RAM_MIN_GIB[workload]
    req_bytes = req_gib * GIB
    reasons: list[str] = []
    terms: dict[str, int] = {}

    # Term 1: Host MemAvailable
    if not _is_nonneg_int(host_mem_avail_bytes):
        reasons.append("host_mem_avail_unreadable")
    else:
        terms["host_mem_avail_bytes"] = int(host_mem_avail_bytes)

    # Term 2: cgroup remaining headroom (when finite)
    if cgroup_avail_bytes is not None:
        if not _is_nonneg_int(cgroup_avail_bytes):
            reasons.append("cgroup_avail_invalid")
        else:
            terms["cgroup_avail_bytes"] = int(cgroup_avail_bytes)

    # Term 3: Finite Slurm allocation minus current VmRSS
    if slurm_limit_bytes is not None:
        if not _is_nonneg_int(slurm_limit_bytes):
            reasons.append("slurm_limit_invalid")
        elif not _is_nonneg_int(current_rss_bytes):
            reasons.append("slurm_limit_set_but_current_rss_unreadable")
        else:
            terms["slurm_remaining_bytes"] = max(0, int(slurm_limit_bytes) - int(current_rss_bytes))

    # Term 4: Finite RLIMIT_AS soft limit minus current VmSize (fail-closed if VmSize unreadable!)
    if rlimit_as_soft_bytes is not None:
        if not _is_nonneg_int(rlimit_as_soft_bytes):
            reasons.append("rlimit_as_soft_invalid")
        elif not _is_nonneg_int(current_virtual_bytes):
            reasons.append("rlimit_as_finite_but_vmsize_unreadable")
        else:
            terms["rlimit_as_remaining_bytes"] = max(0, int(rlimit_as_soft_bytes) - int(current_virtual_bytes))

    if reasons or not terms:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_RAM",
            "workload": workload,
            "required_gib": req_gib,
            "required_bytes": req_bytes,
            "eff_avail_bytes": 0,
            "eff_avail_gib": 0.0,
            "terms": terms,
            "reasons": reasons or ["no_valid_ram_terms"],
        }

    eff_avail = min(terms.values())
    limiting_term = min(terms, key=lambda k: terms[k])
    ok = eff_avail >= req_bytes
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "OK" if ok else "REFUSED_INSUFFICIENT_RAM",
        "workload": workload,
        "required_gib": req_gib,
        "required_bytes": req_bytes,
        "eff_avail_bytes": eff_avail,
        "eff_avail_gib": round(eff_avail / float(GIB), 4),
        "limiting_term": limiting_term,
        "terms": terms,
        "reasons": [] if ok else [f"eff_avail_bytes({eff_avail}) < required_bytes({req_bytes}) via {limiting_term}"],
    }


def parse_nvidia_smi_csv(csv_text: str) -> list[dict[str, Any]]:
    """Parse `nvidia-smi --query-gpu=index,uuid,memory.total,memory.free --format=csv,noheader,nounits`."""
    rows: list[dict[str, Any]] = []
    for ln in csv_text.splitlines():
        s = ln.strip()
        if not s:
            continue
        parts = [p.strip() for p in s.split(",")]
        if len(parts) != 4:
            return []
        try:
            tot = int(round(float(parts[2])))
            free = int(round(float(parts[3])))
        except ValueError:
            return []
        rows.append({"index": parts[0], "uuid": parts[1], "total_mib": tot, "free_mib": free})
    return rows


def evaluate_assigned_gpu_vram_preflight(
    cells_per_d_se: int,
    *,
    assigned_device_id: str,
    nvidia_smi_rows: list[dict[str, Any]],
    gpu_mem_gb: float = 18.0,
) -> dict[str, Any]:
    """W1G-06 + W1GT-05: Match EXACT assigned GPU device ID/UUID AND verify locked producer row-0 ti.init cap >= field floor."""
    if int(cells_per_d_se) not in WAVE1G_VRAM_MIN_MIB:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_VRAM",
            "reason": f"unsupported_cells_per_d_se:{cells_per_d_se}",
            "assigned_device_id": str(assigned_device_id),
            "assigned_free_mib": None,
            "required_mib": None,
            "producer_init_cap_gb": None,
            "field_floor_gib": None,
        }
    req_mib = WAVE1G_VRAM_MIN_MIB[int(cells_per_d_se)]
    field_floor_gib = WAVE1G_VRAM_FIELD_FLOOR_GIB[int(cells_per_d_se)]
    dev_s = str(assigned_device_id).strip()
    if not dev_s or not isinstance(nvidia_smi_rows, list) or len(nvidia_smi_rows) == 0:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_VRAM",
            "reason": "missing_device_id_or_nvidia_smi_rows",
            "assigned_device_id": dev_s,
            "assigned_free_mib": None,
            "required_mib": req_mib,
            "producer_init_cap_gb": None,
            "field_floor_gib": field_floor_gib,
        }
    matched = [
        r for r in nvidia_smi_rows
        if isinstance(r, dict) and (str(r.get("index", "")).strip() == dev_s or str(r.get("uuid", "")).strip() == dev_s)
    ]
    if len(matched) != 1:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_VRAM",
            "reason": f"assigned_device_match_count={len(matched)}_for_{dev_s}",
            "assigned_device_id": dev_s,
            "assigned_free_mib": None,
            "required_mib": req_mib,
            "producer_init_cap_gb": None,
            "field_floor_gib": field_floor_gib,
        }
    row = matched[0]
    free_mib = row.get("free_mib")
    tot_mib = row.get("total_mib")
    if not _is_finite_num(free_mib) or float(free_mib) < 0.0:
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_VRAM",
            "reason": f"invalid_free_mib:{free_mib!r}",
            "assigned_device_id": dev_s,
            "assigned_uuid": row.get("uuid"),
            "assigned_free_mib": None,
            "required_mib": req_mib,
            "producer_init_cap_gb": None,
            "field_floor_gib": field_floor_gib,
        }
    # W1GT-05: Compute exact device_memory_GB cap that locked s3d.query_gpu_mem_mb() (row 0 of nvidia-smi) passes to ti.init()!
    row0 = nvidia_smi_rows[0] if isinstance(nvidia_smi_rows[0], dict) else {}
    r0_tot = row0.get("total_mib")
    r0_free = row0.get("free_mib")
    if not (_is_finite_num(r0_tot) and _is_finite_num(r0_free) and float(r0_tot) > 0.0 and float(r0_free) >= 0.0):
        return {
            "ok": False,
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_VRAM",
            "reason": f"invalid_row0_gpu_metrics:tot={r0_tot!r},free={r0_free!r}",
            "assigned_device_id": dev_s,
            "assigned_uuid": str(row.get("uuid", "")),
            "assigned_free_mib": int(round(float(free_mib))),
            "required_mib": req_mib,
            "producer_init_cap_gb": None,
            "field_floor_gib": field_floor_gib,
        }
    r0_cap_raw = min(float(gpu_mem_gb), round(min(float(r0_tot) * 0.85, float(r0_free) * 0.90) / 1024.0, 1))
    producer_init_cap_gb = max(2.0, r0_cap_raw)
    free_i = int(round(float(free_mib)))
    reasons: list[str] = []
    if free_i < req_mib:
        reasons.append(f"assigned_free_mib({free_i}) < required_mib({req_mib})")
    if producer_init_cap_gb < field_floor_gib:
        reasons.append(
            f"locked_producer_row0_cap_gb({producer_init_cap_gb:.1f}) < field_floor_gib({field_floor_gib:.3f})"
            f" [row0_free_mib={int(round(float(r0_free)))}]"
        )
    ok = len(reasons) == 0
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "OK" if ok else "REFUSED_INSUFFICIENT_VRAM",
        "cells_per_d_se": int(cells_per_d_se),
        "assigned_device_id": dev_s,
        "assigned_index": str(row.get("index", "")),
        "assigned_uuid": str(row.get("uuid", "")),
        "assigned_total_mib": int(round(float(tot_mib))) if _is_finite_num(tot_mib) else None,
        "assigned_free_mib": free_i,
        "required_mib": req_mib,
        "row0_free_mib": int(round(float(r0_free))),
        "producer_init_cap_gb": producer_init_cap_gb,
        "field_floor_gib": field_floor_gib,
        "reason": "; ".join(reasons),
    }


# ---------------------------------------------------------------------------
# 3. W1G-01 & W1G-04: Origin Parity, Full-Precision float64 C1R, Unload FV
# ---------------------------------------------------------------------------

def evaluate_origin_cpu_gpu_parity(
    cpu_origin: dict[str, Any],
    gpu_origin: dict[str, Any],
) -> dict[str, Any]:
    """W1G-01 origin (0,0) CPU vs GPU parity with non-percolating matched disposition."""
    if not (isinstance(cpu_origin, dict) and isinstance(gpu_origin, dict)):
        return {"status": "TECH_ERROR", "topology_parity": "UNCONVERGED_OR_INVALID", "abs_diff": None, "reason": "invalid_origin_dict"}
    c_conv, g_conv = cpu_origin.get("fv_converged"), gpu_origin.get("fv_converged")
    c_perc, g_perc = cpu_origin.get("se_percolating"), gpu_origin.get("se_percolating")
    if c_conv is not True or g_conv is not True:
        return {"status": "TECH_ERROR", "topology_parity": "UNCONVERGED_OR_INVALID", "abs_diff": None, "reason": "origin_fv_unconverged"}
    if not (isinstance(c_perc, bool) and isinstance(g_perc, bool)):
        return {"status": "TECH_ERROR", "topology_parity": "UNCONVERGED_OR_INVALID", "abs_diff": None, "reason": "origin_percolating_non_bool"}
    if c_perc != g_perc:
        return {"status": "TECH_ERROR", "topology_parity": "MISMATCH", "abs_diff": None, "reason": "origin_percolation_mismatch"}
    c_t, g_t = cpu_origin.get("tau2_bulk_fv"), gpu_origin.get("tau2_bulk_fv")
    if not c_perc:
        if c_t is not None or g_t is not None:
            return {"status": "TECH_ERROR", "topology_parity": "UNCONVERGED_OR_INVALID", "abs_diff": None, "reason": "non_percolating_with_nonnull_tau2"}
        return {"status": "SCIENTIFIC_HOLD", "topology_parity": "MATCH_NON_PERCOLATING", "abs_diff": None, "reason": "origin_both_non_percolating"}
    if not (_is_finite_num(c_t) and _is_finite_num(g_t) and float(c_t) > 0.0 and float(g_t) > 0.0):
        return {"status": "TECH_ERROR", "topology_parity": "UNCONVERGED_OR_INVALID", "abs_diff": None, "reason": "percolating_with_invalid_tau2"}
    diff_d = abs(_dec(c_t) - _dec(g_t))
    if diff_d == Decimal("0"):
        return {"status": "OK", "topology_parity": "MATCH_PERCOLATING", "abs_diff": 0.0}
    return {
        "status": "TECH_ERROR",
        "topology_parity": "MATCH_PERCOLATING_VALUE_MISMATCH",
        "abs_diff": float(diff_d),
        "reason": f"origin_tau2_diff={float(diff_d):.6f}",
    }


def evaluate_c1r_roll_w1g(
    base_row: dict[str, Any],
    roll_row: dict[str, Any],
    *,
    tol: float = 1e-6,
    arm_name: str | None = None,
) -> dict[str, Any]:
    """W1G-01 & W1G-04: Primary full-precision float64 C1R check + secondary 4dp/5dp receipt-display record."""
    out_base: dict[str, Any] = {}
    if arm_name is not None:
        out_base["arm"] = arm_name

    if not (isinstance(base_row, dict) and isinstance(roll_row, dict)):
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": None, "receipt_display_match": None, "reason": "invalid_c1r_row"}

    # Secondary receipt-display (4dp/5dp) match record (never overrides primary float64 check!)
    disp_match: str | None = None
    bt_d, rt_d = base_row.get("tau2_bulk_fv"), roll_row.get("tau2_bulk_fv")
    bp_d, rp_d = base_row.get("phi_se_voxel"), roll_row.get("phi_se_voxel")
    if _is_finite_num(bt_d) and _is_finite_num(rt_d) and _is_finite_num(bp_d) and _is_finite_num(rp_d):
        if _dec(bt_d) == _dec(rt_d) and _dec(bp_d) == _dec(rp_d):
            disp_match = "EXACT_RECEIPT_4DP_5DP"
        else:
            disp_match = "DIFF_RECEIPT_4DP_5DP"
    elif bt_d is None and rt_d is None and _is_finite_num(bp_d) and _is_finite_num(rp_d):
        disp_match = "EXACT_RECEIPT_NON_PERCOLATING_5DP" if _dec(bp_d) == _dec(rp_d) else "DIFF_RECEIPT_NON_PERCOLATING_5DP"

    if base_row.get("fv_converged") is not True or roll_row.get("fv_converged") is not True:
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": None, "receipt_display_match": disp_match, "reason": "c1r_fv_unconverged"}

    bp, rp = base_row.get("se_percolating"), roll_row.get("se_percolating")
    if not (isinstance(bp, bool) and isinstance(rp, bool)):
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": None, "receipt_display_match": disp_match, "reason": "c1r_percolating_non_bool"}
    if bp != rp:
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": None, "receipt_display_match": disp_match, "reason": "c1r_percolation_mismatch"}

    b_phi, r_phi = base_row.get("phi_se_raw"), roll_row.get("phi_se_raw")
    if not (_is_finite_num(b_phi) and _is_finite_num(r_phi)):
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": None, "receipt_display_match": disp_match, "reason": "c1r_missing_phi_se_raw"}
    abs_phi_raw = abs(float(b_phi) - float(r_phi))

    if not bp:
        if base_row.get("tau2_raw") is not None or roll_row.get("tau2_raw") is not None:
            return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": abs_phi_raw, "receipt_display_match": disp_match, "reason": "c1r_non_percolating_nonnull_tau2_raw"}
        if abs_phi_raw <= float(tol):
            return {**out_base, "status": "SCIENTIFIC_HOLD_NON_PERCOLATING", "rel_tau2_raw": None, "abs_phi_raw": abs_phi_raw, "receipt_display_match": disp_match, "tol": float(tol)}
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": abs_phi_raw, "receipt_display_match": disp_match, "reason": "c1r_non_percolating_phi_mismatch"}

    b_t, r_t = base_row.get("tau2_raw"), roll_row.get("tau2_raw")
    if not (_is_finite_num(b_t) and _is_finite_num(r_t) and float(b_t) > 0.0 and float(r_t) > 0.0):
        return {**out_base, "status": "TECH_ERROR", "rel_tau2_raw": None, "abs_phi_raw": abs_phi_raw, "receipt_display_match": disp_match, "reason": "c1r_missing_tau2_raw"}
    rel_t = abs(float(b_t) - float(r_t)) / max(abs(float(b_t)), 1e-15)
    if rel_t == 0.0 and abs_phi_raw == 0.0:
        st = "EXACT_FULL_F64"
    elif rel_t <= float(tol) and abs_phi_raw <= float(tol):
        st = "WITHIN_TOL_FULL_F64"
    else:
        st = "TECH_ERROR"
    return {
        **out_base,
        "status": st,
        "rel_tau2_raw": rel_t,
        "abs_phi_raw": abs_phi_raw,
        "receipt_display_match": disp_match,
        "tol": float(tol),
    }


def classify_unload_fv_status(voxel_unload: Any) -> str:
    """W1G-07: Separate report-only unload FV non-convergence from official load gate."""
    if not isinstance(voxel_unload, dict):
        return "UNLOAD_FV_MISSING_REPORT_ONLY"
    conv = voxel_unload.get("fv_converged")
    perc = voxel_unload.get("se_percolating")
    if conv is False:
        return "UNLOAD_FV_NONCONVERGED_REPORT_ONLY"
    if conv is True:
        return "UNLOAD_FV_OK_REPORT_ONLY" if perc is True else "UNLOAD_FV_NON_PERCOLATING_REPORT_ONLY"
    return "UNLOAD_FV_UNKNOWN_REPORT_ONLY"


# ---------------------------------------------------------------------------
# 4. W1G-03: Wave 1F G0 Unique Composite-Key Extraction & Evidence Validation
# ---------------------------------------------------------------------------

def extract_g0_from_w1f_aggregate(agg_path: Path, receipt_path: Path) -> dict[str, Any]:
    """W1G-03: Verify triple SHA-256 whitelist and extract unique G0 row via composite key."""
    agg_p = Path(agg_path)
    rec_p = Path(receipt_path)
    if not agg_p.is_file() or not rec_p.is_file():
        raise ValueError("G0 aggregate or receipt file missing")

    got_agg_sha = sha256_file(agg_p)
    got_rec_sha = sha256_file(rec_p)
    if got_agg_sha != WAVE1G_G0_PIN["aggregate_sha256"]:
        raise ValueError(f"G0 aggregate sha256 mismatch: {got_agg_sha}")
    if got_rec_sha != WAVE1G_G0_PIN["receipt_sha256"]:
        raise ValueError(f"G0 receipt sha256 mismatch: {got_rec_sha}")

    agg = json.loads(agg_p.read_text(encoding="utf-8"))
    rec = json.loads(rec_p.read_text(encoding="utf-8"))

    # Composite key validation on receipt
    if (
        rec.get("name") != WAVE1G_G0_PIN["arm"]
        or rec.get("cells_per_d_se") != WAVE1G_G0_PIN["cells_per_d_se"]
        or rec.get("seed") != WAVE1G_G0_PIN["seed"]
        or not (_is_finite_num(rec.get("platen_mach")) and math.isclose(float(rec["platen_mach"]), WAVE1G_G0_PIN["platen_mach"], abs_tol=1e-12))
        or rec.get("pack_sha256") != WAVE1G_G0_PIN["expected_pack_sha256"]
        or rec.get("label") != WAVE1G_G0_PIN["expected_label"]
        or rec.get("state_npz_sha256") != WAVE1G_G0_PIN["npz_sha256"]
    ):
        raise ValueError("G0 receipt composite key mismatch against pinned Wave 1F arm")

    if agg.get("label") != WAVE1G_G0_PIN["expected_label"]:
        raise ValueError("G0 aggregate label mismatch")

    # Verify aggregate inputs[] row for G0 matches pinned npz_sha256
    in_matches = [it for it in agg.get("inputs", []) if isinstance(it, dict) and it.get("role") == WAVE1G_G0_PIN["arm"]]
    if len(in_matches) != 1:
        raise ValueError(f"G0 aggregate inputs[] expected 1 row, got {len(in_matches)}")
    in_row = in_matches[0]
    if not (
        in_row.get("sha256") == WAVE1G_G0_PIN["npz_sha256"]
        and in_row.get("sha256_expected") == WAVE1G_G0_PIN["npz_sha256"]
        and in_row.get("sha256_after") == WAVE1G_G0_PIN["npz_sha256"]
        and in_row.get("sha256_ok") is True
    ):
        raise ValueError("G0 aggregate inputs[] npz sha256 pin mismatch")

    # Unique row extraction from results[]
    res_matches = [r for r in agg.get("results", []) if isinstance(r, dict) and r.get("arm") == WAVE1G_G0_PIN["arm"]]
    if len(res_matches) != 1:
        raise ValueError(f"G0 aggregate results[] expected 1 row, got {len(res_matches)}")
    row = res_matches[0]
    t2_blk = row.get("tau2_geom16")
    if not isinstance(t2_blk, dict) or t2_blk.get("status") != "OK" or not _is_finite_num(t2_blk.get("tau2_geom16")):
        raise ValueError("G0 aggregate tau2_geom16 block invalid")
    return {
        "arm": WAVE1G_G0_PIN["arm"],
        "cells_per_d_se": WAVE1G_G0_PIN["cells_per_d_se"],
        "seed": WAVE1G_G0_PIN["seed"],
        "platen_mach": WAVE1G_G0_PIN["platen_mach"],
        "pack_sha256": WAVE1G_G0_PIN["expected_pack_sha256"],
        "receipt_sha256": got_rec_sha,
        "aggregate_sha256": got_agg_sha,
        "npz_sha256": WAVE1G_G0_PIN["npz_sha256"],
        "tau2_geom16": float(t2_blk["tau2_geom16"]),
        "tau2_block": t2_blk,
    }


def attach_g0_tau2_from_w1f_aggregate(agg_path: Path, receipt_path: Path) -> dict[str, Any]:
    """Load real Wave 1F G0 receipt and attach verified unique G0 tau2_geom16 + computed origin parity."""
    ext = extract_g0_from_w1f_aggregate(agg_path, receipt_path)
    rec = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
    t2 = dict(ext["tau2_block"])
    offs = t2.get("offsets")
    if isinstance(offs, list) and len(offs) == 16 and isinstance(rec.get("voxel_load"), dict):
        t2["origin_parity"] = evaluate_origin_cpu_gpu_parity(offs[0], rec["voxel_load"])
    rec["tau2_geom16"] = t2
    return rec


def analyze_lid_spikes_split_w1g(
    trace: list[dict[str, Any]],
    *,
    dx_um: float,
    latch_step: int | None = None,
    transient_frames: int = 12,
) -> dict[str, Any]:
    """W1FV2-P2-04 boundary-conserving Stage 1 / Stage 2 transient (12f) / Stage 2 steady spike summary."""
    load_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") in ("load", "load_target")]
    all_tr: list[tuple[float, int]] = []
    for i in range(1, len(load_rows)):
        dpt_mpa = (float(load_rows[i]["p_top_gpa"]) - float(load_rows[i - 1]["p_top_gpa"])) * 1000.0
        all_tr.append((dpt_mpa, int(load_rows[i]["step"])))
    if latch_step is None:
        s1, s2_tr, s2_st = [d for d, _ in all_tr], [], []
    else:
        ls = int(latch_step)
        s1 = [d for d, st in all_tr if st <= ls]
        s2_all = [d for d, st in all_tr if st > ls]
        s2_tr = s2_all[: int(transient_frames)]
        s2_st = s2_all[int(transient_frames):]

    def _sum(vals: list[float]) -> dict[str, Any]:
        return {
            "n_transitions": len(vals),
            "max_dpt_mpa": round(max(vals), 4) if vals else 0.0,
            "ge_4mpa": sum(1 for v in vals if v >= 4.0),
            "ge_8mpa": sum(1 for v in vals if v >= 8.0),
            "ge_12mpa": sum(1 for v in vals if v >= 12.0),
        }

    return {
        "role": "diagnostic_only",
        "dx_um": float(dx_um),
        "latch_step": latch_step,
        "transient_frames": int(transient_frames),
        "all_load": _sum([d for d, _ in all_tr]),
        "stage1": _sum(s1),
        "stage2_transient": _sum(s2_tr),
        "stage2_steady": _sum(s2_st),
    }


def _validate_c1r_roll_record(
    c1r: Any,
    *,
    expected_arm_name: str,
    tag: str,
    allow_non_percolating: bool = True,
) -> tuple[list[str], list[str]]:
    """W1GT-01: Strictly enforce C1R status vs rel_tau2_raw, abs_phi_raw, and tol consistency."""
    tech: list[str] = []
    hold: list[str] = []
    if not isinstance(c1r, dict):
        return [f"{tag}:c1r_invalid_type"], []
    if c1r.get("arm") != expected_arm_name:
        tech.append(f"{tag}:c1r_arm_mismatch:{c1r.get('arm')!r}!={expected_arm_name!r}")
    tol_raw = c1r.get("tol", 1e-6)
    if not _is_finite_num(tol_raw) or not (0.0 < float(tol_raw) <= 1e-6):
        tech.append(f"{tag}:c1r_invalid_tol:{tol_raw!r}")
        tol = 1e-6
    else:
        tol = float(tol_raw)
    cst = c1r.get("status")
    rel_t = c1r.get("rel_tau2_raw")
    abs_phi = c1r.get("abs_phi_raw")
    if cst == "EXACT_FULL_F64":
        if not (_is_finite_num(rel_t) and float(rel_t) == 0.0):
            tech.append(f"{tag}:c1r_exact_nonzero_rel_tau2:{rel_t!r}")
        if not (_is_finite_num(abs_phi) and float(abs_phi) == 0.0):
            tech.append(f"{tag}:c1r_exact_nonzero_abs_phi:{abs_phi!r}")
    elif cst == "WITHIN_TOL_FULL_F64":
        if not (_is_finite_num(rel_t) and 0.0 <= float(rel_t) <= tol):
            tech.append(f"{tag}:c1r_within_tol_rel_tau2_violation:{rel_t!r}")
        if not (_is_finite_num(abs_phi) and 0.0 <= float(abs_phi) <= tol):
            tech.append(f"{tag}:c1r_within_tol_abs_phi_violation:{abs_phi!r}")
    elif cst == "SCIENTIFIC_HOLD_NON_PERCOLATING":
        if not allow_non_percolating:
            tech.append(f"{tag}:c1r_non_perc_not_allowed")
        elif rel_t is not None:
            tech.append(f"{tag}:c1r_non_perc_nonnull_rel:{rel_t!r}")
        elif not (_is_finite_num(abs_phi) and 0.0 <= float(abs_phi) <= tol):
            tech.append(f"{tag}:c1r_non_perc_abs_phi_violation:{abs_phi!r}")
        else:
            hold.append(f"{tag}:c1r_matched_non_percolating")
    else:
        tech.append(f"{tag}:c1r_TECH_ERROR:{cst!r}")
    return tech, hold


def verify_g0_evidence_receipt(ev: Any) -> list[str]:
    """W1G-03 + W1GT-01: Fail-closed validation of G0 physical NPZ C1R + SE/AM floor evidence receipt."""
    if not isinstance(ev, dict):
        return ["g0_evidence_missing_or_invalid_type"]
    errs: list[str] = []
    if ev.get("schema") != "wave1g_g0_c1r_and_floor_evidence_v1":
        errs.append(f"g0_evidence_schema_mismatch:{ev.get('schema')!r}")
    if ev.get("label") != WAVE1G_LABEL:
        errs.append("g0_evidence_label_mismatch")
    for flag in ("physics_result", "stage3_go", "three_dimensional_go"):
        if ev.get(flag) is not False:
            errs.append(f"g0_evidence_{flag}_not_false")
    if ev.get("arm") != WAVE1G_G0_PIN["arm"]:
        errs.append(f"g0_evidence_arm_mismatch:{ev.get('arm')!r}")
    if ev.get("cells_per_d_se") != WAVE1G_G0_PIN["cells_per_d_se"]:
        errs.append("g0_evidence_cells_mismatch")
    if ev.get("seed") != WAVE1G_G0_PIN["seed"]:
        errs.append("g0_evidence_seed_mismatch")
    if not (_is_finite_num(ev.get("platen_mach")) and math.isclose(float(ev["platen_mach"]), WAVE1G_G0_PIN["platen_mach"], abs_tol=1e-12)):
        errs.append("g0_evidence_mach_mismatch")
    if ev.get("pack_sha256") != WAVE1G_G0_PIN["expected_pack_sha256"]:
        errs.append("g0_evidence_pack_sha256_mismatch")
    if ev.get("receipt_sha256") != WAVE1G_G0_PIN["receipt_sha256"]:
        errs.append("g0_evidence_receipt_sha256_mismatch")
    if ev.get("npz_bytes") != WAVE1G_G0_PIN["npz_bytes"]:
        errs.append("g0_evidence_npz_bytes_mismatch")
    if ev.get("npz_sha256_before") != WAVE1G_G0_PIN["npz_sha256"] or ev.get("npz_sha256_after") != WAVE1G_G0_PIN["npz_sha256"]:
        errs.append("g0_evidence_npz_sha256_mismatch")
    if ev.get("floor_se_and_am_ok") is not True:
        errs.append("g0_evidence_floor_not_ok")
    for fk in ("z_min_se_minus_z_floor_dx", "z_min_am_minus_z_floor_dx"):
        fv = ev.get(fk)
        if not _is_finite_num(fv) or float(fv) < -0.6:
            errs.append(f"g0_evidence_{fk}_violation:{fv!r}")
    c1r = ev.get("c1r_roll")
    if c1r is None:
        errs.append("g0_evidence_missing_c1r_roll")
    else:
        c_tech, _ = _validate_c1r_roll_record(
            c1r,
            expected_arm_name=WAVE1G_G0_PIN["arm"],
            tag="g0_evidence",
            allow_non_percolating=False,
        )
        errs.extend(c_tech)
    return errs


# ---------------------------------------------------------------------------
# 5. Arm Completion, Split Height, SE+AM Floor, & Full Receipt Validation
# ---------------------------------------------------------------------------

def classify_w1g_arm_completion(tag: str, arm: Any) -> dict[str, Any]:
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
    for k in ("reached_target", "recontact_after_detach"):
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif not isinstance(arm[k], bool):
            reasons.append(f"invalid_type:{tag}.{k}:{arm[k]!r}")
        else:
            top[k] = arm[k]
    for k in ("detached", "detach_stabilization_complete"):
        if k in arm:
            if not isinstance(arm[k], bool):
                reasons.append(f"invalid_type:{tag}.{k}:{arm[k]!r}")
            else:
                top[k] = arm[k]
    for k in ("recontact_event_count", "nonfinite_count"):
        val = arm.get(k)
        if k not in arm:
            reasons.append(f"missing:{tag}.{k}")
        elif not _is_nonneg_int(val):
            reasons.append(f"invalid_type:{tag}.{k}:{val!r}")
        else:
            top[k] = int(val)
    if reasons:
        return _tech()

    if status == STATUS_PASS:
        if top["recontact_after_detach"] or top["recontact_event_count"] != 0 or not vals["recontact_free"]:
            reasons.append(f"{tag}_pass_with_recontact_field")

    inc: list[str] = []
    if vals["u4_real_load_verified"] != (vals["real_load_reached"] and vals["u4_unload_clean"] and vals["finite_ok"] and vals["detach_ok"]):
        inc.append("u4_real_load_verified_mismatch")
    if "detached" in top and "detach_stabilization_complete" in top:
        if vals["detach_ok"] != (top["detached"] and top["detach_stabilization_complete"] and not top["recontact_after_detach"]):
            inc.append("detach_ok_mismatch")
        if vals["stabilization_complete"] != top["detach_stabilization_complete"]:
            inc.append("stabilization_complete_mismatch")
        if top["detached"] != top["detach_stabilization_complete"]:
            inc.append("detached_vs_stabilization_mismatch")
    if vals["recontact_free"] != (not top["recontact_after_detach"]):
        inc.append("recontact_free_mismatch")
    if vals["finite_ok"] != (top["nonfinite_count"] == 0):
        inc.append("finite_ok_mismatch")
    if top["recontact_after_detach"] != (top["recontact_event_count"] >= 1):
        inc.append("recontact_count_mismatch")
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
        if top["nonfinite_count"] != 0:
            mism.append("incomplete_nonfinite")
        if top.get("detached", True) is not True or top.get("detach_stabilization_complete", True) is not True:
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
    c = WAVE1G_COMMON_SPEC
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
        dens_gen=WAVE1G_DENS_GEN,
    )
    return float(clk["v_wall"])


def check_two_stage_servo_heights_w1g(
    receipt: dict[str, Any],
    *,
    npz_z_after_load: float | None = None,
    npz_z_min_se_box: float | None = None,
    npz_z_min_am_box: float | None = None,
    tol_um: float = 1e-4,
) -> list[str]:
    """W1FV2-P2-01 + W1F-TOOLS3-P3-01: Split target vs hold-end heights AND both SE & AM floor penetration guard."""
    errs: list[str] = []
    box_um = receipt.get("box_um")
    if not isinstance(box_um, list) or len(box_um) != 3 or not all(_is_finite_num(v) for v in box_um):
        return ["missing_or_invalid_box_um"]
    lx = float(box_um[0])
    cells = receipt.get("cells_per_d_se")
    grid = receipt.get("grid")
    if isinstance(grid, list) and len(grid) == 3 and _is_nonneg_int(grid[0]) and int(grid[0]) > 0:
        nx = int(grid[0])
    elif _is_nonneg_int(cells) and int(cells) > 0:
        nx = int(round(lx * int(cells)))
    else:
        return ["missing_or_invalid_grid_and_cells"]
    dx = 1.0 / float(nx)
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

    z_at_target_box = receipt.get("z_at_target_box")
    t_rows = [r for r in trace if isinstance(r, dict) and r.get("phase") == "load_target"]
    if not _is_finite_num(z_at_target_box):
        errs.append("missing_z_at_target_box")
    elif not t_rows:
        errs.append("missing_trace_load_target_rows")
    else:
        z_tgt_above_um = (float(z_at_target_box) - z_floor) * lx
        raw_z_tr_tgt = t_rows[-1].get("z_lid_um")
        if not _is_finite_num(raw_z_tr_tgt):
            errs.append("invalid_trace_load_target_z_lid_um")
        else:
            z_tr_tgt = float(raw_z_tr_tgt)
            if abs(z_tr_tgt - z_tgt_above_um) > max(tol_um, 2e-4):
                errs.append(f"target_height_mismatch: trace={z_tr_tgt:.6f} vs (z_at_target-z_floor)*lx={z_tgt_above_um:.6f}")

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
            raw_z_tr_hold = h_rows[-1].get("z_lid_um")
            if not _is_finite_num(raw_z_tr_hold):
                errs.append("invalid_trace_hold_servo_z_lid_um")
            else:
                z_tr_hold = float(raw_z_tr_hold)
                if abs(z_tr_hold - z_end_above_um) > max(tol_um, 2e-4):
                    errs.append(f"hold_end_trace_mismatch: trace={z_tr_hold:.6f} vs (z_after-z_floor)*lx={z_end_above_um:.6f}")
        vl = receipt.get("voxel_load") or {}
        vg = vl.get("vox_grid")
        if isinstance(vg, list) and len(vg) == 3 and _is_nonneg_int(vg[2]) and int(vg[2]) > 0:
            z_vox_um = float(vg[2]) * dx_um
            if abs(z_vox_um - z_end_above_um) > 0.5 * dx_um + 1e-3:
                errs.append(f"hold_end_voxel_mismatch: vox_grid[2]*dx_um={z_vox_um:.6f} vs {z_end_above_um:.6f}")
        if npz_z_after_load is not None:
            if not _is_finite_num(npz_z_after_load) or abs(float(npz_z_after_load) * lx - float(z_after) * lx) > max(tol_um, 1e-4):
                errs.append(f"hold_end_npz_mismatch: npz={npz_z_after_load!r} vs receipt={float(z_after):.6f}")

    # W1F-TOOLS3-P3-01: check BOTH SE and AM particle floors >= z_floor - 0.6 * dx
    if npz_z_min_se_box is not None:
        if not _is_finite_num(npz_z_min_se_box) or float(npz_z_min_se_box) < z_floor - 0.6 * dx:
            errs.append(f"se_floor_penetration: z_min_se={npz_z_min_se_box!r} < z_floor-0.6dx={z_floor - 0.6*dx:.6f}")
    if npz_z_min_am_box is not None:
        if not _is_finite_num(npz_z_min_am_box) or float(npz_z_min_am_box) < z_floor - 0.6 * dx:
            errs.append(f"am_floor_penetration: z_min_am={npz_z_min_am_box!r} < z_floor-0.6dx={z_floor - 0.6*dx:.6f}")
    return errs


def _npz_floor_check_kwargs_w1g(
    npz_path: Path | None,
    *,
    cells_per_d_se: int | None = None,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1F-TOOLS3-P3-01 + W1GT-03 + W1GT-04: RAM-gated, single-read, exception-safe SE/AM floor extraction."""
    if npz_path is None:
        return {}
    p = Path(npz_path)
    if not p.is_file():
        return {"npz_path": p}

    # W1GT-04: Determine workload and run W1G-02 RAM preflight BEFORE reading se_pts_load / am_pts_load!
    if cells_per_d_se is not None:
        workload = _select_ram_workload(int(cells_per_d_se), is_layer2=False)
    else:
        workload = "12c_compacted"
        try:
            with np.load(p, allow_pickle=False) as z_meta:
                if "nx" in z_meta.files and "lx_um" in z_meta.files:
                    nx_m = int(z_meta["nx"][0])
                    lx_m = float(z_meta["lx_um"][0])
                    cells_m = max(1, int(round(nx_m / max(lx_m, 1e-9))))
                    workload = _select_ram_workload(cells_m, is_layer2=False)
        except Exception as exc:
            return {"npz_load_error": f"{type(exc).__name__}:{exc}", "npz_path": p}

    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else probe_live_ram_budget()
    ram_chk = evaluate_cpu_ram_preflight(workload, **ram_kwargs)
    if not ram_chk["ok"]:
        return {
            "ram_preflight_error": f"REFUSED_INSUFFICIENT_RAM:{workload}:eff_avail_gib={ram_chk.get('eff_avail_gib')}",
            "npz_path": p,
        }

    # W1GT-03 & W1GT-04: Catch corrupt NPZ cleanly, require finite z_after_load & non-empty finite (N,3) SE/AM arrays, single read each!
    try:
        with np.load(p, allow_pickle=False) as z:
            if "z_after_load" not in z.files:
                return {"npz_load_error": "missing_required_npz_field:z_after_load", "npz_path": p}
            z_arr = np.asarray(z["z_after_load"]).ravel()
            if z_arr.size < 1 or not _is_finite_num(z_arr[0]):
                return {"npz_load_error": "invalid_or_nonfinite_npz_field:z_after_load", "npz_path": p}
            z_after = float(z_arr[0])

            if "se_pts_load" not in z.files:
                return {"npz_load_error": "missing_required_npz_field:se_pts_load", "npz_path": p}
            se_arr = np.asarray(z["se_pts_load"])
            if se_arr.ndim != 2 or se_arr.shape[0] < 1 or se_arr.shape[1] != 3 or not bool(np.all(np.isfinite(se_arr))):
                return {"npz_load_error": f"invalid_or_empty_npz_field:se_pts_load:shape={se_arr.shape}", "npz_path": p}
            z_min_se = float(np.min(se_arr[:, 2]))

            if "am_pts_load" not in z.files:
                return {"npz_load_error": "missing_required_npz_field:am_pts_load", "npz_path": p}
            am_arr = np.asarray(z["am_pts_load"])
            if am_arr.ndim != 2 or am_arr.shape[0] < 1 or am_arr.shape[1] != 3 or not bool(np.all(np.isfinite(am_arr))):
                return {"npz_load_error": f"invalid_or_empty_npz_field:am_pts_load:shape={am_arr.shape}", "npz_path": p}
            z_min_am = float(np.min(am_arr[:, 2]))
    except Exception as exc:
        return {"npz_load_error": f"{type(exc).__name__}:{exc}", "npz_path": p}

    return {
        "npz_z_after_load": z_after,
        "npz_z_min_se_box": z_min_se,
        "npz_z_min_am_box": z_min_am,
        "npz_path": p,
    }


def validate_w1g_arm_receipt(
    receipt: dict[str, Any],
    *,
    expected_arm_name: str | None = None,
    npz_z_after_load: float | None = None,
    npz_z_min_se_box: float | None = None,
    npz_z_min_am_box: float | None = None,
    npz_path: Path | None = None,
    npz_load_error: str | None = None,
    ram_preflight_error: str | None = None,
) -> list[str]:
    """Fail-closed validation of a Wave 1G arm receipt (covering G0..G6, W1G-01/03/04/07, W1F-TOOLS3-P3-01, W1GT-03/04)."""
    if not isinstance(receipt, dict):
        return ["invalid_receipt_type"]
    name = str(receipt.get("name", ""))
    if expected_arm_name is not None and name != expected_arm_name:
        return [f"arm_role_name_mismatch:{name!r}!={expected_arm_name!r}"]
    spec = WAVE1G_REGISTERED_ARMS.get(name)
    if spec is None:
        return [f"unregistered_arm_name={name!r}"]

    errs: list[str] = []
    if ram_preflight_error:
        errs.append(f"npz_ram_preflight_refused:{ram_preflight_error}")
    if npz_load_error:
        errs.append(f"npz_load_error:{npz_load_error}")
    c = WAVE1G_COMMON_SPEC
    exp_label = WAVE1G_G0_PIN["expected_label"] if spec["reuse_pinned"] else WAVE1G_LABEL
    if receipt.get("label") != exp_label:
        errs.append(f"label_mismatch:{receipt.get('label')!r}!={exp_label!r}")
    for flag in ("physics_result", "stage3_go", "three_dimensional_go"):
        if receipt.get(flag) is not False:
            errs.append(f"{flag}_not_false")
    if receipt.get("dens_gen") != WAVE1G_DENS_GEN:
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
    if "damp_load_dev_zeta" in receipt and not (_is_finite_num(receipt.get("damp_load_dev_zeta")) and math.isclose(float(receipt["damp_load_dev_zeta"]), c["damp_load_dev"], abs_tol=1e-12)):
        errs.append("damp_load_dev_mismatch")
    if "damp_unload_zeta" in receipt and not (_is_finite_num(receipt.get("damp_unload_zeta")) and math.isclose(float(receipt["damp_unload_zeta"]), c["damp_unload"], abs_tol=1e-12)):
        errs.append("damp_unload_mismatch")

    # Arm-specific role binding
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

    exp_pack = WAVE1G_SEED_PACK_SHA256.get(spec["seed"])
    if exp_pack is not None and receipt.get("pack_sha256") != exp_pack:
        errs.append(f"pack_sha256_mismatch:{receipt.get('pack_sha256')!r}")

    # v_wall clock match <= 0.01%
    vw = receipt.get("v_wall")
    if not _is_finite_num(vw) or float(vw) <= 0.0:
        errs.append(f"invalid_v_wall:{vw!r}")
    else:
        vw_exp = _expected_v_wall_for_spec(spec)
        rel_vw = abs(_dec(vw) - _dec(vw_exp)) / _dec(vw_exp)
        if rel_vw > WAVE1G_THRESHOLDS["v_wall_rel_max"]:
            errs.append(f"v_wall_clock_mismatch:rel={float(rel_vw):.6f}>0.0001")

    # state_npz_sha256 binding
    npz_sha = receipt.get("state_npz_sha256")
    if not _is_hex64(npz_sha):
        errs.append(f"invalid_state_npz_sha256:{npz_sha!r}")
    elif spec["reuse_pinned"] and npz_sha != WAVE1G_G0_PIN["npz_sha256"]:
        errs.append("g0_state_npz_sha256_pin_mismatch")
    elif npz_path is not None:
        if not Path(npz_path).is_file() or sha256_file(Path(npz_path)) != npz_sha:
            errs.append("state_npz_sha256_file_mismatch")

    # Completion rule (na)
    comp = classify_w1g_arm_completion(name, receipt)
    errs.extend(comp["tech_reasons"])

    # Nested voxel_load checks (load FV non-convergence is ALWAYS TECH_ERROR; unload FV is report-only!)
    vl = receipt.get("voxel_load")
    if not isinstance(vl, dict):
        errs.append("missing_voxel_load")
    else:
        if vl.get("se_grain_ids_valid") is not True:
            errs.append("se_grain_ids_invalid")
        ds_val = vl.get("downsample_used")
        if not (_is_nonneg_int(ds_val) and int(ds_val) == 1):
            errs.append("voxel_downsample_not_1")
        if vl.get("fv_converged") is not True:
            errs.append("load_fv_not_converged")
        if not isinstance(vl.get("se_percolating"), bool):
            errs.append("voxel_load_se_percolating_non_bool")

    # Pinned BC & two-stage servo parameters
    for k, want in WAVE1G_PINNED_SERVO.items():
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
    hsv = receipt.get("hold_servo_max_abs_v_over_vslow")
    if hsv is not None and not _is_finite_num(hsv):
        errs.append(f"nonfinite_hold_servo_max_abs_v_over_vslow={hsv!r}")

    errs.extend(
        check_two_stage_servo_heights_w1g(
            receipt,
            npz_z_after_load=npz_z_after_load,
            npz_z_min_se_box=npz_z_min_se_box,
            npz_z_min_am_box=npz_z_min_am_box,
        )
    )
    return errs


# ---------------------------------------------------------------------------
# 6. Locked Mechanical & Transport Helpers + Stage 1 & Stage 2 Evaluators
# ---------------------------------------------------------------------------

def _estimate_w_ext_hold_servo(rec: dict[str, Any]) -> float | None:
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


def _check_arm_mechanical(rec: Any) -> tuple[list[str], dict[str, Any]]:
    if not isinstance(rec, dict):
        return ["invalid_receipt_type"], {"p_target_rel_devs": {}, "w_ext_hold_over_load": None, "hold_servo_max_abs_v_over_vslow": None}
    fails: list[str] = []
    if not _is_finite_num(rec.get("target_gpa")) or float(rec["target_gpa"]) <= 0.0:
        return ["missing_target_gpa"], {"p_target_rel_devs": {}, "w_ext_hold_over_load": None, "hold_servo_max_abs_v_over_vslow": None}
    target = _dec(rec["target_gpa"])
    p_tol = WAVE1G_THRESHOLDS["target_pressure_rel_max"]
    ke_tol = WAVE1G_THRESHOLDS["ke_over_wext_max"]
    if not rec.get("reached_target"):
        fails.append("did_not_reach_target")
    p_devs: dict[str, float] = {}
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
    hsv_raw = rec.get("hold_servo_max_abs_v_over_vslow")
    hsv_clean = float(hsv_raw) if _is_finite_num(hsv_raw) else None
    if hsv_raw is not None and hsv_clean is None:
        fails.append("nonfinite_hold_servo_max_abs_v_over_vslow")
    qc = {
        "p_target_rel_devs": p_devs,
        "w_ext_hold_est": w_hold,
        "w_ext_hold_over_load": (w_hold / w_ext) if (w_hold is not None and w_ext > 0.0) else None,
        "hold_servo_max_abs_v_over_vslow": hsv_clean,
    }
    return fails, qc


def _pair_pressure_parity(rec_a: Any, rec_b: Any, *, prefix: str = "") -> tuple[list[str], dict[str, float]]:
    if not (isinstance(rec_a, dict) and isinstance(rec_b, dict)):
        return [f"{prefix}invalid_receipt_type"], {}
    if not (_is_finite_num(rec_a.get("target_gpa")) and float(rec_a["target_gpa"]) > 0.0):
        return [f"{prefix}missing_target_gpa"], {}
    target = _dec(rec_a["target_gpa"])
    tol = WAVE1G_THRESHOLDS["pair_pressure_rel_max"]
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


def _check_arm_tau2_w1g(rec: Any, *, expected_arm_name: str, tag: str) -> tuple[list[str], list[str], float | None]:
    """W1G-01 & W1G-04 per-arm transport check with cross-recomputation of 16-offset aggregate and origin parity."""
    if not isinstance(rec, dict):
        return [f"{tag}:invalid_receipt_type"], [], None
    tech: list[str] = []
    hold: list[str] = []
    tb = rec.get("tau2_geom16")
    if not isinstance(tb, dict):
        return [f"{tag}:missing_tau2_geom16"], [], None

    is_g0 = expected_arm_name == WAVE1G_G0_PIN["arm"]
    st = tb.get("status")
    n_off = tb.get("n_offsets")
    n_conv = tb.get("n_converged")
    n_perc = tb.get("n_percolating")
    if n_off != 16 or n_conv != 16:
        tech.append(f"{tag}:tau2_offsets_or_fv_unconverged(n_off={n_off},n_conv={n_conv})")

    # Require 16 raw offsets with exact 1:1 TAU2_16_OFFSETS coordinates, recompute aggregate, and score from raw offsets (W1GT-01)!
    offsets = tb.get("offsets")
    recomp_tau2_g16: float | None = None
    if not isinstance(offsets, list) or len(offsets) != 16 or not all(isinstance(o, dict) for o in offsets):
        tech.append(f"{tag}:tau2_offsets_missing_or_len_not_16")
    else:
        re_agg = aggregate_tau2_geom16_w1g(offsets)
        if re_agg.get("status") != st:
            tech.append(f"{tag}:tau2_status_mismatch_vs_offsets({st!r}!={re_agg.get('status')!r}:{re_agg.get('reason','')})")
        if re_agg.get("n_converged") != n_conv or re_agg.get("n_percolating") != n_perc:
            tech.append(f"{tag}:tau2_counts_mismatch_vs_offsets")
        if re_agg.get("status") == "OK":
            recomp_tau2_g16 = float(re_agg["tau2_geom16"])
            if not (_is_finite_num(tb.get("tau2_geom16")) and math.isclose(float(tb["tau2_geom16"]), recomp_tau2_g16, rel_tol=1e-9, abs_tol=1e-9)):
                tech.append(f"{tag}:tau2_geom16_value_mismatch_vs_offsets")
        vl = rec.get("voxel_load")
        if isinstance(vl, dict):
            re_op = evaluate_origin_cpu_gpu_parity(offsets[0], vl)
            if re_op["status"] == "TECH_ERROR":
                tech.append(f"{tag}:recomputed_origin_parity_TECH_ERROR:{re_op.get('reason','')}")
            elif re_op["status"] == "SCIENTIFIC_HOLD":
                hold.append(f"{tag}:recomputed_origin_matched_non_percolating")

    # Origin CPU vs GPU parity block (REQUIRED for new G1..G6; optional if absent on pinned G0 since recomputed above)
    op = tb.get("origin_parity")
    if op is None:
        if not is_g0:
            tech.append(f"{tag}:missing_origin_parity")
    elif isinstance(op, dict):
        op_st = op.get("status")
        op_top = op.get("topology_parity")
        if op_st == "TECH_ERROR":
            tech.append(f"{tag}:origin_parity_TECH_ERROR")
        elif op_st == "SCIENTIFIC_HOLD":
            if op_top != "MATCH_NON_PERCOLATING" or op.get("abs_diff") is not None:
                tech.append(f"{tag}:origin_parity_invalid_non_perc_record")
            else:
                hold.append(f"{tag}:origin_matched_non_percolating")
        elif op_st == "OK":
            if op_top != "MATCH_PERCOLATING" or not (_is_finite_num(op.get("abs_diff")) and float(op["abs_diff"]) == 0.0):
                tech.append(f"{tag}:origin_parity_invalid_ok_record")
        else:
            tech.append(f"{tag}:origin_parity_unknown_status:{op_st!r}")
    else:
        tech.append(f"{tag}:origin_parity_invalid_type")

    # C1R roll check (REQUIRED for new G1..G6; G0 validated via mandatory g0_evidence; W1GT-01 residual checks)
    c1r = tb.get("c1r_roll")
    if c1r is None:
        if not is_g0:
            tech.append(f"{tag}:missing_c1r_roll")
    else:
        c_tech, c_hold = _validate_c1r_roll_record(
            c1r,
            expected_arm_name=expected_arm_name,
            tag=tag,
            allow_non_percolating=True,
        )
        tech.extend(c_tech)
        hold.extend(c_hold)

    # 16-offset aggregate status
    if st == "TECH_ERROR":
        tech.append(f"{tag}:tau2_geom16_TECH_ERROR")
    elif st == "SCIENTIFIC_HOLD":
        if tb.get("tau2_geom16") is not None or not (_is_nonneg_int(n_perc) and int(n_perc) < 16):
            tech.append(f"{tag}:tau2_geom16_inconsistent_hold")
        else:
            hold.append(f"{tag}:tau2_geom16_non_percolating_HOLD")
    elif st == "OK":
        if n_perc != 16 or not _is_finite_num(tb.get("tau2_geom16")) or float(tb["tau2_geom16"]) <= 0.0:
            tech.append(f"{tag}:tau2_geom16_inconsistent_ok")
    else:
        tech.append(f"{tag}:tau2_geom16_unknown_status:{st!r}")

    if tech or hold or recomp_tau2_g16 is None:
        return tech, hold, None
    return [], [], recomp_tau2_g16


def _tau2_pair_rel_w1g(
    rec_a: dict[str, Any],
    rec_b: dict[str, Any],
    *,
    name_a: str,
    name_b: str,
    tol: Decimal,
    prefix: str = "",
) -> tuple[list[str], list[str], float | None]:
    ta_tech, ta_hold, va = _check_arm_tau2_w1g(rec_a, expected_arm_name=name_a, tag=f"{prefix}A")
    tb_tech, tb_hold, vb = _check_arm_tau2_w1g(rec_b, expected_arm_name=name_b, tag=f"{prefix}B")
    tech = ta_tech + tb_tech
    hold = ta_hold + tb_hold
    if tech or hold or va is None or vb is None:
        return tech, hold, None

    # W1GT-01: Exact arbitrary-precision rational geometric-mean comparison (zero float rounding error on non-uniform ties!)
    # abs(GM(A) - GM(B)) / max(GM(A), GM(B)) < tol  <=>  min(P, Q) * d^16 > max(P, Q) * n^16 where n/d = 1 - tol.
    offs_a = rec_a["tau2_geom16"]["offsets"]
    offs_b = rec_b["tau2_geom16"]["offsets"]
    prod_a_f = Fraction(1, 1)
    prod_b_f = Fraction(1, 1)
    for ra, rb in zip(offs_a, offs_b):
        prod_a_f *= Fraction(str(ra["tau2_bulk_fv"]))
        prod_b_f *= Fraction(str(rb["tau2_bulk_fv"]))
    one_minus_tol = Fraction(Decimal("1") - tol)
    p_min = min(prod_a_f, prod_b_f)
    p_max = max(prod_a_f, prod_b_f)
    passed_strict = (p_min * (one_minus_tol.denominator ** 16)) > (p_max * (one_minus_tol.numerator ** 16))

    # High-precision 50-digit Decimal display value for rel_tau2_geom16
    with localcontext() as ctx:
        ctx.prec = 50
        pa_d = Decimal(1)
        pb_d = Decimal(1)
        for ra, rb in zip(offs_a, offs_b):
            pa_d *= Decimal(str(ra["tau2_bulk_fv"]))
            pb_d *= Decimal(str(rb["tau2_bulk_fv"]))
        ga_d = pa_d.sqrt().sqrt().sqrt().sqrt()
        gb_d = pb_d.sqrt().sqrt().sqrt().sqrt()
        rel_d = abs(ga_d - gb_d) / max(ga_d, gb_d)

    if not passed_strict:
        hold.append(f"{prefix}rel_tau2_geom16={float(rel_d):.6f}>={float(tol)}")
    return tech, hold, float(rel_d)


def _eval_single_seed_refine_pair(
    arm_10c: dict[str, Any],
    arm_12c: dict[str, Any],
    *,
    name_10c: str,
    name_12c: str,
    seed_tag: str,
    npz_10c: Path | None = None,
    npz_12c: Path | None = None,
) -> dict[str, Any]:
    tech = (
        [f"{seed_tag}_10c:{e}" for e in validate_w1g_arm_receipt(
            arm_10c, expected_arm_name=name_10c,
            **_npz_floor_check_kwargs_w1g(npz_10c, cells_per_d_se=WAVE1G_REGISTERED_ARMS[name_10c]["cells_per_d_se"]),
        )]
        + [f"{seed_tag}_12c:{e}" for e in validate_w1g_arm_receipt(
            arm_12c, expected_arm_name=name_12c,
            **_npz_floor_check_kwargs_w1g(npz_12c, cells_per_d_se=WAVE1G_REGISTERED_ARMS[name_12c]["cells_per_d_se"]),
        )]
    )
    mech: list[str] = []
    trans: list[str] = []

    if not (isinstance(arm_10c, dict) and isinstance(arm_12c, dict)):
        return {
            "seed_tag": seed_tag,
            "mechanical_verdict": "TECH_ERROR",
            "transport_verdict": "TECH_ERROR",
            "tech_reasons": tech or [f"{seed_tag}:invalid_receipt_type"],
            "mech_reasons": [],
            "transport_reasons": [],
            "d_phi_deformed_j_load": None,
            "d_f_am_top_hold_end": None,
            "rel_tau2_geom16": None,
            "pair_pressure_parity": {},
            "qc": {},
        }

    if arm_10c.get("pack_sha256") != arm_12c.get("pack_sha256"):
        tech.append(f"{seed_tag}:pack_sha256_mismatch")

    m10, qc10 = _check_arm_mechanical(arm_10c)
    m12, qc12 = _check_arm_mechanical(arm_12c)
    mech.extend([f"{seed_tag}_10c:{x}" for x in m10] + [f"{seed_tag}_12c:{x}" for x in m12])
    pf, ppar = _pair_pressure_parity(arm_10c, arm_12c, prefix=f"{seed_tag}:")
    mech.extend(pf)

    pk, fk = WAVE1G_GATE_KEYS["phi_primary"], WAVE1G_GATE_KEYS["f_am_primary"]
    d_phi = d_fam = None
    if _is_finite_num(arm_10c.get(pk)) and _is_finite_num(arm_12c.get(pk)):
        d_phi_d = abs(_dec(arm_10c[pk]) - _dec(arm_12c[pk]))
        d_phi = float(d_phi_d)
        if not (d_phi_d < WAVE1G_THRESHOLDS["ref_d_phi"]):
            mech.append(f"{seed_tag}:d_phi={d_phi:.6f}>=0.01")
    else:
        tech.append(f"{seed_tag}:missing_{pk}")

    if _is_finite_num(arm_10c.get(fk)) and _is_finite_num(arm_12c.get(fk)):
        d_fam_d = abs(_dec(arm_10c[fk]) - _dec(arm_12c[fk]))
        d_fam = float(d_fam_d)
        if not (d_fam_d < WAVE1G_THRESHOLDS["ref_d_f_am"]):
            mech.append(f"{seed_tag}:d_f_am={d_fam:.6f}>=0.05")
    else:
        tech.append(f"{seed_tag}:missing_{fk}")

    t_tech, t_hold, rel_t2 = _tau2_pair_rel_w1g(
        arm_10c, arm_12c, name_a=name_10c, name_b=name_12c, tol=WAVE1G_THRESHOLDS["ref_rel_tau2"], prefix=f"{seed_tag}:"
    )
    tech.extend(t_tech)
    trans.extend(t_hold)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "seed_tag": seed_tag,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "d_phi_deformed_j_load": d_phi,
        "d_f_am_top_hold_end": d_fam,
        "rel_tau2_geom16": rel_t2,
        "pair_pressure_parity": ppar,
        "qc": {"arm_10c": qc10, "arm_12c": qc12},
    }


def evaluate_w1g_refine_stage1(
    g0: dict[str, Any],
    g1: dict[str, Any],
    g2: dict[str, Any],
    g3: dict[str, Any],
    *,
    g0_evidence: dict[str, Any] | None,
    g0_npz: Path | None = None,
    g1_npz: Path | None = None,
    g2_npz: Path | None = None,
    g3_npz: Path | None = None,
) -> dict[str, Any]:
    """EVAL_W1G_REFINE_10C_12C (Stage 1): 2-seed strict AND gate with W1G-01/03/04/07 enforcement."""
    ev_errs = verify_g0_evidence_receipt(g0_evidence)
    s101 = _eval_single_seed_refine_pair(
        g0, g1,
        name_10c="w1f_m3_mu25_v0025_10c_s101",
        name_12c="w1g_m3_mu25_v0025_12c_s101",
        seed_tag="s101",
        npz_10c=g0_npz,
        npz_12c=g1_npz,
    )
    s202 = _eval_single_seed_refine_pair(
        g2, g3,
        name_10c="w1g_m3_mu25_v0025_10c_s202",
        name_12c="w1g_m3_mu25_v0025_12c_s202",
        seed_tag="s202",
        npz_10c=g2_npz,
        npz_12c=g3_npz,
    )

    tech_all = list(ev_errs) + list(s101["tech_reasons"]) + list(s202["tech_reasons"])
    if isinstance(g0, dict) and isinstance(g2, dict) and g0.get("pack_sha256") == g2.get("pack_sha256"):
        tech_all.append("stage1_seeds_pack_sha256_not_distinct")

    if tech_all:
        mech_v = "TECH_ERROR"
        trans_v = "TECH_ERROR"
    else:
        mech_v = _combine_verdicts([s101["mechanical_verdict"], s202["mechanical_verdict"]])
        trans_v = _combine_verdicts([s101["transport_verdict"], s202["transport_verdict"]])

    stage2_eligible = bool(mech_v == "GO" and trans_v == "GO")
    return {
        "gate": "EVAL_W1G_REFINE_10C_12C",
        "stage": 1,
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "contact_area_role": "diagnostic_only",
        "contact_area_gated": False,
        "auto_rerun_on_recontact": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "stage2_eligible": stage2_eligible,
        "g0_evidence_errors": ev_errs,
        "tech_reasons": tech_all,
        "mech_reasons": s101["mech_reasons"] + s202["mech_reasons"],
        "transport_reasons": s101["transport_reasons"] + s202["transport_reasons"],
        "seeds": {"s101": s101, "s202": s202},
        "unload_fv_status": {
            "g0": classify_unload_fv_status(g0.get("voxel_unload") if isinstance(g0, dict) else None),
            "g1": classify_unload_fv_status(g1.get("voxel_unload") if isinstance(g1, dict) else None),
            "g2": classify_unload_fv_status(g2.get("voxel_unload") if isinstance(g2, dict) else None),
            "g3": classify_unload_fv_status(g3.get("voxel_unload") if isinstance(g3, dict) else None),
        },
        "completion_class": {
            "g0": classify_w1g_arm_completion("g0", g0)["completion_class"],
            "g1": classify_w1g_arm_completion("g1", g1)["completion_class"],
            "g2": classify_w1g_arm_completion("g2", g2)["completion_class"],
            "g3": classify_w1g_arm_completion("g3", g3)["completion_class"],
        },
    }


def evaluate_w1g_qs_10c(
    g0: dict[str, Any],
    g4: dict[str, Any],
    *,
    g0_evidence: dict[str, Any] | None,
    g0_npz: Path | None = None,
    g4_npz: Path | None = None,
) -> dict[str, Any]:
    """Stage 2 EVAL_W1G_QS_10C (G0 v0025 vs G4 v00125), exact Decimal strict '<'."""
    tech = (
        verify_g0_evidence_receipt(g0_evidence)
        + validate_w1g_arm_receipt(g0, expected_arm_name="w1f_m3_mu25_v0025_10c_s101", **_npz_floor_check_kwargs_w1g(g0_npz, cells_per_d_se=10))
        + validate_w1g_arm_receipt(g4, expected_arm_name="w1g_m3_mu25_v00125_10c_s101", **_npz_floor_check_kwargs_w1g(g4_npz, cells_per_d_se=10))
    )
    mech: list[str] = []
    trans: list[str] = []
    if not (isinstance(g0, dict) and isinstance(g4, dict)):
        return {
            "gate": "EVAL_W1G_QS_10C",
            "stage": 2,
            "label": WAVE1G_LABEL,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "z_alignment_tested": False,
            "mechanical_verdict": "TECH_ERROR",
            "transport_verdict": "TECH_ERROR",
            "tech_reasons": tech or ["invalid_receipt_type"],
            "mech_reasons": [],
            "transport_reasons": [],
        }
    if g0.get("pack_sha256") != g4.get("pack_sha256"):
        tech.append("qs_pack_sha256_mismatch")

    v_ratio = vs_ratio = th_rel = None
    if all(_is_finite_num(r.get("v_wall")) and float(r["v_wall"]) > 0.0 for r in (g0, g4)):
        v_ratio_d = _dec(g4["v_wall"]) / _dec(g0["v_wall"])
        v_ratio = float(v_ratio_d)
        if not (WAVE1G_THRESHOLDS["qs_v_ratio_lo"] <= v_ratio_d <= WAVE1G_THRESHOLDS["qs_v_ratio_hi"]):
            tech.append(f"v_wall_ratio={v_ratio:.6f}")
    else:
        tech.append("missing_v_wall")

    if all(_is_finite_num(r.get("lid_v_slow")) and float(r["lid_v_slow"]) > 0.0 for r in (g0, g4)):
        vs_ratio_d = _dec(g4["lid_v_slow"]) / _dec(g0["lid_v_slow"])
        vs_ratio = float(vs_ratio_d)
        if not (WAVE1G_THRESHOLDS["qs_v_ratio_lo"] <= vs_ratio_d <= WAVE1G_THRESHOLDS["qs_v_ratio_hi"]):
            tech.append(f"v_slow_ratio={vs_ratio:.6f}")
    else:
        tech.append("missing_lid_v_slow")

    if all(_is_finite_num(r.get("t_hold_phys")) and float(r["t_hold_phys"]) > 0.0 for r in (g0, g4)):
        th_rel_d = abs(_dec(g0["t_hold_phys"]) - _dec(g4["t_hold_phys"])) / _dec(g0["t_hold_phys"])
        th_rel = float(th_rel_d)
        if th_rel_d > WAVE1G_THRESHOLDS["qs_t_hold_rel_max"]:
            tech.append(f"t_hold_phys_rel={th_rel:.6f}>0.005")
    else:
        tech.append("missing_t_hold_phys")

    m0, qc0 = _check_arm_mechanical(g0)
    m4, qc4 = _check_arm_mechanical(g4)
    mech.extend([f"g0:{x}" for x in m0] + [f"g4:{x}" for x in m4])
    pf, ppar = _pair_pressure_parity(g0, g4, prefix="qs:")
    mech.extend(pf)

    pk, fk = WAVE1G_GATE_KEYS["phi_primary"], WAVE1G_GATE_KEYS["f_am_primary"]
    d_phi = d_fam = None
    if _is_finite_num(g0.get(pk)) and _is_finite_num(g4.get(pk)):
        d_phi_d = abs(_dec(g0[pk]) - _dec(g4[pk]))
        d_phi = float(d_phi_d)
        if not (d_phi_d < WAVE1G_THRESHOLDS["qs_d_phi"]):
            mech.append(f"d_phi={d_phi:.6f}>=0.01")
    else:
        tech.append(f"missing_{pk}")
    if _is_finite_num(g0.get(fk)) and _is_finite_num(g4.get(fk)):
        d_fam_d = abs(_dec(g0[fk]) - _dec(g4[fk]))
        d_fam = float(d_fam_d)
        if not (d_fam_d < WAVE1G_THRESHOLDS["qs_d_f_am"]):
            mech.append(f"d_f_am={d_fam:.6f}>=0.05")
    else:
        tech.append(f"missing_{fk}")

    ke_am_ratio = ke_se_ratio = ke_am_exp = ke_se_exp = None
    if _is_finite_num(g0.get("ke_am_over_wext_target")) and _is_finite_num(g4.get("ke_am_over_wext_target")) and float(g4["ke_am_over_wext_target"]) > 0.0:
        ke_am_ratio = float(g0["ke_am_over_wext_target"]) / float(g4["ke_am_over_wext_target"])
        ke_am_exp = math.log2(ke_am_ratio) if ke_am_ratio > 0.0 else None
    if _is_finite_num(g0.get("ke_se_over_wext_target")) and _is_finite_num(g4.get("ke_se_over_wext_target")) and float(g4["ke_se_over_wext_target"]) > 0.0:
        ke_se_ratio = float(g0["ke_se_over_wext_target"]) / float(g4["ke_se_over_wext_target"])
        ke_se_exp = math.log2(ke_se_ratio) if ke_se_ratio > 0.0 else None
    sliding_flag = bool((ke_am_ratio is not None and ke_am_ratio < 3.0) or (ke_se_ratio is not None and ke_se_ratio < 3.0))

    t_tech, t_hold, rel_t2 = _tau2_pair_rel_w1g(
        g0, g4, name_a="w1f_m3_mu25_v0025_10c_s101", name_b="w1g_m3_mu25_v00125_10c_s101", tol=WAVE1G_THRESHOLDS["qs_rel_tau2"], prefix="qs:"
    )
    tech.extend(t_tech)
    trans.extend(t_hold)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "gate": "EVAL_W1G_QS_10C",
        "stage": 2,
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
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
        "pair_pressure_parity": ppar,
        "qc": {"g0": qc0, "g4": qc4},
        "unload_fv_status": {
            "g0": classify_unload_fv_status(g0.get("voxel_unload")),
            "g4": classify_unload_fv_status(g4.get("voxel_unload")),
        },
    }


def evaluate_w1g_shift_10c(
    g0: dict[str, Any],
    g5: dict[str, Any],
    *,
    g0_evidence: dict[str, Any] | None,
    g0_npz: Path | None = None,
    g5_npz: Path | None = None,
) -> dict[str, Any]:
    """Stage 2 EVAL_W1G_SHIFT_10C (G0 vs G5 +0.125 xy), z_alignment_tested=False permanent."""
    tech = (
        verify_g0_evidence_receipt(g0_evidence)
        + validate_w1g_arm_receipt(g0, expected_arm_name="w1f_m3_mu25_v0025_10c_s101", **_npz_floor_check_kwargs_w1g(g0_npz, cells_per_d_se=10))
        + validate_w1g_arm_receipt(g5, expected_arm_name="w1g_m3_mu25_v0025_10c_shxy", **_npz_floor_check_kwargs_w1g(g5_npz, cells_per_d_se=10))
    )
    mech: list[str] = []
    trans: list[str] = []
    if not (isinstance(g0, dict) and isinstance(g5, dict)):
        return {
            "gate": "EVAL_W1G_SHIFT_10C",
            "stage": 2,
            "label": WAVE1G_LABEL,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "z_alignment_tested": False,
            "mechanical_verdict": "TECH_ERROR",
            "transport_verdict": "TECH_ERROR",
            "tech_reasons": tech or ["invalid_receipt_type"],
            "mech_reasons": [],
            "transport_reasons": [],
        }
    if g0.get("pack_sha256") != g5.get("pack_sha256"):
        tech.append("shift_pack_sha256_mismatch")

    m0, qc0 = _check_arm_mechanical(g0)
    m5, qc5 = _check_arm_mechanical(g5)
    mech.extend([f"g0:{x}" for x in m0] + [f"g5:{x}" for x in m5])
    pf, ppar = _pair_pressure_parity(g0, g5, prefix="shift:")
    mech.extend(pf)

    pk, fk = WAVE1G_GATE_KEYS["phi_primary"], WAVE1G_GATE_KEYS["f_am_primary"]
    d_phi = d_fam = None
    if _is_finite_num(g0.get(pk)) and _is_finite_num(g5.get(pk)):
        d_phi_d = abs(_dec(g0[pk]) - _dec(g5[pk]))
        d_phi = float(d_phi_d)
        if not (d_phi_d < WAVE1G_THRESHOLDS["shift_d_phi"]):
            mech.append(f"shift_d_phi={d_phi:.6f}>=0.005")
    else:
        tech.append(f"missing_{pk}")
    if _is_finite_num(g0.get(fk)) and _is_finite_num(g5.get(fk)):
        d_fam_d = abs(_dec(g0[fk]) - _dec(g5[fk]))
        d_fam = float(d_fam_d)
        if not (d_fam_d < WAVE1G_THRESHOLDS["shift_d_f_am"]):
            mech.append(f"shift_d_f_am={d_fam:.6f}>=0.03")
    else:
        tech.append(f"missing_{fk}")

    t_tech, t_hold, rel_t2 = _tau2_pair_rel_w1g(
        g0, g5, name_a="w1f_m3_mu25_v0025_10c_s101", name_b="w1g_m3_mu25_v0025_10c_shxy", tol=WAVE1G_THRESHOLDS["shift_rel_tau2"], prefix="shift:"
    )
    tech.extend(t_tech)
    trans.extend(t_hold)

    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    return {
        "gate": "EVAL_W1G_SHIFT_10C",
        "stage": 2,
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "primary": {
            "d_phi_deformed_j_load": d_phi,
            "d_f_am_top_hold_end": d_fam,
            "rel_tau2_geom16": rel_t2,
        },
        "pair_pressure_parity": ppar,
        "qc": {"g0": qc0, "g5": qc5},
        "unload_fv_status": {
            "g0": classify_unload_fv_status(g0.get("voxel_unload")),
            "g5": classify_unload_fv_status(g5.get("voxel_unload")),
        },
    }


def evaluate_w1g_seeds_10c(
    g0: dict[str, Any],
    g2: dict[str, Any],
    g6: dict[str, Any],
    *,
    g0_evidence: dict[str, Any] | None,
    g0_npz: Path | None = None,
    g2_npz: Path | None = None,
    g6_npz: Path | None = None,
) -> dict[str, Any]:
    """Stage 2 EVAL_W1G_SEEDS_10C (G0 s101, G2 s202, G6 s303)."""
    arms = (g0, g2, g6)
    exp_names = ("w1f_m3_mu25_v0025_10c_s101", "w1g_m3_mu25_v0025_10c_s202", "w1g_m3_mu25_v0025_10c_s303")
    npzs = (g0_npz, g2_npz, g6_npz)
    tech = verify_g0_evidence_receipt(g0_evidence)
    mech: list[str] = []
    trans: list[str] = []

    if not all(isinstance(r, dict) for r in arms):
        return {
            "gate": "EVAL_W1G_SEEDS_10C",
            "stage": 2,
            "label": WAVE1G_LABEL,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "z_alignment_tested": False,
            "mechanical_verdict": "TECH_ERROR",
            "transport_verdict": "TECH_ERROR",
            "n_distinct_packs": 0,
            "tech_reasons": tech or ["invalid_receipt_type"],
            "mech_reasons": [],
            "transport_reasons": [],
        }
    for idx, (r, nm, npz_p) in enumerate(zip(arms, exp_names, npzs), 1):
        tech.extend([f"s{idx}:{e}" for e in validate_w1g_arm_receipt(
            r, expected_arm_name=nm,
            **_npz_floor_check_kwargs_w1g(npz_p, cells_per_d_se=WAVE1G_REGISTERED_ARMS[nm]["cells_per_d_se"]),
        )])
        mf, _ = _check_arm_mechanical(r)
        mech.extend([f"s{idx}:{e}" for e in mf])

    seeds = {r.get("seed") for r in arms}
    packs = {r.get("pack_sha256") for r in arms if _is_hex64(r.get("pack_sha256"))}
    if seeds != {101, 202, 303}:
        tech.append(f"seeds_not_101_202_303:{sorted(str(s) for s in seeds)}")
    if len(packs) != 3:
        tech.append(f"packs_not_3_distinct:{len(packs)}")

    pair_parities: dict[str, Any] = {}
    for (t_a, a), (t_b, b) in ((("g0", g0), ("g2", g2)), (("g0", g0), ("g6", g6)), (("g2", g2), ("g6", g6))):
        pf, ppar = _pair_pressure_parity(a, b, prefix=f"{t_a}_{t_b}:")
        mech.extend(pf)
        pair_parities[f"{t_a}_{t_b}"] = ppar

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
    for idx, (r, nm) in enumerate(zip(arms, exp_names), 1):
        tt, th, tv = _check_arm_tau2_w1g(r, expected_arm_name=nm, tag=f"s{idx}")
        tech.extend(tt)
        trans.extend(th)
        if tv is not None:
            t2_vals.append(tv)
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
        "gate": "EVAL_W1G_SEEDS_10C",
        "stage": 2,
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "n_distinct_packs": len(packs),
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "pair_pressure_parities": pair_parities,
        "stats": stats,
        "unload_fv_status": {
            "g0": classify_unload_fv_status(g0.get("voxel_unload")),
            "g2": classify_unload_fv_status(g2.get("voxel_unload")),
            "g6": classify_unload_fv_status(g6.get("voxel_unload")),
        },
    }


# ---------------------------------------------------------------------------
# 7. W1G-05: Conditional Path-Specific CPU Decomposition T(p, v)
# ---------------------------------------------------------------------------

def _norm_decomp_point(pt: Any) -> dict[str, Any] | None:
    if pt is None or not isinstance(pt, dict):
        return None
    perc = bool(pt.get("se_percolating") is True and pt.get("fv_converged") is True and _is_finite_num(pt.get("tau2_geom16")))
    return {
        "se_percolating": perc,
        "n_percolating": int(pt.get("n_percolating", 0)) if _is_nonneg_int(pt.get("n_percolating")) else 0,
        "sigma_se_rel_fv": float(pt["sigma_se_rel_fv"]) if _is_finite_num(pt.get("sigma_se_rel_fv")) else None,
        "fv_converged": bool(pt.get("fv_converged") is True),
        "tau2_geom16": float(pt["tau2_geom16"]) if perc else None,
    }


def evaluate_w1g_cpu_decomposition(
    t10_10: dict[str, Any],
    t12_10: dict[str, Any],
    t12_12: dict[str, Any],
    *,
    t10_12: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1G-05: Path-specific conditional CPU decomposition (never additive-unique claim) + reverse T(10,12) + nulls."""
    p10_10 = _norm_decomp_point(t10_10)
    p12_10 = _norm_decomp_point(t12_10)
    p12_12 = _norm_decomp_point(t12_12)
    p10_12 = _norm_decomp_point(t10_12)

    def _diff(a: dict[str, Any] | None, b: dict[str, Any] | None) -> float | None:
        if a is None or b is None:
            return None
        if a["tau2_geom16"] is None or b["tau2_geom16"] is None:
            return None
        return float(a["tau2_geom16"] - b["tau2_geom16"])

    d_pts_v10 = _diff(p12_10, p10_10)
    d_vox_p12 = _diff(p12_12, p12_10)
    d_vox_p10 = _diff(p10_12, p10_10)
    d_pts_v12 = _diff(p12_12, p10_12)
    d_total = _diff(p12_12, p10_10)
    interaction = None
    if d_pts_v12 is not None and d_pts_v10 is not None:
        interaction = float(d_pts_v12 - d_pts_v10)

    return {
        "decomposition_type": "path_specific_conditional",
        "role": "diagnostic_only",
        "delta_total_12_12_minus_10_10": d_total,
        "delta_pts_given_vox10": d_pts_v10,
        "delta_vox_given_pts12": d_vox_p12,
        "delta_vox_given_pts10": d_vox_p10,
        "delta_pts_given_vox12": d_pts_v12,
        "interaction_pts_x_vox": interaction,
        "points": {
            "T_10_10": p10_10,
            "T_12_10": p12_10,
            "T_12_12": p12_12,
            "T_10_12": p10_12,
        },
    }


# ---------------------------------------------------------------------------
# 8. Real .npz 16-Offset + Full-Precision float64 C1R + Layer 2 + Hygiene
# ---------------------------------------------------------------------------

def _shift_xy_box(pts: np.ndarray, ox_dx: float, oy_dx: float, dx: float, ly_over_lx: float) -> np.ndarray:
    arr = np.asarray(pts, dtype=np.float64).copy()
    if arr.size == 0:
        return arr
    arr[:, 0] = (arr[:, 0] + float(ox_dx) * float(dx)) % 1.0
    arr[:, 1] = (arr[:, 1] + float(oy_dx) * float(dx)) % float(ly_over_lx)
    return arr


def aggregate_tau2_geom16_w1g(offset_rows: list[dict[str, Any]]) -> dict[str, Any]:
    """W1GT-01 & W1GT-03: Validate 16 exact TAU2_16_OFFSETS coordinates & all numeric fields safely before aggregation."""
    if not isinstance(offset_rows, list) or len(offset_rows) != 16 or not all(isinstance(r, dict) for r in offset_rows):
        n_got = len(offset_rows) if isinstance(offset_rows, list) else -1
        return {"status": "TECH_ERROR", "reason": f"expected_16_offset_dicts_got_{n_got}", "n_offsets": max(0, n_got), "n_converged": 0, "n_percolating": 0, "tau2_geom16": None}

    # W1GT-01: Enforce exact 1:1 registered 16-phase coordinate grid (and index 0 == origin (0.0, 0.0))
    for idx, (r, (exp_ox, exp_oy)) in enumerate(zip(offset_rows, TAU2_16_OFFSETS)):
        ox, oy = r.get("ox_dx"), r.get("oy_dx")
        if not (_is_finite_num(ox) and _is_finite_num(oy)):
            return {"status": "TECH_ERROR", "reason": f"missing_or_invalid_offset_coord_at_{idx}", "n_offsets": 16, "n_converged": 0, "n_percolating": 0, "tau2_geom16": None}
        if not (math.isclose(float(ox), exp_ox, abs_tol=1e-9) and math.isclose(float(oy), exp_oy, abs_tol=1e-9)):
            return {
                "status": "TECH_ERROR",
                "reason": f"offset_coord_mismatch_at_{idx}:({float(ox)},{float(oy)})!=({exp_ox},{exp_oy})",
                "n_offsets": 16,
                "n_converged": 0,
                "n_percolating": 0,
                "tau2_geom16": None,
            }

    n_conv = sum(1 for r in offset_rows if r.get("fv_converged") is True)
    if n_conv < 16:
        return {"status": "TECH_ERROR", "reason": "fv_not_converged_on_at_least_one_offset", "n_offsets": 16, "n_converged": n_conv, "n_percolating": 0, "tau2_geom16": None}

    for idx, r in enumerate(offset_rows):
        if not _is_finite_num(r.get("sigma_se_rel_fv")) or float(r["sigma_se_rel_fv"]) < 0.0:
            return {"status": "TECH_ERROR", "reason": f"missing_or_invalid_sigma_se_rel_fv_at_offset_{idx}", "n_offsets": 16, "n_converged": n_conv, "n_percolating": 0, "tau2_geom16": None}
        if not _is_finite_num(r.get("phi_se_voxel")) or not (0.0 <= float(r["phi_se_voxel"]) <= 1.0):
            return {"status": "TECH_ERROR", "reason": f"missing_or_invalid_phi_se_voxel_at_offset_{idx}", "n_offsets": 16, "n_converged": n_conv, "n_percolating": 0, "tau2_geom16": None}
        if not isinstance(r.get("se_percolating"), bool):
            return {"status": "TECH_ERROR", "reason": f"invalid_se_percolating_type_at_offset_{idx}", "n_offsets": 16, "n_converged": n_conv, "n_percolating": 0, "tau2_geom16": None}
        if r["se_percolating"] is True:
            if float(r["sigma_se_rel_fv"]) <= 0.0 or not (_is_finite_num(r.get("tau2_bulk_fv")) and float(r["tau2_bulk_fv"]) > 0.0):
                return {"status": "TECH_ERROR", "reason": f"percolating_offset_invalid_tau2_or_sigma_at_{idx}", "n_offsets": 16, "n_converged": n_conv, "n_percolating": 0, "tau2_geom16": None}

    n_perc = sum(1 for r in offset_rows if r["se_percolating"] is True)
    if n_perc < 16:
        return {
            "status": "SCIENTIFIC_HOLD",
            "reason": "non_percolating_offset_fail_closed",
            "n_offsets": 16,
            "n_converged": 16,
            "n_percolating": n_perc,
            "tau2_geom16": None,
            "tau2_single": offset_rows[0].get("tau2_bulk_fv"),
        }
    t_vals = [float(r["tau2_bulk_fv"]) for r in offset_rows]
    # Exact 50-digit Decimal 16th root via 4 nested sqrt() calls (eliminates exp(log) 1-ULP drift on exact ties!)
    with localcontext() as ctx:
        ctx.prec = 50
        prod = Decimal(1)
        for t in t_vals:
            prod *= Decimal(str(t))
        gm_dec = prod.sqrt().sqrt().sqrt().sqrt()
    gm = float(gm_dec)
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
        "mean_phi_over_mean_sigma_rel": (mean_phi / mean_sig) if mean_sig > 0.0 else None,
    }


def _compute_full_f64_row_from_vox(bm: Any, vox_out: dict[str, Any], *, r_gb: float = 0.0) -> dict[str, Any]:
    """W1G-04: Extract unrounded float64 phi_se_raw, sigma_rel_raw, tau2_raw via locked _solve_tau2_fv_numpy."""
    se_c = (vox_out["_vox"] == SID_SE)
    gid_c = vox_out.get("_vox_se_gid")
    phi_se_raw = float(np.mean(se_c))
    fv = bm._solve_tau2_fv_numpy(se_c, grain_ids=gid_c, r_gb=float(r_gb), rtol=1e-6, maxiter=5000)
    perc = bool(fv["percolating"])
    conv = bool(fv["converged"])
    sig_raw = float(fv["sigma_rel"])
    tau2_raw = (phi_se_raw / sig_raw) if (perc and sig_raw > 0.0) else None
    return {
        "fv_converged": conv,
        "se_percolating": perc,
        "phi_se_raw": phi_se_raw,
        "sigma_rel_raw": sig_raw,
        "tau2_raw": tau2_raw,
        "tau2_bulk_fv": vox_out.get("tau2_bulk_fv"),
        "phi_se_voxel": vox_out.get("phi_se_voxel"),
        "sigma_se_rel_fv": vox_out.get("sigma_se_rel_fv"),
    }


def _select_ram_workload(cells_per_d_se: int, *, is_layer2: bool = False) -> str:
    if int(cells_per_d_se) >= 12:
        return "12c_layer2" if is_layer2 else "12c_compacted"
    return "10c_layer2" if is_layer2 else "10c_compacted"


def run_tau2_geom16_from_npz_w1g(
    npz_path: Path,
    *,
    arm_name: str,
    state: str = "load",
    r_gb: float = 0.0,
    run_c1r: bool = False,
    target_nx: int | None = None,
    target_ny: int | None = None,
    override_z_floor_box: float | None = None,
    override_z_top_box: float | None = None,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1G-02 RAM-gated 16-offset tau2_geom16 + W1G-04 full-f64 C1R from a real .npz file."""
    # Peek cells/nx metadata only if target_nx not supplied; fail-closed RAM check BEFORE loading particle arrays!
    p = Path(npz_path)
    with np.load(p, allow_pickle=False) as z_meta:
        nx_src = int(z_meta["nx"][0])
        lx_um_meta = float(z_meta["lx_um"][0])
    nx_eff = int(target_nx) if target_nx is not None else nx_src
    cells_eff = max(1, int(round(nx_eff / max(lx_um_meta, 1e-9))))
    workload = _select_ram_workload(cells_eff, is_layer2=False)

    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else probe_live_ram_budget()
    ram_chk = evaluate_cpu_ram_preflight(workload, **ram_kwargs)
    if not ram_chk["ok"]:
        return {
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_RAM",
            "arm": arm_name,
            "ram_preflight": ram_chk,
            "tau2_geom16": None,
        }

    bm = _import_producer()
    with np.load(p, allow_pickle=False) as z:
        se_pts = np.asarray(z["se_pts_load" if state == "load" else "se_pts_ul"], dtype=np.float64)
        se_gids = np.asarray(z["se_gids"], dtype=np.int64)
        am_c = np.asarray(z["am_centers_load_box" if state == "load" else "am_centers_ul_box"], dtype=np.float64)
        am_r = np.asarray(z["am_radii_box"], dtype=np.float64)
        am_key = "am_pts_load" if state == "load" else "am_pts_ul"
        if am_key in z.files:
            _am_arr = z[am_key]
            am_pts = np.asarray(_am_arr, dtype=np.float64) if _am_arr.size > 0 else None
        else:
            am_pts = None
        if "am_gids" in z.files:
            _am_g = z["am_gids"]
            am_gids = np.asarray(_am_g, dtype=np.int64) if _am_g.size > 0 else None
        else:
            am_gids = None
        z_floor = float(override_z_floor_box) if override_z_floor_box is not None else float(z["z_floor_box"][0])
        lx_um = float(z["lx_um"][0])
        ly_um = float(z["ly_um"][0])
        nx = int(target_nx) if target_nx is not None else int(z["nx"][0])
        ny = int(target_ny) if target_ny is not None else int(z["ny"][0])
        dx = 1.0 / float(nx)
        pvol_se = float(z["pvol_se_box"][0])
        pvol_am = float(z["pvol_am_box"][0]) if "pvol_am_box" in z.files else 0.0
        if override_z_top_box is not None:
            z_top = float(override_z_top_box)
        else:
            z_top = float(z["z_after_load"][0]) if state == "load" else (float(z["z_floor_box"][0]) + float(z["z_bed_ul_um"][0]) / lx_um)

    ly_over_lx = ly_um / lx_um
    rows: list[dict[str, Any]] = []
    origin_f64: dict[str, Any] | None = None
    for idx, (ox, oy) in enumerate(TAU2_16_OFFSETS):
        need_vox = bool(run_c1r and idx == 0)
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
            return_vox=need_vox,
            pvol_se_box=pvol_se,
            pvol_am_box=pvol_am,
        )
        row["ox_dx"] = float(ox)
        row["oy_dx"] = float(oy)
        if need_vox:
            origin_f64 = _compute_full_f64_row_from_vox(bm, row, r_gb=float(r_gb))
            row.pop("_vox", None)
            row.pop("_vox_se_gid", None)
        rows.append(row)
        del sp, ac, ap
        gc.collect()

    agg = aggregate_tau2_geom16_w1g(rows)
    agg["rc"] = 0
    agg["arm"] = arm_name
    agg["state"] = state
    agg["r_gb"] = float(r_gb)
    agg["vox_nx"] = nx
    agg["vox_ny"] = ny
    agg["window_box"] = [z_floor, z_top]
    agg["ram_preflight"] = ram_chk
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

    if run_c1r and origin_f64 is not None:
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
            return_vox=True,
            pvol_se_box=pvol_se,
            pvol_am_box=pvol_am,
        )
        roll_f64 = _compute_full_f64_row_from_vox(bm, r_roll, r_gb=float(r_gb))
        r_roll.pop("_vox", None)
        r_roll.pop("_vox_se_gid", None)
        agg["c1r_roll"] = evaluate_c1r_roll_w1g(origin_f64, roll_f64, arm_name=arm_name)
        del sp1, ac1, ap1
        gc.collect()

    return agg


def build_g0_c1r_and_floor_evidence(
    npz_path: Path,
    receipt_path: Path,
    *,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1G-03: Hash physical G0 .npz before/after, verify SE+AM floor, run full-f64 C1R."""
    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else probe_live_ram_budget()
    ram_chk = evaluate_cpu_ram_preflight("10c_compacted", **ram_kwargs)
    if not ram_chk["ok"]:
        return {"rc": 2, "status": "REFUSED_INSUFFICIENT_RAM", "ram_preflight": ram_chk}

    npz_p = Path(npz_path)
    rec_p = Path(receipt_path)
    if not npz_p.is_file() or not rec_p.is_file():
        return {"rc": 2, "status": "REFUSED", "reason": "missing_g0_npz_or_receipt"}

    rec_sha = sha256_file(rec_p)
    npz_bytes = npz_p.stat().st_size
    npz_sha_before = sha256_file(npz_p)
    if (
        rec_sha != WAVE1G_G0_PIN["receipt_sha256"]
        or npz_bytes != WAVE1G_G0_PIN["npz_bytes"]
        or npz_sha_before != WAVE1G_G0_PIN["npz_sha256"]
    ):
        return {
            "rc": 2,
            "status": "REFUSED",
            "reason": "g0_pin_mismatch",
            "receipt_sha256": rec_sha,
            "npz_bytes": npz_bytes,
            "npz_sha256_before": npz_sha_before,
        }

    bm = _import_producer()
    with np.load(npz_p, allow_pickle=False) as z:
        se_pts = np.asarray(z["se_pts_load"], dtype=np.float64)
        se_gids = np.asarray(z["se_gids"], dtype=np.int64)
        am_c = np.asarray(z["am_centers_load_box"], dtype=np.float64)
        am_r = np.asarray(z["am_radii_box"], dtype=np.float64)
        am_pts = np.asarray(z["am_pts_load"], dtype=np.float64)
        am_gids = np.asarray(z["am_gids"], dtype=np.int64)
        z_floor = float(z["z_floor_box"][0])
        z_top = float(z["z_after_load"][0])
        lx_um = float(z["lx_um"][0])
        ly_um = float(z["ly_um"][0])
        nx = int(z["nx"][0])
        ny = int(z["ny"][0])
        dx = float(z["dx"][0])
        pvol_se = float(z["pvol_se_box"][0])
        pvol_am = float(z["pvol_am_box"][0])

    z_min_se_dx = (float(np.min(se_pts[:, 2])) - z_floor) / dx
    z_min_am_dx = (float(np.min(am_pts[:, 2])) - z_floor) / dx
    floor_ok = bool(z_min_se_dx >= -0.6 and z_min_am_dx >= -0.6)

    ly_over_lx = ly_um / lx_um
    base_v = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=se_pts, am_centers_box=am_c, am_radii_box=am_r,
        nx=nx, ny=ny, z_floor_box=z_floor, z_top_box=z_top, lx_um=lx_um, ly_um=ly_um,
        downsample=1, am_pts_box=am_pts, am_gids=am_gids, r_gb=0.0,
        se_grain_ids_pts=se_gids, return_vox=True, pvol_se_box=pvol_se, pvol_am_box=pvol_am,
    )
    base_f64 = _compute_full_f64_row_from_vox(bm, base_v, r_gb=0.0)
    del base_v
    gc.collect()

    roll_v = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=_shift_xy_box(se_pts, 1.0, 1.0, dx, ly_over_lx),
        am_centers_box=_shift_xy_box(am_c, 1.0, 1.0, dx, ly_over_lx),
        am_radii_box=am_r, nx=nx, ny=ny, z_floor_box=z_floor, z_top_box=z_top, lx_um=lx_um, ly_um=ly_um,
        downsample=1, am_pts_box=_shift_xy_box(am_pts, 1.0, 1.0, dx, ly_over_lx),
        am_gids=am_gids, r_gb=0.0, se_grain_ids_pts=se_gids, return_vox=True,
        pvol_se_box=pvol_se, pvol_am_box=pvol_am,
    )
    roll_f64 = _compute_full_f64_row_from_vox(bm, roll_v, r_gb=0.0)
    del roll_v
    gc.collect()

    c1r_res = evaluate_c1r_roll_w1g(base_f64, roll_f64, arm_name=WAVE1G_G0_PIN["arm"])
    npz_sha_after = sha256_file(npz_p)
    ev = {
        "rc": 0 if (floor_ok and npz_sha_after == npz_sha_before and c1r_res["status"] in ("EXACT_FULL_F64", "WITHIN_TOL_FULL_F64")) else 2,
        "schema": "wave1g_g0_c1r_and_floor_evidence_v1",
        "label": WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "arm": WAVE1G_G0_PIN["arm"],
        "cells_per_d_se": WAVE1G_G0_PIN["cells_per_d_se"],
        "seed": WAVE1G_G0_PIN["seed"],
        "platen_mach": WAVE1G_G0_PIN["platen_mach"],
        "pack_sha256": WAVE1G_G0_PIN["expected_pack_sha256"],
        "receipt_sha256": rec_sha,
        "npz_bytes": npz_bytes,
        "npz_sha256_before": npz_sha_before,
        "npz_sha256_after": npz_sha_after,
        "z_floor_box": z_floor,
        "z_min_se_minus_z_floor_dx": round(z_min_se_dx, 6),
        "z_min_am_minus_z_floor_dx": round(z_min_am_dx, 6),
        "floor_se_and_am_ok": floor_ok,
        "c1r_roll": c1r_res,
        "ram_preflight": ram_chk,
    }
    return ev


def compute_layer2_single_origin_scope_metadata() -> dict[str, Any]:
    """W1F-05 / W1G-Q4 canonical Layer 2 scope metadata (single-origin (0,0), unreported 3 items explicit)."""
    return {
        "origin_mode": "single_origin_0_0_only",
        "contact_area_role": "diagnostic_only",
        "contact_area_gated": False,
        "unreported_scope_v2_2": list(LAYER2_UNREPORTED_SCOPE_V2_2),
    }


def run_cpu_decomposition_from_npzs(
    npz_10c: Path,
    npz_12c: Path,
    *,
    seed_label: str,
    include_reverse_t10_12: bool = True,
    common_window_mode: str = "require_match",
    window_tol_box: float = 1e-4,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1G-05 + W1GT-06: RAM-gated conditional CPU decomposition on a guaranteed common physical window."""
    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else probe_live_ram_budget()
    ram_chk = evaluate_cpu_ram_preflight("12c_compacted", **ram_kwargs)
    if not ram_chk["ok"]:
        return {"rc": 2, "status": "REFUSED_INSUFFICIENT_RAM", "seed": seed_label, "ram_preflight": ram_chk}

    if common_window_mode not in ("require_match", "intersect"):
        return {
            "rc": 2,
            "status": "REFUSED_WINDOW_MISMATCH",
            "seed": seed_label,
            "reason": f"unknown_common_window_mode:{common_window_mode!r}",
            "ram_preflight": ram_chk,
        }

    try:
        with np.load(Path(npz_10c), allow_pickle=False) as z10:
            nx10, ny10 = int(z10["nx"][0]), int(z10["ny"][0])
            lx10, ly10 = float(z10["lx_um"][0]), float(z10["ly_um"][0])
            zf10, zt10 = float(z10["z_floor_box"][0]), float(z10["z_after_load"][0])
        with np.load(Path(npz_12c), allow_pickle=False) as z12:
            nx12, ny12 = int(z12["nx"][0]), int(z12["ny"][0])
            lx12, ly12 = float(z12["lx_um"][0]), float(z12["ly_um"][0])
            zf12, zt12 = float(z12["z_floor_box"][0]), float(z12["z_after_load"][0])
    except Exception as exc:
        return {
            "rc": 2,
            "status": "REFUSED_WINDOW_MISMATCH",
            "seed": seed_label,
            "reason": f"npz_metadata_read_error:{type(exc).__name__}:{exc}",
            "windows_box": None,
            "common_window_box": None,
            "ram_preflight": ram_chk,
        }

    def _safe_num_or_none(v: float) -> float | None:
        return float(v) if math.isfinite(v) else None

    win_pair_safe = [
        [_safe_num_or_none(zf10), _safe_num_or_none(zt10)],
        [_safe_num_or_none(zf12), _safe_num_or_none(zt12)],
    ]
    # T2-N01: Validate finiteness and positive ordering of BOTH physical windows BEFORE any max/min comparison!
    if not all(math.isfinite(v) for v in (lx10, ly10, zf10, zt10, lx12, ly12, zf12, zt12)) or lx10 <= 0.0 or ly10 <= 0.0 or lx12 <= 0.0 or ly12 <= 0.0 or not (zt10 > zf10) or not (zt12 > zf12):
        return {
            "rc": 2,
            "status": "REFUSED_WINDOW_MISMATCH",
            "seed": seed_label,
            "reason": f"nonfinite_or_invalid_physical_window:{win_pair_safe}",
            "windows_box": win_pair_safe,
            "common_window_box": None,
            "ram_preflight": ram_chk,
        }
    win_pair = [[zf10, zt10], [zf12, zt12]]
    if abs(lx10 - lx12) > 1e-6 or abs(ly10 - ly12) > 1e-6:
        return {
            "rc": 2,
            "status": "REFUSED_WINDOW_MISMATCH",
            "seed": seed_label,
            "reason": f"lateral_box_mismatch:({lx10},{ly10})!=({lx12},{ly12})",
            "windows_box": win_pair,
            "common_window_box": None,
            "ram_preflight": ram_chk,
        }
    if common_window_mode == "require_match":
        if abs(zf10 - zf12) > float(window_tol_box) or abs(zt10 - zt12) > float(window_tol_box):
            return {
                "rc": 2,
                "status": "REFUSED_WINDOW_MISMATCH",
                "seed": seed_label,
                "reason": f"vertical_window_mismatch:{win_pair[0]}!={win_pair[1]} (tol={window_tol_box})",
                "windows_box": win_pair,
                "common_window_box": None,
                "ram_preflight": ram_chk,
            }
        zf_common, zt_common = max(zf10, zf12), min(zt10, zt12)
        if not (zt_common > zf_common):
            return {
                "rc": 2,
                "status": "REFUSED_WINDOW_MISMATCH",
                "seed": seed_label,
                "reason": "degenerate_window",
                "windows_box": win_pair,
                "common_window_box": None,
                "ram_preflight": ram_chk,
            }
    else:
        zf_common, zt_common = max(zf10, zf12), min(zt10, zt12)
        if not (zt_common > zf_common):
            return {
                "rc": 2,
                "status": "REFUSED_WINDOW_MISMATCH",
                "seed": seed_label,
                "reason": f"empty_window_intersection:{win_pair}",
                "windows_box": win_pair,
                "common_window_box": None,
                "ram_preflight": ram_chk,
            }

    win_kw = {"override_z_floor_box": zf_common, "override_z_top_box": zt_common}
    r10_10 = run_tau2_geom16_from_npz_w1g(npz_10c, arm_name=f"{seed_label}_T10_10", target_nx=nx10, target_ny=ny10, ram_preflight_override=ram_kwargs, **win_kw)
    r12_10 = run_tau2_geom16_from_npz_w1g(npz_12c, arm_name=f"{seed_label}_T12_10", target_nx=nx10, target_ny=ny10, ram_preflight_override=ram_kwargs, **win_kw)
    r12_12 = run_tau2_geom16_from_npz_w1g(npz_12c, arm_name=f"{seed_label}_T12_12", target_nx=nx12, target_ny=ny12, ram_preflight_override=ram_kwargs, **win_kw)
    r10_12 = (
        run_tau2_geom16_from_npz_w1g(npz_10c, arm_name=f"{seed_label}_T10_12", target_nx=nx12, target_ny=ny12, ram_preflight_override=ram_kwargs, **win_kw)
        if include_reverse_t10_12
        else None
    )

    def _to_pt(r: dict[str, Any] | None) -> dict[str, Any] | None:
        if r is None:
            return None
        offs = r.get("offsets", [])
        mean_sig = (
            float(np.mean([float(o["sigma_se_rel_fv"]) for o in offs if _is_finite_num(o.get("sigma_se_rel_fv"))]))
            if offs else None
        )
        return {
            "tau2_geom16": r.get("tau2_geom16"),
            "se_percolating": r.get("status") == "OK",
            "n_percolating": r.get("n_percolating", 0),
            "sigma_se_rel_fv": mean_sig,
            "fv_converged": r.get("n_converged") == 16,
        }

    out = evaluate_w1g_cpu_decomposition(_to_pt(r10_10), _to_pt(r12_10), _to_pt(r12_12), t10_12=_to_pt(r10_12))
    out["rc"] = 0
    out["seed"] = seed_label
    out["common_window_mode"] = common_window_mode
    out["windows_box"] = win_pair
    out["common_window_box"] = [zf_common, zt_common]
    out["ram_preflight"] = ram_chk
    return out


def _analytic_sphere_cap_coverage(r_am: float, r_se: float, dist: float) -> float:
    ra, rs, d = float(r_am), float(r_se), float(dist)
    if d >= ra + rs or ra <= 0.0:
        return 0.0
    if d <= abs(ra - rs):
        return 1.0 if rs >= ra else 0.0
    cos_th = max(-1.0, min(1.0, (d * d + ra * ra - rs * rs) / (2.0 * d * ra)))
    return 0.5 * (1.0 - cos_th)


def _axis_pair_slices(arr: np.ndarray, axis: int, step: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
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


def _compute_q1_coarea_binary_w1g(am_mask: np.ndarray, se_mask: np.ndarray, dx_um: float, *, periodic_xy: bool = True) -> float:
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
    w_se = np.clip(fs_mid / np.maximum(1.0 - oa_mid, 1e-12), 0.0, 1.0)
    w_eff = np.clip((w_se - 0.35) / 0.30, 0.0, 1.0)
    return float(np.sum(gnorm * w_eff)) * (float(dx_um) ** 2)


def _extract_am_and_se_faces_w1g(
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
    has_am = bool(np.any(ph == SID_AM_P))
    has_se = bool(np.any(ph == SID_SE))
    am_free_cnt = 0
    am_se_dir = [0, 0, 0]
    if has_am:
        for axis in (0, 1, 2):
            is_per = periodic_xy and (axis in (0, 1))
            for step in (+1, -1):
                if is_per:
                    nb_ph = np.roll(ph, -step, axis=axis)
                    nb_am = np.roll(amg, -step, axis=axis)
                    is_am = (ph == SID_AM_P)
                    same_g = is_am & (nb_ph == SID_AM_P) & (nb_am == amg)
                    other_am = is_am & (nb_ph == SID_AM_P) & (nb_am != amg)
                    free_face = is_am & (~same_g) & ((~other_am) if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == SID_SE)))
                else:
                    cur_ph, nb_ph, bnd_ph = _axis_pair_slices(ph, axis, step)
                    cur_am, nb_am, _ = _axis_pair_slices(amg, axis, step)
                    is_am = (cur_ph == SID_AM_P)
                    same_g = is_am & (nb_ph == SID_AM_P) & (nb_am == cur_am)
                    other_am = is_am & (nb_ph == SID_AM_P) & (nb_am != cur_am)
                    free_face = is_am & (~same_g) & ((~other_am) if exclude_am_am else True)
                    am_free_cnt += int(np.sum(free_face)) + int(np.sum(bnd_ph == SID_AM_P))
                    am_se_dir[axis] += int(np.sum(is_am & (nb_ph == SID_SE)))
    se_pairs: dict[tuple[int, int], int] = {}
    if has_se:
        for axis in (0, 1, 2):
            if periodic_xy and axis in (0, 1):
                g1, g2 = seg, np.roll(seg, -1, axis=axis)
                m = (ph == SID_SE) & (np.roll(ph, -1, axis=axis) == SID_SE) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
            else:
                p1, p2, _ = _axis_pair_slices(ph, axis, +1)
                g1, g2, _ = _axis_pair_slices(seg, axis, +1)
                m = (p1 == SID_SE) & (p2 == SID_SE) & (g1 >= 0) & (g2 >= 0) & (g1 != g2)
            if np.any(m):
                a_ids, b_ids = g1[m], g2[m]
                lo, hi = np.minimum(a_ids, b_ids), np.maximum(a_ids, b_ids)
                for u, v in zip(lo.tolist(), hi.tolist()):
                    se_pairs[(u, v)] = se_pairs.get((u, v), 0) + 1
    return {"has_am": has_am, "has_se": has_se, "am_free_cnt": am_free_cnt, "am_se_dir": am_se_dir, "am_se_cnt": int(sum(am_se_dir)), "se_pairs": se_pairs}


def _rasterize_am_gids_to_vox_w1g(
    am_pts_box: np.ndarray,
    am_gids: np.ndarray,
    vox_phase: np.ndarray,
    *,
    z_floor_box: float,
    dx: float,
    periodic_xy: bool = True,
    am_centers_box: np.ndarray | None = None,
) -> np.ndarray:
    nx, ny, nz = vox_phase.shape
    lx_box, ly_box = float(nx) * float(dx), float(ny) * float(dx)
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
    out[vox_phase != SID_AM_P] = -1
    missing = (vox_phase == SID_AM_P) & (out < 0)
    if np.any(missing):
        m_ijk = np.argwhere(missing)
        m_xyz = np.column_stack(((m_ijk[:, 0] + 0.5) * dx, (m_ijk[:, 1] + 0.5) * dx, z_floor_box + (m_ijk[:, 2] + 0.5) * dx))
        ug = np.unique(gids)
        c_arr = np.asarray(am_centers_box, dtype=np.float64) if am_centers_box is not None else None
        ctrs_list = []
        for g in ug:
            if c_arr is not None and 0 <= int(g) < len(c_arr):
                ctrs_list.append(c_arr[int(g)])
            else:
                pg = pts[gids == g]
                if periodic_xy:
                    ax, ay = 2.0 * math.pi * (pg[:, 0] / lx_box), 2.0 * math.pi * (pg[:, 1] / ly_box)
                    cx = (math.atan2(float(np.mean(np.sin(ax))), float(np.mean(np.cos(ax)))) % (2.0 * math.pi)) * (lx_box / (2.0 * math.pi))
                    cy = (math.atan2(float(np.mean(np.sin(ay))), float(np.mean(np.cos(ay)))) % (2.0 * math.pi)) * (ly_box / (2.0 * math.pi))
                    ctrs_list.append([cx, cy, float(np.mean(pg[:, 2]))])
                else:
                    ctrs_list.append(np.mean(pg, axis=0))
        ctrs = np.asarray(ctrs_list, dtype=np.float64)
        for row_idx, ijk in enumerate(m_ijk):
            diff = ctrs - m_xyz[row_idx]
            if periodic_xy:
                diff[:, 0] -= lx_box * np.round(diff[:, 0] / lx_box)
                diff[:, 1] -= ly_box * np.round(diff[:, 1] / ly_box)
            out[ijk[0], ijk[1], ijk[2]] = int(ug[int(np.argmin(np.sum(diff ** 2, axis=1)))])
    return out


def compute_layer2_from_npz_w1g(
    npz_path: Path,
    receipt_path: Path,
    *,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """W1G-02 RAM-gated single-origin (0,0) Layer 2 self-contained pipeline + T13 seed guard + v2.2 scope."""
    p = Path(npz_path)
    with np.load(p, allow_pickle=False) as z_meta:
        nx_src = int(z_meta["nx"][0])
        lx_um_meta = float(z_meta["lx_um"][0])
    cells_eff = max(1, int(round(nx_src / max(lx_um_meta, 1e-9))))
    workload = _select_ram_workload(cells_eff, is_layer2=True)
    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else probe_live_ram_budget()
    ram_chk = evaluate_cpu_ram_preflight(workload, **ram_kwargs)
    if not ram_chk["ok"]:
        return {
            "rc": 2,
            "status": "REFUSED_INSUFFICIENT_RAM",
            "ram_preflight": ram_chk,
            **compute_layer2_single_origin_scope_metadata(),
        }

    bm = _import_producer()
    rec = json.loads(Path(receipt_path).read_text(encoding="utf-8"))
    with np.load(p, allow_pickle=False) as z:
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

    c = WAVE1G_COMMON_SPEC
    init_st = bm.prepare_shifted_3way_initial_state(
        am_model=str(rec.get("am_model", c["am_model"])),
        lx_um=lx_um, ly_um=ly_um, lz_um=lz_um,
        d_am_um=float(rec.get("d_am_um", c["d_am_um"])),
        d_se_um=float(rec.get("d_se_um", c["d_se_um"])),
        am_wt_frac=float(c["am_wt_frac"]),
        n_am_target=int(rec.get("n_am", c["n_am_target"])),
        cells_per_d_se=int(rec.get("cells_per_d_se", round(nx / lx_um))),
        grid_origin_shift_dx=shift_dx, seed=seed,
        dens_gen=rec.get("dens_gen", WAVE1G_DENS_GEN),
    )
    init_se_gids = np.asarray(init_st["se_gid_pts"], dtype=np.int64)
    init_am_gids = np.asarray(init_st["am_gid_pts"], dtype=np.int32)
    init_n_pts_am = int(init_st["n_pts_am"])
    init_am_pts_box = np.asarray(init_st["pts_all"][:init_n_pts_am], dtype=np.float64) if init_n_pts_am > 0 else np.zeros((0, 3), dtype=np.float64)
    init_am_c_um = np.asarray(init_st["pack"]["am_centers_um"], dtype=np.float64)
    init_am_c_box = np.asarray(init_st["am_c_box_init"], dtype=np.float64)
    init_am_r_box = np.asarray(init_st["am_r_box"], dtype=np.float64)

    # T13 fail-closed seed guard
    se_sha_exp = hashlib.sha256(np.ascontiguousarray(se_gids, dtype=np.int64).tobytes()).hexdigest()
    se_sha_reg = hashlib.sha256(np.ascontiguousarray(init_se_gids, dtype=np.int64).tobytes()).hexdigest()
    guard_reasons: list[str] = []
    if pack_sha != str(init_st["pack"]["pack_sha256"]):
        guard_reasons.append("seed_guard_mismatch:pack_sha256")
    if len(se_gids) != len(init_se_gids):
        guard_reasons.append("seed_guard_mismatch:n_pts_se")
    if len(am_gids) != len(init_am_gids):
        guard_reasons.append("seed_guard_mismatch:n_pts_am")
    if se_sha_exp != se_sha_reg:
        guard_reasons.append("seed_guard_mismatch:se_gids_sha256")
    if abs(z_floor - float(init_st["z_floor_box"])) > 1e-4:
        guard_reasons.append("seed_guard_mismatch:z_floor_box")
    c_exp = np.asarray(rec.get("am_centers_init_um", []), dtype=float)
    c_got = np.round(init_am_c_um, 5)
    if c_exp.shape != c_got.shape or (c_exp.size > 0 and float(np.max(np.abs(c_exp - c_got))) > 1e-4):
        guard_reasons.append("seed_guard_mismatch:am_centers_init_um")
    if guard_reasons:
        return {"rc": 2, "status": "REFUSED", "reasons": guard_reasons, "ram_preflight": ram_chk, **compute_layer2_single_origin_scope_metadata()}

    vox_am_gid_load = _rasterize_am_gids_to_vox_w1g(am_pts_load, am_gids, sid_load, z_floor_box=z_floor, dx=dx, periodic_xy=True, am_centers_box=am_c_load)
    vox_seed_res = bm.compute_voxel_metrics_and_tau2(
        se_pts_box=init_st["se_pts_box"], am_centers_box=init_am_c_box, am_radii_box=init_am_r_box,
        nx=nx, ny=ny, z_floor_box=z_floor, z_top_box=float(init_st["z_lid_init"]), lx_um=lx_um, ly_um=ly_um,
        downsample=1, am_pts_box=init_am_pts_box if init_n_pts_am > 0 else None,
        am_gids=init_am_gids if init_n_pts_am > 0 else None, r_gb=0.0,
        se_grain_ids_pts=init_se_gids.astype(np.int32), return_vox=True, pvol_se_box=pvol_se, pvol_am_box=pvol_am,
    )
    sid_seed = vox_seed_res["_vox"]
    vox_am_gid_seed = _rasterize_am_gids_to_vox_w1g(init_am_pts_box, init_am_gids, sid_seed, z_floor_box=z_floor, dx=dx, periodic_xy=True, am_centers_box=init_am_c_box)

    am_c0, am_r0 = np.asarray(init_st["pack"]["am_centers_um"], dtype=np.float64), np.asarray(init_st["pack"]["am_radii_um"], dtype=np.float64)
    se_c0, se_r0 = np.asarray(init_st["pack"]["se_centers_um"], dtype=np.float64), np.asarray(init_st["pack"]["se_radii_um"], dtype=np.float64)
    c_rig_list = []
    for i in range(len(am_c0)):
        dxyz = se_c0 - am_c0[i]
        dxyz[:, 0] -= lx_um * np.round(dxyz[:, 0] / lx_um)
        dxyz[:, 1] -= ly_um * np.round(dxyz[:, 1] / ly_um)
        dists = np.linalg.norm(dxyz, axis=1)
        cov_i = sum(_analytic_sphere_cap_coverage(am_r0[i], se_r0[j], dists[j]) for j in np.flatnonzero(dists < am_r0[i] + se_r0))
        c_rig_list.append(min(1.0, cov_i))
    c_rigid_val = float(np.mean(c_rig_list)) if c_rig_list else 0.0

    dx_um = lx_um / float(nx)
    dx2 = dx_um ** 2
    end = _extract_am_and_se_faces_w1g(sid_load, vox_am_gid_load, vox_se_gid, periodic_xy=True, exclude_am_am=True)
    sd = _extract_am_and_se_faces_w1g(sid_seed, vox_am_gid_seed, np.full_like(vox_am_gid_seed, -1), periodic_xy=True, exclude_am_am=True)
    c_end = (float(end["am_se_cnt"]) / float(end["am_free_cnt"])) if (end["has_am"] and end["am_free_cnt"] > 0) else None
    c_seed = (float(sd["am_se_cnt"]) / float(sd["am_free_cnt"])) if (sd["has_am"] and sd["am_free_cnt"] > 0) else None
    area_raw = (float(end["am_se_cnt"]) * dx2) if c_end is not None else None
    area_coarea = _compute_q1_coarea_binary_w1g(sid_load == SID_AM_P, sid_load == SID_SE, dx_um, periodic_xy=True) if c_end is not None else None
    se_face_total = int(sum(end["se_pairs"].values()))
    a_eq = [math.sqrt(cnt / math.pi) for cnt in end["se_pairs"].values()] if end["se_pairs"] else []
    del vox_seed_res, sid_seed, vox_am_gid_seed
    gc.collect()
    return {
        "rc": 0,
        "status": "OK",
        **compute_layer2_single_origin_scope_metadata(),
        "C_rigid_0": c_rigid_val,
        "C_seed_0": c_seed,
        "C_end_0": c_end,
        "delta_C": (c_end - c_seed) if (c_end is not None and c_seed is not None) else None,
        "bias_seed": (c_seed - c_rigid_val) if c_seed is not None else None,
        "am_se_area_raw_um2": area_raw,
        "am_se_area_coarea_um2": area_coarea,
        "se_se_pair_count": len(end["se_pairs"]) if end["has_se"] else None,
        "se_se_face_count": se_face_total if end["has_se"] else None,
        "se_se_a_eq_over_dx_median": float(np.median(a_eq)) if a_eq else None,
        "ram_preflight": ram_chk,
    }


def _build_forbidden_hygiene_re() -> re.Pattern[str]:
    # Assembled programmatically so this source file contains zero literal private aliases/paths.
    # Uses (?<![A-Za-z0-9]) / (?![A-Za-z0-9]) so underscore-delimited filenames like run_<alias>_node.log are caught!
    nb = r"(?<![A-Za-z0-9])"
    na = r"(?![A-Za-z0-9])"
    toks = [
        r"C:\\" + "Users",
        "/" + "home/",
        "".join(("y", "ong", "hoon")),
        nb + "".join(("b", "m", "l")) + na,
        nb + "".join(("i", "b", "b")) + na,
        nb + "".join(("h", "i", "t", "2")) + na,
        nb + "".join(("k", "g", "y")) + na,
        nb + "".join(("g", "a", "b", "i", "a")) + na,
        r"166\." + r"104\.",
        r"121\." + r"78\.",
        "DFT " + "\uc575\ucee4",
        "DFT " + "anchor",
    ]
    return re.compile("(" + "|".join(toks) + ")", re.IGNORECASE)


_FORBIDDEN_HYGIENE_RE = _build_forbidden_hygiene_re()
_TEXT_EXTS = {".json", ".txt", ".log", ".md", ".csv", ".sha256", ".sh", ".sbatch", ".py", ".done", ".notrun", ""}


def scan_archive_and_tree_hygiene(
    root_dir: Path | None = None,
    *,
    tgz_path: Path | None = None,
) -> dict[str, Any]:
    """W1F-06 / Codex P5: Scan directory filenames/contents + tarball member names/contents/owners for leaks."""
    violations: list[str] = []

    if root_dir is not None:
        rd = Path(root_dir)
        if not rd.exists():
            violations.append(f"root_missing:{rd.name}")
        else:
            for p in sorted(rd.rglob("*"), key=lambda x: x.relative_to(rd).as_posix()):
                rel = p.relative_to(rd).as_posix()
                m_nm = _FORBIDDEN_HYGIENE_RE.search(rel)
                if m_nm:
                    violations.append(f"tree_filename:{rel}:{m_nm.group(0)}")
                if p.is_file() and p.suffix.lower() in _TEXT_EXTS and p.stat().st_size <= 50 * MIB:
                    raw = p.read_bytes()
                    if b"\r" in raw:
                        violations.append(f"tree_cr:{rel}")
                    if raw.startswith(b"\xef\xbb\xbf"):
                        violations.append(f"tree_bom:{rel}")
                    txt = raw.decode("utf-8", errors="ignore")
                    m_tx = _FORBIDDEN_HYGIENE_RE.search(txt)
                    if m_tx:
                        violations.append(f"tree_content:{rel}:{m_tx.group(0)}")

    if tgz_path is not None:
        tp = Path(tgz_path)
        if not tp.is_file():
            violations.append(f"tgz_missing:{tp.name}")
        else:
            m_tn = _FORBIDDEN_HYGIENE_RE.search(tp.name)
            if m_tn:
                violations.append(f"tgz_filename:{tp.name}:{m_tn.group(0)}")
            with tarfile.open(tp, "r:*") as tf:
                for mem in tf.getmembers():
                    m_mn = _FORBIDDEN_HYGIENE_RE.search(mem.name)
                    if m_mn:
                        violations.append(f"member_name:{mem.name}:{m_mn.group(0)}")
                    for fld_name, fld_val in (("uname", mem.uname), ("gname", mem.gname)):
                        if fld_val and _FORBIDDEN_HYGIENE_RE.search(fld_val):
                            violations.append(f"member_{fld_name}:{mem.name}:{fld_val}")
                    if mem.isfile() and mem.size <= 50 * MIB and Path(mem.name).suffix.lower() in _TEXT_EXTS:
                        fh = tf.extractfile(mem)
                        if fh is not None:
                            raw = fh.read()
                            if b"\r" in raw:
                                violations.append(f"member_cr:{mem.name}")
                            if raw.startswith(b"\xef\xbb\xbf"):
                                violations.append(f"member_bom:{mem.name}")
                            txt = raw.decode("utf-8", errors="ignore")
                            m_mc = _FORBIDDEN_HYGIENE_RE.search(txt)
                            if m_mc:
                                violations.append(f"member_content:{mem.name}:{m_mc.group(0)}")

    return {
        "ok": len(violations) == 0,
        "rc": 0 if len(violations) == 0 else 2,
        "status": "HYGIENE_OK" if len(violations) == 0 else "HYGIENE_VIOLATION",
        "n_violations": len(violations),
        "violations": violations,
    }


# ---------------------------------------------------------------------------
# 9. CLI Entrypoint
# ---------------------------------------------------------------------------

def _cli_preflight_ram(a: argparse.Namespace) -> int:
    live = probe_live_ram_budget()
    overridden = False
    mapping = [
        ("override_host_avail_bytes", "host_mem_avail_bytes"),
        ("override_cgroup_avail_bytes", "cgroup_avail_bytes"),
        ("override_slurm_limit_bytes", "slurm_limit_bytes"),
        ("override_rss_bytes", "current_rss_bytes"),
        ("override_rlimit_as_bytes", "rlimit_as_soft_bytes"),
        ("override_vmsize_bytes", "current_virtual_bytes"),
    ]
    for attr, key in mapping:
        val = getattr(a, attr, None)
        if val is not None:
            live[key] = int(val)
            overridden = True
    res = evaluate_cpu_ram_preflight(a.workload, **live)
    res["overridden"] = overridden
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return int(res["rc"])


def _cli_preflight_vram(a: argparse.Namespace) -> int:
    if a.nvidia_smi_csv is not None:
        csv_txt = a.nvidia_smi_csv
    else:
        proc = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,uuid,memory.total,memory.free", "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=30,
        )
        csv_txt = proc.stdout if proc.returncode == 0 else ""
    rows = parse_nvidia_smi_csv(csv_txt)
    res = evaluate_assigned_gpu_vram_preflight(
        a.cells,
        assigned_device_id=a.device_id,
        nvidia_smi_rows=rows,
        gpu_mem_gb=getattr(a, "gpu_mem_gb", 18.0),
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    return int(res["rc"])


def _parse_finite_json_float(token: str) -> float:
    v = float(token)
    if not math.isfinite(v):
        raise ValueError(f"nonfinite_json_float:{token}")
    return v


def _reject_nonfinite_json_const(token: str) -> Any:
    raise ValueError(f"nonfinite_json_constant:{token}")


def _safe_load_json(path: Path) -> Any:
    try:
        return json.loads(
            Path(path).read_text(encoding="utf-8"),
            parse_float=_parse_finite_json_float,
            parse_constant=_reject_nonfinite_json_const,
        )
    except (OSError, json.JSONDecodeError, UnicodeDecodeError, RecursionError, ValueError):
        return None


def _load_and_verify_sealed_g0_for_cli(
    g0_path: Path,
    g0_agg_path: Path | None = None,
) -> tuple[Any, list[str]]:
    """W1GT-02: Verify approved sealed Wave 1F G0 receipt/aggregate bytes & canonical JSON hashes before gate scoring."""
    errs: list[str] = []
    repo_root = Path(__file__).resolve().parent.parent
    sealed_rec = repo_root / WAVE1G_G0_PIN["sealed_receipt_relpath"]
    sealed_agg = Path(g0_agg_path) if g0_agg_path is not None else (repo_root / WAVE1G_G0_PIN["sealed_aggregate_relpath"])

    # Verify sealed aggregate source bytes if provided or present in repo
    sealed_pair_verified = False
    if g0_agg_path is not None:
        if not sealed_agg.is_file() or sha256_file(sealed_agg) != WAVE1G_G0_PIN["aggregate_sha256"]:
            errs.append("g0_sealed_aggregate_sha256_mismatch")
    if sealed_rec.is_file() and sealed_agg.is_file():
        if sha256_file(sealed_rec) != WAVE1G_G0_PIN["receipt_sha256"]:
            errs.append("repo_sealed_g0_receipt_sha256_mismatch")
        elif sha256_file(sealed_agg) != WAVE1G_G0_PIN["aggregate_sha256"]:
            errs.append("repo_sealed_g0_aggregate_sha256_mismatch")
        else:
            sealed_pair_verified = True

    p = Path(g0_path)
    if not p.is_file():
        return None, errs + ["g0_input_file_missing"]

    # Case A: Caller passed exact raw sealed Wave 1F receipt file
    try:
        raw_sha = sha256_file(p)
    except OSError as exc:
        return None, errs + [f"g0_input_read_error:{exc}"]

    if raw_sha == WAVE1G_G0_PIN["receipt_sha256"]:
        if not sealed_agg.is_file() or sha256_file(sealed_agg) != WAVE1G_G0_PIN["aggregate_sha256"]:
            return _safe_load_json(p), errs + ["g0_raw_receipt_requires_verified_sealed_aggregate"]
        try:
            return attach_g0_tau2_from_w1f_aggregate(sealed_agg, p), errs
        except Exception as exc:
            return None, errs + [f"g0_sealed_attach_error:{type(exc).__name__}:{exc}"]

    # Case B: Caller passed pre-attached JSON (e.g. from attach_g0_tau2_from_w1f_aggregate) -> verify BOTH canonical hashes!
    loaded = _safe_load_json(p)
    if not isinstance(loaded, dict):
        return loaded, errs + ["g0_input_invalid_json_or_type"]

    t2 = loaded.get("tau2_geom16")
    base_rec = {k: v for k, v in loaded.items() if k != "tau2_geom16"}
    try:
        got_rec_canon = hashlib.sha256(_canon_json(base_rec).encode("utf-8")).hexdigest()
    except (TypeError, ValueError):
        got_rec_canon = ""
    if got_rec_canon != WAVE1G_G0_PIN["receipt_canonical_json_sha256"]:
        errs.append("g0_sealed_receipt_canonical_hash_mismatch")

    if not isinstance(t2, dict) or not isinstance(t2.get("offsets"), list):
        errs.append("g0_sealed_tau2_offsets_missing")
    else:
        try:
            got_off_canon = hashlib.sha256(_canon_json(t2["offsets"]).encode("utf-8")).hexdigest()
        except (TypeError, ValueError):
            got_off_canon = ""
        if got_off_canon != WAVE1G_G0_PIN["tau2_offsets_canonical_sha256"]:
            errs.append("g0_sealed_tau2_offsets_canonical_hash_mismatch")

    # If valid and sealed source files exist, supply canonical G0 fields directly from verified sealed Wave 1F source
    if not errs and sealed_pair_verified:
        try:
            return attach_g0_tau2_from_w1f_aggregate(sealed_agg, sealed_rec), []
        except Exception as exc:
            return loaded, [f"g0_sealed_attach_error:{type(exc).__name__}:{exc}"]
    return loaded, errs


def _publish_cli_eval_result(
    gate_name: str,
    stage_num: int,
    out_path: Path,
    eval_fn: Any,
    extra_tech_reasons: list[str] | None = None,
) -> int:
    """W1GT-02 & W1GT-03: Merge sealed-G0 pin errors, catch evaluation AND serialization exceptions, ALWAYS overwrite --out."""
    try:
        res = eval_fn()
        if extra_tech_reasons:
            res = dict(res)
            res["tech_reasons"] = list(extra_tech_reasons) + list(res.get("tech_reasons", []))
            res["mechanical_verdict"] = "TECH_ERROR"
            res["transport_verdict"] = "TECH_ERROR"
            if "stage2_eligible" in res:
                res["stage2_eligible"] = False
        # Perform atomic serialization INSIDE try so any NaN/Inf/type serialization ValueError also triggers TECH_ERROR overwrite!
        write_json_atomic(out_path, res)
        print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))
        return 0 if res.get("mechanical_verdict") != "TECH_ERROR" and res.get("transport_verdict") != "TECH_ERROR" else 2
    except Exception as exc:
        err_res: dict[str, Any] = {
            "gate": gate_name,
            "stage": stage_num,
            "label": WAVE1G_LABEL,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "z_alignment_tested": False,
            "mechanical_verdict": "TECH_ERROR",
            "transport_verdict": "TECH_ERROR",
            "tech_reasons": list(extra_tech_reasons or []) + [f"unhandled_eval_exception:{type(exc).__name__}:{exc}"],
            "mech_reasons": [],
            "transport_reasons": [],
        }
        if stage_num == 1:
            err_res["stage2_eligible"] = False
        write_json_atomic(out_path, err_res)
        print(json.dumps(err_res, indent=2, ensure_ascii=False, allow_nan=False))
        return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 3D Wave 1G qualification & preflight tool (v2.2)")
    ap.add_argument("--check-w1g", action="store_true", help="Run Wave 1G registry & locked producer pin self-check")
    sub = ap.add_subparsers(dest="cmd")

    p_ram = sub.add_parser("PREFLIGHT_RAM", help="W1G-02 4-term fail-closed CPU RAM preflight")
    p_ram.add_argument("--workload", required=True, choices=sorted(WAVE1G_RAM_MIN_GIB.keys()))
    p_ram.add_argument("--override-host-avail-bytes", type=int, default=None)
    p_ram.add_argument("--override-cgroup-avail-bytes", type=int, default=None)
    p_ram.add_argument("--override-slurm-limit-bytes", type=int, default=None)
    p_ram.add_argument("--override-rss-bytes", type=int, default=None)
    p_ram.add_argument("--override-rlimit-as-bytes", type=int, default=None)
    p_ram.add_argument("--override-vmsize-bytes", type=int, default=None)

    p_vram = sub.add_parser("PREFLIGHT_VRAM", help="W1G-06 + W1GT-05 assigned-device GPU VRAM preflight")
    p_vram.add_argument("--cells", type=int, required=True, choices=[10, 12])
    p_vram.add_argument("--device-id", required=True)
    p_vram.add_argument("--nvidia-smi-csv", default=None)
    p_vram.add_argument("--gpu-mem-gb", type=float, default=18.0)

    p_hyg = sub.add_parser("HYGIENE_CHECK", help="W1F-06 tree and tarball member/content hygiene check")
    p_hyg.add_argument("--root", type=Path, default=None)
    p_hyg.add_argument("--tgz", type=Path, default=None)

    p_g0 = sub.add_parser("BUILD_G0_EVIDENCE", help="W1G-03 build signed G0 C1R + SE/AM floor evidence from physical .npz")
    p_g0.add_argument("--npz", type=Path, required=True)
    p_g0.add_argument("--receipt", type=Path, required=True)
    p_g0.add_argument("--out", type=Path, required=True)

    p_t16 = sub.add_parser("RUN_TAU2_16", help="RAM-gated 16-offset tau2_geom16 + optional full-f64 C1R")
    p_t16.add_argument("--npz", type=Path, required=True)
    p_t16.add_argument("--arm", required=True)
    p_t16.add_argument("--state", choices=["load", "unload"], default="load")
    p_t16.add_argument("--r-gb", type=float, default=0.0)
    p_t16.add_argument("--run-c1r", action="store_true")
    p_t16.add_argument("--target-nx", type=int, default=None)
    p_t16.add_argument("--target-ny", type=int, default=None)
    p_t16.add_argument("--out", type=Path, required=True)

    p_s1 = sub.add_parser("EVAL_STAGE1", help="Evaluate Stage 1 (EVAL_W1G_REFINE_10C_12C)")
    p_s1.add_argument("--g0", type=Path, required=True)
    p_s1.add_argument("--g0-agg", type=Path, default=None)
    p_s1.add_argument("--g1", type=Path, required=True)
    p_s1.add_argument("--g2", type=Path, required=True)
    p_s1.add_argument("--g3", type=Path, required=True)
    p_s1.add_argument("--g0-evidence", type=Path, required=True)
    p_s1.add_argument("--g0-npz", type=Path, default=None)
    p_s1.add_argument("--g1-npz", type=Path, default=None)
    p_s1.add_argument("--g2-npz", type=Path, default=None)
    p_s1.add_argument("--g3-npz", type=Path, default=None)
    p_s1.add_argument("--out", type=Path, required=True)

    p_qs = sub.add_parser("EVAL_QS_10C", help="Evaluate Stage 2 EVAL_W1G_QS_10C")
    p_qs.add_argument("--g0", type=Path, required=True)
    p_qs.add_argument("--g0-agg", type=Path, default=None)
    p_qs.add_argument("--g4", type=Path, required=True)
    p_qs.add_argument("--g0-evidence", type=Path, required=True)
    p_qs.add_argument("--g0-npz", type=Path, default=None)
    p_qs.add_argument("--g4-npz", type=Path, default=None)
    p_qs.add_argument("--out", type=Path, required=True)

    p_sh = sub.add_parser("EVAL_SHIFT_10C", help="Evaluate Stage 2 EVAL_W1G_SHIFT_10C")
    p_sh.add_argument("--g0", type=Path, required=True)
    p_sh.add_argument("--g0-agg", type=Path, default=None)
    p_sh.add_argument("--g5", type=Path, required=True)
    p_sh.add_argument("--g0-evidence", type=Path, required=True)
    p_sh.add_argument("--g0-npz", type=Path, default=None)
    p_sh.add_argument("--g5-npz", type=Path, default=None)
    p_sh.add_argument("--out", type=Path, required=True)

    p_sd = sub.add_parser("EVAL_SEEDS_10C", help="Evaluate Stage 2 EVAL_W1G_SEEDS_10C")
    p_sd.add_argument("--g0", type=Path, required=True)
    p_sd.add_argument("--g0-agg", type=Path, default=None)
    p_sd.add_argument("--g2", type=Path, required=True)
    p_sd.add_argument("--g6", type=Path, required=True)
    p_sd.add_argument("--g0-evidence", type=Path, required=True)
    p_sd.add_argument("--g0-npz", type=Path, default=None)
    p_sd.add_argument("--g2-npz", type=Path, default=None)
    p_sd.add_argument("--g6-npz", type=Path, default=None)
    p_sd.add_argument("--out", type=Path, required=True)

    p_dc = sub.add_parser("RUN_CPU_DECOMP", help="W1G-05 + W1GT-06 RAM-gated conditional CPU decomposition T(p,v)")
    p_dc.add_argument("--npz-10c", type=Path, required=True)
    p_dc.add_argument("--npz-12c", type=Path, required=True)
    p_dc.add_argument("--seed-label", required=True)
    p_dc.add_argument("--common-window-mode", choices=["require_match", "intersect"], default="require_match")
    p_dc.add_argument("--out", type=Path, required=True)

    p_l2 = sub.add_parser("COMPUTE_LAYER2", help="W1G-02 RAM-gated single-origin (0,0) Layer 2 coverage/interface")
    p_l2.add_argument("--npz", type=Path, required=True)
    p_l2.add_argument("--receipt", type=Path, required=True)
    p_l2.add_argument("--out", type=Path, required=True)

    a = ap.parse_args(argv)
    if a.check_w1g:
        chk = run_self_check()
        print(json.dumps(chk, indent=2, ensure_ascii=False))
        return 0 if chk["status"] == "CHECK_W1G_OK" else 2

    if a.cmd == "PREFLIGHT_RAM":
        return _cli_preflight_ram(a)
    if a.cmd == "PREFLIGHT_VRAM":
        return _cli_preflight_vram(a)
    if a.cmd == "HYGIENE_CHECK":
        res = scan_archive_and_tree_hygiene(a.root, tgz_path=a.tgz)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res["rc"])
    if a.cmd == "BUILD_G0_EVIDENCE":
        ev = build_g0_c1r_and_floor_evidence(a.npz, a.receipt)
        if ev.get("rc", 2) == 0:
            write_json_atomic(a.out, ev)
        print(json.dumps(ev, indent=2, ensure_ascii=False))
        return int(ev.get("rc", 2))
    if a.cmd == "RUN_TAU2_16":
        res = run_tau2_geom16_from_npz_w1g(
            a.npz, arm_name=a.arm, state=a.state, r_gb=a.r_gb,
            run_c1r=a.run_c1r, target_nx=a.target_nx, target_ny=a.target_ny,
        )
        if res.get("rc", 2) == 0:
            write_json_atomic(a.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res.get("rc", 2))
    if a.cmd == "EVAL_STAGE1":
        g0_obj, g0_errs = _load_and_verify_sealed_g0_for_cli(a.g0, a.g0_agg)
        return _publish_cli_eval_result(
            "EVAL_W1G_REFINE_10C_12C", 1, a.out,
            lambda: evaluate_w1g_refine_stage1(
                g0_obj,
                _safe_load_json(a.g1),
                _safe_load_json(a.g2),
                _safe_load_json(a.g3),
                g0_evidence=_safe_load_json(a.g0_evidence),
                g0_npz=a.g0_npz, g1_npz=a.g1_npz, g2_npz=a.g2_npz, g3_npz=a.g3_npz,
            ),
            extra_tech_reasons=g0_errs,
        )
    if a.cmd == "EVAL_QS_10C":
        g0_obj, g0_errs = _load_and_verify_sealed_g0_for_cli(a.g0, a.g0_agg)
        return _publish_cli_eval_result(
            "EVAL_W1G_QS_10C", 2, a.out,
            lambda: evaluate_w1g_qs_10c(
                g0_obj,
                _safe_load_json(a.g4),
                g0_evidence=_safe_load_json(a.g0_evidence),
                g0_npz=a.g0_npz, g4_npz=a.g4_npz,
            ),
            extra_tech_reasons=g0_errs,
        )
    if a.cmd == "EVAL_SHIFT_10C":
        g0_obj, g0_errs = _load_and_verify_sealed_g0_for_cli(a.g0, a.g0_agg)
        return _publish_cli_eval_result(
            "EVAL_W1G_SHIFT_10C", 2, a.out,
            lambda: evaluate_w1g_shift_10c(
                g0_obj,
                _safe_load_json(a.g5),
                g0_evidence=_safe_load_json(a.g0_evidence),
                g0_npz=a.g0_npz, g5_npz=a.g5_npz,
            ),
            extra_tech_reasons=g0_errs,
        )
    if a.cmd == "EVAL_SEEDS_10C":
        g0_obj, g0_errs = _load_and_verify_sealed_g0_for_cli(a.g0, a.g0_agg)
        return _publish_cli_eval_result(
            "EVAL_W1G_SEEDS_10C", 2, a.out,
            lambda: evaluate_w1g_seeds_10c(
                g0_obj,
                _safe_load_json(a.g2),
                _safe_load_json(a.g6),
                g0_evidence=_safe_load_json(a.g0_evidence),
                g0_npz=a.g0_npz, g2_npz=a.g2_npz, g6_npz=a.g6_npz,
            ),
            extra_tech_reasons=g0_errs,
        )
    if a.cmd == "RUN_CPU_DECOMP":
        try:
            res = run_cpu_decomposition_from_npzs(
                a.npz_10c, a.npz_12c, seed_label=a.seed_label, common_window_mode=a.common_window_mode,
            )
            write_json_atomic(a.out, res)
            print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))
            return int(res.get("rc", 2))
        except Exception as exc:
            err_dc = {
                "rc": 2,
                "status": "REFUSED_WINDOW_MISMATCH",
                "seed": a.seed_label,
                "reason": f"unhandled_decomp_exception:{type(exc).__name__}:{exc}",
            }
            write_json_atomic(a.out, err_dc)
            print(json.dumps(err_dc, indent=2, ensure_ascii=False, allow_nan=False))
            return 2
    if a.cmd == "COMPUTE_LAYER2":
        res = compute_layer2_from_npz_w1g(a.npz, a.receipt)
        if res.get("rc", 2) == 0:
            write_json_atomic(a.out, res)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res.get("rc", 2))

    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
