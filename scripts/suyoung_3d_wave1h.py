#!/usr/bin/env python3
"""Suyoung 3D Wave 1H tooling (draft v0.1): Model 3 12c <-> 14c refinement on two seeds (s101, s202).

Registration draft: docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md

Design rule: the frozen Wave 1G tool (scripts/suyoung_3d_wave1g.py, sha256 2ed364ec...) and the locked producer
(3 files, generation w1f_route_ii_bc_v2) are imported and CALLED, never edited.  Gate logic, thresholds and the
tau2_geom16 estimator are the Wave 1G Stage 1 ones; this file adds only what the 12c <-> 14c pair needs:

  - Wave 1H registry: two new 14c GPU arms + read-only reuse of the Wave 1G Stage 1 12c arms G1 / G3 (sha256 pins)
  - 14c producer CLI builder (relative output paths only, so receipts carry no absolute path; Wave 1G Stage 1
    bundle refusal BUNDLE_REFUSED_HYGIENE came from absolute RUN_DIR / OUT_DIR paths)
  - CPU RAM workloads 12c / 14c (the frozen _select_ram_workload maps any cells >= 12 to the 12c gate)
  - 14c assigned-device VRAM preflight (the frozen preflight accepts only cells 10 / 12)
  - fingerprinted RUN_TAU2_16 (input .npz name/sha256/bytes before and after, tool and producer sha256, Python /
    NumPy / thread env, ru_maxrss, UTC start/end, own-window layer record) for W1GDI-01 / W1GDA-P201 / W1GDA-P203
  - 12c reuse pin checks and the recompute binding check (sealed Stage 1 t16 == recomputed t16 from the pinned .npz)
  - EVAL_W1H_REFINE_12C_14C with the own-window rule enforced (no common / intersect window in the gate)

Labels stay DEVELOPMENT_DATA_ONLY (physics_result / stage3_go / three_dimensional_go / z_alignment_tested false).
"""
from __future__ import annotations

import argparse
import copy
from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import re
import sys
import time
from typing import Any

try:
    import resource
except ImportError:  # pragma: no cover - non-POSIX
    resource = None  # type: ignore[assignment]

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_wave1g as w1g  # noqa: E402  (frozen Wave 1G tool, imported only)

GIB = 1024 ** 3
MIB = 1024 ** 2

WAVE1H_LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1H_M3_12C14C_CONV_LAB20261014"
WAVE1H_PLAN_SCHEMA = "suyoung3d_wave1h_plan_v0_1"
WAVE1H_PREREG_PATH = "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
WAVE1G_TOOL_SHA256_PIN = "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a"
WAVE1H_PRODUCER_SHA256: dict[str, str] = dict(w1g.WAVE1G_PRODUCER_SHA256)

#: Gate window rule (fixed before results): each arm's tau2_geom16 is computed on its OWN compacted bed
#: [z_floor_box, z_after_load_box] on its OWN grid (Wave 1F / Wave 1G Stage 1 estimator).  No common window.
WAVE1H_WINDOW_RULE = "own_window_each_arm"
#: receipts store z_after_load_box rounded to 6 decimals -> half a unit of the 6th decimal is the honest tolerance
WAVE1H_WINDOW_ABS_TOL_BOX = 1e-6
WAVE1H_GEOMETRY_UM: dict[str, float] = {"lx_um": 20.0, "ly_um": 20.0}

WAVE1H_NEW_ARMS: dict[str, dict[str, Any]] = {
    a["name"]: a
    for a in (
        w1g._arm("H1", "w1h_m3_mu25_v0025_14c_s101", 1, False, 0.25, 0.0025, 14, (0.0, 0.0, 0.0), 101, "w1h_s101_14c_refine"),
        w1g._arm("H2", "w1h_m3_mu25_v0025_14c_s202", 1, False, 0.25, 0.0025, 14, (0.0, 0.0, 0.0), 202, "w1h_s202_14c_refine"),
    )
}

_STAGE1_REL = "docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"

#: Read-only reuse of Wave 1G Stage 1 12c arms (job 406783).  raw = receipt on the compute server (done-file
#: json_sha256); repo_masked = repo copy with save_state_path masked to '~/' (README section 4).  t16 repo copy = raw.
WAVE1H_REUSE_12C: dict[str, dict[str, Any]] = {
    "w1g_m3_mu25_v0025_12c_s101": {
        "wave1g_role_id": "G1",
        "cells_per_d_se": 12,
        "seed": 101,
        "platen_mach": 0.0025,
        "expected_label": w1g.WAVE1G_LABEL,
        "pack_sha256": w1g.WAVE1G_SEED_PACK_SHA256[101],
        "raw_receipt_sha256": "61f195cbadf1981ba542ce335b31e65b64aabf16c1d08e0d02c24cb92c740d0c",
        "repo_masked_receipt_sha256": "da14847012c407b6539d0cefc63c8f11d35fa1edda5ceac795b8e5daed0cbf8c",
        "t16_sha256": "bf77851deb01ad611441986bd574e1f5a64bff64af9f8260d2c8a1b6bf368abd",
        "npz_sha256": "3e7fcf65080e3baf0e893e4141691b2c5a321ca5c3d20e4cf1d9657628c90ffc",
        "npz_bytes": 895260353,
        "expected_tau2_geom16": 5.100015176888602,
        "sealed_receipt_relpath": f"{_STAGE1_REL}/out_wave1g/w1g_m3_mu25_v0025_12c_s101.json",
        "sealed_t16_relpath": f"{_STAGE1_REL}/post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json",
    },
    "w1g_m3_mu25_v0025_12c_s202": {
        "wave1g_role_id": "G3",
        "cells_per_d_se": 12,
        "seed": 202,
        "platen_mach": 0.0025,
        "expected_label": w1g.WAVE1G_LABEL,
        "pack_sha256": w1g.WAVE1G_SEED_PACK_SHA256[202],
        "raw_receipt_sha256": "a472a50a36165bbc994242f33451dbf0ddc68052c716f993ef8ac2ea30974f2f",
        "repo_masked_receipt_sha256": "57e6301db798d4d873a07d51fbd9fa628b58f12446119572ba264f14248d66eb",
        "t16_sha256": "5b82d2e69ce6f68957a5626685de4dc2d7cd50b3587b22d9a26504b66852795a",
        "npz_sha256": "f65f30c058bf42a7ffc34710f225a93901002af49c692bf87806812efbd0470e",
        "npz_bytes": 895010808,
        "expected_tau2_geom16": 3.9024093171446834,
        "sealed_receipt_relpath": f"{_STAGE1_REL}/out_wave1g/w1g_m3_mu25_v0025_12c_s202.json",
        "sealed_t16_relpath": f"{_STAGE1_REL}/post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json",
    },
}

#: (seed tag, 12c reused arm, 14c new arm)
WAVE1H_SEED_PAIRS: tuple[tuple[str, str, str], ...] = (
    ("s101", "w1g_m3_mu25_v0025_12c_s101", "w1h_m3_mu25_v0025_14c_s101"),
    ("s202", "w1g_m3_mu25_v0025_12c_s202", "w1h_m3_mu25_v0025_14c_s202"),
)

#: CPU RAM gates (GiB) before any array allocation.  12c = the Wave 1G value (32 GiB = 2.52 x its 12.70 GiB lower
#: bound).  14c = this registration's rule: 2.5 x the shape lower bound 20.40 GiB (Co-Area 14 full + 10 one-shorter
#: float64 arrays at 560 x 560 x 300 sub-cells + original/shifted points and IDs of 69,020,179 points) = 51.0, rounded
#: up to a multiple of 8 = 56 (2.75 x).  Wave 1G gates were 2.14-2.52 x their lower bounds.  Not a measured peak RSS.
WAVE1H_RAM_MIN_GIB: dict[str, int] = {"12c_compacted": 32, "14c_compacted": 56}
WAVE1H_CELLS_TO_WORKLOAD: dict[int, str] = {12: "12c_compacted", 14: "14c_compacted"}

#: Assigned-device VRAM gate (MiB) and producer field floor (GiB = 14,264,204,216 B / 2^30 = 13.2846, rounded up).
#: 20,480 MiB free guarantees the locked producer's ti.init cap = min(18, 0.85 total, 0.90 free) = 18.0 GiB.
WAVE1H_VRAM_MIN_MIB: dict[int, int] = {14: 20480}
WAVE1H_VRAM_FIELD_FLOOR_GIB: dict[int, float] = {14: 13.285}

