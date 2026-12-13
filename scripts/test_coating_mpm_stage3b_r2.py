#!/usr/bin/env python3
"""Tests-first verification suite for Coating 2D MPM Stage 3B-0 r2 (v3.2 ratified).

Covers preregistration docs/reviews/coating_stage3b0_r2_prereg_draft_20261213.md (v3.2)
tests T_3B0R2_1 through T_3B0R2_5 (with T_3B0R2_6 run via existing 94 coating tests).
"""
from __future__ import annotations

import copy
import hashlib
import itertools
import json
import math
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402


LOCKED_HASHES = {
    "scripts/coating_mpm_stage3a.py": "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2",
    "scripts/coating_mpm_stage3b.py": "b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31",
    "scripts/test_coating_mpm_stage3b.py": "d5420c356c7d8ba2b2ca12486859e7069b6ae4c6d32b31ca3b889e89c8b896e6",
    "docs/reviews/coating_stage3b_and_3a2_prereg_draft_20261210.md": "43fbf80ab94186aa9c76ae979e6153e4156df042d5776785837d897fd39b450c",
}


def _make_valid_r2_receipt(
    spec: dict,
    *,
    p_bar_w: float = 0.52,
    p_dwell: float = 0.49,
    i_pinch: float = 0.90,
    n_pos_per_disk: list[int] | None = None,
    n_dir_per_disk: list[int] | None = None,
    lc_raw_per_disk: list[float] | None = None,
    lc_corr_per_disk: list[float] | None = None,
    u_el_per_disk: list[float] | None = None,
    ke_per_disk: list[float] | None = None,
    reg_step: float = 1e-14,
    reg_cum: float = 2e-14,
    reg_agg: float | None = None,
    n_attached: int = 0,
    bar_theta_eps: float = 0.0,
) -> dict:
    phases = r2.build_stage3b_r2_phases(float(spec["dt_eff"]))
    s_acc = 0
    t_acc = 0.0
    rel_step = 0
    rel_time = 0.0
    for pname, n_ph, dt_ph, _, _ in phases:
        if pname == "RELEASE":
            rel_step = s_acc + 1
            rel_time = t_acc + dt_ph
        s_acc += n_ph
        t_acc += n_ph * dt_ph

    n_hf = phases[-1][1]
    dt_hf = phases[-1][2]
    exp_tail_steps = min(n_hf, int(math.ceil(s3b.TAIL_WINDOW_TIME / float(dt_hf))))

    n_pos = list(n_pos_per_disk) if n_pos_per_disk is not None else [0, 0, 0, 11, 0, 0, 14]
    n_dir = list(n_dir_per_disk) if n_dir_per_disk is not None else [0, 0, 0, 5, 0, 0, 6]
    lc_corr = list(lc_corr_per_disk) if lc_corr_per_disk is not None else [0.0, 0.0, 0.0, 0.042, 0.0, 0.0, 0.046]
    lc_raw = list(lc_raw_per_disk) if lc_raw_per_disk is not None else list(lc_corr)
    u_el = list(u_el_per_disk) if u_el_per_disk is not None else [0.0, 0.0, 0.0, 1.2e-6, 0.0, 0.0, 1.5e-6]
    ke_d = list(ke_per_disk) if ke_per_disk is not None else [1e-9, 1e-9, 1e-9, 2e-10, 1e-9, 1e-9, 3e-10]

    lc_corr_tot = float(math.fsum(lc_corr))
    lc_raw_tot = float(math.fsum(lc_raw))
    s_pinched = [d for d in range(7) if n_dir[d] >= 2 and lc_corr[d] > 0.0]
    u_el_tot = float(math.fsum(u_el))
    u_el_pin = float(math.fsum(u_el[d] for d in s_pinched))
    ke_pin = float(math.fsum(ke_d[d] for d in s_pinched))
    ke_tot = float(math.fsum(ke_d))
    e_tot = ke_tot + u_el_tot
    w_ad = float(spec["w_ad"])
    theta_dw_eps = 35.0 if lc_corr_tot > 0.0 else 0.0
    lc_th = float(cm.R_AM * math.radians(theta_dw_eps))
    lam_jn_pin = (0.0 if w_ad == 0.0 else w_ad * lc_corr_tot / u_el_pin) if (s_pinched and u_el_pin > 0.0) else None
    lam_th_pin = (0.0 if w_ad == 0.0 else w_ad * lc_th / u_el_pin) if (s_pinched and u_el_pin > 0.0) else None

    cats = ["ATTACHED"] * n_attached + ["SEPARATED"] * (7 - n_attached)
    per_disk_sep = []
    for d in range(7):
        if cats[d] == "SEPARATED":
            per_disk_sep.append({
                "disk_id": d,
                "outcome_category": "SEPARATED",
                "separation_step": rel_step,
                "separation_phase": "RELEASE",
                "separation_time": rel_time,
                "separation_com_v": [0.0, 0.001],
                "separation_ke": 1e-8,
                "exit_step": None,
                "exit_phase": None,
            })
        else:
            per_disk_sep.append({
                "disk_id": d,
                "outcome_category": "ATTACHED",
                "separation_step": None,
                "separation_phase": None,
                "separation_time": None,
                "separation_com_v": None,
                "separation_ke": None,
                "exit_step": None,
                "exit_phase": None,
            })

    agg_v = max(reg_step, reg_cum) if reg_agg is None else reg_agg
    return {
        "arm_id": spec["arm_id"],
        "registration": spec["registration"],
        "label": r2.LABEL,
        "study_scope": spec["study_scope"],
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "design_decision_note": r2.DESIGN_DECISION_NOTE,
        "posthoc_amendment": True,
        "amendment_id": r2.AMENDMENT_ID,
        "status": "COMPLETE",
        "pinch_dwell_completed": True,
        "se_se_normal_mode": s3b.SE_SE_NORMAL_MODE_STAGE3B,
        "cells": int(spec["cells"]),
        "grid": cm.validate_lattice_cells(int(spec["cells"]), require_common_100=True),
        "h": 1.0 / float(cm.validate_lattice_cells(int(spec["cells"]), require_common_100=True)),
        "seed": int(spec["seed"]),
        "mu": float(spec["mu"]),
        "w_star": float(spec["w_star"]),
        "w_ad": w_ad,
        "sigma_c": float(spec["sigma_c"]),
        "contact_mode": "legacy_node",
        "dt_nominal": float(spec["dt_nominal"]),
        "dt_eff": float(spec["dt_eff"]),
        "steps_done": int(spec["planned_steps"]),
        "sim_time": float(t_acc),
        "tail_window_steps": int(exp_tail_steps),
        "elapsed_s": 1.0,
        "ms_per_step": 0.01,
        "y_blade0": r2.Y_BLADE0_R2,
        "y_b_end_r2": r2.Y_B_END_R2,
        "y_rel_end_r2": r2.Y_REL_END_R2,
        "max_abs_y_blade_err_dwell": 0.0,
        "min_j_bn": 0.0,
        "min_am_jn_node": 0.0,
        "min_am_jn_node_raw": 0.0,
        "min_am_jn_node_cleaned_diag": 0.0,
        "I_pinch": float(i_pinch),
        "P_bar_W": float(p_bar_w),
        "P_bar_W_half": float(p_bar_w) * 1.02,
        "P_bar_W_double": float(p_bar_w) * 0.96,
        "P_dwell": float(p_dwell),
        "L_c_jn_total": lc_raw_tot,
        "L_c_jn_per_disk": lc_raw,
        "L_c_jn_per_disk_raw": lc_raw,
        "L_c_jn_total_raw": lc_raw_tot,
        "n_pos_am_nodes_dwell_end_per_disk": n_pos,
        "n_distinct_am_dir_dwell_end_per_disk": n_dir,
        "L_c_jn_corrected_per_disk": lc_corr,
        "L_c_jn_corrected_total": lc_corr_tot,
        "pinched_disk_ids_dwell_end": s_pinched,
        "n_pinched_dwell_end": len(s_pinched),
        "L_c_theta_total": lc_th,
        "theta_react_dwell_end_deg": {
            "eps_half": theta_dw_eps,
            "eps": theta_dw_eps,
            "eps_double": theta_dw_eps,
        },
        "e_tot_release_start_cluster": e_tot,
        "ke_release_start_cluster": ke_tot,
        "ke_over_e_tot_release_start": (ke_tot / e_tot) if e_tot > 0.0 else None,
        "u_el_release_start_per_disk": u_el,
        "u_el_total_release_start_cluster": u_el_tot,
        "u_el_pinched_release_start": u_el_pin,
        "ke_apic_release_start_per_disk": ke_d,
        "ke_release_start_sum_consistent": True,
        "ke_pinched_release_start": ke_pin,
        "ke_over_e_tot_pinched_release_start": (ke_pin / (ke_pin + u_el_pin)) if (ke_pin + u_el_pin) > 0.0 else None,
        "Lambda_jn": (w_ad * lc_raw_tot / e_tot) if e_tot > 0.0 else None,
        "Lambda_theta": (w_ad * lc_th / e_tot) if e_tot > 0.0 else None,
        "Lambda_jn_pinched_el": lam_jn_pin,
        "Lambda_theta_pinched_el": lam_th_pin,
        "blade_projection_diag": {
            "PINCH": {"steps": phases[0][1], "n_jbn_positive": 100, "max_jbn": 1e-4},
            "DWELL": {"steps": phases[1][1], "n_jbn_positive": phases[1][1], "max_jbn": 1e-4},
            "RELEASE": {"steps": phases[2][1], "n_jbn_positive": 10, "max_jbn": 1e-5},
            "HOLD_FREE": {"steps": phases[3][1], "n_jbn_positive": 0, "max_jbn": 0.0},
            "n_hold_free_jbn_pos": 0,
            "max_hold_free_jbn": 0.0,
        },
        "bar_theta_react_total_deg": {
            "eps_half": float(bar_theta_eps),
            "eps": float(bar_theta_eps),
            "eps_double": float(bar_theta_eps),
        },
        "theta_gap_total_deg": {
            "eps_half": float(bar_theta_eps),
            "eps": float(bar_theta_eps),
            "eps_double": float(bar_theta_eps),
        },
        "n_attached": n_attached,
        "n_separated": 7 - n_attached,
        "n_domain_exit": 0,
        "n_unobserved": 0,
        "per_disk_categories": cats,
        "per_disk_separation": per_disk_sep,
        "per_disk_tail_am_jn_max": [0.0] * 7 if n_attached == 0 else [1e-6] * n_attached + [0.0] * (7 - n_attached),
        "per_disk_tail_active_coh_max": [0] * 7,
        "exited_disks": {},
        "adhesion": {
            "enabled": w_ad > 0.0,
            "n_sub": int(spec["n_sub"]),
            "T_coh_over_dt_eff": spec["T_coh_over_dt_eff"],
            "cum_D_coh": 0.0,
        },
        "ledger_summary": {
            "max_w_b": 1e-4,
            "max_Pi": 1e-8,
            "sum_pos_subproj": 0.0,
            "cum_D_xfer": 1e-6,
            "cum_D_pl": 1e-6,
            "cum_D_coh": 0.0,
            "cum_E_exit": 0.0,
            "max_identity_rel_residual": max(reg_step, reg_cum),
            "max_registered_identity_rel_residual": agg_v,
            "max_registered_step_identity_rel_residual": reg_step,
            "max_registered_cum_identity_rel_residual": reg_cum,
            "d_xfer_sign_ok": True,
            "d_pl_sign_ok": True,
            "d_coh_sign_ok": True,
        },
    }


def _make_valid_3b0_r2_suite(**overrides) -> dict[str, dict]:
    specs = r2.build_stage3b0_r2_specs()
    out = {}
    for sp in specs:
        kw = dict(overrides.get(sp["arm_id"], {}))
        out[sp["arm_id"]] = _make_valid_r2_receipt(sp, **kw)
    return out


