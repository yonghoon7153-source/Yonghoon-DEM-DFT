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

Preregistration:
  docs/reviews/dft_carbon_peel_stage7c_6c_8b1ext_20261204/preregistration.md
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


PACK_VERSION = "wad_followup_23run_v1"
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
DEFAULT_NW_S101_REL = Path("docs/reviews/dft_carbon_peel_stage6_bonus_20261201/_settled_nonwoven_cnf_s101.json")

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


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}.{uuid.uuid4().hex[:8]}"
    try:
        with tmp.open("w", encoding="utf-8", newline="\n") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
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


def compute_arm_spec_sha256(spec: dict[str, Any], code_hashes: dict[str, str], init_geom_sha: str | None = None) -> str:
    """Compute immutable spec_sha256 binding code hashes, spec fields, radii, and initial geometry."""
    geom_sha = init_geom_sha if init_geom_sha is not None else compute_init_geom_sha256(spec)
    ptbl = s2.build_pair_table_custom(
        W_cc=float(spec["W_CC_Jm2"]),
        W_agc=float(spec["W_AgC_Jm2"]),
        E_cb_gpa=float(spec["E_CB_GPa"]),
        E_cnf_gpa=float(spec["E_CNF_GPa"]),
    )
    ptbl_norm = {f"{i}_{j}": list(vals) for (i, j), vals in sorted(ptbl.items())}
    payload = {
        "pack_version": PACK_VERSION,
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


def parse_pull_trace_strict(trace_path: Path) -> tuple[list[dict[str, float]] | None, bool, str]:
    """Strictly parse pull_trace.txt: reject malformed/nonfinite/regressing rows, deduplicate exact chunk boundaries."""
    if not trace_path.is_file():
        return None, False, "missing_pull_trace"
    rows: list[dict[str, float]] = []
    seen_by_step: dict[int, dict[str, float]] = {}
    prev_st: int | None = None
    header: list[str] | None = None
    required_cols = ("step", "time_us", "disp_band_um", "disp_grip_um", "F_top_nN", "F_bot_nN", "ke")
    for line_no, raw_ln in enumerate(trace_path.read_text(encoding="utf-8").splitlines(), start=1):
        s = raw_ln.strip()
        if not s or s.startswith("#"):
            continue
        parts = s.split()
        if header is None:
            header = parts
            for rc in required_cols:
                if rc not in header:
                    return None, False, f"missing_header_col:{rc}"
            continue
        if len(parts) != len(header):
            return None, False, f"malformed_row_cols:line_{line_no}"
        try:
            st_f = float(parts[0])
            if not math.isfinite(st_f) or not st_f.is_integer():
                return None, False, f"non_integer_step:line_{line_no}"
            st = int(st_f)
            rec: dict[str, float] = {"step": float(st)}
            for col, tok in zip(header[1:], parts[1:]):
                fv = float(tok)
                if not math.isfinite(fv):
                    return None, False, f"nonfinite_value:{col}:line_{line_no}"
                rec[col] = fv
        except ValueError:
            return None, False, f"non_numeric_row:line_{line_no}"
        if prev_st is not None and st < prev_st:
            return None, False, f"step_regression:line_{line_no}"
        if st in seen_by_step:
            # Chunk-boundary duplicate step is permitted iff values are finite (matches s5.parse_trace_dedup first-seen)
            continue
        seen_by_step[st] = rec
        prev_st = st
        rows.append(rec)
    if len(rows) < 5:
        return None, False, "too_few_pull_trace_rows"
    return rows, True, "ok"


def recompute_peel_metrics_from_raw(
    pull_trace_path: Path,
    peel_curve_path: Path,
    atoms_endpoints_path: Path,
    pairs_step0_path: Path,
    pairs_end_path: Path,
    A_app_um2: float,
    ptbl: dict[tuple[int, int], tuple[float, float, float, float, float]],
) -> tuple[dict[str, Any] | None, bool, str]:
    """Independently recompute ALL published Mode-B peel metrics directly from archived raw files."""
    _ensure_standard_radii()
    curve_qc = s7b.audit_peel_curve_csv(peel_curve_path)
    if not curve_qc.get("exists"):
        return None, False, "missing_peel_curve_csv"
    if curve_qc["n_rows"] < 5:
        return None, False, "too_few_peel_curve_rows"
    if curve_qc["dup_steps"] != 0 or curve_qc["non_monotonic_steps"] != 0 or curve_qc["nonfinite_count"] != 0:
        return None, False, f"peel_curve_qc_fail:{curve_qc}"

    trace, ok_tr, rsn_tr = parse_pull_trace_strict(pull_trace_path)
    if not ok_tr or trace is None:
        return None, False, rsn_tr
    if len(trace) != curve_qc["n_rows"]:
        return None, False, f"row_count_mismatch_trace_vs_csv:{len(trace)}!={curve_qc['n_rows']}"

    # Verify CSV step / sigma_MPa / disp_grip_um / disp_band_um match pull_trace row-by-row!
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

    sigmas = [float(r["F_top_nN"]) / (A_app_um2 * 1000.0) for r in trace]
    sigmas_bot = [float(r["F_bot_nN"]) / (A_app_um2 * 1000.0) for r in trace]
    dbands = [0.0 if abs(float(r["disp_band_um"])) < 1e-12 else float(r["disp_band_um"]) for r in trace]
    dgrips = [0.0 if abs(float(r["disp_grip_um"])) < 1e-12 else float(r["disp_grip_um"]) for r in trace]

    idx_max = max(range(len(sigmas)), key=lambda k: sigmas[k])
    sigma_max = sigmas[idx_max]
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

    # Recompute break_location, frac_agc_moved_up, frac_cnf_stayed_bot, and interfacial_contact_loss_frac
    if not atoms_endpoints_path.is_file():
        return None, False, "missing_atoms_key_endpoints"
    if not pairs_step0_path.is_file() or not pairs_end_path.is_file():
        return None, False, "missing_pairs_step0_or_end"
    try:
        a0, a1 = s1.parse_last_and_first_atoms(atoms_endpoints_path)
        snaps0, _ = s2.parse_pairs_dump_custom(pairs_step0_path, A_app_um2, ptbl)
        snaps1, _ = s2.parse_pairs_dump_custom(pairs_end_path, A_app_um2, ptbl)
    except Exception as exc:
        return None, False, f"endpoint_dump_parse_error:{exc}"
    if not a0 or not a1 or not snaps0 or not snaps1:
        return None, False, "empty_endpoint_dumps"
    st0 = snaps0[sorted(snaps0.keys())[0]]
    st1 = snaps1[sorted(snaps1.keys())[-1]]

    thresh = 0.5 * max(end_dg, 0.05)
    n_agc_tot = n_agc_up = n_cnf_tot = n_cnf_dn = 0
    for aid, (tp, z0) in a0.items():
        if aid not in a1:
            continue
        dz = a1[aid][1] - z0
        if tp in (2, 3):
            n_agc_tot += 1
            if dz > thresh:
                n_agc_up += 1
        elif tp == 1:
            n_cnf_tot += 1
            if dz <= thresh:
                n_cnf_dn += 1
    if n_agc_tot == 0 or n_cnf_tot == 0:
        return None, False, "missing_agc_or_cnf_atoms_in_endpoints"
    frac_agc_up = n_agc_up / n_agc_tot
    frac_cnf_dn = n_cnf_dn / n_cnf_tot
    n_inter_start = int(st0["n_inter"])
    n_inter_end = int(st1["n_inter"])
    # Cross-check CSV first/last contact count rows directly against archived step0/end pair dumps
    if int(round(float(rdr[0]["n_contacts_interlayer"]))) != n_inter_start:
        return None, False, "csv_first_n_inter_mismatch_pairs_step0"
    if int(round(float(rdr[-1]["n_contacts_interlayer"]))) != n_inter_end:
        return None, False, "csv_last_n_inter_mismatch_pairs_end"
    inter_lost_frac = (n_inter_start - n_inter_end) / max(n_inter_start, 1)
    if frac_agc_up >= 0.80 and frac_cnf_dn >= 0.80 and inter_lost_frac >= 0.80:
        break_loc = "interlayer"
    elif frac_agc_up < 0.80 and frac_cnf_dn >= 0.80:
        break_loc = "mixed_interlayer_AgC" if inter_lost_frac >= 0.50 else "intralayer_AgC"
    elif frac_cnf_dn < 0.80 and frac_agc_up >= 0.80:
        break_loc = "mixed_interlayer_VGCF" if inter_lost_frac >= 0.50 else "intralayer_VGCF"
    else:
        break_loc = "mixed"

    return (
        {
            "trace_rows_dedup": len(trace),
            "curve_qc": curve_qc,
            "sigma_max_MPa": round(sigma_max, 5),
            "end_sigma_MPa": round(end_sigma, 5),
            "closing_stress_pct": closing_stress_pct,
            "final_disp_grip_um": round(end_dg, 5),
            "G_dem_J_m2": round(G_dem, 6),
            "G_dem_grip_J_m2": round(G_dem_grip, 6),
            "action_reaction_diff_peak_pct": round(ar_diff_pct, 3),
            "truncated": truncated,
            "frac_agc_moved_up": round(frac_agc_up, 4),
            "frac_agc_moved_up_exact": round(frac_agc_up, 6),
            "frac_cnf_stayed_bot": round(frac_cnf_dn, 4),
            "frac_cnf_stayed_bot_exact": round(frac_cnf_dn, 6),
            "n_contacts_interlayer_start": n_inter_start,
            "n_contacts_interlayer_end": n_inter_end,
            "interfacial_contact_loss_frac": round(inter_lost_frac, 6),
            "break_location": break_loc,
        },
        True,
        "ok",
    )


# ---------------------------------------------------------------------------
# LAMMPS Binary Qualification (0 production steps)
# ---------------------------------------------------------------------------
def qualify_lammps_binary(lmp_bin: str) -> dict[str, Any]:
    """Qualify lmp_serial binary on the target host with a 0-step 2-atom feature check."""
    resolved = shutil.which(lmp_bin) or lmp_bin
    bin_path = Path(resolved)
    if not bin_path.is_file():
        raise RuntimeError(f"LAMMPS binary not found: {lmp_bin} (resolved={resolved})")
    bin_sha = _sha256_file(bin_path)

    help_proc = subprocess.run([str(bin_path), "-help"], capture_output=True, text=True, timeout=30)
    help_text = (help_proc.stdout or "") + "\n" + (help_proc.stderr or "")
    first_lines = [ln.strip() for ln in help_text.splitlines() if ln.strip()]
    version_line = next((ln for ln in first_lines if "LAMMPS" in ln), first_lines[0] if first_lines else "UNKNOWN")

    data_txt = """LAMMPS qualification 2-atom bpm/sphere data

2 atoms
1 bonds
1 atom types
1 bond types

0.0 2.0 xlo xhi
0.0 2.0 ylo yhi
-0.25 4.0 zlo zhi

Atoms # bpm/sphere

1 1 1 0.25 1.60 0.50 0.50 0.50
2 1 1 0.25 1.60 0.75 0.50 0.50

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

group g_top id 2
group g_bot id 1

fix wbot all wall/gran granular hertz/material 2.0e7 2.0e5 0.30 tangential mindlin NULL 1.0 0.0 damping viscoelastic zplane 0.0 NULL contacts
fix f_rig g_top rigid/nve single force 1 off off on torque 1 off off off
fix f_bot g_bot move linear 0.0 0.0 0.0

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
        if "STATE_QUAL_BONDS nb=1" not in proc.stdout:
            raise RuntimeError(f"LAMMPS qualification marker missing in stdout:\n{proc.stdout[-800:]}")

    return {
        "qualified": True,
        "lammps_bin": str(bin_path),
        "lammps_bin_sha256": bin_sha,
        "lammps_version": version_line,
        "styles_verified": [
            "units_micro",
            "atom_style_bpm_sphere",
            "pair_style_granular_jkr_mindlin",
            "bond_style_bpm_rotational_break_yes",
            "fix_wall_gran_hertz_material",
            "fix_rigid_nve_freez",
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
) -> tuple[bool, list[str], dict[str, Any] | None, dict[str, Any]]:
    """Fail-closed full verification of one archived arm directory against raw files on disk."""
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

    # 1) Core identity, immutable spec_sha256, and spec-echoed metadata parity (prevents metadata-only receipt tamper!)
    if receipt.get("pack_version") != PACK_VERSION:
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
    if expected_nw_sha256 is not None and track_id in (TRACK_7C, TRACK_8B1):
        if receipt.get("nw_settled_sha256") != expected_nw_sha256:
            reasons.append("nw_settled_sha256_mismatch")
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
        if not isinstance(exp_h, str) or len(exp_h) != 64:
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
        # Markers: STATE_FORM, STATE_ZERO, STATE_GRIP (+ STATE_OPER for 6C)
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

        # Raw peel curve + pull_trace + endpoints recomputation
        recomp, ok_r, rsn_r = recompute_peel_metrics_from_raw(
            arm_dir / f"pull_trace_{cid}.txt",
            arm_dir / f"peel_curve_{cid}.csv",
            arm_dir / f"atoms_key_endpoints_{cid}.dump",
            arm_dir / f"contacts_raw/pairs_step0_{cid}.dump",
            arm_dir / f"contacts_raw/pairs_end_{cid}.dump",
            A_app_um2,
            ptbl,
        )
        if not ok_r or recomp is None:
            reasons.append(f"raw_peel_recomp_fail:{rsn_r}")
        else:
            diag["recomputed_peel"] = recomp
            if receipt.get("trace_rows_dedup") != recomp["trace_rows_dedup"]:
                reasons.append("trace_rows_dedup_mismatch")
            if receipt.get("truncated") is not recomp["truncated"]:
                reasons.append("truncated_flag_mismatch")
            if receipt.get("break_location") != recomp["break_location"]:
                reasons.append("break_location_mismatch")
            if receipt.get("n_contacts_interlayer_start") != recomp["n_contacts_interlayer_start"]:
                reasons.append("n_contacts_interlayer_start_mismatch")
            if receipt.get("n_contacts_interlayer_end") != recomp["n_contacts_interlayer_end"]:
                reasons.append("n_contacts_interlayer_end_mismatch")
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
                if ok_bd and st_b1_done is not None:
                    if not _float_close(live_m.get("ux_end_um"), st_b1_done["ux"], 2e-3):
                        reasons.append("b1_state_done_ux_mismatch_trace")
                    if not _float_close(live_m.get("uz_end_um"), st_b1_done["uz"], 2e-3):
                        reasons.append("b1_state_done_uz_mismatch_trace")
                for mk, mv in live_m.items():
                    rv = receipt.get(mk)
                    if isinstance(mv, float):
                        if not _float_close(rv, mv, 1e-6):
                            reasons.append(f"shear_metric_mismatch:{mk}")
                    elif rv != mv:
                        reasons.append(f"shear_metric_mismatch:{mk}")

    ok_all = len(reasons) == 0
    return ok_all, reasons, (receipt if ok_all else None), diag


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
                status = "NO_TRANSITION_ABOVE_35MPa"
                b_nom = b_act = b_w = b_hw = None
                strict_5 = False
            elif all(r == 2 for r in ranks):
                status = "TRANSITION_BELOW_20MPa"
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

    envelope = (
        [min(b[0] for b in valid_brackets), max(b[1] for b in valid_brackets)]
        if len(valid_brackets) == len(SEEDS_7C)
        else None
    )
    return {
        "track_id": TRACK_7C,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "grip_protocol": "z_p95_binary_search_ngrip_ge_300_unified_20_25_30_35_MPa",
        "grey_zone_f_up_bounds": [GREY_ZONE_LO, GREY_ZONE_HI],
        "n_expected_arms": 12,
        "n_verified_arms": sum(1 for k in verified_by_id if k.startswith("S7C_")),
        "n_seeds_strict_5mpa_bracket_qualified": n_strict_5mpa,
        "three_seed_bracket_envelope_nominal_MPa": envelope,
        "envelope_note": (
            "Union [min(P_lo), max(P_hi)] across all 3 independently bracketed seeds; never a CI or pooled error."
            if envelope is not None
            else "Null because at least one seed lacks a clean bounded bracket inside [20, 35] MPa."
        ),
        "cross_track_pairing_with_6c_forbidden": True,
        "per_seed": per_seed,
        "by_pressure": by_pressure,
    }


def evaluate_track_6c(
    verified_by_id: dict[str, dict[str, Any]],
    unverified_diags: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Evaluate Track 6C s202/s303 (4 named conditions each), same-seed pouch denominator & 5-stage bond audit."""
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
        pouch_valid_denom = bool(
            pouch_rec is not None
            and pouch_rec.get("truncated") is False
            and float(pouch_rec.get("sigma_max_MPa", 0.0)) > 0.0
        )
        pouch_sig = float(pouch_rec["sigma_max_MPa"]) if pouch_valid_denom and pouch_rec is not None else None

        cond_out: dict[str, Any] = {}
        broken_seq: list[int | None] = []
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
                    "sigma_ratio_vs_same_seed_pouch": None,
                    "strict_gt_2p0x_met": None,
                    "G_dem_J_m2_untruncated": None,
                }
                if cond in ("mold_1x", "mold_2x", "mold_4x"):
                    broken_seq.append(None)
                continue

            sig = float(rec["sigma_max_MPa"])
            trunc = bool(rec["truncated"])
            ratio_obs = round(sig / pouch_sig, 6) if (pouch_sig is not None and pouch_sig > 0.0) else None
            ratio_untrunc = ratio_obs if (ratio_obs is not None and not trunc) else None
            strict_gt_2x = (
                bool(ratio_untrunc > 2.0 + BOUNDARY_EPS)
                if (cond != "pouch_1x" and ratio_untrunc is not None)
                else None
            )
            bs = rec["vgcf_bond_stats"]
            tr = rec["bond_stage_type_audit"]["transitions"]
            if cond in ("mold_1x", "mold_2x", "mold_4x"):
                broken_seq.append(bs["nbonds_broken_comp"])

            cond_out[cond] = {
                "case_id": cid,
                "verified": True,
                "denominator_case_id": pouch_cid,
                "denominator_valid_untruncated": pouch_valid_denom,
                "P_form_achieved_MPa": rec["P_form_achieved_MPa"],
                "P_oper_achieved_MPa": rec["P_oper_achieved_MPa"],
                "Pbot_after_unload_MPa": rec["Pbot_after_unload_MPa"],
                "n_top_grip": rec["n_top_grip"],
                "sigma_max_MPa": sig,
                "end_sigma_MPa": rec["end_sigma_MPa"],
                "closing_stress_pct": rec["closing_stress_pct"],
                "truncated": trunc,
                "sigma_ratio_vs_same_seed_pouch_observed": ratio_obs,
                "sigma_ratio_vs_same_seed_pouch_untruncated": ratio_untrunc,
                "strict_gt_2p0x_met": strict_gt_2x,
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

        mono_dec = (
            bool(broken_seq[0] >= broken_seq[1] >= broken_seq[2])
            if len(broken_seq) == 3 and all(x is not None for x in broken_seq)
            else None
        )
        per_seed[f"s{sd}"] = {
            "seed": sd,
            "same_seed_pouch_denominator_case_id": pouch_cid,
            "same_seed_pouch_valid": pouch_valid_denom,
            "bond_breakage_monotone_nonincreasing_1x_2x_4x": mono_dec,
            "conditions": cond_out,
        }

    return {
        "track_id": TRACK_6C,
        "study_status": "DEVELOPMENT_DATA_ONLY",
        "named_4_conditions_per_seed": list(CONDITIONS_6C),
        "omitted_s101_diagnostics_explicit": ["mold_8x", "t2only_4x"],
        "n_expected_arms": 8,
        "n_verified_arms": sum(1 for k in verified_by_id if k.startswith("S6C_")),
        "cross_track_pairing_with_7c_forbidden": True,
        "historical_s101_record": HISTORICAL_S6B_S101_RECORD,
        "per_seed": per_seed,
    }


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
            "study_status": rec["study_status"],
            "prereg_b1_disposition": rec["prereg_b1_disposition"],
            "shear_mode": rec["shear_mode"],
            "seed": rec["seed"],
            "velocity_mps": rec["velocity_mps"],
            "max_disp_um": rec["max_disp_um"],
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

    # Optional same-seed rate comparison against validated prior v=0.05 records (if supplied via --prior-archive)
    rate_pairs: dict[str, Any] = {}
    if prior_b1_by_id:
        for sd in (202, 303):
            c_slow = f"S8_mode2_freez_mold20_s{sd}_v0p025_p95"
            c_fast = f"S8_mode2_freez_mold20_s{sd}_v0p05_p95"
            r_slow = verified_by_id.get(c_slow)
            r_fast = prior_b1_by_id.get(c_fast)
            if r_slow is not None and r_fast is not None:
                t_f = float(r_fast["tau_max_MPa"])
                t_s = float(r_slow["tau_max_MPa"])
                g_f = float(r_fast["G_II_excess_protocol_J_m2"])
                g_s = float(r_slow["G_II_excess_protocol_J_m2"])
                rate_pairs[f"s{sd}"] = {
                    "fast_case_id": c_fast,
                    "slow_case_id": c_slow,
                    "tau_max_v0p05_MPa": t_f,
                    "tau_max_v0p025_MPa": t_s,
                    "delta_tau_max_pct": round(100.0 * (t_s - t_f) / t_f, 4) if t_f > 0 else None,
                    "G_II_excess_v0p05_J_m2": g_f,
                    "G_II_excess_v0p025_J_m2": g_s,
                    "delta_G_II_excess_pct": round(100.0 * (g_s - g_f) / g_f, 4) if g_f > 0 else None,
                    "max_abs_sigzz_over_taumax_v0p025": r_slow.get("max_abs_sigzz_over_taumax"),
                    "r2_b102_note": "Reports both delta_tau_max and delta_G_II_excess; does not claim quasi-static limit or reopen preregistered B1.",
                }

    return {
        "track_id": TRACK_8B1,
        "study_status": "EXPLORATORY_POST_STRUCTURAL_HOLD",
        "prereg_b1_disposition": "STRUCTURAL_HOLD_FINAL",
        "separate_from_7c_6c": True,
        "n_expected_arms": 3,
        "n_verified_arms": sum(1 for cid in target_ids if cid in verified_by_id),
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
        timeout_s = None if deadline_monotonic is None else max(1.0, deadline_monotonic - time.monotonic())
        out, err = proc.communicate(timeout=timeout_s)
        return int(proc.returncode), out, err, time.perf_counter() - t0, False
    except subprocess.TimeoutExpired:
        try:
            proc.terminate()
            out, err = proc.communicate(timeout=10.0)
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
    safe_r = re.sub(r"[^A-Za-z0-9_.-]+", "_", reason)[:48]
    dst = q_root / f"{tag}_{ts}_{uuid.uuid4().hex[:6]}_{safe_r}"
    shutil.move(str(src_dir), str(dst))
    return dst


def _execute_one_arm(
    spec: dict[str, Any],
    spec_sha256: str,
    code_hashes: dict[str, str],
    lmp_bin: str,
    lmp_qual: dict[str, Any],
    out_dir: Path,
    settled_nw: dict[str, Any] | None,
    nw_settled_sha256: str | None,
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
            bed_sha = _sha256_file(tdir / "bed.data")
            deck_sha = _sha256_file(tdir / deck_name)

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
                "lammps_bin_sha256": lmp_qual.get("lammps_bin_sha256"),
                "lammps_version": lmp_qual.get("lammps_version"),
                "grip_method": spec["grip_method"],
                "min_ngrip": int(spec["min_ngrip"]),
                "study_status": spec["study_status"],
                "timestamp_utc": _utc_now(),
                **SCOPE_LABELS,
            }

            if track_id in (TRACK_7C, TRACK_6C):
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

                # Copy raw archives into stage_dir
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

                bond_stats: dict[str, Any] | None = None
                bond_audit: dict[str, Any] | None = None
                if track_id == TRACK_6C:
                    bdir = stage_dir / "bonds_raw"
                    bdir.mkdir(parents=True, exist_ok=True)
                    for st in s6b.STAGE_ORDER:
                        src_b = tdir / f"bonds_{st}.dump"
                        if src_b.is_file():
                            shutil.copy2(src_b, bdir / f"bonds_{st}.dump")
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

                res = s5.postprocess_stage5(spec, bed, ptbl, states, tdir, stage_dir, wall_s, bond_stats=bond_stats)
                recomp, ok_rc, rsn_rc = recompute_peel_metrics_from_raw(
                    stage_dir / f"pull_trace_{cid}.txt",
                    stage_dir / f"peel_curve_{cid}.csv",
                    stage_dir / f"atoms_key_endpoints_{cid}.dump",
                    cdir / f"pairs_step0_{cid}.dump",
                    cdir / f"pairs_end_{cid}.dump",
                    bed["A_app_um2"],
                    ptbl,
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

                res["dup_steps"] = recomp["curve_qc"]["dup_steps"]
                res["nonfinite_count"] = recomp["curve_qc"]["nonfinite_count"]
                res["curve_qc"] = recomp["curve_qc"]
                res["closing_stress_pct"] = recomp["closing_stress_pct"]
                res["frac_agc_moved_up_exact"] = recomp["frac_agc_moved_up_exact"]
                res["frac_cnf_stayed_bot_exact"] = recomp["frac_cnf_stayed_bot_exact"]
                res["interfacial_contact_loss_frac"] = recomp["interfacial_contact_loss_frac"]
                res["exact_dR_peak_comp"] = exact_peak
                res["exact_dR_step0"] = exact_step0
                res["contact_area_ratio_start"] = exact_step0["A_real_over_A_app_exact_dR"]
                res["n_total_spheres"] = bed["n_total"]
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
                    "A_app_um2": round(float(bed["A_app_um2"]), 6),
                    "n_atoms": len(bed["atoms"]),
                    "n_bonds": len(bed["bonds"]),
                    "wall_s": round(wall_s, 2),
                }

            # Hash every archived file in stage_dir into artifact_sha256s BEFORE writing receipt.json
            art_sha: dict[str, str] = {}
            for fp in sorted(stage_dir.rglob("*"), key=lambda x: x.relative_to(stage_dir).as_posix()):
                if fp.is_file() and fp.name != "receipt.json":
                    rel = fp.relative_to(stage_dir).as_posix()
                    art_sha[rel] = _sha256_file(fp)
            res["artifact_sha256s"] = art_sha
            _atomic_write_json(stage_dir / "receipt.json", res)

        # Self-verify staged arm BEFORE publishing into out_dir/arms/<cid>
        ok_v, v_reasons, verified_rec, _ = verify_arm_bundle(
            stage_dir, spec, spec_sha256, expected_nw_sha256=nw_settled_sha256
        )
        if not ok_v or verified_rec is None:
            _quarantine_dir(stage_dir, out_dir, cid, f"self_verify_fail_{v_reasons[0] if v_reasons else 'unknown'}")
            return "ERROR", None, f"self_verify_fail:{v_reasons}"

        arms_root = out_dir / "arms"
        arms_root.mkdir(parents=True, exist_ok=True)
        final_dir = arms_root / cid
        if final_dir.exists():
            _quarantine_dir(final_dir, out_dir, cid, "replaced_prior_unverified")
        os.replace(stage_dir, final_dir)
        return "DONE", verified_rec, "ok"

    except Exception as exc:
        if stage_dir.exists():
            _quarantine_dir(stage_dir, out_dir, cid, "exception")
        return "ERROR", None, str(exc)


# ---------------------------------------------------------------------------
# Settled Nonwoven VGCF Cache Management (s101 verified canonical + s202/s303)
# ---------------------------------------------------------------------------
def _load_and_validate_nw_json(path: Path, seed: int) -> tuple[dict[str, Any], str]:
    raw_bytes = path.read_bytes()
    sha = _sha256_bytes(raw_bytes)
    if seed == 101 and sha != CANONICAL_NW_S101_SHA256:
        raise RuntimeError(
            f"s101 settled nonwoven cache SHA-256 mismatch: got {sha}, expected {CANONICAL_NW_S101_SHA256}"
        )
    nw = json.loads(raw_bytes.decode("utf-8"))
    if not isinstance(nw, dict) or "atoms" not in nw or "bonds" not in nw or "bot_grip_ids" not in nw:
        raise RuntimeError(f"Invalid settled nonwoven JSON schema: {path}")
    nw["atoms"] = [tuple(a) for a in nw["atoms"]]
    nw["bonds"] = [tuple(b) for b in nw["bonds"]]
    return nw, sha


def prepare_settled_nonwoven_caches(
    needed_seeds: list[int],
    lmp_bin: str,
    out_dir: Path,
    nw_cache_dir: Path | None,
    workers: int,
) -> tuple[dict[int, dict[str, Any]], dict[int, str]]:
    """Load or settle gravity-settled nonwoven VGCF mats atomically with SHA-256 tracking."""
    cache_root = out_dir / "nw_cache"
    cache_root.mkdir(parents=True, exist_ok=True)
    settled_map: dict[int, dict[str, Any]] = {}
    sha_map: dict[int, str] = {}
    to_settle: list[int] = []

    default_s101 = REPO_ROOT / DEFAULT_NW_S101_REL

    for sd in sorted(set(needed_seeds)):
        dst = cache_root / f"_settled_nonwoven_cnf_s{sd}.json"
        if not dst.is_file():
            candidates: list[Path] = []
            if nw_cache_dir is not None:
                candidates.append(nw_cache_dir / f"_settled_nonwoven_cnf_s{sd}.json")
            if sd == 101:
                candidates.append(default_s101)
            for cand in candidates:
                if cand.is_file():
                    tmp = dst.parent / f".{dst.name}.tmp.{os.getpid()}"
                    shutil.copy2(cand, tmp)
                    os.replace(tmp, dst)
                    break
        if dst.is_file():
            nw, sha = _load_and_validate_nw_json(dst, sd)
            settled_map[sd] = nw
            sha_map[sd] = sha
            print(f"[NW-CACHE s{sd}] Loaded H={nw.get('settled_height_um')} um sha={sha[:16]}", flush=True)
        else:
            to_settle.append(sd)

    if to_settle:
        def _settle_one(sd: int) -> tuple[int, dict[str, Any], str]:
            print(f"[NW-SETTLE s{sd}] Running gravity_settle_nonwoven_cnf...", flush=True)
            nw = s6.gravity_settle_nonwoven_cnf(lmp_bin, seed=sd)
            dst = cache_root / f"_settled_nonwoven_cnf_s{sd}.json"
            _atomic_write_json(dst, nw)
            nw_loaded, sha = _load_and_validate_nw_json(dst, sd)
            return sd, nw_loaded, sha

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(len(to_settle), max(1, workers))) as ex:
            futs = [ex.submit(_settle_one, sd) for sd in to_settle]
            for fut in concurrent.futures.as_completed(futs):
                sd, nw, sha = fut.result()
                settled_map[sd] = nw
                sha_map[sd] = sha
                print(f"[NW-SETTLE s{sd}] Done H={nw.get('settled_height_um')} um sha={sha[:16]}", flush=True)

    return settled_map, sha_map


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
        nw0["bot_grip_ids"] = list(range(1, 25))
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
) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Inspect out_dir/arms/* and verify every arm fail-closed."""
    if quarantine_bad:
        staging_root = out_dir / ".staging"
        if staging_root.is_dir():
            for child in sorted(staging_root.iterdir(), key=lambda x: x.name):
                if child.is_dir():
                    _quarantine_dir(child, out_dir, child.name, "stale_staging")

    verified_by_id: dict[str, dict[str, Any]] = {}
    unverified_diags: dict[str, dict[str, Any]] = {}
    nw_cache_shas: dict[int, str] = {}
    nw_root = out_dir / "nw_cache"
    if nw_root.is_dir():
        for sd in (101, 202, 303):
            np_f = nw_root / f"_settled_nonwoven_cnf_s{sd}.json"
            if np_f.is_file():
                nw_cache_shas[sd] = _sha256_file(np_f)
    arms_root = out_dir / "arms"
    for sp in specs:
        cid = sp["case_id"]
        arm_dir = arms_root / cid
        if not arm_dir.is_dir():
            continue
        exp_nw = nw_cache_shas.get(int(sp["seed"])) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
        ok, reasons, rec, diag = verify_arm_bundle(arm_dir, sp, spec_sha_by_id[cid], expected_nw_sha256=exp_nw)
        if ok and rec is not None:
            verified_by_id[cid] = rec
        else:
            diag["reasons"] = reasons
            unverified_diags[cid] = diag
            if quarantine_bad:
                _quarantine_dir(arm_dir, out_dir, cid, f"corrupt_on_resume_{reasons[0] if reasons else 'bad'}")
    return verified_by_id, unverified_diags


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
            # 1) Optional LAMMPS qualification (default ON in production; --skip-lmp-qualify only for mocked tests)
            if args.skip_lmp_qualify:
                lmp_qual: dict[str, Any] = {
                    "qualified": False,
                    "skipped_by_flag": True,
                    "lammps_bin": args.lmp_bin,
                    "lammps_bin_sha256": None,
                    "lammps_version": "SKIPPED",
                }
            else:
                lmp_qual = qualify_lammps_binary(args.lmp_bin)
                print(
                    f"[LMP-QUAL PASS] {lmp_qual['lammps_version']} sha={lmp_qual['lammps_bin_sha256'][:16]}",
                    flush=True,
                )

            # 2) Verify & reuse existing arms; quarantine stale staging or corrupt/mismatched arms
            verified_by_id, _ = _scan_existing_arms(out_dir, specs, spec_sha_by_id, quarantine_bad=True)
            for cid in sorted(verified_by_id.keys()):
                print(f"[REUSE-VERIFIED] {cid}", flush=True)

            pending = [sp for sp in specs if sp["case_id"] not in verified_by_id]

            # 3) Prepare settled nonwoven VGCF caches for any pending 7C / 8B1_EXT arms
            needed_nw_seeds = sorted({int(sp["seed"]) for sp in pending if sp["track_id"] in (TRACK_7C, TRACK_8B1)})
            settled_by_seed: dict[int, dict[str, Any]] = {}
            nw_sha_by_seed: dict[int, str] = {}
            if needed_nw_seeds:
                settled_by_seed, nw_sha_by_seed = prepare_settled_nonwoven_caches(
                    needed_nw_seeds, args.lmp_bin, out_dir, args.nw_cache_dir, args.workers
                )

            # 4) Execute pending arms in parallel (longest-first ordering preserved by pending list!)
            time_limited_ids: list[str] = []
            error_map: dict[str, str] = {}
            if pending:
                max_w = max(1, min(int(args.workers), len(pending)))
                with concurrent.futures.ThreadPoolExecutor(max_workers=max_w) as ex:
                    fut_map = {}
                    for sp in pending:
                        cid = sp["case_id"]
                        sd = int(sp["seed"])
                        nw_obj = settled_by_seed.get(sd) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
                        nw_sha = nw_sha_by_seed.get(sd) if sp["track_id"] in (TRACK_7C, TRACK_8B1) else None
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

            # 5) Re-scan ALL arms on disk from scratch before publishing canonical summary!
            final_verified, final_unverified = _scan_existing_arms(out_dir, specs, spec_sha_by_id, quarantine_bad=False)
            evaluation = build_pack_evaluation(specs, final_verified, final_unverified, prior_cases_by_id=None)

            if len(final_verified) == len(specs) and not error_map and not time_limited_ids:
                status = "COMPLETE"
                rc_exit = 0
            elif time_limited_ids and not error_map:
                status = "PARTIAL_TIME_LIMIT"
                rc_exit = 2
            else:
                status = "FAILED_INCOMPLETE"
                rc_exit = 1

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
                "verified_arm_spec_sha256": {cid: final_verified[cid]["spec_sha256"] for cid in sorted(final_verified.keys())},
                "timestamp_utc": summary["timestamp_utc"],
            }
            _atomic_write_json(rec_path, receipt_top)
            print(
                f"[RUN_ALL {status}] verified={len(final_verified)}/{len(specs)} wall={summary['total_wall_s']}s -> {sum_path}",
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
    try:
        with OutDirLock(out_dir, "ANALYZE_ONLY"):
            # Load optional prior archives FIRST so any conflict fails closed with ZERO output written!
            prior_info: dict[str, Any] | None = None
            prior_cases: dict[str, dict[str, Any]] | None = None
            if args.prior_archive:
                prior_info = load_prior_archives([Path(p) for p in args.prior_archive])
                prior_cases = prior_info["cases_by_id"]

            verified_by_id, unverified_diags = _scan_existing_arms(
                out_dir, specs, spec_sha_by_id, quarantine_bad=False
            )
            evaluation = build_pack_evaluation(specs, verified_by_id, unverified_diags, prior_cases_by_id=prior_cases)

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


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="W_ad Follow-Up Pack (23 runs: 7C 12 + 6C 8 + 8B1_EXT 3).")
    ap.add_argument("--mode", choices=["check-only", "run-all", "analyze-only"], default="check-only")
    ap.add_argument("--out-dir", type=Path, default=Path("out_wad_followup_23run"))
    ap.add_argument("--lmp-bin", default=os.environ.get("LAMMPS_BIN", "lmp_serial"))
    ap.add_argument("--nw-cache-dir", type=Path, default=None, help="Optional dir with _settled_nonwoven_cnf_s*.json caches.")
    ap.add_argument("--workers", type=int, default=20)
    ap.add_argument("--limit-s", type=float, default=30600.0, help="Global wall-clock limit in seconds (default 8.5h).")
    ap.add_argument("--tracks", nargs="+", choices=list(ALL_TRACKS), default=None, help="Optional track subset (non-canonical).")
    ap.add_argument("--qualify-lmp", action="store_true", help="In check-only mode, run 0-step LAMMPS binary qualification.")
    ap.add_argument("--skip-lmp-qualify", action="store_true", help="Skip LAMMPS qualification in run-all (mocked unit tests only).")
    ap.add_argument("--confirm-design-go", action="store_true", help="Required guard for run-all after Codex DESIGN_GO.")
    ap.add_argument("--prior-archive", action="append", default=None, help="Optional prior archive/dir/json for analyze-only.")
    args = ap.parse_args(argv)

    if args.mode == "check-only":
        res = run_check_only(qualify_lmp=args.qualify_lmp, lmp_bin=args.lmp_bin)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.mode == "run-all":
        return run_all_mode(args)
    return analyze_only_mode(args)


if __name__ == "__main__":
    raise SystemExit(main())
