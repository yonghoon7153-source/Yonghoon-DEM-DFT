#!/usr/bin/env python3
"""Coating 2D MPM Stage 3B-0 r2 HOLD disposition, step 1 - C-0 diagnostic block driver (DEVELOPMENT_DATA_ONLY).

Plan: docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md (section 5-3 C-0 table, section 8 step counts,
section 10 step 1, section 11 checks 1-9; first-author decision 12-15 = Q1-Q7 as recommended).

What it does
  * Calls r2's arm function unchanged (scripts/coating_mpm_stage3b_r2.py run_stage3b_r2_cluster_arm) with
    custom_phases = the first two phases (PINCH + DWELL) of r2's own schedule at the arm's dt and the registered
    DWELL height snap y_b_end = 0.4400.  Locked 3A / 3B kernels, pilot and the r2 module are pinned (0 bytes changed).
  * Eight arms D0-D7 (D4 = 48c only if the dry-bench rule passes).  D0 replays r2 18c s202 dt36; when D0 is not
    bit-equal to the r2 receipt, diagnostic cells are never mixed with r2 cells.
  * A non-mutating observer around the blade projection records the per-step blade load (coarse PINCH / DWELL
    series, PINCH window positions) and the blade sub-projection positive work by phase, and cross-checks every
    reconstructed quantity against the locked core result bit for bit.
Labels on every output: DEVELOPMENT_DATA_ONLY, physics_result False, stage3_go False, three_dimensional_go False,
posthoc_amendment True, diagnostic_only True, verdict None - 'r2 결과를 본 뒤의 진단 (판정 아님)'.
The Q4 rule outcome (C-2 condition met or C-3 escalated to the first author) is information, not a gate.
"""
from __future__ import annotations

import os

for _thr_var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
):
    os.environ.setdefault(_thr_var, "1")

import argparse
import calendar
import concurrent.futures
import contextlib
import getpass
import hashlib
import inspect
import io
import json
import math
import platform
import re
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import time
from fractions import Fraction
from pathlib import Path
from typing import Any

import numpy as np

try:
    import resource as _resource
except ImportError:  # non-Unix hosts: peak RSS is then reported as unavailable
    _resource = None

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402

# ---------------------------------------------------------------------------
# 0. Identity, labels, constants
# ---------------------------------------------------------------------------

DIAG_ID = "COAT3B0-C0-DIAG-1215"
DIAG_REGISTRATION = "coating_stage3b0_c0_diag_20261215"
DIAG_STUDY_SCOPE = "STAGE3B0_C0_DIAG_PINCH_DWELL_GRID_X_NU"
STAGE_MARKER = DIAG_REGISTRATION
RECEIPT_SCHEMA = "coating_stage3b0_c0_diag_receipt_v1"
SUMMARY_SCHEMA = "coating_stage3b0_c0_diag_summary_v1"
DRY_BENCH_SCHEMA = "coating_stage3b0_c0_dry_bench_v1"
GEOM_SCHEMA = "coating_stage3b0_c0_geom_report_v1"
PLAN_REF = "docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md"
DRIVER_REL = "scripts/coating_mpm_stage3b0_c0_diag.py"
ARM_PREFIX = "C0D_"
RECEIPT_NAME = "diag_receipt.json"
SUMMARY_NAME = "c0_diag_summary.json"
DRY_BENCH_NAME = "c0d_dry_bench.json"
ARM_SET_WITH_D4 = "with_d4"
ARM_SET_WITHOUT_D4 = "without_d4"
ARM_SETS = (ARM_SET_WITH_D4, ARM_SET_WITHOUT_D4)

POSTHOC_NOTE = (
    "r2 (3B0_R2_HOLD) 결과를 본 뒤의 진단 (판정 아님) · 개발 자료 · "
    "r2 칸과 섞는 것은 D0 재생이 r2 와 비트 같을 때만"
)
SMOKE_NOTE = "연기 시험 · 판정 무관 (짧은 실행 · 진단 칸 아님 · r2 칸과 섞지 않음)"
CORE_RAW_NOTE = (
    "잠긴 코어 결과 그대로 · RELEASE · HOLD_FREE 는 이 진단에서 돌지 않음 "
    "(그 칸의 0 · None · UNOBSERVED = 미관측이지 결과 아님)"
)

LABELS: dict[str, Any] = {
    "label": cm.LABEL,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "posthoc_amendment": True,
    "diagnostic_only": True,
    "verdict": None,
    "posthoc_note": POSTHOC_NOTE,
    "design_decision_note": cm.DESIGN_DECISION_NOTE,
    "plan_ref": PLAN_REF,
}

BOUNDARY_EPS = r2.BOUNDARY_EPS          # 1e-12, same tolerance r2 used for its 5 % time pairs
Q4_THRESHOLD = 0.05
DEFAULT_LIMIT_S = 128700.0              # 35.75 h: stop inside the 36 h job so the receipt and summary are written
CORE_FUNC_NAME = "_run_multifield_7disk_core"
CORE_BLADE_LINE = 1364                  # locked core line that calls the blade projection (r2 observer uses it too)

# Fixed coarse-series bins (physical time from the phase start; step-midpoint assignment).
PINCH_BIN_W = 0.04
DWELL_BIN_W = 0.005

QUANTITIES = ("P_bar_W", "P_dwell", "I_pinch", "P_bar_W_half", "P_bar_W_double")
CONSISTENCY_KEYS = (
    "dt_matches_phase",
    "blade_velocity_matches_phase",
    "calls_match_steps_done",
    "blade_steps_match_r2_diag",
    "P_bar_W_bit_equal",
    "P_bar_W_half_bit_equal",
    "P_bar_W_double_bit_equal",
    "P_dwell_bit_equal",
    "I_pinch_bit_equal",
    "sum_pos_blade_bit_equal",
)

# Frozen runtime files this driver depends on (sha256 = r2 runner pins).  Tests are not part of the runtime set.
FROZEN_PINS: dict[str, str] = {
    "scripts/coating_mpm_stage3a.py": "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2",
    "scripts/coating_mpm_stage3b.py": "b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31",
    "scripts/coating_mpm_stage3b_r2.py": "ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33",
    "scripts/coating_mpm_impact_pilot.py": "793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8",
    "scripts/coating_mpm_cluster_pilot.py": "b11b4d57306b8f59a35e4e2dbe990f0389c38f03d2a308d349845af87bd38a09",
    "scripts/coating_mpm_cluster_stage2b.py": "55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591",
    "scripts/coating_mpm_cluster_stage2c.py": "d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742",
    "scripts/suyoung_u6_first_dev.py": "5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5",
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "scripts/suyoung_u6b_dev.py": "50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762",
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py": "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py": "4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py": "95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297",
    "docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py": "8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08",
}

# Plan section 5-3 (C-0) arm table.  dt = factor * dt_CFL(dt_base_cells); nu = dt / dt_CFL(cells).
ARMS: tuple[dict[str, Any], ...] = (
    {"tag": "D0", "arm_id": "C0D_D0_C18_DT36_S202", "role": "r2_replay_18c_nu1_2", "cells": 18, "seed": 202, "dt_base_cells": 36, "dt_factor": (1, 1)},
    {"tag": "D1", "arm_id": "C0D_D1_C18_DT36H_S202", "role": "s202_nu1_4", "cells": 18, "seed": 202, "dt_base_cells": 36, "dt_factor": (1, 2)},
    {"tag": "D2", "arm_id": "C0D_D2_C24_DT24Q_S202", "role": "s202_nu1_4", "cells": 24, "seed": 202, "dt_base_cells": 24, "dt_factor": (1, 4)},
    {"tag": "D3", "arm_id": "C0D_D3_C36_DT36Q_S202", "role": "s202_nu1_4", "cells": 36, "seed": 202, "dt_base_cells": 36, "dt_factor": (1, 4)},
    {"tag": "D4", "arm_id": "C0D_D4_C48_DT48H_S202", "role": "s202_48c_nu1_2_dry_bench_gated", "cells": 48, "seed": 202, "dt_base_cells": 48, "dt_factor": (1, 2)},
    {"tag": "D5", "arm_id": "C0D_D5_C18_DT36_S101", "role": "s101_nu1_2", "cells": 18, "seed": 101, "dt_base_cells": 36, "dt_factor": (1, 1)},
    {"tag": "D6", "arm_id": "C0D_D6_C24_DT24H_S101", "role": "s101_nu1_2", "cells": 24, "seed": 101, "dt_base_cells": 24, "dt_factor": (1, 2)},
    {"tag": "D7", "arm_id": "C0D_D7_C36_DT36H_S101", "role": "s101_nu1_2", "cells": 36, "seed": 101, "dt_base_cells": 36, "dt_factor": (1, 2)},
)
# Plan section 8 (PINCH + DWELL only).  arm_specs() refuses any mismatch.
PLAN_STEP_TABLE: dict[str, int] = {
    "D0": 30820, "D1": 61640, "D2": 82186, "D3": 123278, "D4": 82186, "D5": 30820, "D6": 41093, "D7": 61640,
}
PLAN_NU: dict[str, Fraction] = {
    "D0": Fraction(1, 2), "D1": Fraction(1, 4), "D2": Fraction(1, 4), "D3": Fraction(1, 4),
    "D4": Fraction(1, 2), "D5": Fraction(1, 2), "D6": Fraction(1, 2), "D7": Fraction(1, 2),
}

# r2 reference cells (docs/data/coating_stage3b0_r2_20261214/return_406840/<arm>/arm_receipt.json, exact floats).
R2_RETURN_REL = "docs/data/coating_stage3b0_r2_20261214/return_406840"
R2_REF: dict[str, dict[str, Any]] = {
    "S3B0R2_C18_MU50_DT36_S202": {
        "cells": 18, "seed": 202, "dt_eff": 0.0002995156021972744, "nu_exact": "1/2",
        "P_bar_W": 0.5394280182738233, "P_bar_W_half": 0.6006877661574205, "P_bar_W_double": 0.45983957764779193,
        "P_dwell": 0.4946359482578486, "I_pinch": 0.7984770207551057, "pinched_disk_ids_dwell_end": [1, 3, 6],
        "ms_per_step": 58.63224664635629, "ke_over_e_tot_release_start": 0.41592993564871694,
    },
    "S3B0R2_C24_MU50_DT24H_S202": {
        "cells": 24, "seed": 202, "dt_eff": 0.0002246367016479558, "nu_exact": "1/2",
        "P_bar_W": 0.5494049977639727, "P_bar_W_half": 0.5934213078355604, "P_bar_W_double": 0.4615587659820078,
        "P_dwell": 0.4954745271324448, "I_pinch": 0.8465250323852367, "pinched_disk_ids_dwell_end": [3, 6],
        "ms_per_step": 201.9355389298949, "ke_over_e_tot_release_start": 0.5032222558380592,
    },
    "S3B0R2_C24_MU50_DT24_S202": {
        "cells": 24, "seed": 202, "dt_eff": 0.0004492734032959116, "nu_exact": "1",
        "P_bar_W": 0.5326424168877422, "P_bar_W_half": 0.588404273068044, "P_bar_W_double": 0.45311138977831794,
        "P_dwell": 0.47769197770847915, "I_pinch": 0.7622980771524965, "pinched_disk_ids_dwell_end": [3, 5, 6],
        "ms_per_step": 201.40747227538756, "ke_over_e_tot_release_start": 0.49858368399305175,
    },
    "S3B0R2_C24_MU50_DT36_S202": {
        "cells": 24, "seed": 202, "dt_eff": 0.0002995156021972744, "nu_exact": "2/3",
        "P_bar_W": 0.5190849797615203, "P_bar_W_half": 0.5626377508101285, "P_bar_W_double": 0.44364035945713404,
        "P_dwell": 0.48848087594506606, "I_pinch": 0.8089827581174849, "pinched_disk_ids_dwell_end": [3, 6],
        "ms_per_step": 202.31607337745788, "ke_over_e_tot_release_start": 0.5111461173963904,
    },
    "S3B0R2_C36_MU50_DT36H_S202": {
        "cells": 36, "seed": 202, "dt_eff": 0.0001497578010986372, "nu_exact": "1/2",
        "P_bar_W": 0.4900950242573405, "P_bar_W_half": 0.524961309224286, "P_bar_W_double": 0.40851286929065933,
        "P_dwell": 0.49188564679795876, "I_pinch": 0.6297041298786084, "pinched_disk_ids_dwell_end": [3, 6],
        "ms_per_step": 256.6613130717593, "ke_over_e_tot_release_start": 0.4994289418018375,
    },
    "S3B0R2_C36_MU50_DT36_S101": {
        "cells": 36, "seed": 101, "dt_eff": 0.0002995156021972744, "nu_exact": "1",
        "P_bar_W": 0.39283117841499515, "P_bar_W_half": 0.4109804036986763, "P_bar_W_double": 0.30216577370662906,
        "P_dwell": 0.29314441720255785, "I_pinch": 0.5464286273278465, "pinched_disk_ids_dwell_end": [3, 5, 6],
        "ms_per_step": 326.86859643334566, "ke_over_e_tot_release_start": 0.5400123276871249,
    },
    "S3B0R2_C36_MU50_DT36_S202": {
        "cells": 36, "seed": 202, "dt_eff": 0.0002995156021972744, "nu_exact": "1",
        "P_bar_W": 0.47021530484464547, "P_bar_W_half": 0.5055782859134725, "P_bar_W_double": 0.37880754078044826,
        "P_dwell": 0.466284669745449, "I_pinch": 0.5322316615512014, "pinched_disk_ids_dwell_end": [3, 6],
        "ms_per_step": 358.7343918286321, "ke_over_e_tot_release_start": 0.5167069792928256,
    },
}
for _ref in R2_REF.values():
    _ref["dt_hex"] = float(_ref["dt_eff"]).hex()
