#!/usr/bin/env python3
"""Suyoung 3D Wave 1H tooling (v0.2): Model 3 12c <-> 14c refinement on two seeds (s101, s202).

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

v0.2 (after launch, before any 14c result; two-window rebuttal W1H-PREREG-1215, registration section 8):
thresholds, the tau2_geom16 definition, the verdict table and the priority TECH_ERROR > SCIENTIFIC_HOLD > GO are
unchanged.  Added technical gates (all TECH_ERROR):
  - stored-precision row consistency (tau2 4 dp must be reachable from phi 5 dp / sigma 6 dp; Codex H-P101)
  - strict JSON entry (duplicate keys at any depth, non-finite values) and required gate fields present, numeric and
    finite before any physics comparison (Codex H-P102)
  - registered constants + every grid-invariant common field equal between the 12c and 14c receipts; registered
    lateral grids (12c 240 x 240, 14c 280 x 280) on the receipt, voxel_load, t16 and state file independently; the
    state file's full-precision layer count = t16 layer count = voxel_load layer count (Codex H-P103, agy P1-01)
  - identity: four distinct state fingerprints, state-file name / seed / packing / integer grid members, the 14c t16
    and the 12c recompute bound to arm / rc 0 / unchanged input hash and size / the adopted tool set; one adopted
    manifest (2 tools + 3 producer files + 2 sealed t16 pins); producer and Wave 1G pins re-checked by EVAL and
    RUN_TAU2_16; 14c RUN_TAU2_16 needs the expected state hash (Codex H-P104, agy P1-02)
  - C1R binding compares the registered status class (EXACT / WITHIN_TOL both pass), not the status string (agy P2-02)
  - reason codes only in outputs, input deletion / tool change during RUN_TAU2_16 caught, partial-check labels,
    hygiene of .out bodies and raw GPU UUIDs (Codex H-P201 / H-P203, agy P2-03 / P2-05)
"""
from __future__ import annotations

import argparse
import copy
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path, PurePosixPath
import platform
import re
import sys
import tarfile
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
WAVE1H_TOOL_VERSION = "v0.2"
WAVE1H_PLAN_SCHEMA = "suyoung3d_wave1h_plan_v0_2"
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

# --- v0.2 registries (fixed before any 14c result; technical gates only) ---------------------------------------

#: Registered lateral grids: nx = ny = lx * cells_per_d_se (20 um RVE).  Checked on the receipt, voxel_load, t16 and
#: state file independently (agy W1HPR-P1-01, Codex H-P103).
WAVE1H_REGISTERED_GRID_XY: dict[int, tuple[int, int]] = {12: (240, 240), 14: (280, 280)}

_C = w1g.WAVE1G_COMMON_SPEC
#: Registered constants every arm receipt must carry with exactly these values (Wave 1G common spec + arch).
WAVE1H_REGISTERED_CONSTANTS: dict[str, Any] = {
    "mu_se_se": float(_C["mu_se_se"]),
    "mu_am_am": float(_C["mu_am_am"]),
    "damp_load_dev_zeta": float(_C["damp_load_dev"]),
    "damp_unload_zeta": float(_C["damp_unload"]),
    "d_am_um": float(_C["d_am_um"]),
    "d_se_um": float(_C["d_se_um"]),
    "e_se_gpa": float(_C["e_se_gpa"]),
    "nu_se": float(_C["nu_se"]),
    "e_am_gpa": float(_C["e_am_gpa"]),
    "nu_am": float(_C["nu_am"]),
    "k_am": int(_C["k_am"]),
    "k_se": int(_C["k_se"]),
    "n_fields": int(_C["n_fields"]),
    "arch": "cuda",
}

#: Grid-invariant receipt fields that must be present and equal in the paired 12c and 14c receipts (Codex H-P103,
#: agy P2-04).  Taken from the fields that are identical in the real Wave 1G Stage 1 10c s202 / 12c s202 receipts
#: (same locked producer, same packing) and are inputs or grid-independent derived values (v_wall and dt_clock_ref
#: use the clock reference cells 6, so they are bit-identical for 10c / 12c / 14c).
WAVE1H_PAIR_COMMON_KEYS: tuple[str, ...] = (
    "am_model", "dens_gen", "arch", "box_um", "d_am_um", "d_se_um", "n_am", "n_se", "am_wt_actual",
    "seed", "pack_sha256", "grid_origin_shift_dx", "target_gpa",
    "mu_se_se", "mu_am_se", "mu_am_am", "damp_load_dev_zeta", "damp_unload_zeta",
    "e_se_gpa", "nu_se", "sigma_y_se_gpa", "e_am_gpa", "nu_am", "beta_pos", "hertz_e_rest",
    "k_am", "k_se", "n_fields", "rho_am_rel", "platen_mach", "v_wall", "dt_clock_ref",
    "dens_g_cm3", "dens_carried_from_gen1", "se_vol_frac_target", "se_vol_frac_realized",
    "bc_fix_generation", "floor_bc", "lid_bc", "lid_control", "lid_slow_trigger_frac", "lid_slow_factor",
    "lid_servo_kp",
)

#: Gate inputs that must exist, be numeric (not bool / str) and finite before any physics comparison (registration
#: section 3-1 table: missing / non-finite required field = TECH_ERROR; Codex H-P102).
WAVE1H_REQUIRED_GATE_FIELDS: tuple[str, ...] = (
    "target_gpa",
    "p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa",
    "ke_am_over_wext_target", "ke_se_over_wext_target",
    "phi_deformed_j_load", "f_am_top_hold_end",
    "w_ext_load",
)

#: Registered C1R pass class (registration section 3-1: both converged and percolating, rel and |dphi| <= 1e-6).
WAVE1H_C1R_PASS_STATUSES: tuple[str, ...] = ("EXACT_FULL_F64", "WITHIN_TOL_FULL_F64")

#: The adopted manifest names exactly these code files (2 tools + 3 locked producer files) plus the 2 sealed 12c t16.
WAVE1H_MANIFEST_CODE_FILES: tuple[str, ...] = (
    "suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py",
    "suyoung_3d_wave1g.py", "suyoung_3d_wave1h.py",
)

#: Producer storage precision (compute_voxel_metrics_and_tau2): tau2 round 4, phi round 5, sigma round 6 -> half units.
_STORAGE_HALF_UNIT: dict[str, Fraction] = {
    "phi_se_voxel": Fraction(5, 10 ** 6),
    "sigma_se_rel_fv": Fraction(5, 10 ** 7),
    "tau2_bulk_fv": Fraction(5, 10 ** 5),
}
#: tau2 = round(fl(phi / sigma), 4): the float division adds at most 2^-53 relative; 1e-12 relative covers it.
_STORAGE_DIV_SLACK = Fraction(1, 10 ** 12)

#: Unmasked GPU / MIG UUIDs (8 hex, then at least one -hhhh group).  '--gpu-mem' or 'uuid_sha12:...' do not match.
_RAW_GPU_UUID_RE = re.compile(r"(?<![0-9A-Za-z])(?:GPU|MIG)-[0-9A-Fa-f]{8}(?:-[0-9A-Fa-f]{4})+", re.IGNORECASE)
_W1H_EXTRA_TEXT_EXTS = frozenset({".out", ".err"})
_EXC_TYPE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception|Warning|Exit|Interrupt))\b")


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
# 0. v0.2 helpers: strict JSON entry, tool fingerprints, adopted manifest, reason codes, state-file identity
# ---------------------------------------------------------------------------

def _is_int_value(val: Any) -> bool:
    return (not isinstance(val, bool)) and isinstance(val, (int, np.integer))


def _reason_code(text: Any) -> str:
    """Exception / reader messages reduced to a code (an OS error message carries the input path)."""
    s = str(text)
    m = _EXC_TYPE_RE.match(s)
    if m:
        return m.group(1)
    if "/" in s or "\\" in s:
        return s.split(":", 1)[0]
    return s


