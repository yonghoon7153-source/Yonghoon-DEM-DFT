#!/usr/bin/env python3
"""
W_ad Follow-Up Pack (23 runs across 3 strictly isolated tracks):
  1) TRACK_7C_BRIDGE    (12 runs): P_fab in {20, 25, 30, 35} MPa x {s101, s202, s303},
                                   unified z_p95 grip (ngrip >= 300), max_disp = 1.40 um,
                                   nonwoven VGCF (E_CNF = 20 GPa), Mode B nominal 0 MPa unload.
  2) TRACK_6C_MULTISEED  (8 runs): {pouch 1x, mold 1x, mold 2x, mold 4x} x {s202, s303},
                                   Stage 6B alternating VGCF (E_CNF = 10 GPa, 148 breakable bonds),
                                   same-seed pouch 1x denominator, all 5 STATE_BONDS_* markers &
                                   all 5 bonds_*.dump snapshots verified fail-closed (R2-6B03 / 3F-W01).
  3) TRACK_8B1_EXT       (3 runs): Strictly isolated EXPLORATORY_POST_STRUCTURAL_HOLD track
                                   (prereg_b1_disposition = STRUCTURAL_HOLD_FINAL):
                                     - S8_mix45_mold20_s101_v0p05_p95_ext (max_disp = 1.60 um)
                                     - S8_mode2_freez_mold20_s202_v0p025_p95 (v = 0.025 m/s)
                                     - S8_mode2_freez_mold20_s303_v0p025_p95 (v = 0.025 m/s)

Hardening guarantees (C-01 / Q-C1 / X-01 / R2-6B03 / R2-B101):
  - Strictly additive: zero edits to audited Round 3G scripts.
  - OS kernel exclusive lock (fcntl.flock / msvcrt.locking) held across RUN_ALL & ANALYZE_ONLY.
  - Immutable spec_sha256 + full raw-file SHA-256 + full raw-to-receipt recomputation parity.
  - Atomic .staging -> verify -> publish; corrupt/incomplete arms quarantined to _preserved_incomplete/.
  - ANALYZE_ONLY never overwrites canonical RUN_ALL summary; writes wad_followup_offline_analysis.json
    and rejects conflicting --prior-archive bytes fail-closed (rc=1, 0 output).
  - Real LAMMPS binary qualification (--qualify-lmp) with 0 production steps.
  - Pre-launch safety guard (--confirm-design-go required for RUN_ALL).
  - W23-02b (12-07 · post-hoc rule amendment registered BEFORE 7C/6C values were opened): a chunk-boundary
    duplicate pull_trace row is accepted only as exactly two lines with kinematic columns within 1e-12
    relative and every other column within 1e-2 of that column's curve |max|; the FIRST line is kept and
    the comparison is recorded.  --mode refinalize-preserved re-finalizes quarantined raw files of an
    already-finished run (job 395821) into a NEW out-dir with zero LAMMPS runs and a read-only source.

Preregistration:
  docs/reviews/dft_carbon_peel_stage7c_6c_8b1ext_20261204/preregistration.md
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_EVEN, localcontext
import hashlib
import json
import math
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import uuid
from pathlib import Path
from typing import Any

if os.name == "nt":
    import msvcrt
else:
    import fcntl

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import carbon_peel_stage1_run as s1
import carbon_peel_stage2_run as s2
import carbon_peel_stage5_p1_closure_run as s5
import carbon_peel_stage6_bonus_run as s6
import carbon_peel_stage6b_fcr_sweep_run as s6b
import carbon_peel_stage7_physics_run as s7
import carbon_peel_stage7b_multiseed_run as s7b
import carbon_peel_stage8_mode2_run as s8


PACK_VERSION = "wad_followup_23run_v8"  # v8 = W23-02b boundary-duplicate rule + refinalize-preserved mode (12-07)
MOCK_SKIP_QUALIFY_SHA256 = "0" * 64
NW_MANIFEST_NAME = "nw_cache_manifest.json"
EXPECTED_ATOM_COUNTS_7C = {"n_total": 3059, "n_cnf": 116, "n_cb": 1797, "n_ag": 1146, "n_agc": 2943}
EXPECTED_ATOM_COUNTS_6C = {"n_total": 3063, "n_cnf": 120, "n_cb": 1797, "n_ag": 1146, "n_agc": 2943}
PEEL_DT_US = 5.0e-6
PEEL_PRINT_EVERY = 200
PEEL_CHUNK_STEPS = 20000
PEEL_EARLY_STOP_MIN_DISP_UM = 0.25
SHEAR_DT_US = 5.0e-6
SHEAR_PRINT_EVERY = 200
SHEAR_CHUNK_STEPS = 20000

# ---------------------------------------------------------------------------
# W23-02b chunk-boundary duplicate rule (1저자 12-07 Q1 (가) · 사후 규칙 바꿈 · 값 열기 전 등록)
#   docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md
# LAMMPS prints the chunk-boundary step twice (end of one `run 20000` and setup of the next); the second line
# re-computes forces, so trailing digits differ.  The legacy rule W23-02 (exact Decimal equality) rejected all
# 7C/6C arms of ibb job 395821.  W23-02 stays selectable ONLY to reproduce that failure (tests/records).
# ---------------------------------------------------------------------------
PULL_TRACE_KINEMATIC_COLS = ("time_us", "disp_band_um", "disp_grip_um")
PULL_TRACE_DUP_RULES: dict[str, dict[str, Any]] = {
    "W23-02": {
        "kinematic_rel_tol": Decimal("0"),
        "kinematic_rel_tol_str": "0",
        "other_rel_to_curve_max_tol": Decimal("0"),
        "other_rel_to_curve_max_tol_str": "0",
        "note": "legacy v7 rule of job 395821 (exact Decimal equality on every column); reproduction only",
    },
    "W23-02b": {
        "kinematic_rel_tol": Decimal("1e-12"),
        "kinematic_rel_tol_str": "1e-12",
        "other_rel_to_curve_max_tol": Decimal("1e-2"),
        "other_rel_to_curve_max_tol_str": "1e-2",
        "note": "post-hoc amendment registered before 7C/6C judgment values were opened",
    },
}
PULL_TRACE_DUP_RULE = "W23-02b"
_HEX64_RE = re.compile(r"\A[0-9a-f]{64}\Z")
_HEX16_RE = re.compile(r"\A[0-9a-f]{16}\Z")
SCOPE_LABELS: dict[str, Any] = {
    "label": "DEVELOPMENT_DATA_ONLY",
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
}

BOUNDARY_EPS = 1e-12
GREY_ZONE_LO = 0.78
GREY_ZONE_HI = 0.82
P_FAB_REL_TOL = 0.055
P_FAB_ABS_TOL_MPA = 2.0

TRACK_7C = "TRACK_7C_BRIDGE"
TRACK_6C = "TRACK_6C_MULTISEED"
TRACK_8B1 = "TRACK_8B1_EXT"
ALL_TRACKS = (TRACK_7C, TRACK_6C, TRACK_8B1)

SEEDS_7C = (101, 202, 303)
PRESSURES_7C = (20.0, 25.0, 30.0, 35.0)
SEEDS_6C = (202, 303)
CONDITIONS_6C = ("pouch_1x", "mold_1x", "mold_2x", "mold_4x")

EXPECTED_RADII_STANDARD = {1: 0.125, 2: 0.070, 3: 0.030}
CANONICAL_NW_S101_SHA256 = "0a1bb939dc0a3850cad38ff9fd4428ba2b6acbd9eb7a1ab8e4514ceb70253693"
CANONICAL_NW_S101_GEOM_SHA256 = "f95c472f2ede36697298ca930fcbf545cd39a6fd7de64938d54802cd5ddc403d"
NW_GEOM_QUANT_UM = Decimal("0.000001")
NW_PERIODIC_DUP_TOL_UM = 1.0e-4
DEFAULT_NW_S101_REL = Path("docs/reviews/dft_carbon_peel_stage6_bonus_20261201/_settled_nonwoven_cnf_s101.json")
_CANONICAL_S101_NW_CACHE: dict[str, Any] | None = None


def _is_valid_full_sha256(val: Any) -> bool:
    """Return True iff val is an exact 64-character lowercase hexadecimal SHA-256 digest with zero trailing newline (R3-02/R4-03)."""
    return isinstance(val, str) and len(val) == 64 and bool(_HEX64_RE.fullmatch(val))


def _is_valid_legacy_sha16(val: Any) -> bool:
    """Return True iff val is an exact 16-character lowercase hexadecimal prefix with zero trailing newline (R4-03)."""
    return isinstance(val, str) and len(val) == 16 and bool(_HEX16_RE.fullmatch(val))

LOCK_FILENAME = ".wad_followup_pack.lock"
CANONICAL_SUMMARY_NAME = "wad_followup_summary.json"
CANONICAL_RECEIPT_NAME = "wad_followup_receipt.json"
CANONICAL_REPORT_NAME = "wad_followup_report.md"
OFFLINE_ANALYSIS_NAME = "wad_followup_offline_analysis.json"

SOURCE_SCRIPTS_FOR_HASH = (
    "carbon_peel_stage1_run.py",
    "carbon_peel_stage2_run.py",
    "carbon_peel_stage4_box4x4_run.py",
    "carbon_peel_stage5_p1_closure_run.py",
    "carbon_peel_stage6_bonus_run.py",
    "carbon_peel_stage6b_fcr_sweep_run.py",
    "carbon_peel_stage7_physics_run.py",
    "carbon_peel_stage7b_multiseed_run.py",
    "carbon_peel_stage8_mode2_run.py",
    "carbon_peel_followup_23run_pack.py",
)

HISTORICAL_S6B_S101_RECORD: dict[str, Any] = {
    "source": "HISTORICAL_AUDITED_ROUND3G_ONLY_NOT_REEXECUTED",
    "report_ref": "docs/reviews/dft_carbon_peel_stage8_followup_20261201/stage6b_and_b1_v025_results.md",
    "seed": 101,
    "s6_vs_s6b_p1_repro": {
        "stage6_broken_total": 43,
        "stage6b_broken_total": 40,
        "stage6b_broken_type1_intra": 13,
        "stage6b_broken_type2_cross": 27,
        "s6b_p1_verdict": "HOLD_NOT_REPRODUCED_1TO1",
        "mold1x_truncated": True,
        "mold1x_end_sigma_over_sigma_max_pct": 1.088,
    },
    "s6b_p2_strict_2x_history": {
        "pouch1x_sigma_max_MPa": 0.270943,
        "mold2x_sigma_max_MPa": 0.484022,
        "mold2x_ratio_vs_pouch": 1.786435,
        "mold4x_sigma_max_MPa": 0.539215,
        "mold4x_ratio_vs_pouch": 1.990141,
        "mold8x_sigma_max_MPa": 0.539215,
        "mold8x_ratio_vs_pouch": 1.990141,
        "strict_gt_2p0x_threshold_met": False,
        "shortfall_MPa": 0.002671,
    },
    "archived_counter_verification_scope": "dump_vs_receipt_30of30_only__independent_engine_counter_unverified",
}


class LockContentionError(RuntimeError):
    """Raised when another active process holds the output-directory exclusive lock."""


class PriorArchiveConflictError(RuntimeError):
    """Raised when --prior-archive inputs contain conflicting bytes or corrupt files."""


class PackTimeLimitExceeded(RuntimeError):
    """Raised when global --limit-s is reached before starting or completing an arm."""


def _utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _canonical_json_bytes(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")


def _replace_path_safe(src: Path, dst: Path) -> None:
    """Atomic replace with bounded retry for transient Windows PermissionError (WinError 5)."""
    attempts = 10 if os.name == "nt" else 1
    for i in range(attempts):
        try:
            os.replace(src, dst)
            return
        except PermissionError:
            if i + 1 >= attempts:
                raise
            time.sleep(0.05)


def _move_path_safe(src: Path, dst: Path) -> None:
    """Move file/directory with bounded retry for transient Windows PermissionError (WinError 5)."""
    attempts = 10 if os.name == "nt" else 1
    for i in range(attempts):
        try:
            shutil.move(str(src), str(dst))
            return
        except PermissionError:
            if i + 1 >= attempts:
                raise
            time.sleep(0.05)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}.{uuid.uuid4().hex[:8]}"
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        _replace_path_safe(tmp, path)
    finally:
        if tmp.exists():
            try:
                tmp.unlink()
            except OSError:
                pass


def _atomic_write_json(path: Path, payload: Any) -> None:
    _atomic_write_text(path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")


def _ensure_standard_radii() -> None:
    s1.RADII_BY_TYPE[1] = EXPECTED_RADII_STANDARD[1]
    s1.RADII_BY_TYPE[2] = EXPECTED_RADII_STANDARD[2]
    s1.RADII_BY_TYPE[3] = EXPECTED_RADII_STANDARD[3]
    if dict(s1.RADII_BY_TYPE) != EXPECTED_RADII_STANDARD:
        raise RuntimeError(f"Unexpected RADII_BY_TYPE: {s1.RADII_BY_TYPE}")


def collect_code_hashes() -> dict[str, str]:
    out: dict[str, str] = {}
    for name in SOURCE_SCRIPTS_FOR_HASH:
        p = SCRIPT_DIR / name
        if not p.is_file():
            raise FileNotFoundError(f"Required script missing: {p}")
        out[name] = _sha256_file(p)
    return out


def _git_head_sha_or_bundle_tag() -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    manifest_p = REPO_ROOT / "MANIFEST_SHA256.json"
    if manifest_p.is_file():
        return f"BUNDLE_MANIFEST_{_sha256_file(manifest_p)[:16]}"
    return "BUNDLE_NO_GIT"


# ---------------------------------------------------------------------------
# OS Kernel Exclusive File Lock (held across RUN_ALL & ANALYZE_ONLY)
# ---------------------------------------------------------------------------
class OutDirLock:
    """Non-blocking OS kernel exclusive lock on out_dir/.wad_followup_pack.lock (never unlinked)."""

    def __init__(self, out_dir: Path, mode_label: str) -> None:
        self.out_dir = out_dir
        self.lock_path = out_dir / LOCK_FILENAME
        self.mode_label = mode_label
        self._fp: Any = None

    def __enter__(self) -> "OutDirLock":
        self.out_dir.mkdir(parents=True, exist_ok=True)
        fp = self.lock_path.open("a+b")
        try:
            if os.name == "nt":
                fp.seek(0, os.SEEK_END)
                if fp.tell() == 0:
                    fp.write(b" ")
                    fp.flush()
                fp.seek(0)
                try:
                    msvcrt.locking(fp.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError as exc:
                    raise LockContentionError(
                        f"Active lock held on {self.lock_path} (mode={self.mode_label})"
                    ) from exc
            else:
                try:
                    fcntl.flock(fp.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError as exc:
                    raise LockContentionError(
                        f"Active lock held on {self.lock_path} (mode={self.mode_label})"
                    ) from exc
            meta = json.dumps(
                {"pid": os.getpid(), "mode": self.mode_label, "acquired_utc": _utc_now()},
                sort_keys=True,
            ).encode("utf-8")
            fp.seek(0)
            fp.truncate()
            fp.write(meta + b"\n")
            fp.flush()
            self._fp = fp
            return self
        except Exception:
            fp.close()
            raise

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if self._fp is not None:
            try:
                if os.name == "nt":
                    self._fp.seek(0)
                    msvcrt.locking(self._fp.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(self._fp.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            try:
                self._fp.close()
            finally:
                self._fp = None
        return False


# ---------------------------------------------------------------------------
# Canonical 23-Run Specification Matrix (Ordered Longest-First for 20 CPUs)
# ---------------------------------------------------------------------------
def build_followup_23run_specs() -> list[dict[str, Any]]:
    """Build all 23 preregistered specs across the 3 strictly isolated tracks, ordered longest-first."""
    specs: list[dict[str, Any]] = []

    # 1) TRACK_8B1_EXT (3 runs — longest first: ~5.5-6.7h each on 1 CPU)
    b1_base = {
        "track_id": TRACK_8B1,
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 20.0,
        "p95_grip": True,
        "grip_method": "z_p95_binary_search_ngrip_ge_300",
        "min_ngrip": 300,
        "study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD",
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
        "separate_from_7c_6c": True,
        "expected_atom_counts": dict(EXPECTED_ATOM_COUNTS_7C),
    }
    for sd in (202, 303):
        specs.append(
            {
                "case_id": f"S8_mode2_freez_mold20_s{sd}_v0p025_p95",
                "supersedes": f"S8_mode2_freez_mold20_s{sd}_v0p05_p95_rate_peer",
                "shear_mode": "mode2_freez",
                "pressure_branch": "mold",
                "P_form_MPa": 150.0,
                "P_oper_MPa": 20.0,
                "seed": sd,
                "velocity_mps": 0.025,
                "max_disp_um": 0.80,
                **b1_base,
            }
        )
    specs.append(
        {
            "case_id": "S8_mix45_mold20_s101_v0p05_p95_ext",
            "supersedes": "S8_mix45_mold20_s101_v0p05_p95",
            "shear_mode": "mix45",
            "pressure_branch": "mold",
            "P_form_MPa": 150.0,
            "P_oper_MPa": 20.0,
            "seed": 101,
            "velocity_mps": 0.05,
            "max_disp_um": 1.60,
            **b1_base,
        }
    )

    # 2) TRACK_6C_MULTISEED mold runs (6 runs: ~1.7-2.3h each)
    s6c_base = {
        "track_id": TRACK_6C,
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
        "mode": "B",
        "binder": "none",
        "velocity_mps": 0.10,
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 10.0,
        "save_traj": True,
        "p95_grip": False,
        "grip_method": "max_z_with_ngrip_ge_100",
        "min_ngrip": 100,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "expected_init_bonds": {"total": 148, "type1_intra": 120, "type2_cross": 28},
        "expected_atom_counts": dict(EXPECTED_ATOM_COUNTS_6C),
    }

    def _note_6c(tag: str, sd: int) -> str:
        return (
            f"결합제: 계면·Ag-C 결합제 없음 (binder=none, Track 6C {tag} s{sd} · 5시점 원표식+유형별 결합 원덤프 로깅); "
            f"축척: 실제 입자 1:1 (2x2 um, A_app=4 um^2); 강성: E_CB=5.0/E_CNF=10.0 GPa (5 MPa E_sec=111.54 MPa 불변); "
            f"실물 표면: W_CC=0.332/W_AgC=0.493 (DFT 2체 기저면 한정 · 45 C 가정 [미확인] · W 역보정 0건 · W_ad!=G_DEM); "
            f"JKR 절단: LAMMPS granular jkr 힘 제어 (0.6931x); dR=delta*R* 정확 면적"
        )

    mold_6c_defs = (
        ("mold_4x", "fcr4x_all_mold20", 4.0, 4.0),
        ("mold_2x", "fcr2x_all_mold20", 2.0, 2.0),
        ("mold_1x", "fcr1x_mold20", 1.0, 1.0),
    )
    for sd in SEEDS_6C:
        for cond_tag, cid_tag, t1_sc, t2_sc in mold_6c_defs:
            specs.append(
                {
                    "case_id": f"S6C_{cid_tag}_s{sd}",
                    "supersedes": f"S6B_{cid_tag}_s101_multiseed_peer",
                    "condition_tag": cond_tag,
                    "seed": sd,
                    "pressure_branch": "mold",
                    "P_form_MPa": 150.0,
                    "P_oper_MPa": 20.0,
                    "max_disp_um": 1.20,
                    "type1_thresh_scale": t1_sc,
                    "type2_thresh_scale": t2_sc,
                    "limits_note": _note_6c(cid_tag, sd),
                    **s6c_base,
                }
            )

    # 3) TRACK_7C_BRIDGE (12 runs: {35, 30, 25, 20} MPa x {s101, s202, s303}, ~1.3-1.8h each)
    s7c_base = {
        "track_id": TRACK_7C,
        "arm": "B_plam_sweep",
        "pressure_branch": "plam_sweep",
        "P_oper_MPa": 0.0,
        "mode": "B",
        "binder": "none",
        "velocity_mps": 0.10,
        "max_disp_um": 1.40,
        "f_stop_nN": 8.0,
        "gentle_unload": False,
        "p95_grip": True,
        "grip_method": "z_p95_binary_search_ngrip_ge_300",
        "min_ngrip": 300,
        "W_scenario": "DFT_CC_0p332_AgC_0p493",
        "W_CC_Jm2": 0.332,
        "W_AgC_Jm2": 0.493,
        "W_label": "DFT_2body_basal_CC_0.332__graphite3L_AgC_0.493",
        "E_CB_GPa": 5.0,
        "E_CNF_GPa": 20.0,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "expected_atom_counts": dict(EXPECTED_ATOM_COUNTS_7C),
    }
    p_defs_7c = (
        (35.0, 85.0, "matched_z_p95_anchor_35MPa"),
        (30.0, 85.0, "new_bridge_30MPa"),
        (25.0, 80.0, "new_bridge_25MPa"),
        (20.0, 70.0, "matched_z_p95_anchor_20MPa"),
    )
    for p_fab, pthr, role_tag in p_defs_7c:
        ptag = int(round(p_fab))
        for sd in SEEDS_7C:
            specs.append(
                {
                    "case_id": f"S7C_plam{ptag}_B_s{sd}_p95",
                    "supersedes": f"S7B_plam{ptag}_B_s{sd}_z_p95_unified_ladder",
                    "role_tag": role_tag,
                    "P_form_MPa": p_fab,
                    "seed": sd,
                    "peak_thr_nN": pthr,
                    "limits_note": (
                        f"결합제: 계면·Ag-C 결합제 없음 (binder=none, Track 7C {role_tag} P_fab={ptag} MPa s{sd} 통일 z_p95 ngrip>=300); "
                        f"축척: 실제 입자 1:1 (2x2 um, A_app=4 um^2); 강성: E_CB=5.0/E_CNF=20.0 GPa (mu=0.30); "
                        f"실물 표면: W_CC=0.332/W_AgC=0.493 (DFT 2체 기저면 한정 · 45 C 가정 [미확인] · W 역보정 0건 · W_ad!=G_DEM)"
                    ),
                    **s7c_base,
                }
            )

    # 4) TRACK_6C_MULTISEED pouch 1x denominator runs (2 runs: ~0.8h each)
    for sd in SEEDS_6C:
        specs.append(
            {
                "case_id": f"S6C_fcr1x_pouch1_s{sd}",
                "supersedes": "S6B_fcr1x_pouch1_s101_multiseed_peer",
                "condition_tag": "pouch_1x",
                "seed": sd,
                "pressure_branch": "pouch",
                "P_form_MPa": 1.0,
                "P_oper_MPa": 1.0,
                "max_disp_um": 0.80,
                "type1_thresh_scale": 1.0,
                "type2_thresh_scale": 1.0,
                "limits_note": _note_6c("fcr1x_pouch1", sd),
                **s6c_base,
            }
        )

    assert len(specs) == 23, f"Expected 23 specs, got {len(specs)}"
    assert len({sp["case_id"] for sp in specs}) == 23
    return specs


def build_track_6c_deck(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> str:
    """Build Stage 6C deck: exact Stage 6B deck + zero-physics-impact STATE_GRIP & ngrip>=100 guard."""
    deck = s6b.build_stage6b_peel_deck(spec, bed, ptbl, smoke_mode=False)
    grip_anchor = "group top_grip intersect tmp_tg agc_grp"
    if deck.count(grip_anchor) != 1:
        raise RuntimeError(f"Expected exactly 1 top_grip anchor in Stage 6B deck, found {deck.count(grip_anchor)}")
    min_ngrip = int(spec["min_ngrip"])
    inject = (
        grip_anchor
        + "\nvariable ngrip_top equal $(count(top_grip))"
        + '\nprint "STATE_GRIP ngrip=${ngrip_top} z_raw_max=${z_agc_top_eq} z_cut=${z_grip_cut}"'
        + f'\nif "${{ngrip_top}} < {min_ngrip}" then "print \'ERROR_NGRIP_BELOW_PREREG_MIN ngrip=${{ngrip_top}}\'" "quit 1"'
    )
    return deck.replace(grip_anchor, inject, 1)


def compute_init_geom_sha256(spec: dict[str, Any]) -> str:
    """Compute deterministic offline initial-geometry digest bound into spec_sha256."""
    sd = int(spec["seed"])
    if spec["track_id"] == TRACK_6C:
        bed = s1.build_stage1_bed(seed=sd, include_agc=True)
        payload = {
            "kind": "stage1_alternating_vgcf_agc",
            "seed": sd,
            "n_total": bed["n_total"],
            "n_bonds": bed["n_bonds"],
            "A_app_um2": bed["A_app_um2"],
            "bot_grip_ids": bed["bot_grip_ids"],
            "atoms": bed["atoms"],
            "bonds": bed["bonds"],
        }
    else:
        nw0 = s6.build_nonwoven_initial_cnf(seed=sd)
        payload = {
            "kind": "stage6_nonwoven_vgcf_init",
            "seed": sd,
            "A_app_um2": nw0["A_app_um2"],
            "n_atoms": len(nw0["atoms"]),
            "n_bonds": len(nw0["bonds"]),
            "atoms": nw0["atoms"],
            "bonds": nw0["bonds"],
            "s101_canonical_settled_sha256": CANONICAL_NW_S101_SHA256 if sd == 101 else None,
        }
    return _sha256_bytes(_canonical_json_bytes(payload))


def compute_arm_spec_sha256(
    spec: dict[str, Any],
    code_hashes: dict[str, str],
    init_geom_sha: str | None = None,
    pack_version: str | None = None,
) -> str:
    """Compute immutable spec_sha256 binding code hashes, spec fields, radii, and initial geometry.

    pack_version (default PACK_VERSION) lets refinalize-preserved reconstruct a SOURCE run's spec_sha256.
    """
    geom_sha = init_geom_sha if init_geom_sha is not None else compute_init_geom_sha256(spec)
    ptbl = s2.build_pair_table_custom(
        W_cc=float(spec["W_CC_Jm2"]),
        W_agc=float(spec["W_AgC_Jm2"]),
        E_cb_gpa=float(spec["E_CB_GPa"]),
        E_cnf_gpa=float(spec["E_CNF_GPa"]),
    )
    ptbl_norm = {f"{i}_{j}": list(vals) for (i, j), vals in sorted(ptbl.items())}
    payload = {
        "pack_version": PACK_VERSION if pack_version is None else pack_version,
        "scope_labels": SCOPE_LABELS,
        "code_hashes": code_hashes,
        "radii_by_type": EXPECTED_RADII_STANDARD,
        "pair_table": ptbl_norm,
        "init_geom_sha256": geom_sha,
        "spec": spec,
    }
    return _sha256_bytes(_canonical_json_bytes(payload))


# ---------------------------------------------------------------------------
# Strict Raw Parsers & Compact Endpoint Extractors
# ---------------------------------------------------------------------------
def extract_state_markers(stdout_text: str) -> list[str]:
    return [ln.strip() for ln in stdout_text.splitlines() if ln.strip().startswith("STATE_")]


def parse_state_kv_strict(text: str, key: str, required_fields: tuple[str, ...]) -> tuple[dict[str, float] | None, bool, str]:
    """Strictly parse a single STATE_<KEY> line; reject missing, nonfinite, or conflicting duplicate lines."""
    found: dict[str, float] | None = None
    for raw_ln in text.splitlines():
        s = raw_ln.strip()
        if not s:
            continue
        parts = s.split()
        if parts[0] != key:
            continue
        parsed: dict[str, float] = {}
        for tok in parts[1:]:
            if "=" not in tok:
                continue
            k, v = tok.split("=", 1)
            try:
                fv = float(v)
            except ValueError:
                return None, False, f"non_numeric_{key}_{k}"
            if not math.isfinite(fv):
                return None, False, f"nonfinite_{key}_{k}"
            if k in parsed and abs(parsed[k] - fv) > 1e-12:
                return None, False, f"conflicting_inline_{key}_{k}"
            parsed[k] = fv
        for req in required_fields:
            if req not in parsed:
                return None, False, f"missing_field_{key}_{req}"
        if found is None:
            found = parsed
        else:
            for req in required_fields:
                if abs(found[req] - parsed[req]) > 1e-12:
                    return None, False, f"conflicting_duplicate_{key}_{req}"
    if found is None:
        return None, False, f"missing_marker_{key}"
    return found, True, "ok"


def parse_state_grip_strict(text: str, require_p95: bool) -> tuple[dict[str, Any] | None, bool, str]:
    req = ("ngrip", "z_p95", "z_raw_max", "z_cut", "z_hi") if require_p95 else ("ngrip",)
    kv, ok, rsn = parse_state_kv_strict(text, "STATE_GRIP", req)
    if not ok or kv is None:
        return None, False, rsn
    ng_f = kv["ngrip"]
    if ng_f < 0.0 or not ng_f.is_integer():
        return None, False, "non_integer_ngrip"
    out: dict[str, Any] = {"n_top_grip": int(ng_f)}
    if "z_p95" in kv:
        out["z_p95_eq_um"] = round(kv["z_p95"], 6)
    if "z_raw_max" in kv:
        out["z_raw_max_eq_um"] = round(kv["z_raw_max"], 6)
    if "z_cut" in kv:
        out["z_grip_cut_um"] = round(kv["z_cut"], 6)
    if "z_hi" in kv:
        out["z_grip_hi_um"] = round(kv["z_hi"], 6)
    return out, True, "ok"


def extract_first_and_last_dump_frames(src_path: Path, dst_path: Path) -> int:
    """Extract strictly the first and last ITEM: TIMESTEP frames from a LAMMPS dump file."""
    lines = src_path.read_text(encoding="utf-8").splitlines(keepends=True)
    starts = [i for i, ln in enumerate(lines) if ln.strip() == "ITEM: TIMESTEP"]
    if not starts:
        raise ValueError(f"No ITEM: TIMESTEP frames found in {src_path}")
    ends = starts[1:] + [len(lines)]
    if len(starts) == 1:
        selected = lines[starts[0] : ends[0]]
    else:
        selected = lines[starts[0] : ends[0]] + lines[starts[-1] : ends[-1]]
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text("".join(selected), encoding="utf-8", newline="\n")
    return len(starts)


def extract_last_dump_frame(src_path: Path, dst_path: Path) -> int:
    """Extract strictly the last ITEM: TIMESTEP frame from a LAMMPS dump file."""
    lines = src_path.read_text(encoding="utf-8").splitlines(keepends=True)
    starts = [i for i, ln in enumerate(lines) if ln.strip() == "ITEM: TIMESTEP"]
    if not starts:
        raise ValueError(f"No ITEM: TIMESTEP frames found in {src_path}")
    last_frame = lines[starts[-1] :]
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    dst_path.write_text("".join(last_frame), encoding="utf-8", newline="\n")
    return len(starts)


def _parse_strict_int_tok(tok: str) -> int:
    s = tok.strip()
    if not s or not re.fullmatch(r"[+-]?[0-9]+", s):
        raise ValueError(f"invalid strict int token: {tok!r}")
    return int(s)


def parse_atoms_key_endpoints_strict(
    path: Path,
    expected_atom_counts: dict[str, int],
) -> tuple[dict[str, Any] | None, bool, str]:
    """Strictly parse a 2-frame LAMMPS custom atom dump (W23-01).

    Enforces:
      - Exactly 2 frames (start & end), strict headers, exact NUMBER OF ATOMS row count, no trailing data.
      - Strict integer atom IDs & types, finite x/y/z coordinates, ZERO duplicate IDs within either frame.
      - Identical ID sets & identical per-atom types between frame 0 and frame 1.
      - Exact bed population match: n_total, n_cnf (type 1), n_cb (type 2), n_ag (type 3), n_agc (types 2,3).
    """
    if not path.is_file():
        return None, False, "missing_atoms_key_endpoints"
    lines = path.read_text(encoding="utf-8").splitlines()
    n = len(lines)
    idx = 0
    frames: list[tuple[int, dict[int, tuple[int, float]]]] = []

    def _skip_blank() -> None:
        nonlocal idx
        while idx < n and not lines[idx].strip():
            idx += 1

    while True:
        _skip_blank()
        if idx >= n:
            break
        if lines[idx].split() != ["ITEM:", "TIMESTEP"]:
            return None, False, "atoms_unexpected_timestep_header"
        if idx + 1 >= n:
            return None, False, "atoms_missing_timestep_val"
        ts_toks = lines[idx + 1].split()
        if len(ts_toks) != 1:
            return None, False, "atoms_invalid_timestep_val"
        try:
            step = _parse_strict_int_tok(ts_toks[0])
        except ValueError:
            return None, False, "atoms_invalid_timestep_val"
        idx += 2

        _skip_blank()
        if idx >= n or lines[idx].split() != ["ITEM:", "NUMBER", "OF", "ATOMS"]:
            return None, False, "atoms_missing_num_atoms_header"
        if idx + 1 >= n:
            return None, False, "atoms_missing_num_atoms_val"
        na_toks = lines[idx + 1].split()
        if len(na_toks) != 1:
            return None, False, "atoms_invalid_num_atoms_val"
        try:
            n_atoms = _parse_strict_int_tok(na_toks[0])
        except ValueError:
            return None, False, "atoms_invalid_num_atoms_val"
        if n_atoms <= 0:
            return None, False, "atoms_nonpositive_num_atoms"
        idx += 2

        _skip_blank()
        if idx >= n:
            return None, False, "atoms_missing_box_bounds"
        bb_toks = lines[idx].split()
        if len(bb_toks) < 6 or bb_toks[:3] != ["ITEM:", "BOX", "BOUNDS"]:
            return None, False, "atoms_missing_box_bounds"
        bb_rest = bb_toks[3:]
        if len(bb_rest) == 6 and bb_rest[:3] == ["xy", "xz", "yz"]:
            bb_cols = 3
            bc_toks = bb_rest[3:]
        elif len(bb_rest) == 3:
            bb_cols = 2
            bc_toks = bb_rest
        else:
            return None, False, "atoms_invalid_box_bounds_header"
        if not all(bc in s6b._LAMMPS_BOX_BC_CODES for bc in bc_toks):
            return None, False, "atoms_invalid_box_bc_codes"
        if idx + 3 >= n:
            return None, False, "atoms_truncated_box_bounds"
        for b_off in (1, 2, 3):
            b_parts = lines[idx + b_off].split()
            if len(b_parts) != bb_cols:
                return None, False, "atoms_malformed_box_bounds_row"
            try:
                b_vals = [float(x) for x in b_parts]
            except ValueError:
                return None, False, "atoms_non_numeric_box_bounds"
            if not all(math.isfinite(v) for v in b_vals) or b_vals[0] >= b_vals[1]:
                return None, False, "atoms_invalid_box_bounds_range"
        idx += 4

        _skip_blank()
        if idx >= n:
            return None, False, "atoms_missing_atoms_header"
        hdr_toks = lines[idx].split()
        if len(hdr_toks) < 7 or hdr_toks[0] != "ITEM:" or hdr_toks[1] != "ATOMS":
            return None, False, "atoms_invalid_atoms_header"
        cols = hdr_toks[2:]
        if len(set(cols)) != len(cols) or not all(c in cols for c in ("id", "type", "x", "y", "z")):
            return None, False, "atoms_missing_required_columns"
        i_id = cols.index("id")
        i_tp = cols.index("type")
        i_x, i_y, i_z = cols.index("x"), cols.index("y"), cols.index("z")
        idx += 1

        if idx + n_atoms > n:
            return None, False, "atoms_truncated_rows"
        frame_map: dict[int, tuple[int, float]] = {}
        for _ in range(n_atoms):
            parts = lines[idx].split()
            idx += 1
            if len(parts) != len(cols):
                return None, False, "atoms_malformed_row_cols"
            try:
                aid = _parse_strict_int_tok(parts[i_id])
                tp = _parse_strict_int_tok(parts[i_tp])
                xv, yv, zv = float(parts[i_x]), float(parts[i_y]), float(parts[i_z])
            except ValueError:
                return None, False, "atoms_non_numeric_row"
            if not (math.isfinite(xv) and math.isfinite(yv) and math.isfinite(zv)):
                return None, False, "atoms_nonfinite_coord"
            if aid in frame_map:
                return None, False, f"atoms_duplicate_id:{aid}"
            frame_map[aid] = (tp, zv)
        frames.append((step, frame_map))

    if len(frames) != 2:
        return None, False, f"atoms_expected_2_frames_got_{len(frames)}"
    step0, a0 = frames[0]
    step1, a1 = frames[1]
    if set(a0.keys()) != set(a1.keys()):
        return None, False, f"atoms_endpoint_id_set_mismatch:n0={len(a0)}_n1={len(a1)}"
    for aid, (tp0, _) in a0.items():
        if a1[aid][0] != tp0:
            return None, False, f"atoms_type_changed_between_endpoints:{aid}"

    n_tot = len(a0)
    n_cnf = sum(1 for tp, _ in a0.values() if tp == 1)
    n_cb = sum(1 for tp, _ in a0.values() if tp == 2)
    n_ag = sum(1 for tp, _ in a0.values() if tp == 3)
    n_agc = n_cb + n_ag
    if (
        n_tot != int(expected_atom_counts["n_total"])
        or n_cnf != int(expected_atom_counts["n_cnf"])
        or n_cb != int(expected_atom_counts["n_cb"])
        or n_ag != int(expected_atom_counts["n_ag"])
        or n_agc != int(expected_atom_counts["n_agc"])
    ):
        return (
            None,
            False,
            f"atoms_bed_population_mismatch:got=(tot={n_tot},cnf={n_cnf},cb={n_cb},ag={n_ag})_exp={expected_atom_counts}",
        )
    return {"step0": step0, "step1": step1, "a0": a0, "a1": a1}, True, "ok"


def get_peel_stop_params(spec: dict[str, Any], A_app_um2: float = 4.0) -> dict[str, Any]:
    """Return exact registered Mode-B peel velocity, cap, and LAMMPS early-stop parameters (R2-F)."""
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    max_chunks = int(math.ceil(max_disp / (v_pull * PEEL_CHUNK_STEPS * PEEL_DT_US)))
    cap_steps = max_chunks * PEEL_CHUNK_STEPS
    if spec["track_id"] == TRACK_7C:
        p_form = float(spec["P_form_MPa"])
        f_stop_nN = float(spec.get("f_stop_nN", 10.0 if p_form >= 50.0 else 5.0))
        peak_thr_nN = float(spec.get("peak_thr_nN", 120.0 if p_form >= 50.0 else 40.0))
    else:
        area_scale = float(A_app_um2) / 4.0
        branch = str(spec["pressure_branch"])
        f_stop_nN = (10.0 if branch == "mold" else 5.0) * area_scale
        peak_thr_nN = (150.0 if branch == "mold" else 50.0) * area_scale
    return {
        "velocity_mps": v_pull,
        "max_disp_um": max_disp,
        "f_stop_nN": f_stop_nN,
        "peak_thr_nN": peak_thr_nN,
        "cap_steps": cap_steps,
    }


def _fmt_ratio(x: Decimal) -> str:
    return format(float(x), ".3e")


def _dup_rule_params(dup_rule: str | None) -> tuple[str, dict[str, Any]]:
    """Resolve the chunk-boundary duplicate rule AT CALL TIME (module default PULL_TRACE_DUP_RULE)."""
    name = dup_rule if dup_rule is not None else PULL_TRACE_DUP_RULE
    if name not in PULL_TRACE_DUP_RULES:
        raise ValueError(f"unknown pull_trace duplicate rule {name!r}")
    return name, PULL_TRACE_DUP_RULES[name]


def _peel_completion_mode(
    chunk_rows: dict[int, tuple[float, float]],
    last_step: int,
    peel_stop_params: dict[str, Any] | None,
    cap_steps: int | None,
) -> tuple[str | None, str]:
    """Replay the exact LAMMPS chunk-boundary early-stop state machine (R2-F) on the kept chunk rows."""
    if peel_stop_params is None:
        return "UNCHECKED_LEGACY_CALL", "ok"
    f_stop = float(peel_stop_params["f_stop_nN"])
    peak_thr = float(peel_stop_params["peak_thr_nN"])
    assert cap_steps is not None
    peak_seen = 0
    zero_streak = 0
    triggered_step: int | None = None
    for cst in range(PEEL_CHUNK_STEPS, last_step + 1, PEEL_CHUNK_STEPS):
        dg_c, ft_c = chunk_rows[cst]
        if ft_c > peak_thr:
            peak_seen = 1
        if peak_seen == 1 and dg_c >= PEEL_EARLY_STOP_MIN_DISP_UM and abs(ft_c) < f_stop:
            zero_streak += 1
        else:
            zero_streak = 0
        if zero_streak >= 2:
            triggered_step = cst
            break
    if last_step == cap_steps:
        if triggered_step is not None and triggered_step < cap_steps:
            return None, f"peel_continued_past_early_stop:{triggered_step}<{cap_steps}"
        return ("EARLY_STOP_PREDICATE_MET" if triggered_step == cap_steps else "REACHED_MAX_DISP_CAP"), "ok"
    if triggered_step != last_step:
        return None, f"peel_premature_stop_without_predicate:last={last_step}_trig={triggered_step}"
    return "EARLY_STOP_PREDICATE_MET", "ok"


def _parse_pull_trace_core(
    trace_path: Path,
    peel_stop_params: dict[str, Any] | None,
    max_cap_steps: int | None,
    dup_rule: str | None,
    keep_boundary_dup: str,
) -> tuple[list[dict[str, Any]] | None, dict[str, Any] | None, bool, str, dict[int, dict[str, Any]]]:
    """Shared strict pull_trace parser; also returns {step: the NOT-kept duplicate row} for sensitivity only."""
    dropped_by_step: dict[int, dict[str, Any]] = {}
    if keep_boundary_dup not in ("first", "last"):
        return None, None, False, f"invalid_keep_boundary_dup:{keep_boundary_dup}", dropped_by_step
    try:
        rule_name, rule = _dup_rule_params(dup_rule)
    except ValueError as exc:
        return None, None, False, f"invalid_dup_rule:{exc}", dropped_by_step
    kin_tol: Decimal = rule["kinematic_rel_tol"]
    oth_tol: Decimal = rule["other_rel_to_curve_max_tol"]
    if not trace_path.is_file():
        return None, None, False, "missing_pull_trace", dropped_by_step
    rows: list[dict[str, Any]] = []
    rows_dec: list[dict[str, Decimal]] = []
    seen_dec_by_step: dict[int, dict[str, Decimal]] = {}
    first_line_by_step: dict[int, int] = {}
    step_counts: dict[int, int] = {}
    prev_st: int | None = None
    header: list[str] | None = None
    required_cols = ("step", "time_us", "disp_band_um", "disp_grip_um", "F_top_nN", "F_bot_nN", "ke")
    raw_data_rows = 0
    raw_exact_dups = 0
    raw_tolerant_dups = 0
    raw_conflicting_dups = 0
    deferred: list[tuple[int, int, dict[str, Decimal], dict[str, Decimal]]] = []
    dup_line_pairs: list[list[int]] = []
    kin_max: dict[str, tuple[Decimal, int | None]] = {c: (Decimal(0), None) for c in PULL_TRACE_KINEMATIC_COLS}
    v_pull_exp = float(peel_stop_params["velocity_mps"]) if peel_stop_params is not None else None
    cap_steps = int(peel_stop_params["cap_steps"]) if peel_stop_params is not None else max_cap_steps

    with localcontext() as dctx:
        dctx.prec = 60
        for line_no, raw_ln in enumerate(trace_path.read_text(encoding="utf-8").splitlines(), start=1):
            s = raw_ln.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if header is None:
                header = parts
                if not header or header[0] != "step" or len(set(header)) != len(header):
                    return None, None, False, "invalid_pull_trace_header", dropped_by_step
                for rc in required_cols:
                    if rc not in header:
                        return None, None, False, f"missing_header_col:{rc}", dropped_by_step
                continue
            raw_data_rows += 1
            if len(parts) != len(header):
                return None, None, False, f"malformed_row_cols:line_{line_no}", dropped_by_step
            try:
                st = _parse_strict_int_tok(parts[0])
                rec: dict[str, Any] = {"step": float(st)}
                rec_dec: dict[str, Decimal] = {}
                for col, tok in zip(header[1:], parts[1:]):
                    dv = Decimal(tok)
                    if not dv.is_finite():
                        return None, None, False, f"nonfinite_value:{col}:line_{line_no}", dropped_by_step
                    fv = float(dv)
                    if not math.isfinite(fv):
                        return None, None, False, f"nonfinite_value:{col}:line_{line_no}", dropped_by_step
                    rec[col] = fv
                    rec_dec[col] = dv
                    if col == "F_top_nN":
                        rec["F_top_nN_dec"] = dv
                        rec["F_top_nN_raw_str"] = tok
            except (ValueError, InvalidOperation):
                return None, None, False, f"non_numeric_row:line_{line_no}", dropped_by_step
            if prev_st is not None and st < prev_st:
                return None, None, False, f"step_regression:line_{line_no}", dropped_by_step
            if st in seen_dec_by_step:
                prev_dec = seen_dec_by_step[st]
                # W23-02b: a duplicate is allowed ONLY at a chunk boundary, ONLY as exactly two lines,
                # (a) kinematic columns within kin_tol relative, (b) every other column within
                # oth_tol x curve |max| (decided after the whole file is read).  W23-02 = both tolerances 0.
                if st % PEEL_CHUNK_STEPS != 0:
                    raw_conflicting_dups += 1
                    return None, None, False, f"non_chunk_boundary_duplicate_step:{st}:line_{line_no}", dropped_by_step
                if step_counts.get(st, 0) >= 2:
                    raw_conflicting_dups += 1
                    return None, None, False, f"excessive_duplicate_step:{st}:line_{line_no}", dropped_by_step
                is_exact = True
                for col in header[1:]:
                    a_v, b_v = prev_dec[col], rec_dec[col]
                    if a_v == b_v:
                        continue
                    is_exact = False
                    if col in PULL_TRACE_KINEMATIC_COLS:
                        scale = max(abs(a_v), abs(b_v))
                        diff = abs(a_v - b_v)
                        if diff > kin_tol * scale:
                            raw_conflicting_dups += 1
                            rsn = f"conflicting_duplicate_step:{st}:{col}:line_{line_no}"
                            if kin_tol > 0:
                                rsn += f":{rule_name}_kinematic_rel_diff={_fmt_ratio(diff / scale)}>{rule['kinematic_rel_tol_str']}"
                            return None, None, False, rsn, dropped_by_step
                    elif oth_tol == 0:
                        raw_conflicting_dups += 1
                        return None, None, False, f"conflicting_duplicate_step:{st}:{col}:line_{line_no}", dropped_by_step
                for col in PULL_TRACE_KINEMATIC_COLS:
                    a_v, b_v = prev_dec[col], rec_dec[col]
                    scale = max(abs(a_v), abs(b_v))
                    rel = (abs(a_v - b_v) / scale) if scale > 0 else Decimal(0)
                    if rel > kin_max[col][0]:
                        kin_max[col] = (rel, st)
                step_counts[st] = step_counts.get(st, 1) + 1
                if is_exact:
                    raw_exact_dups += 1
                else:
                    raw_tolerant_dups += 1
                    if oth_tol > 0:
                        deferred.append((st, line_no, prev_dec, rec_dec))
                if keep_boundary_dup == "first":
                    dup_line_pairs.append([st, first_line_by_step[st], line_no])
                    dropped_by_step[st] = rec
                else:
                    dup_line_pairs.append([st, line_no, first_line_by_step[st]])
                    dropped_by_step[st] = rows[-1]
                    rows[-1] = rec
                    rows_dec[-1] = rec_dec
                continue
            seen_dec_by_step[st] = rec_dec
            first_line_by_step[st] = line_no
            step_counts[st] = 1
            prev_st = st
            rows.append(rec)
            rows_dec.append(rec_dec)

        other_cols = [c for c in (header[1:] if header else []) if c not in PULL_TRACE_KINEMATIC_COLS]
        col_abs_max: dict[str, Decimal] = {c: max((abs(d[c]) for d in rows_dec), default=Decimal(0)) for c in other_cols}
        oth_max: dict[str, tuple[Decimal, int | None]] = {c: (Decimal(0), None) for c in other_cols}
        for st_d, dup_line_no, d_a, d_b in deferred:
            for col in other_cols:
                diff = abs(d_a[col] - d_b[col])
                cmax = col_abs_max[col]
                if diff > oth_tol * cmax:
                    raw_conflicting_dups += 1
                    ratio_s = _fmt_ratio(diff / cmax) if cmax > 0 else "inf"
                    return (
                        None,
                        None,
                        False,
                        f"conflicting_duplicate_step:{st_d}:{col}:line_{dup_line_no}:"
                        f"{rule_name}_rel_to_curve_max={ratio_s}>{rule['other_rel_to_curve_max_tol_str']}",
                        dropped_by_step,
                    )
                if cmax > 0 and diff > 0:
                    ratio = diff / cmax
                    if ratio > oth_max[col][0]:
                        oth_max[col] = (ratio, st_d)

    if len(rows) < 5:
        return None, None, False, "too_few_pull_trace_rows", dropped_by_step
    if int(rows[0]["step"]) != 0:
        return None, None, False, f"pull_trace_first_step_nonzero:{int(rows[0]['step'])}", dropped_by_step

    chunk_rows: dict[int, tuple[float, float]] = {}
    for k, r in enumerate(rows):
        st = int(r["step"])
        if st != k * PEEL_PRINT_EVERY:
            return None, None, False, f"pull_trace_step_cadence_mismatch:idx_{k}_step_{st}", dropped_by_step
        if abs(float(r["time_us"]) - st * PEEL_DT_US) > 1e-4:
            return None, None, False, f"pull_trace_time_mismatch:step_{st}", dropped_by_step
        if v_pull_exp is not None:
            exp_dg = v_pull_exp * st * PEEL_DT_US
            if abs(float(r["disp_grip_um"]) - exp_dg) > 2e-4:
                return None, None, False, f"pull_trace_disp_grip_kinematic_mismatch:step_{st}", dropped_by_step
        if st > 0 and st % PEEL_CHUNK_STEPS == 0:
            chunk_rows[st] = (float(r["disp_grip_um"]), float(r["F_top_nN"]))

    last_step = int(rows[-1]["step"])
    if last_step <= 0 or last_step % PEEL_CHUNK_STEPS != 0:
        return None, None, False, f"pull_trace_end_step_not_chunk_boundary:{last_step}", dropped_by_step
    if cap_steps is not None and last_step > cap_steps:
        return None, None, False, f"pull_trace_end_step_exceeds_cap:{last_step}>{cap_steps}", dropped_by_step

    completion_mode, rsn_cm = _peel_completion_mode(chunk_rows, last_step, peel_stop_params, cap_steps)
    if completion_mode is None:
        return None, None, False, rsn_cm, dropped_by_step

    trace_stats: dict[str, Any] = {
        "raw_trace_rows": raw_data_rows,
        "raw_trace_exact_dup_steps": raw_exact_dups,
        "raw_trace_tolerant_dup_steps": raw_tolerant_dups,
        "raw_trace_conflicting_dup_steps": raw_conflicting_dups,
        "dedup_trace_rows": len(rows),
        "first_step": int(rows[0]["step"]),
        "last_step": last_step,
        "peel_completion_mode": completion_mode,
        "boundary_dup_rule": rule_name,
        "boundary_dup_kept_line": keep_boundary_dup,
        "boundary_dup_stats": {
            "n_boundary_dups": raw_exact_dups + raw_tolerant_dups,
            "kinematic_rel_tol": rule["kinematic_rel_tol_str"],
            "other_rel_to_curve_max_tol": rule["other_rel_to_curve_max_tol_str"],
            "kinematic_max_rel_diff": {
                c: {"max": float(kin_max[c][0]), "step": kin_max[c][1]} for c in PULL_TRACE_KINEMATIC_COLS
            },
            "other_max_diff_over_curve_max": {
                c: {"max": float(oth_max[c][0]), "step": oth_max[c][1], "curve_abs_max": float(col_abs_max[c])}
                for c in other_cols
            },
            "dup_line_pairs": dup_line_pairs,
        },
    }
    return rows, trace_stats, True, "ok", dropped_by_step


def parse_pull_trace_strict(
    trace_path: Path,
    peel_stop_params: dict[str, Any] | None = None,
    max_cap_steps: int | None = None,
    *,
    dup_rule: str | None = None,
    keep_boundary_dup: str = "first",
) -> tuple[list[dict[str, Any]] | None, dict[str, Any] | None, bool, str]:
    """Strictly parse pull_trace.txt (W23-02b · R2-F):
    - Chunk-boundary duplicates: exactly two lines; kinematic columns (time_us, disp_band_um, disp_grip_um)
      within 1e-12 relative; every other column within 1e-2 of that column's curve |max| (kept rows);
      the FIRST line is kept (= what s5.parse_trace_dedup wrote into peel_curve CSV) and every comparison is
      recorded in trace_stats["boundary_dup_stats"].  Non-boundary duplicates, 3+ lines, non-finite values,
      malformed rows are rejected.  dup_rule="W23-02" reproduces the legacy exact-equality rule of job 395821.
    - keep_boundary_dup="last" exists ONLY for the report-only sensitivity path (never for publication).
    - Step cadence (0, 200, ...), kinematic time_us & disp_grip_um verification on every row.
    - Exact LAMMPS chunk-boundary early-stop state machine OR max_disp cap completion check.
    """
    rows, stats, ok, rsn, _ = _parse_pull_trace_core(trace_path, peel_stop_params, max_cap_steps, dup_rule, keep_boundary_dup)
    return rows, stats, ok, rsn


def _peel_trace_curve_metrics(trace: list[dict[str, Any]], A_app_um2: float) -> dict[str, Any]:
    """Trace-only Mode-B peel metrics (unrounded) shared by the verifier and the W23-02b sensitivity path."""
    forces_top_dec = [r["F_top_nN_dec"] for r in trace]
    forces_top = [float(r["F_top_nN"]) for r in trace]
    sigmas = [ft / (A_app_um2 * 1000.0) for ft in forces_top]
    sigmas_bot = [float(r["F_bot_nN"]) / (A_app_um2 * 1000.0) for r in trace]
    dbands = [0.0 if abs(float(r["disp_band_um"])) < 1e-12 else float(r["disp_band_um"]) for r in trace]
    dgrips = [0.0 if abs(float(r["disp_grip_um"])) < 1e-12 else float(r["disp_grip_um"]) for r in trace]

    idx_max = max(range(len(forces_top_dec)), key=lambda k: forces_top_dec[k])
    F_top_max_nN_dec = forces_top_dec[idx_max]
    F_top_max_nN_exact = float(F_top_max_nN_dec)
    sigma_max = F_top_max_nN_exact / (A_app_um2 * 1000.0)
    lo_p, hi_p = max(0, idx_max - 2), min(len(sigmas), idx_max + 3)
    ft_pk = sum(sigmas[lo_p:hi_p]) / (hi_p - lo_p)
    fb_pk = sum(sigmas_bot[lo_p:hi_p]) / (hi_p - lo_p)
    ar_diff_pct = 100.0 * abs(ft_pk - fb_pk) / max(abs(ft_pk), abs(fb_pk), 1e-12)

    G_dem = 0.0
    G_dem_grip = 0.0
    for k in range(1, len(trace)):
        y0, y1 = max(0.0, sigmas[k - 1]), max(0.0, sigmas[k])
        x0, x1 = dbands[k - 1], dbands[k]
        if x1 >= 0.0 and x0 >= 0.0 and (y0 > 0.0 or y1 > 0.0):
            G_dem += 0.5 * (y0 + y1) * (x1 - x0)
        g0, g1 = dgrips[k - 1], dgrips[k]
        if g1 >= 0.0 and g0 >= 0.0 and (y0 > 0.0 or y1 > 0.0):
            G_dem_grip += 0.5 * (y0 + y1) * (g1 - g0)

    end_sigma = sigmas[-1]
    end_dg = dgrips[-1]
    truncated = bool(sigma_max <= 0.0 or abs(end_sigma) >= 0.01 * sigma_max)
    closing_stress_pct = round(100.0 * abs(end_sigma) / sigma_max, 5) if sigma_max > 0.0 else None
    return {
        "idx_max": idx_max,
        "peak_step": int(trace[idx_max]["step"]),
        "F_top_max_nN_raw_str": str(F_top_max_nN_dec),
        "F_top_max_nN_exact": F_top_max_nN_exact,
        "sigma_max": sigma_max,
        "ar_diff_pct": ar_diff_pct,
        "G_dem": G_dem,
        "G_dem_grip": G_dem_grip,
        "end_sigma": end_sigma,
        "end_dg": end_dg,
        "truncated": truncated,
        "closing_stress_pct": closing_stress_pct,
    }


def _endpoint_break_metrics(
    ep_atoms: dict[str, Any],
    end_dg: float,
    n_inter_start: int,
    n_inter_end: int,
) -> dict[str, Any]:
    """Break-location metrics from the 2-frame endpoint atoms (threshold depends on the final grip stroke)."""
    a0, a1 = ep_atoms["a0"], ep_atoms["a1"]
    thresh = 0.5 * max(end_dg, 0.05)
    n_agc_tot = n_agc_up = n_cnf_tot = n_cnf_dn = 0
    for aid, (tp, z0) in a0.items():
        dz = a1[aid][1] - z0
        if tp in (2, 3):
            n_agc_tot += 1
            if dz > thresh:
                n_agc_up += 1
        elif tp == 1:
            n_cnf_tot += 1
            if dz <= thresh:
                n_cnf_dn += 1
    frac_agc_up = n_agc_up / n_agc_tot
    frac_cnf_dn = n_cnf_dn / n_cnf_tot
    inter_lost_frac = (n_inter_start - n_inter_end) / max(n_inter_start, 1)
    if frac_agc_up >= 0.80 and frac_cnf_dn >= 0.80 and inter_lost_frac >= 0.80:
        break_loc = "interlayer"
    elif frac_agc_up < 0.80 and frac_cnf_dn >= 0.80:
        break_loc = "mixed_interlayer_AgC" if inter_lost_frac >= 0.50 else "intralayer_AgC"
    elif frac_cnf_dn < 0.80 and frac_agc_up >= 0.80:
        break_loc = "mixed_interlayer_VGCF" if inter_lost_frac >= 0.50 else "intralayer_VGCF"
    else:
        break_loc = "mixed"
    return {
        "frac_agc_up": frac_agc_up,
        "frac_cnf_dn": frac_cnf_dn,
        "inter_lost_frac": inter_lost_frac,
        "break_loc": break_loc,
    }


def recompute_peel_metrics_from_raw(
    pull_trace_path: Path,
    peel_curve_path: Path,
    atoms_endpoints_path: Path,
    pairs_step0_path: Path,
    pairs_end_path: Path,
    A_app_um2: float,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    expected_atom_counts: dict[str, int],
    peel_stop_params: dict[str, Any] | None = None,
    max_cap_steps: int | None = None,
) -> tuple[dict[str, Any] | None, bool, str]:
    """Independently recompute ALL published Mode-B peel metrics directly from archived raw files (W23-01/02b/03, R2-A/B/F)."""
    _ensure_standard_radii()
    curve_qc = s7b.audit_peel_curve_csv(peel_curve_path)
    if not curve_qc.get("exists"):
        return None, False, "missing_peel_curve_csv"
    if curve_qc["n_rows"] < 5:
        return None, False, "too_few_peel_curve_rows"
    if curve_qc["dup_steps"] != 0 or curve_qc["non_monotonic_steps"] != 0 or curve_qc["nonfinite_count"] != 0:
        return None, False, f"peel_curve_qc_fail:{curve_qc}"

    trace, trace_stats, ok_tr, rsn_tr = parse_pull_trace_strict(
        pull_trace_path,
        peel_stop_params=peel_stop_params,
        max_cap_steps=max_cap_steps,
    )
    if not ok_tr or trace is None or trace_stats is None:
        return None, False, rsn_tr
    if len(trace) != curve_qc["n_rows"]:
        return None, False, f"row_count_mismatch_trace_vs_csv:{len(trace)}!={curve_qc['n_rows']}"

    # Verify CSV step / sigma_MPa / Fn_N / disp_grip_um / disp_band_um match pull_trace row-by-row!
    with peel_curve_path.open("r", encoding="utf-8", newline="") as f:
        rdr = list(csv.DictReader(f))
    if len(rdr) != len(trace):
        return None, False, "csv_trace_len_mismatch"
    for r_csv, r_tr in zip(rdr, trace):
        if int(round(float(r_csv["step"]))) != int(r_tr["step"]):
            return None, False, "csv_trace_step_mismatch"
        sig_tr = float(r_tr["F_top_nN"]) / (A_app_um2 * 1000.0)
        if abs(float(r_csv["sigma_MPa"]) - sig_tr) > 2e-5:
            return None, False, "csv_trace_sigma_mismatch"
        fn_tr = float(r_tr["F_top_nN"]) * 1e-9
        if abs(float(r_csv["Fn_N"]) - fn_tr) > max(1e-12, 1e-5 * abs(fn_tr)):
            return None, False, "csv_trace_fn_mismatch"
        dg_tr = 0.0 if abs(float(r_tr["disp_grip_um"])) < 1e-12 else float(r_tr["disp_grip_um"])
        if abs(float(r_csv["disp_grip_um"]) - dg_tr) > 2e-6:
            return None, False, "csv_trace_disp_grip_mismatch"
        db_tr = 0.0 if abs(float(r_tr["disp_band_um"])) < 1e-12 else float(r_tr["disp_band_um"])
        if abs(float(r_csv["disp_band_um"]) - db_tr) > 2e-6:
            return None, False, "csv_trace_disp_band_mismatch"

    cm = _peel_trace_curve_metrics(trace, A_app_um2)
    sigma_max = cm["sigma_max"]
    end_sigma = cm["end_sigma"]
    end_dg = cm["end_dg"]

    # W23-01: strict 2-frame endpoint atoms & step alignment with pull_trace and pairs dumps
    ep_atoms, ok_ep, rsn_ep = parse_atoms_key_endpoints_strict(atoms_endpoints_path, expected_atom_counts)
    if not ok_ep or ep_atoms is None:
        return None, False, f"atoms_endpoints_invalid:{rsn_ep}"
    if ep_atoms["step0"] != trace_stats["first_step"]:
        return None, False, f"atoms_step0_mismatch:{ep_atoms['step0']}!={trace_stats['first_step']}"
    if ep_atoms["step1"] != trace_stats["last_step"]:
        return None, False, f"atoms_step1_mismatch:{ep_atoms['step1']}!={trace_stats['last_step']}"

    if not pairs_step0_path.is_file() or not pairs_end_path.is_file():
        return None, False, "missing_pairs_step0_or_end"
    try:
        snaps0, _ = s2.parse_pairs_dump_custom(pairs_step0_path, A_app_um2, ptbl)
        snaps1, _ = s2.parse_pairs_dump_custom(pairs_end_path, A_app_um2, ptbl)
    except Exception as exc:
        return None, False, f"endpoint_dump_parse_error:{exc}"
    if len(snaps0) != 1 or len(snaps1) != 1:
        return None, False, f"pairs_endpoint_expected_single_frame:n0={len(snaps0)}_n1={len(snaps1)}"
    p0_step = next(iter(snaps0.keys()))
    p1_step = next(iter(snaps1.keys()))
    if p0_step != trace_stats["first_step"]:
        return None, False, f"pairs_step0_timestep_mismatch:{p0_step}!={trace_stats['first_step']}"
    if p1_step != trace_stats["last_step"]:
        return None, False, f"pairs_end_timestep_mismatch:{p1_step}!={trace_stats['last_step']}"
    st0 = snaps0[p0_step]
    st1 = snaps1[p1_step]

    n_inter_start = int(st0["n_inter"])
    n_inter_end = int(st1["n_inter"])
    if int(round(float(rdr[0]["n_contacts_interlayer"]))) != n_inter_start:
        return None, False, "csv_first_n_inter_mismatch_pairs_step0"
    if int(round(float(rdr[-1]["n_contacts_interlayer"]))) != n_inter_end:
        return None, False, "csv_last_n_inter_mismatch_pairs_end"
    bm = _endpoint_break_metrics(ep_atoms, end_dg, n_inter_start, n_inter_end)
    frac_agc_up = bm["frac_agc_up"]
    frac_cnf_dn = bm["frac_cnf_dn"]
    inter_lost_frac = bm["inter_lost_frac"]

    return (
        {
            "trace_rows_dedup": len(trace),
            "raw_trace_rows": trace_stats["raw_trace_rows"],
            "raw_trace_exact_dup_steps": trace_stats["raw_trace_exact_dup_steps"],
            "raw_trace_tolerant_dup_steps": trace_stats["raw_trace_tolerant_dup_steps"],
            "raw_trace_conflicting_dup_steps": trace_stats["raw_trace_conflicting_dup_steps"],
            "trace_boundary_dup_rule": trace_stats["boundary_dup_rule"],
            "trace_boundary_dup_kept_line": trace_stats["boundary_dup_kept_line"],
            "trace_boundary_dup_stats": trace_stats["boundary_dup_stats"],
            "csv_dup_steps": curve_qc["dup_steps"],
            "curve_qc": curve_qc,
            "A_app_um2_exact": float(A_app_um2),
            "F_top_max_nN_raw_str": cm["F_top_max_nN_raw_str"],
            "F_top_max_nN_exact": float(cm["F_top_max_nN_exact"]),
            "sigma_max_MPa_exact": float(sigma_max),
            "peel_completion_mode": trace_stats["peel_completion_mode"],
            "peel_last_step": trace_stats["last_step"],
            "sigma_max_MPa": round(sigma_max, 5),
            "end_sigma_MPa": round(end_sigma, 5),
            "closing_stress_pct": cm["closing_stress_pct"],
            "final_disp_grip_um": round(end_dg, 5),
            "G_dem_J_m2": round(cm["G_dem"], 6),
            "G_dem_grip_J_m2": round(cm["G_dem_grip"], 6),
            "action_reaction_diff_peak_pct": round(cm["ar_diff_pct"], 3),
            "truncated": cm["truncated"],
            "frac_agc_moved_up": round(frac_agc_up, 4),
            "frac_agc_moved_up_exact": round(frac_agc_up, 6),
            "frac_cnf_stayed_bot": round(frac_cnf_dn, 4),
            "frac_cnf_stayed_bot_exact": round(frac_cnf_dn, 6),
            "n_contacts_interlayer_start": n_inter_start,
            "n_contacts_interlayer_end": n_inter_end,
            "interfacial_contact_loss_frac": round(inter_lost_frac, 6),
            "break_location": bm["break_loc"],
            "endpoint_atoms_step0": ep_atoms["step0"],
            "endpoint_atoms_step1": ep_atoms["step1"],
            "endpoint_atoms_count": len(ep_atoms["a0"]),
        },
        True,
        "ok",
    )


def verify_8b1_shear_trace_strict(
    trace_path: Path,
    spec: dict[str, Any],
    st_done: dict[str, float] | None,
) -> tuple[dict[str, Any] | None, bool, str]:
    """Strictly verify Stage 8 B1 shear_trace step cadence, registered stroke/early-stop, and all 4 STATE_DONE values (W23-04)."""
    if not trace_path.is_file():
        return None, False, "missing_shear_trace"
    mode_tag = str(spec["shear_mode"])
    v_pull = float(spec["velocity_mps"])
    max_disp = float(spec["max_disp_um"])
    branch = str(spec["pressure_branch"])

    raw_lines = trace_path.read_text(encoding="utf-8").splitlines()
    if len(raw_lines) < 6:
        return None, False, "shear_trace_too_short"
    hdr_str = raw_lines[0].strip()
    if hdr_str.startswith("#"):
        hdr_str = hdr_str.lstrip("#").strip()
    expected_hdr = ["step", "time_us", "ux_um", "uz_um", "Fx_top_nN", "Fz_top_nN", "Fx_bot_nN", "Fz_bot_nN", "ke"]
    if hdr_str.split() != expected_hdr:
        return None, False, "shear_invalid_header"
    if mode_tag == "mix45":
        vx_expected = v_pull * math.sqrt(0.5)
    elif mode_tag == "mode2_freez":
        vx_expected = v_pull
    else:
        return None, False, f"b1_unsupported_mode:{mode_tag}"

    first_row: tuple[int, float, float, float, float, float] | None = None
    last_row: tuple[int, float, float, float, float, float] | None = None
    chunk_rows: dict[int, tuple[float, float, float, float]] = {}
    n_data = 0
    for line_no, ln in enumerate(raw_lines[1:], start=2):
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        p = s.split()
        if len(p) != 9:
            return None, False, f"shear_malformed_cols:line_{line_no}"
        try:
            st = _parse_strict_int_tok(p[0])
            t_us, ux, uz = float(p[1]), float(p[2]), float(p[3])
            fx_t, fz_t = float(p[4]), float(p[5])
            fx_b, fz_b, ke = float(p[6]), float(p[7]), float(p[8])
        except ValueError:
            return None, False, f"shear_non_numeric:line_{line_no}"
        if not all(math.isfinite(v) for v in (t_us, ux, uz, fx_t, fz_t, fx_b, fz_b, ke)):
            return None, False, f"shear_nonfinite:line_{line_no}"
        expected_st = n_data * SHEAR_PRINT_EVERY
        if st != expected_st:
            return None, False, f"shear_step_cadence_mismatch:row_{n_data}_got_{st}_exp_{expected_st}"
        if abs(t_us - st * SHEAR_DT_US) > 1e-4:
            return None, False, f"shear_time_mismatch:step_{st}"
        if abs(ux - vx_expected * st * SHEAR_DT_US) > 2e-4:
            return None, False, f"shear_ux_kinematic_mismatch:step_{st}"
        if mode_tag == "mix45" and abs(uz - vx_expected * st * SHEAR_DT_US) > 2e-4:
            return None, False, f"shear_mix45_uz_kinematic_mismatch:step_{st}"
        row_t = (st, t_us, ux, uz, fx_t, fz_t)
        if first_row is None:
            first_row = row_t
        last_row = row_t
        if st > 0 and st % SHEAR_CHUNK_STEPS == 0:
            chunk_rows[st] = (ux, uz, fx_t, fz_t)
        n_data += 1

    if first_row is None or last_row is None or n_data < 5:
        return None, False, "shear_too_few_rows"

    last_st, _, last_ux, last_uz, last_fx, last_fz = last_row

    if mode_tag == "mode2_freez":
        expected_total_steps = int(math.ceil(max_disp / (v_pull * SHEAR_DT_US)))
        if last_st != expected_total_steps:
            return None, False, f"b1_incomplete_stroke_steps:got_{last_st}_exp_{expected_total_steps}"
        if abs(last_ux - max_disp) > 1e-4:
            return None, False, f"b1_incomplete_stroke_ux:got_{last_ux:.6f}_exp_{max_disp:.6f}"
        completion_mode = "FULL_STROKE_COMPLETE"
    elif mode_tag == "mix45":
        vx = vx_expected
        max_chunks = int(math.ceil(max_disp / (v_pull * SHEAR_CHUNK_STEPS * SHEAR_DT_US)))
        cap_steps = max_chunks * SHEAR_CHUNK_STEPS
        if last_st <= 0 or last_st % SHEAR_CHUNK_STEPS != 0 or last_st > cap_steps:
            return None, False, f"b1_mix45_invalid_end_step:{last_st}_cap_{cap_steps}"
        exp_ux_end = vx * last_st * SHEAR_DT_US
        if abs(last_ux - exp_ux_end) > 2e-4:
            return None, False, f"b1_mix45_ux_kinematic_mismatch:got_{last_ux:.6f}_exp_{exp_ux_end:.6f}"
        if abs(last_uz - exp_ux_end) > 2e-3:
            return None, False, f"b1_mix45_uz_kinematic_mismatch:got_{last_uz:.6f}_exp_{exp_ux_end:.6f}"
        # Simulate exact LAMMPS mix45 early-stop state machine across all chunk boundaries
        f_stop = 10.0 if branch == "mold" else 5.0
        peak_thr = 150.0 if branch == "mold" else 40.0
        peak_seen = 0
        zero_streak = 0
        triggered_step: int | None = None
        for cst in range(SHEAR_CHUNK_STEPS, last_st + 1, SHEAR_CHUNK_STEPS):
            ux_c, uz_c, fx_c, fz_c = chunk_rows[cst]
            ftot = math.hypot(fx_c, fz_c)
            utot = math.hypot(ux_c, uz_c)
            if ftot > peak_thr:
                peak_seen = 1
            if peak_seen == 1 and utot >= 0.25 and ftot < f_stop:
                zero_streak += 1
            else:
                zero_streak = 0
            if zero_streak >= 2:
                triggered_step = cst
                break
        if last_st == cap_steps:
            if triggered_step is not None and triggered_step < cap_steps:
                return None, False, f"b1_mix45_continued_past_early_stop:{triggered_step}<{cap_steps}"
            completion_mode = "REACHED_MAX_DISP_CAP"
        else:
            if triggered_step != last_st:
                return None, False, f"b1_mix45_premature_stop_without_predicate:last={last_st}_trig={triggered_step}"
            completion_mode = "EARLY_STOP_PREDICATE_MET"
    else:
        return None, False, f"b1_unsupported_mode:{mode_tag}"

    # W23-04: ALL 4 STATE_DONE markers (ux, uz, Fx, Fz) MUST match the exact final trace row!
    if st_done is not None:
        if abs(last_ux - st_done["ux"]) > 2e-4:
            return None, False, f"b1_state_done_ux_mismatch:trace={last_ux}_done={st_done['ux']}"
        if abs(last_uz - st_done["uz"]) > 2e-4:
            return None, False, f"b1_state_done_uz_mismatch:trace={last_uz}_done={st_done['uz']}"
        if abs(last_fx - st_done["Fx"]) > max(1e-2, 1e-4 * abs(last_fx)):
            return None, False, f"b1_state_done_Fx_mismatch:trace={last_fx}_done={st_done['Fx']}"
        if abs(last_fz - st_done["Fz"]) > max(1e-2, 1e-4 * abs(last_fz)):
            return None, False, f"b1_state_done_Fz_mismatch:trace={last_fz}_done={st_done['Fz']}"

    return (
        {
            "completion_mode": completion_mode,
            "last_step": last_st,
            "n_rows": n_data,
            "last_ux_um": last_ux,
            "last_uz_um": last_uz,
            "last_Fx_top_nN": last_fx,
            "last_Fz_top_nN": last_fz,
        },
        True,
        "ok",
    )


# ---------------------------------------------------------------------------
# LAMMPS Binary Qualification (0 production steps, W23-09)
# ---------------------------------------------------------------------------
def _parse_qual_bonds_marker_strict(stdout_text: str) -> tuple[int | None, bool, str]:
    """Strictly parse STATE_QUAL_BONDS nb=<exact_nonneg_int> (W23-09; rejects nb=10 vs 1, duplicates, garbage)."""
    found: int | None = None
    for raw_ln in stdout_text.splitlines():
        s = raw_ln.strip()
        if not s:
            continue
        parts = s.split()
        if parts[0] != "STATE_QUAL_BONDS":
            continue
        nb_toks = [tok[3:] for tok in parts[1:] if tok.startswith("nb=")]
        if len(nb_toks) != 1:
            return None, False, "invalid_qual_marker_token_count"
        val, ok, rsn = s6b._parse_strict_nonneg_int_value(nb_toks[0])
        if not ok or val is None:
            return None, False, f"invalid_qual_marker_val:{rsn}"
        if found is not None and found != val:
            return None, False, "conflicting_qual_marker"
        found = val
    if found is None:
        return None, False, "missing_STATE_QUAL_BONDS"
    return found, True, "ok"


def qualify_lammps_binary(lmp_bin: str) -> dict[str, Any]:
    """Qualify lmp_serial binary with a 0-step 5-atom check (non-degenerate 3-atom rigid/nve + bpm/rotational, W23-09)."""
    resolved = shutil.which(lmp_bin) or lmp_bin
    bin_path = Path(resolved)
    if not bin_path.is_file():
        raise RuntimeError(f"LAMMPS binary not found: {lmp_bin} (resolved={resolved})")
    bin_sha = _sha256_file(bin_path)

    help_proc = subprocess.run([str(bin_path), "-help"], capture_output=True, text=True, timeout=30)
    help_text = (help_proc.stdout or "") + "\n" + (help_proc.stderr or "")
    first_lines = [ln.strip() for ln in help_text.splitlines() if ln.strip()]
    version_line = next((ln for ln in first_lines if "LAMMPS" in ln), first_lines[0] if first_lines else "UNKNOWN")

    data_txt = """LAMMPS qualification 5-atom bpm/sphere + 3-atom non-degenerate rigid data

