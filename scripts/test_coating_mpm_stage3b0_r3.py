#!/usr/bin/env python3
"""Tests-first suite for the coating 2D MPM Stage 3B-0 r3 tools (registration v0.4, ratified 12-16).

Registration: docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md (section 4 arms / dt / steps /
pre-launch rule, section 6 gates / TECH <-> FAIL / first separation / pre-sanitize records / attempt limit /
exception attribution / hypothetical table, section 11 tools and tests first).  Comparison tables:
docs/reviews/rebuttal_compare_coat3b0r3_20261216.md, ..._v03_20261216.md, ..._v04_20261216.md (tool-stage items
R3VA-P201 / P301 / P302 and R3WC-P201 / R3WA-P301 / P302 are tested here).

DEVELOPMENT_DATA_ONLY: these tests check tools only.  Short MPM runs below are smoke tests (labelled, never arms,
never registered runs, the s404 arms are never stepped).  Synthetic receipts are built from the repository r2
receipt S3B0R2_C36_MU50_DT36H_S202 (already-seen cell) with relabelled identity; their numbers are fixtures.
Correction 12-16 (Codex T111 / R3T-P111 / SELF-246, the sentence above is kept as written): registered-arm main runs
were 0, but the official tests-first-era test_51 did integrate the seven s404 arms for 5 steps each (2 + 1 + 1 + 1,
35 steps per test run, no gate value logged, tiny receipts rejected by --verify-out, never used for a verdict).
From tool v2 no test integrates s404: test_51 runs the nine registered ids on a stand-in core (no MPM), the real
short integration uses the control seeds s202 / s101 only (test_51b), and a module guard (test_63) fails any test
that reaches the real core with seed 404.  The pre-launch probe seed stays s202.

Hygiene note (SELF-232): this file must not contain server addresses, address prefixes, host aliases, account
names, ports or absolute home paths.  Synthetic violations are assembled at run time from neutral pieces.
Heavy grid smoke (18 / 24 / 36 / 48c x 200 steps) runs by default; set S3R3_SKIP_HEAVY=1 to skip it locally.
"""
from __future__ import annotations

import ast
import concurrent.futures
import contextlib
import copy
import functools
import gzip
import hashlib
import importlib
import io
import json
import math
import multiprocessing
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from fractions import Fraction
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402
import coating_mpm_stage3b0_c0_diag as c0d  # noqa: E402

DRIVER_REL = "scripts/coating_mpm_stage3b0_r3.py"
MAKER_REL = "scripts/make_coating_stage3b0_r3_block.py"
TEST_REL = "scripts/test_coating_mpm_stage3b0_r3.py"
KIT_DIR = REPO / "docs" / "reviews" / "coating_stage3b0_r3_run_20261216"
RUNNER = KIT_DIR / "r3_run.sh"
BLOCK = KIT_DIR / "r3_block.txt"
README = KIT_DIR / "README.md"
REG_DOC = REPO / "docs" / "reviews" / "coating_stage3b0_r3_registration_draft_20261216.md"
GEOM_S404 = REPO / "docs" / "reviews" / "coating_stage3b0_c0_diag_20261215" / "geom_s404_20261216.json"
GEOM_S303 = REPO / "docs" / "reviews" / "coating_stage3b0_c0_diag_20261215" / "geom_s303_20261215.json"
R2_RETURN = REPO / "docs" / "data" / "coating_stage3b0_r2_20261214" / "return_406840"
C0_RETURN = REPO / "docs" / "data" / "coating_stage3b0_c0_diag_20261215" / "return_412184"
V23_RETURN = REPO / "docs" / "data" / "coating_stage3b0_20261213"
HEAVY = os.environ.get("S3R3_SKIP_HEAVY", "") != "1"

REGISTRATION = "coating_stage3b0_r3_7disk_baseline_20261216_v1"
STUDY_SCOPE = "STAGE3B0_R3_7DISK_BASELINE_NU_FIXED_C2"
AMENDMENT_ID = "G3B0-R3-LA-C2"

# Registration section 4-1: tag -> (arm id, cells, seed, nu, four-phase steps, C-0 receipt with the same dt bits).
REG_ARMS = {
    "R1": ("S3B0R3_C18_MU50_DT36_S404", 18, 404, Fraction(1, 2), 52660, "C0D_D0_C18_DT36_S202"),
    "R2": ("S3B0R3_C24_MU50_DT24H_S404", 24, 404, Fraction(1, 2), 70213, "C0D_D6_C24_DT24H_S101"),
    "R3": ("S3B0R3_C36_MU50_DT36H_S404", 36, 404, Fraction(1, 2), 105319, "C0D_D7_C36_DT36H_S101"),
    "R4": ("S3B0R3_C18_MU50_DT36H_S404", 18, 404, Fraction(1, 4), 105319, "C0D_D1_C18_DT36H_S202"),
    "R5": ("S3B0R3_C24_MU50_DT24Q_S404", 24, 404, Fraction(1, 4), 140425, "C0D_D2_C24_DT24Q_S202"),
    "R6": ("S3B0R3_C36_MU50_DT36Q_S404", 36, 404, Fraction(1, 4), 210635, "C0D_D3_C36_DT36Q_S202"),
    "R7": ("S3B0R3_C36_MU50_DT36H_S202", 36, 202, Fraction(1, 2), 105319, "C0D_D7_C36_DT36H_S101"),
    "R8": ("S3B0R3_C36_MU50_DT36H_S101", 36, 101, Fraction(1, 2), 105319, "C0D_D7_C36_DT36H_S101"),
    "R9": ("S3B0R3_C48_MU50_DT48H_S404", 48, 404, Fraction(1, 2), 140425, "C0D_D4_C48_DT48H_S202"),
}
TAGS = tuple(REG_ARMS)

# Frozen assets (0 bytes changed).  Values = repo files at the ratification commit 471b20c22.
FROZEN_SHA256 = {
    **c0d.FROZEN_PINS,
    "scripts/coating_mpm_stage3b0_c0_diag.py": "d3bd6cedc796262d6ee365cca4f9ed2395be06b94a62eb4ff159510a667a83df",
    "scripts/make_coating_stage3b0_c0_diag_block.py": "9036943424cda52d2daa9ae02c115dd0f6cf723bcce4aa4a7b0e80c95cb67071",
    "scripts/test_coating_mpm_stage3b0_c0_diag.py": "e625fc9c55260c9bf7ff267e763eeb9435c0b3ce48dfca4879db106397c28b3a",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_run.sh": "db9b00e24a5cd0412ed893fae6dce66db6f7e211681cedbbbd213505c9fdeb8f",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_block.txt": "d9af0dce6ddbe9b8434536594e607c85b402bfbdc0cbf0f8faee5a04765e94e1",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/README.md": "9bbe1dedee11cc95034f0f3becf00eb1bed7490365dcbb7e2cd069a59729b2cd",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json": "ec23b080cfdfc30c67b8e1953dc7e6e6c5c59df31918ae4d9064befac0aaa6a2",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s303_20261215.json": "902560d805b7658e4cee6204d526a60d66040e62d4bda6f8f79efdceab195548",
    "docs/data/coating_stage3b0_c0_diag_20261215/return_412184/SHA256SUMS.txt": "a688d9d05dfb4d9462a772a804b1f9e94f01f29ee724b6d41c672a64341a0ada",
    "docs/data/coating_stage3b0_c0_diag_20261215/README.md": "b56b820f23d083d8a224d7cef1eded4a1e371d19d495fce2acd5d28ce81263c5",
    "docs/data/coating_stage3b0_r2_20261214/return_406840/SHA256SUMS.txt": "0bf9c1b10a15f00c4d86878ac73444dd9dd5944f58f2a76a911cc273dcb64663",
    "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh": "dab8e83a41c2ddb799b474db1870f36ff2d7f0421fe5e61d530a4ad90ae225a1",
    "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md": "e75a0ef7306ec8a6aaafc5c7b96d23af5feb494959925a87ef2a9bfadeba0039",
}

NEW_FILES = (
    DRIVER_REL,
    MAKER_REL,
    TEST_REL,
    "docs/reviews/coating_stage3b0_r3_run_20261216/r3_run.sh",
    "docs/reviews/coating_stage3b0_r3_run_20261216/r3_block.txt",
    "docs/reviews/coating_stage3b0_r3_run_20261216/README.md",
)
LOADS = ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch")
R2_BASE_ID = "S3B0R2_C36_MU50_DT36H_S202"


def _drv():
    """Import the driver lazily so that every test fails on its own before the implementation exists."""
    return importlib.import_module("coating_mpm_stage3b0_r3")


def _maker():
    return importlib.import_module("make_coating_stage3b0_r3_block")


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _neutral(*parts: str) -> str:
    return "".join(parts)


def _r2_receipt(aid: str) -> dict:
    return json.loads((R2_RETURN / aid / "arm_receipt.json").read_text(encoding="utf-8"))


def _c0_receipt(aid: str) -> dict:
    return json.loads((C0_RETURN / aid / "diag_receipt.json").read_text(encoding="utf-8"))


def _floats(obj):
    """Yield every float in a JSON-like object (bools excluded)."""
    if isinstance(obj, float):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _floats(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _floats(v)


def _phase_bounds_r2(dt: float) -> dict:
    """Same expressions as the frozen r2 receipt verifier (lo, hi, t_prev, dt, t_first_end, t_end)."""
    out = {}
    s_acc, t_acc = 0, 0.0
    for name, n, dtp, _vx, _vy in r2.build_stage3b_r2_phases(float(dt)):
        out[name] = (s_acc + 1, s_acc + n, t_acc, float(dtp), t_acc + dtp, t_acc + n * dtp)
        s_acc += n
        t_acc += n * dtp
    return out


DEFAULT_VALS = {"P_bar_W": 0.49, "P_bar_W_half": 0.52, "P_bar_W_double": 0.41, "P_dwell": 0.49, "I_pinch": 0.63}


def make_core(spec: dict, vals: dict | None = None) -> dict:
    """Self-consistent r2-arm-function output for `spec`, built from the repo r2 receipt (already-seen cell).

    Passes the frozen r2 receipt verifier except the frozen sum_pos_subproj == 0 condition (replaced by L-A)."""
    c = copy.deepcopy(_r2_receipt(R2_BASE_ID))
    dt = float(spec["dt"])
    b = _phase_bounds_r2(dt)
    g = cm.validate_lattice_cells(int(spec["cells"]), require_common_100=True)
    planned = int(spec["planned_steps"])
    c.update(arm_id=spec["arm_id"], registration=REGISTRATION, study_scope=STUDY_SCOPE, cells=int(spec["cells"]), grid=g,
             h=1.0 / float(g), seed=int(spec["seed"]), dt_nominal=dt, dt_eff=dt, steps_done=planned,
             sim_time=r2.T_TOTAL_STAGE3B_R2)
    c["adhesion"]["dt_eff"] = dt
    hf_lo, hf_hi, _t, hf_dt, _a, _b = b["HOLD_FREE"]
    c["tail_window_steps"] = min(hf_hi - hf_lo + 1, int(math.ceil(s3b.TAIL_WINDOW_TIME / hf_dt)))
    v = dict(DEFAULT_VALS)
    v.update(vals or {})
    c.update(v)
    scale_bn = float(cm.SIGMA_Y * cm.D_SE * 3.0)
    bd = c["blade_projection_diag"]
    n = {k: hi - lo + 1 for k, (lo, hi, *_rest) in b.items()}
    dt_pn, dt_dw = b["PINCH"][3], b["DWELL"][3]
    pmax = max(abs(v["P_bar_W"]), abs(v["P_bar_W_half"]), abs(v["P_bar_W_double"]), 1e-3)
    bd["PINCH"] = {"steps": n["PINCH"], "n_jbn_positive": n["PINCH"] - 7, "max_jbn": 4.0 * pmax * dt_pn * scale_bn}
    n_half = n["DWELL"] - n["DWELL"] // 2
    pdw = abs(v["P_dwell"]) if v["P_dwell"] else 1e-3
    bd["DWELL"] = {"steps": n["DWELL"], "n_jbn_positive": n["DWELL"], "max_jbn": 2.0 * pdw * dt_dw * scale_bn}
    bd["RELEASE"] = {"steps": n["RELEASE"], "n_jbn_positive": 100, "max_jbn": 3.0e-7}
    bd["HOLD_FREE"] = {"steps": n["HOLD_FREE"], "n_jbn_positive": 0, "max_jbn": 0.0}
    bd["n_hold_free_jbn_pos"] = 0
    bd["max_hold_free_jbn"] = 0.0
    c["dwell_second_half_diag"] = {"steps": n_half, "jbn_sum": v["P_dwell"] * (float(n_half) * (dt_dw * scale_bn))}
    rl_lo, _rl_hi, t_prev, dt_rl, _x, _y = b["RELEASE"]
    for d, e in enumerate(c["per_disk_separation"]):
        if e["outcome_category"] == "SEPARATED":
            st = rl_lo + 10 + d
            e["separation_step"] = st
            e["separation_phase"] = "RELEASE"
            e["separation_time"] = t_prev + (st - rl_lo + 1) * dt_rl
    return c


def set_ledger_positive(core: dict, *, se_se=0.0, st1=0.0, blade=None, st2=0.0) -> None:
    ls = core["ledger_summary"]
    if blade is not None:
        ls["sum_pos_blade"] = blade
    ls["sum_pos_se_se"] = se_se
    ls["sum_pos_st1"] = st1
    ls["sum_pos_st2"] = st2
    ls["sum_pos_subproj"] = ((ls["sum_pos_se_se"] + ls["sum_pos_st1"]) + ls["sum_pos_blade"]) + ls["sum_pos_st2"]


def row(phase: str, phase_step: int, step: int, w: float, *, k_before: float = 0.0, j_bn: float = 0.0, j_bt: float = 0.0,
        vx: float = 0.0, vy: float | None = None, n_mass: int = 100) -> dict:
    vyb = -cm.V_B if vy is None else vy
    w_b = cm.blade_work_step(j_bn, j_bt, vx, vyb)
    k_after = (k_before + w) + w_b
    return {"phase": phase, "phase_step": phase_step, "step": step, "j_bn": j_bn, "j_bt": j_bt, "k_before": k_before,
            "k_after": k_after, "w_b": w_b, "w_blade": (k_after - k_before) - w_b, "n_mass_nodes": n_mass}


def make_obs(drv, spec: dict, core: dict, rows: list | None = None) -> dict:
    """Observer report consistent with `core` (schema of the r3 driver)."""
    phases = spec["phases"]
    exp = drv.expected_calls(core.get("steps_done"), core.get("exited_disks"), phases)
    bd = core.get("blade_projection_diag") or {}
    ls = core.get("ledger_summary") or {}
    if rows is None:
        rows = []
        sp = ls.get("sum_pos_blade")
        if isinstance(sp, float) and sp > 0.0:
            rows = [row("PINCH", 7, 7, sp)]
    per_phase = {}
    for name, n in exp["per_phase"].items():
        if n <= 0:
            continue
        ent = bd.get(name) or {}
        per_phase[name] = {"calls": n, "n_jbn_positive": ent.get("n_jbn_positive"), "max_jbn": ent.get("max_jbn"),
                           "n_w_blade_positive": 0, "sum_w_blade_positive": 0.0, "max_w_blade_positive": 0.0,
                           "max_at_phase_step": None, "max_at_step": None, "k_before_at_max": None, "w_b_at_max": None,
                           "n_mass_nodes_at_max": None, "ulp_ratio_at_max": None}
    total = 0.0
    for rr in rows:
        st = per_phase[rr["phase"]]
        w = rr["w_blade"]
        st["n_w_blade_positive"] += 1
        st["sum_w_blade_positive"] += w
        total += w
        if w > st["max_w_blade_positive"]:
            st["max_w_blade_positive"] = w
            st["max_at_phase_step"] = rr["phase_step"]
            st["max_at_step"] = rr["step"]
            st["k_before_at_max"] = rr["k_before"]
            st["w_b_at_max"] = rr["w_b"]
            st["n_mass_nodes_at_max"] = rr["n_mass_nodes"]
            kb = rr["k_before"]   # v2.4 bundle 2 (R3V23-P105): the observer's own ULP expression at the maximum
            st["ulp_ratio_at_max"] = (w / math.ulp(kb)) if (math.isfinite(kb) and kb > 0.0) else None
    return {
        "real_projection_calls": exp["s_last"],
        "extra_observation_calls": 2 * exp["s_last"],
        "calls_by_phase": {k: v for k, v in exp["per_phase"].items() if v > 0},
        "unmapped_calls": 0,
        "internal_errors": 0,
        "memory_errors": 0,
        "dt_matches_phase": True,
        "blade_velocity_matches_phase": True,
        "e_scale_observed": ls.get("e_scale"),
        "e_scale_status": "OK",
        "core_frame_file": "scripts/coating_mpm_stage3b.py",
        "per_phase": per_phase,
        "loads_observed": {k: core.get(k) for k in LOADS},
        "sum_pos_blade_observed": ls.get("sum_pos_blade"),
        "n_viol_b": 0,
        "viol_rows": [],
        "ratio_max_b": 0.0,
        "positive_rows": rows,
        "positive_rows_dropped": 0,
        "ke_over_e_tot_dwell_last_step_start": 0.45,
        "ke_status": "OK",
    }


def _ast_no_nested(node):
    """Child nodes of a function body without entering nested functions / lambdas / classes (test_72's walk)."""
    for ch in ast.iter_child_nodes(node):
        if not isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            yield ch
            yield from _ast_no_nested(ch)


@functools.lru_cache(maxsize=None)
def _r2_own_keys() -> frozenset:
    """r2's own top-level return keys, read from the frozen r2 module (its res_out.update(...) keys and the keys of
    compute_pinched_subset_and_lambdas' returned dict, test_72's derivation): the keys whose non-finite leaves r2's own
    sanitizer call writes (site r2_return).  Every other top-level key of the arm result is the core's (site core_return)."""
    tree = ast.parse((REPO / "scripts/coating_mpm_stage3b_r2.py").read_text(encoding="utf-8"))
    fns = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    upd = [n for n in _ast_no_nested(fns["run_stage3b_r2_cluster_arm"]) if isinstance(n, ast.Call)
           and isinstance(n.func, ast.Attribute) and n.func.attr == "update" and isinstance(n.func.value, ast.Name)
           and n.func.value.id == "res_out"]
    keys = {k.value for k in upd[0].args[0].keys if isinstance(k, ast.Constant)}
    keys |= {k.value for n in _ast_no_nested(fns["compute_pinched_subset_and_lambdas"]) if isinstance(n, ast.Return)
             and isinstance(n.value, ast.Dict) for k in n.value.keys if isinstance(k, ast.Constant)}
    return frozenset(keys)


def _rec_top(path: str) -> str:
    """The top-level key of a record path (nonfinite_walk's 'a.b[3].c' form)."""
    return re.split(r"[.\[]", str(path), maxsplit=1)[0]


def _auto_records(drv, core: dict, obs: dict) -> list:
    """v2.4 bundle 2 (R3V23-P104): the records an arm run writes for this stored core / observer, in run_r3_arm's order -
    the core's sanitizer at the core's own keys (core_return), then r2's sanitizer at r2's own keys (r2_return: it runs
    after the core returned), then the observer report's own walk with the observer reason (NONFINITE_OBSERVER)."""
    own = _r2_own_keys()
    walk = drv.nonfinite_walk(core, site="core_return")
    return ([r for r in walk if _rec_top(r["path"]) not in own]
            + [dict(r, site="r2_return") for r in walk if _rec_top(r["path"]) in own]
            + drv.nonfinite_walk(obs, site="observer", reason="NONFINITE_OBSERVER"))


def make_receipt(drv, tag: str, *, vals=None, core_mut=None, obs_mut=None, rows=None, records="auto", extra_records=(),
                 attempt: int = 1, env=None, spec_mut=None) -> dict:
    spec = dict(drv.spec_by_tag()[tag])
    if spec_mut:
        spec_mut(spec)
    core = make_core(spec, vals)
    if core_mut:
        core_mut(core)
    obs = make_obs(drv, spec, core, rows)
    if obs_mut:
        obs_mut(obs)
    if records == "auto":
        recs = _auto_records(drv, core, obs)
    else:
        recs = list(records or [])
    recs.extend(extra_records)
    return drv.build_receipt(spec, core, obs, attempt=attempt, env=env if env is not None else drv.env_record(),
                             code=drv.code_sha256_record(), nonfinite_records=recs, exception=None, smoke=False)


def run_record(drv, tag: str, *, attempt: int = 1, cause: str = "NORMAL", env=None, pin=None, **kw) -> dict:
    spec = drv.spec_by_tag()[tag]
    e = env if env is not None else drv.env_record()
    return drv.build_run_record(spec["arm_id"], attempt=attempt, cause=cause, env_key=drv.env_key(e),
                                input_pin=pin if pin is not None else drv.code_pin(), **kw)


def classify(drv, tag: str, rec, rr="auto", **kw) -> dict:
    spec = drv.spec_by_tag()[tag]
    if rr == "auto":
        rr = run_record(drv, tag, attempt=(rec or {}).get("attempt", 1) if isinstance(rec, dict) else 1)
    return drv.classify_attempt(rec, rr, spec, **kw)


def nf(path: str, kind: str = "nan", *, phase: str = "AT_RETURN", phase_step=None, step=None, site: str = "core_return",
       reason: str = "NONFINITE_AT_RETURN") -> dict:
    return {"reason": reason, "site": site, "path": path, "phase": phase, "phase_step": phase_step, "step": step, "kind": kind}


def nf_step(field: str, phase: str, phase_step: int, step: int, kind: str = "nan") -> dict:
    return nf(field, kind, phase=phase, phase_step=phase_step, step=step, site="step", reason="NONFINITE_STEP_VALUE")


def _complete_env(drv) -> dict:
    """v2.4 (R3V23-Q701): this host's environment record with the key fields a host may not record (BLAS core without
    threadpoolctl, CPU model, BLAS name / version) filled in synthetically - for tests that need a complete key but do
    not study the host (Codex's first run without threadpoolctl failed tests 11 · 17 · 23 · 58 · 65 there).  On a host
    whose key is complete the record is returned unchanged."""
    env = copy.deepcopy(drv.env_record())
    if not env.get("blas_core"):
        env["blas_core"], env["blas_core_status"] = "SyntheticCore", "OK"
    if not env.get("cpu_model"):
        env["cpu_model"] = "Synthetic CPU"
    bl = env.get("blas_lapack") if isinstance(env.get("blas_lapack"), dict) else {}
    b = bl.get("blas") if isinstance(bl.get("blas"), dict) else {}
    if not b.get("name") or not b.get("version_parts"):
        env["blas_lapack"] = {**bl, "blas": {"name": b.get("name") or "synthetic", "version_parts": list(b.get("version_parts") or ["1"])}}
    return env


def _with_complete_env(fn):
    """Run one test with the driver's environment record = _complete_env (in-process only)."""
    @functools.wraps(fn)
    def wrapper(self, *a, **k):
        drv = _drv()
        env = _complete_env(drv)
        with mock.patch.object(drv, "env_record", lambda: copy.deepcopy(env)):
            return fn(self, *a, **k)
    return wrapper


def _tool_write(drv, at_dir: Path, records) -> None:
    """v2.7: records = [(file name, object), ...] of one attempt, put on disk by the tool's own writer (AttemptWriter:
    the sha256 of the bytes is noted beside the attempt folder before the record lands), as the worker does.  A tool
    without that writer (v2.6 - the tests-first red run) gets the plain text these tests wrote before."""
    writer = getattr(drv, "AttemptWriter", None)
    if writer is None:
        for name, obj in records:
            (at_dir / name).write_text(json.dumps(obj, allow_nan=False), encoding="utf-8")
        return
    with mock.patch.object(os, "fsync", lambda _fd: None):   # speed only: these files never outlive their test
        w = writer(at_dir)
        for name, obj in records:
            w.write(name, obj)


def suite_input(drv, receipts: dict, run_records: dict | None = None) -> dict:
    out = {}
    for tag, rec in receipts.items():
        aid = drv.spec_by_tag()[tag]["arm_id"]
        rr = (run_records or {}).get(tag) or run_record(drv, tag, attempt=rec.get("attempt", 1) if isinstance(rec, dict) else 1)
        out[aid] = [{"attempt": 1, "receipt": rec, "run_record": rr,
                     "receipt_sha256": hashlib.sha256(json.dumps(rec, sort_keys=True).encode("utf-8")).hexdigest()}]
    return out


def s202_values() -> dict:
    """Already-seen s202 cells (C-0 summary table_s202 + r2 receipts) mapped onto the r3 arm slots (+ s101 36c)."""
    summ = json.loads((C0_RETURN / "c0_diag_summary.json").read_text(encoding="utf-8"))
    t2 = {}
    for r in summ["table_s202"]:
        t2.setdefault((r["cells"], r["nu_exact"]), r)
    t1 = {(r["cells"], r["nu_exact"]): r for r in summ["table_s101"] if r["source"] == "diag"}
    pick = {"R1": t2[(18, "1/2")], "R2": t2[(24, "1/2")], "R3": t2[(36, "1/2")], "R4": t2[(18, "1/4")],
            "R5": t2[(24, "1/4")], "R6": t2[(36, "1/4")], "R7": t2[(36, "1/2")], "R8": t1[(36, "1/2")], "R9": t2[(48, "1/2")]}
    return {tag: {k: float(r[k]) for k in LOADS} for tag, r in pick.items()}


class TestR3Arms(unittest.TestCase):
    def test_01_arm_table_names_and_dt_bits(self) -> None:
        drv = _drv()
        self.assertEqual(drv.REGISTRATION, REGISTRATION)
        self.assertEqual(drv.STUDY_SCOPE, STUDY_SCOPE)
        self.assertNotEqual(drv.STUDY_SCOPE, r2.STAGE3B0_R2_STUDY_SCOPE)
        self.assertNotEqual(drv.REGISTRATION, r2.STAGE3B0_R2_REGISTRATION)
        self.assertEqual(drv.AMENDMENT_ID, AMENDMENT_ID)
        specs = drv.arm_specs()
        self.assertEqual([sp["tag"] for sp in specs], list(TAGS))
        by = {sp["tag"]: sp for sp in specs}
        for tag, (aid, cells, seed, nu, steps, c0_id) in REG_ARMS.items():
            sp = by[tag]
            self.assertEqual(sp["arm_id"], aid)
            self.assertEqual((sp["cells"], sp["seed"]), (cells, seed))
            self.assertEqual(Fraction(sp["nu_exact"]), nu)
            want = float(nu) * cm.dt_cfl(cells)
            self.assertEqual(sp["dt"].hex(), want.hex(), tag)
            self.assertEqual(sp["dt_hex"], want.hex())
            self.assertEqual(sp["dt_hex"], _c0_receipt(c0_id)["arm"]["dt_hex"], f"{tag} dt bits = {c0_id}")
            self.assertEqual((sp["registration"], sp["study_scope"]), (REGISTRATION, STUDY_SCOPE))
            self.assertEqual((sp["mu"], sp["w_ad"], sp["contact_mode"]), (0.5, 0.0, "legacy_node"))
            self.assertEqual(sp["y_blade0"], r2.Y_BLADE0_R2)
            self.assertEqual(sp["y_b_end_snap"], r2.Y_B_END_R2)
            self.assertTrue(sp["arm_id"].startswith("S3B0R3_"))
        self.assertEqual(by["R5"]["dt"].hex(), by["R9"]["dt"].hex())
        # R3P-301: the bracketed multiple is explanatory; 0.375 * dt36 is one ULP off the registered dt.
        self.assertNotEqual(by["R5"]["dt"].hex(), (0.375 * cm.dt_cfl(36)).hex())
        self.assertNotEqual(by["R2"]["dt"].hex(), (0.75 * cm.dt_cfl(36)).hex())
        self.assertEqual(len({sp["arm_id"] for sp in specs}), 9)
        self.assertEqual(set(drv.spec_by_id()), {sp["arm_id"] for sp in specs})

    def test_02_steps_phases_and_bounds(self) -> None:
        drv = _drv()
        for sp in drv.arm_specs():
            full = r2.build_stage3b_r2_phases(sp["dt"])
            self.assertEqual([tuple(p) for p in sp["phases"]], [tuple(p) for p in full], sp["tag"])
            self.assertEqual(sp["planned_steps"], REG_ARMS[sp["tag"]][4], sp["tag"])
            self.assertEqual(sum(int(p[1]) for p in sp["phases"]), sp["planned_steps"])
            self.assertLessEqual(abs(sp["T_tot"] - 15.772039774), 1e-9)
            self.assertEqual([p[0] for p in sp["phases"]], ["PINCH", "DWELL", "RELEASE", "HOLD_FREE"])
        r7 = drv.spec_by_tag()["R7"]
        self.assertEqual(drv.phase_bounds(r7["phases"]),
                         [("PINCH", 1, 54962), ("DWELL", 54963, 61640), ("RELEASE", 61641, 91964), ("HOLD_FREE", 91965, 105319)])
        self.assertEqual(sum(int(p[1]) for p in r2.build_stage3b_r2_phases(0.25 * cm.dt_cfl(48))), 280848)
        self.assertFalse(any(sp["cells"] == 48 and sp["nu_exact"] == "1/4" for sp in drv.arm_specs()))

    def test_03_labels_and_notes(self) -> None:
        drv = _drv()
        lab = drv.LABELS
        self.assertEqual(lab["label"], "DEVELOPMENT_DATA_ONLY")
        for k in ("physics_result", "stage3_go", "three_dimensional_go"):
            self.assertIs(lab[k], False, k)
        self.assertIs(lab["posthoc_amendment"], True)
        self.assertEqual(lab["amendment_id"], AMENDMENT_ID)
        self.assertEqual(lab["design_decision_note"], cm.DESIGN_DECISION_NOTE)
        self.assertIn("r2 · 진단 결과를 본 뒤의 설계 결정 (사후 개정)", lab["posthoc_note"])
        self.assertEqual(tuple(lab["prior_amendments"]), ("G3B0-R2-C1", "GC-1"))
        self.assertEqual(set(drv.REASON_CODES),
                         {"GATE_FAIL_L", "GATE_FAIL_NEG", "GATE_FAIL_C", "TECH_ARM", "TECH_TOOL", "TECH_RESOURCE"})
        self.assertEqual((drv.VERDICT_PASS, drv.VERDICT_HOLD, drv.VERDICT_TECH),
                         ("3B0_R3_PASS", "3B0_R3_HOLD", "3B0_R3_TECH_HOLD"))


class TestR3Geometry(unittest.TestCase):
    def test_04_s404_record_strict_reproduction(self) -> None:
        drv = _drv()
        self.assertEqual(_sha256(GEOM_S404), FROZEN_SHA256["docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json"])
        self.assertEqual(_sha256(GEOM_S303), FROZEN_SHA256["docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s303_20261215.json"])
        res = drv.geom_check()
        self.assertIs(res["pass"], True, res)
        self.assertEqual(res["rule_pass_count"], 4)
        rec = json.loads(GEOM_S404.read_text(encoding="utf-8"))
        got = drv.geom_report_s404()
        ok, mm = drv.strict_equal(got, rec)
        self.assertTrue(ok, mm)
        # R3P-204: strict relative |a - b| <= 1e-12 * max(|a|, |b|); C-0 test_07's max(1, |ref|) form accepts +8e-13.
        bad = copy.deepcopy(got)
        bad["entries"][0]["y_top0"] += 8e-13
        want0 = rec["entries"][0]["y_top0"]
        self.assertLessEqual(abs(bad["entries"][0]["y_top0"] - want0), 1e-12 * max(1.0, abs(want0)))
        self.assertFalse(drv.strict_equal(bad, rec)[0])
        for mut in (lambda e: e.__setitem__("phi_b_end_r2", 1e-300), lambda e: e.__setitem__("n_am_halo_t0", 1),
                    lambda e: e.__setitem__("registered_grid_rule_pass", 1), lambda e: e.pop("min_am_gap_h"),
                    lambda e: e.__setitem__("geometry_error", "ValueError")):
            b2 = copy.deepcopy(got)
            mut(b2["entries"][1])
            self.assertFalse(drv.strict_equal(b2, rec)[0])
        self.assertEqual(drv.strict_equal(0.0, -0.0)[0], True)
        with mock.patch.object(drv, "geom_report_s404", return_value=bad):
            self.assertIs(drv.geom_check()["pass"], False)


class TestR3LAUnit(unittest.TestCase):
    def test_05_la_b_quantization_measured_increment(self) -> None:
        """R3P-202: the expected verdict follows the measured net increment, not the injection target."""
        drv = _drv()
        e = 7.0 * cm.U_REF
        lim = 1e-12 * e
        self.assertEqual(drv.LA_B_REL, 1e-12)
        k = 2.0 ** -18
        for f in (1.0 + 1e-9, 1.0 - 1e-9):
            meas = (k + lim * f) - k
            self.assertEqual(meas, 3.166717376604927e-17)
            self.assertFalse(drv.la_b_violation(meas, 0.0, e))
        hi, lo = (0.0 + lim * (1.0 + 1e-9)) - 0.0, (0.0 + lim * (1.0 - 1e-9)) - 0.0
        self.assertEqual((hi, lo), (3.166725397985237e-17, 3.1667253916517857e-17))
        self.assertTrue(drv.la_b_violation(hi, 0.0, e))
        self.assertFalse(drv.la_b_violation(lo, 0.0, e))
        u = math.ulp(k)
        self.assertTrue(drv.la_b_violation((k + (lim + 4 * u)) - k, 0.0, e))
        self.assertFalse(drv.la_b_violation((k + (lim - 4 * u)) - k, 0.0, e))
        self.assertFalse(drv.la_b_violation(0.0, 0.0, e))
        self.assertFalse(drv.la_b_violation(-1.0, 0.0, e))
        self.assertFalse(drv.la_b_violation(float("nan"), 0.0, e), "non-finite steps are not compared (TECH-arm first)")
        # |W_b| > E_scale raises the step limit (1e-12 * max(|W_b|, E_scale)).
        self.assertFalse(drv.la_b_violation(2.0 * lim, 3.0 * e, e))
        self.assertTrue(drv.la_b_violation(2.0 * lim, 0.5 * e, e))

    def test_06_la_b_judged_by_direct_comparison_not_ratio(self) -> None:
        """R3A-202: (b) = n_viol_b from the in-call comparison; the ratio is a record aid only (1-ULP edge)."""
        drv = _drv()
        e = 7.0 * cm.U_REF
        d = 4.735632266596681e-05
        w = 4.7356322665966816e-17
        self.assertTrue(drv.la_b_violation(w, d, e))
        self.assertLessEqual(drv.la_b_ratio(w, d, e), 1.0)
        rec = make_receipt(drv, "R7", obs_mut=lambda o: o.update(n_viol_b=1, ratio_max_b=0.9999999999999999,
                                                                 viol_rows=[{"phase": "PINCH", "phase_step": 7, "step": 7}]))
        res = classify(drv, "R7", rec)
        self.assertEqual(res["class"], drv.CLASS_FAIL, res)
        self.assertIn("LA_B_STEP_LIMIT", res["fail_reasons"])
        rec2 = make_receipt(drv, "R7", obs_mut=lambda o: o.update(n_viol_b=0, ratio_max_b=1.0000000000000002))
        self.assertEqual(classify(drv, "R7", rec2)["class"], drv.CLASS_OK)

    def test_07_la_a_sum_partials_and_order(self) -> None:
        drv = _drv()
        led = copy.deepcopy(_r2_receipt(R2_BASE_ID)["ledger_summary"])
        ok = drv.la_a_check(led)
        self.assertEqual(ok["class"], drv.CLASS_OK, ok)
        self.assertEqual(ok["limit"], 1e-12 * max(led["max_w_b"], 7.0 * cm.U_REF))
        self.assertEqual(drv.SEVEN_U_REF, 3.166725394818511e-05)
        # SE-SE (non-blade) sub-projection injection above the (a) limit -> FAIL (a)
        l2 = copy.deepcopy(led)
        l2["sum_pos_se_se"] = 2.0 * ok["limit"]
        l2["sum_pos_subproj"] = ((l2["sum_pos_se_se"] + l2["sum_pos_st1"]) + l2["sum_pos_blade"]) + l2["sum_pos_st2"]
        self.assertEqual(drv.la_a_check(l2)["class"], drv.CLASS_FAIL)
        # negative partial -> TECH-tool
        l3 = copy.deepcopy(led)
        l3["sum_pos_st1"] = -1e-30
        self.assertEqual(drv.la_a_check(l3)["class"], drv.CLASS_TECH_TOOL)
        # ... also when the stored sum is consistent with the negative partial (only the sign check can see it)
        l3b = copy.deepcopy(led)
        l3b["sum_pos_st1"] = -1e-30
        l3b["sum_pos_subproj"] = ((l3b["sum_pos_se_se"] + l3b["sum_pos_st1"]) + l3b["sum_pos_blade"]) + l3b["sum_pos_st2"]
        r3b = drv.la_a_check(l3b)
        self.assertEqual(r3b["class"], drv.CLASS_TECH_TOOL)
        self.assertEqual(r3b["tech_reasons"], ["LA_A_PARTIAL_NEGATIVE:sum_pos_st1"])
        # small max_w_b: the 7 U_REF floor sets e_ref (the repo r2 cell has max_w_b > 7 U_REF and cannot show it)
        floor = 1e-12 * drv.SEVEN_U_REF
        for frac, want in ((0.5, drv.CLASS_OK), (2.0, drv.CLASS_FAIL)):
            l9 = copy.deepcopy(led)
            l9.update(max_w_b=0.0, sum_pos_se_se=0.0, sum_pos_st1=0.0, sum_pos_blade=frac * floor, sum_pos_st2=0.0)
            l9["sum_pos_subproj"] = ((0.0 + 0.0) + frac * floor) + 0.0
            r9 = drv.la_a_check(l9)
            self.assertEqual(r9["limit"], floor)
            self.assertEqual(r9["class"], want, frac)
        # stored sum != ((se + st1) + blade) + st2 (all finite) -> TECH-tool
        l4 = copy.deepcopy(led)
        l4["sum_pos_subproj"] = math.nextafter(l4["sum_pos_subproj"], 1.0)
        self.assertEqual(drv.la_a_check(l4)["class"], drv.CLASS_TECH_TOOL)
        # kernel association order matters: a stored right-associated sum is a mismatch
        l5 = copy.deepcopy(led)
        s = 2.0 ** -70  # each small term is below half an ULP of s, their sum is above it
        l5.update(sum_pos_se_se=s, sum_pos_st1=1e-16 * s, sum_pos_blade=1e-16 * s, sum_pos_st2=0.0)
        l5["sum_pos_subproj"] = s + (1e-16 * s + 1e-16 * s)
        self.assertNotEqual(l5["sum_pos_subproj"], (s + 1e-16 * s) + 1e-16 * s)
        self.assertEqual(drv.la_a_check(l5)["class"], drv.CLASS_TECH_TOOL)
        # missing key -> TECH-tool; non-finite partial (pre-sanitize record) -> TECH-arm without the bit comparison
        l6 = copy.deepcopy(led)
        l6.pop("sum_pos_st2")
        self.assertEqual(drv.la_a_check(l6)["class"], drv.CLASS_TECH_TOOL)
        l7 = copy.deepcopy(led)
        l7["sum_pos_blade"] = None
        l7["sum_pos_subproj"] = None
        res7 = drv.la_a_check(l7, nonfinite_paths={"ledger_summary.sum_pos_blade", "ledger_summary.sum_pos_subproj"})
        self.assertEqual(res7["class"], drv.CLASS_TECH_ARM)
        self.assertEqual(drv.la_a_check(l7)["class"], drv.CLASS_TECH_TOOL, "null without a pre-sanitize record = unresolved")


def _hook_inject_energy(targets: dict, log: dict):
    """Test-only hook (r3 wrapper slot): after the blade projection add the target energy to the heaviest node."""
    def hook(obs, *, call, mass, gv, k_before, ret, vxb, vyb, dt_ph, phase, phase_step):
        tgt = targets.get(call)
        if tgt is None:
            return
        i = int(np.argmax(mass))
        m = float(mass[i])
        v = float(gv[i, 0])
        if isinstance(tgt, str) and tgt == "nan":
            gv[i, 0] = float("nan")
        else:
            gv[i, 0] = math.copysign(math.sqrt(v * v + 2.0 * float(tgt) / m), v if v != 0.0 else 1.0)
        log[call] = tgt
        obs.injection_log[str(call)] = tgt if isinstance(tgt, str) else float(tgt)
    return hook


class TestR3ObserverSmoke(unittest.TestCase):
    """Short real MPM runs = smoke tests only ('연기 시험 · 판정 무관'), never registered arms."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def _inject(self, targets: dict, n_steps: int = 6):
        drv = _drv()
        log: dict = {}
        dt = 0.5 * cm.dt_cfl(12)
        rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", n_steps, dt, 0.0, -cm.V_B)],
                            y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, test_hook=_hook_inject_energy(targets, log))
        return drv, rec, log

    def test_08_la_injection_seen_identically_and_judged_by_measurement(self) -> None:
        e = 7.0 * cm.U_REF
        lim = 1e-12 * e
        drv, rec, log = self._inject({3: 3.0 * lim})
        self.assertIs(rec["smoke_test"], True)
        obs = rec["observer"]
        core = rec["core_result_raw"]
        self.assertEqual(float(obs["sum_pos_blade_observed"]).hex(), float(core["ledger_summary"]["sum_pos_blade"]).hex())
        rows = obs["positive_rows"]
        self.assertEqual([r["step"] for r in rows], [3])
        measured = rows[0]["w_blade"]
        self.assertGreater(measured, lim)
        self.assertEqual(obs["n_viol_b"], 1)
        la = drv.judge_la(rec)
        self.assertIs(la["b"]["pass"], False)
        self.assertEqual(la["b"]["measured_rows"][0]["target"], log[3])
        self.assertEqual(la["b"]["measured_rows"][0]["measured"], measured)
        _d, rec2, _l = self._inject({3: 0.5 * lim})
        m2 = rec2["observer"]["positive_rows"][0]["w_blade"]
        self.assertLessEqual(m2, lim)
        la2 = drv.judge_la(rec2)
        self.assertIs(la2["b"]["pass"], True)
        self.assertIs(la2["a"]["class"], drv.CLASS_OK)
        _d, rec3, _l = self._inject({3: 0.0})
        self.assertEqual(rec3["observer"]["positive_rows"], [])
        self.assertIs(drv.judge_la(rec3)["b"]["pass"], True)
        # several steps each under the (b) limit whose measured sum exceeds the (a) limit -> (a) FAIL
        _d, rec4, _l = self._inject({2: 0.6 * lim, 4: 0.6 * lim})
        la4 = drv.judge_la(rec4)
        self.assertIs(la4["b"]["pass"], True)
        self.assertEqual(la4["a"]["class"], drv.CLASS_FAIL)
        self.assertEqual(len(rec4["observer"]["positive_rows"]), 2)

    def test_09_contact_step_injection_below_dissipation_is_invisible(self) -> None:
        """Section 8-9 blind spot (PA-P208): an injection larger than the (b) limit hidden by the same projection's
        dissipation leaves the net value negative -> PASS.  Documents the limit; does not test a defect."""
        drv = _drv()
        e = 7.0 * cm.U_REF
        lim = 1e-12 * e
        state = {"done": None}

        def hook(obs, *, call, mass, gv, k_before, ret, vxb, vyb, dt_ph, phase, phase_step):
            if state["done"] is not None or k_before is None:
                return
            w_real = (cm.grid_ke(mass, gv) - k_before) - cm.blade_work_step(ret[0], ret[1], vxb, vyb)
            if w_real < -10.0 * lim:
                delta = 0.5 * abs(w_real)
                i = int(np.argmax(mass))
                v = float(gv[i, 0])
                gv[i, 0] = math.copysign(math.sqrt(v * v + 2.0 * delta / float(mass[i])), v if v != 0.0 else 1.0)
                state["done"] = (call, delta)

        dt = 0.5 * cm.dt_cfl(12)
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
        rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 80, dt, 0.0, -cm.V_B)],
                            y_blade0=float(gm["y_top0"]), y_b_end_snap=None, test_hook=hook)
        self.assertIsNotNone(state["done"], "no dissipative contact step found in 80 steps")
        call, delta = state["done"]
        self.assertGreater(delta, lim)
        self.assertNotIn(call, [r["step"] for r in rec["observer"]["positive_rows"]])
        self.assertEqual(rec["observer"]["n_viol_b"], 0)
        self.assertIs(drv.judge_la(rec)["b"]["pass"], True)

    def test_10_se_se_subprojection_injection_fails_a_only(self) -> None:
        drv = _drv()
        e = 7.0 * cm.U_REF
        lim = 1e-12 * e
        real_project = self.engine.gap.GapProjector.project
        state = {"n": 0}

        def injecting_project(self_p, boundary, dt_ph, fids, node, mass, grad, gv, cur_c, mu):
            out = real_project(self_p, boundary, dt_ph, fids, node, mass, grad, gv, cur_c, mu)
            state["n"] += 1
            if state["n"] == 3:
                i = int(np.argmax(mass))
                v = float(gv[i, 0])
                gv[i, 0] = math.copysign(math.sqrt(v * v + 2.0 * (5.0 * lim) / float(mass[i])), v if v != 0.0 else 1.0)
            return out

        dt = 0.5 * cm.dt_cfl(12)
        with mock.patch.object(self.engine.gap.GapProjector, "project", injecting_project):
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 5, dt, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        led = rec["core_result_raw"]["ledger_summary"]
        self.assertGreater(led["sum_pos_se_se"], lim)
        la = drv.judge_la(rec)
        self.assertEqual(la["a"]["class"], drv.CLASS_FAIL)
        self.assertIs(la["b"]["pass"], True)

    @_with_complete_env
    def test_11_one_step_nan_is_tech_arm_and_repeat_is_fail(self) -> None:
        drv = _drv()
        attempts = []
        for att in (1, 2):
            log: dict = {}
            dt = 0.5 * cm.dt_cfl(12)
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, attempt=att,
                                test_hook=_hook_inject_energy({3: "nan"}, log))
            # NaN grid velocity reaches the frozen material update first (plastic_project raises ValueError on a
            # non-finite trial deformation) before the core's own x-finite check at 3B L1400 (ArithmeticError).
            # v2 (R3T-P203): the measured exception and module are fixed and the module is checked against the
            # independent locked-core list (test_66), not against the tool's own constant.
            self.assertEqual(rec["status"], "EXCEPTION:ValueError")
            ex = rec["exception"]
            self.assertEqual(ex["first_repo_module"], "scripts/dem_suyoung_sf2d_dev.py")
            self.assertIn(ex["first_repo_module"], LOCKED_CORE_INDEPENDENT)
            self.assertIs(ex["locked_core"], True)
            self.assertEqual(ex["timing"], "IN_STEP")
            self.assertEqual(ex["phase"], "PINCH")
            kinds = {(r["path"], r["kind"]) for r in rec["nonfinite_records"] if r["site"] == "step"}
            self.assertIn(("K_after", "nan"), kinds)
            self.assertIn(("w_blade", "nan"), kinds)
            res = drv.classify_attempt(rec, drv.build_run_record(rec["arm_id"], attempt=att, cause="EXCEPTION",
                                                                  env_key=drv.env_key(rec["env"]), input_pin=drv.code_pin()),
                                       None, check_identity=False)
            self.assertEqual(res["class"], drv.CLASS_TECH_ARM, res)
            attempts.append(res)
        self.assertEqual(attempts[0]["identity"], attempts[1]["identity"])
        fin = drv.resolve_arm(attempts)
        self.assertEqual(fin["class"], drv.CLASS_FAIL, fin)
        self.assertIs(fin["deterministic_fail"], True)
        self.assertEqual(fin["fail_gate"], "L")

    def test_12_full_crosscheck_on_four_phase_contact_smoke(self) -> None:
        drv = _drv()
        dt = cm.dt_cfl(12)
        n_pinch = int(math.ceil(2.0 * s3b.W_C309 / dt)) + 12
        phases = [("PINCH", n_pinch, dt, 0.0, -cm.V_B), ("DWELL", 20, dt, 0.0, 0.0), ("RELEASE", 20, dt, 0.0, cm.V_B),
                  ("HOLD_FREE", 20, dt, 0.0, 0.0)]
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
        rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=phases, y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
        self.assertIn(rec["status"], ("COMPLETE", "COMPLETE_ALL_EXITED"))
        obs = rec["observer"]
        n = n_pinch + 60
        self.assertEqual(obs["real_projection_calls"], n)
        self.assertEqual(obs["extra_observation_calls"], 2 * n)
        self.assertEqual(obs["calls_by_phase"], {"PINCH": n_pinch, "DWELL": 20, "RELEASE": 20, "HOLD_FREE": 20})
        self.assertEqual((obs["internal_errors"], obs["memory_errors"], obs["unmapped_calls"]), (0, 0, 0))
        self.assertEqual(obs["e_scale_status"], "OK")
        self.assertEqual(float(obs["e_scale_observed"]).hex(), float(rec["core_result_raw"]["ledger_summary"]["e_scale"]).hex())
        self.assertEqual(obs["core_frame_file"], "scripts/coating_mpm_stage3b.py")
        cc = drv.crosscheck(rec)
        self.assertEqual(set(cc), set(drv.CONSISTENCY_KEYS))
        for k, v in cc.items():
            self.assertIs(v, True, k)
        self.assertEqual(rec["nonfinite_records"], [])
        self.assertIsNone(rec["exception"])
        self.assertIn("dwell_series", obs)
        self.assertEqual(sum(obs["dwell_series"]["n"]), 20)


class TestR3CrossChecks(unittest.TestCase):
    def test_13_each_crosscheck_tamper_is_tech_tool(self) -> None:
        drv = _drv()
        base = make_receipt(drv, "R7")
        self.assertEqual(classify(drv, "R7", base)["class"], drv.CLASS_OK, classify(drv, "R7", base))

        def tampered(fn, want_reason):
            rec = copy.deepcopy(base)
            fn(rec)
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, (want_reason, res))
            self.assertTrue(any(want_reason in r for r in res["tech_reasons"]), (want_reason, res["tech_reasons"]))

        o = lambda rec: rec["observer"]  # noqa: E731
        tampered(lambda r: o(r).__setitem__("sum_pos_blade_observed", math.nextafter(o(r)["sum_pos_blade_observed"], 1.0)), "sum_pos_blade")
        tampered(lambda r: o(r).__setitem__("real_projection_calls", o(r)["real_projection_calls"] - 1), "calls_match_expected")
        tampered(lambda r: o(r)["calls_by_phase"].__setitem__("RELEASE", o(r)["calls_by_phase"]["RELEASE"] - 1), "calls_by_phase")
        tampered(lambda r: o(r).__setitem__("unmapped_calls", 1), "unmapped")
        tampered(lambda r: r["core_result_raw"]["ledger_summary"].__setitem__(
            "sum_pos_subproj", math.nextafter(r["core_result_raw"]["ledger_summary"]["sum_pos_subproj"], 1.0)), "LA_A_STORED_SUM")
        # the ten inherited C-0 cross checks, one cell each (R3A-202)
        tampered(lambda r: o(r).__setitem__("dt_matches_phase", False), "dt_matches_phase")
        tampered(lambda r: o(r).__setitem__("blade_velocity_matches_phase", False), "blade_velocity_matches_phase")
        tampered(lambda r: o(r)["per_phase"]["PINCH"].__setitem__("n_jbn_positive", o(r)["per_phase"]["PINCH"]["n_jbn_positive"] + 1),
                 "blade_steps_match_r2_diag")
        for q in LOADS:
            tampered(lambda r, q=q: o(r)["loads_observed"].__setitem__(q, math.nextafter(o(r)["loads_observed"][q], 2.0)),
                     f"{q}_bit_equal")
        tampered(lambda r: o(r).__setitem__("e_scale_observed", 2.0 * o(r)["e_scale_observed"]), "e_scale_matches_ledger")
        tampered(lambda r: o(r).__setitem__("internal_errors", 1), "observer_internal_errors")
        self.assertEqual(len(drv.CONSISTENCY_KEYS), len(set(drv.CONSISTENCY_KEYS)))
        for k in c0d.CONSISTENCY_KEYS:
            want = "calls_match_expected" if k == "calls_match_steps_done" else k
            self.assertIn(want, drv.CONSISTENCY_KEYS, k)

    def test_14_swaps_aggregates_versus_row_checks(self) -> None:
        """R3P-201 / R3VC-P203: aggregates cannot see an order-only swap; row checks see the w-only swap and the
        reversal; a consistent (K_after, w) bundle swap with step numbers kept is NOT detected (documented limit)."""
        drv = _drv()
        ws = (2.0 ** -74, 2.0 ** -73, 2.0 ** -72)
        rows = [row("PINCH", s, s, w) for s, w in zip((10, 20, 30), ws)]
        total = (ws[0] + ws[1]) + ws[2]

        def rec_with(rows_in):
            return make_receipt(drv, "R7", core_mut=lambda c: set_ledger_positive(c, blade=total), rows=rows_in)

        base = rec_with(rows)
        self.assertEqual(classify(drv, "R7", base)["class"], drv.CLASS_OK)
        agg = drv.crosscheck_aggregates(base["observer"], base["core_result_raw"])
        w_only = copy.deepcopy(base)
        pr = w_only["observer"]["positive_rows"]
        pr[0]["w_blade"], pr[1]["w_blade"] = pr[1]["w_blade"], pr[0]["w_blade"]
        self.assertEqual(drv.crosscheck_aggregates(w_only["observer"], w_only["core_result_raw"]), agg,
                         "sum / count / max / max position identical: aggregates do not see the swap")
        res = classify(drv, "R7", w_only)
        self.assertEqual(res["class"], drv.CLASS_TECH_TOOL)
        self.assertTrue(any("ROW_ARITH" in r for r in res["tech_reasons"]), res["tech_reasons"])
        rev = copy.deepcopy(base)
        prr = rev["observer"]["positive_rows"]
        prr[0], prr[1] = prr[1], prr[0]
        res_rev = classify(drv, "R7", rev)
        self.assertEqual(res_rev["class"], drv.CLASS_TECH_TOOL)
        self.assertTrue(any("ROW_ORDER" in r for r in res_rev["tech_reasons"]), res_rev["tech_reasons"])
        joint = copy.deepcopy(base)
        pj = joint["observer"]["positive_rows"]
        for key in ("k_after", "w_blade"):
            pj[0][key], pj[1][key] = pj[1][key], pj[0][key]
        res_j = classify(drv, "R7", joint)
        self.assertEqual(res_j["class"], drv.CLASS_OK, "consistent bundle swap is not detected (R3VC-P203 limit)")

        def la_verdict(j):  # the L-A judgment only; measured_rows is a per-row record and carries the swapped w by construction
            return j["a"], j["b"]["pass"], j["b"]["n_viol_b"]

        self.assertEqual(la_verdict(drv.judge_la(joint)), la_verdict(drv.judge_la(base)))


class TestR3TechFail(unittest.TestCase):
    def test_15_bool_flags_false_versus_type_errors(self) -> None:
        drv = _drv()
        led = lambda c: c["ledger_summary"]  # noqa: E731
        r = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: led(c).__setitem__("d_pl_sign_ok", False)))
        self.assertEqual(r["class"], drv.CLASS_FAIL, r)
        self.assertEqual(r["fail_gate"], "L")
        for bad in (0, "False", None):
            rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c, b=bad: led(c).__setitem__("d_pl_sign_ok", b)))
            self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL, (bad, rr))
        rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: led(c).pop("d_xfer_sign_ok")))
        self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL)
        for key, bad in (("pinch_dwell_completed", 0), ("pinch_dwell_completed", "True"), ("ke_release_start_sum_consistent", "True")):
            rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c, k=key, b=bad: c.__setitem__(k, b)))
            self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL, (key, bad, rr))
        for key in ("pinch_dwell_completed", "ke_release_start_sum_consistent"):
            rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c, k=key: c.pop(k)))
            self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL, key)
        for bad in (True, 0):
            rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c, b=bad: c["adhesion"].__setitem__("enabled", b)))
            self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL, bad)
        # ke_release_start_sum_consistent False: finite operands -> TECH-tool; a non-finite operand -> TECH-arm
        rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("ke_release_start_sum_consistent", False)))
        self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL)
        rr = classify(drv, "R7", make_receipt(
            drv, "R7", core_mut=lambda c: (c.__setitem__("ke_release_start_sum_consistent", False),
                                           c.__setitem__("ke_release_start_cluster", float("nan")))))
        self.assertEqual(rr["class"], drv.CLASS_TECH_ARM, rr)
        # R3WC-P301: the flag can be True for (1, +inf); the pre-sanitize record still makes it TECH-arm
        rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("ke_release_start_cluster", float("inf"))))
        self.assertEqual(rr["class"], drv.CLASS_TECH_ARM, rr)
        rr = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("ke_release_start_sum_consistent", None)))
        self.assertEqual(rr["class"], drv.CLASS_TECH_TOOL, "null flag without a confirmed early stop = source unknown")

    def test_16_nan_inf_neginf_normal_null_and_missing_are_separated(self) -> None:
        drv = _drv()
        results = {}
        for kind, val in (("nan", float("nan")), ("+inf", float("inf")), ("-inf", float("-inf"))):
            rec = make_receipt(drv, "R7", core_mut=lambda c, v=val: c.__setitem__("P_bar_W", v),
                               obs_mut=lambda o, v=val: o["loads_observed"].__setitem__("P_bar_W", v))
            self.assertIsNone(rec["core_result_raw"]["P_bar_W"], "the frozen sanitizer turns every non-finite into null")
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_ARM, (kind, res))
            results[kind] = res["identity"]
        self.assertEqual(len(set(map(json.dumps, results.values()))), 3, "nan / +inf / -inf stay distinct")
        ok_null = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("domain_exit_info", None)))
        self.assertEqual(ok_null["class"], drv.CLASS_OK)
        miss = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.pop("P_bar_W")))
        self.assertEqual(miss["class"], drv.CLASS_TECH_TOOL)
        unknown = make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("P_bar_W", None), records=[])
        res_u = classify(drv, "R7", unknown)
        self.assertEqual(res_u["class"], drv.CLASS_TECH_TOOL, res_u)
        self.assertTrue(any("NULL_SOURCE_UNKNOWN" in r for r in res_u["tech_reasons"]), res_u["tech_reasons"])
        fin = drv.resolve_arm([res_u, classify(drv, "R7", copy.deepcopy(unknown) | {"attempt": 2},
                                               run_record(drv, "R7", attempt=2))])
        self.assertNotEqual(fin["class"], drv.CLASS_FAIL, "unresolved null is never assumed to be a FAIL")
        self.assertTrue(drv.is_tech(fin["class"]))
        self.assertTrue(drv.normal_null("domain_exit_info"))
        self.assertTrue(drv.normal_null("per_disk_separation[3].exit_step"))
        self.assertTrue(drv.normal_null("adhesion.T_coh"))
        self.assertFalse(drv.normal_null("P_bar_W"))

    @_with_complete_env
    def test_17_repeat_same_bits_is_fail_otherwise_second_judged(self) -> None:
        drv = _drv()

        def nan_pbar(att):
            rec = make_receipt(drv, "R7", attempt=att, core_mut=lambda c: c.__setitem__("P_bar_W", float("nan")),
                               obs_mut=lambda o: o["loads_observed"].__setitem__("P_bar_W", float("nan")))
            return classify(drv, "R7", rec, run_record(drv, "R7", attempt=att))

        a1, a2 = nan_pbar(1), nan_pbar(2)
        fin = drv.resolve_arm([a1, a2])
        self.assertEqual(fin["class"], drv.CLASS_FAIL)
        self.assertEqual(fin["fail_gate"], "C")
        rec_inf = make_receipt(drv, "R7", attempt=2, core_mut=lambda c: c.__setitem__("P_bar_W", float("inf")),
                               obs_mut=lambda o: o["loads_observed"].__setitem__("P_bar_W", float("inf")))
        b2 = classify(drv, "R7", rec_inf, run_record(drv, "R7", attempt=2))
        fin2 = drv.resolve_arm([a1, b2])
        self.assertTrue(drv.is_tech(fin2["class"]))
        self.assertEqual(fin2["next_action"], "CLOSED_TECH_HOLD")
        ok2 = classify(drv, "R7", make_receipt(drv, "R7", attempt=2), run_record(drv, "R7", attempt=2))
        fin3 = drv.resolve_arm([a1, ok2])
        self.assertEqual(fin3["class"], drv.CLASS_OK)
        self.assertEqual(fin3["final_attempt"], 2)

    def test_18_one_step_w_blade_nan_is_tech_arm_not_tool(self) -> None:
        drv = _drv()

        def core_mut(c):
            c["ledger_summary"]["sum_pos_blade"] = float("nan")
            c["ledger_summary"]["sum_pos_subproj"] = float("nan")
            c["ledger_summary"]["cum_D_c"] = float("nan")

        rec = make_receipt(drv, "R7", core_mut=core_mut, rows=[],
                           obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
                           extra_records=[nf_step("K_after", "PINCH", 9, 9), nf_step("w_blade", "PINCH", 9, 9)])
        res = classify(drv, "R7", rec)
        self.assertEqual(res["class"], drv.CLASS_TECH_ARM, res)
        self.assertEqual(res["tech_reasons_tool"], [], "derived sum / cross checks must not become TECH-tool")


def _all_exit_core(drv, spec: dict, last_exit: int, *, extra_steps_shift: int = 0) -> dict:
    """COMPLETE_ALL_EXITED fixture: seven disks exit, the last one at `last_exit` (registered R7 schedule)."""
    c = make_core(spec)
    b = _phase_bounds_r2(spec["dt"])
    steps = sorted({last_exit - 6 + i for i in range(7)})
    ex = {}
    tot = 0.0
    for d, st in enumerate(steps):
        ph = "HOLD_FREE" if st >= b["HOLD_FREE"][0] else "RELEASE"
        lo, _hi, t_prev, dtp, _x, _y = b[ph]
        kt, ka, uel = 1e-6 * (d + 1), 2e-7, 3e-7
        kap = kt + ka
        de = kap + uel + 0.0
        tot += de
        ex[str(d)] = {"disk_id": d, "exit_step": st, "exit_phase": ph, "exit_time": t_prev + (st - lo + 1) * dtp,
                      "com_v": [0.0, 0.01], "ke_trans_d": kt, "ke_affine_d": ka, "ke_apic_d": kap, "u_el_d": uel,
                      "e_coh_d": 0.0, "delta_e_exit_d": de}
    c["exited_disks"] = ex
    c["status"] = "COMPLETE_ALL_EXITED"
    c["per_disk_categories"] = ["DOMAIN_EXIT"] * 7
    c["n_attached"], c["n_separated"], c["n_domain_exit"] = 0, 0, 7
    c["per_disk_separation"] = [{"disk_id": d, "outcome_category": "DOMAIN_EXIT", "separation_step": None,
                                 "separation_phase": None, "separation_time": None, "separation_com_v": None,
                                 "separation_ke": None, "exit_step": ex[str(d)]["exit_step"],
                                 "exit_phase": ex[str(d)]["exit_phase"]} for d in range(7)]
    c["per_disk_tail_am_jn_max"] = [0.0] * 7
    c["per_disk_tail_active_coh_max"] = [0] * 7
    c["ledger_summary"]["cum_E_exit"] = tot
    bd = c["blade_projection_diag"]
    for ph in ("RELEASE", "HOLD_FREE"):
        lo, hi = b[ph][0], b[ph][1]
        n = max(0, min(hi, last_exit) - lo + 1)
        bd[ph] = {"steps": n, "n_jbn_positive": 0 if ph == "HOLD_FREE" else min(100, n), "max_jbn": 0.0 if ph == "HOLD_FREE" else (3.0e-7 if n else 0.0)}
        if ph == "RELEASE" and n == 0:
            bd[ph]["n_jbn_positive"] = 0
    return c


def reshape_blade_diag(drv, core: dict, spec: dict) -> None:
    """Blade projection diag of an early stop: per-phase steps = projections actually done (r2 counts each call)."""
    exp = drv.expected_calls(core["steps_done"], core.get("exited_disks"), spec["phases"])
    bd = core["blade_projection_diag"]
    for name, n in exp["per_phase"].items():
        ent = bd[name]
        k = min(int(ent["n_jbn_positive"]), n)
        bd[name] = {"steps": n, "n_jbn_positive": k, "max_jbn": ent["max_jbn"] if k > 0 else 0.0}
    bd["n_hold_free_jbn_pos"] = bd["HOLD_FREE"]["n_jbn_positive"]
    bd["max_hold_free_jbn"] = bd["HOLD_FREE"]["max_jbn"]


def early_stop_mut(drv, spec: dict, status: str, steps: int, info=None, pdc: bool = False):
    def mut(c):
        c["status"] = status
        c["steps_done"] = steps
        c["pinch_dwell_completed"] = pdc
        c["domain_exit_info"] = info
        if steps < 61641:
            c["P_dwell"] = None
            c["ke_release_start_sum_consistent"] = None
        c["n_unobserved"] = 7
        c["per_disk_categories"] = ["UNOBSERVED"] * 7
        c["n_attached"], c["n_separated"], c["n_domain_exit"] = 0, 0, 0
        reshape_blade_diag(drv, c, spec)
    return mut


class TestR3AllExitedAndEarlyStop(unittest.TestCase):
    def test_19_all_exited_expected_calls_and_neg(self) -> None:
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        for last, per in ((105318, {"PINCH": 54962, "DWELL": 6678, "RELEASE": 30324, "HOLD_FREE": 13354}),
                          (105319, {"PINCH": 54962, "DWELL": 6678, "RELEASE": 30324, "HOLD_FREE": 13355}),
                          (91964, {"PINCH": 54962, "DWELL": 6678, "RELEASE": 30324, "HOLD_FREE": 0})):
            core = _all_exit_core(drv, spec, last)
            exp = drv.expected_calls(core["steps_done"], core["exited_disks"], spec["phases"])
            self.assertEqual(exp["s_last"], last)
            self.assertEqual(exp["per_phase"], per)
            v = r2._verify_arm_spec_and_ledger_r2(core, {**spec, "dt_eff": spec["dt"], "dt_nominal": spec["dt"], "n_sub": 1,
                                                         "w_star": 0.0, "sigma_c": cm.SIGMA_C_DEFAULT}, require_tcoh_20=False)
            self.assertEqual([e for e in v["errors"] if e != "gate_GL_failed"], [], (last, v["errors"]))
            rec = make_receipt(drv, "R7", core_mut=lambda c, cc=core: (c.clear(), c.update(copy.deepcopy(cc))))
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_OK, (last, res))
            self.assertIs(res["gates"]["NEG"], True)
            self.assertEqual(rec["observer"]["real_projection_calls"], last)
            self.assertEqual(rec["core_result_raw"]["steps_done"], 105319)
        core = _all_exit_core(drv, spec, 105318)
        bad = make_receipt(drv, "R7", core_mut=lambda c: (c.clear(), c.update(copy.deepcopy(core))),
                           obs_mut=lambda o: o.__setitem__("real_projection_calls", 105319))
        res_b = classify(drv, "R7", bad)
        self.assertEqual(res_b["class"], drv.CLASS_TECH_TOOL)

    def test_20_early_stops_first_separation(self) -> None:
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]

        def early(status, steps, *, info=None, pdc=False, obs_calls=None):
            rec = make_receipt(drv, "R7", core_mut=early_stop_mut(drv, spec, status, steps, info, pdc))
            if obs_calls is not None:
                rec["observer"]["real_projection_calls"] = obs_calls
            return rec

        post = early("DOMAIN_EXIT_PINCH", 500, info={"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
        res = classify(drv, "R7", post)
        self.assertEqual(res["class"], drv.CLASS_FAIL, res)
        self.assertEqual(res["fail_gate"], "L")
        self.assertEqual(res["tech_reasons"], [])
        self.assertEqual(post["observer"]["real_projection_calls"], 500)
        self.assertEqual(post["observer"]["calls_by_phase"], {"PINCH": 500})
        pre = early("DOMAIN_EXIT_PINCH", 500, info={"exit_phase": "PINCH", "exit_step": 501, "exit_reason": "left supported grid"})
        self.assertEqual(classify(drv, "R7", pre)["class"], drv.CLASS_FAIL)
        miss_call = early("DOMAIN_EXIT_PINCH", 500, info={"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]}, obs_calls=499)
        self.assertEqual(classify(drv, "R7", miss_call)["class"], drv.CLASS_TECH_TOOL, "calls == steps_done is still checked")
        tl = early("TIME_LIMIT", 70000)
        res_tl = classify(drv, "R7", tl, run_record(drv, "R7", cause="TIME_LIMIT"))
        self.assertEqual(res_tl["class"], drv.CLASS_TECH_RESOURCE, res_tl)
        # TIME_LIMIT after all seven exited: calls = last exit step < steps_done
        core = _all_exit_core(drv, spec, 95000)

        def tl_exit(c):
            c.clear()
            c.update(copy.deepcopy(core))
            c["status"] = "TIME_LIMIT"
            c["steps_done"] = 100000
            c["pinch_dwell_completed"] = False
            reshape_blade_diag(drv, c, spec)
        rec_tle = make_receipt(drv, "R7", core_mut=tl_exit)
        self.assertEqual(rec_tle["observer"]["real_projection_calls"], 95000)
        self.assertEqual(classify(drv, "R7", rec_tle, run_record(drv, "R7", cause="TIME_LIMIT"))["class"], drv.CLASS_TECH_RESOURCE)
        # no receipt: the run record decides
        self.assertEqual(classify(drv, "R7", None, run_record(drv, "R7", cause="SIGNAL"))["class"], drv.CLASS_TECH_RESOURCE)
        started = run_record(drv, "R7", cause="STARTED", job_id="900001")
        self.assertEqual(drv.classify_attempt(None, started, spec, accounting={"900001": "TIMEOUT"})["class"], drv.CLASS_TECH_RESOURCE)
        self.assertEqual(drv.classify_attempt(None, started, spec, accounting={})["class"], drv.CLASS_TECH_TOOL)
        self.assertEqual(drv.classify_attempt(None, None, spec)["class"], drv.CLASS_TECH_TOOL)
        rel = early("DOMAIN_EXIT_RELEASE", 70000, info={"exit_phase": "RELEASE", "exit_step": 70001, "exit_reason": "x"})
        self.assertEqual(classify(drv, "R7", rel)["class"], drv.CLASS_TECH_TOOL)
        both = copy.deepcopy(post)
        both["arm_id"] = "S3B0R3_C36_MU50_DT36H_S101"
        self.assertEqual(classify(drv, "R7", both)["class"], drv.CLASS_TECH_TOOL, "independent record corruption first")
        weird = early("WEIRD_STATUS", 500)
        self.assertEqual(classify(drv, "R7", weird)["class"], drv.CLASS_TECH_TOOL)
        bad_info = early("DOMAIN_EXIT_PINCH", 500, info={"exit_phase": "DWELL", "exit_step": 500})
        self.assertEqual(classify(drv, "R7", bad_info)["class"], drv.CLASS_TECH_TOOL)

    def test_21_exception_attribution_table(self) -> None:
        drv = _drv()
        ce = drv.classify_exception
        self.assertEqual(ce({"type": "MemoryError", "first_repo_module": "scripts/coating_mpm_stage3b.py", "timing": "IN_STEP"}),
                         drv.CLASS_TECH_RESOURCE)
        self.assertEqual(ce({"type": "MemoryError", "first_repo_module": DRIVER_REL, "timing": "POST_LOOP"}), drv.CLASS_TECH_RESOURCE)
        self.assertEqual(ce({"type": "FloatingPointError", "first_repo_module": "scripts/coating_mpm_stage3b.py", "timing": "IN_STEP"}),
                         drv.CLASS_TECH_ARM)
        self.assertEqual(ce({"type": "ValueError", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py", "timing": "PRE_STEP"}),
                         drv.CLASS_TECH_TOOL)
        self.assertEqual(ce({"type": "ValueError", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py", "timing": "POST_LOOP",
                             "derived_from_nonfinite": False}), drv.CLASS_TECH_TOOL)
        self.assertEqual(ce({"type": "ValueError", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py", "timing": "POST_LOOP",
                             "derived_from_nonfinite": True}), drv.CLASS_TECH_ARM)
        self.assertEqual(ce({"type": "KeyError", "first_repo_module": DRIVER_REL, "timing": "IN_STEP"}), drv.CLASS_TECH_TOOL)
        self.assertEqual(ce({"type": "KeyError", "first_repo_module": None, "timing": "IN_STEP"}), drv.CLASS_TECH_TOOL)
        self.assertEqual(ce({"type": "RuntimeError", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py", "timing": "PRE_STEP",
                             "wrapped_cause": {"type": "MemoryError"}}), drv.CLASS_TECH_RESOURCE)
        self.assertEqual(ce({"type": "TerminationSignal", "first_repo_module": "scripts/coating_mpm_stage3b.py", "timing": "IN_STEP"}),
                         drv.CLASS_TECH_RESOURCE)
        # real traceback through NumPy: the first repo module is the locked 3A file that called it
        try:
            cm.grid_ke(np.ones(3), np.ones((4, 2)))
        except Exception as exc:  # noqa: BLE001
            att = drv.attribute_exception(exc, core_returned=False)
        self.assertEqual(att["first_repo_module"], "scripts/coating_mpm_stage3a.py")
        self.assertEqual(att["timing"], "PRE_STEP")
        self.assertTrue(att["locked_core"])
        self.assertNotIn(str(Path.home()), json.dumps(att))

    def test_22_attempt_limit_and_environment_change(self) -> None:
        drv = _drv()

        def res(cls, ident="x", env="A", att=1, pin="P"):
            # complete repeat evidence (v2 · R3T-P106): a full step record identity and a complete environment key
            identity = {"nonfinite_first": {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": f"j_bn_{ident}",
                                            "phase": "PINCH", "phase_step": 3, "step": 3, "kind": "nan"}}
            key = {"python_version": f"3.10.{env}", "numpy_version": "1.26.4", "blas_name": "openblas",
                   "blas_version": ["0", "3", "23"], "blas_core": "SkylakeX", "cpu_model": "Synthetic CPU"}
            return {"class": cls, "identity": identity, "env_key": key, "attempt": att, "input_pin": pin,
                    "fail_gate": "L", "receipt_sha256": f"sha{att}", "tech_reasons": [], "fail_reasons": []}

        T, A, R, O, F = drv.CLASS_TECH_TOOL, drv.CLASS_TECH_ARM, drv.CLASS_TECH_RESOURCE, drv.CLASS_OK, drv.CLASS_FAIL
        self.assertEqual(drv.resolve_arm([res(A), res(A, att=2)])["class"], F)
        for seq in ((R, A), (A, R), (R, R)):
            fin = drv.resolve_arm([res(seq[0]), res(seq[1], att=2)])
            self.assertTrue(drv.is_tech(fin["class"]), seq)
            self.assertEqual(fin["next_action"], "CLOSED_TECH_HOLD")
        self.assertTrue(drv.is_tech(drv.resolve_arm([res(A, "x"), res(A, "y", att=2)])["class"]))
        self.assertTrue(drv.is_tech(drv.resolve_arm([res(A, env="A"), res(A, env="B", att=2)])["class"]),
                        "different environments never make a repeat FAIL (R3VC-P201)")
        third = drv.resolve_arm([res(A), res(R, att=2), res(O, att=3)])
        self.assertEqual(third["class"], T)
        self.assertIn("ATTEMPT_LIMIT", " ".join(third["tech_reasons"]))
        self.assertEqual(drv.resolve_arm([res(O), res(O, att=2)])["class"], T, "rerun without a TECH first = protocol")
        self.assertEqual(drv.resolve_arm([res(T), res(O, att=2)])["class"], T, "TECH-tool needs a new pin")
        self.assertEqual(drv.resolve_arm([res(T, pin="P"), res(O, att=2, pin="Q")])["class"], O)
        single = drv.resolve_arm([res(R)])
        self.assertEqual(single["next_action"], "RERUN_ONCE")
        self.assertEqual(drv.resolve_arm([res(T)])["next_action"], "FIX_TOOL_NEW_PIN")
        self.assertEqual(drv.resolve_arm([res(O)])["class"], O)
        # environment change counts in the same pin: refused once any arm already has two attempts
        specs = drv.arm_specs()
        one = {sp["arm_id"]: [{"attempt": 1, "receipt": None, "run_record": {"input_pin": "P"}}] for sp in specs}
        self.assertIs(drv.plan_env_change_rerun(one, pin="P")["allowed"], True)
        two = copy.deepcopy(one)
        two[specs[0]["arm_id"]].append({"attempt": 2, "receipt": None, "run_record": {"input_pin": "P"}})
        self.assertIs(drv.plan_env_change_rerun(two, pin="P")["allowed"], False)


def _fake_core_factory(*, nan_field=None, nan_value=float("nan"), dwell_jn=None, dwell_xy_offset=0.0, release_v_nan=False,
                       kp_cur=None, ke_finite_mismatch=False, dwell_jbn_huge=False):
    """Build a stand-in for the locked core whose frames sit at the lines r2's frozen observers look at (1364, 1555).

    Drives the frozen r2 post-loop code paths (L581/L215, L593, L594, L595/L347, L611, L612, L517, L626) with
    controlled inputs.  Test-only; never used by the tool."""
    lines = [""] * 1600
    lines[0] = "def _run_multifield_7disk_core(engine, **kw):"
    lines[1] = "    import numpy as np"
    lines[2] = "    e_scale = 7.0 * cm.U_REF"
    lines[3] = "    g = 300"
    lines[4] = "    h = 1.0 / float(g)"
    lines[5] = "    se_ids = np.repeat(np.arange(7), 2)"
    lines[6] = "    vol = np.full(14, 1e-4)"
    lines[7] = "    v = np.zeros((14, 2))"
    lines[8] = "    affine = np.zeros((14, 2, 2))"
    lines[9] = "    active_disk_ids = list(range(7))"
    lines[10] = "    kp_cur = KP_CUR"
    lines[11] = "    if RELEASE_V_NAN: v[0, 0] = float('nan')"
    lines[12] = "    if KE_MISMATCH: v[:, 0] = 0.01"
    lines[13] = "    xy_b = np.array([[0.5, 0.2], [0.51, 0.2]])"
    lines[14] = "    mass_b = np.array([1.0, 1.0])"
    lines[15] = "    gv_b = np.zeros((2, 2))"
    lines[16] = "    for pname, ph_step, n_ph in BLADE_CALLS:"
    lines[1363] = "        jb = pilot.project_top_blade_unilateral(xy_b, mass_b, gv_b, 0.9, 0.0, 0.0, 1e-4, g, mu=0.5)"
    lines[1364] = "    if DWELL_JN is not None:"
    lines[1365] = "        pname = 'DWELL'; n_ph = 4; ph_step = 4; d_orig = 3"
    lines[1366] = "        node = np.array([151 * (g + 1) + 66, 152 * (g + 1) + 66])"
    lines[1367] = "        fm_d = np.array([True, True])"
    lines[1368] = "        xy = np.column_stack(np.divmod(node, g + 1)) / float(g) + DWELL_XY_OFFSET"
    lines[1369] = "        jn_d = np.array(DWELL_JN, dtype=float)"
    lines[1554] = "        lc = cm.compute_lc_jn(xy[fm_d], jn_d, np.array([0.5, 0.22]), cm.R_AM)"
    lines[1555] = "    return s3b._sanitize_json(dict(RESULT, ke_release_start_cluster=kp_cur))"
    src = "\n".join(lines) + "\n"
    result = {"status": "COMPLETE", "steps_done": 10, "u_el_release_start_per_disk": [0.1] * 7, "L_c_theta_total": 0.05,
              "L_c_jn_per_disk": [0.01] * 7, "L_c_jn_total": 0.07, "ledger_summary": {"e_scale": 7.0 * cm.U_REF}}
    if nan_field is not None:
        if isinstance(result[nan_field], list):
            vals = list(result[nan_field])
            vals[1] = nan_value
            result[nan_field] = vals
        else:
            result[nan_field] = nan_value
    blade_calls = [("RELEASE", 1, 5)]
    if dwell_jbn_huge:
        blade_calls = [("DWELL", 4, 4), ("DWELL", 4, 4)]
    ns = {"cm": cm, "s3b": s3b, "pilot": s3b.pilot, "RESULT": result, "KP_CUR": 0.0 if kp_cur is None else kp_cur,
          "RELEASE_V_NAN": release_v_nan, "KE_MISMATCH": ke_finite_mismatch, "DWELL_JN": dwell_jn,
          "DWELL_XY_OFFSET": dwell_xy_offset, "BLADE_CALLS": blade_calls}
    exec(compile(src, "<r3_test_fake_core>", "exec"), ns)  # noqa: S102 - test-only stand-in
    return ns["_run_multifield_7disk_core"]


class TestR3V04PostLoop(unittest.TestCase):
    """R3VA-P101 / R3A-101 (four branches) + R3VC-P302: the frozen r2 post-loop exceptions and the KE flag."""

    def _run(self, fake, *, blade=None, attempt=1):
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        eng = mock.Mock()
        eng.solver.model.E = cm.E_MOD
        patches = [mock.patch.object(s3b, "_run_multifield_7disk_core", fake)]
        if blade is not None:
            patches.append(mock.patch.object(s3b.pilot, "project_top_blade_unilateral", blade))
        with contextlib.ExitStack() as st:
            for p in patches:
                st.enter_context(p)
            rec = drv.run_r3_arm(eng, spec, attempt=attempt)
        return drv, rec

    def _classify(self, drv, rec, att=1):
        rr = drv.build_run_record(rec["arm_id"], attempt=att, cause="EXCEPTION" if rec["exception"] else "NORMAL",
                                  env_key=drv.env_key(rec["env"]), input_pin=drv.code_pin())
        return drv.classify_attempt(rec, rr, None, check_identity=False)

    @_with_complete_env
    def test_23_r2_postloop_branches_are_tech_arm_and_repeat_is_fail(self) -> None:
        for field, line in (("u_el_release_start_per_disk", 593), ("L_c_theta_total", 594), ("L_c_jn_per_disk", 611),
                            ("L_c_jn_total", 612)):
            idents = []
            for att in (1, 2):
                drv, rec = self._run(_fake_core_factory(nan_field=field), attempt=att)
                ex = rec["exception"]
                self.assertEqual((ex["type"], ex["first_repo_module"], ex["first_repo_line"], ex["timing"]),
                                 ("TypeError", "scripts/coating_mpm_stage3b_r2.py", line, "POST_LOOP"), field)
                self.assertIs(ex["derived_from_nonfinite"], True)
                self.assertTrue(any(r["path"].startswith(field) and r["site"] == "core_return" for r in rec["nonfinite_records"]))
                res = self._classify(drv, rec, att)
                self.assertEqual(res["class"], drv.CLASS_TECH_ARM, (field, res))
                idents.append(res)
            self.assertEqual(drv.resolve_arm(idents)["class"], drv.CLASS_FAIL, field)
        # DWELL-end jn with a NaN -> r2 L581 -> L271 -> L215 ValueError (non-finite jn)
        drv, rec = self._run(_fake_core_factory(dwell_jn=[0.01, float("nan")]))
        ex = rec["exception"]
        self.assertEqual((ex["type"], ex["first_repo_line"], ex["timing"]), ("ValueError", 215, "POST_LOOP"))
        self.assertIn("non-finite jn", ex["message"])
        self.assertTrue(any(p["fn"] == "compute_lc_jn_corrected_lattice" and p["nonfinite"] for p in rec["postloop_inputs"]))
        self.assertEqual(self._classify(drv, rec)["class"], drv.CLASS_TECH_ARM)
        # RELEASE first-step disk KE NaN -> L517 False, then L595 -> L347 ValueError
        drv, rec = self._run(_fake_core_factory(release_v_nan=True))
        ex = rec["exception"]
        self.assertEqual((ex["type"], ex["first_repo_line"]), ("ValueError", 347))
        self.assertTrue(any(p["fn"] == "compute_pinched_subset_and_lambdas" and p["nonfinite"] for p in rec["postloop_inputs"]))
        self.assertEqual(self._classify(drv, rec)["class"], drv.CLASS_TECH_ARM)
        # finite-input post-loop exception (off-lattice DWELL coordinate) -> TECH-tool
        drv, rec = self._run(_fake_core_factory(dwell_jn=[0.01, 0.02], dwell_xy_offset=1e-6))
        ex = rec["exception"]
        self.assertEqual((ex["type"], ex["first_repo_module"], ex["timing"]), ("ValueError", "scripts/coating_mpm_stage3b_r2.py", "POST_LOOP"))
        self.assertIs(ex["derived_from_nonfinite"], False)
        self.assertEqual(self._classify(drv, rec)["class"], drv.CLASS_TECH_TOOL)

    def test_24_ke_flag_operands_decide_arm_versus_tool(self) -> None:
        drv, rec = self._run(_fake_core_factory(kp_cur=float("nan")))
        self.assertIsNone(rec["exception"])
        self.assertIs(rec["core_result_raw"]["ke_release_start_sum_consistent"], False)
        self.assertTrue(any(r["path"] == "ke_release_start_cluster" for r in rec["nonfinite_records"]))
        self.assertTrue(drv.ke_flag_operands_nonfinite(rec))
        drv, rec2 = self._run(_fake_core_factory(kp_cur=1.0, ke_finite_mismatch=True))
        self.assertIs(rec2["core_result_raw"]["ke_release_start_sum_consistent"], False)
        self.assertFalse(drv.ke_flag_operands_nonfinite(rec2))
        # classification on registered-form receipts: False with finite operands = TECH-tool, with a non-finite one = TECH-arm
        res_f = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("ke_release_start_sum_consistent", False)))
        self.assertEqual(res_f["class"], drv.CLASS_TECH_TOOL, res_f)
        self.assertIn("KE_FLAG_FALSE_FINITE_OPERANDS", res_f["tech_reasons"])

        def ke_nan(c):
            c["ke_release_start_sum_consistent"] = False
            c["ke_release_start_cluster"] = float("nan")

        res_n = classify(drv, "R7", make_receipt(drv, "R7", core_mut=ke_nan))
        self.assertEqual(res_n["class"], drv.CLASS_TECH_ARM, res_n)
        self.assertNotIn("KE_FLAG_FALSE_FINITE_OPERANDS", res_n["tech_reasons"])

    def test_25_fsum_overflow_in_frozen_postloop_is_tech_tool(self) -> None:
        """R3WA-P302: frozen r2 L626 math.fsum raises OverflowError on huge finite values -> finite input -> TECH-tool."""
        real_blade = s3b.pilot.project_top_blade_unilateral

        def huge(*a, **k):
            real_blade(*a, **k)
            return 1e308, 0.0

        drv, rec = self._run(_fake_core_factory(dwell_jbn_huge=True), blade=huge)
        ex = rec["exception"]
        self.assertEqual((ex["type"], ex["first_repo_module"], ex["first_repo_line"], ex["timing"]),
                         ("OverflowError", "scripts/coating_mpm_stage3b_r2.py", 626, "POST_LOOP"))
        self.assertIs(ex["derived_from_nonfinite"], False)
        self.assertEqual(self._classify(drv, rec)["class"], drv.CLASS_TECH_TOOL)
        total, why = drv.safe_fsum([1e308, 1e308])
        self.assertIsNone(total)
        self.assertEqual(why, "OVERFLOW")

    def test_26_finite_exit_plus_same_step_nan_w_is_tech_arm(self) -> None:
        """R3VC-P302: a finite-coordinate PINCH exit with a non-finite w_blade at the same step is TECH-arm first.
        v2.2 (N1): the honest form = the K_after NaN that makes w_blade NaN, with the null sums it leaves."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        mut = early_stop_mut(drv, spec, "DOMAIN_EXIT_PINCH", 500, {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
        rec = make_receipt(drv, "R7", core_mut=lambda c: (mut(c), null_blade_sums(c)),
                           extra_records=chain_step("K_after", "PINCH", 500, 500))
        res = classify(drv, "R7", rec)
        self.assertEqual(res["class"], drv.CLASS_TECH_ARM, res)


class TestR3V04ObserverAndCauses(unittest.TestCase):
    """R3VC-P202 + R3WA-P301: MemoryError first, wrapped lock-check causes kept, real vs extra calls."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def _smoke(self, n=5):
        drv = _drv()
        dt = 0.5 * cm.dt_cfl(12)
        return drv, drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", n, dt, 0.0, -cm.V_B)],
                                  y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)

    def _flaky_grid_ke(self, exc_type):
        real = cm.grid_ke
        state = {"n": 0}

        def flaky(mass, gv):
            caller = sys._getframe(1)
            if caller.f_code.co_filename.endswith("coating_mpm_stage3b0_r3.py") and state["n"] == 0:
                state["n"] += 1
                raise exc_type("synthetic")
            return real(mass, gv)
        return flaky

    def test_27_extra_call_memory_error_is_resource_arithmetic_is_tool(self) -> None:
        drv = _drv()
        with mock.patch.object(cm, "grid_ke", self._flaky_grid_ke(MemoryError)):
            _d, rec = self._smoke()
        obs = rec["observer"]
        self.assertEqual((obs["memory_errors"], obs["internal_errors"]), (1, 0))
        res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
        self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res)
        with mock.patch.object(cm, "grid_ke", self._flaky_grid_ke(ArithmeticError)):
            _d, rec2 = self._smoke()
        self.assertEqual((rec2["observer"]["memory_errors"], rec2["observer"]["internal_errors"]), (0, 1))
        self.assertEqual(drv.classify_attempt(rec2, None, None, check_identity=False, run_record_required=False)["class"],
                         drv.CLASS_TECH_TOOL)
        # counts: real projection calls vs extra observation calls (two grid KE reads per call)
        _d, rec3 = self._smoke(4)
        self.assertEqual((rec3["observer"]["real_projection_calls"], rec3["observer"]["extra_observation_calls"]), (4, 8))

    def test_28_real_projection_error_propagates_as_tech_arm(self) -> None:
        drv = _drv()
        real = s3b.pilot.project_top_blade_unilateral
        state = {"n": 0}

        def broken(xy, *a, **k):
            state["n"] += 1
            if state["n"] == 3:
                return real(None, *a, **k)
            return real(xy, *a, **k)

        with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", broken):
            _d, rec = self._smoke()
        self.assertIs(s3b.pilot.project_top_blade_unilateral, real)
        ex = rec["exception"]
        self.assertEqual(ex["first_repo_module"], "scripts/coating_mpm_impact_pilot.py")
        self.assertEqual(ex["timing"], "IN_STEP")
        self.assertEqual(drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)["class"],
                         drv.CLASS_TECH_ARM)

    def test_29_lock_check_wrapped_cause_is_kept(self) -> None:
        drv = _drv()
        orig_lock = r2._verify_locked_upstream_hashes

        class _BadHash:
            def __init__(self, exc_type):
                # raised from unittest.mock frames (outside the repository), like the real hashlib call would be
                self.sha256 = mock.Mock(side_effect=exc_type("synthetic lock-check failure"))

        for exc_type, want in ((MemoryError, drv.CLASS_TECH_RESOURCE), (ValueError, drv.CLASS_TECH_TOOL)):
            with mock.patch.object(r2, "hashlib", _BadHash(exc_type)):
                _d, rec = self._smoke()
            ex = rec["exception"]
            self.assertEqual(ex["type"], "RuntimeError")
            self.assertIsNone(ex.get("python_cause_type"), "frozen r2 L403 keeps neither __cause__ nor __context__")
            wc = ex["wrapped_cause"]
            self.assertEqual(wc["type"], exc_type.__name__)
            self.assertEqual(wc["first_repo_module"], "scripts/coating_mpm_stage3b_r2.py")
            self.assertIsInstance(wc["first_repo_line"], int)
            self.assertEqual(ex["timing"], "PRE_STEP")
            self.assertEqual(drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)["class"], want)
        self.assertIs(r2._verify_locked_upstream_hashes, orig_lock, "read-only wrapper restored")


class TestR3V04Loads(unittest.TestCase):
    def test_30_pinch_nan_loads_are_derived_not_fail_or_tool(self) -> None:
        """R3VA-P201 + R3WC-P201."""
        drv = _drv()
        o1 = s2c._exact_pinch_window_stats([0.1] * 3, [0.1, float("nan"), 0.2], 0.15)
        o2 = s2c._exact_pinch_window_stats([0.1] * 5, [0.1, 0.1, 0.1, 0.1, float("nan")], 0.15)
        self.assertEqual(o1["max_p_blade_window_mean_over_sy"], -1.0)
        self.assertEqual(o2["max_p_blade_window_mean_over_sy"], 0.10000000000000005)
        self.assertTrue(math.isnan(o1["p_blade_pinch_tail_mean_over_sy"]) and math.isnan(o2["p_blade_pinch_tail_mean_over_sy"]))
        for pbar in (-1.0, 0.10000000000000005):
            def mut(c, p=pbar):
                c.update(P_bar_W=p, P_bar_W_half=p, P_bar_W_double=p, I_pinch=float("nan"))
                null_blade_sums(c)   # v2.2 (N1): the j_bn NaN also makes W_b and w_blade NaN (chain + null sums)
            rec = make_receipt(drv, "R7", core_mut=mut,
                               obs_mut=lambda o, p=pbar: o["loads_observed"].update(P_bar_W=p, P_bar_W_half=p, P_bar_W_double=p,
                                                                                    I_pinch=float("nan")),
                               extra_records=chain_step("j_bn", "PINCH", 2, 2))
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_ARM, (pbar, res))
            self.assertEqual(res["fail_reasons"], [], "P_bar_W from a PINCH load NaN is not a finite nonzero-pinch FAIL")
            self.assertEqual(res["tech_reasons_tool"], [])
        # K_after NaN does not touch the loads: they are still compared, so a 1-ULP stored P_bar_W edit is TECH-tool
        k_nan = null_blade_sums   # v2.2 (N1): cum_D_c too (cum_D_c -= w_proj)
        rec_k = make_receipt(drv, "R7", core_mut=k_nan, rows=[],
                             obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
                             extra_records=[nf_step("K_after", "PINCH", 2, 2), nf_step("w_blade", "PINCH", 2, 2)])
        self.assertEqual(classify(drv, "R7", rec_k)["class"], drv.CLASS_TECH_ARM)
        rec_k["core_result_raw"]["P_bar_W"] = math.nextafter(rec_k["core_result_raw"]["P_bar_W"], 1.0)
        res_k = classify(drv, "R7", rec_k)
        self.assertEqual(res_k["class"], drv.CLASS_TECH_TOOL, res_k)
        self.assertTrue(any("P_bar_W_bit_equal" in r for r in res_k["tech_reasons"]))
        # a NaN normal impulse updates neither the positive count nor the maximum (steps still counted)
        obs = drv.R3Observer([("PINCH", 5, 0.1, 0.0, -cm.V_B)], sigma_y=cm.SIGMA_Y)
        obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
        for k, jbn in enumerate((1e-7, float("nan"), 2e-7, 3e-7, 4e-7), start=1):
            obs.real_calls = k
            obs.on_step((jbn, 0.0), 0.0, 0.0, np.ones(3), 0.0, -cm.V_B, 0.1)
        st = obs.per_phase["PINCH"]
        self.assertEqual((st["calls"], st["n_jbn_positive"], st["max_jbn"]), (5, 4, 4e-7))
        self.assertTrue(any(r["path"] == "j_bn" and r["step"] == 2 for r in obs.nonfinite_records))

    def test_31_sanitize_records_at_depth_zero_only(self) -> None:
        """R3VA-P301: the frozen sanitizer recurses through its module name; one NaN = one record."""
        drv = _drv()
        recd = drv.SanitizeRecorder()
        wrapped = recd.wrap(s3b._sanitize_json)
        with mock.patch.object(s3b, "_sanitize_json", wrapped):
            out = s3b._sanitize_json({"a": [float("nan")], "b": {"c": float("inf"), "d": [1.0, float("-inf")]}})
        self.assertEqual(out, {"a": [None], "b": {"c": None, "d": [1.0, None]}})
        self.assertEqual(sorted((r["path"], r["kind"]) for r in recd.records),
                         [("a[0]", "nan"), ("b.c", "+inf"), ("b.d[1]", "-inf")])
        naive = {"n": 0}
        real = s3b._sanitize_json

        def naive_wrap(obj):
            def count(v):
                if isinstance(v, float) and not math.isfinite(v):
                    naive["n"] += 1
                elif isinstance(v, dict):
                    for x in v.values():
                        count(x)
                elif isinstance(v, list):
                    for x in v:
                        count(x)
            count(obj)
            return real(obj)

        with mock.patch.object(s3b, "_sanitize_json", naive_wrap):
            s3b._sanitize_json({"a": [float("nan")]})
        self.assertEqual(naive["n"], 3, "naive wrapper triple-counts (the reason for depth 0)")
        self.assertIs(s3b._sanitize_json, real)

    def test_32_gc1_overlay_null_and_reason_outputs(self) -> None:
        """R3A-204 / R3VA-P302 / R3WA-P302 (GC-1 unit) + section 6-3."""
        drv = _drv()
        ov = drv.gc1_overlay
        self.assertIs(ov({"ga_ok": True, "sat_ok": False, "ord_ok": True, "R": None}, 1.677)["pass"], True)
        self.assertIs(ov({"ga_ok": True, "sat_ok": False, "ord_ok": True, "R": None}, 1.677, r_max=4.108)["pass"], False)
        self.assertIs(ov({"ga_ok": True, "sat_ok": True, "ord_ok": False, "R": None}, 1.677)["pass"], True)
        self.assertIs(ov({"ga_ok": True, "sat_ok": False, "ord_ok": False, "R": None}, 1.677)["pass"], False)
        for x, sat in (((1.01, 1.0, 1.0), True), ((1.03, 1.0, 1.0), False)):
            g = r2._eval_gc1_scale_invariant(*x)
            self.assertIsNone(g["R"])
            self.assertIs(g["ord_ok"], False)
            self.assertIs(g["sat_ok"], sat)
            lad = drv.eval_ladder(*x, r_min=1.677)
            self.assertIs(lad["computable"], True)
            self.assertIs(lad["pass"], sat, x)
            self.assertIsNone(lad.get("tech_class"))
        reason_only = drv.eval_ladder(0.0, 0.0, 0.0, r_min=1.677)
        self.assertIs(reason_only["computable"], False)
        self.assertEqual(reason_only["reason"], "ZERO_OR_NONFINITE_SCALE")
        with mock.patch.object(r2, "_eval_gc1_scale_invariant", side_effect=AssertionError("must not be called")):
            nfl = drv.eval_ladder(float("nan"), 0.5, 0.5, r_min=1.677)
        self.assertEqual(nfl["tech_class"], drv.CLASS_TECH_ARM)
        self.assertEqual(r2._rel_pair_strict(float("nan"), 0.0)["reason"], "ZERO_DENOMINATOR")
        self.assertEqual(drv.eval_time_pair(float("nan"), 0.0)["tech_class"], drv.CLASS_TECH_ARM)
        zp = drv.eval_time_pair(0.5, 0.0)
        self.assertIs(zp["pass"], False)
        self.assertEqual(zp["reason"], "ZERO_DENOMINATOR")
        self.assertIsNone(zp.get("tech_class"))
        # x = 0.50, 0.49, 0.48: false on 24 -> 36 -> 48c (R_min 1.677), true on 18 -> 24 -> 36c (R_min 0.843)
        self.assertIs(drv.eval_ladder(0.50, 0.49, 0.48, r_min=1.677)["pass"], False)
        self.assertIs(drv.eval_ladder(0.50, 0.49, 0.48, r_min=0.843)["pass"], True)
        self.assertEqual(drv.R_MIN, {"P_bar_W": 1.677, "P_dwell": 0.843})
        # overlay = request section 4 formula
        rng = np.random.default_rng(7)
        cases = [(1.10332, 1.03332, 1.0), (0.5494049977639727, 0.4900950242573405, 0.4815914971190466)]
        cases += [tuple(float(v) for v in rng.uniform(0.3, 0.7, 3)) for _ in range(200)]
        for x in cases:
            g = r2._eval_gc1_scale_invariant(*x)
            f2 = bool(g["ga_ok"] and (g["sat_ok"] or (g["ord_ok"] and (g["R"] is None or g["R"] >= 1.677))))
            self.assertIs(drv.eval_ladder(*x, r_min=1.677)["pass"], f2, x)
        # registration section 8-5 counterexamples (time error flips GC-1 both ways): A -> true, B -> false
        for seq, amp, pw, want in (((0.500, 0.489, 0.478), 0.06, 3, True), ((0.625, 0.583333, 0.5625), -0.06, 2, False)):
            half = [seq[i] + amp * ((36 / c) * 0.5) ** pw for i, c in enumerate((24, 36, 48))]
            self.assertIs(drv.eval_ladder(*half, r_min=1.677)["pass"], want)


class TestR3Suite(unittest.TestCase):
    def _s202_suite(self, drv, override=None):
        vals = s202_values()
        for tag, upd in (override or {}).items():
            vals[tag].update(upd)
        recs = {tag: make_receipt(drv, tag, vals=vals[tag]) for tag in TAGS}
        return drv.evaluate_r3(suite_input(drv, recs))

    def test_33_s202_cells_reproduce_section_5_0_and_hypothetical_table(self) -> None:
        drv = _drv()
        summ = self._s202_suite(drv)
        self.assertEqual(summ["verdict"], drv.VERDICT_PASS, summ.get("reasons"))
        rows = {r["id"]: r for r in summ["hypothetical_table"]}
        want_local = {"S1": False, "S2": False, "S3": False, "S4": True, "S5": False, "S6": False, "S7": False, "S8": False,
                      "S9": False, "S10": True, "L1": True, "L2": True, "L3": True}
        for k, v in want_local.items():
            self.assertIs(rows[k]["local"], v, (k, rows[k]))
            self.assertEqual(rows[k]["full"], drv.VERDICT_PASS if v else drv.VERDICT_HOLD, (k, rows[k]))
        vals = {k: rows[k]["local_value"] for k in rows}
        self.assertAlmostEqual(vals["S1"]["rel_diff"], 0.0632, delta=5e-5)
        self.assertAlmostEqual(vals["S2"]["d2_rel"], 0.0378, delta=5e-5)
        self.assertAlmostEqual(vals["S2"]["R"], 0.20, delta=5e-3)
        self.assertAlmostEqual(vals["S8"]["d2_rel"], 0.1210, delta=5e-5)
        self.assertAlmostEqual(vals["S10"]["d2_rel"], 0.0177, delta=5e-5)
        s9 = vals["S9"]["pairs"]
        self.assertEqual(len(s9), 4, "S9 = two quantities x two seed pairs, each reported")
        rel = {(p["quantity"], p["other_seed"]): p["rel_diff"] for p in s9}
        self.assertEqual(rel[("P_bar_W", 202)], 0.0)
        self.assertAlmostEqual(rel[("P_bar_W", 101)], 0.1237, delta=5e-5)
        self.assertAlmostEqual(rel[("P_dwell", 101)], 0.3084, delta=5e-5)
        gl = summ["details"]["C"]["ladders"]["P_bar_W"]
        self.assertAlmostEqual(gl["d1_rel"], 0.1232, delta=5e-5)
        self.assertAlmostEqual(gl["d2_rel"], 0.0177, delta=5e-5)
        self.assertAlmostEqual(gl["R"], 6.97, delta=5e-3)
        # S9 with a zero s404 denominator = not computable (the nonzero-pinch main verdict is FAIL then)
        vals0 = s202_values()
        vals0["R3"].update(P_bar_W=0.0, P_bar_W_half=0.0, P_bar_W_double=0.0, I_pinch=0.0)

        def zero_pinch(c):
            c["blade_projection_diag"]["PINCH"].update(n_jbn_positive=0, max_jbn=0.0)

        recs0 = {tag: make_receipt(drv, tag, vals=vals0[tag], core_mut=zero_pinch if tag == "R3" else None) for tag in TAGS}
        summ0 = drv.evaluate_r3(suite_input(drv, recs0))
        self.assertEqual(summ0["verdict"], drv.VERDICT_HOLD)
        self.assertIn("GATE_FAIL_C", summ0["reasons"])
        rows0 = {r["id"]: r for r in summ0["hypothetical_table"]}
        self.assertEqual(rows0["S9"]["local"], "NOT_COMPUTABLE")
        self.assertIn("ZERO_DENOMINATOR", rows0["S9"]["reason"])

    def test_34_priority_tech_output_and_no_leak(self) -> None:
        drv = _drv()
        vals = s202_values()
        recs = {tag: make_receipt(drv, tag, vals=vals[tag]) for tag in TAGS}
        tl = copy.deepcopy(recs["R9"])
        tl["status"] = "TIME_LIMIT"
        tl["core_result_raw"]["status"] = "TIME_LIMIT"
        tl["core_result_raw"]["pinch_dwell_completed"] = False
        inp = suite_input(drv, {**recs, "R9": tl}, {"R9": run_record(drv, "R9", cause="TIME_LIMIT")})
        summ = drv.evaluate_r3(inp)
        self.assertEqual(summ["verdict"], drv.VERDICT_TECH)
        self.assertIn("TECH_RESOURCE", summ["reasons"])
        self.assertEqual(list(_floats(summ)), [], "TECH output carries no comparison numbers (SELF-240)")
        for key in ("hypothetical_table", "report_only", "details"):
            self.assertNotIn(key, summ)
        self.assertTrue(all(isinstance(a["receipt_sha256"], str) for a in summ["arms"].values()))
        blob = json.dumps(summ)
        self.assertNotIn(repr(vals["R3"]["P_bar_W"]), blob)
        # TECH beats HOLD: add a FAIL elsewhere
        bad = make_receipt(drv, "R1", vals={**vals["R1"], "P_dwell": 0.0})
        summ2 = drv.evaluate_r3(suite_input(drv, {**recs, "R9": tl, "R1": bad}, {"R9": run_record(drv, "R9", cause="TIME_LIMIT")}))
        self.assertEqual(summ2["verdict"], drv.VERDICT_TECH)
        summ3 = drv.evaluate_r3(suite_input(drv, {**recs, "R1": bad}))
        self.assertEqual(summ3["verdict"], drv.VERDICT_HOLD)
        self.assertIn("GATE_FAIL_C", summ3["reasons"])
        # report-only cells and the hypothetical table never feed the verdict
        base = drv.evaluate_r3(suite_input(drv, recs))
        with mock.patch.object(drv, "hypothetical_table", side_effect=RuntimeError("boom")), \
                mock.patch.object(drv, "report_only_cells", return_value={"garbage": True}):
            again = drv.evaluate_r3(suite_input(drv, recs))
        self.assertEqual((again["verdict"], again["gates"]), (base["verdict"], base["gates"]))
        self.assertEqual(again["hypothetical_table_error"], "RuntimeError")

    def test_35_summary_is_overwritten_atomically(self) -> None:
        drv = _drv()
        vals = s202_values()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            for tag in TAGS:
                rec = make_receipt(drv, tag, vals=vals[tag])
                d = out / rec["arm_id"] / "attempt_1"
                d.mkdir(parents=True)
                _tool_write(drv, d, [(drv.RECEIPT_NAME, rec), (drv.RUN_RECORD_NAME, run_record(drv, tag))])
            summ_p = out / drv.SUMMARY_NAME
            drv.make_summary(out, wall_s=1.0)
            self.assertEqual(json.loads(summ_p.read_text(encoding="utf-8"))["verdict"], drv.VERDICT_PASS)
            with mock.patch.object(drv, "evaluate_r3", side_effect=RuntimeError("crash")):
                with self.assertRaises(RuntimeError):
                    drv.make_summary(out, wall_s=1.0)
            self.assertFalse(summ_p.exists(), "a stale PASS summary must not survive a failing evaluation")
            bad = make_receipt(drv, "R1", vals={**vals["R1"], "P_dwell": 0.0})
            _tool_write(drv, out / bad["arm_id"] / "attempt_1", [(drv.RECEIPT_NAME, bad),
                                                                 (drv.RUN_RECORD_NAME, run_record(drv, "R1"))])
            drv.make_summary(out, wall_s=1.0)
            self.assertEqual(json.loads(summ_p.read_text(encoding="utf-8"))["verdict"], drv.VERDICT_HOLD)
            self.assertIs(drv.verify_summary(json.loads(summ_p.read_text(encoding="utf-8")), drv.load_out(out))["pass"], True)

    def test_36_input_rejection(self) -> None:
        drv = _drv()
        r2_raw = _r2_receipt(R2_BASE_ID)
        self.assertEqual(classify(drv, "R7", r2_raw)["class"], drv.CLASS_TECH_TOOL)
        c0_raw = _c0_receipt("C0D_D7_C36_DT36H_S101")
        self.assertEqual(classify(drv, "R8", c0_raw)["class"], drv.CLASS_TECH_TOOL)
        v23 = json.loads((V23_RETURN / "S3B0_C36_MU50_DT36H_S202" / "arm_receipt.json").read_text(encoding="utf-8"))
        self.assertEqual(classify(drv, "R7", v23)["class"], drv.CLASS_TECH_TOOL)
        for seed in (303, 202):
            rec = make_receipt(drv, "R3", core_mut=lambda c, s=seed: c.__setitem__("seed", s))
            self.assertEqual(classify(drv, "R3", rec)["class"], drv.CLASS_TECH_TOOL, seed)
            rec2 = make_receipt(drv, "R3", spec_mut=lambda sp, s=seed: sp.__setitem__("seed", s))
            self.assertEqual(classify(drv, "R3", rec2)["class"], drv.CLASS_TECH_TOOL, seed)
        r4_dt = drv.spec_by_tag()["R4"]["dt"]
        rec3 = make_receipt(drv, "R1", spec_mut=lambda sp: sp.update(dt=r4_dt, dt_hex=r4_dt.hex()))
        self.assertEqual(classify(drv, "R1", rec3)["class"], drv.CLASS_TECH_TOOL)
        rec4 = make_receipt(drv, "R3", core_mut=lambda c: c.update(cells=24, grid=400, h=1.0 / 400.0))
        self.assertEqual(classify(drv, "R3", rec4)["class"], drv.CLASS_TECH_TOOL)
        smoke_like = make_receipt(drv, "R3")
        smoke_like["smoke_test"] = True
        self.assertEqual(classify(drv, "R3", smoke_like)["class"], drv.CLASS_TECH_TOOL)
        other_reg = make_receipt(drv, "R3")
        other_reg["registration"] = REGISTRATION.replace("_v1", "_v2")
        res_reg = classify(drv, "R3", other_reg)
        self.assertEqual(res_reg["class"], drv.CLASS_TECH_TOOL)
        self.assertIn("REGISTRATION", res_reg["tech_reasons"])


class TestR3Replay(unittest.TestCase):
    def test_37_replay_keys_and_record_only(self) -> None:
        drv = _drv()
        env = drv.env_record()
        for k in ("python_version", "numpy_version", "blas_lapack", "blas_core", "blas_core_status", "cpu_model", "os_cpu_count"):
            self.assertIn(k, env)
        key = drv.env_key(env)
        self.assertEqual(set(key), {"python_version", "numpy_version", "blas_name", "blas_version", "blas_core", "cpu_model"})
        for rel, sha in drv.REPLAY_REFS.values():
            self.assertEqual(_sha256(REPO / rel), sha, rel)
        self.assertTrue(drv.REPLAY_REFS["R7"][1].startswith("fffdd0ad"))
        self.assertTrue(drv.REPLAY_REFS["R8"][1].startswith("8024d054"))
        r7 = make_receipt(drv, "R7")
        rep7 = drv.replay_compare("R7", r7)
        self.assertEqual(rep7["mode"], "RECORD_ONLY")
        self.assertIsNone(rep7["tech_class"])
        r8 = make_receipt(drv, "R8")
        rep8 = drv.replay_compare("R8", r8)
        self.assertEqual(rep8["mode"], "RECORD_ONLY")
        full = {"python_version": "3.10.20", "numpy_version": "1.26.4", "blas_name": "openblas64",
                "blas_version": ["0", "3", "23"], "blas_core": "SkylakeX", "cpu_model": "Synthetic CPU"}
        self.assertEqual(drv.replay_mode(full, dict(full)), "TECH_CHECK")
        self.assertEqual(drv.replay_mode(full, dict(full, blas_core=None)), "RECORD_ONLY")
        self.assertEqual(drv.replay_mode(full, dict(full, cpu_model="Other CPU")), "RECORD_ONLY")
        cmp_t = drv.replay_fields_compare({"P_bar_W": 0.5, "x": {"y": [1.0, 2]}}, {"P_bar_W": 0.5, "x": {"y": [1.0, 2]}})
        self.assertEqual(cmp_t["mismatches"], [])
        cmp_f = drv.replay_fields_compare({"P_bar_W": 0.5}, {"P_bar_W": math.nextafter(0.5, 1.0)})
        self.assertEqual(cmp_f["mismatches"], ["P_bar_W"])
        self.assertEqual(drv.replay_classify("TECH_CHECK", cmp_f), drv.CLASS_TECH_TOOL)
        self.assertIsNone(drv.replay_classify("RECORD_ONLY", cmp_f))


def _four_phase_200(cells: int) -> tuple[list, float]:
    dt = 0.5 * cm.dt_cfl(cells)
    full = r2.build_stage3b_r2_phases(dt)
    return [(p[0], 50, p[2], p[3], p[4]) for p in full], dt


def _bit_diff(a, b, path=""):
    out = []
    if isinstance(a, float) and isinstance(b, float):
        if a.hex() != b.hex():
            out.append(path)
    elif isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            out.append(path + ":keys")
        for k in set(a) & set(b):
            out.extend(_bit_diff(a[k], b[k], f"{path}.{k}"))
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(path + ":len")
        for i, (x, y) in enumerate(zip(a, b)):
            out.extend(_bit_diff(x, y, f"{path}[{i}]"))
    elif type(a) is not type(b) or a != b:
        out.append(path)
    return out


class TestR3WrapperBitEqual(unittest.TestCase):
    """PA-P207 / R3A-203: wrapper present vs absent gives bit-identical locked-core results (12c smoke + 18 / 24 /
    36 / 48c x 200 steps split into PINCH / DWELL / RELEASE / HOLD_FREE x 50, blade starting at the cluster top)."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def _check(self, cells: int) -> None:
        drv = _drv()
        phases, dt = _four_phase_200(cells)
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=cells)
        y0 = float(gm["y_top0"])
        spec = {"arm_id": f"SMOKE_PLAIN_C{cells}", "cells": cells, "seed": 202, "mu": 0.5, "w_ad": 0.0,
                "sigma_c": cm.SIGMA_C_DEFAULT, "contact_mode": "legacy_node", "dt_nominal": dt, "limit_s": 7200.0,
                "registration": drv.SMOKE_REGISTRATION, "study_scope": drv.SMOKE_STUDY_SCOPE}
        plain = r2.run_stage3b_r2_cluster_arm(self.engine, spec, custom_phases=phases, y_blade0_override=y0,
                                              y_b_end_snap_override=None)
        wrapped = drv.run_smoke(self.engine, cells=cells, seed=202, phases=phases, y_blade0=y0, y_b_end_snap=None,
                                dt_nominal=dt)
        core = wrapped["core_result_raw"]
        skip = {"elapsed_s", "ms_per_step", "arm_id"}
        diffs = _bit_diff({k: v for k, v in plain.items() if k not in skip}, {k: v for k, v in core.items() if k not in skip})
        self.assertEqual(diffs, [], cells)
        self.assertEqual(wrapped["observer"]["calls_by_phase"], {"PINCH": 50, "DWELL": 50, "RELEASE": 50, "HOLD_FREE": 50})
        self.assertTrue(all(drv.crosscheck(wrapped).values()), drv.crosscheck(wrapped))

    def test_38_wrapper_bit_equal_12c(self) -> None:
        self._check(12)

    @unittest.skipUnless(HEAVY, "heavy grid smoke skipped (S3R3_SKIP_HEAVY=1)")
    def test_39_wrapper_bit_equal_18_24_36_48c(self) -> None:
        for cells in (18, 24, 36, 48):
            self._check(cells)


class TestR3Probe(unittest.TestCase):
    def test_40_prelaunch_rule_formula_only(self) -> None:
        drv = _drv()
        for tag, ms in drv.C0_ARM_MS.items():
            aid = {"D0": "C0D_D0_C18_DT36_S202", "D1": "C0D_D1_C18_DT36H_S202", "D2": "C0D_D2_C24_DT24Q_S202",
                   "D3": "C0D_D3_C36_DT36Q_S202", "D4": "C0D_D4_C48_DT48H_S202", "D5": "C0D_D5_C18_DT36_S101",
                   "D6": "C0D_D6_C24_DT24H_S101", "D7": "C0D_D7_C36_DT36H_S101"}[tag]
            self.assertEqual(float(ms).hex(), float(_c0_receipt(aid)["ms_per_step"]).hex(), tag)
        db = json.loads((C0_RETURN / "c0d_dry_bench.json").read_text(encoding="utf-8"))
        self.assertEqual(drv.C0_PROBE_MS[36], db["probe36"]["ms_per_step"])
        self.assertEqual(drv.C0_PROBE_MS[48], db["probe48"]["ms_per_step"])
        self.assertEqual((drv.PRELAUNCH_SAFETY, drv.ARM_SELF_STOP_H, drv.PROBE_SEED, drv.R3_WORKERS), (1.5, 35.75, 202, 9))
        self.assertEqual(drv.PROBE_ARM_MAP, {"R1": ("D0", "D5"), "R2": ("D6",), "R3": ("D7",), "R4": ("D1",), "R5": ("D2",),
                                             "R6": ("D3",), "R7": ("D7",), "R8": ("D7",), "R9": ("D4",)})
        self.assertNotIn("358.73", Path(REPO / DRIVER_REL).read_text(encoding="utf-8"))

        def probe(cells, ms, **kw):
            d = {"cells": cells, "status": "COMPLETE", "steps_done": 200, "elapsed_s": ms * 0.2, "ms_per_step": ms,
                 "I_pinch": 1e-4, "peak_rss_gb": 0.2 if cells == 36 else 0.3, "observer_consistent": True,
                 "machine": {"cpu_model": "Synthetic CPU", "os_cpu_count": 8}}
            d.update(kw)
            return d

        ok = drv.prelaunch_rule(probe(36, drv.C0_PROBE_MS[36]), probe(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(ok["decision"], "LAUNCH_OK", ok)
        r1 = drv.spec_by_tag()["R1"]
        self.assertGreater(drv.C0_ARM_MS["D5"], drv.C0_ARM_MS["D0"])
        self.assertAlmostEqual(ok["pred_hours"][r1["arm_id"]], drv.C0_ARM_MS["D5"] * r1["planned_steps"] / 3.6e6, delta=1e-9,
                               msg="R1 = the larger of the two C-0 18c nu 1/2 arms")
        self.assertAlmostEqual(ok["pred_hours"]["S3B0R3_C48_MU50_DT48H_S404"], 20.33, delta=0.01)
        self.assertAlmostEqual(ok["pred_hours"]["S3B0R3_C36_MU50_DT36Q_S404"], 16.81, delta=0.01)
        self.assertAlmostEqual(ok["pred_hours"]["S3B0R3_C36_MU50_DT36H_S404"], 9.31, delta=0.01)
        # v0.2 example ms are rejected by the formula (R3P-203)
        r9 = drv.prelaunch_rule(probe(36, drv.C0_PROBE_MS[36]), probe(48, 532.0), workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(r9["decision"], "LAUNCH_BLOCKED")
        self.assertAlmostEqual(1.5 * r9["pred_hours"]["S3B0R3_C48_MU50_DT48H_S404"], 35.750858, delta=5e-6)
        r6 = drv.prelaunch_rule(probe(36, 356.6), probe(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(r6["decision"], "LAUNCH_BLOCKED")
        self.assertAlmostEqual(1.5 * r6["pred_hours"]["S3B0R3_C36_MU50_DT36Q_S404"], 35.752016, delta=5e-6)
        r3 = drv.prelaunch_rule(probe(36, 644.0), probe(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertAlmostEqual(1.5 * r3["pred_hours"]["S3B0R3_C36_MU50_DT36H_S404"], 35.750519, delta=5e-6)
        self.assertGreater(1.5 * r3["pred_hours"]["S3B0R3_C36_MU50_DT36H_S202"], 35.75)
        just = drv.prelaunch_rule(probe(36, drv.C0_PROBE_MS[36]), probe(48, 531.98), workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(just["decision"], "LAUNCH_OK")
        mem = drv.prelaunch_rule(probe(36, drv.C0_PROBE_MS[36], peak_rss_gb=3.0), probe(48, drv.C0_PROBE_MS[48], peak_rss_gb=3.0),
                                 workers=9, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(mem["decision"], "LAUNCH_BLOCKED")
        self.assertIn("MEMORY", mem["reason"])
        for bad in (probe(48, 500.0, observer_consistent=False), probe(48, 500.0, machine=None), probe(48, 500.0, status="TIME_LIMIT"),
                    probe(48, 500.0, steps_done=199), probe(48, float("nan")), probe(48, 500.0, I_pinch=0.0)):
            self.assertEqual(drv.prelaunch_rule(probe(36, 250.0), bad, workers=9, slurm_mem_gb=32.0, steps=200)["decision"], "FAIL")
        self.assertEqual(drv.prelaunch_rule(probe(24, 250.0), probe(48, 500.0), workers=9, slurm_mem_gb=32.0, steps=200)["decision"], "FAIL")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "r3_probe.json"
            p.write_text(json.dumps(ok), encoding="utf-8")
            self.assertEqual(drv.read_probe(p), "LAUNCH_OK")
            tam = dict(ok, decision="LAUNCH_BLOCKED")
            p.write_text(json.dumps(tam), encoding="utf-8")
            self.assertEqual(drv.read_probe(p), "FAIL")


def _mkexe(path: Path, body: str) -> None:
    if path.name == "sacct" and "JobID" not in body:
        # v2.9.3 (R3V9C-P101): asked for two columns (-o JobID,State) the real sacct writes the job's number before its state; a
        # stand-in that knows states only is asked for them, and every row gets the number that was asked for
        body = ('case "$*" in *JobID,State*) j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//"); a=$("$0" -n -X -P -j "$j" -o State); r=$?\n'
                '  printf "%s\\n" "$a" | sed "/^$/d; s/^/$j|/"; exit "$r" ;;\nesac\n' + body)
    path.write_text("#" + chr(33) + "/bin/bash\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class _FakeSlurm:
    """Fake sinfo / squeue / sbatch / sacct driven by small control files."""

    def __init__(self, td: Path) -> None:
        self.bin = td / "fakebin"
        self.bin.mkdir()
        self.ctl = td / "ctl"
        self.ctl.mkdir()
        self.sbatch_log = td / "sbatch_calls.log"
        self.sbatch_copy = td / "sbatch_script_copy.txt"
        for name, val in (("rc", "0"), ("same_name", ""), ("qos", "cpu-60 20"), ("state", "RUNNING"), ("jrc", "0"),
                          ("jerr", ""), ("sacct", "COMPLETED")):   # v2.4: the one-field -P answer (was 'COMPLETED 0:0')
            (self.ctl / name).write_text(val + "\n", encoding="utf-8")
        _mkexe(self.bin / "sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|100/508/0/608"\n')
        _mkexe(
            self.bin / "squeue",
            f'rc=$(cat "{self.ctl}/rc")\n'
            'if [ "$rc" -ne 0 ]; then exit "$rc"; fi\n'
            'case "$*" in\n'
            f'  *"-n "*) cat "{self.ctl}/same_name" | sed "/^$/d"; exit 0 ;;\n'
            f'  *"%q %C"*) cat "{self.ctl}/qos"; exit 0 ;;\n'
            f'  *"-j "*) jrc=$(cat "{self.ctl}/jrc"); if [ "$jrc" -ne 0 ]; then cat "{self.ctl}/jerr" >&2; exit "$jrc"; fi; cat "{self.ctl}/state"; exit 0 ;;\n'
            '  *) exit 0 ;;\n'
            'esac\n',
        )
        # like the real sacct: without -P (parsable) a state longer than the 10-character column is cut to 9 + '+'
        _mkexe(self.bin / "sacct",
               'case "$*" in\n'
               f'  *"-P"*) cat "{self.ctl}/sacct" ;;\n'
               f'  *) awk \'{{s = $1; if (length(s) > 10) s = substr(s, 1, 9) "+"; $1 = s; print}}\' "{self.ctl}/sacct" ;;\n'
               'esac\n')
        n = 999123
        _mkexe(self.bin / "sbatch", f'echo "$*" >> "{self.sbatch_log}"\nfor a in "$@"; do last="$a"; done\n'
                                    f'cat "$last" >> "{self.sbatch_copy}"\necho "{n}"\n')

    def set(self, name: str, val: str) -> None:
        (self.ctl / name).write_text(val + "\n", encoding="utf-8")

    def calls(self) -> int:
        return len(self.sbatch_log.read_text(encoding="utf-8").splitlines()) if self.sbatch_log.exists() else 0


class TestR3Runner(unittest.TestCase):
    def _env(self, td: Path, fake: _FakeSlurm, run_dir: Path, extra: dict | None = None) -> dict:
        e = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
        e["PATH"] = f"{fake.bin}:{e.get('PATH', '')}"
        e["S3R3_RUN_DIR"] = str(run_dir)
        e["S3R3_CODE_DIR"] = str(REPO)
        e["S3R3_PY"] = _key_py()
        if extra:
            e.update(extra)
        return e

    def _sh(self, env: dict, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", str(RUNNER), *args], env=env, capture_output=True, text=True, timeout=1800)

    def test_41_block_sync_md5_and_pins(self) -> None:
        mk = _maker()
        sh_bytes = RUNNER.read_bytes()
        blk = BLOCK.read_text(encoding="utf-8")
        m_body = re.search(r"cat >> .*?<<'" + mk.DELIM + r"'\n(.*?)\n" + mk.DELIM + r"\n", blk, re.S)
        self.assertIsNotNone(m_body)
        self.assertEqual(("#" + chr(33) + "/bin/bash\n" + m_body.group(1) + "\n").encode("utf-8"), sh_bytes)
        self.assertIn(hashlib.md5(sh_bytes).hexdigest(), blk)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(mk.main(["--check"]), 0)
        m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_bytes.decode("utf-8"), re.S)
        pins = {ln.split(None, 1)[1].strip(): ln.split(None, 1)[0] for ln in m_pins.group(1).splitlines() if ln.strip()}
        self.assertEqual(pins, dict(mk.CODE_PINS))
        for rel, h in pins.items():
            self.assertEqual(_sha256(REPO / rel), h, rel)
        self.assertIn(DRIVER_REL, pins)
        self.assertIn("scripts/coating_mpm_stage3b0_c0_diag.py", pins)
        self.assertIn("docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json", pins)
        self.assertFalse(any("/test_" in rel for rel in pins))
        self.assertEqual(BLOCK.read_text(encoding="utf-8").splitlines()[0], "set +H")

    def test_42_code_tgz_complete_neutral_and_reproducible(self) -> None:
        mk = _maker()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            a, b = tdp / "a.tgz", tdp / "b.tgz"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(mk.main(["--make-code-tgz", str(a)]), 0)
                self.assertEqual(mk.main(["--make-code-tgz", str(b)]), 0)
            self.assertEqual(_sha256(a), _sha256(b), "gzip header time fixed (SELF-239)")
            with gzip.open(a, "rb") as gz:
                gz.read(1)
            self.assertEqual(int.from_bytes(a.read_bytes()[4:8], "little"), mk.NEUTRAL_MTIME)
            with tarfile.open(a, "r:gz") as tf:
                names = sorted(m.name for m in tf.getmembers() if m.isfile())
                for m in tf.getmembers():
                    self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""), m.name)
            self.assertEqual(names, sorted(mk.CODE_PINS))
            dest = tdp / "code"
            dest.mkdir()
            with tarfile.open(a, "r:gz") as tf:
                tf.extractall(dest, filter="data")   # explicit filter (R3T-P301; Python 3.12+ warns, 3.14 changes the default)
            p = subprocess.run([_key_py(), "-I", str(dest / DRIVER_REL), "--check"], capture_output=True, text=True,
                               timeout=1800, cwd=str(tdp))
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(json.loads(p.stdout)["status"], "CHECK_R3_OK")

    def test_43_runner_marker_generic_env_and_start_guards(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            decoy = tdp / "other_track"
            decoy.mkdir()
            (decoy / "keep.txt").write_text("other\n", encoding="utf-8")
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir, {"RUN_DIR": str(decoy), "OUT_DIR": str(decoy / "out"), "CODE_ROOT": str(decoy),
                                                 "PY_VENV": "/bin/false", "C0D_RUN_DIR": str(decoy)})
            p = self._sh(env, "check")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("CHECK_OK", p.stdout)
            self.assertIn("ignored", p.stdout)
            self.assertEqual((run_dir / ".s3r3_stage_marker").read_text(encoding="utf-8"), REGISTRATION + "\n")
            self.assertEqual(sorted(x.name for x in decoy.iterdir()), ["keep.txt"])
            other = tdp / "notmine"
            other.mkdir()
            (other / "x.txt").write_text("x\n", encoding="utf-8")
            env2 = self._env(tdp, fake, other)
            self.assertEqual(self._sh(env2, "check").returncode, 2)
            for cmd in ("status", "bundle", "bundle-partial", "probe", "start", "rerun"):
                self.assertEqual(self._sh(env2, cmd).returncode, 2, cmd)
            go = ("start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed")
            self.assertEqual(self._sh(env, "start", "--confirm-first-author-go", "--confirm-dft-notified").returncode, 2)
            self.assertEqual(self._sh(env, *go, "--bogus").returncode, 2)
            p_np = self._sh(env, *go)
            self.assertEqual(p_np.returncode, 2)
            self.assertIn("probe", p_np.stdout)

            def pr(cells, ms):
                return {"cells": cells, "status": "COMPLETE", "steps_done": 200, "elapsed_s": ms * 0.2, "ms_per_step": ms,
                        "I_pinch": 1e-4, "peak_rss_gb": 0.2, "observer_consistent": True,
                        "machine": {"cpu_model": "Synthetic CPU", "os_cpu_count": 8}}
            okp = drv.prelaunch_rule(pr(36, drv.C0_PROBE_MS[36]), pr(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32.0, steps=200)
            (run_dir / drv.PROBE_NAME).write_text(json.dumps(okp), encoding="utf-8")
            (run_dir / ".s3r3_probe_status").write_text("LAUNCH_BLOCKED\n", encoding="utf-8")
            self.assertEqual(self._sh(env, *go).returncode, 2, "marker must match the reproduced probe decision")
            (run_dir / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
            fake.set("same_name", "12345 cpu s3b0r3 x R 1:00 1 n")
            self.assertEqual(self._sh(env, *go).returncode, 2)
            fake.set("same_name", "")
            for bad in ("cpu-60 52", "cpu-60 missing", "cpu-60 -1", "cpu-60"):
                fake.set("qos", bad)
                self.assertEqual(self._sh(env, *go).returncode, 2, bad)
            fake.set("qos", "cpu-60 20")
            for missing in range(3):
                partial = tuple(f for i, f in enumerate(go[1:]) if i != missing)
                self.assertEqual(self._sh(env, "start", *partial).returncode, 2, partial)
            self.assertEqual(fake.calls(), 0)
            p_ok = self._sh(env, *go)
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            self.assertEqual(fake.calls(), 1)
            sb = fake.sbatch_copy.read_text(encoding="utf-8")
            for needle in ("#SBATCH --cpus-per-task=9", "#SBATCH --time=36:00:00", "--limit-s 128700", "--workers 9",
                           "--attempt 1", "--arms all"):
                self.assertIn(needle, sb)
            self.assertNotIn("RUN_DIR", sb)
            self.assertEqual(self._sh(env, *go).returncode, 2, "one launch per folder")
            self.assertEqual(fake.calls(), 1)

    def test_44_status_self_241_and_no_gate_values(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir)
            self.assertEqual(self._sh(env, "check").returncode, 0)
            (run_dir / "jobid.txt").write_text("999123\n", encoding="utf-8")
            out = run_dir / "out"
            vals = s202_values()
            for tag in ("R1", "R2"):
                rec = make_receipt(drv, tag, vals=vals[tag])
                d = out / rec["arm_id"] / "attempt_1"
                d.mkdir(parents=True)
                (d / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
            st = self._sh(env, "status")
            self.assertEqual(st.returncode, 0, st.stdout + st.stderr)
            self.assertIn("state=RUNNING", st.stdout)
            self.assertIn("arms_done=2/9", st.stdout)
            fake.set("jrc", "1")
            fake.set("jerr", "slurm_load_jobs error: Invalid job id specified")
            # v2.4 (R3V23-P106): the honest answer of 'sacct -n -X -P -o State' is one field; the v2.3 fake answer
            # 'COMPLETED 0:0' (two words, read by its first word) is now an unknown state like Codex's 'TIMEOUT OTHER'
            fake.set("sacct", "COMPLETED 0:0")
            st1b = self._sh(env, "status")
            self.assertIn("state=ACCOUNTING_UNKNOWN_STATE", st1b.stdout)
            self.assertFalse((out / "job_accounting.txt").exists())
            fake.set("sacct", "COMPLETED")
            st2 = self._sh(env, "status")
            self.assertIn("state=LEFT_QUEUE_ACCOUNTING_COMPLETED", st2.stdout)
            self.assertIn("squeue_error=Invalid job id specified", st2.stdout)
            self.assertEqual((out / "job_accounting.txt").read_text(encoding="utf-8").split(), ["999123", "COMPLETED"])
            fake.set("sacct", "")
            st3 = self._sh(env, "status")
            self.assertIn("state=SQUEUE_ERROR_RC_1", st3.stdout)
            fake.set("sacct", "OUT_OF_MEMORY")   # v2.4: was 'OUT_OF_MEMORY 0:125' (see above)
            st4 = self._sh(env, "status")
            self.assertIn("state=LEFT_QUEUE_ACCOUNTING_OUT_OF_MEMORY", st4.stdout, "a long state must not be cut (parsable sacct)")
            self.assertEqual((out / "job_accounting.txt").read_text(encoding="utf-8").split(), ["999123", "OUT_OF_MEMORY"])
            for txt in (st.stdout, st1b.stdout, st2.stdout, st3.stdout, st4.stdout):
                self.assertIsNone(re.search(r"\d\.\d{4,}", txt), "status prints no gate values")
                for v in vals["R1"].values():
                    self.assertNotIn(repr(v)[:6], txt)

    def test_45_probe_tiny_real_and_once_per_folder(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir, {"S3R3_PROBE_STEPS": "2"})
            self.assertEqual(self._sh(env, "check").returncode, 0)
            p = self._sh(env, "probe")
            self.assertIn(p.returncode, (0, 2), p.stdout + p.stderr)
            res = json.loads((run_dir / "r3_probe.json").read_text(encoding="utf-8"))
            self.assertEqual(res["steps"], 2)
            self.assertEqual(res["probe_seed"], 202)
            for k in ("probe36", "probe48"):
                self.assertIn("machine", res[k])
                self.assertIn("observer_consistent", res[k])
            marker = (run_dir / ".s3r3_probe_status").read_text(encoding="utf-8").strip()
            self.assertEqual(marker, res["decision"])
            again = self._sh(env, "probe")
            self.assertEqual(again.returncode, 2)
            self.assertIn("once", again.stdout)
            self.assertEqual(fake.calls(), 0)

    def test_46_bundle_full_partial_reproducible(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir)
            self.assertEqual(self._sh(env, "check").returncode, 0)
            out = run_dir / "out"
            vals = s202_values()
            for tag in TAGS:
                rec = make_receipt(drv, tag, vals=vals[tag])
                d = out / rec["arm_id"] / "attempt_1"
                d.mkdir(parents=True)
                _tool_write(drv, d, [(drv.RECEIPT_NAME, rec), (drv.RUN_RECORD_NAME, run_record(drv, tag))])
            drv.make_summary(out, wall_s=1.0)
            (run_dir / "launched.txt").write_text("all\n", encoding="utf-8")
            p = self._sh(env, "bundle")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("BUNDLED file=r3_receipt.tgz class=verified_complete", p.stdout)
            tgz = run_dir / "r3_receipt.tgz"
            first = _sha256(tgz)
            tgz.unlink()
            self.assertEqual(self._sh(env, "bundle").returncode, 0)
            self.assertEqual(_sha256(tgz), first, "same inputs -> same archive bytes")
            with tarfile.open(tgz, "r:gz") as tf:
                names = sorted(m.name for m in tf.getmembers() if m.isfile())
            self.assertIn("SHA256SUMS.txt", names)
            self.assertEqual(len([n for n in names if n.endswith("/arm_receipt.json")]), 9)
            self.assertEqual(len([n for n in names if n.endswith("/run_record.json")]), 9)
            first_arm = sorted(p.name for p in out.iterdir() if p.is_dir())[0]
            leak = json.loads((out / first_arm / "attempt_1" / drv.RECEIPT_NAME).read_text(encoding="utf-8"))
            leak["note_extra"] = str(Path.home()) + "/leak"
            (out / first_arm / "attempt_1" / drv.RECEIPT_NAME).write_text(json.dumps(leak), encoding="utf-8")
            pp = self._sh(env, "bundle-partial")
            self.assertEqual(pp.returncode, 2)
            self.assertIn("HYGIENE", pp.stdout + pp.stderr)
            shutil.rmtree(out / first_arm)
            self.assertEqual(self._sh(env, "bundle").returncode, 2)
            pp2 = self._sh(env, "bundle-partial")
            self.assertEqual(pp2.returncode, 0, pp2.stdout + pp2.stderr)
            self.assertIn("arms=8/9", pp2.stdout)
            self.assertEqual(fake.calls(), 0)

    def test_47_rerun_single_arm_guarded_by_evaluator(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir)
            self.assertEqual(self._sh(env, "check").returncode, 0)
            out = run_dir / "out"
            vals = s202_values()
            for tag in TAGS:
                rec = make_receipt(drv, tag, vals=vals[tag])
                rr = run_record(drv, tag)
                if tag == "R9":
                    rec["status"] = "TIME_LIMIT"
                    rec["core_result_raw"]["status"] = "TIME_LIMIT"
                    rec["core_result_raw"]["pinch_dwell_completed"] = False
                    rr = run_record(drv, tag, cause="TIME_LIMIT")
                d = out / rec["arm_id"] / "attempt_1"
                d.mkdir(parents=True)
                _tool_write(drv, d, [(drv.RECEIPT_NAME, rec), (drv.RUN_RECORD_NAME, rr)])
            (run_dir / "jobid.txt").write_text("999000\n", encoding="utf-8")
            r9 = drv.spec_by_tag()["R9"]["arm_id"]
            r1 = drv.spec_by_tag()["R1"]["arm_id"]
            go = ("--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(self._sh(env, "rerun", "--arm", r1, *go).returncode, 2, "OK arm is never rerun")
            self.assertEqual(self._sh(env, "rerun", "--arm", r9).returncode, 2, "flags required")
            p = self._sh(env, "rerun", "--arm", r9, *go)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            sb = fake.sbatch_copy.read_text(encoding="utf-8")
            self.assertIn(f"--arms {r9}", sb)
            self.assertIn("--attempt 2", sb)
            self.assertEqual(self._sh(env, "rerun", "--arm", r9, *go).returncode, 2, "only one rerun per arm")
            self.assertEqual(fake.calls(), 1)


class TestR3Hygiene(unittest.TestCase):
    def test_48_static_hygiene_and_no_selftest_flag(self) -> None:
        drv = _drv()
        for rel in NEW_FILES:
            p = REPO / rel
            self.assertTrue(p.is_file(), rel)
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw, rel)
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), rel)
            res = drv.hygiene_scan_text(raw.decode("utf-8"), identity={"tokens": [], "paths": []}, deny_tokens=[])
            self.assertIs(res["pass"], True, (rel, res))
        for p in (RUNNER, BLOCK):
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("\t", txt, p.name)
            body = "\n".join(txt.splitlines()[1:]) if p.suffix == ".sh" else txt
            self.assertNotIn(chr(33), body, f"bang character in {p.name}")
        for rel in (DRIVER_REL, MAKER_REL):
            tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                    for a in node.args:
                        if isinstance(a, ast.Constant) and isinstance(a.value, str):
                            self.assertIsNone(re.match(r"--self-?test", a.value), (rel, a.value))

    def test_49_smoke_outputs_have_no_runtime_identity(self) -> None:
        drv = _drv()
        eng = cm.load_engine(REPO)
        dt = 0.5 * cm.dt_cfl(12)
        rec = drv.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 4, dt, 0.0, -cm.V_B)], y_blade0=r2.Y_BLADE0_R2,
                            y_b_end_snap=None)
        ident = drv.runtime_identity(extra_paths=[str(REPO), os.getcwd(), sys.executable, str(Path.home())])
        for blob in (json.dumps(rec, ensure_ascii=False), json.dumps(drv.env_record(), ensure_ascii=False)):
            res = drv.hygiene_scan_text(blob, identity=ident, deny_tokens=[])
            self.assertIs(res["pass"], True, res)


class TestR3Frozen(unittest.TestCase):
    def test_50_frozen_assets_unchanged_and_pinned(self) -> None:
        for rel, want in FROZEN_SHA256.items():
            self.assertEqual(_sha256(REPO / rel), want, rel)
        for ret in (R2_RETURN, C0_RETURN):
            for ln in (ret / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
                if ln.strip():
                    h, rel = ln.split(None, 1)
                    self.assertEqual(_sha256(ret / rel.strip()), h, rel)
        drv = _drv()
        for rel, want in drv.FROZEN_PINS.items():
            self.assertEqual(_sha256(REPO / rel), want, rel)
        self.assertTrue(set(c0d.FROZEN_PINS) <= set(drv.FROZEN_PINS))
        self.assertIn("scripts/coating_mpm_stage3b0_c0_diag.py", drv.FROZEN_PINS)
        ok, errs = drv.verify_frozen_pins(REPO)
        self.assertTrue(ok, errs)
        # the mapping of frozen r2 post-loop lines used by the attribution rule is pinned to the frozen source
        src = (REPO / "scripts" / "coating_mpm_stage3b_r2.py").read_text(encoding="utf-8").splitlines()
        for line, field in drv.R2_POSTLOOP_FIELD_LINES.items():
            self.assertIn(field, src[line - 1], line)
            self.assertIn("float(", src[line - 1], line)
        loop = drv.core_loop_lines()
        core_src = (REPO / "scripts" / "coating_mpm_stage3b.py").read_text(encoding="utf-8").splitlines()
        self.assertIn("for pname, n_ph, dt_ph, vxb, vyb in phases:", core_src[loop[0] - 1])
        self.assertTrue(loop[0] < 1364 <= 1400 < loop[1])


class TestR3RunPath(unittest.TestCase):
    """--run plumbing.  v2 (R3T-P111 / SELF-246): no test integrates the s404 gate seed.  test_51 drives the nine
    registered ids through --run on a stand-in core (no MPM step, in-process so the stand-in reaches every arm whatever
    the worker start method); test_51b keeps a real short integration through the worker pool for the control seeds
    s202 (R7) and s101 (R8) only."""

    @staticmethod
    def _tiny(dt):
        full = r2.build_stage3b_r2_phases(float(dt))
        return [(p[0], 2 if p[0] == "PINCH" else 1, p[2], p[3], p[4]) for p in full]

    def test_51_run_path_plumbing_with_tiny_phases(self) -> None:
        """--run for the nine registered ids with tiny schedules on a stand-in core (0 MPM steps for every seed)."""
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with mock.patch.object(drv, "r3_phases", self._tiny), \
                    mock.patch.dict(drv.PLAN_STEPS, {k: 5 for k in drv.PLAN_STEPS}), \
                    mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()), \
                    contextlib.redirect_stdout(io.StringIO()) as buf:
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--limit-s", "3600", "--attempt", "1", "--arms", "all"])
                self.assertEqual(rc, 0)
                inp = drv.load_out(out)
                self.assertEqual(sorted(inp), sorted(sp["arm_id"] for sp in drv.arm_specs()))
                for aid, atts in inp.items():
                    self.assertEqual(len(atts), 1, aid)
                    self.assertIsInstance(atts[0]["receipt"], dict, aid)
                    rr = atts[0]["run_record"]
                    self.assertEqual(rr["attempt"], 1)
                    self.assertEqual(rr["input_pin"], drv.code_pin())
                    self.assertEqual(rr["arm_id"], aid)
                summ = json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertIn(summ["verdict"], (drv.VERDICT_TECH, drv.VERDICT_HOLD, drv.VERDICT_PASS))
                log = buf.getvalue()
                self.assertIn("R3_RUN_DONE", log)
                self.assertNotIn("verdict", log)
                self.assertIsNone(re.search(r"\d\.\d{4,}", log), "run log carries no gate values")
            self.assertEqual(drv.main(["--verify-out", "--out", str(out)]), 2, "stand-in receipts are outside the registration")

    def test_51b_run_path_real_tiny_control_seeds_only(self) -> None:
        """Real short integration through the worker pool for R7 (s202) and R8 (s101): 2 + 1 + 1 + 1 steps each."""
        drv = _drv()
        ids = [drv.spec_by_tag()[t]["arm_id"] for t in ("R7", "R8")]
        self.assertEqual({drv.spec_by_tag()[t]["seed"] for t in ("R7", "R8")}, {202, 101})
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with mock.patch.object(drv, "r3_phases", self._tiny), \
                    mock.patch.dict(drv.PLAN_STEPS, {k: 5 for k in drv.PLAN_STEPS}), \
                    contextlib.redirect_stdout(io.StringIO()) as buf:
                rc = drv.main(["--run", "--out", str(out), "--workers", "2", "--limit-s", "3600", "--attempt", "1",
                               "--arms", ",".join(ids)])
                self.assertEqual(rc, 0)
                inp = drv.load_out(out)
                self.assertEqual(sorted(inp), sorted(ids))
                for aid, atts in inp.items():
                    self.assertEqual(len(atts), 1, aid)
                    rec = atts[0]["receipt"]
                    rr = atts[0]["run_record"]
                    self.assertEqual(rec["status"], "COMPLETE", aid)
                    self.assertEqual(rec["steps_done"], 5, aid)
                    self.assertEqual(rr["cause"], "NORMAL")
                    self.assertEqual(rr["attempt"], 1)
                    self.assertEqual(rr["input_pin"], drv.code_pin())
                    self.assertTrue(all(drv.crosscheck(rec).values()), (aid, drv.crosscheck(rec)))
                log = buf.getvalue()
                self.assertIn("R3_RUN_DONE", log)
                self.assertNotIn("verdict", log)
                self.assertIsNone(re.search(r"\d\.\d{4,}", log), "run log carries no gate values")
            self.assertEqual(drv.main(["--verify-out", "--out", str(out)]), 2, "tiny receipts are outside the registration")


# ---------------------------------------------------------------------------
# v2 (COAT3B0R3-TOOL-RECHECK-1216 · two windows · plan docs/reviews/coating_stage3b0_r3_tool_v2_plan_20261216.md):
# counterexamples of Codex T101-T111 / T201-T203 / T301 and agy P1-01-P1-04 / P2-01-P2-06 / P3-01-P3-02, grouped by the
# ledger ids R3T-P101 ... R3T-P302.  Synthetic receipts and short smoke runs only (s202 / s101 / stand-in cores).
# ---------------------------------------------------------------------------

# Independent of the tool's constant (R3T-P203 · registration 3A · 3B · pilot · r2 + the frozen modules they import):
# the C-0 frozen runtime Python files, written out here so a change of the tool's list is visible.
LOCKED_CORE_INDEPENDENT = frozenset({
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

_V2_OLD_ENV = {"python_version": "3.10.0", "numpy_version": "1.26.0", "cpu_model": "synthetic",
               "blas_lapack": {"blas": {"name": "synthetic", "version_parts": ["1"]}}, "blas_core": "synthetic"}
_V2_NEW_ENV = dict(_V2_OLD_ENV, python_version="3.11.0")
_S404_GUARD: dict = {}


def setUpModule() -> None:
    """R3T-P111 / SELF-246: no test may integrate the s404 gate seed.  The guard wraps the two run entry points; a call
    with seed 404 while the real locked core is in place fails at once (before any engine work).  A stand-in core
    (mock.patch of the core function) passes through.  Worker processes started by fork inherit the guard."""
    drv = _drv()
    if _S404_GUARD.get("installed"):
        return
    orig_core = s3b._run_multifield_7disk_core
    real_arm = drv.run_r3_arm
    real_smoke = drv.run_smoke

    def _blocked(seed) -> bool:
        try:
            return int(seed) == 404 and s3b._run_multifield_7disk_core is orig_core
        except (TypeError, ValueError):
            return False

    def guard_arm(engine, spec, *a, **k):
        if _blocked((spec or {}).get("seed")):
            _S404_GUARD["blocked"] += 1
            raise AssertionError("S404_GUARD: a test reached the real locked core with the s404 gate seed")
        return real_arm(engine, spec, *a, **k)

    def guard_smoke(engine, *a, **k):
        if _blocked(k.get("seed")):
            _S404_GUARD["blocked"] += 1
            raise AssertionError("S404_GUARD: a smoke run asked for the s404 gate seed on the real locked core")
        return real_smoke(engine, *a, **k)

    guard_arm.s404_guard = True
    guard_smoke.s404_guard = True
    drv.run_r3_arm = guard_arm
    drv.run_smoke = guard_smoke
    _S404_GUARD.update(installed=True, blocked=0, orig_core=orig_core, real_arm=real_arm, real_smoke=real_smoke)


def tearDownModule() -> None:
    if _S404_GUARD.get("installed"):
        drv = _drv()
        drv.run_r3_arm = _S404_GUARD["real_arm"]
        drv.run_smoke = _S404_GUARD["real_smoke"]
        _S404_GUARD.clear()
    while _FIXTURE_DIRS:   # v2.4: the throwaway interpreters of _fixture_py
        shutil.rmtree(_FIXTURE_DIRS.pop(), ignore_errors=True)
    _FIXTURE_PY.clear()


def _pin_from_files(drv, files: dict) -> str:
    """The driver's code-pin expression applied to a receipt's own file hashes."""
    lines = "\n".join(f"{rel} {files[rel]}" for rel in drv.runtime_files())
    return hashlib.sha256(lines.encode("utf-8")).hexdigest()


def _make_old_pin(drv, rec: dict, rr: dict | None) -> str:
    """Make a receipt (and its run record) self-consistent with an older driver version (another pin)."""
    rec["code_sha256"]["files"][DRIVER_REL] = "a" * 64
    pin = _pin_from_files(drv, rec["code_sha256"]["files"])
    rec["input_pin"] = pin
    if rr is not None:
        rr["input_pin"] = pin
    return pin


def _v2_att(drv, tag: str, i: int, *, env=None, reason=None, vals=None, receipt=True, run_rec=True, cause="NORMAL", **kw) -> dict:
    v = (vals or s202_values())[tag]
    e = env if env is not None else _V2_OLD_ENV
    rec = make_receipt(drv, tag, vals=v, attempt=i, env=e, **kw) if receipt else None
    rr = run_record(drv, tag, attempt=i, env=e, cause=cause, env_change_reason=reason) if run_rec else None
    return {"attempt": i, "receipt": rec, "run_record": rr}


def _v2_nan_load(drv, tag: str, i: int, val=float("nan"), **kw) -> dict:
    return _v2_att(drv, tag, i, core_mut=lambda c: c.update(P_bar_W=val),
                   obs_mut=lambda o: o["loads_observed"].update(P_bar_W=val), **kw)


def _v2_write(drv, root: Path, suite: dict) -> None:
    for tag, atts in suite.items():
        aid = drv.spec_by_tag()[tag]["arm_id"]
        for a in atts:
            d = root / aid / f"attempt_{a['attempt']}"
            d.mkdir(parents=True)
            _tool_write(drv, d, [(name, a.get(key)) for key, name in (("receipt", drv.RECEIPT_NAME),
                                                                      ("run_record", drv.RUN_RECORD_NAME))
                                 if a.get(key) is not None])


def _v2_suite(drv, overrides: dict, *, base_env=None) -> dict:
    """Nine arms on disk (first attempts completed in the old environment) with overrides[tag] = list of attempts."""
    vals = s202_values()
    suite = {tag: [_v2_att(drv, tag, 1, vals=vals, env=base_env)] for tag in TAGS}
    suite.update(overrides)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        _v2_write(drv, root, suite)
        inp = drv.load_out(root)
        summ = drv.make_summary(root, wall_s=0)
        # v2.1 (R3PA-P202): a rerun is asked from the environment the first runs used (the suite's software key)
        with mock.patch.object(drv, "env_record", lambda: dict(base_env or _V2_OLD_ENV)):
            rerun = {t: drv.rerun_allowed(inp, drv.spec_by_tag()[t]["arm_id"]) for t in TAGS}
        res = {"summary": summ, "verdict": summ["verdict"],
               "cls": {t: (summ.get("arms") or {}).get(drv.spec_by_tag()[t]["arm_id"], {}).get("class") for t in TAGS},
               "rerun": rerun,
               "verified": drv.verify_summary(summ, inp)["pass"]}
        with contextlib.redirect_stdout(io.StringIO()):
            res["verify_rc"] = drv.main(["--verify-out", "--out", str(root)])
        return res


# v2.4 (R3V23-Q701): --check stops on an incomplete environment key, and the runner calls the driver with -I (which
# ignores PYTHONPATH).  The runner tests therefore get an interpreter whose -I children record a BLAS core: this one
# when its threadpoolctl reports one, else a throwaway venv (no pip) with a stand-in threadpoolctl in its own
# site-packages ahead of this interpreter's site directories (.pth).  'absent' = a stand-in that hides threadpoolctl.
_TPC_STUBS = {
    "core": ("def threadpool_info():\n"
             "    return [{\"user_api\": \"blas\", \"internal_api\": \"openblas\", \"architecture\": \"SyntheticCore\"}]\n"),
    "absent": "raise ImportError(\"hidden for test\")\n",
}
_FIXTURE_DIRS: list = []
_FIXTURE_PY: dict = {}


def _fixture_py(mode: str) -> str:
    if mode in _FIXTURE_PY:
        return _FIXTURE_PY[mode]
    root = Path(tempfile.mkdtemp(prefix=f"s3r3_py_{mode}_"))
    _FIXTURE_DIRS.append(root)
    subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(root / "venv")], check=True, capture_output=True,
                   timeout=600)
    py = root / "venv" / "bin" / "python"
    sp = Path(subprocess.run([str(py), "-I", "-c", "import sysconfig; print(sysconfig.get_paths()['purelib'])"], check=True,
                             capture_output=True, text=True, timeout=600).stdout.strip())
    (sp / "threadpoolctl.py").write_text(_TPC_STUBS[mode], encoding="utf-8")
    dirs = []
    for d in sys.path:
        if d and ("site-packages" in d or "dist-packages" in d) and Path(d).is_dir() and d not in dirs:
            dirs.append(d)
    (sp / "s3r3_host_site.pth").write_text("".join(f"{d}\n" for d in dirs), encoding="utf-8")
    _FIXTURE_PY[mode] = str(py)
    return str(py)


def _key_py() -> str:
    if "key" not in _FIXTURE_PY:
        probe = ("import numpy, sys, threadpoolctl; "
                 "sys.exit(0 if any(e.get('user_api') == 'blas' and e.get('architecture') "
                 "for e in threadpoolctl.threadpool_info()) else 3)")
        p = subprocess.run([sys.executable, "-I", "-c", probe], capture_output=True, timeout=600)
        _FIXTURE_PY["key"] = sys.executable if p.returncode == 0 else _fixture_py("core")
    return _FIXTURE_PY["key"]


def _renv(td: Path, fake: _FakeSlurm, run_dir: Path, extra: dict | None = None) -> dict:
    e = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
    e["PATH"] = f"{fake.bin}:{e.get('PATH', '')}"
    e["S3R3_RUN_DIR"] = str(run_dir)
    e["S3R3_CODE_DIR"] = str(REPO)
    e["S3R3_PY"] = _key_py()
    if extra:
        e.update(extra)
    return e


def _rsh(env: dict, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["bash", str(RUNNER), *args], env=env, capture_output=True, text=True, timeout=1800)


def _probe_rec(cells: int, ms: float, *, steps: int = 200, rss: float = 0.2) -> dict:
    return {"cells": cells, "status": "COMPLETE", "steps_done": steps, "elapsed_s": ms * steps / 1000.0, "ms_per_step": ms,
            "I_pinch": 1e-4, "peak_rss_gb": rss, "observer_consistent": True,
            "machine": {"cpu_model": "Synthetic CPU", "os_cpu_count": 16}}


def _r7_dwell_nan(phase_step: int) -> dict:
    """A DWELL normal-impulse NaN record at a DWELL step of R7 (DWELL = global steps 54963 ... 61640)."""
    return nf_step("j_bn", "DWELL", phase_step, 54962 + phase_step)


# v2.2 (N1): the observer writes one projection call's records as a chain - the non-finite ones of j_bn · j_bt ·
# K_before · K_after, then (both K read) W_b = j_bt vx - j_bn vy and w_blade = (K_after - K_before) - W_b.  A
# non-finite j makes W_b non-finite, and any of the five makes w_blade non-finite; w_blade NaN / +inf makes the
# observer's and the kernel's positive sums (and cum_D_c) non-finite = null in the receipt.  The honest test forms
# below carry the whole chain and the null sums (README section 14).
def null_blade_sums(c: dict) -> None:
    """Kernel side of a w_blade NaN / +inf step: sum_pos_blade · sum_pos_subproj · cum_D_c non-finite (null when stored).
    make_obs copies the kernel sum, so the observed sum is NaN too."""
    for k in ("sum_pos_blade", "sum_pos_subproj", "cum_D_c"):
        c["ledger_summary"][k] = float("nan")


def chain_step(field: str, phase: str, phase_step: int, step: int, kind: str = "nan", *, w_b: str = "nan",
               w_blade: str = "nan") -> list:
    """The records one observer call writes for a non-finite `field` (j -> + W_b + w_blade, K -> + w_blade)."""
    out = [nf_step(field, phase, phase_step, step, kind)]
    if field in ("j_bn", "j_bt"):
        out.append(nf_step("W_b", phase, phase_step, step, w_b))
    if field != "w_blade":
        out.append(nf_step("w_blade", phase, phase_step, step, w_blade))
    return out


def _r7_dwell_chain(phase_step: int) -> list:
    """The honest records of a DWELL normal-impulse NaN of R7 (vy = 0: W_b = NaN, w_blade = NaN)."""
    return chain_step("j_bn", "DWELL", phase_step, 54962 + phase_step)


class TestR3V2DerivedScope(unittest.TestCase):
    def test_53_derived_exemption_scoped_to_window_phase_and_path(self) -> None:
        """R3T-P101 (Codex T101 · agy P1-04 · R3WC-P201 · R3VA-P201): only cells derived from the non-finite cause skip."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        n_dw = int(dict((p[0], p[1]) for p in spec["phases"])["DWELL"])
        self.assertEqual(n_dw, 6678)
        # Observer (Codex observer A): a DWELL NaN before the averaging window leaves P_dwell bit-identical; inside it, NaN.
        pinch, dwell = spec["phases"][:2]

        def dwell_p(bad):
            obs = drv.R3Observer(spec["phases"], sigma_y=cm.SIGMA_Y)
            obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
            for k in range(1, n_dw + 1):
                obs.real_calls = pinch[1] + k
                imp = float("nan") if k == bad else 0.49 * obs.norm * dwell[2]
                obs.on_step((imp, 0.0), 0.0, 0.0, np.ones(3), 0.0, 0.0, dwell[2])
            return obs.report()["loads_observed"]["P_dwell"]

        ref = dwell_p(0)
        self.assertEqual(dwell_p(n_dw // 2).hex(), ref.hex(), "phase step 3339 is outside the second-half mean")
        self.assertTrue(math.isnan(dwell_p(n_dw // 2 + 1)), "phase step 3340 is the first step inside the mean")
        # v2.2 (N1): the DWELL j_bn NaN receipts below carry the honest chain (W_b · w_blade NaN) and the null sums
        with self.subTest("DWELL NaN outside the window + observed P_dwell 1 ULP = TECH_TOOL"):
            rec = make_receipt(drv, "R7", core_mut=null_blade_sums, extra_records=_r7_dwell_chain(n_dw // 2))
            lo = rec["observer"]["loads_observed"]
            lo["P_dwell"] = math.nextafter(lo["P_dwell"], math.inf)
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
            self.assertTrue(any("P_dwell_bit_equal" in r for r in res["tech_reasons_tool"]), res)
        with self.subTest("DWELL NaN inside the window, core and observed P_dwell null (as the observer computes it) = "
                          "TECH_ARM (P_dwell derived)"):
            # v2.1 (R3PA-P101): the earlier form of this subtest kept a finite observed P_dwell next to a window record;
            # the observer cannot produce that pair (its window mean is NaN), so it moved to test_72 as a contradiction
            rec = make_receipt(drv, "R7", core_mut=lambda c: (c.__setitem__("P_dwell", float("nan")), null_blade_sums(c)),
                               obs_mut=lambda o: o["loads_observed"].__setitem__("P_dwell", float("nan")),
                               extra_records=_r7_dwell_chain(n_dw // 2 + 1))
            self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_ARM)
        with self.subTest("DWELL NaN outside the window, no edit = TECH_ARM (the record itself)"):
            rec = make_receipt(drv, "R7", core_mut=null_blade_sums, extra_records=_r7_dwell_chain(n_dw // 2))
            self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_ARM)
        with self.subTest("agy P1-04a: DWELL first-step NaN + core P_dwell 999 = TECH_TOOL, never a repeat FAIL"):
            orig = make_receipt(drv, "R7")["core_result_raw"]["P_dwell"]
            rec = make_receipt(drv, "R7", core_mut=lambda c: (c.__setitem__("P_dwell", 999.0), null_blade_sums(c)),
                               extra_records=_r7_dwell_chain(1))
            rec["observer"]["loads_observed"]["P_dwell"] = orig
            r1 = classify(drv, "R7", rec)
            self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1)
            rec2 = copy.deepcopy(rec)
            rec2["attempt"] = 2
            fin = drv.resolve_arm([r1, classify(drv, "R7", rec2, run_record(drv, "R7", attempt=2))])
            self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        # Codex phase.py / agy P1-04e: a step NaN in one phase does not switch off the other phases' row totals
        sp = make_receipt(drv, "R7")["observer"]["positive_rows"]
        k_nan = null_blade_sums   # v2.2 (N1): cum_D_c too (cum_D_c -= w_proj)

        for nan_phase, nan_ps, nan_step, edit_phase in (("DWELL", 1, 54963, "PINCH"), ("PINCH", 2, 2, "DWELL")):
            for edit in ("none", "sum", "count"):
                with self.subTest(nan_phase=nan_phase, edit=edit):
                    rows = sp if edit_phase == "PINCH" else []
                    rec = make_receipt(drv, "R7", core_mut=k_nan, rows=rows,
                                       obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
                                       extra_records=[nf_step("K_after", nan_phase, nan_ps, nan_step),
                                                      nf_step("w_blade", nan_phase, nan_ps, nan_step)])
                    st = rec["observer"]["per_phase"][edit_phase]
                    if edit == "sum":
                        st["sum_w_blade_positive"] = (math.nextafter(st["sum_w_blade_positive"], math.inf)
                                                      if edit_phase == "PINCH" else 999.0)
                    if edit == "count":
                        st["n_w_blade_positive"] = int(st["n_w_blade_positive"]) + (1 if edit_phase == "PINCH" else 999)
                    res = classify(drv, "R7", rec)
                    want = drv.CLASS_TECH_ARM if edit == "none" else drv.CLASS_TECH_TOOL
                    self.assertEqual(res["class"], want, res)
        # agy P1-04b: a PINCH load NaN does not excuse a missing / string / boolean load field
        for label, fn in (("missing", lambda c: c.pop("P_bar_W")), ("string", lambda c: c.__setitem__("P_bar_W", "CORRUPT")),
                          ("bool", lambda c: c.__setitem__("P_bar_W", True))):
            with self.subTest(pinch_load_field=label):
                res = classify(drv, "R7", make_receipt(drv, "R7", core_mut=fn, extra_records=[nf_step("j_bn", "PINCH", 2, 2)]))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
        # v2.1 reinforcement (mutation round 6 · V04): the same three defects in a PINCH NaN receipt the core and the
        # observer could write (core and observed I_pinch NaN, observed P_bar_W its own finite value), so the v2.1
        # record <-> receipt check has nothing to say and only the load-cell check can give TECH_TOOL
        p_obs = make_core(dict(drv.spec_by_tag()["R7"]), None)["P_bar_W"]
        for label, fn in (("missing", lambda c: c.pop("P_bar_W")), ("string", lambda c: c.__setitem__("P_bar_W", "CORRUPT")),
                          ("bool", lambda c: c.__setitem__("P_bar_W", True))):
            with self.subTest(pinch_load_field_pinch_nan_receipt=label):
                def core_nan(c, f=fn):
                    c["I_pinch"] = float("nan")
                    null_blade_sums(c)   # v2.2 (N1): the honest j_bn chain (W_b · w_blade NaN, null sums)
                    f(c)
                rec = make_receipt(drv, "R7", core_mut=core_nan,
                                   obs_mut=lambda o: o["loads_observed"].__setitem__("P_bar_W", p_obs),
                                   extra_records=chain_step("j_bn", "PINCH", 2, 2))
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
                self.assertTrue({"CORE_KEY_MISSING:P_bar_W", "LOAD_FIELD_TYPE:P_bar_W"} & set(res["tech_reasons_tool"]), res)
                self.assertFalse([r for r in res["tech_reasons_tool"] if str(r).startswith("NONFINITE_RECORD_CONTRADICTS")], res)
        # agy P1-04c / P1-04d: a non-finite sub-path does not mask a different sub-path of the same top-level key
        def blade_inf(c):
            c["blade_projection_diag"]["PINCH"]["max_jbn"] = float("inf")
            c["P_bar_W"] = c["P_bar_W_half"] = c["P_bar_W_double"] = c["I_pinch"] = float("inf")
            c["dwell_second_half_diag"] = "CORRUPT"

        with self.subTest("blade_projection_diag.PINCH +inf + dwell_second_half_diag corrupt"):
            res = classify(drv, "R7", make_receipt(drv, "R7", core_mut=blade_inf,
                                                   extra_records=[nf_step("j_bn", "PINCH", 2, 2, kind="+inf")]))
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)

        def adh(c):
            c["adhesion"]["max_E_coh"] = float("nan")
            c["adhesion"]["enabled"] = True

        with self.subTest("adhesion.max_E_coh NaN + adhesion.enabled True (W_ad = 0)"):
            res = classify(drv, "R7", make_receipt(drv, "R7", core_mut=adh))
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
        # controls kept from test_30: PINCH NaN loads stay TECH_ARM (not FAIL, not TOOL)
        for pbar in (-1.0, 0.10000000000000005):
            with self.subTest(pinch_nan_control=pbar):
                def mut(c, p=pbar):
                    c.update(P_bar_W=p, P_bar_W_half=p, P_bar_W_double=p, I_pinch=float("nan"))
                    null_blade_sums(c)   # v2.2 (N1): the honest j_bn chain (W_b · w_blade NaN, null sums)
                rec = make_receipt(drv, "R7", core_mut=mut,
                                   obs_mut=lambda o, p=pbar: o["loads_observed"].update(P_bar_W=p, P_bar_W_half=p,
                                                                                        P_bar_W_double=p, I_pinch=float("nan")),
                                   extra_records=chain_step("j_bn", "PINCH", 2, 2))
                self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_ARM)


class TestR3V2Counters(unittest.TestCase):
    def test_54_counters_and_row_cap_range_checked(self) -> None:
        """R3T-P102 (Codex T102 · agy P1-03): impossible counters and row bookkeeping are record defects (TECH_TOOL)."""
        drv = _drv()
        vals = s202_values()
        calls = make_receipt(drv, "R7")["observer"]["real_projection_calls"]
        for v, want in ((-1, drv.CLASS_TECH_TOOL), (True, drv.CLASS_TECH_TOOL), (10 ** 310, drv.CLASS_TECH_TOOL),
                        (calls + 1, drv.CLASS_TECH_TOOL), (0, drv.CLASS_OK), (1, drv.CLASS_FAIL)):
            with self.subTest(n_viol_b=v if not isinstance(v, int) or v < 10 ** 9 else "1e310"):
                res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=lambda o, x=v: o.__setitem__("n_viol_b", x)))
                self.assertEqual(res["class"], want, res)
        with self.subTest("judge_la and the classifier agree (one (b) rule)"):
            rec = make_receipt(drv, "R7", obs_mut=lambda o: o.__setitem__("n_viol_b", -1))
            self.assertIs(drv.judge_la(rec)["b"]["pass"], False)
            self.assertNotEqual(classify(drv, "R7", rec)["class"], drv.CLASS_OK)
        with self.subTest("nine-arm suite with n_viol_b = -1 on R1 is not a PASS (agy P1-03a)"):
            recs = {t: make_receipt(drv, t, vals=vals[t],
                                    obs_mut=(lambda o: o.__setitem__("n_viol_b", -1)) if t == "R1" else None) for t in TAGS}
            self.assertEqual(drv.evaluate_r3(suite_input(drv, recs))["verdict"], drv.VERDICT_TECH)
        for key in ("memory_errors", "internal_errors", "unmapped_calls"):
            with self.subTest(counter=key):
                res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=lambda o, k=key: o.__setitem__(k, -1)))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
        for dropped in (-1, 1):
            with self.subTest(positive_rows_dropped=dropped):
                def drop(o, dv=dropped):
                    o["positive_rows_dropped"] = dv
                    o["positive_rows"] = []
                res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=drop))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
        with self.subTest("dropped 1 with empty rows and per-phase totals 999 (agy P1-03c)"):
            def drop999(o):
                o["positive_rows_dropped"] = 1
                o["positive_rows"] = []
                o["per_phase"]["PINCH"]["n_w_blade_positive"] = 999
                o["per_phase"]["PINCH"]["sum_w_blade_positive"] = 1e-5
            self.assertEqual(classify(drv, "R7", make_receipt(drv, "R7", obs_mut=drop999))["class"], drv.CLASS_TECH_TOOL)
        with self.subTest("a positive row without its maximum position"):
            rec = make_receipt(drv, "R7")
            self.assertGreater(rec["observer"]["per_phase"]["PINCH"]["n_w_blade_positive"], 0)
            rec["observer"]["per_phase"]["PINCH"]["max_at_phase_step"] = None
            self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_TOOL)
        with self.subTest("cap reached: kept + dropped = per-phase count is accepted"):
            cap = drv.POS_ROW_CAP
            w = 2.0 ** -80
            rows = [row("PINCH", k, k, w) for k in range(1, cap + 1)]
            total = (cap + 1) * w

            def core_cap(c):
                set_ledger_positive(c, blade=total)

            def obs_cap(o):
                o["positive_rows_dropped"] = 1
                st = o["per_phase"]["PINCH"]
                st["n_w_blade_positive"] = cap + 1
                st["sum_w_blade_positive"] = total
                o["sum_pos_blade_observed"] = total

            rec = make_receipt(drv, "R7", core_mut=core_cap, obs_mut=obs_cap, rows=rows)
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_OK, res)
            rec["observer"]["per_phase"]["PINCH"]["n_w_blade_positive"] = cap + 2
            self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_TOOL)


class TestR3V2ObserverErrors(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def test_55_observer_frame_and_extra_call_errors(self) -> None:
        """R3T-P103 (Codex T103) + R3T-P205 (agy P2-04): observation failures keep their own class; derived cells only."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        pinch, dwell = spec["phases"][:2]
        p, n = pinch[1], dwell[1]

        def observer():
            obs = drv.R3Observer(spec["phases"], sigma_y=cm.SIGMA_Y)
            obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
            return obs

        for fault, want in ((MemoryError, drv.CLASS_TECH_RESOURCE), (ArithmeticError, drv.CLASS_TECH_TOOL)):
            with self.subTest(frame_read=fault.__name__):
                class Frame:
                    f_lineno = drv.CORE_BLADE_LINE

                    @property
                    def f_locals(self, _f=fault):
                        raise _f()

                obs = observer()
                obs.real_calls = p + n - 1
                obs._core_frame = lambda: Frame()
                raw = (0.0, 0.0)
                out = obs.wrap(lambda *a, **k: raw)(np.zeros((1, 2)), np.ones(1), np.zeros((1, 2)), 0.0, 0.0, 0.0, dwell[2], 600)
                self.assertIs(out, raw, "the projection result is returned unchanged")
                rep = obs.report()
                self.assertEqual(rep["memory_errors"] + rep["internal_errors"], 1, rep["ke_status"])
                rec = make_receipt(drv, "R7", obs_mut=lambda o, r=rep: o.update(
                    {k: r[k] for k in ("ke_status", "ke_over_e_tot_dwell_last_step_start", "memory_errors", "internal_errors")}))
                self.assertEqual(classify(drv, "R7", rec)["class"], want)
        base = make_receipt(drv, "R7")
        row1, = base["observer"]["positive_rows"]
        for side in (0, 1):
            with self.subTest(extra_call_memory_error_at=("before", "after")[side]):
                obs = observer()
                obs.real_calls = row1["step"] - 1
                raw = (row1["j_bn"], row1["j_bt"])
                reads: list = [row1["k_before"], row1["k_after"]]
                reads[side] = MemoryError()
                with mock.patch.object(cm, "grid_ke", side_effect=reads):
                    obs.wrap(lambda *a, **k: raw)(np.zeros((1, 2)), np.ones(row1["n_mass_nodes"]), np.zeros((1, 2)), 0.0,
                                                  pinch[3], pinch[4], pinch[2], 600)
                rep = obs.report()
                keep = {k: v for k, v in rep.items() if k in ("memory_errors", "internal_errors", "extra_call_failures")}
                rec = make_receipt(drv, "R7", rows=obs.pos_rows,
                                   obs_mut=lambda o, kp=keep, r=rep: o.update(kp, sum_pos_blade_observed=r["sum_pos_blade_observed"]))
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res)
                self.assertEqual(drv.resolve_arm([res])["next_action"], "RERUN_ONCE")
                rec["observer"]["calls_by_phase"]["PINCH"] += 1
                self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_TOOL, "independent checks stay on")
        with self.subTest("0-step TIME_LIMIT smoke (agy P2-04): TECH_RESOURCE, not TECH_TOOL"):
            dt12 = 0.5 * cm.dt_cfl(12)
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 10, dt12, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, limit_s=0.0)
            self.assertEqual((rec["status"], rec["steps_done"], rec["observer"]["e_scale_status"]), ("TIME_LIMIT", 0, "NOT_READ"))
            rr = drv.build_run_record(rec["arm_id"], attempt=1, cause="TIME_LIMIT", env_key=drv.env_key(rec["env"]),
                                      input_pin=drv.code_pin())
            res = drv.classify_attempt(rec, rr, None, check_identity=False)
            self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res)


class TestR3V2PostLoopCause(unittest.TestCase):
    def test_56_postloop_cause_matches_failing_disk(self) -> None:
        """R3T-P104 (Codex T104): a post-loop exception is derived only when the failing place holds the non-finite input."""
        drv = _drv()

        def run(u0_bad, ke_nan_at):
            obs = drv.PostLoopRecorder()
            fn = obs.wrap("compute_pinched_subset_and_lambdas", r2.compute_pinched_subset_and_lambdas,
                          ("n_dir_per_disk", "lc_corr_per_disk", "u_el_per_disk", "ke_per_disk", "lc_theta_total", "w_ad"))
            u = [0.1] * 7
            ke = [0.0] * 7
            if u0_bad:
                u[0] = -0.01
            if ke_nan_at is not None:
                ke[ke_nan_at] = float("nan")
            err = None
            try:
                fn([0] * 7, [0.0] * 7, u, ke, 0.05, 0.0)
            except ValueError as exc:   # keep the traceback (assertRaises strips it)
                err = exc
            self.assertIsInstance(err, ValueError)
            ex = drv.attribute_exception(err, core_returned=True, postloop=obs.calls)
            self.assertEqual((ex["first_repo_module"], ex["first_repo_line"]), ("scripts/coating_mpm_stage3b_r2.py", 347))
            return drv.classify_exception(ex)

        self.assertEqual(run(True, None), drv.CLASS_TECH_TOOL, "finite invalid input")
        self.assertEqual(run(False, 6), drv.CLASS_TECH_ARM, "the failing disk 6 holds the NaN")
        self.assertEqual(run(False, 0), drv.CLASS_TECH_ARM, "the failing disk 0 holds the NaN")
        self.assertEqual(run(True, 6), drv.CLASS_TECH_TOOL, "disk 0 fails on a finite input; the NaN at disk 6 is not the cause")


class TestR3V2RunRecord(unittest.TestCase):
    def test_57_run_record_checked_with_and_without_receipt(self) -> None:
        """R3T-P105 (Codex T105 · agy P3-02): run record identity, labels, key, cause and pins are checked always."""
        drv = _drv()
        P, T = drv.VERDICT_PASS, drv.VERDICT_TECH
        limit = lambda tag="R1": {"attempt": 1, "receipt": None,  # noqa: E731
                                  "run_record": run_record(drv, tag, env=_V2_OLD_ENV, cause="TIME_LIMIT")}
        with self.subTest("controls"):
            self.assertEqual(_v2_suite(drv, {})["verdict"], P)
            gt = _v2_suite(drv, {"R1": [limit()]})
            self.assertEqual((gt["cls"]["R1"], gt["verdict"], gt["rerun"]["R1"]["allowed"]), (drv.CLASS_TECH_RESOURCE, T, True))
            rec = _v2_suite(drv, {"R1": [limit(), _v2_att(drv, "R1", 2)]})
            self.assertEqual((rec["cls"]["R1"], rec["verdict"]), (drv.CLASS_OK, P))
        cases = []
        cases.append(("minimal run record (cause only)", [{"attempt": 1, "receipt": None, "run_record": {"cause": "TIME_LIMIT"}}]))
        cases.append(("another arm's run record", [limit("R2")]))
        cases.append(("another arm's run record, then a recovery", [limit("R2"), _v2_att(drv, "R1", 2)]))
        a = _v2_att(drv, "R1", 1)
        a["run_record"]["physics_result"] = True
        cases.append(("run record label only", [a]))
        a = _v2_att(drv, "R1", 1)
        a["run_record"]["env_key"] = drv.env_key(_V2_NEW_ENV)
        cases.append(("run record key differs from the receipt key", [a]))
        a = _v2_att(drv, "R1", 1)
        a["receipt"]["code_sha256"]["files"][DRIVER_REL] = "0" * 64
        cases.append(("receipt code hash only", [a]))
        a = _v2_att(drv, "R1", 1)
        a["receipt"]["input_pin"] = a["run_record"]["input_pin"] = "0" * 64
        cases.append(("both input pins vs the file hashes", [a]))
        a = _v2_att(drv, "R1", 1)
        a["run_record"]["exception"] = {"type": "MemoryError"}
        cases.append(("NORMAL with an exception", [a]))
        for label, atts in cases:
            with self.subTest(label):
                r = _v2_suite(drv, {"R1": atts})
                self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T), r["summary"].get("arms"))
                self.assertIs(r["rerun"]["R1"]["allowed"], False)


class TestR3V2Repeat(unittest.TestCase):
    @_with_complete_env
    def test_58_repeat_fail_needs_complete_evidence(self) -> None:
        """R3T-P106 (Codex T106 · agy P2-05 ③): a repeat is FAIL only on complete, matching evidence."""
        drv = _drv()
        H, T = drv.VERDICT_HOLD, drv.VERDICT_TECH
        with self.subTest("control: same NaN twice = FAIL"):
            r = _v2_suite(drv, {"R1": [_v2_nan_load(drv, "R1", 1), _v2_nan_load(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_FAIL, H))
        with self.subTest("control: second Inf = TECH kept"):
            r = _v2_suite(drv, {"R1": [_v2_nan_load(drv, "R1", 1), _v2_nan_load(drv, "R1", 2, float("inf"))]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_ARM, T))
        both = [_v2_nan_load(drv, "R1", 1), _v2_nan_load(drv, "R1", 2)]
        for a in both:
            for item in a["receipt"]["nonfinite_records"]:
                item.pop("kind")
        with self.subTest("kind removed on both"):
            r = _v2_suite(drv, {"R1": both})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        both = [_v2_nan_load(drv, "R1", 1), _v2_nan_load(drv, "R1", 2)]
        for a in both:
            for k in ("receipt", "run_record"):
                del a[k]["env_key"]
        with self.subTest("environment key removed on both"):
            r = _v2_suite(drv, {"R1": both})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        same_ex = {"type": "ArithmeticError", "first_repo_module": "scripts/coating_mpm_stage3b.py", "first_repo_line": 1400,
                   "first_repo_function": "_run_multifield_7disk_core",   # v2.6: the writer fills the frame together
                   "timing": "IN_STEP", "phase": "PINCH", "phase_step": 1, "steps_done": 0, "message": "synthetic test",
                   "locked_core": True, "derived_from_nonfinite": False}
        two = [{"attempt": i, "receipt": None,
                "run_record": run_record(drv, "R1", attempt=i, env=_V2_OLD_ENV, cause="EXCEPTION", exception=same_ex)}
               for i in (1, 2)]
        with self.subTest("identical complete core exceptions without receipts = FAIL"):
            r = _v2_suite(drv, {"R1": two})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_FAIL, H))
        # Codex derive_probe 4-6: the official post-loop stand-in (no simulation)
        case = TestR3V04PostLoop()
        orig = []
        for i in (1, 2):
            _d, rec = case._run(_fake_core_factory(nan_field="u_el_release_start_per_disk"), attempt=i)
            orig.append((rec, run_record(drv, "R7", attempt=i, cause="EXCEPTION", env=rec["env"], exception=rec["exception"])))
        for mode, want in (("control", drv.CLASS_FAIL), ("pre_record_removed", drv.CLASS_TECH_TOOL),
                           ("run_exception_differs", drv.CLASS_TECH_TOOL)):
            with self.subTest(post_loop=mode):
                res = []
                for rec, rr in copy.deepcopy(orig):
                    if mode == "pre_record_removed":
                        rec["nonfinite_records"] = []
                    if mode == "run_exception_differs":
                        rr["exception"] = dict(rr["exception"], type="ValueError")
                    res.append(drv.classify_attempt(rec, rr, drv.spec_by_tag()["R7"]))
                self.assertEqual(drv.resolve_arm(res)["class"], want, [x["tech_reasons"] for x in res])
        with self.subTest("agy: env_key None on both attempts is never a repeat FAIL"):
            ident = {"nonfinite_first": {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": "j_bn", "phase": "PINCH",
                                         "phase_step": 3, "step": 3, "kind": "nan"}}
            res = [{"class": drv.CLASS_TECH_ARM, "attempt": i, "input_pin": "P", "env_key": None, "identity": ident,
                    "fail_gate": "L", "receipt_sha256": f"s{i}", "tech_reasons": [], "fail_reasons": []} for i in (1, 2)]
            self.assertNotEqual(drv.resolve_arm(res)["class"], drv.CLASS_FAIL)


class TestR3V2Sequence(unittest.TestCase):
    def test_59_attempt_pin_env_sequence_suite_level(self) -> None:
        """R3T-P107 (Codex T107 · agy P2-05 ① ② ④): attempts, pins and environments are checked over the whole suite."""
        drv = _drv()
        P, H, T = drv.VERDICT_PASS, drv.VERDICT_HOLD, drv.VERDICT_TECH
        with self.subTest("attempt 2 only"):
            r = _v2_suite(drv, {"R1": [_v2_att(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        with self.subTest("attempt 3 only"):
            r = _v2_suite(drv, {"R1": [_v2_att(drv, "R1", 3)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        with self.subTest("an empty attempt 1 folder, then attempt 2 OK (agy ①)"):
            r = _v2_suite(drv, {"R1": [{"attempt": 1, "receipt": None, "run_record": None}, _v2_att(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        with self.subTest("one arm alone in a new software environment after TECH_ARM"):
            r = _v2_suite(drv, {"R1": [_v2_nan_load(drv, "R1", 1), _v2_att(drv, "R1", 2, env=_V2_NEW_ENV)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
        with self.subTest("one arm whose only run is in a new software environment (no rerun) = TECH_TOOL"):
            # v2.1 reinforcement (mutation round 6 · V21): with no rerun the v2.1 per-arm rerun environment check has
            # nothing to compare, so only the suite-level software key can give TECH_TOOL
            vals = s202_values()
            suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
            suite["R1"] = [_v2_att(drv, "R1", 1, vals=vals, env=_V2_NEW_ENV)]
            r = _v21_suite(drv, suite)
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, T))
            self.assertIn("SOFTWARE_KEY_DIFFERS_FROM_SUITE", r["per_arm"]["R1"].get("tech_reasons_tool") or [], r["per_arm"]["R1"])
            self.assertEqual({t: c for t, c in r["cls"].items() if t != "R1"}, {t: drv.CLASS_OK for t in TAGS if t != "R1"})
        with self.subTest("approved nine-arm environment change: judged by the new runs (Q5 minimal)"):
            over = {t: [_v2_att(drv, t, 1), _v2_att(drv, t, 2, env=_V2_NEW_ENV, reason="synthetic_change")] for t in TAGS}
            over["R1"][0] = _v2_nan_load(drv, "R1", 1)
            r = _v2_suite(drv, over)
            self.assertEqual(r["verdict"], P, r["summary"].get("arms"))
            self.assertTrue(all(a.get("first_attempt_receipt_sha256") for a in r["summary"]["arms"].values()))
        with self.subTest("nine-arm change with one reason missing = TECH_TOOL"):
            over = {t: [_v2_att(drv, t, 1), _v2_att(drv, t, 2, env=_V2_NEW_ENV, reason="synthetic_change")] for t in TAGS}
            over["R9"][1] = _v2_att(drv, "R9", 2, env=_V2_NEW_ENV, reason=None)
            self.assertEqual(_v2_suite(drv, over)["verdict"], T)
        with self.subTest("old-pin FAIL, then a new-pin OK: the FAIL stands (agy ②)"):
            res = drv.resolve_arm([
                {"class": drv.CLASS_FAIL, "attempt": 1, "input_pin": "OLD_PIN", "env_key": {"k": "A"}, "fail_gate": "C",
                 "receipt_sha256": "s1", "fail_reasons": ["NONZERO_PINCH:P_dwell"], "tech_reasons": []},
                {"class": drv.CLASS_OK, "attempt": 2, "input_pin": "NEW_PIN", "env_key": {"k": "A"}, "receipt_sha256": "s2",
                 "fail_reasons": [], "tech_reasons": []}])
            self.assertEqual(res["class"], drv.CLASS_FAIL, res)
            bad = _v2_att(drv, "R1", 1, vals={**s202_values(), "R1": {**s202_values()["R1"], "P_dwell": 0.0}})
            _make_old_pin(drv, bad["receipt"], bad["run_record"])
            r = _v2_suite(drv, {"R1": [bad, _v2_att(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_FAIL, H))
        with self.subTest("old-pin TECH_TOOL, new-pin TIME_LIMIT: the next attempt number is the same everywhere (agy ④)"):
            # v2.1 (R3PA-P202): the runner asks the rerun in this interpreter's environment, so the attempts on disk are
            # written in it (a rerun in another software key is refused before any work, test_75)
            cur = drv.env_record()
            t1 = _v2_att(drv, "R1", 1, env=cur)
            t1["receipt"]["registration"] = "old_registration"
            _make_old_pin(drv, t1["receipt"], t1["run_record"])
            tl = {"attempt": 2, "receipt": None, "run_record": run_record(drv, "R1", attempt=2, env=cur, cause="TIME_LIMIT")}
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                fake = _FakeSlurm(tdp)
                run_dir = tdp / "r3run"
                run_dir.mkdir()
                env = _renv(tdp, fake, run_dir)
                self.assertEqual(_rsh(env, "check").returncode, 0)
                out = run_dir / "out"
                vals = s202_values()
                _v2_write(drv, out, {**{t: [_v2_att(drv, t, 1, vals=vals, env=cur)] for t in TAGS}, "R1": [t1, tl]})
                (run_dir / "jobid.txt").write_text("999000\n", encoding="utf-8")
                r1 = drv.spec_by_tag()["R1"]["arm_id"]
                ra = drv.rerun_allowed(drv.load_out(out), r1)
                self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 3), ra)
                p = _rsh(env, "rerun", "--arm", r1, "--confirm-first-author-go", "--confirm-dft-notified")
                self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                self.assertIn("--attempt 3", fake.sbatch_copy.read_text(encoding="utf-8"))
                self.assertEqual(fake.calls(), 1)
        with self.subTest("--run refuses a third run of an arm in the same pin (before any work)"):
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                r7 = drv.spec_by_tag()["R7"]["arm_id"]
                _v2_write(drv, out, {"R7": [_v2_att(drv, "R7", 1), _v2_att(drv, "R7", 2)]})
                with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--limit-s", "1", "--attempt", "3",
                                   "--arms", r7])
                self.assertEqual(rc, 2)
                self.assertFalse((out / r7 / "attempt_3").exists())


class TestR3V2Launch(unittest.TestCase):
    def test_60_start_binds_probe_to_current_launch(self) -> None:
        """R3T-P108 (Codex T108 · agy P2-01) + R3T-P302 (agy P3-01): the launch rule uses the launch's own values."""
        drv = _drv()
        go = ("start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed")

        def stored(steps, mem, workers=9, rss=0.2):
            return drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36], steps=steps, rss=rss),
                                      _probe_rec(48, drv.C0_PROBE_MS[48], steps=steps, rss=rss),
                                      workers=workers, slurm_mem_gb=mem, steps=steps)

        for label, (steps, mem, workers, rss), req_mem, want_rc in (
                ("control 32 GB", (200, 32, 9, 0.2), 32, 0),
                ("control 1 GB blocked", (200, 1, 9, 0.2), 1, 2),
                ("32 GB record, 1 GB launch", (200, 32, 9, 0.2), 1, 2),
                ("1-worker record, 9-worker launch", (200, 1, 1, 0.2), 1, 2),
                ("2-step record", (2, 32, 9, 0.2), 32, 2),
                ("agy P2-01: 4 GB RSS, 1 worker, 2 steps", (2, 32, 1, 4.0), 32, 2)):
            with self.subTest(label):
                with tempfile.TemporaryDirectory() as td:
                    tdp = Path(td)
                    fake = _FakeSlurm(tdp)
                    run_dir = tdp / "r3run"
                    run_dir.mkdir()
                    (run_dir / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
                    st = stored(steps, mem, workers, rss)
                    (run_dir / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
                    (run_dir / ".s3r3_probe_status").write_text(st["decision"] + "\n", encoding="utf-8")
                    env = _renv(tdp, fake, run_dir, {"S3R3_SLURM_MEM_GB": str(req_mem)})
                    p = _rsh(env, *go)
                    self.assertEqual(p.returncode, want_rc, p.stdout[-600:])
                    self.assertEqual(fake.calls(), 1 if want_rc == 0 else 0)
        with tempfile.TemporaryDirectory() as td:
            pth = Path(td) / "probe.json"
            ok = stored(200, 32)
            for key, value in (("probe_seed", 404), ("registration", "different"), ("decision", "LAUNCH_BLOCKED")):
                with self.subTest(read_probe=key):
                    pth.write_text(json.dumps({**ok, key: value}), encoding="utf-8")
                    self.assertEqual(drv.read_probe(pth), "FAIL")
        with self.subTest("multi-cluster job id: only the job number is kept (R3T-P302)"):
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                fake = _FakeSlurm(tdp)
                _mkexe(fake.bin / "sbatch", f'echo "$*" >> "{fake.sbatch_log}"\necho "999123;clusterx"\n')
                run_dir = tdp / "r3run"
                run_dir.mkdir()
                (run_dir / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
                st = stored(200, 32)
                (run_dir / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
                (run_dir / ".s3r3_probe_status").write_text(st["decision"] + "\n", encoding="utf-8")
                p = _rsh(_renv(tdp, fake, run_dir), *go)
                self.assertEqual(p.returncode, 0, p.stdout[-600:])
                self.assertEqual((run_dir / "jobid.txt").read_text(encoding="utf-8"), "999123\n")
        with self.subTest("the runner calls the driver in isolated mode only (R3T-P302)"):
            txt = RUNNER.read_text(encoding="utf-8")
            self.assertEqual(re.findall(r'"\$\{?PY\}?" +"\$\{?DRIVER\}?"', txt), [])
            self.assertGreaterEqual(len(re.findall(r'"\$\{?PY\}?" -I "\$\{?DRIVER\}?"', txt)), 6)
        # rerun = the same pre-submit checks as start (agy P2-01: slurm checks, driver --check) and the code pins (agy N07)
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = _renv(tdp, fake, run_dir)
            self.assertEqual(_rsh(env, "check").returncode, 0)
            out = run_dir / "out"
            vals = s202_values()
            suite = {t: [_v2_att(drv, t, 1, vals=vals, env=drv.env_record())] for t in TAGS}
            suite["R9"] = [{"attempt": 1, "receipt": None,
                            "run_record": run_record(drv, "R9", cause="TIME_LIMIT")}]
            _v2_write(drv, out, suite)
            (run_dir / "jobid.txt").write_text("999000\n", encoding="utf-8")
            r9 = drv.spec_by_tag()["R9"]["arm_id"]
            rgo = ("--confirm-first-author-go", "--confirm-dft-notified")
            with self.subTest("rerun refused when the qos is full"):
                fake.set("qos", "cpu-60 60")
                self.assertEqual(_rsh(env, "rerun", "--arm", r9, *rgo).returncode, 2)
                fake.set("qos", "cpu-60 20")
                self.assertEqual(fake.calls(), 0)
            with self.subTest("rerun refused when a pinned code file changed (agy N07)"):
                code = tdp / "code"
                tgz = tdp / "code.tgz"
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(_maker().main(["--make-code-tgz", str(tgz)]), 0)
                with tarfile.open(tgz, "r:gz") as tf:
                    tf.extractall(code, filter="data")
                g = code / "docs" / "reviews" / "coating_stage3b0_c0_diag_20261215" / "geom_s404_20261216.json"
                g.write_bytes(g.read_bytes() + b" ")
                envc = dict(env, S3R3_CODE_DIR=str(code))
                self.assertEqual(_rsh(envc, "rerun", "--arm", r9, *rgo).returncode, 2)
                self.assertEqual(fake.calls(), 0)
                # a shipped file only the runner's pins cover (the driver's --check and code pin do not read the replay
                # references) - mutation round 4: the geometry tamper above is also caught by the driver --check
                g.write_bytes(g.read_bytes()[:-1])
                ref = code / drv.REPLAY_REFS["R7"][0]
                ref.write_bytes(ref.read_bytes() + b" ")
                self.assertEqual(_rsh(envc, "rerun", "--arm", r9, *rgo).returncode, 2)
                self.assertEqual(fake.calls(), 0)
            with self.subTest("rerun allowed after the checks pass"):
                p = _rsh(env, "rerun", "--arm", r9, *rgo)
                self.assertEqual(p.returncode, 0, p.stdout[-600:])
                self.assertEqual(fake.calls(), 1)


class TestR3V2Accounting(unittest.TestCase):
    def test_61_accounting_failure_not_recorded(self) -> None:
        """R3T-P109 (Codex T109 · SELF-241): a failed or ambiguous accounting query never grants a rerun."""
        drv = _drv()
        spec = drv.spec_by_tag()["R1"]
        aid = spec["arm_id"]
        rgo = ("--confirm-first-author-go", "--confirm-dft-notified")
        for label, output, rc, want_rec, want_cls in (
                ("query failed, no output", "", 1, None, drv.CLASS_TECH_TOOL),
                ("query ok, OUT_OF_MEMORY", "OUT_OF_MEMORY|", 0, "OUT_OF_MEMORY", drv.CLASS_TECH_RESOURCE),
                ("query failed with partial TIMEOUT output", "TIMEOUT|", 1, None, drv.CLASS_TECH_TOOL),
                ("two different lines", "TIMEOUT|\nCOMPLETED|", 0, None, drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                with tempfile.TemporaryDirectory() as td:
                    tdp = Path(td)
                    fake = _FakeSlurm(tdp)
                    run_dir = tdp / "r3run"
                    run_dir.mkdir()
                    (run_dir / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
                    env = _renv(tdp, fake, run_dir)
                    (run_dir / "jobid.txt").write_text("999123\n", encoding="utf-8")
                    fake.set("jrc", "1")
                    rr = run_record(drv, "R1", cause="STARTED", job_id="999123")
                    d = run_dir / "out" / aid / "attempt_1"
                    d.mkdir(parents=True)
                    _tool_write(drv, d, [(drv.RUN_RECORD_NAME, rr)])
                    body = "".join(f"echo '{ln}'\n" for ln in output.split("\n")) if output else ""
                    _mkexe(fake.bin / "sacct", body + f"exit {rc}\n")
                    st = _rsh(env, "status")
                    self.assertEqual(st.returncode, 0, st.stdout + st.stderr)
                    acc = drv.load_accounting(run_dir / "out")
                    self.assertEqual(acc.get("999123"), want_rec, (st.stdout, acc))
                    self.assertEqual(drv.classify_attempt(None, rr, spec, accounting=acc)["class"], want_cls)
                    allowed = drv.rerun_allowed(drv.load_out(run_dir / "out"), aid, accounting=acc)["allowed"]
                    self.assertIs(allowed, want_cls == drv.CLASS_TECH_RESOURCE)
                    if want_cls != drv.CLASS_TECH_RESOURCE:
                        self.assertEqual(_rsh(env, "rerun", "--arm", aid, *rgo).returncode, 2)
                        self.assertEqual(fake.calls(), 0)
        with self.subTest("conflicting lines already in the accounting file = unresolved"):
            with tempfile.TemporaryDirectory() as td:
                out = Path(td)
                (out / drv.ACCOUNTING_NAME).write_text("999123 COMPLETED\n999123 TIMEOUT\n", encoding="utf-8")
                acc = drv.load_accounting(out)
                rr = run_record(drv, "R1", cause="STARTED", job_id="999123")
                self.assertEqual(drv.classify_attempt(None, rr, spec, accounting=acc)["class"], drv.CLASS_TECH_TOOL)


class TestR3V2Bundle(unittest.TestCase):
    def _out(self, drv, root: Path, *, r9=None) -> Path:
        out = root / "out"
        vals = s202_values()
        suite = {t: [_v2_att(drv, t, 1, vals=vals, env=drv.env_record())] for t in TAGS}
        if r9 is not None:
            suite["R9"] = r9
        _v2_write(drv, out, suite)
        return out

    def _bundle(self, drv, out: Path, run: Path) -> tuple[int, str, Path]:
        dest = run / "b.tgz"
        if dest.exists():
            dest.unlink()
        rc, msg = drv.make_bundle(out_dir=out, run_dir=run, dest=dest, partial=False, extra_paths=[], deny_tokens=[])
        return rc, msg, dest

    def _restore(self, dest: Path, where: Path) -> Path:
        with tarfile.open(dest, "r:gz") as tf:
            tf.extractall(where, filter="data")
        return where

    def test_62_bundle_roundtrip_keeps_class_and_exposure(self) -> None:
        """R3T-P110 (Codex T110 · agy P2-03) + R3T-P204 (agy P2-02): a verified bundle restores to the same summary."""
        drv = _drv()
        with self.subTest("control: PASS bundle restores to the same PASS"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = self._out(drv, root)
                summ = drv.make_summary(out, wall_s=1.0)
                rc, msg, dest = self._bundle(drv, out, root)
                self.assertEqual(rc, 0, msg)
                back = self._restore(dest, root / "back")
                again = drv.evaluate_r3(drv.load_out(back), accounting=drv.load_accounting(back))
                self.assertEqual((summ["verdict"], again["verdict"]), (drv.VERDICT_PASS, drv.VERDICT_PASS))
        with self.subTest("an unregistered folder: refused, or restored to the same TECH (Codex q5_bundle)"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = self._out(drv, root)
                (out / "extra").mkdir()
                summ = drv.make_summary(out, wall_s=1.0)
                self.assertEqual(summ["verdict"], drv.VERDICT_TECH)
                rc, msg, dest = self._bundle(drv, out, root)
                if rc == 0:
                    back = self._restore(dest, root / "back")
                    again = drv.evaluate_r3(drv.load_out(back), accounting=drv.load_accounting(back))
                    self.assertEqual(again["verdict"], drv.VERDICT_TECH)
                else:
                    self.assertEqual(rc, 2)
        for label, extra in (("Codex: old gates + a comparison value", {"gates": {"G3B0-R3-L": True},
                                                                         "report_only": {"x": {"rel_diff": 0.06234}}}),
                             ("agy P2-03: details + hypothetical table", {"details": {"C": {"P_bar_W": 0.4900950242573405}},
                                                                          "hypothetical_table": [{"id": "S1", "local": True}]})):
            with self.subTest(label):
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    tl = [{"attempt": 1, "receipt": None, "run_record": run_record(drv, "R9", cause="TIME_LIMIT")}]
                    out = self._out(drv, root, r9=tl)
                    summ = drv.make_summary(out, wall_s=1.0)
                    self.assertEqual(summ["verdict"], drv.VERDICT_TECH)
                    leaked = dict(summ, **extra)
                    (out / drv.SUMMARY_NAME).write_text(json.dumps(leaked), encoding="utf-8")
                    self.assertIs(drv.verify_summary(leaked, drv.load_out(out))["pass"], False)
                    with contextlib.redirect_stdout(io.StringIO()):
                        self.assertEqual(drv.main(["--verify-out", "--out", str(out)]), 2)
                    self.assertEqual(self._bundle(drv, out, root)[0], 2)
        with self.subTest("agy P2-02: OOM attempt 1 without a receipt, attempt 2 OK = a complete bundle"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                r9 = [{"attempt": 1, "receipt": None, "run_record": run_record(drv, "R9", cause="STARTED", job_id="900001")},
                      _v2_att(drv, "R9", 2, env=drv.env_record())]
                out = self._out(drv, root, r9=r9)
                (out / drv.ACCOUNTING_NAME).write_text("900001 OUT_OF_MEMORY\n", encoding="utf-8")
                summ = drv.make_summary(out, wall_s=1.0)
                self.assertEqual(summ["verdict"], drv.VERDICT_PASS, summ.get("arms"))
                rc, msg, dest = self._bundle(drv, out, root)
                self.assertEqual(rc, 0, msg)
                back = self._restore(dest, root / "back")
                self.assertIs(drv.verify_summary(json.loads((back / drv.SUMMARY_NAME).read_text(encoding="utf-8")),
                                                 drv.load_out(back), accounting=drv.load_accounting(back))["pass"], True)


class TestR3V2S404Guard(unittest.TestCase):
    def test_63_no_test_integrates_s404(self) -> None:
        """R3T-P111 (Codex T111 / SELF-246): the module guard is installed and refuses the s404 seed on the real core."""
        drv = _drv()
        self.assertTrue(_S404_GUARD.get("installed"), "setUpModule installs the guard")
        self.assertIs(getattr(drv.run_r3_arm, "s404_guard", False), True)
        self.assertIs(getattr(drv.run_smoke, "s404_guard", False), True)
        spec = drv.spec_by_tag()["R1"]
        self.assertEqual(spec["seed"], 404)
        eng = mock.Mock()
        eng.solver.model.E = cm.E_MOD
        before = _S404_GUARD["blocked"]
        with self.assertRaises(AssertionError) as cmx:
            drv.run_r3_arm(eng, spec)
        self.assertIn("S404_GUARD", str(cmx.exception))
        with self.assertRaises(AssertionError):
            drv.run_smoke(eng, cells=12, seed=404, phases=[("PINCH", 1, 0.1, 0.0, -cm.V_B)], y_blade0=r2.Y_BLADE0_R2,
                          y_b_end_snap=None)
        self.assertEqual(_S404_GUARD["blocked"], before + 2)
        with mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()):
            rec = drv.run_r3_arm(eng, spec)
        self.assertIsInstance(rec, dict, "the s404 wiring runs on a stand-in core (no MPM step)")
        # static: no other test asks for seed 404 in a smoke or arm call
        tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        hits = []
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef) and fn.name not in ("test_63_no_test_integrates_s404",):
                for node in ast.walk(fn):
                    if isinstance(node, ast.Call):
                        for kw in node.keywords:
                            if kw.arg == "seed" and isinstance(kw.value, ast.Constant) and kw.value.value == 404:
                                hits.append((fn.name, node.lineno))
        self.assertEqual(hits, [])


class TestR3V2MissingKeys(unittest.TestCase):
    def test_64_missing_required_keys_are_tech_tool(self) -> None:
        """R3T-P112 (agy P1-01): a missing key is a record defect, never an L FAIL by an empty all()."""
        drv = _drv()
        vals = s202_values()
        for label, fn in (("min_j_bn", lambda c: c.pop("min_j_bn")), ("min_am_jn_node_raw", lambda c: c.pop("min_am_jn_node_raw")),
                          ("min_am_jn_node", lambda c: c.pop("min_am_jn_node")),
                          ("both", lambda c: (c.pop("min_am_jn_node"), c.pop("min_am_jn_node_raw")))):
            with self.subTest(missing=label):
                res = classify(drv, "R3", make_receipt(drv, "R3", core_mut=fn))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res)
        recs = {t: make_receipt(drv, t, vals=vals[t], core_mut=(lambda c: c.pop("min_j_bn")) if t == "R3" else None) for t in TAGS}
        self.assertEqual(drv.evaluate_r3(suite_input(drv, recs))["verdict"], drv.VERDICT_TECH)
        # controls (agy N06): finite negative min_j_bn and a finite min_am_jn_node mismatch are L FAILs
        res = classify(drv, "R3", make_receipt(drv, "R3", core_mut=lambda c: c.__setitem__("min_j_bn", -1e-9)))
        self.assertEqual((res["class"], res["fail_gate"]), (drv.CLASS_FAIL, "L"), res)
        res = classify(drv, "R3", make_receipt(drv, "R3", core_mut=lambda c: c.update(min_am_jn_node=1e-3, min_am_jn_node_raw=2e-3)))
        self.assertEqual((res["class"], res["fail_gate"]), (drv.CLASS_FAIL, "L"), res)


class TestR3V2GateReport(unittest.TestCase):
    @_with_complete_env
    def test_65_early_exit_and_det_fail_gate_report(self) -> None:
        """R3T-P113 (agy P1-02 · P3-02): cells emptied by a confirmed cause are 'not computable', not a gate FAIL."""
        drv = _drv()
        vals = s202_values()
        info = {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]}
        for tag in ("R7", "R3"):
            with self.subTest(early_exit=tag):
                mut = early_stop_mut(drv, drv.spec_by_tag()[tag], "DOMAIN_EXIT_PINCH", 500, info)
                s = drv.evaluate_r3(suite_input(drv, {t: make_receipt(drv, t, vals=vals[t], core_mut=mut if t == tag else None)
                                                      for t in TAGS}))
                self.assertEqual(s["verdict"], drv.VERDICT_HOLD)
                self.assertEqual(s["reasons"], ["GATE_FAIL_L"], s["gates"])
                self.assertIs(s["details"]["L"][tag]["gate_L"], False)
                self.assertNotIn("TECH_TOOL", json.dumps(s["details"]["C"]))
        with self.subTest("R3 deterministic L FAIL (core exception twice, no core result)"):
            spec = drv.spec_by_tag()["R3"]
            ex = {"type": "ArithmeticError", "message": "nonfinite SE state", "first_repo_module": "scripts/coating_mpm_stage3b.py",
                  "first_repo_line": 1400, "first_repo_function": "_run_multifield_7disk_core", "timing": "IN_STEP",
                  "phase": "PINCH", "phase_step": 3, "steps_done": 3, "locked_core": True, "python_cause_type": None,
                  "wrapped_cause": None, "derived_from_nonfinite": False}
            inp = suite_input(drv, {t: make_receipt(drv, t, vals=vals[t]) for t in TAGS})
            inp[spec["arm_id"]] = [
                {"attempt": att,
                 "receipt": drv.build_receipt(spec, None, {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0,
                                                           "n_viol_b": 0,   # v2.6: report() writes the three counters
                                                           "real_projection_calls": 3, "extra_observation_calls": 6,
                                                           "calls_by_phase": {"PINCH": 3}},
                                              attempt=att, env=drv.env_record(), code=drv.code_sha256_record(),
                                              nonfinite_records=chain_step("K_after", "PINCH", 3, 3),   # v2.2 (N1) chain
                                              exception=ex, smoke=False),
                 "run_record": run_record(drv, "R3", attempt=att, cause="EXCEPTION", exception=ex), "receipt_sha256": f"sha{att}"}
                for att in (1, 2)]
            s = drv.evaluate_r3(inp)
            self.assertEqual(s["verdict"], drv.VERDICT_HOLD)
            self.assertEqual(s["reasons"], ["GATE_FAIL_L"], s["gates"])
            self.assertIs(s["details"]["L"]["R3"]["gate_L"], False)
            self.assertNotIn("TECH_TOOL", json.dumps(s["details"]["C"]))
            s7 = {r["id"]: r for r in s["hypothetical_table"]}["S7"]
            self.assertEqual(s7["local"], "NOT_COMPUTABLE", s7)


class TestR3V2LockedCore(unittest.TestCase):
    def test_66_locked_core_list_independent(self) -> None:
        """R3T-P203 (Codex T203 · Q4): 'locked core' = the 15 frozen runtime modules, written out independently."""
        drv = _drv()
        self.assertEqual(len(LOCKED_CORE_INDEPENDENT), 15)
        self.assertEqual(set(drv.LOCKED_CORE_FILES), set(LOCKED_CORE_INDEPENDENT))
        for rel in ("scripts/coating_mpm_stage3a.py", "scripts/coating_mpm_stage3b.py", "scripts/coating_mpm_impact_pilot.py",
                    "scripts/coating_mpm_stage3b_r2.py"):
            self.assertIn(rel, LOCKED_CORE_INDEPENDENT, "the registration's four")
        for rel in LOCKED_CORE_INDEPENDENT:
            self.assertEqual(_sha256(REPO / rel), drv.FROZEN_PINS[rel], rel)
        txt = README.read_text(encoding="utf-8")
        self.assertIn("동결 런타임 15", txt)


class TestR3V2Relay(unittest.TestCase):
    def test_67_deploy_return_repo_roundtrip(self) -> None:
        """R3T-P201 (Codex T201) + R3T-P110: deployed bundle -> return archive -> pinned repository give the same answer."""
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            code = run_dir / "code"
            tgz = tdp / "r3_code.tgz"
            mk = _maker()
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(mk.main(["--make-code-tgz", str(tgz)]), 0)
            with tarfile.open(tgz, "r:gz") as tf:
                tf.extractall(code, filter="data")
                names = {m.name for m in tf if m.isfile()}
            self.assertEqual(names, set(mk.CODE_PINS))
            for tag, (rel, _sha) in drv.REPLAY_REFS.items():
                self.assertIn(rel, names, f"replay reference for {tag} ships with the code")
            env = _renv(tdp, fake, run_dir, {"S3R3_CODE_DIR": str(code)})
            self.assertEqual(_rsh(env, "check").returncode, 0)
            out = run_dir / "out"
            vals = s202_values()
            _v2_write(drv, out, {t: [_v2_att(drv, t, 1, vals=vals, env=drv.env_record())] for t in TAGS})
            body = ("import sys; from pathlib import Path; sys.path.insert(0, str(Path('scripts').resolve())); "
                    "import coating_mpm_stage3b0_r3 as d; d.make_summary(Path(sys.argv[1]), wall_s=1.0)")
            subprocess.run([sys.executable, "-I", "-B", "-c", body, str(out)], cwd=code, check=True, timeout=1800)
            (run_dir / "launched.txt").write_text("all\n", encoding="utf-8")
            b = _rsh(env, "bundle")
            self.assertEqual(b.returncode, 0, b.stdout + b.stderr)
            back = tdp / "restored"
            with tarfile.open(run_dir / "r3_receipt.tgz", "r:gz") as tf:
                tf.extractall(back, filter="data")

            def verify(root: Path) -> int:
                return subprocess.run([sys.executable, "-I", "-B", str(root / DRIVER_REL), "--verify-out", "--out", str(back)],
                                      cwd=root, capture_output=True, text=True, timeout=1800).returncode

            self.assertEqual(verify(code), 0, "deployed copy")
            self.assertEqual(verify(REPO), 0, "pinned repository")
            stored = json.loads((back / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
            again = drv.evaluate_r3(drv.load_out(back), accounting=drv.load_accounting(back))
            self.assertEqual(stored["verdict"], again["verdict"])
            self.assertEqual(set(stored) - {"wall_s", "env", "code_sha256"}, set(again))
            self.assertEqual(stored["replay"], json.loads(json.dumps(again["replay"])))


class TestR3V2GatePaths(unittest.TestCase):
    def test_68_gate_fail_paths_and_s9_pairs(self) -> None:
        """R3T-P202 (Codex T202 · agy P2-06 N01-N05): each gate FAIL path and each S9 pair is seen by a test."""
        drv = _drv()
        vals = s202_values()
        base = {t: dict.fromkeys(drv.LOADS, 1.0) for t in TAGS}
        ctx = {"l_ok": True, "l_c_ok": {"all": True, "per_arm": {}}, "neg_ok": True, "nonzero_ok": True}
        for q, tag in (("P_bar_W", "R7"), ("P_bar_W", "R8"), ("P_dwell", "R7"), ("P_dwell", "R8")):
            with self.subTest(s9_pair=(q, tag)):
                v = copy.deepcopy(base)
                v[tag][q] = 1.06
                s9 = {r["id"]: r for r in drv.hypothetical_table(dict(ctx, values=v))}["S9"]
                self.assertIs(s9["local"], False, s9)
                self.assertEqual(s9["full"], drv.VERDICT_HOLD)
        with self.subTest("N01: S10 = 0.05 / 1.5 exactly (boundary 1.10332, 1.03332, 1.0)"):
            self.assertEqual(drv.S10_GA_FRAC, 0.05 / 1.5)
            self.assertIs(drv.eval_ladder(1.10332, 1.03332, 1.0, r_min=1.677, ga_frac=drv.S10_GA_FRAC)["pass"], True)
            self.assertIs(drv.eval_ladder(1.10332, 1.03332, 1.0, r_min=1.677, ga_frac=0.0333)["pass"], False)
        with self.subTest("N02: a replay mismatch with equal keys makes the arm TECH_TOOL inside the suite"):
            recs = {t: make_receipt(drv, t, vals=vals[t]) for t in TAGS}
            with mock.patch.object(drv, "replay_compare", return_value={"mode": "TECH_CHECK", "tech_class": drv.CLASS_TECH_TOOL}):
                s = drv.evaluate_r3(suite_input(drv, recs))
            self.assertEqual(s["verdict"], drv.VERDICT_TECH)
        with self.subTest("N03: a finite reaction-angle eps > 0 on a NEG arm is a NEG FAIL"):
            res = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c["bar_theta_react_total_deg"].__setitem__("eps", 1e-12)))
            self.assertEqual(res["class"], drv.CLASS_FAIL, res)
            self.assertIn("NEG_CONDITION", res["fail_reasons"])
        with self.subTest("N04: n_pinched_dwell_end = 0 is a C FAIL"):
            res = classify(drv, "R3", make_receipt(drv, "R3", core_mut=lambda c: c.__setitem__("n_pinched_dwell_end", 0)))
            self.assertIn("NONZERO_PINCH:n_pinched_dwell_end", res["fail_reasons"], res)
        with self.subTest("N05: a negative finite I_pinch is a C FAIL"):
            res = classify(drv, "R3", make_receipt(drv, "R3", core_mut=lambda c: c.__setitem__("I_pinch", -1e-6),
                                                   obs_mut=lambda o: o["loads_observed"].__setitem__("I_pinch", -1e-6)))
            self.assertIn("NONZERO_PINCH:I_pinch_negative", res["fail_reasons"], res)


class TestR3V2EnvChange(unittest.TestCase):
    def test_69_environment_change_runner_and_plan(self) -> None:
        """R3T-P107 Q5 (minimal): the nine-arm environment change - runner form, evaluator guards, plan edges."""
        drv = _drv()
        go = ("--confirm-first-author-go", "--confirm-dft-notified", "--confirm-env-change")
        vals = s202_values()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            env = _renv(tdp, fake, run_dir)
            self.assertEqual(_rsh(env, "check").returncode, 0)
            out = run_dir / "out"
            suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}   # first runs in the old environment
            suite["R1"] = [_v2_nan_load(drv, "R1", 1)]                    # one TECH-arm -> the suite is TECH
            _v2_write(drv, out, suite)
            (run_dir / "jobid.txt").write_text("999000\n", encoding="utf-8")
            with self.subTest("three confirmations and a one-word reason are required"):
                for args in ((*go[:2], "--reason", "synthetic_change"), (*go, "--reason", "two words"), go):
                    self.assertEqual(_rsh(env, "rerun-env", *args).returncode, 2, args)
                self.assertEqual(fake.calls(), 0)
            with self.subTest("allowed: nine arms, attempt 2, the reason written on the run line"):
                p = _rsh(env, "rerun-env", *go, "--reason", "synthetic_change")
                self.assertEqual(p.returncode, 0, p.stdout[-800:])
                self.assertEqual(fake.calls(), 1)
                sb = fake.sbatch_copy.read_text(encoding="utf-8") if fake.sbatch_copy.exists() else ""
                for needle in ("--arms all", "--attempt 2", "--env-change-reason synthetic_change", "--workers 9", " -I "):
                    self.assertIn(needle, sb)
            with self.subTest("once per folder"):
                self.assertEqual(_rsh(env, "rerun-env", *go, "--reason", "synthetic_change").returncode, 2)
                self.assertLessEqual(fake.calls(), 1)

        def check_rc(suite_over: dict) -> int:
            with tempfile.TemporaryDirectory() as td2:
                o = Path(td2) / "out"
                _v2_write(drv, o, suite_over)
                with contextlib.redirect_stdout(io.StringIO()):
                    return drv.main(["--env-change-check", "--out", str(o)])

        base = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        with self.subTest("--env-change-check: a TECH suite in another software environment is allowed"):
            self.assertEqual(check_rc({**base, "R1": [_v2_nan_load(drv, "R1", 1)]}), 0)
        with self.subTest("--env-change-check refuses a PASS suite (never after a verdict)"):
            self.assertEqual(check_rc(base), 2)
        with self.subTest("--env-change-check refuses when the software key did not change"):
            same = {t: [_v2_att(drv, t, 1, vals=vals, env=drv.env_record())] for t in TAGS}
            same["R1"] = [_v2_nan_load(drv, "R1", 1, env=drv.env_record())]
            self.assertEqual(check_rc(same), 2)
        with self.subTest("--env-change-check refuses when an arm already has a second run"):
            self.assertEqual(check_rc({**base, "R1": [_v2_nan_load(drv, "R1", 1), _v2_nan_load(drv, "R1", 2)]}), 2)
        with self.subTest("--run --env-change-reason refuses a PASS suite before any work (stand-in core)"):
            with tempfile.TemporaryDirectory() as td3:
                o = Path(td3) / "out"
                _v2_write(drv, o, base)
                with mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()), \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    rc = drv.main(["--run", "--out", str(o), "--workers", "1", "--limit-s", "1", "--attempt", "2",
                                   "--arms", "all", "--env-change-reason", "synthetic_change"])
                self.assertEqual(rc, 2)
                self.assertEqual(sorted(p.name for p in o.glob("*/attempt_2")), [])

        def change(first=None, second=None) -> dict:
            over = {t: [_v2_att(drv, t, 1, vals=vals), _v2_att(drv, t, 2, vals=vals, env=_V2_NEW_ENV, reason="synthetic_change")]
                    for t in TAGS}
            for t, att in (first or {}).items():
                over[t][0] = att
            for t, att in (second or {}).items():
                over[t][1] = att
            return over

        with self.subTest("v2.4 (Q1 · R3V23-P101): an old run without TECH (all OK but a first-run FAIL) is no eligible change"):
            # v2.3 expected (R3 FAIL, HOLD) - 'a first-run FAIL stands over the environment change'; that reading is
            # dropped (ratified Q1) and this old run has no unresolved TECH, so the second run is a history violation
            bad = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}})
            r = _v2_suite(drv, change(first={"R3": bad}))
            self.assertEqual((r["cls"]["R3"], r["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH), r["summary"].get("arms"))
            self.assertEqual(set(r["cls"].values()), {drv.CLASS_TECH_TOOL})
        with self.subTest("an attempt 2 in another pin is not an environment change"):
            a2 = _v2_att(drv, "R4", 2, vals=vals, env=_V2_NEW_ENV, reason="synthetic_change")
            _make_old_pin(drv, a2["receipt"], a2["run_record"])
            self.assertEqual(_v2_suite(drv, change(second={"R4": a2}))["verdict"], drv.VERDICT_TECH)
        with self.subTest("the same software key twice is not an environment change"):
            same2 = change()
            for t in TAGS:
                same2[t][1] = _v2_att(drv, t, 2, vals=vals, reason="synthetic_change")
            self.assertEqual(_v2_suite(drv, same2)["verdict"], drv.VERDICT_TECH)


class TestR3V2Forms(unittest.TestCase):
    def test_70_record_forms_pins_and_cli_guards(self) -> None:
        """v2 checks beyond the two windows' counterexamples (each removable check is seen by a test, R3T-P202)."""
        drv = _drv()
        vals = s202_values()
        T = drv.CLASS_TECH_TOOL

        def rr_same(rec, tag="R7"):
            rr = run_record(drv, tag, attempt=rec["attempt"])
            rr["env_key"] = copy.deepcopy(rec["env_key"])
            return rr

        forms = []
        rec = make_receipt(drv, "R7")
        rec["code_sha256"]["files"].pop(DRIVER_REL)
        forms.append(("receipt file list without the driver", rec))
        rec = make_receipt(drv, "R7")
        rec["env_key"]["cpu_model"] = "Other CPU"
        forms.append(("receipt key differs from its own environment record", rec))
        rec = make_receipt(drv, "R7")
        rec["nonfinite_dropped"] = -1
        forms.append(("negative dropped-record counter", rec))
        forms.append(("step record at phase step 0", make_receipt(drv, "R7", extra_records=[nf_step("j_bn", "PINCH", 0, 0)])))
        forms.append(("extra-call failure without a counted error", make_receipt(drv, "R7", obs_mut=lambda o: o.__setitem__(
            "extra_call_failures", [{"step": 7, "phase": "PINCH", "phase_step": 7, "which": "before", "type": "MemoryError"}]))))
        forms.append(("error counter above every call", make_receipt(drv, "R7", obs_mut=lambda o: o.__setitem__("memory_errors", 10 ** 9))))
        forms.append(("core load NaN with an observed string", make_receipt(
            drv, "R7", core_mut=lambda c: c.__setitem__("P_bar_W", float("nan")),
            obs_mut=lambda o: o["loads_observed"].__setitem__("P_bar_W", "CORRUPT"))))
        for label, rec in forms:
            with self.subTest(form=label):
                res = classify(drv, "R7", rec, rr_same(rec))
                self.assertEqual(res["class"], T, res["tech_reasons"])
        for label, key, value in (("extra run record field", "note", "x"), ("job id with a letter", "job_id", "12a"),
                                  ("reason with a space", "env_change_reason", "two words")):
            with self.subTest(run_record=label):
                rec = make_receipt(drv, "R7")
                rr = rr_same(rec)
                rr[key] = value
                self.assertEqual(classify(drv, "R7", rec, rr)["class"], T)
        with self.subTest("no receipt: a post-loop derivation claim cannot be re-derived"):
            ex = {"type": "TypeError", "message": "synthetic", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py", "first_repo_line": 593,
                  "first_repo_function": "run_stage3b_r2_cluster_arm", "timing": "POST_LOOP", "phase": None, "phase_step": None,
                  "steps_done": None, "locked_core": True, "python_cause_type": None, "wrapped_cause": None,
                  "derived_from_nonfinite": True}
            rr = run_record(drv, "R7", cause="EXCEPTION", exception=ex)
            self.assertEqual(drv.classify_attempt(None, rr, drv.spec_by_tag()["R7"])["class"], T)

        def res(cls, att, pin):
            ident = {"nonfinite_first": {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": "j_bn", "phase": "PINCH",
                                         "phase_step": 3, "step": 3, "kind": "nan"}}
            return {"class": cls, "attempt": att, "input_pin": pin, "env_key": dict(drv.env_key(drv.env_record())),
                    "identity": ident, "fail_gate": "L", "receipt_sha256": f"s{att}", "tech_reasons": [], "fail_reasons": []}

        with self.subTest("pins in interleaved blocks"):
            fin = drv.resolve_arm([res(drv.CLASS_TECH_RESOURCE, 1, "P"), res(T, 2, "Q"), res(drv.CLASS_OK, 3, "P")])
            self.assertEqual(fin["class"], T)
            # mutation round 4: back to a pin whose block closed TECH-tool (only the interleave rule sees this one)
            fin = drv.resolve_arm([res(T, 1, "P"), res(T, 2, "Q"), res(drv.CLASS_OK, 3, "P")])
            self.assertEqual(fin["class"], T)
        with self.subTest("an older pin its receipt does not prove"):
            a1 = _v2_att(drv, "R1", 1)
            a1["receipt"]["input_pin"] = a1["run_record"]["input_pin"] = "1" * 64
            r = _v2_suite(drv, {"R1": [a1, _v2_att(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (T, drv.VERDICT_TECH))
        with self.subTest("a new pin after an OK (no TECH-tool before it)"):
            a1 = _v2_att(drv, "R1", 1)
            _make_old_pin(drv, a1["receipt"], a1["run_record"])
            r = _v2_suite(drv, {"R1": [a1, _v2_att(drv, "R1", 2)]})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (T, drv.VERDICT_TECH))
        with self.subTest("the first run in a fixed pin after a proven older TECH-tool is allowed (attempt 2)"):
            a1 = _v2_att(drv, "R1", 1)
            a1["receipt"]["registration"] = "old_registration"
            _make_old_pin(drv, a1["receipt"], a1["run_record"])
            r = _v2_suite(drv, {"R1": [a1]})
            self.assertEqual((r["rerun"]["R1"]["allowed"], r["rerun"]["R1"].get("next_attempt")), (True, 2), r["rerun"]["R1"])
        with self.subTest("v2.4 (Q2 · R3V23-P102): a lone FAIL in another software environment = TECH-tool"):
            # v2.3 expected (R3 FAIL, HOLD) - 'a FAIL stands next to another software environment'; that reading is
            # dropped (ratified Q2): without an eligible nine-arm change another software key is a history violation
            bad = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}}, env=_V2_NEW_ENV)
            r = _v2_suite(drv, {"R3": [bad]})
            self.assertEqual((r["cls"]["R3"], r["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH))
            self.assertIn("SOFTWARE_KEY_DIFFERS_FROM_SUITE", r["summary"]["arms"][drv.spec_by_tag()["R3"]["arm_id"]]["reasons"])
        with self.subTest("--verify-out: an older-pin TECH-tool before a fixed-pin OK is history; an extra folder is not"):
            a1 = _v2_att(drv, "R1", 1)
            a1["receipt"]["registration"] = "old_registration"
            _make_old_pin(drv, a1["receipt"], a1["run_record"])
            r = _v2_suite(drv, {"R1": [a1, _v2_att(drv, "R1", 2)]})
            self.assertEqual((r["verdict"], r["verify_rc"]), (drv.VERDICT_PASS, 0))
            with tempfile.TemporaryDirectory() as td:
                o = Path(td)
                _v2_write(drv, o, {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS})
                (o / "extra").mkdir()
                drv.make_summary(o, wall_s=0)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(drv.main(["--verify-out", "--out", str(o)]), 2)
        with self.subTest("--run: an attempt that is not the arm's next folder number is refused (stand-in core)"):
            with tempfile.TemporaryDirectory() as td:
                o = Path(td) / "out"
                r7 = drv.spec_by_tag()["R7"]["arm_id"]
                with mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()), \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                    rc = drv.main(["--run", "--out", str(o), "--workers", "1", "--limit-s", "1", "--attempt", "2", "--arms", r7])
                self.assertEqual(rc, 2)
                self.assertFalse((o / r7 / "attempt_2").exists())
        with self.subTest("read_probe binds the record to the caller's workers / steps / job memory"):
            st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]),
                                    workers=9, slurm_mem_gb=32.0, steps=200)
            with tempfile.TemporaryDirectory() as td:
                pth = Path(td) / "probe.json"
                pth.write_text(json.dumps(st), encoding="utf-8")
                self.assertEqual(drv.read_probe(pth, workers=9, slurm_mem_gb=32.0, steps=200), "LAUNCH_OK")
                for kw in ({"workers": 1}, {"steps": 2}, {"slurm_mem_gb": 64.0}):
                    self.assertEqual(drv.read_probe(pth, **kw), "FAIL", kw)
        with self.subTest("--check refuses a locked-core list that is not the frozen runtime modules"):
            with mock.patch.object(drv, "LOCKED_CORE_FILES", frozenset(sorted(drv.LOCKED_CORE_FILES)[1:])):
                rc, rep = drv.cmd_check()
            self.assertEqual(rc, 2)
            self.assertIn("locked_core_list", rep["errors"])
        with self.subTest("the block maker refuses a runner that calls the driver without -I"):
            txt = RUNNER.read_text(encoding="utf-8").replace('"$PY" -I "$DRIVER" --check', '"$PY" "$DRIVER" --check', 1)
            self.assertTrue(any("isolated" in e for e in _maker().lint(txt)), "lint must name the missing -I")
        def runner_dir(td: str) -> tuple[_FakeSlurm, Path, dict]:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            (run_dir / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
            return fake, run_dir, _renv(tdp, fake, run_dir)

        with self.subTest("an unknown accounting state is not recorded"):
            with tempfile.TemporaryDirectory() as td:
                fake, run_dir, env = runner_dir(td)
                (run_dir / "jobid.txt").write_text("999123\n", encoding="utf-8")
                fake.set("jrc", "1")
                _mkexe(fake.bin / "sacct", "echo 'WEIRD_STATE|'\nexit 0\n")
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertIsNone(drv.load_accounting(run_dir / "out").get("999123"))
        with self.subTest("a non-numeric sbatch answer is not a job id"):
            with tempfile.TemporaryDirectory() as td:
                fake, run_dir, env = runner_dir(td)
                st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]),
                                        workers=9, slurm_mem_gb=32.0, steps=200)
                (run_dir / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
                (run_dir / ".s3r3_probe_status").write_text(st["decision"] + "\n", encoding="utf-8")
                _mkexe(fake.bin / "sbatch", f'echo "$*" >> "{fake.sbatch_log}"\necho "Submitted"\n')
                p = _rsh(env, "start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed")
                self.assertEqual(p.returncode, 2, p.stdout[-600:])
                self.assertFalse((run_dir / "jobid.txt").exists())


# ---------------------------------------------------------------------------
# Tool v2.1 (12-17 independent pre-attack R3PA-P101 / P201 / P202 / P301 / P303 / P306): tests first.
# R3PA-P302 / P304 / P305 are not fixed in v2.1 (README section 13 known limits).
# ---------------------------------------------------------------------------

_CONTRA = "NONFINITE_RECORD_CONTRADICTS_RECEIPT"
_R7_PLANNED = 105319


def _v21_contra(res: dict) -> list:
    """The record <-> receipt contradiction reasons (v2.1) of one classified attempt."""
    return [r for r in (res.get("tech_reasons_tool") or []) if str(r).startswith(_CONTRA)]


def _v21_twice(drv, tag: str, **kw) -> tuple[dict, dict]:
    """The same receipt form twice (attempts 1 and 2, one complete synthetic environment): first result + arm resolution."""
    res = []
    for att in (1, 2):
        rec = make_receipt(drv, tag, attempt=att, env=_V2_OLD_ENV, **kw)
        res.append(classify(drv, tag, rec, run_record(drv, tag, attempt=att, env=_V2_OLD_ENV)))
    return res[0], drv.resolve_arm(res)


def _v21_suite(drv, suite: dict) -> dict:
    """Exactly the given attempts on disk (no base arms added): verdict, per-arm resolution, verification, --verify-out."""
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        _v2_write(drv, root, suite)
        inp = drv.load_out(root)
        summ = drv.make_summary(root, wall_s=0)
        per = drv.resolve_suite(inp)["per_arm"]
        res = {"summary": summ, "verdict": summ["verdict"],
               "per_arm": {t: per[drv.spec_by_tag()[t]["arm_id"]] for t in TAGS},
               "verified": drv.verify_summary(summ, inp)["pass"]}
        res["cls"] = {t: res["per_arm"][t].get("class") for t in TAGS}
        with contextlib.redirect_stdout(io.StringIO()):
            res["verify_rc"] = drv.main(["--verify-out", "--out", str(root)])
        return res


def _v21_limit(drv, tag: str, env=None) -> dict:
    """Attempt 1 ended by the wall limit (run record only, no receipt) in the given (default: old synthetic) environment."""
    return {"attempt": 1, "receipt": None,
            "run_record": run_record(drv, tag, env=env if env is not None else _V2_OLD_ENV, cause="TIME_LIMIT")}


class TestR3V21StepRecords(unittest.TestCase):
    def test_71_step_record_bound_to_phase_table_and_calls(self) -> None:
        """R3PA-P101 (step site): a step record names a registered phase, one of the six read places (K_before ·
        K_after · j_bn · j_bt · W_b · w_blade), a place inside that phase (step = phase start + phase step - 1) and a
        step the observer reached (<= real projection calls).  Otherwise it is a record defect = TECH-tool, never
        TECH-arm evidence, never a deterministic FAIL (section 6-4: '표에 없는 사유 = TECH-도구' · 먼저 가르기 5 ·
        'FAIL 로 바꾸지 않는다')."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        all_exit = _all_exit_core(drv, spec, 91964)

        def set_all_exit(c, cc=all_exit):
            c.clear()
            c.update(copy.deepcopy(cc))

        bad = (
            ("C04a DWELL phase step 3340 written at a PINCH step", [nf_step("j_bn", "DWELL", 3340, 3)], None, "STEP_PLACE"),
            ("C04b phase not in the table", [nf_step("j_bn", "NOT_A_PHASE", 3, 3)], None, "STEP_PHASE"),
            ("C04c field that is not a step read place", [nf_step("no_such_field", "PINCH", 3, 3)], None, "STEP_FIELD"),
            ("C04d phase step past the phase, step past the plan",
             [nf_step("w_blade", "HOLD_FREE", 10 ** 6, _R7_PLANNED + 5)], None, "STEP_PLACE"),
            ("C04e PINCH phase step = PINCH length + 1", [nf_step("j_bn", "PINCH", 54963, 54963)], None, "STEP_PLACE"),
            ("C06 phase with a leading space", [nf_step("j_bn", " PINCH", 3, 3)], None, "STEP_PHASE"),
            ("RELEASE step = start + phase step (one past)", [nf_step("K_after", "RELEASE", 5, 61641 + 5)], None, "STEP_PLACE"),
            ("all disks exited at 91964: a HOLD_FREE step record after the last call",
             [nf_step("w_blade", "HOLD_FREE", 1, 91965)], set_all_exit, "STEP_AFTER_LAST_CALL"),
        )
        for label, recs, mut, code in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", core_mut=mut, extra_records=recs)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertIn(f"{_CONTRA}:{code}", r1["tech_reasons_tool"], r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        with self.subTest("control: a DWELL record at its own step (phase step 3339) stays TECH-arm; twice = deterministic FAIL"):
            # v2.2 (N1): the honest DWELL j_bn chain (W_b · w_blade NaN) with the null sums it leaves
            r1, fin = _v21_twice(drv, "R7", core_mut=null_blade_sums, extra_records=_r7_dwell_chain(3339))
            self.assertEqual(r1["class"], drv.CLASS_TECH_ARM, r1["tech_reasons"][:4])
            self.assertEqual(_v21_contra(r1), [])
            self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        with self.subTest("control: all disks exited at 91964, a RELEASE record at the last call stays TECH-arm"):
            r1, _fin = _v21_twice(drv, "R7", core_mut=lambda c: (set_all_exit(c), null_blade_sums(c)),
                                  extra_records=chain_step("K_after", "RELEASE", 30324, 91964))   # v2.2 (N1) chain
            self.assertEqual(r1["class"], drv.CLASS_TECH_ARM, r1["tech_reasons"][:4])
            self.assertEqual(_v21_contra(r1), [])


class TestR3V21ReturnRecords(unittest.TestCase):
    def test_72_return_and_observer_records_point_at_stored_nulls(self) -> None:
        """R3PA-P101 (return / observer sites): '반환값은 동결 정제기가 이미 null 로 바꿔 있다' (section 6-4) - a core /
        r2 / observer record points at a null leaf of the stored object; a sanitizer site outside the arm's two return
        points is an unknown source; the observer's own impulse record contradicts a finite observed I_pinch (any PINCH
        step) or a finite observed P_dwell (a DWELL step inside the mean window, observer without counted errors)."""
        drv = _drv()

        def no_nested(node):
            for ch in ast.iter_child_nodes(node):
                if not isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
                    yield ch
                    yield from no_nested(ch)

        def fn(rel, name):
            tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
            return next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)

        def sanitize_calls(node):
            return [n for n in no_nested(node) if isinstance(n, ast.Call)
                    and ((isinstance(n.func, ast.Name) and n.func.id == "_sanitize_json")
                         or (isinstance(n.func, ast.Attribute) and n.func.attr == "_sanitize_json"))]

        with self.subTest("frozen assumption: the core's return keys and r2's own keys are disjoint (no overwrite)"):
            core = fn("scripts/coating_mpm_stage3b.py", "_run_multifield_7disk_core")
            res_dicts = [n.value for n in no_nested(core) if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None
                         and any(isinstance(t, ast.Name) and t.id == "res"
                                 for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
            self.assertEqual(len(res_dicts), 1)
            self.assertIsInstance(res_dicts[0], ast.Dict)
            self.assertTrue(all(isinstance(k, ast.Constant) for k in res_dicts[0].keys))
            core_keys = {k.value for k in res_dicts[0].keys}
            r2f = fn("scripts/coating_mpm_stage3b_r2.py", "run_stage3b_r2_cluster_arm")
            upd = [n for n in no_nested(r2f) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                   and n.func.attr == "update" and isinstance(n.func.value, ast.Name) and n.func.value.id == "res_out"]
            self.assertEqual(len(upd), 1)
            d = upd[0].args[0]
            r2_keys = {k.value for k in d.keys if isinstance(k, ast.Constant)}
            spreads = [v for k, v in zip(d.keys, d.values) if k is None]
            self.assertEqual([getattr(v, "id", None) for v in spreads], ["pin_info"])
            pin_fn = fn("scripts/coating_mpm_stage3b_r2.py", "compute_pinched_subset_and_lambdas")
            pin_keys = {k.value for n in no_nested(pin_fn) if isinstance(n, ast.Return) and isinstance(n.value, ast.Dict)
                        for k in n.value.keys if isinstance(k, ast.Constant)}
            self.assertEqual(len(core_keys), 74)
            self.assertEqual(len(r2_keys | pin_keys), 23)
            self.assertEqual(core_keys & (r2_keys | pin_keys), set())
            stores = [n for n in list(no_nested(core)) + list(no_nested(r2f)) if isinstance(n, ast.Subscript)
                      and isinstance(n.ctx, ast.Store) and isinstance(n.value, ast.Name) and n.value.id in ("res", "res_out")]
            self.assertEqual(stores, [])
            self.assertEqual(len(sanitize_calls(core)), 1)
            self.assertEqual(len(sanitize_calls(r2f)), 1)

        n_dw = 6678
        bad = (
            ("C10 core record for a key the core never returned", [nf("no_such_key")], "CORE_RETURN_VALUE_NOT_NULL"),
            ("C10 core record P_bar_W, stored value finite", [nf("P_bar_W")], "CORE_RETURN_VALUE_NOT_NULL"),
            ("C10 core record n_attached, stored value 0", [nf("n_attached")], "CORE_RETURN_VALUE_NOT_NULL"),
            ("C10 observer record for a key the observer never reported",
             [nf("no_such_obs", site="observer", reason="NONFINITE_OBSERVER")], "OBSERVER_VALUE_NOT_NULL"),
            ("observer record loads_observed.P_bar_W, observed value finite",
             [nf("loads_observed.P_bar_W", site="observer", reason="NONFINITE_OBSERVER")], "OBSERVER_VALUE_NOT_NULL"),
            ("r2 record P_dwell, stored value finite", [nf("P_dwell", site="r2_return")], "R2_RETURN_VALUE_NOT_NULL"),
            ("C10 DWELL j_bn record inside the mean window, observed P_dwell finite",
             [_r7_dwell_nan(n_dw // 2 + 1)], "DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE"),
            ("PINCH j_bn record, observed I_pinch finite", [nf_step("j_bn", "PINCH", 2, 2)], "PINCH_IMPULSE_BUT_I_PINCH_FINITE"),
            ("a sanitizer site outside the arm's two return points", [nf("P_bar_W", site="other:helper")],
             "SITE_NOT_AN_ARM_SANITIZER"),
        )
        for label, recs, code in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", extra_records=recs)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertIn(f"{_CONTRA}:{code}", r1["tech_reasons_tool"], r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))

        def nan_core_obs(field):
            return {"core_mut": lambda c: c.__setitem__(field, float("nan")),
                    "obs_mut": lambda o: o["loads_observed"].__setitem__(field, float("nan"))}

        def pinch_nan(c):
            c.update(P_bar_W=-1.0, P_bar_W_half=-1.0, P_bar_W_double=-1.0, I_pinch=float("nan"))

        def pinch_nan_obs(o):
            o["loads_observed"].update(P_bar_W=-1.0, P_bar_W_half=-1.0, P_bar_W_double=-1.0, I_pinch=float("nan"))

        def mem_before(o):
            o["memory_errors"] = 1
            o["extra_call_failures"] = [{"step": 3, "phase": "PINCH", "phase_step": 3, "which": "before", "type": "MemoryError"}]

        def with_null_sums(kw):
            """v2.2 (N1): a step j_bn NaN = the honest chain (W_b · w_blade NaN) + the null sums it leaves."""
            mut = kw.get("core_mut")
            return {**kw, "core_mut": lambda c: ((mut(c) if mut else None), null_blade_sums(c))}

        controls = (
            ("core and observed P_bar_W NaN, their own records", nan_core_obs("P_bar_W"), [], drv.CLASS_TECH_ARM),
            ("DWELL window record with core and observed P_dwell NaN", with_null_sums(nan_core_obs("P_dwell")),
             _r7_dwell_chain(n_dw // 2 + 1), drv.CLASS_TECH_ARM),
            ("PINCH j_bn record with observed I_pinch NaN (test_30 form)",
             with_null_sums({"core_mut": pinch_nan, "obs_mut": pinch_nan_obs}), chain_step("j_bn", "PINCH", 2, 2),
             drv.CLASS_TECH_ARM),
            ("observer with a counted MemoryError: the window check is not applied (its DWELL series may be shifted)",
             with_null_sums({"obs_mut": mem_before}), _r7_dwell_chain(n_dw // 2 + 1), drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, recs, want in controls:
            with self.subTest(f"control: {label}"):
                res = classify(drv, "R7", make_receipt(drv, "R7", extra_records=recs, **kw))
                self.assertEqual(res["class"], want, res["tech_reasons"][:6])
                self.assertEqual(_v21_contra(res), [])
        case = TestR3V04PostLoop()
        for label, fake in (("core kp_cur NaN (completes)", _fake_core_factory(kp_cur=float("nan"))),
                            ("core L_c_theta_total NaN (r2 post-loop TypeError)", _fake_core_factory(nan_field="L_c_theta_total"))):
            with self.subTest(f"control, real recorders: {label}"):
                d2, rec = case._run(fake)
                self.assertTrue(any(r["site"] == "core_return" for r in rec["nonfinite_records"]))
                res = case._classify(d2, rec)
                self.assertEqual(_v21_contra(res), [], res["tech_reasons"][:6])


class TestR3V21SuiteRecords(unittest.TestCase):
    def test_73_record_defect_twice_is_tech_hold_not_gate_fail(self) -> None:
        """R3PA-P101 suite form (C04f · C10s): the same defective record on attempts 1 and 2 = 3B0_R3_TECH_HOLD with the
        arm TECH-tool, and --verify-out names it (v2: 3B0_R3_HOLD on a gate FAIL with --verify-out rc 0)."""
        drv = _drv()
        vals = s202_values()
        base = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        with self.subTest("control: nine clean arms = PASS, --verify-out rc 0"):
            r = _v21_suite(drv, base)
            self.assertEqual((r["verdict"], r["verified"], r["verify_rc"]), (drv.VERDICT_PASS, True, 0))
        c04f = [nf_step("no_such_field", "NOT_A_PHASE", 10 ** 6, _R7_PLANNED + 5)]
        cases = (("C04f R7: unknown field, phase and place on attempts 1 and 2", {"R7": c04f}),
                 ("C10s R3 core record P_bar_W (finite stored) + R8 core record n_attached (stored 0)",
                  {"R3": [nf("P_bar_W")], "R8": [nf("n_attached")]}))
        for label, bad in cases:
            with self.subTest(label):
                suite = dict(base)
                for t, recs in bad.items():
                    suite[t] = [_v2_att(drv, t, i, vals=vals, extra_records=recs) for i in (1, 2)]
                r = _v21_suite(drv, suite)
                self.assertEqual(r["verdict"], drv.VERDICT_TECH, (r["verdict"], r["summary"].get("reasons")))
                for t in bad:
                    self.assertEqual(r["cls"][t], drv.CLASS_TECH_TOOL, (t, (r["per_arm"][t].get("tech_reasons") or [])[:4]))
                self.assertIs(r["verified"], True)
                self.assertEqual(r["verify_rc"], 2)


class TestR3V21ObserverOnStep(unittest.TestCase):
    def test_74_on_step_memory_error_is_resource_with_its_place(self) -> None:
        """R3PA-P201: 'MemoryError = 어디서 났든 TECH-자원' (section 6-4) - a MemoryError inside on_step (the row's node
        count, after the phase's positive count and sum went up) is recorded with its step / phase / side; only that
        phase's row count and sum, the global total and that phase's maximum position are not compared (derived from
        the cause, 먼저 가르기 3).  Call counts are still compared."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        pinch = spec["phases"][0]
        sp = make_core(spec)["ledger_summary"]["sum_pos_blade"]
        entry = {"step": 7, "phase": "PINCH", "phase_step": 7, "which": "on_step", "type": "MemoryError"}
        with self.subTest("the observer records the on_step MemoryError with its place"):
            obs = drv.R3Observer(spec["phases"], sigma_y=cm.SIGMA_Y)
            obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
            obs.real_calls = 6
            wrapped = obs.wrap(lambda *a, **k: (0.0, 0.0))
            with mock.patch.object(cm, "grid_ke", side_effect=[0.0, sp]), \
                    mock.patch.object(drv.np, "count_nonzero", side_effect=MemoryError("synthetic")):
                wrapped(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, pinch[3], pinch[4], pinch[2], 600)
            st = obs.per_phase["PINCH"]
            self.assertEqual((obs.memory_errors, obs.internal_errors, st["n_w_blade_positive"], obs.pos_rows), (1, 0, 1, []))
            self.assertEqual(obs.extra_failures, [entry])

        def lost(o, ent=entry):
            o["memory_errors"] = 1
            o["extra_call_failures"] = [dict(ent)]
            o["extra_call_failures_dropped"] = 0
            st = o["per_phase"]["PINCH"]
            st["n_w_blade_positive"], st["sum_w_blade_positive"] = 1, sp

        with self.subTest("the receipt of that state = TECH-resource, one rerun in the same pin allowed"):
            rec = make_receipt(drv, "R7", rows=[], obs_mut=lost)
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:6])
            self.assertEqual(drv.resolve_arm([res])["next_action"], "RERUN_ONCE")
            ra = drv.rerun_allowed(suite_input(drv, {"R7": rec}), spec["arm_id"])
            self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)

        def more_calls(o):
            o["calls_by_phase"]["PINCH"] += 1

        def dwell_entry(o):
            o["extra_call_failures"][0] = {**entry, "step": 54963, "phase": "DWELL", "phase_step": 1}

        for label, mut in (("call count one too many", more_calls), ("the entry names a DWELL step, the lost row is PINCH", dwell_entry)):
            with self.subTest(f"control: {label} = TECH-tool"):
                rec = make_receipt(drv, "R7", rows=[], obs_mut=lambda o, m=mut: (lost(o), m(o)))
                self.assertEqual(classify(drv, "R7", rec)["class"], drv.CLASS_TECH_TOOL)

        # Added after the round-6 mutation check (README section 13-5): the internal-error place and the lost-row bounds.
        # One on_step failure loses at most the row of its own step (the phase count and sum went up first), so its
        # record explains at most one missing row in its own phase, and a phase with a kept row has a maximum position.
        with self.subTest("an on_step internal error is recorded with its place too (TECH-tool, not resource)"):
            obs = drv.R3Observer(spec["phases"], sigma_y=cm.SIGMA_Y)
            obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
            obs.real_calls = 6
            wrapped = obs.wrap(lambda *a, **k: (0.0, 0.0))
            with mock.patch.object(cm, "grid_ke", side_effect=[0.0, sp]), \
                    mock.patch.object(drv.np, "count_nonzero", side_effect=ValueError("synthetic")):
                wrapped(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, pinch[3], pinch[4], pinch[2], 600)
            self.assertEqual((obs.memory_errors, obs.internal_errors), (0, 1))
            self.assertEqual(obs.extra_failures, [{**entry, "type": "ValueError"}])

            def internal(o):
                lost(o, {**entry, "type": "ValueError"})
                o["memory_errors"], o["internal_errors"] = 0, 1

            self.assertEqual(classify(drv, "R7", make_receipt(drv, "R7", rows=[], obs_mut=internal))["class"], drv.CLASS_TECH_TOOL)

        w = 2.0 ** -80

        def lost_at(n_pos, kept_steps, lost_step, *, dropped=0, no_max=False):
            """PINCH: n_pos positive steps counted, rows kept at kept_steps (+ `dropped` dropped at the cap), one on_step
            MemoryError at lost_step; the phase sum and the totals count all n_pos steps."""
            total = n_pos * w

            def core_mut(c):
                set_ledger_positive(c, blade=total)

            def obs_mut(o):
                o["positive_rows_dropped"] = dropped
                st = o["per_phase"]["PINCH"]
                st["n_w_blade_positive"], st["sum_w_blade_positive"] = n_pos, total
                if no_max:
                    st.update(max_w_blade_positive=0.0, max_at_phase_step=None, max_at_step=None)
                o["sum_pos_blade_observed"] = total
                o["memory_errors"] = 1
                o["extra_call_failures"] = [{**entry, "step": lost_step, "phase_step": lost_step}]
                o["extra_call_failures_dropped"] = 0

            return make_receipt(drv, "R7", core_mut=core_mut, obs_mut=obs_mut, rows=[row("PINCH", k, k, w) for k in kept_steps])

        cap = drv.POS_ROW_CAP
        for label, kw, want in (
                ("count 3, rows 2, one lost-row record = TECH-resource", dict(n_pos=3, kept_steps=(3, 7), lost_step=5),
                 drv.CLASS_TECH_RESOURCE),
                ("count 3, rows 1 (two missing), one lost-row record = TECH-tool", dict(n_pos=3, kept_steps=(3,), lost_step=5),
                 drv.CLASS_TECH_TOOL),
                ("count 2, rows 1, one lost-row record, no maximum position although a row was kept = TECH-tool",
                 dict(n_pos=2, kept_steps=(3,), lost_step=5, no_max=True), drv.CLASS_TECH_TOOL),
                ("row cap reached: kept + dropped = count - 1 with one lost-row record = TECH-resource",
                 dict(n_pos=cap + 2, kept_steps=range(1, cap + 1), lost_step=cap + 2, dropped=1), drv.CLASS_TECH_RESOURCE),
                ("row cap reached: kept + dropped = count - 2 with one lost-row record = TECH-tool",
                 dict(n_pos=cap + 3, kept_steps=range(1, cap + 1), lost_step=cap + 2, dropped=1), drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                res = classify(drv, "R7", lost_at(**kw))
                self.assertEqual(res["class"], want, res["tech_reasons"][:6])


class TestR3V21RerunEnv(unittest.TestCase):
    def test_75_rerun_in_another_software_environment(self) -> None:
        """R3PA-P202: TECH-arm '같은 입력 · 같은 환경으로 한 번 다시' and the viewing boundary (another environment = all
        nine arms, reason before values, first author, once) - a same-pin rerun in another software key is TECH-tool
        (RERUN_ENV_DIFFERS), the rerun guards refuse it and point to --env-change-check; a valid nine-arm environment
        change is unchanged.  v2.4 (ratified Q2 · R3V23-P102): a FAIL in the other environment is TECH-tool as well
        (v2.3: 'it stands, with a note' - dropped); the E5 expectations below changed accordingly."""
        drv = _drv()
        vals = s202_values()
        lim = lambda t, env=None: _v21_limit(drv, t, env)  # noqa: E731
        cases = (("E1 nine TIME_LIMIT first runs, each rerun alone in another software key",
                  {t: [lim(t), _v2_att(drv, t, 2, vals=vals, env=_V2_NEW_ENV)] for t in TAGS}),
                 ("E2 nine TECH-arm first runs, each rerun alone in another software key",
                  {t: [_v2_nan_load(drv, t, 1, vals=vals), _v2_att(drv, t, 2, vals=vals, env=_V2_NEW_ENV)] for t in TAGS}))
        for label, suite in cases:
            with self.subTest(label):
                r = _v21_suite(drv, suite)
                self.assertEqual(r["verdict"], drv.VERDICT_TECH, (r["verdict"], r["cls"]))
                for t in TAGS:
                    self.assertIn("RERUN_ENV_DIFFERS", r["per_arm"][t].get("tech_reasons") or [], t)
                self.assertIs(r["verified"], True)
        e3 = {t: [_v2_att(drv, t, 1, vals=vals), _v2_att(drv, t, 2, vals=vals, env=_V2_NEW_ENV, reason="module_upgrade")]
              for t in TAGS}
        e3["R1"][0] = _v2_nan_load(drv, "R1", 1, vals=vals)
        for label, suite in (("E3 the valid nine-arm environment change (reason on every attempt 2)", e3),
                             ("same software key rerun after TIME_LIMIT", {t: [lim(t), _v2_att(drv, t, 2, vals=vals)] for t in TAGS})):
            with self.subTest(f"control: {label} = PASS"):
                r = _v21_suite(drv, suite)
                self.assertEqual(r["verdict"], drv.VERDICT_PASS, r["cls"])

        def la_fail(c):
            set_ledger_positive(c, blade=1.0e-10)

        e5 = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        e5["R1"] = [_v2_nan_load(drv, "R1", 1, vals=vals),
                    _v2_att(drv, "R1", 2, vals=vals, env=_V2_NEW_ENV, core_mut=la_fail, rows=[row("PINCH", 7, 7, 1.0e-10)])]
        r5 = _v21_suite(drv, e5)
        with self.subTest("E5 (v2.4 Q2): a FAIL in the other environment without an eligible change = TECH-tool"):
            # v2.3 expected (FAIL, HOLD) - 'a FAIL in the other environment stands (never turned into TECH)'
            self.assertEqual((r5["cls"]["R1"], r5["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH))
        with self.subTest("E5 (v2.4 Q2): RERUN_ENV_DIFFERS, no environment note"):
            # v2.3 expected rerun_env_note = RERUN_ENV_DIFFERS_FAIL_STANDS
            self.assertIn("RERUN_ENV_DIFFERS", r5["per_arm"]["R1"].get("tech_reasons") or [])
            self.assertEqual({k: r5["per_arm"]["R1"].get(k) for k in ("env_note", "rerun_env_note", "env_change_note")},
                             {"env_note": None, "rerun_env_note": None, "env_change_note": None})
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {**{t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}, "R1": [lim("R1")]})
            aid = drv.spec_by_tag()["R1"]["arm_id"]
            inp = drv.load_out(out)
            with self.subTest("control: the same software key - the rerun is allowed"):
                with mock.patch.object(drv, "env_record", lambda: dict(_V2_OLD_ENV)):
                    ra = drv.rerun_allowed(inp, aid)
                self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)
            with mock.patch.object(drv, "env_record", lambda: dict(_V2_NEW_ENV)):
                with self.subTest("rerun_allowed refuses another software key"):
                    ra = drv.rerun_allowed(inp, aid)
                    self.assertEqual((ra["allowed"], ra.get("reason")), (False, "RERUN_ENV_DIFFERS"), ra)
                with self.subTest("--run guard (run_attempt_problems)"):
                    self.assertIn(f"{aid}:RERUN_NOT_ALLOWED", drv.run_attempt_problems(inp, [drv.spec_by_tag()["R1"]], 2, None))
                with self.subTest("--rerun-check names the reason and the environment-change check"):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = drv.main(["--rerun-check", "--arm", aid, "--out", str(out)])
                    self.assertEqual(rc, 2, buf.getvalue())
                    self.assertIn("RERUN_ENV_DIFFERS", buf.getvalue())
                    self.assertIn("--env-change-check", buf.getvalue())
                with self.subTest("--run refuses before any folder or worker"):
                    calls: list = []
                    with mock.patch.object(drv, "_run_one_worker", lambda t: calls.append(t) or (t[0]["arm_id"], "STUB")), \
                            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        rc = drv.main(["--run", "--out", str(out), "--attempt", "2", "--arms", aid, "--workers", "1",
                                       "--limit-s", "1"])
                    self.assertEqual((rc, len(calls)), (2, 0))
                    self.assertFalse((out / aid / "attempt_2").exists())
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {t: [lim(t)] for t in TAGS})
            with self.subTest("control: the nine-arm environment change path is unchanged (allowed in the new key)"):
                with mock.patch.object(drv, "env_record", lambda: dict(_V2_NEW_ENV)):
                    self.assertEqual(drv.run_attempt_problems(drv.load_out(out), drv.arm_specs(), 2, "module_upgrade"), [])


class TestR3V21LineEnds(unittest.TestCase):
    def test_76_patterns_refuse_a_trailing_line_break(self) -> None:
        """R3PA-P301: the five patterns (job id · reason · record site · hex64 · attempt folder) end at the end of the
        string; '$' also matched before a final line break."""
        drv = _drv()
        rec = make_receipt(drv, "R7")
        with self.subTest("run record job id '123\\n'"):
            self.assertEqual(classify(drv, "R7", rec, run_record(drv, "R7", job_id="123\n"))["class"], drv.CLASS_TECH_TOOL)
        with self.subTest("run record environment-change reason with a final line break"):
            res = classify(drv, "R7", rec, run_record(drv, "R7", env_change_reason="module_upgrade\n"))
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL)
        with self.subTest("--run guard: the reason form"):
            self.assertIn("ENV_CHANGE_REASON_FORM", drv.run_attempt_problems({}, drv.arm_specs(), 2, "module_upgrade\n"))
        with self.subTest("record site 'core_return\\n'"):
            res = classify(drv, "R7", make_receipt(drv, "R7", extra_records=[nf("P_bar_W", site="core_return\n")]))
            self.assertIn("NONFINITE_RECORD_INVALID", res["tech_reasons_tool"], res["tech_reasons"][:4])
        with self.subTest("hex64 and attempt folder name"):
            self.assertIs(drv._is_hex64("a" * 64 + "\n"), False)
            self.assertIsNone(drv.ATTEMPT_DIR_RE.match("attempt_1\n"))
        with self.subTest("load_out does not read a folder named 'attempt_1\\n' as attempt 1"):
            with tempfile.TemporaryDirectory() as td:
                aid = drv.spec_by_tag()["R7"]["arm_id"]
                d = Path(td) / aid / "attempt_1\n"
                d.mkdir(parents=True)
                (d / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
                got = drv.load_out(Path(td))
                self.assertIn(aid, got)
                self.assertEqual([e.get("attempt") for e in got[aid]], [])


class TestR3V21RowInts(unittest.TestCase):
    def test_77_row_integer_fields_are_native_ints(self) -> None:
        """R3PA-P303: a positive row's step, phase step and node count are native ints (not bool, not an integral float)."""
        drv = _drv()
        with self.subTest("control: the observer's own row"):
            self.assertEqual(classify(drv, "R7", make_receipt(drv, "R7"))["class"], drv.CLASS_OK)
        for key, val in (("n_mass_nodes", True), ("step", 7.0), ("phase_step", 7.0)):
            with self.subTest(field=key, value=val):
                rec = make_receipt(drv, "R7", obs_mut=lambda o, k=key, v=val: o["positive_rows"][0].__setitem__(k, v))
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
                self.assertIn("CROSSCHECK:positive_rows_consistent:ROW_INT_TYPE", res["tech_reasons_tool"])


class TestR3V21ArmsList(unittest.TestCase):
    def test_78_run_refuses_a_repeated_arm_id_before_any_work(self) -> None:
        """R3PA-P306: --arms with the same id twice is refused before the output folder or any worker."""
        drv = _drv()
        aid = drv.spec_by_tag()["R7"]["arm_id"]
        calls: list = []
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with mock.patch.object(drv, "_run_one_worker", lambda t: calls.append(t) or (t[0]["arm_id"], "STUB")), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--limit-s", "1", "--arms", f"{aid},{aid}"])
            self.assertEqual((rc, len(calls)), (2, 0))
            self.assertIn("more than once", err.getvalue())
            self.assertFalse(out.exists())


# ---------------------------------------------------------------------------
# v2.2 (2026-12-17): independent recheck of v2.1 (README section 14) - N1 (P1) the record chain of one projection
# call, the stored sums it makes non-finite and the leaves a record may point at; N2 (P2) the environment change after
# a tool fix; N4 · N5 · N6 (P3).  Tests first.

def _v22_sp(drv) -> float:
    """The synthetic R7 receipt's positive blade sum (one PINCH row, make_core default)."""
    return make_core(dict(drv.spec_by_tag()["R7"]))["ledger_summary"]["sum_pos_blade"]


def _v22_es(drv) -> float:
    """The synthetic R7 receipt's energy scale (L-B denominator floor)."""
    return make_core(dict(drv.spec_by_tag()["R7"]))["ledger_summary"]["e_scale"]


def _v22_obs_finite(drv, extra=None) -> dict:
    """make_receipt keywords: the observed positive sum finite with its own row (the kernel side is set separately)."""
    sp = _v22_sp(drv)

    def mut(o):
        o["sum_pos_blade_observed"] = sp
        if extra is not None:
            extra(o)
    return {"rows": [row("PINCH", 7, 7, sp)], "obs_mut": mut}


def _v22_fail_at(step: int, phase: str, phase_step: int, which: str, kind: str = "MemoryError"):
    """obs_mut part: one located observer failure (MemoryError -> memory_errors, any other type -> internal_errors)."""
    def mut(o):
        o["memory_errors" if kind == "MemoryError" else "internal_errors"] = 1
        o["extra_call_failures"] = [{"step": step, "phase": phase, "phase_step": phase_step, "which": which, "type": kind}]
        o["extra_call_failures_dropped"] = 0
    return mut


def _v22_codes(codes) -> list:
    return sorted(f"{_CONTRA}:{c}" for c in codes)


class TestR3V22StepChainSums(unittest.TestCase):
    def test_79_nonfinite_w_blade_record_needs_nonfinite_sums(self) -> None:
        """N1 (i) (recheck B1a · B1b, P1): a w_blade NaN / +inf step record is the cause of non-finite positive sums -
        the observer's (max(w, 0) = NaN / +inf, and every later sum) and the kernel's (sum_pos_blade · sum_pos_subproj ·
        cum_D_c: the same max(w, 0) and cum_D_c -= w_proj) - so a finite stored sum next to it is a record <-> receipt
        contradiction = TECH-tool (section 6-4 '실행 기록과 영수증의 모순 ... TECH-도구로 가장 앞선다'), never TECH-arm
        evidence, never a repeat FAIL.  A w_blade -inf (H7) leaves max(w, 0) = 0: unchanged.  The observer side is not
        compared at a step whose bookkeeping stopped on a located observer failure (MemoryError = TECH-resource
        wherever it occurs)."""
        drv = _drv()
        ker, obs_c = "W_BLADE_NONFINITE_BUT_KERNEL_SUM_FINITE", "W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE"
        nan = float("nan")
        k9 = chain_step("K_after", "PINCH", 9, 9)

        def kernel_nan(*keys):
            return lambda c: c["ledger_summary"].update({k: nan for k in keys})

        bad = (
            ("B1a lone w_blade NaN at PINCH 9, kernel and observed sums finite",
             {"extra_records": [nf_step("w_blade", "PINCH", 9, 9)]}, {ker, obs_c}),
            ("B1b lone w_blade +inf at PINCH 9, kernel and observed sums finite",
             {"extra_records": [nf_step("w_blade", "PINCH", 9, 9, "+inf")]}, {ker, obs_c}),
            ("K_after chain at PINCH 9, kernel sums null, observed sum finite",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv), "extra_records": k9}, {obs_c}),
            ("K_after chain at PINCH 9, observed sum NaN, kernel sums finite",
             {"obs_mut": lambda o: o.__setitem__("sum_pos_blade_observed", nan), "extra_records": k9}, {ker}),
            ("K_after chain at PINCH 9, kernel sum_pos_blade and cum_D_c NaN, sum_pos_subproj finite",
             {"core_mut": kernel_nan("sum_pos_blade", "cum_D_c"), "extra_records": k9}, {ker}),
            ("K_after chain at PINCH 9, kernel sum_pos_blade and sum_pos_subproj NaN, cum_D_c finite",
             {"core_mut": kernel_nan("sum_pos_blade", "sum_pos_subproj"), "extra_records": k9}, {ker}),
            ("an on_step MemoryError located at another step (5): the chain's own step still reached max(w, 0)",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(5, "PINCH", 5, "on_step")), "extra_records": k9},
             {obs_c}),
            ("v2.3 H7 form (v2.4 bundle 2, R3V23-P103): W_b +inf and w_blade -inf at PINCH 9 next to a finite cum_D_c (the "
             "kernel's cum_D_c -= w_proj makes it +inf)",
             {"extra_records": [nf_step("W_b", "PINCH", 9, 9, "+inf"), nf_step("w_blade", "PINCH", 9, 9, "-inf")]},
             {"W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE"}),
        )
        for label, kw, codes in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(sorted(_v21_contra(r1)), _v22_codes(codes), r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        controls = (
            ("H7: W_b +inf and w_blade -inf at PINCH 9, positive sums finite (max(-inf, 0) = 0), with the kernel ledger it "
             "leaves (v2.4 bundle 2: cum_w_b · max_w_b · cum_D_c +inf)",
             {"core_mut": _b2_h7_ledger,
              "extra_records": [nf_step("W_b", "PINCH", 9, 9, "+inf"), nf_step("w_blade", "PINCH", 9, 9, "-inf")]},
             drv.CLASS_TECH_ARM),
            ("K_before +inf -> w_blade -inf: positive sums finite, cum_D_c +inf",
             {"core_mut": lambda c: c["ledger_summary"].__setitem__("cum_D_c", math.inf),
              "extra_records": chain_step("K_before", "PINCH", 9, 9, "+inf", w_blade="-inf")}, drv.CLASS_TECH_ARM),
            ("H3: K_after chain at PINCH 9 with the null sums it leaves", {"core_mut": null_blade_sums, "extra_records": k9},
             drv.CLASS_TECH_ARM),
            ("RELEASE j_bn chain (phase step 5) with the null sums",
             {"core_mut": null_blade_sums, "extra_records": chain_step("j_bn", "RELEASE", 5, 61645)}, drv.CLASS_TECH_ARM),
            ("an on_step MemoryError located at the chain's own step: the observed sum may have stopped before max(w, 0)",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(9, "PINCH", 9, "on_step")), "extra_records": k9},
             drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, want in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        spec3 = drv.spec_by_tag()["R3"]
        ex = {"type": "ArithmeticError", "message": "nonfinite SE state", "first_repo_module": "scripts/coating_mpm_stage3b.py",
              "first_repo_line": 1400, "first_repo_function": "_run_multifield_7disk_core", "timing": "IN_STEP",
              "phase": "PINCH", "phase_step": 3, "steps_done": 3, "locked_core": True, "python_cause_type": None,
              "wrapped_cause": None, "derived_from_nonfinite": False}
        for label, extra, want, codes in (
                ("control: core exception receipt (no core result), minimal observer without a sum", {}, drv.CLASS_TECH_ARM, ()),
                ("core exception receipt with an observed sum 0.0 next to the w_blade NaN", {"sum_pos_blade_observed": 0.0},
                 drv.CLASS_TECH_TOOL, (obs_c,))):
            with self.subTest(label):
                obs = {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0,
                       "real_projection_calls": 3, "extra_observation_calls": 6, "calls_by_phase": {"PINCH": 3},   # v2.6
                       **extra}
                rec = drv.build_receipt(spec3, None, obs, attempt=1, env=drv.env_record(), code=drv.code_sha256_record(),
                                        nonfinite_records=chain_step("K_after", "PINCH", 3, 3), exception=ex, smoke=False)
                res = classify(drv, "R3", rec, run_record(drv, "R3", cause="EXCEPTION", exception=ex))
                self.assertEqual(res["class"], want, res["tech_reasons"][:6])
                self.assertEqual(sorted(_v21_contra(res)), _v22_codes(codes))


class TestR3V22StepChainLinks(unittest.TestCase):
    def test_80_step_record_chain_of_one_projection_call(self) -> None:
        """N1 (ii) (recheck B1c · B2a · B2b, P1): one projection call is one chain of reads - a non-finite j_bn / j_bt
        makes W_b = j_bt vx - j_bn vy non-finite (0 x inf = NaN too), and a non-finite j · K · W_b makes w_blade =
        (K_after - K_before) - W_b non-finite; the observer writes them in the same call.  A lone upstream record (no W_b
        / no w_blade at its step) is a record defect = TECH-tool - unless that step's bookkeeping stopped on a located
        observer failure (a K read that failed leaves K = None and the call ends before W_b) or the record list was cut
        at its cap at that step.  The recheck's H5 literal form (a lone DWELL j_bn record) is not an observer output; its
        honest form H5' carries the chain (test_87)."""
        drv = _drv()
        nb, nw = "STEP_CHAIN_NO_W_B", "STEP_CHAIN_NO_W_BLADE"
        nan = float("nan")
        bad = (
            ("B1c lone K_before NaN at PINCH 9", {"extra_records": [nf_step("K_before", "PINCH", 9, 9)]}, {nw}),
            ("B2a lone RELEASE j_bn NaN (phase step 5)", {"extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, {nb, nw}),
            ("B2b lone HOLD_FREE j_bt NaN (phase step 3)", {"extra_records": [nf_step("j_bt", "HOLD_FREE", 3, 91967)]},
             {nb, nw}),
            ("RELEASE j_bn and w_blade without W_b, null sums",
             {"core_mut": null_blade_sums,
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645), nf_step("w_blade", "RELEASE", 5, 61645)]}, {nb}),
            ("lone RELEASE W_b +inf (phase step 7)", {"extra_records": [nf_step("W_b", "RELEASE", 7, 61647, "+inf")]}, {nw}),
            ("recheck H5 literal form: lone DWELL window j_bn NaN, core and observed P_dwell NaN, sums finite",
             {"core_mut": lambda c: c.__setitem__("P_dwell", nan),
              "obs_mut": lambda o: o["loads_observed"].__setitem__("P_dwell", nan),
              "extra_records": [_r7_dwell_nan(3340)]}, {nb, nw}),
            ("a 'before' MemoryError located at another step (61646) does not excuse a lone j_bn at 61645",
             {**_v22_obs_finite(drv, _v22_fail_at(61646, "RELEASE", 6, "before")),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, {nb, nw}),
            # mutation round 7 (Z12): the DWELL-end KE frame read counts its error without an entry and stops no step
            ("a DWELL-end KE frame-read MemoryError (counted, no entry) is located: a lone RELEASE j_bn stays a defect",
             {"obs_mut": lambda o: o.update({"ke_over_e_tot_dwell_last_step_start": None,
                                             "ke_status": "READ_ERROR:MemoryError", "memory_errors": 1}),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, {nb, nw}),
        )
        for label, kw, codes in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(sorted(_v21_contra(r1)), _v22_codes(codes), r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        controls = (
            ("RELEASE full chain (phase step 5) with the null sums",
             {"core_mut": null_blade_sums, "extra_records": chain_step("j_bn", "RELEASE", 5, 61645)}, drv.CLASS_TECH_ARM),
            ("RELEASE lone j_bn + 'before' MemoryError located at that step (K_before = None: the call ends before W_b)",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(61645, "RELEASE", 5, "before")),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, drv.CLASS_TECH_RESOURCE),
            ("RELEASE j_bn and W_b + on_step MemoryError located at that step (stopped before w_blade)",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(61645, "RELEASE", 5, "on_step")),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645), nf_step("W_b", "RELEASE", 5, 61645)]},
             drv.CLASS_TECH_RESOURCE),
            ("RELEASE lone j_bn + 'after' ValueError located at that step (observer internal error = TECH-tool by its "
             "own counter, not a record contradiction)",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(61645, "RELEASE", 5, "after", "ValueError")),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, drv.CLASS_TECH_TOOL),
            ("a counted observer MemoryError without a place (its entry lost): the chains are not read",
             {"core_mut": null_blade_sums, **_v22_obs_finite(drv, lambda o: o.__setitem__("memory_errors", 1)),
              "extra_records": [nf_step("j_bn", "RELEASE", 5, 61645)]}, drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, want in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        phases7 = drv.spec_by_tag()["R7"]["phases"]
        with self.subTest("the record list cut at its cap (5000 step records): the last step's chain may be cut"):
            rec = make_receipt(drv, "R7", core_mut=null_blade_sums)
            recs = [r for s in range(1, 2500) for r in chain_step("K_after", "PINCH", s, s)]
            recs += [nf_step("K_before", "PINCH", 2500, 2500), nf_step("K_after", "PINCH", 2500, 2500)]
            self.assertEqual(len(recs), drv.NONFINITE_CAP)
            self.assertEqual(drv.record_receipt_problems(rec, recs, phases7), [])
            self.assertEqual(drv.record_receipt_problems(rec, recs[2:], phases7), [nw])
        with self.subTest("control, real observer: its own records of a small run agree with its own report"):
            phases = [("PINCH", 3, 0.1, 0.0, -cm.V_B), ("DWELL", 2, 0.1, 0.0, 0.0), ("RELEASE", 3, 0.1, 0.0, cm.V_B),
                      ("HOLD_FREE", 2, 0.1, 0.0, 0.0)]
            obs = drv.R3Observer(phases, sigma_y=cm.SIGMA_Y)
            obs.e_scale, obs.e_scale_status = 7.0 * cm.U_REF, "OK"
            inf = math.inf
            ret = iter([(nan, 0.0), (0.5, 0.0), (0.5, 0.0), (0.0, inf), (0.0, 0.0), (inf, 0.0), (nan, 0.0), (0.0, 0.0),
                        (0.0, 0.0), (0.0, 0.0)])
            ke = [1.0, 1.0, inf, 1.0] + [1.0] * 8 + [MemoryError("synthetic"), 1.0] + [1.0] * 6
            wrapped = obs.wrap(lambda *a, **k: next(ret))
            with mock.patch.object(cm, "grid_ke", side_effect=ke):
                for _name, n, dt, vx, vy in phases:
                    for _ in range(n):
                        wrapped(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, vx, vy, dt, 600)
            rep = obs.report()
            self.assertEqual((obs.real_calls, obs.memory_errors, obs.internal_errors), (10, 1, 0))
            self.assertEqual([(r["step"], r["path"], r["kind"]) for r in obs.nonfinite_records], [
                (1, "j_bn", "nan"), (1, "W_b", "nan"), (1, "w_blade", "nan"), (2, "K_before", "+inf"), (2, "w_blade", "-inf"),
                (4, "j_bt", "+inf"), (4, "W_b", "nan"), (4, "w_blade", "nan"), (6, "j_bn", "+inf"), (6, "W_b", "-inf"),
                (6, "w_blade", "+inf"), (7, "j_bn", "nan")])
            recs = obs.nonfinite_records + drv.nonfinite_walk(rep, site="observer", reason="NONFINITE_OBSERVER")
            self.assertIn("per_phase.RELEASE.ulp_ratio_at_max", [r["path"] for r in recs])
            self.assertEqual(drv.record_receipt_problems({"observer": s3b._sanitize_json(rep), "core_result_raw": None},
                                                         recs, phases), [])


class TestR3V22ObserverLeaves(unittest.TestCase):
    def test_81_observer_record_only_at_a_leaf_that_can_be_nonfinite(self) -> None:
        """N1 (iii) (recheck B4, P1): an observer record points at a stored null the observer's own arithmetic can have
        made from a non-finite value (a positive sum / maximum, its W_b or ULP ratio once that phase has a maximum, a load
        or series cell its phase has fed, a positive row value, the KE ratio it computed) - a record at an integer, a
        position, a phase's maximum fields when that phase has no maximum, a ULP ratio over K_before = 0 or a KE ratio it
        never computed is a record defect = TECH-tool, never TECH-arm evidence, never a repeat FAIL.  A counted observer
        error relaxes only the rule that needs a finished maximum update (the ULP ratio next to its K_before)."""
        drv = _drv()
        code = "OBSERVER_RECORD_AT_NON_VALUE_LEAF"

        def obs_rec(path):
            return [nf(path, site="observer", reason="NONFINITE_OBSERVER")]

        def ke_not_found(o):
            o["ke_over_e_tot_dwell_last_step_start"] = None
            o["ke_status"] = "CORE_FRAME_NOT_FOUND"

        def mem_before(o):
            o["memory_errors"] = 1
            o["extra_call_failures"] = [{"step": 3, "phase": "PINCH", "phase_step": 3, "which": "before", "type": "MemoryError"}]

        bad = (
            ("B4 HOLD_FREE max_at_phase_step (an integer position)", {}, "per_phase.HOLD_FREE.max_at_phase_step"),
            ("B4 PINCH ulp_ratio_at_max (K_before at the maximum = 0: None by construction)", {},
             "per_phase.PINCH.ulp_ratio_at_max"),
            ("RELEASE ulp_ratio_at_max (no maximum in that phase)", {}, "per_phase.RELEASE.ulp_ratio_at_max"),
            ("HOLD_FREE k_before_at_max (no maximum in that phase)", {}, "per_phase.HOLD_FREE.k_before_at_max"),
            ("KE ratio never computed (core frame not found)", {"obs_mut": ke_not_found}, "ke_over_e_tot_dwell_last_step_start"),
            ("KE ratio never computed, with a counted observer MemoryError (the read sets the ratio and its status together)",
             {"obs_mut": lambda o: (ke_not_found(o), mem_before(o))}, "ke_over_e_tot_dwell_last_step_start"),
            ("DWELL n_mass_nodes_at_max (an integer) - also with a counted observer MemoryError", {"obs_mut": mem_before},
             "per_phase.DWELL.n_mass_nodes_at_max"),
        )
        for label, kw, path in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", extra_records=obs_rec(path), **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(_v21_contra(r1), [f"{_CONTRA}:{code}"], r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        es = _v22_es(drv)

        def ulp_inf(o):
            o["per_phase"]["PINCH"]["ulp_ratio_at_max"] = math.inf
            o["n_viol_b"] = 1
            o["viol_rows"] = [{"phase": "PINCH", "phase_step": 7, "step": 7, "w_blade": 1e-15, "w_b": 0.0}]
            o["ratio_max_b"] = drv.la_b_ratio(1e-15, 0.0, es)

        def ke_nan(o):
            o["ke_over_e_tot_dwell_last_step_start"] = float("nan")

        controls = (
            ("ULP ratio +inf over the smallest K_before (w 1e-15 / ulp(5e-324) overflows; L-A fails as well)",
             {"core_mut": lambda c: set_ledger_positive(c, blade=1e-15),
              "rows": [row("PINCH", 7, 7, 1e-15, k_before=5e-324)], "obs_mut": ulp_inf}, drv.CLASS_TECH_ARM),
            ("KE ratio NaN that the observer computed (status OK)", {"obs_mut": ke_nan}, drv.CLASS_TECH_ARM),
            ("a counted observer MemoryError: a record at PINCH ulp_ratio_at_max is not refused (v2.4 bundle 2: of the "
             "one kind the ratio can take, +inf)",
             {"obs_mut": mem_before, "extra_records": [nf("per_phase.PINCH.ulp_ratio_at_max", "+inf", site="observer",
                                                          reason="NONFINITE_OBSERVER")]}, drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, want in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))


class TestR3V22ReturnLeaves(unittest.TestCase):
    def test_82_return_record_at_a_non_float_leaf(self) -> None:
        """N1 (iv) (recheck B3, P1): domain_exit_info holds a phase name, integer steps / disk ids and a reason string,
        and a per-disk entry's id / category / step / phase / exit fields are integers or strings - the frozen sanitizer
        cannot have nulled a non-finite value there, so a core / r2 return record at such a leaf is a record defect =
        TECH-tool, also in a receipt without a core result (exception).  adhesion.T_coh (a float, null on its own branch)
        stays a known limit (README section 14-5)."""
        drv = _drv()
        code = "RETURN_RECORD_AT_NON_FLOAT_LEAF"
        bad = (
            ("B3 core record at domain_exit_info (stored null: no exit)", [nf("domain_exit_info")]),
            ("r2 record at domain_exit_info", [nf("domain_exit_info", site="r2_return")]),
            ("core record at per_disk_separation[3].exit_step", [nf("per_disk_separation[3].exit_step")]),
            ("core record at per_disk_separation[0].exit_phase", [nf("per_disk_separation[0].exit_phase")]),
        )
        for label, recs in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", extra_records=recs)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(_v21_contra(r1), [f"{_CONTRA}:{code}"], r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        case = TestR3V04PostLoop()
        d2, rec = case._run(_fake_core_factory(nan_field="L_c_theta_total"))
        with self.subTest("control: the r2 post-loop exception receipt (no core result) as recorded = TECH-arm"):
            self.assertIsNone(rec["core_result_raw"])
            self.assertEqual(case._classify(d2, rec)["class"], d2.CLASS_TECH_ARM)
        with self.subTest("the same receipt with a core record at domain_exit_info appended = TECH-tool"):
            r2c = copy.deepcopy(rec)
            r2c["nonfinite_records"].append(nf("domain_exit_info"))
            res = case._classify(d2, r2c)
            self.assertEqual(res["class"], d2.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertIn(f"{_CONTRA}:{code}", res["tech_reasons_tool"])
        with self.subTest("control: a core record at adhesion.T_coh (a float, null on its own branch) = known limit"):
            r1, _fin = _v21_twice(drv, "R7", extra_records=[nf("adhesion.T_coh")])
            self.assertEqual(r1["class"], drv.CLASS_TECH_ARM)
            self.assertEqual(_v21_contra(r1), [])


class TestR3V22EnvChangeAfterToolFix(unittest.TestCase):
    def test_83_env_change_refused_when_first_runs_are_in_an_older_pin(self) -> None:
        """N2 (recheck (e), P2): the nine-arm environment change is counted in one pin with the first runs (section 6-4
        '환경 교체도 같은 핀의 횟수에 넣는다') - first runs in an older pin (a tool fix since) cannot make a valid change
        (the evaluation would read every arm ENV_CHANGE_INVALID / PINS_DIFFER = TECH_HOLD), so the check refuses before
        any work with one reason and the guidance: (가) the last software environment still there -> the rerun there,
        (나) not -> no registered path = first author.  The single-arm rerun hint no longer points to an environment
        change that would be refused.  First runs in the current pin keep the environment change."""
        drv = _drv()
        vals = s202_values()

        def tool_obs(o):
            o["internal_errors"] = 1
            o["extra_call_failures"] = [{"step": 3, "phase": "PINCH", "phase_step": 3, "which": "before", "type": "ValueError"}]

        def old_pin_att(tag, **kw):
            a = _v2_att(drv, tag, 1, vals=vals, **kw)
            _make_old_pin(drv, a["receipt"], a["run_record"])
            return a

        first = {t: [old_pin_att(t)] for t in TAGS}
        first["R1"] = [old_pin_att("R1", obs_mut=tool_obs)]
        r1_id = drv.spec_by_tag()["R1"]["arm_id"]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _v2_write(drv, root, first)
            inp = drv.load_out(root)
            with self.subTest("setup: R1 TECH-tool in the older pin (FIX_TOOL_NEW_PIN)"):
                fin = drv.resolve_suite(inp)["per_arm"][r1_id]
                self.assertEqual((fin["class"], fin["next_action"]), (drv.CLASS_TECH_TOOL, "FIX_TOOL_NEW_PIN"))
            with self.subTest("control: in the last software environment the fixed-pin rerun of R1 is allowed (attempt 2)"):
                with mock.patch.object(drv, "env_record", lambda: dict(_V2_OLD_ENV)):
                    ra = drv.rerun_allowed(inp, r1_id)
                self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)
            with mock.patch.object(drv, "env_record", lambda: dict(_V2_NEW_ENV)):
                with self.subTest("env_change_allowed_now refuses with one reason and the guidance"):
                    chk = drv.env_change_allowed_now(inp)
                    self.assertEqual((chk["allowed"], chk["errors"]), (False, ["FIRST_RUN_PIN_NOT_CURRENT"]), chk)
                    self.assertIn("(가)", chk.get("guide") or "")
                    self.assertIn("(나)", chk.get("guide") or "")
                with self.subTest("--env-change-check: rc 2, line 1 names the reason and the guidance"):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = drv.main(["--env-change-check", "--out", str(root)])
                    line = (buf.getvalue().splitlines() or [""])[0]
                    self.assertEqual(rc, 2, buf.getvalue())
                    self.assertTrue(line.startswith("ENV_CHANGE_REFUSED"), line)
                    for needle in ("FIRST_RUN_PIN_NOT_CURRENT", "(가)", "(나)"):
                        self.assertIn(needle, line)
                with self.subTest("--run guard (run_attempt_problems) names it"):
                    self.assertIn("FIRST_RUN_PIN_NOT_CURRENT",
                                  drv.run_attempt_problems(inp, drv.arm_specs(), 2, "module_upgrade"))
                with self.subTest("--run --env-change-reason refuses before any folder, worker or summary"):
                    calls: list = []
                    with mock.patch.object(drv, "_run_one_worker", lambda t: calls.append(t) or (t[0]["arm_id"], "STUB")), \
                            contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        rc = drv.main(["--run", "--out", str(root), "--attempt", "2", "--env-change-reason", "module_upgrade",
                                       "--workers", "1", "--limit-s", "1"])
                    self.assertEqual((rc, len(calls)), (2, 0))
                    self.assertEqual(sorted(str(p) for p in root.glob("*/attempt_2")), [])
                    self.assertFalse((root / drv.SUMMARY_NAME).exists())
                with self.subTest("rerun_allowed in the new key: RERUN_ENV_DIFFERS with the last-environment hint"):
                    ra = drv.rerun_allowed(inp, r1_id)
                    self.assertEqual((ra["allowed"], ra.get("reason"), ra.get("hint")),
                                     (False, "RERUN_ENV_DIFFERS", "RERUN_IN_LAST_SOFTWARE_ENV"), ra)
                    self.assertIn("(가)", ra.get("guide") or "")
                with self.subTest("--rerun-check line 1 does not point to --env-change-check"):
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = drv.main(["--rerun-check", "--arm", r1_id, "--out", str(root)])
                    line = (buf.getvalue().splitlines() or [""])[0]
                    self.assertEqual(rc, 2, buf.getvalue())
                    self.assertNotIn("--env-change-check", line)
                    self.assertIn("RERUN_IN_LAST_SOFTWARE_ENV", line)
                    self.assertIn("(가)", line)   # mutation round 7 (Z29): the guidance on the same line
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _v2_write(drv, root, {t: [_v21_limit(drv, t)] for t in TAGS})
            inp = drv.load_out(root)
            with mock.patch.object(drv, "env_record", lambda: dict(_V2_NEW_ENV)):
                with self.subTest("control: nine first runs in the current pin - the environment change stays allowed"):
                    chk = drv.env_change_allowed_now(inp)
                    self.assertEqual((chk["allowed"], chk["errors"]), (True, []), chk)
                    self.assertNotIn("guide", chk)
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = drv.main(["--env-change-check", "--out", str(root)])
                    self.assertEqual((rc, buf.getvalue().splitlines()[0]), (0, "ENV_CHANGE_ALLOWED max_attempts_in_pin=1"))


class TestR3V22LineEnds(unittest.TestCase):
    def test_84_normal_null_and_message_patterns_end_at_the_string_end(self) -> None:
        """N4 (recheck P3): the normal-null list and the frozen post-loop message patterns end at the end of the string
        ('$' also matched before a final line break) - a key 'domain_exit_info\\n' is not the normal null, and a frozen
        message with a line break added is not the frozen message (its derivation flag is then not reproduced)."""
        drv = _drv()
        samples = ("domain_exit_info", "adhesion.T_coh", "per_disk_separation[*].exit_step", "L_c_theta_over_L_c_jn",
                   "ke_over_e_tot_pinched_release_start")
        self.assertEqual(len(drv._NORMAL_NULL_RE), len(samples))
        for rx, s in zip(drv._NORMAL_NULL_RE, samples):
            with self.subTest(pattern=rx.pattern):
                self.assertTrue(rx.match(s))
                self.assertIsNone(rx.match(s + "\n"))
        with self.subTest("normal_null and the two message patterns"):
            self.assertIs(drv.normal_null("domain_exit_info\n"), False)
            self.assertTrue(drv._PER_DISK_MSG.match("invalid per-disk input at disk 3"))
            self.assertIsNone(drv._PER_DISK_MSG.match("invalid per-disk input at disk 3\n"))
            self.assertTrue(drv._LATTICE_MSG[0].match("non-finite xy"))
            self.assertIsNone(drv._LATTICE_MSG[0].match("non-finite xy\n"))
        with self.subTest("a core key 'domain_exit_info\\n' with a null value = null source unknown (TECH-tool)"):
            res = classify(drv, "R7", make_receipt(drv, "R7", core_mut=lambda c: c.__setitem__("domain_exit_info\n", None)))
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertIn("NULL_SOURCE_UNKNOWN:domain_exit_info\n", res["tech_reasons_tool"])
        case = TestR3V04PostLoop()
        for label, fake in (("DWELL-end jn NaN, 'non-finite jn' (r2 L215)", _fake_core_factory(dwell_jn=[0.01, float("nan")])),
                            ("RELEASE first-step KE NaN, 'invalid per-disk input at disk d' (r2 L347)",
                             _fake_core_factory(release_v_nan=True))):
            d2, rec = case._run(fake)
            with self.subTest(f"control: {label} as recorded = TECH-arm"):
                self.assertEqual(case._classify(d2, rec)["class"], d2.CLASS_TECH_ARM)
            with self.subTest(f"{label} with a line break added to the stored message = TECH-tool"):
                r2c = copy.deepcopy(rec)
                r2c["exception"]["message"] += "\n"
                res = case._classify(d2, r2c)
                self.assertEqual(res["class"], d2.CLASS_TECH_TOOL, res["tech_reasons"][:4])
                self.assertIn("EXCEPTION_DERIVED_FLAG_NOT_REPRODUCED", res["tech_reasons_tool"])


class TestR3V22ObserverInts(unittest.TestCase):
    def test_85_observer_integer_fields_are_native_ints(self) -> None:
        """N5 (recheck P3): the observer's call counts, per-phase counts and maximum positions are native ints (a
        position may be None) - an integral float (7.0) is not the observer's value = TECH-tool, like True already was."""
        drv = _drv()
        with self.subTest("control: the observer's own report"):
            self.assertEqual(classify(drv, "R7", make_receipt(drv, "R7"))["class"], drv.CLASS_OK)

        def per_phase(key, val=None):
            def mut(o):
                st = o["per_phase"]["PINCH"]
                st[key] = float(st[key]) if val is None else val
            return mut

        def top(key):
            return lambda o: o.__setitem__(key, float(o[key]))

        cases = (
            ("per_phase.PINCH.max_at_phase_step", per_phase("max_at_phase_step", 7.0)),
            ("per_phase.PINCH.max_at_step", per_phase("max_at_step", 7.0)),
            ("per_phase.PINCH.n_mass_nodes_at_max", per_phase("n_mass_nodes_at_max", 100.0)),
            ("per_phase.PINCH.calls", per_phase("calls")),
            ("per_phase.PINCH.n_jbn_positive", per_phase("n_jbn_positive")),
            ("real_projection_calls", top("real_projection_calls")),
            ("extra_observation_calls", top("extra_observation_calls")),
            ("calls_by_phase.PINCH", lambda o: o["calls_by_phase"].__setitem__("PINCH", float(o["calls_by_phase"]["PINCH"]))),
        )
        for path, mut in cases:
            with self.subTest(path):
                res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=mut))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
                self.assertIn(f"OBSERVER_INT_TYPE:{path}", res["tech_reasons_tool"])
        with self.subTest("a bool maximum position (mutation round 7, Z39: True is an int subclass)"):
            res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=per_phase("max_at_phase_step", True)))
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertIn("OBSERVER_INT_TYPE:per_phase.PINCH.max_at_phase_step", res["tech_reasons_tool"])


class TestR3V22EnvNotes(unittest.TestCase):
    def test_86_fail_stands_notes_reach_the_summary(self) -> None:
        """N6 (recheck P3, reading (c)): a FAIL that stands next to another software environment (a single-arm rerun in
        another key, an arm whose key differs from the suite's, a first-run FAIL under a valid nine-arm change) carries
        its notes in the summary JSON as well (the arm entry's env_notes, as the resolution recorded them: the arm's own
        note first, then the suite key note), not only in the in-memory arm result; an arm entry without such a note is
        unchanged (no env_notes key).  pin_note (a FAIL standing over a new pin) is not an environment note (README
        section 14-5).  v2.2 implementation: the first-run FAIL under a valid change also differs from the suite's
        software key (its final run is the old-key first run) - both notes (expectation corrected, README 14-3).
        v2.4 (ratified Q1 · Q2; R3V23-P101 · P102, Codex Q6 'V23-P102로 대체 시험 필요'): the same three inputs no longer
        stand as FAILs with notes - a FAIL in another software key without an eligible change is TECH-tool (Q2), and the
        third input's old run has no TECH, so its second run is no eligible change (Q1); no env_notes anywhere.  The new
        reading is tested in test_95 · test_96 · test_98."""
        drv = _drv()
        vals = s202_values()

        def la_fail(c):
            set_ledger_positive(c, blade=1.0e-10)

        base = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        aid7 = drv.spec_by_tag()["R7"]["arm_id"]
        r7 = [_v2_nan_load(drv, "R7", 1, vals=vals),
              _v2_att(drv, "R7", 2, vals=vals, env=_V2_NEW_ENV, core_mut=la_fail, rows=[row("PINCH", 7, 7, 1.0e-10)])]
        with self.subTest("v2.4 Q2: R7 TECH-arm, then a FAIL in another software key = TECH-tool, no notes"):
            # v2.3 expected HOLD with R7 FAIL and env_notes [RERUN_ENV_DIFFERS_FAIL_STANDS, SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS]
            r = _v21_suite(drv, {**base, "R7": r7})
            self.assertEqual((r["verdict"], r["cls"]["R7"]), (drv.VERDICT_TECH, drv.CLASS_TECH_TOOL))
            self.assertIn("RERUN_ENV_DIFFERS", r["per_arm"]["R7"].get("tech_reasons") or [])
            self.assertNotIn("env_notes", r["summary"]["arms"][aid7])
            self.assertEqual((r["verified"], r["verify_rc"]), (True, 0))
        with self.subTest("v2.4 Q2: the same with R1 ended by the wall limit = TECH summary, no notes"):
            # v2.3 expected the same two notes kept in the TECH summary
            r = _v21_suite(drv, {**base, "R7": r7, "R1": [_v21_limit(drv, "R1")]})
            self.assertEqual((r["verdict"], r["cls"]["R7"]), (drv.VERDICT_TECH, drv.CLASS_TECH_TOOL))
            self.assertNotIn("env_notes", r["summary"]["arms"][aid7])
            self.assertIs(r["verified"], True)
        with self.subTest("v2.4 Q1: a first-run FAIL beside an old run without TECH: no eligible change, TECH-tool"):
            # v2.3 expected (R3 FAIL, HOLD) with env_notes [FIRST_RUN_FAIL_STANDS, SOFTWARE_KEY_DIFFERS_FROM_SUITE_FAIL_STANDS]
            over = {t: [_v2_att(drv, t, 1, vals=vals), _v2_att(drv, t, 2, vals=vals, env=_V2_NEW_ENV, reason="synthetic_change")]
                    for t in TAGS}
            over["R3"][0] = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}})
            r = _v21_suite(drv, over)
            aid3 = drv.spec_by_tag()["R3"]["arm_id"]
            self.assertEqual((r["cls"]["R3"], r["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH))
            self.assertEqual((r["per_arm"]["R3"].get("tech_reasons") or [""])[0], "ENV_CHANGE_NOT_ELIGIBLE_OLD_RUN_NOT_TECH")
            self.assertNotIn("env_notes", r["summary"]["arms"][aid3])
            self.assertEqual((r["verified"], r["verify_rc"]), (True, 0))
        with self.subTest("control: nine clean arms = PASS, no env_notes key in any arm entry"):
            r = _v21_suite(drv, base)
            self.assertEqual(r["verdict"], drv.VERDICT_PASS)
            self.assertEqual([a for a in r["summary"]["arms"].values() if "env_notes" in a], [])


class TestR3V22HonestForms(unittest.TestCase):
    def test_87_honest_records_keep_their_class(self) -> None:
        """Recheck honest controls (H1-H7, with H5' = H5's honest chain; a MemoryError counted without a place; the wall
        limit): no record <-> receipt contradiction and the v2.1 class; a TECH-arm twice = deterministic FAIL."""
        drv = _drv()
        n_dw = 6678
        nan = float("nan")

        def nan_core_obs(field):
            return {"core_mut": lambda c: c.__setitem__(field, nan),
                    "obs_mut": lambda o: o["loads_observed"].__setitem__(field, nan)}

        def obs_sum_nan(o):
            o["sum_pos_blade_observed"] = nan

        def ke_mem(o):
            o["ke_over_e_tot_dwell_last_step_start"] = None
            o["ke_status"] = "READ_ERROR:MemoryError"
            o["memory_errors"] = 1

        cases = (
            ("H1 plain", {}, drv.CLASS_OK),
            ("H2 core and observed P_bar_W NaN (their own records)", nan_core_obs("P_bar_W"), drv.CLASS_TECH_ARM),
            ("H3 K_after and w_blade NaN at PINCH 9 with the null totals (test_18 form)",
             {"core_mut": null_blade_sums, "rows": [], "obs_mut": obs_sum_nan,
              "extra_records": chain_step("K_after", "PINCH", 9, 9)}, drv.CLASS_TECH_ARM),
            ("H5' DWELL window j_bn NaN chain with core and observed P_dwell NaN and the null totals",
             {"core_mut": lambda c: (c.__setitem__("P_dwell", nan), null_blade_sums(c)),
              "obs_mut": lambda o: o["loads_observed"].__setitem__("P_dwell", nan),
              "extra_records": _r7_dwell_chain(n_dw // 2 + 1)}, drv.CLASS_TECH_ARM),
            ("H6 RELEASE j_bn NaN chain (phase step 5) with the null totals",
             {"core_mut": null_blade_sums, "rows": [], "obs_mut": obs_sum_nan,
              "extra_records": chain_step("j_bn", "RELEASE", 5, 61645)}, drv.CLASS_TECH_ARM),
            ("H7 W_b +inf and w_blade -inf at PINCH 9, positive totals finite, with the kernel ledger it leaves (v2.4 "
             "bundle 2: cum_w_b · max_w_b · cum_D_c +inf)",
             {"core_mut": _b2_h7_ledger,
              "extra_records": [nf_step("W_b", "PINCH", 9, 9, "+inf"), nf_step("w_blade", "PINCH", 9, 9, "-inf")]},
             drv.CLASS_TECH_ARM),
            ("DWELL-end KE frame read MemoryError (counted without a place)", {"obs_mut": ke_mem}, drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, want in cases:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        with self.subTest("wall limit (run record only) = TECH-resource"):
            res = classify(drv, "R7", None, run_record(drv, "R7", cause="TIME_LIMIT"))
            self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:4])


class TestR3V22SuiteRecords(unittest.TestCase):
    def test_88_new_record_defects_twice_are_tech_hold(self) -> None:
        """N1 suite form: the recheck's B1a (R7) · B4 (R3) · B3 (R8) on attempts 1 and 2 = 3B0_R3_TECH_HOLD with those
        arms TECH-tool and --verify-out naming them (v2.1: 3B0_R3_HOLD with a deterministic L FAIL each)."""
        drv = _drv()
        vals = s202_values()
        bad = {"R7": [nf_step("w_blade", "PINCH", 9, 9)],
               "R3": [nf("per_phase.HOLD_FREE.max_at_phase_step", site="observer", reason="NONFINITE_OBSERVER")],
               "R8": [nf("domain_exit_info")]}
        suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        for t, recs in bad.items():
            suite[t] = [_v2_att(drv, t, i, vals=vals, extra_records=recs) for i in (1, 2)]
        r = _v21_suite(drv, suite)
        self.assertEqual(r["verdict"], drv.VERDICT_TECH, (r["verdict"], r["summary"].get("reasons")))
        for t in bad:
            self.assertEqual(r["cls"][t], drv.CLASS_TECH_TOOL, (t, (r["per_arm"][t].get("tech_reasons") or [])[:4]))
        self.assertIs(r["verified"], True)
        self.assertEqual(r["verify_rc"], 2)


# ---------------------------------------------------------------------------
# v2.3 (2026-12-17): independent recheck of v2.2 (README section 15) - R3R2-P201 (recheck RC2-01: P3 in the report,
# P2 by its class rule = the ledger grade; a v2.2 regression: a scheduler signal / Ctrl-C inside the last projection
# call's bookkeeping cuts its record chain), R3R2-P202 (RC2-02: a remaining N1 cell, the parent item's P1 rule in the
# report, ledger P2: per-disk return leaves that are null or finite by construction), R3R2-P301 (RC2-04, P3: three
# leaf-rule test gaps).  R3R2-P203 (RC2-03, sums non-finite with no cause record) stays a known limit.  Tests first;
# the round-8 mutation list then added two guard inputs (test_89 last 'stays' form, test_92 com_v component unit).

_R7_R5 = 61645   # R7 RELEASE phase step 5 (RELEASE = global steps 61641 ... 91964)
_V23_PHASES = [("PINCH", 3, 0.1, 0.0, -cm.V_B), ("DWELL", 2, 0.1, 0.0, 0.0), ("RELEASE", 3, 0.1, 0.0, cm.V_B),
               ("HOLD_FREE", 2, 0.1, 0.0, 0.0)]


def _v23_signal_ex(drv, kind: str = "TerminationSignal") -> dict:
    """The exception record of a run ended by the worker's SIGTERM handler (TerminationSignal) or by Ctrl-C."""
    exc_type = drv.TerminationSignal if kind == "TerminationSignal" else KeyboardInterrupt
    try:
        raise exc_type("SIGTERM")
    except BaseException as exc:  # noqa: BLE001 - attributed as the arm runner does
        return drv.attribute_exception(exc, core_returned=False)


def _v23_kernel_ex(kind: str = "ArithmeticError") -> dict:
    """A locked-core exception record in RELEASE (not a signal): ArithmeticError = TECH-arm, MemoryError = TECH-resource."""
    return {"type": kind, "message": "synthetic", "first_repo_module": "scripts/coating_mpm_stage3b.py",
            "first_repo_line": 1400, "first_repo_function": "_run_multifield_7disk_core", "timing": "IN_STEP",
            "phase": "RELEASE", "phase_step": 5, "steps_done": _R7_R5, "locked_core": True, "python_cause_type": None,
            "wrapped_cause": None, "derived_from_nonfinite": False}


def _v23_exc_receipt(drv, tag: str, recs: list, *, calls="last", ex=None, obs_extra=None, attempt: int = 1,
                     env=None) -> tuple[dict, dict]:
    """An exception receipt (no core result) with a minimal observer and its run record (cause from the status).
    calls = the observer's real projection calls ('last' = the last step with a record, None = not reported)."""
    spec = drv.spec_by_tag()[tag]
    ex = ex if ex is not None else _v23_signal_ex(drv)
    e = env if env is not None else _V2_OLD_ENV
    obs = {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0}
    if calls == "last":
        calls = max(r["step"] for r in recs if r.get("site") == "step")
    if calls is not None:
        obs["real_projection_calls"] = calls
        if type(calls) is int and calls >= 0:
            # v2.4 bundle 2 (R3R3-P201): with them the honest counters of `calls` calls - 2 KE reads per call and the
            # schedule's calls per phase up to that step (obs_extra may replace them)
            obs["extra_observation_calls"] = 2 * calls
            obs["calls_by_phase"] = {k: v for k, v in drv.expected_calls(calls, None, spec["phases"])["per_phase"].items()
                                     if v > 0}
    obs.update(obs_extra or {})
    rec = drv.build_receipt(spec, None, obs, attempt=attempt, env=e, code=drv.code_sha256_record(),
                            nonfinite_records=recs, exception=ex, smoke=False)
    rr = run_record(drv, tag, attempt=attempt, cause=drv.cause_from_status(rec["status"]), exception=ex, env=e)
    return rec, rr


def _v23_phase_max(phase: str, at_step: int, *, k_before=0.0, phase_step=None) -> dict:
    """obs_extra: one phase entry whose maximum is at `at_step` (k_before_at_max given, ULP ratio null = its record's place)."""
    return {"per_phase": {phase: {"calls": 3, "n_jbn_positive": 0, "max_jbn": 0.0, "n_w_blade_positive": 2,
                                  "sum_w_blade_positive": 3e-15, "max_w_blade_positive": 2e-15,
                                  "max_at_phase_step": phase_step, "max_at_step": at_step, "k_before_at_max": k_before,
                                  "w_b_at_max": 0.0, "n_mass_nodes_at_max": 100, "ulp_ratio_at_max": None}}}


def _v23_obs_rec(path: str) -> dict:
    return nf(path, site="observer", reason="NONFINITE_OBSERVER")


class _SigFloat(float):
    """A float whose float() conversion raises the worker's TerminationSignal (as the handler running at that call)."""

    def __float__(self):
        raise _drv().TerminationSignal("SIGTERM")


def _v23_real_obs(drv, *, signal_after=None, max_update=False, e_scale=7.0 * cm.U_REF, ke=None):
    """The real observer over the small phase table (fake projection, no engine).  signal_after = a record field: call
    2 returns j_bn = NaN and a TerminationSignal is raised right after that field's record (the handler runs at the next
    check after the record call).  max_update: call 1 = a positive w over K_before = 5e-324 (its ULP ratio overflows to
    +inf), call 2 = a larger w over K_before = 0.0 whose W_b float() raises inside the maximum update (after
    k_before_at_max is replaced).  Returns (report, own records, exception record or None)."""
    obs = drv.R3Observer(_V23_PHASES, sigma_y=cm.SIGMA_Y)
    obs.e_scale = e_scale
    obs.e_scale_status = "OK" if e_scale is not None else "E_SCALE_INVALID"

    def hook(o, **kw):
        if signal_after is None or kw["call"] != 2:
            return
        real_nf = o._nf

        def nf_then_signal(field, *a, **k):
            real_nf(field, *a, **k)
            if field == signal_after:
                del o._nf
                raise drv.TerminationSignal("SIGTERM")
        o._nf = nf_then_signal

    obs.test_hook = hook
    rets = iter(([(0.5, 0.0), (float("nan"), 0.0)] + [(0.0, 0.0)] * 8) if signal_after else [(0.0, 0.0)] * 10)
    if ke is None:
        ke = [5e-324, 1e-15, 0.0, 2e-15] + [0.0] * 16 if max_update else [1.0, 1.5, 1.0, 1.5] + [1.0] * 16
    real_bws = cm.blade_work_step

    def bws(*a, **k):
        v = real_bws(*a, **k)
        return _SigFloat(v) if (max_update and obs.real_calls == 2) else v

    wrapped = obs.wrap(lambda *a, **k: next(rets))
    ex = None
    with mock.patch.object(cm, "grid_ke", side_effect=ke), mock.patch.object(cm, "blade_work_step", bws):
        try:
            for _name, n, dt, vx, vy in _V23_PHASES:
                for _ in range(n):
                    wrapped(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, vx, vy, dt, 600)
        except drv.TerminationSignal as exc:
            ex = drv.attribute_exception(exc, core_returned=False)
    rep = obs.report()
    recs = obs.nonfinite_records + drv.nonfinite_walk(rep, site="observer", reason="NONFINITE_OBSERVER")
    return rep, recs, ex


class TestR3V23SignalCut(unittest.TestCase):
    def test_89_signal_cut_last_call_is_tech_resource(self) -> None:
        """R3R2-P201 (recheck RC2-01: P3 in the report, P2 by its class rule; a v2.2 regression): the worker's SIGTERM
        handler (TerminationSignal) and
        Ctrl-C (KeyboardInterrupt) raise inside whatever Python code runs - also inside the observer's bookkeeping of
        its last projection call: between that call's records (j -> W_b -> w_blade), before max(w, 0) joins the
        observed sum, inside a maximum update.  Such a receipt (that exception, no core result) is TECH-resource = that
        arm alone once more with the same input (registration section 6-4 TECH-resource row), as v2.1 had it.  Only the
        cut call is waived: its step = the observer's real projection calls (a report without them: the last step with
        a record), its records must be a prefix of the chain (a j record with w_blade and no W_b never is), and only
        the ULP ratio of a maximum the cut call itself was writing (max_at_step = that step) may sit next to the
        K_before it already replaced.  Everything else keeps the v2.2 rules: an earlier step, another phase's maximum,
        the KE ratio (set with its status, no call between), the DWELL-window impulse (the observer appends it before
        any record), non-float return leaves.  Not a signal (a kernel exception, a MemoryError outside the observer) or
        a core result present: the v2.2 class (TECH-tool)."""
        drv = _drv()
        spec7 = drv.spec_by_tag()["R7"]
        r5 = _R7_R5
        fin0 = {"sum_pos_blade_observed": 0.0}
        sig5 = _b2_sig(drv, "R7", r5)   # v2.4 bundle 2 (R3R3-P201): a signal inside the core's step r5 (IN_STEP)
        cut = (
            ("RC2-01 S3: lone RELEASE j_bn at the last call (signal right after the j_bn record)",
             [nf_step("j_bn", "RELEASE", 5, r5)], {"ex": sig5}),
            ("RC2-01 S4: j_bn and W_b at the last call (signal before the w_blade record)",
             [nf_step("j_bn", "RELEASE", 5, r5), nf_step("W_b", "RELEASE", 5, r5)], {"ex": sig5}),
            ("RC2-01 S5: the whole chain at the last call, observed sum finite (signal before max(w, 0) was added)",
             chain_step("j_bn", "RELEASE", 5, r5), {"ex": sig5, "obs_extra": fin0}),
            ("lone K_before +inf at the last call (signal before the K_after record / W_b)",
             [nf_step("K_before", "RELEASE", 5, r5, "+inf")], {"ex": sig5}),
            ("lone w_blade +inf at the last call, observed sum finite (finite operands overflowed; signal at max(w, 0))",
             [nf_step("w_blade", "RELEASE", 5, r5, "+inf")], {"ex": sig5, "obs_extra": fin0}),
            ("KeyboardInterrupt (the same raise path as the signal)", [nf_step("j_bn", "RELEASE", 5, r5)],
             {"ex": _b2_sig(drv, "R7", r5, "KeyboardInterrupt")}),
            ("ULP ratio (+inf, the one kind it takes) next to K_before = 0 of the maximum the cut call was writing (PINCH, "
             "max_at_step = 54962)", [nf("per_phase.PINCH.ulp_ratio_at_max", "+inf", site="observer",
                                         reason="NONFINITE_OBSERVER")],
             {"calls": 54962, "ex": _b2_sig(drv, "R7", 54962), "obs_extra": _v23_phase_max("PINCH", 54962, phase_step=54962)}),
        )
        for label, recs, kw in cut:
            with self.subTest(label):
                rec, rr = _v23_exc_receipt(drv, "R7", recs, **kw)
                res = drv.classify_attempt(rec, rr, spec7)
                self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, (res["class"], res["tech_reasons"][:4]))
                self.assertEqual(_v21_contra(res), [])
                self.assertEqual(drv.resolve_arm([res]).get("next_action"), "RERUN_ONCE")
        nb, nw = "STEP_CHAIN_NO_W_B", "STEP_CHAIN_NO_W_BLADE"
        leaf = "OBSERVER_RECORD_AT_NON_VALUE_LEAF"
        stay = (
            ("lone j_bn one step before the last call", [nf_step("j_bn", "RELEASE", 5, r5)],
             {"calls": r5 + 1, "ex": _b2_sig(drv, "R7", r5 + 1)}, {nb, nw}),
            ("j_bn and w_blade without W_b at the last call (not a prefix of one call's chain)",
             [nf_step("j_bn", "RELEASE", 5, r5), nf_step("w_blade", "RELEASE", 5, r5)], {"ex": sig5}, {nb}),
            ("a w_blade NaN chain at an earlier step with a finite observed sum",
             chain_step("K_after", "RELEASE", 3, r5 - 2), {"calls": r5, "ex": sig5, "obs_extra": fin0},
             {"W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE"}),
            ("a report without real_projection_calls (v2.4 bundle 2: the record list never picks the cut step; v2.3 read the "
             "last step with a record as the cut call)",
             chain_step("K_after", "RELEASE", 3, r5 - 2) + [nf_step("j_bn", "RELEASE", 5, r5)], {"calls": None, "ex": sig5},
             {nb, nw}),
            ("a PRE_STEP signal (v2.4 bundle 2: a signal raised outside the core's step cuts no call) with a lone j_bn at the "
             "last call", [nf_step("j_bn", "RELEASE", 5, r5)], {}, {nb, nw}),
            ("a locked-core ArithmeticError (not a signal) with a lone j_bn at the last call",
             [nf_step("j_bn", "RELEASE", 5, r5)], {"ex": _v23_kernel_ex()}, {nb, nw}),
            ("a MemoryError outside the observer (not a signal: the last on_step had finished) with a lone j_bn",
             [nf_step("j_bn", "RELEASE", 5, r5)], {"ex": _v23_kernel_ex("MemoryError")}, {nb, nw}),
            ("ULP ratio next to K_before = 0 of a maximum written at an earlier step (max_at_step 2, cut at 54962)",
             [_v23_obs_rec("per_phase.PINCH.ulp_ratio_at_max")],
             {"calls": 54962, "ex": _b2_sig(drv, "R7", 54962), "obs_extra": _v23_phase_max("PINCH", 2, phase_step=2)},
             {leaf}),
            ("ULP ratio next to K_before = 0 with max_at_step = the cut step but no max_at_phase_step",
             [_v23_obs_rec("per_phase.PINCH.ulp_ratio_at_max")],
             {"calls": 54962, "ex": _b2_sig(drv, "R7", 54962),
              "obs_extra": _v23_phase_max("PINCH", 54962, phase_step=None)}, {leaf}),
            ("KE ratio record with status NOT_REACHED, cut at the last DWELL step (ratio and status set together)",
             [_v23_obs_rec("ke_over_e_tot_dwell_last_step_start")],
             {"calls": 61640, "ex": _b2_sig(drv, "R7", 61640),
              "obs_extra": {"ke_over_e_tot_dwell_last_step_start": None, "ke_status": "NOT_REACHED"}}, {leaf}),
            ("B4 HOLD_FREE max_at_phase_step record (an integer position)",
             [_v23_obs_rec("per_phase.HOLD_FREE.max_at_phase_step")],
             {"calls": r5, "ex": sig5, "obs_extra": _v23_phase_max("HOLD_FREE", None, k_before=None)}, {leaf}),
            ("B3 domain_exit_info return record", [nf("domain_exit_info")], {"calls": r5, "ex": sig5},
             {"RETURN_RECORD_AT_NON_FLOAT_LEAF"}),
            ("DWELL-window j_bn chain at the last call with a finite observed P_dwell (the impulse joins dwell_ps first)",
             _r7_dwell_chain(3340), {"ex": _b2_sig(drv, "R7", 58302), "obs_extra": {"loads_observed": {"P_dwell": 0.5}}},
             {"DWELL_WINDOW_IMPULSE_BUT_P_DWELL_FINITE"}),
            ("no signal (a kernel exception): ULP ratio next to K_before = 0 of a maximum with max_at_phase_step but no "
             "max_at_step (round-8 guard input: no cut step, no cut maximum)", [_v23_obs_rec("per_phase.PINCH.ulp_ratio_at_max")],
             {"ex": _v23_kernel_ex(), "calls": r5, "obs_extra": _v23_phase_max("PINCH", None, phase_step=54962)}, {leaf}),
        )
        for label, recs, kw, codes in stay:
            with self.subTest(f"stays TECH-tool: {label}"):
                rec, rr = _v23_exc_receipt(drv, "R7", recs, **kw)
                res = drv.classify_attempt(rec, rr, spec7)
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, (res["class"], res["tech_reasons"][:4]))
                self.assertEqual(sorted(_v21_contra(res)), _v22_codes(codes), res["tech_reasons_tool"][:6])
                self.assertEqual(drv.resolve_arm([res]).get("next_action"), "FIX_TOOL_NEW_PIN")
        with self.subTest("stays TECH-tool: a signal exception record next to a core result (every step finished)"):
            core = make_core(dict(spec7))
            obs = make_obs(drv, dict(spec7), core)
            last = obs["real_projection_calls"]
            self.assertEqual(last, _R7_PLANNED)
            recs = _auto_records(drv, core, obs) + [nf_step("j_bt", "HOLD_FREE", 13355, last)]
            ex = _b2_sig(drv, "R7", last)   # v2.4 bundle 2: the place a signal in the last step leaves (IN_STEP)
            rec = drv.build_receipt(spec7, core, obs, attempt=1, env=_V2_OLD_ENV, code=drv.code_sha256_record(),
                                    nonfinite_records=recs, exception=ex, smoke=False)
            rr = run_record(drv, "R7", cause=drv.cause_from_status(rec["status"]), exception=ex, env=_V2_OLD_ENV)
            res = drv.classify_attempt(rec, rr, spec7)
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertEqual(sorted(_v21_contra(res)), _v22_codes({nb, nw}), res["tech_reasons_tool"][:6])

    def test_90_signal_cut_real_observer_records_agree(self) -> None:
        """R3R2-P201 with the real observer (fake projection, no engine): a TerminationSignal raised inside on_step of
        call 2 right after its j_bn / W_b / w_blade record (recheck S3 · S4 · S5), and one raised by float(W_b) inside
        call 2's maximum update (after K_before_at_max = 0.0 replaced call 1's 5e-324, whose ULP ratio +inf stays -
        recheck's 'max-update' variant).  With the signal's exception record and no core result, its own records agree
        with its own report; the same records with no exception or a kernel exception keep the v2.2 codes.  v2.4 bundle
        2 (R3R3-P201): the waiver reads the place the arm runner attributes to a signal inside the core's step 2 (IN_STEP,
        steps_done 2 = the observer's calls; this fake run has no core frame, so the test writes that place) - the
        PRE_STEP place a signal outside the core's step leaves cuts no call (the v2.2 codes)."""
        drv = _drv()
        nb, nw = "STEP_CHAIN_NO_W_B", "STEP_CHAIN_NO_W_BLADE"
        cases = (
            ("S3 signal after the j_bn record", {"signal_after": "j_bn"}, [(2, "j_bn", "nan")], [nb, nw]),
            ("S4 signal after the W_b record", {"signal_after": "W_b"}, [(2, "j_bn", "nan"), (2, "W_b", "nan")], [nw]),
            ("S5 signal after the w_blade record (before max(w, 0) joins the sum)", {"signal_after": "w_blade"},
             [(2, "j_bn", "nan"), (2, "W_b", "nan"), (2, "w_blade", "nan")], ["W_BLADE_NONFINITE_BUT_OBSERVED_SUM_FINITE"]),
            ("signal inside call 2's maximum update (float(W_b) after K_before_at_max = 0.0)",
             {"max_update": True, "e_scale": None}, [], ["OBSERVER_RECORD_AT_NON_VALUE_LEAF"]),
        )
        for label, kw, steps, codes in cases:
            with self.subTest(label):
                rep, recs, ex = _v23_real_obs(drv, **kw)
                self.assertIsNotNone(ex)
                self.assertEqual((ex["type"], rep["real_projection_calls"]), ("TerminationSignal", 2))
                self.assertEqual([(r["step"], r["path"], r["kind"]) for r in recs if r["site"] == "step"], steps)
                if kw.get("max_update"):
                    pinch = rep["per_phase"]["PINCH"]
                    self.assertEqual((pinch["max_at_step"], pinch["k_before_at_max"], pinch["ulp_ratio_at_max"]),
                                     (2, 0.0, math.inf))
                    self.assertEqual([r["path"] for r in recs], ["per_phase.PINCH.ulp_ratio_at_max"])
                stored = s3b._sanitize_json(rep)
                in_step = dict(ex, timing="IN_STEP", phase="PINCH", phase_step=2, steps_done=2)   # v2.4 bundle 2
                self.assertEqual(drv.record_receipt_problems(
                    {"observer": stored, "core_result_raw": None, "exception": in_step}, recs, _V23_PHASES), [])
                for other in (None, _v23_kernel_ex(), ex):
                    self.assertEqual(drv.record_receipt_problems(
                        {"observer": stored, "core_result_raw": None, "exception": other}, recs, _V23_PHASES), codes)

    def test_91_signal_cut_suite_reruns_that_arm_once(self) -> None:
        """R3R2-P201 suite form (recheck cx_v22_rc01_suite): R7 attempt 1 = the exception receipt a signal leaves inside
        the last call's chain (lone j_bn; the whole chain with a finite observed sum), run record cause SIGNAL, the other
        eight arms clean -> 3B0_R3_TECH_HOLD with R7 TECH-resource, next action RERUN_ONCE, --verify-out rc 0 and the
        rerun allowed in the same environment (attempt 2).  v2.2: TECH-tool, FIX_TOOL_NEW_PIN, rc 2, rerun refused."""
        drv = _drv()
        vals = s202_values()
        aid = drv.spec_by_tag()["R7"]["arm_id"]
        forms = (
            ("lone j_bn at the last call", [nf_step("j_bn", "RELEASE", 5, _R7_R5)], {}),
            ("the whole chain at the last call, observed sum finite", chain_step("j_bn", "RELEASE", 5, _R7_R5),
             {"obs_extra": {"sum_pos_blade_observed": 0.0}}),
        )
        for label, recs, kw in forms:
            with self.subTest(label):
                rec, rr = _v23_exc_receipt(drv, "R7", recs, ex=_b2_sig(drv, "R7", _R7_R5), **kw)
                self.assertEqual(rr["cause"], "SIGNAL")
                suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
                suite["R7"] = [{"attempt": 1, "receipt": rec, "run_record": rr}]
                r = _v21_suite(drv, suite)
                pa = r["per_arm"]["R7"]
                self.assertEqual(r["verdict"], drv.VERDICT_TECH, r["summary"].get("reasons"))
                self.assertEqual((pa.get("class"), pa.get("next_action")), (drv.CLASS_TECH_RESOURCE, "RERUN_ONCE"),
                                 (pa.get("tech_reasons") or [])[:4])
                self.assertEqual({t: c for t, c in r["cls"].items() if t != "R7"}, {t: drv.CLASS_OK for t in TAGS if t != "R7"})
                self.assertIs(r["verified"], True)
                self.assertEqual(r["verify_rc"], 0)
                with tempfile.TemporaryDirectory() as td:
                    _v2_write(drv, Path(td), suite)
                    with mock.patch.object(drv, "env_record", lambda: dict(_V2_OLD_ENV)):
                        ra = drv.rerun_allowed(drv.load_out(Path(td)), aid)
                self.assertEqual((ra.get("allowed"), ra.get("next_attempt")), (True, 2), ra)


def _v23_attached(c: dict, d: int = 0) -> None:
    """Disk d becomes ATTACHED (the frozen tail classifier agrees): its separation / exit fields are None (kernel)."""
    cats = c.get("per_disk_categories")
    if isinstance(cats, list) and cats[d] == "SEPARATED":
        cats[d] = "ATTACHED"
        c["n_attached"] = int(c["n_attached"]) + 1
        c["n_separated"] = int(c["n_separated"]) - 1
    c["per_disk_tail_am_jn_max"][d] = 1.0e-6
    c["per_disk_separation"][d].update(outcome_category="ATTACHED", separation_step=None, separation_phase=None,
                                       separation_time=None, separation_com_v=None, separation_ke=None, exit_step=None,
                                       exit_phase=None)


class TestR3V23PerDiskLeaves(unittest.TestCase):
    def test_92_return_record_at_a_per_disk_leaf_null_or_finite_by_construction(self) -> None:
        """R3R2-P202 (recheck RC2-02; N1's remaining per-disk cells): the kernel fills a disk's separation_* fields only
        from that disk's separation event (SEPARATED); for an ATTACHED / DOMAIN_EXIT / UNOBSERVED disk they are None by
        construction (never a sanitized NaN), and separation_time = float(sim_time) is a sum of the phase table's fixed
        dt (never non-finite) for any disk.  A core / r2 return record at such a leaf is a record defect = TECH-tool
        (v2.2: TECH-arm, twice = a deterministic FAIL); separation_time also in a receipt without a core result (the path
        alone).  A SEPARATED disk's separation_ke and separation_com_v components stay honest NaN places."""
        drv = _drv()
        unsep, fin_only = "RETURN_RECORD_AT_UNSEPARATED_DISK_LEAF", "RETURN_RECORD_AT_FINITE_ONLY_LEAF"
        nan = float("nan")

        def sep_nan(key, d=2, comp=None):
            def mut(c):
                if comp is None:
                    c["per_disk_separation"][d][key] = nan
                else:
                    c["per_disk_separation"][d][key][comp] = nan
            return mut

        bad = (
            ("core record at an ATTACHED disk's separation_ke (None by construction)",
             {"core_mut": _v23_attached, "extra_records": [nf("per_disk_separation[0].separation_ke")]}, unsep),
            ("core record at an ATTACHED disk's separation_time",
             {"core_mut": _v23_attached, "extra_records": [nf("per_disk_separation[0].separation_time")]}, fin_only),
            ("r2 record at an ATTACHED disk's separation_ke",
             {"core_mut": _v23_attached, "extra_records": [nf("per_disk_separation[0].separation_ke", site="r2_return")]},
             unsep),
            ("r2 record at an ATTACHED disk's separation_time",
             {"core_mut": _v23_attached, "extra_records": [nf("per_disk_separation[0].separation_time", site="r2_return")]},
             fin_only),
            ("a SEPARATED disk's separation_time NaN with its own record (a sum of fixed dt)",
             {"core_mut": sep_nan("separation_time")}, fin_only),
        )
        for label, kw, code in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(_v21_contra(r1), [f"{_CONTRA}:{code}"], r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        phases7 = drv.spec_by_tag()["R7"]["phases"]
        for cat, d in (("DOMAIN_EXIT", 3), ("UNOBSERVED", 4)):
            with self.subTest(f"unit: a {cat} disk's separation_ke / separation_time record"):
                def mut(c, cat=cat, d=d):
                    c["per_disk_separation"][d].update(outcome_category=cat, separation_step=None, separation_phase=None,
                                                       separation_time=None, separation_com_v=None, separation_ke=None)
                rec = make_receipt(drv, "R7", core_mut=mut)
                self.assertEqual(drv.record_receipt_problems(rec, [nf(f"per_disk_separation[{d}].separation_ke")], phases7),
                                 [unsep])
                self.assertEqual(drv.record_receipt_problems(
                    rec, [nf(f"per_disk_separation[{d}].separation_time", site="r2_return")], phases7), [fin_only])
        with self.subTest("unit (round-8 guard input): a record at a component of an ATTACHED disk's separation_com_v "
                          "(a stored list, not the kernel's None)"):
            def mut_c(c):
                _v23_attached(c)
                c["per_disk_separation"][0]["separation_com_v"] = [0.0, nan]
            rec = make_receipt(drv, "R7", core_mut=mut_c)
            self.assertEqual(drv.record_receipt_problems(rec, [nf("per_disk_separation[0].separation_com_v[1]")], phases7),
                             [unsep])
        with self.subTest("unit control: a SEPARATED disk's stored-null separation_ke (its NaN) is accepted"):
            rec = make_receipt(drv, "R7", core_mut=sep_nan("separation_ke"))
            self.assertEqual(drv.record_receipt_problems(rec, rec["nonfinite_records"], phases7), [])
        case = TestR3V04PostLoop()
        d2, rec = case._run(_fake_core_factory(nan_field="L_c_theta_total"))
        self.assertIsNone(rec["core_result_raw"])
        with self.subTest("exception receipt (no core result) + a core record at separation_time = TECH-tool"):
            r2c = copy.deepcopy(rec)
            r2c["nonfinite_records"].append(nf("per_disk_separation[0].separation_time"))
            res = case._classify(d2, r2c)
            self.assertEqual(res["class"], d2.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertIn(f"{_CONTRA}:{fin_only}", res["tech_reasons_tool"])
        with self.subTest("boundary: no core result -> the disk's category is unknown; a separation_ke record stays "
                          "TECH-arm (known limit, README section 15-5)"):
            r2c = copy.deepcopy(rec)
            r2c["nonfinite_records"].append(nf("per_disk_separation[0].separation_ke"))
            res = case._classify(d2, r2c)
            self.assertEqual(res["class"], d2.CLASS_TECH_ARM, res["tech_reasons"][:4])
        controls = (
            ("a SEPARATED disk's separation_com_v[0] NaN (a mean of its node velocities)",
             {"core_mut": sep_nan("separation_com_v", comp=0)}),
            ("a SEPARATED disk's separation_ke NaN (its APIC kinetic energy)", {"core_mut": sep_nan("separation_ke")}),
        )
        for label, kw in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_ARM, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))

    def test_93_per_disk_record_defects_twice_are_tech_hold(self) -> None:
        """RC2-02 suite form (recheck cx_v22_chain C2): R7 (core record at an ATTACHED disk's separation_ke) and R3 (r2
        record at an ATTACHED disk's separation_time) on attempts 1 and 2 = 3B0_R3_TECH_HOLD with both arms TECH-tool
        and --verify-out rc 2 (v2.2: 3B0_R3_HOLD with a deterministic L FAIL each, rc 0)."""
        drv = _drv()
        vals = s202_values()
        bad = {"R7": [nf("per_disk_separation[0].separation_ke")],
               "R3": [nf("per_disk_separation[0].separation_time", site="r2_return")]}
        suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        for t, recs in bad.items():
            suite[t] = [_v2_att(drv, t, i, vals=vals, core_mut=_v23_attached, extra_records=recs) for i in (1, 2)]
        r = _v21_suite(drv, suite)
        self.assertEqual(r["verdict"], drv.VERDICT_TECH, (r["verdict"], r["summary"].get("reasons")))
        for t in bad:
            self.assertEqual(r["cls"][t], drv.CLASS_TECH_TOOL, (t, (r["per_arm"][t].get("tech_reasons") or [])[:4]))
        self.assertIs(r["verified"], True)
        self.assertEqual(r["verify_rc"], 2)


class TestR3V23LeafGaps(unittest.TestCase):
    def test_94_observer_leaf_rule_gaps(self) -> None:
        """R3R2-P301 (recheck RC2-04, P3: three mutants the v2.2 tests let live): (M14) the L-B ratio is a leaf the
        observer's arithmetic can make non-finite - an honest +inf (la_b_ratio overflows over a tiny energy scale) and its
        own record agree; (M15) a phase's max_jbn record with no positive j_bn in that phase is a defect (the maximum
        starts at 0.0 and only a positive j_bn moves it); (M17) a P_dwell record before the DWELL calls reach the second-
        half window's first step is a defect (the observer writes P_dwell = None there, not a non-finite mean)."""
        drv = _drv()
        leaf = "OBSERVER_RECORD_AT_NON_VALUE_LEAF"
        with self.subTest("M14 control: the real observer's ratio_max_b +inf (w 1e-15 over E_scale 5e-324) and its record"):
            rep, recs, ex = _v23_real_obs(drv, e_scale=5e-324, ke=[0.0, 1e-15] + [0.0] * 18)
            self.assertIsNone(ex)
            self.assertEqual((rep["ratio_max_b"], rep["n_viol_b"]), (math.inf, 1))
            self.assertEqual([(r["site"], r["path"], r["kind"]) for r in recs], [("observer", "ratio_max_b", "+inf")])
            stored = s3b._sanitize_json(rep)
            self.assertIs(drv.observer_leaf_can_be_nonfinite(stored, "ratio_max_b", _V23_PHASES, True), True)
            self.assertEqual(drv.record_receipt_problems({"observer": stored, "core_result_raw": None}, recs, _V23_PHASES),
                             [])
        phases7 = drv.spec_by_tag()["R7"]["phases"]
        nan = float("nan")
        for phase, val, want in (("HOLD_FREE", nan, [leaf]), ("PINCH", math.inf, []),
                                 ("PINCH", nan, ["OBSERVER_RECORD_KIND_IMPOSSIBLE"])):   # v2.4 bundle 2: kinds
            with self.subTest(f"M15: a {phase} max_jbn {val} with its record (positive j_bn in that phase: "
                              f"{'none' if phase == 'HOLD_FREE' else 'some'})"):
                rec = make_receipt(drv, "R7", obs_mut=lambda o, p=phase, v=val: o["per_phase"][p].__setitem__("max_jbn", v))
                self.assertIn(f"per_phase.{phase}.max_jbn", [r["path"] for r in rec["nonfinite_records"]])
                self.assertEqual(drv.record_receipt_problems(rec, rec["nonfinite_records"], phases7), want)
        w_start = drv.dwell_window_first_step(6678)
        self.assertEqual(w_start, 3340)
        for calls, want in ((w_start - 1, [leaf]), (w_start, [])):
            with self.subTest(f"M17: a P_dwell record with {calls} DWELL calls (window first step {w_start})"):
                rec = make_receipt(drv, "R7")
                rec["observer"]["per_phase"]["DWELL"]["calls"] = calls
                rec["observer"]["loads_observed"]["P_dwell"] = None
                self.assertIs(drv.observer_leaf_can_be_nonfinite(rec["observer"], "loads_observed.P_dwell", phases7, True),
                              not want)
                self.assertEqual(drv.record_receipt_problems(rec, [_v23_obs_rec("loads_observed.P_dwell")], phases7), want)


# ---------------------------------------------------------------------------
# Tool v2.4 bundle 1 (Codex v2.3 verdict V23-P101 · P102 · P106 · P201 · P202 · P301 · Q7; plan
# docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md, first author 12-18: Q1-Q4 as recommended): tests first.
# A = environment change eligibility (one function before and after) · D = accounting / queue state read exactly ·
# F = summary run fields and environment-key field forms · H = the pre-launch key stop line · G = launch probe read.
# ---------------------------------------------------------------------------

_V24_REASON = "synthetic_change"


def _v24_fail(drv, tag: str, i: int, *, vals=None, **kw) -> dict:
    """A science FAIL of one arm: its P_dwell set to 0 (Codex environment.py first_fail)."""
    vals = vals or s202_values()
    return _v2_att(drv, tag, i, vals={**vals, tag: {**vals[tag], "P_dwell": 0.0}}, **kw)


def _v24_new(drv, tag: str, kind: str = "OK", *, vals=None, env=None, reason=_V24_REASON, attempt: int = 2) -> dict:
    """One arm of the second (new) run: OK · FAIL · TECH_ARM (NaN load) · TECH_RESOURCE (wall limit, no receipt) ·
    TECH_TOOL (physics_result true on the receipt) - in the new software environment, with the registered reason."""
    vals = vals or s202_values()
    kw = {"env": env if env is not None else _V2_NEW_ENV, "reason": reason}
    if kind == "OK":
        return _v2_att(drv, tag, attempt, vals=vals, **kw)
    if kind == "FAIL":
        return _v24_fail(drv, tag, attempt, vals=vals, **kw)
    if kind == "TECH_ARM":
        return _v2_nan_load(drv, tag, attempt, vals=vals, **kw)
    if kind == "TECH_RESOURCE":
        return _v2_att(drv, tag, attempt, vals=vals, receipt=False, cause="TIME_LIMIT", **kw)
    if kind == "TECH_TOOL":
        a = _v2_att(drv, tag, attempt, vals=vals, **kw)
        a["receipt"]["physics_result"] = True
        return a
    raise ValueError(kind)


def _v24_as_lists(run: dict) -> dict:
    return {t: (a if isinstance(a, list) else [a]) for t, a in run.items() if a is not None}


def _v24_flow(drv, first: dict, second: dict | None = None, *, new_env=None) -> dict:
    """Codex Q7-1: one suite through every stage - the permission asked on the first run (the function and the CLI
    --env-change-check) -> record load -> resolution -> summary -> --evaluate-only -> verification and --verify-out ->
    formal bundle (read back: the archived summary and every attempt's raw files), or the partial bundle when the
    formal one refuses.  first / second: tag -> attempt (or a list of attempts)."""
    new_env = new_env if new_env is not None else _V2_NEW_ENV
    r: dict = {}
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        out = root / "out"
        _v2_write(drv, out, _v24_as_lists(first))
        one = drv.load_out(out)
        r["before"] = drv.evaluate_r3(one)["verdict"]
        chk = drv.env_change_allowed_now(one, current_key=drv.env_key(new_env))
        r["allowed"], r["allowed_errors"], r["allowed_guide"] = chk["allowed"], list(chk["errors"]), chk.get("guide")
        buf = io.StringIO()
        with mock.patch.object(drv, "env_record", lambda: dict(new_env)), contextlib.redirect_stdout(buf):
            r["check_rc"] = drv.main(["--env-change-check", "--out", str(out)])
        r["check_line"] = (buf.getvalue().splitlines() or [""])[0]
        if second:
            _v2_write(drv, out, _v24_as_lists(second))
        two = drv.load_out(out)
        suite = drv.resolve_suite(two)
        r["plan"] = suite["plan"]
        r["per_arm"] = {t: suite["per_arm"][drv.spec_by_tag()[t]["arm_id"]] for t in TAGS}
        r["cls"] = {t: r["per_arm"][t].get("class") for t in TAGS}
        r["final"] = {t: r["per_arm"][t].get("final_attempt") for t in TAGS}
        r["sha"] = {t: {a["attempt"]: a["receipt_sha256"] for a in two.get(drv.spec_by_tag()[t]["arm_id"], [])} for t in TAGS}
        summ = drv.make_summary(out, wall_s=0)
        r["summary"], r["verdict"] = summ, summ["verdict"]
        r["verified"] = drv.verify_summary(summ, two)["pass"]
        for key, argv in (("evaluate_only", ["--evaluate-only"]), ("verify_out", ["--verify-out"])):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = drv.main([*argv, "--out", str(out)])
            r[key] = (rc, json.loads(buf.getvalue()))
        rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "full.tgz", partial=False, extra_paths=[],
                                   deny_tokens=[])
        r["bundle"] = (rc, line)
        dest = root / "full.tgz"
        if rc != 0:
            r["partial"] = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "part.tgz", partial=True, extra_paths=[],
                                          deny_tokens=[])
            dest = root / "part.tgz"
        regs: dict = {}
        if dest.is_file():
            with tarfile.open(dest, "r:gz") as tf:
                regs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
        r["archive_summary"] = json.loads(regs[drv.SUMMARY_NAME]) if drv.SUMMARY_NAME in regs else None
        r["raw_kept"] = {p.relative_to(out).as_posix(): regs.get(p.relative_to(out).as_posix()) == p.read_bytes()
                         for p in sorted(out.glob("*/attempt_*/*.json"))}
    return r


class TestR3V24EnvChange(unittest.TestCase):
    """A (R3V23-P101 · P102; reopened R3T-P107 · R3PA-P202; ratified Q1 · Q2): one eligibility test for the nine-arm
    environment change, asked before the work and in the evaluation; an eligible change is judged on the new run
    (registration L363 '판정 = 새 판'), the old run is history; a second run that is not eligible = TECH-tool."""

    def _same_everywhere(self, drv, r: dict, verdict: str, label: str) -> None:
        """Every stage that states a verdict states the same one; the stored summary is the evaluation itself; the
        archive restores that summary and keeps every attempt's raw files of both runs (Codex Q7-1)."""
        self.assertEqual(r["verdict"], verdict, (label, r["cls"]))
        rc, ev = r["evaluate_only"]
        self.assertEqual((rc, ev.get("verdict")), (0, verdict), label)
        own = json.loads(json.dumps({k: v for k, v in r["summary"].items() if k not in drv.SUMMARY_RUN_FIELDS}))
        self.assertEqual(own, ev, label)
        self.assertIs(r["verified"], True, label)
        if r["bundle"][0] == 0:
            self.assertEqual(r["archive_summary"]["verdict"], verdict, label)
        else:
            self.assertIn("incomplete:", r["bundle"][1], label)   # only a final attempt without its receipt
            self.assertEqual(r["partial"][0], 0, (label, r["partial"]))
        self.assertTrue(r["raw_kept"] and all(r["raw_kept"].values()), (label, r["raw_kept"]))
        self.assertTrue(any("/attempt_1/" in k for k in r["raw_kept"]) and any("/attempt_2/" in k for k in r["raw_kept"]),
                        label)
        if verdict == drv.VERDICT_TECH:
            for k in ("gates", "details", "hypothetical_table", "report_only"):
                self.assertNotIn(k, r["summary"], label)
        self.assertEqual([a for a in r["summary"]["arms"].values() if "env_notes" in a], [], label)

    def test_95_ineligible_second_run_is_tech_tool_at_every_stage(self) -> None:
        """V23-P101 (Codex old_C_HOLD_no_TECH · old_TECH_TOOL_same_pin): a second run whose old run has no unresolved
        TECH, or has a TECH-tool at the current pin (Codex Q5 (e): the tool fix = new pin comes first), is not an
        eligible environment change.  Every arm with a second run is TECH-tool (ENV_CHANGE_NOT_ELIGIBLE_<why>), PASS is
        impossible, and the same TECH comes out of the permission, the evaluation, --evaluate-only, the verification
        and the formal bundle - whatever the new run of R3 holds (Codex Q7-1: OK · FAIL · three TECH)."""
        drv = _drv()
        vals = s202_values()

        def first(kind: str) -> dict:
            f = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            if kind == "OLD_RUN_NOT_TECH (science HOLD, R3 P_dwell x 1.8)":
                f["R3"] = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": vals["R3"]["P_dwell"] * 1.8}})
            elif kind == "OLD_RUN_NOT_TECH (R3 FAIL, the rest OK)":
                f["R3"] = _v24_fail(drv, "R3", 1, vals=vals)
            else:
                f["R3"]["receipt"]["physics_result"] = True
            return f

        for kind, code in (("OLD_RUN_NOT_TECH (science HOLD, R3 P_dwell x 1.8)", "OLD_RUN_NOT_TECH"),
                           ("OLD_RUN_NOT_TECH (R3 FAIL, the rest OK)", "OLD_RUN_NOT_TECH"),
                           ("OLD_RUN_TECH_TOOL (R3 physics_result true, same pin)", "OLD_RUN_TECH_TOOL")):
            for new_r3 in ("OK", "FAIL", "TECH_ARM", "TECH_RESOURCE", "TECH_TOOL"):
                label = f"{kind} + second run with R3 {new_r3}"
                with self.subTest(label):
                    second = {t: _v24_new(drv, t, vals=vals) for t in TAGS}
                    second["R3"] = _v24_new(drv, "R3", new_r3, vals=vals)
                    r = _v24_flow(drv, first(kind), second)
                    self.assertEqual((r["allowed"], r["check_rc"]), (False, 2), (label, r["allowed_errors"]))
                    self.assertIn(code, r["allowed_errors"], label)
                    self.assertTrue(r["check_line"].startswith("ENV_CHANGE_REFUSED") and code in r["check_line"], r["check_line"])
                    self.assertIs(r["plan"]["valid"], False, label)
                    self.assertIn(code, r["plan"]["errors"], label)
                    for t in TAGS:
                        self.assertEqual(r["cls"][t], drv.CLASS_TECH_TOOL, (label, t))
                        self.assertEqual((r["per_arm"][t].get("tech_reasons") or [""])[0], f"ENV_CHANGE_NOT_ELIGIBLE_{code}",
                                         (label, t))
                    self._same_everywhere(drv, r, drv.VERDICT_TECH, label)
                    hist = r["summary"].get("environment_change")
                    self.assertEqual((hist or {}).get("eligible"), False, (label, hist))
                    self.assertEqual(hist.get("reason"), _V24_REASON)
                    self.assertIn(code, hist.get("errors") or [], label)
                    self.assertNotIn("old_run", hist, label)
                    tool_record = code == "OLD_RUN_TECH_TOOL" or new_r3 == "TECH_TOOL"
                    self.assertEqual(r["verify_out"][0], 2 if tool_record else 0, (label, r["verify_out"]))
        label = "TECH output boundary (L361): a reason in another form on every attempt 2 is not echoed by the history"
        with self.subTest(label):
            # a hand edit (the runner and --run refuse this form before any folder): REASON_MISSING on every arm; the
            # history keeps the codes and drops the record text (TECH = verdict · classes · reason codes · arm IDs ·
            # receipt sha256 only)
            f = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            f["R1"] = _v2_nan_load(drv, "R1", 1, vals=vals)
            bad = "P_dwell 0.123 x 45"
            r = _v24_flow(drv, f, {t: _v24_new(drv, t, vals=vals, reason=bad) for t in TAGS})
            for t in TAGS:
                self.assertEqual(r["cls"][t], drv.CLASS_TECH_TOOL, (label, t))
                self.assertEqual((r["per_arm"][t].get("tech_reasons") or [""])[0], "ENV_CHANGE_NOT_ELIGIBLE_REASON_MISSING",
                                 (label, t))
            self._same_everywhere(drv, r, drv.VERDICT_TECH, label)
            hist = r["summary"].get("environment_change") or {}
            self.assertEqual((hist.get("eligible"), hist.get("reason")), (False, None), (label, hist))
            self.assertIn("REASON_MISSING:R1", hist.get("errors") or [], label)
            self.assertNotIn("P_dwell", json.dumps(r["summary"], ensure_ascii=False), label)

    def test_96_eligible_change_is_judged_on_the_new_run(self) -> None:
        """V23-P102 · ratified Q1 (registration L363 '판정 = 새 판'): an approved nine-arm change of an old run with an
        unresolved TECH (R1 TECH-arm) is judged on the nine new attempts only - an old FAIL is history (never picked,
        never a minority-key TECH-tool of the new arms), a new TECH = 3B0_R3_TECH_HOLD without gates or comparison
        values.  The summary's environment_change section reports the old run (class and receipt sha256 per arm) after
        the verdict and the verdict never reads it: the same new run gives the same verdict, gates and arm entries
        whatever the old R3 held."""
        drv = _drv()
        vals = s202_values()

        def first(fails) -> dict:
            f = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            f["R1"] = _v2_nan_load(drv, "R1", 1, vals=vals)
            for t in fails:
                f[t] = _v24_fail(drv, t, 1, vals=vals)
            return f

        def second(new_r3: str) -> dict:
            s = {t: _v24_new(drv, t, vals=vals) for t in TAGS}
            s["R3"] = _v24_new(drv, "R3", new_r3, vals=vals)
            return s

        H, P, T = drv.VERDICT_HOLD, drv.VERDICT_PASS, drv.VERDICT_TECH
        cases = (("old R3 FAIL, new R3 OK", ("R3",), "OK", P),
                 ("old R3 FAIL, new R3 FAIL", ("R3",), "FAIL", H),
                 ("old R3 FAIL, new R3 TECH_ARM", ("R3",), "TECH_ARM", T),
                 ("old R3 FAIL, new R3 TECH_RESOURCE", ("R3",), "TECH_RESOURCE", T),
                 ("old R3 FAIL, new R3 TECH_TOOL", ("R3",), "TECH_TOOL", T),
                 ("control (Codex 'valid'): old R3 OK, new R3 OK", (), "OK", P),
                 ("five old FAILs (R2-R6) beside R1 TECH-arm, a normal new run", ("R2", "R3", "R4", "R5", "R6"), "OK", P))
        runs = {}
        for label, fails, new_r3, verdict in cases:
            with self.subTest(label):
                r = runs[label] = _v24_flow(drv, first(fails), second(new_r3))
                self.assertEqual((r["before"], r["allowed"], r["allowed_errors"], r["check_rc"]), (T, True, [], 0), label)
                self.assertEqual(r["check_line"], "ENV_CHANGE_ALLOWED max_attempts_in_pin=1")
                self.assertEqual((r["plan"]["valid"], r["plan"]["errors"], r["plan"]["reason"]), (True, [], _V24_REASON))
                self.assertEqual(r["final"], {t: 2 for t in TAGS}, label)
                for t in TAGS:
                    self.assertEqual(r["cls"][t], new_r3 if t == "R3" else drv.CLASS_OK, (label, t))
                    reasons = " ".join(r["per_arm"][t].get("tech_reasons") or [])
                    self.assertNotIn("SOFTWARE_KEY_DIFFERS_FROM_SUITE", reasons, (label, t))
                    self.assertNotIn("ENV_CHANGE_NOT_ELIGIBLE", reasons, (label, t))
                self._same_everywhere(drv, r, verdict, label)
                hist = r["summary"].get("environment_change") or {}
                self.assertEqual((hist.get("eligible"), hist.get("reason")), (True, _V24_REASON), (label, hist))
                self.assertNotIn("errors", hist)
                old = hist.get("old_run") or {}
                self.assertEqual(sorted(old), sorted(drv.spec_by_tag()[t]["arm_id"] for t in TAGS))
                for t in TAGS:
                    ent = old[drv.spec_by_tag()[t]["arm_id"]]
                    want_old = drv.CLASS_FAIL if t in fails else (drv.CLASS_TECH_ARM if t == "R1" else drv.CLASS_OK)
                    self.assertEqual((ent["tag"], ent["class"], ent["receipt_sha256"]), (t, want_old, r["sha"][t][1]),
                                     (label, t))
                if verdict != T:
                    for t in TAGS:
                        ent = r["summary"]["arms"][drv.spec_by_tag()[t]["arm_id"]]
                        self.assertEqual((ent["attempts"], ent["env_change"], ent["receipt_sha256"],
                                          ent["first_attempt_receipt_sha256"]),
                                         (2, True, r["sha"][t][2], r["sha"][t][1]), (label, t))
                self.assertEqual(r["verify_out"][0], 2 if new_r3 == "TECH_TOOL" else 0, (label, r["verify_out"]))
        with self.subTest("the verdict never reads the old run: old R3 FAIL vs OK, the same new run"):
            a, b = (copy.deepcopy(runs[k]["summary"]) for k in ("old R3 FAIL, new R3 OK",
                                                                 "control (Codex 'valid'): old R3 OK, new R3 OK"))
            aid3 = drv.spec_by_tag()["R3"]["arm_id"]
            self.assertNotEqual(a["environment_change"]["old_run"][aid3], b["environment_change"]["old_run"][aid3])
            for s in (a, b):
                s["environment_change"]["old_run"].pop(aid3)
                s["arms"][aid3].pop("first_attempt_receipt_sha256")
                for f in drv.SUMMARY_RUN_FIELDS:
                    s.pop(f, None)
            self.assertEqual(a, b)

    def test_97_eligibility_one_function_before_and_after(self) -> None:
        """V23-P101 (Codex: '첫 9팔만 분리해 현 핀 · 이전 판 TECH · TOOL 부재 · 시도 한도 · 열쇠를 사전과 사후에 같은
        함수로'): each condition broken alone on an otherwise eligible change is refused by the permission (first run
        only) and read not eligible by the evaluation (both runs), with the same code; the evaluation then has no PASS.
        The approval itself stays the runner's confirmation flags (the code cannot see it)."""
        drv = _drv()
        vals = s202_values()
        spec = drv.spec_by_tag()
        third_env = dict(_V2_OLD_ENV, python_version="3.12.0")

        def first_run(**over) -> dict:
            f = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            f["R1"] = _v2_nan_load(drv, "R1", 1, vals=vals)
            f.update(over)
            return f

        def second_run(**over) -> dict:
            s = {t: _v24_new(drv, t, vals=vals) for t in TAGS}
            s.update(over)
            return s

        def inp(*runs) -> dict:
            out: dict = {}
            for run in runs:
                for t, a in _v24_as_lists(run).items():
                    for x in a:
                        out.setdefault(spec[t]["arm_id"], []).append({**x, "receipt_sha256": None})
            return {k: sorted(v, key=lambda a: a["attempt"]) for k, v in out.items()}

        def old_pin_run() -> dict:
            f = first_run()
            for a in f.values():
                _make_old_pin(drv, a["receipt"], a["run_record"])
            return f

        def tool_r5() -> dict:
            a = _v2_att(drv, "R5", 1, vals=vals)
            a["receipt"]["physics_result"] = True
            return a

        def r7_twice() -> list:
            return [_v2_att(drv, "R7", 1, vals=vals), _v2_att(drv, "R7", 2, vals=vals)]

        def r6_other_pin() -> dict:
            a = _v24_new(drv, "R6", vals=vals)
            _make_old_pin(drv, a["receipt"], a["run_record"])
            return a

        nonum = dict(_V2_NEW_ENV, numpy_version=None)
        cases = (
            # label, first run, second run, key asked before, code before (None = allowed), code after (None = eligible)
            ("control: eligible", first_run(), second_run(), None, None, None),
            ("old run without TECH", first_run(R1=_v2_att(drv, "R1", 1, vals=vals)), second_run(), None,
             "OLD_RUN_NOT_TECH", "OLD_RUN_NOT_TECH"),
            ("old run with a TECH-tool (R5) at the current pin", first_run(R5=tool_r5()), second_run(), None,
             "OLD_RUN_TECH_TOOL", "OLD_RUN_TECH_TOOL"),
            ("old run in an older pin", old_pin_run(), second_run(), None, "FIRST_RUN_PIN_NOT_CURRENT",
             "FIRST_RUN_PIN_NOT_CURRENT"),
            ("a reason on a first run (R2)", first_run(R2=_v2_att(drv, "R2", 1, vals=vals, reason=_V24_REASON)), second_run(),
             None, "REASON_ON_FIRST_RUN:R2", "REASON_ON_FIRST_RUN:R2"),
            ("the new key = the old key", first_run(), second_run(**{t: _v24_new(drv, t, vals=vals, env=_V2_OLD_ENV)
                                                                      for t in TAGS}), _V2_OLD_ENV,
             "SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE", "SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE"),
            ("the new key incomplete (NumPy unrecorded)", first_run(), second_run(**{t: _v24_new(drv, t, vals=vals, env=nonum)
                                                                                  for t in TAGS}), nonum,
             "SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE", "SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE"),
            ("two old keys (R9 first run in a third environment)", first_run(R9=_v2_att(drv, "R9", 1, vals=vals, env=third_env)),
             second_run(), None, "SOFTWARE_KEYS_NOT_ONE", "SOFTWARE_KEYS_NOT_ONE"),
            ("two new keys (R9 second run in a third environment)", first_run(),
             second_run(R9=_v24_new(drv, "R9", vals=vals, env=third_env)), None, None, "SOFTWARE_KEYS_NOT_ONE"),
            ("the reason missing on R4's second run", first_run(), second_run(R4=_v24_new(drv, "R4", vals=vals, reason=None)),
             None, None, "REASON_MISSING:R4"),
            ("two reasons", first_run(), second_run(R4=_v24_new(drv, "R4", vals=vals, reason="other_change")), None, None,
             "REASONS_DIFFER"),
            ("R6's second run in another pin", first_run(), second_run(R6=r6_other_pin()), None, None, "PINS_DIFFER"),
            ("R7 three runs (attempt limit)", first_run(), second_run(R7=[_v24_new(drv, "R7", vals=vals),
                                                                       _v24_new(drv, "R7", vals=vals, attempt=3)]),
             None, None, "ATTEMPTS_NOT_ONE_AND_TWO:R7"),
            ("R7 ran twice in the pin before the change", first_run(R7=r7_twice()), None, None, "NOT_ONLY_FIRST_RUN:R7",
             None),
            ("R8 without a first run", first_run(R8=None), second_run(), None, "NOT_ONLY_FIRST_RUN:R8",
             "ATTEMPTS_NOT_ONE_AND_TWO:R8"),
        )
        # the attempt limit (L357) is named by its own code as well (pinned after the targeted mutant round: the
        # structure check refuses the same inputs, so only the name showed whether the limit was still read)
        limit_codes = {"R7 ran twice in the pin before the change": "AN_ARM_ALREADY_RAN_TWICE_IN_THIS_PIN",
                       "R8 without a first run": "AN_ARM_HAS_NO_FIRST_ATTEMPT"}
        for label, f, s, key, code_before, code_after in cases:
            with self.subTest(label):
                chk = drv.env_change_allowed_now(inp(f), current_key=drv.env_key(key or _V2_NEW_ENV))
                if code_before is None:
                    self.assertEqual((chk["allowed"], chk["errors"]), (True, []), (label, chk))
                else:
                    self.assertIs(chk["allowed"], False, (label, chk))
                    self.assertIn(code_before, chk["errors"], (label, chk))
                if label in limit_codes:
                    self.assertTrue(any(str(e).startswith(limit_codes[label]) for e in chk["errors"]), (label, chk))
                if code_before == "FIRST_RUN_PIN_NOT_CURRENT":
                    self.assertEqual(chk["errors"], ["FIRST_RUN_PIN_NOT_CURRENT"], label)
                if code_before in ("FIRST_RUN_PIN_NOT_CURRENT", "OLD_RUN_TECH_TOOL"):
                    self.assertIn("(가)", chk.get("guide") or "", label)
                if s is None:
                    continue
                both = inp(f, s)
                suite = drv.resolve_suite(both)
                plan = suite["plan"]
                ev = drv.evaluate_r3(both)
                if code_after is None:
                    self.assertEqual((plan["valid"], plan["errors"]), (True, []), (label, plan))
                    self.assertEqual(ev["verdict"], drv.VERDICT_PASS, label)
                    continue
                self.assertIs(plan["valid"], False, (label, plan))
                self.assertIn(code_after, plan["errors"], (label, plan))
                self.assertEqual(ev["verdict"], drv.VERDICT_TECH, label)
                for t in TAGS:
                    atts = both.get(spec[t]["arm_id"]) or []
                    carries = any((a.get("run_record") or {}).get("env_change_reason") for a in atts)
                    if len(atts) > 1 or carries:
                        fin = suite["per_arm"][spec[t]["arm_id"]]
                        self.assertEqual(fin["class"], drv.CLASS_TECH_TOOL, (label, t))
                        # any position: an arm also in a minority software key carries SOFTWARE_KEY_DIFFERS_FROM_SUITE
                        # first (the suite-key rule runs last and prepends, as in v2.3)
                        self.assertTrue(any(str(x).startswith("ENV_CHANGE_NOT_ELIGIBLE_") for x in fin.get("tech_reasons") or []),
                                        (label, t, fin.get("tech_reasons")))
        with self.subTest("a folder outside the nine arms: refused before, not eligible after (no PASS)"):
            # added after the targeted mutant round (the extra-folder guard had no input): the nine arms are the old run
            # and the new run only - an extra folder is neither, so neither the permission nor the evaluation accepts it
            extra = {"S3B0R3_EXTRA_FOLDER": [dict(_v2_att(drv, "R1", 1, vals=vals), receipt_sha256=None)]}
            chk = drv.env_change_allowed_now({**inp(first_run()), **extra}, current_key=drv.env_key(_V2_NEW_ENV))
            self.assertIs(chk["allowed"], False, chk)
            self.assertIn("UNEXPECTED_ARM_FOLDER", chk["errors"], chk)
            both = {**inp(first_run(), second_run()), **extra}
            plan = drv.resolve_suite(both)["plan"]
            self.assertIs(plan["valid"], False, plan)
            self.assertIn("UNEXPECTED_ARM_FOLDER", plan["errors"], plan)
            self.assertEqual(drv.evaluate_r3(both)["verdict"], drv.VERDICT_TECH)

    def test_98_another_software_key_without_an_eligible_change_is_tech_tool(self) -> None:
        """Ratified Q2 (Codex Q5 (c)): an arm whose judged run is in another software key without an eligible nine-arm
        change is a history violation = TECH-tool, OK or FAIL alike - a single-arm rerun in another key
        (RERUN_ENV_DIFFERS) and an arm whose only run is in another key than the suite (SOFTWARE_KEY_DIFFERS_FROM_SUITE).
        No environment note is written.  Honest controls keep their v2.3 result: same-environment reruns (TECH-arm
        twice with the same bits = deterministic FAIL; TECH-resource = one rerun), and a CPU-model or BLAS-core-only
        difference (the four software fields are the rerun permission; a deterministic FAIL needs all six equal)."""
        drv = _drv()
        vals = s202_values()
        base = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
        r3_nan = _v2_nan_load(drv, "R3", 1, vals=vals)
        aid3 = drv.spec_by_tag()["R3"]["arm_id"]
        cases = (("a single-arm rerun in another key: OK", {"R3": [r3_nan, _v2_att(drv, "R3", 2, vals=vals, env=_V2_NEW_ENV)]},
                  "R3", "RERUN_ENV_DIFFERS"),
                 ("a single-arm rerun in another key: FAIL",
                  {"R3": [r3_nan, _v24_fail(drv, "R3", 2, vals=vals, env=_V2_NEW_ENV)]}, "R3", "RERUN_ENV_DIFFERS"),
                 ("an arm's only run in another key: OK", {"R5": _v2_att(drv, "R5", 1, vals=vals, env=_V2_NEW_ENV)}, "R5",
                  "SOFTWARE_KEY_DIFFERS_FROM_SUITE"),
                 ("an arm's only run in another key: FAIL", {"R5": _v24_fail(drv, "R5", 1, vals=vals, env=_V2_NEW_ENV)}, "R5",
                  "SOFTWARE_KEY_DIFFERS_FROM_SUITE"))
        for label, over, tag, code in cases:
            with self.subTest(label):
                r = _v24_flow(drv, {**base, **over})
                self.assertEqual((r["cls"][tag], r["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH), (label, r["cls"]))
                self.assertIn(code, r["per_arm"][tag].get("tech_reasons") or [], label)
                self.assertIsNone(r["plan"], label)
                self.assertEqual(r["verify_out"][0], 0, (label, r["verify_out"]))
                self.assertEqual(r["evaluate_only"][1]["verdict"], drv.VERDICT_TECH)
                self.assertNotIn("gates", r["summary"])
                self.assertEqual([a for a in r["summary"]["arms"].values() if "env_notes" in a], [], label)
                self.assertEqual(r["bundle"][0], 0, r["bundle"])
                self.assertEqual(r["archive_summary"]["verdict"], drv.VERDICT_TECH)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, _v24_as_lists({**base, "R3": r3_nan}))
            inp = drv.load_out(out)
            with self.subTest("permission: the rerun in another key is refused, in the last key allowed (unchanged)"):
                with mock.patch.object(drv, "env_record", lambda: dict(_V2_NEW_ENV)):
                    ra = drv.rerun_allowed(inp, aid3)
                self.assertEqual((ra["allowed"], ra.get("reason")), (False, "RERUN_ENV_DIFFERS"), ra)
                with mock.patch.object(drv, "env_record", lambda: dict(_V2_OLD_ENV)):
                    ra = drv.rerun_allowed(inp, aid3)
                self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)
        cpu = dict(_V2_OLD_ENV, cpu_model="other synthetic CPU")
        core = dict(_V2_OLD_ENV, blas_core="otherCore")
        limit = _v21_limit(drv, "R3")
        controls = (
            ("same environment: TECH-arm twice, the same bits = deterministic FAIL", [r3_nan, _v2_nan_load(drv, "R3", 2, vals=vals)],
             drv.CLASS_FAIL, drv.VERDICT_HOLD),
            ("same environment: wall limit, then one rerun OK", [limit, _v2_att(drv, "R3", 2, vals=vals)], drv.CLASS_OK,
             drv.VERDICT_PASS),
            ("CPU model only: wall limit, then the rerun OK", [limit, _v2_att(drv, "R3", 2, vals=vals, env=cpu)], drv.CLASS_OK,
             drv.VERDICT_PASS),
            ("CPU model only: the same bits twice is not a FAIL (six fields)", [r3_nan, _v2_nan_load(drv, "R3", 2, vals=vals, env=cpu)],
             drv.CLASS_TECH_ARM, drv.VERDICT_TECH),
            ("BLAS core only: the same bits twice is not a FAIL (six fields)",
             [r3_nan, _v2_nan_load(drv, "R3", 2, vals=vals, env=core)], drv.CLASS_TECH_ARM, drv.VERDICT_TECH))
        for label, atts, cls, verdict in controls:
            with self.subTest(f"control: {label}"):
                r = _v24_flow(drv, {**base, "R3": atts})
                self.assertEqual((r["cls"]["R3"], r["verdict"]), (cls, verdict), (label, r["per_arm"]["R3"].get("tech_reasons")))
                self.assertEqual(r["evaluate_only"][1]["verdict"], verdict)
                self.assertIs(r["verified"], True)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, _v24_as_lists({**base, "R3": limit}))
            inp = drv.load_out(out)
            for label, env in (("same environment", _V2_OLD_ENV), ("CPU model only", cpu), ("BLAS core only", core)):
                with self.subTest(f"control: the wall-limit rerun is allowed once ({label})"):
                    with mock.patch.object(drv, "env_record", lambda e=env: dict(e)):
                        ra = drv.rerun_allowed(inp, aid3)
                    self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)

    def test_99_both_runs_raw_records_are_kept(self) -> None:
        """Codex Q7-1 '첫 시도와 두 번째 시도 모두의 원시 기록을 보존': the nine-arm change writes attempt_2 beside each
        attempt_1 and leaves every first-run file byte for byte (stand-in core, tiny schedules, no MPM step); a worker
        never overwrites an existing attempt folder; the bundle carries both runs' raw files."""
        drv = _drv()
        vals = s202_values()
        new_full = {**drv.env_record(), "python_version": "3.11.0", "numpy_version": "1.26.0",
                    "blas_lapack": {"blas": {"name": "synthetic", "version_parts": ["2"]}}, "blas_core": "SyntheticCore",
                    "blas_core_status": "OK", "cpu_model": "Synthetic CPU"}
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            first = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            first["R1"] = _v2_nan_load(drv, "R1", 1, vals=vals)
            _v2_write(drv, out, _v24_as_lists(first))

            def snap():
                return {p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.glob("*/attempt_1/*.json"))}

            old = snap()
            self.assertEqual(len(old), 18)
            real_worker = drv._run_one_worker

            def tiny_worker(task):
                # the stand-in core and tiny schedules only inside the worker: the permission before the work reads the
                # old run (real schedules) with the real schedules, as the runner would (v2.4 test-harness note)
                with mock.patch.object(drv, "r3_phases", TestR3RunPath._tiny), \
                        mock.patch.dict(drv.PLAN_STEPS, {k: 5 for k in drv.PLAN_STEPS}), \
                        mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()):
                    return real_worker(task)

            with mock.patch.object(drv, "env_record", lambda: copy.deepcopy(new_full)), \
                    mock.patch.object(drv, "_run_one_worker", tiny_worker), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--limit-s", "3600", "--attempt", "2",
                               "--arms", "all", "--env-change-reason", _V24_REASON])
                self.assertEqual(rc, 0)
                self.assertEqual(snap(), old, "the old run's files are untouched")
                inp = drv.load_out(out)
                self.assertEqual(sorted(inp), sorted(sp["arm_id"] for sp in drv.arm_specs()))
                for aid, atts in inp.items():
                    self.assertEqual([a["attempt"] for a in atts], [1, 2], aid)
                    self.assertEqual(atts[1]["run_record"]["env_change_reason"], _V24_REASON, aid)
                    self.assertIsInstance(atts[1]["receipt"], dict, aid)
                spec = drv.arm_specs()[0]
                self.assertEqual(real_worker((spec, str(out), 1, None)), (spec["arm_id"], "REFUSED_EXISTS"))
                self.assertEqual(snap(), old)
            rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "part.tgz", partial=True, extra_paths=[],
                                       deny_tokens=[])
            self.assertEqual(rc, 0, line)
            with tarfile.open(root / "part.tgz", "r:gz") as tf:
                regs = {m.name: tf.extractfile(m).read() for m in tf.getmembers() if m.isfile()}
            for rel, data in old.items():
                self.assertEqual(regs.get(rel), data, rel)
            self.assertEqual(sum(1 for n in regs if "/attempt_2/" in n), 18)


class TestR3V24Accounting(unittest.TestCase):
    """D (R3V23-P106; reopened R3T-P109): the runner reads one queue / accounting state field exactly - 'STATE' or
    'STATE|' with STATE in its known list, and Slurm's 'CANCELLED by <uid>' as CANCELLED.  Anything else is no state:
    nothing is recorded, the attempt stays TECH-tool and no rerun is allowed.  The real Slurm output form is [미확인]
    here (both trailing forms accepted).  The probe status in the status line is display only (start reads the marker
    raw and compares it exactly)."""

    def _status(self, drv, *, sacct=None, sacct_rc: int = 0, squeue=None, runner_rerun: bool = False) -> dict:
        """One runner status call for a STARTED R1 attempt (fake Slurm; squeue=None: the job left the queue, rc 1)."""
        spec = drv.spec_by_tag()["R1"]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            fake = _FakeSlurm(root)
            run = root / "run"
            run.mkdir()
            (run / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
            env = _renv(root, fake, run)
            jid = "999123"
            (run / "jobid.txt").write_text(jid + "\n", encoding="utf-8")
            if squeue is None:
                fake.set("jrc", "1")
            else:
                fake.set("jrc", "0")
                fake.set("state", squeue)
            if sacct is not None:
                raw = root / "sacct_raw.txt"
                raw.write_text(sacct + "\n", encoding="utf-8")
                _mkexe(fake.bin / "sacct", f'cat "{raw}"\nexit {int(sacct_rc)}\n')
            rr = run_record(drv, "R1", cause="STARTED", job_id=jid)
            out = run / "out"
            arm = out / spec["arm_id"] / "attempt_1"
            arm.mkdir(parents=True)
            _tool_write(drv, arm, [(drv.RUN_RECORD_NAME, rr)])
            p = _rsh(env, "status")
            acc = drv.load_accounting(out)
            res = drv.classify_attempt(None, rr, spec, accounting=acc)
            allow = drv.rerun_allowed(drv.load_out(out), spec["arm_id"], accounting=acc)
            line = next((ln for ln in p.stdout.splitlines() if ln.startswith("STATUS ")), "")
            rr_rc = None
            if runner_rerun:
                rr_rc = _rsh(env, "rerun", "--arm", spec["arm_id"], "--confirm-first-author-go",
                             "--confirm-dft-notified").returncode
            return {"rc": p.returncode, "line": line, "state": acc.get(jid), "cls": res["class"], "allowed": allow["allowed"],
                    "submitted": fake.calls(), "runner_rerun_rc": rr_rc}

    def test_100_accounting_state_field_read_exactly(self) -> None:
        """Codex surface.py: TIMEOUT2| · TIMEOUT|9 · T1IMEOUT · 'TIMEOUT OTHER' were read TIMEOUT (TECH-resource, rerun
        allowed).  Expected: unknown state, TECH-tool, no permission; honest TIMEOUT| (and TIMEOUT, CANCELLED by <uid>)
        keep the permission; an accounting query with rc 1 is refused; nothing is ever submitted."""
        drv = _drv()
        for raw, state in (("TIMEOUT|", "TIMEOUT"), ("TIMEOUT", "TIMEOUT"), ("CANCELLED by 1234|", "CANCELLED"),
                           ("CANCELLED by 1234", "CANCELLED"), ("OUT_OF_MEMORY|", "OUT_OF_MEMORY")):
            with self.subTest(f"honest {raw!r} = {state}: TECH-resource, the rerun allowed"):
                r = self._status(drv, sacct=raw)
                self.assertEqual((r["rc"], r["state"], r["cls"], r["allowed"], r["submitted"]),
                                 (0, state, drv.CLASS_TECH_RESOURCE, True, 0), r)
                self.assertIn(f"state=LEFT_QUEUE_ACCOUNTING_{state}", r["line"])
        with self.subTest("accounting query rc 1: nothing recorded, refused"):
            r = self._status(drv, sacct="TIMEOUT|", sacct_rc=1)
            self.assertEqual((r["state"], r["cls"], r["allowed"], r["submitted"]), (None, drv.CLASS_TECH_TOOL, False, 0), r)
            self.assertIn("ACCOUNTING_QUERY_FAILED_RC_1", r["line"])
        with self.subTest("two accounting lines: nothing recorded, refused"):
            r = self._status(drv, sacct="TIMEOUT|\nTIMEOUT|")
            self.assertEqual((r["state"], r["allowed"]), (None, False), r)
            self.assertIn("ACCOUNTING_AMBIGUOUS_LINES_2", r["line"])
        for raw in ("TIMEOUT2|", "TIMEOUT|9", "T1IMEOUT", "TIMEOUT OTHER", " TIMEOUT", "TIMEOUT ", "TIMEOUT||", "|TIMEOUT",
                    "timeout", "TIME_OUT", "TIMEOUT\tX", "CANCELLED by", "CANCELLED by x1", "CANCELLED by 12 3",
                    "CANCELLED  by 12", "CANCELLED by 12|9", "COMPLETED|0:0"):
            with self.subTest(f"unknown state {raw!r}: nothing recorded, TECH-tool, no permission"):
                codex = raw in ("TIMEOUT2|", "TIMEOUT|9", "T1IMEOUT", "TIMEOUT OTHER")
                r = self._status(drv, sacct=raw, runner_rerun=codex)
                self.assertEqual((r["rc"], r["state"], r["cls"], r["allowed"], r["submitted"]),
                                 (0, None, drv.CLASS_TECH_TOOL, False, 0), r)
                self.assertIn("state=ACCOUNTING_UNKNOWN_STATE", r["line"])
                if codex:
                    self.assertEqual(r["runner_rerun_rc"], 2, "the runner's rerun is refused (no permission)")

    def test_101_queue_state_exact_and_probe_status_display_only(self) -> None:
        """The squeue state decides whether the accounting is asked (a job still in the queue is not): it is read
        exactly as well - an unknown answer is no state (nothing recorded, no permission), never 'in the queue' by a
        filtered look-alike nor 'left the queue' by a filtered-out answer.  The probe status of the status line is a
        filtered display: start compares the raw marker with the reproduced decision and refuses a look-alike."""
        drv = _drv()
        with self.subTest("control: squeue RUNNING = in the queue, the accounting not asked"):
            r = self._status(drv, squeue="RUNNING", sacct="TIMEOUT|")
            self.assertEqual((r["state"], r["allowed"]), (None, False), r)
            self.assertIn("STATUS state=RUNNING ", r["line"])
        with self.subTest("control: an empty squeue answer = left the queue, the accounting read"):
            r = self._status(drv, squeue="", sacct="TIMEOUT|")
            self.assertEqual((r["state"], r["cls"], r["allowed"]), ("TIMEOUT", drv.CLASS_TECH_RESOURCE, True), r)
        # 'RUNNING\nRUNNING' / 'RUNNING\nPENDING' added after the targeted mutant round (one job id, one line: several
        # lines are no single state, whichever comes first)
        for raw in ("RUN1NING", "RUNNING2", "RUNNING X", "123", "running", "PENDING|7", "RUNNING\nRUNNING",
                    "RUNNING\nPENDING"):
            with self.subTest(f"squeue {raw!r}: unknown queue state, nothing recorded, no permission"):
                r = self._status(drv, squeue=raw, sacct="TIMEOUT|")
                self.assertEqual((r["state"], r["allowed"], r["submitted"]), (None, False, 0), r)
                self.assertIn("state=SQUEUE_UNKNOWN_STATE", r["line"])
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "r3run"
            run_dir.mkdir()
            (run_dir / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
            st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]),
                                    workers=9, slurm_mem_gb=32.0, steps=200)
            self.assertEqual(st["decision"], "LAUNCH_OK")
            (run_dir / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
            env = _renv(tdp, fake, run_dir)
            go = ("start", "--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed")
            with self.subTest("a look-alike probe marker: status shows the filtered text, start refuses it"):
                (run_dir / ".s3r3_probe_status").write_text("L1AUNCH_OK\n", encoding="utf-8")
                s = _rsh(env, "status")
                self.assertIn("probe=LAUNCH_OK", s.stdout)
                p = _rsh(env, *go)
                self.assertEqual(p.returncode, 2, p.stdout[-600:])
                self.assertIn("does not match", p.stdout)
                self.assertEqual(fake.calls(), 0)
            with self.subTest("control: the exact marker launches once"):
                (run_dir / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
                p = _rsh(env, *go)
                self.assertEqual(p.returncode, 0, p.stdout[-600:])
                self.assertEqual(fake.calls(), 1)


class TestR3V24SummaryForms(unittest.TestCase):
    def test_102_summary_run_fields_have_their_written_form(self) -> None:
        """R3V23-P201 (reopened R3T-P110; Codex surface.py): the three run fields a summary may carry beyond the
        evaluation (wall_s · env · code_sha256) keep make_summary's form - a gates table (or any value) placed under one
        of them, another key inside, or another type is not verified: --verify-out rc 2 and the formal bundle refuses.
        Automatically written honest summaries (PASS · TECH · an eligible environment change) are unchanged: verified,
        --verify-out rc 0, bundled."""
        drv = _drv()
        vals = s202_values()
        gates = {"gates": {"P_dwell": 0.1234}}

        def put(path, val):
            def mut(s):
                node = s
                for k in path[:-1]:
                    node = node[k]
                node[path[-1]] = val
            return mut

        def drop(*keys):
            def mut(s):
                for k in keys:
                    s.pop(k, None)
            return mut

        def first_thread_key(s):
            return sorted(s["env"]["thread_env"])[0]

        mutations = (
            ("control: the written summary", lambda s: None, True),
            # v2.7 (R3V6C-P202): make_summary always writes the three run fields and verify compares the code hashes with
            # the verifying tool - a summary without them no longer verifies (v2.4-v2.6: 'absent = allowed')
            ("run fields absent", drop(*drv.SUMMARY_RUN_FIELDS), False),
            ("gates at the top level", lambda s: s.update(gates), False),
            ("wall_s = a gates table", put(("wall_s",), gates), False),
            ("env = a gates table", put(("env",), gates), False),
            ("code_sha256 = a gates table", put(("code_sha256",), gates), False),
            ("gates inside env", put(("env", "gates"), gates["gates"]), False),
            ("gates inside env.thread_env", put(("env", "thread_env", "gates"), "0.1234"), False),
            ("a thread_env value = a table", lambda s: s["env"]["thread_env"].__setitem__(first_thread_key(s), gates), False),
            ("gates inside env.blas_lapack", put(("env", "blas_lapack"), {"blas": {"name": "x", "version_parts": ["1"]},
                                                                       "gates": gates["gates"]}), False),
            ("env.python_version a number", put(("env", "python_version"), 3.13), False),
            ("env.cpu_model a table", put(("env", "cpu_model"), gates), False),
            ("env.os_cpu_count a float", put(("env", "os_cpu_count"), 4.5), False),
            ("gates inside code_sha256", put(("code_sha256", "gates"), gates["gates"]), False),
            ("an extra path in code_sha256.files", lambda s: s["code_sha256"]["files"].__setitem__("x.py", "0" * 64), False),
            ("a code_sha256.files value not a sha256", lambda s: s["code_sha256"]["files"].__setitem__(
                sorted(s["code_sha256"]["files"])[0], "0.1234"), False),
            ("code_sha256.frozen_pins_ok a string", put(("code_sha256", "frozen_pins_ok"), "true"), False),
            ("wall_s a float", put(("wall_s",), 0.1234), False),
            ("wall_s a bool", put(("wall_s",), True), False),
            ("wall_s negative", put(("wall_s",), -1), False),
        )
        tech = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
        tech["R7"] = [_v2_nan_load(drv, "R7", 1, vals=vals)]
        for suite_label, suite in (("TECH suite (R7 NaN load)", tech), ("PASS suite", {t: [_v2_att(drv, t, 1, vals=vals)]
                                                                                         for t in TAGS})):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = root / "out"
                _v2_write(drv, out, suite)
                honest = drv.make_summary(out, wall_s=0)
                self.assertEqual(sorted(honest["env"]), sorted(drv.env_record()))
                for label, mut, want in mutations:
                    with self.subTest(f"{suite_label}: {label}"):
                        summ = copy.deepcopy(honest)
                        mut(summ)
                        vr = drv.verify_summary(summ, drv.load_out(out))
                        self.assertIs(vr["pass"], want, (label, vr))
                        if not want:
                            self.assertTrue(vr["errors"], label)
                        (out / drv.SUMMARY_NAME).write_text(json.dumps(summ), encoding="utf-8")
                        with contextlib.redirect_stdout(io.StringIO()):
                            vo = drv.main(["--verify-out", "--out", str(out)])
                        self.assertEqual(vo, 0 if want else 2, label)
                        rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=False, extra_paths=[],
                                                   deny_tokens=[])
                        self.assertEqual(rc, 0 if want else 2, (label, line))
                        (root / "b.tgz").unlink(missing_ok=True)
        with self.subTest("control: an eligible environment change's written summary verifies and bundles"):
            f = {t: _v2_att(drv, t, 1, vals=vals) for t in TAGS}
            f["R1"] = _v2_nan_load(drv, "R1", 1, vals=vals)
            r = _v24_flow(drv, f, {t: _v24_new(drv, t, vals=vals) for t in TAGS})
            self.assertEqual((r["verdict"], r["verified"], r["verify_out"][0], r["bundle"][0]), (drv.VERDICT_PASS, True, 0, 0),
                             r["bundle"])

    def test_103_env_key_field_forms_are_a_structured_tech_hold(self) -> None:
        """R3V23-P202 (Codex reeval.py env{}): a software field of a recorded environment key that is not of its form (a
        table, a list, a number; the BLAS version not a list of strings) never reaches a set or a dict as a key:
        --evaluate-only rc 0 with 3B0_R3_TECH_HOLD (the arm TECH-tool, ENV_KEY_FIELD_FORM), not a TypeError (rc 1).  The
        permission paths (--rerun-check, --env-change-check) answer without an exception."""
        drv = _drv()
        vals = s202_values()
        aid1 = drv.spec_by_tag()["R1"]["arm_id"]
        cases = (("receipt", "python_version", {}), ("receipt", "numpy_version", []), ("receipt", "blas_name", 5),
                 ("receipt", "blas_version", "0.3"), ("receipt", "blas_version", [1, 2]), ("receipt", "blas_version", {"a": 1}),
                 ("run record (no receipt)", "python_version", {}), ("run record (no receipt)", "blas_version", [[1]]),
                 ("both", "numpy_version", {"x": []}))
        for where, field, val in cases:
            with self.subTest(f"{where}: env_key.{field} = {val!r}"):
                with tempfile.TemporaryDirectory() as td:
                    out = Path(td) / "out"
                    suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
                    if where == "run record (no receipt)":
                        suite["R1"] = [_v21_limit(drv, "R1")]
                    _v2_write(drv, out, suite)
                    at = out / aid1 / "attempt_1"
                    names = {"receipt": [drv.RECEIPT_NAME], "run record (no receipt)": [drv.RUN_RECORD_NAME],
                             "both": [drv.RECEIPT_NAME, drv.RUN_RECORD_NAME]}[where]
                    for name in names:
                        d = json.loads((at / name).read_text(encoding="utf-8"))
                        d["env_key"][field] = val
                        (at / name).write_text(json.dumps(d), encoding="utf-8")
                    buf = io.StringIO()
                    with contextlib.redirect_stdout(buf):
                        rc = drv.main(["--evaluate-only", "--out", str(out)])
                    ev = json.loads(buf.getvalue())
                    self.assertEqual((rc, ev["verdict"]), (0, drv.VERDICT_TECH), ev.get("arms", {}).get(aid1))
                    self.assertNotIn("gates", ev)
                    self.assertEqual(ev["arms"][aid1]["class"], drv.CLASS_TECH_TOOL)
                    self.assertIn("ENV_KEY_FIELD_FORM", ev["arms"][aid1]["reasons"])
                    inp = drv.load_out(out)
                    self.assertIs(drv.env_change_allowed_now(inp, current_key=drv.env_key(_V2_NEW_ENV))["allowed"], False)
                    self.assertIs(drv.rerun_allowed(inp, aid1)["allowed"], False)
                    for argv in (["--rerun-check", "--arm", aid1], ["--env-change-check"]):
                        with contextlib.redirect_stdout(io.StringIO()):
                            self.assertEqual(drv.main([*argv, "--out", str(out)]), 2, argv)
                    summ = drv.make_summary(out, wall_s=0)
                    self.assertEqual(summ["verdict"], drv.VERDICT_TECH)
                    self.assertIs(drv.verify_summary(summ, inp)["pass"], True)


class TestR3V24CheckStop(unittest.TestCase):
    def test_104_check_stops_on_an_incomplete_environment_key(self) -> None:
        """R3V23-Q701 (ratified Q4): --check built the environment record but ignored it, so an incomplete key still
        printed CHECK_R3_OK.  Now each of the six key fields (Python · NumPy · BLAS name · BLAS version · BLAS core ·
        CPU model) missing, empty, '미기록' or of another type is a stop status naming the fields, rc 2 - and the runner's
        check refuses.  Shown with threadpoolctl hidden in-process, in a child (PYTHONPATH stand-in) and in an
        interpreter whose own site-packages hides it (the runner calls the driver with -I, which ignores PYTHONPATH).
        A complete key keeps the v2.3 output (no new field)."""
        drv = _drv()
        full = {"python_version": "3.13.0", "numpy_version": "2.0.0", "blas_name": "openblas", "blas_version": ["0", "3"],
                "blas_core": "Haswell", "cpu_model": "Synthetic CPU"}
        with self.subTest("control: a complete key has no problem"):
            self.assertEqual(drv.env_key_problems(full), [])
        for field, bad in (("python_version", None), ("numpy_version", ""), ("blas_name", "미기록"),
                           ("blas_version", None), ("blas_version", []), ("blas_version", "0.3"), ("blas_version", ["0", 3]),
                           ("blas_version", ["0", ""]), ("blas_core", None), ("blas_core", "THREADPOOLCTL_ABSENT (미기록)"),
                           ("cpu_model", None), ("cpu_model", 5), ("cpu_model", {}), ("cpu_model", "  "), ("cpu_model", False)):
            with self.subTest(f"{field} = {bad!r}"):
                self.assertEqual(drv.env_key_problems({**full, field: bad}), [field])
        with self.subTest("a missing field and a key that is not a table"):
            self.assertEqual(drv.env_key_problems({k: v for k, v in full.items() if k != "cpu_model"}), ["cpu_model"])
            self.assertEqual(drv.env_key_problems(None), list(drv.ENV_KEY_FIELDS))

        def cmd(env_override=None):
            if env_override is None:
                return drv.cmd_check()
            with mock.patch.object(drv, "env_record", lambda: dict(env_override)):
                return drv.cmd_check()

        complete = _complete_env(drv)
        with self.subTest("control: --check with a complete key = CHECK_R3_OK, no new field"):
            rc, rep = cmd(complete)
            self.assertEqual((rc, rep["status"], rep["errors"]), (0, "CHECK_R3_OK", []), rep["errors"])
            self.assertEqual(sorted(rep), sorted([*drv.LABELS, "status", "registration", "study_scope", "n_arms", "arms",
                                                  "locked_3a_3b_ok", "frozen_pins_ok", "engine_sources_ok", "geometry_s404",
                                                  "python_version", "numpy_version", "env_key", "env_key_complete",
                                                  "locked_core_files", "errors"]))
            self.assertIs(rep["env_key_complete"], True)
        for label, env in (("BLAS core missing", {**complete, "blas_core": None}),
                           ("CPU model missing", {**complete, "cpu_model": None}),
                           ("BLAS core and CPU model missing", {**complete, "blas_core": None, "cpu_model": None})):
            with self.subTest(f"--check stops: {label}"):
                rc, rep = cmd(env)
                want = sorted(f for f in ("blas_core", "cpu_model") if env.get(f) is None)
                self.assertEqual((rc, rep["status"]), (2, "CHECK_R3_STOP_ENV_KEY"), rep["errors"])
                self.assertIn(f"ENV_KEY_INCOMPLETE:{','.join(f for f in drv.ENV_KEY_FIELDS if f in want)}", rep["errors"])
        with self.subTest("threadpoolctl hidden in this process: --check stops naming blas_core"):
            with mock.patch.dict(sys.modules, {"threadpoolctl": None}):
                rc, rep = drv.cmd_check()
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    rc2 = drv.main(["--check"])
            self.assertEqual((rc, rep["status"], rc2, json.loads(buf.getvalue())["status"]),
                             (2, "CHECK_R3_STOP_ENV_KEY", 2, "CHECK_R3_STOP_ENV_KEY"))
            self.assertTrue(any(e.startswith("ENV_KEY_INCOMPLETE:") and "blas_core" in e for e in rep["errors"]), rep["errors"])
        with tempfile.TemporaryDirectory() as td:
            shim = Path(td) / "shim"
            shim.mkdir()
            (shim / "threadpoolctl.py").write_text(_TPC_STUBS["absent"], encoding="utf-8")
            with self.subTest("threadpoolctl hidden in a child (PYTHONPATH stand-in): --check stops"):
                env = dict(os.environ, PYTHONPATH=os.pathsep.join([str(shim), os.environ.get("PYTHONPATH", "")]).rstrip(os.pathsep),
                           PYTHONDONTWRITEBYTECODE="1")
                p = subprocess.run([sys.executable, "-B", str(REPO / DRIVER_REL), "--check"], env=env, capture_output=True,
                                   text=True, timeout=1800)
                rep = json.loads(p.stdout)
                self.assertEqual((p.returncode, rep["status"]), (2, "CHECK_R3_STOP_ENV_KEY"), p.stderr[-400:])
                self.assertTrue(any("blas_core" in e for e in rep["errors"] if e.startswith("ENV_KEY_INCOMPLETE:")))
            fake = _FakeSlurm(Path(td))
            run_dir = Path(td) / "r3run"
            run_dir.mkdir()
            with self.subTest("the runner check refuses with an interpreter that hides threadpoolctl (-I child)"):
                p = _rsh(_renv(Path(td), fake, run_dir, {"S3R3_PY": _fixture_py("absent")}), "check")
                self.assertNotEqual(p.returncode, 0, p.stdout[-800:])
                self.assertIn("FAIL driver --check", p.stdout)
                self.assertIn("ENV_KEY_INCOMPLETE:blas_core", p.stdout)
            with self.subTest("control: the same runner check with a BLAS core reported passes"):
                p = _rsh(_renv(Path(td), fake, run_dir, {"S3R3_PY": _fixture_py("core")}), "check")
                self.assertEqual(p.returncode, 0, p.stdout[-800:])


class TestR3V24LaunchProbe(unittest.TestCase):
    def test_105_launch_probe_read_refuses_float_seed_and_non_positive_memory(self) -> None:
        """R3V23-P301 (Codex surv4188 · surv4208): the launch-side probe read refuses a stored seed that is not an int
        (202.0 · True · '202') and a job memory that is not a positive finite number (-32 · 0 · NaN · ±inf) - the two
        mutants (seed type check widened to float · abs() on the launch memory) gave LAUNCH_OK."""
        drv = _drv()
        st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]), workers=9,
                                slurm_mem_gb=32.0, steps=200)
        self.assertEqual(st["decision"], "LAUNCH_OK")
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "probe.json"
            p.write_text(json.dumps(st), encoding="utf-8")
            with self.subTest("control: the stored record at 32 GB = LAUNCH_OK"):
                self.assertEqual(drv.read_probe(p, for_launch=True, slurm_mem_gb=32.0), "LAUNCH_OK")
                self.assertEqual(drv.read_probe(p, workers=9, slurm_mem_gb=32.0, steps=200), "LAUNCH_OK")
            for mem in (-32.0, -0.5, 0.0, -0.0, float("nan"), float("inf"), float("-inf")):
                with self.subTest(f"launch memory {mem!r}: FAIL"):
                    self.assertEqual(drv.read_probe(p, for_launch=True, slurm_mem_gb=mem), "FAIL")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = drv.main(["--read-probe", str(p), "--for-launch", "--slurm-mem-gb", "-32"])
            self.assertEqual((rc, buf.getvalue().strip()), (2, "FAIL"))
            for seed in (202.0, True, "202", None, 202.5, [202]):
                with self.subTest(f"stored probe_seed {seed!r}: FAIL"):
                    p.write_text(json.dumps({**st, "probe_seed": seed}), encoding="utf-8")
                    self.assertEqual(drv.read_probe(p, for_launch=True, slurm_mem_gb=32.0), "FAIL")
                    self.assertEqual(drv.read_probe(p, workers=9, slurm_mem_gb=32.0, steps=200), "FAIL")
            p.write_text(json.dumps({**st, "probe_seed": 202.0}), encoding="utf-8")
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = drv.main(["--read-probe", str(p), "--for-launch", "--slurm-mem-gb", "32"])
            self.assertEqual((rc, buf.getvalue().strip()), (2, "FAIL"))


# ---------------------------------------------------------------------------
# Tool v2.4 bundle 2 (Codex v2.3 verdict V23-P103 · P104 · P105 · R3R3-P201 (P1) · R3RC-P301 · R3FX-P301 · the R3R2-P203
# subcase of Q4 · the record side of G; plan docs/reviews/coating_stage3b0_r3_tool_v24_plan_20261218.md section 2,
# first author 12-18: as recommended): tests first.  B = record identity (sign-specific propagation · per-source reason,
# write order, uniqueness, site <-> key · twin observer fields and the positive-row maximum) · C = the signal waiver only
# for a cut call the receipt binds (IN_STEP · steps_done = calls · the schedule place · 2n KE reads · the calls per phase ·
# a unique prefix of one call's records) · a located on_step failure explains its own counts · PINCH samples stored as
# pairs · E = an honest observer's and the kernel's blade sums share null-ness · per-source drop counts · G = two record
# boundaries the v2.3 tests let live.
# ---------------------------------------------------------------------------

_IDN = "NONFINITE_RECORD_IDENTITY"


def _b2_idn(res: dict) -> list:
    """The record-identity reasons (v2.4 bundle 2) of one classified attempt."""
    return sorted(r for r in (res.get("tech_reasons_tool") or []) if str(r).startswith(_IDN))


def _b2_locate(phases, k: int):
    """(phase, phase step) of global step k in a phase table, or None (the test's own reading of the schedule)."""
    lo = 1
    for p in phases:
        n = int(p[1])
        if lo <= k <= lo + n - 1:
            return str(p[0]), k - lo + 1
        lo += n
    return None


def _b2_sig(drv, tag: str, n: int, kind: str = "TerminationSignal") -> dict:
    """The exception record of a signal raised inside the locked core's step n (IN_STEP: steps_done = n and that step's
    phase / phase step - what the arm runner attributes when the core frame is on the traceback)."""
    ph, s = _b2_locate(drv.spec_by_tag()[tag]["phases"], n)
    return dict(_v23_signal_ex(drv, kind), timing="IN_STEP", steps_done=n, phase=ph, phase_step=s)


def _b2_h7_ledger(c: dict) -> None:
    """The kernel ledger an H7 step leaves (W_b +inf at PINCH 9): cum_w_b += W_b and max_w_b = +inf; w_blade = -inf, so
    w_proj = -inf and cum_D_c -= w_proj = +inf; max(-inf, 0) = 0 keeps the positive sums finite."""
    c["ledger_summary"].update(cum_w_b=math.inf, max_w_b=math.inf, cum_D_c=math.inf)


def _b2_twice_exc(drv, tag: str, recs: list, **kw) -> tuple[dict, dict]:
    """The same exception receipt twice (attempts 1 and 2): first result + arm resolution."""
    res = []
    for att in (1, 2):
        rec, rr = _v23_exc_receipt(drv, tag, recs, attempt=att, **kw)
        res.append(drv.classify_attempt(rec, rr, drv.spec_by_tag()[tag]))
    return res[0], drv.resolve_arm(res)


def _b2_fail_at(step: int, phase: str, phase_step: int, which: str = "on_step", kind: str = "MemoryError") -> dict:
    """obs_extra part: one located observer failure (MemoryError -> memory_errors, any other type -> internal_errors)."""
    return {"memory_errors" if kind == "MemoryError" else "internal_errors": 1, "extra_call_failures_dropped": 0,
            "extra_call_failures": [{"step": step, "phase": phase, "phase_step": phase_step, "which": which, "type": kind}]}


class TestR3B2SignPropagation(unittest.TestCase):
    def test_106_step_chain_signs_and_kernel_cum_d_c(self) -> None:
        """R3V23-P103 (Codex records.py · sums.py): one projection call's non-finite values propagate with their signs - a
        NaN j makes W_b NaN, a NaN j · K · W_b makes w_blade NaN (a NaN operand never gives +-inf), and the kernel adds the
        same w_blade in w_proj, so cum_D_c -= w_proj stays non-finite after any w_blade -inf step (max(-inf, 0) = 0 keeps
        only the positive sums finite).  A stored finite cum_D_c next to a w_blade -inf record, or a non-NaN W_b / w_blade
        next to a NaN operand of the same call, is a record <-> receipt contradiction = TECH-tool (never TECH-arm, never a
        repeat FAIL).  An observer record of a kind the observer's arithmetic cannot produce (a maximum, a positive sum or
        a ratio NaN or -inf; K_before / W_b at a maximum +inf or NaN) is the same defect."""
        drv = _drv()
        neg, knd = "W_BLADE_NEG_INF_BUT_CUM_D_C_FINITE", "STEP_CHAIN_KIND"

        def inf_cum(c):
            c["ledger_summary"].update(cum_D_c=math.inf)

        def at9(field, kind):
            return nf_step(field, "PINCH", 9, 9, kind)

        bad = (
            ("Codex: K_before +inf -> w_blade -inf with a finite cum_D_c",
             {"extra_records": [at9("K_before", "+inf"), at9("w_blade", "-inf")]}, {neg}),
            ("Codex sums.py 'explicit finite': the same with cum_D_c = 0.0 stored",
             {"core_mut": lambda c: c["ledger_summary"].update(cum_D_c=0.0),
              "extra_records": [at9("K_before", "+inf"), at9("w_blade", "-inf")]}, {neg}),
            ("v2.3 H7 form: W_b +inf -> w_blade -inf with a finite cum_D_c",
             {"extra_records": [at9("W_b", "+inf"), at9("w_blade", "-inf")]}, {neg}),
            ("Codex: K_before NaN with w_blade -inf (a NaN operand gives w NaN), cum_D_c +inf",
             {"core_mut": inf_cum, "extra_records": [at9("K_before", "nan"), at9("w_blade", "-inf")]}, {knd}),
            ("j_bt NaN with W_b +inf (W_b = j_bt vx - j_bn vy is NaN), the null sums",
             {"core_mut": null_blade_sums,
              "extra_records": [at9("j_bt", "nan"), at9("W_b", "+inf"), at9("w_blade", "nan")]}, {knd}),
            ("W_b NaN with w_blade -inf, cum_D_c +inf",
             {"core_mut": inf_cum, "extra_records": [at9("j_bt", "+inf"), at9("W_b", "nan"), at9("w_blade", "-inf")]},
             {knd}),
        )
        for label, kw, codes in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(sorted(_v21_contra(r1)), _v22_codes(codes), r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        controls = (
            ("H7 rebuilt: W_b +inf -> w_blade -inf with the kernel ledger it leaves (cum_w_b · max_w_b · cum_D_c +inf)",
             {"core_mut": _b2_h7_ledger, "extra_records": [at9("W_b", "+inf"), at9("w_blade", "-inf")]}),
            ("Codex: K_before +inf -> w_blade -inf with cum_D_c +inf",
             {"core_mut": inf_cum, "extra_records": [at9("K_before", "+inf"), at9("w_blade", "-inf")]}),
            ("j_bt +inf at PINCH 9 (vx = 0: W_b = NaN, w_blade = NaN) with the null sums",
             {"core_mut": null_blade_sums, "extra_records": chain_step("j_bt", "PINCH", 9, 9, "+inf")}),
            ("j_bn -inf at DWELL 1 (vy = 0: W_b = NaN) outside the mean window, with the null sums",
             {"core_mut": null_blade_sums, "extra_records": chain_step("j_bn", "DWELL", 1, 54963, "-inf")}),
        )
        for label, kw in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_ARM, r1["tech_reasons"][:6])
                self.assertEqual(_v21_contra(r1), [])
                self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        kind_code = "OBSERVER_RECORD_KIND_IMPOSSIBLE"
        phases7 = drv.spec_by_tag()["R7"]["phases"]
        for path, kind, want in (
                ("per_phase.PINCH.max_w_blade_positive", "nan", [kind_code]),
                ("per_phase.PINCH.max_w_blade_positive", "+inf", []),
                ("per_phase.PINCH.sum_w_blade_positive", "-inf", [kind_code]),
                ("per_phase.PINCH.sum_w_blade_positive", "+inf", []),
                ("per_phase.PINCH.max_jbn", "nan", [kind_code]),
                ("per_phase.PINCH.k_before_at_max", "+inf", [kind_code]),
                ("per_phase.PINCH.k_before_at_max", "-inf", []),
                ("per_phase.PINCH.w_b_at_max", "nan", [kind_code]),
                ("per_phase.PINCH.w_b_at_max", "-inf", []),
                ("sum_pos_blade_observed", "-inf", [kind_code]),
                ("sum_pos_blade_observed", "nan", []),
                ("ratio_max_b", "nan", [kind_code]),
                ("ratio_max_b", "+inf", [])):
            with self.subTest(f"observer record kind: {path} {kind}"):
                rec = make_receipt(drv, "R7")
                node = rec["observer"]
                *head, last = path.split(".")
                for k in head:
                    node = node[k]
                node[last] = None
                got = drv.record_receipt_problems(rec, [nf(path, kind, site="observer", reason="NONFINITE_OBSERVER")],
                                                  phases7)
                self.assertEqual(got, want)
        # added after the targeted mutants (b2_notes section 6, B08): the ULP ratio w / ulp(K_before) is written over a
        # w > 0 and a finite K_before > 0 only - +inf, never NaN or -inf (the v2.3 test_81 NaN kind)
        ulp_path = "per_phase.PINCH.ulp_ratio_at_max"
        for kind, want in (("nan", [kind_code]), ("-inf", [kind_code]), ("+inf", [])):
            with self.subTest(f"observer record kind: {ulp_path} {kind} (k_before_at_max 1.0)"):
                rec = make_receipt(drv, "R7")
                rec["observer"]["per_phase"]["PINCH"].update(k_before_at_max=1.0, ulp_ratio_at_max=None)
                got = drv.record_receipt_problems(
                    rec, [nf(ulp_path, kind, site="observer", reason="NONFINITE_OBSERVER")], phases7)
                self.assertEqual(got, want)


class TestR3B2RecordIdentity(unittest.TestCase):
    def test_107_record_identity_reason_order_uniqueness_site_key(self) -> None:
        """R3V23-P104 (Codex records.py; reopened R3T-P105 · P106, the rest of R3PA-P101 · R3RC-P101): a record is repeat
        evidence only in the arm's real write form - each source its own reason (step NONFINITE_STEP_VALUE · observer
        NONFINITE_OBSERVER · core / r2 / other sanitizer NONFINITE_AT_RETURN), each place once, in its own order (one
        call j_bn · j_bt · K_before · K_after · W_b · w_blade, steps ascending; the core's sanitizer before r2's), the core's
        sanitizer only at the core's keys and r2's only at r2's own; an exception inside a step (IN_STEP) comes before any
        return record and after at most steps_done projection calls; an exception place and an environment key are
        complete only in their written forms.  Each defect, run twice, is TECH-tool (never a deterministic FAIL); a
        POST_LOOP or PRE_STEP receipt may carry return records (the core can return before a signal lands)."""
        drv = _drv()

        def idn(*codes):
            return sorted(f"{_IDN}:{c}" for c in codes)

        leaf = "per_disk_separation[2].separation_ke"
        r2key = "ke_over_e_tot_pinched_release_start"

        def sep_nan(c):
            c["per_disk_separation"][2].update(separation_ke=math.nan)

        def r2_nan(c):
            c[r2key] = math.nan

        def both_nan(c):
            sep_nan(c)
            r2_nan(c)

        chain9, chain10 = chain_step("j_bt", "PINCH", 9, 9), chain_step("j_bt", "PINCH", 10, 10)
        bad = (
            ("Codex wrong_site: a core key's leaf recorded at r2_return",
             {"core_mut": sep_nan, "records": [nf(leaf, site="r2_return")]}, idn("R2_RETURN_RECORD_AT_CORE_KEY")),
            ("an r2-own key's leaf recorded at core_return", {"core_mut": r2_nan, "records": [nf(r2key)]},
             idn("CORE_RETURN_RECORD_AT_R2_KEY")),
            ("Codex conflict: one leaf recorded twice (nan, then +inf)",
             {"core_mut": sep_nan, "records": [nf(leaf), nf(leaf, "+inf")]}, idn("RETURN_RECORD_DUPLICATE")),
            ("r2's record before the core's (the core's sanitizer runs first)",
             {"core_mut": both_nan, "records": [nf(r2key, site="r2_return"), nf(leaf)]}, idn("RETURN_RECORD_ORDER")),
            ("one observer leaf recorded twice",
             {"core_mut": lambda c: c.update(P_bar_W=math.nan),
              "obs_mut": lambda o: o["loads_observed"].update(P_bar_W=math.nan),
              "records": [nf("P_bar_W"), _v23_obs_rec("loads_observed.P_bar_W"), _v23_obs_rec("loads_observed.P_bar_W")]},
             idn("OBSERVER_RECORD_DUPLICATE")),
            ("one call's records reversed (w_blade · W_b · j_bt)",
             {"core_mut": null_blade_sums, "extra_records": list(reversed(chain9))}, idn("STEP_RECORD_ORDER")),
            ("a step field recorded twice (j_bt · j_bt · W_b · w_blade)",
             {"core_mut": null_blade_sums, "extra_records": [chain9[0]] + chain9}, idn("STEP_RECORD_DUPLICATE")),
            ("a later step's records before an earlier step's",
             {"core_mut": null_blade_sums, "extra_records": chain10 + chain9}, idn("STEP_RECORD_ORDER")),
        )
        for label, kw, codes in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(_b2_idn(r1), codes, r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        for label, recs in (("Codex reason: a core_return record with the observer's reason",
                             [nf(leaf, reason="NONFINITE_OBSERVER")]),
                            ("an observer record with the return reason", [nf(leaf), _v23_obs_rec("ratio_max_b") | {
                                "reason": "NONFINITE_AT_RETURN"}])):
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", core_mut=sep_nan, records=recs,
                                     obs_mut=lambda o: o.update(ratio_max_b=math.inf))
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1["tech_reasons"][:4])
                self.assertIn("NONFINITE_RECORD_INVALID", r1["tech_reasons_tool"])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        kex = _v23_kernel_ex()
        exc_bad = (
            ("Codex 'in step core_return': an IN_STEP kernel exception with a core return record",
             [nf("per_disk_separation[0].separation_ke")], {"ex": kex, "calls": _R7_R5}, idn("RETURN_RECORD_BEFORE_RETURN")),
            ("Codex 'in step r2_return': the same with an r2 return record (a core key, too)",
             [nf("per_disk_separation[0].separation_ke", site="r2_return")], {"ex": kex, "calls": _R7_R5},
             idn("RETURN_RECORD_BEFORE_RETURN", "R2_RETURN_RECORD_AT_CORE_KEY")),
            ("an IN_STEP kernel exception at steps_done r5 with a chain at r5 + 1 and r5 + 1 observer calls",
             chain_step("j_bt", "RELEASE", 6, _R7_R5 + 1), {"ex": kex, "calls": _R7_R5 + 1},
             idn("STEP_RECORD_AFTER_STEPS_DONE", "EXCEPTION_STEPS_DONE_BELOW_OBSERVER_CALLS")),
        )
        for label, recs, kw, codes in exc_bad:
            with self.subTest(label):
                r1, fin = _b2_twice_exc(drv, "R7", recs, **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                self.assertEqual(_b2_idn(r1), codes, r1["tech_reasons_tool"][:6])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        with self.subTest("Codex 'in step -1': phase step -1 is not a complete exception place (the repeat is not a FAIL)"):
            r1, fin = _b2_twice_exc(drv, "R7", [], ex=dict(kex, phase_step=-1), calls=_R7_R5)
            # v2.5 (R3RC4-P101) changed expectation: v2.4 classed attempt 1 TECH-arm (the repeat then fell to
            # REPEAT_EVIDENCE_INCOMPLETE); a phase step the arm runner cannot write is now record damage = TECH-tool,
            # so attempt 2 in the same pin is TECH_TOOL_RERUN_IN_SAME_PIN (still never a FAIL)
            self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1["tech_reasons"][:4])
            self.assertIn(_V25_PLACE + ":IN_STEP_FORM", r1["tech_reasons_tool"])
            self.assertEqual((fin["class"], bool(fin.get("deterministic_fail"))), (drv.CLASS_TECH_TOOL, False))
            self.assertIn("TECH_TOOL_RERUN_IN_SAME_PIN", fin.get("tech_reasons_tool") or [])
        controls = (
            ("Codex correct_site: a core key's leaf at core_return", {"core_mut": sep_nan, "records": [nf(leaf)]}),
            ("an r2-own key's leaf at r2_return after the core's record",
             {"core_mut": both_nan, "records": [nf(leaf), nf(r2key, site="r2_return")]}),
            ("the auto records of a core with both kinds of key non-finite (the arm's write order)", {"core_mut": both_nan}),
            ("two calls' chains in order", {"core_mut": null_blade_sums, "extra_records": chain9 + chain10}),
        )
        for label, kw in controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_ARM, r1["tech_reasons"][:6])
                self.assertEqual(_b2_idn(r1), [])
                self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        exc_controls = (
            ("Codex 'in step': an IN_STEP kernel exception without records (deterministic FAIL twice)", [],
             {"ex": kex, "calls": _R7_R5}, drv.CLASS_TECH_ARM),
            ("a POST_LOOP kernel exception with a core return record", [nf("per_disk_separation[0].separation_ke")],
             {"ex": dict(kex, timing="POST_LOOP", phase=None, phase_step=None, steps_done=None), "calls": _R7_PLANNED},
             None),
            ("a PRE_STEP signal (the core returned before its tracker mark / inside r2's finally) with a core return record",
             [nf("per_disk_separation[0].separation_ke")], {"ex": _v23_signal_ex(drv), "calls": _R7_PLANNED},
             drv.CLASS_TECH_RESOURCE),
        )
        for label, recs, kw, want in exc_controls:
            with self.subTest(f"control: {label}"):
                r1, fin = _b2_twice_exc(drv, "R7", recs, **kw)
                self.assertEqual(_b2_idn(r1), [], r1["tech_reasons_tool"][:6])
                if want is not None:
                    self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        with self.subTest("record form: each source writes its own reason (nonfinite_record_ok)"):
            ok = drv.nonfinite_record_ok
            for r, want in ((nf("P_bar_W"), True), (nf("P_bar_W", site="r2_return"), True),
                            (nf("P_bar_W", site="other:helper"), True), (nf("P_bar_W", reason="NONFINITE_OBSERVER"), False),
                            (_v23_obs_rec("loads_observed.P_bar_W"), True),
                            (nf("loads_observed.P_bar_W", site="observer"), False), (nf_step("j_bn", "PINCH", 2, 2), True)):
                self.assertIs(ok(r), want, r)
        with self.subTest("identity: complete only in the written forms (identity_complete)"):
            ic = drv.identity_complete
            step_nf = {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": "j_bn", "phase": "PINCH", "phase_step": 2,
                       "step": 2, "kind": "nan"}
            self.assertIs(ic({"nonfinite_first": step_nf}), True)
            for k, v in (("reason", "NONFINITE_AT_RETURN"), ("phase_step", 0), ("phase_step", True), ("step", 2.0),
                         ("site", "steps")):
                self.assertIs(ic({"nonfinite_first": dict(step_nf, **{k: v})}), False, (k, v))
            ret_nf = nf("P_bar_W")
            self.assertIs(ic({"nonfinite_first": ret_nf}), True)
            for k, v in (("phase_step", 3), ("step", 3), ("reason", "NONFINITE_OBSERVER"), ("site", "other:a b")):
                self.assertIs(ic({"nonfinite_first": dict(ret_nf, **{k: v})}), False, (k, v))
            ex_id = {k: kex.get(k) for k in drv._IDENTITY_EXCEPTION_KEYS}
            self.assertIs(ic({"exception": ex_id}), True)
            for k, v in (("timing", "WHENEVER"), ("first_repo_line", True), ("first_repo_line", 0), ("phase_step", 0),
                         ("steps_done", -1), ("phase", "")):
                self.assertIs(ic({"exception": dict(ex_id, **{k: v})}), False, (k, v))
        with self.subTest("environment key: complete only in its written form (_key_complete)"):
            kc = drv._key_complete
            full = {"python_version": "3.10.0", "numpy_version": "1.26.0", "blas_name": "synthetic", "blas_version": ["1"],
                    "blas_core": "synthetic", "cpu_model": "synthetic"}
            self.assertIs(kc(full), True)
            for k, v in (("cpu_model", False), ("cpu_model", 0), ("blas_core", ["x"]), ("blas_version", "1"),
                         ("blas_version", [1]), ("python_version", "미기록"), ("numpy_version", " ")):
                self.assertIs(kc(dict(full, **{k: v})), False, (k, v))
            self.assertIs(kc(dict(full, extra="x")), False)
        for key, want_final, det in ((False, drv.CLASS_TECH_TOOL, False), ("SYNTH_CPU", drv.CLASS_FAIL, True)):
            with self.subTest(f"Codex cpu_model={key!r} twice (the same environment record both times)"):
                env = dict(_V2_OLD_ENV, cpu_model=key)
                atts = [_v2_nan_load(drv, "R7", i, env=env) for i in (1, 2)]
                res = [drv.classify_attempt(a["receipt"], a["run_record"], drv.spec_by_tag()["R7"]) for a in atts]
                fin = drv.resolve_arm(res)
                self.assertEqual(res[0]["class"], drv.CLASS_TECH_ARM, res[0]["tech_reasons"][:4])
                self.assertEqual((fin["class"], bool(fin.get("deterministic_fail"))), (want_final, det))
        with self.subTest("the tool's r2-own key list = the frozen r2 module's own keys (AST, test_72's derivation)"):
            self.assertEqual(len(_r2_own_keys()), 23)
            self.assertEqual(getattr(drv, "R2_OWN_TOP_KEYS", None), _r2_own_keys())


class TestR3B2TwinsAndMaximum(unittest.TestCase):
    def test_108_twin_window_fields_and_positive_row_maximum(self) -> None:
        """R3V23-P105 (Codex records.py): the observer writes each window's maximum mean twice from one dict (loads_observed
        P_bar_* and pinch_window.*.max_mean) and each phase maximum from its own positive rows (the first row of the largest
        w: strict >; max_at_step = phase start + max_at_phase_step - 1; the ULP ratio w / ulp(K_before) or null).  Twins
        not bit-equal, one null twin, twins null with different record kinds, a maximum that is not its rows' (Codex
        max -1 / 1 / NaN on one positive row) and a maximum position off its phase step are record defects = TECH-tool, no
        value published (a NaN twin or maximum twice is never a deterministic FAIL).  Rows cut at the row cap or lost to a
        located on_step failure bind only what they still show."""
        drv = _drv()
        dup = "OBSERVER_DUPLICATE_FIELD"
        nan = float("nan")

        def mirror(w=None, val=None):
            def mut(o):
                o["pinch_window"] = {x: {"max_mean": o["loads_observed"][f"P_bar_{x}"], "full_coverage": True}
                                     for x in ("W", "W_half", "W_double")}
                if w is not None:
                    o["pinch_window"][w]["max_mean"] = val(o) if callable(val) else val
            return mut

        def obs_rec(path, kind="nan"):
            return nf(path, kind, site="observer", reason="NONFINITE_OBSERVER")

        for w in ("W", "W_half", "W_double"):
            with self.subTest(f"Codex: finite P_bar_{w} next to pinch_window.{w}.max_mean NaN (its record), twice"):
                r1, fin = _v21_twice(drv, "R7", obs_mut=mirror(w, nan), records=[obs_rec(f"pinch_window.{w}.max_mean")])
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1["tech_reasons"][:4])
                self.assertIn(f"{dup}:{w}", r1["tech_reasons_tool"])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        core_obs_nan = {"core_mut": lambda c: c.update(P_bar_W=nan)}
        twins = (
            ("pinch_window.W.max_mean one ulp above P_bar_W",
             {"obs_mut": mirror("W", lambda o: math.nextafter(o["loads_observed"]["P_bar_W"], 1.0))}),
            ("both twins null, records of different kinds (nan / +inf)",
             {**core_obs_nan, "obs_mut": lambda o: (o["loads_observed"].update(P_bar_W=nan), mirror("W", nan)(o)),
              "records": [nf("P_bar_W"), obs_rec("loads_observed.P_bar_W"), obs_rec("pinch_window.W.max_mean", "+inf")]}),
            ("both twins null, a record on one twin only",
             {**core_obs_nan, "obs_mut": lambda o: (o["loads_observed"].update(P_bar_W=nan), mirror("W", nan)(o)),
              "records": [nf("P_bar_W"), obs_rec("loads_observed.P_bar_W")]}),
        )
        for label, kw in twins:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1["tech_reasons"][:4])
                self.assertIn(f"{dup}:W", r1["tech_reasons_tool"])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        for label, kw, want in (
                ("control: twins bit-equal", {"obs_mut": mirror()}, drv.CLASS_OK),
                ("control: both twins null with records of one kind (and the core's)",
                 {**core_obs_nan, "obs_mut": lambda o: (o["loads_observed"].update(P_bar_W=nan), mirror("W", nan)(o)),
                  "records": [nf("P_bar_W"), obs_rec("loads_observed.P_bar_W"), obs_rec("pinch_window.W.max_mean")]},
                 drv.CLASS_TECH_ARM)):
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertFalse([r for r in r1["tech_reasons_tool"] if str(r).startswith(dup)])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        spec3 = drv.spec_by_tag()["R3"]
        mism = "CROSSCHECK:positive_rows_consistent:ROW_MAX_ROW_MISMATCH"
        for label, val in (("Codex max -1 on one positive row", -1.0), ("Codex max 1 on one positive row", 1.0),
                           ("the row's w one ulp up", None)):
            with self.subTest(label):
                def mut(o, v=val):
                    st = o["per_phase"]["PINCH"]
                    st["max_w_blade_positive"] = v if v is not None else math.nextafter(st["max_w_blade_positive"], 1.0)
                att = _v2_att(drv, "R3", 1, obs_mut=mut)
                res = drv.classify_attempt(att["receipt"], att["run_record"], spec3)
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
                self.assertIn(mism, res["tech_reasons_tool"])
        with self.subTest("Codex max -1 in a suite: TECH_HOLD, no value published"):
            suite = {t: [_v2_att(drv, t, 1)] for t in TAGS}
            suite["R3"] = [_v2_att(drv, "R3", 1, obs_mut=lambda o: o["per_phase"]["PINCH"].update(max_w_blade_positive=-1.0))]
            r = _v21_suite(drv, suite)
            self.assertEqual(r["verdict"], drv.VERDICT_TECH, r["summary"].get("reasons"))
            self.assertEqual(r["cls"]["R3"], drv.CLASS_TECH_TOOL)
        with self.subTest("Codex max NaN with its record, twice: TECH-tool (never a deterministic FAIL)"):
            kw = {"obs_mut": lambda o: o["per_phase"]["PINCH"].update(max_w_blade_positive=nan),
                  "records": [obs_rec("per_phase.PINCH.max_w_blade_positive")]}
            atts = [_v2_att(drv, "R3", i, **kw) for i in (1, 2)]
            res = [drv.classify_attempt(a["receipt"], a["run_record"], spec3) for a in atts]
            fin = drv.resolve_arm(res)
            self.assertEqual(res[0]["class"], drv.CLASS_TECH_TOOL, res[0]["tech_reasons"][:4])
            self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        posm = "CROSSCHECK:positive_rows_consistent:ROW_MAX_POSITION_MISMATCH"
        for label, upd, code in (
                ("max_at_step 8 for max_at_phase_step 7", {"max_at_step": 8}, posm),
                ("max_at_step null next to max_at_phase_step 7", {"max_at_step": None}, posm),
                ("k_before_at_max not the row's", {"k_before_at_max": 1.0}, mism),
                ("w_b_at_max not the row's", {"w_b_at_max": 1.0}, mism),
                ("n_mass_nodes_at_max not the row's", {"n_mass_nodes_at_max": 99}, mism),
                ("a ULP ratio over the row's K_before = 0 (the observer writes null)", {"ulp_ratio_at_max": 1.0}, mism)):
            with self.subTest(f"R7 one PINCH row at phase step 7: {label}"):
                rec = make_receipt(drv, "R7", obs_mut=lambda o, u=upd: o["per_phase"]["PINCH"].update(u))
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
                self.assertIn(code, res["tech_reasons_tool"])
        sp = _v22_sp(drv)
        h = sp / 2.0
        two = [row("PINCH", 7, 7, h), row("PINCH", 9, 9, h)]
        for label, upd, want in (("two rows of the same w: the maximum is the first (strict >)", None, drv.CLASS_OK),
                                 ("the same rows, the maximum moved to the second row",
                                  {"max_at_phase_step": 9, "max_at_step": 9}, drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                rec = make_receipt(drv, "R7", rows=two,
                                   obs_mut=(lambda o, u=upd: o["per_phase"]["PINCH"].update(u)) if upd else None)
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], want, res["tech_reasons"][:4])
                if want == drv.CLASS_TECH_TOOL:
                    self.assertIn(mism, res["tech_reasons_tool"])
        ws = (1e-23, 3e-23, 2e-23, 5e-23)   # PINCH steps 5 · 6 · 7 · 8; the row cap keeps three
        total = ((ws[0] + ws[1]) + ws[2]) + ws[3]
        rows4 = [row("PINCH", 5 + i, 5 + i, w) for i, w in enumerate(ws)]

        def cut3(extra=None):
            def mut(o):
                o["positive_rows"] = o["positive_rows"][:3]
                o["positive_rows_dropped"] = 1
                if extra:
                    o["per_phase"]["PINCH"].update(extra)
            return mut

        for label, rows, extra, want in (
                ("rows cut at the cap: the maximum at the dropped row (5e-23 > every kept row)", rows4, None, drv.CLASS_OK),
                ("rows cut at the cap: a dropped-row maximum not above the kept maximum 3e-23", rows4,
                 {"max_w_blade_positive": 3e-23}, drv.CLASS_TECH_TOOL),
                ("rows cut at the cap: the maximum at a kept row must be that row's",
                 [row("PINCH", 5 + i, 5 + i, w) for i, w in enumerate((1e-23, 5e-23, 2e-23, 3e-23))], None, drv.CLASS_OK),
                ("rows cut at the cap: a kept-row maximum position with another value",
                 [row("PINCH", 5 + i, 5 + i, w) for i, w in enumerate((1e-23, 5e-23, 2e-23, 3e-23))],
                 {"max_w_blade_positive": 4e-23}, drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                tot = sum(r["w_blade"] for r in rows) if rows is not rows4 else total
                with mock.patch.object(drv, "POS_ROW_CAP", 3):
                    rec = make_receipt(drv, "R7", rows=rows, core_mut=lambda c, t=tot: set_ledger_positive(c, blade=t),
                                       obs_mut=cut3(extra))
                    res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], want, res["tech_reasons"][:6])
                if want == drv.CLASS_TECH_TOOL:
                    self.assertIn(mism, res["tech_reasons_tool"])
        for label, mx, want in (("a located on_step failure lost the maximum row (stored 5e-23 >= the kept rows)", 5e-23,
                                 drv.CLASS_TECH_RESOURCE),
                                ("a located on_step failure: a stored maximum below a kept row", 2e-23, drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                def lost(o, m=mx):
                    o["positive_rows"] = o["positive_rows"][:3]
                    o["per_phase"]["PINCH"].update(max_w_blade_positive=m)
                    _v22_fail_at(8, "PINCH", 8, "on_step")(o)
                rec = make_receipt(drv, "R7", rows=rows4, core_mut=lambda c: set_ledger_positive(c, blade=total),
                                   obs_mut=lost)
                res = classify(drv, "R7", rec)
                self.assertEqual(res["class"], want, res["tech_reasons"][:6])
        with self.subTest("control: the real observer's own positive rows and maxima"):
            rep, recs, ex = _v23_real_obs(drv)
            self.assertIsNone(ex)
            stored = s3b._sanitize_json(rep)
            self.assertEqual(stored["per_phase"]["PINCH"]["n_w_blade_positive"], 2)
            self.assertIsNotNone(stored["per_phase"]["PINCH"]["ulp_ratio_at_max"])
            self.assertEqual(drv.row_problems(stored, _V23_PHASES), [])


class TestR3B2SignalWaiver(unittest.TestCase):
    def test_109_signal_waiver_only_for_a_cut_call_the_receipt_binds(self) -> None:
        """R3R3-P201 (P1, Codex signals.py; R3RC-P301's widening): the waiver of a cut call is granted only when the receipt
        binds it to that call - a signal exception inside the core's step n (IN_STEP, steps_done = n = the observer's real
        projection calls, the exception's phase / phase step = step n's place in the schedule), 2n extra KE reads, the
        calls per phase of the schedule up to step n (a located on_step failure at an earlier step explains one missing
        count of its own phase), no located failure at step n, and step n's records unique, in the observer's write order
        and a prefix of one call's chain.  The record list never picks the cut step.  Anything else keeps the v2.2 rules (a
        lone record = TECH-tool); a signal with nothing to waive stays TECH-resource (PRE_STEP · before the call's count)."""
        drv = _drv()
        spec7 = drv.spec_by_tag()["R7"]
        n = _R7_R5
        sig = _v23_signal_ex(drv)
        ok = _b2_sig(drv, "R7", n)
        full = {"PINCH": 54962, "DWELL": 6678, "RELEASE": 5}

        def run(fields=("j_bt",), ex=ok, calls=n, core="none", obs_extra=None):
            recs = [nf_step(p, "RELEASE", 5, n) for p in fields]
            rec, rr = _v23_exc_receipt(drv, "R7", recs, calls=calls, ex=ex, obs_extra=obs_extra)
            if core != "none":
                rec["core_result_raw"] = core
            res = drv.classify_attempt(rec, rr, spec7)
            return res, drv.resolve_arm([res]).get("next_action")

        def cbp(**upd):
            return {"calls_by_phase": dict(full, **upd)}

        table = (
            ("Codex genuine PRE_STEP shape (no call, no record)", dict(fields=(), ex=sig, calls=0), drv.CLASS_TECH_RESOURCE),
            ("Codex before the call's count (IN_STEP n, calls n - 1, no record)", dict(fields=(), calls=n - 1),
             drv.CLASS_TECH_RESOURCE),
            ("Codex matching prefix (lone j_bt of the cut call)", {}, drv.CLASS_TECH_RESOURCE),
            ("Codex pre with late record (PRE_STEP never waives)", dict(ex=sig), drv.CLASS_TECH_TOOL),
            ("Codex bad step (steps_done n - 1 < calls n)", dict(ex=dict(ok, steps_done=n - 1)), drv.CLASS_TECH_TOOL),
            # added after the targeted mutants (b2_notes section 6, C03): the core's place is that of step steps_done
            # (after `steps_done += 1`, 3B L1268) or of the next step (its loop head L1226 ran first), never the one
            # before - steps_done n + 1 next to step n's place binds no cut call (the calls <= steps_done identity
            # rule passes, so only the waiver's own steps_done = calls comparison sees it)
            ("steps_done n + 1 next to step n's place and n calls", dict(ex=dict(ok, steps_done=n + 1)),
             drv.CLASS_TECH_TOOL),
            ("Codex bad phase (PINCH for step n)", dict(ex=dict(ok, phase="PINCH")), drv.CLASS_TECH_TOOL),
            ("Codex late post (POST_LOOP)", dict(ex=dict(ok, timing="POST_LOOP")), drv.CLASS_TECH_TOOL),
            ("Codex missing calls", dict(calls=None), drv.CLASS_TECH_TOOL),
            ("Codex negative calls", dict(calls=-1), drv.CLASS_TECH_TOOL),
            ("Codex malformed core (core_result_raw = [])", dict(core=[]), drv.CLASS_TECH_TOOL),
            ("Codex repeat (j_bt twice)", dict(fields=("j_bt", "j_bt")), drv.CLASS_TECH_TOOL),
            ("Codex ordering (W_b before j_bt)", dict(fields=("W_b", "j_bt")), drv.CLASS_TECH_TOOL),
            ("Codex broken chain (j_bt and w_blade without W_b)", dict(fields=("j_bt", "w_blade")), drv.CLASS_TECH_TOOL),
            ("Codex earlier (calls n + 1)", dict(calls=n + 1), drv.CLASS_TECH_TOOL),
            ("extra KE reads 2n - 1", dict(obs_extra={"extra_observation_calls": 2 * n - 1}), drv.CLASS_TECH_TOOL),
            ("RELEASE calls 4 (the cut call's count not reached, yet a record of it)", dict(obs_extra=cbp(RELEASE=4)),
             drv.CLASS_TECH_TOOL),
            ("an earlier phase one short without a located failure", dict(obs_extra=cbp(PINCH=54961)), drv.CLASS_TECH_TOOL),
            ("a later phase with a call", dict(obs_extra=cbp(HOLD_FREE=1)), drv.CLASS_TECH_TOOL),
            ("an unknown phase key", dict(obs_extra=cbp(BOGUS=0)), drv.CLASS_TECH_TOOL),
            ("calls per phase not a table", dict(obs_extra={"calls_by_phase": None}), drv.CLASS_TECH_TOOL),
            ("steps_done a float", dict(ex=dict(ok, steps_done=float(n))), drv.CLASS_TECH_TOOL),
            ("phase step 6 for step n", dict(ex=dict(ok, phase_step=6)), drv.CLASS_TECH_TOOL),
            ("a located on_step MemoryError at PINCH 7 explains PINCH one short",
             dict(obs_extra={**_b2_fail_at(7, "PINCH", 7), **cbp(PINCH=54961)}), drv.CLASS_TECH_RESOURCE),
            ("a located on_step MemoryError at PINCH 7 does not explain PINCH two short",
             dict(obs_extra={**_b2_fail_at(7, "PINCH", 7), **cbp(PINCH=54960)}), drv.CLASS_TECH_TOOL),
            ("a located on_step MemoryError at PINCH 7 does not explain RELEASE one short",
             dict(obs_extra={**_b2_fail_at(7, "PINCH", 7), **cbp(PINCH=54961, RELEASE=4)}), drv.CLASS_TECH_TOOL),
            ("a located K-read failure (not on_step) does not explain a missing count",
             dict(obs_extra={**_b2_fail_at(7, "PINCH", 7, "before"), **cbp(PINCH=54961)}), drv.CLASS_TECH_TOOL),
            ("a located on_step failure at the cut step itself (that step is the failure's, not the waiver's)",
             dict(obs_extra=_b2_fail_at(n, "RELEASE", 5)), drv.CLASS_TECH_RESOURCE),
        )
        for label, kw, want in table:
            with self.subTest(label):
                res, act = run(**kw)
                self.assertEqual(res["class"], want, (res["class"], res["tech_reasons"][:6]))
                self.assertEqual(act, "RERUN_ONCE" if want == drv.CLASS_TECH_RESOURCE else "FIX_TOOL_NEW_PIN")
                if want == drv.CLASS_TECH_RESOURCE:
                    self.assertEqual(_v21_contra(res), [])
                    self.assertEqual(_b2_idn(res), [])
        with self.subTest("locate_step: the schedule's (phase, phase step) of a global step"):
            loc = getattr(drv, "locate_step", None)
            self.assertIsNotNone(loc)
            ph = spec7["phases"]
            for k, want in ((1, ("PINCH", 1)), (54962, ("PINCH", 54962)), (54963, ("DWELL", 1)), (n, ("RELEASE", 5)),
                            (_R7_PLANNED, ("HOLD_FREE", 13355)), (0, None), (_R7_PLANNED + 1, None), (True, None),
                            (5.0, None)):
                self.assertEqual(loc(ph, k), want, k)
        # v2.4 bundle 2, added with the fix (b2_notes): the receipt binds the cut call only in native ints (a float place
        # or count compares equal to the int one, so a class row cannot see it - read the waiver itself)
        with self.subTest("signal_cut_step reads native ints only (phase step · calls per phase · steps_done)"):
            recs = [nf_step("j_bt", "RELEASE", 5, n)]
            rec, _rr = _v23_exc_receipt(drv, "R7", recs, calls=n, ex=ok)
            self.assertEqual(drv.signal_cut_step(rec, None, n, recs, spec7["phases"]), n)
            for label, mut in (("phase step 5.0", lambda r: r["exception"].update(phase_step=5.0)),
                               ("PINCH calls 54962.0", lambda r: r["observer"]["calls_by_phase"].update(PINCH=54962.0)),
                               ("steps_done float", lambda r: r["exception"].update(steps_done=float(n)))):
                other = copy.deepcopy(rec)
                mut(other)
                self.assertIsNone(drv.signal_cut_step(other, None, n, recs, spec7["phases"]), label)
        # v2.4 bundle 2, added with the fix (b2_notes): a cut maximum update only in the cut call's own phase, at its own
        # step and phase step, over an earlier maximum of that phase (n_w_blade_positive counts the cut call too)
        m = 54962

        def ulp_rec(ph="PINCH"):
            return [nf(f"per_phase.{ph}.ulp_ratio_at_max", "+inf", site="observer", reason="NONFINITE_OBSERVER")]

        def pmax(ph="PINCH", phase_step=m, **upd):
            d = _v23_phase_max(ph, m, phase_step=phase_step)
            d["per_phase"][ph].update(upd)
            return d

        for label, recs, extra, want in (
                ("control: the cut call's own maximum update (its phase · step · phase step, an earlier maximum)",
                 ulp_rec(), pmax(), drv.CLASS_TECH_RESOURCE),
                ("the cut call's maximum is its phase's first positive w (n_w_blade_positive 1: no earlier ratio left)",
                 ulp_rec(), pmax(n_w_blade_positive=1), drv.CLASS_TECH_TOOL),
                ("max_at_phase_step one before the cut call's own (54961 for step 54962)", ulp_rec(), pmax(phase_step=m - 1),
                 drv.CLASS_TECH_TOOL),
                ("another phase's maximum at the cut step (a DWELL entry with max_at_step 54962)", ulp_rec("DWELL"),
                 pmax("DWELL", phase_step=1), drv.CLASS_TECH_TOOL)):
            with self.subTest(f"cut maximum update: {label}"):
                rec, rr = _v23_exc_receipt(drv, "R7", recs, calls=m, ex=_b2_sig(drv, "R7", m), obs_extra=extra)
                res = drv.classify_attempt(rec, rr, spec7)
                self.assertEqual(res["class"], want, (res["class"], res["tech_reasons"][:6]))
                if want == drv.CLASS_TECH_TOOL:
                    self.assertIn(f"{_CONTRA}:OBSERVER_RECORD_AT_NON_VALUE_LEAF", res["tech_reasons_tool"])
                else:
                    self.assertEqual(_v21_contra(res), [])
        # added after the targeted mutants (b2_notes section 6, B03): the waiver lifts the chain rules (a missing W_b /
        # w_blade) and the observed-sum reading of the cut call, never the kinds of the records it did write
        for label, kinds, want in (
                ("control: j_bt NaN then W_b NaN (a prefix of the cut call's chain, possible kinds)", ("nan", "nan"),
                 drv.CLASS_TECH_RESOURCE),
                ("j_bt NaN then W_b +inf (W_b = j_bt vx - j_bn vy is NaN): a kind defect of the cut call itself",
                 ("nan", "+inf"), drv.CLASS_TECH_TOOL)):
            with self.subTest(f"cut call kinds: {label}"):
                recs = [nf_step("j_bt", "RELEASE", 5, n, kinds[0]), nf_step("W_b", "RELEASE", 5, n, kinds[1])]
                rec, rr = _v23_exc_receipt(drv, "R7", recs, calls=n, ex=ok)
                res = drv.classify_attempt(rec, rr, spec7)
                self.assertEqual(res["class"], want, (res["class"], res["tech_reasons"][:6]))
                if want == drv.CLASS_TECH_TOOL:
                    self.assertIn(f"{_CONTRA}:STEP_CHAIN_KIND", res["tech_reasons_tool"])
                else:
                    self.assertEqual(_v21_contra(res), [])


class TestR3B2RealSignal(unittest.TestCase):
    """Short real MPM runs (12c, seed 202, 5 PINCH steps) = smoke tests only, never registered arms.  The signal is an
    in-process exception (the worker handler's TerminationSignal raised by a hook or a trace event), never an OS signal."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def _nan_signal_run(self):
        """Call 3 of the projection returns j_bt = NaN; a TerminationSignal is raised right after its j_bt record (the
        handler runs at the next check after the record call; j_bt does not enter the PINCH impulse samples)."""
        drv = _drv()
        real = s3b.pilot.project_top_blade_unilateral
        n_calls = [0]

        def fake(*a, **k):
            out = real(*a, **k)
            n_calls[0] += 1
            return (out[0], float("nan")) if n_calls[0] == 3 else out

        def hook(o, **kw):
            if kw["call"] != 3:
                return
            real_nf = o._nf

            def nf_then_signal(field, *a, **k):
                real_nf(field, *a, **k)
                if field == "j_bt":
                    del o._nf
                    raise drv.TerminationSignal("SIGTERM")
            o._nf = nf_then_signal

        dt = 0.5 * cm.dt_cfl(12)
        with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", fake):
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 5, dt, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None, test_hook=hook)
        return drv, rec

    def test_110_real_in_step_signal_cut_with_its_record_is_tech_resource(self) -> None:
        """R3R3-P201 with the re-check's M55 (the IN_STEP waiver had no test with a real record): a signal raised inside
        on_step of call 3 right after its j_bt NaN record (the core frame on the traceback = IN_STEP, steps_done 3, PINCH
        phase step 3; 3 calls, 6 KE reads, PINCH 3) - its own records agree with its own report = TECH-resource, rerun
        once.  The same receipt with a PRE_STEP / POST_LOOP place, steps_done 2, 5 KE reads or PINCH 2 calls is TECH-tool."""
        drv, rec = self._nan_signal_run()
        ex, obs = rec["exception"], rec["observer"]
        self.assertIsNone(rec["core_result_raw"])
        self.assertEqual((ex["type"], ex["timing"], ex["phase"], ex["phase_step"], ex["steps_done"]),
                         ("TerminationSignal", "IN_STEP", "PINCH", 3, 3))
        self.assertEqual((obs["real_projection_calls"], obs["extra_observation_calls"], obs["calls_by_phase"]),
                         (3, 6, {"PINCH": 3}))
        self.assertEqual([(r["step"], r["path"], r["kind"]) for r in rec["nonfinite_records"] if r["site"] == "step"],
                         [(3, "j_bt", "nan")])
        res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
        self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:6])
        self.assertEqual(_v21_contra(res), [])
        self.assertEqual(drv.resolve_arm([res]).get("next_action"), "RERUN_ONCE")
        with self.subTest("record (E): this run's drop counts by source"):
            self.assertEqual(rec.get("nonfinite_dropped_by_source"),
                             {"step": {"dropped": 0, "first": None}, "sanitizer": {"dropped": 0, "first": None},
                              "receipt_cap": {"dropped": 0, "first": None}})
        for label, mut in (
                ("PRE_STEP place", lambda r: r["exception"].update(timing="PRE_STEP", phase=None, phase_step=None,
                                                                   steps_done=None)),
                ("POST_LOOP place", lambda r: r["exception"].update(timing="POST_LOOP", phase=None, phase_step=None,
                                                                    steps_done=None)),
                ("steps_done 2 (< the observer's 3 calls)", lambda r: r["exception"].update(steps_done=2)),
                ("5 KE reads", lambda r: r["observer"].update(extra_observation_calls=5)),
                ("PINCH 2 calls", lambda r: r["observer"].update(calls_by_phase={"PINCH": 2}))):
            with self.subTest(f"stays TECH-tool: {label}"):
                other = copy.deepcopy(rec)
                mut(other)
                res2 = drv.classify_attempt(other, None, None, check_identity=False, run_record_required=False)
                self.assertEqual(res2["class"], drv.CLASS_TECH_TOOL, res2["tech_reasons"][:6])

    def _cut(self, kind: str, k: int, text: str):
        """Raise `kind` at the line event of the driver line whose text is `text` during call k (Codex cuts.py, the line
        found by its text in this copy of the driver)."""
        drv = _drv()
        src = Path(drv.__file__).read_text(encoding="utf-8").splitlines()
        hits = [i + 1 for i, s in enumerate(src) if s.strip() == text]
        self.assertEqual(len(hits), 1, text)
        line = hits[0]
        pre_call = text.startswith(("k_before = obs._extra", "ret = real(", "obs.real_calls += 1"))

        def watch(fr, event, arg):
            if fr.f_code.co_filename != drv.__file__:
                return None
            if fr.f_code.co_name != "<lambda>" and event == "line" and fr.f_lineno == line:
                state = fr.f_locals.get("self", fr.f_locals.get("obs"))
                if state.real_calls + int(pre_call) == k:
                    sys.settrace(None)
                    if kind == "MemoryError":
                        raise MemoryError("test")
                    raise drv.TerminationSignal("synthetic")
            return watch

        dt = 0.5 * cm.dt_cfl(12)
        sys.settrace(watch)
        try:
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 5, dt, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        finally:
            sys.settrace(None)
        return drv, rec, drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)

    def test_111_real_cut_points_keep_their_class(self) -> None:
        """Codex cuts.py (the five honest cut points stay TECH-resource) + R3FX-P301 (a signal between the two PINCH
        appends: the report no longer fails on 3 dt against 2 samples) + R3RC-P301 (a MemoryError caught inside on_step of
        call 3 before its count / its PINCH sample: the located failure explains that one count and sample = TECH-resource,
        not a calls-per-phase / blade-diag / load contradiction)."""
        cuts = (
            ('k_before = obs._extra(lambda: cm.grid_ke(mass, gv), "before", obs.real_calls + 1)', 2, 4, {"PINCH": 2}),
            ("ret = real(xy, mass, gv, y_b, vxb, vyb, dt_ph, g_in, *args, **kwargs)", 2, 5, {"PINCH": 2}),
            ("obs.real_calls += 1", 2, 5, {"PINCH": 2}),
            ('k_after = obs._extra(lambda: cm.grid_ke(mass, gv), "after", obs.real_calls)', 3, 5, {"PINCH": 2}),
            ('st["calls"] += 1', 3, 6, {"PINCH": 2}),
            ("self.pinch_ps.append(p_bn)", 3, 6, {"PINCH": 3}),
            ('for fld, val in (("j_bn", j_bn), ("j_bt", j_bt), ("K_before", k_before), ("K_after", k_after)):', 3, 6,
             {"PINCH": 3}),
        )
        for text, calls, extra, cbp in cuts:
            with self.subTest(f"signal before '{text[:40]}' in call 3"):
                drv, rec, res = self._cut("signal", 3, text)
                ex, obs = rec["exception"], rec["observer"]
                self.assertEqual((ex["timing"], ex["steps_done"], ex["phase_step"]), ("IN_STEP", 3, 3))
                self.assertEqual((obs["real_projection_calls"], obs["extra_observation_calls"], obs["calls_by_phase"]),
                                 (calls, extra, cbp))
                self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:6])
                self.assertEqual(drv.resolve_arm([res]).get("next_action"), "RERUN_ONCE")
        with self.subTest("signal between the PINCH appends of call 2"):
            drv, rec, res = self._cut("signal", 2, "self.pinch_ps.append(p_bn)")
            self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:6])
        for text in ('st["calls"] += 1', "self.pinch_ps.append(p_bn)"):
            with self.subTest(f"MemoryError before '{text}' in call 3 (caught by on_step)"):
                drv, rec, res = self._cut("MemoryError", 3, text)
                obs = rec["observer"]
                self.assertIsNotNone(rec["core_result_raw"])
                self.assertEqual(obs["memory_errors"], 1)
                self.assertEqual(obs["extra_call_failures"],
                                 [{"step": 3, "phase": "PINCH", "phase_step": 3, "which": "on_step", "type": "MemoryError"}])
                self.assertEqual(res["class"], drv.CLASS_TECH_RESOURCE, res["tech_reasons"][:6])


class TestR3B2PinchPairs(unittest.TestCase):
    def test_112_pinch_samples_stored_as_pairs(self) -> None:
        """R3FX-P301 (Codex signals.py cut1-3): a signal inside the PINCH dt append of call k (after the dt, before the
        sample) leaves k dt and k - 1 samples; the report reads only the complete pairs (I_pinch of k - 1 pairs, never 2
        dt against 1 sample or a length error)."""
        drv = _drv()
        for k, want in ((1, 0.0), (2, 69.44444444444444), (3, 138.88888888888889)):
            with self.subTest(f"signal inside the PINCH dt append of call {k}"):
                class Interrupt(list):
                    def append(self, x, k=k):
                        super().append(x)
                        if len(self) == k:
                            raise drv.TerminationSignal("synthetic")

                obs = drv.R3Observer(_V23_PHASES, sigma_y=cm.SIGMA_Y)
                obs.e_scale, obs.e_scale_status = 7 * cm.U_REF, "OK"
                obs.pinch_dts = Interrupt()
                wrap = obs.wrap(lambda *a, **kw: (0.5, 0.0))
                with mock.patch.object(cm, "grid_ke", return_value=1.0):
                    with self.assertRaises(drv.TerminationSignal):
                        for _ in range(k):
                            wrap(np.zeros((1, 2)), np.ones(100), np.zeros((1, 2)), 0.0, 0.0, -cm.V_B, 0.1, 600)
                rep = obs.report()
                self.assertEqual((len(obs.pinch_dts), len(obs.pinch_ps), len(getattr(obs, "pinch_pairs", ()))),
                                 (k, k - 1, k - 1))
                self.assertEqual(rep["loads_observed"]["I_pinch"], want)


class TestR3B2StoredSums(unittest.TestCase):
    def test_113_honest_observer_and_kernel_blade_sums_share_null_ness(self) -> None:
        """R3R2-P203 subcase (Codex Q4 · sums.py): with no counted observer error the observer adds the kernel's own
        w_blade at every call in the same order (L1082 = 3B L1497), so its stored sum and the kernel's sum_pos_blade
        cannot differ in null-ness (F3 observed NaN only, F4 / F5 kernel NaN only), nor be null with records of different
        kinds; and the kernel's total sum_pos_subproj (3B L1808) is non-finite whenever a partial is (F5: blade sum NaN,
        total finite).  Each is TECH-tool (no deterministic FAIL); F6 (cum_D_c alone non-finite) stays TECH-arm.  The
        receipt also records each source's drop count and its first dropped record (record only, no judgment)."""
        drv = _drv()
        nm = "STORED_VALUES_CONTRADICT:SUM_POS_BLADE_NULL_MISMATCH"
        km = "STORED_VALUES_CONTRADICT:SUM_POS_BLADE_KIND_MISMATCH"
        lap = "LA_A_PARTIAL_NONFINITE_BUT_SUM_FINITE"
        nan = float("nan")
        ls_sum = _v22_sp(drv)

        def kern(*keys):
            return lambda c: c["ledger_summary"].update({k: nan for k in keys})

        bad = (
            ("F3: the observed sum NaN (its record), the kernel sums finite",
             {"obs_mut": lambda o: o.update(sum_pos_blade_observed=nan),
              "records": [_v23_obs_rec("sum_pos_blade_observed")]}, (nm,)),
            ("F4 with row: the kernel's three blade sums NaN, the observed sum finite",
             {"core_mut": kern("sum_pos_blade", "sum_pos_subproj", "cum_D_c"), **_v22_obs_finite(drv)}, (nm,)),
            ("F5 with row: the kernel's blade sum NaN, its total finite",
             {"core_mut": kern("sum_pos_blade"), **_v22_obs_finite(drv)}, (nm, lap)),
            ("both sums null with records of different kinds (kernel +inf, observer NaN)",
             {"core_mut": lambda c: c["ledger_summary"].update(sum_pos_blade=math.inf, sum_pos_subproj=math.inf,
                                                                cum_D_c=-math.inf),
              "obs_mut": lambda o: o.update(sum_pos_blade_observed=nan), "rows": []}, (km,)),
        )
        for label, kw, codes in bad:
            with self.subTest(label):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, (r1["class"], r1["tech_reasons"][:4]))
                for c in codes:
                    self.assertTrue(any(str(r).startswith(c) for r in r1["tech_reasons_tool"]),
                                    (c, r1["tech_reasons_tool"][:8]))
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL, (fin["class"], fin.get("fail_reasons")))
        for label, kw in (("Codex F4 without a row (ROW_TOTAL first)",
                           {"core_mut": kern("sum_pos_blade", "sum_pos_subproj", "cum_D_c"),
                            "obs_mut": lambda o: o.update(sum_pos_blade_observed=ls_sum)}),
                          ("Codex F5 without a row", {"core_mut": kern("sum_pos_blade"),
                                                      "obs_mut": lambda o: o.update(sum_pos_blade_observed=ls_sum)})):
            with self.subTest(f"stays TECH-tool: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], drv.CLASS_TECH_TOOL, r1["tech_reasons"][:4])
                self.assertNotEqual(fin["class"], drv.CLASS_FAIL)
        for label, kw, want in (
                ("Codex F6: only cum_D_c NaN (both blade sums finite)",
                 {"core_mut": kern("cum_D_c"), "obs_mut": lambda o: o.update(sum_pos_blade_observed=ls_sum)},
                 drv.CLASS_TECH_ARM),
                ("H3: both blade sums null with records of one kind (the K_after chain)",
                 {"core_mut": null_blade_sums, "extra_records": chain_step("K_after", "PINCH", 9, 9)}, drv.CLASS_TECH_ARM),
                ("an observer K read failure located at step 9: the observed sum may skip that step (not clean)",
                 {"core_mut": null_blade_sums, **_v22_obs_finite(drv, _v22_fail_at(9, "PINCH", 9, "after"))},
                 drv.CLASS_TECH_RESOURCE)):
            with self.subTest(f"control: {label}"):
                r1, fin = _v21_twice(drv, "R7", **kw)
                self.assertEqual(r1["class"], want, r1["tech_reasons"][:6])
                self.assertFalse([r for r in r1["tech_reasons_tool"] if str(r).startswith("STORED_VALUES_CONTRADICT")])
                if want == drv.CLASS_TECH_ARM:
                    self.assertEqual((fin["class"], fin["deterministic_fail"]), (drv.CLASS_FAIL, True))
        with self.subTest("la_a_check: a partial null with its record next to a finite stored total"):
            ls0 = copy.deepcopy(make_core(dict(drv.spec_by_tag()["R7"]))["ledger_summary"])
            ls0["sum_pos_blade"] = None
            out = drv.la_a_check(ls0, nonfinite_paths={"ledger_summary.sum_pos_blade"})
            self.assertEqual(out["class"], drv.CLASS_TECH_TOOL)
            self.assertTrue(any(str(t).startswith(lap) for t in out["tech_reasons"]), out["tech_reasons"])
            ls0["sum_pos_subproj"] = None
            out2 = drv.la_a_check(ls0, nonfinite_paths={"ledger_summary.sum_pos_blade", "ledger_summary.sum_pos_subproj"})
            self.assertEqual(out2["class"], drv.CLASS_TECH_ARM, out2["tech_reasons"])
        with self.subTest("receipt record: each source's drop count and first dropped record"):
            with mock.patch.object(drv, "NONFINITE_CAP", 2):
                obs = drv.R3Observer(_V23_PHASES, sigma_y=cm.SIGMA_Y)
                for f in ("j_bn", "j_bt", "W_b"):
                    obs._nf(f, "PINCH", 1, 1, nan)
                self.assertEqual(obs.nonfinite_dropped, 1)
                self.assertEqual(getattr(obs, "nonfinite_first_dropped", None),
                                 {"phase": "PINCH", "phase_step": 1, "step": 1, "path": "W_b"})
                san = drv.SanitizeRecorder()
                wrapped = san.wrap(lambda o: o)

                def helper(o):
                    return wrapped(o)

                helper({"a": nan, "b": nan, "c": nan})
                self.assertEqual(san.dropped, 1)
                self.assertEqual(getattr(san, "first_dropped", None), {"site": "other:helper", "path": "c"})
                spec7 = drv.spec_by_tag()["R7"]
                recs = [nf_step(f, "PINCH", 1, 1) for f in ("j_bn", "j_bt", "W_b")]
                by_src = {"step": {"dropped": obs.nonfinite_dropped, "first": obs.nonfinite_first_dropped},
                          "sanitizer": {"dropped": san.dropped, "first": san.first_dropped}}
                rec = drv.build_receipt(spec7, None, {"real_projection_calls": 1}, attempt=1, env=_V2_OLD_ENV,
                                        code=drv.code_sha256_record(), nonfinite_records=recs,
                                        exception=_v23_signal_ex(drv), smoke=False, dropped_by_source=by_src)
            self.assertEqual(rec["nonfinite_dropped"], 1)
            self.assertEqual(rec["nonfinite_dropped_by_source"],
                             {"step": {"dropped": 1, "first": {"phase": "PINCH", "phase_step": 1, "step": 1, "path": "W_b"}},
                              "sanitizer": {"dropped": 1, "first": {"site": "other:helper", "path": "c"}},
                              "receipt_cap": {"dropped": 1, "first": {"site": "step", "path": "W_b", "step": 1}}})
            plain = drv.build_receipt(spec7, None, {"real_projection_calls": 1}, attempt=1, env=_V2_OLD_ENV,
                                      code=drv.code_sha256_record(), nonfinite_records=[], exception=_v23_signal_ex(drv),
                                      smoke=False)
            self.assertEqual(plain["nonfinite_dropped_by_source"],
                             {"step": None, "sanitizer": None, "receipt_cap": {"dropped": 0, "first": None}})
        # added after the targeted mutants (b2_notes section 6, E07 - E09): with two records past each cap the record
        # keeps the first dropped one (where that source's cap began), not the last
        with self.subTest("receipt record: two dropped records per source keep the first"):
            fields4 = ("j_bn", "j_bt", "W_b", "w_blade")
            with mock.patch.object(drv, "NONFINITE_CAP", 2):
                obs = drv.R3Observer(_V23_PHASES, sigma_y=cm.SIGMA_Y)
                for f in fields4:
                    obs._nf(f, "PINCH", 1, 1, nan)
                san = drv.SanitizeRecorder()
                wrapped2 = san.wrap(lambda o: o)

                def helper2(o):
                    return wrapped2(o)

                helper2({"a": nan, "b": nan, "c": nan, "d": nan})
                by_src = {"step": {"dropped": obs.nonfinite_dropped, "first": obs.nonfinite_first_dropped},
                          "sanitizer": {"dropped": san.dropped, "first": san.first_dropped}}
                rec = drv.build_receipt(drv.spec_by_tag()["R7"], None, {"real_projection_calls": 1}, attempt=1,
                                        env=_V2_OLD_ENV, code=drv.code_sha256_record(),
                                        nonfinite_records=[nf_step(f, "PINCH", 1, 1) for f in fields4],
                                        exception=_v23_signal_ex(drv), smoke=False, dropped_by_source=by_src)
            self.assertEqual(rec["nonfinite_dropped"], 2)
            self.assertEqual(rec["nonfinite_dropped_by_source"],
                             {"step": {"dropped": 2, "first": {"phase": "PINCH", "phase_step": 1, "step": 1, "path": "W_b"}},
                              "sanitizer": {"dropped": 2, "first": {"site": "other:helper2", "path": "c"}},
                              "receipt_cap": {"dropped": 2, "first": {"site": "step", "path": "W_b", "step": 1}}})


class TestR3B2RecordBoundaries(unittest.TestCase):
    def test_114_postloop_disk_index_and_first_pinch_step(self) -> None:
        """G, record side (Codex edges.py: the L1407 and L2306 mutants lived through the v2.3 tests): a post-loop input's
        non-finite per-disk value derives the r2 ValueError only at the disk the message names (a neighbouring index does
        not), and a PINCH j_bn chain at the very first PINCH step next to a finite observed I_pinch is a record <->
        receipt contradiction like any other PINCH step."""
        drv = _drv()
        fn = "compute_pinched_subset_and_lambdas"
        for idx, want in ((4, False), (3, True), (2, False)):
            with self.subTest(f"postloop_derived: ke_per_disk non-finite at index {idx}, the message names disk 3"):
                got = drv.postloop_derived(drv.R2_FILE_REL, 347, fn, "invalid per-disk input at disk 3", "POST_LOOP",
                                           [{"fn": fn, "raised": "ValueError",
                                             "nonfinite": [{"field": "ke_per_disk", "index": idx}]}], [])
                self.assertIs(got, want)
        with self.subTest("a PINCH j_bn chain at PINCH step 1 next to a finite observed I_pinch"):
            att = _v2_att(drv, "R7", 1, extra_records=chain_step("j_bn", "PINCH", 1, 1), core_mut=null_blade_sums)
            res = drv.classify_attempt(att["receipt"], att["run_record"], drv.spec_by_tag()["R7"])
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:4])
            self.assertIn(f"{_CONTRA}:PINCH_IMPULSE_BUT_I_PINCH_FINITE", res["tech_reasons_tool"])


class TestR3B2LostCall(unittest.TestCase):
    def test_115_located_on_step_failure_explains_its_own_call(self) -> None:
        """R3RC-P301, added with the fix (b2_notes): a MemoryError caught inside on_step of one call (located: step · phase
        · phase step · which = on_step) may stop that call anywhere - before its phase count, its positive-j count, its
        maximum j, its PINCH sample or its DWELL sample - so it explains at most one missing count of its own phase, a
        maximum j at or below r2's, and a PINCH window load / a DWELL second-half P_dwell that differs from the kernel's
        (TECH-resource, rerun once).  Two missing counts, another phase's count, a K-read failure (which = before / after,
        the call's bookkeeping then never starts) or a DWELL sample before the second-half window stay TECH-tool."""
        drv = _drv()
        bdm = drv._blade_diag_match
        bd = {"PINCH": {"steps": 5, "n_jbn_positive": 4, "max_jbn": 2.0}}
        for label, per, lost, want in (
                ("one call short of everything with one lost call", {"calls": 4, "n_jbn_positive": 3, "max_jbn": 1.5},
                 {"PINCH": 1}, True),
                ("the same without a lost call", {"calls": 4, "n_jbn_positive": 3, "max_jbn": 1.5}, None, False),
                ("two calls short with one lost call", {"calls": 3, "n_jbn_positive": 3, "max_jbn": 1.5}, {"PINCH": 1}, False),
                ("a maximum j above r2's", {"calls": 4, "n_jbn_positive": 4, "max_jbn": 2.5}, {"PINCH": 1}, False),
                ("a count above r2's", {"calls": 6, "n_jbn_positive": 4, "max_jbn": 2.0}, {"PINCH": 1}, False),
                ("bit-equal without a lost call", {"calls": 5, "n_jbn_positive": 4, "max_jbn": 2.0}, None, True)):
            with self.subTest(f"_blade_diag_match: {label}"):
                self.assertIs(bdm({"PINCH": per}, bd, lost), want)
        with self.subTest("_blade_diag_match: a phase the observer never entered, all its steps lost"):
            self.assertIs(bdm({}, {"PINCH": {"steps": 1, "n_jbn_positive": 0, "max_jbn": 0.0}}, {"PINCH": 1}), True)
            self.assertIs(bdm({}, {"PINCH": {"steps": 2, "n_jbn_positive": 0, "max_jbn": 0.0}}, {"PINCH": 1}), False)
        spec7 = drv.spec_by_tag()["R7"]
        w0 = drv.dwell_window_first_step(6678)

        def short(phase, by):
            def mut(o):
                o["calls_by_phase"][phase] -= by
                o["per_phase"][phase]["calls"] -= by
            return mut

        def up(q):
            return lambda o: o["loads_observed"].update({q: math.nextafter(o["loads_observed"][q], 1.0)})

        def both(*muts):
            def mut(o):
                for f in muts:
                    f(o)
            return mut

        for label, mut, want in (
                ("a located on_step MemoryError at PINCH 7 and PINCH one call short", both(
                    _v22_fail_at(7, "PINCH", 7, "on_step"), short("PINCH", 1)), drv.CLASS_TECH_RESOURCE),
                ("the same, PINCH two calls short", both(_v22_fail_at(7, "PINCH", 7, "on_step"), short("PINCH", 2)),
                 drv.CLASS_TECH_TOOL),
                ("the same failure, DWELL one call short", both(_v22_fail_at(7, "PINCH", 7, "on_step"), short("DWELL", 1)),
                 drv.CLASS_TECH_TOOL),
                ("a located K-read failure (after) and PINCH one call short", both(
                    _v22_fail_at(7, "PINCH", 7, "after"), short("PINCH", 1)), drv.CLASS_TECH_TOOL),
                ("a located on_step MemoryError at PINCH 7: the observed P_bar_W one ulp off the kernel's", both(
                    _v22_fail_at(7, "PINCH", 7, "on_step"), up("P_bar_W")), drv.CLASS_TECH_RESOURCE),
                ("a located on_step MemoryError in the DWELL second-half window: the observed P_dwell one ulp off", both(
                    _v22_fail_at(54962 + w0, "DWELL", w0, "on_step"), up("P_dwell")), drv.CLASS_TECH_RESOURCE),
                ("a located on_step MemoryError before the DWELL window: the observed P_dwell one ulp off", both(
                    _v22_fail_at(54962 + w0 - 1, "DWELL", w0 - 1, "on_step"), up("P_dwell")), drv.CLASS_TECH_TOOL),
                ("control: no observer failure, the observed P_bar_W one ulp off", up("P_bar_W"), drv.CLASS_TECH_TOOL)):
            with self.subTest(label):
                att = _v2_att(drv, "R7", 1, obs_mut=mut)
                res = drv.classify_attempt(att["receipt"], att["run_record"], spec7)
                self.assertEqual(res["class"], want, (res["class"], res["tech_reasons"][:6]))


# ---------------------------------------------------------------------------
# Tool v2.5 (2026-12-21): the independent recheck of v2.4 (recheck REPORT RC4-01 · RC4-02 = ledger R3RC4-P101 ·
# R3RC4-P102; with RC4-01 the reopened rest of R3T-P105 · R3V23-P104).  RC4-01: an exception place the arm runner cannot
# write for that arm's phase schedule (a locked-core IN_STEP place off the schedule or of the wrong form, a PRE_STEP /
# POST_LOOP record with place fields, a PRE_STEP record after observer calls without an end of the core, a repo line or
# a timing the writer never gives) is independent record damage (registration L350) = TECH-tool at the attempt stage, so
# it is neither deterministic-FAIL evidence (twice) nor an honest cut that a clean attempt 2 can replace (once).
# RC4-02: the environment-change key check uses the tool's own key rule (env_key_problems) on the old and the new
# software key, and two keys that differ only in whitespace are one software environment (registration L363 · L368).
# Tests first.
# ---------------------------------------------------------------------------

_V25_PLACE = "EXCEPTION_PLACE_NOT_ON_SCHEDULE"
_V25_KEY = "SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE"
_V25_NOT_ELIGIBLE = "ENV_CHANGE_NOT_ELIGIBLE_" + _V25_KEY
_R7_REL0 = 61640    # R7: PINCH 54,962 + DWELL 6,678 = the global step before RELEASE phase step 1
_R7_HF0 = 91964     # R7: + RELEASE 30,324 = the global step before HOLD_FREE phase step 1


def _v25_kx(**kw) -> dict:
    """The locked-core IN_STEP kernel exception record (RELEASE 5 @ 61645, after the increment) with fields replaced."""
    return dict(_v23_kernel_ex(), **kw)


def _v25_place_reasons(res: dict) -> list:
    """The v2.5 exception-place reasons (RC4-01) of one classified attempt."""
    return [r for r in (res.get("tech_reasons_tool") or []) if str(r).startswith(_V25_PLACE)]


def _v25_exc_att(drv, ex: dict, attempt: int, *, calls, recs=(), obs_extra=None) -> dict:
    """R7 attempt = an exception receipt (no core result, minimal observer of `calls` real projection calls) + run record."""
    rec, rr = _v23_exc_receipt(drv, "R7", list(recs), calls=calls, ex=ex, obs_extra=obs_extra, attempt=attempt)
    return {"attempt": attempt, "receipt": rec, "run_record": rr}


def _v25_rr_att(drv, ex: dict, attempt: int, cause: str) -> dict:
    """R7 attempt = a run record only (no receipt) with this cause and exception record."""
    return {"attempt": attempt, "receipt": None,
            "run_record": run_record(drv, "R7", attempt=attempt, env=_V2_OLD_ENV, cause=cause, exception=ex)}


def _v25_r7(drv, atts: list) -> dict:
    """Eight clean arms (attempt 1) + R7 = the given attempts: attempt classes, R7 resolution, verdict, verification."""
    vals = s202_values()
    suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS if t != "R7"}
    suite["R7"] = list(atts)
    spec = drv.spec_by_tag()["R7"]
    out = _v21_suite(drv, suite)
    out["att"] = [drv.classify_attempt(a["receipt"], a["run_record"], spec) for a in atts]
    out["r7"] = out["per_arm"]["R7"]
    return out


class TestR3V25PlaceAndKey(unittest.TestCase):
    def _rejected(self, drv, label: str, make, code: str | None = None) -> None:
        """make(attempt) -> attempt dict.  Once + clean attempt 2 and twice: attempt 1 TECH-tool with a place reason,
        never a deterministic FAIL, never a PASS (TECH_TOOL_RERUN_IN_SAME_PIN -> 3B0_R3_TECH_HOLD)."""
        with self.subTest(f"once + clean attempt 2: {label}"):
            r = _v25_r7(drv, [make(1), _v2_att(drv, "R7", 2)])
            a1 = r["att"][0]
            self.assertEqual(a1["class"], drv.CLASS_TECH_TOOL, a1["tech_reasons"][:6])
            pl = _v25_place_reasons(a1)
            self.assertTrue(pl, a1["tech_reasons_tool"][:6])
            if code is not None:
                self.assertIn(f"{_V25_PLACE}:{code}", pl)
            self.assertEqual(r["att"][1]["class"], drv.CLASS_OK)
            self.assertEqual(r["r7"]["class"], drv.CLASS_TECH_TOOL, r["r7"].get("tech_reasons"))
            self.assertIn("TECH_TOOL_RERUN_IN_SAME_PIN", r["r7"]["tech_reasons"])
            self.assertIs(r["r7"].get("deterministic_fail"), False)
            self.assertEqual(r["verdict"], drv.VERDICT_TECH)
            self.assertTrue(r["verified"])
        with self.subTest(f"twice: {label}"):
            r = _v25_r7(drv, [make(1), make(2)])
            self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_TOOL] * 2, r["att"][0]["tech_reasons"][:6])
            self.assertEqual(r["r7"]["class"], drv.CLASS_TECH_TOOL)
            self.assertIs(r["r7"].get("deterministic_fail"), False)
            self.assertEqual(r["verdict"], drv.VERDICT_TECH)
            self.assertTrue(r["verified"])

    def test_116_locked_core_exception_place_on_the_phase_schedule(self) -> None:
        """R3RC4-P101 (RC4-01 TECH-arm places; the rest of R3T-P105 · R3V23-P104): a locked-core IN_STEP exception names a
        place the arm runner writes - attribute_exception reads the core frame's own pname · ph_step · steps_done
        (3B L1209 loop · L1226 ph_step · L1006 / L1268 steps_done).  The honest places (3B reading, 2026-12-21): before
        step n's `steps_done += 1` (L1268) = locate(steps_done + 1); after it = locate(steps_done); a phase-preparation
        line (L1210-L1225, before the inner loop) = (that phase, the earlier phase's last phase step) at that earlier
        phase's end - e.g. (RELEASE, 6678) @ 61640 and (HOLD_FREE, 30324) @ 91964 (a phase step above its phase's length
        that is honest); the first preparation = (PINCH, None) @ 0.  Any other place, a phase step that is not a native
        int >= 1, steps done that is not a counter, or a repo line that is not a native int >= 1 is not a record the arm
        writes = independent record damage (registration L350) = TECH-tool: twice is no deterministic FAIL, once is no
        TECH-arm a clean attempt 2 replaces (both v2.4: 3B0_R3_HOLD · 3B0_R3_PASS).  The honest places stay TECH-arm
        (twice = deterministic FAIL, once + clean = PASS)."""
        drv = _drv()
        n = _R7_R5
        bad = (
            ("phase 'NOPE' (recheck (가))", _v25_kx(**{"phase": "NOPE"}), n),
            ("another phase: PINCH at steps done 61645 (recheck (가))", _v25_kx(**{"phase": "PINCH"}), n),
            ("(RELEASE, 5) at steps done 61640 (recheck (가))", _v25_kx(**{"steps_done": n - 5}), n - 5),
            ("(RELEASE, 5) at steps done 61650 (recheck (가))", _v25_kx(**{"steps_done": n + 5}), n),
            ("phase step RELEASE length + 1 = 30325 (recheck (가))", _v25_kx(**{"phase_step": 30325}), n),
            ("phase step -1", _v25_kx(**{"phase_step": -1}), n),
            ("phase step 0", _v25_kx(**{"phase_step": 0}), n),
            ("phase step True", _v25_kx(**{"phase_step": True}), n),
            ("steps done -1", _v25_kx(**{"steps_done": -1}), n),
            ("steps done True", _v25_kx(**{"steps_done": True}), n),
            ("steps done 10**13", _v25_kx(**{"steps_done": 10 ** 13}), n),
            ("first repo line 0", _v25_kx(**{"first_repo_line": 0}), n),
            ("first repo line -5", _v25_kx(**{"first_repo_line": -5}), n),
            ("first preparation (PINCH, None) at steps done 5", _v25_kx(**{"phase": "PINCH", "phase_step": None,
                                                                                     "steps_done": 5}), 5),
            ("loop head (None, None) at 0 (a kernel exception cannot stop there)",
             _v25_kx(**{"phase": None, "phase_step": None, "steps_done": 0}), 0),
            ("loop head after an early stop (HOLD_FREE, 5) at 61644 (a kernel exception cannot stop there)",
             _v25_kx(**{"phase": "HOLD_FREE", "phase_step": 5, "steps_done": n - 1}), n - 1),
        )
        for label, ex, calls in bad:
            self._rejected(drv, label, lambda att, ex=ex, calls=calls: _v25_exc_att(drv, ex, att, calls=calls))
        with self.subTest("the same damaged place in run records without receipts (twice = no deterministic FAIL)"):
            ex = _v25_kx(**{"steps_done": n + 5})
            self._rejected(drv, "run records only", lambda att: _v25_rr_att(drv, ex, att, "EXCEPTION"), "IN_STEP_PLACE")
        honest = (
            ("after the increment: locate(steps done) = (RELEASE, 5) @ 61645", _v23_kernel_ex(), n),
            ("before the increment: locate(steps done + 1) = (RELEASE, 6) @ 61645",
             _v25_kx(**{"phase_step": 6}), n),
            ("before the increment: (RELEASE, 5) @ 61644", _v25_kx(**{"steps_done": n - 1}), n - 1),
            ("RELEASE preparation: (RELEASE, 6678) @ 61640",
             _v25_kx(**{"phase_step": 6678, "steps_done": _R7_REL0}), _R7_REL0),
            ("HOLD_FREE preparation: (HOLD_FREE, 30324) @ 91964 (phase step > HOLD_FREE length 13,355)",
             _v25_kx(**{"phase": "HOLD_FREE", "phase_step": 30324, "steps_done": _R7_HF0}), _R7_HF0),
            ("first step: (PINCH, 1) @ 0", _v25_kx(**{"phase": "PINCH", "phase_step": 1, "steps_done": 0}), 0),
        )
        for label, ex, calls in honest:
            with self.subTest(f"control twice = deterministic FAIL: {label}"):
                r = _v25_r7(drv, [_v25_exc_att(drv, ex, 1, calls=calls), _v25_exc_att(drv, ex, 2, calls=calls)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_ARM] * 2, r["att"][0]["tech_reasons"][:6])
                self.assertEqual(_v25_place_reasons(r["att"][0]), [])
                self.assertEqual((r["r7"]["class"], r["r7"].get("deterministic_fail")), (drv.CLASS_FAIL, True))
                self.assertEqual(r["verdict"], drv.VERDICT_HOLD)
            with self.subTest(f"control once + clean attempt 2 = PASS: {label}"):
                r = _v25_r7(drv, [_v25_exc_att(drv, ex, 1, calls=calls), _v2_att(drv, "R7", 2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_ARM, drv.CLASS_OK])
                self.assertEqual(r["verdict"], drv.VERDICT_PASS)
        with self.subTest("control: first preparation (PINCH, None) @ 0 - TECH-arm; twice = incomplete repeat evidence"):
            ex = _v25_kx(**{"phase": "PINCH", "phase_step": None, "steps_done": 0})
            r = _v25_r7(drv, [_v25_exc_att(drv, ex, 1, calls=0), _v25_exc_att(drv, ex, 2, calls=0)])
            self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_ARM] * 2, r["att"][0]["tech_reasons"][:6])
            self.assertEqual(_v25_place_reasons(r["att"][0]), [])
            self.assertIn("REPEAT_EVIDENCE_INCOMPLETE", r["r7"]["tech_reasons"])
            self.assertIs(r["r7"].get("deterministic_fail"), False)
        with self.subTest("control: honest run records without receipts twice = deterministic FAIL"):
            ex = _v23_kernel_ex()
            r = _v25_r7(drv, [_v25_rr_att(drv, ex, 1, "EXCEPTION"), _v25_rr_att(drv, ex, 2, "EXCEPTION")])
            self.assertEqual((r["r7"]["class"], r["r7"].get("deterministic_fail")), (drv.CLASS_FAIL, True))
        with self.subTest("the place helper reads the schedule (R7 table, honest set at three boundaries)"):
            ph = drv.spec_by_tag()["R7"]["phases"]
            self.assertEqual([(str(p[0]), int(p[1])) for p in ph],
                             [("PINCH", 54962), ("DWELL", 6678), ("RELEASE", 30324), ("HOLD_FREE", 13355)])

    def test_117_signal_and_writer_forms_without_records(self) -> None:
        """R3RC4-P101 (RC4-01 signal / writer forms; recheck (나) PRE_STEP rows): attribute_exception writes phase · phase
        step · steps done only for IN_STEP (PRE_STEP / POST_LOOP: all three null), a timing among the three (the worker's
        bare MemoryError record alone has none), a repo line that is a native int >= 1 or null.  PRE_STEP = the core
        frame not on the traceback before the core returned, or the core's lines before its phase loop (3B L1209): the
        observer (wrapped projection, called only at 3B L1364 after L1268) has no call yet - except when the core had
        already ended: it returned before its tracker mark (a core return record) or raised and the signal came while
        that exception was handled (python_cause_type).  IN_STEP signal places: the TECH-arm places of test_116 and two
        loop-head places only an asynchronous exception can hold - (None, None) @ 0 before the first unpack and, after an
        early stop (TIME_LIMIT 3B L1227-L1231 · DOMAIN_EXIT L1252-L1266 / L1567-L1579), the next phase's name with the
        stopped phase step (3B L1209-L1211).  Anything else = TECH-tool (v2.4: TECH-resource, RERUN_ONCE, then PASS).
        Honest cuts stay TECH-resource (RERUN_ONCE; once + clean attempt 2 = PASS).  v2.6 (R3RC5-P101): an observer
        without its call counters is no report (report() writes the three on every receipt) - a refused row now."""
        drv = _drv()
        n = _R7_R5
        sig = _v23_signal_ex(drv)
        bad = (
            ("PRE_STEP signal + place (RELEASE, 5) @ 61645 (recheck (나))",
             lambda att: _v25_exc_att(drv, dict(sig, **{"phase": "RELEASE", "phase_step": 5, "steps_done": n}), att, calls=None),
             "PLACE_OUTSIDE_STEP"),
            ("PRE_STEP signal + phase step -1",
             lambda att: _v25_exc_att(drv, dict(sig, **{"phase_step": -1}), att, calls=None), "PLACE_OUTSIDE_STEP"),
            ("PRE_STEP signal + observer calls 61645, no record (recheck (나))",
             lambda att: _v25_exc_att(drv, sig, att, calls=n), "PRE_STEP_OBSERVER_CALLS"),
            ("PRE_STEP signal, 0 calls but 2 KE reads",
             lambda att: _v25_exc_att(drv, sig, att, calls=0, obs_extra={"extra_observation_calls": 2}),
             "PRE_STEP_OBSERVER_CALLS"),
            ("PRE_STEP signal, 0 calls and 0 KE reads but 3 PINCH calls per phase",
             lambda att: _v25_exc_att(drv, sig, att, calls=0, obs_extra={"calls_by_phase": {"PINCH": 3}}),
             "PRE_STEP_OBSERVER_CALLS"),
            ("PRE_STEP signal, calls not reported (v2.6, R3RC5-P101: report() writes the three counters on every receipt)",
             lambda att: _v25_exc_att(drv, sig, att, calls=None), "PRE_STEP_OBSERVER_CALLS"),
            ("POST_LOOP signal + place (RELEASE, 5) @ 61645",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "POST_LOOP", "phase": "RELEASE", "phase_step": 5,
                                                  "steps_done": n}), att, calls=_R7_PLANNED), "PLACE_OUTSIDE_STEP"),
            ("IN_STEP signal (RELEASE, 5) @ 61650",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "RELEASE", "phase_step": 5,
                                                  "steps_done": n + 5}), att, calls=n), "IN_STEP_PLACE"),
            ("IN_STEP signal phase step True",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "RELEASE", "phase_step": True,
                                                  "steps_done": n}), att, calls=n), "IN_STEP_FORM"),
            ("signal timing 'WHENEVER'",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "WHENEVER"}), att, calls=None), "TIMING"),
            ("SIGNAL run record (no receipt) with a PRE_STEP place",
             lambda att: _v25_rr_att(drv, dict(sig, **{"phase": "RELEASE", "phase_step": 5, "steps_done": n}), att, "SIGNAL"),
             "PLACE_OUTSIDE_STEP"),
            ("MEMORY run record (no receipt): IN_STEP without steps done",
             lambda att: _v25_rr_att(drv, {"type": "MemoryError", "first_repo_module": None, "timing": "IN_STEP"}, att,
                                     "MEMORY"), "IN_STEP_FORM"),
        )
        for label, make, code in bad:
            self._rejected(drv, label, make, code)
        honest = (
            ("PRE_STEP signal, 0 calls", lambda att: _v25_exc_att(drv, sig, att, calls=0)),
            ("PRE_STEP signal after the core raised (python_cause_type), calls 61645",
             lambda att: _v25_exc_att(drv, dict(sig, **{"python_cause_type": "ArithmeticError"}), att, calls=n)),
            ("PRE_STEP signal after the core returned (core return record), all calls",
             lambda att: _v25_exc_att(drv, sig, att, calls=_R7_PLANNED,
                                      recs=[nf("per_disk_separation[0].separation_ke")])),
            ("IN_STEP signal before the increment (RELEASE, 6) @ 61645, calls 61645",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "RELEASE", "phase_step": 6,
                                                  "steps_done": n}), att, calls=n)),
            ("IN_STEP signal inside step 61645's call (RELEASE, 5) @ 61645, calls 61644",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "RELEASE", "phase_step": 5,
                                                  "steps_done": n}), att, calls=n - 1)),
            ("IN_STEP signal in the RELEASE preparation (RELEASE, 6678) @ 61640",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "RELEASE", "phase_step": 6678,
                                                  "steps_done": _R7_REL0}), att, calls=_R7_REL0)),
            ("IN_STEP signal in the first preparation (PINCH, None) @ 0",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "PINCH", "phase_step": None,
                                                  "steps_done": 0}), att, calls=0)),
            ("IN_STEP signal at the loop head before the first unpack (None, None) @ 0",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": None, "phase_step": None,
                                                  "steps_done": 0}), att, calls=0)),
            ("IN_STEP signal at the next loop head after an early stop (HOLD_FREE, 5) @ 61644",
             lambda att: _v25_exc_att(drv, dict(sig, **{"timing": "IN_STEP", "phase": "HOLD_FREE", "phase_step": 5,
                                                  "steps_done": n - 1}), att, calls=n - 1)),
            ("SIGNAL run record (no receipt), the worker's PRE_STEP record",
             lambda att: _v25_rr_att(drv, sig, att, "SIGNAL")),
            ("MEMORY run record (no receipt), the worker's bare record",
             lambda att: _v25_rr_att(drv, {"type": "MemoryError", "first_repo_module": None, "timing": None}, att,
                                     "MEMORY")),
        )
        for label, make in honest:
            with self.subTest(f"control once = TECH-resource RERUN_ONCE: {label}"):
                r = _v25_r7(drv, [make(1)])
                self.assertEqual(r["att"][0]["class"], drv.CLASS_TECH_RESOURCE, r["att"][0]["tech_reasons"][:6])
                self.assertEqual(_v25_place_reasons(r["att"][0]), [])
                self.assertEqual(r["r7"].get("next_action"), "RERUN_ONCE")
            with self.subTest(f"control once + clean attempt 2 = PASS: {label}"):
                r = _v25_r7(drv, [make(1), _v2_att(drv, "R7", 2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_RESOURCE, drv.CLASS_OK])
                self.assertEqual(r["verdict"], drv.VERDICT_PASS)

    def test_118_env_change_key_uses_the_tool_key_rule(self) -> None:
        """R3RC4-P102 (RC4-02): the nine-arm environment change needs a changed Python / NumPy / BLAS (registration L363
        '기록된 열쇠로 돌릴 수 없음'), read on the recorded key (L368).  Both the old and the new software key must pass the
        tool's own key rule (env_key_problems - the --check stop line: not empty, not blank, not '미기록', of its type)
        on the four software fields, and keys that differ only in whitespace are one software environment.  Otherwise
        the permission before the work refuses (SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE) and the evaluation after it
        makes every second-run arm TECH-tool (ENV_CHANGE_NOT_ELIGIBLE_...) -> 3B0_R3_TECH_HOLD.  v2.4: a whitespace-padded,
        blank or '미기록' new key was 'different and complete' -> PASS (the first run's FAIL dropped).  Both checks run
        through env_change_eligibility (the one function, v2.4 Q1)."""
        drv = _drv()
        vals = s202_values()
        old = _V2_OLD_ENV
        seen: list = []
        real = drv.env_change_eligibility

        def spy(*a, **k):
            seen.append(k.get("recorded"))
            return real(*a, **k)

        def run(env1: dict, env2: dict) -> dict:
            s = {u: [_v2_att(drv, u, 1, vals=vals, env=env1),
                     _v2_att(drv, u, 2, vals=vals, env=env2, reason="synthetic_change")] for u in TAGS}
            s["R1"][0] = _v2_nan_load(drv, "R1", 1, env=env1)
            s["R3"][0] = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}}, env=env1)
            with tempfile.TemporaryDirectory() as td:
                p = Path(td)
                _v2_write(drv, p, {k: v[:1] for k, v in s.items()})
                one = drv.load_out(p)
                pre = drv.env_change_allowed_now(one, current_key=drv.env_key(env2))
                _v2_write(drv, p, {k: v[1:] for k, v in s.items()})
                two = drv.load_out(p)
                summ = drv.make_summary(p, wall_s=0)
                per = drv.resolve_suite(two)["per_arm"]
                return {"pre": pre, "verdict": summ["verdict"], "per": {t: per[drv.spec_by_tag()[t]["arm_id"]] for t in TAGS},
                        "verified": drv.verify_summary(summ, two)["pass"]}

        blas = old["blas_lapack"]["blas"]
        refused = (
            ("new key = old key with python + trailing space (recheck)", old, dict(old, python_version="3.10.0 ")),
            ("new key = old key with python leading space (recheck)", old, dict(old, python_version=" 3.10.0")),
            ("new key python blank '   ' (recheck)", old, dict(old, python_version="   ")),
            ("new key python '미기록' (recheck)", old, dict(old, python_version="미기록")),
            ("new key = old key with numpy + trailing space (recheck)", old, dict(old, numpy_version="1.26.0 ")),
            ("new key = old key with a space inside the python version", old, dict(old, python_version="3.10. 0")),
            ("new key = old key with BLAS name + trailing space", old,
             dict(old, blas_lapack={"blas": dict(blas, name="synthetic ")})),
            ("new key = old key with a BLAS version part + trailing space", old,
             dict(old, blas_lapack={"blas": dict(blas, version_parts=["1 "])})),
            ("old key with python + trailing space, new = the stripped old key", dict(old, python_version="3.10.0 "), old),
            ("old key python '미기록', new key a genuine other python (v2.5 해석: the old key must be complete too)",
             dict(old, python_version="미기록"), _V2_NEW_ENV),
            ("same key (control - v2.4 refused it too)", old, old),
        )
        for label, env1, env2 in refused:
            with self.subTest(f"not eligible: {label}"):
                with mock.patch.object(drv, "env_change_eligibility", spy):
                    seen.clear()
                    r = run(env1, env2)
                self.assertIs(r["pre"]["allowed"], False, r["pre"])
                self.assertIn(_V25_KEY, r["pre"]["errors"])
                self.assertEqual(r["verdict"], drv.VERDICT_TECH)
                for t in TAGS:
                    self.assertEqual(r["per"][t]["class"], drv.CLASS_TECH_TOOL, (t, r["per"][t].get("tech_reasons")))
                    self.assertEqual(r["per"][t]["tech_reasons"][0], _V25_NOT_ELIGIBLE, t)
                self.assertTrue(r["verified"])
                # v2.4 Q1: the permission before the work (recorded=False) and the evaluation after it (recorded=True)
                # both went through the one function
                self.assertIn(False, seen)
                self.assertIn(True, seen)
        allowed = (
            ("a genuine new environment (python 3.11.0)", old, _V2_NEW_ENV),
            ("old key with python + trailing space, new key a genuine other python", dict(old, python_version="3.10.0 "),
             _V2_NEW_ENV),
        )
        for label, env1, env2 in allowed:
            with self.subTest(f"eligible (control): {label}"):
                r = run(env1, env2)
                self.assertIs(r["pre"]["allowed"], True, r["pre"])
                self.assertEqual(r["verdict"], drv.VERDICT_PASS)
                self.assertTrue(r["verified"])
        with self.subTest("the key rule is the tool's own (env_key_problems) on the four software fields"):
            for v in ("", "   ", "미기록", None, 3.1, True):
                self.assertFalse(drv.software_key_complete(drv.software_key(drv.env_key(dict(old, python_version=v)))), v)
            self.assertTrue(drv.software_key_complete(drv.software_key(drv.env_key(old))))
            self.assertTrue(drv.software_key_complete(drv.software_key(drv.env_key(dict(old, blas_core="미기록")))))

    def test_119_runner_guards_refuse_a_whitespace_only_key_change(self) -> None:
        """R3RC4-P102 (RC4-02, the recheck's [미확인] run path): the runner's two entries ask the same function before any
        work - the --run guard (run_attempt_problems -> env_change_allowed_now -> env_change_eligibility, the current
        machine's key) and rerun-env (r3_run.sh -> --env-change-check, the same call).  First runs whose recorded key is
        this machine's key with a trailing space on the Python version (a hand-edited receipt: env_record never writes
        it) are the same software environment, so both refuse with SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE (v2.4: --run
        went on to the nine workers, rerun-env submitted)."""
        drv = _drv()
        vals = s202_values()

        def first_runs(out: Path, env: dict) -> None:
            pad = dict(env, python_version=str(env["python_version"]) + " ")
            suite = {t: [_v2_att(drv, t, 1, vals=vals, env=pad)] for t in TAGS}
            suite["R1"] = [_v2_nan_load(drv, "R1", 1, env=pad)]    # one TECH-arm -> the old run is TECH
            _v2_write(drv, out, suite)

        with self.subTest("--run --env-change-reason: refused before any worker starts"):
            with tempfile.TemporaryDirectory() as td:
                o = Path(td) / "out"
                first_runs(o, drv.env_record())
                started: list = []

                def stub(task):
                    started.append(task[0]["arm_id"])
                    return task[0]["arm_id"], "STUB_NOT_RUN"

                err = io.StringIO()
                with mock.patch.object(drv, "_run_one_worker", stub), \
                        mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()), \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                    rc = drv.main(["--run", "--out", str(o), "--workers", "1", "--limit-s", "1", "--attempt", "2",
                                   "--arms", "all", "--env-change-reason", "synthetic_change"])
                self.assertEqual((rc, started), (2, []), err.getvalue()[-600:])
                self.assertIn(_V25_KEY, err.getvalue())
                self.assertEqual(sorted(p.name for p in o.glob("*/attempt_2")), [])
        with self.subTest("runner rerun-env (fake Slurm): refused, nothing submitted"):
            py = _key_py()
            code = ("import json, sys; sys.path.insert(0, sys.argv[1]); import coating_mpm_stage3b0_r3 as d; "
                    "print(json.dumps(d.env_record()))")
            child = subprocess.run([py, "-I", "-B", "-c", code, str(SCRIPTS)], capture_output=True, text=True, timeout=600)
            self.assertEqual(child.returncode, 0, child.stderr[-600:])
            env_child = json.loads(child.stdout.strip().splitlines()[-1])
            go = ("--confirm-first-author-go", "--confirm-dft-notified", "--confirm-env-change")
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                fake = _FakeSlurm(tdp)
                run_dir = tdp / "r3run"
                run_dir.mkdir()
                env = _renv(tdp, fake, run_dir)
                p0 = _rsh(env, "check")
                self.assertEqual(p0.returncode, 0, p0.stdout[-600:])
                first_runs(run_dir / "out", env_child)
                (run_dir / "jobid.txt").write_text("999000\n", encoding="utf-8")
                p = _rsh(env, "rerun-env", *go, "--reason", "synthetic_change")
                self.assertEqual(p.returncode, 2, p.stdout[-800:])
                self.assertEqual(fake.calls(), 0)
                self.assertIn(_V25_KEY, p.stdout)
                self.assertFalse((run_dir / "rerun_env.jobid").exists())


# ---------------------------------------------------------------------------
# Tool v2.6 (2026-12-21): the independent recheck of v2.5 (recheck REPORT RC5-01 · RC5-02 · RC5-03 = ledger R3RC5-P101 ·
# R3RC5-P102 · R3RC5-P103, and the P3 note of its first observation).  One record-form check: a record field that a
# guard or the verdict code reads takes only the forms, ranges and characters its writer gives (the writer code is
# canonical); any other form is independent record damage (registration L350) = TECH-tool, with a reason that names the
# field.  RC5-01: the observer counters (real projection calls · KE reads · calls per phase) = native ints 0 ...
# COUNTER_CAP in a dict - one check for classify stage 4, the IN_STEP binding calls <= steps done and the PRE_STEP
# observer-call guard.  RC5-02: the first repo frame filled together or None together; python_cause_type None or a
# type name.  RC5-03: the software key of the environment change in characters env_record writes; a BLAS name changed
# only in case is the same environment.  P3: first repo function None / 'other' and the locked_core form.  Tests first.
# ---------------------------------------------------------------------------

_V26_OBS = "OBSERVER_COUNTERS_INVALID"
_V26_FORM = "SOFTWARE_KEY_FORM"
_V26_FORM_NOT_ELIGIBLE = "ENV_CHANGE_NOT_ELIGIBLE_" + _V26_FORM
_V26_Z = {"extra_observation_calls": 0, "calls_by_phase": {}}
_V26_IDENT_CODE = _V26_OBS + ":real_projection_calls"
_V26_IDENT = "NONFINITE_RECORD_IDENTITY:" + _V26_IDENT_CODE
_V26_PRE = _V25_PLACE + ":PRE_STEP_OBSERVER_CALLS"
_V26_ZWSP = "\u200b"
_V26_OBS_FIELDS = ("real_projection_calls", "extra_observation_calls", "calls_by_phase")
# two software key forms of the writer (numpy meson build-dependency names): Python 3.10 / NumPy 1.26 / OpenBLAS-64
# 0.3.23.dev and this kind of container's Python 3.13 / NumPy 2.5 / scipy-openblas
_V26_KEY_A = {"python_version": "3.10.20", "numpy_version": "1.26.4", "name": "openblas64", "parts": ["0", "3", "23", "dev"]}
_V26_KEY_B = {"python_version": "3.13.18", "numpy_version": "2.5.3", "name": "scipy-openblas", "parts": ["0", "3", "34", "106", "0"]}


def _v26_obs(*fields) -> list:
    """The stage-4 reasons that name these observer fields."""
    return [f"{_V26_OBS}:{f}" for f in fields]


def _v26_place(*codes) -> list:
    return [f"{_V25_PLACE}:{c}" for c in codes]


def _v26_exc_att(drv, ex: dict, attempt: int, *, calls, obs_extra=None, drop=()) -> dict:
    """_v25_exc_att, then the observer keys in `drop` removed (an observer report without that counter)."""
    a = _v25_exc_att(drv, ex, attempt, calls=calls, obs_extra=obs_extra)
    for k in drop:
        a["receipt"]["observer"].pop(k, None)
    return a


def _v26_env(env: dict, *, name=None, parts=None, **kw) -> dict:
    """A copy of a synthetic environment record with software fields replaced (BLAS name / version parts too)."""
    e = json.loads(json.dumps(env))
    e.update(kw)
    b = e["blas_lapack"]["blas"]
    if name is not None:
        b["name"] = name
    if parts is not None:
        b["version_parts"] = parts
    return e


def _v26_key_env(k: dict) -> dict:
    return _v26_env(_V2_OLD_ENV, name=k["name"], parts=list(k["parts"]), python_version=k["python_version"],
                    numpy_version=k["numpy_version"])


def _v26_first_runs(drv, vals: dict, env1: dict) -> dict:
    """The first runs of the environment-change tests (test_118): R1 TECH-arm (NaN load), R3 FAIL (P_dwell 0), seven OK."""
    s = {u: [_v2_att(drv, u, 1, vals=vals, env=env1)] for u in TAGS}
    s["R1"][0] = _v2_nan_load(drv, "R1", 1, env=env1)
    s["R3"][0] = _v2_att(drv, "R3", 1, vals={**vals, "R3": {**vals["R3"], "P_dwell": 0.0}}, env=env1)
    return s


def _v26_env_case(drv, vals: dict, env1: dict, env2: dict, seen: list | None = None) -> dict:
    """test_118's case: the permission before the work (env_change_allowed_now, new key = env2) and, after nine clean
    second runs in env2 with a reason, the verdict, per-arm classes and verification.  `seen` collects the `recorded`
    argument of every env_change_eligibility call (the one function, v2.4 Q1)."""
    real = drv.env_change_eligibility

    def spy(*a, **k):
        if seen is not None:
            seen.append(k.get("recorded"))
        return real(*a, **k)

    s = _v26_first_runs(drv, vals, env1)
    for u in TAGS:
        s[u].append(_v2_att(drv, u, 2, vals=vals, env=env2, reason="synthetic_change"))
    with tempfile.TemporaryDirectory() as td, mock.patch.object(drv, "env_change_eligibility", spy):
        p = Path(td)
        _v2_write(drv, p, {k: v[:1] for k, v in s.items()})
        one = drv.load_out(p)
        pre = drv.env_change_allowed_now(one, current_key=drv.env_key(env2))
        _v2_write(drv, p, {k: v[1:] for k, v in s.items()})
        two = drv.load_out(p)
        summ = drv.make_summary(p, wall_s=0)
        per = drv.resolve_suite(two)["per_arm"]
        return {"pre": pre, "verdict": summ["verdict"], "per": {t: per[drv.spec_by_tag()[t]["arm_id"]] for t in TAGS},
                "verified": drv.verify_summary(summ, two)["pass"]}


def _v26_pre(drv, vals: dict, env1: dict, env2s: list) -> list:
    """Only the permission before the work, for several new keys against one set of first runs in env1."""
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        _v2_write(drv, p, _v26_first_runs(drv, vals, env1))
        one = drv.load_out(p)
        return [drv.env_change_allowed_now(one, current_key=drv.env_key(e2)) for e2 in env2s]


def _v26_qualname_at(tree, line: int) -> str | None:
    """The innermost def / class holding `line`, dotted with its enclosing defs / classes (R3Observer.wrap.f)."""
    best: list = []

    def walk(node, stack):
        nonlocal best
        for ch in ast.iter_child_nodes(node):
            if isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                st = stack + [ch.name]
                if ch.lineno <= line <= ch.end_lineno and len(st) > len(best):
                    best = st
                walk(ch, st)
            else:
                walk(ch, stack)

    walk(tree, [])
    return ".".join(best) if best else None


class TestR3V26RecordForm(unittest.TestCase):
    def _tool_rejected(self, drv, label: str, make, codes=(), *, twice: bool = True) -> None:
        """make(attempt) -> attempt dict.  Once + clean attempt 2 (and twice): attempt 1 TECH-tool carrying every code in
        `codes` among its tool reasons; never a deterministic FAIL, never a PASS (TECH_TOOL_RERUN_IN_SAME_PIN ->
        3B0_R3_TECH_HOLD); --verify-out names the damaged attempt (rc 2)."""
        with self.subTest(f"once + clean attempt 2: {label}"):
            r = _v25_r7(drv, [make(1), _v2_att(drv, "R7", 2)])
            a1 = r["att"][0]
            self.assertEqual(a1["class"], drv.CLASS_TECH_TOOL, a1["tech_reasons"][:8])
            for c in codes:
                self.assertIn(c, a1["tech_reasons_tool"], a1["tech_reasons_tool"][:8])
            self.assertEqual(r["att"][1]["class"], drv.CLASS_OK)
            self.assertEqual(r["r7"]["class"], drv.CLASS_TECH_TOOL, r["r7"].get("tech_reasons"))
            self.assertIn("TECH_TOOL_RERUN_IN_SAME_PIN", r["r7"]["tech_reasons"])
            self.assertIs(r["r7"].get("deterministic_fail"), False)
            self.assertEqual(r["verdict"], drv.VERDICT_TECH)
            self.assertTrue(r["verified"])
            self.assertEqual(r["verify_rc"], 2)
        if twice:
            with self.subTest(f"twice: {label}"):
                r = _v25_r7(drv, [make(1), make(2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_TOOL] * 2, r["att"][0]["tech_reasons"][:8])
                for c in codes:
                    self.assertIn(c, r["att"][1]["tech_reasons_tool"])
                self.assertEqual(r["r7"]["class"], drv.CLASS_TECH_TOOL)
                self.assertIs(r["r7"].get("deterministic_fail"), False)
                self.assertEqual(r["verdict"], drv.VERDICT_TECH)
                self.assertTrue(r["verified"])

    def test_120_observer_counters_of_the_writer_form(self) -> None:
        """R3RC5-P101 (RC5-01; recheck counter_attacks Q02-Q07, place_attacks O05 · O07): R3Observer writes its three call
        counters on every receipt that has a report - real_projection_calls and extra_observation_calls from 0 (L1002 ·
        L1003) by += 1 (L1074 · L1055), calls_by_phase as a dict of phase name -> such a count (L1097 · L1126 · L1259);
        report() writes all three (L1261-L1263) and run_r3_arm always asks it (rep = obs.report(core)); without a report
        the receipt has no observer (OBSERVER_MISSING).  A counter that is absent, negative, above COUNTER_CAP or not a
        native int, or a table that is not a dict, is not a record the arm writes = TECH-tool with the field named
        (OBSERVER_COUNTERS_INVALID:<field>), wherever it is read: classify stage 4, the IN_STEP binding calls <= steps
        done (v2.5 skipped the binding for such a counter) and the PRE_STEP observer-call guard (v2.5 read -1, 10**12+1
        and a list as 0).  v2.5: PRE_STEP rows TECH-resource -> RERUN_ONCE -> PASS; IN_STEP rows TECH-arm -> twice a
        deterministic FAIL.  The honest counters stay as they were."""
        drv = _drv()
        n = _R7_R5
        sig = _v23_signal_ex(drv)
        kern = _v23_kernel_ex()
        pre_rows = (
            ("Q02 PRE_STEP calls -1", -1, _V26_Z, (), ("real_projection_calls",)),
            ("Q03 PRE_STEP calls 10**12+1", 10 ** 12 + 1, _V26_Z, (), ("real_projection_calls",)),
            ("Q04 PRE_STEP calls 0, extra -2", 0, {"extra_observation_calls": -2}, (), ("extra_observation_calls",)),
            ("Q05 PRE_STEP calls 0, calls_by_phase PINCH -1", 0, {"calls_by_phase": {"PINCH": -1}}, (), ("calls_by_phase",)),
            ("Q06 PRE_STEP calls -1, extra -2, PINCH -1", -1, {"extra_observation_calls": -2, "calls_by_phase": {"PINCH": -1}},
             (), _V26_OBS_FIELDS),
            ("O07 PRE_STEP calls 0, calls_by_phase a list", 0, {"calls_by_phase": [["PINCH", 5]]}, (), ("calls_by_phase",)),
            ("PRE_STEP calls 0, calls_by_phase PINCH 10**12+1", 0, {"calls_by_phase": {"PINCH": 10 ** 12 + 1}}, (),
             ("calls_by_phase",)),
            ("PRE_STEP calls 0, calls_by_phase PINCH True", 0, {"calls_by_phase": {"PINCH": True}}, (), ("calls_by_phase",)),
            ("PRE_STEP calls 0.0", 0.0, _V26_Z, (), ("real_projection_calls",)),
            ("PRE_STEP calls False", False, _V26_Z, (), ("real_projection_calls",)),
            ("PRE_STEP calls not reported (no counter at all)", None, None, (), _V26_OBS_FIELDS),
            ("PRE_STEP real_projection_calls absent", None, _V26_Z, (), ("real_projection_calls",)),
            ("PRE_STEP extra_observation_calls absent", 0, None, ("extra_observation_calls",), ("extra_observation_calls",)),
            ("PRE_STEP calls_by_phase absent", 0, None, ("calls_by_phase",), ("calls_by_phase",)),
        )
        for label, calls, extra, drop, fields in pre_rows:
            self._tool_rejected(
                drv, label, lambda att, calls=calls, extra=extra, drop=drop: _v26_exc_att(drv, sig, att, calls=calls,
                                                                                          obs_extra=extra, drop=drop),
                _v26_obs(*fields) + [_V26_PRE], twice=label.startswith(("Q0", "O07")))
        in_rows = (
            ("Q07 IN_STEP kernel calls -1", -1, _V26_Z, (), ("real_projection_calls",), True),
            ("IN_STEP kernel calls 10**12+1", 10 ** 12 + 1, _V26_Z, (), ("real_projection_calls",), True),
            ("IN_STEP kernel calls not reported", None, None, (), _V26_OBS_FIELDS, True),
            ("IN_STEP kernel real_projection_calls absent", None, _V26_Z, (), ("real_projection_calls",), True),
            ("IN_STEP kernel calls 61645, calls_by_phase a list", n, {"calls_by_phase": [["PINCH", 54962]]}, (),
             ("calls_by_phase",), False),
            ("IN_STEP kernel calls 61645, extra -1", n, {"extra_observation_calls": -1}, (), ("extra_observation_calls",),
             False),
            ("IN_STEP kernel calls 61645, calls_by_phase RELEASE -1", n, {"calls_by_phase": {"PINCH": 54962, "DWELL": 6678,
                                                                                            "RELEASE": -1}}, (),
             ("calls_by_phase",), False),
            ("IN_STEP kernel calls 61645, extra_observation_calls absent", n, None, ("extra_observation_calls",),
             ("extra_observation_calls",), False),
        )
        for label, calls, extra, drop, fields, ident in in_rows:
            self._tool_rejected(
                drv, label, lambda att, calls=calls, extra=extra, drop=drop: _v26_exc_att(drv, kern, att, calls=calls,
                                                                                          obs_extra=extra, drop=drop),
                _v26_obs(*fields) + ([_V26_IDENT] if ident else []))
        honest_pre = (
            ("Q01 PRE_STEP calls 0", lambda att: _v26_exc_att(drv, sig, att, calls=0)),
            ("PRE_STEP after the core raised (python_cause_type 'ArithmeticError'), calls 61645",
             lambda att: _v26_exc_att(drv, dict(sig, python_cause_type="ArithmeticError"), att, calls=n)),
        )
        for label, make in honest_pre:
            with self.subTest(f"control once = TECH-resource RERUN_ONCE: {label}"):
                r = _v25_r7(drv, [make(1)])
                self.assertEqual(r["att"][0]["class"], drv.CLASS_TECH_RESOURCE, r["att"][0]["tech_reasons"][:6])
                self.assertEqual([c for c in r["att"][0]["tech_reasons_tool"] if _V26_OBS in c], [])
                self.assertEqual(r["r7"].get("next_action"), "RERUN_ONCE")
            with self.subTest(f"control once + clean attempt 2 = PASS: {label}"):
                r = _v25_r7(drv, [make(1), _v2_att(drv, "R7", 2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_RESOURCE, drv.CLASS_OK])
                self.assertEqual((r["verdict"], r["verify_rc"]), (drv.VERDICT_PASS, 0))
        for label, calls in (("Q08 IN_STEP kernel calls 61645 (= steps done)", n),
                             ("IN_STEP kernel calls 61644 (one call short of steps done)", n - 1)):
            with self.subTest(f"control twice = deterministic FAIL: {label}"):
                r = _v25_r7(drv, [_v26_exc_att(drv, kern, 1, calls=calls), _v26_exc_att(drv, kern, 2, calls=calls)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_ARM] * 2, r["att"][0]["tech_reasons"][:6])
                self.assertEqual((r["r7"]["class"], r["r7"].get("deterministic_fail")), (drv.CLASS_FAIL, True))
                self.assertEqual(r["verdict"], drv.VERDICT_HOLD)
            with self.subTest(f"control once + clean attempt 2 = PASS: {label}"):
                r = _v25_r7(drv, [_v26_exc_att(drv, kern, 1, calls=calls), _v2_att(drv, "R7", 2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_ARM, drv.CLASS_OK])
                self.assertEqual((r["verdict"], r["verify_rc"]), (drv.VERDICT_PASS, 0))

    def test_121_one_counter_check_at_the_three_readers(self) -> None:
        """R3RC5-P101 (RC5-01): the three readers of the observer counters ask the same form check - the IN_STEP binding
        (record_identity_problems: no binding to skip for a calls counter of another form), the PRE_STEP guard
        (exception_place_problems: a counter of another form is no 0) and classify stage 4 (each field named) - here on
        the existing functions.  Honest counters: no such reason; calls above steps done keeps its v2.4 reason."""
        drv = _drv()
        n = _R7_R5
        ph = drv.spec_by_tag()["R7"]["phases"]
        rec0, _rr = _v23_exc_receipt(drv, "R7", [], calls=n, ex=_v23_kernel_ex())
        bad_calls = (("-1", -1), ("COUNTER_CAP + 1", 10 ** 12 + 1), ("7.0", 7.0), ("'7'", "7"), ("True", True),
                     ("absent", KeyError))
        for label, v in bad_calls:
            with self.subTest(f"IN_STEP binding, calls {label}"):
                rec = copy.deepcopy(rec0)
                if v is KeyError:
                    del rec["observer"]["real_projection_calls"]
                else:
                    rec["observer"]["real_projection_calls"] = v
                self.assertIn(_V26_IDENT_CODE, drv.record_identity_problems(rec, []))
        with self.subTest("IN_STEP binding control: honest calls 61645 = steps done"):
            got = drv.record_identity_problems(copy.deepcopy(rec0), [])
            self.assertEqual([c for c in got if _V26_OBS in c or "BELOW_OBSERVER_CALLS" in c], [])
        with self.subTest("IN_STEP binding control: calls 61646 above steps done keeps the v2.4 reason"):
            rec = copy.deepcopy(rec0)
            rec["observer"]["real_projection_calls"] = n + 1
            got = drv.record_identity_problems(rec, [])
            self.assertIn("EXCEPTION_STEPS_DONE_BELOW_OBSERVER_CALLS", got)
            self.assertNotIn(_V26_IDENT_CODE, got)
        with self.subTest("IN_STEP binding control: a PRE_STEP receipt has no binding (the guard reads it)"):
            pre, _rr = _v23_exc_receipt(drv, "R7", [], calls=-1, ex=_v23_signal_ex(drv), obs_extra=_V26_Z)
            self.assertNotIn(_V26_IDENT_CODE, drv.record_identity_problems(pre, []))
        sig = _v23_signal_ex(drv)
        good = {"real_projection_calls": 0, "extra_observation_calls": 0, "calls_by_phase": {}}
        bad_obs = (
            ("real -1", dict(good, real_projection_calls=-1)),
            ("real COUNTER_CAP + 1", dict(good, real_projection_calls=10 ** 12 + 1)),
            ("real 0.0", dict(good, real_projection_calls=0.0)),
            ("real False", dict(good, real_projection_calls=False)),
            ("real '0'", dict(good, real_projection_calls="0")),
            ("real absent", {k: v for k, v in good.items() if k != "real_projection_calls"}),
            ("extra -2", dict(good, extra_observation_calls=-2)),
            ("extra absent", {k: v for k, v in good.items() if k != "extra_observation_calls"}),
            ("calls_by_phase a list", dict(good, calls_by_phase=[["PINCH", 0]])),
            ("calls_by_phase PINCH -1", dict(good, calls_by_phase={"PINCH": -1})),
            ("calls_by_phase PINCH 0.0", dict(good, calls_by_phase={"PINCH": 0.0})),
            ("calls_by_phase key 5 (in memory)", dict(good, calls_by_phase={5: 0})),
            ("calls_by_phase absent", {k: v for k, v in good.items() if k != "calls_by_phase"}),
        )
        for label, obs in bad_obs:
            with self.subTest(f"PRE_STEP guard: {label}"):
                self.assertEqual(drv.exception_place_problems(sig, ph, observer=obs, recs=[]), ["PRE_STEP_OBSERVER_CALLS"])
        with self.subTest("PRE_STEP guard control: zeros"):
            self.assertEqual(drv.exception_place_problems(sig, ph, observer=dict(good), recs=[]), [])
        with self.subTest("PRE_STEP guard control: after a chained cause ('ArithmeticError'), calls 61645"):
            obs = dict(good, real_projection_calls=n, extra_observation_calls=2 * n)
            self.assertEqual(drv.exception_place_problems(dict(sig, python_cause_type="ArithmeticError"), ph, observer=obs,
                                                          recs=[]), [])
        with self.subTest("PRE_STEP guard control: after the core returned (core return record), calls 61645"):
            obs = dict(good, real_projection_calls=n, extra_observation_calls=2 * n)
            self.assertEqual(drv.exception_place_problems(sig, ph, observer=obs,
                                                          recs=[nf("per_disk_separation[0].separation_ke")]), [])
        stage4 = (
            ("real -1", lambda o: o.__setitem__("real_projection_calls", -1), ("real_projection_calls",)),
            ("extra COUNTER_CAP + 1", lambda o: o.__setitem__("extra_observation_calls", 10 ** 12 + 1),
             ("extra_observation_calls",)),
            ("calls_by_phase PINCH True", lambda o: o["calls_by_phase"].__setitem__("PINCH", True), ("calls_by_phase",)),
            ("calls_by_phase a list", lambda o: o.__setitem__("calls_by_phase", sorted(o["calls_by_phase"].items())),
             ("calls_by_phase",)),
            ("real absent", lambda o: o.pop("real_projection_calls"), ("real_projection_calls",)),
        )
        for label, mut, fields in stage4:
            with self.subTest(f"classify stage 4 (complete receipt): {label}"):
                res = classify(drv, "R7", make_receipt(drv, "R7", obs_mut=mut))
                self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"][:6])
                for c in _v26_obs(*fields):
                    self.assertIn(c, res["tech_reasons_tool"])
        with self.subTest("classify stage 4 control: the honest complete receipt"):
            res = classify(drv, "R7", make_receipt(drv, "R7"))
            self.assertEqual(res["class"], drv.CLASS_OK, res["tech_reasons"][:6])
            self.assertEqual([c for c in res["tech_reasons_tool"] if _V26_OBS in c], [])

    def test_122_exception_frame_cause_and_locked_core_forms(self) -> None:
        """R3RC5-P102 (RC5-02; recheck place_attacks L01 · C01 · C02) and the P3 note (L06 - L08): attribute_exception
        writes the first repo frame from _first_repo_frame - module · line · function all filled (L1407: rel, int(ln),
        fr.f_code.co_name) or all None (L1408) - the cause type as type(cause).__name__ or None (L1537) and locked_core =
        bool(module in LOCKED_CORE_FILES) (L1536); the worker's bare MemoryError record has none of them (L5349).  A frame
        filled in part, a function that is no code object of the module (a locked file: one of its def / class names,
        '<module>' or a synthetic name of its lambdas / comprehensions), a locked_core that is not the module's
        membership, or a cause type that is not a type name (empty, blank, whitespace or a format character inside,
        another type) is not a record the arm writes = TECH-tool (EXCEPTION_PLACE_NOT_ON_SCHEDULE:<FIELD>).  v2.5: the
        kernel rows TECH-arm (once + clean = PASS, twice FAIL or the identity rule's TECH-tool), the PRE_STEP rows
        TECH-resource (PASS); a module that is not a str crashed classify_exception (TypeError).  Limit (registration
        addendum v25 section 3): a cause type the writer can give ('ArithmeticError') cannot be told from an honest
        chained cause - it stays TECH-resource."""
        drv = _drv()
        n = _R7_R5
        sig = _v23_signal_ex(drv)
        no_lc = {k: v for k, v in _v23_kernel_ex().items() if k != "locked_core"}
        kernel_bad = (
            ("L01 first_repo_line None (locked module)", _v25_kx(first_repo_line=None), "FIRST_REPO_FRAME", True),
            ("L06 first_repo_function None", _v25_kx(first_repo_function=None), "FIRST_REPO_FRAME", True),
            ("L07 first_repo_function 'other'", _v25_kx(first_repo_function="other"), "FIRST_REPO_FUNCTION", True),
            ("first_repo_function ''", _v25_kx(first_repo_function=""), "FIRST_REPO_FUNCTION", False),
            ("first_repo_function with a leading space", _v25_kx(first_repo_function=" _run_multifield_7disk_core"),
             "FIRST_REPO_FUNCTION", False),
            ("first_repo_function + ZWSP", _v25_kx(first_repo_function="_run_multifield_7disk_core" + _V26_ZWSP),
             "FIRST_REPO_FUNCTION", False),
            ("first_repo_function 5 (int)", _v25_kx(first_repo_function=5), "FIRST_REPO_FUNCTION", False),
            ("first_repo_function 'grid_ke' (a 3A name, no code object of 3B)", _v25_kx(first_repo_function="grid_ke"),
             "FIRST_REPO_FUNCTION", False),
            ("first_repo_module None with line and function", _v25_kx(first_repo_module=None), "FIRST_REPO_FRAME", False),
            ("L08 locked_core False (locked module)", _v25_kx(locked_core=False), "LOCKED_CORE", True),
            ("locked_core 1 (int)", _v25_kx(locked_core=1), "LOCKED_CORE", False),
            ("locked_core absent (module present)", no_lc, "LOCKED_CORE", False),
            ("python_cause_type '' on the IN_STEP kernel record", _v25_kx(python_cause_type=""), "PYTHON_CAUSE_TYPE", True),
            ("first_repo_module ['x'] (not a str; v2.5 TypeError in classify_exception)",
             _v25_kx(first_repo_module=["x"]), "FIRST_REPO_FRAME", False),
        )
        for label, ex, code, twice in kernel_bad:
            self._tool_rejected(drv, label, lambda att, ex=ex: _v26_exc_att(drv, ex, att, calls=n), _v26_place(code),
                                twice=twice)
        pre_bad = (
            ("C01 PRE_STEP calls 61645 + python_cause_type ''", dict(sig, python_cause_type=""), n),
            ("C02 PRE_STEP calls 61645 + python_cause_type '   '", dict(sig, python_cause_type="   "), n),
            ("PRE_STEP calls 61645 + python_cause_type 'Arithmetic Error'", dict(sig, python_cause_type="Arithmetic Error"),
             n),
            ("PRE_STEP calls 61645 + python_cause_type 'ArithmeticError' + ZWSP",
             dict(sig, python_cause_type="ArithmeticError" + _V26_ZWSP), n),
            ("PRE_STEP calls 61645 + python_cause_type fullwidth 'Ａrithmetic...'",
             dict(sig, python_cause_type="\uff21rithmeticError"), n),
            ("PRE_STEP calls 0 + locked_core True on a non-locked module", dict(sig, locked_core=True), 0),
        )
        for label, ex, calls in pre_bad:
            code = "LOCKED_CORE" if "locked_core" in label else "PYTHON_CAUSE_TYPE"
            self._tool_rejected(drv, label, lambda att, ex=ex, calls=calls: _v26_exc_att(drv, ex, att, calls=calls),
                                _v26_place(code), twice=False)
        bare = {"type": "MemoryError", "first_repo_module": None, "timing": None}
        for label, ex, code in (("bare MemoryError run record + first_repo_function 'x'", dict(bare, first_repo_function="x"),
                                 "FIRST_REPO_FRAME"),
                                ("bare MemoryError run record + locked_core True", dict(bare, locked_core=True), "LOCKED_CORE"),
                                ("bare MemoryError run record + python_cause_type ''", dict(bare, python_cause_type=""),
                                 "PYTHON_CAUSE_TYPE")):
            self._tool_rejected(drv, label, lambda att, ex=ex: _v25_rr_att(drv, ex, att, "MEMORY"), _v26_place(code),
                                twice=False)
        with self.subTest("control: the kernel record twice = deterministic FAIL, once + clean = PASS"):
            r = _v25_r7(drv, [_v26_exc_att(drv, _v23_kernel_ex(), 1, calls=n), _v26_exc_att(drv, _v23_kernel_ex(), 2, calls=n)])
            self.assertEqual((r["r7"]["class"], r["r7"].get("deterministic_fail")), (drv.CLASS_FAIL, True))
            r = _v25_r7(drv, [_v26_exc_att(drv, _v23_kernel_ex(), 1, calls=n), _v2_att(drv, "R7", 2)])
            self.assertEqual(r["verdict"], drv.VERDICT_PASS)
        honest_pre = (
            ("C03 PRE_STEP calls 61645 + python_cause_type 'ArithmeticError' (the registration limit: a writer name)",
             lambda att: _v26_exc_att(drv, dict(sig, python_cause_type="ArithmeticError"), att, calls=n)),
            ("the worker's PRE_STEP signal record, calls 0", lambda att: _v26_exc_att(drv, sig, att, calls=0)),
            ("MEMORY run record (no receipt), the worker's bare record", lambda att: _v25_rr_att(drv, bare, att, "MEMORY")),
        )
        for label, make in honest_pre:
            with self.subTest(f"control once + clean attempt 2 = PASS: {label}"):
                r = _v25_r7(drv, [make(1), _v2_att(drv, "R7", 2)])
                self.assertEqual([a["class"] for a in r["att"]], [drv.CLASS_TECH_RESOURCE, drv.CLASS_OK],
                                 r["att"][0]["tech_reasons"][:6])
                self.assertEqual(_v25_place_reasons(r["att"][0]), [])
                self.assertEqual((r["verdict"], r["verify_rc"]), (drv.VERDICT_PASS, 0))
        ph = drv.spec_by_tag()["R7"]["phases"]
        writer_records = []
        try:
            cm.grid_ke(None, None)   # raises inside the locked 3A module (a frame of a locked file, PRE_STEP)
        except Exception as exc:  # noqa: BLE001 - attributed as the arm runner does
            writer_records.append(("3A grid_ke", drv.attribute_exception(exc, core_returned=False)))
        try:
            (lambda: 1 // 0)()       # a lambda frame of a repo file that is not locked
        except Exception as exc:  # noqa: BLE001
            writer_records.append(("test-file lambda", drv.attribute_exception(exc, core_returned=False)))
        try:
            sum(1 // x for x in (0,))   # a generator-expression frame
        except Exception as exc:  # noqa: BLE001
            writer_records.append(("test-file generator expression", drv.attribute_exception(exc, core_returned=False)))
        try:
            try:
                raise ArithmeticError("synthetic")
            except ArithmeticError:
                raise KeyError("during handling")
        except Exception as exc:  # noqa: BLE001
            writer_records.append(("chained cause", drv.attribute_exception(exc, core_returned=False)))
        self.assertEqual(len(writer_records), 4)
        for label, rec in writer_records:
            with self.subTest(f"control: the writer's own record ({label}) has no place problem"):
                self.assertEqual(drv.exception_place_problems(rec, ph), [], rec)
        self.assertEqual(writer_records[0][1]["first_repo_function"], "grid_ke")
        self.assertIs(writer_records[0][1]["locked_core"], True)
        self.assertEqual(writer_records[1][1]["first_repo_function"], "<lambda>")
        self.assertEqual(writer_records[2][1]["first_repo_function"], "<genexpr>")
        self.assertEqual(writer_records[3][1]["python_cause_type"], "ArithmeticError")

    def test_123_env_change_key_of_the_writer_form(self) -> None:
        """R3RC5-P103 (RC5-03; recheck key_attacks B · C · F rows): env_record writes the software key from
        platform.python_version() (CPython's own version text: ASCII letters, digits, '_', '.', '+'), str(np.__version__)
        and numpy's build-dependency BLAS name and version, the version split on '.', '+', '-' (L753 · L754 · L759 ·
        L761).  A key field with a character the writer cannot give - a zero-width or format character, a fullwidth or
        other-script digit, a '.' / '+' / '-' inside a BLAS version part - is record damage, not a changed environment:
        the permission refuses (SOFTWARE_KEY_FORM:<old|new>.<field>) and the evaluation after it makes every second-run
        arm TECH-tool (ENV_CHANGE_NOT_ELIGIBLE_SOFTWARE_KEY_FORM) -> 3B0_R3_TECH_HOLD.  A BLAS name changed only in case
        is the same environment (SOFTWARE_KEY_NOT_CHANGED_OR_INCOMPLETE).  v2.5: these new keys were 'different and
        complete' -> PASS (the first run's FAIL dropped).  Limit (registration): a forged version of the writer's own form
        ('3.10.1') still passes.  The whitespace rows of test_118 and the genuine changes stay as they were."""
        drv = _drv()
        vals = s202_values()
        old = _V2_OLD_ENV
        py = str(old["python_version"])
        refused = (
            ("B new python + ZWSP (recheck)", old, dict(old, python_version=py + _V26_ZWSP), f"{_V26_FORM}:new.python_version",
             _V26_FORM_NOT_ELIGIBLE),
            ("F old python + ZWSP, new = the honest old key (recheck)", dict(old, python_version=py + _V26_ZWSP), old,
             f"{_V26_FORM}:old.python_version", _V26_FORM_NOT_ELIGIBLE),
            ("C new python fullwidth digits (recheck)", old, dict(old, python_version="\uff13.\uff11\uff10.\uff10"),
             f"{_V26_FORM}:new.python_version", _V26_FORM_NOT_ELIGIBLE),
            ("C new python arabic-indic digits (recheck)", old, dict(old, python_version="\u0663.\u0661\u0660.\u0660"),
             f"{_V26_FORM}:new.python_version", _V26_FORM_NOT_ELIGIBLE),
            ("C new BLAS parts ['1.0'] (env_record splits on '.') (recheck)", old, _v26_env(old, parts=["1.0"]),
             f"{_V26_FORM}:new.blas_version", _V26_FORM_NOT_ELIGIBLE),
            ("C new BLAS name 'Synthetic' (case only) (recheck)", old, _v26_env(old, name="Synthetic"), _V25_KEY,
             _V25_NOT_ELIGIBLE),
        )
        for label, env1, env2, err, first in refused:
            with self.subTest(f"not eligible: {label}"):
                seen: list = []
                r = _v26_env_case(drv, vals, env1, env2, seen)
                self.assertIs(r["pre"]["allowed"], False, r["pre"])
                self.assertIn(err, r["pre"]["errors"])
                self.assertEqual(r["verdict"], drv.VERDICT_TECH)
                for t in TAGS:
                    self.assertEqual(r["per"][t]["class"], drv.CLASS_TECH_TOOL, (t, r["per"][t].get("tech_reasons")))
                    self.assertEqual(r["per"][t]["tech_reasons"][0], first, t)
                self.assertTrue(r["verified"])
                self.assertIn(False, seen)
                self.assertIn(True, seen)
        allowed = (
            ("a genuine new python 3.11.0", old, _V2_NEW_ENV),
            ("a genuine new BLAS version parts ['1', '0'] (recheck C control)", old, _v26_env(old, parts=["1", "0"])),
            ("a Python 3.10 / OpenBLAS-64 key form -> a Python 3.13 / scipy-openblas key form", _v26_key_env(_V26_KEY_A),
             _v26_key_env(_V26_KEY_B)),
        )
        for label, env1, env2 in allowed:
            with self.subTest(f"eligible (control): {label}"):
                r = _v26_env_case(drv, vals, env1, env2)
                self.assertIs(r["pre"]["allowed"], True, r["pre"])
                self.assertEqual(r["verdict"], drv.VERDICT_PASS)
                self.assertTrue(r["verified"])
        new_refused = (
            ("B new python + BOM U+FEFF", dict(old, python_version=py + "\ufeff"), "python_version"),
            ("B new python + WJ U+2060", dict(old, python_version=py + "\u2060"), "python_version"),
            ("B new python + ZWNJ U+200C", dict(old, python_version=py + "\u200c"), "python_version"),
            ("B new python + ZWJ U+200D", dict(old, python_version=py + "\u200d"), "python_version"),
            ("B new python + SHY U+00AD", dict(old, python_version=py + "\u00ad"), "python_version"),
            ("B new python + MVS U+180E", dict(old, python_version=py + "\u180e"), "python_version"),
            ("B new BLAS part '1' + ZWSP", _v26_env(old, parts=["1" + _V26_ZWSP]), "blas_version"),
            ("new python superscript three", dict(old, python_version="\u00b3.10.0"), "python_version"),
            ("new BLAS parts ['1+0'] (env_record splits on '+')", _v26_env(old, parts=["1+0"]), "blas_version"),
            ("new BLAS parts ['1-0'] (env_record splits on '-')", _v26_env(old, parts=["1-0"]), "blas_version"),
            ("new numpy + ZWSP", dict(old, numpy_version="1.26.0" + _V26_ZWSP), "numpy_version"),
            ("new BLAS name + ZWSP", _v26_env(old, name="synthetic" + _V26_ZWSP), "blas_name"),
            ("new BLAS name fullwidth", _v26_env(old, name="\uff53ynthetic"), "blas_name"),
        )
        got = _v26_pre(drv, vals, old, [e for _l, e, _f in new_refused])
        for (label, _e, field), pre in zip(new_refused, got):
            with self.subTest(f"permission refused: {label}"):
                self.assertIs(pre["allowed"], False, pre)
                self.assertIn(f"{_V26_FORM}:new.{field}", pre["errors"])
        new_allowed = (
            ("new numpy 1.26.1", dict(old, numpy_version="1.26.1")),
            ("new BLAS name 'openblas64'", _v26_env(old, name="openblas64")),
            ("new python '3.13.0+' (a CPython build from a branch)", dict(old, python_version="3.13.0+")),
            ("new numpy '2.1.0.dev0+git20240101.abc1234'", dict(old, numpy_version="2.1.0.dev0+git20240101.abc1234")),
        )
        got = _v26_pre(drv, vals, old, [e for _l, e in new_allowed])
        for (label, _e), pre in zip(new_allowed, got):
            with self.subTest(f"permission given (control): {label}"):
                self.assertIs(pre["allowed"], True, pre)
        old_rows = (
            ("old BLAS name 'SYNTHETIC', new = the honest old key (case only)", _v26_env(old, name="SYNTHETIC"), old,
             False, _V25_KEY),
            ("old numpy fullwidth digits + a genuine new python", dict(old, numpy_version="\uff11.26.0"), _V2_NEW_ENV, False,
             f"{_V26_FORM}:old.numpy_version"),
            ("old python + trailing space + a genuine new python (control)", dict(old, python_version=py + " "), _V2_NEW_ENV,
             True, None),
        )
        for label, env1, env2, ok, err in old_rows:
            with self.subTest(f"permission, old key: {label}"):
                pre = _v26_pre(drv, vals, env1, [env2])[0]
                self.assertIs(pre["allowed"], ok, pre)
                if err is not None:
                    self.assertIn(err, pre["errors"])
        # the v2.5 rule decides first (as for an incomplete key in test_118): two keys equal after whitespace removal keep
        # the v2.5 reason alone, even when both hold a character the writer cannot give - refused either way; the v2.6
        # form check reads only keys the v2.5 rule lets through (added after the first v2.6 mutation run: K03)
        with self.subTest("permission, keys equal after whitespace removal, both with a ZWSP: the v2.5 reason alone"):
            pre = _v26_pre(drv, vals, dict(old, python_version=py + _V26_ZWSP),
                           [dict(old, python_version=py + _V26_ZWSP + " ")])[0]
            self.assertIs(pre["allowed"], False, pre)
            self.assertEqual(pre["errors"], [_V25_KEY])

    def test_124_runner_guards_refuse_a_key_of_another_form(self) -> None:
        """R3RC5-P103 (RC5-03, the run path): the --run guard and --env-change-check (the runner's rerun-env asks it)
        refuse before any work when the first runs' recorded key is this machine's key with a zero-width space after the
        Python version (env_record never writes it; v2.5: --run went on to the nine workers) or with its BLAS name in
        upper case (the same environment).  Control: a first run in another environment of the writer's form is
        allowed."""
        drv = _drv()
        vals = s202_values()

        def first_runs(out: Path, env: dict) -> None:
            suite = {t: [_v2_att(drv, t, 1, vals=vals, env=env)] for t in TAGS}
            suite["R1"] = [_v2_nan_load(drv, "R1", 1, env=env)]    # one TECH-arm -> the old run is TECH
            _v2_write(drv, out, suite)

        def run_guard(env: dict) -> tuple:
            with tempfile.TemporaryDirectory() as td:
                o = Path(td) / "out"
                first_runs(o, env)
                started: list = []

                def stub(task):
                    started.append(task[0]["arm_id"])
                    return task[0]["arm_id"], "STUB_NOT_RUN"

                err = io.StringIO()
                with mock.patch.object(drv, "_run_one_worker", stub), \
                        mock.patch.object(s3b, "_run_multifield_7disk_core", _fake_core_factory()), \
                        contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(err):
                    rc = drv.main(["--run", "--out", str(o), "--workers", "1", "--limit-s", "1", "--attempt", "2",
                                   "--arms", "all", "--env-change-reason", "synthetic_change"])
                return rc, started, err.getvalue(), sorted(p.name for p in o.glob("*/attempt_2"))

        def change_check(env: dict) -> tuple:
            with tempfile.TemporaryDirectory() as td:
                o = Path(td) / "out"
                first_runs(o, env)
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    rc = drv.main(["--env-change-check", "--out", str(o)])
                return rc, out.getvalue()

        here = drv.env_record()
        if not drv.software_key_complete(drv.software_key(drv.env_key(here))):
            self.skipTest("this machine's software key is not complete (no environment change can be asked here)")
        zw = dict(here, python_version=str(here["python_version"]) + _V26_ZWSP)
        with self.subTest("--run --env-change-reason, old key + ZWSP: refused before any worker starts"):
            rc, started, err, att2 = run_guard(zw)
            self.assertEqual((rc, started, att2), (2, [], []), err[-600:])
            self.assertIn(f"{_V26_FORM}:old.python_version", err)
        with self.subTest("--env-change-check, old key + ZWSP: refused"):
            rc, out = change_check(zw)
            self.assertEqual(rc, 2, out[-600:])
            self.assertIn(_V26_FORM, out)
        name = ((here.get("blas_lapack") or {}).get("blas") or {}).get("name")
        if isinstance(name, str) and name and name.upper() != name:
            up = _v26_env(here, name=name.upper())
            with self.subTest("--run --env-change-reason, old BLAS name in upper case: refused (same environment)"):
                rc, started, err, att2 = run_guard(up)
                self.assertEqual((rc, started, att2), (2, [], []), err[-600:])
                self.assertIn(_V25_KEY, err)
            with self.subTest("--env-change-check, old BLAS name in upper case: refused"):
                rc, out = change_check(up)
                self.assertEqual(rc, 2, out[-600:])
                self.assertIn(_V25_KEY, out)
        with self.subTest("control: --env-change-check with first runs in another environment of the writer's form"):
            rc, out = change_check(_V2_OLD_ENV)
            self.assertEqual(rc, 0, out[-600:])
            self.assertIn("ENV_CHANGE_ALLOWED", out)

    def test_125_record_form_rules_cite_their_writer_lines(self) -> None:
        """v2.6: every rule of the record-form table names writer lines; each citation (line, innermost def / class,
        the line's text) still reads so in the tool, the table covers exactly the fields its callers read, and every
        rule has its check."""
        drv = _drv()
        src = Path(drv.__file__).read_text(encoding="utf-8")
        lines = src.splitlines()
        tree = ast.parse(src)
        self.assertTrue(drv.RECORD_WRITER_LINES)
        for key, (ln, fn, text) in drv.RECORD_WRITER_LINES.items():
            with self.subTest(writer=key):
                self.assertEqual(lines[ln - 1].strip(), text, (key, ln))
                self.assertEqual(_v26_qualname_at(tree, ln), fn, (key, ln))
                self.assertEqual(sum(1 for x in lines if x.strip() == text), 1, f"{key}: the cited text is not unique")
        used = set()
        for kind, field, rule, writers in drv.RECORD_FORM_RULES:
            with self.subTest(rule=f"{kind}.{field}"):
                self.assertIn(rule, drv._RECORD_FORM_CHECKS)
                self.assertTrue(writers)
                for w in writers:
                    self.assertIn(w, drv.RECORD_WRITER_LINES)
                used.update(writers)
        self.assertEqual(used, set(drv.RECORD_WRITER_LINES), "a cited writer line no rule uses")
        fields = {}
        for kind, field, _rule, _w in drv.RECORD_FORM_RULES:
            fields.setdefault(kind, []).append(field)
        self.assertEqual(fields, {"observer": list(_V26_OBS_FIELDS),
                                  "exception": ["first_repo_frame", "first_repo_function", "locked_core",
                                                "python_cause_type"],
                                  "software_key": list(drv.SOFTWARE_KEY_FIELDS)})
        self.assertEqual(set(r for _k, _f, r, _w in drv.RECORD_FORM_RULES), set(drv._RECORD_FORM_CHECKS))

    def test_126_record_form_problems_unit(self) -> None:
        """v2.6: record_form_problems on each rule's edges and on the writers' own records (R3Observer.report, a stand-in
        core's post-loop exception, attribute_exception), software_key_change_problems, and the three observer readers
        asking it (spy)."""
        import platform   # local: only this test reads the interpreter's version text
        drv = _drv()
        cap = drv.COUNTER_CAP
        rfp = drv.record_form_problems
        good = {"real_projection_calls": 0, "extra_observation_calls": 0, "calls_by_phase": {}}
        for label, obs, want in (
                ("zeros", good, []),
                ("the cap", {"real_projection_calls": cap, "extra_observation_calls": cap, "calls_by_phase": {"PINCH": cap}},
                 []),
                ("real cap + 1", dict(good, real_projection_calls=cap + 1), ["real_projection_calls"]),
                ("real -1", dict(good, real_projection_calls=-1), ["real_projection_calls"]),
                ("real 1.0", dict(good, real_projection_calls=1.0), ["real_projection_calls"]),
                ("real True", dict(good, real_projection_calls=True), ["real_projection_calls"]),
                ("real None", dict(good, real_projection_calls=None), ["real_projection_calls"]),
                ("extra '0'", dict(good, extra_observation_calls="0"), ["extra_observation_calls"]),
                ("calls_by_phase None", dict(good, calls_by_phase=None), ["calls_by_phase"]),
                ("calls_by_phase list", dict(good, calls_by_phase=[]), ["calls_by_phase"]),
                ("calls_by_phase key 5", dict(good, calls_by_phase={5: 0}), ["calls_by_phase"]),
                ("calls_by_phase PINCH cap + 1", dict(good, calls_by_phase={"PINCH": cap + 1}), ["calls_by_phase"]),
                ("calls_by_phase PINCH 1.0", dict(good, calls_by_phase={"PINCH": 1.0}), ["calls_by_phase"]),
                ("all absent", {}, list(_V26_OBS_FIELDS)),
                ("not a table", [], list(_V26_OBS_FIELDS))):
            with self.subTest(observer=label):
                self.assertEqual(rfp("observer", obs), want)
        with self.subTest("observer: the writer's own report"):
            o = drv.R3Observer(drv.spec_by_tag()["R7"]["phases"], 0.3)
            self.assertEqual(rfp("observer", o.report(None)), [])
        drv2, rec_post = TestR3V04PostLoop()._run(_fake_core_factory(nan_field="u_el_release_start_per_disk"), attempt=1)
        _d, rec_ok = TestR3V04PostLoop()._run(_fake_core_factory(), attempt=1)
        with self.subTest("the arm runner's own receipts (stand-in core): observer and post-loop exception forms"):
            self.assertIsNotNone(rec_post["exception"])
            self.assertEqual(rfp("exception", rec_post["exception"]), [], rec_post["exception"])
            self.assertEqual(rfp("observer", rec_post["observer"]), [])
            self.assertEqual(rfp("observer", rec_ok["observer"]), [])
        kx = _v23_kernel_ex()
        for label, ex, want in (
                ("kernel record", kx, []),
                ("signal record", _v23_signal_ex(drv), []),
                ("bare MemoryError record", {"type": "MemoryError", "first_repo_module": None, "timing": None}, []),
                ("line None", dict(kx, first_repo_line=None), ["first_repo_frame"]),
                ("function None", dict(kx, first_repo_function=None), ["first_repo_frame"]),
                ("module None, line and function filled", dict(kx, first_repo_module=None),
                 ["first_repo_frame", "locked_core"]),
                ("module ''", dict(kx, first_repo_module=""), ["first_repo_frame", "locked_core"]),
                ("module ['x']", dict(kx, first_repo_module=["x"]), ["first_repo_frame", "locked_core"]),
                ("function 'other' (3B)", dict(kx, first_repo_function="other"), ["first_repo_function"]),
                ("function 'grid_ke' on 3B", dict(kx, first_repo_function="grid_ke"), ["first_repo_function"]),
                ("function 'grid_ke' on 3A", dict(kx, first_repo_module="scripts/coating_mpm_stage3a.py",
                                                  first_repo_function="grid_ke"), []),
                ("function '<module>' on 3B", dict(kx, first_repo_function="<module>"), []),
                # a frame inside a locked file's generator expression or lambda (added after the first v2.6 mutation run: W28)
                ("function '<genexpr>' on 3B (3B has generator expressions)", dict(kx, first_repo_function="<genexpr>"), []),
                ("function '<lambda>' on 3A (3A has a lambda)", dict(kx, first_repo_module="scripts/coating_mpm_stage3a.py",
                                                                 first_repo_function="<lambda>"), []),
                ("function '<lambda>' on 3B (3B has no lambda)", dict(kx, first_repo_function="<lambda>"),
                 ["first_repo_function"]),
                ("function '<lambda>' on a file that is not locked",
                 dict(kx, first_repo_module=DRIVER_REL, first_repo_function="<lambda>", locked_core=False), []),
                ("function '<nope>' on a file that is not locked",
                 dict(kx, first_repo_module=DRIVER_REL, first_repo_function="<nope>", locked_core=False),
                 ["first_repo_function"]),
                ("function 'a b' on a file that is not locked",
                 dict(kx, first_repo_module=DRIVER_REL, first_repo_function="a b", locked_core=False),
                 ["first_repo_function"]),
                ("locked_core False on 3B", dict(kx, locked_core=False), ["locked_core"]),
                ("locked_core None on 3B", dict(kx, locked_core=None), ["locked_core"]),
                ("locked_core True on the driver", dict(kx, first_repo_module=DRIVER_REL, locked_core=True), ["locked_core"]),
                ("cause 'ArithmeticError'", dict(kx, python_cause_type="ArithmeticError"), []),
                ("cause ''", dict(kx, python_cause_type=""), ["python_cause_type"]),
                ("cause '   '", dict(kx, python_cause_type="   "), ["python_cause_type"]),
                ("cause 'A B'", dict(kx, python_cause_type="A B"), ["python_cause_type"]),
                ("cause 'A\\tB'", dict(kx, python_cause_type="A\tB"), ["python_cause_type"]),
                ("cause + ZWSP", dict(kx, python_cause_type="KeyError" + _V26_ZWSP), ["python_cause_type"]),
                ("cause + BOM", dict(kx, python_cause_type="KeyError\ufeff"), ["python_cause_type"]),
                ("cause fullwidth", dict(kx, python_cause_type="\uff2beyError"), ["python_cause_type"]),
                ("cause 5", dict(kx, python_cause_type=5), ["python_cause_type"]),
                ("not a table", None, ["first_repo_frame", "first_repo_function", "locked_core", "python_cause_type"])):
            with self.subTest(exception=label):
                self.assertEqual(rfp("exception", ex), want)
        with self.subTest("module_code_names: a locked file's code objects; a missing file has none"):
            names = drv.module_code_names("scripts/coating_mpm_stage3b.py")
            self.assertIn("_run_multifield_7disk_core", names)
            self.assertIn("<module>", names)
            self.assertIn("<genexpr>", names)
            self.assertNotIn("<lambda>", names)
            self.assertNotIn("grid_ke", names)
            self.assertIn("grid_ke", drv.module_code_names("scripts/coating_mpm_stage3a.py"))
            self.assertIn("<lambda>", drv.module_code_names("scripts/coating_mpm_stage3a.py"))
            self.assertEqual(drv.module_code_names("scripts/no_such_file_v26.py"), frozenset())
        here = drv.software_key(drv.env_key(drv.env_record()))
        with self.subTest("software key: this machine's key (when complete) and test_123's two key forms are writer forms"):
            forms = [drv.software_key(drv.env_key(_v26_key_env(k))) for k in (_V26_KEY_A, _V26_KEY_B)]
            for k in ([here] if drv.software_key_complete(here) else []) + forms:
                self.assertEqual(rfp("software_key", dict(zip(drv.SOFTWARE_KEY_FIELDS, k))), [], k)
            self.assertIsNotNone(drv._PYTHON_VERSION_RE.fullmatch(platform.python_version()))
            self.assertIsNotNone(drv._NUMPY_VERSION_RE.fullmatch(str(np.__version__)))
        old = drv.software_key(drv.env_key(_V2_OLD_ENV))
        new = drv.software_key(drv.env_key(_V2_NEW_ENV))
        zw = drv.software_key(drv.env_key(dict(_V2_OLD_ENV, python_version="3.11.0" + _V26_ZWSP)))
        case = drv.software_key(drv.env_key(_v26_env(_V2_OLD_ENV, name="SYNTHETIC")))
        for label, a, b, want in (
                ("a genuine change", old, new, []),
                ("new + ZWSP", old, zw, [f"{_V26_FORM}:new.python_version"]),
                ("old + ZWSP", zw, new, [f"{_V26_FORM}:old.python_version"]),
                ("BLAS name case only", old, case, [_V25_KEY]),
                ("same key", old, old, [_V25_KEY]),
                ("old not a key", None, new, [f"{_V26_FORM}:old.{f}" for f in drv.SOFTWARE_KEY_FIELDS])):
            with self.subTest(software_key_change=label):
                self.assertEqual(drv.software_key_change_problems(a, b), want)
        seen: list = []
        real = drv.record_form_problems

        def spy(kind, rec):
            seen.append((sys._getframe(1).f_code.co_name, kind))
            return real(kind, rec)

        with mock.patch.object(drv, "record_form_problems", spy):
            a_pre = _v26_exc_att(drv, _v23_signal_ex(drv), 1, calls=0)
            a_in = _v26_exc_att(drv, _v23_kernel_ex(), 1, calls=_R7_R5)
            for a in (a_pre, a_in):
                drv.classify_attempt(a["receipt"], a["run_record"], drv.spec_by_tag()["R7"])
        with self.subTest("the observer counters are read through the one check at the three places"):
            for want in (("classify_attempt", "observer"), ("record_identity_problems", "observer"),
                         ("exception_place_problems", "observer"), ("exception_place_problems", "exception")):
                self.assertIn(want, seen)


# ---------------------------------------------------------------------------
# Tool v2.7 (2026-12-22): two-window verdicts on v2.6 (COAT3B0R3-TOOL-V26-1221; ledger R3V6C-* = Codex, R3V6A-* =
# Antigravity; comparison table docs/reviews/rebuttal_compare_coat3b0r3v26_20261222.md, first author 12-22 as
# recommended).  A = the three defects an honest run or honest operation can meet: history at a pin boundary (P102),
# an older accounting state kept by a later query (P107), a lost DWELL sample (P108).  B = the nine counterexamples
# that change a record AFTER it was written: the worker notes the sha256 of the bytes before each record lands and a
# file that no longer matches is independent record damage (registration L350 '해시 어긋남') = TECH-tool in every
# path; an interruption of the writing never is.  C · D = the P2 / P3 items.  Tests first.
# ---------------------------------------------------------------------------

_V27_FILES = ("arm_receipt.json", "run_record.json")
_V27_JOB = "900001"
_V27_GONE = ("the tool has no write-time hash: nothing beside the attempt folder says what the worker wrote, so an edit "
             "after the write cannot be seen")


def _v27_hashes(at_dir: Path) -> Path:
    """The write-time hash file of one attempt: beside its folder, so the folder holds the two records only."""
    return at_dir.with_name(at_dir.name + ".record_hashes.json")


def _v27_edit(path: Path, mut) -> None:
    """An edit on disk after the write: the stored JSON read, changed and put back in the writer's own text form."""
    obj = json.loads(path.read_text(encoding="utf-8"))
    mut(obj)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _v27_suite(drv, over: dict, *, vals=None) -> dict:
    """Nine clean first runs in the old synthetic environment, with over[tag] = that arm's attempts instead."""
    vals = vals or s202_values()
    s = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS if t not in over}
    s.update({t: list(a) for t, a in over.items()})
    return s


def _v27_set(path: tuple, val):
    """mutator: obj[path[0]][path[1]]... = val"""
    def mut(o):
        for k in path[:-1]:
            o = o[k]
        o[path[-1]] = val
    return mut


def _v27_ex(**kw):
    """mutator of a receipt or a run record: these fields of its exception record replaced ('DROP' = removed)."""
    def mut(o):
        for k, v in kw.items():
            if v == "DROP":
                o["exception"].pop(k, None)
            else:
                o["exception"][k] = v
        if "type" in kw and "status" in o:
            o["status"] = f"EXCEPTION:{kw['type']}"
    return mut


def _v27_both(mut) -> dict:
    return {"receipt": mut, "run_record": mut}


def _v27_env_key(**kw) -> dict:
    """edits of one attempt: software fields of the recorded environment in all three places that hold them."""
    def rec(o):
        o["env"].update({k: v for k, v in kw.items() if k in ("python_version", "numpy_version")})
        for k, f in (("blas_name", "name"), ("blas_version", "version_parts")):
            if k in kw:
                o["env"]["blas_lapack"]["blas"][f] = kw[k]
        o["env_key"].update(kw)
    return {"receipt": rec, "run_record": lambda o: o["env_key"].update(kw)}


def _v27_nine(drv) -> list:
    """The nine P1 counterexamples that change a written record: (ledger id, label, suite written by the tool's writer,
    edits after the write = [(tag, attempt, {"receipt" / "run_record": mutator})], v2.6 verdict of the edited set)."""
    n = _R7_R5
    P, H = drv.VERDICT_PASS, drv.VERDICT_HOLD
    vals = s202_values()
    out: list = []

    def r7(atts):
        return _v27_suite(drv, {"R7": atts}, vals=vals)

    def edit7(e, atts=(1, 2)):
        return [("R7", i, e) for i in atts]

    # --- R3V6C-P101: L-A (b) broken (HOLD), the violation counter set to 0 -> PASS
    w = 4e-17
    a = _v2_att(drv, "R7", 1, vals=vals, core_mut=lambda c: set_ledger_positive(c, blade=w))
    o = a["receipt"]["observer"]
    q = o["positive_rows"][0]
    o.update(n_viol_b=1, viol_rows=[{k: q[k] for k in ("phase", "phase_step", "step", "w_blade", "w_b")}],
             ratio_max_b=drv.la_b_ratio(w, q["w_b"], o["e_scale_observed"]))
    out.append(("R3V6C-P101", "n_viol_b 1 -> 0 beside its violation row", r7([a]),
                edit7({"receipt": _v27_set(("observer", "n_viol_b"), 0)}, (1,)), P))

    # --- R3V6C-P103: exception evidence no arm run can write, twice -> a deterministic FAIL
    def kx2():
        return r7([_v26_exc_att(drv, _v23_kernel_ex(), i, calls=n) for i in (1, 2)])

    for label, e in (("no extra KE read beside 61645 calls", {"receipt": _v27_set(("observer", "extra_observation_calls"), 0)}),
                     ("every call counted in PINCH", {"receipt": _v27_set(("observer", "calls_by_phase"), {"PINCH": n})}),
                     ("the core function at line 1", _v27_both(_v27_ex(first_repo_line=1))),
                     ("the message removed", _v27_both(_v27_ex(message="DROP"))),
                     ("the message a list", _v27_both(_v27_ex(message=[]))),
                     ("status KeyError, record ArithmeticError", {"receipt": _v27_set(("status",), "EXCEPTION:KeyError")})):
        out.append(("R3V6C-P103", label, kx2(), edit7(e), H))

    # --- R3V6C-P104: K_after = +inf next to w_blade = -inf (its arithmetic gives +inf)
    def k_inf(i):
        return _v2_att(drv, "R7", i, vals=vals, core_mut=lambda c: c["ledger_summary"].update(cum_D_c=math.inf),
                       extra_records=[nf_step("K_before", "PINCH", 9, 9, "+inf"), nf_step("w_blade", "PINCH", 9, 9, "-inf")])

    def k_after(o):
        for r in o["nonfinite_records"]:
            if r["path"] == "K_before":
                r["path"] = "K_after"
    out.append(("R3V6C-P104", "K_before +inf -> K_after +inf beside w_blade -inf", r7([k_inf(1), k_inf(2)]),
                edit7({"receipt": k_after}), H))

    # --- R3V6C-P105: contradicting twin records hidden by one dropped count
    def twins(i):
        nan = float("nan")

        def obs(o):
            o["loads_observed"].update(P_bar_W=nan)
            o["pinch_window"] = {"W": {"max_mean": nan, "full_coverage": True}}
        return _v2_att(drv, "R7", i, vals=vals, core_mut=lambda c: c.update(P_bar_W=nan), obs_mut=obs)

    def hide(o):
        for r in o["nonfinite_records"]:
            if r["path"] == "pinch_window.W.max_mean":
                r["kind"] = "+inf"
        o["nonfinite_dropped"] = 1
    out.append(("R3V6C-P105", "twin kinds nan / +inf, nonfinite_dropped 0 -> 1", r7([twins(1), twins(2)]),
                edit7({"receipt": hide}), H))

    # --- R3V6C-P106: a version no interpreter prints, the same on all nine arms / as the new key of a change
    fw = _v27_env_key(python_version="\uff13.10.0")
    out.append(("R3V6C-P106", "a fullwidth digit in all nine keys", _v27_suite(drv, {}, vals=vals),
                [(t, 1, fw) for t in TAGS], P))

    def changed(new_env):
        s = _v26_first_runs(drv, vals, _V2_OLD_ENV)
        for t in TAGS:
            s[t].append(_v2_att(drv, t, 2, vals=vals, env=new_env, reason="synthetic_change"))
        return s
    out.append(("R3V6C-P106", "python '.' as the new key of a nine-arm change", changed(_V2_NEW_ENV),
                [(t, 2, _v27_env_key(python_version=".")) for t in TAGS], P))

    # --- R3V6A-P101: a wrapped MemoryError cause put on a tool fault, an impossible place, a run record alone, a text
    bug = {"type": "ZeroDivisionError", "message": "division by zero", "first_repo_module": DRIVER_REL,
           "first_repo_line": 1917, "first_repo_function": "run_r3_arm", "timing": "PRE_STEP", "phase": None,
           "phase_step": None, "steps_done": None, "locked_core": False, "python_cause_type": None, "wrapped_cause": None,
           "derived_from_nonfinite": False}
    wrapped = _v27_ex(wrapped_cause={"type": "MemoryError"})
    ok2 = _v2_att(drv, "R7", 2, vals=vals)
    out.append(("R3V6A-P101", "1a tool fault + wrapped MemoryError", r7([_v26_exc_att(drv, bug, 1, calls=0), ok2]),
                edit7(_v27_both(wrapped), (1,)), P))
    first_step = dict(_v23_kernel_ex(), type="ZeroDivisionError", phase="PINCH", phase_step=1, steps_done=0)
    out.append(("R3V6A-P101", "1b no phase in a step + wrapped MemoryError", r7([_v26_exc_att(drv, first_step, 1, calls=0), ok2]),
                edit7(_v27_both(_v27_ex(phase=None, phase_step=None, wrapped_cause={"type": "MemoryError"})), (1,)), P))
    out.append(("R3V6A-P101", "1c run record alone + wrapped MemoryError", r7([_v25_rr_att(drv, bug, 1, "EXCEPTION"), ok2]),
                edit7({"run_record": wrapped}, (1,)), P))
    out.append(("R3V6A-P101", "1d wrapped_cause a text, twice", kx2(),
                edit7(_v27_both(_v27_ex(wrapped_cause="NOT_A_DICT_OR_NONE"))), H))

    # --- R3V6A-P102: an exception type no class has (once + a clean attempt 2 -> PASS; echoed in the TECH summary)
    for t in ("   ", "Value Error", "Zero\nDivision", "ArithmeticError\u200b", "\uff36alueError", "123", "P_bar_W 500 PASS"):
        out.append(("R3V6A-P102", f"type {t!r}", r7([_v26_exc_att(drv, _v23_kernel_ex(), 1, calls=n), ok2]),
                    edit7(_v27_both(_v27_ex(type=t)), (1,)), P))
    out.append(("R3V6A-P102", "run records alone, type with a line break, twice",
                r7([_v25_rr_att(drv, _v23_kernel_ex(), i, "EXCEPTION") for i in (1, 2)]),
                edit7({"run_record": _v27_ex(type="bad\ntype\u200b!")}), H))

    # --- R3V6A-P103: a core result that is no table, top fields beside no core result
    out.append(("R3V6A-P103", "core_result_raw ['CORRUPT'], twice", kx2(),
                edit7({"receipt": _v27_set(("core_result_raw",), ["CORRUPT"])}), H))
    out.append(("R3V6A-P103", "core_result_raw ['CORRUPT'] on a signal receipt",
                r7([_v26_exc_att(drv, _v23_signal_ex(drv), 1, calls=0), ok2]),
                edit7({"receipt": _v27_set(("core_result_raw",), ["CORRUPT"])}, (1,)), P))
    out.append(("R3V6A-P103", "top fields without a core result, twice", kx2(),
                edit7({"receipt": lambda o: o.update(pinch_dwell_completed=True, steps_done=-999, sim_time="GARBAGE")}), H))

    # --- R3V6A-P104: line breaks and blanks inside the keys of an environment change (the first-run FAIL is wiped)
    for label, att, kw in (("new python with a line break", 2, {"python_version": "3.11.0\n"}),
                           ("new python cut by tab / CR / U+3000", 2, {"python_version": "3\n.\t11\r.\u30000"}),
                           ("new numpy with blanks and U+2028", 2, {"numpy_version": "2 . 5 . 4\u2028"}),
                           ("new BLAS name with a line break", 2, {"blas_name": "syn\nthetic"}),
                           ("new BLAS parts with blanks", 2, {"blas_version": ["0\u3000", "3\t", "27\n"]}),
                           ("old python with a line break", 1, {"python_version": "3.10.0\n\u3000"})):
        out.append(("R3V6A-P104", label, changed(_V2_NEW_ENV), [(t, att, _v27_env_key(**kw)) for t in TAGS], P))
    return out


_V27_NINE_IDS = ("R3V6C-P101", "R3V6C-P103", "R3V6C-P104", "R3V6C-P105", "R3V6C-P106", "R3V6A-P101", "R3V6A-P102",
                 "R3V6A-P103", "R3V6A-P104")


def _v27_apply(drv, out: Path, edits: list) -> None:
    for tag, att, e in edits:
        for key, mut in e.items():
            _v27_edit(out / drv.spec_by_tag()[tag]["arm_id"] / f"attempt_{att}" /
                      (drv.RECEIPT_NAME if key == "receipt" else drv.RUN_RECORD_NAME), mut)


def _v27_cli(drv, *argv) -> tuple[int, str]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(io.StringIO()):
        rc = drv.main(list(argv))
    return rc, buf.getvalue()


@contextlib.contextmanager
def _v27_arm(drv, make=None, *, returned: Path | None = None, job: str | None = _V27_JOB):
    """The tool's own worker and --run path with a stand-in arm function: run_r3_arm returns the arm's registered-form
    synthetic receipt (make(spec, attempt); no engine, no MPM step) and leaves the file `returned` when it does."""
    make = make or (lambda sp, att: make_receipt(drv, sp["tag"], vals=s202_values()[sp["tag"]], attempt=att))

    def arm(_engine, spec, *, attempt=1, **_k):
        rec = make(spec, attempt)
        if returned is not None:
            returned.write_text("arm returned\n", encoding="utf-8")
        return rec

    env = {k: v for k, v in os.environ.items() if k != "SLURM_JOB_ID"}
    if job is not None:
        env["SLURM_JOB_ID"] = job
    # v2.9 (R3V8A-P102): from Python 3.14 on a pool worker is not forked by default; it would import the tool anew, without
    # the stand-in, and integrate the registered arms (the gate seed among them).  Fork is asked for by name.
    pool = functools.partial(concurrent.futures.ProcessPoolExecutor, mp_context=multiprocessing.get_context("fork"))
    with mock.patch.object(drv, "run_r3_arm", arm), mock.patch.object(cm, "load_engine", lambda *_a, **_k: None), \
            mock.patch.object(concurrent.futures, "ProcessPoolExecutor", pool), \
            mock.patch.dict(os.environ, env, clear=True), contextlib.redirect_stdout(io.StringIO()), \
            contextlib.redirect_stderr(io.StringIO()):
        yield


def _v27_child(fn) -> int:
    """fn() in a forked child of this test (its own process only: no signal to any other process); the child ends with
    os._exit and never runs clean-up code of the test: 0 = fn returned (or returned that code), 7 = it raised."""
    pid = os.fork()
    if pid == 0:
        code = 7
        try:
            r = fn()
            code = r if isinstance(r, int) else 0
        except BaseException:  # noqa: BLE001 - reported by the exit code
            code = 7
        finally:
            os._exit(code)
    _pid, status = os.waitpid(pid, 0)
    return os.waitstatus_to_exitcode(status)


def _v27_at_replace(k: int, when: str, act):
    """os.replace that runs act() before / after its k-th call - every record and every hash note lands by one rename."""
    n = [0]
    real = os.replace

    def rep(a, b, *x, **y):
        n[0] += 1
        if n[0] == k and when == "before":
            act()
        real(a, b, *x, **y)
        if n[0] == k and when == "after":
            act()
    return rep


def _v27_state(drv, out: Path, tag: str, accounting=None) -> dict:
    aid = drv.spec_by_tag()[tag]["arm_id"]
    at = out / aid / "attempt_1"
    inp = drv.load_out(out)
    fin = drv.resolve_suite(inp, accounting=accounting)["per_arm"][aid]
    ra = drv.rerun_allowed(inp, aid, accounting=accounting)
    rr = json.loads((at / drv.RUN_RECORD_NAME).read_text(encoding="utf-8")) if (at / drv.RUN_RECORD_NAME).is_file() else None
    return {"receipt": (at / drv.RECEIPT_NAME).is_file(), "cause": (rr or {}).get("cause"), "cls": fin.get("class"),
            "next": fin.get("next_action"), "reasons": (fin.get("tech_reasons") or [])[:5], "rerun": ra.get("allowed")}


def _v27_canned(receipt, run_record, spec, *, folder_attempt=None, **_kw) -> dict:
    """classify_attempt stand-in for history tests: the class is read from the run record itself."""
    rr = run_record
    ident = {"nonfinite_first": {"reason": "NONFINITE_STEP_VALUE", "site": "step", "path": "j_bn", "phase": "PINCH",
                                 "phase_step": 3, "step": 3, "kind": "nan"}}
    return {"attempt": folder_attempt, "input_pin": rr["input_pin"], "env_key": rr["env_key"], "class": rr["cls"],
            "pin_verified": rr.get("pv", True), "receipt_sha256": None, "tech_reasons": [], "tech_reasons_tool": [],
            "fail_reasons": [], "fail_gate": "L", "identity": ident if rr["cls"] == "TECH_ARM" else None, "gates": {}}


def _v27_hist(seq, tag_id: str, others=None) -> dict:
    """arms_input of canned attempts: seq = [(class, pin, env letter, pin verified)]."""
    def key(e):
        return {"python_version": f"3.10.{'AB'.index(e)}", "numpy_version": "1.26.4", "blas_name": "synthetic",
                "blas_version": ["1"], "blas_core": "synthetic", "cpu_model": "synthetic"}
    inp = {tag_id: [{"attempt": i, "receipt": None, "receipt_sha256": None,
                     "run_record": {"cls": c, "input_pin": p * 64, "env_key": key(e), "pv": pv}}
                    for i, (c, p, e, pv) in enumerate(seq, 1)]}
    for aid, e in (others or {}).items():
        inp[aid] = [{"attempt": 1, "receipt": None, "receipt_sha256": None,
                     "run_record": {"cls": "OK", "input_pin": "1" * 64, "env_key": key(e)}}]
    return inp


class TestR3V27PinBoundary(unittest.TestCase):
    """A · R3V6C-P102 (reopened R3T-P107 · R3PA-P202): an arm runs in a new pin only after a TECH-tool that its older
    pin left open for a tool fix (next action FIX_TOOL_NEW_PIN), in the software environment it last ran in - the
    permission before the work and the evaluation after it ask one function at every pin boundary; another environment
    is the nine-arm change only."""

    def test_127_a_new_pin_does_not_wipe_the_older_history(self) -> None:
        """Codex history.py: an older-pin label defect of R1 in environment A, then R1 in the fixed pin in B, was PASS
        although the rerun in B is refused before the work; an older pin already closed (A non-finite, B FAIL ->
        RERUN_ENV_DIFFERS, CLOSED_TECH_HOLD) was reopened by a third run in the new pin.  Expected after the work: the
        same refusal (TECH-tool, 3B0_R3_TECH_HOLD) at every stage; the same environment stays PASS."""
        drv = _drv()
        A, B = _V2_OLD_ENV, _V2_NEW_ENV
        vals = s202_values()
        r1 = drv.spec_by_tag()["R1"]["arm_id"]

        def older(atts):
            for a in atts:
                rec = a["receipt"]
                if rec is None:   # a run record alone cannot prove its pin (not this test's point)
                    raise AssertionError("older attempts carry their receipt")
                _make_old_pin(drv, rec, a["run_record"])
            return atts

        def label_defect(i, env):
            a = _v2_att(drv, "R1", i, vals=vals, env=env)
            a["receipt"]["physics_result"] = True
            return a

        def limit(i, env):
            return _v2_att(drv, "R1", i, vals=vals, env=env, cause="TIME_LIMIT",
                           core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))

        others = {t: _v2_att(drv, t, 1, vals=vals, env=B) for t in TAGS if t != "R1"}
        new = lambda i, env=B: _v2_att(drv, "R1", i, vals=vals, env=env)  # noqa: E731
        cases = (
            # label, R1's older-pin runs, the environment asked before the work, allowed, the evaluation's class, code
            ("control: a label defect in B, the fixed pin in B", older([label_defect(1, B)]), B, True, drv.CLASS_OK, None),
            ("Codex 'different': the label defect in A, the fixed pin in B", older([label_defect(1, A)]), B, False,
             drv.CLASS_TECH_TOOL, "NEW_PIN_ENV_DIFFERS"),
            ("Codex 'closed': non-finite in A, FAIL in B, then the new pin in B",
             older([_v2_nan_load(drv, "R1", 1, vals=vals, env=A), _v24_fail(drv, "R1", 2, vals=vals, env=B)]), B, False,
             drv.CLASS_TECH_TOOL, "NEW_PIN_AFTER_CLOSED_HOLD"),
            ("a wall limit, then a label defect in the same pin = the second TECH closes the arm (L357)",
             older([limit(1, B), label_defect(2, B)]), B, False, drv.CLASS_TECH_TOOL, "NEW_PIN_AFTER_CLOSED_HOLD"),
            ("a new pin after a wall limit alone (the rerun belongs in the same pin)", older([limit(1, B)]), B, False,
             drv.CLASS_TECH_TOOL, "NEW_PIN_WITHOUT_TECH_TOOL"),
            ("a new pin after a clean run", older([new(1)]), B, False, drv.CLASS_TECH_TOOL, "NEW_PIN_WITHOUT_TECH_TOOL"),
            ("an older run that left its run record only (nothing proves its pin)",
             [{"attempt": 1, "receipt": None, "run_record": run_record(drv, "R1", env=B, cause="STARTED", pin="f" * 64)}], B,
             False, drv.CLASS_TECH_TOOL, "OLDER_PIN_NOT_VERIFIED"),
        )
        for label, old, env, allowed, cls, code in cases:
            with self.subTest(label):
                nxt = len(old) + 1
                with tempfile.TemporaryDirectory() as td, mock.patch.object(drv, "env_record", lambda e=env: dict(e)):
                    out = Path(td) / "out"
                    _v2_write(drv, out, {**{t: [a] for t, a in others.items()}, "R1": old})
                    pre = drv.rerun_allowed(drv.load_out(out), r1)
                    self.assertIs(pre["allowed"], allowed, (label, pre))
                r = _v24_flow(drv, {**others, "R1": old}, {"R1": new(nxt)})
                self.assertEqual(r["cls"]["R1"], cls, (label, r["per_arm"]["R1"].get("tech_reasons")))
                want = drv.VERDICT_PASS if cls == drv.CLASS_OK else drv.VERDICT_TECH
                self.assertEqual((r["verdict"], r["evaluate_only"][1]["verdict"], r["archive_summary"]["verdict"]),
                                 (want,) * 3, label)
                if code:
                    self.assertEqual((r["per_arm"]["R1"].get("tech_reasons") or [""])[0], code, label)
                    self.assertEqual(r["per_arm"]["R1"].get("next_action"), "CLOSED_TECH_HOLD", label)
        with self.subTest("Codex: only R1 (older pin, A) at first, the other eight in B later"):
            r = _v24_flow(drv, {"R1": older([label_defect(1, A)])}, {**others, "R1": new(2)})
            self.assertEqual((r["cls"]["R1"], r["verdict"]), (drv.CLASS_TECH_TOOL, drv.VERDICT_TECH),
                             r["per_arm"]["R1"].get("tech_reasons"))
        with self.subTest("all nine arms moved to B through a tool fix: no nine-arm change either (the counts and the "
                          "first runs are one pin's, L357), so no PASS"):
            first = {t: older([_v2_att(drv, t, 1, vals=vals, env=A)]) for t in TAGS}
            for t in TAGS:
                first[t][0]["receipt"]["physics_result"] = True
            r = _v24_flow(drv, first, {t: _v2_att(drv, t, 2, vals=vals, env=B) for t in TAGS})
            self.assertFalse(r["allowed"], r["allowed_errors"])
            self.assertEqual(r["verdict"], drv.VERDICT_TECH, r["cls"])

    def test_128_permission_and_evaluation_agree_on_every_short_history(self) -> None:
        """One arm's history over up to three runs (class · pin · software environment · pin proven) and one more clean
        run in each pin and environment: the evaluation accepts that run exactly when the permission before the work
        gave it - alone in the suite and beside two clean arms in environment A.  Also the attempt range of --run and a
        pin the arm already left."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        two = {drv.spec_by_tag()[t]["arm_id"]: "A" for t in ("R2", "R3")}
        specs, by_id = drv.arm_specs(), drv.spec_by_id()
        cls_all = ("OK", "FAIL", "TECH_ARM", "TECH_RESOURCE", "TECH_TOOL")
        cls_tech = ("TECH_ARM", "TECH_RESOURCE", "TECH_TOOL")

        def runs(classes, pins):
            return [(c, p, e, pv) for c in classes for p in pins for e in "AB"
                    for pv in ((True, False) if c == "TECH_TOOL" else (True,))]

        def expected(h, pin, env) -> bool:
            """The rule in words (L342 · L357 · L363), apart from the tool's code: a run in the last pin only as the one
            rerun of a single TECH-arm / TECH-resource run in its environment; a run in a pin never used only when every
            older pin holds one single run, a TECH-tool (v2.8, CA27-06: a second run there closes the arm), it proves the
            pin and the next run keeps its environment."""
            blocks: list = []
            for a in h:
                if blocks and blocks[-1][0][1] == a[1]:
                    blocks[-1].append(a)
                else:
                    blocks.append([a])

            def fix_open(b, e) -> bool:
                return len(b) == 1 and b[0][0] == "TECH_TOOL" and b[0][3] and b[0][2] == e
            pins = [b[0][1] for b in blocks]
            if len(set(pins)) != len(pins) or not all(fix_open(b, nx[0][2]) for b, nx in zip(blocks, blocks[1:])):
                return False
            if pin == pins[-1]:
                return len(blocks[-1]) == 1 and blocks[-1][0][0] in ("TECH_ARM", "TECH_RESOURCE") and blocks[-1][0][2] == env
            return pin not in pins and fix_open(blocks[-1], env)
        hists = [[a] for a in runs(cls_all, "1")]
        hists += [[a, b] for a in runs(cls_all, "1") for b in runs(cls_all, "12")]
        hists += [[a, b, c] for a in runs(cls_tech, "1") for b in runs(cls_tech, "12") for c in runs(cls_all, "123")
                  if c[1] != "3" or b[1] == "2"]
        wrong: list = []
        off: list = []
        n = n_allowed = 0
        with mock.patch.object(drv, "classify_attempt", _v27_canned), mock.patch.object(drv, "arm_specs", lambda **_k: specs), \
                mock.patch.object(drv, "spec_by_id", lambda: by_id), \
                mock.patch.object(drv, "env_change_allowed_now", lambda *_a, **_k: {"allowed": False}), \
                mock.patch.object(drv, "env_key", lambda e: e):
            for others in (None, two):
                for h in hists if others is None else [x for x in hists if len(x) < 3]:
                    base = _v27_hist(h, aid, others)
                    for pin in "1234":
                        for e in "AB":
                            nxt = _v27_hist([("OK", pin, e, True)], aid)[aid][0]
                            with mock.patch.object(drv, "env_record", lambda k=nxt["run_record"]["env_key"]: k):
                                pre = drv.rerun_allowed(base, aid, pin=pin * 64)
                            if others is None and bool(pre["allowed"]) is not expected(h, pin, e):
                                off.append((h, pin, e, pre))
                            after = {**base, aid: [*base[aid], {**nxt, "attempt": len(h) + 1}]}
                            fin = drv.resolve_suite(after)["per_arm"][aid]
                            n += 1
                            n_allowed += bool(pre["allowed"])
                            if (fin["class"] == "OK") is not bool(pre["allowed"]):
                                wrong.append((h, pin, e, bool(others), pre.get("reason"), fin["class"],
                                              (fin.get("tech_reasons") or [])[:2]))
            self.assertGreater(n, 10000)
            self.assertGreater(n_allowed, 25)   # v2.8 (CA27-06): no longer after a second run in a TECH-tool's pin
            self.assertEqual(wrong[:6], [], f"{len(wrong)} of {n} histories where the two disagree")
            self.assertEqual(off[:6], [], f"{len(off)} histories where the permission is not the written rule")
            with self.subTest("an older FAIL stands only with its pin proven"):
                for pv, want in ((True, (drv.CLASS_FAIL, None)), (False, (drv.CLASS_TECH_TOOL, "OLDER_PIN_NOT_VERIFIED"))):
                    fin = drv.resolve_suite(_v27_hist([("FAIL", "1", "A", pv), ("OK", "2", "A", True)], aid))["per_arm"][aid]
                    self.assertEqual((fin["class"], (fin.get("tech_reasons") or [None])[0]), want, pv)
            with self.subTest("attempt numbers above --run's range (ATTEMPT_MAX): refused before and after"):
                seq = [("TECH_TOOL", "123456789"[i], "A", True) for i in range(9)]
                base = _v27_hist(seq, aid)
                nxt = _v27_hist([("OK", "a", "A", True)], aid)[aid][0]
                with mock.patch.object(drv, "env_record", lambda: nxt["run_record"]["env_key"]):
                    self.assertEqual(drv.rerun_allowed(base, aid, pin="a" * 64).get("reason"), "ATTEMPT_NUMBER_LIMIT")
                fin = drv.resolve_suite({aid: [*base[aid], {**nxt, "attempt": 10}]})["per_arm"][aid]
                self.assertEqual(fin["class"], drv.CLASS_TECH_TOOL, fin.get("tech_reasons"))


class TestR3V27Accounting(unittest.TestCase):
    """A · R3V6C-P107 (reopened R3V23-P106 · R3T-P109): one status round asks every job again and replaces the stored
    accounting as a whole."""

    @staticmethod
    def _folder(drv, root: Path, reruns=()) -> tuple:
        fake = _FakeSlurm(root)
        run = root / "run"
        run.mkdir()
        (run / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
        (run / "jobid.txt").write_text("999123\n", encoding="utf-8")
        for name, jid in reruns:
            (run / name).write_text(jid + "\n", encoding="utf-8")
        fake.set("jrc", "1")
        out = run / "out"
        arm = out / drv.spec_by_tag()["R1"]["arm_id"] / "attempt_1"
        arm.mkdir(parents=True)
        _tool_write(drv, arm, [(drv.RUN_RECORD_NAME, run_record(drv, "R1", cause="STARTED", job_id="999123"))])
        return fake, run, out, _renv(root, fake, run)

    @staticmethod
    def _sacct(fake: _FakeSlurm, answer: str, rc: int = 0) -> None:
        _mkexe(fake.bin / "sacct", "".join(f"echo \"{ln}\"\n" for ln in answer.split("\n") if ln) + f"exit {rc}\n")

    def test_129_a_later_query_never_leaves_an_older_state(self) -> None:
        """Codex edges.py: in one folder TIMEOUT2| (refused) -> TIMEOUT| (allowed) -> TIMEOUT2| · TIMEOUT| with rc 1 ·
        the job RUNNING again · an empty answer: the older TIMEOUT stayed and --rerun-check kept rc 0.  Expected: no
        state after an unknown, failed, empty or in-queue answer, no permission, the next good answer restores both;
        the replaced text is kept in a separate file; nothing is submitted."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        spec = drv.spec_by_tag()["R1"]
        steps = (("an unknown word first", "TIMEOUT2|", 0, None, False), ("TIMEOUT|", "TIMEOUT|", 0, None, True),
                 ("an unknown word after TIMEOUT", "TIMEOUT2|", 0, None, False), ("TIMEOUT| again", "TIMEOUT|", 0, None, True),
                 ("TIMEOUT| with rc 1", "TIMEOUT|", 1, None, False), ("TIMEOUT again (2)", "TIMEOUT", 0, None, True),
                 ("the job RUNNING in the queue", "TIMEOUT|", 0, "RUNNING", False), ("TIMEOUT| again (3)", "TIMEOUT|", 0, None, True),
                 ("an empty accounting answer", "", 0, None, False), ("TIMEOUT| again (4)", "TIMEOUT|", 0, None, True),
                 ("two accounting lines", "TIMEOUT|\nCOMPLETED|", 0, None, False))
        with tempfile.TemporaryDirectory() as td:
            fake, run, out, env = self._folder(drv, Path(td))
            for label, answer, rc, queue, allowed in steps:
                with self.subTest(label):
                    fake.set("jrc", "1" if queue is None else "0")
                    if queue is not None:
                        fake.set("state", queue)
                    self._sacct(fake, answer, rc)
                    p = _rsh(env, "status")
                    self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
                    acc = drv.load_accounting(out)
                    self.assertEqual(acc.get("999123"), "TIMEOUT" if allowed else None, (label, acc, p.stdout[-300:]))
                    inp = drv.load_out(out)
                    a = inp[aid][0]
                    self.assertEqual(drv.classify_attempt(a["receipt"], a["run_record"], spec, accounting=acc)["class"],
                                     drv.CLASS_TECH_RESOURCE if allowed else drv.CLASS_TECH_TOOL, label)
                    rc2, _line = _v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", aid)
                    self.assertEqual(rc2, 0 if allowed else 2, label)
            with self.subTest("the replaced state is kept apart, never read as the current one"):
                kept = [p for p in out.iterdir() if p.is_file() and p.name != drv.ACCOUNTING_NAME
                        and "999123 TIMEOUT" in p.read_text(encoding="utf-8")]
                self.assertEqual(len(kept), 1, [p.name for p in out.iterdir()])
                self.assertEqual(drv.load_accounting(out).get("999123"), None)
            with self.subTest("no half-written round is left behind"):
                self.assertEqual([p.name for p in out.iterdir() if "new" in p.name], [])
                self.assertEqual([p.name for p in out.iterdir() if p.name.startswith(".job_accounting_round")], [])
                self.assertEqual([p.name for p in run.iterdir() if p.name.startswith((".s3r3_sacct_out", ".s3r3_squeue_err", ".s3r3_call"))], [])
            with self.subTest("a round that cannot take the file's name: the older state is set aside, no permission"):
                self._sacct(fake, "TIMEOUT|")
                fake.set("jrc", "1")
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(drv.load_accounting(out).get("999123"), "TIMEOUT")
                self._sacct(fake, "TIMEOUT2|")
                _mkexe(fake.bin / "mv", 'case "$*" in *job_accounting_round*) exit 1 ;; esac\nexec /bin/mv "$@"\n')
                self.assertEqual(_rsh(env, "status").returncode, 0)
                (fake.bin / "mv").unlink()
                self.assertEqual(drv.load_accounting(out), {})
                self.assertEqual(_v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", aid)[0], 2)
            self.assertEqual(fake.calls(), 0)

    def test_130_every_recorded_job_is_asked_and_the_rerun_asks_first(self) -> None:
        """The first job and a rerun job are asked in one round: a job without a confirmed state loses its line while
        the other keeps its own; two status calls at the same time (watch and by hand) do not mix their answers.  The
        runner's rerun and rerun-env ask the queue and the accounting themselves before the evaluator: a TIMEOUT stored
        earlier does not stand for a job that now runs again (requeued)."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        go = ("rerun", "--arm", aid, "--confirm-first-author-go", "--confirm-dft-notified")
        with tempfile.TemporaryDirectory() as td:
            fake, run, out, env = self._folder(drv, Path(td), reruns=(("rerun_X_attempt_2.jobid", "999555"),))
            with self.subTest("both jobs confirmed, then one of them unknown"):
                _mkexe(fake.bin / "sacct", 'case "$*" in *999555*) echo "COMPLETED|" ;; *) echo "TIMEOUT|" ;; esac\n')
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(drv.load_accounting(out), {"999123": "TIMEOUT", "999555": "COMPLETED"})
                _mkexe(fake.bin / "sacct", 'case "$*" in *999555*) echo "COMPLETED|" ;; *) exit 1 ;; esac\n')
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(drv.load_accounting(out), {"999555": "COMPLETED"})
            with self.subTest("a second status call while the first one asks for the second job"):
                once = Path(td) / "inner_done"
                _mkexe(fake.bin / "sacct", 'case "$*" in *999555*)\n'
                       f'  if [ -e "{once}" ]; then :; else touch "{once}"; bash "{RUNNER}" status > /dev/null; fi\n'
                       '  echo "COMPLETED|" ;;\n*) echo "TIMEOUT|" ;; esac\n')
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertTrue(once.exists())
                self.assertEqual(drv.load_accounting(out), {"999123": "TIMEOUT", "999555": "COMPLETED"})
        with tempfile.TemporaryDirectory() as td:
            fake, run, out, env = self._folder(drv, Path(td))
            self._sacct(fake, "TIMEOUT|")
            self.assertEqual(_rsh(env, "status").returncode, 0)
            self.assertEqual(drv.load_accounting(out), {"999123": "TIMEOUT"})
            fake.set("jrc", "0")
            fake.set("state", "RUNNING")
            with self.subTest("the job runs again since the last status: the rerun is refused, nothing submitted"):
                p = _rsh(env, *go)
                self.assertEqual((p.returncode, fake.calls()), (2, 0), p.stdout[-600:])
                self.assertIn("evaluator refused the rerun", p.stdout)
                self.assertIn("STATUS state=RUNNING", p.stdout, "what the queue answered just now is shown")
            fake.set("jrc", "1")
            with self.subTest("control: the accounting confirms TIMEOUT now: one rerun submitted"):
                p = _rsh(env, *go)
                self.assertEqual((p.returncode, fake.calls()), (0, 1), p.stdout[-600:])
        genv = ("rerun-env", "--reason", "synthetic_change", "--confirm-first-author-go", "--confirm-dft-notified",
                "--confirm-env-change")
        with tempfile.TemporaryDirectory() as td:
            fake, run, out, env = self._folder(drv, Path(td))
            shutil.rmtree(out)
            _v2_write(drv, out, {t: [{"attempt": 1, "receipt": None, "run_record": run_record(
                drv, t, env=_V2_OLD_ENV, cause="STARTED", job_id="999123")}] for t in TAGS})
            self._sacct(fake, "TIMEOUT|")
            self.assertEqual(_rsh(env, "status").returncode, 0)
            fake.set("jrc", "0")
            fake.set("state", "RUNNING")
            with self.subTest("the nine-arm change: the same job runs again: refused, nothing submitted"):
                p = _rsh(env, *genv)
                self.assertEqual((p.returncode, fake.calls()), (2, 0), p.stdout[-600:])
                self.assertIn("evaluator refused the environment change", p.stdout)
                self.assertIn("STATUS state=RUNNING", p.stdout)
            fake.set("jrc", "1")
            with self.subTest("control: the nine-arm change with TIMEOUT confirmed now: one job submitted"):
                p = _rsh(env, *genv)
                self.assertEqual((p.returncode, fake.calls()), (0, 1), p.stdout[-600:])

    def test_131_the_state_a_permission_was_given_on_stays_with_that_attempt(self) -> None:
        """An allowed rerun is judged on the state its --run guard read (kept with attempt 2 when it starts): a later
        round without that job (accounting down, record purged) changes no verdict of finished work - but it gives no
        new permission, neither to that arm nor to another arm of the same job."""
        drv = _drv()
        vals = s202_values()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        cur = drv.env_record()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            suite = {t: [_v2_att(drv, t, 1, vals=vals, env=cur)] for t in TAGS}
            for t in ("R8", "R9"):
                suite[t] = [{"attempt": 1, "receipt": None,
                             "run_record": run_record(drv, t, env=cur, cause="STARTED", job_id=_V27_JOB)}]
            _v2_write(drv, out, suite)
            acc = out / drv.ACCOUNTING_NAME
            acc.write_text(f"{_V27_JOB} TIMEOUT\n", encoding="utf-8")
            with _v27_arm(drv, job="900002"):
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", ids["R9"]])
            self.assertEqual(rc, 0)
            self.assertEqual(drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids["R9"]]["class"],
                             drv.CLASS_OK)
            for label, text in (("a later round without the job", ""), ("the job shown as COMPLETED", f"{_V27_JOB} COMPLETED\n")):
                acc.write_text(text, encoding="utf-8")
                inp, a = drv.load_out(out), drv.load_accounting(out)
                per = drv.resolve_suite(inp, accounting=a)["per_arm"]
                with self.subTest(f"{label}: the finished rerun keeps its judgment"):
                    self.assertEqual(per[ids["R9"]]["class"], drv.CLASS_OK, per[ids["R9"]].get("tech_reasons"))
                with self.subTest(f"{label}: no permission for the other arm of that job"):
                    self.assertEqual(per[ids["R8"]]["class"], drv.CLASS_TECH_TOOL, per[ids["R8"]].get("tech_reasons"))
                    self.assertIs(drv.rerun_allowed(inp, ids["R8"], accounting=a)["allowed"], False)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            suite = {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS}
            suite["R9"] = [{"attempt": 1, "receipt": None,
                            "run_record": run_record(drv, "R9", env=_V2_OLD_ENV, cause="STARTED", job_id=_V27_JOB)}]
            _v2_write(drv, out, suite)
            acc = out / drv.ACCOUNTING_NAME
            acc.write_text(f"{_V27_JOB} TIMEOUT\n", encoding="utf-8")
            with _v27_arm(drv, job="900002"), mock.patch.object(drv, "env_record", lambda: copy.deepcopy(_V2_NEW_ENV)):
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", "all",
                               "--env-change-reason", "synthetic_change"])
            self.assertEqual(rc, 0)
            for label, text in (("as the guard read it", None), ("a later round without the job", "")):
                if text is not None:
                    acc.write_text(text, encoding="utf-8")
                with self.subTest(f"the nine-arm change of a first run cut by the wall time, {label}: PASS"):
                    ev = drv.evaluate_r3(drv.load_out(out), accounting=drv.load_accounting(out))
                    self.assertEqual(ev["verdict"], drv.VERDICT_PASS, ev.get("environment_change"))


class _DropOnce(list):
    """A sample list whose first append from now on raises MemoryError once (Codex dwell.py)."""

    def append(self, x):
        if not hasattr(self, "did"):
            self.did = True
            raise MemoryError("one append")
        super().append(x)


class TestR3V27DwellSamples(unittest.TestCase):
    """A · R3V6C-P108: a lost DWELL sample never moves the second-half window of P_dwell."""

    def test_132_a_lost_dwell_sample_is_resource_wherever_it_falls(self) -> None:
        """Codex dwell.py on a shorter smoke run (12c, s202, 30 PINCH and 20 DWELL steps; not an arm): one MemoryError
        when the observer stores DWELL sample 1 · 10 (first half) or 11 · 20 (second half).  v2.6 took the window by
        list position, so a first-half loss moved it by one step (observed P_dwell off, TECH-tool) and a second-half
        loss was TECH-resource.  Expected: the same class for the four; a first-half loss leaves the observed mean equal
        to the kernel's to the bit, and the comparison itself still stands (no exemption for a first-half loss)."""
        drv = _drv()
        dt = cm.dt_cfl(12)
        phases = [("PINCH", 30, dt, 0.0, -cm.V_B), ("DWELL", 20, dt, 0.0, 0.0), ("RELEASE", 2, dt, 0.0, cm.V_B),
                  ("HOLD_FREE", 2, dt, 0.0, 0.0)]
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
        engine = cm.load_engine(REPO)
        out: dict = {}
        for k in (0, 1, 10, 11, 20):
            def drop(o, k=k, **kw):
                if kw["phase"] == "DWELL" and kw["phase_step"] == k:
                    o.dwell_ps = _DropOnce(o.dwell_ps)
            rec = drv.run_smoke(engine, cells=12, seed=202, phases=phases, y_blade0=float(gm["y_top0"]), y_b_end_snap=None,
                                test_hook=drop)
            res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
            out[k] = (rec, res)
        with self.subTest("control: no loss"):
            rec, res = out[0]
            self.assertEqual((res["class"], rec["observer"]["memory_errors"]), (drv.CLASS_OK, 0), res["tech_reasons"])
            self.assertGreater(rec["core_result_raw"]["P_dwell"], 0.0)
            self.assertEqual(sum(rec["observer"]["dwell_series"]["n"]), 20)
        for k in (1, 10, 11, 20):
            rec, res = out[k]
            with self.subTest(f"DWELL sample {k} lost"):
                self.assertEqual(rec["observer"]["memory_errors"], 1)
                self.assertEqual([(e["phase"], e["phase_step"]) for e in rec["observer"]["extra_call_failures"]], [("DWELL", k)])
                self.assertEqual((res["class"], drv.resolve_arm([res]).get("next_action")),
                                 (drv.CLASS_TECH_RESOURCE, "RERUN_ONCE"), res["tech_reasons"])
                self.assertEqual(sum(rec["observer"]["dwell_series"].get("n", [])), 19 if k == 20 else 0,
                                 "no series with samples in another sample's time bin (none moves when the last is lost)")
                if k <= 10:
                    self.assertEqual(rec["observer"]["loads_observed"]["P_dwell"].hex(),
                                     rec["core_result_raw"]["P_dwell"].hex())
                    self.assertIs(drv.crosscheck(rec)["P_dwell_bit_equal"], True)
        with self.subTest("a first-half loss beside an independent difference stays TECH-tool"):
            rec = copy.deepcopy(out[1][0])
            rec["observer"]["loads_observed"]["P_dwell"] = math.nextafter(rec["observer"]["loads_observed"]["P_dwell"], 1.0)
            res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
            self.assertEqual(res["class"], drv.CLASS_TECH_TOOL, res["tech_reasons"])
            self.assertIn("CROSSCHECK:P_dwell_bit_equal", res["tech_reasons_tool"])


class TestR3V27WriteBinding(unittest.TestCase):
    """B: the worker notes the sha256 of each record's bytes before the record lands; a record on disk that is not the
    noted one is independent record damage (L350 '해시 어긋남' = TECH-tool, never a resource rerun) in every path."""

    def _stopped(self, drv, out: Path, root: Path, tags, label: str) -> None:
        """Every path of a set whose records of `tags` were edited after the write."""
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        rc, txt = _v27_cli(drv, "--evaluate-only", "--out", str(out))
        ev = json.loads(txt)
        self.assertEqual((rc, ev["verdict"]), (0, drv.VERDICT_TECH), label)
        self.assertNotIn("gates", ev, label)
        for t in tags:
            self.assertEqual(ev["arms"][ids[t]]["class"], drv.CLASS_TECH_TOOL, (label, t))
            self.assertTrue(any(str(r).startswith("RECORD_HASH_MISMATCH:") for r in ev["arms"][ids[t]]["reasons"]),
                            (label, t, ev["arms"][ids[t]]["reasons"]))
            self.assertEqual(_v27_cli(drv, "--rerun-check", "--arm", ids[t], "--out", str(out))[0], 2, (label, "single arm"))
        summ = drv.make_summary(out, wall_s=0)
        self.assertEqual(summ["verdict"], drv.VERDICT_TECH, label)
        rc, txt = _v27_cli(drv, "--verify-out", "--out", str(out))
        self.assertEqual(rc, 2, label)
        self.assertIn("RECORD_HASH_MISMATCH", txt, label)
        kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": []}
        rc, line = drv.make_bundle(dest=root / "full.tgz", partial=False, **kw)
        self.assertEqual(rc, 2, (label, line))
        self.assertFalse((root / "full.tgz").exists(), label)
        rc, line = drv.make_bundle(dest=root / "part.tgz", partial=True, **kw)
        self.assertEqual(rc, 0, (label, line))
        back = root / "back"
        with tarfile.open(root / "part.tgz", "r:gz") as tf:
            tf.extractall(back, filter="data")
        rc, txt = _v27_cli(drv, "--evaluate-only", "--out", str(back))
        again = json.loads(txt)
        self.assertEqual((again["verdict"], {t: again["arms"][ids[t]]["class"] for t in tags}),
                         (drv.VERDICT_TECH, {t: drv.CLASS_TECH_TOOL for t in tags}), (label, "restored"))
        self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(back))[0], 2, (label, "restored"))
        shutil.rmtree(back)
        (root / "part.tgz").unlink()

    def test_133_the_nine_edited_records_stop(self) -> None:
        """The nine counterexamples of the two windows, each written by the tool's writer, then edited on disk, then
        evaluated: v2.6 gave PASS (or a deterministic FAIL) with --verify-out rc 0.  Expected: the edited arms TECH-tool
        and 3B0_R3_TECH_HOLD; the first case of each finding goes through every path (single arm, full set,
        --evaluate-only, --verify-out, formal and partial bundle, the restored archive); no text of an edited record
        reaches the TECH summary."""
        drv = _drv()
        done: set = set()
        cases = _v27_nine(drv)
        self.assertEqual(sorted({c[0] for c in cases}), sorted(_V27_NINE_IDS))
        for fid, label, suite, edits, _v26 in cases:
            with self.subTest(f"{fid}: {label}"):
                with tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    out = root / "out"
                    _v2_write(drv, out, suite)
                    before = drv.make_summary(out, wall_s=0)
                    self.assertFalse(any("RECORD_HASH" in str(r) for a in before["arms"].values() for r in a.get("reasons") or []))
                    _v27_apply(drv, out, edits)
                    tags = sorted({t for t, _a, _e in edits})
                    if fid not in done:
                        done.add(fid)
                        rc, _txt = _v27_cli(drv, "--verify-out", "--out", str(out))
                        self.assertEqual(rc, 2, "the summary written before the edit is not verified after it")
                        self._stopped(drv, out, root, tags, label)
                        continue
                    summ = drv.make_summary(out, wall_s=0)
                    ids = [drv.spec_by_tag()[t]["arm_id"] for t in tags]
                    self.assertEqual((summ["verdict"], {summ["arms"][i]["class"] for i in ids}),
                                     (drv.VERDICT_TECH, {drv.CLASS_TECH_TOOL}), (label, summ.get("reasons")))
                    self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 2, label)
                    if fid == "R3V6A-P102":
                        self.assertFalse([r for i in ids for r in summ["arms"][i]["reasons"] if str(r).startswith("EXCEPTION:")],
                                         (label, [summ["arms"][i]["reasons"] for i in ids]))
        self.assertEqual(sorted(done), sorted(_V27_NINE_IDS))

    def test_134_any_changed_byte_a_removed_record_or_hash_stops(self) -> None:
        """Both directions around the hash file.  Edited: another text of the same content, one changed byte in the run
        record, the P2 forms of the verdicts (a post-loop exception without calls, observer counts over any limit), a
        removed record, a removed attempt folder, the run record put back to its first (STARTED) text after the attempt
        was closed.  The hash itself missing beside a record, or a hash file of another form = a gap no interruption
        leaves (the hash is always noted before the record lands): TECH-tool.  Untouched: PASS."""
        drv = _drv()
        vals = s202_values()
        r7 = drv.spec_by_tag()["R7"]["arm_id"]
        bug = {"type": "ZeroDivisionError", "message": "x", "first_repo_module": "scripts/coating_mpm_stage3b_r2.py",
               "first_repo_line": 593, "first_repo_function": "_verify_locked_upstream_hashes", "timing": "POST_LOOP",
               "phase": None, "phase_step": None, "steps_done": None, "locked_core": True, "python_cause_type": None,
               "wrapped_cause": None, "derived_from_nonfinite": True}

        def post_loop(o):
            o.update(core_result_raw=None, status="EXCEPTION:ZeroDivisionError", exception=bug, pinch_dwell_completed=False,
                     steps_done=None, sim_time=None, elapsed_s=None, ms_per_step=None,
                     nonfinite_records=[nf("u_el_release_start_per_disk[0]")])

        def reformat(at):
            p = at / drv.RECEIPT_NAME
            p.write_text(json.dumps(json.loads(p.read_text(encoding="utf-8"))), encoding="utf-8")

        def one_byte(at):
            _v27_edit(at / drv.RUN_RECORD_NAME, lambda o: o.update(job_id="900009"))

        def started_again(at):
            _v27_edit(at / drv.RUN_RECORD_NAME, lambda o: o.update(cause="STARTED", exception=None))

        def both(at):
            _v27_edit(at / drv.RECEIPT_NAME, post_loop)
            _v27_edit(at / drv.RUN_RECORD_NAME, lambda o: o.update(cause="EXCEPTION", exception=bug))

        def wild_counts(at):
            _v27_edit(at / drv.RECEIPT_NAME, lambda o: o["observer"].update(extra_observation_calls=999999))

        def hash_file(act):
            def f(at):
                if _v27_hashes(at).is_file():   # absent on a tool without write-time hashes (the tests-first red run)
                    act(_v27_hashes(at))
            return f
        cases = (("the receipt's text rewritten, content unchanged", reformat, "RECORD_HASH_MISMATCH:arm_receipt.json"),
                 ("one field of the run record", one_byte, "RECORD_HASH_MISMATCH:run_record.json"),
                 ("the run record put back to STARTED", started_again, "RECORD_HASH_MISMATCH:run_record.json"),
                 ("R3V6A-P201: a post-loop exception without calls", both, "RECORD_HASH_MISMATCH:arm_receipt.json"),
                 ("R3V6A-P202: observer counts over any limit", wild_counts, "RECORD_HASH_MISMATCH:arm_receipt.json"),
                 ("the receipt removed", lambda at: (at / drv.RECEIPT_NAME).unlink(), "RECORD_MISSING_AFTER_WRITE:arm_receipt.json"),
                 ("the attempt folder removed", shutil.rmtree, "RECORD_MISSING_AFTER_WRITE:arm_receipt.json"),
                 ("the hash file removed", hash_file(Path.unlink), "RECORD_HASH_ABSENT:arm_receipt.json"),
                 ("the hash file cut", hash_file(lambda p: p.write_text("{", encoding="utf-8")), "RECORD_HASHES_INVALID"),
                 ("the hash file's label changed", hash_file(lambda p: _v27_edit(p, lambda o: o.update(physics_result=0))),
                  "RECORD_HASHES_INVALID"),
                 ("the last hash removed from its file", hash_file(lambda p: _v27_edit(p, lambda o: o["writes"].pop())),
                  "RECORD_HASH_MISMATCH:run_record.json"),
                 ("the receipt's hash removed from its file", hash_file(lambda p: _v27_edit(p, lambda o: o.update(
                     writes=[w for w in o["writes"] if w["file"] != drv.RECEIPT_NAME]))), "RECORD_HASH_ABSENT:arm_receipt.json"))
        with tempfile.TemporaryDirectory() as td:
            base = Path(td) / "base"
            with _v27_arm(drv):
                rc = drv.main(["--run", "--out", str(base), "--workers", "1", "--arms", "all"])
            self.assertEqual(rc, 0)
            with self.subTest("control: nine arms as the worker wrote them = PASS, every attempt closed"):
                summ = json.loads((base / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertEqual(summ["verdict"], drv.VERDICT_PASS, summ.get("reasons"))
                self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(base))[0], 0)
                for sp in drv.arm_specs():
                    p = _v27_hashes(base / sp["arm_id"] / "attempt_1")
                    self.assertTrue(p.is_file(), _V27_GONE)
                    log = json.loads(p.read_text(encoding="utf-8"))
                    self.assertIs(log["closed"], True)
                    self.assertEqual([w["file"] for w in log["writes"]], ["run_record.json", "arm_receipt.json", "run_record.json"])
                    for name in _V27_FILES:
                        self.assertEqual([w["sha256"] for w in log["writes"] if w["file"] == name][-1],
                                         _sha256(base / sp["arm_id"] / "attempt_1" / name))
            for i, (label, act, code) in enumerate(cases):
                with self.subTest(label):
                    out = Path(td) / f"case{i}"
                    shutil.copytree(base, out)
                    act(out / r7 / "attempt_1")
                    inp = drv.load_out(out)
                    fin = drv.resolve_suite(inp)["per_arm"][r7]
                    self.assertEqual(fin["class"], drv.CLASS_TECH_TOOL, (label, fin.get("tech_reasons")))
                    self.assertIn(code, fin["tech_reasons"], label)
                    self.assertIs(drv.rerun_allowed(inp, r7)["allowed"], False, label)
                    self.assertEqual(drv.make_summary(out, wall_s=0)["verdict"], drv.VERDICT_TECH, label)
                    self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 2, label)
            with self.subTest("a receipt that cannot be read: a structured TECH, no traceback"):
                real_read = Path.read_bytes
                bad = base / r7 / "attempt_1" / drv.RECEIPT_NAME

                def read(p):
                    if p == bad:
                        raise PermissionError(13, "synthetic")
                    return real_read(p)
                with mock.patch.object(Path, "read_bytes", read):
                    fin = drv.resolve_suite(drv.load_out(base))["per_arm"][r7]
                self.assertEqual(fin["class"], drv.CLASS_TECH_TOOL, fin.get("tech_reasons"))
            with self.subTest("the worker cut while its last record landed, then the landed receipt removed"):
                out = Path(td) / "cut"
                spec = drv.spec_by_tag()["R7"]

                def last_rename(k):
                    def work():
                        with _v27_arm(drv), mock.patch.object(os, "replace", _v27_at_replace(k, "before", lambda: os._exit(9))):
                            drv._run_one_worker((spec, str(out), 1, None))
                    return _v27_child(work)
                k = 1
                while last_rename(k) == 9:   # the last cut that still leaves the start record beside the receipt
                    st = _v27_state(drv, out, "R7", {_V27_JOB: "TIMEOUT"})
                    note = _v27_hashes(out / r7 / "attempt_1")
                    if st["receipt"]:
                        self.assertTrue(note.is_file(), _V27_GONE)
                    if st["receipt"] and st["cause"] == "STARTED" and \
                            '"run_record.json"' in "".join(note.read_text(encoding="utf-8").split("arm_receipt.json")[1:]):
                        break
                    shutil.rmtree(out)
                    k += 1
                self.assertEqual(st["cls"], drv.CLASS_OK, st)
                (out / r7 / "attempt_1" / drv.RECEIPT_NAME).unlink()
                st = _v27_state(drv, out, "R7", {_V27_JOB: "TIMEOUT"})
                self.assertEqual((st["cls"], st["rerun"]), (drv.CLASS_TECH_TOOL, False), st)
            with self.subTest("an edited older-pin attempt is named by --verify-out and opens no run in a new pin"):
                out = Path(td) / "older"
                shutil.copytree(base, out)
                _v27_edit(out / r7 / "attempt_1" / drv.RECEIPT_NAME, lambda o: o.update(physics_result=True))
                inp = drv.load_out(out)
                self.assertIs(drv.rerun_allowed(inp, r7, pin="f" * 64)["allowed"], False)
                att = _v2_att(drv, "R7", 2, vals=vals, env=drv.env_record())
                _make_old_pin(drv, att["receipt"], att["run_record"])   # another pin than attempt 1's
                _v2_write(drv, out, {"R7": [att]})
                fin = drv.resolve_suite(drv.load_out(out))["per_arm"][r7]
                self.assertEqual(fin["class"], drv.CLASS_TECH_TOOL, fin.get("tech_reasons"))
                drv.make_summary(out, wall_s=0)
                rc, txt = _v27_cli(drv, "--verify-out", "--out", str(out))
                self.assertEqual(rc, 2)
                self.assertIn(f"{r7}:attempt_1:RECORD_HASH_MISMATCH:arm_receipt.json", txt)


class TestR3V27HonestCuts(unittest.TestCase):
    """B, the other direction: an interruption of the writing never makes a finished arm TECH-tool."""

    def test_135_a_worker_stopped_at_any_write_boundary(self) -> None:
        """The real worker, cut dead (os._exit in a forked child) before and after every atomic rename it makes.  A
        receipt on disk = the arm is judged by it (also when the run record still says STARTED: v2.6 read RUN_RECORD_
        RECEIPT_CONTRADICTION = TECH-tool).  No receipt, the start recorded - also with the receipt's hash already noted:
        the registration's rule for an unfinished record (L346: the run record and the accounting decide) = TECH-resource
        with a resource state, unresolved without one; the hash check adds no reason of its own.  Neither record (cut
        before the start was recorded, nothing computed): L342 '출처 불명' = TECH-tool, as before."""
        drv = _drv()
        spec = drv.spec_by_tag()["R4"]
        seen: set = set()
        cuts = 0
        for k in range(1, 40):
            ended = False
            for when in ("before", "after"):
                with tempfile.TemporaryDirectory() as td:
                    out, mark = Path(td) / "out", Path(td) / "returned"

                    def work():
                        with _v27_arm(drv, returned=mark), \
                                mock.patch.object(os, "replace", _v27_at_replace(k, when, lambda: os._exit(9))):
                            drv._run_one_worker((spec, str(out), 1, None))
                    code = _v27_child(work)
                    self.assertIn(code, (0, 9), "the worker itself failed")
                    st = _v27_state(drv, out, "R4", {_V27_JOB: "TIMEOUT"})
                    bare = _v27_state(drv, out, "R4")
                    label = f"rename {k} {when} -> {st}"
                    with self.subTest(label):
                        if st["receipt"]:
                            seen.add("receipt")
                            self.assertEqual((st["cls"], bare["cls"]), (drv.CLASS_OK, drv.CLASS_OK), (label, bare["reasons"]))
                        elif st["cause"] is not None:
                            seen.add("ending" if mark.is_file() else "running")
                            self.assertEqual((st["cls"], st["next"], st["rerun"]), (drv.CLASS_TECH_RESOURCE, "RERUN_ONCE", True), label)
                            self.assertEqual(bare["reasons"], ["NO_RECEIPT_STARTED_UNRESOLVED"], label)
                            note = _v27_hashes(out / spec["arm_id"] / "attempt_1")
                            if note.is_file() and "arm_receipt.json" in note.read_text(encoding="utf-8"):
                                seen.add("receipt noted, not landed")
                        else:
                            seen.add("nothing")
                            self.assertFalse(mark.is_file(), "nothing computed is lost")
                            self.assertEqual(st["cls"], drv.CLASS_TECH_TOOL)
                    cuts += code == 9
                    ended = ended or code == 0
            if ended:
                break
        self.assertGreaterEqual(cuts, 6)
        with self.subTest("control: a start record that was written after the receipt contradicts it (no cut leaves that)"):
            with tempfile.TemporaryDirectory() as td:
                at = Path(td) / spec["arm_id"] / "attempt_1"
                at.mkdir(parents=True)
                _tool_write(drv, at, [(drv.RECEIPT_NAME, make_receipt(drv, "R4", vals=s202_values()["R4"])),
                                      (drv.RUN_RECORD_NAME, run_record(drv, "R4", cause="STARTED", job_id=_V27_JOB))])
                st = _v27_state(drv, Path(td), "R4", {_V27_JOB: "TIMEOUT"})
                self.assertEqual((st["cls"], st["reasons"]), (drv.CLASS_TECH_TOOL, ["RUN_RECORD_RECEIPT_CONTRADICTION"]))
        with self.subTest("control: another cause than the start before a complete receipt contradicts it too"):
            with tempfile.TemporaryDirectory() as td:
                at = Path(td) / spec["arm_id"] / "attempt_1"
                at.mkdir(parents=True)
                _tool_write(drv, at, [(drv.RUN_RECORD_NAME, run_record(drv, "R4", cause="TIME_LIMIT", job_id=_V27_JOB)),
                                      (drv.RECEIPT_NAME, make_receipt(drv, "R4", vals=s202_values()["R4"]))])
                st = _v27_state(drv, Path(td), "R4")
                self.assertEqual((st["cls"], st["reasons"]), (drv.CLASS_TECH_TOOL, ["RUN_RECORD_RECEIPT_CONTRADICTION"]))
        with self.subTest("nine arms, R4's worker cut right after its receipt landed: PASS through every path, the cut named"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = root / "out"
                receipt = str(out / spec["arm_id"] / "attempt_1" / drv.RECEIPT_NAME)

                def work():
                    real = os.replace

                    def rep(a, b, *x, **y):
                        real(a, b, *x, **y)
                        if str(b) == receipt:
                            os._exit(9)
                    with _v27_arm(drv), mock.patch.object(os, "replace", rep):
                        drv._run_one_worker((spec, str(out), 1, None))
                self.assertEqual(_v27_child(work), 9)
                rest = ",".join(sp["arm_id"] for sp in drv.arm_specs() if sp["tag"] != "R4")
                (out / drv.ACCOUNTING_NAME).write_text(f"{_V27_JOB} TIMEOUT\n", encoding="utf-8")   # v2.8: first runs made later
                with _v27_arm(drv):
                    self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", rest]), 0)
                summ = json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertEqual(summ["verdict"], drv.VERDICT_PASS, summ.get("arms", {}).get(spec["arm_id"]))
                self.assertEqual([a for a, e in summ["arms"].items() if e.get("record_note")], [spec["arm_id"]])
                self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 0)
                rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=False, extra_paths=[], deny_tokens=[])
                self.assertEqual(rc, 0, line)
        with self.subTest("every kind of state was reached"):
            self.assertLessEqual({"receipt", "running", "ending", "nothing", "receipt noted, not landed"}, seen, sorted(seen))

    def test_136_a_full_disk_and_a_memory_error_while_writing(self) -> None:
        """The receipt cannot be written: MemoryError = TECH-resource wherever it occurs (L343 · L346), and a write
        refused by the file system (here the kernel's file size limit, and a disk with no byte left) = TECH-resource
        too - the arm once more, never a tool fault.  When the receipt landed and only the run record's ending cannot
        be written, the arm is judged by its receipt.  The worker always comes to its end (the other arms and the summary
        go on) and leaves no partial record under a record's name."""
        import errno
        import resource   # Unix only, as the cluster
        drv = _drv()
        spec = drv.spec_by_tag()["R4"]
        real_dumps = json.dumps

        def no_memory(schema):
            def dumps(obj, *a, **k):
                if isinstance(obj, dict) and obj.get("schema") == schema and obj.get("cause") != "STARTED":
                    raise MemoryError("synthetic")
                return real_dumps(obj, *a, **k)
            return dumps

        def run(td, patches):
            out, mark = Path(td) / "out", Path(td) / "returned"

            def work():
                with _v27_arm(drv, returned=mark):
                    with contextlib.ExitStack() as st:
                        for p in patches(out):
                            st.enter_context(p)
                        drv._run_one_worker((spec, str(out), 1, None))
            code = _v27_child(work)
            self.assertTrue(mark.is_file())
            left = [p.name for p in out.rglob("*") if p.is_file() and p.name.startswith(".") and "tmp" in p.name]
            return code, _v27_state(drv, out, "R4"), left

        def small_files(out):
            real = drv.run_r3_arm

            def arm(*a, **k):
                rec = real(*a, **k)
                resource.setrlimit(resource.RLIMIT_FSIZE, (8192, resource.getrlimit(resource.RLIMIT_FSIZE)[1]))
                return rec
            return [mock.patch.object(drv, "run_r3_arm", arm)]
        for label, patches, cls in (
                ("MemoryError while the receipt is put into text", lambda _o: [mock.patch.object(json, "dumps", no_memory(drv.RECEIPT_SCHEMA))],
                 drv.CLASS_TECH_RESOURCE),
                ("MemoryError while the run record's ending is put into text",
                 lambda _o: [mock.patch.object(json, "dumps", no_memory(drv.RUN_RECORD_SCHEMA))], drv.CLASS_OK),
                ("the file system refuses the receipt (file size limit)", small_files, drv.CLASS_TECH_RESOURCE)):
            with self.subTest(label):
                with tempfile.TemporaryDirectory() as td:
                    code, st, left = run(td, patches)
                    self.assertEqual((st["cls"], st["rerun"]), (cls, cls == drv.CLASS_TECH_RESOURCE), (label, code, st))
                    self.assertEqual((code, left), (0, []), (label, "the worker must come to its end"))
        with self.subTest("a storage error reported after the receipt took its name is no lost receipt"):
            def late_error(_out):
                real = os.replace

                def rep(a, b, *x, **y):
                    real(a, b, *x, **y)
                    if str(b).endswith(drv.RECEIPT_NAME):
                        raise OSError(errno.EIO, "synthetic")
                return [mock.patch.object(os, "replace", rep)]
            with tempfile.TemporaryDirectory() as td:
                code, st, _left = run(td, late_error)
                self.assertEqual((code, st["cls"], st["cause"]), (0, drv.CLASS_OK, "NORMAL"), st)
        with self.subTest("every file's bytes are on the storage before it takes its name (a node lost in between)"):
            order: list = []
            real_sync, real_replace = os.fsync, os.replace
            with tempfile.TemporaryDirectory() as td, _v27_arm(drv), \
                    mock.patch.object(os, "fsync", lambda fd: (order.append("sync"), real_sync(fd))[1]), \
                    mock.patch.object(os, "replace", lambda a, b, *x, **y: (order.append("name"), real_replace(a, b, *x, **y))[1]):
                drv._run_one_worker((spec, str(Path(td) / "out"), 1, None))
            self.assertEqual(order[::2], ["sync"] * (len(order) // 2), order)
            self.assertEqual(order[1::2], ["name"] * (len(order) // 2), order)
            self.assertGreaterEqual(len(order), 6)
        with self.subTest("a file system that knows no fsync is no storage error; a full disk reported by it is"):
            for no, want in ((errno.EINVAL, (drv.CLASS_OK, "NORMAL")), (errno.ENOSPC, (drv.CLASS_TECH_RESOURCE, "STORAGE"))):
                def sync(_out, no=no):
                    real, big = os.fsync, []

                    def fsync(fd):
                        if no == errno.EINVAL:
                            raise OSError(no, "synthetic")
                        if not big and os.fstat(fd).st_size > 2000 and Path(f"/proc/self/fd/{fd}").resolve().name.startswith(
                                f".{drv.RECEIPT_NAME}"):
                            big.append(1)
                            raise OSError(no, "synthetic")
                        real(fd)
                    return [mock.patch.object(os, "fsync", fsync)]
                with tempfile.TemporaryDirectory() as td:
                    code, st, left = run(td, sync)
                    self.assertEqual((code, (st["cls"], st["cause"]), left), (0, want, []), (errno.errorcode[no], st))
        with self.subTest("the start cannot be recorded: nothing computed, no trace of an attempt, the same attempt starts later"):
            with tempfile.TemporaryDirectory() as td:
                out, mark = Path(td) / "out", Path(td) / "returned"

                def work():
                    resource.setrlimit(resource.RLIMIT_FSIZE, (4096, resource.getrlimit(resource.RLIMIT_FSIZE)[1]))
                    with _v27_arm(drv, returned=mark):
                        return 0 if drv._run_one_worker((spec, str(out), 1, None))[1] == "NOT_STARTED" else 3
                self.assertEqual(_v27_child(work), 0)
                self.assertFalse(mark.is_file())
                self.assertEqual(drv.load_out(out), {spec["arm_id"]: []})
                with _v27_arm(drv):
                    self.assertEqual(drv._run_one_worker((spec, str(out), 1, None))[1], "COMPLETE")
                self.assertEqual(_v27_state(drv, out, "R4")["cls"], drv.CLASS_OK)
        with self.subTest("a disk without a free byte when the arm returns"):
            self.assertTrue(hasattr(drv, "AttemptWriter"), _V27_GONE)
            real_receipts = [p.stat().st_size for p in C0_RETURN.glob("*/diag_receipt.json")]
            self.assertEqual(len(real_receipts), 8)
            self.assertGreater(drv.WRITE_RESERVE_BYTES, 3 * max(real_receipts), "room for a real receipt, not only a synthetic one")

            class Full:
                """A file on a disk whose files under `root` may hold `cap` bytes together."""

                def __init__(self, fh, root, cap):
                    self.fh, self.root, self.cap = fh, root, cap

                def write(self, data):
                    self.fh.flush()
                    used = sum(p.stat().st_size for p in self.root.rglob("*") if p.is_file())
                    if used + len(data) > self.cap[0]:
                        self.fh.write(data[:max(0, self.cap[0] - used)])
                        raise OSError(errno.ENOSPC, "No space left on device")
                    return self.fh.write(data)

                def __enter__(self):
                    return self

                def __exit__(self, *_a):
                    self.fh.close()

                def __getattr__(self, name):
                    return getattr(self.fh, name)

            for label, reserve, cls in (("the space kept for the endings holds the receipt too", None, drv.CLASS_OK),
                                        ("it holds the two small files only", 8192, drv.CLASS_TECH_RESOURCE)):
                with self.subTest(label):
                    with tempfile.TemporaryDirectory() as td:
                        cap = [math.inf]

                        def full(out, cap=cap, reserve=reserve):
                            real = drv.run_r3_arm

                            def arm(*a, **k):
                                rec = real(*a, **k)
                                cap[0] = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
                                return rec
                            ps = [mock.patch.object(drv, "run_r3_arm", arm),
                                  mock.patch.object(drv, "open", lambda p, mode="r", *a, **k: Full(open(p, mode, *a, **k), out, cap)
                                                    if "w" in mode else open(p, mode, *a, **k), create=True)]
                            if reserve is not None:
                                ps.append(mock.patch.object(drv, "WRITE_RESERVE_BYTES", reserve))
                            return ps
                        code, st, left = run(td, full)
                        self.assertEqual((code, st["cls"], left), (0, cls, []), (label, st))
                        if cls == drv.CLASS_TECH_RESOURCE:
                            self.assertEqual((st["cause"], st["rerun"]), ("STORAGE", True), st)

    def test_137_the_scheduler_signal_after_the_arm_returned(self) -> None:
        """SIGTERM (wall time, cancel) comes with a grace time before the kill: from the arm's return on it no longer
        cuts the endings.  The signal is raised by the child process itself (signal.raise_signal) at the arm's return
        and at every rename.  v2.6: a complete receipt beside cause SIGNAL or STARTED = TECH-tool.  While the arm
        computes, the signal still ends it (SIGNAL = TECH-resource), and an idle worker still ends on it."""
        import signal
        drv = _drv()
        spec = drv.spec_by_tag()["R4"]

        class Late(dict):
            """The receipt as the arm function hands it over: the signal arrives at its first reading."""

            def get(self, *a):
                if "late" not in self.__dict__:
                    self.late = True
                    signal.raise_signal(signal.SIGTERM)
                return super().get(*a)

        def late(sp, att):
            return Late(make_receipt(drv, sp["tag"], vals=s202_values()[sp["tag"]], attempt=att))

        def run(make, k=0, when="before"):
            with tempfile.TemporaryDirectory() as td:
                out, mark = Path(td) / "out", Path(td) / "returned"

                def work():
                    raise_it = _v27_at_replace(k, when, lambda: signal.raise_signal(signal.SIGTERM))
                    with _v27_arm(drv, make, returned=mark), mock.patch.object(os, "replace", raise_it):
                        drv._run_one_worker((spec, str(out), 1, None))
                    return 0 if signal.getsignal(signal.SIGTERM) is drv._raise_term else 5
                return _v27_child(work), _v27_state(drv, out, "R4"), mark.is_file()
        with self.subTest("the signal at the arm's return"):
            code, st, back = run(late)
            self.assertTrue(back)
            self.assertEqual((st["cls"], st["cause"]), (drv.CLASS_OK, "NORMAL"), (code, st))
            self.assertEqual(code, 0, "the worker's own handler is back after the endings (a pool stops an idle worker by SIGTERM)")
        with self.subTest("the signal between the receipt's hand-over and the deferral of signals"):
            self.assertTrue(hasattr(drv, "_on_sigterm"), "the tool raises the signal between the records")

            def work_early(out):
                real, first = drv._on_sigterm, [True]

                def on(action):
                    if action is signal.SIG_IGN and first[0]:
                        first[0] = False
                        signal.raise_signal(signal.SIGTERM)   # still the raising handler
                    real(action)
                with _v27_arm(drv), mock.patch.object(drv, "_on_sigterm", on):
                    drv._run_one_worker((spec, str(out), 1, None))
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                code = _v27_child(lambda: work_early(out))
                st = _v27_state(drv, out, "R4")
                self.assertEqual((code, st["cls"], st["cause"]), (0, drv.CLASS_OK, "NORMAL"), st)
        after = 0
        for k in range(1, 40):
            for when in ("before", "after"):
                code, st, back = run(None, k, when)
                if back:
                    after += 1
                    with self.subTest(f"the signal at rename {k} ({when}), the arm had returned"):
                        self.assertEqual((st["cls"], st["cause"], code), (drv.CLASS_OK, "NORMAL", 0), st)
            if back and code == 0 and k > 9:
                break
        self.assertGreaterEqual(after, 4)
        with self.subTest("control: the signal while the arm computes = SIGNAL, TECH-resource"):
            def killed(sp, att):
                signal.raise_signal(signal.SIGTERM)
                raise AssertionError("the handler raises")
            code, st, back = run(killed)
            self.assertEqual((back, st["receipt"], st["cause"], st["cls"], st["rerun"]),
                             (False, False, "SIGNAL", drv.CLASS_TECH_RESOURCE, True), (code, st))
        with self.subTest("a second signal while the stopped arm's endings are written: SIGNAL is still recorded"):
            for k in (4, 5, 6):   # the renames after the start's three
                for when in ("before", "after"):
                    code, st, _back = run(killed, k, when)
                    self.assertEqual((code, st["cause"], st["cls"]), (0, "SIGNAL", drv.CLASS_TECH_RESOURCE), (k, when, st))

    def test_138_parallel_workers_a_finished_set_and_a_rerun(self) -> None:
        """Nine arms over a pool of three worker processes: every attempt has its own hash file and closes; a second
        --run on the finished set is refused before any work and changes no byte; evaluating it again gives the same;
        a rerun of one arm leaves the hash file of its first attempt alone; an attempt folder or a hash file left from
        an earlier run is never written over."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}

        def snap(out):
            return {p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()
                    and p.name != drv.SUMMARY_NAME}

        def limit_r9(sp, att):
            v = s202_values()[sp["tag"]]
            if sp["tag"] != "R9" or att > 1:
                return make_receipt(drv, sp["tag"], vals=v, attempt=att)
            return make_receipt(drv, "R9", vals=v, core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with _v27_arm(drv, limit_r9):   # its pool forks: the stand-in arm is in every worker (v2.9)
                self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "3", "--arms", "all"]), 0)
            one = snap(out)
            with self.subTest("nine attempts, nine closed hash files, one arm stopped by the wall limit"):
                for t in TAGS:
                    p = _v27_hashes(out / ids[t] / "attempt_1")
                    self.assertTrue(p.is_file(), _V27_GONE)
                    self.assertIs(json.loads(p.read_text(encoding="utf-8"))["closed"], True, t)
                per = drv.resolve_suite(drv.load_out(out))["per_arm"]
                self.assertEqual({t: per[ids[t]]["class"] for t in TAGS},
                                 {t: drv.CLASS_TECH_RESOURCE if t == "R9" else drv.CLASS_OK for t in TAGS})
            with self.subTest("--run on the finished set: refused, no byte changed, the same evaluation"):
                with _v27_arm(drv):
                    self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"]), 2)
                    self.assertEqual(drv._run_one_worker((drv.spec_by_tag()["R1"], str(out), 1, None))[1], "REFUSED_EXISTS")
                self.assertEqual(snap(out), one)
                self.assertEqual(drv.make_summary(out, wall_s=0)["verdict"], drv.VERDICT_TECH)
            with self.subTest("the rerun of R9: PASS, the first attempt's files untouched"):
                with _v27_arm(drv, job="900002"):
                    self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", ids["R9"]]), 0)
                two = snap(out)
                self.assertEqual({k: v for k, v in two.items() if k in one}, one)
                summ = json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertEqual(summ["verdict"], drv.VERDICT_PASS, summ.get("reasons"))
                self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 0)
            with self.subTest("a hash file without its attempt folder is not written over"):
                shutil.rmtree(out / ids["R1"] / "attempt_1")
                with _v27_arm(drv):
                    self.assertEqual(drv._run_one_worker((drv.spec_by_tag()["R1"], str(out), 1, None))[1], "REFUSED_EXISTS")


    def test_143_an_error_or_a_signal_at_every_line_of_the_endings(self) -> None:
        """The windows between the renames as well: a MemoryError, then a SIGTERM, at every line of the tool that runs from
        the arm's return to the worker's return (the real worker in a forked child, one line per child).  MemoryError: an
        arm whose receipt landed is judged by it, any other is TECH-resource (recorded as MEMORY, or the start record and
        the accounting) - never a hash fault.  SIGTERM: both records are written, NORMAL."""
        import signal
        drv = _drv()
        spec = drv.spec_by_tag()["R4"]
        read: dict = {}   # one evaluation per distinct content of the arm folder

        def run(n, act):
            with tempfile.TemporaryDirectory() as td:
                out, hit = Path(td) / "out", Path(td) / "hit"

                def work():
                    count = [None]   # None = the arm still computes, or the line was reached

                    def at_line(frame, event, _arg):
                        if event == "line" and count[0] is not None:
                            count[0] += 1
                            if count[0] == n:
                                count[0] = None
                                hit.write_text(frame.f_code.co_name, encoding="utf-8")
                                act()
                        return at_line

                    def arm(sp, att):
                        rec = make_receipt(drv, sp["tag"], vals=s202_values()[sp["tag"]], attempt=att)
                        count[0] = 0
                        return rec
                    with _v27_arm(drv, arm):
                        sys.settrace(lambda frame, _e, _a: at_line if frame.f_code.co_filename == drv.__file__ else None)
                        try:
                            drv._run_one_worker((spec, str(out), 1, None))
                        finally:
                            sys.settrace(None)
                _v27_child(work)
                key = tuple(sorted((p.name, p.read_bytes()) for p in out.rglob("*") if p.is_file() and not p.name.startswith(".")))
                if key not in read:
                    read[key] = _v27_state(drv, out, "R4", {_V27_JOB: "TIMEOUT"})
                return (hit.read_text(encoding="utf-8") if hit.is_file() else None), read[key]

        def no_memory():
            raise MemoryError("synthetic")
        for label, act in (("MemoryError", no_memory), ("SIGTERM", lambda: signal.raise_signal(signal.SIGTERM))):
            seen: set = set()
            for n in range(1, 1000):
                where, st = run(n, act)
                if where is None:
                    break
                seen.add(where)
                want = (drv.CLASS_OK, "NORMAL") if label == "SIGTERM" else \
                    (drv.CLASS_OK if st["receipt"] else drv.CLASS_TECH_RESOURCE, st["cause"])
                with self.subTest(f"{label} at line event {n} ({where})"):
                    self.assertEqual((st["cls"], st["cause"]), want, st)
            with self.subTest(f"{label}: the lines of the writer were reached"):
                self.assertGreater(n, 60)
                self.assertLessEqual({"_run_one_worker", "write", "close", "_note", "_atomic_write_bytes"}, seen)


class TestR3V27Bundle(unittest.TestCase):
    def test_139_the_return_bundle_carries_and_checks_the_hashes(self) -> None:
        """Formal: every attempt's hash file is in the archive, the restored set evaluates and verifies as the source.
        A set with an edited record gets no formal bundle, also when its summary was made after the edit; the partial
        bundle says how many attempts have a fault.  A partial bundle taken while a worker writes its endings holds
        records and hashes that belong together (the restored arm is never a hash fault).  The archive's own files are
        compared with its hash list."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            with _v27_arm(drv):
                self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"]), 0)
            kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": []}
            (out / "job_accounting_history.txt").write_text("2026-12-22T00:00:00Z 900001 TIMEOUT\n", encoding="utf-8")
            with self.subTest("formal bundle: nine hash files, restored = the same PASS"):
                rc, line = drv.make_bundle(dest=root / "full.tgz", partial=False, **kw)
                self.assertEqual(rc, 0, line)
                with tarfile.open(root / "full.tgz", "r:gz") as tf:
                    names = sorted(m.name for m in tf.getmembers() if m.isfile())
                    tf.extractall(root / "back", filter="data")
                self.assertEqual([n for n in names if n.endswith(".record_hashes.json")],
                                 sorted(f"{a}/attempt_1.record_hashes.json" for a in ids.values()), _V27_GONE)
                self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(root / "back"))[0], 0)
                host = json.loads((root / "back" / "env_host.json").read_text(encoding="utf-8"))
                self.assertEqual(host.get("record_hashes"), {"attempts": 9, "closed": 9, "faults": 0})
                self.assertIn("job_accounting_history.txt", names)
            edited = out / ids["R5"] / "attempt_1" / drv.RECEIPT_NAME
            keep = edited.read_bytes()
            _v27_edit(edited, _v27_set(("elapsed_s",), 1.0))
            with self.subTest("an edited record: no formal bundle, before and after a new summary"):
                self.assertEqual(drv.make_bundle(dest=root / "f2.tgz", partial=False, **kw)[0], 2)
                self.assertEqual(drv.make_summary(out, wall_s=0)["verdict"], drv.VERDICT_TECH)
                rc, line = drv.make_bundle(dest=root / "f2.tgz", partial=False, **kw)
                self.assertEqual(rc, 2, line)
                self.assertIn("record", line)
                self.assertFalse((root / "f2.tgz").exists())
            with self.subTest("the partial bundle names the fault"):
                rc, line = drv.make_bundle(dest=root / "p.tgz", partial=True, **kw)
                self.assertEqual(rc, 0, line)
                self.assertIn("record_faults=1", line)
                with tarfile.open(root / "p.tgz", "r:gz") as tf:
                    host = json.loads(tf.extractfile("env_host.json").read())
                self.assertEqual(host["record_hashes"], {"attempts": 9, "closed": 9, "faults": 1})
            edited.write_bytes(keep)
            with self.subTest("control: the original bytes back = PASS and a formal bundle again"):
                self.assertEqual(drv.make_summary(out, wall_s=0)["verdict"], drv.VERDICT_PASS)
                self.assertEqual(drv.make_bundle(dest=root / "f3.tgz", partial=False, **kw)[0], 0)
            with self.subTest("a hash changed on its way into the archive is refused, formal and partial"):
                real = drv.hygiene_scan_dir

                def swap(stage, **k):
                    p = Path(stage) / ids["R5"] / "attempt_1.record_hashes.json"
                    if p.is_file():
                        _v27_edit(p, lambda o: o["writes"][-1].update(sha256="0" * 64))
                    return real(stage, **k)
                with mock.patch.object(drv, "hygiene_scan_dir", swap):
                    self.assertEqual([drv.make_bundle(dest=root / "x.tgz", partial=x, **kw)[0] for x in (False, True)], [2, 2])
                self.assertFalse((root / "x.tgz").exists())
            with self.subTest("a file changed between the hash list and the archive is refused"):
                real_tgz = drv.write_neutral_tgz

                def late(dest, stage, members):
                    _v27_edit(Path(stage) / ids["R5"] / "attempt_1" / drv.RECEIPT_NAME, _v27_set(("elapsed_s",), 2.0))
                    real_tgz(dest, stage, members)
                with mock.patch.object(drv, "write_neutral_tgz", late):
                    self.assertEqual([drv.make_bundle(dest=root / "y.tgz", partial=x, **kw)[0] for x in (False, True)], [2, 2])
        with self.subTest("a partial bundle at every write boundary of a running worker"):
            spec = drv.spec_by_tag()["R4"]
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                got = 0
                for k in range(1, 40):
                    out = root / f"out{k}"
                    seen: list = []
                    with _v27_arm(drv):
                        real_replace = os.replace

                        def rep(a, b, *x, **y):
                            real_replace(a, b, *x, **y)
                            if str(b).startswith(str(out)):
                                seen.append(str(b))
                                if len(seen) == k:
                                    seen.append(drv.make_bundle(out_dir=out, run_dir=root, dest=root / f"at{k}.tgz",
                                                                partial=True, extra_paths=[], deny_tokens=[])[0])
                        with mock.patch.object(os, "replace", rep):
                            drv._run_one_worker((spec, str(out), 1, None))
                    if not (root / f"at{k}.tgz").is_file():
                        break
                    got += 1
                    with tarfile.open(root / f"at{k}.tgz", "r:gz") as tf:
                        tf.extractall(root / f"back{k}", filter="data")
                    at = root / f"back{k}" / spec["arm_id"] / "attempt_1"
                    if not (at / drv.RUN_RECORD_NAME).is_file():
                        continue   # nothing recorded yet
                    fin = drv.resolve_suite(drv.load_out(root / f"back{k}"), accounting={_V27_JOB: "TIMEOUT"})["per_arm"][spec["arm_id"]]
                    self.assertEqual(fin["class"], drv.CLASS_OK if (at / drv.RECEIPT_NAME).is_file() else drv.CLASS_TECH_RESOURCE,
                                     (k, fin.get("tech_reasons")))
                self.assertGreaterEqual(got, 3)
        with self.subTest("a set read while the worker writes its endings between the reader's own reads"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                spec = drv.spec_by_tag()["R4"]
                with _v27_arm(drv):
                    drv._run_one_worker((spec, str(root / "done"), 1, None))
                done, live = root / "done" / spec["arm_id"], root / "live" / spec["arm_id"]
                self.assertTrue(_v27_hashes(done / "attempt_1").is_file(), _V27_GONE)
                (live / "attempt_1").mkdir(parents=True)
                log = json.loads(_v27_hashes(done / "attempt_1").read_text(encoding="utf-8"))
                started = json.loads((done / "attempt_1" / drv.RUN_RECORD_NAME).read_text(encoding="utf-8"))
                started.update(cause="STARTED", exception=None)
                _tool_write(drv, live / "attempt_1", [(drv.RUN_RECORD_NAME, started)])
                self.assertEqual(_sha256(live / "attempt_1" / drv.RUN_RECORD_NAME), log["writes"][0]["sha256"])
                real_read = Path.read_bytes
                hits: list = []

                def read(p):
                    data = real_read(p)
                    if p == _v27_hashes(live / "attempt_1") and not hits:
                        hits.append(1)   # the endings land right after the hash file was read
                        shutil.copytree(done, live, dirs_exist_ok=True)
                    return data
                with mock.patch.object(Path, "read_bytes", read):
                    inp = drv.load_out(root / "live")
                self.assertEqual(hits, [1])
                fin = drv.resolve_suite(inp)["per_arm"][spec["arm_id"]]
                self.assertEqual(fin["class"], drv.CLASS_OK, fin.get("tech_reasons"))


class TestR3V27SummaryAndForms(unittest.TestCase):
    def test_140_a_pin_of_another_form_is_a_structured_hold(self) -> None:
        """R3V6C-P201 (Codex keys.py): the input pin of a second run of the nine-arm change that is a list or a table
        (in a record the writer bound) reached a set: TypeError in make_summary, after the old summary was removed.
        Expected: 3B0_R3_TECH_HOLD with PINS_DIFFER, for a text of another form as before; the permission paths
        answer without an exception."""
        drv = _drv()
        vals = s202_values()
        for pin in ("x", ["x"], {"a": 1}, None, 5):
            with self.subTest(input_pin=pin):
                s = _v26_first_runs(drv, vals, _V2_OLD_ENV)
                for t in TAGS:
                    s[t].append(_v24_new(drv, t, vals=vals))
                s["R1"][1]["receipt"]["input_pin"] = pin
                with tempfile.TemporaryDirectory() as td:
                    out = Path(td)
                    _v2_write(drv, out, s)
                    summ = drv.make_summary(out, wall_s=0)
                    self.assertEqual(summ["verdict"], drv.VERDICT_TECH)
                    self.assertIn("PINS_DIFFER", summ["environment_change"]["errors"])
                    inp = drv.load_out(out)
                    self.assertIs(drv.verify_summary(summ, inp)["pass"], True)
                    self.assertIs(drv.rerun_allowed(inp, drv.spec_by_tag()["R1"]["arm_id"])["allowed"], False)
                    self.assertIs(drv.env_change_allowed_now(inp)["allowed"], False)
        for states, ok in (({}, True), ({_V27_JOB: "TIMEOUT"}, True), (None, False), ([], False), ({_V27_JOB: 5}, False),
                           ({"9x": "TIMEOUT"}, False), ({_V27_JOB: "TIMEOUT OTHER"}, False)):
            with self.subTest(earlier_job_states=states):
                a = _v2_att(drv, "R7", 1, vals=vals)
                a["run_record"]["earlier_job_states"] = states
                res = classify(drv, "R7", a["receipt"], a["run_record"])
                self.assertEqual(res["class"], drv.CLASS_OK if ok else drv.CLASS_TECH_TOOL, res["tech_reasons"])

    def test_141_the_summary_keeps_its_labels_and_the_tool_that_wrote_it(self) -> None:
        """R3V6C-P202 (Codex summary.py; the rest of R3T-P110): a summary is verified type by type (physics_result 0 is
        not false, 1.0 is not 1), carries its three run fields, and its code hashes are the verifying tool's own -
        another driver hash, a missing hash record or a missing label is refused by --verify-out and the formal bundle.
        v2.8 (CA27-07): the formal bundle writes a summary with other code hashes again from the records and goes on.
        The tool hash inside an attempt's receipt is that attempt's (an older pin stays history, never compared here)."""
        drv = _drv()
        vals = s202_values()

        def drop(*path):
            def mut(s):
                node = s
                for k in path[:-1]:
                    node = node[k]
                del node[path[-1]]
            return mut
        cases = (("control: as written", lambda s: None, True),
                 ("physics_result 0", _v27_set(("physics_result",), 0), False),
                 ("stage3_go 0", _v27_set(("stage3_go",), 0), False),
                 ("posthoc_amendment 1", _v27_set(("posthoc_amendment",), 1), False),
                 ("the label another text", _v27_set(("label",), "PRODUCTION"), False),
                 ("physics_result removed", drop("physics_result"), False),
                 ("another driver hash", _v27_set(("code_sha256", "files", DRIVER_REL), "a" * 64), False),
                 ("a frozen file's hash null", _v27_set(("code_sha256", "files", "scripts/coating_mpm_stage3b.py"), None), False),
                 ("frozen_pins_ok false", _v27_set(("code_sha256", "frozen_pins_ok"), False), False),
                 ("code_sha256 removed", drop("code_sha256"), False),
                 ("env removed", drop("env"), False),
                 ("wall_s removed", drop("wall_s"), False),
                 ("an attempt count as a float", lambda s: s["arms"][sorted(s["arms"])[0]].update(attempts=1.0), False))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            _v2_write(drv, out, {t: [_v2_att(drv, t, 1, vals=vals)] for t in TAGS})
            honest = drv.make_summary(out, wall_s=0)
            self.assertEqual(honest["verdict"], drv.VERDICT_PASS)
            for label, mut, want in cases:
                with self.subTest(label):
                    s = copy.deepcopy(honest)
                    mut(s)
                    (out / drv.SUMMARY_NAME).write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    self.assertIs(drv.verify_summary(s, drv.load_out(out))["pass"], want, label)
                    self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 0 if want else 2, label)
                    rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=False, extra_paths=[],
                                               deny_tokens=[])
                    again = label in ("another driver hash", "a frozen file's hash null", "frozen_pins_ok false")
                    self.assertEqual(rc, 0 if want or again else 2, (label, line))
                    (root / "b.tgz").unlink(missing_ok=True)
        with self.subTest("control: an older-pin attempt beside a summary of this tool"):
            old = _v2_att(drv, "R1", 1, vals=vals)
            old["receipt"]["physics_result"] = True
            _make_old_pin(drv, old["receipt"], old["run_record"])
            r = _v24_flow(drv, _v27_suite(drv, {"R1": [old, _v2_att(drv, "R1", 2, vals=vals)]}, vals=vals))
            self.assertEqual((r["verdict"], r["verified"], r["verify_out"][0], r["bundle"][0]), (drv.VERDICT_PASS, True, 0, 0),
                             r["bundle"])

    def test_142_names_read_the_same_on_every_python(self) -> None:
        """R3V6A-P203: every code object this interpreter compiles from a locked file has a name the reader accepts (from
        Python 3.14 on a file with annotations also has __annotate__), on every interpreter that reads the record.
        R3V6C-P301 · R3V6A-P301: a name is ASCII and no keyword - identifier rules of other characters follow the
        interpreter's Unicode tables (U+200C is an identifier character on 3.13 and not on 3.10)."""
        drv = _drv()

        def names(code) -> set:
            out = {code.co_name}
            for c in code.co_consts:
                if hasattr(c, "co_name"):
                    out |= names(c)
            return out
        for rel in sorted(drv.LOCKED_CORE_FILES):
            with self.subTest(rel):
                src = (REPO / rel).read_text(encoding="utf-8")
                got = drv.module_code_names(rel)
                self.assertEqual(sorted(names(compile(src, rel, "exec")) - got), [])
                annotated = any(isinstance(n, ast.AnnAssign) or getattr(n, "returns", None) is not None
                                or getattr(n, "annotation", None) is not None for n in ast.walk(ast.parse(src)))
                self.assertIs("__annotate__" in got, annotated, "the name Python 3.14 gives, on every interpreter")
        for name, want in (("ValueError", True), ("_x1", True), ("None", False), ("True", False), ("class", False),
                           ("KeyError\u200c", False), ("KeyError\u200d", False), ("Er\u00eb", False), ("\uff36alueError", False),
                           ("", False), ("1a", False), ("a b", False), (5, False), (None, False)):
            with self.subTest(name=ascii(name)):
                self.assertIs(drv._name_form(name), want)
        ex = dict(_v23_kernel_ex(), python_cause_type="None")
        self.assertEqual(drv.record_form_problems("exception", ex), ["python_cause_type"])


# ---------------------------------------------------------------------------
# Tool v2.8 (2026-12-22): the independent attack review of v2.7 (docs/reviews/coating_stage3b0_r3_run_20261216/v27/
# preattack_20261222/REPORT.md, ledger CA27-*).  Honest runs that were thrown away: a permitted run refused because a later
# query had no answer (CA27-01), a start that one failed storage operation burnt (CA27-02), a job Slurm runs again by
# itself (CA27-03), a finished set whose summary could not be written again (CA27-07).  And three holes: a refused run
# that a new pin wiped (CA27-06), the answers a stopped status call left behind (CA27-10), the gate seed on the smoke path
# (CA27-13).  Tests first.  None of them runs an MPM step: the arm function (or the locked core) is a stand-in.
# ---------------------------------------------------------------------------

_V28_LAUNCH = "999123"
_V28_GO = ("--confirm-first-author-go", "--confirm-dft-notified")
_V28_START = ("start", *_V28_GO, "--confirm-r2-hold-sealed")
_V28_CHANGE = ("rerun-env", "--reason", "synthetic_change", *_V28_GO, "--confirm-env-change")
_V28_OVER = ("COMPLETED", "FAILED", "TIMEOUT", "CANCELLED", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL", "DEADLINE")


class _V28Slurm:
    """Fake Slurm with one state per job: the queue and the accounting answer job by job, and every submission gets its
    own number (700001, 700002, ...) and keeps its script."""

    def __init__(self, root: Path) -> None:
        self.fake = _FakeSlurm(root)
        self.d = root / "jobs"
        self.d.mkdir()
        (self.d / "next").write_text("700001\n", encoding="utf-8")
        job = 'j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")\n'
        _mkexe(self.fake.bin / "squeue", 'case "$*" in\n  *"-n "*) exit 0 ;;\n  *"%q %C"*) echo "cpu-60 20"; exit 0 ;;\nesac\n' + job
               + f'if [ -f "{self.d}/queue_$j" ]; then cat "{self.d}/queue_$j"; exit 0; fi\n'
               'echo "slurm_load_jobs error: Invalid job id specified" >&2\nexit 1\n')
        _mkexe(self.fake.bin / "sacct", f'if [ -f "{self.d}/down" ]; then exit 1; fi\n' + job
               + f'if [ -f "{self.d}/state_$j" ]; then cat "{self.d}/state_$j"; fi\nexit 0\n')
        _mkexe(self.fake.bin / "sbatch", f'for a in "$@"; do last="$a"; done\nn=$(cat "{self.d}/next")\n'
               f'cp "$last" "{self.d}/script_$n"\necho $((n + 1)) > "{self.d}/next"\necho "$n"\n')

    def queued(self, jid: str, state: str = "PENDING") -> None:
        (self.d / f"queue_{jid}").write_text(state + "\n", encoding="utf-8")

    def over(self, jid: str, state: str) -> None:
        """The job is gone from the queue; the accounting answers `state` ('' = it has no line for the job)."""
        (self.d / f"queue_{jid}").unlink(missing_ok=True)
        (self.d / f"state_{jid}").write_text(f"{state}|\n" if state else "", encoding="utf-8")

    def down(self, on: bool = True) -> None:
        """sacct ends with an error for every job (the accounting service does not answer)."""
        (self.d / "down").write_text("", encoding="utf-8") if on else (self.d / "down").unlink(missing_ok=True)

    def submitted(self) -> list[str]:
        return sorted(p.name.split("_")[1] for p in self.d.glob("script_*"))

    def script(self, jid: str) -> str:
        return (self.d / f"script_{jid}").read_text(encoding="utf-8")


def _v28_folder(drv, root: Path, suite: dict | None, *, launch: str | None = _V28_LAUNCH) -> tuple:
    """A run folder after its launch: the marker, the launch's job number and the records of `suite` (tag -> attempts)."""
    slurm = _V28Slurm(root)
    run = root / "run"
    run.mkdir()
    (run / ".s3r3_stage_marker").write_text(REGISTRATION + "\n", encoding="utf-8")
    if launch is not None:
        (run / "jobid.txt").write_text(launch + "\n", encoding="utf-8")
        (run / "launched.txt").write_text("all\n", encoding="utf-8")
    if suite is not None:
        _v2_write(drv, run / "out", suite)
    return slurm, run, run / "out", _renv(root, slurm.fake, run)


def _v28_job(drv, slurm: _V28Slurm, jid: str, make=None) -> tuple[int, str]:
    """The submitted job starts: the driver's arguments exactly as its script has them (one worker, so that the stand-in
    arm function reaches it whatever the start method) -> (exit code, what it printed)."""
    import shlex
    line = next(ln for ln in slurm.script(jid).splitlines() if " --run " in ln)
    argv = shlex.split(line)
    argv = argv[argv.index("--run"):]
    argv[argv.index("--workers") + 1] = "1"
    said = io.StringIO()
    with _v27_arm(drv, make, job=jid), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
        rc = drv.main(argv)
    return rc, said.getvalue()


def _v28_done(drv, tags, *, env=None, job: str | None = _V28_LAUNCH, vals=None) -> dict:
    """Clean first runs of these arms by one job."""
    s = {t: [_v2_att(drv, t, 1, vals=vals, env=env if env is not None else drv.env_record())] for t in tags}
    for atts in s.values():
        atts[0]["run_record"]["job_id"] = job
    return s


def _v28_cut(drv, tags, *, env=None, job: str = _V28_LAUNCH) -> dict:
    """First runs cut with their job: the start record only."""
    return {t: [{"attempt": 1, "receipt": None,
                 "run_record": run_record(drv, t, env=env, cause="STARTED", job_id=job)}] for t in tags}


def _v28_cli(drv, *argv) -> tuple[int, str]:
    """_v27_cli; an option the tool does not know is an exit code too."""
    try:
        return _v27_cli(drv, *argv)
    except SystemExit as exc:
        return int(exc.code or 0), ""


def _v28_snap(d: Path) -> dict:
    """Every name under d, hidden ones included: the sha256 of a file, None for a folder."""
    return {p.relative_to(d).as_posix(): _sha256(p) if p.is_file() else None for p in sorted(d.rglob("*"))} if d.is_dir() else {}


def _v28_verdict(drv, out: Path) -> str:
    return drv.evaluate_r3(drv.load_out(out), accounting=drv.load_accounting(out))["verdict"]


class TestR3V28Submission(unittest.TestCase):
    """CA27-01 · CA27-03: a submission is judged on the answers its own command received, takes them along for the job's
    own guard, and can be made again when its job is over and recorded no attempt."""

    @staticmethod
    def _kinds(drv) -> tuple:
        """(label, the records after a launch cut by the wall time, the runner command, the arms it runs)"""
        vals, cur = s202_values(), drv.env_record()
        return (("one arm", {**_v28_done(drv, [t for t in TAGS if t != "R1"], vals=vals), **_v28_cut(drv, ["R1"], env=cur)},
                 ("rerun", "--arm", drv.spec_by_tag()["R1"]["arm_id"], *_V28_GO), ("R1",)),
                ("the nine-arm change", _v28_cut(drv, TAGS, env=_V2_OLD_ENV), _V28_CHANGE, TAGS))

    def test_144_an_allowed_run_starts_whatever_a_later_query_answers(self) -> None:
        """CA27-01 (a3 · a4; new in v2.7): the rerun was allowed on the launch's TIMEOUT and submitted; one later status
        round without that answer emptied the shared accounting file, and the job's own --run guard refused the work
        (RERUN_NOT_ALLOWED; the nine-arm change, once only: OLD_RUN_TECH_TOOL).  Expected: the job runs, its attempt keeps
        the state it was allowed on, and the finished run is judged the same while the accounting is away and back."""
        drv = _drv()
        for label, suite, cmd, arms in self._kinds(drv):
            for later, act in (("the accounting does not answer", lambda s: s.down()),
                               ("the launch is shown in the queue", lambda s: s.queued(_V28_LAUNCH, "RUNNING")),
                               ("the accounting has no line for it", lambda s: s.over(_V28_LAUNCH, ""))):
                with self.subTest(f"{label}: {later}"), tempfile.TemporaryDirectory() as td:
                    slurm, _run, out, env = _v28_folder(drv, Path(td), suite)
                    slurm.over(_V28_LAUNCH, "TIMEOUT")
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
                    act(slurm)
                    self.assertEqual(_rsh(env, "status").returncode, 0)
                    self.assertIsNone(drv.load_accounting(out).get(_V28_LAUNCH), "the shared file follows the last round")
                    rc, said = _v28_job(drv, slurm, "700001")
                    self.assertEqual(rc, 0, said)
                    for t in arms:
                        rr = json.loads((out / drv.spec_by_tag()[t]["arm_id"] / "attempt_2" / drv.RUN_RECORD_NAME).read_text(encoding="utf-8"))
                        self.assertEqual(rr["earlier_job_states"], {_V28_LAUNCH: "TIMEOUT"}, t)
                    self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)
                    slurm.down(False)
                    slurm.over(_V28_LAUNCH, "TIMEOUT")
                    self.assertEqual(_rsh(env, "status").returncode, 0)
                    self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)

    def test_145_a_permission_is_judged_on_its_own_commands_answers(self) -> None:
        """CA27-01 · CA27-10: between the command's own queries and the evaluator's answer another status round may land in
        the shared accounting file (an older one last).  Expected: an older TIMEOUT gives no permission while the job runs
        again, and an emptied file takes none away from a job the accounting has just called TIMEOUT."""
        drv = _drv()
        for label, suite, cmd, _arms in self._kinds(drv):
            for late, text, running, allowed in (("an older TIMEOUT lands while the launch runs again", f"{_V28_LAUNCH} TIMEOUT\n", True, False),
                                                 ("an empty round lands, the launch is over", "", False, True)):
                with self.subTest(f"{label}: {late}"), tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    slurm, _run, out, env = _v28_folder(drv, root, suite)
                    slurm.over(_V28_LAUNCH, "TIMEOUT")
                    if running:
                        slurm.queued(_V28_LAUNCH, "RUNNING")
                    (root / "late.txt").write_text(text, encoding="utf-8")
                    _mkexe(root / "py", f'case "$*" in *--rerun-check*|*--env-change-check*) cp "{root}/late.txt" "{out}/job_accounting.txt" ;; '
                                        f'esac\nexec "{env["S3R3_PY"]}" "$@"\n')
                    p = _rsh(dict(env, S3R3_PY=str(root / "py")), *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]) if allowed else (2, []), p.stdout[-600:])
                    if allowed:
                        rc, said = _v28_job(drv, slurm, "700001")
                        self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)
                    else:
                        self.assertIn("run the same command again", p.stdout, "what unlocks it")

    def test_146_a_submission_that_recorded_no_attempt_is_made_again(self) -> None:
        """CA27-01 (e2e second case): a rerun cancelled while it waited, or refused by its own guard, left its marker; the
        evaluator allowed the arm and the runner refused for good ('already submitted') - for the nine-arm change, which is
        made once, this was the end of the stage.  Expected: while the accounting of the command's own round does not
        call the job over, no second submission and a sentence that says what is missing; once it does, the same command
        submits again, and the old marker is kept under another name.  A recorded attempt is never made again."""
        drv = _drv()
        for label, suite, cmd, _arms in self._kinds(drv):
            with tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v28_folder(drv, Path(td), suite)
                slurm.over(_V28_LAUNCH, "TIMEOUT")
                self.assertEqual(_rsh(env, *cmd).returncode, 0)
                for waits, act in (("it waits in the queue", lambda s: s.queued("700001")),
                                   ("it runs", lambda s: s.queued("700001", "RUNNING")),
                                   ("it left the queue, the accounting has no line yet", lambda s: s.over("700001", "")),
                                   ("the accounting says it is put back into the queue", lambda s: s.over("700001", "REQUEUED"))):
                    with self.subTest(f"{label}: {waits}"):
                        act(slurm)
                        p = _rsh(env, *cmd)
                        self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
                        self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*already submitted as job 700001.*run the same command again")
                with self.subTest(f"{label}: cancelled while it waited - submitted again"):
                    slurm.over("700001", "CANCELLED by 1000")
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001", "700002"]), p.stdout[-600:])
                    marks = {f.name: f.read_text(encoding="utf-8").strip() for f in run.iterdir() if ".jobid" in f.name}
                    self.assertEqual(sorted(marks.values()), ["700001", "700002"], marks)
                    self.assertEqual([v for k, v in marks.items() if k.endswith(".jobid")], ["700002"], marks)
                    self.assertIn(" reruns=1 ", _rsh(env, "status").stdout)
                with self.subTest(f"{label}: the second submission runs, then the arm is done"):
                    self.assertIn("700002", slurm.submitted(), "there is no second submission")
                    rc, said = _v28_job(drv, slurm, "700002")
                    self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)
                    slurm.over("700002", "COMPLETED")
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001", "700002"]), p.stdout[-600:])
                    self.assertIn("evaluator refused", p.stdout)
                with self.subTest(f"{label}: nothing half-written is left"):
                    self.assertEqual([f.name for f in run.iterdir() if f.name.startswith((".s3r3_submit", ".s3r3_sacct", ".s3r3_squeue", ".s3r3_call"))], [])
        with self.subTest("one arm, refused by its own guard: nothing is run, then submitted again"), tempfile.TemporaryDirectory() as td:
            _label, suite, cmd, _arms = self._kinds(drv)[0]
            slurm, run, out, env = _v28_folder(drv, Path(td), suite)
            slurm.over(_V28_LAUNCH, "TIMEOUT")
            self.assertEqual(_rsh(env, *cmd).returncode, 0)
            kept = list(run.glob("*.accounting.txt"))
            self.assertEqual([p.read_text(encoding="utf-8") for p in kept], [f"{_V28_LAUNCH} TIMEOUT\n"], "the answers this submission was allowed on")
            kept[0].unlink()
            before = _v28_snap(out)
            rc, said = _v28_job(drv, slurm, "700001")
            self.assertEqual((rc, _v28_snap(out)), (2, before), said)
            self.assertRegex(said, r"RERUN_NOT_ALLOWED.*nothing was computed.*same command")
            slurm.over("700001", "FAILED")
            self.assertEqual((_rsh(env, *cmd).returncode, slurm.submitted()), (0, ["700001", "700002"]))
            self.assertEqual((_v28_job(drv, slurm, "700002")[0], _v28_verdict(drv, out)), (0, drv.VERDICT_PASS))
        with self.subTest("the states after which a job does nothing more are the same in the tool and in the runner"):
            self.assertEqual(sorted(getattr(drv, "JOB_END_STATES", ())), sorted(_V28_OVER))
            self.assertIn("|".join(getattr(drv, "JOB_END_STATES", ("?",))) + ")", RUNNER.read_text(encoding="utf-8"))

    def test_147_a_launch_that_started_no_arm_is_made_again(self) -> None:
        """CA27-01 · CA27-02 for the launch itself: a launch cancelled while it waited (or whose nine starts could not be
        recorded) left jobid.txt, and start refused the folder for good.  Expected: the same rule - its job over by this
        command's own round and no attempt of any arm on disk; all three confirmations again; one attempt (or only its
        hash note) = no second launch."""
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), None, launch=None)
            st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]), workers=9,
                                    slurm_mem_gb=32, steps=200)
            self.assertEqual(st["decision"], "LAUNCH_OK")
            (run / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
            (run / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
            p = _rsh(env, *_V28_START)
            self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
            with self.subTest("the launch waits, or the accounting does not answer: no second launch"):
                slurm.queued("700001")
                self.assertEqual((_rsh(env, *_V28_START).returncode, slurm.submitted()), (2, ["700001"]))
                slurm.over("700001", "CANCELLED")
                slurm.down()
                p = _rsh(env, *_V28_START)
                self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
                self.assertIn("run the same command again", p.stdout)
                slurm.down(False)
            for what in ("a recorded first run", "only its hash note"):
                with self.subTest(f"{what} of one arm: no second launch"):
                    arm = out / drv.spec_by_tag()["R5"]["arm_id"]
                    shutil.rmtree(arm, ignore_errors=True)
                    _v2_write(drv, out, _v28_cut(drv, ["R5"], job="700001"))
                    if what.startswith("only"):
                        shutil.rmtree(arm / "attempt_1")
                    p = _rsh(env, *_V28_START)
                    self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
                    self.assertIn("one launch per folder", p.stdout)
            shutil.rmtree(out, ignore_errors=True)
            with self.subTest("cancelled, nothing recorded: launched again with all three confirmations"):
                self.assertEqual((_rsh(env, *_V28_START[:-1]).returncode, slurm.submitted()), (2, ["700001"]))
                p = _rsh(env, *_V28_START)
                self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001", "700002"]), p.stdout[-600:])
                self.assertEqual((run / "jobid.txt").read_text(encoding="utf-8"), "700002\n")
                self.assertEqual([f.read_text(encoding="utf-8") for f in run.glob("jobid.txt.*")], ["700001\n"])
                rc, said = _v28_job(drv, slurm, "700002")
                self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)

    def test_148_no_submission_is_run_again_by_slurm_itself(self) -> None:
        """CA27-03 (a6; conditional on the cluster's setting): after a node failure Slurm may run the same job again; its
        guard refuses (the attempts are there), so the job's last state is FAILED and the nine arms cut by the node read
        TECH-tool instead of TECH-resource.  Expected: every batch script asks for no requeue before its first command."""
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, _v28_cut(drv, TAGS))
            aid = drv.spec_by_tag()["R1"]["arm_id"]
            with self.subTest("what a requeued job would do to the nine arms"):
                with _v27_arm(drv, job=_V28_LAUNCH):
                    self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"]), 2)
                got = {st: drv.rerun_allowed(drv.load_out(out), aid, accounting={_V28_LAUNCH: st})["allowed"] for st in ("NODE_FAIL", "FAILED")}
                self.assertEqual(got, {"NODE_FAIL": True, "FAILED": False})
        scripts = {}
        with tempfile.TemporaryDirectory() as td:
            slurm, run, _out, env = _v28_folder(drv, Path(td), None, launch=None)
            st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]), workers=9,
                                    slurm_mem_gb=32, steps=200)
            (run / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
            (run / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
            self.assertEqual(_rsh(env, *_V28_START).returncode, 0)
            scripts["start"] = slurm.script("700001")
        for label, suite, cmd, _arms in self._kinds(drv):
            with tempfile.TemporaryDirectory() as td:
                slurm, _run, _out, env = _v28_folder(drv, Path(td), suite)
                slurm.over(_V28_LAUNCH, "TIMEOUT")
                self.assertEqual(_rsh(env, *cmd).returncode, 0)
                scripts[label] = slurm.script("700001")
        self.assertEqual(len(scripts), 3)
        for label, txt in scripts.items():
            with self.subTest(label):
                head = []
                for ln in txt.splitlines()[1:]:
                    if not ln.startswith("#SBATCH "):
                        break
                    head.append(ln)
                self.assertIn("#SBATCH --no-requeue", head)


class TestR3V28Start(unittest.TestCase):
    """CA27-02: a start that could not be recorded computed nothing, so it leaves nothing; an arm that never started gets
    its first run later."""

    @staticmethod
    def _failing(drv, k: int, exc: Any, after: bool = False) -> list:
        """The k-th storage operation of the tool raises exc (a folder made, a file opened for writing, written, synced to
        the storage, renamed) - one operation, everything after it works again.  A function exc is called instead (it may
        raise).  after: the operation is done first (v2.9.3)."""
        n = [0]
        real_open, real_sync, real_replace, real_mkdir, real_rename = open, os.fsync, os.replace, Path.mkdir, os.rename

        def hit(do):
            n[0] += 1
            if n[0] != k:
                return do()
            done = do() if after else None
            if not callable(exc):
                raise exc
            exc()
            return done if after else do()

        class File:
            def __init__(self, fh):
                self.fh = fh

            def write(self, data):
                return hit(lambda: self.fh.write(data))

            def __enter__(self):
                return self

            def __exit__(self, *_a):
                self.fh.close()

            def __getattr__(self, name):
                return getattr(self.fh, name)

        def op(p, mode="r", *a, **kw):
            if "w" not in mode:
                return real_open(p, mode, *a, **kw)
            return hit(lambda: File(real_open(p, mode, *a, **kw)))
        return [mock.patch.object(drv, "open", op, create=True),
                mock.patch.object(os, "fsync", lambda fd: hit(lambda: real_sync(fd))),
                mock.patch.object(os, "replace", lambda a, b, *x, **y: hit(lambda: real_replace(a, b, *x, **y))),
                mock.patch.object(os, "rename", lambda a, b, *x, **y: hit(lambda: real_rename(a, b, *x, **y))),
                mock.patch.object(Path, "mkdir", lambda self, *a, **kw: hit(lambda: real_mkdir(self, *a, **kw)))]

    @staticmethod
    def _work(drv, out: Path, tag: str, attempt: int, patches=(), returned: Path | None = None, log=None) -> tuple[str, str]:
        log = log if log is not None else io.StringIO()
        with _v27_arm(drv, returned=returned), contextlib.redirect_stdout(log), contextlib.ExitStack() as st:
            for p in patches:
                st.enter_context(p)
            try:
                res = drv._run_one_worker((drv.spec_by_tag()[tag], str(out), attempt, None))[1]
            except OSError as exc:
                res = f"RAISED:{type(exc).__name__}"
        return res, log.getvalue()

    def test_149_a_start_that_cannot_be_recorded_leaves_nothing(self) -> None:
        """CA27-02 (a11 · a8): one storage operation fails between the attempt's folder and its start record; the tool says
        'nothing computed' and left an empty attempt folder: CLOSED_TECH_HOLD, attempts 2 and 3 refused, and the returned
        copy of the same data read 'rerun once'.  Expected, for every single operation of the start: no folder, no hash
        note, no reserve and no temporary file; the arm reads as before; the same attempt number starts later."""
        import errno
        drv = _drv()
        aid = drv.spec_by_tag()["R9"]["arm_id"]
        limit = _v2_att(drv, "R9", 1, vals=s202_values(), env=drv.env_record(), cause="TIME_LIMIT",
                        core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
        for attempt, first in ((1, {}), (2, {"R9": [limit]})):
            for exc in (OSError(errno.EIO, "synthetic"), OSError(errno.ENOSPC, "synthetic"), MemoryError("synthetic")):
                name = errno.errorcode[exc.errno] if isinstance(exc, OSError) else "MemoryError"
                swept = 0
                for k in range(1, 60):
                    with tempfile.TemporaryDirectory() as td:
                        out, back = Path(td) / "out", Path(td) / "returned"
                        _v2_write(drv, out, first)
                        before = _v28_snap(out / aid)
                        res, log = self._work(drv, out, "R9", attempt, self._failing(drv, k, exc), back)
                        if res != "NOT_STARTED":
                            break
                        swept += 1
                        with self.subTest(f"attempt {attempt}, {name} at storage operation {k}"):
                            self.assertFalse(back.is_file(), "the arm function was not reached")
                            self.assertIn("nothing computed", log)
                            self.assertEqual(_v28_snap(out / aid), before)
                            ra = drv.rerun_allowed(drv.load_out(out), aid)
                            self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2) if attempt == 2 else (False, None), ra)
                            self.assertEqual(self._work(drv, out, "R9", attempt)[0], "COMPLETE")
                            self.assertEqual(drv.resolve_suite(drv.load_out(out))["per_arm"][aid]["class"], drv.CLASS_OK)
                self.assertGreaterEqual(swept, 12, (attempt, name))

        class FullLog(io.StringIO):
            """The job's output file is in the same folder: it refuses the line that says the arm starts."""

            def write(self, text):
                if text.startswith("[START]"):
                    raise OSError(errno.ENOSPC, "No space left on device")
                return super().write(text)
        with self.subTest("the start cannot be written into the job's log either: the same"), tempfile.TemporaryDirectory() as td:
            out, back = Path(td) / "out", Path(td) / "returned"
            _v2_write(drv, out, {"R9": [limit]})
            before = _v28_snap(out / aid)
            res, log = self._work(drv, out, "R9", 2, returned=back, log=FullLog())
            self.assertEqual((res, back.is_file(), _v28_snap(out / aid)), ("NOT_STARTED", False, before), log)
            self.assertEqual(self._work(drv, out, "R9", 2)[0], "COMPLETE")

        def refuse(*_a, **_k):
            raise OSError(errno.EIO, "synthetic")
        with self.subTest("what cannot be removed either: the log names it, and the arm stays closed"):
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                _v2_write(drv, out, {"R9": [limit]})
                real = os.replace

                def rep(a, b, *x, **y):
                    if str(b).endswith(drv.RUN_RECORD_NAME):
                        raise OSError(errno.EIO, "synthetic")
                    return real(a, b, *x, **y)
                stuck = [mock.patch.object(os, "replace", rep), mock.patch.object(shutil, "rmtree", refuse),
                         *(mock.patch.object(Path, f, refuse) for f in ("unlink", "rmdir")),
                         *(mock.patch.object(os, f, refuse) for f in ("unlink", "remove", "rmdir"))]
                res, log = self._work(drv, out, "R9", 2, stuck)
                self.assertEqual(res, "NOT_STARTED")
                self.assertTrue((out / aid / "attempt_2").is_dir())
                said = [ln for ln in log.splitlines() if ln.startswith("[NOT_STARTED]")]
                for what in ("attempt_2 ", "attempt_2.record_hashes.json ", ".attempt_2.reserve."):
                    self.assertTrue(any(f" {what}" in ln for ln in said), (what, said))
                self.assertIs(drv.rerun_allowed(drv.load_out(out), aid)["allowed"], False)
        with self.subTest("control: an attempt another process has started in the meantime is left alone"):
            with tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                _v2_write(drv, out, {"R9": [limit]})
                other = out / aid / "attempt_2"
                real, seen = os.replace, []

                def rep(a, b, *x, **y):
                    r = real(a, b, *x, **y)
                    if not seen:   # right after this worker's first write
                        seen.append(1)
                        other.mkdir(parents=True)
                        _tool_write(drv, other, [(drv.RUN_RECORD_NAME, run_record(drv, "R9", attempt=2, cause="STARTED", job_id="900009"))])
                        seen.append(_v28_snap(other))
                    return r
                res, _log = self._work(drv, out, "R9", 2, [mock.patch.object(os, "replace", rep)])
                self.assertEqual(res, "NOT_STARTED")
                self.assertEqual(_v28_snap(other), seen[1])
                self.assertTrue(_v27_hashes(other).is_file())
                self.assertEqual(drv.resolve_suite(drv.load_out(out), accounting={"900009": "TIMEOUT"})["per_arm"][aid]["class"],
                                 drv.CLASS_TECH_RESOURCE)

    def test_150_the_first_run_of_an_arm_that_never_started(self) -> None:
        """CA27-02 · CA27-12 (a16): an arm whose start could not be recorded has no attempt at all, and no command could start
        it (rerun: NO_FIRST_ATTEMPT, start: one launch per folder).  Expected: rerun --arm makes its first run when the
        launch's job is over by the command's own round, in the launch's pin and in the software environment of the other
        arms; the permission, the job's own guard and --rerun-check give one answer; the set without the arm is TECH as
        before; the launch itself (nothing on disk) asks for none of this."""
        import errno
        drv = _drv()
        vals, cur = s202_values(), drv.env_record()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        rest = [t for t in TAGS if t != "R4"]

        def old_pin(s, tags):
            for t in tags:
                _make_old_pin(drv, s[t][0]["receipt"], s[t][0]["run_record"])
            return s

        def later(tag, job, states):   # a first run made after the launch, by its own job
            a = _v2_att(drv, tag, 1, vals=vals, env=cur)
            a["run_record"].update(job_id=job, earlier_job_states=states)
            return {tag: [a]}
        eight = lambda **kw: _v28_done(drv, rest, vals=vals, **kw)  # noqa: E731
        J = _V28_LAUNCH
        over = {J: "COMPLETED"}
        # label, the other arms' records, the accounting, why the first run is refused (None = allowed)
        cases = [(f"the launch is over ({st})", eight(), {J: st}, None) for st in _V28_OVER]
        cases += [("no answer for the launch", eight(), {}, "LAUNCH_JOB_NOT_OVER"),
                  ("the launch runs (accounting)", eight(), {J: "RUNNING"}, "LAUNCH_JOB_NOT_OVER"),
                  ("the launch is put back into the queue", eight(), {J: "REQUEUED"}, "LAUNCH_JOB_NOT_OVER"),
                  ("the other arms ran in another pin", old_pin(eight(), rest), over, "FIRST_RUN_PIN_DIFFERS"),
                  ("one other arm's first run in another pin", old_pin(eight(), ["R9"]), over, "FIRST_RUN_PIN_DIFFERS"),
                  ("the other arms ran in another software environment", eight(env=_V2_OLD_ENV), over, "FIRST_RUN_ENV_DIFFERS"),
                  ("one other arm's rerun in another software environment",
                   {**eight(), "R9": [*eight()["R9"], _v2_att(drv, "R9", 2, vals=vals, env=_V2_OLD_ENV)]}, over, "FIRST_RUN_ENV_DIFFERS"),
                  ("records without a job number", eight(job=None), over, "LAUNCH_JOB_NOT_OVER"),
                  ("a nine-arm change is recorded", {t: [*a, _v24_new(drv, t, vals=vals, env=cur)] for t, a in eight().items()},
                   over, "ENVIRONMENT_CHANGE_RECORDED"),
                  ("another late first run, its own job still running", {**{t: a for t, a in eight().items() if t != "R1"},
                                                                         **later("R1", "700001", over)}, over, None),
                  ("no arm has started", {}, over, "NO_FIRST_ATTEMPT")]
        for label, suite, acc, why in cases:
            allowed = why is None
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                out.mkdir()
                _v2_write(drv, out, suite)
                (out / drv.ACCOUNTING_NAME).write_text("".join(f"{j} {s}\n" for j, s in acc.items()), encoding="utf-8")
                inp = drv.load_out(out)
                fin = drv.resolve_suite(inp, accounting=acc)["per_arm"][ids["R4"]]
                self.assertEqual((fin["class"], fin["tech_reasons"][:1]), (drv.CLASS_TECH_TOOL, ["ARM_ABSENT"]))
                self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_TECH)
                ra = drv.rerun_allowed(inp, ids["R4"], accounting=acc)
                self.assertEqual((ra["allowed"], ra.get("next_attempt"), ra.get("reason")), (allowed, 1 if allowed else None, why), ra)
                rc, line = _v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", ids["R4"])
                self.assertEqual((rc, line.split(" guide=")[0].strip()),
                                 (0, "FIRST_RUN_ALLOWED attempt=1") if allowed else (2, f"RERUN_REFUSED reason={why}"), line)
                if suite:
                    with _v27_arm(drv, job="700002"):
                        rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", ids["R4"]])
                    self.assertEqual((rc, (out / ids["R4"]).exists()), (0, True) if allowed else (2, False))
                if allowed:
                    rr = json.loads((out / ids["R4"] / "attempt_1" / drv.RUN_RECORD_NAME).read_text(encoding="utf-8"))
                    self.assertEqual((rr["job_id"], rr["earlier_job_states"]), ("700002", {J: acc[J]}), "what the permission was given on")
                    self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)
        with self.subTest("an arm whose attempt folder is gone but not its hash note has started"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, _v28_done(drv, TAGS, vals=vals))
            shutil.rmtree(out / ids["R4"] / "attempt_1")
            self.assertIs(drv.rerun_allowed(drv.load_out(out), ids["R4"], accounting={J: "COMPLETED"})["allowed"], False)
        with self.subTest("two arms that never started, one job"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {t: a for t, a in eight().items() if t != "R1"})
            (out / drv.ACCOUNTING_NAME).write_text(f"{J} COMPLETED\n", encoding="utf-8")
            with _v27_arm(drv, job="700002"):
                self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", f"{ids['R1']},{ids['R4']}"]), 0)
            self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)
        with self.subTest("from the launch to the formal bundle through the runner"), tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), None)
            real, hits = os.replace, []

            def rep(a, b, *x, **y):
                if f"/{ids['R4']}/" in str(b) and not hits and str(b).endswith(drv.RUN_RECORD_NAME):
                    hits.append(1)
                    raise OSError(errno.EIO, "synthetic")
                return real(a, b, *x, **y)
            with _v27_arm(drv, job=J), mock.patch.object(os, "replace", rep):
                self.assertEqual(drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"]), 0)
            self.assertEqual((hits, _v28_verdict(drv, out)), ([1], drv.VERDICT_TECH))
            cmd = ("rerun", "--arm", ids["R4"], *_V28_GO)
            slurm.queued(J, "RUNNING")
            p = _rsh(env, *cmd)
            self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-600:])
            self.assertIn("run the same command again", p.stdout)
            slurm.over(J, "COMPLETED")
            p = _rsh(env, *cmd)
            self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
            self.assertIn("attempt=1", p.stdout.strip().splitlines()[-1])
            slurm.down()
            self.assertEqual(_rsh(env, "status").returncode, 0)
            rc, said = _v28_job(drv, slurm, "700001")
            self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)
            p = _rsh(env, "bundle")
            self.assertEqual(p.returncode, 0, p.stdout[-600:])
            slurm.down(False)
            slurm.over("700001", "COMPLETED")
            p = _rsh(env, *cmd)
            self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])


class TestR3V28Rules(unittest.TestCase):
    def test_151_a_second_run_after_a_tool_fault_closes_the_arm(self) -> None:
        """CA27-06 (c1 · c2): after a TECH-tool the same pin gives no second run (the tool is fixed first, L342 · L357); a run
        made anyway - a FAIL among them - left no trace once the arm ran clean in a new pin: PASS, verified, formally
        bundled.  Expected: such a history closes the arm (first author) before and after the work, whatever the second
        run holds; control: the single TECH-tool stays open for the fixed pin."""
        drv = _drv()
        vals, env = s202_values(), _V2_OLD_ENV
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        others = {t: _v2_att(drv, t, 1, vals=vals, env=env) for t in TAGS if t != "R1"}

        def fault(i):
            a = _v2_att(drv, "R1", i, vals=vals, env=env)
            a["receipt"]["physics_result"] = True
            return a
        seconds = (("nothing (control)", None), ("a FAIL", _v24_fail(drv, "R1", 2, vals=vals, env=env)),
                   ("a clean run", _v2_att(drv, "R1", 2, vals=vals, env=env)), ("a non-finite load", _v2_nan_load(drv, "R1", 2, vals=vals, env=env)),
                   ("another tool fault", fault(2)),
                   ("a wall limit", _v2_att(drv, "R1", 2, vals=vals, env=env, cause="TIME_LIMIT",
                                            core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))))
        for label, second in seconds:
            hist = [fault(1)] + ([copy.deepcopy(second)] if second is not None else [])
            with self.subTest(f"{label} in the same pin: the arm as it stands"), tempfile.TemporaryDirectory() as td:
                _v2_write(drv, Path(td), {**{t: [a] for t, a in others.items()}, "R1": hist})
                fin = drv.resolve_suite(drv.load_out(Path(td)))["per_arm"][aid]
                self.assertEqual((fin["class"], fin["next_action"]),
                                 (drv.CLASS_TECH_TOOL, "FIX_TOOL_NEW_PIN" if second is None else "CLOSED_TECH_HOLD"), fin["tech_reasons"][:2])
            for a in hist:
                _make_old_pin(drv, a["receipt"], a["run_record"])
            with self.subTest(f"{label}, then the fixed pin: before the work"), tempfile.TemporaryDirectory() as td, \
                    mock.patch.object(drv, "env_record", lambda: dict(env)):
                _v2_write(drv, Path(td), {**{t: [a] for t, a in others.items()}, "R1": hist})
                ra = drv.rerun_allowed(drv.load_out(Path(td)), aid)
                self.assertEqual((ra["allowed"], ra.get("reason")), (True, None) if second is None else (False, "NEW_PIN_AFTER_CLOSED_HOLD"))
            with self.subTest(f"{label}, then the fixed pin: after the work, at every stage"):
                r = _v24_flow(drv, {**others, "R1": hist}, {"R1": _v2_att(drv, "R1", len(hist) + 1, vals=vals, env=env)})
                want = drv.VERDICT_PASS if second is None else drv.VERDICT_TECH
                self.assertEqual((r["verdict"], r["evaluate_only"][1]["verdict"], r["archive_summary"]["verdict"]), (want,) * 3)
                self.assertEqual(r["cls"]["R1"], drv.CLASS_OK if second is None else drv.CLASS_TECH_TOOL)

    def test_152_the_summary_is_written_again_from_the_records(self) -> None:
        """CA27-07 (a13 · a14): only the last write (r3_summary.json) was lost, or a new tool version was installed after the
        nine arms had finished: no command could write the summary again, so no formal bundle.  Expected: one command
        writes it from the stored records (the old one kept under another name, no record touched), and the formal bundle
        does so by itself when the summary is missing or another tool version's - and only when the records are complete
        and undamaged.  A summary of this tool that says something else than its records is still refused."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}

        def other_tool(s):
            s["code_sha256"]["files"][DRIVER_REL] = "a" * 64
            s["verdict"] = drv.VERDICT_HOLD   # what the other version thought

        def records(out):
            return {k: v for k, v in _v28_snap(out).items() if "/" in k}

        def olds(out):
            return sorted(_sha256(p) for p in out.iterdir() if p.name.startswith(drv.SUMMARY_NAME) and p.name != drv.SUMMARY_NAME)

        @contextlib.contextmanager
        def finished():
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = root / "out"
                _v2_write(drv, out, _v28_done(drv, TAGS))
                drv.make_summary(out, wall_s=7)
                yield root, out, out / drv.SUMMARY_NAME

        def formal(root, out, partial=False):
            (root / "b.tgz").unlink(missing_ok=True)
            rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=partial, extra_paths=[], deny_tokens=[])
            got = None
            if rc == 0:
                with tarfile.open(root / "b.tgz", "r:gz") as tf:
                    m = next((x for x in tf.getmembers() if x.name == drv.SUMMARY_NAME), None)
                    got = json.loads(tf.extractfile(m).read()) if m is not None else None
            return rc, line, got
        for label, change in (("missing", None), ("another tool version's", other_tool)):
            for by in ("the command", "the formal bundle"):
                with self.subTest(f"the summary is {label}, written again by {by}"), finished() as (root, out, p):
                    if change is None:
                        p.unlink()
                    else:
                        _v27_edit(p, change)
                    was, recs = _sha256(p) if p.is_file() else None, records(out)
                    self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 2)
                    if by == "the command":
                        self.assertEqual(_v28_cli(drv, "--rewrite-summary", "--out", str(out))[0], 0)
                    else:
                        rc, line, got = formal(root, out)
                        self.assertEqual((rc, (got or {}).get("verdict")), (0, drv.VERDICT_PASS), line)
                        self.assertIn("summary_written_again=yes", line)
                    self.assertEqual(json.loads(p.read_text(encoding="utf-8"))["verdict"], drv.VERDICT_PASS)
                    self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 0)
                    self.assertEqual(olds(out), [] if was is None else [was])
                    self.assertEqual(records(out), recs, "no record is touched")
        with self.subTest("a second time: both old ones are kept"), finished() as (root, out, p):
            for _ in range(2):
                _v27_edit(p, other_tool)
                self.assertEqual(_v28_cli(drv, "--rewrite-summary", "--out", str(out))[0], 0)
            self.assertEqual(len(olds(out)), 2)
        for label, change in (("another verdict", _v27_set(("verdict",), drv.VERDICT_HOLD)), ("no hash record", lambda s: s.pop("code_sha256")),
                              ("no JSON", None)):
            with self.subTest(f"control: this tool's summary with {label}: the formal bundle refuses and names the way out"), \
                    finished() as (root, out, p):
                if change is None:
                    p.write_text("{", encoding="utf-8")
                else:
                    _v27_edit(p, change)
                was = _sha256(p)
                rc, line, _got = formal(root, out)
                self.assertEqual((rc, _sha256(p), olds(out)), (2, was, []), line)
                self.assertIn("--rewrite-summary", line)
                self.assertEqual(_v28_cli(drv, "--rewrite-summary", "--out", str(out))[0], 0)
                self.assertEqual((formal(root, out)[0], olds(out)), (0, [was]))
        for label in ("a damaged record", "an arm without its receipt"):
            with self.subTest(f"control: {label}: no formal bundle, the summary is not touched"), finished() as (root, out, p):
                _v27_edit(p, other_tool)
                was = _sha256(p)
                rec = out / ids["R5"] / "attempt_1" / drv.RECEIPT_NAME
                if label.startswith("a damaged"):
                    _v27_edit(rec, _v27_set(("elapsed_s",), 1.0))
                else:
                    shutil.rmtree(rec.parent)
                    _v27_hashes(rec.parent).unlink()
                rc, line, _got = formal(root, out)
                self.assertEqual((rc, _sha256(p), olds(out)), (2, was, []), line)
        with self.subTest("control: the partial bundle carries what is there"), finished() as (root, out, p):
            p.unlink()
            rc, line, got = formal(root, out, partial=True)
            self.assertEqual((rc, got, p.exists()), (0, None, False), line)
        with self.subTest("a storage error while it is written again: refused, nothing lost, then it works"), finished() as (root, out, p):
            _v27_edit(p, other_tool)
            was, real = _sha256(p), drv._atomic_write_json

            def no_space(path, obj):
                if Path(path).name == drv.SUMMARY_NAME:
                    raise OSError(28, "No space left on device")
                return real(path, obj)
            with mock.patch.object(drv, "_atomic_write_json", no_space):
                self.assertEqual(formal(root, out)[0], 2)
                self.assertNotEqual(_v28_cli(drv, "--rewrite-summary", "--out", str(out))[0], 0)
            self.assertIn(was, [*olds(out), _sha256(p) if p.is_file() else ""])
            self.assertEqual(formal(root, out)[0], 0)
        with self.subTest("the runner's command: the same, and it prints no verdict"), tempfile.TemporaryDirectory() as td:
            _slurm, run, out, env = _v28_folder(drv, Path(td), _v28_done(drv, TAGS))
            self.assertEqual(_rsh(env, "summary").returncode, 0)
            self.assertEqual(json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))["verdict"], drv.VERDICT_PASS)
            _v27_edit(out / drv.SUMMARY_NAME, other_tool)
            p = _rsh(env, "summary")
            self.assertEqual((p.returncode, len(olds(out))), (0, 1), p.stdout[-600:])
            self.assertNotIn("3B0_R3_", p.stdout)
            self.assertIsNone(re.search(r"\d\.\d{4,}", p.stdout))
            self.assertEqual(_rsh(env, "bundle").returncode, 0)
            (out / drv.SUMMARY_NAME).unlink()
            with self.subTest("a changed code folder, nothing launched, no stage marker: refused, nothing written"):
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(_maker().main(["--make-code-tgz", str(Path(td) / "code.tgz")]), 0)
                with tarfile.open(Path(td) / "code.tgz", "r:gz") as tf:
                    tf.extractall(Path(td) / "code", filter="data")
                ref = Path(td) / "code" / drv.REPLAY_REFS["R7"][0]   # only the runner's pins cover this file
                ref.write_bytes(ref.read_bytes() + b" ")
                self.assertEqual(_rsh(dict(env, S3R3_CODE_DIR=str(Path(td) / "code")), "summary").returncode, 2)
                # v2.9.1: launched = a job number or an attempt on disk; launched.txt (there, _v28_folder) is not read any more
                for gone in ((".s3r3_stage_marker",), ("jobid.txt", "out")):
                    for name in gone:
                        (run / name).rename(run / f"{name}.aside")
                    p = _rsh(env, "summary")
                    self.assertEqual(p.returncode, 2, gone)
                    if "out" in gone:
                        self.assertEqual(p.stdout.strip().splitlines()[-1], "STOP nothing was launched from this folder")
                    for name in gone:
                        (run / f"{name}.aside").rename(run / name)
                self.assertFalse((out / drv.SUMMARY_NAME).exists())
        with self.subTest("a folder that is not there is not made"), tempfile.TemporaryDirectory() as td:
            self.assertNotEqual(_v28_cli(drv, "--rewrite-summary", "--out", str(Path(td) / "none"))[0], 0)
            self.assertFalse((Path(td) / "none").exists())

    def test_153_a_stopped_status_leaves_no_answer_for_a_later_one(self) -> None:
        """CA27-10 (a9): a status call stopped in the middle (the recommended watch, Ctrl-C) left its round file with the
        launch's TIMEOUT; a later call that happened to get the same process number went on writing into it, and the old
        TIMEOUT gave a rerun permission while the job ran again.  Expected: every round starts empty.  v2.9.3 (R3V9C-P101): what a
        stopped call leaves is a folder under a name of its own; a later call does not read it, leaves it alone while its command may
        be at work, and removes it after a day."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            slurm, run, out, env = _v28_folder(drv, root, _v28_cut(drv, ["R1"]))
            slurm.queued(_V28_LAUNCH, "RUNNING")
            left = run / ".s3r3_call.Stopped001"
            left.mkdir()
            for name in ("answers", "job_accounting_round"):
                (left / name).write_text(f"{_V28_LAUNCH} TIMEOUT\n", encoding="utf-8")
            there = _v28_snap(left)
            for cmd in (("status",), ("rerun", "--arm", aid, *_V28_GO)):
                with self.subTest(cmd[0]):
                    p = _rsh(env, *cmd)
                    self.assertIn("STATUS state=RUNNING", p.stdout)
                    self.assertEqual(drv.load_accounting(out), {})
                    self.assertEqual(_v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", aid)[0], 2)
                    self.assertEqual((slurm.submitted(), [f.name for f in run.glob(".s3r3_call.*")], _v28_snap(left)), ([], [left.name], there))
            slurm.over(_V28_LAUNCH, "TIMEOUT")
            with self.subTest("control: the launch is over now"):
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(drv.load_accounting(out), {_V28_LAUNCH: "TIMEOUT"})
            with self.subTest("a day later it is removed"):
                os.utime(left, (time.time() - 90000, time.time() - 90000))
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(list(run.glob(".s3r3_call.*")), [])

    def test_154_a_smoke_run_refuses_the_gate_seed(self) -> None:
        """CA27-13: the guard of this test module is on only under unittest; an evidence script that imported the module ran
        the s404 gate seed on the real locked core (first author 12-16 Q1: never).  Expected: the tool's own smoke path
        refuses that seed before anything is built.  The locked core is a counter here: nothing is integrated."""
        drv = _drv()
        smoke = _S404_GUARD["real_smoke"]   # the tool's function itself, without this module's guard around it
        gate = drv.spec_by_tag()["R1"]["seed"]
        eng, calls, dt = cm.load_engine(REPO), [], cm.dt_cfl(12)

        def core(*_a, **_k):
            calls.append(1)
            raise RuntimeError("stand-in core: nothing is integrated")
        kw = {"cells": 12, "phases": [("PINCH", 1, dt, 0.0, -cm.V_B)], "y_blade0": r2.Y_BLADE0_R2, "y_b_end_snap": None}
        with mock.patch.object(s3b, "_run_multifield_7disk_core", core):
            for seed in (gate, np.int64(gate), float(gate), str(gate)):
                with self.subTest(seed=repr(seed)):
                    with self.assertRaises(ValueError) as got:
                        smoke(eng, seed=seed, **kw)
                    self.assertIn("gate seed", str(got.exception))
            self.assertEqual(calls, [])
            with self.subTest("control: a control seed reaches the core's entry"):
                self.assertEqual(smoke(eng, seed=202, **kw)["status"], "EXCEPTION:RuntimeError")
                self.assertEqual(calls, [1])


_V29_LOCK = ".s3r3_submitting"


def _v29_slurm(slurm: _V28Slurm) -> None:
    """The queue also answers by a job's own name and can be silent; a submission can be accepted without its number
    reaching the command.  slurm.d/mode: hold = accepted, the answer waits for slurm.d/release; before = the same wait
    before it is accepted; refuse = an error, nothing accepted; lost = accepted, then an error; lost_silent = the queue
    stops answering as well."""
    d, b = slurm.d, slurm.fake.bin
    wait = f'touch "{d}/reached"; for i in $(seq 1 1200); do if [ -f "{d}/release" ]; then break; fi; sleep 0.05; done'
    _mkexe(b / "squeue", f'if [ -f "{d}/silent" ]; then echo "slurm_load_jobs error: Unable to contact slurm controller" >&2; exit 1; fi\n'
           'case "$*" in\n  *"%q %C"*) echo "cpu-60 20"; exit 0 ;;\n'
           '  *"-n "*)\n    want=$(printf "%s" "$*" | sed "s/.*-n //; s/ .*//")\n'
           f'    for f in "{d}"/script_*; do\n      n="${{f##*_}}"\n'
           f'      if [ -f "{d}/queue_$n" ] && grep -qxF -- "#SBATCH --job-name=$want" "$f"; then echo "$n"; fi\n    done\n    exit 0 ;;\nesac\n'
           'j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")\n'
           f'if [ -f "{d}/queue_$j" ]; then cat "{d}/queue_$j"; exit 0; fi\n'
           'echo "slurm_load_jobs error: Invalid job id specified" >&2\nexit 1\n')
    _mkexe(b / "sbatch", f'for a in "$@"; do last="$a"; done\nm=$(cat "{d}/mode" 2>/dev/null)\n'
           f'case "$m" in\n  refuse) echo "sbatch: error: Batch job submission failed: Invalid qos specification" >&2; exit 1 ;;\n'
           f'  before) {wait} ;;\nesac\n'
           f'n=$(cat "{d}/next")\necho $((n + 1)) > "{d}/next"\ncp "$last" "{d}/script_$n"\necho PENDING > "{d}/queue_$n"\n'
           f'case "$m" in\n  hold) {wait} ;;\n'
           f'  lost_silent) touch "{d}/silent" ;;\nesac\n'
           'case "$m" in lost*) echo "sbatch: error: Batch job submission failed: Socket timed out on send/recv operation" >&2; exit 1 ;; esac\n'
           'echo "$n"\n')


def _v29_kinds(drv) -> tuple:
    """(label, the records before it (None = nothing launched yet), the runner command) of the three submissions."""
    return (("the launch", None, _V28_START), *((label, suite, cmd) for label, suite, cmd, _a in TestR3V28Submission._kinds(drv)))


def _v29_folder(drv, root: Path, suite: dict | None) -> tuple:
    slurm, run, out, env = _v28_folder(drv, root, suite, launch=None if suite is None else _V28_LAUNCH)
    if suite is None:
        st = drv.prelaunch_rule(_probe_rec(36, drv.C0_PROBE_MS[36]), _probe_rec(48, drv.C0_PROBE_MS[48]), workers=9,
                                slurm_mem_gb=32, steps=200)
        (run / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
        (run / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")
    else:
        slurm.over(_V28_LAUNCH, "TIMEOUT")
    _v29_slurm(slurm)
    return slurm, run, out, env


def _v29_mark(run: Path, suite: dict | None, drv) -> Path:
    if suite is None:
        return run / "jobid.txt"
    aid = drv.spec_by_tag()["R1"]["arm_id"]
    cut = [t for t, atts in suite.items() if atts[0]["receipt"] is None]
    return run / ("rerun_env.jobid" if len(cut) == 9 else f"rerun_{aid}_attempt_2.jobid")


@contextlib.contextmanager
def _v29_held(slurm: _V28Slurm, env: dict, cmd, mode: str = "hold"):
    """The runner command in its own process group, stopped inside sbatch."""
    for name in ("reached", "release"):
        (slurm.d / name).unlink(missing_ok=True)
    (slurm.d / "mode").write_text(mode + "\n", encoding="utf-8")
    p = subprocess.Popen(["bash", str(RUNNER), *cmd], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         start_new_session=True)
    try:
        for _ in range(1200):
            if (slurm.d / "reached").exists() or p.poll() is not None:
                break
            time.sleep(0.05)
        (slurm.d / "mode").unlink()
        yield p
    finally:
        (slurm.d / "release").touch()
        if p.poll() is None:
            p.wait(timeout=120)
        p.stdout.close()


def _v29_state(drv, d: Path) -> dict:
    """All a folder's records say: the verdict, and per arm the attempts, the class and whether it may run now."""
    inp, acc = drv.load_out(d), drv.load_accounting(d)
    res = drv.resolve_suite(inp, accounting=acc)
    say = {"verdict": drv.evaluate_r3(inp, accounting=acc)["verdict"], "extra": res["extra"]}
    for sp in drv.arm_specs():
        aid = sp["arm_id"]
        ask = drv.rerun_allowed(inp, aid, accounting=acc)
        say[sp["tag"]] = ([a["attempt"] for a in inp.get(aid) or []], res["per_arm"][aid]["class"], res["per_arm"][aid].get("next_action"),
                          ask["allowed"], ask.get("next_attempt"), ask.get("reason"))
    return say


class TestR3V29Submission(unittest.TestCase):
    """R3V8C-P101, the runner's side: one attempt is submitted once, also when the same command is given again before the
    first one has its answer, and when that answer never comes."""

    def _once(self, slurm, run, mark, env, cmd, what: str) -> None:
        """Job 700001 is this folder's one submission, whatever is asked now."""
        self.assertEqual((mark.read_text(encoding="utf-8") if mark.is_file() else None, (run / _V29_LOCK).exists()), ("700001\n", False), what)
        p = _rsh(env, *cmd)
        self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), (what, p.stdout[-600:]))

    def test_155_the_same_command_twice_at_once(self) -> None:
        """Codex probes D: the marker was written only after sbatch had answered, so the same rerun given again in the
        meantime was judged on the same records and submitted the same attempt a second time."""
        drv = _drv()
        for label, suite, cmd in _v29_kinds(drv):
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                with _v29_held(slurm, env, cmd) as first:
                    p = _rsh(env, *cmd)
                    r = _rsh(env, "release")
                    during = slurm.submitted()
                    (slurm.d / "release").touch()
                    said = first.stdout.read()
                    first.wait(timeout=120)
                self.assertEqual((p.returncode, during), (2, ["700001"]), p.stdout[-600:])
                self.assertEqual(r.returncode, 2, "the first command is still at work: " + r.stdout[-300:])
                self.assertEqual(first.returncode, 0, said[-600:])
                self.assertIn("job_id=700001", said)
                self._once(slurm, run, _v29_mark(run, suite, drv), env, cmd, "after the first command")
                rc, said = _v28_job(drv, slurm, "700001")
                self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)

    def test_156_a_submission_whose_answer_is_lost(self) -> None:
        """sbatch answers with an error although the job was accepted, or the command is stopped while it waits (Ctrl-C, a
        closed connection).  Expected: the queue is asked by the job's own name - the job is recorded as this
        submission, or there is none and the same command submits; when that cannot be known now, nothing more is
        submitted until 'release' has asked the queue."""
        import signal as sg
        drv = _drv()
        for label, suite, cmd in _v29_kinds(drv):
            one = label == "one arm"

            def folder(td):
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                return slurm, run, out, env, _v29_mark(run, suite, drv)

            for sig in (sg.SIGINT, sg.SIGTERM, sg.SIGHUP) if one else (sg.SIGINT,):
                with self.subTest(f"{label}: accepted, then stopped by {sig.name}"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env, mark = folder(td)
                    with _v29_held(slurm, env, cmd) as p:
                        os.killpg(p.pid, sig)
                        self.assertNotEqual(p.wait(timeout=120), 0)
                    self._once(slurm, run, mark, env, cmd, sig.name)
                    rc, said = _v28_job(drv, slurm, "700001")
                    self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)
                    if suite is None:
                        self.assertEqual(_rsh(env, "summary").returncode, 0, "the folder is a launched one")
            with self.subTest(f"{label}: accepted, sbatch says it failed"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                (slurm.d / "mode").write_text("lost\n", encoding="utf-8")
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, "job_id=700001" in p.stdout), (0, True), p.stdout[-600:])
                self._once(slurm, run, mark, env, cmd, "lost")
            with self.subTest(f"{label}: accepted, then the command is killed at once"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                with _v29_held(slurm, env, cmd) as p:
                    os.killpg(p.pid, sg.SIGKILL)
                    p.wait(timeout=120)
                self.assertEqual((mark.exists(), (run / _V29_LOCK).is_dir()), (False, True))
                q = _rsh(env, *cmd)
                self.assertEqual((q.returncode, slurm.submitted()), (2, ["700001"]), q.stdout[-600:])
                if suite is not None:
                    self.assertIn("r3_run.sh release", q.stdout.strip().splitlines()[-1])
                (slurm.d / "silent").touch()
                q = _rsh(env, "release")
                self.assertEqual((q.returncode, (run / _V29_LOCK).is_dir()), (2, True), q.stdout[-300:])
                (slurm.d / "silent").unlink()
                q = _rsh(env, "release")
                self.assertEqual(q.returncode, 0, q.stdout[-300:])
                self.assertIn("700001", q.stdout)
                self._once(slurm, run, mark, env, cmd, "released")
            for sig in (sg.SIGTERM, sg.SIGKILL) if one else (sg.SIGTERM,):
                with self.subTest(f"{label}: stopped by {sig.name} before anything was accepted"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env, mark = folder(td)
                    with _v29_held(slurm, env, cmd, "before") as p:
                        os.killpg(p.pid, sig)
                        p.wait(timeout=120)
                    self.assertEqual((slurm.submitted(), mark.exists()), ([], False))
                    if sig == sg.SIGKILL:
                        self.assertEqual(_rsh(env, "release").returncode, 0)
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
                    self._once(slurm, run, mark, env, cmd, "submitted later")
            if not one:
                continue
            with self.subTest("refused by the scheduler: nothing stays, the same command submits later"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                (slurm.d / "mode").write_text("refuse\n", encoding="utf-8")
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted(), mark.exists(), (run / _V29_LOCK).exists()), (2, [], False, False), p.stdout[-600:])
                self.assertIn("STOP sbatch submission failed (rc=1)", p.stdout)
                (slurm.d / "mode").unlink()
                self.assertEqual(_rsh(env, *cmd).returncode, 0)
                self._once(slurm, run, mark, env, cmd, "later")
            with self.subTest("accepted, an error, and the queue does not answer either"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                (slurm.d / "mode").write_text("lost_silent\n", encoding="utf-8")
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, mark.exists(), (run / _V29_LOCK).is_dir()), (2, False, True), p.stdout[-600:])
                self.assertIn("r3_run.sh release", p.stdout.strip().splitlines()[-1])
                (slurm.d / "silent").unlink()
                self.assertEqual((_rsh(env, *cmd).returncode, slurm.submitted()), (2, ["700001"]))
                self.assertEqual(_rsh(env, "release").returncode, 0)
                self._once(slurm, run, mark, env, cmd, "released")
            with self.subTest("the number cannot be written down: said, and nothing more is submitted until it is"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                mark.mkdir()
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, (run / _V29_LOCK).is_dir()), (2, True), p.stdout[-600:])
                self.assertIn("700001", p.stdout.strip().splitlines()[-1])
                self.assertEqual((_rsh(env, *cmd).returncode, _rsh(env, "release").returncode, slurm.submitted()), (2, 2, ["700001"]))
                mark.rmdir()
                self.assertEqual(_rsh(env, "release").returncode, 0)
                self._once(slurm, run, mark, env, cmd, "released")
            with self.subTest("a lock removed by hand: the queue still knows the job by its name"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                with _v29_held(slurm, env, cmd) as p:
                    os.killpg(p.pid, sg.SIGKILL)
                    p.wait(timeout=120)
                shutil.rmtree(run / _V29_LOCK, ignore_errors=True)
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
                self._once(slurm, run, mark, env, cmd, "found by its name")
            with self.subTest("a command that is refused before it submits leaves nothing; release with nothing open"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env, mark = folder(td)
                slurm.queued(_V28_LAUNCH, "RUNNING")
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, (run / _V29_LOCK).exists(), slurm.submitted()), (2, False, []))
                self.assertIn("(rc=2)", p.stdout.strip().splitlines()[-1], "the evaluator's own exit code")
                self.assertEqual(_rsh(env, "release").returncode, 0)

    def test_161_status_says_that_the_accounting_could_not_be_stored(self) -> None:
        """R3V8C-P202 (Codex status.py): neither the new round nor the older file could be renamed; status printed the new
        state with rc 0, and the older TIMEOUT stayed as the current answer of the folder.  Expected: status fails and
        says so, and the older state gives no permission."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), _v28_cut(drv, ["R1"]))
            slurm.over(_V28_LAUNCH, "TIMEOUT")
            self.assertEqual((_rsh(env, "status").returncode, drv.load_accounting(out)), (0, {_V28_LAUNCH: "TIMEOUT"}))
            slurm.queued(_V28_LAUNCH, "RUNNING")
            _mkexe(slurm.fake.bin / "mv", 'case "$*" in *job_accounting.txt*) exit 1 ;; esac\nexec /bin/mv "$@"\n')
            p = _rsh(env, "status")
            self.assertEqual(p.returncode, 2, p.stdout)
            self.assertIn("STOP", p.stdout)
            self.assertEqual(_v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", aid)[0], 2)
            p = _rsh(env, "rerun", "--arm", aid, *_V28_GO)
            self.assertEqual((p.returncode, slurm.submitted(), (run / _V29_LOCK).exists()), (2, [], False), p.stdout[-600:])
            (slurm.fake.bin / "mv").unlink()
            slurm.over(_V28_LAUNCH, "TIMEOUT")
            with self.subTest("control: stored again"):
                self.assertEqual((_rsh(env, "status").returncode, drv.load_accounting(out)), (0, {_V28_LAUNCH: "TIMEOUT"}))


def _v29_stand_in(_n: int) -> bool:
    """In a pool worker: is the arm function the stand-in of the process that made the pool?  Nothing is run."""
    return _drv().run_r3_arm.__qualname__ == "_v27_arm.<locals>.arm"


class TestR3V29Records(unittest.TestCase):
    """R3V8C-P101 (the worker's side) · P102 · P103 · P201."""

    def test_157_a_worker_removes_only_what_it_made(self) -> None:
        """Codex probes C: two jobs of one attempt; the start of the first fails at one storage operation while a second
        process makes and finishes the same attempt, and the first removed the finished records.  Expected, for every
        storage operation of a worker and whether it fails or not: a finished attempt keeps every byte, the worker
        that did not make the folder computes nothing and leaves nothing of its own.  v2.9.3 (R3V9C-P102): also when the operation is
        done and only its answer comes after the other one's whole way."""
        import errno
        drv = _drv()
        aid, spec = drv.spec_by_tag()["R9"]["arm_id"], drv.spec_by_tag()["R9"]
        limit = _v2_att(drv, "R9", 1, vals=s202_values(), env=drv.env_record(), cause="TIME_LIMIT",
                        core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
        for exc, after in ((None, False), (OSError(errno.ENOSPC, "synthetic"), False), (OSError(errno.EIO, "synthetic"), False), (MemoryError("synthetic"), False),
                           (None, True), (OSError(errno.EIO, "synthetic"), True)):
            name = "nothing fails" if exc is None else errno.errorcode[exc.errno] if isinstance(exc, OSError) else "MemoryError"
            name += ", the answer is late" if after else ""
            finished = 0
            for k in range(1, 80):
                with tempfile.TemporaryDirectory() as td:
                    out, back = Path(td) / "out", Path(td) / "returned"
                    _v2_write(drv, out, {"R9": [limit]})
                    before, seen = _v28_snap(out / aid), []

                    def other():
                        rc = _v27_child(lambda: 0 if drv._run_one_worker((spec, str(out), 2, None))[1] == "COMPLETE" else 3)
                        seen.append((rc, _v28_snap(out / aid), back.is_file()))
                        back.unlink(missing_ok=True)
                        if exc is not None:
                            raise exc
                    res, log = TestR3V28Start._work(drv, out, "R9", 2, TestR3V28Start._failing(drv, k, other, after), back)
                    if not seen:
                        break
                    now = _v28_snap(out / aid)
                    with self.subTest(f"{name} at storage operation {k}"):
                        if seen[0][0] == 0:
                            finished += 1
                            done = {f: h for f, h in seen[0][1].items() if f.startswith("attempt_")}
                            self.assertIn("attempt_2/" + drv.RECEIPT_NAME, done)
                            self.assertEqual(now, done, "the finished attempt, and nothing else")
                            self.assertEqual((res in ("NOT_STARTED", "REFUSED_EXISTS"), back.is_file()), (True, False), log)
                        elif res == "NOT_STARTED":
                            self.assertEqual((now, back.is_file()), (before, False), log)
                        fin = drv.resolve_suite(drv.load_out(out), accounting={})["per_arm"][aid]
                        if seen[0][0] == 0 or res == "COMPLETE":
                            self.assertEqual(fin["class"], drv.CLASS_OK, (res, fin.get("tech_reasons")))
            self.assertGreaterEqual(finished, 4, name)

    def test_158_a_restored_folder_says_what_the_source_says(self) -> None:
        """Codex probes B: a worker stopped after it had made the attempt folder and before its first record; the partial
        bundle holds files only, so the restored folder had no attempt 2 and allowed the run the source refuses.
        Expected: verdict, attempts, class and permission of all nine arms are the same in the restored folder; a
        folder for which that cannot be is refused with its cause, never bundled as if it were whole."""
        drv = _drv()
        spec = drv.spec_by_tag()["R8"]
        aid = spec["arm_id"]
        cur = drv.env_record()

        def cut(attempt):
            def act(out):
                with _v27_arm(drv), mock.patch.object(drv.AttemptWriter, "write", side_effect=SystemExit(67)):
                    try:
                        drv._run_one_worker((spec, str(out), attempt, None))
                    except SystemExit:
                        pass
                self.assertEqual([f.name for f in (out / aid / f"attempt_{attempt}").iterdir()], [drv.OWNER_NAME])
            return act

        def temp_only(out):
            (out / aid / "attempt_2").mkdir()
            (out / aid / "attempt_2" / ".run_record.json.4242.tmp").write_text("{", encoding="utf-8")

        def note_only(out):
            _v2_write(drv, out, {"R8": [_v2_att(drv, "R8", 2, env=cur)]})
            shutil.rmtree(out / aid / "attempt_2")

        def edited(out):
            p = out / aid / "attempt_1" / drv.RUN_RECORD_NAME
            p.write_bytes(p.read_bytes() + b" ")

        def odd_folder(out):
            (out / "S3B0R3_OTHER").mkdir()

        done = _v28_done(drv, [t for t in TAGS if t != "R8"])
        cases = (("control: cut by the wall time", _v28_cut(drv, ["R8"], env=cur), lambda out: None, True),
                 ("the second attempt has no record", _v28_cut(drv, ["R8"], env=cur), cut(2), False),
                 ("the first attempt has no record", {}, cut(1), False),
                 ("the second attempt holds a cut temporary file only", _v28_cut(drv, ["R8"], env=cur), temp_only, False),
                 ("the hash note of a removed attempt", _v28_cut(drv, ["R8"], env=cur), note_only, False),
                 ("an edited record", _v28_cut(drv, ["R8"], env=cur), edited, False))
        for label, arm, act, allowed in cases:
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                out = root / "out"
                _v2_write(drv, out, {**done, **arm})
                (out / drv.ACCOUNTING_NAME).write_text(f"{_V28_LAUNCH} TIMEOUT\n", encoding="utf-8")
                act(out)
                kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": []}
                self.assertEqual(drv.make_bundle(dest=root / "f.tgz", partial=False, **kw)[0], 2, "never a formal bundle")
                rc, line = drv.make_bundle(dest=root / "p.tgz", partial=True, **kw)
                self.assertEqual(rc, 0, line)
                with tarfile.open(root / "p.tgz", "r:gz") as tf:
                    tf.extractall(root / "back", filter="data")
                here, there = _v29_state(drv, out), _v29_state(drv, root / "back")
                self.assertEqual(there, here)
                self.assertIs(here["R8"][3], allowed)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            _v2_write(drv, out, {**done, **_v28_done(drv, ["R8"])})
            kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": [], "partial": True}
            with self.subTest("a folder that is no arm of the registration: refused, not left out"):
                odd_folder(out)
                rc, line = drv.make_bundle(dest=root / "p.tgz", **kw)
                self.assertEqual((rc, (root / "p.tgz").exists()), (2, False), line)
                self.assertIn("S3B0R3_OTHER", line)
                (out / "S3B0R3_OTHER").rmdir()
                self.assertEqual(drv.make_bundle(dest=root / "p.tgz", **kw)[0], 0)
                (root / "p.tgz").unlink()
            with self.subTest("anything lost on the way into the archive is refused"):
                cut(2)(out)
                real = drv.hygiene_scan_dir

                def lose(stage, **k):
                    shutil.rmtree(Path(stage) / aid / "attempt_2", ignore_errors=True)
                    return real(stage, **k)
                with mock.patch.object(drv, "hygiene_scan_dir", lose):
                    rc, line = drv.make_bundle(dest=root / "p.tgz", **kw)
                self.assertEqual((rc, (root / "p.tgz").exists()), (2, False), line)

    def test_159_a_first_run_needs_the_whole_record_of_the_others(self) -> None:
        """Codex probes A: an arm that never started; the job number (or the environment key) in the run record of another
        arm was edited, its hash note untouched - that arm is closed, and its edited record gave the first run its
        permission.  Expected: one attempt of any arm whose records, pin or environment cannot be confirmed = no first
        run, no submission, no folder.  An arm's own rerun does not depend on another arm's records."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        cur = drv.env_record()
        rest = [t for t in TAGS if t not in ("R7", "R8")]

        def rec(out):
            return out / ids["R8"] / "attempt_1" / drv.RUN_RECORD_NAME

        def edit(mut):
            def act(out):
                o = json.loads(rec(out).read_text(encoding="utf-8"))
                mut(o)
                rec(out).write_text(json.dumps(o) + "\n", encoding="utf-8")
            return act

        def blank(out):   # recorded as unknown by the worker itself: nothing is edited
            shutil.rmtree(out / ids["R8"])
            _v2_write(drv, out, _v28_cut(drv, ["R8"], env={**cur, "numpy_version": None}, job="901112"))
        same, old = _v28_cut(drv, ["R8"], env=cur, job="901111"), _v28_cut(drv, ["R8"], env=_V2_OLD_ENV, job="901112")
        done = _v28_done(drv, ["R8"], env=cur, job="901112")
        cases = (("the job number edited", same, edit(lambda o: o.update(job_id="901112"))),
                 ("the environment key edited", old, edit(lambda o: o.update(env_key=drv.env_key(cur)))),
                 ("the pin edited", done, edit(lambda o: o.update(input_pin="0" * 64))),
                 ("one blank more at the end of a receipt", done, lambda out: (out / ids["R8"] / "attempt_1" / drv.RECEIPT_NAME).write_bytes(
                     (out / ids["R8"] / "attempt_1" / drv.RECEIPT_NAME).read_bytes() + b" ")),
                 ("a receipt removed", done, lambda out: (out / ids["R8"] / "attempt_1" / drv.RECEIPT_NAME).unlink()),
                 ("the hash note removed", done, lambda out: _v27_hashes(out / ids["R8"] / "attempt_1").unlink()),
                 ("the hash note unreadable", done, lambda out: _v27_hashes(out / ids["R8"] / "attempt_1").write_text("{", encoding="utf-8")),
                 ("the attempt folder removed, its hash note left", done, lambda out: shutil.rmtree(out / ids["R8"] / "attempt_1")),
                 ("an attempt without any record", {}, lambda out: (out / ids["R8"] / "attempt_1").mkdir(parents=True)),
                 ("a software environment that was not recorded", done, blank),
                 ("the start record of a cut run removed: its note reads as a write that never landed", same, lambda out: rec(out).unlink()),
                 ("the start record of a run in another pin and environment made unreadable", old, lambda out: rec(out).write_text("{", encoding="utf-8")),
                 ("a folder that is no arm of the registration", done, lambda out: shutil.copytree(out / ids["R8"], out / "S3B0R3_OTHER")))
        for label, arm, act in cases:
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v28_folder(drv, Path(td), {**_v28_done(drv, rest, env=cur, job="901112"), **arm}, launch="901112")
                slurm.over("901112", "COMPLETED")
                act(out)
                (out / drv.ACCOUNTING_NAME).write_text("901111 RUNNING\n901112 COMPLETED\n", encoding="utf-8")
                ra = drv.rerun_allowed(drv.load_out(out), ids["R7"], accounting=drv.load_accounting(out))
                why = "UNEXPECTED_ARM_FOLDER" if label.startswith("a folder that is no arm") else "OTHER_ARM_RECORDS_NOT_CLEAN"
                self.assertEqual((ra["allowed"], ra.get("reason")), (False, why), ra)
                self.assertEqual(_v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", ids["R7"])[0], 2)
                # v2.9.1: a refusal beside an attempt without any record looks again for two minutes before it stands (test_174)
                with _v27_arm(drv, job="901113"), mock.patch.object(drv, "START_WAIT_S", 0.0, create=True):
                    rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", ids["R7"]])
                self.assertEqual((rc, (out / ids["R7"]).exists()), (2, False))
                if label in ("the job number edited", "the environment key edited"):
                    p = _rsh(env, "rerun", "--arm", ids["R7"], *_V28_GO)
                    self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-600:])
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), {**_v28_done(drv, rest, env=cur, job="901112"), **done}, launch="901112")
            slurm.over("901112", "COMPLETED")
            with self.subTest("control: nothing edited"):
                p = _rsh(env, "rerun", "--arm", ids["R7"], *_V28_GO)
                self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
                rc, said = _v28_job(drv, slurm, "700001")
                self.assertEqual((rc, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), said)
        with self.subTest("only a folder that is no arm of the registration"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, done)
            (out / ids["R8"]).rename(out / "S3B0R3_OTHER")
            self.assertIs(drv.rerun_allowed(drv.load_out(out), ids["R7"], accounting={"901112": "COMPLETED"})["allowed"], False)
        with self.subTest("an arm's own rerun stands on its own records"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {**_v28_done(drv, rest, env=cur), **_v28_cut(drv, ["R7"], env=cur), **_v28_done(drv, ["R8"], env=cur)})
            rec(out).write_bytes(rec(out).read_bytes() + b" ")
            ra = drv.rerun_allowed(drv.load_out(out), ids["R7"], accounting={_V28_LAUNCH: "TIMEOUT"})
            self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2), ra)

    def test_163_the_stand_in_arm_reaches_every_worker(self) -> None:
        """agy P102: with Python 3.14's default the nine workers of a replay script imported the tool anew and began to
        integrate the registered arms, seven of them with the gate seed.  Expected: inside the stand-in a pool forks,
        whatever the default of the interpreter is - in this module and in the loader of the attack scripts.  The
        workers here only say which arm function they have."""
        drv = _drv()

        def ask(method):
            multiprocessing.set_start_method(method, force=True)
            with _v27_arm(drv):
                with drv.concurrent.futures.ProcessPoolExecutor(max_workers=2) as ex:
                    return 0 if list(ex.map(_v29_stand_in, range(4))) == [True] * 4 else 3
        for method in ("fork", "forkserver", "spawn"):
            with self.subTest(method):
                self.assertEqual(_v27_child(lambda m=method: ask(m)), 0)
        with self.subTest("the attack scripts' loader asks for it by name as well"):
            txt = (README.parent / "v27/preattack_20261222/cx/common.py").read_text(encoding="utf-8")
            self.assertIn('mp_context=multiprocessing.get_context("fork")', txt)
            self.assertIn('mock.patch.object(concurrent.futures, "ProcessPoolExecutor", pool)', txt)

    def test_162_a_damaged_record_says_nothing_about_other_attempts(self) -> None:
        """agy P201: the accounting states a rerun was allowed on are noted in its run record and count for the attempts
        before it; edited after it was written, that note changed the class of the first runs in the summary (a tool
        fault read as a wall-time stop, the old run eligible for an environment change).  Expected: the damaged record
        is named, and the first runs read as they do without it.  agy P202: a summary that is cut is named by
        --verify-out like every other defect."""
        drv = _drv()
        aid = drv.spec_by_tag()["R1"]["arm_id"]

        def told(out):
            ev = drv.evaluate_r3(drv.load_out(out), accounting=drv.load_accounting(out))
            ch = ev.get("environment_change") or {}
            return ev["verdict"], ch.get("eligible"), (ch.get("errors") or [])[:1], ((ch.get("old_run") or {}).get("R1") or {}).get("class")
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            cut = _v28_cut(drv, TAGS, env=_V2_OLD_ENV)
            _v2_write(drv, out, {t: [*a, _v24_new(drv, t, env=drv.env_record())] for t, a in cut.items()})
            (out / drv.ACCOUNTING_NAME).write_text(f"{_V28_LAUNCH} COMPLETED\n", encoding="utf-8")   # a tool fault of the first runs
            before = told(out)
            self.assertEqual(before[0:2], (drv.VERDICT_TECH, False))
            p = out / aid / "attempt_2" / drv.RUN_RECORD_NAME
            o = json.loads(p.read_text(encoding="utf-8"))
            o["earlier_job_states"] = {_V28_LAUNCH: "TIMEOUT"}
            p.write_text(json.dumps(o) + "\n", encoding="utf-8")
            a1, a2 = drv.load_out(out)[aid]
            self.assertEqual((a1["job_states"], a2["binding"]["faults"]), ({}, [f"RECORD_HASH_MISMATCH:{drv.RUN_RECORD_NAME}"]))
            self.assertEqual(told(out)[0:2], before[0:2])
        with self.subTest("a summary that is cut"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, _v28_done(drv, TAGS))
            drv.make_summary(out, wall_s=0)
            self.assertEqual(_v27_cli(drv, "--verify-out", "--out", str(out))[0], 0)
            p = out / drv.SUMMARY_NAME
            p.write_bytes(p.read_bytes()[:200])
            rc, said = _v27_cli(drv, "--verify-out", "--out", str(out))
            self.assertEqual((rc, json.loads(said)), (2, {"pass": False, "errors": ["summary_unreadable:JSONDecodeError"]}))

    def test_160_a_number_no_float_holds_is_a_damaged_record(self) -> None:
        """Codex probes E · paths: 1e400 is read as infinity; every command that then wrote the value down ended with an
        exception instead of its answer.  Expected: such a number makes the record unreadable, and every command gives
        its ordinary answer.  Ordinary numbers are read as before."""
        drv = _drv()
        aid = drv.spec_by_tag()["R8"]["arm_id"]
        big = "1" + "0" * 400

        def put(path, keys, token):
            o = json.loads(path.read_text(encoding="utf-8"))
            at = o
            for k in keys[:-1]:
                at = at[k]
            at[keys[-1]] = "\0here\0"
            path.write_text(json.dumps(o).replace(json.dumps("\0here\0"), token), encoding="utf-8")
        for token in ("1e400", "-1e400", big, "-" + big):
            for label, name, keys in (("hash note", None, ("schema",)), ("run record", drv.RUN_RECORD_NAME, ("env_change_reason",)),
                                      ("run record, a number", drv.RUN_RECORD_NAME, ("attempt",)), ("receipt", drv.RECEIPT_NAME, ("elapsed_s",)),
                                      ("summary", drv.SUMMARY_NAME, ("wall_s",))):
                with self.subTest(f"{label} {token[:8]}"), tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    out = root / "out"
                    _v2_write(drv, out, _v28_done(drv, TAGS))
                    drv.make_summary(out, wall_s=0)
                    at = out / aid / "attempt_1"
                    put(out / name if name == drv.SUMMARY_NAME else at / name if name else _v27_hashes(at), keys, token)
                    whole = name == drv.SUMMARY_NAME
                    got = {}
                    for cmd in (("--verify-out",), ("--evaluate-only",), ("--rerun-check", "--arm", aid), ("--env-change-check",)):
                        try:
                            got[cmd[0]] = _v28_cli(drv, *cmd, "--out", str(out))
                        except Exception as exc:  # noqa: BLE001 - the finding
                            got[cmd[0]] = (type(exc).__name__, "")
                    self.assertEqual({c: r[0] for c, r in got.items()},
                                     {"--verify-out": 2, "--evaluate-only": 0, "--rerun-check": 2, "--env-change-check": 2})
                    self.assertEqual(json.loads(got["--evaluate-only"][1])["verdict"], drv.VERDICT_PASS if whole else drv.VERDICT_TECH)
                    kw = {"out_dir": out, "run_dir": root, "extra_paths": [], "deny_tokens": []}
                    self.assertEqual(drv.make_bundle(dest=root / "p.tgz", partial=True, **kw)[0], 0)
                    self.assertEqual(drv.make_bundle(dest=root / "f.tgz", partial=False, **kw)[0], 2)
            with self.subTest(f"the reason of a nine-arm change {token[:8]}"), tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                cut = _v28_cut(drv, TAGS, env=_V2_OLD_ENV)
                _v2_write(drv, out, {t: [*a, _v24_new(drv, t, env=drv.env_record())] for t, a in cut.items()})
                (out / drv.ACCOUNTING_NAME).write_text(f"{_V28_LAUNCH} TIMEOUT\n", encoding="utf-8")
                self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)
                put(out / aid / "attempt_2" / drv.RUN_RECORD_NAME, ("env_change_reason",), token)
                got = {}
                for cmd in (("--verify-out",), ("--evaluate-only",), ("--rerun-check", "--arm", aid), ("--env-change-check",)):
                    try:
                        got[cmd[0]] = _v28_cli(drv, *cmd, "--out", str(out))
                    except Exception as exc:  # noqa: BLE001 - the finding
                        got[cmd[0]] = (type(exc).__name__, "")
                self.assertEqual({c: r[0] for c, r in got.items()},
                                 {"--verify-out": 2, "--evaluate-only": 0, "--rerun-check": 2, "--env-change-check": 2})
                self.assertEqual(json.loads(got["--evaluate-only"][1])["verdict"], drv.VERDICT_TECH)
        with self.subTest("ordinary numbers are read as before"):
            for v in (1.7976931348623157e308, -1.7976931348623157e308, 5e-324, 0.1, -0.0, 0, 2 ** 63 - 1, -(2 ** 63), 1e22, 123456789012345678):
                raw = json.dumps({"x": v}).encode()
                self.assertEqual(repr(drv._loads_json_strict(raw)), repr(json.loads(raw)))


# ---------------------------------------------------------------------------
# Tool v2.9.1 (2026-12-22): the attack review of v2.9 (docs/reviews/coating_stage3b0_r3_run_20261216/v29/attack_20261222/
# REPORT.md, ledger CA29-01 ... 08).  No wrong verdict was found.  Only the command that submits a job wrote its number down: cut
# at the wrong moment, a finished or cut job could not be reached any more (CA29-01 / 02 / 03).  Honest commands blocked each other
# (CA29-04 / 06), one storage error closed an arm (CA29-05 / 07), some messages misled (CA29-08).  Tests first.  Every arm function
# here is the stand-in: no MPM step is run.
# ---------------------------------------------------------------------------

_V291_NOTHING = "nothing was computed - the same command may be given again"
_V291_SLEEP = time.sleep   # the real one, also where a test stands in for it


def _v291_until(what, seconds: float = 20.0) -> bool:
    """Wait until what() is true (what another process does); False = it never was."""
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        if what():
            return True
        _V291_SLEEP(0.02)
    return bool(what())


def _v291_argv(slurm: _V28Slurm, jid: str) -> list[str]:
    import shlex
    argv = shlex.split(next(ln for ln in slurm.script(jid).splitlines() if " --run " in ln))
    argv = argv[argv.index("--run"):]
    argv[argv.index("--workers") + 1] = "1"
    return argv


def _v291_node_lost(drv, slurm: _V28Slurm, jid: str) -> None:
    """The submitted job starts and its node is lost while its arms compute: the job's own way up to every arm's start record, then
    no ending and no summary."""
    def started(task):
        spec, out, attempt, reason, states = task
        at = Path(out) / spec["arm_id"] / f"attempt_{attempt}"
        at.mkdir(parents=True)
        drv.AttemptWriter(at).write(drv.RUN_RECORD_NAME, drv.build_run_record(
            spec["arm_id"], attempt=attempt, cause="STARTED", env_key=drv.env_key(drv.env_record()), input_pin=drv.code_pin(),
            job_id=os.environ["SLURM_JOB_ID"], env_change_reason=reason, earlier_job_states=states))
        return spec["arm_id"], "LOST"
    with mock.patch.object(drv, "_run_one_worker", started), mock.patch.object(drv, "make_summary", side_effect=SystemExit(137)):
        try:
            _v28_job(drv, slurm, jid)
        except SystemExit:
            pass


def _v291_no_room(slurm: _V28Slurm, env: dict, cmd, act=None) -> tuple[int, str]:
    """The runner command; from the moment its job was accepted it cannot write one byte into any file: a file size limit of 0 on
    this one process - the file is made and stays empty, the write reports an error, as on a full disk.  act: done at that moment
    instead (nothing is limited then)."""
    import resource
    for name in ("reached", "release"):
        (slurm.d / name).unlink(missing_ok=True)
    (slurm.d / "mode").write_text("hold\n", encoding="utf-8")
    p = subprocess.Popen(["bash", str(RUNNER), *cmd], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                         restore_signals=False)   # SIGXFSZ stays ignored, as in this process: an error, no signal
    try:
        _v291_until(lambda: (slurm.d / "reached").exists() or p.poll() is not None)
        (slurm.d / "mode").unlink()
        if act is not None:
            act()
        elif p.poll() is None:
            resource.prlimit(p.pid, resource.RLIMIT_FSIZE, (0, resource.RLIM_INFINITY))
    finally:
        (slurm.d / "release").touch()
        said = p.communicate(timeout=120)[0]
    return p.returncode, said


class TestR3V291Submission(unittest.TestCase):
    """CA29-01 · 02 · 03 · 06 · 08: a job writes its own number into the marker of its submission before it does anything else, or
    does nothing at all.  So whatever was computed has its job's number in the run folder, of two jobs of one submission one
    computes, and a submission without a number has computed nothing."""

    @staticmethod
    def _kinds(drv) -> list:
        """(label, the records before it (None = nothing launched yet), the runner command, its marker, the arms and the attempt)"""
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        names = {"the launch": ("jobid.txt", TAGS, 1), "one arm": (f"rerun_{ids['R1']}_attempt_2.jobid", ("R1",), 2),
                 "the nine-arm change": ("rerun_env.jobid", TAGS, 2)}
        return [*((label, suite, cmd, *names[label]) for label, suite, cmd in _v29_kinds(drv)),
                ("a late first run", _v28_done(drv, [t for t in TAGS if t != "R4"]), ("rerun", "--arm", ids["R4"], *_V28_GO),
                 f"rerun_{ids['R4']}_attempt_1.jobid", ("R4",), 1)]

    @staticmethod
    def _has(mark: Path) -> str | None:
        return mark.read_bytes().decode("latin-1") if mark.is_file() else None

    @staticmethod
    def _cut(slurm, env, cmd) -> None:
        """The command is killed at once after its job was accepted: the lock stays, nobody has written the number down."""
        import signal as sg
        with _v29_held(slurm, env, cmd) as p:
            os.killpg(p.pid, sg.SIGKILL)
            p.wait(timeout=120)

    @staticmethod
    def _jobs(drv, out: Path, tags, att: int) -> set:
        """The job numbers in the run records of these attempts."""
        return {json.loads(f.read_text(encoding="utf-8"))["job_id"] for t in tags
                for f in [out / drv.spec_by_tag()[t]["arm_id"] / f"attempt_{att}" / drv.RUN_RECORD_NAME]}

    def test_164_a_finished_job_nobody_wrote_down(self) -> None:
        """CA29-01 (a1): sbatch had accepted the job, the command was cut before it could write the number down, and the job was
        over before 'release' asked the queue.  'release' said that there had been no such job; summary, bundle and rerun
        refused the nine finished arms ('nothing was launched from this folder').  Expected: the job itself wrote its number down
        before it read the results folder; every command goes on from it."""
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv):
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                self._cut(slurm, env, cmd)
                self.assertEqual((self._has(run / name), (run / _V29_LOCK).is_dir()), (None, True))
                real, first = drv.load_out, []

                def read(d):
                    first.append(self._has(run / name))
                    return real(d)
                with mock.patch.object(drv, "load_out", read):
                    rc, said = _v28_job(drv, slurm, "700001")
                self.assertEqual((rc, self._has(run / name)), (0, "700001\n"), "what was computed has its job's number: " + said)
                self.assertEqual(first[0], "700001\n", "written before the results folder was read")
                slurm.over("700001", "COMPLETED")
                if label == "one arm":   # the number is enough, whether the queue answers or not
                    (slurm.d / "silent").touch()
                p = _rsh(env, "release")
                (slurm.d / "silent").unlink(missing_ok=True)
                self.assertEqual((p.returncode, (run / _V29_LOCK).exists()), (0, False), p.stdout[-400:])
                self.assertIn("700001", p.stdout.strip().splitlines()[-1])
                self.assertIn("state=LEFT_QUEUE_ACCOUNTING_COMPLETED", _rsh(env, "status").stdout)
                for c in ("summary", "bundle", "bundle-partial"):
                    p = _rsh(env, c)
                    self.assertEqual(p.returncode, 0, (c, p.stdout[-400:]))
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-400:])
                self.assertEqual((_v28_verdict(drv, out), self._jobs(drv, out, tags, att)), (drv.VERDICT_PASS, {"700001"}))
                self.assertEqual([f.name for f in run.iterdir() if f.name.startswith((".jobid", ".rerun")) or ".new" in f.name], [])
        with self.subTest("a job that starts and ends while the queue is asked"), tempfile.TemporaryDirectory() as td:
            label, suite, cmd, name, tags, att = self._kinds(drv)[1]
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            self._cut(slurm, env, cmd)
            sq = slurm.fake.bin / "squeue"
            hook = f'\ncase "$*" in *"-n "*) echo 700001 > "{run / name}"; exit 0 ;; esac\n'
            sq.write_text(sq.read_text(encoding="utf-8").replace("\n", hook, 1), encoding="utf-8")
            p = _rsh(env, "release")
            self.assertEqual((p.returncode, p.stdout.strip().splitlines()[-1]), (0, "RELEASED the open submission was made: job 700001"))

    def test_165_a_cut_job_nobody_wrote_down(self) -> None:
        """CA29-01 (a1 killed_nodefail · a5 · a14): the same, and the job was cut (time limit, node, cancelled, memory) with the
        start records of its arms on disk.  Nobody asked for the end of that job, so its arms read as a tool fault: no rerun,
        also not in a fixed tool.  Expected: the job's end is asked for by its number, and a first attempt gets its rerun."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        for label, suite, cmd, name, tags, att in self._kinds(drv):
            for state in ("TIMEOUT", "NODE_FAIL", "CANCELLED", "OUT_OF_MEMORY") if label == "the launch" else ("NODE_FAIL",):
                with self.subTest(f"{label}: {state}"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                    self._cut(slurm, env, cmd)
                    _v291_node_lost(drv, slurm, "700001")
                    self.assertEqual((self._jobs(drv, out, tags, att), self._has(run / name)), ({"700001"}, "700001\n"))
                    slurm.over("700001", state)
                    p = _rsh(env, "release")
                    self.assertEqual((p.returncode, (run / _V29_LOCK).exists()), (0, False), p.stdout[-400:])
                    self.assertEqual(_rsh(env, "status").returncode, 0)
                    res = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"]
                    self.assertEqual({res[ids[t]]["class"] for t in tags}, {drv.CLASS_TECH_RESOURCE})
                    p = _rsh(env, "rerun", "--arm", ids[tags[0]], *_V28_GO)
                    if att == 1:
                        self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001", "700002"]), p.stdout[-600:])
                        rc, said = _v28_job(drv, slurm, "700002")
                        now = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids[tags[0]]]
                        self.assertEqual((rc, now["class"]), (0, drv.CLASS_OK), said)
                    else:   # its second attempt was cut as well: closed, whoever knows the number
                        self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
                    self.assertEqual(_rsh(env, "bundle-partial").returncode, 0)

    def test_166_a_job_the_queue_shows_too_late(self) -> None:
        """CA29-02 (a9 · a2): the command ended, or 'release' was given, while its sbatch was still at work: the queue had no such
        job yet, the lock was given back, the job was accepted a moment later.  For the launch nothing could record it
        ('start' stops at its own same-name check, 'release' needs a lock); over, it was the end of the folder (CA29-01).
        Expected: no second submission while it waits, 'start' says how its number comes, and it does when the job starts."""
        import signal as sg
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv)[:2]:
            for how in (sg.SIGTERM, sg.SIGKILL):
                for then in ("it runs", "it is cancelled while it waits"):
                    if label != "the launch" and (how == sg.SIGKILL or then != "it runs"):
                        continue
                    with self.subTest(f"{label}: the command ended by {how.name}, {then}"), tempfile.TemporaryDirectory() as td:
                        slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                        with _v29_held(slurm, env, cmd, "before") as p:
                            os.kill(p.pid, how)   # the runner's own process only; its sbatch goes on
                            p.wait(timeout=120)
                            if how == sg.SIGKILL:
                                self.assertEqual(_rsh(env, "release").returncode, 0)
                            self.assertEqual((slurm.submitted(), (run / _V29_LOCK).exists()), ([], False))
                            (slurm.d / "release").touch()
                            told = p.stdout.read()   # until its sbatch has ended as well
                        self.assertTrue(_v291_until(lambda s=slurm: (s.d / "queue_700001").exists()))
                        waits = _rsh(env, *cmd)
                        self.assertEqual((waits.returncode, slurm.submitted()), (2, ["700001"]), waits.stdout[-600:])
                        if then == "it runs":
                            rc, said = _v28_job(drv, slurm, "700001")
                            self.assertEqual((rc, self._has(run / name)), (0, "700001\n"), said)
                            slurm.over("700001", "COMPLETED")
                            self.assertIn("state=LEFT_QUEUE_ACCOUNTING_COMPLETED", _rsh(env, "status").stdout)
                            p = _rsh(env, "bundle")
                            self.assertEqual((p.returncode, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), p.stdout[-400:])
                        else:
                            slurm.over("700001", "CANCELLED")
                            p = _rsh(env, *cmd)
                            self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001", "700002"]), p.stdout[-600:])
                        if label == "the launch":
                            self.assertRegex(waits.stdout, r"FAIL queue: 1 job\(s\) named .* writes its own number .* when it starts")
                        if how == sg.SIGTERM:
                            self.assertIn(_V291_NOTHING, told, "what the ended command says of itself")

    def _two(self, drv, td: str, suite, cmd, name: str, cut: bool) -> tuple:
        """Two jobs of one submission: the first command is killed inside sbatch, 'release' is told that there is no such job, the
        same command is given again (job 700001), and only then the first sbatch is accepted (job 700002).  cut = the second
        command is killed as well before it could write its number down."""
        import signal as sg
        slurm, run, out, env = _v29_folder(drv, Path(td), suite)
        with _v29_held(slurm, env, cmd, "before") as p:
            os.kill(p.pid, sg.SIGKILL)
            p.wait(timeout=120)
            self.assertEqual(_rsh(env, "release").returncode, 0)
            if cut:
                with _v29_held(slurm, env, cmd) as q:
                    os.kill(q.pid, sg.SIGKILL)
                    q.wait(timeout=120)
            else:
                self.assertEqual(_rsh(env, *cmd).returncode, 0)
        self.assertTrue(_v291_until(lambda: (slurm.d / "queue_700002").exists()))
        self.assertEqual(self._has(run / name), None if cut else "700001\n")
        return slurm, run, out, env

    def _settled(self, drv, slurm, run, out, env, name, tags, att, own: str, what: str) -> None:
        """Afterwards: the marker holds the number of the one job that computed, and the folder can be brought to its end."""
        self.assertEqual((self._has(run / name), self._jobs(drv, out, tags, att)), (own + "\n", {own}), what)
        for j in ("700001", "700002"):
            slurm.over(j, "COMPLETED" if j == own else "FAILED")
        self.assertEqual((_rsh(env, "release").returncode, (run / _V29_LOCK).exists()), (0, False), what)
        self.assertEqual(_rsh(env, "status").returncode, 0)
        self.assertEqual(drv.load_accounting(out).get(own), "COMPLETED")
        p = _rsh(env, "bundle")
        self.assertEqual((p.returncode, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), (what, p.stdout[-400:]))

    def test_167_of_two_jobs_of_one_submission_one_computes(self) -> None:
        """CA29-06 and the double submission behind CA29-02: whichever of the two jobs started first ran the attempt; the folder
        then held the other one's number, and the end of the job that had computed was never asked for.  Expected, whoever
        starts first: the job whose number stands in the marker computes; the other one says whose submission it is, computes
        nothing and touches nothing."""
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv)[:2]:
            for cut in (False, True):
                for first, second in (("700001", "700002"), ("700002", "700001")):
                    if label == "the launch" and first == "700001":
                        continue
                    what = f"{label}: {'no number written down' if cut else '700001 written down'}, {first} starts first"
                    with self.subTest(what), tempfile.TemporaryDirectory() as td:
                        slurm, run, out, env = self._two(drv, td, suite, cmd, name, cut)
                        own, words = first if cut else "700001", ""
                        for j in (first, second):
                            before = _v28_snap(out)
                            rc, said = _v28_job(drv, slurm, j)
                            if j == own:
                                self.assertEqual(rc, 0, said)
                            else:
                                self.assertEqual((rc, _v28_snap(out)), (2, before), (j, said))
                                words = said
                        self._settled(drv, slurm, run, out, env, name, tags, att, own, what)
                        self.assertRegex(words, rf"STOP .*{own}.*nothing was computed", "the other one says whose submission it is")
        with self.subTest("a job of this submission has started before the command could write its own job's number down"), \
                tempfile.TemporaryDirectory() as td:
            import signal as sg
            label, suite, cmd, name, tags, att = self._kinds(drv)[1]
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            with _v29_held(slurm, env, cmd) as p:       # 700001: accepted, its command killed, released by hand
                os.killpg(p.pid, sg.SIGKILL)
                p.wait(timeout=120)
            shutil.rmtree(run / _V29_LOCK)
            (slurm.d / "queue_700001").unlink()          # the queue does not show it yet
            with _v29_held(slurm, env, cmd) as p:       # 700002: accepted, the answer still on its way
                rc, said = _v28_job(drv, slurm, "700001")
                (slurm.d / "release").touch()
                p.wait(timeout=120)
                told = p.stdout.read()
            self.assertEqual(rc, 0, said)
            self.assertEqual((p.returncode, self._has(run / name)), (2, "700001\n"), told[-600:])
            self.assertRegex(told.strip().splitlines()[-1], r"^STOP .*700002.*700001.*will compute nothing")
            before = _v28_snap(out)
            rc, said = _v28_job(drv, slurm, "700002")
            self.assertEqual((rc, _v28_snap(out)), (2, before), said)
            self._settled(drv, slurm, run, out, env, name, tags, att, "700001", "the first job")
        for what in ("no marker", "a marker without a number"):
            with self.subTest(f"a job of this submission writes its number down in the same moment as the command: {what}"), \
                    tempfile.TemporaryDirectory() as td:
                label, suite, cmd, name, tags, att = self._kinds(drv)[1]
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                mark = run / name
                if what != "no marker":
                    mark.touch()
                for tool in ("ln", "mv"):   # whichever puts the command's number in its place: the job was there first
                    _mkexe(slurm.fake.bin / tool, 'for a in "$@"; do last="$a"; done\n'
                           f'if [ "$last" = "{mark}" ] && [ -f "{slurm.d}/queue_700001" ] && [ ! -s "{mark}" ]; then echo 654321 > "{mark}"; fi\n'
                           f'exec /bin/{tool} "$@"\n')
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, self._has(mark), (run / _V29_LOCK).exists()), (2, "654321\n", False), p.stdout[-600:])
                self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*700001.*654321.*will compute nothing")
        with self.subTest("the command's link reports an error, and a job of this submission links its number a moment later"), \
                tempfile.TemporaryDirectory() as td:
            label, suite, cmd, name, tags, att = self._kinds(drv)[1]
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            mark, d = run / name, slurm.d
            _mkexe(slurm.fake.bin / "ln", "exit 1\n")
            _mkexe(slurm.fake.bin / "mv", f'case "$*" in *" {mark}") echo 654321 > "{d}/other"; if /bin/ln -T "{d}/other" "{mark}" 2>/dev/null; then '
                                          f'touch "{d}/other_goes_on"; fi ;; esac\nexec /bin/mv "$@"\n')
            p = _rsh(env, *cmd)
            other = (d / "other_goes_on").exists()
            self.assertEqual((self._has(mark), p.returncode), ("654321\n", 2) if other else ("700001\n", 0), p.stdout[-600:])
            self.assertTrue((d / "other").exists(), "the command came to its rename")

    def test_168_two_jobs_that_start_at_once(self) -> None:
        """The two jobs of test_167 meet at the moment they write their number down, each in a process of its own: on an ordinary
        file system, where a marker without a number is in the way, where there are no hard links, and where the link of one of them
        reports an error once and the other one's comes while the first is on its way round.  Expected: one computes."""
        import errno
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv)[:2]:
            for what in ("an ordinary file system", "a marker without a number in the way", "no hard links", "an error at one link"):
                with self.subTest(f"{label}: {what}"), tempfile.TemporaryDirectory() as td:
                    root = Path(td)
                    slurm, run, out, env = self._two(drv, td, suite, cmd, name, True)
                    turn = run / f".{name}.turn"
                    if what.startswith("a marker"):
                        (run / name).touch()

                    def job(me: int, other: int, jid: str) -> int:
                        real_link, real_replace, real_mkdir = os.link, os.replace, Path.mkdir

                        def link(a, b, **kw):
                            (root / f"here_{me}").touch()
                            _v291_until(lambda: (root / f"here_{other}").exists(), 3.0)
                            if what == "no hard links":
                                raise OSError(errno.EPERM, "Operation not permitted")
                            if what == "an error at one link":
                                if me == 1:
                                    raise OSError(errno.EIO, "synthetic")
                                _v291_until(lambda: (root / "at_the_rename").exists(), 3.0)   # the other one has looked again: no number
                            return real_link(a, b, **kw)

                        def replace(a, b, **kw):
                            if me == 1 and Path(b) == run / name:   # the slower one: the other job may be done by now
                                (root / "at_the_rename").touch()
                                _v291_until(lambda: (root / f"done_{other}").exists(), 3.0)
                            real_replace(a, b, **kw)
                            if me == 0 and Path(b) == run / name:
                                (root / "placed").touch()

                        def mkdir(self, *a, **kw):
                            if me == 1 and self == turn and what != "an error at one link":
                                # it has looked before the other one was there, and comes after it
                                _v291_until(lambda: ((root / "placed").exists() or (root / f"done_{other}").exists()) and not turn.exists(), 3.0)
                            return real_mkdir(self, *a, **kw)
                        try:
                            with mock.patch.object(os, "link", link), mock.patch.object(os, "replace", replace), mock.patch.object(Path, "mkdir", mkdir):
                                return _v28_job(drv, slurm, jid)[0]
                        finally:
                            (root / f"done_{me}").touch()
                    pids = []
                    for me, jid in enumerate(("700001", "700002")):
                        pid = os.fork()
                        if pid == 0:
                            code = 7
                            try:
                                code = job(me, 1 - me, jid)
                            finally:
                                os._exit(code)
                        pids.append(pid)
                    rcs = [os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]) for pid in pids]
                    self.assertEqual(sorted(rcs), [0, 2], "one of them computes")
                    self._settled(drv, slurm, run, out, env, name, tags, att, ("700001", "700002")[rcs.index(0)], what)

    def test_169_a_marker_without_a_number(self) -> None:
        """CA29-03 (a3 · a10): the disk was full at the moment the number was written down: a marker of 0 bytes stayed, and from
        then on every command took it for a submitted job without an end - for good, also after 'release'.  Expected: a number is
        written whole or not at all, and a marker without a number is none, for the runner and for the job alike."""
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv)[:2]:
            for then in ("cancelled while it waited", "it ran"):
                with self.subTest(f"{label}: no room for the number, {then}"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                    rc, said = _v291_no_room(slurm, env, cmd)
                    self.assertEqual((rc, slurm.submitted()), (2, ["700001"]), said[-600:])
                    self.assertIn("700001", said.strip().splitlines()[-1])
                    self.assertIsNone(self._has(run / name), "no marker without its number")
                    if then == "it ran":
                        rc, said = _v28_job(drv, slurm, "700001")
                        self.assertEqual((rc, self._has(run / name)), (0, "700001\n"), said)
                        slurm.over("700001", "COMPLETED")
                        self.assertEqual(_rsh(env, "release").returncode, 0)
                    else:
                        slurm.over("700001", "CANCELLED")
                        p = _rsh(env, "release")
                        self.assertEqual(p.returncode, 0, p.stdout[-400:])
                        self.assertIn(_V291_NOTHING, p.stdout.strip().splitlines()[-1])
                        p = _rsh(env, *cmd)
                        self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001", "700002"]), p.stdout[-600:])
                        self.assertEqual((_v28_job(drv, slurm, "700002")[0], self._has(run / name)), (0, "700002\n"))
                    p = _rsh(env, "bundle")
                    self.assertEqual((p.returncode, _v28_verdict(drv, out)), (0, drv.VERDICT_PASS), p.stdout[-400:])
            with self.subTest(f"{label}: other processes at the marker"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                turn = run / f".{name}.turn"

                def another():   # a job of this submission is just putting its number in the place of an empty marker
                    (run / name).touch()
                    turn.mkdir()
                rc, said = _v291_no_room(slurm, env, cmd, another)
                self.assertEqual((rc, self._has(run / name), turn.is_dir()), (2, "", True), said[-600:])
                rc, said = _v28_job(drv, slurm, "700001")
                self.assertEqual((rc, self._has(run / name), turn.is_dir()), (2, "", True), said)
                self.assertRegex(said, "STOP .*nothing was computed")
                for old, want in ((False, (2, "", True)), (True, (0, "700003\n", False))):
                    if old:   # that job was killed there ten minutes ago
                        os.utime(turn, (time.time() - 600, time.time() - 600))
                    slurm.over(slurm.submitted()[-1], "CANCELLED")
                    self.assertEqual(_rsh(env, "release").returncode, 0)
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, self._has(run / name), turn.exists()), want, p.stdout[-600:])
            for text in (b"",) if label == "the launch" else (b"", b"\n", b"none\n", b"\0" * 7):
                with self.subTest(f"{label}: a marker of {text!r}, the command"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                    (run / name).write_bytes(text)
                    self.assertIn(" job=none " if att == 1 else " reruns=0 ", _rsh(env, "status").stdout)
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted(), self._has(run / name)), (0, ["700001"], "700001\n"), p.stdout[-600:])
                with self.subTest(f"{label}: a marker of {text!r}, the job"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                    self._cut(slurm, env, cmd)
                    (run / name).write_bytes(text)
                    rc, said = _v28_job(drv, slurm, "700001")
                    self.assertEqual((rc, self._has(run / name)), (0, "700001\n"), said)
        with self.subTest("neither a link nor a rename can be made: no marker stays"), tempfile.TemporaryDirectory() as td:
            label, suite, cmd, name, tags, att = self._kinds(drv)[1]
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            for tool in ("ln", "mv"):
                _mkexe(slurm.fake.bin / tool, f'case "$*" in *" {run / name}") exit 1 ;; esac\nexec /bin/{tool} "$@"\n')
            p = _rsh(env, *cmd)
            self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]), p.stdout[-600:])
            self.assertEqual([f.name for f in run.iterdir() if f.name.lstrip(".").startswith(name)], [], "no marker, no temporary file, no turn")
            rc, said = _v28_job(drv, slurm, "700001")
            self.assertEqual((rc, self._has(run / name)), (0, "700001\n"), said)
        with self.subTest("no room from the beginning: nothing submitted, no lock left"), tempfile.TemporaryDirectory() as td:
            import resource
            slurm, run, out, env = _v29_folder(drv, Path(td), None)
            p = subprocess.run(["bash", str(RUNNER), *_V28_START], env=env, capture_output=True, text=True, timeout=600, restore_signals=False,
                               preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_FSIZE, (0, resource.RLIM_INFINITY)))
            self.assertEqual((p.returncode, slurm.submitted(), (run / _V29_LOCK).exists()), (2, [], False), p.stdout[-600:])
            self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*nothing was submitted")
            self.assertEqual((_rsh(env, *_V28_START).returncode, self._has(run / "jobid.txt")), (0, "700001\n"))
        with self.subTest("the runner and the tool read the same number"), tempfile.TemporaryDirectory() as td:
            fn = re.search(r"^marker_number\(\) \{\n.*?^\}\n", RUNNER.read_text(encoding="utf-8"), re.S | re.M)
            self.assertIsNotNone(fn, "the runner reads a marker in one place")
            for text, want in ((None, None), (b"", None), (b"\n", None), (b"700001\n", "700001"), (b"700001", "700001"), (b" 700001 \t\r\n", "700001"),
                               (b"700001\n700002\n", "700001"), (b"\n700001\n", None), (b"70 0001\n", None), (b"70a01\n", None),
                               (b"7" * 12 + b"\n", "7" * 12), (b"7" * 13 + b"\n", None), (b"\0" * 7, None), (b"700001\0\n", None),
                               ("\uff17\uff10\n".encode(), None), (b"-1\n", None)):
                p = Path(td) / "a=b" / "marker"
                p.parent.mkdir(exist_ok=True)
                p.unlink(missing_ok=True)
                if text is not None:
                    p.write_bytes(text)
                got = subprocess.run(["bash", "-c", fn.group(0) + 'marker_number "$1"', "x", str(p)], capture_output=True, text=True, timeout=60)
                self.assertEqual((got.stdout.strip() or None, got.stderr, drv.marker_number(p)), (want, "", want), text)

    def test_170_a_number_that_cannot_be_written_down(self) -> None:
        """The job whose number nobody has written down, and a file system that refuses one storage operation of the writing (each in
        turn: before it is done - no room, an error, no memory - or after), with and without hard links; and a job without a
        number.  Expected: the whole number stands in the marker and the job computes, or the job computes nothing, touches no
        result and leaves no marker without a number and no other file."""
        import errno
        drv = _drv()
        label, suite, cmd, name, tags, att = self._kinds(drv)[1]
        no_links = OSError(errno.EPERM, "Operation not permitted")

        def failing(run: Path, k: int, exc: BaseException, after: bool, links: bool, seen: list) -> list:
            """The k-th storage operation directly in the run folder raises exc."""
            n, mine = [0], []
            real_open, real_sync, real_link, real_replace, real_mkdir, real_touch = open, os.fsync, os.link, os.replace, Path.mkdir, Path.touch

            def op(what, do):
                n[0] += 1
                if n[0] != k:
                    return do()
                seen.append(what)
                if after:
                    do()
                raise exc

            class File:
                def __init__(self, fh):
                    self.fh = fh
                    mine.append(fh.fileno())

                def write(self, data):
                    return op("write", lambda: self.fh.write(data))

                def __enter__(self):
                    return self

                def __exit__(self, *_a):
                    mine.clear()
                    self.fh.close()

                def __getattr__(self, what):
                    return getattr(self.fh, what)

            def open_(p, mode="r", *a, **kw):
                if "w" not in mode or Path(p).parent != run:
                    return real_open(p, mode, *a, **kw)
                if n[0] + 1 == k and after:
                    return op("open", lambda: real_open(p, mode, *a, **kw).close())
                return File(op("open", lambda: real_open(p, mode, *a, **kw)))

            def link(a, b, **kw):
                if not links:
                    raise no_links
                return op("link", lambda: real_link(a, b, **kw))
            return [mock.patch.object(drv, "open", open_, create=True),
                    mock.patch.object(os, "fsync", lambda fd: op("fsync", lambda: real_sync(fd)) if fd in mine else real_sync(fd)),
                    mock.patch.object(os, "link", link),
                    mock.patch.object(os, "replace", lambda a, b, **kw: op("rename", lambda: real_replace(a, b, **kw))
                                      if Path(b).parent == run else real_replace(a, b, **kw)),
                    mock.patch.object(Path, "touch", lambda self, *a, **kw: op("touch", lambda: real_touch(self, *a, **kw))
                                      if self.parent == run else real_touch(self, *a, **kw)),
                    mock.patch.object(Path, "mkdir", lambda self, *a, **kw: op("mkdir", lambda: real_mkdir(self, *a, **kw))
                                      if self.parent == run and self.name != "out" else real_mkdir(self, *a, **kw))]
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            self._cut(slurm, env, cmd)
            keep = Path(td) / "keep"
            shutil.copytree(run, keep)
            before = _v28_snap(run)
            for marker in (None, b""):
                for links in (True, False):
                    for exc, after in ((OSError(errno.ENOSPC, "synthetic"), False), (OSError(errno.EIO, "synthetic"), True),
                                       (MemoryError("synthetic"), False)):
                        what = (f"{'no marker' if marker is None else 'an empty marker'}, {'hard links' if links else 'no hard links'}, "
                                f"{type(exc).__name__ if isinstance(exc, MemoryError) else errno.errorcode[exc.errno]} {'after' if after else 'before'}")
                        swept = []
                        for k in range(1, 20):
                            shutil.rmtree(run)
                            shutil.copytree(keep, run)
                            if marker is not None:
                                (run / name).write_bytes(marker)
                            seen: list = []
                            with contextlib.ExitStack() as st:
                                for p in failing(run, k, exc, after, links, seen):
                                    st.enter_context(p)
                                rc, said = _v28_job(drv, slurm, "700001")
                            now = _v28_snap(run)
                            with self.subTest(f"{what}: {seen or 'nothing refused'}"):
                                if rc == 0:
                                    self.assertEqual(self._has(run / name), "700001\n", "what was computed has its job's number")
                                else:
                                    self.assertEqual(rc, 2, said)
                                    self.assertRegex(said, r"STOP .*nothing was computed")
                                    self.assertIn(self._has(run / name), (None, "700001\n", *(() if marker is None else ("",))), "no new empty marker")
                                    # (a mkdir that was done and then reported an error leaves the turn: the runner removes an old one)
                                    self.assertEqual({f for f in now if f not in before and f != name} - ({f".{name}.turn"} if after else set()), set())
                                    self.assertEqual({f: h for f, h in now.items() if f.startswith("out/")},
                                                     {f: h for f, h in before.items() if f.startswith("out/")}, "no result is touched")
                            if not seen:
                                break
                            swept += seen
                        with self.subTest(f"{what}: every operation was swept"):
                            self.assertEqual(rc, 0, said)
                            self.assertGreaterEqual(len(swept), 4, swept)
            for job in (None, "", "abc", "70 0001", "7" * 13, "700001\n"):
                with self.subTest(f"a job number of {job!r}"):
                    shutil.rmtree(run)
                    shutil.copytree(keep, run)
                    said = io.StringIO()
                    with _v27_arm(drv, job=job), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said):
                        rc = drv.main(_v291_argv(slurm, "700001"))
                    self.assertEqual((rc, _v28_snap(run)), (2, before), said.getvalue())
                    self.assertRegex(said.getvalue(), r"STOP .*nothing was computed")
            with self.subTest("control: the tool by hand, without a marker's name"):
                shutil.rmtree(run)
                shutil.copytree(keep, run)
                argv = _v291_argv(slurm, "700001")
                if "--mark" in argv:
                    del argv[argv.index("--mark"):argv.index("--mark") + 2]
                with _v27_arm(drv, job=None):
                    self.assertEqual(drv.main(argv), 0)
                self.assertEqual((self._has(run / name), _v28_verdict(drv, out)), (None, drv.VERDICT_PASS))

    def test_171_the_older_marker_is_set_aside_before_the_new_job_exists(self) -> None:
        """A submission made again (test_146 · 147): the number of the older job, over, stood in the marker until sbatch had
        answered for the new one.  With the number in the job's own hands the new job would take it for another job of its
        submission.  Expected: the older marker has another name before sbatch is asked; if that cannot be done, nothing is
        submitted; a command cut in between has not submitted anything."""
        import signal as sg
        drv = _drv()
        for label, suite, cmd, name, tags, att in self._kinds(drv)[:3]:
            def older(td):
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                self.assertEqual((_rsh(env, *cmd).returncode, self._has(run / name)), (0, "700001\n"))
                slurm.over("700001", "CANCELLED")
                return slurm, run, out, env
            with self.subTest(f"{label}: the new job starts at once"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = older(td)
                with _v29_held(slurm, env, cmd) as p:
                    self.assertEqual(slurm.submitted(), ["700001", "700002"])
                    self.assertEqual((self._has(run / name), self._has(run / f"{name}.over_700001")), (None, "700001\n"))
                    rc, said = _v28_job(drv, slurm, "700002")
                    (slurm.d / "release").touch()
                    p.wait(timeout=120)
                    told = p.stdout.read()
                self.assertEqual((rc, p.returncode, self._has(run / name)), (0, 0, "700002\n"), (said, told[-600:]))
                self.assertIn("job_id=700002", told)
                self.assertEqual(_v28_verdict(drv, out), drv.VERDICT_PASS)
            if label != "one arm":
                continue
            with self.subTest("it cannot be set aside"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = older(td)
                _mkexe(slurm.fake.bin / "mv", 'case "$*" in *.over_*) exit 1 ;; esac\nexec /bin/mv "$@"\n')
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted(), self._has(run / name)), (2, ["700001"], "700001\n"), p.stdout[-600:])
                self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*nothing was submitted")
                self.assertFalse((run / _V29_LOCK).exists())
                (slurm.fake.bin / "mv").unlink()
                self.assertEqual((_rsh(env, *cmd).returncode, self._has(run / name)), (0, "700002\n"))
            with self.subTest("the command is killed before that"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = older(td)
                d = slurm.d
                _mkexe(slurm.fake.bin / "mv", f'case "$*" in *.over_*) touch "{d}/reached"; while [ -f "{d}/wait" ]; do sleep 0.02; done; exit 1 ;; esac\n'
                                              'exec /bin/mv "$@"\n')
                (d / "wait").touch()
                p = subprocess.Popen(["bash", str(RUNNER), *cmd], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                try:
                    self.assertTrue(_v291_until(lambda: (d / "reached").exists()))
                finally:
                    os.killpg(p.pid, sg.SIGKILL)
                    p.wait(timeout=60)
                    (d / "wait").unlink()
                (slurm.fake.bin / "mv").unlink()
                self.assertEqual((slurm.submitted(), self._has(run / name), (run / _V29_LOCK).is_dir()), (["700001"], "700001\n", True))
                p = _rsh(env, "release")
                self.assertEqual((p.returncode, (run / _V29_LOCK).exists()), (0, False), p.stdout[-400:])
                self.assertIn(_V291_NOTHING, p.stdout.strip().splitlines()[-1], "the older number is not this submission's")
                self.assertEqual((_rsh(env, *cmd).returncode, self._has(run / name)), (0, "700002\n"))

    def test_172_two_releases_at_the_same_time(self) -> None:
        """CA29-06 (a6): 'release' in one terminal waits for a slow queue; 'release' in another one is answered, and the submission is
        made again; then the first one's old answer arrives: it removed the new submission's lock, and the same attempt could
        be submitted a second time.  Expected: it leaves what is not its own any more - the lock and the marker - and says so."""
        import signal as sg
        drv = _drv()
        label, suite, cmd, name, tags, att = self._kinds(drv)[1]
        for old in ("no such job", "a job that is over by now"):
            with self.subTest(f"the slow answer: {old}"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                d, sq = slurm.d, slurm.fake.bin / "squeue"
                with _v29_held(slurm, env, cmd, "before" if old == "no such job" else "hold") as p:
                    os.killpg(p.pid, sg.SIGKILL)
                    p.wait(timeout=120)
                real = sq.read_text(encoding="utf-8")
                (d / "slow").touch()
                _mkexe(sq, f'if [ -f "{d}/slow" ]; then case "$*" in *"-n "*) rm -f "{d}/slow"; ans=$(bash "{sq}" "$@"); touch "{d}/slow_asked"; '
                           f'for i in $(seq 1 1200); do if [ -f "{d}/slow_go" ]; then break; fi; sleep 0.05; done; printf "%s\\n" "$ans"; exit 0 ;; esac; fi\n'
                           + real.split("\n", 1)[1])
                slow = subprocess.Popen(["bash", str(RUNNER), "release"], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                try:
                    self.assertTrue(_v291_until(lambda: (d / "slow_asked").exists()))
                    self.assertEqual(_rsh(env, "release").returncode, 0)
                    n = slurm.submitted()
                    if n:
                        slurm.over("700001", "CANCELLED")
                    with _v29_held(slurm, env, cmd, "before") as p:   # made again: its lock, and sbatch is at work
                        here = (run / _V29_LOCK / "what").read_text(encoding="utf-8")
                        (d / "slow_go").touch()
                        told = slow.communicate(timeout=120)[0]
                        self.assertTrue((run / _V29_LOCK / "what").is_file(), "the lock of the running submission: " + told[-300:])
                        self.assertEqual((run / _V29_LOCK / "what").read_text(encoding="utf-8"), here)
                        self.assertIsNone(self._has(run / name), told[-300:])
                        self.assertRegex(told, r"another command's")
                        q = _rsh(env, *cmd)
                        self.assertEqual((q.returncode, slurm.submitted()), (2, n), q.stdout[-400:])
                        (d / "release").touch()
                        said = p.stdout.read()
                        p.wait(timeout=120)
                finally:
                    (d / "slow_go").touch()
                    slow.wait(timeout=120)
                    slow.stdout.close()
                new = "700002" if n else "700001"
                self.assertEqual((p.returncode, slurm.submitted(), self._has(run / name)), (0, [*n, new], new + "\n"), said[-600:])
                self.assertFalse((run / _V29_LOCK).exists())
        for who in ("the command that submitted", "release"):
            with self.subTest(f"another submission has taken the lock when {who} has its number"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                lock, d = run / _V29_LOCK, slurm.d
                take = f'if [ -f "{d}/queue_700001" ] && [ ! -f "{d}/taken" ]; then touch "{d}/taken"; rm -rf "{lock}"; mkdir "{lock}"; echo another > "{lock}/what"; fi\n'
                if who == "release":
                    self._cut(slurm, env, cmd)
                _mkexe(slurm.fake.bin / "ln", take + 'exec /bin/ln "$@"\n')   # at the moment the number is put in its place
                p = _rsh(env, *(cmd if who != "release" else ("release",)))
                self.assertEqual((p.returncode, self._has(run / name)), (0, "700001\n"), p.stdout[-600:])
                self.assertEqual((lock / "what").read_text(encoding="utf-8") if lock.is_dir() else None, "another\n")
                self.assertIn("another command's", p.stdout)

    def test_173_what_the_runner_says(self) -> None:
        """CA29-08 (1 - 3) and the ends of CA29-01: messages that sent the operator in a circle or into a second launch."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        kinds = self._kinds(drv)
        for label, suite, cmd, name, tags, att in kinds[:3]:
            with self.subTest(f"{label}: a cut submission is named first, with the command that settles it"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                self._cut(slurm, env, cmd)
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (2, ["700001"]))
                self.assertIn("r3_run.sh release", p.stdout.strip().splitlines()[-1])
                self.assertNotIn("CHECK_", p.stdout, "before any other check")
            with self.subTest(f"{label}: the lock folder cannot be made"), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                _mkexe(slurm.fake.bin / "mkdir", f'case "$*" in *{_V29_LOCK}*) exit 1 ;; esac\nexec /bin/mkdir "$@"\n')
                p = _rsh(env, *cmd)
                last = p.stdout.strip().splitlines()[-1]
                self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-400:])
                self.assertRegex(last, r"^STOP .*could not be made.*nothing was submitted")
                self.assertNotIn("release", last)
                (slurm.fake.bin / "mkdir").unlink()
                self.assertEqual(_rsh(env, *cmd).returncode, 0)
        with self.subTest("arms have started and there is no number: no second launch, and where the number stands"), \
                tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v29_folder(drv, Path(td), None)
            _v2_write(drv, out, _v28_cut(drv, TAGS, env=drv.env_record(), job="654321"))
            slurm.over("654321", "TIMEOUT")
            for cmd in (_V28_START, ("rerun", "--arm", ids["R1"], *_V28_GO), _V28_CHANGE):
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-400:])
                self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*job_id.*jobid\.txt")
            self.assertEqual((_rsh(env, "summary").returncode, _rsh(env, "bundle-partial").returncode), (0, 0))
            (run / "jobid.txt").write_text("654321\n", encoding="utf-8")   # what the message asks for
            p = _rsh(env, "rerun", "--arm", ids["R1"], *_V28_GO)
            self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
        with self.subTest("nothing launched: nothing to sum up, to bundle or to run again"), tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v29_folder(drv, Path(td), None)
            for cmd in (("summary",), ("bundle",), ("bundle-partial",), ("rerun", "--arm", ids["R1"], *_V28_GO), _V28_CHANGE):
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, p.stdout.strip().splitlines()[-1]), (2, "STOP nothing was launched from this folder"), cmd[0])
        with self.subTest("sbatch refused, nothing in the queue: the words that say so"), tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v29_folder(drv, Path(td), None)
            (slurm.d / "mode").write_text("refuse\n", encoding="utf-8")
            p = _rsh(env, *_V28_START)
            self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP sbatch submission failed \(rc=1\).*" + re.escape(_V291_NOTHING))
        for emptied in (True, False):
            with self.subTest("the accounting cannot be stored: " + ("the older answers are gone" if emptied else "the older answers still stand")), \
                    tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v28_folder(drv, Path(td), _v28_cut(drv, ["R1"]))
                slurm.over(_V28_LAUNCH, "TIMEOUT")
                self.assertEqual(_rsh(env, "status").returncode, 0)
                slurm.queued(_V28_LAUNCH, "RUNNING")
                _mkexe(slurm.fake.bin / "mv", 'case "$*" in *job_accounting.txt*) exit 1 ;; esac\nexec /bin/mv "$@"\n')
                # noclobber: '>' refuses a file that is there (a folder that takes no write; this test may run as root)
                p = _rsh(env if emptied else dict(env, SHELLOPTS="noclobber"), "status")
                self.assertEqual((p.returncode, drv.load_accounting(out)), (2, {} if emptied else {_V28_LAUNCH: "TIMEOUT"}), p.stdout)
                self.assertRegex(p.stdout, r"STOP the accounting answers could not be stored .*" + (
                    "no longer count" if emptied else "still stand there.* no rerun may be decided from this folder until it can be written"))
                self.assertIs("no longer count" in p.stdout, emptied)


class TestR3V291Start(unittest.TestCase):
    """CA29-04 · 05 · 07 · 08, the tool's side: the start of an attempt."""

    @staticmethod
    def _limit(drv) -> dict:
        return _v2_att(drv, "R9", 1, vals=s202_values(), env=drv.env_record(), cause="TIME_LIMIT",
                       core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))

    @staticmethod
    def _child(fn) -> int:
        pid = os.fork()
        if pid == 0:
            code = 7
            try:
                code = fn()
            finally:
                os._exit(code)
        return pid

    def test_174_runs_that_start_together(self) -> None:
        """CA29-04 (b5 · b1; new in v2.9): the first runs of arms that never started were allowed and submitted; while one job was
        between making its attempt folder and landing its start record, the others' guards refused their own permitted runs, and
        the runner named damaged records.  Many reruns starting together did the same to each other's software key.  Expected: a
        refused start looks again while an attempt has no record yet; a refusal for any other reason stands at once."""
        import errno
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        rest = [t for t in TAGS if t not in ("R1", "R2")]
        J = _V28_LAUNCH

        def run(out: Path, tag: str, job: str, look=None, att: int = 1) -> tuple[int, str, list]:
            """The job of one arm; look(n) is called instead of its n-th pause."""
            said, looks = io.StringIO(), []

            def pause(s):
                looks.append(s)
                if look is not None:
                    look(len(looks))
            with _v27_arm(drv, job=job), contextlib.redirect_stdout(said), contextlib.redirect_stderr(said), mock.patch.object(time, "sleep", pause):
                rc = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", str(att), "--arms", ids[tag]])
            return rc, said.getvalue(), looks

        def folder(td: str, suite: dict, state: str = "COMPLETED") -> Path:
            out = Path(td) / "out"
            _v2_write(drv, out, suite)
            (out / drv.ACCOUNTING_NAME).write_text(f"{J} {state}\n", encoding="utf-8")
            return out
        for one, two in (("R1", "R2"), ("R2", "R1")):
            for end in ("lands its record", "gives up and takes its folder back"):
                with self.subTest(f"{two} starts while {one} is starting; {one} {end}"), tempfile.TemporaryDirectory() as td:
                    root, real = Path(td), drv.AttemptWriter.write
                    out = folder(td, _v28_done(drv, rest))

                    def write(self, name, obj):
                        if name == drv.RUN_RECORD_NAME and obj["cause"] == "STARTED":
                            (root / "there").touch()
                            _v291_until(lambda: (root / "gate").exists())
                            if end != "lands its record":
                                raise OSError(errno.ENOSPC, "synthetic")
                        return real(self, name, obj)

                    def first():
                        with mock.patch.object(drv.AttemptWriter, "write", write), mock.patch.object(drv, "make_summary"):
                            return run(out, one, "700001")[0]
                    pid = self._child(first)
                    try:
                        self.assertTrue(_v291_until(lambda: (root / "there").exists()))
                        self.assertEqual([f.name for f in (out / ids[one] / "attempt_1").iterdir()], [drv.OWNER_NAME], "its folder is there, no record is")

                        def look(n):
                            if n == 2:
                                (root / "gate").touch()
                                _v291_until(lambda: ((out / ids[one] / "attempt_1" / drv.RUN_RECORD_NAME).exists()
                                                     if end == "lands its record" else not (out / ids[one] / "attempt_1").exists()))
                        rc, said, looks = run(out, two, "700002", look)
                    finally:
                        (root / "gate").touch()
                        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1]), 0)
                    self.assertEqual((rc, len(looks)), (0, 2), said)
                    self.assertEqual(looks, [2.0, 2.0])
                    classes = {t: drv.resolve_suite(drv.load_out(out), accounting={J: "COMPLETED"})["per_arm"][ids[t]]["class"] for t in (one, two)}
                    self.assertEqual(classes, {two: drv.CLASS_OK, one: drv.CLASS_OK if end == "lands its record" else drv.CLASS_TECH_TOOL})
        with self.subTest("eight reruns are starting: the ninth waits for them"), tempfile.TemporaryDirectory() as td:
            out = folder(td, _v28_cut(drv, TAGS, env=drv.env_record()), "TIMEOUT")
            others = [t for t in TAGS if t != "R1"]
            for t in others:
                (out / ids[t] / "attempt_2").mkdir()

            def land(n):
                for t in others:
                    drv.AttemptWriter(out / ids[t] / "attempt_2").write(drv.RUN_RECORD_NAME, run_record(
                        drv, t, attempt=2, env=drv.env_record(), cause="STARTED", job_id="700009", earlier_job_states={J: "TIMEOUT"}))
            rc, said, looks = run(out, "R1", "700001", land, 2)
            self.assertEqual((rc, len(looks)), (0, 1), said)
        with self.subTest("for two minutes, every two seconds"):
            self.assertEqual((getattr(drv, "START_WAIT_S", None), getattr(drv, "START_LOOK_S", None)), (120.0, 2.0))
        kw = {"START_WAIT_S": 1.0, "START_LOOK_S": 0.05}
        for label, act in (("its folder only", lambda at: at.mkdir(parents=True)),
                           ("its folder and its note", lambda at: (at.mkdir(parents=True), drv._atomic_write_json(drv.record_hashes_path(at), {
                               **drv.RECORD_HASHES_HEAD, "closed": False, "writes": [{"file": drv.RUN_RECORD_NAME, "sha256": "0" * 64}]})))):
            with self.subTest(f"a worker was killed while it started ({label}): the refusal stands after the wait"), \
                    tempfile.TemporaryDirectory() as td, contextlib.ExitStack() as st:
                for k, v in kw.items():
                    st.enter_context(mock.patch.object(drv, k, v, create=True))
                out = folder(td, _v28_done(drv, rest))
                act(out / ids["R1"] / "attempt_1")
                before, t0 = _v28_snap(out), time.monotonic()
                rc, said, looks = run(out, "R2", "700002", lambda _n: _V291_SLEEP(0.05))
                self.assertEqual((rc, _v28_snap(out)), (2, before), said)
                self.assertRegex(said, r"FIRST_RUN_NOT_ALLOWED.*nothing was computed")
                self.assertGreaterEqual(len(looks), 2)
                self.assertGreaterEqual(time.monotonic() - t0, 1.0)
        done = _v28_done(drv, ["R1"])

        def edit(out):
            p = out / ids["R1"] / "attempt_1" / drv.RUN_RECORD_NAME
            p.write_bytes(p.read_bytes() + b" ")
        for label, suite, act, state in (
                ("an edited record", done, edit, "COMPLETED"),
                ("an unreadable run record", _v28_cut(drv, ["R1"], env=drv.env_record()),
                 lambda out: (out / ids["R1"] / "attempt_1" / drv.RUN_RECORD_NAME).write_text("null", encoding="utf-8"), "COMPLETED"),
                ("the records removed", done, lambda out: [(out / ids["R1"] / "attempt_1" / f).unlink() for f in _V27_FILES], "COMPLETED"),
                ("the launch still runs", done, lambda out: None, "RUNNING")):
            with self.subTest(f"{label}: refused at once"), tempfile.TemporaryDirectory() as td:
                out = folder(td, {**_v28_done(drv, rest), **suite}, state)
                act(out)
                rc, said, looks = run(out, "R2", "700002")
                self.assertEqual((rc, looks), (2, []), said)
        with self.subTest("the runner's words at that moment"), tempfile.TemporaryDirectory() as td:
            out = folder(td, _v28_done(drv, rest))
            (out / ids["R1"] / "attempt_1").mkdir(parents=True)
            rc, line = _v27_cli(drv, "--rerun-check", "--out", str(out), "--arm", ids["R2"])
            self.assertEqual(rc, 2)
            self.assertRegex(line, r"reason=OTHER_ARM_RECORDS_NOT_CLEAN guide=another arm is just starting.*ask again in some minutes.*first author")

    def test_175_an_error_after_the_folder_was_made(self) -> None:
        """CA29-05 (b7 · b2; new in v2.9): test_149's sweep with one difference - the storage operation is done and then reports an
        error (a network file system whose answer was lost).  At one operation, the mkdir of the attempt folder, the empty
        folder stayed: the arm was closed for good and the log did not say so.  Expected: nothing stays at any operation; what
        cannot be removed is named; another worker's folder is left alone.  (v2.9.3: the folder comes under the attempt's name by a
        rename and carries its owner's mark; what is removed is what has this worker's mark, not what is empty: R3V9C-P102.)"""
        import errno
        drv = _drv()
        aid = drv.spec_by_tag()["R9"]["arm_id"]
        limit = self._limit(drv)

        def failing(k, exc, names):
            n = [0]
            real_open, real_sync, real_replace, real_mkdir, real_rename = open, os.fsync, os.replace, Path.mkdir, os.rename

            def hit(what):
                n[0] += 1
                if n[0] == k:
                    names.append(what)
                    raise exc

            def op(p, mode="r", *a, **kw):
                fh = real_open(p, mode, *a, **kw)
                if "w" in mode:
                    try:
                        hit("open")
                    except BaseException:
                        fh.close()
                        raise
                return fh
            return [mock.patch.object(drv, "open", op, create=True),
                    mock.patch.object(os, "fsync", lambda fd: (real_sync(fd), hit("fsync"))[1]),
                    mock.patch.object(os, "replace", lambda a, b, *x, **y: (real_replace(a, b, *x, **y), hit(f"rename to {Path(b).name[:12]}"))[1]),
                    mock.patch.object(os, "rename", lambda a, b, *x, **y: (real_rename(a, b, *x, **y), hit(f"rename to {Path(b).name[:12]}"))[1]),
                    mock.patch.object(Path, "mkdir", lambda self, *a, **kw: (real_mkdir(self, *a, **kw), hit(f"mkdir {self.name[:12]}"))[1])]
        for attempt, first in ((1, {}), (2, {"R9": [limit]})):
            for exc in (OSError(errno.EIO, "synthetic"), OSError(errno.ETIMEDOUT, "synthetic"), MemoryError("synthetic")):
                swept = []
                for k in range(1, 40):
                    with tempfile.TemporaryDirectory() as td:
                        out, names = Path(td) / "out", []
                        _v2_write(drv, out, first)
                        before = _v28_snap(out / aid)
                        res, log = TestR3V28Start._work(drv, out, "R9", attempt, failing(k, exc, names))
                        if res != "NOT_STARTED":
                            break
                        swept += names
                        with self.subTest(f"attempt {attempt}, {type(exc).__name__} after {names}"):
                            self.assertEqual(_v28_snap(out / aid), before)
                            self.assertEqual(TestR3V28Start._work(drv, out, "R9", attempt)[0], "COMPLETE")
                self.assertIn(f"rename to attempt_{attempt}", swept)
                self.assertGreaterEqual(len(swept), 10)

        def made_then(exc, before=lambda at: None, back=True):
            """The rename that gives the attempt folder its name: before(folder) first, then the real one (if there is no folder yet), then
            the error.  back = the folder can be renamed again afterwards."""
            real, hit = os.rename, []

            def named(a, b, *x, **kw):
                if hit and Path(a).name == "attempt_2" and not back:
                    raise exc
                if hit or Path(b).name != "attempt_2":
                    return real(a, b, *x, **kw)
                hit.append(1)
                before(Path(b))
                if not Path(b).exists():
                    real(a, b, *x, **kw)
                raise exc
            return mock.patch.object(os, "rename", named)
        eio = OSError(errno.EIO, "synthetic")
        with self.subTest("the folder cannot be taken back either: it is named, and the arm is closed"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {"R9": [limit]})
            res, log = TestR3V28Start._work(drv, out, "R9", 2, [made_then(eio, back=False)])
            self.assertEqual((res, (out / aid / "attempt_2").is_dir()), ("NOT_STARTED", True))
            self.assertRegex(log, r"\[NOT_STARTED\] .* attempt_2 \(.*the arm stays closed")
        for label, exc in (("an error", eio), ("'it exists'", FileExistsError(errno.EEXIST, "synthetic"))):
            with self.subTest(f"another worker's attempt is there, {label}: left alone"), tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                _v2_write(drv, out, {"R9": [limit]})
                seen = []

                def other(at):
                    os.mkdir(at)
                    _tool_write(drv, at, [(drv.RUN_RECORD_NAME, run_record(drv, "R9", attempt=2, cause="STARTED", job_id="900009"))])
                    seen.append({f: h for f, h in _v28_snap(out / aid).items() if f.startswith("attempt_")})
                res, log = TestR3V28Start._work(drv, out, "R9", 2, [made_then(exc, other)])
                self.assertEqual((res, _v28_snap(out / aid)), ("NOT_STARTED", seen[0]), log)
                self.assertNotIn("could not be removed", log)
        for label, exc, k in (("before this worker came to its own", eio, 1), ("the folder of this moment", FileExistsError(errno.EEXIST, "synthetic"), None)):
            with self.subTest(f"another worker's empty folder ({label}): left alone"), tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                _v2_write(drv, out, {"R9": [limit]})
                at = out / aid / "attempt_2"

                def act(e=exc):
                    os.mkdir(at)
                    raise e
                patches = TestR3V28Start._failing(drv, k, act) if k else [made_then(exc, lambda p: os.mkdir(p))]
                res, log = TestR3V28Start._work(drv, out, "R9", 2, patches)
                self.assertEqual((res, at.is_dir()), ("NOT_STARTED", True), log)
                if k is None:
                    self.assertRegex(log, r"\[NOT_STARTED\] .* attempt_2 is there and is left alone.*the arm stays closed")

    def test_176_the_note_goes_first_and_the_folder_last(self) -> None:
        """CA29-07 (b3): a start that failed took back its folder first and its hash note second.  Between the two another worker could
        make the same attempt, and its note was removed: cut later, its records read as damaged.  Expected: from the moment the
        folder is gone, nothing more is removed."""
        import errno
        drv = _drv()
        spec = drv.spec_by_tag()["R9"]
        aid = spec["arm_id"]
        for attempt, first in ((1, {}), (2, {"R9": [self._limit(drv)]})):
            with self.subTest(f"attempt {attempt}"), tempfile.TemporaryDirectory() as td:
                out = Path(td) / "out"
                out.mkdir()
                _v2_write(drv, out, first)
                at, seen = out / aid / f"attempt_{attempt}", []
                real_rename, real_replace, real_exists = os.rename, os.replace, Path.exists

                def second():
                    looks = [at.name, at.name + drv.RECORD_HASHES_SUFFIX]   # it had looked for both before the first worker made them

                    def exists(self, *a, **kw):
                        if self.name in looks:
                            looks.remove(self.name)
                            return False
                        return real_exists(self, *a, **kw)
                    with _v27_arm(drv, lambda *_a: os._exit(66), job="700002"), mock.patch.object(Path, "exists", exists):
                        drv._run_one_worker((spec, str(out), attempt, None))
                    return 7

                def rename(a, b, *x, **kw):
                    real_rename(a, b, *x, **kw)
                    if Path(a) == at and not seen:   # this worker's folder is gone: another one makes the same attempt and is cut
                        seen.append(sorted(f.name for f in (out / aid).iterdir() if f.name.startswith(at.name)))
                        with mock.patch.object(os, "rename", real_rename), mock.patch.object(os, "replace", real_replace):
                            seen.append(_v27_child(second))

                def rep(a, b, *x, **kw):
                    if str(b).endswith(f"{at.name}/{drv.RUN_RECORD_NAME}"):
                        raise OSError(errno.ENOSPC, "synthetic")
                    return real_replace(a, b, *x, **kw)
                res, log = TestR3V28Start._work(drv, out, "R9", attempt, [mock.patch.object(os, "rename", rename), mock.patch.object(os, "replace", rep)])
                self.assertEqual((res, seen[1:]), ("NOT_STARTED", [66]), log)
                got = drv.load_out(out)[aid][-1]
                self.assertEqual((got["attempt"], got["binding"]["faults"]), (attempt, []), "the other worker's records")
                self.assertEqual(drv.resolve_suite(drv.load_out(out), accounting={"700002": "TIMEOUT"})["per_arm"][aid]["class"], drv.CLASS_TECH_RESOURCE)
                self.assertEqual(seen[0], [], "when the folder is gone, its note is gone")

    def test_177_what_the_tool_says(self) -> None:
        """CA29-08 (4 · 5; b4 · c2): a leftover reserve file, which counts as nothing, was said to close the arm; the name of a folder
        that is no arm was printed with its digits replaced.  Expected: the words fit what stays, and a name can be found again."""
        import errno
        drv = _drv()
        aid = drv.spec_by_tag()["R9"]["arm_id"]
        with self.subTest("only the reserve stays"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            _v2_write(drv, out, {"R9": [self._limit(drv)]})
            real_unlink, real_mkdir = Path.unlink, Path.mkdir

            def unlink(self, *a, **kw):
                if ".reserve." in self.name:
                    raise OSError(errno.EIO, "synthetic")
                return real_unlink(self, *a, **kw)

            def mkdir(self, *a, **kw):
                if self.name == "attempt_2":
                    raise OSError(errno.ENOSPC, "synthetic")
                return real_mkdir(self, *a, **kw)
            res, log = TestR3V28Start._work(drv, out, "R9", 2, [mock.patch.object(Path, "unlink", unlink), mock.patch.object(Path, "mkdir", mkdir)])
            self.assertEqual(res, "NOT_STARTED")
            self.assertRegex(log, r"\[NOT_STARTED\] .*\.attempt_2\.reserve\..*counts as nothing")
            self.assertNotIn("closed", log)
            ra = drv.rerun_allowed(drv.load_out(out), aid)
            self.assertEqual((ra["allowed"], ra.get("next_attempt")), (True, 2))
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            _v2_write(drv, out, _v28_done(drv, TAGS))
            drv.make_summary(out, wall_s=0)
            for name, want in (("copy_2026.12.22_of_R1", "copy_2026.12.22_of_R1"), ("R1 (1.5e-3)\n", "R1??1.5e-3??"), ("\uc0ac\ubcf8.1.25", "??.1.25"),
                               ("x" * 80, "x" * 60)):
                (out / name).mkdir()
                with self.subTest(name=name):
                    for partial in (False, True):
                        rc, line = drv.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=partial, extra_paths=[], deny_tokens=[])
                        self.assertEqual(rc, 2)
                        self.assertIn(f"({want})", line)
                    rc, said = _v27_cli(drv, "--verify-out", "--out", str(out))
                    self.assertEqual(rc, 2)
                    self.assertIn(f"unexpected_folder:{want}", json.loads(said)["errors"])
                (out / name).rmdir()


# ---------------------------------------------------------------------------
# Tool v2.9.2 (2026-12-22): the short check of v2.9.1 by a helper who had not written it (docs/reviews/
# coating_stage3b0_r3_run_20261216/v292/check_20261222/REPORT.md, ledger CK291-01 / 02).  No wrong verdict, no attempt computed
# twice and no finished result lost was found.  In two narrow sequences the number of a job that had started did not stand in its
# marker any more: the end of that job was not asked for, and what it had left cut lost its one rerun.  Runner only.  Tests first.
# Every arm function here is the stand-in: no MPM step is run.
# ---------------------------------------------------------------------------


def _v292_waits(slurm: _V28Slurm, tool: str, args: str, *, old_answer: bool = False) -> None:
    """The next call of `tool` whose arguments match the shell pattern `args` waits until slurm.d/late_go is there; slurm.d/
    late_asked says that it was made.  old_answer: what it answers is what it saw before the wait."""
    d, exe = slurm.d, slurm.fake.bin / tool
    real = f"/bin/{tool}"
    if exe.exists():
        real = str(exe.rename(slurm.fake.bin / f"{tool}_real"))
    (d / "late").touch()
    wait = f'touch "{d}/late_asked"; for i in $(seq 1 1200); do if [ -f "{d}/late_go" ]; then break; fi; sleep 0.05; done'
    keep = f'a=$("{real}" "$@"); r=$?; {wait}; printf "%s\\n" "$a"; exit $r' if old_answer else wait
    _mkexe(exe, f'case "$*" in {args}) if rm "{d}/late" 2>/dev/null; then {keep}; fi ;; esac\nexec "{real}" "$@"\n')


@contextlib.contextmanager
def _v292_meanwhile(slurm: _V28Slurm, env: dict, cmd, told: list):
    """The runner command is at work and waits (_v292_waits) while the body runs; then it goes on to its end -> told = [exit code,
    what it printed]."""
    p = subprocess.Popen(["bash", str(RUNNER), *cmd], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        _v291_until(lambda: (slurm.d / "late_asked").exists() or p.poll() is not None)
        yield p
    finally:
        (slurm.d / "late_go").touch()
        said = p.communicate(timeout=120)[0]
        told[:] = [p.returncode, said]


class TestR3V292Submission(unittest.TestCase):
    """CK291-01 / 02: the number of a job that has started stays in the marker of its submission, whatever other command is at work
    in that moment: its end is asked for, and what it left cut gets the one rerun that the registration allows."""

    _has = staticmethod(TestR3V291Submission._has)

    def _one_rerun(self, slurm, env, arm: str, known: list) -> None:
        p = _rsh(env, "rerun", "--arm", arm, *_V28_GO)
        self.assertEqual((p.returncode, slurm.submitted()[:-1]), (0, known), p.stdout[-600:])
        self.assertIn("attempt=2", p.stdout.strip().splitlines()[-1])

    def test_178_a_launch_that_starts_and_is_lost_while_start_asks(self) -> None:
        """CK291-01: 'start', given again while the launch waited, looked for attempts first and asked the queue and the accounting
        afterwards.  A launch that started and was lost in between was 'over and recorded no attempt': its number was set
        aside, a second launch submitted, the nine cut arms read as a tool fault and every rerun was refused.  Expected: the
        folder is looked at again after the answers; nothing is submitted, the number stays, the arms get their rerun."""
        import signal as sg
        drv = _drv()
        for how in ("its number was written down", "it writes its own number in that moment"):
            with self.subTest(how), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), None)
                mark, told = run / "jobid.txt", []
                if how.startswith("its number"):
                    self.assertEqual((_rsh(env, *_V28_START).returncode, self._has(mark)), (0, "700001\n"))
                    _v292_waits(slurm, "squeue", '*"-j "*')
                else:   # its command was killed inside sbatch, 'release' found no such job, the queue shows it only now
                    with _v29_held(slurm, env, _V28_START, "before") as p:
                        os.kill(p.pid, sg.SIGKILL)
                        p.wait(timeout=120)
                        self.assertEqual(_rsh(env, "release").returncode, 0)
                    self.assertTrue(_v291_until(lambda s=slurm: (s.d / "queue_700001").exists()))
                    self.assertIsNone(self._has(mark))
                    _v292_waits(slurm, "ls", "*")   # the marker is read right after the look for attempts
                with _v292_meanwhile(slurm, env, _V28_START, told) as p:
                    self.assertIsNone(p.poll(), "it waits")
                    self.assertEqual(sorted(out.glob("*/attempt_*")), [], "no attempt when it looked")
                    _v291_node_lost(drv, slurm, "700001")
                    slurm.over("700001", "NODE_FAIL")
                self.assertEqual(len(list(out.glob("*/attempt_1/run_record.json"))), 9)
                self.assertEqual((told[0], slurm.submitted(), self._has(mark)), (2, ["700001"], "700001\n"), told[1][-600:])
                self.assertEqual((sorted(run.glob("jobid.txt.over_*")), (run / _V29_LOCK).exists()), ([], False))
                self.assertRegex(told[1].strip().splitlines()[-1], r"^STOP .*arms have started.*use status / rerun")
                self._one_rerun(slurm, env, drv.spec_by_tag()["R1"]["arm_id"], ["700001"])

    def test_179_a_command_that_comes_back_late(self) -> None:
        """CK291-02: a command had read the marker of an older job (over) and waited for a slow queue; on another login node, where
        'ps' does not show it, 'release' gave its lock back and the same command submitted a job, which started.  The first
        command then went on and renamed whatever the marker held: the number of the running job.  Expected: only the older
        job's number is set aside; the running job keeps its own, and its rerun if it is cut; what the late command
        submits all the same computes nothing."""
        drv = _drv()
        kinds = TestR3V291Submission._kinds(drv)
        for label, suite, cmd, name, tags, _att in (kinds[0], kinds[3]):   # the two first attempts: each has a rerun left
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                mark, told = run / name, []
                self.assertEqual((_rsh(env, *cmd).returncode, self._has(mark)), (0, "700001\n"))
                slurm.over("700001", "CANCELLED")
                node2 = Path(td) / "node2"
                node2.mkdir()
                _mkexe(node2 / "ps", "exit 1\n")
                env2 = dict(env, PATH=f"{node2}:{env['PATH']}")
                _v292_waits(slurm, "squeue", '*" -n "*"%i"*', old_answer=True)   # the look for its own job, after the lock
                with _v292_meanwhile(slurm, env, cmd, told) as p:
                    self.assertIsNone(p.poll(), "it waits")
                    self.assertEqual(_rsh(env2, "release").returncode, 0)
                    q = _rsh(env2, *cmd)
                    self.assertEqual((q.returncode, self._has(mark)), (0, "700002\n"), q.stdout[-600:])
                    _v291_node_lost(drv, slurm, "700002")   # up to here: it has started, its arms compute
                    slurm.queued("700002", "RUNNING")
                self.assertEqual((told[0], self._has(mark), self._has(run / f"{name}.over_700001")), (2, "700002\n", "700001\n"),
                                 told[1][-600:])
                self.assertRegex(told[1].strip().splitlines()[-1], r"^STOP ")
                before = _v28_snap(out)
                for jid in slurm.submitted()[2:]:
                    rc, said = _v28_job(drv, slurm, jid)
                    self.assertEqual((rc, _v28_snap(out)), (2, before), said)
                    slurm.over(jid, "FAILED")
                slurm.over("700002", "TIMEOUT")
                self._one_rerun(slurm, env, drv.spec_by_tag()[tags[0]]["arm_id"], slurm.submitted())
        with self.subTest("the marker changes hands between the look and the rename"), tempfile.TemporaryDirectory() as td:
            label, suite, cmd, name, tags, _att = kinds[1]
            slurm, run, out, env = _v29_folder(drv, Path(td), suite)
            mark, d = run / name, slurm.d
            self.assertEqual(_rsh(env, *cmd).returncode, 0)
            slurm.over("700001", "CANCELLED")
            (d / "swap").touch()
            _mkexe(slurm.fake.bin / "mv", f'case "$*" in *.over_*) if rm "{d}/swap" 2>/dev/null; then echo 654321 > "{mark}"; fi ;; esac\n'
                                          'exec /bin/mv "$@"\n')
            p = _rsh(env, *cmd)
            self.assertEqual((p.returncode, slurm.submitted(), self._has(mark), (run / _V29_LOCK).exists()),
                             (2, ["700001"], "654321\n", False), p.stdout[-600:])
            self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP another submission .*nothing was submitted")


# ---------------------------------------------------------------------------
# Tool v2.9.3 (2026-12-23): the two verdicts of COAT3B0R3-TOOL-V291-1222 (docs/reviews/rebuttal_compare_coat3b0r3v291_20261223.md,
# ledger R3V9C-P101 / P102, R3V9A-P201).  Two login nodes can give two commands the same process number, and the files of a round of
# queries were named by it: the end of another job let an arm run again (P101).  A worker that gave up removed the empty attempt
# folder another one had just made, and a worker whose answer came late did not look whose folder it was (P102).  A batch file that
# was not written, or was cut, was submitted and run (P201).  Tests first.  Every arm function here is the stand-in: no MPM step is run.
# ---------------------------------------------------------------------------


def _v293_same_number(slurm: _V28Slurm, env: dict, waits: tuple, goes: tuple) -> tuple[int, int, str]:
    """Two runner commands at once that have the same process number ($$), as on two login nodes: two subshells of one bash.  `waits`
    is given first; in its query for job 700001 it stops until `goes` has the accounting's answer for the launch, gets its own
    answer, and stops again until `goes` has ended (Codex account.py; the accounting answers every job alike all the time).
    -> (exit code of `waits`, exit code of `goes`, what both said)"""
    d = slurm.d
    _mkexe(slurm.fake.bin / "sacct", 'j=$(printf "%s" "$*" | sed "s/.*-j //; s/ .*//")\n'
           f'gate() {{ for i in $(seq 1 1500); do if [ -e "{d}/$1" ]; then return 0; fi; sleep 0.02; done; exit 8; }}\n'
           'case "$SIDE:$j" in\n'
           f'  waits:700001) touch "{d}/waiting"; gate first; cat "{d}/state_$j"; touch "{d}/second"; gate finish ;;\n'
           f'  goes:{_V28_LAUNCH}) cat "{d}/state_$j"; touch "{d}/first"; gate second ;;\n'
           f'  *) cat "{d}/state_$j" ;;\nesac\n')
    pair = ('n=$1; shift; a=("${@:1:n}"); shift "$n"\n'
            '( export SIDE=waits; source "$RUNNER" "${a[@]}" ) > "$S/said_waits" 2>&1 &\np=$!\n'
            'for i in $(seq 1 1500); do if [ -e "$S/waiting" ]; then break; fi; sleep 0.02; done\n'
            '( export SIDE=goes; source "$RUNNER" "$@" ) > "$S/said_goes" 2>&1\nr=$?\n'
            'touch "$S/finish"\nwait "$p"\necho "$? $r"\n')
    p = subprocess.run(["bash", "-c", pair, "x", str(len(waits)), *waits, *goes], env=dict(env, RUNNER=str(RUNNER), S=str(d)),
                       capture_output=True, text=True, timeout=600)
    assert (d / "second").exists(), "the two commands did not meet: " + p.stdout + p.stderr
    one, two = p.stdout.split()
    return int(one), int(two), "".join((d / f"said_{x}").read_text(encoding="utf-8") for x in ("waits", "goes"))


class TestR3V293Submission(unittest.TestCase):
    """R3V9C-P101 and the runner's side of R3V9A-P201."""

    @staticmethod
    def _wrong(run: Path) -> list:
        """Every line of an accounting text in the run folder that gives the launch a state which is not its own (it FAILED)."""
        return sorted((p.name, ln) for p in run.rglob("*") if p.is_file() and "accounting" in p.name
                      for ln in p.read_text(encoding="utf-8").splitlines() if _V28_LAUNCH in ln and "FAILED" not in ln)

    def test_180_two_commands_with_the_same_process_number(self) -> None:
        """R3V9C-P101 (Codex account.py): the launch FAILED, which gives its arms no rerun; the late first run of R9 is over by
        TIMEOUT.  'status' on one login node and 'rerun' of R1 on another had the same process number, and so one file for the
        accounting's answers: the TIMEOUT was read as the launch's, R1 was submitted again and the set ended in PASS.  Expected,
        whichever of the two waits: no submission, and nowhere a state that is another job's."""
        drv = _drv()
        ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in TAGS}
        again = ("rerun", "--arm", ids["R1"], *_V28_GO)
        for what, waits, goes in (("status waits, the rerun goes on", ("status",), again), ("the rerun waits, status goes on", again, ("status",))):
            with self.subTest(what), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v28_folder(drv, Path(td), {**_v28_done(drv, TAGS[1:8]), **_v28_cut(drv, ["R1"], env=drv.env_record())})
                slurm.over(_V28_LAUNCH, "FAILED")
                self.assertEqual(_rsh(env, "rerun", "--arm", ids["R9"], *_V28_GO).returncode, 0)
                self.assertEqual(_v28_job(drv, slurm, "700001")[0], 0)
                slurm.over("700001", "TIMEOUT")
                rcs = _v293_same_number(slurm, env, waits, goes)
                self.assertEqual((slurm.submitted(), dict(zip((waits[0], goes[0]), rcs))), (["700001"], {"status": 0, "rerun": 2}), rcs[2][-900:])
                self.assertEqual(self._wrong(run), [], "a state of another job")
                self.assertEqual(_rsh(env, "status").returncode, 0)
                self.assertEqual(drv.load_accounting(out), {_V28_LAUNCH: "FAILED", "700001": "TIMEOUT"})
        with self.subTest("no name in the runner is made from the process number alone"):
            lines = [ln.strip() for ln in RUNNER.read_text(encoding="utf-8").splitlines() if "$$" in ln.split(" # ")[0] and not ln.startswith("#")]
            self.assertEqual([ln for ln in lines if not ln.startswith("LOCK_NOTE=")], [])

    def test_181_a_state_counts_only_with_the_number_that_was_asked_for(self) -> None:
        """R3V9C-P101: only the state was asked for and given to the job in question, whoever's it was.  Expected: number and state
        are read together; one row, and it carries the number that was asked for - anything else is no answer: nothing is recorded
        and no rerun is allowed."""
        drv = _drv()
        aid, j = drv.spec_by_tag()["R1"]["arm_id"], _V28_LAUNCH
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), _v28_cut(drv, ["R1"], env=drv.env_record()))
            raw = slurm.d / "rows"
            _mkexe(slurm.fake.bin / "sacct", f'case "$*" in *JobID,State*) cat "{raw}" ;; *) sed "s/^[^|]*|//" "{raw}" ;; esac\n')
            for what, rows in (("another job's row", "700009|TIMEOUT"), ("a longer number", f"{j}4|TIMEOUT"), ("a shorter number", f"{j[:-1]}|TIMEOUT"),
                               ("more digits before it", f"1{j}|TIMEOUT"), ("a step of the job", f"{j}.batch|TIMEOUT"), ("one of a job array", f"{j}_1|TIMEOUT"),
                               ("no number", "|TIMEOUT"), ("a blank before it", f" {j}|TIMEOUT"), ("the row twice", f"{j}|TIMEOUT\n{j}|TIMEOUT"),
                               ("another job's row beside it", f"{j}|TIMEOUT\n700009|COMPLETED"), ("only the number", f"{j}|"), ("no column", "TIMEOUT")):
                with self.subTest(what):
                    raw.write_text(rows + "\n", encoding="utf-8")
                    p = _rsh(env, "status")
                    self.assertEqual((p.returncode, drv.load_accounting(out)), (0, {}), p.stdout[-300:])
                    p = _rsh(env, "rerun", "--arm", aid, *_V28_GO)
                    self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-400:])
            for rows, state in ((f"{j}|TIMEOUT", "TIMEOUT"), (f"{j}|TIMEOUT|", "TIMEOUT"), (f"{j}|CANCELLED by 1000", "CANCELLED"), (f"\n{j}|NODE_FAIL\n", "NODE_FAIL")):
                with self.subTest(f"control: {rows!r}"):
                    raw.write_text(rows + "\n", encoding="utf-8")
                    p = _rsh(env, "status")
                    self.assertEqual((p.returncode, drv.load_accounting(out)), (0, {j: state}), p.stdout[-300:])
            self.assertEqual(_rsh(env, "rerun", "--arm", aid, *_V28_GO).returncode, 0)

    def test_182_every_submission_keeps_answers_of_its_own(self) -> None:
        """R3V9C-P101: the copy of the answers a submission was allowed on, which its job judges on, was named by the attempt and the
        process number: a later command with the same number replaced it.  Expected: a copy for every submission, and each batch
        file names its own."""
        import shlex
        drv = _drv()
        for label, suite, cmd in _v29_kinds(drv)[1:]:
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v28_folder(drv, Path(td), suite)
                slurm.over(_V28_LAUNCH, "TIMEOUT")
                twice = '( source "$RUNNER" "$@" ); a=$?; echo "CANCELLED|" > "$S/state_700001"; ( source "$RUNNER" "$@" ); echo "RC $a $?"\n'
                p = subprocess.run(["bash", "-c", twice, "x", *cmd], env=dict(env, RUNNER=str(RUNNER), S=str(slurm.d)), capture_output=True, text=True, timeout=600)
                self.assertEqual((p.stdout.splitlines()[-1], slurm.submitted()), ("RC 0 0", ["700001", "700002"]), p.stdout[-600:])
                named = []
                for jid in slurm.submitted():
                    argv = shlex.split(next(ln for ln in slurm.script(jid).splitlines() if " --run " in ln))
                    named.append(argv[argv.index("--accounting") + 1])
                self.assertEqual(sorted(set(named)), sorted(str(f) for f in run.glob("*.accounting.txt")), named)
                self.assertEqual([Path(f).read_text(encoding="utf-8").splitlines() for f in named],
                                 [[f"{_V28_LAUNCH} TIMEOUT"], [f"{_V28_LAUNCH} TIMEOUT", "700001 CANCELLED"]])

    def test_183_a_batch_file_that_is_not_whole_is_not_submitted(self) -> None:
        """R3V9A-P201 (a): none of the three submitting commands looked whether the batch file had been written: a cut one, or an older
        one of the same name, went to sbatch.  Expected: nothing is submitted, the lock is given back, and the same command
        submits when the file can be written."""
        drv = _drv()
        r1 = drv.spec_by_tag()["R1"]["arm_id"]
        names = {"the launch": "r3_slurm.sbatch", "one arm": f"r3_rerun_{r1}_attempt_2.sbatch", "the nine-arm change": "r3_rerun_env.sbatch"}
        for label, suite, cmd in _v29_kinds(drv):
            for what in ("cut, and the write reports an error", "cut without a word", "whole to look at, but the write reports an error",
                         "a folder of that name is in the way"):
                with self.subTest(f"{label}: {what}"), tempfile.TemporaryDirectory() as td:
                    slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                    cat = slurm.fake.bin / "cat"   # the text of the batch file is the one thing 'cat' gets on its standard input
                    if not what.startswith("a folder"):
                        text = "head -c -30" if what.startswith("cut") else "/bin/cat"
                        _mkexe(cat, f'if [ $# -eq 0 ]; then {text}; exit {int("error" in what)}; fi\nexec /bin/cat "$@"\n')
                    else:
                        (run / names[label]).mkdir()
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted(), (run / _V29_LOCK).exists()), (2, [], False), p.stdout[-600:])
                    self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*batch file.*nothing was submitted")
                    if not what.startswith("a folder"):
                        cat.unlink()
                    else:
                        (run / names[label]).rmdir()
                    p = _rsh(env, *cmd)
                    self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
                    self.assertEqual((run / names[label]).read_text(encoding="utf-8"), slurm.script("700001"))

    def test_187_a_command_that_cannot_make_a_folder_of_its_own(self) -> None:
        """R3V9C-P101: a run folder without room for one more name.  Expected: a submitting command says so and submits nothing; status
        shows what the queue answers, and an older state it cannot replace does not stay the current one."""
        drv = _drv()
        for label, suite, cmd in _v29_kinds(drv):
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                slurm, run, out, env = _v29_folder(drv, Path(td), suite)
                before = _v28_snap(run)
                _mkexe(slurm.fake.bin / "mktemp", "exit 1\n")
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (2, []), p.stdout[-600:])
                self.assertRegex(p.stdout.strip().splitlines()[-1], r"^STOP .*folder of its own.*nothing was submitted")
                self.assertEqual({k for k in _v28_snap(run) if k != "out"}, {k for k in before if k != "out"}, "no lock, no other file")
                (slurm.fake.bin / "mktemp").unlink()
                self.assertEqual((_rsh(env, *cmd).returncode, slurm.submitted()), (0, ["700001"]))
        with self.subTest("status"), tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = _v28_folder(drv, Path(td), _v28_cut(drv, ["R1"]))
            slurm.over(_V28_LAUNCH, "TIMEOUT")
            self.assertEqual((_rsh(env, "status").returncode, drv.load_accounting(out)), (0, {_V28_LAUNCH: "TIMEOUT"}))
            slurm.queued(_V28_LAUNCH, "RUNNING")
            _mkexe(slurm.fake.bin / "mktemp", "exit 1\n")
            self.assertIn("STATUS state=RUNNING ", _rsh(env, "status").stdout)
            self.assertEqual((drv.load_accounting(out), list(run.glob(".s3r3_call*"))), ({}, []))


@contextlib.contextmanager
def _v293_named(at: Path, act):
    """act(do) stands for the one storage call that puts the attempt folder `at` under its name; do() is that call (v2.9.2: its mkdir,
    v2.9.3: the rename of the folder the worker has made for itself)."""
    real_mkdir, real_rename = Path.mkdir, os.rename

    def mkdir(self, *a, **kw):
        return real_mkdir(self, *a, **kw) if self != at or kw.get("exist_ok") else act(lambda: real_mkdir(self, *a, **kw))

    def rename(a, b, *x, **kw):
        return real_rename(a, b, *x, **kw) if Path(b) != at else act(lambda: real_rename(a, b, *x, **kw))
    with mock.patch.object(Path, "mkdir", mkdir), mock.patch.object(os, "rename", rename):
        yield


class TestR3V293Start(unittest.TestCase):
    """R3V9C-P102 and the tool's side of R3V9A-P201."""

    @staticmethod
    def _attempt_2(drv, td: str) -> tuple:
        """R9's first attempt ended by its wall limit, its second one is next -> (results folder, the arm's folder, the attempt's folder)"""
        out = Path(td) / "out"
        _v2_write(drv, out, {"R9": [TestR3V291Start._limit(drv)]})
        arm = out / drv.spec_by_tag()["R9"]["arm_id"]
        return out, arm, arm / "attempt_2"

    @staticmethod
    def _shown(arm: Path) -> dict:
        """What stands under the name of attempt 2: its folder with everything in it, and its hash note."""
        return {f: h for f, h in _v28_snap(arm).items() if f.startswith("attempt_2")}

    @staticmethod
    def _work(drv, out: Path, job: str, ran: list, full: bool = False) -> tuple[str, str]:
        """One worker's whole way with attempt 2 of R9; ran = the jobs whose arm function was called.  full = the job's log takes no
        [START] line -> (what the worker returns, its log)"""
        class Log(io.StringIO):
            def write(self, text):
                if full and text.startswith("[START]"):
                    raise OSError(28, "No space left on device")
                return super().write(text)

        def make(sp, att):
            ran.append(job)
            return make_receipt(drv, sp["tag"], vals=s202_values()[sp["tag"]], attempt=att)
        log = Log()
        with _v27_arm(drv, make, job=job), contextlib.redirect_stdout(log):
            return drv._run_one_worker((drv.spec_by_tag()["R9"], str(out), 2, None))[1], log.getvalue()

    def test_184_a_start_that_fails_leaves_another_workers_folder(self) -> None:
        """R3V9C-P102 (Codex overlap.py, undo.py): worker A's call for the attempt folder ended with an unclear error in the moment
        worker B's folder took that name.  A removed it because it was empty; worker C made the attempt again and finished it; B,
        whose answer came late, computed it a second time over C's records - or, its log full, removed them.  Expected, however B's
        call ends: the attempt is computed once at most, a finished record keeps every byte, and if nothing was computed nothing
        stays and the attempt can start later."""
        import errno
        drv = _drv()
        for told in ("success", "an error"):
            for full in (False, True):
                with self.subTest(f"B is told late: {told}{', and its log is full' if full else ''}"), tempfile.TemporaryDirectory() as td:
                    out, arm, at = self._attempt_2(drv, td)
                    before, ran, lands, seen = _v28_snap(arm), [], [], {}

                    def act(do):
                        me = os.environ["SLURM_JOB_ID"]
                        if me == "700001":   # A: B's folder takes the name now; its own call has done nothing
                            lands.pop()()
                            raise OSError(errno.EIO, "synthetic")
                        if me != "700002":
                            return do()
                        lands.append(do)     # B: its answer is on the way while A and C go their whole way
                        seen["A"] = self._work(drv, out, "700001", ran)
                        seen["C"] = self._work(drv, out, "700003", ran)
                        seen["then"] = self._shown(arm)
                        if told == "an error":
                            raise OSError(errno.EIO, "synthetic")
                        return None
                    with _v293_named(at, act):
                        seen["B"] = self._work(drv, out, "700002", ran, full)
                    what = {k: v for k, v in seen.items() if k != "then"}
                    self.assertEqual(seen["A"][0], "NOT_STARTED", what)
                    self.assertLessEqual(len(ran), 1, f"computed by {ran}: {what}")
                    if "700003" in ran:
                        self.assertEqual(self._shown(arm), seen["then"], f"C had finished it: {what}")
                    if ran:
                        fin = drv.resolve_suite(drv.load_out(out), accounting={})["per_arm"][arm.name]
                        self.assertEqual((fin["class"], json.loads((at / drv.RUN_RECORD_NAME).read_text(encoding="utf-8"))["job_id"]), (drv.CLASS_OK, ran[0]), what)
                    else:
                        self.assertEqual(_v28_snap(arm), before, what)
                        self.assertEqual((self._work(drv, out, "700004", ran)[0], ran), ("COMPLETE", ["700004"]))

    def test_185_a_worker_looks_whose_folder_it_is(self) -> None:
        """R3V9C-P102: the call for the attempt folder says that it is done, but the answer is old: the folder is not this worker's any
        more, or it cannot be read.  Expected: the worker computes nothing, writes nothing and removes nothing there."""
        import errno
        drv = _drv()
        with self.subTest("the folder was taken away by hand, and another worker has finished the attempt"), tempfile.TemporaryDirectory() as td:
            out, arm, at = self._attempt_2(drv, td)
            ran, seen = [], {}

            def act(do):
                do()
                if os.environ["SLURM_JOB_ID"] == "700002":
                    shutil.rmtree(at)
                    seen["C"] = self._work(drv, out, "700003", ran)
                    seen["then"] = self._shown(arm)
            with _v293_named(at, act):
                res, log = self._work(drv, out, "700002", ran)
            self.assertEqual((ran, res), (["700003"], "NOT_STARTED"), log)
            self.assertEqual(self._shown(arm), seen["then"])
            self.assertEqual(drv.resolve_suite(drv.load_out(out), accounting={})["per_arm"][arm.name]["class"], drv.CLASS_OK)
        with self.subTest("nothing in the folder can be read"), tempfile.TemporaryDirectory() as td:
            out, arm, at = self._attempt_2(drv, td)
            ran, real, there = [], Path.read_bytes, []

            def read(self):
                if self.parent == at:
                    raise OSError(errno.EIO, "synthetic")
                return real(self)

            def act_2(do):
                do()
                there.append(sorted(f.name for f in at.iterdir()))
            with _v293_named(at, act_2), mock.patch.object(Path, "read_bytes", read):
                res, log = self._work(drv, out, "700002", ran)
            self.assertEqual((ran, res), ([], "NOT_STARTED"), log)
            self.assertEqual(sorted(f.name for f in at.iterdir()), there[0], "left as it is")
            self.assertRegex(log, r"\[NOT_STARTED\] .* attempt_2 .*left alone.*the arm stays closed")
        with self.subTest("a client that knows the new folder only after it has listed the arm's folder again"), tempfile.TemporaryDirectory() as td:
            out, arm, at = self._attempt_2(drv, td)
            ran, real, listed, knows = [], Path.read_bytes, os.listdir, [True]

            def read_2(self):
                if self.parent == at and not knows[0]:
                    raise FileNotFoundError(errno.ENOENT, "synthetic")
                return real(self)

            def lists(p="."):
                knows[0] = knows[0] or Path(p) == arm
                return listed(p)

            def act_3(do):
                do()
                knows[0] = False
            with _v293_named(at, act_3), mock.patch.object(Path, "read_bytes", read_2), mock.patch.object(os, "listdir", lists):
                res, log = self._work(drv, out, "700002", ran)
            self.assertEqual((ran, res), (["700002"], "COMPLETE"), log)

    def test_188_what_a_worker_that_gives_up_leaves(self) -> None:
        """R3V9C-P102, the way back: an error may be reported for what was done, and a request may be done after its error.  Expected:
        nothing stays under the attempt's name, the log names nothing that is gone, the attempt can start later, and nothing that
        arrives late reaches the attempt of the next worker."""
        import errno
        drv = _drv()
        eio = OSError(errno.EIO, "synthetic")
        real_rename, real_replace, real_unlink, real_rm, real_read = os.rename, os.replace, Path.unlink, shutil.rmtree, Path.read_bytes
        for what in ("every removal reports an error", "the folder gets its name after the error", "the folder gets its name while it is taken apart", "the note is written after the error",
                     "the note is removed after the error", "the removal of the folder stops half-way"):
            with self.subTest(what), tempfile.TemporaryDirectory() as td:
                out, arm, at = self._attempt_2(drv, td)
                before, ran, late, once, note = _v28_snap(arm), [], [], [], drv.record_hashes_path(at)

                def arrive():
                    while late:
                        with contextlib.suppress(OSError):
                            late.pop()()

                def rename(a, b, *x, **kw):
                    if Path(b) == at and what.startswith("the folder"):
                        late.append(lambda: real_rename(a, b))
                        raise eio
                    real_rename(a, b, *x, **kw)
                    if Path(a) == at and what.startswith("every"):
                        raise eio

                def replace(a, b, *x, **kw):   # the worker owns the attempt, and its start cannot be recorded
                    if Path(b) == note and what.startswith("the note"):
                        if "written" in what:
                            late.append(lambda: real_replace(a, b))
                        raise eio
                    if str(b).endswith(drv.RUN_RECORD_NAME):
                        raise eio
                    return real_replace(a, b, *x, **kw)

                def unlink(self, *a, **kw):
                    if "written" in what and self.name.startswith(f".{note.name}.") and not once:
                        once.append(1)         # the file the note was written to stays there at first
                        raise eio
                    if "removed" in what and self == note:
                        late.append(lambda: real_unlink(note))
                        raise eio
                    real_unlink(self, *a, **kw)
                    if what.startswith("every"):
                        raise eio

                def rmtree(*a, **kw):
                    if "half-way" in what or "taken apart" in what:
                        real_unlink(Path(a[0]) / drv.OWNER_NAME)
                        if "half-way" in what:
                            raise eio
                        arrive()
                        return os.rmdir(a[0])
                    real_rm(*a, **kw)
                    if what.startswith("every"):
                        raise eio

                def read(self):
                    try:
                        return real_read(self)
                    finally:
                        if self.parent == at and what == "the folder gets its name after the error":   # right after the worker has looked whose it is
                            arrive()
                with mock.patch.object(os, "rename", rename), mock.patch.object(os, "replace", replace), mock.patch.object(Path, "unlink", unlink), \
                        mock.patch.object(shutil, "rmtree", rmtree), mock.patch.object(Path, "read_bytes", read):
                    res, log = self._work(drv, out, "700002", ran)
                if "removed" not in what:
                    arrive()
                if "half-way" in what:   # what is left has a name of this worker's own
                    self.assertEqual((res, ran, self._shown(arm)), ("NOT_STARTED", [], {}), log)
                    self.assertRegex(log, r"\[NOT_STARTED\] .*\.attempt_2\.own\..*counts as nothing")
                else:
                    self.assertEqual((res, ran, _v28_snap(arm)), ("NOT_STARTED", [], before), log)
                    self.assertEqual(len(log.strip().splitlines()), 1, log)
                self.assertEqual(self._work(drv, out, "700004", ran)[0], "COMPLETE")
                arrive()
                self.assertEqual(drv.resolve_suite(drv.load_out(out), accounting={})["per_arm"][arm.name]["class"], drv.CLASS_OK, "the next worker's records")

    def test_189_a_look_that_fails_is_no_answer(self) -> None:
        """R3V9C-P102, the way back: what could not be looked at is not known to be gone, nor to be there.  Expected: the attempt's name is
        not given back while a request of this worker may still be on its way to it, nothing is asked for that is not known to be
        there, the log says what stays, and no error leaves the worker."""
        import errno
        drv = _drv()
        eio, mem = OSError(errno.EIO, "synthetic"), MemoryError("synthetic")
        real_replace, real_unlink, real_look, real_read = os.replace, Path.unlink, os.lstat, Path.read_bytes
        unseen = r"attempt_2\.record_hashes\.json.* \(cannot be looked at\), attempt_2 \(left with it\) "
        for what, exc, kept in (("the note, after its removal has reported an error", eio, unseen), ("the note, at once", eio, unseen),
                                ("the note, at once", mem, unseen), ("the file the note was written to", eio, rf"\.{unseen}"),
                                ("the mark, every time", mem, "attempt_2 is there and is left alone"),
                                ("the mark, once", mem, ""), ("the reserve", mem, "")):
            with self.subTest(f"{what}: {type(exc).__name__}"), tempfile.TemporaryDirectory() as td:
                out, arm, at = self._attempt_2(drv, td)
                ran, note, asked, once = [], drv.record_hashes_path(at), [], []

                def is_file(p):   # the file that cannot be looked at
                    return p == note if "the note," in what else p.name.startswith(f".{note.name}.") if "the file" in what else ".reserve." in p.name

                def replace(a, b, *x, **kw):   # the worker owns the attempt, and its start cannot be recorded
                    if str(b).endswith(drv.RUN_RECORD_NAME) or (Path(b) == note and "the file" in what):
                        raise eio
                    return real_replace(a, b, *x, **kw)

                def unlink(self, *a, **kw):
                    if is_file(self):
                        asked.append(self.name)
                        if "after" in what or "the file" in what:
                            raise eio
                    return real_unlink(self, *a, **kw)

                def look(p, *a, **kw):
                    if "the mark" not in what and is_file(Path(p)) and (asked or "after" not in what):
                        raise exc
                    return real_look(p, *a, **kw)

                def read(self):
                    if self == at / drv.OWNER_NAME and "the mark" in what and ("every" in what or not once):
                        once.append(1)
                        raise exc
                    return real_read(self)
                with mock.patch.object(os, "replace", replace), mock.patch.object(Path, "unlink", unlink), mock.patch.object(os, "lstat", look), \
                        mock.patch.object(Path, "read_bytes", read):
                    res, log = self._work(drv, out, "700002", ran)
                self.assertEqual((res, ran, at.is_dir()), ("NOT_STARTED", [], bool(kept)), log)
                if "at once" in what:
                    self.assertEqual((asked, note.is_file()), ([], True), "not asked for")
                if kept:
                    self.assertRegex(log, rf"\[NOT_STARTED\] .*{kept}.*the arm stays closed")
                    self.assertEqual((at / drv.OWNER_NAME).is_file(), True)
                else:
                    self.assertEqual(self._shown(arm), {}, log)
                    self.assertEqual(self._work(drv, out, "700004", ran)[0], "COMPLETE")

    def test_190_a_late_rename_meets_a_worker_with_the_same_process_number(self) -> None:
        """R3V9C-P102: a worker's hash note was refused its name, and the rename is done all the same, much later - while the next worker,
        on another node and with the same process number, has a file on the way to the same note.  Expected, whichever of its files
        that is: the next worker computes, and every record of its stands."""
        import errno
        drv = _drv()
        real_replace, real_open = os.replace, open
        for k in range(1, 20):
            with self.subTest(f"the next worker has just opened its file number {k} for the note"), tempfile.TemporaryDirectory() as td:
                out, arm, at = self._attempt_2(drv, td)
                ran, late, opened, note = [], [], [], drv.record_hashes_path(at)

                def replace(a, b, *x, **kw):
                    if Path(b) == note:
                        late.append(lambda: real_replace(a, b))
                        raise OSError(errno.EIO, "synthetic")
                    return real_replace(a, b, *x, **kw)

                def open_(p, mode="r", *a, **kw):
                    fh = real_open(p, mode, *a, **kw)
                    if "w" in mode and Path(p).name.startswith(f".{note.name}."):
                        opened.append(p)
                        if len(opened) == k:
                            with contextlib.suppress(OSError):
                                late.pop()()
                    return fh
                with mock.patch.object(os, "replace", replace):
                    self.assertEqual(self._work(drv, out, "700002", ran)[0], "NOT_STARTED")
                with mock.patch.object(drv, "_PROCESS", "another node", create=True), mock.patch.object(drv, "open", open_, create=True):
                    res, log = self._work(drv, out, "700003", ran)
                if len(opened) < k:
                    break
                got = drv.record_binding(drv.read_attempt_files(arm, 2))
                self.assertEqual((res, ran, got["faults"], got["closed"]), ("COMPLETE", ["700003"], [], True), log)
        self.assertGreater(k, 4, "the worker writes its note several times")

    def test_186_a_line_that_was_cut_computes_nothing(self) -> None:
        """R3V9A-P201 (b · c): the run line of a batch file, cut behind '--attempt 2', was the line of all nine arms ('--arms' had a
        default); cut in the word of its reason, it was a change of environment for another reason.  Expected: a line that is cut
        anywhere computes nothing, writes nothing and takes no marker.  Every cut is read by bash as Slurm would have it read; the
        interpreter in it is a stand-in that only writes its arguments down, and the tool gets those here, with the stand-in arm."""
        drv = _drv()
        cut_all = _v28_cut(drv, TAGS, env=drv.env_record())   # every arm is allowed one rerun
        kinds = {label: (suite, cmd) for label, suite, cmd in _v29_kinds(drv)}
        kinds["one arm"] = (cut_all, kinds["one arm"][1])
        for label, (suite, cmd) in kinds.items():
            with self.subTest(label), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                slurm, run, out, env = _v29_folder(drv, root, suite)
                p = _rsh(env, *cmd)
                self.assertEqual((p.returncode, slurm.submitted()), (0, ["700001"]), p.stdout[-600:])
                for f in run.glob("*.jobid"):
                    f.unlink()   # the job has to write its number itself
                if suite is None:
                    (run / "jobid.txt").unlink()
                fake, cuts = root / "interpreter", root / "cuts"
                cuts.mkdir()
                _mkexe(fake, 'printf "%s\\0" "$@" > "$CUT.args"\n')
                txt = slurm.script("700001")
                self.assertEqual(txt.count(f'"{env["S3R3_PY"]}" -I '), 1)
                txt = txt.replace(f'"{env["S3R3_PY"]}" -I ', f'"{fake}" -I ')
                self.assertNotIn(f'"{env["S3R3_PY"]}"', txt, "the real interpreter is not in what bash reads")
                self.assertTrue(txt.endswith("\n"))
                first = txt.index(f'"{fake}" -I ') + 1
                for k in range(first, len(txt) + 1):
                    (cuts / f"{k:05d}").write_text(txt[:k], encoding="utf-8")
                subprocess.run(["bash", "-c", 'for f in "$1"/*; do CUT="$f" bash "$f"; done', "x", str(cuts)], capture_output=True, timeout=600)
                whole = (len(txt) - 1, len(txt))   # the last line end may be missing
                keep, before = root / "keep", _v28_snap(run)
                shutil.copytree(run, keep)
                known, wrong, ran = {}, [], []

                def make(sp, att):
                    ran.append(sp["tag"])
                    return make_receipt(drv, sp["tag"], vals=s202_values()[sp["tag"]], attempt=att)
                for k in range(first, len(txt) + 1):
                    f = cuts / f"{k:05d}.args"
                    argv = tuple(f.read_text(encoding="utf-8").split("\0")[:-1]) if f.exists() else None   # None: bash did not come to the interpreter
                    if argv not in known:
                        ran.clear()
                        rc = 2
                        if argv is not None:
                            args = list(argv[2:])
                            if "--workers" in args[:-1]:
                                args[args.index("--workers") + 1] = "1"
                            with _v27_arm(drv, make, job="700001"):
                                try:
                                    rc = drv.main(args)
                                except SystemExit as exc:
                                    rc = exc.code if isinstance(exc.code, int) else 1
                        known[argv] = (rc != 0 and not ran and _v28_snap(run) == before, rc, len(ran))
                        if _v28_snap(run) != before:
                            shutil.rmtree(run)
                            shutil.copytree(keep, run)
                    if k not in whole and not known[argv][0]:
                        wrong.append((txt[k - 40:k], *known[argv][1:]))
                self.assertGreater(len(known), 20, "the cuts gave different lines")
                wrong.sort(key=lambda w: -w[2])
                self.assertEqual((len(wrong), wrong[:3]), (0, []), "cut there: (exit code, arms computed); none computed = it took the marker")
                want = 1 if label == "one arm" else 9
                for k in whole:
                    argv = tuple((cuts / f"{k:05d}.args").read_text(encoding="utf-8").split("\0")[:-1])
                    self.assertEqual(known[argv], (False, 0, want), "control: the whole line")
        with self.subTest("by hand, without a word about the arms"), tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with _v27_arm(drv):
                rc = drv.main(["--run", "--out", str(out), "--workers", "1"])
            self.assertEqual((rc, out.exists()), (2, False))


class TestR3Readme(unittest.TestCase):
    def test_52_readme_states_rules_labels_and_scope(self) -> None:
        txt = README.read_text(encoding="utf-8")
        for needle in ("DEVELOPMENT_DATA_ONLY", "physics_result: false", "stage3_go: false", "three_dimensional_go: false",
                       "posthoc_amendment: true", "G3B0-R3-LA-C2", REGISTRATION, STUDY_SCOPE, "s404", "35.75", "1.5",
                       "3B0_R3_TECH_HOLD", "SELF-241", "SELF-239", "SELF-240", "R3VA-P201", "R3VA-P301", "R3VA-P302",
                       "R3WC-P201", "R3WA-P301", "R3WA-P302", "개발 자료", "변이"):
            self.assertIn(needle, txt, needle)


if __name__ == "__main__":
    unittest.main(verbosity=2)
