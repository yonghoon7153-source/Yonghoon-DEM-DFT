"""Test-first unit & wiring checks for Slim Plan A Step A-2 (Stage 3b moving rigid AM + SE + U7(a)).

DEVELOPMENT_DATA_ONLY. All MPM-DEM runs inside this test suite are tiny
truncated checks (< 15 s total); no full physics arm is executed here.
"""
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_planA_step2_driver as s2  # noqa: E402


class TestStepA2UnitAndWiring(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = s2.load_engine(REPO)

    def test_pinned_sources_unchanged(self):
        self.engine.verify()
        self.assertEqual(len(self.engine.source_record()), 7)

    def test_loose_polydisperse_packing_exact_phi0_kappa_zero_overlap(self):
        for kappa in (1.0, 0.20):
            pack = s2.generate_loose_polydisperse_packing(
                n_disks=64, kappa_target=kappa, phi0_target=0.70, seed=101
            )
            pack2 = s2.generate_loose_polydisperse_packing(
                n_disks=64, kappa_target=kappa, phi0_target=0.70, seed=101
            )
            np.testing.assert_array_equal(pack["centers"], pack2["centers"])
            np.testing.assert_array_equal(pack["radii"], pack2["radii"])
            np.testing.assert_array_equal(pack["is_rigid"], pack2["is_rigid"])

            centers = pack["centers"]
            radii = pack["radii"]
            is_rigid = pack["is_rigid"]
            lo, w = pack["lo"], pack["width"]
            # Exact Phi0 = 0.700
            area_tot = float(np.sum(np.pi * radii**2))
            phi0 = area_tot / (w * w)
            self.assertAlmostEqual(phi0, 0.70, places=4)
            # Soft area fraction kappa within 0.03 of target
            area_soft = float(np.sum(np.pi * radii[~is_rigid]**2))
            self.assertAlmostEqual(area_soft / area_tot, kappa, delta=0.03)
            # Radii ratio in [0.8, 1.2]
            r_mean = pack["r_mean"]
            self.assertGreaterEqual(float(radii.min()) / r_mean, 0.8 - 1e-9)
            self.assertLessEqual(float(radii.max()) / r_mean, 1.2 + 1e-9)
            # Zero wall penetration
            self.assertGreaterEqual(float(np.min(centers[:, 0] - radii)), lo - 1e-12)
            self.assertLessEqual(float(np.max(centers[:, 0] + radii)), lo + w + 1e-12)
            self.assertGreaterEqual(float(np.min(centers[:, 1] - radii)), lo - 1e-12)
            self.assertLessEqual(float(np.max(centers[:, 1] + radii)), lo + w + 1e-12)
            # Zero disk-disk overlap
            diff = centers[:, None, :] - centers[None, :, :]
            dist = np.linalg.norm(diff, axis=2)
            rsum = radii[:, None] + radii[None, :]
            np.fill_diagonal(dist, 1e9)
            max_ov = float(np.max(rsum - dist))
            self.assertLessEqual(max_ov, 1e-11)
            self.assertEqual(pack["max_overlap"], 0.0)

    def test_rigid_se_a_prime_0_exact_conservation_and_unilateral(self):
        # Single rigid disk at (0.5, 0.5), R=0.05, M=2.0, I=0.5*M*R^2
        R = 0.05
        M = 2.0
        I = 0.5 * M * R * R
        rigid = s2.RigidBodies(
            x=np.array([[0.50, 0.50]]),
            v=np.array([[0.0, 0.0]]),
            theta=np.array([0.0]),
            omega=np.array([0.0]),
            radius=np.array([R]),
            mass=np.array([M]),
            inertia=np.array([I]),
        )
        # Node 0: touching right surface (+x) approaching obliquely (-1, +2)
        # Node 1: touching top surface (+y) separating (+y = +1.5) -> must get ZERO impulse!
        xy = np.array([[0.50 + R, 0.50], [0.50, 0.50 + R]])
        mass = np.array([0.5, 0.5])
        gv0 = np.array([[-1.0, 2.0], [0.0, 1.5]])
        gv = gv0.copy()

        def lin_mom(g, rb):
            return np.sum(mass[:, None] * g, axis=0) + np.sum(rb.mass[:, None] * rb.v, axis=0)

        def ang_mom(g, rb):
            l_se = float(np.sum(mass * (xy[:, 0] * g[:, 1] - xy[:, 1] * g[:, 0])))
            l_rb = float(np.sum(rb.mass * (rb.x[:, 0] * rb.v[:, 1] - rb.x[:, 1] * rb.v[:, 0]) + rb.inertia * rb.omega))
            return l_se + l_rb

        def ke(g, rb):
            k_se = 0.5 * float(np.sum(mass[:, None] * g**2))
            k_rb = 0.5 * float(np.sum(rb.mass[:, None] * rb.v**2) + np.sum(rb.inertia * rb.omega**2))
            return k_se + k_rb

        p0, l0, k0 = lin_mom(gv, rigid), ang_mom(gv, rigid), ke(gv, rigid)
        stats = s2.project_rigid_se_contacts(
            xy, mass, gv, rigid, dt=0.001, grid=120, mu=0.5, bilateral=False
        )
        # Separating node 1 untouched!
        np.testing.assert_allclose(gv[1], gv0[1], atol=1e-14)
        # Exact linear & angular momentum conservation
        np.testing.assert_allclose(lin_mom(gv, rigid), p0, atol=1e-13)
        self.assertAlmostEqual(ang_mom(gv, rigid), l0, places=13)
        # KE strictly non-increasing
        self.assertLessEqual(ke(gv, rigid), k0 + 1e-13)
        # Rigid disk receives positive normal push (-x) and spin torque from +y oblique friction
        self.assertLess(rigid.v[0, 0], 0.0)
        self.assertNotEqual(rigid.omega[0], 0.0)
        self.assertGreater(stats["jn_sum"], 0.0)
        self.assertAlmostEqual(stats["coulomb_excess"], 0.0, places=13)

        # Now test bilateral negative control on purely separating node -> tensile jn < 0!
        rigid_bi = s2.RigidBodies(
            x=np.array([[0.50, 0.50]]), v=np.array([[0.0, 0.0]]),
            theta=np.array([0.0]), omega=np.array([0.0]),
            radius=np.array([R]), mass=np.array([M]), inertia=np.array([I]),
        )
        xy_sep = np.array([[0.50, 0.50 + R]])
        m_sep = np.array([1.0])
        gv_sep = np.array([[0.0, 1.5]])
        stats_bi = s2.project_rigid_se_contacts(
            xy_sep, m_sep, gv_sep, rigid_bi, dt=0.001, grid=120, mu=0.5, bilateral=True,
            bonded_rigid_ids={0},
        )
        self.assertLess(stats_bi["jn_sum"], -0.5)
        self.assertGreater(rigid_bi.v[0, 1], 0.0)

    def test_rigid_rigid_dem_conservation_and_unilateral(self):
        R = 0.05
        M = 1.5
        I = 0.5 * M * R * R
        rb = s2.RigidBodies(
            x=np.array([[0.40, 0.50], [0.40 + 2 * R, 0.50]]),
            v=np.array([[1.0, 0.6], [-0.5, -0.4]]),
            theta=np.array([0.0, 0.0]),
            omega=np.array([0.0, 0.0]),
            radius=np.array([R, R]),
            mass=np.array([M, M]),
            inertia=np.array([I, I]),
        )
        p0 = np.sum(rb.mass[:, None] * rb.v, axis=0)
        l0 = float(np.sum(rb.mass * (rb.x[:, 0] * rb.v[:, 1] - rb.x[:, 1] * rb.v[:, 0]) + rb.inertia * rb.omega))
        k0 = 0.5 * float(np.sum(rb.mass[:, None] * rb.v**2) + np.sum(rb.inertia * rb.omega**2))

        s2.project_rigid_rigid_and_walls(
            rb, dt=0.001, lo=0.15, width=0.70, lid=0.85, wall_speed=0.0, mu=0.5
        )
        p1 = np.sum(rb.mass[:, None] * rb.v, axis=0)
        l1 = float(np.sum(rb.mass * (rb.x[:, 0] * rb.v[:, 1] - rb.x[:, 1] * rb.v[:, 0]) + rb.inertia * rb.omega))
        k1 = 0.5 * float(np.sum(rb.mass[:, None] * rb.v**2) + np.sum(rb.inertia * rb.omega**2))
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        self.assertAlmostEqual(l1, l0, places=13)
        self.assertLessEqual(k1, k0 + 1e-13)
        # Relative normal velocity no longer closing
        self.assertLessEqual(rb.v[0, 0] - rb.v[1, 0], 1e-12)
        # Oblique collision induces spin
        self.assertNotEqual(rb.omega[0], 0.0)
        self.assertNotEqual(rb.omega[1], 0.0)

    def test_rigid_dem_spring_exact_conservation_and_unilateral(self):
        R = 0.05
        M = 1.5
        I = 0.5 * M * R * R
        # Overlapping oblique pair -> exact linear & angular momentum conservation + spin!
        rb = s2.RigidBodies(
            x=np.array([[0.40, 0.50], [0.40 + 2 * R - 0.002, 0.50]]),
            v=np.array([[0.4, 0.3], [-0.2, -0.5]]),
            theta=np.array([0.0, 0.0]),
            omega=np.array([0.0, 0.0]),
            radius=np.array([R, R]),
            mass=np.array([M, M]),
            inertia=np.array([I, I]),
        )
        p0 = np.sum(rb.mass[:, None] * rb.v, axis=0)
        l0 = float(np.sum(rb.mass * (rb.x[:, 0] * rb.v[:, 1] - rb.x[:, 1] * rb.v[:, 0]) + rb.inertia * rb.omega))
        jb, jt = s2.apply_rigid_dem_forces(rb, dt=0.0005, lo=0.15, width=0.70, lid=0.85, wall_speed=0.0, mu=0.5, k_n=50.0)
        self.assertEqual(jb, 0.0)
        self.assertEqual(jt, 0.0)
        p1 = np.sum(rb.mass[:, None] * rb.v, axis=0)
        l1 = float(np.sum(rb.mass * (rb.x[:, 0] * rb.v[:, 1] - rb.x[:, 1] * rb.v[:, 0]) + rb.inertia * rb.omega))
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        self.assertAlmostEqual(l1, l0, places=13)
        self.assertNotEqual(rb.omega[0], 0.0)
        self.assertNotEqual(rb.omega[1], 0.0)
        # Separating disks with zero overlap -> zero force!
        rb_sep = s2.RigidBodies(
            x=np.array([[0.40, 0.50], [0.40 + 2 * R + 0.005, 0.50]]),
            v=np.array([[-1.0, 0.0], [1.0, 0.0]]),
            theta=np.array([0.0, 0.0]), omega=np.array([0.0, 0.0]),
            radius=np.array([R, R]), mass=np.array([M, M]), inertia=np.array([I, I]),
        )
        v_before = rb_sep.v.copy()
        s2.apply_rigid_dem_forces(rb_sep, dt=0.0005, lo=0.15, width=0.70, lid=0.85, wall_speed=0.0, mu=0.5, k_n=50.0)
        np.testing.assert_allclose(rb_sep.v, v_before, atol=1e-15)

    def test_rigid_wall_unilateral_and_u8_for_am(self):
        R = 0.05
        M = 2.0
        I = 0.5 * M * R * R
        # Disk touching top lid (y + R == lid), moving downward FASTER than top plate (vy = -2 < -1) -> zero impulse!
        rb_fast = s2.RigidBodies(
            x=np.array([[0.50, 0.85 - R]]), v=np.array([[0.0, -2.0]]),
            theta=np.array([0.0]), omega=np.array([0.0]),
            radius=np.array([R]), mass=np.array([M]), inertia=np.array([I]),
        )
        j_bot, j_top = s2.project_rigid_rigid_and_walls(
            rb_fast, dt=0.001, lo=0.15, width=0.70, lid=0.85, wall_speed=1.0, mu=0.5
        )
        self.assertAlmostEqual(rb_fast.v[0, 1], -2.0, places=14)
        self.assertAlmostEqual(j_top, 0.0, places=14)
        self.assertAlmostEqual(j_bot, 0.0, places=14)

        # Disk touching bottom floor moving downward (vy = -1.5) -> upward impulse +3.0!
        rb_bot = s2.RigidBodies(
            x=np.array([[0.50, 0.15 + R]]), v=np.array([[0.0, -1.5]]),
            theta=np.array([0.0]), omega=np.array([0.0]),
            radius=np.array([R]), mass=np.array([M]), inertia=np.array([I]),
        )
        j_bot2, j_top2 = s2.project_rigid_rigid_and_walls(
            rb_bot, dt=0.001, lo=0.15, width=0.70, lid=0.85, wall_speed=0.0, mu=0.5
        )
        self.assertAlmostEqual(rb_bot.v[0, 1], 0.0, places=14)
        self.assertAlmostEqual(j_bot2, 3.0, places=14)
        self.assertAlmostEqual(j_top2, 0.0, places=14)

    def test_o10_nonaffine_zero_on_affine_and_positive_on_shift(self):
        c0 = np.array([[0.3, 0.25], [0.6, 0.45], [0.4, 0.70]])
        lo, h0, h1 = 0.15, 0.70, 0.56
        c_aff = c0.copy()
        c_aff[:, 1] = lo + (c0[:, 1] - lo) * (h1 / h0)
        self.assertAlmostEqual(s2.compute_o10_nonaffine_rms(c0, c_aff, lo, h0, h1, d0=0.05), 0.0, places=14)
        c_pert = c_aff.copy()
        c_pert[:, 0] += 0.005  # 0.1 d0 horizontal non-affine shift
        self.assertAlmostEqual(s2.compute_o10_nonaffine_rms(c0, c_pert, lo, h0, h1, d0=0.05), 0.1, places=14)

    def test_3b_kappa02_decision_codes(self):
        self.assertEqual(s2.classify_3b_delta_phi(0.005), "SLIM_3B_A_SUFFICIENT")
        self.assertEqual(s2.classify_3b_delta_phi(-0.008), "SLIM_3B_A_SUFFICIENT")
        self.assertEqual(s2.classify_3b_delta_phi(0.025), "SLIM_3B_A_INSUFFICIENT")
        self.assertEqual(s2.classify_3b_delta_phi(0.015), "SLIM_3B_A_INTERMEDIATE")

    def test_u7a_trace_and_evaluator_guards(self):
        hdr = "step,phase,push_disp,f_am_se_n_MPa\n"
        # Sustained negative tension must NOT trigger false release (abs suffix-max!)
        ten_csv = (hdr + "1,PUSH,0.01,-0.08\n2,PUSH,0.02,-0.10\n").encode("ascii")
        info_ten = s2._inspect_u7a_trace_bytes(ten_csv, expected_n_push=2, expected_n_load=0)
        self.assertTrue(info_ten["valid"])
        self.assertIsNone(info_ten["s_rel"])
        # NaN in PUSH -> valid=False
        nan_csv = (hdr + "1,PUSH,0.01,0.010\n2,PUSH,0.02,nan\n").encode("ascii")
        info_nan = s2._inspect_u7a_trace_bytes(nan_csv, expected_n_push=2, expected_n_load=0)
        self.assertFalse(info_nan["valid"])
        self.assertEqual(info_nan["reason"], "non_finite_push_value")
        # Truncated 1-row PUSH when 10 expected -> valid=False
        trunc_csv = (hdr + "1,PUSH,0.02,0.001\n").encode("ascii")
        self.assertFalse(s2._inspect_u7a_trace_bytes(trunc_csv, expected_n_push=10, expected_n_load=0)["valid"])
        # Valid release
        ok_csv = (hdr + "1,PUSH,0.01,0.05\n2,PUSH,0.02,0.004\n3,PUSH,0.03,0.000\n").encode("ascii")
        info_ok = s2._inspect_u7a_trace_bytes(ok_csv, expected_n_push=3, expected_n_load=0)
        self.assertTrue(info_ok["valid"])
        self.assertAlmostEqual(info_ok["s_rel"], 0.02, places=12)

        def arm(min_fn, s_rel, exc=0.0, verified=True):
            d = dict(status="COMPLETE", min_f_am_se_n_MPa=min_fn, max_tension_MPa=max(0.0, -min_fn),
                     max_coulomb_excess_MPa=exc, s_rel=s_rel)
            if verified:
                d.update(u7a_trace_valid=True, n_load=10, n_push=10, steps_done=20)
            return d

        ev_pass = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, 0.0195), ("A_PRIME_0", 16): arm(0.0, 0.0197),
            ("BILATERAL_AM", 12): arm(-0.08, None, 0.40), ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30),
        })
        self.assertEqual(ev_pass["decision"], "U7A_PASS")
        self.assertEqual(ev_pass["label"], "DEVELOPMENT_DATA_ONLY")
        self.assertFalse(ev_pass["physics_result"])

        # Legacy unverified scalar-only dict -> TECHNICAL_INCOMPLETE
        ev_leg = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, 0.0195, verified=False), ("A_PRIME_0", 16): arm(0.0, 0.0197, verified=False),
            ("BILATERAL_AM", 12): arm(-0.08, None, 0.40, verified=False), ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30, verified=False),
        })
        self.assertEqual(ev_leg["decision"], "TECHNICAL_INCOMPLETE")

        # NaN s_rel or invalid trace -> TECHNICAL_INCOMPLETE
        ev_nan = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, float("nan")), ("A_PRIME_0", 16): arm(0.0, 0.0197),
            ("BILATERAL_AM", 12): arm(-0.08, None, 0.40), ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30),
        })
        self.assertEqual(ev_nan["decision"], "TECHNICAL_INCOMPLETE")

        ev_bad_tr = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, 0.0195), ("A_PRIME_0", 16): arm(0.0, 0.0197),
            ("BILATERAL_AM", 12): dict(arm(-0.08, None, 0.40, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=nan_csv),
            ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30),
        })
        self.assertEqual(ev_bad_tr["decision"], "TECHNICAL_INCOMPLETE")

        # SU13-G01: missing step column or tampered force cell (-1.0 MPa) -> TECHNICAL_INCOMPLETE
        no_step = ("idx,phase,push_disp,f_am_se_n_MPa\n1,PUSH,0.01,0.05\n2,PUSH,0.0197,0.001\n").encode("ascii")
        ev_nostep = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, 0.0195),
            ("A_PRIME_0", 16): dict(arm(0.0, 0.0197, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=no_step),
            ("BILATERAL_AM", 12): arm(-0.08, None, 0.40), ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30),
        })
        self.assertEqual(ev_nostep["decision"], "TECHNICAL_INCOMPLETE")

        tamper_fn = (hdr + "1,PUSH,0.01,-1.0\n2,PUSH,0.0197,0.001\n").encode("ascii")
        ev_tamp = s2.evaluate_u7a_results({
            ("A_PRIME_0", 12): arm(0.0, 0.0195),
            ("A_PRIME_0", 16): dict(arm(0.0, 0.0197, verified=False), n_load=0, n_push=2, steps_done=2, trace_bytes=tamper_fn),
            ("BILATERAL_AM", 12): arm(-0.08, None, 0.40), ("BILATERAL_AM", 16): arm(-0.06, 0.099, 0.30),
        })
        self.assertEqual(ev_tamp["decision"], "TECHNICAL_INCOMPLETE")

    def test_su13_04_cap_checked_before_target_and_su13_g02_cli_u7a_dispatch(self):
        # SU13-04: p_bot_smooth >= p_cap (0.50) must return CAP, not TARGET (0.40)
        self.assertEqual(s2.check_3b_load_stop(0.51, 0.40, 0.50), "CAP")
        self.assertEqual(s2.check_3b_load_stop(0.50, 0.25, 0.50), "CAP")
        self.assertEqual(s2.check_3b_load_stop(0.41, 0.40, 0.50), "TARGET")
        self.assertIsNone(s2.check_3b_load_stop(0.39, 0.40, 0.50))

        # SU13-G02: RUN_U7A CLI dispatches both A_PRIME_0 and BILATERAL_AM without argparse dest collision
        calls = []
        orig_load = s2.load_engine
        orig_run = s2.run_u7a_arm
        try:
            s2.load_engine = lambda _root: "STUB_ENGINE"
            def stub_run(_eng, mode, cells, out):
                calls.append((mode, cells, str(out)))
                return dict(status="COMPLETE", s_rel=0.02, min_f_am_se_n_MPa=0.0, max_coulomb_excess_MPa=0.0, elapsed_s=0.1)
            s2.run_u7a_arm = stub_run
            for m in ("A_PRIME_0", "BILATERAL_AM"):
                rc = s2.main(["RUN_U7A", "--mode", m, "--cells", "12", "--out", f"/tmp/u7a_{m}"])
                self.assertEqual(rc, 0)
        finally:
            s2.load_engine = orig_load
            s2.run_u7a_arm = orig_run
        self.assertEqual([c[0] for c in calls], ["A_PRIME_0", "BILATERAL_AM"])

    def test_end_to_end_smoke_u7a_and_3b_kappa1_and_kappa02(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            # 1) U7(a) rigid-plastic smoke (8 cells, 6 load + 4 push steps)
            for mode in ("A_PRIME_0", "BILATERAL_AM"):
                r = s2.run_u7a_arm(
                    self.engine, mode=mode, cells=8, out=root / f"u7a_{mode}",
                    n_load_override=6, n_push_override=4, kind="SMOKE",
                )
                self.assertEqual(r["status"], "COMPLETE")
                self.assertEqual(r["steps_done"], 10)
                self.assertTrue((root / f"u7a_{mode}" / "receipt.json").is_file())
                self.assertLess(r["monitors"]["max_abs_momentum_residual"], 1e-12)

            # 2) 3b kappa=1.0 smoke (16 disks, 8 cells/min-D, 5 steps, S & F)
            for contact in ("S", "F"):
                r1 = s2.run_3b_arm(
                    self.engine, kappa_target=1.0, contact=contact, mu=0.5,
                    cells_min_d=8, n_disks=16, seed=101, out=root / f"k1_{contact}",
                    max_steps_override=5, kind="SMOKE",
                )
                self.assertEqual(r1["status"], "COMPLETE")
                self.assertEqual(r1["steps_done"], 5)
                self.assertTrue((root / f"k1_{contact}" / "receipt.json").is_file())

            # 3) 3b kappa=0.20 smoke (16 disks, 8 cells/min-D, 5 steps, A & F)
            for contact in ("A", "F"):
                r2 = s2.run_3b_arm(
                    self.engine, kappa_target=0.20, contact=contact, mu=0.5,
                    cells_min_d=8, n_disks=16, seed=101, out=root / f"k02_{contact}",
                    max_steps_override=5, kind="SMOKE",
                )
                self.assertEqual(r2["status"], "COMPLETE")
                self.assertEqual(r2["steps_done"], 5)
                self.assertGreater(r2["n_am_disks"], 0)
                self.assertGreater(r2["n_se_disks"], 0)
                self.assertTrue((root / f"k02_{contact}" / "receipt.json").is_file())


if __name__ == "__main__":
    unittest.main()
