#!/usr/bin/env python3
"""Tests-first suite for the coating 2D MPM Stage 3B-0 r2 HOLD disposition, step 1 (C-0 diagnostic block tools).

Plan: docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md (section 5-3 C-0 table, section 8 step counts,
section 10 step 1, section 11 checks 1-9).  DEVELOPMENT_DATA_ONLY: these tests check tools only - they do not
produce diagnostic numbers.  Short MPM runs below are smoke tests (labelled; never mixed with r2 cells).

Hygiene note (SELF-232): this file must not contain server addresses, address prefixes, host aliases, account
names, ports or absolute home paths.  Synthetic violations are assembled at run time from neutral pieces.
An optional external deny list (outside the repository) can be supplied with the environment variable
C0D_DENYLIST_FILE; without it that one sub-check is reported as skipped.
"""
from __future__ import annotations

import ast
import contextlib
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

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402

DRIVER_REL = "scripts/coating_mpm_stage3b0_c0_diag.py"
MAKER_REL = "scripts/make_coating_stage3b0_c0_diag_block.py"
KIT_DIR = REPO / "docs" / "reviews" / "coating_stage3b0_c0_diag_20261215"
RUNNER = KIT_DIR / "c0_diag_run.sh"
BLOCK = KIT_DIR / "c0_diag_block.txt"
README = KIT_DIR / "README.md"
GEOM_S303 = KIT_DIR / "geom_s303_20261215.json"
R2_RETURN = REPO / "docs" / "data" / "coating_stage3b0_r2_20261214" / "return_406840"

# Plan section 8 (PINCH + DWELL only) and section 5-3 arm table.
PLAN_STEPS = {"D0": 30820, "D1": 61640, "D2": 82186, "D3": 123278, "D4": 82186, "D5": 30820, "D6": 41093, "D7": 61640}
PLAN_ARMS = {
    # tag: (cells, seed, dt base cells, dt factor, nu)
    "D0": (18, 202, 36, Fraction(1, 1), Fraction(1, 2)),
    "D1": (18, 202, 36, Fraction(1, 2), Fraction(1, 4)),
    "D2": (24, 202, 24, Fraction(1, 4), Fraction(1, 4)),
    "D3": (36, 202, 36, Fraction(1, 4), Fraction(1, 4)),
    "D4": (48, 202, 48, Fraction(1, 2), Fraction(1, 2)),
    "D5": (18, 101, 36, Fraction(1, 1), Fraction(1, 2)),
    "D6": (24, 101, 24, Fraction(1, 2), Fraction(1, 2)),
    "D7": (36, 101, 36, Fraction(1, 2), Fraction(1, 2)),
}
# Task text: D0 replay must reproduce these r2 values bit for bit (otherwise diagnostic cells are not mixed with r2).
D0_P_BAR_W = 0.5394280182738233
D0_P_DWELL = 0.4946359482578486

# Frozen assets (0 bytes changed).  Values = r2 runner pins (s3b0_r2_run.sh) and files hashed on 12-15.
FROZEN_SHA256 = {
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
    "scripts/test_coating_mpm_stage3b_r2.py": "df5ba6c5e3fec0a5222330636c6e4405474e9ceef32653d376ab002314b0d518",
    "docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md": "7e206f0ce83c2dc5d63b290049a7ef45b97447f1b9b7abec783a1a2f153f35b1",
    "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh": "dab8e83a41c2ddb799b474db1870f36ff2d7f0421fe5e61d530a4ad90ae225a1",
    "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_block.txt": "9a746180c44c377a686fdcbe58edde2209f383a017a79ddf8d26769fb39b2476",
    "docs/data/coating_stage3b0_r2_20261214/return_406840/SHA256SUMS.txt": "0bf9c1b10a15f00c4d86878ac73444dd9dd5944f58f2a76a911cc273dcb64663",
    "docs/data/coating_stage3b0_r2_20261214/recheck_20261214.json": "b9b280f3f785462ea9ce02e21c6690217e2cd974d5d7bc44c8c63cfcb47ddbd7",
}

NEW_FILES = (
    DRIVER_REL,
    MAKER_REL,
    "scripts/test_coating_mpm_stage3b0_c0_diag.py",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_run.sh",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/c0_diag_block.txt",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/README.md",
    "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s303_20261215.json",
)


def _drv():
    """Import the driver lazily so that every test fails on its own before the implementation exists."""
    return importlib.import_module("coating_mpm_stage3b0_c0_diag")


def _maker():
    return importlib.import_module("make_coating_stage3b0_c0_diag_block")


def _sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def _neutral(*parts: str) -> str:
    return "".join(parts)


