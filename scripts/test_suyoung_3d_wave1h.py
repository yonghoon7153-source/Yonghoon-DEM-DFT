#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1H (12c <-> 14c refinement, two seeds) — draft v0.1.

Registration draft: docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md

Two kinds of tests:
  * Gap witnesses (class TestFrozenWave1GGapFor14c): they pass when the FROZEN Wave 1G tool behaves as
    observed and document why a new file was needed (the frozen tool is not edited):
      - 1G RAM workload for a 14c state = '12c_compacted' (32 GiB gate, weaker than the 14c lower bound)
      - 1G VRAM preflight refuses cells=14 ('unsupported_cells_per_d_se')
      - 1G receipt validation refuses any 14c arm name ('unregistered_arm_name')
      - 1G RUN_TAU2_16 output carries no input .npz fingerprint
  * Wave 1H requirements (all other classes), run against scripts/suyoung_3d_wave1h.py.

Heavy test (locked producer pre-Taichi path at the real 14c size, ~4.5 GB RAM, ~1 min) runs only with W1H_HEAVY=1.

v0.2 (two-window rebuttal W1H-PREREG-1215, tests written before the tool fix): classes TestV02* turn the
Codex (H-P101..H-P104, H-P201, H-P203) and agy (W1HPR-P1-01..03, P2-02..05) counterexamples into failing tests.
The shared fixture now writes the full grid-invariant receipt fields (real Wave 1G Stage 1 values), one state
fingerprint per arm (sha256 of the arm name) and the full v0.2 t16 provenance; test_11 feeds the same full
provenance to its positive binding control.  Every pre-v0.2 assertion is unchanged.
Honest record: after the tool fix a mutation run (each new check switched off once) left 8 checks without a test of
their own; sub-cases marked "mutation-test addition" were added then (stored tau2 below the phi / sigma interval,
1e999, the same wrong constant on both arms of a pair, a self-consistent wrong voxel_load grid, a state-file-only
layer mismatch, other-seed members in a distinct file, a valid non-percolating recompute C1R, bytes appended
during the run).
"""
from __future__ import annotations

import contextlib
import copy
import hashlib
import io
import json
import os
from pathlib import Path
import sys
import tarfile
import tempfile
import types
import unittest
from unittest import mock

import numpy as np

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402
import suyoung_3d_wave1g as w1g  # noqa: E402

GIB = 1024 ** 3
MIB = 1024 ** 2

H1 = "w1h_m3_mu25_v0025_14c_s101"
H2 = "w1h_m3_mu25_v0025_14c_s202"
G1 = "w1g_m3_mu25_v0025_12c_s101"
G3 = "w1g_m3_mu25_v0025_12c_s202"
STAGE1_DIR = REPO / "docs" / "data" / "suyoung_3d_wave1g_stage1_20261214" / "return_406783"

PACK = {
    101: "60db4631a7c5ad7dd25ceee275b4b3ae7f901d59349014d1583edbccf68bb23c",
    202: "99f8d3601eb82bd3646490025cf2d06a758e9712cca34eb153d7509fb842ce68",
}

#: Grid-invariant receipt fields with the real Wave 1G Stage 1 values (same locked producer, same packing per seed;
#: identical in the 10c s202 / 12c s202 / 12c s101 receipts of docs/data/suyoung_3d_wave1g_stage1_20261214).
FIXTURE_COMMON: dict = {
    "arch": "cuda",
    "d_am_um": 6.0,
    "d_se_um": 1.0,
    "am_wt_actual": 0.80001,
    "n_fields": 12,
    "k_am": 4,
    "k_se": 8,
    "e_se_gpa": 22.06,
    "nu_se": 0.36,
    "sigma_y_se_gpa": 0.3,
    "e_am_gpa": 140.0,
    "nu_am": 0.25,
    "rho_am_rel": 2.95732,
    "mu_se_se": 0.0,
    "mu_am_am": 0.25,
    "hertz_e_rest": None,
    "beta_pos": 0.15,
    "dt_clock_ref": 0.00027371870613762314,
    "dens_g_cm3": {"AM": 4.85, "SE": 1.64, "VGCF": 2.0, "SuperP": 1.9, "PTFE": 2.2, "SDCP": 1.3, "SWCNT": 1.35},
    "dens_carried_from_gen1": ["VGCF", "SuperP", "PTFE", "SDCP", "SWCNT"],
    "se_vol_frac_target": 0.425066,
    "se_vol_frac_realized": 0.425054,
}
PRODUCER_FILES = ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py")
RAM = {"host_mem_avail_bytes": 400 * GIB}


def _import_w1h():
    import suyoung_3d_wave1h as w1h  # noqa: PLC0415
    return w1h


def _sha(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _tool_fingerprints() -> dict:
    """Hashes of the code files the tool imports (computed here, independently of the tool API)."""
    return {
        "wave1h_tool_sha256": _sha(SCRIPTS / "suyoung_3d_wave1h.py"),
        "wave1g_tool_sha256": _sha(SCRIPTS / "suyoung_3d_wave1g.py"),
        "producer_sha256": {fn: _sha(SCRIPTS / fn) for fn in PRODUCER_FILES},
    }


def _full_provenance(name: str, sha: str, nbytes: int) -> dict:
    """The v0.2 RUN_TAU2_16 provenance block of a genuine run (input before/after hash, size, tool fingerprints)."""
    return {
        "input_npz": {"name": name, "sha256": sha, "bytes": int(nbytes), "sha256_after": sha},
        "tools": _tool_fingerprints(),
        "expect_npz_sha256_checked": True,
    }


def _write_tiny_npz(path: Path, *, nx: int, lx_um: float, z_floor: float, z_top: float) -> None:
    """Tiny SE slab state that percolates (same pattern as the frozen Wave 1G test 13)."""
    ny = nx
    dx = 1.0 / nx
    n_sub_z = int(round((z_top - z_floor) / (dx / 2.0)))
    xs, ys, zs = np.meshgrid(
        (np.arange(nx * 2) + 0.5) * (dx / 2.0),
        (np.arange(ny * 2) + 0.5) * (dx / 2.0),
        z_floor + (np.arange(n_sub_z) + 0.5) * (dx / 2.0),
        indexing="ij",
    )
    se_pts = np.column_stack([xs.ravel(), ys.ravel(), zs.ravel()])
    pvol = (dx / 2.0) ** 3
    np.savez(
        path,
        se_pts_load=se_pts,
        se_gids=np.zeros(len(se_pts), dtype=np.int64),
        am_centers_load_box=np.zeros((0, 3), dtype=np.float64),
        am_radii_box=np.zeros((0,), dtype=np.float64),
        am_pts_load=np.zeros((0, 3), dtype=np.float64),
        am_gids=np.zeros((0,), dtype=np.int64),
        z_floor_box=np.array([z_floor], dtype=np.float64),
        z_after_load=np.array([z_top], dtype=np.float64),
        lx_um=np.array([lx_um], dtype=np.float64),
        ly_um=np.array([lx_um], dtype=np.float64),
        lz_um=np.array([lx_um], dtype=np.float64),
        nx=np.array([nx], dtype=np.int32),
        ny=np.array([ny], dtype=np.int32),
        dx=np.array([dx], dtype=np.float64),
        pvol_se_box=np.array([pvol], dtype=np.float64),
        pvol_am_box=np.array([pvol], dtype=np.float64),
    )


def _flag_map(argv: list[str]) -> dict[str, tuple[str, ...]]:
    """'--flag v1 [v2 ...]' -> {flag: (v1, ...)} (handles the 3-value --grid-origin-shift)."""
    out: dict[str, list[str]] = {}
    cur = None
    for tok in argv[1:]:
        if tok.startswith("--"):
            cur = tok
            out[cur] = []
        elif cur is not None:
            out[cur].append(tok)
    return {k: tuple(v) for k, v in out.items()}


class _Cwd:
    """Run a block inside a fresh temporary working directory (the producer main writes --out relative to it)."""

    def __enter__(self):
        self._td = tempfile.TemporaryDirectory()
        self._old = os.getcwd()
        os.chdir(self._td.name)
        return Path(self._td.name)

    def __exit__(self, *exc):
        os.chdir(self._old)
        self._td.cleanup()
        return False


def _make_arm_receipt(
    arm_name: str,
    *,
    cells: int,
    seed: int,
    label: str,
    tau2_g16: float = 5.0,
    phi_def: float = 0.7486,
    f_am_he: float = 0.81,
    p_top_t: float = 0.30017,
    p_bot_t: float = 0.29953,
    p_top_h25: float = 0.2829,
    p_bot_h25: float = 0.30033,
    load_perc: bool = True,
    load_fv_conv: bool = True,
    state_npz_sha256: str | None = None,
    with_provenance: bool = False,
    npz_bytes: int = 1000000,
) -> dict:
    """Generic Wave 1G/1H receipt + attached tau2_geom16 block (own-window, origin parity, C1R).

    state_npz_sha256 defaults to sha256(arm name), so every arm has its own state fingerprint."""
    if state_npz_sha256 is None:
        state_npz_sha256 = hashlib.sha256(arm_name.encode("utf-8")).hexdigest()
    nx = 20 * cells
    dx = 1.0 / nx
    dx_um = 20.0 / nx
    k_floor = int(round(0.50 / dx_um))
    z_floor_box = float(k_floor) * dx
    z_at_target_box = 0.556
    nz_bed = int(round((0.555 - z_floor_box) / dx))
    z_after_load_box = z_floor_box + nz_bed * dx
    z_lid_at_target_um = (z_at_target_box - z_floor_box) * 20.0
    z_lid_hold_end_um = (z_after_load_box - z_floor_box) * 20.0
    v_wall = 0.015222440312762939
    tau2_single = round(tau2_g16, 4) if load_perc else None
    sigma_rel = round(0.3125 / tau2_g16, 6) if load_perc else 0.0
    offsets = [
        {
            "ox_dx": ox,
            "oy_dx": oy,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
        }
        for ox, oy in w1g.TAU2_16_OFFSETS
    ]
    ok = load_fv_conv and load_perc
    tau2_block = {
        "status": "OK" if ok else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
        "n_offsets": 16,
        "n_converged": 16 if load_fv_conv else 15,
        "n_percolating": 16 if load_perc else 0,
        "tau2_geom16": tau2_g16 if ok else None,
        "tau2_single": tau2_single,
        "offsets": offsets,
        "rc": 0,
        "arm": arm_name,
        "state": "load",
        "r_gb": 0.0,
        "vox_nx": nx,
        "vox_ny": nx,
        "window_box": [z_floor_box, z_after_load_box],
        "origin_parity": {
            "status": "OK" if ok else ("SCIENTIFIC_HOLD" if load_fv_conv else "TECH_ERROR"),
            "topology_parity": "MATCH_PERCOLATING" if ok else ("MATCH_NON_PERCOLATING" if load_fv_conv else "UNCONVERGED_OR_INVALID"),
            "abs_diff": 0.0 if ok else None,
        },
        "c1r_roll": {
            "arm": arm_name,
            "status": "EXACT_FULL_F64" if ok else ("SCIENTIFIC_HOLD_NON_PERCOLATING" if load_fv_conv else "TECH_ERROR"),
            "rel_tau2_raw": 0.0 if ok else None,
            "abs_phi_raw": 0.0 if load_fv_conv else None,
            "receipt_display_match": "EXACT_RECEIPT_4DP_5DP" if ok else None,
            "tol": 1e-6,
        },
    }
    if with_provenance:
        tau2_block["w1h_provenance"] = _full_provenance(f"{arm_name}.npz", state_npz_sha256, npz_bytes)
        tau2_block["w1h_test_only"] = False
    rec = {
        **copy.deepcopy(FIXTURE_COMMON),
        "name": arm_name,
        "status": "AM_3WAY_PASS",
        "label": label,
        "physics_result": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "dens_gen": "lab20261014",
        "am_model": "full_mpm",
        "box_um": [20.0, 20.0, 18.0],
        "cells_per_d_se": cells,
        "grid": [nx, nx, 20 * cells],
        "dx_um": round(dx_um, 6),
        "n_am": 16,
        "n_se": 2555,
        "seed": seed,
        "mu_am_se": 0.25,
        "platen_mach": 0.0025,
        "grid_origin_shift_dx": [0.0, 0.0, 0.0],
        "pack_sha256": PACK[seed],
        "state_npz_sha256": state_npz_sha256,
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
        "z_floor_um": round(z_floor_box * 20.0, 6),
        "z_at_target_box": z_at_target_box,
        "z_after_load_box": z_after_load_box,
        "z_lid_load_target_um": round(z_lid_hold_end_um, 6),
        "load_target_nz_expected": nz_bed,
        "target_gpa": 0.30,
        "damp_load_dev_zeta": 0.0,
        "damp_unload_zeta": 0.05,
        "v_wall": v_wall,
        "lid_v_slow": 0.25 * v_wall,
        "w_ext_load": 0.0153,
        "hold_servo_max_abs_v_over_vslow": 0.035,
        "reached_target": True,
        "detached": True,
        "detach_stabilization_complete": True,
        "nonfinite_count": 0,
        "recontact_after_detach": False,
        "recontact_event_count": 0,
        "verdict": {
            "real_load_reached": True,
            "u4_unload_clean": True,
            "finite_ok": True,
            "detach_ok": True,
            "stabilization_complete": True,
            "recontact_free": True,
            "u4_real_load_verified": True,
        },
        "p_top_at_target_gpa": p_top_t,
        "p_bot_at_target_gpa": p_bot_t,
        "p_top_hold_last25_gpa": p_top_h25,
        "p_bot_hold_last25_gpa": p_bot_h25,
        "ke_am_over_wext_target": 0.000249,
        "ke_se_over_wext_target": 0.00005,
        "phi_deformed_j_load": phi_def,
        "phi_at_target": phi_def + 0.003,
        "f_am_top_hold_end": f_am_he,
        "f_am_top_at_target": f_am_he - 0.002,
        "trace": [
            {"step": 1000, "phase": "load_target", "p_top_gpa": 0.10, "z_lid_um": z_lid_at_target_um + 1.0},
            {"step": 200000, "phase": "load_target", "p_top_gpa": p_top_t, "z_lid_um": z_lid_at_target_um},
            {"step": 200400, "phase": "hold_servo", "p_top_gpa": p_top_h25, "z_lid_um": z_lid_hold_end_um},
        ],
        "voxel_load": {
            "downsample_used": 1,
            "vox_grid": [nx, nx, nz_bed],
            "tau_grid": [nx, nx, nz_bed],
            "dx_um": round(dx_um, 6),
            "se_percolating": load_perc,
            "fv_converged": load_fv_conv,
            "se_grain_ids_valid": True,
            "tau2_bulk_fv": tau2_single,
            "sigma_se_rel_fv": sigma_rel,
            "phi_se_voxel": 0.31250,
            "contact_area_role": "diagnostic_only",
        },
        "voxel_unload": {"downsample_used": 1, "se_percolating": True, "fv_converged": True, "tau2_bulk_fv": 8.5},
        "tau2_geom16": tau2_block,
    }
    return rec


def _four_receipts(w1h, **over):
    """Valid (12c G1, 14c H1, 12c G3, 14c H2) eval inputs; 12c state shas = registered pins."""
    p = w1h.WAVE1H_REUSE_12C
    r101 = _make_arm_receipt(G1, cells=12, seed=101, label=w1g.WAVE1G_LABEL, tau2_g16=5.1000,
                             state_npz_sha256=p[G1]["npz_sha256"], phi_def=0.74861, f_am_he=0.8098)
    r202 = _make_arm_receipt(G3, cells=12, seed=202, label=w1g.WAVE1G_LABEL, tau2_g16=3.9024,
                             state_npz_sha256=p[G3]["npz_sha256"], phi_def=0.77861, f_am_he=0.5300)
    h1 = _make_arm_receipt(H1, cells=14, seed=101, label=w1h.WAVE1H_LABEL, tau2_g16=over.get("t_h1", 4.90),
                           phi_def=over.get("phi_h1", 0.7540), f_am_he=0.815, with_provenance=True)
    h2 = _make_arm_receipt(H2, cells=14, seed=202, label=w1h.WAVE1H_LABEL, tau2_g16=over.get("t_h2", 3.70),
                           phi_def=over.get("phi_h2", 0.7850), f_am_he=0.533, with_provenance=True)
    return r101, h1, r202, h2


class TestFrozenWave1GGapFor14c(unittest.TestCase):
    """Gap witnesses — frozen Wave 1G tool behaviour that makes a new Wave 1H file necessary (no edits)."""

    def test_g1_ram_workload_for_14c_is_12c_gate(self):
        self.assertEqual(w1g._select_ram_workload(14), "12c_compacted")
        self.assertEqual(w1g.WAVE1G_RAM_MIN_GIB["12c_compacted"], 32)
        chk = w1g.evaluate_cpu_ram_preflight("12c_compacted", host_mem_avail_bytes=40 * GIB)
        self.assertTrue(chk["ok"])  # 40 GiB passes the 1G gate although the 14c lower bound alone is ~20.4 GiB

    def test_g2_vram_preflight_refuses_cells_14(self):
        rows = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 24135}]
        res = w1g.evaluate_assigned_gpu_vram_preflight(14, assigned_device_id="0", nvidia_smi_rows=rows)
        self.assertFalse(res["ok"])
        self.assertIn("unsupported_cells_per_d_se", res["reason"])

    def test_g3_receipt_validation_refuses_14c_arm(self):
        rec = _make_arm_receipt(H1, cells=14, seed=101, label="x")
        errs = w1g.validate_w1g_arm_receipt(rec, expected_arm_name=H1)
        self.assertEqual(len(errs), 1)
        self.assertTrue(errs[0].startswith("unregistered_arm_name"))

    def test_g4_run_tau2_16_has_no_input_fingerprint(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tiny14.npz"
            _write_tiny_npz(p, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            res = w1g.run_tau2_geom16_from_npz_w1g(p, arm_name="tiny", run_c1r=False,
                                                   ram_preflight_override={"host_mem_avail_bytes": 64 * GIB})
            self.assertEqual(res["status"], "OK", res)
            flat = json.dumps(res)
            self.assertNotIn(_sha(p), flat)


class TestRegistryAndProducerCLI(unittest.TestCase):
    def test_01_arms_parse_by_locked_producer_and_differ_from_12c_only_in_cells(self):
        w1h = _import_w1h()
        self.assertEqual(sorted(w1h.WAVE1H_NEW_ARMS), sorted([H1, H2]))
        orig_run = bm.run_am_3way_benchmark
        captured: dict = {}

        def _fake_run(**kwargs):
            captured.clear()
            captured.update(kwargs)
            return {"verdict": {"u4_real_load_verified": True}, "trace": [],
                    "am_centers_init_um": [], "am_centers_load_um": [], "am_centers_unload_um": []}

        bm.run_am_3way_benchmark = _fake_run
        try:
            with _Cwd() as cwd:
                for name, g12 in ((H1, G1), (H2, G3)):
                    spec = w1h.WAVE1H_NEW_ARMS[name]
                    argv = w1h.build_arm_cli_args_w1h(name, out_dir=Path("out_w1h"))
                    self.assertEqual(bm.main(argv), 0)
                    self.assertTrue((cwd / "out_w1h" / f"{name}.json").is_file())
                    self.assertEqual(captured["cells_per_d_se"], 14)
                    self.assertEqual(captured["seed"], spec["seed"])
                    self.assertEqual(captured["max_load_steps"], 600000)
                    self.assertEqual(captured["gpu_mem_gb"], 18.0)
                    self.assertEqual(captured["label"], w1h.WAVE1H_LABEL)
                    self.assertEqual(str(captured["save_state_path"]), f"out_w1h/{name}.npz")
                    # Same physics as the reused 12c arm: only name/out/save-state/cells/label differ
                    a12 = w1g.build_arm_cli_args(g12, out_dir=Path("out_w1h"))
                    f14, f12 = _flag_map(argv), _flag_map(a12)
                    self.assertEqual(argv[0], a12[0])
                    self.assertEqual(len(argv), len(a12))
                    diff_flags = sorted(k for k in set(f14) | set(f12) if f14.get(k) != f12.get(k))
                    self.assertEqual(diff_flags, ["--cells", "--label", "--name", "--out", "--save-state"])
                    self.assertEqual(f14["--cells"], ("14",))
                    self.assertEqual(f12["--cells"], ("12",))
        finally:
            bm.run_am_3way_benchmark = orig_run

    def test_02_relative_out_dir_required_and_reuse_arm_refused(self):
        w1h = _import_w1h()
        with self.assertRaises(ValueError):
            w1h.build_arm_cli_args_w1h(H1, out_dir=Path("/abs/out"))
        with self.assertRaises(ValueError):
            w1h.build_arm_cli_args_w1h(G1, out_dir=Path("out_w1h"))
        with self.assertRaises(KeyError):
            w1h.build_arm_cli_args_w1h("w1h_m3_mu25_v0025_16c_s101", out_dir=Path("out_w1h"))
        argv = w1h.build_arm_cli_args_w1h(H2, out_dir=Path("out_w1h"))
        for tok in argv:
            self.assertFalse(tok.startswith("/"), tok)

    def test_03_self_check_pins_and_plan(self):
        w1h = _import_w1h()
        chk = w1h.run_self_check_w1h()
        self.assertEqual(chk["status"], "CHECK_W1H_OK", chk)
        self.assertEqual(chk["wave1g_tool_sha256"], "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a")
        self.assertEqual(w1h.WAVE1H_PRODUCER_SHA256, w1g.WAVE1G_PRODUCER_SHA256)
        self.assertFalse(chk["physics_result"])
        self.assertFalse(chk["z_alignment_tested"])
        self.assertEqual(chk["window_rule"], "own_window_each_arm")
        self.assertEqual(w1h.wave1h_plan_sha256(), w1h.wave1h_plan_sha256())
        plan = w1h.build_wave1h_plan()
        self.assertEqual(plan["thresholds"]["ref_rel_tau2"], "0.10")
        self.assertEqual(plan["thresholds"]["ref_d_phi"], "0.01")
        self.assertEqual(plan["thresholds"]["ref_d_f_am"], "0.05")


class TestRamAndVramPreflight(unittest.TestCase):
    def test_04_ram_workload_and_thresholds(self):
        w1h = _import_w1h()
        self.assertEqual(w1h.select_ram_workload_w1h(14), "14c_compacted")
        self.assertEqual(w1h.select_ram_workload_w1h(12), "12c_compacted")
        for bad in (10, 13, 16, 0):
            with self.assertRaises(ValueError):
                w1h.select_ram_workload_w1h(bad)
        self.assertEqual(w1h.WAVE1H_RAM_MIN_GIB["14c_compacted"], 56)
        self.assertEqual(w1h.WAVE1H_RAM_MIN_GIB["12c_compacted"], 32)
        ok = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                slurm_limit_bytes=96 * GIB, current_rss_bytes=1 * GIB)
        self.assertTrue(ok["ok"], ok)
        self.assertEqual(ok["required_gib"], 56)
        low = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                 slurm_limit_bytes=56 * GIB, current_rss_bytes=1)
        self.assertFalse(low["ok"])
        self.assertEqual(low["status"], "REFUSED_INSUFFICIENT_RAM")
        edge = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=56 * GIB)
        self.assertTrue(edge["ok"])
        edge2 = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=56 * GIB - 1)
        self.assertFalse(edge2["ok"])
        unread = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=None)
        self.assertFalse(unread["ok"])
        vm = w1h.evaluate_cpu_ram_preflight_w1h("14c_compacted", host_mem_avail_bytes=400 * GIB,
                                                rlimit_as_soft_bytes=100 * GIB, current_virtual_bytes=None)
        self.assertFalse(vm["ok"])
        unk = w1h.evaluate_cpu_ram_preflight_w1h("16c_compacted", host_mem_avail_bytes=400 * GIB)
        self.assertFalse(unk["ok"])

    def test_05_vram_preflight_14c(self):
        w1h = _import_w1h()
        idle = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 24135}]
        r = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="0", nvidia_smi_rows=idle)
        self.assertTrue(r["ok"], r)
        self.assertEqual(r["producer_init_cap_gb"], 18.0)
        self.assertEqual(r["required_mib"], 20480)
        self.assertAlmostEqual(r["field_floor_gib"], 13.285)
        self.assertTrue(r["row0_is_assigned"])
        low = [{"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 19000}]
        r2 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="0", nvidia_smi_rows=low)
        self.assertFalse(r2["ok"])
        # Two 14c lanes in one job: lane 1 sees row 0 busy with lane 0's 14c fields -> producer cap 9.3 GiB < 13.285
        two = [
            {"index": "0", "uuid": "GPU-A", "total_mib": 24576, "free_mib": 10576},
            {"index": "1", "uuid": "GPU-B", "total_mib": 24576, "free_mib": 24135},
        ]
        r3 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="1", nvidia_smi_rows=two)
        self.assertFalse(r3["ok"], r3)
        self.assertLess(r3["producer_init_cap_gb"], 13.285)
        self.assertFalse(r3["row0_is_assigned"])
        r4 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="7", nvidia_smi_rows=idle)
        self.assertFalse(r4["ok"])
        r5 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(12, assigned_device_id="0", nvidia_smi_rows=idle)
        self.assertFalse(r5["ok"])  # Wave 1H launches only 14c arms
        # GPU UUIDs never appear raw in the record (it goes into the return bundle): sha256 prefix only
        self.assertNotIn("GPU-A", json.dumps(r))
        self.assertEqual(r["assigned_uuid_sha12"], hashlib.sha256(b"GPU-A").hexdigest()[:12])
        r6 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="GPU-A", nvidia_smi_rows=idle)
        self.assertTrue(r6["ok"], r6)
        self.assertNotIn("GPU-A", json.dumps(r6))
        self.assertEqual(r6["assigned_device_id"], "uuid_sha12:" + hashlib.sha256(b"GPU-A").hexdigest()[:12])
        self.assertNotIn("GPU-B", json.dumps(r3))
        r7 = w1h.evaluate_assigned_gpu_vram_preflight_w1h(14, assigned_device_id="GPU-Z", nvidia_smi_rows=idle)
        self.assertFalse(r7["ok"])  # unknown device -> refused, and the UUID is not echoed raw
        self.assertNotIn("GPU-Z", json.dumps(r7))


class TestTau2WrapperCpuSmall(unittest.TestCase):
    def test_06_fingerprinted_tau2_16_same_numbers_as_frozen(self):
        w1h = _import_w1h()
        ram = {"host_mem_avail_bytes": 400 * GIB}
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tiny14.npz"
            _write_tiny_npz(p, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            res = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, run_c1r=True, ram_preflight_override=ram,
                                                   allow_unregistered_geometry=True)
            self.assertEqual(res["rc"], 0, res)
            self.assertEqual(res["status"], "OK", res)
            prov = res["w1h_provenance"]
            self.assertEqual(prov["input_npz"]["sha256"], _sha(p))
            self.assertEqual(prov["input_npz"]["bytes"], p.stat().st_size)
            self.assertEqual(prov["input_npz"]["name"], "tiny14.npz")
            self.assertEqual(prov["tools"]["wave1g_tool_sha256"], w1h.WAVE1G_TOOL_SHA256_PIN)
            self.assertEqual(prov["tools"]["producer_sha256"], w1g.WAVE1G_PRODUCER_SHA256)
            self.assertEqual(len(prov["tools"]["wave1h_tool_sha256"]), 64)
            self.assertIn("numpy", prov["env"])
            self.assertGreater(prov["ru_maxrss_kb_self"], 0)
            self.assertTrue(prov["utc_start"].endswith("Z") and prov["utc_end"].endswith("Z"))
            self.assertEqual(res["ram_preflight_w1h"]["workload"], "14c_compacted")
            win = res["w1h_window"]
            self.assertEqual(win["rule"], "own_window_each_arm")
            self.assertEqual(win["nz_used"], 14)
            self.assertAlmostEqual(win["h_over_dx_raw"], 14.0, places=9)
            self.assertAlmostEqual(win["rounding_residual_layers"], 0.0, places=9)
            self.assertNotIn(td, json.dumps(res))  # no absolute input path in the output
            self.assertTrue(res["w1h_test_only"])  # allow_unregistered_geometry marks the output as test-only
            base = w1g.run_tau2_geom16_from_npz_w1g(p, arm_name=H1, run_c1r=True, ram_preflight_override=ram)
            for k in ("status", "tau2_geom16", "offsets", "c1r_roll", "window_box", "vox_nx", "n_percolating"):
                self.assertEqual(res[k], base[k], k)

    def test_07_refusals_before_loading(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            p14 = Path(td) / "tiny14.npz"
            _write_tiny_npz(p14, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            r_ram = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 40 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_ram["rc"], 2)
            self.assertEqual(r_ram["status"], "REFUSED_INSUFFICIENT_RAM")
            r_sha = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, expect_npz_sha256="0" * 64,
                                                     ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_sha["rc"], 2)
            self.assertEqual(r_sha["status"], "REFUSED_INPUT_IDENTITY")
            p12 = Path(td) / "tiny12.npz"
            _write_tiny_npz(p12, nx=24, lx_um=2.0, z_floor=0.25, z_top=0.75)
            r_cells = w1h.run_tau2_geom16_from_npz_w1h(p12, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                       allow_unregistered_geometry=True)
            self.assertEqual(r_cells["rc"], 2)
            self.assertEqual(r_cells["status"], "REFUSED_INPUT_IDENTITY")
            r_arm = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name="w1g_m3_mu25_v0025_10c_s202",
                                                     ram_preflight_override={"host_mem_avail_bytes": 400 * GIB})
            self.assertEqual(r_arm["rc"], 2)
            # Without the test-only flag a tiny (2 um) box is refused: registered geometry is 20 x 20 um
            r_geo = w1h.run_tau2_geom16_from_npz_w1h(p14, arm_name=H1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB})
            self.assertEqual(r_geo["rc"], 2)
            self.assertEqual(r_geo["status"], "REFUSED_INPUT_IDENTITY")
            # 12c reuse arm: the npz sha must equal the registered pin (a tiny file never does)
            r_pin = w1h.run_tau2_geom16_from_npz_w1h(p12, arm_name=G1, ram_preflight_override={"host_mem_avail_bytes": 400 * GIB},
                                                     allow_unregistered_geometry=True)
            self.assertEqual(r_pin["rc"], 2)
            self.assertEqual(r_pin["status"], "REFUSED_INPUT_IDENTITY")

    def test_08_window_record_rounding(self):
        w1h = _import_w1h()
        # 12c s101 Stage 1 window (receipt grid 240): h/dx = 125.674 -> nz 126 (residual +0.326)
        rec = w1h.window_record_w1h(0.025, 0.5486419833252766, nx=240, lx_um=20.0)
        self.assertEqual(rec["nz_used"], 126)
        self.assertAlmostEqual(rec["h_over_dx_raw"], 125.674, places=3)
        self.assertAlmostEqual(rec["rounding_residual_layers"], 126 - rec["h_over_dx_raw"], places=12)
        self.assertAlmostEqual(rec["fv_span_um"], 125 * 20.0 / 240, places=12)
        rec2 = w1h.window_record_w1h(0.025, 0.5283273305355739, nx=240, lx_um=20.0)
        self.assertEqual(rec2["nz_used"], 121)


class TestReusePins(unittest.TestCase):
    def test_09_real_stage1_files_match_pins(self):
        w1h = _import_w1h()
        for arm in (G1, G3):
            pin = w1h.WAVE1H_REUSE_12C[arm]
            rec_p = STAGE1_DIR / "out_wave1g" / f"{arm}.json"
            t16_p = STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"
            self.assertEqual(_sha(rec_p), pin["repo_masked_receipt_sha256"])
            self.assertEqual(_sha(t16_p), pin["t16_sha256"])
            errs = w1h.verify_reuse_12c_inputs(arm, receipt_path=rec_p, t16_path=t16_p, npz_path=None)
            self.assertEqual(errs, [], errs)
            rec = json.loads(rec_p.read_text(encoding="utf-8"))
            self.assertEqual(rec["state_npz_sha256"], pin["npz_sha256"])
            t16 = json.loads(t16_p.read_text(encoding="utf-8"))
            self.assertEqual(t16["tau2_geom16"], pin["expected_tau2_geom16"])
            ev = w1h.assemble_eval_input_w1h(rec, t16)
            self.assertEqual(w1g.validate_w1g_arm_receipt(ev, expected_arm_name=arm), [])
            self.assertEqual(w1h.check_own_window_w1h(ev, tag=arm), [])

    def test_10_reuse_pin_tamper_refused(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            rec = json.loads((STAGE1_DIR / "out_wave1g" / f"{G1}.json").read_text(encoding="utf-8"))
            t16 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
            bad_rec = copy.deepcopy(rec)
            bad_rec["phi_deformed_j_load"] = 0.7
            rp = Path(td) / "r.json"
            rp.write_text(json.dumps(bad_rec), encoding="utf-8")
            tp = Path(td) / "t.json"
            tp.write_text(json.dumps(t16), encoding="utf-8")
            errs = w1h.verify_reuse_12c_inputs(G1, receipt_path=rp, t16_path=tp, npz_path=None)
            self.assertTrue(any("receipt_sha256_not_pinned" in e for e in errs), errs)
            self.assertTrue(any("t16_sha256_not_pinned" in e for e in errs), errs)
            npz = Path(td) / "x.npz"
            npz.write_bytes(b"not the pinned state")
            errs2 = w1h.verify_reuse_12c_inputs(G1, receipt_path=STAGE1_DIR / "out_wave1g" / f"{G1}.json",
                                                t16_path=STAGE1_DIR / "post_stage1" / f"t16_{G1}.json", npz_path=npz)
            self.assertTrue(any("npz" in e for e in errs2), errs2)
            self.assertTrue(w1h.verify_reuse_12c_inputs(H1, receipt_path=rp, t16_path=tp, npz_path=None))

    def test_11_reuse_binding_recompute(self):
        w1h = _import_w1h()
        t16 = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        rec = copy.deepcopy(t16)
        pin = w1h.WAVE1H_REUSE_12C[G1]
        # v0.2: the positive control carries the full provenance a genuine recompute writes (assertions unchanged)
        rec["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        rec["w1h_test_only"] = False
        no_flag = copy.deepcopy(rec)
        del no_flag["w1h_test_only"]  # e.g. a frozen-1G recompute with provenance pasted in
        self.assertEqual(w1h.check_reuse_binding_w1h(t16, no_flag, arm_name=G1)["status"], "TECH_ERROR")
        ok = w1h.check_reuse_binding_w1h(t16, rec, arm_name=G1)
        self.assertEqual(ok["status"], "OK", ok)
        bad = copy.deepcopy(rec)
        bad["offsets"][5]["tau2_bulk_fv"] = round(bad["offsets"][5]["tau2_bulk_fv"] + 0.0001, 4)
        r = w1h.check_reuse_binding_w1h(t16, bad, arm_name=G1)
        self.assertEqual(r["status"], "TECH_ERROR")
        wrong_in = copy.deepcopy(rec)
        wrong_in["w1h_provenance"]["input_npz"]["sha256"] = "b" * 64
        r2 = w1h.check_reuse_binding_w1h(t16, wrong_in, arm_name=G1)
        self.assertEqual(r2["status"], "TECH_ERROR")
        r3 = w1h.check_reuse_binding_w1h(t16, None, arm_name=G1)
        self.assertEqual(r3["status"], "TECH_ERROR")
        t_only = copy.deepcopy(rec)
        t_only["w1h_test_only"] = True
        self.assertEqual(w1h.check_reuse_binding_w1h(t16, t_only, arm_name=G1)["status"], "TECH_ERROR")


class TestEvaluator(unittest.TestCase):
    def _eval(self, w1h, r101, h1, r202, h2, binding_ok=True, reuse_inputs=None):
        b = {G1: {"status": "OK" if binding_ok else "TECH_ERROR"}, G3: {"status": "OK"}}
        ri = reuse_inputs if reuse_inputs is not None else {G1: [], G3: []}
        return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs=ri)

    def test_12_go_go_and_seed_matrix(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        res = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res["tech_reasons"], [], res["tech_reasons"])
        self.assertEqual(res["mechanical_verdict"], "GO", res["mech_reasons"])
        self.assertEqual(res["transport_verdict"], "GO", res["transport_reasons"])
        self.assertEqual(res["gate"], "EVAL_W1H_REFINE_12C_14C")
        self.assertEqual(res["label"], w1h.WAVE1H_LABEL)
        self.assertFalse(res["physics_result"])
        self.assertFalse(res["auto_extend_16c"])
        # s202 transport >= 10 % -> overall SCIENTIFIC_HOLD (no averaging)
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)  # 3.9024 -> 3.5 : 10.31 %
        res2 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res2["transport_verdict"], "SCIENTIFIC_HOLD")
        self.assertEqual(res2["seeds"]["s101"]["transport_verdict"], "GO")
        # s202 mechanical d_phi >= 0.01 -> mechanical HOLD
        r101, h1, r202, h2 = _four_receipts(w1h, phi_h2=0.7887)
        res3 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res3["mechanical_verdict"], "SCIENTIFIC_HOLD")

    def test_13_exact_10pct_boundary_strict(self):
        w1h = _import_w1h()
        # 12c tau2 5.1000 -> exactly 10 % below = 4.59 (|5.1 - 4.59| / 5.1 = 0.10 exactly) must HOLD (strict '<')
        r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.59)
        res = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res["seeds"]["s101"]["transport_verdict"], "SCIENTIFIC_HOLD")
        r101, h1, r202, h2 = _four_receipts(w1h, t_h1=4.5901)
        res2 = self._eval(w1h, r101, h1, r202, h2)
        self.assertEqual(res2["seeds"]["s101"]["transport_verdict"], "GO")

    def test_14_tech_precedence_and_identity_checks(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        bad = copy.deepcopy(h1)
        del bad["tau2_geom16"]["c1r_roll"]
        self.assertEqual(self._eval(w1h, r101, bad, r202, h2)["transport_verdict"], "TECH_ERROR")
        wrong_label = copy.deepcopy(h2)
        wrong_label["label"] = w1g.WAVE1G_LABEL
        self.assertEqual(self._eval(w1h, r101, h1, r202, wrong_label)["mechanical_verdict"], "TECH_ERROR")
        wrong_pack = copy.deepcopy(h1)
        wrong_pack["pack_sha256"] = PACK[202]
        self.assertEqual(self._eval(w1h, r101, wrong_pack, r202, h2)["mechanical_verdict"], "TECH_ERROR")
        wrong_pin = copy.deepcopy(r101)
        wrong_pin["state_npz_sha256"] = "c" * 64
        self.assertEqual(self._eval(w1h, wrong_pin, h1, r202, h2)["transport_verdict"], "TECH_ERROR")
        swapped = self._eval(w1h, r202, h2, r101, h1)
        self.assertEqual(swapped["transport_verdict"], "TECH_ERROR")
        self.assertEqual(self._eval(w1h, r101, h1, r202, h2, binding_ok=False)["transport_verdict"], "TECH_ERROR")
        missing = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=None, reuse_inputs={G1: [], G3: []})
        self.assertEqual(missing["transport_verdict"], "TECH_ERROR")
        no_pins = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding={G1: {"status": "OK"}, G3: {"status": "OK"}})
        self.assertEqual(no_pins["transport_verdict"], "TECH_ERROR")
        self.assertIn("reuse_inputs_missing", no_pins["tech_reasons"])
        pin_err = self._eval(w1h, r101, h1, r202, h2, reuse_inputs={G1: [], G3: ["t16_sha256_not_pinned:x"]})
        self.assertEqual(pin_err["transport_verdict"], "TECH_ERROR")
        no_prov = copy.deepcopy(h2)
        del no_prov["tau2_geom16"]["w1h_provenance"]
        self.assertEqual(self._eval(w1h, r101, h1, r202, no_prov)["transport_verdict"], "TECH_ERROR")
        other_npz = copy.deepcopy(h1)
        other_npz["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256"] = "d" * 64
        self.assertEqual(self._eval(w1h, r101, other_npz, r202, h2)["transport_verdict"], "TECH_ERROR")
        test_only = copy.deepcopy(h1)
        test_only["tau2_geom16"]["w1h_test_only"] = True
        self.assertEqual(self._eval(w1h, r101, test_only, r202, h2)["transport_verdict"], "TECH_ERROR")
        nonperc = copy.deepcopy(h2)
        nonperc_full = _make_arm_receipt(H2, cells=14, seed=202, label=w1h.WAVE1H_LABEL, load_perc=False, with_provenance=True)
        res = self._eval(w1h, r101, h1, r202, nonperc_full)
        self.assertEqual(res["transport_verdict"], "SCIENTIFIC_HOLD", res["tech_reasons"])
        self.assertIsNotNone(nonperc)

    def test_15_own_window_rule_enforced(self):
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        cut = copy.deepcopy(h1)
        cut["tau2_geom16"]["window_box"] = [cut["z_floor_box"], cut["z_after_load_box"] - 0.005]  # intersect-like cut
        res = self._eval(w1h, r101, cut, r202, h2)
        self.assertEqual(res["transport_verdict"], "TECH_ERROR")
        self.assertTrue(any("window_rule" in t for t in res["tech_reasons"]), res["tech_reasons"])
        other_grid = copy.deepcopy(h2)
        other_grid["tau2_geom16"]["vox_nx"] = 240  # 14c state projected on the 12c grid is not the gate estimator
        res2 = self._eval(w1h, r101, h1, r202, other_grid)
        self.assertEqual(res2["transport_verdict"], "TECH_ERROR")
        self.assertIn("window", res["seeds"]["s101"])


class TestCli(unittest.TestCase):
    def _run(self, *args):
        import subprocess  # noqa: PLC0415
        r = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_wave1h.py"), *args], capture_output=True, text=True)
        return r.returncode, r.stdout, r.stderr

    def test_17_cli_smoke_and_fail_closed_eval(self):
        w1h = _import_w1h()
        rc, out, err = self._run("--check-w1h")
        self.assertEqual(rc, 0, out + err)
        self.assertEqual(json.loads(out)["status"], "CHECK_W1H_OK")
        rc, out, _ = self._run("PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "out_w1h")
        self.assertEqual(rc, 0)
        self.assertEqual(json.loads(out), w1h.build_arm_cli_args_w1h(H1, out_dir=Path("out_w1h")))
        rc, out, _ = self._run("PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "/abs/out")
        self.assertEqual(rc, 2)
        rc, out, _ = self._run("PREFLIGHT_VRAM", "--cells", "14", "--device-id", "0",
                               "--nvidia-smi-csv", "0, GPU-A, 24576, 24135\n")
        self.assertEqual(rc, 0, out)
        rc, out, _ = self._run("PREFLIGHT_VRAM", "--cells", "14", "--device-id", "1",
                               "--nvidia-smi-csv", "0, GPU-A, 24576, 10576\n1, GPU-B, 24576, 24135\n")
        self.assertEqual(rc, 2, out)
        rc, out, _ = self._run("PREFLIGHT_RAM", "--workload", "14c_compacted")
        ram = json.loads(out)
        self.assertEqual(ram["workload"], "14c_compacted")
        self.assertEqual(rc, ram["rc"])
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            tiny = tdp / "tiny14.npz"
            _write_tiny_npz(tiny, nx=28, lx_um=2.0, z_floor=0.25, z_top=0.75)
            rc, out, _ = self._run("RUN_TAU2_16", "--npz", str(tiny), "--arm", H1, "--out", str(tdp / "t16.json"))
            self.assertEqual(rc, 2)
            self.assertFalse((tdp / "t16.json").exists())
            self.assertTrue((tdp / "t16.json.refused.json").is_file())
            # EVAL with real 12c repo copies, synthetic 14c, and absent .npz files -> TECH_ERROR (fail closed), rc 2
            _r101, h1, _r202, h2 = _four_receipts(w1h)
            paths = {}
            for tag, rec in (("h1", h1), ("h2", h2)):
                t16 = rec.pop("tau2_geom16")
                (tdp / f"{tag}_rec.json").write_text(json.dumps(rec), encoding="utf-8")
                (tdp / f"{tag}_t16.json").write_text(json.dumps(t16), encoding="utf-8")
                paths[tag] = (tdp / f"{tag}_rec.json", tdp / f"{tag}_t16.json")
            argv = ["EVAL_W1H", "--out", str(tdp / "eval.json")]
            for s, arm in (("101", G1), ("202", G3)):
                argv += [f"--r{s}-receipt", str(STAGE1_DIR / "out_wave1g" / f"{arm}.json"),
                         f"--r{s}-t16", str(STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"),
                         f"--r{s}-npz", str(tdp / f"absent_{s}.npz"),
                         f"--r{s}-recomputed-t16", str(tdp / f"absent_recompute_{s}.json")]
            for tag in ("h1", "h2"):
                argv += [f"--{tag}-receipt", str(paths[tag][0]), f"--{tag}-t16", str(paths[tag][1]),
                         f"--{tag}-npz", str(tdp / f"absent_{tag}.npz")]
            rc, out, err = self._run(*argv)
            self.assertEqual(rc, 2, out + err)
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertEqual(ev["transport_verdict"], "TECH_ERROR")
            self.assertTrue(any("npz_missing" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            self.assertTrue(any("reuse_binding" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            self.assertNotIn(td, json.dumps(ev))


# ---------------------------------------------------------------------------
# v0.2 — two-window rebuttal W1H-PREREG-1215 counterexamples as tests (written before the tool fix)
# ---------------------------------------------------------------------------

def _write_state_npz(path: Path, rec: dict, *, nx=None, ny=None, z_after=None, z_floor=None, drop=(), **meta_over) -> None:
    """Registered-geometry state .npz with the producer's identity members (arm name, seed, packing, cells) and one
    SE + one AM point above the floor (enough for the frozen floor check; no transport is computed from it)."""
    cells = int(rec["cells_per_d_se"])
    nx_v = 20 * cells if nx is None else nx
    ny_v = nx_v if ny is None else ny
    zf = float(rec["z_floor_box"]) if z_floor is None else float(z_floor)
    zt = float(rec["z_after_load_box"]) if z_after is None else float(z_after)
    meta = {"arm_name": rec["name"], "seed": int(rec["seed"]), "pack_sha256": rec["pack_sha256"],
            "cells_per_d_se": cells, "am_model": "full_mpm", "mu_am_se": 0.25, "platen_mach": 0.0025}
    meta.update(meta_over)

    def _grid(v):
        return np.array([v], dtype=np.float64) if isinstance(v, float) else np.array([int(v)], dtype=np.int32)

    payload = {
        "nx": _grid(nx_v),
        "ny": _grid(ny_v),
        "lx_um": np.array([20.0]),
        "ly_um": np.array([20.0]),
        "z_floor_box": np.array([zf], dtype=np.float64),
        "z_after_load": np.array([zt], dtype=np.float64),
        "se_pts_load": np.array([[0.2, 0.2, zf + 0.1]], dtype=np.float64),
        "am_pts_load": np.array([[0.4, 0.4, zf + 0.1]], dtype=np.float64),
        "arm_name": np.array(str(meta["arm_name"])),
        "seed": np.array([int(meta["seed"])], dtype=np.int32),
        "pack_sha256": np.array(str(meta["pack_sha256"])),
        "cells_per_d_se": np.array([int(meta["cells_per_d_se"])], dtype=np.int32),
        "am_model": np.array(str(meta["am_model"])),
        "mu_am_se": np.array([float(meta["mu_am_se"])]),
        "platen_mach": np.array([float(meta["platen_mach"])]),
    }
    for k in drop:
        payload.pop(k, None)
    np.savez(path, **payload)


def _link_npz(rec: dict, path: Path) -> None:
    """Bind a receipt and its attached 14c t16 to a real state file (receipt hash, t16 provenance hash and size)."""
    sha = _sha(path)
    rec["state_npz_sha256"] = sha
    tb = rec["tau2_geom16"]
    tb["w1h_provenance"] = _full_provenance(Path(path).name, sha, Path(path).stat().st_size)
    tb["w1h_test_only"] = False


def _eval4(w1h, r101, h1, r202, h2, **kw):
    b = {G1: {"status": "OK"}, G3: {"status": "OK"}}
    return w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b, reuse_inputs={G1: [], G3: []}, **kw)


def _assert_tech(tc, res, needle=None):
    tc.assertEqual(res["mechanical_verdict"], "TECH_ERROR", res.get("tech_reasons"))
    tc.assertEqual(res["transport_verdict"], "TECH_ERROR", res.get("tech_reasons"))
    tc.assertFalse(res["both_go"])
    if needle is not None:
        tc.assertTrue(any(needle in t for t in res["tech_reasons"]), (needle, res["tech_reasons"]))


def _eval_cli_argv(tdp: Path, recs14: dict, *, manifest: Path | None = None) -> list:
    """EVAL_W1H argv: real 12c repo copies, the given 14c receipt / t16 files, absent .npz and recompute files."""
    argv = ["EVAL_W1H", "--out", str(tdp / "eval.json")]
    for s, arm in (("101", G1), ("202", G3)):
        argv += [f"--r{s}-receipt", str(STAGE1_DIR / "out_wave1g" / f"{arm}.json"),
                 f"--r{s}-t16", str(STAGE1_DIR / "post_stage1" / f"t16_{arm}.json"),
                 f"--r{s}-npz", str(tdp / f"absent_{s}.npz"),
                 f"--r{s}-recomputed-t16", str(tdp / f"absent_recompute_{s}.json")]
    for tag in ("h1", "h2"):
        argv += [f"--{tag}-receipt", str(recs14[tag][0]), f"--{tag}-t16", str(recs14[tag][1]),
                 f"--{tag}-npz", str(tdp / f"absent_{tag}.npz")]
    if manifest is not None:
        argv += ["--manifest", str(manifest)]
    return argv


def _write_14c_files(tdp: Path, h1: dict, h2: dict) -> dict:
    out = {}
    for tag, rec in (("h1", copy.deepcopy(h1)), ("h2", copy.deepcopy(h2))):
        t16 = rec.pop("tau2_geom16")
        (tdp / f"{tag}_rec.json").write_text(json.dumps(rec), encoding="utf-8")
        (tdp / f"{tag}_t16.json").write_text(json.dumps(t16), encoding="utf-8")
        out[tag] = (tdp / f"{tag}_rec.json", tdp / f"{tag}_t16.json")
    return out


def _run_main(w1h, argv: list) -> tuple:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = w1h.main([str(x) for x in argv])
    return rc, buf.getvalue()


def _write_manifest(path: Path, *, override: dict | None = None, drop=(), extra_lines=()) -> None:
    """The v0.2 adopted manifest: 5 code files (live hashes) + the 2 sealed 12c t16 inputs (pins)."""
    fp = _tool_fingerprints()
    rows = {
        "suyoung_3d_am_benchmark.py": fp["producer_sha256"]["suyoung_3d_am_benchmark.py"],
        "suyoung_3d_stage4_dev.py": fp["producer_sha256"]["suyoung_3d_stage4_dev.py"],
        "additives.py": fp["producer_sha256"]["additives.py"],
        "suyoung_3d_wave1g.py": fp["wave1g_tool_sha256"],
        "suyoung_3d_wave1h.py": fp["wave1h_tool_sha256"],
    }
    lines = [f"{sha}  code_v02/scripts/{fn}" for fn, sha in rows.items()]
    for arm in (G1, G3):
        lines.append(f"{_sha(STAGE1_DIR / 'post_stage1' / f't16_{arm}.json')}  inputs/t16_{arm}.json")
    out = []
    for ln in lines:
        base = ln.split("/")[-1]
        if base in drop:
            continue
        if override and base in override:
            ln = f"{override[base]}  " + ln.split("  ", 1)[1]
        out.append(ln)
    out.extend(extra_lines)
    Path(path).write_text("\n".join(out) + "\n", encoding="utf-8")


class TestV02RowsAndRequiredFields(unittest.TestCase):
    def test_18_row_storage_contradiction_is_tech(self):
        """Codex H-P101: a non-origin row whose stored tau2 cannot come from its stored phi / sigma -> TECH_ERROR."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)
        base = _eval4(w1h, r101, h1, r202, h2)
        self.assertEqual(base["tech_reasons"], [], base["tech_reasons"])
        self.assertEqual(base["transport_verdict"], "SCIENTIFIC_HOLD")  # 3.5 = 0.3125 / 0.089286: consistent row
        tb = h2["tau2_geom16"]
        tb["offsets"][1]["tau2_bulk_fv"] = 3.9  # phi 0.31250 / sigma 0.089286 can only give [3.49991, 3.50006]
        tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))  # aggregates refreshed: only the row contradicts
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")
        # same rule on the receipt's GPU origin row (voxel_load)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["sigma_se_rel_fv"] = 0.07  # 0.3125 / 0.07 = 4.464 != stored 4.9
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")
        # stored tau2 BELOW what phi / sigma allow (mutation-test addition: the other side of the interval)
        r101, h1, r202, h2 = _four_receipts(w1h, t_h2=3.5)
        tb = h2["tau2_geom16"]
        tb["offsets"][2]["tau2_bulk_fv"] = 3.1
        tb.update(w1g.aggregate_tau2_geom16_w1g(tb["offsets"]))
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "row_storage_inconsistent")

    def test_19_storage_rule_accepts_every_sealed_row(self):
        """Control: every percolating converged row in the sealed Wave 1F / 1G records passes the storage rule."""
        w1h = _import_w1h()
        files = sorted(STAGE1_DIR.glob("post_stage1/t16_*.json")) + sorted(STAGE1_DIR.glob("out_wave1g/*.json"))
        files.append(REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211" / "tau2_geom16_all8.json")
        n = 0
        for f in files:
            stack = [json.loads(f.read_text(encoding="utf-8"))]
            while stack:
                x = stack.pop()
                if isinstance(x, dict):
                    if all(k in x for k in ("phi_se_voxel", "sigma_se_rel_fv", "tau2_bulk_fv")):
                        ok = w1h.row_storage_consistent_w1h(x)
                        if x.get("se_percolating") is True and x.get("fv_converged") is True:
                            self.assertIs(ok, True, (f.name, x))
                            n += 1
                        else:
                            self.assertIsNone(ok, (f.name, x))
                    stack.extend(x.values())
                elif isinstance(x, list):
                    stack.extend(x)
        self.assertGreaterEqual(n, 48 + 3)
        for tau, want in ((3.9, False), (3.1, False), (3.5, True), (3.4999, True), (3.5001, True)):
            self.assertIs(w1h.row_storage_consistent_w1h({"se_percolating": True, "fv_converged": True,
                                                           "phi_se_voxel": 0.3125, "sigma_se_rel_fv": 0.089286,
                                                           "tau2_bulk_fv": tau}), want, tau)

    def test_20_required_gate_fields_missing_or_not_finite_is_tech(self):
        """Codex H-P102: a missing / non-numeric gate field is TECH_ERROR, not a physics threshold failure."""
        w1h = _import_w1h()
        for key in ("ke_am_over_wext_target", "ke_se_over_wext_target", "p_top_at_target_gpa",
                    "p_bot_hold_last25_gpa", "f_am_top_hold_end"):
            r101, h1, r202, h2 = _four_receipts(w1h)
            del h1[key]
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"required_field:{key}")
        for key, bad in (("p_top_at_target_gpa", True), ("phi_deformed_j_load", "0.754")):
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1[key] = bad
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"required_field:{key}")
        r101, h1, r202, h2 = _four_receipts(w1h)
        del r202["p_bot_at_target_gpa"]  # 12c side too
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "required_field:p_bot_at_target_gpa")


