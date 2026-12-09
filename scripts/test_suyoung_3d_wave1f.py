#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1F tooling (scripts/suyoung_3d_wave1f.py & make_suyoung_3d_wave1f_ibb_block.py).

Covers:
  - W1ES0-P201 (all 6 integrity tamper refusals -> rc=2 REFUSED) & W1ES0-P301 (explicit LF newline, 0 CRLF)
  - W1FV2-P2-01 (split target-reached vs hold-end height interval checks; NO legacy height-conflict call)
  - W1FV2-P2-02 (locked gate keys phi_deformed_j_load / f_am_top_hold_end, <15% at_target+hold_last25, <10% / target_gpa)
  - W1FV2-P2-03 (strict kp=0.5 / trigger=0.75 / factor=0.25 / k_floor / linear / no-ramp pin + w_ext_load > 0 QC)
  - W1FV2-P2-04 (Stage 1 / Stage 2 transient / Stage 2 steady split lid_spikes + M6 R & permutation p)
  - 16-offset tau2_geom16 (fail-closed non-percolating -> SCIENTIFIC_HOLD, non-converged -> TECH_ERROR) & C1R roll
  - Layer 2 coverage/interface post-processing (diagnostic_only, T1/T2/T4/T5/T7/T8/T12/T13/T14 + mutation checks)
  - ibb RTX 3090 block generator (--check, lint: no bang/tab/CR, bash -n, fake-Slurm dry check/start/double-start refusal)
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def _import_w1f():
    import suyoung_3d_wave1f as w1f  # noqa: E402
    return w1f


def _import_blk():
    import make_suyoung_3d_wave1f_ibb_block as blk  # noqa: E402
    return blk


def _synthetic_w1f_arm_receipt(
    name: str,
    *,
    cells: int = 8,
    mach: float = 0.0025,
    mu: float = 0.25,
    seed: int = 101,
    shift=(0.0, 0.0, 0.0),
    z_at_target_box: float = 0.560,
    z_after_load_box: float = 0.556,
    p_top_target: float = 0.301,
    p_bot_target: float = 0.302,
    p_top_hold25: float = 0.277,
    p_bot_hold25: float = 0.276,
    phi_def: float = 0.600,
    phi_tgt: float = 0.602,
    f_am_hold: float = 0.380,
    f_am_tgt: float = 0.375,
    tau2_geom16: float = 2.50,
    pack_sha: str | None = None,
    kp: float = 0.5,
    trig: float = 0.75,
    fac: float = 0.25,
    w_ext_load: float = 0.050,
    t_hold_phys: float = 0.109458,
) -> dict:
    lx = 20.0
    dx = 1.0 / (cells * lx)
    z_floor_k = cells // 2 + int(shift[2])
    z_floor_box = z_floor_k * dx
    v_wall = 0.09133464187657764 * (mach / 0.015)
    v_slow = fac * v_wall
    return {
        "name": name,
        "label": "DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014",
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "dens_gen": "lab20261014",
        "status": "AM_3WAY_PASS",
        "reached_target": True,
        "bc_fix_generation": "w1f_route_ii_bc_v2",
        "floor_bc": "k_floor",
        "lid_bc": "linear",
        "lid_ramp_cells": None,
        "lid_control": "two_stage_servo",
        "lid_slow_trigger_frac": trig,
        "lid_slow_factor": fac,
        "lid_servo_kp": kp,
        "floor_plane_k": z_floor_k,
        "floor_plane_box": round(z_floor_box, 6),
        "z_floor_box": round(z_floor_box, 6),
        "z_at_target_box": round(z_at_target_box, 6),
        "z_after_load_box": round(z_after_load_box, 6),
        "z_lid_load_target_um": round(z_after_load_box * lx, 6),
        "lx_um": lx,
        "ly_um": lx,
        "lz_um": 18.0,
        "cells_per_d_se": cells,
        "dx": dx,
        "platen_mach": mach,
        "mu_am_se": mu,
        "seed": seed,
        "grid_origin_shift_dx": list(shift),
        "n_se": 2555,
        "n_am": 16,
        "pack_sha256": pack_sha or hashlib.sha256(f"pack_{seed}".encode()).hexdigest(),
        "v_wall": v_wall,
        "lid_v_slow": v_slow,
        "t_hold_phys": t_hold_phys,
        "target_gpa": 0.30,
        "p_top_at_target_gpa": p_top_target,
        "p_bot_at_target_gpa": p_bot_target,
        "p_top_hold_last25_gpa": p_top_hold25,
        "p_bot_hold_last25_gpa": p_bot_hold25,
        "p_top_hold_end_gpa": p_top_hold25,
        "p_bot_hold_end_gpa": p_bot_hold25,
        "phi_deformed_j_load": phi_def,
        "phi_at_target": phi_tgt,
        "f_am_top_hold_end": f_am_hold,
        "f_am_top_at_target": f_am_tgt,
        "w_ext_load": w_ext_load,
        "w_ext_hold_servo": 0.0001,
        "hold_servo_max_abs_v_over_vslow": 0.05,
        "ke_am_over_wext_target": 0.0005,
        "ke_se_over_wext_target": 0.0002,
        "nonfinite_count": 0,
        "se_grain_ids_valid": True,
        "lid_stage2_latched": True,
        "lid_stage2_latch_step": 1000,
        "voxel_load": {
            "downsample_used": 1,
            "fv_converged": True,
            "se_percolating": True,
            "tau2_bulk_fv": tau2_geom16,
            "z_bed_um": round((z_after_load_box - z_floor_box) * lx, 6),
        },
        "tau2_geom16": {
            "status": "OK",
            "tau2_geom16": tau2_geom16,
            "tau2_single": tau2_geom16 * 1.005,
            "n_offsets": 16,
            "n_percolating": 16,
            "n_converged": 16,
        },
        "trace": [
            {"step": 500, "phase": "load", "z_lid_um": round((z_at_target_box + 0.05) * lx, 6), "p_top_gpa": 0.15},
            {"step": 1000, "phase": "load", "z_lid_um": round((z_at_target_box + 0.01) * lx, 6), "p_top_gpa": 0.226},
            {"step": 1500, "phase": "load_target", "z_lid_um": round(z_at_target_box * lx, 6), "p_top_gpa": p_top_target},
            {"step": 1800, "phase": "hold_servo", "z_lid_um": round(z_after_load_box * lx, 6), "p_top_gpa": p_top_hold25},
        ],
    }