5 atoms
1 bonds
1 atom types
1 bond types

0.0 2.0 xlo xhi
0.0 2.0 ylo yhi
-0.25 4.0 zlo zhi

Atoms # bpm/sphere

1 1 1 0.25 1.60 0.50 0.50 0.50
2 1 1 0.25 1.60 0.75 0.50 0.50
3 2 1 0.25 1.60 0.50 0.50 1.50
4 2 1 0.25 1.60 0.80 0.50 1.50
5 2 1 0.25 1.60 0.65 0.76 1.50

Bonds

1 1 1 2
"""
    in_txt = """units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data qual.data extra/bond/per/atom 4 extra/special/per/atom 8
set group all quat 1 0 0 0

pair_style granular
pair_coeff 1 1 jkr 2.0e7 1.8e5 0.30 166.0 tangential mindlin NULL 1.0 0.30 damping viscoelastic
bond_style bpm/rotational overlay/pair yes smooth no frame particle break yes
bond_coeff 1 1.9635e7 2.6432e6 2.0650e4 2.6845e4 1.23e5 6.0e4 3.8e3 3.8e3 180.0 65.0 0.47 0.53

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

group g_bot id 1
group g_free id 2
group g_top id 3 4 5

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix f_bot g_bot move linear 0.0 0.0 0.0
fix f_free g_free nve/bpm/sphere
fix f_rig g_top rigid/nve single force 1 off off on torque 1 off off off