class TestV02DuplicateKeys(unittest.TestCase):
    def test_21_strict_loader_rejects_duplicate_keys_at_any_depth(self):
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            cases = {
                "top": '{"a": 1, "b": 2, "a": 3}',
                "list_item": '{"offsets": [{"x": 1}, {"y": 1, "y": 2}]}',
                "nested": '{"c1r_roll": {"status": "EXACT_FULL_F64", "status": "TECH_ERROR"}}',
            }
            for tag, text in cases.items():
                p = tdp / f"{tag}.json"
                p.write_text(text, encoding="utf-8")
                obj, err = w1h.load_json_strict_w1h(p)
                self.assertIsNone(obj, tag)
                self.assertEqual(err, "json_duplicate_key", tag)
            p = tdp / "nan.json"
            p.write_text('{"a": NaN}', encoding="utf-8")
            self.assertEqual(w1h.load_json_strict_w1h(p), (None, "json_nonfinite_value"))
            p.write_text('{"a": [1, 1e999]}', encoding="utf-8")  # float overflow -> inf (mutation-test addition)
            self.assertEqual(w1h.load_json_strict_w1h(p), (None, "json_nonfinite_value"))
            p = tdp / "ok.json"
            p.write_text('{"a": [1, {"b": 2}]}', encoding="utf-8")
            self.assertEqual(w1h.load_json_strict_w1h(p), ({"a": [1, {"b": 2}]}, None))
            self.assertEqual(w1h.load_json_strict_w1h(tdp / "missing.json"), (None, "file_missing"))

    def test_22_cli_eval_duplicate_key_is_tech_in_both_orders(self):
        """Codex H-P102: the two key orders gave GO / HOLD; both must be TECH_ERROR at the tool entry."""
        w1h = _import_w1h()
        for first, last in ((0.799, 0.785), (0.785, 0.799)):
            with tempfile.TemporaryDirectory() as td:
                tdp = Path(td)
                _r101, h1, _r202, h2 = _four_receipts(w1h)
                files = _write_14c_files(tdp, h1, h2)
                rec = json.loads(files["h2"][0].read_text(encoding="utf-8"))
                del rec["phi_deformed_j_load"]
                text = json.dumps(rec)[:-1] + f', "phi_deformed_j_load": {first}, "phi_deformed_j_load": {last}' + "}"
                files["h2"][0].write_text(text, encoding="utf-8")
                t16_text = files["h1"][1].read_text(encoding="utf-8")
                files["h1"][1].write_text(t16_text.replace('"fv_converged": true', '"fv_converged": true, "fv_converged": true', 1),
                                          encoding="utf-8")
                rc, _out = _run_main(w1h, _eval_cli_argv(tdp, files))
                self.assertEqual(rc, 2)
                ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
                self.assertEqual(ev["mechanical_verdict"], "TECH_ERROR")
                self.assertTrue(any("s202_14c:receipt:json_duplicate_key" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
                self.assertTrue(any("s101_14c:t16:json_duplicate_key" in t for t in ev["tech_reasons"]), ev["tech_reasons"])


class TestV02PairAndGrid(unittest.TestCase):
    def test_23_common_fields_friction_damp_arch(self):
        """Codex H-P103 + agy CE-5: friction set, damping (must be present), arch and the other common fields."""
        w1h = _import_w1h()
        mutations = [
            ("mu_se_se", 0.25), ("mu_am_am", 0.0), ("arch", "cpu"), ("d_am_um", 12.0), ("d_se_um", 2.0),
            ("e_se_gpa", 5.0), ("nu_am", 0.3), ("n_fields", 11), ("k_se", 7),
            # pair-only fields (no registered constant, must equal the reused 12c receipt)
            ("am_wt_actual", 0.79999), ("sigma_y_se_gpa", 0.31), ("rho_am_rel", 2.9), ("se_vol_frac_realized", 0.42),
            ("v_wall", 0.0152225),
        ]
        for key, val in mutations:
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1[key] = val
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), key)
        for key in ("damp_load_dev_zeta", "damp_unload_zeta", "beta_pos", "mu_se_se"):
            r101, h1, r202, h2 = _four_receipts(w1h)
            del h1[key]
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), key)
        r101, h1, r202, h2 = _four_receipts(w1h)
        r202["mu_am_am"] = 0.0  # reused 12c side differs from the registered value too
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "mu_am_am")
        # both arms of a pair carry the same non-registered value: only the registered constants catch it
        # (mutation-test addition)
        for key, val in (("e_se_gpa", 5.0), ("arch", "cpu"), ("n_fields", 11)):
            r101, h1, r202, h2 = _four_receipts(w1h)
            r101[key] = val
            h1[key] = val
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), f"registered_constant_mismatch:{key}")

    def test_24_registered_grid_receipt_t16_voxel_npz(self):
        """agy P1-01 CE-1 + Codex H-P103 paired_y_240: 14c = 280 x 280 and 12c = 240 x 240, each record independently."""
        w1h = _import_w1h()
        # (a) a whole 12c-grid record under the 14c arm name (self-consistent, so the v0.1 own-grid check passed)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["grid"] = [240, 240, 232]
        h1["dx_um"] = 0.08333
        h1["voxel_load"]["vox_grid"] = [240, 240, 127]
        h1["voxel_load"]["tau_grid"] = [240, 240, 127]
        h1["voxel_load"]["dx_um"] = 0.083333
        h1["load_target_nz_expected"] = 127
        h1["tau2_geom16"]["vox_nx"] = h1["tau2_geom16"]["vox_ny"] = 240
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (b) paired y = 240 (receipt grid[1] and t16 vox_ny)
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["grid"][1] = 240
        h1["tau2_geom16"]["vox_ny"] = 240
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (c) voxel_load lateral grid alone; (c') vox_grid and tau_grid both (self-consistent) - mutation-test addition
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["vox_grid"][:2] = [240, 240]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["voxel_load"]["vox_grid"][:2] = [240, 240]
        h1["voxel_load"]["tau_grid"][:2] = [240, 240]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid:voxel_load_vox_grid")
        # (d) 12c side
        r101, h1, r202, h2 = _four_receipts(w1h)
        r101["voxel_load"]["vox_grid"][:2] = [280, 280]
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "registered_grid")
        # (e) state file grid (npz nx / ny) on an otherwise linked 280 record
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1, nx=240, ny=240)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "registered_grid")

    def test_25_state_file_layers_vs_t16_layers(self):
        """Codex H-P103 cross_layer: the receipt keeps 6 decimals, the t16 window must give the state file's layer count."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            for with_npz in (True, False):
                r101, h1, r202, h2 = _four_receipts(w1h)
                h1["z_after_load_box"] = 0.555357
                h1["z_lid_load_target_um"] = 10.60714
                h1["trace"][-1]["z_lid_um"] = 10.60714
                h1["voxel_load"]["vox_grid"][2] = 149
                h1["voxel_load"]["tau_grid"][2] = 149
                h1["load_target_nz_expected"] = 149
                h1["tau2_geom16"]["window_box"][1] = 0.5553570  # 148 layers; the state file's 0.5553572 gives 149
                kw = {}
                if with_npz:
                    p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
                    _write_state_npz(p1, h1, z_after=0.5553572)
                    _write_state_npz(p2, h2)
                    _link_npz(h1, p1)
                    _link_npz(h2, p2)
                    kw = {"npz_h1": p1, "npz_h2": p2, "ram_preflight_override": RAM}
                _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, **kw), "layers")
            # receipt, voxel_load and t16 all say 148 (6-decimal window) but the state file's full precision gives 149:
            # only the state-file count catches it (mutation-test addition)
            r101, h1, r202, h2 = _four_receipts(w1h)
            h1["z_after_load_box"] = 0.555357
            h1["z_lid_load_target_um"] = 10.60714
            h1["trace"][-1]["z_lid_um"] = 10.60714
            h1["tau2_geom16"]["window_box"][1] = 0.5553570
            p1, p2 = tdp / "only_npz_h1.npz", tdp / "only_npz_h2.npz"
            _write_state_npz(p1, h1, z_after=0.5553572)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "npz_full_precision=149")

    def test_26_window_types_r_gb_false_and_float_grid(self):
        """agy CE-7: r_gb = False (Python False == 0.0) and a float vox_nx must not pass the own-window rule."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["tau2_geom16"]["r_gb"] = False
        self.assertTrue(w1h.check_own_window_w1h(h1, tag="h1"))
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "r_gb")
        r101, h1, r202, h2 = _four_receipts(w1h)
        h1["tau2_geom16"]["vox_nx"] = 280.0
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2))


