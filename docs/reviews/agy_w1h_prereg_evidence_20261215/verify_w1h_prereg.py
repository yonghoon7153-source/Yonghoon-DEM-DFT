#!/usr/bin/env python3
"""Independent verification & adversarial counterexample suite for W1H-PREREG-1215.

Deterministic, read-only against repository assets (no repo/frozen file edits,
no network/server access, no GPU runs). Runs fast by default (~2-4s); pass
--include-heavy to also invoke the locked producer pre-Taichi path for 12c/14c/16c.
"""
from __future__ import annotations

import argparse
import copy
import gc
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_stage4_dev as s3d  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402
import suyoung_3d_wave1h as w1h  # noqa: E402
import test_suyoung_3d_wave1h as tw1h  # noqa: E402

STAGE1_DIR = REPO / "docs" / "data" / "suyoung_3d_wave1g_stage1_20261214" / "return_406783"
WAVE1F_DIR = REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_eval(r101, h1, r202, h2, *, binding=None, reuse_inputs=None, **kw):
    if binding is None:
        binding = {tw1h.G1: {"status": "OK"}, tw1h.G3: {"status": "OK"}}
    if reuse_inputs is None:
        reuse_inputs = {tw1h.G1: [], tw1h.G3: []}
    return w1h.evaluate_w1h_refine_12c_14c(
        r101, h1, r202, h2, reuse_binding=binding, reuse_inputs=reuse_inputs, **kw
    )


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-heavy", action="store_true")
    args = ap.parse_args()

    # ------------------------------------------------------------------
    # [S0] Script SHA-256 pins, self-checks, LF & hygiene on target files
    # ------------------------------------------------------------------
    print("[S0] PINS_SELFCHECK_HYGIENE")
    expected_shas = {
        "scripts/suyoung_3d_wave1h.py": "c19de0441508b16da6b5bc1195f15b48fd89c43590754fa814056d24b95c2b9d",
        "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
        "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
        "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
        "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    }
    for rel, exp in expected_shas.items():
        got = sha256_file(REPO / rel)
        assert got == exp, f"SHA mismatch for {rel}: {got} != {exp}"
        print(f"  pin_ok {rel} bytes={(REPO / rel).stat().st_size} sha16={got[:16]}")
    chk_h = w1h.run_self_check_w1h()
    chk_g = w1g.run_self_check()
    assert chk_h["status"] == "CHECK_W1H_OK"
    assert chk_g["status"] == "CHECK_W1G_OK"
    print(f"  self_check w1h={chk_h['status']} w1g={chk_g['status']} plan_sha16={chk_h['plan_sha256'][:16]}")
    for rel in (
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
    ):
        raw = (REPO / rel).read_bytes()
        assert raw.count(b"\r") == 0 and not raw.startswith(b"\xef\xbb\xbf")
        hits = w1g._FORBIDDEN_HYGIENE_RE.findall(raw.decode("utf-8"))
        assert not hits, f"Hygiene hit in {rel}: {hits}"
        print(f"  target_hygiene_ok {rel} bytes={len(raw)} cr=0 bom=False hits=0")

    # ------------------------------------------------------------------
    # [S1] Q1: PRINT_ARM_ARGS 14c vs 12c CLI and real Stage 1 receipts
    # ------------------------------------------------------------------
    print("[S1] Q1_PRODUCER_ARGS_PARITY")
    for h_arm, g_arm in ((tw1h.H1, tw1h.G1), (tw1h.H2, tw1h.G3)):
        a14 = w1h.build_arm_cli_args_w1h(h_arm, out_dir=Path("out_w1h"))
        a12 = w1g.build_arm_cli_args(g_arm, out_dir=Path("out_w1h"))
        f14, f12 = tw1h._flag_map(a14), tw1h._flag_map(a12)
        diff_keys = sorted(k for k in set(f14) | set(f12) if f14.get(k) != f12.get(k))
        assert diff_keys == ["--cells", "--label", "--name", "--out", "--save-state"]
        assert a14[0] == a12[0] == "RUN_3WAY" and len(a14) == len(a12)
        rec12 = json.loads((STAGE1_DIR / "out_wave1g" / f"{g_arm}.json").read_text(encoding="utf-8"))
        receipt_checks = [
            rec12["am_model"] == f14["--am-model"][0],
            rec12["dens_gen"] == f14["--dens-gen"][0],
            rec12["box_um"] == [float(f14["--lx"][0]), float(f14["--ly"][0]), float(f14["--lz"][0])],
            rec12["d_am_um"] == float(f14["--d-am"][0]),
            rec12["d_se_um"] == float(f14["--d-se"][0]),
            rec12["n_am"] == int(f14["--n-am"][0]),
            rec12["mu_se_se"] == float(f14["--mu-se-se"][0]),
            rec12["mu_am_se"] == float(f14["--mu-am-se"][0]),
            rec12["mu_am_am"] == float(f14["--mu-am-am"][0]),
            rec12["platen_mach"] == float(f14["--platen-mach"][0]),
            rec12["grid_origin_shift_dx"] == [float(x) for x in f14["--grid-origin-shift"]],
            rec12["seed"] == int(f14["--seed"][0]),
            rec12["target_gpa"] == float(f14["--target-gpa"][0]),
            rec12["damp_load_dev_zeta"] == float(f14["--damp-load-dev"][0]),
            rec12["damp_unload_zeta"] == float(f14["--damp-unload"][0]),
            rec12["voxel_load"]["downsample_used"] == int(f14["--voxel-downsample"][0]),
            rec12["floor_bc"] == f14["--floor-bc"][0],
            rec12["lid_bc"] == f14["--lid-bc"][0],
            rec12["lid_control"] == f14["--lid-control"][0],
            rec12["lid_slow_trigger_frac"] == float(f14["--lid-slow-trigger-frac"][0]),
            rec12["lid_slow_factor"] == float(f14["--lid-slow-factor"][0]),
            rec12["lid_servo_kp"] == float(f14["--lid-servo-kp"][0]),
            rec12["arch"] == f14["--arch"][0],
        ]
        assert all(receipt_checks)
        print(f"  args_parity_ok {g_arm}->{h_arm} diff5={diff_keys} stage1_receipt_common={len(receipt_checks)}/{len(receipt_checks)}")

    # ------------------------------------------------------------------
    # [S2] Q2: 12c reuse pins, rounding boundary proximity, thread parity
    # ------------------------------------------------------------------
    print("[S2] Q2_REUSE_PINS_AND_NUMERICAL_SENSITIVITY")
    raw_map = {}
    for ln in (STAGE1_DIR / "RAW_SHA256_BEFORE_MASK.txt").read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s and not s.startswith("#"):
            parts = s.split()
            raw_map[parts[1]] = parts[0]
    repo_map = {}
    for ln in (STAGE1_DIR / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        s = ln.strip()
        if s and not s.startswith("#"):
            parts = s.split()
            repo_map[parts[1]] = parts[0]
    for arm, pin in w1h.WAVE1H_REUSE_12C.items():
        done_kv = dict(
            ln.split("=", 1)
            for ln in (STAGE1_DIR / "out_wave1g" / "done" / f"{arm}.done").read_text(encoding="utf-8").splitlines()
            if "=" in ln
        )
        rec_p = STAGE1_DIR / "out_wave1g" / f"{arm}.json"
        t16_p = STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"
        rec = json.loads(rec_p.read_text(encoding="utf-8"))
        t16 = json.loads(t16_p.read_text(encoding="utf-8"))
        assert pin["raw_receipt_sha256"] == raw_map[f"out_wave1g/{arm}.json"] == done_kv["json_sha256"]
        assert pin["repo_masked_receipt_sha256"] == repo_map[f"out_wave1g/{arm}.json"] == sha256_file(rec_p)
        assert pin["t16_sha256"] == raw_map[f"post_stage1/t16_{arm}.json"] == repo_map[f"post_stage1/t16_{arm}.json"] == sha256_file(t16_p)
        assert pin["npz_sha256"] == rec["state_npz_sha256"] == done_kv["npz_sha256"]
        assert int(pin["npz_bytes"]) == int(done_kv["npz_bytes"])
        assert pin["expected_tau2_geom16"] == t16["tau2_geom16"]
        assert pin["pack_sha256"] == rec["pack_sha256"]
        near = []
        for idx, o in enumerate(t16["offsets"]):
            ratio = o["phi_se_voxel"] / o["sigma_se_rel_fv"]
            dist_half = abs((ratio * 1e4) - math.floor(ratio * 1e4) - 0.5)
            if dist_half < 0.08:
                near.append((idx, round(dist_half, 4)))
        c1r = t16["c1r_roll"]
        print(f"  reuse_pin_ok {arm} npz_bytes={pin['npz_bytes']} c1r={c1r['status']}({c1r['rel_tau2_raw']:.3e}) near_4dp_half={near}")

    # Thread determinism test on synthetic 32^3 percolating mask (OMP/OPENBLAS/MKL 1 vs 4)
    thr_outs = {}
    for nt in ("1", "4"):
        code = (
            f"import json, sys, numpy as np; sys.path.insert(0, {str(SCRIPTS)!r}); "
            "import suyoung_3d_am_benchmark as bm; "
            "rng = np.random.default_rng(12345); mask = rng.random((32,32,32)) > 0.45; "
            "mask[:,:,0] = True; mask[:,:,-1] = True; "
            "print(json.dumps(bm._solve_tau2_fv_numpy(mask, r_gb=0.0, rtol=1e-6, maxiter=5000), sort_keys=True))"
        )
        env = dict(os.environ, OMP_NUM_THREADS=nt, OPENBLAS_NUM_THREADS=nt, MKL_NUM_THREADS=nt)
        pr = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, check=True)
        thr_outs[nt] = json.loads(pr.stdout)
    assert thr_outs["1"] == thr_outs["4"]
    print(f"  fv_solver_threads_1_vs_4_bit_identical=True iters={thr_outs['1']['iters']} sigma_rel={thr_outs['1']['sigma_rel']:.12f}")

    # ------------------------------------------------------------------
    # [S3] Q3/Q5/Q6: Positive gate, strict '<' boundaries, & valid refusals
    # ------------------------------------------------------------------
    print("[S3] GATE_BOUNDARIES_AND_REFUSALS")
    r101, h1, r202, h2 = tw1h._four_receipts(w1h)
    base_ok = run_eval(r101, h1, r202, h2)
    assert base_ok["mechanical_verdict"] == "GO" and base_ok["transport_verdict"] == "GO" and base_ok["both_go"]

    # Exact strict '<' boundary tests: all must SCIENTIFIC_HOLD (not GO)
    # 1) d_phi == 0.01 exactly
    a, b, c_, d = tw1h._four_receipts(w1h, phi_h1=round(0.74861 + 0.01, 5))
    assert run_eval(a, b, c_, d)["mechanical_verdict"] == "SCIENTIFIC_HOLD"
    # 2) d_f_am == 0.05 exactly
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["f_am_top_hold_end"] = round(a["f_am_top_hold_end"] + 0.05, 4)
    assert run_eval(a, b, c_, d)["mechanical_verdict"] == "SCIENTIFIC_HOLD"
    # 3) rel_tau2 == 0.10 exactly
    a, b, c_, d = tw1h._four_receipts(w1h, t_h1=4.59)
    assert run_eval(a, b, c_, d)["transport_verdict"] == "SCIENTIFIC_HOLD"
    # 4) pair pressure == 0.10 of target (0.03 GPa)
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["p_top_at_target_gpa"] = round(a["p_top_at_target_gpa"] + 0.03, 5)
    assert run_eval(a, b, c_, d)["mechanical_verdict"] == "SCIENTIFIC_HOLD"
    # 5) target pressure == 0.15 of target (0.345 GPa)
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["p_top_hold_last25_gpa"] = 0.345
    assert run_eval(a, b, c_, d)["mechanical_verdict"] == "SCIENTIFIC_HOLD"
    # 6) KE / W_ext == 0.01 exactly
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["ke_am_over_wext_target"] = 0.01
    assert run_eval(a, b, c_, d)["mechanical_verdict"] == "SCIENTIFIC_HOLD"

    # 7) Non-percolating 1 of 16 offsets (origin percolates) -> SCIENTIFIC_HOLD
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["tau2_geom16"]["offsets"][7]["se_percolating"] = False
    b["tau2_geom16"]["offsets"][7]["tau2_bulk_fv"] = None
    b["tau2_geom16"]["offsets"][7]["sigma_se_rel_fv"] = 0.0
    b["tau2_geom16"]["n_percolating"] = 15
    b["tau2_geom16"]["status"] = "SCIENTIFIC_HOLD"
    b["tau2_geom16"]["tau2_geom16"] = None
    res_np1 = run_eval(a, b, c_, d)
    assert res_np1["transport_verdict"] == "SCIENTIFIC_HOLD" and not res_np1["tech_reasons"]

    # 8) FV non-converged on 1 of 16 offsets -> TECH_ERROR (precedence over GO/HOLD)
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["tau2_geom16"]["offsets"][3]["fv_converged"] = False
    b["tau2_geom16"]["n_converged"] = 15
    b["tau2_geom16"]["status"] = "TECH_ERROR"
    b["tau2_geom16"]["tau2_geom16"] = None
    res_fv = run_eval(a, b, c_, d)
    assert res_fv["mechanical_verdict"] == "TECH_ERROR" and res_fv["transport_verdict"] == "TECH_ERROR"

    # 9) Origin 4dp mismatch (0.0001) -> TECH_ERROR
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["voxel_load"]["tau2_bulk_fv"] = round(b["voxel_load"]["tau2_bulk_fv"] + 0.0001, 4)
    assert run_eval(a, b, c_, d)["transport_verdict"] == "TECH_ERROR"

    # 10) Forged C1R status WITHIN_TOL_FULL_F64 with rel_tau2_raw > 1e-6 -> TECH_ERROR
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["tau2_geom16"]["c1r_roll"]["status"] = "WITHIN_TOL_FULL_F64"
    b["tau2_geom16"]["c1r_roll"]["rel_tau2_raw"] = 1.0001e-6
    assert run_eval(a, b, c_, d)["transport_verdict"] == "TECH_ERROR"

    # 11) Intersect-like cut window (-0.005 box) -> TECH_ERROR
    a, b, c_, d = tw1h._four_receipts(w1h)
    b["tau2_geom16"]["window_box"] = [b["z_floor_box"], b["z_after_load_box"] - 0.005]
    assert run_eval(a, b, c_, d)["transport_verdict"] == "TECH_ERROR"

    # 12) Mid-run modified .npz in RUN_TAU2_16 -> rc=2 TECH_ERROR
    with tempfile.TemporaryDirectory() as td:
        p14 = Path(td) / "tiny14.npz"
        tw1h._write_tiny_npz(p14, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
        orig_fn = w1g.run_tau2_geom16_from_npz_w1g
        def _mut(*fa, **fkw):
            out = orig_fn(*fa, **fkw)
            with p14.open("ab") as fh:
                fh.write(b"\x00")
            return out
        w1g.run_tau2_geom16_from_npz_w1g = _mut
        try:
            r_mut = w1h.run_tau2_geom16_from_npz_w1h(
                p14, arm_name=tw1h.H1, run_c1r=False,
                ram_preflight_override={"host_mem_avail_bytes": 400 * w1h.GIB},
                allow_unregistered_geometry=True,
            )
            assert r_mut["rc"] == 2 and r_mut["status"] == "TECH_ERROR" and r_mut["reason"] == "input_npz_changed_during_run"
        finally:
            w1g.run_tau2_geom16_from_npz_w1g = orig_fn
    print("  strict_boundaries_6of6=HOLD nonperc_1of16=HOLD fv_nonconv=TECH origin_diff=TECH c1r_forge=TECH cut_win=TECH midrun_mut=TECH")

    # ------------------------------------------------------------------
    # [S4] Adversarial counterexamples (P1 & P2)
    # ------------------------------------------------------------------
    print("[S4] ADVERSARIAL_COUNTEREXAMPLES")
    # CE-1 & CE-2 combined with real nx=240 .npz on disk (W1HPR-P1-01 + W1HPR-P1-02)
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        h1_npz = tdp / "h1_wrong_12c_grid.npz"
        h2_npz = tdp / "h2_real_14c_grid.npz"
        zf, zt1, zt2 = 0.025, 0.554167, 0.553571
        np.savez(
            h1_npz,
            nx=np.array([240], dtype=np.int32), ny=np.array([240], dtype=np.int32),
            lx_um=np.array([20.0]), ly_um=np.array([20.0]),
            z_floor_box=np.array([zf]), z_after_load=np.array([zt1]),
            se_pts_load=np.array([[0.5, 0.5, 0.3]], dtype=np.float64),
            am_pts_load=np.array([[0.5, 0.5, 0.3]], dtype=np.float64),
        )
        np.savez(
            h2_npz,
            nx=np.array([280], dtype=np.int32), ny=np.array([280], dtype=np.int32),
            lx_um=np.array([20.0]), ly_um=np.array([20.0]),
            z_floor_box=np.array([zf]), z_after_load=np.array([zt2]),
            se_pts_load=np.array([[0.5, 0.5, 0.3]], dtype=np.float64),
            am_pts_load=np.array([[0.5, 0.5, 0.3]], dtype=np.float64),
        )
        sha1, sha2 = sha256_file(h1_npz), sha256_file(h2_npz)
        r101, h1, r202, h2 = tw1h._four_receipts(w1h)
        h1["grid"] = [240, 240, 232]
        h1["dx_um"] = round(20.0 / 240.0, 5)
        h1["z_floor_box"] = h1["floor_plane_box"] = zf
        h1["z_floor_um"] = 0.5
        h1["z_at_target_box"] = 0.556
        h1["z_after_load_box"] = zt1
        h1["z_lid_load_target_um"] = round((zt1 - zf) * 20.0, 6)
        h1["trace"][1]["z_lid_um"] = round((0.556 - zf) * 20.0, 6)
        h1["trace"][-1]["z_lid_um"] = round((zt1 - zf) * 20.0, 6)
        h1["voxel_load"]["vox_grid"] = [240, 240, 127]
        h1["voxel_load"]["dx_um"] = round(20.0 / 240.0, 6)
        h1["state_npz_sha256"] = sha1
        h1["tau2_geom16"]["vox_nx"] = h1["tau2_geom16"]["vox_ny"] = 240
        h1["tau2_geom16"]["window_box"] = [zf, zt1]
        h1["tau2_geom16"]["w1h_provenance"] = {
            "input_npz": {"name": "h1_wrong_12c_grid.npz", "sha256": sha1, "bytes": h1_npz.stat().st_size, "sha256_after": sha1},
            "tools": {"wave1h_tool_sha256": sha256_file(SCRIPTS / "suyoung_3d_wave1h.py"), "wave1g_tool_sha256": w1h.WAVE1G_TOOL_SHA256_PIN, "producer_sha256": dict(w1h.WAVE1H_PRODUCER_SHA256)},
        }
        h2["z_floor_box"] = h2["floor_plane_box"] = zf
        h2["z_floor_um"] = 0.5
        h2["z_at_target_box"] = 0.556
        h2["z_after_load_box"] = zt2
        h2["z_lid_load_target_um"] = round((zt2 - zf) * 20.0, 6)
        h2["trace"][1]["z_lid_um"] = round((0.556 - zf) * 20.0, 6)
        h2["trace"][-1]["z_lid_um"] = round((zt2 - zf) * 20.0, 6)
        h2["voxel_load"]["vox_grid"] = [280, 280, 148]
        h2["state_npz_sha256"] = sha2
        h2["tau2_geom16"]["window_box"] = [zf, zt2]
        h2["tau2_geom16"]["w1h_provenance"] = {
            "input_npz": {"name": "h2_real_14c_grid.npz", "sha256": sha2, "bytes": h2_npz.stat().st_size, "sha256_after": sha2},
            "tools": {"wave1h_tool_sha256": sha256_file(SCRIPTS / "suyoung_3d_wave1h.py"), "wave1g_tool_sha256": w1h.WAVE1G_TOOL_SHA256_PIN, "producer_sha256": dict(w1h.WAVE1H_PRODUCER_SHA256)},
        }
        res_ce1 = run_eval(r101, h1, r202, h2, npz_h1=h1_npz, npz_h2=h2_npz, ram_preflight_override={"host_mem_avail_bytes": 400 * w1h.GIB})
        assert res_ce1["both_go"] is True and res_ce1["seeds"]["s101"]["window"]["arm_14c"]["nx"] == 240
        print(f"  CE1_P1_01_wrong_12c_grid_on_14c_arm: mech={res_ce1['mechanical_verdict']} trans={res_ce1['transport_verdict']} both_go={res_ce1['both_go']} h1_nx={res_ce1['seeds']['s101']['window']['arm_14c']['nx']}")

    # CE-2 (W1HPR-P1-02): 14c t16 wrong arm, rc=2, sha256_after!=sha256, stale/tampered tools sha256
    r101, h1, r202, h2 = tw1h._four_receipts(w1h)
    h1["tau2_geom16"]["arm"] = "TOTALLY_WRONG_ARM"
    h1["tau2_geom16"]["rc"] = 2
    h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256_after"] = "f" * 64
    h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["bytes"] = 999999
    h1["tau2_geom16"]["w1h_provenance"]["tools"] = {"wave1h_tool_sha256": "0" * 64, "wave1g_tool_sha256": "0" * 64, "producer_sha256": {}}
    res_ce2 = run_eval(r101, h1, r202, h2)
    assert res_ce2["both_go"] is True
    print(f"  CE2_P1_02_14c_bad_provenance_and_tools: mech={res_ce2['mechanical_verdict']} trans={res_ce2['transport_verdict']} both_go={res_ce2['both_go']}")

    # CE-3 (W1HPR-P1-02): 12c recomputed_t16 rc=2, bytes=1, sha256_after!=sha256, stale tools, c1r rel_tau2_raw=9.9e-7
    t16_g1 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{tw1h.G1}.json").read_text(encoding="utf-8"))
    rec_bad = copy.deepcopy(t16_g1)
    rec_bad["rc"] = 2
    rec_bad["w1h_test_only"] = False
    rec_bad["w1h_provenance"] = {
        "input_npz": {"name": "x.npz", "sha256": w1h.WAVE1H_REUSE_12C[tw1h.G1]["npz_sha256"], "bytes": 1, "sha256_after": "f" * 64},
        "tools": {"wave1h_tool_sha256": "0" * 64, "wave1g_tool_sha256": "0" * 64, "producer_sha256": {}},
    }
    rec_bad["c1r_roll"]["rel_tau2_raw"] = 9.9e-7
    b_ce3 = w1h.check_reuse_binding_w1h(t16_g1, rec_bad, arm_name=tw1h.G1)
    assert b_ce3["status"] == "OK"
    print(f"  CE3_P1_02_12c_recompute_bad_provenance_and_tools: status={b_ce3['status']} reasons={b_ce3['reasons']}")

    # CE-4 (W1HPR-P2-02): 12c recomputed_t16 EXACT_FULL_F64 vs sealed WITHIN_TOL_FULL_F64
    rec_exact = copy.deepcopy(t16_g1)
    rec_exact["w1h_test_only"] = False
    rec_exact["w1h_provenance"] = {"input_npz": {"sha256": w1h.WAVE1H_REUSE_12C[tw1h.G1]["npz_sha256"]}}
    rec_exact["c1r_roll"]["status"] = "EXACT_FULL_F64"
    rec_exact["c1r_roll"]["rel_tau2_raw"] = 0.0
    b_ce4 = w1h.check_reuse_binding_w1h(t16_g1, rec_exact, arm_name=tw1h.G1)
    assert b_ce4["status"] == "TECH_ERROR" and b_ce4["reasons"] == ["c1r_status_differs"]
    print(f"  CE4_P2_02_c1r_exact_vs_within_tol: status={b_ce4['status']} reasons={b_ce4['reasons']}")

    # CE-5, CE-6, CE-7 (W1HPR-P2-04)
    r101, h1, r202, h2 = tw1h._four_receipts(w1h)
    del h1["damp_load_dev_zeta"], h1["damp_unload_zeta"]
    h1.update({"mu_se_se": 0.99, "mu_am_am": 0.0, "d_am_um": 12.0, "d_se_um": 2.0, "e_se_gpa": 5.0, "arch": "cpu"})
    assert run_eval(r101, h1, r202, h2)["both_go"] is True
    r101, h1, r202, h2 = tw1h._four_receipts(w1h)
    assert h1["state_npz_sha256"] == h2["state_npz_sha256"] and run_eval(r101, h1, r202, h2)["both_go"] is True
    h1["tau2_geom16"]["r_gb"] = False
    assert w1h.check_own_window_w1h(h1, tag="h1") == [] and run_eval(r101, h1, r202, h2)["both_go"] is True
    print("  CE5_CE6_CE7_P2_04: missing_damp_wrong_phys=GO dup_h1_h2_npz_sha=GO rgb_bool_false=GO")

    # CE-8, CE-9 (W1HPR-P2-01)
    v_ce8 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(
        14, assigned_device_id="1",
        nvidia_smi_rows=[
            {"index": "0", "uuid": "GPU-OTHER", "total_mib": 24576, "free_mib": 15200},
            {"index": "1", "uuid": "GPU-MINE", "total_mib": 24576, "free_mib": 24135},
        ],
    )
    v_ce9 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(
        14, assigned_device_id="0",
        nvidia_smi_rows=[{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 24135}],
        gpu_mem_gb=float("inf"),
    )
    assert v_ce8["ok"] is True and v_ce8["row0_is_assigned"] is False and v_ce8["producer_init_cap_gb"] == 13.4
    assert v_ce9["ok"] is True and v_ce9["producer_init_cap_gb"] == 20.4
    print(f"  CE8_CE9_P2_01_vram: row0_busy_15200_ok={v_ce8['ok']}(cap={v_ce8['producer_init_cap_gb']},row0_assigned={v_ce8['row0_is_assigned']}) gpu_mem_inf_ok={v_ce9['ok']}(cap={v_ce9['producer_init_cap_gb']})")

    # CE-10, CE-11, CE-13 (W1HPR-P2-03)
    with tempfile.TemporaryDirectory(prefix="w1h_path_probe_") as td:
        tdp = Path(td)
        unr = tdp / "unreadable.json"
        unr.write_text("{}", encoding="utf-8")
        os.chmod(unr, 0o000)
        try:
            out_ev = tdp / "eval.json"
            argv = [sys.executable, str(SCRIPTS / "suyoung_3d_wave1h.py"), "EVAL_W1H", "--out", str(out_ev)]
            for s in ("101", "202"):
                argv += [f"--r{s}-receipt", str(unr), f"--r{s}-t16", str(unr), f"--r{s}-npz", str(unr), f"--r{s}-recomputed-t16", str(unr)]
            for h in ("h1", "h2"):
                argv += [f"--{h}-receipt", str(unr), f"--{h}-t16", str(unr), f"--{h}-npz", str(unr)]
            r_ev = subprocess.run(argv, capture_output=True, text=True)
            ev_txt = out_ev.read_text(encoding="utf-8")
            ce10_leaks = td in ev_txt
            assert r_ev.returncode == 2 and ce10_leaks
        finally:
            os.chmod(unr, 0o644)

        p14 = tdp / "tiny14.npz"
        tw1h._write_tiny_npz(p14, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
        orig_fn = w1g.run_tau2_geom16_from_npz_w1g
        def _del(*fa, **fkw):
            out = orig_fn(*fa, **fkw)
            p14.unlink()
            return out
        w1g.run_tau2_geom16_from_npz_w1g = _del
        ce11_exc = None
        try:
            w1h.run_tau2_geom16_from_npz_w1h(
                p14, arm_name=tw1h.H1, run_c1r=False,
                ram_preflight_override={"host_mem_avail_bytes": 400 * w1h.GIB},
                allow_unregistered_geometry=True,
            )
        except Exception as exc:
            ce11_exc = type(exc).__name__
        finally:
            w1g.run_tau2_geom16_from_npz_w1g = orig_fn
        assert ce11_exc == "FileNotFoundError"

        hyg_dir = tdp / "hyg"
        hyg_dir.mkdir()
        synth_leak = "/" + "home/" + "sample_user/work GPU-12345678-abcd-ef00\n"
        (hyg_dir / "slurm_123.out").write_text(synth_leak, encoding="utf-8")
        r_hyg = w1g.scan_archive_and_tree_hygiene(hyg_dir)
        assert r_hyg["status"] == "HYGIENE_OK" and r_hyg["n_violations"] == 0
    print(f"  CE10_CE11_CE13_P2_03: cli_eval_leaks_path={ce10_leaks} midrun_delete_uncaught={ce11_exc} dot_out_hygiene_status={r_hyg['status']}")

    # CE-14 (W1HPR-P2-05): VERIFY_REUSE CLI without --npz
    r_vr = subprocess.run(
        [
            sys.executable, str(SCRIPTS / "suyoung_3d_wave1h.py"), "VERIFY_REUSE",
            "--arm", tw1h.G1,
            "--receipt", str(STAGE1_DIR / "out_wave1g" / f"{tw1h.G1}.json"),
            "--t16", str(STAGE1_DIR / "post_stage1" / f"t16_{tw1h.G1}.json"),
        ],
        capture_output=True, text=True, check=True,
    )
    vr_obj = json.loads(r_vr.stdout)
    assert vr_obj["status"] == "OK" and "npz_checked" not in vr_obj
    print(f"  CE14_P2_05_verify_reuse_no_npz: rc={r_vr.returncode} status={vr_obj['status']} has_npz_checked={'npz_checked' in vr_obj}")

    # ------------------------------------------------------------------
    # [S5] Q7: Independent arithmetic for §2-2, §2-3, §3-2, §5
    # ------------------------------------------------------------------
    print("[S5] Q7_ARITHMETIC_AND_LADDER")
    w1f_t16 = {r["arm"]: r["tau2_geom16"]["tau2_geom16"] for r in json.loads((WAVE1F_DIR / "tau2_geom16_all8.json").read_text(encoding="utf-8"))["results"]}
    w1f_rec = {a: json.loads((WAVE1F_DIR / "return_402802" / "out" / f"{a}.json").read_text(encoding="utf-8"))
               for a in ("w1f_m3_mu25_v0025_6c_s101", "w1f_m3_mu25_v0025_8c_s101", "w1f_m3_mu25_v0025_10c_s101", "w1f_m3_mu25_v0025_8c_s202")}
    s1_rec = {a: json.loads((STAGE1_DIR / "out_wave1g" / f"{a}.json").read_text(encoding="utf-8"))
              for a in ("w1g_m3_mu25_v0025_12c_s101", "w1g_m3_mu25_v0025_10c_s202", "w1g_m3_mu25_v0025_12c_s202")}
    s1_t16 = {a: json.loads((STAGE1_DIR / "post_stage1" / f"t16_{a}.json").read_text(encoding="utf-8"))["tau2_geom16"]
              for a in ("w1g_m3_mu25_v0025_12c_s101", "w1g_m3_mu25_v0025_10c_s202", "w1g_m3_mu25_v0025_12c_s202")}

    def _v(arm):
        if arm in w1f_rec:
            r = w1f_rec[arm]
            return w1f_t16[arm], r["phi_deformed_j_load"], r["f_am_top_hold_end"]
        r = s1_rec[arm]
        return s1_t16[arm], r["phi_deformed_j_load"], r["f_am_top_hold_end"]

    ladder = [
        ("s101_6c_8c", "w1f_m3_mu25_v0025_6c_s101", "w1f_m3_mu25_v0025_8c_s101", (-2.1680, 25.513, +0.02252, +0.0893)),
        ("s101_8c_10c", "w1f_m3_mu25_v0025_8c_s101", "w1f_m3_mu25_v0025_10c_s101", (-0.7413, 11.711, +0.00809, +0.0282)),
        ("s101_10c_12c", "w1f_m3_mu25_v0025_10c_s101", "w1g_m3_mu25_v0025_12c_s101", (-0.4881, 8.734, +0.00781, +0.0183)),
        ("s202_8c_10c", "w1f_m3_mu25_v0025_8c_s202", "w1g_m3_mu25_v0025_10c_s202", (-0.3220, 6.746, +0.01188, +0.0217)),
        ("s202_10c_12c", "w1g_m3_mu25_v0025_10c_s202", "w1g_m3_mu25_v0025_12c_s202", (-0.5493, 12.339, +0.01080, -0.0018)),
    ]
    for lbl, a, b, exp in ladder:
        ta, pa, fa = _v(a)
        tb, pb, fb = _v(b)
        dt, rel, dp, df = round(tb - ta, 4), round(abs(tb - ta) / max(ta, tb) * 100.0, 3), round(pb - pa, 5), round(fb - fa, 4)
        assert (dt, rel, dp, df) == exp, f"Ladder mismatch {lbl}: {(dt, rel, dp, df)} != {exp}"
    print("  s5_ladder_5rows_20cells_exact=True")

    # §2-2 / §2-3 / §3-2 arithmetic
    p_run_s101 = math.log(s1_rec[tw1h.G1]["run_s"] / w1f_rec["w1f_m3_mu25_v0025_10c_s101"]["run_s"]) / math.log(12.0 / 10.0)
    p_run_s202 = math.log(s1_rec[tw1h.G3]["run_s"] / s1_rec["w1g_m3_mu25_v0025_10c_s202"]["run_s"]) / math.log(12.0 / 10.0)
    coarea_b = (14 * 560 * 560 * 300 + 10 * 560 * 560 * 299) * 8
    ram_lb_gib = (coarea_b + 69020179 * 56) / float(w1h.GIB)
    assert math.isclose(ram_lb_gib, 20.40, abs_tol=0.01)
    assert math.ceil((ram_lb_gib * 2.5) / 8.0) * 8 == 56
    assert round(min(18.0, round(min(24576 * 0.85, 20480 * 0.90) / 1024.0, 1)), 1) == 18.0
    assert round(min(18.0, round(min(24576 * 0.85, 10576 * 0.90) / 1024.0, 1)), 1) == 9.3
    wr1 = w1h.window_record_w1h(0.025, 0.5486419833252766, nx=240, lx_um=20.0)
    wr2 = w1h.window_record_w1h(0.025, 0.5283273305355739, nx=240, lx_um=20.0)
    fv1 = (wr1["fv_span_um"] / wr1["continuous_height_um"] - 1.0) * 100.0
    fv2 = (wr2["fv_span_um"] / wr2["continuous_height_um"] - 1.0) * 100.0
    assert wr1["nz_used"] == 126 and wr2["nz_used"] == 121
    assert round(fv1, 2) == -0.54 and round(fv2, 2) == -0.66
    assert round((-1.5 / 140.0) * 100.0, 2) == -1.07 and round((-0.5 / 150.0) * 100.0, 2) == -0.33
    print(f"  s2_s3_arith_ok p_run=({p_run_s101:.3f},{p_run_s202:.3f}) ram_lb_gib={ram_lb_gib:.4f}->56GiB fv_err_12c=({fv1:.2f}%,{fv2:.2f}%)")

    if args.include_heavy:
        print("[S6] HEAVY_12C_14C_16C_PRODUCER_SPEC")
        c = w1g.WAVE1G_COMMON_SPEC
        for cells, seed in ((12, 202), (14, 101), (14, 202), (16, 101)):
            st = bm.prepare_shifted_3way_initial_state(
                am_model=c["am_model"], lx_um=c["lx_um"], ly_um=c["ly_um"], lz_um=c["lz_um"],
                d_am_um=c["d_am_um"], d_se_um=c["d_se_um"], am_wt_frac=c["am_wt_frac"],
                n_am_target=c["n_am_target"], cells_per_d_se=cells,
                grid_origin_shift_dx=[0.0, 0.0, 0.0], seed=seed, dens_gen=c["dens_gen"],
            )
            clk = bm.compute_3way_physical_clock_schedule(
                am_model=c["am_model"], cells_per_d_se=cells, lx_um=c["lx_um"], d_se_um=c["d_se_um"],
                e_se_gpa=c["e_se_gpa"], nu_se=c["nu_se"], e_am_gpa=c["e_am_gpa"], nu_am=c["nu_am"],
                platen_mach=0.0025, hold_steps=c["hold_steps"], max_unload_steps=c["max_unload_steps"],
                clock_ref_cells_per_d_se=c["clock_ref_cells_per_d_se"], dens_gen=c["dens_gen"],
            )
            nx, ny, nz = int(st["nx"]), int(st["ny"]), int(st["nz"])
            tot_b = int(st["n_pts"]) * 26 * 4 + int(st["n_fields"]) * nx * ny * nz * 7 * 4
            print(
                f"  cells={cells} seed={seed} grid={[nx,ny,nz]} n_pts={st['n_pts']} "
                f"dt={clk['dt']:.6e} hold={clk['hold_steps_eff']} unload={clk['max_unload_steps_eff']} "
                f"vram_bytes={tot_b} ({tot_b/w1h.GIB:.4f} GiB) h_init={st['h_bed_init_um']}"
            )
            del st, clk
            gc.collect()

    print("VERIFY_W1H_PREREG_ALL_OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