compute bprop all property/local btype batom1 batom2
dump db_q all local 1 bonds_qual.dump index c_bprop[1] c_bprop[2] c_bprop[3]
timestep 5.0e-6
run 0
undump db_q
variable nb_q equal $(bonds)
print "STATE_QUAL_BONDS nb=${nb_q}"
"""
    with tempfile.TemporaryDirectory(prefix="wad_lmp_qual_") as td:
        tdir = Path(td)
        (tdir / "qual.data").write_text(data_txt, encoding="utf-8", newline="\n")
        (tdir / "in.qual").write_text(in_txt, encoding="utf-8", newline="\n")
        proc = subprocess.run(
            [str(bin_path), "-log", "none", "-in", "in.qual"],
            cwd=td,
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"LAMMPS qualification failed (rc={proc.returncode}):\n"
                f"STDOUT:\n{proc.stdout[-1500:]}\nSTDERR:\n{proc.stderr[-1500:]}"
            )
        bonds, ok, rsn = s6b.try_parse_bond_dump(tdir / "bonds_qual.dump")
        if not ok or bonds is None or len(bonds) != 1:
            raise RuntimeError(f"LAMMPS qualification bond dump failed: ok={ok} rsn={rsn} bonds={bonds}")
        nb_marker, ok_m, rsn_m = _parse_qual_bonds_marker_strict(proc.stdout)
        if not ok_m or nb_marker != len(bonds):
            raise RuntimeError(
                f"LAMMPS qualification STATE_QUAL_BONDS mismatch: ok={ok_m} rsn={rsn_m} marker={nb_marker} dump={len(bonds)}"
            )

    return {
        "qualified": True,
        "lammps_bin": str(bin_path),
        "lammps_bin_sha256": bin_sha,
        "lammps_version": version_line,
        "non_degenerate_rigid_atoms": 3,
        "qual_bond_count": len(bonds),
        "styles_verified": [
            "units_micro",
            "atom_style_bpm_sphere",
            "pair_style_granular_jkr_mindlin",
            "bond_style_bpm_rotational_break_yes",
            "fix_wall_gran_hertz_material",
            "fix_nve_bpm_sphere",
            "fix_rigid_nve_freez_3atom_nondegenerate",
            "compute_property_local_bprop",
        ],
        "production_steps_run": 0,
    }


# ---------------------------------------------------------------------------
# Complete Independent Arm Bundle Verifier (Resume & ANALYZE_ONLY)
# ---------------------------------------------------------------------------
def _safe_relpath_under(root: Path, rel: str) -> Path | None:
    if not rel or os.path.isabs(rel) or ".." in Path(rel).parts:
        return None
    p = (root / rel).resolve()
    try:
        p.relative_to(root.resolve())
    except ValueError:
        return None
    return p


def _float_close(a: Any, b: Any, tol: float) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return False
    if a is None or b is None:
        return a is None and b is None
    try:
        fa, fb = float(a), float(b)
    except (TypeError, ValueError):
        return False
    return math.isfinite(fa) and math.isfinite(fb) and abs(fa - fb) <= tol


def verify_arm_bundle(
    arm_dir: Path,
    spec: dict[str, Any],
    expected_spec_sha256: str,
    expected_nw_sha256: str | None = None,
    nw_cache_error: str | None = None,
    expected_lammps_bin_sha256: str | None = None,
    nw_lammps_bin_sha256: str | None = None,
    expected_nw_geom_sha256: str | None = None,
    expected_pack_version: str | None = None,
) -> tuple[bool, list[str], dict[str, Any] | None, dict[str, Any]]:
    """Fail-closed full verification of one archived arm directory against raw files on disk.

    expected_pack_version (default PACK_VERSION) lets refinalize-preserved verify receipts against the
    SOURCE run identity (its pack_version + spec_sha256) while using the current (W23-02b) raw verifier.
    """
    _ensure_standard_radii()
    cid = spec["case_id"]
    track_id = spec["track_id"]
    reasons: list[str] = []
    diag: dict[str, Any] = {"case_id": cid, "track_id": track_id, "arm_dir": str(arm_dir)}

    receipt_path = arm_dir / "receipt.json"
    if not receipt_path.is_file():
        return False, ["missing_receipt_json"], None, diag
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, [f"corrupt_receipt_json:{exc}"], None, diag
    if not isinstance(receipt, dict):
        return False, ["receipt_not_dict"], None, diag

    # 1) Core identity, immutable spec_sha256, engine SHA, nw_cache binding, and spec-echoed metadata parity
    if receipt.get("pack_version") != (expected_pack_version if expected_pack_version is not None else PACK_VERSION):
        reasons.append("pack_version_mismatch")
    if receipt.get("case_id") != cid:
        reasons.append("case_id_mismatch")
    if receipt.get("track_id") != track_id:
        reasons.append("track_id_mismatch")
    if receipt.get("spec_sha256") != expected_spec_sha256:
        reasons.append("spec_sha256_mismatch")
    if receipt.get("seed") != int(spec["seed"]):
        reasons.append("seed_mismatch")
    if receipt.get("grip_method") != spec["grip_method"]:
        reasons.append("grip_method_mismatch")
    if receipt.get("min_ngrip") != int(spec["min_ngrip"]):
        reasons.append("min_ngrip_mismatch")
    if receipt.get("study_status") != spec["study_status"]:
        reasons.append("study_status_mismatch")
    if not _float_close(receipt.get("P_form_MPa"), float(spec["P_form_MPa"]), 1e-9):
        reasons.append("P_form_MPa_mismatch")
    if not _float_close(receipt.get("P_oper_MPa"), float(spec["P_oper_MPa"]), 1e-9):
        reasons.append("P_oper_MPa_mismatch")
    if not _float_close(receipt.get("velocity_mps"), float(spec["velocity_mps"]), 1e-9):
        reasons.append("velocity_mps_mismatch")

    # W23-06 & R3-02: bind full 64-hex engine binary SHA-256 on resume & reject empty/invalid binary identity
    rec_lmp_sha = receipt.get("lammps_bin_sha256")
    if not _is_valid_full_sha256(rec_lmp_sha):
        reasons.append("missing_or_invalid_lammps_bin_sha256")
    elif expected_lammps_bin_sha256 is not None and rec_lmp_sha != expected_lammps_bin_sha256:
        reasons.append("lammps_bin_sha256_mismatch")
        diag["prior_lammps_bin_sha256"] = rec_lmp_sha

    if track_id in (TRACK_7C, TRACK_6C):
        if not _float_close(receipt.get("P_fab_target_MPa"), float(spec["P_form_MPa"]), 1e-9):
            reasons.append("P_fab_target_MPa_mismatch")
        if not _float_close(receipt.get("max_disp_limit_um"), float(spec["max_disp_um"]), 1e-9):
            reasons.append("max_disp_limit_um_mismatch")
        if not _float_close(receipt.get("P_unload_nominal_MPa"), 0.0, 1e-9):
            reasons.append("P_unload_nominal_MPa_mismatch")
        if track_id == TRACK_6C:
            if receipt.get("condition_tag") != spec["condition_tag"]:
                reasons.append("condition_tag_mismatch")
            if not _float_close(receipt.get("type1_thresh_scale"), float(spec["type1_thresh_scale"]), 1e-9):
                reasons.append("type1_thresh_scale_mismatch")
            if not _float_close(receipt.get("type2_thresh_scale"), float(spec["type2_thresh_scale"]), 1e-9):
                reasons.append("type2_thresh_scale_mismatch")
    else:
        if receipt.get("shear_mode") != spec["shear_mode"]:
            reasons.append("shear_mode_mismatch")
        if not _float_close(receipt.get("max_disp_um"), float(spec["max_disp_um"]), 1e-9):
            reasons.append("max_disp_um_mismatch")

    # W23-05 & R2-D: mandatory settled nonwoven cache file + canonical geometry binding for TRACK_7C & TRACK_8B1
    if track_id in (TRACK_7C, TRACK_8B1):
        if nw_cache_error is not None:
            reasons.append(f"nw_cache_invalid:{nw_cache_error}")
        elif expected_nw_sha256 is None:
            reasons.append(f"missing_nw_cache:s{int(spec['seed'])}")
        elif receipt.get("nw_settled_sha256") != expected_nw_sha256:
            reasons.append("nw_settled_sha256_mismatch")
        if expected_nw_geom_sha256 is not None and receipt.get("nw_settled_geom_sha256") != expected_nw_geom_sha256:
            reasons.append("nw_settled_geom_sha256_mismatch")
        if int(spec["seed"]) == 101:
            if receipt.get("nw_settled_sha256") != CANONICAL_NW_S101_SHA256:
                reasons.append("s101_nw_settled_sha256_not_canonical")
            if receipt.get("nw_settled_geom_sha256") != CANONICAL_NW_S101_GEOM_SHA256:
                reasons.append("s101_nw_settled_geom_sha256_not_canonical")
        else:
            if receipt.get("nw_settled_sha256") == CANONICAL_NW_S101_SHA256:
                reasons.append("non_s101_nw_settled_sha256_collides_with_s101")
            if receipt.get("nw_settled_geom_sha256") == CANONICAL_NW_S101_GEOM_SHA256:
                reasons.append("non_s101_nw_settled_geom_sha256_collides_with_s101")
            if not _is_valid_full_sha256(receipt.get("nw_settled_geom_sha256")):
                reasons.append("missing_or_invalid_nw_settled_geom_sha256")
        if int(spec["seed"]) != 101:
            if not _is_valid_full_sha256(nw_lammps_bin_sha256):
                reasons.append("missing_or_invalid_nw_cache_lammps_bin_sha256")
            elif _is_valid_full_sha256(rec_lmp_sha) and rec_lmp_sha != nw_lammps_bin_sha256:
                reasons.append("nw_cache_vs_arm_lammps_bin_mismatch")

    for sk, sv in SCOPE_LABELS.items():
        if receipt.get(sk) != sv:
            reasons.append(f"scope_label_mismatch:{sk}")

    # 2) Verify artifact_sha256s manifest covers all required files and matches disk bytes
    art_map = receipt.get("artifact_sha256s")
    if not isinstance(art_map, dict) or not art_map:
        reasons.append("missing_artifact_sha256s")
        art_map = {}

    if track_id == TRACK_7C:
        req_files = [
            "engine_state_markers.txt",
            f"pull_trace_{cid}.txt",
            f"peel_curve_{cid}.csv",
            f"atoms_key_endpoints_{cid}.dump",
            f"contacts_raw/pairs_peak_comp_{cid}.dump",
            f"contacts_raw/pairs_step0_{cid}.dump",
            f"contacts_raw/pairs_end_{cid}.dump",
        ]
    elif track_id == TRACK_6C:
        req_files = [
            "engine_state_markers.txt",
            f"pull_trace_{cid}.txt",
            f"peel_curve_{cid}.csv",
            f"atoms_key_endpoints_{cid}.dump",
            f"contacts_raw/pairs_peak_comp_{cid}.dump",
            f"contacts_raw/pairs_step0_{cid}.dump",
            f"contacts_raw/pairs_end_{cid}.dump",
            *[f"bonds_raw/bonds_{st}.dump" for st in s6b.STAGE_ORDER],
        ]
    else:
        req_files = [
            "engine_state_markers.txt",
            f"shear_trace_{cid}.txt",
        ]

    for rel in req_files:
        if rel not in art_map:
            reasons.append(f"artifact_manifest_missing:{rel}")
        fp = _safe_relpath_under(arm_dir, rel)
        if fp is None or not fp.is_file():
            reasons.append(f"missing_required_file:{rel}")

    for rel, exp_h in art_map.items():
        fp = _safe_relpath_under(arm_dir, str(rel))
        if fp is None or not fp.is_file():
            reasons.append(f"artifact_file_missing:{rel}")
            continue
        if not _is_valid_full_sha256(exp_h):
            reasons.append(f"invalid_artifact_sha256:{rel}")
            continue
        if _sha256_file(fp) != exp_h:
            reasons.append(f"artifact_sha256_mismatch:{rel}")

    marker_path = arm_dir / "engine_state_markers.txt"
    marker_text = marker_path.read_text(encoding="utf-8") if marker_path.is_file() else ""

    # 3) Track-specific direct raw recomputation parity (catches receipt+hash co-tampering!)
    ptbl = s2.build_pair_table_custom(
        W_cc=float(spec["W_CC_Jm2"]),
        W_agc=float(spec["W_AgC_Jm2"]),
        E_cb_gpa=float(spec["E_CB_GPa"]),
        E_cnf_gpa=float(spec["E_CNF_GPa"]),
    )
    A_app_um2 = 4.0

    if track_id in (TRACK_7C, TRACK_6C):
        st_form, ok_f, rsn_f = parse_state_kv_strict(marker_text, "STATE_FORM", ("Ptop", "Pbot"))
        if not ok_f or st_form is None:
            reasons.append(f"state_form_invalid:{rsn_f}")
        else:
            p_act = 0.5 * (st_form["Ptop"] + st_form["Pbot"])
            if not _float_close(receipt.get("P_fab_actual_MPa"), p_act, 1e-3):
                reasons.append("P_fab_actual_MPa_mismatch")
            if not _float_close(receipt.get("Ptop_form_MPa"), st_form["Ptop"], 1e-3):
                reasons.append("Ptop_form_MPa_mismatch")
            if not _float_close(receipt.get("Pbot_form_MPa"), st_form["Pbot"], 1e-3):
                reasons.append("Pbot_form_MPa_mismatch")
            if not _float_close(receipt.get("P_form_achieved_MPa"), round(p_act, 3), 2e-3):
                reasons.append("P_form_achieved_MPa_mismatch")

        if track_id == TRACK_6C:
            st_oper, ok_o, rsn_o = parse_state_kv_strict(marker_text, "STATE_OPER", ("Ptop", "Pbot"))
            if not ok_o or st_oper is None:
                reasons.append(f"state_oper_invalid:{rsn_o}")
            else:
                p_op_act = 0.5 * (st_oper["Ptop"] + st_oper["Pbot"])
                if not _float_close(receipt.get("P_oper_achieved_MPa"), round(p_op_act, 3), 2e-3):
                    reasons.append("P_oper_achieved_MPa_mismatch")

        st_zero, ok_z, rsn_z = parse_state_kv_strict(marker_text, "STATE_ZERO", ("Pbot", "ke"))
        if not ok_z or st_zero is None:
            reasons.append(f"state_zero_invalid:{rsn_z}")
        else:
            if not _float_close(receipt.get("Pbot_after_unload_MPa"), st_zero["Pbot"], 1e-4):
                reasons.append("Pbot_after_unload_MPa_mismatch")
            if not _float_close(receipt.get("ke_after_unload"), st_zero["ke"], 1e-4):
                reasons.append("ke_after_unload_mismatch")

        grip_info, ok_g, rsn_g = parse_state_grip_strict(marker_text, require_p95=bool(spec["p95_grip"]))
        if not ok_g or grip_info is None:
            reasons.append(f"state_grip_invalid:{rsn_g}")
        else:
            ng = int(grip_info["n_top_grip"])
            if ng < int(spec["min_ngrip"]):
                reasons.append(f"ngrip_below_min:{ng}<{spec['min_ngrip']}")
            if receipt.get("n_top_grip") != ng:
                reasons.append("n_top_grip_mismatch")
            if spec["p95_grip"]:
                for gk in ("z_p95_eq_um", "z_raw_max_eq_um", "z_grip_cut_um", "z_grip_hi_um"):
                    if not _float_close(receipt.get(gk), grip_info.get(gk), 1e-5):
                        reasons.append(f"grip_field_mismatch:{gk}")

        peel_params = get_peel_stop_params(spec, A_app_um2=A_app_um2)
        recomp, ok_r, rsn_r = recompute_peel_metrics_from_raw(
            arm_dir / f"pull_trace_{cid}.txt",
            arm_dir / f"peel_curve_{cid}.csv",
            arm_dir / f"atoms_key_endpoints_{cid}.dump",
            arm_dir / f"contacts_raw/pairs_step0_{cid}.dump",
            arm_dir / f"contacts_raw/pairs_end_{cid}.dump",
            A_app_um2,
            ptbl,
            expected_atom_counts=spec["expected_atom_counts"],
            peel_stop_params=peel_params,
        )
        if not ok_r or recomp is None:
            reasons.append(f"raw_peel_recomp_fail:{rsn_r}")
        else:
            diag["recomputed_peel"] = recomp
            for ik in (
                "trace_rows_dedup",
                "raw_trace_rows",
                "raw_trace_exact_dup_steps",
                "raw_trace_tolerant_dup_steps",
                "raw_trace_conflicting_dup_steps",
                "trace_boundary_dup_rule",
                "trace_boundary_dup_kept_line",
                "trace_boundary_dup_stats",
                "csv_dup_steps",
                "n_contacts_interlayer_start",
                "n_contacts_interlayer_end",
                "endpoint_atoms_step0",
                "endpoint_atoms_step1",
                "endpoint_atoms_count",
                "peel_completion_mode",
                "peel_last_step",
            ):
                if receipt.get(ik) != recomp[ik]:
                    reasons.append(f"{ik}_mismatch")
            if receipt.get("truncated") is not recomp["truncated"]:
                reasons.append("truncated_flag_mismatch")
            if receipt.get("break_location") != recomp["break_location"]:
                reasons.append("break_location_mismatch")
            # R2-B: ZERO-tolerance exact parity on raw scoring inputs (blocks 1-ULP receipt tampering!)
            if receipt.get("F_top_max_nN_raw_str") != recomp["F_top_max_nN_raw_str"]:
                reasons.append("raw_peel_exact_field_mismatch:F_top_max_nN_raw_str")
            for ek in ("A_app_um2_exact", "F_top_max_nN_exact", "sigma_max_MPa_exact"):
                rv_e = receipt.get(ek)
                if isinstance(rv_e, bool) or not isinstance(rv_e, (int, float)) or float(rv_e) != float(recomp[ek]):
                    reasons.append(f"raw_peel_exact_field_mismatch:{ek}")
            for fk, tol in (
                ("sigma_max_MPa", 2e-5),
                ("end_sigma_MPa", 2e-5),
                ("closing_stress_pct", 2e-4),
                ("final_disp_grip_um", 2e-5),
                ("G_dem_J_m2", 2e-5),
                ("G_dem_grip_J_m2", 2e-5),
                ("action_reaction_diff_peak_pct", 2e-3),
                ("frac_agc_moved_up", 2e-4),
                ("frac_agc_moved_up_exact", 2e-6),
                ("frac_cnf_stayed_bot", 2e-4),
                ("frac_cnf_stayed_bot_exact", 2e-6),
                ("interfacial_contact_loss_frac", 2e-6),
            ):
                if not _float_close(receipt.get(fk), recomp.get(fk), tol):
                    reasons.append(f"raw_peel_field_mismatch:{fk}")

        # Exact dR peak & step0 contact audit parity
        for tag_c, rec_key in (("peak_comp", "exact_dR_peak_comp"), ("step0", "exact_dR_step0")):
            cp = arm_dir / f"contacts_raw/pairs_{tag_c}_{cid}.dump"
            if cp.is_file():
                try:
                    c_live = s6b.compute_exact_contact_metrics(cp, A_app_um2, ptbl)
                except Exception as exc:
                    reasons.append(f"contact_recomp_error:{tag_c}:{exc}")
                    continue
                rec_c = receipt.get(rec_key)
                if not isinstance(rec_c, dict):
                    reasons.append(f"missing_receipt_{rec_key}")
                else:
                    for ck in ("n_active_all", "n_inter"):
                        if rec_c.get(ck) != c_live.get(ck):
                            reasons.append(f"{rec_key}_{ck}_mismatch")
                    for ck in ("A_real_over_A_app_exact_dR", "p95_delta_over_R_all", "max_delta_over_R_all"):
                        if not _float_close(rec_c.get(ck), c_live.get(ck), 2e-5):
                            reasons.append(f"{rec_key}_{ck}_mismatch")
                if tag_c == "step0":
                    if not _float_close(receipt.get("contact_area_ratio_start"), c_live["A_real_over_A_app_exact_dR"], 2e-5):
                        reasons.append("contact_area_ratio_start_mismatch")

        # Track 6C strict 5-stage bond dump & independent engine STATE_BONDS_* verification (R2-6B03)
        if track_id == TRACK_6C:
            bdir = arm_dir / "bonds_raw"
            live_markers = s6b.parse_bond_engine_markers(marker_text)
            live_bond_audit = s6b.analyze_bond_stages(bdir, live_markers)
            live_bond_stats = s6b.derive_vgcf_bond_stats_from_audit(live_bond_audit)
            diag["live_bond_stage_type_audit"] = live_bond_audit
            diag["live_vgcf_bond_stats"] = live_bond_stats

            for st in s6b.STAGE_ORDER:
                sc = live_bond_audit["stages"][st]
                if sc.get("dump_file_present") is not True:
                    reasons.append(f"missing_bond_dump:{st}")
                elif sc.get("dump_parse_ok") is not True:
                    reasons.append(f"invalid_bond_dump:{st}:{sc.get('dump_parse_reason')}")
                if sc.get("engine_marker_present") is not True:
                    reasons.append(f"missing_engine_marker:STATE_BONDS_{st.upper()}")
                elif sc.get("engine_marker_valid") is not True:
                    reasons.append(f"invalid_engine_marker:STATE_BONDS_{st.upper()}:{sc.get('engine_marker_reason')}")
                if sc.get("dump_matches_lammps") is not True:
                    reasons.append(f"bond_dump_vs_marker_unverified_or_mismatch:{st}:{sc.get('verification_scope')}")

            exp_init = spec["expected_init_bonds"]
            st_init = live_bond_audit["stages"]["init"]
            if st_init.get("total") != exp_init["total"] or st_init.get("type1_intra") != exp_init["type1_intra"] or st_init.get("type2_cross") != exp_init["type2_cross"]:
                reasons.append("bond_init_counts_mismatch_prereg")

            for tr_name, tr_val in live_bond_audit["transitions"].items():
                if tr_val.get("gained_unexpected") not in (0,):
                    reasons.append(f"bond_transition_invalid_or_gained:{tr_name}")

            if receipt.get("bond_stage_type_audit") != live_bond_audit:
                reasons.append("receipt_bond_stage_type_audit_mismatch")
            if receipt.get("vgcf_bond_stats") != live_bond_stats:
                reasons.append("receipt_vgcf_bond_stats_mismatch")

    elif track_id == TRACK_8B1:
        if receipt.get("study_status") != "EXPLORATORY_POST_STRUCTURAL_HOLD":
            reasons.append("b1_study_status_violation")
        if receipt.get("prereg_b1_disposition") != "STRUCTURAL_HOLD_FINAL":
            reasons.append("b1_prereg_disposition_violation")
        st_b1_form, ok_bf, rsn_bf = parse_state_kv_strict(marker_text, "STATE_FORM", ("Ptop", "Pbot"))
        st_b1_oper, ok_bo, rsn_bo = parse_state_kv_strict(marker_text, "STATE_OPER", ("Ptop", "Pbot"))
        st_b1_zero, ok_bz, rsn_bz = parse_state_kv_strict(marker_text, "STATE_ZERO", ("Pbot", "ke"))
        st_b1_done, ok_bd, rsn_bd = parse_state_kv_strict(marker_text, "STATE_DONE", ("ux", "uz", "Fx", "Fz"))
        for mk, ok_m, rsn_m in (
            ("STATE_FORM", ok_bf, rsn_bf),
            ("STATE_OPER", ok_bo, rsn_bo),
            ("STATE_ZERO", ok_bz, rsn_bz),
            ("STATE_DONE", ok_bd, rsn_bd),
        ):
            if not ok_m:
                reasons.append(f"b1_marker_invalid:{mk}:{rsn_m}")
        if ok_bf and st_b1_form is not None:
            if not _float_close(receipt.get("P_form_achieved_MPa"), round(0.5 * (st_b1_form["Ptop"] + st_b1_form["Pbot"]), 3), 2e-3):
                reasons.append("b1_P_form_achieved_MPa_mismatch")
        if ok_bo and st_b1_oper is not None:
            if not _float_close(receipt.get("P_oper_achieved_MPa"), round(0.5 * (st_b1_oper["Ptop"] + st_b1_oper["Pbot"]), 3), 2e-3):
                reasons.append("b1_P_oper_achieved_MPa_mismatch")
        if ok_bz and st_b1_zero is not None:
            if not _float_close(receipt.get("Pbot_after_unload_MPa"), round(st_b1_zero["Pbot"], 6), 1e-4):
                reasons.append("b1_Pbot_after_unload_MPa_mismatch")
        if ok_bd and st_b1_done is not None:
            for dk, rv_k in (
                ("ux", "state_done_ux_um"),
                ("uz", "state_done_uz_um"),
                ("Fx", "state_done_Fx_nN"),
                ("Fz", "state_done_Fz_nN"),
            ):
                if not _float_close(receipt.get(rv_k), st_b1_done[dk], max(1e-4, 1e-5 * abs(st_b1_done[dk]))):
                    reasons.append(f"b1_{rv_k}_mismatch")

        grip_info, ok_g, rsn_g = parse_state_grip_strict(marker_text, require_p95=True)
        if not ok_g or grip_info is None:
            reasons.append(f"state_grip_invalid:{rsn_g}")
        else:
            ng = int(grip_info["n_top_grip"])
            if ng < int(spec["min_ngrip"]):
                reasons.append(f"ngrip_below_min:{ng}<{spec['min_ngrip']}")
            if receipt.get("n_top_grip") != ng:
                reasons.append("n_top_grip_mismatch")
            for gk in ("z_p95_eq_um", "z_raw_max_eq_um", "z_grip_cut_um", "z_grip_hi_um"):
                if not _float_close(receipt.get(gk), grip_info.get(gk), 1e-5):
                    reasons.append(f"grip_field_mismatch:{gk}")

        trace_p = arm_dir / f"shear_trace_{cid}.txt"
        if trace_p.is_file():
            # W23-04: strict cadence, registered stroke/early-stop, and all 4 STATE_DONE values
            s_chk, ok_sc, rsn_sc = verify_8b1_shear_trace_strict(trace_p, spec, st_b1_done if ok_bd else None)
            if not ok_sc or s_chk is None:
                reasons.append(f"b1_stroke_or_endpoint_fail:{rsn_sc}")
            else:
                if receipt.get("b1_completion_mode") != s_chk["completion_mode"]:
                    reasons.append("b1_completion_mode_mismatch")
                if receipt.get("b1_last_step") != s_chk["last_step"]:
                    reasons.append("b1_last_step_mismatch")
            try:
                live_m = s8.parse_shear_trace(trace_p, A_app_um2, spec["shear_mode"])
            except Exception as exc:
                reasons.append(f"shear_trace_parse_error:{exc}")
            else:
                diag["recomputed_shear"] = live_m
                if live_m.get("dup_steps", -1) != 0:
                    reasons.append("shear_dup_steps_nonzero")
                if live_m.get("has_nonfinite") is not False:
                    reasons.append("shear_has_nonfinite")
                if live_m.get("has_malformed") is not False:
                    reasons.append("shear_has_malformed")
                for mk, mv in live_m.items():
                    rv = receipt.get(mk)
                    if isinstance(mv, float):
                        if not _float_close(rv, mv, 1e-6):
                            reasons.append(f"shear_metric_mismatch:{mk}")
                    elif rv != mv:
                        reasons.append(f"shear_metric_mismatch:{mk}")

    ok_all = len(reasons) == 0
    if ok_all:
        verified_out = dict(receipt)
        # R2-B: always forward live-recomputed raw force/area directly into evaluators (never trust receipt float alone)
        if track_id in (TRACK_7C, TRACK_6C) and "recomputed_peel" in diag:
            rp = diag["recomputed_peel"]
            verified_out["F_top_max_nN_raw_str"] = rp["F_top_max_nN_raw_str"]
            verified_out["F_top_max_nN_exact"] = rp["F_top_max_nN_exact"]
            verified_out["A_app_um2_exact"] = rp["A_app_um2_exact"]
            verified_out["sigma_max_MPa_exact"] = rp["sigma_max_MPa_exact"]
        return True, reasons, verified_out, diag
    return False, reasons, None, diag


# ---------------------------------------------------------------------------
# Track-Separated Evaluators (ZERO Cross-Track Pairing!)
# ---------------------------------------------------------------------------
def classify_7c_arm_c01(rec: dict[str, Any]) -> dict[str, Any]:
    """Classify one verified 7C arm with explicit validity, grey-zone, and continuous observables."""
    p_tgt = float(rec["P_fab_target_MPa"])
    p_act = float(rec["P_fab_actual_MPa"])
    rel_err = abs(p_act - p_tgt) / max(p_tgt, 1e-12)
    abs_err = abs(p_act - p_tgt)
    f_up = float(rec["frac_agc_moved_up_exact"])
    f_cnf = float(rec["frac_cnf_stayed_bot_exact"])
    inter_lost = float(rec["interfacial_contact_loss_frac"])
    brk = str(rec["break_location"])
    ngrip = int(rec["n_top_grip"])
    trunc = bool(rec["truncated"])
    sig_max = float(rec["sigma_max_MPa"])

    invalid_reasons: list[str] = []
    if ngrip < 300:
        invalid_reasons.append(f"ngrip_lt_300:{ngrip}")
    if trunc:
        invalid_reasons.append("truncated")
    if sig_max <= 0.0:
        invalid_reasons.append("nonpositive_sigma_max")
    if not math.isfinite(p_act) or rel_err > P_FAB_REL_TOL + BOUNDARY_EPS or abs_err > P_FAB_ABS_TOL_MPA + BOUNDARY_EPS:
        invalid_reasons.append(f"pressure_out_of_tol:act={p_act:.4f}_tgt={p_tgt:.1f}")
    if int(rec.get("dup_steps", 0)) != 0 or int(rec.get("nonfinite_count", 0)) != 0:
        invalid_reasons.append("curve_qc_nonzero")
    arm_valid = len(invalid_reasons) == 0

    # Strict C-01 class with explicit [0.78, 0.82] grey zone around 0.80
    if f_cnf < 0.80 - BOUNDARY_EPS:
        strict_cls = "OTHER_OR_VGCF_FAILURE"
    elif GREY_ZONE_LO - BOUNDARY_EPS <= f_up <= GREY_ZONE_HI + BOUNDARY_EPS:
        strict_cls = "GREY_ZONE_NEAR_0p80"
    elif f_up > GREY_ZONE_HI + BOUNDARY_EPS and brk in ("interlayer", "mixed"):
        strict_cls = "HIGH_FUP_CLEAN"
    elif f_up < GREY_ZONE_LO - BOUNDARY_EPS and brk == "intralayer_AgC":
        strict_cls = "INTRALAYER_AGC_CLEAN"
    elif f_up < GREY_ZONE_LO - BOUNDARY_EPS and brk == "mixed_interlayer_AgC":
        strict_cls = "GREY_ZONE_MIXED_INTERLAYER_AGC"
    else:
        strict_cls = "OTHER_OR_VGCF_FAILURE"

    # Unfiltered nominal 0.80 binary diagnostic (kept strictly separate from C-01 bracket verdict!)
    if f_cnf >= 0.80 - BOUNDARY_EPS and f_up >= 0.80 - BOUNDARY_EPS and brk in ("interlayer", "mixed"):
        nom_side = "HIGH_FUP_NOMINAL"
    elif f_cnf >= 0.80 - BOUNDARY_EPS and f_up < 0.80 - BOUNDARY_EPS and brk == "intralayer_AgC":
        nom_side = "INTRALAYER_AGC_NOMINAL"
    else:
        nom_side = "OTHER_NOMINAL"

    return {
        "case_id": rec["case_id"],
        "seed": int(rec["seed"]),
        "P_fab_target_MPa": p_tgt,
        "P_fab_actual_MPa": p_act,
        "P_fab_rel_err_pct": round(100.0 * (p_act - p_tgt) / max(p_tgt, 1e-12), 4),
        "Pbot_after_unload_MPa": rec.get("Pbot_after_unload_MPa"),
        "grip_method": rec.get("grip_method"),
        "n_top_grip": ngrip,
        "truncated": trunc,
        "arm_valid_for_bracket": arm_valid,
        "invalid_reasons": invalid_reasons,
        "break_location": brk,
        "strict_c01_class": strict_cls,
        "nominal_0p80_side": nom_side,
        "frac_agc_moved_up_exact": f_up,
        "frac_cnf_stayed_bot_exact": f_cnf,
        "interfacial_contact_loss_frac": inter_lost,
        "sigma_max_MPa": sig_max,
        "end_sigma_MPa": rec["end_sigma_MPa"],
        "closing_stress_pct": rec["closing_stress_pct"],
        "G_dem_J_m2_untruncated": None if trunc else rec["G_dem_J_m2"],
        "G_dem_J_m2_observed": rec["G_dem_J_m2"],
        "G_dem_grip_J_m2_untruncated": None if trunc else rec["G_dem_grip_J_m2"],
        "G_dem_grip_J_m2_observed": rec["G_dem_grip_J_m2"],
        "A_real_over_A_app_exact_dR": rec["exact_dR_step0"]["A_real_over_A_app_exact_dR"],
        "peak_p95_delta_over_R": rec["exact_dR_peak_comp"]["p95_delta_over_R_all"],
        "peak_max_delta_over_R": rec["exact_dR_peak_comp"]["max_delta_over_R_all"],
    }


def evaluate_track_7c(verified_by_id: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Evaluate Track 7C {20, 25, 30, 35} MPa x 3 seeds with strict C-01 bracketing & grey-zone rules."""
    per_seed: dict[str, Any] = {}
    valid_brackets: list[tuple[float, float]] = []
    n_strict_5mpa = 0

    for sd in SEEDS_7C:
        ladder: list[dict[str, Any]] = []
        missing_p: list[float] = []
        for pf in PRESSURES_7C:
            cid = f"S7C_plam{int(round(pf))}_B_s{sd}_p95"
            rec = verified_by_id.get(cid)
            if rec is None:
                missing_p.append(pf)
            else:
                ladder.append(classify_7c_arm_c01(rec))

        if missing_p or any(not a["arm_valid_for_bracket"] for a in ladder):
            per_seed[f"s{sd}"] = {
                "seed": sd,
                "status": "INCOMPLETE_OR_INVALID_LADDER",
                "missing_pressures_MPa": missing_p,
                "invalid_cases": [a["case_id"] for a in ladder if not a["arm_valid_for_bracket"]],
                "strict_5mpa_bracket_achieved": False,
                "bracket_nominal_MPa": None,
                "bracket_actual_MPa": None,
                "bracket_width_nominal_MPa": None,
                "bracket_half_width_nominal_MPa": None,
                "half_width_semantics": "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
                "grey_zone_pressures_MPa": [a["P_fab_target_MPa"] for a in ladder if a["strict_c01_class"].startswith("GREY_ZONE")],
                "arms": ladder,
            }
            continue

        # W23-06: verify homogeneous engine binary across all 4 arms of this seed ladder
        ladder_bins = sorted({str(verified_by_id[a["case_id"]].get("lammps_bin_sha256") or "") for a in ladder})
        if len(ladder_bins) != 1 or not ladder_bins[0]:
            per_seed[f"s{sd}"] = {
                "seed": sd,
                "status": "MIXED_LAMMPS_BINARY_IN_LADDER",
                "distinct_lammps_bin_sha256": ladder_bins,
                "strict_5mpa_bracket_achieved": False,
                "bracket_nominal_MPa": None,
                "bracket_actual_MPa": None,
                "bracket_width_nominal_MPa": None,
                "bracket_half_width_nominal_MPa": None,
                "half_width_semantics": "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
                "arms": ladder,
            }
            continue

        # Check strictly increasing actual reached pressures
        p_acts = [a["P_fab_actual_MPa"] for a in ladder]
        if not all(p_acts[i] < p_acts[i + 1] for i in range(len(p_acts) - 1)):
            per_seed[f"s{sd}"] = {
                "seed": sd,
                "status": "INCOMPLETE_OR_INVALID_LADDER",
                "reason": "actual_reached_pressures_not_strictly_increasing",
                "strict_5mpa_bracket_achieved": False,
                "bracket_nominal_MPa": None,
                "bracket_actual_MPa": None,
                "bracket_width_nominal_MPa": None,
                "bracket_half_width_nominal_MPa": None,
                "half_width_semantics": "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
                "arms": ladder,
            }
            continue

        # Rank order: HIGH_FUP_CLEAN (0) -> GREY_ZONE_* (1) -> INTRALAYER_AGC_CLEAN (2); OTHER -> invalid
        rank_map = {
            "HIGH_FUP_CLEAN": 0,
            "GREY_ZONE_NEAR_0p80": 1,
            "GREY_ZONE_MIXED_INTERLAYER_AGC": 1,
            "INTRALAYER_AGC_CLEAN": 2,
        }
        classes = [a["strict_c01_class"] for a in ladder]
        grey_ps = [a["P_fab_target_MPa"] for a in ladder if a["strict_c01_class"].startswith("GREY_ZONE")]
        if any(c not in rank_map for c in classes):
            status = "NON_MONOTONE_OR_UNCLASSIFIABLE"
            b_nom = b_act = b_w = b_hw = None
            strict_5 = False
        else:
            ranks = [rank_map[c] for c in classes]
            is_monotone = all(ranks[i] <= ranks[i + 1] for i in range(len(ranks) - 1))
            if not is_monotone:
                status = "NON_MONOTONE_OR_UNCLASSIFIABLE"
                b_nom = b_act = b_w = b_hw = None
                strict_5 = False
            elif all(r == 0 for r in ranks):
                status = "ALL_HIGH_IN_TESTED_RANGE"
                b_nom = b_act = b_w = b_hw = None
                strict_5 = False
            elif all(r == 2 for r in ranks):
                status = "ALL_LOW_IN_TESTED_RANGE"
                b_nom = b_act = b_w = b_hw = None
                strict_5 = False
            else:
                hi_clean_idx = [i for i, r in enumerate(ranks) if r == 0]
                lo_agc_idx = [i for i, r in enumerate(ranks) if r == 2]
                if not hi_clean_idx or not lo_agc_idx:
                    status = "UNBRACKETED_GREY_ZONE_ENDPOINT"
                    b_nom = b_act = b_w = b_hw = None
                    strict_5 = False
                else:
                    i_lo = max(hi_clean_idx)
                    i_hi = min(lo_agc_idx)
                    p_lo_nom = ladder[i_lo]["P_fab_target_MPa"]
                    p_hi_nom = ladder[i_hi]["P_fab_target_MPa"]
                    b_nom = [p_lo_nom, p_hi_nom]
                    b_act = [ladder[i_lo]["P_fab_actual_MPa"], ladder[i_hi]["P_fab_actual_MPa"]]
                    b_w = round(p_hi_nom - p_lo_nom, 3)
                    b_hw = round(0.5 * b_w, 3)
                    if i_hi == i_lo + 1 and abs(b_w - 5.0) < 1e-6:
                        status = "STRICT_5MPa_BRACKET_QUALIFIED"
                        strict_5 = True
                        n_strict_5mpa += 1
                    else:
                        status = "WIDENED_BRACKET_DUE_TO_GREY_ZONE"
                        strict_5 = False
                    valid_brackets.append((p_lo_nom, p_hi_nom))

        # Nominal 0.80 unfiltered diagnostic (strictly labeled diagnostic!)
        nom_sides = [a["nominal_0p80_side"] for a in ladder]
        per_seed[f"s{sd}"] = {
            "seed": sd,
            "status": status,
            "lammps_bin_sha256": ladder_bins[0],
            "strict_5mpa_bracket_achieved": strict_5,
            "bracket_nominal_MPa": b_nom,
            "bracket_actual_MPa": b_act,
            "bracket_width_nominal_MPa": b_w,
            "bracket_half_width_nominal_MPa": b_hw,
            "half_width_semantics": "BRACKETING_INTERVAL_HALF_WIDTH_ONLY_NOT_CI_OR_ESTIMATION_ERROR",
            "grey_zone_pressures_MPa": grey_ps,
            "nominal_0p80_diagnostic_sides": nom_sides,
            "arms": ladder,
        }

    # Per-pressure continuous medians (only across verified valid arms at that pressure)
    by_pressure: dict[str, Any] = {}
    for pf in PRESSURES_7C:
        ptag = int(round(pf))
        p_arms = [
            classify_7c_arm_c01(verified_by_id[f"S7C_plam{ptag}_B_s{sd}_p95"])
            for sd in SEEDS_7C
            if f"S7C_plam{ptag}_B_s{sd}_p95" in verified_by_id
        ]
        valid_p = [a for a in p_arms if a["arm_valid_for_bracket"]]
        by_pressure[f"{ptag}MPa"] = {
            "n_verified": len(p_arms),
            "n_valid_untruncated": len(valid_p),
            "sigma_max_MPa_median": round(statistics.median([a["sigma_max_MPa"] for a in valid_p]), 5) if valid_p else None,
            "f_up_median": round(statistics.median([a["frac_agc_moved_up_exact"] for a in valid_p]), 6) if valid_p else None,
            "interfacial_contact_loss_frac_median": (
                round(statistics.median([a["interfacial_contact_loss_frac"] for a in valid_p]), 6) if valid_p else None
            ),
            "A_real_over_A_app_exact_dR_median": (
                round(statistics.median([a["A_real_over_A_app_exact_dR"] for a in valid_p]), 6) if valid_p else None
            ),
            "strict_c01_classes": [a["strict_c01_class"] for a in p_arms],
        }

    track_7c_bins = sorted({str(r.get("lammps_bin_sha256") or "") for k, r in verified_by_id.items() if k.startswith("S7C_")})
    track_7c_engine_homogeneous = len(track_7c_bins) <= 1 and (not track_7c_bins or bool(track_7c_bins[0]))
    envelope = (
        [min(b[0] for b in valid_brackets), max(b[1] for b in valid_brackets)]
        if (len(valid_brackets) == len(SEEDS_7C) and track_7c_engine_homogeneous)
        else None
    )
    return {
        "track_id": TRACK_7C,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "grip_protocol": "z_p95_binary_search_ngrip_ge_300_unified_20_25_30_35_MPa",
        "grey_zone_f_up_bounds": [GREY_ZONE_LO, GREY_ZONE_HI],
        "n_expected_arms": 12,
        "n_verified_arms": sum(1 for k in verified_by_id if k.startswith("S7C_")),
        "distinct_lammps_bin_sha256": track_7c_bins,
        "engine_binary_homogeneous": track_7c_engine_homogeneous,
        "n_seeds_strict_5mpa_bracket_qualified": n_strict_5mpa,
        "three_seed_bracket_envelope_nominal_MPa": envelope,
        "envelope_note": (
            "Union [min(P_lo), max(P_hi)] across all 3 independently bracketed seeds on one homogeneous engine binary; never a CI or pooled error."
            if envelope is not None
            else "Null because at least one seed lacks a clean bounded bracket inside [20, 35] MPa or mixed engine binaries were detected."
        ),
        "cross_track_pairing_with_6c_forbidden": True,
        "per_seed": per_seed,
        "by_pressure": by_pressure,
    }