class _DuplicateJsonKey(ValueError):
    pass


class _NonFiniteJson(ValueError):
    pass


def _json_pairs_no_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise _DuplicateJsonKey("json_duplicate_key")
        out[k] = v
    return out


def _json_finite_float(token: str) -> float:
    v = float(token)
    if not math.isfinite(v):
        raise _NonFiniteJson("json_nonfinite_value")
    return v


def _json_reject_constant(token: str) -> Any:
    raise _NonFiniteJson("json_nonfinite_value")


def load_json_strict_w1h(path: Path) -> tuple[Any, str | None]:
    """Strict JSON entry (Codex H-P102): duplicate keys at any depth, NaN / Infinity, undecodable text -> a code.

    Returns (object, None) or (None, code).  The frozen Wave 1G loader keeps the last duplicate silently, so the order
    of two equal keys could pick the verdict; every Wave 1H input goes through this loader instead."""
    p = Path(path)
    try:
        if not p.is_file():
            return None, "file_missing"
        raw = p.read_bytes()
    except OSError:
        return None, "file_unreadable"
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, "json_not_utf8"
    try:
        obj = json.loads(text, object_pairs_hook=_json_pairs_no_duplicates,
                         parse_float=_json_finite_float, parse_constant=_json_reject_constant)
    except _DuplicateJsonKey:
        return None, "json_duplicate_key"
    except _NonFiniteJson:
        return None, "json_nonfinite_value"
    except RecursionError:
        return None, "json_too_deep"
    except ValueError:
        return None, "json_decode_error"
    return obj, None


def _sha_or_empty(path: Path) -> str:
    try:
        return w1g.sha256_file(Path(path))
    except OSError:
        return ""


def live_tool_fingerprints_w1h() -> dict[str, Any]:
    """sha256 of the code actually in use: this file, the imported Wave 1G tool, the producer files beside it."""
    return {
        "wave1h_tool_sha256": _sha_or_empty(Path(__file__).resolve()),
        "wave1g_tool_sha256": _sha_or_empty(Path(w1g.__file__).resolve()),
        "producer_sha256": {fn: _sha_or_empty(_THIS_DIR / fn) for fn in WAVE1H_PRODUCER_SHA256},
    }


_MANIFEST_LINE_RE = re.compile(r"^([0-9a-f]{64}) [ *](\S.*)$")


def _expected_t16_pins() -> dict[str, str]:
    return {PurePosixPath(pin["sealed_t16_relpath"]).name: str(pin["t16_sha256"]) for pin in WAVE1H_REUSE_12C.values()}


