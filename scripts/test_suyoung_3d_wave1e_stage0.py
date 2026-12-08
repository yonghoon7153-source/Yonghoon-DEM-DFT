#!/usr/bin/env python3
"""Tests for the Suyoung 3D Wave 1E extended stage-0 analyser (scripts/suyoung_3d_wave1e_stage0.py) — written
before the tool.

Contract = registration docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md
(결과 0 건) and plan v2 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md §3:
  - npz by registered name + sha256 only (mismatch = refused before any computation)
  - C0 = ANALYZE_STATE-equivalent call of the producer's own compute_voxel_metrics_and_tau2 (no physics copy)
  - C1 = in-plane periodic (x, y) offsets {0, 1/4, 1/2, 3/4}^2 dx · a whole-cell shift = np.roll, bit for bit
  - C2 = window swap (arm 1 at +0.50 dx · arm 4 at the real floor 4.00 dx) · C2X = arm 4 in arm 1's window
    with (x, y) -1/2 dx · C2P = arm 7 (6c) at its float32 real floor 2.00 dx · C3 = window top floor / +1
  - C4 = ANALYZE_STATE CLI, arms 1-4 x {r_gb 0 · R_ASR 3e-6 @ sigma_bulk 0.3 · 1.0} = exactly 12 runs
  - share split (telescoping, exact) and the route rule fixed before results (|window share| >= 1/2 |total|)
  - the screen shows completion lines only (no value)

SYNTHETIC npz only: every state below is built here and saved with the producer's own serializer
(save_benchmark_state_npz).  No Wave 1E state npz exists in this container and none is opened.
"""
from __future__ import annotations

from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_am_benchmark as bm  # noqa: E402

try:  # the tool is written after these tests; before it exists every test fails with this message
    import suyoung_3d_wave1e_stage0 as s0  # noqa: E402
except ImportError:  # pragma: no cover - exercised only before the tool exists
    s0 = None
try:
    import make_suyoung_3d_wave1e_stage0_blocks as mkb  # noqa: E402
except ImportError:  # pragma: no cover
    mkb = None

ROOT = _THIS_DIR.parent
RECEIPT_DIR = ROOT / "docs" / "data" / "suyoung_3d_wave1e_ibb_20261208" / "return_399839"
REG_DOC = ROOT / "docs" / "reviews" / "suyoung_3d_wave1e_m3_8c_qual_20261208" / "stage0_registration_20261208.md"
LABPC_BLOCK = ROOT / "docs" / "reviews" / "suyoung_3d_wave1e_m3_8c_qual_20261208" / "stage0_labpc_block.sh"
IBB_BLOCK = ROOT / "docs" / "reviews" / "suyoung_3d_wave1e_m3_8c_qual_20261208" / "stage0_ibb_block.txt"

# ---------------------------------------------------------------------------
# Contract written independently of the tool
# ---------------------------------------------------------------------------
A1 = "w1e_m3_mu25_v0025_8c_s101"
A2 = "w1e_m3_mu25_v00125_8c_s101"
A3 = "w1e_m3_mu25_v0025_10c_s101"
A4 = "w1e_m3_mu25_v0025_8c_sh05"
A5 = "w1e_m3_mu25_v0025_8c_s202"
A6 = "w1e_m3_mu25_v0025_8c_s303"
A7 = "w1e_m3_mu25_v0025_6c_s101"
A8 = "w1e_m3_mu00_v0025_8c_s101"
LABPC = (A1, A2, A3, A4)
IBB = (A5, A6, A7, A8)
PRODUCER_SHA = {
    "suyoung_3d_am_benchmark.py": "3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
}
C0_EXACT = ("vox_grid", "tau_grid", "phi_se_voxel", "phi_am_voxel", "eps_voxel", "eps_z_10bins",
            "se_percolating", "fv_converged", "se_grain_ids_valid", "n_se_vox_gid_bspline_filled",
            "downsample_used", "r_gb", "dx_um")
EXTRA_ANZ_KEYS = ("state_loaded", "grid_origin_shift_dx", "pack_sha256", "am_model")
C4_TAILS = {
    "rgb0": ["--state", "load", "--r-gb", "0", "--downsample", "1"],
    "rasr3e6_sig03": ["--state", "load", "--r-asr", "3e-6", "--sigma-bulk", "0.3", "--downsample", "1"],
    "rasr3e6_sig10": ["--state", "load", "--r-asr", "3e-6", "--sigma-bulk", "1.0", "--downsample", "1"],
}
SCREEN_OK = [
    re.compile(r"^STAGE0 begin site=(labpc|ibb) npz=\d+ steps=\d+$"),
    re.compile(r"^STAGE0 npz \d+/\d+ ok$"),
    re.compile(r"^STAGE0 check ok$"),
    re.compile(r"^STAGE0 \[\d+/\d+\] done$"),
    re.compile(r"^STAGE0 STOP rc=\d+ code=[a-z0-9_]+( arm=[A-Za-z0-9_]+)?$"),
    re.compile(r"^STAGE0 end rc=\d+ out=stage0_(labpc|ibb)_receipt\.json sha256=[0-9a-f]{64}$"),
    re.compile(r"^STAGE0 report rc=\d+ out=[A-Za-z0-9_.-]+ sha256=[0-9a-f]{64}$"),
]