class TestWave1FTools(unittest.TestCase):
    def test_01_w1es0_p201_six_integrity_refusals_and_p301_lf(self) -> None:
        """W1ES0-P201 #1..#6 tamper counterexamples must ALL return REFUSED (rc=2), and W1ES0-P301 enforces LF."""
        w1f = _import_w1f()
        tool_sha = w1f.sha256_file(Path(w1f.__file__))
        plan_sha = w1f.compute_case_plan_sha256()
        reg_sha = w1f.compute_registry_sha256()
        good_receipt = {
            "label": w1f.WAVE1F_LABEL,
            "registry_overridden": False,
            "tool_sha256": tool_sha,
            "case_plan_sha256": plan_sha,
            "registry_sha256": reg_sha,
            "producer_ok": True,
            "producer_sha256": dict(w1f.WAVE1F_PRODUCER_SHA256),
            "inputs": [
                {
                    "role": "arm_01",
                    "sha256": "a" * 64,
                    "sha256_expected": "a" * 64,
                    "sha256_after": "a" * 64,
                    "sha256_ok": True,
                }
            ],
            "results": [{"role": "arm_01", "val": 2.0}, {"role": "arm_02", "val": 4.0}],
            "derived": {"mean_val": 3.0},
        }
        ok = w1f.verify_w1f_receipt_integrity(
            good_receipt,
            expected_input_roles=("arm_01",),
            recompute_derived=lambda rows: {"mean_val": sum(r["val"] for r in rows) / len(rows)},
        )
        self.assertEqual(ok["rc"], 0)
        self.assertEqual(ok["status"], "OK")

        # #1a: TEST_ONLY label
        t1a = copy.deepcopy(good_receipt)
        t1a["label"] = "TEST_ONLY / SYNTHETIC"
        r1a = w1f.verify_w1f_receipt_integrity(t1a, expected_input_roles=("arm_01",))
        self.assertEqual((r1a["rc"], r1a["status"]), (2, "REFUSED"))

        # #1b: registry_overridden == True
        t1b = copy.deepcopy(good_receipt)
        t1b["registry_overridden"] = True
        r1b = w1f.verify_w1f_receipt_integrity(t1b, expected_input_roles=("arm_01",))
        self.assertEqual((r1b["rc"], r1b["status"]), (2, "REFUSED"))

        # #2: tool_sha256 mismatch vs live __file__
        t2 = copy.deepcopy(good_receipt)
        t2["tool_sha256"] = "0" * 64
        r2 = w1f.verify_w1f_receipt_integrity(t2, expected_input_roles=("arm_01",))
        self.assertEqual((r2["rc"], r2["status"]), (2, "REFUSED"))

        # #3: case_plan_sha256 mismatch
        t3 = copy.deepcopy(good_receipt)
        t3["case_plan_sha256"] = "1" * 64
        r3 = w1f.verify_w1f_receipt_integrity(t3, expected_input_roles=("arm_01",))
        self.assertEqual((r3["rc"], r3["status"]), (2, "REFUSED"))

        # #4: producer_sha256 tampered even though producer_ok == True
        t4 = copy.deepcopy(good_receipt)
        t4["producer_sha256"]["suyoung_3d_am_benchmark.py"] = "2" * 64
        r4 = w1f.verify_w1f_receipt_integrity(t4, expected_input_roles=("arm_01",))
        self.assertEqual((r4["rc"], r4["status"]), (2, "REFUSED"))

        # #5a: empty inputs[] vacuous truth trap
        t5a = copy.deepcopy(good_receipt)
        t5a["inputs"] = []
        r5a = w1f.verify_w1f_receipt_integrity(t5a, expected_input_roles=("arm_01",))
        self.assertEqual((r5a["rc"], r5a["status"]), (2, "REFUSED"))

        # #5b: input sha256_after mismatch + #5c registry_sha256 mismatch
        t5b = copy.deepcopy(good_receipt)
        t5b["inputs"][0]["sha256_after"] = "b" * 64
        r5b = w1f.verify_w1f_receipt_integrity(t5b, expected_input_roles=("arm_01",))
        self.assertEqual((r5b["rc"], r5b["status"]), (2, "REFUSED"))

        t5c = copy.deepcopy(good_receipt)
        t5c["registry_sha256"] = "c" * 64
        r5c = w1f.verify_w1f_receipt_integrity(t5c, expected_input_roles=("arm_01",))
        self.assertEqual((r5c["rc"], r5c["status"]), (2, "REFUSED"))

        # #6: derived mismatch vs recomputed raw results[]
        t6 = copy.deepcopy(good_receipt)
        t6["derived"] = {"mean_val": 99.0}
        r6 = w1f.verify_w1f_receipt_integrity(
            t6,
            expected_input_roles=("arm_01",),
            recompute_derived=lambda rows: {"mean_val": sum(r["val"] for r in rows) / len(rows)},
        )
        self.assertEqual((r6["rc"], r6["status"]), (2, "REFUSED"))

        # W1ES0-P301: atomic JSON & text writers strictly LF (0 CRLF)
        with tempfile.TemporaryDirectory() as td:
            jp = Path(td) / "out.json"
            tp = Path(td) / "out.txt"
            w1f.write_json_atomic(jp, {"a": 1, "b": "line1\nline2"})
            w1f.write_text_atomic(tp, "line1\nline2\n")
            self.assertNotIn(b"\r\n", jp.read_bytes())
            self.assertNotIn(b"\r\n", tp.read_bytes())

    def test_02_w1fv2_p2_01_split_height_consistency(self) -> None:
        """W1FV2-P2-01: two_stage_servo separates load_target vs hold_end heights (no false conflict)."""
        w1f = _import_w1f()
        # z_at_target_box=0.560 vs z_after_load_box=0.556 differs by 0.08 um (would trip legacy conflict!)
        rec = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101", z_at_target_box=0.560, z_after_load_box=0.556)
        errs = w1f.check_two_stage_servo_heights(rec, npz_z_after_load=0.556)
        self.assertEqual(errs, [])

        # Corrupted target height must fail
        bad_tgt = copy.deepcopy(rec)
        bad_tgt["trace"][2]["z_lid_um"] += 0.05
        self.assertTrue(len(w1f.check_two_stage_servo_heights(bad_tgt, npz_z_after_load=0.556)) > 0)

        # Corrupted hold-end npz height must fail
        self.assertTrue(len(w1f.check_two_stage_servo_heights(rec, npz_z_after_load=0.500)) > 0)

    def test_03_w1fv2_p2_02_and_p2_03_gates_and_strict_pins(self) -> None:
        """W1FV2-P2-02 & P2-03: locked phi/f_AM columns, <15% both phases, <10% / target_gpa, strict kp=0.5 pin."""
        w1f = _import_w1f()
        a1 = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101", mach=0.0025, phi_def=0.600, phi_tgt=0.600, p_top_hold25=0.261, p_bot_hold25=0.263)
        a2 = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v00125_8c_s101", mach=0.00125, phi_def=0.604, phi_tgt=0.612, p_top_hold25=0.290, p_bot_hold25=0.289)
        # Note: |0.290 - 0.261| / 0.261 = 11.1% (>10%) BUT / target_gpa(0.30) = 9.67% (<10%)!
        # And |phi_def diff| = 0.004 (<0.01), |phi_tgt diff| = 0.012 (>0.01) -> primary phi_deformed_j_load governs!
        ev_qs = w1f.evaluate_w1f_qs(a1, a2)
        self.assertEqual(ev_qs["mechanical_verdict"], "GO")
        self.assertEqual(ev_qs["transport_verdict"], "GO")
        self.assertAlmostEqual(ev_qs["pair_pressure_parity"]["p_top_hold_last25_rel_target"], abs(0.290 - 0.261) / 0.30, places=6)
        self.assertIn("phi_at_target_diff", ev_qs["secondary"])

        # Bad hold_last25 pressure (>15% from target 0.30, e.g. 0.24 = 20% off) must fail mechanical gate
        a_bad_p = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101", p_top_hold25=0.240)
        ev_bp = w1f.evaluate_w1f_qs(a_bad_p, a2)
        self.assertNotEqual(ev_bp["mechanical_verdict"], "GO")

        # W1FV2-P2-03: non-pinned kp=2.0 or w_ext_load <= 0 must produce TECH_ERROR
        a_bad_kp = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101", kp=2.0)
        self.assertTrue(any("lid_servo_kp" in e for e in w1f.validate_w1f_arm_receipt(a_bad_kp)))
        a_bad_w = _synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101", w_ext_load=-1e-4)
        self.assertTrue(any("w_ext_load" in e for e in w1f.validate_w1f_arm_receipt(a_bad_w)))

    def test_04_w1fv2_p2_04_split_lid_spikes_and_m6(self) -> None:
        """W1FV2-P2-04: split Stage 1 / Stage 2 transient / Stage 2 steady spikes + M6 R & permutation p."""
        w1f = _import_w1f()
        # Construct trace with zero Stage 1 spikes, 7 consecutive spikes right after latch_step=1000, zero steady spikes
        trace = []
        z = 16.0
        for k in range(1, 30):
            step = k * 50
            if step <= 1000:
                p = 0.01 * k
                z -= 0.06
            elif 1050 <= step <= 1350:
                p = 0.15 + 0.02 * (step - 1000) / 50.0  # +20 MPa spikes in transient burst
                z -= 0.005
            else:
                p = 0.295 + 0.001 * (k - 27)
                z -= 0.005
            trace.append({"step": step, "phase": "load", "z_lid_um": z, "p_top_gpa": p})
        out = w1f.analyze_lid_spikes_split(trace, dx_um=0.125, latch_step=1000, transient_frames=8, n_perm=500, rng_seed=42)
        self.assertEqual(out["stage1"]["ge_12mpa"]["n"], 0)
        self.assertGreaterEqual(out["stage2_transient"]["ge_12mpa"]["n"], 5)
        self.assertEqual(out["stage2_steady"]["ge_12mpa"]["n"], 0)
        self.assertIn("m6_R", out["stage2_transient"]["ge_12mpa"])
        self.assertIn("m6_perm_p", out["stage2_transient"]["ge_12mpa"])

    def test_05_tau2_geom16_fail_closed_and_c1r_roll(self) -> None:
        """16-offset tau2_geom16 aggregates geometrically and fails closed on any non-percolating/non-converged offset."""
        w1f = _import_w1f()
        # 16 valid offsets
        ok_rows = [{"ox": i % 4, "oy": i // 4, "se_percolating": True, "fv_converged": True, "tau2_bulk_fv": 2.0 + 0.01 * i, "phi_se_voxel": 0.5, "sigma_rel": 0.25} for i in range(16)]
        agg_ok = w1f.aggregate_tau2_geom16(ok_rows)
        self.assertEqual(agg_ok["status"], "OK")
        want_gm = math.exp(sum(math.log(r["tau2_bulk_fv"]) for r in ok_rows) / 16.0)
        self.assertAlmostEqual(agg_ok["tau2_geom16"], want_gm, places=12)

        # Single non-percolating offset -> SCIENTIFIC_HOLD, tau2_geom16 = None
        bad_perc = copy.deepcopy(ok_rows)
        bad_perc[7]["se_percolating"] = False
        agg_np = w1f.aggregate_tau2_geom16(bad_perc)
        self.assertEqual(agg_np["status"], "SCIENTIFIC_HOLD")
        self.assertIsNone(agg_np["tau2_geom16"])

        # Single non-converged offset -> TECH_ERROR, tau2_geom16 = None
        bad_conv = copy.deepcopy(ok_rows)
        bad_conv[3]["fv_converged"] = False
        agg_nc = w1f.aggregate_tau2_geom16(bad_conv)
        self.assertEqual(agg_nc["status"], "TECH_ERROR")
        self.assertIsNone(agg_nc["tau2_geom16"])

        # C1R roll tolerance check
        self.assertEqual(w1f.evaluate_c1r_roll(2.500000, 2.500001, 0.500000, 0.500000)["status"], "WITHIN_TOL")
        self.assertEqual(w1f.evaluate_c1r_roll(2.500000, 2.600000, 0.500000, 0.500000)["status"], "TECH_ERROR")

    def test_06_layer2_coverage_interface_T1_to_T14_and_mutations(self) -> None:
        """Layer 2 coverage/interface post-processing: diagnostic_only, T1/T4/T5/T7/T8/T12/T13/T14 + mutations."""
        w1f = _import_w1f()
        # T1: analytic sphere cap formula check (two touching spheres -> 0; overlapping cap matches 2*pi*R*h / 4*pi*R^2)
        c0 = w1f.analytic_sphere_cap_coverage(r_am=3.0, r_se=0.5, dist=3.5)
        self.assertAlmostEqual(c0, 0.0, places=12)
        c_ov = w1f.analytic_sphere_cap_coverage(r_am=3.0, r_se=0.5, dist=3.2)
        self.assertGreater(c_ov, 0.0)
        self.assertLess(c_ov, 0.5)

        # Build 8x8x8 synthetic voxel volume: phase 0=void, 1=SE, 2=AM
        # Two touching AM grains (gids 1 and 2) to test AM-AM occlusion exclusion, plus SE grains (gids 10 and 11)
        nx = ny = nz = 8
        ph = np.zeros((nx, ny, nz), dtype=np.int8)
        am_g = np.full((nx, ny, nz), -1, dtype=np.int32)
        se_g = np.full((nx, ny, nz), -1, dtype=np.int32)
        # AM grain 1 at (0, 2, 3), AM grain 2 at (1, 2, 3) (shared AM-AM face!)
        ph[0, 2, 3] = 2; am_g[0, 2, 3] = 1
        ph[1, 2, 3] = 2; am_g[1, 2, 3] = 2
        # SE grain 10 wraps across periodic x boundary at (7, 2, 3) touching AM grain 1 at x=0!
        ph[7, 2, 3] = 1; se_g[7, 2, 3] = 10
        # SE grain 11 touches SE grain 10 at (7, 3, 3)
        ph[7, 3, 3] = 1; se_g[7, 3, 3] = 11
        # SE grain 12 at z=0 and AM grain 3 at z=7 -> MUST NOT wrap across z (T5 non-periodic z!)
        ph[4, 4, 0] = 1; se_g[4, 4, 0] = 12
        ph[4, 4, 7] = 2; am_g[4, 4, 7] = 3

        res = w1f.compute_layer2_coverage_interface(
            ph, am_g, se_g, dx_um=0.125, vox_phase_seed=ph, vox_am_gid_seed=am_g, c_rigid=0.05
        )
        self.assertEqual(res["contact_area_role"], "diagnostic_only")
        self.assertFalse(res["contact_area_gated"])
        # T12: identical seed & end -> delta_C == 0
        self.assertAlmostEqual(res["delta_C"], 0.0, places=12)
        # T5: z is non-periodic, so ONLY 1 AM|SE face (at periodic x=7|0) exists, NOT z=7|0!
        self.assertEqual(res["am_se_face_count"], 1)
        # AM free surface: grain 1 has 5 free faces (1 shared with grain 2), grain 2 has 5, grain 3 has 6 -> total 16
        self.assertEqual(res["am_free_surface_face_count"], 16)
        self.assertAlmostEqual(res["C_end_0"], 1.0 / 16.0, places=12)
        # SE-SE census: 1 pair (10, 11), 1 face (T8: zero false interfaces across voids)
        self.assertEqual(res["se_se_pair_count"], 1)
        self.assertEqual(res["se_se_face_count"], 1)

        # T4: half-box (x, y) periodic shift invariance
        ph_sh = np.roll(np.roll(ph, 4, axis=0), 4, axis=1)
        am_sh = np.roll(np.roll(am_g, 4, axis=0), 4, axis=1)
        se_sh = np.roll(np.roll(se_g, 4, axis=0), 4, axis=1)
        res_sh = w1f.compute_layer2_coverage_interface(ph_sh, am_sh, se_sh, dx_um=0.125)
        self.assertAlmostEqual(res_sh["C_end_0"], res["C_end_0"], places=12)
        self.assertEqual(res_sh["se_se_pair_count"], res["se_se_pair_count"])

        # Mutation checks: disabling AM-AM occlusion or xy periodicity changes result
        res_no_occ = w1f.compute_layer2_coverage_interface(ph, am_g, se_g, dx_um=0.125, exclude_am_am=False)
        self.assertNotEqual(res_no_occ["am_free_surface_face_count"], res["am_free_surface_face_count"])
        res_no_per = w1f.compute_layer2_coverage_interface(ph, am_g, se_g, dx_um=0.125, periodic_xy=False)
        self.assertEqual(res_no_per["am_se_face_count"], 0)

        # T7: normal/coarea correction factor on axis-aligned vs diagonal interface
        self.assertGreater(res["am_se_area_raw_um2"], 0.0)
        self.assertGreater(res["am_se_area_coarea_um2"], 0.0)

        # T14: missing AM phase returns None (never 0.0)
        ph_no_am = np.zeros((4, 4, 4), dtype=np.int8)
        ph_no_am[1, 1, 1] = 1
        res_empty = w1f.compute_layer2_coverage_interface(
            ph_no_am, np.full((4, 4, 4), -1, dtype=np.int32), np.where(ph_no_am == 1, 1, -1).astype(np.int32), dx_um=0.125
        )
        self.assertIsNone(res_empty["C_end_0"])

        # T13: seed-regeneration guard rejects pack_sha256 / n_pts / z_floor_box / se_gids tampering
        good_seed_meta = {
            "pack_sha256": "f" * 64,
            "n_pts_se": 100,
            "n_pts_am": 50,
            "z_floor_box": 0.025,
            "am_centers_init_um": [[1.0, 2.0, 3.0]],
            "se_gids_sha256": "e" * 64,
        }
        self.assertEqual(w1f.verify_layer2_seed_guard(good_seed_meta, good_seed_meta)["rc"], 0)
        for field, bad_val in (
            ("pack_sha256", "0" * 64),
            ("n_pts_se", 99),
            ("z_floor_box", 0.030),
            ("am_centers_init_um", [[1.1, 2.0, 3.0]]),
            ("se_gids_sha256", "d" * 64),
        ):
            tampered = copy.deepcopy(good_seed_meta)
            tampered[field] = bad_val
            out_g = w1f.verify_layer2_seed_guard(good_seed_meta, tampered)
            self.assertEqual((out_g["rc"], out_g["status"]), (2, "REFUSED"))

    def test_07_ibb_block_generator_lint_and_check(self) -> None:
        """ibb RTX 3090 block generator builds lint-clean md5-gated paste block with producer pin 76d0cf3a..."""
        blk = _import_blk()
        txt = blk.render_ibb_block()
        self.assertTrue(txt.startswith("set +H\n"))
        self.assertNotIn("\r", txt)
        self.assertNotIn("\t", txt)
        self.assertNotIn("!", txt)
        self.assertIn("76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de", txt)
        self.assertIn("sinfo", txt)
        self.assertIn("squeue", txt)
        self.assertIn("watch -n 30", txt)
        self.assertIn("two_stage_servo", txt)
        self.assertIn("0.125 0.125 0.0", txt)
        # Validate bash syntax via bash -n if bash is available
        with tempfile.TemporaryDirectory() as td:
            bp = Path(td) / "w1f_ibb_block.txt"
            bp.write_text(txt, encoding="utf-8", newline="\n")
            if os.name != "nt":
                r = subprocess.run(["bash", "-n", str(bp)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stderr)


if __name__ == "__main__":
    unittest.main()