def verify_manifest_w1h(manifest_path: Path) -> tuple[dict[str, Any], list[str]]:
    """The single adopted manifest (sha256sum format): exactly the 5 code files + the 2 sealed 12c t16 inputs.

    Code lines must equal the live files (so the running tool IS the adopted one) and the t16 lines the pins.
    Returns (adopted tool fingerprints, errors); with errors the live fingerprints are returned (callers refuse)."""
    live = live_tool_fingerprints_w1h()
    live_by_name = {
        "suyoung_3d_wave1h.py": live["wave1h_tool_sha256"],
        "suyoung_3d_wave1g.py": live["wave1g_tool_sha256"],
        **{fn: live["producer_sha256"].get(fn, "") for fn in WAVE1H_PRODUCER_SHA256},
    }
    errs: list[str] = []
    try:
        text = Path(manifest_path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return live, ["manifest_unreadable"]
    entries: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        m = _MANIFEST_LINE_RE.match(line)
        if not m:
            errs.append("manifest_malformed_line")
            continue
        base = PurePosixPath(m.group(2).strip()).name
        if base in entries:
            errs.append(f"manifest_duplicate:{base}")
            continue
        entries[base] = m.group(1)
    t16_pins = _expected_t16_pins()
    for base in entries:
        if base not in WAVE1H_MANIFEST_CODE_FILES and base not in t16_pins:
            errs.append(f"manifest_unexpected_entry:{base}")
    for fn in WAVE1H_MANIFEST_CODE_FILES:
        if fn not in entries:
            errs.append(f"manifest_missing:{fn}")
        elif entries[fn] != live_by_name.get(fn):
            errs.append(f"manifest_tool_mismatch:{fn}")
    for fn, want in t16_pins.items():
        if fn not in entries:
            errs.append(f"manifest_missing:{fn}")
        elif entries[fn] != want:
            errs.append(f"manifest_t16_pin_mismatch:{fn}")
    if errs:
        return live, errs
    adopted = {
        "wave1h_tool_sha256": entries["suyoung_3d_wave1h.py"],
        "wave1g_tool_sha256": entries["suyoung_3d_wave1g.py"],
        "producer_sha256": {fn: entries[fn] for fn in WAVE1H_PRODUCER_SHA256},
    }
    return adopted, []


_NPZ_GEOMETRY_MEMBERS: tuple[str, ...] = ("nx", "ny", "lx_um", "ly_um", "z_floor_box", "z_after_load")
_NPZ_IDENTITY_MEMBERS: tuple[tuple[str, str], ...] = (
    ("arm_name", "str"), ("pack_sha256", "str"), ("am_model", "str"),
    ("seed", "int"), ("cells_per_d_se", "int"), ("mu_am_se", "float"), ("platen_mach", "float"),
)
#: members a NEW 14c state file must carry (the locked producer writes them in RUN_3WAY); 12c files are sha-pinned
_NPZ_IDENTITY_REQUIRED_NEW: tuple[str, ...] = ("arm_name", "seed", "pack_sha256", "cells_per_d_se")


def read_npz_identity_w1h(npz_path: Path) -> tuple[dict[str, Any] | None, list[str]]:
    """Small metadata members of a state .npz (no particle arrays): integer grid, box, window, identity members."""
    p = Path(npz_path)
    try:
        if not p.is_file():
            return None, ["npz_missing"]
    except OSError:
        return None, ["npz_unreadable"]
    meta: dict[str, Any] = {}
    errs: list[str] = []
    try:
        with np.load(p, allow_pickle=False) as z:
            files = set(z.files)
            missing = [k for k in _NPZ_GEOMETRY_MEMBERS if k not in files]
            if missing:
                return None, [f"npz_field_missing:{k}" for k in missing]
            for key in ("nx", "ny"):
                arr = np.asarray(z[key])
                if arr.size != 1 or arr.dtype.kind not in "iu" or int(arr.ravel()[0]) <= 0:
                    errs.append(f"npz_grid_not_integer:{key}")
                else:
                    meta[key] = int(arr.ravel()[0])
            for key in ("lx_um", "ly_um", "z_floor_box", "z_after_load"):
                arr = np.asarray(z[key])
                if arr.size < 1 or arr.dtype.kind not in "iuf" or not math.isfinite(float(arr.ravel()[0])):
                    errs.append(f"npz_field_invalid:{key}")
                else:
                    meta[key] = float(arr.ravel()[0])
            for key, kind in _NPZ_IDENTITY_MEMBERS:
                meta[key] = None
                if key not in files:
                    continue
                arr = np.asarray(z[key])
                ok_kind = {"str": "U", "int": "iu", "float": "f"}[kind]
                if arr.size != 1 or arr.dtype.kind not in ok_kind:
                    errs.append(f"npz_field_invalid:{key}")
                    continue
                val = arr.ravel()[0]
                meta[key] = str(val) if kind == "str" else (int(val) if kind == "int" else float(val))
    except Exception as exc:  # corrupt archive / member
        return None, [f"npz_unreadable:{type(exc).__name__}"]
    if errs:
        return None, errs
    return meta, []


def _arm_registry(arm_name: str) -> dict[str, Any] | None:
    if arm_name in WAVE1H_NEW_ARMS:
        spec = WAVE1H_NEW_ARMS[arm_name]
        return {"cells": int(spec["cells_per_d_se"]), "seed": int(spec["seed"]), "new": True,
                "mu_am_se": float(spec["mu_am_se"]), "platen_mach": float(spec["platen_mach"])}
    if arm_name in WAVE1H_REUSE_12C:
        pin = WAVE1H_REUSE_12C[arm_name]
        return {"cells": int(pin["cells_per_d_se"]), "seed": int(pin["seed"]), "new": False,
                "mu_am_se": 0.25, "platen_mach": float(pin["platen_mach"])}
    return None


def check_npz_identity_w1h(meta: dict[str, Any], *, arm_name: str) -> list[str]:
    """State-file members bound to the registry (Codex H-P104 intake): registered geometry and grid, arm name,
    seed, packing, cells (required for a new 14c state; must match when present on a pinned 12c state)."""
    reg = _arm_registry(arm_name)
    if reg is None:
        return [f"npz_unknown_arm:{arm_name}"]
    errs: list[str] = []
    want_xy = WAVE1H_REGISTERED_GRID_XY[reg["cells"]]
    if (meta.get("nx"), meta.get("ny")) != want_xy:
        errs.append(f"registered_grid:npz_nx_ny=({meta.get('nx')},{meta.get('ny')})!={want_xy}")
    for key in ("lx_um", "ly_um"):
        if not (w1g._is_finite_num(meta.get(key)) and math.isclose(float(meta[key]), WAVE1H_GEOMETRY_UM[key], abs_tol=1e-9)):
            errs.append(f"npz_geometry_not_registered:{key}")
    expected = {
        "arm_name": arm_name,
        "seed": reg["seed"],
        "pack_sha256": w1g.WAVE1G_SEED_PACK_SHA256.get(reg["seed"]),
        "cells_per_d_se": reg["cells"],
        "am_model": w1g.WAVE1G_COMMON_SPEC["am_model"],
        "mu_am_se": reg["mu_am_se"],
        "platen_mach": reg["platen_mach"],
    }
    for key, want in expected.items():
        got = meta.get(key)
        if got is None:
            if reg["new"] and key in _NPZ_IDENTITY_REQUIRED_NEW:
                errs.append(f"npz_field_missing:{key}")
            continue
        same = math.isclose(float(got), float(want), abs_tol=1e-12) if isinstance(want, float) else got == want
        if not same:
            errs.append(f"npz_identity_mismatch:{key}")
    return errs


def bed_layers_w1h(z_floor_box: float, z_top_box: float, nx: int) -> int:
    """Producer rule (compute_voxel_metrics_and_tau2): nz_bed = max(4, round((z_top - z_floor) / dx)), dx = 1 / nx."""
    dx = 1.0 / float(int(nx))
    return max(4, int(round((float(z_top_box) - float(z_floor_box)) / dx)))


def _frac(val: Any) -> Fraction | None:
    if not w1g._is_finite_num(val):
        return None
    return Fraction(str(float(val)))


def row_storage_consistent_w1h(row: Any) -> bool | None:
    """Codex H-P101: can a stored (tau2 4 dp, phi 5 dp, sigma 6 dp) row come from one (phi, sigma) at all?

    None = rule not applicable (not both percolating and converged).  True = the stored-precision intervals of phi /
    sigma give a ratio interval that meets the tau2 interval (closed, + 1e-12 relative division slack).  False =
    empty intersection (the row was not produced by the estimator as stored; phi / sigma never replace tau2)."""
    if not isinstance(row, dict) or not (row.get("se_percolating") is True and row.get("fv_converged") is True):
        return None
    phi, sig, tau = (_frac(row.get(k)) for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv"))
    if phi is None or sig is None or tau is None:
        return False
    hp, hs, ht = (_STORAGE_HALF_UNIT[k] for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv"))
    phi_lo, phi_hi = max(Fraction(0), phi - hp), phi + hp
    sig_lo, sig_hi = sig - hs, sig + hs
    if sig_hi <= 0 or phi_hi <= 0:
        return False
    ratio_lo = phi_lo / sig_hi
    tau_lo = (tau - ht) * (1 - _STORAGE_DIV_SLACK)
    tau_hi = (tau + ht) * (1 + _STORAGE_DIV_SLACK)
    if ratio_lo > tau_hi:
        return False
    if sig_lo > 0 and phi_hi / sig_lo < tau_lo:
        return False
    return True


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
        "tool_version": WAVE1H_TOOL_VERSION,
        "registered_grid_xy": {str(k): list(v) for k, v in WAVE1H_REGISTERED_GRID_XY.items()},
        "registered_constants": dict(WAVE1H_REGISTERED_CONSTANTS),
        "pair_common_keys": list(WAVE1H_PAIR_COMMON_KEYS),
        "required_gate_fields": list(WAVE1H_REQUIRED_GATE_FIELDS),
        "c1r_pass_statuses": list(WAVE1H_C1R_PASS_STATUSES),
        "manifest_code_files": list(WAVE1H_MANIFEST_CODE_FILES),
        "storage_half_units": {k: str(v) for k, v in _STORAGE_HALF_UNIT.items()},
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
        "tool_version": WAVE1H_TOOL_VERSION,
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
    """Exact locked-producer RUN_3WAY argv for a new 14c arm.  out_dir must be RELATIVE (receipt hygiene).

    Exception messages are reason codes (they reach the CLI output; Codex H-P203: no echo of the given path)."""
    if arm_name in WAVE1H_REUSE_12C:
        raise ValueError("reuse_arm_not_launchable")
    if arm_name not in WAVE1H_NEW_ARMS:
        raise KeyError("unregistered_w1h_arm")
    od = Path(out_dir)
    if od.is_absolute() or str(od).startswith("~") or any(part == ".." for part in od.parts):
        raise ValueError("out_dir_not_relative")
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
    manifest_path: Path | None = None,
) -> dict[str, Any]:
    """Wave 1H RUN_TAU2_16: input identity + 12c/14c RAM gate, then the FROZEN Wave 1G estimator, then provenance.

    allow_unregistered_geometry is a test hook (tiny boxes); outputs made with it carry w1h_test_only = true and
    are refused by the binding check and the evaluator.  The hook skips only what a tiny synthetic file cannot
    satisfy (registered geometry, state-file identity members, the 14c expected hash).

    v0.2 order (nothing large is read before the identity is settled): known arm -> producer / Wave 1G pins ->
    adopted manifest (if given) -> expected hash rules (required for a new 14c arm) -> state-file metadata (integer
    grid, box, window, identity members) -> RAM gate -> input hash and size vs pin / expected -> frozen estimator ->
    input hash and size again (deleted / changed -> TECH_ERROR) -> tool files again (changed -> TECH_ERROR).
    Outputs carry reason codes only (no paths).
    """
    p = Path(npz_path)
    utc_start = _utc_now()

    def _refuse(status: str, reason: str, **extra: Any) -> dict[str, Any]:
        out = {"rc": 2, "status": status, "arm": arm_name, "reason": reason, "tau2_geom16": None,
               "w1h_tool_version": WAVE1H_TOOL_VERSION, **_flags()}
        out.update(extra)
        return out

    cells_exp, pin_sha = _arm_expectation(arm_name)
    if cells_exp is None:
        return _refuse("REFUSED_UNKNOWN_ARM", "not_a_wave1h_arm")
    pins_ok, _got, pin_errs = verify_pins_w1h()
    if not pins_ok:
        return _refuse("REFUSED_PIN_MISMATCH", "tool_or_producer_pins_mismatch", pin_errors=list(pin_errs))
    if manifest_path is not None:
        _adopted, m_errs = verify_manifest_w1h(manifest_path)
        if m_errs:
            return _refuse("REFUSED_MANIFEST_MISMATCH", "manifest_mismatch", manifest_errors=m_errs)
    is_new = arm_name in WAVE1H_NEW_ARMS
    if expect_npz_sha256 is not None and not w1g._is_hex64(expect_npz_sha256):
        return _refuse("REFUSED_INPUT_IDENTITY", "expected_npz_sha256_not_hex64")
    if is_new and expect_npz_sha256 is None and not allow_unregistered_geometry:
        return _refuse("REFUSED_INPUT_IDENTITY", "expected_npz_sha256_required_for_14c")
    if pin_sha is not None and expect_npz_sha256 is not None and expect_npz_sha256 != pin_sha:
        return _refuse("REFUSED_INPUT_IDENTITY", "expected_npz_sha256_not_registered_pin")
    meta, meta_errs = read_npz_identity_w1h(p)
    if meta is None:
        return _refuse("REFUSED_INPUT_IDENTITY", meta_errs[0] if meta_errs else "npz_metadata_unreadable",
                       input_errors=list(meta_errs))
    nx, ny, lx, ly = meta["nx"], meta["ny"], meta["lx_um"], meta["ly_um"]
    if not (lx > 0.0 and ly > 0.0):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_metadata_invalid")
    cells = int(round(nx / lx))
    if cells != cells_exp or int(round(ny / ly)) != cells_exp:
        return _refuse("REFUSED_INPUT_IDENTITY", f"npz_cells({cells})!=arm_cells({cells_exp})")
    if not allow_unregistered_geometry:
        id_errs = check_npz_identity_w1h(meta, arm_name=arm_name)
        if id_errs:
            return _refuse("REFUSED_INPUT_IDENTITY", id_errs[0], identity_errors=id_errs)
    workload = select_ram_workload_w1h(cells)
    ram_kwargs = ram_preflight_override if ram_preflight_override is not None else w1g.probe_live_ram_budget()
    ram = evaluate_cpu_ram_preflight_w1h(workload, **ram_kwargs)
    if not ram["ok"]:
        return _refuse("REFUSED_INSUFFICIENT_RAM", "ram_preflight", ram_preflight_w1h=ram)
    try:
        sha_before = w1g.sha256_file(p)
        n_bytes = int(p.stat().st_size)
    except OSError:
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_unreadable")
    if pin_sha is not None and sha_before != pin_sha:
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_sha256_not_registered_pin", input_npz_sha256=sha_before)
    if pin_sha is not None and n_bytes != int(WAVE1H_REUSE_12C[arm_name]["npz_bytes"]):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_bytes_not_registered_pin", input_npz_sha256=sha_before)
    if expect_npz_sha256 is not None and sha_before != str(expect_npz_sha256):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_sha256_not_expected", input_npz_sha256=sha_before)

    tools_start = live_tool_fingerprints_w1h()
    est_exc: str | None = None
    try:
        res = w1g.run_tau2_geom16_from_npz_w1g(
            p, arm_name=arm_name, state="load", r_gb=0.0, run_c1r=bool(run_c1r),
            ram_preflight_override=ram_preflight_override,
        )
    except Exception as exc:  # reported as a code; the traceback text can carry the input path
        res, est_exc = None, type(exc).__name__
    after_reason: str | None = None
    sha_after: str | None = None
    bytes_after: int | None = None
    try:
        if not p.is_file():
            after_reason = "input_npz_missing_after_run"
        else:
            sha_after = w1g.sha256_file(p)
            bytes_after = int(p.stat().st_size)
    except OSError:
        after_reason = "input_npz_unreadable_after_run"
    tools_end = live_tool_fingerprints_w1h()
    rss_self, rss_child = _maxrss_kb()
    prov = {
        "input_npz": {"name": p.name, "sha256": sha_before, "bytes": n_bytes,
                      "sha256_after": sha_after, "bytes_after": bytes_after},
        "tools": tools_start,
        "tool_version": WAVE1H_TOOL_VERSION,
        "expect_npz_sha256_checked": expect_npz_sha256 is not None,
        "npz_identity_checked": not allow_unregistered_geometry,
        "manifest_checked": manifest_path is not None,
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
    if est_exc is not None:
        return _refuse("TECH_ERROR", f"frozen_estimator_exception:{est_exc}", w1h_provenance=prov)
    if not isinstance(res, dict):
        return _refuse("TECH_ERROR", "frozen_estimator_returned_non_dict", w1h_provenance=prov)
    res = dict(res)
    res.update(_flags())
    res["w1h_provenance"] = prov
    res["ram_preflight_w1h"] = ram
    res["w1h_test_only"] = bool(allow_unregistered_geometry)
    res["w1h_tool_version"] = WAVE1H_TOOL_VERSION
    tech_after = after_reason
    if tech_after is None and (sha_after != sha_before or bytes_after != n_bytes):
        tech_after = "input_npz_changed_during_run"
    if tech_after is None and tools_end != tools_start:
        tech_after = "tool_files_changed_during_run"
    if tech_after is not None:
        res["rc"] = 2
        res["status"] = "TECH_ERROR"
        res["reason"] = tech_after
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
        return ["not_a_reuse_arm"]
    pin = WAVE1H_REUSE_12C[arm_name]
    errs: list[str] = []
    rp, tp = Path(receipt_path), Path(t16_path)
    rec, rec_err = load_json_strict_w1h(rp)
    if rec_err == "file_missing":
        errs.append("receipt_missing")
    else:
        rec_sha = _sha_or_empty(rp)
        if rec_sha not in (pin["raw_receipt_sha256"], pin["repo_masked_receipt_sha256"]):
            errs.append(f"receipt_sha256_not_pinned:{rec_sha[:16]}")
        if rec_err is not None:
            errs.append(f"receipt_{rec_err}")
    t16, t16_err = load_json_strict_w1h(tp)
    if t16_err == "file_missing":
        errs.append("t16_missing")
    else:
        t16_sha = _sha_or_empty(tp)
        if t16_sha != pin["t16_sha256"]:
            errs.append(f"t16_sha256_not_pinned:{t16_sha[:16]}")
        if t16_err is not None:
            errs.append(f"t16_{t16_err}")
    if isinstance(rec, dict):
        for key, want in (("name", arm_name), ("cells_per_d_se", pin["cells_per_d_se"]), ("seed", pin["seed"]),
                          ("pack_sha256", pin["pack_sha256"]), ("label", pin["expected_label"]),
                          ("state_npz_sha256", pin["npz_sha256"])):
            if rec.get(key) != want:
                errs.append(f"receipt_field_mismatch:{key}")
    elif rec_err is None:
        errs.append("receipt_unreadable")
    if isinstance(t16, dict):
        for key, want in (("arm", arm_name), ("state", "load"), ("r_gb", 0.0), ("rc", 0), ("status", "OK"),
                          ("tau2_geom16", pin["expected_tau2_geom16"])):
            if t16.get(key) != want:
                errs.append(f"t16_field_mismatch:{key}")
        if "c1r_roll" not in t16:
            errs.append("t16_missing_c1r_roll")
    elif t16_err is None:
        errs.append("t16_unreadable")
    if npz_path is not None:
        npz_p = Path(npz_path)
        try:
            present = npz_p.is_file()
            size_ok = present and int(npz_p.stat().st_size) == int(pin["npz_bytes"])
        except OSError:
            present, size_ok = False, False
            errs.append("npz_unreadable")
        if not present:
            if "npz_unreadable" not in errs:
                errs.append("npz_missing")
        elif not size_ok or _sha_or_empty(npz_p) != pin["npz_sha256"]:
            errs.append("npz_sha256_or_bytes_not_pinned")
    return errs


_BINDING_TOP_KEYS = ("status", "n_offsets", "n_converged", "n_percolating", "tau2_geom16", "tau2_single",
                     "window_box", "vox_nx", "vox_ny", "state", "r_gb")
_BINDING_OFFSET_KEYS = ("ox_dx", "oy_dx", "tau2_bulk_fv", "sigma_se_rel_fv", "phi_se_voxel", "se_percolating", "fv_converged")


def check_t16_provenance_w1h(
    tb: Any,
    *,
    expected_arm: str,
    expected_npz_sha256: Any,
    npz_bytes: int | None,
    adopted_tools: dict[str, Any],
    tag: str,
) -> list[str]:
    """A Wave 1H t16 (14c, or the 12c recompute) must be this arm's, rc 0, computed from the expected state file
    (hash before = after, positive size = the file's size when the file is given) by the adopted tool set
    (Codex H-P104, agy P1-02).  The sealed Stage 1 12c t16 is not checked here (no new fields asked of it)."""
    if not isinstance(tb, dict):
        return [f"{tag}:t16_invalid"]
    errs: list[str] = []
    if tb.get("arm") != expected_arm:
        errs.append(f"{tag}:t16_arm_mismatch")
    rc = tb.get("rc")
    if not (_is_int_value(rc) and int(rc) == 0):
        errs.append(f"{tag}:t16_rc_not_0")
    prov = tb.get("w1h_provenance")
    inp = prov.get("input_npz") if isinstance(prov, dict) else None
    if not isinstance(inp, dict):
        return errs + [f"{tag}:missing_w1h_provenance_input_npz"]
    sha = inp.get("sha256")
    if not w1g._is_hex64(sha) or sha != expected_npz_sha256:
        errs.append(f"{tag}:t16_input_npz_not_receipt_state")
    if inp.get("sha256_after") != sha:
        errs.append(f"{tag}:t16_input_npz_sha256_after_differs")
    nb = inp.get("bytes")
    if not (_is_int_value(nb) and int(nb) > 0):
        errs.append(f"{tag}:t16_input_npz_bytes_invalid")
    else:
        if npz_bytes is not None and int(nb) != int(npz_bytes):
            errs.append(f"{tag}:t16_input_npz_bytes_not_file")
        if "bytes_after" in inp and inp.get("bytes_after") != nb:
            errs.append(f"{tag}:t16_input_npz_bytes_after_differs")
    tools = prov.get("tools")
    if not isinstance(tools, dict):
        errs.append(f"{tag}:t16_tool_not_adopted:tools_missing")
    else:
        for key in ("wave1h_tool_sha256", "wave1g_tool_sha256", "producer_sha256"):
            if tools.get(key) != adopted_tools.get(key):
                errs.append(f"{tag}:t16_tool_not_adopted:{key}")
    return errs


def _c1r_class(status: Any) -> Any:
    return "C1R_PASS" if status in WAVE1H_C1R_PASS_STATUSES else status


def check_reuse_binding_w1h(
    sealed_t16: Any,
    recomputed_t16: Any,
    *,
    arm_name: str,
    adopted_tools: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """The sealed Stage 1 t16 (no input fingerprint) must equal, field for field, a Wave 1H recompute whose
    provenance names the pinned 12c .npz.  Any difference -> TECH_ERROR (input identity not established).

    v0.2: the recompute must also be rc 0, input hash before = after = pin, size = pin, made by the adopted tool set
    (default = the live files); C1R records must each be valid and in the same registered class (EXACT and
    WITHIN_TOL both pass; agy P2-02) instead of having the same status string."""
    reasons: list[str] = []
    pin = WAVE1H_REUSE_12C.get(arm_name)
    if pin is None:
        reasons.append("not_a_reuse_arm")
    if not isinstance(sealed_t16, dict):
        reasons.append("sealed_t16_invalid")
    if not isinstance(recomputed_t16, dict):
        reasons.append("recomputed_t16_missing_or_invalid")
    in_sha = None
    n_cmp = 0
    if not reasons:
        adopted = adopted_tools if isinstance(adopted_tools, dict) else live_tool_fingerprints_w1h()
        if recomputed_t16.get("w1h_test_only") is not False:
            reasons.append("recomputed_t16_not_a_registered_w1h_run(w1h_test_only!=false)")
        prov = recomputed_t16.get("w1h_provenance")
        in_sha = prov.get("input_npz", {}).get("sha256") if isinstance(prov, dict) and isinstance(prov.get("input_npz"), dict) else None
        if in_sha != pin["npz_sha256"]:
            reasons.append("recomputed_input_npz_not_pinned")
        reasons += check_t16_provenance_w1h(recomputed_t16, expected_arm=arm_name, expected_npz_sha256=pin["npz_sha256"],
                                            npz_bytes=int(pin["npz_bytes"]), adopted_tools=adopted, tag="recomputed")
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
        if not (isinstance(sc, dict) and isinstance(rc_, dict)):
            reasons.append("c1r_missing")
        else:
            for which, rec in (("sealed", sc), ("recomputed", rc_)):
                c_tech, _c_hold = w1g._validate_c1r_roll_record(rec, expected_arm_name=arm_name, tag=which,
                                                                allow_non_percolating=True)
                reasons += [f"c1r_invalid:{t}" for t in c_tech]
            if _c1r_class(sc.get("status")) != _c1r_class(rc_.get("status")):
                reasons.append("c1r_status_class_differs")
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
    vnx, vny = tb.get("vox_nx"), tb.get("vox_ny")
    if not (isinstance(grid, list) and len(grid) == 3 and all(_is_int_value(v) for v in (vnx, vny, grid[0], grid[1]))
            and int(vnx) == int(grid[0]) and int(vny) == int(grid[1])):
        errs.append(f"{tag}:window_rule:not_own_grid:vox=({vnx!r},{vny!r}) grid={grid!r}")
    if tb.get("state") != "load":
        errs.append(f"{tag}:window_rule:state_not_load")
    rgb = tb.get("r_gb")
    if not (w1g._is_finite_num(rgb) and float(rgb) == 0.0):  # bool is not a number here (agy CE-7: False == 0.0)
        errs.append(f"{tag}:window_rule:r_gb_not_zero")
    return errs


# ---------------------------------------------------------------------------
# 4b. v0.2 record checks (each returns TECH reasons; none touches a threshold or the tau2_geom16 definition)
# ---------------------------------------------------------------------------

def check_registered_grid_w1h(rec: Any, *, cells: int, tag: str, npz_meta: dict[str, Any] | None = None) -> list[str]:
    """Registered lateral grid on every record independently (agy W1HPR-P1-01, Codex H-P103 paired_y_240):
    receipt grid, receipt dx_um (5 dp), voxel_load vox_grid / tau_grid / dx_um (6 dp), t16 vox_nx / vox_ny, state file."""
    want = WAVE1H_REGISTERED_GRID_XY[int(cells)]
    lx = WAVE1H_GEOMETRY_UM["lx_um"]
    dx_exact = lx / float(want[0])
    if not isinstance(rec, dict):
        return [f"{tag}:registered_grid:invalid_receipt"]
    errs: list[str] = []
    grid = rec.get("grid")
    if not (isinstance(grid, list) and len(grid) == 3 and all(_is_int_value(v) and int(v) > 0 for v in grid)
            and (int(grid[0]), int(grid[1])) == want):
        errs.append(f"{tag}:registered_grid:receipt_grid={grid!r}!={want}")
    dxu = rec.get("dx_um")
    if not (w1g._is_finite_num(dxu) and abs(float(dxu) - dx_exact) <= 5e-6 + 1e-12):
        errs.append(f"{tag}:registered_grid:receipt_dx_um")
    vl = rec.get("voxel_load")
    if not isinstance(vl, dict):
        errs.append(f"{tag}:registered_grid:voxel_load_missing")
    else:
        vg = vl.get("vox_grid")
        if not (isinstance(vg, list) and len(vg) == 3 and all(_is_int_value(v) and int(v) > 0 for v in vg)
                and (int(vg[0]), int(vg[1])) == want):
            errs.append(f"{tag}:registered_grid:voxel_load_vox_grid={vg!r}!={want}")
        tg = vl.get("tau_grid")
        if tg is not None and tg != vg:
            errs.append(f"{tag}:registered_grid:voxel_load_tau_grid_not_vox_grid")
        vdx = vl.get("dx_um")
        if not (w1g._is_finite_num(vdx) and abs(float(vdx) - dx_exact) <= 5e-7 + 1e-12):
            errs.append(f"{tag}:registered_grid:voxel_load_dx_um")
    tb = rec.get("tau2_geom16")
    if not isinstance(tb, dict):
        errs.append(f"{tag}:registered_grid:t16_missing")
    else:
        vnx, vny = tb.get("vox_nx"), tb.get("vox_ny")
        if not (_is_int_value(vnx) and _is_int_value(vny) and (int(vnx), int(vny)) == want):
            errs.append(f"{tag}:registered_grid:t16_vox=({vnx!r},{vny!r})!={want}")
    if npz_meta is not None and (npz_meta.get("nx"), npz_meta.get("ny")) != want:
        errs.append(f"{tag}:registered_grid:npz_nx_ny=({npz_meta.get('nx')},{npz_meta.get('ny')})!={want}")
    return errs


def check_layers_w1h(rec: Any, *, npz_meta: dict[str, Any] | None, tag: str) -> list[str]:
    """Codex H-P103 cross_layer: the receipt keeps the window to 6 decimals, so the layer count must agree across the
    t16 window (the layers the 16 offsets were computed on), voxel_load / tau_grid, the receipt's expected count,
    the t16 w1h_window record and the state file's full-precision window (when the state file is given)."""
    if not isinstance(rec, dict):
        return [f"{tag}:layers:invalid_receipt"]
    counts: dict[str, int] = {}
    errs: list[str] = []
    tb = rec.get("tau2_geom16") if isinstance(rec.get("tau2_geom16"), dict) else {}
    wb, vnx = tb.get("window_box"), tb.get("vox_nx")
    if (isinstance(wb, list) and len(wb) == 2 and all(w1g._is_finite_num(v) for v in wb)
            and _is_int_value(vnx) and int(vnx) > 0):
        counts["t16_window"] = bed_layers_w1h(wb[0], wb[1], int(vnx))
    ww = tb.get("w1h_window")
    if isinstance(ww, dict) and "nz_used" in ww:
        if _is_int_value(ww.get("nz_used")):
            counts["t16_w1h_window"] = int(ww["nz_used"])
        else:
            errs.append(f"{tag}:layers:t16_w1h_window_invalid")
    vl = rec.get("voxel_load") if isinstance(rec.get("voxel_load"), dict) else {}
    for key in ("vox_grid", "tau_grid"):
        g = vl.get(key)
        if isinstance(g, list) and len(g) == 3 and _is_int_value(g[2]):
            counts[f"voxel_load_{key}"] = int(g[2])
    if "load_target_nz_expected" in rec:
        lt = rec.get("load_target_nz_expected")
        if _is_int_value(lt):
            counts["receipt_load_target_nz_expected"] = int(lt)
        else:
            errs.append(f"{tag}:layers:receipt_load_target_nz_expected_invalid")
    if npz_meta is not None:
        counts["npz_full_precision"] = bed_layers_w1h(npz_meta["z_floor_box"], npz_meta["z_after_load"], int(npz_meta["nx"]))
    if "t16_window" not in counts or "voxel_load_vox_grid" not in counts:
        errs.append(f"{tag}:layers:missing_layer_record")
    if len(set(counts.values())) > 1:
        errs.append(f"{tag}:layers_mismatch:" + ",".join(f"{k}={v}" for k, v in sorted(counts.items())))
    return errs


def check_rows_storage_w1h(rec: Any, *, tag: str) -> list[str]:
    """Codex H-P101 on every percolating converged row: t16 offsets and the receipt's GPU origin row (voxel_load)."""
    if not isinstance(rec, dict):
        return []
    errs: list[str] = []
    tb = rec.get("tau2_geom16")
    offs = tb.get("offsets") if isinstance(tb, dict) else None
    if isinstance(offs, list):
        for i, row in enumerate(offs):
            if row_storage_consistent_w1h(row) is False:
                errs.append(f"{tag}:row_storage_inconsistent:offset_{i}")
    if row_storage_consistent_w1h(rec.get("voxel_load")) is False:
        errs.append(f"{tag}:row_storage_inconsistent:voxel_load")
    return errs


def check_registered_constants_w1h(rec: Any, *, tag: str) -> list[str]:
    """Registered constants on each arm receipt (friction set, damping, particle sizes, moduli, fields, arch).
    A missing damping field is an error (v0.1 skipped it; agy CE-5)."""
    if not isinstance(rec, dict):
        return [f"{tag}:registered_constant:invalid_receipt"]
    errs: list[str] = []
    for key, want in WAVE1H_REGISTERED_CONSTANTS.items():
        if key not in rec:
            errs.append(f"{tag}:registered_constant_missing:{key}")
            continue
        got = rec.get(key)
        if isinstance(want, str):
            same = got == want
        elif isinstance(want, int):
            same = _is_int_value(got) and int(got) == want
        else:
            same = w1g._is_finite_num(got) and math.isclose(float(got), float(want), rel_tol=0.0, abs_tol=1e-12)
        if not same:
            errs.append(f"{tag}:registered_constant_mismatch:{key}")
    return errs


def check_pair_common_w1h(a12: Any, a14: Any, *, tag: str) -> list[str]:
    """Every grid-invariant common field present in both receipts and equal (Codex H-P103: the v0.1 pair check
    compared only the AM-SE friction, so a different SE-SE / AM-AM friction passed)."""
    if not (isinstance(a12, dict) and isinstance(a14, dict)):
        return [f"{tag}:pair_common:invalid_receipt"]
    errs: list[str] = []
    for key in WAVE1H_PAIR_COMMON_KEYS:
        if key not in a12 or key not in a14:
            errs.append(f"{tag}:pair_common_field_missing:{key}")
        elif a12[key] != a14[key] or isinstance(a12[key], bool) != isinstance(a14[key], bool):
            errs.append(f"{tag}:pair_common_field_differs:{key}")
    return errs


def check_required_gate_fields_w1h(rec: Any, *, tag: str) -> list[str]:
    """Codex H-P102: a missing / non-numeric / non-finite gate field is TECH_ERROR before any physics comparison
    (the frozen mechanical check would count it as a threshold failure = SCIENTIFIC_HOLD)."""
    if not isinstance(rec, dict):
        return [f"{tag}:required_field:invalid_receipt"]
    return [f"{tag}:required_field:{key}" for key in WAVE1H_REQUIRED_GATE_FIELDS if not w1g._is_finite_num(rec.get(key))]


def _npz_floor_kwargs_w1h(npz_path: Path | None, *, cells: int, ram_preflight_override: dict[str, Any] | None) -> dict[str, Any]:
    """Frozen floor reader (unchanged), with its exception text reduced to a code (an OS error names the path)."""
    if npz_path is None:
        return {}
    kw = dict(w1g._npz_floor_check_kwargs_w1g(npz_path, cells_per_d_se=cells, ram_preflight_override=ram_preflight_override))
    if kw.get("npz_load_error"):
        kw["npz_load_error"] = _reason_code(kw["npz_load_error"])
    if kw.get("ram_preflight_error"):
        kw["ram_preflight_error"] = _reason_code(kw["ram_preflight_error"])
    return kw


def scan_hygiene_w1h(root_dir: Path | None = None, *, tgz_path: Path | None = None) -> dict[str, Any]:
    """Frozen Wave 1G scanner + the two holes agy CE-13 found: .out / .err bodies (the frozen scanner reads only its
    text extensions) and unmasked GPU / MIG UUIDs in any text file.  Matched UUIDs are not echoed."""
    base = w1g.scan_archive_and_tree_hygiene(root_dir, tgz_path=tgz_path)
    extra: list[str] = []
    text_exts = set(w1g._TEXT_EXTS) | set(_W1H_EXTRA_TEXT_EXTS)

    def _scan(label: str, rel: str, raw: bytes, ext: str) -> None:
        txt = raw.decode("utf-8", errors="ignore")
        if ext in _W1H_EXTRA_TEXT_EXTS:
            m = w1g._FORBIDDEN_HYGIENE_RE.search(txt)
            if m:
                extra.append(f"{label}_content:{rel}:{m.group(0)}")
        if _RAW_GPU_UUID_RE.search(txt):
            extra.append(f"{label}_raw_gpu_uuid:{rel}")

    if root_dir is not None and Path(root_dir).exists():
        rd = Path(root_dir)
        for p in sorted(rd.rglob("*"), key=lambda x: x.relative_to(rd).as_posix()):
            ext = p.suffix.lower()
            if p.is_file() and ext in text_exts and p.stat().st_size <= 50 * MIB:
                _scan("tree", p.relative_to(rd).as_posix(), p.read_bytes(), ext)
    if tgz_path is not None and Path(tgz_path).is_file():
        with tarfile.open(Path(tgz_path), "r:*") as tf:
            for mem in tf.getmembers():
                ext = PurePosixPath(mem.name).suffix.lower()
                if mem.isfile() and mem.size <= 50 * MIB and ext in text_exts:
                    fh = tf.extractfile(mem)
                    if fh is not None:
                        _scan("member", mem.name, fh.read(), ext)
    violations = list(base.get("violations", [])) + extra
    ok = not violations
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "HYGIENE_OK" if ok else "HYGIENE_VIOLATION",
        "n_violations": len(violations),
        "violations": violations,
        "scanner": "frozen_wave1g_scan + w1h_v0_2_out_err_bodies_and_raw_gpu_uuid",
    }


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
        # v0.2: required (v0.1 skipped a missing damping field; agy CE-5)
        if not (w1g._is_finite_num(receipt.get(key)) and math.isclose(float(receipt[key]), want, abs_tol=1e-12)):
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
    adopted_tools: dict[str, Any],
) -> dict[str, Any]:
    tech: list[str] = []
    mech: list[str] = []
    trans: list[str] = []
    t12, t14 = f"{seed_tag}_12c", f"{seed_tag}_14c"
    if not (isinstance(a12, dict) and isinstance(a14, dict)):
        return {"seed_tag": seed_tag, "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR",
                "tech_reasons": [f"{seed_tag}:invalid_receipt_type"], "mech_reasons": [], "transport_reasons": [],
                "d_phi_deformed_j_load": None, "d_f_am_top_hold_end": None, "rel_tau2_geom16": None,
                "pair_pressure_parity": {}, "qc": {}, "window": {}, "npz_checked": {"12c": False, "14c": False}}
    # v0.2: state-file identity from its small metadata members, before the frozen floor reader loads point arrays
    metas: dict[str, dict[str, Any] | None] = {"12c": None, "14c": None}
    npz_bytes14: int | None = None
    for side, path, arm, tag in (("12c", npz_12c, name_12c, t12), ("14c", npz_14c, name_14c, t14)):
        if path is None:
            continue
        meta, m_errs = read_npz_identity_w1h(Path(path))
        tech += [f"{tag}:{e}" for e in m_errs]
        if meta is not None:
            id_errs = check_npz_identity_w1h(meta, arm_name=arm)
            tech += [f"{tag}:{e}" for e in id_errs if not e.startswith("registered_grid:")]
            metas[side] = meta
            if side == "14c":
                try:
                    npz_bytes14 = int(Path(path).stat().st_size)
                except OSError:
                    tech.append(f"{tag}:npz_unreadable")
    kw12 = _npz_floor_kwargs_w1h(npz_12c, cells=12, ram_preflight_override=ram_preflight_override)
    kw14 = _npz_floor_kwargs_w1h(npz_14c, cells=14, ram_preflight_override=ram_preflight_override)
    tech += [f"{t12}:{e}" for e in w1g.validate_w1g_arm_receipt(a12, expected_arm_name=name_12c, **kw12)]
    tech += [f"{t14}:{e}" for e in validate_w1h_new_arm_receipt(a14, expected_arm_name=name_14c, **kw14)]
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
    # v0.2: the 14c t16 = this arm's, rc 0, unchanged expected input (hash and size), adopted tool set (Codex H-P104)
    tech += check_t16_provenance_w1h(tb14, expected_arm=name_14c, expected_npz_sha256=a14.get("state_npz_sha256"),
                                     npz_bytes=npz_bytes14, adopted_tools=adopted_tools, tag=t14)
    if a12.get("pack_sha256") != a14.get("pack_sha256"):
        tech.append(f"{seed_tag}:pack_sha256_mismatch")
    # v0.2 technical gates on both arms (thresholds / tau2_geom16 definition untouched)
    for rec, cells, tag, side in ((a12, 12, t12, "12c"), (a14, 14, t14, "14c")):
        tech += check_registered_grid_w1h(rec, cells=cells, tag=tag, npz_meta=metas[side])
        tech += check_layers_w1h(rec, npz_meta=metas[side], tag=tag)
        tech += check_rows_storage_w1h(rec, tag=tag)
        tech += check_registered_constants_w1h(rec, tag=tag)
        tech += check_required_gate_fields_w1h(rec, tag=tag)
    tech += check_pair_common_w1h(a12, a14, tag=seed_tag)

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
        "npz_checked": {"12c": metas["12c"] is not None, "14c": metas["14c"] is not None},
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
    adopted_tools: dict[str, Any] | None = None,
    input_errors: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """EVAL_W1H_REFINE_12C_14C: per seed 12c (reused G1/G3) vs 14c (H1/H2); strict AND over both seeds.

    Thresholds = Wave 1G Stage 1 (rel tau2_geom16 < 0.10, |dPhi| < 0.01, |df_AM| < 0.05, pair pressure < 0.10,
    target pressure < 0.15, KE/W_ext < 0.01); TECH_ERROR > SCIENTIFIC_HOLD > GO; no averaging across seeds.

    v0.2: adopted_tools = the tool set every t16 must come from (CLI: the adopted manifest; default: the live files);
    input_errors = entry errors from the CLI (strict JSON, manifest) as TECH reasons; producer / Wave 1G pins are
    re-checked here; the four state fingerprints must be distinct; check_scope says whether every state file was read.
    """
    rb = reuse_binding if isinstance(reuse_binding, dict) else {}
    ri = reuse_inputs if isinstance(reuse_inputs, dict) else {}
    seeds: dict[str, Any] = {}
    tech_all: list[str] = []
    pins_ok, _got, pin_errs = verify_pins_w1h()
    if not pins_ok:
        tech_all += [f"tool_pins:{e}" for e in pin_errs] or ["tool_pins:mismatch"]
    adopted = adopted_tools if isinstance(adopted_tools, dict) else live_tool_fingerprints_w1h()
    if isinstance(input_errors, dict):
        for role in sorted(input_errors):
            tech_all += [f"{role}:{e}" for e in input_errors[role]]
    if reuse_binding is None:
        tech_all.append("reuse_binding_missing")
    if reuse_inputs is None:
        tech_all.append("reuse_inputs_missing")
    for (seed_tag, n12, n14), a12, a14, p12, p14 in zip(WAVE1H_SEED_PAIRS, (r101, r202), (h1, h2), (npz_r101, npz_r202), (npz_h1, npz_h2)):
        seeds[seed_tag] = _eval_pair_w1h(
            a12, a14, seed_tag=seed_tag, name_12c=n12, name_14c=n14,
            reuse_input_errors=ri.get(n12) if reuse_inputs is not None else None,
            binding=rb.get(n12), npz_12c=p12, npz_14c=p14, ram_preflight_override=ram_preflight_override,
            adopted_tools=adopted,
        )
        tech_all += seeds[seed_tag]["tech_reasons"]
    if isinstance(r101, dict) and isinstance(r202, dict) and r101.get("pack_sha256") == r202.get("pack_sha256"):
        tech_all.append("seeds_pack_sha256_not_distinct")
    state_shas = [a.get("state_npz_sha256") for a in (r101, h1, r202, h2) if isinstance(a, dict)]
    valid_shas = [s for s in state_shas if w1g._is_hex64(s)]
    if len(valid_shas) != len(set(valid_shas)):
        tech_all.append("state_npz_sha256_not_distinct")  # Codex H-P104 / agy CE-6: one state file used twice
    npz_checked = {
        "r101": bool(seeds["s101"].get("npz_checked", {}).get("12c")),
        "h1": bool(seeds["s101"].get("npz_checked", {}).get("14c")),
        "r202": bool(seeds["s202"].get("npz_checked", {}).get("12c")),
        "h2": bool(seeds["s202"].get("npz_checked", {}).get("14c")),
    }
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
        "tool_version": WAVE1H_TOOL_VERSION,
        "tool_pins_ok": bool(pins_ok),
        "adopted_tools": adopted,
        "npz_checked": npz_checked,
        "check_scope": "FULL" if all(npz_checked.values()) else "PARTIAL_NPZ_NOT_CHECKED",
    }


# ---------------------------------------------------------------------------
# 7. CLI
# ---------------------------------------------------------------------------

def _write_and_print(out: Path | None, obj: dict[str, Any]) -> None:
    if out is not None:
        w1g.write_json_atomic(Path(out), obj)
    print(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False))


