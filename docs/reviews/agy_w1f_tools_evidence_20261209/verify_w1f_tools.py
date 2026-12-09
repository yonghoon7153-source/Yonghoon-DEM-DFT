#!/usr/bin/env python3
"""Deterministic independent verification suite for W1F-TOOLS-1209.

Verifies Wave 1F tooling (scripts/suyoung_3d_wave1f.py, make_suyoung_3d_wave1f_ibb_block.py,
test_suyoung_3d_wave1f.py, w1f_ibb_block.txt, preregistration.md v2), producer & Wave 1E
isolation, W1ES0-P201/P301, W1FV2-P2-01..04, 16-offset tau2_geom16, C1R, Layer 2,
and direct counterexamples for W1F-TOOLS-P1-01..05 and P2-01..04.

No remote servers, no GPU runs, no timings, no host paths.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import warnings

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1f as w1f  # noqa: E402
import make_suyoung_3d_wave1f_ibb_block as blk  # noqa: E402
import test_suyoung_3d_wave1f as tw  # noqa: E402

UPSTREAM_BASE_PIN = "afd05b6315a028ad68cbb7a9ecd34b26ff18227c"

EXPECTED_SHA256 = {
    "scripts/suyoung_3d_wave1f.py": (
        "b5392fdf25817546c86b33ee4aa4690841bed442962191d4022d7f1b8aa63970"
    ),
    "scripts/make_suyoung_3d_wave1f_ibb_block.py": (
        "79d549f8df6a8c729ec447e8c752e7720c061dd37b117a28df7ba5b1ad26d02d"
    ),
    "scripts/test_suyoung_3d_wave1f.py": (
        "2aae1e7d900d73c70260cd3d3c01b4cdd09d0811a5bb93858a95b3354471ca07"
    ),
    "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt": (
        "e33d1e40af977f3f6e4a39e543618d57247bde06a53dcb86d257067498a342c8"
    ),
    "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md": (
        "b4216342294c1607b73fb4f26a9b64c9a370e664be1861627069f446c9ff6e4d"
    ),
    "docs/reviews/agy_w1f_tools_request_20261209.md": (
        "1b69edd67f8151e0b61e6b7fff16a1069fe86b887e044d0fdb6c4b6c425e30ae"
    ),
    "scripts/suyoung_3d_am_benchmark.py": (
        "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"
    ),
    "scripts/suyoung_3d_stage4_dev.py": (
        "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22"
    ),
    "scripts/additives.py": (
        "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a"
    ),
}

UNCHANGED_VS_UPSTREAM = (
    "scripts/suyoung_3d_stage4_dev.py",
    "scripts/additives.py",
    "scripts/mpm3d_compaction.py",
    "scripts/suyoung_3d_wave1e.py",
    "scripts/suyoung_3d_wave1e_stage0.py",
    "scripts/make_suyoung_3d_wave1e_stage0_blocks.py",
    "scripts/make_suyoung_3d_wave1e_ibb_block.py",
)

THREAD_ENV = (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "BLIS_NUM_THREADS",
)


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def check_pins_hygiene_isolation() -> None:
    section("1. TARGET SHA-256 PINS, HYGIENE & ISOLATION")
    priv_pat = re.compile(
        r"(?:[A-Za-z]:" + r"\\" + r"|/(?:ho" + r"me|mn" + r"t/[a-z])/|192\.168\.|10\.\d+\.\d+\.)"
    )
    for rel, exp in EXPECTED_SHA256.items():
        p = REPO / rel
        raw = p.read_bytes()
        got = hashlib.sha256(raw).hexdigest()
        cr = raw.count(b"\r")
        txt = raw.decode("utf-8")
        bt64 = re.findall(r"`[0-9a-fA-F]{64}`", txt)
        priv = priv_pat.findall(txt)
        ok = (got == exp) and (cr == 0) and (len(bt64) == 0) and (len(priv) == 0)
        print(f"PIN {rel:68s} ok={ok} bytes={len(raw):7d} CR={cr} bt64={len(bt64)} sha256={got[:16]}")
        assert ok, f"Pin/hygiene failure on {rel}: got={got}"

    # Verify md5 of w1f_ibb_block.txt matches request doc
    blk_raw = (REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt").read_bytes()
    blk_md5 = hashlib.md5(blk_raw).hexdigest()
    print(f"IBB_BLOCK_MD5 bytes={len(blk_raw)} md5={blk_md5} match={blk_md5 == '23823ed861d0e2f221dc94bc356de303'}")
    assert len(blk_raw) == 70071 and blk_md5 == "23823ed861d0e2f221dc94bc356de303"

    # Verify Wave 1E & shared producer files unchanged vs upstream afd05b631
    out = subprocess.check_output(
        ["git", "-C", str(REPO), "diff", "--name-only", f"{UPSTREAM_BASE_PIN}..HEAD", "--", *UNCHANGED_VS_UPSTREAM],
        text=True,
    ).strip()
    print(f"UNCHANGED_VS_AFD05B631 changed={out!r}")
    assert out == ""


def check_unit_tests_and_block_lint() -> None:
    section("2. UNIT TEST SUITES (-W DEFAULT, 0 WARNINGS) & BLOCK LINT")
    for k in THREAD_ENV:
        os.environ[k] = "1"
    for rel, exp_run, exp_skip in (
        ("scripts/test_suyoung_3d_wave1f.py", 7, 0),
        ("scripts/test_suyoung_3d_lid_servo_v2.py", 6, 0),
        ("scripts/test_suyoung_3d_lid_ramp.py", 9, 0),
        ("scripts/test_suyoung_3d_bc_fix.py", 10, 4),
    ):
        mod = Path(rel).stem
        suite = unittest.TestLoader().loadTestsFromName(mod)
        buf = io.StringIO()
        with warnings.catch_warnings(record=True) as wrec:
            warnings.simplefilter("default")
            res = unittest.TextTestRunner(stream=buf, verbosity=0).run(suite)
        print(
            f"UNITTEST {rel:44s} ran={res.testsRun} skipped={len(res.skipped)} "
            f"failed={len(res.failures)+len(res.errors)} warnings={len(wrec)} ok={res.wasSuccessful()}"
        )
        assert res.wasSuccessful() and res.testsRun == exp_run and len(res.skipped) == exp_skip and len(wrec) == 0

    r_chk = subprocess.run(
        [sys.executable, "-W", "default", str(SCRIPTS / "make_suyoung_3d_wave1f_ibb_block.py"), "--check"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    r_bn = subprocess.run(
        ["bash", "-n", str(REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt")],
        capture_output=True, text=True,
    )
    txt_blk = (REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt").read_text(encoding="utf-8")
    print(
        f"BLOCK_LINT check_rc={r_chk.returncode} bash_n_rc={r_bn.returncode} "
        f"bang={txt_blk.count('!')} tab={txt_blk.count(chr(9))} cr={txt_blk.count(chr(13))} "
        f"has_watch={('watch -n 30' in txt_blk)} has_servo={('two_stage_servo' in txt_blk)} "
        f"has_shift0125={('0.125 0.125 0.0' in txt_blk)}"
    )
    assert r_chk.returncode == 0 and r_bn.returncode == 0
    assert txt_blk.count("!") == 0 and txt_blk.count("\t") == 0 and txt_blk.count("\r") == 0


def check_q1_q4_q5_math_baseline() -> None:
    section("3. Q1 INTEGRITY, Q3/Q4/Q5 MATH & PREREG V2 ALIGNMENT")
    # Q1: W1ES0-P201 #1..#6 basic refusals + P2-04 non-hex/no-recompute gap
    tool_sha = w1f.sha256_file(Path(w1f.__file__))
    good = {
        "label": w1f.WAVE1F_LABEL, "registry_overridden": False,
        "tool_sha256": tool_sha, "case_plan_sha256": w1f.compute_case_plan_sha256(),
        "registry_sha256": w1f.compute_registry_sha256(), "producer_ok": True,
        "producer_sha256": dict(w1f.WAVE1F_PRODUCER_SHA256),
        "inputs": [{"role": "arm_01", "sha256": "a" * 64, "sha256_expected": "a" * 64, "sha256_after": "a" * 64, "sha256_ok": True}],
        "results": [{"role": "arm_01", "val": 2.0}, {"role": "arm_02", "val": 4.0}],
        "derived": {"mean_val": 3.0},
    }
    recomp = lambda rows: {"mean_val": sum(r["val"] for r in rows) / len(rows)}
    r_ok = w1f.verify_w1f_receipt_integrity(good, expected_input_roles=("arm_01",), recompute_derived=recomp)
    assert (r_ok["rc"], r_ok["status"]) == (0, "OK")
    muts = [
        ("1a_test_only", lambda d: d.__setitem__("label", "TEST_ONLY / X")),
        ("1b_reg_ovr", lambda d: d.__setitem__("registry_overridden", True)),
        ("2_tool_sha", lambda d: d.__setitem__("tool_sha256", "0" * 64)),
        ("3_plan_sha", lambda d: d.__setitem__("case_plan_sha256", "1" * 64)),
        ("4_prod_sha", lambda d: d["producer_sha256"].__setitem__("additives.py", "2" * 64)),
        ("5a_empty_in", lambda d: d.__setitem__("inputs", [])),
        ("5b_sha_after", lambda d: d["inputs"][0].__setitem__("sha256_after", "b" * 64)),
        ("5c_reg_sha", lambda d: d.__setitem__("registry_sha256", "c" * 64)),
        ("6_derived", lambda d: d.__setitem__("derived", {"mean_val": 99.0})),
    ]
    n_ref = 0
    for tag, fn in muts:
        d = copy.deepcopy(good)
        fn(d)
        rr = w1f.verify_w1f_receipt_integrity(d, expected_input_roles=("arm_01",), recompute_derived=recomp)
        assert (rr["rc"], rr["status"]) == (2, "REFUSED"), (tag, rr)
        n_ref += 1
    # P2-04 gap: non-hex 64-char string & omitted recompute_derived passes
    g_gap = copy.deepcopy(good)
    g_gap["inputs"][0].update({"sha256": "z" * 64, "sha256_expected": "z" * 64, "sha256_after": "z" * 64})
    g_gap["derived"] = {"mean_val": 999.0}
    r_gap = w1f.verify_w1f_receipt_integrity(g_gap, expected_input_roles=("arm_01",))
    print(f"Q1_W1ES0_P201 refusals={n_ref}/9 P2_04_nonhex_no_recomp_rc={r_gap['rc']}")
    assert r_gap["rc"] == 0

    # Q5 math: T1 analytic sphere cap & C1R roll
    ra, rs, d_sep = 3.0, 0.5, 3.2
    x_pl = (d_sep * d_sep + ra * ra - rs * rs) / (2.0 * d_sep)
    cap_exact = (ra - x_pl) / (2.0 * ra)
    cap_got = w1f.analytic_sphere_cap_coverage(ra, rs, d_sep)
    c1r_eq = w1f.evaluate_c1r_roll(2.5, 2.5, 0.4, 0.4)["status"]
    c1r_ok = w1f.evaluate_c1r_roll(2.5, 2.5 + 2e-6, 0.4, 0.4)["status"]
    c1r_bad = w1f.evaluate_c1r_roll(2.5, 2.5 + 3e-6, 0.4, 0.4)["status"]
    print(f"Q5_MATH T1_cap_diff={abs(cap_got-cap_exact):.2e} C1R={c1r_eq}/{c1r_ok}/{c1r_bad} n_offsets={len(w1f.TAU2_16_OFFSETS)}")
    assert abs(cap_got - cap_exact) < 1e-15 and (c1r_eq, c1r_ok, c1r_bad) == ("EXACT", "WITHIN_TOL", "TECH_ERROR")
    assert len(w1f.TAU2_16_OFFSETS) == 16

    # Q4 prereg v2 alignment tokens
    ptxt = (REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md").read_text(encoding="utf-8")
    tokens = ("B3_m0025", "phi_deformed_j_load", "f_am_top_hold_end", "target_gpa", "Stage 2 (래치 직후 과도 창)")
    for tok in tokens:
        assert tok in ptxt, f"Missing token {tok}"
    print(f"Q4_PREREG_V2_TOKENS matched={len(tokens)}/{len(tokens)}")


def check_p1_counterexamples() -> None:
    section("4. DIRECT COUNTEREXAMPLES FOR P1-01..P1-05")

    # P1-01: build_arm_cli_args fails real suyoung_3d_am_benchmark.py argparse on ALL 9 arms!
    n_cli_fail = 0
    sample_err = ""
    for arm_name in w1f.WAVE1F_REGISTERED_ARMS:
        argv = w1f.build_arm_cli_args(arm_name, out_dir=Path("/tmp/w1f_dummy"), arch="cuda")
        r = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py")] + argv, capture_output=True, text=True)
        if r.returncode == 2 and "unrecognized arguments:" in r.stderr:
            n_cli_fail += 1
            if not sample_err:
                sample_err = [ln for ln in r.stderr.splitlines() if "unrecognized arguments:" in ln][-1].strip()
    print(f"P1_01_CLI_UNRECOGNIZED_ARGS failed_arms={n_cli_fail}/{len(w1f.WAVE1F_REGISTERED_ARMS)} sample={sample_err}")
    assert n_cli_fail == 9

    # P1-02: Real producer w1f_route_ii_bc_v2 receipt schema -> 4 false TECH_ERRORs + dead w_ext_hold_servo QC
    lx = 20.0
    dx = 1.0 / 160.0
    z_floor_box = 4 * dx   # 0.025 -> 0.500 um
    z_at_target = 0.560
    z_after_load = 0.556
    real_v2_rec = {
        "label": w1f.WAVE1F_LABEL, "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
        "name": "w1f_m3_mu25_v0025_8c_s101", "am_model": "full_mpm", "arch": "cuda", "seed": 101,
        "box_um": [20.0, 20.0, 18.0], "n_am": 16, "n_se": 2555, "pack_sha256": "a" * 64,
        "cells_per_d_se": 8, "grid": [160, 160, 144], "dx_um": 0.125, "grid_origin_shift_dx": [0.0, 0.0, 0.0],
        "z_floor_box": round(z_floor_box, 6), "z_floor_um": round(z_floor_box * lx, 5),
        "z_after_load_box": round(z_after_load, 6),
        "z_lid_load_target_um": round((z_after_load - z_floor_box) * lx, 6),  # real bm L5221!
        "load_target_nz_expected": int(round((z_after_load - z_floor_box) / dx)),
        "target_gpa": 0.30, "platen_mach": 0.0025, "v_wall": 0.09133464187657764 / 6.0, "t_hold_phys": 0.109458,
        "reached_target": True, "phi_at_target": 0.602, "phi_deformed_j_load": 0.600,
        "p_top_at_target_gpa": 0.301, "p_bot_at_target_gpa": 0.302, "f_am_top_at_target": 0.375,
        "p_top_hold_end_gpa": 0.277, "p_bot_hold_end_gpa": 0.276, "f_am_top_hold_end": 0.380,
        "z_bed_load_um": round((z_after_load - z_floor_box) * lx, 4),
        "nonfinite_count": 0, "w_ext_load": 0.050, "ke_am_over_wext_target": 0.0005, "ke_se_over_wext_target": 0.0002,
        "dens_gen": "lab20261014", "bc_fix_generation": "w1f_route_ii_bc_v2", "floor_bc": "k_floor",
        "lid_bc": "linear", "lid_ramp_cells": None, "lid_control": "two_stage_servo",
        "lid_slow_trigger_frac": 0.75, "lid_slow_factor": 0.25, "lid_servo_kp": 0.5,
        "floor_plane_k": 4, "floor_plane_box": round(z_floor_box, 6),
        "lid_v_slow": 0.25 * (0.09133464187657764 / 6.0), "lid_stage2_latched": True, "lid_stage2_latch_step": 1000,
        "z_at_target_box": round(z_at_target, 6), "hold_servo_max_abs_v_over_vslow": 0.05,
        "p_top_hold_last25_gpa": 0.277, "p_bot_hold_last25_gpa": 0.276,
        "voxel_load": {
            "se_grain_ids_valid": True, "downsample_used": 1, "fv_converged": True, "se_percolating": True,
            "phi_se_voxel": 0.35, "sigma_se_rel_fv": 0.14, "tau2_bulk_fv": 2.50, "vox_grid": [160, 160, 85],
        },
        "trace": [
            {"step": 500, "phase": "load", "z_lid_um": round((z_at_target + 0.05 - z_floor_box) * lx, 4), "p_top_gpa": 0.15},
            {"step": 1500, "phase": "load_target", "z_lid_um": round((z_at_target - z_floor_box) * lx, 4), "p_top_gpa": 0.301},
            {"step": 1800, "phase": "hold_servo", "z_lid_um": round((z_after_load - z_floor_box) * lx, 4), "p_top_gpa": 0.277},
        ],
    }
    errs_p102 = w1f.validate_w1f_arm_receipt(real_v2_rec, npz_z_after_load=z_after_load)
    _, qc_p102 = w1f._check_arm_mechanical(real_v2_rec)
    print(f"P1_02_REAL_RECEIPT_REJECTED n_errs={len(errs_p102)} w_ext_hold_over_load={qc_p102['w_ext_hold_over_load']}")
    for e in errs_p102:
        print(f"  P1_02_ERR: {e}")
    assert len(errs_p102) == 4 and qc_p102["w_ext_hold_over_load"] is None

    # P1-03: aggregate_tau2_geom16 fails on real compute_voxel_metrics_and_tau2 key ('sigma_se_rel_fv' vs 'sigma_rel')
    agg_real = w1f.aggregate_tau2_geom16([dict(real_v2_rec["voxel_load"]) for _ in range(16)])
    print(
        f"P1_03_TAU2_KEY_MISMATCH status={agg_real['status']} n_conv={agg_real['n_converged']} "
        f"n_perc={agg_real['n_percolating']} tau2={agg_real['tau2_geom16']}"
    )
    assert agg_real["status"] == "SCIENTIFIC_HOLD" and agg_real["n_percolating"] == 0 and agg_real["tau2_geom16"] is None

    # P1-04a: Layer 2 wrong SID_SE code (hardcoded 1 vs producer SID_SE=6, SID_AM_S=1, SID_AM_P=2)
    ph_sid = np.zeros((8, 8, 8), dtype=np.uint8)
    amg_sid = np.full((8, 8, 8), -1, dtype=np.int32)
    seg_sid = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_sid[3, 3, 3] = bm.SID_AM_P; amg_sid[3, 3, 3] = 1
    ph_sid[4, 3, 3] = bm.SID_SE;   seg_sid[4, 3, 3] = 10
    ph_sid[4, 4, 3] = bm.SID_SE;   seg_sid[4, 4, 3] = 11
    r_sid = w1f.compute_layer2_coverage_interface(ph_sid, amg_sid, seg_sid, dx_um=0.125)
    print(
        f"P1_04A_SID_SE_CODE_MISMATCH producer_SID_SE={bm.SID_SE} am_se_cnt={r_sid['am_se_face_count']} "
        f"C_end_0={r_sid['C_end_0']} se_se_pairs={r_sid['se_se_pair_count']}"
    )
    assert bm.SID_SE == 6 and r_sid["am_se_face_count"] == 0 and r_sid["C_end_0"] == 0.0 and r_sid["se_se_pair_count"] is None

    # P1-04b: Layer 2 periodic_xy=False hardcodes z-axis for x, y, z!
    ph_x = np.zeros((8, 8, 8), dtype=np.int8); amg_x = np.full((8, 8, 8), -1, dtype=np.int32); seg_x = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_x[3, 3, 3] = 2; amg_x[3, 3, 3] = 1; ph_x[4, 3, 3] = 1; seg_x[4, 3, 3] = 10
    rx_np = w1f.compute_layer2_coverage_interface(ph_x, amg_x, seg_x, dx_um=0.125, periodic_xy=False)
    ph_z = np.zeros((8, 8, 8), dtype=np.int8); amg_z = np.full((8, 8, 8), -1, dtype=np.int32); seg_z = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_z[3, 3, 3] = 2; amg_z[3, 3, 3] = 1; ph_z[3, 3, 4] = 1; seg_z[3, 3, 4] = 10
    rz_np = w1f.compute_layer2_coverage_interface(ph_z, amg_z, seg_z, dx_um=0.125, periodic_xy=False)
    # P1-04c: Flat slab (0,0,1) coarea gives 2/3 * raw (42.67 vs 64.00)
    ph_sl = np.zeros((8, 8, 8), dtype=np.int8); amg_sl = np.full((8, 8, 8), -1, dtype=np.int32); seg_sl = np.full((8, 8, 8), -1, dtype=np.int32)
    ph_sl[:, :, 3] = 2; amg_sl[:, :, 3] = 1; ph_sl[:, :, 4] = 1; seg_sl[:, :, 4] = 10
    r_sl = w1f.compute_layer2_coverage_interface(ph_sl, amg_sl, seg_sl, dx_um=1.0)
    print(
        f"P1_04B_NOPER_AXIS_BUG x_contact_cnt={rx_np['am_se_face_count']} z_contact_cnt={rz_np['am_se_face_count']} "
        f"z_dir={rz_np['am_se_face_dir_counts']} slab_raw={r_sl['am_se_area_raw_um2']:.1f} slab_coarea={r_sl['am_se_area_coarea_um2']:.4f}"
    )
    assert rx_np["am_se_face_count"] == 0 and rz_np["am_se_face_count"] == 3 and abs(r_sl["am_se_area_coarea_um2"] - 64.0 * 2.0 / 3.0) < 1e-12

    # P1-05: w1f_ibb_block.txt structural Slurm/runner defects
    bt = (REPO / "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt").read_text(encoding="utf-8")
    has_qos = "--qos=" in bt
    has_gpu1_12h = ("--gres=gpu:1" in bt) and ("--time=12:00:00" in bt)
    has_check_true = "check=True" in bt
    has_cd_sbatch = 'cd "$RUN" && sbatch' in bt
    has_rel_out = "--output=logs/%x_%j.out" in bt
    writes_done_json = "W1F_DONE.json" in bt and "> \"$OUT/W1F_DONE.json\"" in bt
    stages_producer = "suyoung_3d_am_benchmark.py <<" in bt or "tar -xzf" in bt
    print(
        f"P1_05_IBB_BLOCK has_qos={has_qos} single_gpu_12h={has_gpu1_12h} check_true_abort={has_check_true} "
        f"rel_out_no_cd={has_rel_out and not has_cd_sbatch} stages_producer={stages_producer} writes_done_json={writes_done_json}"
    )
    assert (not has_qos) and has_gpu1_12h and has_check_true and has_rel_out and (not has_cd_sbatch) and (not stages_producer) and (not writes_done_json)


def check_p2_counterexamples() -> None:
    section("5. DIRECT COUNTEREXAMPLES FOR P2-01..P2-03")
    # P2-01: validate_w1f_arm_receipt accepts wrong mu/mach/seed/shift/model/status & empty trace
    rec = tw._synthetic_w1f_arm_receipt("w1f_m3_mu25_v0025_8c_s101")
    bad = copy.deepcopy(rec)
    bad.update({
        "mu_am_se": 0.0, "platen_mach": 0.05, "seed": 999,
        "grid_origin_shift_dx": [0.5, 0.5, 0.0], "am_model": "hard_rigid",
        "status": "AM_3WAY_INCOMPLETE", "recontact_after_detach": False, "trace": [],
    })
    e_p201 = w1f.validate_w1f_arm_receipt(bad, npz_z_after_load=rec["z_after_load_box"])
    print(f"P2_01_UNBOUND_PARAMS_EMPTY_TRACE errs={e_p201}")
    assert e_p201 == []

    # P2-02: Missing registered evaluators & CLI subcommands
    has_gs = hasattr(w1f, "evaluate_w1f_grid_shift")
    has_sd = hasattr(w1f, "evaluate_w1f_seeds")
    has_npz_t16 = hasattr(w1f, "run_tau2_geom16_from_npz")
    print(f"P2_02_MISSING_EVALUATORS grid_shift={has_gs} seeds={has_sd} npz_tau16={has_npz_t16}")
    assert not (has_gs or has_sd or has_npz_t16)

    # P2-03: analyze_lid_spikes_split drops 2 boundary transitions
    tr = [
        {"step": 100, "phase": "load", "z_lid_um": 10.0, "p_top_gpa": 0.200},
        {"step": 200, "phase": "load", "z_lid_um": 9.90, "p_top_gpa": 0.226},  # +26 MPa
        {"step": 220, "phase": "load", "z_lid_um": 9.88, "p_top_gpa": 0.246},  # +20 MPa across latch!
        {"step": 240, "phase": "load", "z_lid_um": 9.86, "p_top_gpa": 0.247},  # +1 MPa
        {"step": 260, "phase": "load", "z_lid_um": 9.84, "p_top_gpa": 0.267},  # +20 MPa across tr->st!
        {"step": 280, "phase": "load", "z_lid_um": 9.82, "p_top_gpa": 0.268},  # +1 MPa
    ]
    sp = w1f.analyze_lid_spikes_split(tr, dx_um=0.125, latch_step=200, transient_frames=2, n_perm=100, rng_seed=0)
    n_all = sp["all_load"]["ge_12mpa"]["n"]
    n_sum = sp["stage1"]["ge_12mpa"]["n"] + sp["stage2_transient"]["ge_12mpa"]["n"] + sp["stage2_steady"]["ge_12mpa"]["n"]
    print(f"P2_03_SPIKE_BOUNDARY_DROP all_ge12={n_all} sum_segments={n_sum}")
    assert n_all == 3 and n_sum == 1


def main() -> int:
    print("W1F-TOOLS-1209 INDEPENDENT DETERMINISTIC VERIFICATION")
    check_pins_hygiene_isolation()
    check_unit_tests_and_block_lint()
    check_q1_q4_q5_math_baseline()
    check_p1_counterexamples()
    check_p2_counterexamples()
    print("\nALL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