def need_tool(tc):
    tc.assertIsNotNone(s0, "scripts/suyoung_3d_wave1e_stage0.py is missing (tests are written before the tool)")


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canon_sha(d):
    return hashlib.sha256(json.dumps(d, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def f32_floor_k(nx, z_floor_box):
    """Independent float32 replay of the producer's floor BC (ti.cast(k, f32) * dx <= z_floor_box)."""
    dx32 = np.float32(1.0 / float(nx))
    zf32 = np.float32(z_floor_box)
    k = 0
    while np.float32(np.float32(k + 1) * dx32) <= zf32:
        k += 1
    return k


def screen_lines_ok(text):
    bad = [ln for ln in text.splitlines() if ln.strip() and not any(rx.match(ln) for rx in SCREEN_OK)]
    return bad


# ---------------------------------------------------------------------------
# Synthetic states (producer serializer)
# ---------------------------------------------------------------------------
Q = 2.0 ** -20  # x, y jitter quantum: keeps dyadic coordinates exact under whole-cell shifts (nx = 32)


def _bed_points(nx, z_lo, z_hi, rng, *, void_lo=None, void_hi=None):
    dx = 1.0 / nx
    sub = dx / 2.0
    xs = (np.arange(2 * nx) + 0.5) * sub
    n_z = int(math.floor((z_hi - z_lo) / sub))
    zs = z_lo + (np.arange(n_z) + 0.5) * sub
    gx, gy, gz = np.meshgrid(xs, xs, zs, indexing="ij")
    pts = np.column_stack([gx.ravel(), gy.ravel(), gz.ravel()])
    jmax = int(0.3 * sub / Q)
    pts[:, 0] = (pts[:, 0] + rng.integers(-jmax, jmax + 1, size=len(pts)) * Q) % 1.0
    pts[:, 1] = (pts[:, 1] + rng.integers(-jmax, jmax + 1, size=len(pts)) * Q) % 1.0
    pts[:, 2] = pts[:, 2] + rng.uniform(-0.3, 0.3, size=len(pts)) * sub
    if void_lo is not None:
        pts = pts[~((pts[:, 2] >= void_lo) & (pts[:, 2] < void_hi))]
    return pts


def make_state_arrays(nx, z_base, h_cells, seed, *, z_lo_cells=None, void_cells=None, n_am=3, keep_p=0.72):
    """Return arrays for a synthetic loaded state with shift 0 (floor at z_base * dx · lid at floor + h dx)."""
    rng = np.random.default_rng(seed)
    dx = 1.0 / nx
    zf = (float(z_base) + 0.0) * dx
    lid = zf + float(h_cells) * dx
    z_lo = (float(z_base) - 0.5) * dx if z_lo_cells is None else float(z_lo_cells) * dx
    vlo = vhi = None
    if void_cells is not None:
        vlo, vhi = void_cells[0] * dx, void_cells[1] * dx
    pts = _bed_points(nx, z_lo, lid, rng, void_lo=vlo, void_hi=vhi)
    h_box = lid - zf
    centers = np.array([[rng.uniform(0.15, 0.85), rng.uniform(0.15, 0.85), zf + rng.uniform(0.35, 0.65) * h_box]
                        for _ in range(n_am)], dtype=np.float64)
    radii = np.full(n_am, 0.16 * h_box, dtype=np.float64)
    in_am = np.zeros(len(pts), dtype=bool)
    gid_am = np.full(len(pts), -1, dtype=np.int64)
    for a in range(n_am):
        d = pts - centers[a]
        d[:, 0] -= np.round(d[:, 0])
        d[:, 1] -= np.round(d[:, 1])
        m = (np.sum(d * d, axis=1) <= radii[a] ** 2) & (~in_am)
        gid_am[m] = a
        in_am |= m
    keep_se = (~in_am) & (rng.random(len(pts)) < keep_p)
    return dict(
        nx=nx, dx=dx, z_floor_box=zf, z_after_load=lid,
        am_pts=pts[in_am].astype(np.float32), am_gids=gid_am[in_am].astype(np.int32),
        se_pts=pts[keep_se].astype(np.float32),
        se_gids=rng.integers(0, 50, size=int(np.sum(keep_se))).astype(np.int32),
        am_c=centers, am_r=radii, pvol=(dx / 2.0) ** 3,
    )


def shifted_copy(arr, sx, sy, sz_floor_cells):
    """Copy of a state with all points moved by (sx, sy) dx in-plane (periodic) and the nominal floor by sz dx."""
    out = dict(arr)
    dx = arr["dx"]
    for k in ("se_pts", "am_pts"):
        p = arr[k].astype(np.float64).copy()
        p[:, 0] = (p[:, 0] + sx * dx) % 1.0
        p[:, 1] = (p[:, 1] + sy * dx) % 1.0
        out[k] = p.astype(np.float32)
    c = arr["am_c"].copy()
    c[:, 0] = (c[:, 0] + sx * dx) % 1.0
    c[:, 1] = (c[:, 1] + sy * dx) % 1.0
    out["am_c"] = c
    out["z_floor_box"] = (math.floor(arr["z_floor_box"] / dx + 0.5) + sz_floor_cells) * dx
    return out


def save_state(path, arm, arr, *, lx_um, cells, shift=(0.0, 0.0, 0.0)):
    bm.save_benchmark_state_npz(
        path,
        se_pts_load=arr["se_pts"], se_pts_ul=arr["se_pts"], se_gids=arr["se_gids"],
        se_fids=np.zeros(len(arr["se_pts"]), dtype=np.int32),
        am_centers_load_box=arr["am_c"], am_centers_ul_box=arr["am_c"], am_radii_box=arr["am_r"],
        z_floor_box=arr["z_floor_box"], z_after_load=arr["z_after_load"],
        z_bed_ul_um=(arr["z_after_load"] - arr["z_floor_box"]) * lx_um,
        z_bed_load_um=(arr["z_after_load"] - arr["z_floor_box"]) * lx_um,
        dx=arr["dx"], lx_um=lx_um, ly_um=lx_um, lz_um=0.75 * lx_um, nx=arr["nx"], ny=arr["nx"],
        pvol_se_box=arr["pvol"], pvol_am_box=arr["pvol"],
        am_pts_load=arr["am_pts"], am_pts_ul=arr["am_pts"], am_gids=arr["am_gids"],
        grid_origin_shift_dx=shift, pack_sha256="ab" * 32, seed=101, am_model="full_mpm", arm_name=arm,
        mu_am_se=0.25, platen_mach=0.0025, cells_per_d_se=cells, dens_meta=None,
    )
    return Path(path)


# per synthetic arm: nx, z_base, h (cells above the nominal floor), seed, lx_um, cells, symbol, site
SYN = {
    A1: dict(nx=32, zb=4, h=20.3, seed=11, lx=4.0, cells=8),
    A2: dict(nx=32, zb=4, h=19.9, seed=12, lx=4.0, cells=8),
    A3: dict(nx=40, zb=5, h=24.85, seed=13, lx=4.0, cells=10),
    A5: dict(nx=32, zb=4, h=19.86, seed=15, lx=4.0, cells=8),
    A6: dict(nx=32, zb=4, h=19.88, seed=16, lx=4.0, cells=8),
    A7: dict(nx=30, zb=3, h=18.92, seed=17, lx=5.0, cells=6),
    A8: dict(nx=32, zb=4, h=19.97, seed=18, lx=4.0, cells=8),
}


def build_synthetic_set(folder):
    """Write eight synthetic npz with the registered names and return the matching override registry dict.

    Arm 4 = arm 1 moved by exactly (+1/2, +1/2) dx in-plane with the nominal floor at +1/2 dx and the bed at the
    same height (the Wave 1E shift pair after compaction, idealised: no dynamics difference at all).
    """
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    arrays = {}
    for arm, sp in SYN.items():
        arrays[arm] = make_state_arrays(sp["nx"], sp["zb"], sp["h"], sp["seed"])
    arrays[A4] = shifted_copy(arrays[A1], 0.5, 0.5, 0.5)
    specs = dict(SYN)
    specs[A4] = dict(SYN[A1])
    reg = {}
    for arm in (A1, A2, A3, A4, A5, A6, A7, A8):
        sp = specs[arm]
        arr = arrays[arm]
        shift = (0.5, 0.5, 0.5) if arm == A4 else (0.0, 0.0, 0.0)
        p = save_state(folder / f"{arm}.npz", arm, arr, lx_um=sp["lx"], cells=sp["cells"], shift=shift)
        res = bm.analyze_saved_state_npz(p)
        vl = {k: v for k, v in res.items() if k not in EXTRA_ANZ_KEYS}
        nx = sp["nx"]
        dx = 1.0 / nx
        zf = arr["z_floor_box"]
        lid = arr["z_after_load"]
        k = f32_floor_k(nx, zf)
        reg[arm] = dict(
            symbol=s0.ARMS[arm]["symbol"] if s0 else "",
            site=s0.ARMS[arm]["site"] if s0 else "",
            file=f"{arm}.npz",
            npz_sha256=sha256_file(p),
            nx=nx, ny=nx, cells_per_d_se=sp["cells"], box_um=[sp["lx"], sp["lx"], 0.75 * sp["lx"]],
            z_base_cells=sp["zb"], grid_origin_shift_dx=list(shift), k_floor_f32=k,
            nz_receipt=int(vl["vox_grid"][2]),
            nz_top_floor=int(math.floor((lid - zf) / dx)),
            nz_real_floor=int(round((lid - k * dx) / dx)),
            receipt=dict(
                z_floor_box=round(zf, 6), z_after_load_box=round(lid, 6),
                voxel_load={kk: vl[kk] for kk in C0_EXACT + ("tau2_bulk_fv", "sigma_se_rel_fv")},
                voxel_load_canon_sha256=canon_sha(vl),
            ),
        )
    return reg


def write_registry(reg, path):
    Path(path).write_text(json.dumps(reg, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return Path(path)


def run_tool(args, *, cwd=None, env=None):
    cmd = [sys.executable, "-B", str(_THIS_DIR / "suyoung_3d_wave1e_stage0.py")] + [str(a) for a in args]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd, env=env, timeout=900)
    return r.returncode, r.stdout, r.stderr


_SET = {}


def synthetic_set():
    """Build the synthetic set once per test process (needs the tool for symbol/site; tests call need_tool first)."""
    if "dir" not in _SET:
        tmp = Path(tempfile.mkdtemp(prefix="w1e_s0_syn_"))
        reg = build_synthetic_set(tmp / "npz")
        _SET.update(dir=tmp, npz=tmp / "npz", reg=reg, reg_path=write_registry(reg, tmp / "registry.json"))
    return _SET


def tearDownModule():  # noqa: N802
    if "dir" in _SET:
        shutil.rmtree(_SET["dir"], ignore_errors=True)


# ---------------------------------------------------------------------------
# 1. Registry (real Wave 1E receipts) · geometry · plan
# ---------------------------------------------------------------------------
class TestRegistry(unittest.TestCase):
    def test_registry_matches_committed_receipts(self):
        need_tool(self)
        sums = {}
        for ln in (RECEIPT_DIR / "out" / "SHA256SUMS").read_text().splitlines():
            h, name = ln.split()
            sums[name.lstrip("./")] = h
        self.assertEqual(set(s0.ARMS), set(LABPC) | set(IBB))
        for arm in LABPC + IBB:
            d = json.loads((RECEIPT_DIR / "out" / f"{arm}.json").read_text())
            e = s0.ARMS[arm]
            vl = d["voxel_load"]
            self.assertEqual(e["file"], f"{arm}.npz")
            self.assertEqual(e["npz_sha256"], d["state_npz_sha256"], arm)
            self.assertEqual(e["npz_sha256"], sums[f"{arm}.npz"], arm)
            self.assertEqual(e["nx"], d["grid"][0])
            self.assertEqual(e["ny"], d["grid"][1])
            self.assertEqual(e["cells_per_d_se"], d["cells_per_d_se"])
            self.assertEqual(e["grid_origin_shift_dx"], d["grid_origin_shift_dx"])
            self.assertEqual(e["box_um"], d["box_um"])
            self.assertEqual(e["receipt"]["z_floor_box"], d["z_floor_box"])
            self.assertEqual(e["receipt"]["z_after_load_box"], d["z_after_load_box"])
            self.assertEqual(e["nz_receipt"], vl["vox_grid"][2])
            for k in C0_EXACT + ("tau2_bulk_fv", "sigma_se_rel_fv"):
                self.assertEqual(e["receipt"]["voxel_load"][k], vl[k], (arm, k))
            self.assertEqual(e["receipt"]["voxel_load_canon_sha256"], canon_sha(vl), arm)
            self.assertEqual(e["site"], "labpc" if arm in LABPC else "ibb")
        for arm in LABPC:  # VERIFY_WAVE1E_ARM records (npz 1-4 were checked against their JSON on 12-08)
            v = json.loads((RECEIPT_DIR / "verify" / f"{arm}.json").read_text())
            self.assertTrue(v["verified"])
            self.assertEqual(v["state_npz_sha256"], s0.ARMS[arm]["npz_sha256"])

    def test_float32_real_floor_and_windows(self):
        need_tool(self)
        cases = [(160, 4.0, 4), (160, 4.5, 4), (160, 4.25, 4), (160, 4.75, 4), (120, 3.0, 2), (200, 5.0, 5), (240, 6.0, 5)]
        for nx, zcells, k in cases:
            zf = zcells * (1.0 / nx)
            self.assertEqual(s0.f32_fixed_floor_k(nx, zf), k, (nx, zcells))
            self.assertEqual(f32_floor_k(nx, zf), k, (nx, zcells))
        expect = {A1: (4, 86, 86, 86), A2: (4, 86, 85, 86), A3: (5, 107, 106, 107), A4: (4, 86, 85, 86),
                  A5: (4, 85, 84, 85), A6: (4, 86, 85, 86), A7: (2, 66, 65, 67), A8: (4, 85, 84, 85)}
        for arm, (k, nzr, nzf, nzrf) in expect.items():
            e = s0.ARMS[arm]
            self.assertEqual((e["k_floor_f32"], e["nz_receipt"], e["nz_top_floor"], e["nz_real_floor"]), (k, nzr, nzf, nzrf), arm)
            zf = (float(e["z_base_cells"]) + float(e["grid_origin_shift_dx"][2])) * (1.0 / e["nx"])
            self.assertEqual(round(zf, 6), e["receipt"]["z_floor_box"], arm)
            self.assertEqual(s0.f32_fixed_floor_k(e["nx"], zf), k, arm)

    def test_case_plan_labpc_exact(self):
        need_tool(self)
        cases = s0.build_cases("labpc")
        ids = [c["case_id"] for c in cases]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual([c["case_id"] for c in cases[:4]], [f"C0__{a}" for a in (A1, A4, A2, A3)])
        kinds = {}
        for c in cases:
            kinds.setdefault(c["kind"], []).append(c)
        self.assertEqual(len(kinds["C0"]), 4)
        self.assertEqual(len(kinds["C1"]), 64)
        self.assertEqual(len(kinds["C1R"]), 1)
        self.assertEqual(len(kinds["C2"]), 2)
        self.assertEqual(len(kinds["C2X"]), 1)
        self.assertEqual(len(kinds["C3"]), 8)
        self.assertNotIn("C2P", kinds)
        self.assertEqual(sum(1 for c in cases if c["same_as"] is None), 72)
        offs = ("0", "0.25", "0.5", "0.75")
        for a in (A1, A2, A3, A4):
            got = sorted((c["shift_xy_dx"][0], c["shift_xy_dx"][1]) for c in kinds["C1"] if c["arm"] == a)
            self.assertEqual(got, sorted((x, y) for x in offs for y in offs))
            zero = [c for c in kinds["C1"] if c["arm"] == a and c["shift_xy_dx"] == ["0", "0"]]
            self.assertEqual(zero[0]["same_as"], f"C0__{a}")
            for c in kinds["C1"]:
                if c["arm"] == a:
                    self.assertEqual(c["window"]["rule"], "receipt")
        c1r = kinds["C1R"][0]
        self.assertEqual((c1r["arm"], c1r["shift_xy_dx"]), (A1, ["1", "1"]))
        c2 = {c["arm"]: c for c in kinds["C2"]}
        self.assertEqual(c2[A1]["window"], dict(rule="partner", partner=A4, z0_cells="4.5", nz=86))
        self.assertEqual(c2[A4]["window"], dict(rule="partner", partner=A1, z0_cells="4", nz=86))
        self.assertEqual(c2[A1]["shift_xy_dx"], ["0", "0"])
        c2x = kinds["C2X"][0]
        self.assertEqual((c2x["arm"], c2x["shift_xy_dx"]), (A4, ["-0.5", "-0.5"]))
        self.assertEqual(c2x["window"], c2[A4]["window"])
        c3 = {(c["arm"], c["window"]["rule"]): c for c in kinds["C3"]}
        exp = {A1: (86, 87, "plus1"), A2: (85, 86, "floor"), A3: (106, 107, "floor"), A4: (85, 86, "floor")}
        for a, (nf, np1, computed) in exp.items():
            self.assertEqual(c3[(a, "top_floor")]["window"]["nz"], nf)
            self.assertEqual(c3[(a, "top_floor_plus1")]["window"]["nz"], np1)
            if computed == "floor":
                self.assertIsNone(c3[(a, "top_floor")]["same_as"])
                self.assertEqual(c3[(a, "top_floor_plus1")]["same_as"], f"C0__{a}")
            else:
                self.assertEqual(c3[(a, "top_floor")]["same_as"], f"C0__{a}")
                self.assertIsNone(c3[(a, "top_floor_plus1")]["same_as"])

    def test_case_plan_ibb_exact(self):
        need_tool(self)
        cases = s0.build_cases("ibb")
        self.assertEqual([c["case_id"] for c in cases[:4]], [f"C0__{a}" for a in IBB])
        kinds = {}
        for c in cases:
            kinds.setdefault(c["kind"], []).append(c)
        self.assertEqual(sorted(kinds), ["C0", "C2P", "C3"])
        self.assertEqual(len(kinds["C3"]), 8)
        c2p = kinds["C2P"][0]
        self.assertEqual(c2p["arm"], A7)
        self.assertEqual(c2p["window"], dict(rule="real_floor", z0_cells="2", nz=67))
        self.assertEqual(sum(1 for c in cases if c["same_as"] is None), 9)
        self.assertEqual(s0.build_analyze_cases("ibb"), [])

    def test_analyze_state_12_exact(self):
        need_tool(self)
        runs = s0.build_analyze_cases("labpc")
        self.assertEqual(len(runs), 12)
        want = [(a, tag) for a in (A1, A2, A3, A4) for tag in ("rgb0", "rasr3e6_sig03", "rasr3e6_sig10")]
        self.assertEqual([(r["arm"], r["tag"]) for r in runs], want)
        for r in runs:
            self.assertEqual(r["kind"], "C4")
            self.assertEqual(r["argv_tail"], C4_TAILS[r["tag"]])
            self.assertEqual(r["out_name"], f"anz_{r['arm']}_{r['tag']}.json")
            self.assertEqual(r["case_id"], f"C4__{r['arm']}__{r['tag']}")

    def test_registration_doc_pins(self):
        need_tool(self)
        self.assertTrue(REG_DOC.exists(), "registration document missing")
        txt = REG_DOC.read_text(encoding="utf-8")
        self.assertIn(s0.registry_sha256(s0.ARMS), txt)
        self.assertIn(s0.case_plan_sha256(), txt)
        self.assertIn(sha256_file(_THIS_DIR / "suyoung_3d_wave1e_stage0.py"), txt)
        for arm in LABPC + IBB:
            self.assertIn(s0.ARMS[arm]["npz_sha256"], txt)
        self.assertIn("결과 0 건", txt)
        for h in PRODUCER_SHA.values():
            self.assertIn(h, txt)
        # repo hygiene: no backticked sha256 values
        self.assertIsNone(re.search(r"`[0-9a-f]{64}`", txt))

    def test_producer_pin(self):
        need_tool(self)
        self.assertEqual(s0.PRODUCER_SHA256, PRODUCER_SHA)
        for name, h in PRODUCER_SHA.items():
            self.assertEqual(sha256_file(_THIS_DIR / name), h, name)


# ---------------------------------------------------------------------------
# 2. Core computations on synthetic states
# ---------------------------------------------------------------------------
class TestCompute(unittest.TestCase):
    def setUp(self):
        need_tool(self)
        self.S = synthetic_set()

    def _state(self, arm):
        return s0.load_state(self.S["npz"] / f"{arm}.npz", arm, arms=self.S["reg"])

    def _case(self, arm, kind="C1", shift=("0", "0"), window=None):
        return dict(case_id=f"T__{arm}__{kind}", kind=kind, arm=arm, shift_xy_dx=list(shift),
                    window=window or dict(rule="receipt"), same_as=None)

    def test_c0_equals_analyze_state(self):
        for arm in (A1, A3, A4, A7):
            st = self._state(arm)
            got = s0.run_case(st, self._case(arm, "C0"))["metrics"]
            ref = bm.analyze_saved_state_npz(self.S["npz"] / f"{arm}.npz")
            ref = {k: v for k, v in ref.items() if k not in EXTRA_ANZ_KEYS}
            self.assertEqual(canon_sha(got), canon_sha(ref), arm)
            chk = s0.compare_c0(got, self.S["reg"][arm])
            self.assertTrue(chk["pass"], (arm, chk))
            self.assertTrue(chk["full_canon_match"])

    def test_one_cell_shift_is_np_roll_bit_for_bit(self):
        st = self._state(A1)
        r0 = s0.run_case(st, self._case(A1, "C0"), keep_vox=True)
        for sx, sy in (("1", "0"), ("0", "1"), ("1", "1"), ("-1", "0")):
            r1 = s0.run_case(st, self._case(A1, "C1R", (sx, sy)), keep_vox=True)
            want = np.roll(np.roll(r0["vox"], int(sx), axis=0), int(sy), axis=1)
            self.assertTrue(np.array_equal(r1["vox"], want), (sx, sy))
            for k in ("tau2_bulk_fv", "sigma_se_rel_fv", "phi_se_voxel", "phi_am_voxel", "eps_z_10bins", "a_real_over_a_am"):
                self.assertEqual(r1["metrics"][k], r0["metrics"][k], (sx, sy, k))
            rc = s0.roll_check(r0["vox"], r1["vox"], r0["metrics"], r1["metrics"], (int(sx), int(sy)))
            self.assertEqual(rc["status"], "EXACT")

    def test_roll_check_rule(self):
        vox0 = np.zeros((32, 32, 20), dtype=np.uint8)
        vox0[::3, ::2, ::5] = 6
        m = dict(tau2_bulk_fv=1.2345, sigma_se_rel_fv=0.123456)
        rolled = np.roll(np.roll(vox0, 1, axis=0), 1, axis=1)
        self.assertEqual(s0.roll_check(vox0, rolled, m, dict(m), (1, 1))["status"], "EXACT")
        one = rolled.copy()
        one.flat[7] = 2
        self.assertEqual(s0.roll_check(vox0, one, m, dict(m), (1, 1))["status"], "FAIL")  # 1/20480 > 1e-5
        big = np.zeros((160, 160, 86), dtype=np.uint8)
        big[::7, ::3, ::2] = 6
        rb = np.roll(np.roll(big, 1, axis=0), 1, axis=1)
        few = rb.copy()
        few.flat[:20] = 2 + few.flat[:20]
        self.assertEqual(s0.roll_check(big, few, m, dict(m), (1, 1))["status"], "WITHIN_TOL")  # 20 / 2.2 M <= 1e-5
        far = dict(m, tau2_bulk_fv=1.2347)
        self.assertEqual(s0.roll_check(big, rb, m, far, (1, 1))["status"], "FAIL")
        near = dict(m, tau2_bulk_fv=1.2346)
        self.assertEqual(s0.roll_check(big, rb, m, near, (1, 1))["status"], "WITHIN_TOL")

    def test_shift_moves_every_point_set_and_keeps_ids(self):
        st = self._state(A1)
        inp = s0.prepare_inputs(st, ("0.25", "0.5"))
        dx = 1.0 / 32
        for key in ("se_pts", "am_pts", "am_c"):
            a0 = np.asarray(st[key], dtype=np.float64)
            a1 = np.asarray(inp[key], dtype=np.float64)
            self.assertTrue(np.array_equal(a1[:, 0], (a0[:, 0] + 0.25 * dx) % 1.0), key)
            self.assertTrue(np.array_equal(a1[:, 1], (a0[:, 1] + 0.5 * dx) % 1.0), key)
            self.assertTrue(np.array_equal(a1[:, 2], a0[:, 2]), key)
        self.assertTrue(np.array_equal(inp["se_gids"], st["se_gids"]))
        self.assertTrue(np.array_equal(inp["am_gids"], st["am_gids"]))
        zero = s0.prepare_inputs(st, ("0", "0"))
        self.assertIs(zero["se_pts"], st["se_pts"])  # no shift = the arrays ANALYZE_STATE passes, untouched
        self.assertIs(zero["am_pts"], st["am_pts"])

    def test_window_move_shifts_bottom_and_top_bins(self):
        # bed with an empty half cell at the bottom of the nominal window [z_floor, z_floor + 0.5 dx)
        tmp = self.S["dir"] / "void"
        arr = make_state_arrays(32, 4, 18.05, 77, z_lo_cells=4.0, void_cells=(4.0, 4.5))
        p = save_state(tmp / f"{A1}.npz", A1, arr, lx_um=4.0, cells=8)
        st = s0.load_state(p, A1, arms=None, check_registry=False)
        base = s0.run_case(st, self._case(A1, "C0"))["metrics"]
        up = s0.run_case(st, self._case(A1, "C2", window=dict(rule="partner", partner=A4, z0_cells="4.5",
                                                              nz=base["vox_grid"][2])))["metrics"]
        self.assertEqual(up["vox_grid"][2], base["vox_grid"][2])
        self.assertLess(up["eps_z_10bins"][0], base["eps_z_10bins"][0] - 0.05)  # cut the empty half cell
        self.assertGreater(up["eps_z_10bins"][-1], base["eps_z_10bins"][-1])   # top moves above the bed
        same = s0.run_case(st, self._case(A1, "C2", window=dict(rule="partner", partner=A4, z0_cells="4",
                                                                nz=base["vox_grid"][2])))["metrics"]
        self.assertEqual(canon_sha(same), canon_sha(base))  # z0 = nominal floor -> identical to C0
        down = s0.run_case(st, self._case(A1, "C2P", window=dict(rule="real_floor", z0_cells="3",
                                                                 nz=base["vox_grid"][2] + 1)))["metrics"]
        self.assertEqual(down["vox_grid"][2], base["vox_grid"][2] + 1)
        self.assertGreater(down["eps_z_10bins"][0], up["eps_z_10bins"][0])

    def test_window_nz_mismatch_fails_closed(self):
        st = self._state(A1)
        with self.assertRaises(s0.WindowMismatch):
            s0.run_case(st, self._case(A1, "C3", window=dict(rule="top_floor", nz=2)))  # producer max(4, ..) clamps

    def test_metadata_mismatch_refused(self):
        reg = json.loads(json.dumps(self.S["reg"]))
        reg[A1]["k_floor_f32"] = 3
        with self.assertRaises(s0.InputMismatch):
            s0.load_state(self.S["npz"] / f"{A1}.npz", A1, arms=reg)
        reg = json.loads(json.dumps(self.S["reg"]))
        reg[A1]["receipt"]["z_after_load_box"] += 1e-3
        with self.assertRaises(s0.InputMismatch):
            s0.load_state(self.S["npz"] / f"{A1}.npz", A1, arms=reg)
        with self.assertRaises(s0.InputMismatch):  # arm name inside the npz must be the registered one
            s0.load_state(self.S["npz"] / f"{A2}.npz", A1, arms=self.S["reg"])
        # the pre-run (login node) check reads only the small members and still refuses the same mismatches
        light = s0.load_state(self.S["npz"] / f"{A1}.npz", A1, arms=self.S["reg"], light=True)
        self.assertNotIn("se_pts", light)
        self.assertNotIn("am_pts", light)
        with self.assertRaises(s0.InputMismatch):
            s0.load_state(self.S["npz"] / f"{A2}.npz", A1, arms=self.S["reg"], light=True)
        with self.assertRaises(s0.InputMismatch):
            s0.load_state(self.S["npz"] / f"{A1}.npz", A1, arms=reg, light=True)

    def test_c0_reproduction_rule(self):
        reg = self.S["reg"][A1]
        st = self._state(A1)
        m = s0.run_case(st, self._case(A1, "C0"))["metrics"]
        self.assertTrue(s0.compare_c0(m, reg)["pass"])
        m2 = dict(m, tau2_bulk_fv=round(m["tau2_bulk_fv"] + 0.0001, 4))
        r2 = s0.compare_c0(m2, reg)
        self.assertTrue(r2["pass"])
        self.assertFalse(r2["full_canon_match"])
        m3 = dict(m, tau2_bulk_fv=round(m["tau2_bulk_fv"] + 0.0002, 4))
        self.assertFalse(s0.compare_c0(m3, reg)["pass"])
        m4 = dict(m, phi_se_voxel=round(m["phi_se_voxel"] + 0.00001, 5))
        self.assertFalse(s0.compare_c0(m4, reg)["pass"])
        m5 = dict(m, tau2_bulk_fv=None)
        self.assertFalse(s0.compare_c0(m5, reg)["pass"])
        m6 = dict(m, sigma_se_rel_fv=round(m["sigma_se_rel_fv"] + 0.000002, 6))
        self.assertFalse(s0.compare_c0(m6, reg)["pass"])

    def test_share_split_identity_on_ideal_shift_pair(self):
        # arm 4 = arm 1 moved by exactly (+1/2, +1/2) dx: dynamics share 0 and xy interaction 0, exactly
        def tau(case):
            st = self._state(case["arm"])
            return s0.run_case(st, case)["metrics"]["tau2_bulk_fv"]
        plan = {c["case_id"]: c for c in s0.build_cases("labpc", arms=self.S["reg"])}
        t = dict(
            T1=tau(plan[f"C0__{A1}"]), T4=tau(plan[f"C0__{A4}"]),
            T4w=tau(plan[f"C2__{A4}__window_of_{A1}"]),
            T4wx=tau(plan[f"C2X__{A4}__window_of_{A1}__xy_-0.5_-0.5"]),
            T1w=tau(plan[f"C2__{A1}__window_of_{A4}"]),
            T1x=tau(plan[f"C1__{A1}__xy_0.5_0.5"]),
        )
        sh = s0.shares_and_route(t)
        self.assertEqual(Decimal(str(sh["dynamics_share"])), Decimal("0"))
        self.assertEqual(Decimal(str(sh["interaction_xy"])), Decimal("0"))
        tot = Decimal(str(sh["window_share"])) + Decimal(str(sh["xy_share"])) + Decimal(str(sh["dynamics_share"]))
        self.assertEqual(tot, Decimal(str(sh["delta_total"])))
        self.assertIn(sh["route_label"], (s0.ROUTE_II_LEAN, s0.ROUTE_I, s0.ROUTE_I_OR_II_FIRST_AUTHOR))

    def test_route_rule_fixed(self):
        base = dict(T1=7.3205, T1w=7.0, T1x=7.25)
        # T4 - T1 = -0.4371 (the Wave 1E pair) · window share = T4 - T4w
        cases = [
            (dict(T4=6.8834, T4w=7.2, T4wx=7.3), s0.ROUTE_II_LEAN),        # |S_win| 0.3166 >= 0.21855
            (dict(T4=6.8834, T4w=7.10195, T4wx=7.3), s0.ROUTE_II_LEAN),    # |S_win| = 0.21855 exactly (>=)
            (dict(T4=6.8834, T4w=7.1019, T4wx=7.3), s0.ROUTE_I),           # just below 1/2 · |S_xy| 0.1981 > |S_dyn| 0.0205
            (dict(T4=6.8834, T4w=6.95, T4wx=7.0), s0.ROUTE_I_OR_II_FIRST_AUTHOR),  # |S_xy| 0.05 < |S_dyn| 0.3205
            (dict(T4=6.8834, T4w=7.0, T4wx=7.16025), s0.ROUTE_I_OR_II_FIRST_AUTHOR),  # tie |S_xy| = |S_dyn| -> first author
            (dict(T4=6.8834, T4w=6.5, T4wx=7.3), s0.ROUTE_II_LEAN),        # opposite sign, |S_win| 0.3834 -> still (ii)
        ]
        for extra, label in cases:
            sh = s0.shares_and_route(dict(base, **extra))
            self.assertEqual(sh["route_label"], label, (extra, sh))
            tot = Decimal(str(sh["window_share"])) + Decimal(str(sh["xy_share"])) + Decimal(str(sh["dynamics_share"]))
            self.assertEqual(tot, Decimal(str(sh["delta_total"])))
            self.assertEqual(Decimal(str(sh["delta_total"])), Decimal("6.8834") - Decimal("7.3205"))
        sh = s0.shares_and_route(dict(base, T4=6.8834, T4w=None, T4wx=7.3))
        self.assertEqual(sh["route_label"], s0.NO_DECISION_TECH)
        sh = s0.shares_and_route(dict(base, T4=7.3205, T4w=7.2, T4wx=7.3))
        self.assertEqual(sh["route_label"], s0.NO_DECISION_TECH)  # delta_total = 0
        sh = s0.shares_and_route(dict(base, T4=6.8834, T4w=7.2, T4wx=7.3), tech_reasons=["roll_check_fail"])
        self.assertEqual(sh["route_label"], s0.NO_DECISION_TECH)
        self.assertEqual(s0.ROUTE_WINDOW_FRACTION, Decimal("0.5"))

    def test_error_messages_lose_absolute_folders(self):
        msg = s0._scrub("cannot open /data/a/b/npz/x.npz under /data/a/out", ("/data/a/b/npz", "<npz>"), ("/data/a/out", "<out>"))
        self.assertEqual(msg, "cannot open <npz>/x.npz under <out>")
        home = os.path.expanduser("~")
        if home not in ("", "/"):
            self.assertNotIn(home + "/", s0._scrub(f"{home}/w1e_stage0_labpc/cases"))

    def test_route_blocking_flags(self):
        # only flags on the six share cases, the roll check, the inputs and C0-vs-CLI block the route rule
        flags = [f"analyze_state_rc_1:C4__{A1}__rasr3e6_sig10", f"case_error:C1__{A2}__xy_0.25_0", "roll_check_fail",
                 f"fv_not_converged:C2__{A4}__window_of_{A1}", f"case_error:C1__{A1}__xy_0.5_0.5",
                 f"npz_changed_during_run:{A3}", f"c0_vs_analyze_state_rgb0_differs:{A2}"]
        self.assertEqual(s0.route_relevant_flags(flags), flags[2:])

    def test_c1_summary(self):
        offs = ("0", "0.25", "0.5", "0.75")
        res = {}
        vals = iter(np.linspace(7.0, 7.5, 16))
        for x in offs:
            for y in offs:
                t = round(float(next(vals)), 4)
                res[(x, y)] = dict(tau2_bulk_fv=t, phi_se_voxel=0.3, sigma_se_rel_fv=round(0.3 / t, 6))
        s = s0.c1_summary(res)
        taus = [res[(x, y)]["tau2_bulk_fv"] for x in offs for y in offs]
        self.assertEqual(s["tau2_by_offset"], taus)
        self.assertAlmostEqual(s["min"], min(taus))
        self.assertAlmostEqual(s["max"], max(taus))
        self.assertAlmostEqual(s["arith_mean"], round(float(np.mean(taus)), 6))
        self.assertAlmostEqual(s["geom_mean"], round(float(np.exp(np.mean(np.log(taus)))), 6))
        self.assertAlmostEqual(s["spread_rel"], round((max(taus) - min(taus)) / float(np.mean(taus)), 6))
        self.assertEqual(Decimal(str(s["half_half_minus_origin"])), Decimal(str(res[("0.5", "0.5")]["tau2_bulk_fv"])) - Decimal(str(taus[0])))
        res[("0.25", "0.75")]["tau2_bulk_fv"] = None
        self.assertEqual(s0.c1_summary(res)["status"], "NON_PERCOLATING_OFFSET")


# ---------------------------------------------------------------------------
# 3. CLI end to end (synthetic set · override registry = test only)
# ---------------------------------------------------------------------------
def _run_site(site, out, *extra, reg=True):
    S = synthetic_set()
    args = ["RUN", "--site", site, "--npz-search", S["npz"], "--out-dir", out]
    if reg:
        args += ["--registry-json", S["reg_path"]]
    return run_tool(args + list(extra))


class TestCli(unittest.TestCase):
    """One full lab PC run and one ibb run per class (synthetic set · override registry = test only)."""

    @classmethod
    def setUpClass(cls):
        cls.base = None
        if s0 is None:
            return
        cls.S = synthetic_set()
        cls.base = Path(tempfile.mkdtemp(prefix="w1e_s0_cli_"))
        cls.lab = (cls.base / "lab",) + _run_site("labpc", cls.base / "lab")
        cls.ibb = (cls.base / "ibb",) + _run_site("ibb", cls.base / "ibb")

    @classmethod
    def tearDownClass(cls):
        if cls.base is not None:
            shutil.rmtree(cls.base, ignore_errors=True)

    def setUp(self):
        need_tool(self)
        self.tmp = Path(tempfile.mkdtemp(prefix="w1e_s0_cli1_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run(self, site, out, *extra, reg=True):
        return _run_site(site, out, *extra, reg=reg)

    def test_labpc_end_to_end_screen_and_receipt(self):
        out, rc, so, se = self.lab
        self.assertEqual(rc, 0, so + se)
        self.assertEqual(se, "")
        self.assertEqual(screen_lines_ok(so), [])
        last = so.strip().splitlines()[-1]
        rec_path = out / "stage0_labpc_receipt.json"
        self.assertEqual(last.split("sha256=")[1], sha256_file(rec_path))
        self.assertIsNone(re.search(r"\d\.\d{3,}", so))  # no measured value on screen
        rec = json.loads(rec_path.read_text(encoding="utf-8"))
        self.assertEqual(rec["status"], "DONE")
        self.assertTrue(rec["registry_overridden"])
        self.assertEqual(rec["label"], s0.TEST_LABEL)
        self.assertEqual(rec["rc"], 0)
        self.assertEqual(len(rec["analyze_state"]), 12)
        self.assertTrue(all(r["rc"] == 0 for r in rec["analyze_state"]))
        self.assertTrue(all(v["pass"] for v in rec["checks"]["c0_reproduction"].values()))
        self.assertTrue(all(v["equal"] for v in rec["checks"]["c0_vs_analyze_state_rgb0"].values()))
        self.assertEqual(rec["checks"]["roll"]["status"], "EXACT")
        self.assertEqual(Decimal(str(rec["derived"]["shares"]["dynamics_share"])), Decimal("0"))
        self.assertEqual(len([r for r in rec["results"] if r["computed"]]), 72)
        for r in rec["results"]:
            self.assertIn(r["case_id"], {c["case_id"] for c in s0.build_cases("labpc", arms=self.S["reg"])})
        txt = rec_path.read_text(encoding="utf-8")
        self.assertNotIn(str(self.base), txt)  # no absolute path of the machine in the returned file
        self.assertNotIn(str(self.S["dir"]), txt)
        self.assertNotIn(os.path.expanduser("~"), txt)
        for f in rec["inputs"]:
            self.assertTrue(f["sha256_ok"])
            self.assertEqual(f["sha256"], f["sha256_after"])
        # receipt-rule pairs reproduce the plain |a-b|/ref of the C0 values (evaluator conventions)
        t1 = Decimal(str(rec["derived"]["tau2_by_rule"]["receipt"][A1]))
        t2 = Decimal(str(rec["derived"]["tau2_by_rule"]["receipt"][A2]))
        self.assertEqual(rec["derived"]["pairs"]["receipt"]["qs"], round(float(abs(t1 - t2) / t2), 6))

    def test_resume_reuses_bound_cases(self):
        out = self.tmp / "out"
        shutil.copytree(self.lab[0], out)
        first = json.loads((out / "stage0_labpc_receipt.json").read_text())
        victim = out / "cases" / f"C1__{A2}__xy_0.25_0.75.json"
        d = json.loads(victim.read_text())
        d["binding"]["npz_sha256"] = "0" * 64  # a foreign binding must not be reused
        victim.write_text(json.dumps(d))
        rc, so, se = self._run("labpc", out)
        self.assertEqual(rc, 0, so + se)
        self.assertEqual(screen_lines_ok(so), [])
        second = json.loads((out / "stage0_labpc_receipt.json").read_text())
        reused = {r["case_id"]: r["reused"] for r in second["results"] if r["computed"]}
        self.assertFalse(reused[f"C1__{A2}__xy_0.25_0.75"])
        self.assertEqual(sum(1 for v in reused.values() if v), 71)
        self.assertTrue(all(r["reused"] for r in second["analyze_state"]))
        strip = lambda rr: {r["case_id"]: r["metrics"] for r in rr["results"]}  # noqa: E731
        self.assertEqual(strip(first), strip(second))

    def test_ibb_end_to_end(self):
        out, rc, so, se = self.ibb
        self.assertEqual(rc, 0, so + se)
        self.assertEqual(se, "")
        self.assertEqual(screen_lines_ok(so), [])
        rec = json.loads((out / "stage0_ibb_receipt.json").read_text())
        self.assertEqual(rec["analyze_state"], [])
        self.assertEqual(len([r for r in rec["results"] if r["computed"]]), 9)
        c2p = [r for r in rec["results"] if r["kind"] == "C2P"][0]
        self.assertEqual(c2p["metrics"]["vox_grid"][2], self.S["reg"][A7]["nz_real_floor"])

    def test_sha256_mismatch_refused(self):
        bad_dir = self.tmp / "npz_bad"
        shutil.copytree(self.S["npz"], bad_dir)
        p = bad_dir / f"{A4}.npz"
        b = bytearray(p.read_bytes())
        b[-3] ^= 0x01
        p.write_bytes(bytes(b))
        out = self.tmp / "out_bad"
        rc, so, se = run_tool(["RUN", "--site", "labpc", "--npz-search", bad_dir, "--out-dir", out,
                               "--registry-json", self.S["reg_path"]])
        self.assertEqual(rc, s0.RC_REFUSED, so + se)
        self.assertEqual(screen_lines_ok(so + se), [])
        self.assertIn(f"STAGE0 STOP rc={s0.RC_REFUSED} code=npz_sha256_mismatch arm={A4}", so)
        self.assertFalse((out / "cases").exists())
        rec = json.loads((out / "stage0_labpc_receipt.json").read_text())
        self.assertEqual(rec["status"], "REFUSED")
        self.assertEqual(rec["results"], [])

    def test_real_registry_refuses_synthetic_files(self):
        out = self.tmp / "out_real"
        rc, so, se = self._run("labpc", out, reg=False)
        self.assertEqual(rc, s0.RC_REFUSED)
        self.assertEqual(screen_lines_ok(so + se), [])
        self.assertIn("code=npz_sha256_mismatch", so)

    def test_missing_npz_refused(self):
        empty = self.tmp / "empty"
        empty.mkdir()
        rc, so, se = run_tool(["RUN", "--site", "ibb", "--npz-search", empty, "--out-dir", self.tmp / "o",
                               "--registry-json", self.S["reg_path"]])
        self.assertEqual(rc, s0.RC_REFUSED)
        self.assertIn("code=npz_missing", so)
        self.assertEqual(screen_lines_ok(so + se), [])

    def test_check_only(self):
        out = self.tmp / "out_chk"
        rc, so, se = self._run("ibb", out, "--check-only")
        self.assertEqual(rc, 0, so + se)
        self.assertIn("STAGE0 npz 4/4 ok", so)
        self.assertIn("STAGE0 check ok", so)
        self.assertEqual(screen_lines_ok(so), [])
        self.assertFalse((out / "cases").exists())

    def test_find_npz_by_name_and_sha(self):
        root = self.tmp / "tree"
        (root / "a" / "b").mkdir(parents=True)
        (root / "c").mkdir()
        shutil.copy(self.S["npz"] / f"{A1}.npz", root / "a" / "b" / f"{A1}.npz")
        (root / "c" / f"{A1}.npz").write_bytes(b"decoy")
        shutil.copy(self.S["npz"] / f"{A2}.npz", root / "c" / f"{A2}.npz")
        found, diag = s0.find_npz(root, "labpc", arms=self.S["reg"])
        self.assertEqual(found[A1].name, f"{A1}.npz")
        self.assertEqual(sha256_file(found[A1]), self.S["reg"][A1]["npz_sha256"])
        self.assertEqual(diag[A1]["n_name_matches"], 2)
        self.assertEqual(diag[A1]["n_sha256_matches"], 1)
        self.assertIn(A2, found)
        self.assertNotIn(A3, found)
        self.assertEqual(diag[A3]["n_name_matches"], 0)

    def test_report_merge(self):
        out_l, out_i = self.lab[0], self.ibb[0]
        self.assertEqual(self.lab[1], 0)
        self.assertEqual(self.ibb[1], 0)
        lab = json.loads((out_l / "stage0_labpc_receipt.json").read_text())
        ibb = json.loads((out_i / "stage0_ibb_receipt.json").read_text())
        rep = s0.derive_report(lab, ibb, arms=self.S["reg"])
        self.assertEqual(rep["status"], "OK", rep.get("refusal"))
        import suyoung_3d_wave1e as w1e  # evaluator statistics (same function the gate used)
        taus = [Decimal(str(lab["derived"]["tau2_by_rule"]["receipt"][A1])),
                Decimal(str(ibb["derived"]["tau2_by_rule"]["receipt"][A5])),
                Decimal(str(ibb["derived"]["tau2_by_rule"]["receipt"][A6]))]
        self.assertEqual(rep["seeds"]["receipt"]["stats"], w1e._stats([float(t) for t in taus]))
        tl = rep["three_level_tau2"]["real_floor"]
        t6 = Decimal(str(ibb["derived"]["tau2_by_rule"]["real_floor"][A7]))
        t8 = Decimal(str(lab["derived"]["tau2_by_rule"]["receipt"][A1]))
        t10 = Decimal(str(lab["derived"]["tau2_by_rule"]["receipt"][A3]))
        self.assertEqual(Decimal(str(tl["d_6_8"])), t8 - t6)
        self.assertEqual(Decimal(str(tl["d_8_10"])), t10 - t8)
        self.assertEqual(tl["ratio_R"], round(float(abs(t8 - t6) / abs(t10 - t8)), 6))
        # the CLI refuses receipts made with an overridden (test) registry
        rc, so, se = run_tool(["REPORT", "--labpc", out_l / "stage0_labpc_receipt.json",
                               "--ibb", out_i / "stage0_ibb_receipt.json", "--out", self.tmp / "rep.json"])
        self.assertEqual(rc, s0.RC_REFUSED)
        self.assertEqual(screen_lines_ok(so + se), [])


# ---------------------------------------------------------------------------
# 4. Run blocks (lab PC · ibb)
# ---------------------------------------------------------------------------
BANG = chr(33)


class TestBlocks(unittest.TestCase):
    def setUp(self):
        need_tool(self)
        self.assertIsNotNone(mkb, "scripts/make_suyoung_3d_wave1e_stage0_blocks.py is missing")

    def test_blocks_in_sync(self):
        r = subprocess.run([sys.executable, "-B", str(_THIS_DIR / "make_suyoung_3d_wave1e_stage0_blocks.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_labpc_block_pins_and_shape(self):
        txt = LABPC_BLOCK.read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("#" + BANG + "/bin/bash\n"))
        self.assertIn(sha256_file(_THIS_DIR / "suyoung_3d_wave1e_stage0.py"), txt)
        for h in PRODUCER_SHA.values():
            self.assertIn(h, txt)
        self.assertIn("RUN --site labpc", txt)
        self.assertNotIn("--registry-json", txt)
        self.assertNotIn(BANG, txt.split("\n", 1)[1])
        self.assertNotIn("\t", txt)
        self.assertNotIn("\r", txt)

    def test_ibb_block_lint(self):
        txt = IBB_BLOCK.read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("set +H\n"))
        self.assertNotIn(BANG, txt)
        self.assertNotIn("\t", txt)
        self.assertNotIn("\r", txt)
        self.assertTrue(txt.endswith("\n"))
        self.assertNotIn("--registry-json", txt)
        plain = mkb.block_without_payload(txt)  # the base64 tool payload is checked through the tool file below
        tool_src = (_THIS_DIR / "suyoung_3d_wave1e_stage0.py").read_text(encoding="utf-8")
        for pat in (r"\b\d{1,3}(?:\.\d{1,3}){3}\b", r"/home/", r"/Users/", r"/lustre/", r"/root/",
                    r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", r"\bport\s*\d", r"https?://"):
            self.assertIsNone(re.search(pat, plain, re.I), pat)
            self.assertIsNone(re.search(pat, tool_src, re.I), ("tool", pat))
            self.assertIsNone(re.search(pat, LABPC_BLOCK.read_text(encoding="utf-8"), re.I), ("labpc", pat))
        job = mkb.extract_job_script(txt)
        self.assertIn("#SBATCH --partition=cpu", job)
        self.assertIn("#SBATCH --qos=cpu-60", job)
        m = re.search(r"#SBATCH --cpus-per-task=(\d+)", job)
        self.assertTrue(m and 1 <= int(m.group(1)) <= 4)
        self.assertIn("#SBATCH --job-name=w1e_stage0", job)
        self.assertIn("squeue", job)
        tool = mkb.extract_tool_bytes(txt)
        self.assertEqual(tool, (_THIS_DIR / "suyoung_3d_wave1e_stage0.py").read_bytes())
        gate = txt.rstrip("\n").splitlines()[-1]
        self.assertIn(hashlib.md5(job.encode("utf-8")).hexdigest(), gate)
        self.assertIn(hashlib.md5(tool).hexdigest(), gate)


def _fake_bin(folder, *, squeue_out="", squeue_rc=0):
    folder.mkdir(parents=True, exist_ok=True)
    scripts = {
        "squeue": f"#{BANG}/bin/bash\nprintf '%s' '{squeue_out}'\nexit {squeue_rc}\n",
        "sbatch": (f"#{BANG}/bin/bash\n"
                   "echo \"$@\" >> \"$HOME/sbatch_calls.txt\"\n"
                   "script=\"\"; for a in \"$@\"; do case \"$a\" in --*) ;; *) if [ -z \"$script\" ]; then script=$a; fi;; esac; done\n"
                   "mkdir -p logs\n"
                   "SLURM_JOB_ID=424242 SLURM_SUBMIT_DIR=$PWD bash \"$script\" job > logs/w1e_stage0_424242.out 2>&1\n"
                   "echo 424242\n"),
        "sacct": f"#{BANG}/bin/bash\necho '424242|COMPLETED|0:0|00:01:00'\n",
    }
    for name, body in scripts.items():
        p = folder / name
        p.write_text(body)
        p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return folder


class TestIbbBlockFakeSlurm(unittest.TestCase):
    """Paste the generated ibb block into bash with a fake HOME and fake squeue / sbatch / sacct."""

    def setUp(self):
        need_tool(self)
        self.assertIsNotNone(mkb, "block generator missing")
        self.S = synthetic_set()
        self.home = Path(tempfile.mkdtemp(prefix="w1e_s0_home_"))
        w1e = self.home / "suyoung3d_w1e_20261208"
        (w1e / "code" / "scripts").mkdir(parents=True)
        for name in PRODUCER_SHA:
            shutil.copy(_THIS_DIR / name, w1e / "code" / "scripts" / name)
        npz_dir = w1e / "out_wave1e_d84db0237_ibb"
        npz_dir.mkdir()
        for arm in IBB:
            shutil.copy(self.S["npz"] / f"{arm}.npz", npz_dir / f"{arm}.npz")
        venv = self.home / "gpu-venv" / "bin"
        venv.mkdir(parents=True)
        (venv / "python").symlink_to(sys.executable)

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def _env(self, **kw):
        fb = _fake_bin(self.home / "fakebin", **kw)
        env = dict(os.environ)
        env["HOME"] = str(self.home)
        env["USER"] = "tester"
        env["PATH"] = f"{fb}:{env.get('PATH', '')}"
        return env

    def _paste(self, block_text, env):
        p = self.home / "block.txt"
        p.write_text(block_text, encoding="utf-8")
        return subprocess.run(["bash", str(p)], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)

    def _test_block(self):
        pyv = "%d.%d." % sys.version_info[:2]
        return mkb.build_ibb_block(test_overrides=dict(registry_json=str(self.S["reg_path"]), exp_python_prefix=pyv,
                                                       exp_numpy=np.__version__))

    def test_committed_block_refuses_synthetic_npz(self):
        env = self._env()
        r = self._paste(IBB_BLOCK.read_text(encoding="utf-8"), env)
        self.assertIn("code=npz_sha256_mismatch", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)
        self.assertFalse((self.home / "sbatch_calls.txt").exists())

    def test_test_block_check_start_job(self):
        env = self._env()
        r = self._paste(self._test_block(), env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("점검 통과", r.stdout)
        tool = self.home / "suyoung3d_w1e_20261208" / "stage0" / "w1e_stage0_ibb.sh"
        r2 = subprocess.run(["bash", str(tool), "start"], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        calls = (self.home / "sbatch_calls.txt").read_text()
        self.assertEqual(len(calls.strip().splitlines()), 1)
        rec = self.home / "suyoung3d_w1e_20261208" / "stage0" / "out" / "stage0_ibb_receipt.json"
        self.assertTrue(rec.exists(), r2.stdout + r2.stderr)
        log = (self.home / "suyoung3d_w1e_20261208" / "stage0" / "logs" / "w1e_stage0_424242.out").read_text()
        tool_lines = [ln for ln in log.splitlines() if ln.startswith("STAGE0")]
        self.assertTrue(tool_lines)
        self.assertEqual(screen_lines_ok("\n".join(tool_lines)), [])
        self.assertIsNone(re.search(r"\d\.\d{3,}", log))
        self.assertIn(sha256_file(rec), log)
        r3 = subprocess.run(["bash", str(tool), "start"], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)
        self.assertNotEqual(r3.returncode, 0)  # a DONE receipt exists -> no second submission
        self.assertEqual(len((self.home / "sbatch_calls.txt").read_text().strip().splitlines()), 1)

    def test_same_name_job_blocks_submission(self):
        env = self._env(squeue_out="1|w1e_stage0|RUNNING|cpu-60|2")
        r = self._paste(self._test_block(), env)
        self.assertIn("같은 이름 잡 (w1e_stage0) 이 큐에 있음", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)
        tool = self.home / "suyoung3d_w1e_20261208" / "stage0" / "w1e_stage0_ibb.sh"
        r2 = subprocess.run(["bash", str(tool), "start"], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)
        self.assertNotEqual(r2.returncode, 0)
        self.assertFalse((self.home / "sbatch_calls.txt").exists())

    def test_squeue_failure_is_not_an_empty_queue(self):
        env = self._env(squeue_rc=1)
        r = self._paste(self._test_block(), env)
        self.assertIn("squeue 실패", r.stdout)
        tool = self.home / "suyoung3d_w1e_20261208" / "stage0" / "w1e_stage0_ibb.sh"
        r2 = subprocess.run(["bash", str(tool), "start"], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)
        self.assertNotEqual(r2.returncode, 0)
        self.assertFalse((self.home / "sbatch_calls.txt").exists())

    def test_broken_paste_does_nothing(self):
        env = self._env()
        txt = self._test_block()
        self.assertIn("#SBATCH --qos=cpu-60\n", txt)
        r = self._paste(txt.replace("#SBATCH --qos=cpu-60\n", "#SBATCH --qos=cpu-61\n", 1), env)
        self.assertIn("붙여넣기가 깨짐", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)
        self.assertNotIn("STAGE0", r.stdout)  # the tool was not even called


class TestLabpcBlock(unittest.TestCase):
    def setUp(self):
        need_tool(self)
        self.assertIsNotNone(mkb, "block generator missing")
        self.S = synthetic_set()
        self.tmp = Path(tempfile.mkdtemp(prefix="w1e_s0_lab_"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_committed_block_refuses_synthetic(self):
        r = subprocess.run(["bash", str(LABPC_BLOCK), str(self.S["npz"]), str(self.tmp / "out")],
                           capture_output=True, text=True, cwd=ROOT, timeout=900)
        self.assertEqual(r.returncode, s0.RC_REFUSED, r.stdout + r.stderr)
        self.assertIn("code=npz_sha256_mismatch", r.stdout)
        self.assertEqual(screen_lines_ok(r.stdout + r.stderr), [])

    def test_test_block_runs(self):
        txt = mkb.build_labpc_block(test_overrides=dict(registry_json=str(self.S["reg_path"])))
        p = LABPC_BLOCK.parent / "_test_stage0_labpc_block.sh"
        try:
            p.write_text(txt, encoding="utf-8")
            r = subprocess.run(["bash", str(p), str(self.S["npz"]), str(self.tmp / "out")],
                               capture_output=True, text=True, cwd=ROOT, timeout=900)
        finally:
            p.unlink(missing_ok=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(screen_lines_ok(r.stdout + r.stderr), [])
        self.assertTrue((self.tmp / "out" / "stage0_labpc_receipt.json").exists())

    def test_bad_folder(self):
        r = subprocess.run(["bash", str(LABPC_BLOCK), str(self.tmp / "nope")], capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(screen_lines_ok(r.stdout + r.stderr), [])


if __name__ == "__main__":
    unittest.main(verbosity=1)
