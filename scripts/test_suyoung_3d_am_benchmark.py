"""Local CPU unit tests for Wave 1 3D 3-Way Moving-AM Benchmark (no Taichi/GPU required).

DEVELOPMENT_DATA_ONLY. Runs in < 3 seconds locally.
"""
import json
import math
from pathlib import Path
import sys
import tempfile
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
        self.assertEqual(res_emb["contact_area_role"], "diagnostic_only")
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

        # Pairwise 3-way selection gate fails closed on EVERY Codex R1-06 negative counterexample!
        def _make_valid_receipt(am_model="hard_rigid", platen_mach=0.01, phi=0.680, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.0020, hertz_e=0.25, beta_pos=0.15, damp_load=0.0, damp_ul=0.05, v_wall=None):
            vw = float(platen_mach) * 6.088976125 if v_wall is None else v_wall
            return dict(
                name=f"arm_{am_model}_{platen_mach}",
                am_model=am_model,
                pack_sha256="a" * 64,
                seed=101,
                box_um=[20.0, 20.0, 18.0],
                d_am_um=6.0,
                d_se_um=1.0,
                cells_per_d_se=6,
                grid=[120, 120, 120],
                dx_um=round(20.0 / 120.0, 5),
                grid_origin_shift_dx=[0.0, 0.0, 0.0],
                mu_se_se=0.0,
                mu_am_se=0.0,
                mu_am_am=0.25,
                hertz_e_rest=(float(hertz_e) if am_model == "hertz_rigid" else None),
                beta_pos=float(beta_pos),
                damp_load_dev_zeta=float(damp_load),
                damp_unload_zeta=float(damp_ul),
                target_gpa=0.30,
                platen_mach=platen_mach,
                v_wall=vw,
                t_hold_phys=t_hold,
                nonfinite_count=0,
                detached=True,
                detach_stabilization_complete=True,
                recontact_after_detach=False,
                ke_am_over_wext_target=0.0005,
                ke_se_over_wext_target=0.0004,
                phi_at_target=phi,
                f_am_top_at_target=fam,
                trace=[dict(phase="load_target", step=1000, z_lid_um=15.0000)],
                verdict=dict(u4_real_load_verified=True),
                voxel_load=dict(
                    fv_converged=True,
                    se_percolating=True,
                    downsample_used=1,
                    dx_um=round(1.0 / 6.0, 6),
                    vox_grid=[120, 120, 90],
                    tau_grid=[120, 120, 90],
                    contact_operator=bm.COMMON_CONTACT_OPERATOR_ID,
                    se_grain_ids_valid=True,
                    am_vox_source=("deformed_mpm_points" if am_model == "full_mpm" else "common_subcell_rigid_spheres"),
                    a_real_over_a_am=areal,
                    tau2_bulk_fv=tau2,
                ),
            )

        oracle_ok = _make_valid_receipt("full_mpm", 0.01, phi=0.680, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        cand_ok = _make_valid_receipt("hard_rigid", 0.01, phi=0.685, fam=0.790, areal=0.115, tau2=1.84, t_hold=0.002001)
        vhalf_ok = _make_valid_receipt("hard_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.002001)
        self.assertTrue(bm.evaluate_3way_selection_verdict(cand_ok, oracle_ok, vhalf_ok)["model_selection_go"])

        # 1) Missing cand_vhalf -> MUST reject
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, oracle_ok, None)["model_selection_go"])
        # 2) NaN observable -> MUST reject (never slip past NaN >= 0.01 == False!)
        cand_nan = json.loads(json.dumps(cand_ok))
        cand_nan["phi_at_target"] = float("nan")
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_nan, oracle_ok, vhalf_ok)["model_selection_go"])
        # 3) Missing a_real_over_a_am on both -> MUST reject (never default to 0.0!)
        cand_no_ar = json.loads(json.dumps(cand_ok)); cand_no_ar["voxel_load"].pop("a_real_over_a_am")
        orac_no_ar = json.loads(json.dumps(oracle_ok)); orac_no_ar["voxel_load"].pop("a_real_over_a_am")
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_no_ar, orac_no_ar, vhalf_ok)["model_selection_go"])
        # 4) Different packing hash -> MUST reject
        cand_diff_pack = json.loads(json.dumps(cand_ok)); cand_diff_pack["pack_sha256"] = "b" * 64
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_diff_pack, oracle_ok, vhalf_ok)["model_selection_go"])
        # 5) Exact boundary equality (d_phi == 0.01, strict '<' per preregistration R1-10) -> MUST reject
        cand_eq = json.loads(json.dumps(cand_ok)); cand_eq["phi_at_target"] = 0.690
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_eq, oracle_ok, vhalf_ok)["model_selection_go"])
        # 6) Hold time mismatch > 0.5% -> MUST reject
        cand_th = json.loads(json.dumps(cand_ok)); cand_th["t_hold_phys"] = 0.002026
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_th, oracle_ok, vhalf_ok)["model_selection_go"])
        # 7) Incomplete detach stabilization / ds=2 / invalid SE gids / oracle non-deformed -> ALL reject
        cand_incomp = json.loads(json.dumps(cand_ok)); cand_incomp["detach_stabilization_complete"] = False
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_incomp, oracle_ok, vhalf_ok)["model_selection_go"])
        cand_ds2 = json.loads(json.dumps(cand_ok)); cand_ds2["voxel_load"]["downsample_used"] = 2
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ds2, oracle_ok, vhalf_ok)["model_selection_go"])
        cand_badgid = json.loads(json.dumps(cand_ok)); cand_badgid["voxel_load"]["se_grain_ids_valid"] = False
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_badgid, oracle_ok, vhalf_ok)["model_selection_go"])
        bad_oracle = json.loads(json.dumps(oracle_ok)); bad_oracle["voxel_load"]["am_vox_source"] = "common_subcell_rigid_spheres"
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, bad_oracle, vhalf_ok)["model_selection_go"])

        # 7b) Codex R1A-R2 R1-06 counterexamples:
        #     - cand == full_mpm (same as oracle), U4 string "false", mismatched grid/dx_um, vhalf 10x or missing hold time
        vhalf_full = _make_valid_receipt("full_mpm", 0.005, phi=0.680, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        self.assertFalse(bm.evaluate_3way_selection_verdict(oracle_ok, oracle_ok, vhalf_full)["model_selection_go"])
        cand_str_u4 = json.loads(json.dumps(cand_ok)); cand_str_u4["verdict"]["u4_real_load_verified"] = "false"
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_str_u4, oracle_ok, vhalf_ok)["model_selection_go"])
        cand_bad_dx = json.loads(json.dumps(cand_ok)); cand_bad_dx["voxel_load"]["dx_um"] = 0.125
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_bad_dx, oracle_ok, vhalf_ok)["model_selection_go"])
        cand_bad_vg = json.loads(json.dumps(cand_ok)); cand_bad_vg["voxel_load"]["vox_grid"] = [160, 160, 120]
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_bad_vg, oracle_ok, vhalf_ok)["model_selection_go"])
        vhalf_10x_th = json.loads(json.dumps(vhalf_ok)); vhalf_10x_th["t_hold_phys"] = 0.020000
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, oracle_ok, vhalf_10x_th)["model_selection_go"])
        vhalf_no_th = json.loads(json.dumps(vhalf_ok)); vhalf_no_th.pop("t_hold_phys")
        self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, oracle_ok, vhalf_no_th)["model_selection_go"])

        # 7c) Codex R1A-R2 R1-10 exact Decimal tie-breaking: BOTH (0.69000 vs 0.68000) AND (0.71000 vs 0.70000) MUST FAIL!
        o_68 = _make_valid_receipt("full_mpm", 0.01, phi=0.68000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        c_69 = _make_valid_receipt("hard_rigid", 0.01, phi=0.69000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        v_69 = _make_valid_receipt("hard_rigid", 0.005, phi=0.69000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        self.assertFalse(bm.evaluate_3way_selection_verdict(c_69, o_68, v_69)["model_selection_go"])
        o_70 = _make_valid_receipt("full_mpm", 0.01, phi=0.70000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        c_71 = _make_valid_receipt("hard_rigid", 0.01, phi=0.71000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        v_71 = _make_valid_receipt("hard_rigid", 0.005, phi=0.71000, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        self.assertFalse(bm.evaluate_3way_selection_verdict(c_71, o_70, v_71)["model_selection_go"])
        # Strictly inside (< 0.01): 0.68999 vs 0.68000 PASSES!
        c_68999 = _make_valid_receipt("hard_rigid", 0.01, phi=0.68999, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        v_68999 = _make_valid_receipt("hard_rigid", 0.005, phi=0.68999, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.002000)
        self.assertTrue(bm.evaluate_3way_selection_verdict(c_68999, o_68, v_68999)["model_selection_go"])

        # 7d) Codex R1A-R3 R1-06 counterexamples + closed <= 0.5% Decimal hold-time boundary:
        #     (a) Mixed Hertz restitution e=0.25 vs vhalf e=0.50 -> REJECT (same e=0.25 PASSES!)
        hc_ok = _make_valid_receipt("hertz_rigid", 0.01, phi=0.685, fam=0.790, areal=0.115, tau2=1.84, t_hold=0.100000, hertz_e=0.25)
        hv_ok = _make_valid_receipt("hertz_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.100000, hertz_e=0.25)
        ho_ok = _make_valid_receipt("full_mpm", 0.01, phi=0.680, fam=0.770, areal=0.100, tau2=1.80, t_hold=0.100000)
        self.assertTrue(bm.evaluate_3way_selection_verdict(hc_ok, ho_ok, hv_ok)["model_selection_go"])
        hv_bad_e = _make_valid_receipt("hertz_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.100000, hertz_e=0.50)
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_ok, hv_bad_e)["model_selection_go"])
        #     (b) Mixed loading damping damp_load_dev_zeta=0.02 on vhalf -> REJECT!
        hv_bad_d = _make_valid_receipt("hertz_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.100000, hertz_e=0.25, damp_load=0.02)
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_ok, hv_bad_d)["model_selection_go"])
        #     (c) Internal solver-vs-voxel grid contradiction (oracle top-level 160/0.125 vs voxel_load 120/0.166667) -> REJECT!
        ho_contrad = json.loads(json.dumps(ho_ok))
        ho_contrad["grid"] = [160, 160, 150]
        ho_contrad["dx_um"] = 0.125
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_contrad, hv_ok)["model_selection_go"])
        #     (d) Exact closed hold-time boundary +0.5% (0.100000 vs 0.100500) -> PASS; 0.100510 -> FAIL!
        hv_th_eq = _make_valid_receipt("hertz_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.100500, hertz_e=0.25)
        self.assertTrue(bm.evaluate_3way_selection_verdict(hc_ok, ho_ok, hv_th_eq)["model_selection_go"])
        hv_th_hi = _make_valid_receipt("hertz_rigid", 0.005, phi=0.682, fam=0.785, areal=0.112, tau2=1.82, t_hold=0.100510, hertz_e=0.25)
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_ok, hv_th_hi)["model_selection_go"])
        # 7e) Codex R1A-R4 R1-06/07 counterexamples:
        #     - oracle v_wall half of cand (same nominal Mach) -> REJECT!
        #     - missing v_wall on cand/vhalf -> REJECT!
        #     - all-arm DEV02 diagnostic load damping 0.02 -> REJECT!
        #     - oracle solver z=4 or vox_grid z=1000 > solver z -> REJECT; valid cropped vox_z=71 -> PASS!
        ho_half_vw = json.loads(json.dumps(ho_ok)); ho_half_vw["v_wall"] = 0.5 * hc_ok["v_wall"]
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_half_vw, hv_ok)["model_selection_go"])
        hc_novw = json.loads(json.dumps(hc_ok)); hc_novw.pop("v_wall")
        hv_novw = json.loads(json.dumps(hv_ok)); hv_novw.pop("v_wall")
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_novw, ho_ok, hv_novw)["model_selection_go"])
        hc_dev = json.loads(json.dumps(hc_ok)); hc_dev["damp_load_dev_zeta"] = 0.02
        ho_dev = json.loads(json.dumps(ho_ok)); ho_dev["damp_load_dev_zeta"] = 0.02
        hv_dev = json.loads(json.dumps(hv_ok)); hv_dev["damp_load_dev_zeta"] = 0.02
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_dev, ho_dev, hv_dev)["model_selection_go"])
        ho_z4 = json.loads(json.dumps(ho_ok)); ho_z4["grid"] = [120, 120, 4]
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_z4, hv_ok)["model_selection_go"])
        ho_v1000 = json.loads(json.dumps(ho_ok)); ho_v1000["voxel_load"]["vox_grid"] = [120, 120, 1000]
        self.assertFalse(bm.evaluate_3way_selection_verdict(hc_ok, ho_v1000, hv_ok)["model_selection_go"])
        ho_crop = json.loads(json.dumps(ho_ok))
        ho_crop["trace"] = [dict(phase="load_target", step=1000, z_lid_um=round(71.0 / 6.0, 4))]
        ho_crop["voxel_load"]["vox_grid"] = [120, 120, 71]
        ho_crop["voxel_load"]["tau_grid"] = [120, 120, 71]
        self.assertTrue(bm.evaluate_3way_selection_verdict(hc_ok, ho_crop, hv_ok)["model_selection_go"])
        # 7f) Codex R1A-R5 R5-B01: exact Decimal closed <= 0.0001 relative v_wall ties BOTH PASS (0.060/0.059994 & 0.061/0.0609939)!
        for va, vb, exp_go in ((0.060, 0.059994, True), (0.061, 0.0609939, True), (0.061, 0.0609938, False)):
            c_t = json.loads(json.dumps(hc_ok)); c_t["v_wall"] = va
            o_t = json.loads(json.dumps(ho_ok)); o_t["v_wall"] = vb
            v_t = json.loads(json.dumps(hv_ok)); v_t["v_wall"] = 0.5 * va
            self.assertEqual(bm.evaluate_3way_selection_verdict(c_t, o_t, v_t)["model_selection_go"], exp_go)

        # 7g) Codex R1A-R6 R6-A01: a_real_over_a_am is explicitly diagnostic_only (NOT a selection gate!),
        #     while structural finiteness / [0,1] bounds / contact_area_role='diagnostic_only' remain fail-closed!
        c_big_ar = json.loads(json.dumps(cand_ok)); c_big_ar["voxel_load"]["a_real_over_a_am"] = 0.450
        v_big_ar = bm.evaluate_3way_selection_verdict(c_big_ar, oracle_ok, vhalf_ok)
        self.assertTrue(v_big_ar["model_selection_go"])
        self.assertFalse(v_big_ar["contact_area_gated"])
        self.assertEqual(v_big_ar["contact_area_role"], "diagnostic_only")
        self.assertEqual(v_big_ar["diagnostic_only_observables"], ["a_real_over_a_am"])
        self.assertAlmostEqual(v_big_ar["d_areal_abs_diagnostic"], 0.350, places=5)
        self.assertNotIn("d_areal_abs", v_big_ar)
        c_bad_role = json.loads(json.dumps(cand_ok)); c_bad_role["voxel_load"]["contact_area_role"] = "selection_gate"
        self.assertFalse(bm.evaluate_3way_selection_verdict(c_bad_role, oracle_ok, vhalf_ok)["model_selection_go"])
        c_oor_ar = json.loads(json.dumps(cand_ok)); c_oor_ar["voxel_load"]["a_real_over_a_am"] = 1.05
        self.assertFalse(bm.evaluate_3way_selection_verdict(c_oor_ar, oracle_ok, vhalf_ok)["model_selection_go"])
        c_neg_ar = json.loads(json.dumps(cand_ok)); c_neg_ar["voxel_load"]["a_real_over_a_am"] = -0.01
        self.assertFalse(bm.evaluate_3way_selection_verdict(c_neg_ar, oracle_ok, vhalf_ok)["model_selection_go"])
        # 7h) Codex R1A-R7 R7-B01: cand_vhalf MUST enforce identical a_real_over_a_am structural QC (missing/1.001/"0.5"/NaN/bool)!
        for bad_val in ("__DELETE__", 1.001, -0.001, "0.5", float("nan"), True):
            vh_bad = json.loads(json.dumps(vhalf_ok))
            if bad_val == "__DELETE__":
                vh_bad["voxel_load"].pop("a_real_over_a_am")
            else:
                vh_bad["voxel_load"]["a_real_over_a_am"] = bad_val
            self.assertFalse(bm.evaluate_3way_selection_verdict(cand_ok, oracle_ok, vh_bad)["model_selection_go"])

        # 8) Real CLI SELECT_3WAY end-to-end test (rc=0 on valid triplet, rc=1 on invalid triplet)
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            (tp / "cand.json").write_text(json.dumps(cand_ok), encoding="utf-8")
            (tp / "oracle.json").write_text(json.dumps(oracle_ok), encoding="utf-8")
            (tp / "vhalf.json").write_text(json.dumps(vhalf_ok), encoding="utf-8")
            (tp / "bad_cand.json").write_text(json.dumps(cand_diff_pack), encoding="utf-8")
            rc_ok = bm.main(["SELECT_3WAY", "--cand", str(tp / "cand.json"), "--oracle", str(tp / "oracle.json"),
                             "--cand-vhalf", str(tp / "vhalf.json"), "--out", str(tp / "v_ok.json")])
            self.assertEqual(rc_ok, 0)
            v_out = json.loads((tp / "v_ok.json").read_text(encoding="utf-8"))
            self.assertTrue(v_out["selection_verdict"]["model_selection_go"])
            self.assertFalse(v_out["selection_verdict"]["contact_area_gated"])
            self.assertEqual(v_out["selection_verdict"]["contact_area_role"], "diagnostic_only")
            self.assertFalse(v_out["physics_result"])
            rc_bad = bm.main(["SELECT_3WAY", "--cand", str(tp / "bad_cand.json"), "--oracle", str(tp / "oracle.json"),
                              "--cand-vhalf", str(tp / "vhalf.json"), "--out", str(tp / "v_bad.json")])
            self.assertEqual(rc_bad, 1)

    def test_r1_01_gap_zero_false_contact_rigid_vs_full_and_subvoxel_separation(self):
        # Codex R1-01 exact P0 counterexample: R=3.0 um sphere + 0.25 um (1.5 dx) empty gap + SE shell in 8 um box @ 6c
        lx_um = 8.0
        for cells, shift_dx in ((6, 0.0), (6, 0.5), (8, 0.0)):
            nx = int(round(lx_um * cells))
            dx = 1.0 / nx
            h_sub = dx * 0.5
            g_fine = (np.arange(nx * 2) + 0.5) * h_sub
            ax, ay, az = np.meshgrid(g_fine, g_fine, g_fine, indexing="ij")
            cand = np.column_stack([ax.ravel(), ay.ravel(), az.ravel()])
            center = np.array([0.5 + shift_dx * dx, 0.5 + shift_dx * dx, 0.5 + shift_dx * dx])
            r_sph_um = 3.0
            r_se_in_um = 3.25  # exact 0.25 um gap (= 1.5 dx at 6c, 2.0 dx at 8c)
            d_um = (cand - center) * lx_um
            dist_um = np.linalg.norm(d_um, axis=1)
            am_pts = cand[dist_um <= r_sph_um]
            se_pts = cand[dist_um >= r_se_in_um]
            se_gids = np.zeros(len(se_pts), dtype=np.int32)
            am_gids = np.zeros(len(am_pts), dtype=np.int32)

            res_rigid = bm.compute_voxel_metrics_and_tau2(
                se_pts, np.array([center]), np.array([r_sph_um / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
                downsample=1, am_pts_box=None, se_grain_ids_pts=se_gids,
            )
            res_full = bm.compute_voxel_metrics_and_tau2(
                se_pts, np.array([center]), np.array([r_sph_um / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um,
                downsample=1, am_pts_box=am_pts, am_gids=am_gids, se_grain_ids_pts=se_gids,
            )
            # BOTH rigid and full MUST report exact 0.00000 contact across the 0.25 um empty gap!
            self.assertEqual(res_rigid["a_real_over_a_am"], 0.0)
            self.assertEqual(res_full["a_real_over_a_am"], 0.0)
            self.assertEqual(res_rigid["a_real_voxel_adj_over_a_am"], 0.0)
            self.assertEqual(res_full["a_real_voxel_adj_over_a_am"], 0.0)
            # Identical geometry -> negligible model bias in eps_voxel, contact, and tau2!
            self.assertAlmostEqual(res_rigid["eps_voxel"], res_full["eps_voxel"], delta=0.002)
            self.assertAlmostEqual(res_rigid["tau2_bulk_fv"], res_full["tau2_bulk_fv"], delta=0.005)

        # Sub-voxel gap (0.65 dx at 6c = 0.1083 um): physical dx/2 contact MUST still be 0.00000!
        nx = 48
        dx = 1.0 / nx
        g_fine = (np.arange(nx * 2) + 0.5) * (dx * 0.5)
        ax, ay, az = np.meshgrid(g_fine, g_fine, g_fine, indexing="ij")
        cand = np.column_stack([ax.ravel(), ay.ravel(), az.ravel()])
        center = np.array([0.5, 0.5, 0.5])
        dist_um = np.linalg.norm((cand - center) * lx_um, axis=1)
        am_pts = cand[dist_um <= 3.0]
        se_subgap = cand[dist_um >= 3.0 + 0.65 * (lx_um / nx)]
        r_sub_rig = bm.compute_voxel_metrics_and_tau2(
            se_subgap, np.array([center]), np.array([3.0 / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um, downsample=1
        )
        r_sub_ful = bm.compute_voxel_metrics_and_tau2(
            se_subgap, np.array([center]), np.array([3.0 / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um, downsample=1,
            am_pts_box=am_pts, am_gids=np.zeros(len(am_pts), dtype=np.int32),
        )
        self.assertLess(r_sub_rig["a_real_physical_over_a_am"], 0.003)
        self.assertLess(r_sub_ful["a_real_physical_over_a_am"], 0.003)
        self.assertLess(abs(r_sub_rig["a_real_over_a_am"] - r_sub_ful["a_real_over_a_am"]), 0.003)

        # True contact positive control (R=3.0 um sphere directly touching SE shell r >= 3.0 um):
        # Rigid and full MUST agree well within 0.03 selection tolerance and report > 0.93 contact!
        se_touch = cand[dist_um > 3.0]
        r_t_rig = bm.compute_voxel_metrics_and_tau2(
            se_touch, np.array([center]), np.array([3.0 / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um, downsample=1
        )
        r_t_ful = bm.compute_voxel_metrics_and_tau2(
            se_touch, np.array([center]), np.array([3.0 / lx_um]), nx, nx, 0.0, 1.0, lx_um, lx_um, downsample=1,
            am_pts_box=am_pts, am_gids=np.zeros(len(am_pts), dtype=np.int32),
        )
        self.assertGreater(r_t_rig["a_real_over_a_am"], 0.94)
        self.assertGreater(r_t_ful["a_real_over_a_am"], 0.94)
        self.assertLess(abs(r_t_rig["a_real_over_a_am"] - r_t_ful["a_real_over_a_am"]), 0.015)

        # Codex R1A-R2 & R1A-R3 R1-01 P0 counterexamples: unaligned 0.20 dx shift, 37-deg 3D rotation, AND real seed=101
        # sphere at BOTH 6c and 8c across FULL gap sweep [0, 0.25dx (=0.03125 um at 8c!), 0.65dx, 0.25 um] MUST stay < 0.025 (<< 0.03)!
        v_ax = np.array([1.0, 2.0, 3.0], dtype=np.float64)
        v_ax /= np.linalg.norm(v_ax)
        skew = np.array([[0.0, -v_ax[2], v_ax[1]], [v_ax[2], 0.0, -v_ax[0]], [-v_ax[1], v_ax[0], 0.0]])
        ang = math.radians(37.0)
        q_mat = np.eye(3) + math.sin(ang) * skew + (1.0 - math.cos(ang)) * (skew @ skew)
        for cells in (6, 8):
            nx_c = int(round(lx_um * cells))
            dx_c = 1.0 / nx_c
            h_sub_c = dx_c * 0.5
            g_f = (np.arange(nx_c * 2) + 0.5) * h_sub_c
            ax, ay, az = np.meshgrid(g_f, g_f, g_f, indexing="ij")
            cand_c = np.column_stack([ax.ravel(), ay.ravel(), az.ravel()])
            r_b = 3.0 / lx_um

            # Unwrapped real seed=101 sphere 0 preserving exact fractional grid phase!
            st101 = bm.prepare_shifted_3way_initial_state(
                am_model="full_mpm", lx_um=20.0, ly_um=20.0, lz_um=18.0, n_am_target=16, cells_per_d_se=cells, seed=101
            )
            c0_20 = st101["am_c_box_init"][0].astype(np.float64)
            r0_20 = float(st101["am_r_box"][0])
            p0_20 = st101["pts_all"][(st101["phase_all"] == 1) & (st101["gid_all"] == 0)].astype(np.float64)
            rel0 = p0_20 - c0_20[None, :]
            rel0[:, 0] -= np.round(rel0[:, 0])
            rel0[:, 1] -= np.round(rel0[:, 1])
            c0_8_raw = c0_20 * (20.0 / lx_um)
            c_s101 = c0_8_raw + np.round((0.5 - c0_8_raw) / dx_c) * dx_c
            pts_s101 = c_s101[None, :] + rel0 * (20.0 / lx_um)
            r_s101 = r0_20 * (20.0 / lx_um)

            # Shifted 0.20 dx + 37-deg rotated sphere point cloud
            c_sh = np.array([0.5, 0.5, 0.5]) + 0.20 * dx_c
            loc = rel0 * (20.0 / lx_um)
            pts_sh = c_sh[None, :] + loc
            pts_rot = c_sh[None, :] + (loc @ q_mat.T)

            for lbl, cx_t, rr_t, am_p, gap_b in (
                ("shift_020_contact", c_sh, r_b, pts_sh, 0.0),
                ("shift_020_gap_025dx", c_sh, r_b, pts_sh, 0.25 * dx_c),
                ("shift_020_rot_contact", c_sh, r_b, pts_rot, 0.0),
                ("shift_020_rot_gap_025dx", c_sh, r_b, pts_rot, 0.25 * dx_c),
                ("seed101_contact", c_s101, r_s101, pts_s101, 0.0),
                ("seed101_gap_025dx", c_s101, r_s101, pts_s101, 0.25 * dx_c),
                ("shift_020_gap_065dx", c_sh, r_b, pts_sh, 0.65 * dx_c),
                ("seed101_gap_025um", c_s101, r_s101, pts_s101, 0.25 / lx_um),
            ):
                da = np.linalg.norm(cand_c - cx_t[None, :], axis=1)
                se_shell = cand_c[(da > rr_t + gap_b) & (da <= rr_t + gap_b + 1.5 * dx_c)]
                pv_a = (4.0 / 3.0 * math.pi * (rr_t ** 3)) / len(am_p)
                rr_res = bm.compute_voxel_metrics_and_tau2(
                    se_shell, np.array([cx_t]), np.array([rr_t]), nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, pvol_se_box=h_sub_c ** 3,
                )
                rf_res = bm.compute_voxel_metrics_and_tau2(
                    se_shell, np.array([cx_t]), np.array([rr_t]), nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, am_pts_box=am_p, am_gids=np.zeros(len(am_p), dtype=np.int32),
                    pvol_se_box=h_sub_c ** 3, pvol_am_box=pv_a,
                )
                diff = abs(rr_res["a_real_over_a_am"] - rf_res["a_real_over_a_am"])
                self.assertLess(diff, 0.025, f"R1-01 {cells}c {lbl}: rig={rr_res['a_real_over_a_am']} full={rf_res['a_real_over_a_am']}")
                if gap_b == 0.0:
                    self.assertGreater(rf_res["a_real_over_a_am"], 0.93)
                elif gap_b >= 0.20 / lx_um:
                    self.assertEqual(rr_res["a_real_over_a_am"], 0.0)
                    self.assertEqual(rf_res["a_real_over_a_am"], 0.0)

        # Codex R1A-R4 R1-01 P0 counterexamples: rotational isotropy under common z-axis rotation (0 vs 22.5 deg
        # for 4-wedge 0.40000 patches at 45 deg relative angle), 6-cap axial vs oblique rotation (0.30000),
        # AND discrimination of two patches with different known true areas (0.40000 vs 0.30000 -> SELECT_3WAY HOLD)!
        def _rz(deg):
            a = math.radians(deg)
            return np.array([[math.cos(a), -math.sin(a), 0.0], [math.sin(a), math.cos(a), 0.0], [0.0, 0.0, 1.0]])

        rot_oblique = 2.0 * np.ones((3, 3)) / 3.0 - np.eye(3)
        for cells in (6, 8):
            nx_c = int(round(lx_um * cells))
            dx_c = 1.0 / nx_c
            h_sub_c = dx_c * 0.5
            center = np.full(3, 0.5)
            g_f = (np.arange(nx_c * 2) + 0.5) * h_sub_c - 0.5
            local = np.stack(np.meshgrid(g_f, g_f, g_f, indexing="ij"), axis=-1).reshape(-1, 3)
            rad_l = np.linalg.norm(local, axis=1)
            shell = local[(rad_l >= 3.0 / lx_um) & (rad_l < 3.0 / lx_um + 0.42 / lx_um)]
            sn = shell / np.linalg.norm(shell, axis=1)[:, None]
            se_wedges = shell[(np.abs(sn[:, 2]) < 0.8) & (np.cos(4.0 * np.arctan2(sn[:, 1], sn[:, 0])) >= 0.0)]
            se_caps = shell[np.max(np.abs(sn), axis=1) >= 0.90]

            pack_iso = bm.prepare_shifted_3way_initial_state(
                am_model="full_mpm", lx_um=8.0, ly_um=8.0, lz_um=8.0, d_am_um=6.0, d_se_um=1.0,
                am_wt_frac=0.99, n_am_target=1, cells_per_d_se=cells, seed=101,
            )
            ap_iso = bm.mic_delta_xy(pack_iso["pts_all"][:pack_iso["n_pts_am"]].astype(float) - pack_iso["am_c_box_init"][0], 1.0, 1.0)
            am_g0 = np.zeros(len(ap_iso), dtype=np.int32)

            # (a) 4-wedge common z-rotation (0 deg vs 22.5 deg): rigid vs full (45 deg offset) MUST stay << 0.03 in BOTH views!
            wedge_vals = {}
            for view in (0.0, 22.5):
                r_rig = bm.compute_voxel_metrics_and_tau2(
                    center + se_wedges @ _rz(view).T, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, pvol_se_box=h_sub_c ** 3,
                )
                r_ful = bm.compute_voxel_metrics_and_tau2(
                    center + se_wedges @ _rz(view + 45.0).T, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, am_pts_box=center + ap_iso @ _rz(view + 45.0).T, am_gids=am_g0,
                    pvol_se_box=h_sub_c ** 3, pvol_am_box=pack_iso["pvol_am"],
                )
                wedge_vals[view] = (r_rig["a_real_over_a_am"], r_ful["a_real_over_a_am"])
                self.assertLess(abs(r_rig["a_real_over_a_am"] - r_ful["a_real_over_a_am"]), 0.015)
            # Common rotation drift must be tiny (< 0.005)
            self.assertLess(abs(wedge_vals[0.0][0] - wedge_vals[22.5][0]), 0.005)
            self.assertLess(abs(wedge_vals[0.0][1] - wedge_vals[22.5][1]), 0.005)

            # (b) 6-cap axial vs oblique rotation (0.30000 exact): drift < 0.005 and clearly distinct from 0.40000 wedges!
            cap_ax = bm.compute_voxel_metrics_and_tau2(
                center + se_caps, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                downsample=1, pvol_se_box=h_sub_c ** 3,
            )
            cap_ob = bm.compute_voxel_metrics_and_tau2(
                center + se_caps @ rot_oblique.T, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                downsample=1, pvol_se_box=h_sub_c ** 3,
            )
            self.assertLess(abs(cap_ax["a_real_over_a_am"] - cap_ob["a_real_over_a_am"]), 0.005)
            # Known different true areas (0.40000 wedges vs 0.30000 caps) MUST differ by > 0.07 (well above 0.03 gate)!
            self.assertGreater(abs(wedge_vals[0.0][0] - cap_ax["a_real_over_a_am"]), 0.07)

            # (c) Codex R1A-R5 R5-A01 P0 counterexample: fragmented non-overlapping spherical caps (24/48/96 caps)
            #     with equal (0.30 vs 0.30) and unequal (0.30 vs 0.35, true delta=0.05) true areas at 6c & 8c!
            def _cap_dirs(k_caps):
                jj = np.arange(k_caps) + 0.5
                zz = 1.0 - 2.0 * jj / k_caps
                rr_c = np.sqrt(1.0 - zz * zz)
                aa = jj * math.pi * (3.0 - math.sqrt(5.0))
                return np.stack((rr_c * np.cos(aa), rr_c * np.sin(aa), zz), axis=-1)

            frag = {}
            for k_c, f_true in ((24, 0.30), (48, 0.30), (96, 0.30), (48, 0.35), (96, 0.35)):
                dirs_c = _cap_dirs(k_c)
                cos_a = 1.0 - 2.0 * f_true / k_c
                m_c = np.zeros(len(shell), dtype=bool)
                for u_c in dirs_c:
                    m_c |= (sn @ u_c >= cos_a)
                se_f = center + shell + (~m_c)[:, None] * sn * (0.52 / lx_um)
                se_f[:, :2] %= 1.0
                r_fr = bm.compute_voxel_metrics_and_tau2(
                    se_f, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, pvol_se_box=h_sub_c ** 3,
                )
                r_ff = bm.compute_voxel_metrics_and_tau2(
                    se_f, [center], [3.0 / lx_um], nx_c, nx_c, 0.0, 1.0, lx_um, lx_um,
                    downsample=1, am_pts_box=center + ap_iso, am_gids=am_g0,
                    pvol_se_box=h_sub_c ** 3, pvol_am_box=pack_iso["pvol_am"],
                )
                frag[(k_c, f_true)] = (r_fr["a_real_over_a_am"], r_ff["a_real_over_a_am"])
            # 48 caps (0.30) rigid vs 96 caps (0.35) full -> true diff 0.05 MUST stay well above 0.03 (>= 0.042)!
            self.assertGreaterEqual(abs(frag[(48, 0.30)][0] - frag[(96, 0.35)][1]), 0.042)
            # 24 caps (0.30) rigid vs 96 caps (0.30) full -> true diff 0.00 MUST stay well below 0.03 (< 0.012)!
            self.assertLess(abs(frag[(24, 0.30)][0] - frag[(96, 0.30)][1]), 0.012)
            # 48 caps (0.30) rigid vs 48 caps (0.35) full -> true diff 0.05 MUST stay well above 0.03 (>= 0.042)!
            self.assertGreaterEqual(abs(frag[(48, 0.30)][0] - frag[(48, 0.35)][1]), 0.042)

    def test_r1_02_apic_momentum_grad_opposite_vel_duplicates_and_permutations(self):
        # Codex R1-02 counterexample: opposite velocities +v vs -v on identical positions/IDs MUST flip momentum!
        r_um = 0.5
        d_off = 1.01 * math.sqrt(2.0) * r_um
        lx_um = 4.0
        centers = np.array([
            [2.0 + d_off, 2.0, 2.0], [2.0 - d_off, 2.0, 2.0],
            [2.0, 2.0 + d_off, 2.0], [2.0, 2.0 - d_off, 2.0],
            [2.0, 2.0, 2.0 + d_off], [2.0, 2.0, 2.0 - d_off],
        ], dtype=np.float64)
        radii = np.full(6, r_um, dtype=np.float64)
        nx = 24  # 6c
        pts, pvol, gids, _ = s3d.seed_3d_spheres_points(
            centers, radii, lx_um, lx_um, lx_um, cells_per_d=6, ppc_axis=2,
            colors=np.arange(6, dtype=np.int32), z_floor_pad_dx=0.0,
        )
        v_pos = np.tile(np.array([[+1.0, 0.0, 0.0]]), (len(pts), 1))
        v_neg = -v_pos
        ex_pos = r1v.p2g_exact_sorted_apic_numpy(pts, pvol, gids, nx, nx, nx, vels=v_pos)
        ex_neg = r1v.p2g_exact_sorted_apic_numpy(pts, pvol, gids, nx, nx, nx, vels=v_neg)
        sp_pos = r1v.p2g_4slot_with_spill_numpy(pts, pvol, gids, nx, nx, nx, n_slots=4, drop_overflow=False, vels=v_pos)
        sp_neg = r1v.p2g_4slot_with_spill_numpy(pts, pvol, gids, nx, nx, nx, n_slots=4, drop_overflow=False, vels=v_neg)
        mid = nx // 2
        for g in range(6):
            key = (mid, mid, mid, g)
            self.assertGreater(ex_pos["mass_map"][key], 0.0)
            self.assertAlmostEqual(ex_pos["momentum_map"][key][0], +ex_pos["mass_map"][key], places=14)
            self.assertAlmostEqual(ex_neg["momentum_map"][key][0], -ex_pos["mass_map"][key], places=14)
            np.testing.assert_allclose(sp_pos["momentum_map"][key], ex_pos["momentum_map"][key], atol=1e-14)
            np.testing.assert_allclose(sp_neg["momentum_map"][key], ex_neg["momentum_map"][key], atol=1e-14)
            np.testing.assert_allclose(sp_pos["grad_map"][key], ex_pos["grad_map"][key], atol=1e-12)

        # Full APIC C_mats + random velocities + random input permutation + duplicate particle IDs
        rng = np.random.default_rng(77)
        vels = rng.normal(0.0, 1.5, size=(len(pts), 3))
        c_mats = rng.normal(0.0, 0.3, size=(len(pts), 3, 3))
        perm = rng.permutation(len(pts))
        ex_ref = r1v.p2g_exact_sorted_apic_numpy(pts, pvol, gids, nx, nx, nx, vels=vels, c_mats=c_mats)
        sp_perm = r1v.p2g_4slot_with_spill_numpy(
            pts[perm], pvol, gids[perm], nx, nx, nx, n_slots=4, drop_overflow=False, vels=vels[perm], c_mats=c_mats[perm]
        )
        self.assertEqual(set(sp_perm["mass_map"].keys()), set(ex_ref["mass_map"].keys()))
        for k in ex_ref["mass_map"]:
            self.assertAlmostEqual(sp_perm["mass_map"][k], ex_ref["mass_map"][k], places=13)
            np.testing.assert_allclose(sp_perm["momentum_map"][k], ex_ref["momentum_map"][k], atol=1e-13)
            np.testing.assert_allclose(sp_perm["grad_map"][k], ex_ref["grad_map"][k], atol=1e-11)
        lossy = r1v.p2g_4slot_with_spill_numpy(
            pts, pvol, gids, nx, nx, nx, n_slots=4, drop_overflow=True, vels=vels, c_mats=c_mats
        )
        self.assertGreater(lossy["dropped_mass"], 0.0)
        self.assertGreater(float(np.linalg.norm(lossy["dropped_momentum"])), 0.0)
        self.assertGreater(float(np.linalg.norm(lossy["dropped_grad"])), 0.0)

    def test_r1_03_production_se_gids_npz_roundtrip_order_invariance_and_asr_scaling(self):
        # 1) Production initialization preserves unique per-SE-sphere grain IDs (0..n_se-1, ZERO -1s), distinct from graph colors!
        for model in ("hard_rigid", "full_mpm"):
            st = bm.prepare_shifted_3way_initial_state(
                am_model=model, lx_um=12.0, ly_um=12.0, lz_um=10.0, d_am_um=4.0, d_se_um=1.0,
                n_am_target=4, cells_per_d_se=4, seed=101,
            )
            self.assertEqual(int(np.min(st["se_gid_pts"])), 0)
            self.assertEqual(int(np.max(st["se_gid_pts"])), st["n_se"] - 1)
            self.assertGreater(st["n_se"], st["k_se"] * 5)
            self.assertLess(int(np.max(st["se_fids_local"])), st["k_se"])

        # 2) Production NPZ save/reload round-trip + CLI ANALYZE_STATE recovers exact 1.0 (r=0) and 0.7 (r=3)!
        nx = 8
        dx = 1.0 / nx
        g = (np.arange(nx) + 0.5) * dx
        gx, gy, gz = np.meshgrid(g, g, g, indexing="ij")
        pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
        gids = np.where(pts[:, 2] < 0.5, 0, 1).astype(np.int32)
        with tempfile.TemporaryDirectory() as td:
            sp = Path(td) / "state.npz"
            bm.save_benchmark_state_npz(
                sp, se_pts_load=pts, se_pts_ul=pts, se_gids=gids, se_fids=np.zeros_like(gids),
                am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                pack_sha256="test", seed=101, am_model="hard_rigid",
            )
            r0 = bm.analyze_saved_state_npz(sp, state="load", r_gb=0.0)
            r3 = bm.analyze_saved_state_npz(sp, state="load", r_gb=3.0)
            self.assertTrue(r0["se_grain_ids_valid"] and r3["se_grain_ids_valid"])
            self.assertAlmostEqual(r0["sigma_se_rel_fv"], 1.0, places=5)
            self.assertAlmostEqual(r3["sigma_se_rel_fv"], 0.7, places=5)
            # CLI ANALYZE_STATE round-trip
            out_j = Path(td) / "anz.json"
            rc = bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-gb", "3.0", "--out", str(out_j)])
            self.assertEqual(rc, 0)
            anz_d = json.loads(out_j.read_text(encoding="utf-8"))
            self.assertAlmostEqual(anz_d["analysis"]["sigma_se_rel_fv"], 0.7, places=5)

            # Refusing negative se_gids at serialization time!
            with self.assertRaises(ValueError):
                bm.save_benchmark_state_npz(
                    Path(td) / "bad.npz", se_pts_load=pts, se_pts_ul=pts, se_gids=np.full(len(pts), -1, dtype=np.int32),
                    se_fids=np.zeros_like(gids), am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)),
                    am_radii_box=np.zeros(0), z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                    lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                )

            # Codex R1A-R2 R1-03 counterexamples:
            # (a) --r-asr WITHOUT --sigma-bulk (and vice versa) MUST raise ValueError (never silently use r_gb=0 -> 1.000!)
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp, state="load", r_asr_ohm_m2=3e-6, sigma_bulk_s_m=None)
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp, state="load", r_asr_ohm_m2=None, sigma_bulk_s_m=1.0)
            with self.assertRaises(ValueError):
                bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-asr", "3e-6"])
            # (b) --downsample 0 MUST raise ValueError (never silently clamp to 1!)
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp, state="load", downsample=0)
            with self.assertRaises(ValueError):
                bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--downsample", "0"])
            # (c) Saved NPZ with mixed positive AND -1 SE point IDs in the same voxel MUST raise ValueError!
            sp_mixneg = Path(td) / "mixneg.npz"
            pts_dup = np.vstack([pts, pts[:1]])
            gids_mixneg = np.concatenate([gids, np.array([-1], dtype=np.int32)])
            with np.load(sp) as orig_d:
                payload_bad = {k: orig_d[k] for k in orig_d.files}
            payload_bad["se_pts_load"] = pts_dup.astype(np.float32)
            payload_bad["se_gids"] = gids_mixneg
            np.savez_compressed(sp_mixneg, **payload_bad)
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp_mixneg, state="load", r_gb=3.0)
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp_mixneg, state="load", r_gb=0.0)
            # (d) Codex R1A-R3 R1-03: explicit --r-gb 0 combined with (--r-asr, --sigma-bulk) MUST fail in BOTH arg orders!
            #     Whereas --r-gb 0 alone -> 1.000000 and --r-asr 3e-6 --sigma-bulk 1 alone -> 0.700000!
            out_r0 = Path(td) / "r0_only.json"
            self.assertEqual(bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-gb", "0", "--out", str(out_r0)]), 0)
            self.assertAlmostEqual(json.loads(out_r0.read_text(encoding="utf-8"))["analysis"]["sigma_se_rel_fv"], 1.0, places=5)
            out_asr = Path(td) / "asr_only.json"
            self.assertEqual(bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-asr", "3e-6", "--sigma-bulk", "1", "--out", str(out_asr)]), 0)
            self.assertAlmostEqual(json.loads(out_asr.read_text(encoding="utf-8"))["analysis"]["sigma_se_rel_fv"], 0.7, places=5)
            with self.assertRaises(ValueError):
                bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-gb", "0", "--r-asr", "3e-6", "--sigma-bulk", "1"])
            with self.assertRaises(ValueError):
                bm.main(["ANALYZE_STATE", "--state-npz", str(sp), "--r-asr", "3e-6", "--sigma-bulk", "1", "--r-gb", "0"])
            with self.assertRaises(ValueError):
                bm.analyze_saved_state_npz(sp, state="load", r_gb=0.0, r_asr_ohm_m2=3e-6, sigma_bulk_s_m=1.0)
            # (e) Codex R1A-R3 adjacent P2: int64 & uint64 grain IDs (0, 2**32) MUST NOT wrap in int32 -> exact 0.700000!
            for dt_big in (np.int64, np.uint64):
                g_big = np.where(pts[:, 2] < 0.5, 0, 2 ** 32).astype(dt_big)
                sp_big = Path(td) / f"big_{dt_big.__name__}.npz"
                bm.save_benchmark_state_npz(
                    sp_big, se_pts_load=pts, se_pts_ul=pts, se_gids=g_big, se_fids=np.zeros(len(pts), dtype=np.int32),
                    am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                    z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                    lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                )
                r_big = bm.analyze_saved_state_npz(sp_big, state="load", r_asr_ohm_m2=3e-6, sigma_bulk_s_m=1.0)
                self.assertAlmostEqual(r_big["sigma_se_rel_fv"], 0.7, places=5)
            # uint64 exceeding int64 max MUST raise ValueError cleanly before cast (both se_gids AND optional voxel caches, R4-A04)!
            with self.assertRaises(ValueError):
                bm.save_benchmark_state_npz(
                    Path(td) / "u64_ovf.npz", se_pts_load=pts, se_pts_ul=pts,
                    se_gids=np.full(len(pts), 2 ** 63, dtype=np.uint64), se_fids=np.zeros(len(pts), dtype=np.int32),
                    am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                    z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                    lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                )
            bad_vox_u64 = np.full((nx, nx, nx), 2 ** 63, dtype=np.uint64)
            with self.assertRaises(ValueError):
                bm.save_benchmark_state_npz(
                    Path(td) / "vox_u64_load.npz", se_pts_load=pts, se_pts_ul=pts,
                    se_gids=gids, se_fids=np.zeros(len(pts), dtype=np.int32),
                    am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                    z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                    lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                    vox_se_gid_load=bad_vox_u64,
                )
            with self.assertRaises(ValueError):
                bm.save_benchmark_state_npz(
                    Path(td) / "vox_u64_ul.npz", se_pts_load=pts, se_pts_ul=pts,
                    se_gids=gids, se_fids=np.zeros(len(pts), dtype=np.int32),
                    am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                    z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                    lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                    vox_se_gid_ul=bad_vox_u64,
                )
            # Valid voxel cache with -1 void sentinel + 2**32 int64 round-trips cleanly!
            ok_vox_big = np.full((nx, nx, nx), -1, dtype=np.int64)
            ok_vox_big[:, :, :4] = 0
            ok_vox_big[:, :, 4:] = 2 ** 32
            sp_vox_ok = Path(td) / "vox_ok_big.npz"
            bm.save_benchmark_state_npz(
                sp_vox_ok, se_pts_load=pts, se_pts_ul=pts,
                se_gids=gids, se_fids=np.zeros(len(pts), dtype=np.int32),
                am_centers_load_box=np.zeros((0, 3)), am_centers_ul_box=np.zeros((0, 3)), am_radii_box=np.zeros(0),
                z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=8.0, dx=dx,
                lx_um=8.0, ly_um=8.0, lz_um=8.0, nx=nx, ny=nx, pvol_se_box=dx ** 3,
                vox_se_gid_load=ok_vox_big, vox_se_gid_ul=ok_vox_big,
            )
            with np.load(sp_vox_ok) as dv:
                self.assertEqual(dv["vox_se_gid_load"].dtype, np.int64)
                self.assertEqual(int(np.max(dv["vox_se_gid_load"])), 2 ** 32)

        # 3) Order-invariance on mixed boundary voxels (forward vs reversed vs random permutation!)
        pts_mix = np.vstack([pts, pts[pts[:, 2] == 3.5 * dx]])
        gids_mix = np.concatenate([gids, np.ones(int(np.sum(pts[:, 2] == 3.5 * dx)), dtype=np.int32)])
        res_fwd = bm.compute_voxel_metrics_and_tau2(
            pts_mix, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0,
            downsample=1, r_gb=3.0, se_grain_ids_pts=gids_mix, pvol_se_box=dx ** 3, return_vox=True,
        )
        res_rev = bm.compute_voxel_metrics_and_tau2(
            pts_mix[::-1], np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0,
            downsample=1, r_gb=3.0, se_grain_ids_pts=gids_mix[::-1], pvol_se_box=dx ** 3, return_vox=True,
        )
        np.testing.assert_array_equal(res_fwd["_vox_se_gid"], res_rev["_vox_se_gid"])
        self.assertEqual(res_fwd["sigma_se_rel_fv"], res_rev["sigma_se_rel_fv"])

        # 4) Fail-closed rejection of r_gb > 0 with missing/negative grain IDs or downsample=2
        hom = np.ones((4, 4, 8), dtype=bool)
        with self.assertRaises(ValueError):
            bm._solve_tau2_fv_numpy(hom, grain_ids=None, r_gb=3.0)
        with self.assertRaises(ValueError):
            bm._solve_tau2_fv_numpy(hom, grain_ids=np.full((4, 4, 8), -1, dtype=np.int32), r_gb=3.0)
        with self.assertRaises(ValueError):
            bm.compute_voxel_metrics_and_tau2(
                pts, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0,
                downsample=2, r_gb=3.0, se_grain_ids_pts=gids,
            )

        # 5) Physical ASR grid-refinement invariance (R1-10): 7->14 faces preserves exact 0.70000 when r = R_ASR * sigma / dx!
        # Coarse: nz=8 (7 faces), dx_um=1.0, R_ASR=3e-6 Ohm*m^2, sigma_bulk=1.0 S/m -> r_gb = 3.0 -> sigma_rel = 7/10 = 0.7
        # Fine:   nz=15 (14 faces), dx_um=0.5 -> r_gb = 6.0 -> sigma_rel = 14 / (14 + 6) = 0.7 (EXACT!)
        r_coarse = bm.compute_dimensionless_rgb(3e-6, 1.0, dx_um=1.0)
        r_fine = bm.compute_dimensionless_rgb(3e-6, 1.0, dx_um=0.5)
        self.assertAlmostEqual(r_coarse, 3.0, places=9)
        self.assertAlmostEqual(r_fine, 6.0, places=9)
        g_fine_slab = np.zeros((4, 4, 15), dtype=np.int32); g_fine_slab[:, :, 8:] = 1
        fv_fine_asr = bm._solve_tau2_fv_numpy(np.ones((4, 4, 15), dtype=bool), grain_ids=g_fine_slab, r_gb=r_fine)
        self.assertAlmostEqual(fv_fine_asr["sigma_rel"], 0.7, places=5)

    def test_r1_04_220um_target_attainment_and_80wt_exact_heights(self):
        # Codex R1-04 exact counterexample: H0=220 um has physically_feasible_1li=True (req 245.67 <= 275.51),
        # yet Q_A = 6.5129 < 8.0 mAh/cm^2 -> meets_target_at_assumed_csp=False & target_feasible_both=False!
        b220 = r1v.compute_areal_loading_budget(h0_um=220.0, phi0=0.45, w_am=0.85, c_sp_mah_g=200.0, target_qa_mah_cm2=8.0)
        self.assertAlmostEqual(b220["qa_mah_cm2"], 6.5129, delta=0.001)
        self.assertTrue(b220["physically_feasible_1li"])
        self.assertFalse(b220["meets_target_at_assumed_csp"])
        self.assertFalse(b220["target_feasible_both"])
        b270 = r1v.compute_areal_loading_budget(h0_um=270.2337, phi0=0.45, w_am=0.85, c_sp_mah_g=200.0, target_qa_mah_cm2=8.0)
        self.assertTrue(b270["target_feasible_both"])
        # Codex R1-04/table check: 80 wt% 6 and 3 mAh/cm^2 exact heights are 228.8889 and 114.4444 um!
        b80_6 = r1v.compute_areal_loading_budget(h0_um=228.8889, phi0=0.45, w_am=0.80, c_sp_mah_g=200.0, target_qa_mah_cm2=6.0)
        b80_3 = r1v.compute_areal_loading_budget(h0_um=114.4444, phi0=0.45, w_am=0.80, c_sp_mah_g=200.0, target_qa_mah_cm2=3.0)
        self.assertAlmostEqual(b80_6["qa_mah_cm2"], 6.0, delta=0.001)
        self.assertAlmostEqual(b80_3["qa_mah_cm2"], 3.0, delta=0.001)

    def test_r1_06_am_am_shared_contact_angular_momentum_and_periodic_rigid_ke(self):
        # Codex R1-06 exact AM-AM friction counterexample: two spheres r=1, center dist=1.9, mu=0.25, dt=0.01
        xa = np.array([0.0, 0.0, 0.0]); xb = np.array([1.9, 0.0, 0.0])
        va0 = np.array([+1.0, +0.8, 0.0]); vb0 = np.array([-0.5, -0.4, 0.0])
        wa0 = np.array([0.0, 0.0, 0.3]); wb0 = np.array([0.0, 0.0, -0.2])
        ma, mb = 10.0, 10.0
        Ia, Ib = 0.4 * ma * 1.0, 0.4 * mb * 1.0
        p0 = ma * va0 + mb * vb0
        l0 = np.cross(xa, ma * va0) + Ia * wa0 + np.cross(xb, mb * vb0) + Ib * wb0
        ke0 = 0.5 * (ma * np.dot(va0, va0) + mb * np.dot(vb0, vb0) + Ia * np.dot(wa0, wa0) + Ib * np.dot(wb0, wb0))

        # 1) Model 1 (hard_rigid) AM-AM: exact Delta P == 0 AND Delta L == 0 (was -0.0142857!)
        va1, wa1, vb1, wb1, jv, act1 = bm.hard_am_am_pair_contact_numpy(
            xa, va0, wa0, 1.0, ma, Ia, xb, vb0, wb0, 1.0, mb, Ib, mu_c=0.25, dt=0.01, beta_pos=0.0
        )
        self.assertTrue(act1)
        np.testing.assert_allclose(ma * va1 + mb * vb1, p0, atol=1e-13)
        l1 = np.cross(xa, ma * va1) + Ia * wa1 + np.cross(xb, mb * vb1) + Ib * wb1
        np.testing.assert_allclose(l1, l0, atol=1e-13)
        ke1 = 0.5 * (ma * np.dot(va1, va1) + mb * np.dot(vb1, vb1) + Ia * np.dot(wa1, wa1) + Ib * np.dot(wb1, wb1))
        self.assertLess(ke1, ke0)

        # 2) Model 2 (hertz_rigid) AM-AM: exact Delta P == 0 AND Delta L == 0 (was -0.00130947!)
        va2, wa2, vb2, wb2, fv, act2 = bm.hertz_am_am_pair_contact_numpy(
            xa, va0, wa0, 1.0, ma, Ia, xb, vb0, wb0, 1.0, mb, Ib, e_star=75.0, e_rest=0.25, mu_c=0.25, dt=0.01
        )
        self.assertTrue(act2)
        np.testing.assert_allclose(ma * va2 + mb * vb2, p0, atol=1e-13)
        l2 = np.cross(xa, ma * va2) + Ia * wa2 + np.cross(xb, mb * vb2) + Ib * wb2
        np.testing.assert_allclose(l2, l0, atol=1e-13)

        # 3) Boundary parity d == R active in CPU ref (matching Taichi dist2 <= ra * ra)
        _, _, _, _, act_b = bm.rigid_am_se_node_contact_numpy(
            1.0, [-1.0, 0.0, 0.0], [1.0, 0.0, 0.0], 50.0, 20.0, [0.0, 0.0, 0.0], [0.0, 0.0, 0.0], [0.0, 0.0, 0.0],
            1.0, mu_c=0.25, dt=1e-3, beta_pos=0.0,
        )
        self.assertTrue(act_b)

        # 4) Codex R1-06 periodic-seam asymmetric 5-point pure rigid rotation -> ke_int MUST be 0 (was 1.2452%!)
        pts_unw = np.array([
            [0.98, 0.50, 0.50],
            [0.99, 0.53, 0.50],
            [1.01, 0.49, 0.52],
            [1.03, 0.51, 0.48],
            [1.05, 0.52, 0.51],
        ], dtype=np.float64)
        c_true = np.mean(pts_unw, axis=0)
        v_cm_true = np.array([0.2, -0.1, 0.05])
        w_true = np.array([0.3, -0.7, 2.5])
        vels_true = v_cm_true[None, :] + np.cross(w_true[None, :], pts_unw - c_true[None, :])
        pts_wrap = pts_unw.copy()
        pts_wrap[:, 0] %= 1.0
        dec = bm.decompose_periodic_rigid_ke_numpy(pts_wrap, vels_true, mp_a=0.5, ly_box=1.0, lx_box=1.0)
        np.testing.assert_allclose(dec["v_cm"], v_cm_true, atol=1e-13)
        np.testing.assert_allclose(dec["w_a"], w_true, atol=1e-11)
        self.assertLess(dec["ke_int"], 1e-24)

    def test_r1_07_grid_origin_shift_preserves_packing_mass_height_and_gate(self):
        # 1) Shift parser accepts scalar, 1-list, 3-list and rejects invalid values
        self.assertEqual(bm.parse_grid_origin_shift_dx(0.5), (0.5, 0.5, 0.5))
        self.assertEqual(bm.parse_grid_origin_shift_dx([0.5]), (0.5, 0.5, 0.5))
        self.assertEqual(bm.parse_grid_origin_shift_dx([0.5, 0.25, 0.0]), (0.5, 0.25, 0.0))
        with self.assertRaises(ValueError):
            bm.parse_grid_origin_shift_dx([0.5, 0.5])
        with self.assertRaises(ValueError):
            bm.parse_grid_origin_shift_dx([1.5])

        # 2) Same packing, phase mass, and bed height between shift=0.0 and shift=0.5 at 6c; physical floor 0.50 um at 6c & 8c!
        st0 = bm.prepare_shifted_3way_initial_state(
            am_model="hard_rigid", lx_um=12.0, ly_um=12.0, lz_um=10.0, d_am_um=4.0, d_se_um=1.0,
            n_am_target=4, cells_per_d_se=6, seed=101, grid_origin_shift_dx=0.0,
        )
        st5 = bm.prepare_shifted_3way_initial_state(
            am_model="hard_rigid", lx_um=12.0, ly_um=12.0, lz_um=10.0, d_am_um=4.0, d_se_um=1.0,
            n_am_target=4, cells_per_d_se=6, seed=101, grid_origin_shift_dx=0.5,
        )
        st8 = bm.prepare_shifted_3way_initial_state(
            am_model="hard_rigid", lx_um=12.0, ly_um=12.0, lz_um=10.0, d_am_um=4.0, d_se_um=1.0,
            n_am_target=4, cells_per_d_se=8, seed=101, grid_origin_shift_dx=0.0,
        )
        self.assertEqual(st0["pack"]["pack_sha256"], st5["pack"]["pack_sha256"])
        self.assertEqual(st0["pack"]["pack_sha256"], st8["pack"]["pack_sha256"])
        self.assertEqual(st0["n_pts_se"], st5["n_pts_se"])
        self.assertAlmostEqual(st0["solid_vol_box"], st5["solid_vol_box"], places=12)
        self.assertAlmostEqual(st0["por0"], st5["por0"], places=5)
        self.assertAlmostEqual(st0["h_bed_init_um"], st5["h_bed_init_um"], places=4)
        self.assertAlmostEqual(st5["z_floor_box"] - st0["z_floor_box"], 0.5 * st0["dx"], places=12)
        # Physical unshifted floor is IDENTICAL (0.50000 um) across 6c and 8c!
        self.assertAlmostEqual(st0["z_floor_box"] * 12.0, 0.50, places=6)
        self.assertAlmostEqual(st8["z_floor_box"] * 12.0, 0.50, places=6)
        # Actual particle shift == (+0.5*dx, +0.5*dx, +0.5*dx)
        d_se = bm.mic_delta_xy(st5["se_pts_box"].astype(np.float64) - st0["se_pts_box"].astype(np.float64), 1.0, 1.0)
        np.testing.assert_allclose(d_se[:, 0], 0.5 * st0["dx"], atol=1e-5)
        np.testing.assert_allclose(d_se[:, 1], 0.5 * st0["dx"], atol=1e-5)
        np.testing.assert_allclose(d_se[:, 2], 0.5 * st0["dx"], atol=1e-5)

        # 3) Grid & shift sensitivity gate passes within tolerances and fails closed on ALL Codex R1A-R2 & R1A-R3 R1-07 counterexamples!
        base = dict(
            pack_sha256="a" * 64, seed=101, box_um=[20.0, 20.0, 18.0], d_am_um=6.0, d_se_um=1.0, am_model="hard_rigid",
            cells_per_d_se=6, grid=[120, 120, 120], dx_um=round(20.0 / 120.0, 5), grid_origin_shift_dx=[0.0, 0.0, 0.0],
            mu_se_se=0.0, mu_am_se=0.0, mu_am_am=0.25, hertz_e_rest=None, beta_pos=0.15,
            damp_load_dev_zeta=0.0, damp_unload_zeta=0.05, target_gpa=0.30, platen_mach=0.01,
            v_wall=0.06088976125, t_hold_phys=0.100000, nonfinite_count=0,
            detached=True, detach_stabilization_complete=True, recontact_after_detach=False,
            ke_am_over_wext_target=0.0005, ke_se_over_wext_target=0.0004,
            verdict=dict(u4_real_load_verified=True),
            trace=[dict(phase="load_target", step=1000, z_lid_um=15.0000)],
            phi_at_target=0.680, f_am_top_at_target=0.770,
            voxel_load=dict(
                fv_converged=True, se_percolating=True, downsample_used=1,
                dx_um=round(1.0 / 6.0, 6), vox_grid=[120, 120, 90], tau_grid=[120, 120, 90],
                contact_operator=bm.COMMON_CONTACT_OPERATOR_ID, se_grain_ids_valid=True,
                a_real_over_a_am=0.100, tau2_bulk_fv=1.80,
            ),
        )
        ref = json.loads(json.dumps(base))
        ref["cells_per_d_se"] = 8
        ref["grid"] = [160, 160, 156]
        ref["dx_um"] = 0.125
        ref["phi_at_target"] = 0.684
        ref["f_am_top_at_target"] = 0.785
        ref["voxel_load"].update(dx_um=0.125, vox_grid=[160, 160, 120], tau_grid=[160, 160, 120], a_real_over_a_am=0.112, tau2_bulk_fv=1.88)
        shf = json.loads(json.dumps(base))
        shf["grid_origin_shift_dx"] = [0.5, 0.5, 0.5]
        shf["phi_at_target"] = 0.682
        shf["f_am_top_at_target"] = 0.775
        shf["voxel_load"].update(a_real_over_a_am=0.106, tau2_bulk_fv=1.84)
        self.assertTrue(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref, res_shifted=shf)["grid_shift_gate_go"])

        # Negative controls (Codex R1A-R2 & R1A-R3 R1-07):
        # (a) Non-percolating shifted arm -> REJECT
        nonperc = json.loads(json.dumps(shf)); nonperc["voxel_load"].update(se_percolating=False, tau2_bulk_fv=None)
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref, res_shifted=nonperc)["grid_shift_gate_go"])
        # (b) Missing required 8c refined arm or missing shifted arm -> REJECT (NEVER GO!)
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=None, res_shifted=shf)["grid_shift_gate_go"])
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref, res_shifted=None)["grid_shift_gate_go"])
        # (c) Coarsening 6 -> 4c instead of registered 6 -> 8c -> REJECT
        ref_4c = json.loads(json.dumps(ref)); ref_4c["cells_per_d_se"] = 4
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_4c, res_shifted=shf)["grid_shift_gate_go"])
        # (d) Tiny 0.000001 dx shift instead of registered 0.5 dx -> REJECT
        shf_tiny = json.loads(json.dumps(shf)); shf_tiny["grid_origin_shift_dx"] = [1e-6, 1e-6, 1e-6]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref, res_shifted=shf_tiny)["grid_shift_gate_go"])
        # (e) Negative tau2_bulk_fv -> REJECT (NEVER skip check!)
        ref_negtau = json.loads(json.dumps(ref)); ref_negtau["voxel_load"]["tau2_bulk_fv"] = -1.80
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_negtau, res_shifted=shf)["grid_shift_gate_go"])
        # (f) 8c physical hold time 3/4 of 6c (from identical step count) -> REJECT
        ref_3q_hold = json.loads(json.dumps(ref)); ref_3q_hold["t_hold_phys"] = 0.075000
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_3q_hold, res_shifted=shf)["grid_shift_gate_go"])
        # (g) Codex R1A-R3 R1-07: nominal cells_per_d_se=8 stamped onto actual 6c (120x120 / dx=0.166667) data -> REJECT!
        ref_spoof_6c = json.loads(json.dumps(base))
        ref_spoof_6c["cells_per_d_se"] = 8
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_spoof_6c, res_shifted=shf)["grid_shift_gate_go"])
        # (h) Codex R1A-R3 R1-07: deleting voxel_load.dx_um & vox_grid on refined arm -> REJECT!
        ref_del_vg = json.loads(json.dumps(ref))
        ref_del_vg["voxel_load"].pop("dx_um"); ref_del_vg["voxel_load"].pop("vox_grid")
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_del_vg, res_shifted=shf)["grid_shift_gate_go"])
        # (i) Codex R1A-R3 R1-07: deleting grid_origin_shift_dx on base or refined -> REJECT (never default None -> 0!)
        base_nosh = json.loads(json.dumps(base)); base_nosh.pop("grid_origin_shift_dx")
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base_nosh, res_refined=ref, res_shifted=shf)["grid_shift_gate_go"])
        ref_nosh = json.loads(json.dumps(ref)); ref_nosh.pop("grid_origin_shift_dx")
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_nosh, res_shifted=shf)["grid_shift_gate_go"])
        # (j) Codex R1A-R3 adjacent P2: exact closed +0.5% hold-time boundary (0.100500 vs 0.100000) PASSES; 0.100510 FAILS!
        ref_th_eq = json.loads(json.dumps(ref)); ref_th_eq["t_hold_phys"] = 0.100500
        self.assertTrue(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_th_eq, res_shifted=shf)["grid_shift_gate_go"])
        ref_th_hi = json.loads(json.dumps(ref)); ref_th_hi["t_hold_phys"] = 0.100510
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_th_hi, res_shifted=shf)["grid_shift_gate_go"])
        # (k) Codex R1A-R4 R1-07 counterexamples: solver z=4, vox_z=1000 > solver_z, unchanged 6c solver z=120, or half v_wall -> REJECT!
        ref_z4 = json.loads(json.dumps(ref)); ref_z4["grid"] = [160, 160, 4]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_z4, res_shifted=shf)["grid_shift_gate_go"])
        ref_v1000 = json.loads(json.dumps(ref)); ref_v1000["voxel_load"]["vox_grid"] = [160, 160, 1000]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_v1000, res_shifted=shf)["grid_shift_gate_go"])
        ref_zsame = json.loads(json.dumps(ref)); ref_zsame["grid"] = [160, 160, 120]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_zsame, res_shifted=shf)["grid_shift_gate_go"])
        ref_vhalf = json.loads(json.dumps(ref)); ref_vhalf["v_wall"] = 0.5 * base["v_wall"]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_vhalf, res_shifted=shf)["grid_shift_gate_go"])
        # (l) Codex R1A-R5 R5-A02/R5-B02 counterexamples:
        #     - cropped vox_grid/tau_grid z=48 contradicting z_lid_um=15.0 (expected 120) -> REJECT!
        #     - vox_grid z=48 disagreeing with tau_grid z=120 at ds=1 -> REJECT!
        #     - missing trace/platen height or missing tau_grid -> REJECT!
        #     - consistent lower bed z_lid_um=11.8750 -> vox_grid=tau_grid=[160,160,95] -> PASS!
        #     - tiny box_um[0]=0.001 (nx_exp=0) -> clean HOLD without ZeroDivisionError!
        ref_crop48 = json.loads(json.dumps(ref))
        ref_crop48["voxel_load"]["vox_grid"] = [160, 160, 48]
        ref_crop48["voxel_load"]["tau_grid"] = [160, 160, 48]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_crop48, res_shifted=shf)["grid_shift_gate_go"])
        ref_v48_t120 = json.loads(json.dumps(ref))
        ref_v48_t120["voxel_load"]["vox_grid"] = [160, 160, 48]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_v48_t120, res_shifted=shf)["grid_shift_gate_go"])
        ref_notr = json.loads(json.dumps(ref)); ref_notr.pop("trace")
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_notr, res_shifted=shf)["grid_shift_gate_go"])
        ref_notg = json.loads(json.dumps(ref)); ref_notg["voxel_load"].pop("tau_grid")
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_notg, res_shifted=shf)["grid_shift_gate_go"])
        ref_lower_ok = json.loads(json.dumps(ref))
        ref_lower_ok["trace"] = [dict(phase="load_target", step=1000, z_lid_um=11.8750)]
        ref_lower_ok["voxel_load"]["vox_grid"] = [160, 160, 95]
        ref_lower_ok["voxel_load"]["tau_grid"] = [160, 160, 95]
        self.assertTrue(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_lower_ok, res_shifted=shf)["grid_shift_gate_go"])
        ref_tiny_box = json.loads(json.dumps(ref)); ref_tiny_box["box_um"] = [0.001, 20.0, 18.0]
        res_tiny = bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_tiny_box, res_shifted=shf)
        self.assertFalse(res_tiny["grid_shift_gate_go"])

        # (m) Codex R1A-R6 R6-A02: exact Decimal intersection of ALL height witnesses (trace 4dp, box pair 6dp,
        #     z_lid_load_target_um 6dp) + producer load_target_nz_expected + real 97-layer insulating FV control!
        def _stamp_8c_height(arm_rec, h_um):
            fl = 0.025
            top = fl + h_um / 20.0
            th = (top - fl) * 20.0
            arm_rec["z_floor_box"] = round(fl, 6)
            arm_rec["z_floor_um"] = round(fl * 20.0, 5)
            arm_rec["z_after_load_box"] = round(top, 6)
            arm_rec["z_lid_load_target_um"] = round(th, 6)
            arm_rec["trace"] = [dict(phase="load_target", step=1000, z_lid_um=round(th, 4))]
            nz_true = max(4, int(round((top - fl) / (1.0 / 160.0))))
            arm_rec["voxel_load"]["vox_grid"] = [160, 160, nz_true]
            arm_rec["voxel_load"]["tau_grid"] = [160, 160, nz_true]
            return nz_true

        # Real 4x4x97 periodic FV with last layer insulating: 97 -> HOLD (non-percolating), 96 -> HOLD (height forces 97)!
        mask97 = np.ones((4, 4, 97), dtype=bool)
        mask97[:, :, 96] = False
        fv97 = bm._solve_tau2_fv_numpy(mask97)
        fv96 = bm._solve_tau2_fv_numpy(mask97[:, :, :96])
        self.assertFalse(fv97["percolating"])
        self.assertTrue(fv96["percolating"] and fv96["converged"])
        base_fv = json.loads(json.dumps(base))
        shf_fv = json.loads(json.dumps(shf))
        t96 = round(1.0 / fv96["sigma_rel"], 4)
        base_fv["voxel_load"]["tau2_bulk_fv"] = t96
        shf_fv["voxel_load"]["tau2_bulk_fv"] = t96
        ref_fv97 = json.loads(json.dumps(ref))
        self.assertEqual(_stamp_8c_height(ref_fv97, 12.062501), 97)
        ref_fv97["voxel_load"]["se_percolating"] = False
        ref_fv97["voxel_load"]["tau2_bulk_fv"] = None
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base_fv, res_refined=ref_fv97, res_shifted=shf_fv)["grid_shift_gate_go"])
        ref_fv96 = json.loads(json.dumps(ref))
        _stamp_8c_height(ref_fv96, 12.062501)
        ref_fv96["voxel_load"]["vox_grid"] = [160, 160, 96]
        ref_fv96["voxel_load"]["tau_grid"] = [160, 160, 96]
        ref_fv96["voxel_load"]["se_percolating"] = True
        ref_fv96["voxel_load"]["tau2_bulk_fv"] = t96
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base_fv, res_refined=ref_fv96, res_shifted=shf_fv)["grid_shift_gate_go"])

        # All 4 precise boundary heights around 96.5 dx: true layer GO, adjacent layer HOLD!
        for h_b in (12.06248, 12.062499, 12.062501, 12.06252):
            r_ok = json.loads(json.dumps(ref))
            nz_b = _stamp_8c_height(r_ok, h_b)
            self.assertTrue(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_ok, res_shifted=shf)["grid_shift_gate_go"])
            r_opp = json.loads(json.dumps(r_ok))
            nz_opp = 97 if nz_b == 96 else 96
            r_opp["voxel_load"]["vox_grid"] = [160, 160, nz_opp]
            r_opp["voxel_load"]["tau_grid"] = [160, 160, nz_opp]
            self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_opp, res_shifted=shf)["grid_shift_gate_go"])

        # Trace-only 12.0625 (+/- 5e-5 um) legitimately spans {96, 97} and rejects {95, 98}!
        for nz_t, exp_t in ((95, False), (96, True), (97, True), (98, False)):
            r_tr = json.loads(json.dumps(ref))
            r_tr["trace"] = [dict(phase="load_target", step=1000, z_lid_um=12.0625)]
            r_tr["voxel_load"]["vox_grid"] = [160, 160, nz_t]
            r_tr["voxel_load"]["tau_grid"] = [160, 160, nz_t]
            self.assertEqual(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_tr, res_shifted=shf)["grid_shift_gate_go"], exp_t)

        # Contradictory stdout-shape (no trace, box=6 um, top=12 um, vox_z=48) & dangling z_after_load_box -> HOLD!
        r_std_bad = json.loads(json.dumps(ref))
        r_std_bad.pop("trace")
        r_std_bad["z_floor_box"] = 0.025
        r_std_bad["z_after_load_box"] = round(0.025 + 6.0 / 20.0, 6)
        r_std_bad["z_lid_load_target_um"] = 12.0
        r_std_bad["voxel_load"]["vox_grid"] = [160, 160, 48]
        r_std_bad["voxel_load"]["tau_grid"] = [160, 160, 48]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_std_bad, res_shifted=shf)["grid_shift_gate_go"])
        r_dangle = json.loads(json.dumps(ref))
        r_dangle["z_after_load_box"] = 0.775  # missing z_floor_box -> HOLD!
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_dangle, res_shifted=shf)["grid_shift_gate_go"])

        # Producer integer load_target_nz_expected pins exact boundary tie and rejects forged values!
        r_pin = json.loads(json.dumps(ref))
        r_pin["trace"] = [dict(phase="load_target", step=1000, z_lid_um=12.0625)]
        r_pin["z_lid_load_target_um"] = 12.062500
        r_pin["load_target_nz_expected"] = 97
        r_pin["voxel_load"]["vox_grid"] = [160, 160, 97]
        r_pin["voxel_load"]["tau_grid"] = [160, 160, 97]
        self.assertTrue(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_pin, res_shifted=shf)["grid_shift_gate_go"])
        r_pin_bad = json.loads(json.dumps(r_pin))
        r_pin_bad["voxel_load"]["vox_grid"] = [160, 160, 96]
        r_pin_bad["voxel_load"]["tau_grid"] = [160, 160, 96]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_pin_bad, res_shifted=shf)["grid_shift_gate_go"])
        r_pin_forged = json.loads(json.dumps(r_pin))
        r_pin_forged["load_target_nz_expected"] = 48
        r_pin_forged["voxel_load"]["vox_grid"] = [160, 160, 48]
        r_pin_forged["voxel_load"]["tau_grid"] = [160, 160, 48]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_pin_forged, res_shifted=shf)["grid_shift_gate_go"])

        # (n) Codex R1A-R6 R6-A01: grid_shift_gate also keeps a_real_over_a_am diagnostic_only!
        ref_big_ar = json.loads(json.dumps(ref))
        ref_big_ar["voxel_load"]["a_real_over_a_am"] = 0.550
        res_gs_ar = bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_big_ar, res_shifted=shf)
        self.assertTrue(res_gs_ar["grid_shift_gate_go"])
        self.assertFalse(res_gs_ar["contact_area_gated"])
        self.assertEqual(res_gs_ar["contact_area_role"], "diagnostic_only")
        self.assertAlmostEqual(res_gs_ar["grid_refinement"]["d_areal_abs_diagnostic"], 0.450, places=5)
        self.assertNotIn("d_areal_abs", res_gs_ar["grid_refinement"])

        # (o) Codex R1A-R7 R7-A01: exact even half-cell endpoint [95.5, 95.50032] -> ONLY 96 (reject 95!),
        #     [96.49968, 96.5] -> ONLY 96 (reject 97!), plus joint physical floor intersection (z_floor_box & z_floor_um)!
        mask96 = np.ones((4, 4, 96), dtype=bool)
        mask96[:, :, 95] = False
        fv96_full = bm._solve_tau2_fv_numpy(mask96)
        fv95_pref = bm._solve_tau2_fv_numpy(mask96[:, :, :95])
        self.assertFalse(fv96_full["percolating"])
        self.assertTrue(fv95_pref["percolating"] and fv95_pref["converged"])
        t95 = round(1.0 / fv95_pref["sigma_rel"], 4)
        base_fv96 = json.loads(json.dumps(base)); base_fv96["voxel_load"]["tau2_bulk_fv"] = t95
        shf_fv96 = json.loads(json.dumps(shf)); shf_fv96["voxel_load"]["tau2_bulk_fv"] = t95
        ref_ev95 = json.loads(json.dumps(ref))
        _stamp_8c_height(ref_ev95, 11.93752)
        ref_ev95.pop("z_lid_load_target_um")
        ref_ev95["voxel_load"]["vox_grid"] = [160, 160, 95]
        ref_ev95["voxel_load"]["tau_grid"] = [160, 160, 95]
        ref_ev95["voxel_load"]["se_percolating"] = True
        ref_ev95["voxel_load"]["tau2_bulk_fv"] = t95
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base_fv96, res_refined=ref_ev95, res_shifted=shf_fv96)["grid_shift_gate_go"])
        ref_ev97 = json.loads(json.dumps(ref))
        _stamp_8c_height(ref_ev97, 12.06248)
        ref_ev97.pop("z_lid_load_target_um")
        ref_ev97["voxel_load"]["vox_grid"] = [160, 160, 97]
        ref_ev97["voxel_load"]["tau_grid"] = [160, 160, 97]
        self.assertFalse(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=ref_ev97, res_shifted=shf)["grid_shift_gate_go"])

        # Shared floor intersection: z_floor_box=0.025 & z_floor_um=0.50000 -> floor in [0.499995, 0.500005];
        # top=0.621875 agrees with 11.937500 (GO), while top=0.621876 gives geom [11.937505, 11.937535] disjoint from 11.937500 (HOLD)!
        for top_b, exp_shared in ((0.621875, True), (0.621876, False)):
            r_sh = json.loads(json.dumps(ref))
            r_sh["z_floor_box"] = 0.025
            r_sh["z_floor_um"] = 0.50000
            r_sh["z_after_load_box"] = top_b
            r_sh["z_lid_load_target_um"] = 11.937500
            r_sh["trace"] = [dict(phase="load_target", step=1000, z_lid_um=11.9375)]
            r_sh["load_target_nz_expected"] = 96
            r_sh["voxel_load"]["vox_grid"] = [160, 160, 96]
            r_sh["voxel_load"]["tau_grid"] = [160, 160, 96]
            self.assertEqual(bm.evaluate_grid_and_shift_sensitivity(base, res_refined=r_sh, res_shifted=shf)["grid_shift_gate_go"], exp_shared)

    def test_w1c_01_bspline_overhang_se_voxel_gid_fill_and_r1_03_preserved(self):
        """W1C-01: coarse SE voxels filled by B-spline N_2 spill with 0 points inside floor bin get exact permutation-invariant grain IDs."""
        # Construct an 8x8x8 box where coarse voxel (4, 4, 4) has ZERO point centers inside [0.50, 0.625)^3
        # yet receives occ_se >= 0.5 via B-spline N_2 spill from dense grain-145 points just outside x=0.50 and x=0.625,
        # plus weaker spill from grain-200 on one side (grain-145 must win deterministically regardless of point order).
        nx = 8
        dx = 1.0 / nx
        h_sub = dx / 2.0
        pts_list = []
        gids_list = []
        # Full percolating z-column at (1, 1, 0..7) so FV solver also runs cleanly
        for iz in range(nx):
            for ox in (0.25, 0.75):
                for oy in (0.25, 0.75):
                    for oz in (0.25, 0.75):
                        pts_list.append([(1 + ox) * dx, (1 + oy) * dx, (iz + oz) * dx])
                        gids_list.append(7)
        # Surround coarse voxel (4, 4, 4) on x=4-eps and x=5+eps faces (strictly OUTSIDE [4*dx, 5*dx)!) with grain 145
        for oy in (0.25, 0.75):
            for oz in (0.25, 0.75):
                # Just left of x=4*dx and just right of x=5*dx -> spills heavy N_2 weight into (4,4,4) subcells!
                for _rep in range(3):
                    pts_list.append([4.0 * dx - 0.05 * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids_list.append(145)
                    pts_list.append([5.0 * dx + 0.05 * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids_list.append(145)
        # Add 1 weaker neighbor point of grain 200 on y-face
        pts_list.append([4.5 * dx, 4.0 * dx - 0.1 * h_sub, 4.5 * dx])
        gids_list.append(200)

        se_pts = np.asarray(pts_list, dtype=np.float64)
        se_gids = np.asarray(gids_list, dtype=np.int64)
        pvol_se = h_sub ** 3

        # Verify raw floor binning indeed leaves voxel (4, 4, 4) empty (-1)!
        ix = np.floor(se_pts[:, 0] * nx).astype(np.int32) % nx
        iy = np.floor(se_pts[:, 1] * nx).astype(np.int32) % nx
        iz = np.floor(se_pts[:, 2] / dx).astype(np.int32)
        raw_gid = bm.assign_voxel_se_grain_ids_invariant(ix, iy, iz, se_gids, (nx, nx, nx))
        self.assertEqual(int(raw_gid[4, 4, 4]), -1)

        # W1C-01: compute_voxel_metrics_and_tau2 resolves (4,4,4) to grain 145, se_grain_ids_valid=True, r_gb>0 succeeds!
        res1 = bm.compute_voxel_metrics_and_tau2(
            se_pts, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0,
            downsample=1, r_gb=2.0, se_grain_ids_pts=se_gids, pvol_se_box=pvol_se, return_vox=True,
        )
        self.assertTrue(res1["se_grain_ids_valid"])
        self.assertGreaterEqual(res1["n_se_vox_gid_bspline_filled"], 1)
        self.assertEqual(int(res1["_vox"][4, 4, 4]), bm.SID_SE)
        self.assertEqual(int(res1["_vox_se_gid"][4, 4, 4]), 145)
        self.assertTrue(res1["fv_converged"])

        # Bitwise permutation invariance across reversed & randomly permuted point orders
        rng = np.random.default_rng(20261204)
        for perm in (np.arange(len(se_pts) - 1, -1, -1), rng.permutation(len(se_pts)), rng.permutation(len(se_pts))):
            res_p = bm.compute_voxel_metrics_and_tau2(
                se_pts[perm], np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0,
                downsample=1, r_gb=2.0, se_grain_ids_pts=se_gids[perm], pvol_se_box=pvol_se, return_vox=True,
            )
            self.assertTrue(np.array_equal(res1["_vox_se_gid"], res_p["_vox_se_gid"]))
            self.assertEqual(res1["n_se_vox_gid_bspline_filled"], res_p["n_se_vox_gid_bspline_filled"])

        # Symmetric tie-break (dyadic 1/16 h_sub -> exact IEEE-754 tie): equal weights from grain 90 and grain 30 -> smallest grain ID (30) MUST win regardless of order!
        pts_tie = []
        gids_tie = []
        for oy in (0.25, 0.75):
            for oz in (0.25, 0.75):
                for _rep in range(3):
                    pts_tie.append([4.0 * dx - 0.0625 * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids_tie.append(90)
                    pts_tie.append([5.0 * dx + 0.0625 * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids_tie.append(30)
        se_t = np.asarray(pts_tie, dtype=np.float64)
        gid_t = np.asarray(gids_tie, dtype=np.int64)
        rt1 = bm.compute_voxel_metrics_and_tau2(se_t, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, se_grain_ids_pts=gid_t, pvol_se_box=pvol_se, return_vox=True)
        rt2 = bm.compute_voxel_metrics_and_tau2(se_t[::-1], np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, se_grain_ids_pts=gid_t[::-1], pvol_se_box=pvol_se, return_vox=True)
        self.assertEqual(int(rt1["_vox_se_gid"][4, 4, 4]), 30)
        self.assertTrue(np.array_equal(rt1["_vox_se_gid"], rt2["_vox_se_gid"]))

        # Fail-closed R1-03 preserved: missing se_grain_ids_pts or negative point grain IDs STILL raise ValueError!
        with self.assertRaises(ValueError):
            bm.compute_voxel_metrics_and_tau2(se_pts, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, r_gb=1.0, se_grain_ids_pts=None, pvol_se_box=pvol_se)
        bad_g = se_gids.copy(); bad_g[0] = -1
        with self.assertRaises(ValueError):
            bm.compute_voxel_metrics_and_tau2(se_pts, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, r_gb=1.0, se_grain_ids_pts=bad_g, pvol_se_box=pvol_se)

    def test_w1c_02_resolution_independent_physical_clock_schedule(self):
        """W1C-02: 6c, 8c, and 12c MUST share identical physical hold/unload/detach durations across all 3 AM models."""
        ref_6c = bm.compute_3way_physical_clock_schedule(
            am_model="hard_rigid", lx_um=20.0, d_se_um=1.0, cells_per_d_se=6,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.005,
        )
        # 6c reference clock MUST stay bit-identical to dt_se_ref
        self.assertEqual(ref_6c["dt_clock_ref"], ref_6c["dt_se_ref"])

        for mod in ("hard_rigid", "hertz_rigid", "full_mpm"):
            for cells in (6, 8, 12):
                clk = bm.compute_3way_physical_clock_schedule(
                    am_model=mod, lx_um=20.0, d_se_um=1.0, cells_per_d_se=cells,
                    e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.005,
                )
                # Actual CFL dt MUST shrink inversely with cells_per_d_se (stability preserved!)
                self.assertAlmostEqual(clk["dt_se_ref"] / ref_6c["dt_se_ref"], 6.0 / float(cells), places=12)
                # Physical targets MUST be bit-identical across 6c, 8c, 12c and across all 3 models!
                self.assertEqual(clk["dt_clock_ref"], ref_6c["dt_clock_ref"])
                self.assertEqual(clk["hold_time_phys_target"], ref_6c["hold_time_phys_target"])
                self.assertEqual(clk["unload_travel_box_cap"], ref_6c["unload_travel_box_cap"])
                self.assertEqual(clk["detach_confirm_phys_target"], ref_6c["detach_confirm_phys_target"])
                self.assertEqual(clk["detach_stab_phys_target"], ref_6c["detach_stab_phys_target"])
                # Actual rounded integer-step hold time MUST satisfy the R1-06/R1-07 <= 0.5% gate against 6c!
                t_hold_actual = clk["hold_steps_eff"] * clk["dt"]
                self.assertTrue(bm._dec_rel_le(round(t_hold_actual, 6), round(ref_6c["hold_time_phys_target"], 6), "0.005"))

    def test_w1c_m3_quasistatic_gate_multiseed_summary_and_clis(self):
        """Wave 1C evaluators (EVAL_M3_QS, EVAL_M3_SEEDS, EVAL_GRID_SHIFT, VERIFY_WAVE1C_*): W1C-R1-01..06 gates."""
        def _mk_m3(
            name="w1c_m3_mu25_v005_s101",
            seed=101,
            pack_sha="a" * 64,
            mu_am_se=0.25,
            mach=0.005,
            v_wall=0.03044488,
            phi=0.688,
            fam=0.752,
            tau2=43.28,
            cells=6,
            shift=(0.0, 0.0, 0.0),
            p_top=0.31000,
            p_bot=0.30500,
            k_am=4,
            k_se=8,
            n_fields=12,
        ):
            nx = int(round(20.0 * cells))
            nz_s = 121 if cells == 6 else 158
            nz_v = int(round(12.0 * cells))
            return dict(
                name=name,
                status="AM_3WAY_PASS",
                reached_target=True,
                pack_sha256=pack_sha, seed=seed, box_um=[20.0, 20.0, 18.0], d_am_um=6.0, d_se_um=1.0,
                am_model="full_mpm", cells_per_d_se=cells, grid=[nx, nx, nz_s], dx_um=round(20.0 / nx, 5),
                grid_origin_shift_dx=list(shift), mu_se_se=0.0, mu_am_se=mu_am_se, mu_am_am=0.25,
                k_am=k_am, k_se=k_se, n_fields=n_fields,
                e_se_gpa=22.06, nu_se=0.36, sigma_y_se_gpa=0.30, e_am_gpa=140.0, nu_am=0.25,
                damp_load_dev_zeta=0.0, damp_unload_zeta=0.05, target_gpa=0.30,
                platen_mach=mach, v_wall=v_wall, t_hold_phys=0.109487, nonfinite_count=0,
                detached=True, detach_stabilization_complete=True, recontact_after_detach=False,
                ke_am_over_wext_target=0.0052, ke_se_over_wext_target=0.0031,
                z_bed_load_um=12.0000, z_bed_unload_um=13.3200,
                springback_pct=11.0, verdict=dict(u4_real_load_verified=True),
                p_top_at_target_gpa=p_top, p_bot_at_target_gpa=p_bot,
                trace=[dict(phase="load_target", step=58000, z_lid_um=12.0000, p_top_gpa=p_top, p_bot_gpa=p_bot)],
                z_floor_box=0.025, z_floor_um=0.50000, z_after_load_box=0.625,
                z_lid_load_target_um=12.000000, load_target_nz_expected=nz_v,
                phi_at_target=phi, f_am_top_at_target=fam,
                voxel_load=dict(
                    fv_converged=True, se_percolating=True, downsample_used=1,
                    am_vox_source="deformed_mpm_points", dx_um=round(20.0 / nx, 6),
                    vox_grid=[nx, nx, nz_v], tau_grid=[nx, nx, nz_v],
                    contact_operator=bm.COMMON_CONTACT_OPERATOR_ID, contact_area_role="diagnostic_only",
                    se_grain_ids_valid=True, n_se_vox_gid_bspline_filled=1,
                    a_real_over_a_am=0.00042, tau2_bulk_fv=tau2,
                ),
            )

        # 1) EVAL_M3_QS positive controls (primary mu25, primary mu00, aux v010->v005) + negative controls
        a_v = _mk_m3(name="w1c_m3_mu25_v005_s101", mach=0.005, v_wall=0.03044488, phi=0.6880, fam=0.7520, tau2=44.50)
        a_vh = _mk_m3(name="w1c_m3_mu25_v0025_s101", mach=0.0025, v_wall=0.01522244, phi=0.6850, fam=0.7400, tau2=43.00)
        qv_ok = bm.evaluate_m3_quasistatic_gate(a_v, a_vh, require_exact_arm_names=True)
        self.assertTrue(qv_ok["m3_quasistatic_go"], qv_ok)
        self.assertEqual(qv_ok["qs_pair_role"], "primary_mu25")
        self.assertFalse(qv_ok["is_auxiliary_pair"])
        self.assertFalse(qv_ok["contact_area_gated"])
        self.assertEqual(qv_ok["contact_area_role"], "diagnostic_only")

        # Auxiliary v010->v005 role allowed explicitly & tagged is_auxiliary_pair=True
        a_v10 = _mk_m3(name="w1c_m3_mu25_v010_s101", mach=0.010, v_wall=0.06088976, phi=0.6890, fam=0.7550, tau2=45.00)
        qv_aux = bm.evaluate_m3_quasistatic_gate(a_v10, a_v, pair_role="aux_mu25_v010_v005", require_exact_arm_names=True)
        self.assertTrue(qv_aux["m3_quasistatic_go"], qv_aux)
        self.assertEqual(qv_aux["qs_pair_role"], "aux_mu25_v010_v005")
        self.assertTrue(qv_aux["is_auxiliary_pair"])

        # Primary mu=0.0 pair allowed
        a_m0_v = _mk_m3(name="w1c_m3_mu00_v005_s101", mu_am_se=0.0, mach=0.005, v_wall=0.03044488, phi=0.6880, fam=0.7620, tau2=58.00)
        a_m0_vh = _mk_m3(name="w1c_m3_mu00_v0025_s101", mu_am_se=0.0, mach=0.0025, v_wall=0.01522244, phi=0.6850, fam=0.7550, tau2=56.50)
        qv_m0 = bm.evaluate_m3_quasistatic_gate(a_m0_v, a_m0_vh, require_exact_arm_names=True)
        self.assertTrue(qv_m0["m3_quasistatic_go"], qv_m0)
        self.assertEqual(qv_m0["qs_pair_role"], "primary_mu00")

        # Exact Decimal strict '<' boundaries
        a_eq_phi = json.loads(json.dumps(a_v)); a_eq_phi["phi_at_target"] = 0.6950
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_eq_phi, a_vh)["m3_quasistatic_go"])
        a_eq_t = json.loads(json.dumps(a_v)); a_eq_t["voxel_load"]["tau2_bulk_fv"] = 45.15  # (45.15-43.00)/43.00 == 0.05
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_eq_t, a_vh)["m3_quasistatic_go"])

        # W1C-R1-05: negative, zero, and 0.01 KE/W_ext boundaries on BOTH AM and SE!
        for ke_key in ("ke_am_over_wext_target", "ke_se_over_wext_target"):
            a_neg = json.loads(json.dumps(a_v)); a_neg[ke_key] = -0.1
            self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_neg, a_vh)["m3_quasistatic_go"])
            a_zero = json.loads(json.dumps(a_v)); a_zero[ke_key] = 0.0
            self.assertTrue(bm.evaluate_m3_quasistatic_gate(a_zero, a_vh)["m3_quasistatic_go"])
            a_lim = json.loads(json.dumps(a_v)); a_lim[ke_key] = 0.01
            self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_lim, a_vh)["m3_quasistatic_go"])

        # W1C-R1-04: 0.30 vs 0.60 GPa achieved pressure mismatch -> REJECT! (and 0.30 vs 0.335 GPa pair diff >10% -> REJECT!)
        a_p60 = _mk_m3(name="w1c_m3_mu25_v0025_s101", mach=0.0025, v_wall=0.01522244, phi=0.6850, fam=0.7400, tau2=43.00, p_top=0.60, p_bot=0.60)
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_v, a_p60)["m3_quasistatic_go"])
        a_p30 = _mk_m3(name="w1c_m3_mu25_v005_s101", mach=0.005, v_wall=0.03044488, phi=0.6880, fam=0.7520, tau2=44.50, p_top=0.300, p_bot=0.300)
        a_p335 = _mk_m3(name="w1c_m3_mu25_v0025_s101", mach=0.0025, v_wall=0.01522244, phi=0.6850, fam=0.7400, tau2=43.00, p_top=0.335, p_bot=0.335)
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_p30, a_p335)["m3_quasistatic_go"])

        # W1C-R1-02: field counts changed (k_se 8->1, n_fields 12->5) -> REJECT!
        a_bad_f = json.loads(json.dumps(a_v)); a_bad_f["k_se"] = 1; a_bad_f["n_fields"] = 5
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_bad_f, a_vh)["m3_quasistatic_go"])

        # Wrong speed ratio / non-full_mpm -> REJECT!
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_v, a_v)["m3_quasistatic_go"])
        a_m1 = json.loads(json.dumps(a_v)); a_m1["am_model"] = "hard_rigid"
        self.assertFalse(bm.evaluate_m3_quasistatic_gate(a_m1, a_vh)["m3_quasistatic_go"])
        # Large a_real_over_a_am delta stays diagnostic_only (still GO!)
        a_ar = json.loads(json.dumps(a_v)); a_ar["voxel_load"]["a_real_over_a_am"] = 0.90
        qv_ar = bm.evaluate_m3_quasistatic_gate(a_ar, a_vh)
        self.assertTrue(qv_ar["m3_quasistatic_go"])
        self.assertAlmostEqual(qv_ar["d_areal_abs_diagnostic"], 0.89958, places=5)

        # 2) EVAL_M3_SEEDS positive control + W1C-R1-02/03/04/05 counterexamples
        s101 = _mk_m3(name="w1c_m3_mu25_v005_s101", seed=101, pack_sha="1a" * 32, phi=0.688, fam=0.752, tau2=43.28)
        s202 = _mk_m3(name="w1c_m3_mu25_v005_s202", seed=202, pack_sha="2b" * 32, phi=0.691, fam=0.745, tau2=46.10)
        s303 = _mk_m3(name="w1c_m3_mu25_v005_s303", seed=303, pack_sha="3c" * 32, phi=0.685, fam=0.760, tau2=41.90)
        ms_ok = bm.evaluate_m3_multiseed_summary([s303, s101, s202], require_exact_arm_names=True)
        self.assertTrue(ms_ok["m3_multiseed_valid"], ms_ok)
        self.assertEqual([r["seed"] for r in ms_ok["per_seed"]], [101, 202, 303])
        self.assertAlmostEqual(ms_ok["summary"]["phi_at_target"]["mean"], 0.688, places=5)
        self.assertFalse(ms_ok["contact_area_gated"])

        # Duplicate seed / exact duplicate pack_sha256 -> INVALID & summary=None
        self.assertIsNone(bm.evaluate_m3_multiseed_summary([s101, s101, s303])["summary"])
        s202_dup = json.loads(json.dumps(s202)); s202_dup["pack_sha256"] = s101["pack_sha256"]
        self.assertIsNone(bm.evaluate_m3_multiseed_summary([s101, s202_dup, s303])["summary"])
        # W1C-R1-03: UPPERCASE duplicate of s202's pack_sha256 placed in s303 -> INVALID & summary=None!
        s303_upper = json.loads(json.dumps(s303)); s303_upper["pack_sha256"] = s202["pack_sha256"].upper()
        ms_up = bm.evaluate_m3_multiseed_summary([s101, s202, s303_upper])
        self.assertFalse(ms_up["m3_multiseed_valid"])
        self.assertIsNone(ms_up["summary"])
        # W1C-R1-02: ALL 3 seeds at Mach 0.010 instead of registered 0.005 -> INVALID & summary=None!
        s101_m10 = _mk_m3(name="w1c_m3_mu25_v005_s101", seed=101, pack_sha="1a" * 32, mach=0.010, v_wall=0.06088976)
        s202_m10 = _mk_m3(name="w1c_m3_mu25_v005_s202", seed=202, pack_sha="2b" * 32, mach=0.010, v_wall=0.06088976)
        s303_m10 = _mk_m3(name="w1c_m3_mu25_v005_s303", seed=303, pack_sha="3c" * 32, mach=0.010, v_wall=0.06088976)
        ms_m10 = bm.evaluate_m3_multiseed_summary([s101_m10, s202_m10, s303_m10])
        self.assertFalse(ms_m10["m3_multiseed_valid"])
        self.assertIsNone(ms_m10["summary"])
        # W1C-R1-02: field config altered on one seed -> INVALID & summary=None!
        s303_f = json.loads(json.dumps(s303)); s303_f["k_se"] = 1; s303_f["n_fields"] = 5
        self.assertIsNone(bm.evaluate_m3_multiseed_summary([s101, s202, s303_f])["summary"])

        # 3) Public CLIs (EVAL_M3_QS, EVAL_M3_SEEDS, EVAL_GRID_SHIFT) + W1C-R1-02 GRID counterexamples + W1C-R1-01 VERIFY_WAVE1C_*!
        a_8c = _mk_m3(name="w1c_m3_mu25_v005_8c", cells=8, phi=0.690, fam=0.758, tau2=44.80)
        a_sh = _mk_m3(name="w1c_m3_mu25_v005_6c_sh05", cells=6, shift=(0.5, 0.5, 0.5), phi=0.689, fam=0.755, tau2=43.80)
        with tempfile.TemporaryDirectory(prefix="w1c_cli_") as td:
            tp = Path(td)
            for fn, obj in (("v.json", a_v), ("vh.json", a_vh), ("s1.json", s101), ("s2.json", s202), ("s3.json", s303), ("r8.json", a_8c), ("sh.json", a_sh)):
                (tp / fn).write_text(json.dumps(obj), encoding="utf-8")
            self.assertEqual(bm.main(["EVAL_M3_QS", "--arm-v", str(tp / "v.json"), "--arm-vhalf", str(tp / "vh.json"), "--pair-role", "primary_mu25", "--strict-arm-names", "--out", str(tp / "qs.json")]), 0)
            self.assertEqual(bm.main(["EVAL_M3_SEEDS", "--arms", str(tp / "s1.json"), str(tp / "s2.json"), str(tp / "s3.json"), "--strict-arm-names", "--out", str(tp / "ms.json")]), 0)
            self.assertEqual(bm.main(["EVAL_GRID_SHIFT", "--base", str(tp / "v.json"), "--refined", str(tp / "r8.json"), "--shifted", str(tp / "sh.json"), "--strict-arm-names", "--out", str(tp / "gs.json")]), 0)
            self.assertTrue(json.loads((tp / "qs.json").read_text(encoding="utf-8"))["quasistatic_verdict"]["m3_quasistatic_go"])
            self.assertTrue(json.loads((tp / "ms.json").read_text(encoding="utf-8"))["multiseed_summary"]["m3_multiseed_valid"])
            self.assertTrue(json.loads((tp / "gs.json").read_text(encoding="utf-8"))["grid_shift_verdict"]["grid_shift_gate_go"])

            # W1C-R1-02: EVAL_GRID_SHIFT rejects 3 hard_rigid arms AND rejects refined arm with rigid voxel source AND rejects k_se=1/n_fields=5!
            for tag_bad, mod_fn in (
                ("rigid_all", lambda b, r, s: [x.update(am_model="hard_rigid") or x["voxel_load"].update(am_vox_source="common_subcell_rigid_spheres") for x in (b, r, s)]),
                ("rigid_vox_refined", lambda b, r, s: r["voxel_load"].update(am_vox_source="common_subcell_rigid_spheres")),
                ("bad_fields_refined", lambda b, r, s: r.update(k_se=1, n_fields=5)),
            ):
                b_c, r_c, s_c = json.loads(json.dumps(a_v)), json.loads(json.dumps(a_8c)), json.loads(json.dumps(a_sh))
                mod_fn(b_c, r_c, s_c)
                (tp / f"b_{tag_bad}.json").write_text(json.dumps(b_c), encoding="utf-8")
                (tp / f"r_{tag_bad}.json").write_text(json.dumps(r_c), encoding="utf-8")
                (tp / f"s_{tag_bad}.json").write_text(json.dumps(s_c), encoding="utf-8")
                rc_bad = bm.main(["EVAL_GRID_SHIFT", "--base", str(tp / f"b_{tag_bad}.json"), "--refined", str(tp / f"r_{tag_bad}.json"), "--shifted", str(tp / f"s_{tag_bad}.json")])
                self.assertEqual(rc_bad, 1, f"EVAL_GRID_SHIFT must reject {tag_bad}")

            # W1C-R1-01: VERIFY_WAVE1C_ARM rejects 0-byte pairs & mismatched NPZ, accepts valid bound JSON+NPZ!
            (tp / "zero.json").write_bytes(b"")
            (tp / "zero.npz").write_bytes(b"")
            self.assertEqual(bm.main(["VERIFY_WAVE1C_ARM", "--arm-name", "w1c_m3_mu25_v005_s101", "--json", str(tp / "zero.json"), "--npz", str(tp / "zero.npz")]), 1)
            good_npz = tp / "v.npz"
            np.savez(
                good_npz,
                se_pts_load=np.ones((4, 3), dtype=np.float64) * 0.5,
                se_pts_ul=np.ones((4, 3), dtype=np.float64) * 0.5,
                se_gids=np.arange(4, dtype=np.int64),
                am_pts_load=np.ones((4, 3), dtype=np.float64) * 0.5,
                am_pts_ul=np.ones((4, 3), dtype=np.float64) * 0.5,
                sid_vox_load=np.zeros((120, 120, 72), dtype=np.uint8),
                vox_se_gid_load=np.full((120, 120, 72), -1, dtype=np.int64),
                pack_sha256=np.array(a_v["pack_sha256"]),
                seed=np.array(101, dtype=np.int64),
                am_model=np.array("full_mpm"),
                arm_name=np.array("w1c_m3_mu25_v005_s101"),
                mu_am_se=np.array([0.25], dtype=np.float64),
                platen_mach=np.array([0.005], dtype=np.float64),
                cells_per_d_se=np.array([6], dtype=np.int32),
                z_after_load=np.array([0.625], dtype=np.float64),
                z_floor_box=np.array([0.025], dtype=np.float64),
                z_bed_load_um=np.array([12.0], dtype=np.float64),
                z_bed_ul_um=np.array([13.32], dtype=np.float64),
                dx=np.array([1.0 / 120.0], dtype=np.float64),
                lx_um=np.array([20.0], dtype=np.float64),
                ly_um=np.array([20.0], dtype=np.float64),
                lz_um=np.array([18.0], dtype=np.float64),
                grid_origin_shift_dx=np.array([0.0, 0.0, 0.0], dtype=np.float64),
                nx=np.array(120, dtype=np.int64),
                ny=np.array(120, dtype=np.int64),
            )
            a_v_bound = dict(a_v, state_npz_sha256=bm._sha256_file_hex(good_npz))
            (tp / "v_bound.json").write_text(json.dumps(a_v_bound), encoding="utf-8")
            self.assertEqual(bm.main(["VERIFY_WAVE1C_ARM", "--arm-name", "w1c_m3_mu25_v005_s101", "--json", str(tp / "v_bound.json"), "--npz", str(good_npz)]), 0)
            # Wrong arm-name role -> REJECT
            self.assertEqual(bm.main(["VERIFY_WAVE1C_ARM", "--arm-name", "w1c_m3_mu25_v005_s202", "--json", str(tp / "v_bound.json"), "--npz", str(good_npz)]), 1)

            # W1C-R1-01/R2-B: VERIFY_WAVE1C_EVAL distinguishes GO (rc=0), SCIENTIFIC_HOLD (rc=1 + valid structured JSON), and TECH_ERROR (missing/unstructured/tech_reasons/rc=23)
            self.assertEqual(bm.main(["VERIFY_WAVE1C_EVAL", "--kind", "qs", "--json", str(tp / "qs.json"), "--rc", "0"]), 0)
            (tp / "qs_hold.json").write_text(json.dumps({"quasistatic_verdict": {"m3_quasistatic_go": False, "outcome_class": "SCIENTIFIC_HOLD", "technical_error_reasons": [], "scientific_hold_reasons": ["arm_v_ke_am_over_wext=0.035000_out_of_[0,0.01)"]}}), encoding="utf-8")
            self.assertEqual(bm.main(["VERIFY_WAVE1C_EVAL", "--kind", "qs", "--json", str(tp / "qs_hold.json"), "--rc", "1"]), 0)
            self.assertEqual(bm.main(["VERIFY_WAVE1C_EVAL", "--kind", "qs", "--json", str(tp / "missing.json"), "--rc", "1"]), 1)
            self.assertEqual(bm.main(["VERIFY_WAVE1C_EVAL", "--kind", "qs", "--json", str(tp / "qs_hold.json"), "--rc", "23"]), 1)

    def test_w1c_r2_a_to_e_closures_npz_binding_tech_vs_sci_vwall_trace_boundary_scope(self):
        """Codex Wave 1C R2 closures: R2-A (NPZ SHA+meta+height swap), R2-B (missing springback TECH_ERROR vs SCI_HOLD), R2-C (doubled v_wall), R2-D (Decimal <=2e-5), R2-E (scope label contradiction)."""
        clk005 = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=6,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.005,
        )
        clk0025 = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=6,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.0025,
        )
        vw005 = float(clk005["v_wall"])
        vw0025 = float(clk0025["v_wall"])

        def _mk(name, seed=101, psha="1a" * 32, mu=0.25, mach=0.005, vw=None, cells=6, sh=(0.0, 0.0, 0.0), p_top=0.30000, p_bot=0.30000, tr_pt=None, tr_pb=None, zal=0.564187):
            nx = 20 * cells
            nz_s = 121 if cells == 6 else 158
            nz_v = int(round((zal - 0.025) * 20.0 * cells))
            z_lid_um = round((zal - 0.025) * 20.0, 6)
            return dict(
                label=bm.LABEL_DEFAULT, physics_result=False, stage3_go=False, three_dimensional_go=False,
                name=name, status="AM_3WAY_PASS", reached_target=True,
                pack_sha256=psha, seed=seed, box_um=[20.0, 20.0, 18.0], d_am_um=6.0, d_se_um=1.0,
                am_model="full_mpm", cells_per_d_se=cells, grid=[nx, nx, nz_s], dx_um=round(20.0 / nx, 5),
                grid_origin_shift_dx=list(sh), mu_se_se=0.0, mu_am_se=mu, mu_am_am=0.25,
                k_am=4, k_se=8, n_fields=12,
                e_se_gpa=22.06, nu_se=0.36, sigma_y_se_gpa=0.30, e_am_gpa=140.0, nu_am=0.25,
                damp_load_dev_zeta=0.0, damp_unload_zeta=0.05, target_gpa=0.30,
                platen_mach=mach, v_wall=(vw005 if vw is None else vw), t_hold_phys=0.109487, nonfinite_count=0,
                detached=True, detach_stabilization_complete=True, recontact_after_detach=False,
                ke_am_over_wext_target=0.005, ke_se_over_wext_target=0.003,
                z_bed_load_um=12.0000, z_bed_unload_um=13.3200,
                springback_pct=11.0, verdict=dict(u4_real_load_verified=True),
                p_top_at_target_gpa=p_top, p_bot_at_target_gpa=p_bot,
                trace=[dict(phase="load_target", step=50000, z_lid_um=z_lid_um,
                            p_top_gpa=(p_top if tr_pt is None else tr_pt),
                            p_bot_gpa=(p_bot if tr_pb is None else tr_pb))],
                z_floor_box=0.025, z_floor_um=0.50000, z_after_load_box=zal,
                z_lid_load_target_um=z_lid_um, load_target_nz_expected=nz_v,
                phi_at_target=0.688, f_am_top_at_target=0.752,
                voxel_load=dict(
                    fv_converged=True, se_percolating=True, downsample_used=1,
                    am_vox_source="deformed_mpm_points", dx_um=round(20.0 / nx, 6),
                    vox_grid=[nx, nx, nz_v], tau_grid=[nx, nx, nz_v],
                    contact_operator=bm.COMMON_CONTACT_OPERATOR_ID, contact_area_role="diagnostic_only",
                    se_grain_ids_valid=True, a_real_over_a_am=0.0005, tau2_bulk_fv=43.28,
                ),
            )

        with tempfile.TemporaryDirectory(prefix="w1c_r2_") as td:
            tp = Path(td)

            # R2-A: Same seed, same pack_sha256, same 120x120x65 voxel shape, DIFFERENT mu (0.25 vs 0.0) & z_after_load (0.564187 vs 0.562936)!
            a25 = _mk("w1c_m3_mu25_v005_s101", mu=0.25, zal=0.564187)
            nz_65 = a25["load_target_nz_expected"]
            p_n25 = tp / "mu25.npz"
            p_n00 = tp / "mu00.npz"
            for npz_p, nm_k, mu_k, zal_k in (
                (p_n25, "w1c_m3_mu25_v005_s101", 0.25, 0.5641865181),
                (p_n00, "w1c_m3_mu00_v005_s101", 0.0, 0.5629360381),
            ):
                bm.save_benchmark_state_npz(
                    npz_p,
                    se_pts_load=np.ones((4, 3), dtype=np.float32) * 0.5,
                    se_pts_ul=np.ones((4, 3), dtype=np.float32) * 0.5,
                    se_gids=np.arange(4, dtype=np.int32),
                    se_fids=np.zeros(4, dtype=np.int32),
                    am_centers_load_box=np.ones((1, 3), dtype=np.float32) * 0.5,
                    am_centers_ul_box=np.ones((1, 3), dtype=np.float32) * 0.5,
                    am_radii_box=np.array([0.15], dtype=np.float32),
                    z_floor_box=0.025, z_after_load=zal_k, z_bed_ul_um=13.32, z_bed_load_um=12.0,
                    dx=1.0 / 120.0, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=120, ny=120,
                    pvol_se_box=1e-6, pvol_am_box=1e-6,
                    am_pts_load=np.ones((4, 3), dtype=np.float32) * 0.5,
                    am_pts_ul=np.ones((4, 3), dtype=np.float32) * 0.5,
                    sid_vox_load=np.zeros((120, 120, nz_65), dtype=np.uint8),
                    vox_se_gid_load=np.full((120, 120, nz_65), -1, dtype=np.int32),
                    grid_origin_shift_dx=(0.0, 0.0, 0.0),
                    pack_sha256=a25["pack_sha256"], seed=101, am_model="full_mpm",
                    arm_name=nm_k, mu_am_se=mu_k, platen_mach=0.005, cells_per_d_se=6,
                )
            a25["state_npz_sha256"] = bm._sha256_file_hex(p_n25)
            p_j25 = tp / "mu25.json"
            p_j25.write_text(json.dumps(a25), encoding="utf-8")
            # Positive control: matching mu=0.25 NPZ -> PASS
            v_ok = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", p_j25, p_n25)
            self.assertTrue(v_ok["verified"], v_ok)
            # Negative control: swap mu=0.0 NPZ onto mu=0.25 JSON -> REJECT on SHA + arm_name + mu + z_after_load!
            v_sw = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", p_j25, p_n00)
            self.assertFalse(v_sw["verified"])
            joined = " ".join(v_sw["fail_reasons"])
            self.assertIn("npz_sha256_mismatch", joined)
            self.assertIn("npz_vs_role_mu_am_se_mismatch", joined)
            self.assertIn("npz_vs_json_z_after_load_mismatch", joined)

            # R2-B: Delete springback_pct from s303 -> VERIFY_WAVE1C_ARM rejects AND EVAL_M3_SEEDS classifies TECH_ERROR (NOT SCIENTIFIC_HOLD)!
            s101 = _mk("w1c_m3_mu25_v005_s101", seed=101, psha="1a" * 32)
            s202 = _mk("w1c_m3_mu25_v005_s202", seed=202, psha="2b" * 32)
            s303 = _mk("w1c_m3_mu25_v005_s303", seed=303, psha="3c" * 32)
            s303_no_sb = json.loads(json.dumps(s303))
            del s303_no_sb["springback_pct"]
            p_j_nosb = tp / "s303_nosb.json"
            p_j_nosb.write_text(json.dumps(s303_no_sb), encoding="utf-8")
            self.assertFalse(bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s303", p_j_nosb, p_n25)["verified"])
            ms_nosb = bm.evaluate_m3_multiseed_summary([s101, s202, s303_no_sb], require_exact_arm_names=True)
            self.assertFalse(ms_nosb["m3_multiseed_valid"])
            self.assertEqual(ms_nosb["outcome_class"], "TECH_ERROR")
            self.assertIn("missing:seed_arm_2.springback_pct", ms_nosb["technical_error_reasons"])
            p_ms_err = tp / "ms_err.json"
            p_ms_err.write_text(json.dumps({"multiseed_summary": ms_nosb}), encoding="utf-8")
            ev_err = bm.verify_wave1c_eval_output("seeds", p_ms_err, 1)
            self.assertFalse(ev_err["ok"])
            self.assertEqual(ev_err["classification"], "TECH_ERROR")
            # Positive control: valid scientific HOLD (high positive KE=0.035 >= 0.01) stays SCIENTIFIC_HOLD & ok=True!
            a_v_hi = _mk("w1c_m3_mu25_v005_s101", mach=0.005, vw=vw005)
            a_v_hi["ke_am_over_wext_target"] = 0.035
            a_vh_ok = _mk("w1c_m3_mu25_v0025_s101", mach=0.0025, vw=vw0025)
            qs_sci = bm.evaluate_m3_quasistatic_gate(a_v_hi, a_vh_ok, require_exact_arm_names=True)
            self.assertFalse(qs_sci["m3_quasistatic_go"])
            self.assertEqual(qs_sci["outcome_class"], "SCIENTIFIC_HOLD")
            self.assertEqual(qs_sci["technical_error_reasons"], [])
            p_qs_sci = tp / "qs_sci.json"
            p_qs_sci.write_text(json.dumps({"quasistatic_verdict": qs_sci}), encoding="utf-8")
            ev_sci = bm.verify_wave1c_eval_output("qs", p_qs_sci, 1)
            self.assertTrue(ev_sci["ok"])
            self.assertEqual(ev_sci["classification"], "SCIENTIFIC_HOLD")

            # R2-C: Keep platen_mach & ratio=0.5, DOUBLE v_wall on ALL compared arms -> QS, GRID_SHIFT, SEEDS ALL REJECT as TECH_ERROR!
            a_v_2x = _mk("w1c_m3_mu25_v005_s101", mach=0.005, vw=2.0 * vw005)
            a_vh_2x = _mk("w1c_m3_mu25_v0025_s101", mach=0.0025, vw=2.0 * vw0025)
            a_8c_2x = _mk("w1c_m3_mu25_v005_8c", cells=8, mach=0.005, vw=2.0 * vw005)
            a_sh_2x = _mk("w1c_m3_mu25_v005_6c_sh05", sh=(0.5, 0.5, 0.5), mach=0.005, vw=2.0 * vw005)
            s202_2x = _mk("w1c_m3_mu25_v005_s202", seed=202, psha="2b" * 32, mach=0.005, vw=2.0 * vw005)
            s303_2x = _mk("w1c_m3_mu25_v005_s303", seed=303, psha="3c" * 32, mach=0.005, vw=2.0 * vw005)
            r_qs_2x = bm.evaluate_m3_quasistatic_gate(a_v_2x, a_vh_2x, require_exact_arm_names=True)
            r_gs_2x = bm.evaluate_grid_and_shift_sensitivity(a_v_2x, res_refined=a_8c_2x, res_shifted=a_sh_2x, wave1c_m3_strict=True, require_exact_arm_names=True)
            r_ms_2x = bm.evaluate_m3_multiseed_summary([a_v_2x, s202_2x, s303_2x], require_exact_arm_names=True)
            self.assertFalse(r_qs_2x["m3_quasistatic_go"]); self.assertEqual(r_qs_2x["outcome_class"], "TECH_ERROR")
            self.assertFalse(r_gs_2x["grid_shift_gate_go"]); self.assertEqual(r_gs_2x["outcome_class"], "TECH_ERROR")
            self.assertFalse(r_ms_2x["m3_multiseed_valid"]); self.assertEqual(r_ms_2x["outcome_class"], "TECH_ERROR")
            self.assertTrue(any("v_wall_not_registered" in x for x in r_qs_2x["technical_error_reasons"]))

            # R2-D: Closed Decimal boundary <= 2e-5 GPa on trace vs receipt (inside, exact 0.30000/0.30002 & 0.31000/0.31002, just outside 0.300021)
            for pt_r, pt_t, exp_ok in (
                (0.30000, 0.300019, True),
                (0.30000, 0.300020, True),
                (0.31000, 0.310020, True),
                (0.30000, 0.300021, False),
                (0.30000, 0.310000, False),
            ):
                a_bd = _mk("w1c_m3_mu25_v005_s101", p_top=pt_r, p_bot=pt_r, tr_pt=pt_t, tr_pb=pt_t)
                a_vh_bd = _mk("w1c_m3_mu25_v0025_s101", mach=0.0025, vw=vw0025, p_top=pt_r, p_bot=pt_r, tr_pt=pt_r, tr_pb=pt_r)
                qv_bd = bm.evaluate_m3_quasistatic_gate(a_bd, a_vh_bd, require_exact_arm_names=True)
                self.assertEqual(qv_bd["m3_quasistatic_go"], exp_ok, (pt_r, pt_t, qv_bd))

            # R2-E: Explicit scope-label contradiction (physics_result=True, stage3_go=True) rejected in ALL 3 evaluators as TECH_ERROR!
            a_scope_bad = _mk("w1c_m3_mu25_v005_s101")
            a_scope_bad["physics_result"] = True
            a_scope_bad["stage3_go"] = True
            a_8c_ok = _mk("w1c_m3_mu25_v005_8c", cells=8)
            a_sh_ok = _mk("w1c_m3_mu25_v005_6c_sh05", sh=(0.5, 0.5, 0.5))
            self.assertEqual(bm.evaluate_m3_quasistatic_gate(a_scope_bad, a_vh_ok, require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")
            self.assertEqual(bm.evaluate_grid_and_shift_sensitivity(a_scope_bad, res_refined=a_8c_ok, res_shifted=a_sh_ok, wave1c_m3_strict=True, require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")
            self.assertEqual(bm.evaluate_m3_multiseed_summary([a_scope_bad, s202, s303], require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")

    def test_w1c_r1_06_exact_max_bspline_weight_beats_smaller_id_within_1e12(self):
        """W1C-R1-06: exact sorted fsum picks strictly larger B-spline weight (grain 19 > grain 3) even when rel diff < 1e-12."""
        nx = 8
        dx = 1.0 / nx
        h_sub = dx / 2.0
        # Place grain 3 on left face of voxel (4,4,4) at x = 4*dx - 0.05*h_sub,
        # and grain 19 on right face at x = 5*dx + (0.05 - 1e-13)*h_sub (slightly closer -> strictly higher N2 weight!)
        pts = []
        gids = []
        for oy in (0.25, 0.75):
            for oz in (0.25, 0.75):
                for _ in range(3):
                    pts.append([4.0 * dx - 0.05 * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids.append(3)
                    pts.append([5.0 * dx + (0.05 - 1e-13) * h_sub, (4 + oy) * dx, (4 + oz) * dx])
                    gids.append(19)
        se_arr = np.asarray(pts, dtype=np.float64)
        g_arr = np.asarray(gids, dtype=np.int64)
        pvol = h_sub ** 3
        r_fwd = bm.compute_voxel_metrics_and_tau2(se_arr, np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, se_grain_ids_pts=g_arr, pvol_se_box=pvol, return_vox=True)
        r_rev = bm.compute_voxel_metrics_and_tau2(se_arr[::-1], np.zeros((0, 3)), np.zeros(0), nx, nx, 0.0, 1.0, 8.0, 8.0, se_grain_ids_pts=g_arr[::-1], pvol_se_box=pvol, return_vox=True)
        self.assertEqual(int(r_fwd["_vox"][4, 4, 4]), bm.SID_SE)
        self.assertEqual(int(r_fwd["_vox_se_gid"][4, 4, 4]), 19)
        self.assertEqual(int(r_rev["_vox_se_gid"][4, 4, 4]), 19)

    def test_w1c_r3_01_02_03_closures_tau2_percolation_springback_label(self):
        """W1C-R3-01/02/03 closures: percolating tau2>0 vs converged non-percolating tau2=None, springback height recomputation, canonical label."""
        vw005 = 0.005 * 6.088976125
        vw0025 = 0.0025 * 6.088976125

        def _mk(name, seed=101, psha="1a" * 32, mu=0.25, mach=0.005, vw=None, cells=6, sh=(0.0, 0.0, 0.0), z_load=12.0000, z_ul=13.3200, sb=11.0, perc=True, fvc=True, tau2=43.0):
            nx = 20 * cells
            nz_v = 12 * cells
            vw_use = (mach * 6.088976125) if vw is None else vw
            return dict(
                label=bm.LABEL_DEFAULT, physics_result=False, stage3_go=False, three_dimensional_go=False,
                name=name, status="AM_3WAY_PASS", reached_target=True,
                pack_sha256=psha, seed=seed, box_um=[20.0, 20.0, 18.0], d_am_um=6.0, d_se_um=1.0,
                am_model="full_mpm", cells_per_d_se=cells, grid=[nx, nx, 121 if cells == 6 else 158],
                dx_um=round(20.0 / nx, 5), grid_origin_shift_dx=list(sh),
                mu_se_se=0.0, mu_am_se=mu, mu_am_am=0.25, k_am=4, k_se=8, n_fields=12,
                e_se_gpa=22.06, nu_se=0.36, sigma_y_se_gpa=0.30, e_am_gpa=140.0, nu_am=0.25,
                damp_load_dev_zeta=0.0, damp_unload_zeta=0.05, target_gpa=0.30,
                platen_mach=mach, v_wall=vw_use, t_hold_phys=0.109487, nonfinite_count=0,
                detached=True, detach_stabilization_complete=True, recontact_after_detach=False,
                ke_am_over_wext_target=0.004, ke_se_over_wext_target=0.003,
                z_bed_load_um=z_load, z_bed_unload_um=z_ul, springback_pct=sb,
                verdict=dict(u4_real_load_verified=True),
                p_top_at_target_gpa=0.305, p_bot_at_target_gpa=0.304,
                trace=[dict(phase="load_target", step=50000, z_lid_um=12.0000, p_top_gpa=0.305, p_bot_gpa=0.304)],
                z_floor_box=0.025, z_floor_um=0.50000, z_after_load_box=0.625,
                z_lid_load_target_um=12.000000, load_target_nz_expected=nz_v,
                phi_at_target=0.688, f_am_top_at_target=0.752,
                voxel_load=dict(
                    fv_converged=fvc, se_percolating=perc, downsample_used=1,
                    am_vox_source="deformed_mpm_points", dx_um=round(20.0 / nx, 6),
                    vox_grid=[nx, nx, nz_v], tau_grid=[nx, nx, nz_v],
                    contact_operator=bm.COMMON_CONTACT_OPERATOR_ID, contact_area_role="diagnostic_only",
                    se_grain_ids_valid=True, a_real_over_a_am=0.0005, tau2_bulk_fv=tau2,
                ),
            )

        def _write_arm(tp, tag, rec, z_load_npz=None, z_ul_npz=None):
            nx = int(rec["grid"][0])
            nz_v = int(rec["load_target_nz_expected"])
            np_p = tp / f"{tag}.npz"
            js_p = tp / f"{tag}.json"
            bm.save_benchmark_state_npz(
                np_p,
                se_pts_load=np.ones((4, 3), dtype=np.float32) * 0.5,
                se_pts_ul=np.ones((4, 3), dtype=np.float32) * 0.5,
                se_gids=np.arange(4, dtype=np.int32),
                se_fids=np.zeros(4, dtype=np.int32),
                am_centers_load_box=np.ones((1, 3), dtype=np.float32) * 0.5,
                am_centers_ul_box=np.ones((1, 3), dtype=np.float32) * 0.5,
                am_radii_box=np.array([0.15], dtype=np.float32),
                z_floor_box=0.025, z_after_load=0.625,
                z_bed_load_um=(rec["z_bed_load_um"] if z_load_npz is None else z_load_npz),
                z_bed_ul_um=(rec["z_bed_unload_um"] if z_ul_npz is None else z_ul_npz),
                dx=1.0 / nx, lx_um=20.0, ly_um=20.0, lz_um=18.0, nx=nx, ny=nx,
                pvol_se_box=1e-6, pvol_am_box=1e-6,
                am_pts_load=np.ones((4, 3), dtype=np.float32) * 0.5,
                am_pts_ul=np.ones((4, 3), dtype=np.float32) * 0.5,
                sid_vox_load=np.zeros((nx, nx, nz_v), dtype=np.uint8),
                vox_se_gid_load=np.full((nx, nx, nz_v), -1, dtype=np.int32),
                grid_origin_shift_dx=tuple(rec["grid_origin_shift_dx"]),
                pack_sha256=rec["pack_sha256"], seed=rec["seed"], am_model="full_mpm",
                arm_name=rec["name"], mu_am_se=rec["mu_am_se"],
                platen_mach=rec["platen_mach"], cells_per_d_se=rec["cells_per_d_se"],
            )
            rec["state_npz_sha256"] = bm._sha256_file_hex(np_p)
            js_p.write_text(json.dumps(rec), encoding="utf-8")
            return js_p, np_p

        with tempfile.TemporaryDirectory(prefix="w1c_r3_") as td:
            tp = Path(td)

            # R3-01a: Percolating arm with tau2=-1.0 or 0.0 -> arm FAIL + ALL 3 evaluators TECH_ERROR!
            for bad_tau in (-1.0, 0.0, None):
                a_bad = _mk("w1c_m3_mu25_v005_s101", perc=True, fvc=True, tau2=bad_tau)
                js_b, np_b = _write_arm(tp, f"neg_tau_{bad_tau}", a_bad)
                v_bad = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_b, np_b)
                self.assertFalse(v_bad["verified"], (bad_tau, v_bad))
                a_vh = _mk("w1c_m3_mu25_v0025_s101", mach=0.0025, vw=vw0025)
                a_8c = _mk("w1c_m3_mu25_v005_8c", cells=8)
                a_sh = _mk("w1c_m3_mu25_v005_6c_sh05", sh=(0.5, 0.5, 0.5))
                s202 = _mk("w1c_m3_mu25_v005_s202", seed=202, psha="2b" * 32)
                s303 = _mk("w1c_m3_mu25_v005_s303", seed=303, psha="3c" * 32)
                r_qs = bm.evaluate_m3_quasistatic_gate(a_bad, a_vh, require_exact_arm_names=True)
                r_gs = bm.evaluate_grid_and_shift_sensitivity(a_bad, res_refined=a_8c, res_shifted=a_sh, wave1c_m3_strict=True, require_exact_arm_names=True)
                r_ms = bm.evaluate_m3_multiseed_summary([a_bad, s202, s303], require_exact_arm_names=True)
                self.assertEqual(r_qs["outcome_class"], "TECH_ERROR", (bad_tau, r_qs))
                self.assertEqual(r_gs["outcome_class"], "TECH_ERROR", (bad_tau, r_gs))
                self.assertEqual(r_ms["outcome_class"], "TECH_ERROR", (bad_tau, r_ms))
                self.assertIsNone(r_ms["summary"])
                ev_p = tp / f"ev_qs_{bad_tau}.json"
                ev_p.write_text(json.dumps({"quasistatic_verdict": r_qs}), encoding="utf-8")
                ev = bm.verify_wave1c_eval_output("qs", ev_p, 1)
                self.assertFalse(ev["ok"])
                self.assertEqual(ev["classification"], "TECH_ERROR")

            # R3-01b: Real CPU converged non-percolating state (se_percolating=False, fv_converged=True, tau2_bulk_fv=None)
            # -> arm VERIFIED + ALL 3 evaluators SCIENTIFIC_HOLD (tech=[]) + verify_wave1c_eval_output ok=True!
            se_split = np.zeros((4, 4, 6), dtype=bool)
            se_split[:, :, 0:2] = True
            se_split[:, :, 4:6] = True
            fv_np = bm._solve_tau2_fv_numpy(se_split, r_gb=0.0)
            self.assertFalse(fv_np["percolating"])
            self.assertTrue(fv_np["converged"])
            a_np = _mk("w1c_m3_mu25_v005_s101", perc=fv_np["percolating"], fvc=fv_np["converged"], tau2=None)
            js_np, np_np = _write_arm(tp, "nonperc_ok", a_np)
            v_np = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_np, np_np)
            self.assertTrue(v_np["verified"], v_np)
            a_vh = _mk("w1c_m3_mu25_v0025_s101", mach=0.0025, vw=vw0025)
            a_8c = _mk("w1c_m3_mu25_v005_8c", cells=8)
            a_sh = _mk("w1c_m3_mu25_v005_6c_sh05", sh=(0.5, 0.5, 0.5))
            s202 = _mk("w1c_m3_mu25_v005_s202", seed=202, psha="2b" * 32)
            s303 = _mk("w1c_m3_mu25_v005_s303", seed=303, psha="3c" * 32)
            for kind, out_k, res in (
                ("qs", "quasistatic_verdict", bm.evaluate_m3_quasistatic_gate(a_np, a_vh, require_exact_arm_names=True)),
                ("grid_shift", "grid_shift_verdict", bm.evaluate_grid_and_shift_sensitivity(a_np, res_refined=a_8c, res_shifted=a_sh, wave1c_m3_strict=True, require_exact_arm_names=True)),
                ("seeds", "multiseed_summary", bm.evaluate_m3_multiseed_summary([a_np, s202, s303], require_exact_arm_names=True)),
            ):
                self.assertEqual(res["outcome_class"], "SCIENTIFIC_HOLD", (kind, res))
                self.assertEqual(res["technical_error_reasons"], [], (kind, res))
                self.assertTrue(any("non_percolating" in r for r in res["scientific_hold_reasons"]), (kind, res))
                if kind == "seeds":
                    self.assertIsNone(res["summary"])
                ev_p = tp / f"ev_np_{kind}.json"
                ev_p.write_text(json.dumps({out_k: res}), encoding="utf-8")
                ev = bm.verify_wave1c_eval_output(kind, ev_p, 1)
                self.assertTrue(ev["ok"], (kind, ev))
                self.assertEqual(ev["classification"], "SCIENTIFIC_HOLD", (kind, ev))

            # R3-01c: Non-percolating arm with non-null tau2 -> TECH_ERROR!
            a_np_bad = _mk("w1c_m3_mu25_v005_s101", perc=False, fvc=True, tau2=43.0)
            js_npb, np_npb = _write_arm(tp, "nonperc_bad_tau", a_np_bad)
            self.assertFalse(bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_npb, np_npb)["verified"])
            self.assertEqual(bm.evaluate_m3_multiseed_summary([a_np_bad, s202, s303], require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")

            # R3-02a: Exact Codex R3 tamper (springback_pct 11.0 -> 21.0 with saved heights & NPZ unchanged) -> TECH_ERROR everywhere!
            s101_ok = _mk("w1c_m3_mu25_v005_s101", seed=101, psha="1a" * 32, z_load=12.0000, z_ul=13.3200, sb=11.0)
            js_sb, np_sb = _write_arm(tp, "sb_ok", s101_ok)
            self.assertTrue(bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_sb, np_sb)["verified"])
            s101_tamper = json.loads(json.dumps(s101_ok))
            s101_tamper["springback_pct"] = 21.0
            js_sb_t = tp / "sb_tamper.json"
            js_sb_t.write_text(json.dumps(s101_tamper), encoding="utf-8")
            v_sbt = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_sb_t, np_sb)
            self.assertFalse(v_sbt["verified"], v_sbt)
            self.assertTrue(any("springback_vs_heights_mismatch" in r for r in v_sbt["fail_reasons"]), v_sbt)
            self.assertTrue(any("npz_vs_json_springback_pct_mismatch" in r for r in v_sbt["fail_reasons"]), v_sbt)
            ms_sbt = bm.evaluate_m3_multiseed_summary([s101_tamper, s202, s303], require_exact_arm_names=True)
            self.assertFalse(ms_sbt["m3_multiseed_valid"])
            self.assertEqual(ms_sbt["outcome_class"], "TECH_ERROR")
            self.assertIsNone(ms_sbt["summary"])
            self.assertEqual(bm.evaluate_m3_quasistatic_gate(s101_tamper, a_vh, require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")
            self.assertEqual(bm.evaluate_grid_and_shift_sensitivity(s101_tamper, res_refined=a_8c, res_shifted=a_sh, wave1c_m3_strict=True, require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")

            # R3-02b: Joint JSON tamper (mutate BOTH z_bed_load_um AND springback_pct while keeping NPZ untouched) -> caught by NPZ height binding!
            s101_joint = json.loads(json.dumps(s101_ok))
            s101_joint["z_bed_load_um"] = 11.0083
            s101_joint["springback_pct"] = 21.000
            js_sb_j = tp / "sb_joint.json"
            js_sb_j.write_text(json.dumps(s101_joint), encoding="utf-8")
            v_sbj = bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_sb_j, np_sb)
            self.assertFalse(v_sbj["verified"], v_sbj)
            self.assertTrue(any("npz_vs_json_z_bed_load_um_mismatch" in r for r in v_sbj["fail_reasons"]), v_sbj)

            # R3-02c: Exact producer 4dp/3dp rounding boundary passes, +0.01% tamper fails!
            zl_raw, zu_raw = 11.281249, 12.528349
            sb_raw = round(((zu_raw - zl_raw) / zl_raw) * 100.0, 3)
            s_bnd = _mk("w1c_m3_mu25_v005_s101", z_load=round(zl_raw, 4), z_ul=round(zu_raw, 4), sb=sb_raw)
            js_bnd, np_bnd = _write_arm(tp, "sb_bnd", s_bnd, z_load_npz=zl_raw, z_ul_npz=zu_raw)
            self.assertTrue(bm.verify_wave1c_arm_bundle("w1c_m3_mu25_v005_s101", js_bnd, np_bnd)["verified"])
            s_bnd_bad = json.loads(json.dumps(s_bnd))
            s_bnd_bad["springback_pct"] = round(sb_raw + 0.01, 3)
            self.assertEqual(bm.evaluate_m3_multiseed_summary([s_bnd_bad, s202, s303], require_exact_arm_names=True)["outcome_class"], "TECH_ERROR")

            # R3-03: Canonical scope label matches preregistration.md verbatim!
            self.assertEqual(bm.LABEL_DEFAULT, "DEVELOPMENT_DATA_ONLY / WAVE1_AM_3WAY")
            prereg_p = Path(__file__).resolve().parent.parent / "docs" / "reviews" / "suyoung_3d_wave1c_m3_qual_20261204" / "preregistration.md"
            if prereg_p.is_file():
                self.assertIn(f'"{bm.LABEL_DEFAULT}"', prereg_p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
