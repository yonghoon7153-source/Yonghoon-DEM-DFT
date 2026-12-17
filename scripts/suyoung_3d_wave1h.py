#!/usr/bin/env python3
"""Suyoung 3D Wave 1H tooling (v0.8): Model 3 12c <-> 14c refinement on two seeds (s101, s202).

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

v0.3 (after launch, before any 14c result; two-window narrow recheck W1H-FIX-RECHECK-1215, registration section 8-A):
thresholds, the tau2_geom16 definition, the verdict table and the priority are still unchanged.  Added (all TECH_ERROR
or output form only):
  - F1 stored-digit exactness before the interval rule: on percolating converged rows tau2 / phi / sigma must be
    exactly the producer's 4 / 5 / 6 stored digits (Fraction(str(v)) * 10^d integral; no rounding, no phi / sigma
    stand-in; Codex HF-P101)
  - F2 one window for a 14c arm: state file full-precision ends = t16 window ends = w1h_window ends (exact), the
    receipt floor_plane_box = registered k_exp / nx (6-digit receipt tolerance) (Codex HF-P102, agy W1HFX-P2-03)
  - F3 published reasons = fixed codes from the allowlist WAVE1H_REASON_SCOPES / WAVE1H_REASON_CODES; on TECH_ERROR the
    public eval record carries no comparison number and no mech / transport reason; RUN_TAU2_16 / EVAL_W1H consoles
    and <out>.refused.json are codes only; raw texts and numbers go to <record>.detail.json, which sits inside the
    section 8-A A-1 viewing boundary (Codex HF-P201, agy W1HFX-P2-02, SELF-240)
  - F4 an adopted tool set (API or CLI) must name the 5 manifest code files with hex hashes and the registered Wave 1G
    / producer pins (agy W1HFX-P2-01)
  - F5 hygiene: CR / BOM in .out / .err bodies, an unreadable archive = violation codes, not an exception (agy P2-04)
  - F6 receipt grid[2] = registered height (12c 232, 14c 269); load_target_nz_expected, voxel_load.tau_grid and the
    provenance bytes_after are required (agy W1HFX-P3-01)
  - F7 this-run binding: RUN_TAU2_16 stamps its result with --run-id and the tool sha; EVAL_W1H --run-id accepts only
    inputs with that stamp and refuses a refusal record lying beside an input (Codex H-P201 residual)

v0.4 (after launch, before any 14c result; two-window narrow recheck W1H-FIX2-RECHECK-1216, registration section 8-A
A-7): thresholds, the tau2_geom16 definition, the verdict table and the priority are still unchanged.  Added (all
TECH_ERROR or output form only):
  - G1 stored digits read before any float: EVAL_W1H reads every JSON input once and parses the same text twice - the
    float object every check uses and a decimal twin (parse_float=Decimal) - and applies the 4 / 5 / 6 digit rule to the
    twin's percolating converged rows (t16 offsets, receipt voxel_load), so a source token such as 4.5899999999999998
    that the float reader turns into 4.59 is refused and that file goes no further; a token the decimal reader cannot
    hold is refused; the Python API reads Decimal values by their own digits (a str or Fraction is not a stored
    number) and only rows that pass reach the transport arithmetic (Codex H2F-P101)
  - G2 an output write failure (published record, detail record, console) ends at the outermost level with one fixed
    code record (status OUTPUT_WRITE_FAILED, rc 2), nothing on stderr; EVAL_W1H writes its detail record before the
    published one (Codex H2F-P201)
  - G3 an adopted tool set given to the API must name the running tool file's sha256, as the manifest check does for
    the CLI (agy W1HFX2-P2-01)
  - G4 the 14c t16 w1h_window record must name the registered window rule (agy W1HFX2-P3-01)

v0.5 (after launch, before any 14c result; two-window narrow recheck W1H-V04-RECHECK-1216, registration section 8-A
A-8): thresholds, the tau2_geom16 definition, the verdict table and the priority are still unchanged.  Added (all
TECH_ERROR or output form only):
  - FIX-1 every number of every JSON input is read from its source text before any float: it must be the shortest
    float64 text of the float it becomes (trailing zeros and exponent spellings are the same value) - a non-zero token
    that becomes +-0.0 = raw_number_underflow, a value beyond float64 = raw_number_out_of_range, any other difference
    (an integer float64 cannot hold included) = raw_number_not_float64 - and the nine registered gate fields the locked
    producer rounds (WAVE1H_GATE_STORAGE_DIGITS: Phi and pressures 5, f_AM 4, KE 6, W_ext 8) carry at most those digits
    (raw_storage_off_precision:<field>); the transport rows keep the v0.4 rule.  CLI: a failing file is refused (no
    number made from it).  API: Decimal / int values take the same rule, a Fraction is raw_number_type, a float is read
    by its shortest repr for the stored digits; a failing record pair goes no further, and the 12c binding reads its two
    t16 the same way (Codex H4-P101, agy W1HV04-P2-01)
  - FIX-2 an output path without a file name ('.', '/', '', '..') is refused before any path is made from it
    (output_write_failed:output_path_without_name, rc 2, nothing written); after a failed console write every stream
    that failed (stdout; stderr too when it shares a broken pipe) is pointed at the null device, so the interpreter's
    final flush cannot fail again (rc 2, not 120); an input path without a name is a missing input (Codex H4-P201, agy
    W1HV04-P2-02)
  - FIX-3 the argument parsers are built with colour off where argparse has the switch (Python 3.14 asks the console
    about colour whenever it builds a help formatter), and a failure while the parser is built or reads the arguments
    ends in the fixed-code record too (agy W1HV04-P2-03)
  - FIX-4 the detail record writes a Decimal as its own text (agy W1HV04-P3-01); a 12c recompute that carries a
    w1h_window record must name the registered rule (agy W1HV04-P3-02)

v0.6 (after launch, before any 14c result; two-window narrow recheck W1H-V05-RECHECK-1216, registration section 8-A
A-9): thresholds, the tau2_geom16 definition, the verdict table and the priority are still unchanged.  Added (all
TECH_ERROR or output form only):
  - FIX-1 a JSON integer takes the rule of the other spellings: its value must be the shortest float64 text of the
    float it becomes (v0.5 compared it with the float's exact binary value, so 1000000000000000100 was refused as an
    integer and passed as '1000000000000000100.0', 1000000000000000128 the other way round); integers below 2**53 are
    unchanged, the integer format checks of identity / count fields are kept (Codex H5-P101)
  - FIX-2 the value types of an evaluator record are named: dict / list / tuple, str, bool, None and the numbers
    Decimal, int, float of exactly those types, and NumPy float64 when its text (str) is its value; any other value (an
    extended-precision or other NumPy scalar, an array of any shape, Fraction, complex, bytes, a set, a subclass of
    Decimal / int / float ...) is raw_number_type before any float is made of it - the stored-digit checks and the
    frozen exact arithmetic (str of a row value) then read one number (Codex H5-P102)
  - FIX-3 the output name is read from the command-line text before it becomes a path: a text that ends in a path
    separator or whose last part is '', '.' or '..' ('marker/.', 'marker/') is output_path_without_name (Codex H5-P201)
  - FIX-4 the argument parsers write their help, usage and error texts and flush at once; a write that fails is the
    fixed-code record (step CLI, rc 2) instead of a swallowed error or the interpreter's exit-time flush failure
    (Codex H5-P202, agy W1HV05-P3-01)
  - FIX-5 the help formatter takes colour off itself where the running argparse formatter has the switch: Python 3.14
    builds formatters as formatter_class(prog=...) and the formatter's own default (colour on) asks the console in its
    __init__, which ArgumentParser(color=False) does not reach (agy W1HV05-P2-01)

v0.7 (after launch, before any 14c result; narrow recheck W1H-V06-RECHECK-1216 - Codex HOLD, agy GO - registration
section 8-A A-10): thresholds, the tau2_geom16 definition, the verdict table and the priority are still unchanged.
Added (all TECH_ERROR or output form only):
  - FIX-1 every value of an API record is read by type() before any container is walked: dict / list / tuple of exactly
    those types are walked, None / bool / str (a str subclass included) are text, Decimal / int / float of exactly those
    types and NumPy float64 whose text is its value are numbers; anything else - a tuple, list or dict subclass (a
    NamedTuple that gives float() a number), an object whose own __class__ claims a named type - is raw_number_type and
    the pair goes no further (v0.6 walked a tuple subclass as a container and the frozen checks read it as a number:
    GO / GO on a negative KE, the exact transport tie turned) (Codex H6-P101)
  - FIX-2 a refused value is read no further: the stored-digit checks read the kind by type() first (no float() of a
    refused value - v0.6 called float() on it and raised OverflowError on an object array), the completion class reads
    an arm only where the fields it reads are of the named types (else TECH_ERROR without the classifier; a failing
    classifier is TECH_ERROR), the report-only unload status and the cross-seed checks skip refused values, a dict key
    that is not exactly a str and a container inside itself are raw_number_type, and a pair whose frozen checks raise
    anyway (a text subclass's own __eq__) is TECH_ERROR (unhandled_eval_exception), so the API returns a record for a
    record of any shape (Codex H6-P201, agy W1HV06-P3-01)
  - FIX-3 the standard stream whose write failed first travels with the failure and is silenced as well: a usage error
    whose stderr pipe has lost its reader ends with exit status 2, not 120 (Codex H6-P202, agy W1HV06-P2-01)
  - FIX-5 a standard stream closed before the start (sys.stdout / sys.stderr None) takes no text: help, usage and
    error texts go to their own stream only, and when it is closed the result is the fixed-code record (step CLI, rc 2)
    on the other stream, alone; argparse's usage line no longer goes to stdout when stderr is closed (agy W1HV06-P2-02)

v0.8 (narrow recheck W1H-V07-RECHECK-1216: Codex HOLD on the direct Python API only - registration section 8-A A-11):
the CLI path, thresholds, the tau2_geom16 definition, the verdict table, the priority and the registered plan (plan
sha256 unchanged: the plan still names v0.7, WAVE1H_PLAN_TOOL_VERSION) are unchanged.  v0.8 is not the tool of the
pending evaluation (that stays the A-10 v0.7 CLI run).  Changed (the two Python API entries only):
  - FIX-1 evaluate_w1h_refine_12c_14c and check_reuse_binding_w1h read every record through one plain copy made by
    type() alone at their entry (_normalized_record_w1h): exact dict / list / tuple are looked into, a str subclass
    becomes its plain text (no method of its own called), everything else stays as given for the v0.7 walk.  Every
    later check and reader - the isinstance() sites, the integer checks before the frozen checks, the completion class
    of the returned record - reads that copy.  v0.7 read a str subclass as text in the walk (type()) but as a dict or
    an int where the checks after it asked isinstance(), which the subclass answers through its own __class__: a record
    given as such a text carried a negative KE to GO / GO, a 12c recompute whose C1R record was such a text was bound
    OK, int() of a text '0.9' counted as 0 (Codex H7-P101).  A JSON record (the CLI) holds no str subclass and comes
    back as the same object.
  - FIX-2 the top level is read by type() first (no __class__ lookup: a value that is no dict is invalid_receipt_type /
    sealed_t16_invalid / recomputed_t16_missing_or_invalid); the report-only unload classifier is given a plain dict or
    None only, and a frozen check that raises there anyway makes that arm's pair TECH_ERROR (unhandled_eval_exception,
    as the CLI) with a record returned (Codex H7-P201: voxel_unload given as a text whose __class__ says dict raised
    AttributeError outside every net)
  - DOC-1 the walk's cost (proportional to the record with its shared parts unfolded plus the total length of the path
    texts it writes - not to the number of distinct objects; Codex H7-P302) and the console support range (buffered
    output and blocking pipes, files and terminals: a write failure is the fixed-code record, rc 2; with python -u on a
    full non-blocking pipe whose reader is still open, help and --check-w1h can end rc 0 with no bytes written and a
    usage error rc 2 with no record - a caller also checks that a complete JSON record arrived; Codex H7-P301)
"""
from __future__ import annotations

import argparse
import copy
from decimal import Decimal
from fractions import Fraction
import hashlib
import inspect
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
WAVE1H_TOOL_VERSION = "v0.8"
WAVE1H_PLAN_SCHEMA = "suyoung3d_wave1h_plan_v0_7"
#: v0.8 changes the two Python API entries only (registration section 8-A A-11): the registered plan stays the v0.7
#: plan, so the plan names its own tool version and --check-w1h prints the v0.7 plan sha256.
WAVE1H_PLAN_TOOL_VERSION = "v0.7"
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
#: v0.3 (agy W1HFX-P3-01): registered solver grid height grid[2] (registration section 2-1: 12c [240, 240, 232] = the
#: real Wave 1G Stage 1 receipts, 14c [280, 280, 269] = the locked producer's own initial state, both seeds; heavy test).
WAVE1H_REGISTERED_GRID_Z: dict[int, int] = {12: 232, 14: 269}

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

#: Producer storage digits (locked producer compute_voxel_metrics_and_tau2, the writer of every t16 row and of
#: voxel_load: phi_se_voxel round 5, sigma_se_rel_fv round 6, tau2_bulk_fv round 4; pinned by test_39 on the producer).
_STORAGE_DIGITS: dict[str, int] = {"phi_se_voxel": 5, "sigma_se_rel_fv": 6, "tau2_bulk_fv": 4}
#: Half a unit of the last stored digit (the v0.2 interval rule; unchanged values).
_STORAGE_HALF_UNIT: dict[str, Fraction] = {k: Fraction(5, 10 ** (d + 1)) for k, d in _STORAGE_DIGITS.items()}
#: tau2 = round(fl(phi / sigma), 4): the float division adds at most 2^-53 relative; 1e-12 relative covers it.
_STORAGE_DIV_SLACK = Fraction(1, 10 ** 12)

#: v0.5 (Codex H4-P101, agy W1HV04-P2-01; ledger W1HHC-P101, W1HHA-P201): stored digits of the registered gate fields
#: outside the transport rows (WAVE1H_REQUIRED_GATE_FIELDS) that the locked producer rounds when it writes the receipt
#: (scripts/suyoung_3d_am_benchmark.py: phi_deformed_j_load / p_*_at_target_gpa round 5 and f_am_top_hold_end round 4 at
#: lines 5266-5274, w_ext_load round 8 and ke_*_over_wext_target round 6 at 5294-5296, p_*_hold_last25_gpa round 5 at
#: 5349-5350).  target_gpa is written as given (float(target_gpa)) and takes the general rule only.
WAVE1H_GATE_STORAGE_DIGITS: dict[str, int] = {
    "phi_deformed_j_load": 5,
    "f_am_top_hold_end": 4,
    "p_top_at_target_gpa": 5,
    "p_bot_at_target_gpa": 5,
    "p_top_hold_last25_gpa": 5,
    "p_bot_hold_last25_gpa": 5,
    "ke_am_over_wext_target": 6,
    "ke_se_over_wext_target": 6,
    "w_ext_load": 8,
}

#: v0.3 (Codex H-P201 residual): one run id per CPU run, given to every RUN_TAU2_16 and to EVAL_W1H (no path, no space,
#: no colon; 3-64 characters).
WAVE1H_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{2,63}$")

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


class _JsonDecimalOutOfRange(ValueError):
    pass


def _json_decimal_token(token: str) -> Decimal:
    """v0.4 decimal twin of a JSON float token: the source text's own digits (Decimal(str) is exact, no context
    rounding).  A token whose exponent lies beyond the Decimal range (the float reader made 0.0 of it) is refused."""
    try:
        d = Decimal(token)
    except ArithmeticError:  # decimal.InvalidOperation
        raise _JsonDecimalOutOfRange("json_decimal_out_of_range") from None
    if not d.is_finite():
        raise _NonFiniteJson("json_nonfinite_value")
    return d


def _read_json_text_w1h(path: Path) -> tuple[str | None, str | None]:
    p = Path(path)
    try:
        if not p.is_file():
            return None, "file_missing"
        raw = p.read_bytes()
    except OSError:
        return None, "file_unreadable"
    try:
        return raw.decode("utf-8"), None
    except UnicodeDecodeError:
        return None, "json_not_utf8"


def _parse_json_strict_w1h(text: str, *, parse_float: Any) -> tuple[Any, str | None]:
    try:
        obj = json.loads(text, object_pairs_hook=_json_pairs_no_duplicates,
                         parse_float=parse_float, parse_constant=_json_reject_constant)
    except _DuplicateJsonKey:
        return None, "json_duplicate_key"
    except _NonFiniteJson:
        return None, "json_nonfinite_value"
    except _JsonDecimalOutOfRange:
        return None, "json_decimal_out_of_range"
    except RecursionError:
        return None, "json_too_deep"
    except ValueError:
        return None, "json_decode_error"
    return obj, None


