#!/usr/bin/env python3
"""Deterministic independent verification for W1F-TOOLS3-1209 (R1-R5)."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_3d_am_benchmark as bm
import suyoung_3d_wave1f as w1f
import test_suyoung_3d_wave1f as tw


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def md5_file(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def main() -> None:
    print("=== 1. LOCKED ARTIFACT FINGERPRINTS (R5) ===")
    locked = [
        "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb_block.txt",
        "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/w1f_ibb.sh",
        "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/run_wave1f_ibb.sh",
        "scripts/make_suyoung_3d_wave1f_ibb_block.py",
        "docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md",
        "scripts/suyoung_3d_am_benchmark.py",
        "scripts/suyoung_3d_stage4_dev.py",
        "scripts/additives.py",
        "scripts/suyoung_3d_wave1f.py",
        "scripts/test_suyoung_3d_wave1f.py",
    ]
    for rel in locked:
        p = REPO / rel
        b = p.read_bytes()
        print(f"  {rel}: size={len(b)} md5={hashlib.md5(b).hexdigest()} sha256={hashlib.sha256(b).hexdigest()[:16]}")

    print("\n=== 2. ALL 4 UNIT TEST SUITES (-W default, 6 thread vars = 1) ===")
    env = os.environ.copy()
    for k in (
        "OMP_NUM_THREADS",
        "OPENBLAS_NUM_THREADS",
        "MKL_NUM_THREADS",
        "NUMEXPR_NUM_THREADS",
        "VECLIB_MAXIMUM_THREADS",
        "BLIS_NUM_THREADS",
    ):
        env[k] = "1"
    env["PYTHONPATH"] = str(REPO / "scripts")
    for tf_name in (
        "test_suyoung_3d_wave1f.py",
        "test_suyoung_3d_lid_servo_v2.py",
        "test_suyoung_3d_lid_ramp.py",
        "test_suyoung_3d_bc_fix.py",
    ):
        proc = subprocess.run(
            [sys.executable, "-W", "default", "-m", "unittest", "discover", "-s", str(REPO / "scripts"), "-p", tf_name],
            capture_output=True,
            text=True,
            env=env,
        )
        lines = (proc.stderr + "\n" + proc.stdout).splitlines()
        warns = [ln for ln in lines if "Warning" in ln]
        ran = [re.sub(r" in [0-9.]+s$", "", ln) for ln in lines if ln.startswith("Ran ")]
        status = [ln for ln in lines if ln.startswith("OK") or ln.startswith("FAILED")]
        print(f"  {tf_name}: rc={proc.returncode} warnings={len(warns)} ran={ran} status={status}")
        assert proc.returncode == 0 and len(warns) == 0

    print("\n=== 3. R1 PROBE: REAL PRODUCER NPZ -> compute_layer2_from_npz (UNSHIFTED & SHXY) ===")
    for tag, shift in (("unshifted", [0.0, 0.0, 0.0]), ("shxy_0125", [0.125, 0.125, 0.0])):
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
            grid_origin_shift_dx=shift,
            seed=101,
            dens_gen=w1f.WAVE1F_DENS_GEN,
        )
        am_pts_init = st["pts_all"][: st["n_pts_am"]]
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
            npz_p = Path(td) / f"{tag}.npz"
            rec_p = Path(td) / f"{tag}.json"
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
                grid_origin_shift_dx=shift,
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
            rec = {
                "am_model": "full_mpm",
                "d_am_um": 3.0,
                "d_se_um": 1.0,
                "n_am": 2,
                "cells_per_d_se": 4,
                "dens_gen": w1f.WAVE1F_DENS_GEN,
                "am_centers_init_um": np.round(st["pack"]["am_centers_um"], 5).tolist(),
            }
            rec_p.write_text(json.dumps(rec), encoding="utf-8")
            res = w1f.compute_layer2_from_npz(npz_p, rec_p)
            with contextlib.redirect_stdout(io.StringIO()):
                rc_cli = w1f.main(["COMPUTE_LAYER2", "--npz", str(npz_p), "--receipt", str(rec_p)])
            rec_bad = json.loads(json.dumps(rec))
            rec_bad["am_centers_init_um"][0][0] += 0.01
            rec_bad_p = Path(td) / f"{tag}_bad.json"
            rec_bad_p.write_text(json.dumps(rec_bad), encoding="utf-8")
            res_bad = w1f.compute_layer2_from_npz(npz_p, rec_bad_p)
            print(
                f"  R1_{tag}: rc={res['rc']} status={res['status']} C_end_0={res['C_end_0']:.6f} "
                f"C_seed_0={res['C_seed_0']:.6f} diff={abs(res['C_end_0'] - res['C_seed_0']):.2e} "
                f"cli_rc={rc_cli} tamper_rc={res_bad['rc']} tamper_status={res_bad['status']} tamper_reasons={res_bad['reasons']}"
            )

    print("\n=== 4. R2 PROBE: PERIODIC AM WRAP RASTERIZATION (1D X-WRAP & 2D CORNER-WRAP) ===")
    nx, ny, nz, dx = 20, 20, 10, 0.05
    vp1 = np.zeros((nx, ny, nz), dtype=np.int32)
    vp1[0, 10, 5] = vp1[18, 10, 5] = vp1[19, 10, 5] = vp1[10, 10, 5] = w1f.SID_AM_P
    pts1 = np.array([[0.025, 0.525, 0.275], [0.925, 0.525, 0.275], [0.525, 0.525, 0.275]], dtype=np.float64)
    gids1 = np.array([0, 0, 1], dtype=np.int32)
    g1_per = w1f._rasterize_am_gids_to_vox(pts1, gids1, vp1, z_floor_box=0.0, dx=dx, periodic_xy=True)
    g1_nop = w1f._rasterize_am_gids_to_vox(pts1, gids1, vp1, z_floor_box=0.0, dx=dx, periodic_xy=False)
    print(f"  R2_1D_xwrap (19,10,5): periodic_xy=True->{int(g1_per[19, 10, 5])} periodic_xy=False->{int(g1_nop[19, 10, 5])}")

    vp2 = np.zeros((nx, ny, nz), dtype=np.int32)
    vp2[0, 0, 5] = vp2[19, 19, 5] = vp2[19, 0, 5] = vp2[15, 4, 5] = w1f.SID_AM_P
    pts2 = np.array([[0.025, 0.025, 0.275], [0.975, 0.975, 0.275], [0.775, 0.225, 0.275]], dtype=np.float64)
    gids2 = np.array([0, 0, 1], dtype=np.int32)
    g2_per = w1f._rasterize_am_gids_to_vox(pts2, gids2, vp2, z_floor_box=0.0, dx=dx, periodic_xy=True)
    g2_nop = w1f._rasterize_am_gids_to_vox(pts2, gids2, vp2, z_floor_box=0.0, dx=dx, periodic_xy=False)
    print(f"  R2_2D_corner (19,0,5): periodic_xy=True->{int(g2_per[19, 0, 5])} periodic_xy=False->{int(g2_nop[19, 0, 5])}")

    print("\n=== 5. R3 PROBE: EVAL_W1F_QS ke_sliding_mixed_flag BOUNDARY SWEEP ===")
    a1 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)
    a2 = tw._make_real_schema_receipt("w1f_m3_mu25_v00125_8c_s101", phi_def=0.7820, f_am_hold=0.625, tau2_val=2.55)
    for tag, r_am, r_se in (
        ("ideal_4.0_4.0", 4.0, 4.0),
        ("boundary_3.0_3.0", 3.0, 3.0),
        ("below_am_2.999", 2.999, 4.0),
        ("below_se_2.999", 4.0, 2.999),
        ("slide_2.5_4.0", 2.5, 4.0),
    ):
        x2 = json.loads(json.dumps(a2))
        x2["ke_am_over_wext_target"] = float(a1["ke_am_over_wext_target"]) / r_am
        x2["ke_se_over_wext_target"] = float(a1["ke_se_over_wext_target"]) / r_se
        ev = w1f.evaluate_w1f_qs(a1, x2)
        p = ev["primary"]
        print(
            f"  R3_{tag:16s}: ratio_am={p['ke_am_reduction_ratio']:.4f} exp_am={p['ke_am_speed_exponent']:.4f} "
            f"ratio_se={p['ke_se_reduction_ratio']:.4f} flag={p['ke_sliding_mixed_flag']} mech={ev['mechanical_verdict']}"
        )

    print("\n=== 6. R4 PROBE: ROLE BINDING, ARM7 VALIDATION, C1R SPLIT & CLI FLOOR PENETRATION ===")
    a3 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_10c_s101", phi_def=0.7840, f_am_hold=0.630, tau2_val=2.60)
    a4 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_shxy", phi_def=0.7810, f_am_hold=0.622, tau2_val=2.52)
    a5 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s202", phi_def=0.7810, f_am_hold=0.622, tau2_val=2.52)
    a6 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_8c_s303", phi_def=0.7815, f_am_hold=0.623, tau2_val=2.53)
    a7 = tw._make_real_schema_receipt("w1f_m3_mu25_v0025_6c_s101", phi_def=0.7720, f_am_hold=0.605, tau2_val=2.30)
    a8 = tw._make_real_schema_receipt("w1f_m3_mu00_v0025_8c_s101", phi_def=0.7800, f_am_hold=0.620, tau2_val=2.50)

    a7_bad = json.loads(json.dumps(a7))
    a7_bad["label"] = "TAMPERED_LABEL"
    print("  R4_role_qs_a8:", w1f.evaluate_w1f_qs(a8, a2)["mechanical_verdict"], w1f.evaluate_w1f_qs(a8, a2)["tech_reasons"])
    print("  R4_role_gs_dup:", w1f.evaluate_w1f_grid_shift(a1, a1, a1)["mechanical_verdict"], w1f.evaluate_w1f_grid_shift(a1, a1, a1)["tech_reasons"])
    print("  R4_arm7_tamper:", w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_bad)["mechanical_verdict"], w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_bad)["tech_reasons"])
    print("  R4_role_seeds_a8:", w1f.evaluate_w1f_seeds(a8, a5, a6)["mechanical_verdict"], w1f.evaluate_w1f_seeds(a8, a5, a6)["tech_reasons"])

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        # Missing npz
        ev_miss = w1f.evaluate_w1f_qs(a1, a2, arm1_npz=tdp / "missing.npz")
        print("  R4_missing_npz:", ev_miss["mechanical_verdict"], ev_miss["tech_reasons"])
        # Valid npz
        npz_ok = tdp / "ok.npz"
        np.savez(npz_ok, z_after_load=np.array([float(a1["z_after_load_box"])]), se_pts_load=np.array([[0.1, 0.1, float(a1["z_floor_box"]) + 0.005]]))
        a1_ok = json.loads(json.dumps(a1))
        a1_ok["state_npz_sha256"] = sha256_file(npz_ok)
        ev_ok = w1f.evaluate_w1f_qs(a1_ok, a2, arm1_npz=npz_ok)
        print("  R4_valid_npz:", ev_ok["mechanical_verdict"], ev_ok["tech_reasons"])
        # SE floor penetration with matched sha256
        npz_se = tdp / "se_pen.npz"
        np.savez(npz_se, z_after_load=np.array([float(a1["z_after_load_box"])]), se_pts_load=np.array([[0.1, 0.1, float(a1["z_floor_box"]) - 0.02]]))
        a1_se = json.loads(json.dumps(a1))
        a1_se["state_npz_sha256"] = sha256_file(npz_se)
        ev_se = w1f.evaluate_w1f_qs(a1_se, a2, arm1_npz=npz_se)
        print("  R4_se_pen_matched_sha:", ev_se["mechanical_verdict"], ev_se["tech_reasons"])
        # AM-only floor penetration (P3-01 observation)
        npz_am = tdp / "am_pen.npz"
        np.savez(
            npz_am,
            z_after_load=np.array([float(a1["z_after_load_box"])]),
            se_pts_load=np.array([[0.1, 0.1, float(a1["z_floor_box"]) + 0.005]]),
            am_pts_load=np.array([[0.1, 0.1, float(a1["z_floor_box"]) - 0.05]]),
        )
        a1_am = json.loads(json.dumps(a1))
        a1_am["state_npz_sha256"] = sha256_file(npz_am)
        ev_am = w1f.evaluate_w1f_qs(a1_am, a2, arm1_npz=npz_am)
        print("  R4_am_only_pen_P3:", ev_am["mechanical_verdict"], ev_am["tech_reasons"])
        # arm7 & seeds floor penetration
        npz_a7 = tdp / "a7_pen.npz"
        np.savez(npz_a7, z_after_load=np.array([float(a7["z_after_load_box"])]), se_pts_load=np.array([[0.1, 0.1, float(a7["z_floor_box"]) - 0.02]]))
        a7_m = json.loads(json.dumps(a7))
        a7_m["state_npz_sha256"] = sha256_file(npz_a7)
        ev_gs = w1f.evaluate_w1f_grid_shift(a1, a3, a4, arm7_6c=a7_m, arm7_npz=npz_a7)
        print("  R4_arm7_se_pen:", ev_gs["mechanical_verdict"], ev_gs["tech_reasons"])

        npz_a5 = tdp / "a5_pen.npz"
        np.savez(npz_a5, z_after_load=np.array([float(a5["z_after_load_box"])]), se_pts_load=np.array([[0.1, 0.1, float(a5["z_floor_box"]) - 0.02]]))
        a5_m = json.loads(json.dumps(a5))
        a5_m["state_npz_sha256"] = sha256_file(npz_a5)
        ev_sd = w1f.evaluate_w1f_seeds(a1, a5_m, a6, arm_npzs=(None, npz_a5, None))
        print("  R4_s2_se_pen:", ev_sd["mechanical_verdict"], ev_sd["tech_reasons"])

        # C1R non-percolating vs fv_unconverged split
        st = bm.prepare_shifted_3way_initial_state(
            am_model="full_mpm", lx_um=10.0, ly_um=10.0, lz_um=10.0,
            d_am_um=3.0, d_se_um=1.0, am_wt_frac=0.80, n_am_target=2,
            cells_per_d_se=4, grid_origin_shift_dx=[0.0, 0.0, 0.0], seed=101,
            dens_gen=w1f.WAVE1F_DENS_GEN,
        )
        z_top = float(st["z_lid_init"])
        z_bed_um = (z_top - float(st["z_floor_box"])) * 10.0
        bc_meta = {"bc_fix_generation": w1f.WAVE1F_BC_GENERATION, "floor_bc": "k_floor", "lid_bc": "linear", "lid_ramp_cells": None, "floor_plane_k": int(round(float(st["z_floor_box"]) / float(st["dx"])))}
        npz_np = tdp / "np.npz"
        se_low = st["se_pts_box"].copy()
        se_low[:, 2] = float(st["z_floor_box"]) + 0.5 * float(st["dx"])
        bm.save_benchmark_state_npz(
            npz_np, se_pts_load=se_low, se_pts_ul=se_low, se_gids=st["se_gid_pts"], se_fids=st["se_fids_local"],
            am_centers_load_box=st["am_c_box_init"], am_centers_ul_box=st["am_c_box_init"], am_radii_box=st["am_r_box"],
            z_after_load=z_top, z_bed_ul_um=z_bed_um, z_bed_load_um=z_bed_um, z_floor_box=float(st["z_floor_box"]),
            dx=float(st["dx"]), lx_um=10.0, ly_um=10.0, lz_um=10.0, nx=int(st["nx"]), ny=int(st["ny"]),
            grid_origin_shift_dx=[0.0, 0.0, 0.0], seed=101, pack_sha256=str(st["pack"]["pack_sha256"]),
            pvol_se_box=float(st["pvol_se"]), pvol_am_box=float(st["pvol_am"]),
            am_pts_load=st["pts_all"][: st["n_pts_am"]], am_pts_ul=st["pts_all"][: st["n_pts_am"]], am_gids=st["am_gid_pts"],
            bc_fix_meta=bc_meta,
        )
        t2_np = w1f.run_tau2_geom16_from_npz(npz_np, run_c1r=True)
        print("  R4_c1r_nonperc:", t2_np["status"], t2_np["c1r_roll"])

        # Force percolating + fv_converged=False on C1R roll via monkeypatch
        orig_fn = bm.compute_voxel_metrics_and_tau2
        call_n = {"n": 0}
        def fake_unconv(*args, **kwargs):
            call_n["n"] += 1
            res = orig_fn(*args, **kwargs)
            res["se_percolating"] = True
            res["tau2_bulk_fv"] = 2.5
            res["fv_converged"] = (call_n["n"] != 17)
            return res
        bm.compute_voxel_metrics_and_tau2 = fake_unconv
        try:
            t2_uc = w1f.run_tau2_geom16_from_npz(npz_np, run_c1r=True)
        finally:
            bm.compute_voxel_metrics_and_tau2 = orig_fn
        print("  R4_c1r_unconv:", t2_uc["status"], t2_uc["c1r_roll"])

    print("\n=== 7. REQUEST DOC PLACEHOLDER CHECK (P3-02) ===")
    req_txt = (REPO / "docs/reviews/agy_w1f_tools3_request_20261209.md").read_text(encoding="utf-8")
    placeholders = re.findall(r"<<[^>]+>>", req_txt)
    print(f"  request_placeholders={placeholders}")


if __name__ == "__main__":
    main()
