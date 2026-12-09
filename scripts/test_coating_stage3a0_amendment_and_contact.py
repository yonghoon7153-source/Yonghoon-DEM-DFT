#!/usr/bin/env python3
"""Tests-first suite for Coating Stage 3A-0 post-hoc amendment (E0-1, GS-1, GC-1)
and Stage 3A-1 pre-check particle-AM contact calibration (GS-1(1a)).

Basis:
  - Disposition: docs/reviews/coating_stage3a0_disposition_20261209.md (1st-author 12-09 "권고대로":
    Q1=E0-1, Q2=GS-1(1a), Q3=GC-1(2a), Q4=(가))
  - Preserves original r3 official verdict 3A0_HOLD (G-E0, G-C, G-S) as NOT_MET permanently.
  - Preserves C3-13 Stage 2C counterexample rejection under GC-1 (s_X=2.0%, R upper cap removed).
  - Verifies particle-level unilateral AM contact (contact_mode="particle_am"):
    zero penetration (delta_p >= 0), strict energy non-increase (G-L), zero overlap injection (G-B),
    exact particle-impulse L_c^jn, bit-exact legacy_node default invariance, and 6-arm check specs.
"""
from __future__ import annotations

import json
import math
import os
import sys
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_impact_pilot as pilot  # noqa: E402
import coating_mpm_stage3a as s3a  # noqa: E402

STAGE3A0_DATA = REPO / "docs" / "data" / "coating_stage3a0_20261207"