def load_json_strict_w1h(path: Path) -> tuple[Any, str | None]:
    """Strict JSON entry (Codex H-P102): duplicate keys at any depth, NaN / Infinity, undecodable text -> a code.

    Returns (object, None) or (None, code).  The frozen Wave 1G loader keeps the last duplicate silently, so the order
    of two equal keys could pick the verdict; every Wave 1H input goes through this loader instead."""
    text, err = _read_json_text_w1h(path)
    if err is not None:
        return None, err
    return _parse_json_strict_w1h(text, parse_float=_json_finite_float)


def load_json_strict_twin_w1h(path: Path) -> tuple[Any, Any, str | None]:
    """v0.4 (Codex H2F-P101): one read of the bytes, two parses of the same text - the float object every check uses
    (exactly what load_json_strict_w1h returns) and its decimal twin (parse_float -> Decimal: each number with the
    digits of its JSON source text) for the stored-digit rule.  Returns (object, twin, None) or (None, None, code);
    json_decimal_out_of_range = a token the float reader accepted that the decimal reader cannot hold."""
    text, err = _read_json_text_w1h(path)
    if err is not None:
        return None, None, err
    obj, err = _parse_json_strict_w1h(text, parse_float=_json_finite_float)
    if err is not None:
        return None, None, err
    twin, err = _parse_json_strict_w1h(text, parse_float=_json_decimal_token)
    if err is not None:
        return None, None, err
    return obj, twin, None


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


def _decimal_places_w1h(d: Decimal) -> int | None:
    """Digits after the point of a finite Decimal, trailing zeros not counted (4.5900 and 459e-2 read 2); None for NaN /
    Infinity.  Read from the coefficient tuple: no context rounding and no 10^exponent arithmetic (a huge exponent stays
    cheap)."""
    if not d.is_finite():
        return None
    _sign, digits, exp = d.as_tuple()
    n_zero = 0
    for dig in reversed(digits):
        if dig != 0:
            break
        n_zero += 1
    if n_zero == len(digits):
        return 0
    return max(0, -(int(exp) + n_zero))


def _plain_dict_w1h(x: Any) -> bool:
    """v0.7 FIX-2: a dict of exactly that type whose keys are all exactly str (what a JSON object becomes).  Looking a
    key up in it runs no code of the record's own - a dict subclass can bring its own get / __getitem__, and a key of
    another type its own __eq__ / __hash__, which a lookup calls."""
    return type(x) is dict and all(type(k) is str for k in x)


def _value_kind_w1h(val: Any) -> str:
    """v0.7 FIX-1 (Codex H6-P101; ledger W1HJC-P101): the named value types of a record, read by type() alone -
    isinstance() asks the object's own __class__, which any object can set (an object whose __class__ says tuple was
    walked as an empty container and then read by float()).  Kinds:
      'container'  dict / list / tuple of exactly those types (raw_number_errors_w1h walks them)
      'text'       None, bool, str and a str subclass (a NumPy str_ ...) - the A-9 text types
      'decimal' / 'int' / 'float'  Decimal, int, float of exactly those types; NumPy float64 is 'float' when its text
                   (str) is its value (A-9)
      'refused'    any other value: a tuple / list / dict subclass (a NamedTuple with __float__ included), another NumPy
                   scalar or an array, Fraction, complex, bytes, a set, a subclass of Decimal / int / float, ...
    For NumPy float64 the only calls are float() and str() of that exact type (NumPy's own); nothing else is called."""
    t = type(val)
    if t is dict or t is list or t is tuple:
        return "container"
    if val is None or t is bool or issubclass(t, str):
        return "text"
    if t is Decimal:
        return "decimal"
    if t is int:            # bool is not int by type; a NumPy integer is not an int
        return "int"
    if t is float:
        return "float"
    if t is np.float64:     # the same 64-bit value; its text by NumPy's rules must be that value too (v0.6 FIX-2)
        f = float(val)
        if not math.isfinite(f) or _text_is_value_w1h(val, Decimal(repr(f))):
            return "float"
    return "refused"


def _stored_digits_ok_w1h(val: Any, digits: int) -> bool:
    """v0.4 (Codex H2F-P101): is the value, as given, written with at most `digits` digits after the point?  A Decimal
    (a JSON source token read with parse_float=Decimal, or a value given to the API) is read by its own digits, before
    any float conversion; a binary float is read by its shortest repr (the v0.3 reading, Fraction(str(v))).  A str,
    Fraction, bool or None is not a stored number (JSON never yields a Fraction, and the frozen transport arithmetic
    reads row values through str(), which a Fraction does not survive).
    v0.7 FIX-2 (Codex H6-P201; ledger W1HJC-P201): the kind is read by type() first (_value_kind_w1h) - a value of any
    other kind (text, a container, a refused value) is not a stored number and nothing is read from it (v0.6 made a
    float of a refused value here: float() calls on a float subclass, OverflowError on an object array)."""
    kind = _value_kind_w1h(val)
    if kind == "decimal":
        places = _decimal_places_w1h(val)
        return places is not None and places <= digits
    if kind == "int":
        return True          # v0.5: an integer has no digit after the point (its float64 range is the general rule)
    if kind != "float":
        return False
    f = _frac(val)
    return f is not None and (f * (10 ** digits)).denominator == 1


def row_storage_off_precision_w1h(row: Any, *, plain_only: bool = False) -> list[str] | None:
    """Codex HF-P101 (v0.3): the fields of a percolating converged row that are not written exactly at the producer's
    stored digits (Fraction(str(v)) * 10^d integral for tau2 d=4, phi d=5, sigma d=6).  None = rule not applicable;
    [] = all three exact.  Trailing zeros and exponent spellings parse to the same number; nothing is rounded here.
    v0.4 (Codex H2F-P101): a Decimal value is read by its own digits before any float conversion, a str or Fraction is
    not a stored number (_stored_digits_ok_w1h); the CLI applies this to the decimal twin of each JSON input
    (raw_rows_off_precision_w1h).  v0.7 FIX-2: plain_only=True (a record the type rule refused) looks into a plain dict
    only (_plain_dict_w1h: no get() of a dict subclass runs); a record that passed the type rule holds plain dicts
    only."""
    if not (_plain_dict_w1h(row) if plain_only else isinstance(row, dict)) \
            or not (row.get("se_percolating") is True and row.get("fv_converged") is True):
        return None
    bad: list[str] = []
    for key, digits in _STORAGE_DIGITS.items():
        if not _stored_digits_ok_w1h(row.get(key), digits):
            bad.append(key)
    return bad


#: v0.4: which rows of each JSON input the twin check reads (the rows check_rows_storage_w1h reads in the assembled
#: record: the t16 offsets, the receipt's GPU origin row voxel_load).
_TWIN_ROW_KINDS: dict[str, str] = {"t16": "offsets", "recomputed_t16": "offsets", "receipt": "voxel_load"}


def raw_rows_off_precision_w1h(twin: Any, *, kind: str) -> list[str]:
    """v0.4 (Codex H2F-P101, ledger W1HGC-P101): the stored-digit rule on the decimal twin of one JSON input, i.e. on
    the digits of the JSON source text, before the float reader could round them away (4.5899999999999998 -> 4.59).
    kind 't16' / 'recomputed_t16' = the 16 offset rows, 'receipt' = the voxel_load row.  Raw entries
    'row_storage_raw_off_precision:<row>:<fields>' (published as the fixed code without row index and field names)."""
    if not isinstance(twin, dict) or kind not in _TWIN_ROW_KINDS:
        return []
    rows: list[tuple[str, Any]] = []
    if _TWIN_ROW_KINDS[kind] == "offsets":
        offs = twin.get("offsets")
        if isinstance(offs, list):
            rows += [(f"t16_offset:offset_{i}", row) for i, row in enumerate(offs)]
    else:
        rows.append(("voxel_load", twin.get("voxel_load")))
    errs: list[str] = []
    for where, row in rows:
        off = row_storage_off_precision_w1h(row)
        if off:
            errs.append(f"row_storage_raw_off_precision:{where}:" + ",".join(off))
    return errs


def _shortest_float64_code_w1h(x: Decimal | int) -> str | None:
    """The registration's rule (section 8-A A-8) for an exact value x (a Decimal or an int): x must be the value of the
    shortest float64 text of the float it becomes (any spelling: 4.5900 = 459e-2 = 4.59; -0.0 = 0)."""
    try:
        f = float(x)
    except OverflowError:  # an int beyond float64
        return "raw_number_out_of_range"
    if not math.isfinite(f):  # a Decimal beyond float64
        return "raw_number_out_of_range"
    if f == 0.0 and x != 0:
        return "raw_number_underflow"
    if Decimal(repr(f)) != x:
        return "raw_number_not_float64"
    return None


def _text_is_value_w1h(val: Any, value: Decimal) -> bool:
    """v0.6 FIX-2: does the value's text (str) read as the same number?  The frozen transport arithmetic reads row
    values through str(), the checks read float(); NumPy prints a float64 by its own rules (print options)."""
    try:
        return Decimal(str(val)) == value
    except Exception:  # noqa: BLE001 - a text that is no number, or a str() that fails: not the same number
        return False


def raw_number_code_w1h(val: Any) -> str | None:
    """v0.5 (Codex H4-P101, agy W1HV04-P2-01; ledger W1HHC-P101, W1HHA-P201): the general rule for one value of a JSON
    input or an API record, read before any float conversion.  A Decimal (a JSON source token read with
    parse_float=Decimal, or a value given to the API) and an integer must be exactly the value of the shortest float64
    text of the float they become, any spelling (4.5900 = 459e-2 = 4.59; -0.0 = 0):
      raw_number_underflow     a non-zero value that becomes +-0.0
      raw_number_out_of_range  beyond the float64 range (the float reader refuses such a token as non-finite first)
      raw_number_not_float64   any other difference (more digits than the float keeps; an integer above 2**53 ...)
      raw_number_nonfinite     a Decimal NaN / Infinity (API; the JSON loader refuses those first)
      raw_number_type          a value of a type a record does not hold (v0.6: see below)
    None = the value passes.  A binary float is its own value (non-finite floats are the existing checks' business);
    bool, None and strings are not numbers here; dict / list / tuple are walked by raw_number_errors_w1h.

    v0.6 FIX-1 (Codex H5-P101; ledger proposal W1HIC-P101): an integer takes the same rule (v0.5 compared it with the
    float's exact binary value: 1000000000000000100 refused, 1000000000000000128 passed - the decimal and exponent
    spellings of the same values the other way round).  Below 2**53 every integer is its own shortest float64 text, so
    nothing a producer writes changes; identity / count fields keep their own integer format checks.
    v0.6 FIX-2 (Codex H5-P102; ledger proposal W1HIC-P102): the value types are named - None, bool, str and the numbers
    Decimal, int and float of exactly those types, and NumPy float64 (a float subclass holding the same 64-bit value)
    when its text is its value.  Any other value is raw_number_type: an extended-precision or other NumPy scalar
    (np.longdouble('-1e-400') became -0.0 in the frozen checks), a NumPy bool or integer, an array of any shape (0-d
    included), Fraction, complex, bytes, a set, a subclass of Decimal / int / float (its str() or float() may be another
    number) or any other object - float(), str() or indexing would read it as a number this rule never saw.
    v0.7 FIX-1 (Codex H6-P101; ledger W1HJC-P101): the kinds are read by type() alone (_value_kind_w1h) - containers are
    dict / list / tuple of exactly those types too (v0.6 took a tuple subclass, a NamedTuple with __float__, by
    isinstance() and walked it as a container; the frozen checks then read it as a number) - so a value at a numeric
    place is a number of a named type before any container is walked; a plain tuple or list there keeps its
    required-field / stored-digit codes."""
    kind = _value_kind_w1h(val)
    if kind in ("container", "text", "float"):
        return None          # containers: raw_number_errors_w1h walks them; a float is its own value
    if kind == "decimal":
        if not val.is_finite():
            return "raw_number_nonfinite"
        return _shortest_float64_code_w1h(val)
    if kind == "int":
        return _shortest_float64_code_w1h(val)
    return "raw_number_type"


def _gate_digits_ok_w1h(val: Any, digits: int) -> bool:
    """Stored digits of a registered gate field: a Decimal by its own digits, a float by its shortest repr, an integer
    has none.  A value that is not a finite number (None, bool, text, a list or dict, NaN / Infinity) is left to the
    existing checks (required gate field = TECH, code required_field:<field>).
    v0.7 FIX-2 (Codex H6-P201): the kind is read by type() first; a refused value is left to its type code
    (raw_number_type) and nothing is read from it (v0.6 made a float of it here: three float() calls on a float
    subclass at KE)."""
    kind = _value_kind_w1h(val)
    if kind == "decimal":
        return (not val.is_finite()) or _stored_digits_ok_w1h(val, digits)
    if kind == "float":
        return (not math.isfinite(float(val))) or _stored_digits_ok_w1h(val, digits)
    return True              # an integer (no digit after the point), no number at all, or a refused value


#: v0.7: the walk's marker for a dict key that is not exactly a str (the key itself is refused, its value still walked).
_KEY_NOT_TEXT_W1H = object()


def _path_text_w1h(node: Any) -> str:
    """The text of a walk path node chain: the keys from the top joined by '.', as v0.5 / v0.6 wrote them (a key below
    an empty path starts the text, so leading '' keys are dropped)."""
    keys: list[str] = []
    while node is not None:
        node, key = node
        keys.append(key)
    keys.reverse()
    j = 0
    while j < len(keys) and keys[j] == "":
        j += 1
    return ".".join(keys[j:])


def raw_number_errors_w1h(obj: Any, *, kind: str) -> list[str]:
    """v0.5 FIX-1: every number of one JSON input (CLI: its decimal twin) or one API record, in document order, under the
    general rule (raw_number_code_w1h); for a receipt (kind 'receipt'; the API's assembled record is one) also the
    stored digits of the registered gate fields at its top level (WAVE1H_GATE_STORAGE_DIGITS).  Raw entries
    '<code>:<path>' (published as the fixed code without the path) and 'raw_storage_off_precision:<field>'.  The
    transport rows keep their own v0.4 rule as well (raw_rows_off_precision_w1h / check_rows_storage_w1h).
    v0.6: every value that is not a dict / list / tuple goes through raw_number_code_w1h, so a value of a type a record
    does not hold (FIX-2) is listed too (raw_number_type:<path>).
    v0.7 FIX-1 / FIX-2 (Codex H6-P101 / H6-P201): only dict / list / tuple of exactly those types are walked (any other
    value, a subclass of them included, is read by raw_number_code_w1h, i.e. by type()); a dict key that is not exactly
    a str is raw_number_type:<path>.<key> (a JSON key is always text; another key brings its own __eq__ / __hash__ /
    __str__, and v0.6 made the path text with str() of it); a container met again inside itself is raw_number_type
    (v0.6 walked a record that holds itself without end).  The walk calls no method of a record's values; the gate
    digits are read only from a plain dict (_plain_dict_w1h)."""
    errs: list[str] = []
    open_ids: set[int] = set()              # containers on the path from the top to the value being walked
    # a path is a chain of (parent, key text) nodes, written out only for a listed value (_path_text_w1h): depth costs
    # nothing of its own.  v0.8 DOC-1 (Codex H7-P302; v0.7 said "linear in the record's size"): only the containers on
    # the current path are remembered (to stop a loop), so a container reached by n paths is walked n times - the cost
    # is proportional to the record with its shared parts unfolded plus the total length of the path texts written for
    # listed values, not to the number of distinct objects (a JSON record shares nothing)
    stack: list[tuple[Any, Any, bool]] = [(None, obj, False)]
    while stack:
        node, x, leaving = stack.pop()
        if leaving:
            open_ids.discard(id(x))
            continue
        if x is _KEY_NOT_TEXT_W1H:
            errs.append(f"raw_number_type:{_path_text_w1h(node)}")
            continue
        t = type(x)
        if t is dict or t is list or t is tuple:
            if id(x) in open_ids:
                errs.append(f"raw_number_type:{_path_text_w1h(node)}")
                continue
            open_ids.add(id(x))
            stack.append((None, x, True))
            kids: list[tuple[Any, Any]] = []
            if t is dict:
                for k, v in x.items():
                    if type(k) is str:
                        kids.append(((node, k), v))
                    else:
                        kn = (node, "<key>")
                        kids += [(kn, _KEY_NOT_TEXT_W1H), (kn, v)]
            else:
                kids = [((node, str(i)), v) for i, v in enumerate(x)]
            stack.extend((n, v, False) for n, v in reversed(kids))
            continue
        code = raw_number_code_w1h(x)
        if code is not None:
            errs.append(f"{code}:{_path_text_w1h(node)}")
    if kind == "receipt" and _plain_dict_w1h(obj):
        for key, digits in WAVE1H_GATE_STORAGE_DIGITS.items():
            if key in obj and not _gate_digits_ok_w1h(obj[key], digits):
                errs.append(f"raw_storage_off_precision:{key}")
    return errs