def _score_strict_gt_2x_raw(
    f_mold_nN: Decimal | str | float,
    a_mold_um2: Decimal | str | float,
    f_pouch_nN: Decimal | str | float,
    a_pouch_um2: Decimal | str | float,
) -> tuple[bool, float]:
    """Score strict F_mold/A_mold > 2 * F_pouch/A_pouch in exact Decimal arithmetic BEFORE display rounding (W23-03/R2-B)."""
    d_fm = f_mold_nN if isinstance(f_mold_nN, Decimal) else Decimal(str(f_mold_nN))
    d_am = a_mold_um2 if isinstance(a_mold_um2, Decimal) else Decimal(str(a_mold_um2))
    d_fp = f_pouch_nN if isinstance(f_pouch_nN, Decimal) else Decimal(str(f_pouch_nN))
    d_ap = a_pouch_um2 if isinstance(a_pouch_um2, Decimal) else Decimal(str(a_pouch_um2))
    if d_am == d_ap:
        gt_2x = bool(d_fm > Decimal(2) * d_fp)
        ratio_exact = float(d_fm / d_fp)
    else:
        gt_2x = bool(d_fm * d_ap > Decimal(2) * d_fp * d_am)
        ratio_exact = float((d_fm / d_am) / (d_fp / d_ap))
    return gt_2x, ratio_exact


def _extract_raw_force_decimal(rec: dict[str, Any], a_raw: float) -> tuple[Decimal | None, float | None]:
    raw_str = rec.get("F_top_max_nN_raw_str")
    if isinstance(raw_str, str) and raw_str.strip():
        try:
            d = Decimal(raw_str.strip())
            if d.is_finite():
                return d, float(d)
        except InvalidOperation:
            pass
    if "F_top_max_nN_exact" in rec and rec["F_top_max_nN_exact"] is not None:
        fv = float(rec["F_top_max_nN_exact"])
        if math.isfinite(fv):
            return Decimal(str(fv)), fv
    if "sigma_max_MPa_exact" in rec and rec["sigma_max_MPa_exact"] is not None:
        fv = float(rec["sigma_max_MPa_exact"]) * a_raw * 1000.0
        if math.isfinite(fv):
            return Decimal(str(fv)), fv
    fv = float(rec.get("sigma_max_MPa", 0.0)) * a_raw * 1000.0
    if math.isfinite(fv):
        return Decimal(str(fv)), fv
    return None, None


