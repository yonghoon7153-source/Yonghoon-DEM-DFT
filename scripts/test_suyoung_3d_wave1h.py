#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1H (12c <-> 14c refinement, two seeds) — draft v0.1.

Registration draft: docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md

Two kinds of tests:
  * Gap witnesses (class TestFrozenWave1GGapFor14c): they pass when the FROZEN Wave 1G tool behaves as
    observed and document why a new file was needed (the frozen tool is not edited):
      - 1G RAM workload for a 14c state = '12c_compacted' (32 GiB gate, weaker than the 14c lower bound)
      - 1G VRAM preflight refuses cells=14 ('unsupported_cells_per_d_se')
      - 1G receipt validation refuses any 14c arm name ('unregistered_arm_name')
      - 1G RUN_TAU2_16 output carries no input .npz fingerprint
  * Wave 1H requirements (all other classes), run against scripts/suyoung_3d_wave1h.py.

Heavy test (locked producer pre-Taichi path at the real 14c size, ~4.5 GB RAM, ~1 min) runs only with W1H_HEAVY=1.

v0.2 (two-window rebuttal W1H-PREREG-1215, tests written before the tool fix): classes TestV02* turn the
Codex (H-P101..H-P104, H-P201, H-P203) and agy (W1HPR-P1-01..03, P2-02..05) counterexamples into failing tests.
The shared fixture now writes the full grid-invariant receipt fields (real Wave 1G Stage 1 values), one state
fingerprint per arm (sha256 of the arm name) and the full v0.2 t16 provenance; test_11 feeds the same full
provenance to its positive binding control.  Every pre-v0.2 assertion is unchanged.
Honest record: after the tool fix a mutation run (each new check switched off once) left 8 checks without a test of
their own; sub-cases marked "mutation-test addition" were added then (stored tau2 below the phi / sigma interval,
1e999, the same wrong constant on both arms of a pair, a self-consistent wrong voxel_load grid, a state-file-only
layer mismatch, other-seed members in a distinct file, a valid non-percolating recompute C1R, bytes appended
during the run).

v0.3 (two-window narrow recheck W1H-FIX-RECHECK-1215, tests written before the tool fix): classes TestV03* turn
Codex HF-P101 / HF-P102 / HF-P201 and agy W1HFX-P2-01..04 / P3-01 (+ SELF-240, Codex H-P201 residual) into failing
tests.  The shared fixture now carries what a genuine v0.2+ record carries and v0.2 does not check: the registered
solver grid height (12c 232 / 14c 269), the t16 provenance bytes_after, the 14c t16 w1h_window record, and (only when
asked) the run stamp.  These fixture changes are neutral for v0.2.  Reason texts with numbers are now detail-only, so
the one v0.2 assertion that read a number from a reason (test_25 'npz_full_precision=149') reads it from the detail
record instead (public reason = the fixed code 'layers_mismatch').

v0.4 (two-window narrow recheck W1H-FIX2-RECHECK-1216, tests written before the tool fix): class TestV04* turns Codex
H2F-P101 / H2F-P201 and agy W1HFX2-P2-01 / P3-01 (ledger W1HGC-P101, W1HGC-P201, W1HGA-P201, W1HGA-P301) into failing
tests: the stored digits read from the JSON source text and from Decimal / Fraction values given to the API (no float
in between), a fixed code for an output write failure, the API adopted tool = the running tool, and the w1h_window rule
name.  No earlier test or fixture is changed.
Honest record: after the tool fix a mutation run (each new gate switched off once, 17 mutations) left 4 without a test
of their own; sub-cases marked "mutation-test addition" were added then (no number made from a refused file - detail
record and 12c binding -, trailing zeros beyond the stored digits, a closed console after the records were written).

v0.5 (two-window narrow recheck W1H-V04-RECHECK-1216, tests written before the tool fix): classes TestV05* turn Codex
H4-P101 / H4-P201 / H4-P301 and agy W1HV04-P2-01..03 / P3-01..02 (ledger W1HHC-P101, W1HHA-P201, W1HHC-P201,
W1HHA-P202, W1HHA-P203, W1HHA-P301, W1HHA-P302) into failing tests: every number of the JSON inputs read from its source
text (not only the transport rows), the same rule for Decimal / int / Fraction values given to the API and to the 12c
binding, an output path without a file name, a stdout pipe closed by its reader (block-buffered stdout), a Python 3.14
argparse that asks a closed console about colour (imitated on any Python), the detail-record text of a Decimal and the
12c recompute's window rule name.  No earlier test or fixture is changed.
Honest record: after the tool fix a mutation run (each new check switched off once, 25 mutations) left 2 without a test
of their own; sub-cases marked "mutation-test addition" were added then (a Decimal beyond the float64 range given to the
API, argparse help text left in the stdout buffer of a pipe whose reader has gone).  One same-class sub-case was added
after the tests-first commit too (test_57: stdout and stderr on one pipe whose reader has gone, exit status 2), and one
regression sub-case (test_56: a gate field holding a list or dict kept its required_field code - re-running Codex's
W1H-FIX-RECHECK-1215 verify.py on the first v0.5 draft found the stored-digit rule reading non-numbers).

v0.6 (two-window narrow recheck W1H-V05-RECHECK-1216, tests written before the tool fix): classes TestV06* turn Codex
H5-P101 / H5-P102 / H5-P201 / H5-P202 and agy W1HV05-P2-01 / P3-01 (ledger proposals W1HIC-P101, W1HIC-P102,
W1HIC-P201, W1HIC-P202, W1HIA-P201, W1HIA-P301) into failing tests: one rule for a JSON integer and its decimal and
exponent spellings (CLI and API, the same verdicts), named value types for the Python API (an extended-precision
NumPy float, a 0-d or n-d array, another NumPy scalar or a subclass whose text is another number is refused before any
float is made of it), an output name read from the command-line text before it becomes a path ('marker/.'), a help or
usage text that cannot be written (fixed-code record, exit status 2, buffered or not), and a Python 3.14 help formatter
whose own colour default asks the console (imitated on any Python).  One earlier test is changed: test_58's imitation
of the 3.14 ArgumentParser now hands the colour switch on to an argparse that takes it (on a real 3.14 it swallowed the
switch, so the imitation failed there for its own reason - agy W1HV05-P2-01); its expectations are unchanged.
Honest record: after the tool fix a mutation run (each new check switched off once, 18 mutations) left 1 without a test
of its own; sub-cases marked "mutation-test addition" were added then (an int subclass whose text is another number,
and a NumPy float64 NaN kept with the required-field check).  The API type rule was then narrowed from "a subclass
whose text is the same number" to exact types (a subclass's float() can differ from its str() too) and test_62 got
two sub-cases for it (a subclass with the float's own text, a NumPy float64 printed by NumPy's legacy mode as another
number); the last run (21 mutations) caught all.

v0.7 (narrow recheck W1H-V06-RECHECK-1216: Codex HOLD, agy GO; tests written before the tool fix): classes TestV07*
turn Codex H6-P101 / H6-P201 / H6-P202 and agy W1HV06-P2-01 / P2-02 / P3-01 (ledger W1HJC-P101, W1HJC-P201,
W1HJC-P202, W1HJA-P201, W1HJA-P202, W1HJA-P301) into failing tests: a value of an API record is a number, text or
container of exactly a named type before any container is walked (a tuple subclass that gives float() a number -
Codex's Reading / Printed - was walked as a container and then read as a number: GO / GO on a negative KE, the exact
transport tie turned to GO); a refused value is read no further (no float(), str(), comparison or hash on it; an object
array whose value overflows a float, a status or packing hash given as an array made the evaluator raise instead of
returning a record); a usage error whose stderr pipe has lost its reader (exit status 120 when stderr was buffered); a
standard stream closed before the start (1>&-: the help text went to stderr with status 0 or 1; 2>&-: argparse's usage
line went to stdout in front of the fixed-code record).  No earlier test or fixture is changed.
Honest record: one same-class sub-case was added with the tool fix (test_67: a text subclass - text by the A-9 types -
whose own comparison fails inside the frozen checks makes its pair TECH_ERROR, a record is returned).  After the tool
fix a mutation run (each new check switched off once, 28 mutations) left 8 without a test of their own; sub-cases
marked "mutation-test addition" were added then (test_67: a dict subclass whose lookups fail as the report-only unload
record, as one transport row and as the whole record; a refused packing hash not compared across the seeds; a state
fingerprint given as a text subclass whose own hash fails; test_68: a console whose write, or main()'s last flush,
fails once and then works).  With the tool fix, the row checks of a record that passed the type rule read it as v0.6
did (only a refused record is read through plain dicts alone), so the v0.5 trace of the numbers the verdict functions
read is unchanged.  The second run (the final tool, 28 mutations) caught 27; the one left (a closed standard stream
tried in the failure report instead of skipped) fails the same way and is reported the same way - an equivalent
mutation.

