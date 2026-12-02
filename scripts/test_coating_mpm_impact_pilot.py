"""Test-first unit & wiring checks for 2D Coating MPM Impact & Pinch-Shear Mini-Pilot.

DEVELOPMENT_DATA_ONLY. Runs tiny truncated checks (< 5 s); no full arm executed here.
"""
import csv
import math
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import coating_mpm_impact_pilot as cmp  # noqa: E402


class TestCoatingMPMImpactPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = cmp.load_engine(REPO)

    def test_pinned_sources_unchanged(self):
        self.engine.verify()
        self.assertEqual(len(self.engine.source_record()), 7)

    def test_shape_pca_exact_circle_and_ellipse(self):
        pts, vols = cmp.seed_single_se_disk(np.array([0.5, 0.5]), 0.05, grid=160)
        sh = cmp.compute_shape_metrics(pts, vols, d_se=0.10)
        self.assertAlmostEqual(sh["aspect_ratio"], 1.0, delta=0.01)
        self.assertAlmostEqual(sh["d_minor"], 0.10, delta=0.002)
        # Stretch x by 2x, compress y by 0.5x -> exact AR = 4.0!
        pts_ell = pts.copy()
        pts_ell[:, 0] = 0.5 + 2.0 * (pts[:, 0] - 0.5)
        pts_ell[:, 1] = 0.5 + 0.5 * (pts[:, 1] - 0.5)
        sh_ell = cmp.compute_shape_metrics(pts_ell, vols, d_se=0.10)
        self.assertAlmostEqual(sh_ell["aspect_ratio"], 4.0, delta=0.05)
        self.assertAlmostEqual(sh_ell["flat_pct"], 50.0, delta=1.0)

    def test_a_prime_0_exact_momentum_energy_and_bilateral_control(self):
        r_am = 0.15
        m_am = 3.0
        i_am = 0.5 * m_am * r_am * r_am
        am = cmp.RigidDisk(
            x=np.array([0.50, 0.30]), v=np.array([0.0, 0.0]), theta=0.0, omega=0.0,
            radius=r_am, mass=m_am, inertia=i_am,
        )
        # Node 0 approaching top crown obliquely; Node 1 separating -> must remain untouched!
        xy = np.array([[0.50, 0.30 + r_am], [0.50 + r_am, 0.30]])
        mass = np.array([0.4, 0.4])
        gv0 = np.array([[1.2, -1.0], [1.5, 0.0]])
        gv = gv0.copy()

        p0 = np.sum(mass[:, None] * gv, axis=0) + am.mass * am.v
        l0 = float(np.sum(mass * (xy[:, 0] * gv[:, 1] - xy[:, 1] * gv[:, 0])))
        k0 = 0.5 * float(np.sum(mass[:, None] * gv**2))

        st = cmp.project_disk_se_contact(xy, mass, gv, am, dt=0.001, grid=120, mu=0.5, bilateral=False)
        np.testing.assert_allclose(gv[1], gv0[1], atol=1e-14)
        p1 = np.sum(mass[:, None] * gv, axis=0) + am.mass * am.v
        l1 = float(np.sum(mass * (xy[:, 0] * gv[:, 1] - xy[:, 1] * gv[:, 0]))) + float(
            am.mass * (am.x[0] * am.v[1] - am.x[1] * am.v[0]) + am.inertia * am.omega
        )
        k1 = 0.5 * float(np.sum(mass[:, None] * gv**2) + am.mass * np.sum(am.v**2) + am.inertia * am.omega**2)
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        self.assertAlmostEqual(l1, l0, places=13)
        self.assertLessEqual(k1, k0 + 1e-13)
        self.assertGreater(st["jn_sum"], 0.0)
        self.assertAlmostEqual(st["coulomb_excess"], 0.0, places=13)
        self.assertNotEqual(am.omega, 0.0)

        # Bilateral negative control on separating node produces tensile jn < 0
        am_b = cmp.RigidDisk(
            x=np.array([0.50, 0.30]), v=np.array([0.0, 0.0]), theta=0.0, omega=0.0,
            radius=r_am, mass=m_am, inertia=i_am,
        )
        gv_b = np.array([[0.0, 1.5]])
        st_b = cmp.project_disk_se_contact(
            np.array([[0.50, 0.30 + r_am]]), np.array([1.0]), gv_b, am_b,
            dt=0.001, grid=120, mu=0.5, bilateral=True, bonded=[True],
        )
        self.assertLess(st_b["jn_sum"], -0.5)

    def test_unilateral_top_blade_zero_tension_on_lift(self):
        xy = np.array([[0.50, 0.50]])
        mass = np.array([1.0])
        gv = np.array([[0.0, 0.0]])
        # Lifting blade upward (vy = +1.0) on stationary node -> zero impulse!
        jn, jt = cmp.project_top_blade_unilateral(xy, mass, gv, y_blade=0.50, vx_blade=0.0, vy_blade=1.0, dt=0.001, grid=120, mu=0.5)
        self.assertEqual(jn, 0.0)
        self.assertEqual(jt, 0.0)
        np.testing.assert_allclose(gv, [[0.0, 0.0]], atol=1e-15)
        # Pushing downward (vy = -1.0) + shearing (+x = 2.0) -> positive jn & positive frictional push!
        jn2, jt2 = cmp.project_top_blade_unilateral(xy, mass, gv, y_blade=0.50, vx_blade=2.0, vy_blade=-1.0, dt=0.001, grid=120, mu=0.5)
        self.assertAlmostEqual(jn2, 1.0, places=13)
        self.assertAlmostEqual(jt2, 0.5, places=13)
        self.assertAlmostEqual(gv[0, 1], -1.0, places=13)
        self.assertAlmostEqual(gv[0, 0], 0.5, places=13)

    def test_smoke_impact_and_pinch_shear_wiring(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r_imp = cmp.run_impact_arm(
                self.engine, "SMOKE_IMP", vn_over_cs=0.15, angle_deg=30.0, mu=0.5,
                bilateral=False, cells=8, out=root / "imp", n_steps_override=8,
            )
            self.assertEqual(r_imp["status"], "COMPLETE")
            self.assertLess(r_imp["monitors"]["max_lin_mom_res"], 1e-12)
            self.assertLess(r_imp["monitors"]["max_ang_mom_res"], 1e-12)
            self.assertGreaterEqual(r_imp["min_f_am_n_over_syD"], 0.0)
            self.assertIn("theta_cov_at_max_load_deg", r_imp)
            self.assertIn("theta_cov_whole_trace_max_deg", r_imp)
            self.assertLessEqual(r_imp["theta_cov_at_max_load_deg"], r_imp["theta_cov_whole_trace_max_deg"] + 1e-12)
            with (root / "imp" / "trace.csv").open("r", encoding="ascii") as f_csv:
                rows_imp = list(csv.DictReader(f_csv))
            i_pk_imp = max(range(len(rows_imp)), key=lambda i: float(rows_imp[i]["f_am_n_over_syD"]))
            i_arc_imp = max(range(len(rows_imp)), key=lambda i: float(rows_imp[i]["theta_cov_deg"]))
            self.assertEqual(r_imp["max_load_step"], int(rows_imp[i_pk_imp]["step"]))
            self.assertEqual(r_imp["max_arc_step"], int(rows_imp[i_arc_imp]["step"]))
            self.assertAlmostEqual(r_imp["theta_cov_at_max_load_deg"], float(rows_imp[i_pk_imp]["theta_cov_deg"]), places=12)
            self.assertAlmostEqual(r_imp["theta_cov_whole_trace_max_deg"], float(rows_imp[i_arc_imp]["theta_cov_deg"]), places=12)

            r_ps = cmp.run_pinch_shear_arm(
                self.engine, "SMOKE_PS", pinch_over_d=0.35, shear_over_d=0.60,
                mu=0.5, cells=8, out=root / "ps", n_steps_override=6,
            )
            self.assertEqual(r_ps["status"], "COMPLETE")
            self.assertGreaterEqual(r_ps["min_blade_n_over_sy"], 0.0)
            self.assertGreaterEqual(r_ps["min_am_n_over_sy"], 0.0)
            self.assertIn("theta_cov_at_max_load_deg", r_ps)
            self.assertIn("theta_cov_whole_trace_max_deg", r_ps)
            self.assertLessEqual(r_ps["theta_cov_at_max_load_deg"], r_ps["theta_cov_whole_trace_max_deg"] + 1e-12)
            with (root / "ps" / "trace.csv").open("r", encoding="ascii") as f_csv:
                rows_ps = list(csv.DictReader(f_csv))
            i_pk_ps = max(range(len(rows_ps)), key=lambda i: float(rows_ps[i]["p_blade_n_over_sy"]))
            i_arc_ps = max(range(len(rows_ps)), key=lambda i: float(rows_ps[i]["theta_cov_deg"]))
            self.assertEqual(r_ps["max_load_step"], int(rows_ps[i_pk_ps]["step"]))
            self.assertEqual(r_ps["max_arc_step"], int(rows_ps[i_arc_ps]["step"]))
            self.assertAlmostEqual(r_ps["theta_cov_at_max_load_deg"], float(rows_ps[i_pk_ps]["theta_cov_deg"]), places=12)
            self.assertAlmostEqual(r_ps["theta_cov_whole_trace_max_deg"], float(rows_ps[i_arc_ps]["theta_cov_deg"]), places=12)

    def test_axis_a_max_load_arc_strictly_distinct_from_whole_trace_max(self):
        """CT16-G02: verify Axis A distinguishes theta_cov@Pmax from whole-trace max arc."""
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            r = cmp.run_impact_arm(
                self.engine, "CT16_G02_AXIS_A", vn_over_cs=0.20, angle_deg=0.0, mu=0.5,
                bilateral=False, cells=6, out=root / "g02", n_steps_override=160,
            )
            with (root / "g02" / "trace.csv").open("r", encoding="ascii") as f_csv:
                rows = list(csv.DictReader(f_csv))
            i_pk = max(range(len(rows)), key=lambda i: float(rows[i]["f_am_n_over_syD"]))
            i_arc = max(range(len(rows)), key=lambda i: float(rows[i]["theta_cov_deg"]))
            self.assertNotEqual(i_pk, i_arc)
            self.assertLess(float(rows[i_pk]["theta_cov_deg"]), float(rows[i_arc]["theta_cov_deg"]) - 0.5)
            self.assertEqual(r["max_load_step"], int(rows[i_pk]["step"]))
            self.assertEqual(r["max_arc_step"], int(rows[i_arc]["step"]))
            self.assertAlmostEqual(r["theta_cov_at_max_load_deg"], float(rows[i_pk]["theta_cov_deg"]), places=12)
            self.assertAlmostEqual(r["theta_cov_whole_trace_max_deg"], float(rows[i_arc]["theta_cov_deg"]), places=12)
            self.assertLess(r["theta_cov_at_max_load_deg"], r["theta_cov_whole_trace_max_deg"] - 0.5)


if __name__ == "__main__":
    unittest.main()
