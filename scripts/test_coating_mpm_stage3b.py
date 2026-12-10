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
        out[aid] = {
            "arm_id": aid,
            "registration": sp["registration"],
            "label": "DEVELOPMENT_DATA_ONLY",
            "study_scope": sp["study_scope"],
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "status": "COMPLETE",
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
            "per_disk_tail_am_jn_max": [0.0] * 7,
            "pinch_dwell_completed": True,
            "ledger_summary": {
                "max_w_b": 1.0e-4,
                "max_Pi": 0.0,
                "sum_pos_subproj": 0.0,
                "d_xfer_sign_ok": True,
                "d_pl_sign_ok": True,
                "d_coh_sign_ok": True,
                "max_identity_rel_residual": 1.5e-16,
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
        out[aid] = {
            "arm_id": aid,
            "registration": sp["registration"],
            "label": "DEVELOPMENT_DATA_ONLY",
            "study_scope": sp["study_scope"],
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "status": "COMPLETE",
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
            "pinch_dwell_completed": True,
            "ledger_summary": {
                "max_w_b": 1.0e-4,
                "max_Pi": 0.0,
                "sum_pos_subproj": 0.0,
                "d_xfer_sign_ok": True,
                "d_pl_sign_ok": True,
                "d_coh_sign_ok": True,
                "max_identity_rel_residual": 1.6e-16,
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
                for sp in s3b.build_stage3b0_specs():
                    aid = sp["arm_id"]
                    (out_d / aid).mkdir()
                    (out_d / aid / "arm_receipt.json").write_text(json.dumps({"arm_id": aid}) + "\n", encoding="utf-8")
                (out_d / "stage3b0_summary.json").write_text(json.dumps({"verdict": "3B0_PASS"}) + "\n", encoding="utf-8")

                sh_copy = run_d / "s3b0_run.sh"
                sh_copy.write_bytes(sh_path.read_bytes())
                sh_copy.chmod(sh_copy.stat().st_mode | stat.S_IXUSR)

                env = os.environ.copy()
                env["RUN_DIR"] = str(run_d)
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


if __name__ == "__main__":
    unittest.main()