v0.8 (narrow recheck W1H-V07-RECHECK-1216: Codex HOLD on the direct Python API only; tests written before the tool
fix): class TestV08ApiEntryCopy turns Codex H7-P101 / H7-P201 (ledger W1HKC-P101, W1HKC-P201) into failing tests.  A
str subclass whose own __class__ says dict or int (Codex's TextMap / Record / TextCount / ReadCount) was text to the
v0.7 type walk (type()) but a dict or an int to the isinstance() checks and readers after it: a record given as such a
text carried a negative KE to GO / GO with all four state files checked, a 12c recompute whose C1R record was such a
text was bound OK, an integer field given '0.9' passed (int() of the text); voxel_unload given as such a text made the
report-only unload classifier raise outside every net (no record returned), and a top-level value that is no dict had
its own __class__ looked up once.  The CLI refuses all of these already (its records are plain JSON).  The tests ask
the two API entries (the evaluator, the 12c binding) to read every record through one plain copy made by type() alone:
a str subclass gives the verdicts of its plain text (what the CLI gives for the same JSON) and none of its own methods
is called; the top level is read by type() first; the unload classifier gets a plain dict or None only, and a frozen
check that raises there anyway makes that pair TECH_ERROR (unhandled_eval_exception) with a record returned.  One
earlier test is changed: test_67's sub-case of a text subclass whose own comparison fails (v0.7: its pair TECH_ERROR,
unhandled_eval_exception) now expects the plain record's verdicts.  No fixture is changed.
Honest record: after the tests-first commit and before the tool fix, three checks of the new tests were changed (on
v0.7 the same tests fail at the same first counterexamples): test_67's changed sub-case and test_70's NumPy str_ extra
field no longer ask the codes-only scan made for TECH_ERROR records (both results are GO and publish their numbers;
test_70 asks that the text is not in the result), and test_72's list shared 2**40 times over must end within 5 s
instead of 30 s.  A mutation run
on the tool fix (each new guard switched off once, 29 mutations) left 4 without a test of their own; sub-cases marked
"mutation-test addition" were added then (test_70: the sealed t16's own C1R record given as such a text, and the 14c
t16 of R101, R202 and H2 each given as such a text; test_71: the pair and then its unload check both raise - the pair
keeps its own failure; test_72: a dict key that is a text subclass, its own hash not called; test_73: the plan is the
adopted v0.7 plan - hash unchanged, the plan's tool_version v0.7 while the tool reads v0.8).  The second run (those 4
and 4 more - each of the four records left without its copy, one at a time) caught all 8.
"""
from __future__ import annotations

import contextlib
import copy
from decimal import Decimal
from fractions import Fraction
import gc
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tarfile
import tempfile
import types
from typing import NamedTuple
import unittest
from unittest import mock

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402

GIB = 1024 ** 3
MIB = 1024 ** 2

H1 = "w1h_m3_mu25_v0025_14c_s101"
H2 = "w1h_m3_mu25_v0025_14c_s202"
G1 = "w1g_m3_mu25_v0025_12c_s101"
G3 = "w1g_m3_mu25_v0025_12c_s202"
STAGE1_DIR = REPO / "docs" / "data" / "suyoung_3d_wave1g_stage1_20261214" / "return_406783"

PACK = {
    101: "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
    202: "99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68",
}

#: Grid-invariant receipt fields with the real Wave 1G Stage 1 values (same locked producer, same packing per seed;
#: identical in the 10c s202 / 12c s202 / 12c s101 receipts of docs/data/suyoung_3d_wave1g_stage1_20261214).
FIXTURE_COMMON: dict = {
    "arch": "cuda",
    "d_am_um": 6.0,
    "d_se_um": 1.0,
    "am_wt_actual": 0.80001,
    "n_fields": 12,
    "k_am": 4,
    "k_se": 8,
    "e_se_gpa": 22.06,
    "nu_se": 0.36,
    "sigma_y_se_gpa": 0.3,
    "e_am_gpa": 140.0,
    "nu_am": 0.25,
    "rho_am_rel": 2.95732,
    "mu_se_se": 0.0,
    "mu_am_am": 0.25,
    "hertz_e_rest": None,
    "beta_pos": 0.15,
    "dt_clock_ref": 0.00027371870613762314,
    "dens_g_cm3": {"AM": 4.85, "SE": 1.64, "VGCF": 2.0, "SuperP": 1.9, "PTFE": 2.2, "SDCP": 1.3, "SWCNT": 1.35},
    "dens_carried_from_gen1": ["VGCF", "SuperP", "PTFE", "SDCP", "SWCNT"],
    "se_vol_frac_target": 0.425066,
    "se_vol_frac_realized": 0.425054,
}
PRODUCER_FILES = ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py")
RAM = {"host_mem_avail_bytes": 400 * GIB}
#: Registered solver grid height grid[2] (registration section 2-1: 12c [240, 240, 232] = the real Wave 1G Stage 1
#: receipts; 14c [280, 280, 269] = direct locked-producer computation, re-run in the heavy test_16b).
GRID_Z = {12: 232, 14: 269}
#: One run stamp for the v0.3 run-binding tests (the server block exports one id for all CPU steps of a run).
TEST_RUN_ID = "w1h3_test_run_20261216"


def _import_w1h():
    import suyoung_3d_wave1h as w1h  # noqa: PLC0415
    return w1h


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tool_fingerprints() -> dict:
    """Hashes of the code files the tool imports (computed here, independently of the tool API)."""
    return {
        "wave1h_tool_sha256": _sha(SCRIPTS / "suyoung_3d_wave1h.py"),
        "wave1g_tool_sha256": _sha(SCRIPTS / "suyoung_3d_wave1g.py"),
        "producer_sha256": {fn: _sha(SCRIPTS / fn) for fn in PRODUCER_FILES},
    }


def _full_provenance(name: str, sha: str, nbytes: int) -> dict:
    """The v0.2 RUN_TAU2_16 provenance block of a genuine run (input before/after hash, size, tool fingerprints)."""
    return {
        "input_npz": {"name": name, "sha256": sha, "bytes": int(nbytes), "sha256_after": sha, "bytes_after": int(nbytes)},
        "tools": _tool_fingerprints(),
        "expect_npz_sha256_checked": True,
    }


def _window_record_test(zf: float, zt: float, nx: int, lx_um: float = 20.0) -> dict:
    """The own-window record a genuine RUN_TAU2_16 writes (w1h_window), recomputed here with the producer layer rule
    nz = max(4, round((zt - zf) * nx)); window_box = the same two floats as the t16 window_box."""
    dx = 1.0 / float(nx)
    h = (float(zt) - float(zf)) / dx
    nz = max(4, int(round(h)))
    dx_um = float(lx_um) / float(nx)
    return {"rule": "own_window_each_arm", "window_box": [float(zf), float(zt)], "nx": int(nx), "dx_um": dx_um,
            "h_over_dx_raw": h, "nz_used": nz, "rounding_residual_layers": nz - h,
            "continuous_height_um": (float(zt) - float(zf)) * float(lx_um), "voxel_extent_um": nz * dx_um,
            "fv_span_um": (nz - 1) * dx_um}


def _write_tiny_npz(path: Path, *, nx: int, lx_um: float, z_floor: float, z_top: float) -> None:
    """Tiny SE slab state that percolates (same pattern as the frozen Wave 1G test 13)."""
    ny = nx
    dx = 1.0 / nx
    n_sub_z = int(round((z_top - z_floor) / (dx / 2.0)))
    xs, ys, zs = np.meshgrid(
        (np.arange(nx * 2) + 0.5) * (dx / 2.0),
        (np.arange(ny * 2) + 0.5) * (dx / 2.0),
        z_floor + (np.arange(n_sub_z) + 0.5) * (dx / 2.0),
        indexing="ij",
    )
    se_pts = np.column_stack([xs.ravel(), ys.ravel(), zs.ravel()])
    pvol = (dx / 2.0) ** 3
    np.savez(
        path,
        se_pts_load=se_pts,
        se_gids=np.zeros(len(se_pts), dtype=np.int64),
        am_centers_load_box=np.zeros((0, 3), dtype=np.float64),
        am_radii_box=np.zeros((0,), dtype=np.float64),
        am_pts_load=np.zeros((0, 3), dtype=np.float64),
        am_gids=np.zeros((0,), dtype=np.int64),
        z_floor_box=np.array([z_floor], dtype=np.float64),
        z_after_load=np.array([z_top], dtype=np.float64),
        lx_um=np.array([lx_um], dtype=np.float64),
        ly_um=np.array([lx_um], dtype=np.float64),
        lz_um=np.array([lx_um], dtype=np.float64),
        nx=np.array([nx], dtype=np.int32),
        ny=np.array([ny], dtype=np.int32),
        dx=np.array([dx], dtype=np.float64),
        pvol_se_box=np.array([pvol], dtype=np.float64),
        pvol_am_box=np.array([pvol], dtype=np.float64),
    )


def _flag_map(argv: list[str]) -> dict[str, tuple[str, ...]]:
    """'--flag v1 [v2 ...]' -> {flag: (v1, ...)} (handles the 3-value --grid-origin-shift)."""
    out: dict[str, list[str]] = {}
    cur = None
    for tok in argv[1:]:
        if tok.startswith("--"):
            cur = tok
            out[cur] = []
        elif cur is not None:
            out[cur].append(tok)
    return {k: tuple(v) for k, v in out.items()}


class _Cwd:
    """Run a block inside a fresh temporary working directory (the producer main writes --out relative to it)."""

    def __enter__(self):
        self._td = tempfile.TemporaryDirectory()
        self._old = os.getcwd()
        os.chdir(self._td.name)
        return Path(self._td.name)

    def __exit__(self, *exc):
        os.chdir(self._old)
        self._td.cleanup()
        return False


def _make_arm_receipt(
    arm_name: str,
    *,
    cells: int,
    seed: int,
    label: str,
    tau2_g16: float = 5.0,
    phi_def: float = 0.7486,
    f_am_he: float = 0.81,
    p_top_t: float = 0.30017,
    p_bot_t: float = 0.29953,
    p_top_h25: float = 0.2829,
    p_bot_h25: float = 0.30033,
    load_perc: bool = True,
    load_fv_conv: bool = True,
    state_npz_sha256: str | None = None,
    with_provenance: bool = False,
    npz_bytes: int = 1000000,
    run_id: str | None = None,
) -> dict:
    """Generic Wave 1G/1H receipt + attached tau2_geom16 block (own-window, origin parity, C1R).

    state_npz_sha256 defaults to sha256(arm name), so every arm has its own state fingerprint.
    with_provenance (a Wave 1H t16) also writes the w1h_window record; run_id adds the v0.3 run stamp."""
    if state_npz_sha256 is None:
        state_npz_sha256 = hashlib.sha256(arm_name.encode("utf-8")).hexdigest()
    nx = 20 * cells
    dx = 1.0 / nx
    dx_um = 20.0 / nx
    k_floor = int(round(0.50 / dx_um))
    z_floor_box = float(k_floor) * dx
    z_at_target_box = 0.556
    nz_bed = int(round((0.555 - z_floor_box) / dx))
    z_after_load_box = z_floor_box + nz_bed * dx
    z_lid_at_target_um = (z_at_target_box - z_floor_box) * 20.0
    z_lid_hold_end_um = (z_after_load_box - z_floor_box) * 20.0
    v_wall = 0.015222440312762939
    tau2_single = round(tau2_g16, 4) if load_perc else None
    sigma_rel = round(0.3125 / tau2_g16, 6) if load_perc else 0.0
    offsets = [
        {
            "ox_dx": ox,
            "oy_dx": oy,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
        }
        for ox, oy in w1g.TAU2_16_OFFSETS
    ]
    ok = load_fv_conv and load_perc
    tau2_block = {
        "status": "OK" if ok else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
        "n_offsets": 16,
        "n_converged": 16 if load_fv_conv else 15,
        "n_percolating": 16 if load_perc else 0,
        "tau2_geom16": tau2_g16 if ok else None,
        "tau2_single": tau2_single,
        "offsets": offsets,
        "rc": 0,
        "arm": arm_name,
        "state": "load",
        "r_gb": 0.0,
        "vox_nx": nx,
        "vox_ny": nx,
        "window_box": [z_floor_box, z_after_load_box],
        "origin_parity": {
            "status": "OK" if ok else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
            "topology_parity": "MATCH_PERCOLATING" if ok else ("MATCH_NON_PERCOLATING" if load_fv_conv else "UNCONVERGED_OR_INVALID"),
            "abs_diff": 0.0 if ok else None,
        },
        "c1r_roll": {
            "arm": arm_name,
            "status": "EXACT_FULL_F64" if ok else ("SCIENTIFIC_HOLD_NON_PERCOLATING" if load_fv_conv else "TECH_ERROR"),
            "rel_tau2_raw": 0.0 if ok else None,
            "abs_phi_raw": 0.0 if load_fv_conv else None,
            "receipt_display_match": "EXACT_RECEIPT_4DP_5DP" if ok else None,
            "tol": 1e-6,
        },
    }
    if with_provenance:
        tau2_block["w1h_provenance"] = _full_provenance(f"{arm_name}.npz", state_npz_sha256, npz_bytes)
        tau2_block["w1h_test_only"] = False
        tau2_block["w1h_window"] = _window_record_test(z_floor_box, z_after_load_box, nx)
        if run_id is not None:
            tau2_block["w1h_run"] = {"run_id": run_id, "wave1h_tool_sha256": _tool_fingerprints()["wave1h_tool_sha256"]}
    rec = {
        **copy.deepcopy(FIXTURE_COMMON),
        "name": arm_name,
        "status": "AM_3WAY_PASS",
        "label": label,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "dens_gen": "lab20261014",
        "am_model": "full_mpm",
        "box_um": [20.0, 20.0, 18.0],
        "cells_per_d_se": cells,
        "grid": [nx, nx, GRID_Z[cells]],
        "dx_um": round(dx_um, 6),
        "n_am": 16,
        "n_se": 2555,
        "seed": seed,
        "mu_am_se": 0.25,
        "platen_mach": 0.0025,
        "grid_origin_shift_dx": [0.0, 0.0, 0.0],
        "pack_sha256": PACK[seed],
        "state_npz_sha256": state_npz_sha256,
        "bc_fix_generation": "w1f_route_ii_bc_v2",
        "floor_bc": "k_floor",
        "lid_bc": "linear",
        "lid_ramp_cells": None,
        "lid_control": "two_stage_servo",
        "lid_slow_trigger_frac": 0.75,
        "lid_slow_factor": 0.25,
        "lid_servo_kp": 0.5,
        "floor_plane_k": k_floor,
        "floor_plane_box": round(z_floor_box, 6),
        "z_floor_box": z_floor_box,
        "z_floor_um": round(z_floor_box * 20.0, 6),
        "z_at_target_box": z_at_target_box,
        "z_after_load_box": z_after_load_box,
        "z_lid_load_target_um": round(z_lid_hold_end_um, 6),
        "load_target_nz_expected": nz_bed,
        "target_gpa": 0.30,
        "damp_load_dev_zeta": 0.0,
        "damp_unload_zeta": 0.05,
        "v_wall": v_wall,
        "lid_v_slow": 0.25 * v_wall,
        "w_ext_load": 0.0153,
        "hold_servo_max_abs_v_over_vslow": 0.035,
        "reached_target": True,
        "detached": True,
        "detach_stabilization_complete": True,
        "nonfinite_count": 0,
        "recontact_after_detach": False,
        "recontact_event_count": 0,
        "verdict": {
            "real_load_reached": True,
            "u4_unload_clean": True,
            "finite_ok": True,
            "detach_ok": True,
            "stabilization_complete": True,
            "recontact_free": True,
            "u4_real_load_verified": True,
        },
        "p_top_at_target_gpa": p_top_t,
        "p_bot_at_target_gpa": p_bot_t,
        "p_top_hold_last25_gpa": p_top_h25,
        "p_bot_hold_last25_gpa": p_bot_h25,
        "ke_am_over_wext_target": 0.000249,
        "ke_se_over_wext_target": 0.00005,
        "phi_deformed_j_load": phi_def,
        "phi_at_target": phi_def + 0.003,
        "f_am_top_hold_end": f_am_he,
        "f_am_top_at_target": f_am_he - 0.002,
        "trace": [
            {"step": 1000, "phase": "load_target", "p_top_gpa": 0.10, "z_lid_um": z_lid_at_target_um + 1.0},
            {"step": 200000, "phase": "load_target", "p_top_gpa": p_top_t, "z_lid_um": z_lid_at_target_um},
            {"step": 200400, "phase": "hold_servo", "p_top_gpa": p_top_h25, "z_lid_um": z_lid_hold_end_um},
        ],
        "voxel_load": {
            "downsample_used": 1,
            "vox_grid": [nx, nx, nz_bed],
            "tau_grid": [nx, nx, nz_bed],
            "dx_um": round(dx_um, 6),
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
            "se_grain_ids_valid": True,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "contact_area_role": "diagnostic_only",
        },
        "voxel_unload": {"downsample_used": 1, "se_percolating": True, "fv_converged": True, "tau2_bulk_fv": 8.5},
        "tau2_geom16": tau2_block,
    }
    return rec


def _four_receipts(w1h, **over):
    """Valid (12c G1, 14c H1, 12c G3, 14c H2) eval inputs; 12c state shas = registered pins."""
    p = w1h.WAVE1H_REUSE_12C
    r101 = _make_arm_receipt(G1, cells=12, seed=101, label=w1g.WAVE1G_LABEL, tau2_g16=5.1000,
                             state_npz_sha256=p[G1]["npz_sha256"], phi_def=0.74861, f_am_he=0.8098)
    r202 = _make_arm_receipt(G3, cells=12, seed=202, label=w1g.WAVE1G_LABEL, tau2_g16=3.9024,
                             state_npz_sha256=p[G3]["npz_sha256"], phi_def=0.77861, f_am_he=0.5300)
    h1 = _make_arm_receipt(H1, cells=14, seed=101, label=w1h.WAVE1H_LABEL, tau2_g16=over.get("t_h1", 4.90),
                           phi_def=over.get("phi_h1", 0.7540), f_am_he=0.815, with_provenance=True,
                           run_id=over.get("run_id"))
    h2 = _make_arm_receipt(H2, cells=14, seed=202, label=w1h.WAVE1H_LABEL, tau2_g16=over.get("t_h2", 3.70),
                           phi_def=over.get("phi_h2", 0.7850), f_am_he=0.533, with_provenance=True,
                           run_id=over.get("run_id"))
    return r101, h1, r202, h2


class TestFrozenWave1GGapFor14c(unittest.TestCase):
    """Gap witnesses — frozen Wave 1G tool behaviour that makes a new Wave 1H file necessary (no edits)."""

    def test_g1_ram_workload_for_14c_is_12c_gate(self):
        self.assertEqual(w1g._select_ram_workload(14), "12c_compacted")
        self.assertEqual(w1g.WAVE1G_RAM_MIN_GIB["12c_compacted"], 32)
        chk = w1g.evaluate_cpu_ram_preflight("12c_compacted", host_mem_avail_bytes=40 * GIB)
        self.assertTrue(chk["ok"])  # 40 GiB passes the 1G gate although the 14c lower bound alone is ~20.4 GiB

    def test_g2_vram_preflight_refuses_cells_14(self):
        rows = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 24135}]
        res = w1g.evaluate_assigned_gpu_vram_preflight(14, assigned_device_id="0", nvidia_smi_rows=rows)
        self.assertFalse(res["ok"])
        self.assertIn("unsupported_cells_per_d_se", res["reason"])

    def test_g3_receipt_validation_refuses_14c_arm(self):
        rec = _make_arm_receipt(H1, cells=14, seed=101, label="x")
        errs = w1g.validate_w1g_arm_receipt(rec, expected_arm_name=H1)
        self.assertEqual(len(errs), 1)
        self.assertTrue(errs[0].startswith("unregistered_arm_name"))

    def test_g4_run_tau2_16_has_no_input_fingerprint(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tiny14.npz"
            _write_tiny_npz(p, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            res = w1g.run_tau2_geom16_from_npz_w1g(p, arm_name="tiny", run_c1r=False,
                                                   ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
            self.assertEqual(res["status"], "OK", res)
            flat = json.dumps(res)
            self.assertNotIn(_sha(p), flat)


class TestRegistryAndProducerCLI(unittest.TestCase):
    def test_01_arms_parse_by_locked_producer_and_differ_from_12c_only_in_cells(self):
        w1h = _import_w1h()
        self.assertEqual(sorted(w1h.WAVE1H_NEW_ARMS), sorted([H1, H2]))
        orig_run = bm.run_am_3way_benchmark
        captured: dict = {}

        def _fake_run(**kwargs):
            captured.clear()
            captured.update(kwargs)
            return {"verdict": {"u4_real_load_verified": True}, "trace": [],
                    "am_centers_init_um": [], "am_centers_load_um": [], "am_centers_unload_um": []}

        bm.run_am_3way_benchmark = _fake_run
        try:
            with _Cwd() as cwd:
                for name, g12 in ((H1, G1), (H2, G3)):
                    spec = w1h.WAVE1H_NEW_ARMS[name]
                    argv = w1h.build_arm_cli_args_w1h(name, out_dir=Path("out_w1h"))
                    self.assertEqual(bm.main(argv), 0)
                    self.assertTrue((cwd / "out_w1h" / f"{name}.json").is_file())
                    self.assertEqual(captured["cells_per_d_se"], 14)
                    self.assertEqual(captured["seed"], spec["seed"])
                    self.assertEqual(captured["max_load_steps"], 600000)
                    self.assertEqual(captured["gpu_mem_gb"], 18.0)
                    self.assertEqual(captured["label"], w1h.WAVE1H_LABEL)
                    self.assertEqual(str(captured["save_state_path"]), f"out_w1h/{name}.npz")
                    # Same physics as the reused 12c arm: only name/out/save-state/cells/label differ
                    a12 = w1g.build_arm_cli_args(g12, out_dir=Path("out_w1h"))
                    f14, f12 = _flag_map(argv), _flag_map(a12)
                    self.assertEqual(argv[0], a12[0])
                    self.assertEqual(len(argv), len(a12))
                    diff_flags = sorted(k for k in set(f14) | set(f12) if f14.get(k) != f12.get(k))
                    self.assertEqual(diff_flags, ["--cells", "--label", "--name", "--out", "--save-state"])
                    self.assertEqual(f14["--cells"], ("14",))
                    self.assertEqual(f12["--cells"], ("12",))
        finally:
            bm.run_am_3way_benchmark = orig_run

    def test_02_relative_out_dir_required_and_reuse_arm_refused(self):
        w1h = _import_w1h()
        with self.assertRaises(ValueError):
            w1h.build_arm_cli_args_w1h(H1, out_dir=Path("/abs/out"))
        with self.assertRaises(ValueError):
            w1h.build_arm_cli_args_w1h(G1, out_dir=Path("out_w1h"))
        with self.assertRaises(KeyError):
            w1h.build_arm_cli_args_w1h("w1h_m3_mu25_v0025_16c_s101", out_dir=Path("out_w1h"))
        argv = w1h.build_arm_cli_args_w1h(H2, out_dir=Path("out_w1h"))
        for tok in argv:
            self.assertFalse(tok.startswith("/"), tok)

    def test_03_self_check_pins_and_plan(self):
        w1h = _import_w1h()
        chk = w1h.run_self_check_w1h()
        self.assertEqual(chk["status"], "CHECK_W1H_OK", chk)
        self.assertEqual(chk["wave1g_tool_sha256"], "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a")
        self.assertEqual(w1h.WAVE1H_PRODUCER_SHA256, w1g.WAVE1G_PRODUCER_SHA256)
        self.assertFalse(chk["physics_result"])
        self.assertFalse(chk["z_alignment_tested"])
        self.assertEqual(chk["window_rule"], "own_window_each_arm")
        self.assertEqual(w1h.wave1h_plan_sha256(), w1h.wave1h_plan_sha256())
        plan = w1h.build_wave1h_plan()
        self.assertEqual(plan["thresholds"]["ref_rel_tau2"], "0.10")
        self.assertEqual(plan["thresholds"]["ref_d_phi"], "0.01")
        self.assertEqual(plan["thresholds"]["ref_d_f_am"], "0.05")


class TestRamAndVramPreflight(unittest.TestCase):
    def test_04_ram_workload_and_thresholds(self):
        w1h = _import_w1h()
        self.assertEqual(w1h.select_ram_workload_w1h(14), "14c_compacted")
        self.assertEqual(w1h.select_ram_workload_w1h(12), "12c_compacted")
        for bad in (10, 13, 16, 0):
            with self.assertRaises(ValueError):
                w1h.select_ram_workload_w1h(bad)
        self.assertEqual(w1h.WAVE1H_RAM_MIN_GIB["14c_compacted"], 56)
        self.assertEqual(w1h.WAVE1H_RAM_MIN_GIB["12c_compacted"], 32)
        ok = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                slurm_limit_bytes=96 * GIB, current_rss_bytes=1 * GIB)
        self.assertTrue(ok["ok"], ok)
        self.assertEqual(ok["required_gib"], 56)
        low = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                 slurm_limit_bytes=56 * GIB, current_rss_bytes=1)
        self.assertFalse(low["ok"])
        self.assertEqual(low["status"], "REFUSED_INSUFFICIENT_RAM")
        edge = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=56 * GIB)
        self.assertTrue(edge["ok"])
        edge2 = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=56 * GIB - 1)
        self.assertFalse(edge2["ok"])
        unread = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=None)
        self.assertFalse(unread["ok"])
        vm = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                rlimit_as_soft_bytes=100 * GIB, current_virtual_bytes=None)
        self.assertFalse(vm["ok"])
        unk = w1h.evaluate_cpu_ram_preflight_w1h("16c_compacted", host_mem_avail_bytes=400 * GIB)
        self.assertFalse(unk["ok"])

    def test_05_vram_preflight_14c(self):
        w1h = _import_w1h()
        idle = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 24135}]
        r = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="0", nvidia_smi_rows=idle)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["producer_init_cap_gb"], 18.0)
        self.assertEqual(r["required_mib"], 20480)
        self.assertAlmostEqual(r["field_floor_gib"], 13.285)
        self.assertTrue(r["row0_is_assigned"])
        low = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 19000}]
        r2 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="0", nvidia_smi_rows=low)
        self.assertFalse(r2["ok"])
        # Two 14c lanes in one job: lane 1 sees row 0 busy with lane 0's 14c fields -> producer cap 9.3 GiB < 13.285
        two = [
            {"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 10576},
            {"index": "1", "uuid": "GPU-B", "total_mib": 24576, "free_mib": 24135},
        ]
        r3 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="1", nvidia_smi_rows=two)
        self.assertFalse(r3["ok"], r3)
        self.assertLess(r3["producer_init_cap_gb"], 13.285)
        self.assertFalse(r3["row0_is_assigned"])
        r4 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="7", nvidia_smi_rows=idle)
        self.assertFalse(r4["ok"])
        r5 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(12, assigned_device_id="0", nvidia_smi_rows=idle)
        self.assertFalse(r5["ok"])  # Wave 1H launches only 14c arms
        # GPU UUIDs never appear raw in the record (it goes into the return bundle): sha256 prefix only
        self.assertNotIn("GPU-A", json.dumps(r))
        self.assertEqual(r["assigned_uuid_sha12"], hashlib.sha256(b"GPU-A").hexdigest()[:12])
        r6 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="GPU-A", nvidia_smi_rows=idle)
        self.assertTrue(r6["ok"], r6)
        self.assertNotIn("GPU-A", json.dumps(r6))
        self.assertEqual(r6["assigned_device_id"], "uuid_sha12:" + hashlib.sha256(b"GPU-A").hexdigest()[:12])
        self.assertNotIn("GPU-B", json.dumps(r3))
        r7 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="GPU-Z", nvidia_smi_rows=idle)
        self.assertFalse(r7["ok"])  # unknown device -> refused, and the UUID is not echoed raw
        self.assertNotIn("GPU-Z", json.dumps(r7))


class TestTau2WrapperCpuSmall(unittest.TestCase):
    def test_06_fingerprinted_tau2_16_same_numbers_as_frozen(self):
        w1h = _import_w1h()
        ram = {"host_mem_avail_bytes": 400 * GIB}
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tiny14.npz"
            _write_tiny_npz(p, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            res = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, run_c1r=True, ram_preflight_override=ram,
                                                   allow_unregistered_geometry=True)
            self.assertEqual(res["rc"], 0, res)
            self.assertEqual(res["status"], "OK", res)
            prov = res["w1h_provenance"]
            self.assertEqual(prov["input_npz"]["sha256"], _sha(p))
            self.assertEqual(prov["input_npz"]["bytes"], p.stat().st_size)
            self.assertEqual(prov["input_npz"]["name"], "tiny14.npz")
            self.assertEqual(prov["tools"]["wave1g_tool_sha256"], w1h.WAVE1G_TOOL_SHA256_PIN)
            self.assertEqual(prov["tools"]["producer_sha256"], w1g.WAVE1G_PRODUCER_SHA256)
            self.assertEqual(len(prov["tools"]["wave1h_tool_sha256"]), 64)
            self.assertIn("numpy", prov["env"])
            self.assertGreater(prov["ru_maxrss_kb_self"], 0)
            self.assertTrue(prov["utc_start"].endswith("Z") and prov["utc_end"].endswith("Z"))
            self.assertEqual(res["ram_preflight_w1h"]["workload"], "14c_compacted")
            win = res["w1h_window"]
            self.assertEqual(win["rule"], "own_window_each_arm")
            self.assertEqual(win["nz_used"], 14)
            self.assertAlmostEqual(win["h_over_dx_raw"], 14.0, places=9)
            self.assertAlmostEqual(win["rounding_residual_layers"], 0.0, places=9)
            self.assertNotIn(td, json.dumps(res))  # no absolute input path in the output
            self.assertTrue(res["w1h_test_only"])  # allow_unregistered_geometry marks the output as test-only
            base = w1g.run_tau2_geom16_from_npz_w1g(p, arm_name=H1, run_c1r=True, ram_preflight_override=ram)
            for k in ("status", "tau2_geom16", "offsets", "c1r_roll", "window_box", "vox_nx", "n_percolating"):
                self.assertEqual(res[k], base[k], k)

    def test_07_refusals_before_loading(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            p14 = Path(td) / "tiny14.npz"
            _write_tiny_npz(p14, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            r_ram = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 40 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_ram["rc"], 2)
            self.assertEqual(r_ram["status"], "REFUSED_INSUFFICIENT_RAM")
            r_sha = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, expect_npz_sha256="0" * 64,
                                                     ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_sha["rc"], 2)
            self.assertEqual(r_sha["status"], "REFUSED_INPUT_IDENTITY")
            p12 = Path(td) / "tiny12.npz"
            _write_tiny_npz(p12, nx=24, lx_um=2.0, z_floor=0.25, z_top=0.75)
            r_cells = w1h.run_tau2_geom16_from_npz_w1h(p12, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                       allow_unregistered_geometry=True)
            self.assertEqual(r_cells["rc"], 2)
            self.assertEqual(r_cells["status"], "REFUSED_INPUT_IDENTITY")
            r_arm = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name="w1g_m3_mu25_v0025_10c_s202",
                                                     ram_preflight_override={"host_mem_avail_bytes": 400 * GIB})
            self.assertEqual(r_arm["rc"], 2)
            # Without the test-only flag a tiny (2 um) box is refused: registered geometry is 20 x 20 um
            r_geo = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB})
            self.assertEqual(r_geo["rc"], 2)
            self.assertEqual(r_geo["status"], "REFUSED_INPUT_IDENTITY")
            # 12c reuse arm: the npz sha must equal the registered pin (a tiny file never does)
            r_pin = w1h.run_tau2_geom16_from_npz_w1h(p12, arm_name=G1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_pin["rc"], 2)
            self.assertEqual(r_pin["status"], "REFUSED_INPUT_IDENTITY")

    def test_08_window_record_rounding(self):
        w1h = _import_w1h()
        # 12c s101 Stage 1 window (receipt grid 240): h/dx = 125.674 -> nz 126 (residual +0.326)
        rec = w1h.window_record_w1h(0.025, 0.5486419833252766, nx=240, lx_um=20.0)
        self.assertEqual(rec["nz_used"], 126)
        self.assertAlmostEqual(rec["h_over_dx_raw"], 125.674, places=3)
        self.assertAlmostEqual(rec["rounding_residual_layers"], 126 - rec["h_over_dx_raw"], places=12)
        self.assertAlmostEqual(rec["fv_span_um"], 125 * 20.0 / 240, places=12)
        rec2 = w1h.window_record_w1h(0.025, 0.5283273305355739, nx=240, lx_um=20.0)
        self.assertEqual(rec2["nz_used"], 121)


class TestReusePins(unittest.TestCase):
    def test_09_real_stage1_files_match_pins(self):
        w1h = _import_w1h()
        for arm in (G1, G3):
            pin = w1h.WAVE1H_REUSE_12C[arm]
            rec_p = STAGE1_DIR / "out_wave1g" / f"{arm}.json"
            t16_p = STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"
            self.assertEqual(_sha(rec_p), pin["repo_masked_receipt_sha256"])
            self.assertEqual(_sha(t16_p), pin["t16_sha256"])
            errs = w1h.verify_reuse_12c_inputs(arm, receipt_path=rec_p, t16_path=t16_p, npz_path=None)
            self.assertEqual(errs, [], errs)
            rec = json.loads(rec_p.read_text(encoding="utf-8"))
            self.assertEqual(rec["state_npz_sha256"], pin["npz_sha256"])
            t16 = json.loads(t16_p.read_text(encoding="utf-8"))
            self.assertEqual(t16["tau2_geom16"], pin["expected_tau2_geom16"])
            ev = w1h.assemble_eval_input_w1h(rec, t16)
            self.assertEqual(w1g.validate_w1g_arm_receipt(ev, expected_arm_name=arm), [])
            self.assertEqual(w1h.check_own_window_w1h(ev, tag=arm), [])

    def test_10_reuse_pin_tamper_refused(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            rec = json.loads((STAGE1_DIR / "out_wave1g" / f"{G1}.json").read_text(encoding="utf-8"))
            t16 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
            bad_rec = copy.deepcopy(rec)
            bad_rec["phi_deformed_j_load"] = 0.7
            rp = Path(td) / "r.json"
            rp.write_text(json.dumps(bad_rec), encoding="utf-8")
            tp = Path(td) / "t.json"
            tp.write_text(json.dumps(t16), encoding="utf-8")
            errs = w1h.verify_reuse_12c_inputs(G1, receipt_path=rp, t16_path=tp, npz_path=None)
            self.assertTrue(any("receipt_sha256_not_pinned" in e for e in errs), errs)
            self.assertTrue(any("t16_sha256_not_pinned" in e for e in errs), errs)
            npz = Path(td) / "x.npz"
            npz.write_bytes(b"not the pinned state")
            errs2 = w1h.verify_reuse_12c_inputs(G1, receipt_path=STAGE1_DIR / "out_wave1g" / f"{G1}.json",
                                                t16_path=STAGE1_DIR / "post_stage1" / f"t16_{G1}.json", npz_path=npz)
            self.assertTrue(any("npz" in e for e in errs2), errs2)
            self.assertTrue(w1h.verify_reuse_12c_inputs(H1, receipt_path=rp, t16_path=tp, npz_path=None))

    def test_11_reuse_binding_recompute(self):
        w1h = _import_w1h()
        t16 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        rec = copy.deepcopy(t16)
        pin = w1h.WAVE1H_REUSE_12C[G1]
        # v0.2: the positive control carries the full provenance a genuine recompute writes (assertions unchanged)
        rec["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        rec["w1h_test_only"] = False
        no_flag = copy.deepcopy(rec)
        del no_flag["w1h_test_only"]  # e.g. a frozen-1G recompute with provenance pasted in
        self.assertEqual(w1h.check_reuse_binding_w1h(t16, no_flag, arm_name=G1)["status"], "TECH_ERROR")
        ok = w1h.check_reuse_binding_w1h(t16, rec, arm_name=G1)
        self.assertEqual(ok["status"], "OK", ok)
        bad = copy.deepcopy(rec)
        bad["offsets"][5]["tau2_bulk_fv"] = round(bad["offsets"][5]["tau2_bulk_fv"] + 0.0001, 4)
        r = w1h.check_reuse_binding_w1h(t16, bad, arm_name=G1)
        self.assertEqual(r["status"], "TECH_ERROR")
        wrong_in = copy.deepcopy(rec)
        wrong_in["w1h_provenance"]["input_npz"]["sha256"] = "b" * 64
        r2 = w1h.check_reuse_binding_w1h(t16, wrong_in, arm_name=G1)
        self.assertEqual(r2["status"], "TECH_ERROR")
        r3 = w1h.check_reuse_binding_w1h(t16, None, arm_name=G1)
        self.assertEqual(r3["status"], "TECH_ERROR")
        t_only = copy.deepcopy(rec)
        t_only["w1h_test_only"] = True
        self.assertEqual(w1h.check_reuse_binding_w1h(t16, t_only, arm_name=G1)["status"], "TECH_ERROR")


class TestEvaluator(unittest.TestCase):
    def _eval(self, w1h, r101, h1, r202, h2, binding_ok=True, reuse_inputs=None):
        b = {G1: {"status": "OK" if binding_ok else "TECH_ERROR"}, G3: {"status": "OK"}}
        ri = reuse_inputs if reuse_inputs is not None else {G1: [], G3: []}
        return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs=ri)

    def test_12_go_go_and_seed_matrix(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        res = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res["tech_reasons"], [], res["tech_reasons"])
        self.assertEqual(res["mechanical_verdict"], "GO", res["mech_reasons"])
        self.assertEqual(res["transport_verdict"], "GO", res["transport_reasons"])
        self.assertEqual(res["gate"], "EVAL_W1H_REFINE_12C_14C")
        self.assertEqual(res["label"], w1h.WAVE1H_LABEL)
        self.assertFalse(res["physics_result"])
        self.assertFalse(res["auto_extend_16c"])
        # s202 transport >= 10 % -> overall SCIENTIFIC_HOLD (no averaging)
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)  # 3.9024 -> 3.5 : 10.31 %
        res2 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res2["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertEqual(res2["seeds"]["s101"]["transport_verdict"], "GO")
        # s202 mechanical d_phi >= 0.01 -> mechanical HOLD
        r101, h1, r202, h2 = _four_receipts(w1h, phi_h2=0.7887)
        res3 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res3["mechanical_verdict"], "SCIENTIFIC_HOLD")

    def test_13_exact_10pct_boundary_strict(self):
        w1h = _import_w1h()
        # 12c tau2 5.1000 -> exactly 10 % below = 4.59 (|5.1 - 4.59| / 5.1 = 0.10 exactly) must HOLD (strict '<')
        r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59)
        res = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res["seeds"]["s101"]["transport_verdict"], "SCIENTIFIC_HOLD")
        r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.5901)
        res2 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res2["seeds"]["s101"]["transport_verdict"], "GO")

    def test_14_tech_precedence_and_identity_checks(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        bad = copy.deepcopy(h1)
        del bad["tau2_geom16"]["c1r_roll"]
        self.assertEqual(self._eval(w1h, r101, bad, r202, h2)["transport_verdict"], "TECH_ERROR")
        wrong_label = copy.deepcopy(h2)
        wrong_label["label"] = w1g.WAVE1G_LABEL
        self.assertEqual(self._eval(w1h, r101, h1, r202, wrong_label)["mechanical_verdict"], "TECH_ERROR")
        wrong_pack = copy.deepcopy(h1)
        wrong_pack["pack_sha256"] = PACK[202]
        self.assertEqual(self._eval(w1h, r101, wrong_pack, r202, h2)["mechanical_verdict"], "TECH_ERROR")
        wrong_pin = copy.deepcopy(r101)
        wrong_pin["state_npz_sha256"] = "c" * 64
        self.assertEqual(self._eval(w1h, wrong_pin, h1, r202, h2)["transport_verdict"], "TECH_ERROR")
        swapped = self._eval(w1h, r202, h2, r101, h1)
        self.assertEqual(swapped["transport_verdict"], "TECH_ERROR")
        self.assertEqual(self._eval(w1h, r101, h1, r202, h2, binding_ok=False)["transport_verdict"], "TECH_ERROR")
        missing = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=None, reuse_inputs={G1: [], G3: []})
        self.assertEqual(missing["transport_verdict"], "TECH_ERROR")
        no_pins = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding={G1: {"status": "OK"}, G3: {"status": "OK"}})
        self.assertEqual(no_pins["transport_verdict"], "TECH_ERROR")
        self.assertIn("reuse_inputs_missing", no_pins["tech_reasons"])
        pin_err = self._eval(w1h, r101, h1, r202, h2, reuse_inputs={G1: [], G3: ["t16_sha256_not_pinned:x"]})
        self.assertEqual(pin_err["transport_verdict"], "TECH_ERROR")
        no_prov = copy.deepcopy(h2)
        del no_prov["tau2_geom16"]["w1h_provenance"]
        self.assertEqual(self._eval(w1h, r101, h1, r202, no_prov)["transport_verdict"], "TECH_ERROR")
        other_npz = copy.deepcopy(h1)
        other_npz["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256"] = "d" * 64
        self.assertEqual(self._eval(w1h, r101, other_npz, r202, h2)["transport_verdict"], "TECH_ERROR")
        test_only = copy.deepcopy(h1)
        test_only["tau2_geom16"]["w1h_test_only"] = True
        self.assertEqual(self._eval(w1h, r101, test_only, r202, h2)["transport_verdict"], "TECH_ERROR")
        nonperc = copy.deepcopy(h2)
        nonperc_full = _make_arm_receipt(H2, cells=14, seed=202, label=w1h.WAVE1H_LABEL, load_perc=False, with_provenance=True)
        res = self._eval(w1h, r101, h1, r202, nonperc_full)
        self.assertEqual(res["transport_verdict"], "SCIENTIFIC_HOLD", res["tech_reasons"])
        self.assertIsNotNone(nonperc)

    def test_15_own_window_rule_enforced(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        cut = copy.deepcopy(h1)
        cut["tau2_geom16"]["window_box"] = [cut["z_floor_box"], cut["z_after_load_box"] - 0.005]  # intersect-like cut
        res = self._eval(w1h, r101, cut, r202, h2)
        self.assertEqual(res["transport_verdict"], "TECH_ERROR")
        self.assertTrue(any("window_rule" in t for t in res["tech_reasons"]), res["tech_reasons"])
        other_grid = copy.deepcopy(h2)
        other_grid["tau2_geom16"]["vox_nx"] = 240  # 14c state projected on the 12c grid is not the gate estimator
        res2 = self._eval(w1h, r101, h1, r202, other_grid)
        self.assertEqual(res2["transport_verdict"], "TECH_ERROR")
        self.assertIn("window", res["seeds"]["s101"])


class TestCli(unittest.TestCase):
    def _run(self, *args):
        import subprocess  # noqa: PLC0415
        r = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_wave1h.py"), *args], capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def test_17_cli_smoke_and_fail_closed_eval(self):
        w1h = _import_w1h()
        rc, out, err = self._run("--check-w1h")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(json.loads(out)["status"], "CHECK_W1H_OK")
        rc, out, _ = self._run("PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "out_w1h")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), w1h.build_arm_cli_args_w1h(H1, out_dir=Path("out_w1h")))
        rc, out, _ = self._run("PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "/abs/out")
        self.assertEqual(rc, 2)
        rc, out, _ = self._run("PREFLIGHT_VRAM", "--cells", "14", "--device-id", "0",
                               "--nvidia-smi-csv", "0, GPU-A, 24576, 24135\n")
        self.assertEqual(rc, 0, out)
        rc, out, _ = self._run("PREFLIGHT_VRAM", "--cells", "14", "--device-id", "1",
                               "--nvidia-smi-csv", "0, GPU-A, 24576, 10576\n1, GPU-B, 24576, 24135\n")
        self.assertEqual(rc, 2, out)
        rc, out, _ = self._run("PREFLIGHT_RAM", "--workload", "14c_compacted")
        ram = json.loads(out)
        self.assertEqual(ram["workload"], "14c_compacted")
        self.assertEqual(rc, ram["rc"])
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            tiny = tdp / "tiny14.npz"
            _write_tiny_npz(tiny, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            rc, out, _ = self._run("RUN_TAU2_16", "--npz", str(tiny), "--arm", H1, "--out", str(tdp / "t16.json"))
            self.assertEqual(rc, 2)
            self.assertFalse((tdp / "t16.json").exists())
            self.assertTrue((tdp / "t16.json.refused.json").is_file())
            # EVAL with real 12c repo copies, synthetic 14c, and absent .npz files -> TECH_ERROR (fail closed), rc 2
            _r101, h1, _r202, h2 = _four_receipts(w1h)
            paths = {}
            for tag, rec in (("h1", h1), ("h2", h2)):
                t16 = rec.pop("tau2_geom16")
                (tdp / f"{tag}_rec.json").write_text(json.dumps(rec), encoding="utf-8")
                (tdp / f"{tag}_t16.json").write_text(json.dumps(t16), encoding="utf-8")
                paths[tag] = (tdp / f"{tag}_rec.json", tdp / f"{tag}_t16.json")
            argv = ["EVAL_W1H", "--out", str(tdp / "eval.json")]
            for s, arm in (("101", G1), ("202", G3)):
                argv += [f"--r{s}-receipt", str(STAGE1_DIR / "out_wave1g" / f"{arm}.json"),
                         f"--r{s}-t16", str(STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"),
                         f"--r{s}-npz", str(tdp / f"absent_{s}.npz"),
                         f"--r{s}-recomputed-t16", str(tdp / f"absent_recompute_{s}.json")]
            for tag in ("h1", "h2"):
                argv += [f"--{tag}-receipt", str(paths[tag][0]), f"--{tag}-t16", str(paths[tag][1]),
                         f"--{tag}-npz", str(tdp / f"absent_{tag}.npz")]
            rc, out, err = self._run(*argv)
            self.assertEqual(rc, 2, out + err)
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertEqual(ev["transport_verdict"], "TECH_ERROR")
            self.assertTrue(any("npz_missing" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            self.assertTrue(any("reuse_binding" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            self.assertNotIn(td, json.dumps(ev))


# ---------------------------------------------------------------------------
# v0.2 — two-window rebuttal W1H-PREREG-1215 counterexamples as tests (written before the tool fix)
# ---------------------------------------------------------------------------

def _write_state_npz(path: Path, rec: dict, *, nx=None, ny=None, z_after=None, z_floor=None, drop=(), **meta_over) -> None:
    """Registered-geometry state .npz with the producer's identity members (arm name, seed, packing, cells) and one
    SE + one AM point above the floor (enough for the frozen floor check; no transport is computed from it)."""
    cells = int(rec["cells_per_d_se"])
    nx_v = 20 * cells if nx is None else nx
    ny_v = nx_v if ny is None else ny
    zf = float(rec["z_floor_box"]) if z_floor is None else float(z_floor)
    zt = float(rec["z_after_load_box"]) if z_after is None else float(z_after)
    meta = {"arm_name": rec["name"], "seed": int(rec["seed"]), "pack_sha256": rec["pack_sha256"],
            "cells_per_d_se": cells, "am_model": "full_mpm", "mu_am_se": 0.25, "platen_mach": 0.0025}
    meta.update(meta_over)

    def _grid(v):
        return np.array([v], dtype=np.float64) if isinstance(v, float) else np.array([int(v)], dtype=np.int32)

    payload = {
        "nx": _grid(nx_v),
        "ny": _grid(ny_v),
        "lx_um": np.array([20.0]),
        "ly_um": np.array([20.0]),
        "z_floor_box": np.array([zf], dtype=np.float64),
        "z_after_load": np.array([zt], dtype=np.float64),
        "se_pts_load": np.array([[0.2, 0.2, zf + 0.1]], dtype=np.float64),
        "am_pts_load": np.array([[0.4, 0.4, zf + 0.1]], dtype=np.float64),
        "arm_name": np.array(str(meta["arm_name"])),
        "seed": np.array([int(meta["seed"])], dtype=np.int32),
        "pack_sha256": np.array(str(meta["pack_sha256"])),
        "cells_per_d_se": np.array([int(meta["cells_per_d_se"])], dtype=np.int32),
        "am_model": np.array(str(meta["am_model"])),
        "mu_am_se": np.array([float(meta["mu_am_se"])]),
        "platen_mach": np.array([float(meta["platen_mach"])]),
    }
    for k in drop:
        payload.pop(k, None)
    np.savez(path, **payload)


def _link_npz(rec: dict, path: Path) -> None:
    """Bind a receipt and its attached 14c t16 to a real state file (receipt hash, t16 provenance hash and size)."""
    sha = _sha(path)
    rec["state_npz_sha256"] = sha
    tb = rec["tau2_geom16"]
    tb["w1h_provenance"] = _full_provenance(Path(path).name, sha, Path(path).stat().st_size)
    tb["w1h_test_only"] = False


def _eval4(w1h, r101, h1, r202, h2, **kw):
    b = {G1: {"status": "OK"}, G3: {"status": "OK"}}
    return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []}, **kw)


def _assert_tech(tc, res, needle=None):
    tc.assertEqual(res["mechanical_verdict"], "TECH_ERROR", res.get("tech_reasons"))
    tc.assertEqual(res["transport_verdict"], "TECH_ERROR", res.get("tech_reasons"))
    tc.assertFalse(res["both_go"])
    if needle is not None:
        tc.assertTrue(any(needle in t for t in res["tech_reasons"]), (needle, res["tech_reasons"]))


def _eval_cli_argv(tdp: Path, recs14: dict, *, manifest: Path | None = None, run_id: str | None = None) -> list:
    """EVAL_W1H argv: real 12c repo copies, the given 14c receipt / t16 files, absent .npz and recompute files."""
    argv = ["EVAL_W1H", "--out", str(tdp / "eval.json")]
    for s, arm in (("101", G1), ("202", G3)):
        argv += [f"--r{s}-receipt", str(STAGE1_DIR / "out_wave1g" / f"{arm}.json"),
                 f"--r{s}-t16", str(STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"),
                 f"--r{s}-npz", str(tdp / f"absent_{s}.npz"),
                 f"--r{s}-recomputed-t16", str(tdp / f"absent_recompute_{s}.json")]
    for tag in ("h1", "h2"):
        argv += [f"--{tag}-receipt", str(recs14[tag][0]), f"--{tag}-t16", str(recs14[tag][1]),
                 f"--{tag}-npz", str(tdp / f"absent_{tag}.npz")]
    if manifest is not None:
        argv += ["--manifest", str(manifest)]
    if run_id is not None:
        argv += ["--run-id", run_id]
    return argv


def _write_14c_files(tdp: Path, h1: dict, h2: dict) -> dict:
    out = {}
    for tag, rec in (("h1", copy.deepcopy(h1)), ("h2", copy.deepcopy(h2))):
        t16 = rec.pop("tau2_geom16")
        (tdp / f"{tag}_rec.json").write_text(json.dumps(rec), encoding="utf-8")
        (tdp / f"{tag}_t16.json").write_text(json.dumps(t16), encoding="utf-8")
        out[tag] = (tdp / f"{tag}_rec.json", tdp / f"{tag}_t16.json")
    return out


def _run_main(w1h, argv: list) -> tuple:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = w1h.main([str(x) for x in argv])
    return rc, buf.getvalue()


def _write_manifest(path: Path, *, override: dict | None = None, drop=(), extra_lines=()) -> None:
    """The v0.2 adopted manifest: 5 code files (live hashes) + the 2 sealed 12c t16 inputs (pins)."""
    fp = _tool_fingerprints()
    rows = {
        "suyoung_3d_am_benchmark.py": fp["producer_sha256"]["suyoung_3d_am_benchmark.py"],
        "suyoung_3d_stage4_dev.py": fp["producer_sha256"]["suyoung_3d_stage4_dev.py"],
        "additives.py": fp["producer_sha256"]["additives.py"],
        "suyoung_3d_wave1g.py": fp["wave1g_tool_sha256"],
        "suyoung_3d_wave1h.py": fp["wave1h_tool_sha256"],
    }
    lines = [f"{sha}  code_v02/scripts/{fn}" for fn, sha in rows.items()]
    for arm in (G1, G3):
        lines.append(f"{_sha(STAGE1_DIR / 'post_stage1' / f't16_{arm}.json')}  inputs/t16_{arm}.json")
    out = []
    for ln in lines:
        base = ln.split("/")[-1]
        if base in drop:
            continue
        if override and base in override:
            ln = f"{override[base]}  " + ln.split("  ", 1)[1]
        out.append(ln)
    out.extend(extra_lines)
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


class TestV02RowsAndRequiredFields(unittest.TestCase):
    def test_18_row_storage_contradiction_is_tech(self):
        """Codex H-P101: a non-origin row whose stored tau2 cannot come from its stored phi / sigma -> TECH_ERROR."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)
        base = _eval4(w1h, r101, h1, r202, h2)
        self.assertEqual(base["tech_reasons"], [], base["tech_reasons"])
        self.assertEqual(base["transport_verdict"], "SCIENTIFIC_HOLD")  # 3.5 = 0.3125 / 0.089286: consistent row
        tb = h2["tau2_geom16"]
        tb["offsets"][1]["tau2_bulk_fv"] = 3.9  # phi 0.31250 / sigma 0.089286 can only give [3.49991, 3.50006]
        tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))  # aggregates refreshed: only the row contradicts
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")
        # same rule on the receipt's GPU origin row (voxel_load)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["sigma_se_rel_fv"] = 0.07  # 0.3125 / 0.07 = 4.464 != stored 4.9
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")
        # stored tau2 BELOW what phi / sigma allow (mutation-test addition: the other side of the interval)
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)
        tb = h2["tau2_geom16"]
        tb["offsets"][2]["tau2_bulk_fv"] = 3.1
        tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")

    def test_19_storage_rule_accepts_every_sealed_row(self):
        """Control: every percolating converged row in the sealed Wave 1F / 1G records passes the storage rule."""
        w1h = _import_w1h()
        files = sorted(STAGE1_DIR.glob("post_stage1/t16_*.json")) + sorted(STAGE1_DIR.glob("out_wave1g/*.json"))
        files.append(REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211" / "tau2_geom16_all8.json")
        n = 0
        for f in files:
            stack = [json.loads(f.read_text(encoding="utf-8"))]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    if all(k in x for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv")):
                        ok = w1h.row_storage_consistent_w1h(x)
                        if x.get("se_percolating") is True and x.get("fv_converged") is True:
                            self.assertIs(ok, True, (f.name, x))
                            n += 1
                        else:
                            self.assertIsNone(ok, (f.name, x))
                    stack.extend(x.values())
                elif isinstance(x, list):
                    stack.extend(x)
        self.assertGreaterEqual(n, 48 + 3)
        for tau, want in ((3.9, False), (3.1, False), (3.5, True), (3.4999, True), (3.5001, True)):
            self.assertIs(w1h.row_storage_consistent_w1h({"se_percolating": True, "fv_converged": True,
                                                           "phi_se_voxel": 0.3125, "sigma_se_rel_fv": 0.089286,
                                                           "tau2_bulk_fv": tau}), want, tau)

    def test_20_required_gate_fields_missing_or_not_finite_is_tech(self):
        """Codex H-P102: a missing / non-numeric gate field is TECH_ERROR, not a physics threshold failure."""
        w1h = _import_w1h()
        for key in ("ke_am_over_wext_target", "ke_se_over_wext_target", "p_top_at_target_gpa",
                    "p_bot_hold_last25_gpa", "f_am_top_hold_end"):
            r101, h1, r202, h2 = _four_receipts(w1h)
            del h1[key]
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"required_field:{key}")
        for key, bad in (("p_top_at_target_gpa", True), ("phi_deformed_j_load", "0.754")):
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1[key] = bad
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"required_field:{key}")
        r101, h1, r202, h2 = _four_receipts(w1h)
        del r202["p_bot_at_target_gpa"]  # 12c side too
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "required_field:p_bot_at_target_gpa")


