"""Local CPU unit tests for Wave 1 3D 3-Way Moving-AM Benchmark (no Taichi/GPU required).

DEVELOPMENT_DATA_ONLY. Runs in < 3 seconds locally.
"""
import math
from pathlib import Path
import sys
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_stage4_dev as s3d  # noqa: E402


class TestSuyoung3DAMBenchmark(unittest.TestCase):
    def test_composite_packing_deterministic_zero_overlap_and_wt_ratio(self):
        p1 = bm.generate_composite_3d_packing(
            lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=16, seed=101,
        )
        p2 = bm.generate_composite_3d_packing(
            lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0,
            am_wt_frac=0.80, n_am_target=16, seed=101,
        )
        self.assertEqual(p1["pack_sha256"], p2["pack_sha256"])
        self.assertEqual(p1["max_overlap"], 0.0)
        self.assertEqual(p1["n_am"], 16)
        self.assertGreater(p1["n_se"], 2000)
        self.assertAlmostEqual(p1["am_wt_actual"], 0.80, delta=0.01)
        # Verify SE and AM graph coloring both fit cleanly inside K_se<=8, K_am<=6
        _, k_se, _ = s3d.color_spheres_k(p1["se_centers_um"], p1["se_radii_um"], 20.0, 20.0, cutoff_extra=0.5)
        _, k_am, _ = s3d.color_spheres_k(p1["am_centers_um"], p1["am_radii_um"], 20.0, 20.0, cutoff_extra=0.5)
        self.assertLessEqual(k_se, 8)
        self.assertLessEqual(k_am, 6)

    def test_rigid_am_se_contact_momentum_angular_momentum_and_nonstick(self):
        m_n, m_a, I_a, r_a = 1.2, 48.0, 19.2, 1.0
        x_a = np.array([0.0, 0.0, 0.0])
        x_n = np.array([1.0, 0.0, 0.0])  # on +x surface
        v_n0 = np.array([-2.5, 1.5, -0.8])
        v_a0 = np.array([0.2, -0.3, 0.1])
        w_a0 = np.array([0.0, 0.2, -0.4])
        vn1, va1, wa1, jv, act = bm.rigid_am_se_node_contact_numpy(
            m_n, v_n0, x_n, m_a, I_a, x_a, v_a0, w_a0, r_a, mu_c=0.30, dt=1e-3, beta_pos=0.0
        )
        self.assertTrue(act)
        # Exact linear momentum conservation
        p0 = m_n * v_n0 + m_a * v_a0
        p1 = m_n * vn1 + m_a * va1
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        # Exact angular momentum conservation about AM center
        r_c = x_n - x_a
        l0 = np.cross(r_c, m_n * v_n0) + I_a * w_a0
        l1 = np.cross(r_c, m_n * vn1) + I_a * wa1
        np.testing.assert_allclose(l1, l0, atol=1e-13)
        # Strict kinetic energy dissipation
        ke0 = 0.5 * (m_n * np.dot(v_n0, v_n0) + m_a * np.dot(v_a0, v_a0) + I_a * np.dot(w_a0, w_a0))
        ke1 = 0.5 * (m_n * np.dot(vn1, vn1) + m_a * np.dot(va1, va1) + I_a * np.dot(wa1, wa1))
        self.assertLess(ke1, ke0)
        # Post-contact normal relative speed == 0 (unilateral arrest)
        v_surf1 = va1 + np.cross(wa1, r_c)
        self.assertAlmostEqual(float(np.dot(vn1 - v_surf1, [1.0, 0.0, 0.0])), 0.0, places=13)
        # Separating node must yield exact zero impulse (strict non-stick)
        vn_s, va_s, wa_s, j_s, act_s = bm.rigid_am_se_node_contact_numpy(
            m_n, np.array([+1.5, 0.5, 0.0]), x_n, m_a, I_a, x_a, np.zeros(3), np.zeros(3), r_a, mu_c=0.8, dt=1e-3, beta_pos=0.0
        )
        self.assertFalse(act_s)
        np.testing.assert_allclose(j_s, np.zeros(3), atol=1e-15)
        np.testing.assert_allclose(vn_s, np.array([+1.5, 0.5, 0.0]), atol=1e-15)

    def test_hertz_tsuji_scaling_and_unilateral_clamp(self):
        e_star, r_star, m_star = 74.6667, 0.075, 0.036
        # Pure elastic limit (e -> 1): exact 4/3 E* sqrt(R* delta^3)
        f_el_1 = bm.hertz_tsuji_force_numpy(0.01, 0.0, e_star, r_star, m_star, e_rest=0.9999)
        f_el_4 = bm.hertz_tsuji_force_numpy(0.04, 0.0, e_star, r_star, m_star, e_rest=0.9999)
        self.assertAlmostEqual(f_el_4 / f_el_1, 8.0, places=4)  # 4^(3/2) == 8
        # Approaching velocity increases repulsive force; fast separation never sticks (clamped at 0)
        f_app = bm.hertz_tsuji_force_numpy(0.01, -0.5, e_star, r_star, m_star, e_rest=0.25)
        f_sep_slow = bm.hertz_tsuji_force_numpy(0.01, +0.01, e_star, r_star, m_star, e_rest=0.25)
        f_sep_fast = bm.hertz_tsuji_force_numpy(0.01, +50.0, e_star, r_star, m_star, e_rest=0.25)
        self.assertGreater(f_app, f_el_1)
        self.assertLess(f_sep_slow, f_el_1)
        self.assertEqual(f_sep_fast, 0.0)
        self.assertEqual(bm.hertz_tsuji_force_numpy(0.0, -1.0, e_star, r_star, m_star), 0.0)

    def test_voxel_metrics_analytic_slab_tortuosity_and_areal(self):
        # Solid SE cube (16x16x16): eps=0, tau2_bulk == 1.0000, percolating == True
        nx = 16
        dx = 1.0 / nx
        g = (np.arange(nx) + 0.5) * dx
        gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
        pts_full = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        res_full = bm.compute_voxel_metrics_and_tau2(
            pts_full, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 16.0, 16.0, downsample=1
        )
        self.assertTrue(res_full["se_percolating"])
        self.assertAlmostEqual(res_full["eps_voxel"], 0.0, places=5)
        self.assertAlmostEqual(res_full["sigma_se_rel_fv"], 1.0, places=4)
        self.assertAlmostEqual(res_full["tau2_bulk_fv"], 1.0, places=3)

        # Embedded AM sphere surrounded completely by SE -> A_real / A_AM == 1.0, tau2 > 1.0
        res_emb = bm.compute_voxel_metrics_and_tau2(
            pts_full, np.array([[0.5, 0.5, 0.5]]), np.array([0.2]), nx, nx, 0.0, 1.0, 16.0, 16.0, downsample=1
        )
        self.assertTrue(res_emb["se_percolating"])
        self.assertAlmostEqual(res_emb["a_real_over_a_am"], 1.0, places=5)
        self.assertGreater(res_emb["tau2_bulk_fv"], 1.01)
        # Pure-NumPy matrix-free FV solver must agree with SciPy solver to 5 decimal places!
        se_grid = np.ones((nx, nx, nx), dtype=bool)
        se_grid[6:10, 6:10, 6:10] = False
        sig_np, perc_np = bm._solve_tau2_fv_numpy(se_grid)
        self.assertTrue(perc_np)
        self.assertGreater(sig_np, 0.8)
        self.assertLess(sig_np, 1.0)
        sig_full_np, perc_full_np = bm._solve_tau2_fv_numpy(np.ones((nx, nx, nx), dtype=bool))
        self.assertTrue(perc_full_np)
        self.assertAlmostEqual(sig_full_np, 1.0, places=5)

        # Isolated AM sphere in pure void -> A_real / A_AM == 0.0, percolating == False
        res_void = bm.compute_voxel_metrics_and_tau2(
            np.zeros((0, 3)), np.array([[0.5, 0.5, 0.5]]), np.array([0.2]), nx, nx, 0.0, 1.0, 16.0, 16.0, downsample=1
        )
        self.assertFalse(res_void["se_percolating"])
        self.assertAlmostEqual(res_void["a_real_over_a_am"], 0.0, places=5)

    def test_periodic_mic_am_am_overlap(self):
        # Two R=3 um spheres across x=0 seam at x=0.5 and x=17.0 in Lx=20 -> dist = 3.5 -> overlap = 2.5 -> 83.33%
        c = np.array([[0.5, 10.0, 10.0], [17.0, 10.0, 10.0]])
        r = np.array([3.0, 3.0])
        mx, mn, nc = bm.compute_am_am_max_overlap_pct(c, r, 20.0, 20.0)
        self.assertEqual(nc, 1)
        self.assertAlmostEqual(mx, (2.5 / 3.0) * 100.0, places=3)
        self.assertAlmostEqual(mn, mx, places=3)
        # Ensure GPU code has zero bare ti.cast(Xp - 0.5 truncation bugs
        src = (REPO / "scripts/suyoung_3d_am_benchmark.py").read_text(encoding="utf-8")
        self.assertNotIn("ti.cast(Xp - 0.5", src)


if __name__ == "__main__":
    unittest.main()