R2_RECEIPT_SHA256: dict[str, str] = {
    "S3B0R2_C18_MU50_DT36_S202": "38110df30b23fc8dceda6510b2141491d77e9fabb364f403b8f1c65ae6e4fad6",
    "S3B0R2_C24_MU50_DT24H_S202": "b9a1d4b233981f2a248799f838a9e76bb32e132535c177791f4c9754a7b8a969",
    "S3B0R2_C24_MU50_DT24_S202": "e7609678c1a94c395d7ec158af608b79e2d8be93f285c4ee47ba4b8d05889993",
    "S3B0R2_C24_MU50_DT36_S202": "34bdb768aa14a8b41fbd0827eea9a45e99b7dd18943ca3a4f105e7fc7e74c8e3",
    "S3B0R2_C36_MU50_DT36H_S202": "fffdd0ad139c762dbd53df94c43cbbc3194ad072bbfdaabfe62b4445bb76a699",
    "S3B0R2_C36_MU50_DT36_S101": "54951270daa448ad70ea59e0e7b541a550e1f005cd96b57579afd40e816cdae4",
    "S3B0R2_C36_MU50_DT36_S202": "a7c72ec66fc8b443e199225d3752ceab1e9bd2f2f19c3a4299e6115d042d84d3",
}
R2_ENV = {"python_version": "3.10.20", "numpy_version": "1.26.4"}

# D0 replays r2 S3B0R2_C18_MU50_DT36_S202: these must be bit-equal (task + plan section 10 step 1).
D0_R2_ARM = "S3B0R2_C18_MU50_DT36_S202"
D0_EXPECTED_PRIMARY: dict[str, float] = {"P_bar_W": 0.5394280182738233, "P_dwell": 0.4946359482578486}
D0_EXPECTED_SECONDARY: dict[str, Any] = {
    "I_pinch": 0.7984770207551057,
    "P_bar_W_half": 0.6006877661574205,
    "P_bar_W_double": 0.45983957764779193,
    "pinched_disk_ids_dwell_end": [1, 3, 6],
    "L_c_jn_corrected_total": 0.09628471793777268,
    "theta_react_dwell_end_deg_eps": 39.37780688264608,
    "blade_PINCH": {"steps": 27481, "n_jbn_positive": 24036, "max_jbn": 2.692296566297534e-06},
    "blade_DWELL": {"steps": 3339, "n_jbn_positive": 3339, "max_jbn": 1.1504717765890682e-06},
    "dwell_second_half": {"steps": 1670, "jbn_sum": 0.0017812227139420102},
}

# Dry-bench rule (fixed before any measurement; README section 4).
ANCHOR_36C_MS_PER_STEP = R2_REF["S3B0R2_C36_MU50_DT36_S202"]["ms_per_step"]   # slowest r2 36c arm, 7 workers
ANCHOR_MS_BY_CELLS: dict[int, float] = {
    18: R2_REF["S3B0R2_C18_MU50_DT36_S202"]["ms_per_step"],
    24: R2_REF["S3B0R2_C24_MU50_DT36_S202"]["ms_per_step"],
    36: ANCHOR_36C_MS_PER_STEP,
}
DRY_BENCH_SAFETY = 1.5
ARM_BUDGET_H = 36.0
MEM_FRACTION = 0.8
DRY_BENCH_STEPS_DEFAULT = 200
DRY_BENCH_RULE = (
    "probe = 같은 프로세스 계열에서 36c · 48c 를 각각 새 프로세스로, s202 · ν=1/2 dt · 날을 클러스터 꼭대기에서 시작해 N 걸음 "
    "(접촉 활성 · 관측기 포함). ratio = ms48(큰 쪽) / ms36(작은 쪽). 48c 걸음당 예측 = ratio × r2 36c 실측 최대 "
    "(S3B0R2_C36_MU50_DT36_S202 · 7 워커). D4 예측 시간 = 그 값 × 82,186 걸음. "
    "D4 포함 ⇔ 예측 시간 × 1.5 ≤ 36 h 그리고 (rss48 + (워커−1) × rss36) ≤ 0.8 × 잡 메모리. "
    "probe 가 하나라도 비정상 (상태 · 걸음 수 · 시간 일관 · 접촉 · RSS) 이면 FAIL (발사 거부). "
    "D4 를 뺀 팔도 r2 격자별 실측 최대 × 걸음 × 1.5 ≤ 36 h 이어야 한다 (아니면 FAIL)."
)

NEUTRAL_MTIME = calendar.timegm((2026, 12, 15, 0, 0, 0))

