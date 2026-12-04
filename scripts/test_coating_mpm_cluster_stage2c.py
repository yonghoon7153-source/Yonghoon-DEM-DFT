#!/usr/bin/env python3
"""Comprehensive unit, parity, convergence-evaluator, and X-01 negative-resume tests for Coating 2D MPM Stage 2C."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
import sys
import tarfile
import tempfile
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
    peak_p_pinch = 0.0
    max_load_step = 0
    max_load_time = 0.0
    max_load_phase = "INITIAL"
    end_pinch_snap = None
    end_release_snap = None
    hold_steps = 0

    trace_path = arm_dir / "trace.csv"
    with trace_path.open("w", encoding="ascii", newline="") as f:
        w = csv.writer(f)
        w.writerow(c2c.STAGE2C_COLS)
        w.writerow([0, 0.0, 0.0, "INITIAL", y_b, 0.0, 0.0, 0.0, 0.0, cl_ar0, ar0, cov_p0, nt_p0, cov_g0, nt_g0, 0.0])
        for ph, n_ph, dt_ph, vxb, vyb in phases:
            for ph_i in range(1, n_ph + 1):
                if step >= total_steps:
                    break
                step += 1
                sim_t += dt_ph
                y_b += vyb * dt_ph
                x_disp += vxb * dt_ph
                p_bn = p_pinch_val if ph == "PINCH" else 0.0
                if p_bn > peak_p:
                    peak_p = p_bn
                    max_load_step = step
                    max_load_time = sim_t
                    max_load_phase = ph
                if ph == "PINCH":
                    pinch_dts.append(dt_ph)
                    pinch_ps.append(p_bn)
                    if p_bn > peak_p_pinch:
                        peak_p_pinch = p_bn
                    if ph_i == n_ph:
                        end_pinch_snap = {
                            "step": step,
                            "time": sim_t,
                            "y_blade": y_b,
                            "p_blade_n_over_sy": p_bn,
                            "theta_cov_phys_deg": cov_p0,
                            "n_se_touch_phys": nt_p0,
                            "theta_cov_grid_deg": cov_g0,
                            "n_se_touch_grid": nt_g0,
                            "mean_grain_ar": ar0,
                            "flat_pct_vs_init_discrete": 0.0,
                        }
                elif ph == "RELEASE" and ph_i == n_ph:
                    end_release_snap = {
                        "step": step,
                        "time": sim_t,
                        "y_blade": y_b,
                        "theta_cov_phys_deg": cov_p0,
                        "n_se_touch_phys": nt_p0,
                        "theta_cov_grid_deg": cov_g0,
                        "n_se_touch_grid": nt_g0,
                        "mean_grain_ar": ar0,
                        "flat_pct_vs_init_discrete": 0.0,
                    }
                elif ph == "HOLD_FREE":
                    hold_steps += 1
                w.writerow([step, sim_t, dt_ph, ph, y_b, x_disp / d_se, p_bn, 0.0, p_bn, cl_ar0, ar0, cov_p0, nt_p0, cov_g0, nt_g0, 0.0])

    trace_raw = trace_path.read_bytes()
    pinch_imp = float(np.sum(np.asarray(pinch_ps, dtype=float) * np.asarray(pinch_dts, dtype=float))) if pinch_dts else 0.0
    pinch_work = pinch_imp * v_blade / d_se
    imp_c25, cov_c25 = c2c._compute_pinch_impulse_common_interval(pinch_dts, pinch_ps, float(contract["t_common_25"]))
    w_stats = c2c._exact_pinch_window_stats(pinch_dts, pinch_ps, float(contract["w_win"]))
    flat_nom = round(100.0 * (1.0 - dmin0 / d_se), 3)

    x_save = x.copy()
    de_info = None
    if status.startswith("DOMAIN_EXIT_"):
        x_save[0, 0] = 1.01
        de_info = {
            "exit_phase": status.replace("DOMAIN_EXIT_", ""),
            "exit_step": step + 1,
            "exit_reason": "synthetic left supported grid",
            "x_bounds": [round(float(x_save[:, 0].min()), 6), round(float(x_save[:, 0].max()), 6)],
            "y_bounds": [round(float(x_save[:, 1].min()), 6), round(float(x_save[:, 1].max()), 6)],
        }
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
        "endpoint_complete": status == "COMPLETE",
        "pinch_complete": step >= n_pinch,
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
        "se_centers0_sha256": contract["se_centers0_sha256"],
        "pinch_frac": contract["pinch_frac"],
        "shear_over_d": contract["shear_over_d"],
        "mu": contract["mu"],
        "dt_scale": contract["dt_scale"],
        "steps_done": step,
        "dup_steps": 0,
        "nonfinite_count": 0,
        "elapsed_s": 0.01,
        "peak_p_blade_over_sy": peak_p,
        "peak_p_blade_pinch_over_sy": peak_p_pinch,
        "max_load_step": max_load_step,
        "max_load_time": max_load_time,
        "max_load_phase": max_load_phase,
        "p_blade_at_pinch_end_over_sy": pinch_ps[-1] if pinch_ps else 0.0,
        "window_duration": w_stats["window_duration"],
        "window_full_coverage": w_stats["window_full_coverage"],
        "max_p_blade_window_mean_over_sy": w_stats["max_p_blade_window_mean_over_sy"],
        "p_blade_pinch_tail_mean_over_sy": w_stats["p_blade_pinch_tail_mean_over_sy"],
        "pinch_impulse_total": pinch_imp,
        "pinch_impulse_common_25": imp_c25,
        "pinch_impulse_common_25_covered": cov_c25,
        "pinch_work_norm": pinch_work,
        "min_blade_n_over_sy": 0.0,
        "min_am_n_over_sy": 0.0,
        "theta_cov_phys_at_max_load_deg": cov_p0,
        "theta_cov_grid_at_max_load_deg": cov_g0,
        "theta_cov_phys_whole_trace_max_deg": cov_p0,
        "theta_cov_grid_whole_trace_max_deg": cov_g0,
        "max_arc_phys_step": 0,
        "max_arc_grid_step": 0,
        "end_of_pinch_snapshot": end_pinch_snap,
        "end_of_release_snapshot": end_release_snap,
        "hold_free_steps_done": hold_steps,
        "hold_free_max_p_blade_over_sy": 0.0,
        "hold_free_contact_free": hold_steps > 0,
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
        "endpoint_complete": status == "COMPLETE",
        "pinch_complete": step >= n_pinch,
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
        # Verify block counts: 12 A1 + 12 A2 + 4 B1 + 4 B2 + 4 C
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
        # LPT order: first 4 arms must be 24c dt/2 (longest)
        self.assertTrue(all(s["cells"] == 24 and math.isclose(s["dt_scale"], 0.5) for s in specs[:4]))

        # B-01: Continuous geometry & physical blade path strictly invariant across 12/18/24c and dt/2!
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

        # Non-integer cell shift (cells=16 -> grid=267, -0.15*267 = -40.05) MUST be rejected!
        with self.assertRaises(ValueError):
            c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=16, dt_scale=1.0, engine=self.eng
            )

        # B-02: Common release clearance height & common HOLD_FREE duration across pinch_frac={0.25, 0.40, 0.55}!
        c25 = c2c._expected_arm_contract(contact="F", pinch_frac=0.25, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        c40 = c2c._expected_arm_contract(contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        c55 = c2c._expected_arm_contract(contact="F", pinch_frac=0.55, shear_over_d=1.20, mu=0.5, seed=202, cells=12, engine=self.eng)
        self.assertAlmostEqual(c25["y_rel_target"], c40["y_rel_target"], places=14)
        self.assertAlmostEqual(c40["y_rel_target"], c55["y_rel_target"], places=14)
        self.assertGreater(c25["y_rel_target"], c25["y_blade0"])
        self.assertAlmostEqual(c25["t_hold_free"], c40["t_hold_free"], places=14)
        self.assertAlmostEqual(c40["t_hold_free"], c55["t_hold_free"], places=14)

    def test_02_exact_window_mean_and_common_interval_impulse(self) -> None:
        # Piecewise-constant p(t): [0,1)->1.0, [1,3)->4.0, [3,4.5)->2.0; window W=2.0
        dts = [1.0, 2.0, 1.5]
        ps = [1.0, 4.0, 2.0]
        # At t=3.0: integral over [1,3] = 4.0*2.0 = 8.0 -> mean = 4.0
        # At t=4.5: integral over [2.5,4.5] = 4.0*0.5 + 2.0*1.5 = 5.0 -> mean = 2.5
        st = c2c._exact_pinch_window_stats(dts, ps, 2.0)
        self.assertTrue(st["window_full_coverage"])
        self.assertAlmostEqual(st["max_p_blade_window_mean_over_sy"], 4.0, places=12)
        self.assertAlmostEqual(st["p_blade_pinch_tail_mean_over_sy"], 2.5, places=12)
        # Uncovered window
        st_short = c2c._exact_pinch_window_stats([0.5, 0.5], [3.0, 3.0], 2.0)
        self.assertFalse(st_short["window_full_coverage"])
        self.assertIsNone(st_short["max_p_blade_window_mean_over_sy"])
        self.assertIsNone(st_short["p_blade_pinch_tail_mean_over_sy"])
        # Partial common interval integral over [0, 2.25]: 1.0*1.0 + 4.0*1.25 = 6.0
        imp, cov = c2c._compute_pinch_impulse_common_interval(dts, ps, 2.25)
        self.assertTrue(cov)
        self.assertAlmostEqual(imp, 6.0, places=12)

    def test_03_legacy_stage2b_parity_dt1_g200(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_parity_") as td:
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
        self.assertEqual(ck["mpm_steps"], 0)
        self.assertTrue(ck["continuous_geometry_grid_invariance_ok"])
        self.assertFalse(ck["physics_result"])
        self.assertFalse(ck["stage3_go"])
        self.assertFalse(ck["three_dimensional_go"])
        for v in ck["thread_env"].values():
            self.assertEqual(v, "1")

        with tempfile.TemporaryDirectory(prefix="ct2c_smoke_") as td:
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
                self.assertEqual(r["steps_done"], 8)  # 2 PINCH + 2 SHEAR + 2 RELEASE + 2 HOLD_FREE
                self.assertEqual(r["hold_free_steps_done"], 2)
                self.assertIsNotNone(r["end_of_pinch_snapshot"])
                self.assertIsNotNone(r["end_of_release_snapshot"])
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

    def test_05_evaluator_qb3_convergence_and_counterexamples(self) -> None:
        def _arm(aid: str, p: float, imp: float, win: float, *, ep_ok: bool = True, pinch_ok: bool = True) -> dict:
            return {
                "arm_id": aid,
                "status": "COMPLETE" if ep_ok else "DOMAIN_EXIT_RELEASE",
                "endpoint_complete": ep_ok,
                "pinch_complete": pinch_ok,
                "peak_p_blade_pinch_over_sy": p,
                "pinch_impulse_total": imp,
                "max_p_blade_window_mean_over_sy": win,
                "theta_cov_phys_at_max_load_deg": 35.0,
                "theta_cov_grid_at_max_load_deg": 34.0,
                "mean_grain_ar_final": 1.25,
                "flat_pct_vs_init_discrete": 8.0,
                "theta_cov_phys_final_deg": 10.0,
                "theta_cov_grid_final_deg": 9.0,
                "n_se_touch_phys_final": 0,
                "n_se_touch_grid_final": 0,
                "hold_free_contact_free": True,
            }

        # Case 1: Simultaneous 15% drift in BOTH S and F keeping S/F constant -> MUST FAIL (DRIFT_OR_UNCONVERGED)!
        arms_drift = {
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm("C2C_S_S202_C12_MU50_DT10_PF40", 0.60, 1.0, 0.55),
            "C2C_S_S202_C18_MU50_DT10_PF40": _arm("C2C_S_S202_C18_MU50_DT10_PF40", 0.69, 1.15, 0.6325),
            "C2C_S_S202_C24_MU50_DT10_PF40": _arm("C2C_S_S202_C24_MU50_DT10_PF40", 0.7935, 1.3225, 0.727375),
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm("C2C_F_S202_C12_MU50_DT10_PF40", 0.24, 0.40, 0.22),
            "C2C_F_S202_C18_MU50_DT10_PF40": _arm("C2C_F_S202_C18_MU50_DT10_PF40", 0.276, 0.46, 0.253),
            "C2C_F_S202_C24_MU50_DT10_PF40": _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.3174, 0.529, 0.29095),
        }
        ev = c2c.evaluate_stage2c_results(arms_drift)
        self.assertEqual(ev["grid_convergence_triplets"]["s202_mu50"]["primary_peak_pinch"]["verdict"], "DRIFT_OR_UNCONVERGED")
        self.assertEqual(ev["scope_limitations"]["s101_dt_half_status"], "NOT_MEASURED")

        # Case 2: Valid monotone <= 5% shrinkage on ALL three (S, F, S/F) with S > F + DOMAIN_EXIT_RELEASE exclusion
        arms_ok = {
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm("C2C_S_S202_C12_MU50_DT10_PF40", 0.600, 1.000, 0.500),
            "C2C_S_S202_C18_MU50_DT10_PF40": _arm("C2C_S_S202_C18_MU50_DT10_PF40", 0.630, 1.040, 0.520),
            "C2C_S_S202_C24_MU50_DT10_PF40": _arm("C2C_S_S202_C24_MU50_DT10_PF40", 0.640, 1.055, 0.528, ep_ok=False),
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm("C2C_F_S202_C12_MU50_DT10_PF40", 0.230, 0.380, 0.200),
            "C2C_F_S202_C18_MU50_DT10_PF40": _arm("C2C_F_S202_C18_MU50_DT10_PF40", 0.250, 0.400, 0.212),
            "C2C_F_S202_C24_MU50_DT10_PF40": _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.256, 0.408, 0.216),
            # dt/2 pair at 24c: stable <= 5%
            "C2C_S_S202_C24_MU50_DT05_PF40": _arm("C2C_S_S202_C24_MU50_DT05_PF40", 0.648, 1.060, 0.530),
            "C2C_F_S202_C24_MU50_DT05_PF40": _arm("C2C_F_S202_C24_MU50_DT05_PF40", 0.260, 0.412, 0.218),
        }
        ev_ok = c2c.evaluate_stage2c_results(arms_ok)
        tr = ev_ok["grid_convergence_triplets"]["s202_mu50"]
        self.assertEqual(tr["primary_peak_pinch"]["verdict"], "PEAK_AND_ORDERING_STABLE_ON_OBSERVED_GRIDS")
        self.assertIsNone(tr["endpoint_and_dual_width_diagnostics"]["S_24c"]["mean_grain_ar_final"])
        self.assertIsNotNone(tr["endpoint_and_dual_width_diagnostics"]["F_24c"]["mean_grain_ar_final"])
        self.assertEqual(
            ev_ok["timestep_convergence_pairs_s202"]["s202_c24_mu50"]["peak_p_blade_pinch_over_sy"]["verdict"],
            "DT_STABLE_ON_PAIR",
        )

        # Case 3: Ordering reversal (F >= S at 24c) -> ORDERING_REVERSED
        arms_rev = dict(arms_ok)
        arms_rev["C2C_F_S202_C24_MU50_DT10_PF40"] = _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.700, 0.408, 0.216)
        self.assertEqual(
            c2c.evaluate_stage2c_results(arms_rev)["grid_convergence_triplets"]["s202_mu50"]["primary_peak_pinch"]["verdict"],
            "ORDERING_REVERSED",
        )

        # Case 4: Identical values within PREC_FLOOR -> CHANGE_UNRESOLVED_WITH_ORDERING_INTACT (not falsely STABLE_MONOTONE!)
        arms_flat = {
            "C2C_S_S202_C12_MU50_DT10_PF40": _arm("C2C_S_S202_C12_MU50_DT10_PF40", 0.60, 1.0, 0.5),
            "C2C_S_S202_C18_MU50_DT10_PF40": _arm("C2C_S_S202_C18_MU50_DT10_PF40", 0.60, 1.0, 0.5),
            "C2C_S_S202_C24_MU50_DT10_PF40": _arm("C2C_S_S202_C24_MU50_DT10_PF40", 0.60, 1.0, 0.5),
            "C2C_F_S202_C12_MU50_DT10_PF40": _arm("C2C_F_S202_C12_MU50_DT10_PF40", 0.25, 0.4, 0.2),
            "C2C_F_S202_C18_MU50_DT10_PF40": _arm("C2C_F_S202_C18_MU50_DT10_PF40", 0.25, 0.4, 0.2),
            "C2C_F_S202_C24_MU50_DT10_PF40": _arm("C2C_F_S202_C24_MU50_DT10_PF40", 0.25, 0.4, 0.2),
        }
        self.assertEqual(
            c2c.evaluate_stage2c_results(arms_flat)["grid_convergence_triplets"]["s202_mu50"]["primary_peak_pinch"]["verdict"],
            "CHANGE_UNRESOLVED_WITH_ORDERING_INTACT",
        )

    def test_06_x01_negative_resume_spec_hash_and_tamper_rejection(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_neg_") as td:
            base = Path(td) / "ARM1"
            c_ok = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng, n_steps_override=2
            )
            _make_synthetic_verified_arm(base, "ARM1", c_ok)
            self.assertIsNotNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))

            # (a) Same arm_id with different mu / cells / seed / dt_scale / pinch_frac / limit_s -> REJECTED!
            for kw in (
                {"mu": 0.0},
                {"cells": 18},
                {"seed": 101},
                {"dt_scale": 0.5},
                {"pinch_frac": 0.25},
                {"limit_s": 1000.0},
            ):
                params = dict(
                    contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, limit_s=c2c.DEFAULT_ARM_LIMIT_S, engine=self.eng, n_steps_override=2
                )
                params.update(kw)
                c_diff = c2c._expected_arm_contract(**params)
                self.assertIsNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_diff), f"failed to reject {kw}")

            # (b) Tampered result.json even WITH recomputed receipt result_sha256 -> REJECTED!
            orig_res_bytes = (base / "result.json").read_bytes()
            orig_rcpt_bytes = (base / "receipt.json").read_bytes()
            for field, bad_val in (
                ("mean_grain_ar_final", 9.25),
                ("flat_pct_vs_init_discrete", 55.0),
                ("peak_p_blade_pinch_over_sy", 0.99),
                ("peak_p_blade_pinch_over_sy", 10**400),
                ("pinch_impulse_total", 99.0),
                ("physics_result", True),
                ("dup_steps", False),
                ("n_se_touch_phys_final", 7),
            ):
                ro = json.loads(orig_res_bytes.decode("utf-8"))
                ro[field] = bad_val
                rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
                (base / "result.json").write_bytes(rb)
                rc = json.loads(orig_rcpt_bytes.decode("utf-8"))
                rc["result_sha256"] = hashlib.sha256(rb).hexdigest()
                (base / "receipt.json").write_text(json.dumps(rc, indent=2) + "\n", encoding="utf-8")
                self.assertIsNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok), f"failed to reject tamper {field}")
            (base / "result.json").write_bytes(orig_res_bytes)
            (base / "receipt.json").write_bytes(orig_rcpt_bytes)
            self.assertIsNotNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))

            # (b2) Tampered trace.csv (single-row y_blade shift + re-hashed trace/result/receipt) -> REJECTED!
            orig_trace_bytes = (base / "trace.csv").read_bytes()
            t_lines = orig_trace_bytes.decode("utf-8").splitlines()
            r1 = t_lines[2].split(",")
            r1[4] = str(float(r1[4]) + 0.01)  # perturb y_blade on step 1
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
            self.assertIsNotNone(c2c._try_load_verified_arm(base, "ARM1", contract=c_ok))

            # (c) Truncated COMPLETE (steps_done < planned_steps) -> REJECTED!
            trunc_dir = Path(td) / "ARM_TRUNC"
            _make_synthetic_verified_arm(trunc_dir, "ARM_TRUNC", c_ok, status="COMPLETE", steps_done_override=5)
            self.assertIsNone(c2c._try_load_verified_arm(trunc_dir, "ARM_TRUNC", contract=c_ok))

            # (d) Forged DOMAIN_EXIT where se_x did NOT leave supported grid -> REJECTED!
            fake_de = Path(td) / "ARM_FAKEDE"
            _make_synthetic_verified_arm(fake_de, "ARM_FAKEDE", c_ok, status="DOMAIN_EXIT_RELEASE", steps_done_override=5)
            self.assertIsNotNone(c2c._try_load_verified_arm(fake_de, "ARM_FAKEDE", contract=c_ok))
            # Now replace se_x with in-bounds points and update final_state_sha256 -> MUST REJECT!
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

            # (e) TIME_LIMIT arm: accepted with allow_time_limit=True, REJECTED with allow_time_limit=False!
            tl_dir = Path(td) / "ARM_TL"
            _make_synthetic_verified_arm(tl_dir, "ARM_TL", c_ok, status="TIME_LIMIT", steps_done_override=4)
            self.assertIsNotNone(c2c._try_load_verified_arm(tl_dir, "ARM_TL", contract=c_ok, allow_time_limit=True))
            self.assertIsNone(c2c._try_load_verified_arm(tl_dir, "ARM_TL", contract=c_ok, allow_time_limit=False))

            # (f) Live TIME_LIMIT trigger quarantines cleanly & does NOT publish dst!
            tl_live = Path(td) / "ARM_TL_LIVE"
            r_tl = c2c.run_cluster_arm_stage2c(
                self.eng, "ARM_TL_LIVE", contact="S", mu=0.5, seed=202, cells=12, limit_s=1e-9, out=tl_live
            )
            self.assertEqual(r_tl["status"], "TIME_LIMIT")
            self.assertFalse(r_tl["endpoint_complete"])
            self.assertFalse(tl_live.exists())
            self.assertTrue(Path(r_tl["quarantined_path"]).is_dir())

    def test_07_crash_recovery_quarantine_lock_and_r5_short_override_guard(self) -> None:
        with tempfile.TemporaryDirectory(prefix="ct2c_crash_") as td:
            root = Path(td)
            c_canon = c2c._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=1.20, mu=0.5, seed=202, cells=12, dt_scale=1.0, engine=self.eng
            )
            # Use compact synthetic canonical contract (n_steps_override=None, planned_steps small via monkeypatch)
            c_small = dict(c_canon, n_pinch=2, n_shear=2, n_rel=2, n_hold=2, planned_steps=8, has_step_override=False, n_steps_override=None)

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

            # 3) Exclusive run lock blocks concurrent RUN_ALL and ANALYZE_ONLY
            lock_dir = root / "locked_run"
            with c2c._exclusive_run_lock(lock_dir, purpose="TEST"):
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(lock_dir), "--workers", "1"]), 1)
                self.assertEqual(c2c.main(["ANALYZE_ONLY", "--dir", str(lock_dir)]), 1)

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

            # Build compact verified contracts & synthetic completed arms for all 36 specs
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
                # Treat these compact arms as canonical for fast end-to-end orchestration test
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
                # 1st RUN_ALL -> builds stage2c_summary.json with 0 solver calls
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(out_dir), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                sum_p = out_dir / "stage2c_summary.json"
                sum1 = sum_p.read_bytes()
                # 2nd RUN_ALL -> byte-identical reuse, 0 solver calls
                self.assertEqual(c2c.main(["RUN_ALL", "--out", str(out_dir), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual(sum_p.read_bytes(), sum1)

                # Tamper summary alone (AR=9.25, physics_result=True, stage3_go=True) -> rebuilt cleanly!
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

            # ANALYZE_ONLY refuses targeting stage2c_summary.json and preserves summary SHA
            sum_sha_before = hashlib.sha256(sum_p.read_bytes()).hexdigest()
            self.assertEqual(
                c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(sum_p)]),
                1,
            )
            self.assertEqual(hashlib.sha256(sum_p.read_bytes()).hexdigest(), sum_sha_before)

            # R4-01 tar conflict test (same normalized path with differing bytes in BOTH orders -> rc=1, NO output!)
            def _make_s2b_bytes(arm_id: str, pk: float) -> tuple[bytes, bytes]:
                ro = {
                    "label": c2c.LABEL,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "arm_id": arm_id,
                    "peak_p_blade_over_sy": pk,
                }
                rb = (json.dumps(ro, indent=2) + "\n").encode("utf-8")
                rc = {"arm_id": arm_id, "result_sha256": hashlib.sha256(rb).hexdigest()}
                rcb = (json.dumps(rc, indent=2) + "\n").encode("utf-8")
                return rb, rcb

            def _write_tar(path: Path, entries: list[tuple[str, bytes]]) -> None:
                with tarfile.open(path, "w:gz") as tf:
                    for name, data in entries:
                        ti = tarfile.TarInfo(name=name)
                        ti.size = len(data)
                        tf.addfile(ti, io.BytesIO(data))

            rb1, rcb1 = _make_s2b_bytes("CLUST7_F_SHEAR_MU50_S202", 0.2335)
            rb2, rcb2 = _make_s2b_bytes("CLUST7_F_SHEAR_MU50_S202", 0.9999)

            tar_ab = Path(td) / "conflict_ab.tar.gz"
            tar_ba = Path(td) / "conflict_ba.tar.gz"
            tar_idem = Path(td) / "idem.tar.gz"
            tar_cross = Path(td) / "cross_path_conflict.tar.gz"
            _write_tar(tar_ab, [("arm/result.json", rb1), ("arm/receipt.json", rcb1), ("./arm/result.json", rb2), ("./arm/receipt.json", rcb2)])
            _write_tar(tar_ba, [("./arm/result.json", rb2), ("./arm/receipt.json", rcb2), ("arm/result.json", rb1), ("arm/receipt.json", rcb1)])
            _write_tar(tar_idem, [("arm/result.json", rb1), ("arm/receipt.json", rcb1), ("./arm/result.json", rb1), ("./arm/receipt.json", rcb1)])
            _write_tar(tar_cross, [("p1/result.json", rb1), ("p1/receipt.json", rcb1), ("p2/result.json", rb2), ("p2/receipt.json", rcb2)])

            for bad_tar in (tar_ab, tar_ba, tar_cross):
                out_bad = Path(td) / f"out_{bad_tar.stem}.json"
                self.assertEqual(
                    c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_bad), "--stage2b-archive", str(bad_tar)]),
                    1,
                )
                self.assertFalse(out_bad.exists(), f"published output despite archive conflict {bad_tar}")

            out_ok = Path(td) / "out_idem.json"
            self.assertEqual(
                c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_ok), "--stage2b-archive", str(tar_idem)]),
                0,
            )
            self.assertTrue(out_ok.is_file())
            an_neg = json.loads(out_ok.read_text(encoding="utf-8"))
            # Unmocked canonical contracts MUST reject compact 8-step synthetic arms!
            self.assertEqual(an_neg["qc"]["n_arms_verified"], 0)
            self.assertEqual(len(an_neg["missing_or_invalid_arms"]), 36)
            self.assertEqual(hashlib.sha256(sum_p.read_bytes()).hexdigest(), sum_sha_before)

            # Verify real archived Stage 2B receipts directory loads cleanly (32/32 records) AND positive ANALYZE_ONLY crosschecks 12c pairs!
            real_s2b = REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/arm_receipts"
            if real_s2b.is_dir():
                recs = c2c.load_stage2b_archive_records_strict(real_s2b)
                self.assertEqual(len(recs), 32)
                out_pos = Path(td) / "out_pos.json"
                orig_exp = c2c._expected_arm_contract

                def _compact_contract(**kw):
                    kw2 = dict(kw, n_steps_override=2)
                    c_tmp = orig_exp(**kw2)
                    return dict(c_tmp, has_step_override=False, n_steps_override=None)

                with mock.patch.object(c2c, "_expected_arm_contract", side_effect=_compact_contract):
                    self.assertEqual(
                        c2c.main(["ANALYZE_ONLY", "--dir", str(out_dir), "--analysis-out", str(out_pos), "--stage2b-archive", str(real_s2b)]),
                        0,
                    )
                an_pos = json.loads(out_pos.read_text(encoding="utf-8"))
                self.assertEqual(an_pos["qc"]["n_arms_verified"], 36)
                # 6 of 8 (s101 mu=0.0 [2] + s202 mu=0.0,0.5 [4]; s101 mu=0.5 is in Stage 2 archive)
                self.assertEqual(an_pos["stage2b_12c_crosscheck"]["n_stage2b_records_loaded"], 32)
                self.assertEqual(an_pos["stage2b_12c_crosscheck"]["n_12c_pairs_compared"], 6)
                self.assertEqual(hashlib.sha256(sum_p.read_bytes()).hexdigest(), sum_sha_before)


if __name__ == "__main__":
    unittest.main(verbosity=2)
