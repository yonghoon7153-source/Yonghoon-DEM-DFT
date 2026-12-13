#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1G (10c<->12c convergence & 10c qualification, v2.2).

Covers:
  - W1G-01: Origin non-percolating matched (abs_diff=None, MATCH_NON_PERCOLATING), C1R non-percolating
            matched (SCIENTIFIC_HOLD_NON_PERCOLATING), percolation mismatch (TECH_ERROR), FV unconverged
            (TECH_ERROR), composite precedence TECH_ERROR > SCIENTIFIC_HOLD > GO, 6-row Stage 1->Stage 2 matrix.
  - W1G-02: 4-term RAM preflight (MemAvailable, cgroup, Slurm-VmRSS, RLIMIT_AS-VmSize), exact Codex
            counterexample (80/64/64/50 GiB, VmSize=36 GiB -> 14 GiB < 48 GiB -> rc=2 REFUSED_INSUFFICIENT_RAM),
            Slurm-VmRSS limiting case (44 GiB < 48 GiB), exact 48 GiB vs 48 GiB - 1 B boundary,
            VmSize unreadable fail-closed, 16/28/32/48 GiB workload thresholds.
  - W1G-03: G0 composite-key unique row extraction from Wave 1F aggregate, triple SHA-256 whitelist,
            refusal of 8c C1R substitution, refusal of missing physical G0 NPZ, signed G0 evidence validation.
  - W1G-04: C1R full-precision float64 primary vs receipt 4dp/5dp secondary (exact 5.588100 vs 5.588130
            counterexample rejected as TECH_ERROR even when 4dp/5dp display matches!).
  - W1G-05: Conditional path-specific CPU decomposition T(p,v) + reverse cross-projection T(10,12)
            + non-percolating null rule.
  - W1G-06: Assigned-device GPU VRAM preflight (rejecting GPU 1 6144 MiB even when GPU 0 has 22528 MiB).
  - W1G-07: Load FV non-convergence (TECH_ERROR) vs unload FV non-convergence (UNLOAD_FV_NONCONVERGED_REPORT_ONLY),
            max_load_steps=600000 CLI binding, real locked producer argparse kw_diffs == 0.
  - W1F-TOOLS3-P3-01: Floor penetration checks BOTH SE and AM particles (>= z_floor_box - 0.6 * dx).
  - W1ES0-P201 (6 refusal checks) & W1ES0-P301 (LF-only atomic writes) & W1F-05 Layer 2 scope flags.
  - W1F-06 / Codex P5: Hygiene scanner covers file contents, filenames, tar member names, logs, SHA256SUMS.
  - Stage 2 evaluators: EVAL_W1G_QS_10C, EVAL_W1G_SHIFT_10C, EVAL_W1G_SEEDS_10C exact Decimal strict '<'.
