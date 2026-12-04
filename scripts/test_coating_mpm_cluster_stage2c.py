#!/usr/bin/env python3
"""Comprehensive unit, parity, convergence-evaluator, and X-01 negative-resume tests for Coating 2D MPM Stage 2C."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import subprocess
import sys
import tarfile
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_cluster_stage2b as c2b  # noqa: E402
import coating_mpm_cluster_stage2c as c2c  # noqa: E402


def _make_synthetic_verified_arm(
    arm_dir: Path,
    arm_id: str,
    contract: dict,
    *,
    status: str = "COMPLETE",
    steps_done_override: int | None = None,
    p_pinch_val: float = 0.42,
    p_hold_free_val: float = 0.0,
) -> dict:
    """Create a fully valid Stage 2C arm directory matching contract (for fast unit/negative tests)."""
    arm_dir.mkdir(parents=True, exist_ok=True)
    grid = int(contract["grid"])
    se_centers = contract["se_centers0"]
    am_center = contract["am_center"]
    x, se_ids, volume = cl.seed_cluster_disks(se_centers, contract["r_se"], grid)
    n_disks = len(se_centers)
    d_se = float(contract["d_se"])
    ar0, dmin0 = c2b._grain_minor_and_ar(x, se_ids, volume, n_disks, d_se)
    cl_ar0 = float(c2c.pilot.compute_shape_metrics(x, volume, d_se)["aspect_ratio"])
    cov_p0, _ = c2c._compute_conformal_arc_deg_width(x, am_center, contract["r_am"], contract["obs_width_phys"])
    nt_p0 = c2c._count_se_touch_width(x, se_ids, n_disks, am_center, contract["r_am"], contract["obs_width_phys"])
    cov_g0, _ = c2c._compute_conformal_arc_deg_width(x, am_center, contract["r_am"], contract["obs_width_grid"])
    nt_g0 = c2c._count_se_touch_width(x, se_ids, n_disks, am_center, contract["r_am"], contract["obs_width_grid"])

    n_pinch = int(contract["n_pinch"])
    n_shear = int(contract["n_shear"])
    n_rel = int(contract["n_rel"])
    n_hold = int(contract["n_hold"])
    dt_pinch = float(contract["dt_pinch"])
    dt_shear = float(contract["dt_shear"])
    dt_rel = float(contract["dt_rel"])
    dt_hold = float(contract["dt_hold"])
    v_blade = float(contract["v_blade"])
    total_steps = int(contract["planned_steps"]) if steps_done_override is None else int(steps_done_override)

    phases = [
        ("PINCH", n_pinch, dt_pinch, 0.0, -v_blade),
        ("SHEAR", n_shear, dt_shear, v_blade, 0.0),
        ("RELEASE", n_rel, dt_rel, 0.0, v_blade),
        ("HOLD_FREE", n_hold, dt_hold, 0.0, 0.0),
    ]

    y_b = float(contract["y_blade0"])
    x_disp = 0.0
    sim_t = 0.0
    step = 0
    pinch_dts: list[float] = []
    pinch_ps: list[float] = []
    peak_p = 0.0
    peak_p_pinch_obs = 0.0
    p_last_pinch_obs = 0.0
    max_load_step = 0
    max_load_time = 0.0
    max_load_phase = "INITIAL"
    max_load_pinch_frac: float | None = None
    end_pinch_snap = None
    end_release_snap = None
    hold_steps = 0
    hold_max_p = 0.0
    min_blade_n = math.inf
    min_am_n = math.inf

    x_save = x.copy()
    de_info = None
    if status.startswith("DOMAIN_EXIT_"):
        x_save[0, 0] = 1.01
        ar_end, dmin_end = c2b._grain_minor_and_ar(x_save, se_ids, volume, n_disks, d_se)
        cl_ar_end = float(c2c.pilot.compute_shape_metrics(x_save, volume, d_se)["aspect_ratio"])
        cov_p_end, _ = c2c._compute_conformal_arc_deg_width(x_save, am_center, contract["r_am"], contract["obs_width_phys"])
        nt_p_end = c2c._count_se_touch_width(x_save, se_ids, n_disks, am_center, contract["r_am"], contract["obs_width_phys"])
        cov_g_end, _ = c2c._compute_conformal_arc_deg_width(x_save, am_center, contract["r_am"], contract["obs_width_grid"])
        nt_g_end = c2c._count_se_touch_width(x_save, se_ids, n_disks, am_center, contract["r_am"], contract["obs_width_grid"])
        flat_init = round(100.0 * (1.0 - dmin_end / max(dmin0, 1e-12)), 3)
        flat_nom = round(100.0 * (1.0 - dmin_end / d_se), 3)
    else:
        ar_end, dmin_end, cl_ar_end = ar0, dmin0, cl_ar0
        cov_p_end, nt_p_end, cov_g_end, nt_g_end = cov_p0, nt_p0, cov_g0, nt_g0
        flat_init = 0.0
        flat_nom = round(100.0 * (1.0 - dmin0 / d_se), 3)

    peak_cov_phys = cov_p0
    peak_cov_grid = cov_g0
    max_arc_phys_step = 0
    max_arc_grid_step = 0
    theta_phys_at_max = cov_p0
    theta_grid_at_max = cov_g0

    trace_path = arm_dir / "trace.csv"
    with trace_path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(c2c.STAGE2C_COLS)
        w.writerow([0, 0.0, 0.0, "INITIAL", y_b, 0.0, 0.0, 0.0, 0.0, cl_ar0, ar0, dmin0, cov_p0, nt_p0, cov_g0, nt_g0, 0.0])
        for ph, n_ph, dt_ph, vxb, vyb in phases:
            for ph_i in range(1, n_ph + 1):
                if step >= total_steps:
                    break
                step += 1
                sim_t += dt_ph
                y_b += vyb * dt_ph
                x_disp += vxb * dt_ph
                if ph == "PINCH":
                    p_bn = p_pinch_val
                elif ph == "HOLD_FREE":
                    p_bn = p_hold_free_val
                else:
                    p_bn = 0.0
                min_blade_n = min(min_blade_n, p_bn)
                min_am_n = min(min_am_n, p_bn)
                is_final_exit_row = status.startswith("DOMAIN_EXIT_") and (step == total_steps)
                r_cl = cl_ar_end if is_final_exit_row else cl_ar0
                r_ar = ar_end if is_final_exit_row else ar0
                r_dm = dmin_end if is_final_exit_row else dmin0
                r_cp = cov_p_end if is_final_exit_row else cov_p0
                r_np = nt_p_end if is_final_exit_row else nt_p0
                r_cg = cov_g_end if is_final_exit_row else cov_g0
                r_ng = nt_g_end if is_final_exit_row else nt_g0
                if p_bn > peak_p:
                    peak_p = p_bn
                    max_load_step = step
                    max_load_time = sim_t
                    max_load_phase = ph
                    theta_phys_at_max = r_cp
                    theta_grid_at_max = r_cg
                    if ph == "PINCH":
                        max_load_pinch_frac = round(
                            ((float(contract["y_blade0"]) - y_b) - 0.8 * float(contract["h_path_ref"])) / float(contract["h_clust0"]),
                            6,
                        )
                    else:
                        max_load_pinch_frac = None
                if r_cp > peak_cov_phys:
                    peak_cov_phys = r_cp
                    max_arc_phys_step = step
                if r_cg > peak_cov_grid:
                    peak_cov_grid = r_cg
                    max_arc_grid_step = step
                if ph == "PINCH":
                    pinch_dts.append(dt_ph)
                    pinch_ps.append(p_bn)
                    p_last_pinch_obs = p_bn
                    if p_bn > peak_p_pinch_obs:
                        peak_p_pinch_obs = p_bn
                    if ph_i == n_ph:
                        end_pinch_snap = {
                            "step": step,
                            "time": sim_t,
                            "y_blade": y_b,
                            "p_blade_n_over_sy": p_bn,
                            "theta_cov_phys_deg": r_cp,
                            "n_se_touch_phys": r_np,
                            "theta_cov_grid_deg": r_cg,
                            "n_se_touch_grid": r_ng,
                            "mean_grain_ar": r_ar,
                            "mean_d_minor": round(r_dm, 6),
                            "flat_pct_vs_init_discrete": round(100.0 * (1.0 - r_dm / max(dmin0, 1e-12)), 3),
                        }
                elif ph == "RELEASE" and ph_i == n_ph:
                    end_release_snap = {
                        "step": step,
                        "time": sim_t,
                        "y_blade": y_b,
                        "theta_cov_phys_deg": r_cp,
                        "n_se_touch_phys": r_np,
                        "theta_cov_grid_deg": r_cg,
                        "n_se_touch_grid": r_ng,
                        "mean_grain_ar": r_ar,
                        "mean_d_minor": round(r_dm, 6),
                        "flat_pct_vs_init_discrete": round(100.0 * (1.0 - r_dm / max(dmin0, 1e-12)), 3),
                    }
                elif ph == "HOLD_FREE":
                    hold_steps += 1
                    hold_max_p = max(hold_max_p, p_bn)
                w.writerow(
                    [step, sim_t, dt_ph, ph, y_b, x_disp / d_se, p_bn, 0.0, p_bn, r_cl, r_ar, r_dm, r_cp, r_np, r_cg, r_ng, 0.0]
                )

    trace_raw = trace_path.read_bytes()
    pinch_complete = step >= n_pinch
    release_complete = step >= n_pinch + n_shear + n_rel
    endpoint_complete = status == "COMPLETE"
    pinch_imp_obs = float(np.sum(np.asarray(pinch_ps, dtype=float) * np.asarray(pinch_dts, dtype=float))) if pinch_dts else 0.0
    pinch_work_obs = pinch_imp_obs * v_blade / d_se
    imp_c25_obs, cov_c25 = c2c._compute_pinch_impulse_common_interval(pinch_dts, pinch_ps, float(contract["t_common_25"]))
    w_stats = c2c._exact_pinch_window_stats(pinch_dts, pinch_ps, float(contract["w_win"]))

    if status.startswith("DOMAIN_EXIT_"):
        de_info = {
            "exit_phase": status.replace("DOMAIN_EXIT_", ""),
            "exit_step": step + 1,
            "exit_reason": "synthetic left supported grid",
            "x_bounds": [round(float(x_save[:, 0].min()), 6), round(float(x_save[:, 0].max()), 6)],
            "y_bounds": [round(float(x_save[:, 1].min()), 6), round(float(x_save[:, 1].max()), 6)],
        }

    npz_path = arm_dir / "final_state.npz"
    np.savez_compressed(
        npz_path,
        se_x=x_save,
        se_ids=se_ids,
        se_vol=volume,
        se_centers0=se_centers,
        am_x=am_center,
        am_r=np.array([contract["r_am"]]),
    )
    res_obj = {
        "label": c2c.LABEL,
        "study_scope": c2c.STUDY_SCOPE,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "registration": c2c.REGISTRATION,
        "schedule_mode": contract["schedule_mode"],
        "spec_sha256": contract["spec_sha256"],
        "arm_id": arm_id,
        "contact": contract["contact"],
        "seed": contract["seed"],
        "status": status,
        "endpoint_complete": endpoint_complete,
        "pinch_complete": pinch_complete,
        "release_complete": release_complete,
        "time_limit_hit": status == "TIME_LIMIT",
        "domain_exit": de_info,
        "has_step_override": contract["has_step_override"],
        "n_steps_override": contract["n_steps_override"],
        "limit_s": contract["limit_s"],
        "n_se_disks": n_disks,
        "n_se_points": len(x_save),
        "r_am_over_r_se": 6.0,
        "cells": contract["cells"],
        "grid": grid,
        "grid_ref": contract["grid_ref"],
        "x_shift_phys": contract["x_shift_phys"],
        "x_shift_cells": contract["x_shift_cells"],
        "min_am_surface_gap": round(float(contract["min_am_surface_gap"]), 7),
        "se_centers0_sha256": contract["se_centers0_sha256"],
        "pinch_frac": contract["pinch_frac"],
        "shear_over_d": contract["shear_over_d"],
        "mu": contract["mu"],
        "dt_scale": contract["dt_scale"],
        "dt_cfl": float(contract["dt_cfl"]),
        "dt_nominal": float(contract["dt_nominal"]),
        "dt_pinch": float(contract["dt_pinch"]),
        "dt_shear": float(contract["dt_shear"]),
        "dt_rel": float(contract["dt_rel"]),
        "dt_hold": float(contract["dt_hold"]),
        "n_pinch_planned": n_pinch,
        "n_shear_planned": n_shear,
        "n_rel_planned": n_rel,
        "n_hold_planned": n_hold,
        "planned_steps": int(contract["planned_steps"]),
        "y_blade0": round(float(contract["y_blade0"]), 7),
        "y_pinch_end": round(float(contract["y_pinch_end"]), 7),
        "y_rel_target": round(float(contract["y_rel_target"]), 7),
        "pinch_travel_actual": round(float(contract["pinch_travel_actual"]), 6),
        "shear_travel_actual": round(float(contract["shear_travel_actual"]), 6),
        "rel_travel_actual": round(float(contract["rel_travel_actual"]), 6),
        "t_hold_free_planned": round(float(contract["t_hold_free"]), 6),
        "obs_width_phys": round(float(contract["obs_width_phys"]), 7),
        "obs_width_grid": round(float(contract["obs_width_grid"]), 7),
        "steps_done": step,
        "sim_time_end": sim_t,
        "dup_steps": 0,
        "nonfinite_count": 0,
        "force_norm_denom": "sigma_y * 3 * D_SE",
        "elapsed_s": 0.01,
        "peak_p_blade_over_sy": peak_p,
        "peak_p_blade_pinch_observed_over_sy": peak_p_pinch_obs,
        "peak_p_blade_pinch_over_sy": peak_p_pinch_obs if pinch_complete else None,
        "max_load_step": max_load_step,
        "max_load_time": max_load_time,
        "max_load_phase": max_load_phase,
        "max_load_pinch_frac": max_load_pinch_frac,
        "p_blade_last_pinch_observed_over_sy": p_last_pinch_obs,
        "p_blade_at_pinch_end_over_sy": p_last_pinch_obs if pinch_complete else None,
        "window_duration": w_stats["window_duration"],
        "window_full_coverage": w_stats["window_full_coverage"],
        "max_p_blade_window_mean_over_sy": w_stats["max_p_blade_window_mean_over_sy"],
        "max_window_start_time": w_stats["max_window_start_time"],
        "max_window_end_time": w_stats["max_window_end_time"],
        "p_blade_pinch_tail_mean_over_sy": (
            w_stats["p_blade_pinch_tail_mean_over_sy"] if (pinch_complete and w_stats["window_full_coverage"]) else None
        ),
        "pinch_impulse_observed": pinch_imp_obs,
        "pinch_impulse_total": pinch_imp_obs if pinch_complete else None,
        "pinch_impulse_common_25_observed": imp_c25_obs,
        "pinch_impulse_common_25": imp_c25_obs if cov_c25 else None,
        "pinch_impulse_common_25_covered": cov_c25,
        "pinch_work_observed_norm": pinch_work_obs,
        "pinch_work_norm": pinch_work_obs if pinch_complete else None,
        "min_blade_n_over_sy": 0.0 if math.isinf(min_blade_n) else min_blade_n,
        "min_am_n_over_sy": 0.0 if math.isinf(min_am_n) else min_am_n,
        "theta_cov_phys_at_max_load_deg": theta_phys_at_max,
        "theta_cov_grid_at_max_load_deg": theta_grid_at_max,
        "theta_cov_phys_whole_trace_max_deg": peak_cov_phys,
        "theta_cov_grid_whole_trace_max_deg": peak_cov_grid,
        "max_arc_phys_step": max_arc_phys_step,
        "max_arc_grid_step": max_arc_grid_step,
        "end_of_pinch_snapshot": end_pinch_snap,
        "end_of_release_snapshot": end_release_snap,
        "hold_free_steps_done": hold_steps,
        "hold_free_max_p_blade_over_sy": hold_max_p,
        "hold_free_contact_free": bool(hold_steps > 0 and hold_max_p == 0.0),
        "cluster_ar_initial": cl_ar0,
        "cluster_ar_final": cl_ar_end,
        "mean_grain_ar_initial": ar0,
        "mean_grain_ar_final": ar_end,
        "mean_d_minor_initial": round(dmin0, 6),
        "mean_d_minor_final": round(dmin_end, 6),
        "flat_pct_vs_init_discrete": flat_init,
        "flat_pct_vs_nominal_d_se": flat_nom,
        "theta_cov_phys_final_deg": cov_p_end,
        "theta_cov_grid_final_deg": cov_g_end,
        "n_se_touch_phys_final": nt_p_end,
        "n_se_touch_grid_final": nt_g_end,
        "sources": contract["pinned_sources"],
        "code_hashes": contract["code_hashes"],
        "trace_sha256": hashlib.sha256(trace_raw).hexdigest(),
    }
    res_bytes = (json.dumps(res_obj, indent=2) + "\n").encode("utf-8")
    (arm_dir / "result.json").write_bytes(res_bytes)
    rcpt = {
        "arm_id": arm_id,
        "label": c2c.LABEL,
        "study_scope": c2c.STUDY_SCOPE,
        "registration": c2c.REGISTRATION,
        "spec_sha256": contract["spec_sha256"],
        "status": status,
        "endpoint_complete": endpoint_complete,
        "pinch_complete": pinch_complete,
        "release_complete": release_complete,
        "trace_sha256": res_obj["trace_sha256"],
        "result_sha256": hashlib.sha256(res_bytes).hexdigest(),
        "final_state_sha256": hashlib.sha256(npz_path.read_bytes()).hexdigest(),
        "rows": step + 1,
        "dup_steps": 0,
        "nonfinite_count": 0,
    }
    (arm_dir / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")
    return res_obj


class TestCoatingClusterStage2C(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.eng = cl.load_engine(REPO)

    def test_01_matrix_and_b01_b02_geometry_path_locks(self) -> None:
        specs = c2c.build_stage2c_specs(Path("."))
        self.assertEqual(len(specs), 36)
        self.assertEqual(len({s["arm_id"] for s in specs}), 36)
        by_block: dict[str, int] = {}
        for s in specs:
            by_block[s["block"]] = by_block.get(s["block"], 0) + 1
        self.assertEqual(
            by_block,
            {
                "A1_GRID_S202": 12,
                "A2_GRID_S101": 12,
                "B1_DT_12C_S202": 4,
                "B2_DT_24C_S202": 4,
                "C_DEPTH_12C_S202": 4,
            },
        )
        self.assertTrue(all(s["cells"] == 24 and math.isclose(s["dt_scale"], 0.5) for s in specs[:4]))
        self.assertEqual(c2c.DEFAULT_ARM_LIMIT_S, 32400.0)

        for seed in (101, 202):
            ref = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=seed, cells=12, dt_scale=1.0, engine=self.eng
            )
            for cells, exp_shift in ((12, -30), (18, -45), (24, -60)):
                for dt_scale in (1.0, 0.5):
                    c = c2c._expected_arm_contract(
                        contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=seed, cells=cells, dt_scale=dt_scale, engine=self.eng
                    )
                    self.assertEqual(c["x_shift_cells"], exp_shift)
                    self.assertEqual(c["se_centers0_sha256"], ref["se_centers0_sha256"])
                    self.assertAlmostEqual(c["min_am_surface_gap"], ref["min_am_surface_gap"], places=14)
                    self.assertAlmostEqual(c["y_blade0"], ref["y_blade0"], places=14)
                    self.assertAlmostEqual(c["y_pinch_end"], ref["y_pinch_end"], places=14)
                    self.assertAlmostEqual(c["y_rel_target"], ref["y_rel_target"], places=14)
                    self.assertAlmostEqual(c["t_pinch"], ref["t_pinch"], places=14)
                    self.assertAlmostEqual(c["t_shear"], ref["t_shear"], places=14)
                    self.assertAlmostEqual(c["t_rel"], ref["t_rel"], places=14)
                    self.assertAlmostEqual(c["t_hold_free"], ref["t_hold_free"], places=14)
                    self.assertLessEqual(c["dt_pinch"], c["dt_nominal"] + 1e-15)
                    self.assertLessEqual(c["dt_shear"], c["dt_nominal"] + 1e-15)
                    self.assertLessEqual(c["dt_rel"], c["dt_nominal"] + 1e-15)
                    self.assertLessEqual(c["dt_hold"], c["dt_nominal"] + 1e-15)
                    self.assertAlmostEqual(c["pinch_travel_actual"], c["u_pinch"], places=13)
                    self.assertAlmostEqual(c["shear_travel_actual"], c["u_shear"], places=13)
                    self.assertAlmostEqual(c["rel_travel_actual"], c["u_rel"], places=13)
                    if seed == 202 and cells == 24 and math.isclose(dt_scale, 0.5):
                        self.assertEqual(c["planned_steps"], 65392)

        with self.assertRaises(ValueError):
            c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=16, dt_scale=1.0, engine=self.eng
            )

        c25 = c2c._expected_arm_contract(contact="F", pinch_frac=0.25, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        c40 = c2c._expected_arm_contract(contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        c55 = c2c._expected_arm_contract(contact="F", pinch_frac=0.55, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        self.assertAlmostEqual(c25["y_rel_target"], c40["y_rel_target"], places=14)
        self.assertAlmostEqual(c40["y_rel_target"], c55["y_rel_target"], places=14)
        self.assertGreater(c25["y_rel_target"], c25["y_blade0"])
        self.assertAlmostEqual(c25["t_hold_free"], c40["t_hold_free"], places=14)
        self.assertAlmostEqual(c40["t_hold_free"], c55["t_hold_free"], places=14)

    def test_02_exact_continuous_window_supremum_s2c02_and_common_interval(self) -> None:
        # S2C-02 counterexample 1: [0, 2, 1, 0] on unit steps with W=1.5 -> exact continuous peak is 5/3 on [1.0, 2.5]!
        st_ex1 = c2c._exact_pinch_window_stats([1.0, 1.0, 1.0, 1.0], [0.0, 2.0, 1.0, 0.0], 1.5)
        self.assertTrue(st_ex1["window_full_coverage"])
        self.assertAlmostEqual(st_ex1["max_p_blade_window_mean_over_sy"], 5.0 / 3.0, places=12)
        self.assertAlmostEqual(st_ex1["max_window_start_time"], 1.0, places=12)
        self.assertAlmostEqual(st_ex1["max_window_end_time"], 2.5, places=12)
        self.assertAlmostEqual(st_ex1["p_blade_pinch_tail_mean_over_sy"], 1.0 / 3.0, places=12)

        # S2C-02 counterexample 2: Registered non-integer W/dt (~218.16266844) flipping 5% gate!
        c12 = c2c._expected_arm_contract(
            contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng
        )
        dt1 = float(c12["dt_pinch"])
        w_win = float(c12["w_win"])
        ratio_w_dt = w_win / dt1
        self.assertGreater(ratio_w_dt - math.floor(ratio_w_dt), 0.1)
        # Construct step block: 218 full steps at 1.0 + 1 step at 2.0 (right-aligned misses full 2.0 step; left-aligned captures it!)
        n_hi = int(math.floor(ratio_w_dt))
        dts_reg = [dt1] * 300
        ps_reg = [0.0] * 300
        ps_reg[20] = 2.0  # leading spike at left edge of window [20*dt1, 20*dt1 + w_win]
        for idx in range(21, 21 + n_hi):
            ps_reg[idx] = 1.0
        st_reg = c2c._exact_pinch_window_stats(dts_reg, ps_reg, w_win)
        # Exact continuous integral over [20*dt1, 20*dt1 + w_win]: 2.0*dt1 + 1.0*(w_win - dt1) = w_win + dt1 -> mean = 1 + dt1/w_win
        exp_exact = 1.0 + dt1 / w_win
        self.assertAlmostEqual(st_reg["max_p_blade_window_mean_over_sy"], exp_exact, places=12)
        # Verify 5% gate classification on BOTH sides of 5% with exact peak
        ref_below = exp_exact / 1.049  # rel = (exp - ref)/ref? Pair formula is |x_dt05 - x_dt1|/|x_dt05|
        self.assertEqual(c2c._eval_pair_dt_scalar(exp_exact, exp_exact / 0.951)["status"], "DT_STABLE_LE_5PCT")
        self.assertEqual(c2c._eval_pair_dt_scalar(exp_exact, exp_exact / 0.949)["status"], "DT_SENSITIVE_GT_5PCT")

        # Nonuniform dt piecewise check + uncovered window + partial common interval
        st_nu = c2c._exact_pinch_window_stats([1.0, 2.0, 1.5], [1.0, 4.0, 2.0], 2.0)
        self.assertTrue(st_nu["window_full_coverage"])
        self.assertAlmostEqual(st_nu["max_p_blade_window_mean_over_sy"], 4.0, places=12)
        self.assertAlmostEqual(st_nu["p_blade_pinch_tail_mean_over_sy"], 2.5, places=12)

        st_short = c2c._exact_pinch_window_stats([0.5, 0.5], [3.0, 3.0], 2.0)
        self.assertFalse(st_short["window_full_coverage"])
        self.assertIsNone(st_short["max_p_blade_window_mean_over_sy"])
        self.assertIsNone(st_short["p_blade_pinch_tail_mean_over_sy"])

        imp, cov = c2c._compute_pinch_impulse_common_interval([1.0, 2.0, 1.5], [1.0, 4.0, 2.0], 2.25)
        self.assertTrue(cov)
        self.assertAlmostEqual(imp, 6.0, places=12)

    def test_03_legacy_stage2b_parity_dt1_g200(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_par_") as td:
            for contact in ("S", "F"):
                out_2b = Path(td) / f"2b_{contact}"
                out_2c = Path(td) / f"2c_{contact}"
                r2b = c2b.run_cluster_arm_seeded(
                    self.eng,
                    f"PAR_{contact}",
                    contact=contact,
                    pinch_frac=0.40,
                    shear_over_d=1.20,
                    mu=0.5,
                    seed=202,
                    cells=12,
                    out=out_2b,
                    n_steps_override=3,
                    x_shift_cells=0,
                )
                r2c = c2c.run_cluster_arm_stage2c(
                    self.eng,
                    f"PAR_{contact}",
                    contact=contact,
                    pinch_frac=0.40,
                    shear_over_d=1.20,
                    mu=0.5,
                    seed=202,
                    cells=12,
                    dt_scale=1.0,
                    x_shift_phys=0.0,
                    schedule_mode="legacy_stage2b",
                    out=out_2c,
                    n_steps_override=3,
                )
                self.assertEqual(r2b["steps_done"], r2c["steps_done"])
                self.assertAlmostEqual(r2b["peak_p_blade_over_sy"], r2c["peak_p_blade_over_sy"], delta=1e-13)
                self.assertAlmostEqual(r2b["mean_grain_ar_final"], r2c["mean_grain_ar_final"], delta=1e-13)
                self.assertAlmostEqual(r2b["cluster_ar_final"], r2c["cluster_ar_final"], delta=1e-13)
                self.assertAlmostEqual(r2b["theta_cov_final_deg"], r2c["theta_cov_grid_final_deg"], delta=1e-12)
                with np.load(out_2b / "final_state.npz") as d2b, np.load(out_2c / "final_state.npz") as d2c:
                    np.testing.assert_allclose(d2b["se_x"], d2c["se_x"], rtol=0.0, atol=1e-13)

    def test_04_live_smoke_stage2c_exact_and_check_only_cli(self) -> None:
        buf = io.StringIO()
        with mock.patch("sys.stdout", buf):
            rc = c2c.main(["CHECK_ONLY"])
        self.assertEqual(rc, 0)
        ck = json.loads(buf.getvalue())
        self.assertEqual(ck["n_arms_planned"], 36)
        self.assertEqual(ck["default_arm_limit_s"], 32400.0)
        self.assertEqual(ck["mpm_steps"], 0)
        self.assertTrue(ck["continuous_geometry_grid_invariance_ok"])
        self.assertFalse(ck["physics_result"])
        self.assertFalse(ck["stage3_go"])
        self.assertFalse(ck["three_dimensional_go"])
        for v in ck["thread_env"].values():
            self.assertEqual(v, "1")

        with tempfile.TemporaryDirectory(prefix="ct2c_smk_") as td:
            for contact in ("S", "F"):
                arm_dir = Path(td) / f"SMOKE_{contact}"
                r = c2c.run_cluster_arm_stage2c(
                    self.eng,
                    f"SMOKE_{contact}",
                    contact=contact,
                    pinch_frac=0.40,
                    shear_over_d=1.20,
                    mu=0.5,
                    seed=202,
                    cells=12,
                    dt_scale=1.0,
                    out=arm_dir,
                    n_steps_override=2,
                )
                self.assertEqual(r["status"], "COMPLETE")
                self.assertTrue(r["endpoint_complete"])
                self.assertTrue(r["pinch_complete"])
                self.assertTrue(r["release_complete"])
                self.assertEqual(r["steps_done"], 8)
                self.assertEqual(r["hold_free_steps_done"], 2)
                self.assertIsNotNone(r["end_of_pinch_snapshot"])
                self.assertIsNotNone(r["end_of_release_snapshot"])
                self.assertIn("mean_d_minor", r["end_of_release_snapshot"])
                self.assertGreaterEqual(r["min_blade_n_over_sy"], 0.0)
                self.assertGreaterEqual(r["min_am_n_over_sy"], 0.0)
                self.assertFalse(r["physics_result"])
                c = c2c._expected_arm_contract(
                    contact=contact,
                    pinch_frac=0.40,
                    shear_over_d=1.20,
                    mu=0.5,
                    seed=202,
                    cells=12,
                    dt_scale=1.0,
                    engine=self.eng,
                    n_steps_override=2,
                )
                self.assertIsNotNone(c2c._try_load_verified_arm(arm_dir, f"SMOKE_{contact}", contract=c))

    def test_05_evaluator_qb3_s2c01_s2c05_and_free_residual_gating(self) -> None:
        def _arm(
            aid: str,
            p: float,
            imp: float,
            win: float,
            *,
            status: str = "COMPLETE",
            pinch_ok: bool = True,
            c25_ok: bool = True,
            rel_ok: bool = True,
            ep_ok: bool = True,
            hf_free: bool = True,
        ) -> dict:
            return {
                "arm_id": aid,
                "status": status,
                "pinch_complete": pinch_ok,
                "pinch_impulse_common_25_covered": c25_ok,
                "release_complete": rel_ok,
                "endpoint_complete": ep_ok,
                "hold_free_contact_free": hf_free,
                "hold_free_max_p_blade_over_sy": 0.0 if hf_free else 0.01,
                "y_pinch_end": 0.502,
                "y_rel_target": 0.5985,
                "peak_p_blade_pinch_over_sy": p if pinch_ok else None,
                "peak_p_blade_pinch_observed_over_sy": p,
                "max_load_pinch_frac": 0.25 if pinch_ok else None,
                "p_blade_at_pinch_end_over_sy": p if pinch_ok else None,
                "p_blade_last_pinch_observed_over_sy": p,
                "p_blade_pinch_tail_mean_over_sy": win if pinch_ok else None,
                "pinch_impulse_total": imp if pinch_ok else None,
                "pinch_impulse_observed": imp,
                "pinch_impulse_common_25": imp * 0.5 if c25_ok else None,
                "pinch_impulse_common_25_observed": imp * 0.5,
                "pinch_work_norm": imp * 0.1 if pinch_ok else None,
                "pinch_work_observed_norm": imp * 0.1,
                "max_p_blade_window_mean_over_sy": win,
                "theta_cov_phys_at_max_load_deg": 35.0,
                "theta_cov_grid_at_max_load_deg": 34.0,
                "theta_cov_phys_whole_trace_max_deg": 38.0,
                "end_of_pinch_snapshot": {"step": 100} if pinch_ok else None,
                "end_of_release_snapshot": {"step": 300} if rel_ok else None,
                "mean_grain_ar_final": 1.25,
                "flat_pct_vs_init_discrete": 8.0,
                "theta_cov_phys_final_deg": 10.0,
                "theta_cov_grid_final_deg": 9.0,
                "n_se_touch_phys_final": 0,
                "n_se_touch_grid_final": 0,
            }

        # S2C-01: Early PINCH exit (DOMAIN_EXIT_PINCH at step 5) -> completed depth columns MUST be None, *_observed preserved!
        # PINCH-complete / RELEASE-exit -> completed PINCH columns preserved, RELEASE/final columns None!
        # Complete arm with HOLD_FREE recontact (hf_free=False) -> final kept, free_residual_* MUST be None!
        arms_depth = {
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm(
                "C2C_F_S202_C12_MU50_DT10_PF40",
                0.42,
                0.001887,
                0.0,
                status="DOMAIN_EXIT_PINCH",
                pinch_ok=False,
                c25_ok=False,
                rel_ok=False,
                ep_ok=False,
                hf_free=False,
            ),
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm(
                "C2C_S_S202_C12_MU50_DT10_PF40",
                0.61,
                1.05,
                0.55,
                status="DOMAIN_EXIT_RELEASE",
                pinch_ok=True,
                c25_ok=True,
                rel_ok=False,
                ep_ok=False,
                hf_free=False,
            ),
            "C2C_F_S202_C12_MU50_DT10_PF25": _arm(
                "C2C_F_S202_C12_MU50_DT10_PF25",
                0.20,
                0.35,
                0.18,
                status="COMPLETE",
                pinch_ok=True,
                c25_ok=True,
                rel_ok=True,
                ep_ok=True,
                hf_free=False,  # recontact 0.01 during HOLD_FREE
            ),
        }
        ev_d = c2c.evaluate_stage2c_results(arms_depth)
        row_f40 = ev_d["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["F"]
        self.assertFalse(row_f40["pinch_complete"])
        self.assertFalse(row_f40["pinch_impulse_common_25_covered"])
        self.assertIsNone(row_f40["peak_p_blade_pinch_over_sy"])
        self.assertIsNone(row_f40["p_blade_at_pinch_end_over_sy"])
        self.assertIsNone(row_f40["pinch_impulse_total"])
        self.assertIsNone(row_f40["pinch_impulse_common_25"])
        self.assertIsNone(row_f40["pinch_work_norm"])
        self.assertAlmostEqual(row_f40["p_blade_last_pinch_observed_over_sy"], 0.42)
        self.assertAlmostEqual(row_f40["pinch_impulse_observed"], 0.001887)

        row_s40 = ev_d["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["S"]
        self.assertTrue(row_s40["pinch_complete"])
        self.assertFalse(row_s40["release_complete"])
        self.assertAlmostEqual(row_s40["p_blade_at_pinch_end_over_sy"], 0.61)
        self.assertAlmostEqual(row_s40["pinch_impulse_total"], 1.05)
        self.assertIsNone(row_s40["end_of_release_snapshot"])
        self.assertIsNone(row_s40["flat_pct_vs_init_discrete"])

        row_f25 = ev_d["pinch_depth_sensitivity_s202_12c_mu05"]["pf25"]["F"]
        self.assertTrue(row_f25["endpoint_complete"])
        self.assertFalse(row_f25["hold_free_contact_free"])
        self.assertFalse(row_f25["free_residual_eligible"])
        self.assertAlmostEqual(row_f25["flat_pct_vs_init_discrete"], 8.0)
        self.assertIsNone(row_f25["free_residual_flat_pct_vs_init_discrete"])
        self.assertIsNone(row_f25["free_residual_mean_grain_ar"])

        # S2C-05: Closed 5% boundary — exact decimal 2.10 vs 2.00 (0.050000000000000044) MUST be STABLE!
        self.assertEqual(c2c._eval_pair_dt_scalar(2.10, 2.00)["status"], "DT_STABLE_LE_5PCT")
        self.assertEqual(c2c._eval_pair_dt_scalar(1.05, 1.00)["status"], "DT_STABLE_LE_5PCT")
        self.assertEqual(c2c._eval_pair_dt_scalar(2.00 * (1.05 - 1e-8), 2.00)["status"], "DT_STABLE_LE_5PCT")
        self.assertEqual(c2c._eval_pair_dt_scalar(2.00 * (1.05 + 1e-8), 2.00)["status"], "DT_SENSITIVE_GT_5PCT")
        self.assertEqual(c2c._eval_triplet_scalar(2.30, 2.10, 2.00)["status"], "STABLE_MONOTONE_LE_5PCT")
        self.assertEqual(c2c._eval_triplet_scalar(2.30, 2.00 * (1.05 + 1e-8), 2.00)["status"], "DRIFT_OR_NONMONOTONE")

        # Simultaneous 15% drift -> DRIFT_OR_UNCONVERGED; valid monotone <=5% -> STABLE; ordering reversal -> ORDERING_REVERSED
        arms_drift = {
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm("C2C_S_S202_C12_MU50_DT10_PF40", 0.60, 1.0, 0.55),
            "C2C_S_S202_C18_MU50_DT10_PF40": _arm("C2C_S_S202_C18_MU50_DT10_PF40", 0.69, 1.15, 0.6325),
            "C2C_S_S202_C24_MU50_DT10_PF40": _arm("C2C_S_S202_C24_MU50_DT10_PF40", 0.7935, 1.3225, 0.727375),
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm("C2C_F_S202_C12_MU50_DT10_PF40", 0.24, 0.40, 0.22),
            "C2C_F_S202_C18_MU50_DT10_PF40": _arm("C2C_F_S202_C18_MU50_DT10_PF40", 0.276, 0.46, 0.253),
            "C2C_F_S202_C24_MU50_DT10_PF40": _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.3174, 0.529, 0.29095),
        }
        self.assertEqual(
            c2c.evaluate_stage2c_results(arms_drift)["grid_convergence_triplets"]["s202_mu50"]["primary_peak_pinch"]["verdict"],
            "DRIFT_OR_UNCONVERGED",
        )

        arms_ok = {
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm("C2C_S_S202_C12_MU50_DT10_PF40", 0.600, 1.000, 0.500),
            "C2C_S_S202_C18_MU50_DT10_PF40": _arm("C2C_S_S202_C18_MU50_DT10_PF40", 0.630, 1.040, 0.520),
            "C2C_S_S202_C24_MU50_DT10_PF40": _arm("C2C_S_S202_C24_MU50_DT10_PF40", 0.640, 1.055, 0.528, ep_ok=False, rel_ok=False),
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm("C2C_F_S202_C12_MU50_DT10_PF40", 0.230, 0.380, 0.200),
            "C2C_F_S202_C18_MU50_DT10_PF40": _arm("C2C_F_S202_C18_MU50_DT10_PF40", 0.250, 0.400, 0.212),
            "C2C_F_S202_C24_MU50_DT10_PF40": _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.256, 0.408, 0.216),
            "C2C_S_S202_C24_MU50_DT05_PF40": _arm("C2C_S_S202_C24_MU50_DT05_PF40", 0.648, 1.060, 0.530),
            "C2C_F_S202_C24_MU50_DT05_PF40": _arm("C2C_F_S202_C24_MU50_DT05_PF40", 0.260, 0.412, 0.218),
        }
        ev_ok = c2c.evaluate_stage2c_results(arms_ok)
        self.assertEqual(
            ev_ok["grid_convergence_triplets"]["s202_mu50"]["primary_peak_pinch"]["verdict"],
            "PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS",
        )
        self.assertEqual(
            ev_ok["timestep_convergence_pairs_s202"]["s202_c24_mu50"]["peak_p_blade_pinch_over_sy"]["verdict"],
            "DT_STABLE_ON_PAIR",
        )

    def test_06_x01_negative_resume_and_s2c03_full_field_tamper_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_neg_") as td:
            base = Path(td) / "ARM1"
            c_ok = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng, n_steps_override=2
            )
            _make_synthetic_verified_arm(base, "ARM1", c_ok)
            self.assertIsNotNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))

            # (a) Different contract parameters -> REJECTED!
            for kw in ({"mu": 0.0}, {"cells": 18}, {"seed": 101}, {"dt_scale": 0.5}, {"pinch_frac": 0.25}, {"limit_s": 1000.0}):
                params = dict(
                    contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, limit_s=c2c.DEFAULT_ARM_LIMIT_S, engine=self.eng, n_steps_override=2
                )
                params.update(kw)
                c_diff = c2c._expected_arm_contract(**params)
                self.assertIsNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_diff), f"failed to reject {kw}")

            # (b) S2C-03 counterexamples + scalar tampers even WITH recomputed receipt result_sha256 -> ALL REJECTED!
            orig_res_bytes = (base / "result.json").read_bytes()
            orig_rcpt_bytes = (base / "receipt.json").read_bytes()

            def _apply_tamper(mutator) -> None:
                ro = json.loads(orig_res_bytes.decode("utf-8"))
                mutator(ro)
                rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
                (base / "result.json").write_bytes(rb)
                rc = json.loads(orig_rcpt_bytes.decode("utf-8"))
                rc["result_sha256"] = hashlib.sha256(rb).hexdigest()
                (base / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")

            tampers = [
                ("y_rel_target=9.0", lambda r: r.__setitem__("y_rel_target", 9.0)),
                ("y_pinch_end=0.99", lambda r: r.__setitem__("y_pinch_end", 0.99)),
                ("max_load_pinch_frac=99.0", lambda r: r.__setitem__("max_load_pinch_frac", 99.0)),
                ("rel_snap_flat=888", lambda r: r["end_of_release_snapshot"].__setitem__("flat_pct_vs_init_discrete", 888.0)),
                ("pinch_snap_flat=777", lambda r: r["end_of_pinch_snapshot"].__setitem__("flat_pct_vs_init_discrete", 777.0)),
                ("mean_grain_ar_final=9.25", lambda r: r.__setitem__("mean_grain_ar_final", 9.25)),
                ("flat_pct_vs_init=55.0", lambda r: r.__setitem__("flat_pct_vs_init_discrete", 55.0)),
                ("peak_p_blade_pinch=0.99", lambda r: r.__setitem__("peak_p_blade_pinch_over_sy", 0.99)),
                ("peak_p_overflow", lambda r: r.__setitem__("peak_p_blade_pinch_over_sy", 10**400)),
                ("pinch_impulse_total=99.0", lambda r: r.__setitem__("pinch_impulse_total", 99.0)),
                ("physics_result=True", lambda r: r.__setitem__("physics_result", True)),
                ("dup_steps=False", lambda r: r.__setitem__("dup_steps", False)),
                ("n_se_touch_phys_final=7", lambda r: r.__setitem__("n_se_touch_phys_final", 7)),
            ]
            for label, mut in tampers:
                _apply_tamper(mut)
                self.assertIsNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok), f"failed to reject tamper {label}")
            (base / "result.json").write_bytes(orig_res_bytes)
            (base / "receipt.json").write_bytes(orig_rcpt_bytes)
            self.assertIsNotNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))

            # (c) Single-row trace y_blade tamper with re-hashed trace/result/receipt -> REJECTED!
            orig_trace_bytes = (base / "trace.csv").read_bytes()
            t_lines = orig_trace_bytes.decode("utf-8").splitlines()
            r1 = t_lines[2].split(",")
            r1[4] = str(float(r1[4]) + 0.01)
            t_lines[2] = ",".join(r1)
            bad_trace = ("\n".join(t_lines) + "\n").encode("utf-8")
            (base / "trace.csv").write_bytes(bad_trace)
            ro = json.loads(orig_res_bytes.decode("utf-8"))
            ro["trace_sha256"] = hashlib.sha256(bad_trace).hexdigest()
            rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
            (base / "result.json").write_bytes(rb)
            rc = json.loads(orig_rcpt_bytes.decode("utf-8"))
            rc["trace_sha256"] = ro["trace_sha256"]
            rc["result_sha256"] = hashlib.sha256(rb).hexdigest()
            (base / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")
            self.assertIsNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))
            (base / "trace.csv").write_bytes(orig_trace_bytes)
            (base / "result.json").write_bytes(orig_res_bytes)
            (base / "receipt.json").write_bytes(orig_rcpt_bytes)

            # (d) Truncated COMPLETE, forged DOMAIN_EXIT, TIME_LIMIT handling, and live TIME_LIMIT quarantine
            trunc_dir = Path(td) / "ARM_TRUNC"
            _make_synthetic_verified_arm(trunc_dir, "ARM_TRUNC", c_ok, status="COMPLETE", steps_done_override=5)
            self.assertIsNone(c2c._try_load_verified_arm(trunc_dir, "ARM_TRUNC", contract=c_ok))

            fake_de = Path(td) / "ARM_FAKEDE"
            _make_synthetic_verified_arm(fake_de, "ARM_FAKEDE", c_ok, status="DOMAIN_EXIT_RELEASE", steps_done_override=5)
            self.assertIsNotNone(c2c._try_load_verified_arm(fake_de, "ARM_FAKEDE", contract=c_ok))
            with np.load(fake_de / "final_state.npz") as d:
                se_x_in = d["se_x"].copy()
                se_x_in[0, 0] = 0.35
                np.savez_compressed(
                    fake_de / "final_state.npz",
                    se_x=se_x_in, se_ids=d["se_ids"], se_vol=d["se_vol"],
                    se_centers0=d["se_centers0"], am_x=d["am_x"], am_r=d["am_r"],
                )
            rc = json.loads((fake_de / "receipt.json").read_text(encoding="utf-8"))
            rc["final_state_sha256"] = hashlib.sha256((fake_de / "final_state.npz").read_bytes()).hexdigest()
            (fake_de / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")
            self.assertIsNone(c2c._try_load_verified_arm(fake_de, "ARM_FAKEDE", contract=c_ok))

            tl_dir = Path(td) / "ARM_TL"
            _make_synthetic_verified_arm(tl_dir, "ARM_TL", c_ok, status="TIME_LIMIT", steps_done_override=4)
            self.assertIsNotNone(c2c._try_load_verified_arm(tl_dir, "ARM_TL", contract=c_ok, allow_time_limit=True))
            self.assertIsNone(c2c._try_load_verified_arm(tl_dir, "ARM_TL", contract=c_ok, allow_time_limit=False))

            tl_live = Path(td) / "ARM_TL_LIVE"
            r_tl = c2c.run_cluster_arm_stage2c(
                self.eng, "ARM_TL_LIVE", contact="S", mu=0.5, seed=202, cells=12, limit_s=1e-9, out=tl_live
            )
            self.assertEqual(r_tl["status"], "TIME_LIMIT")
            self.assertFalse(r_tl["endpoint_complete"])
            self.assertFalse(tl_live.exists())
            self.assertTrue(Path(r_tl["quarantined_path"]).is_dir())

    def test_07_crash_recovery_s2c04_two_process_lock_and_r5_short_override_guard(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_cr_") as td:
            root = Path(td)
            c_raw = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng, n_steps_override=2
            )
            c_small = dict(c_raw, has_step_override=False, n_steps_override=None)

            # 1) Crash between renames: valid .staging promoted + corrupt .staging quarantined (bytes preserved!)
            dst = root / "ARM_REC"
            good_stg = root / ".ARM_REC.staging.1111"
            bad_stg = root / ".ARM_REC.staging.2222"
            _make_synthetic_verified_arm(good_stg, "ARM_REC", c_small)
            bad_stg.mkdir()
            (bad_stg / "trace.csv").write_text("step,phase\n0,INITIAL\n", encoding="utf-8")
            (bad_stg / "result.json").write_text(json.dumps({"status": "COMPLETE", "arm_id": "ARM_REC"}), encoding="utf-8")
            bad_trace_sha = hashlib.sha256((bad_stg / "trace.csv").read_bytes()).hexdigest()

            c2c._recover_interrupted_publish(dst, "ARM_REC", contract=c_small)
            self.assertTrue(dst.is_dir())
            self.assertIsNotNone(c2c._try_load_verified_arm(dst, "ARM_REC", contract=c_small))
            self.assertFalse(good_stg.exists())
            self.assertFalse(bad_stg.exists())
            q_dirs = list((root / "_preserved_incomplete").glob("ARM_REC_*_INTERRUPTED_UNVERIFIED"))
            self.assertEqual(len(q_dirs), 1)
            q_meta = json.loads((q_dirs[0] / "quarantine_meta.json").read_text(encoding="utf-8"))
            self.assertEqual(q_meta["disposition"], "INTERRUPTED_UNVERIFIED")
            self.assertEqual(q_meta["provisional_status"], "COMPLETE")
            self.assertFalse(q_meta["file_complete"])
            self.assertFalse(q_meta["endpoint_complete"])
            self.assertEqual(q_meta["preserved_file_sha256"]["trace.csv"], bad_trace_sha)

            # 2) R5-P2-01 short-override guard: canonical arm protected EVEN IF caller passes different limit_s!
            before_shas = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in dst.iterdir() if p.is_file()}
            with self.assertRaises(RuntimeError):
                c2c.run_cluster_arm_stage2c(
                    self.eng, "ARM_REC", contact="F", mu=0.5, seed=202, cells=12, limit_s=12345.0, out=dst, n_steps_override=2
                )
            after_shas = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in dst.iterdir() if p.is_file()}
            self.assertEqual(before_shas, after_shas)

            # 3) S2C-04 TWO-PROCESS OS KERNEL LOCK REGRESSION:
            #    (a) Alive child holding lock blocks BOTH RUN_ALL and ANALYZE_ONLY (zero output published)!
            #    (b) Child crashing with os._exit(67) while holding lock -> OS releases lock, ANALYZE_ONLY succeeds!
            lock_dir = root / "locked_run"
            lock_dir.mkdir()
            helper = root / "lock_child.py"
            helper.write_text(
                "import os, sys, time\n"
                "from pathlib import Path\n"
                f"sys.path.insert(0, {str(REPO / 'scripts')!r})\n"
                "import coating_mpm_cluster_stage2c as c2c\n"
                "mode, d_str, sig_str = sys.argv[1], sys.argv[2], sys.argv[3]\n"
                "with c2c._exclusive_run_lock(Path(d_str), purpose=mode):\n"
                "    Path(sig_str).write_text('LOCKED', encoding='utf-8')\n"
                "    if mode == 'CRASH67':\n"
                "        os._exit(67)\n"
                "    time.sleep(10.0)\n",
                encoding="utf-8",
            )
            sig_live = root / "live.sig"
            p_live = subprocess.Popen([sys.executable, "-B", str(helper), "HOLD_LIVE", str(lock_dir), str(sig_live)])
            try:
                for _ in range(100):
                    if sig_live.exists():
                        break
                    time.sleep(0.05)
                self.assertTrue(sig_live.exists(), "live child failed to acquire OS lock")
                an_blocked = root / "blocked_analysis.json"
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(lock_dir), "--workers", "1"]), 1)
                self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(lock_dir), "--analysis-out", str(an_blocked)]), 1)
                self.assertFalse(an_blocked.exists())
            finally:
                p_live.terminate()
                p_live.wait(timeout=5)

            # Crashed child (os._exit(67)) leaves lockfile with state=HELD on disk, yet kernel releases lock!
            sig_crash = root / "crash.sig"
            p_crash = subprocess.run([sys.executable, "-B", str(helper), "CRASH67", str(lock_dir), str(sig_crash)])
            self.assertEqual(p_crash.returncode, 67)
            self.assertTrue(sig_crash.exists())
            an_after = root / "after_crash_analysis.json"
            self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(lock_dir), "--analysis-out", str(an_after)]), 0)
            self.assertTrue(an_after.is_file())

    def test_08_end_to_end_run_all_twice_summary_tamper_and_r4_tar_conflicts(self) -> None:
        class _SyncPool:
            def __init__(self, max_workers: int = 1) -> None:
                self.max_workers = max_workers

            def __enter__(self) -> "_SyncPool":
                return self

            def __exit__(self, *exc) -> bool:
                return False

            def map(self, fn, iterable):
                return [fn(item) for item in iterable]

        with tempfile.TemporaryDirectory(prefix="ct2c_e2e_") as td:
            out_dir = Path(td) / "prod_run"
            specs = c2c.build_stage2c_specs(out_dir)

            contracts_by_id: dict[str, dict] = {}
            for sp in specs:
                c = c2c._expected_arm_contract(
                    contact=sp["contact"],
                    pinch_frac=sp["pinch_frac"],
                    shear_over_d=sp["shear_over_d"],
                    mu=sp["mu"],
                    seed=sp["seed"],
                    cells=sp["cells"],
                    dt_scale=sp["dt_scale"],
                    x_shift_phys=sp["x_shift_phys"],
                    limit_s=sp["limit_s"],
                    engine=self.eng,
                    n_steps_override=2,
                )
                c_canon = dict(c, has_step_override=False, n_steps_override=None)
                contracts_by_id[sp["arm_id"]] = c_canon
                p_val = 0.60 if sp["contact"] == "S" else 0.25
                _make_synthetic_verified_arm(out_dir / sp["arm_id"], sp["arm_id"], c_canon, p_pinch_val=p_val)

            solve_calls: list[str] = []

            def _mock_run_one(sp: dict) -> tuple[str, dict]:
                aid = sp["arm_id"]
                c = contracts_by_id[aid]
                loaded = c2c._try_load_verified_arm(out_dir / aid, aid, contract=c, allow_time_limit=False)
                if loaded is not None:
                    return aid, loaded
                solve_calls.append(aid)
                raise AssertionError(f"unexpected solver call for verified arm {aid}")

            with mock.patch.object(c2c.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(c2c, "_run_one", side_effect=_mock_run_one):
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(out_dir), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                sum_p = out_dir / "stage2c_summary.json"
                sum1 = sum_p.read_bytes()
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(out_dir), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual(sum_p.read_bytes(), sum1)

                bad = json.loads(sum1.decode("utf-8"))
                bad["physics_result"] = True
                bad["stage3_go"] = True
                first_id = specs[0]["arm_id"]
                bad["arms"][first_id]["mean_grain_ar_final"] = 9.25
                sum_p.write_text(json.dumps(bad, indent=2) + "\n", encoding="utf-8")
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(out_dir), "--workers", "1"]), 0)
                rebuilt = json.loads(sum_p.read_text(encoding="utf-8"))
                self.assertFalse(rebuilt["physics_result"])
                self.assertFalse(rebuilt["stage3_go"])
                self.assertNotAlmostEqual(rebuilt["arms"][first_id]["mean_grain_ar_final"], 9.25)

            sum_sha_before = hashlib.sha256(sum_p.read_bytes()).hexdigest()
            self.assertEqual(
                c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(sum_p)]),
                1,
            )
            self.assertEqual(hashlib.sha256(sum_p.read_bytes()).hexdigest(), sum_sha_before)

            # R4-01 tar conflict + S2C-06 phase-verified Stage 2B trace peak comparison
            def _make_s2b_bundle(arm_id: str, pk_pinch: float, pk_shear: float) -> tuple[bytes, bytes, bytes]:
                trace_b = (
                    "step,phase,p_blade_n_over_sy\n"
                    "0,INITIAL,0.0\n"
                    f"1,PINCH,{pk_pinch}\n"
                    f"2,SHEAR,{pk_shear}\n"
                ).encode("utf-8")
                t_sha = hashlib.sha256(trace_b).hexdigest()
                ro = {
                    "label": c2c.LABEL,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "arm_id": arm_id,
                    "peak_p_blade_over_sy": max(pk_pinch, pk_shear),
                    "trace_sha256": t_sha,
                }
                rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
                rc = {"arm_id": arm_id, "trace_sha256": t_sha, "result_sha256": hashlib.sha256(rb).hexdigest()}
                rcb = (json.dumps(rc, indent=2) + "\n").encode("utf-8")
                return rb, rcb, trace_b

            def _write_tar(path: Path, entries: list[tuple[str, bytes]]) -> None:
                with tarfile.open(path, "w:gz") as tf:
                    for name, data in entries:
                        ti = tarfile.TarInfo(name=name)
                        ti.size = len(data)
                        tf.addfile(ti, io.BytesIO(data))

            rb1, rcb1, tb1 = _make_s2b_bundle("CLUST7_F_SHEAR_MU50_S202", 0.2335, 0.3500)
            rb2, rcb2, tb2 = _make_s2b_bundle("CLUST7_F_SHEAR_MU50_S202", 0.9999, 0.1000)

            tar_ab = Path(td) / "conflict_ab.tar.gz"
            tar_ba = Path(td) / "conflict_ba.tar.gz"
            tar_idem = Path(td) / "idem.tar.gz"
            tar_cross = Path(td) / "cross_path_conflict.tar.gz"
            _write_tar(tar_ab, [("arm/result.json", rb1), ("arm/receipt.json", rcb1), ("./arm/result.json", rb2), ("./arm/receipt.json", rcb2)])
            _write_tar(tar_ba, [("./arm/result.json", rb2), ("./arm/receipt.json", rcb2), ("arm/result.json", rb1), ("arm/receipt.json", rcb1)])
            _write_tar(
                tar_idem,
                [
                    ("arm/result.json", rb1), ("arm/receipt.json", rcb1), ("arm/trace.csv", tb1),
                    ("./arm/result.json", rb1), ("./arm/receipt.json", rcb1), ("./arm/trace.csv", tb1),
                ],
            )
            _write_tar(tar_cross, [("p1/result.json", rb1), ("p1/receipt.json", rcb1), ("p2/result.json", rb2), ("p2/receipt.json", rcb2)])

            for bad_tar in (tar_ab, tar_ba, tar_cross):
                out_bad = Path(td) / f"out_{bad_tar.stem}.json"
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_bad), "--stage2b-archive", str(bad_tar)]),
                    1,
                )
                self.assertFalse(out_bad.exists(), f"published output despite archive conflict {bad_tar}")

            # Unmocked ANALYZE_ONLY rejects compact 8-step synthetic arms
            out_ok = Path(td) / "out_idem.json"
            self.assertEqual(
                c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_ok), "--stage2b-archive", str(tar_idem)]),
                0,
            )
            an_neg = json.loads(out_ok.read_text(encoding="utf-8"))
            self.assertEqual(an_neg["qc"]["n_arms_verified"], 0)
            self.assertEqual(len(an_neg["missing_or_invalid_arms"]), 36)

            # S2C-06: Verify trace-verified Stage 2B PINCH peak (0.2335) is cleanly separated from whole-trace SHEAR peak (0.35)!
            orig_exp = c2c._expected_arm_contract

            def _compact_contract(**kw):
                kw2 = dict(kw, n_steps_override=2)
                c_tmp = orig_exp(**kw2)
                return dict(c_tmp, has_step_override=False, n_steps_override=None)

            out_s2c06 = Path(td) / "out_s2c06.json"
            with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_s2c06), "--stage2b-archive", str(tar_idem)]),
                    0,
                )
            p_chk = json.loads(out_s2c06.read_text(encoding="utf-8"))["stage2b_12c_crosscheck"]["pairs"]["C2C_F_S202_C12_MU50_DT10_PF40"]
            self.assertEqual(p_chk["stage2b_peak_phase"], "SHEAR")
            self.assertEqual(p_chk["stage2b_peak_phase_basis"], "verified_from_stage2b_trace_csv")
            self.assertAlmostEqual(p_chk["stage2b_peak_whole_trace_over_sy"], 0.3500)
            self.assertAlmostEqual(p_chk["stage2b_peak_pinch_over_sy"], 0.2335)
            self.assertAlmostEqual(p_chk["abs_diff_pinch_peak"], abs(0.25 - 0.2335), places=12)

            # Real archived Stage 2B receipts directory loads cleanly (32/32 records, whole_trace_result_json_only basis)
            real_s2b = REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts"
            if real_s2b.is_dir():
                recs = c2c.load_stage2b_archive_records_strict(real_s2b)
                self.assertEqual(len(recs), 32)
                out_pos = Path(td) / "out_pos.json"
                with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                    self.assertEqual(
                        c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_pos), "--stage2b-archive", str(real_s2b)]),
                        0,
                    )
                an_pos = json.loads(out_pos.read_text(encoding="utf-8"))
                self.assertEqual(an_pos["qc"]["n_arms_verified"], 36)
                self.assertEqual(an_pos["stage2b_12c_crosscheck"]["n_12c_pairs_compared"], 6)
                first_pair = next(iter(an_pos["stage2b_12c_crosscheck"]["pairs"].values()))
                self.assertEqual(first_pair["stage2b_peak_phase_basis"], "whole_trace_result_json_only")
                self.assertIsNone(first_pair["stage2b_peak_pinch_over_sy"])
                self.assertEqual(hashlib.sha256(sum_p.read_bytes()).hexdigest(), sum_sha_before)

    def test_09_codex_r1_exact_public_cli_replays(self) -> None:
        """Exact end-to-end public ANALYZE_ONLY CLI replays of Codex R1 S2C-01 & S2C-03 counterexamples."""
        with tempfile.TemporaryDirectory(prefix="ct2c_r1_") as td:
            root = Path(td)
            arm_id = "C2C_F_S202_C12_MU50_DT10_PF40"
            c_full = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng
            )
            # 1) S2C-01 exact replay: real 16,350-step contract exiting on step 5 of 4,616 PINCH steps!
            d_s01 = root / "s2c01_run"
            _make_synthetic_verified_arm(
                d_s01 / arm_id, arm_id, c_full, status="DOMAIN_EXIT_PINCH", steps_done_override=5, p_pinch_val=0.42
            )
            out_s01 = root / "s2c01_analysis.json"
            self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(d_s01), "--analysis-out", str(out_s01)]), 0)
            a01 = json.loads(out_s01.read_text(encoding="utf-8"))
            self.assertEqual(a01["qc"]["n_arms_verified"], 1)
            row = a01["evaluation"]["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["F"]
            self.assertFalse(row["pinch_complete"])
            self.assertFalse(row["pinch_impulse_common_25_covered"])
            self.assertIsNone(row["peak_p_blade_pinch_over_sy"])
            self.assertIsNone(row["p_blade_at_pinch_end_over_sy"])
            self.assertIsNone(row["pinch_impulse_total"])
            self.assertIsNone(row["pinch_impulse_common_25"])
            self.assertIsNone(row["pinch_work_norm"])
            self.assertAlmostEqual(row["p_blade_last_pinch_observed_over_sy"], 0.42)
            self.assertGreater(row["pinch_impulse_observed"], 0.0)

            # 2) S2C-03 exact replay through public ANALYZE_ONLY CLI: y_rel_target=9, max_load_pinch_frac=99, rel flat=888
            orig_exp = c2c._expected_arm_contract

            def _compact_contract(**kw):
                kw2 = dict(kw, n_steps_override=2)
                c_tmp = orig_exp(**kw2)
                return dict(c_tmp, has_step_override=False, n_steps_override=None)

            c_cmp = _compact_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng
            )
            for tag, mutator in (
                ("yrel9", lambda r: r.__setitem__("y_rel_target", 9.0)),
                ("mlpf99", lambda r: r.__setitem__("max_load_pinch_frac", 99.0)),
                ("relflat888", lambda r: r["end_of_release_snapshot"].__setitem__("flat_pct_vs_init_discrete", 888.0)),
            ):
                d_t = root / f"s2c03_{tag}"
                _make_synthetic_verified_arm(d_t / arm_id, arm_id, c_cmp, status="COMPLETE", p_pinch_val=0.42)
                # Positive control first: untampered arm MUST verify (1/36)
                out_ok = root / f"s2c03_{tag}_ok.json"
                with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                    self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(d_t), "--analysis-out", str(out_ok)]), 0)
                self.assertEqual(json.loads(out_ok.read_text(encoding="utf-8"))["qc"]["n_arms_verified"], 1)

                # Apply single-field tamper + re-hash receipt result_sha256 -> MUST reject (0/36 verified, depth row None)!
                ro = json.loads((d_t / arm_id / "result.json").read_text(encoding="utf-8"))
                mutator(ro)
                rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
                (d_t / arm_id / "result.json").write_bytes(rb)
                rc = json.loads((d_t / arm_id / "receipt.json").read_text(encoding="utf-8"))
                rc["result_sha256"] = hashlib.sha256(rb).hexdigest()
                (d_t / arm_id / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")

                out_bad = root / f"s2c03_{tag}_bad.json"
                with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                    self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(d_t), "--analysis-out", str(out_bad)]), 0)
                ab = json.loads(out_bad.read_text(encoding="utf-8"))
                self.assertEqual(ab["qc"]["n_arms_verified"], 0, f"failed to reject {tag} via ANALYZE_ONLY")
                self.assertIsNone(ab["evaluation"]["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["F"])

    def test_10_codex_r2_exact_replays_r2_01_and_r2_02(self) -> None:
        """Exact public-CLI & resume replays of Codex R2 findings R2-01 (S2C-03) and R2-02 (S2C-06)."""
        with tempfile.TemporaryDirectory(prefix="ct2c_r2_") as td:
            root = Path(td)
            arm_id = "C2C_F_S202_C12_MU50_DT10_PF40"
            orig_exp = c2c._expected_arm_contract

            def _compact_contract(**kw):
                kw2 = dict(kw, n_steps_override=2)
                c_tmp = orig_exp(**kw2)
                return dict(c_tmp, has_step_override=False, n_steps_override=None)

            c_cmp = _compact_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng
            )

            # --- R2-01 (P1 · S2C-03): Rigid +0.020 vertical shift in final_state.npz (preserves AR & d_minor,
            #     drops theta_cov & n_se_touch to 0) with updated result.json & receipt.json MUST be REJECTED! ---
            d_ok = root / "r201_run"
            _make_synthetic_verified_arm(d_ok / arm_id, arm_id, c_cmp, status="COMPLETE", p_pinch_val=0.42)
            # Positive control: intact COMPLETE arm passes resume & ANALYZE_ONLY with >0 free_residual theta_cov
            self.assertIsNotNone(c2c._try_load_verified_arm(d_ok / arm_id, arm_id, contract=c_cmp))
            out_ok = root / "r201_ok.json"
            with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(d_ok), "--analysis-out", str(out_ok)]), 0)
            a_ok = json.loads(out_ok.read_text(encoding="utf-8"))
            self.assertEqual(a_ok["qc"]["n_arms_verified"], 1)
            self.assertGreater(
                a_ok["evaluation"]["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["F"]["free_residual_theta_cov_phys_deg"],
                20.0,
            )

            # Apply exact R2-01 rigid vertical shift (+0.020) in NPZ + recompute result.json & receipt.json (trace untouched!)
            with np.load(d_ok / arm_id / "final_state.npz") as d_npz:
                se_x_shift = d_npz["se_x"].copy()
                se_x_shift[:, 1] += 0.020
                se_ids_s = d_npz["se_ids"].copy()
                se_vol_s = d_npz["se_vol"].copy()
                se_c0_s = d_npz["se_centers0"].copy()
                am_x_s = d_npz["am_x"].copy()
                am_r_s = d_npz["am_r"].copy()
            np.savez_compressed(
                d_ok / arm_id / "final_state.npz",
                se_x=se_x_shift, se_ids=se_ids_s, se_vol=se_vol_s, se_centers0=se_c0_s, am_x=am_x_s, am_r=am_r_s,
            )
            cov_p_s, _ = c2c._compute_conformal_arc_deg_width(se_x_shift, am_x_s, float(am_r_s[0]), c_cmp["obs_width_phys"])
            cov_g_s, _ = c2c._compute_conformal_arc_deg_width(se_x_shift, am_x_s, float(am_r_s[0]), c_cmp["obs_width_grid"])
            nt_p_s = c2c._count_se_touch_width(se_x_shift, se_ids_s, len(se_c0_s), am_x_s, float(am_r_s[0]), c_cmp["obs_width_phys"])
            nt_g_s = c2c._count_se_touch_width(se_x_shift, se_ids_s, len(se_c0_s), am_x_s, float(am_r_s[0]), c_cmp["obs_width_grid"])
            self.assertEqual(cov_p_s, 0.0)
            self.assertEqual(nt_p_s, 0)
            ro = json.loads((d_ok / arm_id / "result.json").read_text(encoding="utf-8"))
            ro["theta_cov_phys_final_deg"] = cov_p_s
            ro["theta_cov_grid_final_deg"] = cov_g_s
            ro["n_se_touch_phys_final"] = nt_p_s
            ro["n_se_touch_grid_final"] = nt_g_s
            rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
            (d_ok / arm_id / "result.json").write_bytes(rb)
            rc = json.loads((d_ok / arm_id / "receipt.json").read_text(encoding="utf-8"))
            rc["result_sha256"] = hashlib.sha256(rb).hexdigest()
            rc["final_state_sha256"] = hashlib.sha256((d_ok / arm_id / "final_state.npz").read_bytes()).hexdigest()
            (d_ok / arm_id / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")

            # Both resume loader AND public ANALYZE_ONLY MUST reject the contradictory arm!
            self.assertIsNone(c2c._try_load_verified_arm(d_ok / arm_id, arm_id, contract=c_cmp))
            out_bad = root / "r201_bad.json"
            with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(d_ok), "--analysis-out", str(out_bad)]), 0)
            a_bad = json.loads(out_bad.read_text(encoding="utf-8"))
            self.assertEqual(a_bad["qc"]["n_arms_verified"], 0)
            self.assertIsNone(a_bad["evaluation"]["pinch_depth_sensitivity_s202_12c_mu05"]["pf40"]["F"])

            # --- R2-02 (P2 · S2C-06): Order-independent receipts+trace archive merge AND whole-trace peak mismatch check ---
            d_2c = root / "r202_2c"
            _make_synthetic_verified_arm(d_2c / arm_id, arm_id, c_cmp, status="COMPLETE", p_pinch_val=0.42)

            def _write_tar(path: Path, entries: list[tuple[str, bytes]]) -> None:
                with tarfile.open(path, "w:gz") as tf:
                    for name, data in entries:
                        ti = tarfile.TarInfo(name=name)
                        ti.size = len(data)
                        tf.addfile(ti, io.BytesIO(data))

            s2b_id = "CLUST7_F_SHEAR_MU50_S202"
            tb_ok = b"step,phase,p_blade_n_over_sy\n0,INITIAL,0.0\n1,PINCH,0.233467787249\n2,SHEAR,0.35\n"
            t_sha = hashlib.sha256(tb_ok).hexdigest()
            ro_ok = {
                "label": c2c.LABEL,
                "physics_result": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "arm_id": s2b_id,
                "peak_p_blade_over_sy": 0.35,
                "trace_sha256": t_sha,
            }
            rb_ok = (json.dumps(ro_ok, indent=2) + "\n").encode("utf-8")
            rcb_ok = (json.dumps({"arm_id": s2b_id, "trace_sha256": t_sha, "result_sha256": hashlib.sha256(rb_ok).hexdigest()}, indent=2) + "\n").encode("utf-8")

            tar_rcpt = root / "s2b_rcpt_only.tar.gz"
            tar_full = root / "s2b_with_trace.tar.gz"
            _write_tar(tar_rcpt, [(f"{s2b_id}_result.json", rb_ok), (f"{s2b_id}_receipt.json", rcb_ok)])
            _write_tar(tar_full, [(f"{s2b_id}/result.json", rb_ok), (f"{s2b_id}/receipt.json", rcb_ok), (f"{s2b_id}/trace.csv", tb_ok)])

            # Order 1: receipts first, trace tar second; Order 2: trace tar first, receipts second -> MUST BE IDENTICAL!
            out_o1 = root / "r202_o1.json"
            out_o2 = root / "r202_o2.json"
            with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(d_2c), "--analysis-out", str(out_o1), "--stage2b-archive", str(tar_rcpt), "--stage2b-archive", str(tar_full)]),
                    0,
                )
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(d_2c), "--analysis-out", str(out_o2), "--stage2b-archive", str(tar_full), "--stage2b-archive", str(tar_rcpt)]),
                    0,
                )
            p1 = json.loads(out_o1.read_text(encoding="utf-8"))["stage2b_12c_crosscheck"]["pairs"][arm_id]
            p2 = json.loads(out_o2.read_text(encoding="utf-8"))["stage2b_12c_crosscheck"]["pairs"][arm_id]
            self.assertEqual(p1, p2)
            self.assertEqual(p1["stage2b_peak_phase_basis"], "verified_from_stage2b_trace_csv")
            self.assertAlmostEqual(p1["stage2b_peak_pinch_over_sy"], 0.233467787249, places=12)
            self.assertAlmostEqual(p1["abs_diff_pinch_peak"], abs(0.42 - 0.233467787249), places=12)

            # Mismatched whole-trace peak (trace max=0.35 vs result.json=0.80) MUST fail with rc=1 & NO output!
            ro_mm = dict(ro_ok, peak_p_blade_over_sy=0.80)
            rb_mm = (json.dumps(ro_mm, indent=2) + "\n").encode("utf-8")
            rcb_mm = (json.dumps({"arm_id": s2b_id, "trace_sha256": t_sha, "result_sha256": hashlib.sha256(rb_mm).hexdigest()}, indent=2) + "\n").encode("utf-8")
            tar_mm = root / "s2b_peak_mismatch.tar.gz"
            _write_tar(tar_mm, [(f"{s2b_id}/result.json", rb_mm), (f"{s2b_id}/receipt.json", rcb_mm), (f"{s2b_id}/trace.csv", tb_ok)])
            out_mm = root / "r202_mm.json"
            with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(d_2c), "--analysis-out", str(out_mm), "--stage2b-archive", str(tar_mm)]),
                    1,
                )
            self.assertFalse(out_mm.exists())


if __name__ == "__main__":
    unittest.main(verbosity=2)