class TestV02DuplicateKeys(unittest.TestCase):
    def test_21_strict_loader_rejects_duplicate_keys_at_any_depth(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            cases = {
                "top": '{"a": 1, "b": 2, "a": 3}',
                "list_item": '{"offsets": [{"x": 1}, {"y": 1, "y": 2}]}',
                "nested": '{"c1r_roll": {"status": "EXACT_FULL_F64", "status": "TECH_ERROR"}}',
            }
            for tag, text in cases.items():
                p = tdp / f"{tag}.json"
                p.write_text(text, encoding="utf-8")
                obj, err = w1h.load_json_strict_w1h(p)
                self.assertIsNone(obj, tag)
                self.assertEqual(err, "json_duplicate_key", tag)
            p = tdp / "nan.json"
            p.write_text('{"a": NaN}', encoding="utf-8")
            self.assertEqual(w1h.load_json_strict_w1h(p), (None, "json_nonfinite_value"))
            p.write_text('{"a": [1, 1e999]}', encoding="utf-8")  # float overflow -> inf (mutation-test addition)
            self.assertEqual(w1h.load_json_strict_w1h(p), (None, "json_nonfinite_value"))
            p = tdp / "ok.json"
            p.write_text('{"a": [1, {"b": 2}]}', encoding="utf-8")
            self.assertEqual(w1h.load_json_strict_w1h(p), ({"a": [1, {"b": 2}]}, None))
            self.assertEqual(w1h.load_json_strict_w1h(tdp / "missing.json"), (None, "file_missing"))

    def test_22_cli_eval_duplicate_key_is_tech_in_both_orders(self):
        """Codex H-P102: the two key orders gave GO / HOLD; both must be TECH_ERROR at the tool entry."""
        w1h = _import_w1h()
        for first, last in ((0.799, 0.785), (0.785, 0.799)):
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                _r101, h1, _r202, h2 = _four_receipts(w1h)
                files = _write_14c_files(tdp, h1, h2)
                rec = json.loads(files["h2"][0].read_text(encoding="utf-8"))
                del rec["phi_deformed_j_load"]
                text = json.dumps(rec)[:-1] + f', "phi_deformed_j_load": {first}, "phi_deformed_j_load": {last}' + "}"
                files["h2"][0].write_text(text, encoding="utf-8")
                t16_text = files["h1"][1].read_text(encoding="utf-8")
                files["h1"][1].write_text(t16_text.replace('"fv_converged": true', '"fv_converged": true, "fv_converged": true', 1),
                                          encoding="utf-8")
                rc, _out = _run_main(w1h, _eval_cli_argv(tdp, files))
                self.assertEqual(rc, 2)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                self.assertEqual(ev["mechanical_verdict"], "TECH_ERROR")
                self.assertTrue(any("s202_14c:receipt:json_duplicate_key" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
                self.assertTrue(any("s101_14c:t16:json_duplicate_key" in t for t in ev["tech_reasons"]), ev["tech_reasons"])


class TestV02PairAndGrid(unittest.TestCase):
    def test_23_common_fields_friction_damp_arch(self):
        """Codex H-P103 + agy CE-5: friction set, damping (must be present), arch and the other common fields."""
        w1h = _import_w1h()
        mutations = [
            ("mu_se_se", 0.25), ("mu_am_am", 0.0), ("arch", "cpu"), ("d_am_um", 12.0), ("d_se_um", 2.0),
            ("e_se_gpa", 5.0), ("nu_am", 0.3), ("n_fields", 11), ("k_se", 7),
            # pair-only fields (no registered constant, must equal the reused 12c receipt)
            ("am_wt_actual", 0.79999), ("sigma_y_se_gpa", 0.31), ("rho_am_rel", 2.9), ("se_vol_frac_realized", 0.42),
            ("v_wall", 0.0152225),
        ]
        for key, val in mutations:
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1[key] = val
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), key)
        for key in ("damp_load_dev_zeta", "damp_unload_zeta", "beta_pos", "mu_se_se"):
            r101, h1, r202, h2 = _four_receipts(w1h)
            del h1[key]
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), key)
        r101, h1, r202, h2 = _four_receipts(w1h)
        r202["mu_am_am"] = 0.0  # reused 12c side differs from the registered value too
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "mu_am_am")
        # both arms of a pair carry the same non-registered value: only the registered constants catch it
        # (mutation-test addition)
        for key, val in (("e_se_gpa", 5.0), ("arch", "cpu"), ("n_fields", 11)):
            r101, h1, r202, h2 = _four_receipts(w1h)
            r101[key] = val
            h1[key] = val
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"registered_constant_mismatch:{key}")

    def test_24_registered_grid_receipt_t16_voxel_npz(self):
        """agy P1-01 CE-1 + Codex H-P103 paired_y_240: 14c = 280 x 280 and 12c = 240 x 240, each record independently."""
        w1h = _import_w1h()
        # (a) a whole 12c-grid record under the 14c arm name (self-consistent, so the v0.1 own-grid check passed)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["grid"] = [240, 240, 232]
        h1["dx_um"] = 0.08333
        h1["voxel_load"]["vox_grid"] = [240, 240, 127]
        h1["voxel_load"]["tau_grid"] = [240, 240, 127]
        h1["voxel_load"]["dx_um"] = 0.083333
        h1["load_target_nz_expected"] = 127
        h1["tau2_geom16"]["vox_nx"] = h1["tau2_geom16"]["vox_ny"] = 240
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (b) paired y = 240 (receipt grid[1] and t16 vox_ny)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["grid"][1] = 240
        h1["tau2_geom16"]["vox_ny"] = 240
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (c) voxel_load lateral grid alone; (c') vox_grid and tau_grid both (self-consistent) - mutation-test addition
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["vox_grid"][:2] = [240, 240]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["vox_grid"][:2] = [240, 240]
        h1["voxel_load"]["tau_grid"][:2] = [240, 240]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid:voxel_load_vox_grid")
        # (d) 12c side
        r101, h1, r202, h2 = _four_receipts(w1h)
        r101["voxel_load"]["vox_grid"][:2] = [280, 280]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (e) state file grid (npz nx / ny) on an otherwise linked 280 record
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1, nx=240, ny=240)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "registered_grid")

    def test_25_state_file_layers_vs_t16_layers(self):
        """Codex H-P103 cross_layer: the receipt keeps 6 decimals, the t16 window must give the state file's layer count."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            for with_npz in (True, False):
                r101, h1, r202, h2 = _four_receipts(w1h)
                h1["z_after_load_box"] = 0.555357
                h1["z_lid_load_target_um"] = 10.60714
                h1["trace"][-1]["z_lid_um"] = 10.60714
                h1["voxel_load"]["vox_grid"][2] = 149
                h1["voxel_load"]["tau_grid"][2] = 149
                h1["load_target_nz_expected"] = 149
                h1["tau2_geom16"]["window_box"][1] = 0.5553570  # 148 layers; the state file's 0.5553572 gives 149
                kw = {}
                if with_npz:
                    p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
                    _write_state_npz(p1, h1, z_after=0.5553572)
                    _write_state_npz(p2, h2)
                    _link_npz(h1, p1)
                    _link_npz(h2, p2)
                    kw = {"npz_h1": p1, "npz_h2": p2, "ram_preflight_override": RAM}
                _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, **kw), "layers")
            # receipt, voxel_load and t16 all say 148 (6-decimal window) but the state file's full precision gives 149:
            # the state-file count catches it (mutation-test addition; v0.3: the exact state-file window check too).
            # v0.3: the counts are detail, the public reason is the fixed code 'layers_mismatch'.
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1["z_after_load_box"] = 0.555357
            h1["z_lid_load_target_um"] = 10.60714
            h1["trace"][-1]["z_lid_um"] = 10.60714
            h1["tau2_geom16"]["window_box"][1] = 0.5553570
            h1["tau2_geom16"]["w1h_window"] = _window_record_test(h1["z_floor_box"], 0.5553570, 280)
            p1, p2 = tdp / "only_npz_h1.npz", tdp / "only_npz_h2.npz"
            _write_state_npz(p1, h1, z_after=0.5553572)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            sink: dict = {}
            res = _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM, detail_sink=sink)
            _assert_tech(self, res, "layers_mismatch")
            self.assertTrue(any("npz_full_precision=149" in t for t in sink["tech_reasons"]), sink.get("tech_reasons"))

    def test_26_window_types_r_gb_false_and_float_grid(self):
        """agy CE-7: r_gb = False (Python False == 0.0) and a float vox_nx must not pass the own-window rule."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["tau2_geom16"]["r_gb"] = False
        self.assertTrue(w1h.check_own_window_w1h(h1, tag="h1"))
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "r_gb")
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["tau2_geom16"]["vox_nx"] = 280.0
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2))


class TestV02Identity(unittest.TestCase):
    def test_27_two_seeds_same_state_file_refused(self):
        """Codex H-P104 H2_file_both_seeds + agy CE-6: the four state fingerprints must be distinct."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        same = h2["state_npz_sha256"]
        h1["state_npz_sha256"] = same
        h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256"] = same
        h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256_after"] = same
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "state_npz_sha256_not_distinct")
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p2 = tdp / f"{H2}.npz"
            _write_state_npz(p2, h2)
            _link_npz(h1, p2)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p2, npz_h2=p2, ram_preflight_override=RAM))
            # a distinct file whose members name the other seed (mutation-test addition): only the identity catches it
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1o, p2o = tdp / "h1_other_members.npz", tdp / "h2_own.npz"
            _write_state_npz(p1o, h1, arm_name=H2, seed=202, pack_sha256=PACK[202])
            _write_state_npz(p2o, h2)
            _link_npz(h1, p1o)
            _link_npz(h2, p2o)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1o, npz_h2=p2o, ram_preflight_override=RAM),
                         "npz_identity_mismatch")

    def test_28_14c_t16_arm_rc_hashes_bytes_tools(self):
        """Codex H-P104 + agy P1-02 CE-2: the 14c t16 must be this arm's, rc 0, unchanged input, adopted tool set."""
        w1h = _import_w1h()

        def mutate(path, val):
            r101, h1, r202, h2 = _four_receipts(w1h)
            obj = h1["tau2_geom16"]
            *ks, last = path.split("/")
            for k in ks:
                obj = obj[k]
            if val is KeyError:
                del obj[last]
            else:
                obj[last] = val
            return _eval4(w1h, r101, h1, r202, h2)

        for path, val in (
            ("arm", "TOTALLY_WRONG_ARM"), ("arm", H2), ("rc", 2), ("rc", True),
            ("w1h_provenance/input_npz/sha256_after", "f" * 64), ("w1h_provenance/input_npz/bytes", KeyError),
            ("w1h_provenance/input_npz/bytes", 0), ("w1h_provenance/tools/wave1h_tool_sha256", "0" * 64),
            ("w1h_provenance/tools/wave1g_tool_sha256", "0" * 64), ("w1h_provenance/tools/producer_sha256", {}),
            ("w1h_provenance/tools", KeyError),
        ):
            _assert_tech(self, mutate(path, val))
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["bytes"] += 1
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "bytes")

    def test_29_reuse_binding_provenance_and_c1r_allowed_set(self):
        """Codex binding mutations + agy CE-3 / CE-4 on the 12c recompute."""
        w1h = _import_w1h()
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        base = copy.deepcopy(sealed)
        base["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        base["w1h_test_only"] = False
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, base, arm_name=G1)["status"], "OK")

        def bind(path, val):
            y = copy.deepcopy(base)
            obj = y
            *ks, last = path.split("/")
            for k in ks:
                obj = obj[k]
            if val is KeyError:
                del obj[last]
            else:
                obj[last] = val
            return w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)

        for path, val in (
            ("rc", 2), ("rc", True), ("w1h_provenance/input_npz/sha256_after", "f" * 64),
            ("w1h_provenance/input_npz/bytes", 1), ("w1h_provenance/tools/wave1h_tool_sha256", "e" * 64),
            ("w1h_provenance/tools/wave1g_tool_sha256", "e" * 64), ("w1h_provenance/tools/producer_sha256", {}),
            ("w1h_provenance/tools", KeyError), ("c1r_roll/status", "TECH_ERROR"),
            ("c1r_roll/rel_tau2_raw", 2e-6),  # WITHIN_TOL record that violates its own tolerance
            ("c1r_roll/status", "SCIENTIFIC_HOLD_NON_PERCOLATING"),
        ):
            self.assertEqual(bind(path, val)["status"], "TECH_ERROR", (path, val))
        exact = copy.deepcopy(base)
        exact["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=0.0, abs_phi_raw=0.0)
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, exact, arm_name=G1)["status"], "OK",
                         w1h.check_reuse_binding_w1h(sealed, exact, arm_name=G1)["reasons"])
        # a VALID non-percolating C1R record is still another class than the sealed pass (mutation-test addition)
        nonperc = copy.deepcopy(base)
        nonperc["c1r_roll"].update(status="SCIENTIFIC_HOLD_NON_PERCOLATING", rel_tau2_raw=None, abs_phi_raw=0.0)
        r = w1h.check_reuse_binding_w1h(sealed, nonperc, arm_name=G1)
        self.assertEqual(r["status"], "TECH_ERROR")
        self.assertIn("c1r_status_class_differs", r["reasons"])

    def test_30_adopted_manifest(self):
        """Codex H-P104: one adopted manifest (2 tools + 3 producer files + 2 sealed t16 pins) for every CPU output."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            m = tdp / "w1h_manifest_v02.sha256"
            _write_manifest(m)
            tools, errs = w1h.verify_manifest_w1h(m)
            self.assertEqual(errs, [], errs)
            self.assertEqual(tools, _tool_fingerprints())
            for kw, needle in (
                ({"override": {"suyoung_3d_wave1h.py": "0" * 64}}, "manifest_tool_mismatch:suyoung_3d_wave1h.py"),
                ({"drop": ("additives.py",)}, "manifest_missing:additives.py"),
                ({"extra_lines": (f"{'1' * 64}  code_v02/scripts/suyoung_3d_wave1g.py",)}, "manifest_duplicate:suyoung_3d_wave1g.py"),
                ({"extra_lines": (f"{'2' * 64}  code_v02/scripts/other_tool.py",)}, "manifest_unexpected_entry:other_tool.py"),
                ({"override": {f"t16_{G1}.json": "3" * 64}}, f"manifest_t16_pin_mismatch:t16_{G1}.json"),
                ({"extra_lines": ("not a manifest line",)}, "manifest_malformed_line"),
            ):
                _write_manifest(m, **kw)
                _tools, errs = w1h.verify_manifest_w1h(m)
                self.assertTrue(any(needle in e for e in errs), (needle, errs))
            # evaluator: t16 tool fingerprints must equal the adopted set
            r101, h1, r202, h2 = _four_receipts(w1h)
            other = _tool_fingerprints()
            other["wave1h_tool_sha256"] = "0" * 64
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, adopted_tools=other), "t16_tool_not_adopted")
            # CLI: no manifest -> TECH (fail closed); a bad manifest -> TECH
            files = _write_14c_files(tdp, h1, h2)
            rc, _ = _run_main(w1h, _eval_cli_argv(tdp, files))
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertEqual(rc, 2)
            self.assertTrue(any("manifest_not_given" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            _write_manifest(m, override={"suyoung_3d_wave1h.py": "0" * 64})
            rc, _ = _run_main(w1h, _eval_cli_argv(tdp, files, manifest=m))
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertTrue(any("manifest_tool_mismatch" in t for t in ev["tech_reasons"]), ev["tech_reasons"])

    def test_31_evaluator_checks_tool_pins(self):
        """agy P1-02: EVAL runs verify_pins_w1h() itself."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        with mock.patch.object(w1h, "verify_pins_w1h", return_value=(False, {}, ["producer_sha256_mismatch:additives.py"])):
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "tool_pins")


class TestV02Intake(unittest.TestCase):
    def _npz(self, tdp: Path, name: str = "state.npz", **kw) -> Path:
        w1h = _import_w1h()
        p = tdp / name
        rec = _four_receipts(w1h)[1] if kw.pop("arm", "h1") == "h1" else _four_receipts(w1h)[3]
        _write_state_npz(p, rec, **kw)
        return p

    def _run(self, w1h, p, *, expected="auto", **kw):
        calls = []

        def sentinel(*a, **k):
            calls.append(1)
            return {"status": "SENTINEL", "rc": 0}

        exp = _sha(p) if expected == "auto" else expected
        with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=sentinel):
            r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM, **kw)
        return r, len(calls)

    def test_32_identity_checked_before_any_compute(self):
        """Codex H-P104 intake: no expected hash, other seed metadata, fractional grid -> refused before computing."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r, n = self._run(w1h, self._npz(tdp))
            self.assertEqual((r["rc"], n), (0, 1), r)  # control: registered state with the right identity
            self.assertIs(r["w1h_provenance"]["expect_npz_sha256_checked"], True)
            self.assertEqual(r["w1h_provenance"]["tools"], _tool_fingerprints())
            for i, (kw, expected) in enumerate((
                ({}, None),                                       # 14c without an expected hash
                ({}, "not-a-hash"),
                ({"arm": "h2"}, "auto"),                          # the other seed's state file
                ({"arm_name": H2}, "auto"),                       # name member only
                ({"seed": 202}, "auto"),
                ({"pack_sha256": PACK[202]}, "auto"),
                ({"cells_per_d_se": 12}, "auto"),
                ({"nx": 280.5}, "auto"),                          # fractional grid
                ({"nx": 280.0, "ny": 280.0}, "auto"),            # float grid members (the producer writes int32)
                ({"drop": ("arm_name",)}, "auto"),
            )):
                p = self._npz(tdp, name=f"case_{i:02d}.npz", **kw)
                r, n = self._run(w1h, p, expected=expected)
                self.assertEqual(n, 0, (kw, expected, r))
                self.assertEqual(r["rc"], 2, (kw, r))
                self.assertTrue(str(r["status"]).startswith("REFUSED"), (kw, r))
            p = self._npz(tdp, name="pins.npz")
            with mock.patch.object(w1h, "verify_pins_w1h", return_value=(False, {}, ["wave1g_tool_sha256_mismatch"])):
                r, n = self._run(w1h, p)
            self.assertEqual((n, r["status"]), (0, "REFUSED_PIN_MISMATCH"))
            m = tdp / "m.sha256"
            _write_manifest(m, override={"suyoung_3d_wave1h.py": "0" * 64})
            r, n = self._run(w1h, p, manifest_path=m)
            self.assertEqual((n, r["status"]), (0, "REFUSED_MANIFEST_MISMATCH"))
            _write_manifest(m)
            r, n = self._run(w1h, p, manifest_path=m)
            self.assertEqual((n, r["rc"]), (1, 0), r)

    def test_33_input_deleted_or_tool_changed_during_run(self):
        """agy CE-11: deletion during the run is TECH_ERROR (no traceback, no path); tool file change too."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            p = self._npz(tdp)
            exp = _sha(p)

            def deleting(*a, **k):
                p.unlink()
                return {"status": "OK", "rc": 0}

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=deleting):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"]), (2, "TECH_ERROR"), r)
            self.assertIn("input_npz", r["reason"])
            self.assertNotIn(td, json.dumps(r))
            # bytes appended during the run (mutation-test addition; v0.1 behaviour kept)
            p = self._npz(tdp, name="grow.npz")
            exp = _sha(p)

            def appending(*a, **k):
                with p.open("ab") as fh:
                    fh.write(b"x")
                return {"status": "OK", "rc": 0}

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=appending):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "TECH_ERROR", "input_npz_changed_during_run"), r)
            p = self._npz(tdp, name="again.npz")
            exp = _sha(p)
            fp = _tool_fingerprints()
            fp2 = copy.deepcopy(fp)
            fp2["wave1h_tool_sha256"] = "9" * 64
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", return_value={"status": "OK", "rc": 0}), \
                    mock.patch.object(w1h, "live_tool_fingerprints_w1h", side_effect=[fp, fp2]):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "TECH_ERROR", "tool_files_changed_during_run"), r)


class TestV02OutputsAndHygiene(unittest.TestCase):
    def test_34_error_outputs_are_reason_codes(self):
        """Codex H-P203 + agy CE-10: refusals and exceptions carry reason codes, never an input path."""
        w1h = _import_w1h()
        rc, out = _run_main(w1h, ["PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "../CANARY"])
        self.assertEqual(rc, 2)
        self.assertNotIn("CANARY", out)
        self.assertEqual(json.loads(out)["reason"], "out_dir_not_relative")
        secret = "/secret_w1h_dir_probe/x.json"
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            _r101, h1, _r202, h2 = _four_receipts(w1h)
            files = _write_14c_files(tdp, h1, h2)
            err = PermissionError(13, "Permission denied", secret)
            with mock.patch.object(w1h, "verify_reuse_12c_inputs", side_effect=err):
                rc, out = _run_main(w1h, _eval_cli_argv(tdp, files))
            self.assertEqual(rc, 2)
            text = (tdp / "eval.json").read_text(encoding="utf-8")
            self.assertNotIn("secret_w1h_dir_probe", text + out)
            self.assertIn("unhandled_eval_exception:PermissionError", text)
            # frozen floor reader messages carry exception text (a path for OS errors): reduced to the error type
            r101, h1, r202, h2 = _four_receipts(w1h)
            leak = {"npz_load_error": f"PermissionError:[Errno 13] Permission denied: '{secret}'", "npz_path": Path(secret)}
            with mock.patch.object(w1g, "_npz_floor_check_kwargs_w1g", return_value=leak):
                res = _eval4(w1h, r101, h1, r202, h2, npz_h1=tdp / "absent_h1.npz", ram_preflight_override=RAM)
            self.assertNotIn("secret_w1h_dir_probe", json.dumps(res))
            self.assertTrue(any("npz_load_error:PermissionError" in t for t in res["tech_reasons"]), res["tech_reasons"])

    def test_35_partial_check_is_labelled(self):
        """Codex H-P201 + agy CE-14: without the .npz the reuse / eval check is labelled partial."""
        w1h = _import_w1h()
        rec_p = STAGE1_DIR / "out_wave1g" / f"{G1}.json"
        t16_p = STAGE1_DIR / "post_stage1" / f"t16_{G1}.json"
        rc, out = _run_main(w1h, ["VERIFY_REUSE", "--arm", G1, "--receipt", rec_p, "--t16", t16_p])
        obj = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertEqual(obj["status"], "PARTIAL_OK_NPZ_NOT_CHECKED")
        self.assertIs(obj["npz_checked"], False)
        with tempfile.TemporaryDirectory() as td:
            fake = Path(td) / "fake.npz"
            fake.write_bytes(b"not the pinned state")
            rc, out = _run_main(w1h, ["VERIFY_REUSE", "--arm", G1, "--receipt", rec_p, "--t16", t16_p, "--npz", fake])
            obj = json.loads(out)
            self.assertEqual((rc, obj["status"], obj["npz_checked"]), (2, "TECH_ERROR", True))
        r101, h1, r202, h2 = _four_receipts(w1h)
        res = _eval4(w1h, r101, h1, r202, h2)
        self.assertEqual(res["check_scope"], "PARTIAL_NPZ_NOT_CHECKED")
        self.assertEqual(res["npz_checked"], {"r101": False, "h1": False, "r202": False, "h2": False})
        self.assertEqual(res["mechanical_verdict"], "GO")  # the label does not change the verdict

    def test_36_hygiene_scans_out_bodies_and_raw_gpu_uuids(self):
        """agy CE-13: the Wave 1H hygiene check reads .out bodies and finds unmasked GPU UUIDs."""
        w1h = _import_w1h()
        home_frag = "/" + "home/" + "someone/run"
        raw_uuid = "GPU-" + "1234" + "5678-abcd-ef00-1234-56789abcdef0"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ret"
            (root / "logs").mkdir(parents=True)
            (root / "post").mkdir()
            (root / "post" / "ok.json").write_text(json.dumps({"dev": "uuid_sha12:0123456789ab", "arg": "--gpu-mem 18.0"}),
                                                    encoding="utf-8")
            clean = w1h.scan_hygiene_w1h(root)
            self.assertEqual(clean["status"], "HYGIENE_OK", clean)
            (root / "logs" / "w1h_eval_1.out").write_text(f"TASK=eval RC=0 cwd={home_frag}\n", encoding="utf-8")
            (root / "post" / "env.json").write_text(json.dumps({"uuid": raw_uuid}), encoding="utf-8")
            res = w1h.scan_hygiene_w1h(root)
            self.assertEqual(res["status"], "HYGIENE_VIOLATION")
            flat = json.dumps(res)
            self.assertIn("w1h_eval_1.out", flat)
            self.assertIn("env.json", flat)
            self.assertNotIn(raw_uuid, flat)
            rc, _out = _run_main(w1h, ["HYGIENE_CHECK", "--root", root])
            self.assertEqual(rc, 2)
            tgz = Path(td) / "r.tgz"
            with tarfile.open(tgz, "w:gz") as tf:
                tf.add(root / "logs" / "w1h_eval_1.out", arcname="ret/logs/w1h_eval_1.out")
            self.assertEqual(w1h.scan_hygiene_w1h(None, tgz_path=tgz)["status"], "HYGIENE_VIOLATION")

    def test_37_linked_state_files_keep_go(self):
        """Control: genuine-looking 14c records bound to registered state files stay GO / GO."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            res = _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM)
            self.assertEqual(res["tech_reasons"], [], res["tech_reasons"])
            self.assertTrue(res["both_go"])
            self.assertEqual(res["npz_checked"], {"r101": False, "h1": True, "r202": False, "h2": True})


# ---------------------------------------------------------------------------
# v0.3 — two-window narrow recheck W1H-FIX-RECHECK-1215 findings as tests (written before the tool fix)
# ---------------------------------------------------------------------------

def _public_words(w1h) -> set:
    """Non-reason words a codes-only output may carry (statuses, labels, registered arm names, scopes of a check).
    Reason entries are checked against the tool's published allowlist instead (_is_fixed_code)."""
    return set(w1h.WAVE1H_NEW_ARMS) | set(w1h.WAVE1H_REUSE_12C) | {
        w1h.WAVE1H_LABEL, w1h.WAVE1H_TOOL_VERSION, "diagnostic_only", "own_window_each_arm",
        "EVAL_W1H_REFINE_12C_14C", "RUN_TAU2_16", "s101", "s202",
        "GO", "SCIENTIFIC_HOLD", "TECH_ERROR", "OK", "COMPUTED", "WITHHELD_ON_TECH_ERROR", "missing", "invalid",
        "PARTIAL_OK_NPZ_NOT_CHECKED", "FULL", "PARTIAL_NPZ_NOT_CHECKED", "THIS_RUN", "NOT_CHECKED",
        "separate_12c_qualification_registration_first_author", "stop_report_to_first_author",
        "PASS", "RECONTACT_ONLY_INCOMPLETE",
        "REFUSED_UNKNOWN_ARM", "REFUSED_PIN_MISMATCH", "REFUSED_MANIFEST_MISMATCH", "REFUSED_INPUT_IDENTITY",
        "REFUSED_INSUFFICIENT_RAM", "REFUSED_RUN_STAMP",
    }


def _is_fixed_code(w1h, s) -> bool:
    """scope:...:code with every scope in WAVE1H_REASON_SCOPES and the code in WAVE1H_REASON_CODES (finite sets
    published by the tool and fixed before results) or the fixed fallback 'unlisted_reason'."""
    codes = getattr(w1h, "WAVE1H_REASON_CODES", None)
    scopes = getattr(w1h, "WAVE1H_REASON_SCOPES", None)
    if not codes or not scopes or not isinstance(s, str):
        return False
    parts = s.split(":")
    while len(parts) > 1 and parts[0] in scopes:
        parts.pop(0)
    rest = ":".join(parts)
    return rest == "unlisted_reason" or rest in codes


def _scan_public(tc, w1h, obj, *, canaries=("CANARY",), where="", text=None) -> None:
    """Codes-only output (Codex HF-P201, agy W1HFX-P2-02, SELF-240, registration section 8-A A-1): no float anywhere,
    no integer except rc, every string a fixed output word or an allowlisted reason code, and no canary string in
    any key, value or in the raw text."""
    words = _public_words(w1h)
    bad: list = []

    def walk(x, key):
        if isinstance(x, dict):
            for k, v in x.items():
                if any(c in str(k) for c in canaries):
                    bad.append(("key", k))
                walk(v, k)
        elif isinstance(x, (list, tuple)):
            for v in x:
                walk(v, key)
        elif x is None or isinstance(x, bool):
            return
        elif isinstance(x, int):
            if key != "rc":
                bad.append((key, x))
        elif isinstance(x, str):
            if any(c in x for c in canaries) or not (x in words or _is_fixed_code(w1h, x)):
                bad.append((key, x))
        else:
            bad.append((key, repr(x)))

    walk(obj, "")
    if text is not None:
        bad += [("text", c) for c in canaries if c in text]
    tc.assertEqual(bad, [], where)


def _reason_lists(res: dict) -> list:
    out = list(res.get("tech_reasons") or []) + list(res.get("mech_reasons") or []) + list(res.get("transport_reasons") or [])
    for seed in (res.get("seeds") or {}).values():
        if isinstance(seed, dict):
            for k in ("tech_reasons", "mech_reasons", "transport_reasons"):
                out += list(seed.get(k) or [])
    return out


def _producer_rows(n: int) -> list:
    """n small random SE beds through the locked producer's own writer (compute_voxel_metrics_and_tau2) plus the
    frozen Wave 1G full-precision extractor: stored (rounded) and raw values of the same row."""
    rng = np.random.default_rng(20261216)
    rows = []
    for i in range(n):
        nx = 16
        dx = 1.0 / nx
        zf, zt = 0.25, 0.75
        nsub = int(round((zt - zf) / (dx / 2.0)))
        xs, ys, zs = np.meshgrid((np.arange(nx * 2) + 0.5) * (dx / 2.0), (np.arange(nx * 2) + 0.5) * (dx / 2.0),
                                 zf + (np.arange(nsub) + 0.5) * (dx / 2.0), indexing="ij")
        pts = np.column_stack([xs.ravel(), ys.ravel(), zs.ravel()])
        pts = pts[rng.random(len(pts)) > 0.30 + 0.02 * i]
        out = bm.compute_voxel_metrics_and_tau2(
            se_pts_box=pts, am_centers_box=np.zeros((0, 3)), am_radii_box=np.zeros((0,)), nx=nx, ny=nx,
            z_floor_box=zf, z_top_box=zt, lx_um=2.0, ly_um=2.0, downsample=1, am_pts_box=None, am_gids=None,
            r_gb=0.0, se_grain_ids_pts=np.zeros(len(pts), dtype=np.int64), return_vox=True,
            pvol_se_box=(dx / 2.0) ** 3, pvol_am_box=(dx / 2.0) ** 3,
        )
        rows.append(w1g._compute_full_f64_row_from_vox(bm, out))
    return rows


def _sealed_rows() -> dict:
    """Every percolating converged (phi, sigma, tau2) row of the sealed Wave 1F / Wave 1G Stage 1 records (Codex
    sealed_compatible walk: Wave 1F 128 rows, Wave 1G 54 rows)."""
    files = sorted(STAGE1_DIR.glob("out_wave1g/w1g_m3_*.json")) + sorted(STAGE1_DIR.glob("post_stage1/t16_w1g*.json"))
    f1f = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211" / "tau2_geom16_all8.json"
    out: dict = {"F": [], "G": []}
    for f in files + [f1f]:
        stack = [json.loads(f.read_bytes())]
        while stack:
            x = stack.pop()
            if isinstance(x, list):
                stack.extend(x)
            elif isinstance(x, dict):
                stack.extend(x.values())
                if (x.get("se_percolating") is True and x.get("fv_converged") is True
                        and {"phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv"} <= x.keys()):
                    out["F" if f == f1f else "G"].append(x)
    return out


def _cli_full_setup(w1h, tdp: Path, *, run_id: str = TEST_RUN_ID) -> tuple:
    """A complete EVAL_W1H input set on disk: the real sealed 12c receipts and t16 (receipt state hash re-pointed to a
    small registered 12c state file, pins patched to those files), stamped 12c recomputes, stamped 14c receipts / t16
    bound to their state files, the adopted manifest.  Returns (argv, patched 12c pins, paths)."""
    patched = copy.deepcopy(w1h.WAVE1H_REUSE_12C)
    argv = ["EVAL_W1H", "--out", str(tdp / "eval.json"), "--manifest", str(tdp / "manifest.sha256"), "--run-id", run_id]
    paths: dict = {}
    for s, arm in (("101", G1), ("202", G3)):
        rec = json.loads((STAGE1_DIR / "out_wave1g" / f"{arm}.json").read_text(encoding="utf-8"))
        t16_bytes = (STAGE1_DIR / "post_stage1" / f"t16_{arm}.json").read_bytes()
        t16 = json.loads(t16_bytes)
        npz = tdp / f"{arm}.npz"
        _write_state_npz(npz, rec, z_after=t16["window_box"][1])
        rec["state_npz_sha256"] = _sha(npz)
        rec_p, t16_p, rc_p = tdp / f"{arm}.json", tdp / f"t16_{arm}.json", tdp / f"t16_recompute_{arm}.json"
        rec_p.write_text(json.dumps(rec), encoding="utf-8")
        t16_p.write_bytes(t16_bytes)
        recomp = copy.deepcopy(t16)
        recomp["w1h_provenance"] = _full_provenance(npz.name, _sha(npz), npz.stat().st_size)
        recomp["w1h_test_only"] = False
        recomp["w1h_run"] = {"run_id": run_id, "wave1h_tool_sha256": _tool_fingerprints()["wave1h_tool_sha256"]}
        rc_p.write_text(json.dumps(recomp), encoding="utf-8")
        patched[arm].update(raw_receipt_sha256=_sha(rec_p), npz_sha256=_sha(npz), npz_bytes=npz.stat().st_size)
        argv += [f"--r{s}-receipt", str(rec_p), f"--r{s}-t16", str(t16_p), f"--r{s}-npz", str(npz),
                 f"--r{s}-recomputed-t16", str(rc_p)]
        paths[f"r{s}_recomputed_t16"] = rc_p
    _r101, h1, _r202, h2 = _four_receipts(w1h, run_id=run_id)
    for tag, rec in (("h1", h1), ("h2", h2)):
        npz = tdp / f"{rec['name']}.npz"
        _write_state_npz(npz, rec)
        _link_npz(rec, npz)
        t16 = rec.pop("tau2_geom16")
        rec_p, t16_p = tdp / f"{tag}_rec.json", tdp / f"t16_{rec['name']}.json"
        rec_p.write_text(json.dumps(rec), encoding="utf-8")
        t16_p.write_text(json.dumps(t16), encoding="utf-8")
        argv += [f"--{tag}-receipt", str(rec_p), f"--{tag}-t16", str(t16_p), f"--{tag}-npz", str(npz)]
        paths[f"{tag}_t16"] = t16_p
    _write_manifest(tdp / "manifest.sha256")
    return argv, patched, paths


class TestV03StorageDigits(unittest.TestCase):
    def test_38_off_precision_row_value_is_tech(self):
        """Codex HF-P101: a percolating converged row value with more digits than the producer stores (tau2 4, phi 5,
        sigma 6) passed the v0.2 interval rule and moved transport SCIENTIFIC_HOLD to GO (4.59 -> 4.59000001 lifts the
        product just above the strict 10 % line).  v0.3: TECH_ERROR on both gates before any interval or threshold
        arithmetic; the value is never rounded and adopted, and phi / sigma never stand in for tau2."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59)       # exactly 10 % below 5.1000 -> HOLD (test_13)
        base = _eval4(w1h, r101, h1, r202, h2)
        self.assertEqual((base["tech_reasons"], base["transport_verdict"]), ([], "SCIENTIFIC_HOLD"))

        def case(idx, vals):
            r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59)
            tb = h1["tau2_geom16"]
            tb["offsets"][idx].update(vals)
            tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))   # aggregates refreshed: only the digits are wrong
            if idx == 0:
                h1["voxel_load"].update(vals)                         # the GPU origin row equals offset 0 (parity)
            return _eval4(w1h, r101, h1, r202, h2)

        for idx, vals in (
            (1, {"tau2_bulk_fv": 4.59000001}),                                               # v0.2: GO
            (1, {"tau2_bulk_fv": 4.59022, "sigma_se_rel_fv": round(0.3125 / 4.59022, 6)}),   # Codex refreshed form
            (0, {"tau2_bulk_fv": 4.59000001}),                                               # origin = voxel_load row
            (2, {"phi_se_voxel": 0.312500001}),
            (3, {"sigma_se_rel_fv": 0.0680830001}),
        ):
            _assert_tech(self, case(idx, vals), "row_storage_off_precision")
        # trailing-zero and exponent spellings of a stored value are the same number: no false refusal
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59)
            files = _write_14c_files(tdp, h1, h2)
            text = files["h1"][1].read_text(encoding="utf-8")
            self.assertIn('"tau2_bulk_fv": 4.59,', text)
            rec, _ = w1h.load_json_strict_w1h(files["h1"][0])
            for spelled in ('"tau2_bulk_fv": 4.5900,', '"tau2_bulk_fv": 4.59e0,', '"tau2_bulk_fv": 459e-2,'):
                files["h1"][1].write_text(text.replace('"tau2_bulk_fv": 4.59,', spelled), encoding="utf-8")
                t16, err = w1h.load_json_strict_w1h(files["h1"][1])
                self.assertIsNone(err, spelled)
                res = _eval4(w1h, r101, w1h.assemble_eval_input_w1h(rec, t16), r202, h2)
                self.assertEqual((res["tech_reasons"], res["transport_verdict"]), ([], "SCIENTIFIC_HOLD"), spelled)

    def test_39_digit_constants_are_the_locked_producer_rounding(self):
        """The 4 / 5 / 6 digit constants are pinned to the locked producer itself: compute_voxel_metrics_and_tau2 (the
        writer of every t16 row and of voxel_load; producer sha256 checked by verify_pins_w1h) on six small random beds
        stores round(raw, d) for the tool's d and not d - 1 or d + 1 (raw = the frozen Wave 1G full-precision
        extractor).  Every producer row and every sealed Wave 1F (128) / Wave 1G (54) row passes the exactness rule."""
        w1h = _import_w1h()
        ok, _got, errs = w1h.verify_pins_w1h()
        self.assertTrue(ok, errs)
        digits = getattr(w1h, "_STORAGE_DIGITS", None)
        self.assertEqual(digits, {"phi_se_voxel": 5, "sigma_se_rel_fv": 6, "tau2_bulk_fv": 4})
        rows = _producer_rows(6)
        self.assertTrue(all(r["se_percolating"] and r["fv_converged"] for r in rows))
        for field, raw_key in (("phi_se_voxel", "phi_se_raw"), ("sigma_se_rel_fv", "sigma_rel_raw"),
                               ("tau2_bulk_fv", "tau2_raw")):
            d = digits[field]
            self.assertTrue(all(r[field] == round(r[raw_key], d) for r in rows), field)
            self.assertFalse(all(r[field] == round(r[raw_key], d + 1) for r in rows), field)
            self.assertFalse(all(r[field] == round(r[raw_key], d - 1) for r in rows), field)
        for r in rows:
            row = {k: r[k] for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv", "se_percolating", "fv_converged")}
            self.assertIs(w1h.row_storage_consistent_w1h(row), True, row)
        sealed = _sealed_rows()
        self.assertEqual({k: len(v) for k, v in sealed.items()}, {"F": 128, "G": 54})
        for x in sealed["F"] + sealed["G"]:
            self.assertIs(w1h.row_storage_consistent_w1h(x), True, x)


class TestV03FloorChain(unittest.TestCase):
    def _linked(self, w1h, tdp: Path, *, z_floor_h1=None, z_after_h1=None):
        r101, h1, r202, h2 = _four_receipts(w1h)
        p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
        _write_state_npz(p1, h1, z_floor=z_floor_h1, z_after=z_after_h1)
        _write_state_npz(p2, h2)
        _link_npz(h1, p1)
        _link_npz(h2, p2)
        return (r101, h1, r202, h2), {"npz_h1": p1, "npz_h2": p2, "ram_preflight_override": RAM}

    def test_40_state_file_t16_and_window_record_are_one_window(self):
        """Codex HF-P102: the state file and its w1h_window record at floor 0.026 with the t16 floor kept on the
        receipt (0.025) gave the same 148 layers and passed GO / GO (0.001 box = 0.28 dx: another window).  The 14c
        state file's full-precision ends, the t16 window ends and the w1h_window ends must be the same numbers (copies
        of one float pair); the 6-digit receipt tolerance and the layer count stay as they were."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            arms, kw = self._linked(w1h, tdp)
            self.assertTrue(_eval4(w1h, *arms, **kw)["both_go"])            # control (test_37)
            top = arms[1]["z_after_load_box"]
            # (a) Codex floor row: state file + w1h_window floor 0.026, t16 floor on the receipt, 148 layers each
            arms, kw = self._linked(w1h, tdp, z_floor_h1=0.026)
            arms[1]["tau2_geom16"]["w1h_window"] = _window_record_test(0.026, top, 280)
            self.assertEqual(w1h.bed_layers_w1h(0.026, top, 280), w1h.bed_layers_w1h(arms[1]["z_floor_box"], top, 280))
            _assert_tech(self, _eval4(w1h, *arms, **kw), "window_chain")
            # (b) no state file given: the w1h_window record alone names another window than the t16 window
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1["tau2_geom16"]["w1h_window"] = _window_record_test(0.026, top, 280)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "window_chain")
            # (c) state-file top 1e-9 above the t16 top: same layers, inside the 1e-6 receipt tolerance, not the same float
            arms, kw = self._linked(w1h, tdp, z_after_h1=top + 1e-9)
            _assert_tech(self, _eval4(w1h, *arms, **kw), "window_chain")
            # (d) a 14c t16 without the w1h_window record RUN_TAU2_16 always writes
            r101, h1, r202, h2 = _four_receipts(w1h)
            del h1["tau2_geom16"]["w1h_window"]
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "window_chain")

    def test_41_receipt_floor_plane_is_the_registered_plane(self):
        """agy W1HFX-P2-03: a 14c record moved as a whole to floor 0.10 (receipt, t16, w1h_window and state file all
        consistent, floor_plane_k still 7) passed GO / GO.  floor_plane_box must be k_exp / nx = 7 / 280 within the
        6-digit receipt tolerance (the locked producer refuses k * dx != z_floor_box before its kernel)."""
        w1h = _import_w1h()

        def shifted(new_floor):
            r101, h1, r202, h2 = _four_receipts(w1h)
            dz = new_floor - h1["z_floor_box"]
            for k in ("z_floor_box", "z_after_load_box", "z_at_target_box"):
                h1[k] = h1[k] + dz
            h1["floor_plane_box"] = round(h1["z_floor_box"], 6)
            h1["z_floor_um"] = round(h1["z_floor_box"] * 20.0, 6)
            tb = h1["tau2_geom16"]
            tb["window_box"] = [h1["z_floor_box"], h1["z_after_load_box"]]
            tb["w1h_window"] = _window_record_test(h1["z_floor_box"], h1["z_after_load_box"], 280)
            return r101, h1, r202, h2

        _assert_tech(self, _eval4(w1h, *shifted(0.10)), "floor_plane_box_not_registered")
        _assert_tech(self, _eval4(w1h, *shifted(0.025 + 2e-6)), "floor_plane_box_not_registered")
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = shifted(0.10)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "floor_plane_box_not_registered")