def record_types_ok_w1h(obj: Any) -> bool:
    """v0.7 FIX-2: obj and everything inside it are of the named types (the walk lists no raw_number_type); a value
    that passes is read by the frozen checks without running code of its own (text subclasses aside: their methods are
    their own - registration section 8-A A-10; v0.8: at the two API entries a text subclass is first copied to its
    plain text, _normalized_record_w1h - A-11)."""
    return not any(e.startswith("raw_number_type:") for e in raw_number_errors_w1h(obj, kind="types"))


#: v0.8 FIX-1: a container met again inside itself, in the entry copy (the walk refuses it: raw_number_type).
_LOOP_MARK_W1H = object()


def _normalized_record_w1h(obj: Any) -> Any:
    """v0.8 FIX-1 (Codex H7-P101; ledger W1HKC-P101): the one copy of an API record that every later check and reader
    uses, made by type() alone at the two API entries (evaluate_w1h_refine_12c_14c, check_reuse_binding_w1h).  v0.7
    read a str subclass as text by type() in the walk, while the checks and readers after the walk asked isinstance(),
    which a str subclass answers through its own __class__ (a class attribute __class__ = dict or int).
      - a dict / list / tuple of exactly that type is looked into; a dict only when every key is exactly a str (a dict
        with another key is kept as given - rebuilding it would hash its keys; the walk refuses it as before)
      - a str subclass becomes its plain text: str.__str__ copies the characters (no method of the subclass is called)
      - every other value is kept as given (the walk reads its kind by type(), as in v0.7)
      - a container is rebuilt only when something below it changed; everything else keeps its identity (a JSON
        record - the CLI's - holds no str subclass and comes back as the same object)
      - a container shared without a loop is copied once (its copies stay shared); a container met again inside itself
        becomes _LOOP_MARK_W1H, which the walk refuses (raw_number_type) at the place v0.7 listed the loop
    No method of the record's values runs (type(), id(), the exact types' own iteration and str.__str__ only); iterative
    (no recursion limit).  A part without a loop is copied once however often it is shared; a part with a loop inside
    is copied once per path that reaches it, as the walk walks it (DOC-1).  The given record is not changed."""
    memo: dict[int, Any] = {}               # finished containers without a loop below: their copy (sharing kept)
    open_ids: set[int] = set()              # containers on the path from the top to the value being copied
    # one frame per open container: [container, its type, keys (dict) or None, children, next child, copies, loop below]
    frames: list[list[Any]] = []

    def enter(x: Any) -> tuple[Any, bool] | None:
        """(copy, loop below) for a value that needs no frame; None once a frame for a container is pushed."""
        t = type(x)
        if t is dict or t is list or t is tuple:
            xid = id(x)
            if xid in open_ids:
                return _LOOP_MARK_W1H, True
            if xid in memo:
                return memo[xid], False
            if t is dict:
                items = list(x.items())
                if not all(type(k) is str for k, _v in items):
                    return x, False
                keys: list[str] | None = [k for k, _v in items]
                kids = [v for _k, v in items]
            else:
                keys, kids = None, list(x)
            open_ids.add(xid)
            frames.append([x, t, keys, kids, 0, [], False])
            return None
        if t is not str and issubclass(t, str):
            return str.__str__(x), False
        return x, False

    top = enter(obj)
    if top is not None:
        return top[0]
    result: Any = None
    while frames:
        fr = frames[-1]
        x, t, keys, kids, i, new, loop = fr
        if i < len(kids):
            fr[4] = i + 1
            got = enter(kids[i])
            if got is not None:
                new.append(got[0])
                if got[1]:
                    fr[6] = True
            continue
        frames.pop()
        open_ids.discard(id(x))
        if all(a is b for a, b in zip(new, kids)):
            val = x
        elif t is dict:
            val = dict(zip(keys, new))
        elif t is list:
            val = new
        else:
            val = tuple(new)
        if not loop:
            memo[id(x)] = val
        if frames:
            frames[-1][5].append(val)
            if loop:
                frames[-1][6] = True
        else:
            result = val
    return result


def row_storage_consistent_w1h(row: Any) -> bool | None:
    """Codex H-P101: can a stored (tau2 4 dp, phi 5 dp, sigma 6 dp) row come from one (phi, sigma) at all?

    None = rule not applicable (not both percolating and converged).  v0.3 (Codex HF-P101): False first when any of the
    three values is not exactly a stored-digit value.  Then True = the stored-precision intervals of phi / sigma give a
    ratio interval that meets the tau2 interval (closed, + 1e-12 relative division slack).  False = empty intersection
    (the row was not produced by the estimator as stored; phi / sigma never replace tau2)."""
    off = row_storage_off_precision_w1h(row)
    if off is None:
        return None
    if off:
        return False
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
        "tool_version": WAVE1H_PLAN_TOOL_VERSION,
        "registered_grid_xy": {str(k): list(v) for k, v in WAVE1H_REGISTERED_GRID_XY.items()},
        "registered_constants": dict(WAVE1H_REGISTERED_CONSTANTS),
        "pair_common_keys": list(WAVE1H_PAIR_COMMON_KEYS),
        "required_gate_fields": list(WAVE1H_REQUIRED_GATE_FIELDS),
        "c1r_pass_statuses": list(WAVE1H_C1R_PASS_STATUSES),
        "manifest_code_files": list(WAVE1H_MANIFEST_CODE_FILES),
        "storage_half_units": {k: str(v) for k, v in _STORAGE_HALF_UNIT.items()},
        "storage_digits": dict(_STORAGE_DIGITS),
        "registered_grid_z": {str(k): v for k, v in WAVE1H_REGISTERED_GRID_Z.items()},
        "run_id_pattern": WAVE1H_RUN_ID_RE.pattern,
        "reason_scopes": sorted(WAVE1H_REASON_SCOPES),
        "reason_codes": sorted(WAVE1H_REASON_CODES),
        "published_outputs": {
            "console": "completion_or_failure_marker_and_fixed_codes",
            "refusal_record": "<out>.refused.json",
            "detail_record": "<record>.detail.json (inside registration section 8-A A-1 viewing boundary)",
            "write_failure": "OUTPUT_WRITE_FAILED fixed-code record, rc 2 (EVAL writes the detail record first)",
        },
        "storage_digit_source": {
            "cli": "json_source_text_decimal_twin",
            "api": "decimal_own_digits_float_shortest_repr_str_and_fraction_refused",
            "rows": "t16_offsets_and_receipt_voxel_load",
        },
        "adopted_wave1h_tool": "running_tool_file_sha256",
        "raw_number_rule": {
            "scope": "every_number_of_every_json_input_and_api_record",
            "general": "value_equals_the_shortest_float64_text_of_its_float_any_spelling",
            "codes": ["raw_number_underflow", "raw_number_out_of_range", "raw_number_not_float64",
                      "raw_number_nonfinite", "raw_number_type"],
            "gate_storage_digits": dict(WAVE1H_GATE_STORAGE_DIGITS),
            "on_failure": "cli_file_refused_api_pair_goes_no_further",
        },
        "output_path_rule": "file_name_required_before_any_path_is_made",
        "console_failure": "each_failed_stream_to_null_device_after_the_failure_record",
        "argparse_color": "off_where_argparse_has_the_switch",
        "recompute_window_rule": "registered_rule_when_the_record_is_present",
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


_T16_PUBLIC_STATUSES = frozenset({"REFUSED_UNKNOWN_ARM", "REFUSED_PIN_MISMATCH", "REFUSED_MANIFEST_MISMATCH",
                                  "REFUSED_INPUT_IDENTITY", "REFUSED_INSUFFICIENT_RAM", "REFUSED_RUN_STAMP", "TECH_ERROR"})


def _public_t16_refusal_w1h(full: dict[str, Any], *, arm: str | None) -> dict[str, Any]:
    """Published RUN_TAU2_16 refusal / after-run TECH_ERROR record (stdout and <out>.refused.json): codes only, no
    number, no input file name (agy W1HFX-P2-02, Codex HF-P201); the full record goes to the detail record."""
    raws: list[Any] = [full.get("reason")]
    for key in ("pin_errors", "manifest_errors", "input_errors", "identity_errors"):
        if isinstance(full.get(key), list):
            raws += full[key]
    status = full.get("status")
    return {
        "step": "RUN_TAU2_16",
        "rc": 2,
        "status": status if status in _T16_PUBLIC_STATUSES else "TECH_ERROR",
        "arm": arm,
        "reason": reason_code_w1h(full.get("reason")),
        "reason_codes": reason_codes_w1h(raws),
        "tau2_geom16": None,
        "w1h_tool_version": WAVE1H_TOOL_VERSION,
        **_flags(),
    }


def _public_t16_done_w1h(res: dict[str, Any], *, arm: str | None) -> dict[str, Any]:
    """Console line of a computed RUN_TAU2_16 (rc 0): a completion marker.  OK and non-percolating HOLD both read
    COMPUTED (the difference is a result); an unconverged estimator (rc 0, status TECH_ERROR) is a failure marker."""
    tech = res.get("status") == "TECH_ERROR"
    return {
        "step": "RUN_TAU2_16",
        "rc": 0,
        "status": "TECH_ERROR" if tech else "COMPUTED",
        "arm": arm,
        "reason_codes": reason_codes_w1h([res.get("reason")]) if tech else [],
        "w1h_tool_version": WAVE1H_TOOL_VERSION,
        **_flags(),
    }


