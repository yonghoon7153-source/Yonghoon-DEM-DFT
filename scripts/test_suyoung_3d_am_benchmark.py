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
import suyoung_3d_r1_validators as r1v  # noqa: E402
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
        # Pure-NumPy matrix-free FV solver must agree with analytic slab and fail closed if non-converged
        se_grid = np.ones((nx, nx, nx), dtype=bool)
        se_grid[6:10, 6:10, 6:10] = False
        fv_obs = bm._solve_tau2_fv_numpy(se_grid)
        self.assertTrue(fv_obs["percolating"])
        self.assertTrue(fv_obs["converged"])
        self.assertGreater(fv_obs["sigma_rel"], 0.8)
        self.assertLess(fv_obs["sigma_rel"], 1.0)
        fv_full = bm._solve_tau2_fv_numpy(np.ones((nx, nx, nx), dtype=bool))
        self.assertTrue(fv_full["percolating"])
        self.assertTrue(fv_full["converged"])
        self.assertAlmostEqual(fv_full["sigma_rel"], 1.0, places=5)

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

    def test_r1_01_sphere_vs_oblate_spheroid_distinguished(self):
        # Codex R1-01 exact first test: equal-center, equal-volume sphere vs oblate spheroid + SE
        # Verifies restoration of ALL 3 observables: principal semi-axes, directional/total contact patch, & residual SE neck!
        lx_um = 16.0
        nx = 48  # dx = 1/3 um
        dx = 1.0 / nx
        # Matched ppc_axis=2 point grid (8 pts/voxel for both AM and SE, matching real MPM seeding)
        g_fine = (np.arange(nx * 2) + 0.5) * (dx * 0.5)
        ax, ay, az = np.meshgrid(g_fine, g_fine, g_fine, indexing="ij")
        cand = np.column_stack([ax.ravel(), ay.ravel(), az.ravel()])
        center = np.array([0.5, 0.5, 0.5])
        d_um = (cand - center) * lx_um

        # 1) Sphere R = 3.0 um (volume = 4/3 pi * 27)
        r_sph = 3.0
        m_sph = np.sum(d_um ** 2, axis=1) <= r_sph ** 2
        am_pts_sph = cand[m_sph]
        se_pts_sph = cand[~m_sph]
        # 2) Equal-volume oblate spheroid: a = b = 3.60 um, c = 27 / 3.6^2 = 2.08333 um
        a_ob, c_ob = 3.60, (r_sph ** 3) / (3.60 ** 2)
        m_ob = (d_um[:, 0] ** 2 + d_um[:, 1] ** 2) / (a_ob ** 2) + (d_um[:, 2] ** 2) / (c_ob ** 2) <= 1.0
        am_pts_ob = cand[m_ob]
        se_pts_ob = cand[~m_ob]

        res_sph = bm.compute_voxel_metrics_and_tau2(
            se_pts_sph, np.array([center]), np.array([r_sph / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
            downsample=1, am_pts_box=am_pts_sph, am_gids=np.zeros(len(am_pts_sph), dtype=np.int32),
        )
        res_ob = bm.compute_voxel_metrics_and_tau2(
            se_pts_ob, np.array([center]), np.array([r_sph / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
            downsample=1, am_pts_box=am_pts_ob, am_gids=np.zeros(len(am_pts_ob), dtype=np.int32),
        )
        self.assertEqual(res_sph["am_vox_source"], "deformed_mpm_points")
        self.assertEqual(res_ob["am_vox_source"], "deformed_mpm_points")
        self.assertTrue(res_sph["fv_converged"] and res_ob["fv_converged"])
        # 1) Principal semi-axes & aspect ratio clearly distinguish sphere vs oblate spheroid
        self.assertGreater(res_sph["deformed_am_shape"]["mean_aspect_ratio"], 0.98)
        self.assertLess(res_ob["deformed_am_shape"]["mean_aspect_ratio"], 0.60)
        self.assertAlmostEqual(res_ob["deformed_am_shape"]["mean_semi_axes_um"][0], a_ob, delta=0.10)
        self.assertAlmostEqual(res_ob["deformed_am_shape"]["mean_semi_axes_um"][2], c_ob, delta=0.10)
        # 2) Contact patch: total area increases AND z-normal face area jumps by > +35% (analytic: (3.6/3.0)^2 = +44%!)
        self.assertGreater(res_ob["a_real_um2"], res_sph["a_real_um2"] * 1.02)
        self.assertGreater(res_ob["am_se_face_dir_um2"][2], res_sph["am_se_face_dir_um2"][2] * 1.35)
        self.assertLess(res_ob["am_se_face_dir_um2"][0], res_sph["am_se_face_dir_um2"][0] * 0.90)
        # 3) Residual SE neck shrinks horizontally (0.890 -> 0.841) and Maxwell-Fricke excess tortuosity (tau2 - 1) jumps > 1.5x!
        self.assertLess(res_ob["min_se_z_slice_frac"], res_sph["min_se_z_slice_frac"] - 0.03)
        self.assertGreater(res_ob["tau2_bulk_fv"], res_sph["tau2_bulk_fv"] + 0.01)
        self.assertGreater(res_ob["tau2_bulk_fv"] - 1.0, 1.5 * (res_sph["tau2_bulk_fv"] - 1.0))

        # 4) Literally IDENTICAL SE point cloud (r_xy >= 3.50 um annulus, >sqrt(2)*dx gap from R=3.0 sphere):
        #    Sphere (R=3.0) has ZERO contact; equal-volume oblate (a=3.6) touches the identical SE annulus!
        r_xy = np.sqrt(d_um[:, 0] ** 2 + d_um[:, 1] ** 2)
        se_identical = cand[(r_xy >= 3.50) & (~m_ob)]
        res_id_sph = bm.compute_voxel_metrics_and_tau2(
            se_identical, np.array([center]), np.array([r_sph / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
            downsample=1, am_pts_box=am_pts_sph, am_gids=np.zeros(len(am_pts_sph), dtype=np.int32),
        )
        res_id_ob = bm.compute_voxel_metrics_and_tau2(
            se_identical, np.array([center]), np.array([r_sph / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
            downsample=1, am_pts_box=am_pts_ob, am_gids=np.zeros(len(am_pts_ob), dtype=np.int32),
        )
        self.assertEqual(res_id_sph["a_real_um2"], 0.0)
        self.assertGreater(res_id_ob["a_real_um2"], 10.0)

    def test_r1_02_6sphere_1pct_gap_lossy_vs_lossless_4slot_spill(self):
        # Codex R1-02 exact counterexample: 6 non-overlapping spheres at +-1.01*sqrt(2)*R along +-x,+-y,+-z
        r_um = 0.5
        d_off = 1.01 * math.sqrt(2.0) * r_um
        lx_um = 4.0
        centers = np.array([
            [2.0 + d_off, 2.0, 2.0], [2.0 - d_off, 2.0, 2.0],
            [2.0, 2.0 + d_off, 2.0], [2.0, 2.0 - d_off, 2.0],
            [2.0, 2.0, 2.0 + d_off], [2.0, 2.0, 2.0 - d_off],
        ], dtype=np.float64)
        radii = np.full(6, r_um, dtype=np.float64)
        self.assertEqual(s3d.verify_3d_zero_overlap(centers, radii, lx_um, lx_um), 0.0)
        for c_per_d in (4, 5, 6):
            nx = int(round(lx_um * c_per_d))
            pts, pvol, gids, _ = s3d.seed_3d_spheres_points(
                centers, radii, lx_um, lx_um, lx_um, cells_per_d=c_per_d, ppc_axis=2,
                colors=np.arange(6, dtype=np.int32), z_floor_pad_dx=0.0,
            )
            exact = r1v.p2g_exact_sorted_numpy(pts, pvol, gids, nx, nx, nx)
            # Confirm Codex finding: ALL 6 spheres hit center node (nx//2, nx//2, nx//2) > 1e-4 * pvol!
            mid = nx // 2
            mid_gids = [g for g in range(6) if exact.get((mid, mid, mid, g), 0.0) > 1e-4 * pvol]
            self.assertEqual(len(mid_gids), 6)
            # Naive 4-slot drop loses ~1/3 mass at center node!
            lossy = r1v.p2g_4slot_with_spill_numpy(pts, pvol, gids, nx, nx, nx, n_slots=4, drop_overflow=True)
            self.assertGreater(lossy["dropped_mass"], 0.0)
            # Lossless 4-slot + overflow spill matches exact sorted reduction to 1e-14 (0% mass loss)!
            lossless = r1v.p2g_4slot_with_spill_numpy(pts, pvol, gids, nx, nx, nx, n_slots=4, drop_overflow=False)
            self.assertEqual(lossless["dropped_mass"], 0.0)
            self.assertEqual(set(lossless["mass_map"].keys()), set(exact.keys()))
            max_diff = max(abs(lossless["mass_map"][k] - exact[k]) for k in exact)
            self.assertLess(max_diff, 1e-14)

    def test_r1_03_sid_contract_checkerboard_nonconverged_and_rgb_separation(self):
        # 1) Canonical step3_sigma sid contract (SE == 6, NOT 1!)
        nx = 8
        g = (np.arange(nx) + 0.5) / nx
        gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
        pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        res = bm.compute_voxel_metrics_and_tau2(
            pts, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, downsample=1, return_vox=True
        )
        self.assertEqual(res["sid_contract"]["se"], 6)
        self.assertTrue(np.all(res["_vox"] == bm.SID_SE))
        self.assertAlmostEqual(res["sigma_se_rel_fv"], 1.0, places=5)

        # 2) Codex checkerboard counterexample (2x2x8): full-res MUST be non-percolating (sigma_rel == 0.0)
        cb = np.zeros((2, 2, 8), dtype=bool)
        for i in range(2):
            for j in range(2):
                for k in range(8):
                    cb[i, j, k] = ((i + j + k) % 2 == 0)
        self.assertFalse(bm.check_6conn_percolation_z(cb))
        fv_cb = bm._solve_tau2_fv_numpy(cb)
        self.assertFalse(fv_cb["percolating"])
        self.assertEqual(fv_cb["sigma_rel"], 0.0)

        # 3) Codex non-converged maxiter=1 counterexample: MUST fail closed (converged=False, NEVER 1.5!)
        hom = np.ones((4, 4, 8), dtype=bool)
        fv_bad = bm._solve_tau2_fv_numpy(hom, maxiter=1)
        self.assertFalse(fv_bad["converged"])
        self.assertFalse(fv_bad["percolating"])
        self.assertEqual(fv_bad["sigma_rel"], 0.0)

        # 4) Same-geometry pure GB resistance separation: 2-grain series slab across z=3|4 (nz=8 -> 7 resistances)
        gids_2 = np.zeros((4, 4, 8), dtype=np.int32)
        gids_2[:, :, 4:] = 1
        fv_r0 = bm._solve_tau2_fv_numpy(hom, grain_ids=gids_2, r_gb=0.0)
        fv_r3 = bm._solve_tau2_fv_numpy(hom, grain_ids=gids_2, r_gb=3.0)
        self.assertTrue(fv_r0["converged"] and fv_r3["converged"])
        self.assertAlmostEqual(fv_r0["sigma_rel"], 1.0, places=5)
        # Exact analytical series conductance: 7 bulk resistances (1 each) + 1 GB resistance (+3) = 10 -> sigma_rel = 7/10 = 0.70!
        self.assertAlmostEqual(fv_r3["sigma_rel"], 7.0 / 10.0, places=5)

    def test_r1_04_areal_loading_budget_catches_infeasible_8mah(self):
        # Codex R1-04 exact arithmetic check: 180 um, phi0=0.45, 85 wt% AM -> 26.6436 mg/cm^2 (5.33 mAh/g @200)
        b = r1v.compute_areal_loading_budget(h0_um=180.0, phi0=0.45, w_am=0.85, c_sp_mah_g=200.0, target_qa_mah_cm2=8.0)
        self.assertAlmostEqual(b["m_am_mg_cm2"], 26.6436, delta=0.005)
        self.assertAlmostEqual(b["qa_mah_cm2"], 5.3287, delta=0.005)
        self.assertAlmostEqual(b["req_c_sp_for_target_mah_g"], 300.26, delta=0.1)
        self.assertFalse(b["physically_feasible_1li"])
        self.assertAlmostEqual(b["h0_req_um_at_phi0"], 270.23, delta=0.1)
        self.assertAlmostEqual(b["phi0_req_at_h0"], 0.67558, delta=0.0005)
        # Verify corrected 270.23 um height achieves exact 8.0 mAh/cm^2 at 200 mAh/g!
        b_ok = r1v.compute_areal_loading_budget(h0_um=270.23, phi0=0.45, w_am=0.85, c_sp_mah_g=200.0, target_qa_mah_cm2=8.0)
        self.assertTrue(b_ok["physically_feasible_1li"])
        self.assertAlmostEqual(b_ok["qa_mah_cm2"], 8.0, delta=0.01)

    def test_r1_06_penetrated_sliding_exact_angular_momentum_and_selection_gate(self):
        # Codex R1-06 exact counterexample: d=0.9, R=1.0, mu=0.25, beta_pos=0 -> MUST have Delta L_z == 0!
        x_a = np.array([0.0, 0.0, 0.0])
        x_n = np.array([0.9, 0.0, 0.0])
        v_n0 = np.array([-2.0, 1.0, 0.0])
        v_a0 = np.zeros(3)
        w_a0 = np.zeros(3)
        vn1, va1, wa1, jv, act = bm.rigid_am_se_node_contact_numpy(
            1.0, v_n0, x_n, 50.0, 20.0, x_a, v_a0, w_a0, 1.0, mu_c=0.25, dt=1e-3, beta_pos=0.0
        )
        self.assertTrue(act)
        l0 = np.cross(x_n - x_a, 1.0 * v_n0) + 20.0 * w_a0
        l1 = np.cross(x_n - x_a, 1.0 * vn1) + 20.0 * wa1
        np.testing.assert_allclose(l1, l0, atol=1e-13)
        ke0 = 0.5 * 1.0 * float(np.dot(v_n0, v_n0))
        ke1 = 0.5 * 1.0 * float(np.dot(vn1, vn1)) + 0.5 * 50.0 * float(np.dot(va1, va1)) + 0.5 * 20.0 * float(np.dot(wa1, wa1))
        self.assertLess(ke1, ke0)

        # Pairwise 3-way selection gate fails closed if oracle lacks deformed AM voxelization or gaps exceed threshold
        base_ok = dict(
            verdict=dict(u4_real_load_verified=True), recontact_after_detach=False,
            phi_at_target=0.680, f_am_top_at_target=0.770,
            voxel_load=dict(fv_converged=True, am_vox_source="deformed_mpm_points", a_real_over_a_am=0.100, tau2_bulk_fv=1.80),
        )
        cand_ok = dict(
            verdict=dict(u4_real_load_verified=True), recontact_after_detach=False,
            phi_at_target=0.685, f_am_top_at_target=0.790,
            voxel_load=dict(fv_converged=True, am_vox_source="analytical_rigid_spheres", a_real_over_a_am=0.115, tau2_bulk_fv=1.84),
        )
        self.assertTrue(bm.evaluate_3way_selection_verdict(cand_ok, base_ok)["model_selection_go"])
        bad_oracle = dict(base_ok, voxel_load=dict(base_ok["voxel_load"], am_vox_source="analytical_rigid_spheres"))
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, bad_oracle)["model_selection_go"])


if __name__ == "__main__":
    unittest.main()