def _cli_eval(a: argparse.Namespace) -> int:
    """EVAL_W1H entry: every JSON through the strict loader, the adopted manifest (fail closed when absent), then the
    evaluator.  Any exception is reported by its type only (Codex H-P203 / agy CE-10: the message can carry a path)."""
    try:
        input_errors: dict[str, list[str]] = {}
        if getattr(a, "manifest", None) is None:
            adopted = live_tool_fingerprints_w1h()
            input_errors["manifest"] = ["manifest_not_given"]
        else:
            adopted, m_errs = verify_manifest_w1h(a.manifest)
            if m_errs:
                input_errors["manifest"] = list(m_errs)

        def _load(role: str, kind: str, path: Path) -> Any:
            obj, err = load_json_strict_w1h(path)
            if err is not None:
                input_errors.setdefault(role, []).append(f"{kind}:{err}")
            return obj

        reuse_inputs: dict[str, list[str]] = {}
        binding: dict[str, Any] = {}
        recs: dict[str, Any] = {}
        for seed_tag, n12, n14 in WAVE1H_SEED_PAIRS:
            s = seed_tag[1:]
            r12, r14 = f"{seed_tag}_12c", f"{seed_tag}_14c"
            rec12_p, t16_12_p = getattr(a, f"r{s}_receipt"), getattr(a, f"r{s}_t16")
            npz12_p, recomp_p = getattr(a, f"r{s}_npz"), getattr(a, f"r{s}_recomputed_t16")
            reuse_inputs[n12] = verify_reuse_12c_inputs(n12, receipt_path=rec12_p, t16_path=t16_12_p, npz_path=npz12_p)
            t16_12 = _load(r12, "t16", t16_12_p)
            recomp = _load(r12, "recomputed_t16", recomp_p)
            binding[n12] = check_reuse_binding_w1h(t16_12, recomp, arm_name=n12, adopted_tools=adopted)
            rec12 = _load(r12, "receipt", rec12_p)
            recs[n12] = assemble_eval_input_w1h(rec12, t16_12) if isinstance(rec12, dict) and isinstance(t16_12, dict) else None
            h = "h1" if s == "101" else "h2"
            rec14 = _load(r14, "receipt", getattr(a, f"{h}_receipt"))
            t16_14 = _load(r14, "t16", getattr(a, f"{h}_t16"))
            recs[n14] = assemble_eval_input_w1h(rec14, t16_14) if isinstance(rec14, dict) and isinstance(t16_14, dict) else None
        n = {tag: (n12, n14) for tag, n12, n14 in WAVE1H_SEED_PAIRS}
        res = evaluate_w1h_refine_12c_14c(
            recs[n["s101"][0]], recs[n["s101"][1]], recs[n["s202"][0]], recs[n["s202"][1]],
            reuse_binding=binding, reuse_inputs=reuse_inputs,
            npz_r101=a.r101_npz, npz_h1=a.h1_npz, npz_r202=a.r202_npz, npz_h2=a.h2_npz,
            adopted_tools=adopted, input_errors=input_errors,
        )
        _write_and_print(a.out, res)
        return 0 if res["mechanical_verdict"] != "TECH_ERROR" and res["transport_verdict"] != "TECH_ERROR" else 2
    except Exception as exc:
        err = {"gate": "EVAL_W1H_REFINE_12C_14C", **_flags(), "tool_version": WAVE1H_TOOL_VERSION,
               "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR", "both_go": False,
               "tech_reasons": [f"unhandled_eval_exception:{type(exc).__name__}"], "mech_reasons": [], "transport_reasons": []}
        _write_and_print(a.out, err)
        return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 3D Wave 1H (12c <-> 14c) tool — v0.2")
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
    p_t16.add_argument("--expect-npz-sha256", default=None,
                       help="expected state hash (required for a 14c arm: the sha256 recorded in its done file)")
    p_t16.add_argument("--manifest", type=Path, default=None,
                       help="adopted manifest; refuse before computing if the running code is not the adopted one")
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
    p_ev.add_argument("--manifest", type=Path, default=None,
                      help="the single adopted manifest (absent -> TECH_ERROR manifest_not_given)")
    p_ev.add_argument("--out", type=Path, required=True)

    p_hyg = sub.add_parser("HYGIENE_CHECK", help="frozen Wave 1G scanner + .out / .err bodies + raw GPU UUIDs")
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
            code = exc.args[0] if exc.args and isinstance(exc.args[0], str) else type(exc).__name__
            print(json.dumps({"rc": 2, "status": "REFUSED", "reason": _reason_code(code)}))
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
        res = run_tau2_geom16_from_npz_w1h(a.npz, arm_name=a.arm, run_c1r=True, expect_npz_sha256=a.expect_npz_sha256,
                                           manifest_path=a.manifest)
        if res.get("rc", 2) == 0:
            w1g.write_json_atomic(a.out, res)
        else:
            w1g.write_json_atomic(a.out.with_name(a.out.name + ".refused.json"), res)
        print(json.dumps(res, indent=2, ensure_ascii=False, allow_nan=False))
        return int(res.get("rc", 2))
    if a.cmd == "VERIFY_REUSE":
        errs = verify_reuse_12c_inputs(a.arm, receipt_path=a.receipt, t16_path=a.t16, npz_path=a.npz)
        npz_checked = a.npz is not None
        status = "TECH_ERROR" if errs else ("OK" if npz_checked else "PARTIAL_OK_NPZ_NOT_CHECKED")
        res = {"arm": a.arm, "status": status, "npz_checked": npz_checked, "errors": errs,
               "tool_version": WAVE1H_TOOL_VERSION, **_flags()}
        _write_and_print(a.out, res)
        return 0 if not errs else 2
    if a.cmd == "EVAL_W1H":
        return _cli_eval(a)
    if a.cmd == "HYGIENE_CHECK":
        res = scan_hygiene_w1h(a.root, tgz_path=a.tgz)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return int(res["rc"])
    ap.print_help()
    return 1


if __name__ == "__main__":
    sys.exit(main())