class TestV03FixedCodes(unittest.TestCase):
    def test_42_eval_reasons_are_fixed_codes_and_tech_publishes_no_comparison_number(self):
        """Codex HF-P201 + SELF-240 + agy W1HFX-P2-02: every reason entry is an allowlisted fixed code (no input
        number, no input string); on TECH_ERROR the public record carries no comparison number and no mech / transport
        reason (both are results); the raw texts with the numbers go to the detail record (detail_sink), which sits
        inside the registration section 8-A A-1 viewing boundary."""
        w1h = _import_w1h()
        # Codex technical_metadata: H1 Phi 0.81 (|dPhi| = 0.06139 against the 12c 0.74861) and H2 without its KE ratio
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["phi_deformed_j_load"] = 0.81
        del h2["ke_am_over_wext_target"]
        res = _eval4(w1h, r101, h1, r202, h2)
        _assert_tech(self, res, "required_field:ke_am_over_wext_target")
        self.assertNotIn("0.06139", json.dumps(res))
        self.assertEqual((res["mech_reasons"], res["transport_reasons"]), ([], []))
        for s in ("s101", "s202"):
            seed = res["seeds"][s]
            self.assertEqual([seed[k] for k in ("d_phi_deformed_j_load", "d_f_am_top_hold_end", "rel_tau2_geom16",
                                                "tau2_geom16_12c", "tau2_geom16_14c")], [None] * 5, s)
            self.assertEqual((seed["mech_reasons"], seed["transport_reasons"], seed["pair_pressure_parity"], seed["qc"]),
                             ([], [], {}, {}), s)
        _scan_public(self, w1h, res, where="technical_metadata")
        # Codex refusal: a receipt string carried into a reason
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["label"] = "../CANARY"
        res = _eval4(w1h, r101, h1, r202, h2)
        _assert_tech(self, res, "label_mismatch")
        self.assertNotIn("CANARY", json.dumps(res))
        _scan_public(self, w1h, res, where="canary_label")
        # agy W1HFX-P2-02 / SELF-240: an entry error (manifest) and a 0.02 Phi difference: TECH, the 0.02 is not published
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["phi_deformed_j_load"] = round(r101["phi_deformed_j_load"] + 0.02, 5)
        res = _eval4(w1h, r101, h1, r202, h2, input_errors={"manifest": ["manifest_not_given"]})
        _assert_tech(self, res, "manifest:manifest_not_given")
        self.assertIsNone(res["seeds"]["s101"]["d_phi_deformed_j_load"])
        _scan_public(self, w1h, res, where="manifest_tech")
        # the published allowlist itself is fixed vocabulary (no number, no hash fragment, no canary)
        for c in sorted(w1h.WAVE1H_REASON_CODES) + sorted(w1h.WAVE1H_REASON_SCOPES):
            self.assertRegex(c, r"^[A-Za-z_][A-Za-z0-9_:]*$")
            self.assertIsNone(re.search(r"[0-9a-fA-F]{12,}|\d\.\d", c), c)
            self.assertNotIn("CANARY", c)
        # non-TECH results keep their numbers (they are the result) but every reason entry is a code; raw texts -> sink
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5, phi_h1=0.7612)    # s202 transport HOLD, s101 mech HOLD
        sink: dict = {}
        res = _eval4(w1h, r101, h1, r202, h2, detail_sink=sink)
        self.assertEqual((res["mechanical_verdict"], res["transport_verdict"]), ("SCIENTIFIC_HOLD", "SCIENTIFIC_HOLD"))
        self.assertIsNotNone(res["seeds"]["s202"]["rel_tau2_geom16"])
        for r in _reason_lists(res):
            self.assertTrue(_is_fixed_code(w1h, r), r)
        self.assertIn("s101:d_phi", res["mech_reasons"])
        self.assertIn("s202:rel_tau2_geom16", res["transport_reasons"])
        self.assertTrue(any(t.startswith("s101:d_phi=") for t in sink["mech_reasons"]), sink.get("mech_reasons"))

    def test_43_run_tau2_refusal_outputs_are_codes_only(self):
        """agy W1HFX-P2-02 + Codex HF-P201: a RUN_TAU2_16 refusal or after-run TECH_ERROR (input deleted during the
        run) kept tau2_geom16 / offsets and the input file name in the returned record, which v0.2 printed and wrote
        to <out>.refused.json.  v0.3: stdout and <out>.refused.json = codes only; the full record (numbers,
        provenance, RAM terms) = <out>.refused.detail.json; a successful run prints a completion marker only."""
        w1h = _import_w1h()
        rec14 = _four_receipts(w1h)[1]
        estimator_out = {"status": "OK", "rc": 0, "arm": H1, "tau2_geom16": 4.321, "window_box": [0.025, 0.55],
                         "vox_nx": 280, "vox_ny": 280, "offsets": [{"tau2_bulk_fv": 4.321}]}
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            p = tdp / "CANARY_state.npz"
            _write_state_npz(p, rec14)
            exp = _sha(p)

            def deleting(*a, **k):
                p.unlink()
                return dict(estimator_out)

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=deleting):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "TECH_ERROR", "input_npz_missing_after_run"))
            self.assertNotIn("4.321", json.dumps(r))      # v0.2: tau2_geom16 and offsets stayed (agy W1HFX-P2-02)
            self.assertNotIn("CANARY", json.dumps(r))     # v0.2: the provenance carried the input file name
            _scan_public(self, w1h, r, where="api_tech_after")

            def cli(npz, *extra, out_name="t16.json"):
                out = tdp / out_name
                argv = ["RUN_TAU2_16", "--npz", npz, "--arm", H1, "--out", out, *extra]
                rc, text = _run_main(w1h, argv)
                return rc, text, out

            stamp = ("--run-id", TEST_RUN_ID)
            # (1) after-run TECH_ERROR: input deleted during the run
            _write_state_npz(p, rec14)
            exp = _sha(p)
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=deleting), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, text, out = cli(p, "--expect-npz-sha256", exp, *stamp, out_name="t16_deleted.json")
            refused = out.with_name(out.name + ".refused.json")
            detail = out.with_name(out.name + ".refused.detail.json")
            self.assertEqual(rc, 2)
            self.assertFalse(out.exists())
            for where, txt in (("stdout", text), ("refused", refused.read_text(encoding="utf-8"))):
                _scan_public(self, w1h, json.loads(txt), where=where, text=txt)
            self.assertIn("4.321", detail.read_text(encoding="utf-8"))
            # (2) identity refusal before computing: the other seed's members, the file name carries CANARY
            p2 = tdp / "CANARY_other_seed.npz"
            _write_state_npz(p2, rec14, arm_name=H2, seed=202, pack_sha256=PACK[202])
            # (3) RAM refusal (the RAM terms are numbers: detail only)
            _write_state_npz(p, rec14)
            exp = _sha(p)
            # (4) manifest mismatch  (5) run id missing / malformed
            bad_m = tdp / "bad_manifest.sha256"
            _write_manifest(bad_m, override={"suyoung_3d_wave1h.py": "0" * 64})
            calls = []
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=lambda *a, **k: calls.append(1)):
                with mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                    runs = [
                        ("identity", cli(p2, "--expect-npz-sha256", _sha(p2), *stamp, out_name="t16_identity.json")),
                        ("manifest", cli(p, "--expect-npz-sha256", exp, "--manifest", bad_m, *stamp, out_name="t16_m.json")),
                        ("run_id_missing", cli(p, "--expect-npz-sha256", exp, out_name="t16_norun.json")),
                        ("run_id_bad", cli(p, "--expect-npz-sha256", exp, "--run-id", "../CANARY", out_name="t16_badrun.json")),
                    ]
                with mock.patch.object(w1g, "probe_live_ram_budget", return_value={"host_mem_avail_bytes": 1 * GIB}):
                    runs.append(("ram", cli(p, "--expect-npz-sha256", exp, *stamp, out_name="t16_ram.json")))
            self.assertEqual(calls, [])                   # nothing reached the estimator
            for name, (rc, text, out) in runs:
                refused = out.with_name(out.name + ".refused.json")
                self.assertEqual(rc, 2, name)
                self.assertFalse(out.exists(), name)
                for where, txt in (("stdout", text), ("refused", refused.read_text(encoding="utf-8"))):
                    _scan_public(self, w1h, json.loads(txt), where=f"{name}:{where}", text=txt)
                self.assertTrue(out.with_name(out.name + ".refused.detail.json").is_file(), name)
            ram_detail = tdp / "t16_ram.json.refused.detail.json"
            self.assertIn("eff_avail_bytes", ram_detail.read_text(encoding="utf-8"))
            # (6) success: the result file has the numbers and this run's stamp; stdout is a completion marker only
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", return_value=dict(estimator_out)), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, text, out = cli(p, "--expect-npz-sha256", exp, *stamp, out_name="t16_ok.json")
            self.assertEqual(rc, 0)
            obj = json.loads(text)
            self.assertEqual((obj["rc"], obj["status"]), (0, "COMPUTED"))
            _scan_public(self, w1h, obj, where="success_stdout", text=text)
            res = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(res["tau2_geom16"], 4.321)
            self.assertEqual(res["w1h_run"]["run_id"], TEST_RUN_ID)

    def test_44_eval_and_verify_reuse_cli_print_codes_only(self):
        """EVAL_W1H prints a completion / failure marker with fixed codes only (no verdict word, no number); on
        TECH_ERROR the eval file is codes only and <out>.detail.json keeps the numbers.  VERIFY_REUSE errors are codes
        (v0.2 printed 16 hex characters of the input file hash)."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            _r101, h1, _r202, h2 = _four_receipts(w1h)
            h1["phi_deformed_j_load"] = 0.81
            h1["label"] = "../CANARY"
            files = _write_14c_files(tdp, h1, h2)
            m = tdp / "manifest.sha256"
            _write_manifest(m)
            rc, text = _run_main(w1h, _eval_cli_argv(tdp, files, manifest=m))
            self.assertEqual(rc, 2)
            self.assertNotIn("0.06139", text)
            _scan_public(self, w1h, json.loads(text), where="eval_stdout", text=text)
            ev_text = (tdp / "eval.json").read_text(encoding="utf-8")
            self.assertNotIn("0.06139", ev_text)
            _scan_public(self, w1h, json.loads(ev_text), where="eval_file", text=ev_text)
            detail = (tdp / "eval.detail.json").read_text(encoding="utf-8")
            self.assertIn("0.06139", detail)
            # VERIFY_REUSE with a tampered receipt and t16 copy
            rec = json.loads((STAGE1_DIR / "out_wave1g" / f"{G1}.json").read_text(encoding="utf-8"))
            rec["phi_deformed_j_load"] = 0.7
            rp, tp = tdp / "r.json", tdp / "t.json"
            rp.write_text(json.dumps(rec), encoding="utf-8")
            t16 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
            t16["tau2_geom16"] = 5.0
            tp.write_text(json.dumps(t16), encoding="utf-8")
            rc, text = _run_main(w1h, ["VERIFY_REUSE", "--arm", G1, "--receipt", rp, "--t16", tp])
            obj = json.loads(text)
            self.assertEqual((rc, obj["status"]), (2, "TECH_ERROR"))
            self.assertIn("receipt_sha256_not_pinned", obj["errors"])
            self.assertIn("t16_sha256_not_pinned", obj["errors"])
            _scan_public(self, w1h, obj, where="verify_reuse", text=text)


class TestV03AdoptedToolsHygieneGrid(unittest.TestCase):
    def test_45_adopted_tools_must_cover_the_manifest(self):
        """agy W1HFX-P2-01: Python API adopted_tools={} with empty t16 tool records passed the tool comparison as
        None == None (EVAL GO / GO, binding OK).  An adopted set given to the API or used by the CLI must name all
        five manifest code files with hex hashes and the registered Wave 1G / producer pins; else TECH_ERROR."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        for rec in (h1, h2):
            rec["tau2_geom16"]["w1h_provenance"]["tools"] = {}
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, adopted_tools={}), "adopted_tools")
        full = _tool_fingerprints()
        for adopted in (
            {k: v for k, v in full.items() if k != "producer_sha256"},
            {**full, "producer_sha256": {k: v for k, v in full["producer_sha256"].items() if k != "additives.py"}},
            {**full, "wave1h_tool_sha256": "not-a-hash"},
            {**full, "wave1g_tool_sha256": "0" * 64},
            {**full, "extra_tool_sha256": "1" * 64},
        ):
            r101, h1, r202, h2 = _four_receipts(w1h)
            for rec in (h1, h2):
                rec["tau2_geom16"]["w1h_provenance"]["tools"] = copy.deepcopy(adopted)   # t16 == adopted
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, adopted_tools=adopted), "adopted_tools")
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        recomp = copy.deepcopy(sealed)
        recomp["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        recomp["w1h_provenance"]["tools"] = {}
        recomp["w1h_test_only"] = False
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1, adopted_tools={})["status"],
                         "TECH_ERROR")
        # control: the manifest-adopted set (what EVAL_W1H uses) is complete and passes
        with tempfile.TemporaryDirectory() as td:
            m = Path(td) / "m.sha256"
            _write_manifest(m)
            tools, errs = w1h.verify_manifest_w1h(m)
            self.assertEqual(errs, [])
            r101, h1, r202, h2 = _four_receipts(w1h)
            self.assertTrue(_eval4(w1h, r101, h1, r202, h2, adopted_tools=tools)["both_go"])

    def test_46_hygiene_out_err_cr_bom_and_unreadable_archive(self):
        """agy W1HFX-P2-04: .out / .err bodies with CR or a BOM passed (HYGIENE_OK) and a damaged .tgz raised
        tarfile.ReadError.  v0.3: both are hygiene violations with a code; the tree result survives a broken archive."""
        w1h = _import_w1h()

        def scan(*a, **k):
            try:
                return w1h.scan_hygiene_w1h(*a, **k)
            except Exception as exc:  # noqa: BLE001 - the finding is that it raised
                self.fail(f"scan_hygiene_w1h raised {type(exc).__name__}")

        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ret"
            (root / "logs").mkdir(parents=True)
            (root / "logs" / "ok.out").write_bytes(b"TASK=h1 RC=0\n")
            self.assertEqual(scan(root)["status"], "HYGIENE_OK")
            (root / "logs" / "crlf.out").write_bytes(b"TASK=h1 RC=0\r\n")
            (root / "logs" / "bom.err").write_bytes(b"\xef\xbb\xbfok\n")
            res = scan(root)
            self.assertEqual(res["status"], "HYGIENE_VIOLATION")
            self.assertIn("tree_cr:logs/crlf.out", res["violations"])
            self.assertIn("tree_bom:logs/bom.err", res["violations"])
            good = Path(td) / "good.tgz"
            with tarfile.open(good, "w:gz") as tf:
                tf.add(root / "logs" / "crlf.out", arcname="ret/logs/crlf.out")
                tf.add(root / "logs" / "bom.err", arcname="ret/logs/bom.err")
            res = scan(None, tgz_path=good)
            self.assertIn("member_cr:ret/logs/crlf.out", res["violations"])
            self.assertIn("member_bom:ret/logs/bom.err", res["violations"])
            raw = good.read_bytes()
            for name, payload in (("bad.tgz", b"not a tar"), ("trunc.tgz", raw[: len(raw) // 2]), ("empty.tgz", b"")):
                p = Path(td) / name
                p.write_bytes(payload)
                res = scan(None, tgz_path=p)
                self.assertEqual(res["status"], "HYGIENE_VIOLATION", name)
                self.assertTrue(any(v.startswith("tgz_unreadable") for v in res["violations"]), (name, res["violations"]))
            res = scan(root, tgz_path=Path(td) / "bad.tgz")
            self.assertIn("tree_cr:logs/crlf.out", res["violations"])
            self.assertTrue(any(v.startswith("tgz_unreadable") for v in res["violations"]))

    def test_47_grid_height_and_required_layer_and_size_keys(self):
        """agy W1HFX-P3-01: grid[2] was only '> 0' (grid [280, 280, 1] passed) and a missing
        load_target_nz_expected / voxel_load.tau_grid / provenance bytes_after skipped its check.  v0.3: grid[2] =
        registered height (12c 232, 14c 269); the three keys are required (bytes_after an integer = bytes)."""
        w1h = _import_w1h()
        for arm, val in (("h1", 1), ("h1", 270), ("h1", 280), ("r101", 240)):
            r101, h1, r202, h2 = _four_receipts(w1h)
            {"h1": h1, "r101": r101}[arm]["grid"][2] = val
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid:receipt_grid_z")

        def drop(where, mutate, needle):
            r101, h1, r202, h2 = _four_receipts(w1h)
            mutate({"h1": h1, "r101": r101}[where])
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), needle)

        drop("h1", lambda r: r.pop("load_target_nz_expected"), "layers:receipt_load_target_nz_expected_missing")
        drop("r101", lambda r: r.pop("load_target_nz_expected"), "layers:receipt_load_target_nz_expected_missing")
        drop("h1", lambda r: r["voxel_load"].pop("tau_grid"), "registered_grid:voxel_load_tau_grid_missing")
        drop("r101", lambda r: r["voxel_load"].pop("tau_grid"), "registered_grid:voxel_load_tau_grid_missing")
        inp = ("tau2_geom16", "w1h_provenance", "input_npz")

        def prov(rec):
            return rec[inp[0]][inp[1]][inp[2]]

        drop("h1", lambda r: prov(r).pop("bytes_after"), "t16_input_npz_bytes_after_missing")
        drop("h1", lambda r: prov(r).update(bytes_after=True), "t16_input_npz_bytes_after")
        drop("h1", lambda r: prov(r).update(bytes_after=str(prov(r)["bytes"])), "t16_input_npz_bytes_after")
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        recomp = copy.deepcopy(sealed)
        recomp["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        recomp["w1h_test_only"] = False
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1)["status"], "OK")
        del recomp["w1h_provenance"]["input_npz"]["bytes_after"]
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1)["status"], "TECH_ERROR")