class TestStage3B0R2(unittest.TestCase):
    def test_01_T3B0R2_1_locked_hashes_geometry_nodes_and_5_schedules(self) -> None:
        for rel, want in LOCKED_HASHES.items():
            got = hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
            self.assertEqual(got, want, f"locked file changed: {rel}")

        self.assertEqual(r2.Y_BLADE0_R2, 0.5850)
        self.assertEqual(r2.Y_B_END_R2, 0.4400)
        self.assertEqual(r2.Y_REL_END_R2, 0.5200)

        for sd in (202, 101):
            for c in (18, 24, 36):
                gm = r2.build_stage3b_r2_cluster_geometry(seed=sd, cells=c)
                self.assertEqual(gm["phi_b_end_r2"], 0.0)
                self.assertEqual(gm["phi_rel_end_r2"], 0.0)
                self.assertEqual(gm["n_am_halo_t0"], 0)
                self.assertEqual(gm["n_blade_halo_t0"], 0)

        dt36 = cm.dt_cfl(36)
        dt24 = cm.dt_cfl(24)
        expected_steps = [
            (dt36, (27481, 3339, 15162, 6678), 52660),
            (0.5 * dt36, (54962, 6678, 30324, 13355), 105319),
            (dt24, (18321, 2226, 10108, 4452), 35107),
            (0.5 * dt24, (36641, 4452, 20216, 8904), 70213),
            (dt36 / 3.0, (82442, 10017, 45486, 20033), 157978),
        ]
        max_drift = 0.0
        for dt_eff, per_ph, total_n in expected_steps:
            phs = r2.build_stage3b_r2_phases(dt_eff)
            self.assertEqual(tuple(p[1] for p in phs), per_ph)
            self.assertEqual(sum(p[1] for p in phs), total_n)
            t_seq = 0.0
            for _, n_ph, dt_ph, _, _ in phs:
                for _ in range(n_ph):
                    t_seq += dt_ph
            drift = abs(t_seq - r2.T_TOTAL_STAGE3B_R2)
            max_drift = max(max_drift, drift)
            self.assertLessEqual(drift, 1e-10)
        self.assertLess(max_drift, r2.TIME_STEP_FP_TOL)

        specs0 = r2.build_stage3b0_r2_specs()
        self.assertEqual(len(specs0), 7)
        self.assertEqual({sp["planned_steps"] for sp in specs0}, {35107, 52660, 70213, 105319})
        specs1 = r2.build_stage3b1_r2_specs(include_cond_w1e4=True)
        self.assertEqual(len(specs1), 10)
        self.assertGreaterEqual(min(sp["T_coh_over_dt_eff"] for sp in specs1), 24.19)

    def test_02_T3B0R2_2_b01_lattice_ray_key_counterexamples_and_mixed_denominator(self) -> None:
        # Exact roundtrip for all registered grids
        for g in (200, 300, 400, 600):
            xs = np.arange(g + 1, dtype=float) / float(g)
            self.assertTrue(np.array_equal(np.rint(xs * g).astype(int), np.arange(g + 1)))

        # Single node (including 1-ULP raw compute_lc_jn > 0 node)
        xy_single = np.array([[151.0 / 300.0, 119.0 / 300.0]])
        jn_single = np.array([7.07107e-9])
        res_s = r2.compute_lc_jn_corrected_lattice(xy_single, jn_single, 300)
        self.assertEqual(res_s["n_pos"], 1)
        self.assertEqual(res_s["n_dir"], 1)
        self.assertEqual(res_s["L_c_jn_corrected"], 0.0)

        # Axial same-ray pair
        xy_ax = np.array([[150, 119], [150, 120]], dtype=float) / 300.0
        res_ax = r2.compute_lc_jn_corrected_lattice(xy_ax, [1e-8, 1e-8], 300)
        self.assertEqual(res_ax["n_pos"], 2)
        self.assertEqual(res_ax["n_dir"], 1)
        self.assertEqual(res_ax["L_c_jn_corrected"], 0.0)

        # Codex B-01 non-axial diagonal counterexamples across g=300, 400, 600
        for g, ij, want_key in [
            (300, [[187, 103], [188, 104]], (1, 1)),
            (400, [[250, 138], [251, 139]], (1, 1)),
            (600, [[224, 208], [225, 207]], (-1, 1)),
        ]:
            xy_d = np.array(ij, dtype=float) / float(g)
            nids = np.array([a * (g + 1) + b for a, b in ij], dtype=int)
            res_d = r2.compute_lc_jn_corrected_lattice(xy_d, [7.07107e-9, 7.07107e-9], g, node_ids=nids)
            self.assertEqual(res_d["n_pos"], 2)
            self.assertEqual(res_d["n_dir"], 1)
            self.assertEqual(res_d["L_c_jn_corrected"], 0.0)
            self.assertEqual(res_d["keys"], [want_key])

        # Positive controls: real 2-dir and opposite rays
        xy_real = np.array([[151, 119], [152, 119]], dtype=float) / 300.0
        res_real = r2.compute_lc_jn_corrected_lattice(xy_real, [1e-8, 1e-8], 300)
        self.assertEqual(res_real["n_dir"], 2)
        self.assertGreater(res_real["L_c_jn_corrected"], 0.005)

        xy_opp = np.array([[151, 66], [149, 66]], dtype=float) / 300.0
        res_opp = r2.compute_lc_jn_corrected_lattice(xy_opp, [1e-8, 1e-8], 300)
        self.assertEqual(res_opp["n_dir"], 2)
        self.assertGreater(res_opp["L_c_jn_corrected"], 0.9)

        # 720/720 permutation invariance across 6 mixed nodes
        pts6 = [[187, 103], [188, 104], [151, 119], [152, 119], [150, 119], [150, 120]]
        w6 = [1.1e-8, 2.2e-8, 3.3e-8, 4.4e-8, 5.5e-8, 6.6e-8]
        ref_perm = r2.compute_lc_jn_corrected_lattice(np.array(pts6, float) / 300.0, w6, 300)
        self.assertEqual(ref_perm["n_dir"], 4)
        for perm in itertools.permutations(range(6)):
            p_xy = np.array([pts6[i] for i in perm], float) / 300.0
            p_w = [w6[i] for i in perm]
            got_p = r2.compute_lc_jn_corrected_lattice(p_xy, p_w, 300)
            self.assertEqual(got_p["n_dir"], ref_perm["n_dir"])
            self.assertEqual(got_p["keys"], ref_perm["keys"])
            self.assertEqual(got_p["L_c_jn_corrected"], ref_perm["L_c_jn_corrected"])

        # Mixed disk control: diagonal same-ray disk (U_el=3e-6) + real 2-dir disk (U_el=1e-6) -> u_el_pinched=1e-6
        mix_info = r2.compute_pinched_subset_and_lambdas(
            n_dir_per_disk=[1, 2, 0, 0, 0, 0, 0],
            lc_corr_per_disk=[0.0, res_real["L_c_jn_corrected"], 0.0, 0.0, 0.0, 0.0, 0.0],
            u_el_per_disk=[3e-6, 1e-6, 0.0, 0.0, 0.0, 0.0, 0.0],
            ke_per_disk=[1e-9, 1e-9, 0.0, 0.0, 0.0, 0.0, 0.0],
            lc_theta_total=res_real["L_c_jn_corrected"],
            w_ad=7.2e-6,
        )
        self.assertEqual(mix_info["pinched_disk_ids_dwell_end"], [1])
        self.assertEqual(mix_info["n_pinched_dwell_end"], 1)
        self.assertAlmostEqual(mix_info["u_el_pinched_release_start"], 1e-6, places=18)
        self.assertAlmostEqual(mix_info["Lambda_theta_pinched_el"], 7.2e-6 * res_real["L_c_jn_corrected"] / 1e-6, places=12)

        # Lambda boundary limits: empty S_pinched -> None; zero u_el -> None; W_ad=0 with pos denom -> 0.0
        lim_empty = r2.compute_pinched_subset_and_lambdas([1] + [0] * 6, [0.0] * 7, [1e-6] * 7, [0.0] * 7, 0.1, 7.2e-6)
        self.assertIsNone(lim_empty["Lambda_jn_pinched_el"])
        self.assertIsNone(lim_empty["Lambda_theta_pinched_el"])
        lim_zero_u = r2.compute_pinched_subset_and_lambdas([2] + [0] * 6, [0.05] + [0.0] * 6, [0.0] * 7, [0.0] * 7, 0.1, 7.2e-6)
        self.assertIsNone(lim_zero_u["Lambda_jn_pinched_el"])
        self.assertIsNone(lim_zero_u["Lambda_theta_pinched_el"])
        lim_wad0 = r2.compute_pinched_subset_and_lambdas([2] + [0] * 6, [0.05] + [0.0] * 6, [1e-6] + [0.0] * 6, [0.0] * 7, 0.1, 0.0)
        self.assertEqual(lim_wad0["Lambda_jn_pinched_el"], 0.0)
        self.assertEqual(lim_wad0["Lambda_theta_pinched_el"], 0.0)

        # Harmless zero-impulse at AM center vs mandatory rejection for positive impulse & bad inputs
        harmless = r2.compute_lc_jn_corrected_lattice(
            np.array([[150, 66], [187, 103], [188, 104]], float) / 300.0, [0.0, 1e-8, 1e-8], 300
        )
        self.assertEqual(harmless["n_dir"], 1)
        self.assertEqual(harmless["L_c_jn_corrected"], 0.0)

        bad_calls = [
            lambda: r2.compute_lc_jn_corrected_lattice([[0.50, 0.220]], [1e-8], 300),
            lambda: r2.compute_lc_jn_corrected_lattice([[0.501, 0.220]], [1e-8], 300),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [1e-8], 300, node_ids=[999]),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [1e-8], 301),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [1e-8], -300),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [1e-8], True),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [-1e-8], 300),
            lambda: r2.compute_lc_jn_corrected_lattice([[187 / 300.0, 103 / 300.0]], [float("nan")], 300),
            lambda: r2.compute_lc_jn_corrected_lattice([[float("inf"), 103 / 300.0]], [1e-8], 300),
            lambda: r2.compute_lc_jn_corrected_lattice([[1.05, 0.220]], [1e-8], 300),
        ]
        for fn in bad_calls:
            with self.assertRaises(ValueError):
                fn()

    def test_03_T3B0R2_2_gate_G3B0_R2_C_boundaries_zero_load_I_pinch_and_tamper(self) -> None:
        base = _make_valid_3b0_r2_suite()
        ev = r2.evaluate_stage3b0_r2_suite(base)
        self.assertEqual(ev["verdict"], "3B0_R2_PASS")
        self.assertTrue(ev["posthoc_amendment"])
        self.assertEqual(ev["amendment_id"], "G3B0-R2-C1")
        self.assertTrue(all(ev["gates"].values()))

        # Diagonal-only (n_dir=1 -> lc_corr=0, n_pinched=0) on one arm fails G3B0-R2-C
        s_diag = copy.deepcopy(base)
        aid0 = "S3B0R2_C18_MU50_DT36_S202"
        sp0 = [sp for sp in r2.build_stage3b0_r2_specs() if sp["arm_id"] == aid0][0]
        s_diag[aid0] = _make_valid_r2_receipt(
            sp0,
            n_pos_per_disk=[2, 0, 0, 0, 0, 0, 0],
            n_dir_per_disk=[1, 0, 0, 0, 0, 0, 0],
            lc_raw_per_disk=[6.92e-17, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            lc_corr_per_disk=[0.0] * 7,
        )
        ev_diag = r2.evaluate_stage3b0_r2_suite(s_diag)
        self.assertEqual(ev_diag["verdict"], "3B0_R2_HOLD")
        self.assertTrue(ev_diag["gates"]["G3B0-R2-L"])
        self.assertFalse(ev_diag["gates"]["G3B0-R2-C"])

        # Tampered internal consistency (n_dir=1 with lc_corr > 0, wrong pinched_disk_ids, etc.) fails G3B0-R2-L
        for field, bad_val in [
            ("L_c_jn_corrected_total", 99.0),
            ("n_pinched_dwell_end", 5),
            ("pinched_disk_ids_dwell_end", [0]),
            ("u_el_pinched_release_start", 99.0),
            ("Lambda_jn_pinched_el", 1.0),
            ("L_c_jn_corrected_per_disk", [1e-18, 0.0, 0.0, 0.042, 0.0, 0.0, 0.046]),
        ]:
            s_tamp = copy.deepcopy(base)
            s_tamp[aid0][field] = bad_val
            ev_t = r2.evaluate_stage3b0_r2_suite(s_tamp)
            self.assertEqual(ev_t["verdict"], "3B0_R2_HOLD", f"failed to block tamper {field}")
            self.assertFalse(ev_t["gates"]["G3B0-R2-L"], f"expected G3B0-R2-L fail for {field}")

        # Zero / nonfinite P_bar_W, P_dwell, W/2, 2W -> G3B0-R2-C FAIL
        for fld in ("P_bar_W", "P_dwell", "P_bar_W_half", "P_bar_W_double"):
            for bad in (0.0, -0.1, float("nan"), None):
                s_z = copy.deepcopy(base)
                s_z[aid0][fld] = bad
                ev_z = r2.evaluate_stage3b0_r2_suite(s_z)
                self.assertEqual(ev_z["verdict"], "3B0_R2_HOLD", f"{fld}={bad}")
                self.assertFalse(ev_z["gates"]["G3B0-R2-C"], f"{fld}={bad}")

        # Closed 5.0% dt-pair boundary on P_bar_W & P_dwell
        for metric in ("P_bar_W", "P_dwell"):
            s_ok = copy.deepcopy(base)
            s_ok["S3B0R2_C36_MU50_DT36H_S202"][metric] = 1.0
            s_ok["S3B0R2_C36_MU50_DT36_S202"][metric] = 0.95
            s_ok["S3B0R2_C24_MU50_DT36_S202"][metric] = 0.95
            s_ok["S3B0R2_C18_MU50_DT36_S202"][metric] = 0.95
            self.assertTrue(r2.evaluate_stage3b0_r2_suite(s_ok)["gates"]["G3B0-R2-C"])

            s_fail = copy.deepcopy(s_ok)
            s_fail["S3B0R2_C36_MU50_DT36_S202"][metric] = 0.949999
            self.assertFalse(r2.evaluate_stage3b0_r2_suite(s_fail)["gates"]["G3B0-R2-C"])

        # I_pinch varies 30% -> G3B0-R2-C PASS + I_pinch_collapse_diag recorded; I_pinch==0 -> ZERO_DENOMINATOR; I_pinch<0 -> FAIL
        s_ip = copy.deepcopy(base)
        s_ip["S3B0R2_C18_MU50_DT36_S202"]["I_pinch"] = 1.20
        s_ip["S3B0R2_C24_MU50_DT36_S202"]["I_pinch"] = 0.95
        s_ip["S3B0R2_C36_MU50_DT36_S202"]["I_pinch"] = 0.70
        ev_ip = r2.evaluate_stage3b0_r2_suite(s_ip)
        self.assertEqual(ev_ip["verdict"], "3B0_R2_PASS")
        self.assertIn("I_pinch_collapse_diag", ev_ip["details"]["G3B0-R2-C"])

        s_ip0 = copy.deepcopy(base)
        s_ip0["S3B0R2_C36_MU50_DT36H_S202"]["I_pinch"] = 0.0
        ev_ip0 = r2.evaluate_stage3b0_r2_suite(s_ip0)
        self.assertEqual(ev_ip0["verdict"], "3B0_R2_PASS")
        diag36 = ev_ip0["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]["dt36_pair"]
        self.assertIsNone(diag36["rel_diff"])
        self.assertEqual(diag36["reason"], "ZERO_DENOMINATOR")

        for bad_ip in (-1e-6, float("nan"), None):
            s_ipb = copy.deepcopy(base)
            s_ipb[aid0]["I_pinch"] = bad_ip
            ev_ipb = r2.evaluate_stage3b0_r2_suite(s_ipb)
            self.assertEqual(ev_ipb["verdict"], "3B0_R2_HOLD")
            self.assertFalse(ev_ipb["gates"]["G3B0-R2-C"])

        # Sealed v2.3 receipts rejected by r2 evaluator
        sealed_v23 = s3b._load_arm_receipts(REPO / "docs/data/coating_stage3b0_20261213", "S3B0_")
        self.assertEqual(len(sealed_v23), 7)
        ev_v23 = r2.evaluate_stage3b0_r2_suite(sealed_v23)
        self.assertEqual(ev_v23["verdict"], "3B0_R2_HOLD")

    def test_04_T3B0R2_3_nonmutating_observer_12c_live_run(self) -> None:
        eng = cm.load_engine(REPO)
        dt12 = cm.dt_cfl(12)
        # Fast 4-phase 12c run reaching y_b_end=0.4400, dwelling, releasing to 0.5200, and holding free
        v_fast = cm.V_B * 16.0
        n_pinch = int(math.ceil(r2.U_PINCH_R2 / (v_fast * dt12)))
        dt_pinch = r2.U_PINCH_R2 / (v_fast * n_pinch)
        n_dwell = 40
        n_rel = int(math.ceil(r2.U_REL_R2 / (v_fast * dt12)))
        dt_rel = r2.U_REL_R2 / (v_fast * n_rel)
        n_hf = 30
        custom_phases = [
            ("PINCH", n_pinch, dt_pinch, 0.0, -v_fast),
            ("DWELL", n_dwell, dt12, 0.0, 0.0),
            ("RELEASE", n_rel, dt_rel, 0.0, v_fast),
            ("HOLD_FREE", n_hf, dt12, 0.0, 0.0),
        ]
        sp12 = {
            "arm_id": "T3B0R2_12C_LIVE_OBS",
            "registration": r2.STAGE3B0_R2_REGISTRATION,
            "study_scope": r2.STAGE3B0_R2_STUDY_SCOPE,
            "cells": 12,
            "seed": 202,
            "mu": 0.5,
            "w_star": 0.0,
            "w_ad": 0.0,
            "sigma_c": cm.SIGMA_C_DEFAULT,
            "contact_mode": "legacy_node",
            "dt_nominal": dt12,
            "dt_eff": dt12,
            "n_sub": 1,
            "limit_s": 300.0,
        }
        orig_lc = cm.compute_lc_jn
        orig_blade = s3b.pilot.project_top_blade_unilateral
        res_obs = r2.run_stage3b_r2_cluster_arm(
            eng,
            sp12,
            custom_phases=custom_phases,
            y_b_end_snap_override=r2.Y_B_END_R2,
        )
        # Observers cleanly restored
        self.assertIs(cm.compute_lc_jn, orig_lc)
        self.assertIs(s3b.pilot.project_top_blade_unilateral, orig_blade)

        # Bit-exact raw equivalence vs direct locked Stage 3B core call without observers
        geom = s3b.build_stage3b_cluster_geometry(seed=202, cells=12)
        res_raw = s3b._run_multifield_7disk_core(
            eng,
            arm_id=sp12["arm_id"],
            cells=12,
            seed=202,
            mu=0.5,
            w_ad=0.0,
            sigma_c=cm.SIGMA_C_DEFAULT,
            dt_nominal=dt12,
            phases=custom_phases,
            x=geom["x"],
            vol=geom["vol"],
            se_ids=geom["se_ids"],
            se_centers=geom["se_centers"],
            am_center=geom["am_center"],
            y_blade0=r2.Y_BLADE0_R2,
            y_b_end_snap=r2.Y_B_END_R2,
            bmask=geom["bmask"],
            ap=geom["ap"],
            per_disk_pairs=geom["per_disk_pairs"],
            limit_s=300.0,
            enable_ledger=True,
            registration=r2.STAGE3B0_R2_REGISTRATION,
            study_scope=r2.STAGE3B0_R2_STUDY_SCOPE,
            w_star=0.0,
            n_sub=1,
            ts_coh=cm.compute_cohesive_timestep(12, w_ad=0.0, sigma_c=cm.SIGMA_C_DEFAULT, dt_base=dt12),
        )
        self.assertEqual(res_obs["status"], "COMPLETE")
        self.assertEqual(res_obs["L_c_jn_per_disk_raw"], res_raw["L_c_jn_per_disk"])
        self.assertEqual(res_obs["L_c_jn_total_raw"], res_raw["L_c_jn_total"])
        self.assertEqual(res_obs["P_dwell"], res_raw["P_dwell"])
        self.assertEqual(res_obs["I_pinch"], res_raw["I_pinch"])
        self.assertEqual(res_obs["max_abs_y_blade_err_dwell"], 0.0)

        # Verify v3.2 observed fields: non-zero pinched disks, exact ledger, KE sum, HOLD_FREE blade diag
        self.assertGreaterEqual(res_obs["n_pinched_dwell_end"], 1)
        self.assertGreater(res_obs["L_c_jn_corrected_total"], 0.0)
        self.assertGreater(res_obs["u_el_pinched_release_start"], 0.0)
        self.assertLessEqual(res_obs["ledger_summary"]["max_registered_identity_rel_residual"], 1e-12)
        self.assertTrue(res_obs["ke_release_start_sum_consistent"])
        self.assertAlmostEqual(
            math.fsum(res_obs["ke_apic_release_start_per_disk"]),
            res_obs["ke_release_start_cluster"],
            delta=1e-12 * max(1.0, abs(res_obs["ke_release_start_cluster"])),
        )
        bdiag = res_obs["blade_projection_diag"]
        self.assertEqual(bdiag["DWELL"]["steps"], n_dwell)
        self.assertEqual(bdiag["HOLD_FREE"]["steps"], n_hf)
        self.assertGreater(bdiag["DWELL"]["n_jbn_positive"], 0)
        self.assertIsInstance(bdiag["n_hold_free_jbn_pos"], int)
        self.assertGreaterEqual(bdiag["max_hold_free_jbn"], 0.0)
        self.assertEqual(res_obs["Lambda_jn_pinched_el"], 0.0)
        self.assertEqual(res_obs["Lambda_theta_pinched_el"], 0.0)

    def test_05_T3B0R2_4_b02_gl_bidirectional_r2_schedule_im02_im03_im06(self) -> None:
        specs0 = r2.build_stage3b0_r2_specs()
        sp = specs0[0]
        m = 2e-14
        # B-02 exact bidirectional relative equality via frozen _verify_finite_gl
        for agg_val, want_ok in [
            (m, True),
            (m + 8e-16, False),
            (m - 8e-16, False),
            (m * (1.0 + 1e-13), True),
            (m * (1.0 + 2e-12), False),
        ]:
            rec = _make_valid_r2_receipt(sp, reg_step=1e-14, reg_cum=m, reg_agg=agg_val)
            chk = r2._verify_arm_spec_and_ledger_r2(rec, sp, require_tcoh_20=False)
            self.assertEqual(chk["pass"], want_ok, f"agg={agg_val} want={want_ok} got={chk}")

        # Cross-rejection of v2.3 schedule/time on r2 validator
        rec_v23_sched = _make_valid_r2_receipt(sp)
        rec_v23_sched["steps_done"] = 69310
        rec_v23_sched["sim_time"] = s3b.T_TOTAL_STAGE3B
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_v23_sched, sp, require_tcoh_20=False)["pass"])

        # IM-02: -0.20*dt separation shift, string com_v, OverflowError, corrupt types -> fail without raising
        rec_dt = _make_valid_r2_receipt(sp)
        rec_dt["per_disk_separation"][0]["separation_time"] -= 0.20 * sp["dt_eff"]
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_dt, sp, require_tcoh_20=False)["pass"])

        rec_strv = _make_valid_r2_receipt(sp)
        rec_strv["per_disk_separation"][0]["separation_com_v"] = ["0.0", "0.001"]
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_strv, sp, require_tcoh_20=False)["pass"])

        rec_ovf = _make_valid_r2_receipt(sp)
        rec_ovf["steps_done"] = 10**400
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_ovf, sp, require_tcoh_20=False)["pass"])

        for bad_rec in (None, [], "bad", {"status": [], "per_disk_categories": [{}] * 7}):
            self.assertFalse(r2._verify_arm_spec_and_ledger_r2(bad_rec, sp, require_tcoh_20=False)["pass"])

        # IM-03: stale PASS overwritten atomically on corrupt JSON or forced exception
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "out3b0"
            out_dir.mkdir()
            suite = _make_valid_3b0_r2_suite()
            for aid, rec in suite.items():
                d = out_dir / aid
                d.mkdir()
                (d / "arm_receipt.json").write_text(json.dumps(rec), encoding="utf-8")
            rc1 = r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc1, 0)
            s1 = json.loads((out_dir / "stage3b0_r2_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s1["verdict"], "3B0_R2_PASS")

            # Duplicate key tamper -> rejected on reload -> overwrites PASS with 3B0_R2_HOLD
            bad_arm = out_dir / "S3B0R2_C18_MU50_DT36_S202" / "arm_receipt.json"
            bad_arm.write_text('{"arm_id": "S3B0R2_C18_MU50_DT36_S202", "arm_id": "S3B0R2_C18_MU50_DT36_S202"}', encoding="utf-8")
            rc2 = r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc2, 0)
            s2 = json.loads((out_dir / "stage3b0_r2_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s2["verdict"], "3B0_R2_HOLD")

            # Restore valid pass, then force evaluation exception -> must overwrite stale PASS with HOLD & rc=2
            bad_arm.write_text(json.dumps(suite["S3B0R2_C18_MU50_DT36_S202"]), encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"]), 0)
            with mock.patch.object(r2, "evaluate_stage3b0_r2_suite", side_effect=RuntimeError("boom")):
                rc_ex = r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc_ex, 2)
            s_ex = json.loads((out_dir / "stage3b0_r2_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s_ex["verdict"], "3B0_R2_HOLD")
            self.assertIn("EVALUATION_EXCEPTION", s_ex["reason"])

            # Lock mismatch -> refuses and overwrites stale PASS
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"]), 0)
            with mock.patch.object(r2, "LOCKED_STAGE3B_SHA256", "0" * 64):
                rc_lk = r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc_lk, 2)
            s_lk = json.loads((out_dir / "stage3b0_r2_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s_lk["verdict"], "3B0_R2_HOLD")
            self.assertEqual(s_lk["reason"], "LOCKED_UPSTREAM_SHA256_MISMATCH")

            # IM-06: Stage 3B-1 r2 refused when 3B-0 r2 is HOLD, overwriting stale 3B1 PASS
            out_3b1 = Path(td) / "out3b1"
            out_3b1.mkdir()
            (out_3b1 / "stage3b1_r2_summary.json").write_text(json.dumps({"verdict": "3B1_R2_PASS"}), encoding="utf-8")
            bad_arm.write_text("{corrupt", encoding="utf-8")
            rc_3b1 = r2.main(["--run-3b1-r2", "--out", str(out_3b1), "--base-3b0-r2-dir", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc_3b1, 2)
            s_3b1 = json.loads((out_3b1 / "stage3b1_r2_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(s_3b1["verdict"], "3B1_R2_HOLD")
            self.assertFalse(s_3b1["gates"]["G3B0-R2-PREREQ"])

    def test_06_T3B0R2_5_deidentified_runner_block_sync_hygiene_and_bundle_tamper(self) -> None:
        run_dir = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213"
        sh_path = run_dir / "s3b0_r2_run.sh"
        blk_path = run_dir / "s3b0_r2_block.txt"
        self.assertTrue(sh_path.is_file(), "s3b0_r2_run.sh missing")
        self.assertTrue(blk_path.is_file(), "s3b0_r2_block.txt missing")

        sh_bytes = sh_path.read_bytes()
        blk_bytes = blk_path.read_bytes()
        for name, raw in (("s3b0_r2_run.sh", sh_bytes), ("s3b0_r2_block.txt", blk_bytes)):
            self.assertNotIn(b"\r", raw, f"CR found in {name}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM found in {name}")
            self.assertNotIn(b"\t", raw, f"TAB found in {name}")
            txt = raw.decode("utf-8")
            # Zero bang in body (shebang in .sh excluded; block uses printf \041)
            body = "\n".join(txt.splitlines()[1:]) if name.endswith(".sh") else txt
            self.assertNotIn("!", body, f"bang found in {name}")
            self.assertIsNone(
                re.search(r"(?i)(ibb-master|166\.104\.|121\.78\.|yonghoon|bml@|DESKTOP-|\bhit2\b|\bibb\b|C:\\Users|/home/[a-z])", txt),
                f"hygiene leak in {name}",
            )

        # SYNC_OK: extracted block body byte-equals s3b0_r2_run.sh and embedded MD5 matches
        blk_txt = blk_bytes.decode("utf-8")
        m_body = re.search(r"cat >> .*?<<'S3B0_R2_RUN_EOF'\n(.*?)\nS3B0_R2_RUN_EOF\n", blk_txt, re.S)
        self.assertIsNotNone(m_body, "heredoc marker missing in s3b0_r2_block.txt")
        reconstructed = ("#!/bin/bash\n" + m_body.group(1) + "\n").encode("utf-8")
        self.assertEqual(reconstructed, sh_bytes, "SYNC_OK failed: block body != s3b0_r2_run.sh")
        want_md5 = hashlib.md5(sh_bytes).hexdigest()
        self.assertIn(want_md5, blk_txt, "embedded md5 mismatch in s3b0_r2_block.txt")

        # Verify all PINNED_SHA256 entries match actual repo files
        m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_bytes.decode("utf-8"), re.S)
        self.assertIsNotNone(m_pins)
        pin_lines = [ln.strip() for ln in m_pins.group(1).splitlines() if ln.strip()]
        self.assertEqual(len(pin_lines), 21)
        for ln in pin_lines:
            eh, rp = ln.split(None, 1)
            self.assertEqual(hashlib.sha256((REPO / rp).read_bytes()).hexdigest(), eh, f"pin mismatch {rp}")

        if os.name == "nt":
            self.skipTest("fake-Slurm bash E2E runs on POSIX/WSL")

        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            fake_bin = td_p / "bin"
            fake_bin.mkdir()
            sbatch_log = td_p / "sbatch_calls.log"
            sq_qos_file = td_p / "sq_qos.txt"
            sq_rc_file = td_p / "sq_rc.txt"
            sq_rc_file.write_text("0\n", encoding="utf-8")
            sq_qos_file.write_text("cpu-60 53\n", encoding="utf-8")

            def _mkexe(name: str, content: str) -> None:
                p = fake_bin / name
                p.write_text("#!/bin/bash\n" + content, encoding="utf-8")
                p.chmod(p.stat().st_mode | stat.S_IXUSR)

            _mkexe("sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|100/508/0/608"\n')
            _mkexe(
                "squeue",
                f'rc=$(cat "{sq_rc_file}")\n'
                'if [ "$rc" -ne 0 ]; then exit "$rc"; fi\n'
                'case "$*" in\n'
                '  *"-n "*) exit 0 ;;\n'
                f'  *"%q %C"*) cat "{sq_qos_file}"; exit 0 ;;\n'
                '  *) exit 0 ;;\n'
                'esac\n',
            )
            _mkexe("sbatch", f'echo "$*" >> "{sbatch_log}"; echo "999001"\n')

            run_work = td_p / "run_work"
            out_work = td_p / "out_work"
            run_work.mkdir()
            env_base = os.environ.copy()
            env_base["PATH"] = f"{fake_bin}:{env_base['PATH']}"
            env_base["RUN_DIR"] = str(run_work)
            env_base["CODE_ROOT"] = str(REPO)
            env_base["OUT_DIR"] = str(out_work)
            env_base["RUN_MODE"] = "slurm"
            env_base["HOST_ROLE"] = "cpu_cluster"
            env_base["PY_VENV"] = sys.executable

            def _run_sh(*args: str, env_ov: dict[str, str] | None = None) -> subprocess.CompletedProcess:
                e = dict(env_base)
                if env_ov:
                    e.update(env_ov)
                return subprocess.run(["bash", str(sh_path), *args], env=e, capture_output=True, text=True)

            # 1) Valid 53+7 <= 60 check passes
            p_ok = _run_sh("check")
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            self.assertIn("CHECK_OK", p_ok.stdout)

            # 2) Malformed squeue outputs & 54+7 over cap -> check & start fail, 0 sbatch calls
            for bad_qos in ("cpu-60 missing\n", "cpu-60 NaN\n", "cpu-60 -1\n", "cpu-60\n", "cpu-60 54\n"):
                sq_qos_file.write_text(bad_qos, encoding="utf-8")
                p_b = _run_sh("start", "--confirm-first-author-go", "--confirm-dft-notified")
                self.assertEqual(p_b.returncode, 2, f"should fail for {bad_qos!r}: {p_b.stdout}")
            sq_qos_file.write_text("cpu-60 0\n", encoding="utf-8")
            sq_rc_file.write_text("1\n", encoding="utf-8")
            self.assertEqual(_run_sh("start", "--confirm-first-author-go", "--confirm-dft-notified").returncode, 2)
            sq_rc_file.write_text("0\n", encoding="utf-8")
            self.assertFalse(sbatch_log.exists(), "sbatch should not have been called")

            # 3) Missing flags or unknown flag refused
            self.assertEqual(_run_sh("start", "--confirm-first-author-go").returncode, 2)
            self.assertEqual(_run_sh("start", "--confirm-first-author-go", "--confirm-dft-notified", "--bogus").returncode, 2)
            self.assertFalse(sbatch_log.exists())

            # 4) Unmeasured fresh folder blocks start (RI-09); after dry-bench OK marker, valid start submits once
            p_unmeas = _run_sh("start", "--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(p_unmeas.returncode, 2, p_unmeas.stdout)
            self.assertIn("dry-bench", p_unmeas.stdout)
            self.assertFalse(sbatch_log.exists())
            (run_work / ".dry_bench_last_status").write_text("OK\n", encoding="utf-8")
            p_sub = _run_sh("start", "--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(p_sub.returncode, 0, p_sub.stdout + p_sub.stderr)
            self.assertEqual(len(sbatch_log.read_text(encoding="utf-8").splitlines()), 1)

            # 5) Bundle checks (valid, missing PY_VENV, tampered physics_result=true, tampered arm_id, bundle-partial)
            out_work.mkdir(parents=True, exist_ok=True)
            suite = _make_valid_3b0_r2_suite()
            for aid, rec in suite.items():
                d = out_work / aid
                d.mkdir(parents=True, exist_ok=True)
                (d / "arm_receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_work), "--allow-no-git"]), 0)

            # Empty PY_VENV refused
            self.assertEqual(_run_sh("bundle", env_ov={"PY_VENV": ""}).returncode, 2)

            # Tampered physics_result=true refused
            s_path = out_work / "stage3b0_r2_summary.json"
            good_s = s_path.read_text(encoding="utf-8")
            bad_s = json.loads(good_s)
            bad_s["physics_result"] = True
            s_path.write_text(json.dumps(bad_s), encoding="utf-8")
            self.assertEqual(_run_sh("bundle").returncode, 2)
            self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())
            s_path.write_text(good_s, encoding="utf-8")

            # Tampered arm_id refused
            a_path = out_work / "S3B0R2_C18_MU50_DT36_S202" / "arm_receipt.json"
            good_a = a_path.read_text(encoding="utf-8")
            bad_a = json.loads(good_a)
            bad_a["arm_id"] = "WRONG_ARM"
            a_path.write_text(json.dumps(bad_a), encoding="utf-8")
            self.assertEqual(_run_sh("bundle").returncode, 2)
            a_path.write_text(good_a, encoding="utf-8")

            # Valid bundle succeeds: 10 files, neutral 0:0 owner, sha256sum -c OK
            p_bun = _run_sh("bundle")
            self.assertEqual(p_bun.returncode, 0, p_bun.stdout + p_bun.stderr)
            self.assertIn("class=verified_complete", p_bun.stdout)
            tgz = run_work / "stage3b0_r2_receipt.tgz"
            self.assertTrue(tgz.is_file())
            with tarfile.open(tgz, "r:gz") as tf:
                members = [m for m in tf.getmembers() if m.isfile()]
                self.assertEqual(len(members), 10)
                for m in members:
                    self.assertEqual((m.uid, m.gid), (0, 0))

            # bundle-partial creates separate partial archive without touching verified_complete or OUT_DIR
            p_part = _run_sh("bundle-partial")
            self.assertEqual(p_part.returncode, 0, p_part.stdout + p_part.stderr)
            self.assertIn("class=partial_or_unverified", p_part.stdout)
            self.assertTrue((run_work / "stage3b0_r2_partial_receipt.tgz").is_file())

    def test_07_RI01_RI02_RI03_RI04_RI07_RI08_RI09_wrapper_and_evaluator_hardening(self) -> None:
        import warnings

        specs = {sp["arm_id"]: sp for sp in r2.build_stage3b0_r2_specs()}
        base_id = "S3B0R2_C36_MU50_DT36_S202"
        sp_base = specs[base_id]
        suite = _make_valid_3b0_r2_suite()
        self.assertEqual(r2.evaluate_stage3b0_r2_suite(suite)["verdict"], "3B0_R2_PASS")

        # RI-01: exact tail_window_steps (695 for 36c DT36), mandatory min_am_jn_node_raw, grid, blade err, observables
        for bad_mut in [
            lambda d: d.__setitem__("tail_window_steps", 1),
            lambda d: d.pop("min_am_jn_node_raw"),
            lambda d: d.__setitem__("grid", 300),
            lambda d: d.__setitem__("max_abs_y_blade_err_dwell", 0.1),
            lambda d: d.pop("I_pinch"),
            lambda d: d.pop("P_dwell"),
            lambda d: d.pop("P_bar_W_double"),
            lambda d: d.pop("per_disk_tail_am_jn_max"),
        ]:
            rec = copy.deepcopy(suite[base_id])
            bad_mut(rec)
            chk = r2._verify_arm_spec_and_ledger_r2(rec, sp_base, require_tcoh_20=False)
            self.assertFalse(chk["pass"], f"RI-01 failed to reject mutation: {chk}")

        # RI-01 valid scientific HOLD (P_dwell=0.0 with all observables present) passes G3B0-R2-L and yields 3B0_R2_HOLD
        s_hold = copy.deepcopy(suite)
        s_hold[base_id]["P_dwell"] = 0.0
        ev_hold = r2.evaluate_stage3b0_r2_suite(s_hold)
        self.assertTrue(ev_hold["gates"]["G3B0-R2-L"])
        self.assertFalse(ev_hold["gates"]["G3B0-R2-C"])
        self.assertEqual(ev_hold["verdict"], "3B0_R2_HOLD")

        # RI-02: KE sum mismatch, sum_consistent=False, missing/negative/contradictory blade_diag, pos>0/dir=0, theta/len, raw/zero eps
        ri02_cases = [
            lambda d: d["ke_apic_release_start_per_disk"].__setitem__(1, 1.0),
            lambda d: d.__setitem__("ke_release_start_sum_consistent", False),
            lambda d: d["blade_projection_diag"].pop("PINCH"),
            lambda d: d["blade_projection_diag"]["HOLD_FREE"].__setitem__("steps", -1),
            lambda d: d["blade_projection_diag"]["DWELL"].__setitem__("n_jbn_positive", -2),
            lambda d: d["blade_projection_diag"]["HOLD_FREE"].__setitem__("max_jbn", 1e-16),
            lambda d: d["n_pos_am_nodes_dwell_end_per_disk"].__setitem__(1, 1),
            lambda d: d["theta_react_dwell_end_deg"].__setitem__("eps", 0.0),
            lambda d: d["L_c_jn_per_disk_raw"].__setitem__(3, d["L_c_jn_per_disk_raw"][3] + 5e-13),
            lambda d: d.__setitem__("Lambda_jn_pinched_el", -5e-13),
            lambda d: d.__setitem__("Lambda_theta_pinched_el", 5e-13),
        ]
        for idx, fn in enumerate(ri02_cases):
            rec = copy.deepcopy(suite[base_id])
            fn(rec)
            chk = r2._verify_arm_spec_and_ledger_r2(rec, sp_base, require_tcoh_20=False)
            self.assertFalse(chk["pass"], f"RI-02 case {idx} should fail: {chk}")

        # RI-03: pin read PermissionError overwrites stale PASS with HOLD & rc=2; published HOLD blocks 3B-1 r2 worker
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td) / "out3b0"
            out_dir.mkdir()
            for aid, rec in suite.items():
                (out_dir / aid).mkdir()
                (out_dir / aid / "arm_receipt.json").write_text(json.dumps(rec), encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"]), 0)
            orig_read_bytes = Path.read_bytes

            def _perm_err(p: Path) -> bytes:
                if p.name == "coating_mpm_stage3b.py":
                    raise PermissionError("injected")
                return orig_read_bytes(p)

            with mock.patch.object(Path, "read_bytes", _perm_err):
                rc_perm = r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc_perm, 2)
            self.assertEqual(json.loads((out_dir / "stage3b0_r2_summary.json").read_text())["verdict"], "3B0_R2_HOLD")

            # Publish exception HOLD with valid receipts -> 3B-1 r2 must refuse launch with 0 worker calls
            with mock.patch.object(r2, "collect_stage3b_r2_provenance", side_effect=RuntimeError("prov_boom")):
                self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_dir), "--allow-no-git"]), 2)
            out_3b1 = Path(td) / "out3b1"
            out_3b1.mkdir()
            with mock.patch.object(r2, "_run_one_3b_r2_worker", side_effect=AssertionError("worker called")) as wmock:
                rc_3b1 = r2.main(["--run-3b1-r2", "--out", str(out_3b1), "--base-3b0-r2-dir", str(out_dir), "--allow-no-git"])
            self.assertEqual(rc_3b1, 2)
            self.assertEqual(wmock.call_count, 0)

        # RI-04: summary consistency rejects missing/stale I_pinch_collapse_diag and false COMPLETE_ALL_EXITED
        ev_good = r2.evaluate_stage3b0_r2_suite(suite)
        summ_good = copy.deepcopy(ev_good)
        summ_good["arm_statuses"] = {k: v["status"] for k, v in suite.items()}
        self.assertTrue(r2.verify_stage3b0_r2_summary_consistency(summ_good, ev_good)["pass"])

        s_nodiag = copy.deepcopy(summ_good)
        del s_nodiag["details"]["G3B0-R2-C"]["I_pinch_collapse_diag"]
        self.assertFalse(r2.verify_stage3b0_r2_summary_consistency(s_nodiag, ev_good)["pass"])

        s_ex = copy.deepcopy(summ_good)
        s_ex["arm_statuses"][base_id] = "COMPLETE_ALL_EXITED"
        self.assertFalse(r2.verify_stage3b0_r2_summary_consistency(s_ex, ev_good)["pass"])

        suite_ip0 = copy.deepcopy(suite)
        suite_ip0[base_id]["I_pinch"] = 0.0
        ev_ip0 = r2.evaluate_stage3b0_r2_suite(suite_ip0)
        self.assertFalse(r2.verify_stage3b0_r2_summary_consistency(summ_good, ev_ip0)["pass"])

        # RI-07: strict types in compute_lc_jn_corrected_lattice (no warnings) & fail-closed direct API
        for x_v, j_v, g_v in [
            (0.5, [1.0, 1.0], np.int64(300)),
            (0.5, [True, True], 300),
            (0.5, [True, 1.0], 300),
            (0.5, ["1", "1"], 300),
            ("0.5", [1.0, 1.0], 300),
            (0.5, np.array([complex(1.0, math.inf), 1.0]), 300),
        ]:
            with warnings.catch_warnings(record=True) as wrec:
                warnings.simplefilter("always")
                with self.assertRaises(ValueError):
                    r2.compute_lc_jn_corrected_lattice([[x_v, 0.4], [151 / 300.0, 0.4]], j_v, g_v)
                self.assertEqual(len(wrec), 0, f"unexpected warning for {(x_v, j_v, g_v)}")

        for bad_direct in [
            {**suite[base_id], "w_ad": -0.001},
            {**suite[base_id], "L_c_jn_per_disk_raw": [1e308] * 7},
        ]:
            ev_d = r2.evaluate_stage3b0_r2_suite({**suite, base_id: bad_direct})
            self.assertEqual(ev_d["verdict"], "3B0_R2_HOLD")

        # RI-08: scale-invariant GC-1 rejects tiny triple [9.5e-33, 9.6e-33, 1e-32] identically to ordinary scale
        for triple in ([0.095, 0.096, 0.1], [9.5e-33, 9.6e-33, 1e-32]):
            s_sc = copy.deepcopy(suite)
            for aid_k, val_k in zip(
                ("S3B0R2_C18_MU50_DT36_S202", "S3B0R2_C24_MU50_DT36_S202", base_id, "S3B0R2_C36_MU50_DT36H_S202"),
                triple + [triple[-1]],
            ):
                s_sc[aid_k]["P_dwell"] = val_k
            ev_sc = r2.evaluate_stage3b0_r2_suite(s_sc)
            self.assertEqual(ev_sc["verdict"], "3B0_R2_HOLD")
            self.assertFalse(ev_sc["details"]["G3B0-R2-C"]["grid_18_24_36"]["P_dwell"]["ord_ok"])

        # RI-09 (r2): inconsistent elapsed_s vs ms_per_step rejected as DRY_BENCH_FAIL
        fake_probes = [
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 180, "elapsed_s": 18.0, "ms_per_step": 100.0, "I_pinch": 1.0},
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 45.0, "ms_per_step": 100.0, "I_pinch": 1.0},
        ]
        with mock.patch.object(r2, "run_stage3b_r2_cluster_arm", side_effect=fake_probes):
            dry_bad = r2.run_stage3b_r2_dry_timing(None)
        self.assertEqual(dry_bad["status"], "DRY_BENCH_FAIL")
        self.assertFalse(dry_bad["fits_36h_budget"])

    def test_08_RI05_RI06_RI09_RI10_runner_bundle_and_launcher_hardening(self) -> None:
        if os.name == "nt":
            self.skipTest("fake-Slurm bash E2E runs on POSIX/WSL")

        sh_path = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh"
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            code_copy = td_p / "code"
            fake_bin = td_p / "bin"
            run_work = td_p / "run_work"
            out_work = td_p / "out_work"
            fake_bin.mkdir()
            run_work.mkdir()
            out_work.mkdir()

            m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_path.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(m_pins)
            for ln in m_pins.group(1).splitlines():
                if not ln.strip():
                    continue
                _, rel = ln.strip().split(None, 1)
                dst = code_copy / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO / rel, dst)

            sbatch_log = td_p / "sbatch.log"
            def _mkexe(name: str, body: str) -> None:
                p = fake_bin / name
                p.write_text("#!/bin/bash\nset -u\n" + body + "\n", encoding="utf-8")
                p.chmod(p.stat().st_mode | stat.S_IXUSR)

            _mkexe("sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|100/508/0/608"')
            _mkexe("squeue", 'case "$*" in *"-n "*) exit 0 ;; *"%q %C"*) echo "${QUOTA:-cpu-60 53}"; exit 0 ;; esac')
            _mkexe("sbatch", f'echo "$*" >> "{sbatch_log}"; echo "999002"')
            _mkexe("mv", 'if [ "${FAIL_MV:-0}" = "1" ]; then exit 1; fi\nexec /usr/bin/mv "$@"')
            _mkexe(
                "tar",
                'if [ "${1:-}" = "--owner=0" ] && [ -n "${MUTATE:-}" ]; then\n'
                '  stage="$7"\n'
                '  cd "$stage" || exit 98\n'
                '  if [ "$MUTATE" = "paired_hold" ]; then\n'
                '    cp "$MUT_ARM" S3B0R2_C36_MU50_DT36_S202/arm_receipt.json\n'
                '    cp "$MUT_HOLD" stage3b0_r2_summary.json\n'
                '    find . -type f -not -name SHA256SUMS.txt | sed "s|^\\./||" | sort | xargs sha256sum > SHA256SUMS.txt\n'
                '  elif [ "$MUTATE" = "truncated_manifest" ]; then\n'
                '    head -n 1 SHA256SUMS.txt > short && /usr/bin/mv short SHA256SUMS.txt\n'
                '  fi\n'
                'fi\n'
                'exec /usr/bin/tar "$@"',
            )
            _mkexe(
                "fake_py",
                f'for a in "$@"; do if [ "$a" = "--dry-bench" ]; then echo DRY_BENCH_FAIL; exit 2; fi; done\n'
                f'exec "{sys.executable}" "$@"',
            )

            env_base = os.environ.copy()
            env_base.update({
                "PATH": f"{fake_bin}:/usr/bin:/bin",
                "RUN_DIR": str(run_work),
                "CODE_ROOT": str(code_copy),
                "OUT_DIR": str(out_work),
                "RUN_MODE": "slurm",
                "HOST_ROLE": "cpu_cluster",
                "PY_VENV": sys.executable,
            })

            def _run(*args: str, **ov: str) -> subprocess.CompletedProcess:
                e = dict(env_base)
                e.update(ov)
                return subprocess.run(["bash", str(sh_path), *args], env=e, capture_output=True, text=True)

            # RI-09: SLURM_CPUS < WORKERS & integer overflow blocked for exact reason
            p_c1 = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", SLURM_CPUS="1", QUOTA="cpu-60 59")
            self.assertEqual(p_c1.returncode, 2, p_c1.stdout)
            self.assertIn("SLURM_CPUS", p_c1.stdout)
            p_ov = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", SLURM_CPUS=str(2**63 - 1))
            self.assertEqual(p_ov.returncode, 2, p_ov.stdout)
            self.assertIn("invalid numeric cpu quota", p_ov.stdout)
            self.assertFalse(sbatch_log.exists())

            # RI-09: failed dry-bench blocks subsequent start for exact dry-bench reason
            p_df = _run("dry-bench", PY_VENV=str(fake_bin / "fake_py"))
            self.assertEqual(p_df.returncode, 2, p_df.stdout)
            p_after = _run("start", "--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(p_after.returncode, 2, p_after.stdout)
            self.assertIn("dry-bench", p_after.stdout)
            self.assertFalse(sbatch_log.exists())
            (run_work / ".dry_bench_last_status").unlink(missing_ok=True)

            # Populate valid 7-arm PASS suite
            suite = _make_valid_3b0_r2_suite()
            for aid, rec in suite.items():
                (out_work / aid).mkdir(parents=True, exist_ok=True)
                (out_work / aid / "arm_receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_work), "--allow-no-git"]), 0)

            # RI-05: paired PASS->HOLD mutation inside tar rejected; truncated SHA256SUMS.txt rejected
            rev_arm = copy.deepcopy(suite["S3B0R2_C36_MU50_DT36_S202"])
            rev_arm["P_dwell"] = 0.8
            hold_sum = r2.evaluate_stage3b0_r2_suite({**suite, "S3B0R2_C36_MU50_DT36_S202": rev_arm})
            hold_sum["arm_statuses"] = {k: v["status"] for k, v in suite.items()}
            mut_arm_p = td_p / "mut_arm.json"
            mut_hold_p = td_p / "mut_hold.json"
            mut_arm_p.write_text(json.dumps(rev_arm), encoding="utf-8")
            mut_hold_p.write_text(json.dumps(hold_sum), encoding="utf-8")

            p_pair = _run("bundle", MUTATE="paired_hold", MUT_ARM=str(mut_arm_p), MUT_HOLD=str(mut_hold_p))
            self.assertEqual(p_pair.returncode, 2, p_pair.stdout)
            self.assertIn("post-archive verification failed", p_pair.stdout)
            self.assertNotIn("class=verified_complete", p_pair.stdout)
            self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())

            p_trunc = _run("bundle", MUTATE="truncated_manifest")
            self.assertEqual(p_trunc.returncode, 2, p_trunc.stdout)
            self.assertIn("post-archive verification failed", p_trunc.stdout)
            self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())

            # RI-06: failed mv returns rc=2 and prints no BUNDLED / verified_complete
            p_mv = _run("bundle", FAIL_MV="1")
            self.assertEqual(p_mv.returncode, 2, p_mv.stdout)
            self.assertIn("promote", p_mv.stdout)
            self.assertNotIn("BUNDLED", p_mv.stdout)
            self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())

            # RI-10: 1-byte validator pin drift blocks bundle
            cand = code_copy / "scripts/coating_mpm_stage3b_r2.py"
            orig_b = cand.read_bytes()
            cand.write_bytes(orig_b + b"\n")
            p_pin = _run("bundle")
            self.assertEqual(p_pin.returncode, 2, p_pin.stdout)
            self.assertIn("sha256", p_pin.stdout)
            cand.write_bytes(orig_b)

            # Valid consistent scientific 3B0_R2_HOLD exports cleanly as verified_complete
            (out_work / "S3B0R2_C36_MU50_DT36_S202" / "arm_receipt.json").write_text(json.dumps(rev_arm), encoding="utf-8")
            (out_work / "stage3b0_r2_summary.json").write_text(json.dumps(hold_sum), encoding="utf-8")
            p_hold_ok = _run("bundle")
            self.assertEqual(p_hold_ok.returncode, 0, p_hold_ok.stdout + p_hold_ok.stderr)
            self.assertIn("verdict=3B0_R2_HOLD", p_hold_ok.stdout)

    def test_09_R2IMPL2_RI01_RI02_RI04_RI05_RI06_RI09_closure(self) -> None:
        """Codex COAT3B0-R2IMPL2-1213 residual 6 closures: RI-01, RI-02, RI-04, RI-05, RI-06, RI-09."""
        suite = _make_valid_3b0_r2_suite()
        specs0 = {sp["arm_id"]: sp for sp in r2.build_stage3b0_r2_specs()}
        base_id = "S3B0R2_C36_MU50_DT36_S202"
        sp_base = specs0[base_id]
        phases_base = r2.build_stage3b_r2_phases(float(sp_base["dt_eff"]))
        dt_dw = float(phases_base[1][2])
        scale = float(cm.SIGMA_Y * cm.D_SE * 3.0)
        denom_dw = dt_dw * scale

        # RI-01: negative-control tail cohesion, adhesion.enabled=True, missing n_unobserved / tail_active_coh rejected
        for tag, mut in [
            ("tail_coh_on_w0", lambda d: d.__setitem__("per_disk_tail_active_coh_max", [1] + [0] * 6)),
            ("adhesion_enabled_on_w0", lambda d: d["adhesion"].__setitem__("enabled", True)),
            ("missing_n_unobserved", lambda d: d.pop("n_unobserved")),
            ("missing_tail_coh", lambda d: d.pop("per_disk_tail_active_coh_max")),
        ]:
            rec = copy.deepcopy(suite[base_id])
            mut(rec)
            chk = r2._verify_arm_spec_and_ledger_r2(rec, sp_base, require_tcoh_20=False)
            self.assertFalse(chk["pass"], f"RI-01 failed to reject {tag}: {chk}")

        # RI-01 positive controls: Stage 3B-1 (w_ad > 0) pure-tension ATTACHED & exit-priority DOMAIN_EXIT remain accepted
        sp_3b1 = r2.build_stage3b1_r2_specs()[0]
        rec_pos = _make_valid_r2_receipt(sp_3b1, n_attached=1, bar_theta_eps=12.0)
        rec_pos["per_disk_tail_am_jn_max"] = [0.0] * 7
        rec_pos["per_disk_tail_active_coh_max"] = [3] + [0] * 6
        chk_pos = r2._verify_arm_spec_and_ledger_r2(rec_pos, sp_3b1, require_tcoh_20=True)
        self.assertTrue(chk_pos["pass"], f"RI-01 broke positive w_ad>0 ATTACHED: {chk_pos}")

        rec_ex = copy.deepcopy(rec_pos)
        ph_1 = r2.build_stage3b_r2_phases(float(sp_3b1["dt_eff"]))
        ex_step = ph_1[0][1] + ph_1[1][1] + 1
        ex_time = ph_1[0][1] * ph_1[0][2] + ph_1[1][1] * ph_1[1][2] + ph_1[2][2]
        rec_ex["n_attached"] = 0
        rec_ex["n_domain_exit"] = 1
        rec_ex["per_disk_categories"][0] = "DOMAIN_EXIT"
        rec_ex["per_disk_separation"][0] = {
            "disk_id": 0, "outcome_category": "DOMAIN_EXIT",
            "exit_step": ex_step, "exit_phase": "RELEASE",
        }
        rec_ex["exited_disks"] = {
            "0": {
                "disk_id": 0, "exit_step": ex_step, "exit_phase": "RELEASE", "exit_time": ex_time,
                "com_v": [0.01, 0.0], "ke_trans_d": 1e-7, "ke_affine_d": 1e-7, "ke_apic_d": 2e-7,
                "u_el_d": 1e-7, "e_coh_d": 0.0, "delta_e_exit_d": 3e-7,
            }
        }
        rec_ex["ledger_summary"]["cum_E_exit"] = 3e-7
        rec_ex["per_disk_tail_active_coh_max"] = [2] + [0] * 6
        chk_ex = r2._verify_arm_spec_and_ledger_r2(rec_ex, sp_3b1, require_tcoh_20=True)
        self.assertTrue(chk_ex["pass"], f"RI-01 broke exit priority: {chk_ex}")

        # RI-02: analytical DWELL upper bound, zero-impulse vs nonzero P_dwell, cluster ratio & Lambda_theta
        rec_z_ok = copy.deepcopy(suite[base_id])
        rec_z_ok["blade_projection_diag"]["DWELL"].update({"n_jbn_positive": 0, "max_jbn": 0.0})
        rec_z_ok["P_dwell"] = 0.0
        ev_z_ok = r2.evaluate_stage3b0_r2_suite({**suite, base_id: rec_z_ok})
        self.assertTrue(ev_z_ok["gates"]["G3B0-R2-L"])
        self.assertEqual(ev_z_ok["verdict"], "3B0_R2_HOLD")

        rec_z_bad = copy.deepcopy(rec_z_ok)
        rec_z_bad["P_dwell"] = 0.49
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_z_bad, sp_base, require_tcoh_20=False)["pass"])

        rec_imp = copy.deepcopy(suite[base_id])
        rec_imp["blade_projection_diag"]["DWELL"]["max_jbn"] = 1e-6  # bound=0.46375 < 0.49
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_imp, sp_base, require_tcoh_20=False)["pass"])

        rec_1imp = copy.deepcopy(suite[base_id])
        rec_1imp["blade_projection_diag"]["DWELL"].update({"n_jbn_positive": 1, "max_jbn": 0.49 * denom_dw})
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_1imp, sp_base, require_tcoh_20=False)["pass"])

        rec_ok_bnd = copy.deepcopy(suite[base_id])
        rec_ok_bnd["blade_projection_diag"]["DWELL"]["max_jbn"] = 1.1e-6  # bound=0.5101 >= 0.49
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(rec_ok_bnd, sp_base, require_tcoh_20=False)["pass"])

        rec_frac = copy.deepcopy(suite[base_id])
        rec_frac["ke_over_e_tot_release_start"] = 0.99
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_frac, sp_base, require_tcoh_20=False)["pass"])

        rec_lam = copy.deepcopy(suite[base_id])
        rec_lam["Lambda_theta"] = 0.1
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_lam, sp_base, require_tcoh_20=False)["pass"])

        # RI-04: summary consistency binds nonzero_pinch_per_arm, G3B0-R2-NEG, and G3B0-R2-L details
        ev_good = r2.evaluate_stage3b0_r2_suite(suite)
        for tag, sm_mut in [
            ("nonzero_half", lambda s: s["details"]["G3B0-R2-C"]["nonzero_pinch_per_arm"][base_id].__setitem__("P_bar_W_half", 0.0)),
            ("nonzero_dwell", lambda s: s["details"]["G3B0-R2-C"]["nonzero_pinch_per_arm"][base_id].__setitem__("P_dwell", 0.0)),
            ("neg_attached", lambda s: s["details"]["G3B0-R2-NEG"][base_id].__setitem__("n_attached", 7)),
            ("ledger_pass", lambda s: s["details"]["G3B0-R2-L"][base_id].__setitem__("pass", False)),
        ]:
            bad_sm = copy.deepcopy(ev_good)
            sm_mut(bad_sm)
            chk_sm = r2.verify_stage3b0_r2_summary_consistency(bad_sm, ev_good)
            self.assertFalse(chk_sm["pass"], f"RI-04 failed to reject {tag}: {chk_sm}")

        # RI-09 (r2 clock) & RI-07 polish (2**64 ValueError)
        with self.assertRaises(ValueError):
            r2.compute_lc_jn_corrected_lattice(
                [[0.5, 0.4], [151.0 / 300.0, 0.4]], [1.0, 1.0], 300, node_ids=[150 * 301 + 120, 2**64]
            )
        thresh_ms = 36.0 * 3600000.0 / 105319.0
        probes_inf = [
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 180, "elapsed_s": 18.0, "ms_per_step": 100.0, "I_pinch": 0.1},
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 1e308 * 0.03, "ms_per_step": 100.0, "I_pinch": 0.1},
        ]
        with mock.patch.object(r2, "run_stage3b_r2_cluster_arm", side_effect=probes_inf):
            db_inf = r2.run_stage3b_r2_dry_timing(None)
        self.assertEqual(db_inf["status"], "DRY_BENCH_FAIL")
        self.assertFalse(db_inf["fits_36h_budget"])

        probes_strad = [
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 30, "elapsed_s": 3.0, "ms_per_step": 100.0, "I_pinch": 0.0},
            {"status": "COMPLETE", "steps_done": 180, "elapsed_s": 18.0, "ms_per_step": 100.0, "I_pinch": 0.1},
            {
                "status": "COMPLETE", "steps_done": 30,
                "elapsed_s": (thresh_ms + 0.0005) * 30.0 / 1000.0,
                "ms_per_step": thresh_ms - 0.0005,
                "I_pinch": 0.1,
            },
        ]
        with mock.patch.object(r2, "run_stage3b_r2_cluster_arm", side_effect=probes_strad):
            db_strad = r2.run_stage3b_r2_dry_timing(None)
        self.assertEqual(db_strad["status"], "DRY_BENCH_OK")
        self.assertFalse(db_strad["fits_36h_budget"])

        # RI-05, RI-06, RI-09 (runner shell): duplicate tar member, sha256 rc=23/short, octal 010, SKIP_DRY_BENCH_MARKER bypass
        if os.name == "nt":
            self.skipTest("fake-Slurm bash E2E runs on POSIX/WSL")
        run_dir_repo = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213"
        sh_path = run_dir_repo / "s3b0_r2_run.sh"
        with tempfile.TemporaryDirectory(prefix="t3b0r2_impl2_") as td:
            td_p = Path(td)
            code_copy = td_p / "code"
            fake_bin = td_p / "fake_bin"
            run_work = td_p / "run"
            out_work = td_p / "out"
            for d in (code_copy, fake_bin, run_work, out_work):
                d.mkdir()
            m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_path.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(m_pins)
            for ln in m_pins.group(1).splitlines():
                if not ln.strip():
                    continue
                _, rel = ln.strip().split(None, 1)
                dst = code_copy / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO / rel, dst)

            def _mkexe(name: str, body: str) -> None:
                p = fake_bin / name
                p.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
                p.chmod(p.stat().st_mode | stat.S_IEXEC)

            sbatch_log = td_p / "sbatch.log"
            _mkexe("sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|10/10/0/20"')
            _mkexe("squeue", 'if [ "${4:-}" = "-n" ]; then exit 0; fi; printf "%s\\n" "${QUOTA:-cpu-60 51}"')
            _mkexe("sbatch", f'echo "$@" >> "{sbatch_log}"; echo "999002"')
            _mkexe("free", 'echo "Mem: 64 2 61 0 1 ${RAM:-61}"')
            _mkexe("ps", 'exit 0')
            dup_script = td_p / "dup_tar.py"
            dup_script.write_text(
                'import copy, io, sys, tarfile\n'
                'from pathlib import Path\n'
                'p = Path(sys.argv[1])\n'
                'with tarfile.open(fileobj=io.BytesIO(p.read_bytes()), mode="r:gz") as src, tarfile.open(p, "w:gz") as dst:\n'
                '    for m in src:\n'
                '        if m.name.endswith("stage3b0_r2_summary.json"):\n'
                '            bad = copy.copy(m)\n'
                '            pl = b\'{"verdict":"3B0_R2_HOLD"}\'\n'
                '            bad.size = len(pl)\n'
                '            dst.addfile(bad, io.BytesIO(pl))\n'
                '        dst.addfile(m, src.extractfile(m) if m.isfile() else None)\n',
                encoding="utf-8",
            )
            _mkexe(
                "tar",
                f'if [ "${{1:-}}" = "--owner=0" ] && [ "${{DUP_TAR:-0}}" = "1" ]; then\n'
                f'  /usr/bin/tar "$@" || exit 24\n'
                f'  "{sys.executable}" "{dup_script}" "$5" || exit 25\n'
                f'  exit 0\n'
                f'fi\n'
                f'exec /usr/bin/tar "$@"',
            )
            _mkexe(
                "sha256sum",
                'case "${1:-}" in\n'
                '  */stage3b0_r2*receipt.tgz)\n'
                '    if [ "${HASH_FAULT:-}" = "rc23_out" ]; then /usr/bin/sha256sum "$@"; exit 23; fi\n'
                '    if [ "${HASH_FAULT:-}" = "short" ]; then echo "deadbeef"; exit 0; fi\n'
                '    ;;\n'
                'esac\n'
                'exec /usr/bin/sha256sum "$@"',
            )
            _mkexe(
                "fake_py",
                f'for a in "$@"; do\n'
                f'  if [ "$a" = "--dry-bench" ]; then\n'
                f'    if [ "${{DB_OK:-0}}" = "1" ]; then echo \'{{"status":"DRY_BENCH_OK","fits_36h_budget":true}}\'; exit 0; fi\n'
                f'    echo DRY_BENCH_FAIL; exit 2\n'
                f'  fi\n'
                f'done\n'
                f'exec "{sys.executable}" "$@"',
            )

            env_base = os.environ.copy()
            env_base.update({
                "PATH": f"{fake_bin}:/usr/bin:/bin",
                "RUN_DIR": str(run_work),
                "CODE_ROOT": str(code_copy),
                "OUT_DIR": str(out_work),
                "RUN_MODE": "slurm",
                "HOST_ROLE": "cpu_cluster",
                "PY_VENV": str(fake_bin / "fake_py"),
            })

            def _run(*args: str, **ov: str) -> subprocess.CompletedProcess:
                e = dict(env_base)
                e.update(ov)
                return subprocess.run(["bash", str(sh_path), *args], env=e, capture_output=True, text=True)

            # RI-09: leading-zero 010 rejected as non-canonical decimal (51+10 > 60)
            p_oct = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", SLURM_CPUS="010", QUOTA="cpu-60 51")
            self.assertEqual(p_oct.returncode, 2, p_oct.stdout)
            self.assertIn("invalid numeric cpu quota", p_oct.stdout)
            self.assertFalse(sbatch_log.exists())

            # RI-09: dry-bench OK -> failed dry-bench precheck (RAM=1) invalidates marker -> blocks start
            self.assertEqual(_run("dry-bench", DB_OK="1").returncode, 0)
            self.assertEqual(_run("dry-bench", RUN_MODE="local", HOST_ROLE="cpu_workstation", RAM="1").returncode, 2)
            p_pre = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", RUN_MODE="local", HOST_ROLE="cpu_workstation", RAM="61")
            self.assertEqual(p_pre.returncode, 2, p_pre.stdout)
            self.assertIn("dry-bench", p_pre.stdout)

            # RI-09: inherited SKIP_DRY_BENCH_MARKER=1 cannot bypass FAIL marker
            p_bypass = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", SKIP_DRY_BENCH_MARKER="1")
            self.assertEqual(p_bypass.returncode, 2, p_bypass.stdout)
            self.assertIn("dry-bench", p_bypass.stdout)
            self.assertFalse(sbatch_log.exists())

            # Populate valid 7-arm PASS suite
            for aid, rec in suite.items():
                (out_work / aid).mkdir(parents=True, exist_ok=True)
                (out_work / aid / "arm_receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_work), "--allow-no-git"]), 0)

            # RI-05: duplicate tar member (conflicting HOLD + PASS summary) rejected before promotion
            p_dup = _run("bundle", DUP_TAR="1")
            self.assertEqual(p_dup.returncode, 2, p_dup.stdout + p_dup.stderr)
            self.assertIn("archive member integrity", p_dup.stdout)
            self.assertNotIn("BUNDLED", p_dup.stdout)
            self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())

            # RI-06: final sha256sum rc=23 with stdout & short hash both rejected and no artifact left behind
            for fault in ("rc23_out", "short"):
                p_hf = _run("bundle", HASH_FAULT=fault)
                self.assertEqual(p_hf.returncode, 2, f"{fault}: {p_hf.stdout}")
                self.assertIn("final archive sha256", p_hf.stdout)
                self.assertNotIn("BUNDLED", p_hf.stdout)
                self.assertFalse((run_work / "stage3b0_r2_receipt.tgz").exists())

            p_phf = _run("bundle-partial", HASH_FAULT="rc23_out")
            self.assertEqual(p_phf.returncode, 2, p_phf.stdout)
            self.assertIn("final partial archive sha256", p_phf.stdout)
            self.assertNotIn("BUNDLED_PARTIAL", p_phf.stdout)
            self.assertFalse((run_work / "stage3b0_r2_partial_receipt.tgz").exists())

    def test_10_R2IMPL3_RI01_RI02_RI09_final_closure(self) -> None:
        """Codex COAT3B0-R2IMPL3-1213 final 3 closures (RI-01, RI-02, RI-09) + window tolerance & partial payload check."""
        suite = _make_valid_3b0_r2_suite()
        specs0 = {sp["arm_id"]: sp for sp in r2.build_stage3b0_r2_specs()}
        base_id = "S3B0R2_C36_MU50_DT36_S202"
        sp_base = specs0[base_id]
        pn_ph, dw_ph, _, _ = r2.build_stage3b_r2_phases(float(sp_base["dt_eff"]))
        scale = float(cm.SIGMA_Y * cm.D_SE * 3.0)
        W = float(s3b.W_C309)

        # RI-01: dual cum_D_coh consistency & zero-cohesion adhesion fields on w_ad==0; positive w_ad>0 still allowed
        for tag, mut in [
            ("adh_cum_d_coh_only", lambda d: d["adhesion"].__setitem__("cum_D_coh", 1e-5)),
            ("both_cum_d_coh_nonzero_w0", lambda d: (d["adhesion"].__setitem__("cum_D_coh", 1e-5), d["ledger_summary"].__setitem__("cum_D_coh", 1e-5))),
            ("adh_cum_d_coh_missing", lambda d: d["adhesion"].pop("cum_D_coh")),
            ("adh_active_particles_w0", lambda d: d["adhesion"].__setitem__("active_coh_particles_max", 1)),
            ("adh_max_e_coh_w0", lambda d: d["adhesion"].__setitem__("max_E_coh", 1e-5)),
            ("adh_w_ad_mismatch", lambda d: d["adhesion"].__setitem__("w_ad", 1e-5)),
            ("adh_w_star_mismatch", lambda d: d["adhesion"].__setitem__("w_star", 1e-5)),
            ("adh_ruptured_w0", lambda d: d["adhesion"].__setitem__("ruptured_particles_end", 1)),
            ("adh_cum_e_coh_exit_w0", lambda d: d["adhesion"].__setitem__("cum_e_coh_exit", 1e-5)),
        ]:
            rec = copy.deepcopy(suite[base_id])
            mut(rec)
            chk = r2._verify_arm_spec_and_ledger_r2(rec, sp_base, require_tcoh_20=False)
            self.assertFalse(chk["pass"], f"RI-01 failed to reject {tag}: {chk}")

        sp_3b1 = r2.build_stage3b1_r2_specs()[0]
        rec_wpos = _make_valid_r2_receipt(sp_3b1, n_attached=1, bar_theta_eps=12.0)
        rec_wpos["adhesion"].update({"cum_D_coh": 1e-6, "active_coh_particles_max": 5, "max_E_coh": 1e-6, "w_ad": float(sp_3b1["w_ad"]), "w_star": float(sp_3b1["w_star"])})
        rec_wpos["ledger_summary"]["cum_D_coh"] = 1e-6
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(rec_wpos, sp_3b1, require_tcoh_20=True)["pass"])
        rec_wpos_bad = copy.deepcopy(rec_wpos)
        rec_wpos_bad["adhesion"]["cum_D_coh"] = 2e-6
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_wpos_bad, sp_3b1, require_tcoh_20=True)["pass"])

        # RI-02 (PINCH count-based window upper bound + frozen cumsum rounding tolerance)
        n_pn, dt_pn = int(pn_ph[1]), float(pn_ph[2])
        rec_1p = copy.deepcopy(suite[base_id])
        rec_1p["blade_projection_diag"]["PINCH"].update({"n_jbn_positive": 1, "max_jbn": 0.5 * dt_pn * scale})
        rec_1p["I_pinch"] = 0.5 * dt_pn
        rec_1p["P_bar_W"] = rec_1p["I_pinch"] / W
        rec_1p["P_bar_W_half"] = rec_1p["I_pinch"] / (0.5 * W)
        rec_1p["P_bar_W_double"] = rec_1p["I_pinch"] / (2.0 * W)
        ev_1p = r2.evaluate_stage3b0_r2_suite({**suite, base_id: rec_1p})
        self.assertTrue(ev_1p["gates"]["G3B0-R2-L"], ev_1p["details"]["G3B0-R2-L"][base_id])
        self.assertEqual(ev_1p["verdict"], "3B0_R2_HOLD")

        rec_1p_bad = copy.deepcopy(rec_1p)
        rec_1p_bad["P_bar_W"] = 0.5  # 1389.56x count-based upper bound
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_1p_bad, sp_base, require_tcoh_20=False)["pass"])

        # k=625 plateau near W bound
        k_pl = int(0.45 * W / dt_pn)
        j_pl = scale * dt_pn
        ps_pl = [0.0] * (n_pn - k_pl) + [1.0] * k_pl
        rec_pl = copy.deepcopy(suite[base_id])
        rec_pl["blade_projection_diag"]["PINCH"].update({"n_jbn_positive": k_pl, "max_jbn": j_pl})
        rec_pl["I_pinch"] = float(math.fsum(p * dt_pn for p in ps_pl))
        for key, width in (("P_bar_W", W), ("P_bar_W_half", 0.5 * W), ("P_bar_W_double", 2.0 * W)):
            rec_pl[key] = s3b.s2c._exact_pinch_window_stats([dt_pn] * n_pn, ps_pl, width)["max_p_blade_window_mean_over_sy"]
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(rec_pl, sp_base, require_tcoh_20=False)["pass"])
        rec_pl_bad = copy.deepcopy(rec_pl)
        rec_pl_bad["P_bar_W"] = 0.5
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(rec_pl_bad, sp_base, require_tcoh_20=False)["pass"])

        # Frozen cumsum rounding tolerance on flat plateaus (0.5, 0.49, 0.495 -> rel diff ~2.13e-12)
        for plat in (0.5, 0.49, 0.495):
            rec_w = copy.deepcopy(suite[base_id])
            j_w = dt_pn * scale * plat
            p_w = j_w / dt_pn / scale
            ps_w = [0.0] * (n_pn // 4) + [p_w] * (n_pn - n_pn // 4)
            rec_w["blade_projection_diag"]["PINCH"].update({"n_jbn_positive": n_pn - n_pn // 4, "max_jbn": j_w})
            rec_w["I_pinch"] = float(np.sum(np.asarray(ps_w) * np.asarray([dt_pn] * n_pn)))
            for key, fac in (("P_bar_W", 1.0), ("P_bar_W_half", 0.5), ("P_bar_W_double", 2.0)):
                rec_w[key] = s3b.s2c._exact_pinch_window_stats([dt_pn] * n_pn, ps_w, fac * W)["max_p_blade_window_mean_over_sy"]
            chk_w = r2._verify_arm_spec_and_ledger_r2(rec_w, sp_base, require_tcoh_20=False)
            self.assertTrue(chk_w["pass"], f"flat plateau {plat} falsely rejected: {chk_w}")

        # RI-02 (DWELL k==1 exact sum dichotomy: second-half sum must be 0 or J)
        n_dw, dt_dw = int(dw_ph[1]), float(dw_ph[2])
        n_half = n_dw - (n_dw // 2)
        mu_p = 1e-4
        s_half = mu_p * dt_dw * scale * n_half
        j_sole = 2.0 * s_half

        def _mk_dw(k: int, peak: float, p_val: float, keep_diag: bool = True) -> dict:
            z = copy.deepcopy(suite[base_id])
            z["blade_projection_diag"]["DWELL"].update({"n_jbn_positive": k, "max_jbn": peak})
            z["P_dwell"] = p_val
            if keep_diag:
                z["dwell_second_half_diag"] = {"steps": n_half, "jbn_sum": (p_val / mu_p) * s_half}
            return z

        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(_mk_dw(1, j_sole, 0.0), sp_base, require_tcoh_20=False)["pass"])
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(_mk_dw(1, j_sole, 2.0 * mu_p), sp_base, require_tcoh_20=False)["pass"])
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(_mk_dw(2, j_sole, mu_p), sp_base, require_tcoh_20=False)["pass"])
        self.assertTrue(r2._verify_arm_spec_and_ledger_r2(_mk_dw(1, s_half, mu_p), sp_base, require_tcoh_20=False)["pass"])
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(_mk_dw(1, j_sole, mu_p, keep_diag=True), sp_base, require_tcoh_20=False)["pass"])
        self.assertFalse(r2._verify_arm_spec_and_ledger_r2(_mk_dw(1, j_sole, mu_p, keep_diag=False), sp_base, require_tcoh_20=False)["pass"])

        # RI-09 (unmeasured start refusal + newline quota refusal) & non-blocking partial payload checksum check
        if os.name == "nt":
            self.skipTest("fake-Slurm bash E2E runs on POSIX/WSL")
        sh_path = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh"
        with tempfile.TemporaryDirectory(prefix="t3b0r2_impl3_") as td:
            td_p = Path(td)
            code_copy = td_p / "code"
            fake_bin = td_p / "fake_bin"
            run_work = td_p / "run"
            out_work = td_p / "out"
            for d in (code_copy, fake_bin, run_work, out_work):
                d.mkdir()
            m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_path.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(m_pins)
            for ln in m_pins.group(1).splitlines():
                if not ln.strip():
                    continue
                _, rel = ln.strip().split(None, 1)
                dst = code_copy / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO / rel, dst)

            def _mkexe(name: str, body: str) -> None:
                p = fake_bin / name
                p.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
                p.chmod(p.stat().st_mode | stat.S_IEXEC)

            sbatch_log = td_p / "sbatch.log"
            _mkexe("sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|10/10/0/20"')
            _mkexe("squeue", 'if [ "${4:-}" = "-n" ]; then exit 0; fi; printf "%s\\n" "${QUOTA:-cpu-60 53}"')
            _mkexe("sbatch", f'echo "$@" >> "{sbatch_log}"; echo "999003"')
            _mkexe("free", 'echo "Mem: 64 2 61 0 1 61"')
            _mkexe("ps", 'exit 0')
            payload_script = td_p / "payload_tar.py"
            payload_script.write_text(
                'import copy, io, sys, tarfile\n'
                'from pathlib import Path\n'
                'p = Path(sys.argv[1])\n'
                'with tarfile.open(fileobj=io.BytesIO(p.read_bytes()), mode="r:gz") as src, tarfile.open(p, "w:gz") as dst:\n'
                '    for m in src:\n'
                '        f = src.extractfile(m) if m.isfile() else None\n'
                '        if m.name.endswith("stage3b0_r2_summary.json"):\n'
                '            pl = b\'{"verdict":"3B0_R2_HOLD"}\\n\'\n'
                '            item = copy.copy(m)\n'
                '            item.size = len(pl)\n'
                '            dst.addfile(item, io.BytesIO(pl))\n'
                '            continue\n'
                '        dst.addfile(m, f)\n',
                encoding="utf-8",
            )
            _mkexe(
                "tar",
                f'if [ "${{1:-}}" = "--owner=0" ] && [ "${{MUT_PAYLOAD:-0}}" = "1" ]; then\n'
                f'  /usr/bin/tar "$@" || exit 24\n'
                f'  "{sys.executable}" "{payload_script}" "$5" || exit 25\n'
                f'  exit 0\n'
                f'fi\n'
                f'exec /usr/bin/tar "$@"',
            )
            env_base = os.environ.copy()
            env_base.update({
                "PATH": f"{fake_bin}:/usr/bin:/bin",
                "RUN_DIR": str(run_work),
                "CODE_ROOT": str(code_copy),
                "OUT_DIR": str(out_work),
                "RUN_MODE": "slurm",
                "HOST_ROLE": "cpu_cluster",
                "PY_VENV": sys.executable,
            })

            def _run(*args: str, **ov: str) -> subprocess.CompletedProcess:
                e = dict(env_base)
                e.update(ov)
                return subprocess.run(["bash", str(sh_path), *args], env=e, capture_output=True, text=True)

            # Fresh folder: check passes, start blocked in both slurm & local modes
            self.assertEqual(_run("check").returncode, 0)
            for mode, role in (("slurm", "cpu_cluster"), ("local", "cpu_workstation")):
                p_un = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", RUN_MODE=mode, HOST_ROLE=role)
                self.assertEqual(p_un.returncode, 2, p_un.stdout)
                self.assertIn("dry-bench", p_un.stdout)
            self.assertFalse(sbatch_log.exists())

            # With OK marker: embedded newline SLURM_CPUS="7\n" blocked; valid 53+7 passes
            (run_work / ".dry_bench_last_status").write_text("OK\n", encoding="utf-8")
            p_nl = _run("start", "--confirm-first-author-go", "--confirm-dft-notified", SLURM_CPUS="7\n")
            self.assertEqual(p_nl.returncode, 2, p_nl.stdout)
            self.assertIn("invalid numeric cpu quota", p_nl.stdout)
            self.assertFalse(sbatch_log.exists())

            p_go = _run("start", "--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(p_go.returncode, 0, p_go.stdout)
            self.assertEqual(len(sbatch_log.read_text(encoding="utf-8").splitlines()), 1)

            # Non-blocking polish: bundle-partial rejects post-tar summary payload corruption & preserves prior partial archive
            for aid, rec in suite.items():
                (out_work / aid).mkdir(parents=True, exist_ok=True)
                (out_work / aid / "arm_receipt.json").write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
            self.assertEqual(r2.main(["--run-3b0-r2", "--evaluate-only", "--out", str(out_work), "--allow-no-git"]), 0)
            (out_work / base_id / "arm_receipt.json").unlink()
            self.assertEqual(_run("bundle-partial").returncode, 0)
            ptgz = run_work / "stage3b0_r2_partial_receipt.tgz"
            saved_p = hashlib.sha256(ptgz.read_bytes()).hexdigest()
            p_badp = _run("bundle-partial", MUT_PAYLOAD="1")
            self.assertEqual(p_badp.returncode, 2, p_badp.stdout)
            self.assertIn("partial post-archive verification failed", p_badp.stdout)
            self.assertEqual(hashlib.sha256(ptgz.read_bytes()).hexdigest(), saved_p)

    def test_11_R2IMPL4_RI02_window_consistency_and_I4N01_marker(self) -> None:
        """Codex COAT3B0-R2IMPL4-1213 final P1 RI-02 (PINCH 3-window consistency + k=1 exact) & P2 I4-N01 (exact OK marker)."""
        suite = _make_valid_3b0_r2_suite()
        specs0 = {sp["arm_id"]: sp for sp in r2.build_stage3b0_r2_specs()}
        base_id = "S3B0R2_C36_MU50_DT36_S202"
        sp_base = specs0[base_id]
        pn_ph, _, _, _ = r2.build_stage3b_r2_phases(float(sp_base["dt_eff"]))
        n_pn, dt_pn = int(pn_ph[1]), float(pn_ph[2])
        scale = float(cm.SIGMA_Y * cm.D_SE * 3.0)
        W = float(s3b.W_C309)

        # RI-02 upward counterexample (bands.py peak=1.2: count_bound=0.5397 >= 0.5, yet 2*M(2W)=0.4499 < 0.5)
        k_up = 625
        raw_up = [0.0] * (n_pn - k_up) + [1.0] * (k_up - 1) + [1.2]
        j_up = [p * dt_pn * scale for p in raw_up]
        p_up = [x / dt_pn / scale for x in j_up]
        rec_up = copy.deepcopy(suite[base_id])
        rec_up["blade_projection_diag"]["PINCH"].update({"n_jbn_positive": k_up, "max_jbn": max(j_up)})
        rec_up["I_pinch"] = float(math.fsum(j_up) / scale)
        for key, width in (("P_bar_W", W), ("P_bar_W_half", 0.5 * W), ("P_bar_W_double", 2.0 * W)):
            rec_up[key] = s3b.s2c._exact_pinch_window_stats([dt_pn] * n_pn, p_up, width)["max_p_blade_window_mean_over_sy"]
        chk_up_ok = r2._verify_arm_spec_and_ledger_r2(rec_up, sp_base, require_tcoh_20=False)
        self.assertTrue(chk_up_ok["pass"], f"valid nonuniform pulse rejected: {chk_up_ok}")
        chk_up_bad = r2._verify_arm_spec_and_ledger_r2({**rec_up, "P_bar_W": 0.5}, sp_base, require_tcoh_20=False)
        self.assertFalse(chk_up_bad["pass"], f"RI-02 upward bypass not rejected: {chk_up_bad}")
        self.assertIn("P_bar_W_inconsistent_with_P_bar_W_double", chk_up_bad["errors"])

        # RI-02 downward counterexamples (bounds.py k=1 & k=625: M(W)=0.55 -> 0.5 < M(W/2)/2=0.55)
        for k_dn in (1, 625):
            h_dn = 0.55 * W / (k_dn * dt_pn)
            j_dn = h_dn * dt_pn * scale
            p_dn = j_dn / dt_pn / scale
            ps_dn = [0.0] * (n_pn - k_dn) + [p_dn] * k_dn
            rec_dn = copy.deepcopy(suite[base_id])
            rec_dn["blade_projection_diag"]["PINCH"].update({"n_jbn_positive": k_dn, "max_jbn": j_dn})
            rec_dn["I_pinch"] = float(math.fsum(p * dt_pn for p in ps_dn))
            for key, width in (("P_bar_W", W), ("P_bar_W_half", 0.5 * W), ("P_bar_W_double", 2.0 * W)):
                rec_dn[key] = s3b.s2c._exact_pinch_window_stats([dt_pn] * n_pn, ps_dn, width)["max_p_blade_window_mean_over_sy"]
            self.assertTrue(r2._verify_arm_spec_and_ledger_r2(rec_dn, sp_base, require_tcoh_20=False)["pass"])
            chk_dn_bad = r2._verify_arm_spec_and_ledger_r2({**rec_dn, "P_bar_W": 0.5}, sp_base, require_tcoh_20=False)
            self.assertFalse(chk_dn_bad["pass"], f"RI-02 downward k={k_dn} bypass not rejected: {chk_dn_bad}")
            self.assertIn("P_bar_W_inconsistent_with_P_bar_W_half", chk_dn_bad["errors"])
            if k_dn == 1:
                self.assertIn("P_bar_W_mismatch_single_pinch_impulse", chk_dn_bad["errors"])

        # Additional cross-window contradictions (W > W/2, 2W > W, zero/nonzero mismatch)
        for bad_w in (
            {"P_bar_W_half": 0.40, "P_bar_W": 0.50, "P_bar_W_double": 0.45},
            {"P_bar_W_half": 0.60, "P_bar_W": 0.50, "P_bar_W_double": 0.55},
            {"P_bar_W_half": 0.50, "P_bar_W": 0.50, "P_bar_W_double": 0.0},
        ):
            chk_bw = r2._verify_arm_spec_and_ledger_r2({**suite[base_id], **bad_w}, sp_base, require_tcoh_20=False)
            self.assertFalse(chk_bw["pass"], f"cross-window contradiction accepted: {bad_w}")

        # I4-N01: exact raw "OK\n" dry-bench marker required (rejects "O K\n", "O\nK\n", "OK", "OK\r\n", etc.)
        if os.name == "nt":
            self.skipTest("fake-Slurm bash E2E runs on POSIX/WSL")
        sh_path = REPO / "docs/reviews/coating_stage3b0_r2_run_20261213/s3b0_r2_run.sh"
        with tempfile.TemporaryDirectory(prefix="t3b0r2_impl4_") as td:
            td_p = Path(td)
            code_copy = td_p / "code"
            fake_bin = td_p / "fake_bin"
            run_work = td_p / "run"
            out_work = td_p / "out"
            for d in (code_copy, fake_bin, run_work, out_work):
                d.mkdir()
            m_pins = re.search(r'PINNED_SHA256="\n(.*?)\n"', sh_path.read_text(encoding="utf-8"), re.S)
            self.assertIsNotNone(m_pins)
            for ln in m_pins.group(1).splitlines():
                if not ln.strip():
                    continue
                _, rel = ln.strip().split(None, 1)
                dst = code_copy / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(REPO / rel, dst)

            def _mkexe(name: str, body: str) -> None:
                p = fake_bin / name
                p.write_text("#!/bin/bash\n" + body + "\n", encoding="utf-8")
                p.chmod(p.stat().st_mode | stat.S_IEXEC)

            sbatch_log = td_p / "sbatch.log"
            _mkexe("sinfo", 'echo "cpu*|up|14-00:00:00|4|mix|10/10/0/20"')
            _mkexe("squeue", 'if [ "${4:-}" = "-n" ]; then exit 0; fi; echo "cpu-60 53"')
            _mkexe("sbatch", f'echo "$@" >> "{sbatch_log}"; echo "999004"')
            env_base = os.environ.copy()
            env_base.update({
                "PATH": f"{fake_bin}:/usr/bin:/bin",
                "RUN_DIR": str(run_work),
                "CODE_ROOT": str(code_copy),
                "OUT_DIR": str(out_work),
                "RUN_MODE": "slurm",
                "HOST_ROLE": "cpu_cluster",
                "PY_VENV": sys.executable,
            })

            def _run(*args: str) -> subprocess.CompletedProcess:
                return subprocess.run(["bash", str(sh_path), *args], env=env_base, capture_output=True, text=True)

            marker = run_work / ".dry_bench_last_status"
            for raw_bad in (b"O K\n", b"O\nK\n", b"OK\nFAIL\n", b"OK", b"OK\r\n", b" OK\n", b"OK\n\n", b""):
                marker.write_bytes(raw_bad)
                p_bad = _run("start", "--confirm-first-author-go", "--confirm-dft-notified")
                self.assertEqual(p_bad.returncode, 2, f"I4-N01 accepted {raw_bad!r}: {p_bad.stdout}")
                self.assertIn("dry-bench", p_bad.stdout)
            self.assertFalse(sbatch_log.exists())

            marker.write_bytes(b"OK\n")
            p_ok = _run("start", "--confirm-first-author-go", "--confirm-dft-notified")
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout)
            self.assertEqual(len(sbatch_log.read_text(encoding="utf-8").splitlines()), 1)


if __name__ == "__main__":
    unittest.main()
