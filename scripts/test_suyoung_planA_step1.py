"""Test-first unit & wiring checks for Slim Plan A Step A-1 (unload S/F + U4 + U7 + U8).

DEVELOPMENT_DATA_ONLY. All MPM runs inside this test suite are tiny truncated
smoke/synthetic checks (< 15 s total); no full physics arm is executed here.
"""
import csv
import json
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_planA_step1_driver as s1  # noqa: E402


class TestStepA1UnitAndWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = s1.load_engine(REPO)

    def test_pinned_sources_unchanged(self):
        self.engine.verify()
        self.assertEqual(len(self.engine.source_record()), 7)

    def test_u8_unit_drd07_counterexample(self):
        report = s1.run_u8_unit_check(self.engine)
        self.assertEqual(report["status"], "U8_UNIT_PASS")
        # DRD-07 exact counterexample: m=1, v_plate=-1, v_node=-2
        ce = report["cases"]["drd07_faster_downward_node"]
        self.assertAlmostEqual(ce["unilateral_u6_walls"]["v_after"], -2.0, places=14)
        self.assertAlmostEqual(ce["unilateral_u6_walls"]["plate_impulse"], 0.0, places=14)
        self.assertAlmostEqual(ce["unilateral_material_floor"]["v_after"], -2.0, places=14)
        self.assertAlmostEqual(ce["unilateral_material_floor"]["plate_impulse"], 0.0, places=14)
        self.assertAlmostEqual(ce["bilateral_negative_control"]["v_after"], -1.0, places=14)
        self.assertAlmostEqual(ce["bilateral_negative_control"]["plate_impulse"], -1.0, places=14)
        # Normal pressing: v_plate=-1, v_node=0 -> both push to -1, impulse +1
        ld = report["cases"]["normal_downward_push"]
        self.assertAlmostEqual(ld["unilateral_material_floor"]["v_after"], -1.0, places=14)
        self.assertAlmostEqual(ld["unilateral_material_floor"]["plate_impulse"], 1.0, places=14)
        self.assertAlmostEqual(ld["bilateral_negative_control"]["v_after"], -1.0, places=14)
        self.assertAlmostEqual(ld["bilateral_negative_control"]["plate_impulse"], 1.0, places=14)
        # Unloading upward: v_plate=+1, v_node=0 -> unilateral keeps 0 (J=0); bilateral drags to +1 (J=-1)
        ul = report["cases"]["unloading_upward_separation"]
        self.assertAlmostEqual(ul["unilateral_material_floor"]["v_after"], 0.0, places=14)
        self.assertAlmostEqual(ul["unilateral_material_floor"]["plate_impulse"], 0.0, places=14)
        self.assertAlmostEqual(ul["bilateral_negative_control"]["v_after"], 1.0, places=14)
        self.assertAlmostEqual(ul["bilateral_negative_control"]["plate_impulse"], -1.0, places=14)

    def _two_disk_boundary(self, gap_x):
        """Two tiny polygons along x separated by gap_x for isolated projector unit tests."""
        floor = self.engine.fresh(s1.driver.FLOOR_PATH, "test_floor_c2")
        theta = 2.0 * np.pi * np.arange(floor.DISK_BOUNDARY_VERTICES) / floor.DISK_BOUNDARY_VERTICES
        r = 0.05
        c0 = np.array([0.40, 0.50])
        c1 = np.array([0.40 + 2.0 * r + gap_x, 0.50])
        p0 = c0 + r * np.column_stack((np.cos(theta), np.sin(theta)))
        p1 = c1 + r * np.column_stack((np.cos(theta), np.sin(theta)))
        positions = np.vstack((p0, p1))
        owners = np.zeros(len(positions), dtype=int)
        groups = np.repeat(np.array([0, 1], dtype=int), floor.DISK_BOUNDARY_VERTICES)
        return floor.MaterialBoundary(owners, positions, groups), np.vstack((c0, c1))

    def test_c2_unbonded_respects_gap_and_bonds_only_on_positive_jn(self):
        kernel = self.engine.fresh(s1.driver.KERNEL_PATH, "test_kernel_c2_gap")
        proj = s1.AlwaysStickGapProjector(kernel, mu=0.5)
        boundary, centers = self._two_disk_boundary(gap_x=0.02)
        ids = np.array([0, 1], dtype=int)
        nodes = np.array([10, 10], dtype=int)
        mass = np.array([1.0, 1.0])
        grad = np.array([[-1.0, 0.0], [1.0, 0.0]])  # normal points 0 -> 1 (+x)

        # Separating -> no impulse, stays unbonded
        vel = np.array([[-1.0, 0.0], [1.0, 0.0]])
        proj.project(boundary, 0.01, ids, nodes, mass, grad, vel, centers, 0.5)
        np.testing.assert_allclose(vel, [[-1.0, 0.0], [1.0, 0.0]], atol=1e-14)
        self.assertEqual(len(proj.bonded_pairs), 0)
        self.assertEqual(proj.last_step_jn_sum, 0.0)

        # Approaching slower than gap/dt = 0.02/0.01 = 2.0 -> closing = 1.0 < 2.0 -> no contact, stays unbonded
        vel = np.array([[0.5, 0.0], [-0.5, 0.0]])
        proj.project(boundary, 0.01, ids, nodes, mass, grad, vel, centers, 0.5)
        np.testing.assert_allclose(vel, [[0.5, 0.0], [-0.5, 0.0]], atol=1e-14)
        self.assertEqual(len(proj.bonded_pairs), 0)

        # Approaching faster than gap/dt (closing = 4.0 > 2.0) -> positive jn and bonds (0, 1)!
        vel = np.array([[2.0, 0.0], [-2.0, 0.0]])
        proj.project(boundary, 0.01, ids, nodes, mass, grad, vel, centers, 0.5)
        self.assertIn((0, 1), proj.bonded_pairs)
        self.assertGreater(proj.last_step_jn_sum, 0.0)
        self.assertAlmostEqual(proj.last_step_coulomb_excess, 0.0, places=14)

    def test_c2_bonded_k2_tension_and_super_coulomb_shear(self):
        kernel = self.engine.fresh(s1.driver.KERNEL_PATH, "test_kernel_c2_bond")
        proj = s1.AlwaysStickGapProjector(kernel, mu=0.5)
        proj.bonded_pairs.add((0, 1))
        boundary, centers = self._two_disk_boundary(gap_x=0.0)
        ids = np.array([0, 1], dtype=int)
        nodes = np.array([10, 10], dtype=int)
        mass = np.array([1.0, 3.0])
        grad = np.array([[-1.0, 0.0], [3.0, 0.0]])  # normal +x

        # Separating velocities -> bilateral stick collapses to v_cm = (+0.5, 0) with tensile jn = -1.5!
        vel0 = np.array([[-1.0, 0.0], [1.0, 0.0]])
        vel = vel0.copy()
        proj.project(boundary, 0.01, ids, nodes, mass, grad, vel, centers, 0.5)
        v_cm = (mass[:, None] * vel0).sum(axis=0) / mass.sum()
        np.testing.assert_allclose(vel[0], v_cm, atol=1e-13)
        np.testing.assert_allclose(vel[1], v_cm, atol=1e-13)
        self.assertAlmostEqual(proj.last_step_jn_sum, -1.5, places=13)
        ke0 = 0.5 * float(np.sum(mass[:, None] * vel0**2))
        ke1 = 0.5 * float(np.sum(mass[:, None] * vel**2))
        self.assertLess(ke1, ke0)

        # Pure tangential shear with zero normal velocity -> Coulomb excess > 0!
        mass2 = np.array([1.0, 1.0])
        grad2 = np.array([[-1.0, 0.0], [1.0, 0.0]])
        vel_shear = np.array([[0.0, 2.0], [0.0, -2.0]])
        proj.project(boundary, 0.01, ids, nodes, mass2, grad2, vel_shear, centers, 0.5)
        np.testing.assert_allclose(vel_shear, [[0.0, 0.0], [0.0, 0.0]], atol=1e-13)
        self.assertAlmostEqual(proj.last_step_jn_sum, 0.0, places=13)
        self.assertAlmostEqual(proj.last_step_coulomb_excess, 2.0, places=13)

    def test_c2_mixed_k3_node_conservation_and_unbonded_separation(self):
        kernel = self.engine.fresh(s1.driver.KERNEL_PATH, "test_kernel_c2_k3")
        proj = s1.AlwaysStickGapProjector(kernel, mu=0.5)
        proj.bonded_pairs.add((0, 1))
        floor = self.engine.fresh(s1.driver.FLOOR_PATH, "test_floor_c2_k3")
        theta = 2.0 * np.pi * np.arange(floor.DISK_BOUNDARY_VERTICES) / floor.DISK_BOUNDARY_VERTICES
        r = 0.05
        centers = np.array([[0.35, 0.50], [0.45, 0.50], [0.40, 0.62]])
        pos = np.vstack([c + r * np.column_stack((np.cos(theta), np.sin(theta))) for c in centers])
        boundary = floor.MaterialBoundary(
            np.zeros(len(pos), dtype=int), pos, np.repeat(np.arange(3, dtype=int), floor.DISK_BOUNDARY_VERTICES)
        )
        ids = np.array([0, 1, 2], dtype=int)
        nodes = np.array([25, 25, 25], dtype=int)
        mass = np.array([1.0, 2.0, 1.5])
        grad = np.array([[-1.0, 0.0], [2.0, 0.0], [0.0, 1.5]])
        # (0,1) try to separate in x & shear in y; body 2 flies away upward (+y)
        vel0 = np.array([[-1.0, 0.4], [0.8, -0.2], [0.0, 2.0]])
        vel = vel0.copy()
        proj.project(boundary, 0.01, ids, nodes, mass, grad, vel, centers, 0.5)
        # Exact linear momentum conservation
        np.testing.assert_allclose((mass[:, None] * vel).sum(axis=0), (mass[:, None] * vel0).sum(axis=0), atol=1e-12)
        # Bonded pair (0, 1) sticks together; unbonded body 2 separates freely
        np.testing.assert_allclose(vel[0], vel[1], atol=1e-10)
        np.testing.assert_allclose(vel[2], vel0[2], atol=1e-10)
        # KE non-increasing
        ke0 = 0.5 * float(np.sum(mass[:, None] * vel0**2))
        ke1 = 0.5 * float(np.sum(mass[:, None] * vel**2))
        self.assertLessEqual(ke1, ke0 + 1e-12)
        self.assertLess(proj.last_step_jn_sum, -0.1)

    def test_u7_oneway_pusher_band_and_unilateral(self):
        xy = np.array([
            [0.44, 0.20],  # below band -> untouched
            [0.44, 0.30],  # in band, x <= x_push, slower than v_push -> pushed
            [0.44, 0.32],  # in band, x <= x_push, faster than v_push -> untouched
            [0.50, 0.30],  # in band, x > x_push -> untouched
        ])
        mass = np.array([1.0, 2.0, 1.0, 1.0])
        gv = np.array([
            [0.0, 0.0],
            [0.01, 0.0],
            [0.08, 0.0],
            [0.0, 0.0],
        ])
        j_push = s1.apply_u7_lateral_pusher(xy, mass, gv, x_push=0.45, y_band_lo=0.26, v_push=0.05)
        np.testing.assert_allclose(gv[:, 0], [0.0, 0.05, 0.08, 0.0], atol=1e-14)
        self.assertAlmostEqual(j_push, 2.0 * (0.05 - 0.01), places=14)

    def test_u7_servo_direction_and_bounds(self):
        servo = s1.TopPlateServo(f_hold=1.0, v_max=0.02, kp=1.0, alpha=0.5, beta=0.5, h_min=0.095)
        # Under-loaded -> positive WALL_SPEED (move plate down)
        v_down, h1 = servo.update(f_top=0.5, height=0.18, dt=0.001)
        self.assertGreater(v_down, 0.0)
        self.assertLessEqual(abs(v_down), 0.02 + 1e-15)
        self.assertLess(h1, 0.18)
        # Over-loaded -> negative WALL_SPEED (move plate up)
        servo2 = s1.TopPlateServo(f_hold=1.0, v_max=0.02, kp=1.0, alpha=1.0, beta=1.0, h_min=0.095)
        v_up, h2 = servo2.update(f_top=1.8, height=0.18, dt=0.001)
        self.assertLess(v_up, 0.0)
        self.assertGreater(h2, 0.18)
        # Floor clamp respected
        servo3 = s1.TopPlateServo(f_hold=1.0, v_max=10.0, kp=5.0, alpha=1.0, beta=1.0, h_min=0.095)
        _, h_clamp = servo3.update(f_top=0.0, height=0.096, dt=0.01)
        self.assertAlmostEqual(h_clamp, 0.095, places=14)

    def test_a1a_evaluator_sustained_h_sep_m2_u4_m3(self):
        with tempfile.TemporaryDirectory() as td:
            arm_dir = Path(td) / "arm_test"
            arm_dir.mkdir()
            cols = s1.driver.COLUMNS
            # Synthetic LOAD -> UNLOAD trace with temporary dip at step 3, rebound at step 4, sustained sep at step 6
            rows = [
                # step, t, height, p_E, phi_m, phase, u, bf, tf, b_MPa, t_MPa, ...
                (0, 0.0, 0.60, 0.0, 0.78, "INITIAL", 0.0, 0.0, 0.0, 0.0, 0.0),
                (1, 0.01, 0.58, 0.06, 0.90, "LOAD", 0.02, 0.04, 0.04, 0.60, 0.60),
                (2, 0.02, 0.50, 0.10, 0.95, "LOAD", 0.10, 0.07, 0.07, 1.00, 1.00),
                (3, 0.03, 0.505, 0.09, 0.94, "UNLOAD", 0.095, 0.06, 0.0003, 0.90, 0.005),  # temp dip!
                (4, 0.04, 0.510, 0.07, 0.93, "UNLOAD", 0.090, 0.05, 0.0014, 0.70, 0.020),  # rebound!
                (5, 0.05, 0.515, 0.05, 0.92, "UNLOAD", 0.085, 0.035, 0.0008, 0.50, 0.012),
                (6, 0.06, 0.520, 0.01, 0.91, "UNLOAD", 0.080, 0.007, 0.0003, 0.10, 0.005),  # sustained sep!
                (7, 0.07, 0.525, 0.002, 0.90, "UNLOAD", 0.075, 0.001, 0.0, 0.02, 0.000),
            ]
            with (arm_dir / "trace.csv").open("w", encoding="ascii", newline="") as f:
                w = csv.writer(f)
                w.writerow(cols)
                for r in rows:
                    full = list(r) + [0.0] * (len(cols) - len(r))
                    w.writerow(full)
            res = {
                "status": "COMPLETE",
                "arm": {"contact": "F2", "cells": 16},
                "unloading": {"h_u": 0.50, "bottom_pressure_E_u": 0.10},
                "last_step_pairs": [
                    {"pair": [0, 1], "two_field_nodes": 4, "multi_field_nodes": 0, "two_field_impulse_norm_sum": 0.0},
                    {"pair": [1, 2], "two_field_nodes": 3, "multi_field_nodes": 0, "two_field_impulse_norm_sum": 1e-4},
                    {"pair": [2, 3], "two_field_nodes": 2, "multi_field_nodes": 1, "two_field_impulse_norm_sum": 0.0},
                ],
            }
            (arm_dir / "result.json").write_text(json.dumps(res), encoding="ascii")
            m = s1.parse_a1a_arm_metrics(arm_dir)
            # Must pick step 6 (height=0.520), NOT step 3 (0.505)!
            self.assertEqual(m["h_sep_step"], 6)
            self.assertAlmostEqual(m["h_sep"], 0.520, places=12)
            self.assertAlmostEqual(m["e_springback"], 0.04, places=12)
            # m2: 0.9 P_u = 0.90 at step 3 (h=0.505, eps=0.01), 0.5 P_u = 0.50 at step 5 (h=0.515, eps=0.03)
            # slope = (0.90 - 0.50) / (0.03 - 0.01) = 20.0 MPa
            self.assertAlmostEqual(m["m2_secant_MPa"], 20.0, places=12)
            self.assertEqual(m["u4_negative_top_steps"], 0)
            self.assertTrue(m["u4_pass"])
            self.assertEqual(m["m3_open_pairs"], 1)
            self.assertEqual(m["m3_undetermined_multi_pairs"], 1)

            # Now inject a U4 violation (top_MPa = -0.009)
            rows_bad = list(rows)
            rows_bad[7] = (7, 0.07, 0.525, 0.002, 0.90, "UNLOAD", 0.075, 0.001, -0.001, 0.02, -0.009)
            with (arm_dir / "trace.csv").open("w", encoding="ascii", newline="") as f:
                w = csv.writer(f)
                w.writerow(cols)
                for r in rows_bad:
                    w.writerow(list(r) + [0.0] * (len(cols) - len(r)))
            m_bad = s1.parse_a1a_arm_metrics(arm_dir)
            self.assertEqual(m_bad["u4_negative_top_steps"], 1)
            self.assertFalse(m_bad["u4_pass"])

    def test_u7_evaluator_all_decision_codes(self):
        def arm(min_fn, s_rel, max_tex=0.0, verified=True):
            d = dict(
                status="COMPLETE", min_f_pair_n_MPa=min_fn, max_tension_MPa=max(0.0, -min_fn),
                s_rel=s_rel, max_coulomb_excess_MPa=max_tex,
            )
            if verified:
                d.update(u7_trace_valid=True, n_load=10, n_push=10, steps_done=20, steps_scheduled=20)
            return d
        # PASS via tensile difference
        ev = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030), ("F2", 16): arm(-0.002, 0.033),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.15, None),
        })
        self.assertEqual(ev["decision"], "U7_PASS")
        # PASS via super-Coulomb tangent excess even if no normal tension
        ev_t = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030), ("F2", 16): arm(0.0, 0.032),
            ("C2", 12): arm(0.0, None, max_tex=0.08), ("C2", 16): arm(0.0, None, max_tex=0.09),
        })
        self.assertEqual(ev_t["decision"], "U7_PASS")
        # FAIL_TENSION
        ev_ten = s1.evaluate_u7_results({
            ("F2", 12): arm(-0.02, 0.030), ("F2", 16): arm(0.0, 0.030),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_ten["decision"], "U7_FAIL_TENSION")
        # FAIL_NO_RELEASE
        ev_nr = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, None), ("F2", 16): arm(0.0, 0.030),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_nr["decision"], "U7_FAIL_NO_RELEASE")
        # FAIL_GRID (|0.030 - 0.045| = 0.015 > D/16 = 0.00625)
        ev_g = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030), ("F2", 16): arm(0.0, 0.045),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_g["decision"], "U7_FAIL_GRID")
        # NO_POWER
        ev_np = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030), ("F2", 16): arm(0.0, 0.031),
            ("C2", 12): arm(-0.01, 0.030, max_tex=0.01), ("C2", 16): arm(-0.01, 0.031, max_tex=0.01),
        })
        self.assertEqual(ev_np["decision"], "U7_NO_POWER")
        # NSQ-SU-04: NaN s_rel must return TECHNICAL_INCOMPLETE (never U7_PASS)
        ev_nan = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, float("nan")), ("F2", 16): arm(0.0, 0.031),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_nan["decision"], "TECHNICAL_INCOMPLETE")

        # NSQ-SU-04 (all-path closure): legacy scalar-only dict WITHOUT trace_bytes or u7_trace_valid=True -> TECHNICAL_INCOMPLETE!
        ev_legacy = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030, verified=False), ("F2", 16): arm(0.0, 0.031, verified=False),
            ("C2", 12): arm(-0.12, None, verified=False), ("C2", 16): arm(-0.12, None, verified=False),
        })
        self.assertEqual(ev_legacy["decision"], "TECHNICAL_INCOMPLETE")

        # NSQ-SU-04 residual: C2 trace containing [0.010, NaN] must return TECHNICAL_INCOMPLETE, NOT U7_PASS!
        hdr = "step,phase,push_disp,f_pair_n_MPa,p_band_MPa\n"
        c2_nan_trace = (hdr + "1,PUSH,0.010,0.010,0.010\n2,PUSH,0.020,nan,nan\n").encode("ascii")
        c2_nan_arm = dict(arm(-0.12, None, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=c2_nan_trace)
        ev_c2_nan = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030), ("F2", 16): arm(0.0, 0.031),
            ("C2", 12): c2_nan_arm, ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_c2_nan["decision"], "TECHNICAL_INCOMPLETE")

        # NSQ-SU-04 residual: truncated 1-row F2/16 trace must return TECHNICAL_INCOMPLETE (and _compute returns None)!
        f2_trunc_trace = (hdr + "1,PUSH,0.045,0.001,0.001\n").encode("ascii")
        self.assertIsNone(s1._compute_u7_s_rel_from_bytes(f2_trunc_trace, "F2"))
        f2_trunc_arm = dict(arm(0.0, 0.045, verified=False), n_load=0, n_push=10, steps_done=1, trace_bytes=f2_trunc_trace)
        ev_f2_trunc = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.044), ("F2", 16): f2_trunc_arm,
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_f2_trunc["decision"], "TECHNICAL_INCOMPLETE")

        # SU13-G01: renamed `step` header or tampered force cell mismatching summary -> TECHNICAL_INCOMPLETE!
        bad_hdr_trace = ("idx,phase,push_disp,f_pair_n_MPa,p_band_MPa\n1,PUSH,0.01,0.05,0.05\n2,PUSH,0.03,0.001,0.001\n").encode("ascii")
        ev_bad_hdr = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030),
            ("F2", 16): dict(arm(0.0, 0.030, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=bad_hdr_trace),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_bad_hdr["decision"], "TECHNICAL_INCOMPLETE")

        tampered_fn_trace = (hdr + "1,PUSH,0.01,-1.0,-1.0\n2,PUSH,0.03,0.001,0.001\n").encode("ascii")
        ev_tamper = s1.evaluate_u7_results({
            ("F2", 12): arm(0.0, 0.030),
            ("F2", 16): dict(arm(0.0, 0.030, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=tampered_fn_trace),
            ("C2", 12): arm(-0.12, None), ("C2", 16): arm(-0.12, None),
        })
        self.assertEqual(ev_tamper["decision"], "TECHNICAL_INCOMPLETE")

    def test_u7_s_rel_guards_sustained_tension_and_nan(self):
        # P3-S5-01 (CE-S4): sustained negative tension must NOT trigger false release
        hdr = "step,phase,push_disp,f_pair_n_MPa,p_band_MPa\n"
        ten_csv = (hdr + "1,PUSH,0.01,-0.10,-0.10\n2,PUSH,0.02,-0.12,-0.12\n3,PUSH,0.03,-0.15,-0.15\n").encode("ascii")
        info_c2 = s1._inspect_u7_trace_bytes(ten_csv, "C2", expected_n_push=3, expected_n_load=0)
        self.assertTrue(info_c2["valid"])
        self.assertIsNone(info_c2["s_rel"])
        self.assertIsNone(s1._compute_u7_s_rel_from_bytes(ten_csv, "S"))
        # NSQ-SU-04: NaN after positive stress must report valid=False (distinguished from valid non-release!)
        nan_csv = (hdr + "1,PUSH,0.01,0.010,0.010\n2,PUSH,0.02,nan,nan\n").encode("ascii")
        info_nan = s1._inspect_u7_trace_bytes(nan_csv, "C2", expected_n_push=2, expected_n_load=0)
        self.assertFalse(info_nan["valid"])
        self.assertEqual(info_nan["reason"], "non_finite_push_value")
        self.assertIsNone(s1._compute_u7_s_rel_from_bytes(nan_csv, "F2"))
        # NSQ-SU-04: non-contiguous step or truncated row count rejected
        gap_csv = (hdr + "1,PUSH,0.01,0.050,0.050\n3,PUSH,0.02,0.001,0.001\n").encode("ascii")
        self.assertFalse(s1._inspect_u7_trace_bytes(gap_csv, "F2")["valid"])
        # Normal sustained release (|val| <= 0.008) still works identically
        ok_csv = (hdr + "1,PUSH,0.01,0.050,0.050\n2,PUSH,0.02,0.005,0.005\n3,PUSH,0.03,0.000,0.000\n").encode("ascii")
        info_ok = s1._inspect_u7_trace_bytes(ok_csv, "F2", expected_n_push=3, expected_n_load=0)
        self.assertTrue(info_ok["valid"])
        self.assertAlmostEqual(info_ok["s_rel"], 0.02, places=12)

    def test_a1a_evaluator_requires_q13_file_and_points(self):
        # NSQ-SU-04: missing Q13 summary, missing Q13 target, zero ref, missing F2/16, missing C2/24
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            arm_dirs = {}
            cols = s1.driver.COLUMNS
            for c in ("S", "F2", "C1", "C2"):
                for g in (16, 24):
                    d = root / f"{c}_{g}"
                    d.mkdir()
                    with (d / "trace.csv").open("w", encoding="ascii", newline="") as f:
                        w = csv.writer(f)
                        w.writerow(cols)
                        w.writerow([0, 0.0, 0.60, 0.0, 0.78, "INITIAL", 0.0, 0.0, 0.0, 0.0, 0.0] + [0.0] * (len(cols) - 11))
                        w.writerow([1, 0.01, 0.56, 0.02, 0.84, "LOAD", 0.04, 0.014, 0.014, 0.20, 0.20] + [0.0] * (len(cols) - 11))
                        w.writerow([2, 0.02, 0.53, 0.06, 0.90, "LOAD", 0.07, 0.042, 0.042, 0.60, 0.60] + [0.0] * (len(cols) - 11))
                        w.writerow([3, 0.03, 0.50, 0.10, 0.95, "LOAD", 0.10, 0.070, 0.070, 1.00, 1.00] + [0.0] * (len(cols) - 11))
                        h_sep = 0.53 if c == "F2" else 0.52
                        w.writerow([4, 0.04, h_sep, 0.002, 0.91, "UNLOAD", 0.08, 0.001, 0.0, 0.02, 0.0] + [0.0] * (len(cols) - 11))
                    (d / "result.json").write_text(json.dumps({
                        "status": "COMPLETE", "arm": {"contact": c, "cells": g},
                        "unloading": {"h_u": 0.50, "bottom_pressure_E_u": 0.10},
                        "last_step_pairs": [],
                    }), encoding="ascii")
                    arm_dirs[(c, g)] = d
            # 1) Missing Q13 file -> TECHNICAL_INCOMPLETE
            ev = s1.evaluate_a1a_results(arm_dirs, q13_path=root / "nonexistent_q13.json")
            self.assertFalse(ev["q13_loading_identity_ok"])
            self.assertEqual(ev["decision"], "TECHNICAL_INCOMPLETE")

            # Build a valid synthetic Q13 summary matching 0.20 / 0.60 / 1.00 MPa
            def make_q13(p84=0.20, include_90=True):
                targets = {}
                for k, v in (("0.84", p84), ("0.90", 0.60), ("0.95", 1.00)):
                    if k == "0.90" and not include_90:
                        continue
                    pts = [{"pressure_MPa": v}] * 4
                    targets[k] = {"arms": {"S": {"points_in_grid_order": pts}, "F": {"points_in_grid_order": pts}}}
                return {"targets": targets}

            # 2) Missing target "0.90" -> TECHNICAL_INCOMPLETE (no KeyError!)
            q_no90 = root / "q13_no90.json"
            q_no90.write_text(json.dumps(make_q13(include_90=False)), encoding="ascii")
            ev_no90 = s1.evaluate_a1a_results(arm_dirs, q13_path=q_no90)
            self.assertFalse(ev_no90["q13_loading_identity_ok"])
            self.assertEqual(ev_no90["decision"], "TECHNICAL_INCOMPLETE")

            # 3) Zero Q13 reference -> TECHNICAL_INCOMPLETE (no ZeroDivisionError!)
            q_zero = root / "q13_zero.json"
            q_zero.write_text(json.dumps(make_q13(p84=0.0)), encoding="ascii")
            ev_zero = s1.evaluate_a1a_results(arm_dirs, q13_path=q_zero)
            self.assertFalse(ev_zero["q13_loading_identity_ok"])
            self.assertEqual(ev_zero["decision"], "TECHNICAL_INCOMPLETE")

            # 4) Valid Q13, but drop F2/16 -> q13_loading_identity_ok=False & TECHNICAL_INCOMPLETE
            q_ok = root / "q13_ok.json"
            q_ok.write_text(json.dumps(make_q13()), encoding="ascii")
            drop_f2_16 = {k: v for k, v in arm_dirs.items() if k != ("F2", 16)}
            ev_drop_f = s1.evaluate_a1a_results(drop_f2_16, q13_path=q_ok)
            self.assertFalse(ev_drop_f["q13_loading_identity_ok"])
            self.assertEqual(ev_drop_f["decision"], "TECHNICAL_INCOMPLETE")

            # 5) Valid Q13, drop C2/24 -> NOT SLIM_A1A_SF_SEPARATED! Must be PARTIAL_REPORT_ONLY & complete_8_arms=False
            drop_c2_24 = {k: v for k, v in arm_dirs.items() if k != ("C2", 24)}
            ev_drop_c = s1.evaluate_a1a_results(drop_c2_24, q13_path=q_ok)
            self.assertFalse(ev_drop_c["complete_8_arms"])
            self.assertEqual(ev_drop_c["decision"], "PARTIAL_REPORT_ONLY")

            # 6) Full 8 arms + valid Q13 -> SLIM_A1A_SF_SEPARATED (e_F2=0.06 vs e_S=0.04)
            ev_full = s1.evaluate_a1a_results(arm_dirs, q13_path=q_ok)
            self.assertTrue(ev_full["q13_loading_identity_ok"])
            self.assertTrue(ev_full["complete_8_arms"])
            self.assertEqual(ev_full["decision"], "SLIM_A1A_SF_SEPARATED")

    def test_smoke_c2_bit_identical_to_f2_before_contact_and_u7_u8_wiring(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # 1) C2 vs F2 on 8-cell G2 for 4 steps (still closing initial gap -> 0 bonds -> bit-identical!)
            arm_f2 = s1.driver.Arm("reg1", "SMOKE-G2-F2-08", "G2", "F2", "P", 8, 1)
            sched = self.engine.schedule(arm_f2, 1.0)[:4]
            res_f2 = s1.driver.run_arm(self.engine, arm_f2, root / "f2", schedule=sched, kind="SMOKE")
            res_c2 = s1.run_c2_bed_or_mini_arm(self.engine, arm_f2, root / "c2", schedule=sched, kind="SMOKE")
            self.assertEqual(res_c2["status"], "COMPLETE")
            self.assertEqual(res_c2["c2_bonded_pair_count"], 0)
            self.assertEqual(res_c2["final_state_sha256"], res_f2["final_state_sha256"])

            # 2) Short U7 smoke (8 cells, 6 load + 4 push steps) for F2, C2, S
            for contact in ("F2", "C2", "S"):
                r_u7 = s1.run_u7_arm(
                    self.engine, contact=contact, cells=8, out=root / f"u7_{contact}",
                    s_max_over_d=0.5, n_load_override=6, n_push_override=4, kind="SMOKE",
                )
                self.assertEqual(r_u7["status"], "COMPLETE")
                self.assertEqual(r_u7["steps_done"], 10)
                self.assertTrue((root / f"u7_{contact}" / "receipt.json").is_file())
                self.assertTrue(math.isfinite(r_u7["monitors"]["max_abs_momentum_residual"]))

            # 3) Short U8 dense bilateral smoke (12 cells, S, 4 load steps)
            r_u8 = s1.run_u8_dense_arm(
                self.engine, contact="S", cells=12, out=root / "u8_s12", n_load_override=4, kind="SMOKE"
            )
            self.assertEqual(r_u8["status"], "COMPLETE")
            self.assertEqual(r_u8["plate_rule"], "bilateral_overwrite")
            self.assertEqual(r_u8["steps_done"], 4)


if __name__ == "__main__":
    unittest.main()