def evaluate_track_6c(
    verified_by_id: dict[str, dict[str, Any]],
    unverified_diags: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate Track 6C s202/s303 (4 named conditions each), raw-precision >2x scoring, engine homogeneity & 5-stage bond audit."""
    per_seed: dict[str, Any] = {}
    cond_to_cid = {
        "pouch_1x": lambda sd: f"S6C_fcr1x_pouch1_s{sd}",
        "mold_1x": lambda sd: f"S6C_fcr1x_mold20_s{sd}",
        "mold_2x": lambda sd: f"S6C_fcr2x_all_mold20_s{sd}",
        "mold_4x": lambda sd: f"S6C_fcr4x_all_mold20_s{sd}",
    }

    for sd in SEEDS_6C:
        pouch_cid = cond_to_cid["pouch_1x"](sd)
        pouch_rec = verified_by_id.get(pouch_cid)
        pouch_f_dec: Decimal | None = None
        pouch_f_raw: float | None = None
        pouch_a_raw: float | None = None
        pouch_bin_sha: str | None = None
        if pouch_rec is not None:
            pouch_a_raw = float(pouch_rec.get("A_app_um2_exact", 4.0))
            pouch_f_dec, pouch_f_raw = _extract_raw_force_decimal(pouch_rec, pouch_a_raw)
            pouch_bin_sha = str(pouch_rec.get("lammps_bin_sha256") or "")

        pouch_valid_denom = bool(
            pouch_rec is not None
            and pouch_rec.get("truncated") is False
            and pouch_f_dec is not None
            and pouch_f_dec > Decimal(0)
            and pouch_f_raw is not None
            and math.isfinite(pouch_f_raw)
            and pouch_f_raw > 0.0
            and pouch_a_raw is not None
            and pouch_a_raw > 0.0
            and bool(pouch_bin_sha)
        )

        cond_out: dict[str, Any] = {}
        broken_seq: list[int | None] = []
        seed_bins: set[str] = set()
        for cond in CONDITIONS_6C:
            cid = cond_to_cid[cond](sd)
            rec = verified_by_id.get(cid)
            if rec is None:
                u_diag = unverified_diags.get(cid, {})
                cond_out[cond] = {
                    "case_id": cid,
                    "verified": False,
                    "unverified_reasons": u_diag.get("reasons", ["missing_arm"]),
                    "live_bond_stage_type_audit": u_diag.get("live_bond_stage_type_audit"),
                    "live_vgcf_bond_stats": u_diag.get("live_vgcf_bond_stats"),
                    "sigma_max_MPa": None,
                    "sigma_ratio_vs_same_seed_pouch_observed": None,
                    "sigma_ratio_vs_same_seed_pouch_untruncated": None,
                    "strict_gt_2p0x_met": None,
                    "G_dem_J_m2_untruncated": None,
                }
                if cond in ("mold_1x", "mold_2x", "mold_4x"):
                    broken_seq.append(None)
                continue

            rec_bin_sha = str(rec.get("lammps_bin_sha256") or "")
            if rec_bin_sha:
                seed_bins.add(rec_bin_sha)
            same_engine = bool(pouch_valid_denom and rec_bin_sha and rec_bin_sha == pouch_bin_sha)

            a_raw = float(rec.get("A_app_um2_exact", 4.0))
            f_dec, f_raw = _extract_raw_force_decimal(rec, a_raw)
            sig = float(rec["sigma_max_MPa"])
            trunc = bool(rec["truncated"])

            ratio_exact: float | None = None
            ratio_obs: float | None = None
            ratio_untrunc: float | None = None
            strict_gt_2x: bool | None = None
            if (
                same_engine
                and pouch_f_dec is not None
                and pouch_a_raw is not None
                and f_dec is not None
                and f_dec > Decimal(0)
                and f_raw is not None
                and math.isfinite(f_raw)
                and a_raw > 0.0
            ):
                gt_2x_raw, ratio_exact = _score_strict_gt_2x_raw(f_dec, a_raw, pouch_f_dec, pouch_a_raw)
                ratio_obs = round(ratio_exact, 6)
                if not trunc:
                    ratio_untrunc = ratio_obs
                    if cond != "pouch_1x":
                        strict_gt_2x = gt_2x_raw

            bs = rec["vgcf_bond_stats"]
            tr = rec["bond_stage_type_audit"]["transitions"]
            if cond in ("mold_1x", "mold_2x", "mold_4x"):
                broken_seq.append(bs["nbonds_broken_comp"])

            cond_out[cond] = {
                "case_id": cid,
                "verified": True,
                "lammps_bin_sha256": rec_bin_sha,
                "denominator_case_id": pouch_cid,
                "denominator_valid_untruncated": pouch_valid_denom,
                "same_seed_engine_consistent": same_engine,
                "P_form_achieved_MPa": rec["P_form_achieved_MPa"],
                "P_oper_achieved_MPa": rec["P_oper_achieved_MPa"],
                "Pbot_after_unload_MPa": rec["Pbot_after_unload_MPa"],
                "n_top_grip": rec["n_top_grip"],
                "F_top_max_nN_exact": f_raw,
                "A_app_um2_exact": a_raw,
                "sigma_max_MPa": sig,
                "end_sigma_MPa": rec["end_sigma_MPa"],
                "closing_stress_pct": rec["closing_stress_pct"],
                "truncated": trunc,
                "sigma_ratio_vs_same_seed_pouch_exact": ratio_exact,
                "sigma_ratio_vs_same_seed_pouch_observed": ratio_obs,
                "sigma_ratio_vs_same_seed_pouch_untruncated": ratio_untrunc,
                "strict_gt_2p0x_met": strict_gt_2x,
                "strict_gt_2p0x_scoring_basis": "exact_Decimal_raw_peak_force_F_mold_gt_2_F_pouch_before_display_rounding",
                "G_dem_J_m2_untruncated": None if trunc else rec["G_dem_J_m2"],
                "G_dem_J_m2_observed": rec["G_dem_J_m2"],
                "G_dem_grip_J_m2_untruncated": None if trunc else rec["G_dem_grip_J_m2"],
                "G_dem_grip_J_m2_observed": rec["G_dem_grip_J_m2"],
                "break_location": rec["break_location"],
                "frac_agc_moved_up_exact": rec["frac_agc_moved_up_exact"],
                "frac_cnf_stayed_bot_exact": rec["frac_cnf_stayed_bot_exact"],
                "interfacial_contact_loss_frac": rec["interfacial_contact_loss_frac"],
                "vgcf_bond_stats": bs,
                "broken_by_transition": {
                    k: {
                        "broken_total": v["broken_total"],
                        "broken_type1_intra": v["broken_type1_intra"],
                        "broken_type2_cross": v["broken_type2_cross"],
                    }
                    for k, v in tr.items()
                },
                "all_5_engine_markers_verified": True,
            }

        seed_engine_homogeneous = len(seed_bins) <= 1
        mono_dec = (
            bool(broken_seq[0] >= broken_seq[1] >= broken_seq[2])
            if len(broken_seq) == 3 and all(x is not None for x in broken_seq) and seed_engine_homogeneous
            else None
        )
        per_seed[f"s{sd}"] = {
            "seed": sd,
            "same_seed_pouch_denominator_case_id": pouch_cid,
            "same_seed_pouch_valid": pouch_valid_denom,
            "distinct_lammps_bin_sha256": sorted(seed_bins),
            "engine_binary_homogeneous": seed_engine_homogeneous,
            "bond_breakage_monotone_nonincreasing_1x_2x_4x": mono_dec,
            "conditions": cond_out,
        }

    track_6c_bins = sorted({str(r.get("lammps_bin_sha256") or "") for k, r in verified_by_id.items() if k.startswith("S6C_")})
    return {
        "track_id": TRACK_6C,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "named_4_conditions_per_seed": list(CONDITIONS_6C),
        "omitted_s101_diagnostics_explicit": ["mold_8x", "t2only_4x"],
        "n_expected_arms": 8,
        "n_verified_arms": sum(1 for k in verified_by_id if k.startswith("S6C_")),
        "distinct_lammps_bin_sha256": track_6c_bins,
        "engine_binary_homogeneous": len(track_6c_bins) <= 1 and (not track_6c_bins or bool(track_6c_bins[0])),
        "cross_track_pairing_with_7c_forbidden": True,
        "historical_s101_record": HISTORICAL_S6B_S101_RECORD,
        "per_seed": per_seed,
    }


def _parse_strict_utc_timestamp(ts: Any) -> bool:
    """Return True iff ts is a valid ISO-8601 UTC timestamp with explicit timezone offset (R2-E)."""
    if not isinstance(ts, str) or not ts.strip():
        return False
    s = ts.strip()
    if "T" not in s:
        return False
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        dt = datetime.datetime.fromisoformat(s)
    except ValueError:
        return False
    return dt.tzinfo is not None and dt.utcoffset() == datetime.timedelta(0)


def validate_prior_b1_rate_peer(
    rec: dict[str, Any],
    expected_seed: int,
    current_lammps_bin_sha256: str | None = None,
) -> tuple[bool, list[str]]:
    """Strictly validate a prior v=0.05 Stage 8 B1 record + full-length engine provenance before computing rate deltas (W23-07/R2-E)."""
    reasons: list[str] = []
    exp_cid = f"S8_mode2_freez_mold20_s{expected_seed}_v0p05_p95"
    if rec.get("case_id") != exp_cid:
        reasons.append("case_id_mismatch")
    if isinstance(rec.get("seed"), bool) or rec.get("seed") != expected_seed:
        reasons.append(f"seed_mismatch:got={rec.get('seed')}_exp={expected_seed}")
    if rec.get("shear_mode") != "mode2_freez":
        reasons.append(f"shear_mode_mismatch:{rec.get('shear_mode')}")
    if not _float_close(rec.get("velocity_mps"), 0.05, 1e-9):
        reasons.append(f"velocity_mps_mismatch:{rec.get('velocity_mps')}")
    if rec.get("pressure_branch") != "mold":
        reasons.append(f"pressure_branch_mismatch:{rec.get('pressure_branch')}")
    if not _float_close(rec.get("P_form_MPa"), 150.0, 1e-6):
        reasons.append(f"P_form_MPa_mismatch:{rec.get('P_form_MPa')}")
    if not _float_close(rec.get("P_oper_MPa"), 20.0, 1e-6):
        reasons.append(f"P_oper_MPa_mismatch:{rec.get('P_oper_MPa')}")
    if not _float_close(rec.get("max_disp_um"), 0.80, 1e-6):
        reasons.append(f"max_disp_um_mismatch:{rec.get('max_disp_um')}")
    if not _float_close(rec.get("ux_end_um"), 0.80, 1e-4):
        reasons.append(f"ux_end_um_mismatch:{rec.get('ux_end_um')}")
    if isinstance(rec.get("n_rows"), bool) or rec.get("n_rows") != 16001:
        reasons.append(f"n_rows_mismatch:{rec.get('n_rows')}")
    if isinstance(rec.get("n_atoms"), bool) or rec.get("n_atoms") != 3059:
        reasons.append(f"n_atoms_mismatch:{rec.get('n_atoms')}")
    if not _float_close(rec.get("A_app_um2"), 4.0, 1e-6):
        reasons.append(f"A_app_um2_mismatch:{rec.get('A_app_um2')}")
    if not _float_close(rec.get("W_CC_Jm2"), 0.332, 1e-6):
        reasons.append(f"W_CC_Jm2_mismatch:{rec.get('W_CC_Jm2')}")
    if not _float_close(rec.get("W_AgC_Jm2"), 0.493, 1e-6):
        reasons.append(f"W_AgC_Jm2_mismatch:{rec.get('W_AgC_Jm2')}")
    if not _float_close(rec.get("E_CB_GPa"), 5.0, 1e-6):
        reasons.append(f"E_CB_GPa_mismatch:{rec.get('E_CB_GPa')}")
    if not _float_close(rec.get("E_CNF_GPa"), 20.0, 1e-6):
        reasons.append(f"E_CNF_GPa_mismatch:{rec.get('E_CNF_GPa')}")
    if rec.get("unload_protocol") != "Mode_B_unload_to_0MPa_before_shear":
        reasons.append(f"unload_protocol_mismatch:{rec.get('unload_protocol')}")
    if rec.get("p95_grip") is not True:
        reasons.append("p95_grip_not_true")
    ng = rec.get("n_top_grip")
    if isinstance(ng, bool) or not isinstance(ng, int) or ng < 300:
        reasons.append(f"n_top_grip_invalid:{ng}")
    if rec.get("truncated") is not False:
        reasons.append(f"truncated_not_false:{rec.get('truncated')}")
    if rec.get("tail_flat_ok") is not True:
        reasons.append(f"tail_flat_ok_not_true:{rec.get('tail_flat_ok')}")
    if rec.get("gate_status") not in ("PASS", "GATE_FAIL_DILATANCY_OR_TAIL_THRESHOLD"):
        reasons.append(f"gate_status_invalid:{rec.get('gate_status')}")
    if rec.get("study_status") != "EXPLORATORY_POST_STRUCTURAL_HOLD":
        reasons.append(f"study_status_invalid:{rec.get('study_status')}")
    if rec.get("prereg_b1_disposition") != "STRUCTURAL_HOLD_FINAL":
        reasons.append(f"prereg_b1_disposition_invalid:{rec.get('prereg_b1_disposition')}")
    if rec.get("dup_steps") != 0:
        reasons.append(f"dup_steps_nonzero:{rec.get('dup_steps')}")
    if rec.get("has_nonfinite") is not False:
        reasons.append(f"has_nonfinite_not_false:{rec.get('has_nonfinite')}")
    if rec.get("has_malformed") is not False:
        reasons.append(f"has_malformed_not_false:{rec.get('has_malformed')}")

    for fk in ("tau_max_MPa", "G_II_excess_protocol_J_m2"):
        v = rec.get(fk)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)) or float(v) <= 0.0:
            reasons.append(f"nonpositive_or_nonfinite_{fk}:{v}")

    # R2-E & R4-03: strict exact-length 64-hex or legacy 16-hex engine digest (no trailing LF!) + full-length match vs current arm + valid UTC timestamp!
    raw_sha64 = rec.get("lammps_bin_sha256")
    raw_sha16 = rec.get("lammps_bin_sha256_16")
    sha64_ok = _is_valid_full_sha256(raw_sha64)
    sha16_ok = _is_valid_legacy_sha16(raw_sha16)
    if raw_sha64 is not None and not sha64_ok:
        reasons.append("invalid_prior_lammps_bin_sha256_format")
    if raw_sha16 is not None and not sha16_ok:
        reasons.append("invalid_prior_lammps_bin_sha256_16_format")
    if not sha64_ok and not sha16_ok:
        reasons.append("missing_or_invalid_provenance_lammps_bin_sha")
    elif sha64_ok and sha16_ok and not str(raw_sha64).startswith(str(raw_sha16)):
        reasons.append("inconsistent_prior_sha64_vs_sha16")
    elif current_lammps_bin_sha256 is not None:
        if not _is_valid_full_sha256(current_lammps_bin_sha256):
            reasons.append("invalid_current_arm_lammps_bin_sha256")
        elif sha64_ok:
            if current_lammps_bin_sha256 != str(raw_sha64):
                reasons.append("engine_sha64_mismatch_prior_vs_current")
        else:
            if current_lammps_bin_sha256[:16] != str(raw_sha16):
                reasons.append("engine_sha16_prefix_mismatch_prior_vs_current")

    if not _parse_strict_utc_timestamp(rec.get("timestamp_utc")):
        reasons.append("invalid_or_missing_provenance_timestamp_utc")
    return len(reasons) == 0, reasons


def evaluate_track_8b1_ext(
    verified_by_id: dict[str, dict[str, Any]],
    prior_b1_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Evaluate strictly isolated Track 8B1_EXT (EXPLORATORY_POST_STRUCTURAL_HOLD)."""
    target_ids = (
        "S8_mix45_mold20_s101_v0p05_p95_ext",
        "S8_mode2_freez_mold20_s202_v0p025_p95",
        "S8_mode2_freez_mold20_s303_v0p025_p95",
    )
    arms_out: dict[str, Any] = {}
    for cid in target_ids:
        rec = verified_by_id.get(cid)
        if rec is None:
            arms_out[cid] = {"case_id": cid, "verified": False}
            continue
        arms_out[cid] = {
            "case_id": cid,
            "verified": True,
            "lammps_bin_sha256": rec.get("lammps_bin_sha256"),
            "study_status": rec["study_status"],
            "prereg_b1_disposition": rec["prereg_b1_disposition"],
            "shear_mode": rec["shear_mode"],
            "seed": rec["seed"],
            "velocity_mps": rec["velocity_mps"],
            "max_disp_um": rec["max_disp_um"],
            "b1_completion_mode": rec.get("b1_completion_mode"),
            "b1_last_step": rec.get("b1_last_step"),
            "n_top_grip": rec["n_top_grip"],
            "truncated": rec["truncated"],
            "gate_status": rec["gate_status"],
            "tau_max_MPa": rec["tau_max_MPa"],
            "T_eff_max_MPa": rec["T_eff_max_MPa"],
            "end_T_eff_MPa": rec["end_T_eff_MPa"],
            "G_45_total_J_m2": rec.get("G_45_total_J_m2"),
            "G_II_excess_protocol_J_m2": rec.get("G_II_excess_protocol_J_m2"),
            "max_abs_sigzz_over_taumax": rec.get("max_abs_sigzz_over_taumax"),
            "tail_flat_ok": rec.get("tail_flat_ok"),
        }

    # Optional same-seed rate comparison against strictly validated prior v=0.05 records (W23-07)
    rate_pairs: dict[str, Any] = {}
    if prior_b1_by_id:
        for sd in (202, 303):
            c_slow = f"S8_mode2_freez_mold20_s{sd}_v0p025_p95"
            c_fast = f"S8_mode2_freez_mold20_s{sd}_v0p05_p95"
            r_slow = verified_by_id.get(c_slow)
            r_fast = prior_b1_by_id.get(c_fast)
            if r_slow is None or r_fast is None:
                continue
            slow_bin = str(r_slow.get("lammps_bin_sha256") or "")
            peer_ok, peer_reasons = validate_prior_b1_rate_peer(
                r_fast,
                expected_seed=sd,
                current_lammps_bin_sha256=slow_bin,
            )
            if not peer_ok:
                rate_pairs[f"s{sd}"] = {
                    "fast_case_id": c_fast,
                    "slow_case_id": c_slow,
                    "peer_valid": False,
                    "engine_matched": False,
                    "peer_invalid_reasons": peer_reasons,
                    "delta_tau_max_pct": None,
                    "delta_G_II_excess_pct": None,
                    "r2_b102_note": "Prior v=0.05 peer failed identity/provenance/engine-match validation; rate deltas suppressed (null).",
                }
                continue
            t_f = float(r_fast["tau_max_MPa"])
            t_s = float(r_slow["tau_max_MPa"])
            g_f = float(r_fast["G_II_excess_protocol_J_m2"])
            g_s = float(r_slow["G_II_excess_protocol_J_m2"])
            fast_bin = str(r_fast.get("lammps_bin_sha256") or r_fast.get("lammps_bin_sha256_16") or "")
            rate_pairs[f"s{sd}"] = {
                "fast_case_id": c_fast,
                "slow_case_id": c_slow,
                "peer_valid": True,
                "engine_matched": True,
                "peer_invalid_reasons": [],
                "prior_lammps_bin_id": fast_bin,
                "engine_prefix_matched": True,
                "tau_max_v0p05_MPa": t_f,
                "tau_max_v0p025_MPa": t_s,
                "delta_tau_max_pct": round(100.0 * (t_s - t_f) / t_f, 4),
                "G_II_excess_v0p05_J_m2": g_f,
                "G_II_excess_v0p025_J_m2": g_s,
                "delta_G_II_excess_pct": round(100.0 * (g_s - g_f) / g_f, 4),
                "max_abs_sigzz_over_taumax_v0p025": r_slow.get("max_abs_sigzz_over_taumax"),
                "r2_b102_note": "Reports both delta_tau_max and delta_G_II_excess on verified matched engine; does not claim quasi-static limit or reopen preregistered B1.",
            }

    track_8b1_bins = sorted({str(verified_by_id[cid].get("lammps_bin_sha256") or "") for cid in target_ids if cid in verified_by_id})
    return {
        "track_id": TRACK_8B1,
        "study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD",
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
        "separate_from_7c_6c": True,
        "n_expected_arms": 3,
        "n_verified_arms": sum(1 for cid in target_ids if cid in verified_by_id),
        "distinct_lammps_bin_sha256": track_8b1_bins,
        "engine_binary_homogeneous": len(track_8b1_bins) <= 1 and (not track_8b1_bins or bool(track_8b1_bins[0])),
        "arms": arms_out,
        "optional_same_seed_rate_pairs_from_prior_archive": rate_pairs,
    }


# ---------------------------------------------------------------------------
# Order-Independent, Conflict-Checked Optional Prior Archive Loader
# ---------------------------------------------------------------------------
def load_prior_archives(archive_paths: list[Path]) -> dict[str, Any]:
    """Load optional prior Stage 7B/6B/8B1 JSON receipts with strict conflict detection & order independence."""
    raw_bytes_by_name: dict[str, tuple[str, bytes, str]] = {}
    parsed_cases: dict[str, dict[str, Any]] = {}
    case_payload_sha: dict[str, str] = {}
    sources_sha: list[dict[str, str]] = []

    def _ingest_json_bytes(logical_name: str, data: bytes, origin: str) -> None:
        h = _sha256_bytes(data)
        if logical_name in raw_bytes_by_name:
            prev_h, _, prev_orig = raw_bytes_by_name[logical_name]
            if prev_h != h:
                raise PriorArchiveConflictError(
                    f"Conflicting bytes for {logical_name}: {prev_orig} ({prev_h[:12]}) vs {origin} ({h[:12]})"
                )
            return
        raw_bytes_by_name[logical_name] = (h, data, origin)
        try:
            obj = json.loads(data.decode("utf-8"))
        except Exception as exc:
            raise PriorArchiveConflictError(f"Corrupt JSON in prior archive {origin}::{logical_name}: {exc}") from exc

        recs: list[dict[str, Any]] = []
        if isinstance(obj, dict):
            if "case_id" in obj:
                recs.append(obj)
            for list_key in ("cases", "runs"):
                val = obj.get(list_key)
                if isinstance(val, list):
                    recs.extend(x for x in val if isinstance(x, dict) and "case_id" in x)
        for rec in recs:
            cid = str(rec["case_id"])
            c_sha = _sha256_bytes(_canonical_json_bytes(rec))
            if cid in case_payload_sha and case_payload_sha[cid] != c_sha:
                raise PriorArchiveConflictError(
                    f"Conflicting prior record content for case_id={cid} in {origin}::{logical_name}"
                )
            case_payload_sha[cid] = c_sha
            parsed_cases[cid] = rec

    for raw_p in sorted({p.resolve() for p in archive_paths}, key=lambda x: str(x)):
        if not raw_p.exists():
            raise PriorArchiveConflictError(f"Prior archive path does not exist: {raw_p}")
        if raw_p.is_dir():
            sources_sha.append({"path": raw_p.name, "kind": "dir"})
            for fp in sorted(raw_p.rglob("*.json"), key=lambda x: x.relative_to(raw_p).as_posix()):
                bn = fp.name
                rel_posix = fp.relative_to(raw_p).as_posix()
                if bn.startswith("_done_") or bn.endswith("_summary.json"):
                    _ingest_json_bytes(bn, fp.read_bytes(), raw_p.name)
                elif bn == "receipt.json" and "arms/" in rel_posix:
                    arm_key = "/".join(Path(rel_posix).parts[-2:])
                    _ingest_json_bytes(arm_key, fp.read_bytes(), raw_p.name)
        elif raw_p.is_file() and raw_p.suffix == ".json":
            sources_sha.append({"path": raw_p.name, "kind": "json", "sha256": _sha256_file(raw_p)})
            _ingest_json_bytes(raw_p.name, raw_p.read_bytes(), raw_p.name)
        elif raw_p.is_file():
            sources_sha.append({"path": raw_p.name, "kind": "tar", "sha256": _sha256_file(raw_p)})
            try:
                with tarfile.open(raw_p, "r:*") as tf:
                    members = sorted([m for m in tf.getmembers() if m.isfile()], key=lambda m: m.name)
                    for m in members:
                        bn = Path(m.name).name
                        if bn.startswith("_done_") or bn.endswith("_summary.json"):
                            ef = tf.extractfile(m)
                            if ef is None:
                                raise PriorArchiveConflictError(f"Unreadable member {m.name} in {raw_p}")
                            _ingest_json_bytes(bn, ef.read(), f"{raw_p.name}:{m.name}")
                        elif bn == "receipt.json" and "arms/" in m.name:
                            ef = tf.extractfile(m)
                            if ef is None:
                                raise PriorArchiveConflictError(f"Unreadable member {m.name} in {raw_p}")
                            arm_key = "/".join(Path(m.name).parts[-2:])
                            _ingest_json_bytes(arm_key, ef.read(), f"{raw_p.name}:{m.name}")
            except PriorArchiveConflictError:
                raise
            except Exception as exc:
                raise PriorArchiveConflictError(f"Invalid archive {raw_p}: {exc}") from exc

    ordered_cases = {cid: parsed_cases[cid] for cid in sorted(parsed_cases.keys())}
    return {
        "n_sources": len(sources_sha),
        "n_unique_cases": len(ordered_cases),
        "case_ids": list(ordered_cases.keys()),
        "cases_by_id": ordered_cases,
    }


# ---------------------------------------------------------------------------
# Subprocess Execution with Deadline Enforcement
# ---------------------------------------------------------------------------
def _run_lammps_with_deadline(
    lmp_bin: str,
    deck_filename: str,
    cwd: Path,
    deadline_monotonic: float | None,
) -> tuple[int, str, str, float, bool]:
    """Run LAMMPS subprocess respecting global deadline; returns (rc, stdout, stderr, wall_s, timed_out)."""
    t0 = time.perf_counter()
    if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
        return -9, "", "Global time limit reached before subprocess launch", 0.0, True

    proc = subprocess.Popen(
        [lmp_bin, "-log", "none", "-in", deck_filename],
        cwd=str(cwd),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        timeout_s = None if deadline_monotonic is None else max(0.01, deadline_monotonic - time.monotonic())
        out, err = proc.communicate(timeout=timeout_s)
        return int(proc.returncode), out, err, time.perf_counter() - t0, False
    except subprocess.TimeoutExpired:
        try:
            proc.terminate()
            out, err = proc.communicate(timeout=5.0)
        except subprocess.TimeoutExpired:
            proc.kill()
            out, err = proc.communicate()
        return -9, out or "", err or "", time.perf_counter() - t0, True


# ---------------------------------------------------------------------------
# Single-Arm Execution & Atomic Staging -> Verify -> Publish
# ---------------------------------------------------------------------------
def _quarantine_dir(src_dir: Path, out_dir: Path, tag: str, reason: str) -> Path:
    q_root = out_dir / "_preserved_incomplete"
    q_root.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_r = re.sub(r"[^A-Za-z0-9_.-]+", "_", reason)[:24]
    dst = q_root / f"{tag}_{ts}_{uuid.uuid4().hex[:6]}_{safe_r}"
    _move_path_safe(src_dir, dst)
    return dst


def _preserve_prior_engine_dir(src_dir: Path, out_dir: Path, old_sha: str, tag: str) -> Path:
    """Preserve arms/caches produced by a prior LAMMPS binary without mixing them into the new-engine set (W23-06)."""
    safe_sha = re.sub(r"[^A-Za-z0-9_.-]+", "_", old_sha or "unknown")[:16]
    p_root = out_dir / "_preserved_prior_engine" / safe_sha
    p_root.mkdir(parents=True, exist_ok=True)
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    dst = p_root / f"{tag}_{ts}_{uuid.uuid4().hex[:6]}"
    _move_path_safe(src_dir, dst)
    return dst


def _materialize_arm_inputs(
    spec: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    settled_nw: dict[str, Any] | None,
    tdir: Path,
) -> tuple[dict[str, Any], str, str, str]:
    """Write bed.data + deck for one arm into tdir; return (bed, deck_name, bed_sha256, deck_sha256).

    Shared by RUN_ALL (LAMMPS workdir) and REFINALIZE_PRESERVED (deterministic regeneration, never run).
    """
    track_id = spec["track_id"]
    if track_id == TRACK_7C:
        assert settled_nw is not None
        bed = s6.add_agc_layer_on_cnf(settled_nw, seed=int(spec["seed"]))
        s7.write_lammps_data_ntypes(bed, tdir / "bed.data", n_bond_types=2)
        deck = s7b.build_stage7b_peel_deck(spec, bed, ptbl)
        deck_name = "in.peel"
    elif track_id == TRACK_6C:
        bed = s1.build_stage1_bed(seed=int(spec["seed"]), include_agc=True)
        s1.write_lammps_data(bed, tdir / "bed.data")
        deck = build_track_6c_deck(spec, bed, ptbl)
        deck_name = "in.peel"
    else:
        assert settled_nw is not None
        bed = s6.add_agc_layer_on_cnf(settled_nw, seed=int(spec["seed"]))
        s7.write_lammps_data_ntypes(bed, tdir / "bed.data", n_bond_types=2)
        deck = s8.build_stage8_b1_deck(spec, bed, ptbl)
        deck_name = "in.shear"
    (tdir / deck_name).write_text(deck, encoding="utf-8", newline="\n")
    return bed, deck_name, _sha256_file(tdir / "bed.data"), _sha256_file(tdir / deck_name)


def _parse_peel_markers_strict(
    spec: dict[str, Any],
    marker_txt: str,
) -> tuple[dict[str, Any], dict[str, float], dict[str, float]]:
    """Strict STATE_GRIP / STATE_FORM / STATE_ZERO parse for 7C/6C (raises RuntimeError like the original arm runner)."""
    cid = spec["case_id"]
    grip_info, ok_g, rsn_g = parse_state_grip_strict(marker_txt, require_p95=bool(spec["p95_grip"]))
    if not ok_g or grip_info is None:
        raise RuntimeError(f"{cid}: invalid STATE_GRIP ({rsn_g})")
    if int(grip_info["n_top_grip"]) < int(spec["min_ngrip"]):
        raise RuntimeError(f"{cid}: ngrip={grip_info['n_top_grip']} < {spec['min_ngrip']}")
    st_form, ok_f, rsn_f = parse_state_kv_strict(marker_txt, "STATE_FORM", ("Ptop", "Pbot"))
    if not ok_f or st_form is None:
        raise RuntimeError(f"{cid}: invalid STATE_FORM ({rsn_f})")
    st_zero, ok_z, rsn_z = parse_state_kv_strict(marker_txt, "STATE_ZERO", ("Pbot", "ke"))
    if not ok_z or st_zero is None:
        raise RuntimeError(f"{cid}: invalid STATE_ZERO ({rsn_z})")
    return grip_info, st_form, st_zero


def _stage_peel_raw_files(tdir: Path, stage_dir: Path, cid: str, track_id: str) -> None:
    """Copy/extract the 7C/6C raw archives from the LAMMPS workdir into stage_dir (RUN_ALL only)."""
    shutil.copy2(tdir / "pull_trace.txt", stage_dir / f"pull_trace_{cid}.txt")
    extract_first_and_last_dump_frames(tdir / "atoms_key.dump", stage_dir / f"atoms_key_endpoints_{cid}.dump")

    cdir = stage_dir / "contacts_raw"
    cdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(tdir / "pairs_peak_comp.dump", cdir / f"pairs_peak_comp_{cid}.dump")
    if (tdir / "atoms_peak_comp.dump").is_file():
        shutil.copy2(tdir / "atoms_peak_comp.dump", cdir / f"atoms_peak_comp_{cid}.dump")
    if (tdir / "pairs_step0.dump").is_file():
        shutil.copy2(tdir / "pairs_step0.dump", cdir / f"pairs_step0_{cid}.dump")
    else:
        s7.extract_first_dump_frame(tdir / "pairs.dump", cdir / f"pairs_step0_{cid}.dump")
    extract_last_dump_frame(tdir / "pairs.dump", cdir / f"pairs_end_{cid}.dump")
    if (tdir / "atoms_step0.dump").is_file():
        shutil.copy2(tdir / "atoms_step0.dump", cdir / f"atoms_step0_{cid}.dump")
    elif (tdir / "peel_traj.lammpstrj").is_file():
        s7.extract_first_dump_frame(tdir / "peel_traj.lammpstrj", cdir / f"atoms_step0_{cid}.dump")

    if (tdir / "peel_traj.lammpstrj").is_file():
        t_out = stage_dir / "trajectories"
        t_out.mkdir(parents=True, exist_ok=True)
        shutil.copy2(tdir / "peel_traj.lammpstrj", t_out / f"peel_traj_{cid}.lammpstrj")

    if track_id == TRACK_6C:
        bdir = stage_dir / "bonds_raw"
        bdir.mkdir(parents=True, exist_ok=True)
        for st in s6b.STAGE_ORDER:
            src_b = tdir / f"bonds_{st}.dump"
            if src_b.is_file():
                shutil.copy2(src_b, bdir / f"bonds_{st}.dump")


def _assemble_peel_receipt(
    spec: dict[str, Any],
    bed: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    states: dict[str, dict[str, float]],
    marker_txt: str,
    grip_info: dict[str, Any],
    st_form: dict[str, float],
    st_zero: dict[str, float],
    postproc_tdir: Path,
    curve_out_dir: Path,
    stage_dir: Path,
    wall_s: float,
    common_meta: dict[str, Any],
) -> dict[str, Any]:
    """Build the 7C/6C arm receipt from raw files already in stage_dir (shared by RUN_ALL & REFINALIZE_PRESERVED).

    postproc_tdir feeds s5.postprocess_stage5 (RUN_ALL: the LAMMPS workdir); curve_out_dir receives the CSV it
    writes (RUN_ALL: stage_dir itself).  The independent raw recomputation always reads stage_dir.
    """
    cid = spec["case_id"]
    track_id = spec["track_id"]
    cdir = stage_dir / "contacts_raw"

    bond_stats: dict[str, Any] | None = None
    bond_audit: dict[str, Any] | None = None
    if track_id == TRACK_6C:
        bdir = stage_dir / "bonds_raw"
        bond_markers = s6b.parse_bond_engine_markers(marker_txt)
        bond_audit = s6b.analyze_bond_stages(bdir, bond_markers)
        bond_stats = s6b.derive_vgcf_bond_stats_from_audit(bond_audit)
    else:
        nb0 = int(round(states.get("STATE_BONDS_INIT", {}).get("nb", bed["n_bonds"])))
        nb_comp = int(round(states.get("STATE_ZERO", {}).get("nb", nb0)))
        nb_end = int(round(states.get("STATE_BONDS_END", {}).get("nb", nb_comp)))
        bond_stats = {
            "nbonds_init": nb0,
            "nbonds_post_comp": nb_comp,
            "nbonds_end": nb_end,
            "nbonds_broken_comp": max(0, nb0 - nb_comp),
            "nbonds_broken_peel": max(0, nb_comp - nb_end),
        }

    res = s5.postprocess_stage5(spec, bed, ptbl, states, postproc_tdir, curve_out_dir, wall_s, bond_stats=bond_stats)
    peel_params = get_peel_stop_params(spec, A_app_um2=bed["A_app_um2"])
    recomp, ok_rc, rsn_rc = recompute_peel_metrics_from_raw(
        stage_dir / f"pull_trace_{cid}.txt",
        stage_dir / f"peel_curve_{cid}.csv",
        stage_dir / f"atoms_key_endpoints_{cid}.dump",
        cdir / f"pairs_step0_{cid}.dump",
        cdir / f"pairs_end_{cid}.dump",
        bed["A_app_um2"],
        ptbl,
        expected_atom_counts=spec["expected_atom_counts"],
        peel_stop_params=peel_params,
    )
    if not ok_rc or recomp is None:
        raise RuntimeError(f"{cid}: self-recomp failed ({rsn_rc})")

    exact_peak = s6b.compute_exact_contact_metrics(cdir / f"pairs_peak_comp_{cid}.dump", bed["A_app_um2"], ptbl)
    exact_step0 = s6b.compute_exact_contact_metrics(cdir / f"pairs_step0_{cid}.dump", bed["A_app_um2"], ptbl)

    res.update(common_meta)
    res.update(grip_info)
    res["P_fab_target_MPa"] = float(spec["P_form_MPa"])
    res["Ptop_form_MPa"] = round(st_form["Ptop"], 6)
    res["Pbot_form_MPa"] = round(st_form["Pbot"], 6)
    res["P_fab_actual_MPa"] = round(0.5 * (st_form["Ptop"] + st_form["Pbot"]), 6)
    res["P_unload_nominal_MPa"] = 0.0
    res["Pbot_after_unload_MPa"] = round(st_zero["Pbot"], 6)
    res["ke_after_unload"] = round(st_zero["ke"], 6)
    if track_id == TRACK_7C:
        res["P_oper_achieved_MPa_note"] = "legacy_copy_of_STATE_FORM_in_s5_postprocess_use_Pbot_after_unload_MPa"
        res["role_tag"] = spec["role_tag"]
        res["bond_break_stats"] = bond_stats
    else:
        res["condition_tag"] = spec["condition_tag"]
        res["type1_thresh_scale"] = spec["type1_thresh_scale"]
        res["type2_thresh_scale"] = spec["type2_thresh_scale"]
        res["type2_Fcr_nN"] = round(s6b.B2_THRESH_BASE[0] * float(spec["type2_thresh_scale"]), 2)
        res["vgcf_bond_stats"] = bond_stats
        res["bond_stage_type_audit"] = bond_audit

    res["A_app_um2_exact"] = recomp["A_app_um2_exact"]
    res["F_top_max_nN_raw_str"] = recomp["F_top_max_nN_raw_str"]
    res["F_top_max_nN_exact"] = recomp["F_top_max_nN_exact"]
    res["sigma_max_MPa_exact"] = recomp["sigma_max_MPa_exact"]
    res["peel_completion_mode"] = recomp["peel_completion_mode"]
    res["peel_last_step"] = recomp["peel_last_step"]
    res["raw_trace_rows"] = recomp["raw_trace_rows"]
    res["raw_trace_exact_dup_steps"] = recomp["raw_trace_exact_dup_steps"]
    res["raw_trace_tolerant_dup_steps"] = recomp["raw_trace_tolerant_dup_steps"]
    res["raw_trace_conflicting_dup_steps"] = recomp["raw_trace_conflicting_dup_steps"]
    res["trace_boundary_dup_rule"] = recomp["trace_boundary_dup_rule"]
    res["trace_boundary_dup_kept_line"] = recomp["trace_boundary_dup_kept_line"]
    res["trace_boundary_dup_stats"] = recomp["trace_boundary_dup_stats"]
    res["csv_dup_steps"] = recomp["csv_dup_steps"]
    res["dup_steps"] = recomp["curve_qc"]["dup_steps"]
    res["nonfinite_count"] = recomp["curve_qc"]["nonfinite_count"]
    res["curve_qc"] = recomp["curve_qc"]
    res["closing_stress_pct"] = recomp["closing_stress_pct"]
    res["frac_agc_moved_up_exact"] = recomp["frac_agc_moved_up_exact"]
    res["frac_cnf_stayed_bot_exact"] = recomp["frac_cnf_stayed_bot_exact"]
    res["interfacial_contact_loss_frac"] = recomp["interfacial_contact_loss_frac"]
    res["endpoint_atoms_step0"] = recomp["endpoint_atoms_step0"]
    res["endpoint_atoms_step1"] = recomp["endpoint_atoms_step1"]
    res["endpoint_atoms_count"] = recomp["endpoint_atoms_count"]
    res["exact_dR_peak_comp"] = exact_peak
    res["exact_dR_step0"] = exact_step0
    res["contact_area_ratio_start"] = exact_step0["A_real_over_A_app_exact_dR"]
    res["n_total_spheres"] = bed["n_total"]
    return res


def _write_receipt_with_artifacts(stage_dir: Path, res: dict[str, Any]) -> None:
    """Hash every archived file in stage_dir into artifact_sha256s BEFORE writing receipt.json."""
    art_sha: dict[str, str] = {}
    for fp in sorted(stage_dir.rglob("*"), key=lambda x: x.relative_to(stage_dir).as_posix()):
        if fp.is_file() and fp.name != "receipt.json":
            rel = fp.relative_to(stage_dir).as_posix()
            art_sha[rel] = _sha256_file(fp)
    res["artifact_sha256s"] = art_sha
    _atomic_write_json(stage_dir / "receipt.json", res)


def _execute_one_arm(
    spec: dict[str, Any],
    spec_sha256: str,
    code_hashes: dict[str, str],
    lmp_bin: str,
    lmp_qual: dict[str, Any],
    out_dir: Path,
    settled_nw: dict[str, Any] | None,
    nw_settled_sha256: str | None,
    nw_settled_geom_sha256: str | None,
    deadline_monotonic: float | None,
) -> tuple[str, dict[str, Any] | None, str]:
    """Execute one arm in private workdir, stage into .staging/, verify fail-closed, publish atomically."""
    _ensure_standard_radii()
    cid = spec["case_id"]
    track_id = spec["track_id"]

    if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
        return "TIME_LIMIT", None, "deadline_reached_before_start"

    ptbl = s2.build_pair_table_custom(
        W_cc=float(spec["W_CC_Jm2"]),
        W_agc=float(spec["W_AgC_Jm2"]),
        E_cb_gpa=float(spec["E_CB_GPa"]),
        E_cnf_gpa=float(spec["E_CNF_GPa"]),
    )

    staging_root = out_dir / ".staging"
    staging_root.mkdir(parents=True, exist_ok=True)
    stage_dir = staging_root / f"{cid}.{os.getpid()}.{uuid.uuid4().hex[:8]}"
    stage_dir.mkdir(parents=True, exist_ok=True)

    try:
        with tempfile.TemporaryDirectory(prefix=f"wad23_{cid}_") as td:
            tdir = Path(td)
            bed, deck_name, bed_sha, deck_sha = _materialize_arm_inputs(spec, ptbl, settled_nw, tdir)

            rc, stdout_txt, stderr_txt, wall_s, timed_out = _run_lammps_with_deadline(
                lmp_bin, deck_name, tdir, deadline_monotonic
            )
            marker_lines = extract_state_markers(stdout_txt)
            marker_txt = "\n".join(marker_lines) + ("\n" if marker_lines else "")
            (stage_dir / "engine_state_markers.txt").write_text(marker_txt, encoding="utf-8", newline="\n")

            if timed_out:
                _atomic_write_json(
                    stage_dir / "interrupted_meta.json",
                    {"case_id": cid, "status": "INTERRUPTED_TIME_LIMIT", "wall_s": round(wall_s, 2), "utc": _utc_now()},
                )
                _quarantine_dir(stage_dir, out_dir, cid, "time_limit")
                return "TIME_LIMIT", None, "lammps_subprocess_time_limit"

            if rc != 0:
                (stage_dir / "lammps_error_tail.txt").write_text(
                    f"rc={rc}\n--- STDOUT ---\n{stdout_txt[-4000:]}\n--- STDERR ---\n{stderr_txt[-2000:]}\n",
                    encoding="utf-8",
                    newline="\n",
                )
                _quarantine_dir(stage_dir, out_dir, cid, f"lmp_rc_{rc}")
                return "ERROR", None, f"lammps_rc_{rc}"

            states = s6.parse_states(stdout_txt)
            common_meta: dict[str, Any] = {
                "pack_version": PACK_VERSION,
                "track_id": track_id,
                "case_id": cid,
                "spec_sha256": spec_sha256,
                "code_git_sha": _git_head_sha_or_bundle_tag(),
                "code_manifest_sha256": _sha256_bytes(_canonical_json_bytes(code_hashes)),
                "bed_data_sha256": bed_sha,
                "deck_sha256": deck_sha,
                "nw_settled_sha256": nw_settled_sha256,
                "nw_settled_geom_sha256": nw_settled_geom_sha256,
                "lammps_bin_sha256": lmp_qual.get("lammps_bin_sha256"),
                "lammps_version": lmp_qual.get("lammps_version"),
                "grip_method": spec["grip_method"],
                "min_ngrip": int(spec["min_ngrip"]),
                "study_status": spec["study_status"],
                "timestamp_utc": _utc_now(),
                **SCOPE_LABELS,
            }

            if track_id in (TRACK_7C, TRACK_6C):
                grip_info, st_form, st_zero = _parse_peel_markers_strict(spec, marker_txt)
                _stage_peel_raw_files(tdir, stage_dir, cid, track_id)
                res = _assemble_peel_receipt(
                    spec,
                    bed,
                    ptbl,
                    states,
                    marker_txt,
                    grip_info,
                    st_form,
                    st_zero,
                    postproc_tdir=tdir,
                    curve_out_dir=stage_dir,
                    stage_dir=stage_dir,
                    wall_s=wall_s,
                    common_meta=common_meta,
                )
            else:
                # TRACK_8B1_EXT
                grip_info, ok_g, rsn_g = parse_state_grip_strict(marker_txt, require_p95=True)
                if not ok_g or grip_info is None:
                    raise RuntimeError(f"{cid}: invalid STATE_GRIP ({rsn_g})")
                if int(grip_info["n_top_grip"]) < int(spec["min_ngrip"]):
                    raise RuntimeError(f"{cid}: ngrip={grip_info['n_top_grip']} < {spec['min_ngrip']}")
                st_bf, ok_bf, rsn_bf = parse_state_kv_strict(marker_txt, "STATE_FORM", ("Ptop", "Pbot"))
                st_bo, ok_bo, rsn_bo = parse_state_kv_strict(marker_txt, "STATE_OPER", ("Ptop", "Pbot"))
                st_bz, ok_bz, rsn_bz = parse_state_kv_strict(marker_txt, "STATE_ZERO", ("Pbot", "ke"))
                st_bd, ok_bd, rsn_bd = parse_state_kv_strict(marker_txt, "STATE_DONE", ("ux", "uz", "Fx", "Fz"))
                for mk, ok_m, rsn_m in (
                    ("STATE_FORM", ok_bf, rsn_bf),
                    ("STATE_OPER", ok_bo, rsn_bo),
                    ("STATE_ZERO", ok_bz, rsn_bz),
                    ("STATE_DONE", ok_bd, rsn_bd),
                ):
                    if not ok_m:
                        raise RuntimeError(f"{cid}: invalid {mk} ({rsn_m})")
                assert st_bf is not None and st_bo is not None and st_bz is not None and st_bd is not None
                shutil.copy2(tdir / "shear_trace.txt", stage_dir / f"shear_trace_{cid}.txt")
                if (tdir / "shear_traj.lammpstrj").is_file():
                    t_out = stage_dir / "trajectories"
                    t_out.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(tdir / "shear_traj.lammpstrj", t_out / f"shear_traj_{cid}.lammpstrj")
                s_chk, ok_sc, rsn_sc = verify_8b1_shear_trace_strict(stage_dir / f"shear_trace_{cid}.txt", spec, st_bd)
                if not ok_sc or s_chk is None:
                    raise RuntimeError(f"{cid}: strict 8B1 trace verification failed ({rsn_sc})")
                metrics = s8.parse_shear_trace(stage_dir / f"shear_trace_{cid}.txt", bed["A_app_um2"], spec["shear_mode"])
                res = {
                    **spec,
                    **common_meta,
                    **grip_info,
                    **metrics,
                    "P_form_achieved_MPa": round(0.5 * (st_bf["Ptop"] + st_bf["Pbot"]), 3),
                    "P_oper_achieved_MPa": round(0.5 * (st_bo["Ptop"] + st_bo["Pbot"]), 3),
                    "Pbot_after_unload_MPa": round(st_bz["Pbot"], 6),
                    "state_done_ux_um": round(st_bd["ux"], 6),
                    "state_done_uz_um": round(st_bd["uz"], 6),
                    "state_done_Fx_nN": round(st_bd["Fx"], 6),
                    "state_done_Fz_nN": round(st_bd["Fz"], 6),
                    "b1_completion_mode": s_chk["completion_mode"],
                    "b1_last_step": s_chk["last_step"],
                    "A_app_um2": round(float(bed["A_app_um2"]), 6),
                    "n_atoms": len(bed["atoms"]),
                    "n_bonds": len(bed["bonds"]),
                    "wall_s": round(wall_s, 2),
                }

            _write_receipt_with_artifacts(stage_dir, res)

        # Self-verify staged arm BEFORE publishing into out_dir/arms/<cid>
        ok_v, v_reasons, verified_rec, _ = verify_arm_bundle(
            stage_dir,
            spec,
            spec_sha256,
            expected_nw_sha256=nw_settled_sha256,
            expected_lammps_bin_sha256=lmp_qual.get("lammps_bin_sha256"),
            nw_lammps_bin_sha256=(lmp_qual.get("lammps_bin_sha256") if track_id in (TRACK_7C, TRACK_8B1) else None),
            expected_nw_geom_sha256=nw_settled_geom_sha256,
        )
        if not ok_v or verified_rec is None:
            _quarantine_dir(stage_dir, out_dir, cid, f"self_verify_fail_{v_reasons[0] if v_reasons else 'unknown'}")
            return "ERROR", None, f"self_verify_fail:{v_reasons}"

        arms_root = out_dir / "arms"
        arms_root.mkdir(parents=True, exist_ok=True)
        final_dir = arms_root / cid
        if final_dir.exists():
            _quarantine_dir(final_dir, out_dir, cid, "replaced_prior_unverified")
        _replace_path_safe(stage_dir, final_dir)
        return "DONE", verified_rec, "ok"

    except Exception as exc:
        if stage_dir.exists():
            _quarantine_dir(stage_dir, out_dir, cid, "exception")
        return "ERROR", None, str(exc)


# ---------------------------------------------------------------------------
# Settled Nonwoven VGCF Cache Management (s101 verified canonical + s202/s303 manifest & deadline, W23-05/06/08)
# ---------------------------------------------------------------------------
def compute_init_cnf_sha256(seed: int) -> str:
    """Deterministic pre-settle nonwoven CNF geometry fingerprint for one seed (W23-05)."""
    nw0 = s6.build_nonwoven_initial_cnf(seed=int(seed))
    payload = {
        "seed": int(seed),
        "A_app_um2": nw0["A_app_um2"],
        "angles_deg": nw0["angles_deg"],
        "atoms": nw0["atoms"],
        "bonds": nw0["bonds"],
    }
    return _sha256_bytes(_canonical_json_bytes(payload))


def _dec_mod_nonneg(val: Decimal, box_len: Decimal) -> Decimal:
    """Exact non-negative Decimal periodic modulo in [0, box_len) for x/y canonicalization (R4-02)."""
    return ((val % box_len) + box_len) % box_len


def _min_image_diff(a: float, b: float, box_len: float) -> float:
    """Minimum-image unsigned periodic distance on [0, box_len) (R4-02)."""
    d = (a - b) % box_len
    if d > 0.5 * box_len:
        d -= box_len
    return abs(d)


def compute_canonical_bot_grip_ids(atoms: list[Any] | tuple[Any, ...]) -> list[int]:
    """Derive canonical bottom-grip atom IDs matching the settler producer rule (R6-01).

    Selects the 24 lowest-z CNF atoms using explicit ascending (z, atom_id) tie-breaking
    (matching Timsort stability on ID-ordered atoms) and returns their sorted integer IDs.
    """
    atoms_by_id = sorted(atoms, key=lambda a: int(a[0]))
    sorted_by_z = sorted(atoms_by_id, key=lambda a: (float(a[4]), int(a[0])))
    return sorted(int(a[0]) for a in sorted_by_z[:24])


def max_periodic_rel_coord_diff_um(nw_a: dict[str, Any], nw_b: dict[str, Any]) -> float:
    """Boundary-free continuous periodic coordinate equivalence distance between two settled CNFs (R4-02/R6-01).

    Returns math.inf only if box dimensions or atom count/IDs/types/mols differ. Intentionally
    decoupled from bot_grip_ids and cross-bonds so identical CNF coordinates cannot evade duplicate
    detection by mutating grip metadata or bond lists. Anchors lateral (x, y) to the smallest-ID
    atom in each structure and returns max over all atoms of (min_image_dx, min_image_dy, |dz|) in um.
    """
    try:
        lx_a, ly_a = float(nw_a["Lx"]), float(nw_a["Ly"])
        lx_b, ly_b = float(nw_b["Lx"]), float(nw_b["Ly"])
    except Exception:
        return math.inf
    if not (math.isfinite(lx_a) and math.isfinite(ly_a) and math.isfinite(lx_b) and math.isfinite(ly_b)):
        return math.inf
    if lx_a <= 0.0 or ly_a <= 0.0 or abs(lx_a - lx_b) > 1e-12 or abs(ly_a - ly_b) > 1e-12:
        return math.inf

    atoms_a = sorted(nw_a.get("atoms", []), key=lambda a: int(a[0]))
    atoms_b = sorted(nw_b.get("atoms", []), key=lambda a: int(a[0]))
    if len(atoms_a) != len(atoms_b) or not atoms_a:
        return math.inf

    x0_a = float(atoms_a[0][2]) % lx_a
    y0_a = float(atoms_a[0][3]) % ly_a
    x0_b = float(atoms_b[0][2]) % lx_b
    y0_b = float(atoms_b[0][3]) % ly_b
    max_err = 0.0
    for aa, ab in zip(atoms_a, atoms_b):
        if int(aa[0]) != int(ab[0]) or int(aa[1]) != int(ab[1]) or int(aa[7]) != int(ab[7]):
            return math.inf
        dxa = (float(aa[2]) - x0_a) % lx_a
        dya = (float(aa[3]) - y0_a) % ly_a
        dxb = (float(ab[2]) - x0_b) % lx_b
        dyb = (float(ab[3]) - y0_b) % ly_b
        err = max(
            _min_image_diff(dxa, dxb, lx_a),
            _min_image_diff(dya, dyb, ly_a),
            abs(float(aa[4]) - float(ab[4])),
        )
        if err > max_err:
            max_err = err
    return max_err


def _get_canonical_s101_nw() -> dict[str, Any] | None:
    """Load and SHA-verify the canonical s101 settled nonwoven CNF once for boundary-free periodic comparison (R4-02)."""
    global _CANONICAL_S101_NW_CACHE
    if _CANONICAL_S101_NW_CACHE is not None:
        return _CANONICAL_S101_NW_CACHE
    p = REPO_ROOT / DEFAULT_NW_S101_REL
    if not p.is_file():
        return None
    raw = p.read_bytes()
    if _sha256_bytes(raw) != CANONICAL_NW_S101_SHA256:
        raise RuntimeError("Canonical s101 settled nonwoven reference file SHA-256 mismatch")
    _CANONICAL_S101_NW_CACHE = json.loads(raw.decode("utf-8"))
    return _CANONICAL_S101_NW_CACHE


def compute_settled_nw_geometry_sha256(nw: dict[str, Any]) -> str:
    """Canonical periodic engine-input geometry fingerprint of settled nonwoven CNF (R2-D/R3-01/R4-02).

    Excludes species material properties (diam, rho), anchors lateral (x, y) relative to the
    smallest-ID atom and folds into [0, Lx) x [0, Ly) in full-precision Decimal BEFORE rounding,
    then quantizes relative (dx, dy, z) to 1e-6 um (ROUND_HALF_EVEN, wrapping >= L_q to 0) so
    any periodic image shift or arbitrary rigid lateral translation (including half-ULP shifts at
    the 1e-8 um bed.data digit) maps to the exact same fingerprint.
    """
    lx_d = Decimal(str(float(nw["Lx"])))
    ly_d = Decimal(str(float(nw["Ly"])))
    lx_q = lx_d.quantize(NW_GEOM_QUANT_UM, rounding=ROUND_HALF_EVEN)
    ly_q = ly_d.quantize(NW_GEOM_QUANT_UM, rounding=ROUND_HALF_EVEN)
    zero_q = Decimal("0.000000")
    atoms_sorted = sorted(nw["atoms"], key=lambda a: int(a[0]))
    if atoms_sorted:
        x0 = _dec_mod_nonneg(Decimal(str(float(atoms_sorted[0][2]))), lx_d)
        y0 = _dec_mod_nonneg(Decimal(str(float(atoms_sorted[0][3]))), ly_d)
    else:
        x0 = Decimal("0")
        y0 = Decimal("0")
    norm_atoms = []
    for a in atoms_sorted:
        xw_raw = _dec_mod_nonneg(Decimal(str(float(a[2]))) - x0, lx_d)
        yw_raw = _dec_mod_nonneg(Decimal(str(float(a[3]))) - y0, ly_d)
        z_raw = Decimal(str(float(a[4])))
        xw_q = xw_raw.quantize(NW_GEOM_QUANT_UM, rounding=ROUND_HALF_EVEN)
        if xw_q >= lx_q:
            xw_q = zero_q
        yw_q = yw_raw.quantize(NW_GEOM_QUANT_UM, rounding=ROUND_HALF_EVEN)
        if yw_q >= ly_q:
            yw_q = zero_q
        z_q = z_raw.quantize(NW_GEOM_QUANT_UM, rounding=ROUND_HALF_EVEN)
        norm_atoms.append(
            [
                int(a[0]),
                int(a[1]),
                int(a[7]),
                f"{xw_q:.6f}",
                f"{yw_q:.6f}",
                f"{z_q:.6f}",
            ]
        )
    payload = {
        "Lx": f"{lx_q:.6f}",
        "Ly": f"{ly_q:.6f}",
        "atoms": norm_atoms,
        "bonds": sorted(
            [[int(b[0]), min(int(b[1]), int(b[2])), max(int(b[1]), int(b[2]))] for b in nw["bonds"]]
        ),
        "bot_grip_ids": sorted(int(i) for i in nw["bot_grip_ids"]),
    }
    return _sha256_bytes(_canonical_json_bytes(payload))


def _load_and_validate_nw_json(path: Path, seed: int) -> tuple[dict[str, Any], str, str]:
    """Validate settled nonwoven JSON bytes, schema, primary periodic bounds, material properties, and canonical file+geometry SHA (W23-05/R2-D/R3-01/R4-02)."""
    raw_bytes = path.read_bytes()
    sha = _sha256_bytes(raw_bytes)
    if seed == 101 and sha != CANONICAL_NW_S101_SHA256:
        raise RuntimeError(
            f"s101 settled nonwoven cache SHA-256 mismatch: got {sha}, expected {CANONICAL_NW_S101_SHA256}"
        )
    if seed != 101 and sha == CANONICAL_NW_S101_SHA256:
        raise RuntimeError(f"s{seed} settled nonwoven cache collides with canonical s101 bytes ({sha[:16]})")
    nw = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(nw, dict) or "atoms" not in nw or "bonds" not in nw or "bot_grip_ids" not in nw:
        raise RuntimeError(f"Invalid settled nonwoven JSON schema: {path}")
    nw0 = s6.build_nonwoven_initial_cnf(seed=int(seed))
    for dim_key in ("Lx", "Ly", "A_app_um2"):
        dv = nw.get(dim_key)
        if not isinstance(dv, (int, float)) or isinstance(dv, bool) or not math.isfinite(float(dv)):
            raise RuntimeError(f"s{seed} settled nonwoven cache invalid {dim_key}")
        if abs(float(dv) - float(nw0[dim_key])) > 1e-12:
            raise RuntimeError(f"s{seed} settled nonwoven cache {dim_key} mismatch vs seed {seed} initial CNF")
    lx_box = float(nw0["Lx"])
    ly_box = float(nw0["Ly"])
    if nw.get("angles_deg") != nw0["angles_deg"]:
        raise RuntimeError(f"s{seed} settled nonwoven cache angles_deg does not match seed {seed} initial geometry")
    if not isinstance(nw["atoms"], list) or len(nw["atoms"]) != len(nw0["atoms"]):
        raise RuntimeError(f"s{seed} settled nonwoven cache atom count mismatch")
    atoms_t = [tuple(a) for a in nw["atoms"]]
    bonds_t = [tuple(b) for b in nw["bonds"]]
    for a_got, a_exp in zip(atoms_t, nw0["atoms"]):
        if len(a_got) != 8 or a_got[0] != a_exp[0] or a_got[1] != a_exp[1] or a_got[7] != a_exp[7]:
            raise RuntimeError(f"s{seed} settled nonwoven cache atom id/type/mol mismatch vs seed {seed} initial CNF")
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v)) for v in a_got[2:7]):
            raise RuntimeError(f"s{seed} settled nonwoven cache has nonfinite atom coordinate/property")
        # R4-02: enforce primary periodic box contract matching the live settler [0, Lx) x [0, Ly)
        if not (0.0 <= float(a_got[2]) < lx_box) or not (0.0 <= float(a_got[3]) < ly_box):
            raise RuntimeError(
                f"s{seed} settled nonwoven cache atom {a_got[0]} x/y outside primary periodic cell [0,{lx_box})x[0,{ly_box}) (R4-02)"
            )
        # R3-01: validate species material properties (diam, rho) independently against registered nw0 values!
        if abs(float(a_got[5]) - float(a_exp[5])) > 1e-12 or f"{float(a_got[5]):.8f}" != f"{float(a_exp[5]):.8f}":
            raise RuntimeError(f"s{seed} settled nonwoven cache atom diameter mismatch vs registered CNF species")
        if abs(float(a_got[6]) - float(a_exp[6])) > 1e-12 or f"{float(a_got[6]):.6f}" != f"{float(a_exp[6]):.6f}":
            raise RuntimeError(f"s{seed} settled nonwoven cache atom density mismatch vs registered CNF species")
    z_max_exp = max(float(a[4]) + 0.5 * float(a[5]) for a in atoms_t)
    z_max_got = nw.get("z_cnf_max_init")
    if not isinstance(z_max_got, (int, float)) or isinstance(z_max_got, bool) or not math.isfinite(float(z_max_got)) or abs(float(z_max_got) - z_max_exp) > 1e-8:
        raise RuntimeError(f"s{seed} settled nonwoven cache z_cnf_max_init inconsistent with atom coordinates")
    if bonds_t[: len(nw0["bonds"])] != list(nw0["bonds"]):
        raise RuntimeError(f"s{seed} settled nonwoven cache intra-fiber bonds mismatch vs seed {seed} initial CNF")
    bg = nw.get("bot_grip_ids")
    valid_ids = {int(a[0]) for a in atoms_t}
    if (
        not isinstance(bg, list)
        or len(bg) != 24
        or not all(isinstance(i, int) and not isinstance(i, bool) for i in bg)
        or len(set(bg)) != 24
        or not set(bg).issubset(valid_ids)
    ):
        raise RuntimeError(f"s{seed} settled nonwoven cache invalid bot_grip_ids")
    expected_bg = compute_canonical_bot_grip_ids(atoms_t)
    if bg != expected_bg:
        raise RuntimeError(
            f"s{seed} settled nonwoven cache bot_grip_ids mismatch vs canonical lowest-24 atoms (R6-01): "
            f"got {bg}, expected {expected_bg}"
        )
    nw["atoms"] = atoms_t
    nw["bonds"] = bonds_t
    geom_sha = compute_settled_nw_geometry_sha256(nw)
    if seed == 101 and geom_sha != CANONICAL_NW_S101_GEOM_SHA256:
        raise RuntimeError(
            f"s101 settled nonwoven geometry SHA-256 mismatch: got {geom_sha}, expected {CANONICAL_NW_S101_GEOM_SHA256}"
        )
    if seed != 101 and geom_sha == CANONICAL_NW_S101_GEOM_SHA256:
        raise RuntimeError(f"s{seed} settled nonwoven geometry collides with canonical s101 geometry ({geom_sha[:16]})")
    if seed != 101:
        s101_ref = _get_canonical_s101_nw()
        if s101_ref is not None:
            diff_s101 = max_periodic_rel_coord_diff_um(nw, s101_ref)
            if diff_s101 < NW_PERIODIC_DUP_TOL_UM:
                raise RuntimeError(
                    f"s{seed} settled nonwoven geometry periodically matches canonical s101 within {diff_s101:.3e} um (R4-02)"
                )
    return nw, sha, geom_sha