class TestV03RunStamp(unittest.TestCase):
    def test_48_run_stamp_written_and_checked(self):
        """Codex H-P201 residual: an old success file could stand in for this run's output.  RUN_TAU2_16 stamps its
        result with the run id and the tool sha (a malformed id is refused before computing); EVAL given a run id
        accepts only inputs with that stamp (14c t16 and the 12c recomputes through the binding).  Without a run id
        the API labels the evaluation run_stamp_scope NOT_CHECKED (the CLI always needs one)."""
        w1h = _import_w1h()
        tool_sha = _tool_fingerprints()["wave1h_tool_sha256"]
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            p = tdp / "state.npz"
            _write_state_npz(p, _four_receipts(w1h)[1])
            exp = _sha(p)
            calls = []

            def est(*a, **k):
                calls.append(1)
                return {"status": "OK", "rc": 0}

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=est):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM,
                                                     run_id=TEST_RUN_ID)
                self.assertEqual(r["rc"], 0, r)
                self.assertEqual(r["w1h_run"], {"run_id": TEST_RUN_ID, "wave1h_tool_sha256": tool_sha})
                n0 = len(calls)
                for bad in ("", "../x", "a b", "x" * 80, "run:1", "-lead"):
                    r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp,
                                                         ram_preflight_override=RAM, run_id=bad)
                    self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "REFUSED_RUN_STAMP", "run_id_invalid"), bad)
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM,
                                                     require_run_id=True)
                self.assertEqual((r["rc"], r["reason"]), (2, "run_id_not_given"))
                self.assertEqual(len(calls), n0)
        r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID)

        def ev(h1, h2, *, run_id=TEST_RUN_ID, b_run=TEST_RUN_ID):
            b = {G1: {"status": "OK", "run_id": b_run}, G3: {"status": "OK", "run_id": b_run}}
            return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=run_id)

        ok = ev(h1, h2)
        self.assertTrue(ok["both_go"], ok["tech_reasons"])
        self.assertEqual(ok["run_stamp_scope"], "THIS_RUN")
        other = copy.deepcopy(h2)
        other["tau2_geom16"]["w1h_run"]["run_id"] = "w1h3_older_run"
        _assert_tech(self, ev(h1, other), "run_stamp")
        missing = copy.deepcopy(h1)
        del missing["tau2_geom16"]["w1h_run"]
        _assert_tech(self, ev(missing, h2), "run_stamp")
        tool = copy.deepcopy(h1)
        tool["tau2_geom16"]["w1h_run"]["wave1h_tool_sha256"] = "0" * 64
        _assert_tech(self, ev(tool, h2), "run_stamp")
        _assert_tech(self, ev(h1, h2, b_run=None), "reuse_binding_run_stamp_not_checked")
        _assert_tech(self, ev(h1, h2, run_id="../bad"), "run_id_invalid")
        plain = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding={G1: {"status": "OK"}, G3: {"status": "OK"}},
                                                reuse_inputs={G1: [], G3: []})
        self.assertTrue(plain["both_go"])
        self.assertEqual(plain["run_stamp_scope"], "NOT_CHECKED")
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        recomp = copy.deepcopy(sealed)
        recomp["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        recomp["w1h_test_only"] = False
        recomp["w1h_run"] = {"run_id": TEST_RUN_ID, "wave1h_tool_sha256": tool_sha}
        b = w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1, run_id=TEST_RUN_ID)
        self.assertEqual((b["status"], b["run_id"]), ("OK", TEST_RUN_ID), b["reasons"])
        recomp["w1h_run"]["run_id"] = "w1h3_older_run"
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1, run_id=TEST_RUN_ID)["status"],
                         "TECH_ERROR")

    def test_49_cli_eval_full_go_on_this_run_only(self):
        """EVAL_W1H on four registered state files, the adopted manifest and one run id: FULL scope, THIS_RUN, GO / GO,
        rc 0 and a codes-only stdout without the verdict.  Then (Codex H-P201 residual: after a failed retry the old
        success file and the refusal record sit together) a refusal record beside an input, a missing run id and an
        input from another run each give TECH_ERROR."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, paths = _cli_full_setup(w1h, tdp)
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, text = _run_main(w1h, argv)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                self.assertEqual((ev["mechanical_verdict"], ev["transport_verdict"], ev["check_scope"],
                                  ev["run_stamp_scope"]), ("GO", "GO", "FULL", "THIS_RUN"), ev["tech_reasons"])
                self.assertEqual(rc, 0)
                out = json.loads(text)
                _scan_public(self, w1h, out, where="go_stdout", text=text)
                self.assertNotIn("GO", json.dumps(out))           # no verdict word on the console
                # the RUN_TAU2_16 sequence that leaves an old success file next to a new refusal record
                seq = tdp / "seq_t16.json"
                npz = tdp / f"{H1}.npz"
                with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", return_value={"status": "OK", "rc": 0}):
                    rc1, _ = _run_main(w1h, ["RUN_TAU2_16", "--npz", npz, "--arm", H1, "--expect-npz-sha256", _sha(npz),
                                             "--run-id", TEST_RUN_ID, "--out", seq])
                    rc2, _ = _run_main(w1h, ["RUN_TAU2_16", "--npz", npz, "--arm", H1, "--expect-npz-sha256", "f" * 64,
                                             "--run-id", TEST_RUN_ID, "--out", seq])
                self.assertEqual((rc1, rc2, seq.is_file(), seq.with_name(seq.name + ".refused.json").is_file()),
                                 (0, 2, True, True))
                for key in ("h1_t16", "r202_recomputed_t16"):
                    beside = paths[key].with_name(paths[key].name + ".refused.json")
                    beside.write_text("{}", encoding="utf-8")
                    rc, _ = _run_main(w1h, argv)
                    ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                    self.assertEqual(rc, 2, key)
                    self.assertTrue(any("refusal_record_beside_input" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
                    beside.unlink()
                no_run = [x for x in argv if x not in ("--run-id", TEST_RUN_ID)]
                rc, _ = _run_main(w1h, no_run)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                self.assertEqual(rc, 2)
                self.assertIn("run_stamp:run_id_not_given", ev["tech_reasons"])
                rc, _ = _run_main(w1h, [x if x != TEST_RUN_ID else "w1h3_next_run" for x in argv])
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                self.assertEqual(rc, 2)
                self.assertTrue(any("run_stamp" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
                rc, _ = _run_main(w1h, argv)                    # nothing changed on disk: GO again
                self.assertEqual(rc, 0)


# ---------------------------------------------------------------------------
# v0.4 — two-window narrow recheck W1H-FIX2-RECHECK-1216 findings as tests (written before the tool fix)
# ---------------------------------------------------------------------------

#: Codex W1H-FIX2-RECHECK-1216 recipe (evidence boundary.py, rows 'recipe' and 'raw_decimal'): the 16 H1 offsets in
#: 4-digit units around 45900 put the exact 16-fold product next to the strict 10 % line against the sealed G1 t16
#: (4.59 -> GO, 4.5899 -> transport HOLD); offset 1 (not the origin) carries the JSON token under test.
RECIPE_UNITS = (0,) * 7 + (1, -127, -82, 98, 112, -108, -60, 74, 95)


def _recipe_h1_texts(t16_bytes: bytes, rec_bytes: bytes, *, token: str = "4.59", vl_token: str | None = None,
                     c1r_token: str | None = None) -> tuple:
    """(14c t16 text, 14c receipt text) of the Codex recipe: offsets from RECIPE_UNITS with matching sigma, aggregates
    refreshed, receipt GPU origin row 4.59; then offset 1's tau2 is written as the given JSON token (and, if asked,
    the receipt voxel_load tau2 and the t16 C1R rel_tau2_raw).  The float the loader makes of a token is what v0.3 saw."""
    tb = json.loads(t16_bytes)
    for row, off in zip(tb["offsets"], RECIPE_UNITS):
        v = (45900 + off) / 10000
        row.update(tau2_bulk_fv=v, sigma_se_rel_fv=round(0.3125 / v, 6))
    if token == "4.5899":
        tb["offsets"][1].update(tau2_bulk_fv=4.5899, sigma_se_rel_fv=round(0.3125 / 4.5899, 6))
    tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))
    rec = json.loads(rec_bytes)
    rec["voxel_load"].update(tau2_bulk_fv=4.59, sigma_se_rel_fv=round(0.3125 / 4.59, 6))
    tb["offsets"][1]["tau2_bulk_fv"] = "TOKEN_T16"
    if c1r_token is not None:
        tb["c1r_roll"]["rel_tau2_raw"] = "TOKEN_C1R"
    t16_text = json.dumps(tb).replace('"TOKEN_T16"', token).replace('"TOKEN_C1R"', str(c1r_token))
    if vl_token is not None:
        rec["voxel_load"]["tau2_bulk_fv"] = "TOKEN_VL"
    rec_text = json.dumps(rec).replace('"TOKEN_VL"', str(vl_token))
    return t16_text, rec_text


def _run_main_both(w1h, argv: list) -> tuple:
    """main() in process with stdout and stderr captured; an exception escaping main() is reported by type only."""
    out, err = io.StringIO(), io.StringIO()
    escaped = None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = w1h.main([str(x) for x in argv])
        except Exception as exc:  # noqa: BLE001 - the finding is that it escaped
            rc, escaped = None, type(exc).__name__
    return rc, out.getvalue(), err.getvalue(), escaped


class TestV04RawDigits(unittest.TestCase):
    def test_50_cli_reads_stored_digits_from_the_json_source_text(self):
        """Codex H2F-P101 (ledger W1HGC-P101, P1): the JSON token 4.5899999999999998 (stored precision is 4 digits) was
        turned into the float 4.59 by the loader, passed the v0.3 digit rule and gave GO / GO although the exact
        product of the source text is below the strict 10 % line.  v0.4: on the percolating converged rows (t16 offsets,
        receipt voxel_load) the tau2 / phi / sigma digits are read from the JSON source text itself (a decimal twin of
        the same bytes, no float in between); more than 4 / 5 / 6 digits after the point (trailing zeros ignored,
        exponent spellings allowed) = TECH_ERROR on both gates with a fixed code.  Same for the 14c receipt's GPU origin
        row and the 12c recompute; a number the decimal reader cannot hold (the float reader made 0.0 of it) is TECH."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, paths = _cli_full_setup(w1h, tdp)
            t16_p, rec_p, rc_p = paths["h1_t16"], tdp / "h1_rec.json", paths["r101_recomputed_t16"]
            t16_bytes, rec_bytes, rc_bytes = t16_p.read_bytes(), rec_p.read_bytes(), rc_p.read_bytes()

            def run(token="4.59", **kw):
                t16_text, rec_text = _recipe_h1_texts(t16_bytes, rec_bytes, token=token, **kw)
                t16_p.write_text(t16_text, encoding="utf-8")
                rec_p.write_text(rec_text, encoding="utf-8")
                rc, text = _run_main(w1h, argv)
                return rc, text, json.loads((tdp / "eval.json").read_text(encoding="utf-8"))

            def tech(token, needle, **kw):
                rc, text, ev = run(token, **kw)
                _assert_tech(self, ev)
                self.assertIn(needle, ev["tech_reasons"], (token, kw))
                self.assertEqual(rc, 2)
                _scan_public(self, w1h, ev, where=f"eval:{token}:{kw}")
                _scan_public(self, w1h, json.loads(text), where=f"console:{token}:{kw}", text=text)
                return ev, json.loads((tdp / "eval.detail.json").read_text(encoding="utf-8"))

            def no_number_from_14c(ev, detail):
                # mutation-test addition (v0.4 mutation run): a refused file goes no further - no transport number is
                # made from it, not even in the detail record
                self.assertIsNone(detail["seeds"]["s101"]["rel_tau2_geom16"], ev["tech_reasons"])

            raw_t16 = "s101_14c:t16:row_storage_raw_off_precision:t16_offset"
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                # same number in other spellings (trailing zeros, exponent) and the clean 4-digit HOLD control;
                # 4.59000000 = more trailing zeros than stored digits (mutation-test addition)
                for token, want in (("4.59", ("GO", "GO")), ("4.5900", ("GO", "GO")), ("459e-2", ("GO", "GO")),
                                    ("4.59000000", ("GO", "GO")), ("4.5899", ("GO", "SCIENTIFIC_HOLD"))):
                    rc, _text, ev = run(token)
                    self.assertEqual((ev["mechanical_verdict"], ev["transport_verdict"], ev["tech_reasons"], rc),
                                     (*want, [], 0), token)
                    self.assertEqual((ev["check_scope"], ev["run_stamp_scope"]), ("FULL", "THIS_RUN"), token)
                # Codex rows: 4.5899999999999998 (float 4.59: v0.3 GO / GO) and 4.5899999999999990 (already TECH in
                # v0.3 through the float) differ in one byte of the source text; both are refused
                for token in ("4.5899999999999998", "4.5899999999999990"):
                    no_number_from_14c(*tech(token, raw_t16))
                # the receipt's GPU origin row (float 4.59, source text 17 digits after the point)
                no_number_from_14c(*tech("4.59", "s101_14c:receipt:row_storage_raw_off_precision:voxel_load",
                                         vl_token="4.5900000000000001"))
                # the 12c recompute: the same float as the sealed t16 (binding OK in v0.3), longer source text
                rcd = json.loads(rc_bytes)
                v = rcd["offsets"][1]["tau2_bulk_fv"]
                tok = repr(v) + "00000000000001"
                self.assertEqual(float(tok), v)
                rcd["offsets"][1]["tau2_bulk_fv"] = "TOKEN_RC"
                rc_p.write_text(json.dumps(rcd).replace('"TOKEN_RC"', tok), encoding="utf-8")
                ev, _detail = tech("4.59", "s101_12c:recomputed_t16:row_storage_raw_off_precision:t16_offset")
                self.assertIn("s101_12c:reuse_binding_not_ok", ev["tech_reasons"])   # mutation-test addition
                rc_p.write_bytes(rc_bytes)
                # a token the float reader turns into 0.0 and the decimal reader cannot hold: refused, no exception
                no_number_from_14c(*tech("4.59", "s101_14c:t16:json_decimal_out_of_range",
                                         c1r_token="0e-99999999999999999999"))
                rc, _text, ev = run("4.59")                       # controls restored: GO / GO again
                self.assertEqual((rc, ev["both_go"]), (0, True), ev["tech_reasons"])

    def test_51_api_reads_decimal_values_by_their_own_digits(self):
        """Codex H2F-P101 API rows (boundary.py 'API_decimal'): Decimal('4.5900000000000001') given to the Python API
        passed the v0.3 digit rule through float() (off = []) and turned transport HOLD into GO.  v0.4: a Decimal value
        is checked by its own digits before any float conversion; a str or Fraction is not a stored number (a JSON
        reader never yields one); only rows that pass go on to the transport arithmetic (no number from a refused row)."""
        w1h = _import_w1h()

        def ev(value, sink=None):
            r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59, run_id=TEST_RUN_ID)   # exactly 10 % -> HOLD
            h1["tau2_geom16"]["offsets"][1]["tau2_bulk_fv"] = value
            b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}
            return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID, detail_sink=sink)

        hold = ([], "GO", "SCIENTIFIC_HOLD")
        base = ev(4.59)
        self.assertEqual((base["tech_reasons"], base["mechanical_verdict"], base["transport_verdict"]), hold)
        for value in (Decimal("4.5900000000000001"), Decimal("4.5899999999999998"), Decimal("4.59000001"),
                      Fraction(45900000000000001, 10 ** 16), Fraction(459, 100), "4.59", "4.5900000000000001"):
            sink: dict = {}
            _assert_tech(self, ev(value, sink), "row_storage_off_precision")
            self.assertIsNone(sink["seeds"]["s101"]["rel_tau2_geom16"], repr(value))   # no number from a refused row
        for value in (Decimal("4.59"), Decimal("4.5900"), Decimal("459e-2"), Decimal("0.459E1"),
                      Decimal("4.59000000")):                       # last: mutation-test addition (trailing zeros > d)
            res = ev(value)
            self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]), hold, repr(value))
        row = {"se_percolating": True, "fv_converged": True, "phi_se_voxel": Decimal("0.31250"),
               "sigma_se_rel_fv": Decimal("0.068083"), "tau2_bulk_fv": Decimal("459e-2")}
        self.assertEqual(w1h.row_storage_off_precision_w1h(row), [])
        self.assertIs(w1h.row_storage_consistent_w1h(row), True)
        self.assertEqual(w1h.row_storage_off_precision_w1h({**row, "phi_se_voxel": Decimal("0.3125000000"),
                                                            "sigma_se_rel_fv": Decimal("0.06808300")}), [])
        for key, bad in (("phi_se_voxel", Decimal("0.312500001")), ("sigma_se_rel_fv", Decimal("0.0680830000001")),
                         ("tau2_bulk_fv", Decimal("4.5899999999999998")),
                         ("phi_se_voxel", Decimal("1E-999999999999999999")),   # float() reads 0.0; ~1e18 digits
                         ("tau2_bulk_fv", Decimal("NaN")), ("tau2_bulk_fv", Fraction(459, 100))):
            self.assertEqual(w1h.row_storage_off_precision_w1h({**row, key: bad}), [key], (key, bad))
            self.assertIs(w1h.row_storage_consistent_w1h({**row, key: bad}), False, (key, bad))


class TestV04OutputsAndTools(unittest.TestCase):
    def test_52_output_write_failure_is_a_fixed_code(self):
        """Codex H2F-P201 (ledger W1HGC-P201, P2): with the output's parent path an ordinary file, RUN_TAU2_16 and
        EVAL_W1H ended with rc 1, an empty stdout and a traceback carrying the path on stderr.  v0.4: at the outermost
        level an output write failure prints one fixed-code record (status OUTPUT_WRITE_FAILED) and exits 2; nothing on
        stderr, no path, no traceback.  EVAL writes its detail record before the published one, so a failed write leaves
        no published verdict behind; RUN_TAU2_16 writes the refusal marker before its detail."""
        import subprocess  # noqa: PLC0415
        w1h = _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        flags = w1h._flags()

        def expected(step):
            return {"step": step, "rc": 2, "status": "OUTPUT_WRITE_FAILED", "tool_version": w1h.WAVE1H_TOOL_VERSION,
                    **flags}

        def check_failure(where, rc, stdout, stderr, step, root):
            self.assertEqual(rc, 2, where)
            self.assertEqual(stderr, "", where)
            for text in (stdout, stderr):
                self.assertNotIn("Traceback", text, where)
                self.assertNotIn("CANARY", text, where)
                self.assertNotIn(str(root), text, where)
            obj = json.loads(stdout)
            codes = obj.pop("reason_codes", None)
            self.assertEqual(obj, expected(step), where)
            self.assertTrue(isinstance(codes, list) and codes, (where, codes))
            for c in codes:
                self.assertTrue(c.startswith("output_write_failed") and _is_fixed_code(w1h, c), (where, c))

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "CANARY").write_text("an ordinary file where a directory is expected\n", encoding="utf-8")
            eval_args = []
            for role in ("r101", "r202", "h1", "h2"):
                for flag in (("receipt", "npz", "t16", "recomputed-t16") if role[0] == "r" else ("receipt", "npz", "t16")):
                    eval_args += [f"--{role}-{flag}", "absent"]
            cases = (("RUN_TAU2_16", ["--arm", H1, "--npz", "absent.npz"]),
                     ("EVAL_W1H", eval_args + ["--run-id", TEST_RUN_ID]),
                     ("VERIFY_REUSE", ["--arm", G1, "--receipt", "absent", "--t16", "absent"]))
            for cmd, args in cases:
                for dest in ("ordinary.json", "CANARY/out.json"):
                    r = subprocess.run([sys.executable, "-B", str(tool), cmd, *args, "--out", dest], cwd=root,
                                       capture_output=True, text=True, check=False)
                    where = f"{cmd}:{dest}"
                    if dest.startswith("CANARY"):
                        check_failure(where, r.returncode, r.stdout, r.stderr, cmd, root)
                    else:                                         # control: the ordinary refusal / TECH, rc 2
                        self.assertEqual((r.returncode, r.stderr), (2, ""), where)
                        self.assertNotIn("Traceback", r.stdout, where)
                        self.assertNotEqual(json.loads(r.stdout).get("status"), "OUTPUT_WRITE_FAILED", where)
            # EVAL: the detail record cannot be written (a directory stands at its path) -> no published record
            (root / "ev2.detail.json").mkdir()
            r = subprocess.run([sys.executable, "-B", str(tool), "EVAL_W1H", *eval_args, "--run-id", TEST_RUN_ID,
                                "--out", "ev2.json"], cwd=root, capture_output=True, text=True, check=False)
            check_failure("EVAL_W1H:detail_blocked", r.returncode, r.stdout, r.stderr, "EVAL_W1H", root)
            self.assertFalse((root / "ev2.json").exists())
            # RUN_TAU2_16 refusal: the refusal marker is written first; its detail cannot be -> fixed code, marker kept
            (root / "t16b.json.refused.detail.json").mkdir()
            r = subprocess.run([sys.executable, "-B", str(tool), "RUN_TAU2_16", "--arm", H1, "--npz", "absent.npz",
                                "--out", "t16b.json"], cwd=root, capture_output=True, text=True, check=False)
            check_failure("RUN_TAU2_16:detail_blocked", r.returncode, r.stdout, r.stderr, "RUN_TAU2_16", root)
            self.assertTrue((root / "t16b.json.refused.json").is_file())
            # RUN_TAU2_16 success path (in process, estimator mocked): the result file cannot be written
            rec14 = _four_receipts(w1h)[1]
            p = root / "state.npz"
            _write_state_npz(p, rec14)
            est = {"status": "OK", "rc": 0, "arm": H1, "tau2_geom16": 4.321, "window_box": [0.025, 0.55],
                   "vox_nx": 280, "vox_ny": 280, "offsets": [{"tau2_bulk_fv": 4.321}]}
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", return_value=dict(est)), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, out, err, escaped = _run_main_both(w1h, ["RUN_TAU2_16", "--npz", p, "--arm", H1,
                                                             "--expect-npz-sha256", _sha(p), "--run-id", TEST_RUN_ID,
                                                             "--out", root / "CANARY" / "t16_ok.json"])
            self.assertIsNone(escaped)
            check_failure("RUN_TAU2_16:success_write", rc, out, err, "RUN_TAU2_16", root)
            self.assertNotIn("4.321", out)
            # mutation-test addition (v0.4 mutation run): the console itself cannot be written (closed stdout) after the
            # records were - rc 2, the fixed code on stderr, the records stay as computed (no second write over them)
            full = root / "full"
            full.mkdir()
            argv, patched, _paths = _cli_full_setup(w1h, full)
            closed, err_buf = io.StringIO(), io.StringIO()
            closed.close()
            escaped = None
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM), \
                    contextlib.redirect_stdout(closed), contextlib.redirect_stderr(err_buf):
                try:
                    rc = w1h.main([str(x) for x in argv])
                except Exception as exc:  # noqa: BLE001 - the finding would be that it escaped
                    rc, escaped = None, type(exc).__name__
            self.assertIsNone(escaped)
            self.assertEqual(rc, 2)
            obj = json.loads(err_buf.getvalue())
            self.assertEqual((obj["step"], obj["status"], obj["reason_codes"]),
                             ("EVAL_W1H", "OUTPUT_WRITE_FAILED", ["output_write_failed:ValueError"]))
            ev = json.loads((full / "eval.json").read_text(encoding="utf-8"))
            self.assertTrue(ev["both_go"], ev["tech_reasons"])
            self.assertIn("seeds", json.loads((full / "eval.detail.json").read_text(encoding="utf-8")))

    def test_53_api_adopted_tool_is_the_running_tool(self):
        """agy W1HFX2-P2-01 (ledger W1HGA-P201, P2): the Python API accepted an adopted tool set whose Wave 1H tool sha
        was any 64-hex ('0' * 64: EVAL GO / GO, binding OK); the CLI already compares it with the running file
        (verify_manifest_w1h).  v0.4: the API does the same comparison (sha256 of the running tool file)."""
        w1h = _import_w1h()
        live = _tool_fingerprints()
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        b_ok = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def stamped(adopted):
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID)
            for rec in (h1, h2):
                rec["tau2_geom16"]["w1h_provenance"]["tools"] = copy.deepcopy(adopted)
                rec["tau2_geom16"]["w1h_run"]["wave1h_tool_sha256"] = adopted["wave1h_tool_sha256"]
            recomp = copy.deepcopy(sealed)
            recomp["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
            recomp["w1h_provenance"]["tools"] = copy.deepcopy(adopted)
            recomp["w1h_test_only"] = False
            recomp["w1h_run"] = {"run_id": TEST_RUN_ID, "wave1h_tool_sha256": adopted["wave1h_tool_sha256"]}
            return (r101, h1, r202, h2), recomp

        rotated = live["wave1h_tool_sha256"][1:] + live["wave1h_tool_sha256"][:1]
        for other in ("0" * 64, rotated):
            adopted = {**live, "wave1h_tool_sha256": other}
            arms, recomp = stamped(adopted)
            res = w1h.evaluate_w1h_refine_12c_14c(*arms, reuse_binding=b_ok, reuse_inputs={G1: [], G3: []},
                                                  adopted_tools=adopted, run_id=TEST_RUN_ID)
            _assert_tech(self, res, "adopted_tools_not_running_tool:wave1h_tool_sha256")
            bnd = w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1, adopted_tools=adopted, run_id=TEST_RUN_ID)
            self.assertEqual(bnd["status"], "TECH_ERROR", bnd["reasons"])
            self.assertIn("adopted_tools_not_running_tool:wave1h_tool_sha256", bnd["reasons"])
        arms, recomp = stamped(live)                              # control: the running tool's own set
        res = w1h.evaluate_w1h_refine_12c_14c(*arms, reuse_binding=b_ok, reuse_inputs={G1: [], G3: []},
                                              adopted_tools=live, run_id=TEST_RUN_ID)
        self.assertTrue(res["both_go"], res["tech_reasons"])
        bnd = w1h.check_reuse_binding_w1h(sealed, recomp, arm_name=G1, adopted_tools=live, run_id=TEST_RUN_ID)
        self.assertEqual(bnd["status"], "OK", bnd["reasons"])

    def test_54_w1h_window_rule_name_is_the_registered_rule(self):
        """agy W1HFX2-P3-01 (ledger W1HGA-P301, P3): a 14c w1h_window record whose 'rule' said 'intersect' passed GO / GO
        (only its ends and grid were compared).  v0.4: rule = own_window_each_arm exactly, else TECH_ERROR."""
        w1h = _import_w1h()
        self.assertTrue(_eval4(w1h, *_four_receipts(w1h))["both_go"])          # control
        for side in ("h1", "h2"):
            for rule in ("intersect", "", None, "own_window_each_arm ", "OWN_WINDOW_EACH_ARM", KeyError):
                r101, h1, r202, h2 = _four_receipts(w1h)
                ww = {"h1": h1, "h2": h2}[side]["tau2_geom16"]["w1h_window"]
                if rule is KeyError:
                    del ww["rule"]
                else:
                    ww["rule"] = rule
                _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "window_chain:w1h_window_rule_not_own")


# ---------------------------------------------------------------------------
# v0.5 — two-window narrow recheck W1H-V04-RECHECK-1216 findings as tests (written before the tool fix)
# ---------------------------------------------------------------------------

def _json_with_token(obj, path, token, edit=None) -> str:
    """JSON text of obj (after the optional edit) with the value at path (keys / list indices) written as the given
    source token: the token reaches the reader as text, the way a hand-edited or damaged file would carry it."""
    o = copy.deepcopy(obj)
    if edit is not None:
        edit(o)
    cur = o
    for k in path[:-1]:
        cur = cur[k]
    cur[path[-1]] = "__W1H_TOKEN__"
    text = json.dumps(o)
    assert text.count('"__W1H_TOKEN__"') == 1, path
    return text.replace('"__W1H_TOKEN__"', token)


def _no_number_from(tc, detail, seed, where) -> None:
    """A refused input makes no comparison number (Phi, f_AM, pressures, transport) - not even in the detail record."""
    s = detail["seeds"][seed]
    tc.assertEqual([s.get(k) for k in ("d_phi_deformed_j_load", "d_f_am_top_hold_end", "rel_tau2_geom16")],
                   [None, None, None], where)
    tc.assertEqual((s.get("mech_reasons"), s.get("pair_pressure_parity")), ([], {}), where)


def _within_tol(t16: dict) -> None:
    """A t16 C1R record of the other registered pass class (WITHIN_TOL), abs_phi_raw exact 0."""
    t16["c1r_roll"].update(status="WITHIN_TOL_FULL_F64", abs_phi_raw=0.0)