def run_tau2_geom16_from_npz_w1h(
    npz_path: Path,
    *,
    arm_name: str,
    run_c1r: bool = True,
    expect_npz_sha256: str | None = None,
    ram_preflight_override: dict[str, Any] | None = None,
    allow_unregistered_geometry: bool = False,
    manifest_path: Path | None = None,
    run_id: str | None = None,
    require_run_id: bool = False,
    detail_sink: dict[str, Any] | None = None,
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

    v0.3: after the expected hash rules, the run id (malformed -> REFUSED_RUN_STAMP run_id_invalid; absent while
    require_run_id, as the CLI asks -> run_id_not_given); a computed result carries w1h_run {run_id, this tool's
    sha256}.  A refusal or an after-run TECH_ERROR returns the published record (codes only: no tau2, no offsets, no
    input file name; agy W1HFX-P2-02) and puts the full record into detail_sink when one is given.
    """
    p = Path(npz_path)
    utc_start = _utc_now()
    public_arm = arm_name if (arm_name in WAVE1H_NEW_ARMS or arm_name in WAVE1H_REUSE_12C) else None

    def _published(full: dict[str, Any]) -> dict[str, Any]:
        if detail_sink is not None:
            detail_sink.clear()
            detail_sink.update(full)
        return _public_t16_refusal_w1h(full, arm=public_arm)

    def _refuse(status: str, reason: str, **extra: Any) -> dict[str, Any]:
        out = {"rc": 2, "status": status, "arm": arm_name, "reason": reason, "tau2_geom16": None,
               "w1h_tool_version": WAVE1H_TOOL_VERSION, **_flags()}
        out.update(extra)
        return _published(out)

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
    if run_id is not None and not _valid_run_id(run_id):
        return _refuse("REFUSED_RUN_STAMP", "run_id_invalid")
    if run_id is None and require_run_id:
        return _refuse("REFUSED_RUN_STAMP", "run_id_not_given")
    meta, meta_errs = read_npz_identity_w1h(p)
    if meta is None:
        return _refuse("REFUSED_INPUT_IDENTITY", meta_errs[0] if meta_errs else "npz_metadata_unreadable",
                       input_errors=list(meta_errs))
    nx, ny, lx, ly = meta["nx"], meta["ny"], meta["lx_um"], meta["ly_um"]
    if not (lx > 0.0 and ly > 0.0):
        return _refuse("REFUSED_INPUT_IDENTITY", "npz_metadata_invalid")
    cells = int(round(nx / lx))
    if cells != cells_exp or int(round(ny / ly)) != cells_exp:
        return _refuse("REFUSED_INPUT_IDENTITY", f"npz_cells_not_arm_cells:npz_cells={cells}:arm_cells={cells_exp}")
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
    if run_id is not None:
        res["w1h_run"] = {"run_id": run_id, "wave1h_tool_sha256": tools_start["wave1h_tool_sha256"]}
    tech_after = after_reason
    if tech_after is None and (sha_after != sha_before or bytes_after != n_bytes):
        tech_after = "input_npz_changed_during_run"
    if tech_after is None and tools_end != tools_start:
        tech_after = "tool_files_changed_during_run"
    if tech_after is not None:
        res["rc"] = 2
        res["status"] = "TECH_ERROR"
        res["reason"] = tech_after
        return _published(res)
    if res.get("rc") != 0:  # the frozen estimator refused (its own RAM gate): published like any refusal
        res.setdefault("reason", "frozen_estimator_refused")
        return _published(res)
    if isinstance(res.get("window_box"), list) and len(res["window_box"]) == 2:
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
    """File-level pins of a reused Wave 1G 12c arm: receipt (raw or repo-masked), sealed t16, and (if given) the .npz.
    v0.3: every entry is a fixed code (the input hashes are not echoed)."""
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
            errs.append("receipt_sha256_not_pinned")  # v0.3: a code, no fragment of the input hash (Codex HF-P201)
        if rec_err is not None:
            errs.append(f"receipt_{rec_err}")
    t16, t16_err = load_json_strict_w1h(tp)
    if t16_err == "file_missing":
        errs.append("t16_missing")
    else:
        t16_sha = _sha_or_empty(tp)
        if t16_sha != pin["t16_sha256"]:
            errs.append("t16_sha256_not_pinned")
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


def adopted_tools_errors_w1h(adopted: Any) -> list[str]:
    """agy W1HFX-P2-01 (v0.3): the adopted tool set, whether given to the API or taken from the manifest by the CLI,
    names exactly the five manifest code files: hex sha256 of this tool, the registered Wave 1G tool pin and the
    registered producer pins (the two sealed t16 lines of the 7-line manifest are pinned in the registry).  An empty or
    partial set would otherwise compare None == None against an empty t16 tool record.
    v0.4 (agy W1HFX2-P2-01): the Wave 1H tool sha must be the sha256 of the running tool file - the comparison
    verify_manifest_w1h makes for the CLI (manifest_tool_mismatch) - so an API caller cannot adopt another tool version."""
    if not isinstance(adopted, dict):
        return ["adopted_tools_invalid"]
    errs: list[str] = []
    if set(adopted) != {"wave1h_tool_sha256", "wave1g_tool_sha256", "producer_sha256"}:
        errs.append("adopted_tools_keys_not_manifest")
    if not w1g._is_hex64(adopted.get("wave1h_tool_sha256")):
        errs.append("adopted_tools_not_hex:wave1h_tool_sha256")
    elif adopted.get("wave1h_tool_sha256") != live_tool_fingerprints_w1h()["wave1h_tool_sha256"]:
        errs.append("adopted_tools_not_running_tool:wave1h_tool_sha256")
    if adopted.get("wave1g_tool_sha256") != WAVE1G_TOOL_SHA256_PIN:
        errs.append("adopted_tools_not_registered:wave1g_tool_sha256")
    prod = adopted.get("producer_sha256")
    if not (isinstance(prod, dict) and prod == dict(WAVE1H_PRODUCER_SHA256)):
        errs.append("adopted_tools_not_registered:producer_sha256")
    return errs


def check_t16_provenance_w1h(
    tb: Any,
    *,
    expected_arm: str,
    expected_npz_sha256: Any,
    npz_bytes: int | None,
    adopted_tools: dict[str, Any],
    tag: str,
    run_id: str | None = None,
) -> list[str]:
    """A Wave 1H t16 (14c, or the 12c recompute) must be this arm's, rc 0, computed from the expected state file
    (hash before = after, positive size = the file's size when the file is given) by the adopted tool set
    (Codex H-P104, agy P1-02).  The sealed Stage 1 12c t16 is not checked here (no new fields asked of it).

    v0.3: bytes_after is required and an integer equal to bytes (agy W1HFX-P3-01); with a run id the t16 must carry
    this run's stamp (w1h_run: the run id and the adopted tool sha; Codex H-P201 residual)."""
    if not isinstance(tb, dict):
        return [f"{tag}:t16_invalid"]
    errs: list[str] = []
    if tb.get("arm") != expected_arm:
        errs.append(f"{tag}:t16_arm_mismatch")
    rc = tb.get("rc")
    if not (_is_int_value(rc) and int(rc) == 0):
        errs.append(f"{tag}:t16_rc_not_0")
    adopted = adopted_tools if isinstance(adopted_tools, dict) else {}
    if run_id is not None:
        stamp = tb.get("w1h_run")
        if not isinstance(stamp, dict):
            errs.append(f"{tag}:run_stamp_missing")
        else:
            if stamp.get("run_id") != run_id:
                errs.append(f"{tag}:run_stamp_run_id_differs")
            if not (w1g._is_hex64(stamp.get("wave1h_tool_sha256"))
                    and stamp.get("wave1h_tool_sha256") == adopted.get("wave1h_tool_sha256")):
                errs.append(f"{tag}:run_stamp_tool_differs")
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
    nb_ok = _is_int_value(nb) and int(nb) > 0
    if not nb_ok:
        errs.append(f"{tag}:t16_input_npz_bytes_invalid")
    elif npz_bytes is not None and int(nb) != int(npz_bytes):
        errs.append(f"{tag}:t16_input_npz_bytes_not_file")
    if "bytes_after" not in inp:
        errs.append(f"{tag}:t16_input_npz_bytes_after_missing")
    elif not (nb_ok and _is_int_value(inp.get("bytes_after")) and int(inp["bytes_after"]) == int(nb)):
        errs.append(f"{tag}:t16_input_npz_bytes_after_differs")
    tools = prov.get("tools")
    if not isinstance(tools, dict):
        errs.append(f"{tag}:t16_tool_not_adopted:tools_missing")
    else:
        for key in ("wave1h_tool_sha256", "wave1g_tool_sha256", "producer_sha256"):
            if tools.get(key) != adopted.get(key):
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
    run_id: str | None = None,
) -> dict[str, Any]:
    """The sealed Stage 1 t16 (no input fingerprint) must equal, field for field, a Wave 1H recompute whose
    provenance names the pinned 12c .npz.  Any difference -> TECH_ERROR (input identity not established).

    v0.2: the recompute must also be rc 0, input hash before = after = pin, size = pin, made by the adopted tool set
    (default = the live files); C1R records must each be valid and in the same registered class (EXACT and
    WITHIN_TOL both pass; agy P2-02) instead of having the same status string.
    v0.3: an adopted set given here must cover the manifest (agy W1HFX-P2-01: {} no longer passes); with a run id the
    recompute must carry this run's stamp, and the result names the run id it was checked against (Codex H-P201).
    v0.5: every number of both t16 under the general rule first (raw_number_errors_w1h; Codex H4-P101 - a Decimal 1E-400
    C1R rel_tau2_raw read 0.0 through float() in the class check); a failing record is compared no further.  A
    recompute that carries a w1h_window record (RUN_TAU2_16 writes one) must name the registered rule (agy
    W1HV04-P3-02); a recompute without it reads as before (the sealed Stage 1 t16 has none; its window ends and 16
    offsets are compared field by field).
    v0.8 FIX-1 / FIX-2 (Codex H7-P101 / H7-P201): both t16 are read through their plain entry copy
    (_normalized_record_w1h) - a str subclass whose own __class__ says dict (a recompute, or its C1R record, given as
    such a text) is its plain text here, as in a JSON file; the top level is read by type() (no __class__ lookup)."""
    sealed_t16, recomputed_t16 = _normalized_record_w1h(sealed_t16), _normalized_record_w1h(recomputed_t16)
    reasons: list[str] = []
    pin = WAVE1H_REUSE_12C.get(arm_name)
    if pin is None:
        reasons.append("not_a_reuse_arm")
    if not issubclass(type(sealed_t16), dict):
        reasons.append("sealed_t16_invalid")
    if not issubclass(type(recomputed_t16), dict):
        reasons.append("recomputed_t16_missing_or_invalid")
    if run_id is not None and not _valid_run_id(run_id):
        reasons.append("run_id_invalid")
    in_sha = None
    n_cmp = 0
    if not reasons:
        raw = [f"sealed:{e}" for e in raw_number_errors_w1h(sealed_t16, kind="t16")]
        raw += [f"recomputed:{e}" for e in raw_number_errors_w1h(recomputed_t16, kind="t16")]
        reasons += raw
    if not reasons:
        if "w1h_window" in recomputed_t16:
            ww = recomputed_t16.get("w1h_window")
            if not (isinstance(ww, dict) and ww.get("rule") == WAVE1H_WINDOW_RULE):
                reasons.append("recomputed_w1h_window_rule_not_own")
        adopted = live_tool_fingerprints_w1h() if adopted_tools is None else adopted_tools
        reasons += adopted_tools_errors_w1h(adopted)
        if not isinstance(adopted, dict):
            adopted = {}
        if recomputed_t16.get("w1h_test_only") is not False:
            reasons.append("recomputed_t16_not_a_registered_w1h_run(w1h_test_only!=false)")
        prov = recomputed_t16.get("w1h_provenance")
        in_sha = prov.get("input_npz", {}).get("sha256") if isinstance(prov, dict) and isinstance(prov.get("input_npz"), dict) else None
        if in_sha != pin["npz_sha256"]:
            reasons.append("recomputed_input_npz_not_pinned")
        reasons += check_t16_provenance_w1h(recomputed_t16, expected_arm=arm_name, expected_npz_sha256=pin["npz_sha256"],
                                            npz_bytes=int(pin["npz_bytes"]), adopted_tools=adopted, tag="recomputed",
                                            run_id=run_id)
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
                        reasons.append(f"offset_differs:{k}:offset_{i}")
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
        "run_id": run_id,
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


def check_window_chain_w1h(rec: Any, *, npz_meta: dict[str, Any] | None, tag: str) -> list[str]:
    """Codex HF-P102 (v0.3, 14c arms): one window, not three that give the same layer count.  RUN_TAU2_16 copies the
    state file's full-precision [z_floor_box, z_after_load] into the t16 window_box and into its w1h_window record, so
    the three float pairs must be identical (exact); the w1h_window grid = the t16 grid.  The receipt keeps 6 decimals
    and is compared with its own tolerance elsewhere (check_own_window_w1h); the layer counts stay checked too.
    v0.4 (agy W1HFX2-P3-01): the record names the registered rule (own_window_each_arm) exactly."""
    tb = rec.get("tau2_geom16") if isinstance(rec, dict) else None
    wb = tb.get("window_box") if isinstance(tb, dict) else None
    if not (isinstance(wb, list) and len(wb) == 2 and all(w1g._is_finite_num(v) for v in wb)):
        return [f"{tag}:window_chain:t16_window_invalid"]
    ends = (float(wb[0]), float(wb[1]))
    errs: list[str] = []
    ww = tb.get("w1h_window")
    if not isinstance(ww, dict):
        errs.append(f"{tag}:window_chain:w1h_window_missing")
    else:
        if ww.get("rule") != WAVE1H_WINDOW_RULE:
            errs.append(f"{tag}:window_chain:w1h_window_rule_not_own")
        wwb = ww.get("window_box")
        if not (isinstance(wwb, list) and len(wwb) == 2 and all(w1g._is_finite_num(v) for v in wwb)):
            errs.append(f"{tag}:window_chain:w1h_window_invalid")
        elif (float(wwb[0]), float(wwb[1])) != ends:
            errs.append(f"{tag}:window_chain:w1h_window_not_t16_window")
        vnx = tb.get("vox_nx")
        if not (_is_int_value(ww.get("nx")) and _is_int_value(vnx) and int(ww["nx"]) == int(vnx)):
            errs.append(f"{tag}:window_chain:w1h_window_grid_not_t16")
    if npz_meta is not None and (float(npz_meta["z_floor_box"]), float(npz_meta["z_after_load"])) != ends:
        errs.append(f"{tag}:window_chain:npz_window_not_t16_window")
    return errs


# ---------------------------------------------------------------------------
# 4b. v0.2 record checks (each returns TECH reasons; none touches a threshold or the tau2_geom16 definition)
# ---------------------------------------------------------------------------

def check_registered_grid_w1h(rec: Any, *, cells: int, tag: str, npz_meta: dict[str, Any] | None = None) -> list[str]:
    """Registered lateral grid on every record independently (agy W1HPR-P1-01, Codex H-P103 paired_y_240):
    receipt grid, receipt dx_um (5 dp), voxel_load vox_grid / tau_grid / dx_um (6 dp), t16 vox_nx / vox_ny, state file.
    v0.3 (agy W1HFX-P3-01): receipt grid[2] = the registered height; voxel_load.tau_grid is required."""
    want = WAVE1H_REGISTERED_GRID_XY[int(cells)]
    want_z = WAVE1H_REGISTERED_GRID_Z[int(cells)]
    lx = WAVE1H_GEOMETRY_UM["lx_um"]
    dx_exact = lx / float(want[0])
    if not isinstance(rec, dict):
        return [f"{tag}:registered_grid:invalid_receipt"]
    errs: list[str] = []
    grid = rec.get("grid")
    grid_ok = isinstance(grid, list) and len(grid) == 3 and all(_is_int_value(v) and int(v) > 0 for v in grid)
    if not (grid_ok and (int(grid[0]), int(grid[1])) == want):
        errs.append(f"{tag}:registered_grid:receipt_grid={grid!r}!={want}")
    if not (grid_ok and int(grid[2]) == want_z):
        errs.append(f"{tag}:registered_grid:receipt_grid_z={(grid[2] if grid_ok else None)!r}!={want_z}")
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
        if "tau_grid" not in vl:
            errs.append(f"{tag}:registered_grid:voxel_load_tau_grid_missing")
        elif vl.get("tau_grid") != vg:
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
    if "load_target_nz_expected" not in rec:  # v0.3 (agy W1HFX-P3-01): required, not skipped
        errs.append(f"{tag}:layers:receipt_load_target_nz_expected_missing")
    else:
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


def check_rows_storage_w1h(rec: Any, *, tag: str, interval: bool = True) -> list[str]:
    """Codex H-P101 on every percolating converged row: t16 offsets and the receipt's GPU origin row (voxel_load).
    v0.3 (Codex HF-P101): the stored-digit exactness comes first (code row_storage_off_precision); the interval rule
    runs only on exact rows (code row_storage_inconsistent).  Offset index and field names stay in the detail record.
    v0.5: interval=False = the stored-digit part only (no float conversion; used when the record is refused anyway).
    v0.7 FIX-2 (Codex H6-P201): with interval=False (a record the type rule refused) the record is looked into through
    plain dicts and lists only (a refused container is listed by its type code and not looked into), and a refused row
    value is 'not a stored number' without being read (_stored_digits_ok_w1h: no float() of it - v0.6 raised
    OverflowError on an object array here).  A record that passed the type rule holds plain containers only."""
    plain = not interval

    def is_map(x: Any) -> bool:
        return _plain_dict_w1h(x) if plain else isinstance(x, dict)

    if not is_map(rec):
        return []
    errs: list[str] = []
    tb = rec.get("tau2_geom16")
    offs = tb.get("offsets") if is_map(tb) else None
    rows: list[tuple[str, Any]] = []
    if (type(offs) is list) if plain else isinstance(offs, list):
        rows += [(f"t16_offset:offset_{i}", row) for i, row in enumerate(offs)]
    rows.append(("voxel_load", rec.get("voxel_load")))
    for where, row in rows:
        off = row_storage_off_precision_w1h(row, plain_only=plain)
        if off:
            errs.append(f"{tag}:row_storage_off_precision:{where}:" + ",".join(off))
        elif interval and row_storage_consistent_w1h(row) is False:
            errs.append(f"{tag}:row_storage_inconsistent:{where}")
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
    text extensions) and unmasked GPU / MIG UUIDs in any text file.  Matched UUIDs are not echoed.

    v0.3 (agy W1HFX-P2-04): .out / .err bodies are also checked for CR and a UTF-8 BOM (tree_cr / tree_bom /
    member_cr / member_bom, as the frozen scanner does for its own extensions); an archive that cannot be read
    (damaged, truncated, empty) is a violation 'tgz_unreadable:<type>' instead of an exception, and the tree is scanned
    separately so its result is kept when the archive is broken."""
    violations: list[str] = []
    if root_dir is not None:
        try:
            violations += list(w1g.scan_archive_and_tree_hygiene(root_dir, tgz_path=None).get("violations", []))
        except Exception as exc:  # an unreadable tree entry: report, do not raise
            violations.append(f"tree_unreadable:{type(exc).__name__}")
    if tgz_path is not None:
        try:
            violations += list(w1g.scan_archive_and_tree_hygiene(None, tgz_path=tgz_path).get("violations", []))
        except Exception as exc:  # tarfile.ReadError / EOFError / zlib error / OSError on a damaged archive
            violations.append(f"tgz_unreadable:{type(exc).__name__}")
    extra: list[str] = []
    text_exts = set(w1g._TEXT_EXTS) | set(_W1H_EXTRA_TEXT_EXTS)

    def _scan(label: str, rel: str, raw: bytes, ext: str) -> None:
        txt = raw.decode("utf-8", errors="ignore")
        if ext in _W1H_EXTRA_TEXT_EXTS:
            if b"\r" in raw:
                extra.append(f"{label}_cr:{rel}")
            if raw.startswith(b"\xef\xbb\xbf"):
                extra.append(f"{label}_bom:{rel}")
            m = w1g._FORBIDDEN_HYGIENE_RE.search(txt)
            if m:
                extra.append(f"{label}_content:{rel}:{m.group(0)}")
        if _RAW_GPU_UUID_RE.search(txt):
            extra.append(f"{label}_raw_gpu_uuid:{rel}")

    if root_dir is not None and Path(root_dir).exists():
        rd = Path(root_dir)
        try:
            for p in sorted(rd.rglob("*"), key=lambda x: x.relative_to(rd).as_posix()):
                ext = p.suffix.lower()
                if p.is_file() and ext in text_exts and p.stat().st_size <= 50 * MIB:
                    _scan("tree", p.relative_to(rd).as_posix(), p.read_bytes(), ext)
        except Exception as exc:
            code = f"tree_unreadable:{type(exc).__name__}"
            if code not in violations:
                extra.append(code)
    if tgz_path is not None and Path(tgz_path).is_file():
        try:
            with tarfile.open(Path(tgz_path), "r:*") as tf:
                for mem in tf.getmembers():
                    ext = PurePosixPath(mem.name).suffix.lower()
                    if mem.isfile() and mem.size <= 50 * MIB and ext in text_exts:
                        fh = tf.extractfile(mem)
                        if fh is not None:
                            _scan("member", mem.name, fh.read(), ext)
        except Exception as exc:
            code = f"tgz_unreadable:{type(exc).__name__}"
            if code not in violations and code not in extra:
                extra.append(code)
    violations += extra
    ok = not violations
    return {
        "ok": ok,
        "rc": 0 if ok else 2,
        "status": "HYGIENE_OK" if ok else "HYGIENE_VIOLATION",
        "n_violations": len(violations),
        "violations": violations,
        "scanner": "frozen_wave1g_scan + w1h_v0_3_out_err_bodies_cr_bom_raw_gpu_uuid_unreadable_archive",
    }


# ---------------------------------------------------------------------------
# 4c. v0.3 published reason codes (Codex HF-P201, agy W1HFX-P2-02, SELF-240): fixed vocabulary, fixed before results
# ---------------------------------------------------------------------------

#: Scope tokens a published reason may start with (seed / arm side / input role / frozen 12c-vs-14c side / check family).
WAVE1H_REASON_SCOPES: frozenset[str] = frozenset({
    "s101", "s202", "s101_12c", "s101_14c", "s202_12c", "s202_14c", "A", "B", "recomputed", "sealed",
    "manifest", "tool_pins", "run_stamp", "reuse_input", "receipt", "t16", "recomputed_t16",
})

_LOADER_CODES: tuple[str, ...] = ("file_missing", "file_unreadable", "json_not_utf8", "json_duplicate_key",
                                  "json_nonfinite_value", "json_too_deep", "json_decode_error")
#: Exception class names that may follow a code (a fixed list, so the plan sha256 does not depend on the Python version;
#: any other type publishes the code without the name).
_EXC_NAMES: frozenset[str] = frozenset({
    "OSError", "PermissionError", "FileNotFoundError", "FileExistsError", "IsADirectoryError", "NotADirectoryError",
    "TimeoutError", "BrokenPipeError",
    "BlockingIOError", "InterruptedError", "ConnectionError", "ValueError", "TypeError", "KeyError", "IndexError",
    "AttributeError", "RuntimeError", "RecursionError", "MemoryError", "OverflowError", "ZeroDivisionError",
    "FloatingPointError", "ArithmeticError", "AssertionError", "EOFError", "UnicodeDecodeError", "UnicodeError",
    "LookupError", "NotImplementedError", "ImportError", "ModuleNotFoundError", "StopIteration", "Exception",
    "BadZipFile", "UnpicklingError", "ReadError", "CompressionError", "StreamError", "HeaderError",
})
_ORIGIN_PARITY_REASONS: tuple[str, ...] = (
    "invalid_origin_dict", "origin_fv_unconverged", "origin_percolating_non_bool", "origin_percolation_mismatch",
    "non_percolating_with_nonnull_tau2", "percolating_with_invalid_tau2", "origin_tau2_diff",
)
_PRESSURE_KEYS: tuple[str, ...] = ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa",
                                   "p_bot_hold_last25_gpa")
_PAIR_PRESSURE_TAGS: tuple[str, ...] = (
    "p_top_at_target_rel_target", "p_bot_at_target_rel_target", "p_top_hold_last25_rel_target",
    "p_bot_hold_last25_rel_target", "p_mean_at_target_rel_target", "p_mean_hold_last25_rel_target",
)


def _build_reason_codes() -> frozenset[str]:
    """Every code a published reason may carry after its scopes: this tool's own checks plus the heads of the frozen
    Wave 1G checks it calls.  A raw reason with no allowlisted head is published as 'unlisted_reason' (its text stays in
    the detail record), so an input number or string can never reach a published reason."""
    c: set[str] = set(_LOADER_CODES)
    c.update((
        # entry, manifest, pins, adopted tool set, run stamp
        "manifest_not_given", "manifest_unreadable", "manifest_malformed_line", "manifest_duplicate",
        "manifest_unexpected_entry", "manifest_missing", "manifest_tool_mismatch", "manifest_t16_pin_mismatch",
        "missing_producer_file", "producer_sha256_mismatch", "wave1g_tool_sha256_mismatch",
        "wave1g_tool_imported_from_other_directory", "mismatch",
        "adopted_tools_invalid", "adopted_tools_keys_not_manifest", "adopted_tools_not_hex:wave1h_tool_sha256",
        "adopted_tools_not_registered:wave1g_tool_sha256", "adopted_tools_not_registered:producer_sha256",
        "run_id_not_given", "run_id_invalid", "run_stamp_missing", "run_stamp_run_id_differs", "run_stamp_tool_differs",
        "refusal_record_beside_input", "reuse_binding_run_stamp_not_checked",
        # v0.4: JSON source digits (G1), the running tool (G3), the window rule name (G4), output writes (G2)
        "json_decimal_out_of_range", "row_storage_raw_off_precision:t16_offset",
        "row_storage_raw_off_precision:voxel_load", "adopted_tools_not_running_tool:wave1h_tool_sha256",
        "window_chain:w1h_window_rule_not_own", "output_write_failed",
        # v0.5: every number from its source text (FIX-1), an output path without a name (FIX-2), the 12c recompute's
        # window rule name (FIX-4)
        "raw_number_underflow", "raw_number_out_of_range", "raw_number_not_float64", "raw_number_nonfinite",
        "raw_number_type", "output_write_failed:output_path_without_name", "recomputed_w1h_window_rule_not_own",
        # state file identity
        "npz_missing", "npz_unreadable", "npz_unknown_arm", "registered_grid:npz_nx_ny",
        "npz_grid_not_integer:nx", "npz_grid_not_integer:ny",
        "npz_geometry_not_registered:lx_um", "npz_geometry_not_registered:ly_um",
        # 12c reuse pins
        "not_a_reuse_arm", "receipt_missing", "receipt_sha256_not_pinned", "receipt_unreadable", "t16_missing",
        "t16_sha256_not_pinned", "t16_missing_c1r_roll", "t16_unreadable", "npz_sha256_or_bytes_not_pinned",
        # 12c recompute binding
        "sealed_t16_invalid", "recomputed_t16_missing_or_invalid", "recomputed_t16_not_a_registered_w1h_run",
        "recomputed_input_npz_not_pinned", "arm_mismatch", "offsets_not_16", "c1r_missing", "c1r_invalid",
        "c1r_status_class_differs",
        # t16 provenance (14c t16 and 12c recompute)
        "t16_invalid", "t16_arm_mismatch", "t16_rc_not_0", "missing_w1h_provenance_input_npz",
        "t16_input_npz_not_receipt_state", "t16_input_npz_sha256_after_differs", "t16_input_npz_bytes_invalid",
        "t16_input_npz_bytes_not_file", "t16_input_npz_bytes_after_missing", "t16_input_npz_bytes_after_differs",
        "t16_tool_not_adopted:tools_missing",
        # own window, window chain (F2), registered grid (F6), layers, stored rows (F1)
        "window_rule:missing_tau2_geom16", "window_rule:window_fields_missing", "window_rule:window_box_not_own",
        "window_rule:not_own_grid", "window_rule:state_not_load", "window_rule:r_gb_not_zero",
        "window_chain:t16_window_invalid", "window_chain:w1h_window_missing", "window_chain:w1h_window_invalid",
        "window_chain:w1h_window_not_t16_window", "window_chain:w1h_window_grid_not_t16",
        "window_chain:npz_window_not_t16_window",
        "registered_grid:invalid_receipt", "registered_grid:receipt_grid", "registered_grid:receipt_grid_z",
        "registered_grid:receipt_dx_um", "registered_grid:voxel_load_missing", "registered_grid:voxel_load_vox_grid",
        "registered_grid:voxel_load_tau_grid_missing", "registered_grid:voxel_load_tau_grid_not_vox_grid",
        "registered_grid:voxel_load_dx_um", "registered_grid:t16_missing", "registered_grid:t16_vox",
        "layers:invalid_receipt", "layers:t16_w1h_window_invalid", "layers:receipt_load_target_nz_expected_invalid",
        "layers:receipt_load_target_nz_expected_missing", "layers:missing_layer_record", "layers_mismatch",
        "row_storage_inconsistent:t16_offset", "row_storage_inconsistent:voxel_load",
        "row_storage_off_precision:t16_offset", "row_storage_off_precision:voxel_load",
        "registered_constant:invalid_receipt", "pair_common:invalid_receipt", "required_field:invalid_receipt",
        # evaluator
        "invalid_receipt_type", "state_npz_sha256_not_reuse_pin", "reuse_input_pins_not_checked", "reuse_binding_not_ok",
        "reuse_binding_missing", "reuse_inputs_missing", "t16_test_only", "t16_not_a_registered_w1h_run",
        "pack_sha256_mismatch", "seeds_pack_sha256_not_distinct", "state_npz_sha256_not_distinct", "d_phi", "d_f_am",
        "unhandled_eval_exception",
        # RUN_TAU2_16
        "not_a_wave1h_arm", "tool_or_producer_pins_mismatch", "manifest_mismatch", "expected_npz_sha256_not_hex64",
        "expected_npz_sha256_required_for_14c", "expected_npz_sha256_not_registered_pin", "npz_metadata_unreadable",
        "npz_metadata_invalid", "npz_cells_not_arm_cells", "ram_preflight", "npz_sha256_not_registered_pin",
        "npz_bytes_not_registered_pin", "npz_sha256_not_expected", "frozen_estimator_exception",
        "frozen_estimator_returned_non_dict", "frozen_estimator_refused", "input_npz_missing_after_run",
        "input_npz_unreadable_after_run", "input_npz_changed_during_run", "tool_files_changed_during_run",
        "fv_not_converged_on_at_least_one_offset",
        # receipt validation (this tool's 14c version and the frozen Wave 1G one for 12c)
        "arm_role_name_mismatch", "unregistered_w1h_arm_name", "unregistered_arm_name", "npz_ram_preflight_refused",
        "npz_ram_preflight_refused:REFUSED_INSUFFICIENT_RAM", "npz_load_error",
        "npz_load_error:missing_required_npz_field", "npz_load_error:invalid_or_nonfinite_npz_field",
        "npz_load_error:invalid_or_empty_npz_field", "label_mismatch", "physics_result_not_false",
        "stage3_go_not_false", "three_dimensional_go_not_false", "dens_gen_mismatch", "am_model_mismatch",
        "box_um_mismatch", "n_am_mismatch", "n_se_mismatch", "target_gpa_mismatch", "damp_load_dev_zeta_mismatch",
        "damp_unload_zeta_mismatch", "damp_load_dev_mismatch", "damp_unload_mismatch", "cells_mismatch", "seed_mismatch",
        "mu_am_se_mismatch", "platen_mach_mismatch", "grid_origin_shift_mismatch", "invalid_v_wall",
        "v_wall_clock_mismatch", "invalid_state_npz_sha256", "state_npz_sha256_file_mismatch",
        "g0_state_npz_sha256_pin_mismatch", "missing_voxel_load", "se_grain_ids_invalid", "voxel_downsample_not_1",
        "load_fv_not_converged", "voxel_load_se_percolating_non_bool", "pin_mismatch", "non_integer_sz",
        "floor_plane_k_mismatch", "floor_plane_box_vs_z_floor_box_mismatch", "floor_plane_box_not_registered",
        "invalid_w_ext_load", "nonfinite_hold_servo_max_abs_v_over_vslow",
        # frozen completion classification (registered arm names published as 'arm')
        "invalid_receipt", "arm_unknown_status", "missing_or_invalid", "missing", "invalid_type",
        "arm_pass_with_recontact_field", "arm_inconsistent_record", "arm_incomplete_not_recontact_only",
        # frozen two-stage servo heights
        "missing_or_invalid_box_um", "missing_or_invalid_grid_and_cells", "dx_um_mismatch", "missing_z_floor_box",
        "z_floor_um_mismatch", "empty_or_missing_trace", "missing_z_at_target_box", "missing_trace_load_target_rows",
        "invalid_trace_load_target_z_lid_um", "target_height_mismatch", "missing_hold_end_height_fields",
        "hold_end_z_lid_mismatch", "missing_trace_hold_servo_rows", "invalid_trace_hold_servo_z_lid_um",
        "hold_end_trace_mismatch", "hold_end_voxel_mismatch", "hold_end_npz_mismatch", "se_floor_penetration",
        "am_floor_penetration",
        # frozen per-arm tau2 check and C1R record check
        "missing_tau2_geom16", "tau2_offsets_or_fv_unconverged", "tau2_offsets_missing_or_len_not_16",
        "tau2_status_mismatch_vs_offsets", "tau2_counts_mismatch_vs_offsets", "tau2_geom16_value_mismatch_vs_offsets",
        "recomputed_origin_parity_TECH_ERROR", "recomputed_origin_matched_non_percolating", "missing_origin_parity",
        "origin_parity_TECH_ERROR", "origin_parity_invalid_non_perc_record", "origin_matched_non_percolating",
        "origin_parity_invalid_ok_record", "origin_parity_unknown_status", "origin_parity_invalid_type",
        "missing_c1r_roll", "tau2_geom16_TECH_ERROR", "tau2_geom16_inconsistent_hold",
        "tau2_geom16_non_percolating_HOLD", "tau2_geom16_inconsistent_ok", "tau2_geom16_unknown_status",
        "c1r_invalid_type", "c1r_arm_mismatch", "c1r_invalid_tol", "c1r_exact_nonzero_rel_tau2",
        "c1r_exact_nonzero_abs_phi", "c1r_within_tol_rel_tau2_violation", "c1r_within_tol_abs_phi_violation",
        "c1r_non_perc_not_allowed", "c1r_non_perc_nonnull_rel", "c1r_non_perc_abs_phi_violation",
        "c1r_matched_non_percolating", "c1r_TECH_ERROR",
        # frozen mechanical / pair-pressure / transport results (published only with a GO / HOLD result)
        "did_not_reach_target", "missing_target_gpa", "ke_am_over_wext_target", "ke_se_over_wext_target",
        "rel_tau2_geom16",
    ))
    c.update(f"{k}:{e}" for k in ("receipt", "t16", "recomputed_t16") for e in _LOADER_CODES)
    c.update(f"receipt_{e}" for e in _LOADER_CODES)
    c.update(f"t16_{e}" for e in _LOADER_CODES)
    for k in ("name", "cells_per_d_se", "seed", "pack_sha256", "label", "state_npz_sha256"):
        c.add(f"receipt_field_mismatch:{k}")
    for k in ("arm", "state", "r_gb", "rc", "status", "tau2_geom16"):
        c.add(f"t16_field_mismatch:{k}")
    for k in _NPZ_GEOMETRY_MEMBERS + tuple(k for k, _ in _NPZ_IDENTITY_MEMBERS):
        c.update((f"npz_field_missing:{k}", f"npz_field_invalid:{k}"))
    for k, _ in _NPZ_IDENTITY_MEMBERS:
        c.add(f"npz_identity_mismatch:{k}")
    for k in _BINDING_TOP_KEYS:
        c.add(f"field_differs:{k}")
    for k in _BINDING_OFFSET_KEYS:
        c.add(f"offset_differs:{k}")
    for k in ("wave1h_tool_sha256", "wave1g_tool_sha256", "producer_sha256"):
        c.add(f"t16_tool_not_adopted:{k}")
    for k in WAVE1H_REGISTERED_CONSTANTS:
        c.update((f"registered_constant_missing:{k}", f"registered_constant_mismatch:{k}"))
    for k in WAVE1H_PAIR_COMMON_KEYS:
        c.update((f"pair_common_field_missing:{k}", f"pair_common_field_differs:{k}"))
    for k in WAVE1H_REQUIRED_GATE_FIELDS:
        c.add(f"required_field:{k}")
    for k in WAVE1H_GATE_STORAGE_DIGITS:
        c.add(f"raw_storage_off_precision:{k}")
    for k in w1g.WAVE1G_PINNED_SERVO:
        c.add(f"pin_mismatch:{k}")
    for k in ("phi_deformed_j_load", "f_am_top_hold_end"):
        c.add(f"missing_{k}")
    for k in _PRESSURE_KEYS:
        c.update((f"missing_{k}", f"{k}_rel"))
    c.update(_PAIR_PRESSURE_TAGS)
    for r in _ORIGIN_PARITY_REASONS:
        c.add(f"recomputed_origin_parity_TECH_ERROR:{r}")
    for e in _EXC_NAMES:
        c.update((f"npz_unreadable:{e}", f"npz_load_error:{e}", f"frozen_estimator_exception:{e}",
                  f"unhandled_eval_exception:{e}", f"output_write_failed:{e}"))
    return frozenset(c)


WAVE1H_REASON_CODES: frozenset[str] = _build_reason_codes()
_CODE_TOKEN_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_REGISTERED_ARM_RE = re.compile(
    "|".join(re.escape(n) for n in sorted(list(WAVE1H_NEW_ARMS) + list(WAVE1H_REUSE_12C), key=len, reverse=True))
)


def reason_code_w1h(raw: Any) -> str:
    """Published form of a raw reason: its leading scopes (WAVE1H_REASON_SCOPES) + the longest ':'-joined run of leading
    identifier tokens that is an allowlisted code (WAVE1H_REASON_CODES), else 'unlisted_reason'.  Registered arm names
    read as 'arm'; a token stops at the first character that is not part of an identifier (=, (, quote, space, ...).
    The output is always drawn from the two finite sets, so no input number or string can be carried into it."""
    s = _REGISTERED_ARM_RE.sub("arm", str(raw))
    parts = s.split(":")
    scopes: list[str] = []
    while len(parts) > 1 and parts[0] in WAVE1H_REASON_SCOPES:
        scopes.append(parts.pop(0))
    heads: list[str] = []
    for tok in parts:
        m = _CODE_TOKEN_RE.match(tok)
        if m is None:
            break
        heads.append(m.group(0))
        if m.end() != len(tok):
            break
    for n in range(len(heads), 0, -1):
        cand = ":".join(heads[:n])
        if cand in WAVE1H_REASON_CODES:
            return ":".join(scopes + [cand])
    return ":".join(scopes + ["unlisted_reason"])


def reason_codes_w1h(raws: Any) -> list[str]:
    """Published reason list: each raw reason as its code, first occurrence kept (order preserved)."""
    out: list[str] = []
    for r in raws if isinstance(raws, (list, tuple)) else []:
        code = reason_code_w1h(r)
        if code not in out:
            out.append(code)
    return out


def _valid_run_id(run_id: Any) -> bool:
    return isinstance(run_id, str) and WAVE1H_RUN_ID_RE.fullmatch(run_id) is not None


def _detail_path(record_path: Path) -> Path:
    """Detail record next to a published record: <name>.json -> <name>.detail.json (inside the A-1 viewing boundary)."""
    p = Path(record_path)
    stem = p.name[:-5] if p.name.endswith(".json") else p.name
    return p.with_name(stem + ".detail.json")


def _json_safe(x: Any) -> Any:
    """Detail records are written whatever they hold: non-finite floats as text, unknown types as their type name.
    v0.5 (agy W1HV04-P3-01): a Decimal (an API value) as its own text, digits kept ('4.5900', 'NaN')."""
    if isinstance(x, dict):
        return {str(k): _json_safe(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_json_safe(v) for v in x]
    if x is None or isinstance(x, str):
        return x
    if isinstance(x, (bool, np.bool_)):
        return bool(x)
    if isinstance(x, (int, np.integer)):
        return int(x)
    if isinstance(x, (float, np.floating)):
        return float(x) if math.isfinite(float(x)) else str(float(x))
    if isinstance(x, Decimal):
        return str(x)
    if isinstance(x, Path):
        return x.name
    return type(x).__name__


class _OutputWriteFailed(Exception):
    """v0.4 (Codex H2F-P201): an output (record file or console) could not be written.  Carries the exception type
    name only - an OS error message names the path; main() turns it into one fixed-code record and rc 2.
    v0.7 FIX-3 (Codex H6-P202, agy W1HV06-P2-01): and the standard stream whose write failed (None for a record file or
    a stream that was closed before the start), so that main() neither writes to it again nor leaves its buffer for the
    interpreter's exit-time flush."""

    def __init__(self, exc_name: str, stream: Any = None) -> None:
        super().__init__(exc_name)
        self.exc_name = exc_name
        self.stream = stream


#: v0.5 (Codex H4-P201, agy W1HV04-P2-02): last path parts that are no file name ('.' and '' both read '' in pathlib).
_NO_FILE_NAME_PARTS: frozenset[str] = frozenset({"", ".", ".."})


def _require_output_name_w1h(path: Any) -> None:
    """v0.5 FIX-2: an output path must end in a file name - '.', '/', '' and '..' made the detail path or the refusal
    marker with Path.with_name outside the write guard (rc 1, traceback with the tool path).  Checked before any path
    is made from it or anything is computed; else _OutputWriteFailed('output_path_without_name').

    v0.6 FIX-3 (Codex H5-P201; ledger proposal W1HIC-P201): the command line gives the output as text, and the text is
    read before it becomes a path - pathlib drops a trailing separator and a last '.' ('marker/.' and 'marker/' both
    read 'marker', whose file VERIFY_REUSE then overwrote and beside which RUN_TAU2_16 wrote two records).  The text's
    last part after the last path separator must be a name: '', '.' or '..' (a text that ends in a separator has the
    last part '') is no file name.  A Path given in code is read by its name as before."""
    if path is None:
        return
    if isinstance(path, str):
        last = path
        for sep in (os.sep, os.altsep):
            if sep:
                last = last.rsplit(sep, 1)[-1]
        if last in _NO_FILE_NAME_PARTS:
            raise _OutputWriteFailed("output_path_without_name")
        return
    if Path(path).name in _NO_FILE_NAME_PARTS:
        raise _OutputWriteFailed("output_path_without_name")


def _write_json_out_w1h(path: Path, obj: Any) -> None:
    """Atomic JSON record write (frozen Wave 1G writer); any failure -> _OutputWriteFailed (no path, no traceback)."""
    try:
        w1g.write_json_atomic(Path(path), obj)
    except Exception as exc:  # parent path an ordinary file, a directory at the path, no permission, no space ...
        raise _OutputWriteFailed(type(exc).__name__) from None


def _print_console_w1h(obj: Any, **dumps_kw: Any) -> None:
    """One console line (the same text print(json.dumps(obj, **dumps_kw)) wrote); a closed or broken stdout ->
    _OutputWriteFailed."""
    text = json.dumps(obj, **dumps_kw)
    out = sys.stdout
    try:
        out.write(text + "\n")
        out.flush()
    except Exception as exc:  # closed / broken standard output
        raise _OutputWriteFailed(type(exc).__name__, out) from None


def _write_detail_json(path: Path, obj: Any) -> None:
    _write_json_out_w1h(Path(path), _json_safe(obj))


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
    # v0.3 (agy W1HFX-P2-03): the plane is the registered k_exp / nx (7 / 280 for 14c), within the 6-digit receipt
    # tolerance; a record moved as a whole to another floor no longer passes on its own consistency
    floor_reg = float(k_exp) / float(WAVE1H_REGISTERED_GRID_XY[int(spec["cells_per_d_se"])][0])
    fpb = receipt.get("floor_plane_box")
    if not (w1g._is_finite_num(fpb) and abs(float(fpb) - floor_reg) <= WAVE1H_WINDOW_ABS_TOL_BOX):
        errs.append("floor_plane_box_not_registered")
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
    run_id: str | None = None,
) -> dict[str, Any]:
    tech: list[str] = []
    mech: list[str] = []
    trans: list[str] = []
    t12, t14 = f"{seed_tag}_12c", f"{seed_tag}_14c"
    # v0.8 FIX-2 (Codex H7-P201): the top level by type() - isinstance() would look the value's own __class__ up
    if not (issubclass(type(a12), dict) and issubclass(type(a14), dict)):
        return {"seed_tag": seed_tag, "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR",
                "tech_reasons": [f"{seed_tag}:invalid_receipt_type"], "mech_reasons": [], "transport_reasons": [],
                "d_phi_deformed_j_load": None, "d_f_am_top_hold_end": None, "rel_tau2_geom16": None,
                "pair_pressure_parity": {}, "qc": {}, "window": {}, "npz_checked": {"12c": False, "14c": False}}
    # v0.5 FIX-1 (Codex H4-P101, agy W1HV04-P2-01): every number of both records under the general rule and the gate
    # fields' stored digits before any frozen check of this pair sees them; a pair that fails goes no further (no
    # comparison number, not even in the detail record) - the CLI refuses such a file at its entry already.  The
    # transport rows' stored-digit codes are listed with it (their v0.4 rule, digits part only).  v0.6 (Codex H5-P301,
    # wording): that pair's scientific comparison and state-file checks are skipped; the completion class of the
    # returned record (evaluate_w1h_refine_12c_14c) is still computed for every arm.
    raw = [f"{t12}:{e}" for e in raw_number_errors_w1h(a12, kind="receipt")]
    raw += [f"{t14}:{e}" for e in raw_number_errors_w1h(a14, kind="receipt")]
    if raw:
        raw += check_rows_storage_w1h(a12, tag=t12, interval=False) + check_rows_storage_w1h(a14, tag=t14, interval=False)
        return {"seed_tag": seed_tag, "arm_12c": name_12c, "arm_14c": name_14c,
                "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR",
                "tech_reasons": raw, "mech_reasons": [], "transport_reasons": [],
                "d_phi_deformed_j_load": None, "d_f_am_top_hold_end": None, "rel_tau2_geom16": None,
                "tau2_geom16_12c": None, "tau2_geom16_14c": None, "pair_pressure_parity": {},
                "reuse_binding_status": binding.get("status") if isinstance(binding, dict) else None,
                "qc": {}, "window": {}, "npz_checked": {"12c": False, "14c": False}}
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
        tech.append(f"{seed_tag}_12c:reuse_binding_{'missing' if b_status is None else 'not_ok'}")
    elif run_id is not None and binding.get("run_id") != run_id:
        # v0.3 (Codex H-P201 residual): the 12c recompute was bound without this run's stamp
        tech.append(f"{seed_tag}_12c:reuse_binding_run_stamp_not_checked")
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
                                     npz_bytes=npz_bytes14, adopted_tools=adopted_tools, tag=t14, run_id=run_id)
    # v0.3 (Codex HF-P102): the 14c state file, t16 window and w1h_window are one float pair
    tech += check_window_chain_w1h(a14, npz_meta=metas["14c"], tag=t14)
    if a12.get("pack_sha256") != a14.get("pack_sha256"):
        tech.append(f"{seed_tag}:pack_sha256_mismatch")
    # v0.2 technical gates on both arms (thresholds / tau2_geom16 definition untouched)
    rows_pass = True
    for rec, cells, tag, side in ((a12, 12, t12, "12c"), (a14, 14, t14, "14c")):
        tech += check_registered_grid_w1h(rec, cells=cells, tag=tag, npz_meta=metas[side])
        tech += check_layers_w1h(rec, npz_meta=metas[side], tag=tag)
        row_errs = check_rows_storage_w1h(rec, tag=tag)
        tech += row_errs
        rows_pass = rows_pass and not row_errs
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
    if rows_pass:
        t_tech, t_hold, rel_t2 = w1g._tau2_pair_rel_w1g(
            a12, a14, name_a=name_12c, name_b=name_14c, tol=w1g.WAVE1G_THRESHOLDS["ref_rel_tau2"], prefix=f"{seed_tag}:"
        )
    else:
        # v0.4 (Codex H2F-P101, plan G1): only rows that pass the stored-precision rules reach the frozen transport
        # arithmetic; the pair is TECH_ERROR through the row reasons above and no transport number is made from them
        t_tech, t_hold, rel_t2 = [], [], None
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


