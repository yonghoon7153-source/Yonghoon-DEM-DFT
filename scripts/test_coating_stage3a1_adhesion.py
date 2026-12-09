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
        self.assertEqual(r_def["final_state_sha256"], r_exp["final_state_sha256"])
        self.assertEqual(r_def["I_pinch"], r_exp["I_pinch"])
        self.assertEqual(r_exp["ledger_summary"]["cum_D_coh"], 0.0)
        self.assertEqual(r_exp["ledger_summary"]["e_coh_end"], 0.0)
        self.assertEqual(r_exp["adhesion"]["active_coh_particles_max"], 0)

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


if __name__ == "__main__":
    unittest.main()
