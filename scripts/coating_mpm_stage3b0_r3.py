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
import ast
import calendar
import concurrent.futures
import contextlib
import gzip
import hashlib
import inspect
import io
import json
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
RECEIPT_SCHEMA = "coating_stage3b0_r3_arm_receipt_v1"
RUN_RECORD_SCHEMA = "coating_stage3b0_r3_run_record_v1"
SUMMARY_SCHEMA = "coating_stage3b0_r3_summary_v1"
PROBE_SCHEMA = "coating_stage3b0_r3_probe_v1"
ARM_PREFIX = "S3B0R3_"
RECEIPT_NAME = "arm_receipt.json"
RUN_RECORD_NAME = "run_record.json"
SUMMARY_NAME = "r3_summary.json"
PROBE_NAME = "r3_probe.json"
ACCOUNTING_NAME = "job_accounting.txt"
ATTEMPT_DIR_RE = re.compile(r"^attempt_([1-9][0-9]{0,2})$")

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
RUN_CAUSES = ("STARTED", "NORMAL", "TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL", "EXCEPTION")
RESOURCE_CAUSES = ("TIME_LIMIT", "SIGNAL", "MEMORY", "NODE", "CANCEL")
ACCOUNTING_RESOURCE_STATES = ("TIMEOUT", "CANCELLED", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE")
NEUTRAL_MTIME = calendar.timegm((2026, 12, 16, 0, 0, 0))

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
LOCKED_CORE_FILES = frozenset(rel for rel in c0d.FROZEN_PINS if rel.endswith(".py"))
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

_NORMAL_NULL_RE = (
    re.compile(r"^domain_exit_info$"),
    re.compile(r"^adhesion\.(T_coh|T_coh_over_dt_eff)$"),
    re.compile(r"^per_disk_separation\[\*\]\.(separation_step|separation_phase|separation_time|separation_com_v|separation_ke|exit_step|exit_phase)$"),
    re.compile(r"^(L_c_theta_over_L_c_jn|ke_over_e_tot_release_start|Lambda_jn|Lambda_theta)$"),
    re.compile(r"^(ke_over_e_tot_pinched_release_start|Lambda_jn_pinched_el|Lambda_theta_pinched_el)$"),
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
R2_CODE_TABLE: tuple[tuple[re.Pattern[str], tuple[str, ...] | None, str], ...] = tuple(
    (re.compile(p), f, c) for p, f, c in (
        (r"^(I_pinch|P_bar_W|P_bar_W_half|P_bar_W_double|P_dwell)_missing_or_invalid$", None, _C_NONZERO),
        (r"^min_j_bn_invalid$", ("min_j_bn",), _FAIL_L_IF_FINITE),
        (r"^min_am_jn_node_invalid$", ("min_am_jn_node", "min_am_jn_node_raw"), _FAIL_L_IF_FINITE),
        (r"^cum_D_coh_nonzero_on_wad0$", ("adhesion", "ledger_summary"), _FAIL_L),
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
        (r"^adhesion_enabled_mismatch:", ("adhesion",), _TOOL),
        (r"^n_sub:", ("adhesion",), _TOOL),
        (r"^T_coh_over_dt_eff_lt_20$", ("adhesion",), _TOOL),
        (r"^adhesion_cum_D_coh_missing_or_invalid$", ("adhesion",), _TOOL),
        (r"^cum_D_coh_adhesion_ledger_mismatch$", ("adhesion", "ledger_summary"), _TOOL),
        (r"^adhesion_\w+$", ("adhesion",), _TOOL),
        (r"^bar_theta_react_total_deg_missing$", ("bar_theta_react_total_deg",), _TOOL),
        (r"^bar_theta_\w+_out_of_range$", ("bar_theta_react_total_deg",), _TOOL),
        (r"^3cat_count_or_labels_invalid$", ("n_attached", "n_separated", "n_domain_exit", "per_disk_categories"), _TOOL),
        (r"^status_all_exited_mismatch$", ("status", "n_domain_exit"), _TOOL),
        (r"^exited_disks_keys_mismatch$", ("exited_disks", "per_disk_categories"), _TOOL),
        (r"^exited_disk_\d+_", ("exited_disks",), _TOOL),
        (r"^cum_E_exit_sum_mismatch$", ("ledger_summary", "exited_disks"), _TOOL),
        (r"^per_disk_separation_", ("per_disk_separation", "exited_disks"), _TOOL),
        (r"^n_unobserved_missing_or_nonzero$", ("n_unobserved",), _TOOL),
        (r"^tail_active_coh_nonzero_on_wad0$", ("per_disk_tail_active_coh_max",), _TOOL),
        (r"^tail_classifier_mismatch_disk_", ("per_disk_tail_am_jn_max", "per_disk_tail_active_coh_max", "per_disk_categories"), _TOOL),
        (r"^L_c_theta_total_invalid$", ("L_c_theta_total",), _TOOL),
        (r"^theta_react_dwell_end_deg_(missing|eps_invalid)$", ("theta_react_dwell_end_deg",), _TOOL),
        (r"^L_c_theta_total_mismatch_theta_dwell_end$", ("L_c_theta_total", "theta_react_dwell_end_deg"), _TOOL),
        (r"^ke_release_start_cluster_invalid$", ("ke_release_start_cluster",), _TOOL),
        (r"^e_tot_release_start_cluster_invalid$", ("e_tot_release_start_cluster",), _TOOL),
        (r"^ke_per_disk_sum_mismatch_cluster_ke$", KE_FLAG_OPERANDS, _TOOL),
        (r"^L_c_jn_per_disk_raw_mismatch_disk_", ("L_c_jn_per_disk", "L_c_jn_per_disk_raw"), _TOOL),
        (r"^(n_dir_gt_n_pos|n_pos_n_dir_zero_contradiction|raw_nonzero_with_zero_nodes|corrected_nonzero_with_lt2_dirs|corrected_nonpos_with_ge2_dirs)_disk_",
         ("n_pos_am_nodes_dwell_end_per_disk", "n_distinct_am_dir_dwell_end_per_disk", "L_c_jn_per_disk_raw", "L_c_jn_corrected_per_disk"), _TOOL),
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
        (r"^blade_projection_diag", ("blade_projection_diag",), _TOOL),
        (r"^dwell_second_half_diag_", ("dwell_second_half_diag", "blade_projection_diag", "P_dwell"), _TOOL),
        (r"^P_dwell_", ("P_dwell", "blade_projection_diag", "dwell_second_half_diag"), _TOOL),
        (r"^I_pinch_", ("I_pinch", "blade_projection_diag"), _TOOL),
        (r"^P_bar_W_inconsistent_with_", ("P_bar_W", "P_bar_W_half", "P_bar_W_double"), _TOOL),
        (r"^(P_bar_W|P_bar_W_half|P_bar_W_double)_", ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "blade_projection_diag"), _TOOL),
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


def _atomic_write_json(path: Path, obj: Any) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def _load_json_strict(path: Path) -> Any:
    return r2._load_json_strict(Path(path))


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
    return isinstance(k, dict) and all(k.get(f) not in (None, "", []) for f in
                                       ("python_version", "numpy_version", "blas_name", "blas_version", "blas_core", "cpu_model"))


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
        self.dwell_ps: list[float] = []
        self.sum_pos_blade = 0.0
        self.n_viol_b = 0
        self.viol_rows: list[dict[str, Any]] = []
        self.ratio_max_b = 0.0
        self.pos_rows: list[dict[str, Any]] = []
        self.pos_rows_dropped = 0
        self.nonfinite_records: list[dict[str, Any]] = []
        self.nonfinite_dropped = 0
        self.ke_ratio: float | None = None
        self.ke_status = "NOT_REACHED"
        self.test_hook = test_hook
        self.injection_log: dict[str, Any] = {}

    def locate(self, k: int) -> tuple[int | None, int | None]:
        start = 0
        for idx, (_name, n, _dt, _vx, _vy) in enumerate(self.phases):
            if k <= start + n:
                return idx, k - start
            start += n
        return None, None

    def _extra(self, fn: Any) -> Any:
        self.extra_calls += 1
        try:
            return fn()
        except MemoryError:
            self.memory_errors += 1
            return None
        except Exception:  # noqa: BLE001 - the observer must never break the core
            self.internal_errors += 1
            return None

    def wrap(self, real: Any) -> Any:
        obs = self

        def _r3_blade_observer(xy: Any, mass: Any, gv: Any, y_b: Any, vxb: Any, vyb: Any, dt_ph: Any, g_in: Any,
                               *args: Any, **kwargs: Any) -> Any:
            k_before = obs._extra(lambda: cm.grid_ke(mass, gv))
            ret = real(xy, mass, gv, y_b, vxb, vyb, dt_ph, g_in, *args, **kwargs)
            obs.real_calls += 1
            if obs.test_hook is not None:
                idx, s_ph = obs.locate(obs.real_calls)
                obs.test_hook(obs, call=obs.real_calls, mass=mass, gv=gv, k_before=k_before, ret=ret, vxb=vxb, vyb=vyb,
                              dt_ph=dt_ph, phase=obs.phases[idx][0] if idx is not None else None, phase_step=s_ph)
            k_after = obs._extra(lambda: cm.grid_ke(mass, gv))
            try:
                obs.on_step(ret, k_before, k_after, mass, vxb, vyb, dt_ph)
            except MemoryError:
                obs.memory_errors += 1
            except Exception:  # noqa: BLE001
                obs.internal_errors += 1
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
        elif name == "DWELL":
            self.dwell_ps.append(p_bn)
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
        except Exception as exc:  # noqa: BLE001
            self.ke_status = f"READ_ERROR:{type(exc).__name__}"
        finally:
            del core

    def _phase_n(self, name: str) -> tuple[int | None, float | None]:
        for pname, n, dt_k, _vx, _vy in self.phases:
            if pname == name:
                return n, dt_k
        return None, None

    def report(self, core: Any = None) -> dict[str, Any]:
        if self.pinch_ps:
            w_full = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, s3b.W_C309)
            w_half = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, 0.5 * s3b.W_C309)
            w_dbl = s2c._exact_pinch_window_stats(self.pinch_dts, self.pinch_ps, 2.0 * s3b.W_C309)
            i_pinch = float(np.sum(np.asarray(self.pinch_ps) * np.asarray(self.pinch_dts)))
        else:
            w_full, w_half, w_dbl, i_pinch = {}, {}, {}, 0.0
        n_dw, dt_dw = self._phase_n("DWELL")
        sub = self.dwell_ps[n_dw // 2:] if n_dw is not None else []
        p_dwell = float(np.mean(sub)) if sub else None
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
            "pinch_series": (c0d.DiagObserver._bin_series(self.pinch_ps, dt_pi, n_pi, c0d.PINCH_BIN_W)
                             if (n_pi is not None and self.pinch_ps) else {}),
            "dwell_series": (c0d.DiagObserver._bin_series(self.dwell_ps, dt_dw, n_dw, c0d.DWELL_BIN_W)
                             if (n_dw is not None and self.dwell_ps) else {}),
            "ke_over_e_tot_dwell_last_step_start": self.ke_ratio,
            "ke_status": self.ke_status,
            "injection_log": dict(self.injection_log),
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
    derived = False
    if timing == "POST_LOOP":
        for ent in postloop or []:
            if ent.get("raised") is not None and ent.get("nonfinite"):
                derived = True
        if first["first_repo_module"] == R2_FILE_REL and first["first_repo_line"] in R2_POSTLOOP_FIELD_LINES:
            field = R2_POSTLOOP_FIELD_LINES[int(first["first_repo_line"])]
            if any(_top(r.get("path", "")) == field and r.get("site") in ("core_return", "r2_return") for r in core_records or []):
                derived = True
    rec["derived_from_nonfinite"] = derived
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
    if mod in LOCKED_CORE_FILES:
        timing = ex.get("timing")
        if timing == "IN_STEP":
            return CLASS_TECH_ARM
        if timing == "POST_LOOP" and ex.get("derived_from_nonfinite") is True:
            return CLASS_TECH_ARM
    return CLASS_TECH_TOOL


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
                  postloop_inputs: list[dict[str, Any]] | None = None, lock_check: Any = None) -> dict[str, Any]:
    core = core if isinstance(core, dict) else None
    recs = list(nonfinite_records or [])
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
    return build_receipt(spec_r, core, rep, attempt=attempt, env=env_record(), code=code_sha256_record(),
                         nonfinite_records=records, exception=exc_rec, smoke=smoke, postloop_inputs=post.calls,
                         lock_check=lock_rec)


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
    frozen arm function (default: the first phase dt); the phases themselves set the step dt."""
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
                     job_id: Any = None, env_change_reason: str | None = None) -> dict[str, Any]:
    """Run record (실행 기록): arm ID · attempt · input pin · termination cause - kept apart from the receipt."""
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
    })


# ---------------------------------------------------------------------------
# 6. Cross checks (C-0 ten + calls / per-phase / e_scale / rows) and L-A judgment
# ---------------------------------------------------------------------------

def _blade_diag_match(per_phase: Any, bd: Any) -> bool:
    if not isinstance(bd, dict) or not isinstance(per_phase, dict):
        return False
    for name, st in per_phase.items():
        ent = bd.get(name)
        if not isinstance(ent, dict) or not isinstance(st, dict):
            return False
        if _int(ent.get("steps")) != _int(st.get("calls")):
            return False
        if _int(ent.get("n_jbn_positive")) != _int(st.get("n_jbn_positive")):
            return False
        if not _bit_eq(ent.get("max_jbn"), st.get("max_jbn")):
            return False
    for name in ("PINCH", "DWELL", "RELEASE", "HOLD_FREE"):
        if name in per_phase:
            continue
        ent = bd.get(name)
        if isinstance(ent, dict) and _int(ent.get("steps")) not in (0, None):
            return False
    return True


def row_problems(obs: dict[str, Any], phases: list[Any], *, skip_steps: set[int] | None = None,
                 skip_totals: bool = False) -> list[str]:
    """Positive-step rows: arithmetic re-done inside each row, order, phase bounds, counts and sums (R3P-201)."""
    probs: list[str] = []
    rows = obs.get("positive_rows")
    if not isinstance(rows, list):
        return ["ROW_LIST_MISSING"]
    per = obs.get("per_phase") if isinstance(obs.get("per_phase"), dict) else {}
    bounds = {}
    for (name, lo, hi), p in zip(phase_bounds(phases), phases):
        bounds[name] = (lo, hi, int(p[1]), float(p[3]), float(p[4]))
    skip = skip_steps or set()
    prev = 0
    sums: dict[str, float] = {}
    counts: dict[str, int] = {}
    total = 0.0
    for r in rows:
        if not isinstance(r, dict) or r.get("phase") not in bounds:
            probs.append("ROW_PHASE")
            continue
        lo, hi, n, vx, vy = bounds[r["phase"]]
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
            continue
        vals = [_fin(r.get(k)) for k in ("j_bn", "j_bt", "k_before", "k_after", "w_b", "w_blade")]
        if any(v is None for v in vals):
            probs.append("ROW_VALUE_TYPE")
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
    dropped = _int(obs.get("positive_rows_dropped"))
    if dropped is None:
        probs.append("ROW_DROPPED_INVALID")
    elif dropped == 0 and not skip and not skip_totals:
        for name, st in per.items():
            if not isinstance(st, dict):
                probs.append("ROW_PER_PHASE")
                continue
            if counts.get(name, 0) != _int(st.get("n_w_blade_positive")):
                probs.append("ROW_COUNT")
            if not _bit_eq(sums.get(name, 0.0), st.get("sum_w_blade_positive")):
                probs.append("ROW_SUM")
        if not _bit_eq(total, obs.get("sum_pos_blade_observed")):
            probs.append("ROW_TOTAL")
    for name, st in per.items():
        if not isinstance(st, dict) or name not in bounds:
            continue
        n = bounds[name][2]
        k = _int(st.get("n_w_blade_positive"))
        at = st.get("max_at_phase_step")
        if k == 0:
            if at is not None or not _bit_eq(st.get("max_w_blade_positive"), 0.0):
                probs.append("ROW_MAX_ZERO_CONTRADICTION")
        elif at is not None and (_int(at) is None or not 1 <= int(at) <= n):
            probs.append("ROW_MAX_POSITION_RANGE")
    return sorted(set(probs), key=probs.index)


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
    cc["calls_by_phase_match_expected"] = bool(
        cbp is not None and set(cbp) <= set(exp["per_phase"])
        and all(_int(cbp.get(n, 0)) == v for n, v in exp["per_phase"].items())
    )
    cc["blade_steps_match_r2_diag"] = _blade_diag_match(obs.get("per_phase"), core.get("blade_projection_diag"))
    lo = obs.get("loads_observed") if isinstance(obs.get("loads_observed"), dict) else {}
    for q in LOADS:
        key = f"{q}_bit_equal"
        cc[key] = None if key in der else _bit_eq(lo.get(q), core.get(q))
    cc["sum_pos_blade_bit_equal"] = None if "sum_pos_blade_bit_equal" in der else _bit_eq(obs.get("sum_pos_blade_observed"),
                                                                                         ls.get("sum_pos_blade"))
    cc["e_scale_matches_ledger"] = None if "e_scale_matches_ledger" in der else bool(
        obs.get("e_scale_status") == "OK" and _bit_eq(obs.get("e_scale_observed"), ls.get("e_scale")))
    step_nf = {int(r["step"]) for r in (receipt.get("nonfinite_records") or [])
               if isinstance(r, dict) and r.get("site") == "step" and _int(r.get("step")) is not None}
    probs = row_problems(obs, phases, skip_steps=step_nf, skip_totals=("positive_rows_totals" in der))
    cc["positive_rows_consistent"] = not probs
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
    nvb = _int(obs.get("n_viol_b"))
    inj = obs.get("injection_log") if isinstance(obs.get("injection_log"), dict) else {}
    rows = obs.get("positive_rows") if isinstance(obs.get("positive_rows"), list) else []
    measured = [{"step": r.get("step"), "measured": r.get("w_blade"), "target": inj.get(str(r.get("step")))} for r in rows
                if isinstance(r, dict)]
    return {"a": a, "b": {"pass": bool(nvb == 0 and obs.get("e_scale_status") == "OK"), "n_viol_b": nvb,
                          "ratio_max_b_record_only": obs.get("ratio_max_b"), "measured_rows": measured}}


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
    for rx, fields, cls in R2_CODE_TABLE:
        m = rx.match(code)
        if m:
            if fields is None:
                return ((m.group(1),) if m.groups() else ()), cls
            return fields, cls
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
        ident["exception"] = {k: ex.get(k) for k in ("type", "first_repo_module", "first_repo_line", "timing", "phase",
                                                      "phase_step", "steps_done", "message")}
        pl = [p for p in (receipt.get("postloop_inputs") or []) if isinstance(p, dict) and p.get("nonfinite")]
        if pl:
            ident["exception"]["postloop_nonfinite"] = [{"fn": p.get("fn"), "nonfinite": p.get("nonfinite")} for p in pl]
    return ident or None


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
    if not isinstance(receipt.get("input_pin"), str):
        tool.append("INPUT_PIN")


def _new_result(receipt: Any, run_record: Any) -> dict[str, Any]:
    rr = run_record if isinstance(run_record, dict) else {}
    rec = receipt if isinstance(receipt, dict) else {}
    return {"attempt": _int(rec.get("attempt")) if rec else _int(rr.get("attempt")),
            "input_pin": rec.get("input_pin") if rec else rr.get("input_pin"),
            "env_key": rec.get("env_key") if rec else rr.get("env_key"),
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


def classify_attempt(receipt: Any, run_record: Any, spec: Any, *, accounting: Any = None, check_identity: bool = True,
                     run_record_required: bool = True) -> dict[str, Any]:
    """One attempt -> class.  First separation (section 6-4): cause first, its derived gaps are not compared."""
    res = _new_result(receipt, run_record)
    tool: list[str] = []
    resource: list[str] = []
    arm: list[str] = []
    fail: list[str] = []
    fail_gates: list[str] = []
    gates: dict[str, Any] = {"L": None, "NEG": None, "C_nonzero": None}
    rr = run_record if isinstance(run_record, dict) else None

    # 1. no receipt: the run record (and job accounting) decide
    if not isinstance(receipt, dict):
        if receipt is not None:
            tool.append("RECEIPT_NOT_A_DICT")
        if rr is None:
            tool.append("NO_RECEIPT_NO_RUN_RECORD")
        else:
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
                _add_class(classify_exception(rr.get("exception")), "RUN_RECORD_EXCEPTION", tool, resource, arm)
            else:
                tool.append("NO_RECEIPT_CAUSE_NOT_IN_TABLE")
        return _finish(res, tool, resource, arm, fail, fail_gates, gates, None)

    rec = receipt
    core = rec.get("core_result_raw") if isinstance(rec.get("core_result_raw"), dict) else None
    status = rec.get("status")
    ex = rec.get("exception") if isinstance(rec.get("exception"), dict) else None
    tag = spec.get("tag") if isinstance(spec, dict) else None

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
    else:
        if rr.get("schema") != RUN_RECORD_SCHEMA or rr.get("cause") not in RUN_CAUSES:
            tool.append("RUN_RECORD_INVALID")
        if rr.get("arm_id") != rec.get("arm_id") or _int(rr.get("attempt")) != _int(rec.get("attempt")) \
                or rr.get("input_pin") != rec.get("input_pin"):
            tool.append("RUN_RECORD_RECEIPT_CONTRADICTION")
        exp_cause = cause_from_status(status)
        if exp_cause is not None and rr.get("cause") != exp_cause:
            tool.append("RUN_RECORD_RECEIPT_CONTRADICTION")

    # 2. pre-sanitize non-finite records -> TECH-arm (the identity of a repeat)
    recs = [r for r in (rec.get("nonfinite_records") or []) if isinstance(r, dict)]
    if recs:
        first = sorted(recs, key=lambda r: (r.get("step") is None, _int(r.get("step")) or 0))[0]
        arm.append(f"NONFINITE:{first.get('site')}:{first.get('path')}")
    nfp = _nf_paths(rec)
    nf_top = {_top(p) for p in nfp}
    step_nf = [r for r in recs if r.get("site") == "step"]
    obs_nf = {str(r.get("path")) for r in recs if r.get("site") == "observer"}
    pinch_load_nf = any(r.get("path") == "j_bn" and r.get("phase") == "PINCH" for r in step_nf)
    dwell_load_nf = any(r.get("path") == "j_bn" and r.get("phase") == "DWELL" for r in step_nf)
    w_nf = any(r.get("path") in ("K_before", "K_after", "W_b", "w_blade", "j_bn", "j_bt") for r in step_nf)

    # 3. exception (attribution recorded with the receipt)
    if ex is not None:
        _add_class(classify_exception(ex), f"EXCEPTION:{ex.get('type')}:{ex.get('timing')}", tool, resource, arm)
    elif isinstance(status, str) and status.startswith("EXCEPTION:"):
        tool.append("EXCEPTION_RECORD_MISSING")

    # 4. observer counters (always: they are not derived from a cause)
    obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else None
    if obs is None:
        tool.append("OBSERVER_MISSING")
    else:
        me, ie, um = _int(obs.get("memory_errors")), _int(obs.get("internal_errors")), _int(obs.get("unmapped_calls"))
        if me is None or ie is None or um is None:
            tool.append("OBSERVER_COUNTERS_INVALID")
        if me:
            resource.append("OBSERVER_EXTRA_CALL_MEMORY_ERROR")
        if ie:
            tool.append("CROSSCHECK:observer_internal_errors")
        if um:
            tool.append("OBSERVER_unmapped_calls")

    if core is None:
        if ex is None and not (isinstance(status, str) and status.startswith("EXCEPTION:")):
            tool.append("CORE_RESULT_MISSING")
        return _finish(res, tool, resource, arm, fail, fail_gates, gates, compute_identity(rec))

    # 5. confirmed cause first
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
            early = status
        else:
            tool.append("DOMAIN_EXIT_INFO_INVALID")
            early = status
    else:
        tool.append(f"STATUS_NOT_IN_TABLE:{status}")
        early = "UNKNOWN"

    # derived (not compared): loads from non-finite load inputs, sums from non-finite step values
    derived: set[str] = set()
    for q in LOADS:
        if q in nf_top or f"loads_observed.{q}" in obs_nf:
            derived.add(f"{q}_bit_equal")
    if pinch_load_nf:
        derived.update({"P_bar_W_bit_equal", "P_bar_W_half_bit_equal", "P_bar_W_double_bit_equal", "I_pinch_bit_equal"})
    if dwell_load_nf:
        derived.add("P_dwell_bit_equal")
    if w_nf or "ledger_summary.sum_pos_blade" in nfp or "sum_pos_blade_observed" in obs_nf:
        derived.update({"sum_pos_blade_bit_equal", "positive_rows_totals"})
    if "ledger_summary.e_scale" in nfp or "e_scale_observed" in obs_nf:
        derived.add("e_scale_matches_ledger")
    if obs is not None:
        cc = crosscheck(rec, derived)
        for k, v in cc.items():
            if v is False:
                if k == "positive_rows_consistent":
                    probs = row_problems(obs, (rec.get("arm") or {}).get("phases") or [],
                                         skip_steps={int(r["step"]) for r in step_nf if _int(r.get("step")) is not None},
                                         skip_totals=("positive_rows_totals" in derived))
                    for p in probs:
                        tool.append(f"CROSSCHECK:positive_rows_consistent:{p}")
                else:
                    tool.append(f"CROSSCHECK:{k}")

    # 6. L-A and the frozen GL conditions (sum_pos_subproj == 0 replaced by L-A)
    ls = core.get("ledger_summary")
    nfp_ledger = {p for p in nfp if p.startswith("ledger_summary.")}
    la = la_a_check(ls, nonfinite_paths=nfp_ledger)
    for c in la["tech_reasons"]:
        tool.append(c)
    l_ok = True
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
    if obs is not None:
        nvb = _int(obs.get("n_viol_b"))
        if nvb is None:
            tool.append("LA_B_COUNTER_INVALID")
        elif nvb > 0:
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
            tops = set(fields)
            if tops & nf_top:
                continue
            if pinch_load_nf and tops & {"P_bar_W", "P_bar_W_half", "P_bar_W_double", "I_pinch"}:
                continue
            if dwell_load_nf and tops & {"P_dwell", "dwell_second_half_diag"}:
                continue
            if cls == _C_NONZERO:
                if _is_num(core.get(fields[0])):
                    continue
                tool.append(f"R2:{_norm_code(e)}")
            elif cls == _FAIL_L_IF_FINITE:
                if all(_fin(core.get(f)) is not None for f in fields if f in core):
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

def resolve_arm(attempt_results: list[dict[str, Any]]) -> dict[str, Any]:
    """Attempt limit (section 6-4): per pin at most two runs; same TECH-arm bits twice (same environment) = FAIL."""
    atts = sorted([a for a in attempt_results if isinstance(a, dict)], key=lambda a: _int(a.get("attempt")) or 0)
    if not atts:
        return {"class": CLASS_TECH_TOOL, "tech_reasons": ["ARM_ABSENT"], "next_action": "CLOSED_TECH_HOLD",
                "final_attempt": None, "n_attempts": 0, "deterministic_fail": False, "fail_gate": None,
                "fail_reasons": [], "receipt_sha256": None}
    pin = atts[-1].get("input_pin")
    group = [a for a in atts if a.get("input_pin") == pin]
    older = [a for a in atts if a.get("input_pin") != pin]
    base = {"n_attempts": len(atts), "older_pin_receipts": [a.get("receipt_sha256") for a in older],
            "deterministic_fail": False}

    def out(src: dict[str, Any], **kw: Any) -> dict[str, Any]:
        d = dict(src)
        d.update(base)
        d.update(kw)
        d.setdefault("final_attempt", src.get("attempt"))
        return d

    if len(group) > 2:
        return out(group[-1], **{"class": CLASS_TECH_TOOL, "tech_reasons": ["ATTEMPT_LIMIT_EXCEEDED"],
                                 "next_action": "CLOSED_TECH_HOLD"})
    a1 = group[0]
    if len(group) == 1:
        nxt = {CLASS_TECH_ARM: "RERUN_ONCE", CLASS_TECH_RESOURCE: "RERUN_ONCE", CLASS_TECH_TOOL: "FIX_TOOL_NEW_PIN"}.get(a1.get("class"))
        return out(a1, next_action=nxt)
    a2 = group[1]
    if a1.get("class") == CLASS_TECH_TOOL:
        return out(a2, **{"class": CLASS_TECH_TOOL, "tech_reasons": ["TECH_TOOL_RERUN_IN_SAME_PIN"],
                          "next_action": "FIX_TOOL_NEW_PIN"})
    if a1.get("class") not in (CLASS_TECH_ARM, CLASS_TECH_RESOURCE):
        return out(a2, **{"class": CLASS_TECH_TOOL, "tech_reasons": ["RERUN_WITHOUT_TECH"], "next_action": "CLOSED_TECH_HOLD"})
    if a2.get("class") in (CLASS_OK, CLASS_FAIL):
        return out(a2, next_action=None, first_attempt_receipt_sha256=a1.get("receipt_sha256"))
    same = (a1.get("class") == CLASS_TECH_ARM and a2.get("class") == CLASS_TECH_ARM and a1.get("identity") is not None
            and json.dumps(a1.get("identity"), sort_keys=True) == json.dumps(a2.get("identity"), sort_keys=True)
            and json.dumps(a1.get("env_key"), sort_keys=True) == json.dumps(a2.get("env_key"), sort_keys=True))
    if same:
        gate = a1.get("fail_gate") or identity_gate(a1.get("identity"))
        return out(a2, **{"class": CLASS_FAIL, "fail_gate": gate, "deterministic_fail": True,
                          "fail_reasons": ["DETERMINISTIC_TECH_ARM_REPEAT"], "next_action": None,
                          "first_attempt_receipt_sha256": a1.get("receipt_sha256")})
    return out(a2, **{"tech_reasons": [*(a2.get("tech_reasons") or []), "SECOND_ATTEMPT_TECH"], "next_action": "CLOSED_TECH_HOLD",
                      "first_attempt_receipt_sha256": a1.get("receipt_sha256")})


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
    counts = {aid: _attempts_in_pin(atts or [], p) for aid, atts in (arms_input or {}).items()}
    worst = max(counts.values()) if counts else 0
    allowed = bool(counts and worst <= 1)
    return {"allowed": allowed, "max_attempts_in_pin": worst,
            "reason": None if allowed else "AN_ARM_ALREADY_RAN_TWICE_IN_THIS_PIN (아홉 팔 환경 교체 불가 · 남은 TECH = 3B0_R3_TECH_HOLD)"}


def _arm_results(atts: list[dict[str, Any]], spec: dict[str, Any], accounting: Any) -> list[dict[str, Any]]:
    out = []
    for a in atts:
        r = classify_attempt(a.get("receipt"), a.get("run_record"), spec, accounting=accounting)
        r["receipt_sha256"] = a.get("receipt_sha256")
        dir_att = _int(a.get("attempt"))
        if dir_att is not None and r.get("attempt") is not None and dir_att != r["attempt"]:
            r = dict(r)
            r["tech_reasons"] = [*r["tech_reasons"], "ATTEMPT_FOLDER_MISMATCH"]
            r["tech_reasons_tool"] = [*r["tech_reasons_tool"], "ATTEMPT_FOLDER_MISMATCH"]
            r["class"] = CLASS_TECH_TOOL
        if r.get("attempt") is None:
            r["attempt"] = dir_att
        out.append(r)
    return out


def rerun_allowed(arms_input: dict[str, Any], arm_id: str, *, accounting: Any = None) -> dict[str, Any]:
    specs = spec_by_id()
    if arm_id not in specs:
        return {"allowed": False, "reason": "NOT_A_REGISTERED_ARM"}
    atts = (arms_input or {}).get(arm_id) or []
    if not atts:
        return {"allowed": False, "reason": "NO_FIRST_ATTEMPT"}
    fin = resolve_arm(_arm_results(atts, specs[arm_id], accounting))
    if fin.get("next_action") == "RERUN_ONCE":
        return {"allowed": True, "next_attempt": len(atts) + 1, "class": fin.get("class")}
    return {"allowed": False, "reason": f"NEXT_ACTION_{fin.get('next_action')}", "class": fin.get("class")}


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


def eval_ladder(x1: Any, x2: Any, x3: Any, *, r_min: float, r_max: float | None = None, ga_frac: float | None = None) -> dict[str, Any]:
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
    tps: dict[str, Any] = {}
    ok = True
    computable = True
    for q, b, f in rules["time_pairs"]:
        p = eval_time_pair(vals[b].get(q), vals[f].get(q))
        tps[f"{q}:{b}->{f}"] = p
        if not p.get("computable"):
            computable = computable and p.get("reason") == "ZERO_DENOMINATOR"
        ok = ok and bool(p.get("pass"))
    lads: dict[str, Any] = {}
    for lad in rules["ladders"]:
        x = [vals[a].get(lad["q"]) for a in lad["arms"]]
        e = eval_ladder(*x, r_min=lad["r_min"], r_max=lad["r_max"], ga_frac=lad["ga_frac"])
        lads[f"{lad['q']}:{'-'.join(lad['arms'])}"] = e
        ok = ok and bool(e.get("pass"))
    sc = None
    if rules.get("seed_contrast"):
        sc = _seed_contrast(vals)
        if not sc["computable"]:
            computable = False
        ok = ok and bool(sc.get("pass"))
    return {"pass": bool(ok), "computable": computable, "time_pairs": tps, "ladders": lads, "seed_contrast": sc}


def _verdict_from(l_ok: bool, neg_ok: bool, nonzero_ok: bool, c_ok: bool) -> str:
    return VERDICT_PASS if (l_ok and neg_ok and nonzero_ok and c_ok) else VERDICT_HOLD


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
    # S7: L-C (partial positive sum == 0) on the nine arms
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
        "seed_contrast_36c": {"values": {s: {q: vals[t].get(q) for q in ("P_bar_W", "P_dwell")}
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

def _tech_summary(per_arm: dict[str, Any], extra_reasons: list[str]) -> dict[str, Any]:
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
    return {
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


def _norm_reason(r: str) -> str:
    return re.sub(r"[-+]?\d+\.\d+(e[-+]?\d+)?", "#", str(r))


def evaluate_r3(arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any]:
    specs = arm_specs()
    inp = arms_input if isinstance(arms_input, dict) else {}
    per_arm: dict[str, dict[str, Any]] = {}
    finals: dict[str, dict[str, Any]] = {}
    extra: list[str] = []
    for sp in specs:
        atts = inp.get(sp["arm_id"]) or []
        if not atts:
            fin = resolve_arm([])
        else:
            fin = resolve_arm(_arm_results(atts, sp, accounting))
        fin["tag"] = sp["tag"]
        per_arm[sp["arm_id"]] = fin
        if atts:
            by_att = {(_int(a.get("attempt"))): a for a in atts}
            finals[sp["arm_id"]] = by_att.get(fin.get("final_attempt")) or atts[-1]
    unexpected = sorted(k for k in inp if k not in {sp["arm_id"] for sp in specs})
    if unexpected:
        extra.append("UNEXPECTED_ARM_FOLDER")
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
        return s3b._sanitize_json(_tech_summary(per_arm, extra))

    # values for C (final attempts, all OK or FAIL here)
    by_tag = {sp["tag"]: sp for sp in specs}
    vals: dict[str, dict[str, Any]] = {}
    l_c: dict[str, Any] = {}
    neg_ok = True
    nonzero_ok = True
    l_ok = True
    per_arm_report: dict[str, Any] = {}
    reasons: list[str] = []
    for tag, sp in by_tag.items():
        fin = per_arm[sp["arm_id"]]
        rec = (finals.get(sp["arm_id"]) or {}).get("receipt") or {}
        core = rec.get("core_result_raw") if isinstance(rec.get("core_result_raw"), dict) else {}
        vals[tag] = {q: core.get(q) for q in LOADS}
        ls = core.get("ledger_summary") if isinstance(core.get("ledger_summary"), dict) else {}
        l_c[tag] = bool(_fin(ls.get("sum_pos_subproj")) == 0.0)
        gates = fin.get("gates") or {}
        if fin.get("class") == CLASS_FAIL:
            g = fin.get("fail_gate")
            if fin.get("deterministic_fail"):
                if g == "NEG":
                    neg_ok = False
                elif g == "C":
                    nonzero_ok = False
                else:
                    l_ok = False
            for fr in fin.get("fail_reasons") or []:
                if fr.startswith("NONZERO_PINCH"):
                    nonzero_ok = False
                elif fr.startswith("NEG_"):
                    neg_ok = False
                elif not fr.startswith("DETERMINISTIC"):
                    l_ok = False
        if gates.get("L") is False:
            l_ok = False
        if tag in NEG_TAGS and gates.get("NEG") is not True and not fin.get("deterministic_fail"):
            neg_ok = False
        if gates.get("C_nonzero") is False:
            nonzero_ok = False
        obs = rec.get("observer") if isinstance(rec.get("observer"), dict) else {}
        per_arm_report[tag] = {
            "pinched_disk_ids_dwell_end": core.get("pinched_disk_ids_dwell_end"),
            "ke_over_e_tot_dwell_last_step_start": obs.get("ke_over_e_tot_dwell_last_step_start"),
            "ke_over_e_tot_release_start": core.get("ke_over_e_tot_release_start"),
            "dwell_series": obs.get("dwell_series"),
            "blade_positive_work_by_phase": obs.get("per_phase"),
            "la": judge_la(rec) if rec else None,
        }
    c_eval = c_rules_eval(vals, RULES_REGISTERED)
    c_ok = bool(nonzero_ok and c_eval["pass"])
    gates_out = {"G3B0-R3-L": bool(l_ok), "G3B0-R3-NEG": bool(neg_ok), "G3B0-R3-C": c_ok}
    verdict = VERDICT_PASS if all(gates_out.values()) else VERDICT_HOLD
    if not l_ok:
        reasons.append("GATE_FAIL_L")
    if not neg_ok:
        reasons.append("GATE_FAIL_NEG")
    if not c_ok:
        reasons.append("GATE_FAIL_C")
    ctx = {"values": vals, "l_ok": l_ok, "neg_ok": neg_ok, "nonzero_ok": nonzero_ok,
           "l_c_ok": {"all": all(l_c.values()), "per_arm": l_c}, "per_arm_report": per_arm_report}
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
                       "attempts": f.get("n_attempts")} for aid, f in per_arm.items()},
        "details": {
            "L": {tag: {"class": per_arm[by_tag[tag]["arm_id"]].get("class"), "gate_L": (per_arm[by_tag[tag]["arm_id"]].get("gates") or {}).get("L")}
                  for tag in by_tag},
            "NEG": {tag: (per_arm[by_tag[tag]["arm_id"]].get("gates") or {}).get("NEG") for tag in NEG_TAGS},
            "C": {"nonzero_ok": nonzero_ok, "time_pairs": c_eval["time_pairs"],
                  "ladders": {"P_bar_W": c_eval["ladders"]["P_bar_W:R2-R3-R9"], "P_dwell": c_eval["ladders"]["P_dwell:R1-R2-R3"]}},
        },
        "replay": replay,
    }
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


def load_accounting(out_dir: Path) -> dict[str, str]:
    p = Path(out_dir) / ACCOUNTING_NAME
    acc: dict[str, str] = {}
    if p.is_file():
        for ln in p.read_text(encoding="utf-8", errors="replace").splitlines():
            parts = ln.split()
            if len(parts) == 2 and parts[0].isdigit() and re.fullmatch(r"[A-Z_]+", parts[1]):
                acc[parts[0]] = parts[1]
    return acc


def load_out(out_dir: Path) -> dict[str, Any]:
    res: dict[str, Any] = {}
    d = Path(out_dir)
    if not d.is_dir():
        return res
    for arm_dir in sorted(p for p in d.iterdir() if p.is_dir() and not p.name.startswith(".")):
        atts = []
        for at in sorted(arm_dir.iterdir(), key=lambda q: q.name):
            m = ATTEMPT_DIR_RE.match(at.name) if at.is_dir() else None
            if not m:
                continue
            ent: dict[str, Any] = {"attempt": int(m.group(1)), "receipt": None, "run_record": None, "receipt_sha256": None}
            rp = at / RECEIPT_NAME
            if rp.is_file():
                ent["receipt_sha256"] = _sha256_file(rp)
                try:
                    ent["receipt"] = _load_json_strict(rp)
                except Exception:  # noqa: BLE001 - unreadable receipt = TECH-tool in the classifier
                    ent["receipt"] = "UNREADABLE"
            qp = at / RUN_RECORD_NAME
            if qp.is_file():
                try:
                    ent["run_record"] = _load_json_strict(qp)
                except Exception:  # noqa: BLE001
                    ent["run_record"] = None
            atts.append(ent)
        atts.sort(key=lambda e: e["attempt"])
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


def verify_summary(summary: Any, arms_input: dict[str, Any], *, accounting: Any = None) -> dict[str, Any]:
    if not isinstance(summary, dict):
        return {"pass": False, "errors": ["summary_not_a_dict"]}
    ev = json.loads(json.dumps(evaluate_r3(arms_input, accounting=accounting), ensure_ascii=False, allow_nan=False))
    errs = [f"summary_field:{k}" for k, v in ev.items()
            if json.loads(json.dumps(s3b._sanitize_json(summary.get(k)), ensure_ascii=False, allow_nan=False)) != v]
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


def read_probe(path: Path) -> str:
    """The decision only if the stored probes reproduce it under the fixed rule; else FAIL."""
    try:
        d = _load_json_strict(Path(path))
    except Exception:  # noqa: BLE001
        return "FAIL"
    if not isinstance(d, dict) or d.get("schema") != PROBE_SCHEMA:
        return "FAIL"
    try:
        again = prelaunch_rule(d.get("probe36"), d.get("probe48"), workers=int(d.get("workers")),
                               slurm_mem_gb=float(d.get("slurm_mem_gb")), steps=int(d.get("steps")))
    except Exception:  # noqa: BLE001
        return "FAIL"
    dec = again.get("decision")
    if dec != d.get("decision") or dec not in ("LAUNCH_OK", "LAUNCH_BLOCKED"):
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
    out_dir = Path(out_dir)
    run_dir = Path(run_dir)
    inp = load_out(out_dir)
    specs = arm_specs()
    summary_p = out_dir / SUMMARY_NAME
    files: list[tuple[str, Path]] = []
    present = 0
    for sp in specs:
        arm_dir = out_dir / sp["arm_id"]
        found = False
        for ent in inp.get(sp["arm_id"], []):
            for name in (RECEIPT_NAME, RUN_RECORD_NAME):
                p = arm_dir / f"attempt_{ent['attempt']}" / name
                if p.is_file():
                    files.append((f"{sp['arm_id']}/attempt_{ent['attempt']}/{name}", p))
                    found = found or name == RECEIPT_NAME
        present += int(found)
    if not partial:
        errs: list[str] = []
        for sp in specs:
            atts = inp.get(sp["arm_id"]) or []
            if not atts or not all(isinstance(a.get("receipt"), dict) and isinstance(a.get("run_record"), dict) for a in atts):
                errs.append(f"incomplete:{sp['arm_id']}")
        if not summary_p.is_file():
            errs.append("summary_missing")
        else:
            try:
                vs = verify_summary(_load_json_strict(summary_p), inp, accounting=load_accounting(out_dir))
                errs.extend(vs["errors"][:6])
            except Exception as exc:  # noqa: BLE001
                errs.append(f"summary_unreadable:{type(exc).__name__}")
        if errs:
            return 2, "STOP bundle content validation failed (" + "; ".join(errs[:6]) + ") - use bundle-partial for recovery"
    if summary_p.is_file():
        files.append((SUMMARY_NAME, summary_p))
    for extra_name, src in ((ACCOUNTING_NAME, out_dir / ACCOUNTING_NAME), (PROBE_NAME, run_dir / PROBE_NAME)):
        if src.is_file():
            files.append((extra_name, src))
    stage = Path(tempfile.mkdtemp(prefix=".s3r3_bundle_stage_", dir=str(run_dir)))
    try:
        rels: list[str] = []
        for rel, src in files:
            tgt = stage / rel
            tgt.parent.mkdir(parents=True, exist_ok=True)
            tgt.write_bytes(src.read_bytes())
            rels.append(rel)
        env = env_record()
        env_host = {
            "label": cm.LABEL,
            "physics_result": False,
            "bundle_class": "partial_or_unverified" if partial else "verified_complete",
            "arms_found": present,
            "arms_expected": len(specs),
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
        if sorted(regs) != all_files or regs["SHA256SUMS.txt"].decode("utf-8") != sums:
            raise RuntimeError("archive verification failed")
        digest = _sha256_file(dest)
        tag = "BUNDLED_PARTIAL" if partial else "BUNDLED"
        cls = "partial_or_unverified" if partial else "verified_complete"
        return 0, f"{tag} file={Path(dest).name} class={cls} arms={present}/{len(specs)} sha256={digest}"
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


def _run_one_worker(task: tuple[dict[str, Any], str, int, str | None]) -> tuple[str, str]:
    spec, out_s, attempt, env_reason = task
    for k in cm.THREAD_ENV_KEYS:
        os.environ[k] = "1"
    aid = str(spec["arm_id"])
    at_dir = Path(out_s) / aid / f"attempt_{int(attempt)}"
    if at_dir.exists():
        print(f"[REFUSE] {aid} attempt={attempt} folder exists (attempts are never overwritten)", flush=True)
        return aid, "REFUSED_EXISTS"
    at_dir.mkdir(parents=True)
    key = env_key(env_record())
    pin = code_pin()
    job = os.environ.get("SLURM_JOB_ID")
    _atomic_write_json(at_dir / RUN_RECORD_NAME, build_run_record(aid, attempt=attempt, cause="STARTED", env_key=key,
                                                                  input_pin=pin, job_id=job, env_change_reason=env_reason))
    with contextlib.suppress(ValueError):
        signal.signal(signal.SIGTERM, _raise_term)
    print(f"[START] {aid} attempt={attempt} cells={spec['cells']} seed={spec['seed']} nu={spec['nu_exact']} steps={spec['planned_steps']}", flush=True)
    rec: dict[str, Any] | None = None
    cause = "EXCEPTION"
    exc_rec = None
    try:
        eng = cm.load_engine(REPO)
        rec = run_r3_arm(eng, spec, attempt=attempt)
        cause = cause_from_status(rec.get("status")) or "EXCEPTION"
        exc_rec = rec.get("exception")
    except TerminationSignal as exc:
        cause = "SIGNAL"
        exc_rec = attribute_exception(exc, core_returned=False)
    except MemoryError:
        cause = "MEMORY"
        exc_rec = {"type": "MemoryError", "first_repo_module": None, "timing": None}
    except Exception as exc:  # noqa: BLE001 - recorded as a tool-side exception
        cause = "EXCEPTION"
        exc_rec = attribute_exception(exc, core_returned=False)
        rec = build_receipt(spec, None, None, attempt=attempt, env=env_record(), code=code_sha256_record(),
                            nonfinite_records=[], exception=exc_rec, smoke=False)
    if rec is not None:
        _atomic_write_json(at_dir / RECEIPT_NAME, rec)
    _atomic_write_json(at_dir / RUN_RECORD_NAME, build_run_record(aid, attempt=attempt, cause=cause, env_key=key, input_pin=pin,
                                                                  exception=exc_rec, job_id=job, env_change_reason=env_reason))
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
    env = env_record()
    ok = not errs
    return (0 if ok else 2), s3b._sanitize_json({
        **LABELS,
        "status": "CHECK_R3_OK" if ok else "CHECK_R3_FAIL",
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
    ap.add_argument("--dry-bench-steps", type=int, default=PROBE_STEPS_DEFAULT, help="steps per probe")
    ap.add_argument("--read-probe", type=Path, default=None, help="print the probe decision if it reproduces")
    ap.add_argument("--run", action="store_true", help="run registered arms (first-author launch approval required)")
    ap.add_argument("--arms", type=str, default="all", help="'all' or comma-separated arm ids")
    ap.add_argument("--attempt", type=int, default=1, help="attempt number (1 = first run, 2 = the single rerun)")
    ap.add_argument("--env-change-reason", type=str, default=None, help="written before opening values (environment change)")
    ap.add_argument("--evaluate-only", action="store_true", help="print the evaluation of --out")
    ap.add_argument("--verify-out", action="store_true", help="verify receipts and summary in --out")
    ap.add_argument("--rerun-check", action="store_true", help="is a single rerun of --arm allowed (evaluator decides)")
    ap.add_argument("--env-change-check", action="store_true", help="is a nine-arm environment-change rerun allowed")
    ap.add_argument("--arm", type=str, default=None, help="arm id for --rerun-check")
    ap.add_argument("--make-bundle", action="store_true", help="build the return archive (use --partial for recovery)")
    ap.add_argument("--partial", action="store_true", help="partial recovery archive")
    ap.add_argument("--hygiene-scan", type=Path, default=None, help="scan a folder for identity or address text")
    ap.add_argument("--out", type=Path, default=None, help="output folder (receipts) or output file (reports)")
    ap.add_argument("--run-dir", type=Path, default=None, help="stage folder (bundle)")
    ap.add_argument("--dest", type=Path, default=None, help="archive path (bundle)")
    ap.add_argument("--workers", type=int, default=R3_WORKERS, help="worker processes (one arm each)")
    ap.add_argument("--limit-s", type=float, default=DEFAULT_LIMIT_S, help="per-arm wall limit in seconds")
    ap.add_argument("--slurm-mem-gb", type=float, default=32.0, help="job memory for the probe memory rule")
    ap.add_argument("--extra-path", action="append", default=[], help="extra path text that must not appear (bundle)")
    ap.add_argument("--denylist", type=str, default=None, help="external deny-list file (outside the repository)")
    a = ap.parse_args(argv)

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
        res = run_dry_bench(a.dry_bench_steps, workers=a.workers, slurm_mem_gb=a.slurm_mem_gb)
        _atomic_write_json(a.out, res)
        print(f"PROBE decision={res['decision']} errors={len(res.get('errors') or [])}", flush=True)
        return 0 if res["decision"] in ("LAUNCH_OK", "LAUNCH_BLOCKED") else 2
    if a.read_probe is not None:
        dec = read_probe(a.read_probe)
        print(dec)
        return 0 if dec in ("LAUNCH_OK", "LAUNCH_BLOCKED") else 2
    if a.hygiene_scan is not None:
        res = hygiene_scan_dir(a.hygiene_scan, identity=runtime_identity(extra_paths=a.extra_path), deny_tokens=_deny_tokens_from(a.denylist))
        print(json.dumps(res, indent=2))
        return 0 if res["pass"] else 2

    if a.out is None:
        raise SystemExit("ERROR: --run / --evaluate-only / --verify-out / --rerun-check / --make-bundle need --out")
    if a.evaluate_only:
        print(json.dumps(evaluate_r3(load_out(a.out), accounting=load_accounting(a.out)), indent=2, ensure_ascii=False))
        return 0
    if a.verify_out:
        inp = load_out(a.out)
        errs: list[str] = []
        for sp in arm_specs():
            for ent in inp.get(sp["arm_id"], []) or [None]:
                if ent is None:
                    errs.append(f"{sp['arm_id']}:absent")
                    continue
                r = classify_attempt(ent.get("receipt"), ent.get("run_record"), sp, accounting=load_accounting(a.out))
                if r["tech_reasons_tool"]:
                    errs.append(f"{sp['arm_id']}:attempt_{ent.get('attempt')}:{','.join(r['tech_reasons_tool'][:3])}")
        sp_p = Path(a.out) / SUMMARY_NAME
        if sp_p.is_file():
            errs.extend(verify_summary(_load_json_strict(sp_p), inp, accounting=load_accounting(a.out))["errors"])
        else:
            errs.append("summary_missing")
        print(json.dumps({"pass": not errs, "errors": [_norm_reason(e) for e in errs[:20]]}, indent=2))
        return 0 if not errs else 2
    if a.rerun_check:
        res = rerun_allowed(load_out(a.out), str(a.arm or ""), accounting=load_accounting(a.out))
        if res.get("allowed"):
            print(f"RERUN_ALLOWED attempt={res['next_attempt']}")
            return 0
        print(f"RERUN_REFUSED reason={res.get('reason')}")
        return 2
    if a.env_change_check:
        res = plan_env_change_rerun(load_out(a.out))
        print(f"ENV_CHANGE_{'ALLOWED' if res['allowed'] else 'REFUSED'} max_attempts_in_pin={res['max_attempts_in_pin']}")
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
        raise SystemExit("ERROR: pass one of --plan --check --geom-check --dry-bench --run --evaluate-only --verify-out --make-bundle")

    ok, errs = verify_frozen_pins(REPO)
    if not ok:
        print(f"STOP TECH_HOLD frozen pins: {len(errs)} error(s)", file=sys.stderr)
        return 2
    if int(a.attempt) not in (1, 2):
        print("STOP attempt must be 1 or 2 (attempt limit per pin)", file=sys.stderr)
        return 2
    all_specs = arm_specs(limit_s=a.limit_s)
    if a.arms == "all":
        specs = all_specs
    else:
        want = [s.strip() for s in a.arms.split(",") if s.strip()]
        by_id = {sp["arm_id"]: sp for sp in all_specs}
        if not want or any(w not in by_id for w in want):
            print("STOP --arms lists an id outside the registration", file=sys.stderr)
            return 2
        specs = [by_id[w] for w in want]
    specs = sorted(specs, key=_arm_order_cost, reverse=True)
    a.out.mkdir(parents=True, exist_ok=True)
    t0 = time.perf_counter()
    tasks = [(sp, str(a.out), int(a.attempt), a.env_change_reason) for sp in specs]
    w = max(1, min(int(a.workers), len(tasks)))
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