# Hygiene patterns (generic only; real names live outside the repository - SELF-232).
_IPV4_RE = re.compile(r"(?<![0-9.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])")
_HOME_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9_]")
_WIN_HOME_RE = re.compile(r"[A-Za-z]:\\+Users\\+")
_EMAIL_RE = re.compile(r"[A-Za-z0-9._+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


# ---------------------------------------------------------------------------
# 1. Small helpers
# ---------------------------------------------------------------------------

def _finite(v: Any) -> float | None:
    return s3b._safe_finite_float(v)


def _bit_eq(a: Any, b: Any) -> bool:
    if a is None and b is None:
        return True
    fa, fb = _finite(a), _finite(b)
    if fa is None or fb is None:
        return False
    return fa.hex() == fb.hex()


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _atomic_write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _load_json_strict(path: Path) -> Any:
    return r2._load_json_strict(Path(path))


def _json_norm(obj: Any) -> Any:
    return json.loads(json.dumps(s3b._sanitize_json(obj), ensure_ascii=False, allow_nan=False))


def verify_frozen_pins(base: Path = REPO) -> tuple[bool, list[str]]:
    errs: list[str] = []
    for rel, want in sorted(FROZEN_PINS.items()):
        p = Path(base) / rel
        if not p.is_file():
            errs.append(f"missing:{rel}")
            continue
        try:
            got = _sha256_file(p)
        except OSError as exc:
            errs.append(f"read_error:{rel}:{type(exc).__name__}")
            continue
        if got != want:
            errs.append(f"sha256_mismatch:{rel}")
    return (not errs), errs


def code_sha256_record(base: Path = REPO) -> dict[str, Any]:
    files: dict[str, str | None] = {}
    for rel in sorted([*FROZEN_PINS, DRIVER_REL]):
        p = Path(base) / rel
        files[rel] = _sha256_file(p) if p.is_file() else None
    ok = all(files.get(rel) == want for rel, want in FROZEN_PINS.items())
    return {"files": files, "frozen_pins_ok": bool(ok)}


def env_record() -> dict[str, Any]:
    blas: dict[str, Any] | None
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            cfg = np.show_config(mode="dicts")
        bd = cfg.get("Build Dependencies", {}) if isinstance(cfg, dict) else {}
        blas = {}
        for key in ("blas", "lapack"):
            ent = bd.get(key) if isinstance(bd, dict) else None
            if isinstance(ent, dict):
                ver = str(ent.get("version", ""))
                # version kept as a list of parts: a dotted four-part version would look like an address to the scan
                blas[key] = {"name": str(ent.get("name", "")), "version_parts": [p for p in re.split(r"[.+-]", ver) if p]}
    except Exception:  # noqa: BLE001 - informational only
        blas = None
    py_v = platform.python_version()
    np_v = str(np.__version__)
    return {
        "python_version": py_v,
        "python_implementation": platform.python_implementation(),
        "numpy_version": np_v,
        "machine": platform.machine(),
        "system": platform.system(),
        "os_cpu_count": os.cpu_count(),
        "thread_env": {k: os.environ.get(k) for k in cm.THREAD_ENV_KEYS},
        "blas_lapack": blas,
        "r2_reference_env": dict(R2_ENV),
        "same_python_numpy_as_r2": bool(py_v == R2_ENV["python_version"] and np_v == R2_ENV["numpy_version"]),
    }


# ---------------------------------------------------------------------------
# 2. Arm specs, phases, nu
# ---------------------------------------------------------------------------

def diag_phases(dt: float) -> list[tuple[str, int, float, float, float]]:
    """PINCH + DWELL of r2's own schedule at this dt (identical tuples; RELEASE / HOLD_FREE dropped)."""
    full = r2.build_stage3b_r2_phases(float(dt))
    ph = list(full[:2])
    if [p[0] for p in ph] != ["PINCH", "DWELL"]:
        raise RuntimeError(f"unexpected r2 phase order: {[p[0] for p in full]}")
    return ph


def nu_of(cells: int, dt: float) -> float:
    return float(dt) / cm.dt_cfl(int(cells))


def _arm_dt(a: dict[str, Any]) -> float:
    num, den = a["dt_factor"]
    if den <= 0 or (den & (den - 1)) != 0:
        raise ValueError(f"dt factor denominator must be a power of two (exact scaling): {a['dt_factor']}")
    return (float(num) / float(den)) * cm.dt_cfl(int(a["dt_base_cells"]))


def arm_specs(arm_set: str, *, limit_s: float = DEFAULT_LIMIT_S) -> list[dict[str, Any]]:
    if arm_set not in ARM_SETS:
        raise ValueError(f"arm_set must be one of {ARM_SETS}, got {arm_set!r}")
    out: list[dict[str, Any]] = []
    for a in ARMS:
        if a["tag"] == "D4" and arm_set == ARM_SET_WITHOUT_D4:
            continue
        cells = int(a["cells"])
        dt = _arm_dt(a)
        phases = diag_phases(dt)
        planned = int(sum(int(p[1]) for p in phases))
        if planned != PLAN_STEP_TABLE[a["tag"]]:
            raise RuntimeError(f"{a['tag']}: planned steps {planned} != plan table {PLAN_STEP_TABLE[a['tag']]}")
        num, den = a["dt_factor"]
        nu_ex = Fraction(num, den) * Fraction(cm.grid_of(cells), cm.grid_of(int(a["dt_base_cells"])))
        if nu_ex != PLAN_NU[a["tag"]]:
            raise RuntimeError(f"{a['tag']}: nu {nu_ex} != plan {PLAN_NU[a['tag']]}")
        out.append({
            "tag": a["tag"],
            "arm_id": a["arm_id"],
            "role": a["role"],
            "cells": cells,
            "grid": cm.grid_of(cells),
            "seed": int(a["seed"]),
            "dt_base_cells": int(a["dt_base_cells"]),
            "dt_factor": f"{num}/{den}",
            "dt": dt,
            "dt_hex": dt.hex(),
            "dt_cfl_cells": cm.dt_cfl(cells),
            "nu": nu_of(cells, dt),
            "nu_exact": str(nu_ex),
            "phases": phases,
            "planned_steps": planned,
            "expected_steps": PLAN_STEP_TABLE[a["tag"]],
            "mu": 0.5,
            "w_ad": 0.0,
            "sigma_c": cm.SIGMA_C_DEFAULT,
            "contact_mode": "legacy_node",
            "y_blade0": r2.Y_BLADE0_R2,
            "y_b_end_snap": r2.Y_B_END_R2,
            "limit_s": float(limit_s),
        })
    return out


def _arm_order_cost(sp: dict[str, Any]) -> int:
    return int(sp["planned_steps"]) * int(sp["cells"]) * int(sp["cells"])


def _receipt_arm_block(spec: dict[str, Any]) -> dict[str, Any]:
    keys = ("tag", "arm_id", "role", "cells", "grid", "seed", "dt_base_cells", "dt_factor", "dt", "dt_hex",
            "dt_cfl_cells", "nu", "nu_exact", "planned_steps", "mu", "w_ad", "contact_mode", "y_blade0",
            "y_b_end_snap", "limit_s")
    blk = {k: spec.get(k) for k in keys}
    blk["phases"] = [[str(p[0]), int(p[1]), float(p[2]), float(p[3]), float(p[4])] for p in spec["phases"]]
    return blk


# ---------------------------------------------------------------------------
# 3. Non-mutating blade observer
# ---------------------------------------------------------------------------

class DiagObserver:
    """Wraps the blade projection the locked core calls once per step; reads only, never changes state."""

    def __init__(self, phases: list[Any], sigma_y: float) -> None:
        self.phases = [(str(p[0]), int(p[1]), float(p[2]), float(p[3]), float(p[4])) for p in phases]
        self.norm = float(sigma_y) * cm.D_SE * 3.0   # same expression order as the locked core
        self.calls = 0
        self.internal_errors = 0
        self.unmapped_calls = 0
        self.dt_ok = True
        self.v_ok = True
        self.per_phase: dict[str, dict[str, Any]] = {}
        self.pinch_dts: list[float] = []
        self.pinch_ps: list[float] = []
        self.dwell_ps: list[float] = []
        self.sum_pos_blade = 0.0
        self.ke_ratio: float | None = None
        self.ke_status = "NOT_REACHED"

    def _locate(self, k: int) -> tuple[int | None, int | None]:
        start = 0
        for idx, (_name, n, _dt, _vx, _vy) in enumerate(self.phases):
            if k <= start + n:
                return idx, k - start
            start += n
        return None, None

    def wrap(self, real: Any) -> Any:
        obs = self

        def _c0d_blade_observer(xy: Any, mass: Any, gv: Any, y_b: Any, vxb: Any, vyb: Any, dt_ph: Any, g_in: Any,
                                *args: Any, **kwargs: Any) -> Any:
            try:
                k_ga = cm.grid_ke(mass, gv)
            except Exception:  # noqa: BLE001 - observer must never break the core
                k_ga = None
            ret = real(xy, mass, gv, y_b, vxb, vyb, dt_ph, g_in, *args, **kwargs)
            try:
                k_gb = cm.grid_ke(mass, gv) if k_ga is not None else None
                obs._on_step(ret, k_ga, k_gb, mass, vxb, vyb, dt_ph)
            except Exception:  # noqa: BLE001
                obs.internal_errors += 1
            return ret

        return _c0d_blade_observer

    def _stats(self, name: str) -> dict[str, Any]:
        st = self.per_phase.get(name)
        if st is None:
            st = {
                "calls": 0, "n_jbn_positive": 0, "max_jbn": 0.0,
                "n_w_blade_positive": 0, "sum_w_blade_positive": 0.0, "max_w_blade_positive": 0.0,
                "max_at_call": None, "max_at_phase_step": None, "k_ga_at_max": None, "w_b_at_max": None,
                "n_mass_nodes_at_max": None,
            }
            self.per_phase[name] = st
        return st

    def _on_step(self, ret: Any, k_ga: Any, k_gb: Any, mass: Any, vxb: Any, vyb: Any, dt_ph: Any) -> None:
        self.calls += 1
        idx, s_ph = self._locate(self.calls)
        if idx is None or s_ph is None:
            self.unmapped_calls += 1
            return
        name, n_ph, dt_k, vx_k, vy_k = self.phases[idx]
        if float(dt_ph) != dt_k:
            self.dt_ok = False
        if float(vxb) != vx_k or float(vyb) != vy_k:
            self.v_ok = False
        j_bn = float(ret[0])
        j_bt = float(ret[1])
        st = self._stats(name)
        st["calls"] += 1
        if j_bn > 0.0:
            st["n_jbn_positive"] += 1
        if j_bn > st["max_jbn"]:
            st["max_jbn"] = j_bn
        if k_ga is None or k_gb is None:
            self.internal_errors += 1
        else:
            w_b = cm.blade_work_step(j_bn, j_bt, vxb, vyb)
            w_blade = (k_gb - k_ga) - w_b
            self.sum_pos_blade += max(w_blade, 0.0)
            if w_blade > 0.0:
                st["n_w_blade_positive"] += 1
                st["sum_w_blade_positive"] += w_blade
                if w_blade > st["max_w_blade_positive"]:
                    st["max_w_blade_positive"] = w_blade
                    st["max_at_call"] = self.calls
                    st["max_at_phase_step"] = s_ph
                    st["k_ga_at_max"] = float(k_ga)
                    st["w_b_at_max"] = float(w_b)
                    st["n_mass_nodes_at_max"] = int(np.count_nonzero(np.asarray(mass) > 0.0))
        p_bn = (j_bn / dt_ph) / self.norm
        if name == "PINCH":
            self.pinch_dts.append(dt_ph)
            self.pinch_ps.append(p_bn)
        elif name == "DWELL":
            self.dwell_ps.append(p_bn)
            if s_ph == n_ph:
                self._read_ke_from_core_frame()

    def _read_ke_from_core_frame(self) -> None:
        frame = inspect.currentframe()
        cur = frame
        core = None
        try:
            for _ in range(10):
                if cur is None:
                    break
                if cur.f_code.co_name == CORE_FUNC_NAME:
                    core = cur
                    break
                cur = cur.f_back
            if core is None:
                self.ke_status = "CORE_FRAME_NOT_FOUND"
                return
            if core.f_lineno != CORE_BLADE_LINE:
                self.ke_status = "CORE_FRAME_LINE_MISMATCH"
                return
            loc = core.f_locals
            kp = float(loc["kp_cur"])
            el = float(loc["el_cur"])
            den = kp + el
            self.ke_ratio = (kp / den) if den > 0.0 else None
            self.ke_status = "OK"
        except Exception as exc:  # noqa: BLE001
            self.ke_status = f"READ_ERROR:{type(exc).__name__}"
        finally:
            del frame, cur, core

    def _phase_n(self, name: str) -> tuple[int | None, float | None]:
        for pname, n, dt_k, _vx, _vy in self.phases:
            if pname == name:
                return n, dt_k
        return None, None

    def _blade_diag_match(self, bd: Any) -> bool:
        if not isinstance(bd, dict):
            return False
        for name, st in self.per_phase.items():
            ent = bd.get(name)
            if not isinstance(ent, dict):
                return False
            if s3b._safe_exact_int(ent.get("steps")) != st["calls"]:
                return False
            if s3b._safe_exact_int(ent.get("n_jbn_positive")) != st["n_jbn_positive"]:
                return False
            if not _bit_eq(ent.get("max_jbn"), st["max_jbn"]):
                return False
        for name, ent in bd.items():
            if name in self.per_phase or not isinstance(ent, dict):
                continue
            if s3b._safe_exact_int(ent.get("steps")) not in (0, None):
                return False
        return True

    @staticmethod
    def _bin_series(ps: list[float], dt_k: float, n_ph: int, bin_w: float) -> dict[str, Any]:
        t_phase = float(n_ph) * float(dt_k)
        n_bins = max(1, int(math.ceil(t_phase / bin_w - 1e-9)))
        cnt = [0] * n_bins
        tot = [0.0] * n_bins
        mn: list[float | None] = [None] * n_bins
        mx: list[float | None] = [None] * n_bins
        for i, p in enumerate(ps):
            b = min(int(((i + 0.5) * dt_k) // bin_w), n_bins - 1)
            cnt[b] += 1
            tot[b] += p
            mn[b] = p if mn[b] is None or p < mn[b] else mn[b]
            mx[b] = p if mx[b] is None or p > mx[b] else mx[b]
        return {
            "bin_width": bin_w,
            "n_bins": n_bins,
            "t_phase": t_phase,
            "assign": "step_midpoint",
            "n": cnt,
            "mean": [(tot[b] / cnt[b]) if cnt[b] else None for b in range(n_bins)],
            "min": mn,
            "max": mx,
        }

    @staticmethod
    def _win(w: dict[str, Any]) -> dict[str, Any]:
        return {
            "duration": w.get("window_duration"),
            "full_coverage": w.get("window_full_coverage"),
            "max_mean": w.get("max_p_blade_window_mean_over_sy"),
            "start_time": w.get("max_window_start_time"),
            "end_time": w.get("max_window_end_time"),
        }

    def report(self, core: Any) -> dict[str, Any]:
        core = core if isinstance(core, dict) else {}
        steps_done = s3b._safe_exact_int(core.get("steps_done"))
        if self.pinch_ps:
            w_full = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, s3b.W_C309)
            w_half = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, 0.5 * s3b.W_C309)
            w_dbl = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, 2.0 * s3b.W_C309)
            i_pinch = float(np.sum(np.asarray(self.pinch_ps) * np.asarray(self.pinch_dts)))
        else:
            w_full, w_half, w_dbl, i_pinch = {}, {}, {}, 0.0
        n_dw, dt_dw = self._phase_n("DWELL")
        if n_dw is not None:
            sub = self.dwell_ps[n_dw // 2:]
            p_dwell = float(np.mean(sub)) if sub else None
        else:
            sub, p_dwell = [], None
        ledger = core.get("ledger_summary") if isinstance(core.get("ledger_summary"), dict) else {}
        consistency = {
            "dt_matches_phase": bool(self.dt_ok),
            "blade_velocity_matches_phase": bool(self.v_ok),
            "calls_match_steps_done": bool(steps_done is not None and self.calls == steps_done and self.unmapped_calls == 0),
            "blade_steps_match_r2_diag": bool(self._blade_diag_match(core.get("blade_projection_diag"))),
            "P_bar_W_bit_equal": _bit_eq(w_full.get("max_p_blade_window_mean_over_sy"), core.get("P_bar_W")),
            "P_bar_W_half_bit_equal": _bit_eq(w_half.get("max_p_blade_window_mean_over_sy"), core.get("P_bar_W_half")),
            "P_bar_W_double_bit_equal": _bit_eq(w_dbl.get("max_p_blade_window_mean_over_sy"), core.get("P_bar_W_double")),
            "P_dwell_bit_equal": _bit_eq(p_dwell, core.get("P_dwell")),
            "I_pinch_bit_equal": _bit_eq(i_pinch, core.get("I_pinch")),
            "sum_pos_blade_bit_equal": _bit_eq(self.sum_pos_blade, ledger.get("sum_pos_blade")),
        }
        n_pi, dt_pi = self._phase_n("PINCH")
        return {
            "calls": self.calls,
            "calls_by_phase": {name: st["calls"] for name, st in self.per_phase.items()},
            "internal_errors": self.internal_errors,
            "unmapped_calls": self.unmapped_calls,
            "consistency": consistency,
            "pinch_window": {"W": self._win(w_full), "W_half": self._win(w_half), "W_double": self._win(w_dbl)},
            "pinch_series": self._bin_series(self.pinch_ps, dt_pi, n_pi, PINCH_BIN_W) if n_pi is not None else {},
            "dwell_series": self._bin_series(self.dwell_ps, dt_dw, n_dw, DWELL_BIN_W) if n_dw is not None else {},
            "dwell_second_half_window": (
                {"steps": len(sub), "start_time": float(n_dw // 2) * float(dt_dw)} if n_dw is not None else {}
            ),
            "blade_positive_work_by_phase": {name: dict(st) for name, st in self.per_phase.items()},
            "sum_pos_blade_observed": self.sum_pos_blade,
            "ke_over_e_tot_dwell_last_step_start": self.ke_ratio,
            "ke_status": self.ke_status,
            "notes": {
                "series": "p = (j_bn/dt)/(3 σ_y D_SE) 걸음별 · 물리 시간 칸 (단계 시작 기준 · 걸음 가운데 시각으로 칸 배정) · 관문 아님",
                "blade_positive_work": "w_blade = (KE_after − KE_before) − W_b (잠긴 코어와 같은 식) 의 양수분 · 날 투영만 · 관문 밖",
                "ke": "DWELL 마지막 걸음 시작 (= 그 앞 걸음 끝) 의 입자 KE/(KE+U_el) · r2 의 RELEASE 시작 값보다 한 걸음 앞 · 참고",
            },
        }


# ---------------------------------------------------------------------------
# 4. Running one arm
# ---------------------------------------------------------------------------

_REGISTERED = "registered"


def run_diag_arm(
    engine: Any,
    spec: dict[str, Any],
    *,
    phases_override: list[Any] | None = None,
    y_b_end_snap: Any = _REGISTERED,
    y_blade0_override: float | None = None,
    smoke: bool = False,
) -> dict[str, Any]:
    ok, errs = verify_frozen_pins(REPO)
    if not ok:
        raise RuntimeError(f"TECH_HOLD frozen pins: {errs}")
    phases = [tuple(p) for p in (phases_override if phases_override is not None else diag_phases(spec["dt"]))]
    snap = r2.Y_B_END_R2 if (isinstance(y_b_end_snap, str) and y_b_end_snap == _REGISTERED) else y_b_end_snap
    sigma_y = 0.04 * engine.solver.model.E   # same expression as the locked core
    obs = DiagObserver(phases, sigma_y)
    r2spec = {
        "arm_id": spec["arm_id"],
        "cells": int(spec["cells"]),
        "seed": int(spec["seed"]),
        "mu": 0.5,
        "w_ad": 0.0,
        "w_star": 0.0,
        "sigma_c": cm.SIGMA_C_DEFAULT,
        "contact_mode": "legacy_node",
        "dt_nominal": float(spec["dt"]),
        "limit_s": float(spec.get("limit_s", DEFAULT_LIMIT_S)),
        "registration": DIAG_REGISTRATION,
        "study_scope": DIAG_STUDY_SCOPE,
    }
    kwargs: dict[str, Any] = {"custom_phases": phases, "y_b_end_snap_override": snap}
    if y_blade0_override is not None:
        kwargs["y_blade0_override"] = float(y_blade0_override)
    real = s3b.pilot.project_top_blade_unilateral
    s3b.pilot.project_top_blade_unilateral = obs.wrap(real)
    try:
        core = r2.run_stage3b_r2_cluster_arm(engine, r2spec, **kwargs)
    finally:
        s3b.pilot.project_top_blade_unilateral = real
    rep = obs.report(core)
    spec_r = dict(spec)
    spec_r["phases"] = phases
    spec_r["y_b_end_snap"] = snap
    if y_blade0_override is not None:
        spec_r["y_blade0"] = float(y_blade0_override)
    return build_receipt(spec_r, core, rep, env=env_record(), code_sha256=code_sha256_record(), smoke=smoke)


def run_smoke(
    engine: Any,
    *,
    cells: int,
    seed: int,
    phases: list[Any],
    y_blade0: float,
    y_b_end_snap: float | None,
    limit_s: float = 3600.0,
) -> dict[str, Any]:
    """Short labelled smoke run (never a diagnostic cell)."""
    dt = float(phases[0][2])
    spec = {
        "tag": "SMOKE",
        "arm_id": f"SMOKE_C{int(cells)}_S{int(seed)}",
        "role": "smoke_test",
        "cells": int(cells),
        "grid": cm.grid_of(int(cells)),
        "seed": int(seed),
        "dt_base_cells": int(cells),
        "dt_factor": "custom",
        "dt": dt,
        "dt_hex": dt.hex(),
        "dt_cfl_cells": cm.dt_cfl(int(cells)),
        "nu": nu_of(int(cells), dt),
        "nu_exact": None,
        "phases": [tuple(p) for p in phases],
        "planned_steps": int(sum(int(p[1]) for p in phases)),
        "mu": 0.5,
        "w_ad": 0.0,
        "contact_mode": "legacy_node",
        "y_blade0": float(y_blade0),
        "y_b_end_snap": y_b_end_snap,
        "limit_s": float(limit_s),
    }
    return run_diag_arm(engine, spec, phases_override=phases, y_b_end_snap=y_b_end_snap,
                        y_blade0_override=float(y_blade0), smoke=True)


def build_receipt(
    spec: dict[str, Any],
    core: Any,
    report: dict[str, Any],
    *,
    env: dict[str, Any],
    code_sha256: dict[str, Any],
    smoke: bool,
) -> dict[str, Any]:
    core = core if isinstance(core, dict) else {}
    rec: dict[str, Any] = {
        **LABELS,
        "schema": RECEIPT_SCHEMA,
        "diag_id": DIAG_ID,
        "registration": DIAG_REGISTRATION,
        "study_scope": DIAG_STUDY_SCOPE,
        "smoke_test": bool(smoke),
        "smoke_note": SMOKE_NOTE if smoke else None,
        "arm_id": spec["arm_id"],
        "arm": _receipt_arm_block(spec),
        "status": core.get("status"),
        "pinch_dwell_completed": core.get("pinch_dwell_completed"),
        "steps_done": core.get("steps_done"),
        "sim_time": core.get("sim_time"),
        "elapsed_s": core.get("elapsed_s"),
        "ms_per_step": core.get("ms_per_step"),
    }
    for k in QUANTITIES:
        rec[k] = core.get(k)
    for k in ("pinched_disk_ids_dwell_end", "n_pinched_dwell_end", "n_distinct_am_dir_dwell_end_per_disk",
              "L_c_jn_corrected_total", "L_c_jn_total_raw", "theta_react_dwell_end_deg", "blade_projection_diag",
              "dwell_second_half_diag"):
        rec[k] = core.get(k)
    rec["observer"] = report
    rec["ledger_pinch_dwell"] = core.get("ledger_summary")
    rec["ledger_scope_note"] = "PINCH + DWELL 만의 장부 (RELEASE · HOLD_FREE 없음) · r2 L 관문과 같은 범위 아님 · 관문 아님"
    rec["env"] = env
    rec["code_sha256"] = code_sha256
    rec["core_result_raw"] = core
    rec["core_result_note"] = CORE_RAW_NOTE
    if spec.get("tag") == "D0" and not smoke:
        rec["d0_replay"] = d0_replay_compare(rec)
    return s3b._sanitize_json(rec)


# ---------------------------------------------------------------------------
# 5. Verification, D0 replay, evaluation (no gate, no verdict)
# ---------------------------------------------------------------------------

def verify_diag_receipt(rec: Any, spec: dict[str, Any], *, allow_incomplete: bool = False) -> dict[str, Any]:
    errs: list[str] = []
    if not isinstance(rec, dict):
        return {"pass": False, "errors": ["not_a_dict"]}
    for k, v in LABELS.items():
        got = rec.get(k)
        if isinstance(v, bool) or v is None:
            if got is not v:
                errs.append(f"label:{k}")
        elif got != v:
            errs.append(f"label:{k}")
    for k, v in (("schema", RECEIPT_SCHEMA), ("diag_id", DIAG_ID), ("registration", DIAG_REGISTRATION),
                 ("study_scope", DIAG_STUDY_SCOPE), ("arm_id", spec["arm_id"])):
        if rec.get(k) != v:
            errs.append(f"field:{k}")
    if rec.get("smoke_test") is not False:
        errs.append("smoke_test_not_false")
    arm = rec.get("arm") if isinstance(rec.get("arm"), dict) else {}
    want = _receipt_arm_block(spec)
    for k in ("tag", "arm_id", "cells", "grid", "seed", "dt_base_cells", "dt_factor", "dt_hex", "nu_exact",
              "planned_steps", "contact_mode"):
        if arm.get(k) != want.get(k):
            errs.append(f"arm:{k}")
    for k in ("y_blade0", "y_b_end_snap", "mu", "w_ad"):
        if not _bit_eq(arm.get(k), want.get(k)):
            errs.append(f"arm:{k}")
    ph = arm.get("phases")
    if not isinstance(ph, list) or len(ph) != len(want["phases"]):
        errs.append("arm:phases_len")
    else:
        for got_p, want_p in zip(ph, want["phases"]):
            if not (isinstance(got_p, list) and len(got_p) == 5 and got_p[0] == want_p[0]
                    and s3b._safe_exact_int(got_p[1]) == want_p[1] and _bit_eq(got_p[2], want_p[2])
                    and _bit_eq(got_p[3], want_p[3]) and _bit_eq(got_p[4], want_p[4])):
                errs.append("arm:phases")
                break
    status_ok = rec.get("status") == "COMPLETE" and rec.get("pinch_dwell_completed") is True
    if not status_ok and not allow_incomplete:
        errs.append("status_not_complete")
    steps = s3b._safe_exact_int(rec.get("steps_done"))
    if status_ok and steps != int(spec["planned_steps"]):
        errs.append("steps_done_mismatch")
    if status_ok:
        for k in QUANTITIES:
            v = _finite(rec.get(k))
            if v is None or v < 0.0:
                errs.append(f"value:{k}")
    obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else None
    if obs is None:
        errs.append("observer_missing")
    else:
        if s3b._safe_exact_int(obs.get("internal_errors")) != 0:
            errs.append("observer_internal_errors")
        if s3b._safe_exact_int(obs.get("unmapped_calls")) != 0:
            errs.append("observer_unmapped_calls")
        cons = obs.get("consistency") if isinstance(obs.get("consistency"), dict) else {}
        for k in CONSISTENCY_KEYS:
            if cons.get(k) is not True:
                errs.append(f"consistency:{k}")
        if status_ok:
            if s3b._safe_exact_int(obs.get("calls")) != steps:
                errs.append("observer_calls")
            want_by = {str(p[0]): int(p[1]) for p in want["phases"]}
            got_by = obs.get("calls_by_phase")
            if not isinstance(got_by, dict) or {k: s3b._safe_exact_int(v) for k, v in got_by.items()} != want_by:
                errs.append("observer_calls_by_phase")
    code = rec.get("code_sha256") if isinstance(rec.get("code_sha256"), dict) else {}
    if code.get("frozen_pins_ok") is not True:
        errs.append("frozen_pins_not_ok")
    return {"pass": not errs, "errors": errs}


def d0_replay_compare(rec: Any) -> dict[str, Any]:
    base = {"r2_arm": D0_R2_ARM, "r2_receipt_sha256": R2_RECEIPT_SHA256[D0_R2_ARM]}
    if not isinstance(rec, dict):
        return {**base, "evaluated": False, "reason": "D0_ABSENT", "primary_bit_equal": False}
    if rec.get("status") != "COMPLETE" or rec.get("pinch_dwell_completed") is not True:
        return {**base, "evaluated": False, "reason": "D0_INCOMPLETE", "primary_bit_equal": False}
    fields: dict[str, Any] = {}
    for k, want in D0_EXPECTED_PRIMARY.items():
        got = rec.get(k)
        fields[k] = {"got": _finite(got), "want": want, "bit_equal": _bit_eq(got, want)}
    primary = all(f["bit_equal"] for f in fields.values())
    sec: dict[str, bool] = {}
    for k in ("I_pinch", "P_bar_W_half", "P_bar_W_double", "L_c_jn_corrected_total"):
        sec[k] = _bit_eq(rec.get(k), D0_EXPECTED_SECONDARY[k])
    sec["pinched_disk_ids_dwell_end"] = rec.get("pinched_disk_ids_dwell_end") == D0_EXPECTED_SECONDARY["pinched_disk_ids_dwell_end"]
    th = rec.get("theta_react_dwell_end_deg") if isinstance(rec.get("theta_react_dwell_end_deg"), dict) else {}
    sec["theta_react_dwell_end_deg_eps"] = _bit_eq(th.get("eps"), D0_EXPECTED_SECONDARY["theta_react_dwell_end_deg_eps"])
    bd = rec.get("blade_projection_diag") if isinstance(rec.get("blade_projection_diag"), dict) else {}
    for ph in ("PINCH", "DWELL"):
        ent = bd.get(ph) if isinstance(bd.get(ph), dict) else {}
        exp = D0_EXPECTED_SECONDARY[f"blade_{ph}"]
        sec[f"blade_{ph}"] = bool(
            s3b._safe_exact_int(ent.get("steps")) == exp["steps"]
            and s3b._safe_exact_int(ent.get("n_jbn_positive")) == exp["n_jbn_positive"]
            and _bit_eq(ent.get("max_jbn"), exp["max_jbn"])
        )
    dsh = rec.get("dwell_second_half_diag") if isinstance(rec.get("dwell_second_half_diag"), dict) else {}
    exp_d = D0_EXPECTED_SECONDARY["dwell_second_half"]
    sec["dwell_second_half"] = bool(s3b._safe_exact_int(dsh.get("steps")) == exp_d["steps"] and _bit_eq(dsh.get("jbn_sum"), exp_d["jbn_sum"]))
    return {
        **base,
        "evaluated": True,
        "primary_bit_equal": bool(primary),
        "fields": fields,
        "secondary_bit_equal": bool(all(sec.values())),
        "secondary": sec,
        "note": "P_bar_W · P_dwell 둘 다 r2 영수증과 비트 같아야 진단 칸을 r2 칸과 섞는다 (계획 §10 단계 1 · §11-1)",
    }


def load_diag_receipts(out_dir: Path) -> dict[str, Any]:
    res: dict[str, Any] = {}
    d = Path(out_dir)
    if not d.is_dir():
        return res
    for p in sorted(d.glob(f"{ARM_PREFIX}*/{RECEIPT_NAME}")):
        try:
            res[p.parent.name] = _load_json_strict(p)
        except Exception:  # noqa: BLE001 - unreadable receipt counts as absent-but-present (unusable)
            res[p.parent.name] = None
    return res


def _gc1_form(v18: Any, v24: Any, v36: Any) -> dict[str, Any] | None:
    vals = [_finite(v) for v in (v18, v24, v36)]
    if any(v is None for v in vals):
        return None
    g = dict(r2._eval_gc1_scale_invariant(vals[0], vals[1], vals[2], sat=cm.GC_SAT_INTEGRAL_POSTHOC, ladder="grid"))
    g["gc1_form_condition_met"] = g.pop("pass", None)
    g["note"] = "GC-1 식을 진단 칸에 적용한 값 · 관문 아님"
    return g


def evaluate_c0_diag(receipts: dict[str, Any], arm_set: str) -> dict[str, Any]:
    specs = arm_specs(arm_set)
    by_tag = {sp["tag"]: sp for sp in specs}
    expected_ids = [sp["arm_id"] for sp in specs]
    recs = receipts if isinstance(receipts, dict) else {}
    arm_status: dict[str, Any] = {}
    usable: dict[str, dict[str, Any]] = {}
    for sp in specs:
        rec = recs.get(sp["arm_id"])
        if rec is None:
            arm_status[sp["arm_id"]] = {"tag": sp["tag"], "present": sp["arm_id"] in recs, "status": None, "usable": False, "errors": ["absent_or_unreadable"]}
            continue
        ver = verify_diag_receipt(rec, sp)
        arm_status[sp["arm_id"]] = {"tag": sp["tag"], "present": True, "status": rec.get("status") if isinstance(rec, dict) else None,
                                    "usable": bool(ver["pass"]), "errors": ver["errors"][:8]}
        if ver["pass"]:
            usable[sp["tag"]] = rec
    unexpected = sorted(k for k in recs if k not in expected_ids)

    if "D0" in usable:
        d0 = d0_replay_compare(usable["D0"])
    else:
        d0 = {"r2_arm": D0_R2_ARM, "evaluated": False, "reason": "D0_NOT_USABLE", "primary_bit_equal": False}
    mixable = bool(d0.get("evaluated") is True and d0.get("primary_bit_equal") is True)

    def dval(tag: str, q: str) -> Any:
        rec = usable.get(tag)
        return rec.get(q) if rec is not None else None

    def rval(aid: str, q: str) -> Any:
        return R2_REF[aid].get(q)

    def pair(base: tuple[str, str], fine: tuple[str, str], q: str) -> dict[str, Any]:
        kinds = {base[0], fine[0]}
        if "r2" in kinds and "diag" in kinds and not mixable:
            return {"base": None, "fine": None, "rel_diff": None, "reason": "R2_CELLS_NOT_MIXABLE",
                    "base_source": base[1], "fine_source": fine[1]}
        vals = []
        for kind, ident in (base, fine):
            if kind == "diag" and ident not in usable:
                return {"base": None, "fine": None, "rel_diff": None, "reason": "ARM_NOT_USABLE",
                        "base_source": base[1], "fine_source": fine[1]}
            vals.append(dval(ident, q) if kind == "diag" else rval(ident, q))
        out = dict(r2._rel_pair_diag(vals[0], vals[1]))
        out["base_source"] = base[1]
        out["fine_source"] = fine[1]
        return out

    def src(kind: str, ident: str) -> tuple[str, str]:
        if kind == "diag":
            return ("diag", ident)
        return ("r2", ident)

    time_pairs: dict[str, Any] = {}
    for q in QUANTITIES:
        time_pairs[q] = {
            "18": pair(src("diag", "D0"), src("diag", "D1"), q),
            "24": pair(src("r2", "S3B0R2_C24_MU50_DT24H_S202"), src("diag", "D2"), q),
            "36": pair(src("r2", "S3B0R2_C36_MU50_DT36H_S202"), src("diag", "D3"), q),
        }
    for q in QUANTITIES:
        for k in ("18", "24", "36"):
            time_pairs[q][k]["source_tags"] = {"base": time_pairs[q][k].pop("base_source"), "fine": time_pairs[q][k].pop("fine_source")}

    def ladder(cells_tags: list[tuple[str, str]], q: str, *, mixed: bool) -> dict[str, Any]:
        if mixed and not mixable:
            return {"reason": "R2_CELLS_NOT_MIXABLE"}
        vals = []
        for kind, ident in cells_tags:
            if kind == "diag":
                if ident not in usable:
                    return {"reason": "ARM_NOT_USABLE", "missing": ident}
                vals.append(dval(ident, q))
            else:
                vals.append(rval(ident, q))
        g = _gc1_form(*vals)
        return g if g is not None else {"reason": "NONFINITE"}

    ladders: dict[str, Any] = {}
    for q in QUANTITIES:
        ladders.setdefault("s202_nu1_4_18_24_36", {})[q] = ladder([("diag", "D1"), ("diag", "D2"), ("diag", "D3")], q, mixed=False)
        ladders.setdefault("s101_nu1_2_18_24_36", {})[q] = ladder([("diag", "D5"), ("diag", "D6"), ("diag", "D7")], q, mixed=False)
        ladders.setdefault("s202_nu1_2_18_24_36_r2_reference", {})[q] = ladder(
            [("r2", "S3B0R2_C18_MU50_DT36_S202"), ("r2", "S3B0R2_C24_MU50_DT24H_S202"), ("r2", "S3B0R2_C36_MU50_DT36H_S202")], q, mixed=False)
        step48 = pair(src("r2", "S3B0R2_C36_MU50_DT36H_S202"), src("diag", "D4"), q) if "D4" in by_tag else {"reason": "D4_NOT_IN_ARM_SET", "rel_diff": None}
        ladders.setdefault("s202_nu1_2_36_to_48", {})[q] = step48
    seed_contrast: dict[str, Any] = {}
    for q in QUANTITIES:
        seed_contrast[q] = {}
        for cells_k, base_s, other_s in (("18", ("diag", "D0"), ("diag", "D5")),
                                         ("24", ("r2", "S3B0R2_C24_MU50_DT24H_S202"), ("diag", "D6")),
                                         ("36", ("r2", "S3B0R2_C36_MU50_DT36H_S202"), ("diag", "D7"))):
            p = pair(other_s, base_s, q)   # s202 as the denominator ("fine" slot = s202)
            p["denominator"] = "s202"
            seed_contrast[q][cells_k] = p

    def row(seed: int, cells: int, nu: str, kind: str, ident: str) -> dict[str, Any]:
        if kind == "diag":
            rec = usable.get(ident)
            r = {"seed": seed, "cells": cells, "nu_exact": nu, "source": "diag", "id": by_tag[ident]["arm_id"] if ident in by_tag else ident,
                 "tag": ident, "usable": rec is not None, "mixable_with_diag": True}
            for q in QUANTITIES:
                r[q] = rec.get(q) if rec is not None else None
            r["pinched_disk_ids_dwell_end"] = rec.get("pinched_disk_ids_dwell_end") if rec is not None else None
            obs = rec.get("observer") if rec is not None else None
            r["ke_over_e_tot_dwell_last_step_start"] = obs.get("ke_over_e_tot_dwell_last_step_start") if isinstance(obs, dict) else None
            return r
        ref = R2_REF[ident]
        r = {"seed": seed, "cells": cells, "nu_exact": nu, "source": "r2", "id": ident, "tag": None, "usable": True,
             "mixable_with_diag": mixable}
        for q in QUANTITIES:
            r[q] = ref.get(q)
        r["pinched_disk_ids_dwell_end"] = ref.get("pinched_disk_ids_dwell_end")
        r["ke_over_e_tot_release_start_r2"] = ref.get("ke_over_e_tot_release_start")
        return r

    table_s202 = [
        row(202, 18, "1/2", "diag", "D0"), row(202, 18, "1/2", "r2", "S3B0R2_C18_MU50_DT36_S202"),
        row(202, 18, "1/4", "diag", "D1"),
        row(202, 24, "1", "r2", "S3B0R2_C24_MU50_DT24_S202"), row(202, 24, "2/3", "r2", "S3B0R2_C24_MU50_DT36_S202"),
        row(202, 24, "1/2", "r2", "S3B0R2_C24_MU50_DT24H_S202"), row(202, 24, "1/4", "diag", "D2"),
        row(202, 36, "1", "r2", "S3B0R2_C36_MU50_DT36_S202"), row(202, 36, "1/2", "r2", "S3B0R2_C36_MU50_DT36H_S202"),
        row(202, 36, "1/4", "diag", "D3"),
    ]
    if "D4" in by_tag:
        table_s202.append(row(202, 48, "1/2", "diag", "D4"))
    table_s101 = [
        row(101, 18, "1/2", "diag", "D5"), row(101, 24, "1/2", "diag", "D6"), row(101, 36, "1/2", "diag", "D7"),
        row(101, 36, "1", "r2", "S3B0R2_C36_MU50_DT36_S101"),
    ]
    return s3b._sanitize_json({
        **LABELS,
        "schema": SUMMARY_SCHEMA,
        "diag_id": DIAG_ID,
        "registration": DIAG_REGISTRATION,
        "study_scope": DIAG_STUDY_SCOPE,
        "arm_set": arm_set,
        "expected_arms": expected_ids,
        "arm_status": arm_status,
        "n_usable": len(usable),
        "n_expected": len(specs),
        "unexpected_receipts": unexpected,
        "d0_replay": d0,
        "r2_cells_mixable": mixable,
        "table_s202": table_s202,
        "table_s101": table_s101,
        "time_pairs_s202_nu050_to_nu025": time_pairs,
        "grid_ladders": ladders,
        "seed_contrast_nu1_2": seed_contrast,
        "q4_rule": q4_rule(usable.get("D4"), d4_in_set=("D4" in by_tag), d4_present=("D4" in by_tag and by_tag["D4"]["arm_id"] in recs),
                           mixable=mixable),
        "notes": [
            "판정 아님 · 개발 자료 · 관문 · verdict 없음",
            "시간쌍 = ν 1/2 → 1/4 · 세밀 (ν=1/4) 분모 (r2 시간쌍과 같은 꼴)",
            "ν 를 맞춘 칸은 물리 dt 가 서로 다르다 (계획 §5-2 ⚠) — ν=1/4 칸이 '시간 오차는 주로 ν 로 정해진다' 가정을 본다",
            "r2 칸과 섞는 비교는 D0 재생이 비트 같을 때만 (r2_cells_mixable)",
            "s101 은 C 판정 밖 (계획 §6) · 여기서는 같은 모양인지만 본다",
        ],
    })


def q4_rule(d4_rec: Any, *, d4_in_set: bool, d4_present: bool, mixable: bool) -> dict[str, Any]:
    p36 = R2_REF["S3B0R2_C36_MU50_DT36H_S202"]["P_bar_W"]
    base = {
        "rule": ("D4 (48c s202 ν=1/2) P_bar_W 와 r2 36c s202 ν=1/2 (S3B0R2_C36_MU50_DT36H_S202) P_bar_W 의 상대 차 "
                 "|P48 − P36| / |P48| ≤ 0.05 (+1e-12) 면 C-2 조건 충족 · 넘으면 C-3 을 1저자에게 다시 올림 · "
                 "P_dwell 은 C-1 그대로 (정보만) · 진단 전에 고정 (1저자 12-15 Q4)"),
        "threshold": Q4_THRESHOLD,
        "tolerance": BOUNDARY_EPS,
        "denominator": "48c",
        "p36_source": "S3B0R2_C36_MU50_DT36H_S202",
        "p36": p36,
    }
    if not mixable:
        return {**base, "outcome": "NOT_EVALUABLE", "reason": "D0_REPLAY_NOT_BIT_EQUAL_R2_CELLS_NOT_MIXABLE"}
    if not d4_in_set or not d4_present:
        return {**base, "outcome": "NOT_EVALUABLE", "reason": "D4_ABSENT"}
    if not isinstance(d4_rec, dict):
        return {**base, "outcome": "NOT_EVALUABLE", "reason": "D4_NOT_USABLE"}
    p48 = d4_rec.get("P_bar_W")
    rp = r2._rel_pair_diag(p36, p48)
    rel = rp.get("rel_diff")
    if rel is None:
        return {**base, "outcome": "NOT_EVALUABLE", "reason": f"D4_P_BAR_W_{rp.get('reason')}"}
    rd = r2._rel_pair_diag(R2_REF["S3B0R2_C36_MU50_DT36H_S202"]["P_dwell"], d4_rec.get("P_dwell"))
    outcome = "C2_CONDITION_MET" if rel <= Q4_THRESHOLD + BOUNDARY_EPS else "C3_ESCALATE_TO_FIRST_AUTHOR"
    return {**base, "p48": _finite(p48), "rel_diff_P_bar_W_36_to_48": rel, "outcome": outcome, "reason": None,
            "rel_diff_P_dwell_36_to_48_info": rd.get("rel_diff")}


def make_summary(receipts: dict[str, Any], arm_set: str, *, wall_s: float) -> dict[str, Any]:
    ev = evaluate_c0_diag(receipts, arm_set)
    return s3b._sanitize_json({**ev, "wall_s": float(wall_s), "env": env_record(), "code_sha256": code_sha256_record()})


def verify_summary(summary: Any, receipts: dict[str, Any], arm_set: str) -> dict[str, Any]:
    if not isinstance(summary, dict):
        return {"pass": False, "errors": ["summary_not_a_dict"]}
    ev = _json_norm(evaluate_c0_diag(receipts, arm_set))
    errs = [f"summary_field:{k}" for k, v in ev.items() if _json_norm(summary.get(k)) != v]
    return {"pass": not errs, "errors": errs}


# ---------------------------------------------------------------------------
# 6. Geometry report (no MPM steps)
# ---------------------------------------------------------------------------

def geom_report(*, seeds: tuple[int, ...] | list[int], cells: tuple[int, ...] | list[int]) -> dict[str, Any]:
    entries: list[dict[str, Any]] = []
    for sd in seeds:
        for c in cells:
            e: dict[str, Any] = {"seed": int(sd), "cells": int(c)}
            try:
                g = cm.validate_lattice_cells(int(c), require_common_100=True)
                e["grid"] = int(g)
                e["lattice_3c_100g_ok"] = True
            except ValueError:
                e["grid"] = None
                e["lattice_3c_100g_ok"] = False
            g_val = e["grid"]
            e["g_mod_50_ok"] = bool(g_val is not None and g_val % 50 == 0)
            e["am_center_on_lattice"] = bool(
                g_val is not None
                and abs(0.50 - (g_val // 2) / float(g_val)) <= 1e-15
                and abs(0.220 - ((11 * g_val) // 50) / float(g_val)) <= 1e-15
            )
            try:
                gm = r2.build_stage3b_r2_cluster_geometry(seed=int(sd), cells=int(c))
                e["geometry_error"] = None
                for k in ("n_am_halo_t0", "n_blade_halo_t0"):
                    e[k] = int(gm[k])
                for k in ("min_am_gap_h", "min_blade_gap_h", "phi_b_end_r2", "phi_rel_end_r2", "y_top0", "h_clust0",
                          "max_pairwise_dist_err"):
                    e[k] = float(gm[k])
            except Exception as exc:  # noqa: BLE001
                e["geometry_error"] = type(exc).__name__
                for k in ("n_am_halo_t0", "n_blade_halo_t0", "min_am_gap_h", "min_blade_gap_h", "phi_b_end_r2",
                          "phi_rel_end_r2", "y_top0", "h_clust0", "max_pairwise_dist_err"):
                    e[k] = None
            e["blade_end_nodes_aligned"] = bool(e.get("phi_b_end_r2") == 0.0 and e.get("phi_rel_end_r2") == 0.0)
            e["registered_grid_rule_pass"] = bool(
                e["lattice_3c_100g_ok"] and e["g_mod_50_ok"] and e["am_center_on_lattice"]
                and e["geometry_error"] is None and e["n_am_halo_t0"] == 0 and e["n_blade_halo_t0"] == 0
                and e["blade_end_nodes_aligned"]
            )
            entries.append(e)
    return s3b._sanitize_json({
        "label": cm.LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "schema": GEOM_SCHEMA,
        "diag_id": DIAG_ID,
        "entries": entries,
        "all_registered_grid_rule_pass": bool(entries and all(e["registered_grid_rule_pass"] for e in entries)),
        "rule": "3 | c · 100 | grid · g % 50 = 0 · AM 중심 격자점 · t = 0 AM · 날 1.5h 헤일로 입자 0 · y_b,end 0.4400 · y_rel,end 0.5200 마디 정렬",
        "note": "기하만 (MPM 걸음 0) · 결과 아님 · 실패면 보고만 (다른 시드를 고르지 않는다 · 1저자 몫)",
    })


# ---------------------------------------------------------------------------
# 7. Dry-bench (48c inclusion rule fixed in advance)
# ---------------------------------------------------------------------------

def _probe_ok(p: Any, cells: int, steps: int, errs: list[str], tag: str) -> tuple[float, float, float] | None:
    if not isinstance(p, dict):
        errs.append(f"{tag}:not_dict")
        return None
    if s3b._safe_exact_int(p.get("cells")) != cells:
        errs.append(f"{tag}:cells")
    if p.get("status") != "COMPLETE":
        errs.append(f"{tag}:status")
    if s3b._safe_exact_int(p.get("steps_done")) != steps:
        errs.append(f"{tag}:steps_done")
    el = _finite(p.get("elapsed_s"))
    ms = _finite(p.get("ms_per_step"))
    ip = _finite(p.get("I_pinch"))
    rss = _finite(p.get("peak_rss_gb"))
    if el is None or el <= 0.0 or ms is None or ms <= 0.0:
        errs.append(f"{tag}:timing")
        return None
    ms_el = el * 1000.0 / float(steps)
    if not math.isfinite(ms_el) or abs(ms - ms_el) > 1e-6 * max(ms, ms_el):
        errs.append(f"{tag}:timing_inconsistent")
    if ip is None or ip <= 0.0:
        errs.append(f"{tag}:no_contact")
    if rss is None or rss <= 0.0:
        errs.append(f"{tag}:rss")
        return None
    return min(ms, ms_el), max(ms, ms_el), rss


def dry_bench_rule(probe36: Any, probe48: Any, *, workers: int, slurm_mem_gb: float, steps: int) -> dict[str, Any]:
    errs: list[str] = []
    st = int(steps)
    a36 = _probe_ok(probe36, 36, st, errs, "probe36")
    a48 = _probe_ok(probe48, 48, st, errs, "probe48")
    res: dict[str, Any] = {
        "label": cm.LABEL,
        "physics_result": False,
        "diagnostic_only": True,
        "schema": DRY_BENCH_SCHEMA,
        "diag_id": DIAG_ID,
        "rule": DRY_BENCH_RULE,
        "steps": st,
        "workers": int(workers),
        "slurm_mem_gb": float(slurm_mem_gb),
        "probe36": probe36,
        "probe48": probe48,
        "anchor_ms_per_step_36c": ANCHOR_36C_MS_PER_STEP,
        "anchor_source": "S3B0R2_C36_MU50_DT36_S202 (r2 · 7 워커 · 클러스터 실측 최대)",
        "safety": DRY_BENCH_SAFETY,
        "budget_h": ARM_BUDGET_H,
        "mem_fraction": MEM_FRACTION,
    }
    other: dict[str, float] = {}
    for sp in arm_specs(ARM_SET_WITHOUT_D4):
        other[sp["arm_id"]] = ANCHOR_MS_BY_CELLS[int(sp["cells"])] * float(sp["planned_steps"]) / 3.6e6
    res["pred_hours_other_arms"] = other
    if any(h * DRY_BENCH_SAFETY > ARM_BUDGET_H for h in other.values()):
        errs.append("non_d4_arm_over_budget")
    if int(workers) < 1 or not math.isfinite(float(slurm_mem_gb)) or float(slurm_mem_gb) <= 0.0:
        errs.append("bad_workers_or_mem")
    if errs or a36 is None or a48 is None:
        res.update({"decision": "FAIL", "d4_reason": "PROBE_OR_INPUT_INVALID", "errors": errs})
        return s3b._sanitize_json(res)
    ms36_lo, _ms36_hi, rss36 = a36
    _ms48_lo, ms48_hi, rss48 = a48
    ratio = ms48_hi / ms36_lo
    pred_ms48 = ratio * ANCHOR_36C_MS_PER_STEP
    pred_h = pred_ms48 * float(PLAN_STEP_TABLE["D4"]) / 3.6e6
    rss_total = rss48 + (int(workers) - 1) * rss36
    time_ok = bool(pred_h * DRY_BENCH_SAFETY <= ARM_BUDGET_H)
    mem_ok = bool(rss_total <= MEM_FRACTION * float(slurm_mem_gb))
    reasons = []
    if not time_ok:
        reasons.append(f"TIME_BUDGET: predicted {pred_h:.2f} h x {DRY_BENCH_SAFETY} > {ARM_BUDGET_H} h")
    if not mem_ok:
        reasons.append(f"MEMORY: predicted {rss_total:.2f} GB > {MEM_FRACTION} x {float(slurm_mem_gb):.1f} GB")
    res.update({
        "ratio_48_over_36": ratio,
        "pred_ms_per_step_48c": pred_ms48,
        "pred_hours_d4": pred_h,
        "time_ok": time_ok,
        "rss_total_pred_gb": rss_total,
        "mem_ok": mem_ok,
        "decision": "OK_D4_IN" if (time_ok and mem_ok) else "OK_D4_OUT",
        "d4_reason": "; ".join(reasons) if reasons else "",
        "errors": [],
    })
    return s3b._sanitize_json(res)


def _peak_rss_gb() -> float | None:
    if _resource is None:
        return None
    kb = float(_resource.getrusage(_resource.RUSAGE_SELF).ru_maxrss)   # Linux: kB
    return kb / (1024.0 * 1024.0) if kb > 0.0 else None


def run_probe(cells: int, steps: int) -> dict[str, Any]:
    """One contact-active probe: s202, nu = 1/2 dt, blade starting at the cluster top, observer included."""
    c = int(cells)
    dt = 0.5 * cm.dt_cfl(c)
    gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=c)
    eng = cm.load_engine(REPO)
    rec = run_smoke(eng, cells=c, seed=202, phases=[("PINCH", int(steps), dt, 0.0, -cm.V_B)],
                    y_blade0=float(gm["y_top0"]), y_b_end_snap=None, limit_s=7200.0)
    obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else {}
    cons = obs.get("consistency") if isinstance(obs.get("consistency"), dict) else {}
    return s3b._sanitize_json({
        "cells": c,
        "status": rec.get("status"),
        "steps_done": rec.get("steps_done"),
        "elapsed_s": rec.get("elapsed_s"),
        "ms_per_step": rec.get("ms_per_step"),
        "I_pinch": rec.get("I_pinch"),
        "peak_rss_gb": _peak_rss_gb(),
        "observer_consistent": bool(cons and all(v is True for v in cons.values())),
        "smoke_note": SMOKE_NOTE,
    })


def run_dry_bench(steps: int, *, workers: int, slurm_mem_gb: float) -> dict[str, Any]:
    probes: dict[int, Any] = {}
    env = dict(os.environ)
    for k in cm.THREAD_ENV_KEYS:
        env[k] = "1"
    for c in (36, 48):
        try:
            p = subprocess.run(
                [sys.executable, "-I", str(Path(__file__).resolve()), "--probe", str(c), "--probe-steps", str(int(steps))],
                capture_output=True, text=True, timeout=6 * 3600, env=env,
            )
            if p.returncode != 0:
                probes[c] = {"cells": c, "status": f"PROBE_RC_{p.returncode}"}
            else:
                probes[c] = json.loads(p.stdout)
        except Exception as exc:  # noqa: BLE001
            probes[c] = {"cells": c, "status": f"PROBE_ERROR:{type(exc).__name__}"}
    return dry_bench_rule(probes[36], probes[48], workers=workers, slurm_mem_gb=slurm_mem_gb, steps=steps)


def read_dry_bench(path: Path) -> str:
    """Return the decision only if the stored probes reproduce it under the fixed rule; else FAIL."""
    try:
        d = _load_json_strict(Path(path))
    except Exception:  # noqa: BLE001
        return "FAIL"
    if not isinstance(d, dict) or d.get("schema") != DRY_BENCH_SCHEMA:
        return "FAIL"
    try:
        again = dry_bench_rule(d.get("probe36"), d.get("probe48"), workers=int(d.get("workers")),
                               slurm_mem_gb=float(d.get("slurm_mem_gb")), steps=int(d.get("steps")))
    except Exception:  # noqa: BLE001
        return "FAIL"
    dec = again.get("decision")
    if dec != d.get("decision") or dec not in ("OK_D4_IN", "OK_D4_OUT"):
        return "FAIL"
    return str(dec)


# ---------------------------------------------------------------------------
# 8. Hygiene (generic patterns + runtime identity + optional external deny list)
# ---------------------------------------------------------------------------

def runtime_identity(extra_paths: list[str] | tuple[str, ...] = ()) -> dict[str, list[str]]:
    toks: set[str] = set()
    try:
        host = socket.gethostname()
        if host:
            toks.add(host)
            toks.add(host.split(".")[0])
    except Exception:  # noqa: BLE001
        pass
    try:
        toks.add(getpass.getuser())
    except Exception:  # noqa: BLE001
        pass
    for v in ("USER", "LOGNAME"):
        if os.environ.get(v):
            toks.add(os.environ[v])
    paths = {str(Path.home())}
    paths.update(str(p) for p in extra_paths if p)
    return {
        "tokens": sorted(t for t in toks if len(t) >= 2),
        "paths": sorted(p for p in paths if len(p) >= 4 and p.strip("/")),
    }


def load_denylist(path: Path) -> list[str]:
    out: list[str] = []
    for ln in Path(path).read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s and not s.startswith("#"):
            out.append(s)
    return out


def _token_re(tok: str) -> re.Pattern[str]:
    return re.compile(r"(?<![A-Za-z0-9_])" + re.escape(tok) + r"(?![A-Za-z0-9_])", re.IGNORECASE)


def hygiene_scan_text(text: str, *, identity: dict[str, Any], deny_tokens: list[str]) -> dict[str, Any]:
    hits: dict[str, int] = {}

    def add(cat: str, n: int) -> None:
        if n > 0:
            hits[cat] = hits.get(cat, 0) + n

    add("ipv4", len(_IPV4_RE.findall(text)))
    add("home_pattern", len(_HOME_RE.findall(text)) + len(_WIN_HOME_RE.findall(text)))
    add("email", len(_EMAIL_RE.findall(text)))
    for tok in identity.get("tokens", []):
        add("identity_token", len(_token_re(tok).findall(text)))
    for p in identity.get("paths", []):
        add("identity_path", text.count(p))
    for tok in deny_tokens:
        add("denylist_token", len(_token_re(tok).findall(text)))
    return {"pass": not hits, "hits": hits}


def hygiene_scan_dir(d: Path, *, identity: dict[str, Any], deny_tokens: list[str]) -> dict[str, Any]:
    base = Path(d)
    tot: dict[str, int] = {}
    bad: list[str] = []
    n = 0
    for p in sorted(base.rglob("*")):
        if not p.is_file():
            continue
        n += 1
        rel = p.relative_to(base).as_posix()
        res = hygiene_scan_text(p.read_bytes().decode("utf-8", errors="replace"), identity=identity, deny_tokens=deny_tokens)
        res_name = hygiene_scan_text(rel, identity=identity, deny_tokens=deny_tokens)
        if not (res["pass"] and res_name["pass"]):
            bad.append(rel)
        for h in (res["hits"], res_name["hits"]):
            for k, v in h.items():
                tot[k] = tot.get(k, 0) + v
    return {"pass": not bad, "n_files": n, "hits": tot, "files_with_hits": bad}


def _deny_tokens_from(arg: str | None) -> list[str]:
    path = arg or os.environ.get("C0D_DENYLIST_FILE") or ""
    return load_denylist(Path(path)) if path else []


# ---------------------------------------------------------------------------
# 9. Bundle (verified complete or partial) with neutral tar metadata
# ---------------------------------------------------------------------------

def _mem_total_gb() -> int | None:
    try:
        for ln in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
            if ln.startswith("MemTotal:"):
                return int(int(ln.split()[1]) / (1024 * 1024))
    except Exception:  # noqa: BLE001
        return None
    return None


def _tar_filter(ti: tarfile.TarInfo) -> tarfile.TarInfo:
    ti.uid = 0
    ti.gid = 0
    ti.uname = ""
    ti.gname = ""
    ti.mtime = NEUTRAL_MTIME
    ti.mode = 0o755 if ti.isdir() else 0o644
    return ti


def make_bundle(
    *,
    out_dir: Path,
    run_dir: Path,
    arm_set: str,
    dest: Path,
    partial: bool,
    extra_paths: list[str],
    deny_tokens: list[str],
) -> tuple[int, str]:
    specs = arm_specs(arm_set)
    out_dir = Path(out_dir)
    run_dir = Path(run_dir)
    recs = load_diag_receipts(out_dir)
    present = [sp for sp in specs if (out_dir / sp["arm_id"] / RECEIPT_NAME).is_file()]
    summary_p = out_dir / SUMMARY_NAME
    if not partial:
        errs: list[str] = []
        for sp in specs:
            if sp["arm_id"] not in recs:
                errs.append(f"missing:{sp['arm_id']}")
                continue
            v = verify_diag_receipt(recs[sp["arm_id"]], sp)
            if not v["pass"]:
                errs.append(f"invalid:{sp['arm_id']}:{','.join(v['errors'][:4])}")
        if not summary_p.is_file():
            errs.append("summary_missing")
        else:
            try:
                vs = verify_summary(_load_json_strict(summary_p), recs, arm_set)
                errs.extend(vs["errors"][:6])
            except Exception as exc:  # noqa: BLE001
                errs.append(f"summary_unreadable:{type(exc).__name__}")
        if errs:
            return 2, "STOP bundle content validation failed (" + "; ".join(errs[:6]) + ") — use bundle-partial for recovery"
    stage = Path(tempfile.mkdtemp(prefix=".c0d_bundle_stage_", dir=str(run_dir)))
    try:
        files: list[str] = []
        if summary_p.is_file():
            (stage / SUMMARY_NAME).write_bytes(summary_p.read_bytes())
            files.append(SUMMARY_NAME)
        for sp in present:
            (stage / sp["arm_id"]).mkdir()
            (stage / sp["arm_id"] / RECEIPT_NAME).write_bytes((out_dir / sp["arm_id"] / RECEIPT_NAME).read_bytes())
            files.append(f"{sp['arm_id']}/{RECEIPT_NAME}")
        db = run_dir / DRY_BENCH_NAME
        if db.is_file():
            (stage / DRY_BENCH_NAME).write_bytes(db.read_bytes())
            files.append(DRY_BENCH_NAME)
        env = env_record()
        env_host = {
            "label": cm.LABEL,
            "physics_result": False,
            "diagnostic_only": True,
            "bundle_class": "partial_or_unverified" if partial else "verified_complete",
            "arm_set": arm_set,
            "arms_found": len(present),
            "arms_expected": len(specs),
            "python_version": env["python_version"],
            "numpy_version": env["numpy_version"],
            "same_python_numpy_as_r2": env["same_python_numpy_as_r2"],
            "machine": env["machine"],
            "os_cpu_count": env["os_cpu_count"],
            "mem_total_gb": _mem_total_gb(),
        }
        (stage / "env_host.json").write_text(json.dumps(env_host, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        files.append("env_host.json")
        ident = runtime_identity(extra_paths=[str(run_dir), str(out_dir), str(REPO), *extra_paths])
        hy = hygiene_scan_dir(stage, identity=ident, deny_tokens=deny_tokens)
        if not hy["pass"]:
            cats = ",".join(f"{k}={v}" for k, v in sorted(hy["hits"].items()))
            return 2, f"STOP HYGIENE scan found identity or address text ({cats}) in {len(hy['files_with_hits'])} file(s): " + ",".join(hy["files_with_hits"][:8])
        sums = "".join(f"{hashlib.sha256((stage / f).read_bytes()).hexdigest()}  {f}\n" for f in sorted(files))
        (stage / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
        all_files = sorted([*files, "SHA256SUMS.txt"])
        tmp_tgz = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
        with tarfile.open(tmp_tgz, "w:gz") as tf:
            for d in sorted({f.split("/")[0] for f in all_files if "/" in f}):
                tf.add(stage / d, arcname=d, recursive=False, filter=_tar_filter)
            for f in all_files:
                tf.add(stage / f, arcname=f, recursive=False, filter=_tar_filter)
        # verify the archive before promotion
        with tarfile.open(tmp_tgz, "r:gz") as tf:
            regs: dict[str, bytes] = {}
            for m in tf.getmembers():
                if m.name.startswith("/") or ".." in m.name.split("/"):
                    raise RuntimeError("unsafe member path")
                if (m.uid, m.gid, m.uname, m.gname) != (0, 0, "", ""):
                    raise RuntimeError("non-neutral owner")
                if m.isfile():
                    fh = tf.extractfile(m)
                    regs[m.name] = fh.read() if fh is not None else b""
                elif not m.isdir():
                    raise RuntimeError("non-regular member")
        if sorted(regs) != all_files:
            raise RuntimeError("member set mismatch")
        if regs["SHA256SUMS.txt"].decode("utf-8") != sums:
            raise RuntimeError("manifest mismatch")
        for f in files:
            if hashlib.sha256(regs[f]).hexdigest() != hashlib.sha256((stage / f).read_bytes()).hexdigest():
                raise RuntimeError("payload mismatch")
        os.replace(tmp_tgz, dest)
        digest = _sha256_file(dest)
        if partial:
            return 0, (f"BUNDLED_PARTIAL file={dest.name} class=partial_or_unverified arms={len(present)}/{len(specs)} "
                       f"sha256={digest}")
        return 0, f"BUNDLED file={dest.name} class=verified_complete arms={len(present)}/{len(specs)} sha256={digest}"
    except Exception as exc:  # noqa: BLE001
        return 2, f"STOP bundle failed ({type(exc).__name__})"
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        for p in dest.parent.glob(f".{dest.name}.*.tmp"):
            p.unlink()


# ---------------------------------------------------------------------------
# 10. Workers and CLI
# ---------------------------------------------------------------------------

def _run_one_worker(task: tuple[dict[str, Any], str]) -> tuple[str, str]:
    spec, out_s = task
    for k in cm.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    aid = str(spec["arm_id"])
    arm_dir = Path(out_s) / aid
    rec_path = arm_dir / RECEIPT_NAME
    if rec_path.is_file():
        try:
            cached = _load_json_strict(rec_path)
            if verify_diag_receipt(cached, spec)["pass"]:
                print(f"[SKIP-VERIFIED] {aid}", flush=True)
                return aid, "SKIPPED_VERIFIED"
        except Exception:  # noqa: BLE001
            pass
    print(f"[START] {aid} cells={spec['cells']} seed={spec['seed']} nu={spec['nu_exact']} steps={spec['planned_steps']}", flush=True)
    try:
        eng = cm.load_engine(REPO)
        rec = run_diag_arm(eng, spec)
    except Exception as exc:  # noqa: BLE001
        rec = s3b._sanitize_json({
            **LABELS, "schema": RECEIPT_SCHEMA, "diag_id": DIAG_ID, "registration": DIAG_REGISTRATION,
            "study_scope": DIAG_STUDY_SCOPE, "smoke_test": False, "arm_id": aid, "arm": _receipt_arm_block(spec),
            "status": f"EXCEPTION:{type(exc).__name__}", "pinch_dwell_completed": False,
        })
    _atomic_write_json(rec_path, rec)
    print(f"[DONE] {aid} status={rec.get('status')} steps={rec.get('steps_done')} wall_s={rec.get('elapsed_s')}", flush=True)
    return aid, str(rec.get("status"))


def cmd_check() -> tuple[int, dict[str, Any]]:
    errs: list[str] = []
    locks_ok, lock_errs = r2._verify_locked_upstream_hashes(REPO)
    errs.extend(lock_errs)
    frozen_ok, frozen_errs = verify_frozen_pins(REPO)
    errs.extend(frozen_errs)
    engine_ok = True
    try:
        cm.load_engine(REPO)
    except Exception as exc:  # noqa: BLE001
        engine_ok = False
        errs.append(f"engine_load:{type(exc).__name__}")
    arms: list[dict[str, Any]] = []
    try:
        for sp in arm_specs(ARM_SET_WITH_D4):
            arms.append({k: sp[k] for k in ("tag", "arm_id", "cells", "seed", "dt_hex", "nu_exact", "planned_steps")})
        arm_specs(ARM_SET_WITHOUT_D4)
    except Exception as exc:  # noqa: BLE001
        errs.append(f"arm_specs:{type(exc).__name__}")
    pairs = sorted({(a["seed"], a["cells"]) for a in arms})
    geom_ok = True
    for sd, c in pairs:
        rep = geom_report(seeds=(sd,), cells=(c,))
        if not rep["all_registered_grid_rule_pass"]:
            geom_ok = False
            errs.append(f"geometry:s{sd}_c{c}")
    env = env_record()
    ok = not errs
    return (0 if ok else 2), s3b._sanitize_json({
        **LABELS,
        "status": "CHECK_C0_DIAG_OK" if ok else "CHECK_C0_DIAG_FAIL",
        "registration": DIAG_REGISTRATION,
        "n_arms_with_d4": len(arms),
        "arms": arms,
        "locked_3a_3b_ok": bool(locks_ok),
        "frozen_pins_ok": bool(frozen_ok),
        "engine_sources_ok": engine_ok,
        "geometry_ok": geom_ok,
        "python_version": env["python_version"],
        "numpy_version": env["numpy_version"],
        "same_python_numpy_as_r2": env["same_python_numpy_as_r2"],
        "errors": errs,
    })


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coating 3B-0 r2 HOLD disposition step 1: C-0 diagnostic block (DEVELOPMENT_DATA_ONLY, no verdict)")
    ap.add_argument("--plan", action="store_true", help="print the arm table (0 MPM steps)")
    ap.add_argument("--check", action="store_true", help="pins, engine sources, arm table and geometry (0 MPM steps)")
    ap.add_argument("--geom-report", action="store_true", help="geometry-only report for --seeds x --cells (0 MPM steps)")
    ap.add_argument("--seeds", type=int, nargs="+", default=[303], help="seeds for --geom-report")
    ap.add_argument("--cells", type=int, nargs="+", default=[18, 24, 36, 48], help="cells for --geom-report")
    ap.add_argument("--probe", type=int, default=None, help="internal: one contact-active probe at these cells (dry-bench)")
    ap.add_argument("--probe-steps", type=int, default=DRY_BENCH_STEPS_DEFAULT, help="steps for --probe")
    ap.add_argument("--dry-bench", action="store_true", help="36c and 48c probes, then the fixed D4 inclusion rule")
    ap.add_argument("--dry-bench-steps", type=int, default=DRY_BENCH_STEPS_DEFAULT, help="steps per dry-bench probe")
    ap.add_argument("--read-dry-bench", type=Path, default=None, help="print the dry-bench decision if it reproduces")
    ap.add_argument("--run", action="store_true", help="run the diagnostic arms (first-author launch approval required)")
    ap.add_argument("--evaluate-only", action="store_true", help="print the evaluation of receipts in --out")
    ap.add_argument("--verify-out", action="store_true", help="verify receipts and summary in --out")
    ap.add_argument("--make-bundle", action="store_true", help="build the return archive (use --partial for recovery)")
    ap.add_argument("--partial", action="store_true", help="partial recovery archive (no completeness requirement)")
    ap.add_argument("--hygiene-scan", type=Path, default=None, help="scan a folder for identity or address text")
    ap.add_argument("--out", type=Path, default=None, help="output folder (receipts) or output file (reports)")
    ap.add_argument("--run-dir", type=Path, default=None, help="stage folder (bundle)")
    ap.add_argument("--dest", type=Path, default=None, help="archive path (bundle)")
    ap.add_argument("--arm-set", choices=ARM_SETS, default=None, help="with_d4 or without_d4")
    ap.add_argument("--workers", type=int, default=8, help="worker processes (one arm each)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_LIMIT_S, help="per-arm wall limit in seconds")
    ap.add_argument("--slurm-mem-gb", type=float, default=32.0, help="job memory for the dry-bench memory rule")
    ap.add_argument("--extra-path", action="append", default=[], help="extra path text that must not appear (bundle)")
    ap.add_argument("--denylist", type=str, default=None, help="external deny-list file (outside the repository)")
    a = ap.parse_args(argv)

    if a.plan:
        rows = [{k: sp[k] for k in ("tag", "arm_id", "role", "cells", "seed", "dt_factor", "dt_hex", "nu_exact", "planned_steps")}
                for sp in arm_specs(ARM_SET_WITH_D4)]
        print(json.dumps({**LABELS, "arms": rows}, indent=2, ensure_ascii=False))
        return 0
    if a.check:
        rc, res = cmd_check()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return rc
    if a.geom_report:
        rep = geom_report(seeds=a.seeds, cells=a.cells)
        if a.out is not None:
            _atomic_write_json(a.out, rep)
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0
    if a.probe is not None:
        if a.probe not in (12, 18, 24, 36, 48) or a.probe_steps < 1:
            print(json.dumps({"status": "PROBE_BAD_ARGS"}))
            return 2
        print(json.dumps(run_probe(a.probe, a.probe_steps), ensure_ascii=False))
        return 0
    if a.dry_bench:
        if a.out is None:
            raise SystemExit("ERROR: --dry-bench needs --out FILE")
        res = run_dry_bench(a.dry_bench_steps, workers=a.workers, slurm_mem_gb=a.slurm_mem_gb)
        _atomic_write_json(a.out, res)
        print(f"DRY_BENCH decision={res['decision']} pred_hours_d4={res.get('pred_hours_d4')} "
              f"ratio_48_over_36={res.get('ratio_48_over_36')} d4_reason={res.get('d4_reason')} errors={res.get('errors')}", flush=True)
        return 0 if res["decision"] in ("OK_D4_IN", "OK_D4_OUT") else 2
    if a.read_dry_bench is not None:
        dec = read_dry_bench(a.read_dry_bench)
        print(dec)
        return 0 if dec in ("OK_D4_IN", "OK_D4_OUT") else 2
    if a.hygiene_scan is not None:
        res = hygiene_scan_dir(a.hygiene_scan, identity=runtime_identity(extra_paths=a.extra_path),
                               deny_tokens=_deny_tokens_from(a.denylist))
        print(json.dumps(res, indent=2))
        return 0 if res["pass"] else 2

    if a.arm_set is None or a.out is None:
        raise SystemExit("ERROR: --run / --evaluate-only / --verify-out / --make-bundle need --arm-set and --out")
    if a.evaluate_only:
        print(json.dumps(evaluate_c0_diag(load_diag_receipts(a.out), a.arm_set), indent=2, ensure_ascii=False))
        return 0
    if a.verify_out:
        specs = arm_specs(a.arm_set)
        recs = load_diag_receipts(a.out)
        errs: list[str] = []
        for sp in specs:
            v = verify_diag_receipt(recs.get(sp["arm_id"]), sp)
            if not v["pass"]:
                errs.append(f"{sp['arm_id']}:{','.join(v['errors'][:4])}")
        sp_p = Path(a.out) / SUMMARY_NAME
        if sp_p.is_file():
            errs.extend(verify_summary(_load_json_strict(sp_p), recs, a.arm_set)["errors"])
        else:
            errs.append("summary_missing")
        print(json.dumps({"pass": not errs, "errors": errs[:20], "n_expected": len(specs)}, indent=2))
        return 0 if not errs else 2
    if a.make_bundle:
        if a.run_dir is None or a.dest is None:
            raise SystemExit("ERROR: --make-bundle needs --run-dir and --dest")
        try:
            deny = _deny_tokens_from(a.denylist)
        except OSError:
            print("STOP deny-list file unreadable")
            return 2
        rc, line = make_bundle(out_dir=a.out, run_dir=a.run_dir, arm_set=a.arm_set, dest=a.dest, partial=a.partial,
                               extra_paths=list(a.extra_path), deny_tokens=deny)
        print(line, flush=True)
        return rc
    if not a.run:
        raise SystemExit("ERROR: pass one of --plan --check --geom-report --dry-bench --run --evaluate-only --verify-out --make-bundle")

    ok, errs = verify_frozen_pins(REPO)
    if not ok:
        print(f"STOP TECH_HOLD frozen pins: {errs}", file=sys.stderr)
        return 2
    specs = sorted(arm_specs(a.arm_set, limit_s=a.limit_s), key=_arm_order_cost, reverse=True)
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    tasks = [(sp, str(a.out)) for sp in specs]
    w = max(1, min(int(a.workers), len(tasks)))
    if w == 1:
        for t in tasks:
            _run_one_worker(t)
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
            list(ex.map(_run_one_worker, tasks))
    receipts = load_diag_receipts(a.out)
    summary = make_summary(receipts, a.arm_set, wall_s=round(time.perf_counter() - t0, 2))
    _atomic_write_json(Path(a.out) / SUMMARY_NAME, summary)
    print(f"C0_DIAG_DONE arm_set={a.arm_set} usable={summary['n_usable']}/{summary['n_expected']} "
          f"r2_cells_mixable={summary['r2_cells_mixable']} q4={summary['q4_rule']['outcome']} wall_s={summary['wall_s']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
