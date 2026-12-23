#!/usr/bin/env python3
"""Coating 2D MPM Stage 3B-0 r3 tool - 7-disk W_ad = 0 baseline, nu-fixed ladder + 48c (DEVELOPMENT_DATA_ONLY).

Registration: docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md v0.4 (first author 12-16, section 10
Q1-Q14 ratified as recommended).  Names (Q12): registration coating_stage3b0_r3_7disk_baseline_20261216_v1,
study_scope STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2, amendment_id G3B0-R3-LA-C2 (on top of G3B0-R2-C1 and GC-1).

What it does
  * Nine registered arms (section 4-1): r2's arm function is called unchanged with r2's own four-phase schedule
    at dt = dt_CFL(c) x nu.  Locked 3A / 3B / pilot / r2 / C-0 files are pinned (0 bytes changed) and wrapped
    read-only: blade projection observer (L-A (b) in-call comparison, positive-step rows, loads), sanitizer
    recorder (pre-sanitize non-finite record, depth 0 only), post-loop input recorders (frozen r2 L581 / L595),
    lock-check recorder (keeps the wrapped cause), core boundary tracker (exception timing).
  * Evaluator (section 6): first separation (cause first), TECH <-> FAIL table, normal-null list, attempt limit,
    exception attribution, gates G3B0-R3-L (L-A) / -NEG / -C (C-2, GC-1 R overlay), verdict
    3B0_R3_PASS / 3B0_R3_HOLD / 3B0_R3_TECH_HOLD (TECH output carries no comparison numbers), hypothetical table
    S1-S10 / L1-L3 (report only), replay keys (record only in this registration).
  * Pre-launch probe rule (section 4-3), s404 geometry strict reproduction (section 4-0), bundle with neutral tar
    metadata and a fixed gzip header time.
Labels on every output: DEVELOPMENT_DATA_ONLY, physics_result False, stage3_go False, three_dimensional_go False,
posthoc_amendment True - "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)".  Launch = first author only.

Tool v2 (12-16, two-window recheck COAT3B0R3-TOOL-RECHECK-1216, ledger R3T-P101 ... R3T-P302, plan
docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md, first author Q1-Q6 as recommended): derived-gap exemptions
scoped to the cause's window / phase / sub-path, counters and row bookkeeping range-checked, observer frame / extra
call errors counted, post-loop exceptions attributed by the failing place, run records checked with or without a
receipt, a repeat FAIL only on complete evidence, attempts / pins / environments checked over the suite (nine-arm
environment change judged by the new runs), the probe bound to the launch's own values, failed accounting never
recorded, bundles verified after packing, confirmed-cause cells reported as 'not computable'.  Registration text,
thresholds, definitions, arms, seeds, dt, steps and the priority order are unchanged.

Tool v2.7 (12-22, two-window verdicts COAT3B0R3-TOOL-V26-1221, ledger R3V6C-* / R3V6A-*, comparison table
docs/reviews/rebuttal_compare_coat3b0r3v26_20261222.md): the worker notes the sha256 of an attempt's records before they
land (AttemptWriter, section 5b) and every path compares the files with it - a record changed after it was written is
TECH-tool; an interruption of the writing is not.  One rule for a run in a new pin before and after the work, P_dwell's
window by phase step, a summary verified with its types and its tool.  Reading rules added while no registered run
exists: docs/reviews/coating_stage3b0_r3_registration_addendum_v27_20261222.md.

Tool v2.8 (12-22, attack review of v2.7, ledger CA27-*, docs/reviews/coating_stage3b0_r3_run_20261216/v28/notes.md): a
submission's guard judges on the accounting it was allowed on (--accounting), a start that could not be recorded leaves
nothing, an arm that never started gets its first run (first_run_refusal), a run after a TECH-tool in the same pin closes
the arm, the summary can be written again from the records (--rewrite-summary), a smoke run refuses the gate seed.

Tool v2.9 (12-22, Codex verdict COAT3B0R3-TOOL-V28-1222, ledger R3V8C-*; docs/reviews/coating_stage3b0_r3_run_20261216/
v29/notes.md) and Antigravity verdict of the same request (R3V8A-*): a worker removes only what it made itself, a partial
archive keeps an attempt without records, a first run stands on whole records of registered arms only (_record_whole), a
number no float holds makes a record unreadable, a damaged record says nothing about the attempts before it.

Tool v2.9.1 (12-22, attack review of v2.9, ledger CA29-*, docs/reviews/coating_stage3b0_r3_run_20261216/v291/notes.md): a
submitted job writes its own number into the marker of its submission before it does anything else, or computes nothing (--mark,
claim_submission); a start refused beside an arm that is just starting looks again; a failed start leaves no empty folder.
Tool v2.9.3 (12-23, v293/notes.md): an attempt folder carries its owner's mark (R3V9C-P102), a cut run line is refused (R3V9A-P201)."""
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
import ast
import calendar
import concurrent.futures
import contextlib
import errno
import gzip
import hashlib
import inspect
import io
import json
import keyword
import math
import platform
import re
import shutil
import signal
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
import coating_mpm_stage3b0_c0_diag as c0d  # noqa: E402

# ---------------------------------------------------------------------------
# 0. Identity, labels, constants (registration Q12)
# ---------------------------------------------------------------------------

REGISTRATION = "coating_stage3b0_r3_7disk_baseline_20261216_v1"
STUDY_SCOPE = "STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2"
AMENDMENT_ID = "G3B0-R3-LA-C2"
PRIOR_AMENDMENTS = ("G3B0-R2-C1", "GC-1")
SMOKE_REGISTRATION = "coating_stage3b0_r3_smoke_20261216"
SMOKE_STUDY_SCOPE = "STAGE3B0_R3_SMOKE_NOT_A_CELL"
REG_DOC = "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
DRIVER_REL = "scripts/coating_mpm_stage3b0_r3.py"
C0_DRIVER_REL = "scripts/coating_mpm_stage3b0_c0_diag.py"
CORE_FILE_REL = "scripts/coating_mpm_stage3b.py"
R2_FILE_REL = "scripts/coating_mpm_stage3b_r2.py"
GEOM_S404_REL = "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json"
RECEIPT_SCHEMA = "coating_stage3b0_r3_arm_receipt_v2"
RUN_RECORD_SCHEMA = "coating_stage3b0_r3_run_record_v2"   # v2.7: + earlier_job_states
SUMMARY_SCHEMA = "coating_stage3b0_r3_summary_v2"
PROBE_SCHEMA = "coating_stage3b0_r3_probe_v1"
ARM_PREFIX = "S3B0R3_"
RECEIPT_NAME = "arm_receipt.json"
RUN_RECORD_NAME = "run_record.json"
SUMMARY_NAME = "r3_summary.json"
PROBE_NAME = "r3_probe.json"
ACCOUNTING_NAME = "job_accounting.txt"
ACCOUNTING_HISTORY_NAME = "job_accounting_history.txt"   # v2.7 (R3V6C-P107): what later status rounds replaced (never read)
ATTEMPT_DIR_RE = re.compile(r"^attempt_([1-9][0-9]{0,2})\Z")   # v2.1 (R3PA-P301): \Z, not $ (no final line break)
# v2.7 (section 5b): the write-time hashes of an attempt's two records, in <arm>/attempt_<n>.record_hashes.json
RECORD_HASHES_HEAD = {"schema": "coating_stage3b0_r3_record_hashes_v1", "label": cm.LABEL, "physics_result": False}
RECORD_HASHES_SUFFIX = ".record_hashes.json"
ATTEMPT_HASHES_RE = re.compile(r"^attempt_([1-9][0-9]{0,2})\.record_hashes\.json\Z")
BOUND_RECORDS = (RECEIPT_NAME, RUN_RECORD_NAME)
# v2.9 (R3V8C-P102): what an archive holds for an attempt folder without any record; no reader of an attempt opens it
NO_RECORD_NAME = "no_record.txt"
NO_RECORD_TEXT = b"this attempt folder held no record when the archive was made\n"
WRITE_RESERVE_BYTES = 262144   # disk space held while an arm runs, given back before its records are written (a receipt of
#                                C-0's size is about 60 kB)

POSTHOC_NOTE = (
    "r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정) · v2.3 → r2 → r3 · "
    "결과 전 시험 = 코팅 경로에서 계산된 적 없는 시드 s404 의 칸"
)
SMOKE_NOTE = "연기 시험 · 판정 무관 (짧은 실행 · 등록 팔 아님 · 칸 아님)"

LABELS: dict[str, Any] = {
    "label": cm.LABEL,
    "physics_result": False,
    "stage3_go": False,
    "three_dimensional_go": False,
    "posthoc_amendment": True,
    "amendment_id": AMENDMENT_ID,
    "prior_amendments": list(PRIOR_AMENDMENTS),
    "design_decision_note": cm.DESIGN_DECISION_NOTE,
    "posthoc_note": POSTHOC_NOTE,
    "registration_doc": REG_DOC,
}

VERDICT_PASS = "3B0_R3_PASS"
VERDICT_HOLD = "3B0_R3_HOLD"
VERDICT_TECH = "3B0_R3_TECH_HOLD"
REASON_CODES = ("GATE_FAIL_L", "GATE_FAIL_NEG", "GATE_FAIL_C", "TECH_ARM", "TECH_TOOL", "TECH_RESOURCE")
CLASS_OK = "OK"
CLASS_FAIL = "FAIL"
CLASS_TECH_ARM = "TECH_ARM"
CLASS_TECH_RESOURCE = "TECH_RESOURCE"
CLASS_TECH_TOOL = "TECH_TOOL"
TECH_CLASSES = (CLASS_TECH_TOOL, CLASS_TECH_RESOURCE, CLASS_TECH_ARM)

BOUNDARY_EPS = r2.BOUNDARY_EPS
LA_A_REL = 1e-12
LA_B_REL = 1e-12
SEVEN_U_REF = 7.0 * cm.U_REF
GA_FRAC = 0.05
R_MIN = {"P_bar_W": 1.677, "P_dwell": 0.843}
R_MAX_F3 = {"P_bar_W": 4.108, "P_dwell": cm.GC_R_GRID[1]}
S10_GA_FRAC = 0.05 / 1.5
LOADS = ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch")
NONZERO_FIELDS = ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "L_c_jn_corrected_total")
DEFAULT_LIMIT_S = 128700.0              # 35.75 h: each arm stops itself inside the 36 h job (receipt TIME_LIMIT)
POS_ROW_CAP = 10000
VIOL_ROW_CAP = 1000
NONFINITE_CAP = 5000
POSTLOOP_SCAN_CAP = 20
CORE_FUNC_NAME = "_run_multifield_7disk_core"
CORE_BLADE_LINE = 1364
COMPLETE_STATUSES = ("COMPLETE", "COMPLETE_ALL_EXITED")
EARLY_EXIT_STATUSES = ("DOMAIN_EXIT_PINCH", "DOMAIN_EXIT_DWELL")
# v2.7: STORAGE = the arm ended but the file system refused its receipt (disk full, quota, input / output error)
RUN_CAUSES = ("STARTED", "NORMAL", "TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL", "EXCEPTION", "STORAGE")
RESOURCE_CAUSES = ("TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL", "STORAGE")
ACCOUNTING_RESOURCE_STATES = ("TIMEOUT", "CANCELLED", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE")
JOB_END_STATES = ("COMPLETED", "FAILED", *ACCOUNTING_RESOURCE_STATES)   # v2.8: the job does nothing more (runner: submission_over)
GATE_SEED = 404   # s404, the gate arms' seed: no coating path may run it before them (registration L98), a smoke run least of all
NEUTRAL_MTIME = calendar.timegm((2026, 12, 16, 0, 0, 0))
# v2 constants (R3T-P1xx): attempt folder range for --run, the probe steps the launch rule is fixed at, record forms.
ATTEMPT_MAX = 9
START_WAIT_S, START_LOOK_S = 120.0, 2.0   # v2.9.1 (CA29-04): how long, and how often, a refused start looks again (_just_starting)
PROBE_STEPS_REG = 200
NONFINITE_KINDS = ("nan", "+inf", "-inf")
NONFINITE_REASONS = ("NONFINITE_AT_RETURN", "NONFINITE_STEP_VALUE", "NONFINITE_OBSERVER")
EXTRA_FAIL_CAP = 1000
COUNTER_CAP = 10 ** 12
ENV_KEY_FIELDS = ("python_version", "numpy_version", "blas_name", "blas_version", "blas_core", "cpu_model")
SOFTWARE_KEY_FIELDS = ("python_version", "numpy_version", "blas_name", "blas_version")
RUN_RECORD_KEYS = ("schema", "label", "physics_result", "arm_id", "attempt", "input_pin", "cause", "exception", "env_key",
                   "job_id", "env_change_reason", "earlier_job_states")
PINCH_DERIVED_LOADS = ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "I_pinch")
DWELL_DERIVED_FIELDS = ("P_dwell", "dwell_second_half_diag")
# v2.1 (R3PA-P301): the four patterns end at \Z - "$" also matched before a final line break ("123\n")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}\Z")
_JOB_ID_RE = re.compile(r"^[0-9]{1,12}\Z")
_REASON_RE = re.compile(r"^[A-Za-z0-9_.-]{1,80}\Z")
_SITE_RE = re.compile(r"^(step|core_return|r2_return|observer|other:\w{1,80})\Z")
EXCEPTION_TIMINGS = ("IN_STEP", "PRE_STEP", "POST_LOOP")   # v2.4 bundle 2: the arm runner's three exception places

# Registration section 4-1 (dt = dt_CFL(c) x nu; nu is a power of two, so the product is exact).
ARMS: tuple[dict[str, Any], ...] = (
    {"tag": "R1", "arm_id": "S3B0R3_C18_MU50_DT36_S404", "role": "C_P_dwell_ladder_1_time_pair_18_base_L_nonzero", "cells": 18, "seed": 404, "nu": Fraction(1, 2)},
    {"tag": "R2", "arm_id": "S3B0R3_C24_MU50_DT24H_S404", "role": "C_P_bar_W_ladder_1_P_dwell_ladder_2_time_pair_24_base", "cells": 24, "seed": 404, "nu": Fraction(1, 2)},
    {"tag": "R3", "arm_id": "S3B0R3_C36_MU50_DT36H_S404", "role": "C_P_bar_W_ladder_2_P_dwell_ladder_3_time_pair_36_base", "cells": 36, "seed": 404, "nu": Fraction(1, 2)},
    {"tag": "R4", "arm_id": "S3B0R3_C18_MU50_DT36H_S404", "role": "C_time_pair_18_fine", "cells": 18, "seed": 404, "nu": Fraction(1, 4)},
    {"tag": "R5", "arm_id": "S3B0R3_C24_MU50_DT24Q_S404", "role": "C_time_pair_24_fine", "cells": 24, "seed": 404, "nu": Fraction(1, 4)},
    {"tag": "R6", "arm_id": "S3B0R3_C36_MU50_DT36Q_S404", "role": "C_time_pair_36_fine", "cells": 36, "seed": 404, "nu": Fraction(1, 4)},
    {"tag": "R7", "arm_id": "S3B0R3_C36_MU50_DT36H_S202", "role": "NEG_replay_r2_S3B0R2_C36_MU50_DT36H_S202", "cells": 36, "seed": 202, "nu": Fraction(1, 2)},
    {"tag": "R8", "arm_id": "S3B0R3_C36_MU50_DT36H_S101", "role": "NEG_replay_C0D_D7_pinch_dwell", "cells": 36, "seed": 101, "nu": Fraction(1, 2)},
    {"tag": "R9", "arm_id": "S3B0R3_C48_MU50_DT48H_S404", "role": "C2_P_bar_W_ladder_3", "cells": 48, "seed": 404, "nu": Fraction(1, 2)},
)
PLAN_STEPS: dict[str, int] = {
    "R1": 52660, "R2": 70213, "R3": 105319, "R4": 105319, "R5": 140425, "R6": 210635, "R7": 105319, "R8": 105319, "R9": 140425,
}
NEG_TAGS = ("R7", "R8")

# Frozen runtime files (0 bytes changed): C-0's pins + the C-0 driver (imported) + the s404 geometry record (--check).
FROZEN_PINS: dict[str, str] = {
    **c0d.FROZEN_PINS,
    C0_DRIVER_REL: "d3bd6cedc796262d6ee365cca4f9ed2395be06b94a62eb4ff159510a667a83df",
    GEOM_S404_REL: "ec23b080cfdfc30c67b8e1953dc7e6e6c5c59df31918ae4d9064befac0aaa6a2",
}
# 'Locked core' (registration section 6-4 exception attribution, first author Q4 12-16 = the 15 frozen runtime modules:
# the registration's four 3A / 3B / pilot / r2 + the frozen modules they import), written out (R3T-P203); cmd_check
# confirms it equals the Python files of C-0's frozen pins.
LOCKED_CORE_FILES = frozenset({
    "scripts/coating_mpm_stage3a.py",
    "scripts/coating_mpm_stage3b.py",
    "scripts/coating_mpm_impact_pilot.py",
    "scripts/coating_mpm_stage3b_r2.py",
    "scripts/coating_mpm_cluster_pilot.py",
    "scripts/coating_mpm_cluster_stage2b.py",
    "scripts/coating_mpm_cluster_stage2c.py",
    "scripts/suyoung_u6_first_dev.py",
    "scripts/dem_suyoung_sf2d_dev.py",
    "scripts/suyoung_multicontact_dev.py",
    "scripts/suyoung_u6b_dev.py",
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py",
    "docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py",
})
R2_POSTLOOP_FIELD_LINES = {593: "u_el_release_start_per_disk", 594: "L_c_theta_total", 611: "L_c_jn_per_disk", 612: "L_c_jn_total"}

# Replay references (section 6-4): read by sha256 pin only, never a gate input.
REPLAY_REFS: dict[str, tuple[str, str]] = {
    "R7": ("docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json",
           "fffdd0ad139c762dbd53df94c43cbbc3194ad072bbfdaabfe62b4445bb76a699"),
    "R8": ("docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json",
           "8024d0543fee122924762ed5b93b59bf23c3d5c68fa50ed81e1576f590362ca8"),
}
REPLAY_EXCLUDE = frozenset({"elapsed_s", "ms_per_step", "arm_id", "registration", "study_scope"})
REPLAY_R8_FIELDS = ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch", "pinched_disk_ids_dwell_end",
                    "n_pinched_dwell_end", "L_c_jn_corrected_total", "theta_react_dwell_end_deg", "dwell_second_half_diag")

# Pre-launch probe rule (section 4-3), C-0 measured values (exact floats of the repo receipts).
C0_ARM_MS: dict[str, float] = {
    "D0": 123.87975058513817, "D1": 138.3551714148407, "D2": 176.92969382061642, "D3": 287.36807999462997,
    "D4": 521.3165206008318, "D5": 124.03603425797311, "D6": 207.70807099847195, "D7": 318.228900059068,
}
C0_PROBE_MS: dict[int, float] = {36: 251.55828224960715, 48: 453.89964228030294}
PROBE_ARM_MAP: dict[str, tuple[str, ...]] = {
    "R1": ("D0", "D5"), "R2": ("D6",), "R3": ("D7",), "R4": ("D1",), "R5": ("D2",), "R6": ("D3",), "R7": ("D7",),
    "R8": ("D7",), "R9": ("D4",),
}
PRELAUNCH_SAFETY = 1.5
ARM_SELF_STOP_H = 35.75
PROBE_SEED = 202
R3_WORKERS = 9
MEM_FRACTION = 0.8
PROBE_STEPS_DEFAULT = 200
PRELAUNCH_RULE = (
    "probe = 36c · 48c 를 따로 한 프로세스씩 · 시드 s202 · ν = 1/2 dt · 날을 클러스터 꼭대기에서 · 접촉 활성 · r3 관측기 포함 · N 걸음. "
    "팔마다 예측 = (같은 격자 · 같은 ν 의 C-0 실측 걸음당 · 둘이면 큰 쪽) × (새 probe 걸음당 ÷ C-0 probe 걸음당 · R9 = 48c · 나머지 = 36c) "
    "× r3 네 단계 걸음. 발사 ⇔ 아홉 팔 모두 예측 × 1.5 ≤ 35.75 h ∧ rss48 + (워커 − 1) × rss36 ≤ 0.8 × 잡 메모리 ∧ probe 정상 "
    "(상태 · 걸음 수 · 시간 일관 · 접촉 · RSS · 관측기 교차 검사 · 기계 열쇠). probe 는 한 번만 · 못 넘으면 1저자."
)

# v2.2 (N4): \Z, not $ - '$' also matches before a final line break ('domain_exit_info\n' is not the normal null)
_NORMAL_NULL_RE = (
    re.compile(r"^domain_exit_info\Z"),
    re.compile(r"^adhesion\.(T_coh|T_coh_over_dt_eff)\Z"),
    re.compile(r"^per_disk_separation\[\*\]\.(separation_step|separation_phase|separation_time|separation_com_v|separation_ke|exit_step|exit_phase)\Z"),
    re.compile(r"^(L_c_theta_over_L_c_jn|ke_over_e_tot_release_start|Lambda_jn|Lambda_theta)\Z"),
    re.compile(r"^(ke_over_e_tot_pinched_release_start|Lambda_jn_pinched_el|Lambda_theta_pinched_el)\Z"),
)
EARLY_STOP_DERIVED_NULL = frozenset({
    "P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "ke_release_start_sum_consistent",
    "ke_over_e_tot_release_start", "Lambda_jn", "Lambda_theta", "L_c_theta_over_L_c_jn",
    "ke_over_e_tot_pinched_release_start", "Lambda_jn_pinched_el", "Lambda_theta_pinched_el",
})
C_FIELDS = frozenset({"P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch", "L_c_jn_corrected_total",
                      "n_pinched_dwell_end", "pinched_disk_ids_dwell_end", "L_c_jn_corrected_per_disk"})
NEG_FIELDS = frozenset({"n_attached", "n_separated", "n_domain_exit", "per_disk_tail_am_jn_max", "bar_theta_react_total_deg",
                        "per_disk_categories"})
KE_FLAG_OPERANDS = ("ke_apic_release_start_per_disk", "ke_release_start_cluster")
GL_FAIL_CODES = frozenset({
    "max_w_b_nonpositive", "max_Pi_exceeds_1pct_max_w_b",
    "max_identity_rel_residual_negative", "max_identity_rel_residual_gt_1e-12",
    "max_registered_identity_rel_residual_negative", "max_registered_identity_rel_residual_gt_1e-12",
    "max_registered_step_identity_rel_residual_negative", "max_registered_step_identity_rel_residual_gt_1e-12",
    "max_registered_cum_identity_rel_residual_negative", "max_registered_cum_identity_rel_residual_gt_1e-12",
    "max_registered_identity_rel_residual_inconsistent_with_step_cum",
    "cum_D_xfer_negative", "cum_D_pl_negative", "cum_D_coh_negative", "cum_D_coh_nonzero_at_wad0", "cum_E_exit_negative",
})
CONSISTENCY_KEYS = (
    "dt_matches_phase",
    "blade_velocity_matches_phase",
    "calls_match_expected",
    "blade_steps_match_r2_diag",
    "P_bar_W_bit_equal",
    "P_bar_W_half_bit_equal",
    "P_bar_W_double_bit_equal",
    "P_dwell_bit_equal",
    "I_pinch_bit_equal",
    "sum_pos_blade_bit_equal",
    "calls_by_phase_match_expected",
    "e_scale_matches_ledger",
    "positive_rows_consistent",
)

_PINCH_FIELDS = ("n_distinct_am_dir_dwell_end_per_disk", "L_c_jn_corrected_per_disk", "u_el_release_start_per_disk",
                 "ke_apic_release_start_per_disk", "L_c_theta_total", "w_ad", "pinched_disk_ids_dwell_end", "n_pinched_dwell_end",
                 "u_el_total_release_start_cluster", "u_el_pinched_release_start", "ke_pinched_release_start")
_TOOL = "TOOL"
_FAIL_L = "FAIL_L"
_FAIL_L_IF_FINITE = "FAIL_L_IF_FINITE"
_C_NONZERO = "C_NONZERO"
_KE_FLAG = "KE_FLAG"
# Frozen r2 receipt-verifier codes -> (fields read, class).  Anything else = TECH-tool ("표에 없는 사유").
# v2 (R3T-P101, agy P1-04c / d): fields are SUB-PATHS (adhesion.enabled, blade_projection_diag.<phase>, ...), so a
# non-finite value at one sub-path never excuses a code that reads a different sub-path of the same top-level key.
# '{g}' in a field is replaced by the code's first group.
R2_CODE_TABLE: tuple[tuple[re.Pattern[str], tuple[str, ...] | None, str], ...] = tuple(
    (re.compile(p), f, c) for p, f, c in (
        (r"^(I_pinch|P_bar_W|P_bar_W_half|P_bar_W_double|P_dwell)_missing_or_invalid$", None, _C_NONZERO),
        (r"^min_j_bn_invalid$", ("min_j_bn",), _FAIL_L_IF_FINITE),
        (r"^min_am_jn_node_invalid$", ("min_am_jn_node", "min_am_jn_node_raw"), _FAIL_L_IF_FINITE),
        (r"^cum_D_coh_nonzero_on_wad0$", ("adhesion.cum_D_coh", "ledger_summary.cum_D_coh"), _FAIL_L),
        (r"^ke_release_start_sum_consistent_not_true$", ("ke_release_start_sum_consistent",), _KE_FLAG),
        (r"^arm_id:", ("arm_id",), _TOOL),
        (r"^registration:", ("registration",), _TOOL),
        (r"^study_scope:", ("study_scope",), _TOOL),
        (r"^label:", ("label",), _TOOL),
        (r"^design_decision_note_mismatch$", ("design_decision_note",), _TOOL),
        (r"^posthoc_amendment_marker_invalid$", ("posthoc_amendment", "amendment_id"), _TOOL),
        (r"^scope_flag_\w+_not_false$", ("physics_result", "stage3_go", "three_dimensional_go"), _TOOL),
        (r"^se_se_normal_mode:", ("se_se_normal_mode",), _TOOL),
        (r"^(y_blade0|y_b_end_r2|y_rel_end_r2)_mismatch$", ("y_blade0", "y_b_end_r2", "y_rel_end_r2"), _TOOL),
        (r"^status:", ("status",), _TOOL),
        (r"^pinch_dwell_not_completed$", ("pinch_dwell_completed",), _TOOL),
        (r"^steps_done:", ("steps_done",), _TOOL),
        (r"^sim_time_mismatch:", ("sim_time",), _TOOL),
        (r"^tail_window_steps_mismatch:", ("tail_window_steps",), _TOOL),
        (r"^cells:", ("cells",), _TOOL),
        (r"^grid:", ("grid",), _TOOL),
        (r"^h_mismatch_or_nonfinite$", ("h",), _TOOL),
        (r"^max_abs_y_blade_err_dwell_nonzero$", ("max_abs_y_blade_err_dwell",), _TOOL),
        (r"^seed:", ("seed",), _TOOL),
        (r"^mu_mismatch_or_nonfinite$", ("mu",), _TOOL),
        (r"^w_ad_mismatch_or_nonfinite$", ("w_ad",), _TOOL),
        (r"^sigma_c_mismatch_or_nonfinite$", ("sigma_c",), _TOOL),
        (r"^contact_mode_invalid$", ("contact_mode",), _TOOL),
        (r"^dt_nominal_mismatch_or_nonfinite$", ("dt_nominal",), _TOOL),
        (r"^dt_eff_mismatch_or_nonfinite$", ("dt_eff",), _TOOL),
        (r"^adhesion_enabled_mismatch:", ("adhesion.enabled",), _TOOL),
        (r"^n_sub:", ("adhesion.n_sub",), _TOOL),
        (r"^T_coh_over_dt_eff_lt_20$", ("adhesion.T_coh_over_dt_eff",), _TOOL),
        (r"^adhesion_cum_D_coh_missing_or_invalid$", ("adhesion.cum_D_coh",), _TOOL),
        (r"^cum_D_coh_adhesion_ledger_mismatch$", ("adhesion.cum_D_coh", "ledger_summary.cum_D_coh"), _TOOL),
        (r"^adhesion_(w_ad|w_star)_mismatch$", ("adhesion.{g}",), _TOOL),
        (r"^adhesion_(cum_D_coh_per_disk)_(invalid|nonzero_on_wad0)$", ("adhesion.{g}",), _TOOL),
        (r"^adhesion_(active_coh_particles_max|ruptured_particles_end|max_E_coh|cum_e_coh_exit)_invalid$", ("adhesion.{g}",), _TOOL),
        (r"^adhesion_\w+$", (), _TOOL),   # fallback: an unlisted adhesion code is never excused (agy P1-04d)
        (r"^bar_theta_react_total_deg_missing$", ("bar_theta_react_total_deg",), _TOOL),
        (r"^bar_theta_(\w+)_out_of_range$", ("bar_theta_react_total_deg.{g}",), _TOOL),
        (r"^3cat_count_or_labels_invalid$", ("n_attached", "n_separated", "n_domain_exit", "per_disk_categories"), _TOOL),
        (r"^status_all_exited_mismatch$", ("status", "n_domain_exit"), _TOOL),
        (r"^exited_disks_keys_mismatch$", ("exited_disks", "per_disk_categories"), _TOOL),
        (r"^exited_disk_(\w+?)_(not_dict|id_mismatch|com_v_invalid|phase_invalid|step_out_of_phase_bounds|time_mismatch_for_step"
         r"|nonfinite_energy|negative_energy|apic_sum_mismatch|delta_e_mismatch)$", ("exited_disks.{g}",), _TOOL),
        (r"^exited_disk_\d+_", (), _TOOL),
        (r"^cum_E_exit_sum_mismatch$", ("ledger_summary.cum_E_exit", "exited_disks"), _TOOL),
        (r"^per_disk_separation_(\d+)_", ("per_disk_separation[{g}]", "exited_disks"), _TOOL),
        (r"^per_disk_separation_", (), _TOOL),
        (r"^n_unobserved_missing_or_nonzero$", ("n_unobserved",), _TOOL),
        (r"^tail_active_coh_nonzero_on_wad0$", ("per_disk_tail_active_coh_max",), _TOOL),
        (r"^tail_classifier_mismatch_disk_(\d+)", ("per_disk_tail_am_jn_max[{g}]", "per_disk_tail_active_coh_max[{g}]",
                                                    "per_disk_categories[{g}]"), _TOOL),
        (r"^L_c_theta_total_invalid$", ("L_c_theta_total",), _TOOL),
        (r"^theta_react_dwell_end_deg_(missing|eps_invalid)$", ("theta_react_dwell_end_deg",), _TOOL),
        (r"^L_c_theta_total_mismatch_theta_dwell_end$", ("L_c_theta_total", "theta_react_dwell_end_deg"), _TOOL),
        (r"^ke_release_start_cluster_invalid$", ("ke_release_start_cluster",), _TOOL),
        (r"^e_tot_release_start_cluster_invalid$", ("e_tot_release_start_cluster",), _TOOL),
        (r"^ke_per_disk_sum_mismatch_cluster_ke$", KE_FLAG_OPERANDS, _TOOL),
        (r"^L_c_jn_per_disk_raw_mismatch_disk_(\d+)$", ("L_c_jn_per_disk[{g}]", "L_c_jn_per_disk_raw[{g}]"), _TOOL),
        (r"^(?:n_dir_gt_n_pos|n_pos_n_dir_zero_contradiction|raw_nonzero_with_zero_nodes|corrected_nonzero_with_lt2_dirs"
         r"|corrected_nonpos_with_ge2_dirs)_disk_(\d+)",
         ("n_pos_am_nodes_dwell_end_per_disk[{g}]", "n_distinct_am_dir_dwell_end_per_disk[{g}]", "L_c_jn_per_disk_raw[{g}]",
          "L_c_jn_corrected_per_disk[{g}]"), _TOOL),
        (r"^L_c_jn_total_(raw_)?mismatch$", ("L_c_jn_total", "L_c_jn_total_raw", "L_c_jn_per_disk_raw", "L_c_jn_per_disk"), _TOOL),
        (r"^L_c_jn_corrected_total_mismatch$", ("L_c_jn_corrected_total", "L_c_jn_corrected_per_disk"), _TOOL),
        (r"^pinched_subset_recompute_failed$", _PINCH_FIELDS, _TOOL),
        (r"^(pinched_disk_ids_dwell_end|n_pinched_dwell_end)_mismatch$", _PINCH_FIELDS, _TOOL),
        (r"^(u_el_total_release_start_cluster|u_el_pinched_release_start|ke_pinched_release_start)_mismatch$", _PINCH_FIELDS, _TOOL),
        (r"^e_tot_release_start_cluster_mismatch$", ("e_tot_release_start_cluster", *KE_FLAG_OPERANDS, "u_el_release_start_per_disk"), _TOOL),
        (r"^(ke_over_e_tot_release_start|Lambda_jn|Lambda_theta)_(missing|expected_none|mismatch)$",
         ("ke_over_e_tot_release_start", "Lambda_jn", "Lambda_theta", "e_tot_release_start_cluster", "ke_release_start_cluster",
          "L_c_jn_per_disk_raw", "L_c_theta_total"), _TOOL),
        (r"^(ke_over_e_tot_pinched_release_start|Lambda_jn_pinched_el|Lambda_theta_pinched_el)_(expected_none|mismatch)$",
         (*_PINCH_FIELDS, "ke_over_e_tot_pinched_release_start", "Lambda_jn_pinched_el", "Lambda_theta_pinched_el"), _TOOL),
        (r"^(\w+)_sum_(nonfinite|overflow)$", None, _TOOL),
        (r"^(\w+)_invalid_len$", None, _TOOL),
        (r"^(\w+)_invalid_entry$", None, _TOOL),
        (r"^blade_projection_diag_missing$", ("blade_projection_diag",), _TOOL),
        (r"^blade_projection_diag_(PINCH|DWELL|RELEASE|HOLD_FREE)_", ("blade_projection_diag.{g}",), _TOOL),
        (r"^blade_projection_diag_hold_free_", ("blade_projection_diag.HOLD_FREE", "blade_projection_diag.n_hold_free_jbn_pos",
                                                "blade_projection_diag.max_hold_free_jbn"), _TOOL),
        (r"^blade_projection_diag", (), _TOOL),
        (r"^dwell_second_half_diag_", ("dwell_second_half_diag", "blade_projection_diag.DWELL", "P_dwell"), _TOOL),
        (r"^P_dwell_mismatch_dwell_second_half_jbn_sum$", ("P_dwell", "dwell_second_half_diag", "blade_projection_diag.DWELL"), _TOOL),
        (r"^P_dwell_", ("P_dwell", "blade_projection_diag.DWELL"), _TOOL),
        (r"^I_pinch_", ("I_pinch", "blade_projection_diag.PINCH"), _TOOL),
        (r"^P_bar_W_inconsistent_with_", ("P_bar_W", "P_bar_W_half", "P_bar_W_double"), _TOOL),
        (r"^(P_bar_W_half|P_bar_W_double|P_bar_W)_(?:nonzero_with_zero_pinch_blade_impulse|exceeds_blade_impulse_upper_bound"
         r"|mismatch_single_pinch_impulse)$", ("{g}", "blade_projection_diag.PINCH"), _TOOL),
        (r"^(P_bar_W|P_bar_W_half|P_bar_W_double)_", ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "blade_projection_diag.PINCH"), _TOOL),
    )
)

# Hygiene: generic patterns only (real names live outside the repository - SELF-232); reuse the frozen C-0 scanner.
hygiene_scan_text = c0d.hygiene_scan_text
hygiene_scan_dir = c0d.hygiene_scan_dir
runtime_identity = c0d.runtime_identity
load_denylist = c0d.load_denylist


class TerminationSignal(BaseException):
    """Raised in a worker when the scheduler sends SIGTERM (cause SIGNAL in the run record)."""


# ---------------------------------------------------------------------------
# 1. Small helpers
# ---------------------------------------------------------------------------

def _fin(v: Any) -> float | None:
    return s3b._safe_finite_float(v)


def _int(v: Any) -> int | None:
    return s3b._safe_exact_int(v)


def _is_num(v: Any) -> bool:
    return isinstance(v, (int, float, np.integer, np.floating)) and not isinstance(v, bool)


def _is_hex64(v: Any) -> bool:
    return isinstance(v, str) and bool(_HEX64_RE.match(v))


def _counter(v: Any, hi: int | None = None) -> int | None:
    """A recorded counter: a native int (not bool), 0 <= v <= hi (R3T-P102).  None = invalid."""
    if type(v) is not int or v < 0 or v > COUNTER_CAP:
        return None
    if hi is not None and v > hi:
        return None
    return v


def _path_hits(field: str, paths: Any) -> bool:
    """True when a recorded path is `field` itself or below it (field.x, field[i])."""
    f = str(field)
    return any(p == f or p.startswith(f + ".") or p.startswith(f + "[") for p in paths)


def _jdump(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, default=str)


def env_key_wellformed(k: Any) -> bool:
    """The six key fields present (values may be null: an incomplete key is a record state, not a defect)."""
    return isinstance(k, dict) and set(k) == set(ENV_KEY_FIELDS)


def env_key_fields_wellformed(k: Any) -> bool:
    """v2.4 (R3V23-P202): the recorded key fields that reach a set or a dict (the software key: Python · NumPy · BLAS
    name = a string or null, the BLAS version = a list of strings or null) have their written form first.  BLAS core
    and CPU model never reach a set or a dict (compared as JSON text); their types for repeat evidence are R3V23-P104's
    place (env_key_wellformed / _key_complete), not this check.  A key that is not a table is not judged here
    (software_key() is None; the record-form rules decide)."""
    if not isinstance(k, dict):
        return True
    for f in SOFTWARE_KEY_FIELDS:
        v = k.get(f)
        if v is None:
            continue
        if f == "blas_version":
            if not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
                return False
        elif not isinstance(v, str):
            return False
    return True


def env_key_problems(k: Any) -> list[str]:
    """v2.4 (R3V23-Q701, ratified Q4): the six key fields (Python · NumPy · BLAS name · BLAS version · BLAS core · CPU
    model) that are missing, empty, unrecorded ('미기록') or of another type, in ENV_KEY_FIELDS order - the pre-launch
    stop line of --check (only a complete key lets a same-environment rerun, a replay check or a deterministic FAIL
    stand on the six fields)."""
    if not isinstance(k, dict):
        return list(ENV_KEY_FIELDS)
    bad: list[str] = []
    for f in ENV_KEY_FIELDS:
        v = k.get(f)
        if f == "blas_version":
            ok = isinstance(v, list) and bool(v) and all(isinstance(x, str) and x.strip() and "미기록" not in x for x in v)
        else:
            ok = isinstance(v, str) and bool(v.strip()) and "미기록" not in v
        if not ok:
            bad.append(f)
    return bad


def software_key(k: Any) -> tuple[Any, ...] | None:
    """Software part of the environment key (Python · NumPy · BLAS name · version) - the environment-change axis.
    v2.4 (R3V23-P202): None for a key whose software fields are not of their form (never an unhashable tuple)."""
    if not isinstance(k, dict) or not env_key_fields_wellformed(k):
        return None
    out = []
    for f in SOFTWARE_KEY_FIELDS:
        v = k.get(f)
        out.append(tuple(v) if isinstance(v, list) else v)
    return tuple(out)


def software_key_complete(sk: Any) -> bool:
    """v2.5 (R3RC4-P102): the tool's own key rule (env_key_problems, the --check stop line) on the four software
    fields - each a non-empty recorded string, the BLAS version a non-empty list of them; a blank, '미기록', missing or
    other-typed field is not a complete key (v2.4 took '   ' and '미기록')."""
    if not isinstance(sk, tuple) or len(sk) != len(SOFTWARE_KEY_FIELDS):
        return False
    k = {f: (list(v) if isinstance(v, tuple) else v) for f, v in zip(SOFTWARE_KEY_FIELDS, sk)}
    return not set(env_key_problems(k)) & set(SOFTWARE_KEY_FIELDS)


def software_key_norm(sk: Any) -> Any:
    """v2.5 (R3RC4-P102): the software key with every whitespace character removed from its strings (the BLAS version
    part by part).  Keys equal after this are the same environment: blanks are never part of a version or a name."""
    if isinstance(sk, tuple):
        return tuple(software_key_norm(v) for v in sk)
    return "".join(sk.split()) if isinstance(sk, str) else sk


def dwell_window_first_step(n_dwell: int) -> int:
    """First DWELL phase step inside the second-half mean (observer dwell_ps[n // 2:] = frozen r2 second half)."""
    return int(n_dwell) // 2 + 1


def _bit_eq(a: Any, b: Any) -> bool:
    if a is None and b is None:
        return True
    fa, fb = _fin(a), _fin(b)
    if fa is None or fb is None:
        return False
    return fa.hex() == fb.hex()


def _kind(v: float) -> str:
    if v != v:
        return "nan"
    return "+inf" if v > 0 else "-inf"


def _sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def _json_bytes(obj: Any) -> bytes:
    """The text form of every JSON file this tool writes."""
    return (json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")


def _atomic_write_bytes(path: Path, data: bytes) -> None:
    """The whole file or nothing under its name: the bytes go to a temporary file beside it, reach the storage (v2.7:
    fsync - a delayed 'no space left' is reported here, not after the rename), then take the name."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = _temporary(path)
    try:
        with open(tmp, "wb") as fh:
            fh.write(data)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError as exc:
                if exc.errno not in (errno.EINVAL, errno.ENOTSUP):   # a file system without fsync
                    raise
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink()
        raise


def _atomic_write_json(path: Path, obj: Any) -> None:
    _atomic_write_bytes(path, _json_bytes(obj))


def _json_float(text: str) -> float:
    v = float(text)
    if not math.isfinite(v):
        raise ValueError("a number outside the range of a float")
    return v


def _json_int(text: str) -> int:
    v = int(text)
    if not -(2 ** 63) <= v < 2 ** 63:
        raise ValueError("a whole number of more than 64 bits")
    return v


def _load_json_strict(path: Path) -> Any:
    return _loads_json_strict(Path(path).read_bytes())


def _loads_json_strict(data: bytes) -> Any:
    """Strict reading of bytes already read: no duplicate key, no NaN / Infinity; v2.9 (R3V8C-P201): also no number that
    is written in digits and reads as infinity (1e400), and none no 64-bit counter holds - no writer here gives one."""
    return json.loads(data.decode("utf-8"), object_pairs_hook=r2._reject_dup_keys, parse_constant=r2._reject_nonfinite_json,
                      parse_float=_json_float, parse_int=_json_int)


def _bytes_or_none(path: Path) -> bytes | None:
    """The file's bytes; None = no such file.  A file that is there but cannot be read gives no bytes: never the noted
    ones (L342 '읽을 수 없음' = TECH-tool), and no traceback instead of a verdict."""
    try:
        return Path(path).read_bytes()
    except (FileNotFoundError, NotADirectoryError, IsADirectoryError):
        return None
    except OSError:
        return b""


def _canon_sha(obj: Any) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _norm_path(p: str) -> str:
    return re.sub(r"\[\d+\]", "[*]", str(p))


def _top(p: str) -> str:
    return re.split(r"[.\[]", str(p), maxsplit=1)[0]


def repo_rel(filename: Any) -> str | None:
    try:
        p = Path(str(filename))
        if not p.is_absolute():
            return None
        return p.resolve().relative_to(REPO.resolve()).as_posix()
    except (ValueError, OSError):
        return None


def _sanitize_message(msg: str) -> str:
    out = str(msg)
    for raw, rep in ((str(REPO.resolve()), "<repo>"), (str(REPO), "<repo>"), (str(Path.home()), "<home>")):
        if raw and len(raw) > 1:
            out = out.replace(raw, rep)
    return out[:300]


def safe_fsum(vals: list[Any]) -> tuple[float | None, str | None]:
    """math.fsum that never raises (R3WA-P302): (None, 'OVERFLOW') for an intermediate overflow."""
    try:
        s = float(math.fsum(float(v) for v in vals))
    except OverflowError:
        return None, "OVERFLOW"
    except (TypeError, ValueError):
        return None, "TYPE"
    if not math.isfinite(s):
        return None, "NONFINITE"
    return s, None


def nonfinite_walk(obj: Any, *, site: str, reason: str = "NONFINITE_AT_RETURN", path: str = "") -> list[dict[str, Any]]:
    """Every nan / +inf / -inf leaf the frozen sanitizer would turn into null, with its path (same traversal)."""
    out: list[dict[str, Any]] = []

    def add(p: str, v: float) -> None:
        out.append({"reason": reason, "site": site, "path": p, "phase": "AT_RETURN", "phase_step": None, "step": None,
                    "kind": _kind(v)})

    def walk(o: Any, p: str) -> None:
        if isinstance(o, bool) or o is None or isinstance(o, (int, str)):
            return
        if isinstance(o, float):
            if not math.isfinite(o):
                add(p, o)
            return
        if isinstance(o, np.floating):
            fv = float(o)
            if not math.isfinite(fv):
                add(p, fv)
            return
        if isinstance(o, (np.integer, np.bool_)):
            return
        if isinstance(o, np.ndarray):
            walk(o.tolist(), p)
            return
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}" if p else str(k))
            return
        if isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")

    walk(obj, path)
    return out


def normal_null(path: str) -> bool:
    """Normal-null list (section 6-4, fixed at the tool stage): nulls the frozen code produces on its own branches."""
    np_ = _norm_path(path)
    return any(r.match(np_) for r in _NORMAL_NULL_RE)


def is_tech(cls: Any) -> bool:
    return cls in TECH_CLASSES


# ---------------------------------------------------------------------------
# 2. Pins, environment, arm specs, phases
# ---------------------------------------------------------------------------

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


def runtime_files() -> list[str]:
    return sorted([*FROZEN_PINS, DRIVER_REL])


def code_sha256_record(base: Path = REPO) -> dict[str, Any]:
    files: dict[str, str | None] = {}
    for rel in runtime_files():
        p = Path(base) / rel
        files[rel] = _sha256_file(p) if p.is_file() else None
    ok = all(files.get(rel) == want for rel, want in FROZEN_PINS.items())
    return {"files": files, "frozen_pins_ok": bool(ok)}


def code_pin(base: Path = REPO) -> str:
    rec = code_sha256_record(base)
    lines = "\n".join(f"{rel} {rec['files'][rel]}" for rel in runtime_files())
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def _cpu_model() -> str | None:
    txt = None
    try:
        for ln in Path("/proc/cpuinfo").read_text(encoding="utf-8", errors="replace").splitlines():
            if ln.lower().startswith("model name"):
                txt = ln.split(":", 1)[1].strip()
                break
    except OSError:
        txt = None
    if not txt:
        txt = platform.processor() or None
    if not txt:
        return None
    txt = txt.replace("@", "at")
    return re.sub(r"[^A-Za-z0-9 ()._+-]", "", txt)[:120] or None


def _blas_core() -> tuple[str | None, str]:
    try:
        import threadpoolctl  # type: ignore[import-not-found]
    except ImportError:
        return None, "THREADPOOLCTL_ABSENT (미기록)"
    try:
        for ent in threadpoolctl.threadpool_info():
            if ent.get("user_api") == "blas":
                arch = ent.get("architecture")
                if arch:
                    return re.sub(r"[^A-Za-z0-9_.+-]", "", str(arch))[:40], "OK"
        return None, "NOT_REPORTED (미기록)"
    except Exception as exc:  # noqa: BLE001 - informational only
        return None, f"ERROR:{type(exc).__name__} (미기록)"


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
                blas[key] = {"name": str(ent.get("name", "")), "version_parts": [p for p in re.split(r"[.+-]", ver) if p]}
    except Exception:  # noqa: BLE001 - informational only
        blas = None
    core, core_status = _blas_core()
    return {
        "python_version": platform.python_version(),
        "python_implementation": platform.python_implementation(),
        "numpy_version": str(np.__version__),
        "machine": platform.machine(),
        "system": platform.system(),
        "os_cpu_count": os.cpu_count(),
        "thread_env": {k: os.environ.get(k) for k in cm.THREAD_ENV_KEYS},
        "blas_lapack": blas,
        "blas_core": core,
        "blas_core_status": core_status,
        "cpu_model": _cpu_model(),
    }


def env_key(env: Any) -> dict[str, Any]:
    """Replay / same-environment key (section 6-4): Python · NumPy · BLAS name · version · BLAS core · CPU model."""
    e = env if isinstance(env, dict) else {}
    bl = e.get("blas_lapack") if isinstance(e.get("blas_lapack"), dict) else {}
    b = bl.get("blas") if isinstance(bl.get("blas"), dict) else {}
    return {
        "python_version": e.get("python_version"),
        "numpy_version": e.get("numpy_version"),
        "blas_name": b.get("name") or None,
        "blas_version": list(b.get("version_parts")) if isinstance(b.get("version_parts"), list) and b.get("version_parts") else None,
        "blas_core": e.get("blas_core"),
        "cpu_model": e.get("cpu_model"),
    }


def _key_complete(k: Any) -> bool:
    """v2.4 bundle 2 (R3V23-P104, reopened R3T-P106): an environment key is complete only in its written form - exactly
    the six fields, each a non-empty recorded string (the BLAS version a non-empty list of them), the same rule as the
    --check stop line (env_key_problems).  A bool, a number, a list where a string belongs or an extra key is not the
    record the arm writes, so two such keys are not 'the same environment twice' (Codex cpu_model=False)."""
    return env_key_wellformed(k) and not env_key_problems(k)


def r3_phases(dt: float) -> list[tuple[str, int, float, float, float]]:
    """r2's own four-phase schedule at this dt (registration section 3, PINCH · DWELL · RELEASE · HOLD_FREE)."""
    return [tuple(p) for p in r2.build_stage3b_r2_phases(float(dt))]


def phase_bounds(phases: list[Any]) -> list[tuple[str, int, int]]:
    out: list[tuple[str, int, int]] = []
    lo = 1
    for p in phases:
        n = int(p[1])
        out.append((str(p[0]), lo, lo + n - 1))
        lo += n
    return out


def _t_tot(phases: list[Any]) -> float:
    t = 0.0
    for p in phases:
        t += int(p[1]) * float(p[2])
    return t


def arm_specs(*, limit_s: float = DEFAULT_LIMIT_S) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for a in ARMS:
        cells = int(a["cells"])
        nu = a["nu"]
        dt = float(nu) * cm.dt_cfl(cells)
        phases = r3_phases(dt)
        planned = int(sum(int(p[1]) for p in phases))
        if planned != PLAN_STEPS[a["tag"]]:
            raise RuntimeError(f"{a['tag']}: planned steps {planned} != registration table {PLAN_STEPS[a['tag']]}")
        out.append({
            "tag": a["tag"],
            "arm_id": a["arm_id"],
            "role": a["role"],
            "cells": cells,
            "grid": cm.grid_of(cells),
            "seed": int(a["seed"]),
            "nu_exact": str(nu),
            "nu": float(nu),
            "dt": dt,
            "dt_hex": dt.hex(),
            "dt_nominal": dt,
            "dt_eff": dt,
            "dt_cfl_cells": cm.dt_cfl(cells),
            "phases": phases,
            "phase_bounds": phase_bounds(phases),
            "planned_steps": planned,
            "T_tot": _t_tot(phases),
            "mu": 0.5,
            "w_ad": 0.0,
            "w_star": 0.0,
            "n_sub": 1,
            "sigma_c": cm.SIGMA_C_DEFAULT,
            "contact_mode": "legacy_node",
            "y_blade0": r2.Y_BLADE0_R2,
            "y_b_end_snap": r2.Y_B_END_R2,
            "limit_s": float(limit_s),
            "registration": REGISTRATION,
            "study_scope": STUDY_SCOPE,
        })
    return out


def spec_by_tag() -> dict[str, dict[str, Any]]:
    return {sp["tag"]: sp for sp in arm_specs()}


def spec_by_id() -> dict[str, dict[str, Any]]:
    return {sp["arm_id"]: sp for sp in arm_specs()}


def _arm_order_cost(sp: dict[str, Any]) -> int:
    return int(sp["planned_steps"]) * int(sp["cells"]) * int(sp["cells"])


def expected_calls(steps_done: Any, exited_disks: Any, phases: list[Any]) -> dict[str, Any]:
    """s_last (R3P-101): last exit step when all seven disks exited, else steps_done; per-phase expected projections."""
    s_last = _int(steps_done)
    if isinstance(exited_disks, dict) and len(exited_disks) == 7:
        steps = [_int(ed.get("exit_step")) for ed in exited_disks.values() if isinstance(ed, dict)]
        if len(steps) == 7 and all(s is not None for s in steps):
            s_last = max(int(s) for s in steps if s is not None)
    per: dict[str, int | None] = {}
    for name, lo, hi in phase_bounds(phases):
        per[name] = None if s_last is None else max(0, min(hi, s_last) - lo + 1)
    return {"s_last": s_last, "per_phase": per}


def core_loop_lines() -> tuple[int, int]:
    """(first, last) line of the locked core's phase loop (frozen 3B source, read by AST)."""
    tree = ast.parse((REPO / CORE_FILE_REL).read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == CORE_FUNC_NAME:
            for sub in ast.walk(node):
                if isinstance(sub, ast.For) and isinstance(sub.target, ast.Tuple):
                    names = [e.id for e in sub.target.elts if isinstance(e, ast.Name)]
                    if names[:2] == ["pname", "n_ph"]:
                        return int(sub.lineno), int(sub.end_lineno or sub.lineno)
    raise RuntimeError("core phase loop not found")


_CORE_LOOP: tuple[int, int] | None = None


def _core_loop() -> tuple[int, int]:
    global _CORE_LOOP
    if _CORE_LOOP is None:
        _CORE_LOOP = core_loop_lines()
    return _CORE_LOOP


# ---------------------------------------------------------------------------
# 3. L-A predicates
# ---------------------------------------------------------------------------

def la_b_violation(w_blade: Any, w_b: Any, e_scale: Any) -> bool:
    """In-call (b) predicate: max(w, 0) > 1e-12 * max(|W_b|, E_scale).  Non-finite steps are not compared."""
    w = float(w_blade)
    if not math.isfinite(w):
        return False
    return max(w, 0.0) > LA_B_REL * max(abs(float(w_b)), float(e_scale))


def la_b_ratio(w_blade: Any, w_b: Any, e_scale: Any) -> float:
    """Record aid only (never the judgment): (max(w, 0) / max(|W_b|, E_scale)) / 1e-12."""
    w = float(w_blade)
    if not math.isfinite(w):
        return math.nan
    return (max(w, 0.0) / max(abs(float(w_b)), float(e_scale))) / LA_B_REL


def la_b_status(obs: Any) -> tuple[str, int | None]:
    """L-A (b) from the recorded counter (R3T-P102): ('OK' | 'FAIL' | 'INVALID', n_viol_b).

    n_viol_b must be a native int, 0 <= n <= the real projection calls (an impossible count is a record defect).
    The classifier and judge_la use this one function, so the judgment and the report-only (b) never differ."""
    o = obs if isinstance(obs, dict) else {}
    calls = _counter(o.get("real_projection_calls"))
    n = _counter(o.get("n_viol_b"), calls)
    if n is None:
        return "INVALID", None
    return ("FAIL" if n > 0 else "OK"), n


_LA_A_KEYS = ("sum_pos_se_se", "sum_pos_st1", "sum_pos_blade", "sum_pos_st2")


def la_a_check(ledger: Any, *, nonfinite_paths: Any = frozenset()) -> dict[str, Any]:
    """L-A (a): four partials finite >= 0, stored sum == ((se + st1) + blade) + st2 (kernel order, bits), sum <= 1e-12 e_ref."""
    nfp = set(nonfinite_paths or ())
    tool: list[str] = []
    arm: list[str] = []
    if not isinstance(ledger, dict):
        return {"class": CLASS_TECH_TOOL, "sum": None, "limit": None, "tech_reasons": ["LA_A_LEDGER_MISSING"], "arm_reasons": []}
    vals: dict[str, float] = {}
    for k in (*_LA_A_KEYS, "sum_pos_subproj", "max_w_b"):
        path = f"ledger_summary.{k}"
        if k not in ledger:
            tool.append(f"LA_A_MISSING:{k}")
            continue
        if path in nfp:
            arm.append(f"LA_A_NONFINITE:{k}")
            continue
        v = ledger[k]
        if not _is_num(v) or not math.isfinite(float(v)):
            tool.append(f"LA_A_NULL_OR_TYPE:{k}")
            continue
        vals[k] = float(v)
    for k in _LA_A_KEYS:
        if k in vals and vals[k] < 0.0:
            tool.append(f"LA_A_PARTIAL_NEGATIVE:{k}")
    # v2.4 bundle 2 (R3R2-P203 subcase F5, Codex Q4): the kernel's total is ((se + st1) + blade) + st2 of the stored
    # partials (3B L1808) - a NaN / +inf partial makes it non-finite, so a finite total next to one is a record defect
    if "sum_pos_subproj" in vals:
        for k in _LA_A_KEYS:
            if f"ledger_summary.{k}" in nfp:
                tool.append(f"LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE:{k}")
    if all(k in vals for k in (*_LA_A_KEYS, "sum_pos_subproj")):
        s4 = ((vals["sum_pos_se_se"] + vals["sum_pos_st1"]) + vals["sum_pos_blade"]) + vals["sum_pos_st2"]
        if s4.hex() != vals["sum_pos_subproj"].hex():
            tool.append("LA_A_STORED_SUM_MISMATCH")
    limit = None
    fail = False
    if "sum_pos_subproj" in vals and "max_w_b" in vals:
        limit = LA_A_REL * max(vals["max_w_b"], SEVEN_U_REF)
        fail = bool(vals["sum_pos_subproj"] > limit)
    cls = CLASS_TECH_TOOL if tool else (CLASS_TECH_ARM if arm else (CLASS_FAIL if fail else CLASS_OK))
    return {"class": cls, "sum": vals.get("sum_pos_subproj"), "limit": limit, "tech_reasons": tool, "arm_reasons": arm,
            "partials": {k: vals.get(k) for k in _LA_A_KEYS}}


# ---------------------------------------------------------------------------
# 4. Read-only wrappers: blade observer, sanitizer recorder, post-loop inputs, lock check, core boundary
# ---------------------------------------------------------------------------

class R3Observer:
    """Wraps the blade projection the locked core calls once per step; reads only, never changes the core state.

    Real projection call = the kernel's blade projection (exceptions propagate).  Extra observation calls = the grid
    KE reads before / after it (MemoryError first, then any other error counts as an observer internal error)."""

    def __init__(self, phases: list[Any], sigma_y: float, *, test_hook: Any = None) -> None:
        self.phases = [(str(p[0]), int(p[1]), float(p[2]), float(p[3]), float(p[4])) for p in phases]
        self.norm = float(sigma_y) * cm.D_SE * 3.0   # same expression order as the locked core
        self.real_calls = 0
        self.extra_calls = 0
        self.internal_errors = 0
        self.memory_errors = 0
        self.unmapped_calls = 0
        self.dt_ok = True
        self.v_ok = True
        self.e_scale: float | None = None
        self.e_scale_status = "NOT_READ"
        self.core_frame_file: str | None = None
        self.per_phase: dict[str, dict[str, Any]] = {}
        self.pinch_dts: list[float] = []
        self.pinch_ps: list[float] = []
        # v2.4 bundle 2 (R3FX-P301): the PINCH (dt, p) samples as one pair per call - a signal between the two list
        # appends above leaves one more dt than samples; the report reads only complete pairs
        self.pinch_pairs: list[tuple[Any, Any]] = []
        self.dwell_ps: list[tuple[int, float]] = []   # v2.7 (R3V6C-P108): (phase step, p) - a lost sample moves no other
        self.sum_pos_blade = 0.0
        self.n_viol_b = 0
        self.viol_rows: list[dict[str, Any]] = []
        self.ratio_max_b = 0.0
        self.pos_rows: list[dict[str, Any]] = []
        self.pos_rows_dropped = 0
        self.nonfinite_records: list[dict[str, Any]] = []
        self.nonfinite_dropped = 0
        self.nonfinite_first_dropped: dict[str, Any] | None = None   # v2.4 bundle 2 (R3R2-P203 record only)
        self.ke_ratio: float | None = None
        self.ke_status = "NOT_REACHED"
        self.test_hook = test_hook
        self.injection_log: dict[str, Any] = {}
        self.extra_failures: list[dict[str, Any]] = []
        self.extra_failures_dropped = 0

    def locate(self, k: int) -> tuple[int | None, int | None]:
        start = 0
        for idx, (_name, n, _dt, _vx, _vy) in enumerate(self.phases):
            if k <= start + n:
                return idx, k - start
            start += n
        return None, None

    def _extra_failed(self, which: str, step: int, kind: str) -> None:
        try:
            idx, s_ph = self.locate(step)
            if len(self.extra_failures) < EXTRA_FAIL_CAP:
                self.extra_failures.append({"step": int(step), "phase": self.phases[idx][0] if idx is not None else None,
                                            "phase_step": s_ph, "which": which, "type": kind})
            else:
                self.extra_failures_dropped += 1
        except Exception:  # noqa: BLE001 - a record helper never breaks the core (the counters already counted it)
            return

    def _extra(self, fn: Any, which: str = "other", step: int = 0) -> Any:
        self.extra_calls += 1
        try:
            return fn()
        except MemoryError:
            self.memory_errors += 1
            self._extra_failed(which, step, "MemoryError")
            return None
        except Exception as exc:  # noqa: BLE001 - the observer must never break the core
            self.internal_errors += 1
            self._extra_failed(which, step, type(exc).__name__)
            return None

    def wrap(self, real: Any) -> Any:
        obs = self

        def _r3_blade_observer(xy: Any, mass: Any, gv: Any, y_b: Any, vxb: Any, vyb: Any, dt_ph: Any, g_in: Any,
                               *args: Any, **kwargs: Any) -> Any:
            k_before = obs._extra(lambda: cm.grid_ke(mass, gv), "before", obs.real_calls + 1)
            ret = real(xy, mass, gv, y_b, vxb, vyb, dt_ph, g_in, *args, **kwargs)
            obs.real_calls += 1
            if obs.test_hook is not None:
                idx, s_ph = obs.locate(obs.real_calls)
                obs.test_hook(obs, call=obs.real_calls, mass=mass, gv=gv, k_before=k_before, ret=ret, vxb=vxb, vyb=vyb,
                              dt_ph=dt_ph, phase=obs.phases[idx][0] if idx is not None else None, phase_step=s_ph)
            k_after = obs._extra(lambda: cm.grid_ke(mass, gv), "after", obs.real_calls)
            try:
                obs.on_step(ret, k_before, k_after, mass, vxb, vyb, dt_ph)
            except MemoryError:
                # v2.1 (R3PA-P201): recorded with its step and place (which = "on_step"), so the rows it left
                # unfinished are derived from that cause (MemoryError = TECH-resource wherever it occurs)
                obs.memory_errors += 1
                obs._extra_failed("on_step", obs.real_calls, "MemoryError")
            except Exception as exc:  # noqa: BLE001
                obs.internal_errors += 1
                obs._extra_failed("on_step", obs.real_calls, type(exc).__name__)
            return ret

        return _r3_blade_observer

    def _stats(self, name: str) -> dict[str, Any]:
        st = self.per_phase.get(name)
        if st is None:
            st = {"calls": 0, "n_jbn_positive": 0, "max_jbn": 0.0, "n_w_blade_positive": 0, "sum_w_blade_positive": 0.0,
                  "max_w_blade_positive": 0.0, "max_at_phase_step": None, "max_at_step": None, "k_before_at_max": None,
                  "w_b_at_max": None, "n_mass_nodes_at_max": None, "ulp_ratio_at_max": None}
            self.per_phase[name] = st
        return st

    def _nf(self, field: str, phase: str, s_ph: int, step: int, value: float) -> None:
        if len(self.nonfinite_records) < NONFINITE_CAP:
            self.nonfinite_records.append({"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": field, "phase": phase,
                                           "phase_step": int(s_ph), "step": int(step), "kind": _kind(value)})
        else:
            self.nonfinite_dropped += 1
            if self.nonfinite_first_dropped is None:   # v2.4 bundle 2 (R3R2-P203): where the step source's cap began
                self.nonfinite_first_dropped = {"phase": phase, "phase_step": int(s_ph), "step": int(step), "path": field}

    def on_step(self, ret: Any, k_before: Any, k_after: Any, mass: Any, vxb: Any, vyb: Any, dt_ph: Any) -> None:
        step = self.real_calls
        idx, s_ph = self.locate(step)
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
        p_bn = (j_bn / dt_ph) / self.norm
        if name == "PINCH":
            self.pinch_dts.append(dt_ph)
            self.pinch_ps.append(p_bn)
            self.pinch_pairs.append((dt_ph, p_bn))
        elif name == "DWELL":
            self.dwell_ps.append((s_ph, p_bn))
            if s_ph == n_ph:
                self._read_ke_from_core_frame()
        if self.e_scale_status == "NOT_READ":
            self._read_e_scale()
        for fld, val in (("j_bn", j_bn), ("j_bt", j_bt), ("K_before", k_before), ("K_after", k_after)):
            if val is not None and not math.isfinite(float(val)):
                self._nf(fld, name, s_ph, step, float(val))
        if k_before is None or k_after is None:
            return
        w_b = cm.blade_work_step(j_bn, j_bt, vxb, vyb)
        w = (k_after - k_before) - w_b
        if not math.isfinite(w_b):
            self._nf("W_b", name, s_ph, step, w_b)
        if not math.isfinite(w):
            self._nf("w_blade", name, s_ph, step, w)
        self.sum_pos_blade += max(w, 0.0)   # same expression and order as the locked core
        if math.isfinite(w) and self.e_scale is not None:
            if la_b_violation(w, w_b, self.e_scale):
                self.n_viol_b += 1
                if len(self.viol_rows) < VIOL_ROW_CAP:
                    self.viol_rows.append({"phase": name, "phase_step": s_ph, "step": step, "w_blade": w, "w_b": w_b})
            r = la_b_ratio(w, w_b, self.e_scale)
            if r > self.ratio_max_b:
                self.ratio_max_b = r
        if w > 0.0:
            st["n_w_blade_positive"] += 1
            st["sum_w_blade_positive"] += w
            n_mass = int(np.count_nonzero(np.asarray(mass) > 0.0))
            if w > st["max_w_blade_positive"]:
                st["max_w_blade_positive"] = w
                st["max_at_phase_step"] = s_ph
                st["max_at_step"] = step
                st["k_before_at_max"] = float(k_before)
                st["w_b_at_max"] = float(w_b)
                st["n_mass_nodes_at_max"] = n_mass
                st["ulp_ratio_at_max"] = (w / math.ulp(k_before)) if (math.isfinite(k_before) and k_before > 0.0) else None
            if len(self.pos_rows) < POS_ROW_CAP:
                self.pos_rows.append({"phase": name, "phase_step": s_ph, "step": step, "j_bn": j_bn, "j_bt": j_bt,
                                      "k_before": float(k_before), "k_after": float(k_after), "w_b": float(w_b),
                                      "w_blade": float(w), "n_mass_nodes": n_mass})
            else:
                self.pos_rows_dropped += 1

    def _core_frame(self) -> Any:
        cur = inspect.currentframe()
        try:
            for _ in range(14):
                if cur is None:
                    return None
                if cur.f_code.co_name == CORE_FUNC_NAME:
                    return cur
                cur = cur.f_back
            return None
        finally:
            del cur

    def _read_e_scale(self) -> None:
        core = self._core_frame()
        try:
            if core is None:
                self.e_scale_status = "CORE_FRAME_NOT_FOUND"
                return
            self.core_frame_file = repo_rel(core.f_code.co_filename) or "<non-repo>"
            val = core.f_locals.get("e_scale")
            fv = _fin(val)
            if fv is None or fv <= 0.0:
                self.e_scale_status = "E_SCALE_INVALID"
                return
            self.e_scale = fv
            self.e_scale_status = "OK"
        finally:
            del core

    def _read_ke_from_core_frame(self) -> None:
        core = self._core_frame()
        try:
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
        except MemoryError:
            # v2 (R3T-P103): a frame-read failure is an observation failure with its own class (MemoryError =
            # TECH-resource, anything else = observer internal error = TECH-tool), not a silent status string.
            self.memory_errors += 1
            self.ke_status = "READ_ERROR:MemoryError"
        except Exception as exc:  # noqa: BLE001
            self.internal_errors += 1
            self.ke_status = f"READ_ERROR:{type(exc).__name__}"
        finally:
            del core

    def _phase_n(self, name: str) -> tuple[int | None, float | None]:
        for pname, n, dt_k, _vx, _vy in self.phases:
            if pname == name:
                return n, dt_k
        return None, None

    def report(self, core: Any = None) -> dict[str, Any]:
        # v2.4 bundle 2 (R3FX-P301): the complete (dt, p) pairs - the same two lists as before for any call that finished
        # its PINCH sample, never 3 dt against 2 samples after a signal between the appends
        pinch_dts = [d for d, _p in self.pinch_pairs]
        pinch_ps = [q for _d, q in self.pinch_pairs]
        if pinch_ps:
            w_full = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, s3b.W_C309)
            w_half = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 0.5 * s3b.W_C309)
            w_dbl = s2c._exact_pinch_window_stats(pinch_dts, pinch_ps, 2.0 * s3b.W_C309)
            i_pinch = float(np.sum(np.asarray(pinch_ps) * np.asarray(pinch_dts)))
        else:
            w_full, w_half, w_dbl, i_pinch = {}, {}, {}, 0.0
        n_dw, dt_dw = self._phase_n("DWELL")
        # v2.7 (R3V6C-P108): the second-half window by the samples' own phase steps, not by list position; the series
        # (report only, binned by position) only without a gap
        sub = [q for s, q in self.dwell_ps if s >= dwell_window_first_step(n_dw)] if n_dw is not None else []
        p_dwell = float(np.mean(sub)) if sub else None
        dwell_whole = [s for s, _q in self.dwell_ps] == list(range(1, len(self.dwell_ps) + 1))
        n_pi, dt_pi = self._phase_n("PINCH")
        calls_by_phase = {name: st["calls"] for name, st in self.per_phase.items()}
        return {
            "real_projection_calls": self.real_calls,
            "extra_observation_calls": self.extra_calls,
            "calls_by_phase": calls_by_phase,
            "unmapped_calls": self.unmapped_calls,
            "internal_errors": self.internal_errors,
            "memory_errors": self.memory_errors,
            "dt_matches_phase": bool(self.dt_ok),
            "blade_velocity_matches_phase": bool(self.v_ok),
            "e_scale_observed": self.e_scale,
            "e_scale_status": self.e_scale_status,
            "core_frame_file": self.core_frame_file,
            "per_phase": {name: dict(st) for name, st in self.per_phase.items()},
            "loads_observed": {
                "P_bar_W": w_full.get("max_p_blade_window_mean_over_sy"),
                "P_bar_W_half": w_half.get("max_p_blade_window_mean_over_sy"),
                "P_bar_W_double": w_dbl.get("max_p_blade_window_mean_over_sy"),
                "P_dwell": p_dwell,
                "I_pinch": i_pinch,
            },
            "sum_pos_blade_observed": self.sum_pos_blade,
            "n_viol_b": self.n_viol_b,
            "viol_rows": list(self.viol_rows),
            "ratio_max_b": self.ratio_max_b,
            "positive_rows": list(self.pos_rows),
            "positive_rows_dropped": self.pos_rows_dropped,
            "positive_rows_cap": POS_ROW_CAP,
            "pinch_window": {"W": c0d.DiagObserver._win(w_full), "W_half": c0d.DiagObserver._win(w_half),
                             "W_double": c0d.DiagObserver._win(w_dbl)},
            "pinch_series": (c0d.DiagObserver._bin_series(pinch_ps, dt_pi, n_pi, c0d.PINCH_BIN_W)
                             if (n_pi is not None and pinch_ps) else {}),
            "dwell_series": (c0d.DiagObserver._bin_series([q for _s, q in self.dwell_ps], dt_dw, n_dw, c0d.DWELL_BIN_W)
                             if (n_dw is not None and self.dwell_ps and dwell_whole) else {}),
            "ke_over_e_tot_dwell_last_step_start": self.ke_ratio,
            "ke_status": self.ke_status,
            "injection_log": dict(self.injection_log),
            "extra_call_failures": list(self.extra_failures),
            "extra_call_failures_dropped": self.extra_failures_dropped,
            "notes": {
                "b": "(b) = 같은 날 투영 호출 안 직접 비교 max(w, 0) > 1e-12 · max(|W_b|, E_scale) 의 횟수 n_viol_b · ratio_max_b 는 기록 보조",
                "rows": "w_blade > 0 걸음마다 한 줄 (같은 호출 값) · 줄 수 상한 POS_ROW_CAP · 넘치면 positive_rows_dropped",
                "ulp": "ULP 비 = C-0 를 본 뒤 더한 칸 · 관문 아님",
            },
        }


class SanitizeRecorder:
    """Read-only recorder around the frozen sanitizer: records non-finite leaves at recursion depth 0 only (R3VA-P301)."""

    def __init__(self) -> None:
        self.depth = 0
        self.records: list[dict[str, Any]] = []
        self.dropped = 0
        self.first_dropped: dict[str, Any] | None = None   # v2.4 bundle 2 (R3R2-P203 record only)
        self.sites: list[str] = []

    @staticmethod
    def _site(frame: Any) -> str:
        name = frame.f_code.co_name if frame is not None else "?"
        if name == CORE_FUNC_NAME:
            return "core_return"
        if name == "run_stage3b_r2_cluster_arm":
            return "r2_return"
        return f"other:{name}"

    def wrap(self, real: Any) -> Any:
        rec = self

        def _r3_sanitize_recorder(obj: Any) -> Any:
            if rec.depth == 0:
                site = rec._site(sys._getframe(1))
                rec.sites.append(site)
                for r in nonfinite_walk(obj, site=site):
                    if len(rec.records) < NONFINITE_CAP:
                        rec.records.append(r)
                    else:
                        rec.dropped += 1
                        if rec.first_dropped is None:
                            rec.first_dropped = {"site": site, "path": r.get("path")}
            rec.depth += 1
            try:
                return real(obj)
            finally:
                rec.depth -= 1

        return _r3_sanitize_recorder


def _scan_nonfinite(name: str, value: Any) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    try:
        if _is_num(value):
            fv = float(value)
            if not math.isfinite(fv):
                out.append({"field": name, "index": None, "kind": _kind(fv)})
            return out
        arr = np.asarray(value)
        if arr.dtype.kind in ("f", "c"):
            flat = arr.astype(float, copy=False).ravel() if arr.dtype.kind == "f" else np.abs(arr).ravel()
            bad = np.flatnonzero(~np.isfinite(flat))
            for i in bad[:POSTLOOP_SCAN_CAP]:
                out.append({"field": name, "index": int(i), "kind": _kind(float(flat[int(i)]))})
        elif arr.dtype.kind == "O":
            for i, v in enumerate(arr.ravel().tolist()):
                if _is_num(v) and not math.isfinite(float(v)):
                    out.append({"field": name, "index": i, "kind": _kind(float(v))})
                    if len(out) >= POSTLOOP_SCAN_CAP:
                        break
    except Exception:  # noqa: BLE001 - a record helper never breaks the frozen call
        return out
    return out


class PostLoopRecorder:
    """Read-only recorder for the frozen r2 post-loop helpers: inputs' non-finite status before the call (R3VA-P101)."""

    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    def wrap(self, fn_name: str, real: Any, positional: tuple[str, ...]) -> Any:
        rec = self

        def _r3_postloop_recorder(*args: Any, **kwargs: Any) -> Any:
            nf: list[dict[str, Any]] = []
            for i, v in enumerate(args):
                nf.extend(_scan_nonfinite(positional[i] if i < len(positional) else f"arg{i}", v))
            for k, v in kwargs.items():
                nf.extend(_scan_nonfinite(k, v))
            entry = {"fn": fn_name, "call": len(rec.calls) + 1, "nonfinite": nf[:POSTLOOP_SCAN_CAP], "raised": None}
            rec.calls.append(entry)
            try:
                return real(*args, **kwargs)
            except BaseException as exc:
                entry["raised"] = type(exc).__name__
                raise

        return _r3_postloop_recorder


def _first_repo_frame(tb: Any) -> dict[str, Any]:
    frames: list[tuple[Any, int]] = []
    while tb is not None:
        frames.append((tb.tb_frame, tb.tb_lineno))
        tb = tb.tb_next
    for fr, ln in reversed(frames):
        rel = repo_rel(fr.f_code.co_filename)
        if rel is not None:
            return {"first_repo_module": rel, "first_repo_line": int(ln), "first_repo_function": fr.f_code.co_name}
    return {"first_repo_module": None, "first_repo_line": None, "first_repo_function": None}


class LockCheckRecorder:
    """Read-only wrapper around r2._verify_locked_upstream_hashes: keeps the original exception and its place (R3WA-P301)."""

    def __init__(self) -> None:
        self.called = 0
        self.cause: dict[str, Any] | None = None

    def wrap(self, real: Any) -> Any:
        rec = self

        def _r3_lock_check_recorder(*args: Any, **kwargs: Any) -> Any:
            rec.called += 1
            try:
                return real(*args, **kwargs)
            except BaseException as exc:
                rec.cause = {"type": type(exc).__name__, **_first_repo_frame(exc.__traceback__),
                             "message": _sanitize_message(str(exc))}
                raise

        return _r3_lock_check_recorder


class CoreTracker:
    def __init__(self) -> None:
        self.entered = 0
        self.returned = False

    def wrap(self, real: Any) -> Any:
        tr = self

        def _r3_core_tracker(*args: Any, **kwargs: Any) -> Any:
            tr.entered += 1
            out = real(*args, **kwargs)
            tr.returned = True
            return out

        return _r3_core_tracker


_PINCH_PER_DISK_ARGS = ("n_dir_per_disk", "lc_corr_per_disk", "u_el_per_disk", "ke_per_disk")
# v2.2 (N4): the frozen messages end at the end of the string (\Z); the second lattice message is a prefix match
_PER_DISK_MSG = re.compile(r"^invalid per-disk input at disk ([0-6])\Z")
_LATTICE_MSG = (re.compile(r"^non-finite (xy|jn)\Z"), re.compile(r"^(xy|jn) contains non-real or non-finite entry"))


def postloop_derived(first_module: Any, first_line: Any, first_function: Any, message: Any, timing: Any,
                     postloop: Any, core_records: Any) -> bool:
    """Is a post-loop exception derived from a non-finite value at the FAILING place? (R3T-P104, Codex T104)

    Two frozen r2 forms only (table; anything else = not derived = TECH-tool):
      * r2 L593 / L594 / L611 / L612 float(...) of a field the core returned as non-finite (pre-sanitize record).
      * the recorded helper call that raised, at the raise site the frozen message names: r2 L347 'invalid per-disk
        input at disk d' -> one of that call's four per-disk inputs is non-finite AT disk d; r2 L215 / L187 / L204
        'non-finite <xy|jn>' -> that input is non-finite; 'invalid lc_theta_total or w_ad' -> one of the two is.
    Co-existing non-finite values elsewhere (another disk, another input) are not a cause."""
    if timing != "POST_LOOP":
        return False
    line = _int(first_line)
    if first_module == R2_FILE_REL and line in R2_POSTLOOP_FIELD_LINES:
        field = R2_POSTLOOP_FIELD_LINES[int(line)]
        return any(isinstance(r, dict) and _top(r.get("path", "")) == field and r.get("site") in ("core_return", "r2_return")
                   for r in core_records or [])
    if first_module != R2_FILE_REL:
        return False
    raised = [e for e in (postloop or []) if isinstance(e, dict) and e.get("raised") is not None]
    if not raised:
        return False
    ent = raised[-1]
    nfl = [x for x in (ent.get("nonfinite") or []) if isinstance(x, dict)]
    msg = str(message or "")
    if ent.get("fn") == "compute_pinched_subset_and_lambdas" and first_function == "compute_pinched_subset_and_lambdas":
        m = _PER_DISK_MSG.match(msg)
        if m:
            d = int(m.group(1))
            return any(x.get("field") in _PINCH_PER_DISK_ARGS and _int(x.get("index")) == d for x in nfl)
        if msg == "invalid lc_theta_total or w_ad":
            return any(x.get("field") in ("lc_theta_total", "w_ad") for x in nfl)
        return False
    if ent.get("fn") == "compute_lc_jn_corrected_lattice" and first_function in ("_validate_strict_real_array",
                                                                               "compute_lc_jn_corrected_lattice"):
        for rx in _LATTICE_MSG:
            m = rx.match(msg)
            if m:
                return any(x.get("field") == m.group(1) for x in nfl)
        return False
    return False


def attribute_exception(exc: BaseException, *, core_returned: bool, lock_cause: dict[str, Any] | None = None,
                        postloop: list[dict[str, Any]] | None = None,
                        core_records: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    """Exception attribution (section 6-4): type, first repo module outward from the raise, timing, phase / step."""
    frames: list[tuple[Any, int]] = []
    tb = exc.__traceback__
    while tb is not None:
        frames.append((tb.tb_frame, tb.tb_lineno))
        tb = tb.tb_next
    first = _first_repo_frame(exc.__traceback__)
    timing = None
    phase = ph_step = steps_done = None
    loop_lo, loop_hi = _core_loop()
    for fr, ln in frames:
        if fr.f_code.co_name == CORE_FUNC_NAME and repo_rel(fr.f_code.co_filename) == CORE_FILE_REL:
            if loop_lo <= ln <= loop_hi:
                timing = "IN_STEP"
                loc = fr.f_locals
                phase = loc.get("pname")
                ph_step = loc.get("ph_step")
                steps_done = loc.get("steps_done")
            elif ln < loop_lo:
                timing = "PRE_STEP"
            else:
                timing = "POST_LOOP"
            break
    if timing is None:
        timing = "POST_LOOP" if core_returned else "PRE_STEP"
    cause = exc.__cause__ or exc.__context__
    rec: dict[str, Any] = {
        "type": type(exc).__name__,
        "message": _sanitize_message(str(exc)),
        **first,
        "timing": timing,
        "phase": str(phase) if phase is not None else None,
        "phase_step": _int(ph_step) if ph_step is not None else None,
        "steps_done": _int(steps_done) if steps_done is not None else None,
        "locked_core": bool(first["first_repo_module"] in LOCKED_CORE_FILES),
        "python_cause_type": type(cause).__name__ if cause is not None else None,
        "wrapped_cause": lock_cause,
    }
    rec["derived_from_nonfinite"] = postloop_derived(first["first_repo_module"], first["first_repo_line"],
                                                     first["first_repo_function"], rec["message"], timing, postloop,
                                                     core_records)
    return rec


def classify_exception(ex: Any) -> str:
    """Exception -> class (section 6-4 '예외 귀속').  MemoryError anywhere = TECH-resource."""
    if not isinstance(ex, dict):
        return CLASS_TECH_TOOL
    t = ex.get("type")
    wc = ex.get("wrapped_cause") if isinstance(ex.get("wrapped_cause"), dict) else {}
    if t in ("MemoryError", "TerminationSignal", "KeyboardInterrupt") or wc.get("type") == "MemoryError":
        return CLASS_TECH_RESOURCE
    mod = ex.get("first_repo_module")
    if isinstance(mod, str) and mod in LOCKED_CORE_FILES:   # v2.6: a non-str module = no file
        timing = ex.get("timing")
        if timing == "IN_STEP":
            return CLASS_TECH_ARM
        if timing == "POST_LOOP" and ex.get("derived_from_nonfinite") is True:
            return CLASS_TECH_ARM
    return CLASS_TECH_TOOL


# ---------------------------------------------------------------------------
# 4b. v2.6 record-form check (R3RC5-P101 · P102 · P103 and the P3 note of the v2.5 recheck)
# ---------------------------------------------------------------------------
# A record field that a guard or the verdict code reads takes only the forms, ranges and characters its writer gives.
# Any other form is record damage (registration L350) = TECH-tool, with a reason that names the field.  The writer code
# is canonical: every rule names its writer lines below (line in this file, the innermost function holding it, the
# line's text after strip()); test_125 re-reads each citation, so a moved or changed writer line fails a test.

RECORD_WRITER_LINES: dict[str, tuple[int, str, str]] = {
    "observer.real.init": (1095, "R3Observer.__init__", "self.real_calls = 0"),
    "observer.real.count": (1167, "R3Observer.wrap._r3_blade_observer", "obs.real_calls += 1"),
    "observer.extra.init": (1096, "R3Observer.__init__", "self.extra_calls = 0"),
    "observer.extra.count": (1148, "R3Observer._extra", "self.extra_calls += 1"),
    "observer.phase.init": (1190, "R3Observer._stats",
                            'st = {"calls": 0, "n_jbn_positive": 0, "max_jbn": 0.0, "n_w_blade_positive": 0, '
                            '"sum_w_blade_positive": 0.0,'),
    "observer.phase.count": (1219, "R3Observer.on_step", 'st["calls"] += 1'),
    "observer.phase.table": (1355, "R3Observer.report",
                             'calls_by_phase = {name: st["calls"] for name, st in self.per_phase.items()}'),
    "observer.report.real": (1357, "R3Observer.report", '"real_projection_calls": self.real_calls,'),
    "observer.report.extra": (1358, "R3Observer.report", '"extra_observation_calls": self.extra_calls,'),
    "observer.report.phase": (1359, "R3Observer.report", '"calls_by_phase": calls_by_phase,'),
    "observer.report.call": (2023, "run_r3_arm", "rep = obs.report(core)"),
    "observer.receipt": (1940, "build_receipt", '"observer": report,'),
    "observer.no_report": (5948, "_run_one_worker",
                           "rec = build_receipt(spec, None, None, attempt=attempt, env=env_record(), "
                           "code=code_sha256_record(),"),
    "exception.frame": (1503, "_first_repo_frame",
                        'return {"first_repo_module": rel, "first_repo_line": int(ln), '
                        '"first_repo_function": fr.f_code.co_name}'),
    "exception.no_frame": (1504, "_first_repo_frame",
                           'return {"first_repo_module": None, "first_repo_line": None, "first_repo_function": None}'),
    "exception.locked_core": (1632, "attribute_exception",
                              '"locked_core": bool(first["first_repo_module"] in LOCKED_CORE_FILES),'),
    "exception.cause_type": (1633, "attribute_exception",
                             '"python_cause_type": type(cause).__name__ if cause is not None else None,'),
    "exception.bare_memory": (5896, "_run_one_worker",
                              'bare_memory = {"type": "MemoryError", "first_repo_module": None, "timing": None}'),
    "key.blas_version": (846, "env_record", 'ver = str(ent.get("version", ""))'),
    "key.blas": (847, "env_record",
                 'blas[key] = {"name": str(ent.get("name", "")), "version_parts": [p for p in re.split(r"[.+-]", ver) '
                 'if p]}'),
    "key.python": (852, "env_record", '"python_version": platform.python_version(),'),
    "key.numpy": (854, "env_record", '"numpy_version": str(np.__version__),'),
    "key.env_key.blas_name": (874, "env_key", '"blas_name": b.get("name") or None,'),
    "key.env_key.blas_version": (875, "env_key",
                                 '"blas_version": list(b.get("version_parts")) if isinstance(b.get("version_parts"), '
                                 'list) and b.get("version_parts") else None,'),
}

# (record, field, rule, writer lines).  record = 'observer' (the receipt's observer report), 'exception' (an exception
# record of a receipt or a run record), 'software_key' (one software key after software_key_norm, as
# env_change_eligibility (6) reads it).
RECORD_FORM_RULES: tuple[tuple[str, str, str, tuple[str, ...]], ...] = (
    ("observer", "real_projection_calls", "counter",
     ("observer.real.init", "observer.real.count", "observer.report.real", "observer.report.call", "observer.receipt",
      "observer.no_report")),
    ("observer", "extra_observation_calls", "counter",
     ("observer.extra.init", "observer.extra.count", "observer.report.extra", "observer.report.call",
      "observer.receipt", "observer.no_report")),
    ("observer", "calls_by_phase", "counter_table",
     ("observer.phase.init", "observer.phase.count", "observer.phase.table", "observer.report.phase",
      "observer.report.call", "observer.receipt", "observer.no_report")),
    ("exception", "first_repo_frame", "frame", ("exception.frame", "exception.no_frame", "exception.bare_memory")),
    ("exception", "first_repo_function", "code_name", ("exception.frame",)),
    ("exception", "locked_core", "locked_core", ("exception.locked_core", "exception.bare_memory")),
    ("exception", "python_cause_type", "type_name", ("exception.cause_type",)),
    ("software_key", "python_version", "python_version", ("key.python",)),
    ("software_key", "numpy_version", "numpy_version", ("key.numpy",)),
    ("software_key", "blas_name", "blas_name", ("key.blas", "key.env_key.blas_name")),
    ("software_key", "blas_version", "blas_parts", ("key.blas_version", "key.blas", "key.env_key.blas_version")),
)

SOFTWARE_KEY_FORM = "SOFTWARE_KEY_FORM"   # v2.6 (R3RC5-P103): env_change_eligibility error prefix
_SYNTHETIC_CODE_NAMES = frozenset({"<module>", "<lambda>", "<genexpr>", "<listcomp>", "<setcomp>", "<dictcomp>"})
# ASCII classes written out (never \d or \w: those take other digit systems and letters)
_PYTHON_VERSION_RE = re.compile(r"[0-9A-Za-z_.+]+")      # CPython platform._sys_version: r'([\w.+]+)' under re.ASCII
_NUMPY_VERSION_RE = re.compile(r"[0-9A-Za-z.+!_-]+")     # [추정] PEP 440 version text
_BLAS_NAME_RE = re.compile(r"[0-9A-Za-z._+-]+")          # [추정] numpy build-dependency names (meson)
_BLAS_PART_RE = re.compile(r"[\x21-\x2a\x2c\x2f-\x7e]+")  # visible ASCII without the split characters '.', '+', '-'
_MODULE_CODE_NAMES: dict[str, frozenset[str]] = {}


def module_code_names(rel: str) -> frozenset[str]:
    """v2.6 (P3 note): the names `fr.f_code.co_name` can have for a frame of one repo file (_first_repo_frame) - the
    file's code objects: '<module>', every def / async def / class name, and the synthetic names of its lambdas,
    generator expressions and comprehensions.  v2.7 (R3V6A-P203): plus '__annotate__' for a file with annotations (its
    code object from Python 3.14 on), whichever interpreter reads the record.  An unreadable file has no name
    (fail-closed)."""
    if rel not in _MODULE_CODE_NAMES:
        names: set[str] = set()
        try:
            tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
        except (OSError, SyntaxError, ValueError):
            tree = None
        if tree is not None:
            names.add("<module>")
            synthetic = {ast.Lambda: "<lambda>", ast.GeneratorExp: "<genexpr>", ast.ListComp: "<listcomp>",
                         ast.SetComp: "<setcomp>", ast.DictComp: "<dictcomp>"}
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    names.add(node.name)
                elif type(node) in synthetic:
                    names.add(synthetic[type(node)])
                if getattr(node, "annotation", None) is not None or getattr(node, "returns", None) is not None:
                    names.add("__annotate__")
        _MODULE_CODE_NAMES[rel] = frozenset(names)
    return _MODULE_CODE_NAMES[rel]


def _name_form(v: Any) -> bool:
    """A name of a class or function of this code: an ASCII identifier that is no keyword (v2.7, R3V6C-P301 · R3V6A-P301:
    which other characters an identifier may hold depends on the interpreter's Unicode tables - U+200C on 3.13, not on
    3.10 - so one record could read differently on two machines; the frozen files and the builtins use ASCII only)."""
    return isinstance(v, str) and v.isascii() and v.isidentifier() and not keyword.iskeyword(v)


def _rf_counter(rec: dict[str, Any], field: str) -> bool:
    return field in rec and _counter(rec[field]) is not None


def _rf_counter_table(rec: dict[str, Any], field: str) -> bool:
    t = rec.get(field)
    return isinstance(t, dict) and all(isinstance(k, str) and _counter(v) is not None for k, v in t.items())


def _rf_frame(rec: dict[str, Any], _field: str) -> bool:
    mod, line, fn = rec.get("first_repo_module"), rec.get("first_repo_line"), rec.get("first_repo_function")
    if mod is None and line is None and fn is None:
        return True
    return isinstance(mod, str) and mod != "" and line is not None and fn is not None


def _rf_code_name(rec: dict[str, Any], field: str) -> bool:
    fn, mod = rec.get(field), rec.get("first_repo_module")
    if fn is None:
        return True   # the frame rule decides a missing function (all three filled or all None)
    if isinstance(mod, str) and mod in LOCKED_CORE_FILES:
        return isinstance(fn, str) and fn in module_code_names(mod)
    return isinstance(fn, str) and (fn in _SYNTHETIC_CODE_NAMES or _name_form(fn))


def _rf_locked_core(rec: dict[str, Any], field: str) -> bool:
    mod = rec.get("first_repo_module")
    if field not in rec:
        return mod is None   # only the worker's bare MemoryError record has no locked_core (and no module)
    return rec[field] is (isinstance(mod, str) and mod in LOCKED_CORE_FILES)


def _rf_type_name(rec: dict[str, Any], field: str) -> bool:
    v = rec.get(field)
    return v is None or _name_form(v)


def _rf_text(pattern: Any) -> Any:
    def check(rec: dict[str, Any], field: str) -> bool:
        v = rec.get(field)
        return isinstance(v, str) and pattern.fullmatch(v) is not None
    return check


def _rf_parts(rec: dict[str, Any], field: str) -> bool:
    v = rec.get(field)
    return isinstance(v, (list, tuple)) and bool(v) and all(isinstance(p, str) and _BLAS_PART_RE.fullmatch(p) is not None
                                                            for p in v)


_RECORD_FORM_CHECKS: dict[str, Any] = {
    "counter": _rf_counter,
    "counter_table": _rf_counter_table,
    "frame": _rf_frame,
    "code_name": _rf_code_name,
    "locked_core": _rf_locked_core,
    "type_name": _rf_type_name,
    "python_version": _rf_text(_PYTHON_VERSION_RE),
    "numpy_version": _rf_text(_NUMPY_VERSION_RE),
    "blas_name": _rf_text(_BLAS_NAME_RE),
    "blas_parts": _rf_parts,
}


def record_form_problems(kind: str, rec: Any) -> list[str]:
    """v2.6 (R3RC5-P101 · P102 · P103, P3 note): the fields of one record whose form is not one its writer gives, in
    RECORD_FORM_RULES order (a record that is not a table: every field).  Field -> rule (writer lines: RECORD_WRITER_LINES):
      observer   real_projection_calls    present, a native int 0 <= v <= COUNTER_CAP (R3Observer: 0 at __init__, += 1
                 extra_observation_calls  per projection / per KE read; report() writes both and calls_by_phase on
                 calls_by_phase           every receipt that has a report) / a dict of phase name (str) -> such a count.
                                          The callers: classify stage 4 (OBSERVER_COUNTERS_INVALID:<field>), the IN_STEP
                                          binding calls <= steps done (record_identity_problems) and PRE_STEP_OBSERVER_CALLS.
      exception  first_repo_frame         module · line · function all filled (module a non-empty str; the line's own
                                          form = FIRST_REPO_LINE) or all None (_first_repo_frame; the worker's bare
                                          MemoryError record has none of the three).
                 first_repo_function      a code-object name of the module: for a locked-core file one of
                                          module_code_names(file); otherwise a name (_name_form) or a synthetic
                                          name ('<module>', '<lambda>', '<genexpr>', comprehensions).
                 locked_core              exactly `first_repo_module in LOCKED_CORE_FILES` (a bool); absent only with no
                                          module (the bare MemoryError record).
                 python_cause_type        None or type(cause).__name__ = an ASCII identifier that is no keyword (v2.7).
                                          The caller: exception_place_problems (EXCEPTION_PLACE_NOT_ON_SCHEDULE:<FIELD>).
      software_key python_version         platform.python_version(): ASCII letters, digits, '_', '.', '+' only.
                 numpy_version            str(np.__version__): ASCII letters, digits, '.', '+', '!', '_', '-' only.
                 blas_name                numpy's build-dependency name: ASCII letters, digits, '.', '_', '+', '-' only.
                 blas_version             the parts of re.split(r"[.+-]", version): a non-empty list of non-empty parts,
                                          visible ASCII without '.', '+', '-'.
                                          The caller: software_key_change_problems (env_change_eligibility (6))."""
    rows = [r for r in RECORD_FORM_RULES if r[0] == kind]
    if not isinstance(rec, dict):
        return [field for _kind, field, _rule, _w in rows]
    return [field for _kind, field, rule, _w in rows if not _RECORD_FORM_CHECKS[rule](rec, field)]


def software_key_change_problems(k_old: Any, k_new: Any) -> list[str]:
    """v2.6 (R3RC5-P103): the environment-change key check after the v2.5 one (both software keys complete and different
    after whitespace removal).  Each key, whitespace removed (software_key_norm), must have the four software fields in
    a form env_record writes (record_form_problems 'software_key'): a character the writer cannot give (a zero-width or
    format character, a fullwidth letter or digit, another digit system, a '.' inside a BLAS version part) is record
    damage, not a changed environment -> SOFTWARE_KEY_FORM:<old|new>.<field>.  Keys equal with the BLAS name compared
    without case are one environment -> SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE.  A forged version of the writer's own
    form ('3.10.1') still passes (registration limit)."""
    errs: list[str] = []
    folded: list[tuple[Any, ...]] = []
    for side, k in (("old", k_old), ("new", k_new)):
        n = software_key_norm(k)
        rec = dict(zip(SOFTWARE_KEY_FIELDS, n)) if isinstance(n, tuple) and len(n) == len(SOFTWARE_KEY_FIELDS) else None
        errs.extend(f"{SOFTWARE_KEY_FORM}:{side}.{f}" for f in record_form_problems("software_key", rec))
        if rec is not None:
            folded.append(tuple(v.lower() if f == "blas_name" and isinstance(v, str) else v for f, v in rec.items()))
    if not errs and len(folded) == 2 and folded[0] == folded[1]:
        errs.append("SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE")
    return errs


# ---------------------------------------------------------------------------
# 5. Running one arm (registered or smoke)
# ---------------------------------------------------------------------------

_REGISTERED = "registered"


def _receipt_arm_block(spec: dict[str, Any]) -> dict[str, Any]:
    keys = ("tag", "arm_id", "role", "cells", "grid", "seed", "nu_exact", "dt", "dt_hex", "planned_steps", "T_tot", "mu",
            "w_ad", "contact_mode", "y_blade0", "y_b_end_snap", "limit_s")
    blk = {k: spec.get(k) for k in keys}
    blk["phases"] = [[str(p[0]), int(p[1]), float(p[2]), float(p[3]), float(p[4])] for p in spec["phases"]]
    return blk


def build_receipt(spec: dict[str, Any], core: Any, report: Any, *, attempt: int, env: dict[str, Any], code: dict[str, Any],
                  nonfinite_records: list[dict[str, Any]], exception: Any, smoke: bool,
                  postloop_inputs: list[dict[str, Any]] | None = None, lock_check: Any = None,
                  dropped_by_source: Any = None) -> dict[str, Any]:
    core = core if isinstance(core, dict) else None
    recs = list(nonfinite_records or [])
    # v2.4 bundle 2 (R3R2-P203 subcase, Codex Q4 - record only, no judgment): each source's drop count and its first
    # dropped record (the observer's step records · the sanitizer recorder · this receipt's own cap)
    by = dropped_by_source if isinstance(dropped_by_source, dict) else {}
    cut = recs[NONFINITE_CAP] if len(recs) > NONFINITE_CAP else None
    if core is not None:
        status = core.get("status")
    elif isinstance(exception, dict):
        status = f"EXCEPTION:{exception.get('type')}"
    else:
        status = "NO_RESULT"
    rec: dict[str, Any] = {
        **LABELS,
        "schema": RECEIPT_SCHEMA,
        "registration": spec.get("registration", REGISTRATION),
        "study_scope": spec.get("study_scope", STUDY_SCOPE),
        "smoke_test": bool(smoke),
        "smoke_note": SMOKE_NOTE if smoke else None,
        "arm_id": spec["arm_id"],
        "attempt": int(attempt),
        "arm": _receipt_arm_block(spec),
        "status": status,
        "pinch_dwell_completed": core.get("pinch_dwell_completed") if core is not None else False,
        "steps_done": core.get("steps_done") if core is not None else None,
        "sim_time": core.get("sim_time") if core is not None else None,
        "elapsed_s": core.get("elapsed_s") if core is not None else None,
        "ms_per_step": core.get("ms_per_step") if core is not None else None,
        "core_result_raw": core,
        "observer": report,
        "nonfinite_records": recs[:NONFINITE_CAP],
        "nonfinite_dropped": max(0, len(recs) - NONFINITE_CAP),
        "nonfinite_dropped_by_source": {
            "step": by.get("step"),
            "sanitizer": by.get("sanitizer"),
            "receipt_cap": {"dropped": max(0, len(recs) - NONFINITE_CAP),
                            "first": ({"site": cut.get("site"), "path": cut.get("path"), "step": cut.get("step")}
                                      if isinstance(cut, dict) else None)},
        },
        "postloop_inputs": list(postloop_inputs or []),
        "lock_check": lock_check,
        "exception": exception,
        "env": env,
        "env_key": env_key(env),
        "code_sha256": code,
        "input_pin": code_pin(),
    }
    return s3b._sanitize_json(rec)


def run_r3_arm(
    engine: Any,
    spec: dict[str, Any],
    *,
    attempt: int = 1,
    phases_override: list[Any] | None = None,
    y_b_end_snap: Any = _REGISTERED,
    y_blade0_override: float | None = None,
    smoke: bool = False,
    test_hook: Any = None,
) -> dict[str, Any]:
    ok, errs = verify_frozen_pins(REPO)
    if not ok:
        raise RuntimeError(f"TECH_HOLD frozen pins: {errs}")
    phases = [tuple(p) for p in (phases_override if phases_override is not None else spec["phases"])]
    snap = r2.Y_B_END_R2 if (isinstance(y_b_end_snap, str) and y_b_end_snap == _REGISTERED) else y_b_end_snap
    sigma_y = 0.04 * engine.solver.model.E   # same expression as the locked core
    obs = R3Observer(phases, sigma_y, test_hook=test_hook)
    san = SanitizeRecorder()
    post = PostLoopRecorder()
    lock = LockCheckRecorder()
    core_tr = CoreTracker()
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
        "registration": spec.get("registration", REGISTRATION),
        "study_scope": spec.get("study_scope", STUDY_SCOPE),
    }
    kwargs: dict[str, Any] = {"custom_phases": phases, "y_b_end_snap_override": snap}
    if y_blade0_override is not None:
        kwargs["y_blade0_override"] = float(y_blade0_override)
    slots = (
        (s3b.pilot, "project_top_blade_unilateral", lambda real: obs.wrap(real)),
        (s3b, "_sanitize_json", lambda real: san.wrap(real)),
        (s3b, "_run_multifield_7disk_core", lambda real: core_tr.wrap(real)),
        (r2, "compute_lc_jn_corrected_lattice", lambda real: post.wrap("compute_lc_jn_corrected_lattice", real, ("xy", "jn", "g"))),
        (r2, "compute_pinched_subset_and_lambdas", lambda real: post.wrap(
            "compute_pinched_subset_and_lambdas", real,
            ("n_dir_per_disk", "lc_corr_per_disk", "u_el_per_disk", "ke_per_disk", "lc_theta_total", "w_ad"))),
        (r2, "_verify_locked_upstream_hashes", lambda real: lock.wrap(real)),
    )
    originals = [(obj, name, getattr(obj, name)) for obj, name, _mk in slots]
    core = None
    exc_rec = None
    try:
        for (obj, name, real), (_o, _n, mk) in zip(originals, slots):
            setattr(obj, name, mk(real))
        core = r2.run_stage3b_r2_cluster_arm(engine, r2spec, **kwargs)
    except (Exception, TerminationSignal, KeyboardInterrupt) as exc:  # noqa: BLE001 - recorded, then classified
        exc_rec = attribute_exception(exc, core_returned=core_tr.returned, lock_cause=lock.cause, postloop=post.calls,
                                      core_records=san.records)
    finally:
        for obj, name, real in originals:
            setattr(obj, name, real)
    rep = obs.report(core)
    records = obs.nonfinite_records + san.records + nonfinite_walk(rep, site="observer", reason="NONFINITE_OBSERVER")
    spec_r = dict(spec)
    spec_r["phases"] = phases
    spec_r["y_b_end_snap"] = snap
    if y_blade0_override is not None:
        spec_r["y_blade0"] = float(y_blade0_override)
    lock_rec = {"called": lock.called, "cause": lock.cause}
    by_src = {"step": {"dropped": obs.nonfinite_dropped, "first": obs.nonfinite_first_dropped},
              "sanitizer": {"dropped": san.dropped, "first": san.first_dropped}}
    return build_receipt(spec_r, core, rep, attempt=attempt, env=env_record(), code=code_sha256_record(),
                         nonfinite_records=records, exception=exc_rec, smoke=smoke, postloop_inputs=post.calls,
                         lock_check=lock_rec, dropped_by_source=by_src)


def run_smoke(
    engine: Any,
    *,
    cells: int,
    seed: int,
    phases: list[Any],
    y_blade0: float,
    y_b_end_snap: float | None,
    limit_s: float = 3600.0,
    test_hook: Any = None,
    attempt: int = 1,
    dt_nominal: float | None = None,
) -> dict[str, Any]:
    """Short labelled smoke run (never a registered arm, never a cell).  dt_nominal = the nominal dt echoed by the
    frozen arm function (default: the first phase dt); the phases themselves set the step dt.
    v2.8 (CA27-13; first author 12-16 Q1): the gate seed is refused here - a guard in the tests alone does not reach a
    script that calls this function."""
    if int(seed) == GATE_SEED:
        raise ValueError("run_smoke refuses the gate seed: it runs in its registered arms only")
    dt = float(dt_nominal) if dt_nominal is not None else float(phases[0][2])
    ph = [tuple(p) for p in phases]
    spec = {
        "tag": "SMOKE",
        "arm_id": f"SMOKE_C{int(cells)}_S{int(seed)}",
        "role": "smoke_test",
        "cells": int(cells),
        "grid": cm.grid_of(int(cells)),
        "seed": int(seed),
        "nu_exact": None,
        "dt": dt,
        "dt_hex": dt.hex(),
        "phases": ph,
        "planned_steps": int(sum(int(p[1]) for p in ph)),
        "T_tot": _t_tot(ph),
        "mu": 0.5,
        "w_ad": 0.0,
        "contact_mode": "legacy_node",
        "y_blade0": float(y_blade0),
        "y_b_end_snap": y_b_end_snap,
        "limit_s": float(limit_s),
        "registration": SMOKE_REGISTRATION,
        "study_scope": SMOKE_STUDY_SCOPE,
    }
    return run_r3_arm(engine, spec, attempt=attempt, phases_override=ph, y_b_end_snap=y_b_end_snap,
                      y_blade0_override=float(y_blade0), smoke=True, test_hook=test_hook)


def cause_from_status(status: Any) -> str | None:
    if status in COMPLETE_STATUSES or status in EARLY_EXIT_STATUSES:
        return "NORMAL"
    if status == "TIME_LIMIT":
        return "TIME_LIMIT"
    if isinstance(status, str) and status.startswith("EXCEPTION:"):
        t = status.split(":", 1)[1]
        if t == "MemoryError":
            return "MEMORY"
        if t in ("TerminationSignal", "KeyboardInterrupt"):
            return "SIGNAL"
        return "EXCEPTION"
    return None


def build_run_record(arm_id: str, *, attempt: int, cause: str, env_key: Any, input_pin: str, exception: Any = None,
                     job_id: Any = None, env_change_reason: str | None = None,
                     earlier_job_states: dict[str, str] | None = None) -> dict[str, Any]:
    """Run record (실행 기록): arm ID · attempt · input pin · termination cause - kept apart from the receipt.
    v2.7: earlier_job_states = the accounting states of the arm's earlier attempts' jobs that the --run guard read when
    it allowed this attempt (job_states_of)."""
    return s3b._sanitize_json({
        "schema": RUN_RECORD_SCHEMA,
        "label": cm.LABEL,
        "physics_result": False,
        "arm_id": str(arm_id),
        "attempt": int(attempt),
        "input_pin": input_pin,
        "cause": cause,
        "exception": exception,
        "env_key": env_key,
        "job_id": None if job_id in (None, "") else str(job_id),
        "env_change_reason": env_change_reason,
        "earlier_job_states": dict(earlier_job_states or {}),
    })


def _job_states_ok(v: Any) -> bool:
    return isinstance(v, dict) and all(isinstance(k, str) and _JOB_ID_RE.match(k) and isinstance(x, str)
                                       and re.fullmatch(r"[A-Z_]+", x) for k, x in v.items())


# ---------------------------------------------------------------------------
# 5b. Write-time hashes of an attempt's two records (v2.7: R3V6C-P101 · P103-P106 · R3V6A-P101-P104)
# ---------------------------------------------------------------------------
# The worker notes the sha256 of a record's bytes BEFORE the record lands, in <arm>/attempt_<n>.record_hashes.json
# beside the attempt folder, and closes the note after its last record.  Every reader compares the bytes on disk with the
# note.  Because of that order an interruption can leave one state only: the last noted write has not landed.
#   the noted bytes on disk                     the record as the worker wrote it
#   last note not landed, attempt not closed    an unfinished record: as if that write had not begun (registration L346: no
#                                               receipt -> the run record and the accounting decide)
#   any other bytes, a noted record gone, a     independent record damage (L350 '해시 어긋남' · '원인으로 설명되지 않는 결측')
#   record without its hash, no readable note   = TECH-tool, no rerun permission
# Changing a record and its note together is outside this check (nothing in the folder could show it).

def record_hashes_path(at_dir: Path) -> Path:
    at_dir = Path(at_dir)
    return at_dir.with_name(at_dir.name + RECORD_HASHES_SUFFIX)


class AttemptWriter:
    """The one writer of an attempt's records: hash noted first, then the record, both by atomic replacement."""

    def __init__(self, at_dir: Path) -> None:
        self.at_dir = Path(at_dir)
        self.writes: list[dict[str, str]] = []

    def _note(self, *, closed: bool) -> None:
        _atomic_write_json(record_hashes_path(self.at_dir), {**RECORD_HASHES_HEAD, "closed": closed, "writes": self.writes})

    def write(self, name: str, obj: Any) -> None:
        """Raises with nothing changed under the record's name; a write that failed is not noted again."""
        data = _json_bytes(obj)
        before, noted = self.writes, [*self.writes, {"file": name, "sha256": hashlib.sha256(data).hexdigest()}]
        try:
            self.writes = noted
            self._note(closed=False)
            _atomic_write_bytes(self.at_dir / name, data)
        except BaseException as exc:
            self.writes = before
            if _bytes_or_none(self.at_dir / name) == data:   # the error came after the record had taken its name
                self.writes = noted
                if isinstance(exc, OSError):
                    return
            raise

    def close(self) -> None:
        """After the last record: from now on only the noted bytes are this attempt's records."""
        self._note(closed=True)


def read_attempt_files(arm_dir: Path, n: int) -> dict[str, bytes | None]:
    """One attempt's two records and its hash note as bytes that belong together: the note is read before and after the
    records, again while it changed (a worker may write its endings in between)."""
    at = Path(arm_dir) / f"attempt_{int(n)}"
    got: dict[str, bytes | None] = {}
    for _ in range(20):
        note = _bytes_or_none(record_hashes_path(at))
        got = {**{name: _bytes_or_none(at / name) for name in BOUND_RECORDS}, RECORD_HASHES_SUFFIX: note}
        if _bytes_or_none(record_hashes_path(at)) == note:
            break
    return got


def attempt_numbers(arm_dir: Path) -> list[int]:
    """Attempts with a folder or with a hash note (a note without its folder = a removed attempt)."""
    nums: set[int] = set()
    for at in Path(arm_dir).iterdir():
        m = ATTEMPT_DIR_RE.match(at.name) if at.is_dir() else ATTEMPT_HASHES_RE.match(at.name)
        if m:
            nums.add(int(m.group(1)))
    return sorted(nums)


def _parse_note(raw: bytes) -> dict[str, Any] | None:
    """A hash note of the form AttemptWriter gives it, or None."""
    try:
        o = _loads_json_strict(raw)
    except Exception:  # noqa: BLE001 - unreadable = not a note
        return None
    if not isinstance(o, dict) or set(o) != {*RECORD_HASHES_HEAD, "closed", "writes"}:
        return None
    writes = o["writes"]
    ok = (_jdump({k: o[k] for k in RECORD_HASHES_HEAD}) == _jdump(RECORD_HASHES_HEAD) and type(o["closed"]) is bool
          and isinstance(writes, list) and bool(writes)
          and all(isinstance(w, dict) and set(w) == {"file", "sha256"} and w["file"] in BOUND_RECORDS and _is_hex64(w["sha256"])
                  for w in writes))
    return o if ok else None


def record_binding(files: dict[str, bytes | None]) -> dict[str, Any]:
    """The records of one attempt against its hash note (the table above).

    faults      codes of record damage: RECORD_HASH_MISMATCH / RECORD_MISSING_AFTER_WRITE / RECORD_HASH_ABSENT:<file>,
                RECORD_HASHES_INVALID (the note itself).  A noted write that has not landed is none.
    open_end    the run record's ending has not landed (the receipt is the last noted write, or the ending is noted only):
                a receipt that is there, bound by its hash, says how the arm ended.
    closed      as noted."""
    out: dict[str, Any] = {"faults": [], "open_end": False, "closed": False}
    raw = files.get(RECORD_HASHES_SUFFIX)
    on_disk = {name: None if files.get(name) is None else hashlib.sha256(files[name] or b"").hexdigest() for name in BOUND_RECORDS}
    if raw is None:
        out["faults"] = [f"RECORD_HASH_ABSENT:{name}" for name in BOUND_RECORDS if on_disk[name] is not None]
        return out
    note = _parse_note(raw)
    if note is None:
        out["faults"] = ["RECORD_HASHES_INVALID"]
        return out
    last = note["writes"][-1]["file"]
    cut = None   # the record whose last noted write has not landed
    for name in BOUND_RECORDS:
        shas = [w["sha256"] for w in note["writes"] if w["file"] == name]
        now = on_disk[name]
        if now == (shas[-1] if shas else None):
            continue
        before = shas[-2] if len(shas) > 1 else None
        if shas and name == last and note["closed"] is False and now == before:
            cut = name
        elif not shas:
            out["faults"].append(f"RECORD_HASH_ABSENT:{name}")
        else:
            out["faults"].append(f"RECORD_{'MISSING_AFTER_WRITE' if now is None else 'HASH_MISMATCH'}:{name}")
    out["closed"] = note["closed"]
    out["open_end"] = last == RECEIPT_NAME or cut == RUN_RECORD_NAME
    return out


# ---------------------------------------------------------------------------
# 6. Cross checks (C-0 ten + calls / per-phase / e_scale / rows) and L-A judgment
# ---------------------------------------------------------------------------

def _count_short_by(got: Any, want: Any, k: int) -> bool:
    """v2.4 bundle 2 (R3RC-P301): got = want (k = 0: the v2.3 comparison), or at most k short - each located on_step
    failure of that phase may stop one call before its count (an observer MemoryError = TECH-resource wherever it occurs)."""
    g, w = _int(got), _int(want)
    if k <= 0:
        return g == w
    return g is not None and w is not None and w - k <= g <= w


def _blade_diag_match(per_phase: Any, bd: Any, lost: dict[str, int] | None = None) -> bool:
    """Observer per-phase calls · positive-j counts · maximum j = r2's blade diagnostics.  v2.4 bundle 2 (R3RC-P301):
    `lost[p]` located on_step failures of phase p explain at most that many missing calls / positive j counts and a
    maximum j at or below r2's (both finite); a phase the observer never entered only when all its steps are lost."""
    lost = lost or {}
    if not isinstance(bd, dict) or not isinstance(per_phase, dict):
        return False
    for name, st in per_phase.items():
        ent = bd.get(name)
        if not isinstance(ent, dict) or not isinstance(st, dict):
            return False
        k = lost.get(name, 0)
        if not _count_short_by(st.get("calls"), ent.get("steps"), k):
            return False
        if not _count_short_by(st.get("n_jbn_positive"), ent.get("n_jbn_positive"), k):
            return False
        if not _bit_eq(ent.get("max_jbn"), st.get("max_jbn")):
            mo, mk = _fin(st.get("max_jbn")), _fin(ent.get("max_jbn"))
            if not (k > 0 and mo is not None and mk is not None and mo <= mk):
                return False
    for name in ("PINCH", "DWELL", "RELEASE", "HOLD_FREE"):
        if name in per_phase:
            continue
        ent = bd.get(name)
        if isinstance(ent, dict) and _int(ent.get("steps")) not in (0, None):
            if not _int(ent.get("steps")) <= lost.get(name, 0):
                return False
    return True


def step_record_scope(receipt: Any) -> dict[str, Any]:
    """Steps and phases a step-site non-finite record touches (R3T-P101: the scope of the row exemptions).

    A NaN step never enters the per-phase positive sums (w > 0 is false for NaN), so only a +-inf step makes its
    phase's per-phase totals derived; the global observer total (max(w, 0) over every step) is derived by any."""
    rec = receipt if isinstance(receipt, dict) else {}
    recs = [r for r in (rec.get("nonfinite_records") or []) if isinstance(r, dict) and r.get("site") == "step"]
    steps = {int(s) for s in (_int(r.get("step")) for r in recs) if s is not None}
    inf_phases = {str(r.get("phase")) for r in recs if r.get("kind") in ("+inf", "-inf")}
    return {"steps": steps, "inf_phases": inf_phases, "any": bool(recs)}


def row_problems(obs: dict[str, Any], phases: list[Any], *, skip_steps: set[int] | None = None,
                 skip_phases: set[str] | None = None, skip_total: bool = False,
                 lost_by_phase: dict[str, int] | None = None) -> list[str]:
    """Positive-step rows: arithmetic re-done inside each row, order, phase bounds, counts and sums (R3P-201).

    v2 (R3T-P101 / P102): a non-finite step exempts only its own row, its own phase's totals (+-inf) and the global
    total; the other phases' counts and sums are compared.  The drop counter is range-checked: rows are dropped only
    at the cap, and kept + dropped = the per-phase positive counts.
    v2.1: a row's step, phase step and node count are native ints (R3PA-P303).  An on_step failure recorded with its
    place (R3PA-P201) came after its phase's count and sum went up, so it loses at most the row of its own step:
    `lost_by_phase[p]` records explain at most that many missing rows of phase p (that phase's row sum is not
    compared), and a phase with a kept row - or a dropped one - still has its maximum position.
    v2.4 bundle 2 (R3V23-P105): each phase maximum is its own rows' - max_at_step = phase start + max_at_phase_step - 1,
    and the first row of the largest w (strict >) holds the maximum, its phase step and step, K_before, W_b, node count
    and ULP ratio (w / ulp(K_before) for a finite K_before > 0, else null; an overflow is null too).  Rows cut at the cap
    bind what they still show (the maximum at a kept row = that row; at a later step = above every kept row of its
    phase); a phase with a located on_step failure binds only 'not below any kept row'; a phase with a non-finite step
    record (its row is not read) is not compared."""
    probs: list[str] = []
    rows = obs.get("positive_rows")
    if not isinstance(rows, list):
        return ["ROW_LIST_MISSING"]
    per = obs.get("per_phase") if isinstance(obs.get("per_phase"), dict) else {}
    bounds = {}
    for (name, lo, hi), p in zip(phase_bounds(phases), phases):
        bounds[name] = (lo, hi, int(p[1]), float(p[3]), float(p[4]))
    skip = set(skip_steps or ())
    skp = set(skip_phases or ())
    lost_ph = {k: v for k, v in (lost_by_phase or {}).items() if isinstance(v, int) and v > 0}
    lost_rows = sum(lost_ph.values())
    if len(rows) > POS_ROW_CAP:
        probs.append("ROW_CAP_EXCEEDED")
    prev = 0
    sums: dict[str, float] = {}
    counts: dict[str, int] = {}
    total = 0.0
    prow: dict[str, list[tuple[Any, Any, dict[str, Any], list[float]]]] = {}   # v2.4 bundle 2: the rows read per phase
    unread_ph: set[str] = set()
    for r in rows:
        if not isinstance(r, dict) or r.get("phase") not in bounds:
            probs.append("ROW_PHASE")
            continue
        lo, hi, n, vx, vy = bounds[r["phase"]]
        if any(_counter(r.get(k)) is None for k in ("step", "phase_step", "n_mass_nodes")):
            probs.append("ROW_INT_TYPE")   # v2.1 (R3PA-P303): not a bool, not an integral float
        s = _int(r.get("step"))
        sp = _int(r.get("phase_step"))
        if s is None or s <= prev:
            probs.append("ROW_ORDER")
        prev = s if s is not None else prev
        if sp is None or sp < 1 or sp > n:
            probs.append("ROW_PHASE_STEP_RANGE")
        elif s is not None and s != lo + sp - 1:
            probs.append("ROW_STEP_PHASE_MISMATCH")
        if s in skip:
            unread_ph.add(r["phase"])
            continue
        vals = [_fin(r.get(k)) for k in ("j_bn", "j_bt", "k_before", "k_after", "w_b", "w_blade")]
        if any(v is None for v in vals):
            probs.append("ROW_VALUE_TYPE")
            unread_ph.add(r["phase"])
            continue
        j_bn, j_bt, kb, ka, wb, wv = vals
        w_b2 = cm.blade_work_step(j_bn, j_bt, vx, vy)
        if w_b2.hex() != float(wb).hex():
            probs.append("ROW_ARITH_W_B")
        w2 = (ka - kb) - w_b2
        if w2.hex() != float(wv).hex():
            probs.append("ROW_ARITH_W")
        if not wv > 0.0:
            probs.append("ROW_NOT_POSITIVE")
        sums[r["phase"]] = sums.get(r["phase"], 0.0) + wv
        counts[r["phase"]] = counts.get(r["phase"], 0) + 1
        total += wv
        prow.setdefault(r["phase"], []).append((s, sp, r, vals))
    last_kept = max((x for x in (_int(r.get("step")) for r in rows if isinstance(r, dict)) if x is not None), default=None)
    per_counts: dict[str, int] = {}
    for name, st in per.items():
        if not isinstance(st, dict):
            probs.append("ROW_PER_PHASE")
            continue
        k = _counter(st.get("n_w_blade_positive"))
        if k is None:
            probs.append("ROW_PER_PHASE_COUNT_INVALID")
            continue
        per_counts[name] = k
    dropped = _counter(obs.get("positive_rows_dropped"))
    if dropped is None:
        probs.append("ROW_DROPPED_INVALID")
    elif dropped > 0:
        tot = sum(per_counts.values())
        if len(rows) != POS_ROW_CAP or len(per_counts) != len(per) or not tot - lost_rows <= len(rows) + dropped <= tot:
            probs.append("ROW_DROPPED_IMPOSSIBLE")
    else:
        for name, st in per.items():
            if not isinstance(st, dict) or name in skp or name not in per_counts:
                continue
            k_lost = lost_ph.get(name, 0)
            if not per_counts[name] - k_lost <= counts.get(name, 0) <= per_counts[name]:
                probs.append("ROW_COUNT")
            if not k_lost and not _bit_eq(sums.get(name, 0.0), st.get("sum_w_blade_positive")):
                probs.append("ROW_SUM")
        if not skip_total and not _bit_eq(total, obs.get("sum_pos_blade_observed")):
            probs.append("ROW_TOTAL")
    for name, st in per.items():
        if not isinstance(st, dict) or name not in bounds or name not in per_counts:
            continue
        n = bounds[name][2]
        k = per_counts[name]
        at = st.get("max_at_phase_step")
        if k == 0:
            if at is not None or not _bit_eq(st.get("max_w_blade_positive"), 0.0):
                probs.append("ROW_MAX_ZERO_CONTRADICTION")
        elif at is None:
            if k > lost_ph.get(name, 0):   # unset only when every positive step of the phase was lost (v2.1)
                probs.append("ROW_MAX_POSITION_MISSING")
        elif _int(at) is None or not 1 <= int(at) <= n:
            probs.append("ROW_MAX_POSITION_RANGE")
        probs.extend(_row_max_problems(st, k, bounds[name][0], prow.get(name, []), last_kept, dropped,
                                       lost=name in lost_ph, unread=name in skp or name in unread_ph))
    return sorted(set(probs), key=probs.index)


def _row_is_max(st: dict[str, Any], x: tuple[Any, Any, dict[str, Any], list[float]]) -> bool:
    """v2.4 bundle 2 (R3V23-P105): the phase maximum's fields = this row's (the observer writes both in one pass)."""
    s, sp, r, vals = x
    kb, wb, w = vals[2], vals[4], vals[5]
    ulp = None
    if math.isfinite(kb) and kb > 0.0:
        u = w / math.ulp(kb)
        ulp = u if math.isfinite(u) else None   # an overflowed ratio is stored null (with its observer record)
    nm = _counter(st.get("n_mass_nodes_at_max"))
    return bool(_bit_eq(st.get("max_w_blade_positive"), w) and _int(st.get("max_at_phase_step")) == sp
                and _int(st.get("max_at_step")) == s and _bit_eq(st.get("k_before_at_max"), kb)
                and _bit_eq(st.get("w_b_at_max"), wb) and nm is not None and nm == _counter(r.get("n_mass_nodes"))
                and _bit_eq(st.get("ulp_ratio_at_max"), ulp))


def _row_max_problems(st: dict[str, Any], k: int, lo: int, mine: list[Any], last_kept: int | None, dropped: int | None,
                      *, lost: bool, unread: bool) -> list[str]:
    """v2.4 bundle 2 (R3V23-P105): one phase's maximum <-> its position and its own positive rows (row_problems)."""
    out: list[str] = []
    at, ms = st.get("max_at_phase_step"), st.get("max_at_step")
    if not lost and ((at is None) != (ms is None) or (at is not None and (
            _int(at) is None or _int(ms) is None or _int(ms) != lo + _int(at) - 1))):
        out.append("ROW_MAX_POSITION_MISMATCH")
    if k < 1 or at is None or unread or dropped is None:
        return out
    mx = _fin(st.get("max_w_blade_positive"))
    if lost:
        if st.get("max_w_blade_positive") is not None and not (mx is not None and all(mx >= x[3][5] for x in mine)):
            out.append("ROW_MAX_ROW_MISMATCH")
        return out
    best = None
    for x in mine:
        if best is None or x[3][5] > best[3][5]:
            best = x
    if dropped == 0:
        if len(mine) == k and not (best is not None and _row_is_max(st, best)):
            out.append("ROW_MAX_ROW_MISMATCH")
    elif _int(ms) is not None and last_kept is not None and _int(ms) <= last_kept:
        if not (best is not None and _row_is_max(st, best)):   # the maximum's row was kept: it is the first largest
            out.append("ROW_MAX_ROW_MISMATCH")
    elif not (mx is not None and all(mx > x[3][5] for x in mine)):   # a dropped later row replaced every kept one
        out.append("ROW_MAX_ROW_MISMATCH")
    return out


def receipt_row_problems(receipt: dict[str, Any], derived: Any = frozenset()) -> list[str]:
    """row_problems with the exemptions this receipt's own step records give (one place for crosscheck and the classifier)."""
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else {}
    arm = receipt.get("arm") if isinstance(receipt.get("arm"), dict) else {}
    phases = arm.get("phases") if isinstance(arm.get("phases"), list) else []
    scope = step_record_scope(receipt)
    # v2.1 (R3PA-P201): an on_step failure recorded with its place may leave the row of its own step unwritten (its
    # phase's count and sum already went up): that phase's row sum and the global total are derived from that cause,
    # its row count is bounded by the records (sort-first 3: the comparisons the cause did not produce still stand)
    xf_ok, xf = extra_failures_check(obs, phases)
    lost = [e for e in xf if e.get("which") == "on_step"] if xf_ok else []
    lost_by_phase: dict[str, int] = {}
    for e in lost:
        if isinstance(e.get("phase"), str):
            lost_by_phase[e["phase"]] = lost_by_phase.get(e["phase"], 0) + 1
    return row_problems(obs, phases, skip_steps=scope["steps"], skip_phases=scope["inf_phases"],
                        skip_total=bool(scope["any"] or lost or "positive_rows_totals" in set(derived or ())),
                        lost_by_phase=lost_by_phase)


def crosscheck(receipt: dict[str, Any], derived: Any = frozenset()) -> dict[str, bool | None]:
    """The registration's cross checks on stored raw values (None = derived from a confirmed cause, not compared)."""
    der = set(derived or ())
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else {}
    core = receipt.get("core_result_raw") if isinstance(receipt.get("core_result_raw"), dict) else {}
    arm = receipt.get("arm") if isinstance(receipt.get("arm"), dict) else {}
    phases = arm.get("phases") if isinstance(arm.get("phases"), list) else []
    ls = core.get("ledger_summary") if isinstance(core.get("ledger_summary"), dict) else {}
    exp = expected_calls(core.get("steps_done"), core.get("exited_disks"), phases)
    cc: dict[str, bool | None] = {}
    cc["dt_matches_phase"] = obs.get("dt_matches_phase") is True
    cc["blade_velocity_matches_phase"] = obs.get("blade_velocity_matches_phase") is True
    cc["calls_match_expected"] = bool(exp["s_last"] is not None and _int(obs.get("real_projection_calls")) == exp["s_last"]
                                      and _int(obs.get("unmapped_calls")) == 0)
    cbp = obs.get("calls_by_phase") if isinstance(obs.get("calls_by_phase"), dict) else None
    lost = on_step_lost(obs, phases)   # v2.4 bundle 2 (R3RC-P301): each may stop one call before its phase count
    cc["calls_by_phase_match_expected"] = bool(
        cbp is not None and set(cbp) <= set(exp["per_phase"])
        and all(_count_short_by(cbp.get(n, 0), v, lost.get(n, 0)) for n, v in exp["per_phase"].items())
    )
    cc["blade_steps_match_r2_diag"] = _blade_diag_match(obs.get("per_phase"), core.get("blade_projection_diag"), lost)
    lo = obs.get("loads_observed") if isinstance(obs.get("loads_observed"), dict) else {}
    for q in LOADS:
        key = f"{q}_bit_equal"
        cc[key] = None if key in der else _bit_eq(lo.get(q), core.get(q))
    cc["sum_pos_blade_bit_equal"] = None if "sum_pos_blade_bit_equal" in der else _bit_eq(obs.get("sum_pos_blade_observed"),
                                                                                         ls.get("sum_pos_blade"))
    cc["e_scale_matches_ledger"] = None if "e_scale_matches_ledger" in der else bool(
        obs.get("e_scale_status") == "OK" and _bit_eq(obs.get("e_scale_observed"), ls.get("e_scale")))
    cc["positive_rows_consistent"] = not receipt_row_problems(receipt, der)
    return cc


def crosscheck_aggregates(obs: dict[str, Any], core: dict[str, Any]) -> dict[str, Any]:
    """Sum · count · maximum · maximum position only (what the aggregate checks can see)."""
    per = obs.get("per_phase") if isinstance(obs.get("per_phase"), dict) else {}
    ls = core.get("ledger_summary") if isinstance(core.get("ledger_summary"), dict) else {}
    out: dict[str, Any] = {}
    for name, st in sorted(per.items()):
        out[name] = (_int(st.get("n_w_blade_positive")), float(st.get("sum_w_blade_positive") or 0.0).hex(),
                     float(st.get("max_w_blade_positive") or 0.0).hex(), st.get("max_at_phase_step"))
    out["observer_total"] = float(obs.get("sum_pos_blade_observed") or 0.0).hex()
    out["kernel_total"] = float(ls.get("sum_pos_blade") or 0.0).hex()
    return out


def _nf_paths(receipt: dict[str, Any]) -> set[str]:
    return {str(r.get("path")) for r in (receipt.get("nonfinite_records") or [])
            if isinstance(r, dict) and r.get("site") in ("core_return", "r2_return")}


def judge_la(receipt: dict[str, Any]) -> dict[str, Any]:
    core = receipt.get("core_result_raw") if isinstance(receipt.get("core_result_raw"), dict) else {}
    nfp = {f"ledger_summary.{p.split('ledger_summary.', 1)[1]}" for p in _nf_paths(receipt) if p.startswith("ledger_summary.")}
    a = la_a_check(core.get("ledger_summary"), nonfinite_paths=nfp)
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else {}
    b_status, nvb = la_b_status(obs)
    inj = obs.get("injection_log") if isinstance(obs.get("injection_log"), dict) else {}
    rows = obs.get("positive_rows") if isinstance(obs.get("positive_rows"), list) else []
    measured = [{"step": r.get("step"), "measured": r.get("w_blade"), "target": inj.get(str(r.get("step")))} for r in rows
                if isinstance(r, dict)]
    return {"a": a, "b": {"pass": bool(b_status == "OK" and obs.get("e_scale_status") == "OK"), "n_viol_b": nvb,
                          "status": b_status, "ratio_max_b_record_only": obs.get("ratio_max_b"), "measured_rows": measured}}


def ke_flag_operands_nonfinite(receipt: dict[str, Any]) -> bool:
    return any(_top(p) in KE_FLAG_OPERANDS for p in _nf_paths(receipt))


# ---------------------------------------------------------------------------
# 7. Classification of one attempt (first separation, TECH <-> FAIL table)
# ---------------------------------------------------------------------------

def _r2spec(spec: dict[str, Any]) -> dict[str, Any]:
    return {"arm_id": spec["arm_id"], "registration": spec.get("registration", REGISTRATION),
            "study_scope": spec.get("study_scope", STUDY_SCOPE), "cells": int(spec["cells"]), "seed": int(spec["seed"]),
            "mu": 0.5, "w_ad": 0.0, "w_star": 0.0, "sigma_c": cm.SIGMA_C_DEFAULT, "dt_nominal": float(spec["dt"]),
            "dt_eff": float(spec["dt"]), "n_sub": 1, "planned_steps": int(spec["planned_steps"])}


def _map_r2_code(code: str) -> tuple[tuple[str, ...], str]:
    """Code -> (sub-paths read, class); '{g}' in a sub-path = the code's first group (R3T-P101)."""
    for rx, fields, cls in R2_CODE_TABLE:
        m = rx.match(code)
        if m:
            g1 = m.group(1) if (m.groups() and m.group(1) is not None) else ""
            if fields is None:
                return ((g1,) if g1 else ()), cls
            return tuple(f.replace("{g}", g1) for f in fields), cls
    return (), _TOOL


def _norm_code(code: str) -> str:
    return str(code).split(":", 1)[0]


def compute_identity(receipt: dict[str, Any]) -> dict[str, Any] | None:
    recs = [r for r in (receipt.get("nonfinite_records") or []) if isinstance(r, dict)]
    recs = sorted(recs, key=lambda r: (r.get("step") is None, _int(r.get("step")) or 0))
    ident: dict[str, Any] = {}
    if recs:
        f = recs[0]
        ident["nonfinite_first"] = {k: f.get(k) for k in ("reason", "site", "path", "phase", "phase_step", "step", "kind")}
    ex = receipt.get("exception")
    if isinstance(ex, dict):
        ident["exception"] = {k: ex.get(k) for k in _IDENTITY_EXCEPTION_KEYS}
        pl = [p for p in (receipt.get("postloop_inputs") or []) if isinstance(p, dict) and p.get("nonfinite")]
        if pl:
            ident["exception"]["postloop_nonfinite"] = [{"fn": p.get("fn"), "nonfinite": p.get("nonfinite")} for p in pl]
    return ident or None


_IDENTITY_EXCEPTION_KEYS = ("type", "first_repo_module", "first_repo_line", "timing", "phase", "phase_step", "steps_done",
                            "message")


def run_record_identity(rr: Any) -> dict[str, Any] | None:
    """Identity of an attempt without a receipt (R3T-P106): the run record's exception, the same keys as a receipt."""
    ex = rr.get("exception") if isinstance(rr, dict) else None
    if not isinstance(ex, dict):
        return None
    return {"exception": {k: ex.get(k) for k in _IDENTITY_EXCEPTION_KEYS}}


def identity_complete(ident: Any) -> bool:
    """A repeat can be a deterministic FAIL only on complete evidence (R3T-P106): every identity key present, not null.

    Non-finite record: reason · site · path · kind (and phase · phase step · step for a step value; 'AT_RETURN' for a
    returned value).  Exception: type · first repo module · line · timing (and phase · phase step · steps done in a step)."""
    if not isinstance(ident, dict) or not ident or set(ident) - {"nonfinite_first", "exception"}:
        return False
    nf = ident.get("nonfinite_first")
    if nf is not None:
        if not isinstance(nf, dict):
            return False
        if not all(isinstance(nf.get(k), str) and nf.get(k) for k in ("reason", "site", "path", "kind")):
            return False
        if nf.get("kind") not in NONFINITE_KINDS:
            return False
        # v2.4 bundle 2 (R3V23-P104): only the written forms - a site of the pattern, the source's own reason, a step
        # place of native ints >= 1 (never a bool, 0 or an integral float)
        site = nf.get("site")
        if not _SITE_RE.match(site):
            return False
        if site == "step":
            if not (nf.get("reason") == "NONFINITE_STEP_VALUE" and isinstance(nf.get("phase"), str) and nf.get("phase")
                    and _counter(nf.get("phase_step")) not in (None, 0) and _counter(nf.get("step")) not in (None, 0)):
                return False
        elif not (nf.get("phase") == "AT_RETURN" and nf.get("phase_step") is None and nf.get("step") is None
                  and nf.get("reason") == _source_reason(site)):
            return False
    ex = ident.get("exception")
    if ex is not None:
        if not isinstance(ex, dict):
            return False
        if not all(isinstance(ex.get(k), str) and ex.get(k) for k in ("type", "first_repo_module", "timing")):
            return False
        # v2.4 bundle 2 (R3V23-P104): a repo line is a native int >= 1; the timing one of the three the arm runner
        # writes; inside a step: a phase name, a phase step >= 1 and steps done >= 0 as native ints
        if _counter(ex.get("first_repo_line")) in (None, 0):
            return False
        if ex.get("timing") not in EXCEPTION_TIMINGS:
            return False
        if ex.get("timing") == "IN_STEP" and not (isinstance(ex.get("phase"), str) and ex.get("phase")
                                                  and _counter(ex.get("phase_step")) not in (None, 0)
                                                  and _counter(ex.get("steps_done")) is not None):
            return False
    return nf is not None or ex is not None


def identity_gate(ident: Any) -> str:
    if not isinstance(ident, dict):
        return "L"
    if "exception" in ident:
        return "L"
    f = ident.get("nonfinite_first") or {}
    if f.get("site") == "step":
        return "L"
    path = str(f.get("path") or "")
    if path.startswith("loads_observed."):
        path = path.split(".", 1)[1]
    top = _top(path)
    if top in C_FIELDS:
        return "C"
    if top in NEG_FIELDS:
        return "NEG"
    return "L"


def _source_reason(site: Any) -> str:
    """v2.4 bundle 2 (R3V23-P104): the reason each source writes - the observer's report walk NONFINITE_OBSERVER (run_r3_arm),
    every sanitizer site (core · r2 · other) NONFINITE_AT_RETURN (SanitizeRecorder; step values: NONFINITE_STEP_VALUE)."""
    return "NONFINITE_OBSERVER" if site == "observer" else "NONFINITE_AT_RETURN"


def nonfinite_record_ok(r: Any) -> bool:
    """Pre-sanitize record form (R3T-P106: a record without its kind / place is not repeat evidence).
    v2.4 bundle 2 (R3V23-P104): each source with its own reason (an observer record with the return reason, or a return
    record with the observer's, is not a record the arm writes)."""
    if not isinstance(r, dict) or set(r) != {"reason", "site", "path", "phase", "phase_step", "step", "kind"}:
        return False
    site = r.get("site")
    if not (isinstance(site, str) and _SITE_RE.match(site)) or r.get("kind") not in NONFINITE_KINDS:
        return False
    if not (isinstance(r.get("path"), str) and r.get("path")):
        return False
    if site == "step":
        return bool(r.get("reason") == "NONFINITE_STEP_VALUE" and isinstance(r.get("phase"), str) and r.get("phase")
                    and _counter(r.get("phase_step")) not in (None, 0) and _counter(r.get("step")) not in (None, 0))
    return bool(r.get("reason") == _source_reason(site) and r.get("phase") == "AT_RETURN"
                and r.get("phase_step") is None and r.get("step") is None)


# v2.1 (R3PA-P101): the six places the observer reads in one projection call (registration section 6-4 '읽는 자리')
STEP_RECORD_FIELDS = ("K_before", "K_after", "j_bn", "j_bt", "W_b", "w_blade")
# v2.4 bundle 2 (R3V23-P104): the order the observer writes one call's records (on_step: j_bn · j_bt · K_before · K_after
# in its record loop, then W_b, then w_blade)
_STEP_FIELD_ORDER = {"j_bn": 0, "j_bt": 1, "K_before": 2, "K_after": 3, "W_b": 4, "w_blade": 5}
# v2.4 bundle 2 (R3V23-P104): r2's own top-level return keys = the frozen r2 module's res_out.update(...) keys and the keys
# of compute_pinched_subset_and_lambdas' returned dict (run_stage3b_r2_cluster_arm L604-629).  r2's sanitizer call
# (site r2_return) re-sanitizes a copy of the core's already sanitized result, so it can find a non-finite value only
# there; every other top-level key is the core's (site core_return).  The test module derives the same set by AST.
R2_OWN_TOP_KEYS = frozenset({
    "posthoc_amendment", "amendment_id", "y_blade0", "y_b_end_r2", "y_rel_end_r2", "L_c_jn_per_disk_raw",
    "L_c_jn_total_raw", "n_pos_am_nodes_dwell_end_per_disk", "n_distinct_am_dir_dwell_end_per_disk",
    "L_c_jn_corrected_per_disk", "ke_apic_release_start_per_disk", "ke_release_start_sum_consistent",
    "blade_projection_diag", "dwell_second_half_diag", "L_c_jn_corrected_total", "pinched_disk_ids_dwell_end",
    "n_pinched_dwell_end", "u_el_total_release_start_cluster", "u_el_pinched_release_start", "ke_pinched_release_start",
    "ke_over_e_tot_pinched_release_start", "Lambda_jn_pinched_el", "Lambda_theta_pinched_el",
})


def locate_step(phases: Any, k: Any) -> tuple[str, int] | None:
    """v2.4 bundle 2 (R3R3-P201): (phase, phase step) of global step k in the phase table (the observer's locate), or
    None for anything but a native int 1 ... total steps."""
    if type(k) is not int or k < 1:
        return None
    lo = 1
    for p in phases or []:
        n = _int(p[1]) if isinstance(p, (list, tuple)) and len(p) >= 2 else None
        if n is None:
            return None
        if k <= lo + n - 1:
            return str(p[0]), k - lo + 1
        lo += n
    return None


EXCEPTION_PLACE_PREFIX = "EXCEPTION_PLACE_NOT_ON_SCHEDULE"   # v2.5 (R3RC4-P101): registration L350 record damage


def exception_place_set(phases: Any, steps_done: Any, *, asynchronous: bool) -> set[tuple[Any, Any]]:
    """v2.5 (R3RC4-P101): the (phase, phase step) pairs the arm runner can write for an IN_STEP exception with this
    steps_done.  attribute_exception reads pname · ph_step · steps_done from the locked core's frame inside its phase
    loop (3B L1209-L1644); the for variables keep their last values.

    (1) step n before its increment (3B L1226 ... L1235 / L1268: the time-limit check, the all-exited branch, the
        pre-step stencil and its re-raise L1266): locate(steps_done + 1).
    (2) step n after the increment (L1235 / L1268 ... the end of the step, e.g. the projection L1364, the non-finite
        raise L1400): locate(steps_done).
    (3) a later phase's preparation lines (L1210-L1224): the new phase with the previous phase's last ph_step (it may
        exceed the new phase's own length) at the boundary - (RELEASE, 6678) at 61640 and (HOLD_FREE, 30324) at 91964
        for R7.
    (4) the first phase's preparation lines: (first phase, None) at 0 (ph_step not bound yet).
    An asynchronous exception (a signal, MemoryError, any exception not of the TECH-arm class) may also stop where
    nothing raises synchronously:
    (5) the loop head L1209 before the first unpack: (None, None) at 0; after a time-limit / domain-exit break, between
        the next phase's unpack (L1209) and `if stopped_early: break` (L1210-L1211): the next phase with the stopped
        step's ph_step (steps_done = that step - 1 when the break came before the increment, that step after it).
    A phase table that is not a list of (name, length >= 0) gives no place (fail-closed)."""
    sd = _counter(steps_done)
    table: list[tuple[str, int]] = []
    for p in phases if isinstance(phases, (list, tuple)) else []:
        n = _int(p[1]) if isinstance(p, (list, tuple)) and len(p) >= 2 else None
        if n is None or n < 0:
            return set()
        table.append((str(p[0]), n))
    if sd is None or not table:
        return set()
    out: set[tuple[Any, Any]] = {loc for loc in (locate_step(phases, sd + 1), locate_step(phases, sd)) if loc is not None}
    lo, last = 0, None
    for name, n in table:
        if lo == sd:
            out.add((name, last))                       # (3) and (4)
        lo += n
        if n >= 1:
            last = n
    if asynchronous:
        if sd == 0:
            out.add((None, None))                       # (5) loop head
        lo = 0
        for i, (_name, n) in enumerate(table[:-1]):
            for st in (sd + 1, sd):
                if lo + 1 <= st <= lo + n:
                    out.add((table[i + 1][0], st - lo))  # (5) next phase unpacked before the early-stop break
            lo += n
    return out


def exception_place_problems(ex: Any, phases: Any, *, observer: Any = None, recs: Any = (),
                             bare_memory_ok: bool = False) -> list[str]:
    """v2.5 (R3RC4-P101; closes the reopened rest of R3T-P105 and R3V23-P104): an exception record whose place the arm
    runner cannot write is independent record damage (registration L350) - each code becomes the tool reason
    EXCEPTION_PLACE_NOT_ON_SCHEDULE:<code> (TECH-tool), whatever class the exception itself has.

    Writers: attribute_exception (run_r3_arm; the worker's signal / tool-side catch) and the worker's bare MemoryError
    run record {type MemoryError, first_repo_module None, timing None} (bare_memory_ok: run record only, cause MEMORY).
      FIRST_REPO_LINE        a repo line other than None or a native int >= 1 (tb_lineno).
      FIRST_REPO_FRAME · FIRST_REPO_FUNCTION · LOCKED_CORE · PYTHON_CAUSE_TYPE
                             v2.6 (R3RC5-P102 · P3 note): the record's own form (record_form_problems 'exception':
                             module · line · function all filled or all None, a code-object name of the module,
                             locked_core = module in LOCKED_CORE_FILES, a cause type in name form or None) -
                             checked for every record with a valid timing and for the bare MemoryError record.
      TIMING                 a timing other than IN_STEP / PRE_STEP / POST_LOOP (except the bare MemoryError form).
      PLACE_OUTSIDE_STEP     PRE_STEP / POST_LOOP with a phase, phase step or steps done (only IN_STEP reads them).
      PRE_STEP_OBSERVER_CALLS
                             PRE_STEP (the core's frame before its loop, or no core frame before the core tracker saw
                             the return) with observer calls (real, extra KE reads, per phase) other than 0 - v2.6: or
                             not of the writer's form (record_form_problems 'observer') - without end
                             evidence: no core return record (the core's sanitizer ran at its return; then the signal fell
                             between that return and the tracker mark) and no chained cause (python_cause_type - raised
                             while another exception was handled outside the core's frame).
      IN_STEP_FORM           IN_STEP with a phase not a str / None, a phase step not a native int >= 1 / None, or steps
                             done not a native counter.
      IN_STEP_PLACE          IN_STEP whose (phase, phase step) is not in exception_place_set for its steps done (TECH-arm
                             class: forms 1-4; any other class: forms 1-5).
    Observer counters of an IN_STEP record are bound by record_identity_problems (calls <= steps done).  The
    chained-cause end evidence takes a cause type of the writer's form only (v2.6); a name the writer can give
    ('ArithmeticError') cannot be told from an honest chained cause (registration addendum v25 section 3 limit)."""
    if not isinstance(ex, dict):
        return []
    probs: list[str] = []
    line = ex.get("first_repo_line")
    if line is not None and _counter(line) in (None, 0):
        probs.append("FIRST_REPO_LINE")
    timing = ex.get("timing")
    phase, ps, sd = ex.get("phase"), ex.get("phase_step"), ex.get("steps_done")
    no_place = phase is None and ps is None and sd is None
    if timing not in EXCEPTION_TIMINGS:
        if not (bare_memory_ok and ex.get("type") == "MemoryError" and ex.get("first_repo_module") is None
                and timing is None and line is None and no_place):
            probs.append("TIMING")
        else:
            probs.extend(f.upper() for f in record_form_problems("exception", ex))   # v2.6: the bare record's form
        return probs
    probs.extend(f.upper() for f in record_form_problems("exception", ex))   # v2.6 (R3RC5-P102 · P3 note)
    if timing != "IN_STEP":
        if not no_place:
            probs.append("PLACE_OUTSIDE_STEP")
        if timing == "PRE_STEP" and isinstance(observer, dict) and not isinstance(ex.get("python_cause_type"), str) \
                and not any(isinstance(r, dict) and r.get("site") == "core_return" for r in recs or ()):
            cbp = observer.get("calls_by_phase")
            vals = [observer.get("real_projection_calls"), observer.get("extra_observation_calls")]
            vals.extend(cbp.values() if isinstance(cbp, dict) else ())
            # v2.6 (R3RC5-P101): a counter of another form is no 0 (v2.5 let -1, 10**12+1 and a list pass as 0)
            if record_form_problems("observer", observer) or any(v != 0 for v in vals):
                probs.append("PRE_STEP_OBSERVER_CALLS")
        return probs
    if not (phase is None or isinstance(phase, str)) or not (ps is None or _counter(ps) not in (None, 0)) \
            or _counter(sd) is None:
        probs.append("IN_STEP_FORM")
        return probs
    if (phase, ps) not in exception_place_set(phases, sd, asynchronous=classify_exception(ex) != CLASS_TECH_ARM):
        probs.append("IN_STEP_PLACE")
    return probs


def record_identity_problems(receipt: dict[str, Any], recs: list[dict[str, Any]]) -> list[str]:
    """v2.4 bundle 2 (R3V23-P104; reopened R3T-P105 · P106, the rest of R3PA-P101 · R3RC-P101): well-formed records in the
    arm's real write form only (run_r3_arm: observer step records, then the sanitizer's, then the report walk).

    Step records: each (step, field) once, in the observer's order (steps ascending; one call j_bn · j_bt · K_before ·
    K_after · W_b · w_blade).  Return records: each path once; the core's sanitizer before r2's (r2 runs after the core
    returned); the core's only at the core's top-level keys, r2's only at its own (R2_OWN_TOP_KEYS).  Observer records:
    each leaf once.  An exception inside a step (IN_STEP) ends the core before its return sanitizer (no core / r2 return
    record), after at most steps_done projection calls (observer calls <= steps_done; no step record after it).  A
    POST_LOOP / PRE_STEP receipt may carry return records (the core can return before a late exception).  v2.5
    (R3RC4-P101): the exception place itself (timing, phase, phase step, steps done, repo line) is checked against the
    writer and the arm's phase schedule by exception_place_problems (a place the runner cannot write = TECH-tool);
    identity_complete then decides whether a well-placed record is repeat evidence.  v2.6 (R3RC5-P101): an IN_STEP
    receipt whose calls counter is not of the observer's form (record_form_problems 'observer') has no binding to
    skip - OBSERVER_COUNTERS_INVALID:real_projection_calls."""
    probs: list[str] = []
    ex = receipt.get("exception") if isinstance(receipt.get("exception"), dict) else None
    in_step = ex is not None and ex.get("timing") == "IN_STEP"
    sd = _counter(ex.get("steps_done")) if in_step else None
    prev_key: tuple[int, int] | None = None
    seen_step: set[tuple[int, int]] = set()
    seen_obs: set[Any] = set()
    seen_ret: set[Any] = set()
    r2_seen = False
    for r in recs:
        site, path = r.get("site"), r.get("path")
        if site == "step":
            st, idx = _counter(r.get("step")), _STEP_FIELD_ORDER.get(path)
            if st is None or idx is None:
                continue   # STEP_FIELD / STEP_PLACE report these
            key = (st, idx)
            if key in seen_step:
                probs.append("STEP_RECORD_DUPLICATE")
            elif prev_key is not None and key < prev_key:
                probs.append("STEP_RECORD_ORDER")
            seen_step.add(key)
            prev_key = key
            if sd is not None and st > sd:
                probs.append("STEP_RECORD_AFTER_STEPS_DONE")
        elif site == "observer":
            if path in seen_obs:
                probs.append("OBSERVER_RECORD_DUPLICATE")
            seen_obs.add(path)
        elif site in ("core_return", "r2_return"):
            if path in seen_ret:
                probs.append("RETURN_RECORD_DUPLICATE")
            seen_ret.add(path)
            if site == "r2_return":
                r2_seen = True
            elif r2_seen:
                probs.append("RETURN_RECORD_ORDER")
            own = _top(str(path)) in R2_OWN_TOP_KEYS
            if site == "core_return" and own:
                probs.append("CORE_RETURN_RECORD_AT_R2_KEY")
            elif site == "r2_return" and not own:
                probs.append("R2_RETURN_RECORD_AT_CORE_KEY")
            if in_step:
                probs.append("RETURN_RECORD_BEFORE_RETURN")
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else None
    calls = _counter(obs.get("real_projection_calls")) if obs is not None else None
    if sd is not None and calls is not None and calls > sd:
        probs.append("EXCEPTION_STEPS_DONE_BELOW_OBSERVER_CALLS")
    # v2.6 (R3RC5-P101): a calls counter of another form is no binding to skip (v2.5 read it as nothing to compare)
    if sd is not None and obs is not None and "real_projection_calls" in record_form_problems("observer", obs):
        probs.append("OBSERVER_COUNTERS_INVALID:real_projection_calls")
    return sorted(set(probs), key=probs.index)


def step_kind_problems(placed: list[tuple[int, str, Any]]) -> list[str]:
    """v2.4 bundle 2 (R3V23-P103): one call's non-finite values keep their arithmetic - W_b = j_bt vx - j_bn vy is NaN when
    a j is NaN, and w_blade = (K_after - K_before) - W_b is NaN when any operand is NaN (a NaN operand never gives
    +-inf).  Read on every placed step (also a cut or failed call: the records it did write are real values)."""
    by_step: dict[int, dict[str, set[Any]]] = {}
    for st, path, kind in placed:
        by_step.setdefault(st, {}).setdefault(path, set()).add(kind)
    probs: list[str] = []
    for kinds in by_step.values():
        j_nan = any("nan" in kinds.get(f, ()) for f in ("j_bn", "j_bt"))
        if j_nan and kinds.get("W_b", set()) - {"nan"}:
            probs.append("STEP_CHAIN_KIND")
        if any("nan" in kinds.get(f, ()) for f in ("j_bn", "j_bt", "K_before", "K_after", "W_b")) \
                and kinds.get("w_blade", set()) - {"nan"}:
            probs.append("STEP_CHAIN_KIND")
    return probs


# v2.4 bundle 2 (R3V23-P103): the kinds the observer's own arithmetic can leave at a report leaf.  A maximum, a positive
# sum, the ULP ratio and the L-B ratio only grow from finite starts by a strict > or a += of positive values (never NaN,
# never -inf: NaN > x is false, la_b_ratio returns NaN only for a w it does not compare); K_before / W_b at a maximum are
# operands of a w > 0 (w = (K_after - K_before) - W_b is +inf only for K_before = -inf or W_b = -inf); the observed
# positive sum adds max(w, 0) (max(NaN, 0) = NaN, max(-inf, 0) = 0).  Other leaves (loads, windows, series, rows): any.
_OBS_KIND_PHASE = {"max_jbn": ("+inf",), "sum_w_blade_positive": ("+inf",), "max_w_blade_positive": ("+inf",),
                   "ulp_ratio_at_max": ("+inf",), "k_before_at_max": ("-inf",), "w_b_at_max": ("-inf",)}
_OBS_KIND_TOP = {"sum_pos_blade_observed": ("nan", "+inf"), "ratio_max_b": ("+inf",)}


def observer_kind_possible(path: Any, kind: Any) -> bool:
    if path in _OBS_KIND_TOP:
        return kind in _OBS_KIND_TOP[path]
    m = _OBS_PHASE_LEAF_RE.fullmatch(path) if isinstance(path, str) else None
    return kind in _OBS_KIND_PHASE[m.group(2)] if m else True


def _null_leaves(obj: Any) -> set[str]:
    """Paths of a stored object's null leaves, in nonfinite_walk's path form (where the frozen sanitizer put null)."""
    out: set[str] = set()

    def walk(o: Any, p: str) -> None:
        if o is None:
            out.add(p)
        elif isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}" if p else str(k))
        elif isinstance(o, (list, tuple)):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")

    walk(obj, "")
    return out


# v2.2 (N1 iv, recheck B3): return leaves that never hold a float - domain_exit_info (a phase name, integer steps /
# disk ids, a reason string) and a per-disk entry's id / category / steps / phases / the com_v list itself.  The frozen
# sanitizer cannot have nulled a non-finite value there, so a core / r2 return record at such a leaf is a record defect.
_NON_FLOAT_RETURN_LEAF_RE = (
    re.compile(r"domain_exit_info(?:[.\[].*)?", re.S),
    re.compile(r"per_disk_separation\[[0-9]+\]\.(?:disk_id|outcome_category|separation_step|separation_phase"
               r"|separation_com_v|exit_step|exit_phase)"),
)
# v2.2 (N1 iii, recheck B4): observer report leaves its own arithmetic can make non-finite (fullmatch)
_OBS_ANY_LEAF_RE = re.compile(r"sum_pos_blade_observed|ratio_max_b"
                              r"|positive_rows\[[0-9]+\]\.(?:j_bn|j_bt|k_before|k_after|w_b|w_blade)")
_OBS_PINCH_LEAF_RE = re.compile(r"loads_observed\.(?:P_bar_W|P_bar_W_half|P_bar_W_double|I_pinch)"
                                r"|pinch_window\.(?:W|W_half|W_double)\.max_mean")
_OBS_SERIES_LEAF_RE = re.compile(r"(pinch_series|dwell_series)\.(?:mean|min|max)\[([0-9]+)\]")
_OBS_PHASE_LEAF_RE = re.compile(r"per_phase\.([A-Z_]+)\.(max_jbn|sum_w_blade_positive|max_w_blade_positive|k_before_at_max"
                                r"|w_b_at_max|ulp_ratio_at_max)")
# v2.2 (N1 i-ii): one projection call's chain of reads (registration section 6-4 '읽는 자리')
_STEP_J_FIELDS = frozenset({"j_bn", "j_bt"})
_STEP_W_UPSTREAM = frozenset({"j_bn", "j_bt", "K_before", "K_after", "W_b"})
KERNEL_BLADE_SUMS = ("sum_pos_blade", "sum_pos_subproj", "cum_D_c")
# v2.3 (R3R2-P202, recheck RC2-02): per-disk return leaves that are null or finite by construction.  The kernel fills a
# disk's separation_* fields only from that disk's own separation event (scripts/coating_mpm_stage3b.py L1607-L1616);
# an ATTACHED / DOMAIN_EXIT / UNOBSERVED disk gets None there (L1747-L1784), never a sanitized NaN.  separation_time
# = float(sim_time) and sim_time only adds the phase table's fixed dt (L1005 · L1236 · L1269): finite for any disk.
_FINITE_RETURN_LEAF_RE = re.compile(r"per_disk_separation\[[0-9]+\]\.separation_time")
_PER_DISK_SEP_LEAF_RE = re.compile(r"per_disk_separation\[([0-9]+)\]\.separation_[a-z_]+(?:\[[0-9]+\])?")
UNSEPARATED_CATEGORIES = ("ATTACHED", "DOMAIN_EXIT", "UNOBSERVED")
# v2.3 (R3R2-P201, recheck RC2-01): the exceptions a scheduler signal (the worker's SIGTERM handler) or Ctrl-C raises
# wherever Python code runs - also inside the observer's bookkeeping of a projection call
SIGNAL_EXCEPTION_TYPES = ("TerminationSignal", "KeyboardInterrupt")


def _obs_count(st: Any, key: str) -> int:
    v = _counter(st.get(key)) if isinstance(st, dict) else None
    return v if v is not None else 0


def observer_leaf_can_be_nonfinite(obs: dict[str, Any], path: Any, phases: Any, clean: bool) -> bool:
    """v2.2 (N1 iii, recheck B4): can the observer's own arithmetic have put a non-finite value at this report leaf?

    Sums, maxima, ratios and positive-row values: yes.  A load, window or series cell: only once its phase fed it
    (series: its own bin count).  A phase's maximum fields: only once that phase has a maximum; the ULP ratio only over
    a K_before > 0 (the observer writes None otherwise) unless a counted observer error may have stopped a maximum
    update half-way.  The KE ratio: only when the observer computed it (status OK - the read sets both together).
    Integers, positions, statuses, the energy scale (finite > 0 or null), the violation rows (finite w only): never."""
    if not isinstance(path, str):
        return False
    if _OBS_ANY_LEAF_RE.fullmatch(path):
        return True
    per = obs.get("per_phase") if isinstance(obs.get("per_phase"), dict) else {}
    if _OBS_PINCH_LEAF_RE.fullmatch(path):
        return _obs_count(per.get("PINCH"), "calls") >= 1
    if path == "loads_observed.P_dwell":
        n_dw = _phase_len(phases, "DWELL")
        return n_dw is not None and _obs_count(per.get("DWELL"), "calls") >= dwell_window_first_step(n_dw)
    m = _OBS_SERIES_LEAF_RE.fullmatch(path)
    if m:
        ser = obs.get(m.group(1))
        cnt = ser.get("n") if isinstance(ser, dict) else None
        b = int(m.group(2))
        return isinstance(cnt, list) and b < len(cnt) and (_counter(cnt[b]) or 0) >= 1
    m = _OBS_PHASE_LEAF_RE.fullmatch(path)
    if m:
        st = per.get(m.group(1))
        key = m.group(2)
        if not isinstance(st, dict):
            return False
        if key == "max_jbn":
            return _obs_count(st, "n_jbn_positive") >= 1
        if key in ("sum_w_blade_positive", "max_w_blade_positive"):
            return _obs_count(st, "n_w_blade_positive") >= 1
        if st.get("max_at_phase_step") is None:
            return False
        if key != "ulp_ratio_at_max":
            return True
        kb = _fin(st.get("k_before_at_max"))
        return (not clean) or (kb is not None and kb > 0.0)
    if path == "ke_over_e_tot_dwell_last_step_start":
        return obs.get("ke_status") == "OK"
    return False


def observer_steps_located(obs: Any, phases: Any) -> tuple[bool, set[int]]:
    """v2.2 (N1): (True, steps) when every counted observer error has its place - an extra-call / on_step entry, or the
    one DWELL-end KE frame read that counts without one - so the steps whose bookkeeping may have stopped are known."""
    if not isinstance(obs, dict):
        return False, set()
    ok, xf = extra_failures_check(obs, phases)
    me, ie = _counter(obs.get("memory_errors")), _counter(obs.get("internal_errors"))
    if not ok or me is None or ie is None or _counter(obs.get("extra_call_failures_dropped", 0)) != 0:
        return False, set()
    ke_read = 1 if str(obs.get("ke_status") or "").startswith("READ_ERROR:") else 0
    if me + ie != len(xf) + ke_read:
        return False, set()
    return True, {int(e["step"]) for e in xf}


def step_chain_problems(placed: list[tuple[int, str, Any]], cut: int | None, obs: dict[str, Any] | None,
                        core: dict[str, Any] | None, phases: Any) -> list[str]:
    """v2.2 (N1 i-ii, recheck B1 · B2): the observer writes one projection call's records in one pass - a non-finite
    j makes W_b = j_bt vx - j_bn vy non-finite (0 x inf = NaN too), a non-finite j / K / W_b makes w_blade =
    (K_after - K_before) - W_b non-finite, and a w_blade NaN / +inf makes max(w, 0) and so the observed positive sum
    non-finite (max(-inf, 0) = 0).  The locked kernel adds the same w_blade at the same step before any later control
    flow (sum_pos_blade · sum_pos_subproj · cum_D_c -= w_proj).  A missing link is a record defect (TECH-tool).

    Not read: a step whose bookkeeping stopped on a located observer failure (a K read that failed ends the call
    before W_b; an on_step failure stops it anywhere) and the record list's last step when the list is at its cap
    (observer side only); any observer side when an observer error is counted without a place; the kernel side
    without a core result (exception receipt)."""
    probs: list[str] = []
    located, waived = observer_steps_located(obs, phases)
    by_step: dict[int, set[str]] = {}
    hits: list[int] = []
    for st, path, kind in placed:
        by_step.setdefault(st, set()).add(path)
        if path == "w_blade" and kind in ("nan", "+inf"):
            hits.append(st)
    if located:
        for st in sorted(by_step):
            if st in waived or st == cut:
                continue
            fields = by_step[st]
            if fields & _STEP_J_FIELDS and "W_b" not in fields:
                probs.append("STEP_CHAIN_NO_W_B")
            if fields & _STEP_W_UPSTREAM and "w_blade" not in fields:
                probs.append("STEP_CHAIN_NO_W_BLADE")
        if obs is not None and any(st not in waived for st in hits) and obs.get("sum_pos_blade_observed") is not None:
            probs.append("W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE")
    ls = core.get("ledger_summary") if (core is not None and isinstance(core.get("ledger_summary"), dict)) else None
    if hits and ls is not None and any(ls.get(k) is not None for k in KERNEL_BLADE_SUMS):
        probs.append("W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE")
    # v2.4 bundle 2 (R3V23-P103): a w_blade -inf leaves the positive sums finite (max(-inf, 0) = 0), but the kernel's
    # w_proj = w_se_se + w_st1 + w_blade + w_st2 is then -inf or NaN and cum_D_c += -w_proj stays non-finite from that
    # step on (3B L1460-1462 · L1493; a later finite step never brings it back)
    if ls is not None and ls.get("cum_D_c") is not None and any(p == "w_blade" and k == "-inf" for _s, p, k in placed):
        probs.append("W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE")
    return probs


def on_step_lost(obs: Any, phases: Any) -> dict[str, int]:
    """v2.4 bundle 2 (R3RC-P301): located on_step failures per phase (an observer MemoryError / error caught inside its
    own step bookkeeping, R3PA-P201) - each may have stopped that call's bookkeeping before its phase count, its
    positive-j count, its maximum j or its PINCH / DWELL sample; {} when the failure list is not well formed."""
    ok, xf = extra_failures_check(obs, phases) if isinstance(obs, dict) else (False, [])
    out: dict[str, int] = {}
    for e in xf if ok else []:
        if e.get("which") == "on_step" and isinstance(e.get("phase"), str):
            out[e["phase"]] = out.get(e["phase"], 0) + 1
    return out


def signal_cut_step(receipt: dict[str, Any], core: Any, calls: int | None, recs: list[dict[str, Any]],
                    phases: Any = None) -> int | None:
    """v2.3 (R3R2-P201, recheck RC2-01): the step whose bookkeeping a signal may have cut, or None.

    The worker's SIGTERM handler (TerminationSignal) and Ctrl-C (KeyboardInterrupt) raise wherever Python code runs -
    also inside the observer's bookkeeping of its last projection call: between that call's records (j -> W_b ->
    w_blade), before max(w, 0) joins the observed sum, inside a maximum update.  Both are BaseException: the observer
    wrap catches MemoryError / Exception only, so the signal leaves no counted error and no place record, and the arm
    runner ends without a core result.  Any other exception, or a core result present (every step finished): None.

    v2.4 bundle 2 (R3R3-P201 P1, Codex signals.py): the waiver is granted only to the call the receipt itself binds -
    `core` is the receipt's raw stored value (a malformed [] is not a missing result); a signal raised inside the core's
    step n (timing IN_STEP; steps_done a native int = the observer's real projection calls n; the exception's phase /
    phase step = step n's place in the schedule); 2n extra KE reads (both reads of call n done - its records come after
    them); the schedule's calls per phase up to step n, each phase at most its located on_step failures short (such a
    failure may stop a call before its count); step n's records a prefix of one call's chain (never j with w_blade and
    no W_b; their uniqueness and order = record_identity_problems).  The record list never picks the cut step (v2.3's
    fallback dropped): a PRE_STEP / POST_LOOP signal has no cut call to waive, so its step records keep every rule."""
    ex = receipt.get("exception")
    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:
        return None
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else {}
    if ex.get("timing") != "IN_STEP" or type(ex.get("steps_done")) is not int or ex.get("steps_done") != calls:
        return None
    loc = locate_step(phases, calls)
    if loc is None or type(ex.get("phase_step")) is not int or (ex.get("phase"), ex.get("phase_step")) != loc:
        return None
    if obs.get("extra_observation_calls") != 2 * calls:
        return None
    cbp = obs.get("calls_by_phase")
    table = [(str(p[0]), _int(p[1])) if isinstance(p, (list, tuple)) and len(p) >= 2 else (None, None) for p in phases]
    names = [nm for nm, _n in table]
    if not isinstance(cbp, dict) or not set(cbp) <= set(names) or any(n is None for _nm, n in table):
        return None
    lost = on_step_lost(obs, phases)
    pos = names.index(loc[0])
    for i, (nm, n_ph) in enumerate(table):
        want = n_ph if i < pos else (loc[1] if i == pos else 0)
        v = _counter(cbp.get(nm, 0))
        if v is None or not want - lost.get(nm, 0) <= v <= want:
            return None
    at = {r.get("path") for r in recs if r.get("site") == "step" and _counter(r.get("step")) == calls}
    if at & _STEP_J_FIELDS and "w_blade" in at and "W_b" not in at:
        return None
    return calls


def unseparated_disk_leaf(core: dict[str, Any] | None, path: Any) -> bool:
    """v2.3 (R3R2-P202 i, recheck RC2-02): a separation_* leaf (or a component of it) of a disk whose own category in the
    stored arm result is ATTACHED / DOMAIN_EXIT / UNOBSERVED - None by construction (needs the core result)."""
    m = _PER_DISK_SEP_LEAF_RE.fullmatch(path) if (isinstance(core, dict) and isinstance(path, str)) else None
    if m is None:
        return False
    per = core.get("per_disk_separation")
    k = int(m.group(1))
    ent = per[k] if (isinstance(per, list) and k < len(per)) else None
    return isinstance(ent, dict) and ent.get("outcome_category") in UNSEPARATED_CATEGORIES


def record_receipt_problems(receipt: dict[str, Any], recs: list[dict[str, Any]], phases: Any) -> list[str]:
    """v2.1 (R3PA-P101): a well-formed pre-sanitize record must agree with the receipt it came with (section 6-4: a
    record defect is TECH-tool - never TECH-arm evidence, never turned into a repeat FAIL).

    step: one of the six read places, a phase of the table, a place inside it (step = phase start + phase step - 1)
    and a step the observer reached (<= real projection calls); the observer's own impulse series then cannot give a
    finite I_pinch (a PINCH j_bn) or a finite P_dwell (a DWELL j_bn inside the second-half window, observer with no
    counted error).  core_return / r2_return: a null leaf of the stored arm result ('반환값은 동결 정제기가 이미 null 로
    바꿔 있다'; r2 copies the core's keys and adds disjoint keys of its own).  observer: a null leaf of the stored
    observer report.  Any other sanitizer site is a source outside the arm's two return points.

    v2.2 (N1): the cause -> effect chain of one projection call and the stored sums it makes non-finite
    (step_chain_problems); an observer record only at a leaf the observer's arithmetic can make non-finite
    (observer_leaf_can_be_nonfinite); a return record never at a leaf that holds no float (_NON_FLOAT_RETURN_LEAF_RE,
    also without a core result).

    v2.3 (R3R2-P201): under a signal receipt (TerminationSignal / KeyboardInterrupt, no core result) the call the signal
    cut (signal_cut_step) is waived from the chain and observed-sum reading when its records form a prefix of one call's
    chain (a j record with w_blade and no W_b never does), and the ULP ratio of a phase maximum that call itself was
    writing (max_at_step = that step) is read as a cut maximum update - TECH-resource, never TECH-arm evidence.  Every
    other rule stands (earlier steps, other maxima, the KE ratio, the PINCH / DWELL impulse checks, return leaves).
    v2.3 (R3R2-P202): a return record at any per-disk separation_time (finite by construction, also without a core
    result) or at a separation_* leaf of a disk that did not separate (null by construction) is a record defect."""
    probs: list[str] = []
    try:
        bounds = {name: (lo, hi) for name, lo, hi in phase_bounds(list(phases or []))}
    except Exception:  # noqa: BLE001 - a malformed phase table is reported by the identity checks
        bounds = {}
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else None
    core = receipt.get("core_result_raw") if isinstance(receipt.get("core_result_raw"), dict) else None
    lo_obs = obs.get("loads_observed") if (obs is not None and isinstance(obs.get("loads_observed"), dict)) else {}
    calls = _counter(obs.get("real_projection_calls")) if obs is not None else None
    clean = obs is not None and _counter(obs.get("memory_errors")) == 0 and _counter(obs.get("internal_errors")) == 0
    n_dw = _phase_len(phases, "DWELL")
    w_start = dwell_window_first_step(n_dw) if n_dw is not None else None
    has = {r.get("site") for r in recs}
    core_nulls = _null_leaves(core) if (core is not None and has & {"core_return", "r2_return"}) else None
    obs_nulls = _null_leaves(obs) if (obs is not None and "observer" in has) else set()
    # v2.3 (R3R2-P201); v2.4 bundle 2 (R3R3-P201): the raw stored core value, the phase table binds the cut call
    sig_step = signal_cut_step(receipt, receipt.get("core_result_raw"), calls, recs, phases)
    per_obs = obs.get("per_phase") if (obs is not None and isinstance(obs.get("per_phase"), dict)) else {}
    # v2.4 bundle 2 (R3R3-P201): a cut maximum update only in the cut call's own phase, at its own step and phase step,
    # over an earlier maximum of that phase (n_w_blade_positive >= 2 counts the cut call too) whose ULP may remain
    cut_loc = locate_step(phases, sig_step) if sig_step is not None else None
    cut_st = per_obs.get(cut_loc[0]) if cut_loc is not None else None
    cut_leaves = ({f"per_phase.{cut_loc[0]}.ulp_ratio_at_max"}
                  if (isinstance(cut_st, dict) and _counter(cut_st.get("max_at_step")) == sig_step
                      and _counter(cut_st.get("max_at_phase_step")) == cut_loc[1]
                      and _obs_count(cut_st, "n_w_blade_positive") >= 2) else set())
    placed: list[tuple[int, str, Any]] = []
    n_step, last_step = 0, None
    for r in recs:
        site, path, phase = r.get("site"), r.get("path"), r.get("phase")
        if site == "step":
            n_step += 1
            last_step = _counter(r.get("step"))
            if path not in STEP_RECORD_FIELDS:
                probs.append("STEP_FIELD")
            if phase not in bounds:
                probs.append("STEP_PHASE")
                continue
            lo, hi = bounds[phase]
            ps, st = _counter(r.get("phase_step")), _counter(r.get("step"))
            if ps is None or st is None or not 1 <= ps <= hi - lo + 1 or st != lo + ps - 1:
                probs.append("STEP_PLACE")
                continue
            if calls is not None and st > calls:
                probs.append("STEP_AFTER_LAST_CALL")
            elif path in STEP_RECORD_FIELDS:
                placed.append((st, path, r.get("kind")))
            if path == "j_bn" and phase == "PINCH" and lo_obs.get("I_pinch") is not None:
                probs.append("PINCH_IMPULSE_BUT_I_PINCH_FINITE")
            if (path == "j_bn" and phase == "DWELL" and clean and w_start is not None and ps >= w_start
                    and lo_obs.get("P_dwell") is not None):
                probs.append("DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE")
        elif site in ("core_return", "r2_return"):
            if isinstance(path, str) and any(rx.fullmatch(path) for rx in _NON_FLOAT_RETURN_LEAF_RE):
                probs.append("RETURN_RECORD_AT_NON_FLOAT_LEAF")   # v2.2 (N1 iv)
            elif core_nulls is not None and path not in core_nulls:
                probs.append("CORE_RETURN_VALUE_NOT_NULL" if site == "core_return" else "R2_RETURN_VALUE_NOT_NULL")
            elif isinstance(path, str) and _FINITE_RETURN_LEAF_RE.fullmatch(path):
                probs.append("RETURN_RECORD_AT_FINITE_ONLY_LEAF")   # v2.3 (R3R2-P202 ii)
            elif unseparated_disk_leaf(core, path):
                probs.append("RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF")   # v2.3 (R3R2-P202 i)
        elif site == "observer":
            # v2.3 (R3R2-P201): the cut call's own maximum update may stop after K_before_at_max
            cut_ok = path in cut_leaves and observer_leaf_can_be_nonfinite(obs, path, phases, False)
            if path not in obs_nulls:
                probs.append("OBSERVER_VALUE_NOT_NULL")
            elif not (cut_ok or observer_leaf_can_be_nonfinite(obs, path, phases, clean)):   # v2.2 (N1 iii)
                probs.append("OBSERVER_RECORD_AT_NON_VALUE_LEAF")
            elif not observer_kind_possible(path, r.get("kind")):   # v2.4 bundle 2 (R3V23-P103)
                probs.append("OBSERVER_RECORD_KIND_IMPOSSIBLE")
        else:
            probs.append("SITE_NOT_AN_ARM_SANITIZER")
    probs.extend(step_kind_problems(placed))   # v2.4 bundle 2 (R3V23-P103): before any waiver
    if sig_step is not None:
        # v2.3 (R3R2-P201): the call a signal cut may hold any prefix of its chain (signal_cut_step checked the prefix)
        placed = [x for x in placed if x[0] != sig_step]
    # v2.2 (N1 i-ii): the chain of one projection call; the last step of a list at its cap may be cut mid-chain
    probs.extend(step_chain_problems(placed, last_step if n_step >= NONFINITE_CAP else None, obs, core, phases))
    return sorted(set(probs), key=probs.index)


def pin_of_files(files: Any) -> str | None:
    """The code pin expression (code_pin) applied to a receipt's own file hashes; None if the file list is not the runtime list."""
    if not isinstance(files, dict) or sorted(files) != runtime_files() or not all(_is_hex64(files.get(r)) for r in files):
        return None
    lines = "\n".join(f"{rel} {files[rel]}" for rel in runtime_files())
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def _check_identity(receipt: dict[str, Any], spec: dict[str, Any], tool: list[str]) -> None:
    if receipt.get("schema") != RECEIPT_SCHEMA:
        tool.append("RECEIPT_SCHEMA")
    for k, v in LABELS.items():
        got = receipt.get(k)
        if isinstance(v, bool) or v is None:
            if got is not v:
                tool.append(f"LABEL:{k}")
        elif got != v:
            tool.append(f"LABEL:{k}")
    if receipt.get("registration") != REGISTRATION:
        tool.append("REGISTRATION")
    if receipt.get("study_scope") != STUDY_SCOPE:
        tool.append("STUDY_SCOPE")
    if receipt.get("smoke_test") is not False:
        tool.append("SMOKE_RECEIPT")
    if receipt.get("arm_id") != spec["arm_id"]:
        tool.append("ARM_ID")
    if type(receipt.get("attempt")) is not int or receipt.get("attempt") < 1:
        tool.append("ATTEMPT")
    arm = receipt.get("arm") if isinstance(receipt.get("arm"), dict) else {}
    want = _receipt_arm_block(spec)
    for k in ("tag", "arm_id", "cells", "grid", "seed", "nu_exact", "dt_hex", "planned_steps", "contact_mode"):
        if arm.get(k) != want.get(k) or type(arm.get(k)) is not type(want.get(k)):
            tool.append(f"ARM_BLOCK:{k}")
    for k in ("dt", "T_tot", "mu", "w_ad", "y_blade0", "y_b_end_snap"):
        if not _bit_eq(arm.get(k), want.get(k)):
            tool.append(f"ARM_BLOCK:{k}")
    ph = arm.get("phases")
    if not isinstance(ph, list) or len(ph) != len(want["phases"]):
        tool.append("ARM_BLOCK:phases")
    else:
        for got_p, want_p in zip(ph, want["phases"]):
            if not (isinstance(got_p, list) and len(got_p) == 5 and got_p[0] == want_p[0] and _int(got_p[1]) == want_p[1]
                    and _bit_eq(got_p[2], want_p[2]) and _bit_eq(got_p[3], want_p[3]) and _bit_eq(got_p[4], want_p[4])):
                tool.append("ARM_BLOCK:phases")
                break
    code = receipt.get("code_sha256") if isinstance(receipt.get("code_sha256"), dict) else {}
    if code.get("frozen_pins_ok") is not True:
        tool.append("CODE_PINS")
    # v2 (R3T-P105): the input pin is the pin of the receipt's own file hashes, and the frozen files are the pinned ones
    files = code.get("files")
    pin = pin_of_files(files)
    if pin is None:
        tool.append("CODE_FILES")
    else:
        if any(files.get(rel) != want_sha for rel, want_sha in FROZEN_PINS.items()):
            tool.append("CODE_PINS")
        if receipt.get("input_pin") != pin:
            tool.append("INPUT_PIN_NOT_THE_FILES_PIN")
    if not _is_hex64(receipt.get("input_pin")):
        tool.append("INPUT_PIN")
    ek = receipt.get("env_key")
    if not env_key_wellformed(ek) or _jdump(ek) != _jdump(env_key(receipt.get("env"))):
        tool.append("ENV_KEY")


def _cause_exception_ok(cause: Any, ex: Any) -> bool:
    """Termination cause <-> exception record (R3T-P105): NORMAL / STARTED / TIME_LIMIT / NODE / CANCEL carry none."""
    if cause == "EXCEPTION":
        return isinstance(ex, dict) and isinstance(ex.get("type"), str) and bool(ex.get("type")) \
            and ex.get("type") not in ("MemoryError", "TerminationSignal", "KeyboardInterrupt")
    if cause == "MEMORY":
        return ex is None or (isinstance(ex, dict) and ex.get("type") == "MemoryError")
    if cause == "SIGNAL":
        return ex is None or (isinstance(ex, dict) and ex.get("type") in ("TerminationSignal", "KeyboardInterrupt"))
    return ex is None


def run_record_problems(rr: Any, *, arm_id: Any = None, folder_attempt: Any = None) -> list[str]:
    """Run record on its own (R3T-P105): form, labels, arm, attempt, pin, cause, environment key, exception, job id."""
    if not isinstance(rr, dict):
        return ["RUN_RECORD_NOT_A_DICT"]
    p: list[str] = []
    if set(rr) != set(RUN_RECORD_KEYS):
        p.append("RUN_RECORD_KEYS")
    if rr.get("schema") != RUN_RECORD_SCHEMA:
        p.append("RUN_RECORD_SCHEMA")
    if rr.get("label") != cm.LABEL or rr.get("physics_result") is not False:
        p.append("RUN_RECORD_LABEL")
    if arm_id is not None and rr.get("arm_id") != arm_id:
        p.append("RUN_RECORD_ARM_ID")
    att = rr.get("attempt")
    if type(att) is not int or att < 1 or (folder_attempt is not None and att != folder_attempt):
        p.append("RUN_RECORD_ATTEMPT")
    if not _is_hex64(rr.get("input_pin")):
        p.append("RUN_RECORD_INPUT_PIN")
    if rr.get("cause") not in RUN_CAUSES:
        p.append("RUN_RECORD_CAUSE")
    if not env_key_wellformed(rr.get("env_key")):
        p.append("RUN_RECORD_ENV_KEY")
    if not _cause_exception_ok(rr.get("cause"), rr.get("exception")):
        p.append("RUN_RECORD_CAUSE_EXCEPTION")
    jid = rr.get("job_id")
    if jid is not None and not (isinstance(jid, str) and _JOB_ID_RE.match(jid)):
        p.append("RUN_RECORD_JOB_ID")
    rsn = rr.get("env_change_reason")
    if rsn is not None and not (isinstance(rsn, str) and _REASON_RE.match(rsn)):
        p.append("RUN_RECORD_ENV_CHANGE_REASON")
    if not _job_states_ok(rr.get("earlier_job_states")):
        p.append("RUN_RECORD_EARLIER_JOB_STATES")
    return p


def run_record_receipt_problems(rr: dict[str, Any], rec: dict[str, Any]) -> list[str]:
    """The fields the run record and the receipt share must agree (R3T-P105 · agy P3-02)."""
    p: list[str] = []
    if rr.get("arm_id") != rec.get("arm_id") or _int(rr.get("attempt")) != _int(rec.get("attempt")) \
            or rr.get("input_pin") != rec.get("input_pin"):
        p.append("RUN_RECORD_RECEIPT_CONTRADICTION")
    exp_cause = cause_from_status(rec.get("status"))
    if exp_cause is not None and rr.get("cause") != exp_cause:
        p.append("RUN_RECORD_RECEIPT_CONTRADICTION")
    if _jdump(rr.get("env_key")) != _jdump(rec.get("env_key")):
        p.append("RUN_RECORD_RECEIPT_ENV_KEY")
    if _jdump(rr.get("exception")) != _jdump(rec.get("exception")):
        p.append("RUN_RECORD_RECEIPT_EXCEPTION")
    return sorted(set(p), key=p.index)


def receipt_pin_verified(receipt: Any) -> bool:
    """The receipt's input pin is the pin of its own runtime file hashes and the frozen files are the pinned ones."""
    if not isinstance(receipt, dict):
        return False
    code = receipt.get("code_sha256") if isinstance(receipt.get("code_sha256"), dict) else {}
    files = code.get("files")
    pin = pin_of_files(files)
    return bool(pin is not None and receipt.get("input_pin") == pin
                and all(files.get(rel) == want for rel, want in FROZEN_PINS.items()))


def _new_result(receipt: Any, run_record: Any) -> dict[str, Any]:
    rr = run_record if isinstance(run_record, dict) else {}
    rec = receipt if isinstance(receipt, dict) else {}
    return {"attempt": _int(rec.get("attempt")) if rec else _int(rr.get("attempt")),
            "input_pin": rec.get("input_pin") if rec else rr.get("input_pin"),
            "env_key": rec.get("env_key") if rec else rr.get("env_key"),
            # an older pin counts as 'another tool version' only when its receipt proves the pin (R3T-P105 / P107)
            "pin_verified": receipt_pin_verified(receipt),
            "receipt_sha256": None}


def _finish(res: dict[str, Any], tool: list[str], resource: list[str], arm: list[str], fail: list[str],
            fail_gates: list[str], gates: dict[str, Any], identity: Any) -> dict[str, Any]:
    cls = (CLASS_TECH_TOOL if tool else CLASS_TECH_RESOURCE if resource else CLASS_TECH_ARM if arm
           else CLASS_FAIL if fail else CLASS_OK)
    fail_gate = None
    if cls == CLASS_FAIL:
        for g in ("L", "NEG", "C"):
            if g in fail_gates:
                fail_gate = g
                break
    elif cls == CLASS_TECH_ARM:
        fail_gate = identity_gate(identity)
    res.update({
        "class": cls,
        "tech_reasons": [*tool, *resource, *arm],
        "tech_reasons_tool": list(tool),
        "tech_reasons_resource": list(resource),
        "tech_reasons_arm": list(arm),
        "fail_reasons": list(fail),
        "fail_gate": fail_gate,
        "gates": gates,
        "identity": identity,
    })
    return res


def _add_class(cls: str, code: str, tool: list[str], resource: list[str], arm: list[str]) -> None:
    {CLASS_TECH_TOOL: tool, CLASS_TECH_RESOURCE: resource, CLASS_TECH_ARM: arm}.get(cls, tool).append(code)


def _phase_len(phases: Any, name: str) -> int | None:
    for p in phases or []:
        if isinstance(p, (list, tuple)) and len(p) >= 2 and p[0] == name:
            return _int(p[1])
    return None


def extra_failures_check(obs: dict[str, Any], phases: Any) -> tuple[bool, list[dict[str, Any]]]:
    """Observer extra-call failures (R3T-P103): each names its step / phase / side / type; counts fit the counters.
    v2.1 (R3PA-P201): side "on_step" = a failure inside the observer's own step bookkeeping (step <= real calls)."""
    xf = obs.get("extra_call_failures", [])
    xd = _counter(obs.get("extra_call_failures_dropped", 0))
    if not isinstance(xf, list) or xd is None:
        return False, []
    calls = _counter(obs.get("real_projection_calls"))
    me = _counter(obs.get("memory_errors"))
    ie = _counter(obs.get("internal_errors"))
    if me is None or ie is None:
        return False, []
    ph = [(str(p[0]), int(p[1])) for p in (phases or []) if isinstance(p, (list, tuple)) and len(p) >= 2 and _int(p[1]) is not None]
    n_mem = n_other = 0
    for e in xf:
        if not isinstance(e, dict) or set(e) != {"step", "phase", "phase_step", "which", "type"}:
            return False, []
        step = _counter(e.get("step"))
        which = e.get("which")
        if step is None or step < 1 or which not in ("before", "after", "on_step") \
                or not (isinstance(e.get("type"), str) and e.get("type")):
            return False, []
        if calls is not None and step > calls + (1 if which == "before" else 0):
            return False, []
        start, name, s_ph = 0, None, None
        for pname, n in ph:
            if step <= start + n:
                name, s_ph = pname, step - start
                break
            start += n
        if e.get("phase") != name or e.get("phase_step") != s_ph:
            return False, []
        if e.get("type") == "MemoryError":
            n_mem += 1
        else:
            n_other += 1
    if xd > 0 and len(xf) != EXTRA_FAIL_CAP:
        return False, []
    if n_mem > me or n_other > ie or len(xf) + xd > me + ie:
        return False, []
    return True, list(xf)


# v2.2 (N5, recheck P3): observer fields written as native ints (a maximum position may be None)
_OBS_INT_TOP = ("real_projection_calls", "extra_observation_calls")
_OBS_INT_PHASE = ("calls", "n_jbn_positive")
_OBS_INT_PHASE_NULLABLE = ("max_at_phase_step", "max_at_step", "n_mass_nodes_at_max")


def observer_int_problems(obs: dict[str, Any]) -> list[str]:
    """v2.2 (N5, recheck P3): the observer writes its call counts, per-phase counts and maximum positions as native
    ints (positions None until a maximum); an integral float (7.0) or a bool is not its value.  The cross checks read
    these with _int, which takes 7.0, so the type is checked here (present keys; a missing key fails elsewhere)."""
    out: list[str] = []

    def bad(v: Any, nullable: bool = False) -> bool:
        return not ((nullable and v is None) or type(v) is int)

    for k in _OBS_INT_TOP:
        if k in obs and bad(obs.get(k)):
            out.append(f"OBSERVER_INT_TYPE:{k}")
    cbp = obs.get("calls_by_phase")
    if isinstance(cbp, dict):
        for name, v in cbp.items():
            if bad(v):
                out.append(f"OBSERVER_INT_TYPE:calls_by_phase.{name}")
    per = obs.get("per_phase")
    if isinstance(per, dict):
        for name, st in per.items():
            if not isinstance(st, dict):
                continue
            for k in _OBS_INT_PHASE:
                if k in st and bad(st.get(k)):
                    out.append(f"OBSERVER_INT_TYPE:per_phase.{name}.{k}")
            for k in _OBS_INT_PHASE_NULLABLE:
                if k in st and bad(st.get(k), nullable=True):
                    out.append(f"OBSERVER_INT_TYPE:per_phase.{name}.{k}")
    return out


# v2.4 bundle 2 (R3V23-P105): the window loads the observer writes twice from one dict (report: loads_observed P_bar_* and
# pinch_window.*.max_mean both read max_p_blade_window_mean_over_sy of the same window stats)
_TWIN_WINDOWS = (("W", "P_bar_W"), ("W_half", "P_bar_W_half"), ("W_double", "P_bar_W_double"))


def observer_twin_problems(obs: dict[str, Any], recs: list[dict[str, Any]], receipt: dict[str, Any]) -> list[str]:
    """v2.4 bundle 2 (R3V23-P105, Codex records.py): the two copies of one window's maximum mean are one value - both
    numbers and bit-equal, or both null with records of the same kinds (one null copy, a value one ulp apart, or two
    null copies with different record kinds is not a report the observer writes).  The kind comparison needs the whole
    record list (nonfinite_dropped = 0: the report's records come last and the cap may cut between the copies).  A
    report without the window block (older stand-in reports) is not compared."""
    pw = obs.get("pinch_window")
    if not isinstance(pw, dict):
        return []
    lo = obs.get("loads_observed") if isinstance(obs.get("loads_observed"), dict) else {}
    kinds: dict[str, set[Any]] = {}
    for r in recs:
        if r.get("site") == "observer":
            kinds.setdefault(str(r.get("path")), set()).add(r.get("kind"))
    whole = _counter(receipt.get("nonfinite_dropped", 0)) == 0
    out: list[str] = []
    for w, q in _TWIN_WINDOWS:
        ent = pw.get(w)
        if not isinstance(ent, dict) or "max_mean" not in ent:
            continue
        a, b = lo.get(q), ent.get("max_mean")
        if a is None and b is None:
            ka, kb = kinds.get(f"loads_observed.{q}", set()), kinds.get(f"pinch_window.{w}.max_mean", set())
            if whole and (ka or kb) and ka != kb:
                out.append(f"OBSERVER_DUPLICATE_FIELD:{w}")
        elif not (_is_num(a) and _is_num(b) and _bit_eq(a, b)):
            out.append(f"OBSERVER_DUPLICATE_FIELD:{w}")
    return out


def stored_sum_problems(receipt: dict[str, Any], recs: list[dict[str, Any]], xf_ok: bool, xf: list[Any]) -> list[str]:
    """v2.4 bundle 2 (R3R2-P203 subcase, Codex Q4 · sums.py): with no counted observer error the observer adds the kernel's
    own w_blade at every call in the kernel's order (on_step's sum_pos_blade += max(w, 0.0) = 3B L1497), so its stored sum
    and the kernel's sum_pos_blade share null-ness (F3 · F4 · F5) and, both null, the kinds of their records.  An observer
    error (it may skip a step's addition) or a missing record (cap) leaves the pair unread; F6 (cum_D_c alone) is not this."""
    obs = receipt.get("observer") if isinstance(receipt.get("observer"), dict) else None
    core = receipt.get("core_result_raw") if isinstance(receipt.get("core_result_raw"), dict) else None
    ls = core.get("ledger_summary") if (core is not None and isinstance(core.get("ledger_summary"), dict)) else None
    if obs is None or ls is None or "sum_pos_blade" not in ls or "sum_pos_blade_observed" not in obs:
        return []
    if not (_counter(obs.get("memory_errors")) == 0 and _counter(obs.get("internal_errors")) == 0 and xf_ok and not xf):
        return []
    a, b = obs.get("sum_pos_blade_observed"), ls.get("sum_pos_blade")
    if (a is None) != (b is None):
        return ["STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH"]
    if a is None:
        ka = {r.get("kind") for r in recs if r.get("site") == "observer" and r.get("path") == "sum_pos_blade_observed"}
        kb = {r.get("kind") for r in recs if r.get("site") == "core_return" and r.get("path") == "ledger_summary.sum_pos_blade"}
        if ka and kb and ka != kb:
            return ["STORED_VALUES_CONTRADICT:SUM_POS_BLADE_KIND_MISMATCH"]
    return []


def _load_value_ok(core: dict[str, Any], lo: dict[str, Any], q: str, nf_top: set[str], obs_nf: set[str], early: Any) -> bool:
    """A load cell may be excused as derived only when it is present and a number, or null with its cause on record
    (pre-sanitize record or a confirmed early stop) - a missing key, a string or a bool is a record defect (R3T-P101)."""
    early_null = early is not None and q in EARLY_STOP_DERIVED_NULL
    if q not in core:
        return False
    v = core.get(q)
    if v is None:
        if not (q in nf_top or early_null):
            return False
    elif not _is_num(v):
        return False
    if q not in lo:
        return False
    ov = lo.get(q)
    if ov is None:
        return bool(f"loads_observed.{q}" in obs_nf or early_null or v is None)
    return _is_num(ov)


def classify_attempt(receipt: Any, run_record: Any, spec: Any, *, accounting: Any = None, check_identity: bool = True,
                     run_record_required: bool = True, folder_attempt: Any = None, binding: Any = None) -> dict[str, Any]:
    """One attempt -> class.  First separation (section 6-4): cause first, its derived gaps are not compared.

    v2: the derived gaps are only those of the cause's own window / phase / sub-path (R3T-P101); counters and rows are
    range-checked (R3T-P102); observer failures keep their class (R3T-P103); the post-loop derivation must be
    re-derivable from the stored records (R3T-P104); the run record is checked with or without a receipt (R3T-P105).
    v2.7: binding = record_binding of the attempt's files (load_out gives it; None = records that were never on disk).
    Record damage decides first and alone: nothing of a changed record is read into a class, a reason or a rerun."""
    res = _new_result(receipt, run_record)
    tool: list[str] = []
    resource: list[str] = []
    arm: list[str] = []
    fail: list[str] = []
    fail_gates: list[str] = []
    gates: dict[str, Any] = {"L": None, "NEG": None, "C_nonzero": None}
    rr = run_record if isinstance(run_record, dict) else None
    spec_arm_id = spec.get("arm_id") if isinstance(spec, dict) else None
    bound = binding if isinstance(binding, dict) else {}
    if bound.get("faults"):
        return _finish(res, list(bound["faults"]), resource, arm, fail, fail_gates, gates, None)

    # 1. no receipt: the run record (and job accounting) decide
    if not isinstance(receipt, dict):
        if receipt is not None:
            tool.append("RECEIPT_NOT_A_DICT")
        if rr is None:
            tool.append("NO_RECEIPT_NO_RUN_RECORD")
            return _finish(res, tool, resource, arm, fail, fail_gates, gates, None)
        if check_identity:
            tool.extend(run_record_problems(rr, arm_id=spec_arm_id, folder_attempt=folder_attempt))
        # v2.5 (R3RC4-P101): the run record's exception place must be one the worker can write (any cause)
        for code in exception_place_problems(rr.get("exception"), spec.get("phases") if isinstance(spec, dict) else None,
                                             bare_memory_ok=rr.get("cause") == "MEMORY"):
            tool.append(f"{EXCEPTION_PLACE_PREFIX}:{code}")
        ident = None
        cause = rr.get("cause")
        if cause in RESOURCE_CAUSES:
            resource.append(f"RUN_RECORD:{cause}")
        elif cause == "STARTED":
            jid = rr.get("job_id")
            st = (accounting or {}).get(str(jid)) if jid else None
            if st in ACCOUNTING_RESOURCE_STATES:
                resource.append(f"ACCOUNTING:{st}")
            else:
                tool.append("NO_RECEIPT_STARTED_UNRESOLVED")
        elif cause == "EXCEPTION":
            ex = rr.get("exception")
            if isinstance(ex, dict) and ex.get("derived_from_nonfinite") is True:
                # a post-loop derivation is re-derived from the receipt's own records; without them it is unsupported
                tool.append("EXCEPTION_DERIVATION_UNSUPPORTED")
            _add_class(classify_exception(ex), "RUN_RECORD_EXCEPTION", tool, resource, arm)
            ident = run_record_identity(rr)
        else:
            tool.append("NO_RECEIPT_CAUSE_NOT_IN_TABLE")
        return _finish(res, tool, resource, arm, fail, fail_gates, gates, ident)

    rec = receipt
    core = rec.get("core_result_raw") if isinstance(rec.get("core_result_raw"), dict) else None
    status = rec.get("status")
    ex = rec.get("exception") if isinstance(rec.get("exception"), dict) else None
    tag = spec.get("tag") if isinstance(spec, dict) else None
    arm_blk = rec.get("arm") if isinstance(rec.get("arm"), dict) else {}
    phases = spec.get("phases") if isinstance(spec, dict) else arm_blk.get("phases")
    if not isinstance(phases, (list, tuple)):
        phases = []

    # identity, labels, registration (TECH-tool = registration outside)
    if check_identity:
        if not isinstance(spec, dict):
            tool.append("SPEC_MISSING")
        else:
            _check_identity(rec, spec, tool)
    # run record <-> receipt
    if rr is None:
        if run_record_required:
            tool.append("RUN_RECORD_MISSING")
    elif check_identity:
        tool.extend(run_record_problems(rr, arm_id=spec_arm_id, folder_attempt=folder_attempt))
        if bound.get("open_end") and rr.get("cause") == "STARTED":
            # v2.7: cut between the receipt and the run record's ending - no contradiction: the start record is as
            # written, the receipt as well, and the receipt itself says how the arm ended
            rr = {**rr, "cause": cause_from_status(status) or "EXCEPTION", "exception": rec.get("exception")}
            res["record_note"] = "RUN_RECORD_ENDING_CUT_READ_FROM_THE_RECEIPT"
        tool.extend(run_record_receipt_problems(rr, rec))
    else:
        if rr.get("schema") != RUN_RECORD_SCHEMA or rr.get("cause") not in RUN_CAUSES:
            tool.append("RUN_RECORD_INVALID")
        if rr.get("arm_id") != rec.get("arm_id") or _int(rr.get("attempt")) != _int(rec.get("attempt")) \
                or rr.get("input_pin") != rec.get("input_pin"):
            tool.append("RUN_RECORD_RECEIPT_CONTRADICTION")
        exp_cause = cause_from_status(status)
        if exp_cause is not None and rr.get("cause") != exp_cause:
            tool.append("RUN_RECORD_RECEIPT_CONTRADICTION")

    # 2. pre-sanitize non-finite records -> TECH-arm (the identity of a repeat); the record form is checked (R3T-P106)
    raw_recs = rec.get("nonfinite_records")
    recs = [r for r in raw_recs if isinstance(r, dict)] if isinstance(raw_recs, list) else []
    if not isinstance(raw_recs, list) or len(recs) != len(raw_recs) or not all(nonfinite_record_ok(r) for r in recs):
        tool.append("NONFINITE_RECORD_INVALID")
    ok_recs = [r for r in recs if nonfinite_record_ok(r)]
    # v2.1 (R3PA-P101): a well-formed record must also agree with this receipt (step place · stored null · site)
    for code in record_receipt_problems(rec, ok_recs, phases):
        tool.append(f"NONFINITE_RECORD_CONTRADICTS_RECEIPT:{code}")
    # v2.4 bundle 2 (R3V23-P104 · R3T-P105 · P106): the list in the arm's real write form (each record once, in the
    # observer's / sanitizers' order, each return source at its own keys, nothing after the step an exception cut)
    for code in record_identity_problems(rec, ok_recs):
        tool.append(f"NONFINITE_RECORD_IDENTITY:{code}")
    if _counter(rec.get("nonfinite_dropped", 0)) is None:
        tool.append("NONFINITE_DROPPED_INVALID")
    if recs:
        first = sorted(recs, key=lambda r: (r.get("step") is None, _int(r.get("step")) or 0))[0]
        arm.append(f"NONFINITE:{first.get('site')}:{first.get('path')}")
    nfp = _nf_paths(rec)
    nf_top = {_top(p) for p in nfp}
    step_nf = [r for r in recs if r.get("site") == "step"]
    obs_nf = {str(r.get("path")) for r in recs if r.get("site") == "observer"}
    n_dw = _phase_len(phases, "DWELL")
    w_start = dwell_window_first_step(n_dw) if n_dw is not None else None
    pinch_load_nf = any(r.get("path") == "j_bn" and r.get("phase") == "PINCH" for r in step_nf)
    # v2 (R3T-P101): a DWELL impulse value derives P_dwell only inside the second-half mean window
    dwell_load_nf = any(r.get("path") == "j_bn" and r.get("phase") == "DWELL" and w_start is not None
                        and (_int(r.get("phase_step")) or 0) >= w_start for r in step_nf)
    w_nf = any(r.get("path") in ("K_before", "K_after", "W_b", "w_blade", "j_bn", "j_bt") for r in step_nf)

    # 3. exception (attribution recorded with the receipt; the derivation flag must be re-derivable, R3T-P104)
    if ex is not None:
        _add_class(classify_exception(ex), f"EXCEPTION:{ex.get('type')}:{ex.get('timing')}", tool, resource, arm)
        # v2.5 (R3RC4-P101): a place the arm runner cannot write (writer form, phase schedule, PRE_STEP observer calls)
        # is independent record damage - TECH-tool on top of the exception's own class
        for code in exception_place_problems(ex, phases, observer=rec.get("observer"), recs=ok_recs):
            tool.append(f"{EXCEPTION_PLACE_PREFIX}:{code}")
        want_derived = postloop_derived(ex.get("first_repo_module"), ex.get("first_repo_line"), ex.get("first_repo_function"),
                                        ex.get("message"), ex.get("timing"), rec.get("postloop_inputs"),
                                        [r for r in recs if r.get("site") in ("core_return", "r2_return")])
        if (ex.get("derived_from_nonfinite") is True) != want_derived:
            tool.append("EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED")
    elif isinstance(status, str) and status.startswith("EXCEPTION:"):
        tool.append("EXCEPTION_RECORD_MISSING")

    # 4. observer counters (always: they are not derived from a cause; range-checked, R3T-P102)
    obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else None
    b_status = "INVALID"
    xf_ok, xf = True, []
    if obs is None:
        tool.append("OBSERVER_MISSING")
    else:
        calls = _counter(obs.get("real_projection_calls"))
        extra_calls = _counter(obs.get("extra_observation_calls"))
        err_cap = (extra_calls + calls + 2) if (calls is not None and extra_calls is not None) else None
        me = _counter(obs.get("memory_errors"), err_cap)
        ie = _counter(obs.get("internal_errors"), err_cap)
        um = _counter(obs.get("unmapped_calls"), calls)
        if me is None or ie is None or um is None:
            tool.append("OBSERVER_COUNTERS_INVALID")
        # v2.6 (R3RC5-P101): calls · extra calls · calls per phase of the writer's form, each named (v2.5: a calls
        # counter that _counter rejected only switched the error caps off)
        tool.extend(f"OBSERVER_COUNTERS_INVALID:{f}" for f in record_form_problems("observer", obs))
        if me:
            resource.append("OBSERVER_EXTRA_CALL_MEMORY_ERROR")
        if ie:
            tool.append("CROSSCHECK:observer_internal_errors")
        if um:
            tool.append("OBSERVER_unmapped_calls")
        b_status, _nvb = la_b_status(obs)
        if b_status == "INVALID":
            tool.append("LA_B_COUNTER_INVALID")
        xf_ok, xf = extra_failures_check(obs, phases)
        if not xf_ok:
            tool.append("EXTRA_CALL_FAILURES_INVALID")
        tool.extend(observer_int_problems(obs))   # v2.2 (N5)
        tool.extend(observer_twin_problems(obs, ok_recs, rec))   # v2.4 bundle 2 (R3V23-P105)

    if core is None:
        if ex is None and not (isinstance(status, str) and status.startswith("EXCEPTION:")):
            tool.append("CORE_RESULT_MISSING")
        return _finish(res, tool, resource, arm, fail, fail_gates, gates, compute_identity(rec))

    # 5. confirmed cause first
    l_ok = True
    if rec.get("status") != core.get("status"):
        tool.append("STATUS_RECEIPT_CORE_MISMATCH")
    early = None
    complete = False
    if status in COMPLETE_STATUSES:
        complete = True
    elif status == "TIME_LIMIT":
        resource.append("TIME_LIMIT")
        early = status
    elif status in EARLY_EXIT_STATUSES:
        info = core.get("domain_exit_info")
        planned = _int(spec["planned_steps"]) if isinstance(spec, dict) else _int(core.get("steps_done"))
        es = _int(info.get("exit_step")) if isinstance(info, dict) else None
        valid = (isinstance(info, dict) and info.get("exit_phase") == status[len("DOMAIN_EXIT_"):] and es is not None
                 and planned is not None and 1 <= es <= planned and core.get("pinch_dwell_completed") is False)
        if valid:
            fail.append(status)
            fail_gates.append("L")
            l_ok = False   # v2 (R3T-P113): the arm's L gate is false, not only its class
            early = status
        else:
            tool.append("DOMAIN_EXIT_INFO_INVALID")
            early = status
    else:
        tool.append(f"STATUS_NOT_IN_TABLE:{status}")
        early = "UNKNOWN"

    # load cells: every load key present, a number or null (null = explained below or by the null scan)
    lo = obs.get("loads_observed") if (obs is not None and isinstance(obs.get("loads_observed"), dict)) else {}
    for q in LOADS:
        if q not in core:
            tool.append(f"CORE_KEY_MISSING:{q}")
        elif core.get(q) is not None and not _is_num(core.get(q)):
            tool.append(f"LOAD_FIELD_TYPE:{q}")
        if obs is not None and (q not in lo or (lo.get(q) is not None and not _is_num(lo.get(q)))):
            tool.append(f"LOAD_OBSERVED_TYPE:{q}")

    # derived (not compared): only the cells the confirmed cause itself produces
    derived: set[str] = set()
    for q in LOADS:
        if q in nf_top or f"loads_observed.{q}" in obs_nf:
            derived.add(f"{q}_bit_equal")
    # v2.4 bundle 2 (R3RC-P301): a located on_step failure may stop its call before the PINCH sample (every window
    # load and I_pinch then miss it) or a DWELL sample inside the second-half window (P_dwell): derived from that cause.
    # The value rule below is the non-finite cause's (a null needs its record); a lost sample leaves the kernel's own
    # value as it is (a window it does not cover is null by construction: the types above and the null scan read it)
    lost_xf = [e for e in xf if e.get("which") == "on_step"] if xf_ok else []
    pinch_lost = any(e.get("phase") == "PINCH" for e in lost_xf)
    dwell_lost = any(e.get("phase") == "DWELL" and w_start is not None and (_int(e.get("phase_step")) or 0) >= w_start
                     for e in lost_xf)
    if pinch_load_nf or pinch_lost:
        for q in PINCH_DERIVED_LOADS:
            if pinch_load_nf and not _load_value_ok(core, lo, q, nf_top, obs_nf, early):
                tool.append(f"LOAD_FIELD_INVALID:{q}")
            derived.add(f"{q}_bit_equal")
    if dwell_load_nf or dwell_lost:
        if dwell_load_nf and not _load_value_ok(core, lo, "P_dwell", nf_top, obs_nf, early):
            tool.append("LOAD_FIELD_INVALID:P_dwell")
        derived.add("P_dwell_bit_equal")
    if w_nf or "ledger_summary.sum_pos_blade" in nfp or "sum_pos_blade_observed" in obs_nf or (xf_ok and xf):
        derived.add("sum_pos_blade_bit_equal")
    if "sum_pos_blade_observed" in obs_nf:
        derived.add("positive_rows_totals")
    if "ledger_summary.e_scale" in nfp or "e_scale_observed" in obs_nf:
        derived.add("e_scale_matches_ledger")
    if early is not None and _int(core.get("steps_done")) == 0 and obs is not None and obs.get("e_scale_status") == "NOT_READ":
        derived.add("e_scale_matches_ledger")   # v2 (R3T-P205): a 0-step stop never reaches the e_scale read
    if obs is not None:
        cc = crosscheck(rec, derived)
        for k, v in cc.items():
            if v is False:
                if k == "positive_rows_consistent":
                    for p in receipt_row_problems(rec, derived):
                        tool.append(f"CROSSCHECK:positive_rows_consistent:{p}")
                else:
                    tool.append(f"CROSSCHECK:{k}")
        tool.extend(stored_sum_problems(rec, ok_recs, xf_ok, xf))   # v2.4 bundle 2 (R3R2-P203 subcase)

    # 6. L-A and the frozen GL conditions (sum_pos_subproj == 0 replaced by L-A)
    ls = core.get("ledger_summary")
    nfp_ledger = {p for p in nfp if p.startswith("ledger_summary.")}
    la = la_a_check(ls, nonfinite_paths=nfp_ledger)
    for c in la["tech_reasons"]:
        tool.append(c)
    if la["class"] == CLASS_FAIL:
        fail.append("LA_A_SUM_LIMIT")
        fail_gates.append("L")
        l_ok = False
    if isinstance(ls, dict):
        ls_mod = dict(ls)
        if "sum_pos_subproj" in ls_mod:
            ls_mod["sum_pos_subproj"] = 0.0
        gl = s3b._verify_finite_gl(ls_mod, w_ad_expected=0.0)
        for e in gl.get("errors", []):
            if e.startswith("NONFINITE_OR_MISSING_"):
                k = e[len("NONFINITE_OR_MISSING_"):]
                if f"ledger_summary.{k}" in nfp:
                    continue
                tool.append(f"GL:{e}")
            elif e.startswith("INVALID_BOOL_"):
                k = e[len("INVALID_BOOL_"):]
                v = ls.get(k)
                if type(v) is bool and v is False:
                    fail.append(f"GL:{e}")
                    fail_gates.append("L")
                    l_ok = False
                else:
                    tool.append(f"GL:{e}")
            elif e in GL_FAIL_CODES:
                fail.append(f"GL:{e}")
                fail_gates.append("L")
                l_ok = False
            else:
                tool.append(f"GL:{e}")
    if obs is not None and b_status == "FAIL":
        fail.append("LA_B_STEP_LIMIT")
        fail_gates.append("L")
        l_ok = False
    if not check_identity:
        # smoke / stand-in receipts: registration-dependent checks are not run
        return _finish(res, tool, resource, arm, fail, fail_gates, gates, compute_identity(rec))

    # 7. registration-dependent checks
    if complete:
        v = r2._verify_arm_spec_and_ledger_r2(core, _r2spec(spec), require_tcoh_20=False)
        for e in v["errors"]:
            if e == "gate_GL_failed":
                continue
            fields, cls = _map_r2_code(e)
            # v2 (R3T-P101): only a non-finite value AT a sub-path the code reads, or the confirmed step cause's own
            # load cells, excuse the code (a top-level neighbour never does)
            if any(_path_hits(f, nfp) for f in fields):
                continue
            if pinch_load_nf and set(fields) & set(PINCH_DERIVED_LOADS):
                continue
            if dwell_load_nf and set(fields) & set(DWELL_DERIVED_FIELDS):
                continue
            if cls == _C_NONZERO:
                if fields and _is_num(core.get(fields[0])):
                    continue
                tool.append(f"R2:{_norm_code(e)}")
            elif cls == _FAIL_L_IF_FINITE:
                # v2 (R3T-P112): a missing key is a record defect, never an L FAIL by an empty all()
                if fields and all(f in core and _fin(core.get(f)) is not None for f in fields):
                    fail.append(f"R2:{_norm_code(e)}")
                    fail_gates.append("L")
                    l_ok = False
                else:
                    tool.append(f"R2:{_norm_code(e)}")
            elif cls == _FAIL_L:
                fail.append(f"R2:{_norm_code(e)}")
                fail_gates.append("L")
                l_ok = False
            elif cls == _KE_FLAG:
                flag = core.get("ke_release_start_sum_consistent")
                if type(flag) is bool and flag is False:
                    if ke_flag_operands_nonfinite(rec):
                        continue
                    tool.append("KE_FLAG_FALSE_FINITE_OPERANDS")
                elif flag is None:
                    tool.append("NULL_SOURCE_UNKNOWN:ke_release_start_sum_consistent")
                else:
                    tool.append("KE_FLAG_TYPE")
            else:
                tool.append(f"R2:{_norm_code(e)}")
    # unknown nulls (source unknown = unresolved TECH-tool, never assumed to be FAIL)
    _null_scan(core, nfp, early, tool)
    # NEG (R7, R8): complete runs only; an early stop's unobserved tail is derived from its cause
    if tag in NEG_TAGS and complete:
        na, ns, ne, nu = (_int(core.get(k)) for k in ("n_attached", "n_separated", "n_domain_exit", "n_unobserved"))
        bth = core.get("bar_theta_react_total_deg") if isinstance(core.get("bar_theta_react_total_deg"), dict) else {}
        tail = core.get("per_disk_tail_am_jn_max")
        if nf_top & NEG_FIELDS:
            gates["NEG"] = None
        elif None in (na, ns, ne, nu) or not isinstance(tail, list) or len(tail) != 7 or "eps" not in bth:
            tool.append("NEG_RECORD_MISSING")
        elif nu != 0:
            tool.append("NEG_TAIL_UNOBSERVED")
        else:
            neg_ok = bool(na == 0 and ns + ne == 7 and _fin(bth.get("eps")) == 0.0
                          and all(_fin(x) == 0.0 for x in tail))
            gates["NEG"] = neg_ok
            if not neg_ok:
                fail.append("NEG_CONDITION")
                fail_gates.append("NEG")
    # C nonzero pinch (complete runs; values derived from non-finite loads are not FAIL)
    if complete:
        nz_ok = True
        for q in NONZERO_FIELDS:
            if q in nf_top or (pinch_load_nf and q in ("P_bar_W", "P_bar_W_half", "P_bar_W_double")) \
                    or (dwell_load_nf and q == "P_dwell"):
                nz_ok = False
                continue
            v = core.get(q)
            if not _is_num(v):
                nz_ok = False
                continue
            if not float(v) > 0.0:
                fail.append(f"NONZERO_PINCH:{q}")
                fail_gates.append("C")
                nz_ok = False
        npin = _int(core.get("n_pinched_dwell_end"))
        if "n_pinched_dwell_end" not in nf_top:
            if npin is None:
                nz_ok = False
            elif npin < 1:
                fail.append("NONZERO_PINCH:n_pinched_dwell_end")
                fail_gates.append("C")
                nz_ok = False
        ip = core.get("I_pinch")
        if "I_pinch" not in nf_top and not pinch_load_nf:
            if _is_num(ip) and float(ip) < 0.0:
                fail.append("NONZERO_PINCH:I_pinch_negative")
                fail_gates.append("C")
                nz_ok = False
        gates["C_nonzero"] = nz_ok
    gates["L"] = l_ok
    return _finish(res, tool, resource, arm, fail, fail_gates, gates, compute_identity(rec))


def _null_scan(core: dict[str, Any], nfp: set[str], early: Any, tool: list[str]) -> None:
    def walk(o: Any, p: str) -> None:
        if o is None:
            if p in nfp:
                return
            if normal_null(p):
                return
            if early is not None and _top(p) in EARLY_STOP_DERIVED_NULL:
                return
            tool.append(f"NULL_SOURCE_UNKNOWN:{_norm_path(p)}")
            return
        if isinstance(o, dict):
            for k, v in o.items():
                walk(v, f"{p}.{k}" if p else str(k))
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{p}[{i}]")

    walk(core, "")


# ---------------------------------------------------------------------------
# 8. Attempts (same pin: at most two), environment change, rerun permission
# ---------------------------------------------------------------------------

def _with(src: dict[str, Any], **kw: Any) -> dict[str, Any]:
    d = dict(src)
    d.update(kw)
    d.setdefault("final_attempt", src.get("attempt"))
    d.setdefault("deterministic_fail", False)
    return d


def _as_tool(src: dict[str, Any], reason: str, next_action: str = "CLOSED_TECH_HOLD", **kw: Any) -> dict[str, Any]:
    return _with(src, **{"class": CLASS_TECH_TOOL, "tech_reasons": [reason, *(src.get("tech_reasons") or [])],
                         "tech_reasons_tool": [reason, *(src.get("tech_reasons_tool") or [])], "next_action": next_action,
                         "fail_gate": None, "deterministic_fail": False, **kw})


def _resolve_pin_block(group: list[dict[str, Any]]) -> dict[str, Any]:
    """One pin: at most two runs; same TECH-arm bits twice in the same complete environment = deterministic FAIL."""
    if len(group) > 2:
        return _as_tool(group[-1], "ATTEMPT_LIMIT_EXCEEDED")
    a1 = group[0]
    if len(group) == 1:
        nxt = {CLASS_TECH_ARM: "RERUN_ONCE", CLASS_TECH_RESOURCE: "RERUN_ONCE", CLASS_TECH_TOOL: "FIX_TOOL_NEW_PIN"}.get(a1.get("class"))
        return _with(a1, next_action=nxt)
    a2 = group[1]
    first = {"first_attempt_receipt_sha256": a1.get("receipt_sha256")}
    if a1.get("class") == CLASS_TECH_TOOL:
        # v2.8 (CA27-06): a TECH-tool is followed by a fixed tool, never by a run in the same pin (L342 · L357).  What such a
        # run left - a FAIL among it - does not vanish behind a new pin: the arm is closed (first author)
        return _as_tool(a2, "TECH_TOOL_RERUN_IN_SAME_PIN")
    if a1.get("class") not in (CLASS_TECH_ARM, CLASS_TECH_RESOURCE):
        return _as_tool(a2, "RERUN_WITHOUT_TECH")
    if software_key(a1.get("env_key")) != software_key(a2.get("env_key")):
        # v2.1 (R3PA-P202): a rerun is '같은 입력 · 같은 환경으로 한 번 다시'; another software environment is the
        # nine-arm change of the viewing boundary (reason before values · first author · once), not this rerun.
        # v2.4 (R3V23-P102, ratified Q2): a rerun in another software key without an eligible nine-arm change is a
        # history violation = TECH-tool, OK or FAIL alike (v2.2-v2.3 let the FAIL stand with a note - dropped).
        return _as_tool(a2, "RERUN_ENV_DIFFERS", **first)
    if a2.get("class") in (CLASS_OK, CLASS_FAIL):
        return _with(a2, next_action=None, **first)
    same_bits = (a1.get("class") == CLASS_TECH_ARM and a2.get("class") == CLASS_TECH_ARM and a1.get("identity") is not None
                 and _jdump(a1.get("identity")) == _jdump(a2.get("identity")))
    if same_bits:
        k1, k2 = a1.get("env_key"), a2.get("env_key")
        if identity_complete(a1.get("identity")) and _key_complete(k1) and _key_complete(k2):
            if _jdump(k1) == _jdump(k2):
                gate = a1.get("fail_gate") or identity_gate(a1.get("identity"))
                return _with(a2, **{"class": CLASS_FAIL, "fail_gate": gate, "deterministic_fail": True,
                                    "fail_reasons": ["DETERMINISTIC_TECH_ARM_REPEAT"], "next_action": None, **first})
        else:
            # R3T-P106: a missing kind / place / environment key is not 'the same bits twice'
            return _as_tool(a2, "REPEAT_EVIDENCE_INCOMPLETE", **first)
    return _with(a2, **{"tech_reasons": [*(a2.get("tech_reasons") or []), "SECOND_ATTEMPT_TECH"],
                        "next_action": "CLOSED_TECH_HOLD", **first})


def new_pin_refusal(older: list[dict[str, Any]], resolved: dict[str, Any], next_key: Any) -> str | None:
    """v2.7 (R3V6C-P102): why an arm may not run in a new pin after the runs `older` of one pin (resolved = their
    outcome), or None.  One rule for the permission before the work (rerun_allowed, so the runner and the --run guard)
    and for every pin boundary of a stored history (resolve_arm): the older pin proven by its receipts · it ended TECH-tool
    · with the tool fix still open (a closed hold - a second TECH, an environment violation - stays closed, L357) · the next
    run in the software environment of that pin's runs (another one is the nine-arm change only, L363)."""
    if any(a.get("pin_verified", True) is not True for a in older):
        return "OLDER_PIN_NOT_VERIFIED"
    if resolved.get("class") != CLASS_TECH_TOOL:
        return "NEW_PIN_WITHOUT_TECH_TOOL"
    if resolved.get("next_action") != "FIX_TOOL_NEW_PIN":
        return "NEW_PIN_AFTER_CLOSED_HOLD"
    if any(software_key(a.get("env_key")) != software_key(next_key) for a in older):
        return "NEW_PIN_ENV_DIFFERS"
    return None


def resolve_arm(attempt_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Attempt limit (section 6-4) over the arm's whole history (v2, R3T-P107).

    Attempt numbers 1 ... N without gaps, at most ATTEMPT_MAX; every attempt in a known pin; pins in contiguous blocks;
    per pin at most two runs; a new pin only where the permission before the work would have given it (new_pin_refusal,
    '새 핀 = TECH-도구 고침 뒤에만'); an older block's FAIL stands (a new pin never overwrites a result); same TECH-arm bits
    twice in the same complete environment = FAIL."""
    atts = sorted([a for a in attempt_results if isinstance(a, dict)], key=lambda a: _int(a.get("attempt")) or 0)
    if not atts:
        return {"class": CLASS_TECH_TOOL, "tech_reasons": ["ARM_ABSENT"], "next_action": "CLOSED_TECH_HOLD",
                "final_attempt": None, "n_attempts": 0, "deterministic_fail": False, "fail_gate": None,
                "fail_reasons": [], "receipt_sha256": None}
    base = {"n_attempts": len(atts)}
    if [_int(a.get("attempt")) for a in atts] != list(range(1, len(atts) + 1)):
        return _as_tool(atts[-1], "ATTEMPT_SEQUENCE_INVALID", **base)
    if len(atts) > ATTEMPT_MAX:
        return _as_tool(atts[-1], "ATTEMPT_NUMBER_LIMIT", **base)
    if any(not (isinstance(a.get("input_pin"), str) and a.get("input_pin")) for a in atts):
        return _as_tool(atts[-1], "ATTEMPT_PIN_UNKNOWN", **base)
    blocks: list[tuple[str, list[dict[str, Any]]]] = []
    for a in atts:
        if blocks and blocks[-1][0] == a["input_pin"]:
            blocks[-1][1].append(a)
        else:
            blocks.append((a["input_pin"], [a]))
    if len({p for p, _g in blocks}) != len(blocks):
        return _as_tool(atts[-1], "PIN_SEQUENCE_INTERLEAVED", **base)
    older: list[Any] = []
    for i, (_pin, grp) in enumerate(blocks[:-1]):
        r = _resolve_pin_block(grp)
        why = new_pin_refusal(grp, r, blocks[i + 1][1][0].get("env_key"))
        if why != "OLDER_PIN_NOT_VERIFIED" and r.get("class") == CLASS_FAIL:
            newer = [a.get("receipt_sha256") for _p, g in blocks[i + 1:] for a in g]
            return _with(r, **base, older_pin_receipts=older, newer_pin_receipts_ignored=newer,
                         pin_note="FAIL_STANDS_A_NEW_PIN_DOES_NOT_OVERWRITE_A_RESULT")
        if why is not None:
            return _as_tool(atts[-1], why, **base)
        older.extend(a.get("receipt_sha256") for a in grp)
    fin = _resolve_pin_block(blocks[-1][1])
    fin.update(base)
    fin["older_pin_receipts"] = older
    return fin


def _att_rr(a: Any) -> dict[str, Any]:
    return a.get("run_record") if (isinstance(a, dict) and isinstance(a.get("run_record"), dict)) else {}


def _att_receipt(a: Any) -> dict[str, Any] | None:
    return a.get("receipt") if (isinstance(a, dict) and isinstance(a.get("receipt"), dict)) else None


def _att_pin(a: Any) -> Any:
    rec = _att_receipt(a)
    return rec.get("input_pin") if rec is not None else _att_rr(a).get("input_pin")


def _att_key(a: Any) -> Any:
    rec = _att_receipt(a)
    return rec.get("env_key") if rec is not None else _att_rr(a).get("env_key")


def _attempts_in_pin(atts: list[dict[str, Any]], pin: str) -> int:
    n = 0
    for a in atts:
        rr = a.get("run_record") if isinstance(a.get("run_record"), dict) else {}
        rec = a.get("receipt") if isinstance(a.get("receipt"), dict) else {}
        if (rr.get("input_pin") or rec.get("input_pin")) == pin:
            n += 1
    return n


def plan_env_change_rerun(arms_input: dict[str, Any], *, pin: str | None = None) -> dict[str, Any]:
    """Environment change (section 6-4, R3VC-P201): all nine arms once more, counted in the same pin."""
    p = pin or code_pin()
    inp = arms_input or {}
    counts = {aid: _attempts_in_pin(atts or [], p) for aid, atts in inp.items()}
    worst = max(counts.values()) if counts else 0
    missing = [sp["arm_id"] for sp in arm_specs() if not inp.get(sp["arm_id"])]
    allowed = bool(counts and worst <= 1 and not missing)
    reason = None
    if missing:
        reason = "AN_ARM_HAS_NO_FIRST_ATTEMPT (아홉 팔 모두 첫 판이 있어야 환경 교체)"
    elif not allowed:
        reason = "AN_ARM_ALREADY_RAN_TWICE_IN_THIS_PIN (아홉 팔 환경 교체 불가 · 남은 TECH = 3B0_R3_TECH_HOLD)"
    return {"allowed": allowed, "max_attempts_in_pin": worst, "reason": reason}


def _err_code(err: Any) -> str:
    """The code part of an error string ('REASON_MISSING:R4' -> 'REASON_MISSING'; 'X (설명)' -> 'X')."""
    m = re.match(r"[A-Z0-9_]+", str(err))
    return m.group(0) if m else "UNKNOWN"


def env_change_eligibility(arms_input: dict[str, Any], *, accounting: Any = None, recorded: bool, pin: str | None = None,
                           new_key: Any = None) -> dict[str, Any]:
    """v2.4 (R3V23-P101 · P102; reopened R3T-P107 · R3PA-P202; ratified Q1): may the nine-arm environment change of
    section 6-4 (L363 '판정 = 새 판') judge this suite?  ONE function for the permission before the work
    (recorded=False: --env-change-check and the --run guard; only the first runs exist, the new key = the current one)
    and for the evaluation after it (recorded=True: first and second runs).  Conditions, in this order (Codex: '첫 9팔만
    분리해 현 핀 · 이전 판 TECH · TOOL 부재 · 시도 한도 · 열쇠'):
      (1) before: the attempt limit (L357, plan_env_change_rerun: every arm has a first run, none ran twice in this pin);
      (2) the old run = the nine attempts 1 and nothing else before the change (NOT_ONLY_FIRST_RUN:<tag>); after it the
          nine arms have exactly attempts 1 and 2 (ATTEMPTS_NOT_ONE_AND_TWO:<tag>); no folder outside the nine arms;
      (3) after: the nine attempts 2 in one pin (PINS_DIFFER) = the change pin (before: the current pin);
      (4) the old run in the change pin, else FIRST_RUN_PIN_NOT_CURRENT alone with RERUN_ENV_GUIDE (first runs in an
          older pin are not this change - Codex Q5 (e));
      (5) no reason on an attempt 1; after: the same registered reason on every attempt 2;
      (6) one software key on the old run and one software key on the new run (before: the current key), both complete
          by the tool's own key rule (env_key_problems on the four software fields) and different after whitespace
          normalisation (v2.5, R3RC4-P102: software_key_complete · software_key_norm) - SOFTWARE_KEYS_NOT_ONE /
          SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE; v2.6 (R3RC5-P103): then both keys of a form env_record writes and
          different with the BLAS name compared without case (software_key_change_problems) -
          SOFTWARE_KEY_FORM:<old|new>.<field> / SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE;
      (7) the old run alone (the nine attempts 1, evaluated as if nothing else existed) is TECH - an unresolved TECH,
          never after a PASS / HOLD (OLD_RUN_NOT_TECH) - and has no TECH-tool (OLD_RUN_TECH_TOOL: a TECH-tool at the
          current pin is fixed in a new pin first, ENV_CHANGE_TOOL_GUIDE - Codex Q5 (e)).
    The old run's evaluation reads classes and reason codes only (a TECH suite yields no comparison values).  The
    approval itself is the runner's --confirm-env-change (the code cannot see it)."""
    inp = arms_input if isinstance(arms_input, dict) else {}
    specs = arm_specs()
    errs: list[str] = []
    res: dict[str, Any] = {"eligible": False, "errors": [], "reason": None}
    if not recorded:
        base = plan_env_change_rerun(inp, pin=pin)
        res["max_attempts_in_pin"] = base["max_attempts_in_pin"]
        if not base["allowed"]:
            errs.append(str(base["reason"]))
    want = [1, 2] if recorded else [1]
    arms: dict[str, list[dict[str, Any]]] = {}
    for sp in specs:
        atts = sorted([a for a in (inp.get(sp["arm_id"]) or []) if isinstance(a, dict)], key=lambda a: _int(a.get("attempt")) or 0)
        arms[sp["arm_id"]] = atts
        if [_int(a.get("attempt")) for a in atts] != want:
            errs.append(f"{'ATTEMPTS_NOT_ONE_AND_TWO' if recorded else 'NOT_ONLY_FIRST_RUN'}:{sp['tag']}")
    if any(k not in arms for k in inp):
        errs.append("UNEXPECTED_ARM_FOLDER")
    first = {aid: next((a for a in atts if _int(a.get("attempt")) == 1), None) for aid, atts in arms.items()}
    second = {aid: next((a for a in atts if _int(a.get("attempt")) == 2), None) for aid, atts in arms.items()}
    if recorded:
        # v2.7 (R3V6C-P201): the form first - a list or a table never reaches the set
        pins = [_att_pin(a) for a in second.values() if a is not None]
        new_pins = {p for p in pins if _is_hex64(p)}
        one_pin = len(new_pins) == 1 and all(_is_hex64(p) for p in pins)
        if not one_pin:
            errs.append("PINS_DIFFER")
        change_pin = next(iter(new_pins)) if one_pin else None
    else:
        change_pin = pin or code_pin()
    if change_pin is not None and any(a is not None and _att_pin(a) != change_pin for a in first.values()):
        errs.append("FIRST_RUN_PIN_NOT_CURRENT")
        res.update(errors=errs[:12], guide=RERUN_ENV_GUIDE)
        return res
    for sp in specs:
        a1 = first[sp["arm_id"]]
        if a1 is not None and _att_rr(a1).get("env_change_reason") is not None:
            errs.append(f"REASON_ON_FIRST_RUN:{sp['tag']}")
    if recorded:
        reasons: dict[str, Any] = {}
        for sp in specs:
            a2 = second[sp["arm_id"]]
            if a2 is None:
                continue
            rsn = _att_rr(a2).get("env_change_reason")
            if not (isinstance(rsn, str) and _REASON_RE.match(rsn)):
                errs.append(f"REASON_MISSING:{sp['tag']}")
            reasons[_jdump(rsn)] = rsn
        if len(reasons) != 1:
            errs.append("REASONS_DIFFER")
        else:
            res["reason"] = next(iter(reasons.values()))
    old_keys = {software_key(_att_key(a)) for a in first.values() if a is not None}
    if recorded:
        new_keys = {software_key(_att_key(a)) for a in second.values() if a is not None}
    else:
        new_keys = {software_key(new_key if new_key is not None else env_key(env_record()))}
    if len(old_keys) != 1 or len(new_keys) != 1:
        errs.append("SOFTWARE_KEYS_NOT_ONE")
    else:
        k_old, k_new = next(iter(old_keys)), next(iter(new_keys))
        # v2.5 (R3RC4-P102): both keys complete by the tool's own key rule and different after whitespace
        # normalisation (L363 / L368: a key changed only in blanks is the same environment; an incomplete old key
        # cannot show that the environment changed - v2.5 reading)
        if not software_key_complete(k_new) or not software_key_complete(k_old) \
                or software_key_norm(k_new) == software_key_norm(k_old):
            errs.append("SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE")
        else:
            # v2.6 (R3RC5-P103): both keys of a form env_record writes; a BLAS name changed only in case = no change
            errs.extend(software_key_change_problems(k_old, k_new))
    old_carries = any(_att_rr(a).get("env_change_reason") not in (None, "") for a in first.values() if a is not None)
    if all(a is not None for a in first.values()) and not old_carries:
        # the old run alone; no record of it carries a reason, so its evaluation never asks this function again
        try:
            ev = evaluate_r3({aid: [a] for aid, a in first.items()}, accounting=accounting)
            if ev.get("verdict") != VERDICT_TECH:
                errs.append("OLD_RUN_NOT_TECH")
            elif "TECH_TOOL" in (ev.get("reasons") or []):
                errs.append("OLD_RUN_TECH_TOOL")
                res["guide"] = ENV_CHANGE_TOOL_GUIDE
        except Exception as exc:  # noqa: BLE001
            errs.append(f"EVALUATION_ERROR:{type(exc).__name__}")
    res.update(eligible=not errs, errors=errs[:12])
    return res


def env_change_plan(arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any] | None:
    """The evaluation's side of env_change_eligibility (v2.4).  None = no run record carries an environment-change
    reason.  Valid = eligible (recorded=True): the nine arms have exactly attempts 1 and 2, the attempts 2 in one pin
    with the first runs, the same reason on every attempt 2 (none on attempt 1), one software key on the first runs and
    one different, complete software key on the second runs (v2.5: both keys complete by the tool's key rule, different
    after whitespace normalisation), and the first runs alone were TECH without a TECH-tool.
    The approval itself is the runner's confirmation flags (the code cannot see it)."""
    inp = arms_input if isinstance(arms_input, dict) else {}
    if not any(_att_rr(a).get("env_change_reason") not in (None, "") for atts in inp.values() for a in (atts or [])):
        return None
    el = env_change_eligibility(inp, accounting=accounting, recorded=True)
    return {"valid": el["eligible"], "errors": el["errors"], "reason": el["reason"]}


def _resolve_env_change(results: list[dict[str, Any]]) -> dict[str, Any]:
    """An eligible nine-arm environment change (v2.4, ratified Q1 - registration L363 '판정 = 새 판'): each arm is judged
    by its attempt 2 alone.  The first run is history: its receipt sha256 is kept here and its class is reported after
    the verdict (environment_change.old_run); a first-run FAIL no longer stands (the v2-v2.3 reading is dropped)."""
    rs = sorted(results, key=lambda r: _int(r.get("attempt")) or 0)
    a1, a2 = rs[0], rs[1]
    return _with(a2, next_action=None if a2.get("class") in (CLASS_OK, CLASS_FAIL) else "CLOSED_TECH_HOLD", n_attempts=2,
                 env_change=True, first_attempt_receipt_sha256=a1.get("receipt_sha256"))


def _record_faults(a: Any) -> list[str]:
    b = a.get("binding") if isinstance(a, dict) else None
    return list(b.get("faults") or []) if isinstance(b, dict) else []


def _classify_stored(a: dict[str, Any], spec: Any, accounting: Any) -> dict[str, Any]:
    """v2.7: one loaded attempt -> its class, for the resolution and for --verify-out alike: its hash binding, and the
    accounting state of its job that a later attempt's --run guard read (job_states: that permission was used; the
    current accounting decides every new one)."""
    acc = {**(accounting or {}), **(a.get("job_states") or {})}
    return classify_attempt(a.get("receipt"), a.get("run_record"), spec, accounting=acc,
                            folder_attempt=_int(a.get("attempt")), binding=a.get("binding"))


def _arm_results(atts: list[dict[str, Any]], spec: dict[str, Any], accounting: Any) -> list[dict[str, Any]]:
    out = []
    for a in atts:
        dir_att = _int(a.get("attempt"))
        r = _classify_stored(a, spec, accounting)
        r["receipt_sha256"] = a.get("receipt_sha256")
        rec = _att_receipt(a)
        if dir_att is not None and ((r.get("attempt") is not None and dir_att != r["attempt"])
                                    or (rec is not None and _int(rec.get("attempt")) != dir_att)):
            r = dict(r)
            r["tech_reasons"] = [*r["tech_reasons"], "ATTEMPT_FOLDER_MISMATCH"]
            r["tech_reasons_tool"] = [*r["tech_reasons_tool"], "ATTEMPT_FOLDER_MISMATCH"]
            r["class"] = CLASS_TECH_TOOL
        if r.get("attempt") is None:
            r["attempt"] = dir_att
        out.append(r)
    return out


def resolve_suite(arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any]:
    """Per-arm resolution over the suite (R3T-P107): the environment-change plan, then one software environment over
    the judged attempts.  v2.4 (ratified Q1 · Q2): an eligible change is judged on the nine attempts 2 alone; a second
    run that is not eligible makes every arm with a second run (or a reason) TECH-tool (ENV_CHANGE_NOT_ELIGIBLE_<why>);
    a lone arm in another Python / NumPy / BLAS = TECH-tool, OK or FAIL alike (no FAIL stands next to it)."""
    specs = arm_specs()
    inp = arms_input if isinstance(arms_input, dict) else {}
    plan = env_change_plan(inp, accounting=accounting)
    per_arm: dict[str, dict[str, Any]] = {}
    finals: dict[str, dict[str, Any]] = {}
    results: dict[str, list[dict[str, Any]]] = {}
    for sp in specs:
        aid = sp["arm_id"]
        atts = inp.get(aid) or []
        if not atts:
            fin = resolve_arm([])
        else:
            res = _arm_results(atts, sp, accounting)
            results[aid] = res
            if plan is not None and plan["valid"]:
                fin = _resolve_env_change(res)
            elif plan is not None and (len(atts) > 1 or any(_att_rr(a).get("env_change_reason") not in (None, "")
                                                            for a in atts)):
                # v2.4 (R3V23-P101): a second run that is no eligible change = history violation (never PASS)
                code = _err_code(plan["errors"][0]) if plan["errors"] else "UNKNOWN"
                fin = _as_tool(resolve_arm(res), f"ENV_CHANGE_NOT_ELIGIBLE_{code}", env_change_errors=plan["errors"])
            else:
                fin = resolve_arm(res)
        fin["tag"] = sp["tag"]
        if any(not env_key_fields_wellformed(k) for a in atts for k in (_att_key(a), _att_rr(a).get("env_key"))):
            fin = _as_tool(fin, "ENV_KEY_FIELD_FORM")   # v2.4 (R3V23-P202): a structured TECH, not a TypeError
        damaged = [f"{c}@attempt_{_int(a.get('attempt'))}" for a in atts for c in _record_faults(a)]
        if damaged:
            # v2.7: any attempt of the arm whose files are not what the worker wrote closes it, whatever its place in the
            # history (an edited old run, an older pin, a first attempt behind a clean second one); first author
            fin = _as_tool(fin, damaged[0])
        per_arm[aid] = fin
        if atts:
            by_att = {(_int(a.get("attempt"))): a for a in atts}
            finals[aid] = by_att.get(fin.get("final_attempt")) or atts[-1]
    keys = {aid: software_key(_att_key(a)) for aid, a in finals.items()}
    if len(set(keys.values())) > 1:
        ranked: dict[Any, int] = {}
        for k in keys.values():
            ranked[k] = ranked.get(k, 0) + 1
        order = sorted(ranked.values(), reverse=True)
        major = max(ranked, key=lambda k: ranked[k]) if (len(order) == 1 or order[0] > order[1]) else None
        for aid, k in keys.items():
            if major is not None and k == major:
                continue
            # v2.4 (ratified Q2): a FAIL in another software key without an eligible change no longer stands
            per_arm[aid] = _as_tool(per_arm[aid], "SOFTWARE_KEY_DIFFERS_FROM_SUITE", tag=per_arm[aid].get("tag"))
    unexpected = sorted(k for k in inp if k not in {sp["arm_id"] for sp in specs})
    return {"per_arm": per_arm, "finals": finals, "extra": ["UNEXPECTED_ARM_FOLDER"] if unexpected else [], "plan": plan,
            "results": results}


# v2.2 (N2, recheck (e)): what is left when neither a single-arm rerun here nor a nine-arm environment change is a
# registered path (section 6-4: the environment change is counted in one pin with the first runs, the rerun runs in the
# software environment the arm last ran in).  One line (the runner reads line 1); no decimals (_norm_reason).
RERUN_ENV_GUIDE = ("(가) 마지막으로 돈 소프트웨어 환경 (Python · NumPy · BLAS 판) 이 남아 있으면 그 환경에서 --rerun-check 가 "
                   "허락한 팔만 다시 (도구를 고친 새 핀이면 그 핀으로) · (나) 남아 있지 않으면 등록에 정한 길이 없다 = "
                   "1저자 판단 (예: r3 를 3B0_R3_TECH_HOLD 로 닫고 r4 등록에서 다룸)")
# v2.4 (Codex Q5 (e)): a TECH-tool in the old run at the current pin is not fixed by an environment change - the tool
# fix (a new pin) comes first; then the paths of RERUN_ENV_GUIDE.  One line, no decimals.
ENV_CHANGE_TOOL_GUIDE = "TECH-도구 = 환경 교체가 아니라 도구를 고친 새 핀이 먼저 · 그 뒤 " + RERUN_ENV_GUIDE


def launch_runs(arms_input: Any) -> list[dict[str, Any]]:
    """v2.8: the attempts 1 the launch made - those whose run record names no accounting state they were allowed on (a
    first run made later names the launch's, first_run_refusal)."""
    inp = arms_input if isinstance(arms_input, dict) else {}
    return [a for atts in inp.values() for a in atts or []
            if _int(a.get("attempt")) == 1 and _att_rr(a) and not _att_rr(a).get("earlier_job_states")]


def _record_whole(a: Any) -> bool:
    """v2.9 (R3V8C-P103): an attempt another arm's permission can stand on - undamaged by its hash note, with a run record,
    a pin and a complete software key."""
    return (not _record_faults(a) and bool(_att_rr(a)) and _is_hex64(_att_pin(a))
            and software_key_complete(software_key(_att_key(a))))


def _just_starting(a: Any) -> bool:
    """v2.9.1 (CA29-04): an attempt between its folder and its first record: no run record, no receipt, nothing damaged.  A
    worker is there for some milliseconds; one killed there stays there."""
    return isinstance(a, dict) and a.get("run_record") is None and a.get("receipt") is None and not _record_faults(a)


FIRST_RUN_GUIDES = {
    "NO_FIRST_ATTEMPT": "no arm has started in this folder: the runner's start",
    "UNEXPECTED_ARM_FOLDER": "the results folder also holds what is no arm of the registration: ask the first author",
    "OTHER_ARM_RECORDS_NOT_CLEAN": "another arm is just starting, or its records are damaged or incomplete: ask again in some minutes; "
                                   "if it stays, ask the first author",
    "LAUNCH_JOB_NOT_OVER": "the accounting must name the end of the launch's job: ask again when it does",
    "FIRST_RUN_PIN_DIFFERS": "a first run is made with the tool version the other arms' first runs were made with",
    "FIRST_RUN_ENV_DIFFERS": "a first run is made in the software environment (Python, NumPy, BLAS) of the other arms",
}


def first_run_refusal(arms_input: Any, *, accounting: Any = None, pin: str | None = None) -> str | None:
    """v2.8 (CA27-02): why an arm without any attempt (its start could not be recorded, so nothing was computed) may not
    make its first run now, or None.  The launch must be over by the accounting (a job still running could start the arm
    itself); the run is made in the pin of the other arms' first runs and in the software environment of all their
    runs; never beside a nine-arm environment change.  Until then the set stays TECH (ARM_ABSENT).
    v2.9 (R3V8C-P103 · R3V8A-P101): all of this is read from the other arms' records, so every attempt in the folder is
    one of a registered arm and whole first (_record_whole); one that is not allows nothing, however clean the rest is."""
    inp = arms_input if isinstance(arms_input, dict) else {}
    if set(inp) - set(spec_by_id()):
        return "UNEXPECTED_ARM_FOLDER"
    runs = [a for atts in inp.values() for a in atts or []]
    if not runs:
        return "NO_FIRST_ATTEMPT"
    if any(not _record_whole(a) for a in runs):
        return "OTHER_ARM_RECORDS_NOT_CLEAN"
    if any(_att_rr(a).get("env_change_reason") not in (None, "") for a in runs):
        return "ENVIRONMENT_CHANGE_RECORDED"
    acc = accounting if isinstance(accounting, dict) else {}
    jobs = {str(_att_rr(a).get("job_id")) for a in launch_runs(inp)}
    if not jobs or any(acc.get(j) not in JOB_END_STATES for j in jobs):
        return "LAUNCH_JOB_NOT_OVER"
    cur = pin or code_pin()
    if any(_int(a.get("attempt")) == 1 and _att_pin(a) != cur for a in runs):
        return "FIRST_RUN_PIN_DIFFERS"
    now = software_key(env_key(env_record()))
    if any(software_key(_att_key(a)) != now for a in runs):
        return "FIRST_RUN_ENV_DIFFERS"
    return None


def rerun_allowed(arms_input: dict[str, Any], arm_id: str, *, accounting: Any = None, pin: str | None = None) -> dict[str, Any]:
    """Single-arm rerun permission from the same suite resolution the verdict uses (R3T-P107 · agy ④).

    next attempt = the arm's largest folder number + 1.  In the current pin: only RERUN_ONCE.  An arm whose attempts
    are all in an older pin that resolved TECH-tool may make its first run in the current (fixed) pin.

    v2.2 (N2): another software key points to the nine-arm environment change only when that change is allowed now;
    otherwise to the arm's last software environment with RERUN_ENV_GUIDE.
    v2.8 (CA27-02): an arm without any attempt = its first run after the launch (next_attempt 1, first_run_refusal)."""
    specs = spec_by_id()
    if arm_id not in specs:
        return {"allowed": False, "reason": "NOT_A_REGISTERED_ARM"}
    atts = (arms_input or {}).get(arm_id) or []
    if not atts:
        why = first_run_refusal(arms_input, accounting=accounting, pin=pin)
        if why is None:
            return {"allowed": True, "next_attempt": 1}
        return {"allowed": False, "reason": why, **({"guide": FIRST_RUN_GUIDES[why]} if why in FIRST_RUN_GUIDES else {})}
    suite = resolve_suite(arms_input, accounting=accounting)
    fin = suite["per_arm"][arm_id]
    nums = [n for n in (_int(a.get("attempt")) for a in atts) if n is not None]
    nxt = (max(nums) + 1) if nums else None
    if nxt is None or nxt > ATTEMPT_MAX:
        return {"allowed": False, "reason": "ATTEMPT_NUMBER_LIMIT", "class": fin.get("class")}
    if suite["plan"] is not None:
        return {"allowed": False, "reason": "ENVIRONMENT_CHANGE_RECORDED", "class": fin.get("class")}
    cur = pin or code_pin()
    ordered = sorted(atts, key=lambda a: _int(a.get("attempt")) or 0)
    last = ordered[-1]
    if _att_pin(last) == cur:
        why = None if fin.get("next_action") == "RERUN_ONCE" else f"NEXT_ACTION_{fin.get('next_action')}"
    elif any(_att_pin(a) == cur for a in ordered):
        why = "PIN_SEQUENCE_INTERLEAVED"   # v2.7: a pin the arm already left
    else:
        # the first run in the current (fixed) pin: the rule resolve_arm applies at the same boundary (v2.7)
        results = sorted(suite["results"].get(arm_id) or [], key=lambda r: _int(r.get("attempt")) or 0)
        why = new_pin_refusal([r for a, r in zip(ordered, results) if _att_pin(a) == _att_pin(last)], fin, env_key(env_record()))
    if why in (None, "NEW_PIN_ENV_DIFFERS"):
        # v2.1 (R3PA-P202): the rerun runs in the software environment the arm last ran in; another one is the
        # nine-arm environment change (--env-change-check), never a single-arm rerun
        if why is not None or software_key(env_key(env_record())) != software_key(_att_key(last)):
            if env_change_allowed_now(arms_input, accounting=accounting, pin=cur).get("allowed"):
                return {"allowed": False, "reason": "RERUN_ENV_DIFFERS", "class": fin.get("class"), "hint": "--env-change-check"}
            return {"allowed": False, "reason": "RERUN_ENV_DIFFERS", "class": fin.get("class"),
                    "hint": "RERUN_IN_LAST_SOFTWARE_ENV", "guide": RERUN_ENV_GUIDE}   # v2.2 (N2)
        return {"allowed": True, "next_attempt": nxt, "class": fin.get("class")}
    return {"allowed": False, "reason": why, "class": fin.get("class")}


def env_change_allowed_now(arms_input: dict[str, Any], *, accounting: Any = None, current_key: Any = None,
                           pin: str | None = None) -> dict[str, Any]:
    """Runner rerun-env precondition = env_change_eligibility before the work (v2.4: the same function and the same
    conditions the evaluation applies after it - the attempt limit, only the nine first runs, in the current pin, no
    reason on them, one old software key and a different current one, both complete by the tool's key rule and different
    after whitespace normalisation (v2.5), the first runs TECH without a TECH-tool).  v2.2 (N2, recheck (e)): first runs in an older pin are refused alone, with RERUN_ENV_GUIDE; v2.4
    (Codex Q5 (e)): a TECH-tool at the current pin is refused with ENV_CHANGE_TOOL_GUIDE (the tool fix comes first).
    The approval itself is the runner's --confirm-env-change (the code cannot see it)."""
    el = env_change_eligibility(arms_input, accounting=accounting, recorded=False, pin=pin, new_key=current_key)
    res = {"allowed": el["eligible"], "errors": el["errors"], "max_attempts_in_pin": el["max_attempts_in_pin"]}
    if el.get("guide"):
        res["guide"] = el["guide"]
    return res


def job_states_of(atts: Any, accounting: Any) -> dict[str, str]:
    """v2.7: the accounting states this guard read for the jobs of an arm's earlier attempts (v2.8: for a first run made
    later, of the launch).  They are noted with the attempt it allows: a later query without an answer then changes no
    verdict of finished work (_classify_stored)."""
    acc = accounting if isinstance(accounting, dict) else {}
    jobs = sorted({str(_att_rr(a).get("job_id")) for a in atts or []})
    return {j: acc[j] for j in jobs if j in acc}


def run_attempt_problems(arms_input: dict[str, Any], specs: list[dict[str, Any]], attempt: int, env_reason: Any, *,
                         accounting: Any = None) -> list[str]:
    """--run guard (R3T-P107): the attempt number = the arm's next folder number, and a rerun is one the evaluator
    allows (the same function the runner asks), before any folder is created.  v2.8: so is a first run beside other arms'
    attempts; the launch itself (nothing on disk) asks for nothing."""
    errs: list[str] = []
    inp = arms_input or {}
    if env_reason is not None:
        if not (isinstance(env_reason, str) and _REASON_RE.match(env_reason)):
            errs.append("ENV_CHANGE_REASON_FORM")
        if int(attempt) != 2 or sorted(sp["arm_id"] for sp in specs) != sorted(sp["arm_id"] for sp in arm_specs()):
            errs.append("ENV_CHANGE_NEEDS_ALL_ARMS_ATTEMPT_2")
        chk = env_change_allowed_now(inp, accounting=accounting)
        if not chk["allowed"]:
            errs.extend(chk["errors"][:4])
        return errs
    for sp in specs:
        atts = inp.get(sp["arm_id"]) or []
        nums = sorted(n for n in (_int(a.get("attempt")) for a in atts) if n is not None)
        want = (nums[-1] + 1) if nums else 1
        if int(attempt) != want:
            errs.append(f"{sp['arm_id']}:ATTEMPT_NOT_NEXT")
        elif int(attempt) > 1 or any(inp.values()):
            ra = rerun_allowed(inp, sp["arm_id"], accounting=accounting)
            if not ra.get("allowed") or ra.get("next_attempt") != int(attempt):
                errs.append(f"{sp['arm_id']}:{'RERUN' if atts else 'FIRST_RUN'}_NOT_ALLOWED")
    return errs


# ---------------------------------------------------------------------------
# 9. Gates C (time pairs, GC-1 overlay), hypothetical table, report-only cells, replay
# ---------------------------------------------------------------------------

def gc1_overlay(g: dict[str, Any], r_min: float, *, r_max: float | None = None, ga_frac: float | None = None) -> dict[str, Any]:
    """r3 overlay on the frozen GC-1 output: ga ∧ (sat ∨ (ord ∧ R >= R_min [∧ R <= R_max])); R null with ord_ok = ∞."""
    if ga_frac is None:
        ga = g.get("ga_ok") is True
    else:
        x3 = abs(float(g["x"][2]))
        ga = bool(abs(float(g["d2"])) <= ga_frac * x3)
    sat = g.get("sat_ok") is True
    ordk = g.get("ord_ok") is True
    rv = g.get("R")
    r_used = math.inf if (rv is None and ordk) else rv
    r_ok = r_used is not None and r_used >= r_min and (r_max is None or r_used <= r_max)
    return {"pass": bool(ga and (sat or (ordk and r_ok))), "R_used": None if r_used is None or not math.isfinite(r_used) else r_used,
            "R_infinite": bool(r_used is not None and not math.isfinite(r_used)), "ga": ga, "sat": sat, "ord": ordk}


class NotComputable:
    """A value emptied by a confirmed cause (early exit, deterministic FAIL) of a FAIL arm (R3T-P113 · registration
    먼저 가르기 3): its cells read 'not computable · cause', never a MISSING (TECH-tool) cell nor a gate FAIL."""

    __slots__ = ("cause",)

    def __init__(self, cause: str) -> None:
        self.cause = str(cause)

    def __repr__(self) -> str:
        return f"NotComputable({self.cause})"


def _nc_of(*vals: Any) -> NotComputable | None:
    return next((v for v in vals if isinstance(v, NotComputable)), None)


def _plain(v: Any) -> Any:
    return None if isinstance(v, NotComputable) else v


def _not_computable(nc: NotComputable) -> dict[str, Any]:
    return {"computable": False, "pass": None, "reason": "NOT_COMPUTABLE", "cause": nc.cause, "tech_class": None}


def eval_ladder(x1: Any, x2: Any, x3: Any, *, r_min: float, r_max: float | None = None, ga_frac: float | None = None) -> dict[str, Any]:
    nc = _nc_of(x1, x2, x3)
    if nc is not None:
        return _not_computable(nc)
    vals = [x1, x2, x3]
    if not all(_is_num(v) for v in vals):
        return {"computable": False, "pass": None, "reason": "MISSING", "tech_class": CLASS_TECH_TOOL}
    if not all(math.isfinite(float(v)) for v in vals):
        return {"computable": False, "pass": None, "reason": "NONFINITE", "tech_class": CLASS_TECH_ARM}
    g = r2._eval_gc1_scale_invariant(float(x1), float(x2), float(x3), sat=cm.GC_SAT_INTEGRAL_POSTHOC, ladder="grid")
    if "ord_ok" not in g:
        return {"computable": False, "pass": None, "reason": g.get("reason"), "frozen": g, "tech_class": None}
    ov = gc1_overlay(g, r_min, r_max=r_max, ga_frac=ga_frac)
    return {"computable": True, "pass": ov["pass"], "x": [float(x1), float(x2), float(x3)], "d1_rel": g.get("d1_rel"),
            "d2_rel": g.get("d2_rel"), "R": g.get("R"), "R_infinite": ov["R_infinite"], "r_min": r_min, "r_max": r_max,
            "ga_frac": GA_FRAC if ga_frac is None else ga_frac, "ga_ok": ov["ga"], "sat_ok": ov["sat"], "ord_ok": ov["ord"],
            "frozen": g, "tech_class": None}


def eval_time_pair(base: Any, fine: Any) -> dict[str, Any]:
    nc = _nc_of(base, fine)
    if nc is not None:
        return _not_computable(nc)
    if not (_is_num(base) and _is_num(fine)):
        return {"computable": False, "pass": None, "reason": "MISSING", "tech_class": CLASS_TECH_TOOL}
    if not (math.isfinite(float(base)) and math.isfinite(float(fine))):
        return {"computable": False, "pass": None, "reason": "NONFINITE", "tech_class": CLASS_TECH_ARM}
    o = r2._rel_pair_strict(float(base), float(fine))
    return {"computable": o.get("rel_diff") is not None, "pass": bool(o.get("pass")), "rel_diff": o.get("rel_diff"),
            "reason": o.get("reason"), "base": float(base), "fine": float(fine), "tech_class": None}


RULES_REGISTERED: dict[str, Any] = {
    "time_pairs": (("P_bar_W", "R2", "R5"), ("P_bar_W", "R3", "R6"), ("P_dwell", "R1", "R4"), ("P_dwell", "R2", "R5"),
                   ("P_dwell", "R3", "R6")),
    "ladders": ({"q": "P_bar_W", "arms": ("R2", "R3", "R9"), "r_min": R_MIN["P_bar_W"], "r_max": None, "ga_frac": None},
                {"q": "P_dwell", "arms": ("R1", "R2", "R3"), "r_min": R_MIN["P_dwell"], "r_max": None, "ga_frac": None}),
    "seed_contrast": False,
    "l_mode": "LA",
}


def _seed_contrast(vals: dict[str, dict[str, Any]]) -> dict[str, Any]:
    pairs = []
    ok = True
    computable = True
    reason = None
    for q in ("P_bar_W", "P_dwell"):
        for other, seed in (("R7", 202), ("R8", 101)):
            p = eval_time_pair(vals[other].get(q), vals["R3"].get(q))
            pairs.append({"quantity": q, "other_seed": seed, "rel_diff": p.get("rel_diff"), "pass": p.get("pass"),
                          "reason": p.get("reason"), "denominator": "s404"})
            if p.get("rel_diff") is None:
                computable = False
                reason = p.get("reason")
            elif not p["pass"]:
                ok = False
    return {"computable": computable, "pass": ok if computable else None, "pairs": pairs, "reason": reason}


def c_rules_eval(vals: dict[str, dict[str, Any]], rules: dict[str, Any]) -> dict[str, Any]:
    """C items; pass = False if a computable item fails, None if an item is not computable (a confirmed cause emptied
    it, R3T-P113) and none fails, else True."""
    tps: dict[str, Any] = {}
    fail = False
    nc = False
    computable = True

    def take(p: dict[str, Any]) -> None:
        nonlocal fail, nc
        if p.get("reason") == "NOT_COMPUTABLE":
            nc = True
        elif not p.get("pass"):
            fail = True

    for q, b, f in rules["time_pairs"]:
        p = eval_time_pair(vals[b].get(q), vals[f].get(q))
        tps[f"{q}:{b}->{f}"] = p
        if not p.get("computable"):
            computable = computable and p.get("reason") == "ZERO_DENOMINATOR"
        take(p)
    lads: dict[str, Any] = {}
    for lad in rules["ladders"]:
        x = [vals[a].get(lad["q"]) for a in lad["arms"]]
        e = eval_ladder(*x, r_min=lad["r_min"], r_max=lad["r_max"], ga_frac=lad["ga_frac"])
        lads[f"{lad['q']}:{'-'.join(lad['arms'])}"] = e
        take(e)
    sc = None
    if rules.get("seed_contrast"):
        sc = _seed_contrast(vals)
        if not sc["computable"]:
            computable = False
            if sc.get("reason") == "NOT_COMPUTABLE":
                nc = True
            else:
                fail = True
        elif not sc.get("pass"):
            fail = True
    passed: bool | None = False if fail else (None if nc else True)
    return {"pass": passed, "computable": computable, "time_pairs": tps, "ladders": lads, "seed_contrast": sc}


def _verdict_from(l_ok: Any, neg_ok: Any, nonzero_ok: Any, c_ok: Any) -> str:
    return VERDICT_PASS if (l_ok is True and neg_ok is True and nonzero_ok is True and c_ok is True) else VERDICT_HOLD


def _rules_with(**changes: Any) -> dict[str, Any]:
    r = {k: (list(v) if isinstance(v, tuple) else v) for k, v in RULES_REGISTERED.items()}
    r["ladders"] = [dict(x) for x in RULES_REGISTERED["ladders"]]
    r.update(changes)
    return r


def hypothetical_table(ctx: dict[str, Any]) -> list[dict[str, Any]]:
    """Section 6-7 (report only, never a judgment input): local value + full hypothetical verdict per alternative."""
    vals = ctx["values"]
    l_ok, l_c_ok, neg_ok, nz_ok = ctx["l_ok"], ctx["l_c_ok"], ctx["neg_ok"], ctx["nonzero_ok"]
    reg = RULES_REGISTERED
    rows: list[dict[str, Any]] = []

    def full(rules: dict[str, Any], *, l_override: bool | None = None) -> str:
        res = c_rules_eval(vals, rules)
        return _verdict_from(l_ok if l_override is None else l_override, neg_ok, nz_ok, res["pass"])

    def add(rid: str, desc: str, local: Any, local_value: Any, full_v: Any, reason: Any = None) -> None:
        if local == "NOT_COMPUTABLE":
            full_v = "NOT_COMPUTABLE"
        rows.append({"id": rid, "alternative": desc, "local": local, "local_value": local_value, "full": full_v, "reason": reason})

    def lad(q: str, arms: tuple[str, ...], r_min: float, r_max: float | None = None, ga_frac: float | None = None) -> dict[str, Any]:
        return {"q": q, "arms": arms, "r_min": r_min, "r_max": r_max, "ga_frac": ga_frac}

    def local_of(items: list[dict[str, Any]]) -> tuple[Any, Any]:
        for it in items:
            if not it.get("computable"):
                return "NOT_COMPUTABLE", it.get("reason")
        return all(bool(it.get("pass")) for it in items), None

    # S1: P_bar_W 18c time pair
    p1 = eval_time_pair(vals["R1"].get("P_bar_W"), vals["R4"].get("P_bar_W"))
    loc, why = local_of([p1])
    add("S1", "(b-iii) P_bar_W 18c time pair gate", loc, p1, full(_rules_with(time_pairs=[*reg["time_pairs"], ("P_bar_W", "R1", "R4")])), why)
    # S2: P_dwell 24 -> 36 -> 48c (R_min 1.677)
    l2 = eval_ladder(*[vals[a].get("P_dwell") for a in ("R2", "R3", "R9")], r_min=1.677)
    loc, why = local_of([l2])
    add("S2", "(a3) P_dwell 24-36-48c GC-1 gate", loc, l2,
        full(_rules_with(ladders=[*reg["ladders"], lad("P_dwell", ("R2", "R3", "R9"), 1.677)])), why)
    # S3 / S4: window 2W / W/2 as a gate (ladder + 24 / 36c pairs)
    for rid, q, desc in (("S3", "P_bar_W_double", "(c2) 2W window gate"), ("S4", "P_bar_W_half", "(c3) W/2 window gate")):
        lw = eval_ladder(*[vals[a].get(q) for a in ("R2", "R3", "R9")], r_min=1.677)
        pa = eval_time_pair(vals["R2"].get(q), vals["R5"].get(q))
        pb = eval_time_pair(vals["R3"].get(q), vals["R6"].get(q))
        loc, why = local_of([lw, pa, pb])
        add(rid, desc, loc, {"ladder": lw, "pair_24": pa, "pair_36": pb},
            full(_rules_with(ladders=[*reg["ladders"], lad(q, ("R2", "R3", "R9"), 1.677)],
                             time_pairs=[*reg["time_pairs"], (q, "R2", "R5"), (q, "R3", "R6")])), why)
    # S5: nu 1/4 ladders 18 -> 24 -> 36c (both quantities)
    la_ = eval_ladder(*[vals[a].get("P_bar_W") for a in ("R4", "R5", "R6")], r_min=0.843)
    lb_ = eval_ladder(*[vals[a].get("P_dwell") for a in ("R4", "R5", "R6")], r_min=0.843)
    loc, why = local_of([la_, lb_])
    add("S5", "nu 1/4 ladders 18-24-36c gate", loc, {"P_bar_W": la_, "P_dwell": lb_},
        full(_rules_with(ladders=[*reg["ladders"], lad("P_bar_W", ("R4", "R5", "R6"), 0.843), lad("P_dwell", ("R4", "R5", "R6"), 0.843)])), why)
    # S6: GC-1 upper cap restored on both registered ladders
    c1 = eval_ladder(*[vals[a].get("P_bar_W") for a in ("R2", "R3", "R9")], r_min=1.677, r_max=R_MAX_F3["P_bar_W"])
    c2 = eval_ladder(*[vals[a].get("P_dwell") for a in ("R1", "R2", "R3")], r_min=0.843, r_max=R_MAX_F3["P_dwell"])
    loc, why = local_of([c1, c2])
    add("S6", "(f3) GC-1 upper cap restored", loc, {"P_bar_W": c1, "P_dwell": c2},
        full(_rules_with(ladders=[lad("P_bar_W", ("R2", "R3", "R9"), 1.677, R_MAX_F3["P_bar_W"]),
                                  lad("P_dwell", ("R1", "R2", "R3"), 0.843, R_MAX_F3["P_dwell"])])), why)
    # S7: L-C (partial positive sum == 0) on the nine arms (an arm emptied by a confirmed cause = not computable)
    if l_c_ok["all"] is None:
        add("S7", "(e4) L-C sum_pos_subproj == 0", "NOT_COMPUTABLE", {"per_arm": l_c_ok["per_arm"]}, "NOT_COMPUTABLE",
            "NOT_COMPUTABLE")
    else:
        add("S7", "(e4) L-C sum_pos_subproj == 0", bool(l_c_ok["all"]), {"per_arm": l_c_ok["per_arm"]},
            _verdict_from(bool(l_c_ok["all"]) and l_ok, neg_ok, nz_ok, c_rules_eval(vals, reg)["pass"]))
    # S8: P_bar_W 18 -> 24 -> 36c (C-1 ladder) as a gate
    l8 = eval_ladder(*[vals[a].get("P_bar_W") for a in ("R1", "R2", "R3")], r_min=0.843)
    loc, why = local_of([l8])
    add("S8", "P_bar_W 18-24-36c ladder gate", loc, l8,
        full(_rules_with(ladders=[*reg["ladders"], lad("P_bar_W", ("R1", "R2", "R3"), 0.843)])), why)
    # S9: 36c nu 1/2 seed contrast <= 5 % (s404 denominator, four pairs reported)
    sc = _seed_contrast(vals)
    if not sc["computable"]:
        add("S9", "36c seed contrast <= 5 %", "NOT_COMPUTABLE", sc, "NOT_COMPUTABLE", sc.get("reason"))
    else:
        add("S9", "36c seed contrast <= 5 %", bool(sc["pass"]), sc, full(_rules_with(seed_contrast=True)))
    # S10: Richardson-equivalent ga 0.05/1.5 on P_bar_W 24 -> 36 -> 48c
    l10 = eval_ladder(*[vals[a].get("P_bar_W") for a in ("R2", "R3", "R9")], r_min=1.677, ga_frac=S10_GA_FRAC)
    loc, why = local_of([l10])
    add("S10", "P_bar_W ga 0.05/1.5", loc, l10,
        full(_rules_with(ladders=[lad("P_bar_W", ("R2", "R3", "R9"), 1.677, None, S10_GA_FRAC), reg["ladders"][1]])), why)
    # L1: R_min 0.843 on 24 -> 36 -> 48c (looser)
    l1 = eval_ladder(*[vals[a].get("P_bar_W") for a in ("R2", "R3", "R9")], r_min=0.843)
    loc, why = local_of([l1])
    add("L1", "(f1) R_min 0.843", loc, l1, full(_rules_with(ladders=[lad("P_bar_W", ("R2", "R3", "R9"), 0.843), reg["ladders"][1]])), why)
    # L2: drop the P_bar_W 24c pair; L3: 36c pairs only
    for rid, keep, desc in (("L2", [t for t in reg["time_pairs"] if t != ("P_bar_W", "R2", "R5")], "(b-i) drop P_bar_W 24c pair"),
                            ("L3", [t for t in reg["time_pairs"] if t[1] == "R3"], "(b-0) 36c pairs only")):
        items = [eval_time_pair(vals[b].get(q), vals[f].get(q)) for q, b, f in keep]
        loc, why = local_of(items)
        add(rid, desc, loc, {"pairs": items}, full(_rules_with(time_pairs=keep)), why)
    return rows


def report_only_cells(ctx: dict[str, Any]) -> dict[str, Any]:
    """Section 6-6: computed and reported, never a judgment input."""
    vals = ctx["values"]
    out: dict[str, Any] = {
        "P_bar_W_time_pair_18c": eval_time_pair(vals["R1"].get("P_bar_W"), vals["R4"].get("P_bar_W")),
        "P_bar_W_ladder_18_24_36": eval_ladder(*[vals[a].get("P_bar_W") for a in ("R1", "R2", "R3")], r_min=0.843),
        "P_dwell_ladder_24_36_48": eval_ladder(*[vals[a].get("P_dwell") for a in ("R2", "R3", "R9")], r_min=1.677),
        "rel_36_to_48": {q: eval_time_pair(vals["R3"].get(q), vals["R9"].get(q)) for q in ("P_bar_W", "P_dwell")},
        "windows": {q: {"ladder_24_36_48": eval_ladder(*[vals[a].get(q) for a in ("R2", "R3", "R9")], r_min=1.677),
                        "pair_24": eval_time_pair(vals["R2"].get(q), vals["R5"].get(q)),
                        "pair_36": eval_time_pair(vals["R3"].get(q), vals["R6"].get(q))} for q in ("P_bar_W_half", "P_bar_W_double")},
        "nu_quarter_ladders": {q: eval_ladder(*[vals[a].get(q) for a in ("R4", "R5", "R6")], r_min=0.843) for q in ("P_bar_W", "P_dwell")},
        "I_pinch_diag": {"ladder_18_24_36": eval_ladder(*[vals[a].get("I_pinch") for a in ("R1", "R2", "R3")], r_min=0.843),
                         "pairs": {c: eval_time_pair(vals[b].get("I_pinch"), vals[f].get("I_pinch"))
                                   for c, b, f in (("18", "R1", "R4"), ("24", "R2", "R5"), ("36", "R3", "R6"))}},
        "seed_contrast_36c": {"values": {s: {q: _plain(vals[t].get(q)) for q in ("P_bar_W", "P_dwell")}
                                         for s, t in (("s404", "R3"), ("s202", "R7"), ("s101", "R8"))}},
        "per_arm": ctx.get("per_arm_report", {}),
    }
    return out


def replay_fields_compare(a: Any, b: Any, path: str = "") -> dict[str, Any]:
    mism: list[str] = []
    n = [0]

    def walk(x: Any, y: Any, p: str) -> None:
        if isinstance(x, dict) and isinstance(y, dict):
            if set(x) != set(y):
                mism.append(p + ":keys" if p else "keys")
            for k in sorted(set(x) & set(y)):
                walk(x[k], y[k], f"{p}.{k}" if p else str(k))
            return
        if isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                mism.append(p + ":len")
            for i, (u, v) in enumerate(zip(x, y)):
                walk(u, v, f"{p}[{i}]")
            return
        n[0] += 1
        if isinstance(x, float) and isinstance(y, float):
            if x.hex() != y.hex():
                mism.append(p)
        elif type(x) is not type(y) or x != y:
            mism.append(p)

    walk(a, b, path)
    return {"mismatches": mism, "n_compared": n[0]}


def replay_mode(key_r3: Any, key_ref: Any) -> str:
    return "TECH_CHECK" if (_key_complete(key_r3) and _key_complete(key_ref) and key_r3 == key_ref) else "RECORD_ONLY"


def replay_classify(mode: str, cmp: dict[str, Any]) -> str | None:
    return CLASS_TECH_TOOL if (mode == "TECH_CHECK" and cmp.get("mismatches")) else None


def replay_compare(tag: str, receipt: dict[str, Any]) -> dict[str, Any]:
    """R7 <-> r2 S3B0R2_C36_MU50_DT36H_S202 · R8 PINCH / DWELL <-> C-0 C0D_D7 (keys incomplete here = record only)."""
    rel, sha = REPLAY_REFS[tag]
    p = REPO / rel
    if not p.is_file() or _sha256_file(p) != sha:
        return {"mode": "RECORD_ONLY", "reason": "REFERENCE_UNAVAILABLE_OR_PIN_MISMATCH", "tech_class": None}
    ref = _load_json_strict(p)
    core = receipt.get("core_result_raw") if isinstance(receipt.get("core_result_raw"), dict) else {}
    if tag == "R7":
        a = {k: v for k, v in core.items() if k not in REPLAY_EXCLUDE}
        b = {k: v for k, v in ref.items() if k not in REPLAY_EXCLUDE}
        key_ref = env_key(ref.get("env"))
    else:
        a = {k: core.get(k) for k in REPLAY_R8_FIELDS}
        b = {k: ref.get(k) for k in REPLAY_R8_FIELDS}
        bd_a = core.get("blade_projection_diag") if isinstance(core.get("blade_projection_diag"), dict) else {}
        bd_b = ref.get("blade_projection_diag") if isinstance(ref.get("blade_projection_diag"), dict) else {}
        a["blade_PINCH_DWELL"] = {k: bd_a.get(k) for k in ("PINCH", "DWELL")}
        b["blade_PINCH_DWELL"] = {k: bd_b.get(k) for k in ("PINCH", "DWELL")}
        key_ref = env_key(ref.get("env"))
    cmp = replay_fields_compare(a, b)
    mode = replay_mode(receipt.get("env_key"), key_ref)
    return {"mode": mode, "reference": rel, "reference_sha256": sha, "n_compared": cmp["n_compared"],
            "n_mismatches": len(cmp["mismatches"]), "mismatches": cmp["mismatches"][:50],
            "tech_class": replay_classify(mode, cmp), "key_r3_complete": _key_complete(receipt.get("env_key")),
            "key_ref_complete": _key_complete(key_ref),
            "note": "열쇠 (Python · NumPy · BLAS 이름 · 판 · 코어 · CPU 모델) 가 양쪽 모두 기록되고 같을 때만 TECH · 이 등록 = 기록만"}


# ---------------------------------------------------------------------------
# 10. Suite evaluation (TECH first, no numbers while TECH), summary I/O
# ---------------------------------------------------------------------------

# v2.4 (ratified Q1 · Q2): no FAIL stands next to another software environment any more, so the v2.2 env_notes (N6)
# are gone.  The environment change is reported after the verdict in one history section that the verdict never reads
# (registration L363 '판정 뒤 두 판 모두 보고'): eligible or not, the reason, the codes when not eligible, and for an
# eligible change the old run per arm (tag, class, receipt sha256 - the old run's values are never opened).
def _env_change_history(suite: dict[str, Any]) -> dict[str, Any] | None:
    plan = suite.get("plan")
    if plan is None:
        return None
    rsn = plan.get("reason")
    # the reason only in its registered form (_REASON_RE, a code-like token); another form is a hand edit (the runner
    # and --run refuse it before any folder) and is not echoed - the TECH summary carries codes, not record text (L361)
    ok_rsn = isinstance(rsn, str) and _REASON_RE.match(rsn) is not None
    hist: dict[str, Any] = {"eligible": plan.get("valid") is True, "reason": _norm_reason(rsn) if ok_rsn else None}
    if plan.get("valid") is not True:
        hist["errors"] = [_norm_reason(e) for e in (plan.get("errors") or [])][:12]
        return hist
    old: dict[str, Any] = {}
    for sp in arm_specs():
        r1 = next((r for r in (suite.get("results") or {}).get(sp["arm_id"]) or [] if _int(r.get("attempt")) == 1), None) or {}
        old[sp["arm_id"]] = {"tag": sp["tag"], "class": r1.get("class"), "receipt_sha256": r1.get("receipt_sha256")}
    hist["old_run"] = old
    return hist


def _tech_summary(per_arm: dict[str, Any], extra_reasons: list[str], history: dict[str, Any] | None = None) -> dict[str, Any]:
    reasons: set[str] = set()
    arms: dict[str, Any] = {}
    for aid, fin in per_arm.items():
        cls = fin.get("class")
        if cls == CLASS_TECH_TOOL:
            reasons.add("TECH_TOOL")
        elif cls == CLASS_TECH_RESOURCE:
            reasons.add("TECH_RESOURCE")
        elif cls == CLASS_TECH_ARM:
            reasons.add("TECH_ARM")
        arms[aid] = {
            "tag": fin.get("tag"),
            "class": cls,
            "reasons": [_norm_reason(r) for r in (fin.get("tech_reasons") or [])][:20],
            "receipt_sha256": fin.get("receipt_sha256"),
            "attempts": fin.get("n_attempts"),
            "next_action": fin.get("next_action"),
        }
    if extra_reasons:
        reasons.add("TECH_TOOL")
    out = {
        **LABELS,
        "schema": SUMMARY_SCHEMA,
        "registration": REGISTRATION,
        "study_scope": STUDY_SCOPE,
        "verdict": VERDICT_TECH,
        "reasons": sorted(reasons),
        "suite_reasons": list(extra_reasons),
        "arms": arms,
        "note": "TECH: 판정 · 부류 · 사유 코드 · 팔 ID · 영수증 sha256 만 (비교 수치 없음 · SELF-240)",
    }
    if history is not None:
        out["environment_change"] = history   # v2.4: history only (classes · codes · sha256), never read by the verdict
    return out


def _norm_reason(r: str) -> str:
    return re.sub(r"[-+]?\d+\.\d+(e[-+]?\d+)?", "#", str(r))


def _shown_name(name: Any) -> str:
    """v2.9.1 (CA29-08): a folder's name in a message, so that it can be found again; characters a line may not hold = '?'."""
    return re.sub(r"[^A-Za-z0-9._-]", "?", str(name))[:60]


def evaluate_r3(arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any]:
    specs = arm_specs()
    inp = arms_input if isinstance(arms_input, dict) else {}
    suite = resolve_suite(inp, accounting=accounting)
    per_arm: dict[str, dict[str, Any]] = suite["per_arm"]
    finals: dict[str, dict[str, Any]] = suite["finals"]
    extra: list[str] = list(suite["extra"])
    # replay (record only unless both keys are complete and equal)
    replay: dict[str, Any] = {}
    for tag in ("R7", "R8"):
        aid = spec_by_tag()[tag]["arm_id"]
        rec = (finals.get(aid) or {}).get("receipt")
        if isinstance(rec, dict) and per_arm[aid]["class"] in (CLASS_OK, CLASS_FAIL):
            try:
                rp = replay_compare(tag, rec)
            except Exception as exc:  # noqa: BLE001 - replay is a record; an error here is a tool error
                rp = {"mode": "ERROR", "tech_class": CLASS_TECH_TOOL, "reason": type(exc).__name__}
            replay[tag] = rp
            if rp.get("tech_class") == CLASS_TECH_TOOL:
                per_arm[aid]["class"] = CLASS_TECH_TOOL
                per_arm[aid]["tech_reasons"] = [*(per_arm[aid].get("tech_reasons") or []), "REPLAY_MISMATCH_KEYS_EQUAL"]
    if extra or any(is_tech(f.get("class")) for f in per_arm.values()):
        return s3b._sanitize_json(_tech_summary(per_arm, extra, _env_change_history(suite)))

    # values for C (final attempts, all OK or FAIL here).  v2 (R3T-P113): an arm whose values were emptied by its own
    # confirmed cause (early exit, deterministic FAIL) carries 'not computable · cause' cells; gates are True / False /
    # None (not computable) and the reasons list only the gates that are false.
    by_tag = {sp["tag"]: sp for sp in specs}
    vals: dict[str, dict[str, Any]] = {}
    l_c: dict[str, Any] = {}
    not_computable: dict[str, str] = {}
    arm_l: dict[str, bool] = {}
    neg_vals: dict[str, Any] = {}
    nz_vals: dict[str, Any] = {}
    per_arm_report: dict[str, Any] = {}
    reasons: list[str] = []
    for tag, sp in by_tag.items():
        fin = per_arm[sp["arm_id"]]
        rec = (finals.get(sp["arm_id"]) or {}).get("receipt") or {}
        core = rec.get("core_result_raw") if isinstance(rec.get("core_result_raw"), dict) else {}
        ls = core.get("ledger_summary") if isinstance(core.get("ledger_summary"), dict) else {}
        cls = fin.get("class")
        gates = fin.get("gates") or {}
        cause = None
        if cls == CLASS_FAIL:
            if rec.get("status") in EARLY_EXIT_STATUSES:
                cause = f"EARLY_EXIT:{rec.get('status')}"
            elif fin.get("deterministic_fail"):
                cause = f"DETERMINISTIC_FAIL:{fin.get('fail_gate')}"
        if cause is not None:
            not_computable[tag] = cause
            vals[tag] = {q: NotComputable(cause) for q in LOADS}
            l_c[tag] = None
        else:
            vals[tag] = {q: core.get(q) for q in LOADS}
            l_c[tag] = bool(_fin(ls.get("sum_pos_subproj")) == 0.0)
        a_l, a_neg, a_nz = True, None, None
        if cls == CLASS_FAIL:
            g = fin.get("fail_gate")
            if fin.get("deterministic_fail"):
                if g == "NEG":
                    a_neg = False
                elif g == "C":
                    a_nz = False
                else:
                    a_l = False
            for fr in fin.get("fail_reasons") or []:
                if fr.startswith("NONZERO_PINCH"):
                    a_nz = False
                elif fr.startswith("NEG_"):
                    a_neg = False
                elif not fr.startswith("DETERMINISTIC"):
                    a_l = False
        if gates.get("L") is False:
            a_l = False
        arm_l[tag] = a_l
        if tag in NEG_TAGS:
            if a_neg is None:
                a_neg = None if cause is not None else (gates.get("NEG") if isinstance(gates.get("NEG"), bool) else None)
            neg_vals[tag] = a_neg
        if a_nz is None:
            a_nz = None if cause is not None else (gates.get("C_nonzero") if isinstance(gates.get("C_nonzero"), bool) else None)
        nz_vals[tag] = a_nz
        obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else {}
        if cause is not None and not core:
            per_arm_report[tag] = {"not_computable": cause}
        else:
            per_arm_report[tag] = {
                "pinched_disk_ids_dwell_end": core.get("pinched_disk_ids_dwell_end"),
                "ke_over_e_tot_dwell_last_step_start": obs.get("ke_over_e_tot_dwell_last_step_start"),
                "ke_over_e_tot_release_start": core.get("ke_over_e_tot_release_start"),
                "dwell_series": obs.get("dwell_series"),
                "blade_positive_work_by_phase": obs.get("per_phase"),
                "la": judge_la(rec) if rec else None,
                "not_computable": cause,
            }

    def tri(xs: Any) -> bool | None:
        xs = list(xs)
        return False if any(x is False for x in xs) else (None if any(x is None for x in xs) else True)

    l_ok = all(arm_l.values())
    neg_ok = tri(neg_vals.values())
    nonzero_ok = tri(nz_vals.values())
    c_eval = c_rules_eval(vals, RULES_REGISTERED)
    c_ok = tri([nonzero_ok, c_eval["pass"]])
    gates_out = {"G3B0-R3-L": l_ok, "G3B0-R3-NEG": neg_ok, "G3B0-R3-C": c_ok}
    verdict = VERDICT_PASS if all(v is True for v in gates_out.values()) else VERDICT_HOLD
    if l_ok is False:
        reasons.append("GATE_FAIL_L")
    if neg_ok is False:
        reasons.append("GATE_FAIL_NEG")
    if c_ok is False:
        reasons.append("GATE_FAIL_C")
    l_c_all = None if any(v is None for v in l_c.values()) else all(l_c.values())
    ctx = {"values": vals, "l_ok": l_ok, "neg_ok": neg_ok, "nonzero_ok": nonzero_ok,
           "l_c_ok": {"all": l_c_all, "per_arm": l_c}, "per_arm_report": per_arm_report}
    out: dict[str, Any] = {
        **LABELS,
        "schema": SUMMARY_SCHEMA,
        "registration": REGISTRATION,
        "study_scope": STUDY_SCOPE,
        "verdict": verdict,
        "reasons": reasons,
        "gates": gates_out,
        "arms": {aid: {"tag": f.get("tag"), "class": f.get("class"), "fail_reasons": f.get("fail_reasons"),
                       "fail_gate": f.get("fail_gate"), "deterministic_fail": f.get("deterministic_fail"),
                       "receipt_sha256": f.get("receipt_sha256"), "first_attempt_receipt_sha256": f.get("first_attempt_receipt_sha256"),
                       "attempts": f.get("n_attempts"), "env_change": bool(f.get("env_change")),
                       **({"record_note": f["record_note"]} if f.get("record_note") else {})}
                 for aid, f in per_arm.items()},
        "details": {
            "L": {tag: {"class": per_arm[by_tag[tag]["arm_id"]].get("class"), "gate_L": arm_l[tag]} for tag in by_tag},
            "NEG": {tag: neg_vals.get(tag) for tag in NEG_TAGS},
            "C": {"nonzero_ok": nonzero_ok, "time_pairs": c_eval["time_pairs"],
                  "ladders": {"P_bar_W": c_eval["ladders"]["P_bar_W:R2-R3-R9"], "P_dwell": c_eval["ladders"]["P_dwell:R1-R2-R3"]}},
            "not_computable": not_computable,
        },
        "replay": replay,
    }
    if suite["plan"] is not None:
        out["environment_change"] = _env_change_history(suite)   # v2.4: after the verdict, never read by it
    try:
        out["hypothetical_table"] = hypothetical_table(ctx)
    except Exception as exc:  # noqa: BLE001 - report only: never changes the verdict
        out["hypothetical_table"] = []
        out["hypothetical_table_error"] = type(exc).__name__
    try:
        out["report_only"] = report_only_cells(ctx)
    except Exception as exc:  # noqa: BLE001
        out["report_only"] = {}
        out["report_only_error"] = type(exc).__name__
    return s3b._sanitize_json(out)


def load_accounting(out_dir: Path, file: Path | None = None) -> dict[str, str]:
    """Job accounting lines '<job id> <STATE>'.  v2 (R3T-P109): two different states for one job = 'CONFLICT'
    (unresolved: never a resource state, so never a rerun permission).  v2.8 (CA27-01): file = the answers one submission
    was allowed on (kept by the runner beside its marker) instead of the folder's current ones."""
    p = Path(file) if file is not None else Path(out_dir) / ACCOUNTING_NAME
    acc: dict[str, str] = {}
    if p.is_file():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = ln.split()
            if len(parts) == 2 and parts[0].isdigit() and re.fullmatch(r"[A-Z_]+", parts[1]):
                prev = acc.get(parts[0])
                acc[parts[0]] = parts[1] if prev in (None, parts[1]) else "CONFLICT"
    return acc


def load_out(out_dir: Path) -> dict[str, Any]:
    """Every attempt on disk.  v2.7: records are parsed from the bytes that were compared with their hash note
    (binding); a changed record keeps its content here for the history rules, but its class is record damage."""
    res: dict[str, Any] = {}
    d = Path(out_dir)
    if not d.is_dir():
        return res
    for arm_dir in sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith(".")):
        atts = []
        for n in attempt_numbers(arm_dir):
            files = read_attempt_files(arm_dir, n)
            ent: dict[str, Any] = {"attempt": n, "receipt": None, "run_record": None, "receipt_sha256": None,
                                   "binding": record_binding(files), "job_states": {}}
            raw = files[RECEIPT_NAME]
            if raw is not None:
                ent["receipt_sha256"] = hashlib.sha256(raw).hexdigest()
                try:
                    ent["receipt"] = _loads_json_strict(raw)
                except Exception:  # noqa: BLE001 - unreadable receipt = TECH-tool in the classifier
                    ent["receipt"] = "UNREADABLE"
            raw = files[RUN_RECORD_NAME]
            if raw is not None:
                try:
                    ent["run_record"] = _loads_json_strict(raw)
                except Exception:  # noqa: BLE001
                    ent["run_record"] = None
            # what the --run guard of a later attempt read about the jobs of the earlier ones (its run record, as written)
            # (v2.9, R3V8A-P201: a damaged record says nothing about them)
            states = ent["run_record"].get("earlier_job_states") if isinstance(ent["run_record"], dict) else None
            if not ent["binding"]["faults"] and _job_states_ok(states):
                for earlier in atts:
                    earlier["job_states"].update(states)
            atts.append(ent)
        res[arm_dir.name] = atts
    return res


def make_summary(out_dir: Path, *, wall_s: float) -> dict[str, Any]:
    """Atomic overwrite: the old summary is removed first, so a failing evaluation never leaves a stale PASS."""
    out_dir = Path(out_dir)
    p = out_dir / SUMMARY_NAME
    if p.exists():
        p.unlink()
    ev = evaluate_r3(load_out(out_dir), accounting=load_accounting(out_dir))
    summ = s3b._sanitize_json({**ev, "wall_s": int(round(float(wall_s))), "env": env_record(), "code_sha256": code_sha256_record()})
    _atomic_write_json(p, summ)
    return summ


def rewrite_summary(out_dir: Path) -> str | None:
    """v2.8 (CA27-07): the summary again from the stored records: nothing is run (wall_s 0), no record is touched.  A
    summary that is there keeps its bytes under another name, which is returned."""
    p = Path(out_dir) / SUMMARY_NAME
    kept = None
    if p.is_file():
        n = 1
        while p.with_name(f"{SUMMARY_NAME}.old_{n}").exists():
            n += 1
        kept = f"{SUMMARY_NAME}.old_{n}"
        os.replace(p, p.with_name(kept))
    make_summary(out_dir, wall_s=0)
    return kept


def _summary_of_another_tool(p: Path) -> bool:
    """A summary whose code hashes have their written form and are not this tool's: another version wrote it."""
    try:
        s = _load_json_strict(p)
    except Exception:  # noqa: BLE001 - unreadable: not known to be another version's
        return False
    return (isinstance(s, dict) and "code_sha256" in s and "summary_run_field:code_sha256" not in summary_run_field_problems(s)
            and _jdump(s["code_sha256"]) != _jdump(code_sha256_record()))


SUMMARY_RUN_FIELDS = ("wall_s", "env", "code_sha256")
# v2.4 (R3V23-P201): the run fields a summary carries beyond the evaluation have make_summary's written form only
ENV_RECORD_FIELDS = ("python_version", "python_implementation", "numpy_version", "machine", "system", "os_cpu_count",
                     "thread_env", "blas_lapack", "blas_core", "blas_core_status", "cpu_model")


def summary_run_field_problems(summary: dict[str, Any]) -> list[str]:
    """v2.4 (R3V23-P201, reopened R3T-P110): wall_s = a non-negative int; env = env_record()'s fields with their
    types (strings · an int CPU count or null · the thread variables as strings or null · the BLAS / LAPACK name and
    version parts as strings or null); code_sha256 = {files: sha256 or null per runtime file, frozen_pins_ok: bool}.
    Anything else under them (a gates table, another key, another type) is not the written form.  (v2.7: verify_summary
    itself asks that the three are there.)"""
    errs: list[str] = []
    if "wall_s" in summary:
        w = summary["wall_s"]
        if not (type(w) is int and w >= 0):
            errs.append("summary_run_field:wall_s")
    if "env" in summary:
        e = summary["env"]
        if not (isinstance(e, dict) and set(e) == set(ENV_RECORD_FIELDS)):
            errs.append("summary_run_field:env")
        else:
            for f in ("python_version", "python_implementation", "numpy_version", "machine", "system", "blas_core_status"):
                if not isinstance(e[f], str):
                    errs.append(f"summary_run_field:env.{f}")
            for f in ("blas_core", "cpu_model"):
                if not (e[f] is None or isinstance(e[f], str)):
                    errs.append(f"summary_run_field:env.{f}")
            n = e["os_cpu_count"]
            if not (n is None or (type(n) is int and n >= 1)):
                errs.append("summary_run_field:env.os_cpu_count")
            te = e["thread_env"]
            if not (isinstance(te, dict) and set(te) == set(cm.THREAD_ENV_KEYS)
                    and all(v is None or isinstance(v, str) for v in te.values())):
                errs.append("summary_run_field:env.thread_env")
            bl = e["blas_lapack"]
            if bl is not None and not (isinstance(bl, dict) and set(bl) <= {"blas", "lapack"} and all(
                    isinstance(ent, dict) and set(ent) == {"name", "version_parts"} and isinstance(ent["name"], str)
                    and isinstance(ent["version_parts"], list) and all(isinstance(x, str) for x in ent["version_parts"])
                    for ent in bl.values())):
                errs.append("summary_run_field:env.blas_lapack")
    if "code_sha256" in summary:
        c = summary["code_sha256"]
        if not (isinstance(c, dict) and set(c) == {"files", "frozen_pins_ok"} and isinstance(c["files"], dict)
                and set(c["files"]) == set(runtime_files())
                and all(v is None or (isinstance(v, str) and _is_hex64(v)) for v in c["files"].values())
                and isinstance(c["frozen_pins_ok"], bool)):
            errs.append("summary_run_field:code_sha256")
    return errs


def verify_summary(summary: Any, arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any]:
    """Stored summary == re-evaluation, field by field, and NO other field (R3T-P110: a TECH summary with gates,
    details, a hypothetical table or comparison values added is not verified).  v2.4 (R3V23-P201): the three run
    fields keep make_summary's written form (nothing can hide under them).  v2.7 (R3V6C-P202): compared as JSON text
    (false is not 0, 1 is not 1.0), the run fields are there, and code_sha256 is the verifying tool's own record: a
    re-evaluation says something about a summary only when the same tool wrote it (an attempt's own tool hash is in its
    receipt and is not compared here)."""
    if not isinstance(summary, dict):
        return {"pass": False, "errors": ["summary_not_a_dict"]}
    ev = evaluate_r3(arms_input, accounting=accounting)
    errs = [f"summary_field:{k}" for k, v in ev.items() if _jdump(s3b._sanitize_json(summary.get(k))) != _jdump(v)]
    errs.extend(f"summary_extra_field:{k}" for k in sorted(set(summary) - set(ev) - set(SUMMARY_RUN_FIELDS)))
    errs.extend(f"summary_run_field_missing:{k}" for k in SUMMARY_RUN_FIELDS if k not in summary)
    errs.extend(summary_run_field_problems(summary))
    if "code_sha256" in summary and _jdump(summary["code_sha256"]) != _jdump(code_sha256_record()):
        errs.append("summary_code_sha256:not_the_verifying_tool")
    return {"pass": not errs, "errors": errs}


# ---------------------------------------------------------------------------
# 11. Geometry (s404 strict reproduction, section 4-0) and pre-launch probe (section 4-3)
# ---------------------------------------------------------------------------

def geom_report_s404() -> dict[str, Any]:
    return c0d.geom_report(seeds=(404,), cells=(18, 24, 36, 48))


def strict_equal(got: Any, want: Any, path: str = "") -> tuple[bool, list[str]]:
    """Strict comparison: floats |a - b| <= 1e-12 * max(|a|, |b|) (zero = exact), ints / bools / strings / lists exact."""
    mm: list[str] = []

    def walk(g: Any, w: Any, p: str) -> None:
        if isinstance(w, dict):
            if not isinstance(g, dict) or set(g) != set(w):
                mm.append(p + ":keys")
                return
            for k in w:
                walk(g[k], w[k], f"{p}.{k}" if p else str(k))
            return
        if isinstance(w, list):
            if not isinstance(g, list) or len(g) != len(w):
                mm.append(p + ":len")
                return
            for i, (a, b) in enumerate(zip(g, w)):
                walk(a, b, f"{p}[{i}]")
            return
        if isinstance(w, bool) or w is None or isinstance(w, str):
            if type(g) is not type(w) or g != w:
                mm.append(p)
            return
        if isinstance(w, int):
            if type(g) is not int or g != w:
                mm.append(p)
            return
        if isinstance(w, float):
            if type(g) is not float or not (math.isfinite(g) and math.isfinite(w)):
                mm.append(p)
                return
            if not (g == w or abs(g - w) <= 1e-12 * max(abs(g), abs(w))):
                mm.append(p)
            return
        if g != w:
            mm.append(p)

    walk(got, want, path)
    return (not mm), mm


def geom_check(record_path: Path | None = None) -> dict[str, Any]:
    p = Path(record_path) if record_path is not None else REPO / GEOM_S404_REL
    errs: list[str] = []
    try:
        rec = _load_json_strict(p)
        if _sha256_file(p) != FROZEN_PINS[GEOM_S404_REL]:
            errs.append("RECORD_SHA256")
    except Exception as exc:  # noqa: BLE001
        return {"pass": False, "rule_pass_count": 0, "mismatches": [f"RECORD_UNREADABLE:{type(exc).__name__}"]}
    rep = geom_report_s404()
    ok, mm = strict_equal(rep, rec)
    ents = rep.get("entries") if isinstance(rep.get("entries"), list) else []
    n_rule = sum(1 for e in ents if isinstance(e, dict) and e.get("registered_grid_rule_pass") is True)
    return {"pass": bool(ok and n_rule == 4 and not errs), "rule_pass_count": n_rule, "mismatches": [*errs, *mm][:20],
            "rule": "registered grid rule 4/4 + record equality (floats strict relative 1e-12 · zero exact · ints / strings / lists exact)"}


def _peak_rss_gb() -> float | None:
    if _resource is None:
        return None
    kb = float(_resource.getrusage(_resource.RUSAGE_SELF).ru_maxrss)
    return kb / (1024.0 * 1024.0) if kb > 0.0 else None


def run_probe(cells: int, steps: int) -> dict[str, Any]:
    """One contact-active probe: s202, nu = 1/2 dt, blade starting at the cluster top, r3 observer included."""
    c = int(cells)
    dt = 0.5 * cm.dt_cfl(c)
    gm = r2.build_stage3b_r2_cluster_geometry(seed=PROBE_SEED, cells=c)
    eng = cm.load_engine(REPO)
    rec = run_smoke(eng, cells=c, seed=PROBE_SEED, phases=[("PINCH", int(steps), dt, 0.0, -cm.V_B)],
                    y_blade0=float(gm["y_top0"]), y_b_end_snap=None, limit_s=7200.0)
    cc = crosscheck(rec)
    env = env_record()
    return s3b._sanitize_json({
        "cells": c,
        "status": rec.get("status"),
        "steps_done": rec.get("steps_done"),
        "elapsed_s": rec.get("elapsed_s"),
        "ms_per_step": rec.get("ms_per_step"),
        "I_pinch": (rec.get("core_result_raw") or {}).get("I_pinch") if isinstance(rec.get("core_result_raw"), dict) else None,
        "peak_rss_gb": _peak_rss_gb(),
        "observer_consistent": bool(cc and all(v is True for v in cc.values()) and not rec.get("nonfinite_records")
                                    and rec.get("exception") is None),
        "machine": {"cpu_model": env.get("cpu_model"), "os_cpu_count": env.get("os_cpu_count")},
        "smoke_note": SMOKE_NOTE,
    })


def _probe_check(p: Any, cells: int, steps: int, errs: list[str], tag: str) -> tuple[float, float, float] | None:
    a = c0d._probe_ok(p, cells, steps, errs, tag)
    if not isinstance(p, dict):
        return None
    if p.get("observer_consistent") is not True:
        errs.append(f"{tag}:observer_not_consistent")
    mach = p.get("machine")
    if not (isinstance(mach, dict) and isinstance(mach.get("cpu_model"), str) and mach.get("cpu_model")
            and _int(mach.get("os_cpu_count")) is not None):
        errs.append(f"{tag}:machine_key_missing")
    return a


def prelaunch_rule(probe36: Any, probe48: Any, *, workers: int, slurm_mem_gb: float, steps: int) -> dict[str, Any]:
    errs: list[str] = []
    st = int(steps)
    a36 = _probe_check(probe36, 36, st, errs, "probe36")
    a48 = _probe_check(probe48, 48, st, errs, "probe48")
    res: dict[str, Any] = {
        "label": cm.LABEL,
        "physics_result": False,
        "schema": PROBE_SCHEMA,
        "registration": REGISTRATION,
        "rule": PRELAUNCH_RULE,
        "steps": st,
        "probe_seed": PROBE_SEED,
        "workers": int(workers),
        "slurm_mem_gb": float(slurm_mem_gb),
        "probe36": probe36,
        "probe48": probe48,
        "c0_arm_ms_per_step": dict(C0_ARM_MS),
        "c0_probe_ms_per_step": {str(k): v for k, v in C0_PROBE_MS.items()},
        "safety": PRELAUNCH_SAFETY,
        "arm_self_stop_h": ARM_SELF_STOP_H,
        "mem_fraction": MEM_FRACTION,
    }
    if int(workers) < 1 or not math.isfinite(float(slurm_mem_gb)) or float(slurm_mem_gb) <= 0.0:
        errs.append("bad_workers_or_mem")
    if errs or a36 is None or a48 is None:
        res.update({"decision": "FAIL", "reason": "PROBE_OR_INPUT_INVALID", "errors": errs})
        return s3b._sanitize_json(res)
    pred: dict[str, float] = {}
    for sp in arm_specs():
        pc = 48 if sp["tag"] == "R9" else 36
        new_hi = (a48 if pc == 48 else a36)[1]
        base = max(C0_ARM_MS[t] for t in PROBE_ARM_MAP[sp["tag"]])
        pred[sp["arm_id"]] = base * (new_hi / C0_PROBE_MS[pc]) * float(sp["planned_steps"]) / 3.6e6
    time_ok = all(h * PRELAUNCH_SAFETY <= ARM_SELF_STOP_H for h in pred.values())
    rss_total = a48[2] + (int(workers) - 1) * a36[2]
    mem_ok = bool(rss_total <= MEM_FRACTION * float(slurm_mem_gb))
    reasons = []
    if not time_ok:
        worst = max(pred, key=lambda k: pred[k])
        reasons.append(f"TIME: {worst} predicted x {PRELAUNCH_SAFETY} > {ARM_SELF_STOP_H} h")
    if not mem_ok:
        reasons.append(f"MEMORY: rss48 + (workers - 1) x rss36 > {MEM_FRACTION} x job memory")
    res.update({"pred_hours": pred, "time_ok": bool(time_ok), "rss_total_pred_gb": rss_total, "mem_ok": mem_ok,
                "decision": "LAUNCH_OK" if (time_ok and mem_ok) else "LAUNCH_BLOCKED", "reason": "; ".join(reasons), "errors": []})
    return s3b._sanitize_json(res)


def run_dry_bench(steps: int, *, workers: int, slurm_mem_gb: float) -> dict[str, Any]:
    probes: dict[int, Any] = {}
    env = dict(os.environ)
    for k in cm.THREAD_ENV_KEYS:
        env[k] = "1"
    for c in (36, 48):
        try:
            p = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve()), "--probe", str(c), "--probe-steps", str(int(steps))],
                               capture_output=True, text=True, timeout=6 * 3600, env=env)
            probes[c] = json.loads(p.stdout) if p.returncode == 0 else {"cells": c, "status": f"PROBE_RC_{p.returncode}"}
        except Exception as exc:  # noqa: BLE001
            probes[c] = {"cells": c, "status": f"PROBE_ERROR:{type(exc).__name__}"}
    return prelaunch_rule(probes[36], probes[48], workers=workers, slurm_mem_gb=slurm_mem_gb, steps=steps)


def read_probe(path: Path, *, workers: Any = None, slurm_mem_gb: Any = None, steps: Any = None,
               for_launch: bool = False) -> str:
    """The decision only if the stored probes reproduce it under the fixed rule; else FAIL.

    v2 (R3T-P108 · agy P2-01): the record must be this registration's s202 probe; values passed here must equal the
    stored ones (the probe marker binds to the run folder's own settings); for_launch = the registered launch: 200
    probe steps, nine workers, and the rule re-applied with the launch's job memory (the answer is that decision)."""
    try:
        d = _load_json_strict(Path(path))
    except Exception:  # noqa: BLE001
        return "FAIL"
    if not isinstance(d, dict) or d.get("schema") != PROBE_SCHEMA or d.get("registration") != REGISTRATION:
        return "FAIL"
    if type(d.get("probe_seed")) is not int or d.get("probe_seed") != PROBE_SEED:
        return "FAIL"
    st_w, st_s, st_m = d.get("workers"), d.get("steps"), d.get("slurm_mem_gb")
    if type(st_w) is not int or type(st_s) is not int or not _is_num(st_m) or st_w < 1 or st_s < 1:
        return "FAIL"
    try:
        again = prelaunch_rule(d.get("probe36"), d.get("probe48"), workers=st_w, slurm_mem_gb=float(st_m), steps=st_s)
    except Exception:  # noqa: BLE001
        return "FAIL"
    dec = again.get("decision")
    if dec != d.get("decision") or dec not in ("LAUNCH_OK", "LAUNCH_BLOCKED"):
        return "FAIL"
    try:
        if workers is not None and int(workers) != st_w:
            return "FAIL"
        if steps is not None and int(steps) != st_s:
            return "FAIL"
        if for_launch:
            if st_s != PROBE_STEPS_REG or st_w != R3_WORKERS:
                return "FAIL"
            mem = float(slurm_mem_gb) if slurm_mem_gb is not None else float(st_m)
            now = prelaunch_rule(d.get("probe36"), d.get("probe48"), workers=R3_WORKERS, slurm_mem_gb=mem, steps=st_s)
            dec = now.get("decision")
            return str(dec) if dec in ("LAUNCH_OK", "LAUNCH_BLOCKED") else "FAIL"
        if slurm_mem_gb is not None and float(slurm_mem_gb) != float(st_m):
            return "FAIL"
    except (TypeError, ValueError):
        return "FAIL"
    return str(dec)


# ---------------------------------------------------------------------------
# 12. Bundle (verified complete or partial): neutral tar metadata, fixed gzip header time (SELF-239)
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


def write_neutral_tgz(dest: Path, base: Path, members: list[str]) -> None:
    """Deterministic .tgz: sorted members, uid / gid 0, empty owners, fixed mtime, gzip header time fixed."""
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as tf:
        dirs = sorted({"/".join(m.split("/")[:i]) for m in members for i in range(1, m.count("/") + 1)})
        for d in dirs:
            tf.add(str(base / d), arcname=d, recursive=False, filter=_tar_filter)
        for m in sorted(members):
            tf.add(str(base / m), arcname=m, recursive=False, filter=_tar_filter)
    raw = buf.getvalue()
    dest = Path(dest)
    tmp = dest.with_name(f".{dest.name}.{os.getpid()}.tmp")
    with open(tmp, "wb") as fh:
        with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=NEUTRAL_MTIME, compresslevel=9) as gz:
            gz.write(raw)
    os.replace(tmp, dest)


def make_bundle(*, out_dir: Path, run_dir: Path, dest: Path, partial: bool, extra_paths: list[str],
                deny_tokens: list[str]) -> tuple[int, str]:
    """v2.7: every attempt goes in with its hash note, as the bytes that were compared with it.  Formal: a set with any
    damaged record is refused.  Partial (recovery): carried as it is, the faults counted in the answer line and in
    env_host.json.  Both: the staged copy gives the same bindings and the archive holds the staged bytes.
    v2.8 (CA27-07): formal, the records complete and undamaged, the summary missing or another tool version's = it is
    written again from the records first (rewrite_summary); any other disagreement is refused.
    v2.9 (R3V8C-P102): a restored folder has the same attempts as this one, so that it answers every question alike: an
    attempt folder without any record goes in with a note (NO_RECORD_NAME), a folder that is no registered arm is
    refused (the archive has no place for it), and the staged copy is counted before it is packed."""
    out_dir = Path(out_dir)
    run_dir = Path(run_dir)
    inp = load_out(out_dir)
    specs = arm_specs()
    summary_p = out_dir / SUMMARY_NAME
    files: list[tuple[str, bytes]] = []
    bindings: dict[tuple[str, int], dict[str, Any]] = {}
    present = 0
    others = sorted(set(inp) - {sp["arm_id"] for sp in specs})
    if others:
        return 2, ("STOP this folder also holds what is no arm of the registration (" + ", ".join(_shown_name(x) for x in others[:4])
                   + "); the archive would not show it - move it out of the folder first")
    for sp in specs:
        arm_dir = out_dir / sp["arm_id"]
        found = False
        for n in attempt_numbers(arm_dir) if arm_dir.is_dir() else []:
            got = read_attempt_files(arm_dir, n)
            bindings[(sp["arm_id"], n)] = record_binding(got)
            for name, rel in ((RECEIPT_NAME, f"attempt_{n}/{RECEIPT_NAME}"), (RUN_RECORD_NAME, f"attempt_{n}/{RUN_RECORD_NAME}"),
                              (RECORD_HASHES_SUFFIX, f"attempt_{n}{RECORD_HASHES_SUFFIX}")):
                if got[name] is not None:
                    files.append((f"{sp['arm_id']}/{rel}", got[name] or b""))
                    found = found or name == RECEIPT_NAME
            if all(v is None for v in got.values()):
                files.append((f"{sp['arm_id']}/attempt_{n}/{NO_RECORD_NAME}", NO_RECORD_TEXT))
        present += int(found)
    damaged = [f"{aid}:attempt_{n}:{c}" for (aid, n), b in bindings.items() for c in b["faults"]]
    again = way_out = ""
    if not partial:
        errs: list[str] = [f"record_damage:{x}" for x in damaged]
        for sp in specs:
            atts = inp.get(sp["arm_id"]) or []
            # v2 (R3T-P204): the final attempt has its receipt and run record; earlier attempts their run record
            # (a TECH stop without a receipt, e.g. an OOM kill, is confirmed by the run record and the accounting)
            if not atts or not isinstance(atts[-1].get("receipt"), dict) \
                    or not all(isinstance(a.get("run_record"), dict) for a in atts):
                errs.append(f"incomplete:{sp['arm_id']}")
        if not errs:
            way_out = "; the records are complete: the runner's summary command (--rewrite-summary) writes the summary again from them"
            if not summary_p.is_file() or _summary_of_another_tool(summary_p):
                try:
                    rewrite_summary(out_dir)
                    again = " summary_written_again=yes"
                except Exception as exc:  # noqa: BLE001
                    errs.append(f"summary_not_written_again:{type(exc).__name__}")
        if not summary_p.is_file():
            errs.append("summary_missing")
        else:
            try:
                vs = verify_summary(_load_json_strict(summary_p), inp, accounting=load_accounting(out_dir))
                errs.extend(vs["errors"][:6])
            except Exception as exc:  # noqa: BLE001
                errs.append(f"summary_unreadable:{type(exc).__name__}")
        if errs:
            return 2, "STOP bundle content validation failed (" + "; ".join(errs[:6]) + ") - use bundle-partial for recovery" + way_out
    for extra_name, src in ((SUMMARY_NAME, summary_p), (ACCOUNTING_NAME, out_dir / ACCOUNTING_NAME),
                            (ACCOUNTING_HISTORY_NAME, out_dir / ACCOUNTING_HISTORY_NAME), (PROBE_NAME, run_dir / PROBE_NAME)):
        if src.is_file():
            files.append((extra_name, src.read_bytes()))
    stage = Path(tempfile.mkdtemp(prefix=".s3r3_bundle_stage_", dir=str(run_dir)))
    try:
        rels: list[str] = []
        for rel, data in files:
            tgt = stage / rel
            tgt.parent.mkdir(parents=True, exist_ok=True)
            tgt.write_bytes(data)
            rels.append(rel)
        env = env_record()
        env_host = {
            "label": cm.LABEL,
            "physics_result": False,
            "bundle_class": "partial_or_unverified" if partial else "verified_complete",
            "arms_found": present,
            "arms_expected": len(specs),
            "record_hashes": {"attempts": len(bindings), "closed": sum(b["closed"] for b in bindings.values()), "faults": len(damaged)},
            "python_version": env["python_version"],
            "numpy_version": env["numpy_version"],
            "machine": env["machine"],
            "os_cpu_count": env["os_cpu_count"],
            "mem_total_gb": _mem_total_gb(),
        }
        (stage / "env_host.json").write_text(json.dumps(env_host, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        rels.append("env_host.json")
        ident = runtime_identity(extra_paths=[str(run_dir), str(out_dir), str(REPO), *extra_paths])
        hy = hygiene_scan_dir(stage, identity=ident, deny_tokens=deny_tokens)
        if not hy["pass"]:
            cats = ",".join(f"{k}={v}" for k, v in sorted(hy["hits"].items()))
            return 2, f"STOP HYGIENE scan found identity or address text ({cats}) in {len(hy['files_with_hits'])} file(s)"
        if any(record_binding(read_attempt_files(stage / aid, n)) != b for (aid, n), b in bindings.items()):
            return 2, "STOP bundle restore check failed (a staged record no longer matches its write-time hash)"
        if {(p.name, n) for p in stage.iterdir() if p.is_dir() for n in attempt_numbers(p)} != set(bindings):
            return 2, "STOP bundle restore check failed (the archive would not hold the attempts this folder has)"
        if not partial:
            # v2 (R3T-P110): the staged copy (what the archive restores) re-evaluates to the stored summary, field by
            # field and with no extra field - else the archive would restore to another verdict or exposure
            back = verify_summary(_load_json_strict(stage / SUMMARY_NAME), load_out(stage), accounting=load_accounting(stage))
            if not back["pass"]:
                return 2, "STOP bundle restore check failed (" + "; ".join(back["errors"][:6]) + ") - use bundle-partial for recovery"
        sums = "".join(f"{hashlib.sha256((stage / f).read_bytes()).hexdigest()}  {f}\n" for f in sorted(rels))
        (stage / "SHA256SUMS.txt").write_text(sums, encoding="utf-8")
        all_files = sorted([*rels, "SHA256SUMS.txt"])
        write_neutral_tgz(dest, stage, all_files)
        with tarfile.open(dest, "r:gz") as tf:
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
        if sorted(regs) != all_files or regs["SHA256SUMS.txt"].decode("utf-8") != sums or any(
                hashlib.sha256(regs[f]).hexdigest() != h for h, f in (ln.split("  ", 1) for ln in sums.splitlines())):
            raise RuntimeError("archive verification failed")
        digest = _sha256_file(dest)
        tag = "BUNDLED_PARTIAL" if partial else "BUNDLED"
        cls = "partial_or_unverified" if partial else "verified_complete"
        return 0, f"{tag} file={Path(dest).name} class={cls} arms={present}/{len(specs)} record_faults={len(damaged)}{again} sha256={digest}"
    except Exception as exc:  # noqa: BLE001
        return 2, f"STOP bundle failed ({type(exc).__name__})"
    finally:
        shutil.rmtree(stage, ignore_errors=True)
        for p in Path(dest).parent.glob(f".{Path(dest).name}.*.tmp"):
            p.unlink()


# ---------------------------------------------------------------------------
# 13. Workers and CLI
# ---------------------------------------------------------------------------

def _raise_term(_signum: int, _frame: Any) -> None:
    raise TerminationSignal("SIGTERM")


def _on_sigterm(action: Any) -> None:
    with contextlib.suppress(ValueError):   # not in the main thread
        signal.signal(signal.SIGTERM, action)


def marker_number(mark: Path) -> str | None:
    """v2.9.1 (CA29-03): the job number the marker of a submission holds; None = there is no marker, or one without a number.
    The folder is listed first, so that a network file system looks again.  The runner reads a marker the same way."""
    os.listdir(mark.parent)
    try:
        n = mark.read_bytes().split(b"\n", 1)[0].strip(b" \t\r").decode("ascii", "replace")
    except FileNotFoundError:
        return None
    return n if _JOB_ID_RE.match(n) else None


def _number_in_turn(new: Path, mark: Path) -> None:
    """For claim_submission, where no link could be made: one process at a time looks again and replaces the marker (the runner does
    the same, and removes an old turn that a killed one left).  The marker is made first, empty, if there is none: from then on
    nobody else's link succeeds, and no number can come in between the look and the rename.  No empty marker stays."""
    turn = mark.with_name(f".{mark.name}.turn")
    turn.mkdir()
    try:
        with contextlib.suppress(FileExistsError):
            mark.touch(exist_ok=False)
        if marker_number(mark) is None:
            os.replace(new, mark)
    finally:
        with contextlib.suppress(OSError):
            if mark.stat().st_size == 0:
                mark.unlink()
        with contextlib.suppress(OSError):
            turn.rmdir()


def claim_submission(mark: Path, job: Any) -> str | None:
    """v2.9.1 (CA29-01 / 02 / 03): before anything else the job writes its own number into the marker of its submission, whole
    or not at all and never over another job's, and reads it back.  None = the marker holds this job's number; else why not,
    and the job computes nothing.  So whatever was computed has its job's number in the run folder, of two jobs of one
    submission one computes, and a submission without a number has computed nothing."""
    if not (isinstance(job, str) and _JOB_ID_RE.match(job)):
        return "this job has no job number (SLURM_JOB_ID)"
    new = mark.with_name(f".{mark.name}.{os.urandom(8).hex()}.new")
    try:
        if marker_number(mark) is None:
            _atomic_write_bytes(new, f"{job}\n".encode("ascii"))
            try:
                os.link(new, mark)   # one job can do it; an error may also come after it was done
            except OSError:
                if marker_number(mark) is None:   # a marker without a number is in the way, or there are no hard links here
                    _number_in_turn(new, mark)
        got = marker_number(mark)
    except (OSError, MemoryError) as exc:
        return f"the number of job {job} could not be written into {mark.name} ({type(exc).__name__})"
    finally:
        with contextlib.suppress(OSError, MemoryError):
            new.unlink()
    if got != job:
        return f"this submission ({mark.name}) is job {got}'s, not job {job}'s" if got else f"the number of job {job} does not stand in {mark.name}"
    return None


# v2.9.3 (R3V9C-P102): whose an attempt is.  A worker makes a folder under a name of its own, puts its mark into it (that name)
# and renames the folder to attempt_<n>.  A rename onto a folder that holds anything is refused, and every such folder holds a mark
# from its first moment (an empty one, which no worker makes, gives way): one worker gets the name, whatever the file system answers
# and however late, and the mark says which.
OWNER_NAME = "owner.txt"
_PROCESS = os.urandom(8).hex()


def _temporary(path: Path) -> Path:
    """A file on its way to path.  A worker on another node may have the same process number: the number alone is no name of one's own."""
    return path.with_name(f".{path.name}.{os.getpid()}.{_PROCESS}.tmp")


def _is_ours(at_dir: Path, own: Path) -> bool:
    """It is known that the mark in the attempt folder is this worker's.  The arm's folder is listed first, so that a network file
    system looks again."""
    with contextlib.suppress(OSError, MemoryError):
        os.listdir(at_dir.parent)
    with contextlib.suppress(OSError, MemoryError):
        return (at_dir / OWNER_NAME).read_bytes() == own.name.encode("ascii")
    return False


def _there(p: Path) -> bool | None:
    """Whether anything is there; None = it could not be looked at (os.path.lexists would say no)."""
    try:
        os.lstat(p)
        return True
    except FileNotFoundError:
        return False
    except (OSError, MemoryError):
        return None


def _undo_start(at_dir: Path, reserve: Path, own: Path) -> tuple[list[str], list[str]]:
    """v2.8 (CA27-02): a start that could not be recorded computed nothing and leaves nothing, so that the same attempt
    number starts later: the reserve, the attempt folder this worker made and its hash note.  Returns what stays: (the folder
    and its note, which close the arm; files under this worker's own names, which count as nothing).
    v2.9.3 (R3V9C-P102): an answer may be wrong, and a request may still be done after its error: the disk is looked at before and
    after, nothing is asked for that is not known to be there, and what is not known to be gone stays.  What stands under the
    attempt's name is touched only with this worker's mark in it; nobody else can take the name then.  It is given back last, by
    one rename, and only when nothing of this worker can reach the attempt's names any more: its own folder, the file the note was
    written to, and the note (CA29-07) are gone.  A folder is emptied only under a name that no request of its start knows."""
    def stays(p: Path, remove: Any, there: Any = _there) -> list[str]:
        why, now = "", there(p)
        if now:
            try:
                remove(p)
            except (OSError, MemoryError) as exc:
                why = f" ({type(exc).__name__})"
            now = there(p)
        return [] if now is False else [p.name + (why if now else " (cannot be looked at)")]
    note, gone = record_hashes_path(at_dir), own.with_name(f"{own.name}.gone")
    left, other = [], stays(reserve, Path.unlink) + stays(own, lambda p: os.rename(p, gone))
    if _is_ours(at_dir, own):
        left = stays(_temporary(note), Path.unlink) + stays(note, Path.unlink)
        left += [f"{at_dir.name} (left with it)"] if left else stays(at_dir, lambda p: os.rename(p, gone), lambda p: _is_ours(p, own))
    return left, other + stays(gone, shutil.rmtree)


def _run_one_worker(task: tuple[Any, ...]) -> tuple[str, str]:
    """task = (spec, out, attempt, environment-change reason[, earlier job states the --run guard read])."""
    spec, out_s, attempt, env_reason = task[:4]
    for k in cm.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    aid = str(spec["arm_id"])
    at_dir = Path(out_s) / aid / f"attempt_{int(attempt)}"
    if at_dir.exists() or record_hashes_path(at_dir).exists():
        print(f"[REFUSE] {aid} attempt={attempt} folder exists (attempts are never overwritten)", flush=True)
        return aid, "REFUSED_EXISTS"
    bare_memory = {"type": "MemoryError", "first_repo_module": None, "timing": None}
    writer = AttemptWriter(at_dir)
    me = os.urandom(8).hex()   # v2.9: names no other process uses
    reserve, own = at_dir.with_name(f".{at_dir.name}.reserve.{me}"), at_dir.with_name(f".{at_dir.name}.own.{me}")
    key = env_key(env_record())
    pin = code_pin()
    job = os.environ.get("SLURM_JOB_ID")

    def run_record(cause: str, exception: Any = None) -> dict[str, Any]:
        return build_run_record(aid, attempt=attempt, cause=cause, env_key=key, input_pin=pin, exception=exception, job_id=job,
                                env_change_reason=env_reason, earlier_job_states=task[4] if len(task) > 4 else None)

    try:
        # v2.7: space for this attempt's records is held first (random bytes: no file system can store them smaller)
        _atomic_write_bytes(reserve, os.urandom(WRITE_RESERVE_BYTES))
        own.mkdir(parents=True, exist_ok=True)
        with open(own / OWNER_NAME, "wb") as fh:
            fh.write(own.name.encode("ascii"))
        os.rename(own, at_dir)
        if not _is_ours(at_dir, own):   # from here on the attempt, its folder and its note are ours, or nothing is written
            raise FileExistsError(errno.EEXIST, "not known to be this worker's")
        writer.write(RUN_RECORD_NAME, run_record("STARTED"))
        print(f"[START] {aid} attempt={attempt} cells={spec['cells']} seed={spec['seed']} nu={spec['nu_exact']} steps={spec['planned_steps']}", flush=True)
    except (OSError, MemoryError) as exc:
        left, reserve_left = _undo_start(at_dir, reserve, own)
        there = not left and _there(at_dir) is not False   # not ours, as far as this worker can know
        print(f"[NOT_STARTED] {aid} attempt={attempt} the start could not be recorded ({type(exc).__name__}) - nothing computed", flush=True)
        if there:
            print(f"[NOT_STARTED] {aid} attempt={attempt} {at_dir.name} is there and is left alone (another worker's, or its mark cannot be "
                  "read): if no record comes into it, the arm stays closed (first author)", flush=True)
        if left:
            print(f"[NOT_STARTED] {aid} attempt={attempt} these could not be removed: {', '.join(left)} - the arm stays closed (first author)", flush=True)
        if reserve_left:
            print(f"[NOT_STARTED] {aid} attempt={attempt} this could not be removed: {', '.join(reserve_left)} - it counts as nothing", flush=True)
        return aid, "NOT_STARTED"
    _on_sigterm(_raise_term)
    rec: dict[str, Any] | None = None
    cause = "EXCEPTION"
    exc_rec = None
    try:
        eng = cm.load_engine(REPO)
        rec = run_r3_arm(eng, spec, attempt=attempt)
        _on_sigterm(signal.SIG_IGN)
    except TerminationSignal as exc:   # v2.7: a receipt handed over before the signal still says how the arm ended (below)
        cause = "SIGNAL"
        exc_rec = attribute_exception(exc, core_returned=False)
    except MemoryError:
        cause = "MEMORY"
        exc_rec = bare_memory
    except Exception as exc:  # noqa: BLE001 - recorded as a tool-side exception
        cause = "EXCEPTION"
        exc_rec = attribute_exception(exc, core_returned=False)
        rec = build_receipt(spec, None, None, attempt=attempt, env=env_record(), code=code_sha256_record(),
                            nonfinite_records=[], exception=exc_rec, smoke=False)
    # v2.7: the endings.  The scheduler's SIGTERM comes with a grace time before the kill: it no longer cuts between the
    # records.  A receipt that cannot be written is an interruption from outside (memory, storage) = TECH-resource; when
    # only the run record's ending is lost, the receipt with its hash stands (record_binding: open_end).
    _on_sigterm(signal.SIG_IGN)
    try:
        with contextlib.suppress(OSError, MemoryError):
            reserve.unlink()
        if rec is not None:
            try:
                cause = cause_from_status(rec.get("status")) or "EXCEPTION"
                exc_rec = rec.get("exception")
                writer.write(RECEIPT_NAME, rec)
            except MemoryError:
                rec, cause, exc_rec = None, "MEMORY", bare_memory
            except OSError as exc:
                rec, cause, exc_rec = None, "STORAGE", None
                print(f"[STORAGE] {aid} attempt={attempt} receipt refused by the file system (errno {exc.errno})", flush=True)
        try:
            writer.write(RUN_RECORD_NAME, run_record(cause, exc_rec))
            writer.close()
        except (OSError, MemoryError) as exc:
            print(f"[STORAGE] {aid} attempt={attempt} run record ending or its hash note not written ({type(exc).__name__})", flush=True)
    finally:
        _on_sigterm(_raise_term)   # an idle pool worker ends on SIGTERM as before
    print(f"[DONE] {aid} attempt={attempt} status={rec.get('status') if rec else cause}", flush=True)
    return aid, str(rec.get("status") if rec else cause)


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
        for sp in arm_specs():
            arms.append({k: sp[k] for k in ("tag", "arm_id", "cells", "seed", "dt_hex", "nu_exact", "planned_steps")})
    except Exception as exc:  # noqa: BLE001
        errs.append(f"arm_specs:{type(exc).__name__}")
    try:
        geom = geom_check()
    except Exception as exc:  # noqa: BLE001
        geom = {"pass": False, "rule_pass_count": 0, "mismatches": [f"ERROR:{type(exc).__name__}"]}
    if not geom.get("pass"):
        errs.append("geometry_s404")
    if set(LOCKED_CORE_FILES) != {rel for rel in c0d.FROZEN_PINS if rel.endswith(".py")}:
        errs.append("locked_core_list")
    env = env_record()
    # v2.4 (R3V23-Q701, ratified Q4): the environment record is the pre-launch stop line - a key field missing,
    # empty, '미기록' or of another type stops the check (status CHECK_R3_STOP_ENV_KEY when it is the only error)
    key_bad = env_key_problems(env_key(env))
    if key_bad:
        errs.append(f"ENV_KEY_INCOMPLETE:{','.join(key_bad)}")
    ok = not errs
    status = "CHECK_R3_OK" if ok else ("CHECK_R3_STOP_ENV_KEY" if (key_bad and len(errs) == 1) else "CHECK_R3_FAIL")
    return (0 if ok else 2), s3b._sanitize_json({
        **LABELS,
        "status": status,
        "registration": REGISTRATION,
        "study_scope": STUDY_SCOPE,
        "n_arms": len(arms),
        "arms": arms,
        "locked_3a_3b_ok": bool(locks_ok),
        "frozen_pins_ok": bool(frozen_ok),
        "engine_sources_ok": engine_ok,
        "geometry_s404": geom,
        "python_version": env["python_version"],
        "numpy_version": env["numpy_version"],
        "env_key": env_key(env),
        "env_key_complete": _key_complete(env_key(env)),
        "locked_core_files": len(LOCKED_CORE_FILES),
        "errors": errs,
    })


def _deny_tokens_from(arg: str | None) -> list[str]:
    path = arg or os.environ.get("S3R3_DENYLIST_FILE") or ""
    return load_denylist(Path(path)) if path else []


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Coating 3B-0 r3 tool (DEVELOPMENT_DATA_ONLY; launch = first author only)")
    ap.add_argument("--plan", action="store_true", help="print the nine-arm table (0 MPM steps)")
    ap.add_argument("--check", action="store_true", help="pins, engine sources, arm table, s404 geometry (0 MPM steps)")
    ap.add_argument("--geom-check", action="store_true", help="s404 geometry strict reproduction only (0 MPM steps)")
    ap.add_argument("--probe", type=int, default=None, help="internal: one contact-active probe at these cells")
    ap.add_argument("--probe-steps", type=int, default=PROBE_STEPS_DEFAULT, help="steps for --probe")
    ap.add_argument("--dry-bench", action="store_true", help="36c and 48c probes, then the fixed pre-launch rule")
    ap.add_argument("--dry-bench-steps", type=int, default=None, help="steps per probe (default 200; with --read-probe: must equal the record)")
    ap.add_argument("--read-probe", type=Path, default=None, help="print the probe decision if it reproduces")
    ap.add_argument("--for-launch", action="store_true", help="with --read-probe: the registered launch (200 steps, nine workers, this job memory)")
    ap.add_argument("--run", action="store_true", help="run registered arms (first-author launch approval required)")
    ap.add_argument("--arms", type=str, default=None, help="with --run: 'all' or comma-separated arm ids (no default)")
    ap.add_argument("--attempt", type=int, default=1, help="attempt number = the arm's next folder number (the evaluator decides reruns)")
    ap.add_argument("--env-change-reason", type=str, default=None, help="written before opening values (environment change)")
    ap.add_argument("--evaluate-only", action="store_true", help="print the evaluation of --out")
    ap.add_argument("--verify-out", action="store_true", help="verify receipts and summary in --out")
    ap.add_argument("--rewrite-summary", action="store_true", help="the run folder's summary again from its records (an old one is kept beside it)")
    ap.add_argument("--rerun-check", action="store_true", help="is a single rerun of --arm allowed (evaluator decides)")
    ap.add_argument("--env-change-check", action="store_true", help="is a nine-arm environment-change rerun allowed")
    ap.add_argument("--arm", type=str, default=None, help="arm id for --rerun-check")
    ap.add_argument("--accounting", type=Path, default=None, help="with --run / --rerun-check / --env-change-check: the accounting "
                    "answers of this submission instead of --out/job_accounting.txt")
    ap.add_argument("--mark", type=Path, default=None, help="with --run: the marker of this submission in the run folder; the job "
                    "writes its own number there first, or computes nothing")
    ap.add_argument("--line-end", action="store_true", help="with --run --mark: the last word of the line; a line without it was cut")
    ap.add_argument("--make-bundle", action="store_true", help="build the return archive (use --partial for recovery)")
    ap.add_argument("--partial", action="store_true", help="partial recovery archive")
    ap.add_argument("--hygiene-scan", type=Path, default=None, help="scan a folder for identity or address text")
    ap.add_argument("--out", type=Path, default=None, help="output folder (receipts) or output file (reports)")
    ap.add_argument("--run-dir", type=Path, default=None, help="stage folder (bundle)")
    ap.add_argument("--dest", type=Path, default=None, help="archive path (bundle)")
    ap.add_argument("--workers", type=int, default=None, help="worker processes (one arm each; default 9)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_LIMIT_S, help="per-arm wall limit in seconds")
    ap.add_argument("--slurm-mem-gb", type=float, default=None, help="job memory for the probe memory rule (default 32)")
    ap.add_argument("--extra-path", action="append", default=[], help="extra path text that must not appear (bundle)")
    ap.add_argument("--denylist", type=str, default=None, help="external deny-list file (outside the repository)")
    a = ap.parse_args(argv)
    n_workers = R3_WORKERS if a.workers is None else int(a.workers)
    mem_gb = 32.0 if a.slurm_mem_gb is None else float(a.slurm_mem_gb)
    bench_steps = PROBE_STEPS_DEFAULT if a.dry_bench_steps is None else int(a.dry_bench_steps)

    if a.plan:
        rows = [{k: sp[k] for k in ("tag", "arm_id", "role", "cells", "seed", "nu_exact", "dt_hex", "planned_steps")} for sp in arm_specs()]
        print(json.dumps({**LABELS, "registration": REGISTRATION, "arms": rows}, indent=2, ensure_ascii=False))
        return 0
    if a.check:
        rc, res = cmd_check()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return rc
    if a.geom_check:
        res = geom_check()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["pass"] else 2
    if a.probe is not None:
        if a.probe not in (12, 18, 24, 36, 48) or a.probe_steps < 1:
            print(json.dumps({"status": "PROBE_BAD_ARGS"}))
            return 2
        print(json.dumps(run_probe(a.probe, a.probe_steps), ensure_ascii=False))
        return 0
    if a.dry_bench:
        if a.out is None:
            raise SystemExit("ERROR: --dry-bench needs --out FILE")
        res = run_dry_bench(bench_steps, workers=n_workers, slurm_mem_gb=mem_gb)
        _atomic_write_json(a.out, res)
        print(f"PROBE decision={res['decision']} errors={len(res.get('errors') or [])}", flush=True)
        return 0 if res["decision"] in ("LAUNCH_OK", "LAUNCH_BLOCKED") else 2
    if a.read_probe is not None:
        dec = read_probe(a.read_probe, workers=a.workers, slurm_mem_gb=a.slurm_mem_gb, steps=a.dry_bench_steps,
                         for_launch=bool(a.for_launch))
        print(dec)
        return 0 if dec in ("LAUNCH_OK", "LAUNCH_BLOCKED") else 2
    if a.hygiene_scan is not None:
        res = hygiene_scan_dir(a.hygiene_scan, identity=runtime_identity(extra_paths=a.extra_path), deny_tokens=_deny_tokens_from(a.denylist))
        print(json.dumps(res, indent=2))
        return 0 if res["pass"] else 2

    if a.out is None:
        raise SystemExit("ERROR: --run / --evaluate-only / --verify-out / --rewrite-summary / --rerun-check / --make-bundle need --out")
    if a.evaluate_only:
        print(json.dumps(evaluate_r3(load_out(a.out), accounting=load_accounting(a.out)), indent=2, ensure_ascii=False))
        return 0
    if a.verify_out:
        inp = load_out(a.out)
        acc = load_accounting(a.out)
        errs: list[str] = []
        for sp in arm_specs():
            ents = sorted(inp.get(sp["arm_id"], []) or [], key=lambda e: e.get("attempt") or 0)
            if not ents:
                errs.append(f"{sp['arm_id']}:absent")
                continue
            # the attempts of the arm's last pin block (an older pin that resolved TECH-tool is history, R3T-P107);
            # v2.7: record damage is named in every attempt
            last_pin = _att_pin(ents[-1])
            for ent in ents:
                if _att_pin(ent) not in (last_pin, None) and not _record_faults(ent):
                    continue
                r = _classify_stored(ent, sp, acc)
                if r["tech_reasons_tool"]:
                    errs.append(f"{sp['arm_id']}:attempt_{ent.get('attempt')}:{','.join(r['tech_reasons_tool'][:3])}")
        others = [f"unexpected_folder:{_shown_name(name)}" for name in sorted(set(inp) - {sp["arm_id"] for sp in arm_specs()})]
        errs.extend(others)
        sp_p = Path(a.out) / SUMMARY_NAME
        if sp_p.is_file():
            try:
                summ = _load_json_strict(sp_p)
            except Exception as exc:  # noqa: BLE001 - v2.9: said like every other defect of the folder
                errs.append(f"summary_unreadable:{type(exc).__name__}")
            else:
                errs.extend(verify_summary(summ, inp, accounting=acc)["errors"])
        else:
            errs.append("summary_missing")
        print(json.dumps({"pass": not errs, "errors": [e if e in others else _norm_reason(e) for e in errs[:20]]}, indent=2))
        return 0 if not errs else 2
    if a.rewrite_summary:
        if not a.out.is_dir():
            print("STOP there is no such folder")
            return 2
        try:
            kept = rewrite_summary(a.out)
        except (OSError, MemoryError) as exc:
            print(f"STOP the summary could not be written ({type(exc).__name__}); an earlier one keeps the name {SUMMARY_NAME}.old_<n>")
            return 2
        print(f"SUMMARY_WRITTEN file={SUMMARY_NAME} earlier_one={kept or 'none'}")
        return 0
    if a.rerun_check:
        res = rerun_allowed(load_out(a.out), str(a.arm or ""), accounting=load_accounting(a.out, a.accounting))
        if res.get("allowed"):
            print(f"{'FIRST_RUN' if res['next_attempt'] == 1 else 'RERUN'}_ALLOWED attempt={res['next_attempt']}")
            return 0
        hint = f" hint={res['hint']}" if res.get("hint") else ""   # v2.1 (R3PA-P202): one line (the runner reads line 1)
        guide = f" guide={res['guide']}" if res.get("guide") else ""   # v2.2 (N2): still one line
        print(f"RERUN_REFUSED reason={res.get('reason')}{hint}{guide}")
        return 2
    if a.env_change_check:
        res = env_change_allowed_now(load_out(a.out), accounting=load_accounting(a.out, a.accounting))
        print(f"ENV_CHANGE_{'ALLOWED' if res['allowed'] else 'REFUSED'} max_attempts_in_pin={res['max_attempts_in_pin']}"
              + ("" if res["allowed"] else f" reasons={','.join(_norm_reason(e) for e in res['errors'][:4])}")
              + (f" guide={res['guide']}" if res.get("guide") else ""))
        return 0 if res["allowed"] else 2
    if a.make_bundle:
        if a.run_dir is None or a.dest is None:
            raise SystemExit("ERROR: --make-bundle needs --run-dir and --dest")
        try:
            deny = _deny_tokens_from(a.denylist)
        except OSError:
            print("STOP deny-list file unreadable")
            return 2
        rc, line = make_bundle(out_dir=a.out, run_dir=a.run_dir, dest=a.dest, partial=a.partial,
                               extra_paths=list(a.extra_path), deny_tokens=deny)
        print(line, flush=True)
        return rc
    if not a.run:
        raise SystemExit("ERROR: pass one of --plan --check --geom-check --dry-bench --run --evaluate-only --verify-out "
                         "--rewrite-summary --make-bundle")

    # v2.9.3 (R3V9A-P201): the line of a batch file that was cut has --mark, which stands first, but not the word that stands last
    if a.arms is None or (a.mark is not None and (sys.argv if argv is None else argv)[-1] != "--line-end"):
        print("STOP this line is not whole (--run needs --arms, and with --mark the last word --line-end) - nothing was computed", file=sys.stderr)
        return 2
    ok, errs = verify_frozen_pins(REPO)
    if not ok:
        print(f"STOP TECH_HOLD frozen pins: {len(errs)} error(s)", file=sys.stderr)
        return 2
    if a.mark is not None:   # v2.9.1: before the results folder is read and before anything is made
        why = claim_submission(a.mark, os.environ.get("SLURM_JOB_ID"))
        if why is not None:
            print(f"STOP {why} - nothing was computed", file=sys.stderr)
            return 2
    if not 1 <= int(a.attempt) <= ATTEMPT_MAX:
        print(f"STOP attempt must be 1 ... {ATTEMPT_MAX}", file=sys.stderr)
        return 2
    all_specs = arm_specs(limit_s=a.limit_s)
    if a.arms == "all":
        specs = all_specs
    else:
        want = [s.strip() for s in a.arms.split(",") if s.strip()]
        if len(set(want)) != len(want):
            # v2.1 (R3PA-P306): two tasks for one arm would race for the same attempt folder
            print("STOP --arms lists an arm id more than once", file=sys.stderr)
            return 2
        by_id = {sp["arm_id"]: sp for sp in all_specs}
        if not want or any(w not in by_id for w in want):
            print("STOP --arms lists an id outside the registration", file=sys.stderr)
            return 2
        specs = [by_id[w] for w in want]
    specs = sorted(specs, key=_arm_order_cost, reverse=True)
    # v2 (R3T-P107): the attempt number is each arm's next folder number and a rerun is one the evaluator allows
    # (the same rule as rerun_allowed / the runner), checked before any folder is created
    # v2.8 (CA27-01): judged on the accounting this submission was allowed on, whatever a later query stored in the folder
    # v2.9.1 (CA29-04): a refusal beside an attempt that has no record yet may only be another job's start: looked at again for a
    # while before it stands
    until = time.monotonic() + START_WAIT_S
    while True:
        inp, acc = load_out(a.out), load_accounting(a.out, a.accounting)
        probs = run_attempt_problems(inp, specs, int(a.attempt), a.env_change_reason, accounting=acc)
        if not probs or time.monotonic() >= until or not any(_just_starting(x) for atts in inp.values() for x in atts):
            break
        time.sleep(START_LOOK_S)
    if probs:
        print(f"STOP attempt refused before any work: {'; '.join(_norm_reason(p) for p in probs[:4])} - nothing was computed; "
              "when this job is over, the runner's same command asks the evaluator again", file=sys.stderr)
        return 2
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    tasks = [(sp, str(a.out), int(a.attempt), a.env_change_reason, job_states_of(inp.get(sp["arm_id"]) or launch_runs(inp), acc)) for sp in specs]
    w = max(1, min(n_workers, len(tasks)))
    if w == 1:
        statuses = [_run_one_worker(t) for t in tasks]
    else:
        with concurrent.futures.ProcessPoolExecutor(max_workers=w) as ex:
            statuses = list(ex.map(_run_one_worker, tasks))
    make_summary(a.out, wall_s=time.perf_counter() - t0)
    n_rec = sum(1 for sp in specs if (a.out / sp["arm_id"] / f"attempt_{int(a.attempt)}" / RECEIPT_NAME).is_file())
    print(f"R3_RUN_DONE arms={len(specs)} attempt={int(a.attempt)} receipts={n_rec} workers_done={len(statuses)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