_GATE_THRESHOLD_KEYS = (
    "ref_d_phi",
    "ref_d_f_am",
    "ref_rel_tau2",
    "ke_over_wext_max",
    "target_pressure_rel_max",
    "pair_pressure_rel_max",
    "v_wall_rel_max",
)


def _utc_now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _maxrss_kb() -> tuple[int | None, int | None]:
    if resource is None:
        return None, None
    return (int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss),
            int(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss))


def _redact_gpu_id(val: Any) -> Any:
    """GPU UUIDs go into return bundles -> keep a sha256 prefix only (indices are kept as they are)."""
    s = str(val).strip() if val is not None else ""
    if s.upper().startswith(("GPU-", "MIG-")):
        return "uuid_sha12:" + hashlib.sha256(s.encode("utf-8")).hexdigest()[:12]
    return val


_GPU_UUID_RE = re.compile(r"(?:GPU|MIG)-[0-9A-Za-z/-]+", re.IGNORECASE)


def _redact_gpu_text(text: Any) -> str:
    return _GPU_UUID_RE.sub(lambda m: "uuid_sha12:" + hashlib.sha256(m.group(0).encode("utf-8")).hexdigest()[:12], str(text))


def _flags() -> dict[str, Any]:
    return {
        "label": WAVE1H_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "z_alignment_tested": False,
        "contact_area_role": "diagnostic_only",
        "contact_area_gated": False,
    }


# ---------------------------------------------------------------------------
# 1. Plan, pins, self-check, producer CLI
# ---------------------------------------------------------------------------

def build_wave1h_plan() -> dict[str, Any]:
    return {
        "schema": WAVE1H_PLAN_SCHEMA,
        **_flags(),
        "prereg_path": WAVE1H_PREREG_PATH,
        "producer_sha256": dict(WAVE1H_PRODUCER_SHA256),
        "wave1g_tool_sha256": WAVE1G_TOOL_SHA256_PIN,
        "new_arms": [WAVE1H_NEW_ARMS[k] for k in WAVE1H_NEW_ARMS],
        "reuse_12c": copy.deepcopy(WAVE1H_REUSE_12C),
        "seed_pairs": [list(p) for p in WAVE1H_SEED_PAIRS],
        "common": dict(w1g.WAVE1G_COMMON_SPEC),
        "pinned_servo": dict(w1g.WAVE1G_PINNED_SERVO),
        "gate_keys": {k: (list(v) if isinstance(v, tuple) else v) for k, v in w1g.WAVE1G_GATE_KEYS.items()},
        "thresholds": {k: str(w1g.WAVE1G_THRESHOLDS[k]) for k in _GATE_THRESHOLD_KEYS},
        "ram_min_gib": dict(WAVE1H_RAM_MIN_GIB),
        "vram_min_mib": {str(k): v for k, v in WAVE1H_VRAM_MIN_MIB.items()},
        "vram_field_floor_gib": {str(k): v for k, v in WAVE1H_VRAM_FIELD_FLOOR_GIB.items()},
        "window_rule": WAVE1H_WINDOW_RULE,
        "window_abs_tol_box": WAVE1H_WINDOW_ABS_TOL_BOX,
        "tau2_offsets_dx": [list(o) for o in w1g.TAU2_16_OFFSETS],
        "auto_extend_16c": False,
        "auto_rerun_on_recontact": False,
    }


def wave1h_plan_sha256() -> str:
    return hashlib.sha256(w1g._canon_json(build_wave1h_plan()).encode("utf-8")).hexdigest()


def verify_pins_w1h(scripts_dir: Path | None = None) -> tuple[bool, dict[str, str], list[str]]:
    """Locked producer 3 files (frozen 1G check) + the frozen Wave 1G tool file actually imported."""
    sd = Path(scripts_dir) if scripts_dir is not None else _THIS_DIR
    _ok, got, errs = w1g.verify_producer_pins(sd)
    errs = list(errs)
    w1g_file = Path(w1g.__file__).resolve()
    w1g_sha = w1g.sha256_file(w1g_file) if w1g_file.is_file() else ""
    got = dict(got)
    got["suyoung_3d_wave1g.py"] = w1g_sha
    if w1g_sha != WAVE1G_TOOL_SHA256_PIN:
        errs.append("wave1g_tool_sha256_mismatch")
    if w1g_file.parent != sd.resolve():
        errs.append("wave1g_tool_imported_from_other_directory")
    return (len(errs) == 0), got, errs


def run_self_check_w1h() -> dict[str, Any]:
    pins_ok, got, errs = verify_pins_w1h()
    reasons = list(errs)
    if sorted(WAVE1H_NEW_ARMS) != ["w1h_m3_mu25_v0025_14c_s101", "w1h_m3_mu25_v0025_14c_s202"]:
        reasons.append("new_arm_registry_mismatch")
    for name, spec in WAVE1H_NEW_ARMS.items():
        if spec["cells_per_d_se"] != 14 or spec["platen_mach"] != 0.0025 or spec["grid_origin_shift_dx"] != [0.0, 0.0, 0.0]:
            reasons.append(f"new_arm_spec_mismatch:{name}")
    for seed_tag, n12, n14 in WAVE1H_SEED_PAIRS:
        if WAVE1H_REUSE_12C[n12]["seed"] != WAVE1H_NEW_ARMS[n14]["seed"] or seed_tag != f"s{WAVE1H_NEW_ARMS[n14]['seed']}":
            reasons.append(f"seed_pair_mismatch:{seed_tag}")
        if WAVE1H_REUSE_12C[n12]["wave1g_role_id"] != w1g.WAVE1G_REGISTERED_ARMS.get(n12, {}).get("role_id"):
            reasons.append(f"reuse_arm_not_wave1g_registered:{n12}")
    if w1g.WAVE1G_THRESHOLDS["ref_rel_tau2"] != Decimal("0.10") or w1g.WAVE1G_THRESHOLDS["ref_d_phi"] != Decimal("0.01"):
        reasons.append("wave1g_thresholds_changed")
    return {
        "status": "CHECK_W1H_OK" if not reasons else "CHECK_W1H_FAILED",
        "reasons": reasons,
        **_flags(),
        "producer_pins_ok": pins_ok,
        "wave1g_tool_sha256": got.get("suyoung_3d_wave1g.py", ""),
        "producer_sha256": {k: v for k, v in got.items() if k in WAVE1H_PRODUCER_SHA256},
        "wave1h_tool_sha256": w1g.sha256_file(Path(__file__).resolve()),
        "plan_sha256": wave1h_plan_sha256(),
        "n_new_arms": len(WAVE1H_NEW_ARMS),
        "n_reuse_arms": len(WAVE1H_REUSE_12C),
        "window_rule": WAVE1H_WINDOW_RULE,
        "auto_extend_16c": False,
    }


def build_arm_cli_args_w1h(arm_name: str, *, out_dir: Path, arch: str = "cuda") -> list[str]:
    """Exact locked-producer RUN_3WAY argv for a new 14c arm.  out_dir must be RELATIVE (receipt hygiene)."""
    if arm_name in WAVE1H_REUSE_12C:
        raise ValueError(f"{arm_name!r} is a read-only Wave 1G 12c reuse arm and must not be re-launched")
    if arm_name not in WAVE1H_NEW_ARMS:
        raise KeyError(f"Unregistered Wave 1H arm: {arm_name!r}")
    od = Path(out_dir)
    if od.is_absolute() or str(od).startswith("~") or any(part == ".." for part in od.parts):
        raise ValueError(f"out_dir must be a relative path inside the run directory (got {str(od)!r})")
    spec = WAVE1H_NEW_ARMS[arm_name]
    c = w1g.WAVE1G_COMMON_SPEC
    sv = w1g.WAVE1G_PINNED_SERVO
    sh = spec["grid_origin_shift_dx"]
    return [
        "RUN_3WAY",
        "--name", spec["name"],
        "--out", str(od / f"{spec['name']}.json"),
        "--save-state", str(od / f"{spec['name']}.npz"),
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
        "--floor-bc", str(sv["floor_bc"]),
        "--lid-bc", str(sv["lid_bc"]),
        "--lid-control", str(sv["lid_control"]),
        "--lid-slow-trigger-frac", str(sv["lid_slow_trigger_frac"]),
        "--lid-slow-factor", str(sv["lid_slow_factor"]),
        "--lid-servo-kp", str(sv["lid_servo_kp"]),
        "--label", WAVE1H_LABEL,
        "--arch", str(arch),
    ]