"""
from __future__ import annotations

import copy
from decimal import Decimal
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402

GIB = 1024 ** 3


def _make_valid_arm_receipt(
    arm_name: str,
    *,
    tau2_g16: float = 5.5881,
    phi_def: float = 0.74080,
    phi_tgt: float = 0.74354,
    f_am_he: float = 0.7915,
    f_am_tgt: float = 0.7920,
    p_top_t: float = 0.30014,
    p_bot_t: float = 0.30020,
    p_top_h25: float = 0.28389,
    p_bot_h25: float = 0.30073,
    ke_am: float = 0.00035,
    ke_se: float = 0.00006,
    load_fv_conv: bool = True,
    load_perc: bool = True,
    unload_fv_conv: bool = True,
    recontact_only: bool = False,
) -> dict:
    spec = w1g.WAVE1G_REGISTERED_ARMS[arm_name]
    cells = spec["cells_per_d_se"]
    dx_um = 20.0 / (20 * cells)
    dx = 1.0 / (20 * cells)
    nx = 20 * cells
    k_floor = int(round(0.50 / dx_um))
    z_floor_box = k_floor * dx
    z_at_target_box = 0.556
    z_after_load_box = 0.555
    nz_bed = int(round((z_after_load_box - z_floor_box) / dx))
    z_after_load_box = z_floor_box + nz_bed * dx
    z_lid_at_target_um = (z_at_target_box - z_floor_box) * 20.0
    z_lid_hold_end_um = (z_after_load_box - z_floor_box) * 20.0

    pack_map = {
        101: "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
        202: "99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68",
        303: "55ca334789c3980137893007cb19023c52f81aba06ae608e0f86833172b0a6ad",
    }
    is_g0 = arm_name == "w1f_m3_mu25_v0025_10c_s101"
    v_wall = 0.015222440312762939 * (spec["platen_mach"] / 0.0025)
    v_slow = 0.25 * v_wall
    tau2_single = round(tau2_g16, 4) if load_perc else None
    sigma_rel = round(0.3125 / tau2_g16, 6) if load_perc else 0.0

    verdict = {
        "real_load_reached": True,
        "u4_unload_clean": True,
        "finite_ok": True,
        "detach_ok": not recontact_only,
        "stabilization_complete": True,
        "recontact_free": not recontact_only,
        "u4_real_load_verified": not recontact_only,
    }

    offsets = []
    for ox, oy in w1g.TAU2_16_OFFSETS:
        offsets.append({
            "ox_dx": ox,
            "oy_dx": oy,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
        })

    c1r_raw_status = (
        "EXACT_FULL_F64" if (load_fv_conv and load_perc)
        else ("SCIENTIFIC_HOLD_NON_PERCOLATING" if (load_fv_conv and not load_perc) else "TECH_ERROR")
    )
    tau2_block = {
        "status": "OK" if (load_fv_conv and load_perc) else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
        "n_offsets": 16,
        "n_converged": 16 if load_fv_conv else 15,
        "n_percolating": 16 if load_perc else 0,
        "tau2_geom16": tau2_g16 if (load_fv_conv and load_perc) else None,
        "tau2_single": tau2_single,
        "cv_pct": 0.85 if (load_fv_conv and load_perc) else None,
        "offsets": offsets,
        "origin_parity": {
            "status": "OK" if (load_fv_conv and load_perc) else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
            "topology_parity": "MATCH_PERCOLATING" if (load_fv_conv and load_perc) else ("MATCH_NON_PERCOLATING" if load_fv_conv else "UNCONVERGED_OR_INVALID"),
            "abs_diff": 0.0 if (load_fv_conv and load_perc) else None,
        },
        "c1r_roll": {
            "arm": arm_name,
            "status": c1r_raw_status,
            "rel_tau2_raw": 0.0 if (load_fv_conv and load_perc) else None,
            "abs_phi_raw": 0.0 if load_fv_conv else None,
            "receipt_display_match": "EXACT_RECEIPT_4DP_5DP" if (load_fv_conv and load_perc) else None,
        },
    }

    return {
        "name": arm_name,
        "status": "AM_3WAY_INCOMPLETE" if recontact_only else "AM_3WAY_PASS",
        "label": w1g.WAVE1G_G0_PIN["expected_label"] if is_g0 else w1g.WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "dens_gen": "lab20261014",
        "am_model": "full_mpm",
        "box_um": [20.0, 20.0, 18.0],
        "cells_per_d_se": cells,
        "dx_um": round(dx_um, 6),
        "n_am": 16,
        "n_se": 2555,
        "seed": spec["seed"],
        "mu_am_se": spec["mu_am_se"],
        "platen_mach": spec["platen_mach"],
        "grid_origin_shift_dx": list(spec["grid_origin_shift_dx"]),
        "pack_sha256": pack_map[spec["seed"]],
        "state_npz_sha256": w1g.WAVE1G_G0_PIN["npz_sha256"] if is_g0 else ("a" * 64),
        "bc_fix_generation": "w1f_route_ii_bc_v2",
        "floor_bc": "k_floor",
        "lid_bc": "linear",
        "lid_ramp_cells": None,
        "lid_control": "two_stage_servo",
        "lid_slow_trigger_frac": 0.75,
        "lid_slow_factor": 0.25,
        "lid_servo_kp": 0.5,
        "floor_plane_k": k_floor,
        "floor_plane_box": round(z_floor_box, 6),
        "z_floor_box": z_floor_box,
        "z_at_target_box": z_at_target_box,
        "z_after_load_box": z_after_load_box,
        "z_lid_load_target_um": round(z_lid_hold_end_um, 6),
        "target_gpa": 0.30,
        "v_wall": v_wall,
        "lid_v_slow": v_slow,
        "t_hold_phys": 0.10945819,
        "t_hold_phys_target": 0.10948748,
        "w_ext_load": 0.125,
        "hold_servo_max_abs_v_over_vslow": 0.04,
        "reached_target": True,
        "nonfinite_count": 0,
        "recontact_after_detach": recontact_only,
        "recontact_event_count": 1 if recontact_only else 0,
        "verdict": verdict,
        "p_top_at_target_gpa": p_top_t,
        "p_bot_at_target_gpa": p_bot_t,
        "p_top_hold_last25_gpa": p_top_h25,
        "p_bot_hold_last25_gpa": p_bot_h25,
        "ke_am_over_wext_target": ke_am,
        "ke_se_over_wext_target": ke_se,
        "phi_deformed_j_load": phi_def,
        "phi_at_target": phi_tgt,
        "f_am_top_hold_end": f_am_he,
        "f_am_top_at_target": f_am_tgt,
        "lid_stage2_latch_step": 170000,
        "lid_stage2_latched": True,
        "trace": [
            {"step": 1000, "phase": "load_target", "p_top_gpa": 0.10, "z_lid_um": z_lid_at_target_um + 1.0},
            {"step": 170000, "phase": "load_target", "p_top_gpa": 0.23, "z_lid_um": z_lid_at_target_um + 0.2},
            {"step": 200000, "phase": "load_target", "p_top_gpa": p_top_t, "z_lid_um": z_lid_at_target_um},
            {"step": 200400, "phase": "hold_servo", "p_top_gpa": p_top_h25, "z_lid_um": z_lid_hold_end_um},
        ],
        "voxel_load": {
            "downsample_used": 1,
            "vox_grid": [nx, nx, nz_bed],
            "dx_um": round(dx_um, 6),
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
            "se_grain_ids_valid": True,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "contact_area_role": "diagnostic_only",
        },
        "voxel_unload": {
            "downsample_used": 1,
            "se_percolating": True,
            "fv_converged": unload_fv_conv,
            "tau2_bulk_fv": 8.5 if unload_fv_conv else None,
        },
        "tau2_geom16": tau2_block,
    }


def _make_valid_g0_evidence() -> dict:
    return {
        "schema": "wave1g_g0_c1r_and_floor_evidence_v1",
        "label": w1g.WAVE1G_LABEL,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "arm": "w1f_m3_mu25_v0025_10c_s101",
        "cells_per_d_se": 10,
        "seed": 101,
        "platen_mach": 0.0025,
        "pack_sha256": w1g.WAVE1G_G0_PIN["expected_pack_sha256"],
        "receipt_sha256": w1g.WAVE1G_G0_PIN["receipt_sha256"],
        "npz_bytes": w1g.WAVE1G_G0_PIN["npz_bytes"],
        "npz_sha256_before": w1g.WAVE1G_G0_PIN["npz_sha256"],
        "npz_sha256_after": w1g.WAVE1G_G0_PIN["npz_sha256"],
        "z_floor_box": 0.025,
        "z_min_se_minus_z_floor_dx": -0.3405,
        "z_min_am_minus_z_floor_dx": 0.6022,
        "floor_se_and_am_ok": True,
        "c1r_roll": {
            "arm": "w1f_m3_mu25_v0025_10c_s101",
            "status": "EXACT_FULL_F64",
            "rel_tau2_raw": 0.0,
            "abs_phi_raw": 0.0,
            "receipt_display_match": "EXACT_RECEIPT_4DP_5DP",
        },
    }


class TestWave1GRegistryAndProducerCLI(unittest.TestCase):
    def test_01_all_new_arms_parse_by_locked_producer_exact(self):
        """All 6 new Wave 1G arms (G1..G6) must parse cleanly via locked suyoung_3d_am_benchmark.py argparse."""
        # Verify locked producer 3-file SHA-256 unchanged
        for fn, want in w1g.WAVE1G_PRODUCER_SHA256.items():
            got = hashlib.sha256((SCRIPTS / fn).read_bytes()).hexdigest()
            self.assertEqual(got, want, f"Producer pin drift on {fn}")

        # Build CLI parser from producer main? Probe with bm.main(["RUN_3WAY", ...]) --help/parse
        # Actually inspect by building an isolated parser check using producer's own argparse via monkeypatch
        orig_run = bm.run_am_3way_benchmark
        captured = {}

        def _fake_run(**kwargs):
            captured.clear()
            captured.update(kwargs)
            return {
                "verdict": {"u4_real_load_verified": True},
                "trace": [],
                "am_centers_init_um": [],
                "am_centers_load_um": [],
                "am_centers_unload_um": [],
            }

        bm.run_am_3way_benchmark = _fake_run
        try:
            with tempfile.TemporaryDirectory() as td:
                for name, spec in w1g.WAVE1G_REGISTERED_ARMS.items():
                    if spec.get("reuse_pinned"):
                        with self.assertRaises(ValueError):
                            w1g.build_arm_cli_args(name, out_dir=Path(td))
                        continue
                    argv = w1g.build_arm_cli_args(name, out_dir=Path(td), arch="cuda")
                    rc = bm.main(argv)
                    self.assertEqual(rc, 0, f"Producer argparse rejected {name}")
                    self.assertEqual(captured["name"], name)
                    self.assertEqual(captured["cells_per_d_se"], spec["cells_per_d_se"])
                    self.assertEqual(captured["seed"], spec["seed"])
                    self.assertAlmostEqual(captured["platen_mach"], spec["platen_mach"], places=12)
                    self.assertEqual(captured["max_load_steps"], 600000)
                    self.assertEqual(captured["gpu_mem_gb"], 18.0)
                    self.assertEqual(captured["floor_bc"], "k_floor")
                    self.assertEqual(captured["lid_bc"], "linear")
                    self.assertEqual(captured["lid_control"], "two_stage_servo")
                    self.assertEqual(captured["lid_servo_kp"], 0.5)
                    self.assertEqual(captured["lid_slow_trigger_frac"], 0.75)
                    self.assertEqual(captured["lid_slow_factor"], 0.25)
                    self.assertEqual(captured["label"], w1g.WAVE1G_LABEL)
        finally:
            bm.run_am_3way_benchmark = orig_run

    def test_02_check_w1g_self_contract_and_lf_writes(self):
        chk = w1g.run_self_check()
        self.assertEqual(chk["status"], "CHECK_W1G_OK")
        self.assertEqual(chk["n_arms_total"], 7)
        self.assertEqual(chk["n_arms_stage1_new"], 3)
        self.assertEqual(chk["n_arms_stage2_new"], 3)
        self.assertTrue(chk["producer_pins_ok"])
        self.assertFalse(chk["physics_result"])
        self.assertFalse(chk["z_alignment_tested"])
        self.assertEqual(chk["contact_area_role"], "diagnostic_only")
        self.assertFalse(chk["contact_area_gated"])

        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "lf_test.json"
            w1g.write_json_atomic(p, {"a": "x\r\ny", "b": 1})
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw)
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))


class TestW1G01OriginNonPercolatingAndPrecedence(unittest.TestCase):
    def test_03_origin_parity_all_4_dispositions(self):
        # 1. Both converged & percolating -> exact 0.0 -> OK; diff -> TECH_ERROR
        ok = w1g.evaluate_origin_cpu_gpu_parity(
            {"fv_converged": True, "se_percolating": True, "tau2_bulk_fv": 5.5881},
            {"fv_converged": True, "se_percolating": True, "tau2_bulk_fv": 5.5881},
        )
        self.assertEqual(ok["status"], "OK")
        self.assertEqual(ok["topology_parity"], "MATCH_PERCOLATING")
        self.assertEqual(ok["abs_diff"], 0.0)

        diff_err = w1g.evaluate_origin_cpu_gpu_parity(
            {"fv_converged": True, "se_percolating": True, "tau2_bulk_fv": 5.5881},
            {"fv_converged": True, "se_percolating": True, "tau2_bulk_fv": 5.5882},
        )
        self.assertEqual(diff_err["status"], "TECH_ERROR")

        # 2. Both converged & BOTH non-percolating -> SCIENTIFIC_HOLD, abs_diff=None, NOT TECH_ERROR!
        np_match = w1g.evaluate_origin_cpu_gpu_parity(
            {"fv_converged": True, "se_percolating": False, "tau2_bulk_fv": None},
            {"fv_converged": True, "se_percolating": False, "tau2_bulk_fv": None},
        )
        self.assertEqual(np_match["status"], "SCIENTIFIC_HOLD")
        self.assertEqual(np_match["topology_parity"], "MATCH_NON_PERCOLATING")
        self.assertIsNone(np_match["abs_diff"])

        # 3. Percolation mismatch -> TECH_ERROR
        mis = w1g.evaluate_origin_cpu_gpu_parity(
            {"fv_converged": True, "se_percolating": False, "tau2_bulk_fv": None},
            {"fv_converged": True, "se_percolating": True, "tau2_bulk_fv": 5.5881},
        )
        self.assertEqual(mis["status"], "TECH_ERROR")
        self.assertEqual(mis["topology_parity"], "MISMATCH")

        # 4. Any FV non-convergence -> TECH_ERROR
        unc = w1g.evaluate_origin_cpu_gpu_parity(
            {"fv_converged": False, "se_percolating": False, "tau2_bulk_fv": None},
            {"fv_converged": True, "se_percolating": False, "tau2_bulk_fv": None},
        )
        self.assertEqual(unc["status"], "TECH_ERROR")

    def test_04_c1r_nonpercolating_and_w1g04_full_float64_precision(self):
        # W1G-01: C1R both converged & non-percolating + |d_phi|<=1e-6 -> SCIENTIFIC_HOLD_NON_PERCOLATING
        c_np = w1g.evaluate_c1r_roll_w1g(
            {"fv_converged": True, "se_percolating": False, "phi_se_raw": 0.3125000, "sigma_rel_raw": 0.0, "tau2_raw": None, "tau2_bulk_fv": None, "phi_se_voxel": 0.31250},
            {"fv_converged": True, "se_percolating": False, "phi_se_raw": 0.3125000, "sigma_rel_raw": 0.0, "tau2_raw": None, "tau2_bulk_fv": None, "phi_se_voxel": 0.31250},
        )
        self.assertEqual(c_np["status"], "SCIENTIFIC_HOLD_NON_PERCOLATING")
        self.assertIsNone(c_np["rel_tau2_raw"])

        # Roll percolation mismatch -> TECH_ERROR
        c_mis = w1g.evaluate_c1r_roll_w1g(
            {"fv_converged": True, "se_percolating": False, "phi_se_raw": 0.3125, "sigma_rel_raw": 0.0, "tau2_raw": None},
            {"fv_converged": True, "se_percolating": True, "phi_se_raw": 0.3125, "sigma_rel_raw": 0.05, "tau2_raw": 6.25},
        )
        self.assertEqual(c_mis["status"], "TECH_ERROR")

        # W1G-04 EXACT Codex counterexample: receipt 4dp/5dp matches (5.5881, 0.31258)
        # BUT raw float64 (5.588100 vs 5.588130 -> rel=5.37e-6 > 1e-6; phi 0.312580 vs 0.312584 -> 4e-6 > 1e-6) -> TECH_ERROR!
        c_prec = w1g.evaluate_c1r_roll_w1g(
            {"fv_converged": True, "se_percolating": True, "phi_se_raw": 0.312580, "sigma_rel_raw": 0.312580 / 5.588100, "tau2_raw": 5.588100, "tau2_bulk_fv": 5.5881, "phi_se_voxel": 0.31258},
            {"fv_converged": True, "se_percolating": True, "phi_se_raw": 0.312584, "sigma_rel_raw": 0.312584 / 5.588130, "tau2_raw": 5.588130, "tau2_bulk_fv": 5.5881, "phi_se_voxel": 0.31258},
        )
        self.assertEqual(c_prec["status"], "TECH_ERROR")
        self.assertEqual(c_prec["receipt_display_match"], "EXACT_RECEIPT_4DP_5DP")

        # True full-precision match -> EXACT_FULL_F64
        c_ex = w1g.evaluate_c1r_roll_w1g(
            {"fv_converged": True, "se_percolating": True, "phi_se_raw": 0.312580, "sigma_rel_raw": 0.05593672, "tau2_raw": 0.312580 / 0.05593672, "tau2_bulk_fv": 5.5881, "phi_se_voxel": 0.31258},
            {"fv_converged": True, "se_percolating": True, "phi_se_raw": 0.312580, "sigma_rel_raw": 0.05593672, "tau2_raw": 0.312580 / 0.05593672, "tau2_bulk_fv": 5.5881, "phi_se_voxel": 0.31258},
        )
        self.assertEqual(c_ex["status"], "EXACT_FULL_F64")

    def test_05_stage1_2seed_matrix_all_6_cases_and_exact_10pct_boundary(self):
        ev = _make_valid_g0_evidence()

        # Case 1: Both seeds GO (<10%) -> GO/GO, stage2_eligible=True
        r1 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r1["mechanical_verdict"], "GO")
        self.assertEqual(r1["transport_verdict"], "GO")
        self.assertTrue(r1["stage2_eligible"])

        # Case 2: s101 2% (GO) + s202 exact 10.0% (mean 6%, STRICT '< 0.10' fails!) -> SCIENTIFIC_HOLD, stage2_eligible=False
        r2 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.0000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=4.9000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.5000),
            g0_evidence=ev,
        )
        self.assertEqual(r2["mechanical_verdict"], "GO")
        self.assertEqual(r2["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertFalse(r2["stage2_eligible"])

        # Case 3: s101 GO + s202 G3 origin & C1R matched non-percolating -> GO mech, SCIENTIFIC_HOLD trans (NOT TECH_ERROR!), stage2=False
        r3 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", load_perc=False),
            g0_evidence=ev,
        )
        self.assertEqual(r3["mechanical_verdict"], "GO")
        self.assertEqual(r3["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertFalse(r3["stage2_eligible"])

        # Case 4: Both seeds matched non-percolating -> GO mech, SCIENTIFIC_HOLD trans, stage2=False
        r4 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", load_perc=False),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", load_perc=False),
            g0_evidence=ev,
        )
        self.assertEqual(r4["mechanical_verdict"], "GO")
        self.assertEqual(r4["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertFalse(r4["stage2_eligible"])

        # Case 5: s101 HOLD (non-perc) + s202 TECH_ERROR (FV unconverged) -> TECH_ERROR overrides HOLD!
        r5 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", load_perc=False),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", load_fv_conv=False),
            g0_evidence=ev,
        )
        self.assertEqual(r5["mechanical_verdict"], "TECH_ERROR")
        self.assertEqual(r5["transport_verdict"], "TECH_ERROR")
        self.assertFalse(r5["stage2_eligible"])

        # Case 6: Transport GO + Mechanical SCIENTIFIC_HOLD (d_phi >= 0.01) -> stage2_eligible=False
        r6 = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881, phi_def=0.74000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700, phi_def=0.75000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r6["mechanical_verdict"], "SCIENTIFIC_HOLD")
        self.assertEqual(r6["transport_verdict"], "GO")
        self.assertFalse(r6["stage2_eligible"])


class TestW1G02RamAndW1G06VramPreflights(unittest.TestCase):
    def test_06_w1g02_exact_codex_rlimit_as_counterexample_and_boundaries(self):
        # Exact W1G-PREREG2-1211 counterexample: 80/64/64/50 GiB, VmSize=36 GiB -> 14 GiB < 48 GiB -> rc=2 REFUSED
        res = w1g.evaluate_cpu_ram_preflight(
            "12c_layer2",
            host_mem_avail_bytes=80 * GIB,
            cgroup_avail_bytes=64 * GIB,
            slurm_limit_bytes=64 * GIB,
            current_rss_bytes=2 * GIB,
            rlimit_as_soft_bytes=50 * GIB,
            current_virtual_bytes=36 * GIB,
        )
        self.assertFalse(res["ok"])
        self.assertEqual(res["rc"], 2)
        self.assertEqual(res["status"], "REFUSED_INSUFFICIENT_RAM")
        self.assertEqual(res["eff_avail_bytes"], 14 * GIB)

        # Slurm - VmRSS limiting case: 64 - 20 = 44 GiB < 48 GiB -> REFUSED
        res_sl = w1g.evaluate_cpu_ram_preflight(
            "12c_layer2",
            host_mem_avail_bytes=80 * GIB,
            cgroup_avail_bytes=64 * GIB,
            slurm_limit_bytes=64 * GIB,
            current_rss_bytes=20 * GIB,
            rlimit_as_soft_bytes=None,
            current_virtual_bytes=None,
        )
        self.assertFalse(res_sl["ok"])
        self.assertEqual(res_sl["rc"], 2)
        self.assertEqual(res_sl["eff_avail_bytes"], 44 * GIB)

        # Exact 48 GiB passes; 48 GiB - 1 B refuses
        res_exact = w1g.evaluate_cpu_ram_preflight(
            "12c_layer2",
            host_mem_avail_bytes=48 * GIB,
        )
        self.assertTrue(res_exact["ok"])
        self.assertEqual(res_exact["rc"], 0)

        res_1b = w1g.evaluate_cpu_ram_preflight(
            "12c_layer2",
            host_mem_avail_bytes=48 * GIB - 1,
        )
        self.assertFalse(res_1b["ok"])
        self.assertEqual(res_1b["rc"], 2)
        self.assertEqual(res_1b["status"], "REFUSED_INSUFFICIENT_RAM")

        # Finite RLIMIT_AS with unreadable VmSize -> fail-closed rc=2
        res_novm = w1g.evaluate_cpu_ram_preflight(
            "12c_compacted",
            host_mem_avail_bytes=80 * GIB,
            rlimit_as_soft_bytes=50 * GIB,
            current_virtual_bytes=None,
        )
        self.assertFalse(res_novm["ok"])
        self.assertEqual(res_novm["rc"], 2)

        # 24 GiB is NOT safe for 12c_compacted (requires 32 GiB)
        res_24 = w1g.evaluate_cpu_ram_preflight("12c_compacted", host_mem_avail_bytes=24 * GIB)
        self.assertFalse(res_24["ok"])
        self.assertEqual(res_24["rc"], 2)

    def test_07_w1g06_assigned_gpu_vram_binding_rejects_wrong_device(self):
        # Exact Codex W1G-06 counterexample: GPU 0 has 22528 MiB free, assigned GPU 1 has only 6144 MiB free!
        rows = [
            {"index": "0", "uuid": "GPU-aaa", "total_mib": 24576, "free_mib": 22528},
            {"index": "1", "uuid": "GPU-bbb", "total_mib": 24576, "free_mib": 6144},
        ]
        bad = w1g.evaluate_assigned_gpu_vram_preflight(12, assigned_device_id="1", nvidia_smi_rows=rows)
        self.assertFalse(bad["ok"])
        self.assertEqual(bad["rc"], 2)
        self.assertEqual(bad["status"], "REFUSED_INSUFFICIENT_VRAM")
        self.assertEqual(bad["assigned_free_mib"], 6144)

        good = w1g.evaluate_assigned_gpu_vram_preflight(12, assigned_device_id="0", nvidia_smi_rows=rows)
        self.assertTrue(good["ok"])
        self.assertEqual(good["rc"], 0)

        # Missing assigned device -> fail-closed rc=2
        miss = w1g.evaluate_assigned_gpu_vram_preflight(10, assigned_device_id="2", nvidia_smi_rows=rows)
        self.assertFalse(miss["ok"])
        self.assertEqual(miss["rc"], 2)


class TestW1G03G0PinAndW1G07UnloadAndFloor(unittest.TestCase):
    def test_08_w1g03_g0_real_w1f_extraction_and_8c_c1r_refusal(self):
        w1f_dir = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"
        g0_rec = w1f_dir / "return_402802" / "out" / "w1f_m3_mu25_v0025_10c_s101.json"
        agg_p = w1f_dir / "tau2_geom16_all8.json"
        out = w1g.extract_g0_from_w1f_aggregate(agg_p, g0_rec)
        self.assertEqual(out["arm"], "w1f_m3_mu25_v0025_10c_s101")
        self.assertAlmostEqual(out["tau2_geom16"], 5.588107571809236, places=12)

        # Substituting 8c C1R into g0_evidence MUST be rejected!
        ev_8c = _make_valid_g0_evidence()
        ev_8c["c1r_roll"]["arm"] = "w1f_m3_mu25_v0025_8c_s101"
        errs = w1g.verify_g0_evidence_receipt(ev_8c)
        self.assertTrue(any("c1r_arm_mismatch" in e for e in errs), errs)

        # Missing g0_evidence in Stage 1 MUST return TECH_ERROR!
        r_no_ev = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=None,
        )
        self.assertEqual(r_no_ev["transport_verdict"], "TECH_ERROR")

    def test_09_w1g07_unload_fv_separation_and_se_am_floor_check(self):
        ev = _make_valid_g0_evidence()
        # Unload FV non-convergence is REPORT_ONLY, must NOT fail official load gate!
        g1_ul_fail = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700, unload_fv_conv=False)
        self.assertEqual(w1g.classify_unload_fv_status(g1_ul_fail["voxel_unload"]), "UNLOAD_FV_NONCONVERGED_REPORT_ONLY")
        r = w1g.evaluate_w1g_refine_stage1(
            _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.5881),
            g1_ul_fail,
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r["mechanical_verdict"], "GO")
        self.assertEqual(r["transport_verdict"], "GO")
        self.assertEqual(r["unload_fv_status"]["g1"], "UNLOAD_FV_NONCONVERGED_REPORT_ONLY")

        # Floor penetration check MUST catch AM violation even when SE is valid (W1F-TOOLS3-P3-01)!
        g1 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101")
        dx = 1.0 / 240.0
        z_fl = g1["z_floor_box"]
        errs_am_bad = w1g.validate_w1g_arm_receipt(
            g1,
            expected_arm_name="w1g_m3_mu25_v0025_12c_s101",
            npz_z_after_load=g1["z_after_load_box"],
            npz_z_min_se_box=z_fl - 0.30 * dx,
            npz_z_min_am_box=z_fl - 0.65 * dx,
        )
        self.assertTrue(any("am_floor_penetration" in e for e in errs_am_bad), errs_am_bad)


class TestW1G05DecompositionAndStage2AndIntegrityAndHygiene(unittest.TestCase):
    def test_10_w1g05_conditional_cpu_decomposition_and_nonpercolating_null(self):
        # Exact Codex W1G-05 example: T(10,10)=10, T(12,10)=8, T(12,12)=6, T(10,12)=12
        d = w1g.evaluate_w1g_cpu_decomposition(
            {"tau2_geom16": 10.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.03, "fv_converged": True},
            {"tau2_geom16": 8.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.038, "fv_converged": True},
            {"tau2_geom16": 6.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.05, "fv_converged": True},
            t10_12={"tau2_geom16": 12.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.025, "fv_converged": True},
        )
        self.assertEqual(d["decomposition_type"], "path_specific_conditional")
        self.assertAlmostEqual(d["delta_pts_given_vox10"], -2.0)
        self.assertAlmostEqual(d["delta_vox_given_pts12"], -2.0)
        self.assertAlmostEqual(d["delta_vox_given_pts10"], +2.0)
        self.assertAlmostEqual(d["delta_pts_given_vox12"], -6.0)
        self.assertAlmostEqual(d["interaction_pts_x_vox"], -4.0)

        # Non-percolating T(12,10) -> numeric deltas involving it are None
        d_np = w1g.evaluate_w1g_cpu_decomposition(
            {"tau2_geom16": 10.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.03, "fv_converged": True},
            {"tau2_geom16": None, "se_percolating": False, "n_percolating": 0, "sigma_se_rel_fv": 0.0, "fv_converged": True},
            {"tau2_geom16": 6.0, "se_percolating": True, "n_percolating": 16, "sigma_se_rel_fv": 0.05, "fv_converged": True},
        )
        self.assertIsNone(d_np["delta_pts_given_vox10"])
        self.assertIsNone(d_np["delta_vox_given_pts12"])
        self.assertFalse(d_np["points"]["T_12_10"]["se_percolating"])

    def test_11_stage2_evaluators_exact_strict_decimal_thresholds(self):
        ev = _make_valid_g0_evidence()
        g0 = _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.0000)
        # QS exact 5.0% tie MUST FAIL (strict '< 0.05')!
        g4_tie = _make_valid_arm_receipt("w1g_m3_mu25_v00125_10c_s101", tau2_g16=4.7500)
        q_tie = w1g.evaluate_w1g_qs_10c(g0, g4_tie, g0_evidence=ev)
        self.assertEqual(q_tie["mechanical_verdict"], "GO")
        self.assertEqual(q_tie["transport_verdict"], "SCIENTIFIC_HOLD")

        g4_ok = _make_valid_arm_receipt("w1g_m3_mu25_v00125_10c_s101", tau2_g16=4.8000)
        q_ok = w1g.evaluate_w1g_qs_10c(g0, g4_ok, g0_evidence=ev)
        self.assertEqual(q_ok["mechanical_verdict"], "GO")
        self.assertEqual(q_ok["transport_verdict"], "GO")

        # Shift exact 5.0% tie MUST FAIL; <5% passes
        g5_ok = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_shxy", tau2_g16=4.9500)
        sh_ok = w1g.evaluate_w1g_shift_10c(g0, g5_ok, g0_evidence=ev)
        self.assertEqual(sh_ok["mechanical_verdict"], "GO")
        self.assertEqual(sh_ok["transport_verdict"], "GO")
        self.assertFalse(sh_ok["z_alignment_tested"])

        # Seeds 3 distinct packs + exact 10% pressure parity tie (0.30 vs 0.33 GPa) MUST FAIL!
        g2 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000)
        g6_ok = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s303", tau2_g16=4.8000)
        sd_ok = w1g.evaluate_w1g_seeds_10c(g0, g2, g6_ok, g0_evidence=ev)
        self.assertEqual(sd_ok["mechanical_verdict"], "GO")
        self.assertEqual(sd_ok["transport_verdict"], "GO")

        g6_ptie = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s303", tau2_g16=4.8000, p_top_t=0.33014)
        sd_bad = w1g.evaluate_w1g_seeds_10c(g0, g2, g6_ptie, g0_evidence=ev)
        self.assertEqual(sd_bad["mechanical_verdict"], "SCIENTIFIC_HOLD")

    def test_12_w1es0_p201_6_refusals_and_w1f06_archive_hygiene(self):
        plan_sha = w1g.wave1g_plan_sha256()
        reg_sha = w1g.wave1g_registry_sha256()
        tool_sha = w1g.sha256_file(Path(w1g.__file__))
        base_rec = {
            "label": w1g.WAVE1G_LABEL,
            "registry_overridden": False,
            "tool_sha256": tool_sha,
            "case_plan_sha256": plan_sha,
            "registry_sha256": reg_sha,
            "producer_sha256": dict(w1g.WAVE1G_PRODUCER_SHA256),
            "inputs": [
                {"role": "G1", "sha256": "b" * 64, "sha256_expected": "b" * 64, "sha256_after": "b" * 64, "sha256_ok": True},
            ],
            "results": [{"arm": "G1", "val": 5.25}],
            "derived": {"G1": 5.25},
        }
        recomp = lambda r: {x["arm"]: x["val"] for x in r["results"]}
        ok = w1g.verify_w1g_receipt_integrity(base_rec, expected_roles=("G1",), recompute_derived=recomp)
        self.assertEqual(ok["rc"], 0)

        # 6 refusal counterexamples
        for tag, mut in [
            ("test_only", lambda d: d.__setitem__("label", "TEST_ONLY / BAD")),
            ("tool_sha", lambda d: d.__setitem__("tool_sha256", "0" * 64)),
            ("plan_sha", lambda d: d.__setitem__("case_plan_sha256", "0" * 64)),
            ("prod_sha", lambda d: d["producer_sha256"].__setitem__("additives.py", "0" * 64)),
            ("input_tamper", lambda d: d["inputs"][0].__setitem__("sha256_after", "c" * 64)),
            ("derived_tamper", lambda d: d["derived"].__setitem__("G1", 9.99)),
        ]:
            bad = copy.deepcopy(base_rec)
            mut(bad)
            res = w1g.verify_w1g_receipt_integrity(bad, expected_roles=("G1",), recompute_derived=recomp)
            self.assertEqual(res["rc"], 2, f"Expected rc=2 for {tag}, got {res}")
            self.assertEqual(res["status"], "REFUSED")

        # W1F-06 / Codex P5: hygiene scanner must catch alias in filename, content, log, tar member name, AND tar uname/gname!
        def _neutral(ti: tarfile.TarInfo) -> tarfile.TarInfo:
            ti.uid = 0
            ti.gid = 0
            ti.uname = ""
            ti.gname = ""
            return ti

        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "clean_out"
            root.mkdir()
            (root / "summary.json").write_text('{"physics_result": false}\n', encoding="utf-8", newline="\n")
            tgz = Path(td) / "clean.tgz"
            with tarfile.open(tgz, "w:gz") as tf:
                tf.add(root / "summary.json", arcname="summary.json", filter=_neutral)
            h_ok = w1g.scan_archive_and_tree_hygiene(root, tgz_path=tgz)
            self.assertTrue(h_ok["ok"], h_ok)

            # Inject forbidden alias into a tar member name ONLY (assembled programmatically to keep test file clean)
            bad_alias = "".join(("i", "b", "b"))
            tgz_bad = Path(td) / "bad_member.tgz"
            with tarfile.open(tgz_bad, "w:gz") as tf:
                ti = tarfile.TarInfo(name=f"logs/run_{bad_alias}_node.log")
                data = b"ok\n"
                ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
            h_bad = w1g.scan_archive_and_tree_hygiene(root, tgz_path=tgz_bad)
            self.assertFalse(h_bad["ok"])
            self.assertTrue(any("member_name" in x for x in h_bad["violations"]), h_bad)

            # Inject leaked account name into tar header uname ONLY -> MUST also be refused!
            bad_user = "".join(("y", "ong", "hoon")) + "71"
            tgz_user = Path(td) / "bad_uname.tgz"
            with tarfile.open(tgz_user, "w:gz") as tf:
                ti = tarfile.TarInfo(name="summary.json")
                ti.uname = bad_user
                data = b'{"ok": true}\n'
                ti.size = len(data)
                tf.addfile(ti, io.BytesIO(data))
            h_usr = w1g.scan_archive_and_tree_hygiene(root, tgz_path=tgz_user)
            self.assertFalse(h_usr["ok"])
            self.assertTrue(any("member_uname" in x for x in h_usr["violations"]), h_usr)

    def test_13_cli_preflights_and_real_producer_npz_c1r_and_cpu_decomp(self):
        import subprocess
        # 1. CLI PREFLIGHT_RAM exact Codex counterexample -> rc=2 REFUSED_INSUFFICIENT_RAM
        r_ram = subprocess.run(
            [
                sys.executable, str(SCRIPTS / "suyoung_3d_wave1g.py"),
                "PREFLIGHT_RAM", "--workload", "12c_layer2",
                "--override-host-avail-bytes", str(80 * GIB),
                "--override-cgroup-avail-bytes", str(64 * GIB),
                "--override-slurm-limit-bytes", str(64 * GIB),
                "--override-rss-bytes", str(2 * GIB),
                "--override-rlimit-as-bytes", str(50 * GIB),
                "--override-vmsize-bytes", str(36 * GIB),
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(r_ram.returncode, 2, r_ram.stdout + r_ram.stderr)
        ram_j = json.loads(r_ram.stdout)
        self.assertEqual(ram_j["status"], "REFUSED_INSUFFICIENT_RAM")
        self.assertEqual(ram_j["eff_avail_bytes"], 14 * GIB)

        # 2. CLI PREFLIGHT_VRAM exact W1G-06 counterexample (GPU 1 6144 MiB while GPU 0 22528 MiB) -> rc=2
        r_vram = subprocess.run(
            [
                sys.executable, str(SCRIPTS / "suyoung_3d_wave1g.py"),
                "PREFLIGHT_VRAM", "--cells", "12", "--device-id", "1",
                "--nvidia-smi-csv", "0, GPU-aaa, 24576, 22528\n1, GPU-bbb, 24576, 6144\n",
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(r_vram.returncode, 2, r_vram.stdout + r_vram.stderr)
        vram_j = json.loads(r_vram.stdout)
        self.assertEqual(vram_j["status"], "REFUSED_INSUFFICIENT_VRAM")
        self.assertEqual(vram_j["assigned_free_mib"], 6144)

        # 3. Synthetic tiny .npz exercising real locked bm.compute_voxel_metrics_and_tau2 + _solve_tau2_fv_numpy full-f64 C1R
        with tempfile.TemporaryDirectory() as td:
            npz_p = Path(td) / "tiny_se.npz"
            nx = ny = 10
            dx = 1.0 / nx
            z_fl = 0.05
            z_top = 0.55
            # Dense SE slab spanning full z so it percolates cleanly in 10x10x5 grid
            xs, ys, zs = np.meshgrid(
                (np.arange(nx * 2) + 0.5) * (dx / 2.0),
                (np.arange(ny * 2) + 0.5) * (dx / 2.0),
                z_fl + (np.arange(10) + 0.5) * (dx / 2.0),
                indexing="ij",
            )
            se_pts = np.column_stack([xs.ravel(), ys.ravel(), zs.ravel()])
            se_gids = np.zeros(len(se_pts), dtype=np.int64)
            pvol = (dx / 2.0) ** 3
            np.savez(
                npz_p,
                se_pts_load=se_pts,
                se_gids=se_gids,
                am_centers_load_box=np.zeros((0, 3), dtype=np.float64),
                am_radii_box=np.zeros((0,), dtype=np.float64),
                am_pts_load=np.zeros((0, 3), dtype=np.float64),
                am_gids=np.zeros((0,), dtype=np.int64),
                z_floor_box=np.array([z_fl], dtype=np.float64),
                z_after_load=np.array([z_top], dtype=np.float64),
                lx_um=np.array([10.0], dtype=np.float64),
                ly_um=np.array([10.0], dtype=np.float64),
                lz_um=np.array([10.0], dtype=np.float64),
                nx=np.array([nx], dtype=np.int32),
                ny=np.array([ny], dtype=np.int32),
                dx=np.array([dx], dtype=np.float64),
                pvol_se_box=np.array([pvol], dtype=np.float64),
                pvol_am_box=np.array([pvol], dtype=np.float64),
            )
            res16 = w1g.run_tau2_geom16_from_npz_w1g(
                npz_p,
                arm_name="synthetic_tiny",
                run_c1r=True,
                ram_preflight_override={"host_mem_avail_bytes": 64 * GIB},
            )
            self.assertEqual(res16["status"], "OK", res16)
            self.assertIn(res16["c1r_roll"]["status"], ("EXACT_FULL_F64", "WITHIN_TOL_FULL_F64"))
            self.assertIsNotNone(res16["c1r_roll"]["rel_tau2_raw"])
            self.assertLessEqual(res16["c1r_roll"]["rel_tau2_raw"], 1e-6)
            # Also confirm Layer 2 scope flags present on single-origin helper
            l2 = w1g.compute_layer2_single_origin_scope_metadata()
            self.assertEqual(l2["contact_area_role"], "diagnostic_only")
            self.assertFalse(l2["contact_area_gated"])
            self.assertEqual(
                l2["unreported_scope_v2_2"],
                ["C_end_rigid_proxy", "coverage_interface_16phase_cv", "contact_radius_full_distribution"],
            )

            # 4. Real .npz W1G-05 CPU decomposition on synthetic pair
            dc = w1g.run_cpu_decomposition_from_npzs(
                npz_p, npz_p, seed_label="syn", include_reverse_t10_12=True,
                ram_preflight_override={"host_mem_avail_bytes": 64 * GIB},
            )
            self.assertEqual(dc["rc"], 0, dc)
            self.assertEqual(dc["decomposition_type"], "path_specific_conditional")
            self.assertAlmostEqual(dc["delta_total_12_12_minus_10_10"], 0.0, places=9)
            self.assertAlmostEqual(dc["interaction_pts_x_vox"], 0.0, places=9)

            # 5. Layer 2 RAM refusal BEFORE loading arrays (W1G-02 Codex counterexample on 12c)
            npz_12 = Path(td) / "tiny_12c_meta.npz"
            np.savez(npz_12, nx=np.array([240], dtype=np.int32), lx_um=np.array([20.0], dtype=np.float64))
            l2_ref = w1g.compute_layer2_from_npz_w1g(
                npz_12, Path(td) / "unused.json",
                ram_preflight_override={
                    "host_mem_avail_bytes": 80 * GIB,
                    "cgroup_avail_bytes": 64 * GIB,
                    "slurm_limit_bytes": 64 * GIB,
                    "current_rss_bytes": 2 * GIB,
                    "rlimit_as_soft_bytes": 50 * GIB,
                    "current_virtual_bytes": 36 * GIB,
                },
            )
            self.assertEqual(l2_ref["rc"], 2)
            self.assertEqual(l2_ref["status"], "REFUSED_INSUFFICIENT_RAM")
            self.assertEqual(l2_ref["contact_area_role"], "diagnostic_only")

    def test_14_malformed_and_null_receipt_resilience(self):
        """Corrupted/null receipts must fail closed as TECH_ERROR without raising unhandled exceptions."""
        ev = _make_valid_g0_evidence()
        bad_ds = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101")
        bad_ds["voxel_load"]["downsample_used"] = None
        for bad_obj in (None, [], "corrupt", {}, bad_ds):
            r1 = w1g.evaluate_w1g_refine_stage1(bad_obj, bad_obj, bad_obj, bad_obj, g0_evidence=ev)
            self.assertEqual(r1["mechanical_verdict"], "TECH_ERROR")
            self.assertEqual(r1["transport_verdict"], "TECH_ERROR")
            self.assertFalse(r1["stage2_eligible"])
            rq = w1g.evaluate_w1g_qs_10c(bad_obj, bad_obj, g0_evidence=ev)
            self.assertEqual(rq["mechanical_verdict"], "TECH_ERROR")
            rs = w1g.evaluate_w1g_shift_10c(bad_obj, bad_obj, g0_evidence=ev)
            self.assertEqual(rs["mechanical_verdict"], "TECH_ERROR")
            rd = w1g.evaluate_w1g_seeds_10c(bad_obj, bad_obj, bad_obj, g0_evidence=ev)
            self.assertEqual(rd["mechanical_verdict"], "TECH_ERROR")

    def test_15_real_w1f_g0_attachment_forgery_detection_and_cli_stale_overwrite(self):
        import subprocess
        w1f_dir = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"
        g0_rec_p = w1f_dir / "return_402802" / "out" / "w1f_m3_mu25_v0025_10c_s101.json"
        agg_p = w1f_dir / "tau2_geom16_all8.json"
        g0_real = w1g.attach_g0_tau2_from_w1f_aggregate(agg_p, g0_rec_p)
        ev = _make_valid_g0_evidence()

        # Real sealed Wave 1F G0 receipt + aggregate MUST pass Stage 1 cleanly!
        r_real = w1g.evaluate_w1g_refine_stage1(
            g0_real,
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r_real["mechanical_verdict"], "GO", r_real["tech_reasons"] + r_real["mech_reasons"])
        self.assertEqual(r_real["transport_verdict"], "GO", r_real["tech_reasons"] + r_real["transport_reasons"])
        self.assertTrue(r_real["stage2_eligible"])

        # Adversarial 1: Omit c1r_roll on new arm G1 -> TECH_ERROR!
        g1_noc1r = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700)
        del g1_noc1r["tau2_geom16"]["c1r_roll"]
        r_noc1r = w1g.evaluate_w1g_refine_stage1(
            g0_real, g1_noc1r,
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r_noc1r["transport_verdict"], "TECH_ERROR")
        self.assertTrue(any("missing_c1r_roll" in e for e in r_noc1r["tech_reasons"]), r_noc1r["tech_reasons"])

        # Adversarial 2: Forge origin_parity="OK" while offsets[0].tau2_bulk_fv != voxel_load.tau2_bulk_fv -> TECH_ERROR!
        g1_forge = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.2700)
        g1_forge["voxel_load"]["tau2_bulk_fv"] = 5.9999
        r_forge = w1g.evaluate_w1g_refine_stage1(
            g0_real, g1_forge,
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=4.5000),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.2500),
            g0_evidence=ev,
        )
        self.assertEqual(r_forge["transport_verdict"], "TECH_ERROR")
        self.assertTrue(any("recomputed_origin_parity_TECH_ERROR" in e for e in r_forge["tech_reasons"]), r_forge["tech_reasons"])

        # Adversarial 3: CLI EVAL_STAGE1 must overwrite prior GO file atomically with TECH_ERROR when given corrupt JSON!
        with tempfile.TemporaryDirectory() as td:
            out_p = Path(td) / "stage1_verdict.json"
            out_p.write_text('{"mechanical_verdict":"GO","transport_verdict":"GO","stage2_eligible":true}\n', encoding="utf-8", newline="\n")
            bad_p = Path(td) / "corrupt.json"
            bad_p.write_text("{not valid json", encoding="utf-8", newline="\n")
            r_cli = subprocess.run(
                [
                    sys.executable, str(SCRIPTS / "suyoung_3d_wave1g.py"),
                    "EVAL_STAGE1", "--g0", str(bad_p), "--g1", str(bad_p),
                    "--g2", str(bad_p), "--g3", str(bad_p), "--g0-evidence", str(bad_p),
                    "--out", str(out_p),
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(r_cli.returncode, 2)
            overwritten = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertEqual(overwritten["mechanical_verdict"], "TECH_ERROR")
            self.assertFalse(overwritten["stage2_eligible"])

    def test_16_w1gt01_raw_offset_scoring_16_coords_and_c1r_residuals(self):
        """W1GT-01: 16-offset 1:1 coordinate check, exact raw-offset scoring, and C1R residual/status consistency."""
        w1f_dir = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"
        g0_real = w1g.attach_g0_tau2_from_w1f_aggregate(
            w1f_dir / "tau2_geom16_all8.json",
            w1f_dir / "return_402802" / "out" / "w1f_m3_mu25_v0025_10c_s101.json",
        )
        ev = _make_valid_g0_evidence()

        # 1. Raw offsets 5.0 vs 4.5 (10% tie) with tampered summary scalar 4.50004 MUST NOT become GO!
        g2 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0)
        g3 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.5)
        g3["tau2_geom16"]["tau2_geom16"] = 4.50004
        r_scal = w1g.evaluate_w1g_refine_stage1(
            g0_real, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            g2, g3, g0_evidence=ev,
        )
        self.assertEqual(r_scal["transport_verdict"], "TECH_ERROR")
        self.assertFalse(r_scal["stage2_eligible"])

        # 2. All 16 offsets duplicated at (0.0, 0.0) MUST be rejected as TECH_ERROR!
        g2_dup = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0)
        g2_dup["tau2_geom16"]["offsets"] = [copy.deepcopy(g2_dup["tau2_geom16"]["offsets"][0]) for _ in range(16)]
        r_dup = w1g.evaluate_w1g_refine_stage1(
            g0_real, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            g2_dup, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75), g0_evidence=ev,
        )
        self.assertEqual(r_dup["transport_verdict"], "TECH_ERROR")

        # 3. New arm C1R claiming EXACT_FULL_F64 with rel_tau2_raw=0.125 MUST be TECH_ERROR!
        g2_c1r = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0)
        g2_c1r["tau2_geom16"]["c1r_roll"]["rel_tau2_raw"] = 0.125
        r_c1r = w1g.evaluate_w1g_refine_stage1(
            g0_real, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            g2_c1r, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75), g0_evidence=ev,
        )
        self.assertEqual(r_c1r["transport_verdict"], "TECH_ERROR")

        # 4. G0 evidence C1R claiming EXACT_FULL_F64 with rel_tau2_raw=0.125 MUST be TECH_ERROR!
        ev_bad = copy.deepcopy(ev)
        ev_bad["c1r_roll"]["rel_tau2_raw"] = 0.125
        r_ev = w1g.evaluate_w1g_refine_stage1(
            g0_real, _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75), g0_evidence=ev_bad,
        )
        self.assertEqual(r_ev["transport_verdict"], "TECH_ERROR")

    def test_17_w1gt02_and_w1gt03_sealed_g0_tamper_and_nested_error_atomic_overwrite(self):
        """W1GT-02 & W1GT-03: CLI rejects single-field G0 tamper and atomically overwrites stale GO on nested/NPZ errors."""
        import subprocess
        w1f_dir = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"
        g0_real = w1g.attach_g0_tau2_from_w1f_aggregate(
            w1f_dir / "tau2_geom16_all8.json",
            w1f_dir / "return_402802" / "out" / "w1f_m3_mu25_v0025_10c_s101.json",
        )
        ev = _make_valid_g0_evidence()

        def _run_cli(arms, extra_args=()):
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                cmd = [sys.executable, str(SCRIPTS / "suyoung_3d_wave1g.py"), "EVAL_STAGE1"]
                for k, obj in zip(("g0", "g1", "g2", "g3", "g0-evidence"), (*arms, ev)):
                    fp = tdp / f"{k}.json"
                    fp.write_text(json.dumps(obj), encoding="utf-8", newline="\n")
                    cmd += [f"--{k}", str(fp)]
                out_p = tdp / "verdict.json"
                out_p.write_text('{"mechanical_verdict":"GO","transport_verdict":"GO","stage2_eligible":true,"stale":true}\n', encoding="utf-8", newline="\n")
                cmd += list(extra_args) + ["--out", str(out_p)]
                proc = subprocess.run(cmd, capture_output=True, text=True)
                return proc.returncode, json.loads(out_p.read_text(encoding="utf-8")), proc.stderr

        # W1GT-02: Mutate G0 phi_deformed_j_load from 0.7408 to 0.7608 -> MUST be rejected (rc=2, TECH_ERROR)!
        g0_tamp = copy.deepcopy(g0_real)
        g1_hi = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27, phi_def=0.7608)
        g0_tamp["phi_deformed_j_load"] = 0.7608
        rc_t, out_t, err_t = _run_cli([
            g0_tamp, g1_hi,
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75),
        ])
        self.assertEqual(rc_t, 2, out_t)
        self.assertEqual(out_t["mechanical_verdict"], "TECH_ERROR")
        self.assertFalse(out_t["stage2_eligible"])
        self.assertFalse(out_t.get("stale", False))

        # W1GT-03a: Missing phi_se_voxel in one offset row -> rc=2, no Traceback, stale GO overwritten!
        g3_miss = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75)
        del g3_miss["tau2_geom16"]["offsets"][1]["phi_se_voxel"]
        rc_m, out_m, err_m = _run_cli([
            copy.deepcopy(g0_real), _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0), g3_miss,
        ])
        self.assertEqual(rc_m, 2, err_m)
        self.assertNotIn("Traceback", err_m)
        self.assertFalse(out_m.get("stale", False))
        self.assertEqual(out_m["transport_verdict"], "TECH_ERROR")

        # W1GT-03b: Unreadable corrupt NPZ passed via --g1-npz -> rc=2, no Traceback, stale GO overwritten!
        with tempfile.TemporaryDirectory() as td_npz:
            bad_npz = Path(td_npz) / "corrupt.npz"
            bad_npz.write_bytes(b"not-a-valid-npz")
            rc_n, out_n, err_n = _run_cli(
                [
                    copy.deepcopy(g0_real), _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
                    _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0),
                    _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75),
                ],
                extra_args=("--g1-npz", str(bad_npz)),
            )
            self.assertEqual(rc_n, 2, err_n)
            self.assertNotIn("Traceback", err_n)
            self.assertFalse(out_n.get("stale", False))
            self.assertEqual(out_n["mechanical_verdict"], "TECH_ERROR")

    def test_18_w1gt04_finite_cgroup_usage_fail_closed_and_stage1_npz_ram_guard(self):
        """W1GT-04: Finite cgroup with missing/malformed usage MUST fail closed; Stage 1 NPZ path checks RAM before reads."""
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            def _mk(rel, txt):
                p = d / "fs" / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(txt, encoding="utf-8", newline="\n")
                return p
            _mk("proc/self/cgroup", "0::/job\n")
            _mk("sys/fs/cgroup/cgroup.controllers", "memory\n")
            _mk("sys/fs/cgroup/memory.max", "max\n")
            _mk("sys/fs/cgroup/job/memory.max", str(32 * GIB))
            _mk("proc/self/status", "VmRSS: 0 kB\nVmSize: 0 kB\n")
            _mk("proc/meminfo", f"MemAvailable: {80 * GIB // 1024} kB\n")
            cur_p = _mk("sys/fs/cgroup/job/memory.current", "unavailable\n")

            def _fake_path(arg):
                s = str(arg)
                if s.startswith("/proc/") or s.startswith("/sys/"):
                    return d / "fs" / s.lstrip("/")
                return Path(arg)

            with patch.object(w1g, "Path", side_effect=_fake_path), patch.dict(os.environ, {}, clear=True), patch.object(w1g, "_read_rlimit_as_soft_bytes", return_value=None):
                res_bad = w1g.evaluate_cpu_ram_preflight("12c_layer2", **w1g.probe_live_ram_budget())
                self.assertEqual(res_bad["rc"], 2, res_bad)
                cur_p.unlink()
                res_miss = w1g.evaluate_cpu_ram_preflight("12c_layer2", **w1g.probe_live_ram_budget())
                self.assertEqual(res_miss["rc"], 2, res_miss)

            # Stage 1 NPZ floor path MUST check RAM before reading se_pts_load / am_pts_load!
            low_ram = {
                "host_mem_avail_bytes": 80 * GIB, "cgroup_avail_bytes": 64 * GIB,
                "slurm_limit_bytes": 64 * GIB, "current_rss_bytes": 2 * GIB,
                "rlimit_as_soft_bytes": 50 * GIB, "current_virtual_bytes": 36 * GIB,
            }
            npz_p = d / "g1.npz"
            np.savez(npz_p, nx=np.array([240]), lx_um=np.array([20.0]), z_after_load=np.array([0.555]),
                     se_pts_load=np.array([[0.1, 0.1, 0.3]]), am_pts_load=np.array([[0.1, 0.1, 0.4]]))
            with np.load(npz_p) as arch:
                arch_t = type(arch)
            reads = []
            orig_get = arch_t.__getitem__
            def _track(self_a, key):
                reads.append(key)
                return orig_get(self_a, key)
            with patch.object(w1g, "probe_live_ram_budget", return_value=low_ram) as m_probe, patch.object(arch_t, "__getitem__", _track):
                kw = w1g._npz_floor_check_kwargs_w1g(npz_p, cells_per_d_se=12)
            self.assertEqual(m_probe.call_count, 1)
            self.assertIn("ram_preflight_error", kw)
            self.assertNotIn("se_pts_load", reads)
            self.assertNotIn("am_pts_load", reads)

    def test_19_w1gt05_producer_row0_vram_cap_and_w1gt06_common_window_enforcement(self):
        """W1GT-05: Refuse when GPU 0 low free VRAM forces locked producer cap below field floor; W1GT-06: refuse mismatched physical windows."""
        # W1GT-05: GPU 0 has only 1024 MiB -> locked s3d.query_gpu_mem_mb() caps ti.init to 2.0 GB (< 8.373 GiB for 12c)!
        inv_rows = [
            {"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 1024},
            {"index": "1", "uuid": "GPU-B", "total_mib": 24576, "free_mib": 22528},
        ]
        res_inv = w1g.evaluate_assigned_gpu_vram_preflight(12, assigned_device_id="GPU-B", nvidia_smi_rows=inv_rows)
        self.assertFalse(res_inv["ok"], res_inv)
        self.assertEqual(res_inv["rc"], 2)
        self.assertEqual(res_inv["status"], "REFUSED_INSUFFICIENT_VRAM")
        self.assertLess(res_inv["producer_init_cap_gb"], 8.373)

        # W1GT-06: Different physical windows (0.55 vs 0.85) MUST be refused by default (rc=2) and project cleanly under common_window_mode='intersect'
        with tempfile.TemporaryDirectory() as td:
            sub = 10
            xx, yy, zz = np.meshgrid((np.arange(sub) + 0.5) / sub, (np.arange(sub) + 0.5) / sub, 0.05 + (np.arange(5) + 0.5) / sub, indexing="ij")
            xyz = np.column_stack([xx.ravel(), yy.ravel(), zz.ravel()])
            def _mk_npz(p, nx, top):
                np.savez(
                    p, se_pts_load=xyz, se_gids=np.zeros(len(xyz), dtype=np.int64),
                    am_centers_load_box=np.empty((0, 3)), am_radii_box=np.empty(0),
                    am_pts_load=np.empty((0, 3)), am_gids=np.empty(0, dtype=np.int64),
                    lx_um=np.array([1.0]), ly_um=np.array([1.0]), lz_um=np.array([1.0]),
                    z_floor_box=np.array([0.05]), z_after_load=np.array([top]),
                    dx=np.array([1.0 / nx]), nx=np.array([nx]), ny=np.array([nx]),
                    pvol_se_box=np.array([(1.0 / sub) ** 3]), pvol_am_box=np.array([(1.0 / sub) ** 3]),
                )
            a_p, b_p = Path(td) / "a.npz", Path(td) / "b.npz"
            _mk_npz(a_p, 10, 0.55)
            _mk_npz(b_p, 12, 0.85)
            r_mis = w1g.run_cpu_decomposition_from_npzs(a_p, b_p, seed_label="w1gt06", ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
            self.assertEqual(r_mis["rc"], 2)
            self.assertEqual(r_mis["status"], "REFUSED_WINDOW_MISMATCH")

            r_int = w1g.run_cpu_decomposition_from_npzs(a_p, b_p, seed_label="w1gt06", common_window_mode="intersect", ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
            self.assertEqual(r_int["rc"], 0, r_int)
            self.assertEqual(r_int["common_window_box"], [0.05, 0.55])
            self.assertEqual(r_int["points"]["T_12_10"]["n_percolating"], 16)

    def test_20_w1gt2_nonuniform_rational_tie_nonfinite_qc_missing_npz_arrays_and_nan_lid(self):
        """W1G-TOOLS2-1213 regressions: W1GT-01 non-uniform tie, W1GT-03 1e400/NaN & missing NPZ fields, T2-N01 NaN lid."""
        import subprocess
        from unittest.mock import patch
        w1f_dir = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"
        g0_real = w1g.attach_g0_tau2_from_w1f_aggregate(
            w1f_dir / "tau2_geom16_all8.json",
            w1f_dir / "return_402802" / "out" / "w1f_m3_mu25_v0025_10c_s101.json",
        )
        ev = _make_valid_g0_evidence()

        # 1. W1GT-01: Non-uniform 16-row exact 9/10 tie (15x 5.0 + 1x 5.001 vs 15x 4.5 + 1x 4.5009) MUST be SCIENTIFIC_HOLD!
        g2 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0)
        g3 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.5)
        for rec, tx in ((g2, 5.001), (g3, 4.5009)):
            blk = rec["tau2_geom16"]
            blk["offsets"][1]["tau2_bulk_fv"] = tx
            blk["offsets"][1]["sigma_se_rel_fv"] = round(blk["offsets"][1]["phi_se_voxel"] / tx, 6)
            blk.update(w1g.aggregate_tau2_geom16_w1g(blk["offsets"]))
        r_tie = w1g.evaluate_w1g_refine_stage1(
            copy.deepcopy(g0_real),
            _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27),
            g2, g3, g0_evidence=ev,
        )
        self.assertEqual(r_tie["transport_verdict"], "SCIENTIFIC_HOLD", r_tie)
        self.assertFalse(r_tie["stage2_eligible"])

        # Same exact rational check for 5% tie (15x 5.0 + 1x 5.001 vs 15x 4.75 + 1x 4.75095 -> exact 19/20)
        g0_qs = _make_valid_arm_receipt("w1f_m3_mu25_v0025_10c_s101", tau2_g16=5.0)
        g4_qs = _make_valid_arm_receipt("w1g_m3_mu25_v00125_10c_s101", tau2_g16=4.75)
        for rec, tx in ((g0_qs, 5.001), (g4_qs, 4.75095)):
            blk = rec["tau2_geom16"]
            blk["offsets"][1]["tau2_bulk_fv"] = tx
            blk["offsets"][1]["sigma_se_rel_fv"] = round(blk["offsets"][1]["phi_se_voxel"] / tx, 6)
            blk.update(w1g.aggregate_tau2_geom16_w1g(blk["offsets"]))
        r_qs5 = w1g.evaluate_w1g_qs_10c(g0_qs, g4_qs, g0_evidence=ev)
        self.assertEqual(r_qs5["transport_verdict"], "SCIENTIFIC_HOLD", r_qs5)

        # 2. W1GT-03a: 1e400 overflow / NaN QC field in CLI EVAL_STAGE1 MUST overwrite prior GO with rc=2 TECH_ERROR (0 Traceback)!
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            g1 = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s101", tau2_g16=5.27)
            g2_ok = _make_valid_arm_receipt("w1g_m3_mu25_v0025_10c_s202", tau2_g16=5.0)
            g3_ok = _make_valid_arm_receipt("w1g_m3_mu25_v0025_12c_s202", tau2_g16=4.75)
            for lbl, obj in (("g0", g0_real), ("g1", g1), ("g2", g2_ok), ("g3", g3_ok), ("g0-evidence", ev)):
                (tdp / f"{lbl}.json").write_text(json.dumps(obj), encoding="utf-8", newline="\n")
            g3_txt = (tdp / "g3.json").read_text(encoding="utf-8").replace(
                '"hold_servo_max_abs_v_over_vslow": 0.04',
                '"hold_servo_max_abs_v_over_vslow": 1e400',
            )
            (tdp / "g3.json").write_text(g3_txt, encoding="utf-8", newline="\n")
            out_p = tdp / "verdict.json"
            out_p.write_text('{"mechanical_verdict":"GO","transport_verdict":"GO","stage2_eligible":true,"stale":true}\n', encoding="utf-8", newline="\n")
            proc = subprocess.run(
                [
                    sys.executable, str(SCRIPTS / "suyoung_3d_wave1g.py"), "EVAL_STAGE1",
                    "--g0", str(tdp / "g0.json"), "--g1", str(tdp / "g1.json"),
                    "--g2", str(tdp / "g2.json"), "--g3", str(tdp / "g3.json"),
                    "--g0-evidence", str(tdp / "g0-evidence.json"), "--out", str(out_p),
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(proc.returncode, 2, proc.stderr + proc.stdout)
            self.assertNotIn("Traceback", proc.stderr)
            ov = json.loads(out_p.read_text(encoding="utf-8"))
            self.assertFalse(ov.get("stale", False))
            self.assertEqual(ov["mechanical_verdict"], "TECH_ERROR")
            self.assertFalse(ov["stage2_eligible"])

            # 3. W1GT-03b: Declared NPZ missing am_pts_load / se_pts_load / z_after_load or 0-row array MUST fail closed (TECH_ERROR)!
            for tag, arrays in (
                ("missing_am", dict(z_after_load=[g3_ok["z_after_load_box"]], se_pts_load=[[0.1, 0.1, 0.05]])),
                ("missing_se", dict(z_after_load=[g3_ok["z_after_load_box"]], am_pts_load=[[0.1, 0.1, 0.05]])),
                ("empty_am", dict(z_after_load=[g3_ok["z_after_load_box"]], se_pts_load=[[0.1, 0.1, 0.05]], am_pts_load=np.empty((0, 3)))),
                ("missing_z", dict(se_pts_load=[[0.1, 0.1, 0.05]], am_pts_load=[[0.1, 0.1, 0.05]])),
            ):
                fp_npz = tdp / f"{tag}.npz"
                np.savez(fp_npz, **arrays)
                kw = w1g._npz_floor_check_kwargs_w1g(fp_npz, cells_per_d_se=12, ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
                self.assertIn("npz_load_error", kw, f"{tag} should fail closed: {kw}")

            # 4. T2-N01 (P2): NaN lid in 12c NPZ refused rc=2 with 0 solver calls & CLI overwrites stale diagnostic!
            def _mk_win(p, nx, top):
                np.savez(
                    p, se_pts_load=np.array([[0.1, 0.1, 0.2]]), se_gids=np.zeros(1, dtype=int),
                    am_centers_load_box=np.empty((0, 3)), am_radii_box=np.empty(0),
                    am_pts_load=np.empty((0, 3)), am_gids=np.empty(0, dtype=int),
                    lx_um=[1.0], ly_um=[1.0], lz_um=[1.0], z_floor_box=[0.05], z_after_load=[top],
                    dx=[1.0 / nx], nx=[nx], ny=[nx], pvol_se_box=[1e-3], pvol_am_box=[1e-3],
                )
            p10, p12 = tdp / "d10.npz", tdp / "d12.npz"
            _mk_win(p10, 10, 0.55)
            _mk_win(p12, 12, float("nan"))
            r_nan = w1g.run_cpu_decomposition_from_npzs(p10, p12, seed_label="nan12", ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
            self.assertEqual(r_nan["rc"], 2, r_nan)
            self.assertEqual(r_nan["status"], "REFUSED_WINDOW_MISMATCH")
            # Must serialize cleanly under allow_nan=False
            json.dumps(r_nan, allow_nan=False)
            diag_p = tdp / "diag.json"
            diag_p.write_text('{"rc":0,"stale":true}\n', encoding="utf-8", newline="\n")
            with patch.object(w1g, "probe_live_ram_budget", return_value={"host_mem_avail_bytes": 64 * GIB}):
                rc_cli_dc = w1g.main(["RUN_CPU_DECOMP", "--npz-10c", str(p10), "--npz-12c", str(p12), "--seed-label", "nan12", "--out", str(diag_p)])
            self.assertEqual(rc_cli_dc, 2)
            dc_ov = json.loads(diag_p.read_text(encoding="utf-8"))
            self.assertFalse(dc_ov.get("stale", False))
            self.assertEqual(dc_ov["rc"], 2)


if __name__ == "__main__":
    unittest.main()