def _load_stage3a0_receipts() -> dict[str, dict]:
    out = {}
    for p in sorted(STAGE3A0_DATA.glob("*/arm_receipt.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out[d["arm_id"]] = d
    return out


class TestStage3A0PostHocAmendment(unittest.TestCase):
    def test_A01_gc1_preserves_c3_13_counterexamples_and_passes_superconvergent_grid(self):
        # C3-13 Stage 2C counterexamples MUST STILL FAIL under GC-1 (sat=2.0%, no R upper cap)
        for seq in ((0.175815, 0.237056, 0.232132), (0.356499, 0.395057, 0.379437)):
            r = s3a.evaluate_gc_ladder_posthoc(*seq, sat=0.020, ladder="grid")
            self.assertFalse(r["pass"], f"C3-13 counterexample {seq} must FAIL under GC-1: {r}")
            self.assertTrue(r["posthoc_amendment"])
        # Super-convergent grid monotone (MU50 I_pinch: d2=0.26%, R=9.652) -> PASS under GC-1
        r_mu50_ip = s3a.evaluate_gc_ladder_posthoc(0.7761431665, 0.7574063808, 0.7554651649, sat=0.020, ladder="grid")
        self.assertTrue(r_mu50_ip["pass"], f"MU50 I_pinch should pass GC-1: {r_mu50_ip}")
        # Fixed-h dt transfer accumulation (|d1|, |d2| <= 2.0%) -> PASS via sat_ok
        r_dt = s3a.evaluate_gc_ladder_posthoc(0.725032, 0.736032, 0.749363, sat=0.020, ladder="dt")
        self.assertTrue(r_dt["pass"], f"MU00 dt I_pinch within 2% should pass GC-1: {r_dt}")
        # Divergent / large (>2% non-monotone or >5% final step) MUST FAIL
        self.assertFalse(s3a.evaluate_gc_ladder_posthoc(1.00, 1.03, 1.00, sat=0.020, ladder="grid")["pass"])
        # Real Stage 3A-0 L_c^jn grid shrinkage (-9.12%, -12.10%) MUST STILL FAIL
        self.assertFalse(s3a.evaluate_gc_ladder_posthoc(0.057906, 0.056546, 0.051818, sat=0.020, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder_posthoc(0.057944, 0.055148, 0.049197, sat=0.020, ladder="grid")["pass"])

    def test_A02_gs1_oh_convergent_branch_and_mu00_stays_offset(self):
        hs = (1.0 / 300.0, 1.0 / 400.0, 1.0 / 600.0)
        def mk_arm(deq_over_h, h, th_diff=0.0):
            return {
                "delta_eq": deq_over_h * h,
                "theta_react_dwell_end_deg": {"eps_half": 18.0, "eps": 18.0 + th_diff, "eps_double": 18.0 + th_diff},
            }
        # MU50 actual (-0.2146, -0.1470, -0.0521): r3 FAIL -> posthoc PASS_OH_CONVERGENT
        r_mu50 = s3a.evaluate_gate_gs_posthoc(
            mk_arm(-0.214623, hs[0], 0.915),
            mk_arm(-0.147046, hs[1], 0.0),
            mk_arm(-0.052121, hs[2], 0.0),
        )
        self.assertEqual(r_mu50["r3_status"], "FAIL")
        self.assertEqual(r_mu50["status"], "PASS_OH_CONVERGENT")
        self.assertTrue(r_mu50["posthoc_amendment"])
        # MU00 actual (-0.3632, -0.4316, -0.3128): MUST remain O(h)_OFFSET (NOT passed!)
        r_mu00 = s3a.evaluate_gate_gs_posthoc(
            mk_arm(-0.363215, hs[0], 0.847),
            mk_arm(-0.431598, hs[1], 0.277),
            mk_arm(-0.312760, hs[2], 0.339),
        )
        self.assertEqual(r_mu00["r3_status"], "O(h)_OFFSET")
        self.assertEqual(r_mu00["status"], "O(h)_OFFSET")
        # Non-monotone or 36c > 0.1h MUST FAIL
        r_bad = s3a.evaluate_gate_gs_posthoc(
            mk_arm(-0.20, hs[0]), mk_arm(-0.25, hs[1]), mk_arm(-0.05, hs[2])
        )
        self.assertEqual(r_bad["status"], "FAIL")
        r_big36 = s3a.evaluate_gate_gs_posthoc(
            mk_arm(-0.30, hs[0]), mk_arm(-0.20, hs[1]), mk_arm(-0.12, hs[2])
        )
        self.assertEqual(r_big36["status"], "FAIL")

    def test_A03_ge0_e01_posthoc_rules_and_rejections(self):
        receipts = _load_stage3a0_receipts()
        r = s3a.evaluate_ge0_posthoc_e01(receipts)
        self.assertTrue(r["posthoc_amendment"])
        self.assertEqual(r["amendment_id"], "E0-1")
        self.assertFalse(r["r3_pass"])
        self.assertTrue(r["pass"], f"Real Stage 3A-0 E0/E0t should pass E0-1: {r}")
        self.assertTrue(r["dt_monotone_max_pi"])
        self.assertTrue(r["dt_monotone_da_win"])
        self.assertLessEqual(r["dt025_max_pi_over_e0"], 0.010)
        # Negative test: inject growing max_Pi at DT025 -> MUST FAIL
        bad = json.loads(json.dumps(receipts))
        bad["E0t_C24_DT025"]["ledger_summary"]["max_Pi"] = 0.025 * bad["E0t_C24_DT025"]["ledger_summary"]["e0_init"]
        r_bad = s3a.evaluate_ge0_posthoc_e01(bad)
        self.assertFalse(r_bad["pass"])
        self.assertFalse(r_bad["dt_monotone_max_pi"])
        # Negative test: da_windows > 3.0% -> MUST FAIL
        bad2 = json.loads(json.dumps(receipts))
        bad2["E0_C24_DT36"]["gate_GE0"]["da_windows"]["max_rel_err"] = 0.035
        self.assertFalse(s3a.evaluate_ge0_posthoc_e01(bad2)["pass"])

    def test_A04_full_40run_posthoc_preserves_r3_hold_and_flags_contact_cal(self):
        receipts = _load_stage3a0_receipts()
        self.assertEqual(len(receipts), 40)
        ev = s3a.evaluate_stage3a0_posthoc_amendment(receipts, STAGE3A0_DATA)
        self.assertTrue(ev["posthoc_amendment"])
        # Original r3 HOLD verdict MUST be preserved verbatim (no retroactive rewrite)
        self.assertEqual(ev["r3_official_verdict"], "3A0_HOLD (G-E0, G-C, G-S)")
        self.assertEqual(ev["posthoc_gates"]["G-E0"], "PASS_POSTHOC")
        self.assertEqual(ev["posthoc_gates"]["G-S"]["MU50"], "PASS_OH_CONVERGENT")
        self.assertEqual(ev["posthoc_gates"]["G-S"]["MU00"], "O(h)_OFFSET")
        self.assertTrue(ev["posthoc_gates"]["G-C"]["integral_loads_all_pass"])
        self.assertFalse(ev["posthoc_gates"]["G-C"]["lc_jn_grid_all_pass"])
        self.assertEqual(ev["overall_posthoc_status"], "REQUIRES_CONTACT_CALIBRATION_CHECK")


class TestParticleAMContactCalibration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for k in s3a.THREAD_ENV_KEYS:
            os.environ.setdefault(k, "1")
        cls.engine = s3a.load_engine(REPO)

    def test_A05_particle_am_zero_penetration_and_energy_non_increase(self):
        am = pilot.RigidDisk(
            x=np.array(s3a.AM_CENTER, dtype=float),
            v=np.zeros(2, dtype=float),
            theta=0.0,
            omega=0.0,
            radius=s3a.R_AM,
            mass=math.inf,
            inertia=math.inf,
        )
        g = s3a.grid_of(18)
        h = 1.0 / g
        dt = s3a.dt_cfl(36)
        # Place particles radially just outside analytic surface r_surf = R_AM + 0.25*h + 1e-6
        r_surf = s3a.R_AM + 0.25 * h + 1e-6
        x = np.array([
            [0.50, s3a.AM_CENTER[1] + r_surf],
            [0.51, s3a.AM_CENTER[1] + math.sqrt(r_surf ** 2 - 0.01 ** 2)],
            [0.50, s3a.AM_CENTER[1] + r_surf + 0.01],  # far -> untouched
        ], dtype=float)
        vol = np.full(len(x), 1e-6, dtype=float)
        for mu in (0.0, 0.5):
            v = np.array([[0.01, -0.05], [0.02, -0.05], [0.01, -0.05]], dtype=float)
            ke_before = 0.5 * float(vol @ np.einsum("pi,pi->p", v, v))
            st, jn = s3a.project_am_particle_unilateral(x, vol, v, am, dt, h, mu=mu)
            ke_after = 0.5 * float(vol @ np.einsum("pi,pi->p", v, v))
            self.assertLessEqual(ke_after, ke_before + 1e-18)
            self.assertEqual(st["active_particles"], 2)
            self.assertGreater(jn[0], 0.0)
            self.assertGreater(jn[1], 0.0)
            self.assertEqual(jn[2], 0.0)
            # After x_next = x + dt * v, delta_p >= 0 strictly (convex AM circle!)
            x_next = x + dt * v
            dp_next = np.hypot(x_next[:, 0] - am.x[0], x_next[:, 1] - am.x[1]) - s3a.R_AM - 0.25 * h
            self.assertGreaterEqual(float(np.min(dp_next)), -1e-15)

    def test_A06_default_legacy_node_bit_exact_and_particle_am_ledger_and_gb(self):
        # Default contact_mode="legacy_node" must remain bit-exact to explicit call
        r_def = s3a.run_single_disk_steps(
            self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=30, enable_ledger=True
        )
        r_leg = s3a.run_single_disk_steps(
            self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=30,
            enable_ledger=True, contact_mode="legacy_node"
        )
        self.assertEqual(r_def["final_state_sha256"], r_leg["final_state_sha256"])

        # Invalid contact_mode rejected
        with self.assertRaises(ValueError):
            s3a.run_single_disk_steps(
                self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=5,
                contact_mode="invalid_mode"
            )

        # particle_am passes G-L identity and zero positive subprojection work on both MU00 & MU50
        for mu in (0.0, 0.5):
            r_p = s3a.run_single_disk_steps(
                self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=mu, n_steps_override=60,
                enable_ledger=True, contact_mode="particle_am"
            )
            self.assertEqual(r_p["contact_mode"], "particle_am")
            ls = r_p["ledger_summary"]
            self.assertLessEqual(ls["max_identity_rel_residual"], 1e-12)
            self.assertEqual(ls["sum_pos_subproj"], 0.0)
            self.assertTrue(ls["d_xfer_sign_ok"])
            self.assertTrue(r_p["gate_GL"]["pass"], f"particle_am G-L failed mu={mu}: {r_p['gate_GL']}")

        # particle_am passes G-B (overlapping static B1 max_ke==0, upward B2 constant KE)
        b1 = s3a.run_single_disk_steps(
            self.engine, arm_kind="B1", cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.0, n_steps_override=40,
            enable_ledger=True, contact_mode="particle_am"
        )
        b2 = s3a.run_single_disk_steps(
            self.engine, arm_kind="B2", cells=12, dt_nominal=s3a.dt_cfl(12), mu=0.0, n_steps_override=40,
            enable_ledger=True, contact_mode="particle_am"
        )
        self.assertLessEqual(b1["max_ke"], 1e-12 * s3a.U_REF)
        self.assertTrue(s3a.evaluate_gate_gb(b1, b2)["pass"])

    def test_A07_contact_cal_6arm_specs(self):
        specs = s3a.build_contact_cal_6arm_specs()
        self.assertEqual(len(specs), 6)
        self.assertEqual({s["cells"] for s in specs}, {18, 24, 36})
        self.assertEqual({s["mu"] for s in specs}, {0.0, 0.5})
        self.assertTrue(all(s["contact_mode"] == "particle_am" for s in specs))
        self.assertTrue(all(s["arm_kind"] == "A" for s in specs))
        self.assertTrue(all(s["w_ad"] == 0.0 for s in specs))
        # LPT order: 36c first
        self.assertEqual(specs[0]["cells"], 36)


if __name__ == "__main__":
    unittest.main(verbosity=2)