# ---------------------------------------------------------------------------
# 2. RAM and VRAM preflights (frozen term parsing / device matching reused; 14c thresholds added)
# ---------------------------------------------------------------------------

def select_ram_workload_w1h(cells_per_d_se: int) -> str:
    c = int(cells_per_d_se)
    if c not in WAVE1H_CELLS_TO_WORKLOAD:
        raise ValueError(f"Wave 1H supports cells 12 and 14 only (got {cells_per_d_se!r})")
    return WAVE1H_CELLS_TO_WORKLOAD[c]


def evaluate_cpu_ram_preflight_w1h(workload: str, **terms: Any) -> dict[str, Any]:
    """Fail-closed RAM gate: the frozen 4-term logic (MemAvailable, cgroup, Slurm-VmRSS, RLIMIT_AS-VmSize) gives
    eff_avail; the Wave 1H workload threshold is applied to it."""
    if workload not in WAVE1H_RAM_MIN_GIB:
        return {"ok": False, "rc": 2, "status": "REFUSED_INSUFFICIENT_RAM", "workload": workload,
                "reason": f"unknown_workload:{workload!r}", "eff_avail_bytes": 0, "required_bytes": None}
    req_gib = WAVE1H_RAM_MIN_GIB[workload]
    req = req_gib * GIB
    base = w1g.evaluate_cpu_ram_preflight("12c_compacted", **terms)
    if "limiting_term" not in base:
        return {"ok": False, "rc": 2, "status": "REFUSED_INSUFFICIENT_RAM", "workload": workload,
                "required_gib": req_gib, "required_bytes": req, "eff_avail_bytes": 0, "eff_avail_gib": 0.0,
                "terms": base.get("terms", {}), "reasons": list(base.get("reasons") or ["no_valid_ram_terms"]),
                "term_logic": "suyoung_3d_wave1g.evaluate_cpu_ram_preflight (frozen)"}
    eff = int(base["eff_avail_bytes"])
    ok = eff >= req
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "OK" if ok else "REFUSED_INSUFFICIENT_RAM",
        "workload": workload,
        "required_gib": req_gib,
        "required_bytes": req,
        "eff_avail_bytes": eff,
        "eff_avail_gib": round(eff / float(GIB), 4),
        "limiting_term": base["limiting_term"],
        "terms": base["terms"],
        "reasons": [] if ok else [f"eff_avail_bytes({eff}) < required_bytes({req}) via {base['limiting_term']}"],
        "term_logic": "suyoung_3d_wave1g.evaluate_cpu_ram_preflight (frozen)",
    }


def evaluate_assigned_gpu_vram_preflight_w1h(
    cells_per_d_se: int,
    *,
    assigned_device_id: str,
    nvidia_smi_rows: list[dict[str, Any]],
    gpu_mem_gb: float = 18.0,
) -> dict[str, Any]:
    """14c VRAM gate on the frozen device matching + locked-producer row-0 cap computation (W1G-06 / W1GT-05)."""
    def _refuse(reason: str, **extra: Any) -> dict[str, Any]:
        out = {"ok": False, "rc": 2, "status": "REFUSED_INSUFFICIENT_VRAM", "cells_per_d_se": cells_per_d_se,
               "assigned_device_id": _redact_gpu_id(assigned_device_id), "reason": reason}
        out.update(extra)
        return out

    if not isinstance(cells_per_d_se, int) or cells_per_d_se not in WAVE1H_VRAM_MIN_MIB:
        return _refuse(f"unsupported_cells_per_d_se:{cells_per_d_se}")
    req = WAVE1H_VRAM_MIN_MIB[cells_per_d_se]
    floor = WAVE1H_VRAM_FIELD_FLOOR_GIB[cells_per_d_se]
    base = w1g.evaluate_assigned_gpu_vram_preflight(
        12, assigned_device_id=assigned_device_id, nvidia_smi_rows=nvidia_smi_rows, gpu_mem_gb=gpu_mem_gb
    )
    cap = base.get("producer_init_cap_gb")
    free = base.get("assigned_free_mib")
    if not (w1g._is_finite_num(cap) and isinstance(free, int)):
        return _refuse(f"device_or_row0_unusable:{_redact_gpu_text(base.get('reason', ''))}", required_mib=req, field_floor_gib=floor)
    dev_s = str(assigned_device_id).strip()
    row0 = nvidia_smi_rows[0] if isinstance(nvidia_smi_rows[0], dict) else {}
    row0_is_assigned = dev_s in (str(row0.get("index", "")).strip(), str(row0.get("uuid", "")).strip())
    reasons: list[str] = []
    if free < req:
        reasons.append(f"assigned_free_mib({free}) < required_mib({req})")
    if float(cap) < floor:
        reasons.append(f"locked_producer_row0_cap_gb({float(cap):.1f}) < field_floor_gib({floor:.3f}) [row0_free_mib={base.get('row0_free_mib')}]")
    ok = not reasons
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "OK" if ok else "REFUSED_INSUFFICIENT_VRAM",
        "cells_per_d_se": cells_per_d_se,
        "assigned_device_id": _redact_gpu_id(dev_s),
        "assigned_index": base.get("assigned_index"),
        "assigned_uuid_sha12": (hashlib.sha256(str(base.get("assigned_uuid")).encode("utf-8")).hexdigest()[:12]
                                if base.get("assigned_uuid") else None),
        "assigned_total_mib": base.get("assigned_total_mib"),
        "assigned_free_mib": free,
        "required_mib": req,
        "row0_free_mib": base.get("row0_free_mib"),
        "row0_is_assigned": row0_is_assigned,
        "producer_init_cap_gb": float(cap),
        "field_floor_gib": floor,
        "reason": "; ".join(reasons),
        "matching_logic": "suyoung_3d_wave1g.evaluate_assigned_gpu_vram_preflight (frozen)",
    }


# ---------------------------------------------------------------------------
# 3. Own-window record and fingerprinted RUN_TAU2_16
# ---------------------------------------------------------------------------

def window_record_w1h(z_floor_box: float, z_top_box: float, *, nx: int, lx_um: float) -> dict[str, Any]:
    """Discrete layer bookkeeping of the own window (producer rule nz_bed = max(4, round(height / dx)), FV over nz - 1)."""
    zf, zt = float(z_floor_box), float(z_top_box)
    dx = 1.0 / float(nx)
    h = (zt - zf) / dx
    nz = max(4, int(round(h)))
    dx_um = float(lx_um) / float(nx)
    return {
        "rule": WAVE1H_WINDOW_RULE,
        "window_box": [zf, zt],
        "nx": int(nx),
        "dx_um": dx_um,
        "h_over_dx_raw": h,
        "nz_used": nz,
        "rounding_residual_layers": nz - h,
        "continuous_height_um": (zt - zf) * float(lx_um),
        "voxel_extent_um": nz * dx_um,
        "fv_span_um": (nz - 1) * dx_um,
    }


def _arm_expectation(arm_name: str) -> tuple[int | None, str | None]:
    if arm_name in WAVE1H_NEW_ARMS:
        return int(WAVE1H_NEW_ARMS[arm_name]["cells_per_d_se"]), None
    if arm_name in WAVE1H_REUSE_12C:
        return int(WAVE1H_REUSE_12C[arm_name]["cells_per_d_se"]), str(WAVE1H_REUSE_12C[arm_name]["npz_sha256"])
    return None, None