class TestV05RawNumbers(unittest.TestCase):
    def test_55_cli_reads_every_number_from_the_json_source_text(self):
        """Codex H4-P101 (P1) / agy W1HV04-P2-01 (ledger W1HHC-P101, W1HHA-P201): outside the transport rows the source
        text of a number was not read.  The 14c receipt token ke_am_over_wext_target = -1e-324 (float -0.0) gave GO / GO
        (source < 0 = machine HOLD) and changed the next step; -1e-400 (agy) likewise; the t16 tokens r_gb = 1e-400 and
        C1R rel_tau2_raw = 1e-400 / 0.00000100000000000000005 (> 1e-6) are source TECH and gave GO / GO; the Phi token
        0.7586099999999999999 (source GO) gave a machine HOLD.  v0.5: every number of every JSON input must be the
        shortest float64 text of the float it becomes (trailing zeros and exponent spellings are the same value; a
        non-zero token that becomes +-0.0 = underflow; an integer float64 cannot hold = not float64; beyond the float64
        range = out of range), and the nine registered gate fields with a producer storage rule carry at most their
        stored digits (Phi and pressures 5, f_AM 4, KE 6, W_ext 8) - else the file is refused (fixed code, TECH_ERROR on
        both gates, no number made from it).  Exact zero and producer-format values keep their verdicts."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, paths = _cli_full_setup(w1h, tdp)
            files = {"h1_rec": tdp / "h1_rec.json", "h2_rec": tdp / "h2_rec.json", "h1_t16": paths["h1_t16"],
                     "r101_rc": paths["r101_recomputed_t16"]}
            orig = {k: p.read_bytes() for k, p in files.items()}

            def run(which=None, path=None, token=None, edit=None):
                for k, p in files.items():
                    p.write_bytes(orig[k])
                if which is not None:
                    files[which].write_text(_json_with_token(json.loads(orig[which]), path, token, edit),
                                            encoding="utf-8")
                rc, text = _run_main(w1h, argv)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                detail = json.loads((tdp / "eval.detail.json").read_text(encoding="utf-8"))
                return rc, text, ev, detail

            def same(which, path, token, want, edit=None):
                rc, _text, ev, _detail = run(which, path, token, edit)
                self.assertEqual((ev["mechanical_verdict"], ev["transport_verdict"], ev["tech_reasons"], rc),
                                 (*want, [], 0), (which, path, token))
                self.assertEqual((ev["check_scope"], ev["run_stamp_scope"]), ("FULL", "THIS_RUN"), (which, token))

            def tech(which, path, token, needles, edit=None, seed="s101", number_free=True):
                rc, text, ev, detail = run(which, path, token, edit)
                where = (which, path, token)
                _assert_tech(self, ev)
                self.assertEqual(rc, 2, where)
                for n in needles:
                    self.assertIn(n, ev["tech_reasons"], where)
                _scan_public(self, w1h, ev, where=f"eval:{where}")
                _scan_public(self, w1h, json.loads(text), where=f"console:{where}", text=text)
                if number_free:
                    _no_number_from(self, detail, seed, where)
                return ev

            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, _text, ev, _detail = run()
                self.assertEqual((rc, ev["both_go"]), (0, True), ev["tech_reasons"])
                rec, t16 = "s101_14c:receipt:", "s101_14c:t16:"
                # Codex H4-P101 / agy: the inclusive KE lower bound 0 <= KE; -1e-324 and -1e-400 become -0.0
                for tok in ("-1e-324", "-1e-400"):
                    tech("h1_rec", ("ke_am_over_wext_target",), tok,
                         (rec + "raw_number_underflow", rec + "raw_storage_off_precision:ke_am_over_wext_target"))
                tech("h2_rec", ("ke_se_over_wext_target",), "-1e-400",
                     ("s202_14c:receipt:raw_number_underflow",
                      "s202_14c:receipt:raw_storage_off_precision:ke_se_over_wext_target"), seed="s202")
                # inside a strict bound in the source (GO) that the float reads as the bound itself (v0.4 HOLD)
                tech("h1_rec", ("ke_am_over_wext_target",), "0.0099999999999999999",
                     (rec + "raw_number_not_float64", rec + "raw_storage_off_precision:ke_am_over_wext_target"))
                tech("h1_rec", ("phi_deformed_j_load",), "0.7586099999999999999",
                     (rec + "raw_number_not_float64", rec + "raw_storage_off_precision:phi_deformed_j_load"))
                tech("h1_rec", ("p_top_hold_last25_gpa",), "0.3124599999999999999",
                     (rec + "raw_number_not_float64", rec + "raw_storage_off_precision:p_top_hold_last25_gpa"))
                # more digits than the producer stores (f_AM round 4), a float64 value all the same
                tech("h1_rec", ("f_am_top_hold_end",), "0.85979", (rec + "raw_storage_off_precision:f_am_top_hold_end",))
                # agy: inclusive technical bounds in the t16 (r_gb == 0, C1R EXACT rel == 0, WITHIN_TOL rel <= 1e-6)
                tech("h1_t16", ("r_gb",), "1e-400", (t16 + "raw_number_underflow",))
                tech("h1_t16", ("c1r_roll", "rel_tau2_raw"), "1e-400", (t16 + "raw_number_underflow",))
                tech("h1_t16", ("c1r_roll", "rel_tau2_raw"), "0.00000100000000000000005",
                     (t16 + "raw_number_not_float64",), edit=_within_tol)
                # any other number of the inputs: the same float, a longer source text; integers float64 cannot hold
                for which, path, tok in (("h1_t16", ("window_box", 1), "0.55357142857142860000001"),
                                         ("h1_rec", ("z_floor_box",), "0.0249999999999999980000001"),
                                         ("h1_rec", ("trace", 2, "z_lid_um"), "10.5714285714285710000001")):
                    v = json.loads(orig[which])
                    for k in path:
                        v = v[k]
                    self.assertEqual(float(tok), v, (which, path))   # the float reader cannot tell them apart
                    tech(which, path, tok, (f"s101_14c:{'t16' if which == 'h1_t16' else 'receipt'}:raw_number_not_float64",))
                tech("h1_rec", ("w_ext_load",), "100000000000000000000001", (rec + "raw_number_not_float64",))
                tech("h1_rec", ("w_ext_load",), "1" + "0" * 400, (rec + "raw_number_out_of_range",))
                # the 12c recompute (bound to the sealed t16 field for field): r_gb 1e-400 equals the sealed 0.0 as a float
                tech("r101_rc", ("r_gb",), "1e-400", ("s101_12c:recomputed_t16:raw_number_underflow",
                                                      "s101_12c:reuse_binding_not_ok"), number_free=False)
                # exact zero, producer-format values and other spellings of the same value keep their verdicts
                go, mech_hold = ("GO", "GO"), ("SCIENTIFIC_HOLD", "GO")
                for tok, want in (("-0.0", go), ("0", go), ("0.0E-7", go), ("0.009999", go), ("9.999e-3", go),
                                  ("0.01", mech_hold), ("-0.000001", mech_hold), ("-1e-06", mech_hold)):
                    same("h1_rec", ("ke_am_over_wext_target",), tok, want)
                for tok, want in (("0.75860", go), ("0.75861", mech_hold), ("7.5861e-1", mech_hold),
                                  ("0.758610000", mech_hold)):
                    same("h1_rec", ("phi_deformed_j_load",), tok, want)
                for tok in ("0", "0.0", "-0.0", "0E+3"):
                    same("h1_t16", ("r_gb",), tok, go)
                for tok in ("1e-06", "0.0000010", "1E-6"):
                    same("h1_t16", ("c1r_roll", "rel_tau2_raw"), tok, go, edit=_within_tol)
                same("h1_rec", ("z_floor_box",), "2.4999999999999998e-2", go)
                same("h1_rec", ("w_ext_load",), "1", go)
                rc, _text, ev, _detail = run()                           # controls restored: GO / GO again
                self.assertEqual((rc, ev["both_go"]), (0, True), ev["tech_reasons"])

    def test_56_api_reads_every_number_by_its_own_value(self):
        """The same rule for the Python API (Codex: the API Decimal takes the same check; agy: Decimal('-1e-400') gave
        GO / GO through float()): a Decimal is read by its own value and digits before any float conversion, an integer
        float64 cannot hold and a Fraction are not stored numbers, a float is read by its shortest repr for the stored
        digits; a record that fails goes no further (TECH_ERROR on both gates, no comparison number, not even in the
        detail record); the 12c binding reads its two t16 the same way.  Producer values in any spelling keep their
        verdicts."""
        w1h = _import_w1h()
        b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def ev(path, val, edit=None, sink=None):
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID)
            if edit is not None:
                edit(h1["tau2_geom16"])
            cur = h1
            for k in path[:-1]:
                cur = cur[k]
            cur[path[-1]] = val
            return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID, detail_sink=sink)

        for path, val, codes, edit in (
            (("ke_am_over_wext_target",), Decimal("-1e-400"), ("raw_number_underflow",), None),
            (("ke_se_over_wext_target",), Decimal("-1E-324"), ("raw_number_underflow",), None),
            (("phi_deformed_j_load",), Decimal("0.7586099999999999999"),
             ("raw_number_not_float64", "raw_storage_off_precision:phi_deformed_j_load"), None),
            (("p_bot_at_target_gpa",), Decimal("0.2995300000000000000001"), ("raw_number_not_float64",), None),
            (("ke_am_over_wext_target",), 0.0099999, ("raw_storage_off_precision:ke_am_over_wext_target",), None),
            (("ke_am_over_wext_target",), Fraction(1, 4000), ("raw_number_type",), None),
            (("w_ext_load",), 10 ** 23 + 1, ("raw_number_not_float64",), None),
            (("w_ext_load",), 10 ** 400, ("raw_number_out_of_range",), None),
            (("tau2_geom16", "r_gb"), Decimal("1e-400"), ("raw_number_underflow",), None),
            (("tau2_geom16", "c1r_roll", "rel_tau2_raw"), Decimal("1E-400"), ("raw_number_underflow",), None),
            (("tau2_geom16", "c1r_roll", "rel_tau2_raw"), Decimal("0.00000100000000000000005"),
             ("raw_number_not_float64",), _within_tol),
            (("tau2_geom16", "c1r_roll", "tol"), Decimal("NaN"), ("raw_number_nonfinite",), None),
            (("trace", 2, "z_lid_um"), Decimal("10.5714285714285710000001"), ("raw_number_not_float64",), None),
            # mutation-test addition (v0.5 mutation run): a Decimal beyond the float64 range (float() reads inf)
            (("ke_am_over_wext_target",), Decimal("1E+400"), ("raw_number_out_of_range",), None),
        ):
            sink: dict = {}
            res = ev(path, val, edit, sink)
            _assert_tech(self, res)
            for c in codes:
                self.assertIn("s101_14c:" + c, res["tech_reasons"], (path, val))
            _no_number_from(self, sink, "s101", (path, val))
            _scan_public(self, w1h, res, where=f"api:{path}")
        # regression addition (v0.5, found by re-running Codex's W1H-FIX-RECHECK-1215 verify.py on the first v0.5 draft):
        # a gate-field value that is not a number at all stays with the required-field check (code required_field:<k>),
        # the stored-digit rule reads numbers only
        for val in (None, True, "0.1", float("nan"), float("inf"), [], {}):
            res = ev(("ke_am_over_wext_target",), val)
            _assert_tech(self, res, "required_field:ke_am_over_wext_target")
            self.assertFalse(any("raw_" in t for t in res["tech_reasons"]), (val, res["tech_reasons"]))
        go, mech_hold = ("GO", "GO"), ("SCIENTIFIC_HOLD", "GO")
        for path, val, want, edit in (
            (("ke_am_over_wext_target",), Decimal("0.000249"), go, None),
            (("ke_am_over_wext_target",), Decimal("2.490E-4"), go, None),
            (("ke_am_over_wext_target",), Decimal("-0"), go, None),
            (("ke_am_over_wext_target",), Decimal("-0.000001"), mech_hold, None),
            (("phi_deformed_j_load",), Decimal("0.75860"), go, None),
            (("phi_deformed_j_load",), Decimal("0.75861"), mech_hold, None),
            (("w_ext_load",), 1, go, None),
            (("tau2_geom16", "r_gb"), Decimal("0E-9"), go, None),
            (("tau2_geom16", "c1r_roll", "rel_tau2_raw"), Decimal("0.0000010"), go, _within_tol),
        ):
            res = ev(path, val, edit)
            self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]), ([], *want),
                             (path, val))
        # the 12c binding reads the sealed t16 and the recompute the same way (the C1R check made 0.0 of 1E-400)
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]

        def bind(**c1r):
            y = copy.deepcopy(sealed)
            y["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
            y["w1h_test_only"] = False
            y["c1r_roll"].update(c1r)
            return w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)

        bad = bind(status="EXACT_FULL_F64", rel_tau2_raw=Decimal("1E-400"), abs_phi_raw=0.0)
        self.assertEqual(bad["status"], "TECH_ERROR", bad["reasons"])
        self.assertTrue(any(r.startswith("recomputed:raw_number_underflow") for r in bad["reasons"]), bad["reasons"])
        ok = bind(status="EXACT_FULL_F64", rel_tau2_raw=Decimal("0"), abs_phi_raw=0.0)
        self.assertEqual(ok["status"], "OK", ok["reasons"])


class TestV05OutputsParserRecords(unittest.TestCase):
    def test_57_output_path_without_a_name_and_a_closed_pipe(self):
        """Codex H4-P201 / agy W1HV04-P2-02 (ledger W1HHC-P201, W1HHA-P202): --out . / '/' / '' (no file name) made the
        detail path or the refusal marker with Path.with_name outside the write guard: rc 1 and a traceback carrying
        the tool path.  And with the reader of stdout gone, --check-w1h printed its fixed record on stderr but the
        interpreter's final flush of the buffered stdout failed again (rc 120, 'Exception ignored') - whenever stdout is
        block-buffered (no PYTHONUNBUFFERED), on 3.11 and 3.13 as on Codex's 3.12.  v0.5: the output name is checked
        before any path is made from it (fixed code output_write_failed:output_path_without_name, rc 2, nothing
        written); after a failed console write stdout is pointed at the null device (rc 2, one fixed record on stderr);
        an input path without a name is a missing input (no unhandled exception)."""
        import subprocess  # noqa: PLC0415
        w1h = _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        flags = w1h._flags()
        eval_args = []
        for role in ("r101", "r202", "h1", "h2"):
            for flag in (("receipt", "npz", "t16", "recomputed-t16") if role[0] == "r" else ("receipt", "npz", "t16")):
                eval_args += [f"--{role}-{flag}", "absent"]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "CANARY_root"
            root.mkdir()
            cases = (("RUN_TAU2_16", ["--arm", H1, "--npz", "absent.npz"]),
                     ("EVAL_W1H", eval_args + ["--run-id", TEST_RUN_ID]),
                     ("VERIFY_REUSE", ["--arm", G1, "--receipt", "absent", "--t16", "absent"]))
            for cmd, args in cases:
                for dest in (".", "", "..") + (("/",) if cmd != "VERIFY_REUSE" else ()):
                    before = sorted(p.name for p in root.iterdir())
                    r = subprocess.run([sys.executable, "-B", str(tool), cmd, *args, "--out", dest], cwd=root,
                                       capture_output=True, text=True, check=False)
                    where = f"{cmd}:{dest!r}"
                    self.assertEqual((r.returncode, r.stderr), (2, ""), where)
                    for text in (r.stdout, r.stderr):
                        self.assertNotIn("Traceback", text, where)
                        self.assertNotIn("CANARY", text, where)
                    self.assertEqual(json.loads(r.stdout),
                                     {"step": cmd, "rc": 2, "status": "OUTPUT_WRITE_FAILED",
                                      "reason_codes": ["output_write_failed:output_path_without_name"],
                                      "tool_version": w1h.WAVE1H_TOOL_VERSION, **flags}, where)
                    self.assertEqual(sorted(p.name for p in root.iterdir()), before, where)   # nothing written
            # the reader of stdout has gone before the console line (block-buffered stdout, and unbuffered as control)
            env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
            for label, argv2, extra, step in (
                ("check", ["--check-w1h"], {}, "CHECK_W1H"),
                ("check_unbuffered", ["--check-w1h"], {"PYTHONUNBUFFERED": "1"}, "CHECK_W1H"),
                ("eval", ["EVAL_W1H", *eval_args, "--run-id", TEST_RUN_ID, "--out", "pipe_eval.json"], {}, "EVAL_W1H"),
                # mutation-test addition (v0.5 mutation run): no command - argparse's help text stays in the buffer
                # (argparse swallows the write error), so only main()'s last flush can report it
                ("help", [], {}, "CLI"),
            ):
                rd, wr = os.pipe()
                os.close(rd)
                try:
                    r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=root, stdout=wr,
                                       stderr=subprocess.PIPE, env={**env, **extra}, check=False)
                finally:
                    os.close(wr)
                err = r.stderr.decode("utf-8")
                self.assertEqual(r.returncode, 2, (label, err))
                self.assertNotIn("Exception ignored", err, label)
                self.assertNotIn("Traceback", err, label)
                obj = json.loads(err)
                self.assertEqual((obj["step"], obj["status"], obj["reason_codes"]),
                                 (step, "OUTPUT_WRITE_FAILED", ["output_write_failed:BrokenPipeError"]), label)
            ev = json.loads((root / "pipe_eval.json").read_text(encoding="utf-8"))   # records first, then the console
            self.assertEqual(ev["mechanical_verdict"], "TECH_ERROR")
            # same-class addition (v0.5, after the tests-first commit): stdout and stderr on one pipe whose reader has
            # gone (2>&1) - nothing can be reported, and the exit status stays 2 (v0.4 and the first v0.5 draft: 120)
            rd, wr = os.pipe()
            os.close(rd)
            try:
                r = subprocess.run([sys.executable, "-B", str(tool), "--check-w1h"], cwd=root, stdout=wr, stderr=wr,
                                   env=env, check=False)
            finally:
                os.close(wr)
            self.assertEqual(r.returncode, 2)
            # an input path without a name: a missing input (the refusal-beside check made a path from its name)
            argv = ["EVAL_W1H", *eval_args, "--run-id", TEST_RUN_ID, "--out", str(root / "noname_eval.json")]
            argv[argv.index("--h1-t16") + 1] = "."
            rc, _text = _run_main(w1h, argv)
            ev = json.loads((root / "noname_eval.json").read_text(encoding="utf-8"))
            self.assertEqual(rc, 2)
            self.assertIn("s101_14c:t16:file_missing", ev["tech_reasons"])
            self.assertFalse(any("unhandled_eval_exception" in t for t in ev["tech_reasons"]), ev["tech_reasons"])

    def test_58_argument_parser_does_not_touch_a_closed_console(self):
        """agy W1HV04-P2-03 (ledger W1HHA-P203): on Python 3.14 argparse asks the console about colour (isatty) whenever
        it builds a help formatter, which add_argument does - so _build_parser_w1h(), outside main()'s guard, raised
        ValueError on a closed console and test_52 failed there (the POSIX 1>&- case is fine: sys.stdout is None).
        The 3.14 behaviour is imitated here on any Python: ArgumentParser takes color (default on) and, with colour on,
        every formatter asks sys.stdout.isatty().  v0.5: the parsers are built with colour off where argparse has the
        switch (read when the parser is built), and a failure while the parser is built or reads the arguments still
        ends in one fixed-code record (rc 2) - nothing escapes main()."""
        import argparse  # noqa: PLC0415
        import inspect  # noqa: PLC0415
        w1h = _import_w1h()
        orig_init, orig_fmt = argparse.ArgumentParser.__init__, argparse.ArgumentParser._get_formatter
        orig_takes_color = "color" in inspect.signature(orig_init).parameters

        def init_314(self, *args, color=True, **kw):
            self.color = color
            # v0.6 (agy W1HV05-P2-01): hand the switch on to an argparse that takes it (a real 3.14) - swallowing it
            # left the real parser's colour on and the imitation failed there for its own reason
            if orig_takes_color:
                kw["color"] = color
            orig_init(self, *args, **kw)

        def fmt_314(self):
            if getattr(self, "color", True):
                sys.stdout.isatty()                  # 3.14 _colorize.can_colorize(): ValueError on a closed stream
            return orig_fmt(self)

        def fmt_always(self):                        # an argparse that asks the console whatever the colour switch says
            sys.stdout.isatty()
            return orig_fmt(self)

        with tempfile.TemporaryDirectory() as td:
            full = Path(td) / "full"
            full.mkdir()
            argv, patched, _paths = _cli_full_setup(w1h, full)
            for label, fmt in (("py314", fmt_314), ("always", fmt_always)):
                for p in (full / "eval.json", full / "eval.detail.json"):
                    if p.exists():
                        p.unlink()
                closed, err_buf = io.StringIO(), io.StringIO()
                closed.close()
                escaped = None
                with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                        mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM), \
                        mock.patch.object(argparse.ArgumentParser, "__init__", init_314), \
                        mock.patch.object(argparse.ArgumentParser, "_get_formatter", fmt), \
                        contextlib.redirect_stdout(closed), contextlib.redirect_stderr(err_buf):
                    try:
                        rc = w1h.main([str(x) for x in argv])
                    except Exception as exc:  # noqa: BLE001 - the finding is that it escaped
                        rc, escaped = None, type(exc).__name__
                self.assertIsNone(escaped, label)
                self.assertEqual(rc, 2, label)
                obj = json.loads(err_buf.getvalue())
                self.assertEqual((obj["status"], obj["reason_codes"]),
                                 ("OUTPUT_WRITE_FAILED", ["output_write_failed:ValueError"]), label)
                if label == "py314":                 # colour off: the same run as test_52's closed console on 3.11
                    self.assertEqual(obj["step"], "EVAL_W1H")
                    ev = json.loads((full / "eval.json").read_text(encoding="utf-8"))
                    self.assertTrue(ev["both_go"], ev["tech_reasons"])
                else:                                # the parser itself could not be built: nothing run, nothing written
                    self.assertEqual(obj["step"], "CLI")
                    self.assertFalse((full / "eval.json").exists())

    def test_59_detail_decimal_text_and_recompute_window_rule(self):
        """agy W1HV04-P3-01 (ledger W1HHA-P301): the detail-record writer turned an API Decimal into the text 'Decimal'.
        v0.5: a Decimal is written as its own text.  agy W1HV04-P3-02 (W1HHA-P302): the binding did not read the 12c
        recompute's w1h_window rule ('intersect' = OK).  v0.5: when the recompute carries the record its rule must be
        own_window_each_arm (else TECH_ERROR); the sealed Stage 1 t16 and a recompute without the record read as before
        (its window ends and all 16 offsets are compared with the sealed t16 field by field anyway)."""
        w1h = _import_w1h()
        self.assertEqual(w1h._json_safe(Decimal("4.5900")), "4.5900")
        self.assertEqual(w1h._json_safe({"a": [Decimal("459e-2"), Decimal("NaN"), Decimal("-0")]}),
                         {"a": ["4.59", "NaN", "-0"]})
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "d.detail.json"
            w1h._write_detail_json(p, {"row": {"tau2_bulk_fv": Decimal("4.9000"), "phi_se_voxel": 0.3125}})
            self.assertEqual(json.loads(p.read_text(encoding="utf-8")),
                             {"row": {"tau2_bulk_fv": "4.9000", "phi_se_voxel": 0.3125}})
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        self.assertNotIn("w1h_window", sealed)                     # the sealed Stage 1 t16 has no such record
        pin = w1h.WAVE1H_REUSE_12C[G1]
        base = copy.deepcopy(sealed)
        base["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        base["w1h_test_only"] = False
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, base, arm_name=G1)["status"], "OK")   # as before
        good = copy.deepcopy(base)
        good["w1h_window"] = _window_record_test(sealed["window_box"][0], sealed["window_box"][1], sealed["vox_nx"])
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, good, arm_name=G1)["status"], "OK")
        for rule in ("intersect", "", None, "own_window_each_arm ", "OWN_WINDOW_EACH_ARM", KeyError, "not_a_record"):
            y = copy.deepcopy(good)
            if rule is KeyError:
                del y["w1h_window"]["rule"]
            elif rule == "not_a_record":
                y["w1h_window"] = "own_window_each_arm"
            else:
                y["w1h_window"]["rule"] = rule
            r = w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)
            self.assertEqual(r["status"], "TECH_ERROR", rule)
            self.assertIn("recomputed_w1h_window_rule_not_own", r["reasons"], rule)


#: v0.6 (Codex H5-P101): one value written as a JSON integer, a decimal and an exponent spelling, with the verdict the
#: registration's rule gives all three (section 8-A A-8: the source value must be the shortest float64 text of the
#: float it becomes).  1000000000000000100 and 1e23 are such texts; 1000000000000000128 is the float's exact binary
#: value but not its shortest text; 2^53 + 1 is no float64 at all.
SPELLING_TRIPLES = (
    (("1000000000000000100", "1000000000000000100.0", "10000000000000001e2"), "GO"),
    (("1000000000000000128", "1000000000000000128.0", "1000000000000000128e0"), "TECH"),
    (("100000000000000000000000", "1e23", "1.0E+23"), "GO"),
    (("9007199254740993", "9007199254740993.0", "9.007199254740993e15"), "TECH"),
    (("9007199254740992", "9007199254740992.0", "9.007199254740992E15"), "GO"),
    (("1", "1.00", "1e0"), "GO"),
)


def _api_value(tok: str):
    """The Python API form of a JSON token: an integer token as int, any other as Decimal (its own digits)."""
    return int(tok) if re.fullmatch(r"-?[0-9]+", tok) else Decimal(tok)


class _TextFloat(float):
    """A float whose text is another number (the frozen transport arithmetic reads row values through str())."""

    def __str__(self) -> str:
        return "4.5900000000000001"


class _TextDecimal(Decimal):
    """A Decimal whose text is another number."""

    def __str__(self) -> str:
        return "4.5900000000000001"


class _TextKe(float):
    def __str__(self) -> str:
        return "-0.000249"


class _TextInt(int):
    def __str__(self) -> str:
        return "1"


class _PlainFloat(float):
    """A float subclass with the float's own text (refused all the same: its str() / float() could be overridden)."""


class TestV06NumberRule(unittest.TestCase):
    def test_60_cli_integer_decimal_and_exponent_spellings_read_one_rule(self):
        """Codex H5-P101 (P1, ledger proposal W1HIC-P101): v0.5 read a JSON integer by the float's exact binary value
        (f == i) and a decimal or exponent token by the float's shortest text (Decimal(repr(f)) == value), so one value
        split by its spelling: w_ext_load 1000000000000000100 was TECH as an integer and GO as '.0' / exponent, and
        1000000000000000128 the other way round (10^23 and 1e23 likewise).  v0.6: an integer takes the same rule as the
        other spellings (the registration's rule, section 8-A A-8), on any field - an extra field included; the integer
        format checks of identity / count fields (grid, state-file bytes) stay as they were."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, paths = _cli_full_setup(w1h, tdp)
            files = {"h1_rec": tdp / "h1_rec.json", "h1_t16": paths["h1_t16"]}
            orig = {k: p.read_bytes() for k, p in files.items()}

            def run(which=None, text=None):
                for k, p in files.items():
                    p.write_bytes(orig[k])
                if which is not None:
                    files[which].write_text(text, encoding="utf-8")
                rc, out = _run_main(w1h, argv)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                detail = json.loads((tdp / "eval.detail.json").read_text(encoding="utf-8"))
                return rc, out, ev, detail

            def check(which, text, want, needles, where, number_free=True):
                rc, out, ev, detail = run(which, text)
                if want == "GO":
                    self.assertEqual((rc, ev["both_go"], ev["tech_reasons"], ev["check_scope"]), (0, True, [], "FULL"),
                                     where)
                    return
                _assert_tech(self, ev)
                self.assertEqual(rc, 2, where)
                for n in needles:
                    self.assertIn(n, ev["tech_reasons"], where)
                _scan_public(self, w1h, ev, where=f"eval:{where}")
                _scan_public(self, w1h, json.loads(out), where=f"console:{where}", text=out)
                if number_free:
                    _no_number_from(self, detail, "s101", where)

            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                rc, _out, ev, _detail = run()
                self.assertEqual((rc, ev["both_go"]), (0, True), ev["tech_reasons"])
                rec = json.loads(orig["h1_rec"])
                for spellings, want in SPELLING_TRIPLES:
                    for tok in spellings:
                        check("h1_rec", _json_with_token(rec, ("w_ext_load",), tok), want,
                              ("s101_14c:receipt:raw_number_not_float64",), ("w_ext_load", tok))
                # the rule is the same on any number of the file (an extra field the evaluation never reads)
                for tok, want in (("1000000000000000100", "GO"), ("1000000000000000128", "TECH"),
                                  ("[10000000000000001e2]", "GO"), ("[1000000000000000128.0]", "TECH")):
                    r = copy.deepcopy(rec)
                    r["CANARY_extra"] = {"n": "__W1H_TOKEN__"}
                    check("h1_rec", json.dumps(r).replace('"__W1H_TOKEN__"', tok), want,
                          ("s101_14c:receipt:raw_number_not_float64",), ("extra", tok))
                # integer format checks of identity / count fields stay: a decimal spelling of a grid size or of the
                # state-file byte count is refused by those checks, as before (the number rule passes it)
                for tok, want in (("280", "GO"), ("280.0", "TECH"), ("2.8e2", "TECH")):
                    check("h1_rec", _json_with_token(rec, ("grid", 0), tok), want,
                          ("s101_14c:registered_grid:receipt_grid",), ("grid", tok), number_free=False)
                t16 = json.loads(orig["h1_t16"])
                nb = t16["w1h_provenance"]["input_npz"]["bytes"]
                for tok, want in ((str(nb), "GO"), (f"{nb}.0", "TECH"), (f"{nb}e0", "TECH")):
                    rc, _out, ev, _detail = run("h1_t16", _json_with_token(t16, ("w1h_provenance", "input_npz", "bytes"),
                                                                           tok))
                    if want == "GO":
                        self.assertEqual((rc, ev["both_go"]), (0, True), (tok, ev["tech_reasons"]))
                    else:
                        _assert_tech(self, ev, "s101_14c:t16_input_npz_bytes_invalid")
                        self.assertFalse(any("raw_number" in t for t in ev["tech_reasons"]), (tok, ev["tech_reasons"]))
                rc, _out, ev, _detail = run()
                self.assertEqual((rc, ev["both_go"]), (0, True), ev["tech_reasons"])

    def test_61_api_integer_decimal_and_exponent_values_read_one_rule(self):
        """Codex H5-P101 for the Python API: an int, a Decimal written with '.0' and one with an exponent are one value
        and take one rule - the verdicts of test_60, value for value; a float carries no source text and is read by its
        shortest repr.  The 12c binding reads an integer the same way."""
        w1h = _import_w1h()
        b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def ev(val, key="w_ext_load"):
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID)
            h1[key] = val
            sink: dict = {}
            res = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID, detail_sink=sink)
            return res, sink

        for spellings, want in SPELLING_TRIPLES:
            for tok in spellings:
                val = _api_value(tok)
                res, sink = ev(val)
                where = (tok, type(val).__name__)
                if want == "GO":
                    self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]),
                                     ([], "GO", "GO"), where)
                else:
                    _assert_tech(self, res, "s101_14c:raw_number_not_float64")
                    _no_number_from(self, sink, "s101", where)
                    _scan_public(self, w1h, res, where=f"api:{where}")
        res, _sink = ev(float("1000000000000000128"))          # the float both first spellings become: GO
        self.assertEqual((res["tech_reasons"], res["both_go"]), ([], True))
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        for val, want in ((1000000000000000100, "OK"), (Decimal("10000000000000001e2"), "OK"),
                          (1000000000000000128, "TECH_ERROR"), (Decimal("1000000000000000128.0"), "TECH_ERROR")):
            y = copy.deepcopy(sealed)
            y["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
            y["w1h_test_only"] = False
            y["CANARY_extra"] = [val]
            r = w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)
            self.assertEqual(r["status"], want, (val, r["reasons"]))
            if want != "OK":
                self.assertTrue(any(x.startswith("recomputed:raw_number_not_float64") for x in r["reasons"]), r["reasons"])

    def test_62_api_takes_named_value_types_only(self):
        """Codex H5-P102 (P1, ledger proposal W1HIC-P102): the API's value types were open.  np.longdouble('-1e-400')
        and a 0-d array of Decimal('-1e-400') skipped the number rule (a NumPy float was taken as its own value, an
        array is no number) and became -0.0 in the frozen checks: KE inclusive bound passed, GO / GO and the next step.
        On the exact transport tie 5.10 : 4.59 (10 %, HOLD) one 14c row given as np.longdouble / a 0-d array of
        '4.5900000000000001' was read as 4.59 by the stored-digit check and as ...0001 by the frozen exact product
        (str()): GO.  The same class: np.bool_(False) and bytearray(b'-1e-400') read as 0 / -0.0 by float(), a
        float or Decimal subclass whose text is another number.  v0.6: an API record holds dict / list / tuple, str,
        bool, None and the numbers Decimal, int, float of exactly those types, and NumPy float64 when its text is its
        value; any other value (a subclass of Decimal / int / float included) is refused before any float is made of
        it (raw_number_type) and the pair goes no further.  Its completion class for the returned record is still read
        (the request's wording, Codex H5-P301)."""
        w1h = _import_w1h()
        b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def ev(path, val, sink=None, **over):
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID, **over)
            cur = h1
            for k in path[:-1]:
                cur = cur[k]
            cur[path[-1]] = val
            return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID, detail_sink=sink)

        ke = ("ke_am_over_wext_target",)
        refused = [np.array(Decimal("-1e-400")), np.array(-0.0), np.array([0.000249]), np.float32(0.0), np.int64(0),
                   np.bool_(False), bytearray(b"-1e-400"), complex(0, 0), Fraction(1, 4000), _TextKe(0.000249),
                   {1, 2}]
        if np.finfo(np.longdouble).nmant > 52:                 # extended precision on this platform
            refused += [np.longdouble("-1e-400"), np.longdouble("0.0099999999999999999")]
        else:
            refused += [np.longdouble("0.000249")]
        # mutation-test addition (v0.6 mutation run): an int subclass whose text is another number
        refused.append(_TextInt(0))
        for val in refused:
            sink: dict = {}
            res = ev(ke, val, sink)
            where = (type(val).__name__, repr(val))
            _assert_tech(self, res, "s101_14c:raw_number_type")
            _no_number_from(self, sink, "s101", where)
            _scan_public(self, w1h, res, where=f"api:{where}")
        # mutation-test addition (v0.6 mutation run): a NumPy float64 NaN is a float like float('nan') - the
        # required-field check reads it (test_56 regression), not the type rule
        res = ev(ke, np.float64("nan"))
        _assert_tech(self, res, "required_field:ke_am_over_wext_target")
        self.assertFalse(any("raw_" in t for t in res["tech_reasons"]), res["tech_reasons"])
        # v0.6 narrowing (after the tests-first commit: exact types, not "subclass with the same text"): a subclass is
        # refused even when its text is the float's; NumPy float64 is taken while its text is its value, and refused
        # where NumPy prints it as another number (legacy print mode: 12 digits)
        _assert_tech(self, ev(ke, _PlainFloat(0.000249)), "s101_14c:raw_number_type")
        wb1 = _four_receipts(w1h, run_id=TEST_RUN_ID)[1]["tau2_geom16"]["window_box"][1]
        self.assertNotEqual(Decimal(repr(wb1)), Decimal(f"{wb1:.12g}"))
        res = ev(("tau2_geom16", "window_box", 1), np.float64(wb1))
        self.assertEqual((res["tech_reasons"], res["both_go"]), ([], True))
        with np.printoptions(legacy="1.13"):
            self.assertNotEqual(str(np.float64(wb1)), repr(wb1))
            res = ev(("tau2_geom16", "window_box", 1), np.float64(wb1))
        _assert_tech(self, res, "s101_14c:raw_number_type")
        go, mech_hold, trans_hold = ("GO", "GO"), ("SCIENTIFIC_HOLD", "GO"), ("GO", "SCIENTIFIC_HOLD")
        for val, want in ((0.000249, go), (np.float64(0.000249), go), (Decimal("0.000249"), go),
                          (np.float64(0.01), mech_hold), (Decimal("-0"), go)):
            res = ev(ke, val)
            self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]), ([], *want),
                             (type(val).__name__, val))
        # the exact transport tie (s101 5.10 : 4.59 = 10 %, HOLD) with one 14c row in another type
        row = ("tau2_geom16", "offsets", 1, "tau2_bulk_fv")
        for val in (4.59, np.float64(4.59), Decimal("4.5900")):
            res = ev(row, val, t_h1=4.59)
            self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]), ([], *trans_hold),
                             (type(val).__name__, val))
        tie_refused = [np.array(Decimal("4.5900000000000001")), _TextFloat(4.59), _TextDecimal("4.59")]
        if np.finfo(np.longdouble).nmant > 52:
            tie_refused.append(np.longdouble("4.5900000000000001"))
        for val in tie_refused:
            sink = {}
            res = ev(row, val, sink, t_h1=4.59)
            where = ("tie", type(val).__name__)
            _assert_tech(self, res, "s101_14c:raw_number_type")
            _no_number_from(self, sink, "s101", where)
        # the 12c binding takes the same types (a NumPy scalar in the recompute is refused before the comparison)
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        y = copy.deepcopy(sealed)
        y["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        y["w1h_test_only"] = False
        y["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=np.array(Decimal("1E-400")), abs_phi_raw=0.0)
        r = w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)
        self.assertEqual(r["status"], "TECH_ERROR", r["reasons"])
        self.assertTrue(any(x.startswith("recomputed:raw_number_type") for x in r["reasons"]), r["reasons"])
        # Codex H5-P301 (the request's wording): a refused pair gets no scientific comparison and no state-file check,
        # and its completion class for the returned record is still read
        with mock.patch.object(w1g, "_check_arm_mechanical", wraps=w1g._check_arm_mechanical) as mech, \
                mock.patch.object(w1g, "classify_w1g_arm_completion", wraps=w1g.classify_w1g_arm_completion) as comp:
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID)
            h1["ke_am_over_wext_target"] = Decimal("-1e-400")
            res = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID)
        _assert_tech(self, res, "s101_14c:raw_number_underflow")
        self.assertFalse(any(c.args and c.args[0] is h1 for c in mech.call_args_list))
        self.assertTrue(any(len(c.args) > 1 and c.args[1] is h1 for c in comp.call_args_list))
        self.assertEqual(res["check_scope"], "PARTIAL_NPZ_NOT_CHECKED")