_SEED_NUMBER_KEYS: tuple[str, ...] = ("d_phi_deformed_j_load", "d_f_am_top_hold_end", "rel_tau2_geom16",
                                      "tau2_geom16_12c", "tau2_geom16_14c")
_COMPLETION_WORDS = frozenset({w1g.COMPLETION_PASS, w1g.COMPLETION_RECONTACT_ONLY, w1g.COMPLETION_TECH})
#: v0.7 FIX-2: the arm fields the frozen completion classifier (w1g.classify_w1g_arm_completion) reads.
_COMPLETION_READ_KEYS: tuple[str, ...] = ("status", "verdict", "reached_target", "recontact_after_detach", "detached",
                                          "detach_stabilization_complete", "recontact_event_count", "nonfinite_count")


def _completion_class_w1h(tag: str, arm: Any) -> str:
    """v0.7 FIX-2 (Codex H6-P201, agy W1HV06-P3-01; ledger W1HJC-P201, W1HJA-P301): the returned record's completion
    class (A-9: computed for every arm) reads only values of the named types.  An arm that is not a plain dict, or whose
    fields read by the classifier hold a refused value, is TECH_ERROR without the classifier (v0.6: a status given as an
    array raised ValueError in the frozen classifier); a classifier that fails anyway is TECH_ERROR too.  A refused
    value elsewhere in the arm leaves the class to the classifier, as before."""
    if not _plain_dict_w1h(arm):
        return w1g.COMPLETION_TECH       # v0.6: the classifier's own invalid_receipt -> TECH_ERROR as well
    if not all(record_types_ok_w1h(arm[k]) for k in _COMPLETION_READ_KEYS if k in arm):
        return w1g.COMPLETION_TECH
    try:
        word = w1g.classify_w1g_arm_completion(tag, arm)["completion_class"]
    except Exception:  # noqa: BLE001 - e.g. a text subclass whose own comparison fails
        return w1g.COMPLETION_TECH
    return word if type(word) is str and word in _COMPLETION_WORDS else w1g.COMPLETION_TECH