def run_tau2_geom16_from_npz_w1h(
    npz_path: Path,
    *,
    arm_name: str,
    run_c1r: bool = True,
    expect_npz_sha256: str | None = None,
    ram_preflight_override: dict[str, Any] | None = None,
    allow_unregistered_geometry: bool = False,
) -> dict[str, Any]:
    """Wave 1H RUN_TAU2_16: input identity + 12c/14c RAM gate, then the FROZEN Wave 1G estimator, then provenance.

    allow_unregistered_geometry is a test hook (tiny boxes); outputs made with it carry w1h_test_only = true and
    are refused by the binding check and the evaluator.
    """
    p = Path(npz_path)
    utc_start = _utc_now()

    def _refuse(status: str, reason: str, **extra: Any) -> dict[str, Any]:
        out = {"rc": 2, "status": status, "arm": arm_name, "reason": reason, "tau2_geom16": None, **_flags()}
        out.update(extra)
        return out

    cells_exp, pin_sha = _arm_expectation(arm_name)
    if cells_exp is None:
        return _refuse("REFUSED_UNKNOWN_ARM", f"not_a_wave1h_arm:{arm_name!r}")
    if not p.is_file():
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_missing")
    try:
        with np.load(p, allow_pickle=False) as z_meta:
            nx = int(z_meta["nx"][0])
            ny = int(z_meta["ny"][0])
            lx = float(z_meta["lx_um"][0])
            ly = float(z_meta["ly_um"][0])
    except Exception as exc:  # corrupt / missing metadata
        return _refuse("REFUSED_INPUT_IDENTITY", f"npz_metadata_unreadable:{type(exc).__name__}")
    if not (math.isfinite(lx) and lx > 0.0 and nx > 0):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_metadata_invalid")
    cells = int(round(nx / lx))
    if cells != cells_exp:
        return _refuse("REFUSED_INPUT_IDENTITY", f"npz_cells({cells})!=arm_cells({cells_exp})")
    if not allow_unregistered_geometry:
        geo_ok = (
            math.isclose(lx, WAVE1H_GEOMETRY_UM["lx_um"], abs_tol=1e-9)
            and math.isclose(ly, WAVE1H_GEOMETRY_UM["ly_um"], abs_tol=1e-9)
            and nx == int(round(WAVE1H_GEOMETRY_UM["lx_um"] * cells_exp))
            and ny == int(round(WAVE1H_GEOMETRY_UM["ly_um"] * cells_exp))
        )
        if not geo_ok:
            return _refuse("REFUSED_INPUT_IDENTITY", f"npz_geometry_not_registered:lx={lx},ly={ly},nx={nx},ny={ny}")
    workload = select_ram_workload_w1h(cells)
    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else w1g.probe_live_ram_budget()
    ram = evaluate_cpu_ram_preflight_w1h(workload, **ram_kwargs)
    if not ram["ok"]:
        return _refuse("REFUSED_INSUFFICIENT_RAM", "ram_preflight", ram_preflight_w1h=ram)
    sha_before = w1g.sha256_file(p)
    n_bytes = int(p.stat().st_size)
    if pin_sha is not None and sha_before != pin_sha:
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_sha256_not_registered_pin", input_npz_sha256=sha_before)
    if expect_npz_sha256 is not None and sha_before != str(expect_npz_sha256):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_sha256_not_expected", input_npz_sha256=sha_before)

    res = w1g.run_tau2_geom16_from_npz_w1g(
        p, arm_name=arm_name, state="load", r_gb=0.0, run_c1r=bool(run_c1r),
        ram_preflight_override=ram_preflight_override,
    )
    sha_after = w1g.sha256_file(p)
    rss_self, rss_child = _maxrss_kb()
    prov = {
        "input_npz": {"name": p.name, "sha256": sha_before, "bytes": n_bytes, "sha256_after": sha_after},
        "tools": {
            "wave1h_tool_sha256": w1g.sha256_file(Path(__file__).resolve()),
            "wave1g_tool_sha256": w1g.sha256_file(Path(w1g.__file__).resolve()),
            "producer_sha256": {fn: w1g.sha256_file(_THIS_DIR / fn) for fn in WAVE1H_PRODUCER_SHA256},
        },
        "env": {
            "python": platform.python_version(),
            "numpy": np.__version__,
            "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
            "openblas_num_threads": os.environ.get("OPENBLAS_NUM_THREADS"),
            "mkl_num_threads": os.environ.get("MKL_NUM_THREADS"),
            "slurm_job_id": os.environ.get("SLURM_JOB_ID"),
        },
        "utc_start": utc_start,
        "utc_end": _utc_now(),
        "ru_maxrss_kb_self": rss_self,
        "ru_maxrss_kb_children": rss_child,
    }
    if not isinstance(res, dict):
        return _refuse("TECH_ERROR", "frozen_estimator_returned_non_dict", w1h_provenance=prov)
    res = dict(res)
    res.update(_flags())
    res["w1h_provenance"] = prov
    res["ram_preflight_w1h"] = ram
    res["w1h_test_only"] = bool(allow_unregistered_geometry)
    if sha_after != sha_before:
        res["rc"] = 2
        res["status"] = "TECH_ERROR"
        res["reason"] = "input_npz_changed_during_run"
        return res
    if res.get("rc") == 0 and isinstance(res.get("window_box"), list) and len(res["window_box"]) == 2:
        res["w1h_window"] = window_record_w1h(res["window_box"][0], res["window_box"][1], nx=int(res["vox_nx"]), lx_um=lx)
    return res


# ---------------------------------------------------------------------------
# 4. 12c reuse pins, recompute binding, assembly, own-window rule
# ---------------------------------------------------------------------------

def verify_reuse_12c_inputs(
    arm_name: str,
    *,
    receipt_path: Path,
    t16_path: Path,
    npz_path: Path | None = None,
) -> list[str]:
    """File-level pins of a reused Wave 1G 12c arm: receipt (raw or repo-masked), sealed t16, and (if given) the .npz."""
    if arm_name not in WAVE1H_REUSE_12C:
        return [f"not_a_reuse_arm:{arm_name!r}"]
    pin = WAVE1H_REUSE_12C[arm_name]
    errs: list[str] = []
    rp, tp = Path(receipt_path), Path(t16_path)
    rec = t16 = None
    if not rp.is_file():
        errs.append("receipt_missing")
    else:
        sha = w1g.sha256_file(rp)
        if sha not in (pin["raw_receipt_sha256"], pin["repo_masked_receipt_sha256"]):
            errs.append(f"receipt_sha256_not_pinned:{sha[:16]}")
        rec = w1g._safe_load_json(rp)
    if not tp.is_file():
        errs.append("t16_missing")
    else:
        sha = w1g.sha256_file(tp)
        if sha != pin["t16_sha256"]:
            errs.append(f"t16_sha256_not_pinned:{sha[:16]}")
        t16 = w1g._safe_load_json(tp)
    if isinstance(rec, dict):
        for key, want in (("name", arm_name), ("cells_per_d_se", pin["cells_per_d_se"]), ("seed", pin["seed"]),
                          ("pack_sha256", pin["pack_sha256"]), ("label", pin["expected_label"]),
                          ("state_npz_sha256", pin["npz_sha256"])):
            if rec.get(key) != want:
                errs.append(f"receipt_field_mismatch:{key}")
    elif rp.is_file():
        errs.append("receipt_unreadable")
    if isinstance(t16, dict):
        for key, want in (("arm", arm_name), ("state", "load"), ("r_gb", 0.0), ("rc", 0), ("status", "OK"),
                          ("tau2_geom16", pin["expected_tau2_geom16"])):
            if t16.get(key) != want:
                errs.append(f"t16_field_mismatch:{key}")
        if "c1r_roll" not in t16:
            errs.append("t16_missing_c1r_roll")
    elif tp.is_file():
        errs.append("t16_unreadable")
    if npz_path is not None:
        npz_p = Path(npz_path)
        if not npz_p.is_file():
            errs.append("npz_missing")
        elif int(npz_p.stat().st_size) != int(pin["npz_bytes"]) or w1g.sha256_file(npz_p) != pin["npz_sha256"]:
            errs.append("npz_sha256_or_bytes_not_pinned")
    return errs


_BINDING_TOP_KEYS = ("status", "n_offsets", "n_converged", "n_percolating", "tau2_geom16", "tau2_single",
                     "window_box", "vox_nx", "vox_ny", "state", "r_gb")
_BINDING_OFFSET_KEYS = ("ox_dx", "oy_dx", "tau2_bulk_fv", "sigma_se_rel_fv", "phi_se_voxel", "se_percolating", "fv_converged")