class TestV06OutputsAndParser(unittest.TestCase):
    def test_63_output_name_is_read_from_the_command_line_text(self):
        """Codex H5-P201 (P2, ledger proposal W1HIC-P201): '--out marker/.' and '--out marker/' were turned into the
        path 'marker' by the argument parser (type=Path) before the name check saw them: VERIFY_REUSE wrote its TECH
        record over the file 'marker', RUN_TAU2_16 wrote two neighbours ('marker.refused.json' and its detail).  v0.6:
        the output name is read from the command-line text - a text that ends in a path separator or whose last part
        is '', '.' or '..' is refused before any path is made of it (output_write_failed:output_path_without_name,
        rc 2, nothing written)."""
        import subprocess  # noqa: PLC0415
        w1h = _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        flags = w1h._flags()
        eval_args = []
        for role in ("r101", "r202", "h1", "h2"):
            for flag in (("receipt", "npz", "t16", "recomputed-t16") if role[0] == "r" else ("receipt", "npz", "t16")):
                eval_args += [f"--{role}-{flag}", "absent"]
        cases = (("RUN_TAU2_16", ["--arm", H1, "--npz", "absent.npz"]),
                 ("EVAL_W1H", eval_args + ["--run-id", TEST_RUN_ID]),
                 ("VERIFY_REUSE", ["--arm", G1, "--receipt", "absent", "--t16", "absent"]))

        def snapshot(root):
            return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}

        for cmd, args in cases:
            for dest in ("marker/.", "marker/", "marker//", "marker/./", "sub/marker/.", "marker/x/.."):
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    (root / "sub").mkdir()
                    for p in (root / "marker", root / "sub" / "marker"):
                        p.write_bytes(b"synthetic marker file\n")
                    before = snapshot(root)
                    r = subprocess.run([sys.executable, "-B", str(tool), cmd, *args, "--out", dest], cwd=root,
                                       capture_output=True, text=True, check=False)
                    where = f"{cmd}:{dest!r}"
                    self.assertEqual((r.returncode, r.stderr), (2, ""), where)
                    self.assertNotIn("Traceback", r.stdout, where)
                    self.assertEqual(json.loads(r.stdout),
                                     {"step": cmd, "rc": 2, "status": "OUTPUT_WRITE_FAILED",
                                      "reason_codes": ["output_write_failed:output_path_without_name"],
                                      "tool_version": w1h.WAVE1H_TOOL_VERSION, **flags}, where)
                    self.assertEqual(snapshot(root), before, where)            # nothing written, nothing overwritten
        # controls: a name given in full still names its file
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r = subprocess.run([sys.executable, "-B", str(tool), "VERIFY_REUSE", "--arm", G1, "--receipt", "absent",
                                "--t16", "absent", "--out", "./marker"], cwd=root, capture_output=True, text=True,
                               check=False)
            self.assertEqual(r.returncode, 2)
            self.assertEqual(json.loads((root / "marker").read_text(encoding="utf-8"))["status"], "TECH_ERROR")
            r = subprocess.run([sys.executable, "-B", str(tool), "RUN_TAU2_16", "--arm", H1, "--npz", "absent.npz",
                                "--out", "sub_t16.json"], cwd=root, capture_output=True, text=True, check=False)
            self.assertEqual(r.returncode, 2)
            self.assertTrue((root / "sub_t16.json.refused.json").is_file())
        for text in ("marker/.", "marker/", "", ".", "..", "/", "a/.."):
            with self.assertRaises(w1h._OutputWriteFailed):
                w1h._require_output_name_w1h(text)
        for text in ("marker", "./marker", "dir/marker.json", Path("marker")):
            w1h._require_output_name_w1h(text)

    def test_64_parser_output_failure_is_a_fixed_code(self):
        """Codex H5-P202 (P2) / agy W1HV05-P3-01 (P3) (ledger proposals W1HIC-P202, W1HIA-P301): with the reader of
        stdout gone, '--help' and 'EVAL_W1H -h' ended with exit status 120 and 'Exception ignored' when stdout was
        block-buffered (argparse's own SystemExit skipped main()'s last flush) and with status 0 when it was not
        (argparse swallows the write error); no command printed its help and ended with status 1 there.  v0.6: the
        parser writes its texts and flushes at once, and a failure is the fixed-code record (step CLI, rc 2) - buffered
        or not, for the main parser and the sub-command parsers.  A help text that can be written exits 0 and a usage
        error keeps argparse's own text and status 2."""
        import subprocess  # noqa: PLC0415
        _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
        with tempfile.TemporaryDirectory() as td:
            for argv2 in (["--help"], ["-h"], ["EVAL_W1H", "-h"], ["RUN_TAU2_16", "--help"], []):
                for label, extra in (("buffered", {}), ("unbuffered", {"PYTHONUNBUFFERED": "1"})):
                    rd, wr = os.pipe()
                    os.close(rd)
                    try:
                        r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=td, stdout=wr,
                                           stderr=subprocess.PIPE, env={**env, **extra}, check=False)
                    finally:
                        os.close(wr)
                    err = r.stderr.decode("utf-8")
                    where = (argv2, label)
                    self.assertEqual(r.returncode, 2, (where, err))
                    self.assertNotIn("Exception ignored", err, where)
                    self.assertNotIn("Traceback", err, where)
                    obj = json.loads(err)
                    self.assertEqual((obj["step"], obj["status"], obj["reason_codes"]),
                                     ("CLI", "OUTPUT_WRITE_FAILED", ["output_write_failed:BrokenPipeError"]), where)
                # stdout and stderr on one pipe whose reader has gone: nothing can be reported, the status stays 2
                rd, wr = os.pipe()
                os.close(rd)
                try:
                    r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=td, stdout=wr, stderr=wr,
                                       env=env, check=False)
                finally:
                    os.close(wr)
                self.assertEqual(r.returncode, 2, argv2)
            # controls: help on a working pipe, and a usage error (argparse's own text and status)
            r = subprocess.run([sys.executable, "-B", str(tool), "--help"], cwd=td, capture_output=True, text=True,
                               env=env, check=False)
            self.assertEqual((r.returncode, r.stderr), (0, ""))
            self.assertIn("usage:", r.stdout)
            self.assertIn("EVAL_W1H", r.stdout)
            r = subprocess.run([sys.executable, "-B", str(tool), "EVAL_W1H", "--no-such-option"], cwd=td,
                               capture_output=True, text=True, env=env, check=False)
            self.assertEqual((r.returncode, r.stdout), (2, ""))
            self.assertIn("usage:", r.stderr)
            self.assertNotIn("Traceback", r.stderr)

    def test_65_help_formatter_never_asks_the_console_about_colour(self):
        """agy W1HV05-P2-01 (P2, ledger proposal W1HIA-P201): on the real Python 3.14 the v0.5 parser still asked a
        closed console about colour - argparse builds each help formatter as formatter_class(prog=...) without the
        parser's switch, and the formatter's own colour default (on) asks the console in its __init__; so
        ArgumentParser(color=False) was not enough, _build_parser_w1h() failed and test_52 / test_58 failed there
        (step CLI instead of EVAL_W1H; reproduced here on a real 3.14.5).  The 3.14 formatter is imitated on any
        Python: HelpFormatter takes color (default on) and asks sys.stdout.isatty() when it is on, _get_formatter builds
        it without the switch, then asks again if the parser's colour is on.  v0.6: the tool's formatter class takes
        colour off itself wherever the running formatter has the switch, so a closed console is touched only by the
        evaluation's own console line (step EVAL_W1H, the records written)."""
        import argparse  # noqa: PLC0415
        import inspect  # noqa: PLC0415
        w1h = _import_w1h()
        orig_p_init, orig_f_init = argparse.ArgumentParser.__init__, argparse.HelpFormatter.__init__
        p_takes = "color" in inspect.signature(orig_p_init).parameters
        f_takes = "color" in inspect.signature(orig_f_init).parameters

        def p_init_314(self, *args, color=True, **kw):
            self.color = color                    # 3.14 sets it before the help argument is added
            if p_takes:
                kw["color"] = color
            orig_p_init(self, *args, **kw)

        def f_init_314(self, prog, indent_increment=2, max_help_position=24, width=None, color=True):
            if color:
                sys.stdout.isatty()               # 3.14 HelpFormatter.__init__ -> _set_color -> can_colorize()
            orig_f_init(self, prog, indent_increment, max_help_position, width, **({"color": color} if f_takes else {}))

        def get_formatter_314(self):
            formatter = self.formatter_class(prog=self.prog)     # 3.14: built without the parser's colour switch
            if getattr(self, "color", True):
                sys.stdout.isatty()               # then formatter._set_color(self.color)
            return formatter

        def patches():
            return (mock.patch.object(argparse.ArgumentParser, "__init__", p_init_314),
                    mock.patch.object(argparse.HelpFormatter, "__init__", f_init_314),
                    mock.patch.object(argparse.ArgumentParser, "_get_formatter", get_formatter_314))

        closed = io.StringIO()
        closed.close()
        p1, p2, p3 = patches()
        with p1, p2, p3, contextlib.redirect_stdout(closed):
            ap = w1h._build_parser_w1h()                       # nothing asks the closed console
            text = ap.format_help()
        self.assertIn("EVAL_W1H", text)
        with tempfile.TemporaryDirectory() as td:
            full = Path(td) / "full"
            full.mkdir()
            argv, patched, _paths = _cli_full_setup(w1h, full)
            closed, err_buf = io.StringIO(), io.StringIO()
            closed.close()
            escaped = None
            p1, p2, p3 = patches()
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM), p1, p2, p3, \
                    contextlib.redirect_stdout(closed), contextlib.redirect_stderr(err_buf):
                try:
                    rc = w1h.main([str(x) for x in argv])
                except Exception as exc:  # noqa: BLE001 - the finding would be that it escaped
                    rc, escaped = None, type(exc).__name__
            self.assertIsNone(escaped)
            self.assertEqual(rc, 2)
            obj = json.loads(err_buf.getvalue())
            self.assertEqual((obj["step"], obj["status"], obj["reason_codes"]),
                             ("EVAL_W1H", "OUTPUT_WRITE_FAILED", ["output_write_failed:ValueError"]))
            ev = json.loads((full / "eval.json").read_text(encoding="utf-8"))
            self.assertTrue(ev["both_go"], ev["tech_reasons"])


class _Reading(NamedTuple):
    """Codex H6-P101 (W1H-V06-RECHECK-1216 api.py): a tuple subclass that holds one text and gives float() its number."""
    text: str

    def __float__(self) -> float:
        return float(self.text)


class _Printed(NamedTuple):
    """The same, and str() is the text (the frozen transport arithmetic reads a row value through str())."""
    text: str

    def __float__(self) -> float:
        return float(self.text)

    def __str__(self) -> str:
        return self.text


class _ClassTuple:
    """No tuple at all, but its own __class__ tells isinstance() it is one, and float() gives -1e-400 (= -0.0).  Only
    type() cannot be told otherwise."""
    __class__ = property(lambda self: tuple)  # type: ignore[assignment]

    def __iter__(self):
        return iter(())

    def __len__(self) -> int:
        return 0

    def __float__(self) -> float:
        return float("-1e-400")


class _ClassText:
    """Tells isinstance() it is a str through its own __class__; comparing it fails."""
    __class__ = property(lambda self: str)  # type: ignore[assignment]
    __hash__ = object.__hash__

    def __eq__(self, other):
        raise RuntimeError("compare")

    def __ne__(self, other):
        raise RuntimeError("compare")


class _EqFailsText(str):
    """A str subclass (text by the A-9 / A-10 types) whose own comparison fails inside the frozen checks."""
    __hash__ = str.__hash__

    def __eq__(self, other):
        raise RuntimeError("compare")

    def __ne__(self, other):
        raise RuntimeError("compare")


class _HashFailsText(str):
    """A str subclass (text) whose own hash fails."""

    def __hash__(self) -> int:
        raise RuntimeError("hash")


class _FlakyConsole(io.StringIO):
    """A console whose write (fail_on='write') or second flush (fail_on='flush2') fails once, then works."""

    def __init__(self, fail_on: str) -> None:
        super().__init__()
        self.fail_on, self.failed, self.flushes = fail_on, False, 0

    def write(self, s):
        if self.fail_on == "write" and not self.failed:
            self.failed = True
            raise BlockingIOError("busy")
        return super().write(s)

    def flush(self):
        self.flushes += 1
        if self.fail_on == "flush2" and self.flushes == 2 and not self.failed:
            self.failed = True
            raise BlockingIOError("busy")
        return super().flush()


class _NumberList(list):
    """A list subclass that gives float() a number."""

    def __float__(self) -> float:
        return float("-1e-400")


class _NumberDict(dict):
    """A dict subclass that gives float() a number."""

    def __float__(self) -> float:
        return float("-1e-400")


class _GetRaises(dict):
    """A dict subclass whose lookups run code of its own (here they fail); walking its items works."""

    def get(self, *args, **kw):
        raise RuntimeError("lookup")

    def __getitem__(self, key):
        raise RuntimeError("lookup")

    def __contains__(self, key):
        raise RuntimeError("lookup")


class _BadKey:
    """A dict key that is not text; its str(), repr() and format() fail."""

    def __str__(self) -> str:
        raise RuntimeError("key text")

    __repr__ = __str__

    def __format__(self, spec: str) -> str:
        raise RuntimeError("key text")


class _Touched(float):
    """A float subclass that records each special method the tool calls on it (float(), str(), comparisons ...)."""
    calls: list = []


def _touched_method(name: str):
    base = getattr(float, name)

    def method(self, *args):
        _Touched.calls.append(name)
        return base(self, *args)

    method.__name__ = name
    return method


for _name in ("__float__", "__int__", "__str__", "__repr__", "__format__", "__eq__", "__ne__", "__lt__", "__le__",
              "__gt__", "__ge__", "__hash__", "__bool__", "__round__", "__trunc__", "__abs__", "__neg__", "__pos__",
              "__add__", "__sub__", "__mul__", "__truediv__"):
    setattr(_Touched, _name, _touched_method(_name))


def _within_seconds(seconds: float, fn) -> tuple:
    """fn() under a POSIX interval timer: (True, result), or (False, None) when it runs longer (an endless walk)."""
    import signal  # noqa: PLC0415

    class _Late(Exception):
        pass

    def _alarm(signum, frame):
        raise _Late()

    old = signal.signal(signal.SIGALRM, _alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        return True, fn()
    except _Late:
        return False, None
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def _closed_stream_run(tool: Path, argv2: list, close: str, cwd: str, env: dict):
    """Run the tool with standard output ('1'), standard error ('2') or both ('12') closed by the shell before exec,
    so the interpreter starts with sys.stdout / sys.stderr = None (agy W1HV06-P2-02 used a preexec close)."""
    import subprocess  # noqa: PLC0415
    redir = {"1": "1>&-", "2": "2>&-", "12": "1>&- 2>&-"}[close]
    cmd = ["/bin/sh", "-c", f'exec "$@" {redir}', "sh", sys.executable, "-B", str(tool), *argv2]
    return subprocess.run(cmd, cwd=cwd, env=env, check=False,
                          stdout=None if "1" in close else subprocess.PIPE,
                          stderr=None if "2" in close else subprocess.PIPE)


class TestV07NumbersAndRecords(unittest.TestCase):
    def test_66_api_values_are_of_a_named_type_before_any_walk(self):
        """Codex H6-P101 (P1, ledger W1HJC-P101; reopens W1HIC-P102, W1HHC-P101): the v0.6 type rule looked at a value
        only when it was no dict / list / tuple, and those three were taken by isinstance() and walked.  A tuple
        subclass that gives float() a number (Codex's Reading / Printed, one text each) was walked as a container (its
        text passed as text) and then read as a number by the frozen checks: H1 KE Reading('-1e-400') = -0.0 gave GO /
        GO with all four state files checked (FULL / THIS_RUN); KE Reading('0.0000001') passed the six-digit rule; a row
        Printed('4.5900000000000001') on the exact transport tie 5.10 : 4.59 was read as 4.59 by the digit rule and as
        ...0001 by the frozen exact product (str()): GO / GO instead of the tie's SCIENTIFIC_HOLD.  The same class: a
        list or dict subclass with __float__, and an object whose own __class__ tells isinstance() it is a tuple.
        v0.7: only dict / list / tuple of exactly those types are walked, every other value is read by type() before any
        conversion - a value of another type is raw_number_type and the pair goes no further (A-9: no scientific
        comparison, no state-file check).  A plain tuple keeps its required-field code; 0, the exact tie and the 12c
        binding controls keep their verdicts."""
        w1h = _import_w1h()
        ke = ("ke_am_over_wext_target",)
        refused_ke = [_Reading("-1e-400"), _Reading("0.0000001"), _Printed("-1e-400"), _ClassTuple(), _NumberList(),
                      _NumberDict()]
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, _paths = _cli_full_setup(w1h, tdp)
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                with mock.patch.object(w1h, "evaluate_w1h_refine_12c_14c",
                                       wraps=w1h.evaluate_w1h_refine_12c_14c) as call:
                    rc, _out = _run_main(w1h, argv)
                self.assertEqual(rc, 0)
                args, kw = call.call_args
                self.assertEqual(kw["input_errors"], {})

                def replay(path, val):
                    """The evaluator's arguments as the CLI passed them, with one H1 field changed (Codex api.py)."""
                    a = copy.deepcopy(args)
                    cur = a[1]
                    for k in path[:-1]:
                        cur = cur[k]
                    cur[path[-1]] = val
                    sink: dict = {}
                    with mock.patch.object(w1g, "_check_arm_mechanical", wraps=w1g._check_arm_mechanical) as mech, \
                            mock.patch.object(w1h, "read_npz_identity_w1h", wraps=w1h.read_npz_identity_w1h) as npz:
                        res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
                    mech_h1 = any(c.args and c.args[0] is a[1] for c in mech.call_args_list)
                    return res, sink, mech_h1, npz.call_count

                res, _sink, mech_h1, n_npz = replay(ke, 0)
                self.assertEqual((res["both_go"], res["check_scope"], res["run_stamp_scope"], mech_h1, n_npz),
                                 (True, "FULL", "THIS_RUN", True, 4), res["tech_reasons"])
                res, _sink, _mech, _n = replay(ke, Decimal("-1e-400"))
                _assert_tech(self, res, "s101_14c:raw_number_underflow")
                res, _sink, _mech, n_npz = replay(ke, ("-1e-400",))         # a plain tuple: its required-field code
                _assert_tech(self, res, "s101_14c:required_field:ke_am_over_wext_target")
                self.assertFalse(any("raw_" in t for t in res["tech_reasons"]), res["tech_reasons"])
                self.assertEqual((res["check_scope"], n_npz), ("FULL", 4))
                for val in refused_ke:
                    where = type(val).__name__
                    res, sink, mech_h1, n_npz = replay(ke, val)
                    _assert_tech(self, res, "s101_14c:raw_number_type")
                    self.assertEqual((res["check_scope"], res["next_step"], mech_h1, n_npz),
                                     ("PARTIAL_NPZ_NOT_CHECKED", "stop_report_to_first_author", False, 2), where)
                    _no_number_from(self, sink, "s101", where)
                    _scan_public(self, w1h, res, where=f"api:{where}")
        # the exact transport tie (s101 5.10 : 4.59 = 10 %, SCIENTIFIC_HOLD) with one 14c row value of another type
        b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def ev(path, val, sink=None, **over):
            r101, h1, r202, h2 = _four_receipts(w1h, run_id=TEST_RUN_ID, **over)
            cur = h1
            for k in path[:-1]:
                cur = cur[k]
            cur[path[-1]] = val
            return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                   run_id=TEST_RUN_ID, detail_sink=sink)

        row = ("tau2_geom16", "offsets", 1, "tau2_bulk_fv")
        hold = ([], "GO", "SCIENTIFIC_HOLD")
        for val in (4.59, np.float64(4.59), Decimal("4.5900"), Decimal("459e-2")):
            res = ev(row, val, t_h1=4.59)
            self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]), hold,
                             repr(val))
        tie_refused = [_Printed("4.5900000000000001"), _Printed("4.59"), _Reading("4.5900000000000001"), _ClassTuple(),
                       _NumberList(), _NumberDict()]
        for val in tie_refused:
            where = ("tie", type(val).__name__)
            sink: dict = {}
            res = ev(row, val, sink, t_h1=4.59)
            _assert_tech(self, res, "s101_14c:raw_number_type")
            _no_number_from(self, sink, "s101", where)
            _scan_public(self, w1h, res, where=f"api:{where}")
        # the refused types of the last round stay refused at both places (regression)
        last_round = [np.array(Decimal("-1e-400")), np.float32(0.0), _TextKe(0.000249)]
        if np.finfo(np.longdouble).nmant > 52:
            last_round.append(np.longdouble("-1e-400"))
        for path, over in ((ke, {}), (row, {"t_h1": 4.59})):
            for val in last_round:
                _assert_tech(self, ev(path, val, **over), "s101_14c:raw_number_type")
        # the 12c binding reads the recompute by the same types (a C1R value given as a tuple subclass)
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]

        def bind(val):
            y = copy.deepcopy(sealed)
            y["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
            y["w1h_test_only"] = False
            y["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=val, abs_phi_raw=0.0)
            return w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)

        self.assertEqual(bind(Decimal("0"))["status"], "OK")
        for val in (_Reading("1E-400"), _ClassTuple(), _NumberList()):
            r = bind(val)
            self.assertEqual(r["status"], "TECH_ERROR", (type(val).__name__, r["reasons"]))
            self.assertTrue(any(x.startswith("recomputed:raw_number_type") for x in r["reasons"]), r["reasons"])

    def test_67_a_refused_value_is_read_no_further(self):
        """Codex H6-P201 (P2, ledger W1HJC-P201) / agy W1HV06-P3-01 (P3, ledger W1HJA-P301): v0.6 named the type of a
        value and then read it again - the stored-digit checks made a float of it (a float subclass counting float()
        saw 3 calls on KE and 2 on a row although the pair was refused; an object array holding 10**400 raised
        OverflowError there), the completion class compared a status given as an array (ValueError) and the seed
        cross-check compared packing hashes given as arrays (ValueError): the API returned no record.  v0.7: a refused
        value is read no further (no float(), str(), comparison or hash on it); the completion class and the seed
        cross-checks read only values of the named types - an arm whose status (or another field the completion class
        reads) is refused is TECH_ERROR there without the classifier - and a classifier that fails anyway is
        TECH_ERROR too.  Where the fields it reads are of the named types the completion class is still read (A-9).
        Same class, refused without being read: a value that tells isinstance() it is text, a dict subclass whose
        lookups fail, a key that is not text, a record that holds itself.  (Added with the tool fix: a text
        subclass whose own comparison fails inside the frozen checks makes its pair TECH_ERROR; a record is
        returned.  Changed with v0.8: the API entry reads the plain copy of such a text - the plain record's verdicts,
        test_70.)"""
        w1h = _import_w1h()
        b = {G1: {"status": "OK", "run_id": TEST_RUN_ID}, G3: {"status": "OK", "run_id": TEST_RUN_ID}}

        def ev(arm, path, val, sink=None, **over):
            recs = dict(zip(("r101", "h1", "r202", "h2"), _four_receipts(w1h, run_id=TEST_RUN_ID, **over)))
            if not path:                                  # the whole record (mutation-test addition)
                recs[arm] = val(recs[arm])
            else:
                cur = recs[arm]
                for k in path[:-1]:
                    cur = cur[k]
                cur[path[-1]] = val(cur[path[-1]]) if isinstance(val, types.FunctionType) else val
            with mock.patch.object(w1g, "classify_w1g_arm_completion", wraps=w1g.classify_w1g_arm_completion) as comp:
                res = w1h.evaluate_w1h_refine_12c_14c(recs["r101"], recs["h1"], recs["r202"], recs["h2"],
                                                       reuse_binding=b, reuse_inputs={G1: [], G3: []},
                                                       run_id=TEST_RUN_ID, detail_sink=sink)
            classified = {k for k, rec in recs.items() if any(len(c.args) > 1 and c.args[1] is rec
                                                               for c in comp.call_args_list)}
            return res, classified

        ke = ("ke_am_over_wext_target",)
        row = ("tau2_geom16", "offsets", 1, "tau2_bulk_fv")
        for path, start, over in ((ke, 0.0, {}), (row, 4.59, {"t_h1": 4.59})):
            val = _Touched(start)
            _Touched.calls = []
            sink: dict = {}
            res, _classified = ev("h1", path, val, sink, **over)
            _assert_tech(self, res, "s101_14c:raw_number_type")
            self.assertEqual(_Touched.calls, [], path)
            _no_number_from(self, sink, "s101", path)
        sink = {}
        res, _classified = ev("h1", row, np.array(10 ** 400, dtype=object), sink, t_h1=4.59)
        _assert_tech(self, res, "s101_14c:raw_number_type")
        _no_number_from(self, sink, "s101", "object array")
        for arm, path, val, needle in (("h1", ("status",), np.array(["PASS", "PASS"]), "s101_14c:raw_number_type"),
                                       ("h1", ("status",), np.array([1, 2]), "s101_14c:raw_number_type"),
                                       ("h1", ("status",), _ClassText(), "s101_14c:raw_number_type"),
                                       ("r101", ("pack_sha256",), np.array(["a", "b"]), "s101_12c:raw_number_type"),
                                       ("r202", ("pack_sha256",), np.array(["a", "b"]), "s202_12c:raw_number_type"),
                                       ("h2", ("state_npz_sha256",), np.array(["a", "b"]), "s202_14c:raw_number_type")):
            where = (arm, path, type(val).__name__)
            res, classified = ev(arm, path, val)
            _assert_tech(self, res, needle)
            _scan_public(self, w1h, res, where=f"api:{where}")
            if path == ("status",):
                self.assertEqual(res["completion_class"][arm], w1g.COMPLETION_TECH, where)
                self.assertNotIn(arm, classified, where)
            else:
                self.assertEqual(res["completion_class"][arm], w1g.COMPLETION_PASS, where)
            # mutation-test addition (v0.7 mutation run): a refused packing hash is not compared across the seeds
            self.assertNotIn("seeds_pack_sha256_not_distinct", res["tech_reasons"], where)
        # the completion class is still read where the fields it reads are of the named types (A-9): a refused value
        # elsewhere in the record, and a value refused by its digits
        for val in (np.array(0.000249), Decimal("-1e-400")):
            res, classified = ev("h1", ke, val)
            _assert_tech(self, res)
            self.assertIn("h1", classified, type(val).__name__)
            self.assertEqual(res["completion_class"]["h1"], w1g.COMPLETION_PASS, type(val).__name__)
        # same class: refused without being read, and a record is returned
        for arm, path, val in (("h1", ("tau2_geom16",), lambda old: _GetRaises(old)),
                               ("h1", ("CANARY_extra",), {_BadKey(): 1}), ("h1", (_BadKey(),), 1)):
            where = (arm, type(path[-1]).__name__, type(val).__name__)
            res, classified = ev(arm, path, val)
            _assert_tech(self, res, "s101_14c:raw_number_type")
            _scan_public(self, w1h, res, where=f"api:{where}")
            self.assertEqual(res["completion_class"][arm],
                             w1g.COMPLETION_TECH if isinstance(path[-1], _BadKey) else w1g.COMPLETION_PASS, where)
        # mutation-test additions (v0.7 mutation run): a dict subclass whose lookups fail as the report-only unload
        # record, as one transport row and as the whole record - refused without a lookup, a record is returned
        for arm, path, comp_word in (("h1", ("voxel_unload",), w1g.COMPLETION_PASS),
                                     ("h1", ("tau2_geom16", "offsets", 1), w1g.COMPLETION_PASS),
                                     ("h1", (), w1g.COMPLETION_TECH)):
            res, _classified = ev(arm, path, lambda old: _GetRaises(old))
            _assert_tech(self, res, "s101_14c:raw_number_type")
            self.assertEqual(res["completion_class"][arm], comp_word, path)
        # ... and a state fingerprint given as a text subclass whose own hash fails: compared as its text (the plain
        # record's verdicts), no hash of it is taken
        plain_res, _classified = ev("h2", ("state_npz_sha256",), lambda old: old)
        res, _classified = ev("h2", ("state_npz_sha256",), lambda old: _HashFailsText(old))
        self.assertEqual((res["tech_reasons"], res["mechanical_verdict"], res["transport_verdict"]),
                         (plain_res["tech_reasons"], plain_res["mechanical_verdict"], plain_res["transport_verdict"]))
        h1_sha = _four_receipts(w1h, run_id=TEST_RUN_ID)[1]["state_npz_sha256"]
        res, _classified = ev("r202", ("state_npz_sha256",), lambda old: _HashFailsText(h1_sha))
        self.assertIn("state_npz_sha256_not_distinct", res["tech_reasons"])
        # same-class addition with the tool fix (v0.7): a text subclass is text (A-9); v0.7 made the pair TECH_ERROR
        # (unhandled_eval_exception) where its own comparison failed inside the frozen checks.  Changed with v0.8
        # (test_70): the API entry reads its plain copy - the plain record's verdicts, its own comparison is not called
        for arm, key in (("h1", "status"), ("r202", "pack_sha256")):
            plain_res, _classified = ev(arm, (key,), lambda old: old)
            res, _classified = ev(arm, (key,), lambda old: _EqFailsText(old))
            self.assertEqual(res, plain_res, (arm, key))
        self.assertEqual(res["completion_class"]["h1"], w1g.COMPLETION_PASS)
        import signal  # noqa: PLC0415
        if hasattr(signal, "setitimer"):
            loop: list = []
            loop.append(loop)
            done, out = _within_seconds(20.0, lambda: ev("h1", ("CANARY_extra",), loop))
            self.assertTrue(done, "a record that holds itself: the walk did not end")
            _assert_tech(self, out[0], "s101_14c:raw_number_type")


class TestV07Streams(unittest.TestCase):
    def test_68_usage_error_with_a_broken_stderr_pipe(self):
        """Codex H6-P202 (P2, ledger W1HJC-P202) / agy W1HV06-P2-01 (P2, ledger W1HJA-P201; reopens W1HIC-P202,
        W1HHC-P201): a usage error whose stderr pipe has lost its reader (stdout fine) printed the fixed-code record on
        stdout (step CLI, rc 2) but the process ended with exit status 120 when stderr was buffered - the failed usage
        text stayed in stderr's buffer, the record went to stdout and only the streams that failed while the record was
        written were silenced, so the interpreter's exit-time flush of stderr failed again.  (Codex saw status 2
        unbuffered, agy 120 for both.)  v0.7: the stream whose write failed first is remembered with the failure and
        silenced as well; exit status 2 buffered or not, for the main parser and the sub-command parsers."""
        import subprocess  # noqa: PLC0415
        _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
        want = ("CLI", "OUTPUT_WRITE_FAILED", ["output_write_failed:BrokenPipeError"], 2)
        usage_errors = (["--bad"], ["--no-such-option"], ["EVAL_W1H", "--bad"], ["EVAL_W1H", "--no-such-option"],
                        ["VERIFY_REUSE"], ["RUN_TAU2_16"])
        with tempfile.TemporaryDirectory() as td:
            for argv2 in usage_errors:
                for label, extra in (("buffered", {}), ("unbuffered", {"PYTHONUNBUFFERED": "1"})):
                    rd, wr = os.pipe()
                    os.close(rd)
                    try:
                        r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=td, stdout=subprocess.PIPE,
                                           stderr=wr, env={**env, **extra}, check=False)
                    finally:
                        os.close(wr)
                    where = (argv2, label)
                    self.assertEqual(r.returncode, 2, where)
                    obj = json.loads(r.stdout.decode("utf-8"))
                    self.assertEqual((obj["step"], obj["status"], obj["reason_codes"], obj["rc"]), want, where)
            # both streams on two pipes whose readers have gone: nothing can be reported, the status stays 2
            for argv2 in (["--bad"], ["VERIFY_REUSE"]):
                ends = [os.pipe(), os.pipe()]
                for rd, _wr in ends:
                    os.close(rd)
                try:
                    r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=td, stdout=ends[0][1],
                                       stderr=ends[1][1], env=env, check=False)
                finally:
                    for _rd, wr in ends:
                        os.close(wr)
                self.assertEqual(r.returncode, 2, argv2)
            # mutation-test addition (v0.7 mutation run): the stream that failed is not written again - a console whose
            # write fails once (then works) gets nothing more, the record goes to stderr; likewise when the console
            # line is written but main()'s last flush fails once
            w1h = _import_w1h()
            for fail_on, out_has_check in (("write", False), ("flush2", True)):
                out, err = _FlakyConsole(fail_on), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    rc = w1h.main(["--check-w1h"])
                obj = json.loads(err.getvalue())
                self.assertEqual((rc, obj["step"], obj["reason_codes"]),
                                 (2, "CHECK_W1H", ["output_write_failed:BlockingIOError"]), fail_on)
                self.assertNotIn("OUTPUT_WRITE_FAILED", out.getvalue(), fail_on)
                self.assertEqual("CHECK_W1H_OK" in out.getvalue(), out_has_check, fail_on)
            # controls: the same usage errors on working pipes - argparse's own text on stderr, status 2, stdout empty
            for argv2 in (["--bad"], ["EVAL_W1H", "--bad"], ["VERIFY_REUSE"]):
                r = subprocess.run([sys.executable, "-B", str(tool), *argv2], cwd=td, capture_output=True, text=True,
                                   env=env, check=False)
                self.assertEqual((r.returncode, r.stdout), (2, ""), argv2)
                self.assertIn("usage:", r.stderr)
                self.assertIn("error:", r.stderr)
                self.assertNotIn("Traceback", r.stderr)

    def test_69_closed_standard_streams(self):
        """agy W1HV06-P2-02 (P2, ledger W1HJA-P202): a standard stream closed before the start (sys.stdout / sys.stderr
        = None).  With 1>&- '--help', '-h', 'EVAL_W1H -h' wrote the help text to stderr and ended with status 0 (no
        command: status 1) - v0.6's parser took stderr when its stream was missing; with 2>&- a usage error wrote
        argparse's usage line to stdout (print_usage reads a missing file as stdout) in front of the fixed-code record,
        so stdout was no JSON.  v0.7: a help, usage or error text goes to its own stream only; when that stream is
        closed nothing of it is written anywhere and the result is the fixed-code record (step CLI, rc 2) on the other
        stream, alone (stdout stays one JSON record); with both closed the status is 2.  A usage error with stdout
        closed is argparse's own (usage on stderr, status 2); help with stderr closed exits 0."""
        _import_w1h()
        tool = SCRIPTS / "suyoung_3d_wave1h.py"
        env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
        want = ("CLI", "OUTPUT_WRITE_FAILED", ["output_write_failed:AttributeError"], 2)
        with tempfile.TemporaryDirectory() as td:
            for argv2 in (["--help"], ["-h"], ["EVAL_W1H", "-h"], ["RUN_TAU2_16", "--help"], []):
                r = _closed_stream_run(tool, argv2, "1", td, env)
                err = r.stderr.decode("utf-8")
                where = ("1>&-", argv2)
                self.assertEqual(r.returncode, 2, (where, err))
                self.assertNotIn("usage:", err, where)
                obj = json.loads(err)
                self.assertEqual((obj["step"], obj["status"], obj["reason_codes"], obj["rc"]), want, where)
            for argv2 in (["--bad"], ["EVAL_W1H", "--no-such-option"], ["VERIFY_REUSE"], ["RUN_TAU2_16"]):
                r = _closed_stream_run(tool, argv2, "2", td, env)
                out = r.stdout.decode("utf-8")
                where = ("2>&-", argv2)
                self.assertEqual(r.returncode, 2, (where, out))
                self.assertNotIn("usage:", out, where)
                obj = json.loads(out)
                self.assertEqual((obj["step"], obj["status"], obj["reason_codes"], obj["rc"]), want, where)
            for argv2 in (["--help"], ["--bad"], [], ["--check-w1h"]):
                r = _closed_stream_run(tool, argv2, "12", td, env)
                self.assertEqual(r.returncode, 2, ("1>&- 2>&-", argv2))
            # controls
            r = _closed_stream_run(tool, ["--bad"], "1", td, env)
            err = r.stderr.decode("utf-8")
            self.assertEqual(r.returncode, 2, err)
            self.assertIn("usage:", err)
            self.assertIn("error:", err)
            r = _closed_stream_run(tool, ["--help"], "2", td, env)
            self.assertEqual(r.returncode, 0)
            self.assertIn("usage:", r.stdout.decode("utf-8"))
            r = _closed_stream_run(tool, ["--check-w1h"], "1", td, env)
            obj = json.loads(r.stderr.decode("utf-8"))
            self.assertEqual((r.returncode, obj["step"], obj["reason_codes"]),
                             (2, "CHECK_W1H", ["output_write_failed:AttributeError"]))


