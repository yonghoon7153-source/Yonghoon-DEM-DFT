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

    def test_bspline_node_gradient_matches_finite_difference(self):
        inv_dx = 200.0
        dx = 1.0 / inv_dx
        eps = 1e-7 * dx
        for fx in (0.55, 0.73, 1.0, 1.28, 1.47):
            w = s3d.bspline_w_1d(fx)
            gw = s3d.bspline_grad_w_node_1d(fx, inv_dx)
            self.assertAlmostEqual(sum(w), 1.0, places=14)
            self.assertAlmostEqual(sum(gw), 0.0, places=10)
            # Moving node coordinate x_I -> x_I + eps changes s=(x_I - x_p)/dx by +eps*inv_dx,
            # which is equivalent to shifting fx = (x_p - base*dx)/dx by -eps*inv_dx.
            wp = s3d.bspline_w_1d(fx - eps * inv_dx)
            wm = s3d.bspline_w_1d(fx + eps * inv_dx)
            for idx in range(3):
                fd = (wp[idx] - wm[idx]) / (2.0 * eps)
                self.assertAlmostEqual(gw[idx], fd, places=6)

    def test_bspline_3d_two_spheres_normal_sign_points_a_to_b(self):
        centers = np.array([[1.5, 2.0, 2.0], [2.5, 2.0, 2.0]], dtype=np.float64)
        radii = np.array([0.5, 0.5], dtype=np.float64)
        pts, pvol, fids, _ = s3d.seed_3d_spheres_points(
            centers, radii, 4.0, 4.0, 4.0, cells_per_d=4, ppc_axis=2, colors=np.array([0, 1], dtype=np.int32)
        )
        gm, gg = s3d.p2g_mass_grad_numpy(pts, pvol, fids, n_fields=2, nx=16, ny=16, nz=16)
        ov = np.argwhere((gm[0] > 1e-12) & (gm[1] > 1e-12))
        self.assertGreater(len(ov), 0)
        nx_list = []
        mid_nx_list = []
        for i, j, k in ov:
            d01 = gg[1, i, j, k] / gm[1, i, j, k] - gg[0, i, j, k] / gm[0, i, j, k]
            n01 = d01 / np.linalg.norm(d01)
            nx_list.append(float(n01[0]))
            if i == 8:
                mid_nx_list.append(float(n01[0]))
            # Approaching (+1 vs -1) must arrest normal closing speed
            v_app, n_act = s3d.multifield_contact_node_3d(
                gm[:, i, j, k], np.array([[1.0, 0.0, 0.0], [-1.0, 0.0, 0.0]]), gg[:, i, j, k], mu=0.0
            )
            self.assertEqual(n_act, 2)
            self.assertLessEqual(float(np.dot(v_app[0] - v_app[1], n01)), 1e-13)
            # Separating (-1 vs +1) must yield exact zero impulse
            v_sep_in = np.array([[-1.0, 0.2, -0.1], [1.0, -0.3, 0.4]])
            v_sep, _ = s3d.multifield_contact_node_3d(gm[:, i, j, k], v_sep_in, gg[:, i, j, k], mu=0.5)
            np.testing.assert_allclose(v_sep, v_sep_in, atol=1e-15)
        self.assertGreater(len(mid_nx_list), 0)
        self.assertGreater(float(np.min(mid_nx_list)), 0.9999)
        self.assertGreater(float(np.mean(nx_list)), 0.85)
        self.assertGreater(float(np.min(nx_list)), 0.5)

    def test_multifield_contact_2body_approaching_frictionless(self):
        n = np.array([1.0, 2.0, -2.0]) / 3.0
        masses = np.array([2.5, 1.0, 0.0, 0.0])
        grads = np.zeros((4, 3))
        grads[0] = -masses[0] * n
        grads[1] = +masses[1] * n
        vels = np.zeros((4, 3))
        vels[0] = np.array([1.8, 0.6, -1.1])
        vels[1] = np.array([-0.4, -0.9, 0.7])
        self.assertGreater(float(np.dot(vels[0] - vels[1], n)), 0.0)
        v_new, n_act = s3d.multifield_contact_node_3d(masses, vels, grads, mu=0.0)
        self.assertEqual(n_act, 2)
        # Normal closing eliminated, tangential untouched
        self.assertAlmostEqual(float(np.dot(v_new[0] - v_new[1], n)), 0.0, places=13)
        for idx in (0, 1):
            vt_before = vels[idx] - np.dot(vels[idx], n) * n
            vt_after = v_new[idx] - np.dot(v_new[idx], n) * n
            np.testing.assert_allclose(vt_after, vt_before, atol=1e-13)
        # Exact linear momentum conservation & kinetic energy dissipation
        p0 = masses[0] * vels[0] + masses[1] * vels[1]
        p1 = masses[0] * v_new[0] + masses[1] * v_new[1]
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        ke0 = 0.5 * (masses[0] * np.dot(vels[0], vels[0]) + masses[1] * np.dot(vels[1], vels[1]))
        ke1 = 0.5 * (masses[0] * np.dot(v_new[0], v_new[0]) + masses[1] * np.dot(v_new[1], v_new[1]))
        self.assertLess(ke1, ke0)

    def test_multifield_contact_2body_separating_unilateral_nonstick(self):
        masses = np.array([1.5, 2.0])
        grads = np.array([[-1.5, 0.0, 0.0], [2.0, 0.0, 0.0]])  # n_01 = +x
        for v_in in (
            np.array([[-0.5, 1.0, -0.3], [0.8, -0.2, 0.5]]),   # separating (v_n < 0)
            np.array([[0.3, 2.0, 1.0], [0.3, -1.0, 0.0]]),     # pure grazing (v_n == 0)
        ):
            v_out, n_act = s3d.multifield_contact_node_3d(masses, v_in, grads, mu=0.8)
            self.assertEqual(n_act, 2)
            np.testing.assert_allclose(v_out, v_in, atol=1e-15)

    def test_multifield_contact_3d_coulomb_stick_and_slip(self):
        n = np.array([0.0, 0.0, 1.0])
        masses = np.array([1.2, 0.8])
        m_star = (1.2 * 0.8) / (1.2 + 0.8)
        grads = np.array([[0.0, 0.0, -1.2], [0.0, 0.0, 0.8]])  # n_01 = +z
        # Stick: v_n = 2.0, ||v_t|| = 0.5 <= mu * v_n = 1.0
        v_stick_in = np.array([[0.3, 0.4, 1.0], [0.0, 0.0, -1.0]])
        v_stick, _ = s3d.multifield_contact_node_3d(masses, v_stick_in, grads, mu=0.5)
        np.testing.assert_allclose(v_stick[0] - v_stick[1], np.zeros(3), atol=1e-13)
        np.testing.assert_allclose(
            masses[0] * v_stick[0] + masses[1] * v_stick[1],
            masses[0] * v_stick_in[0] + masses[1] * v_stick_in[1],
            atol=1e-13,
        )
        # Slip: v_n = 2.0, ||v_t|| = 2.0 > mu * v_n = 0.5 (mu=0.25)
        v_slip_in = np.array([[1.2, 1.6, 1.0], [0.0, 0.0, -1.0]])
        v_slip, _ = s3d.multifield_contact_node_3d(masses, v_slip_in, grads, mu=0.25)
        j_vec = masses[0] * (v_slip_in[0] - v_slip[0])
        j_n = float(np.dot(j_vec, n))
        j_t = j_vec - j_n * n
        self.assertAlmostEqual(j_n, m_star * 2.0, places=13)
        self.assertAlmostEqual(float(np.linalg.norm(j_t)), 0.25 * j_n, places=13)
        np.testing.assert_allclose(
            masses[0] * v_slip[0] + masses[1] * v_slip[1],
            masses[0] * v_slip_in[0] + masses[1] * v_slip_in[1],
            atol=1e-13,
        )
        ke0 = 0.5 * float(np.sum(masses * np.sum(v_slip_in ** 2, axis=1)))
        ke1 = 0.5 * float(np.sum(masses * np.sum(v_slip ** 2, axis=1)))
        self.assertLess(ke1, ke0)

    def test_multifield_contact_3body_momentum_and_energy_dissipation(self):
        masses = np.zeros(8)
        vels = np.zeros((8, 3))
        grads = np.zeros((8, 3))
        masses[0], masses[2], masses[5] = 1.5, 1.0, 2.0
        vels[0] = [1.2, 0.4, -0.2]
        vels[2] = [-0.5, 0.9, 0.3]
        vels[5] = [-0.3, -0.8, 0.1]
        grads[0] = [-1.5, -0.3, 0.0]
        grads[2] = [0.2, -1.0, 0.1]
        grads[5] = [1.8, 1.2, -0.2]
        v_new, n_act = s3d.multifield_contact_node_3d(masses, vels, grads, mu=0.25, max_sweeps=8)
        self.assertEqual(n_act, 3)
        p0 = np.sum(masses[:, None] * vels, axis=0)
        p1 = np.sum(masses[:, None] * v_new, axis=0)
        np.testing.assert_allclose(p1, p0, atol=1e-13)
        ke0 = 0.5 * float(np.sum(masses * np.sum(vels ** 2, axis=1)))
        ke1 = 0.5 * float(np.sum(masses * np.sum(v_new ** 2, axis=1)))
        self.assertLess(ke1, ke0)
        # Single active field must be exact no-op
        m_one = np.zeros(8); m_one[3] = 2.0
        v_one = np.zeros((8, 3)); v_one[3] = [0.7, -0.4, 0.9]
        v_one_out, n_one = s3d.multifield_contact_node_3d(m_one, v_one, grads, mu=0.25)
        self.assertEqual(n_one, 1)
        np.testing.assert_allclose(v_one_out, v_one, atol=1e-15)

    def test_auto_detachment_unload_logic_and_vram_grad(self):
        # Partial unload at 55.9 MPa never detaches; transient re-contact resets counter
        c = 0
        for p_val in (0.0559, 0.01, 5e-5, 5e-5, 2e-4):
            c, det = s3d.update_detach_counter(p_val, c, threshold_gpa=1e-4, req_frames=20)
            self.assertFalse(det)
        self.assertEqual(c, 0)
        for step in range(1, 21):
            c, det = s3d.update_detach_counter(0.0, c, threshold_gpa=1e-4, req_frames=20)
            self.assertEqual(det, step == 20)
        # Verdict fails closed if require_detach=True and detached=False
        v_fail = s3d.evaluate_real_load_u4_verdict(True, 0.31, 0.30, 0, 0, 0.0, require_detach=True, detached=False)
        self.assertFalse(v_fail["detach_ok"])
        self.assertFalse(v_fail["u4_real_load_verified"])
        v_pass = s3d.evaluate_real_load_u4_verdict(True, 0.31, 0.30, 0, 0, 0.0, require_detach=True, detached=True)
        self.assertTrue(v_pass["detach_ok"])
        self.assertTrue(v_pass["u4_real_load_verified"])
        # VRAM estimate with grid_grad for 25x25x15 and 25x25x30 at K=8 stays comfortably under 24 GB
        e15 = s3d.estimate_vram_bytes(200, 200, 130, 15_226_980, n_fields=8, has_grad=True)
        e30 = s3d.estimate_vram_bytes(200, 200, 250, 33_499_356, n_fields=8, has_grad=True)
        self.assertLess(e15["total_est_gb"], 4.0)
        self.assertLess(e30["total_est_gb"], 8.0)

    def test_periodic_seam_x0_positive_weights_and_contact(self):
        # Regression test for Xp in [0, 0.5): floor(Xp-0.5) MUST be -1 (never truncated to 0!),
        # keeping all B-spline weights >= 0, total mass exact, and normal pointing +x across x=0 seam.
        centers = np.array([[3.5, 2.0, 2.0], [0.5, 2.0, 2.0]], dtype=np.float64)
        radii = np.array([0.5, 0.5], dtype=np.float64)
        pts, pvol, fids, _ = s3d.seed_3d_spheres_points(
            centers, radii, 4.0, 4.0, 4.0, cells_per_d=4, ppc_axis=2, colors=np.array([0, 1], dtype=np.int32)
        )
        # Confirm test actually exercises particles inside 0 <= Xp < 0.5!
        self.assertGreater(int(np.sum((pts[:, 0] * 16.0) < 0.5)), 0)
        gm, gg = s3d.p2g_mass_grad_numpy(pts, pvol, fids, n_fields=2, nx=16, ny=16, nz=16)
        self.assertGreaterEqual(float(np.min(gm)), 0.0)
        self.assertAlmostEqual(float(np.sum(gm)), float(len(pts)) * float(pvol), places=10)
        m_cut = float(pvol) * 1e-4
        ov = np.argwhere((gm[0] > m_cut) & (gm[1] > m_cut))
        self.assertGreater(len(ov), 0)
        seam_nx = []
        for i, j, k in ov:
            d01 = gg[1, i, j, k] / gm[1, i, j, k] - gg[0, i, j, k] / gm[0, i, j, k]
            n01 = d01 / np.linalg.norm(d01)
            if i == 0:
                seam_nx.append(float(n01[0]))
            v_app, _ = s3d.multifield_contact_node_3d(
                gm[:, i, j, k], np.array([[1.0, 0.0, 0.0], [-1.0, 0.0, 0.0]]), gg[:, i, j, k], mu=0.0, m_cut=m_cut
            )
            self.assertLessEqual(float(np.dot(v_app[0] - v_app[1], n01)), 1e-13)
        self.assertGreater(len(seam_nx), 0)
        self.assertGreater(float(np.min(seam_nx)), 0.9999)
        # Verify GPU source has zero bare ti.cast(Xp - 0.5, ti.i32) truncation bugs left!
        src = (REPO / "scripts/suyoung_3d_stage4_dev.py").read_text(encoding="utf-8")
        self.assertNotIn("ti.cast(Xp - 0.5", src)

    def test_phase1b_affine_free_and_unload_rayleigh_damping(self):
        self.assertEqual(s3d.compute_rayleigh_damp_coeff(0.0, 5.0, 1.0, 1e-4), 0.0)
        c_dt = s3d.compute_rayleigh_damp_coeff(0.05, 5.0, 1.0, 1e-4)
        self.assertAlmostEqual(c_dt, 2.0 * 0.05 * (math.pi * 5.0 / 2.0) * 1e-4, places=15)
        # Pure affine compression velocity profile must incur ZERO drag under affine-free loading damping!
        z_floor, z_lid, v_plate = 0.01, 0.81, -0.05
        for z in (0.01, 0.21, 0.41, 0.61, 0.81):
            frac = (z - z_floor) / (z_lid - z_floor)
            v_aff = np.array([0.0, 0.0, v_plate * frac])
            v_out = s3d.apply_affine_free_damping_vec(v_aff, z, z_floor, z_lid, v_plate, c_m_dt_dev=0.25, is_unload=0)
            np.testing.assert_allclose(v_out, v_aff, atol=1e-15)
        # Non-affine perturbation is damped cleanly without shifting affine baseline
        v_pert = np.array([0.4, -0.3, v_plate * 0.5 + 0.2])
        v_d = s3d.apply_affine_free_damping_vec(v_pert, 0.41, z_floor, z_lid, v_plate, c_m_dt_dev=0.25, is_unload=0)
        self.assertAlmostEqual(v_d[0], 0.4 / 1.25, places=14)
        self.assertAlmostEqual(v_d[1], -0.3 / 1.25, places=14)
        self.assertAlmostEqual(v_d[2], v_plate * 0.5 + 0.2 / 1.25, places=14)
        # Unload isotropic damping scales all 3 components equally and strictly dissipates KE
        v_ul = s3d.apply_affine_free_damping_vec(np.array([0.3, -0.4, 0.5]), 0.41, z_floor, z_lid, +0.05, c_m_dt_all=0.10, is_unload=1)
        np.testing.assert_allclose(v_ul, np.array([0.3, -0.4, 0.5]) / 1.10, atol=1e-14)
        self.assertLess(float(np.dot(v_ul, v_ul)), float(np.dot([0.3, -0.4, 0.5], [0.3, -0.4, 0.5])))

    def test_r1_05_substep_recontact_pulse_and_incomplete_stabilization_rejected(self):
        # Codex R1-05 counterexample 1: 1 substep at 0.001 GPa (1 MPa) + 19 substeps at 0.0 GPa
        # Frame average is 0.00005 GPa (< 1e-4 threshold), but substep max is 0.001 GPa (> 1e-4)!
        st = dict(
            consec_zero=0, detached=False, extra_rem=0,
            recontact_after_detach=False, recontact_event_count=0,
            max_recontact_substep_gpa=0.0, detach_step=None, stabilization_complete=False,
        )
        for fr in range(1, 21):
            st = s3d.advance_unload_detach_state(
                0.0, 0.0, st["consec_zero"], st["detached"], st["extra_rem"],
                st["recontact_after_detach"], st["recontact_event_count"], st["max_recontact_substep_gpa"],
                threshold_gpa=1e-4, req_frames=20, extra_frames=25, steps_unload_done=fr * 20, detach_step=st["detach_step"],
            )
        self.assertTrue(st["detached"])
        self.assertEqual(st["extra_rem"], 25)
        self.assertFalse(st["stabilization_complete"])

        # Codex R1-05 counterexample 2: budget ends with 25 stabilization frames still remaining -> MUST FAIL U4!
        v_incomp = s3d.evaluate_real_load_u4_verdict(
            True, 0.31, 0.30, 0, 0, 0.0, require_detach=True,
            detached=st["stabilization_complete"], stabilization_complete=st["stabilization_complete"],
            recontact_after_detach=st["recontact_after_detach"],
        )
        self.assertFalse(v_incomp["u4_real_load_verified"])
        self.assertFalse(v_incomp["stabilization_complete"])

        # Now inject single-substep 1 MPa pulse (frame avg 0.00005 < 1e-4, max sub 0.001 > 1e-4)
        st_pulse = s3d.advance_unload_detach_state(
            0.00005, 0.001, st["consec_zero"], st["detached"], st["extra_rem"],
            st["recontact_after_detach"], st["recontact_event_count"], st["max_recontact_substep_gpa"],
            threshold_gpa=1e-4, req_frames=20, extra_frames=25, steps_unload_done=420, detach_step=st["detach_step"],
        )
        self.assertTrue(st_pulse["recontact_after_detach"])
        self.assertEqual(st_pulse["recontact_event_count"], 1)
        self.assertAlmostEqual(st_pulse["max_recontact_substep_gpa"], 0.001, places=9)
        self.assertFalse(st_pulse["detached"])
        self.assertFalse(st_pulse["stabilization_complete"])
        v_rec = s3d.evaluate_real_load_u4_verdict(
            True, 0.31, 0.30, 0, 0, 0.0, require_detach=True,
            detached=st_pulse["detached"], stabilization_complete=st_pulse["stabilization_complete"],
            recontact_after_detach=st_pulse["recontact_after_detach"],
        )
        self.assertFalse(v_rec["u4_real_load_verified"])

        # Clean stabilization across all 25 frames passes both stabilization_complete and U4!
        st_ok = dict(st)
        for k in range(25):
            st_ok = s3d.advance_unload_detach_state(
                0.0, 0.0, st_ok["consec_zero"], st_ok["detached"], st_ok["extra_rem"],
                st_ok["recontact_after_detach"], st_ok["recontact_event_count"], st_ok["max_recontact_substep_gpa"],
                threshold_gpa=1e-4, req_frames=20, extra_frames=25, steps_unload_done=400 + (k + 1) * 20, detach_step=st_ok["detach_step"],
            )
        self.assertTrue(st_ok["detached"])
        self.assertTrue(st_ok["stabilization_complete"])
        self.assertEqual(st_ok["extra_rem"], 0)
        v_ok = s3d.evaluate_real_load_u4_verdict(
            True, 0.31, 0.30, 0, 0, 0.0, require_detach=True,
            detached=st_ok["detached"], stabilization_complete=st_ok["stabilization_complete"],
            recontact_after_detach=st_ok["recontact_after_detach"],
        )
        self.assertTrue(v_ok["u4_real_load_verified"])

    def test_r1_05_stage4_exact_step_budget_899_rejected_900_accepted(self):
        """Codex R1A-R2 R1-05: 400 confirm + 500 stab steps with sub_n=20 MUST reject budget=899 and accept budget=900."""
        def _replay_stage4_unload(max_unload_steps, sub_n=20, detach_frames=20, detach_extra_steps=500):
            req_confirm = detach_frames * sub_n
            req_extra = detach_extra_steps
            steps_done = 0
            consec_zero = 0
            detached = False
            extra_rem = 0
            rec = False
            rec_cnt = 0
            max_rec = 0.0
            det_step = None
            stab_done = False
            while steps_done < max_unload_steps:
                n_sub_u = s3d.compute_next_unload_substep_count(
                    detached=detached,
                    consec_zero_steps=consec_zero,
                    extra_steps_rem=extra_rem,
                    rem_budget=max_unload_steps - steps_done,
                    sub_n=sub_n,
                    req_confirm_steps=req_confirm,
                )
                steps_done += n_sub_u
                st = s3d.advance_unload_detach_state(
                    0.0, 0.0, consec_zero, detached, extra_rem, rec, rec_cnt, max_rec,
                    threshold_gpa=1e-4, steps_unload_done=steps_done, detach_step=det_step,
                    step_inc=n_sub_u, req_units=req_confirm, extra_units=req_extra,
                )
                consec_zero = st["consec_zero"]
                detached = st["detached"]
                extra_rem = st["extra_rem"]
                det_step = st["detach_step"]
                rec = st["recontact_after_detach"]
                rec_cnt = st["recontact_event_count"]
                max_rec = st["max_recontact_substep_gpa"]
                stab_done = st["stabilization_complete"]
                if stab_done:
                    break
            if not stab_done:
                detached = False
            v = s3d.evaluate_real_load_u4_verdict(
                True, 0.31, 0.30, 0, 0, 0.0, require_detach=True,
                detached=detached, stabilization_complete=stab_done, recontact_after_detach=rec,
            )
            return steps_done, detached, stab_done, extra_rem, v["u4_real_load_verified"]

        s899, det899, stab899, rem899, u4_899 = _replay_stage4_unload(899)
        self.assertEqual(s899, 899)
        self.assertFalse(det899)
        self.assertFalse(stab899)
        self.assertEqual(rem899, 1)
        self.assertFalse(u4_899)

        s900, det900, stab900, rem900, u4_900 = _replay_stage4_unload(900)
        self.assertEqual(s900, 900)
        self.assertTrue(det900)
        self.assertTrue(stab900)
        self.assertEqual(rem900, 0)
        self.assertTrue(u4_900)


if __name__ == "__main__":
    unittest.main()