def _synthetic_receipts(drv, arm_set: str, *, overrides: dict | None = None) -> dict:
    """Build structurally valid diagnostic receipts with synthetic numbers (no MPM).  Test-only fixture."""
    overrides = overrides or {}
    out = {}
    for spec in drv.arm_specs(arm_set):
        n1 = int(spec["phases"][0][1])
        n2 = int(spec["phases"][1][1])
        tag = spec["tag"]
        base = 0.5 + 0.001 * int(tag[1])
        core = {
            "arm_id": spec["arm_id"],
            "status": "COMPLETE",
            "pinch_dwell_completed": True,
            "steps_done": n1 + n2,
            "sim_time": 9.23,
            "elapsed_s": 100.0,
            "ms_per_step": 100000.0 / float(n1 + n2),
            "P_bar_W": base,
            "P_bar_W_half": base + 0.05,
            "P_bar_W_double": base - 0.05,
            "P_dwell": base - 0.01,
            "I_pinch": 0.7,
            "pinched_disk_ids_dwell_end": [3, 6],
            "n_pinched_dwell_end": 2,
            "n_distinct_am_dir_dwell_end_per_disk": [0, 0, 0, 2, 0, 0, 2],
            "L_c_jn_corrected_total": 0.09,
            "L_c_jn_total_raw": 0.09,
            "theta_react_dwell_end_deg": {"eps_half": 30.0, "eps": 30.0, "eps_double": 30.0},
            "ledger_summary": {"sum_pos_blade": 0.0, "sum_pos_subproj": 0.0},
            "blade_projection_diag": {
                "PINCH": {"steps": n1, "n_jbn_positive": n1 - 10, "max_jbn": 2e-6},
                "DWELL": {"steps": n2, "n_jbn_positive": n2, "max_jbn": 1e-6},
            },
            "dwell_second_half_diag": {"steps": n2 - n2 // 2, "jbn_sum": 0.0017},
        }
        core.update(overrides.get(tag, {}))
        report = {
            "calls": n1 + n2,
            "calls_by_phase": {"PINCH": n1, "DWELL": n2},
            "internal_errors": 0,
            "unmapped_calls": 0,
            "consistency": {k: True for k in drv.CONSISTENCY_KEYS},
            "pinch_window": {},
            "pinch_series": {},
            "dwell_series": {},
            "blade_positive_work_by_phase": {},
            "ke_over_e_tot_dwell_last_step_start": 0.45,
        }
        rec = drv.build_receipt(spec, core, report, env=drv.env_record(), code_sha256=drv.code_sha256_record(), smoke=False)
        out[spec["arm_id"]] = rec
    return out


class TestC0DiagArms(unittest.TestCase):
    def test_01_arm_table_ids_cells_seeds_dt(self) -> None:
        drv = _drv()
        specs = drv.arm_specs(drv.ARM_SET_WITH_D4)
        self.assertEqual([sp["tag"] for sp in specs], ["D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7"])
        ids = [sp["arm_id"] for sp in specs]
        self.assertEqual(len(set(ids)), 8)
        for sp in specs:
            self.assertTrue(sp["arm_id"].startswith(drv.ARM_PREFIX))
            self.assertFalse(sp["arm_id"].startswith("S3B0R2_"))
            cells, seed, base, fac, _nu = PLAN_ARMS[sp["tag"]]
            self.assertEqual((sp["cells"], sp["seed"], sp["dt_base_cells"]), (cells, seed, base))
            want_dt = float(fac) * cm.dt_cfl(base)
            self.assertEqual(sp["dt"].hex(), want_dt.hex(), sp["tag"])
            self.assertEqual(sp["dt_hex"], want_dt.hex())
            self.assertEqual(sp["w_ad"], 0.0)
            self.assertEqual(sp["mu"], 0.5)
        by = {sp["tag"]: sp for sp in specs}
        # D2 (24c dt24/4) and D4 (48c dt48/2) share the same dt bit pattern (0.375 dt36).
        self.assertEqual(by["D2"]["dt"].hex(), by["D4"]["dt"].hex())
        # Diagnostic dt values reuse the exact r2 dt conventions where the plan says so.
        r2dt = {sp["arm_id"]: sp["dt_nominal"] for sp in r2.build_stage3b0_r2_specs()}
        self.assertEqual(by["D0"]["dt"].hex(), r2dt["S3B0R2_C18_MU50_DT36_S202"].hex())
        self.assertEqual(by["D7"]["dt"].hex(), r2dt["S3B0R2_C36_MU50_DT36H_S202"].hex())
        self.assertEqual(by["D6"]["dt"].hex(), r2dt["S3B0R2_C24_MU50_DT24H_S202"].hex())
        self.assertEqual(by["D1"]["dt"].hex(), (0.5 * cm.dt_cfl(36)).hex())
        without = drv.arm_specs(drv.ARM_SET_WITHOUT_D4)
        self.assertEqual([sp["tag"] for sp in without], ["D0", "D1", "D2", "D3", "D5", "D6", "D7"])
        with self.assertRaises(ValueError):
            drv.arm_specs("with_everything")

    def test_02_phases_are_pinch_and_dwell_only(self) -> None:
        drv = _drv()
        for sp in drv.arm_specs(drv.ARM_SET_WITH_D4):
            full = r2.build_stage3b_r2_phases(sp["dt"])
            ph = drv.diag_phases(sp["dt"])
            self.assertEqual(ph, full[:2], sp["tag"])
            self.assertEqual([p[0] for p in ph], ["PINCH", "DWELL"])
            self.assertEqual([tuple(p) for p in sp["phases"]], [tuple(p) for p in full[:2]])
            self.assertNotIn("RELEASE", json.dumps(sp["phases"]))
            self.assertNotIn("HOLD_FREE", json.dumps(sp["phases"]))
            # PINCH ends at the registered DWELL height, DWELL holds the blade still.
            self.assertEqual(ph[0][4], -cm.V_B)
            self.assertEqual(ph[1][4], 0.0)
            self.assertEqual(sp["y_b_end_snap"], r2.Y_B_END_R2)
            self.assertEqual(sp["y_blade0"], r2.Y_BLADE0_R2)

    def test_03_nu_float_and_exact(self) -> None:
        drv = _drv()
        for sp in drv.arm_specs(drv.ARM_SET_WITH_D4):
            want = PLAN_ARMS[sp["tag"]][4]
            self.assertEqual(Fraction(sp["nu_exact"]), want, sp["tag"])
            self.assertLessEqual(abs(sp["nu"] - float(want)), 1e-15, sp["tag"])
            self.assertLessEqual(abs(drv.nu_of(sp["cells"], sp["dt"]) - float(want)), 1e-15)
            self.assertEqual(sp["dt_cfl_cells"].hex(), cm.dt_cfl(sp["cells"]).hex())

    def test_04_step_counts_match_plan_table(self) -> None:
        drv = _drv()
        self.assertEqual(dict(drv.PLAN_STEP_TABLE), PLAN_STEPS)
        for sp in drv.arm_specs(drv.ARM_SET_WITH_D4):
            got = sum(int(p[1]) for p in sp["phases"])
            self.assertEqual(got, PLAN_STEPS[sp["tag"]], sp["tag"])
            self.assertEqual(sp["planned_steps"], got)
            full = sum(int(p[1]) for p in r2.build_stage3b_r2_phases(sp["dt"]))
            # Plan section 8: PINCH + DWELL only = 58.5 % of the full four-phase schedule.
            self.assertAlmostEqual(got / full, 0.585, delta=0.0006)
        self.assertEqual(sum(PLAN_STEPS.values()), sum(sp["planned_steps"] for sp in drv.arm_specs(drv.ARM_SET_WITH_D4)))

    def test_05_driver_calls_r2_arm_with_snap_and_custom_phases(self) -> None:
        drv = _drv()
        spec = drv.arm_specs(drv.ARM_SET_WITH_D4)[0]
        captured = {}
        real_blade = s3b.pilot.project_top_blade_unilateral

        def fake_arm(engine, r2spec, **kwargs):
            captured["r2spec"] = dict(r2spec)
            captured["kwargs"] = dict(kwargs)
            captured["blade_during"] = s3b.pilot.project_top_blade_unilateral
            n1 = int(kwargs["custom_phases"][0][1])
            n2 = int(kwargs["custom_phases"][1][1])
            return {
                "arm_id": r2spec["arm_id"], "status": "COMPLETE", "pinch_dwell_completed": True,
                "steps_done": n1 + n2, "sim_time": 9.23, "elapsed_s": 1.0, "ms_per_step": 0.01,
                "P_bar_W": None, "P_bar_W_half": None, "P_bar_W_double": None, "P_dwell": None, "I_pinch": 0.0,
                "pinched_disk_ids_dwell_end": [], "n_pinched_dwell_end": 0,
                "n_distinct_am_dir_dwell_end_per_disk": [0] * 7, "L_c_jn_corrected_total": 0.0,
                "L_c_jn_total_raw": 0.0, "theta_react_dwell_end_deg": {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0},
                "ledger_summary": {"sum_pos_blade": 0.0}, "blade_projection_diag": {},
                "dwell_second_half_diag": {"steps": 0, "jbn_sum": 0.0},
            }

        fake_engine = mock.Mock()
        fake_engine.solver.model.E = 1.0
        with mock.patch.object(r2, "run_stage3b_r2_cluster_arm", side_effect=fake_arm):
            rec = drv.run_diag_arm(fake_engine, spec)
        self.assertIs(s3b.pilot.project_top_blade_unilateral, real_blade, "blade projection must be restored")
        self.assertIsNot(captured["blade_during"], real_blade, "diagnostic observer must be installed during the run")
        kw = captured["kwargs"]
        self.assertEqual(kw["custom_phases"], r2.build_stage3b_r2_phases(spec["dt"])[:2])
        self.assertEqual(kw["y_b_end_snap_override"], r2.Y_B_END_R2)
        self.assertNotIn("n_steps_override", kw)
        rs = captured["r2spec"]
        self.assertEqual(rs["dt_nominal"].hex(), spec["dt"].hex())
        self.assertEqual((rs["cells"], rs["seed"], rs["mu"], rs["w_ad"]), (spec["cells"], spec["seed"], 0.5, 0.0))
        self.assertEqual(rs["contact_mode"], "legacy_node")
        self.assertEqual(rs["registration"], drv.DIAG_REGISTRATION)
        self.assertNotEqual(rs["registration"], r2.STAGE3B0_R2_REGISTRATION)
        self.assertEqual(rec["label"], "DEVELOPMENT_DATA_ONLY")
        self.assertIs(rec["physics_result"], False)
        self.assertIs(rec["diagnostic_only"], True)
        self.assertIsNone(rec["verdict"])


class TestC0DiagGrid(unittest.TestCase):
    def test_06_grid_rules_pass_at_48c(self) -> None:
        drv = _drv()
        self.assertEqual(cm.validate_lattice_cells(48, require_common_100=True), 800)
        for seed in (202, 101):
            gm = r2.build_stage3b_r2_cluster_geometry(seed=seed, cells=48)
            self.assertEqual(gm["grid"], 800)
            self.assertEqual(gm["n_am_halo_t0"], 0)
            self.assertEqual(gm["n_blade_halo_t0"], 0)
            self.assertEqual(gm["phi_b_end_r2"], 0.0)
            self.assertEqual(gm["phi_rel_end_r2"], 0.0)
        lat = r2.compute_lc_jn_corrected_lattice(
            [[401 / 800, 200 / 800], [402 / 800, 200 / 800]], [1.0, 1.0], 800, am_center=(0.50, 0.220), r_am=cm.R_AM,
        )
        self.assertEqual(lat["n_dir"], 2)
        rep = drv.geom_report(seeds=(202, 101), cells=(18, 24, 36, 48))
        self.assertTrue(all(e["registered_grid_rule_pass"] for e in rep["entries"]), rep)

    def test_07_s303_geometry_record_is_reproducible(self) -> None:
        drv = _drv()
        rep = drv.geom_report(seeds=(303,), cells=(18, 24, 36, 48))
        self.assertTrue(GEOM_S303.is_file(), "s303 geometry record missing")
        rec = json.loads(GEOM_S303.read_text(encoding="utf-8"))
        self.assertEqual(rec["label"], "DEVELOPMENT_DATA_ONLY")
        self.assertIs(rec["physics_result"], False)
        self.assertEqual([(e["seed"], e["cells"]) for e in rec["entries"]], [(303, c) for c in (18, 24, 36, 48)])
        for got, want in zip(rep["entries"], rec["entries"]):
            self.assertEqual(set(got.keys()), set(want.keys()))
            for k, wv in want.items():
                gv = got[k]
                if isinstance(wv, float):
                    self.assertLessEqual(abs(gv - wv), 1e-12 * max(1.0, abs(wv)), k)
                else:
                    self.assertEqual(gv, wv, k)
        self.assertEqual(rec["all_registered_grid_rule_pass"], all(e["registered_grid_rule_pass"] for e in rec["entries"]))


class TestC0DiagObserverSmoke(unittest.TestCase):
    """Short real MPM runs = smoke tests only ('연기 시험 · 판정 무관'), never diagnostic cells."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = cm.load_engine(REPO)

    def test_08_observer_crosschecks_on_12c_contact_smoke(self) -> None:
        drv = _drv()
        dt = cm.dt_cfl(12)
        n_pinch = int(math.ceil(2.0 * s3b.W_C309 / dt)) + 12
        phases = [("PINCH", n_pinch, dt, 0.0, -cm.V_B), ("DWELL", 40, dt, 0.0, 0.0)]
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
        rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=phases, y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
        self.assertIs(rec["smoke_test"], True)
        self.assertIn("연기 시험", rec["smoke_note"])
        self.assertEqual(rec["status"], "COMPLETE")
        obs = rec["observer"]
        self.assertEqual(obs["calls"], n_pinch + 40)
        self.assertEqual(obs["calls_by_phase"], {"PINCH": n_pinch, "DWELL": 40})
        self.assertEqual(obs["internal_errors"], 0)
        for k in drv.CONSISTENCY_KEYS:
            self.assertIs(obs["consistency"][k], True, k)
        self.assertIsNotNone(rec["P_bar_W"])
        self.assertIsNotNone(rec["P_bar_W_double"])
        self.assertGreater(rec["I_pinch"], 0.0)
        for wk in ("W", "W_half", "W_double"):
            win = obs["pinch_window"][wk]
            self.assertLessEqual(win["start_time"], win["end_time"])
        self.assertEqual(sum(obs["dwell_series"]["n"]), 40)
        self.assertEqual(sum(obs["pinch_series"]["n"]), n_pinch)
        ke = obs["ke_over_e_tot_dwell_last_step_start"]
        self.assertTrue(ke is None or 0.0 <= ke <= 1.0)
        self.assertEqual(rec["arm"]["phases"][0][1], n_pinch)

    def test_09_real_schedule_prefix_smoke_18c(self) -> None:
        drv = _drv()
        d0 = drv.arm_specs(drv.ARM_SET_WITH_D4)[0]
        pinch = d0["phases"][0]
        phases = [(pinch[0], 300, pinch[2], pinch[3], pinch[4])]
        rec = drv.run_smoke(self.engine, cells=18, seed=202, phases=phases, y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        self.assertEqual(rec["status"], "COMPLETE")
        self.assertEqual(rec["steps_done"], 300)
        self.assertIs(rec["smoke_test"], True)
        self.assertIsNone(rec["P_bar_W"], "300 steps do not cover the W window; value must stay undefined")
        self.assertIs(rec["observer"]["consistency"]["P_bar_W_bit_equal"], True)
        self.assertEqual(rec["observer"]["calls_by_phase"], {"PINCH": 300})

    def test_30_injected_blade_energy_is_seen_identically_by_observer_and_core(self) -> None:
        """Test-only energy injection after the blade projection (no contact: blade above the cluster), so every
        step has w_blade > 0 and the observer's sum must equal the locked core's sum_pos_blade bit for bit."""
        drv = _drv()
        real = s3b.pilot.project_top_blade_unilateral

        def injector(xy, mass, gv, *a, **k):
            ret = real(xy, mass, gv, *a, **k)
            idx = int(np.argmax(mass))
            sgn = 1.0 if gv[idx, 0] >= 0.0 else -1.0
            gv[idx, 0] += sgn * 1e-4
            return ret

        dt = cm.dt_cfl(12)
        with mock.patch.object(s3b.pilot, "project_top_blade_unilateral", injector):
            rec = drv.run_smoke(self.engine, cells=12, seed=202, phases=[("PINCH", 30, dt, 0.0, -cm.V_B)],
                                y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        self.assertIs(s3b.pilot.project_top_blade_unilateral, real)
        core_sum = rec["ledger_pinch_dwell"]["sum_pos_blade"]
        self.assertGreater(core_sum, 0.0)
        obs = rec["observer"]
        self.assertEqual(float(obs["sum_pos_blade_observed"]).hex(), float(core_sum).hex())
        self.assertIs(obs["consistency"]["sum_pos_blade_bit_equal"], True)
        bpw = obs["blade_positive_work_by_phase"]["PINCH"]
        self.assertEqual(bpw["n_w_blade_positive"], 30)
        self.assertGreater(bpw["max_w_blade_positive"], 0.0)
        self.assertGreater(bpw["n_mass_nodes_at_max"], 0)

    def test_31_truncation_and_observer_do_not_change_pinch_dwell_values(self) -> None:
        """Premise of the D0 replay (same environment): PINCH + DWELL only, with the observer, gives bit-identical
        PINCH / DWELL values to a plain r2 call whose schedule continues into RELEASE (smoke, 12c)."""
        drv = _drv()
        dt = cm.dt_cfl(12)
        n_p = int(math.ceil(s3b.W_C309 / dt)) + 8
        pinch = ("PINCH", n_p, dt, 0.0, -cm.V_B)
        dwell = ("DWELL", 30, dt, 0.0, 0.0)
        release = ("RELEASE", 20, dt, 0.0, cm.V_B)
        gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
        y0 = float(gm["y_top0"])
        spec = {"arm_id": "SMOKE_PLAIN_C12", "cells": 12, "seed": 202, "mu": 0.5, "w_ad": 0.0, "sigma_c": cm.SIGMA_C_DEFAULT,
                "contact_mode": "legacy_node", "dt_nominal": dt, "limit_s": 3600.0}
        plain = r2.run_stage3b_r2_cluster_arm(self.engine, spec, custom_phases=[pinch, dwell, release], y_blade0_override=y0)
        diag = drv.run_smoke(self.engine, cells=12, seed=202, phases=[pinch, dwell], y_blade0=y0, y_b_end_snap=None)
        self.assertEqual(plain["steps_done"], n_p + 30 + 20)
        self.assertEqual(diag["steps_done"], n_p + 30)
        for k in ("P_bar_W", "P_bar_W_half", "P_dwell", "I_pinch", "L_c_jn_corrected_total"):
            self.assertIsNotNone(diag[k], k)
            self.assertEqual(float(diag[k]).hex(), float(plain[k]).hex(), k)
        self.assertEqual(diag["pinched_disk_ids_dwell_end"], plain["pinched_disk_ids_dwell_end"])
        for ph in ("PINCH", "DWELL"):
            self.assertEqual(diag["blade_projection_diag"][ph], plain["blade_projection_diag"][ph], ph)
        self.assertEqual(diag["dwell_second_half_diag"], plain["dwell_second_half_diag"])

    def test_10_48c_smoke_runs(self) -> None:
        drv = _drv()
        d4 = {sp["tag"]: sp for sp in drv.arm_specs(drv.ARM_SET_WITH_D4)}["D4"]
        pinch = d4["phases"][0]
        rec = drv.run_smoke(self.engine, cells=48, seed=202, phases=[(pinch[0], 3, pinch[2], pinch[3], pinch[4])],
                            y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        self.assertEqual(rec["status"], "COMPLETE")
        self.assertEqual(rec["steps_done"], 3)
        self.assertEqual(rec["arm"]["grid"], 800)


class TestC0DiagEvaluation(unittest.TestCase):
    def test_11_r2_reference_constants_match_repo_receipts(self) -> None:
        drv = _drv()
        sums = {}
        for ln in (R2_RETURN / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if ln.strip():
                h, rel = ln.split(None, 1)
                sums[rel.strip()] = h
        self.assertEqual(set(drv.R2_REF), {sp["arm_id"] for sp in r2.build_stage3b0_r2_specs()})
        for aid, ref in drv.R2_REF.items():
            p = R2_RETURN / aid / "arm_receipt.json"
            self.assertEqual(_sha256(p), sums[f"{aid}/arm_receipt.json"])
            self.assertEqual(drv.R2_RECEIPT_SHA256[aid], sums[f"{aid}/arm_receipt.json"])
            rec = json.loads(p.read_text(encoding="utf-8"))
            for k in ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch"):
                self.assertEqual(float(ref[k]).hex(), float(rec[k]).hex(), f"{aid}:{k}")
            self.assertEqual(ref["pinched_disk_ids_dwell_end"], rec["pinched_disk_ids_dwell_end"])
            self.assertEqual((ref["cells"], ref["seed"]), (rec["cells"], rec["seed"]))
            self.assertEqual(ref["dt_hex"], float(rec["dt_eff"]).hex())
        self.assertEqual(drv.D0_EXPECTED_PRIMARY["P_bar_W"].hex(), D0_P_BAR_W.hex())
        self.assertEqual(drv.D0_EXPECTED_PRIMARY["P_dwell"].hex(), D0_P_DWELL.hex())
        self.assertEqual(drv.R2_REF["S3B0R2_C18_MU50_DT36_S202"]["P_bar_W"].hex(), D0_P_BAR_W.hex())

    def test_12_d0_replay_bit_compare(self) -> None:
        drv = _drv()
        recs = _synthetic_receipts(drv, drv.ARM_SET_WITH_D4, overrides={"D0": {"P_bar_W": D0_P_BAR_W, "P_dwell": D0_P_DWELL}})
        d0 = recs[drv.arm_specs(drv.ARM_SET_WITH_D4)[0]["arm_id"]]
        cmp_ok = drv.d0_replay_compare(d0)
        self.assertIs(cmp_ok["evaluated"], True)
        self.assertIs(cmp_ok["primary_bit_equal"], True)
        bumped = json.loads(json.dumps(d0))
        bumped["P_dwell"] = math.nextafter(D0_P_DWELL, 1.0)
        self.assertIs(drv.d0_replay_compare(bumped)["primary_bit_equal"], False)
        nan_rec = json.loads(json.dumps(d0))
        nan_rec["P_bar_W"] = float("nan")
        self.assertIs(drv.d0_replay_compare(nan_rec)["primary_bit_equal"], False)
        self.assertIs(drv.d0_replay_compare(None)["evaluated"], False)
        inc = json.loads(json.dumps(d0))
        inc["status"] = "TIME_LIMIT"
        self.assertIs(drv.d0_replay_compare(inc)["evaluated"], False)

    def test_13_q4_rule_outcomes(self) -> None:
        drv = _drv()
        p36 = drv.R2_REF["S3B0R2_C36_MU50_DT36H_S202"]["P_bar_W"]
        d0_ok = {"P_bar_W": D0_P_BAR_W, "P_dwell": D0_P_DWELL}

        def outcome(arm_set, extra):
            ov = {"D0": dict(d0_ok)}
            ov.update(extra)
            recs = _synthetic_receipts(drv, arm_set, overrides=ov)
            return drv.evaluate_c0_diag(recs, arm_set)["q4_rule"]

        # 48c denominator: |P48 - P36| / |P48|
        within = p36 / 0.97
        q = outcome(drv.ARM_SET_WITH_D4, {"D4": {"P_bar_W": within}})
        self.assertEqual(q["outcome"], "C2_CONDITION_MET")
        self.assertAlmostEqual(q["rel_diff_P_bar_W_36_to_48"], abs(within - p36) / abs(within), places=15)
        over = p36 / 0.94
        self.assertEqual(outcome(drv.ARM_SET_WITH_D4, {"D4": {"P_bar_W": over}})["outcome"], "C3_ESCALATE_TO_FIRST_AUTHOR")
        edge = p36 / 0.95  # rel = 0.05 up to rounding; registered tolerance 0.05 + 1e-12
        self.assertEqual(outcome(drv.ARM_SET_WITH_D4, {"D4": {"P_bar_W": edge}})["outcome"], "C2_CONDITION_MET")
        q_mis = outcome(drv.ARM_SET_WITH_D4, {"D0": {"P_bar_W": math.nextafter(D0_P_BAR_W, 0.0), "P_dwell": D0_P_DWELL},
                                              "D4": {"P_bar_W": within}})
        self.assertEqual(q_mis["outcome"], "NOT_EVALUABLE")
        self.assertIn("D0", q_mis["reason"])
        q_abs = outcome(drv.ARM_SET_WITHOUT_D4, {})
        self.assertEqual(q_abs["outcome"], "NOT_EVALUABLE")
        self.assertIn("D4", q_abs["reason"])
        q_tl = outcome(drv.ARM_SET_WITH_D4, {"D4": {"P_bar_W": within, "status": "TIME_LIMIT", "pinch_dwell_completed": False}})
        self.assertEqual(q_tl["outcome"], "NOT_EVALUABLE")

    def test_14_summary_labels_and_no_verdict(self) -> None:
        drv = _drv()
        recs = _synthetic_receipts(drv, drv.ARM_SET_WITH_D4, overrides={"D0": {"P_bar_W": D0_P_BAR_W, "P_dwell": D0_P_DWELL}})
        summ = drv.evaluate_c0_diag(recs, drv.ARM_SET_WITH_D4)
        for k, v in (("label", "DEVELOPMENT_DATA_ONLY"), ("physics_result", False), ("stage3_go", False),
                     ("three_dimensional_go", False), ("posthoc_amendment", True), ("diagnostic_only", True)):
            self.assertEqual(summ[k], v, k)
        self.assertIsNone(summ["verdict"])
        self.assertNotIn("gates", summ)
        self.assertIn("판정 아님", summ["posthoc_note"])
        self.assertIs(summ["r2_cells_mixable"], True)
        tp = summ["time_pairs_s202_nu050_to_nu025"]["P_dwell"]
        d0 = recs[drv.arm_specs(drv.ARM_SET_WITH_D4)[0]["arm_id"]]
        d1 = recs[drv.arm_specs(drv.ARM_SET_WITH_D4)[1]["arm_id"]]
        self.assertAlmostEqual(tp["18"]["rel_diff"], abs(d1["P_dwell"] - d0["P_dwell"]) / abs(d1["P_dwell"]), places=15)
        blob = json.dumps(summ, ensure_ascii=False)
        self.assertNotIn('"pass"', blob, "GC-1 form numbers must not carry a gate-like 'pass' key")
        # Not mixable: r2 rows flagged and mixed comparisons withheld.
        recs_bad = _synthetic_receipts(drv, drv.ARM_SET_WITH_D4, overrides={"D0": {"P_bar_W": 0.5, "P_dwell": 0.5}})
        summ_bad = drv.evaluate_c0_diag(recs_bad, drv.ARM_SET_WITH_D4)
        self.assertIs(summ_bad["r2_cells_mixable"], False)
        self.assertEqual(summ_bad["time_pairs_s202_nu050_to_nu025"]["P_dwell"]["24"]["reason"], "R2_CELLS_NOT_MIXABLE")
        self.assertIsNotNone(summ_bad["time_pairs_s202_nu050_to_nu025"]["P_dwell"]["18"]["rel_diff"])

    def test_15_diag_receipts_never_reach_the_r2_evaluator(self) -> None:
        drv = _drv()
        recs = _synthetic_receipts(drv, drv.ARM_SET_WITH_D4)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td)
            for aid, rec in recs.items():
                (out / aid).mkdir()
                (out / aid / "diag_receipt.json").write_text(json.dumps(rec), encoding="utf-8")
            stray = out / "S3B0R2_C18_MU50_DT36_S202"
            stray.mkdir()
            (stray / "arm_receipt.json").write_text("{}", encoding="utf-8")
            self.assertEqual(r2._load_arm_receipts_r2(out, "S3B0R2_"), {"S3B0R2_C18_MU50_DT36_S202": {}})
            loaded = drv.load_diag_receipts(out)
            self.assertEqual(set(loaded), set(recs))

    def test_16_receipt_verifier_rejects_tampering(self) -> None:
        drv = _drv()
        recs = _synthetic_receipts(drv, drv.ARM_SET_WITH_D4)
        specs = {sp["arm_id"]: sp for sp in drv.arm_specs(drv.ARM_SET_WITH_D4)}
        aid = sorted(specs)[0]
        good = recs[aid]
        self.assertIs(drv.verify_diag_receipt(good, specs[aid])["pass"], True, drv.verify_diag_receipt(good, specs[aid]))

        def bad(mut):
            r = json.loads(json.dumps(good))
            mut(r)
            return drv.verify_diag_receipt(r, specs[aid])["pass"]

        self.assertFalse(bad(lambda r: r.__setitem__("physics_result", True)))
        self.assertFalse(bad(lambda r: r.__setitem__("verdict", "3B0_R3_PASS")))
        self.assertFalse(bad(lambda r: r["arm"].__setitem__("dt_hex", (0.5 * cm.dt_cfl(36)).hex() + "0")))
        self.assertFalse(bad(lambda r: r["arm"]["phases"].append(["RELEASE", 1, 0.1, 0.0, 0.0])))
        self.assertFalse(bad(lambda r: r["observer"]["consistency"].__setitem__("P_dwell_bit_equal", False)))
        self.assertFalse(bad(lambda r: r.__setitem__("arm_id", "S3B0R2_C18_MU50_DT36_S202")))
        self.assertFalse(bad(lambda r: r["arm"].__setitem__("cells", 24)))
        self.assertFalse(bad(lambda r: r.__setitem__("steps_done", r["steps_done"] - 1)))
        self.assertFalse(bad(lambda r: r.__setitem__("P_dwell", float("nan"))))
        self.assertFalse(bad(lambda r: r.__setitem__("smoke_test", True)))
        self.assertFalse(bad(lambda r: r["observer"].__setitem__("internal_errors", 1)))


class TestC0DiagHygiene(unittest.TestCase):
    def test_17_hygiene_scanner_detects_each_category(self) -> None:
        drv = _drv()
        home_like = "/" + _neutral("ho", "me") + "/" + _neutral("some", "one") + "/x"
        ip_like = ".".join(["192", "0", "2", "7"])
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            deny = tdp / "deny.txt"
            deny.write_text(_neutral("zz", "q", "token") + "\n", encoding="utf-8")
            ident = {"tokens": [_neutral("syn", "host", "a"), _neutral("synuser", "b")], "paths": ["/syn/run/dir"]}
            cases = {
                "home_pattern": f'{{"k": "{home_like}"}}',
                "ipv4": f'{{"k": "{ip_like}"}}',
                "identity_token": '{"k": "x synhosta y"}',
                "identity_path": '{"k": "/syn/run/dir/out"}',
                "denylist_token": '{"k": "ZZQTOKEN"}',
            }
            for cat, txt in cases.items():
                res = drv.hygiene_scan_text(txt, identity=ident, deny_tokens=drv.load_denylist(deny))
                self.assertFalse(res["pass"], cat)
                self.assertGreater(res["hits"].get(cat, 0), 0, (cat, res))
                self.assertNotIn(home_like, json.dumps(res))
                self.assertNotIn(ip_like, json.dumps(res))
            clean = drv.hygiene_scan_text('{"label": "DEVELOPMENT_DATA_ONLY", "P": 0.5, "v": "3.10.20"}',
                                          identity=ident, deny_tokens=drv.load_denylist(deny))
            self.assertIs(clean["pass"], True, clean)
            d = tdp / "scan"
            d.mkdir()
            (d / "a.json").write_text(cases["ipv4"], encoding="utf-8")
            res_d = drv.hygiene_scan_dir(d, identity=ident, deny_tokens=[])
            self.assertFalse(res_d["pass"])
            self.assertEqual(res_d["files_with_hits"], ["a.json"])

    def test_18_smoke_outputs_have_no_runtime_identity(self) -> None:
        drv = _drv()
        eng = cm.load_engine(REPO)
        dt = cm.dt_cfl(12)
        rec = drv.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 30, dt, 0.0, -cm.V_B), ("DWELL", 4, dt, 0.0, 0.0)],
                            y_blade0=r2.Y_BLADE0_R2, y_b_end_snap=None)
        summ = drv.evaluate_c0_diag({rec["arm_id"]: rec}, drv.ARM_SET_WITH_D4)
        ident = drv.runtime_identity(extra_paths=[str(REPO), os.getcwd(), sys.executable, str(Path.home())])
        for blob in (json.dumps(rec, ensure_ascii=False), json.dumps(summ, ensure_ascii=False), json.dumps(drv.env_record())):
            res = drv.hygiene_scan_text(blob, identity=ident, deny_tokens=[])
            self.assertIs(res["pass"], True, res)

    def test_19_static_hygiene_of_new_files(self) -> None:
        drv = _drv()
        deny_tokens = []
        deny_env = os.environ.get("C0D_DENYLIST_FILE")
        if deny_env:
            deny_tokens = drv.load_denylist(Path(deny_env))
        else:
            print("[note] C0D_DENYLIST_FILE unset: external deny-list sub-check skipped", file=sys.stderr)
        for rel in NEW_FILES:
            p = REPO / rel
            self.assertTrue(p.is_file(), rel)
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw, rel)
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), rel)
            res = drv.hygiene_scan_text(raw.decode("utf-8"), identity={"tokens": [], "paths": []}, deny_tokens=deny_tokens)
            self.assertIs(res["pass"], True, (rel, res))
        for p in (RUNNER, BLOCK):
            txt = p.read_text(encoding="utf-8")
            self.assertNotIn("\t", txt, p.name)
            body = "\n".join(txt.splitlines()[1:]) if p.suffix == ".sh" else txt
            self.assertNotIn(chr(33), body, f"bang character in {p.name}")
        self.assertEqual(BLOCK.read_text(encoding="utf-8").splitlines()[0], "set +H")

    def test_20_new_scripts_accept_no_selftest_flag(self) -> None:
        for rel in (DRIVER_REL, MAKER_REL):
            tree = ast.parse((REPO / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "add_argument":
                    for a in node.args:
                        if isinstance(a, ast.Constant) and isinstance(a.value, str):
                            self.assertIsNone(re.match(r"--self-?test", a.value), (rel, a.value))
        for p in (RUNNER,):
            self.assertIsNone(re.search(r"^\s*--self-?test[a-z0-9-]*\)", p.read_text(encoding="utf-8"), re.M))


class TestC0DiagFrozen(unittest.TestCase):
    def test_21_frozen_assets_unchanged_and_pinned_by_driver(self) -> None:
        for rel, want in FROZEN_SHA256.items():
            self.assertEqual(_sha256(REPO / rel), want, rel)
        for ln in (R2_RETURN / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
            if ln.strip():
                h, rel = ln.split(None, 1)
                self.assertEqual(_sha256(R2_RETURN / rel.strip()), h, rel)
        drv = _drv()
        for rel, want in drv.FROZEN_PINS.items():
            self.assertEqual(FROZEN_SHA256[rel], want, rel)
        runtime = {k for k in FROZEN_SHA256 if k.endswith(".py") and "/test_" not in k}
        self.assertEqual(set(drv.FROZEN_PINS), runtime)
        ok, errs = drv.verify_frozen_pins(REPO)
        self.assertTrue(ok, errs)


def _mkexe(path: Path, body: str) -> None:
    path.write_text("#" + chr(33) + "/bin/bash\n" + body, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR)


class _FakeSlurm:
    """Fake sinfo / squeue / sbatch driven by small control files."""

    def __init__(self, td: Path) -> None:
        self.bin = td / "fakebin"
        self.bin.mkdir()
        self.ctl = td / "ctl"
        self.ctl.mkdir()
        self.sbatch_log = td / "sbatch_calls.log"
        self.sbatch_copy = td / "sbatch_script_copy.txt"
        for name, val in (("rc", "0"), ("same_name", ""), ("qos", "cpu-60 20"), ("state", "RUNNING")):
            (self.ctl / name).write_text(val + "\n", encoding="utf-8")
        _mkexe(self.bin / "sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|100/508/0/608"\n')
        _mkexe(
            self.bin / "squeue",
            f'rc=$(cat "{self.ctl}/rc")\n'
            'if [ "$rc" -ne 0 ]; then exit "$rc"; fi\n'
            'case "$*" in\n'
            f'  *"-n "*) cat "{self.ctl}/same_name" | sed "/^$/d"; exit 0 ;;\n'
            f'  *"%q %C"*) cat "{self.ctl}/qos"; exit 0 ;;\n'
            f'  *"-j "*) cat "{self.ctl}/state"; exit 0 ;;\n'
            '  *) exit 0 ;;\n'
            'esac\n',
        )
        _mkexe(self.bin / "sbatch", f'echo "$*" >> "{self.sbatch_log}"\nfor a in "$@"; do last="$a"; done\ncat "$last" > "{self.sbatch_copy}"\necho "999123"\n')

    def set(self, name: str, val: str) -> None:
        (self.ctl / name).write_text(val + "\n", encoding="utf-8")

    def calls(self) -> int:
        return len(self.sbatch_log.read_text(encoding="utf-8").splitlines()) if self.sbatch_log.exists() else 0


class TestC0DiagRunner(unittest.TestCase):
    def _env(self, td: Path, fake: _FakeSlurm, run_dir: Path, extra: dict | None = None) -> dict:
        e = {k: v for k, v in os.environ.items() if not k.startswith("C0D_")}
        e["PATH"] = f"{fake.bin}:{e.get('PATH', '')}"
        e["C0D_RUN_DIR"] = str(run_dir)
        e["C0D_CODE_DIR"] = str(REPO)
        e["C0D_PY"] = sys.executable
        if extra:
            e.update(extra)
        return e

    def _sh(self, env: dict, *args: str) -> subprocess.CompletedProcess:
        return subprocess.run(["bash", str(RUNNER), *args], env=env, capture_output=True, text=True, timeout=900)

    def test_22_block_sync_md5_and_pins(self) -> None:
        mk = _maker()
        sh_bytes = RUNNER.read_bytes()
        blk = BLOCK.read_text(encoding="utf-8")
        m_body = re.search(r"cat >> .*?<<'" + mk.DELIM + r"'\n(.*?)\n" + mk.DELIM + r"\n", blk, re.S)
        self.assertIsNotNone(m_body)
        reconstructed = ("#" + chr(33) + "/bin/bash\n" + m_body.group(1) + "\n").encode("utf-8")
        self.assertEqual(reconstructed, sh_bytes, "block body != runner")
        self.assertIn(hashlib.md5(sh_bytes).hexdigest(), blk)
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(mk.main(["--check"]), 0)
        m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_bytes.decode("utf-8"), re.S)
        self.assertIsNotNone(m_pins)
        pins = {}
        for ln in m_pins.group(1).splitlines():
            if ln.strip():
                h, rel = ln.split(None, 1)
                pins[rel.strip()] = h
        self.assertEqual(pins, dict(mk.CODE_PINS))
        for rel, h in pins.items():
            self.assertEqual(_sha256(REPO / rel), h, rel)
        self.assertIn(DRIVER_REL, pins)
        self.assertFalse(any("/test_" in rel for rel in pins), "tests are not shipped in the code bundle")

    def test_23_code_tgz_complete_and_neutral(self) -> None:
        mk = _maker()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            tgz = tdp / "c0_diag_code.tgz"
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(mk.main(["--make-code-tgz", str(tgz)]), 0)
            with tarfile.open(tgz, "r:gz") as tf:
                names = sorted(m.name for m in tf.getmembers() if m.isfile())
                for m in tf.getmembers():
                    self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""), m.name)
                    self.assertFalse(m.name.startswith("/") or ".." in m.name.split("/"))
            self.assertEqual(names, sorted(mk.CODE_PINS))
            dest = tdp / "code"
            dest.mkdir()
            with tarfile.open(tgz, "r:gz") as tf:
                tf.extractall(dest)
            p = subprocess.run([sys.executable, "-I", str(dest / DRIVER_REL), "--check"], capture_output=True, text=True,
                               timeout=900, cwd=str(tdp))
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertEqual(json.loads(p.stdout)["status"], "CHECK_C0_DIAG_OK")
            p2 = subprocess.run([sys.executable, "-I", str(dest / DRIVER_REL), "--probe", "12", "--probe-steps", "2"],
                                capture_output=True, text=True, timeout=900, cwd=str(tdp))
            self.assertEqual(p2.returncode, 0, p2.stdout + p2.stderr)
            self.assertEqual(json.loads(p2.stdout)["steps_done"], 2)

    def test_24_runner_ignores_generic_env_and_enforces_marker(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            decoy = tdp / "other_track"
            decoy.mkdir()
            (decoy / "keep.txt").write_text("other track\n", encoding="utf-8")
            before = sorted(p.name for p in decoy.iterdir())
            run_dir = tdp / "c0run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir, {"RUN_DIR": str(decoy), "OUT_DIR": str(decoy / "out"),
                                                 "CODE_ROOT": str(decoy), "PY_VENV": "/bin/false"})
            p = self._sh(env, "check")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("CHECK_OK", p.stdout)
            self.assertIn("ignored", p.stdout)
            self.assertEqual((run_dir / ".c0d_stage_marker").read_text(encoding="utf-8"), "coating_stage3b0_c0_diag_20261215\n")
            st = self._sh(env, "status")
            self.assertEqual(st.returncode, 0, st.stdout + st.stderr)
            self.assertIn(f"run_dir={run_dir}", st.stdout)
            self.assertIn("marker=OK", st.stdout)
            self.assertEqual(sorted(p.name for p in decoy.iterdir()), before, "decoy folder must be untouched")
            # A non-empty folder without the marker is refused (another track's folder).
            other = tdp / "notmine"
            other.mkdir()
            (other / "data.txt").write_text("x\n", encoding="utf-8")
            env2 = self._env(tdp, fake, other)
            p2 = self._sh(env2, "check")
            self.assertEqual(p2.returncode, 2, p2.stdout)
            self.assertFalse((other / ".c0d_stage_marker").exists())
            for cmd in ("status", "bundle", "bundle-partial", "dry-bench"):
                self.assertEqual(self._sh(env2, cmd).returncode, 2, cmd)
            # Marker content mismatch is refused too.
            (run_dir / ".c0d_stage_marker").write_text("other_stage\n", encoding="utf-8")
            self.assertEqual(self._sh(env, "status").returncode, 2)
            self.assertEqual(fake.calls(), 0)

    def test_25_runner_start_guards_and_single_submission(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "c0run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir)
            self.assertEqual(self._sh(env, "check").returncode, 0)
            go = ("start", "--confirm-first-author-go", "--confirm-dft-notified")
            # 1) flags required
            self.assertEqual(self._sh(env, "start", "--confirm-first-author-go").returncode, 2)
            self.assertEqual(self._sh(env, *go, "--bogus").returncode, 2)
            # 2) dry-bench result required
            p_nodb = self._sh(env, *go)
            self.assertEqual(p_nodb.returncode, 2)
            self.assertIn("dry-bench", p_nodb.stdout)
            probe36 = {"cells": 36, "status": "COMPLETE", "steps_done": 200, "elapsed_s": 70.0, "ms_per_step": 350.0,
                       "I_pinch": 1e-4, "peak_rss_gb": 0.2}
            probe48 = {"cells": 48, "status": "COMPLETE", "steps_done": 200, "elapsed_s": 140.0, "ms_per_step": 700.0,
                       "I_pinch": 1e-4, "peak_rss_gb": 0.3}
            db = drv.dry_bench_rule(probe36, probe48, workers=8, slurm_mem_gb=32.0, steps=200)
            self.assertEqual(db["decision"], "OK_D4_IN")
            (run_dir / "c0d_dry_bench.json").write_text(json.dumps(db), encoding="utf-8")
            (run_dir / ".c0d_dry_bench_status").write_text("OK_D4_OUT\n", encoding="utf-8")
            self.assertEqual(self._sh(env, *go).returncode, 2, "marker must match the dry-bench JSON decision")
            (run_dir / ".c0d_dry_bench_status").write_text("OK_D4_IN\n", encoding="utf-8")
            # 3) queue guards
            fake.set("same_name", "12345 cpu s3b0c0dg x R 1:00 1 n")
            self.assertEqual(self._sh(env, *go).returncode, 2)
            fake.set("same_name", "")
            for bad in ("cpu-60 53", "cpu-60 missing", "cpu-60 -1", "cpu-60", "cpu-60 NaN"):
                fake.set("qos", bad)
                self.assertEqual(self._sh(env, *go).returncode, 2, bad)
            fake.set("qos", "cpu-60 0")
            fake.set("rc", "1")
            self.assertEqual(self._sh(env, *go).returncode, 2)
            fake.set("rc", "0")
            # requested cores must also fit under the cap minus the reserved share of the other wave
            self.assertEqual(self._sh(dict(env, C0D_SLURM_CPUS="41", C0D_WORKERS="8"), *go).returncode, 2)
            self.assertEqual(fake.calls(), 0)
            # 4) valid start submits exactly once
            fake.set("qos", "cpu-60 20")
            p_ok = self._sh(env, *go)
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            self.assertEqual(fake.calls(), 1)
            sb = fake.sbatch_copy.read_text(encoding="utf-8")
            self.assertIn("--arm-set with_d4", sb)
            self.assertIn("#SBATCH --qos=cpu-60", sb)
            self.assertIn("#SBATCH --cpus-per-task=8", sb)
            self.assertIn("#SBATCH --time=36:00:00", sb)
            self.assertIn("--limit-s 128700", sb)
            self.assertNotIn("RUN_DIR", sb)
            self.assertEqual((run_dir / "arm_set.txt").read_text(encoding="utf-8").strip(), "with_d4")
            st = self._sh(env, "status")
            self.assertIn("arms_done=0/8", st.stdout)
            self.assertIn("job=999123", st.stdout)
            # 5) no second submission while a job id is recorded
            self.assertEqual(self._sh(env, *go).returncode, 2)
            self.assertEqual(fake.calls(), 1)

    def test_26_runner_dry_bench_tiny_real_probes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "c0run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir, {"C0D_DRY_BENCH_STEPS": "2"})
            self.assertEqual(self._sh(env, "check").returncode, 0)
            p = self._sh(env, "dry-bench")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            marker = (run_dir / ".c0d_dry_bench_status").read_text(encoding="utf-8")
            self.assertIn(marker, ("OK_D4_IN\n", "OK_D4_OUT\n"))
            res = json.loads((run_dir / "c0d_dry_bench.json").read_text(encoding="utf-8"))
            self.assertEqual(res["decision"] + "\n", marker)
            self.assertEqual(res["steps"], 2)
            self.assertIn("rule", res)
            self.assertEqual(fake.calls(), 0)

    def test_27_dry_bench_rule_is_fixed_and_fail_closed(self) -> None:
        drv = _drv()
        ok36 = {"cells": 36, "status": "COMPLETE", "steps_done": 200, "elapsed_s": 70.0, "ms_per_step": 350.0,
                "I_pinch": 1e-4, "peak_rss_gb": 0.2}

        def p48(ms, rss=0.3, **kw):
            d = {"cells": 48, "status": "COMPLETE", "steps_done": 200, "elapsed_s": ms * 0.2, "ms_per_step": ms,
                 "I_pinch": 1e-4, "peak_rss_gb": rss}
            d.update(kw)
            return d

        self.assertEqual(drv.DRY_BENCH_SAFETY, 1.5)
        self.assertEqual(drv.ARM_BUDGET_H, 36.0)
        anchor = drv.ANCHOR_36C_MS_PER_STEP
        self.assertEqual(anchor.hex(), drv.R2_REF["S3B0R2_C36_MU50_DT36_S202"]["ms_per_step"].hex())
        # Boundary: predicted D4 hours * 1.5 == 36 h exactly -> include; a hair above -> exclude.
        ms_edge = 350.0 * (36.0 / 1.5) * 3.6e6 / (anchor * PLAN_STEPS["D4"])
        r_in = drv.dry_bench_rule(ok36, p48(ms_edge * (1.0 - 1e-9)), workers=8, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(r_in["decision"], "OK_D4_IN", r_in)
        r_out = drv.dry_bench_rule(ok36, p48(ms_edge * (1.0 + 1e-6)), workers=8, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(r_out["decision"], "OK_D4_OUT", r_out)
        self.assertIn("TIME", r_out["d4_reason"])
        # memory rule: rss48 + (workers - 1) * rss36 <= 0.8 * mem  ->  30 + 7 * 0.2 = 31.4 > 25.6
        r_mem = drv.dry_bench_rule(ok36, p48(700.0, rss=30.0), workers=8, slurm_mem_gb=32.0, steps=200)
        self.assertEqual(r_mem["decision"], "OK_D4_OUT")
        self.assertIn("MEMORY", r_mem["d4_reason"])
        for bad in (p48(700.0, status="TIME_LIMIT"), p48(700.0, steps_done=199), p48(700.0, I_pinch=0.0),
                    p48(float("nan")), p48(700.0, elapsed_s=1000.0), p48(700.0, peak_rss_gb=None)):
            self.assertEqual(drv.dry_bench_rule(ok36, bad, workers=8, slurm_mem_gb=32.0, steps=200)["decision"], "FAIL")
        self.assertEqual(drv.dry_bench_rule(dict(ok36, cells=24), p48(700.0), workers=8, slurm_mem_gb=32.0, steps=200)["decision"], "FAIL")

    def test_28_runner_bundle_full_and_partial(self) -> None:
        drv = _drv()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            fake = _FakeSlurm(tdp)
            run_dir = tdp / "c0run"
            run_dir.mkdir()
            env = self._env(tdp, fake, run_dir)
            self.assertEqual(self._sh(env, "check").returncode, 0)
            out = run_dir / "out"
            out.mkdir()
            (run_dir / "arm_set.txt").write_text("without_d4\n", encoding="utf-8")
            recs = _synthetic_receipts(drv, drv.ARM_SET_WITHOUT_D4)
            for aid, rec in recs.items():
                (out / aid).mkdir()
                (out / aid / "diag_receipt.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            summ = drv.make_summary(recs, drv.ARM_SET_WITHOUT_D4, wall_s=1.0)
            (out / "c0_diag_summary.json").write_text(json.dumps(summ, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            p = self._sh(env, "bundle")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertIn("BUNDLED file=c0_diag_receipt.tgz class=verified_complete", p.stdout)
            tgz = run_dir / "c0_diag_receipt.tgz"
            with tarfile.open(tgz, "r:gz") as tf:
                names = sorted(m.name for m in tf.getmembers() if m.isfile())
                for m in tf.getmembers():
                    self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""))
            self.assertIn("SHA256SUMS.txt", names)
            self.assertIn("env_host.json", names)
            self.assertEqual(len([n for n in names if n.endswith("/diag_receipt.json")]), 7)
            # Tampered physics_result -> refused
            first = sorted(recs)[0]
            tam = json.loads((out / first / "diag_receipt.json").read_text(encoding="utf-8"))
            tam["physics_result"] = True
            (out / first / "diag_receipt.json").write_text(json.dumps(tam), encoding="utf-8")
            self.assertEqual(self._sh(env, "bundle").returncode, 2)
            # Hygiene leak (runtime home path) -> refused even for partial recovery
            leak = json.loads(json.dumps(recs[first]))
            leak["note_extra"] = str(Path.home()) + "/leak"
            (out / first / "diag_receipt.json").write_text(json.dumps(leak), encoding="utf-8")
            self.assertEqual(self._sh(env, "bundle").returncode, 2)
            pp = self._sh(env, "bundle-partial")
            self.assertEqual(pp.returncode, 2, pp.stdout)
            self.assertIn("HYGIENE", pp.stdout + pp.stderr)
            # Missing arm -> full bundle refused, partial bundle allowed
            shutil.rmtree(out / first)
            self.assertEqual(self._sh(env, "bundle").returncode, 2)
            pp2 = self._sh(env, "bundle-partial")
            self.assertEqual(pp2.returncode, 0, pp2.stdout + pp2.stderr)
            self.assertIn("BUNDLED_PARTIAL file=c0_diag_partial_receipt.tgz class=partial_or_unverified arms=6/7", pp2.stdout)
            st = self._sh(env, "status")
            self.assertIn("arms_done=6/7", st.stdout)
            self.assertEqual(fake.calls(), 0)


class TestC0DiagRunPath(unittest.TestCase):
    def test_32_run_path_plumbing_with_tiny_phases(self) -> None:
        """--run end to end with a worker pool, using tiny patched schedules (smoke only: 3 + 2 steps per arm).
        Receipts, summary, verify-out and the partial bundle must work on real (tiny) receipts."""
        drv = _drv()

        def tiny_phases(dt):
            full = r2.build_stage3b_r2_phases(float(dt))
            p, d = full[0], full[1]
            return [(p[0], 3, p[2], p[3], p[4]), (d[0], 2, d[2], d[3], d[4])]

        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            out = tdp / "out"
            with mock.patch.object(drv, "diag_phases", tiny_phases), \
                    mock.patch.dict(drv.PLAN_STEP_TABLE, {k: 5 for k in drv.PLAN_STEP_TABLE}), \
                    contextlib.redirect_stdout(io.StringIO()):
                rc = drv.main(["--run", "--out", str(out), "--workers", "2", "--arm-set", drv.ARM_SET_WITH_D4, "--limit-s", "3600"])
                self.assertEqual(rc, 0)
                recs = drv.load_diag_receipts(out)
                self.assertEqual(len(recs), 8)
                for aid, rec in recs.items():
                    self.assertEqual(rec["status"], "COMPLETE", aid)
                    self.assertEqual(rec["steps_done"], 5, aid)
                    self.assertEqual(rec["observer"]["calls_by_phase"], {"PINCH": 3, "DWELL": 2}, aid)
                    for k in drv.CONSISTENCY_KEYS:
                        self.assertIs(rec["observer"]["consistency"][k], True, (aid, k))
                    self.assertIs(rec["code_sha256"]["frozen_pins_ok"], True)
                d0 = recs["C0D_D0_C18_DT36_S202"]
                self.assertIs(d0["d0_replay"]["evaluated"], True)
                self.assertIs(d0["d0_replay"]["primary_bit_equal"], False)
                summ = json.loads((out / drv.SUMMARY_NAME).read_text(encoding="utf-8"))
                self.assertIsNone(summ["verdict"])
                self.assertIs(summ["r2_cells_mixable"], False)
                self.assertEqual(summ["q4_rule"]["outcome"], "NOT_EVALUABLE")
                self.assertEqual(summ["n_usable"], 0, "tiny runs leave P_bar_W undefined, so no cell is usable")
                self.assertEqual(drv.main(["--verify-out", "--out", str(out), "--arm-set", drv.ARM_SET_WITH_D4]), 2)
                run_dir = tdp
                rc_b, line = drv.make_bundle(out_dir=out, run_dir=run_dir, arm_set=drv.ARM_SET_WITH_D4,
                                             dest=run_dir / "p.tgz", partial=True, extra_paths=[], deny_tokens=[])
            self.assertEqual(rc_b, 0, line)
            self.assertIn("BUNDLED_PARTIAL", line)
            self.assertIn("arms=8/8", line)


class TestC0DiagReadme(unittest.TestCase):
    def test_29_readme_states_rules_labels_and_tables(self) -> None:
        txt = README.read_text(encoding="utf-8")
        for needle in ("DEVELOPMENT_DATA_ONLY", "physics_result: false", "stage3_go: false", "three_dimensional_go: false",
                       "posthoc_amendment: true", "diagnostic_only: true", "판정 아님", "≤ 5 %", "C-2", "C-3",
                       "123,278", "82,186", "30,820", "s303", "36 h", "1.5", "D0", "C3R2A-P202", "C3R2C-P203",
                       "SELF-232", "개발 자료"):
            self.assertIn(needle, txt, needle)


if __name__ == "__main__":
    unittest.main(verbosity=2)
