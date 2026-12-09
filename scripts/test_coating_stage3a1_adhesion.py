#!/usr/bin/env python3
"""Tests-first suite for Coating Stage 3A-1 W_ad > 0 (C3-07, T_AD1..T_AD7, COAT3A1-R2-P2-01 & P3-01..02).

Strictly local CPU unit & short active-contact checks (0 production hit2 runs, 0 remote calls).
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as s3a  # noqa: E402


class TestCoatingStage3A1Adhesion(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.engine = s3a.load_engine(REPO)

    def test_T_AD1_wad_zero_bit_exact_active_contact(self) -> None:
        """T_AD1: W_ad = 0 must remain bit-exact no-op on active-contact 12c MU50 600 steps."""
        r_def = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=0.0,
            n_steps_override=600,
            contact_mode="legacy_node",
        )
        r_exp = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=0.0,
            sigma_c=0.5 * s3a.SIGMA_Y,
            n_steps_override=600,
            contact_mode="legacy_node",
        )
        self.assertGreater(r_def["I_pinch"], 0.0, "600 steps at 12c must have active contact")
        # COAT3A1-IMPL-P2-03: pin upstream afd05b631 final_state_sha256 directly (non-circular)
        self.assertEqual(
            r_def["final_state_sha256"],
            "d786174641f064e41834d12bc2b2d3920d3fd570bc2404d079bc38b7bc716f57",
        )
        self.assertEqual(r_def["final_state_sha256"], r_exp["final_state_sha256"])
        self.assertEqual(r_def["I_pinch"], r_exp["I_pinch"])
        self.assertEqual(r_exp["ledger_summary"]["cum_D_coh"], 0.0)
        self.assertEqual(r_exp["ledger_summary"]["e_coh_end"], 0.0)
        self.assertEqual(r_exp["adhesion"]["active_coh_particles_max"], 0)
        # COAT3A1-IMPL-P1-01: non-finite T_coh / T_coh_over_dt_eff must be serialized as None
        self.assertIsNone(r_def["adhesion"]["T_coh"])
        self.assertIsNone(r_def["adhesion"]["T_coh_over_dt_eff"])

    def test_T_AD2_1dof_pulloff_nsub_and_counterexample(self) -> None:
        """T_AD2 + COAT3A1-R2-P2-01: symplectic Euler KE-work/trapezoidal <= 1% at dt_eff, > 1% at n_sub=1 worst cases."""
        cases_36 = [
            (1e-4, 0.5, 3, 26.0),
            (3e-4, 0.5, 2, 30.0),
            (1e-3, 1.0, 2, 27.0),
            (1e-4, 1.0, 5, 22.0),
        ]
        for w_star, sc_ratio, want_nsub, min_ratio in cases_36:
            w_ad = w_star * s3a.SIGMA_Y * s3a.D_SE
            sigma_c = sc_ratio * s3a.SIGMA_Y
            ts = s3a.compute_cohesive_timestep(36, w_ad=w_ad, sigma_c=sigma_c)
            self.assertEqual(ts["n_sub"], want_nsub)
            self.assertGreaterEqual(ts["T_coh_over_dt_eff"], min_ratio)
            self.assertGreaterEqual(ts["T_coh_over_dt_eff"], 20.0)

            res = s3a.run_1dof_cohesive_pulloff(
                cells=36, w_ad=w_ad, sigma_c=sigma_c, dt_step=ts["dt_eff"]
            )
            self.assertTrue(res["ruptured"])
            self.assertEqual(res["D_end"], 1.0)
            self.assertEqual(res["T_n_post_rupture"], 0.0)
            self.assertLessEqual(abs(res["rel_err_ke_work"]), 0.01)
            self.assertLessEqual(abs(res["rel_err_trap_quad"]), 0.01)
            self.assertAlmostEqual(res["D_coh_per_area"], w_ad, delta=1e-14 * w_ad)

        # Counterexample: unsubdivided n_sub = 1 at worst-case W*=1e-4 fails > 1%
        for sc_ratio in (0.5, 1.0):
            w_ad = 1e-4 * s3a.SIGMA_Y * s3a.D_SE
            sigma_c = sc_ratio * s3a.SIGMA_Y
            bad = s3a.run_1dof_cohesive_pulloff(
                cells=36, w_ad=w_ad, sigma_c=sigma_c, dt_step=s3a.dt_cfl(36)
            )
            self.assertGreater(abs(bad["rel_err_ke_work"]), 0.01)

    def test_T_AD3_partial_damage_unload_reload_monotonic(self) -> None:
        """T_AD3: partial-damage unload-reload cycle enforces Delta D_p >= 0, D_coh >= 0, no healing, zero energy creation."""
        w_ad = 1e-3 * s3a.SIGMA_Y * s3a.D_SE
        sigma_c = 0.5 * s3a.SIGMA_Y
        dc = 2.0 * w_ad / sigma_c
        d0 = s3a.ALPHA_B_COH * dc
        ap = np.array([1.0e-3], dtype=float)

        d_max = np.array([0.0], dtype=float)
        dmg = np.array([0.0], dtype=float)
        contacted = np.array([True], dtype=bool)

        # Load into softening -> unload to 0 -> reload to same -> push past rupture -> re-approach
        path = [0.5 * d0, 0.5 * (d0 + dc), 0.25 * d0, 0.0, 0.4 * (d0 + dc), 0.8 * dc, 1.2 * dc, 0.5 * d0]
        prev_d = 0.0
        cum_dcoh = 0.0
        e_prev = 0.0
        for step_idx, delta_val in enumerate(path):
            d_arr = np.array([delta_val], dtype=float)
            t_n, e_coh, d_coh_step, d_max, dmg = s3a.eval_bilinear_cohesive_step(
                d_arr, ap, contacted, d_max, dmg, w_ad=w_ad, sigma_c=sigma_c
            )
            self.assertGreaterEqual(float(dmg[0]), prev_d - 1e-15)
            self.assertGreaterEqual(d_coh_step, -1e-15)
            prev_d = float(dmg[0])
            cum_dcoh += d_coh_step
            if step_idx in (2, 3, 4):
                # During unload / reload below d_max, zero new dissipation
                self.assertAlmostEqual(d_coh_step, 0.0, places=15)
            if step_idx == 7:
                # Post-rupture re-approach: permanent D=1, zero healing, T_n == 0
                self.assertEqual(float(dmg[0]), 1.0)
                self.assertEqual(float(t_n[0]), 0.0)
                self.assertEqual(e_coh, 0.0)
            e_prev = e_coh
        self.assertAlmostEqual(cum_dcoh, float(ap[0]) * w_ad, delta=1e-14 * float(ap[0]) * w_ad)
        self.assertEqual(e_prev, 0.0)

    def test_T_AD4_active_contact_single_disk_extended_ledger(self) -> None:
        """T_AD4: active-contact W_ad > 0 run asserts active_coh_particles > 0, (E_coh or D_coh) > 0, id_res <= 1e-12, sum_pos == 0."""
        w_ad = 3e-3 * s3a.SIGMA_Y * s3a.D_SE
        sigma_c = 0.5 * s3a.SIGMA_Y
        # Run 12c Arm A through PINCH + part of DWELL + RELEASE? Use compact short bounce arm B1 (se_c near AM -> immediate contact + rebound!)
        # Actually use custom short pull-back or Arm B1 (which starts with gap 0.1h and rebounds? Let's test Arm A full PINCH+DWELL+RELEASE at 12c with reduced wait or direct 12c run!)
        res = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=w_ad,
            sigma_c=sigma_c,
            n_steps_override=900,
            contact_mode="legacy_node",
        )
        # Note: during 900 steps of 12c Arm A, disk is pressed into AM (contacted_p > 0) and rim particles experience opening during spreading/elastic wave
        # Verify active contact & cohesive activation occurred!
        self.assertGreater(res["adhesion"]["contacted_particles_max"], 0)
        self.assertGreater(res["adhesion"]["active_coh_particles_max"], 0)
        self.assertGreater(res["adhesion"]["max_E_coh"] + res["ledger_summary"]["cum_D_coh"], 0.0)
        self.assertLessEqual(res["ledger_summary"]["max_identity_rel_residual"], 1e-12)
        self.assertEqual(res["ledger_summary"]["sum_pos_st1"], 0.0)
        self.assertEqual(res["ledger_summary"]["sum_pos_blade"], 0.0)
        self.assertEqual(res["ledger_summary"]["sum_pos_st2"], 0.0)
        self.assertGreaterEqual(res["ledger_summary"]["cum_D_coh"], 0.0)
        self.assertTrue(res["ledger_summary"]["d_coh_sign_ok"])
        self.assertGreaterEqual(res["adhesion"]["T_coh_over_dt_eff"], 20.0)

    def test_T_AD5_boundary_set_4neighbor_and_area_conservation(self) -> None:
        """T_AD5: 4-neighbor integer boundary set yields N_dOmega0 = 100/132/200 and sum(A_p) == 2*pi*R_SE."""
        expected_counts = {18: 100, 24: 132, 36: 200}
        target_perim = 2.0 * math.pi * s3a.R_SE
        for c, want_n in expected_counts.items():
            bmask, ap = s3a.compute_boundary_set_and_area(c)
            pts, _ = s3a.seed_single_disk_r3(s3a.SE_CENTER, c)
            self.assertEqual(len(bmask), len(pts))
            self.assertEqual(int(np.sum(bmask)), want_n)
            self.assertAlmostEqual(float(np.sum(ap)), target_perim, delta=1e-14 * target_perim)
            self.assertTrue(np.all(ap[~bmask] == 0.0))
            self.assertTrue(np.allclose(ap[bmask], target_perim / float(want_n), rtol=0.0, atol=1e-15))

    def test_T_AD6_blade_se_adhesion_strictly_zero(self) -> None:
        """T_AD6: blade-SE contact remains strictly unilateral (j_bn >= 0 on every step, even with W_ad > 0)."""
        w_ad = 3e-3 * s3a.SIGMA_Y * s3a.D_SE
        res = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=w_ad,
            sigma_c=0.5 * s3a.SIGMA_Y,
            n_steps_override=600,
            contact_mode="legacy_node",
        )
        self.assertGreaterEqual(res["min_j_bn"], 0.0)

    def test_T_AD7_uncontacted_boundary_particles_zero_attraction(self) -> None:
        """T_AD7 + COAT3A1-R2-P3-01: uncontacted boundary particles with 0 < delta_p < delta_c receive strictly T_n == 0."""
        w_ad = 1e-2 * s3a.SIGMA_Y * s3a.D_SE
        sigma_c = 0.5 * s3a.SIGMA_Y
        dc = 2.0 * w_ad / sigma_c
        # Place delta_p squarely inside (0, delta_c) where traction would be nonzero if contacted
        d_arr = np.array([0.1 * dc, 0.2 * dc, 0.5 * dc], dtype=float)
        ap = np.array([1e-3, 1e-3, 1e-3], dtype=float)
        contacted = np.array([False, False, False], dtype=bool)
        d_max = np.zeros(3, dtype=float)
        dmg = np.zeros(3, dtype=float)
        t_n, e_coh, d_coh_step, d_max_out, dmg_out = s3a.eval_bilinear_cohesive_step(
            d_arr, ap, contacted, d_max, dmg, w_ad=w_ad, sigma_c=sigma_c
        )
        self.assertTrue(np.all(t_n == 0.0))
        self.assertEqual(e_coh, 0.0)
        self.assertEqual(d_coh_step, 0.0)
        self.assertTrue(np.all(d_max_out == 0.0))
        self.assertTrue(np.all(dmg_out == 0.0))

        # Also check on a full-disk non-contacting configuration: Arm A starts with initial gap 0.003 > 0;
        # use W*=2e-2 (delta_c = 0.0048 > 0.003) so lower boundary particles sit strictly inside (0, delta_c)
        # while blade has not pushed disk into AM yet (first 10 steps -> contacted_p == False -> zero attraction!).
        w_ad_wide = 2e-2 * s3a.SIGMA_Y * s3a.D_SE
        res = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=w_ad_wide,
            sigma_c=sigma_c,
            n_steps_override=10,
            contact_mode="legacy_node",
        )
        self.assertEqual(res["adhesion"]["contacted_particles_max"], 0)
        self.assertEqual(res["adhesion"]["active_coh_particles_max"], 0)
        self.assertEqual(res["adhesion"]["max_E_coh"], 0.0)

    def test_R2_P3_02_defensive_guards_and_stage3a1_specs(self) -> None:
        """COAT3A1-R2-P3-02: --check-contact-cal quarantine tag, missing-key HOLD, and 11-arm Stage 3A-1 specs."""
        env = dict(os.environ)
        for k in s3a.THREAD_ENV_KEYS:
            env[k] = "1"
        p = subprocess.run(
            [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--check-contact-cal", "--allow-no-git"],
            capture_output=True,
            text=True,
            env=env,
            timeout=60,
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        d = json.loads(p.stdout)
        self.assertEqual(d.get("particle_am_status"), "QUARANTINED_COAT3A1_P1_01")

        # Missing key in evaluate_contact_cal_6arms -> CONTACT_CAL_HOLD instead of KeyError
        ev_miss = s3a.evaluate_contact_cal_6arms({})
        self.assertEqual(ev_miss["verdict"], "CONTACT_CAL_HOLD")
        self.assertEqual(len(ev_miss["missing_arms"]), 6)

        # Stage 3A-1 11-arm specs (GS-1(1b) legacy_node, MU50 only, all T_coh/dt_eff >= 20)
        specs = s3a.build_stage3a1_specs()
        self.assertEqual(len(specs), 11)
        for sp in specs:
            self.assertEqual(sp["contact_mode"], "legacy_node")
            self.assertEqual(sp["mu"], 0.5)
            if sp["w_ad"] > 0.0:
                self.assertGreaterEqual(sp["T_coh_over_dt_eff"], 20.0)
        # CLI --check-stage3a1
        p2 = subprocess.run(
            [sys.executable, str(SCRIPTS / "coating_mpm_stage3a.py"), "--check-stage3a1", "--allow-no-git"],
            capture_output=True,
            text=True,
            env=env,
            timeout=60,
        )
        self.assertEqual(p2.returncode, 0, p2.stderr)
        d2 = json.loads(p2.stdout)
        self.assertEqual(d2["status"], "CHECK_STAGE3A1_OK")
        self.assertEqual(d2["n_arms"], 11)
        self.assertEqual(d2["contact_mode"], "legacy_node")

    def test_P1_01_and_P1_02_worker_wad0_json_and_sigma_c_forwarding(self) -> None:
        """COAT3A1-IMPL-P1-01 & P1-02: _run_one_worker writes valid JSON for w_ad=0 and forwards sigma_c accurately."""
        specs = s3a.build_stage3a1_specs()
        sp_by_id = {sp["arm_id"]: sp for sp in specs}
        self.assertEqual(sp_by_id["S3A1_C36_MU50_W1e3_SC10"]["sigma_c"], 1.0 * s3a.SIGMA_Y)
        self.assertEqual(sp_by_id["S3A1_C36_MU50_W1e3_SC10"]["n_sub"], 2)
        self.assertEqual(sp_by_id["S3A1_C36_MU50_W0_SC05"].get("registration"), s3a.STAGE3A1_REGISTRATION)
        self.assertEqual(sp_by_id["S3A1_C36_MU50_W0_SC05"].get("study_scope"), s3a.STAGE3A1_STUDY_SCOPE)

        with tempfile.TemporaryDirectory() as td:
            # P1-01: w_ad=0.0 through _run_one_worker must not crash allow_nan=False
            sp_w0 = dict(sp_by_id["S3A1_C36_MU50_W0_SC05"])
            sp_w0.update({
                "arm_id": "TEST_W0_12C",
                "cells": 12,
                "dt_nominal": s3a.dt_cfl(12),
                "dt_eff": s3a.dt_cfl(12),
                "n_sub": 1,
                "n_steps_override": 20,
            })
            aid0, res0 = s3a._run_one_worker((sp_w0, td))
            self.assertEqual(aid0, "TEST_W0_12C")
            rec0 = json.loads((Path(td) / "TEST_W0_12C" / "arm_receipt.json").read_text(encoding="utf-8"))
            self.assertIsNone(rec0["adhesion"]["T_coh"])
            self.assertIsNone(rec0["adhesion"]["T_coh_over_dt_eff"])
            self.assertEqual(rec0["registration"], s3a.STAGE3A1_REGISTRATION)
            self.assertEqual(rec0["study_scope"], s3a.STAGE3A1_STUDY_SCOPE)

            # P1-02: SC10 spec through _run_one_worker must forward sigma_c=1.0*SIGMA_Y and compute 12c n_sub=3
            w_ad_1e3 = 1e-3 * s3a.SIGMA_Y * s3a.D_SE
            ts_12_sc10 = s3a.compute_cohesive_timestep(12, w_ad=w_ad_1e3, sigma_c=1.0 * s3a.SIGMA_Y)
            self.assertEqual(ts_12_sc10["n_sub"], 3)
            sp_sc10 = dict(sp_by_id["S3A1_C36_MU50_W1e3_SC10"])
            sp_sc10.update({
                "arm_id": "TEST_SC10_12C",
                "cells": 12,
                "dt_nominal": s3a.dt_cfl(12),
                "dt_eff": ts_12_sc10["dt_eff"],
                "n_sub": ts_12_sc10["n_sub"],
                "n_steps_override": 20,
            })
            aid1, res1 = s3a._run_one_worker((sp_sc10, td))
            self.assertEqual(aid1, "TEST_SC10_12C")
            rec1 = json.loads((Path(td) / "TEST_SC10_12C" / "arm_receipt.json").read_text(encoding="utf-8"))
            self.assertAlmostEqual(rec1["sigma_c"], 1.0 * s3a.SIGMA_Y, places=15)
            self.assertAlmostEqual(rec1["adhesion"]["sigma_c_over_sigma_y"], 1.0, places=15)
            self.assertEqual(rec1["adhesion"]["n_sub"], 3)
            self.assertAlmostEqual(rec1["dt_eff"], ts_12_sc10["dt_eff"], places=15)
            self.assertEqual(rec1["registration"], s3a.STAGE3A1_REGISTRATION)
            self.assertEqual(rec1["study_scope"], s3a.STAGE3A1_STUDY_SCOPE)

    def test_P1_03_and_P2_03_full_cycle_12c_hold_free_theta_react_and_release_blade(self) -> None:
        """COAT3A1-IMPL-P1-03 & P2-03: full-cycle 12c (PINCH->DWELL->RELEASE->HOLD_FREE) records HOLD_FREE theta_react and min_j_bn>=0."""
        w_ad = 3e-3 * s3a.SIGMA_Y * s3a.D_SE
        res_att = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=w_ad,
            sigma_c=0.5 * s3a.SIGMA_Y,
            contact_mode="legacy_node",
        )
        self.assertEqual(res_att["status"], "COMPLETE")
        self.assertGreaterEqual(res_att["min_j_bn"], 0.0)
        self.assertEqual(res_att["separation"]["outcome_category"], "ATTACHED")
        self.assertLessEqual(res_att["ledger_summary"]["max_identity_rel_residual"], 1e-12)
        self.assertTrue(res_att["ledger_summary"]["d_coh_sign_ok"])
        self.assertTrue(res_att["gate_GL"]["pass"])
        self.assertEqual(res_att["registration"], s3a.STAGE3A1_REGISTRATION)
        self.assertEqual(res_att["study_scope"], s3a.STAGE3A1_STUDY_SCOPE)
        self.assertEqual(
            res_att["theta_react_hold_free_definition"],
            "compressive_am_nodes_union_active_cohesive_particles",
        )
        for key in (
            "theta_react_hold_free_end_deg",
            "theta_gap_hold_free_end_deg",
            "theta_react_hold_free_end_comp_only_deg",
            "theta_react_hold_free_tail_median_deg",
            "theta_gap_hold_free_tail_median_deg",
        ):
            self.assertIn(key, res_att)
            self.assertEqual(set(res_att[key].keys()), {"eps_half", "eps", "eps_double"})
        self.assertGreater(res_att["theta_react_hold_free_end_deg"]["eps"], 0.0)
        self.assertGreater(res_att["theta_react_hold_free_tail_median_deg"]["eps"], 0.0)
        self.assertGreaterEqual(
            res_att["theta_gap_hold_free_end_deg"]["eps"],
            res_att["theta_react_hold_free_end_deg"]["eps"] - 1e-12,
        )
        self.assertGreater(res_att["L_c_theta_hold_free_end"], 0.0)
        self.assertGreater(res_att["L_c_theta_hold_free_tail_median"], 0.0)
        self.assertGreaterEqual(res_att["L_c_jn_hold_free_end"], 0.0)
        self.assertGreaterEqual(res_att["L_c_jn_hold_free_tail_median"], 0.0)

        # Negative control full-cycle 12c W_ad = 0.0 -> SEPARATED with 0 HOLD_FREE theta_react
        res_w0 = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="A",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.5,
            w_ad=0.0,
            contact_mode="legacy_node",
        )
        self.assertEqual(res_w0["status"], "COMPLETE")
        self.assertEqual(res_w0["separation"]["outcome_category"], "SEPARATED")
        self.assertTrue(res_w0["gate_Gtheta"]["pass"])
        for wkey in ("eps_half", "eps", "eps_double"):
            self.assertEqual(res_w0["theta_react_hold_free_end_deg"][wkey], 0.0)
            self.assertEqual(res_w0["theta_react_hold_free_tail_median_deg"][wkey], 0.0)
        self.assertIsNone(res_w0["adhesion"]["T_coh_over_dt_eff"])
        self.assertEqual(res_w0["registration"], s3a.REGISTRATION)
        self.assertEqual(res_w0["study_scope"], s3a.STUDY_SCOPE)

    def test_P2_01_pure_tension_attached_not_separated(self) -> None:
        """COAT3A1-IMPL-P2-01: pure-tension cohesive attachment (am_jn_sum==0, active_coh_particles>0) must stay ATTACHED."""
        hist_tens = [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 4, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 3, "e_coh": 1e-9, "intact_bonded_particles": 4, "com_v": [0.0, 1e-4], "ke": 1e-8},
        ]
        s1 = s3a.classify_separation_from_history(hist_tens, status="COMPLETE", domain_exit_info=None)
        self.assertEqual(s1["outcome_category"], "ATTACHED")
        self.assertIsNone(s1["separation_step"])

        # Zero-crossing single step with intact unruptured cohesive bonds still ATTACHED
        hist_cross = [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 2, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 2, "com_v": [0.0, 1e-4], "ke": 1e-8},
        ]
        s2 = s3a.classify_separation_from_history(hist_cross, status="COMPLETE", domain_exit_info=None)
        self.assertEqual(s2["outcome_category"], "ATTACHED")
        self.assertIsNone(s2["separation_step"])

        # All bonds ruptured & zero compressive impulse -> SEPARATED
        hist_sep = [
            {"step": 1, "phase": "RELEASE", "time": 1.0, "am_jn_sum": 1e-4, "active_coh_particles": 2, "e_coh": 1e-9, "intact_bonded_particles": 2, "com_v": [0.0, 0.0], "ke": 1e-8},
            {"step": 2, "phase": "HOLD_FREE", "time": 1.1, "am_jn_sum": 0.0, "active_coh_particles": 0, "e_coh": 0.0, "intact_bonded_particles": 0, "com_v": [0.0, 1e-3], "ke": 1e-8},
        ]
        s3 = s3a.classify_separation_from_history(hist_sep, status="COMPLETE", domain_exit_info=None)
        self.assertEqual(s3["outcome_category"], "SEPARATED")
        self.assertEqual(s3["separation_step"], 2)

    def test_P2_02_gate_gl_adhesion_and_stage3a1_suite_evaluator(self) -> None:
        """COAT3A1-IMPL-P2-02: evaluate_gate_gl enforces d_coh_sign_ok/id_res; evaluate_stage3a1_suite evaluates all 5 gates."""
        base_ledger = {
            "max_w_b": 1e-5,
            "max_Pi": 0.0,
            "sum_pos_subproj": 0.0,
            "d_xfer_sign_ok": True,
            "d_pl_sign_ok": True,
            "d_coh_sign_ok": True,
            "cum_D_coh": 1e-8,
            "max_identity_rel_residual": 1e-15,
        }
        self.assertTrue(s3a.evaluate_gate_gl(base_ledger, is_arm_b=False)["pass"])
        self.assertFalse(s3a.evaluate_gate_gl(dict(base_ledger, d_coh_sign_ok=False), is_arm_b=False)["pass"])
        self.assertFalse(s3a.evaluate_gate_gl(dict(base_ledger, cum_D_coh=-1.0), is_arm_b=False)["pass"])
        self.assertFalse(s3a.evaluate_gate_gl(dict(base_ledger, max_identity_rel_residual=1e-9), is_arm_b=False)["pass"])

        # Missing arms -> fail-closed 3A1_HOLD without KeyError
        ev_empty = s3a.evaluate_stage3a1_suite({})
        self.assertEqual(ev_empty["verdict"], "3A1_HOLD")
        self.assertEqual(len(ev_empty["missing_arms"]), 11)

        # Synthetic 11-arm passing suite
        specs = s3a.build_stage3a1_specs()
        fake: dict[str, dict] = {}
        theta_by_w = {0.0: 0.0, 1e-4: 0.0, 3e-4: 6.0, 1e-3: 10.0, 3e-3: 14.0, 1e-2: 18.0}
        for sp in specs:
            w_s = sp["w_star"]
            th = theta_by_w[w_s]
            cat = "SEPARATED" if w_s <= 1e-4 else "ATTACHED"
            fake[sp["arm_id"]] = {
                "arm_id": sp["arm_id"],
                "status": "COMPLETE",
                "cells": sp["cells"],
                "mu": sp["mu"],
                "dt_eff": sp["dt_eff"],
                "w_ad": sp["w_ad"],
                "sigma_c": sp["sigma_c"],
                "contact_mode": sp["contact_mode"],
                "min_j_bn": 0.0,
                "e_tot_release_start": 2.5e-6,
                "L_c_jn": 0.05,
                "L_c_theta": 0.055,
                "adhesion": {"n_sub": sp["n_sub"], "sigma_c_over_sigma_y": sp["sigma_c_over_sigma_y"]},
                "separation": {"outcome_category": cat},
                "gate_Gtheta": {"pass": (w_s == 0.0)},
                "ledger_summary": dict(base_ledger),
                "theta_react_hold_free_end_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
                "theta_react_hold_free_tail_median_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
            }
        ev_ok = s3a.evaluate_stage3a1_suite(fake)
        self.assertEqual(ev_ok["verdict"], "3A1_PASS")
        self.assertTrue(all(ev_ok["gates"].values()))

        # Anti-forgery guard: if SC10 receipt actually recorded sigma_c = 0.5*SIGMA_Y (P1-02 bug), G1-SIGMA must FAIL!
        fake_bad = {k: dict(v) for k, v in fake.items()}
        fake_bad["S3A1_C36_MU50_W1e3_SC10"] = dict(fake["S3A1_C36_MU50_W1e3_SC10"], sigma_c=0.5 * s3a.SIGMA_Y)
        ev_bad = s3a.evaluate_stage3a1_suite(fake_bad)
        self.assertEqual(ev_bad["verdict"], "3A1_HOLD")
        self.assertFalse(ev_bad["gates"]["G1-SIGMA"])

    def test_P3_01_and_P3_02_input_guards_and_provenance_hashes(self) -> None:
        """COAT3A1-IMPL-P3-01 & P3-02: explicit ValueError on invalid sigma_c/w_ad and updated CODE_FILES_TO_HASH/prereg."""
        arr = np.array([1e-4], dtype=float)
        ap = np.array([1e-3], dtype=float)
        c = np.array([True], dtype=bool)
        z = np.array([0.0], dtype=float)
        with self.assertRaises(ValueError):
            s3a.eval_bilinear_cohesive_step(arr, ap, c, z, z, w_ad=1e-4, sigma_c=0.0)
        with self.assertRaises(ValueError):
            s3a.eval_bilinear_cohesive_step(arr, ap, c, z, z, w_ad=-1e-4, sigma_c=0.02)
        with self.assertRaises(ValueError):
            s3a._bilinear_traction_only(arr, c, z, w_ad=1e-4, sigma_c=0.0)

        for rel in (
            "scripts/test_coating_stage3a0_amendment_and_contact.py",
            "scripts/test_coating_stage3a1_adhesion.py",
            "docs/reviews/coating_stage3a1_prereg_draft_20261209.md",
        ):
            self.assertIn(rel, s3a.CODE_FILES_TO_HASH)

        prereg_txt = (REPO / "docs/reviews/coating_stage3a1_prereg_draft_20261209.md").read_text(encoding="utf-8")
        self.assertNotIn("미구현 (`COAT3A1-R2-1209`", prereg_txt)
        self.assertNotIn("22f63743cb78ed93f8ca25635385f3a78b1cab02f64610dafc5294bd1316eb88", prereg_txt)

    def test_IMPL2_hardening_P2_01_P2_02_P3_01_P3_02(self) -> None:
        """COAT3A1-IMPL2 P2-01..02 & P3-01..02: W0 missing/None JSON safety, 11-arm spec & cache checks, cat mono, NaN guards."""
        base_ledger = {
            "max_w_b": 1e-5,
            "max_Pi": 0.0,
            "sum_pos_subproj": 0.0,
            "d_xfer_sign_ok": True,
            "d_pl_sign_ok": True,
            "d_coh_sign_ok": True,
            "cum_D_coh": 1e-8,
            "max_identity_rel_residual": 1e-15,
        }
        specs = s3a.build_stage3a1_specs()
        theta_by_w = {0.0: 0.0, 1e-4: 0.0, 3e-4: 6.0, 1e-3: 10.0, 3e-3: 14.0, 1e-2: 18.0}

        def make_valid_fake() -> dict[str, dict]:
            out: dict[str, dict] = {}
            for sp in specs:
                w_s = sp["w_star"]
                th = theta_by_w[w_s]
                cat = "SEPARATED" if w_s <= 1e-4 else "ATTACHED"
                out[sp["arm_id"]] = {
                    "arm_id": sp["arm_id"],
                    "status": "COMPLETE",
                    "cells": sp["cells"],
                    "mu": sp["mu"],
                    "dt_eff": sp["dt_eff"],
                    "w_ad": sp["w_ad"],
                    "sigma_c": sp["sigma_c"],
                    "contact_mode": sp["contact_mode"],
                    "min_j_bn": 0.0,
                    "e_tot_release_start": 2.5e-6,
                    "L_c_jn": 0.05,
                    "L_c_theta": 0.055,
                    "adhesion": {"n_sub": sp["n_sub"], "sigma_c_over_sigma_y": sp["sigma_c_over_sigma_y"]},
                    "separation": {"outcome_category": cat},
                    "gate_Gtheta": {"pass": (w_s == 0.0)},
                    "ledger_summary": dict(base_ledger),
                    "theta_react_hold_free_end_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
                    "theta_react_hold_free_tail_median_deg": {"eps_half": th * 0.9, "eps": th, "eps_double": th * 1.1},
                }
            return out

        # P2-01 (a): missing theta_react_hold_free_end_deg on W0 -> 3A1_HOLD + valid allow_nan=False JSON
        f_miss = make_valid_fake()
        f_miss["S3A1_C36_MU50_W0_SC05"].pop("theta_react_hold_free_end_deg")
        ev_miss = s3a.evaluate_stage3a1_suite(f_miss)
        self.assertEqual(ev_miss["verdict"], "3A1_HOLD")
        self.assertFalse(ev_miss["gates"]["G1-NEG"])
        self.assertIsNone(ev_miss["details"]["G1-NEG"]["theta_react_eps_deg"])
        json.dumps(ev_miss, allow_nan=False)

        # P2-01 (b): explicit None on W0 theta_react_hold_free_end_deg["eps"] -> no TypeError, valid JSON
        f_none = make_valid_fake()
        f_none["S3A1_C36_MU50_W0_SC05"]["theta_react_hold_free_end_deg"] = {"eps_half": None, "eps": None, "eps_double": None}
        ev_none = s3a.evaluate_stage3a1_suite(f_none)
        self.assertEqual(ev_none["verdict"], "3A1_HOLD")
        self.assertFalse(ev_none["gates"]["G1-NEG"])
        self.assertIsNone(ev_none["details"]["G1-NEG"]["theta_react_eps_deg"])
        json.dumps(ev_none, allow_nan=False)

        # P2-02 (a): forged receipts across all 11 arms (cells, contact_mode, w_ad, mu, n_sub, dt_eff) -> 3A1_HOLD
        f_forge = make_valid_fake()
        f_forge["S3A1_C24_MU50_W3e3_SC05"]["cells"] = 36
        f_forge["S3A1_C24_MU50_W3e3_SC05"]["contact_mode"] = "particle_am"
        f_forge["S3A1_C36_MU50_W1e2_SC05"]["w_ad"] = 0.0
        f_forge["S3A1_C36_MU50_W1e2_SC05"]["mu"] = 0.0
        f_forge["S3A1_C36_MU50_W1e4_SC05"]["adhesion"]["n_sub"] = 1
        ev_forge = s3a.evaluate_stage3a1_suite(f_forge)
        self.assertEqual(ev_forge["verdict"], "3A1_HOLD")
        self.assertFalse(all(ev_forge["gates"].values()))
        self.assertIn("S3A1_C24_MU50_W3e3_SC05", ev_forge.get("bad_spec_arms", {}))
        self.assertIn("S3A1_C36_MU50_W1e2_SC05", ev_forge.get("bad_spec_arms", {}))
        self.assertIn("S3A1_C36_MU50_W1e4_SC05", ev_forge.get("bad_spec_arms", {}))

        # P2-02 (b): _run_one_worker cache skip must reject changed cells / mu / dt_eff
        with tempfile.TemporaryDirectory() as td:
            arm_dir = Path(td) / "CACHE_GUARD_TEST"
            arm_dir.mkdir(parents=True, exist_ok=True)
            cached = {
                "arm_id": "CACHE_GUARD_TEST",
                "status": "COMPLETE",
                "cells": 12,
                "mu": 0.5,
                "dt_eff": s3a.dt_cfl(12),
                "w_ad": 0.0,
                "sigma_c": 0.5 * s3a.SIGMA_Y,
                "contact_mode": "legacy_node",
                "adhesion": {"n_sub": 1},
            }
            (arm_dir / "arm_receipt.json").write_text(json.dumps(cached), encoding="utf-8")
            base_sp = {
                "arm_id": "CACHE_GUARD_TEST",
                "arm_kind": "A",
                "group": "TEST",
                "cells": 12,
                "mu": 0.5,
                "dt_nominal": s3a.dt_cfl(12),
                "dt_eff": s3a.dt_cfl(12),
                "w_ad": 0.0,
                "sigma_c": 0.5 * s3a.SIGMA_Y,
                "contact_mode": "legacy_node",
                "n_sub": 1,
                "limit_s": 0.001,
            }
            # Exact match skips immediately without hitting limit_s=0.001
            _, r_hit = s3a._run_one_worker((dict(base_sp), td))
            self.assertEqual(r_hit["status"], "COMPLETE")
            # Changing mu must NOT skip (re-executes and hits limit_s=0.001 -> TIMEOUT)
            sp_mu = dict(base_sp, mu=0.0)
            _, r_mu = s3a._run_one_worker((sp_mu, td))
            self.assertNotEqual(r_mu["status"], "COMPLETE")
            # Restore cached receipt and test cells mismatch
            (arm_dir / "arm_receipt.json").write_text(json.dumps(cached), encoding="utf-8")
            sp_c = dict(base_sp, cells=18, dt_nominal=s3a.dt_cfl(18), dt_eff=s3a.dt_cfl(18))
            _, r_c = s3a._run_one_worker((sp_c, td))
            self.assertNotEqual(r_c["status"], "COMPLETE")

        # P3-01: category flip ATTACHED -> SEPARATED -> ATTACHED fails G1-MONO
        f_flip = make_valid_fake()
        f_flip["S3A1_C36_MU50_W1e4_SC05"]["separation"]["outcome_category"] = "ATTACHED"
        f_flip["S3A1_C36_MU50_W1e4_SC05"]["theta_react_hold_free_end_deg"] = {"eps_half": 0.5, "eps": 0.5, "eps_double": 0.5}
        f_flip["S3A1_C36_MU50_W3e4_SC05"]["separation"]["outcome_category"] = "SEPARATED"
        f_flip["S3A1_C36_MU50_W3e4_SC05"]["theta_react_hold_free_end_deg"] = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
        ev_flip = s3a.evaluate_stage3a1_suite(f_flip)
        self.assertEqual(ev_flip["verdict"], "3A1_HOLD")
        self.assertFalse(ev_flip["gates"]["G1-MONO"])
        self.assertFalse(ev_flip["details"]["G1-MONO"]["category_monotonic"])

        # P3-02: NaN / inf w_ad or sigma_c raises explicit ValueErro
        arr = np.array([1e-4], dtype=float)
        ap = np.array([1e-3], dtype=float)
        c = np.array([True], dtype=bool)
        z = np.array([0.0], dtype=float)
        for bad_w, bad_sc in [
            (float("nan"), 0.02),
            (float("inf"), 0.02),
            (1e-4, float("nan")),
            (1e-4, float("inf")),
        ]:
            with self.assertRaises(ValueError):
                s3a.eval_bilinear_cohesive_step(arr, ap, c, z, z, w_ad=bad_w, sigma_c=bad_sc)
            with self.assertRaises(ValueError):
                s3a._bilinear_traction_only(arr, c, z, w_ad=bad_w, sigma_c=bad_sc)


if __name__ == "__main__":
    unittest.main()
