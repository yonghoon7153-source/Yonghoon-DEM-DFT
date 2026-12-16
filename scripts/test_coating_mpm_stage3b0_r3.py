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

Hygiene note (SELF-232): this file must not contain server addresses, address prefixes, host aliases, account
names, ports or absolute home paths.  Synthetic violations are assembled at run time from neutral pieces.
Heavy grid smoke (18 / 24 / 36 / 48c x 200 steps) runs by default; set S3R3_SKIP_HEAVY=1 to skip it locally.
"""
from __future__ import annotations

import ast
import contextlib
import copy
import gzip
import hashlib
import importlib
import io
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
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
        recs = drv.nonfinite_walk(core, site="core_return") + drv.nonfinite_walk(obs, site="observer")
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
            self.assertIn(rec["status"], ("EXCEPTION:ValueError", "EXCEPTION:ArithmeticError"))
            ex = rec["exception"]
            self.assertIn(ex["first_repo_module"], drv.LOCKED_CORE_FILES)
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
            return {"class": cls, "identity": ident, "env_key": {"k": env}, "attempt": att, "input_pin": pin,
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
        """R3VC-P302: a finite-coordinate PINCH exit with a non-finite w_blade at the same step is TECH-arm first."""
        drv = _drv()
        spec = drv.spec_by_tag()["R7"]
        mut = early_stop_mut(drv, spec, "DOMAIN_EXIT_PINCH", 500, {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
        rec = make_receipt(drv, "R7", core_mut=mut, extra_records=[nf_step("w_blade", "PINCH", 500, 500)])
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
            rec = make_receipt(drv, "R7", core_mut=mut,
                               obs_mut=lambda o, p=pbar: o["loads_observed"].update(P_bar_W=p, P_bar_W_half=p, P_bar_W_double=p,
                                                                                    I_pinch=float("nan")),
                               extra_records=[nf_step("j_bn", "PINCH", 2, 2)])
            res = classify(drv, "R7", rec)
            self.assertEqual(res["class"], drv.CLASS_TECH_ARM, (pbar, res))
            self.assertEqual(res["fail_reasons"], [], "P_bar_W from a PINCH load NaN is not a finite nonzero-pinch FAIL")
            self.assertEqual(res["tech_reasons_tool"], [])
        # K_after NaN does not touch the loads: they are still compared, so a 1-ULP stored P_bar_W edit is TECH-tool
        def k_nan(c):
            c["ledger_summary"]["sum_pos_blade"] = float("nan")
            c["ledger_summary"]["sum_pos_subproj"] = float("nan")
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
                (d / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
                (d / drv.RUN_RECORD_NAME).write_text(json.dumps(run_record(drv, tag)), encoding="utf-8")
            summ_p = out / drv.SUMMARY_NAME
            drv.make_summary(out, wall_s=1.0)
            self.assertEqual(json.loads(summ_p.read_text(encoding="utf-8"))["verdict"], drv.VERDICT_PASS)
            with mock.patch.object(drv, "evaluate_r3", side_effect=RuntimeError("crash")):
                with self.assertRaises(RuntimeError):
                    drv.make_summary(out, wall_s=1.0)
            self.assertFalse(summ_p.exists(), "a stale PASS summary must not survive a failing evaluation")
            bad = make_receipt(drv, "R1", vals={**vals["R1"], "P_dwell": 0.0})
            (out / bad["arm_id"] / "attempt_1" / drv.RECEIPT_NAME).write_text(json.dumps(bad), encoding="utf-8")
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
        full = {"python_version": "3.10.20", "numpy_version": "1.26.4", "blas_name": "openblas64", "blas_version": "0.3.23",
                "blas_core": "SkylakeX", "cpu_model": "Synthetic CPU"}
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
                          ("jerr", ""), ("sacct", "COMPLETED 0:0")):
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
        e["S3R3_PY"] = sys.executable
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
                tf.extractall(dest)
            p = subprocess.run([sys.executable, "-I", str(dest / DRIVER_REL), "--check"], capture_output=True, text=True,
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
            fake.set("sacct", "COMPLETED 0:0")
            st2 = self._sh(env, "status")
            self.assertIn("state=LEFT_QUEUE_ACCOUNTING_COMPLETED", st2.stdout)
            self.assertIn("squeue_error=Invalid job id specified", st2.stdout)
            self.assertEqual((out / "job_accounting.txt").read_text(encoding="utf-8").split(), ["999123", "COMPLETED"])
            fake.set("sacct", "")
            st3 = self._sh(env, "status")
            self.assertIn("state=SQUEUE_ERROR_RC_1", st3.stdout)
            fake.set("sacct", "OUT_OF_MEMORY 0:125")
            st4 = self._sh(env, "status")
            self.assertIn("state=LEFT_QUEUE_ACCOUNTING_OUT_OF_MEMORY", st4.stdout, "a long state must not be cut (parsable sacct)")
            self.assertEqual((out / "job_accounting.txt").read_text(encoding="utf-8").split(), ["999123", "OUT_OF_MEMORY"])
            for txt in (st.stdout, st2.stdout, st3.stdout, st4.stdout):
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
                (d / drv.RECEIPT_NAME).write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
                (d / drv.RUN_RECORD_NAME).write_text(json.dumps(run_record(drv, tag), indent=2) + "\n", encoding="utf-8")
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
                (d / drv.RECEIPT_NAME).write_text(json.dumps(rec), encoding="utf-8")
                (d / drv.RUN_RECORD_NAME).write_text(json.dumps(rr), encoding="utf-8")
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
    def test_51_run_path_plumbing_with_tiny_phases(self) -> None:
        """--run end to end with a worker pool and tiny patched schedules (smoke only: 2 + 1 + 1 + 1 steps per arm)."""
        drv = _drv()

        def tiny(dt):
            full = r2.build_stage3b_r2_phases(float(dt))
            return [(p[0], 2 if p[0] == "PINCH" else 1, p[2], p[3], p[4]) for p in full]

        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            with mock.patch.object(drv, "r3_phases", tiny), \
                    mock.patch.dict(drv.PLAN_STEPS, {k: 5 for k in drv.PLAN_STEPS}), \
                    contextlib.redirect_stdout(io.StringIO()) as buf:
                rc = drv.main(["--run", "--out", str(out), "--workers", "2", "--limit-s", "3600", "--attempt", "1", "--arms", "all"])
                self.assertEqual(rc, 0)
                inp = drv.load_out(out)
                self.assertEqual(len(inp), 9)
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
                summ = json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertIn(summ["verdict"], (drv.VERDICT_TECH, drv.VERDICT_HOLD, drv.VERDICT_PASS))
                log = buf.getvalue()
                self.assertIn("R3_RUN_DONE", log)
                self.assertNotIn("verdict", log)
                self.assertIsNone(re.search(r"\d\.\d{4,}", log), "run log carries no gate values")
            self.assertEqual(drv.main(["--verify-out", "--out", str(out)]), 2, "tiny receipts are outside the registration")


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