def validate_nw_cache_entry(
    nw_root: Path,
    seed: int,
    expected_lammps_bin_sha256: str | None = None,
) -> tuple[str | None, str | None, dict[str, Any] | None, bool, str]:
    """Fail-closed validation of out_dir/nw_cache/_settled_nonwoven_cnf_s{seed}.json + nw_cache_manifest.json (W23-05/R2-D)."""
    fp = nw_root / f"_settled_nonwoven_cnf_s{seed}.json"
    if not fp.is_file():
        return None, None, None, False, f"missing_nw_cache_file:s{seed}"
    try:
        nw_cur, file_sha, geom_sha = _load_and_validate_nw_json(fp, seed)
    except Exception as exc:
        return None, None, None, False, f"invalid_nw_cache_json:s{seed}:{exc}"

    mp = nw_root / NW_MANIFEST_NAME
    if not mp.is_file():
        return None, None, None, False, f"missing_nw_cache_manifest:s{seed}"
    try:
        manifest = json.loads(mp.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, None, None, False, f"corrupt_nw_cache_manifest:{exc}"
    entries = manifest.get("seeds") if isinstance(manifest, dict) else None
    if not isinstance(entries, dict):
        return None, None, None, False, "invalid_nw_cache_manifest_schema"

    # Cross-seed duplicate settled_file_sha256 AND settled_geom_sha256 check across manifest AND sibling files on disk!
    seen_file_shas: dict[str, str] = {}
    seen_geom_shas: dict[str, str] = {}
    for sk, sv in entries.items():
        if not isinstance(sv, dict):
            continue
        fsh = sv.get("settled_file_sha256")
        if isinstance(fsh, str):
            if fsh in seen_file_shas and seen_file_shas[fsh] != sk:
                return None, None, None, False, f"nw_cache_cross_seed_file_sha_collision:{seen_file_shas[fsh]}_{sk}"
            seen_file_shas[fsh] = sk
        gsh = sv.get("settled_geom_sha256")
        if isinstance(gsh, str):
            if gsh in seen_geom_shas and seen_geom_shas[gsh] != sk:
                return None, None, None, False, f"nw_cache_cross_seed_geom_sha_collision:{seen_geom_shas[gsh]}_{sk}"
            seen_geom_shas[gsh] = sk

    for other_fp in sorted(nw_root.glob("_settled_nonwoven_cnf_s*.json")):
        if other_fp == fp:
            continue
        m_sd = re.fullmatch(r"_settled_nonwoven_cnf_s(\d+)\.json", other_fp.name)
        if not m_sd:
            continue
        other_sd = int(m_sd.group(1))
        try:
            other_nw = json.loads(other_fp.read_text(encoding="utf-8"))
            if isinstance(other_nw, dict) and "atoms" in other_nw and "bonds" in other_nw and "bot_grip_ids" in other_nw:
                other_g = compute_settled_nw_geometry_sha256(other_nw)
                if other_g == geom_sha:
                    return None, None, None, False, f"nw_cache_disk_geom_collision:s{seed}_vs_s{other_sd}"
                diff_sib = max_periodic_rel_coord_diff_um(nw_cur, other_nw)
                if diff_sib < NW_PERIODIC_DUP_TOL_UM:
                    return None, None, None, False, f"nw_cache_disk_periodic_geom_collision:s{seed}_vs_s{other_sd}:{diff_sib:.3e}"
        except Exception:
            pass

    ent = entries.get(f"s{seed}")
    if not isinstance(ent, dict):
        return None, None, None, False, f"missing_nw_manifest_entry:s{seed}"
    if ent.get("seed") != int(seed):
        return None, None, None, False, f"nw_manifest_seed_mismatch:s{seed}"
    if ent.get("init_cnf_sha256") != compute_init_cnf_sha256(seed):
        return None, None, None, False, f"nw_manifest_init_cnf_sha_mismatch:s{seed}"
    if ent.get("settled_file_sha256") != file_sha:
        return None, None, None, False, f"nw_manifest_file_sha_mismatch:s{seed}"
    if ent.get("settled_geom_sha256") != geom_sha:
        return None, None, None, False, f"nw_manifest_geom_sha_mismatch:s{seed}"
    if seed != 101 and ent.get("settled_geom_sha256") == CANONICAL_NW_S101_GEOM_SHA256:
        return None, None, None, False, f"nw_manifest_geom_collides_with_s101:s{seed}"
    # R3-02: restrict manifest origin per seed AND require a valid full 64-hex settling engine SHA for s202/s303 unconditionally!
    if int(seed) == 101:
        if ent.get("origin") != "CANONICAL_AUDITED_STAGE6_S101":
            return None, None, None, False, f"nw_manifest_invalid_origin_for_s101:s{seed}"
    else:
        if ent.get("origin") not in (
            "SETTLED_LIVE_WITH_QUALIFIED_LMP",
            "IMPORTED_MANIFEST_VERIFIED_CACHE",
        ):
            return None, None, None, False, f"nw_manifest_invalid_origin_for_seed:s{seed}"
        ent_lmp = ent.get("lammps_bin_sha256")
        if not _is_valid_full_sha256(ent_lmp):
            return None, None, None, False, f"nw_manifest_missing_or_invalid_lammps_bin_sha256:s{seed}"
        if expected_lammps_bin_sha256 is not None and ent_lmp != expected_lammps_bin_sha256:
            return None, None, None, False, f"nw_manifest_lammps_bin_mismatch:s{seed}"
    return file_sha, geom_sha, ent, True, "ok"


def settle_nonwoven_cnf_with_deadline(
    lmp_bin: str,
    seed: int,
    deadline_monotonic: float | None,
) -> dict[str, Any]:
    """Deadline-aware wrapper matching s6.gravity_settle_nonwoven_cnf physics 1:1 while honoring --limit-s (W23-08)."""
    if deadline_monotonic is not None and time.monotonic() >= deadline_monotonic:
        raise PackTimeLimitExceeded(f"settle_s{seed}_deadline_before_start")

    init_bed = s6.build_nonwoven_initial_cnf(seed=int(seed))
    Lx, Ly, A_app = init_bed["Lx"], init_bed["Ly"], init_bed["A_app_um2"]
    ptbl = s2.build_pair_table_custom(E_cnf_gpa=20.0)
    pair_lines = ["pair_style granular"]
    for (i, j), (E_in, eta, nu, gamma, _) in sorted(ptbl.items()):
        pair_lines.append(
            f"pair_coeff {i} {j} jkr {E_in:.6e} {eta:.6e} {nu:.4f} {gamma:.4f} "
            f"tangential mindlin NULL 1.0 0.30 damping viscoelastic"
        )
    pair_lines += [
        "bond_style bpm/rotational overlay/pair yes smooth no break no",
        "bond_coeff 1 1.9635e7 1.8880e6 1.4750e4 1.9175e4 0 0 0 0 180.0 55.0 0.40 0.45",
        "bond_coeff 2 2.0000e6 1.0000e6 5.0000e3 5.0000e3 0 0 0 0 60.0 40.0 0.20 0.25",
    ]
    with tempfile.TemporaryDirectory(prefix=f"wad23_settle_s{seed}_") as td:
        tdir = Path(td)
        s1.write_lammps_data(init_bed, tdir / "init_cnf.data")
        deck = f"""units micro
dimension 3
boundary p p f
atom_style bpm/sphere
atom_modify map yes
newton on off
comm_modify vel yes cutoff 0.55
special_bonds lj/coul 1.0 1.0 1.0

read_data init_cnf.data extra/bond/per/atom 8 extra/special/per/atom 16
set group all quat 1 0 0 0

{chr(10).join(pair_lines)}

neighbor 0.15 bin
neigh_modify delay 0 every 1 check yes

variable z_base equal {init_bed['z_top_start']:.8f}
variable s0 equal 0
variable v_p equal 0.0
variable ztop equal "v_z_base + v_v_p * (step - v_s0) * dt"

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix wtop all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane NULL v_ztop contacts
fix grav all gravity 3.0e-3 vector 0.0 0.0 -1.0
fix fdrag all viscous 0.25
fix int all nve/bpm/sphere

compute ftop all reduce sum f_wtop[4]
variable Ptop equal "-c_ftop / ({A_app:.4f} * 1000.0)"

timestep 5.0e-6
thermo 10000
thermo_style custom step v_ztop v_Ptop ke

run 50000

variable P_tgt equal 1.0
variable i loop 300
label seat_loop
  run 500 pre yes post no
  variable zcur equal $(v_ztop)
  variable pcur equal $(v_Ptop)
  variable scur equal $(step)
  if "${{pcur}} < 0.02" then &
    "variable vp_new equal -0.60" &
  else &
    "variable vp_new equal 0.15*(v_pcur-v_P_tgt)/1.0"
  if "${{vp_new}} > 0.25" then "variable vp_new equal 0.25"
  if "${{vp_new}} < -0.60" then "variable vp_new equal -0.60"
  variable z_base equal ${{zcur}}
  variable s0 equal ${{scur}}
  variable v_p equal ${{vp_new}}
next i
jump SELF seat_loop

thermo_style custom step ke
variable Ptop delete
unfix wtop
uncompute ftop
run 20000
unfix grav
run 15000

dump dfin all custom 1 settled.dump id type mol x y z
run 0
"""
        (tdir / "in.settle").write_text(deck, encoding="utf-8", newline="\n")
        rc, stdout_txt, stderr_txt, _, timed_out = _run_lammps_with_deadline(
            lmp_bin, "in.settle", tdir, deadline_monotonic
        )
        if timed_out:
            raise PackTimeLimitExceeded(f"settle_s{seed}_lammps_time_limit")
        if rc != 0:
            raise RuntimeError(f"Nonwoven gravity settle s{seed} failed (rc={rc}):\n{stdout_txt[-1500:]}\n{stderr_txt[-800:]}")

        lines = (tdir / "settled.dump").read_text(encoding="utf-8").splitlines()
        idx = next(i for i, ln in enumerate(lines) if ln.startswith("ITEM: ATOMS"))
        settled: dict[int, tuple[int, int, float, float, float]] = {}
        for ln in lines[idx + 1 :]:
            parts = ln.split()
            if len(parts) < 6:
                continue
            aid, atype, amol = int(parts[0]), int(parts[1]), int(parts[2])
            x, y, z = float(parts[3]) % Lx, float(parts[4]) % Ly, float(parts[5])
            if x >= Lx or x < 0.0:
                x = 0.0
            if y >= Ly or y < 0.0:
                y = 0.0
            settled[aid] = (atype, amol, x, y, z)

    if len(settled) != init_bed["n_cnf"]:
        raise RuntimeError(f"Settled atom count mismatch s{seed}: {len(settled)} vs {init_bed['n_cnf']}")
    d_cnf, r_cnf, rho_cnf = 0.25, 0.125, s1.RHO_BY_TYPE[1]
    z_min_raw = min(v[4] for v in settled.values())
    z_shift = r_cnf - z_min_raw
    atoms: list[tuple[int, int, float, float, float, float, float, int]] = []
    for aid in sorted(settled):
        atype, amol, x, y, z = settled[aid]
        atoms.append((aid, atype, x, y, z + z_shift, d_cnf, rho_cnf, amol))

    bonds: list[tuple[int, int, int]] = list(init_bed["bonds"])
    pair_candidates: list[tuple[float, int, int, int, int]] = []
    for i in range(len(atoms)):
        id_a, _, xa, ya, za, _, _, ma = atoms[i]
        for j in range(i + 1, len(atoms)):
            id_b, _, xb, yb, zb, _, _, mb = atoms[j]
            if ma == mb:
                continue
            ddx = xa - xb
            if ddx > 0.5 * Lx:
                ddx -= Lx
            elif ddx < -0.5 * Lx:
                ddx += Lx
            ddy = ya - yb
            if ddy > 0.5 * Ly:
                ddy -= Ly
            elif ddy < -0.5 * Ly:
                ddy += Ly
            d = math.sqrt(ddx * ddx + ddy * ddy + (za - zb) ** 2)
            if d <= 0.310:
                pair_candidates.append((d, id_a, id_b, ma, mb))
    pair_candidates.sort()
    used_beads_per_molpair: dict[tuple[int, int], list[tuple[float, float, float]]] = {}
    n_cross = 0
    for _, id_a, id_b, ma, mb in pair_candidates:
        key = (min(ma, mb), max(ma, mb))
        xa, ya, za = atoms[id_a - 1][2:5]
        prev = used_beads_per_molpair.get(key, [])
        too_close = False
        for px, py, pz in prev:
            ddx = xa - px
            if ddx > 0.5 * Lx:
                ddx -= Lx
            elif ddx < -0.5 * Lx:
                ddx += Lx
            ddy = ya - py
            if ddy > 0.5 * Ly:
                ddy -= Ly
            elif ddy < -0.5 * Ly:
                ddy += Ly
            if math.sqrt(ddx * ddx + ddy * ddy + (za - pz) ** 2) < 0.55:
                too_close = True
                break
        if not too_close:
            bonds.append((2, id_a, id_b))
            used_beads_per_molpair.setdefault(key, []).append((xa, ya, za))
            n_cross += 1

    sorted_by_z = sorted(atoms, key=lambda a: (float(a[4]), int(a[0])))
    bot_grip_ids = compute_canonical_bot_grip_ids(atoms)
    z_cnf_max = max(a[4] for a in atoms) + r_cnf
    z_cnf_top20_std = statistics.pstdev([a[4] for a in sorted_by_z[-20:]])
    return {
        "Lx": Lx,
        "Ly": Ly,
        "A_app_um2": A_app,
        "z_cnf_max_init": z_cnf_max,
        "z_top_start": z_cnf_max + 0.05,
        "z_box_hi": z_cnf_max + 1.20,
        "n_cnf": len(atoms),
        "n_cross_bonds": n_cross,
        "n_cb": 0,
        "n_ag": 0,
        "n_total": len(atoms),
        "n_bonds": len(bonds),
        "bot_grip_ids": bot_grip_ids,
        "settled_height_um": round(z_cnf_max, 5),
        "phi_cnf_settled": round(len(atoms) * (4.0 / 3.0) * math.pi * (r_cnf ** 3) / (A_app * z_cnf_max), 5),
        "top_roughness_std_um": round(z_cnf_top20_std, 5),
        "angles_deg": init_bed["angles_deg"],
        "atoms": atoms,
        "bonds": bonds,
    }


def _read_or_init_nw_manifest(cache_root: Path) -> dict[str, Any]:
    mp = cache_root / NW_MANIFEST_NAME
    if mp.is_file():
        try:
            obj = json.loads(mp.read_text(encoding="utf-8"))
            if isinstance(obj, dict) and isinstance(obj.get("seeds"), dict):
                return obj
        except Exception:
            pass
    return {"pack_version": PACK_VERSION, "seeds": {}}


def prepare_settled_nonwoven_caches(
    needed_seeds: list[int],
    lmp_bin: str,
    lmp_bin_sha256: str | None,
    out_dir: Path,
    nw_cache_dir: Path | None,
    workers: int,
    deadline_monotonic: float | None,
) -> tuple[dict[int, dict[str, Any]], dict[int, str], dict[int, str], list[int]]:
    """Load/validate manifest-bound nonwoven mats (file+geometry SHA) or settle live under global deadline (W23-05/06/08, R2-D)."""
    cache_root = out_dir / "nw_cache"
    cache_root.mkdir(parents=True, exist_ok=True)
    manifest = _read_or_init_nw_manifest(cache_root)
    settled_map: dict[int, dict[str, Any]] = {}
    sha_map: dict[int, str] = {}
    geom_sha_map: dict[int, str] = {}
    timed_out_seeds: list[int] = []
    to_settle: list[int] = []

    default_s101 = REPO_ROOT / DEFAULT_NW_S101_REL

    def _assert_unique_geom(sd_cur: int, nw_cur: dict[str, Any], g_sha: str) -> None:
        for other_sd, other_g in geom_sha_map.items():
            if other_sd != sd_cur and other_g == g_sha:
                raise RuntimeError(f"Cross-seed settled nonwoven geometry collision: s{sd_cur} == s{other_sd} ({g_sha[:16]})")
        for other_sd, other_nw in settled_map.items():
            if other_sd != sd_cur:
                diff_p = max_periodic_rel_coord_diff_um(nw_cur, other_nw)
                if diff_p < NW_PERIODIC_DUP_TOL_UM:
                    raise RuntimeError(
                        f"Cross-seed periodic settled nonwoven geometry collision: s{sd_cur} ~= s{other_sd} (max_diff={diff_p:.3e} um)"
                    )
        for sk, sv in manifest.get("seeds", {}).items():
            if sk != f"s{sd_cur}" and isinstance(sv, dict) and sv.get("settled_geom_sha256") == g_sha:
                raise RuntimeError(f"Cross-seed manifest settled geometry collision: s{sd_cur} == {sk} ({g_sha[:16]})")

    for sd in sorted(set(needed_seeds)):
        dst = cache_root / f"_settled_nonwoven_cnf_s{sd}.json"
        # 1) Reuse already-validated local cache in out_dir/nw_cache if manifest, geometry & engine match
        existing_sha, existing_geom, _, ok_ex, rsn_ex = validate_nw_cache_entry(
            cache_root, sd, expected_lammps_bin_sha256=lmp_bin_sha256
        )
        if ok_ex and existing_sha is not None and existing_geom is not None:
            nw, sha, g_sha = _load_and_validate_nw_json(dst, sd)
            _assert_unique_geom(sd, nw, g_sha)
            settled_map[sd] = nw
            sha_map[sd] = sha
            geom_sha_map[sd] = g_sha
            print(f"[NW-CACHE s{sd}] Reused verified H={nw.get('settled_height_um')} um sha={sha[:16]} geom={g_sha[:12]}", flush=True)
            continue
        if dst.is_file() and "lammps_bin_mismatch" in rsn_ex:
            old_ent = manifest.get("seeds", {}).get(f"s{sd}", {})
            _preserve_prior_engine_dir(dst, out_dir, str(old_ent.get("lammps_bin_sha256") or "prior"), f"nw_s{sd}.json")

        # 2) Import canonical s101 OR strictly manifest-verified external cache (W23-05/R2-D)
        imported = False
        if sd == 101:
            for cand in ([nw_cache_dir / "_settled_nonwoven_cnf_s101.json"] if nw_cache_dir else []) + [default_s101]:
                if cand.is_file():
                    nw, sha, g_sha = _load_and_validate_nw_json(cand, 101)
                    _assert_unique_geom(101, nw, g_sha)
                    tmp = dst.parent / f".{dst.name}.tmp.{os.getpid()}"
                    shutil.copy2(cand, tmp)
                    _replace_path_safe(tmp, dst)
                    manifest["seeds"]["s101"] = {
                        "seed": 101,
                        "origin": "CANONICAL_AUDITED_STAGE6_S101",
                        "init_cnf_sha256": compute_init_cnf_sha256(101),
                        "settled_file_sha256": sha,
                        "settled_geom_sha256": g_sha,
                        "lammps_bin_sha256": lmp_bin_sha256,
                        "recorded_utc": _utc_now(),
                    }
                    _atomic_write_json(cache_root / NW_MANIFEST_NAME, manifest)
                    settled_map[101] = nw
                    sha_map[101] = sha
                    geom_sha_map[101] = g_sha
                    imported = True
                    print(f"[NW-CACHE s101] Loaded canonical H={nw.get('settled_height_um')} um sha={sha[:16]} geom={g_sha[:12]}", flush=True)
                    break
        elif nw_cache_dir is not None and (nw_cache_dir / f"_settled_nonwoven_cnf_s{sd}.json").is_file():
            # External s202/s303 cache MUST carry a valid nw_cache_manifest.json proving (init_cnf, settled_geom, file_sha, 64-hex engine SHA)!
            ext_sha, ext_geom, ext_ent, ok_ext, rsn_ext = validate_nw_cache_entry(
                nw_cache_dir, sd, expected_lammps_bin_sha256=lmp_bin_sha256
            )
            if not ok_ext or ext_sha is None or ext_geom is None or ext_ent is None:
                raise RuntimeError(f"Unverified external nw_cache for s{sd} ({rsn_ext}); refusing unmanifested/mismatched seed cache.")
            ext_lmp = ext_ent.get("lammps_bin_sha256")
            if not _is_valid_full_sha256(ext_lmp):
                raise RuntimeError(f"External nw_cache for s{sd} missing valid 64-hex lammps_bin_sha256 (R3-02)")
            if lmp_bin_sha256 is not None and ext_lmp != lmp_bin_sha256:
                raise RuntimeError(f"External nw_cache for s{sd} lammps_bin_sha256 mismatch (R3-02)")
            cand = nw_cache_dir / f"_settled_nonwoven_cnf_s{sd}.json"
            nw, sha, g_sha = _load_and_validate_nw_json(cand, sd)
            _assert_unique_geom(sd, nw, g_sha)
            tmp = dst.parent / f".{dst.name}.tmp.{os.getpid()}"
            shutil.copy2(cand, tmp)
            _replace_path_safe(tmp, dst)
            manifest["seeds"][f"s{sd}"] = {
                "seed": sd,
                "origin": "IMPORTED_MANIFEST_VERIFIED_CACHE",
                "init_cnf_sha256": compute_init_cnf_sha256(sd),
                "settled_file_sha256": sha,
                "settled_geom_sha256": g_sha,
                "lammps_bin_sha256": ext_lmp,
                "recorded_utc": _utc_now(),
            }
            _atomic_write_json(cache_root / NW_MANIFEST_NAME, manifest)
            settled_map[sd] = nw
            sha_map[sd] = sha
            geom_sha_map[sd] = g_sha
            imported = True
            print(f"[NW-CACHE s{sd}] Imported manifest-verified H={nw.get('settled_height_um')} um sha={sha[:16]} geom={g_sha[:12]}", flush=True)

        if not imported:
            to_settle.append(sd)

    if to_settle:
        def _settle_one(sd: int) -> tuple[int, dict[str, Any] | None, str | None, str | None, bool]:
            print(f"[NW-SETTLE s{sd}] Running deadline-aware gravity_settle_nonwoven_cnf...", flush=True)
            try:
                nw = settle_nonwoven_cnf_with_deadline(lmp_bin, sd, deadline_monotonic)
            except PackTimeLimitExceeded:
                return sd, None, None, None, True
            dst = cache_root / f"_settled_nonwoven_cnf_s{sd}.json"
            _atomic_write_json(dst, nw)
            nw_loaded, sha, g_sha = _load_and_validate_nw_json(dst, sd)
            return sd, nw_loaded, sha, g_sha, False

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(to_settle), max(1, workers))) as ex:
            futs = [ex.submit(_settle_one, sd) for sd in to_settle]
            for fut in concurrent.futures.as_completed(futs):
                sd, nw, sha, g_sha, timed_out = fut.result()
                if timed_out or nw is None or sha is None or g_sha is None:
                    timed_out_seeds.append(sd)
                    print(f"[NW-SETTLE TIME-LIMIT] s{sd}", flush=True)
                else:
                    if not _is_valid_full_sha256(lmp_bin_sha256):
                        raise RuntimeError(f"Cannot record live-settled s{sd} without valid 64-hex lammps_bin_sha256 (R3-02)")
                    _assert_unique_geom(sd, nw, g_sha)
                    manifest["seeds"][f"s{sd}"] = {
                        "seed": sd,
                        "origin": "SETTLED_LIVE_WITH_QUALIFIED_LMP",
                        "init_cnf_sha256": compute_init_cnf_sha256(sd),
                        "settled_file_sha256": sha,
                        "settled_geom_sha256": g_sha,
                        "lammps_bin_sha256": lmp_bin_sha256,
                        "recorded_utc": _utc_now(),
                    }
                    _atomic_write_json(cache_root / NW_MANIFEST_NAME, manifest)
                    settled_map[sd] = nw
                    sha_map[sd] = sha
                    geom_sha_map[sd] = g_sha
                    print(f"[NW-SETTLE s{sd}] Done H={nw.get('settled_height_um')} um sha={sha[:16]} geom={g_sha[:12]}", flush=True)

    return settled_map, sha_map, geom_sha_map, sorted(timed_out_seeds)


# ---------------------------------------------------------------------------
# CHECK_ONLY Mode (0 LAMMPS production steps)
# ---------------------------------------------------------------------------
def run_check_only(qualify_lmp: bool, lmp_bin: str) -> dict[str, Any]:
    """Verify all 9 source hashes, deterministic 23-run deck invariants, and optional LAMMPS qualification."""
    _ensure_standard_radii()
    code_hashes = collect_code_hashes()
    specs = build_followup_23run_specs()

    # Verify canonical s101 settled cache if present in repo
    s101_path = REPO_ROOT / DEFAULT_NW_S101_REL
    s101_sha = _sha256_file(s101_path) if s101_path.is_file() else None
    if s101_sha is not None and s101_sha != CANONICAL_NW_S101_SHA256:
        raise RuntimeError(f"Canonical s101 settled cache SHA mismatch: {s101_sha}")

    # Build deterministic mock nonwoven beds (zero LAMMPS needed) & real stage1 beds, verify ALL 23 decks!
    nw_mocks: dict[int, dict[str, Any]] = {}
    s1_beds: dict[int, dict[str, Any]] = {}
    for sd in (101, 202, 303):
        nw0 = dict(s6.build_nonwoven_initial_cnf(seed=sd))
        nw0["bot_grip_ids"] = compute_canonical_bot_grip_ids(nw0["atoms"])
        nw0["n_cross_bonds"] = 20
        nw_mocks[sd] = nw0
        s1_beds[sd] = s1.build_stage1_bed(seed=sd, include_agc=True)

    spec_digests: dict[str, str] = {}
    deck_digests: dict[str, str] = {}
    counts_by_track = {t: 0 for t in ALL_TRACKS}

    for sp in specs:
        cid = sp["case_id"]
        tid = sp["track_id"]
        sd = int(sp["seed"])
        counts_by_track[tid] += 1
        assert float(sp["P_form_MPa"]) <= 150.0, f"Hertz cap exceeded on {cid}"
        ptbl = s2.build_pair_table_custom(
            W_cc=float(sp["W_CC_Jm2"]),
            W_agc=float(sp["W_AgC_Jm2"]),
            E_cb_gpa=float(sp["E_CB_GPa"]),
            E_cnf_gpa=float(sp["E_CNF_GPa"]),
        )
        if tid == TRACK_7C:
            bed = s6.add_agc_layer_on_cnf(nw_mocks[sd], seed=sd)
            deck = s7b.build_stage7b_peel_deck(sp, bed, ptbl)
            assert "label p95_loop" in deck
            assert "ERROR_NGRIP_TOO_LOW" in deck
            assert "STATE_GRIP ngrip=${ngrip_top}" in deck
            assert "dump_modify dpair_pk first yes" in deck
            assert " mdr " not in deck
        elif tid == TRACK_6C:
            bed = s1_beds[sd]
            assert bed["n_total"] == 3063 and bed["n_bonds"] == 148
            deck = build_track_6c_deck(sp, bed, ptbl)
            for st in s6b.STAGE_ORDER:
                assert f"bonds_{st}.dump" in deck and f"STATE_BONDS_{st.upper()}" in deck
            assert "STATE_GRIP ngrip=${ngrip_top}" in deck
            assert "ERROR_NGRIP_BELOW_PREREG_MIN" in deck
            assert s6b.B1_STIFF in deck and s6b.B2_STIFF in deck
            assert " mdr " not in deck
        else:
            bed = s6.add_agc_layer_on_cnf(nw_mocks[sd], seed=sd)
            deck = s8.build_stage8_b1_deck(sp, bed, ptbl)
            assert "label p95_loop" in deck
            assert "ERROR_NGRIP_TOO_LOW" in deck
            assert sp["study_status"] == "EXPLORATORY_POST_STRUCTURAL_HOLD"
            assert sp["prereg_b1_disposition"] == "STRUCTURAL_HOLD_FINAL"
            if sp["shear_mode"] == "mode2_freez":
                assert "rigid/nve single force 1 off off on torque 1 off off off" in deck
            elif sp["shear_mode"] == "mix45":
                assert abs(float(sp["max_disp_um"]) - 1.60) < 1e-9
                assert "move linear" in deck

        spec_digests[cid] = compute_arm_spec_sha256(sp, code_hashes)
        deck_digests[cid] = _sha256_bytes(deck.encode("utf-8"))

    lmp_qual: dict[str, Any] | None = None
    if qualify_lmp:
        lmp_qual = qualify_lammps_binary(lmp_bin)

    return {
        "mode": "CHECK_ONLY",
        "status": "PASS",
        "pack_version": PACK_VERSION,
        **SCOPE_LABELS,
        "n_specs_total": len(specs),
        "counts_by_track": counts_by_track,
        "code_git_sha": _git_head_sha_or_bundle_tag(),
        "code_manifest_sha256": _sha256_bytes(_canonical_json_bytes(code_hashes)),
        "canonical_nw_s101_sha256": s101_sha,
        "lammps_qualification": lmp_qual,
        "production_steps_run": 0,
        "spec_sha256_by_case": spec_digests,
        "offline_deck_sha256_by_case": deck_digests,
    }