#: v0.8 FIX-2: the frozen unload classifier's word for a record that is neither converged nor not (its word for {}).
_UNLOAD_FV_UNKNOWN_W1H = "UNLOAD_FV_UNKNOWN_REPORT_ONLY"


def _unload_fv_status_w1h(arm: Any) -> str:
    """v0.7 FIX-2: the report-only unload status (frozen w1g.classify_unload_fv_status, identity checks on
    voxel_unload.fv_converged / se_percolating) is given voxel_unload only when the frozen function can read it without
    running code of the record's own.  A refused value reads UNLOAD_FV_UNKNOWN_REPORT_ONLY (the frozen word for
    'neither converged nor not'); an arm that is no plain dict reads as a missing record, as before.
    v0.8 FIX-2 (Codex H7-P201; ledger W1HKC-P201): the frozen classifier is given a plain dict or None only - v0.7 also
    gave it a value of the named types that is no dict, and a text subclass whose own __class__ says dict
    (voxel_unload = TextMap('u')) made it call .get of a text: AttributeError outside every net, no record returned.
    The words are those of v0.7 for every value v0.7 returned a word for: a plain dict -> its word; a dict that is not
    plain or a refused value -> the word for {} (UNKNOWN); any other value (text, a number, a list, missing) and an arm
    that is no plain dict -> the word for None (MISSING - the classifier's word for every value that is no dict).  The
    evaluator still nets an exception from the frozen classifier (that arm's pair TECH_ERROR)."""
    if not _plain_dict_w1h(arm):
        return w1g.classify_unload_fv_status(None)
    vu = arm.get("voxel_unload")
    if _plain_dict_w1h(vu):
        return w1g.classify_unload_fv_status(vu)
    if type(vu) is dict or _value_kind_w1h(vu) == "refused":
        return w1g.classify_unload_fv_status({})
    return w1g.classify_unload_fv_status(None)


def _pair_failure_record_w1h(seed_tag: str, n12: str, n14: str, exc_name: str, binding: Any) -> dict[str, Any]:
    """v0.7 FIX-2: the pair record when the pair's checks raised anyway - a value of the named types whose own methods
    fail inside the frozen checks (a text subclass's __eq__): TECH_ERROR on both gates, no comparison number, the
    exception type name only (as the CLI's unhandled_eval_exception), no state file counted as checked."""
    st = binding.get("status") if _plain_dict_w1h(binding) else None
    return {"seed_tag": seed_tag, "arm_12c": n12, "arm_14c": n14,
            "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR",
            "tech_reasons": [f"{seed_tag}:unhandled_eval_exception:{exc_name}"], "mech_reasons": [],
            "transport_reasons": [], "d_phi_deformed_j_load": None, "d_f_am_top_hold_end": None,
            "rel_tau2_geom16": None, "tau2_geom16_12c": None, "tau2_geom16_14c": None, "pair_pressure_parity": {},
            "reuse_binding_status": st if type(st) is str else None,
            "qc": {}, "window": {}, "npz_checked": {"12c": False, "14c": False}}


def _seed_cross_checks_w1h(r101: Any, h1: Any, r202: Any, h2: Any) -> list[str]:
    """The two seeds' packing hashes must differ and the four state fingerprints must be distinct (Codex H-P104 / agy
    CE-6).  v0.7 FIX-2 (Codex H6-P201): compared only where the values are of the named types - a packing hash given as
    an array raised ValueError in v0.6 (that arm is TECH_ERROR through its type code); a comparison that fails anyway
    (a text subclass's own __eq__) reads 'not distinct' (fail closed); valid fingerprints are compared as exact str."""
    errs: list[str] = []
    if _plain_dict_w1h(r101) and _plain_dict_w1h(r202):
        p1, p2 = r101.get("pack_sha256"), r202.get("pack_sha256")
        if record_types_ok_w1h(p1) and record_types_ok_w1h(p2):
            try:
                same = bool(p1 == p2)
            except Exception:  # noqa: BLE001 - not shown distinct
                same = True
            if same:
                errs.append("seeds_pack_sha256_not_distinct")
    valid_shas: list[str] = []
    for a in (r101, h1, r202, h2):
        if _plain_dict_w1h(a):
            sha = a.get("state_npz_sha256")
            if _value_kind_w1h(sha) == "text" and w1g._is_hex64(sha):
                valid_shas.append(str.__str__(sha))      # an exact str (a str subclass's own hash is not called)
    if len(valid_shas) != len(set(valid_shas)):
        errs.append("state_npz_sha256_not_distinct")  # Codex H-P104 / agy CE-6: one state file used twice
    return errs


def _status_word_w1h(st: Any) -> str:
    """A binding status as a fixed word (the API caller's dict could hold any value)."""
    if st in ("OK", "TECH_ERROR"):
        return st
    return "missing" if st is None else "invalid"


def _public_seed_w1h(s: Any, *, seed_tag: str, n12: str, n14: str, withhold: bool) -> dict[str, Any]:
    s = s if isinstance(s, dict) else {}
    tech = reason_codes_w1h(s.get("tech_reasons") or [])
    npz_c = s.get("npz_checked") if isinstance(s.get("npz_checked"), dict) else {}
    if withhold:
        word = "TECH_ERROR" if tech else "WITHHELD_ON_TECH_ERROR"
        return {
            "seed_tag": seed_tag, "arm_12c": n12, "arm_14c": n14,
            "mechanical_verdict": word, "transport_verdict": word,
            "tech_reasons": tech, "mech_reasons": [], "transport_reasons": [],
            **{k: None for k in _SEED_NUMBER_KEYS},
            "pair_pressure_parity": {}, "reuse_binding_status": _status_word_w1h(s.get("reuse_binding_status")),
            "qc": {}, "window": {"rule": WAVE1H_WINDOW_RULE},
            "npz_checked": {"12c": bool(npz_c.get("12c")), "14c": bool(npz_c.get("14c"))},
        }
    pub = dict(s)
    pub.update(seed_tag=seed_tag, arm_12c=n12, arm_14c=n14, tech_reasons=tech,
               mech_reasons=reason_codes_w1h(s.get("mech_reasons") or []),
               transport_reasons=reason_codes_w1h(s.get("transport_reasons") or []),
               reuse_binding_status=_status_word_w1h(s.get("reuse_binding_status")))
    return pub