def check_reuse_binding_w1h(sealed_t16: Any, recomputed_t16: Any, *, arm_name: str) -> dict[str, Any]:
    """The sealed Stage 1 t16 (no input fingerprint) must equal, field for field, a Wave 1H recompute whose
    provenance names the pinned 12c .npz.  Any difference -> TECH_ERROR (input identity not established)."""
    reasons: list[str] = []
    pin = WAVE1H_REUSE_12C.get(arm_name)
    if pin is None:
        reasons.append(f"not_a_reuse_arm:{arm_name!r}")
    if not isinstance(sealed_t16, dict):
        reasons.append("sealed_t16_invalid")
    if not isinstance(recomputed_t16, dict):
        reasons.append("recomputed_t16_missing_or_invalid")
    in_sha = None
    n_cmp = 0
    if not reasons:
        if recomputed_t16.get("w1h_test_only") is not False:
            reasons.append("recomputed_t16_not_a_registered_w1h_run(w1h_test_only!=false)")
        prov = recomputed_t16.get("w1h_provenance")
        in_sha = prov.get("input_npz", {}).get("sha256") if isinstance(prov, dict) and isinstance(prov.get("input_npz"), dict) else None
        if in_sha != pin["npz_sha256"]:
            reasons.append("recomputed_input_npz_not_pinned")
        if recomputed_t16.get("arm") != arm_name or sealed_t16.get("arm") != arm_name:
            reasons.append("arm_mismatch")
        for k in _BINDING_TOP_KEYS:
            n_cmp += 1
            if sealed_t16.get(k) != recomputed_t16.get(k):
                reasons.append(f"field_differs:{k}")
        so, ro = sealed_t16.get("offsets"), recomputed_t16.get("offsets")
        if not (isinstance(so, list) and isinstance(ro, list) and len(so) == 16 and len(ro) == 16):
            reasons.append("offsets_not_16")
        else:
            for i, (a, b) in enumerate(zip(so, ro)):
                for k in _BINDING_OFFSET_KEYS:
                    n_cmp += 1
                    if not (isinstance(a, dict) and isinstance(b, dict)) or a.get(k) != b.get(k):
                        reasons.append(f"offset_{i}_differs:{k}")
        sc, rc_ = sealed_t16.get("c1r_roll"), recomputed_t16.get("c1r_roll")
        n_cmp += 1
        if not (isinstance(sc, dict) and isinstance(rc_, dict) and sc.get("status") == rc_.get("status")):
            reasons.append("c1r_status_differs")
    return {
        "status": "OK" if not reasons else "TECH_ERROR",
        "arm": arm_name,
        "reasons": reasons,
        "n_fields_compared": n_cmp,
        "recomputed_input_npz_sha256": in_sha,
    }


def assemble_eval_input_w1h(receipt: Any, t16: Any) -> dict[str, Any]:
    """Receipt + attached t16 (+ origin parity), the same steps as the Wave 1G Stage 1 assembly, done inside the tool."""
    if not isinstance(receipt, dict) or not isinstance(t16, dict):
        raise ValueError("receipt and t16 must be JSON objects")
    if "tau2_geom16" in receipt:
        raise ValueError("receipt_already_has_tau2_geom16")
    rec = copy.deepcopy(receipt)
    t2 = copy.deepcopy(t16)
    offs = t2.get("offsets")
    if isinstance(offs, list) and offs and isinstance(offs[0], dict):
        t2["origin_parity"] = w1g.evaluate_origin_cpu_gpu_parity(offs[0], rec.get("voxel_load"))
    rec["tau2_geom16"] = t2
    return rec


def check_own_window_w1h(rec: Any, *, tag: str) -> list[str]:
    """Gate window rule: t16 window_box == the arm's own [z_floor_box, z_after_load_box] on the arm's own grid."""
    if not isinstance(rec, dict) or not isinstance(rec.get("tau2_geom16"), dict):
        return [f"{tag}:window_rule:missing_tau2_geom16"]
    tb = rec["tau2_geom16"]
    errs: list[str] = []
    wb = tb.get("window_box")
    zf, zt = rec.get("z_floor_box"), rec.get("z_after_load_box")
    if not (isinstance(wb, list) and len(wb) == 2 and all(w1g._is_finite_num(v) for v in wb)
            and w1g._is_finite_num(zf) and w1g._is_finite_num(zt)):
        errs.append(f"{tag}:window_rule:window_fields_missing")
    elif not (abs(float(wb[0]) - float(zf)) <= WAVE1H_WINDOW_ABS_TOL_BOX and abs(float(wb[1]) - float(zt)) <= WAVE1H_WINDOW_ABS_TOL_BOX):
        errs.append(f"{tag}:window_rule:window_box_not_own:{wb!r}!=[{zf!r},{zt!r}]")
    grid = rec.get("grid")
    if not (isinstance(grid, list) and len(grid) == 3 and tb.get("vox_nx") == grid[0] and tb.get("vox_ny") == grid[1]):
        errs.append(f"{tag}:window_rule:not_own_grid:vox=({tb.get('vox_nx')},{tb.get('vox_ny')}) grid={grid!r}")
    if tb.get("state") != "load":
        errs.append(f"{tag}:window_rule:state_not_load")
    if tb.get("r_gb") != 0.0:
        errs.append(f"{tag}:window_rule:r_gb_not_zero")
    return errs


# ---------------------------------------------------------------------------
# 5. Receipt validation for new 14c arms (Wave 1G checks, Wave 1H registry / label)
# ---------------------------------------------------------------------------