# ---------------------------------------------------------------------------
# Summary Assembly & Markdown Report
# ---------------------------------------------------------------------------
def build_pack_evaluation(
    specs: list[dict[str, Any]],
    verified_by_id: dict[str, dict[str, Any]],
    unverified_diags: dict[str, dict[str, Any]],
    prior_cases_by_id: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    return {
        "track_7c_bridge": evaluate_track_7c(verified_by_id),
        "track_6c_multiseed": evaluate_track_6c(verified_by_id, unverified_diags),
        "track_8b1_ext_exploratory": evaluate_track_8b1_ext(verified_by_id, prior_b1_by_id=prior_cases_by_id),
        "track_isolation_statement": (
            "TRACK_7C_BRIDGE (nonwoven E_CNF=20 GPa), TRACK_6C_MULTISEED (alternating breakable E_CNF=10 GPa), "
            "and TRACK_8B1_EXT (EXPLORATORY_POST_STRUCTURAL_HOLD) are evaluated strictly independently with zero cross-track ratios."
        ),
    }


def render_markdown_report(summary: dict[str, Any]) -> str:
    ev = summary["evaluation"]
    t7 = ev["track_7c_bridge"]
    t6 = ev["track_6c_multiseed"]
    t8 = ev["track_8b1_ext_exploratory"]
    lines = [
        f"# W_ad Follow-Up Pack Report (`{summary['status']}`)",
        "",
        f"- **Pack Version**: `{summary['pack_version']}` · **Mode**: `{summary['mode']}` · **Label**: `{summary['label']}`",
        f"- **Scope Flags**: `physics_result={summary['physics_result']}`, `stage3_go={summary['stage3_go']}`, `three_dimensional_go={summary['three_dimensional_go']}`",
        f"- **Verified Arms**: `{summary['n_verified_arms']}/{summary['n_scheduled_arms']}` · **Timestamp (UTC)**: `{summary['timestamp_utc']}`",
        *( [f"- **Abort Error**: `{summary['abort_error']}`"] if summary.get("abort_error") else [] ),
        "",
        "## 1. TRACK_7C_BRIDGE (`{20, 25, 30, 35} MPa x 3 seeds`, unified `z_p95`)",
        f"- Verified: `{t7['n_verified_arms']}/12` · Strict `5 MPa` bracket qualified seeds: `{t7['n_seeds_strict_5mpa_bracket_qualified']}/3`",
        f"- 3-seed envelope (nominal MPa): `{t7['three_seed_bracket_envelope_nominal_MPa']}`",
        "",
        "| Seed | Status | Nominal Bracket (MPa) | Actual Bracket (MPa) | Half-Width (MPa, interval only) | Grey-Zone Pressures |",
        "|---|---|---|---|---|---|",
    ]
    for sk in ("s101", "s202", "s303"):
        sr = t7["per_seed"][sk]
        lines.append(
            f"| `{sk}` | `{sr['status']}` | `{sr['bracket_nominal_MPa']}` | `{sr['bracket_actual_MPa']}` | "
            f"`{sr['bracket_half_width_nominal_MPa']}` | `{sr.get('grey_zone_pressures_MPa', [])}` |"
        )
    lines += [
        "",
        "## 2. TRACK_6C_MULTISEED (`s202/s303 x 4 named conditions`, same-seed pouch denominator)",
        f"- Verified: `{t6['n_verified_arms']}/8` · Historical `s101` (`43 vs 40 HOLD`, `4x/8x = 1.990141x < 2.0x`) preserved verbatim.",
        "",
        "| Seed | Cond | Verified | `sigma_max` (MPa) | Ratio vs Same-Seed Pouch | `>2.0x` | `break_location` | `brk(comp/peel)` | `trunc` |",
        "|---|---|---|---:|---:|---|---|---|---|",
    ]
    for sk in ("s202", "s303"):
        for cond in CONDITIONS_6C:
            cr = t6["per_seed"][sk]["conditions"][cond]
            if not cr["verified"]:
                lines.append(f"| `{sk}` | `{cond}` | `False` | `null` | `null` | `null` | `null` | `null` | `null` |")
            else:
                bs = cr["vgcf_bond_stats"]
                lines.append(
                    f"| `{sk}` | `{cond}` | `True` | `{cr['sigma_max_MPa']:.5f}` | `{cr['sigma_ratio_vs_same_seed_pouch_observed']}` | "
                    f"`{cr['strict_gt_2p0x_met']}` | `{cr['break_location']}` | `{bs['nbonds_broken_comp']}/{bs['nbonds_broken_peel']}` | `{cr['truncated']}` |"
                )
    lines += [
        "",
        "## 3. TRACK_8B1_EXT (`EXPLORATORY_POST_STRUCTURAL_HOLD` · `prereg_b1_disposition = STRUCTURAL_HOLD_FINAL`)",
        f"- Verified: `{t8['n_verified_arms']}/3` (strictly isolated from Track 7C/6C; never reopens preregistered B1).",
        "",
        "| Case ID | Verified | `gate_status` | `trunc` | `tau_max` / `T_eff_max` (MPa) | `G_45` / `G_II_excess` (J/m²) | `max|sig_zz|/tau_max` |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    for cid, ar in t8["arms"].items():
        if not ar.get("verified"):
            lines.append(f"| `{cid}` | `False` | `null` | `null` | `null` | `null` | `null` |")
        else:
            p_val = ar["T_eff_max_MPa"] if ar["shear_mode"] == "mix45" else ar["tau_max_MPa"]
            g_val = ar["G_45_total_J_m2"] if ar["shear_mode"] == "mix45" else ar["G_II_excess_protocol_J_m2"]
            lines.append(
                f"| `{cid}` | `True` | `{ar['gate_status']}` | `{ar['truncated']}` | `{p_val}` | `{g_val}` | `{ar['max_abs_sigzz_over_taumax']}` |"
            )
    lines.append("")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# RUN_ALL & ANALYZE_ONLY Entrypoints
# ---------------------------------------------------------------------------
def _scan_existing_arms(
    out_dir: Path,
    specs: list[dict[str, Any]],
    spec_sha_by_id: dict[str, str],
    quarantine_bad: bool,
    expected_lammps_bin_sha256: str | None = None,
    expected_pack_version: str | None = None,
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Inspect out_dir/arms/* and verify every arm fail-closed (W23-05 mandatory nw_cache + W23-06 engine SHA)."""
    if quarantine_bad:
        staging_root = out_dir / ".staging"
        if staging_root.is_dir():
            for child in sorted(staging_root.iterdir(), key=lambda x: x.name):
                if child.is_dir():
                    _quarantine_dir(child, out_dir, child.name, "stale_staging")

    verified_by_id: dict[str, dict[str, Any]] = {}
    unverified_diags: dict[str, dict[str, Any]] = {}
    nw_root = out_dir / "nw_cache"
    nw_status_by_seed: dict[int, tuple[str | None, str | None, str | None, str | None]] = {}
    for sd in (101, 202, 303):
        f_sha, g_sha, ent_nw, ok_nw, rsn_nw = validate_nw_cache_entry(
            nw_root, sd, expected_lammps_bin_sha256=expected_lammps_bin_sha256
        )
        nw_lmp = str(ent_nw.get("lammps_bin_sha256") or "") if (ok_nw and isinstance(ent_nw, dict)) else None
        nw_status_by_seed[sd] = (f_sha, g_sha, None, nw_lmp) if ok_nw else (None, None, rsn_nw, None)

    arms_root = out_dir / "arms"
    for sp in specs:
        cid = sp["case_id"]
        arm_dir = arms_root / cid
        if not arm_dir.is_dir():
            continue
        if sp["track_id"] in (TRACK_7C, TRACK_8B1):
            exp_nw, exp_nw_geom, nw_err, nw_lmp_sha = nw_status_by_seed[int(sp["seed"])]
        else:
            exp_nw, exp_nw_geom, nw_err, nw_lmp_sha = None, None, None, None
        ok, reasons, rec, diag = verify_arm_bundle(
            arm_dir,
            sp,
            spec_sha_by_id[cid],
            expected_nw_sha256=exp_nw,
            nw_cache_error=nw_err,
            expected_lammps_bin_sha256=expected_lammps_bin_sha256,
            nw_lammps_bin_sha256=nw_lmp_sha,
            expected_nw_geom_sha256=exp_nw_geom,
            expected_pack_version=expected_pack_version,
        )
        if ok and rec is not None:
            verified_by_id[cid] = rec
        else:
            diag["reasons"] = reasons
            unverified_diags[cid] = diag
            if quarantine_bad:
                if "lammps_bin_sha256_mismatch" in reasons:
                    _preserve_prior_engine_dir(
                        arm_dir,
                        out_dir,
                        str(diag.get("prior_lammps_bin_sha256") or "prior"),
                        cid,
                    )
                else:
                    _quarantine_dir(arm_dir, out_dir, cid, f"corrupt_on_resume_{reasons[0] if reasons else 'bad'}")
    return verified_by_id, unverified_diags


def _retire_stale_published_outputs(
    out_dir: Path,
    reason: str,
    exclude_names: set[str] | None = None,
) -> list[str]:
    """Move ALL prior top-level published outputs (canonical, offline, and ALL track-subset files) out of top-level before mutating, aborting, or publishing a new generation (R4-01)."""
    excluded = exclude_names or set()
    targets: list[Path] = [
        out_dir / CANONICAL_SUMMARY_NAME,
        out_dir / CANONICAL_RECEIPT_NAME,
        out_dir / CANONICAL_REPORT_NAME,
        out_dir / OFFLINE_ANALYSIS_NAME,
    ]
    if out_dir.is_dir():
        for fp in sorted(out_dir.glob("wad_followup_subset_*"), key=lambda x: x.name):
            if fp.is_file():
                targets.append(fp)
    moved: list[str] = []
    seen: set[str] = set()
    ts = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    sup_dir = out_dir / "_superseded_published"
    safe_r = re.sub(r"[^A-Za-z0-9_.-]+", "_", reason)[:24]
    for fp in targets:
        if fp.name in seen or fp.name in excluded:
            continue
        seen.add(fp.name)
        if fp.is_file():
            sup_dir.mkdir(parents=True, exist_ok=True)
            dst = sup_dir / f"{ts}_{safe_r}_{fp.name}"
            if dst.exists():
                dst = sup_dir / f"{ts}_{safe_r}_{uuid.uuid4().hex[:6]}_{fp.name}"
            _move_path_safe(fp, dst)
            moved.append(fp.name)
    return moved


def _execute_quarantine_and_staging_cleanup(
    out_dir: Path,
    unverified_pre: dict[str, dict[str, Any]],
) -> None:
    """Move stale .staging dirs and unverified/prior-engine arm dirs AFTER top-level published outputs are already invalidated (R4-01)."""
    staging_root = out_dir / ".staging"
    if staging_root.is_dir():
        for child in sorted(staging_root.iterdir(), key=lambda x: x.name):
            if child.is_dir():
                _quarantine_dir(child, out_dir, child.name, "stale_staging")
    arms_root = out_dir / "arms"
    for cid in sorted(unverified_pre.keys()):
        arm_dir = arms_root / cid
        if not arm_dir.is_dir():
            continue
        diag = unverified_pre[cid]
        reasons = diag.get("reasons", [])
        if "lammps_bin_sha256_mismatch" in reasons:
            _preserve_prior_engine_dir(
                arm_dir,
                out_dir,
                str(diag.get("prior_lammps_bin_sha256") or "prior"),
                cid,
            )
        else:
            _quarantine_dir(arm_dir, out_dir, cid, f"corrupt_on_resume_{reasons[0] if reasons else 'bad'}")


def _publish_run_outputs(
    out_dir: Path,
    is_canonical: bool,
    selected_tracks: tuple[str, ...],
    specs: list[dict[str, Any]],
    code_hashes: dict[str, str],
    lmp_qual: dict[str, Any] | None,
    args: argparse.Namespace,
    t0: float,
    final_verified: dict[str, dict[str, Any]],
    final_unverified: dict[str, dict[str, Any]],
    status: str,
    time_limited_ids: list[str],
    error_map: dict[str, str],
    abort_error: str | None = None,
) -> Path:
    """Atomically publish summary, markdown report, and top-level receipt matching current disk state (R4-01)."""
    evaluation = build_pack_evaluation(specs, final_verified, final_unverified, prior_cases_by_id=None)
    summary: dict[str, Any] = {
        "pack_version": PACK_VERSION,
        "mode": "RUN_ALL",
        "canonical_full_pack": is_canonical,
        "selected_tracks": list(selected_tracks),
        "status": status,
        **SCOPE_LABELS,
        "code_git_sha": _git_head_sha_or_bundle_tag(),
        "code_manifest_sha256": _sha256_bytes(_canonical_json_bytes(code_hashes)),
        "lammps_qualification": lmp_qual,
        "limit_s": args.limit_s,
        "workers": args.workers,
        "total_wall_s": round(time.perf_counter() - t0, 2),
        "timestamp_utc": _utc_now(),
        "n_scheduled_arms": len(specs),
        "n_verified_arms": len(final_verified),
        "missing_or_unverified_arms": [sp["case_id"] for sp in specs if sp["case_id"] not in final_verified],
        "time_limited_arms": sorted(time_limited_ids),
        "error_arms": error_map,
        "abort_error": abort_error,
        "evaluation": evaluation,
        "verified_arm_receipts": [final_verified[sp["case_id"]] for sp in specs if sp["case_id"] in final_verified],
    }

    if is_canonical:
        sum_path = out_dir / CANONICAL_SUMMARY_NAME
        rec_path = out_dir / CANONICAL_RECEIPT_NAME
        rep_path = out_dir / CANONICAL_REPORT_NAME
    else:
        tag = "_".join(t.lower() for t in selected_tracks)
        sum_path = out_dir / f"wad_followup_subset_{tag}_summary.json"
        rec_path = out_dir / f"wad_followup_subset_{tag}_receipt.json"
        rep_path = out_dir / f"wad_followup_subset_{tag}_report.md"

    _atomic_write_json(sum_path, summary)
    _atomic_write_text(rep_path, render_markdown_report(summary))
    receipt_top = {
        "pack_version": PACK_VERSION,
        "status": status,
        "canonical_full_pack": is_canonical,
        **SCOPE_LABELS,
        "summary_file": sum_path.name,
        "summary_sha256": _sha256_file(sum_path),
        "report_file": rep_path.name,
        "report_sha256": _sha256_file(rep_path),
        "n_scheduled_arms": len(specs),
        "n_verified_arms": len(final_verified),
        "abort_error": abort_error,
        "verified_arm_spec_sha256": {cid: final_verified[cid]["spec_sha256"] for cid in sorted(final_verified.keys())},
        "timestamp_utc": summary["timestamp_utc"],
    }
    _atomic_write_json(rec_path, receipt_top)
    return sum_path


def run_all_mode(args: argparse.Namespace) -> int:
    if not args.confirm_design_go:
        print(
            "[BLOCKED] --mode run-all requires --confirm-design-go after Codex DESIGN_GO approval.",
            file=sys.stderr,
            flush=True,
        )
        return 1

    _ensure_standard_radii()
    code_hashes = collect_code_hashes()
    all_specs = build_followup_23run_specs()
    selected_tracks = ALL_TRACKS if not args.tracks else tuple(args.tracks)
    is_canonical = set(selected_tracks) == set(ALL_TRACKS)
    specs = [sp for sp in all_specs if sp["track_id"] in selected_tracks]
    spec_sha_by_id = {sp["case_id"]: compute_arm_spec_sha256(sp, code_hashes) for sp in specs}

    out_dir: Path = args.out_dir
    t0 = time.perf_counter()
    deadline = (time.monotonic() + float(args.limit_s)) if (args.limit_s is not None and float(args.limit_s) > 0) else None

    try:
        with OutDirLock(out_dir, "RUN_ALL"):
            lmp_qual: dict[str, Any] | None = None
            active_lmp_sha: str | None = None
            time_limited_ids: list[str] = []
            error_map: dict[str, str] = {}
            try:
                # 1) Optional LAMMPS qualification (default ON in production; --skip-lmp-qualify only for mocked tests)
                if args.skip_lmp_qualify:
                    mock_sha = str(args.mock_lmp_sha256 or MOCK_SKIP_QUALIFY_SHA256)
                    if not _is_valid_full_sha256(mock_sha):
                        raise RuntimeError(f"--mock-lmp-sha256 must be a valid 64-hex SHA-256 digest, got {mock_sha!r}")
                    lmp_qual = {
                        "qualified": False,
                        "skipped_by_flag": True,
                        "lammps_bin": args.lmp_bin,
                        "lammps_bin_sha256": mock_sha,
                        "lammps_version": "SKIPPED",
                    }
                else:
                    lmp_qual = qualify_lammps_binary(args.lmp_bin)
                    print(
                        f"[LMP-QUAL PASS] {lmp_qual['lammps_version']} sha={lmp_qual['lammps_bin_sha256'][:16]}",
                        flush=True,
                    )
                active_lmp_sha = str(lmp_qual["lammps_bin_sha256"])

                # 2a) Read-only scan FIRST (zero disk mutations before stale COMPLETE outputs are retired — R4-01!)
                verified_by_id, unverified_pre = _scan_existing_arms(
                    out_dir,
                    specs,
                    spec_sha_by_id,
                    quarantine_bad=False,
                    expected_lammps_bin_sha256=active_lmp_sha,
                )
                for cid in sorted(verified_by_id.keys()):
                    print(f"[REUSE-VERIFIED] {cid}", flush=True)

                staging_root = out_dir / ".staging"
                has_stale_staging = staging_root.is_dir() and any(c.is_dir() for c in staging_root.iterdir())
                pending = [sp for sp in specs if sp["case_id"] not in verified_by_id]

                # 2b) BEFORE moving/quarantining ANY arm or staging dir, retire ALL prior top-level published outputs
                # (canonical + offline + ALL subset files) and atomically publish IN_PROGRESS_INCOMPLETE so even a
                # mid-quarantine kill can NEVER leave a stale COMPLETE 23/23 or subset COMPLETE 12/12 in a return tar!
                if pending or unverified_pre or has_stale_staging:
                    _retire_stale_published_outputs(out_dir, "pre_mutation_invalidate")
                    _publish_run_outputs(
                        out_dir,
                        is_canonical,
                        selected_tracks,
                        specs,
                        code_hashes,
                        lmp_qual,
                        args,
                        t0,
                        verified_by_id,
                        unverified_pre,
                        "IN_PROGRESS_INCOMPLETE",
                        time_limited_ids,
                        error_map,
                        abort_error=None,
                    )

                # 2c) Execute quarantine / prior-engine preservation moves AFTER stale generations are retired!
                if unverified_pre or has_stale_staging:
                    _execute_quarantine_and_staging_cleanup(out_dir, unverified_pre)

                # 3) Prepare settled nonwoven VGCF caches under the same global deadline (W23-05/06/08, R2-D)
                needed_nw_seeds = sorted({int(sp["seed"]) for sp in pending if sp["track_id"] in (TRACK_7C, TRACK_8B1)})
                settled_by_seed: dict[int, dict[str, Any]] = {}
                nw_sha_by_seed: dict[int, str] = {}
                nw_geom_by_seed: dict[int, str] = {}
                timed_out_nw_seeds: list[int] = []
                if needed_nw_seeds:
                    settled_by_seed, nw_sha_by_seed, nw_geom_by_seed, timed_out_nw_seeds = prepare_settled_nonwoven_caches(
                        needed_nw_seeds,
                        args.lmp_bin,
                        active_lmp_sha,
                        out_dir,
                        args.nw_cache_dir,
                        args.workers,
                        deadline,
                    )

                # 4) Execute pending arms in parallel (longest-first ordering preserved by pending list!)
                runnable_pending: list[dict[str, Any]] = []
                for sp in pending:
                    if sp["track_id"] in (TRACK_7C, TRACK_8B1) and int(sp["seed"]) in timed_out_nw_seeds:
                        time_limited_ids.append(sp["case_id"])
                    else:
                        runnable_pending.append(sp)

                if runnable_pending:
                    max_w = max(1, min(int(args.workers), len(runnable_pending)))
                    with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as ex:
                        fut_map = {}
                        for sp in runnable_pending:
                            cid = sp["case_id"]
                            sd = int(sp["seed"])
                            nw_obj = settled_by_seed.get(sd) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
                            nw_sha = nw_sha_by_seed.get(sd) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
                            nw_geom = nw_geom_by_seed.get(sd) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
                            fut = ex.submit(
                                _execute_one_arm,
                                sp,
                                spec_sha_by_id[cid],
                                code_hashes,
                                args.lmp_bin,
                                lmp_qual,
                                out_dir,
                                nw_obj,
                                nw_sha,
                                nw_geom,
                                deadline,
                            )
                            fut_map[fut] = cid
                        for fut in concurrent.futures.as_completed(fut_map):
                            cid = fut_map[fut]
                            st_code, rec, msg = fut.result()
                            if st_code == "DONE" and rec is not None:
                                verified_by_id[cid] = rec
                                print(f"[DONE-VERIFIED] {cid}", flush=True)
                            elif st_code == "TIME_LIMIT":
                                time_limited_ids.append(cid)
                                print(f"[TIME-LIMIT] {cid}: {msg}", flush=True)
                            else:
                                error_map[cid] = msg
                                print(f"[ERROR] {cid}: {msg}", file=sys.stderr, flush=True)
            except Exception as exc:
                # R4-01 fail-closed abort: retire ALL stale canonical/subset/offline files and publish current disk truth as FAILED_ABORTED!
                _retire_stale_published_outputs(out_dir, "aborted_resume")
                cur_verified, cur_unverified = _scan_existing_arms(
                    out_dir,
                    specs,
                    spec_sha_by_id,
                    quarantine_bad=False,
                    expected_lammps_bin_sha256=active_lmp_sha,
                )
                sum_path = _publish_run_outputs(
                    out_dir,
                    is_canonical,
                    selected_tracks,
                    specs,
                    code_hashes,
                    lmp_qual,
                    args,
                    t0,
                    cur_verified,
                    cur_unverified,
                    "FAILED_ABORTED",
                    time_limited_ids,
                    error_map,
                    abort_error=str(exc),
                )
                print(
                    f"[RUN_ALL FAILED_ABORTED] verified={len(cur_verified)}/{len(specs)} err={exc} -> {sum_path}",
                    file=sys.stderr,
                    flush=True,
                )
                return 1

            # 5) Re-scan ALL arms on disk from scratch before publishing canonical summary!
            final_verified, final_unverified = _scan_existing_arms(
                out_dir,
                specs,
                spec_sha_by_id,
                quarantine_bad=False,
                expected_lammps_bin_sha256=active_lmp_sha,
            )

            if len(final_verified) == len(specs) and not error_map and not time_limited_ids:
                status = "COMPLETE"
                rc_exit = 0
            elif time_limited_ids and not error_map:
                status = "PARTIAL_TIME_LIMIT"
                rc_exit = 2
            else:
                status = "FAILED_INCOMPLETE"
                rc_exit = 1

            # Retire any foreign top-level published outputs (e.g., stale partial-track subset files when publishing canonical) so no two generations ever coexist at top level (R4-01)!
            if is_canonical:
                keep_names = {CANONICAL_SUMMARY_NAME, CANONICAL_RECEIPT_NAME, CANONICAL_REPORT_NAME}
            else:
                tag_keep = "_".join(t.lower() for t in selected_tracks)
                keep_names = {
                    f"wad_followup_subset_{tag_keep}_summary.json",
                    f"wad_followup_subset_{tag_keep}_receipt.json",
                    f"wad_followup_subset_{tag_keep}_report.md",
                }
            _retire_stale_published_outputs(out_dir, "pre_publish_cleanup", exclude_names=keep_names)

            sum_path = _publish_run_outputs(
                out_dir,
                is_canonical,
                selected_tracks,
                specs,
                code_hashes,
                lmp_qual,
                args,
                t0,
                final_verified,
                final_unverified,
                status,
                time_limited_ids,
                error_map,
                abort_error=None,
            )
            print(
                f"[RUN_ALL {status}] verified={len(final_verified)}/{len(specs)} wall={round(time.perf_counter() - t0, 2)}s -> {sum_path}",
                flush=True,
            )
            return rc_exit
    except LockContentionError as exc:
        print(f"[LOCK-CONTENTION] {exc}", file=sys.stderr, flush=True)
        return 1


def analyze_only_mode(args: argparse.Namespace) -> int:
    """Offline read-only verification & evaluation; holds OS kernel lock, never mutates canonical summary."""
    _ensure_standard_radii()
    code_hashes = collect_code_hashes()
    all_specs = build_followup_23run_specs()
    selected_tracks = ALL_TRACKS if not args.tracks else tuple(args.tracks)
    specs = [sp for sp in all_specs if sp["track_id"] in selected_tracks]
    spec_sha_by_id = {sp["case_id"]: compute_arm_spec_sha256(sp, code_hashes) for sp in specs}

    out_dir: Path = args.out_dir
    if args.expected_lammps_bin_sha256 is not None and not _is_valid_full_sha256(args.expected_lammps_bin_sha256):
        print(
            f"[INVALID-ARG] --expected-lammps-bin-sha256 must be an exact 64-hex SHA-256 digest, got {args.expected_lammps_bin_sha256!r}",
            file=sys.stderr,
            flush=True,
        )
        return 1
    try:
        with OutDirLock(out_dir, "ANALYZE_ONLY"):
            # Load optional prior archives FIRST so any conflict fails closed with ZERO output written!
            prior_info: dict[str, Any] | None = None
            prior_cases: dict[str, dict[str, Any]] | None = None
            if args.prior_archive:
                prior_info = load_prior_archives([Path(p) for p in args.prior_archive])
                prior_cases = prior_info["cases_by_id"]

            verified_by_id, unverified_diags = _scan_existing_arms(
                out_dir,
                specs,
                spec_sha_by_id,
                quarantine_bad=False,
                expected_lammps_bin_sha256=args.expected_lammps_bin_sha256,
            )
            evaluation = build_pack_evaluation(specs, verified_by_id, unverified_diags, prior_cases_by_id=prior_cases)
            distinct_bins = sorted({str(r.get("lammps_bin_sha256") or "") for r in verified_by_id.values()})

            payload = {
                "pack_version": PACK_VERSION,
                "mode": "ANALYZE_ONLY",
                "selected_tracks": list(selected_tracks),
                **SCOPE_LABELS,
                "code_git_sha": _git_head_sha_or_bundle_tag(),
                "code_manifest_sha256": _sha256_bytes(_canonical_json_bytes(code_hashes)),
                "timestamp_utc": _utc_now(),
                "n_scheduled_arms": len(specs),
                "n_verified_arms": len(verified_by_id),
                "distinct_lammps_bin_sha256": distinct_bins,
                "all_verified_engine_binary_homogeneous": len(distinct_bins) <= 1,
                "verified_case_ids": sorted(verified_by_id.keys()),
                "unverified_diagnostics": unverified_diags,
                "prior_archive_summary": (
                    {k: v for k, v in prior_info.items() if k != "cases_by_id"} if prior_info is not None else None
                ),
                "evaluation": evaluation,
            }
            out_path = out_dir / OFFLINE_ANALYSIS_NAME
            _atomic_write_json(out_path, payload)
            print(
                f"[ANALYZE_ONLY DONE] verified={len(verified_by_id)}/{len(specs)} unverified={len(unverified_diags)} -> {out_path}",
                flush=True,
            )
            return 0
    except LockContentionError as exc:
        print(f"[LOCK-CONTENTION] {exc}", file=sys.stderr, flush=True)
        return 1
    except PriorArchiveConflictError as exc:
        print(f"[PRIOR-ARCHIVE-CONFLICT] {exc}", file=sys.stderr, flush=True)
        return 1


# ---------------------------------------------------------------------------
# REFINALIZE_PRESERVED (W23-02b · 1저자 12-07 Q1 (가)): re-finalize the quarantined raw files of a FINISHED run
#   * zero LAMMPS runs · source out-dir is read-only (no write / move / lock file; shared flock on its lock only)
#   * publishes into a NEW out-dir: arms/ (copied verified arms byte-identical + refinalized arms) + summary/report
#   * every refinalized receipt keeps the SOURCE identity (pack_version, spec_sha256, engine) and adds a
#     "refinalization" block (rule, amendment doc sha256, source job id, source raw sha256s, sensitivity).
#   docs/reviews/wad_23run_w2302b_amendment_20261207/registration.md
# ---------------------------------------------------------------------------
REFINALIZE_MODE_NAME = "REFINALIZE_PRESERVED"
REFINALIZE_STATUS_OK = "REFINALIZED_W23_02B"
REFINALIZE_STATUS_INCOMPLETE = "REFINALIZED_W23_02B_INCOMPLETE"
REFINALIZE_STATUS_SOURCE_CHANGED = "REFINALIZE_ABORTED_SOURCE_CHANGED"
REFINALIZE_RULE = "W23-02b"
REFINALIZE_AMENDMENT_LABEL = "POST_HOC_RULE_AMENDMENT_REGISTERED_BEFORE_7C_BRACKET_AND_6C_RATIO_METRICS_OPENED_6C_BOND_COUNTS_AND_S7C_PLAM30_ROWS_PREVIEWED"
# agy W23B-1207 조건 2 (1저자 12-07 Q1 (나)) — "값 열기 전" 을 판정 지표로 한정 · 진단 중 기열람 값 명시
REFINALIZE_AMENDMENT_LABEL_KO = ("사후 규칙 바꿈 — 7C 브래킷 및 6C 강도비 (>2.0x) 판정 지표 열람 전 등록; "
                                 "6C STATE_BONDS_AFTER_FORM 결합 수 (성형 파단 단조성과 직결) 및 S7C_plam30_B_s101_p95 일부 행은 진단 중 기열람 "
                                 "(단 W23-02b 는 pull_trace 중복만 대상으로 하며 6C 결합 수에 영향 없음)")
REFINALIZE_SUMMARY_NAME = "wad_followup_refinalized_summary.json"
REFINALIZE_RECEIPT_NAME = "wad_followup_refinalized_receipt.json"
REFINALIZE_REPORT_NAME = "wad_followup_refinalized_report.md"
REFINALIZE_SOURCE_MANIFEST_NAME = "wad_followup_refinalized_source_manifest.json"
REFINALIZE_SCOPE_ERROR_MARK = "self-recomp failed (conflicting_duplicate_step:"
# sha256 of scripts/carbon_peel_followup_23run_pack.py (v7) at repo commit 7b3a8c440 (= agy 279d6a3eb by the
# intake sha map).  Whether the server bundle copy has these exact bytes is [미확인]: the source summary's
# code_manifest_sha256 is checked below and refinalize refuses (rc 1, nothing written) on any mismatch.
REFINALIZE_DEFAULT_SOURCE_PACK_SHA256 = "7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747"
REFINALIZE_UNRECOVERABLE_FIELDS: dict[str, str] = {
    "wall_s": "LAMMPS wall time lived only in the in-memory result of the source run (its receipt was never written)",
    "sigma_first_MPa": "needs every pairs.dump frame; only the step-0 and end frames were archived (LAMMPS workdir was a deleted temp dir)",
    "delta_full_um": "needs every pairs.dump frame (first n_inter == 0 snapshot); only step-0 and end frames were archived",
    "delta_f_full_um": "same as delta_full_um",
    "G_czm_full_J_m2": "derived from delta_full_um",
    "G_czm_full_over_G_dem": "derived from delta_full_um",
}
SENSITIVITY_NUMERIC_KEYS = (
    "sigma_max_MPa_exact",
    "F_top_max_nN_exact",
    "end_sigma_MPa",
    "closing_stress_pct",
    "final_disp_grip_um",
    "G_dem_J_m2",
    "G_dem_grip_J_m2",
    "action_reaction_diff_peak_pct",
    "frac_agc_moved_up_exact",
    "frac_cnf_stayed_bot_exact",
    "interfacial_contact_loss_frac",
)
SENSITIVITY_CATEGORICAL_KEYS = ("truncated", "break_location", "peak_step", "peel_completion_mode")


class RefinalizeRefused(RuntimeError):
    """Raised for any refinalize precondition failure (nothing is published)."""


def _path_is_within(child: Path, parent: Path) -> bool:
    return child == parent or parent in child.parents


class _SourceReadOnlyLock:
    """Shared flock on the source's EXISTING lock file (opened read-only, never created, never written).

    A RUN_ALL / ANALYZE_ONLY writer holding the exclusive lock makes refinalize refuse; while we hold the shared
    lock no new writer can start on the source.  Nothing is written to the source directory.
    """

    def __init__(self, src_dir: Path) -> None:
        self.path = src_dir / LOCK_FILENAME
        self._fp: Any = None
        self.status = "not_checked"

    def __enter__(self) -> "_SourceReadOnlyLock":
        if os.name == "nt":
            self.status = "not_checked_windows"
            return self
        if not self.path.is_file():
            self.status = "no_lock_file"
            return self
        fp = self.path.open("rb")
        try:
            fcntl.flock(fp.fileno(), fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            fp.close()
            raise LockContentionError(f"source out-dir lock {LOCK_FILENAME} is held by an active writer") from exc
        except OSError as exc:
            fp.close()
            self.status = f"shared_lock_unavailable_errno_{exc.errno}"
            return self
        self._fp = fp
        self.status = "shared_lock_held"
        return self

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> bool:
        if self._fp is not None:
            try:
                fcntl.flock(self._fp.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            self._fp.close()
            self._fp = None
        return False


def _tree_manifest(root: Path) -> dict[str, dict[str, Any]]:
    """Read-only sha256 + size of every regular file under root (symlinks / special files refused)."""
    out: dict[str, dict[str, Any]] = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dp = Path(dirpath)
        for d in dirnames:
            if (dp / d).is_symlink():
                raise RefinalizeRefused(f"symlinked directory refused: {(dp / d).relative_to(root).as_posix()}")
        dirnames.sort()
        for fn in sorted(filenames):
            fp = dp / fn
            rel = fp.relative_to(root).as_posix()
            if fp.is_symlink() or not fp.is_file():
                raise RefinalizeRefused(f"non-regular file refused: {rel}")
            out[rel] = {"sha256": _sha256_file(fp), "size": fp.stat().st_size}
    return dict(sorted(out.items()))


def _copy_tree_verified(src: Path, dst: Path) -> dict[str, str]:
    """Copy every regular file under src into dst (same relative paths) and prove byte identity by sha256."""
    shas: dict[str, str] = {}
    for rel, meta in _tree_manifest(src).items():
        d_fp = dst / rel
        d_fp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src / rel, d_fp)
        d_sha = _sha256_file(d_fp)
        if d_sha != meta["sha256"]:
            raise RuntimeError(f"copy verification failed for {rel}")
        shas[rel] = d_sha
    return shas


def _compare_csv_trace_columns(regen_csv: Path, orig_csv: Path) -> tuple[bool, str]:
    """Trace-derived CSV columns must be byte-identical to a first-kept regeneration from the same pull_trace."""
    cols = ("step", "time_s", "disp_band_um", "disp_grip_um", "Fn_N", "sigma_MPa")
    with regen_csv.open("r", encoding="utf-8", newline="") as f:
        a = list(csv.DictReader(f))
    with orig_csv.open("r", encoding="utf-8", newline="") as f:
        b = list(csv.DictReader(f))
    if len(a) != len(b):
        return False, f"row_count:{len(a)}!={len(b)}"
    for i, (ra, rb) in enumerate(zip(a, b)):
        for c in cols:
            if ra.get(c) != rb.get(c):
                return False, f"row_{i}:{c}:{ra.get(c)}!={rb.get(c)}"
    return True, "ok"


def _sensitivity_view(cm: dict[str, Any], bm: dict[str, Any], completion_mode: str | None) -> dict[str, Any]:
    return {
        "sigma_max_MPa_exact": cm["sigma_max"],
        "F_top_max_nN_exact": cm["F_top_max_nN_exact"],
        "F_top_max_nN_raw_str": cm["F_top_max_nN_raw_str"],
        "end_sigma_MPa": cm["end_sigma"],
        "closing_stress_pct": cm["closing_stress_pct"],
        "final_disp_grip_um": cm["end_dg"],
        "G_dem_J_m2": cm["G_dem"],
        "G_dem_grip_J_m2": cm["G_dem_grip"],
        "action_reaction_diff_peak_pct": cm["ar_diff_pct"],
        "truncated": cm["truncated"],
        "peak_step": cm["peak_step"],
        "frac_agc_moved_up_exact": bm["frac_agc_up"],
        "frac_cnf_stayed_bot_exact": bm["frac_cnf_dn"],
        "interfacial_contact_loss_frac": bm["inter_lost_frac"],
        "break_location": bm["break_loc"],
        "peel_completion_mode": completion_mode,
    }


def compute_w2302b_peel_sensitivity(
    arm_dir: Path,
    spec: dict[str, Any],
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    A_app_um2: float = 4.0,
) -> dict[str, Any]:
    """REPORT ONLY (W23-02b (f)): judgment metrics with the FIRST (official) vs the LAST line of every boundary duplicate."""
    cid = spec["case_id"]
    out: dict[str, Any] = {"kind": "REPORT_ONLY_NOT_A_VERDICT", "official_kept_line": "first", "computed": False}
    peel_params = get_peel_stop_params(spec, A_app_um2=A_app_um2)
    rows_f, stats, ok, rsn, dropped = _parse_pull_trace_core(arm_dir / f"pull_trace_{cid}.txt", peel_params, None, None, "first")
    if not ok or rows_f is None or stats is None:
        out["reason"] = rsn
        return out
    rows_l = [dropped.get(int(r["step"]), r) for r in rows_f]
    first_by_step = {int(r["step"]): r for r in rows_f}
    n_diff = 0
    for st_d, rec2 in dropped.items():
        rec1 = first_by_step[st_d]
        if any(rec1[k] != rec2[k] for k in rec1 if k not in ("F_top_nN_dec", "F_top_nN_raw_str")):
            n_diff += 1
    ep_atoms, ok_ep, rsn_ep = parse_atoms_key_endpoints_strict(
        arm_dir / f"atoms_key_endpoints_{cid}.dump", spec["expected_atom_counts"]
    )
    if not ok_ep or ep_atoms is None:
        out["reason"] = f"atoms_endpoints_invalid:{rsn_ep}"
        return out
    snaps0, _ = s2.parse_pairs_dump_custom(arm_dir / "contacts_raw" / f"pairs_step0_{cid}.dump", A_app_um2, ptbl)
    snaps1, _ = s2.parse_pairs_dump_custom(arm_dir / "contacts_raw" / f"pairs_end_{cid}.dump", A_app_um2, ptbl)
    n0 = int(next(iter(snaps0.values()))["n_inter"])
    n1 = int(next(iter(snaps1.values()))["n_inter"])
    cm_f = _peel_trace_curve_metrics(rows_f, A_app_um2)
    cm_l = _peel_trace_curve_metrics(rows_l, A_app_um2)
    bm_f = _endpoint_break_metrics(ep_atoms, cm_f["end_dg"], n0, n1)
    bm_l = _endpoint_break_metrics(ep_atoms, cm_l["end_dg"], n0, n1)
    chunk_l = {
        int(r["step"]): (float(r["disp_grip_um"]), float(r["F_top_nN"]))
        for r in rows_l
        if int(r["step"]) > 0 and int(r["step"]) % PEEL_CHUNK_STEPS == 0
    }
    mode_l, rsn_l = _peel_completion_mode(chunk_l, int(rows_l[-1]["step"]), peel_params, int(peel_params["cap_steps"]))
    v_f = _sensitivity_view(cm_f, bm_f, stats["peel_completion_mode"])
    v_l = _sensitivity_view(cm_l, bm_l, mode_l)
    abs_diff: dict[str, float | None] = {}
    rel_diff: dict[str, float | None] = {}
    for k in SENSITIVITY_NUMERIC_KEYS:
        a_v, b_v = v_f[k], v_l[k]
        if a_v is None or b_v is None:
            abs_diff[k] = None if a_v != b_v else 0.0
            rel_diff[k] = None if a_v != b_v else 0.0
            continue
        d = abs(float(a_v) - float(b_v))
        sc = max(abs(float(a_v)), abs(float(b_v)))
        abs_diff[k] = d
        rel_diff[k] = (d / sc) if sc > 0.0 else 0.0
    cand = [k for k in SENSITIVITY_NUMERIC_KEYS if rel_diff[k] is not None]
    max_k = max(cand, key=lambda k: float(rel_diff[k] or 0.0)) if cand else None
    out.update(
        {
            "computed": True,
            "n_boundary_dups": stats["boundary_dup_stats"]["n_boundary_dups"],
            "n_boundary_dups_with_difference": n_diff,
            "metrics_first": v_f,
            "metrics_last": v_l,
            "abs_diff": abs_diff,
            "rel_diff": rel_diff,
            "max_rel_diff": float(rel_diff[max_k] or 0.0) if max_k else 0.0,
            "max_rel_diff_metric": max_k,
            "categorical_same": {k: v_f[k] == v_l[k] for k in SENSITIVITY_CATEGORICAL_KEYS},
            "last_variant_early_stop_replay": {"mode": mode_l, "reason": rsn_l},
        }
    )
    return out


def _sensitivity_variant_record(rec: dict[str, Any], v: dict[str, Any]) -> dict[str, Any]:
    """Copy of a verified record with every trace-dependent judgment field replaced by its last-line value."""
    out = dict(rec)
    out.update(
        {
            "sigma_max_MPa": round(float(v["sigma_max_MPa_exact"]), 5),
            "sigma_max_MPa_exact": float(v["sigma_max_MPa_exact"]),
            "F_top_max_nN_exact": float(v["F_top_max_nN_exact"]),
            "F_top_max_nN_raw_str": v["F_top_max_nN_raw_str"],
            "end_sigma_MPa": round(float(v["end_sigma_MPa"]), 5),
            "closing_stress_pct": v["closing_stress_pct"],
            "final_disp_grip_um": round(float(v["final_disp_grip_um"]), 5),
            "G_dem_J_m2": round(float(v["G_dem_J_m2"]), 6),
            "G_dem_grip_J_m2": round(float(v["G_dem_grip_J_m2"]), 6),
            "action_reaction_diff_peak_pct": round(float(v["action_reaction_diff_peak_pct"]), 3),
            "truncated": bool(v["truncated"]),
            "frac_agc_moved_up": round(float(v["frac_agc_moved_up_exact"]), 4),
            "frac_agc_moved_up_exact": round(float(v["frac_agc_moved_up_exact"]), 6),
            "frac_cnf_stayed_bot": round(float(v["frac_cnf_stayed_bot_exact"]), 4),
            "frac_cnf_stayed_bot_exact": round(float(v["frac_cnf_stayed_bot_exact"]), 6),
            "interfacial_contact_loss_frac": round(float(v["interfacial_contact_loss_frac"]), 6),
            "break_location": v["break_location"],
        }
    )
    return out


def _json_leaf_diff(a: Any, b: Any, path: str, out: list[tuple[str, Any, Any]]) -> None:
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            _json_leaf_diff(a.get(k, "<missing>"), b.get(k, "<missing>"), f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _json_leaf_diff(x, y, f"{path}[{i}]", out)
    elif a != b or type(a) is not type(b):
        out.append((path, a, b))


def _summarize_eval_diff(official: dict[str, Any], variant: dict[str, Any]) -> dict[str, Any]:
    diffs: list[tuple[str, Any, Any]] = []
    _json_leaf_diff(official, variant, "$", diffs)
    cat: list[dict[str, Any]] = []
    num: list[tuple[str, Any, Any, float, float]] = []
    for path, a_v, b_v in diffs:
        a_num = isinstance(a_v, (int, float)) and not isinstance(a_v, bool)
        b_num = isinstance(b_v, (int, float)) and not isinstance(b_v, bool)
        if a_num and b_num:
            d = abs(float(a_v) - float(b_v))
            sc = max(abs(float(a_v)), abs(float(b_v)))
            num.append((path, a_v, b_v, d, (d / sc) if sc > 0.0 else 0.0))
        else:
            cat.append({"path": path, "official_first_line": a_v, "sensitivity_last_line": b_v})
    num.sort(key=lambda t: (-t[4], t[0]))
    return {
        "kind": "REPORT_ONLY_NOT_A_VERDICT",
        "n_categorical_diffs": len(cat),
        "categorical_diffs": cat[:200],
        "n_numeric_diffs": len(num),
        "max_numeric_rel_diff": num[0][4] if num else 0.0,
        "max_numeric_rel_diff_path": num[0][0] if num else None,
        "numeric_diff_top10": [
            {"path": p, "official_first_line": a_v, "sensitivity_last_line": b_v, "abs_diff": d, "rel_diff": r}
            for p, a_v, b_v, d, r in num[:10]
        ],
    }


def _scrub_paths(obj: Any, replacements: list[tuple[str, str]]) -> Any:
    if isinstance(obj, str):
        for old, new in replacements:
            if old:
                obj = obj.replace(old, new)
        return obj
    if isinstance(obj, dict):
        return {k: _scrub_paths(v, replacements) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_scrub_paths(v, replacements) for v in obj]
    return obj


_PRESERVED_NAME_RE = re.compile(r"(?P<cid>.+)_(?P<utc>\d{8}T\d{6}Z)_(?P<hex>[0-9a-f]{6})_exception")


def _refinalize_build_peel_arm(
    spec: dict[str, Any],
    stage_dir: Path,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
    settled_nw: dict[str, Any] | None,
    common_meta: dict[str, Any],
    provenance: dict[str, Any],
) -> dict[str, Any]:
    """Build (do not publish) a W23-02b receipt from raw files already copied into stage_dir."""
    cid = spec["case_id"]
    if (stage_dir / "receipt.json").exists():
        raise RefinalizeRefused(f"{cid}: preserved folder unexpectedly contains receipt.json")
    marker_txt = (stage_dir / "engine_state_markers.txt").read_text(encoding="utf-8")
    states = s6.parse_states(marker_txt)
    grip_info, st_form, st_zero = _parse_peel_markers_strict(spec, marker_txt)
    with tempfile.TemporaryDirectory(prefix=f"wad23_refin_in_{cid}_") as td_in:
        bed, _deck_name, bed_sha, deck_sha = _materialize_arm_inputs(spec, ptbl, settled_nw, Path(td_in))
    meta = dict(common_meta)
    meta["bed_data_sha256"] = bed_sha
    meta["deck_sha256"] = deck_sha
    cdir = stage_dir / "contacts_raw"
    with tempfile.TemporaryDirectory(prefix=f"wad23_refin_pp_{cid}_") as td_pp, tempfile.TemporaryDirectory(
        prefix=f"wad23_refin_csv_{cid}_"
    ) as td_csv:
        pp = Path(td_pp)
        shutil.copy2(stage_dir / f"pull_trace_{cid}.txt", pp / "pull_trace.txt")
        shutil.copy2(stage_dir / f"atoms_key_endpoints_{cid}.dump", pp / "atoms_key.dump")
        (pp / "pairs.dump").write_text(
            (cdir / f"pairs_step0_{cid}.dump").read_text(encoding="utf-8")
            + (cdir / f"pairs_end_{cid}.dump").read_text(encoding="utf-8"),
            encoding="utf-8",
            newline="\n",
        )
        res = _assemble_peel_receipt(
            spec,
            bed,
            ptbl,
            states,
            marker_txt,
            grip_info,
            st_form,
            st_zero,
            postproc_tdir=pp,
            curve_out_dir=Path(td_csv),
            stage_dir=stage_dir,
            wall_s=0.0,
            common_meta=meta,
        )
        csv_ok, csv_rsn = _compare_csv_trace_columns(Path(td_csv) / f"peel_curve_{cid}.csv", stage_dir / f"peel_curve_{cid}.csv")
    if not csv_ok:
        raise RuntimeError(f"{cid}: run-written peel_curve CSV differs from first-kept regeneration ({csv_rsn})")
    for k in REFINALIZE_UNRECOVERABLE_FIELDS:
        if k in res:
            res[k] = None
    sens = compute_w2302b_peel_sensitivity(stage_dir, spec, ptbl, A_app_um2=float(bed["A_app_um2"]))
    res["refinalization"] = {
        **provenance,
        "regenerated_not_observed": {
            "bed_data_sha256": bed_sha,
            "deck_sha256": deck_sha,
            "note": "deterministic regeneration with the source code identity; the source run never wrote these into a receipt",
        },
        "unrecoverable_fields": dict(REFINALIZE_UNRECOVERABLE_FIELDS),
        "csv_trace_columns_match_first_kept_regeneration": True,
        "w23_02b_sensitivity": sens,
    }
    return res


def _render_refinalize_report(summary: dict[str, Any]) -> str:
    am = summary["amendment"]
    sr = summary["source_run"]
    head = [
        f"# W_ad 23-run refinalize (`{summary['status']}`)",
        "",
        f"- **{am['label_ko']}** · `{am['label']}` · rule `{am['rule']}` (kinematic rel ≤ `{am['kinematic_rel_tol']}`, other ≤ `{am['other_rel_to_curve_max_tol']}` × curve |max|, kept = `{am['kept_line']}`)",
        f"- Amendment doc `{am['doc_name']}` sha256 `{am['doc_sha256']}`",
        f"- Source job `{sr['job_id']}` · source dir `{sr['out_dir_name']}` · source status `{sr['status']}` · tree unchanged `{sr['tree_unchanged']}`",
        f"- LAMMPS runs in this mode: `{summary['lammps_runs']}` · refinalized `{len(summary['arms_refinalized'])}` · copied `{len(summary['arms_copied_verified'])}`",
        f"- Sensitivity (report only, not a verdict): categorical evaluation diffs `{summary['w23_02b_sensitivity']['evaluation_last_variant_diff']['n_categorical_diffs']}` · max numeric rel diff `{summary['w23_02b_sensitivity']['evaluation_last_variant_diff']['max_numeric_rel_diff']}`",
        "",
    ]
    return "\n".join(head) + render_markdown_report(summary)


def refinalize_preserved_mode(args: argparse.Namespace) -> int:
    """Re-finalize quarantined raw files of a finished RUN_ALL into a NEW out-dir under W23-02b (0 LAMMPS runs)."""

    def _refuse(msg: str) -> int:
        print(f"[REFINALIZE-REFUSED] {msg}", file=sys.stderr, flush=True)
        return 1

    if args.from_out_dir is None:
        return _refuse("--from-out-dir is required")
    if args.amendment_doc is None:
        return _refuse("--amendment-doc is required")
    if args.source_job_id is None or not re.fullmatch(r"[0-9]+", str(args.source_job_id)):
        return _refuse("--source-job-id must be a decimal job id")
    src_pack_sha = str(args.source_pack_sha256)
    if not _is_valid_full_sha256(src_pack_sha):
        return _refuse("--source-pack-sha256 must be an exact 64-hex SHA-256")
    if not Path(args.from_out_dir).is_dir():
        return _refuse("--from-out-dir is not a directory")
    src = Path(args.from_out_dir).resolve()
    dst = Path(args.out_dir).resolve()
    if _path_is_within(dst, src) or _path_is_within(src, dst):
        return _refuse("--out-dir must be a separate folder (not the source, not inside it, not containing it)")
    if dst.exists():
        if not dst.is_dir():
            return _refuse("--out-dir exists and is not a directory")
        leftovers = sorted(p.name for p in dst.iterdir() if p.name != LOCK_FILENAME)
        if leftovers:
            return _refuse(f"--out-dir must be empty (found {len(leftovers)} entries); use a new folder")
    amend_p = Path(args.amendment_doc)
    if not amend_p.is_file():
        return _refuse("--amendment-doc not found")
    amend_sha = _sha256_file(amend_p)
    scrub = [(str(dst), "<out>"), (str(src), "<source>"), (tempfile.gettempdir(), "<tmp>")]

    _ensure_standard_radii()
    t0 = time.perf_counter()
    try:
        with _SourceReadOnlyLock(src) as slock:
            # ---------------- read-only preparation (nothing written anywhere yet) ----------------
            before = _tree_manifest(src)
            sum_p = src / CANONICAL_SUMMARY_NAME
            rcp_p = src / CANONICAL_RECEIPT_NAME
            if not sum_p.is_file() or not rcp_p.is_file():
                raise RefinalizeRefused("source canonical summary/receipt missing")
            src_summary = json.loads(sum_p.read_text(encoding="utf-8"))
            src_receipt = json.loads(rcp_p.read_text(encoding="utf-8"))
            if src_summary.get("mode") != "RUN_ALL" or src_summary.get("canonical_full_pack") is not True:
                raise RefinalizeRefused("source is not a canonical full-pack RUN_ALL summary")
            if set(src_summary.get("selected_tracks") or []) != set(ALL_TRACKS):
                raise RefinalizeRefused("source selected_tracks is not the full 3-track pack")
            if src_receipt.get("summary_sha256") != before.get(CANONICAL_SUMMARY_NAME, {}).get("sha256"):
                raise RefinalizeRefused("source receipt.summary_sha256 does not match the source summary bytes")
            source_pv = src_summary.get("pack_version")
            if not isinstance(source_pv, str) or not source_pv:
                raise RefinalizeRefused("source pack_version missing")

            current_code = collect_code_hashes()
            source_code = dict(current_code)
            source_code["carbon_peel_followup_23run_pack.py"] = src_pack_sha
            source_manifest_sha = _sha256_bytes(_canonical_json_bytes(source_code))
            if source_manifest_sha != src_summary.get("code_manifest_sha256"):
                raise RefinalizeRefused(
                    "code identity mismatch: current audited modules + --source-pack-sha256 do not reproduce the source "
                    f"code_manifest_sha256 (got {source_manifest_sha[:16]}, source {str(src_summary.get('code_manifest_sha256'))[:16]})"
                )

            lmp_q = src_summary.get("lammps_qualification") or {}
            lmp_sha = lmp_q.get("lammps_bin_sha256") if isinstance(lmp_q, dict) else None
            if not _is_valid_full_sha256(lmp_sha):
                raise RefinalizeRefused("source lammps_qualification.lammps_bin_sha256 missing or invalid")

            specs = build_followup_23run_specs()
            spec_by_id = {sp["case_id"]: sp for sp in specs}
            src_spec_sha = {sp["case_id"]: compute_arm_spec_sha256(sp, source_code, pack_version=source_pv) for sp in specs}
            for cid_v, sh_v in (src_receipt.get("verified_arm_spec_sha256") or {}).items():
                if src_spec_sha.get(cid_v) != sh_v:
                    raise RefinalizeRefused(f"source spec_sha256 reconstruction mismatch for {cid_v}")

            nw_src = src / "nw_cache"
            nw_by_seed: dict[int, dict[str, Any]] = {}
            nw_meta: dict[int, tuple[str, str, str | None]] = {}
            for sd in (101, 202, 303):
                f_sha, g_sha, ent, ok_nw, rsn_nw = validate_nw_cache_entry(nw_src, sd, expected_lammps_bin_sha256=lmp_sha)
                if not ok_nw or f_sha is None or g_sha is None:
                    raise RefinalizeRefused(f"source nw_cache invalid for s{sd} ({rsn_nw})")
                nw_obj, f_sha2, g_sha2 = _load_and_validate_nw_json(nw_src / f"_settled_nonwoven_cnf_s{sd}.json", sd)
                if (f_sha2, g_sha2) != (f_sha, g_sha):
                    raise RefinalizeRefused(f"source nw_cache s{sd} changed while reading")
                nw_by_seed[sd] = nw_obj
                nw_meta[sd] = (f_sha, g_sha, str(ent.get("lammps_bin_sha256") or "") if isinstance(ent, dict) else None)

            error_arms = src_summary.get("error_arms") or {}
            pres_root = src / "_preserved_incomplete"
            pres_dirs = sorted(p for p in pres_root.iterdir() if p.is_dir()) if pres_root.is_dir() else []
            plan: dict[str, tuple[str, Any]] = {}
            attempt_diags: dict[str, dict[str, Any]] = {}
            for sp in specs:
                cid = sp["case_id"]
                cands = []
                for pdir in pres_dirs:
                    m = _PRESERVED_NAME_RE.fullmatch(pdir.name)
                    if m and m.group("cid") == cid:
                        cands.append((pdir, m.group("utc")))
                if (src / "arms" / cid).is_dir():
                    if cands or cid in error_arms:
                        attempt_diags[cid] = {"case_id": cid, "track_id": sp["track_id"], "reasons": ["ambiguous_source_arm_and_preserved_or_error"]}
                        continue
                    plan[cid] = ("COPY", src / "arms" / cid)
                elif cid in error_arms:
                    msg = str(error_arms[cid])
                    if sp["track_id"] not in (TRACK_7C, TRACK_6C) or REFINALIZE_SCOPE_ERROR_MARK not in msg:
                        attempt_diags[cid] = {"case_id": cid, "track_id": sp["track_id"], "reasons": ["source_failure_outside_W23-02b_scope"], "source_error": msg}
                        continue
                    if len(cands) != 1:
                        attempt_diags[cid] = {"case_id": cid, "track_id": sp["track_id"], "reasons": [f"preserved_folder_count_{len(cands)}_not_1"], "source_error": msg}
                        continue
                    plan[cid] = ("REFINALIZE", (cands[0][0], cands[0][1], msg))
                else:
                    attempt_diags[cid] = {"case_id": cid, "track_id": sp["track_id"], "reasons": ["absent_in_source_run"]}

            # ---------------- write phase (NEW out-dir only) ----------------
            with OutDirLock(dst, REFINALIZE_MODE_NAME):
                staging_root = dst / ".staging"
                staging_root.mkdir(parents=True, exist_ok=True)
                (dst / "arms").mkdir(parents=True, exist_ok=True)
                _copy_tree_verified(nw_src, dst / "nw_cache")
                now_utc = _utc_now()
                refin_code = current_code
                provenance_base = {
                    "kind": "REFINALIZED_FROM_PRESERVED_RAW_NO_RERUN",
                    "refinalization_label": REFINALIZE_STATUS_OK,
                    "rule": REFINALIZE_RULE,
                    "rule_tolerances": {
                        "kinematic_rel_tol": PULL_TRACE_DUP_RULES[REFINALIZE_RULE]["kinematic_rel_tol_str"],
                        "other_rel_to_curve_max_tol": PULL_TRACE_DUP_RULES[REFINALIZE_RULE]["other_rel_to_curve_max_tol_str"],
                        "kept_line": "first",
                    },
                    "amendment_label": REFINALIZE_AMENDMENT_LABEL,
                    "amendment_label_ko": REFINALIZE_AMENDMENT_LABEL_KO,
                    "amendment_doc_name": amend_p.name,
                    "amendment_doc_sha256": amend_sha,
                    "source_job_id": str(args.source_job_id),
                    "source_out_dir_name": src.name,
                    "source_pack_version": source_pv,
                    "source_code_manifest_sha256": src_summary.get("code_manifest_sha256"),
                    "source_pack_sha256": src_pack_sha,
                    "refinalize_pack_version": PACK_VERSION,
                    "refinalize_code_manifest_sha256": _sha256_bytes(_canonical_json_bytes(refin_code)),
                    "refinalize_pack_sha256": refin_code.get("carbon_peel_followup_23run_pack.py"),
                    "refinalize_code_git_sha": _git_head_sha_or_bundle_tag(),
                    "refinalize_utc": now_utc,
                    "lammps_runs": 0,
                }

                copied: list[str] = []
                refinalized: list[str] = []
                regen_check: dict[str, Any] = {}
                sens_by_cid: dict[str, dict[str, Any]] = {}
                for sp in specs:
                    cid = sp["case_id"]
                    if cid not in plan:
                        continue
                    kind, payload = plan[cid]
                    track_id = sp["track_id"]
                    sd = int(sp["seed"])
                    ptbl = s2.build_pair_table_custom(
                        W_cc=float(sp["W_CC_Jm2"]),
                        W_agc=float(sp["W_AgC_Jm2"]),
                        E_cb_gpa=float(sp["E_CB_GPa"]),
                        E_cnf_gpa=float(sp["E_CNF_GPa"]),
                    )
                    uses_nw = track_id in (TRACK_7C, TRACK_8B1)
                    exp_nw, exp_geom, nw_lmp = (nw_meta[sd] if uses_nw else (None, None, None))
                    stage_dir = staging_root / f"{cid}.{os.getpid()}.{uuid.uuid4().hex[:8]}"
                    stage_dir.mkdir(parents=True, exist_ok=False)
                    try:
                        if kind == "COPY":
                            src_arm: Path = payload
                            _copy_tree_verified(src_arm, stage_dir)
                            with tempfile.TemporaryDirectory(prefix=f"wad23_refin_rg_{cid}_") as td_rg:
                                _bed, _dn, rg_bed, rg_deck = _materialize_arm_inputs(sp, ptbl, nw_by_seed.get(sd), Path(td_rg))
                            rc_obj = json.loads((stage_dir / "receipt.json").read_text(encoding="utf-8"))
                            regen_check[cid] = {
                                "bed_data_sha256_match": rc_obj.get("bed_data_sha256") == rg_bed,
                                "deck_sha256_match": rc_obj.get("deck_sha256") == rg_deck,
                            }
                        else:
                            pdir, q_utc, src_err = payload
                            src_files = _copy_tree_verified(pdir, stage_dir)
                            common_meta = {
                                "pack_version": source_pv,
                                "track_id": track_id,
                                "case_id": cid,
                                "spec_sha256": src_spec_sha[cid],
                                "code_git_sha": src_summary.get("code_git_sha"),
                                "code_manifest_sha256": src_summary.get("code_manifest_sha256"),
                                "bed_data_sha256": None,
                                "deck_sha256": None,
                                "nw_settled_sha256": exp_nw,
                                "nw_settled_geom_sha256": exp_geom,
                                "lammps_bin_sha256": lmp_sha,
                                "lammps_version": lmp_q.get("lammps_version"),
                                "grip_method": sp["grip_method"],
                                "min_ngrip": int(sp["min_ngrip"]),
                                "study_status": sp["study_status"],
                                "timestamp_utc": now_utc,
                                **SCOPE_LABELS,
                            }
                            provenance = {
                                **provenance_base,
                                "source_spec_sha256": src_spec_sha[cid],
                                "source_preserved_dir": f"_preserved_incomplete/{pdir.name}",
                                "source_quarantine_utc": q_utc,
                                "source_error": _scrub_paths(src_err, scrub),
                                "source_files_sha256": src_files,
                            }
                            res = _refinalize_build_peel_arm(sp, stage_dir, ptbl, nw_by_seed.get(sd) if uses_nw else None, common_meta, provenance)
                            sens_by_cid[cid] = res["refinalization"]["w23_02b_sensitivity"]
                            _write_receipt_with_artifacts(stage_dir, res)

                        ok_v, v_reasons, _rec_v, v_diag = verify_arm_bundle(
                            stage_dir,
                            sp,
                            src_spec_sha[cid],
                            expected_nw_sha256=exp_nw,
                            expected_lammps_bin_sha256=lmp_sha,
                            nw_lammps_bin_sha256=(nw_lmp if uses_nw else None),
                            expected_nw_geom_sha256=exp_geom,
                            expected_pack_version=source_pv,
                        )
                        if not ok_v:
                            v_diag = dict(v_diag)
                            v_diag["reasons"] = v_reasons
                            v_diag.pop("arm_dir", None)
                            attempt_diags[cid] = _scrub_paths(v_diag, scrub)
                            _quarantine_dir(stage_dir, dst, cid, f"refin_verify_fail_{v_reasons[0] if v_reasons else 'unknown'}")
                            sens_by_cid.pop(cid, None)
                            continue
                        _replace_path_safe(stage_dir, dst / "arms" / cid)
                        (copied if kind == "COPY" else refinalized).append(cid)
                        print(f"[REFINALIZE {'COPY' if kind == 'COPY' else 'W23-02b'}-VERIFIED] {cid}", flush=True)
                    except Exception as exc:
                        attempt_diags[cid] = {
                            "case_id": cid,
                            "track_id": track_id,
                            "reasons": [_scrub_paths(f"refinalize_build_failed:{exc}", scrub)],
                        }
                        sens_by_cid.pop(cid, None)
                        if stage_dir.exists():
                            _quarantine_dir(stage_dir, dst, cid, "refin_exception")
                        print(f"[REFINALIZE-ERROR] {cid}: {_scrub_paths(str(exc), scrub)}", file=sys.stderr, flush=True)

                after = _tree_manifest(src)
                tree_unchanged = after == before
                final_verified, final_unverified = _scan_existing_arms(
                    dst,
                    specs,
                    src_spec_sha,
                    quarantine_bad=False,
                    expected_lammps_bin_sha256=lmp_sha,
                    expected_pack_version=source_pv,
                )
                unverified_all: dict[str, dict[str, Any]] = {}
                for cid_u, dg_u in {**attempt_diags, **final_unverified}.items():
                    dg_c = dict(dg_u)
                    dg_c.pop("arm_dir", None)
                    unverified_all[cid_u] = _scrub_paths(dg_c, scrub)
                evaluation = build_pack_evaluation(specs, final_verified, unverified_all, prior_cases_by_id=None)
                variant_verified = {
                    cid_v: (
                        _sensitivity_variant_record(rec_v, sens_by_cid[cid_v]["metrics_last"])
                        if sens_by_cid.get(cid_v, {}).get("computed")
                        else rec_v
                    )
                    for cid_v, rec_v in final_verified.items()
                }
                evaluation_last = build_pack_evaluation(specs, variant_verified, unverified_all, prior_cases_by_id=None)

                if not tree_unchanged:
                    status = REFINALIZE_STATUS_SOURCE_CHANGED
                elif len(final_verified) == len(specs):
                    status = REFINALIZE_STATUS_OK
                else:
                    status = REFINALIZE_STATUS_INCOMPLETE

                src_manifest_payload = {"source_out_dir_name": src.name, "before": before, "after": after}
                src_manifest_path = dst / REFINALIZE_SOURCE_MANIFEST_NAME
                _atomic_write_json(src_manifest_path, src_manifest_payload)
                summary: dict[str, Any] = {
                    "pack_version": PACK_VERSION,
                    "mode": REFINALIZE_MODE_NAME,
                    "status": status,
                    **SCOPE_LABELS,
                    "amendment": {
                        "rule": REFINALIZE_RULE,
                        "label": REFINALIZE_AMENDMENT_LABEL,
                        "label_ko": REFINALIZE_AMENDMENT_LABEL_KO,
                        "kinematic_rel_tol": PULL_TRACE_DUP_RULES[REFINALIZE_RULE]["kinematic_rel_tol_str"],
                        "other_rel_to_curve_max_tol": PULL_TRACE_DUP_RULES[REFINALIZE_RULE]["other_rel_to_curve_max_tol_str"],
                        "kept_line": "first",
                        "doc_name": amend_p.name,
                        "doc_sha256": amend_sha,
                    },
                    "source_run": {
                        "job_id": str(args.source_job_id),
                        "out_dir_name": src.name,
                        "pack_version": source_pv,
                        "status": src_summary.get("status"),
                        "code_git_sha": src_summary.get("code_git_sha"),
                        "code_manifest_sha256": src_summary.get("code_manifest_sha256"),
                        "source_pack_sha256": src_pack_sha,
                        "lammps_bin_sha256": lmp_sha,
                        "lammps_version": lmp_q.get("lammps_version"),
                        "lammps_qualified": lmp_q.get("qualified"),
                        "summary_sha256": before.get(CANONICAL_SUMMARY_NAME, {}).get("sha256"),
                        "receipt_sha256": before.get(CANONICAL_RECEIPT_NAME, {}).get("sha256"),
                        "n_verified_arms": src_summary.get("n_verified_arms"),
                        "error_arms_count": len(error_arms),
                        "n_files": len(before),
                        "tree_manifest_sha256_before": _sha256_bytes(_canonical_json_bytes(before)),
                        "tree_manifest_sha256_after": _sha256_bytes(_canonical_json_bytes(after)),
                        "tree_unchanged": tree_unchanged,
                        "shared_lock_status": slock.status,
                        "source_manifest_file": REFINALIZE_SOURCE_MANIFEST_NAME,
                        "source_manifest_file_sha256": _sha256_file(src_manifest_path),
                    },
                    "refinalize_code": {
                        "code_git_sha": provenance_base["refinalize_code_git_sha"],
                        "code_manifest_sha256": provenance_base["refinalize_code_manifest_sha256"],
                        "pack_sha256": provenance_base["refinalize_pack_sha256"],
                        "audited_modules_identical_to_source": True,
                    },
                    "lammps_runs": 0,
                    "timestamp_utc": _utc_now(),
                    "total_wall_s": round(time.perf_counter() - t0, 2),
                    "n_scheduled_arms": len(specs),
                    "n_verified_arms": len(final_verified),
                    "arms_copied_verified": copied,
                    "arms_refinalized": refinalized,
                    "missing_or_unverified_arms": [sp["case_id"] for sp in specs if sp["case_id"] not in final_verified],
                    "regeneration_crosscheck_copied_arms": regen_check,
                    "unverified_diagnostics": unverified_all,
                    "abort_error": None,
                    "evaluation": evaluation,
                    "w23_02b_sensitivity": {
                        "kind": "REPORT_ONLY_NOT_A_VERDICT",
                        "official_kept_line": "first",
                        "per_arm": {
                            cid_s: {
                                k: s_v.get(k)
                                for k in (
                                    "computed",
                                    "reason",
                                    "n_boundary_dups",
                                    "n_boundary_dups_with_difference",
                                    "max_rel_diff",
                                    "max_rel_diff_metric",
                                    "categorical_same",
                                    "last_variant_early_stop_replay",
                                )
                                if k in s_v
                            }
                            for cid_s, s_v in sorted(sens_by_cid.items())
                        },
                        "evaluation_last_variant_diff": _summarize_eval_diff(evaluation, evaluation_last),
                    },
                    "verified_arm_receipts": [final_verified[sp["case_id"]] for sp in specs if sp["case_id"] in final_verified],
                }
                summary = _scrub_paths(summary, scrub)
                sum_path = dst / REFINALIZE_SUMMARY_NAME
                rep_path = dst / REFINALIZE_REPORT_NAME
                _atomic_write_json(sum_path, summary)
                _atomic_write_text(rep_path, _render_refinalize_report(summary))
                _atomic_write_json(
                    dst / REFINALIZE_RECEIPT_NAME,
                    {
                        "pack_version": PACK_VERSION,
                        "mode": REFINALIZE_MODE_NAME,
                        "status": status,
                        **SCOPE_LABELS,
                        "summary_file": sum_path.name,
                        "summary_sha256": _sha256_file(sum_path),
                        "report_file": rep_path.name,
                        "report_sha256": _sha256_file(rep_path),
                        "source_manifest_file": src_manifest_path.name,
                        "source_manifest_sha256": _sha256_file(src_manifest_path),
                        "amendment_doc_sha256": amend_sha,
                        "source_job_id": str(args.source_job_id),
                        "n_scheduled_arms": len(specs),
                        "n_verified_arms": len(final_verified),
                        "verified_arm_spec_sha256": {c: final_verified[c]["spec_sha256"] for c in sorted(final_verified)},
                        "timestamp_utc": summary["timestamp_utc"],
                    },
                )
                print(
                    f"[{REFINALIZE_MODE_NAME} {status}] verified={len(final_verified)}/{len(specs)} "
                    f"refinalized={len(refinalized)} copied={len(copied)} source_unchanged={tree_unchanged} lammps_runs=0",
                    flush=True,
                )
                return 0 if status == REFINALIZE_STATUS_OK else 1
    except LockContentionError as exc:
        print(f"[LOCK-CONTENTION] {exc}", file=sys.stderr, flush=True)
        return 1
    except RefinalizeRefused as exc:
        return _refuse(_scrub_paths(str(exc), scrub))
    except Exception as exc:  # fail closed: nothing is ever written to the source; the NEW out-dir may hold partial staging
        print(f"[REFINALIZE-FAILED] {type(exc).__name__}: {_scrub_paths(str(exc), scrub)}", file=sys.stderr, flush=True)
        return 1


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="W_ad Follow-Up Pack (23 runs: 7C 12 + 6C 8 + 8B1_EXT 3).")
    ap.add_argument("--mode", choices=["check-only", "run-all", "analyze-only", "refinalize-preserved"], default="check-only")
    ap.add_argument("--out-dir", type=Path, default=Path("out_wad_followup_23run"))
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--nw-cache-dir", type=Path, default=None, help="Optional dir with _settled_nonwoven_cnf_s*.json caches.")
    ap.add_argument("--workers", type=int, default=20)
    ap.add_argument("--limit-s", type=float, default=30600.0, help="Global wall-clock limit in seconds (default 8.5h).")
    ap.add_argument("--tracks", nargs="+", choices=list(ALL_TRACKS), default=None, help="Optional track subset (non-canonical).")
    ap.add_argument("--qualify-lmp", action="store_true", help="In check-only mode, run 0-step LAMMPS binary qualification.")
    ap.add_argument("--skip-lmp-qualify", action="store_true", help="Skip LAMMPS qualification in run-all (mocked unit tests only).")
    ap.add_argument("--mock-lmp-sha256", default=None, help="Optional mock engine SHA-256 used only with --skip-lmp-qualify in tests.")
    ap.add_argument("--expected-lammps-bin-sha256", default=None, help="Optional engine SHA-256 filter for analyze-only.")
    ap.add_argument("--confirm-design-go", action="store_true", help="Required guard for run-all after Codex DESIGN_GO.")
    ap.add_argument("--prior-archive", action="append", default=None, help="Optional prior archive/dir/json for analyze-only.")
    ap.add_argument(
        "--from-out-dir",
        type=Path,
        default=None,
        help="refinalize-preserved: finished RUN_ALL out-dir (read-only source; never written, moved or locked exclusively).",
    )
    ap.add_argument(
        "--amendment-doc",
        type=Path,
        default=None,
        help="refinalize-preserved: W23-02b registration document; its sha256 is bound into every refinalized receipt.",
    )
    ap.add_argument("--source-job-id", default=None, help="refinalize-preserved: scheduler job id of the source run (e.g. 395821).")
    ap.add_argument(
        "--source-pack-sha256",
        default=REFINALIZE_DEFAULT_SOURCE_PACK_SHA256,
        help="refinalize-preserved: sha256 of the pack script the SOURCE run used (default = v7 bytes; checked against the source code_manifest_sha256).",
    )
    args = ap.parse_args(argv)

    if args.mode == "check-only":
        res = run_check_only(qualify_lmp=args.qualify_lmp, lmp_bin=args.lmp_bin)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.mode == "run-all":
        return run_all_mode(args)
    if args.mode == "refinalize-preserved":
        return refinalize_preserved_mode(args)
    return analyze_only_mode(args)


if __name__ == "__main__":
    raise SystemExit(main())
