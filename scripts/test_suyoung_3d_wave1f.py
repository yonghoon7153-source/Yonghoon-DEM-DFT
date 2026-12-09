#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1F tooling, Layer 2, and ibb 3-GPU LPT block.

Directly exercises the locked producer scripts/suyoung_3d_am_benchmark.py (argparse, SID constants,
compute_voxel_metrics_and_tau2 output schema, floor-subtracted receipt schema, physical clock) and
fake-Slurm execution of run_wave1f_ibb.sh / w1f_ibb.sh / w1f_ibb_block.txt (0 GPU runs, 0 remote calls).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
W1F_DIR = REPO / "docs" / "reviews" / "suyoung_3d_wave1f_m3_qual_20261209"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1f as w1f  # noqa: E402


def _make_real_schema_receipt(
    arm_name: str,
    *,
    phi_def: float = 0.7800,
    phi_at_target: float = 0.7791,
    f_am_hold: float = 0.620,
    f_am_target: float = 0.618,
    p_top_t: float = 0.305,
    p_bot_t: float = 0.298,
    p_top_h: float = 0.301,
    p_bot_h: float = 0.299,
    tau2_val: float = 2.50,
    sigma_rel: float = 0.140,
    pack_sha: str | None = None,
    recontact_only: bool = False,
) -> dict:
    """Build a receipt matching the EXACT locked producer w1f_route_ii_bc_v2 (76d0cf3a...) schema."""
    spec = w1f.WAVE1F_REGISTERED_ARMS[arm_name]
    lx, ly, lz = 20.0, 20.0, 18.0
    c = int(spec["cells_per_d_se"])
    nx = int(round(lx * c))
    ny = int(round(ly * c))
    nz = int(round(lz * c))
    dx = 1.0 / float(nx)
    dx_um = lx / float(nx)
    sz = int(spec["grid_origin_shift_dx"][2])
    k_floor = c // 2 + sz
    z_floor_box = float(k_floor) * dx
    z_at_target_box = 0.560000
    z_after_load_box = 0.556000
    z_tgt_above_um = round((z_at_target_box - z_floor_box) * lx, 4)
    z_end_above_um = round((z_after_load_box - z_floor_box) * lx, 6)
    nz_bed = max(4, int(round((z_after_load_box - z_floor_box) / dx)))

    clk = bm.compute_3way_physical_clock_schedule(
        am_model="full_mpm",
        cells_per_d_se=c,
        lx_um=lx,
        d_se_um=1.0,
        e_se_gpa=22.06,
        nu_se=0.36,
        e_am_gpa=140.0,
        nu_am=0.25,
        platen_mach=float(spec["platen_mach"]),
        hold_steps=400,
        max_unload_steps=16000,
        clock_ref_cells_per_d_se=6,
        dens_gen=w1f.WAVE1F_DENS_GEN,
    )
    v_wall = float(clk["v_wall"])
    t_hold = float(clk["hold_time_phys_target"])
    p_sha = pack_sha or hashlib.sha256(f"pack-{spec['seed']}".encode()).hexdigest()
    npz_sha = hashlib.sha256(f"npz-{arm_name}".encode()).hexdigest()

    # Trace matches producer L4921 / L4977: z_lid_um is floor-subtracted (z - z_floor_box) * lx
    trace = [
        {"step": 100, "phase": "load", "p_top_gpa": 0.10, "p_bot_gpa": 0.10, "z_lid_um": round(z_tgt_above_um + 1.0, 4)},
        {"step": 200, "phase": "load", "p_top_gpa": 0.25, "p_bot_gpa": 0.24, "z_lid_um": round(z_tgt_above_um + 0.3, 4)},
        {"step": 300, "phase": "load_target", "p_top_gpa": p_top_t, "p_bot_gpa": p_bot_t, "z_lid_um": z_tgt_above_um},
        {"step": 350, "phase": "hold_servo", "p_top_gpa": 0.303, "p_bot_gpa": 0.299, "z_lid_um": round((0.558 - z_floor_box) * lx, 4)},
        {"step": 400, "phase": "hold_servo", "p_top_gpa": p_top_h, "p_bot_gpa": p_bot_h, "z_lid_um": round(z_end_above_um, 4)},
    ]

    if recontact_only:
        verdict = dict(
            real_load_reached=True,
            u4_unload_clean=True,
            finite_ok=True,
            stabilization_complete=True,
            recontact_free=False,
            detach_ok=False,
            u4_real_load_verified=False,
        )
        status = "AM_3WAY_INCOMPLETE"
        rc_after = True
        rc_cnt = 2
    else:
        verdict = dict(
            real_load_reached=True,
            u4_unload_clean=True,
            finite_ok=True,
            stabilization_complete=True,
            recontact_free=True,
            detach_ok=True,
            u4_real_load_verified=True,
        )
        status = "AM_3WAY_PASS"
        rc_after = False
        rc_cnt = 0

    rec = {
        "label": w1f.WAVE1F_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "name": arm_name,
        "am_model": "full_mpm",
        "arch": "cuda",
        "seed": int(spec["seed"]),
        "box_um": [lx, ly, lz],
        "d_am_um": 6.0,
        "d_se_um": 1.0,
        "n_am": 16,
        "n_se": 2555,
        "pack_sha256": p_sha,
        "cells_per_d_se": c,
        "grid": [nx, ny, nz],
        "dx_um": round(dx_um, 5),
        "grid_origin_shift_dx": list(spec["grid_origin_shift_dx"]),
        "z_floor_box": round(z_floor_box, 6),
        "z_floor_um": round(z_floor_box * lx, 5),
        "z_after_load_box": round(z_after_load_box, 6),
        "z_lid_load_target_um": z_end_above_um,
        "load_target_nz_expected": nz_bed,
        "target_gpa": 0.30,
        "mu_se_se": 0.0,
        "mu_am_se": float(spec["mu_am_se"]),
        "mu_am_am": 0.25,
        "damp_load_dev_zeta": 0.0,
        "damp_unload_zeta": 0.05,
        "platen_mach": float(spec["platen_mach"]),
        "v_wall": v_wall,
        "t_hold_phys": round(t_hold, 6),
        "reached_target": True,
        "detached": True,
        "detach_stabilization_complete": True,
        "recontact_after_detach": rc_after,
        "recontact_event_count": rc_cnt,
        "nonfinite_count": 0,
        "phi_at_target": phi_at_target,
        "phi_deformed_j_load": phi_def,
        "p_top_at_target_gpa": p_top_t,
        "p_bot_at_target_gpa": p_bot_t,
        "f_am_top_at_target": f_am_target,
        "f_am_top_hold_end": f_am_hold,
        "p_top_hold_last25_gpa": p_top_h,
        "p_bot_hold_last25_gpa": p_bot_h,
        "w_ext_load": 0.045,
        "ke_am_over_wext_target": 4.0e-5 * (float(spec["platen_mach"]) / 0.0025) ** 2,
        "ke_se_over_wext_target": 2.0e-5 * (float(spec["platen_mach"]) / 0.0025) ** 2,
        "state_npz_sha256": npz_sha,
        "dens_gen": w1f.WAVE1F_DENS_GEN,
        "status": status,
        "verdict": verdict,
        "voxel_load": {
            "sid_contract": dict(void=bm.SID_VOID, am_s=bm.SID_AM_S, am_p=bm.SID_AM_P, se=bm.SID_SE),
            "downsample_used": 1,
            "fv_converged": True,
            "se_percolating": True,
            "se_grain_ids_valid": True,
            "phi_se_voxel": 0.35,
            "sigma_se_rel_fv": sigma_rel,
            "tau2_bulk_fv": tau2_val,
            "vox_grid": [nx, ny, nz_bed],
            "dx_um": round(dx_um, 6),
        },
        "tau2_geom16": {
            "status": "OK",
            "n_offsets": 16,
            "n_converged": 16,
            "n_percolating": 16,
            "tau2_geom16": tau2_val,
        },
        "trace": trace,
    }
    if spec["bc_mode"] == "w1f_v2":
        rec.update({
            "bc_fix_generation": w1f.WAVE1F_BC_GENERATION,
            "floor_bc": "k_floor",
            "floor_plane_k": k_floor,
            "floor_plane_box": round(z_floor_box, 6),
            "lid_bc": "linear",
            "lid_ramp_cells": None,
            "lid_control": "two_stage_servo",
            "lid_slow_trigger_frac": 0.75,
            "lid_slow_factor": 0.25,
            "lid_servo_kp": 0.5,
            "lid_v_slow": 0.25 * v_wall,
            "z_at_target_box": round(z_at_target_box, 6),
            "hold_servo_max_abs_v_over_vslow": 0.12,
        })
    return rec