def _public_eval_record_w1h(full: dict[str, Any]) -> dict[str, Any]:
    """The published eval record (Codex HF-P201, agy W1HFX-P2-02, SELF-240, registration section 8-A A-1): reasons are
    fixed codes; on TECH_ERROR no comparison number and no mech / transport reason (they are results) - those stay in
    the detail record only.  A GO / HOLD record keeps its numbers (it is the result) with coded reasons."""
    withhold = full["mechanical_verdict"] == "TECH_ERROR" or full["transport_verdict"] == "TECH_ERROR"
    pub: dict[str, Any] = {k: full[k] for k in ("gate", *_flags().keys(), "auto_rerun_on_recontact", "auto_extend_16c",
                                                  "window_rule", "mechanical_verdict", "transport_verdict", "both_go",
                                                  "next_step")}
    pub["tech_reasons"] = reason_codes_w1h(full["tech_reasons"])
    pub["mech_reasons"] = [] if withhold else reason_codes_w1h(full["mech_reasons"])
    pub["transport_reasons"] = [] if withhold else reason_codes_w1h(full["transport_reasons"])
    seeds = full.get("seeds") if isinstance(full.get("seeds"), dict) else {}
    pub["seeds"] = {tag: _public_seed_w1h(seeds.get(tag), seed_tag=tag, n12=n12, n14=n14, withhold=withhold)
                    for tag, n12, n14 in WAVE1H_SEED_PAIRS}
    rb = full.get("reuse_binding") if isinstance(full.get("reuse_binding"), dict) else {}
    ri = full.get("reuse_inputs") if isinstance(full.get("reuse_inputs"), dict) else {}
    pub["reuse_binding"] = {}
    for arm in WAVE1H_REUSE_12C:
        b = rb.get(arm)
        b_reasons = b.get("reasons") if isinstance(b, dict) else None
        pub["reuse_binding"][arm] = {"status": _status_word_w1h(b.get("status") if isinstance(b, dict) else None),
                                     "reasons": reason_codes_w1h(b_reasons or [])}
    pub["reuse_inputs"] = {arm: reason_codes_w1h(ri.get(arm)) for arm in WAVE1H_REUSE_12C if isinstance(ri.get(arm), list)}
    pub["completion_class"] = {k: (v if v in _COMPLETION_WORDS else w1g.COMPLETION_TECH)
                               for k, v in full["completion_class"].items()}
    for k in ("tool_version", "tool_pins_ok", "npz_checked", "check_scope", "run_stamp_scope"):
        pub[k] = full[k]
    pub["numbers_withheld"] = withhold
    if not withhold:
        for k in ("unload_fv_status", "plan_sha256", "adopted_tools", "run_id"):
            pub[k] = full[k]
    return pub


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
    run_id: str | None = None,
    detail_sink: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """EVAL_W1H_REFINE_12C_14C: per seed 12c (reused G1/G3) vs 14c (H1/H2); strict AND over both seeds.

    Thresholds = Wave 1G Stage 1 (rel tau2_geom16 < 0.10, |dPhi| < 0.01, |df_AM| < 0.05, pair pressure < 0.10,
    target pressure < 0.15, KE/W_ext < 0.01); TECH_ERROR > SCIENTIFIC_HOLD > GO; no averaging across seeds.

    v0.2: adopted_tools = the tool set every t16 must come from (CLI: the adopted manifest; default: the live files);
    input_errors = entry errors from the CLI (strict JSON, manifest) as TECH reasons; producer / Wave 1G pins are
    re-checked here; the four state fingerprints must be distinct; check_scope says whether every state file was read.

    v0.3: a given adopted set must cover the manifest (agy W1HFX-P2-01); run_id = this run's stamp every 14c t16 and
    (through the binding) every 12c recompute must carry (Codex H-P201 residual; without it run_stamp_scope =
    NOT_CHECKED - the CLI always passes one); the verdicts are computed from the raw reasons, then the returned record is
    the published one (fixed reason codes; on TECH_ERROR no comparison number and no mech / transport reason) and the
    raw record (texts with numbers) is put into detail_sink when one is given (the CLI writes it to <out>.detail.json).

    v0.7 FIX-2 (Codex H6-P201, agy W1HV06-P3-01): the four records are read only through values of the named types -
    the completion class, the report-only unload status and the cross-seed checks skip refused values
    (_completion_class_w1h, _unload_fv_status_w1h, _seed_cross_checks_w1h), so a record of any shape gives a returned
    record instead of an exception; a pair whose checks raise anyway (a value of the named types whose own methods
    fail inside a frozen check - a text subclass's __eq__) is TECH_ERROR with the exception type name only
    (unhandled_eval_exception, as the CLI).  The other arguments (reuse_binding, reuse_inputs, input_errors,
    adopted_tools, paths, overrides, detail_sink) are the caller's own objects (the CLI builds them), not records.

    v0.8 FIX-1 / FIX-2 (Codex H7-P101 / H7-P201; registration section 8-A A-11): the four records are read through one
    plain copy each, made by type() alone here (_normalized_record_w1h) - every check below, the completion class and
    the report-only unload status included, reads that copy, so a str subclass whose own __class__ says dict or int is
    its plain text (what the CLI reads from the same JSON).  The unload status is read before the verdicts: a frozen
    check that raises there makes that arm's pair TECH_ERROR (unhandled_eval_exception) and a record is returned.
    """
    r101, h1, r202, h2 = (_normalized_record_w1h(x) for x in (r101, h1, r202, h2))
    rb = reuse_binding if isinstance(reuse_binding, dict) else {}
    ri = reuse_inputs if isinstance(reuse_inputs, dict) else {}
    seeds: dict[str, Any] = {}
    tech_all: list[str] = []
    pins_ok, _got, pin_errs = verify_pins_w1h()
    if not pins_ok:
        tech_all += [f"tool_pins:{e}" for e in pin_errs] or ["tool_pins:mismatch"]
    adopted = live_tool_fingerprints_w1h() if adopted_tools is None else adopted_tools
    tech_all += adopted_tools_errors_w1h(adopted)
    adopted_d = adopted if isinstance(adopted, dict) else {}
    run_ok = run_id is not None and _valid_run_id(run_id)
    if run_id is not None and not run_ok:
        tech_all.append("run_stamp:run_id_invalid")
    if isinstance(input_errors, dict):
        for role in sorted(input_errors, key=str):
            tech_all += [f"{role}:{e}" for e in input_errors[role]]
    if reuse_binding is None:
        tech_all.append("reuse_binding_missing")
    if reuse_inputs is None:
        tech_all.append("reuse_inputs_missing")
    failed: set[str] = set()
    for (seed_tag, n12, n14), a12, a14, p12, p14 in zip(WAVE1H_SEED_PAIRS, (r101, r202), (h1, h2), (npz_r101, npz_r202), (npz_h1, npz_h2)):
        try:
            seeds[seed_tag] = _eval_pair_w1h(
                a12, a14, seed_tag=seed_tag, name_12c=n12, name_14c=n14,
                reuse_input_errors=ri.get(n12) if reuse_inputs is not None else None,
                binding=rb.get(n12), npz_12c=p12, npz_14c=p14, ram_preflight_override=ram_preflight_override,
                adopted_tools=adopted_d, run_id=run_id,
            )
        except Exception as exc:  # noqa: BLE001 - v0.7 FIX-2: a record value's own method failed in a frozen check
            seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))
            failed.add(seed_tag)
    arms = {"r101": r101, "h1": h1, "r202": r202, "h2": h2}
    # v0.8 FIX-2 (Codex H7-P201): the report-only unload status before the verdicts - a frozen check that raises there
    # makes that arm's pair TECH_ERROR (unhandled_eval_exception, as the CLI) and a record is still returned
    unload: dict[str, str] = {}
    for (seed_tag, n12, n14), tags in zip(WAVE1H_SEED_PAIRS, (("r101", "h1"), ("r202", "h2"))):
        for k in tags:
            try:
                unload[k] = _unload_fv_status_w1h(arms[k])
            except Exception as exc:  # noqa: BLE001 - a frozen check raised on a record value
                unload[k] = _UNLOAD_FV_UNKNOWN_W1H
                if seed_tag not in failed:
                    seeds[seed_tag] = _pair_failure_record_w1h(seed_tag, n12, n14, type(exc).__name__, rb.get(n12))
                    failed.add(seed_tag)
    for seed_tag in seeds:
        tech_all += seeds[seed_tag]["tech_reasons"]
    tech_all += _seed_cross_checks_w1h(r101, h1, r202, h2)    # v0.7 FIX-2: named-type values only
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
    full = {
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
        "unload_fv_status": unload,                                                             # v0.8 FIX-2
        "completion_class": {k: _completion_class_w1h(k, v) for k, v in arms.items()},       # v0.7 FIX-2
        "plan_sha256": wave1h_plan_sha256(),
        "tool_version": WAVE1H_TOOL_VERSION,
        "tool_pins_ok": bool(pins_ok),
        "adopted_tools": adopted,
        "npz_checked": npz_checked,
        "check_scope": "FULL" if all(npz_checked.values()) else "PARTIAL_NPZ_NOT_CHECKED",
        "run_stamp_scope": "THIS_RUN" if run_ok else "NOT_CHECKED",
        "run_id": run_id if run_ok else None,
    }
    if detail_sink is not None:
        detail_sink.clear()
        detail_sink.update(full)
    return _public_eval_record_w1h(full)


# ---------------------------------------------------------------------------
# 7. CLI
# ---------------------------------------------------------------------------

def _write_and_print(out: Path | None, obj: dict[str, Any]) -> None:
    if out is not None:
        _write_json_out_w1h(Path(out), obj)
    _print_console_w1h(obj, indent=2, ensure_ascii=False, allow_nan=False)


def _output_write_failure_record_w1h(step: str, exc_name: str) -> dict[str, Any]:
    """v0.4 (Codex H2F-P201): the one record printed when an output could not be written - fixed words and an
    allowlisted code (output_write_failed[:<exception type>]); no path, no number."""
    return {
        "step": step,
        "rc": 2,
        "status": "OUTPUT_WRITE_FAILED",
        "reason_codes": [reason_code_w1h(f"output_write_failed:{exc_name}")],
        "tool_version": WAVE1H_TOOL_VERSION,
        **_flags(),
    }


def _silence_stream_w1h(stream: Any) -> None:
    """v0.5 FIX-2 (Codex H4-P201): after a failed write the buffered text stays in the stream, and the interpreter's
    final flush would fail again ('Exception ignored', exit status 120 instead of 2) - stdout whenever it is
    block-buffered (a pipe whose reader has gone, without PYTHONUNBUFFERED), stderr when it shares that pipe (2>&1).
    Point the stream's file descriptor at the null device so that flush succeeds (the documented Python remedy for
    SIGPIPE / BrokenPipeError).  A stream without a descriptor (None after 1>&-, an in-process buffer) is left alone."""
    try:
        fd = stream.fileno()
    except Exception:  # noqa: BLE001 - no descriptor: nothing will be flushed to one
        return
    try:
        devnull = os.open(os.devnull, os.O_WRONLY)
        try:
            os.dup2(devnull, fd)
        finally:
            os.close(devnull)
    except OSError:
        pass


def _report_output_write_failure_w1h(step: str, exc_name: str, failed_stream: Any = None) -> int:
    """Print the failure record on stdout (stderr only when stdout itself is what failed); never raise; rc 2.
    v0.5: every stream whose write failed is silenced afterwards (_silence_stream_w1h) so the exit status stays 2.
    v0.7 FIX-3 (Codex H6-P202, agy W1HV06-P2-01; ledger W1HJC-P202, W1HJA-P201): failed_stream = the standard stream
    whose write failed first (from _OutputWriteFailed.stream) - it is not written again and it is silenced as well (v0.6
    silenced only the streams that failed while the record was written: a usage error whose stderr pipe had lost its
    reader left the usage text in stderr's buffer, the record went to stdout, and the interpreter's exit-time flush of
    stderr failed - exit status 120).  v0.7 FIX-5 (agy W1HV06-P2-02): a stream closed before the start (None) is
    skipped; with both closed nothing is written and the status is 2."""
    text = json.dumps(_output_write_failure_record_w1h(step, exc_name), indent=2, ensure_ascii=False, allow_nan=False)
    failed: list[Any] = [] if failed_stream is None else [failed_stream]
    for stream in (sys.stdout, sys.stderr):
        if stream is None or any(stream is f for f in failed):
            continue
        try:
            stream.write(text + "\n")
            stream.flush()
            break
        except Exception:  # noqa: BLE001 - nothing else can be reported
            failed.append(stream)
            continue
    for stream in failed:
        _silence_stream_w1h(stream)
    return 2


def _eval_console_w1h(pub: dict[str, Any]) -> dict[str, Any]:
    """EVAL_W1H console line (registration section 8-A A-1): completion / failure marker and fixed TECH codes only - no
    verdict word and no number (GO and SCIENTIFIC_HOLD both print rc 0; the verdict is in the eval file)."""
    tech = pub.get("mechanical_verdict") == "TECH_ERROR" or pub.get("transport_verdict") == "TECH_ERROR"
    return {
        "gate": "EVAL_W1H_REFINE_12C_14C",
        "rc": 2 if tech else 0,
        "completed": True,
        "tech_error": tech,
        "tech_reasons": list(pub.get("tech_reasons") or []) if tech else [],
        "check_scope": pub.get("check_scope"),
        "run_stamp_scope": pub.get("run_stamp_scope"),
        "tool_version": WAVE1H_TOOL_VERSION,
        **_flags(),
    }