def validate_w1h_new_arm_receipt(
    receipt: Any,
    *,
    expected_arm_name: str | None = None,
    npz_z_after_load: float | None = None,
    npz_z_min_se_box: float | None = None,
    npz_z_min_am_box: float | None = None,
    npz_path: Path | None = None,
    npz_load_error: str | None = None,
    ram_preflight_error: str | None = None,
) -> list[str]:
    """Same checks as the frozen validate_w1g_arm_receipt, bound to the Wave 1H registry and label."""
    if not isinstance(receipt, dict):
        return ["invalid_receipt_type"]
    name = str(receipt.get("name", ""))
    if expected_arm_name is not None and name != expected_arm_name:
        return [f"arm_role_name_mismatch:{name!r}!={expected_arm_name!r}"]
    spec = WAVE1H_NEW_ARMS.get(name)
    if spec is None:
        return [f"unregistered_w1h_arm_name={name!r}"]
    errs: list[str] = []
    if ram_preflight_error:
        errs.append(f"npz_ram_preflight_refused:{ram_preflight_error}")
    if npz_load_error:
        errs.append(f"npz_load_error:{npz_load_error}")
    c = w1g.WAVE1G_COMMON_SPEC
    if receipt.get("label") != WAVE1H_LABEL:
        errs.append(f"label_mismatch:{receipt.get('label')!r}!={WAVE1H_LABEL!r}")
    for flag in ("physics_result", "stage3_go", "three_dimensional_go"):
        if receipt.get(flag) is not False:
            errs.append(f"{flag}_not_false")
    if receipt.get("dens_gen") != w1g.WAVE1G_DENS_GEN:
        errs.append("dens_gen_mismatch")
    if receipt.get("am_model") != c["am_model"]:
        errs.append(f"am_model_mismatch:{receipt.get('am_model')!r}")
    box = receipt.get("box_um")
    if not (isinstance(box, list) and len(box) == 3 and all(
        w1g._is_finite_num(box[i]) and math.isclose(float(box[i]), float(exp), abs_tol=1e-9)
        for i, exp in enumerate((c["lx_um"], c["ly_um"], c["lz_um"]))
    )):
        errs.append(f"box_um_mismatch:{box!r}")
    if receipt.get("n_am") != c["n_am_target"]:
        errs.append(f"n_am_mismatch:{receipt.get('n_am')!r}")
    if receipt.get("n_se") != c["n_se_expected"]:
        errs.append(f"n_se_mismatch:{receipt.get('n_se')!r}")
    if not (w1g._is_finite_num(receipt.get("target_gpa")) and math.isclose(float(receipt["target_gpa"]), c["target_gpa"], abs_tol=1e-9)):
        errs.append("target_gpa_mismatch")
    for key, want in (("damp_load_dev_zeta", c["damp_load_dev"]), ("damp_unload_zeta", c["damp_unload"])):
        if key in receipt and not (w1g._is_finite_num(receipt.get(key)) and math.isclose(float(receipt[key]), want, abs_tol=1e-12)):
            errs.append(f"{key}_mismatch")
    if receipt.get("cells_per_d_se") != spec["cells_per_d_se"]:
        errs.append(f"cells_mismatch:{receipt.get('cells_per_d_se')!r}!={spec['cells_per_d_se']}")
    if receipt.get("seed") != spec["seed"]:
        errs.append(f"seed_mismatch:{receipt.get('seed')!r}!={spec['seed']}")
    for key in ("mu_am_se", "platen_mach"):
        if not (w1g._is_finite_num(receipt.get(key)) and math.isclose(float(receipt[key]), spec[key], abs_tol=1e-12)):
            errs.append(f"{key}_mismatch:{receipt.get(key)!r}!={spec[key]}")
    sh = receipt.get("grid_origin_shift_dx")
    if not (isinstance(sh, list) and len(sh) == 3 and all(
        w1g._is_finite_num(sh[i]) and math.isclose(float(sh[i]), spec["grid_origin_shift_dx"][i], abs_tol=1e-9) for i in range(3)
    )):
        errs.append(f"grid_origin_shift_mismatch:{sh!r}")
    exp_pack = w1g.WAVE1G_SEED_PACK_SHA256.get(spec["seed"])
    if receipt.get("pack_sha256") != exp_pack:
        errs.append(f"pack_sha256_mismatch:{receipt.get('pack_sha256')!r}")
    vw = receipt.get("v_wall")
    if not w1g._is_finite_num(vw) or float(vw) <= 0.0:
        errs.append(f"invalid_v_wall:{vw!r}")
    else:
        vw_exp = w1g._expected_v_wall_for_spec(spec)
        rel_vw = abs(w1g._dec(vw) - w1g._dec(vw_exp)) / w1g._dec(vw_exp)
        if rel_vw > w1g.WAVE1G_THRESHOLDS["v_wall_rel_max"]:
            errs.append(f"v_wall_clock_mismatch:rel={float(rel_vw):.6f}>0.0001")
    npz_sha = receipt.get("state_npz_sha256")
    if not w1g._is_hex64(npz_sha):
        errs.append(f"invalid_state_npz_sha256:{npz_sha!r}")
    elif npz_path is not None and (not Path(npz_path).is_file() or w1g.sha256_file(Path(npz_path)) != npz_sha):
        errs.append("state_npz_sha256_file_mismatch")
    errs.extend(w1g.classify_w1g_arm_completion(name, receipt)["tech_reasons"])
    vl = receipt.get("voxel_load")
    if not isinstance(vl, dict):
        errs.append("missing_voxel_load")
    else:
        if vl.get("se_grain_ids_valid") is not True:
            errs.append("se_grain_ids_invalid")
        ds_val = vl.get("downsample_used")
        if not (w1g._is_nonneg_int(ds_val) and int(ds_val) == 1):
            errs.append("voxel_downsample_not_1")
        if vl.get("fv_converged") is not True:
            errs.append("load_fv_not_converged")
        if not isinstance(vl.get("se_percolating"), bool):
            errs.append("voxel_load_se_percolating_non_bool")
    for k, want in w1g.WAVE1G_PINNED_SERVO.items():
        got = receipt.get(k)
        if isinstance(want, float):
            if not w1g._is_finite_num(got) or not math.isclose(float(got), want, rel_tol=0.0, abs_tol=1e-12):
                errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
        elif got != want:
            errs.append(f"pin_mismatch:{k}={got!r}!={want!r}")
    shift = spec["grid_origin_shift_dx"]
    k_exp = int(spec["cells_per_d_se"]) // 2 + int(shift[2])
    if receipt.get("floor_plane_k") != k_exp:
        errs.append(f"floor_plane_k_mismatch:{receipt.get('floor_plane_k')}!={k_exp}")
    if not (w1g._is_finite_num(receipt.get("floor_plane_box")) and w1g._is_finite_num(receipt.get("z_floor_box"))
            and math.isclose(float(receipt["floor_plane_box"]), float(receipt["z_floor_box"]), abs_tol=1e-9)):
        errs.append("floor_plane_box_vs_z_floor_box_mismatch")
    w_ext = receipt.get("w_ext_load")
    if not w1g._is_finite_num(w_ext) or float(w_ext) <= 0.0:
        errs.append(f"invalid_w_ext_load={w_ext!r}")
    hsv = receipt.get("hold_servo_max_abs_v_over_vslow")
    if hsv is not None and not w1g._is_finite_num(hsv):
        errs.append(f"nonfinite_hold_servo_max_abs_v_over_vslow={hsv!r}")
    errs.extend(w1g.check_two_stage_servo_heights_w1g(
        receipt, npz_z_after_load=npz_z_after_load, npz_z_min_se_box=npz_z_min_se_box, npz_z_min_am_box=npz_z_min_am_box,
    ))
    return errs


# ---------------------------------------------------------------------------
# 6. EVAL_W1H_REFINE_12C_14C (Wave 1G Stage 1 gate logic and thresholds; own-window rule enforced)
# ---------------------------------------------------------------------------

def _window_of(rec: Any) -> dict[str, Any] | None:
    try:
        tb = rec["tau2_geom16"]
        return window_record_w1h(tb["window_box"][0], tb["window_box"][1], nx=int(tb["vox_nx"]), lx_um=float(rec["box_um"][0]))
    except Exception:
        return None


