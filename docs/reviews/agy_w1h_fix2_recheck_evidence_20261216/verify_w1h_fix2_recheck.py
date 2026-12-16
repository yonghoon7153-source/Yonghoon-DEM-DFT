#!/usr/bin/env python3
"""Independent deterministic rebuttal verification for W1H-FIX2-RECHECK-1216.

Scope: narrow recheck of scripts/suyoung_3d_wave1h.py v0.3,
scripts/test_suyoung_3d_wave1h.py, and preregistration_draft.md section 8-A A-6.
Zero server connections, zero production GPU/CPU runs, zero edits to locked
producer / frozen Wave 1G / sealed Wave 1F/1G data.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import io
import json
import math
import os
import random
import re
import subprocess
import sys
import tarfile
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
EVID_README = REPO / "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v03_fix_evidence_20261216/README.md"
RAM_OK = {"host_mem_avail_bytes": 100 * w1h.GIB}

EXPECTED_SHA256 = {
    "scripts/suyoung_3d_wave1h.py": "800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352",
    "scripts/test_suyoung_3d_wave1h.py": "14aed867b74dc00b9a28ccdddcc5090ce381a3b298405b1592a52a839c862e91",
    "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
    "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def find_floats(obj: object, prefix: str = "") -> list[tuple[str, float]]:
    out: list[tuple[str, float]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out += find_floats(v, f"{prefix}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out += find_floats(v, f"{prefix}[{i}]")
    elif isinstance(obj, float):
        out.append((prefix, obj))
    return out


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


def build_clean_14c(
    base_rec: dict,
    base_t16: dict,
    *,
    arm_name: str,
    npz_sha: str,
    npz_bytes: int,
    run_id: str | None = "w1h3_verify_01",
    zf_full: float | None = None,
) -> dict:
    rec = copy.deepcopy(base_rec)
    t16 = copy.deepcopy(base_t16)
    zf = (7.0 * (1.0 / 280.0)) if zf_full is None else float(zf_full)
    za = float(rec["z_after_load_box"])
    nz_bed = w1h.bed_layers_w1h(zf, za, 280)
    live = w1h.live_tool_fingerprints_w1h()
    rec.update(
        name=arm_name,
        label=w1h.WAVE1H_LABEL,
        cells_per_d_se=14,
        grid=[280, 280, 269],
        dx_um=round(20.0 / 280.0, 5),
        floor_plane_k=7,
        floor_plane_box=round(zf, 6),
        z_floor_box=round(zf, 6),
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
            "tools": live,
            "tool_version": w1h.WAVE1H_TOOL_VERSION,
        },
    )
    if run_id is not None:
        t16["w1h_run"] = {"run_id": run_id, "wave1h_tool_sha256": live["wave1h_tool_sha256"]}
    t16["c1r_roll"]["arm"] = arm_name
    return w1h.assemble_eval_input_w1h(rec, t16)


def build_recompute_12c(base_t16: dict, arm_name: str, *, run_id: str | None = "w1h3_verify_01") -> dict:
    pin = w1h.WAVE1H_REUSE_12C[arm_name]
    live = w1h.live_tool_fingerprints_w1h()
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
            "tools": live,
            "tool_version": w1h.WAVE1H_TOOL_VERSION,
        },
    )
    if run_id is not None:
        t["w1h_run"] = {"run_id": run_id, "wave1h_tool_sha256": live["wave1h_tool_sha256"]}
    return t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--include-heavy", action="store_true", help="also run W1H_HEAVY=1 (54/54)")
    args = ap.parse_args()

    print("=== [S0] FINGERPRINTS, SELF-CHECK & OFFICIAL TEST SUITES ===")
    for rel, want in EXPECTED_SHA256.items():
        got = sha256_file(REPO / rel)
        assert got == want, f"sha256 mismatch on {rel}: {got} != {want}"
        print(f"  sha256 OK: {rel} ({got[:16]}...)")

    chk = w1h.run_self_check_w1h()
    assert chk["status"] == "CHECK_W1H_OK" and chk["tool_version"] == "v0.3" and chk["producer_pins_ok"] is True
    assert chk["plan_sha256"] == "d1e5f40b4cc972ba3aeffe16a095162dae2fe5e6b7a95814657bfacfe52b0591"
    print(f"  --check-w1h: {chk['status']} tool_version={chk['tool_version']} plan_sha256={chk['plan_sha256'][:16]}...")

    suites = [
        ("test_suyoung_3d_wave1h_fast", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1h.py")], {}),
        ("test_suyoung_3d_wave1g", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1g.py")], {}),
    ]
    if args.include_heavy:
        suites.append(("test_suyoung_3d_wave1h_heavy", [sys.executable, str(REPO / "scripts/test_suyoung_3d_wave1h.py")], {"W1H_HEAVY": "1"}))
    for label, cmd, extra_env in suites:
        env = dict(os.environ, **extra_env)
        p = subprocess.run(cmd, cwd=str(REPO), env=env, capture_output=True, text=True)
        assert p.returncode == 0, f"{label} failed rc={p.returncode}"
        summary_lines = [
            re.sub(r" in [0-9.]+s", "", ln)
            for ln in (p.stderr or p.stdout).splitlines()
            if ln.startswith(("Ran ", "OK"))
        ]
        print(f"  {label}: rc={p.returncode} | {' ; '.join(summary_lines)}")

    print("\n=== [S1] F1 PRECISION FUZZ, ALLOWLIST & Q4 REGISTERED GRID HEIGHT ===")
    rng = random.Random(20261216)
    for _ in range(25000):
        phi_raw = rng.uniform(0.01, 0.99)
        sig_raw = rng.uniform(1e-6, 0.99)
        row = {
            "se_percolating": True,
            "fv_converged": True,
            "phi_se_voxel": round(phi_raw, 5),
            "sigma_se_rel_fv": round(sig_raw, 6),
            "tau2_bulk_fv": round(phi_raw / sig_raw, 4),
        }
        assert w1h.row_storage_off_precision_w1h(row) == []
        assert w1h.row_storage_consistent_w1h(row) is True
    assert w1h.row_storage_off_precision_w1h({"se_percolating": True, "fv_converged": True, "phi_se_voxel": 0.25, "sigma_se_rel_fv": 0.05, "tau2_bulk_fv": 4.57620001}) == ["tau2_bulk_fv"]
    assert w1h.row_storage_off_precision_w1h({"se_percolating": True, "fv_converged": True, "phi_se_voxel": 0.25, "sigma_se_rel_fv": 0.05, "tau2_bulk_fv": 4.576200000000001}) == ["tau2_bulk_fv"]
    assert w1h.row_storage_off_precision_w1h({"se_percolating": True, "fv_converged": True, "phi_se_voxel": 1e-5, "sigma_se_rel_fv": 1e-6, "tau2_bulk_fv": 10.0}) == []
    print("  F1 fuzz (25,000 random round(raw, d)): 0 false refusals; 1-ULP off-precision rejected")

    assert len(w1h.WAVE1H_REASON_SCOPES) == 17 and len(w1h.WAVE1H_REASON_CODES) == 654
    real_g1 = json.loads((S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    real_g3 = json.loads((S1_DIR / "out_wave1g/w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))
    real_t16_g1 = json.loads((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s101.json").read_text(encoding="utf-8"))
    real_t16_g3 = json.loads((S1_DIR / "post_stage1/t16_w1g_m3_mu25_v0025_12c_s202.json").read_text(encoding="utf-8"))

    r_m = copy.deepcopy(real_g1)
    r_m.update(p_top_at_target_gpa=0.5, p_bot_at_target_gpa=0.5, p_top_hold_last25_gpa=0.5, p_bot_hold_last25_gpa=0.5,
               ke_am_over_wext_target=0.05, ke_se_over_wext_target=0.05, reached_target=False)
    m_raws, _ = w1g._check_arm_mechanical(r_m)
    p_raws, _ = w1g._pair_pressure_parity(real_g1, r_m, prefix="s101:")
    assert all("unlisted_reason" not in w1h.reason_code_w1h(f"s101_14c:{x}") for x in m_raws)
    assert all("unlisted_reason" not in w1h.reason_code_w1h(x) for x in p_raws)
    print(f"  Q2 allowlist: scopes={len(w1h.WAVE1H_REASON_SCOPES)} codes={len(w1h.WAVE1H_REASON_CODES)}; real w1g mech(7)+pair(6) unlisted=0")

    # Q4: exact nz formula margin from integer ceil boundary for all 4 arms
    nz_margins = {}
    for tag, cells, h_init in [
        ("12c_s101", 12, 18.020033),
        ("12c_s202", 12, 18.013147),
        ("14c_s101", 14, 18.014080),
        ("14c_s202", 14, 18.007195),
    ]:
        k_fl = cells // 2
        raw_val = k_fl + h_init * cells + 5.0
        nz_calc = max(int(round(18.0 * cells)) + 12, int(math.ceil(raw_val)) + 4)
        assert nz_calc == w1h.WAVE1H_REGISTERED_GRID_Z[cells]
        nz_margins[tag] = (nz_calc, round(raw_val - math.floor(raw_val), 3))
    print(f"  Q4 registered grid[2] margins from ceil boundary: {nz_margins}")

    print("\n=== [S2] CLOSURE OF PRIOR AGY FINDINGS (W1HFX-P2-01..04, P3-01, SELF-240) + F1/F2/F7 ===")
    r101 = w1h.assemble_eval_input_w1h(real_g1, real_t16_g1)
    r202 = w1h.assemble_eval_input_w1h(real_g3, real_t16_g3)
    run_id = "w1h3_verify_01"
    recomp_101 = build_recompute_12c(real_t16_g1, "w1g_m3_mu25_v0025_12c_s101", run_id=run_id)
    recomp_202 = build_recompute_12c(real_t16_g3, "w1g_m3_mu25_v0025_12c_s202", run_id=run_id)
    rb = {
        "w1g_m3_mu25_v0025_12c_s101": w1h.check_reuse_binding_w1h(real_t16_g1, recomp_101, arm_name="w1g_m3_mu25_v0025_12c_s101", run_id=run_id),
        "w1g_m3_mu25_v0025_12c_s202": w1h.check_reuse_binding_w1h(real_t16_g3, recomp_202, arm_name="w1g_m3_mu25_v0025_12c_s202", run_id=run_id),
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
        zf_real = 7.0 * (1.0 / 280.0)
        p_h1, p_h2 = tdp / "h1.npz", tdp / "h2.npz"
        sha1, sz1 = make_valid_npz(p_h1, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=14, seed=101, z_floor=zf_real, z_after=float(real_g1["z_after_load_box"]))
        sha2, sz2 = make_valid_npz(p_h2, arm_name="w1h_m3_mu25_v0025_14c_s202", cells=14, seed=202, z_floor=zf_real, z_after=float(real_g3["z_after_load_box"]))
        h1 = build_clean_14c(real_g1, real_t16_g1, arm_name="w1h_m3_mu25_v0025_14c_s101", npz_sha=sha1, npz_bytes=sz1, run_id=run_id, zf_full=zf_real)
        h2 = build_clean_14c(real_g3, real_t16_g3, arm_name="w1h_m3_mu25_v0025_14c_s202", npz_sha=sha2, npz_bytes=sz2, run_id=run_id, zf_full=zf_real)

        base = w1h.evaluate_w1h_refine_12c_14c(
            r101, h1, r202, h2, reuse_binding=rb, reuse_inputs=ri,
            npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK, run_id=run_id,
        )
        assert base["both_go"] is True and base["run_stamp_scope"] == "THIS_RUN" and base["numbers_withheld"] is False
        print(f"  Baseline clean 14c (exact zf=7/280 + run_id): {base['mechanical_verdict']}/{base['transport_verdict']} run_stamp_scope={base['run_stamp_scope']}")

        # W1HFX-P2-01 (F4): empty adopted_tools={} -> TECH_ERROR on EVAL and binding
        h1_e, h2_e = copy.deepcopy(h1), copy.deepcopy(h2)
        h1_e["tau2_geom16"]["w1h_provenance"]["tools"] = {}
        h2_e["tau2_geom16"]["w1h_provenance"]["tools"] = {}
        r_p201 = w1h.evaluate_w1h_refine_12c_14c(r101, h1_e, r202, h2_e, reuse_binding=rb, reuse_inputs=ri, adopted_tools={}, run_id=run_id)
        rc_e = copy.deepcopy(recomp_101)
        rc_e["w1h_provenance"]["tools"] = {}
        b_p201 = w1h.check_reuse_binding_w1h(real_t16_g1, rc_e, arm_name="w1g_m3_mu25_v0025_12c_s101", adopted_tools={}, run_id=run_id)
        assert r_p201["mechanical_verdict"] == "TECH_ERROR" and b_p201["status"] == "TECH_ERROR"
        print("  W1HFX-P2-01 (empty adopted_tools={}): CLOSED -> EVAL=TECH_ERROR, binding=TECH_ERROR")

        # W1HFX-P2-02 + SELF-240 (F3): TECH_ERROR withholds all comparison numbers, floats, CANARY; RUN_TAU2_16 tech_after strips tau2/offsets
        h1_c = copy.deepcopy(h1)
        h1_c["label"] = "CANARY_LABEL_98765"
        h1_c["phi_deformed_j_load"] = round(r101["phi_deformed_j_load"] + 0.06139, 5)
        h2_c = copy.deepcopy(h2)
        h2_c["phi_deformed_j_load"] = round(r202["phi_deformed_j_load"] + 0.02345, 5)
        sink_ev: dict = {}
        r_p202 = w1h.evaluate_w1h_refine_12c_14c(
            r101, h1_c, r202, h2_c, reuse_binding=rb, reuse_inputs=ri,
            input_errors={"CANARY_ROLE": ["CANARY_ERR_0.06139"]}, run_id=run_id, detail_sink=sink_ev,
        )
        pub_s = json.dumps(r_p202)
        assert r_p202["mechanical_verdict"] == "TECH_ERROR" and r_p202["numbers_withheld"] is True
        assert r_p202["seeds"]["s202"]["mechanical_verdict"] == "WITHHELD_ON_TECH_ERROR"
        assert "CANARY" not in pub_s and "0.06139" not in pub_s and "0.02345" not in pub_s and find_floats(r_p202) == []

        p_del = tdp / "del_v3.npz"
        sha_d, _ = make_valid_npz(p_del, arm_name="w1h_m3_mu25_v0025_14c_s101", cells=14, seed=101, z_floor=zf_real, z_after=0.55)
        def fake_del(p: Path, **kw):
            p.unlink()
            return {"rc": 0, "status": "OK", "arm": "w1h_m3_mu25_v0025_14c_s101", "tau2_geom16": 4.321,
                    "window_box": [zf_real, 0.55], "vox_nx": 280, "vox_ny": 280, "offsets": [{"tau2_bulk_fv": 4.321}]}
        sink_del: dict = {}
        with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=fake_del):
            r_del = w1h.run_tau2_geom16_from_npz_w1h(
                p_del, arm_name="w1h_m3_mu25_v0025_14c_s101", expect_npz_sha256=sha_d,
                ram_preflight_override=RAM_OK, run_id=run_id, require_run_id=True, detail_sink=sink_del,
            )
        assert r_del["status"] == "TECH_ERROR" and r_del["tau2_geom16"] is None and "offsets" not in r_del
        assert "4.321" not in json.dumps(r_del) and find_floats(r_del) == [] and sink_del.get("tau2_geom16") == 4.321
        print("  W1HFX-P2-02 + SELF-240 (F3 TECH_ERROR & tech_after withholding): CLOSED -> floats=0, CANARY=0, tau2=None")

        # W1HFX-P2-03 + F2: floor_plane_box=0.10 & shifted .npz window same-layers rejected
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
        r_p203 = w1h.evaluate_w1h_refine_12c_14c(r101, h1_fp, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                                 npz_h1=p_fp, npz_h2=p_h2, ram_preflight_override=RAM_OK, run_id=run_id)
        assert r_p203["mechanical_verdict"] == "TECH_ERROR" and "s101_14c:floor_plane_box_not_registered" in r_p203["tech_reasons"]

        # F2 window chain: same layer count, 1e-9 shift on w1h_window
        h1_wc = copy.deepcopy(h1)
        h1_wc["tau2_geom16"]["w1h_window"]["window_box"][1] += 1e-9
        r_wc = w1h.evaluate_w1h_refine_12c_14c(r101, h1_wc, r202, h2, reuse_binding=rb, reuse_inputs=ri,
                                               npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK, run_id=run_id)
        assert r_wc["mechanical_verdict"] == "TECH_ERROR" and "s101_14c:window_chain:w1h_window_not_t16_window" in r_wc["tech_reasons"]
        print("  W1HFX-P2-03 + F2 (floor_plane_box=0.10 & 1e-9 window_chain shift): CLOSED -> TECH_ERROR")

        # W1HFX-P2-04 (F5): .out CRLF/BOM + member CR/BOM + corrupt tgz no exception + tree kept
        hdir = tdp / "hyg"
        hdir.mkdir()
        (hdir / "crlf.out").write_bytes(b"ok\r\n")
        (hdir / "bom.out").write_bytes(b"\xef\xbb\xbfok\n")
        bad_tgz = tdp / "corrupt.tgz"
        bad_tgz.write_bytes(b"not a tar")
        res_h = w1h.scan_hygiene_w1h(hdir, tgz_path=bad_tgz)
        assert res_h["status"] == "HYGIENE_VIOLATION" and res_h["rc"] == 2
        for want_v in ("tree_cr:crlf.out", "tree_bom:bom.out", "tgz_unreadable:ReadError"):
            assert want_v in res_h["violations"], res_h["violations"]
        good_tgz = tdp / "mem_bad.tgz"
        with tarfile.open(good_tgz, "w:gz") as tf:
            for nm, raw in (("a.out", b"x\r\n"), ("b.err", b"\xef\xbb\xbfy\n")):
                ti = tarfile.TarInfo(nm)
                ti.size = len(raw)
                tf.addfile(ti, io.BytesIO(raw))
        res_hm = w1h.scan_hygiene_w1h(tgz_path=good_tgz)
        assert "member_cr:a.out" in res_hm["violations"] and "member_bom:b.err" in res_hm["violations"]
        print("  W1HFX-P2-04 (F5 .out/.err CR/BOM + corrupt tgz): CLOSED -> HYGIENE_VIOLATION (no exception)")

        # W1HFX-P3-01 (F6): grid[2]=1, missing load_target_nz_expected / tau_grid / bytes_after, bytes_after=True
        for lbl, mut in [
            ("grid_z_1", lambda d: d["grid"].__setitem__(2, 1)),
            ("missing_nz_exp", lambda d: d.pop("load_target_nz_expected")),
            ("missing_tau_grid", lambda d: d["voxel_load"].pop("tau_grid")),
            ("missing_bytes_after", lambda d: d["tau2_geom16"]["w1h_provenance"]["input_npz"].pop("bytes_after")),
            ("bool_bytes_after", lambda d: d["tau2_geom16"]["w1h_provenance"]["input_npz"].__setitem__("bytes_after", True)),
        ]:
            hm = copy.deepcopy(h1)
            mut(hm)
            rm = w1h.evaluate_w1h_refine_12c_14c(r101, hm, r202, h2, reuse_binding=rb, reuse_inputs=ri, run_id=run_id)
            assert rm["mechanical_verdict"] == "TECH_ERROR", f"F6 {lbl} leaked!"
        print("  W1HFX-P3-01 (F6 grid[2], load_target_nz_expected, tau_grid, bytes_after): CLOSED -> ALL TECH_ERROR")

        print("\n=== [S3] NEW v0.3 OBSERVATIONS (NON-BLOCKING P2/P3) ===")
        # W1HFX2-P2-01: Python API adopted_tools with stale valid-hex64 wave1h_tool_sha256='0'*64 (CLI safe via manifest)
        stale_adopted = {
            "wave1h_tool_sha256": "0" * 64,
            "wave1g_tool_sha256": w1h.WAVE1G_TOOL_SHA256_PIN,
            "producer_sha256": dict(w1h.WAVE1H_PRODUCER_SHA256),
        }
        h1_st, h2_st = copy.deepcopy(h1), copy.deepcopy(h2)
        for hx in (h1_st, h2_st):
            hx["tau2_geom16"]["w1h_provenance"]["tools"] = copy.deepcopy(stale_adopted)
            hx["tau2_geom16"]["w1h_run"]["wave1h_tool_sha256"] = "0" * 64
        rc1_st, rc2_st = copy.deepcopy(recomp_101), copy.deepcopy(recomp_202)
        for rcx in (rc1_st, rc2_st):
            rcx["w1h_provenance"]["tools"] = copy.deepcopy(stale_adopted)
            rcx["w1h_run"]["wave1h_tool_sha256"] = "0" * 64
        rb_st = {
            "w1g_m3_mu25_v0025_12c_s101": w1h.check_reuse_binding_w1h(real_t16_g1, rc1_st, arm_name="w1g_m3_mu25_v0025_12c_s101", adopted_tools=stale_adopted, run_id=run_id),
            "w1g_m3_mu25_v0025_12c_s202": w1h.check_reuse_binding_w1h(real_t16_g3, rc2_st, arm_name="w1g_m3_mu25_v0025_12c_s202", adopted_tools=stale_adopted, run_id=run_id),
        }
        r_st = w1h.evaluate_w1h_refine_12c_14c(
            r101, h1_st, r202, h2_st, reuse_binding=rb_st, reuse_inputs=ri,
            npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK, adopted_tools=stale_adopted, run_id=run_id,
        )
        assert r_st["both_go"] is True
        print("  W1HFX2-P2-01 (Python API stale-hex64 wave1h_tool_sha256='0'*64): REPRODUCED (EVAL=GO/GO; CLI safe via manifest)")

        # W1HFX2-P3-01: w1h_window['rule'] tampered to 'intersect' (endpoints still exact)
        h1_rule = copy.deepcopy(h1)
        h1_rule["tau2_geom16"]["w1h_window"]["rule"] = "intersect"
        r_rule = w1h.evaluate_w1h_refine_12c_14c(
            r101, h1_rule, r202, h2, reuse_binding=rb, reuse_inputs=ri,
            npz_h1=p_h1, npz_h2=p_h2, ram_preflight_override=RAM_OK, run_id=run_id,
        )
        assert r_rule["both_go"] is True
        print("  W1HFX2-P3-01 (w1h_window['rule']='intersect'): REPRODUCED (GO/GO; endpoints unchanged, non-blocking)")

        print("\n=== [S4] FULL CLI E2E (F7 RUN-ID, REFUSAL BESIDE, CONSOLE, DETAIL, §8-A A-6 DIFF) ===")
        live = w1h.live_tool_fingerprints_w1h()
        mf = tdp / "w1h_manifest_v03.sha256"
        mf.write_text("\n".join([
            f"{live['producer_sha256']['suyoung_3d_am_benchmark.py']}  scripts/suyoung_3d_am_benchmark.py",
            f"{live['producer_sha256']['suyoung_3d_stage4_dev.py']}  scripts/suyoung_3d_stage4_dev.py",
            f"{live['producer_sha256']['additives.py']}  scripts/additives.py",
            f"{live['wave1g_tool_sha256']}  scripts/suyoung_3d_wave1g.py",
            f"{live['wave1h_tool_sha256']}  scripts/suyoung_3d_wave1h.py",
            f"{w1h.WAVE1H_REUSE_12C['w1g_m3_mu25_v0025_12c_s101']['t16_sha256']}  t16_w1g_m3_mu25_v0025_12c_s101.json",
            f"{w1h.WAVE1H_REUSE_12C['w1g_m3_mu25_v0025_12c_s202']['t16_sha256']}  t16_w1g_m3_mu25_v0025_12c_s202.json",
        ]) + "\n", encoding="utf-8")

        # CLI RUN_TAU2_16 without --run-id -> REFUSED_RUN_STAMP + refused.json + refused.detail.json
        out_r14 = tdp / "t16_norun.json"
        p_norun = subprocess.run(
            [sys.executable, str(REPO / "scripts/suyoung_3d_wave1h.py"), "RUN_TAU2_16",
             "--npz", str(p_h1), "--arm", "w1h_m3_mu25_v0025_14c_s101",
             "--expect-npz-sha256", sha1, "--manifest", str(mf), "--out", str(out_r14)],
            capture_output=True, text=True,
        )
        d_norun = json.loads(p_norun.stdout)
        assert p_norun.returncode == 2 and d_norun["status"] == "REFUSED_RUN_STAMP" and d_norun["reason"] == "run_id_not_given"
        assert (tdp / "t16_norun.json.refused.json").is_file() and (tdp / "t16_norun.json.refused.detail.json").is_file()

        # Full CLI EVAL_W1H: FULL GO, HOLD console identical to GO, no-run-id TECH, refusal-beside TECH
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
            f_r1_rc.write_text(json.dumps(build_recompute_12c(real_t16_g1, "w1g_m3_mu25_v0025_12c_s101", run_id=run_id)), encoding="utf-8")
            f_r2_rc.write_text(json.dumps(build_recompute_12c(real_t16_g3, "w1g_m3_mu25_v0025_12c_s202", run_id=run_id)), encoding="utf-8")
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

            out_go, out_hold, out_norid, out_beside = tdp / "ev_go.json", tdp / "ev_hold.json", tdp / "ev_norid.json", tdp / "ev_beside.json"
            argv_go = [
                "EVAL_W1H",
                "--r101-receipt", str(f_r1_rec), "--r101-t16", str(f_r1_t16), "--r101-npz", str(p_r1), "--r101-recomputed-t16", str(f_r1_rc),
                "--r202-receipt", str(f_r2_rec), "--r202-t16", str(f_r2_t16), "--r202-npz", str(p_r2), "--r202-recomputed-t16", str(f_r2_rc),
                "--h1-receipt", str(f_h1_rec), "--h1-t16", str(f_h1_t16), "--h1-npz", str(p_h1),
                "--h2-receipt", str(f_h2_rec), "--h2-t16", str(f_h2_t16), "--h2-npz", str(p_h2),
                "--manifest", str(mf), "--run-id", run_id, "--out", str(out_go),
            ]
            b_go = io.StringIO()
            with mock.patch("sys.stdout", b_go):
                rc_go = w1h.main(argv_go)
            ev_go = json.loads(out_go.read_text(encoding="utf-8"))
            assert rc_go == 0 and ev_go["both_go"] is True and ev_go["check_scope"] == "FULL" and ev_go["run_stamp_scope"] == "THIS_RUN"
            assert (tdp / "ev_go.detail.json").is_file() and str(tdp) not in (tdp / "ev_go.detail.json").read_text(encoding="utf-8")
            assert not any(w in b_go.getvalue() for w in ("GO", "HOLD"))

            # SCIENTIFIC_HOLD console == GO console (rc=0, no verdict word!)
            h2_h = copy.deepcopy(h2_f)
            h2_h["phi_deformed_j_load"] = round(real_g3["phi_deformed_j_load"] + 0.02, 5)
            f_h2_h = tdp / "h2_hold.json"
            f_h2_h.write_text(json.dumps(h2_h), encoding="utf-8")
            argv_hold = [str(f_h2_h) if x == str(f_h2_rec) else (str(out_hold) if x == str(out_go) else x) for x in argv_go]
            b_hold = io.StringIO()
            with mock.patch("sys.stdout", b_hold):
                rc_hold = w1h.main(argv_hold)
            ev_hold = json.loads(out_hold.read_text(encoding="utf-8"))
            assert rc_hold == 0 and ev_hold["mechanical_verdict"] == "SCIENTIFIC_HOLD" and b_hold.getvalue() == b_go.getvalue()

            # Missing --run-id -> rc=2 TECH_ERROR
            argv_norid = [x for x in argv_go if x not in ("--run-id", run_id)]
            argv_norid[-1] = str(out_norid)
            with mock.patch("sys.stdout", io.StringIO()):
                rc_norid = w1h.main(argv_norid)
            ev_norid = json.loads(out_norid.read_text(encoding="utf-8"))
            assert rc_norid == 2 and "run_stamp:run_id_not_given" in ev_norid["tech_reasons"] and ev_norid["numbers_withheld"] is True

            # Refusal record lying beside h1_t16 -> rc=2 TECH_ERROR
            (tdp / "h1_t16.json.refused.json").write_text("{}", encoding="utf-8")
            argv_beside = [str(out_beside) if x == str(out_go) else x for x in argv_go]
            with mock.patch("sys.stdout", io.StringIO()):
                rc_beside = w1h.main(argv_beside)
            ev_beside = json.loads(out_beside.read_text(encoding="utf-8"))
            assert rc_beside == 2 and "s101_14c:refusal_record_beside_input" in ev_beside["tech_reasons"]
        print("  CLI E2E (RUN_TAU2_16 no-run-id, EVAL FULL GO / HOLD console match / no-run-id / refusal-beside): ALL PASS")

    # Registration §8-A A-6 diff check (0 deleted lines) + LF/BOM/Hygiene on target 4 files
    gd = subprocess.run(
        ["git", "diff", "ab735a2394df58dc0169d24860b2b9183f6e50c6", "5c14c273d606ed040047ab451c7d3336bd6ee376",
         "--", "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"],
        cwd=str(REPO), capture_output=True, text=True,
    )
    assert gd.returncode == 0
    del_lines = [ln for ln in gd.stdout.splitlines() if ln.startswith("-") and not ln.startswith("---")]
    add_lines = [ln for ln in gd.stdout.splitlines() if ln.startswith("+") and not ln.startswith("+++")]
    assert len(del_lines) == 0 and len(add_lines) == 8, f"diff counts: -{len(del_lines)} +{len(add_lines)}"
    prereg_txt = PREREG_PATH.read_text(encoding="utf-8")
    for token in ("**A-6.", "800eca66d93dac7647714bf0bf67044c26e901d236c222b6e11df73ebc926352", ".detail.json", "post_v03/"):
        assert token in prereg_txt
    print(f"  preregistration_draft.md diff (ab735a239..5c14c273d): deleted=0 added={len(add_lines)}, A-6 verified")

    for rel in (
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v03_fix_evidence_20261216/README.md",
    ):
        raw = (REPO / rel).read_bytes()
        txt = raw.decode("utf-8")
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
        assert w1g._FORBIDDEN_HYGIENE_RE.findall(txt) == [] and w1h._RAW_GPU_UUID_RE.findall(txt) == []
    print("  Target 4 files LF/BOM/Hygiene/Raw-UUID: 0 violations")
    print("\nVERIFY_W1H_FIX2_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
