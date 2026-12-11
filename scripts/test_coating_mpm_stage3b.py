#!/usr/bin/env python3
"""Tests-first unit suite (T_3B1..T_3B8) for ratified Stage 3B v2.1 (7-disk cluster MPM).

Covers all 7 preregistered unit tests (docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md §4)
plus upstream locked-source invariance (T_3B8) and Codex V2-B01..B03 / V2-A02 counterexamples.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

LOCKED_HASHES = {
    "scripts/coating_mpm_stage3a.py": "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2",
    "scripts/coating_mpm_cluster_stage2c.py": "d2824f1260900082f7482e7460023ec747e0d155341259f306c9cb60bd8e6742",
    "scripts/coating_mpm_cluster_stage2b.py": "55a8a084b67f3cc7e2c52cf9ef89d0009f3f678dad46acf037b5adde11b3e591",
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py": "95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py": "4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b",
}


def _make_synthetic_3b0_results() -> dict[str, dict]:
    import coating_mpm_stage3b as s3b

    specs = s3b.build_stage3b0_specs()
    out: dict[str, dict] = {}
    # Monotone superconvergent synthetic integrals for 18->24->36c and <= 1% dt diffs
    val_by_c = {
        18: {"I_pinch": 1.100, "P_bar_W": 1.080, "P_dwell": 0.900},
        24: {"I_pinch": 1.030, "P_bar_W": 1.020, "P_dwell": 0.865},
        36: {"I_pinch": 1.005, "P_bar_W": 1.002, "P_dwell": 0.855},
    }
    for sp in specs:
        aid = sp["arm_id"]
        c = int(sp["cells"])
        base_vals = dict(val_by_c[c])
        if aid.endswith("_DT24H_S202") or aid.endswith("_DT36H_S202"):
            for k in base_vals:
                base_vals[k] = base_vals[k] * 1.005
        phs = s3b.build_stage3b_phases(sp["dt_eff"])
        s_rel_end = phs[0][1] + phs[1][1] + phs[2][1]
        t_rel_end = phs[0][1] * phs[0][2] + phs[1][1] * phs[1][2] + phs[2][1] * phs[2][2]
        t_tot = t_rel_end + phs[3][1] * phs[3][2]
        s_rel_ex = s_rel_end - 10
        t_rel_ex = t_rel_end - 10 * phs[2][2]
        s_rel_sep = s_rel_end - 20
        t_rel_sep = t_rel_end - 20 * phs[2][2]
        s_hf_ex = sp["planned_steps"] - 50
        t_hf_ex = t_tot - 50 * phs[3][2]
        ex_disks = {
            "5": {
                "disk_id": 5, "exit_step": s_rel_ex, "exit_phase": "RELEASE",
                "exit_time": t_rel_ex, "com_v": [0.01, 0.02],
                "ke_trans_d": 3.0e-7, "ke_affine_d": 1.0e-7, "ke_apic_d": 4.0e-7,
                "u_el_d": 1.0e-7, "e_coh_d": 0.0, "delta_e_exit_d": 5.0e-7,
            },
            "6": {
                "disk_id": 6, "exit_step": s_hf_ex, "exit_phase": "HOLD_FREE",
                "exit_time": t_hf_ex, "com_v": [-0.01, 0.02],
                "ke_trans_d": 3.0e-7, "ke_affine_d": 1.0e-7, "ke_apic_d": 4.0e-7,
                "u_el_d": 1.0e-7, "e_coh_d": 0.0, "delta_e_exit_d": 5.0e-7,
            },
        }
        per_disk_sep = [
            {
                "disk_id": d, "outcome_category": "SEPARATED",
                "separation_step": s_rel_sep, "separation_phase": "RELEASE",
                "separation_time": t_rel_sep, "separation_com_v": [0.0, 0.01], "separation_ke": 1.0e-7,
                "exit_step": None, "exit_phase": None,
            }
            for d in range(5)
        ] + [
            {
                "disk_id": d, "outcome_category": "DOMAIN_EXIT",
                "separation_step": None, "separation_phase": None,
                "separation_time": None, "separation_com_v": None, "separation_ke": None,
                "exit_step": ex_disks[str(d)]["exit_step"], "exit_phase": ex_disks[str(d)]["exit_phase"],
            }
            for d in (5, 6)
        ]
        out[aid] = {
            "arm_id": aid,
            "registration": sp["registration"],
            "label": "DEVELOPMENT_DATA_ONLY",
            "study_scope": sp["study_scope"],
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "status": "COMPLETE",
            "steps_done": sp["planned_steps"],
            "sim_time": t_tot,
            "tail_window_steps": 695,
            "se_se_normal_mode": "com_centerline",
            "cells": c,
            "mu": sp["mu"],
            "seed": sp["seed"],
            "w_ad": 0.0,
            "sigma_c": sp["sigma_c"],
            "contact_mode": "legacy_node",
            "dt_nominal": sp["dt_nominal"],
            "dt_eff": sp["dt_eff"],
            "adhesion": {"n_sub": 1, "w_ad": 0.0, "w_star": 0.0, "cum_D_coh": 0.0, "T_coh_over_dt_eff": None},
            "I_pinch": base_vals["I_pinch"],
            "P_bar_W": base_vals["P_bar_W"],
            "P_bar_W_half": base_vals["P_bar_W"] * 1.05,
            "P_bar_W_double": base_vals["P_bar_W"] * 0.95,
            "P_dwell": base_vals["P_dwell"],
            "L_c_jn_total": 0.09,
            "L_c_theta_total": 0.10,
            "e_tot_release_start_cluster": 1.0e-5,
            "ke_release_start_cluster": 1.0e-9,
            "min_j_bn": 0.0,
            "min_am_jn_node": 0.0,
            "bar_theta_react_total_deg": {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0},
            "theta_react_total_end_deg": {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0},
            "theta_react_total_comp_only_deg": {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0},
            "theta_gap_total_deg": {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0},
            "n_attached": 0,
            "n_separated": 5,
            "n_domain_exit": 2,
            "per_disk_categories": ["SEPARATED"] * 5 + ["DOMAIN_EXIT"] * 2,
            "per_disk_separation": per_disk_sep,
            "exited_disks": ex_disks,
            "per_disk_tail_am_jn_max": [0.0] * 7,
            "pinch_dwell_completed": True,
            "ledger_summary": {
                "e_scale": 3.166725e-5,
                "max_w_b": 1.0e-4,
                "max_Pi": 0.0,
                "sum_pos_subproj": 0.0,
                "cum_D_xfer": 1.0e-5,
                "cum_D_pl": 5.0e-5,
                "cum_D_coh": 0.0,
                "d_xfer_sign_ok": True,
                "d_pl_sign_ok": True,
                "d_coh_sign_ok": True,
                "max_identity_rel_residual": 1.5e-16,
                "max_registered_identity_rel_residual": 1.5e-16,
                "max_registered_step_identity_rel_residual": 1.2e-16,
                "max_registered_cum_identity_rel_residual": 1.5e-16,
                "cum_E_exit": 1.0e-6,
            },
        }
    return out


def _make_synthetic_3b1_results() -> tuple[dict[str, dict], dict[str, dict]]:
    import coating_mpm_stage3b as s3b

    base_3b0 = _make_synthetic_3b0_results()
    specs = s3b.build_stage3b1_specs()
    out: dict[str, dict] = {}
    # Ascending W* sweep: 0->0 att, 3e-4->0 att, 1e-3->2 att, 3e-3->4 att, 1e-2->5 att, 3e-2->5 att
    att_map = {3e-4: (0, 0.0), 1e-3: (2, 18.0), 3e-3: (4, 34.0), 1e-2: (5, 41.0), 3e-2: (5, 40.5)}
    for sp in specs:
        aid = sp["arm_id"]
        n_att, th = att_map[sp["w_star"]]
        if aid.endswith("_SC10_S202"):
            th += 0.5
        elif aid.endswith("_DT2"):
            th += 0.2
        elif aid.endswith("_S101"):
            th -= 1.0
        cats = ["ATTACHED"] * n_att + ["SEPARATED"] * (7 - n_att)
        phs1 = s3b.build_stage3b_phases(sp["dt_eff"])
        s_rel1 = phs1[0][1] + phs1[1][1] + phs1[2][1] - 20
        t_rel1 = phs1[0][1] * phs1[0][2] + phs1[1][1] * phs1[1][2] + (phs1[2][1] - 20) * phs1[2][2]
        per_disk_sep = [
            {
                "disk_id": d,
                "outcome_category": cats[d],
                "separation_step": None if cats[d] == "ATTACHED" else s_rel1,
                "separation_phase": None if cats[d] == "ATTACHED" else "RELEASE",
                "separation_time": None if cats[d] == "ATTACHED" else t_rel1,
                "separation_com_v": None if cats[d] == "ATTACHED" else [0.0, 0.01],
                "separation_ke": None if cats[d] == "ATTACHED" else 1.0e-7,
                "exit_step": None,
                "exit_phase": None,
            }
            for d in range(7)
        ]
        out[aid] = {
            "arm_id": aid,
            "registration": sp["registration"],
            "label": "DEVELOPMENT_DATA_ONLY",
            "study_scope": sp["study_scope"],
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "status": "COMPLETE",
            "steps_done": sp["planned_steps"],
            "sim_time": s3b.T_TOTAL_STAGE3B,
            "tail_window_steps": 695 * int(sp["n_sub"]),
            "se_se_normal_mode": "com_centerline",
            "cells": sp["cells"],
            "mu": sp["mu"],
            "seed": sp["seed"],
            "w_ad": sp["w_ad"],
            "sigma_c": sp["sigma_c"],
            "contact_mode": "legacy_node",
            "dt_nominal": sp["dt_nominal"],
            "dt_eff": sp["dt_eff"],
            "adhesion": {
                "n_sub": sp["n_sub"],
                "w_ad": sp["w_ad"],
                "w_star": sp["w_star"],
                "cum_D_coh": 1.0e-8,
                "T_coh_over_dt_eff": sp["T_coh_over_dt_eff"],
            },
            "L_c_jn_total": 0.12,
            "L_c_theta_total": 0.135,
            "e_tot_release_start_cluster": 1.0e-5,
            "ke_release_start_cluster": 1.0e-9,
            "min_j_bn": 0.0,
            "min_am_jn_node": 0.0,
            "bar_theta_react_total_deg": {"eps_half": th - 0.5 if th > 0 else 0.0, "eps": th, "eps_double": th},
            "theta_react_total_end_deg": {"eps_half": th - 0.5 if th > 0 else 0.0, "eps": th, "eps_double": th},
            "theta_react_total_comp_only_deg": {"eps_half": th - 0.5 if th > 0 else 0.0, "eps": th, "eps_double": th},
            "theta_gap_total_deg": {"eps_half": th + 2.0 if th > 0 else 0.0, "eps": th + 3.0 if th > 0 else 0.0, "eps_double": th + 4.0 if th > 0 else 0.0},
            "n_attached": n_att,
            "n_separated": 7 - n_att,
            "n_domain_exit": 0,
            "per_disk_categories": cats,
            "per_disk_separation": per_disk_sep,
            "exited_disks": {},
            "pinch_dwell_completed": True,
            "ledger_summary": {
                "e_scale": 3.166725e-5,
                "max_w_b": 1.0e-4,
                "max_Pi": 0.0,
                "sum_pos_subproj": 0.0,
                "cum_D_xfer": 1.0e-5,
                "cum_D_pl": 5.0e-5,
                "cum_D_coh": 1.0e-8,
                "d_xfer_sign_ok": True,
                "d_pl_sign_ok": True,
                "d_coh_sign_ok": True,
                "max_identity_rel_residual": 1.6e-16,
                "max_registered_identity_rel_residual": 1.6e-16,
                "max_registered_step_identity_rel_residual": 1.3e-16,
                "max_registered_cum_identity_rel_residual": 1.6e-16,
                "cum_E_exit": 0.0,
            },
        }
    return out, base_3b0


class TestCoatingStage3B(unittest.TestCase):
    def test_T_3B8_locked_upstream_sources_unmodified(self) -> None:
        """All 7 pinned upstream sources and locked Stage 3A/2C/2B scripts must remain byte-unchanged."""
        for rel, want in LOCKED_HASHES.items():
            got = hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
            self.assertEqual(got, want, f"Locked file modified: {rel}")

    def test_T_3B1_stage2c_F_12c_100step_bit_exact_regression(self) -> None:
        """T_3B1: Stage 3B W_ad=0 kernel in Stage 2C compat mode matches Stage 2C F 12c 100 steps bit-exactly."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        eng = cm.load_engine()
        with tempfile.TemporaryDirectory(prefix="t3b1_") as td:
            td_p = Path(td)
            ref = cm.run_regression_7disk_arm(
                eng, "T3B1_REF", contact="F", mu=0.5, seed=202, cells=12,
                w_ad=0.0, enable_ledger=True, out=td_p / "ref", n_steps_override=25,
            )
            got = s3b.run_stage3b_compat_stage2c_regression(
                eng, out=td_p / "got", n_steps_override=25,
            )
            self.assertEqual(got["status"], ref["status"])
            self.assertEqual(got["steps_done"], ref["steps_done"])
            self.assertEqual(got["steps_done"], 100)
            self.assertEqual(got["trace_sha256"], ref["trace_sha256"])

    def test_T_3B2_7disk_independent_boundaries_and_zero_initial_halo(self) -> None:
        """T_3B2: 7-disk independent dOmega_0,d areas, zero AM/blade t=0 halo, exact phi_b=0 & per-phase steps."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        expected_pts = {18: 7140, 24: 12628, 36: 28420}
        expected_bnd = {18: 100, 24: 132, 36: 200}
        for seed in (202, 101):
            for cells in (18, 24, 36):
                geom = s3b.build_stage3b_cluster_geometry(seed=seed, cells=cells)
                self.assertEqual(len(geom["x"]), expected_pts[cells])
                self.assertEqual(geom["n_am_halo_t0"], 0, f"seed={seed} c={cells} AM halo non-zero")
                self.assertEqual(geom["n_blade_halo_t0"], 0, f"seed={seed} c={cells} blade halo non-zero")
                self.assertAlmostEqual(geom["phi_b_end"], 0.0, places=12)
                self.assertAlmostEqual(geom["max_pairwise_dist_err"], 0.0, places=14)
                for d in range(7):
                    dm = geom["se_ids"] == d
                    self.assertEqual(int(np.sum(geom["bmask"][dm])), expected_bnd[cells])
                    self.assertAlmostEqual(float(np.sum(geom["ap"][dm])), 2.0 * math.pi * cm.R_SE, places=14)
                # Internal particles must have strictly A_p == 0
                self.assertTrue(np.all(geom["ap"][~geom["bmask"]] == 0.0))

        # Exact per-phase ceiling step counts (Codex V2-B02)
        self.assertEqual(sum(p[1] for p in s3b.build_stage3b_phases(cm.dt_cfl(36))), 34656)
        self.assertEqual(sum(p[1] for p in s3b.build_stage3b_phases(0.5 * cm.dt_cfl(36))), 69310)
        self.assertEqual(sum(p[1] for p in s3b.build_stage3b_phases(cm.dt_cfl(24))), 23105)
        self.assertEqual(sum(p[1] for p in s3b.build_stage3b_phases(0.5 * cm.dt_cfl(24))), 46208)
        self.assertEqual(sum(p[1] for p in s3b.build_stage3b_phases(cm.dt_cfl(36) / 3.0)), 103965)

    def test_T_3B3_active_contact_ledger_and_C307_3_5_and_3_6(self) -> None:
        """T_3B3 (Codex V2-B01): 7-disk W_ad>0 ledger + C3-07 §3-5 tensile stability + §3-6 SE-SE friction normals."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        eng = cm.load_engine()

        # (c) C3-07 §3-6: analytic normals + 12c 2-disk SE-SE mass-gradient <= 5 deg + mu=0 zero tangential slip
        n_chk = s3b.check_c307_section3_6_normals(eng, cells=12)
        self.assertTrue(n_chk["pass"], f"C3-07 §3-6 failed: {n_chk}")
        self.assertTrue(n_chk["analytic_am_blade_ok"])
        self.assertLessEqual(n_chk["max_impulse_normal_err_deg"], 5.0)
        self.assertTrue(n_chk["mu0_zero_tangential_slip_ok"])
        # Counterexample: 6 deg tilted normal must be rejected (Codex V2-B01)
        bad_n = s3b.check_c307_section3_6_normal_angle(
            np.array([math.cos(math.radians(6.0)), math.sin(math.radians(6.0))]),
            np.array([1.0, 0.0]),
            max_err_deg=5.0,
        )
        self.assertFalse(bad_n["pass"])
        self.assertAlmostEqual(bad_n["angle_err_deg"], 6.0, places=6)

        # (b) C3-07 §3-5: 3-grid uniaxial tensile block stress fluctuation decreases with h
        t_chk = s3b.check_c307_section3_5_uniaxial_block(eng, grids=(12, 18, 24))
        self.assertTrue(t_chk["pass"], f"C3-07 §3-5 failed: {t_chk}")
        self.assertTrue(t_chk["fluctuation_decreasing"])
        self.assertTrue(t_chk["neighbor_spacing_le_2h"])
        self.assertEqual(t_chk["internal_empty_cells"], 0)

        # (a) Active-contact 12c 7-disk W_ad > 0 extended ledger
        dt12 = cm.dt_cfl(12)
        w_ad = 3e-3 * cm.SIGMA_Y * cm.D_SE
        spec = {
            "arm_id": "T3B3_ACTIVE_12C",
            "registration": s3b.STAGE3B1_REGISTRATION,
            "study_scope": "T3B3_TEST",
            "cells": 12,
            "seed": 202,
            "mu": 0.5,
            "w_star": 3e-3,
            "w_ad": w_ad,
            "sigma_c": 0.5 * cm.SIGMA_Y,
            "contact_mode": "legacy_node",
            "dt_nominal": dt12,
            "dt_eff": dt12,
            "n_sub": 1,
            "limit_s": 120.0,
        }
        # Push down full cluster clearance (0.0094 blade + 2*0.0025 inter-disk + 0.0058 AM + compression ~ 0.043)
        custom_phases = [
            ("PINCH", 450, dt12, 0.0, -cm.V_B * 6.0),
            ("DWELL", 20, dt12, 0.0, 0.0),
            ("RELEASE", 250, dt12, 0.0, +cm.V_B * 6.0),
            ("HOLD_FREE", 180, dt12, 0.0, 0.0),
        ]
        rec = s3b.run_stage3b_cluster_arm(eng, spec, custom_phases=custom_phases)
        ls = rec["ledger_summary"]
        self.assertEqual(rec["status"], "COMPLETE")
        self.assertLessEqual(ls["max_identity_rel_residual"], 1e-12)
        self.assertTrue(ls["d_coh_sign_ok"])
        self.assertTrue(ls["d_xfer_sign_ok"])
        self.assertTrue(ls["d_pl_sign_ok"])
        self.assertEqual(ls["sum_pos_subproj"], 0.0)
        self.assertGreaterEqual(rec["min_j_bn"], 0.0)
        self.assertGreaterEqual(rec["min_am_jn_node"], 0.0)
        self.assertGreater(rec["adhesion"]["contacted_particles_max"], 0)
        self.assertGreater(rec["adhesion"]["active_coh_particles_max"], 0)
        self.assertGreater(rec["adhesion"]["cum_D_coh"], 0.0)
        self.assertTrue(rec["tensile_stability_diag"]["neighbor_spacing_le_2h"])
        self.assertEqual(rec["tensile_stability_diag"]["internal_empty_cells"], 0)

    def test_T_3B4_theta_react_total_gap_exclusion_circular_seam_and_3cat(self) -> None:
        """T_3B4: empty-arc exclusion, circular +-180 deg seam merge, 3-category sum=7, pure-tension & 1-pt ATTACHED."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        gap_rad_36c = 4.0 * (1.0 / cm.grid_of(36)) / cm.R_AM  # 2.122066 deg
        # Separated two disks: 0, 1 deg and 10, 11 deg -> sum = 2.0 deg (empty 8 deg excluded!)
        ang_sep = np.radians([0.0, 1.0, 10.0, 11.0])
        self.assertAlmostEqual(s3b.compute_occupied_angular_coverage_deg(ang_sep, gap_rad=gap_rad_36c), 2.0, places=12)
        # Single point -> 0.0 deg
        self.assertAlmostEqual(s3b.compute_occupied_angular_coverage_deg(np.radians([5.0]), gap_rad=gap_rad_36c), 0.0, places=12)
        # Circular +-180 seam: 179.5 deg and -179.5 deg -> 1.0 deg (not 359 deg!)
        ang_seam = np.radians([179.5, -179.5])
        self.assertAlmostEqual(s3b.compute_occupied_angular_coverage_deg(ang_seam, gap_rad=gap_rad_36c), 1.0, places=12)

        # Per-disk 3-category classifier (Codex V2-B03)
        self.assertEqual(s3b.classify_disk_3cat(True, [0.0, 0.0], [0, 0]), "DOMAIN_EXIT")
        self.assertEqual(s3b.classify_disk_3cat(False, [0.0, 0.0], [0, 0]), "SEPARATED")
        # Pure tension (comp_only == 0, active_coh > 0) -> ATTACHED
        self.assertEqual(s3b.classify_disk_3cat(False, [0.0, 0.0], [0, 1]), "ATTACHED")
        # Single-point compressive contact (angle 0 deg but am_jn_tot > 0) -> ATTACHED
        self.assertEqual(s3b.classify_disk_3cat(False, [0.0, 1e-12], [0, 0]), "ATTACHED")

    def test_T_3B5_specs_nsub_and_evaluators_fail_closed(self) -> None:
        """T_3B5: 3B-0 (7 arms) & 3B-1 (9 arms, max n_sub=2) specs, L&NEG&C gating, denominator, NaN/None/tol checks."""
        import coating_mpm_stage3b as s3b

        sp0 = s3b.build_stage3b0_specs()
        self.assertEqual(len(sp0), 7)
        self.assertIn("S3B0_C36_MU50_DT36_S101", [s["arm_id"] for s in sp0])

        sp1 = s3b.build_stage3b1_specs()
        self.assertEqual(len(sp1), 9)
        self.assertEqual(max(s["n_sub"] for s in sp1), 2)
        self.assertGreaterEqual(min(s["T_coh_over_dt_eff"] for s in sp1), 20.0)
        sp1_ext = s3b.build_stage3b1_specs(include_cond_w1e4=True)
        self.assertEqual(len(sp1_ext), 10)
        self.assertEqual(sp1_ext[-1]["n_sub"], 3)
        self.assertGreaterEqual(sp1_ext[-1]["T_coh_over_dt_eff"], 20.0)

        # Clean 3B-0 PASS
        r0 = _make_synthetic_3b0_results()
        ev0 = s3b.evaluate_stage3b0_suite(r0)
        self.assertEqual(ev0["verdict"], "3B0_PASS")
        self.assertTrue(all(ev0["gates"].values()))
        json.dumps(ev0, allow_nan=False)

        # Codex V2-B03 counterexample: G3B0-L & G3B0-NEG pass, G3B0-C fails -> MUST HOLD!
        r0_c = copy.deepcopy(r0)
        # 100 vs 95 with DT2 as denominator: |95 - 100| / 95 = 5.263% > 5% -> FAIL
        r0_c["S3B0_C36_MU50_DT36_S202"]["I_pinch"] = 100.0
        r0_c["S3B0_C36_MU50_DT36H_S202"]["I_pinch"] = 95.0
        ev0_c = s3b.evaluate_stage3b0_suite(r0_c)
        self.assertTrue(ev0_c["gates"]["G3B0-L"])
        self.assertTrue(ev0_c["gates"]["G3B0-NEG"])
        self.assertFalse(ev0_c["gates"]["G3B0-C"])
        self.assertEqual(ev0_c["verdict"], "3B0_HOLD")

        # Clean 3B-1 PASS
        r1, b0 = _make_synthetic_3b1_results()
        ev1 = s3b.evaluate_stage3b1_suite(r1, b0)
        self.assertEqual(ev1["verdict"], "3B1_PASS")
        self.assertTrue(all(ev1["gates"].values()))
        json.dumps(ev1, allow_nan=False)

        # Adjacent -1.000001 deg drop fails G3B1-MONO
        r1_drop = copy.deepcopy(r1)
        r1_drop["S3B1_C36_MU50_W3e2_SC05_S202"]["bar_theta_react_total_deg"]["eps"] = 41.0 - 1.000001
        ev1_drop = s3b.evaluate_stage3b1_suite(r1_drop, b0)
        self.assertFalse(ev1_drop["gates"]["G3B1-MONO"])
        self.assertEqual(ev1_drop["verdict"], "3B1_HOLD")

        # n_attached decrease fails G3B1-MONO
        r1_att = copy.deepcopy(r1)
        r1_att["S3B1_C36_MU50_W3e2_SC05_S202"]["n_attached"] = 4
        ev1_att = s3b.evaluate_stage3b1_suite(r1_att, b0)
        self.assertFalse(ev1_att["gates"]["G3B1-MONO"])
        self.assertEqual(ev1_att["verdict"], "3B1_HOLD")

        # NaN w_ad fails G3B1-LEDGER and remains JSON-safe
        r1_nan = copy.deepcopy(r1)
        r1_nan["S3B1_C36_MU50_W3e3_SC05_S202"]["w_ad"] = float("nan")
        ev1_nan = s3b.evaluate_stage3b1_suite(r1_nan, b0)
        self.assertFalse(ev1_nan["gates"]["G3B1-LEDGER"])
        self.assertEqual(ev1_nan["verdict"], "3B1_HOLD")
        json.dumps(ev1_nan, allow_nan=False)

    def test_T_3B6_stage3b0_block_hygiene_sha256sum_c_and_deidentified_env(self) -> None:
        """T_3B6 (P3-02/P3-03/V2-A02): Stage 3B-0 run block check, zero host aliases, sha256sum -c 100% PASS."""
        import make_coating_stage3b0_block as mk

        res = subprocess.run(
            [sys.executable, str(REPO / "scripts/make_coating_stage3b0_block.py"), "--check"],
            cwd=str(REPO), capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, f"--check failed: {res.stdout}\n{res.stderr}")

        out_dir = REPO / "docs/reviews/coating_stage3b0_run_20261210"
        sh_path = out_dir / "s3b0_run.sh"
        blk_path = out_dir / "s3b0_block.txt"
        self.assertTrue(sh_path.is_file())
        self.assertTrue(blk_path.is_file())
        for p in (sh_path, blk_path):
            b = p.read_bytes()
            self.assertNotIn(b"\r", b)
            t = b.decode("utf-8").lower()
            for alias in tuple("".join(parts) for parts in (("hi", "t2"), ("ib", "b"), ("kg", "y"), ("ga", "bia"))):
                self.assertNotIn(alias, t, f"V2-A02 host alias {alias!r} leaked in {p.name}")
        self.assertNotIn(b"!", blk_path.read_bytes())

        if os.name == "posix":
            r_syn = subprocess.run(["bash", "-n", str(sh_path)], capture_output=True, text=True)
            self.assertEqual(r_syn.returncode, 0, r_syn.stderr)

            with tempfile.TemporaryDirectory(prefix="s3b0_e2e_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                import coating_mpm_stage3b as s3b
                r0_t6 = _make_synthetic_3b0_results()
                s0_t6 = s3b.evaluate_stage3b0_suite(r0_t6)
                for sp in s3b.build_stage3b0_specs():
                    aid = sp["arm_id"]
                    (out_d / aid).mkdir()
                    (out_d / aid / "arm_receipt.json").write_text(json.dumps(r0_t6[aid], allow_nan=False) + "\n", encoding="utf-8")
                (out_d / "stage3b0_summary.json").write_text(json.dumps(s0_t6, allow_nan=False) + "\n", encoding="utf-8")

                sh_copy = run_d / "s3b0_run.sh"
                sh_copy.write_bytes(sh_path.read_bytes())
                sh_copy.chmod(sh_copy.stat().st_mode | stat.S_IXUSR)

                env = os.environ.copy()
                env["RUN_DIR"] = str(run_d)
                env["CODE_ROOT"] = str(REPO)
                env["OUT_DIR"] = str(out_d)
                env["PY_VENV"] = sys.executable
                env["HOST_ROLE"] = "cpu_cluster"

                # Start without both flags must be refused (rc 2)
                for flg in ([], ["--confirm-first-author-go"], ["--confirm-dft-notified"]):
                    r_st = subprocess.run(["bash", str(sh_copy), "start"] + flg, env=env, capture_output=True, text=True)
                    self.assertEqual(r_st.returncode, 2)

                r_b = subprocess.run(["bash", str(sh_copy), "bundle"], env=env, capture_output=True, text=True)
                self.assertEqual(r_b.returncode, 0, f"bundle failed: {r_b.stdout}\n{r_b.stderr}")
                tgz = run_d / "stage3b0_receipt.tgz"
                self.assertTrue(tgz.is_file())
                unpack = td_p / "unpack"
                unpack.mkdir()
                with tarfile.open(tgz, "r:gz") as tf:
                    tf.extractall(unpack, filter="data")
                sums_txt = (unpack / "SHA256SUMS.txt").read_text(encoding="utf-8")
                self.assertNotIn("SHA256SUMS.txt", sums_txt)
                r_c = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS.txt"], cwd=str(unpack), capture_output=True, text=True)
                self.assertEqual(r_c.returncode, 0, r_c.stderr)
                env_j = json.loads((unpack / "env_host.json").read_text(encoding="utf-8"))
                self.assertEqual(env_j["host_role"], "cpu_cluster")
                self.assertGreaterEqual(int(env_j["os_cpu_count"]), 1)
                self.assertGreaterEqual(int(env_j["nproc_count"]), 1)
        self.assertTrue(callable(mk.build_script_and_block))

    def test_T_3B7_partial_domain_exit_disk_isolation_and_e_exit_ledger(self) -> None:
        """T_3B7 (SUPP3B-B-P1-04 & Codex V2-B03): RELEASE partial exit isolates 1 disk with exact E_exit (no affine double-count); PINCH exit aborts."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        eng = cm.load_engine()
        dt12 = cm.dt_cfl(12)
        h12 = 1.0 / cm.grid_of(12)

        # (a) Unit verification of zero affine double-counting in compute_disk_exit_energy
        vol_d = np.array([1.0e-5, 1.0e-5])
        v_d = np.array([[0.1, 0.2], [-0.05, 0.15]])
        aff_d = np.array([[[1.0, 0.5], [-0.3, 0.8]], [[0.4, -0.2], [0.6, -0.5]]])
        el_d = np.broadcast_to(np.eye(2), (2, 2, 2)).copy()
        ed = s3b.compute_disk_exit_energy(vol_d, v_d, aff_d, el_d, 1.2e-9, h12)
        self.assertAlmostEqual(ed["ke_apic_d"], cm.apic_ke(vol_d, v_d, aff_d, h12), places=15)
        self.assertAlmostEqual(ed["ke_apic_d"], ed["ke_trans_d"] + ed["ke_affine_d"], places=15)
        self.assertAlmostEqual(ed["delta_e_exit_d"], ed["ke_apic_d"] + ed["u_el_d"] + ed["e_coh_d"], places=15)
        self.assertGreater(ed["ke_affine_d"], 0.0)
        # Double-counting affine would create non-zero residual > 1e-12
        self.assertGreater(abs((ed["delta_e_exit_d"] + ed["ke_affine_d"]) - ed["delta_e_exit_d"]) / ed["delta_e_exit_d"], 1e-12)

        # (b) Synthetic RELEASE partial exit: propel rightmost disk cleanly past x = 1 - 0.5h (unobstructed by blade)
        geom = s3b.build_stage3b_cluster_geometry(seed=202, cells=12)
        exit_disk = int(np.argmax(geom["se_centers"][:, 0]))
        spec_rel = {
            "arm_id": "T3B7_PARTIAL_EXIT_REL",
            "registration": s3b.STAGE3B0_REGISTRATION,
            "study_scope": "T3B7_TEST",
            "cells": 12,
            "seed": 202,
            "mu": 0.5,
            "w_star": 0.0,
            "w_ad": 0.0,
            "sigma_c": 0.5 * cm.SIGMA_Y,
            "contact_mode": "legacy_node",
            "dt_nominal": dt12,
            "dt_eff": dt12,
            "n_sub": 1,
            "limit_s": 120.0,
        }
        custom_rel = [
            ("RELEASE", 40, dt12, 0.0, +cm.V_B),
            ("HOLD_FREE", 10, dt12, 0.0, 0.0),
        ]
        # Horizontal velocity (+15.0, 0.0) propels exit_disk past x = 1 - 0.5h within ~32 steps with zero blade impact
        rec_rel = s3b.run_stage3b_cluster_arm(
            eng, spec_rel, custom_phases=custom_rel,
            init_disk_vel_override={exit_disk: (+15.0, 0.0)},
        )
        self.assertEqual(rec_rel["status"], "COMPLETE")
        self.assertGreaterEqual(rec_rel["n_domain_exit"], 1)
        self.assertEqual(rec_rel["per_disk_categories"][exit_disk], "DOMAIN_EXIT")
        self.assertEqual(rec_rel["n_attached"] + rec_rel["n_separated"] + rec_rel["n_domain_exit"], 7)
        self.assertGreater(rec_rel["ledger_summary"]["cum_E_exit"], 0.0)
        self.assertLessEqual(rec_rel["ledger_summary"]["max_identity_rel_residual"], 1e-12)
        ex_rec = rec_rel["exited_disks"][str(exit_disk)]
        self.assertIn("ke_trans_d", ex_rec)
        self.assertIn("ke_affine_d", ex_rec)

        # (c) Synthetic PINCH exit: MUST immediately abort with DOMAIN_EXIT_PINCH (TECH_HOLD)
        custom_pinch = [("PINCH", 45, dt12, 0.0, -cm.V_B)]
        rec_p = s3b.run_stage3b_cluster_arm(
            eng, spec_rel, custom_phases=custom_pinch,
            init_disk_vel_override={exit_disk: (+15.0, 0.0)},
        )
        self.assertEqual(rec_p["status"], "DOMAIN_EXIT_PINCH")
        self.assertFalse(rec_p["pinch_dwell_completed"])

    def test_IM01_oblique_mu0_zero_tangential_disp_local_normals_and_pos_gap(self) -> None:
        """IM-01: Stage 3B com_centerline normal passes oblique mu=0 zero tangential disp, per-node <=5 deg & +0.01h gap."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        eng = cm.load_engine()
        n_chk = s3b.check_c307_section3_6_normals(eng, cells=12)
        self.assertTrue(n_chk["pass"], f"IM-01 failed: {n_chk}")
        self.assertEqual(n_chk["se_se_normal_mode"], "com_centerline")
        self.assertLessEqual(n_chk["max_local_node_normal_err_deg"], 5.0)
        self.assertEqual(n_chk["local_nodes_gt_5deg_total"], 0)
        self.assertTrue(n_chk["positive_gap_zero_impulse_ok"])
        for tag in ("0deg", "22.5deg", "30deg", "45deg"):
            rec = n_chk["per_angle"][tag]["mu00"]
            self.assertLessEqual(rec["tan_over_norm"], 1e-12, f"{tag} tan_over_norm={rec['tan_over_norm']}")
            self.assertLessEqual(rec["relative_transverse_disp_per_step"], 1e-12, f"{tag} disp={rec['relative_transverse_disp_per_step']}")

    def test_IM02_IM03_IM04_IM06_strict_validator_ledger_boundary_and_prereq(self) -> None:
        """IM-02/03/04/06: reject truncated/bad-exit/pos-subproj/string-bool/NaN/missing-window/3B0_HOLD->3B1; accept 5.0% tie."""
        import coating_mpm_stage3b as s3b

        r0 = _make_synthetic_3b0_results()
        self.assertEqual(s3b.evaluate_stage3b0_suite(r0)["verdict"], "3B0_PASS")

        # IM-02: 1-step truncated arm rejected
        r_trunc = copy.deepcopy(r0)
        r_trunc["S3B0_C36_MU50_DT36_S202"]["steps_done"] = 1
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_trunc)["verdict"], "3B0_HOLD")

        # IM-02: missing/negative/mismatched cum_E_exit, missing exited_disks, wrong COMPLETE_ALL_EXITED, physics_result=True, wrong arm_id
        for mut in (
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].pop("cum_E_exit"),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("cum_E_exit", -1.0),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("cum_E_exit", 9.9e-6),
            lambda d: d["S3B0_C36_MU50_DT36_S202"].__setitem__("exited_disks", {}),
            lambda d: d["S3B0_C36_MU50_DT36_S202"].__setitem__("status", "COMPLETE_ALL_EXITED"),
            lambda d: d["S3B0_C36_MU50_DT36_S202"].__setitem__("physics_result", True),
            lambda d: d["S3B0_C36_MU50_DT36_S202"].__setitem__("arm_id", "WRONG_ID"),
            lambda d: d["S3B0_C36_MU50_DT36_S202"].pop("per_disk_separation"),
        ):
            rm = copy.deepcopy(r0)
            mut(rm)
            ev = s3b.evaluate_stage3b0_suite(rm)
            self.assertEqual(ev["verdict"], "3B0_HOLD")
            json.dumps(ev, allow_nan=False)

        # IM-03: strict sum_pos_subproj == 0.0, registered id_res, strict bool/finite/sign, no exceptions on null/deleted fields
        for mut in (
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("sum_pos_subproj", 5e-14),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("max_registered_identity_rel_residual", 2e-12),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("d_xfer_sign_ok", float("nan")),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("d_pl_sign_ok", "false"),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("cum_D_xfer", -1.0),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].pop("d_xfer_sign_ok"),
            lambda d: d["S3B0_C36_MU50_DT36_S202"]["ledger_summary"].__setitem__("cum_D_coh", None),
            lambda d: d.__setitem__("S3B0_C36_MU50_DT36_S202", None),
        ):
            rm = copy.deepcopy(r0)
            mut(rm)
            ev = s3b.evaluate_stage3b0_suite(rm)
            self.assertEqual(ev["verdict"], "3B0_HOLD")
            json.dumps(ev, allow_nan=False)

        # IM-04: closed 5.0% decimal boundary (0.95/1.00 and 1.05/1.00 PASS; 0.94999/1.00 FAIL) & missing P_bar_W_half FAIL
        for base_v, want_ok in ((0.95, True), (1.05, True), (0.94999, False)):
            r_tie = copy.deepcopy(r0)
            r_tie["S3B0_C24_MU50_DT24_S202"]["I_pinch"] = base_v
            r_tie["S3B0_C24_MU50_DT24H_S202"]["I_pinch"] = 1.00
            ev_t = s3b.evaluate_stage3b0_suite(r_tie)
            self.assertEqual(ev_t["gates"]["G3B0-C"], want_ok, f"base={base_v} got {ev_t['details']['G3B0-C']['dt24_pair']['I_pinch']}")
        r_nowin = copy.deepcopy(r0)
        r_nowin["S3B0_C18_MU50_DT36_S202"]["P_bar_W_half"] = None
        self.assertFalse(s3b.evaluate_stage3b0_suite(r_nowin)["gates"]["G3B0-C"])

        # IM-03 (3B-1) + IM-06 (3B0_HOLD blocks 3B-1!)
        r1, b0 = _make_synthetic_3b1_results()
        self.assertEqual(s3b.evaluate_stage3b1_suite(r1, b0)["verdict"], "3B1_PASS")

        # 3B-0 HOLD (G3B0-C fails) -> 3B-1 MUST HOLD!
        b0_hold = copy.deepcopy(b0)
        b0_hold["S3B0_C36_MU50_DT36H_S202"]["I_pinch"] = 2.0
        ev1_blk = s3b.evaluate_stage3b1_suite(r1, b0_hold)
        self.assertEqual(ev1_blk["verdict"], "3B1_HOLD")
        self.assertFalse(ev1_blk["gates"]["G3B0-PREREQ"])

        # Partial 3B-0 (only W0 arm) -> 3B-1 MUST HOLD!
        ev1_part = s3b.evaluate_stage3b1_suite(r1, {"S3B0_C36_MU50_DT36_S202": b0["S3B0_C36_MU50_DT36_S202"]})
        self.assertEqual(ev1_part["verdict"], "3B1_HOLD")

        # 3B-1 out-of-range theta (361, -1), strict T_coh/dt_eff < 20, missing cum_D_coh
        for mut in (
            lambda d: d["S3B1_C36_MU50_W3e3_SC05_S202"]["bar_theta_react_total_deg"].__setitem__("eps", 361.0),
            lambda d: d["S3B1_C36_MU50_W3e3_SC05_S202"]["bar_theta_react_total_deg"].__setitem__("eps", -0.5),
            lambda d: d["S3B1_C36_MU50_W3e3_SC05_S202"]["adhesion"].__setitem__("T_coh_over_dt_eff", 19.9999999999995),
            lambda d: d["S3B1_C36_MU50_W3e3_SC05_S202"]["ledger_summary"].pop("cum_D_coh"),
        ):
            r1m = copy.deepcopy(r1)
            mut(r1m)
            ev = s3b.evaluate_stage3b1_suite(r1m, b0)
            self.assertEqual(ev["verdict"], "3B1_HOLD")
            json.dumps(ev, allow_nan=False)

    def test_IM05_IM09_dry_bench_slurm_fail_bundle_exact7_and_tar_neutral(self) -> None:
        """IM-05/09: dry-bench fails on stubbed TIME_LIMIT; squeue rc!=0 blocks; wrong-dir/bad-role bundle refused; neutral tar."""
        import unittest.mock as mock
        import coating_mpm_stage3b as s3b
        import make_coating_stage3b0_block as mk

        # IM-05: failed/truncated dry probe must NOT report DRY_BENCH_OK
        bad_rec = {"status": "TIME_LIMIT", "steps_done": 1, "elapsed_s": 0.001, "ms_per_step": 1.0, "I_pinch": 0.0}
        with mock.patch.object(s3b, "run_stage3b_cluster_arm", return_value=bad_rec):
            res_dry = s3b.run_stage3b_dry_timing(engine=None)
            self.assertEqual(res_dry["status"], "DRY_BENCH_FAIL")
            self.assertFalse(res_dry["fits_36h_budget"])

        # IM-09: --make-code-tgz has neutral uid/gid/uname/gname AND zero forbidden alias hits across all members
        forbidden = tuple("".join(p) for p in (("hi", "t2"), ("ib", "b"), ("kg", "y"), ("ga", "bia")))
        with tempfile.TemporaryDirectory(prefix="im09_code_") as td:
            tgz_c = Path(td) / "code.tgz"
            self.assertEqual(mk.make_code_tgz(tgz_c), 0)
            with tarfile.open(tgz_c, "r:gz") as tf:
                for m in tf.getmembers():
                    self.assertEqual(m.uid, 0)
                    self.assertEqual(m.gid, 0)
                    self.assertIn(m.uname, ("", "root"))
                    self.assertIn(m.gname, ("", "root"))
                    f_obj = tf.extractfile(m)
                    if f_obj is not None:
                        txt = f_obj.read().decode("utf-8", errors="ignore").lower()
                        for al in forbidden:
                            self.assertNotIn(al, txt, f"Alias {al!r} leaked in code tar member {m.name}")

        if os.name == "posix":
            sh_path = REPO / "docs/reviews/coating_stage3b0_run_20261210/s3b0_run.sh"
            with tempfile.TemporaryDirectory(prefix="im05_e2e_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                sh_c = run_d / "s3b0_run.sh"
                sh_c.write_bytes(sh_path.read_bytes())
                sh_c.chmod(sh_c.stat().st_mode | stat.S_IXUSR)

                # Pack real code dir
                code_tgz = td_p / "code.tgz"
                self.assertEqual(mk.make_code_tgz(code_tgz), 0)
                (run_d / "code").mkdir()
                with tarfile.open(code_tgz, "r:gz") as tf:
                    tf.extractall(run_d / "code", filter="data")

                # IM-05: fake squeue returning rc=23 MUST fail check & start!
                fbin = td_p / "fakebin"
                fbin.mkdir()
                for nm, body in (
                    ("sinfo", "#!/bin/bash\necho 'cpu*|up|14-00:00:00|4|mix|0/608/0/608'\n"),
                    ("squeue", "#!/bin/bash\nexit 23\n"),
                    ("sbatch", "#!/bin/bash\necho 999\n"),
                ):
                    p = fbin / nm
                    p.write_text(body, encoding="utf-8", newline="\n")
                    p.chmod(p.stat().st_mode | stat.S_IXUSR)
                env_s = os.environ.copy()
                env_s["PATH"] = f"{fbin}:{env_s.get('PATH', '')}"
                env_s["RUN_DIR"] = str(run_d)
                env_s["CODE_ROOT"] = str(run_d / "code")
                env_s["OUT_DIR"] = str(out_d)
                env_s["PY_VENV"] = sys.executable
                env_s["RUN_MODE"] = "slurm"
                env_s["HOST_ROLE"] = "cpu_cluster"
                r_q = subprocess.run(["bash", str(sh_c), "check"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_q.returncode, 2, f"squeue rc=23 should fail check: {r_q.stdout}")

                # IM-05: wrong arm dir name outside S3B0_* -> bundle MUST refuse (rc=2)
                sp0 = s3b.build_stage3b0_specs()
                r0_syn = _make_synthetic_3b0_results()
                s0_syn = s3b.evaluate_stage3b0_suite(r0_syn)
                for idx, sp in enumerate(sp0):
                    dname = "WRONG_DIR" if idx == 0 else sp["arm_id"]
                    (out_d / dname).mkdir()
                    (out_d / dname / "arm_receipt.json").write_text(json.dumps(r0_syn[sp["arm_id"]], allow_nan=False) + "\n", encoding="utf-8")
                (out_d / "stage3b0_summary.json").write_text(json.dumps(s0_syn, allow_nan=False) + "\n", encoding="utf-8")
                r_wb = subprocess.run(["bash", str(sh_c), "bundle"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_wb.returncode, 2, f"wrong dir bundle should fail: {r_wb.stdout}")

                # Fix dir name, then test bad HOST_ROLE on bundle -> MUST refuse (rc=2)
                (out_d / "WRONG_DIR").rename(out_d / sp0[0]["arm_id"])
                env_bad = dict(env_s, HOST_ROLE="invalid_host")
                r_br = subprocess.run(["bash", str(sh_c), "bundle"], env=env_bad, capture_output=True, text=True)
                self.assertEqual(r_br.returncode, 2, f"invalid HOST_ROLE bundle should fail: {r_br.stdout}")

                # Valid bundle -> check tar owner neutrality (IM-09) and verified_complete class
                r_ok = subprocess.run(["bash", str(sh_c), "bundle"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_ok.returncode, 0, f"valid bundle failed: {r_ok.stdout}\n{r_ok.stderr}")
                with tarfile.open(run_d / "stage3b0_receipt.tgz", "r:gz") as tf:
                    for m in tf.getmembers():
                        if m.isfile():
                            self.assertEqual(m.uid, 0)
                            self.assertEqual(m.gid, 0)
                            self.assertIn(m.uname, ("", "root"))
                            self.assertIn(m.gname, ("", "root"))

    def test_IM07_IM08_IM10_cohesive_work_ablation_floodfill_void_and_dwell_end_lcjn(self) -> None:
        """IM-07 (cohesive work balance & zero-force ablation), IM-08 (2-cell flood-fill void), IM-10 (exit-before-tail & sep)."""
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b

        # IM-08: 5x5 cell block with 2 adjacent internal empty cells -> MUST report 2 (not 0!)
        g = 100
        h = 1.0 / g
        pts_2void = []
        for ix in range(10, 15):
            for iy in range(10, 15):
                if (ix, iy) in ((12, 12), (12, 13)):
                    continue
                pts_2void.append([(ix + 0.5) * h, (iy + 0.5) * h])
        self.assertEqual(s3b._compute_internal_empty_cells_for_points(np.asarray(pts_2void), g), 2)
        # Boundary notch connected to exterior -> 0 internal voids
        pts_notch = [[(ix + 0.5) * h, (iy + 0.5) * h] for ix in range(10, 15) for iy in range(10, 15) if (ix, iy) not in ((12, 14), (12, 13))]
        self.assertEqual(s3b._compute_internal_empty_cells_for_points(np.asarray(pts_notch), g), 0)

        # IM-07: active cohesive run records independent opening work matching E_coh + D_coh; zero-force ablation fails!
        eng = cm.load_engine()
        dt12 = cm.dt_cfl(12)
        sp = {
            "arm_id": "IM07_WORK_TEST",
            "registration": s3b.STAGE3B1_REGISTRATION,
            "study_scope": "IM07_TEST",
            "cells": 12, "seed": 202, "mu": 0.5,
            "w_star": 3e-3, "w_ad": 3e-3 * cm.SIGMA_Y * cm.D_SE,
            "sigma_c": 0.5 * cm.SIGMA_Y, "contact_mode": "legacy_node",
            "dt_nominal": dt12, "dt_eff": dt12, "n_sub": 1, "limit_s": 120.0,
        }
        ph = [
            ("PINCH", 450, dt12, 0.0, -cm.V_B * 6.0),
            ("DWELL", 20, dt12, 0.0, 0.0),
            ("RELEASE", 250, dt12, 0.0, +cm.V_B * 6.0),
            ("HOLD_FREE", 180, dt12, 0.0, 0.0),
        ]
        r_ok = s3b.run_stage3b_cluster_arm(eng, sp, custom_phases=ph)
        self.assertGreater(r_ok["adhesion"]["cum_w_coh_open"], 0.0)
        self.assertLess(r_ok["adhesion"]["coh_work_balance_rel_err"], 0.05)
        self.assertLessEqual(r_ok["ledger_summary"]["max_registered_identity_rel_residual"], 1e-12)
        self.assertIn("L_c_jn_dwell_half_diag", r_ok)
        self.assertEqual(len(r_ok["per_disk_separation"]), 7)
        # Zero-force ablation counterexample MUST yield 100% cohesive work balance error (caught!)
        r_zero = s3b.run_stage3b_cluster_arm(eng, sp, custom_phases=ph, _disable_p2g_coh_force_for_test=True)
        self.assertEqual(r_zero["adhesion"]["cum_w_coh_open"], 0.0)
        self.assertAlmostEqual(r_zero["adhesion"]["coh_work_balance_rel_err"], 1.0, places=6)

    def test_IM02_IM03_IM05_IM07_IM10_impl2_closure_counterexamples(self) -> None:
        """Codex COAT3B-IMPL2-1210 5 remaining closures: IM-02, IM-03, IM-05, IM-07, IM-10."""
        import contextlib
        import io
        import unittest.mock as mock
        from types import SimpleNamespace
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b
        import make_coating_stage3b0_block as mk

        r0 = _make_synthetic_3b0_results()
        aid0 = "S3B0_C36_MU50_DT36_S202"
        self.assertEqual(s3b.evaluate_stage3b0_suite(r0)["verdict"], "3B0_PASS")

        # IM-02: missing/invalid exit_time, com_v, phase-step mismatch, exit_phase conflict, sep_step > end, sep_time < 0
        for mut in (
            lambda d: d[aid0]["exited_disks"]["5"].pop("exit_time"),
            lambda d: d[aid0]["exited_disks"]["5"].pop("com_v"),
            lambda d: d[aid0]["exited_disks"]["5"].__setitem__("exit_time", -1.0),
            lambda d: d[aid0]["exited_disks"]["5"].__setitem__("com_v", ["bad", None]),
            lambda d: (d[aid0]["exited_disks"]["6"].__setitem__("exit_step", 1), d[aid0]["per_disk_separation"][6].__setitem__("exit_step", 1)),
            lambda d: d[aid0]["per_disk_separation"][6].__setitem__("exit_phase", "PINCH"),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_step", d[aid0]["steps_done"] + 1),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_time", -1.0),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_step", 1),
        ):
            rm = copy.deepcopy(r0)
            mut(rm)
            ev = s3b.evaluate_stage3b0_suite(rm)
            self.assertEqual(ev["verdict"], "3B0_HOLD")
            json.dumps(ev, allow_nan=False)

        # IM-03: negative residuals, step registered denominator counterexample, and stale PASS overwrite on unhashable/null
        for rk in ("max_identity_rel_residual", "max_registered_identity_rel_residual", "max_registered_step_identity_rel_residual"):
            rm = copy.deepcopy(r0)
            rm[aid0]["ledger_summary"][rk] = -1.0
            self.assertEqual(s3b.evaluate_stage3b0_suite(rm)["verdict"], "3B0_HOLD")

        ls_step = copy.deepcopy(r0[aid0]["ledger_summary"])
        ls_step["max_registered_step_identity_rel_residual"] = 1.89461e-12
        ls_step["max_registered_cum_identity_rel_residual"] = 5.99970e-13
        ls_step["max_registered_identity_rel_residual"] = 5.99970e-13
        self.assertFalse(s3b._verify_finite_gl(ls_step)["pass"])

        with tempfile.TemporaryDirectory(prefix="im03_stale_") as td:
            out_d = Path(td) / "out"
            def _write_all(rows: dict) -> None:
                for k, v in rows.items():
                    p = out_d / k / "arm_receipt.json"
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(json.dumps(v, allow_nan=False) + "\n", encoding="utf-8")
            for mut_kind in ("null", "bad_cat", "bad_status"):
                _write_all(r0)
                with contextlib.redirect_stdout(io.StringIO()):
                    rc0 = s3b.main(["--evaluate-only", "--run-3b0", "--out", str(out_d), "--allow-no-git"])
                self.assertEqual(rc0, 0)
                self.assertEqual(json.loads((out_d / "stage3b0_summary.json").read_text("utf-8"))["verdict"], "3B0_PASS")
                dm = copy.deepcopy(r0)
                if mut_kind == "null":
                    dm[aid0] = None
                elif mut_kind == "bad_cat":
                    dm[aid0]["per_disk_categories"][0] = {}
                else:
                    dm[aid0]["status"] = []
                _write_all(dm)
                with contextlib.redirect_stdout(io.StringIO()):
                    s3b.main(["--evaluate-only", "--run-3b0", "--out", str(out_d), "--allow-no-git"])
                summ_after = json.loads((out_d / "stage3b0_summary.json").read_text("utf-8"))
                self.assertEqual(summ_after["verdict"], "3B0_HOLD", f"stale PASS survived on {mut_kind}")

        # IM-05: squeue rc=0 with non-numeric CPU token ('missing') MUST fail check; bundle with empty PY_VENV MUST fail
        if os.name == "posix":
            sh_path = REPO / "docs/reviews/coating_stage3b0_run_20261210/s3b0_run.sh"
            with tempfile.TemporaryDirectory(prefix="im05_r2_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                sh_c = run_d / "s3b0_run.sh"
                sh_c.write_bytes(sh_path.read_bytes())
                sh_c.chmod(sh_c.stat().st_mode | stat.S_IXUSR)
                code_tgz = td_p / "code.tgz"
                self.assertEqual(mk.make_code_tgz(code_tgz), 0)
                (run_d / "code").mkdir()
                with tarfile.open(code_tgz, "r:gz") as tf:
                    tf.extractall(run_d / "code", filter="data")
                fbin = td_p / "fakebin"
                fbin.mkdir()
                for nm, body in (
                    ("sinfo", "#!/bin/bash\necho 'cpu*|up|14-00:00:00|4|mix|0/608/0/608'\n"),
                    ("squeue", "#!/bin/bash\nif [[ \"$*\" == *\"%q %C\"* ]]; then echo 'cpu-60 missing'; fi\nexit 0\n"),
                    ("sbatch", "#!/bin/bash\necho 999\n"),
                ):
                    p = fbin / nm
                    p.write_text(body, encoding="utf-8", newline="\n")
                    p.chmod(p.stat().st_mode | stat.S_IXUSR)
                env_s = os.environ.copy()
                env_s["PATH"] = f"{fbin}:{env_s.get('PATH', '')}"
                env_s["RUN_DIR"] = str(run_d)
                env_s["CODE_ROOT"] = str(run_d / "code")
                env_s["OUT_DIR"] = str(out_d)
                env_s["PY_VENV"] = sys.executable
                env_s["RUN_MODE"] = "slurm"
                env_s["HOST_ROLE"] = "cpu_cluster"
                r_badcpu = subprocess.run(["bash", str(sh_c), "check"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_badcpu.returncode, 2, f"non-numeric squeue CPU should fail: {r_badcpu.stdout}")

                sp0 = s3b.build_stage3b0_specs()
                for sp in sp0:
                    (out_d / sp["arm_id"]).mkdir()
                    (out_d / sp["arm_id"] / "arm_receipt.json").write_text(json.dumps({"arm_id": sp["arm_id"]}) + "\n", encoding="utf-8")
                (out_d / "stage3b0_summary.json").write_text(json.dumps({"verdict": "3B0_PASS"}) + "\n", encoding="utf-8")
                # Empty PY_VENV must refuse bundle (even with mismatched arm_id)
                (out_d / sp0[0]["arm_id"] / "arm_receipt.json").write_text(json.dumps({"arm_id": sp0[1]["arm_id"]}) + "\n", encoding="utf-8")
                r_novenv = subprocess.run(["bash", str(sh_c), "bundle"], env=dict(env_s, PY_VENV=""), capture_output=True, text=True)
                self.assertEqual(r_novenv.returncode, 2, f"bundle without PY_VENV should refuse: {r_novenv.stdout}")

        # IM-10: truly unclamped raw AM nodal impulse (-1e-15 NOT erased to 0.0) & early PINCH abort leaves separation None
        dt12 = cm.dt_cfl(12)
        def _stub_neg(xy, mass, gv, *a, **kw):
            gv[:, 0] = [-1.0e-15, 1.0]
            return {}
        with mock.patch.object(s3b.pilot, "project_disk_se_contact", _stub_neg):
            _, _, raw_min = s3b._project_am_node_jn_with_raw_min(
                np.array([[1.0, 0.0], [1.0, 0.0]]), np.ones(2), np.zeros((2, 2)), SimpleNamespace(x=np.zeros(2)), dt12, 200
            )
        self.assertLess(raw_min, 0.0)
        self.assertAlmostEqual(raw_min, -1.0e-15, places=25)

        eng = cm.load_engine()
        geom12 = s3b.build_stage3b_cluster_geometry(seed=202, cells=12)
        exit_disk = int(np.argmax(geom12["se_centers"][:, 0]))
        sp_p = dict(
            arm_id="IM10_EARLY_ABORT", registration=s3b.STAGE3B0_REGISTRATION, study_scope="IM10_TEST",
            cells=12, seed=202, mu=0.5, w_star=0.0, w_ad=0.0, sigma_c=0.5 * cm.SIGMA_Y,
            contact_mode="legacy_node", dt_nominal=dt12, dt_eff=dt12, n_sub=1, limit_s=120.0,
        )
        r_abort = s3b.run_stage3b_cluster_arm(
            eng, sp_p, custom_phases=[("PINCH", 45, dt12, 0.0, -cm.V_B)],
            init_disk_vel_override={exit_disk: (+15.0, 0.0)},
        )
        self.assertEqual(r_abort["status"], "DOMAIN_EXIT_PINCH")
        for entry in r_abort["per_disk_separation"]:
            self.assertIsNone(entry["separation_phase"])
            self.assertIsNone(entry["separation_step"])
            self.assertEqual(entry["outcome_category"], "UNOBSERVED")

        # IM-07 (v2.3.2 ratified IM07-Q1): vector-displacement trapezoidal formula primary;
        # record all 3 P2G-applied works independently, confirm error drop & BOTH zero-force ablations
        sp_c = dict(
            arm_id="IM07_TRAP_CONV", registration=s3b.STAGE3B1_REGISTRATION, study_scope="IM07_TEST",
            cells=12, seed=202, mu=0.5, w_star=3e-3, w_ad=3e-3 * cm.SIGMA_Y * cm.D_SE,
            sigma_c=0.5 * cm.SIGMA_Y, contact_mode="legacy_node", dt_nominal=dt12, dt_eff=dt12, n_sub=1, limit_s=120.0,
        )
        ph1 = [("PINCH", 450, dt12, 0.0, -6.0 * cm.V_B), ("DWELL", 20, dt12, 0.0, 0.0), ("RELEASE", 250, dt12, 0.0, +6.0 * cm.V_B), ("HOLD_FREE", 180, dt12, 0.0, 0.0)]
        ph2 = [(p, n * 2, q / 2.0, vx, vy) for p, n, q, vx, vy in ph1]
        r_dt1 = s3b.run_stage3b_cluster_arm(eng, sp_c, custom_phases=ph1)
        r_dt2 = s3b.run_stage3b_cluster_arm(eng, dict(sp_c, dt_nominal=dt12 / 2.0, dt_eff=dt12 / 2.0), custom_phases=ph2)
        self.assertEqual(r_dt1["adhesion"]["coh_work_formula"], "v232_ratified_vector_trapezoidal_p2g_applied")
        self.assertEqual(r_dt1["adhesion"]["im07_status"], "RATIFIED_IM07_Q1_VECTOR_TRAPEZOIDAL_20261211")
        self.assertEqual(r_dt1["adhesion"]["cum_w_coh_open"], r_dt1["adhesion"]["cum_w_coh_open_trap_ratified"])
        self.assertEqual(r_dt1["adhesion"]["cum_w_coh_open"], r_dt1["adhesion"]["cum_w_coh_open_trap_proposed"])
        self.assertEqual(r_dt1["adhesion"]["coh_work_balance_rel_err"], r_dt1["adhesion"]["coh_work_balance_trap_ratified_rel_err"])
        self.assertIn("cum_w_coh_open_registered_v22", r_dt1["adhesion"])
        self.assertIn("cum_w_coh_open_mid_vel_diag", r_dt1["adhesion"])
        self.assertLess(
            r_dt2["adhesion"]["coh_work_balance_rel_err"],
            r_dt1["adhesion"]["coh_work_balance_rel_err"],
        )
        self.assertLess(r_dt2["adhesion"]["coh_work_balance_rel_err"], 1.0e-3)
        self.assertLessEqual(r_dt1["ledger_summary"]["max_registered_step_identity_rel_residual"], 1e-12)
        # Second ablation path (muting cm._bilinear_traction_only) MUST also report 0.0 work / 100% error across all 3
        orig_tr = cm._bilinear_traction_only
        with mock.patch.object(cm, "_bilinear_traction_only", lambda *a, **kw: 0.0 * orig_tr(*a, **kw)):
            r_muted = s3b.run_stage3b_cluster_arm(eng, sp_c, custom_phases=ph1)
        self.assertEqual(r_muted["adhesion"]["cum_w_coh_open"], 0.0)
        self.assertEqual(r_muted["adhesion"]["cum_w_coh_open_registered_v22"], 0.0)
        self.assertEqual(r_muted["adhesion"]["cum_w_coh_open_mid_vel_diag"], 0.0)
        self.assertAlmostEqual(r_muted["adhesion"]["coh_work_balance_rel_err"], 1.0, places=6)

    def test_IM02_IM03_IM05_IM10_strict_directive_counterexamples(self) -> None:
        """Strict directive counterexamples: exact step->time match, null/bool entries, all-exit positive,
        Codex algebraic step_counterexample, stale PASS overwrite across all entrypoints, malformed CPU tokens,
        bundle refusal on truncated/verdict-mismatched receipts + bundle-partial separation, IM-10 raw vs cleaned."""
        import contextlib
        import io
        import unittest.mock as mock
        import coating_mpm_stage3a as cm
        import coating_mpm_stage3b as s3b
        import make_coating_stage3b0_block as mk

        r0 = _make_synthetic_3b0_results()
        aid0 = "S3B0_C36_MU50_DT36_S202"
        sp0_map = {sp["arm_id"]: sp for sp in s3b.build_stage3b0_specs()}

        # IM-02: exact step->time recomputation mismatch WITHIN same phase, null entry, bool in com_v
        phs0 = s3b.build_stage3b_phases(sp0_map[aid0]["dt_eff"])
        t_hf_start = phs0[0][1] * phs0[0][2] + phs0[1][1] * phs0[1][2] + phs0[2][1] * phs0[2][2] + phs0[3][2]
        t_rel_start = phs0[0][1] * phs0[0][2] + phs0[1][1] * phs0[1][2] + phs0[2][2]
        for mut in (
            # Same phase HOLD_FREE, but exit_time belongs to start of HOLD_FREE while exit_step is near end!
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_time", t_hf_start),
            # Same phase RELEASE, but separation_time belongs to start of RELEASE while separation_step is near end!
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_time", t_rel_start),
            # Null elements & boolean com_v components
            lambda d: d[aid0]["exited_disks"].__setitem__("5", None),
            lambda d: d[aid0]["per_disk_separation"].__setitem__(0, None),
            lambda d: d[aid0]["exited_disks"]["5"].__setitem__("com_v", [True, 0.0]),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_com_v", [0.0, False]),
        ):
            rm = copy.deepcopy(r0)
            mut(rm)
            ev = s3b.evaluate_stage3b0_suite(rm)
            self.assertEqual(ev["verdict"], "3B0_HOLD")
            json.dumps(ev, allow_nan=False)

        # IM-02 positive control: ALL 7 disks exited (COMPLETE_ALL_EXITED) -> 3B0_PASS
        r_all_ex = copy.deepcopy(r0)
        rec = r_all_ex[aid0]
        s_ex = rec["exited_disks"]["6"]["exit_step"]
        t_ex = rec["exited_disks"]["6"]["exit_time"]
        rec["status"] = "COMPLETE_ALL_EXITED"
        rec["n_attached"] = 0
        rec["n_separated"] = 0
        rec["n_domain_exit"] = 7
        rec["per_disk_categories"] = ["DOMAIN_EXIT"] * 7
        rec["exited_disks"] = {
            str(d): {
                "disk_id": d, "exit_step": s_ex, "exit_phase": "HOLD_FREE", "exit_time": t_ex,
                "com_v": [0.01, 0.02], "ke_trans_d": 3.0e-7, "ke_affine_d": 1.0e-7,
                "ke_apic_d": 4.0e-7, "u_el_d": 1.0e-7, "e_coh_d": 0.0, "delta_e_exit_d": 5.0e-7,
            }
            for d in range(7)
        }
        rec["per_disk_separation"] = [
            {
                "disk_id": d, "outcome_category": "DOMAIN_EXIT",
                "separation_step": None, "separation_phase": None, "separation_time": None,
                "separation_com_v": None, "separation_ke": None,
                "exit_step": s_ex, "exit_phase": "HOLD_FREE",
            }
            for d in range(7)
        ]
        rec["ledger_summary"]["cum_E_exit"] = 7 * 5.0e-7
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_all_ex)["verdict"], "3B0_PASS")

        # IM-03: exact Codex algebraic step_counterexample
        e0 = 0.0
        wb = 1e-4
        e_before = wb
        e_after = e_before + 6e-17
        step_work = 0.0
        e_scale = max(e0, 7.0 * cm.U_REF)
        err = abs(e_after - e_before - step_work)
        old_step = err / (abs(e_after) + abs(e_before) + abs(step_work))
        reg_cum = abs(e_after - e0 - wb) / max(e_scale, abs(wb))
        reg_step = err / max(e_scale, abs(step_work))
        self.assertAlmostEqual(old_step, 2.99985e-13, delta=2e-16)
        self.assertAlmostEqual(reg_cum, 5.99970e-13, delta=2e-16)
        self.assertAlmostEqual(reg_step, 1.89461e-12, delta=2e-15)
        ls_ce = copy.deepcopy(r0[aid0]["ledger_summary"])
        ls_ce.update(
            max_w_b=wb, max_Pi=err, max_identity_rel_residual=old_step,
            max_step_identity_rel_residual=old_step, max_cum_identity_rel_residual=old_step,
            max_registered_cum_identity_rel_residual=reg_cum,
            max_registered_step_identity_rel_residual=reg_step,
            max_registered_identity_rel_residual=max(reg_cum, reg_step),
            cum_D_xfer=0.0, cum_D_pl=0.0, cum_D_coh=0.0,
        )
        self.assertFalse(s3b._verify_finite_gl(ls_ce)["pass"])

        # IM-03: stale PASS overwritten on corrupt JSON, partial missing arms, AND --run-3b1 prereq failure
        with tempfile.TemporaryDirectory(prefix="im03_allpaths_") as td:
            out0 = Path(td) / "out0"
            out1 = Path(td) / "out1"
            for k, v in r0.items():
                p = out0 / k / "arm_receipt.json"
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(json.dumps(v, allow_nan=False) + "\n", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(s3b.main(["--evaluate-only", "--run-3b0", "--out", str(out0), "--allow-no-git"]), 0)
            self.assertEqual(json.loads((out0 / "stage3b0_summary.json").read_text("utf-8"))["verdict"], "3B0_PASS")
            # Corrupt JSON syntax overwrites PASS -> HOLD
            (out0 / aid0 / "arm_receipt.json").write_text("{corrupt_json", encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                s3b.main(["--evaluate-only", "--run-3b0", "--out", str(out0), "--allow-no-git"])
            self.assertEqual(json.loads((out0 / "stage3b0_summary.json").read_text("utf-8"))["verdict"], "3B0_HOLD")
            # Stale 3B1_PASS overwritten when --run-3b1 fails 3B-0 prereq (with 0 worker calls)
            out1.mkdir(parents=True, exist_ok=True)
            (out1 / "stage3b1_summary.json").write_text(json.dumps({"verdict": "3B1_PASS"}) + "\n", encoding="utf-8")
            with mock.patch.object(s3b, "_run_one_3b_worker") as mw, contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                rc1 = s3b.main(["--run-3b1", "--workers", "1", "--out", str(out1), "--base-3b0-dir", str(out0), "--allow-no-git"])
            self.assertEqual(rc1, 2)
            self.assertEqual(mw.call_count, 0)
            self.assertEqual(json.loads((out1 / "stage3b1_summary.json").read_text("utf-8"))["verdict"], "3B1_HOLD")

        # IM-05: full malformed CPU token suite + empty queue valid + bundle rejects truncated/mismatched + bundle-partial
        if os.name == "posix":
            sh_path = REPO / "docs/reviews/coating_stage3b0_run_20261210/s3b0_run.sh"
            with tempfile.TemporaryDirectory(prefix="im05_strict_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                sh_c = run_d / "s3b0_run.sh"
                sh_c.write_bytes(sh_path.read_bytes())
                sh_c.chmod(sh_c.stat().st_mode | stat.S_IXUSR)
                code_tgz = td_p / "code.tgz"
                self.assertEqual(mk.make_code_tgz(code_tgz), 0)
                (run_d / "code").mkdir()
                with tarfile.open(code_tgz, "r:gz") as tf:
                    tf.extractall(run_d / "code", filter="data")
                fbin = td_p / "fakebin"
                fbin.mkdir()
                disp = td_p / "sbatch_calls.log"
                for nm, body in (
                    ("sinfo", "#!/bin/bash\necho 'cpu*|up|14-00:00:00|4|mix|0/608/0/608'\n"),
                    ("squeue", "#!/bin/bash\nif [[ \"$*\" == *\"%q %C\"* ]]; then\n  if [ -n \"${Q_LINE:-}\" ]; then printf '%s\\n' \"$Q_LINE\"; fi\nfi\nexit 0\n"),
                    ("sbatch", f"#!/bin/bash\necho sub >> '{disp}'\necho 12345\n"),
                ):
                    p = fbin / nm
                    p.write_text(body, encoding="utf-8", newline="\n")
                    p.chmod(p.stat().st_mode | stat.S_IXUSR)
                env_s = os.environ.copy()
                env_s.update(
                    PATH=f"{fbin}:{env_s.get('PATH', '')}", RUN_DIR=str(run_d),
                    CODE_ROOT=str(run_d / "code"), OUT_DIR=str(out_d),
                    PY_VENV=sys.executable, RUN_MODE="slurm", HOST_ROLE="cpu_cluster",
                )
                # Empty queue (0 jobs) and 53+7 MUST pass check; 54+7 MUST fail
                self.assertEqual(subprocess.run(["bash", str(sh_c), "check"], env=dict(env_s, Q_LINE=""), capture_output=True, text=True).returncode, 0)
                self.assertEqual(subprocess.run(["bash", str(sh_c), "check"], env=dict(env_s, Q_LINE="cpu-60 53"), capture_output=True, text=True).returncode, 0)
                self.assertEqual(subprocess.run(["bash", str(sh_c), "check"], env=dict(env_s, Q_LINE="cpu-60 54"), capture_output=True, text=True).returncode, 2)
                # All malformed CPU lines MUST fail check AND start with 0 sbatch dispatches
                for bad_line in ("cpu-60 missing", "cpu-60 NaN", "cpu-60 -1", "cpu-60 3.5", "cpu-60", "cpu-60 5 extra"):
                    rc_c = subprocess.run(["bash", str(sh_c), "check"], env=dict(env_s, Q_LINE=bad_line), capture_output=True, text=True).returncode
                    rc_s = subprocess.run(["bash", str(sh_c), "start", "--confirm-first-author-go", "--confirm-dft-notified"], env=dict(env_s, Q_LINE=bad_line), capture_output=True, text=True).returncode
                    self.assertEqual(rc_c, 2, f"check should fail on {bad_line!r}")
                    self.assertEqual(rc_s, 2, f"start should fail on {bad_line!r}")
                self.assertFalse(disp.exists(), "sbatch must NOT be called on malformed CPU lines")

                # Bundle content verification: truncated receipt & false PASS summary MUST fail bundle (rc=2)
                s0_pass = s3b.evaluate_stage3b0_suite(r0)
                for k, v in r0.items():
                    (out_d / k).mkdir(exist_ok=True)
                    (out_d / k / "arm_receipt.json").write_text(json.dumps(v, allow_nan=False) + "\n", encoding="utf-8")
                (out_d / "stage3b0_summary.json").write_text(json.dumps(s0_pass, allow_nan=False) + "\n", encoding="utf-8")
                # Truncate arm 0 while summary still claims 3B0_PASS
                (out_d / aid0 / "arm_receipt.json").write_text(json.dumps({"arm_id": aid0, "status": "COMPLETE", "steps_done": 1}) + "\n", encoding="utf-8")
                r_trunc = subprocess.run(["bash", str(sh_c), "bundle"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_trunc.returncode, 2, f"truncated arm MUST fail bundle: {r_trunc.stdout}")
                self.assertFalse((run_d / "stage3b0_receipt.tgz").exists())

                # bundle-partial separates partial/damaged handoff cleanly into stage3b0_partial_receipt.tgz
                r_part = subprocess.run(["bash", str(sh_c), "bundle-partial"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_part.returncode, 0, f"bundle-partial failed: {r_part.stdout}\n{r_part.stderr}")
                self.assertTrue((run_d / "stage3b0_partial_receipt.tgz").is_file())
                self.assertFalse((run_d / "stage3b0_receipt.tgz").exists())
                with tarfile.open(run_d / "stage3b0_partial_receipt.tgz", "r:gz") as tf:
                    em = next(m for m in tf.getmembers() if m.name.endswith("env_host.json"))
                    eh = json.loads(tf.extractfile(em).read().decode("utf-8"))
                    self.assertEqual(eh["bundle_class"], "partial_or_unverified")

                # Restore valid arm 0 -> bundle passes with bundle_class=verified_complete
                (out_d / aid0 / "arm_receipt.json").write_text(json.dumps(r0[aid0], allow_nan=False) + "\n", encoding="utf-8")
                r_ok2 = subprocess.run(["bash", str(sh_c), "bundle"], env=env_s, capture_output=True, text=True)
                self.assertEqual(r_ok2.returncode, 0, f"valid bundle failed: {r_ok2.stdout}\n{r_ok2.stderr}")
                with tarfile.open(run_d / "stage3b0_receipt.tgz", "r:gz") as tf:
                    em = next(m for m in tf.getmembers() if m.name.endswith("env_host.json"))
                    eh = json.loads(tf.extractfile(em).read().decode("utf-8"))
                    self.assertEqual(eh["bundle_class"], "verified_complete")
                    self.assertEqual(eh["recomputed_verdict"], "3B0_PASS")

        # IM-10: explicit raw vs cleaned_diag separation & n_unobserved == 7 on early PINCH abort
        dt12 = cm.dt_cfl(12)
        eng = cm.load_engine()
        geom12 = s3b.build_stage3b_cluster_geometry(seed=202, cells=12)
        exit_disk = int(np.argmax(geom12["se_centers"][:, 0]))
        sp_p = dict(
            arm_id="IM10_UNOBS_CHECK", registration=s3b.STAGE3B0_REGISTRATION, study_scope="IM10_TEST",
            cells=12, seed=202, mu=0.5, w_star=0.0, w_ad=0.0, sigma_c=0.5 * cm.SIGMA_Y,
            contact_mode="legacy_node", dt_nominal=dt12, dt_eff=dt12, n_sub=1, limit_s=120.0,
        )
        r_ab = s3b.run_stage3b_cluster_arm(
            eng, sp_p, custom_phases=[("PINCH", 45, dt12, 0.0, -cm.V_B)],
            init_disk_vel_override={exit_disk: (+15.0, 0.0)},
        )
        self.assertEqual(r_ab["n_unobserved"], 7)
        self.assertIn("min_am_jn_node_raw", r_ab)
        self.assertIn("min_am_jn_node_cleaned_diag", r_ab)
        self.assertGreaterEqual(r_ab["min_am_jn_node_cleaned_diag"], 0.0)

    def test_COAT3B_IMPL3_1211_final_closure_counterexamples(self) -> None:
        """Codex COAT3B-IMPL3-1211 final counterexamples: IM-02 sub-step time & numeric-string rejection,
        IM-03 3B-1 prereq OverflowError/ValueError & bad-lock stale-PASS overwrite, IM-05 contradictory
        summary flags/gates refused at bundle, plus adjacent I3-N01 & I3-N02 consistency checks."""
        import contextlib
        import io
        import unittest.mock as mock
        import coating_mpm_stage3b as s3b
        import make_coating_stage3b0_block as mk

        r0 = _make_synthetic_3b0_results()
        r1, b0 = _make_synthetic_3b1_results()
        aid0 = "S3B0_C36_MU50_DT36_S202"
        sp0_map = {sp["arm_id"]: sp for sp in s3b.build_stage3b0_specs()}
        last_dt = s3b.build_stage3b_phases(sp0_map[aid0]["dt_eff"])[-1][2]

        # IM-02: sub-step shifts (-0.20*dt, -0.249*dt) & numeric strings MUST all fail (3B0_HOLD)
        for mut in (
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_time", d[aid0]["exited_disks"]["6"]["exit_time"] - 0.20 * last_dt),
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_time", d[aid0]["exited_disks"]["6"]["exit_time"] - 0.249 * last_dt),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_time", d[aid0]["per_disk_separation"][0]["separation_time"] - 0.20 * last_dt),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_time", d[aid0]["per_disk_separation"][0]["separation_time"] - 0.249 * last_dt),
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("com_v", ["0.01", 0.02]),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_com_v", ["0.0", 0.01]),
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_time", str(d[aid0]["exited_disks"]["6"]["exit_time"])),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_time", str(d[aid0]["per_disk_separation"][0]["separation_time"])),
            lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_step", str(d[aid0]["exited_disks"]["6"]["exit_step"])),
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_step", str(d[aid0]["per_disk_separation"][0]["separation_step"])),
            # Overflowing int (10**310) must cleanly fail validation without raising OverflowError
            lambda d: d[aid0]["per_disk_separation"][0].__setitem__("separation_com_v", [10**310, 0.0]),
        ):
            rm = copy.deepcopy(r0)
            mut(rm)
            ev = s3b.evaluate_stage3b0_suite(rm)
            self.assertEqual(ev["verdict"], "3B0_HOLD")
            json.dumps(ev, allow_nan=False)

        # IM-02 positive control: genuine sequential FP accumulation drift (~1.17e-11 <= 1e-9) MUST still pass
        r_fp = copy.deepcopy(r0)
        r_fp[aid0]["exited_disks"]["6"]["exit_time"] += 2.0e-11
        r_fp[aid0]["per_disk_separation"][0]["separation_time"] -= 2.0e-11
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_fp)["verdict"], "3B0_PASS")

        # I3-N01: aggregate registered residual differing from max(step, cum) in EITHER direction MUST fail (3B0_HOLD)
        r_n01 = copy.deepcopy(r0)
        r_n01[aid0]["ledger_summary"]["max_registered_identity_rel_residual"] = 9.0e-13
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_n01)["verdict"], "3B0_HOLD")
        r_n01_lo = copy.deepcopy(r0)
        r_n01_lo[aid0]["ledger_summary"]["max_registered_step_identity_rel_residual"] = 8.0e-16
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_n01_lo)["verdict"], "3B0_HOLD")

        # I3-N02: min_am_jn_node_raw contradicting min_am_jn_node MUST fail (3B0_HOLD)
        r_n02 = copy.deepcopy(r0)
        r_n02[aid0]["min_am_jn_node"] = 0.0
        r_n02[aid0]["min_am_jn_node_raw"] = -0.0125
        self.assertEqual(s3b.evaluate_stage3b0_suite(r_n02)["verdict"], "3B0_HOLD")

        # IM-03: --run-3b1 prereq OverflowError/ValueError & bad-lock MUST overwrite stale PASS with HOLD (0 worker calls)
        with tempfile.TemporaryDirectory(prefix="im03_impl3_") as td:
            out0 = Path(td) / "out0"
            out1 = Path(td) / "out1"
            def _save(rows: dict, folder: Path) -> None:
                for k, v in rows.items():
                    p = folder / k / "arm_receipt.json"
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_text(json.dumps(v, allow_nan=False) + "\n", encoding="utf-8")

            for case in ("sweep_prereq_overflow", "sweep_prereq_exception", "base_bad_lock", "sweep_bad_lock"):
                _save(b0, out0)
                _save(r1, out1)
                with contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(s3b.main(["--evaluate-only", "--run-3b0", "--out", str(out0), "--allow-no-git"]), 0)
                    self.assertEqual(s3b.main(["--evaluate-only", "--run-3b1", "--out", str(out1), "--base-3b0-dir", str(out0), "--allow-no-git"]), 0)
                if case == "sweep_prereq_overflow":
                    d_ov = copy.deepcopy(b0)
                    d_ov[aid0]["per_disk_separation"][0]["separation_com_v"][0] = 10**310
                    _save(d_ov, out0)
                is1 = case.startswith("sweep")
                tgt = out1 if is1 else out0
                pub = tgt / ("stage3b1_summary.json" if is1 else "stage3b0_summary.json")
                want_v = "3B1_HOLD" if is1 else "3B0_HOLD"
                with contextlib.ExitStack() as stk:
                    mw = stk.enter_context(mock.patch.object(s3b, "_run_one_3b_worker"))
                    if case == "sweep_prereq_exception":
                        stk.enter_context(mock.patch.object(s3b, "evaluate_stage3b0_suite", side_effect=ValueError("synthetic")))
                    if case.endswith("bad_lock"):
                        stk.enter_context(mock.patch.object(s3b, "LOCKED_STAGE3A_SHA256", "0" * 64))
                    args_c = ["--run-" + ("3b1" if is1 else "3b0"), "--workers", "1", "--out", str(tgt), "--base-3b0-dir", str(out0), "--allow-no-git"]
                    if case.endswith("bad_lock"):
                        args_c.append("--evaluate-only")
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        rc_c = s3b.main(args_c)
                self.assertEqual(rc_c, 2, f"{case} should exit rc=2")
                self.assertEqual(mw.call_count, 0, f"{case} must call 0 workers")
                after_j = json.loads(pub.read_text(encoding="utf-8"))
                self.assertEqual(after_j["verdict"], want_v, f"{case} left stale PASS: {after_j}")

        # IM-05: summary consistency helper & POSIX bundle MUST reject physics_result=True and gates.G3B0-L=False
        ev_pass = s3b.evaluate_stage3b0_suite(r0)
        self.assertTrue(s3b.verify_stage3b0_summary_consistency(ev_pass, ev_pass)["pass"])
        s_bad_flag = copy.deepcopy(ev_pass)
        s_bad_flag["physics_result"] = True
        self.assertFalse(s3b.verify_stage3b0_summary_consistency(s_bad_flag, ev_pass)["pass"])
        s_bad_gate = copy.deepcopy(ev_pass)
        s_bad_gate["gates"]["G3B0-L"] = False
        self.assertFalse(s3b.verify_stage3b0_summary_consistency(s_bad_gate, ev_pass)["pass"])

        if os.name == "posix":
            sh_path = REPO / "docs/reviews/coating_stage3b0_run_20261210/s3b0_run.sh"
            with tempfile.TemporaryDirectory(prefix="im05_impl3_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                sh_c = run_d / "s3b0_run.sh"
                sh_c.write_bytes(sh_path.read_bytes())
                sh_c.chmod(sh_c.stat().st_mode | stat.S_IXUSR)
                code_tgz = td_p / "code.tgz"
                self.assertEqual(mk.make_code_tgz(code_tgz), 0)
                (run_d / "code").mkdir()
                with tarfile.open(code_tgz, "r:gz") as tf:
                    tf.extractall(run_d / "code", filter="data")
                env_s = os.environ.copy()
                env_s.update(
                    RUN_DIR=str(run_d), CODE_ROOT=str(run_d / "code"), OUT_DIR=str(out_d),
                    PY_VENV=sys.executable, RUN_MODE="local", HOST_ROLE="cpu_workstation",
                )
                for tag, mod_rec, mod_sum in (
                    ("contradictory_flag", None, s_bad_flag),
                    ("contradictory_gates", None, s_bad_gate),
                    ("exit_minus_0.2dt", lambda d: d[aid0]["exited_disks"]["6"].__setitem__("exit_time", d[aid0]["exited_disks"]["6"]["exit_time"] - 0.20 * last_dt), ev_pass),
                    ("numeric_text_v", lambda d: d[aid0]["exited_disks"]["6"].__setitem__("com_v", [str(d[aid0]["exited_disks"]["6"]["com_v"][0]), d[aid0]["exited_disks"]["6"]["com_v"][1]]), ev_pass),
                ):
                    dm = copy.deepcopy(r0)
                    if mod_rec is not None:
                        mod_rec(dm)
                    for k, v in dm.items():
                        (out_d / k).mkdir(exist_ok=True)
                        (out_d / k / "arm_receipt.json").write_text(json.dumps(v, allow_nan=False) + "\n", encoding="utf-8")
                    (out_d / "stage3b0_summary.json").write_text(json.dumps(mod_sum, allow_nan=False) + "\n", encoding="utf-8")
                    tgz = run_d / "stage3b0_receipt.tgz"
                    if tgz.exists():
                        tgz.unlink()
                    rb = subprocess.run(["bash", str(sh_c), "bundle"], env=env_s, capture_output=True, text=True)
                    self.assertEqual(rb.returncode, 2, f"bundle MUST refuse {tag}: {rb.stdout}")
                    self.assertFalse(tgz.exists(), f"bundle must not leave tgz on {tag}")


if __name__ == "__main__":
    unittest.main()
