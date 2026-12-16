#!/usr/bin/env python3
"""Independent deterministic rebuttal verification for W1H-FIX-RECHECK-1215.

Scope: narrow recheck of scripts/suyoung_3d_wave1h.py v0.2,
scripts/test_suyoung_3d_wave1h.py, and preregistration_draft.md section 8-A.
Zero server connections, zero production GPU/CPU runs, zero edits to locked
producer / frozen Wave 1G / sealed data.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402
import suyoung_3d_wave1h as w1h  # noqa: E402

S1_DIR = REPO / "docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"
PREREG_PATH = REPO / "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
RAM_OK = {"host_mem_avail_bytes": 100 * w1h.GIB}

EXPECTED_SHA256 = {
    "scripts/suyoung_3d_wave1h.py": "6da7bd138141117c24c1752ad7d36500244c0d981463a25d6e2b36236d0a852e",
    "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
    "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    "scripts/test_suyoung_3d_wave1h.py": "8d6c7839cf99ba733c1f41b706f82e0e3a69bceaa481c30deb55d45e568ed8ab",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def make_valid_npz(path: Path, *, arm_name: str, cells: int, seed: int, z_floor: float, z_after: float) -> tuple[str, int]:
    nx = ny = 20 * cells
    bm.save_benchmark_state_npz(
        path,
        se_pts_load=np.array([[0.5, 0.5, z_floor + 0.01]], dtype=np.float32),
        se_pts_ul=np.array([[0.5, 0.5, z_floor + 0.01]], dtype=np.float32),
        se_gids=np.array([0], dtype=np.int32),
        se_fids=np.array([0], dtype=np.int32),
        am_centers_load_box=np.array([[0.5, 0.5, z_floor + 0.05]], dtype=np.float32),
        am_centers_ul_box=np.array([[0.5, 0.5, z_floor + 0.05]], dtype=np.float32),
        am_radii_box=np.array([0.1], dtype=np.float32),
        z_floor_box=z_floor,
        z_after_load=z_after,
        z_bed_ul_um=(z_after - z_floor) * 20.0,
        dx=1.0 / nx,
        lx_um=20.0,
        ly_um=20.0,
        lz_um=18.0,
        nx=nx,
        ny=ny,
        pvol_se_box=1e-6,
        pvol_am_box=1e-6,
        am_pts_load=np.array([[0.5, 0.5, z_floor + 0.05]], dtype=np.float32),
        am_pts_ul=np.array([[0.5, 0.5, z_floor + 0.05]], dtype=np.float32),
        am_gids=np.array([0], dtype=np.int32),
        grid_origin_shift_dx=(0.0, 0.0, 0.0),
        pack_sha256=w1g.WAVE1G_SEED_PACK_SHA256[seed],
        seed=seed,
        am_model="full_mpm",
        arm_name=arm_name,
        mu_am_se=0.25,
        platen_mach=0.0025,
        cells_per_d_se=cells,
    )
    return w1g.sha256_file(path), int(path.stat().st_size)


def build_clean_14c(base_rec: dict, base_t16: dict, *, arm_name: str, npz_sha: str, npz_bytes: int) -> dict:
    rec = copy.deepcopy(base_rec)
    t16 = copy.deepcopy(base_t16)
    zf = 7.0 / 280.0
    za = float(rec["z_after_load_box"])
    nz_bed = w1h.bed_layers_w1h(zf, za, 280)
    rec.update(
        name=arm_name,
        label=w1h.WAVE1H_LABEL,
        cells_per_d_se=14,
        grid=[280, 280, 269],
        dx_um=round(20.0 / 280.0, 5),
        floor_plane_k=7,
        floor_plane_box=zf,
        z_floor_box=zf,
        z_floor_um=round(zf * 20.0, 5),
        load_target_nz_expected=nz_bed,
        state_npz_sha256=npz_sha,
        save_state_path=f"out_w1h/{arm_name}.npz",
    )
    rec["voxel_load"].update(
        vox_grid=[280, 280, nz_bed],
        tau_grid=[280, 280, nz_bed],
        dx_um=round(20.0 / 280.0, 6),
    )
    t16.update(
        arm=arm_name,
        vox_nx=280,
        vox_ny=280,
        window_box=[zf, za],
        w1h_test_only=False,
        w1h_tool_version=w1h.WAVE1H_TOOL_VERSION,
        w1h_window=w1h.window_record_w1h(zf, za, nx=280, lx_um=20.0),
        w1h_provenance={
            "input_npz": {
                "name": f"{arm_name}.npz",
                "sha256": npz_sha,
                "bytes": npz_bytes,
                "sha256_after": npz_sha,
                "bytes_after": npz_bytes,
            },
            "tools": w1h.live_tool_fingerprints_w1h(),
            "tool_version": w1h.WAVE1H_TOOL_VERSION,
        },
    )
    t16["c1r_roll"]["arm"] = arm_name
    return w1h.assemble_eval_input_w1h(rec, t16)


def build_recompute_12c(base_t16: dict, arm_name: str) -> dict:
    pin = w1h.WAVE1H_REUSE_12C[arm_name]
    t = copy.deepcopy(base_t16)
    t.update(
        w1h_test_only=False,
        w1h_tool_version=w1h.WAVE1H_TOOL_VERSION,
        w1h_provenance={
            "input_npz": {
                "name": f"{arm_name}.npz",
                "sha256": pin["npz_sha256"],
                "bytes": int(pin["npz_bytes"]),
                "sha256_after": pin["npz_sha256"],
                "bytes_after": int(pin["npz_bytes"]),
            },
            "tools": w1h.live_tool_fingerprints_w1h(),
            "tool_version": w1h.WAVE1H_TOOL_VERSION,
        },
    )
    return t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-heavy", action="store_true", help="also run W1H_HEAVY=1 (41/41)")
    args = ap.parse_args()

    print("=== [S0] FINGERPRINTS, SELF-CHECK & OFFICIAL TEST SUITES ===")
    for rel, want in EXPECTED_SHA256.items():
        got = sha256_file(REPO / rel)
        assert got == want, f"sha256 mismatch on {rel}: {got} != {want}"
        print(f"  sha256 OK: {rel} ({got[:16]}...)")

    chk = w1h.run_self_check_w1h()
    assert chk["status"] == "CHECK_W1H_OK" and chk["tool_version"] == "v0.2" and chk["producer_pins_ok"] is True
    print(f"  --check-w1h: {chk['status']} tool_version={chk['tool_version']} plan_sha256={chk['plan_sha256'][:16]}...")

    for label, cmd, extra_env in [
        ("test_suyoung_3d_wave1h_fast", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1h.py")], {}),
        ("test_suyoung_3d_wave1g", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1g.py")], {}),
    ] + ([("test_suyoung_3d_wave1h_heavy", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1h.py")], {"W1H_HEAVY": "1"})] if args.include_heavy else []):
        env = dict(os.environ, **extra_env)
        p = subprocess.run(cmd, cwd=str(REPO), env=env, capture_output=True, text=True)
        assert p.returncode == 0, f"{label} failed rc={p.returncode}"
        summary_lines = [
            re.sub(r" in [0-9.]+s", "", ln)
            for ln in (p.stderr or p.stdout).splitlines()
            if ln.startswith(("Ran ", "OK"))
        ]
        print(f"  {label}: rc={p.returncode} | {' ; '.join(summary_lines)}")

    print("\n=== [S1] REAL LOCKED-PRODUCER COMPATIBILITY (ZERO FALSE REFUSALS) ===")
    real_g1 = json.loads((S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    real_g2 = json.loads((S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_10c_s202.json").read_text(encoding="utf-8"))
    real_g3 = json.loads((S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))
    real_t16_g1 = json.loads((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    real_t16_g3 = json.loads((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))

    pair_g2_g3 = w1h.check_pair_common_w1h(real_g2, real_g3, tag="s202")
    assert pair_g2_g3 == [] and len(w1h.WAVE1H_PAIR_COMMON_KEYS) == 43
    print(f"  43 WAVE1H_PAIR_COMMON_KEYS on real G2(10c) vs G3(12c): errs={pair_g2_g3}")

    c = w1g.WAVE1G_COMMON_SPEC
    sv = w1g.WAVE1G_PINNED_SERVO
    clk12 = bm.compute_3way_physical_clock_schedule(
        am_model=c["am_model"], lx_um=c["lx_um"], d_se_um=c["d_se_um"], cells_per_d_se=12,
        e_se_gpa=c["e_se_gpa"], nu_se=c["nu_se"], e_am_gpa=c["e_am_gpa"], nu_am=c["nu_am"],
        platen_mach=0.0025, max_v_over_cs=0.05, hold_steps=200, max_unload_steps=32000,
        detach_frames=20, detach_extra_steps=60, substeps_per_frame=1,
        clock_ref_cells_per_d_se=6, dens_gen=c["dens_gen"],
    )
    clk14 = bm.compute_3way_physical_clock_schedule(
        am_model=c["am_model"], lx_um=c["lx_um"], d_se_um=c["d_se_um"], cells_per_d_se=14,
        e_se_gpa=c["e_se_gpa"], nu_se=c["nu_se"], e_am_gpa=c["e_am_gpa"], nu_am=c["nu_am"],
        platen_mach=0.0025, max_v_over_cs=0.05, hold_steps=200, max_unload_steps=32000,
        detach_frames=20, detach_extra_steps=60, substeps_per_frame=1,
        clock_ref_cells_per_d_se=6, dens_gen=c["dens_gen"],
    )
    assert clk12["v_wall"] == clk14["v_wall"] == real_g1["v_wall"]
    assert clk12["dt_clock_ref"] == clk14["dt_clock_ref"] == real_g1["dt_clock_ref"]
    bc14 = bm.make_bc_fix_meta(
        sv["floor_bc"], sv["lid_bc"], 7, 1.0 / 280.0, None, "linear",
        lid_control=sv["lid_control"], lid_slow_trigger_frac=sv["lid_slow_trigger_frac"],
        lid_slow_factor=sv["lid_slow_factor"], lid_servo_kp=sv["lid_servo_kp"],
    )
    for k in ("bc_fix_generation", "floor_bc", "lid_bc", "lid_control", "lid_slow_trigger_frac", "lid_slow_factor", "lid_servo_kp"):
        assert real_g1[k] == bc14[k]
    print("  14c locked-producer clock (v_wall, dt_clock_ref) + 7 bc_fix_meta keys == real G1: EXACT_MATCH")

    r101 = w1h.assemble_eval_input_w1h(real_g1, real_t16_g1)
    r202 = w1h.assemble_eval_input_w1h(real_g3, real_t16_g3)
    for tag, rec in (("real_G1", r101), ("real_G3", r202)):
        assert w1h.check_registered_grid_w1h(rec, cells=12, tag=tag) == []
        assert w1h.check_layers_w1h(rec, npz_meta=None, tag=tag) == []
        assert w1h.check_rows_storage_w1h(rec, tag=tag) == []
        assert w1h.check_registered_constants_w1h(rec, tag=tag) == []
        assert w1h.check_required_gate_fields_w1h(rec, tag=tag) == []
    print("  Real G1 & G3 pass all 5 v0.2 record checks (grid/layers/rows/constants/required): 0 errors")

    print("\n=== [S2] PRIOR AGY COUNTEREXAMPLES (CE-1..CE-14) CLOSURE CHECK ===")
    recomp_101 = build_recompute_12c(real_t16_g1, "w1g_m3_mu25_v0025_12c_s101")
    recomp_202 = build_recompute_12c(real_t16_g3, "w1g_m3_mu25_v0025_12c_s202")
    rb = {
        "w1g_m3_mu25_v0025_12c_s101": w1h.check_reuse_binding_w1h(real_t16_g1, recomp_101, arm_name="w1g_m3_mu25_v0025_12c_s101"),
        "w1g_m3_mu25_v0025_12c_s202": w1h.check_reuse_binding_w1h(real_t16_g3, recomp_202, arm_name="w1g_m3_mu25_v0025_12c_s202"),
    }
    ri = {
        "w1g_m3_mu25_v0025_12c_s101": w1h.verify_reuse_12c_inputs(
            "w1g_m3_mu25_v0025_12c_s101",
            receipt_path=S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s101.json",
            t16_path=S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json",
        ),
        "w1g_m3_mu25_v0025_12c_s202": w1h.verify_reuse_12c_inputs(
            "w1g_m3_mu25_v0025_12c_s202",
            receipt_path=S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s202.json",
            t16_path=S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json",
        ),
    }
    assert rb["w1g_m3_mu25_v0025_12c_s101"]["status"] == "OK" and rb["w1g_m3_mu25_v0025_12c_s202"]["status"] == "OK"
    assert ri["w1g_m3_mu25_v0025_12c_s101"] == [] and ri["w1g_m3_mu25_v0025_12c_s202"] == []

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        p_h1, p_h2 = tdp / "h1.npz", tdp / "h2.npz"
        sha1, sz1 = make_valid_npz(p_h1, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=14, seed=101,
                                   z_floor=7.0 / 280.0, z_after=float(real_g1["z_after_load_box"]))
        sha2, sz2 = make_valid_npz(p_h2, arm_name="w1h_m3_mu25_v0025_14c_s202", cells=14, seed=202,
                                   z_floor=7.0 / 280.0, z_after=float(real_g3["z_after_load_box"]))
        meta1, merr1 = w1h.read_npz_identity_w1h(p_h1)
        assert merr1 == [] and w1h.check_npz_identity_w1h(meta1, arm_name="w1h_m3_mu25_v0025_14c_s101") == []

        h1 = build_clean_14c(real_g1, real_t16_g1, arm_name="w1h_m3_mu25_v0025_14c_s101", npz_sha=sha1, npz_bytes=sz1)
        h2 = build_clean_14c(real_g3, real_t16_g3, arm_name="w1h_m3_mu25_v0025_14c_s202", npz_sha=sha2, npz_bytes=sz2)
        base = w1h.evaluate_w1h_refine_12c_14c(
            r101, h1, r202, h2, reuse_binding=rb, reuse_inputs=ri,
            npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK,
        )
        assert base["both_go"] is True and base["tech_reasons"] == []
        print(f"  Baseline clean 14c + real NPZ: {base['mechanical_verdict']}/{base['transport_verdict']} scope={base['check_scope']}")

        # CE-1 (W1HPR-P1-01): 240x240 grid + real 240x240 npz on 14c arm H1
        p_240 = tdp / "h1_240.npz"
        h1_c1 = copy.deepcopy(h1)
        zf, za = h1_c1["z_floor_box"], h1_c1["z_after_load_box"]
        sha_b, sz_b = make_valid_npz(p_240, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=12, seed=101, z_floor=zf, z_after=za)
        nz_b = w1h.bed_layers_w1h(zf, za, 240)
        h1_c1.update(grid=[240, 240, 232], dx_um=round(20.0 / 240.0, 5), load_target_nz_expected=nz_b, state_npz_sha256=sha_b)
        h1_c1["voxel_load"].update(vox_grid=[240, 240, nz_b], tau_grid=[240, 240, nz_b], dx_um=round(20.0 / 240.0, 6))
        h1_c1["tau2_geom16"].update(vox_nx=240, vox_ny=240, w1h_window=w1h.window_record_w1h(zf, za, nx=240, lx_um=20.0))
        h1_c1["tau2_geom16"]["w1h_provenance"]["input_npz"].update(sha256=sha_b, sha256_after=sha_b, bytes=sz_b, bytes_after=sz_b)
        r_c1 = w1h.evaluate_w1h_refine_12c_14c(r101, h1_c1, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                               npz_h1=p_240, npz_h2=p_h2, ram_preflight_override=RAM_OK)
        assert r_c1["mechanical_verdict"] == "TECH_ERROR" and r_c1["transport_verdict"] == "TECH_ERROR"
        print(f"  CE-1 (W1HPR-P1-01 12c grid on 14c arm): CLOSED -> {r_c1['mechanical_verdict']} ({len(r_c1['tech_reasons'])} reasons)")

        # CE-2 (W1HPR-P1-02): 9 provenance/tool/rc/arm mutations + pin mismatch
        for label, mut in [
            ("arm_wrong", lambda t: t.__setitem__("arm", "WRONG")),
            ("rc_2", lambda t: t.__setitem__("rc", 2)),
            ("sha_after_diff", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("sha256_after", "f" * 64)),
            ("bytes_0", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("bytes", 0)),
            ("bytes_file_diff", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("bytes", sz1 + 1)),
            ("bytes_after_diff", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("bytes_after", sz1 + 1)),
            ("stale_w1h", lambda t: t["w1h_provenance"]["tools"].__setitem__("wave1h_tool_sha256", "0" * 64)),
            ("stale_w1g", lambda t: t["w1h_provenance"]["tools"].__setitem__("wave1g_tool_sha256", "0" * 64)),
            ("stale_prod", lambda t: t["w1h_provenance"]["tools"]["producer_sha256"].__setitem__("additives.py", "0" * 64)),
        ]:
            hm = copy.deepcopy(h1)
            mut(hm["tau2_geom16"])
            rm = w1h.evaluate_w1h_refine_12c_14c(r101, hm, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                                 npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK)
            assert rm["mechanical_verdict"] == "TECH_ERROR", f"CE-2 {label} leaked"
        with mock.patch.object(w1h, "verify_pins_w1h", return_value=(False, {}, ["wave1g_tool_sha256_mismatch"])):
            rp1 = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=rb, reuse_inputs=ri)
            rp2 = w1h.run_tau2_geom16_from_npz_w1h(p_h1, arm_name="w1h_m3_mu25_v0025_14c_s101",
                                                   expect_npz_sha256=sha1, ram_preflight_override=RAM_OK)
            assert rp1["mechanical_verdict"] == "TECH_ERROR" and rp2["status"] == "REFUSED_PIN_MISMATCH"
        print("  CE-2 (W1HPR-P1-02 14c provenance 9x + pins in EVAL & RUN_TAU2_16): CLOSED -> ALL BLOCKED")

        # CE-3 (W1HPR-P1-02): 12c recompute provenance + forged C1R
        for label, mut in [
            ("rc_2", lambda t: t.__setitem__("rc", 2)),
            ("bytes_1", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("bytes", 1)),
            ("sha_after_diff", lambda t: t["w1h_provenance"]["input_npz"].__setitem__("sha256_after", "f" * 64)),
            ("stale_w1h", lambda t: t["w1h_provenance"]["tools"].__setitem__("wave1h_tool_sha256", "0" * 64)),
            ("forged_c1r_rel", lambda t: t["c1r_roll"].__setitem__("rel_tau2_raw", 1e-5)),
        ]:
            rcm = copy.deepcopy(recomp_101)
            mut(rcm)
            assert w1h.check_reuse_binding_w1h(real_t16_g1, rcm, arm_name="w1g_m3_mu25_v0025_12c_s101")["status"] == "TECH_ERROR"
        print("  CE-3 (W1HPR-P1-02 12c recompute provenance 5x): CLOSED -> ALL TECH_ERROR")

        # CE-4 (W1HPR-P2-02): C1R status class
        rc_ex = copy.deepcopy(recomp_101)
        rc_ex["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=0.0, abs_phi_raw=0.0)
        assert w1h.check_reuse_binding_w1h(real_t16_g1, rc_ex, arm_name="w1g_m3_mu25_v0025_12c_s101")["status"] == "OK"
        rc_ex_bad = copy.deepcopy(rc_ex)
        rc_ex_bad["c1r_roll"]["rel_tau2_raw"] = 1e-12
        assert w1h.check_reuse_binding_w1h(real_t16_g1, rc_ex_bad, arm_name="w1g_m3_mu25_v0025_12c_s101")["status"] == "TECH_ERROR"
        print("  CE-4 (W1HPR-P2-02 C1R class): CLOSED -> EXACT<->WITHIN_TOL=OK, invalid_EXACT=TECH_ERROR")

        # CE-5, CE-6, CE-7 (W1HPR-P2-04)
        for fn in [
            lambda d: d.pop("damp_load_dev_zeta"),
            lambda d: d.__setitem__("mu_se_se", 0.99),
            lambda d: d.__setitem__("mu_am_am", 0.99),
            lambda d: d.__setitem__("arch", "cpu"),
            lambda d: d["tau2_geom16"].__setitem__("r_gb", False),
            lambda d: d["tau2_geom16"].__setitem__("vox_nx", 280.0),
        ]:
            hm = copy.deepcopy(h1)
            fn(hm)
            assert w1h.evaluate_w1h_refine_12c_14c(r101, hm, r202, h2, reuse_binding=rb, reuse_inputs=ri)["mechanical_verdict"] == "TECH_ERROR"
        h2_dup = copy.deepcopy(h2)
        h2_dup["state_npz_sha256"] = sha1
        h2_dup["tau2_geom16"]["w1h_provenance"]["input_npz"].update(sha256=sha1, sha256_after=sha1)
        r_dup = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2_dup, reuse_binding=rb, reuse_inputs=ri)
        assert r_dup["mechanical_verdict"] == "TECH_ERROR" and "state_npz_sha256_not_distinct" in r_dup["tech_reasons"]
        print("  CE-5/6/7 (W1HPR-P2-04 constants/dup_sha/r_gb=False/float_nx): CORE CLOSED -> ALL TECH_ERROR")

        # CE-8, CE-9 (W1HPR-P2-01 intentionally kept unchanged per §8-A A-3)
        rows8 = [
            {"index": 0, "uuid": "GP" + "U-00000000-0000-0000-0000-000000000000", "total_mib": 24576, "free_mib": 15200},
            {"index": 1, "uuid": "GP" + "U-11111111-1111-1111-1111-111111111111", "total_mib": 24576, "free_mib": 24135},
        ]
        v8 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="1", nvidia_smi_rows=rows8)
        v9 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="1", nvidia_smi_rows=[rows8[1]], gpu_mem_gb=float("inf"))
        assert v8["ok"] is True and v8["producer_init_cap_gb"] == 13.4 and v9["ok"] is True and v9["producer_init_cap_gb"] == 20.4
        print("  CE-8/9 (W1HPR-P2-01 VRAM kept per §8-A A-3): KEPT_AS_KNOWN_LIMIT (cap=13.4/20.4)")

        # CE-10, CE-11, CE-13 (W1HPR-P2-03)
        out10 = tdp / "ce10.json"
        ns = mock.MagicMock(manifest=None, out=out10)
        with mock.patch.object(w1h, "live_tool_fingerprints_w1h", side_effect=PermissionError("denied /secret/path/x")):
            with mock.patch("sys.stdout", io.StringIO()):
                rc10 = w1h._cli_eval(ns)
        assert rc10 == 2 and "/secret/" not in out10.read_text(encoding="utf-8") and "unhandled_eval_exception:PermissionError" in out10.read_text(encoding="utf-8")

        p_del = tdp / "del.npz"
        sha_d, _ = make_valid_npz(p_del, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=14, seed=101, z_floor=7.0 / 280.0, z_after=0.55)
        def fake_del(p: Path, **kw):
            p.unlink()
            return {"rc": 0, "status": "OK", "arm": "w1h_m3_mu25_v0025_14c_s101", "tau2_geom16": 4.321,
                    "window_box": [0.025, 0.55], "vox_nx": 280, "vox_ny": 280, "offsets": [{"tau2_bulk_fv": 4.321}]}
        with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=fake_del):
            res_del = w1h.run_tau2_geom16_from_npz_w1h(p_del, arm_name="w1h_m3_mu25_v0025_14c_s101",
                                                      expect_npz_sha256=sha_d, ram_preflight_override=RAM_OK)
        assert res_del["rc"] == 2 and res_del["status"] == "TECH_ERROR" and res_del["reason"] == "input_npz_missing_after_run"

        hdir = tdp / "hyg"
        hdir.mkdir()
        (hdir / "job_uuid.out").write_bytes(("GP" + "U-12345678-1234-1234-1234-1234567890ab\n").encode("ascii"))
        (hdir / "job_path.out").write_bytes(("/" + "ho" + "me/example_user/run\n").encode("ascii"))
        hb = w1h.scan_hygiene_w1h(hdir)
        assert (
            hb["status"] == "HYGIENE_VIOLATION"
            and "tree_raw_gpu_uuid:job_uuid.out" in hb["violations"]
            and ("tree_content:job_path.out:/" + "ho" + "me/") in hb["violations"]
        )
        print("  CE-10/11/13 (W1HPR-P2-03 path/delete/hygiene .out+UUID): CORE CLOSED")

        # CE-14 (W1HPR-P2-05)
        p_vr = subprocess.run([sys.executable, str(REPO / "scripts/suyoung_3d_wave1h.py"), "VERIFY_REUSE",
                               "--arm", "w1g_m3_mu25_v0025_12c_s101",
                               "--receipt", str(S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s101.json"),
                               "--t16", str(S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json")],
                              capture_output=True, text=True)
        d_vr = json.loads(p_vr.stdout)
        assert p_vr.returncode == 0 and d_vr["status"] == "PARTIAL_OK_NPZ_NOT_CHECKED" and d_vr["npz_checked"] is False
        p_r14 = subprocess.run([sys.executable, str(REPO / "scripts/suyoung_3d_wave1h.py"), "RUN_TAU2_16",
                                "--npz", str(p_h1), "--arm", "w1h_m3_mu25_v0025_14c_s101", "--out", str(tdp / "noexp.json")],
                               capture_output=True, text=True)
        d_r14 = json.loads(p_r14.stdout)
        assert p_r14.returncode == 2 and d_r14["reason"] == "expected_npz_sha256_required_for_14c"
        print("  CE-14 (W1HPR-P2-05 partial label & 14c expect-sha): CLOSED")

        print("\n=== [S3] NEW v0.2 PROBES (NON-BLOCKING P2/P3 OBSERVATIONS) ===")
        # W1HFX-P2-01: Python API adopted_tools={} bypasses check_t16_provenance_w1h (CLI safe)
        h1_e, h2_e = copy.deepcopy(h1), copy.deepcopy(h2)
        h1_e["tau2_geom16"]["w1h_provenance"]["tools"] = {}
        h2_e["tau2_geom16"]["w1h_provenance"]["tools"] = {}
        r_n4 = w1h.evaluate_w1h_refine_12c_14c(r101, h1_e, r202, h2_e, reuse_binding=rb, reuse_inputs=ri, adopted_tools={})
        rc_e = copy.deepcopy(recomp_101)
        rc_e["w1h_provenance"]["tools"] = {}
        r_n4b = w1h.check_reuse_binding_w1h(real_t16_g1, rc_e, arm_name="w1g_m3_mu25_v0025_12c_s101", adopted_tools={})
        assert r_n4["both_go"] is True and r_n4b["status"] == "OK"
        print("  W1HFX-P2-01 (Python API adopted_tools={} bypass): REPRODUCED (EVAL=GO/GO, binding=OK; CLI safe)")

        # W1HFX-P2-02: SELF-240 + RUN_TAU2_16 tech_after retains tau2_geom16/offsets
        h1_h = copy.deepcopy(h1)
        h1_h["phi_deformed_j_load"] = round(r101["phi_deformed_j_load"] + 0.02, 5)
        r_s240 = w1h.evaluate_w1h_refine_12c_14c(r101, h1_h, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                                 input_errors={"manifest": ["manifest_not_given"]})
        assert r_s240["mechanical_verdict"] == "TECH_ERROR" and r_s240["seeds"]["s101"]["d_phi_deformed_j_load"] == 0.02
        assert res_del.get("tau2_geom16") == 4.321 and len(res_del.get("offsets", [])) == 1
        print("  W1HFX-P2-02 (SELF-240 + RUN_TAU2_16 tech_after value retention): REPRODUCED (TECH_ERROR retains d_phi=0.02 & tau2=4.321)")

        # W1HFX-P2-03: floor_plane_box shifted to 0.10 (!= k_exp/280 = 0.025)
        h1_fp = copy.deepcopy(h1)
        shift_z = 0.10 - h1_fp["z_floor_box"]
        nzf, nza, nzt = 0.10, round(h1_fp["z_after_load_box"] + shift_z, 6), round(h1_fp["z_at_target_box"] + shift_z, 6)
        nz_fp = w1h.bed_layers_w1h(nzf, nza, 280)
        h1_fp.update(floor_plane_box=nzf, z_floor_box=nzf, z_floor_um=round(nzf * 20.0, 5),
                     z_after_load_box=nza, z_at_target_box=nzt, z_lid_load_target_um=round((nza - nzf) * 20.0, 6),
                     load_target_nz_expected=nz_fp)
        h1_fp["voxel_load"]["vox_grid"][2] = nz_fp
        h1_fp["voxel_load"]["tau_grid"][2] = nz_fp
        h1_fp["tau2_geom16"].update(window_box=[nzf, nza], w1h_window=w1h.window_record_w1h(nzf, nza, nx=280, lx_um=20.0))
        p_fp = tdp / "h1_fp.npz"
        sha_fp, sz_fp = make_valid_npz(p_fp, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=14, seed=101, z_floor=nzf, z_after=nza)
        h1_fp["state_npz_sha256"] = sha_fp
        h1_fp["tau2_geom16"]["w1h_provenance"]["input_npz"].update(sha256=sha_fp, sha256_after=sha_fp, bytes=sz_fp, bytes_after=sz_fp)
        r_fp = w1h.evaluate_w1h_refine_12c_14c(r101, h1_fp, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                               npz_h1=p_fp, npz_h2=p_h2, ram_preflight_override=RAM_OK)
        assert r_fp["both_go"] is True
        print("  W1HFX-P2-03 (floor_plane_box=0.10 != 7/280=0.025): REPRODUCED (GO/GO; blocked in real producer L4087)")

        # W1HFX-P2-04: scan_hygiene_w1h .out CRLF/BOM ignored + corrupt tgz raises ReadError
        hdir2 = tdp / "hyg2"
        hdir2.mkdir()
        (hdir2 / "crlf.out").write_bytes(b"ok\r\n")
        (hdir2 / "bom.out").write_bytes(b"\xef\xbb\xbfok\n")
        assert w1h.scan_hygiene_w1h(hdir2)["status"] == "HYGIENE_OK"
        bad_tgz = tdp / "bad.tgz"
        bad_tgz.write_bytes(b"not a tar")
        raised_name = ""
        try:
            w1h.scan_hygiene_w1h(tgz_path=bad_tgz)
        except Exception as exc:
            raised_name = type(exc).__name__
        assert raised_name == "ReadError"
        print(f"  W1HFX-P2-04 (hygiene .out CR/BOM & corrupt tgz): REPRODUCED (.out CR/BOM=OK, corrupt tgz={raised_name})")

        # W1HFX-P3-01: grid[2]=1, optional load_target_nz_expected / tau_grid
        h1_g2 = copy.deepcopy(h1)
        h1_g2["grid"][2] = 1
        assert w1h.evaluate_w1h_refine_12c_14c(r101, h1_g2, r202, h2, reuse_binding=rb, reuse_inputs=ri)["both_go"] is True
        h1_opt = copy.deepcopy(h1)
        h1_opt.pop("load_target_nz_expected")
        h1_opt["voxel_load"].pop("tau_grid")
        assert w1h.check_layers_w1h(h1_opt, npz_meta=None, tag="s101_14c") == []
        print("  W1HFX-P3-01 (grid[2]=1 & optional layer/tau_grid fields): REPRODUCED (non-blocking)")

        print("\n=== [S4] CLI EVAL_W1H FULL GO / FAIL + WAVE 1G INVARIANTS + §8-A DIFF ===")
        # Wave 1G invariants
        h2_phi = copy.deepcopy(h2)
        h2_phi["phi_deformed_j_load"] = round(r202["phi_deformed_j_load"] + 0.01, 5)
        assert w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2_phi, reuse_binding=rb, reuse_inputs=ri)["mechanical_verdict"] == "SCIENTIFIC_HOLD"
        h1_np = copy.deepcopy(h1)
        h1_np["tau2_geom16"]["offsets"][3].update(se_percolating=False, fv_converged=True, tau2_bulk_fv=None, sigma_se_rel_fv=0.0)
        h1_np["tau2_geom16"].update(status="SCIENTIFIC_HOLD", n_percolating=15, tau2_geom16=None)
        r_np = w1h.evaluate_w1h_refine_12c_14c(r101, h1_np, r202, h2, reuse_binding=rb, reuse_inputs=ri)
        assert r_np["mechanical_verdict"] == "GO" and r_np["transport_verdict"] == "SCIENTIFIC_HOLD" and r_np["tech_reasons"] == []
        h1_neg = copy.deepcopy(h1)
        h1_neg["ke_am_over_wext_target"] = -0.001
        r_neg = w1h.evaluate_w1h_refine_12c_14c(r101, h1_neg, r202, h2, reuse_binding=rb, reuse_inputs=ri)
        assert r_neg["mechanical_verdict"] == "SCIENTIFIC_HOLD" and r_neg["transport_verdict"] == "GO"
        assert w1h.evaluate_w1h_refine_12c_14c(r101, h1_np, r202, h2_phi, reuse_binding=rb, reuse_inputs=ri,
                                               input_errors={"manifest": ["manifest_not_given"]})["mechanical_verdict"] == "TECH_ERROR"
        print("  Wave 1G invariants (strict <, non-perc HOLD, neg-KE HOLD, TECH>HOLD>GO): ALL PASS")

        # Full CLI EVAL_W1H with valid 7-line manifest
        live = w1h.live_tool_fingerprints_w1h()
        mf = tdp / "w1h_manifest.sha256"
        mf.write_text("\n".join([
            f"{live['producer_sha256']['suyoung_3d_am_benchmark.py']}  scripts/suyoung_3d_am_benchmark.py",
            f"{live['producer_sha256']['suyoung_3d_stage4_dev.py']}  scripts/suyoung_3d_stage4_dev.py",
            f"{live['producer_sha256']['additives.py']}  scripts/additives.py",
            f"{live['wave1g_tool_sha256']}  scripts/suyoung_3d_wave1g.py",
            f"{live['wave1h_tool_sha256']}  scripts/suyoung_3d_wave1h.py",
            f"{w1h.WAVE1H_REUSE_12C['w1g_m3_mu25_v0025_12c_s101']['t16_sha256']}  t16_w1g_m3_mu25_v0025_12c_s101.json",
            f"{w1h.WAVE1H_REUSE_12C['w1g_m3_mu25_v0025_12c_s202']['t16_sha256']}  t16_w1g_m3_mu25_v0025_12c_s202.json",
        ]) + "\n", encoding="utf-8")
        p_r1, p_r2 = tdp / "r101.npz", tdp / "r202.npz"
        s_r1, b_r1 = make_valid_npz(p_r1, arm_name="w1g_m3_mu25_v0025_12c_s101", cells=12, seed=101, z_floor=6.0 / 240.0, z_after=float(real_g1["z_after_load_box"]))
        s_r2, b_r2 = make_valid_npz(p_r2, arm_name="w1g_m3_mu25_v0025_12c_s202", cells=12, seed=202, z_floor=6.0 / 240.0, z_after=float(real_g3["z_after_load_box"]))
        g1_c, g3_c = copy.deepcopy(real_g1), copy.deepcopy(real_g3)
        g1_c["state_npz_sha256"], g3_c["state_npz_sha256"] = s_r1, s_r2
        f_r1_rec, f_r2_rec = tdp / "r101.json", tdp / "r202.json"
        f_r1_rec.write_text(json.dumps(g1_c), encoding="utf-8")
        f_r2_rec.write_text(json.dumps(g3_c), encoding="utf-8")
        f_r1_t16, f_r2_t16 = tdp / "r101_t16.json", tdp / "r202_t16.json"
        f_r1_t16.write_bytes((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json").read_bytes())
        f_r2_t16.write_bytes((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json").read_bytes())
        patched_pins = copy.deepcopy(w1h.WAVE1H_REUSE_12C)
        patched_pins["w1g_m3_mu25_v0025_12c_s101"].update(raw_receipt_sha256=w1g.sha256_file(f_r1_rec), npz_sha256=s_r1, npz_bytes=b_r1)
        patched_pins["w1g_m3_mu25_v0025_12c_s202"].update(raw_receipt_sha256=w1g.sha256_file(f_r2_rec), npz_sha256=s_r2, npz_bytes=b_r2)
        with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched_pins), \
             mock.patch.object(w1g, "probe_live_ram_budget", return_value=RAM_OK):
            f_r1_rc, f_r2_rc = tdp / "r101_rc.json", tdp / "r202_rc.json"
            f_r1_rc.write_text(json.dumps(build_recompute_12c(real_t16_g1, "w1g_m3_mu25_v0025_12c_s101")), encoding="utf-8")
            f_r2_rc.write_text(json.dumps(build_recompute_12c(real_t16_g3, "w1g_m3_mu25_v0025_12c_s202")), encoding="utf-8")
            h1_f, h2_f = copy.deepcopy(h1), copy.deepcopy(h2)
            h1_t, h2_t = h1_f.pop("tau2_geom16"), h2_f.pop("tau2_geom16")
            h1_t.pop("origin_parity", None)
            h2_t.pop("origin_parity", None)
            f_h1_rec, f_h2_rec = tdp / "h1.json", tdp / "h2.json"
            f_h1_t16, f_h2_t16 = tdp / "h1_t16.json", tdp / "h2_t16.json"
            f_h1_rec.write_text(json.dumps(h1_f), encoding="utf-8")
            f_h2_rec.write_text(json.dumps(h2_f), encoding="utf-8")
            f_h1_t16.write_text(json.dumps(h1_t), encoding="utf-8")
            f_h2_t16.write_text(json.dumps(h2_t), encoding="utf-8")
            out_ok, out_nomf, out_dup = tdp / "ev_ok.json", tdp / "ev_nomf.json", tdp / "ev_dup.json"
            argv_ok = [
                "EVAL_W1H",
                "--r101-receipt", str(f_r1_rec), "--r101-t16", str(f_r1_t16), "--r101-npz", str(p_r1), "--r101-recomputed-t16", str(f_r1_rc),
                "--r202-receipt", str(f_r2_rec), "--r202-t16", str(f_r2_t16), "--r202-npz", str(p_r2), "--r202-recomputed-t16", str(f_r2_rc),
                "--h1-receipt", str(f_h1_rec), "--h1-t16", str(f_h1_t16), "--h1-npz", str(p_h1),
                "--h2-receipt", str(f_h2_rec), "--h2-t16", str(f_h2_t16), "--h2-npz", str(p_h2),
                "--manifest", str(mf), "--out", str(out_ok),
            ]
            with mock.patch("sys.stdout", io.StringIO()):
                rc_ok = w1h.main(argv_ok)
            ev_ok = json.loads(out_ok.read_text(encoding="utf-8"))
            assert rc_ok == 0 and ev_ok["both_go"] is True and ev_ok["check_scope"] == "FULL" and all(ev_ok["npz_checked"].values())

            argv_nomf = [x for x in argv_ok if x not in ("--manifest", str(mf))]
            argv_nomf[-1] = str(out_nomf)
            with mock.patch("sys.stdout", io.StringIO()):
                rc_nomf = w1h.main(argv_nomf)
            assert rc_nomf == 2 and "manifest:manifest_not_given" in json.loads(out_nomf.read_text(encoding="utf-8"))["tech_reasons"]

            f_h1_dup = tdp / "h1_dup.json"
            f_h1_dup.write_text('{"phi_deformed_j_load": 0.99, ' + f_h1_rec.read_text(encoding="utf-8")[1:], encoding="utf-8")
            argv_dup = [str(f_h1_dup) if x == str(f_h1_rec) else (str(out_dup) if x == str(out_ok) else x) for x in argv_ok]
            with mock.patch("sys.stdout", io.StringIO()):
                rc_dup = w1h.main(argv_dup)
            assert rc_dup == 2 and "s101_14c:receipt:json_duplicate_key" in json.loads(out_dup.read_text(encoding="utf-8"))["tech_reasons"]
        print("  CLI EVAL_W1H E2E (FULL GO rc=0, no-manifest rc=2, dup-key rc=2): ALL PASS")

    # Registration §8-A diff check (0 deleted lines) + LF/BOM/Hygiene on all 3 targets
    gd = subprocess.run(
        ["git", "diff", "4d88d1f3bfe750a28e221ec531670638c8d70dd5", "ab735a2394df58dc0169d24860b2b9183f6e50c6",
         "--", "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    assert gd.returncode == 0
    del_lines = [ln for ln in gd.stdout.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    assert len(del_lines) == 0, f"preregistration_draft.md had deleted lines: {del_lines}"
    prereg_txt = PREREG_PATH.read_text(encoding="utf-8")
    for token in ("### 8-A.", "**A-1.", "**A-2.", "**A-3.", "**A-4.", "**A-5.", "post/old_v01/", "post_v02/"):
        assert token in prereg_txt, f"missing {token} in preregistration_draft.md"
    print(f"  preregistration_draft.md diff: deleted_lines=0, section 8-A A-1..A-5 verified")

    for rel in (
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
    ):
        raw = (REPO / rel).read_bytes()
        txt = raw.decode("utf-8")
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
        assert w1g._FORBIDDEN_HYGIENE_RE.findall(txt) == [] and w1h._RAW_GPU_UUID_RE.findall(txt) == []
    print("  Target 3 files LF/BOM/Hygiene/Raw-UUID: 0 violations")
    print("\nVERIFY_W1H_FIX_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