class TestV02Identity(unittest.TestCase):
    def test_27_two_seeds_same_state_file_refused(self):
        """Codex H-P104 H2_file_both_seeds + agy CE-6: the four state fingerprints must be distinct."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        same = h2["state_npz_sha256"]
        h1["state_npz_sha256"] = same
        h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256"] = same
        h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["sha256_after"] = same
        _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "state_npz_sha256_not_distinct")
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p2 = tdp / f"{H2}.npz"
            _write_state_npz(p2, h2)
            _link_npz(h1, p2)
            _link_npz(h2, p2)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p2, npz_h2=p2, ram_preflight_override=RAM))
            # a distinct file whose members name the other seed (mutation-test addition): only the identity catches it
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1o, p2o = tdp / "h1_other_members.npz", tdp / "h2_own.npz"
            _write_state_npz(p1o, h1, arm_name=H2, seed=202, pack_sha256=PACK[202])
            _write_state_npz(p2o, h2)
            _link_npz(h1, p1o)
            _link_npz(h2, p2o)
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1o, npz_h2=p2o, ram_preflight_override=RAM),
                         "npz_identity_mismatch")

    def test_28_14c_t16_arm_rc_hashes_bytes_tools(self):
        """Codex H-P104 + agy P1-02 CE-2: the 14c t16 must be this arm's, rc 0, unchanged input, adopted tool set."""
        w1h = _import_w1h()

        def mutate(path, val):
            r101, h1, r202, h2 = _four_receipts(w1h)
            obj = h1["tau2_geom16"]
            *ks, last = path.split("/")
            for k in ks:
                obj = obj[k]
            if val is KeyError:
                del obj[last]
            else:
                obj[last] = val
            return _eval4(w1h, r101, h1, r202, h2)

        for path, val in (
            ("arm", "TOTALLY_WRONG_ARM"), ("arm", H2), ("rc", 2), ("rc", True),
            ("w1h_provenance/input_npz/sha256_after", "f" * 64), ("w1h_provenance/input_npz/bytes", KeyError),
            ("w1h_provenance/input_npz/bytes", 0), ("w1h_provenance/tools/wave1h_tool_sha256", "0" * 64),
            ("w1h_provenance/tools/wave1g_tool_sha256", "0" * 64), ("w1h_provenance/tools/producer_sha256", {}),
            ("w1h_provenance/tools", KeyError),
        ):
            _assert_tech(self, mutate(path, val))
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            h1["tau2_geom16"]["w1h_provenance"]["input_npz"]["bytes"] += 1
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM),
                         "bytes")

    def test_29_reuse_binding_provenance_and_c1r_allowed_set(self):
        """Codex binding mutations + agy CE-3 / CE-4 on the 12c recompute."""
        w1h = _import_w1h()
        sealed = json.loads((STAGE1_DIR / "post_stage1" / f"t16_{G1}.json").read_text(encoding="utf-8"))
        pin = w1h.WAVE1H_REUSE_12C[G1]
        base = copy.deepcopy(sealed)
        base["w1h_provenance"] = _full_provenance(f"{G1}.npz", pin["npz_sha256"], pin["npz_bytes"])
        base["w1h_test_only"] = False
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, base, arm_name=G1)["status"], "OK")

        def bind(path, val):
            y = copy.deepcopy(base)
            obj = y
            *ks, last = path.split("/")
            for k in ks:
                obj = obj[k]
            if val is KeyError:
                del obj[last]
            else:
                obj[last] = val
            return w1h.check_reuse_binding_w1h(sealed, y, arm_name=G1)

        for path, val in (
            ("rc", 2), ("rc", True), ("w1h_provenance/input_npz/sha256_after", "f" * 64),
            ("w1h_provenance/input_npz/bytes", 1), ("w1h_provenance/tools/wave1h_tool_sha256", "e" * 64),
            ("w1h_provenance/tools/wave1g_tool_sha256", "e" * 64), ("w1h_provenance/tools/producer_sha256", {}),
            ("w1h_provenance/tools", KeyError), ("c1r_roll/status", "TECH_ERROR"),
            ("c1r_roll/rel_tau2_raw", 2e-6),  # WITHIN_TOL record that violates its own tolerance
            ("c1r_roll/status", "SCIENTIFIC_HOLD_NON_PERCOLATING"),
        ):
            self.assertEqual(bind(path, val)["status"], "TECH_ERROR", (path, val))
        exact = copy.deepcopy(base)
        exact["c1r_roll"].update(status="EXACT_FULL_F64", rel_tau2_raw=0.0, abs_phi_raw=0.0)
        self.assertEqual(w1h.check_reuse_binding_w1h(sealed, exact, arm_name=G1)["status"], "OK",
                         w1h.check_reuse_binding_w1h(sealed, exact, arm_name=G1)["reasons"])
        # a VALID non-percolating C1R record is still another class than the sealed pass (mutation-test addition)
        nonperc = copy.deepcopy(base)
        nonperc["c1r_roll"].update(status="SCIENTIFIC_HOLD_NON_PERCOLATING", rel_tau2_raw=None, abs_phi_raw=0.0)
        r = w1h.check_reuse_binding_w1h(sealed, nonperc, arm_name=G1)
        self.assertEqual(r["status"], "TECH_ERROR")
        self.assertIn("c1r_status_class_differs", r["reasons"])

    def test_30_adopted_manifest(self):
        """Codex H-P104: one adopted manifest (2 tools + 3 producer files + 2 sealed t16 pins) for every CPU output."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            m = tdp / "w1h_manifest_v02.sha256"
            _write_manifest(m)
            tools, errs = w1h.verify_manifest_w1h(m)
            self.assertEqual(errs, [], errs)
            self.assertEqual(tools, _tool_fingerprints())
            for kw, needle in (
                ({"override": {"suyoung_3d_wave1h.py": "0" * 64}}, "manifest_tool_mismatch:suyoung_3d_wave1h.py"),
                ({"drop": ("additives.py",)}, "manifest_missing:additives.py"),
                ({"extra_lines": (f"{'1' * 64}  code_v02/scripts/suyoung_3d_wave1g.py",)}, "manifest_duplicate:suyoung_3d_wave1g.py"),
                ({"extra_lines": (f"{'2' * 64}  code_v02/scripts/other_tool.py",)}, "manifest_unexpected_entry:other_tool.py"),
                ({"override": {f"t16_{G1}.json": "3" * 64}}, f"manifest_t16_pin_mismatch:t16_{G1}.json"),
                ({"extra_lines": ("not a manifest line",)}, "manifest_malformed_line"),
            ):
                _write_manifest(m, **kw)
                _tools, errs = w1h.verify_manifest_w1h(m)
                self.assertTrue(any(needle in e for e in errs), (needle, errs))
            # evaluator: t16 tool fingerprints must equal the adopted set
            r101, h1, r202, h2 = _four_receipts(w1h)
            other = _tool_fingerprints()
            other["wave1h_tool_sha256"] = "0" * 64
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2, adopted_tools=other), "t16_tool_not_adopted")
            # CLI: no manifest -> TECH (fail closed); a bad manifest -> TECH
            files = _write_14c_files(tdp, h1, h2)
            rc, _ = _run_main(w1h, _eval_cli_argv(tdp, files))
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertEqual(rc, 2)
            self.assertTrue(any("manifest_not_given" in t for t in ev["tech_reasons"]), ev["tech_reasons"])
            _write_manifest(m, override={"suyoung_3d_wave1h.py": "0" * 64})
            rc, _ = _run_main(w1h, _eval_cli_argv(tdp, files, manifest=m))
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            self.assertTrue(any("manifest_tool_mismatch" in t for t in ev["tech_reasons"]), ev["tech_reasons"])

    def test_31_evaluator_checks_tool_pins(self):
        """agy P1-02: EVAL runs verify_pins_w1h() itself."""
        w1h = _import_w1h()
        r101, h1, r202, h2 = _four_receipts(w1h)
        with mock.patch.object(w1h, "verify_pins_w1h", return_value=(False, {}, ["producer_sha256_mismatch:additives.py"])):
            _assert_tech(self, _eval4(w1h, r101, h1, r202, h2), "tool_pins")


class TestV02Intake(unittest.TestCase):
    def _npz(self, tdp: Path, name: str = "state.npz", **kw) -> Path:
        w1h = _import_w1h()
        p = tdp / name
        rec = _four_receipts(w1h)[1] if kw.pop("arm", "h1") == "h1" else _four_receipts(w1h)[3]
        _write_state_npz(p, rec, **kw)
        return p

    def _run(self, w1h, p, *, expected="auto", **kw):
        calls = []

        def sentinel(*a, **k):
            calls.append(1)
            return {"status": "SENTINEL", "rc": 0}

        exp = _sha(p) if expected == "auto" else expected
        with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=sentinel):
            r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM, **kw)
        return r, len(calls)

    def test_32_identity_checked_before_any_compute(self):
        """Codex H-P104 intake: no expected hash, other seed metadata, fractional grid -> refused before computing."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r, n = self._run(w1h, self._npz(tdp))
            self.assertEqual((r["rc"], n), (0, 1), r)  # control: registered state with the right identity
            self.assertIs(r["w1h_provenance"]["expect_npz_sha256_checked"], True)
            self.assertEqual(r["w1h_provenance"]["tools"], _tool_fingerprints())
            for i, (kw, expected) in enumerate((
                ({}, None),                                       # 14c without an expected hash
                ({}, "not-a-hash"),
                ({"arm": "h2"}, "auto"),                          # the other seed's state file
                ({"arm_name": H2}, "auto"),                       # name member only
                ({"seed": 202}, "auto"),
                ({"pack_sha256": PACK[202]}, "auto"),
                ({"cells_per_d_se": 12}, "auto"),
                ({"nx": 280.5}, "auto"),                          # fractional grid
                ({"nx": 280.0, "ny": 280.0}, "auto"),            # float grid members (the producer writes int32)
                ({"drop": ("arm_name",)}, "auto"),
            )):
                p = self._npz(tdp, name=f"case_{i:02d}.npz", **kw)
                r, n = self._run(w1h, p, expected=expected)
                self.assertEqual(n, 0, (kw, expected, r))
                self.assertEqual(r["rc"], 2, (kw, r))
                self.assertTrue(str(r["status"]).startswith("REFUSED"), (kw, r))
            p = self._npz(tdp, name="pins.npz")
            with mock.patch.object(w1h, "verify_pins_w1h", return_value=(False, {}, ["wave1g_tool_sha256_mismatch"])):
                r, n = self._run(w1h, p)
            self.assertEqual((n, r["status"]), (0, "REFUSED_PIN_MISMATCH"))
            m = tdp / "m.sha256"
            _write_manifest(m, override={"suyoung_3d_wave1h.py": "0" * 64})
            r, n = self._run(w1h, p, manifest_path=m)
            self.assertEqual((n, r["status"]), (0, "REFUSED_MANIFEST_MISMATCH"))
            _write_manifest(m)
            r, n = self._run(w1h, p, manifest_path=m)
            self.assertEqual((n, r["rc"]), (1, 0), r)

    def test_33_input_deleted_or_tool_changed_during_run(self):
        """agy CE-11: deletion during the run is TECH_ERROR (no traceback, no path); tool file change too."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            p = self._npz(tdp)
            exp = _sha(p)

            def deleting(*a, **k):
                p.unlink()
                return {"status": "OK", "rc": 0}

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=deleting):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"]), (2, "TECH_ERROR"), r)
            self.assertIn("input_npz", r["reason"])
            self.assertNotIn(td, json.dumps(r))
            # bytes appended during the run (mutation-test addition; v0.1 behaviour kept)
            p = self._npz(tdp, name="grow.npz")
            exp = _sha(p)

            def appending(*a, **k):
                with p.open("ab") as fh:
                    fh.write(b"x")
                return {"status": "OK", "rc": 0}

            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", side_effect=appending):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "TECH_ERROR", "input_npz_changed_during_run"), r)
            p = self._npz(tdp, name="again.npz")
            exp = _sha(p)
            fp = _tool_fingerprints()
            fp2 = copy.deepcopy(fp)
            fp2["wave1h_tool_sha256"] = "9" * 64
            with mock.patch.object(w1g, "run_tau2_geom16_from_npz_w1g", return_value={"status": "OK", "rc": 0}), \
                    mock.patch.object(w1h, "live_tool_fingerprints_w1h", side_effect=[fp, fp2]):
                r = w1h.run_tau2_geom16_from_npz_w1h(p, arm_name=H1, expect_npz_sha256=exp, ram_preflight_override=RAM)
            self.assertEqual((r["rc"], r["status"], r["reason"]), (2, "TECH_ERROR", "tool_files_changed_during_run"), r)


class TestV02OutputsAndHygiene(unittest.TestCase):
    def test_34_error_outputs_are_reason_codes(self):
        """Codex H-P203 + agy CE-10: refusals and exceptions carry reason codes, never an input path."""
        w1h = _import_w1h()
        rc, out = _run_main(w1h, ["PRINT_ARM_ARGS", "--arm", H1, "--out-dir", "../CANARY"])
        self.assertEqual(rc, 2)
        self.assertNotIn("CANARY", out)
        self.assertEqual(json.loads(out)["reason"], "out_dir_not_relative")
        secret = "/secret_w1h_dir_probe/x.json"
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            _r101, h1, _r202, h2 = _four_receipts(w1h)
            files = _write_14c_files(tdp, h1, h2)
            err = PermissionError(13, "Permission denied", secret)
            with mock.patch.object(w1h, "verify_reuse_12c_inputs", side_effect=err):
                rc, out = _run_main(w1h, _eval_cli_argv(tdp, files))
            self.assertEqual(rc, 2)
            text = (tdp / "eval.json").read_text(encoding="utf-8")
            self.assertNotIn("secret_w1h_dir_probe", text + out)
            self.assertIn("unhandled_eval_exception:PermissionError", text)
            # frozen floor reader messages carry exception text (a path for OS errors): reduced to the error type
            r101, h1, r202, h2 = _four_receipts(w1h)
            leak = {"npz_load_error": f"PermissionError:[Errno 13] Permission denied: '{secret}'", "npz_path": Path(secret)}
            with mock.patch.object(w1g, "_npz_floor_check_kwargs_w1g", return_value=leak):
                res = _eval4(w1h, r101, h1, r202, h2, npz_h1=tdp / "absent_h1.npz", ram_preflight_override=RAM)
            self.assertNotIn("secret_w1h_dir_probe", json.dumps(res))
            self.assertTrue(any("npz_load_error:PermissionError" in t for t in res["tech_reasons"]), res["tech_reasons"])

    def test_35_partial_check_is_labelled(self):
        """Codex H-P201 + agy CE-14: without the .npz the reuse / eval check is labelled partial."""
        w1h = _import_w1h()
        rec_p = STAGE1_DIR / "out_wave1g" / f"{G1}.json"
        t16_p = STAGE1_DIR / "post_stage1" / f"t16_{G1}.json"
        rc, out = _run_main(w1h, ["VERIFY_REUSE", "--arm", G1, "--receipt", rec_p, "--t16", t16_p])
        obj = json.loads(out)
        self.assertEqual(rc, 0)
        self.assertEqual(obj["status"], "PARTIAL_OK_NPZ_NOT_CHECKED")
        self.assertIs(obj["npz_checked"], False)
        with tempfile.TemporaryDirectory() as td:
            fake = Path(td) / "fake.npz"
            fake.write_bytes(b"not the pinned state")
            rc, out = _run_main(w1h, ["VERIFY_REUSE", "--arm", G1, "--receipt", rec_p, "--t16", t16_p, "--npz", fake])
            obj = json.loads(out)
            self.assertEqual((rc, obj["status"], obj["npz_checked"]), (2, "TECH_ERROR", True))
        r101, h1, r202, h2 = _four_receipts(w1h)
        res = _eval4(w1h, r101, h1, r202, h2)
        self.assertEqual(res["check_scope"], "PARTIAL_NPZ_NOT_CHECKED")
        self.assertEqual(res["npz_checked"], {"r101": False, "h1": False, "r202": False, "h2": False})
        self.assertEqual(res["mechanical_verdict"], "GO")  # the label does not change the verdict

    def test_36_hygiene_scans_out_bodies_and_raw_gpu_uuids(self):
        """agy CE-13: the Wave 1H hygiene check reads .out bodies and finds unmasked GPU UUIDs."""
        w1h = _import_w1h()
        home_frag = "/" + "home/" + "someone/run"
        raw_uuid = "GPU-" + "1234" + "5678-abcd-ef00-1234-56789abcdef0"
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ret"
            (root / "logs").mkdir(parents=True)
            (root / "post").mkdir()
            (root / "post" / "ok.json").write_text(json.dumps({"dev": "uuid_sha12:0123456789ab", "arg": "--gpu-mem 18.0"}),
                                                    encoding="utf-8")
            clean = w1h.scan_hygiene_w1h(root)
            self.assertEqual(clean["status"], "HYGIENE_OK", clean)
            (root / "logs" / "w1h_eval_1.out").write_text(f"TASK=eval RC=0 cwd={home_frag}\n", encoding="utf-8")
            (root / "post" / "env.json").write_text(json.dumps({"uuid": raw_uuid}), encoding="utf-8")
            res = w1h.scan_hygiene_w1h(root)
            self.assertEqual(res["status"], "HYGIENE_VIOLATION")
            flat = json.dumps(res)
            self.assertIn("w1h_eval_1.out", flat)
            self.assertIn("env.json", flat)
            self.assertNotIn(raw_uuid, flat)
            rc, _out = _run_main(w1h, ["HYGIENE_CHECK", "--root", root])
            self.assertEqual(rc, 2)
            tgz = Path(td) / "r.tgz"
            with tarfile.open(tgz, "w:gz") as tf:
                tf.add(root / "logs" / "w1h_eval_1.out", arcname="ret/logs/w1h_eval_1.out")
            self.assertEqual(w1h.scan_hygiene_w1h(None, tgz_path=tgz)["status"], "HYGIENE_VIOLATION")

    def test_37_linked_state_files_keep_go(self):
        """Control: genuine-looking 14c records bound to registered state files stay GO / GO."""
        w1h = _import_w1h()
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            r101, h1, r202, h2 = _four_receipts(w1h)
            p1, p2 = tdp / f"{H1}.npz", tdp / f"{H2}.npz"
            _write_state_npz(p1, h1)
            _write_state_npz(p2, h2)
            _link_npz(h1, p1)
            _link_npz(h2, p2)
            res = _eval4(w1h, r101, h1, r202, h2, npz_h1=p1, npz_h2=p2, ram_preflight_override=RAM)
            self.assertEqual(res["tech_reasons"], [], res["tech_reasons"])
            self.assertTrue(res["both_go"])
            self.assertEqual(res["npz_checked"], {"r101": False, "h1": True, "r202": False, "h2": True})


@unittest.skipUnless(os.environ.get("W1H_HEAVY") == "1", "heavy: real 14c init state (~4.5 GB RAM); set W1H_HEAVY=1")
class TestProducerPreTaichiPath14c(unittest.TestCase):
    def test_16_locked_producer_accepts_14c_until_ti_init(self):
        """Stub taichi: run the locked producer for a real 14c arm up to ti.init (floor pin, clock, VRAM estimate)."""
        w1h = _import_w1h()
        import suyoung_3d_stage4_dev as s3d  # noqa: PLC0415

        class _StopAtInit(Exception):
            pass

        seen: dict = {}

        def _init(**kw):
            seen.update(kw)
            raise _StopAtInit()

        stub = types.ModuleType("taichi")
        stub.cuda, stub.cpu, stub.f32, stub.i32 = "cuda", "cpu", "f32", "i32"
        stub.init = _init
        old_ti = sys.modules.get("taichi")
        old_q = s3d.query_gpu_mem_mb
        sys.modules["taichi"] = stub
        try:
            with _Cwd():
                for row0_free, want_cap in ((24135, 18.0), (10576, 9.3)):
                    s3d.query_gpu_mem_mb = lambda f=row0_free: {"total_mb": 24576, "used_mb": 24576 - f, "free_mb": f}
                    argv = w1h.build_arm_cli_args_w1h(H1, out_dir=Path("out_w1h"))
                    seen.clear()
                    with self.assertRaises(_StopAtInit):
                        bm.main(argv)
                    self.assertEqual(seen["arch"], "cuda")
                    self.assertAlmostEqual(seen["device_memory_GB"], want_cap)
                    self.assertEqual(seen["device_memory_GB"] >= w1h.WAVE1H_VRAM_FIELD_FLOOR_GIB[14], row0_free == 24135)
        finally:
            s3d.query_gpu_mem_mb = old_q
            if old_ti is None:
                sys.modules.pop("taichi", None)
            else:
                sys.modules["taichi"] = old_ti


if __name__ == "__main__":
    unittest.main(verbosity=2)