def _eval_pair_w1h(
    a12: Any,
    a14: Any,
    *,
    seed_tag: str,
    name_12c: str,
    name_14c: str,
    reuse_input_errors: list[str] | None,
    binding: Any,
    npz_12c: Path | None,
    npz_14c: Path | None,
    ram_preflight_override: dict[str, Any] | None,
) -> dict[str, Any]:
    tech: list[str] = []
    mech: list[str] = []
    trans: list[str] = []
    if not (isinstance(a12, dict) and isinstance(a14, dict)):
        return {"seed_tag": seed_tag, "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR",
                "tech_reasons": [f"{seed_tag}:invalid_receipt_type"], "mech_reasons": [], "transport_reasons": [],
                "d_phi_deformed_j_load": None, "d_f_am_top_hold_end": None, "rel_tau2_geom16": None,
                "pair_pressure_parity": {}, "qc": {}, "window": {}}
    kw12 = w1g._npz_floor_check_kwargs_w1g(npz_12c, cells_per_d_se=12, ram_preflight_override=ram_preflight_override) if npz_12c else {}
    kw14 = w1g._npz_floor_check_kwargs_w1g(npz_14c, cells_per_d_se=14, ram_preflight_override=ram_preflight_override) if npz_14c else {}
    tech += [f"{seed_tag}_12c:{e}" for e in w1g.validate_w1g_arm_receipt(a12, expected_arm_name=name_12c, **kw12)]
    tech += [f"{seed_tag}_14c:{e}" for e in validate_w1h_new_arm_receipt(a14, expected_arm_name=name_14c, **kw14)]
    pin = WAVE1H_REUSE_12C.get(name_12c)
    if pin is None:
        tech.append(f"{seed_tag}_12c:not_a_reuse_arm")
    elif a12.get("state_npz_sha256") != pin["npz_sha256"]:
        tech.append(f"{seed_tag}_12c:state_npz_sha256_not_reuse_pin")
    if reuse_input_errors is None:
        tech.append(f"{seed_tag}_12c:reuse_input_pins_not_checked")
    else:
        tech += [f"{seed_tag}_12c:reuse_input:{e}" for e in reuse_input_errors]
    b_status = binding.get("status") if isinstance(binding, dict) else None
    if b_status != "OK":
        tech.append(f"{seed_tag}_12c:reuse_binding_{b_status or 'missing'}")
    tech += check_own_window_w1h(a12, tag=f"{seed_tag}_12c")
    tech += check_own_window_w1h(a14, tag=f"{seed_tag}_14c")
    tb12_raw = a12.get("tau2_geom16")
    if isinstance(tb12_raw, dict) and tb12_raw.get("w1h_test_only") is True:
        tech.append(f"{seed_tag}_12c:t16_test_only")
    tb14_raw = a14.get("tau2_geom16")
    if not (isinstance(tb14_raw, dict) and tb14_raw.get("w1h_test_only") is False):
        tech.append(f"{seed_tag}_14c:t16_not_a_registered_w1h_run(w1h_test_only!=false)")
    tb14 = a14.get("tau2_geom16")
    prov = tb14.get("w1h_provenance") if isinstance(tb14, dict) else None
    in_sha = prov.get("input_npz", {}).get("sha256") if isinstance(prov, dict) and isinstance(prov.get("input_npz"), dict) else None
    if in_sha is None:
        tech.append(f"{seed_tag}_14c:missing_w1h_provenance_input_npz")
    elif in_sha != a14.get("state_npz_sha256"):
        tech.append(f"{seed_tag}_14c:t16_input_npz_not_receipt_state")
    if a12.get("pack_sha256") != a14.get("pack_sha256"):
        tech.append(f"{seed_tag}:pack_sha256_mismatch")

    m12, qc12 = w1g._check_arm_mechanical(a12)
    m14, qc14 = w1g._check_arm_mechanical(a14)
    mech += [f"{seed_tag}_12c:{x}" for x in m12] + [f"{seed_tag}_14c:{x}" for x in m14]
    pf, ppar = w1g._pair_pressure_parity(a12, a14, prefix=f"{seed_tag}:")
    mech += pf
    pk, fk = w1g.WAVE1G_GATE_KEYS["phi_primary"], w1g.WAVE1G_GATE_KEYS["f_am_primary"]
    d_phi = d_fam = None
    if w1g._is_finite_num(a12.get(pk)) and w1g._is_finite_num(a14.get(pk)):
        d = abs(w1g._dec(a12[pk]) - w1g._dec(a14[pk]))
        d_phi = float(d)
        if not (d < w1g.WAVE1G_THRESHOLDS["ref_d_phi"]):
            mech.append(f"{seed_tag}:d_phi={d_phi:.6f}>=0.01")
    else:
        tech.append(f"{seed_tag}:missing_{pk}")
    if w1g._is_finite_num(a12.get(fk)) and w1g._is_finite_num(a14.get(fk)):
        d = abs(w1g._dec(a12[fk]) - w1g._dec(a14[fk]))
        d_fam = float(d)
        if not (d < w1g.WAVE1G_THRESHOLDS["ref_d_f_am"]):
            mech.append(f"{seed_tag}:d_f_am={d_fam:.6f}>=0.05")
    else:
        tech.append(f"{seed_tag}:missing_{fk}")
    t_tech, t_hold, rel_t2 = w1g._tau2_pair_rel_w1g(
        a12, a14, name_a=name_12c, name_b=name_14c, tol=w1g.WAVE1G_THRESHOLDS["ref_rel_tau2"], prefix=f"{seed_tag}:"
    )
    tech += t_tech
    trans += t_hold
    mech_v = "TECH_ERROR" if tech else ("GO" if not mech else "SCIENTIFIC_HOLD")
    trans_v = "TECH_ERROR" if tech else ("GO" if not trans else "SCIENTIFIC_HOLD")
    tb12 = a12.get("tau2_geom16") if isinstance(a12.get("tau2_geom16"), dict) else {}
    return {
        "seed_tag": seed_tag,
        "arm_12c": name_12c,
        "arm_14c": name_14c,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "tech_reasons": tech,
        "mech_reasons": mech,
        "transport_reasons": trans,
        "d_phi_deformed_j_load": d_phi,
        "d_f_am_top_hold_end": d_fam,
        "rel_tau2_geom16": rel_t2,
        "tau2_geom16_12c": tb12.get("tau2_geom16"),
        "tau2_geom16_14c": tb14.get("tau2_geom16") if isinstance(tb14, dict) else None,
        "pair_pressure_parity": ppar,
        "reuse_binding_status": b_status,
        "qc": {"arm_12c": qc12, "arm_14c": qc14},
        "window": {"rule": WAVE1H_WINDOW_RULE, "arm_12c": _window_of(a12), "arm_14c": _window_of(a14)},
    }


def evaluate_w1h_refine_12c_14c(
    r101: Any,
    h1: Any,
    r202: Any,
    h2: Any,
    *,
    reuse_binding: dict[str, Any] | None,
    reuse_inputs: dict[str, list[str]] | None = None,
    npz_r101: Path | None = None,
    npz_h1: Path | None = None,
    npz_r202: Path | None = None,
    npz_h2: Path | None = None,
    ram_preflight_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """EVAL_W1H_REFINE_12C_14C: per seed 12c (reused G1/G3) vs 14c (H1/H2); strict AND over both seeds.

    Thresholds = Wave 1G Stage 1 (rel tau2_geom16 < 0.10, |dPhi| < 0.01, |df_AM| < 0.05, pair pressure < 0.10,
    target pressure < 0.15, KE/W_ext < 0.01); TECH_ERROR > SCIENTIFIC_HOLD > GO; no averaging across seeds.
    """
    rb = reuse_binding if isinstance(reuse_binding, dict) else {}
    ri = reuse_inputs if isinstance(reuse_inputs, dict) else {}
    seeds: dict[str, Any] = {}
    tech_all: list[str] = []
    if reuse_binding is None:
        tech_all.append("reuse_binding_missing")
    if reuse_inputs is None:
        tech_all.append("reuse_inputs_missing")
    for (seed_tag, n12, n14), a12, a14, p12, p14 in zip(WAVE1H_SEED_PAIRS, (r101, r202), (h1, h2), (npz_r101, npz_r202), (npz_h1, npz_h2)):
        seeds[seed_tag] = _eval_pair_w1h(
            a12, a14, seed_tag=seed_tag, name_12c=n12, name_14c=n14,
            reuse_input_errors=ri.get(n12) if reuse_inputs is not None else None,
            binding=rb.get(n12), npz_12c=p12, npz_14c=p14, ram_preflight_override=ram_preflight_override,
        )
        tech_all += seeds[seed_tag]["tech_reasons"]
    if isinstance(r101, dict) and isinstance(r202, dict) and r101.get("pack_sha256") == r202.get("pack_sha256"):
        tech_all.append("seeds_pack_sha256_not_distinct")
    if tech_all:
        mech_v = trans_v = "TECH_ERROR"
    else:
        mech_v = w1g._combine_verdicts([seeds[s]["mechanical_verdict"] for s in seeds])
        trans_v = w1g._combine_verdicts([seeds[s]["transport_verdict"] for s in seeds])
    both_go = bool(mech_v == "GO" and trans_v == "GO")
    arms = {"r101": r101, "h1": h1, "r202": r202, "h2": h2}
    return {
        "gate": "EVAL_W1H_REFINE_12C_14C",
        **_flags(),
        "auto_rerun_on_recontact": False,
        "auto_extend_16c": False,
        "window_rule": WAVE1H_WINDOW_RULE,
        "mechanical_verdict": mech_v,
        "transport_verdict": trans_v,
        "both_go": both_go,
        "next_step": ("separate_12c_qualification_registration_first_author" if both_go
                      else "stop_report_to_first_author"),
        "tech_reasons": tech_all,
        "mech_reasons": [m for s in seeds for m in seeds[s]["mech_reasons"]],
        "transport_reasons": [t for s in seeds for t in seeds[s]["transport_reasons"]],
        "seeds": seeds,
        "reuse_binding": rb,
        "reuse_inputs": ri,
        "unload_fv_status": {k: w1g.classify_unload_fv_status(v.get("voxel_unload") if isinstance(v, dict) else None) for k, v in arms.items()},
        "completion_class": {k: w1g.classify_w1g_arm_completion(k, v)["completion_class"] for k, v in arms.items()},
        "plan_sha256": wave1h_plan_sha256(),
    }


# ---------------------------------------------------------------------------
# 7. CLI
# ---------------------------------------------------------------------------

def _write_and_print(out: Path | None, obj: dict[str, Any]) -> None:
    if out is not None:
        w1g.write_json_atomic(Path(out), obj)
    print(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False))