def _cli_eval(a: argparse.Namespace) -> int:
    """EVAL_W1H entry: every JSON through the strict loader, the adopted manifest (fail closed when absent), then the
    evaluator.  Any exception is reported by its type only (Codex H-P203 / agy CE-10: the message can carry a path).

    v0.3: --run-id (absent -> TECH run_stamp:run_id_not_given) binds every Wave 1H t16 input (14c t16, 12c recompute)
    to this run; a refusal record <input>.refused.json beside such an input is TECH (an old success file next to a new
    refusal, Codex H-P201 residual).  --out = the published record, <out>.detail.json = the raw record (numbers and
    texts; inside the section 8-A A-1 viewing boundary), console = _eval_console_w1h.

    v0.4: each JSON input is read once and parsed twice (load_json_strict_twin_w1h); the stored-digit rule runs on the
    decimal twin's rows (raw_rows_off_precision_w1h).  A file that fails it is an entry error for its role (TECH_ERROR
    on both gates) and goes no further, like a file that fails to parse; a file that passes goes on as the unchanged
    float object (Codex H2F-P101, plan G1).  The detail record is written before the published record; a write failure
    leaves this function as _OutputWriteFailed (main prints the fixed code; Codex H2F-P201).

    v0.5 FIX-1: the twin check covers every number of each file (raw_number_errors_w1h: the general rule, and for a
    receipt the gate fields' stored digits), not only the rows; a failing file is refused the same way.  Where a refused
    file leaves a seed without its state-file check, check_scope reads PARTIAL_NPZ_NOT_CHECKED: if an input the
    evaluation itself uses is refused, that pair's state-file checks are skipped; if only the 12c recompute is refused,
    the pair is checked with the sealed t16 and is TECH_ERROR on both gates through the failed binding (check_scope
    FULL).  The output name is checked in _run_command_w1h before this function runs (FIX-2)."""
    out = Path(a.out)
    try:
        input_errors: dict[str, list[str]] = {}
        if getattr(a, "manifest", None) is None:
            adopted = live_tool_fingerprints_w1h()
            input_errors["manifest"] = ["manifest_not_given"]
        else:
            adopted, m_errs = verify_manifest_w1h(a.manifest)
            if m_errs:
                input_errors["manifest"] = list(m_errs)
        run_id = getattr(a, "run_id", None)
        if run_id is None:
            input_errors.setdefault("run_stamp", []).append("run_id_not_given")

        def _load(role: str, kind: str, path: Path) -> Any:
            obj, twin, err = load_json_strict_twin_w1h(path)
            if err is not None:
                input_errors.setdefault(role, []).append(f"{kind}:{err}")
                return obj
            # v0.4 rows rule + v0.5 FIX-1 every number of the file (general rule, gate fields' stored digits)
            raw_errs = raw_rows_off_precision_w1h(twin, kind=kind) + raw_number_errors_w1h(twin, kind=kind)
            if raw_errs:
                input_errors.setdefault(role, []).extend(f"{kind}:{e}" for e in raw_errs)
                return None         # only inputs whose source digits pass go on (no number is made from this file)
            return obj

        def _no_refusal_beside(role: str, path: Path) -> None:
            pth = Path(path)
            if pth.name in ("", ".", ".."):     # v0.5 FIX-2: no file name = a missing input (its loader code says so)
                return
            if pth.with_name(pth.name + ".refused.json").exists():
                input_errors.setdefault(role, []).append("refusal_record_beside_input")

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
            _no_refusal_beside(r12, recomp_p)
            binding[n12] = check_reuse_binding_w1h(t16_12, recomp, arm_name=n12, adopted_tools=adopted, run_id=run_id)
            rec12 = _load(r12, "receipt", rec12_p)
            recs[n12] = assemble_eval_input_w1h(rec12, t16_12) if isinstance(rec12, dict) and isinstance(t16_12, dict) else None
            h = "h1" if s == "101" else "h2"
            rec14 = _load(r14, "receipt", getattr(a, f"{h}_receipt"))
            t16_14 = _load(r14, "t16", getattr(a, f"{h}_t16"))
            _no_refusal_beside(r14, getattr(a, f"{h}_t16"))
            recs[n14] = assemble_eval_input_w1h(rec14, t16_14) if isinstance(rec14, dict) and isinstance(t16_14, dict) else None
        n = {tag: (n12, n14) for tag, n12, n14 in WAVE1H_SEED_PAIRS}
        sink: dict[str, Any] = {}
        res = evaluate_w1h_refine_12c_14c(
            recs[n["s101"][0]], recs[n["s101"][1]], recs[n["s202"][0]], recs[n["s202"][1]],
            reuse_binding=binding, reuse_inputs=reuse_inputs,
            npz_r101=a.r101_npz, npz_h1=a.h1_npz, npz_r202=a.r202_npz, npz_h2=a.h2_npz,
            adopted_tools=adopted, input_errors=input_errors, run_id=run_id, detail_sink=sink,
        )
        _write_detail_json(_detail_path(out), sink)     # v0.4: detail first - no published verdict without its detail
        _write_json_out_w1h(out, res)
        console = _eval_console_w1h(res)
        _print_console_w1h(console, indent=2, ensure_ascii=False, allow_nan=False)
        return int(console["rc"])
    except _OutputWriteFailed:
        raise
    except Exception as exc:
        code = f"unhandled_eval_exception:{type(exc).__name__}"
        err = {"gate": "EVAL_W1H_REFINE_12C_14C", **_flags(), "tool_version": WAVE1H_TOOL_VERSION,
               "mechanical_verdict": "TECH_ERROR", "transport_verdict": "TECH_ERROR", "both_go": False,
               "tech_reasons": [reason_code_w1h(code)], "mech_reasons": [], "transport_reasons": [],
               "numbers_withheld": True}
        _write_detail_json(_detail_path(out), {"exception_type": type(exc).__name__})
        _write_json_out_w1h(out, err)
        _print_console_w1h(_eval_console_w1h(err), indent=2, ensure_ascii=False, allow_nan=False)
        return 2


def _takes_color_w1h(fn: Any) -> bool:
    """Does the running argparse callable have a 'color' parameter (Python 3.14 and later)?  No version test."""
    try:
        return "color" in inspect.signature(fn).parameters
    except (TypeError, ValueError):
        return False


class _HelpFormatterW1H(argparse.HelpFormatter):
    """v0.6 FIX-5 (agy W1HV05-P2-01; ledger proposal W1HIA-P201): Python 3.14 argparse builds every help formatter as
    formatter_class(prog=...) - without the parser's colour switch - and the formatter's own colour default (on) asks
    the console (_colorize.can_colorize -> isatty) in __init__; ArgumentParser(color=False) did not reach it, so on a
    closed console the v0.5 parser still failed while it was being built (step CLI).  This formatter takes colour off
    itself wherever the running formatter has the switch (read when it is built)."""

    def __init__(self, *args: Any, **kw: Any) -> None:
        if _takes_color_w1h(argparse.HelpFormatter.__init__):
            kw["color"] = False
        super().__init__(*args, **kw)


class _ArgumentParserW1H(argparse.ArgumentParser):
    """v0.6 FIX-4 (Codex H5-P202, agy W1HV05-P3-01; ledger proposals W1HIC-P202, W1HIA-P301): argparse writes its help,
    usage and error texts through _print_message and swallows a failed write (exit status 0 or 1, nothing reported),
    and a help text left in a block-buffered stdout whose reader has gone was flushed only by the interpreter at exit,
    after argparse's own SystemExit had passed main()'s last flush (exit status 120, 'Exception ignored').  This parser
    writes and flushes at once; a failure leaves as _OutputWriteFailed, and main() prints the fixed-code record (step
    CLI, rc 2).  The sub-command parsers are of this class too (add_subparsers takes the parent's class)."""

    def _print_message(self, message: str, file: Any = None) -> None:
        """v0.7 FIX-5 (agy W1HV06-P2-02; ledger W1HJA-P202): argparse hands this the stream a text is for - stdout for
        help (print_help / print_usage read a missing file as sys.stdout), stderr for usage errors - so None here means
        that stream was closed before the start (1>&- / 2>&-: sys.stdout / sys.stderr is None).  The text then goes
        nowhere (v0.6 wrote it to stderr: help on stderr with status 0) and the result is the fixed-code record on the
        other stream (step CLI, rc 2).  v0.7 FIX-3: a failed write names its stream (_OutputWriteFailed.stream)."""
        if not message:
            return
        if file is None:
            raise _OutputWriteFailed("AttributeError")
        try:
            file.write(message)
            file.flush()
        except Exception as exc:  # noqa: BLE001 - a closed or broken console
            raise _OutputWriteFailed(type(exc).__name__, file) from None

    def error(self, message: str) -> Any:
        """v0.7 FIX-5 (agy W1HV06-P2-02): argparse's error() writes the usage line with print_usage(sys.stderr), which
        reads a missing stderr (2>&-) as stdout - the usage line then stood in front of the fixed-code record and stdout
        was no JSON.  With stderr closed the usage error is the fixed-code record alone (step CLI, rc 2); otherwise
        argparse's own error() runs unchanged (its usage text and status 2)."""
        if sys.stderr is None:
            raise _OutputWriteFailed("AttributeError")
        return super().error(message)


def _argparse_kw_w1h() -> dict[str, Any]:
    """v0.5 FIX-3 (agy W1HV04-P2-03): Python 3.14 argparse asks the console about colour (_colorize.can_colorize ->
    isatty) whenever it builds a help formatter, which add_argument does while the parser is being built; on a closed
    console that raised ValueError outside main()'s guard.  This tool never prints coloured help: colour off wherever
    argparse has the switch - read from the running argparse when the parser is built (no version test).
    v0.6 FIX-5: and the help formatter of every parser is _HelpFormatterW1H (the parser's switch does not reach the
    formatter's own default on 3.14)."""
    kw: dict[str, Any] = {"formatter_class": _HelpFormatterW1H}
    if _takes_color_w1h(argparse.ArgumentParser.__init__):
        kw["color"] = False
    return kw


def _build_parser_w1h() -> argparse.ArgumentParser:
    kw = _argparse_kw_w1h()
    ap = _ArgumentParserW1H(description="Suyoung 3D Wave 1H (12c <-> 14c) tool — v0.7", **kw)
    ap.add_argument("--check-w1h", action="store_true", help="registry + producer / frozen Wave 1G pins self-check")
    sub = ap.add_subparsers(dest="cmd")

    p_args = sub.add_parser("PRINT_ARM_ARGS", help="print the exact producer RUN_3WAY argv (JSON list) for a 14c arm",
                            **kw)
    p_args.add_argument("--arm", required=True, choices=sorted(WAVE1H_NEW_ARMS))
    p_args.add_argument("--out-dir", required=True)

    p_ram = sub.add_parser("PREFLIGHT_RAM", help="fail-closed CPU RAM gate (12c_compacted 32 GiB / 14c_compacted 56 GiB)",
                           **kw)
    p_ram.add_argument("--workload", required=True, choices=sorted(WAVE1H_RAM_MIN_GIB))

    p_vram = sub.add_parser("PREFLIGHT_VRAM", help="assigned-device + producer row-0 cap VRAM gate for 14c", **kw)
    p_vram.add_argument("--cells", type=int, required=True, choices=sorted(WAVE1H_VRAM_MIN_MIB))
    p_vram.add_argument("--device-id", required=True)
    p_vram.add_argument("--nvidia-smi-csv", default=None)
    p_vram.add_argument("--gpu-mem-gb", type=float, default=18.0)

    p_t16 = sub.add_parser("RUN_TAU2_16", help="fingerprinted own-window 16-offset tau2_geom16 + full-f64 C1R (load state)",
                           **kw)
    p_t16.add_argument("--npz", type=Path, required=True)
    p_t16.add_argument("--arm", required=True, choices=sorted(list(WAVE1H_NEW_ARMS) + list(WAVE1H_REUSE_12C)))
    p_t16.add_argument("--expect-npz-sha256", default=None,
                       help="expected state hash (required for a 14c arm: the sha256 recorded in its done file)")
    p_t16.add_argument("--manifest", type=Path, default=None,
                       help="adopted manifest; refuse before computing if the running code is not the adopted one")
    p_t16.add_argument("--run-id", default=None,
                       help="this run's id (one per CPU run, the same for every step); absent -> REFUSED_RUN_STAMP")
    p_t16.add_argument("--out", type=str, required=True)   # v0.6 FIX-3: the text is checked before it becomes a path

    p_ru = sub.add_parser("VERIFY_REUSE", help="12c reuse file pins (receipt raw or repo-masked, sealed t16, .npz)",
                          **kw)
    p_ru.add_argument("--arm", required=True, choices=sorted(WAVE1H_REUSE_12C))
    p_ru.add_argument("--receipt", type=Path, required=True)
    p_ru.add_argument("--t16", type=Path, required=True)
    p_ru.add_argument("--npz", type=Path, default=None)
    p_ru.add_argument("--out", type=str, default=None)     # v0.6 FIX-3 (text first, as above)

    p_ev = sub.add_parser("EVAL_W1H", help="EVAL_W1H_REFINE_12C_14C (two seeds, strict AND)", **kw)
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
    p_ev.add_argument("--run-id", default=None,
                      help="this run's id; every Wave 1H t16 input must carry it (absent -> TECH_ERROR)")
    p_ev.add_argument("--out", type=str, required=True)    # v0.6 FIX-3 (text first, as above)

    p_hyg = sub.add_parser("HYGIENE_CHECK", help="frozen Wave 1G scanner + .out / .err bodies + raw GPU UUIDs", **kw)
    p_hyg.add_argument("--root", type=Path, default=None)
    p_hyg.add_argument("--tgz", type=Path, default=None)
    return ap


def _run_command_w1h(ap: argparse.ArgumentParser, a: argparse.Namespace) -> int:
    if a.check_w1h:
        chk = run_self_check_w1h()
        _print_console_w1h(chk, indent=2, ensure_ascii=False)
        return 0 if chk["status"] == "CHECK_W1H_OK" else 2
    if a.cmd == "PRINT_ARM_ARGS":
        try:
            args = build_arm_cli_args_w1h(a.arm, out_dir=Path(a.out_dir))
        except (KeyError, ValueError) as exc:
            code = exc.args[0] if exc.args and isinstance(exc.args[0], str) else type(exc).__name__
            _print_console_w1h({"rc": 2, "status": "REFUSED", "reason": _reason_code(code)})
            return 2
        _print_console_w1h(args)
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
        # v0.3: the result file is the only place with numbers on success; a refusal writes the published record (codes)
        # to <out>.refused.json and the full one to <out>.refused.detail.json; the console is codes only either way
        _require_output_name_w1h(a.out)      # v0.5 FIX-2: before anything is computed or a path is made from it
        out = Path(a.out)                    # v0.6 FIX-3: the command-line text was checked first
        sink: dict[str, Any] = {}
        res = run_tau2_geom16_from_npz_w1h(a.npz, arm_name=a.arm, run_c1r=True, expect_npz_sha256=a.expect_npz_sha256,
                                           manifest_path=a.manifest, run_id=a.run_id, require_run_id=True,
                                           detail_sink=sink)
        if res.get("rc") == 0:
            _write_json_out_w1h(out, res)
            console = _public_t16_done_w1h(res, arm=a.arm)
        else:
            # v0.4: the refusal marker first (a failed retry stays visible beside the input), then its detail
            refused = out.with_name(out.name + ".refused.json")
            _write_json_out_w1h(refused, res)
            _write_detail_json(_detail_path(refused), sink)
            console = res
        _print_console_w1h(console, indent=2, ensure_ascii=False, allow_nan=False)
        return 0 if res.get("rc") == 0 else 2
    if a.cmd == "VERIFY_REUSE":
        _require_output_name_w1h(a.out)      # v0.5 FIX-2 (the record path is optional here)
        errs = verify_reuse_12c_inputs(a.arm, receipt_path=a.receipt, t16_path=a.t16, npz_path=a.npz)
        npz_checked = a.npz is not None
        status = "TECH_ERROR" if errs else ("OK" if npz_checked else "PARTIAL_OK_NPZ_NOT_CHECKED")
        res = {"arm": a.arm, "status": status, "npz_checked": npz_checked, "errors": reason_codes_w1h(errs),
               "tool_version": WAVE1H_TOOL_VERSION, **_flags()}
        _write_and_print(a.out, res)
        return 0 if not errs else 2
    if a.cmd == "EVAL_W1H":
        _require_output_name_w1h(a.out)      # v0.5 FIX-2: before the evaluation and before the detail path is made
        return _cli_eval(a)
    if a.cmd == "HYGIENE_CHECK":
        res = scan_hygiene_w1h(a.root, tgz_path=a.tgz)
        _print_console_w1h(res, indent=2, ensure_ascii=False)
        return int(res["rc"])
    ap.print_help()
    return 1


def main(argv: list[str] | None = None) -> int:
    """CLI entry.  v0.4 (Codex H2F-P201): an output write failure in any command (record file, detail record, console)
    ends here with one fixed-code record (status OUTPUT_WRITE_FAILED, rc 2): no traceback, no path, nothing on stderr.
    v0.5 (agy W1HV04-P2-03, Codex H4-P201): building the parser and reading the arguments are inside the guard too (a
    failure there = the same fixed-code record, step CLI; argparse's own usage exit stays as it is), and stdout is
    flushed once more before the exit status is returned, so a failure the console left in the buffer is reported here
    (rc 2) instead of by the interpreter at exit.
    v0.6 (Codex H5-P202, agy W1HV05-P3-01): the parser's own texts (help, usage, errors) are written and flushed at once
    by _ArgumentParserW1H, so a help text that cannot be written ends here as the fixed-code record (step CLI, rc 2)
    before argparse's SystemExit - buffered or not; a written help still exits 0 and a usage error 2 (argparse).
    v0.7 (Codex H6-P202, agy W1HV06-P2-01 / P2-02): the failed stream travels with the failure (FIX-3: not written
    again, silenced - exit status 2, not 120, when a usage error meets a broken stderr pipe), and a stream closed before
    the start takes no text and no record (FIX-5)."""
    try:
        ap = _build_parser_w1h()
        a = ap.parse_args(argv)
    except _OutputWriteFailed as exc:
        return _report_output_write_failure_w1h("CLI", exc.exc_name, exc.stream)
    except Exception as exc:  # noqa: BLE001 - e.g. Python 3.14 argparse asking a closed console about colour
        return _report_output_write_failure_w1h("CLI", type(exc).__name__)
    step = "CHECK_W1H" if a.check_w1h else (str(a.cmd) if a.cmd else "CLI")
    try:
        rc = _run_command_w1h(ap, a)
    except _OutputWriteFailed as exc:
        return _report_output_write_failure_w1h(step, exc.exc_name, exc.stream)
    out = sys.stdout
    if out is not None:
        try:
            out.flush()
        except Exception as exc:  # noqa: BLE001 - a console failure still in the buffer (print_help on a broken pipe)
            return _report_output_write_failure_w1h(step, type(exc).__name__, out)
    return rc


if __name__ == "__main__":
    sys.exit(main())
