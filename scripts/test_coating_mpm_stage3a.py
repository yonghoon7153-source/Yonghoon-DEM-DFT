#!/usr/bin/env python3
"""Tests-first verification suite (T1-T19) for Coating 2D MPM Stage 3A-0 r3.

Preregistration: docs/reviews/coating_stage3a0_prereg_draft_20261206.md (§4-7, r3)
Review intake:   docs/reviews/agy_review_coating_stage3a0_r3_recheck_20261207.md (GO, P3-01 & P3-02)

Tests T1 through T19 cover every preregistered unit, ledger, gate, counterexample,
and regression contract (including T14 J_step = n // n_w [COAT3A0-R3-P3-01],
T18 end-bin cap (2, 4) [C3R2-P301 / COAT3A0-R3-P3-02], and T19 exact blade DWELL face).
"""
from __future__ import annotations

import hashlib
import math
import os
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

# Tests-first import: fails with ModuleNotFoundError before scripts/coating_mpm_stage3a.py exists.
import coating_mpm_stage3a as s3a  # noqa: E402
import coating_mpm_cluster_stage2c as s2c  # noqa: E402
import coating_mpm_impact_pilot as pilot  # noqa: E402


class TestCoatingStage3A0(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        for k in s3a.THREAD_ENV_KEYS:
            os.environ.setdefault(k, "1")
        cls.engine = s3a.load_engine(REPO)
        cls.mat = cls.engine.solver.model

    # T1: Adhesion hook W_ad=0 is a strict no-op (7-disk 50-step old Stage 2C vs new Stage 3A bit-exact)
    def test_T01_adhesion_noop_7disk_50step_bit_exact(self):
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            old_dir = tdp / "old_R"
            new_dir = tdp / "new_R"
            res_old = s2c.run_cluster_arm_stage2c(
                self.engine,
                "C2C_F_S202_C12_MU50_DT10_PF25",
                contact="F",
                pinch_frac=0.25,
                shear_over_d=1.20,
                mu=0.5,
                seed=202,
                cells=12,
                dt_scale=1.0,
                out=old_dir,
                n_steps_override=50,
            )
            res_new = s3a.run_regression_7disk_arm(
                self.engine,
                "R_NEW_MU50_PF25_T1",
                contact="F",
                pinch_frac=0.25,
                shear_over_d=1.20,
                mu=0.5,
                seed=202,
                cells=12,
                dt_scale=1.0,
                w_ad=0.0,
                enable_ledger=True,
                out=new_dir,
                n_steps_override=50,
            )
            self.assertEqual(res_old["status"], res_new["status"])
            cmp_res = s3a.compare_stage2c_traces(old_dir / "trace.csv", new_dir / "trace.csv")
            self.assertTrue(cmp_res["bit_exact"], f"T1 trace mismatch: {cmp_res}")
            self.assertEqual(cmp_res["n_rows_old"], cmp_res["n_rows_new"])
            self.assertEqual(cmp_res["max_rel_diff"], 0.0)
            self.assertIn("per_disk_separation", res_new)
            self.assertEqual(len(res_new["per_disk_separation"]), 7)

    # T2: Energy ledger on free translation (E_kin exact constant) + short breathing (affine included, exact C0)
    def test_T02_ledger_free_translation_and_short_breathing(self):
        # (a) Pure free rigid translation: v constant, C=0, F=I -> E_kin constant, D_xfer = 0, Pi = 0
        out_tr = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="FREE_TRANS",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.0,
            n_steps_override=20,
            enable_ledger=True,
        )
        ke_series = np.asarray(out_tr["ke_series"], dtype=float)
        self.assertGreater(ke_series[0], 0.0)
        self.assertLessEqual(float(np.max(np.abs(ke_series - ke_series[0])) / ke_series[0]), 1e-13)
        self.assertLessEqual(abs(out_tr["ledger_summary"]["cum_D_xfer"]), 1e-14 * ke_series[0])
        self.assertLessEqual(out_tr["ledger_summary"]["max_identity_rel_residual"], 1e-13)

        # (b) Short E0 breathing with exact C0 = (v_b / R_SE) I and affine KE included
        out_br = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="E0",
            cells=12,
            dt_nominal=s3a.dt_cfl(36),
            mu=0.0,
            n_steps_override=40,
            enable_ledger=True,
        )
        self.assertEqual(out_br["ledger_summary"]["plastic_step_count"], 0)
        self.assertGreater(out_br["ledger_summary"]["e0_affine_ke_init"], 0.0)
        self.assertLessEqual(out_br["ledger_summary"]["max_identity_rel_residual"], 1e-12)
        self.assertGreaterEqual(out_br["ledger_summary"]["min_D_P2G"], -1e-10 * max(out_br["ke_series"][0], 1e-12 * s3a.U_REF))
        self.assertGreaterEqual(out_br["ledger_summary"]["min_D_G2P"], -1e-10 * max(out_br["ke_series"][0], 1e-12 * s3a.U_REF))

    # T3: Overlapping static disk (B1) keeps E_kin == 0 (<= 1e-12 U_ref) and passes G-B
    def test_T03_overlapping_static_disk_zero_ke(self):
        out_b1 = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="B1",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.0,
            n_steps_override=40,
            enable_ledger=True,
        )
        self.assertLessEqual(out_b1["max_ke"], 1e-12 * s3a.U_REF)
        out_b2 = s3a.run_single_disk_steps(
            self.engine,
            arm_kind="B2",
            cells=12,
            dt_nominal=s3a.dt_cfl(12),
            mu=0.0,
            n_steps_override=40,
            enable_ledger=True,
        )
        gb = s3a.evaluate_gate_gb(out_b1, out_b2)
        self.assertTrue(gb["pass"], f"G-B failed: {gb}")

    # T4: G-C convergence judge rejects C3-13 counterexamples and passes/fails synthetic ladders properly
    def test_T04_gc_judge_c3_13_and_synthetics(self):
        # C3-13 Stage 2C counterexamples must FAIL under both 0.5% and 2.0% floors
        for seq in ((0.175815, 0.237056, 0.232132), (0.356499, 0.395057, 0.379437)):
            self.assertFalse(s3a.evaluate_gc_ladder(*seq, sat=0.005, ladder="grid")["pass"])
            self.assertFalse(s3a.evaluate_gc_ladder(*seq, sat=0.020, ladder="grid")["pass"])
        # Monotone p=1 convergent (|d2| = 1.5% <= 5%, R = 1.0 in [0.843, 1.947]) -> PASS
        self.assertTrue(s3a.evaluate_gc_ladder(1.06, 1.045, 1.03, sat=0.005, ladder="grid")["pass"])
        # Sign flip outside saturation floor -> FAIL
        self.assertFalse(s3a.evaluate_gc_ladder(1.00, 1.03, 1.00, sat=0.005, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.00, 1.03, 1.00, sat=0.020, ladder="grid")["pass"])
        # Exact constant (insensitive) -> PASS
        self.assertTrue(s3a.evaluate_gc_ladder(1.0, 1.0, 1.0, sat=0.005, ladder="grid")["pass"])
        # Within saturation floor -> PASS
        self.assertTrue(s3a.evaluate_gc_ladder(1.0, 1.004, 1.0, sat=0.005, ladder="grid")["pass"])
        self.assertTrue(s3a.evaluate_gc_ladder(1.0, 1.019, 1.0, sat=0.020, ladder="grid")["pass"])
        # dt ladder (R in [1.414, 8.0]): p=1 -> R=2.0 PASS; R=1.1 FAIL
        self.assertTrue(s3a.evaluate_gc_ladder(1.04, 1.02, 1.01, sat=0.005, ladder="dt")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.042, 1.021, 1.002, sat=0.005, ladder="dt")["pass"])

    # T5: jn==0 -> theta_react==0, AND per-call (st1, st2 separately) jn_k>0 count == active_nodes [C3R1-P301]
    def test_T05_reaction_nodes_per_call_and_zero_theta(self):
        # No contact -> theta_react = 0 across all 3 widths
        x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER, 24)
        am_c = np.array(s3a.AM_CENTER, dtype=float)
        cov0 = s3a.compute_coverage_angles(x, am_c, s3a.R_AM, 1.0 / 400.0, np.empty((0, 2)), np.empty(0))
        for wkey in ("eps_half", "eps", "eps_double"):
            self.assertEqual(cov0["theta_react_rad"][wkey], 0.0)
        # Active state with overlapping st1 & st2: each call's jn_k>0 count matches pinned active_nodes separately
        g = 400
        h = 1.0 / g
        dt = s3a.dt_cfl(24)
        se_act = np.array([0.50, s3a.AM_CENTER[1] + s3a.R_AM + s3a.R_SE - 0.002], dtype=float)
        xa, va = s3a.seed_single_disk_r3(se_act, 24)
        vel = np.zeros_like(xa)
        vel[:, 1] = -s3a.V_B
        C = np.zeros((len(xa), 2, 2))
        F = np.broadcast_to(np.eye(2), C.shape).copy()
        am = pilot.RigidDisk(x=am_c.copy(), v=np.zeros(2), theta=0.0, omega=0.0, radius=s3a.R_AM, mass=math.inf, inertia=math.inf)
        _, _, _, _, mass, gv, xy = s3a.p2g_step(self.mat, xa, va, vel, C, g, stress_dt=dt, F=F)
        st1, jn1 = s3a.project_am_with_node_jn(xy, mass, gv, am, dt, g, mu=0.5, n_sweeps=6)
        self.assertGreater(st1["active_nodes"], 0)
        self.assertEqual(int(np.count_nonzero(jn1 > 0.0)), st1["active_nodes"])
        pilot.project_top_blade_unilateral(xy, mass, gv, se_act[1] - s3a.R_SE + 0.005, 0.0, -2.0 * s3a.V_B, dt, g, mu=0.5)
        st2, jn2 = s3a.project_am_with_node_jn(xy, mass, gv, am, dt, g, mu=0.5, n_sweeps=6)
        self.assertEqual(int(np.count_nonzero(jn2 > 0.0)), st2["active_nodes"])
        union_n = int(np.count_nonzero((jn1 + jn2) > 0.0))
        self.assertGreater(union_n, 0)
        self.assertLessEqual(union_n, st1["active_nodes"] + st2["active_nodes"])

    # T6: Synthetic separation & domain-exit classification record fields
    def test_T06_synthetic_separation_and_domain_exit(self):
        # Post-DWELL trace: active for 3 steps, then 0 reaction forever -> separates at step 4
        steps = [
            {"step": 10, "phase": "DWELL", "time": 2.0, "am_jn_sum": 1.0, "com_v": [0.0, 0.0], "ke": 0.0},
            {"step": 11, "phase": "RELEASE", "time": 2.1, "am_jn_sum": 0.2, "com_v": [0.0, 0.001], "ke": 1e-8},
            {"step": 12, "phase": "RELEASE", "time": 2.2, "am_jn_sum": 0.0, "com_v": [0.0, 0.002], "ke": 2e-8},
            {"step": 13, "phase": "HOLD_FREE", "time": 2.3, "am_jn_sum": 0.0, "com_v": [0.0, 0.002], "ke": 2e-8},
        ]
        sep = s3a.classify_separation_from_history(steps, status="COMPLETE", domain_exit_info=None)
        self.assertEqual(sep["outcome_category"], "SEPARATED")
        self.assertEqual(sep["separation_step"], 12)
        self.assertEqual(sep["separation_phase"], "RELEASE")
        self.assertAlmostEqual(sep["separation_time"], 2.2)
        self.assertAlmostEqual(sep["separation_ke"], 2e-8)

        # Attached all the way through
        steps_att = [dict(r, am_jn_sum=0.1) for r in steps]
        att = s3a.classify_separation_from_history(steps_att, status="COMPLETE", domain_exit_info=None)
        self.assertEqual(att["outcome_category"], "ATTACHED")
        self.assertIsNone(att["separation_step"])

        # Domain exit
        ex = s3a.classify_separation_from_history(
            steps, status="DOMAIN_EXIT_HOLD_FREE", domain_exit_info={"exit_step": 14, "exit_phase": "HOLD_FREE"}
        )
        self.assertEqual(ex["outcome_category"], "DOMAIN_EXIT")
        self.assertEqual(ex["exit_step"], 14)

    # T7 & T13: Ledger ON vs OFF and observation P2G never mutate state arrays (bit-exact final state hash)
    def test_T07_and_T13_ledger_and_obs_p2g_state_invariance(self):
        r_off = s3a.run_single_disk_steps(
            self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=50, enable_ledger=False
        )
        r_on = s3a.run_single_disk_steps(
            self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=50, enable_ledger=True
        )
        self.assertEqual(r_off["final_state_sha256"], r_on["final_state_sha256"])

        # Explicit T13 unit test: obs P2G leaves state gv untouched
        x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER, 12)
        v = np.full_like(x, 0.005)
        C = np.zeros((len(x), 2, 2))
        F = np.broadcast_to(np.eye(2), C.shape).copy()
        F[:, 0, 0] = 1.01
        _, _, _, _, mass, gv_ref, _ = s3a.p2g_step(self.mat, x, vol, v, C, 200, stress_dt=s3a.dt_cfl(36), F=F)
        gv_copy = gv_ref.copy()
        _ = s3a.obs_p2g_ke(self.mat, x, vol, v, C, 200)
        self.assertTrue(np.array_equal(gv_ref, gv_copy))

    # T8: Per-step energy ledger identity on Arm A 12c 50 steps (residual <= 1e-12 * sum(|terms|))
    def test_T08_ledger_identity_arm_A_12c_50steps(self):
        r = s3a.run_single_disk_steps(
            self.engine, arm_kind="A", cells=12, dt_nominal=s3a.dt_cfl(36), mu=0.5, n_steps_override=50, enable_ledger=True
        )
        self.assertLessEqual(r["ledger_summary"]["max_identity_rel_residual"], 1e-12)

    # T9: r2/r3 Seeding (AM 0.220, SE 0.433): int==float, extent==R_SE, area, counts, monotone gap,
    #     AM crown phase 0, stencil margin >= 0.05 cell, lattice conditions 3|c & 100|grid (c=10, 15 rejected),
    #     and quarter-point check on E0 & B only [C3R1-P101, P303]
    def test_T09_seeding_r3_geometry_and_lattice_conditions(self):
        expected_counts = {12: 448, 18: 1020, 24: 1804, 36: 4060, 48: 7232}
        gaps_norm = []
        am_c = np.array(s3a.AM_CENTER, dtype=float)
        se_c = np.array(s3a.SE_CENTER, dtype=float)
        for c, exp_n in expected_counts.items():
            g = s3a.grid_of(c)
            h = 1.0 / g
            s = 0.5 * h
            x_int, vol_int = s3a.seed_single_disk_r3(se_c, c)
            self.assertEqual(len(x_int), exp_n)
            # Float comparison
            ks = np.arange(-c, c)
            pts_f = np.array(
                [
                    (se_c[0] + (j + 0.5) * s, se_c[1] + (l + 0.5) * s)
                    for j in ks
                    for l in ks
                    if ((j + 0.5) * s) ** 2 + ((l + 0.5) * s) ** 2 < s3a.R_SE ** 2
                ],
                dtype=float,
            )
            self.assertTrue(np.array_equal(x_int, pts_f))
            # Cardinal extent == R_SE
            self.assertAlmostEqual(float(np.max(x_int[:, 0] - se_c[0]) + 0.5 * s), s3a.R_SE, places=14)
            self.assertAlmostEqual(float(np.max(x_int[:, 1] - se_c[1]) + 0.5 * s), s3a.R_SE, places=14)
            # Exact area
            self.assertAlmostEqual(float(np.sum(vol_int)), math.pi * s3a.R_SE ** 2, places=14)
            # Initial gap monotone decreasing
            dp = np.hypot(x_int[:, 0] - am_c[0], x_int[:, 1] - am_c[1]) - s3a.R_AM - 0.25 * h
            gaps_norm.append((float(np.min(dp)) - s3a.G0) / h)
            # AM crown phase 0 exact
            y_cr = am_c[1] + s3a.R_AM
            self.assertAlmostEqual(y_cr * g - round(y_cr * g), 0.0, places=12)
            # Stencil boundary margin >= 0.05 cell
            fx = x_int[:, 0] * g - np.floor(x_int[:, 0] * g - 0.5)
            fy = x_int[:, 1] * g - np.floor(x_int[:, 1] * g - 0.5)
            margin = min(float(np.min(np.abs(fx - 0.5))), float(np.min(np.abs(fx - 1.5))),
                         float(np.min(np.abs(fy - 0.5))), float(np.min(np.abs(fy - 1.5))))
            self.assertGreaterEqual(margin, 0.05 - 1e-12)
            # Quarter-point check on E0 & B only
            for node_center in (s3a.SE_CENTER_E0, s3a.SE_CENTER_B):
                xn, _ = s3a.seed_single_disk_r3(node_center, c)
                for dim in (0, 1):
                    f_val = np.round(xn[:, dim] * g - np.floor(xn[:, dim] * g - 0.5), 10)
                    self.assertTrue(set(np.unique(f_val)).issubset({0.75, 1.25}))

        # Monotone decreasing (min dp - g0)/h
        for a, b in zip(gaps_norm, gaps_norm[1:]):
            self.assertGreater(a, b)

        # Lattice condition counterexamples c=10 (3 does not divide 10) and c=15 (100 does not divide 250)
        with self.assertRaises(ValueError):
            s3a.validate_lattice_cells(10, require_common_100=True)
        with self.assertRaises(ValueError):
            s3a.validate_lattice_cells(15, require_common_100=True)
        # c=15 satisfies 3|c if common 100 is not required, but c=10 fails even 3|c
        self.assertEqual(s3a.validate_lattice_cells(15, require_common_100=False), 250)

    # T10: G-C floor s_X (L_c^jn 2.0%, integral 0.5%): false-fail 0 on force-balanced models, 6%/10% drift FAIL,
    #      C3-13 FAIL, +-1.9% PASS, +-3.0% FAIL [C3R1-P102]
    def test_T10_gc_floor_and_lc_jn_models(self):
        # Pure floor tests
        self.assertTrue(s3a.evaluate_gc_ladder(1.0, 1.019, 1.0, sat=s3a.GC_SAT_LC_JN, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.0, 1.030, 1.0, sat=s3a.GC_SAT_LC_JN, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.12, 1.06, 1.00, sat=s3a.GC_SAT_LC_JN, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.20, 1.10, 1.00, sat=s3a.GC_SAT_LC_JN, ladder="grid")["pass"])
        self.assertFalse(s3a.evaluate_gc_ladder(1.12, 1.06, 1.00, sat=s3a.GC_SAT_INTEGRAL, ladder="grid")["pass"])
        self.assertTrue(s3a.evaluate_gc_ladder(1.08, 1.06, 1.04, sat=s3a.GC_SAT_INTEGRAL, ladder="grid")["pass"])
        # Force-conserving truncated L_c^jn model across 40 L* values -> 0/40 false fails at 2.0% floor
        am_c = np.array(s3a.AM_CENTER, dtype=float)
        for L in np.linspace(0.035, 0.065, 40):
            xs = []
            for c in (18, 24, 36):
                g = s3a.grid_of(c)
                h = 1.0 / g
                half = 0.5 * L / s3a.R_AM
                ang = np.linspace(-half, half, 201)
                ang = 0.5 * (ang[1:] + ang[:-1])
                xq = am_c[None, :] + (s3a.R_AM - 0.5 * h) * np.column_stack((np.sin(ang), np.cos(ang)))
                pw = np.sqrt(np.maximum(0.0, 1.0 - (ang / half) ** 2))
                nodes, w, _, _ = self.mat.stencil(xq, g)
                ij = np.column_stack(np.divmod(nodes.ravel(), g + 1)).reshape(nodes.shape + (2,)) / float(g)
                inside = np.hypot(ij[..., 0] - am_c[0], ij[..., 1] - am_c[1]) <= s3a.R_AM + 1e-12
                wi = np.where(inside, w, 0.0)
                wn = wi / wi.sum(axis=1, keepdims=True)
                key, inv = np.unique(nodes.ravel(), return_inverse=True)
                J = np.bincount(inv, weights=(pw[:, None] * wn).ravel(), minlength=len(key))
                keep = J > 0.0
                kij = np.column_stack(np.divmod(key[keep], g + 1)) / float(g)
                xs.append(s3a.compute_lc_jn(kij, J[keep], am_c, s3a.R_AM))
            self.assertTrue(s3a.evaluate_gc_ladder(*xs, sat=s3a.GC_SAT_LC_JN, ladder="grid")["pass"])

    # T11: J_b sign: first blade-contact step gives W_blade == -0.5 * W_b, and flipped sign is caught
    def test_T11_blade_impulse_sign_and_flipped_catch(self):
        c = 24
        g = s3a.grid_of(c)
        h = 1.0 / g
        dt = s3a.dt_cfl(c)
        x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER, c)
        v = np.zeros_like(x)
        C = np.zeros((len(x), 2, 2))
        F = np.broadcast_to(np.eye(2), C.shape).copy()
        _, _, _, _, mass, gv, xy = s3a.p2g_step(self.mat, x, vol, v, C, g, stress_dt=dt, F=F)
        k_a = s3a.grid_ke(mass, gv)
        vyb = -s3a.V_B
        j_bn, j_bt = pilot.project_top_blade_unilateral(xy, mass, gv, s3a.SE_CENTER[1] + s3a.R_SE + 0.2 * h, 0.0, vyb, dt, g, mu=0.5)
        k_b = s3a.grid_ke(mass, gv)
        w_b_correct = s3a.blade_work_step(j_bn, j_bt, 0.0, vyb)
        w_blade_correct = (k_b - k_a) - w_b_correct
        self.assertGreater(w_b_correct, 0.0)
        self.assertAlmostEqual(w_blade_correct / w_b_correct, -0.5, places=6)
        # Flipped sign (+j_bn * vyb) gives negative w_b and positive w_blade -> must FAIL G-L(na)
        w_b_flipped = j_bt * 0.0 + j_bn * vyb
        w_blade_flipped = (k_b - k_a) - w_b_flipped
        self.assertGreater(w_blade_flipped, 0.0)

    # T12: E0 first P2G->G2P transfer D_xfer <= 1e-12 * K_p when C0 = (v_b / R_SE) I
    def test_T12_e0_first_transfer_exact_c0(self):
        for c in (12, 24, 36):
            g = s3a.grid_of(c)
            h = 1.0 / g
            x, vol = s3a.seed_single_disk_r3(s3a.SE_CENTER_E0, c)
            ce = np.array(s3a.SE_CENTER_E0, dtype=float)
            rate = s3a.V_B / s3a.R_SE
            v0 = rate * (x - ce[None, :])
            C0 = np.broadcast_to(rate * np.eye(2), (len(x), 2, 2)).copy()
            kp0 = s3a.apic_ke(vol, v0, C0, h)
            _, slots, w, off, mass, gv, _ = s3a.p2g_step(self.mat, x, vol, v0, C0, g, stress_dt=None, F=None)
            kg0 = s3a.grid_ke(mass, gv)
            v1, C1 = s3a.g2p_step(gv, slots, w, off, g)
            kp1 = s3a.apic_ke(vol, v1, C1, h)
            d_xfer = (kp0 - kg0) + (kg0 - kp1)
            self.assertLessEqual(abs(d_xfer), 1e-12 * kp0)

    # T14: G-E0 (da) all windows with J_step = n // n_w [COAT3A0-R3-P3-01], J == floor(T/W_E) == 15 on r3 E0/E0t,
    #      J*n_w <= n, old r2 fixed j=0..15 overflow caught, CE-1A & CE-1B FAIL, clean 7/7 PASS
    def test_T14_ge0_all_windows_r3_and_p3_01(self):
        # Verify r3 E0 & E0t step counts give J_step == floor(T/W_E) == 15 and J_step*n_w <= n
        for dt_nom in (s3a.dt_cfl(36), s3a.dt_cfl(24), s3a.dt_cfl(24) / 2.0, s3a.dt_cfl(24) / 4.0):
            n = math.ceil(s3a.T_E0_R3 / dt_nom)
            dt_e = s3a.T_E0_R3 / float(n)
            nw = int(round(s3a.W_E / dt_e))
            j_step = n // nw
            j_floor = math.floor(s3a.T_E0_R3 / s3a.W_E)
            self.assertEqual(j_step, 15)
            self.assertEqual(j_floor, 15)
            self.assertLessEqual(j_step * nw, n)
            # Old r2 fixed 16 windows overflows r3 T!
            self.assertGreater(16 * nw, n)
            # Clean signal PASS
            es_clean = np.full(n + 1, 1.0)
            res = s3a.evaluate_ge0_windows(es_clean, dt_e, e0_init=1.0)
            self.assertTrue(res["pass"])
            self.assertEqual(res["n_nonoverlap_windows"], 15)
            # CE-1A (+5% from step 1) FAIL
            es_1a = es_clean.copy()
            es_1a[1:] += 0.05
            self.assertFalse(s3a.evaluate_ge0_windows(es_1a, dt_e, e0_init=1.0)["pass"])
            # CE-1B (+10% mid-run bump) FAIL
            tn = np.linspace(0.0, 1.0, len(es_clean))
            es_1b = es_clean + 0.10 * np.exp(-0.5 * ((tn - 0.5) / 0.08) ** 2)
            self.assertFalse(s3a.evaluate_ge0_windows(es_1b, dt_e, e0_init=1.0)["pass"])
        # COAT3A0-R3-P3-01 future-T rounding guard: T = (15 + 0.001)*W_E at dt36 -> n // nw == 14 (no overflow!)
        t_edge = (15.0 + 0.001) * s3a.W_E
        n_edge = math.ceil(t_edge / s3a.dt_cfl(36))
        dt_edge = t_edge / float(n_edge)
        res_edge = s3a.evaluate_ge0_windows(np.ones(n_edge + 1), dt_edge, e0_init=1.0)
        self.assertTrue(res_edge["pass"])
        self.assertEqual(res_edge["n_nonoverlap_windows"], 14)
        self.assertLessEqual(res_edge["n_nonoverlap_windows"] * res_edge["n_w"], n_edge + 1)

    # T15: G-E0 (ra) FFT main peak: clean, exact zero, damped+noise PASS; plane-stress & all-zero FAIL
    def test_T15_ge0_fft_period(self):
        dt = s3a.T_E0_R3 / float(math.ceil(s3a.T_E0_R3 / s3a.dt_cfl(36)))
        n = math.ceil(s3a.T_E0_R3 / s3a.dt_cfl(36)) + 1
        t = np.arange(n) * dt
        b = np.cos(2.0 * math.pi * t / s3a.T1_BESSEL)
        tol36 = (1.0 / 600.0) / s3a.R_SE
        r_clean = s3a.evaluate_ge0_period_fft(b, dt, tol=tol36)
        self.assertTrue(r_clean["pass"])
        # Exact zero at one sample -> PASS
        b_z = b.copy()
        b_z[500] = 0.0
        self.assertTrue(s3a.evaluate_ge0_period_fft(b_z, dt, tol=tol36)["pass"])
        # Damped tau=0.8 + 0.1% noise -> PASS
        rng = np.random.default_rng(42)
        b_dn = b * np.exp(-t / 0.8) + 1e-3 * rng.normal(size=len(b))
        self.assertTrue(s3a.evaluate_ge0_period_fft(b_dn, dt, tol=tol36)["pass"])
        # Plane-stress wave speed -> FAIL
        c_p_ps = math.sqrt(s3a.E_MOD / (s3a.RHO * (1.0 - s3a.NU ** 2)))
        t1_ps = s3a.T1_BESSEL * (s3a.C_P / c_p_ps)
        b_ps = np.cos(2.0 * math.pi * t / t1_ps)
        self.assertFalse(s3a.evaluate_ge0_period_fft(b_ps, dt, tol=tol36)["pass"])
        # All zero -> FAIL (undefined)
        self.assertFalse(s3a.evaluate_ge0_period_fft(np.zeros(n), dt, tol=tol36)["pass"])

    # T16: G-L (na) per-subprojection W_st1, W_blade, W_st2 catches hidden st2 +0.25 W_b injection [C3R1-P202]
    def test_T16_gl_per_subprojection_catches_hidden_injection(self):
        w_b = 1e-4
        # Clean step: all three <= 0
        clean = s3a.evaluate_gl_subprojections([(-0.001 * w_b, -0.50 * w_b, 0.0)], max_w_b=w_b, is_arm_b=False)
        self.assertTrue(clean["pass"])
        # Injected st2 +0.25 W_b hidden behind W_blade -0.50 W_b: lumped sum is -0.251 W_b <= 0 (would PASS!),
        # but per-subprojection must FAIL!
        injected_row = (-0.001 * w_b, -0.50 * w_b, +0.25 * w_b)
        lumped = sum(injected_row)
        self.assertLess(lumped, 0.0)
        inj = s3a.evaluate_gl_subprojections([injected_row], max_w_b=w_b, is_arm_b=False)
        self.assertFalse(inj["pass"])

    # T17: G-theta tail window ceil(5 T1 / dt_HF): Case A & B FAIL, Case C PASS, records both fields [C3R1-P204]
    def test_T17_gtheta_tail_window_cases(self):
        n_hf = math.ceil(2.0 / s3a.dt_cfl(36))
        dt_hf = 2.0 / float(n_hf)
        n_tail = math.ceil(5.0 * s3a.T1_BESSEL / dt_hf)
        self.assertEqual(n_tail, 695)
        # Case C: detached early, never recontacts -> PASS
        act_c = np.zeros(n_hf, dtype=int)
        act_c[:50] = 3
        rc = s3a.evaluate_gate_gtheta(act_c, dt_hf, theta_gap_deg_series=np.zeros(n_hf))
        self.assertTrue(rc["pass"])
        self.assertEqual(rc["active_step_frac_tail"], 0.0)
        self.assertEqual(rc["recontact_steps_in_hold_free"], 0)
        # Case B: bounces 40% of HOLD_FREE including tail, detaches only at very last step -> FAIL
        act_b = np.zeros(n_hf, dtype=int)
        act_b[::5] = 2
        act_b[1::5] = 2
        act_b[-1] = 0
        rb = s3a.evaluate_gate_gtheta(act_b, dt_hf, theta_gap_deg_series=np.zeros(n_hf))
        self.assertFalse(rb["pass"])
        self.assertGreater(rb["active_step_frac_tail"], 0.35)
        self.assertGreater(rb["recontact_steps_in_hold_free"], 0)
        # Case A: grazes last 2 steps -> FAIL
        act_a = np.zeros(n_hf, dtype=int)
        act_a[-2:] = 1
        ra = s3a.evaluate_gate_gtheta(act_a, dt_hf, theta_gap_deg_series=np.zeros(n_hf))
        self.assertFalse(ra["pass"])
        self.assertEqual(ra["recontact_steps_in_hold_free"], 2)

    # T18: delta_eq bin edge rules & end-trim cap (one side <= 2, total <= 4, reason END_TRIM_OVER_CAP) [C3R2-P301]
    def test_T18_delta_eq_bins_and_end_trim_cap(self):
        h = 1.0 / 400.0
        w = h / s3a.R_AM
        # Single reaction node -> 1 bin, defined
        r_single = s3a.bins_delta_eq_r3(np.array([0.0]), np.array([0.0, 0.1 * w]), np.array([-0.7 * h, -0.8 * h]), h)
        self.assertTrue(r_single["defined"])
        self.assertEqual(r_single["n"], 1)
        # agy counterexample: 2 filled bins inside 40-bin defect halo -> END_TRIM_OVER_CAP
        phi_p = np.linspace(-0.8 * w, 0.8 * w, 30)
        phi_n = np.linspace(-20.0 * w, 20.0 * w, 41)
        r_defect = s3a.bins_delta_eq_r3(phi_n, phi_p, np.full(len(phi_p), -h), h)
        self.assertFalse(r_defect["defined"])
        self.assertEqual(r_defect["reason"], "END_TRIM_OVER_CAP")

        def synth(n_bins, left, right, holes=()):
            pn = np.array([0.0, n_bins * w])
            filled = [i for i in range(left, n_bins - right) if i not in holes]
            pp = np.array([(i + 0.5) * w for i in filled]) if filled else np.array([-1.0])
            dp = np.full(len(pp), -0.75 * h)
            return s3a.bins_delta_eq_r3(pn, pp, dp, h)

        for lft, rgt in ((0, 0), (1, 1), (2, 0), (0, 2), (1, 2), (2, 2)):
            res = synth(10, lft, rgt)
            self.assertTrue(res["defined"], f"expected True for {(lft, rgt)}: {res}")
            self.assertEqual(res["left"], lft)
            self.assertEqual(res["right"], rgt)
        for lft, rgt in ((3, 0), (0, 3), (3, 1), (2, 3), (3, 2), (5, 0)):
            res = synth(10, lft, rgt)
            self.assertFalse(res["defined"], f"expected False for {(lft, rgt)}: {res}")
            self.assertEqual(res["reason"], "END_TRIM_OVER_CAP")
        # Middle hole half rule on kept bins
        self.assertFalse(synth(10, 1, 1, holes=(2, 3, 4, 5, 6))["defined"])
        self.assertTrue(synth(10, 1, 1, holes=(2, 3, 4, 5))["defined"])
        # All empty
        self.assertFalse(synth(10, 10, 0)["defined"])

    # T19: Exact blade DWELL face overwrite on PINCH last step & bit-exact node equality (12-48c) [C3R2-S3]
    def test_T19_blade_position_exact_dwell_face_and_drift_catch(self):
        # 1. Bit-exact node equality j/grid == y_b_end across 12/18/24/36/48c for A (0.44) and A25 (0.45)
        for y_end in (s3a.Y_B_END_A, s3a.Y_B_END_A25):
            for c in (12, 18, 24, 36, 48):
                g = s3a.grid_of(c)
                j = round(y_end * g)
                self.assertEqual(float(j) / float(g), y_end)

        # 2. Schedule runner pins y_blade == y_b_end bit-exact at PINCH end and throughout DWELL / SHEAR,
        #    whereas pure float accumulation (without overwrite rule) drifts by nonzero ulps!
        for y_end, dt_nom in ((s3a.Y_B_END_A, s3a.dt_cfl(36)), (s3a.Y_B_END_A, s3a.dt_cfl(24)),
                              (s3a.Y_B_END_A25, s3a.dt_cfl(36))):
            u_p = s3a.Y_B0 - y_end
            t_p = u_p / s3a.V_B
            n_p = math.ceil(t_p / dt_nom)
            dt_ph = t_p / float(n_p)
            # Without overwrite rule (naive accumulation): nonzero drift
            y_naive = s3a.Y_B0
            for _ in range(n_p):
                y_naive += (-s3a.V_B) * dt_ph
            self.assertNotEqual(y_naive, y_end)
            # With r3 blade trajectory helper: bit-exact equality at PINCH end and every DWELL step
            yb_seq = s3a.generate_blade_y_schedule(y_b0=s3a.Y_B0, y_b_end=y_end, n_pinch=n_p, dt_pinch=dt_ph, n_hold_face=10)
            self.assertEqual(yb_seq[n_p - 1], y_end)
            for yv in yb_seq[n_p:]:
                self.assertEqual(yv, y_end)


if __name__ == "__main__":
    unittest.main(verbosity=2)
