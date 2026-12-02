"""Local CPU unit tests for 3D MPM Stage 4 Phase 0 host helpers (no Taichi/GPU required).

DEVELOPMENT_DATA_ONLY. Runs in < 2 seconds locally.
"""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_3d_stage4_dev as s3d  # noqa: E402


class TestSuyoung3DStage4Phase0(unittest.TestCase):
    def test_u8_3d_scalar_drd07_counterexample_and_unload(self):
        # Faster downward node (-2) vs plate (-1): unilateral gives 0 impulse, bilateral gives -1!
        v_u, j_u = s3d.u8_top_plate_rule_scalar(-2.0, -1.0, mass=1.0, bilateral=False)
        v_b, j_b = s3d.u8_top_plate_rule_scalar(-2.0, -1.0, mass=1.0, bilateral=True)
        self.assertAlmostEqual(v_u, -2.0, places=14)
        self.assertAlmostEqual(j_u, 0.0, places=14)
        self.assertAlmostEqual(v_b, -1.0, places=14)
        self.assertAlmostEqual(j_b, -1.0, places=14)

        # Unloading upward (+1) on stationary node (0): unilateral 0 impulse, bilateral -1!
        v_ul_u, j_ul_u = s3d.u8_top_plate_rule_scalar(0.0, 1.0, mass=1.0, bilateral=False)
        v_ul_b, j_ul_b = s3d.u8_top_plate_rule_scalar(0.0, 1.0, mass=1.0, bilateral=True)
        self.assertAlmostEqual(v_ul_u, 0.0, places=14)
        self.assertAlmostEqual(j_ul_u, 0.0, places=14)
        self.assertAlmostEqual(v_ul_b, 1.0, places=14)
        self.assertAlmostEqual(j_ul_b, -1.0, places=14)

    def test_loose_3d_sphere_packing_deterministic_and_zero_overlap(self):
        p1 = s3d.generate_loose_3d_sphere_packing(12.0, 12.0, 8.0, d_se_um=1.0, target_phi=0.45, seed=101)
        p2 = s3d.generate_loose_3d_sphere_packing(12.0, 12.0, 8.0, d_se_um=1.0, target_phi=0.45, seed=101)
        self.assertEqual(p1["pack_sha256"], p2["pack_sha256"])
        self.assertEqual(p1["max_overlap"], 0.0)
        self.assertGreater(p1["n_spheres"], 500)
        self.assertGreater(p1["phi0"], 0.35)
        self.assertLessEqual(p1["phi0"], 0.55)
        # All spheres strictly within z in [r, lz - r]
        self.assertGreaterEqual(float(np.min(p1["centers_um"][:, 2] - p1["radii_um"])), 0.0)
        self.assertLessEqual(float(np.max(p1["centers_um"][:, 2] + p1["radii_um"])), 8.0)

    def test_graph_coloring_separates_all_close_neighbors(self):
        pk = s3d.generate_loose_3d_sphere_packing(10.0, 10.0, 8.0, d_se_um=1.0, target_phi=0.45, seed=7)
        colors, n_col, max_deg = s3d.color_spheres_k(pk["centers_um"], pk["radii_um"], 10.0, 10.0, cutoff_extra=0.3)
        self.assertEqual(len(colors), pk["n_spheres"])
        self.assertGreaterEqual(n_col, 1)
        self.assertLessEqual(n_col, max_deg + 1)
        # Brute-force check on small set: no two spheres within 1.3 um share a color!
        c = pk["centers_um"]
        for i in range(min(200, len(c))):
            dd = c - c[i]
            dd[:, 0] -= np.round(dd[:, 0] / 10.0) * 10.0
            dd[:, 1] -= np.round(dd[:, 1] / 10.0) * 10.0
            dist = np.linalg.norm(dd, axis=1)
            close = np.flatnonzero((dist > 0.0) & (dist <= 1.3 - 1e-9))
            for j in close:
                self.assertNotEqual(colors[i], colors[j])

    def test_cfl_and_vram_estimator_physical_order(self):
        c_soft = s3d.compute_cfl_dt_3d(1.53, 0.49, dx=1.0 / 200.0)
        c_real = s3d.compute_cfl_dt_3d(22.06, 0.36, dx=1.0 / 200.0)
        # Real DFT shear wave speed ~4x faster than softened SE; P-wave speeds similar (~K~25-26 GPa)
        self.assertGreater(c_real["c_s"] / c_soft["c_s"], 3.5)
        self.assertGreater(c_soft["dt"], 0.0)
        self.assertGreater(c_real["dt"], 0.0)
        est = s3d.estimate_vram_bytes(200, 200, 126, 2_000_000, n_fields=1, fp_bytes=4)
        self.assertLess(est["total_est_gb"], 2.0)

    def test_quasistatic_v_wall_caps_both_cp_and_cs(self):
        for e_gpa, nu in ((1.53, 0.49), (22.06, 0.36)):
            cfl = s3d.compute_cfl_dt_3d(e_gpa, nu, dx=1.0 / 200.0)
            vw = s3d.compute_quasistatic_v_wall(cfl["c_p"], cfl["c_s"], platen_mach=0.01, max_v_over_cs=0.04)
            self.assertLessEqual(vw["v_over_cp"], 0.01 + 1e-12)
            self.assertLessEqual(vw["v_over_cs"], 0.04 + 1e-12)
            self.assertGreater(vw["v_wall"], 0.0)

    def test_floor_padding_clears_unilateral_floor_and_preserves_mass(self):
        pk = s3d.generate_loose_3d_sphere_packing(8.0, 8.0, 6.0, d_se_um=1.0, target_phi=0.45, seed=11)
        pts0, pv0, _, m0 = s3d.seed_3d_spheres_points(pk["centers_um"], pk["radii_um"], 8.0, 8.0, 6.0, 8, z_floor_pad_dx=0.0)
        pts1, pv1, _, m1 = s3d.seed_3d_spheres_points(pk["centers_um"], pk["radii_um"], 8.0, 8.0, 6.0, 8, z_floor_pad_dx=1.5)
        self.assertEqual(len(pts0), len(pts1))
        self.assertEqual(m0, m1)
        self.assertAlmostEqual(float(pv0), float(pv1), places=12)
        dx = 1.0 / (8.0 * 8.0)
        self.assertGreaterEqual(float(np.min(pts1[:, 2])), 1.5 * dx - 1e-6)

    def test_real_load_u4_verdict_rejects_vacuous_zero_load(self):
        vac = s3d.evaluate_real_load_u4_verdict(False, 0.0, 0.30, 0, 0, 0.0)
        self.assertFalse(vac["u4_real_load_verified"])
        neg = s3d.evaluate_real_load_u4_verdict(True, 0.32, 0.30, 1, 0, -0.01)
        self.assertFalse(neg["u4_real_load_verified"])
        nan = s3d.evaluate_real_load_u4_verdict(True, 0.32, 0.30, 0, 1, 0.0)
        self.assertFalse(nan["u4_real_load_verified"])
        ok = s3d.evaluate_real_load_u4_verdict(True, 0.315, 0.30, 0, 0, 0.0)
        self.assertTrue(ok["u4_real_load_verified"])


if __name__ == "__main__":
    unittest.main()