def _cli_eval(a: argparse.Namespace) -> int:
    try:
        reuse_inputs: dict[str, list[str]] = {}
        binding: dict[str, Any] = {}
        recs: dict[str, Any] = {}
        for seed_tag, n12, n14 in WAVE1H_SEED_PAIRS:
            s = seed_tag[1:]
            rec12_p, t16_12_p = getattr(a, f"r{s}_receipt"), getattr(a, f"r{s}_t16")
            npz12_p, recomp_p = getattr(a, f"r{s}_npz"), getattr(a, f"r{s}_recomputed_t16")
            reuse_inputs[n12] = verify_reuse_12c_inputs(n12, receipt_path=rec12_p, t16_path=t16_12_p, npz_path=npz12_p)
            t16_12 = w1g._safe_load_json(t16_12_p)
            binding[n12] = check_reuse_binding_w1h(t16_12, w1g._safe_load_json(recomp_p), arm_name=n12)
            rec12 = w1g._safe_load_json(rec12_p)
            recs[n12] = assemble_eval_input_w1h(rec12, t16_12) if isinstance(rec12, dict) and isinstance(t16_12, dict) else None
            h = "h1" if s == "101" else "h2"
            rec14 = w1g._safe_load_json(getattr(a, f"{h}_receipt"))
            t16_14 = w1g._safe_load_json(getattr(a, f"{h}_t16"))
            recs[n14] = assemble_eval_input_w1h(rec14, t16_14) if isinstance(rec14, dict) and isinstance(t16_14, dict) else None
        n = {tag: (n12, n14) for tag, n12, n14 in WAVE1H_SEED_PAIRS}
        res = evaluate_w1h_refine_12c_14c(
            recs[n["s101"][0]], recs[n["s101"][1]], recs[n["s202"][0]], recs[n["s202"][1]],
            reuse_binding=binding, reuse_inputs=reuse_inputs,
            npz_r101=a.r101_npz, npz_h1=a.h1_npz, npz_r202=a.r202_npz, npz_h2=a.h2_npz,
        )
        _write_and_print(a.out, res)
        return 0 if res["mechanical_verdict"] != "TECH_ERROR" and res["transport_verdict"] != "TECH_ERROR" else 2
    except Exception as exc:
        err = {"gate": "EVAL_W1H_REFINE_12C_14C", **_flags(), "mechanical_verdict": "TECH_ERROR",
               "transport_verdict": "TECH_ERROR", "both_go": False,
               "tech_reasons": [f"unhandled_eval_exception:{type(exc).__name__}:{exc}"], "mech_reasons": [], "transport_reasons": []}
        _write_and_print(a.out, err)
        return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 3D Wave 1H (12c <-> 14c) tool — draft v0.1")
    ap.add_argument("--check-w1h", action="store_true", help="registry + producer / frozen Wave 1G pins self-check")
    sub = ap.add_subparsers(dest="cmd")

    p_args = sub.add_parser("PRINT_ARM_ARGS", help="print the exact producer RUN_3WAY argv (JSON list) for a 14c arm")
    p_args.add_argument("--arm", required=True, choices=sorted(WAVE1H_NEW_ARMS))
    p_args.add_argument("--out-dir", required=True)

    p_ram = sub.add_parser("PREFLIGHT_RAM", help="fail-closed CPU RAM gate (12c_compacted 32 GiB / 14c_compacted 56 GiB)")
    p_ram.add_argument("--workload", required=True, choices=sorted(WAVE1H_RAM_MIN_GIB))

    p_vram = sub.add_parser("PREFLIGHT_VRAM", help="assigned-device + producer row-0 cap VRAM gate for 14c")
    p_vram.add_argument("--cells", type=int, required=True, choices=sorted(WAVE1H_VRAM_MIN_MIB))
    p_vram.add_argument("--device-id", required=True)
    p_vram.add_argument("--nvidia-smi-csv", default=None)
    p_vram.add_argument("--gpu-mem-gb", type=float, default=18.0)

    p_t16 = sub.add_parser("RUN_TAU2_16", help="fingerprinted own-window 16-offset tau2_geom16 + full-f64 C1R (load state)")
    p_t16.add_argument("--npz", type=Path, required=True)
    p_t16.add_argument("--arm", required=True, choices=sorted(list(WAVE1H_NEW_ARMS) + list(WAVE1H_REUSE_12C)))
    p_t16.add_argument("--expect-npz-sha256", default=None)
    p_t16.add_argument("--out", type=Path, required=True)

    p_ru = sub.add_parser("VERIFY_REUSE", help="12c reuse file pins (receipt raw or repo-masked, sealed t16, .npz)")
    p_ru.add_argument("--arm", required=True, choices=sorted(WAVE1H_REUSE_12C))
    p_ru.add_argument("--receipt", type=Path, required=True)
    p_ru.add_argument("--t16", type=Path, required=True)
    p_ru.add_argument("--npz", type=Path, default=None)
    p_ru.add_argument("--out", type=Path, default=None)

    p_ev = sub.add_parser("EVAL_W1H", help="EVAL_W1H_REFINE_12C_14C (two seeds, strict AND)")
    for s in ("101", "202"):
        p_ev.add_argument(f"--r{s}-receipt", type=Path, required=True)
        p_ev.add_argument(f"--r{s}-t16", type=Path, required=True)
        p_ev.add_argument(f"--r{s}-npz", type=Path, required=True)
        p_ev.add_argument(f"--r{s}-recomputed-t16", type=Path, required=True)
    for h in ("h1", "h2"):
        p_ev.add_argument(f"--{h}-receipt", type=Path, required=True)
        p_ev.add_argument(f"--{h}-t16", type=Path, required=True)
        p_ev.add_argument(f"--{h}-npz", type=Path, required=True)
    p_ev.add_argument("--out", type=Path, required=True)

    p_hyg = sub.add_parser("HYGIENE_CHECK", help="frozen Wave 1G tree / tarball hygiene scanner")
    p_hyg.add_argument("--root", type=Path, default=None)
    p_hyg.add_argument("--tgz", type=Path, default=None)

    a = ap.parse_args(argv)
    if a.check_w1h:
        chk = run_self_check_w1h()
        print(json.dumps(chk, indent=2, ensure_ascii=False))
        return 0 if chk["status"] == "CHECK_W1H_OK" else 2
    if a.cmd == "PRINT_ARM_ARGS":
        try:
            print(json.dumps(build_arm_cli_args_w1h(a.arm, out_dir=Path(a.out_dir))))
        except (KeyError, ValueError) as exc:
            print(json.dumps({"rc": 2, "status": "REFUSED", "reason": str(exc)}))
            return 2
        return 0
    if a.cmd == "PREFLIGHT_RAM":
        res = evaluate_cpu_ram_preflight_w1h(a.workload, **w1g.probe_live_ram_budget())
        _write_and_print(None, res)
        return int(res["rc"])
    if a.cmd == "PREFLIGHT_VRAM":
        if a.nvidia_smi_csv is not None:
            csv_text = a.nvidia_smi_csv
        else:
            import subprocess  # noqa: PLC0415
            try:
                csv_text = subprocess.check_output(
                    ["nvidia-smi", "--query-gpu=index,uuid,memory.total,memory.free", "--format=csv,noheader,nounits"],
                    text=True, timeout=20,
                )
            except Exception as exc:
                _write_and_print(None, {"ok": False, "rc": 2, "status": "REFUSED_INSUFFICIENT_VRAM", "reason": f"nvidia_smi_failed:{type(exc).__name__}"})
                return 2
        rows = w1g.parse_nvidia_smi_csv(csv_text)
        res = evaluate_assigned_gpu_vram_preflight_w1h(a.cells, assigned_device_id=a.device_id, nvidia_smi_rows=rows, gpu_mem_gb=a.gpu_mem_gb)
        _write_and_print(None, res)
        return int(res["rc"])
    if a.cmd == "RUN_TAU2_16":
        res = run_tau2_geom16_from_npz_w1h(a.npz, arm_name=a.arm, run_c1r=True, expect_npz_sha256=a.expect_npz_sha256)
        if res.get("rc", 2) == 0:
            w1g.write_json_atomic(a.out, res)
        else:
            w1g.write_json_atomic(a.out.with_name(a.out.name + ".refused.json"), res)
        print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))
        return int(res.get("rc", 2))
    if a.cmd == "VERIFY_REUSE":
        errs = verify_reuse_12c_inputs(a.arm, receipt_path=a.receipt, t16_path=a.t16, npz_path=a.npz)
        res = {"arm": a.arm, "status": "OK" if not errs else "TECH_ERROR", "errors": errs, **_flags()}
        _write_and_print(a.out, res)
        return 0 if not errs else 2
    if a.cmd == "EVAL_W1H":
        return _cli_eval(a)
    if a.cmd == "HYGIENE_CHECK":
        res = w1g.scan_archive_and_tree_hygiene(a.root, tgz_path=a.tgz)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res["rc"])
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
