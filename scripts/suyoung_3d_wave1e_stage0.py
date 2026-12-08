#!/usr/bin/env python3
"""Suyoung 3D Wave 1E extended stage 0 — read-only CPU re-analysis of the saved Wave 1E state npz.

DEVELOPMENT_DATA_ONLY (physics_result=False, stage3_go=False, three_dimensional_go=False) · 개발 자료 · 판정 아님.
Registration (결과 0 건, written before any value): docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md
Plan: docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md section 3 (first author 12-08, Q1-Q14).

    python3 -B scripts/suyoung_3d_wave1e_stage0.py RUN --site labpc --npz-search FOLDER --out-dir FOLDER
    python3 -B scripts/suyoung_3d_wave1e_stage0.py RUN --site ibb   --npz-search FOLDER --out-dir FOLDER [--check-only]
    python3 -B scripts/suyoung_3d_wave1e_stage0.py REPORT --labpc RECEIPT --ibb RECEIPT --out FILE
    python3 -B scripts/suyoung_3d_wave1e_stage0.py CASES --site labpc|ibb      (the registered case table · no values)

What RUN does (nothing else):
  1. the producer files it imports must have the registered sha256 (suyoung_3d_am_benchmark.py = Wave 1E code);
  2. finds the registered npz of the site under FOLDER by file name AND sha256 (other files are never opened)
     and checks the npz metadata against the registry (arm name, grid, floor, lid, float32 real floor, windows);
  3. C0 (the ANALYZE_STATE call, in process) must reproduce the receipt voxel_load before anything else runs;
  4. rebuilds the voxel metrics for the registered cases by calling the producer's own
     compute_voxel_metrics_and_tau2 (no copy of any physics): C1 (x, y) offsets · C1R one-cell roll check ·
     C2 window swap · C2X · C2P real floor · C3 window top;
  5. runs the registered ANALYZE_STATE 12 through the producer CLI (subprocess, output files only);
  6. writes ONE JSON receipt (inputs, hashes, code sha256, versions, rc, all case metrics, derived tables).
The screen shows completion lines only (begin · npz ok · [k/N] done · STOP code · end rc + receipt sha256).
No value is printed.  No absolute path, host name or account is written to the receipt.

--registry-json is for the synthetic tests only: it replaces the registered npz table, labels the receipt
TEST_ONLY_NOT_STAGE0 and REPORT refuses such receipts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import subprocess
import sys
import time
import traceback
import warnings

import numpy as np

try:
    import resource
except ImportError:  # pragma: no cover - Linux / WSL only
    resource = None

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_am_benchmark as bm  # noqa: E402  (the producer · read-only use)
import suyoung_3d_stage4_dev as s3d  # noqa: E402,F401  (imported by the producer · pinned below)

# ---------------------------------------------------------------------------
# Registered contract (stage-0 registration · plan v2 section 3)
# ---------------------------------------------------------------------------
SCHEMA = "w1e_stage0_receipt_v1"
REPORT_SCHEMA = "w1e_stage0_report_v1"
LABEL = "DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014"
TEST_LABEL = "TEST_ONLY_NOT_STAGE0"
NUMBER_TAG = "개발 자료 · 단계 0 (CPU · GPU 0) · 판정 아님"
REGISTRATION_DOC = "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/stage0_registration_20261208.md"

# Producer bytes = Wave 1E (= Wave 1D producer d84db0237) · the analysis refuses any other producer
PRODUCER_SHA256 = {
    "suyoung_3d_am_benchmark.py": "3b0b47e4f43c6e4ee92d045eb506896c163aba6cd3edd92d7d1e07526c726107",
    "suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
}

A1 = "w1e_m3_mu25_v0025_8c_s101"
A2 = "w1e_m3_mu25_v00125_8c_s101"
A3 = "w1e_m3_mu25_v0025_10c_s101"
A4 = "w1e_m3_mu25_v0025_8c_sh05"
A5 = "w1e_m3_mu25_v0025_8c_s202"
A6 = "w1e_m3_mu25_v0025_8c_s303"
A7 = "w1e_m3_mu25_v0025_6c_s101"
A8 = "w1e_m3_mu00_v0025_8c_s101"


def _vl(vox_grid, phi_se, phi_am, eps, eps_z, filled, dx_um, tau2, sigma):
    return dict(vox_grid=vox_grid, tau_grid=list(vox_grid), phi_se_voxel=phi_se, phi_am_voxel=phi_am, eps_voxel=eps,
                eps_z_10bins=eps_z, se_percolating=True, fv_converged=True, se_grain_ids_valid=True,
                n_se_vox_gid_bspline_filled=filled, downsample_used=1, r_gb=0.0, dx_um=dx_um,
                tau2_bulk_fv=tau2, sigma_se_rel_fv=sigma)


def _arm(symbol, site, name, sha, nx, cells, z_base, shift, k_floor, nz_rec, nz_floor, nz_real, zf, zlid, vl, canon):
    return dict(symbol=symbol, site=site, file=f"{name}.npz", npz_sha256=sha, nx=nx, ny=nx, cells_per_d_se=cells,
                box_um=[20.0, 20.0, 18.0], z_base_cells=z_base, grid_origin_shift_dx=list(shift), k_floor_f32=k_floor,
                nz_receipt=nz_rec, nz_top_floor=nz_floor, nz_real_floor=nz_real,
                receipt=dict(z_floor_box=zf, z_after_load_box=zlid, voxel_load=vl, voxel_load_canon_sha256=canon))


# From the committed receipts docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out/<arm>.json
# (state_npz_sha256 · grid · floor · lid · voxel_load) — scripts/test_suyoung_3d_wave1e_stage0.py re-derives
# every value from those files.  k_floor_f32 = float32 replay of the producer floor BC (intake check K2).
ARMS = {
    A1: _arm("①", "labpc", A1, "7b2191348798f46a7332510369671553e0a80d6fcd4606e97a93adb05626f304", 160, 8, 4,
             (0.0, 0.0, 0.0), 4, 86, 86, 86, 0.025, 0.564464,
             _vl([160, 160, 86], 0.30237, 0.41937, 0.27826,
                 [0.3692, 0.2613, 0.2227, 0.2349, 0.2643, 0.2795, 0.2501, 0.2425, 0.2774, 0.3808], 3, 0.125, 7.3205, 0.041305),
             "12b3994ac0c28edeeb24adadde7322317df7fb4c1a021d006051c758204134c3"),
    A2: _arm("②", "labpc", A2, "bec1b5da9c09e3ccc3475bad007090fe9e5df872b8580a1813ab784bb1c3e69c", 160, 8, 4,
             (0.0, 0.0, 0.0), 4, 86, 85, 86, 0.025, 0.562393,
             _vl([160, 160, 86], 0.30417, 0.41914, 0.27669,
                 [0.3692, 0.2632, 0.2181, 0.2298, 0.2651, 0.2762, 0.2433, 0.238, 0.2751, 0.3883], 3, 0.125, 6.8309, 0.044529),
             "0a8cdac5a9cba574b66f8ad274e54ceeb7417c46dea29edb90122c652b9de9a9"),
    A3: _arm("③", "labpc", A3, "30dfead2e1a75f29568d08bbab44bd65f648cb22c3630e043b1a7f23bf1eae08", 200, 10, 5,
             (0.0, 0.0, 0.0), 5, 107, 106, 107, 0.025, 0.559244,
             _vl([200, 200, 107], 0.30902, 0.4215, 0.26948,
                 [0.3659, 0.2578, 0.2131, 0.2216, 0.2528, 0.259, 0.235, 0.2271, 0.2688, 0.395], 0, 0.1, 6.6821, 0.046246),
             "e398421cce27afdf83e6c22272cea158b63501ed1cd518dd2f65415914249f7f"),
    A4: _arm("④", "labpc", A4, "f851e98c44df0c29782a7063c44500862ac87496e623090ebbce99da3b0c4886", 160, 8, 4,
             (0.5, 0.5, 0.5), 4, 86, 85, 86, 0.028125, 0.564054,
             _vl([160, 160, 86], 0.30237, 0.4196, 0.27803,
                 [0.3474, 0.2565, 0.221, 0.2323, 0.2652, 0.2781, 0.2447, 0.2416, 0.2811, 0.4097], 1, 0.125, 6.8834, 0.043928),
             "30dd375624bc99d32e20020a8335f84e0e4cb7075960613cf1267a2fa22e466c"),
    A5: _arm("⑤", "ibb", A5, "83388ba0222dfb0867e514db14ea54a063e354cae45f3e36156b5fce2a62f435", 160, 8, 4,
             (0.0, 0.0, 0.0), 4, 85, 84, 85, 0.025, 0.555384,
             _vl([160, 160, 85], 0.30732, 0.42467, 0.26801,
                 [0.448, 0.2859, 0.2284, 0.2272, 0.2508, 0.244, 0.2092, 0.2127, 0.2428, 0.3354], 1, 0.125, 5.738, 0.053558),
             "32cbaa20d195d4f2ba8cde94afc817f1ebaee21f4f22d46859f994d1a280a35e"),
    A6: _arm("⑥", "ibb", A6, "3e9f684c9489f612191c576da9e66c8b1d4ffd1cbb6922edcd4f8051a23021a3", 160, 8, 4,
             (0.0, 0.0, 0.0), 4, 86, 85, 86, 0.025, 0.561733,
             _vl([160, 160, 86], 0.3035, 0.41997, 0.27653,
                 [0.4356, 0.2904, 0.231, 0.2267, 0.2583, 0.2609, 0.228, 0.2264, 0.2565, 0.3567], 0, 0.125, 5.8096, 0.052241),
             "4009eee4093603308b35d6d34f9b61f8d54eda7aead3fff48c1cb9f3ed35db06"),
    A7: _arm("⑦", "ibb", A7, "0d4524c20d0d747e6c0ac99bcc642b4e91d667b33fd15bff1a6ec98a1408c63a", 120, 6, 3,
             (0.0, 0.0, 0.0), 2, 66, 65, 67, 0.025, 0.574308,
             _vl([120, 120, 66], 0.29204, 0.40971, 0.29825,
                 [0.3534, 0.2779, 0.2366, 0.2489, 0.2985, 0.315, 0.2668, 0.2607, 0.3088, 0.412], 0, 0.166667, 10.1295, 0.028831),
             "cf92c0bbd718ddaa1aaee453dcce54d2c293152e28c00b8408ba74a47087656c"),
    A8: _arm("⑧", "ibb", A8, "35e62480f85ddff82fe6ad141404f1053d978addf23b6b8c982121188b79f5e9", 160, 8, 4,
             (0.0, 0.0, 0.0), 4, 85, 84, 85, 0.025, 0.556082,
             _vl([160, 160, 85], 0.30745, 0.42446, 0.26809,
                 [0.3778, 0.2565, 0.2122, 0.2164, 0.2508, 0.2558, 0.2288, 0.2282, 0.2701, 0.3842], 0, 0.125, 5.9897, 0.05133),
             "ab24f35997f6997ba7a1a791c7a942febf34b14d54f311e0697e9e0f1363d2a7"),
}

SITES = ("labpc", "ibb")
# Q3 (plan v2 · as recommended): arms 1-4 on the first author's lab PC (C0 C1 C2 C4) · arms 5-8 on ibb cpu-60 (C2' C3)
SITE_PLAN = {
    "labpc": dict(order=(A1, A4, A2, A3), c1=(A1, A4, A2, A3), c1r=(A1,), c2_partner=((A1, A4), (A4, A1)),
                  c2x=(A4,), c2p=(), c4=(A1, A2, A3, A4)),
    "ibb": dict(order=(A5, A6, A7, A8), c1=(), c1r=(), c2_partner=(), c2x=(), c2p=(A7,), c4=()),
}
RECEIPT_NAME = {"labpc": "stage0_labpc_receipt.json", "ibb": "stage0_ibb_receipt.json"}

C1_OFFSETS = ("0", "0.25", "0.5", "0.75")
C1R_SHIFT = ("1", "1")
C2X_SHIFT = ("-0.5", "-0.5")
C4_HEAD = ("--state", "load")
C4_TAIL = ("--downsample", "1")
C4_SETTINGS = (
    ("rgb0", ("--r-gb", "0")),
    ("rasr3e6_sig03", ("--r-asr", "3e-6", "--sigma-bulk", "0.3")),
    ("rasr3e6_sig10", ("--r-asr", "3e-6", "--sigma-bulk", "1.0")),
)
ANZ_EXTRA_KEYS = ("state_loaded", "grid_origin_shift_dx", "pack_sha256", "am_model")
MAXITER = 5000  # = ANALYZE_STATE default

# C0 reproduction gate (registration section 5 · fixed before results)
C0_EXACT_KEYS = ("vox_grid", "tau_grid", "phi_se_voxel", "phi_am_voxel", "eps_voxel", "eps_z_10bins",
                 "se_percolating", "fv_converged", "se_grain_ids_valid", "n_se_vox_gid_bspline_filled",
                 "downsample_used", "r_gb", "dx_um")
C0_TAU2_ABS_TOL = Decimal("0.0001")     # one unit of the receipt's 4th decimal
C0_SIGMA_ABS_TOL = Decimal("0.000001")  # one unit of the receipt's 6th decimal
# Real-data one-cell roll check C1R (registration section 5)
ROLL_MAX_MISMATCH_FRAC = Decimal("0.00001")
ROLL_TAU2_ABS_TOL = Decimal("0.0001")
ROLL_SIGMA_ABS_TOL = Decimal("0.000001")
# Route rule (plan v2 section 3-5 · Q4 = 1/2 · registration section 6 · not a gate threshold)
ROUTE_WINDOW_FRACTION = Decimal("0.5")
ROUTE_II_LEAN = "ROUTE_II_LEAN"
ROUTE_I = "ROUTE_I"
ROUTE_I_OR_II_FIRST_AUTHOR = "ROUTE_I_OR_II_FIRST_AUTHOR"
NO_DECISION_TECH = "NO_DECISION_TECH"
SHARE_KEYS = ("T1", "T4", "T4w", "T4wx", "T1w", "T1x")
PAIRS = (("qs", A1, A2, "b"), ("refine", A1, A3, "b"), ("shift", A1, A4, "a"))  # Wave 1E evaluator conventions
TAU_RULES = ("receipt", "top_floor", "top_floor_plus1", "real_floor")
# Wave 1E evaluator outputs (eval_all_399839.json) the receipt rule must reproduce (cross-check only)
EVALUATOR_RECEIPT_VALUES = dict(
    qs=0.07167, refine=0.09554, shift=0.05971,
    three_level_ratio_R=4.400063, three_level_rel_6_8=0.383717, three_level_rel_8_10=0.095539,
    seeds_tau2=dict(mean=6.28937, std=0.8937, min=5.738, max=7.3205, cv_pct=14.21),
    mu00_rel_vs_mu25=0.181791,
)

RC_OK, RC_FLAGS, RC_REFUSED, RC_C0_STOP, RC_ERROR, RC_INTERRUPTED = 0, 1, 2, 3, 4, 130
SEARCH_MAX_DEPTH = 6


class InputMismatch(Exception):
    """npz metadata does not match the registry (refused before any computation)."""


class WindowMismatch(Exception):
    """The producer built a voxel window of a different height than the registered case."""


class Refused(Exception):
    def __init__(self, code, arm=None):
        super().__init__(code)
        self.code = code
        self.arm = arm


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def canon_sha256(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()


def _dec(v):
    return Decimal(str(v))


def _dstr(d):
    s = format(Decimal(d).normalize(), "f")
    return "0" if s in ("-0", "") else s


def _num(d):
    return None if d is None else float(d)


def _utc():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _write_json_atomic(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def _say(line):
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def _frames(exc):
    tb = traceback.extract_tb(exc.__traceback__)
    return [f"{Path(fr.filename).name}:{fr.lineno}:{fr.name}" for fr in tb][-8:]


def _scrub(text, *folders):
    """Remove absolute folders (search · output · home · this checkout) from a message before it enters a receipt."""
    out = str(text)
    reps = [(str(Path(f).resolve()), tag) for f, tag in folders if f is not None]
    reps += [(str(f), tag) for f, tag in folders if f is not None]
    reps += [(str(_THIS_DIR.parent), "<repo>"), (os.path.expanduser("~"), "~")]
    for old, tag in sorted(reps, key=lambda kv: -len(kv[0])):
        if old and old not in ("/", "."):
            out = out.replace(old, tag)
    return out[:500]


def _error_record(exc, *folders):
    return dict(type=type(exc).__name__, message=_scrub(exc, *folders), frames=_frames(exc))


def registry_sha256(arms):
    return canon_sha256(arms)


def f32_fixed_floor_k(nx, z_floor_box):
    """Highest grid plane k the producer's floor BC fixes: float32(k) * float32(dx) <= float32(z_floor_box).

    Replays `z_node = ti.cast(k, ti.f32) * dx; if z_node <= z_floor_box` (default_fp f32) — intake check K2.
    """
    dx32 = np.float32(1.0 / float(nx))
    zf32 = np.float32(float(z_floor_box))
    k = 0
    while np.float32(np.float32(k + 1) * dx32) <= zf32:
        k += 1
    return k


# ---------------------------------------------------------------------------
# Case plan
# ---------------------------------------------------------------------------
def _case(case_id, kind, arm, shift, window, same_as=None):
    return dict(case_id=case_id, kind=kind, arm=arm, shift_xy_dx=[str(shift[0]), str(shift[1])],
                window=dict(window), same_as=same_as)


def _partner_window(arms, partner):
    p = arms[partner]
    z0 = Decimal(str(p["z_base_cells"])) + Decimal(str(p["grid_origin_shift_dx"][2]))
    return dict(rule="partner", partner=partner, z0_cells=_dstr(z0), nz=int(p["nz_receipt"]))


def build_cases(site, arms=None):
    """Registered stage-0 cases of a site (phase A = C0 of every arm, then phase B per arm), with same_as links."""
    arms = ARMS if arms is None else arms
    plan = SITE_PLAN[site]
    cases = [_case(f"C0__{a}", "C0", a, ("0", "0"), dict(rule="receipt")) for a in plan["order"]]
    partner = dict(plan["c2_partner"])
    for a in plan["order"]:
        e = arms[a]
        c0 = f"C0__{a}"
        if a in plan["c1r"]:
            cases.append(_case(f"C1R__{a}__xy_{C1R_SHIFT[0]}_{C1R_SHIFT[1]}", "C1R", a, C1R_SHIFT, dict(rule="receipt")))
        if a in plan["c1"]:
            for sx in C1_OFFSETS:
                for sy in C1_OFFSETS:
                    same = c0 if (sx, sy) == ("0", "0") else None
                    cases.append(_case(f"C1__{a}__xy_{sx}_{sy}", "C1", a, (sx, sy), dict(rule="receipt"), same))
        if a in partner:
            w = _partner_window(arms, partner[a])
            cases.append(_case(f"C2__{a}__window_of_{partner[a]}", "C2", a, ("0", "0"), w))
            if a in plan["c2x"]:
                cases.append(_case(f"C2X__{a}__window_of_{partner[a]}__xy_{C2X_SHIFT[0]}_{C2X_SHIFT[1]}", "C2X", a,
                                   C2X_SHIFT, w))
        if a in plan["c2p"]:
            cases.append(_case(f"C2P__{a}__real_floor", "C2P", a, ("0", "0"),
                               dict(rule="real_floor", z0_cells=str(int(e["k_floor_f32"])), nz=int(e["nz_real_floor"]))))
        nzf = int(e["nz_top_floor"])
        for rule, nz in (("top_floor", nzf), ("top_floor_plus1", nzf + 1)):
            same = c0 if nz == int(e["nz_receipt"]) else None
            cases.append(_case(f"C3__{a}__{rule}", "C3", a, ("0", "0"), dict(rule=rule, nz=nz), same))
    return cases


def build_analyze_cases(site, arms=None):
    """Registered ANALYZE_STATE runs (Wave 1E registration section 3: arms 1-4 x three settings)."""
    out = []
    for a in SITE_PLAN[site]["c4"]:
        for tag, args in C4_SETTINGS:
            out.append(dict(case_id=f"C4__{a}__{tag}", kind="C4", arm=a, tag=tag,
                            argv_tail=list(C4_HEAD + args + C4_TAIL), out_name=f"anz_{a}_{tag}.json"))
    return out


def case_plan_sha256(arms=None):
    arms = ARMS if arms is None else arms
    plan = {s: dict(cases=build_cases(s, arms), analyze_state=build_analyze_cases(s, arms)) for s in SITES}
    return canon_sha256(plan)


# ---------------------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------------------
def find_npz(search_dir, site, arms=None, max_depth=SEARCH_MAX_DEPTH):
    """Find each registered npz of a site by file name, then keep only the files whose sha256 is the registered one."""
    arms = ARMS if arms is None else arms
    want = {arms[a]["file"]: a for a in SITE_PLAN[site]["order"]}
    cands = {a: [] for a in want.values()}
    root = Path(search_dir)
    base = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        if len(Path(dirpath).parts) - base >= max_depth:
            dirnames[:] = []
        dirnames.sort()
        for fn in sorted(filenames):
            if fn in want:
                cands[want[fn]].append(Path(dirpath) / fn)
    found, diag = {}, {}
    for a, paths in cands.items():
        good = []
        for p in sorted(paths, key=str):
            try:
                ok = sha256_file(p) == arms[a]["npz_sha256"]
            except OSError:
                ok = False
            if ok:
                good.append(p)
        diag[a] = dict(n_name_matches=len(paths), n_sha256_matches=len(good))
        if good:
            found[a] = good[0]
    return found, diag


def metadata_problems(st, arm, e):
    p = []
    if st["arm_name"] != arm:
        p.append("arm_name")
    if st["am_model"] != "full_mpm":
        p.append("am_model")
    if (st["nx"], st["ny"]) != (int(e["nx"]), int(e["ny"])):
        p.append("grid")
    if st["cells_per_d_se"] is not None and st["cells_per_d_se"] != int(e["cells_per_d_se"]):
        p.append("cells_per_d_se")
    if [st["lx_um"], st["ly_um"]] != [float(v) for v in e["box_um"][:2]]:
        p.append("box_um")
    if st["grid_origin_shift_dx"] != [float(v) for v in e["grid_origin_shift_dx"]]:
        p.append("grid_origin_shift_dx")
    dx = 1.0 / float(st["nx"])
    if st["z_floor_box"] != (float(e["z_base_cells"]) + float(e["grid_origin_shift_dx"][2])) * dx:
        p.append("z_floor_box")
    if round(st["z_floor_box"], 6) != e["receipt"]["z_floor_box"]:
        p.append("z_floor_box_receipt")
    if round(st["z_after_load"], 6) != e["receipt"]["z_after_load_box"]:
        p.append("z_after_load_receipt")
    k = f32_fixed_floor_k(st["nx"], st["z_floor_box"])
    if k != int(e["k_floor_f32"]):
        p.append("k_floor_f32")
    u = (st["z_after_load"] - st["z_floor_box"]) / dx
    if max(4, int(round(u))) != int(e["nz_receipt"]):
        p.append("nz_receipt")
    if int(math.floor(u)) != int(e["nz_top_floor"]):
        p.append("nz_top_floor")
    if int(round((st["z_after_load"] - float(k) * dx) / dx)) != int(e["nz_real_floor"]):
        p.append("nz_real_floor")
    if not (st["has_am_pts"] and st["has_am_gids"]):
        p.append("am_points")
    if "se_pts" in st and (np.ndim(st["se_pts"]) != 2 or np.shape(st["se_pts"])[1] != 3):
        p.append("se_pts_shape")
    return p


def load_state(path, arm, arms=None, *, check_registry=True, light=False):
    """Load the loaded-state arrays exactly as ANALYZE_STATE (analyze_saved_state_npz, state='load') does.

    light=True reads only the small metadata members of the npz (the pre-run input check · no big array).
    """
    arms = ARMS if arms is None else arms
    with np.load(Path(path), allow_pickle=False) as d:
        keys = set(d.files)
        missing = [k for k in ("nx", "ny", "lx_um", "ly_um", "z_floor_box", "z_after_load", "am_radii_box",
                               "se_pts_load", "am_centers_load_box") if k not in keys]
        if missing:
            raise InputMismatch("missing_keys:" + ",".join(missing))
        st = dict(
            arm=arm,
            nx=int(d["nx"][0]), ny=int(d["ny"][0]),
            lx_um=float(d["lx_um"][0]), ly_um=float(d["ly_um"][0]),
            z_floor_box=float(d["z_floor_box"][0]),
            z_after_load=float(d["z_after_load"][0]),
            grid_origin_shift_dx=([float(v) for v in d["grid_origin_shift_dx"].tolist()]
                                  if "grid_origin_shift_dx" in keys else [0.0, 0.0, 0.0]),
            arm_name=str(d["arm_name"].item()) if "arm_name" in keys else "",
            am_model=str(d["am_model"].item()) if "am_model" in keys else "",
            cells_per_d_se=int(d["cells_per_d_se"][0]) if "cells_per_d_se" in keys else None,
            has_am_pts="am_pts_load" in keys, has_am_gids="am_gids" in keys,
        )
        if not light:
            st.update(
                pvol_se_box=float(d["pvol_se_box"][0]) if "pvol_se_box" in keys else None,
                pvol_am_box=(float(d["pvol_am_box"][0]) if ("pvol_am_box" in keys and float(d["pvol_am_box"][0]) > 0.0)
                             else None),
                se_gids=d["se_gids"] if "se_gids" in keys else None,
                am_r=d["am_radii_box"],
                se_pts=d["se_pts_load"],
                am_c=d["am_centers_load_box"],
                am_pts=d["am_pts_load"] if "am_pts_load" in keys else None,
                am_gids=d["am_gids"] if "am_gids" in keys else None,
                vox_gid_cache=d["vox_se_gid_load"] if "vox_se_gid_load" in keys else None,
            )
    if light:
        if check_registry:
            problems = metadata_problems(st, arm, arms[arm])
            if problems:
                raise InputMismatch(";".join(problems))
        return st
    if st["se_gids"] is not None:  # the same validations ANALYZE_STATE runs
        st["se_gids"] = bm._validate_nonneg_int64_grain_ids(st["se_gids"], context="Saved NPZ se_gids",
                                                            expected_len=len(st["se_pts"]))
    if st["vox_gid_cache"] is not None:
        bm._validate_nonneg_int64_grain_ids(st["vox_gid_cache"], context="Saved NPZ vox_se_gid_load",
                                            allow_void_sentinel=True)
    st.pop("vox_gid_cache")
    if check_registry:
        problems = metadata_problems(st, arm, arms[arm])
        if problems:
            raise InputMismatch(";".join(problems))
    return st


# ---------------------------------------------------------------------------
# One case = one call of the producer's compute_voxel_metrics_and_tau2
# ---------------------------------------------------------------------------
def prepare_inputs(st, shift_xy_dx):
    """Points moved in-plane by (sx, sy) dx with the producer's periodic wrap (x % 1, y % ly_box); z untouched.

    Every point set moves together (SE points, AM points, AM centers); grain ids keep their order.  A zero
    shift returns the loaded arrays untouched (the exact ANALYZE_STATE inputs).
    """
    sx, sy = (_dec(v) for v in shift_xy_dx)
    base = dict(se_pts=st["se_pts"], am_pts=st["am_pts"], am_c=st["am_c"], se_gids=st["se_gids"], am_gids=st["am_gids"])
    if sx == 0 and sy == 0:
        return base
    dx = 1.0 / float(st["nx"])
    ly_box = float(st["ly_um"]) / float(st["lx_um"])
    fx, fy = float(sx), float(sy)
    out = dict(base)
    for key in ("se_pts", "am_pts", "am_c"):
        a = np.array(st[key], dtype=np.float64)
        a[:, 0] = (a[:, 0] + fx * dx) % 1.0
        a[:, 1] = (a[:, 1] + fy * dx) % ly_box
        out[key] = a
    return out


def window_bounds(st, window):
    """(z_floor_box, z_top_box, expected nz) handed to the producer for a registered window."""
    dx = 1.0 / float(st["nx"])
    rule = window["rule"]
    if rule == "receipt":
        return st["z_floor_box"], st["z_after_load"], None
    nz = int(window["nz"])
    if rule in ("top_floor", "top_floor_plus1"):
        z0 = st["z_floor_box"]
    elif rule in ("partner", "real_floor"):
        z0 = float(Decimal(window["z0_cells"])) * dx
    else:
        raise ValueError(f"unknown window rule {rule!r}")
    return z0, z0 + float(nz) * dx, nz


def run_case(st, case, *, keep_vox=False):
    inp = prepare_inputs(st, case["shift_xy_dx"])
    z0, ztop, nz_expect = window_bounds(st, case["window"])
    res = bm.compute_voxel_metrics_and_tau2(
        inp["se_pts"], inp["am_c"], st["am_r"], st["nx"], st["ny"], z0, ztop, st["lx_um"], st["ly_um"],
        downsample=1, am_pts_box=inp["am_pts"], am_gids=inp["am_gids"], r_gb=None,
        se_grain_ids_pts=inp["se_gids"], maxiter=MAXITER, return_vox=bool(keep_vox),
        pvol_se_box=st["pvol_se_box"], pvol_am_box=st["pvol_am_box"], r_asr_ohm_m2=None, sigma_bulk_s_m=None,
    )
    vox = res.pop("_vox", None)
    res.pop("_vox_se_gid", None)
    nz = int(res["vox_grid"][2])
    if nz_expect is not None and nz != nz_expect:
        raise WindowMismatch(f"nz {nz} != registered {nz_expect}")
    dx = 1.0 / float(st["nx"])
    wb = dict(z0_cells=round(z0 / dx, 6), nz=nz, top_cells=round(z0 / dx + nz, 6),
              lid_cells=round(st["z_after_load"] / dx, 6), top_minus_lid_cells=round(z0 / dx + nz - st["z_after_load"] / dx, 6))
    return dict(metrics=res, vox=vox if keep_vox else None, window_box=wb)


# ---------------------------------------------------------------------------
# Checks and derived tables (all fixed before results)
# ---------------------------------------------------------------------------
def compare_c0(m, e):
    rec = e["receipt"]["voxel_load"]
    reasons = [f"exact:{k}" for k in C0_EXACT_KEYS if m.get(k) != rec.get(k)]
    out = {"tau2_abs_diff": None, "sigma_abs_diff": None}
    for key, tol, tag in (("tau2_bulk_fv", C0_TAU2_ABS_TOL, "tau2"), ("sigma_se_rel_fv", C0_SIGMA_ABS_TOL, "sigma")):
        a, b = m.get(key), rec.get(key)
        if a is None or b is None:
            reasons.append(f"{tag}_missing")
            continue
        d = abs(_dec(a) - _dec(b))
        out[f"{tag}_abs_diff"] = float(d)
        if d > tol:
            reasons.append(f"{tag}_out_of_tol")
    out.update({"pass": not reasons, "reasons": reasons,
                "full_canon_match": canon_sha256(m) == e["receipt"]["voxel_load_canon_sha256"]})
    return out


def roll_check(vox0, vox1, m0, m1, shift_cells):
    sx, sy = (int(v) for v in shift_cells)
    want = np.roll(np.roll(np.asarray(vox0), sx, axis=0), sy, axis=1)
    got = np.asarray(vox1)
    out = dict(shift_cells=[sx, sy], n_cells=int(want.size), n_mismatch=None, mismatch_frac=None,
               tau2_abs_diff=None, sigma_abs_diff=None, status="FAIL")
    if want.shape != got.shape:
        out["reason"] = "shape"
        return out
    n_mis = int(np.count_nonzero(want != got))
    frac = Decimal(n_mis) / Decimal(int(want.size))
    out.update(n_mismatch=n_mis, mismatch_frac=float(frac))
    diffs = {}
    for key in ("tau2_bulk_fv", "sigma_se_rel_fv"):
        a, b = m0.get(key), m1.get(key)
        diffs[key] = None if (a is None or b is None) else abs(_dec(a) - _dec(b))
    out["tau2_abs_diff"] = _num(diffs["tau2_bulk_fv"])
    out["sigma_abs_diff"] = _num(diffs["sigma_se_rel_fv"])
    if None in diffs.values():
        out["reason"] = "value_missing"
    elif n_mis == 0 and diffs["tau2_bulk_fv"] == 0 and diffs["sigma_se_rel_fv"] == 0:
        out["status"] = "EXACT"
    elif (frac <= ROLL_MAX_MISMATCH_FRAC and diffs["tau2_bulk_fv"] <= ROLL_TAU2_ABS_TOL
          and diffs["sigma_se_rel_fv"] <= ROLL_SIGMA_ABS_TOL):
        out["status"] = "WITHIN_TOL"
    return out


def c1_summary(res):
    """res: {(sx, sy) strings: metrics} for the 16 registered offsets (x outer, y inner)."""
    order = [(x, y) for x in C1_OFFSETS for y in C1_OFFSETS]
    taus = [(res.get(k) or {}).get("tau2_bulk_fv") for k in order]
    out = dict(offsets=[list(k) for k in order], tau2_by_offset=taus, status="OK", n=len(order))
    stat_keys = ("min", "max", "arith_mean", "geom_mean", "spread_rel", "cv_pct", "phi_mean_over_sigma_mean",
                 "half_half_minus_origin")
    if any(k not in res or res[k] is None for k in order):
        out.update(status="MISSING_OFFSET", **{k: None for k in stat_keys})
        return out
    if any(t is None for t in taus):
        out.update(status="NON_PERCOLATING_OFFSET", **{k: None for k in stat_keys})
        return out
    arr = np.asarray(taus, dtype=np.float64)
    mean = float(np.mean(arr))
    phis = np.asarray([res[k]["phi_se_voxel"] for k in order], dtype=np.float64)
    sigs = np.asarray([res[k]["sigma_se_rel_fv"] for k in order], dtype=np.float64)
    out.update(
        min=float(np.min(arr)), max=float(np.max(arr)), arith_mean=round(mean, 6),
        geom_mean=round(float(np.exp(np.mean(np.log(arr)))), 6),
        spread_rel=round(float((np.max(arr) - np.min(arr)) / mean), 6),
        cv_pct=round(float(100.0 * np.std(arr, ddof=1) / mean), 4),
        phi_mean_over_sigma_mean=round(float(np.mean(phis) / np.mean(sigs)), 6),
        half_half_minus_origin=float(_dec(res[("0.5", "0.5")]["tau2_bulk_fv"]) - _dec(res[("0", "0")]["tau2_bulk_fv"])),
    )
    return out


def shares_and_route(t, tech_reasons=None):
    """Telescoping split of the shift-pair difference (plan v2 section 3-3) and the route rule (section 3-5).

    T1 = tau2(arm 1) · T4 = tau2(arm 4) · T4w = arm 4 in arm 1's window · T4wx = the same with (x, y) -1/2 dx ·
    T1w = arm 1 in arm 4's window · T1x = arm 1 with (x, y) +1/2 dx.
    """
    reasons = [str(r) for r in (tech_reasons or [])]
    vals = {}
    for k in SHARE_KEYS:
        if t.get(k) is None:
            reasons.append(f"missing:{k}")
        else:
            vals[k] = _dec(t[k])
    out = dict(
        inputs={k: t.get(k) for k in SHARE_KEYS},
        formula=dict(delta_total="T4 - T1", window_share="T4 - T4w", xy_share="T4w - T4wx",
                     dynamics_share="T4wx - T1", window_share_check="T1w - T1", xy_share_check="T1x - T1",
                     interaction_window="window_share - window_share_check", interaction_xy="xy_share - xy_share_check"),
        delta_total=None, window_share=None, xy_share=None, dynamics_share=None, abs_window_over_abs_total=None,
        window_share_check=None, xy_share_check=None, interaction_window=None, interaction_xy=None,
    )
    swin = sxy = sdyn = dtot = None
    if all(k in vals for k in ("T1", "T4", "T4w", "T4wx")):
        dtot = vals["T4"] - vals["T1"]
        swin = vals["T4"] - vals["T4w"]
        sxy = vals["T4w"] - vals["T4wx"]
        sdyn = vals["T4wx"] - vals["T1"]
        if swin + sxy + sdyn != dtot:  # pragma: no cover - exact Decimal identity
            reasons.append("identity_broken")
        out.update(delta_total=float(dtot), window_share=float(swin), xy_share=float(sxy), dynamics_share=float(sdyn))
        if dtot == 0:
            reasons.append("delta_total_zero")
        else:
            out["abs_window_over_abs_total"] = round(float(abs(swin) / abs(dtot)), 6)
        if "T1w" in vals:
            chk = vals["T1w"] - vals["T1"]
            out.update(window_share_check=float(chk), interaction_window=float(swin - chk))
        if "T1x" in vals:
            chk = vals["T1x"] - vals["T1"]
            out.update(xy_share_check=float(chk), interaction_xy=float(sxy - chk))
    if reasons:
        label = NO_DECISION_TECH
    elif abs(swin) >= ROUTE_WINDOW_FRACTION * abs(dtot):
        label = ROUTE_II_LEAN
    elif abs(sxy) > abs(sdyn):
        label = ROUTE_I
    else:
        label = ROUTE_I_OR_II_FIRST_AUTHOR
    out.update(route_label=label, route_tech_reasons=reasons, proposal_only=True,
               route_rule=("|window_share| >= 1/2 |delta_total| -> ROUTE_II_LEAN; else |xy_share| > |dynamics_share| "
                           "-> ROUTE_I; else ROUTE_I_OR_II_FIRST_AUTHOR; any missing or technical flag -> NO_DECISION_TECH"))
    return out


def _rel(ta, tb, ref):
    if ta is None or tb is None:
        return None
    r = _dec(tb) if ref == "b" else _dec(ta)
    return round(float(bm._dec_abs_diff(ta, tb) / bm._dec_num(r)), 6)


def tau_by_rule(results_by_id, arms, site):
    """tau2 of each arm of a site under the four registered window rules (same_as links resolved)."""
    out = {r: {} for r in TAU_RULES}

    def tau(cid):
        r = results_by_id.get(cid)
        if r is None:
            return None
        if r.get("same_as"):
            r = results_by_id.get(r["same_as"])
        m = (r or {}).get("metrics")
        return None if not m else m.get("tau2_bulk_fv")

    for a in SITE_PLAN[site]["order"]:
        e = arms[a]
        out["receipt"][a] = tau(f"C0__{a}")
        out["top_floor"][a] = tau(f"C3__{a}__top_floor")
        out["top_floor_plus1"][a] = tau(f"C3__{a}__top_floor_plus1")
        zb = _dec(e["z_base_cells"]) + _dec(e["grid_origin_shift_dx"][2])
        if zb == _dec(e["k_floor_f32"]) and int(e["nz_receipt"]) == int(e["nz_real_floor"]):
            out["real_floor"][a] = out["receipt"][a]
        else:
            hit = None
            for cid, r in results_by_id.items():
                w = r.get("window") or {}
                if (r.get("arm") == a and r.get("shift_xy_dx") == ["0", "0"] and w.get("rule") in ("partner", "real_floor")
                        and _dec(w.get("z0_cells")) == _dec(e["k_floor_f32"]) and int(w.get("nz")) == int(e["nz_real_floor"])):
                    hit = cid
                    break
            out["real_floor"][a] = tau(hit) if hit else None
    return out


def derive_site(results, site, arms):
    by_id = {r["case_id"]: r for r in results}
    taus = tau_by_rule(by_id, arms, site)
    out = dict(tau2_by_rule=taus, pairs={}, c1={}, shares=None, receipt_rule_matches_evaluator=None)
    if site == "labpc":
        for rule in TAU_RULES:
            tr = taus[rule]
            out["pairs"][rule] = {name: _rel(tr.get(a), tr.get(b), ref) for name, a, b, ref in PAIRS}
        out["receipt_rule_matches_evaluator"] = {
            name: (None if out["pairs"]["receipt"][name] is None
                   else round(out["pairs"]["receipt"][name], 5) == EVALUATOR_RECEIPT_VALUES[name])
            for name, _, _, _ in PAIRS}
        for a in SITE_PLAN[site]["c1"]:
            res = {}
            for x in C1_OFFSETS:
                for y in C1_OFFSETS:
                    r = by_id.get(f"C1__{a}__xy_{x}_{y}")
                    if r is not None and r.get("same_as"):
                        r = by_id.get(r["same_as"])
                    res[(x, y)] = (r or {}).get("metrics")
            out["c1"][a] = c1_summary(res)
    return out


def _tau(r, cid):
    rr = r.get(cid)
    return None if rr is None else ((rr.get("metrics") or {}).get("tau2_bulk_fv"))


SHARE_CASE_IDS = dict(
    T1=f"C0__{A1}", T4=f"C0__{A4}", T4w=f"C2__{A4}__window_of_{A1}",
    T4wx=f"C2X__{A4}__window_of_{A1}__xy_{C2X_SHIFT[0]}_{C2X_SHIFT[1]}",
    T1w=f"C2__{A1}__window_of_{A4}", T1x=f"C1__{A1}__xy_0.5_0.5",
)


def route_relevant_flags(flags):
    """Technical flags that block the route rule: the roll check, the inputs, C0 vs the CLI, the six share cases."""
    ids = set(SHARE_CASE_IDS.values())
    return [f for f in flags if f == "roll_check_fail" or f.startswith("npz_changed_during_run:")
            or f.startswith("c0_vs_analyze_state_rgb0_differs:") or f.split(":", 1)[-1] in ids]


def site_shares(by_id, tech_reasons):
    t = {k: _tau(by_id, cid) for k, cid in SHARE_CASE_IDS.items()}
    out = shares_and_route(t, tech_reasons=tech_reasons)
    out["case_ids"] = dict(SHARE_CASE_IDS)
    return out


def derive_report(lab, ibb, *, arms=None):
    """Cross-site report items (registration section 7) from a lab PC receipt and an ibb receipt."""
    arms = ARMS if arms is None else arms
    import suyoung_3d_wave1e as w1e  # the evaluator's own statistics (_stats), imported only here

    refusal = []
    for tag, rec, site in (("labpc", lab, "labpc"), ("ibb", ibb, "ibb")):
        if not isinstance(rec, dict) or rec.get("schema") != SCHEMA:
            refusal.append(f"{tag}:schema")
            continue
        if rec.get("site") != site:
            refusal.append(f"{tag}:site")
        if rec.get("status") != "DONE" or rec.get("rc") not in (RC_OK, RC_FLAGS):
            refusal.append(f"{tag}:status")
        if rec.get("registry_sha256") != registry_sha256(arms):
            refusal.append(f"{tag}:registry")
        if rec.get("producer_ok") is not True:
            refusal.append(f"{tag}:producer")
        c0 = (rec.get("checks") or {}).get("c0_reproduction") or {}
        if set(c0) != set(SITE_PLAN[site]["order"]) or not all(v.get("pass") for v in c0.values()):
            refusal.append(f"{tag}:c0")
    if not refusal and lab.get("tool_sha256") != ibb.get("tool_sha256"):
        refusal.append("tool_sha256_differs")
    rep = dict(schema=REPORT_SCHEMA, label=LABEL, number_tag=NUMBER_TAG, physics_result=False, stage3_go=False,
               three_dimensional_go=False, registration=REGISTRATION_DOC, status="OK" if not refusal else "REFUSED",
               refusal=refusal,
               inputs=dict(labpc_tool_sha256=lab.get("tool_sha256") if isinstance(lab, dict) else None,
                           ibb_tool_sha256=ibb.get("tool_sha256") if isinstance(ibb, dict) else None))
    if refusal:
        return rep
    tl = lab["derived"]["tau2_by_rule"]
    ti = ibb["derived"]["tau2_by_rule"]
    seeds, mu00, three = {}, {}, {}
    for rule in TAU_RULES:
        taus = [tl[rule].get(A1), ti[rule].get(A5), ti[rule].get(A6)]
        if any(v is None for v in taus):
            seeds[rule] = dict(tau2=taus, stats=None, log_stats=None)
        else:
            ln_t = np.log(np.asarray(taus, dtype=np.float64))
            seeds[rule] = dict(tau2=taus, stats=w1e._stats(taus), log_stats=dict(
                geom_mean=round(float(np.exp(np.mean(ln_t))), 4), ln_std=round(float(np.std(ln_t, ddof=1)), 4),
                max_over_min=round(float(max(taus) / min(taus)), 4)))
        t8, t0 = tl[rule].get(A1), ti[rule].get(A8)
        mu00[rule] = dict(tau2_mu00=t0, tau2_mu25=t8, rel_tau2_vs_mu25=_rel(t0, t8, "b"))
    for rule in ("receipt", "real_floor"):
        t6, t8, t10 = ti[rule].get(A7), tl[rule].get(A1), tl[rule].get(A3)
        row = dict(v6=t6, v8=t8, v10=t10, d_6_8=None, d_8_10=None, ratio_R=None, rel_tau2_6_8=None, rel_tau2_8_10=None)
        if None not in (t6, t8, t10):
            d68, d810 = _dec(t8) - _dec(t6), _dec(t10) - _dec(t8)
            row.update(d_6_8=float(d68), d_8_10=float(d810),
                       ratio_R=(round(float(abs(d68) / abs(d810)), 6) if d810 != 0 else None),
                       rel_tau2_6_8=_rel(t6, t8, "b"), rel_tau2_8_10=_rel(t8, t10, "b"))
        three[rule] = row
    ev = EVALUATOR_RECEIPT_VALUES
    rep.update(
        seeds=seeds, mu00_vs_mu25=mu00, three_level_tau2=three,
        receipt_rule_matches_evaluator=dict(
            seeds_tau2=(seeds["receipt"]["stats"] == ev["seeds_tau2"]),
            mu00_rel_vs_mu25=(mu00["receipt"]["rel_tau2_vs_mu25"] == ev["mu00_rel_vs_mu25"]),
            three_level_ratio_R=(three["receipt"]["ratio_R"] == ev["three_level_ratio_R"]),
            three_level_rel_6_8=(three["receipt"]["rel_tau2_6_8"] == ev["three_level_rel_6_8"]),
            three_level_rel_8_10=(three["receipt"]["rel_tau2_8_10"] == ev["three_level_rel_8_10"]),
            labpc_pairs=lab["derived"].get("receipt_rule_matches_evaluator"),
        ),
        labpc_pairs=lab["derived"]["pairs"], labpc_c1=lab["derived"]["c1"], shares=lab["derived"]["shares"],
        technical_flags=dict(labpc=lab["checks"].get("technical_flags"), ibb=ibb["checks"].get("technical_flags")),
    )
    return rep


# ---------------------------------------------------------------------------
# RUN
# ---------------------------------------------------------------------------
def producer_hashes():
    return {Path(m.__file__).name: sha256_file(m.__file__) for m in (bm, s3d)}


def _versions():
    return dict(python=platform.python_version(), numpy=np.__version__, system=platform.system(),
                machine=platform.machine(), cpu_count=os.cpu_count())


def _repo_head():
    try:
        r = subprocess.run(["git", "-C", str(_THIS_DIR), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30)
        h = r.stdout.strip()
        return h if (r.returncode == 0 and len(h) == 40) else None
    except (OSError, subprocess.SubprocessError):
        return None


def _peak_rss_mb():
    if resource is None:
        return None, None
    return (round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0, 1),
            round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 1024.0, 1))


def load_registry(path):
    if path is None:
        return ARMS, False
    reg = json.loads(Path(path).read_text(encoding="utf-8"))
    if set(reg) != set(ARMS):
        raise Refused("registry_keys")
    for a in ARMS:
        for k in ("symbol", "site", "file"):
            if reg[a].get(k) != ARMS[a][k]:
                raise Refused("registry_identity", arm=a)
    return reg, True


class Runner:
    def __init__(self, args):
        self.args = args
        self.site = args.site
        self.arms, self.overridden = load_registry(args.registry_json)
        self.order = SITE_PLAN[self.site]["order"]
        self.out = Path(args.out_dir)
        self.receipt_path = self.out / RECEIPT_NAME[self.site]
        self.cases = build_cases(self.site, self.arms)
        self.anz = build_analyze_cases(self.site, self.arms)
        self.versions = _versions()
        self.tool_sha = sha256_file(__file__)
        self.prod = producer_hashes()
        self.t0 = time.time()
        self.step = 0
        self.n_steps = sum(1 for c in self.cases if c["same_as"] is None) + len(self.anz)
        self.found = {}
        self.diag = {}
        self.rec = dict(
            schema=SCHEMA, label=TEST_LABEL if self.overridden else LABEL, number_tag=NUMBER_TAG,
            physics_result=False, stage3_go=False, three_dimensional_go=False, registration=REGISTRATION_DOC,
            site=self.site, status="RUNNING", rc=None, stop_codes=[],
            tool_sha256=self.tool_sha, producer_sha256=self.prod, producer_ok=(self.prod == PRODUCER_SHA256),
            registry_sha256=registry_sha256(self.arms), registry_overridden=self.overridden,
            case_plan_sha256=case_plan_sha256(self.arms), versions=self.versions, repo_head=_repo_head(),
            started_utc=_utc(), finished_utc=None, inputs=[],
            plan=dict(cases=self.cases, analyze_state=self.anz),
            results=[], analyze_state=[],
            checks=dict(c0_reproduction={}, c0_vs_analyze_state_rgb0={}, roll=None, technical_flags=[]),
            derived=None, resources=None,
            notes=["개발 자료 · 판정 아님 · Wave 1E 공식 기록 (세 관문 SCIENTIFIC_HOLD) 그대로 · 문턱 변경 없음",
                   "route_label 은 제안 (등록 §6) — 길 (i) / (ii) 결정 = 1저자"],
        )
        self.binding_base = dict(tool_sha256=self.tool_sha, producer_sha256=self.prod,
                                 registry_sha256=self.rec["registry_sha256"],
                                 python=self.versions["python"], numpy=self.versions["numpy"])

    # -- receipt -----------------------------------------------------------
    def _save(self):
        rss_self, rss_child = _peak_rss_mb()
        self.rec["resources"] = dict(peak_rss_mb_self=rss_self, peak_rss_mb_children=rss_child,
                                     total_seconds=round(time.time() - self.t0, 1))
        _write_json_atomic(self.receipt_path, self.rec)

    def _end(self, rc, status):
        self.rec["rc"] = rc
        self.rec["status"] = status
        self.rec["finished_utc"] = _utc()
        self._save()
        _say(f"STAGE0 end rc={rc} out={self.receipt_path.name} sha256={sha256_file(self.receipt_path)}")
        return rc

    def _progress(self):
        self.step += 1
        _say(f"STAGE0 [{self.step}/{self.n_steps}] done")

    # -- inputs --------------------------------------------------------------
    def verify_inputs(self):
        if not self.rec["producer_ok"]:
            raise Refused("producer_sha256_mismatch")
        self.found, self.diag = find_npz(self.args.npz_search, self.site, self.arms)
        self.rec["inputs"] = []
        for a in self.order:
            e = self.arms[a]
            d = self.diag[a]
            p = self.found.get(a)
            self.rec["inputs"].append(dict(
                arm=a, symbol=e["symbol"], file=e["file"], sha256_expected=e["npz_sha256"],
                sha256=(e["npz_sha256"] if p else None), sha256_ok=bool(p), sha256_after=None,
                bytes=(os.path.getsize(p) if p else None), **d))
        for a in self.order:
            if a not in self.found:
                raise Refused("npz_missing" if self.diag[a]["n_name_matches"] == 0 else "npz_sha256_mismatch", arm=a)
        for a in self.order:
            try:
                load_state(self.found[a], a, self.arms, light=True)
            except InputMismatch as exc:
                for inp in self.rec["inputs"]:
                    if inp["arm"] == a:
                        inp["metadata_problems"] = str(exc).split(";")
                raise Refused("npz_metadata_mismatch", arm=a) from exc
        _say(f"STAGE0 npz {len(self.order)}/{len(self.order)} ok")

    # -- cases ---------------------------------------------------------------
    def _folders(self):
        return ((self.args.npz_search, "<npz>"), (self.out, "<out>"))

    def _binding(self, case, a):
        return dict(self.binding_base, npz_sha256=self.arms[a]["npz_sha256"], case=case)

    def _case_file(self, cid):
        return self.out / "cases" / f"{cid}.json"

    def _vox_file(self, cid):
        return self.out / "vox" / f"{cid}.npz"

    def _load_reusable(self, case, keep_vox):
        p = self._case_file(case["case_id"])
        if not p.exists():
            return None
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        if d.get("binding") != self._binding(case, case["arm"]) or not d.get("ok"):
            return None
        if keep_vox:
            vf = self._vox_file(case["case_id"])
            if not vf.exists() or sha256_file(vf) != d.get("vox_file_sha256"):
                return None
        return d

    def _run_one(self, st, case, keep_vox=False):
        cached = self._load_reusable(case, keep_vox)
        if cached is not None:
            cached["reused"] = True
            return cached
        rec = dict(binding=self._binding(case, case["arm"]), case_id=case["case_id"], ok=False, metrics=None,
                   error=None, warnings=[], seconds=None, window_box=None, vox_file=None, vox_file_sha256=None)
        t = time.time()
        with warnings.catch_warnings(record=True) as wl:
            warnings.simplefilter("always")
            try:
                r = run_case(st, case, keep_vox=keep_vox)
                rec.update(ok=True, metrics=r["metrics"], window_box=r["window_box"])
                if keep_vox:
                    vf = self._vox_file(case["case_id"])
                    vf.parent.mkdir(parents=True, exist_ok=True)
                    tmp = vf.with_name(vf.name + ".tmp.npz")
                    np.savez_compressed(tmp, vox=r["vox"])
                    os.replace(tmp, vf)
                    rec.update(vox_file=vf.name, vox_file_sha256=sha256_file(vf))
            except Exception as exc:  # recorded, never printed
                rec["error"] = _error_record(exc, *self._folders())
        rec["warnings"] = [_scrub(f"{w.category.__name__}: {w.message}", *self._folders()) for w in wl][:50]
        rec["seconds"] = round(time.time() - t, 2)
        _write_json_atomic(self._case_file(case["case_id"]), rec)
        rec["reused"] = False
        return rec

    def _result_entry(self, case, run=None):
        e = dict(case_id=case["case_id"], kind=case["kind"], arm=case["arm"], shift_xy_dx=case["shift_xy_dx"],
                 window=case["window"], same_as=case["same_as"], computed=case["same_as"] is None,
                 reused=None, ok=None, seconds=None, metrics=None, error=None, warnings=[], window_box=None)
        if run is not None:
            e.update(reused=run.get("reused"), ok=run.get("ok"), seconds=run.get("seconds"), metrics=run.get("metrics"),
                     error=run.get("error"), warnings=run.get("warnings", []), window_box=run.get("window_box"))
        return e

    def _set_result(self, case, run=None):
        entry = self._result_entry(case, run)
        for i, r in enumerate(self.rec["results"]):
            if r["case_id"] == case["case_id"]:
                self.rec["results"][i] = entry
                return entry
        self.rec["results"].append(entry)
        return entry

    def run_cases(self):
        plan = SITE_PLAN[self.site]
        for c in self.cases:  # keep the registered order in the receipt
            self._set_result(c)
        c0_vox = {}
        # phase A: C0 of every arm must reproduce its receipt before anything else runs
        for a in self.order:
            case = next(c for c in self.cases if c["case_id"] == f"C0__{a}")
            st = load_state(self.found[a], a, self.arms)
            run = self._run_one(st, case, keep_vox=(a in plan["c1r"]))
            self._set_result(case, run)
            del st
            chk = (compare_c0(run["metrics"], self.arms[a]) if run.get("ok")
                   else {"pass": False, "reasons": ["c0_error"], "full_canon_match": False})
            self.rec["checks"]["c0_reproduction"][a] = chk
            self._progress()
            self._save()
            if not chk["pass"]:
                raise Refused("c0_reproduction_failed", arm=a)
            if a in plan["c1r"]:
                c0_vox[a] = (run, self._vox_file(case["case_id"]))
        # phase B: the other registered cases, arm by arm
        for a in self.order:
            todo = [c for c in self.cases if c["arm"] == a and c["kind"] != "C0" and c["same_as"] is None]
            if not todo:
                continue
            st = load_state(self.found[a], a, self.arms)
            for case in todo:
                keep = case["kind"] == "C1R"
                run = self._run_one(st, case, keep_vox=keep)
                entry = self._set_result(case, run)
                if keep:
                    c0run, c0vf = c0_vox[a]
                    if run.get("ok") and c0run.get("ok"):
                        with np.load(c0vf) as v0, np.load(self._vox_file(case["case_id"])) as v1:
                            self.rec["checks"]["roll"] = dict(
                                arm=a, case_id=case["case_id"],
                                **roll_check(v0["vox"], v1["vox"], c0run["metrics"], entry["metrics"],
                                             [int(v) for v in case["shift_xy_dx"]]))
                    else:
                        self.rec["checks"]["roll"] = dict(arm=a, case_id=case["case_id"], status="FAIL", reason="case_error")
                self._progress()
                self._save()
            del st

    def run_analyze(self):
        bm_path = Path(bm.__file__).resolve()
        for r in self.anz:
            a = r["arm"]
            npz = self.found[a]
            out_file = self.out / "anz" / r["out_name"]
            meta_file = self.out / "anz" / (Path(r["out_name"]).stem + ".meta.json")
            binding = dict(self.binding_base, npz_sha256=self.arms[a]["npz_sha256"], argv_tail=r["argv_tail"])
            entry = dict(case_id=r["case_id"], arm=a, tag=r["tag"], argv_tail=r["argv_tail"], out_name=r["out_name"],
                         rc=None, out_sha256=None, reused=False, seconds=None, analysis=None, stdout_sha256=None,
                         stderr_bytes=None)
            meta = None
            if meta_file.exists() and out_file.exists():
                try:
                    meta = json.loads(meta_file.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    meta = None
                if not (meta and meta.get("binding") == binding and meta.get("out_sha256") == sha256_file(out_file)):
                    meta = None
            if meta is None:
                out_file.parent.mkdir(parents=True, exist_ok=True)
                logs = self.out / "logs"
                logs.mkdir(parents=True, exist_ok=True)
                for f in (out_file, meta_file):
                    if f.exists():
                        f.unlink()
                cmd = ([sys.executable, "-B", str(bm_path), "ANALYZE_STATE", "--state-npz", str(npz)]
                       + list(r["argv_tail"]) + ["--out", str(out_file)])
                t = time.time()
                lo, le = logs / (r["case_id"] + ".stdout"), logs / (r["case_id"] + ".stderr")
                with open(lo, "wb") as fo, open(le, "wb") as fe:
                    p = subprocess.run(cmd, stdout=fo, stderr=fe, cwd=str(self.out))
                meta = dict(binding=binding, rc=p.returncode, seconds=round(time.time() - t, 2),
                            out_sha256=(sha256_file(out_file) if out_file.exists() else None),
                            stdout_sha256=sha256_file(lo), stderr_bytes=os.path.getsize(le))
                _write_json_atomic(meta_file, meta)
            else:
                entry["reused"] = True
            entry.update(rc=meta["rc"], seconds=meta["seconds"], out_sha256=meta["out_sha256"],
                         stdout_sha256=meta.get("stdout_sha256"), stderr_bytes=meta.get("stderr_bytes"))
            if out_file.exists():
                try:
                    entry["analysis"] = json.loads(out_file.read_text(encoding="utf-8")).get("analysis")
                except ValueError:
                    entry["analysis"] = None
            self.rec["analyze_state"].append(entry)
            if r["tag"] == "rgb0":
                c0 = next((x for x in self.rec["results"] if x["case_id"] == f"C0__{a}"), None)
                ana = entry["analysis"]
                same = bool(ana is not None and c0 is not None and c0["metrics"] is not None and canon_sha256(
                    {k: v for k, v in ana.items() if k not in ANZ_EXTRA_KEYS}) == canon_sha256(c0["metrics"]))
                self.rec["checks"]["c0_vs_analyze_state_rgb0"][a] = dict(equal=same)
            self._progress()
            self._save()

    def finish(self):
        flags = self.rec["checks"]["technical_flags"]
        for r in self.rec["results"]:
            if not r["computed"]:
                continue
            if not r["ok"]:
                flags.append(f"case_error:{r['case_id']}")
            elif not r["metrics"].get("fv_converged"):
                flags.append(f"fv_not_converged:{r['case_id']}")
        for r in self.rec["analyze_state"]:
            if r["rc"] != 0:
                flags.append(f"analyze_state_rc_{r['rc']}:{r['case_id']}")
        for a, v in self.rec["checks"]["c0_vs_analyze_state_rgb0"].items():
            if not v["equal"]:
                flags.append(f"c0_vs_analyze_state_rgb0_differs:{a}")
        roll = self.rec["checks"]["roll"]
        if SITE_PLAN[self.site]["c1r"] and (roll is None or roll.get("status") == "FAIL"):
            flags.append("roll_check_fail")
        for inp in self.rec["inputs"]:
            inp["sha256_after"] = sha256_file(self.found[inp["arm"]])
            if inp["sha256_after"] != inp["sha256_expected"]:
                flags.append(f"npz_changed_during_run:{inp['arm']}")
        self.rec["derived"] = derive_site(self.rec["results"], self.site, self.arms)
        if self.site == "labpc":
            by_id = {r["case_id"]: r for r in self.rec["results"]}
            self.rec["derived"]["shares"] = site_shares(by_id, route_relevant_flags(flags))
        return self._end(RC_FLAGS if flags else RC_OK, "DONE")

    def run(self):
        _say(f"STAGE0 begin site={self.site} npz={len(self.order)} steps={self.n_steps}")
        try:
            self.verify_inputs()
        except Refused as r:
            return self.refuse(r, write=not self.args.check_only)
        if self.args.check_only:
            _say("STAGE0 check ok")
            return RC_OK
        self.out.mkdir(parents=True, exist_ok=True)
        self._save()
        try:
            self.run_cases()
            self.run_analyze()
            return self.finish()
        except Refused as r:
            self.rec["stop_codes"].append(r.code)
            _say(f"STAGE0 STOP rc={RC_C0_STOP} code={r.code}" + (f" arm={r.arm}" if r.arm else ""))
            return self._end(RC_C0_STOP, "STOPPED_C0")

    def refuse(self, r, write=True):
        self.rec["stop_codes"].append(r.code)
        _say(f"STAGE0 STOP rc={RC_REFUSED} code={r.code}" + (f" arm={r.arm}" if r.arm else ""))
        if not write:
            return RC_REFUSED
        self.out.mkdir(parents=True, exist_ok=True)
        return self._end(RC_REFUSED, "REFUSED")


def cmd_run(args):
    try:
        runner = Runner(args)
    except Refused as r:
        _say(f"STAGE0 STOP rc={RC_REFUSED} code={r.code}" + (f" arm={r.arm}" if r.arm else ""))
        return RC_REFUSED
    try:
        return runner.run()
    except KeyboardInterrupt:
        _say(f"STAGE0 STOP rc={RC_INTERRUPTED} code=interrupted")
        try:
            return runner._end(RC_INTERRUPTED, "INTERRUPTED")
        except Exception:  # noqa: BLE001
            return RC_INTERRUPTED
    except Exception as exc:  # noqa: BLE001 - recorded in the receipt, never printed
        runner.rec["error"] = _error_record(exc, *runner._folders())
        _say(f"STAGE0 STOP rc={RC_ERROR} code=internal_error")
        try:
            runner.out.mkdir(parents=True, exist_ok=True)
            return runner._end(RC_ERROR, "ERROR")
        except Exception:  # noqa: BLE001
            return RC_ERROR


def cmd_report(args):
    try:
        lab = json.loads(Path(args.labpc).read_text(encoding="utf-8"))
        ibb = json.loads(Path(args.ibb).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        _say(f"STAGE0 STOP rc={RC_REFUSED} code=report_input_unreadable")
        return RC_REFUSED
    rep = derive_report(lab, ibb)
    rc = RC_OK if rep["status"] == "OK" else RC_REFUSED
    if rc:
        _say(f"STAGE0 STOP rc={rc} code=report_refused")
    out = Path(args.out)
    _write_json_atomic(out, rep)
    _say(f"STAGE0 report rc={rc} out={out.name} sha256={sha256_file(out)}")
    return rc


def cmd_cases(args):
    sys.stdout.write(json.dumps(dict(site=args.site, case_plan_sha256=case_plan_sha256(),
                                     registry_sha256=registry_sha256(ARMS), cases=build_cases(args.site),
                                     analyze_state=build_analyze_cases(args.site)), indent=1, ensure_ascii=False) + "\n")
    return RC_OK


def main(argv=None):
    p = argparse.ArgumentParser(description="Suyoung 3D Wave 1E extended stage 0 (read-only CPU re-analysis of saved state npz)")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("RUN", help="verify the registered npz, run the registered stage-0 cases, write one receipt")
    r.add_argument("--site", required=True, choices=SITES)
    r.add_argument("--npz-search", required=True, type=Path, help="folder searched (depth 6) for the registered file names")
    r.add_argument("--out-dir", required=True, type=Path)
    r.add_argument("--check-only", action="store_true", help="verify code and inputs only; write nothing")
    r.add_argument("--registry-json", type=Path, default=None, help="synthetic tests only (receipt becomes TEST_ONLY)")
    q = sub.add_parser("REPORT", help="cross-site report from a lab PC receipt and an ibb receipt")
    q.add_argument("--labpc", required=True, type=Path)
    q.add_argument("--ibb", required=True, type=Path)
    q.add_argument("--out", required=True, type=Path)
    c = sub.add_parser("CASES", help="print the registered case table of a site (parameters only, no values)")
    c.add_argument("--site", required=True, choices=SITES)
    args = p.parse_args(argv)
    if args.cmd == "RUN":
        return cmd_run(args)
    if args.cmd == "REPORT":
        return cmd_report(args)
    return cmd_cases(args)


if __name__ == "__main__":
    sys.exit(main())