class _TextCount(str):
    """Codex H7-P101 (W1H-V07-RECHECK-1216 fields.py TextCount): a str subclass whose own __class__ tells isinstance()
    it is an int - int() of it parses its text."""
    __class__ = int  # type: ignore[assignment]


class _ReadCount(_TextCount):
    """The same with an int() of its own (Codex fields.py ReadCount: the integer part of its text); calls counted."""
    calls: list = []

    def __int__(self) -> int:
        _ReadCount.calls.append("int")
        return int(Decimal(str.__str__(self)))


class _TextMap(str):
    """A str subclass whose own __class__ tells isinstance() it is a dict (Codex fields.py / nested.py TextMap)."""
    __class__ = dict  # type: ignore[assignment]


class _Record(_TextMap):
    """... that hands on the lookups and the walk of a real dict (Codex fields.py Record): read through isinstance(),
    get, [], in, items, keys, values, len and iter it is that dict (made by _record_text)."""
    body: dict

    def get(self, key, *default):
        return self.body.get(key, *default)

    def __getitem__(self, key):
        return self.body[key]

    def __contains__(self, key):
        return key in self.body

    def items(self):
        return self.body.items()

    def keys(self):
        return self.body.keys()

    def values(self):
        return self.body.values()

    def __iter__(self):
        return iter(self.body)

    def __len__(self) -> int:
        return len(self.body)


def _record_text(body: dict, text: str = "carrier") -> _Record:
    rec = _Record(text)
    rec.body = body
    return rec


class _RootLookup:
    """No record at all; its own __class__ is a property that says dict and counts each lookup (Codex fields.py Root)."""
    lookups: list = []

    @property
    def __class__(self):  # type: ignore[override]
        _RootLookup.lookups.append("class")
        return dict


class _NoCallText(str):
    """A str subclass whose own methods all fail and are counted (set below), and whose __class__ lookups are counted:
    a plain text copy of it is made without calling any of them."""
    seen: list = []
    __class__ = property(lambda self: _NoCallText.class_lookup())  # type: ignore[assignment]

    @staticmethod
    def class_lookup():
        _NoCallText.seen.append("__class__")
        return dict


def _no_call_method(name: str):
    def method(self, *args, **kw):
        _NoCallText.seen.append(name)
        raise RuntimeError(name)

    method.__name__ = name
    return method


for _name in ("__str__", "__repr__", "__format__", "__eq__", "__ne__", "__lt__", "__le__", "__gt__", "__ge__",
              "__hash__", "__len__", "__iter__", "__getitem__", "__contains__", "__add__", "__mul__", "__mod__",
              "__int__", "__float__", "__index__", "__bool__", "__copy__", "__deepcopy__", "__reduce__",
              "__reduce_ex__", "__getnewargs__", "__sizeof__", "encode", "strip", "split", "join", "replace", "format",
              "get", "items", "keys", "values"):
    setattr(_NoCallText, _name, _no_call_method(_name))


def _w1h_recompute(w1h, sealed: dict, rel=Decimal("0")) -> dict:
    """A stamped G1 recompute of the sealed Stage 1 t16 (test_66 bind()): C1R EXACT_FULL_F64 with rel_tau2_raw = rel."""
    pin = w1h.WAVE1H_REUSE_12C[G1]
    y = copy.deepcopy(sealed)
    y["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
    y["w1h_test_only"] = False
    y["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=rel, abs_phi_raw=0.0)
    return y


def _set_at(path: tuple, val):
    """A change for the evaluator's argument list: put val (or val(old) when val is a function) at path."""
    def change(a):
        cur = a
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = val(cur[path[-1]]) if type(val) is types.FunctionType else val
    return change


class _HashCount(str):
    """A text-subclass dict key that counts its own hashing."""
    calls = 0

    def __hash__(self):
        type(self).calls += 1
        return str.__hash__(self)


def _acyclic(x) -> bool:
    """Does no dict / list / tuple of exactly those types meet itself again below itself (iterative)?"""
    stack, open_ids = [(x, False)], set()
    while stack:
        y, leaving = stack.pop()
        if leaving:
            open_ids.discard(id(y))
            continue
        t = type(y)
        if t is dict or t is list or t is tuple:
            if id(y) in open_ids:
                return False
            open_ids.add(id(y))
            stack.append((y, True))
            stack.extend((v, False) for v in (y.values() if t is dict else y))
    return True


class TestV08ApiEntryCopy(unittest.TestCase):
    @contextlib.contextmanager
    def _cli_call(self, w1h):
        """The evaluator's arguments exactly as main() passes them for the official fixture (four state files, run id,
        manifest), with the pins and the RAM probe patched as for that call."""
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            argv, patched, _paths = _cli_full_setup(w1h, tdp)
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                    mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM):
                with mock.patch.object(w1h, "evaluate_w1h_refine_12c_14c",
                                       wraps=w1h.evaluate_w1h_refine_12c_14c) as call:
                    rc, _out = _run_main(w1h, argv)
                self.assertEqual(rc, 0)
                args, kw = call.call_args
                self.assertEqual(kw["input_errors"], {})
                yield args, kw

    def test_70_api_records_are_read_through_one_plain_copy(self):
        """Codex H7-P101 (P1, ledger W1HKC-P101; the direct Python API only - the CLI refuses all of these, rc 2): the
        v0.7 type walk read a str subclass as text by type(), but the checks and readers after it asked isinstance(),
        which a str subclass answers through its own __class__ (dict, int).  A record given as such a text that hands
        on the lookups of a real dict (Codex fields.py Record) carried KE Decimal('-1e-400') to GO / GO with all four
        state files checked (H1, and the same for R101); the same text in place of the 14c t16 gave GO / GO; a 12c
        recompute whose c1r_roll was such a text (EXACT_FULL_F64, rel_tau2_raw 1e-400; Codex nested.py) was bound OK,
        and so was a recompute or a sealed t16 given whole as such a text, or a provenance size given as a text whose
        __class__ says int; an integer field given '0', or a text whose int() gives 0 ('0.9', '-1e-400'), passed the
        count check (int() called 4 times), and voxel_load.downsample_used '1.9' passed as 1 (2 times).  v0.8: the two
        API entries (the evaluator, the 12c binding) make one copy of each record by type() alone - exact dict / list
        / tuple looked into, a str subclass made a plain str - and every later check and reader uses that copy: a str
        subclass gives exactly the verdicts of its plain text (what the CLI gives for the same JSON) and its own
        methods are not called; the CLI's own records come back as the same objects."""
        w1h = _import_w1h()
        with self._cli_call(w1h) as (args, kw):

            def replay(change):
                """The CLI's evaluator arguments with one change: the published and the detail record, whether the H1
                mechanical check got the very record object given, and how many state files were read."""
                a = list(copy.deepcopy(args))
                change(a)
                sink: dict = {}
                with mock.patch.object(w1g, "_check_arm_mechanical", wraps=w1g._check_arm_mechanical) as mech, \
                        mock.patch.object(w1h, "read_npz_identity_w1h", wraps=w1h.read_npz_identity_w1h) as npz:
                    res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
                mech_h1 = any(c.args and c.args[0] is a[1] for c in mech.call_args_list)
                return res, sink, mech_h1, npz.call_count

            res, _sink, mech_h1, n_npz = replay(lambda a: None)          # control: the CLI's own records
            self.assertEqual((res["both_go"], res["check_scope"], res["run_stamp_scope"], mech_h1, n_npz),
                             (True, "FULL", "THIS_RUN", True, 4), res["tech_reasons"])
            ok = res

            def tiny(old):
                old["ke_am_over_wext_target"] = Decimal("-1e-400")
                return _record_text(old)

            for i in (1, 0):                                              # H1, then R101 (Codex record-tiny)
                res, sink, mech_h1, n_npz = replay(_set_at((i,), tiny))
                _assert_tech(self, res, "s101:invalid_receipt_type")
                self.assertEqual((res["check_scope"], res["numbers_withheld"], mech_h1, n_npz),
                                 ("PARTIAL_NPZ_NOT_CHECKED", True, False, 2), i)
                _no_number_from(self, sink, "s101", ("record-tiny", i))
                _scan_public(self, w1h, res, where=f"api:record-tiny:{i}")
                plain, _s, _m, _n = replay(_set_at((i,), "carrier"))
                self.assertEqual(res, plain, i)
            # the same text in place of the 14c t16 (a nested record): the verdicts of the text 'carrier' there
            res, _sink, _m, _n = replay(_set_at((1, "tau2_geom16"), lambda old: _record_text(old)))
            _assert_tech(self, res)
            plain, _s, _m, _n = replay(_set_at((1, "tau2_geom16"), "carrier"))
            self.assertEqual(res, plain)
            for i in (0, 2, 3):        # mutation-test addition: R101, R202 and H2 each read through their own copy
                res, _sink, _m, _n = replay(_set_at((i, "tau2_geom16"), lambda old: _record_text(old)))
                _assert_tech(self, res)
                self.assertEqual(res, replay(_set_at((i, "tau2_geom16"), "carrier"))[0], i)
            # integer fields given a text whose own __class__ says int: the plain text's verdicts, int() never called
            for path, val, needle in ((("nonfinite_count",), _TextCount("0"), "s101_14c:invalid_type"),
                                      (("nonfinite_count",), _ReadCount("0.9"), "s101_14c:invalid_type"),
                                      (("nonfinite_count",), _ReadCount("-1e-400"), "s101_14c:invalid_type"),
                                      (("voxel_load", "downsample_used"), _ReadCount("1.9"),
                                       "s101_14c:voxel_downsample_not_1")):
                where = (path, str.__str__(val))
                _ReadCount.calls = []
                res, _sink, _m, _n = replay(_set_at((1,) + path, val))
                _assert_tech(self, res, needle)
                self.assertEqual(_ReadCount.calls, [], where)
                plain, _s, _m, _n = replay(_set_at((1,) + path, str.__str__(val)))
                self.assertEqual(res, plain, where)
            for val, needle in ((1, "s101_14c:arm_inconsistent_record"), ("0", "s101_14c:invalid_type")):
                _assert_tech(self, replay(_set_at((1, "nonfinite_count"), val))[0], needle)     # controls (v0.7 too)
            # text subclasses of honest records (NumPy str_): the plain record's verdicts, nothing published from them
            res, _sink, _m, _n = replay(_set_at((1, "status"), lambda old: np.str_(old)))
            self.assertEqual(res, ok)
            res, _sink, _m, _n = replay(_set_at((1, "CANARY_extra"), np.str_("CANARY")))
            self.assertEqual(res, replay(_set_at((1, "CANARY_extra"), "CANARY"))[0])
            self.assertTrue(res["both_go"], res["tech_reasons"])
            self.assertNotIn("CANARY", json.dumps(res, default=str))      # a GO record keeps its numbers, not the text
        # the 12c binding (Codex nested.py and the same class at its top level and at an integer field)
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))

        def bind(s, y):
            return w1h.check_reuse_binding_w1h(s, y, arm_name=G1)

        self.assertEqual(bind(sealed, _w1h_recompute(w1h, sealed))["status"], "OK")              # control (v0.7 too)
        r = bind(sealed, _w1h_recompute(w1h, sealed, Decimal("1e-400")))
        self.assertEqual(r["reasons"], ["recomputed:raw_number_underflow:c1r_roll.rel_tau2_raw"])  # a plain dict
        y = _w1h_recompute(w1h, sealed, Decimal("1e-400"))
        wrapper = _TextMap("carrier")
        wrapper.get, wrapper.items = y["c1r_roll"].get, y["c1r_roll"].items
        y["c1r_roll"] = wrapper
        y_plain = _w1h_recompute(w1h, sealed, Decimal("1e-400"))
        y_plain["c1r_roll"] = "carrier"
        r, r_plain = bind(sealed, y), bind(sealed, y_plain)
        self.assertEqual(r["status"], "TECH_ERROR", r["reasons"])
        self.assertEqual(r, r_plain)
        # mutation-test addition: the same on the sealed side (the sealed t16's own C1R record given as such a text)
        s = copy.deepcopy(sealed)
        s["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=Decimal("1e-400"), abs_phi_raw=0.0)
        self.assertEqual(bind(s, _w1h_recompute(w1h, sealed))["reasons"],
                         ["sealed:raw_number_underflow:c1r_roll.rel_tau2_raw"])            # a plain dict
        wrapper = _TextMap("carrier")
        wrapper.get, wrapper.items = s["c1r_roll"].get, s["c1r_roll"].items
        s["c1r_roll"] = wrapper
        s_plain = copy.deepcopy(sealed)
        s_plain["c1r_roll"] = "carrier"
        r, r_plain = bind(s, _w1h_recompute(w1h, sealed)), bind(s_plain, _w1h_recompute(w1h, sealed))
        self.assertEqual(r["status"], "TECH_ERROR", r["reasons"])
        self.assertEqual(r, r_plain)
        for s, y, s_plain, y_plain, reason in (
                (sealed, _record_text(_w1h_recompute(w1h, sealed, Decimal("1e-400"))), sealed, "carrier",
                 "recomputed_t16_missing_or_invalid"),
                (_record_text(copy.deepcopy(sealed)), _w1h_recompute(w1h, sealed), "carrier",
                 _w1h_recompute(w1h, sealed), "sealed_t16_invalid")):
            r = bind(s, y)
            self.assertEqual((r["status"], r["reasons"]), ("TECH_ERROR", [reason]))
            self.assertEqual(r, bind(s_plain, y_plain))
        pin_bytes = str(w1h.WAVE1H_REUSE_12C[G1]["npz_bytes"])
        y, y_plain = _w1h_recompute(w1h, sealed), _w1h_recompute(w1h, sealed)
        y["w1h_provenance"]["input_npz"]["bytes_after"] = _TextCount(pin_bytes)
        y_plain["w1h_provenance"]["input_npz"]["bytes_after"] = pin_bytes
        r = bind(sealed, y)
        self.assertEqual(r["status"], "TECH_ERROR", r["reasons"])
        self.assertEqual(r, bind(sealed, y_plain))

    def test_71_unload_status_and_top_level_type_run_no_record_code(self):
        """Codex H7-P201 (P2, ledger W1HKC-P201): voxel_unload given as a text whose own __class__ says dict made the
        frozen report-only unload classifier (w1g.classify_unload_fv_status: isinstance(), then get) raise
        AttributeError outside every net - no record was returned (Codex fields.py unload-map); and a top-level record
        that is no dict was asked isinstance() first, which looked its own __class__ up once (Codex bad-root: a
        property that counts the lookups).  v0.8: the top level is read by type() first (no __class__ lookup:
        invalid_receipt_type in the evaluator, sealed_t16_invalid / recomputed_t16_missing_or_invalid in the 12c
        binding); the unload classifier is given a plain dict or None only (a text there reads
        UNLOAD_FV_MISSING_REPORT_ONLY - what the CLI gives for the JSON text), and a frozen check that raises there
        anyway makes that arm's pair TECH_ERROR (unhandled_eval_exception, as the CLI): a record is returned.  The pair
        net itself (v0.7) is kept: a check that raises inside a pair gives the same code."""
        w1h = _import_w1h()
        unknown = w1g.classify_unload_fv_status({})
        with self._cli_call(w1h) as (args, kw):

            def replay(change):
                a = list(copy.deepcopy(args))
                change(a)
                sink: dict = {}
                return w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink)), sink

            res, _sink = replay(_set_at((1, "voxel_unload"), _TextMap("u")))        # Codex unload-map
            plain, _s = replay(_set_at((1, "voxel_unload"), "u"))                   # the CLI's JSON text "u"
            self.assertEqual(res, plain)
            self.assertEqual((res["both_go"], res["unload_fv_status"]["h1"]),
                             (True, "UNLOAD_FV_MISSING_REPORT_ONLY"), res["tech_reasons"])
            # a frozen unload check that raises anyway: that arm's pair is TECH_ERROR, a record is returned
            a = list(copy.deepcopy(args))
            target = a[1]["voxel_unload"]
            real = w1g.classify_unload_fv_status

            def fails_on_h1(v):
                if v is target:
                    raise RuntimeError("frozen check")
                return real(v)

            sink: dict = {}
            with mock.patch.object(w1g, "classify_unload_fv_status", side_effect=fails_on_h1):
                res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
            _assert_tech(self, res, "s101:unhandled_eval_exception:RuntimeError")
            self.assertEqual((res["seeds"]["s202"]["tech_reasons"], res["check_scope"]),
                             ([], "PARTIAL_NPZ_NOT_CHECKED"))
            self.assertEqual(sink["unload_fv_status"]["h1"], unknown)
            _no_number_from(self, sink, "s101", "unload check raised")
            _scan_public(self, w1h, res, where="api:unload-raised")
            # the v0.7 pair net is kept: a check that raises inside the H1 pair gives the same code
            real_v = w1h.validate_w1h_new_arm_receipt

            def fails_for_h1(rec, *, expected_arm_name, **kw2):
                if expected_arm_name == H1:
                    raise RuntimeError("frozen check")
                return real_v(rec, expected_arm_name=expected_arm_name, **kw2)

            with mock.patch.object(w1h, "validate_w1h_new_arm_receipt", side_effect=fails_for_h1):
                res, sink = replay(lambda a: None)
            _assert_tech(self, res, "s101:unhandled_eval_exception:RuntimeError")
            self.assertEqual(res["seeds"]["s202"]["tech_reasons"], [])
            # mutation-test addition: the pair and then its unload check both raise - the pair keeps its own failure
            a = list(copy.deepcopy(args))
            target = a[1]["voxel_unload"]

            def unload_fails(v):
                if v is target:
                    raise ValueError("frozen unload check")
                return real(v)

            sink = {}
            with mock.patch.object(w1h, "validate_w1h_new_arm_receipt", side_effect=fails_for_h1), \
                    mock.patch.object(w1g, "classify_unload_fv_status", side_effect=unload_fails):
                res = w1h.evaluate_w1h_refine_12c_14c(*a, **dict(kw, detail_sink=sink))
            self.assertEqual(res["seeds"]["s101"]["tech_reasons"], ["s101:unhandled_eval_exception:RuntimeError"])
            self.assertEqual((res["seeds"]["s202"]["tech_reasons"], sink["unload_fv_status"]["h1"]), ([], unknown))
            # Codex bad-root: a top-level record that is no dict, its own __class__ never looked up
            for i, arm in ((1, "h1"), (0, "r101")):
                _RootLookup.lookups = []
                res, sink = replay(_set_at((i,), _RootLookup()))
                self.assertEqual(_RootLookup.lookups, [], arm)
                _assert_tech(self, res, "s101:invalid_receipt_type")
                self.assertEqual((res["completion_class"][arm], sink["unload_fv_status"][arm]),
                                 (w1g.COMPLETION_TECH, "UNLOAD_FV_MISSING_REPORT_ONLY"), arm)
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        for s, y, reason in ((sealed, _RootLookup(), "recomputed_t16_missing_or_invalid"),
                             (_RootLookup(), _w1h_recompute(w1h, sealed), "sealed_t16_invalid")):
            _RootLookup.lookups = []
            r = w1h.check_reuse_binding_w1h(s, y, arm_name=G1)
            self.assertEqual(_RootLookup.lookups, [], reason)
            self.assertEqual((r["status"], r["reasons"]), ("TECH_ERROR", [reason]))
        # the report-only unload classifier gets a plain dict or None only, whatever the arm holds (direct call, no
        # entry copy in front of it)
        given: list = []

        def spy(v):
            given.append(type(v))
            return real(v)

        cases = [({"voxel_unload": _TextMap("u")}, "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 ({"voxel_unload": _record_text({"fv_converged": True, "se_percolating": True})},
                  "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 ({"voxel_unload": _GetRaises({"fv_converged": True})}, unknown),
                 ({"voxel_unload": {_BadKey(): 1}}, unknown),
                 ({"voxel_unload": np.array([1, 2])}, unknown),
                 ({"voxel_unload": [1, 2]}, "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 ({"voxel_unload": "u"}, "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 ({"voxel_unload": {"fv_converged": True, "se_percolating": True}}, "UNLOAD_FV_OK_REPORT_ONLY"),
                 ({"voxel_unload": {"fv_converged": False}}, "UNLOAD_FV_NONCONVERGED_REPORT_ONLY"),
                 ({}, "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 (_TextMap("arm"), "UNLOAD_FV_MISSING_REPORT_ONLY"),
                 (_RootLookup(), "UNLOAD_FV_MISSING_REPORT_ONLY")]
        _RootLookup.lookups = []
        with mock.patch.object(w1g, "classify_unload_fv_status", side_effect=spy):
            for i, (arm, word) in enumerate(cases):
                given.clear()
                self.assertEqual(w1h._unload_fv_status_w1h(arm), word, i)
                self.assertTrue(given and all(t is dict or t is type(None) for t in given), (i, given))
        self.assertEqual(_RootLookup.lookups, [])

    def test_72_the_entry_copy_runs_no_record_code_and_keeps_the_walk(self):
        """v0.8 FIX-1, the entry copy itself (_normalized_record_w1h): read by type() alone; a str subclass becomes its
        plain text without any of its own methods called (str.__str__ copies the text); a container is rebuilt only
        when something below it changed (the rest keeps its identity, the input is not changed); a container shared
        without a loop is copied once; a container met again inside itself becomes a marker the walk refuses at the
        same place, so the walk of the copy lists exactly what the v0.7 walk listed for the original; a dict with a
        key that is not exactly a str and every other value are kept as given (the walk refuses them as before);
        200,000 levels of nesting and a list shared 2**40 times over end at once."""
        w1h = _import_w1h()
        norm = w1h._normalized_record_w1h
        for rec in _four_receipts(w1h, run_id=TEST_RUN_ID):              # honest records: the same objects
            out = norm(rec)
            self.assertIs(out, rec)
            self.assertIs(out["tau2_geom16"], rec["tau2_geom16"])
        _NoCallText.seen = []
        leaf = _NoCallText("CANARY-leaf")
        keep_d, keep_l = {"e": None, "n": 0.5}, [1, Decimal("2"), np.float64(3.0)]
        refused = [_GetRaises({"a": 1}), _NumberList(), np.array([1.0]), _ClassText(), _RootLookup(), Fraction(1, 3)]
        rec = {"a": {"b": [1, ("x", leaf)], "c": np.str_("s")}, "d": keep_d, "l": keep_l, "f": leaf, "r": refused}
        out = norm(rec)
        self.assertEqual(_NoCallText.seen, [])
        self.assertIsNot(out, rec)
        self.assertIs(rec["f"], leaf)                                      # the input is not changed
        self.assertIs(type(rec["a"]["b"][1][1]), _NoCallText)
        for got in (out["f"], out["a"]["b"][1][1], out["a"]["c"]):
            self.assertIs(type(got), str)
        self.assertEqual((str.__str__(out["f"]), out["a"]["c"]), ("CANARY-leaf", "s"))
        self.assertIs(type(out["a"]["b"][1]), tuple)
        self.assertIs(type(out["a"]["b"]), list)
        self.assertEqual(list(out), ["a", "d", "l", "f", "r"])            # key order kept
        self.assertIs(out["d"], keep_d)                                     # unchanged containers keep their identity
        self.assertIs(out["l"], keep_l)
        self.assertIs(out["r"], refused)
        self.assertTrue(all(x is y for x, y in zip(out["r"], refused)))
        shared, clean = [_NoCallText("s")], {"z": 1}
        out = norm({"p": shared, "q": shared, "c1": clean, "c2": clean})
        self.assertIs(out["p"], out["q"])                                   # shared without a loop: copied once
        self.assertIs(type(out["p"][0]), str)
        self.assertIs(out["c1"], clean)
        self.assertIs(out["c2"], clean)
        bad = {_BadKey(): 1, "v": _NoCallText("t")}
        rec = {"x": bad}
        self.assertIs(norm(rec), rec)                                       # a key that is not text: kept as given
        self.assertEqual(w1h.raw_number_errors_w1h(norm(rec), kind="types"), ["raw_number_type:x.<key>"])
        rec = {"x": {_HashCount("k"): _NoCallText("t")}}                   # mutation-test addition: a text-subclass key
        _HashCount.calls = 0
        self.assertIs(norm(rec), rec)                                       # kept as given: its own hash not called
        self.assertEqual(_HashCount.calls, 0)
        self.assertEqual(w1h.raw_number_errors_w1h(norm(rec), kind="types"), ["raw_number_type:x.<key>"])
        self.assertEqual(_NoCallText.seen, [])
        # loops: the walk of the copy = the walk of the original (v0.7 paths), and the copy holds no loop
        loops = []
        a = []
        a.append(a)
        loops.append(a)
        d = {"k": 1}
        d["self"] = d
        loops.append({"top": d, "t": _NoCallText("t")})
        inner: list = []
        tup = (inner,)
        inner.append(tup)
        loops.append({"x": tup})
        p: dict = {"name": _NoCallText("n")}
        q = {"p": p}
        p["q"] = q
        loops.append([q, p])
        sh: list = [_NoCallText("s")]
        r = {"a": sh, "b": sh}
        sh.append(r)
        loops.append(r)
        for i, obj in enumerate(loops):
            out = norm(obj)
            want = w1h.raw_number_errors_w1h(obj, kind="types")
            self.assertTrue(want and all(e.startswith("raw_number_type:") for e in want), (i, want))
            self.assertEqual(w1h.raw_number_errors_w1h(out, kind="types"), want, i)
            self.assertTrue(_acyclic(out), i)
        self.assertEqual(_NoCallText.seen, [])
        import signal  # noqa: PLC0415
        if hasattr(signal, "setitimer"):
            deep = _NoCallText("deep")
            for _ in range(200_000):
                deep = [deep]
            done, out = _within_seconds(30.0, lambda: norm(deep))
            self.assertTrue(done, "200,000 levels: the copy did not end")
            for _ in range(200_000):
                self.assertIs(type(out), list)
                out = out[0]
            self.assertIs(type(out), str)
            dag = [_NoCallText("leaf")]
            for _ in range(40):
                dag = [dag, dag]
            done, out = _within_seconds(5.0, lambda: norm(dag))
            self.assertTrue(done, "a list shared 2**40 times over: the copy did not end")
            self.assertIs(out[0], out[1])
            for _ in range(40):
                out = out[0]
            self.assertIs(type(out[0]), str)
        self.assertEqual(_NoCallText.seen, [])

    def test_73_v08_keeps_the_adopted_plan(self):
        """Mutation-test addition (registration section 8-A A-11): v0.8 changes the API entry only, so the registered
        plan is the A-10 plan - its hash (printed by --check-w1h) is unchanged and its tool_version still reads v0.7,
        while the tool's own version (run stamps, records, console) reads v0.8."""
        w1h = _import_w1h()
        self.assertEqual((w1h.WAVE1H_TOOL_VERSION, w1h.build_wave1h_plan()["tool_version"]), ("v0.8", "v0.7"))
        self.assertEqual(w1h.wave1h_plan_sha256(),
                         "9854bf4d195f7fffcbca86d7cc26a94575773e0fdd1d993e56296aa791e8bd56")


@unittest.skipUnless(os.environ.get("W1H_HEAVY") == "1", "heavy: real 14c init state (~4.5 GB RAM); set W1H_HEAVY=1")
class TestProducerPreTaichiPath14c(unittest.TestCase):
    def test_16_locked_producer_accepts_14c_until_ti_init(self):
        """Stub taichi: run the locked producer for a real 14c arm up to ti.init (floor pin, clock, VRAM estimate)."""
        w1h = _import_w1h()
        import suyoung_3d_stage4_dev as s3d  # noqa: PLC0415

        class _StopAtInit(Exception):
            pass

        seen: dict = {}

        def _init(**kw):
            seen.update(kw)
            raise _StopAtInit()

        stub = types.ModuleType("taichi")
        stub.cuda, stub.cpu, stub.f32, stub.i32 = "cuda", "cpu", "f32", "i32"
        stub.init = _init
        old_ti = sys.modules.get("taichi")
        old_q = s3d.query_gpu_mem_mb
        sys.modules["taichi"] = stub
        try:
            with _Cwd():
                for row0_free, want_cap in ((24135, 18.0), (10576, 9.3)):
                    s3d.query_gpu_mem_mb = lambda f=row0_free: {"total_mb": 24576, "used_mb": 24576 - f, "free_mb": f}
                    argv = w1h.build_arm_cli_args_w1h(H1, out_dir=Path("out_w1h"))
                    seen.clear()
                    with self.assertRaises(_StopAtInit):
                        bm.main(argv)
                    self.assertEqual(seen["arch"], "cuda")
                    self.assertAlmostEqual(seen["device_memory_GB"], want_cap)
                    self.assertEqual(seen["device_memory_GB"] >= w1h.WAVE1H_VRAM_FIELD_FLOOR_GIB[14], row0_free == 24135)
        finally:
            s3d.query_gpu_mem_mb = old_q
            if old_ti is None:
                sys.modules.pop("taichi", None)
            else:
                sys.modules["taichi"] = old_ti

    def test_16b_registered_grid_height_is_the_locked_producer_value(self):
        """agy W1HFX-P3-01 pin: the registered receipt grid[2] (12c 232, 14c 269) is what the locked producer itself
        computes on the exact RUN_3WAY argv of each arm (both seeds), read from its initial state on the way to ti.init."""
        w1h = _import_w1h()
        import suyoung_3d_stage4_dev as s3d  # noqa: PLC0415

        class _StopAtInit(Exception):
            pass

        def _init(**kw):
            raise _StopAtInit()

        stub = types.ModuleType("taichi")
        stub.cuda, stub.cpu, stub.f32, stub.i32 = "cuda", "cpu", "f32", "i32"
        stub.init = _init
        old_ti = sys.modules.get("taichi")
        old_q = s3d.query_gpu_mem_mb
        orig_prep = bm.prepare_shifted_3way_initial_state
        seen_nz: list = []

        def _spy(**kw):
            st = orig_prep(**kw)
            seen_nz.append((int(kw["cells_per_d_se"]), int(kw["seed"]), int(st["nz"])))
            return st

        sys.modules["taichi"] = stub
        s3d.query_gpu_mem_mb = lambda: {"total_mb": 24576, "used_mb": 441, "free_mb": 24135}
        bm.prepare_shifted_3way_initial_state = _spy
        try:
            with _Cwd():
                for argv in (w1h.build_arm_cli_args_w1h(H1, out_dir=Path("out_w1h")),
                             w1h.build_arm_cli_args_w1h(H2, out_dir=Path("out_w1h")),
                             w1g.build_arm_cli_args(G1, out_dir=Path("out_w1g")),
                             w1g.build_arm_cli_args(G3, out_dir=Path("out_w1g"))):
                    with self.assertRaises(_StopAtInit):
                        bm.main(argv)
                    gc.collect()
        finally:
            bm.prepare_shifted_3way_initial_state = orig_prep
            s3d.query_gpu_mem_mb = old_q
            if old_ti is None:
                sys.modules.pop("taichi", None)
            else:
                sys.modules["taichi"] = old_ti
        self.assertEqual(seen_nz, [(14, 101, 269), (14, 202, 269), (12, 101, 232), (12, 202, 232)])
        self.assertEqual(w1h.WAVE1H_REGISTERED_GRID_Z, {12: 232, 14: 269})


if __name__ == "__main__":
    unittest.main(verbosity=2)