class TestSuyoung3DWave1F(unittest.TestCase):
    def test_01_w1es0_p201_six_tamper_refusals_and_p301_lf(self) -> None:
        """W1ES0-P201 #1..#6 + P2-04 (non-hex & missing recompute_derived refused) + W1ES0-P301 LF."""
        tool_sha = w1f.sha256_file(SCRIPTS / "suyoung_3d_wave1f.py")
        plan_sha = w1f.compute_case_plan_sha256()
        reg_sha = w1f.compute_registry_sha256()
        good_sha = "a" * 64
        raw_results = [{"arm": "w1f_m3_mu25_v0025_8c_s101", "phi": 0.78}]

        def _recomp(rows):
            return {"count": len(rows), "phi_sum": round(sum(r["phi"] for r in rows), 6)}

        base = {
            "label": w1f.WAVE1F_LABEL,
            "registry_overridden": False,
            "tool_sha256": tool_sha,
            "case_plan_sha256": plan_sha,
            "registry_sha256": reg_sha,
            "producer_sha256": dict(w1f.WAVE1F_PRODUCER_SHA256),
            "inputs": [{"role": "primary_ref", "sha256": good_sha, "sha256_expected": good_sha, "sha256_after": good_sha, "sha256_ok": True}],
            "results": raw_results,
            "derived": _recomp(raw_results),
        }
        ok = w1f.verify_w1f_receipt_integrity(base, expected_input_roles=("primary_ref",), recompute_derived=_recomp)
        self.assertEqual(ok["rc"], 0, ok)

        # P2-04: omitting recompute_derived must REFUSE (rc=2), never silently bypass #6
        no_cb = w1f.verify_w1f_receipt_integrity(base, expected_input_roles=("primary_ref",))
        self.assertEqual(no_cb["rc"], 2)
        self.assertEqual(no_cb["status"], "REFUSED")

        # P2-04: non-hex 64-char string must REFUSE (rc=2)
        non_hex = dict(base, inputs=[{"role": "primary_ref", "sha256": "z" * 64, "sha256_expected": "z" * 64, "sha256_after": "z" * 64, "sha256_ok": True}])
        r_nh = w1f.verify_w1f_receipt_integrity(non_hex, expected_input_roles=("primary_ref",), recompute_derived=_recomp)
        self.assertEqual(r_nh["rc"], 2)

        tampers = [
            dict(base, label="TEST_ONLY_W1F"),
            dict(base, registry_overridden=True),
            dict(base, tool_sha256="0" * 64),
            dict(base, case_plan_sha256="1" * 64),
            dict(base, producer_sha256={**w1f.WAVE1F_PRODUCER_SHA256, "additives.py": "2" * 64}),
            dict(base, inputs=[]),
            dict(base, inputs=[{"role": "primary_ref", "sha256": good_sha, "sha256_expected": good_sha, "sha256_after": "3" * 64, "sha256_ok": True}]),
            dict(base, registry_sha256="4" * 64),
            dict(base, derived={"count": 1, "phi_sum": 9.99}),
        ]
        for idx, bad in enumerate(tampers):
            res = w1f.verify_w1f_receipt_integrity(bad, expected_input_roles=("primary_ref",), recompute_derived=_recomp)
            self.assertEqual(res["rc"], 2, f"tamper #{idx} not refused: {res}")

        with tempfile.TemporaryDirectory() as td:
            jp = Path(td) / "out.json"
            tp = Path(td) / "out.txt"
            w1f.write_json_atomic(jp, {"a": 1})
            w1f.write_text_atomic(tp, "x\r\ny\r\n")
            self.assertNotIn(b"\r", jp.read_bytes())
            self.assertNotIn(b"\r", tp.read_bytes())

    def test_02_p1_01_real_producer_argparse_all_9_arms(self) -> None:
        """W1F-TOOLS-P1-01: build_arm_cli_args() for all 9 arms must parse cleanly through real suyoung_3d_am_benchmark.py."""
        self.assertEqual(len(w1f.WAVE1F_REGISTERED_ARMS), 9)
        captured: list[dict] = []
        orig_run = bm.run_am_3way_benchmark

        def _fake_run(**kwargs):
            captured.append(kwargs)
            return {"status": "AM_3WAY_PASS", "verdict": {"u4_real_load_verified": True}, "trace": []}

        bm.run_am_3way_benchmark = _fake_run
        try:
            with tempfile.TemporaryDirectory() as td:
                for arm_name, spec in w1f.WAVE1F_REGISTERED_ARMS.items():
                    argv = w1f.build_arm_cli_args(arm_name, out_dir=Path(td), arch="cuda")
                    self.assertNotIn("--lx-um", argv)
                    self.assertNotIn("--cells-per-d-se", argv)
                    self.assertIn("--lx", argv)
                    self.assertIn("--cells", argv)
                    captured.clear()
                    # Exercise the real producer argparse + validate_bc_modes/validate_lid_control inside bm.main!
                    with contextlib.redirect_stdout(io.StringIO()):
                        rc_m = bm.main(argv)
                    self.assertEqual(rc_m, 0, f"arm {arm_name} failed bm.main with rc={rc_m}")
                    self.assertEqual(len(captured), 1, f"arm {arm_name} did not reach run_am_3way_benchmark")
                    kw = captured[0]
                    self.assertEqual(kw["name"], arm_name)
                    self.assertEqual(kw["am_model"], "full_mpm")
                    self.assertEqual(kw["cells_per_d_se"], spec["cells_per_d_se"])
                    self.assertAlmostEqual(kw["mu_am_se"], spec["mu_am_se"], places=12)
                    self.assertAlmostEqual(kw["platen_mach"], spec["platen_mach"], places=12)
                    self.assertEqual(kw["seed"], spec["seed"])
                    self.assertEqual(list(kw["grid_origin_shift_dx"]), list(spec["grid_origin_shift_dx"]))
                    if spec["bc_mode"] == "w1f_v2":
                        self.assertEqual(kw["floor_bc"], "k_floor")
                        self.assertEqual(kw["lid_bc"], "linear")
                        self.assertEqual(kw["lid_control"], "two_stage_servo")
                        self.assertAlmostEqual(kw["lid_servo_kp"], 0.5)
                        self.assertAlmostEqual(kw["lid_slow_trigger_frac"], 0.75)
                        self.assertAlmostEqual(kw["lid_slow_factor"], 0.25)
                    else:
                        self.assertEqual(kw["floor_bc"], "legacy")
                        self.assertEqual(kw["lid_bc"], "legacy")
                        self.assertEqual(kw["lid_control"], "constant_v_fixed_hold")
        finally:
            bm.run_am_3way_benchmark = orig_run

    def test_03_p1_02_p2_01_real_producer_receipt_schema_and_recontact_rule(self) -> None:
        """W1F-TOOLS-P1-02 & P2-01: real producer floor-subtracted heights, nested se_grain_ids_valid, w_ext_hold QC, role binding, recontact rule (na)."""
        rec = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101")
        errs = w1f.validate_w1f_arm_receipt(rec, npz_z_after_load=0.556000, npz_z_min_box=rec["z_floor_box"])
        self.assertEqual(errs, [], f"Valid real-schema receipt rejected: {errs}")

        # w_ext_hold_over_load QC must be finite float (not None!) computed from trace[hold_servo]
        fails, qc = w1f._check_arm_mechanical(rec)
        self.assertEqual(fails, [])
        self.assertIsNotNone(qc["w_ext_hold_over_load"])
        self.assertGreater(qc["w_ext_hold_over_load"], 0.0)

        # P1-02: floor penetration & mismatched target height caught
        errs_pen = w1f.validate_w1f_arm_receipt(rec, npz_z_after_load=0.556000, npz_z_min_box=rec["z_floor_box"] - 0.01)
        self.assertTrue(any("floor_penetration" in e for e in errs_pen))
        bad_h = json.loads(json.dumps(rec))
        bad_h["z_lid_load_target_um"] += 0.05
        self.assertTrue(w1f.check_two_stage_servo_heights(bad_h))

        # P2-01: empty trace, unbound mu/mach/seed/shift/am_model/v_wall, and non-recontact INCOMPLETE must all FAIL!
        for mut_name, mut_fn in [
            ("empty_trace", lambda d: d.update(trace=[])),
            ("wrong_mu", lambda d: d.update(mu_am_se=0.0)),
            ("wrong_mach", lambda d: d.update(platen_mach=0.05)),
            ("wrong_seed", lambda d: d.update(seed=999)),
            ("wrong_shift", lambda d: d.update(grid_origin_shift_dx=[0.5, 0.5, 0.0])),
            ("wrong_model", lambda d: d.update(am_model="hard_rigid")),
            ("wrong_vwall", lambda d: d.update(v_wall=d["v_wall"] * 1.01)),
            ("bad_npz_sha", lambda d: d.update(state_npz_sha256="not_hex")),
            ("bad_incomplete", lambda d: d.update(status="AM_3WAY_INCOMPLETE", recontact_after_detach=False)),
        ]:
            d = json.loads(json.dumps(rec))
            mut_fn(d)
            e = w1f.validate_w1f_arm_receipt(d)
            self.assertTrue(len(e) > 0, f"P2-01 mutation {mut_name} silently passed!")

        # Recontact rule (na): recontact-only INCOMPLETE is load-eligible with UNLOAD_RECONTACT_HOLD
        rec_rc = _make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", recontact_only=True)
        self.assertEqual(w1f.validate_w1f_arm_receipt(rec_rc), [])
        comp = w1f.classify_w1f_arm_completion("arm2", rec_rc)
        self.assertEqual(comp["completion_class"], w1f.COMPLETION_RECONTACT_ONLY)
        self.assertEqual(comp["unload_side_status"], w1f.UNLOAD_RECONTACT_HOLD)

    def test_04_p2_02_evaluators_qs_grid_shift_and_seeds(self) -> None:
        """W1F-TOOLS-P2-02: EVAL_W1F_QS (with KE ratio & p_mean), EVAL_W1F_GRID_SHIFT (10c/0.125/6c R), EVAL_W1F_SEEDS."""
        a1 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
        a2 = _make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55, recontact_only=True)
        a3 = _make_real_schema_receipt("w1f_m3_mu25_v0025_10c_s101", phi_def=0.7840, f_am_hold=0.630, tau2_val=2.60)
        a4 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_shxy", phi_def=0.7810, f_am_hold=0.622, tau2_val=2.52)
        a5 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s202", phi_def=0.7790, f_am_hold=0.618, tau2_val=2.48)
        a6 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s303", phi_def=0.7815, f_am_hold=0.623, tau2_val=2.53)
        a7 = _make_real_schema_receipt("w1f_m3_mu25_v0025_6c_s101", phi_def=0.7720, f_am_hold=0.605, tau2_val=2.30)

        ev_qs = w1f.evaluate_w1f_qs(a1, a2)
        self.assertEqual(ev_qs["mechanical_verdict"], "GO", ev_qs)
        self.assertEqual(ev_qs["transport_verdict"], "GO", ev_qs)
        self.assertEqual(ev_qs["unload_side_status"]["arm2"], w1f.UNLOAD_RECONTACT_HOLD)
        self.assertIn("ke_am_reduction_ratio", ev_qs["primary"])
        self.assertIn("p_mean_hold_last25_rel_target", ev_qs["pair_pressure_parity"])

        ev_gs = w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7)
        self.assertEqual(ev_gs["mechanical_verdict"], "GO", ev_gs)
        self.assertEqual(ev_gs["transport_verdict"], "GO", ev_gs)
        self.assertIn("report_only_6c_R", ev_gs)
        self.assertAlmostEqual(ev_gs["report_only_6c_R"]["phi_deformed_j_load"], (0.780 - 0.772) / (0.784 - 0.780), places=5)

        ev_sd = w1f.evaluate_w1f_seeds(a1, a5, a6)
        self.assertEqual(ev_sd["mechanical_verdict"], "GO", ev_sd)
        self.assertEqual(ev_sd["transport_verdict"], "GO", ev_sd)
        self.assertIn("tau2_log_sd", ev_sd["stats"])
        self.assertEqual(ev_sd["n_distinct_packs"], 3)

        # Duplicate pack_sha256 in SEEDS must fail-closed TECH_ERROR
        a5_dup = dict(a5, pack_sha256=a1["pack_sha256"])
        ev_sd_bad = w1f.evaluate_w1f_seeds(a1, a5_dup, a6)
        self.assertEqual(ev_sd_bad["mechanical_verdict"], "TECH_ERROR")

    def test_05_p2_03_split_lid_spikes_boundary_conservation_and_m6(self) -> None:
        """W1F-TOOLS-P2-03: analyze_lid_spikes_split must preserve all boundary transitions (s1 + s2_tr + s2_st == all_load)."""
        dx_um = 0.125
        # Exact counterexample from W1F-TOOLS-1209: 3 spikes >= 12 MPa, 2 sitting on exact latch & transient boundaries
        trace = [
            {"step": 100, "phase": "load", "p_top_gpa": 0.100, "z_lid_um": 10.000},
            {"step": 150, "phase": "load", "p_top_gpa": 0.120, "z_lid_um": 9.900},  # +20 MPa in stage1
            {"step": 200, "phase": "load", "p_top_gpa": 0.121, "z_lid_um": 9.800},  # latch_step = 200
            {"step": 220, "phase": "load", "p_top_gpa": 0.145, "z_lid_um": 9.750},  # +24 MPa across latch boundary (s2_tr[0])
            {"step": 240, "phase": "load", "p_top_gpa": 0.146, "z_lid_um": 9.720},  # s2_tr[1]
            {"step": 260, "phase": "load", "p_top_gpa": 0.170, "z_lid_um": 9.700},  # +24 MPa across tr->steady boundary (s2_st[0])
        ]
        sp = w1f.analyze_lid_spikes_split(trace, dx_um=dx_um, latch_step=200, transient_frames=2, n_perm=100, rng_seed=0)
        for key in ("ge_4mpa", "ge_8mpa", "ge_12mpa"):
            tot = sp["all_load"][key]["n"]
            part = sp["stage1"][key]["n"] + sp["stage2_transient"][key]["n"] + sp["stage2_steady"][key]["n"]
            self.assertEqual(tot, 3)
            self.assertEqual(part, tot, f"Boundary spike drop in {key}: {part} != {tot}")
        self.assertEqual(sp["stage1"]["ge_12mpa"]["n"], 1)
        self.assertEqual(sp["stage2_transient"]["ge_12mpa"]["n"], 1)
        self.assertEqual(sp["stage2_steady"]["ge_12mpa"]["n"], 1)

    def test_06_p1_03_real_compute_voxel_metrics_and_tau2_geom16_and_c1r(self) -> None:
        """W1F-TOOLS-P1-03: aggregate_tau2_geom16 reads real producer key sigma_se_rel_fv + real .npz 16-offset & C1R."""
        # Real compute_voxel_metrics_and_tau2 output on a tiny percolating 6x6x6 SE grid (pure NumPy, fast!)
        nx, ny, nz = 6, 6, 6
        dx = 1.0 / nx
        lx_um = 6.0
        pts = []
        gids = []
        gid = 0
        for i in range(nx):
            for j in range(ny):
                for k in range(nz):
                    # Leave one void column at (0,0) so porosity > 0 while SE percolates cleanly
                    if i == 0 and j == 0:
                        continue
                    for ox in (0.25, 0.75):
                        for oy in (0.25, 0.75):
                            for oz in (0.25, 0.75):
                                pts.append([(i + ox) * dx, (j + oy) * dx, (k + oz) * dx])
                                gids.append(gid)
                    gid += 1
        se_pts = np.asarray(pts, dtype=np.float32)
        se_gids = np.asarray(gids, dtype=np.int32)
        pvol = (dx ** 3) / 8.0
        real_row = bm.compute_voxel_metrics_and_tau2(
            se_pts_box=se_pts,
            am_centers_box=np.zeros((0, 3), dtype=np.float32),
            am_radii_box=np.zeros((0,), dtype=np.float32),
            nx=nx, ny=ny, z_floor_box=0.0, z_top_box=1.0, lx_um=lx_um, ly_um=lx_um,
            downsample=1, r_gb=0.0, se_grain_ids_pts=se_gids, pvol_se_box=pvol,
        )
        self.assertIn("sigma_se_rel_fv", real_row)
        self.assertTrue(real_row["se_percolating"])
        agg = w1f.aggregate_tau2_geom16([dict(real_row) for _ in range(16)])
        self.assertEqual(agg["status"], "OK", agg)
        self.assertEqual(agg["n_percolating"], 16)
        self.assertAlmostEqual(agg["tau2_geom16"], real_row["tau2_bulk_fv"], places=5)

        # Save real producer NPZ and exercise run_tau2_geom16_from_npz end-to-end with C1R roll!
        with tempfile.TemporaryDirectory() as td:
            npz_p = Path(td) / "tiny.npz"
            bm.save_benchmark_state_npz(
                npz_p,
                se_pts_load=se_pts, se_pts_ul=se_pts, se_gids=se_gids,
                se_fids=np.zeros(len(se_pts), dtype=np.int32),
                am_centers_load_box=np.zeros((0, 3), dtype=np.float32),
                am_centers_ul_box=np.zeros((0, 3), dtype=np.float32),
                am_radii_box=np.zeros((0,), dtype=np.float32),
                z_floor_box=0.0, z_after_load=1.0, z_bed_ul_um=lx_um, z_bed_load_um=lx_um,
                dx=dx, lx_um=lx_um, ly_um=lx_um, lz_um=lx_um, nx=nx, ny=ny,
                pvol_se_box=pvol, pvol_am_box=0.0,
            )
            res16 = w1f.run_tau2_geom16_from_npz(npz_p, state="load", r_gb=0.0, run_c1r=True)
            self.assertEqual(res16["status"], "OK", res16)
            self.assertEqual(res16["n_percolating"], 16)
            self.assertIn(res16["c1r_roll"]["status"], ("EXACT", "WITHIN_TOL"))

    def test_07_p1_04_p3_01_layer2_sid_se_6_noper_axes_t7_coarea_t2_and_seed_guard(self) -> None:
        """W1F-TOOLS-P1-04 & P3-01: SID_SE=6, periodic_xy=False axes, T7 planar (1,0,0)/(1,1,0)/(1,1,1) coarea, T1/T2/T4/T5/T8/T12/T13(None)/T14 & 3 mutations."""
        # Verify constants match locked producer
        self.assertEqual(w1f.SID_AM_P, bm.SID_AM_P)
        self.assertEqual(w1f.SID_SE, bm.SID_SE)

        # P1-04a: Real producer codes (SID_AM_P=2, SID_SE=6) + P1-04b: periodic_xy=False x vs z single-face exactness
        ph_x = np.zeros((8, 8, 8), dtype=np.int32)
        amg = np.full((8, 8, 8), -1, dtype=np.int32)
        seg = np.full((8, 8, 8), -1, dtype=np.int32)
        ph_x[3, 3, 3] = bm.SID_AM_P; amg[3, 3, 3] = 0
        ph_x[4, 3, 3] = bm.SID_SE; seg[4, 3, 3] = 10
        ph_x[5, 3, 3] = bm.SID_SE; seg[5, 3, 3] = 11
        r_x = w1f.compute_layer2_coverage_interface(ph_x, amg, seg, dx_um=1.0, periodic_xy=False)
        self.assertEqual(r_x["am_se_face_count"], 1)
        self.assertEqual(r_x["am_se_face_dir_counts"], [1, 0, 0])
        self.assertAlmostEqual(r_x["C_end_0"], 1.0 / 6.0, places=12)
        self.assertEqual(r_x["se_se_pair_count"], 1)

        ph_z = np.zeros((8, 8, 8), dtype=np.int32)
        amgz = np.full((8, 8, 8), -1, dtype=np.int32)
        segz = np.full((8, 8, 8), -1, dtype=np.int32)
        ph_z[3, 3, 3] = bm.SID_AM_P; amgz[3, 3, 3] = 0
        ph_z[3, 3, 4] = bm.SID_SE; segz[3, 3, 4] = 10
        r_z = w1f.compute_layer2_coverage_interface(ph_z, amgz, segz, dx_um=1.0, periodic_xy=False)
        self.assertEqual(r_z["am_se_face_count"], 1)
        self.assertEqual(r_z["am_se_face_dir_counts"], [0, 0, 1])

        # T7: Planar (1,0,0), (1,1,0), (1,1,1) Q1 Euclidean coarea exactness (< 1% error on interior)
        # (1) (0,0,1) flat slab 8x8 -> exact area = 64.0
        ph_001 = np.full((8, 8, 8), bm.SID_SE, dtype=np.int32)
        ph_001[:, :, :4] = bm.SID_AM_P
        amg_001 = np.where(ph_001 == bm.SID_AM_P, 0, -1).astype(np.int32)
        seg_001 = np.where(ph_001 == bm.SID_SE, 0, -1).astype(np.int32)
        r_001 = w1f.compute_layer2_coverage_interface(ph_001, amg_001, seg_001, dx_um=1.0, periodic_xy=True)
        self.assertAlmostEqual(r_001["am_se_area_coarea_um2"], 64.0, places=6)

        # (2) (1,1,0) periodic diagonal slab on 16x16x8 -> 2 diagonal planes (or single non-periodic slab on 16x16x8)
        # Use non-periodic 16x16x8: plane x + y <= 15 has true interior cross-section length 15*sqrt(2) x height 7
        ii, jj, kk = np.indices((16, 16, 8))
        ph_110 = np.where(ii + jj <= 15, bm.SID_AM_P, bm.SID_SE).astype(np.int32)
        amg_110 = np.where(ph_110 == bm.SID_AM_P, 0, -1).astype(np.int32)
        seg_110 = np.where(ph_110 == bm.SID_SE, 0, -1).astype(np.int32)
        r_110 = w1f.compute_layer2_coverage_interface(ph_110, amg_110, seg_110, dx_um=1.0, periodic_xy=False)
        # Raw staircase area = 29 * 8 = 232 (inflated ~sqrt(2)); Q1 coarea on (15x15x7) dual box = 15 * sqrt(2) * 7 = 148.492
        true_110 = 15.0 * math.sqrt(2.0) * 7.0
        self.assertAlmostEqual(r_110["am_se_area_coarea_um2"], true_110, delta=0.05 * true_110)
        self.assertGreater(r_110["am_se_area_raw_um2"], 1.3 * r_110["am_se_area_coarea_um2"])

        # (3) (1,1,1) central hexagon plane i+j+k <= 19 in 14x14x14 (dual box L=13 -> exact hexagon area (3*sqrt(3)/4)*13^2)
        ii3, jj3, kk3 = np.indices((14, 14, 14))
        ph_111 = np.where(ii3 + jj3 + kk3 <= 19, bm.SID_AM_P, bm.SID_SE).astype(np.int32)
        amg_111 = np.where(ph_111 == bm.SID_AM_P, 0, -1).astype(np.int32)
        seg_111 = np.where(ph_111 == bm.SID_SE, 0, -1).astype(np.int32)
        r_111 = w1f.compute_layer2_coverage_interface(ph_111, amg_111, seg_111, dx_um=1.0, periodic_xy=False)
        true_111 = 0.75 * math.sqrt(3.0) * (13.0 ** 2)
        self.assertAlmostEqual(r_111["am_se_area_coarea_um2"], true_111, delta=0.01 * true_111)
        self.assertGreater(r_111["am_se_area_raw_um2"], 1.6 * r_111["am_se_area_coarea_um2"])

        # T1 + T2 (h-ladder discretization bias shrinks as grid refines!)
        c_exact = w1f.analytic_sphere_cap_coverage(3.0, 0.5, 3.2)
        self.assertAlmostEqual(c_exact, 0.00546875, places=12)
        errs_h = []
        for ngrid in (12, 24):
            h = 10.0 / ngrid
            cx, cy, cz = np.meshgrid(
                (np.arange(ngrid) + 0.5) * h,
                (np.arange(ngrid) + 0.5) * h,
                (np.arange(ngrid) + 0.5) * h,
                indexing="ij",
            )
            d_am = np.sqrt((cx - 5.0) ** 2 + (cy - 5.0) ** 2 + (cz - 5.0) ** 2)
            ph_s = np.where(d_am <= 3.0, bm.SID_AM_P, bm.SID_SE).astype(np.int32)
            amg_s = np.where(ph_s == bm.SID_AM_P, 0, -1).astype(np.int32)
            seg_s = np.where(ph_s == bm.SID_SE, 0, -1).astype(np.int32)
            rs = w1f.compute_layer2_coverage_interface(ph_s, amg_s, seg_s, dx_um=h, periodic_xy=False)
            true_area = 4.0 * math.pi * 9.0
            errs_h.append(abs(rs["am_se_area_coarea_um2"] - true_area) / true_area)
        self.assertLess(errs_h[1], errs_h[0], f"T2 h-ladder coarea error did not shrink: {errs_h}")

        # T4 (xy periodic invariance), T5 (z non-periodic), T8 (void gap = 0), T12 (unchanged delta_C == 0), T14 (missing phase None)
        ph_t4 = np.zeros((10, 10, 8), dtype=np.int32)
        amg_t4 = np.full((10, 10, 8), -1, dtype=np.int32)
        seg_t4 = np.full((10, 10, 8), -1, dtype=np.int32)
        ph_t4[0, 5, 3] = bm.SID_AM_P; amg_t4[0, 5, 3] = 0
        ph_t4[9, 5, 3] = bm.SID_SE; seg_t4[9, 5, 3] = 1
        ph_t4[4, 4, 0] = bm.SID_AM_P; amg_t4[4, 4, 0] = 1
        ph_t4[4, 4, 7] = bm.SID_SE; seg_t4[4, 4, 7] = 2  # T5: z wrap must NOT count!
        r_p = w1f.compute_layer2_coverage_interface(ph_t4, amg_t4, seg_t4, dx_um=0.5, vox_phase_seed=ph_t4, vox_am_gid_seed=amg_t4, periodic_xy=True)
        r_shift = w1f.compute_layer2_coverage_interface(np.roll(ph_t4, 5, axis=0), np.roll(amg_t4, 5, axis=0), np.roll(seg_t4, 5, axis=0), dx_um=0.5, periodic_xy=True)
        self.assertEqual(r_p["am_se_face_count"], 1)  # xy wrap counted (1), z wrap NOT counted (0)
        self.assertEqual(r_p["C_end_0"], r_shift["C_end_0"])
        self.assertEqual(r_p["delta_C"], 0.0)  # T12

        # Mutation 1 (periodic_xy=False drops xy wrap contact!)
        r_noper = w1f.compute_layer2_coverage_interface(ph_t4, amg_t4, seg_t4, dx_um=0.5, periodic_xy=False)
        self.assertEqual(r_noper["am_se_face_count"], 0)
        # Mutation 2 (occlusion-off changes free surface denominator!)
        ph_occ = np.zeros((6, 6, 6), dtype=np.int32)
        amg_occ = np.full((6, 6, 6), -1, dtype=np.int32)
        seg_occ = np.full((6, 6, 6), -1, dtype=np.int32)
        ph_occ[2, 2, 2] = bm.SID_AM_P; amg_occ[2, 2, 2] = 0
        ph_occ[3, 2, 2] = bm.SID_AM_P; amg_occ[3, 2, 2] = 1
        ph_occ[2, 3, 2] = bm.SID_SE; seg_occ[2, 3, 2] = 1
        r_excl = w1f.compute_layer2_coverage_interface(ph_occ, amg_occ, seg_occ, dx_um=0.5, exclude_am_am=True)
        r_incl = w1f.compute_layer2_coverage_interface(ph_occ, amg_occ, seg_occ, dx_um=0.5, exclude_am_am=False)
        self.assertNotEqual(r_excl["am_free_surface_face_count"], r_incl["am_free_surface_face_count"])
        # Mutation 3 (seed subtraction off -> delta_C is None vs finite when seed given!)
        r_noseed = w1f.compute_layer2_coverage_interface(ph_t4, amg_t4, seg_t4, dx_um=0.5, vox_phase_seed=None)
        self.assertIsNone(r_noseed["delta_C"])
        self.assertIsNotNone(r_p["delta_C"])

        # T14 missing phase -> None
        ph_only_am = np.zeros((4, 4, 4), dtype=np.int32); ph_only_am[1, 1, 1] = bm.SID_AM_P
        r_no_se = w1f.compute_layer2_coverage_interface(ph_only_am, np.where(ph_only_am == bm.SID_AM_P, 0, -1), np.full((4, 4, 4), -1), dx_um=0.5)
        self.assertIsNone(r_no_se["se_se_pair_count"])

        # T13 seed guard + P3-01 None z_floor_box must return rc=2 REFUSED (NOT TypeError!)
        exp_m = {"pack_sha256": "a" * 64, "n_pts_se": 100, "n_pts_am": 50, "se_gids_sha256": "b" * 64, "z_floor_box": 0.025, "am_centers_init_um": [[1.0, 2.0, 3.0]]}
        self.assertEqual(w1f.verify_layer2_seed_guard(exp_m, dict(exp_m))["rc"], 0)
        self.assertEqual(w1f.verify_layer2_seed_guard(exp_m, dict(exp_m, z_floor_box=None))["rc"], 2)
        self.assertEqual(w1f.verify_layer2_seed_guard(exp_m, dict(exp_m, se_gids_sha256="c" * 64))["rc"], 2)

    def test_08_p1_05_p2_04_ibb_block_lint_and_fake_slurm_check_start_resume_rc1(self) -> None:
        """W1F-TOOLS-P1-05 & P2-04: ibb block --check, bash -n, and real fake-Slurm check/start/rc=1-continue/resume/collect."""
        gen = SCRIPTS / "make_suyoung_3d_wave1f_ibb_block.py"
        blk = W1F_DIR / "w1f_ibb_block.txt"
        job_sh = W1F_DIR / "run_wave1f_ibb.sh"
        tool_sh = W1F_DIR / "w1f_ibb.sh"
        self.assertTrue(blk.is_file() and job_sh.is_file() and tool_sh.is_file())

        p = subprocess.run([sys.executable, str(gen), "--check"], capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        txt = blk.read_text(encoding="utf-8")
        self.assertNotIn("!", txt)
        self.assertNotIn("\t", txt)
        self.assertNotIn("\r", txt)
        self.assertIn("--qos=rtx3090-5", txt)
        self.assertIn("--gres=gpu:rtx3090:3", txt)
        self.assertIn("--cpus-per-task=60", txt)
        self.assertIn("two_stage_servo", txt)
        self.assertIn("0.125 0.125 0.0", txt)

        bash = shutil.which("bash")
        if bash is None or sys.platform.startswith("win"):
            self.skipTest("fake-Slurm POSIX bash test runs on Linux/WSL")

        self.assertEqual(subprocess.run([bash, "-n", str(blk)]).returncode, 0)

        with tempfile.TemporaryDirectory() as td:
            home = Path(td) / "home"
            fake_bin = Path(td) / "bin"
            sdir = Path(td) / "slurm"
            home.mkdir(); fake_bin.mkdir(); sdir.mkdir()
            (sdir / "jobs.json").write_text("[]", encoding="utf-8")
            (sdir / "sinfo.txt").write_text(
                "gpu01                                   idle            0/64/0/64               gpu:rtx3090:4(S:0-1)                            gpu:rtx3090:0(IDX:N/A)\n",
                encoding="utf-8",
            )

            def _mk(name: str, body: str) -> None:
                fp = fake_bin / name
                fp.write_text(body, encoding="utf-8", newline="\n")
                fp.chmod(0o755)

            py = sys.executable
            _mk("sinfo", '#!/bin/bash\ncat "$FAKE_SLURM_DIR/sinfo.txt"\n')
            _mk("squeue", f"""#!{py}
import json, os, sys
D = os.environ["FAKE_SLURM_DIR"]
jobs = json.load(open(os.path.join(D, "jobs.json")))
args = sys.argv[1:]
fmt = "%i %j %T"; jid = None
for i, a in enumerate(args):
    if a in ("-o", "--format"): fmt = args[i+1]
    if a in ("-j", "--jobs"): jid = args[i+1]
for j in jobs:
    if jid and str(j["id"]) != jid: continue
    s = fmt
    for k, v in (("%i", j["id"]), ("%j", j["name"]), ("%T", j["state"]), ("%q", j["qos"]), ("%C", j["cpus"]), ("%D", 1), ("%b", j["gres"]), ("%M", "0:01"), ("%l", "24:00:00"), ("%r", "None")):
        s = s.replace(k, str(v))
    print(s)
""")
            _mk("sbatch", f"""#!{py}
import json, os, re, subprocess, sys
D = os.environ["FAKE_SLURM_DIR"]
args = sys.argv[1:]
script = [a for a in args if not a.startswith("-")][0]
sargs = args[args.index(script)+1:]
txt = open(script).read()
name = re.search(r"^#SBATCH --job-name=(\\S+)", txt, re.M).group(1)
outp = re.search(r"^#SBATCH --output=(\\S+)", txt, re.M).group(1).replace("%x", name).replace("%j", "77701")
env = dict(os.environ, SLURM_JOB_ID="77701", SLURM_JOB_NAME=name, SLURM_SUBMIT_DIR=os.getcwd(), SLURM_JOB_NUM_NODES="1", SLURM_CPUS_PER_TASK="60", CUDA_VISIBLE_DEVICES="0,1,2")
with open(outp, "w") as fo:
    rc = subprocess.call(["bash", script] + sargs, cwd=os.getcwd(), env=env, stdout=fo, stderr=subprocess.STDOUT)
open(os.path.join(D, "job_rc"), "w").write(str(rc))
print("77701")
""")
            _mk("sacct", '#!/bin/bash\necho "77701|w1f_full|COMPLETED|00:00:02|0:0|100K|gres/gpu=3"\n')
            _mk("nvidia-smi", '#!/bin/bash\necho "NVIDIA GeForce RTX 3090, 24576 MiB, 550.54"\n')

            # Fake ~/gpu-venv
            venv_bin = home / "gpu-venv" / "bin"
            venv_bin.mkdir(parents=True)
            (venv_bin / "activate").write_text('export VIRTUAL_ENV="$HOME/gpu-venv"\nexport PATH="$VIRTUAL_ENV/bin:$PATH"\n', encoding="utf-8", newline="\n")
            stub_py = venv_bin / "python"
            stub_py.write_text(f"""#!{py}
import hashlib, json, os, sys
D = os.environ["FAKE_SLURM_DIR"]
argv = sys.argv[1:]
if len(argv) >= 2 and argv[0] == "-c" and "W1F_VERSION_PROBE" in argv[1]:
    print("W1F_VERSION_PROBE 3.10.20 1.26.4 1.7.3")
    sys.exit(0)
if argv and argv[0].endswith("suyoung_3d_am_benchmark.py"):
    sub = argv[1]; rest = argv[2:]
    def opt(k):
        return rest[rest.index(k)+1] if k in rest else None
    if sub == "U10_UNIT":
        open(opt("--out"), "w").write(json.dumps({{"status": "U10_AM_3WAY_PASS"}}) + "\\n")
        sys.exit(0)
    if sub == "RUN_3WAY":
        nm = opt("--name"); out = opt("--out"); npz = opt("--save-state")
        with open(os.path.join(D, "recorded_argvs.jsonl"), "a") as f:
            f.write(json.dumps({{"name": nm, "argv": rest, "cvd": os.environ.get("CUDA_VISIBLE_DEVICES")}}) + "\\n")
        data = ("NPZ-" + nm).encode()
        open(npz, "wb").write(data)
        inc = (nm == "w1f_m3_mu25_v00125_8c_s101")
        rec = {{"name": nm, "label": opt("--label"), "status": "AM_3WAY_INCOMPLETE" if inc else "AM_3WAY_PASS",
                "recontact_after_detach": inc, "recontact_event_count": 1 if inc else 0, "nonfinite_count": 0,
                "verdict": {{"u4_real_load_verified": not inc}}, "state_npz_sha256": hashlib.sha256(data).hexdigest()}}
        open(out, "w").write(json.dumps(rec) + "\\n")
        sys.exit(1 if inc else 0)
os.execv({py!r}, [{py!r}] + argv)
""", encoding="utf-8", newline="\n")
            stub_py.chmod(0o755)

            # Stage producer code bundle into ~/suyoung3d_w1f_20261209/w1f_code_76d0cf3a7.tgz
            run_dir = home / "suyoung3d_w1f_20261209"
            run_dir.mkdir(parents=True)
            tgz_p = run_dir / "w1f_code_76d0cf3a7.tgz"
            with tarfile.open(tgz_p, "w:gz") as tf:
                for fn in ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py"):
                    tf.add(SCRIPTS / fn, arcname=f"code/scripts/{fn}")

            env = dict(os.environ, HOME=str(home), USER="testuser", PATH=f"{fake_bin}:{os.environ['PATH']}", FAKE_SLURM_DIR=str(sdir))
            # 1) Paste block into bash -> installs files, unpacks code tarball, runs check (never submits!)
            r_paste = subprocess.run([bash], input=txt, text=True, cwd=str(home), env=env, capture_output=True, timeout=60)
            self.assertEqual(r_paste.returncode, 0, r_paste.stdout + r_paste.stderr)
            self.assertFalse((run_dir / "w1f_jobid.txt").exists(), "Paste block must NOT submit!")

            # 2) Direct run without --confirm-first-author-go must refuse rc=2
            r_nogo = subprocess.run([bash, str(run_dir / "run_wave1f_ibb.sh")], cwd=str(run_dir), env=env, capture_output=True, text=True)
            self.assertEqual(r_nogo.returncode, 2)

            # 3) start from $HOME (tests cd "$RUN" fix!) -> runs 3 GPU lanes; arm 2 returns rc=1 recontact yet all 9 arms finish!
            r_start = subprocess.run([bash, str(run_dir / "w1f_ibb.sh"), "start"], cwd=str(home), env=env, capture_output=True, text=True, timeout=120)
            self.assertEqual(r_start.returncode, 0, r_start.stdout + r_start.stderr)
            rec_lines = [json.loads(ln) for ln in (sdir / "recorded_argvs.jsonl").read_text().splitlines() if ln.strip()]
            self.assertEqual(len(rec_lines), 9, f"Expected all 9 arms even with arm2 rc=1, got {len(rec_lines)}")
            self.assertEqual({r["cvd"] for r in rec_lines}, {"0", "1", "2"})

            # Verify EVERY argv recorded from real run_wave1f_ibb.sh parses cleanly through real suyoung_3d_am_benchmark.py!
            orig_run = bm.run_am_3way_benchmark
            orig_cwd = os.getcwd()
            bm.run_am_3way_benchmark = lambda **kw: {"status": "AM_3WAY_PASS", "verdict": {"u4_real_load_verified": True}, "trace": []}
            try:
                os.chdir(td)
                for row in rec_lines:
                    with contextlib.redirect_stdout(io.StringIO()):
                        rc_m = bm.main(["RUN_3WAY"] + row["argv"])
                    self.assertEqual(rc_m, 0, f"Recorded argv failed real producer parser for {row['name']}: {row['argv']}")
            finally:
                os.chdir(orig_cwd)
                bm.run_am_3way_benchmark = orig_run

            # 4) Second start must refuse (outputs already exist), while resume succeeds and skips all 9 done arms!
            r_dup = subprocess.run([bash, str(run_dir / "w1f_ibb.sh"), "start"], cwd=str(home), env=env, capture_output=True, text=True, timeout=60)
            self.assertNotEqual(r_dup.returncode, 0)
            r_res = subprocess.run([bash, str(run_dir / "w1f_ibb.sh"), "resume"], cwd=str(home), env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(r_res.returncode, 0, r_res.stdout + r_res.stderr)
            rec_lines_after = [json.loads(ln) for ln in (sdir / "recorded_argvs.jsonl").read_text().splitlines() if ln.strip()]
            self.assertEqual(len(rec_lines_after), 9, "resume re-ran already-done arms!")

            # 5) collect builds redacted archive with zero $HOME leaks in logs/markers
            r_col = subprocess.run([bash, str(run_dir / "w1f_ibb.sh"), "collect"], cwd=str(home), env=env, capture_output=True, text=True, timeout=60)
            self.assertEqual(r_col.returncode, 0, r_col.stdout + r_col.stderr)
            self.assertTrue((run_dir / "w1f_ibb_jsons_77701.tgz").is_file())

    def test_09_p1_02_qs_ke_sliding_flag(self) -> None:
        """W1F-TOOLS2-P1-02: ideal KE ~ v^2 (ratio=4.0, exp=2.0) must NOT set ke_sliding_mixed_flag; ratio=2.5 (<3.0) MUST set True."""
        a1 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
        a2 = _make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55)
        ev_ideal = w1f.evaluate_w1f_qs(a1, a2)
        self.assertEqual(ev_ideal["mechanical_verdict"], "GO")
        self.assertAlmostEqual(ev_ideal["primary"]["ke_am_reduction_ratio"], 4.0, places=6)
        self.assertAlmostEqual(ev_ideal["primary"]["ke_am_speed_exponent"], 2.0, places=6)
        self.assertFalse(ev_ideal["primary"]["ke_sliding_mixed_flag"], "Ideal KE~v^2 (ratio=4.0) falsely flagged as sliding_mixed!")

        a2_slide = json.loads(json.dumps(a2))
        a2_slide["ke_am_over_wext_target"] = float(a1["ke_am_over_wext_target"]) / 2.5
        ev_slide = w1f.evaluate_w1f_qs(a1, a2_slide)
        self.assertTrue(ev_slide["primary"]["ke_sliding_mixed_flag"], "KE ratio=2.5 (<3.0) must set ke_sliding_mixed_flag=True!")

    def test_10_p2_01_role_binding_and_arm7_validation(self) -> None:
        """W1F-TOOLS2-P2-01: role-name mismatch and unvalidated arm7_6c must return TECH_ERROR."""
        a1 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
        a2 = _make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55)
        a3 = _make_real_schema_receipt("w1f_m3_mu25_v0025_10c_s101", phi_def=0.7840, f_am_hold=0.630, tau2_val=2.60)
        a4 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_shxy", phi_def=0.7810, f_am_hold=0.622, tau2_val=2.52)
        a6 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s303", phi_def=0.7815, f_am_hold=0.623, tau2_val=2.53)
        a8 = _make_real_schema_receipt("w1f_m3_mu00_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
        a7_bad = _make_real_schema_receipt("w1f_m3_mu25_v0025_6c_s101", phi_def=0.7720, f_am_hold=0.605, tau2_val=2.30)
        a7_bad["label"] = "TEST_ONLY_FAKE"

        self.assertEqual(w1f.evaluate_w1f_grid_shift(a1, a1, a1)["mechanical_verdict"], "TECH_ERROR")
        self.assertEqual(w1f.evaluate_w1f_qs(a8, a2)["mechanical_verdict"], "TECH_ERROR")
        self.assertEqual(w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_bad)["mechanical_verdict"], "TECH_ERROR")
        self.assertEqual(w1f.evaluate_w1f_seeds(a8, a1, a6)["mechanical_verdict"], "TECH_ERROR")

    def test_11_p1_01b_periodic_am_wrap_rasterize(self) -> None:
        """W1F-TOOLS2-P1-01b: periodic-wrapping AM sphere voxel (19, 10, 5) must get gid=0 (not 1)."""
        nx, ny, nz, dx = 20, 20, 10, 0.05
        vox_phase = np.zeros((nx, ny, nz), dtype=np.int32)
        vox_phase[0, 10, 5] = w1f.SID_AM_P
        vox_phase[18, 10, 5] = w1f.SID_AM_P
        vox_phase[19, 10, 5] = w1f.SID_AM_P
        vox_phase[10, 10, 5] = w1f.SID_AM_P
        am_pts = np.array([
            [0.025, 0.525, 0.275],
            [0.925, 0.525, 0.275],
            [0.525, 0.525, 0.275],
        ], dtype=np.float64)
        am_gids = np.array([0, 0, 1], dtype=np.int32)
        out_gids = w1f._rasterize_am_gids_to_vox(am_pts, am_gids, vox_phase, z_floor_box=0.0, dx=dx)
        self.assertEqual(int(out_gids[19, 10, 5]), 0, f"Periodic wrapped AM voxel misassigned: got {out_gids[19, 10, 5]}")

    def test_12_p1_01a_real_npz_compute_layer2_from_npz(self) -> None:
        """W1F-TOOLS2-P1-01a: real producer prepare_shifted_3way_initial_state + save_benchmark_state_npz -> compute_layer2_from_npz."""
        st = bm.prepare_shifted_3way_initial_state(
            am_model="full_mpm",
            lx_um=10.0,
            ly_um=10.0,
            lz_um=10.0,
            d_am_um=3.0,
            d_se_um=1.0,
            am_wt_frac=0.80,
            n_am_target=2,
            cells_per_d_se=4,
            grid_origin_shift_dx=[0.0, 0.0, 0.0],
            seed=101,
            dens_gen=w1f.WAVE1F_DENS_GEN,
        )
        am_pts_init = st["pts_all"][:st["n_pts_am"]]
        z_top = float(st["z_lid_init"])
        z_bed_um = (z_top - float(st["z_floor_box"])) * 10.0
        vr = bm.compute_voxel_metrics_and_tau2(
            se_pts_box=st["se_pts_box"],
            am_centers_box=st["am_c_box_init"],
            am_radii_box=st["am_r_box"],
            nx=int(st["nx"]),
            ny=int(st["ny"]),
            z_floor_box=float(st["z_floor_box"]),
            z_top_box=z_top,
            lx_um=10.0,
            ly_um=10.0,
            downsample=1,
            am_pts_box=am_pts_init,
            am_gids=st["am_gid_pts"],
            r_gb=0.0,
            se_grain_ids_pts=st["se_gid_pts"],
            return_vox=True,
            pvol_se_box=float(st["pvol_se"]),
            pvol_am_box=float(st["pvol_am"]),
        )
        bc_meta = {
            "bc_fix_generation": w1f.WAVE1F_BC_GENERATION,
            "floor_bc": "k_floor",
            "lid_bc": "linear",
            "lid_ramp_cells": None,
            "floor_plane_k": int(round(float(st["z_floor_box"]) / float(st["dx"]))),
        }
        with tempfile.TemporaryDirectory() as td:
            npz_p = Path(td) / "real_state.npz"
            rec_p = Path(td) / "real_rec.json"
            bm.save_benchmark_state_npz(
                npz_p,
                se_pts_load=st["se_pts_box"],
                se_pts_ul=st["se_pts_box"],
                se_gids=st["se_gid_pts"],
                se_fids=st["se_fids_local"],
                am_centers_load_box=st["am_c_box_init"],
                am_centers_ul_box=st["am_c_box_init"],
                am_radii_box=st["am_r_box"],
                z_after_load=z_top,
                z_bed_ul_um=z_bed_um,
                z_bed_load_um=z_bed_um,
                z_floor_box=float(st["z_floor_box"]),
                dx=float(st["dx"]),
                lx_um=10.0,
                ly_um=10.0,
                lz_um=10.0,
                nx=int(st["nx"]),
                ny=int(st["ny"]),
                grid_origin_shift_dx=[0.0, 0.0, 0.0],
                seed=101,
                pack_sha256=str(st["pack"]["pack_sha256"]),
                pvol_se_box=float(st["pvol_se"]),
                pvol_am_box=float(st["pvol_am"]),
                am_pts_load=am_pts_init,
                am_pts_ul=am_pts_init,
                am_gids=st["am_gid_pts"],
                sid_vox_load=vr["_vox"],
                vox_se_gid_load=vr["_vox_se_gid"],
                bc_fix_meta=bc_meta,
            )
            rec_payload = {
                "am_model": "full_mpm",
                "d_am_um": 3.0,
                "d_se_um": 1.0,
                "n_am": 2,
                "cells_per_d_se": 4,
                "dens_gen": w1f.WAVE1F_DENS_GEN,
                "am_centers_init_um": np.round(st["pack"]["am_centers_um"], 5).tolist(),
            }
            rec_p.write_text(json.dumps(rec_payload), encoding="utf-8")
            l2_res = w1f.compute_layer2_from_npz(npz_p, rec_p)
            self.assertEqual(l2_res["rc"], 0, f"compute_layer2_from_npz failed: {l2_res}")
            self.assertEqual(l2_res["status"], "OK")
            self.assertTrue(0.0 <= float(l2_res["C_end_0"]) <= 1.0)
            self.assertAlmostEqual(float(l2_res["C_end_0"]), float(l2_res["C_seed_0"]), places=6)

    def test_13_p3_01_nonperc_c1r_and_cli_npz(self) -> None:
        """W1F-TOOLS2-P3-01: non-percolating C1R status distinguished from TECH_ERROR and CLI EVAL_W1F_QS --arm1-npz penetration check."""
        a1 = _make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
        a2 = _make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55)
        st = bm.prepare_shifted_3way_initial_state(
            am_model="full_mpm",
            lx_um=10.0,
            ly_um=10.0,
            lz_um=10.0,
            d_am_um=3.0,
            d_se_um=1.0,
            am_wt_frac=0.80,
            n_am_target=2,
            cells_per_d_se=4,
            grid_origin_shift_dx=[0.0, 0.0, 0.0],
            seed=101,
            dens_gen=w1f.WAVE1F_DENS_GEN,
        )
        am_pts_init = st["pts_all"][:st["n_pts_am"]]
        z_top = float(st["z_lid_init"])
        z_bed_um = (z_top - float(st["z_floor_box"])) * 10.0
        bc_meta = {
            "bc_fix_generation": w1f.WAVE1F_BC_GENERATION,
            "floor_bc": "k_floor",
            "lid_bc": "linear",
            "lid_ramp_cells": None,
            "floor_plane_k": int(round(float(st["z_floor_box"]) / float(st["dx"]))),
        }
        with tempfile.TemporaryDirectory() as td:
            npz_np = Path(td) / "nonperc.npz"
            se_low = st["se_pts_box"].copy()
            se_low[:, 2] = float(st["z_floor_box"]) + 0.5 * float(st["dx"])
            bm.save_benchmark_state_npz(
                npz_np,
                se_pts_load=se_low,
                se_pts_ul=se_low,
                se_gids=st["se_gid_pts"],
                se_fids=st["se_fids_local"],
                am_centers_load_box=st["am_c_box_init"],
                am_centers_ul_box=st["am_c_box_init"],
                am_radii_box=st["am_r_box"],
                z_after_load=z_top,
                z_bed_ul_um=z_bed_um,
                z_bed_load_um=z_bed_um,
                z_floor_box=float(st["z_floor_box"]),
                dx=float(st["dx"]),
                lx_um=10.0,
                ly_um=10.0,
                lz_um=10.0,
                nx=int(st["nx"]),
                ny=int(st["ny"]),
                grid_origin_shift_dx=[0.0, 0.0, 0.0],
                seed=101,
                pack_sha256=str(st["pack"]["pack_sha256"]),
                pvol_se_box=float(st["pvol_se"]),
                pvol_am_box=float(st["pvol_am"]),
                am_pts_load=am_pts_init,
                am_pts_ul=am_pts_init,
                am_gids=st["am_gid_pts"],
                bc_fix_meta=bc_meta,
            )
            t2_np = w1f.run_tau2_geom16_from_npz(npz_np, run_c1r=True)
            self.assertEqual(t2_np["status"], "SCIENTIFIC_HOLD")
            self.assertEqual(t2_np["c1r_roll"]["status"], "SCIENTIFIC_HOLD_NON_PERCOLATING")

            a1_p = Path(td) / "a1.json"
            a2_p = Path(td) / "a2.json"
            npz_pen = Path(td) / "a1_pen.npz"
            a1_p.write_text(json.dumps(a1), encoding="utf-8")
            a2_p.write_text(json.dumps(a2), encoding="utf-8")
            np.savez(
                npz_pen,
                z_after_load=np.array([0.556000]),
                se_pts_load=np.array([[0.1, 0.1, float(a1["z_floor_box"]) - 0.02]]),
            )
            with contextlib.redirect_stdout(io.StringIO()):
                rc_cli = w1f.main(["EVAL_W1F_QS", "--arm1", str(a1_p), "--arm2", str(a2_p), "--arm1-npz", str(npz_pen)])
            self.assertEqual(rc_cli, 2, "CLI EVAL_W1F_QS --arm1-npz failed to reject floor penetration!")


if __name__ == "__main__":
    unittest.main()
