#!/usr/bin/env python3
"""Independent intake check of the two P1 in agy W1E-HOLD-1208 (floor BC · lid BC).

Development data only (DEVELOPMENT_DATA_ONLY / WAVE1E_M3_8C_LAB20261014) · report only · not a verdict.
Reads repository files only: the producer source as text (no import), the Wave 1C / 1D / 1E receipt JSONs
and the Wave 1E SHA256SUMS listing.  No npz, no simulation, no GPU, no server.  Python stdlib + numpy.
Written without reusing the agy verification script (own definitions, own float32 paths).

Run:  python3 docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/agy_w1e_hold_intake_check_20261208.py
"""
from __future__ import annotations

from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import struct

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
PRODUCER = ROOT / "scripts" / "suyoung_3d_am_benchmark.py"
W1E_OUT = ROOT / "docs/data/suyoung_3d_wave1e_ibb_20261208/return_399839/out"
W1D_DIR = ROOT / "docs/data/suyoung_3d_wave1d_ibb_20261207"
W1C_DIR = ROOT / "docs/data/suyoung_3d_wave1c_ibb_20261207"
ARITH = ROOT / "docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/hold_diagnosis_arith_20261208.py"

JUMP_GPA = 0.012      # same jump size as the agy claim (12 MPa between two trace rows)
LAST_ROWS = 80        # same window as the agy claim (last 80 load rows)


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def load(p: Path) -> dict:
    return json.loads(p.read_text(encoding="utf-8"))


def f32_round(x: float) -> float:
    """Round a double to the nearest float32 with the C cast (stdlib only, no numpy)."""
    return struct.unpack("<f", struct.pack("<f", x))[0]


def kmax_numpy(dx: float, zf: float, kmax_try: int = 64) -> int:
    dxf, zff = np.float32(dx), np.float32(zf)
    return max(k for k in range(kmax_try) if np.float32(k) * dxf <= zff)


def kmax_exact_once(dx: float, zf: float, kmax_try: int = 64) -> int:
    """float32 constants, exact product of two float32 (fits a double), one rounding to float32."""
    dxf, zff = f32_round(dx), f32_round(zf)
    out = None
    for k in range(kmax_try):
        prod = Fraction(f32_round(float(k))) * Fraction(dxf)      # exact
        prod_f32 = f32_round(float(prod))                          # float(prod) is exact (<= 48 bits)
        if Fraction(prod_f32) <= Fraction(zff):
            out = k
    return out


def kmax_reassoc(dx: float, zf: float) -> int:
    """If a compiler rewrote k*dx <= zf into k <= zf/dx (constants folded exactly)."""
    q = Fraction(f32_round(zf)) / Fraction(f32_round(dx))
    return math.floor(q)


def grid_dx(a: dict) -> float:
    nx = int(round(a["box_um"][0] * a["cells_per_d_se"] / a["d_se_um"]))
    return 1.0 / float(nx)


def receipts():
    out = []
    for wave, d, pat in (("W1C", W1C_DIR, "w1c_*.json"), ("W1D", W1D_DIR, "w1d_*.json"), ("W1E", W1E_OUT, "w1e_*.json")):
        for p in sorted(d.glob(pat)):
            a = load(p)
            if "trace" in a and "z_floor_box" in a:
                out.append((wave, p, a))
    return out


def find_lines(src_lines, pattern):
    rx = re.compile(pattern)
    return [(i + 1, ln.strip()) for i, ln in enumerate(src_lines) if rx.search(ln)]


def main() -> int:
    print("=" * 100)
    print("agy W1E-HOLD-1208 intake check — P1-01 floor BC · P1-02 lid BC (receipts + code text only · report only)")
    print("=" * 100)

    src = PRODUCER.read_text(encoding="utf-8").splitlines()
    R = receipts()
    by = {p.stem: a for _, p, a in R}
    print(f"\n[K0] inputs: producer {rel(PRODUCER)} sha256 {sha256(PRODUCER)} · receipts W1C "
          f"{sum(w == 'W1C' for w, _, _ in R)} · W1D {sum(w == 'W1D' for w, _, _ in R)} · W1E {sum(w == 'W1E' for w, _, _ in R)}")

    # ------------------------------------------------------------------ K1 code lines
    print("\n[K1] producer lines (code text)")
    checks = [
        ("floor value", r"z_floor_box = \(float\(z_floor_base_cells\) \+ sz\) \* dx"),
        ("floor base cells", r"z_floor_base_cells = max\(2, int\(round\(float\(z_floor_base_um\) / dx_um\)\)\)"),
        ("kernel signature", r"def substep_kernel\(z_lid: ti\.f32, v_plate_z: ti\.f32, is_unload: ti\.i32\)"),
        ("default fp", r"default_fp=ti\.f32, random_seed"),
        ("node height", r"z_node = ti\.cast\(k, ti\.f32\) \* dx$"),
        ("floor BC", r"if z_node <= z_floor_box and gv\[2\] < 0\.0:"),
        ("lid BC", r"if z_node >= z_lid and gv\[2\] > v_plate_z:"),
        ("plate-stopped call (warm-up, hold)", r"substep_kernel\(z_lid, 0\.0, 2\)"),
        ("grid damping in hold/unload", r"gv = gv / \(1\.0 \+ damp_ul_c\)"),
        ("porosity per frame", r"por_fr = 1\.0 - solid_vol_box / \(box_area \* max\(z_lid - z_floor_box, dx\)\)"),
        ("voxel origin", r"z_origin = float\(z_floor_box\)"),
        ("voxel layer count", r"nz_bed = max\(4, int\(round\(\(float\(z_top_box\) - z_origin\) / dx\)\)\)"),
        ("voxel call at load", r"se_pts_load, am_c_load_box, am_r_box, nx, ny, z_floor_box, z_after_load, lx_um, ly_um,"),
        ("shift CLI", r'"--grid-origin-shift", type=float, nargs="\+"'),
        ("scalar shift -> x,y,z", r"vals = \[float\(val\), float\(val\), float\(val\)\]"),
    ]
    for label, pat in checks:
        hits = find_lines(src, pat)
        lines = ", ".join(f"L{n}" for n, _ in hits) if hits else "NOT FOUND"
        print(f"  {label:34s}: {len(hits)} hit(s) at {lines}")
    # where the floor/lid BC sit inside the kernel
    for n, _ in find_lines(src, r"if z_node <= z_floor_box and gv\[2\] < 0\.0:"):
        head = next(src[j].strip() for j in range(n - 1, 0, -1) if src[j].strip().startswith("# "))
        print(f"    floor BC L{n} sits under kernel comment: {head!r}")

    # ------------------------------------------------------------------ K2 float32 floor plane
    print("\n[K2] pinned floor plane k_max (largest k with float32(k*dx) <= float32(z_floor_box)) · three evaluation paths")
    print("     A = numpy float32 · B = stdlib exact product + one float32 rounding · C = reassociated k <= zf/dx")
    for cells in (6, 8, 10, 12):
        nx = 20 * cells
        dx = 1.0 / float(nx)
        dx_um = 20.0 / float(nx)
        z_base = max(2, int(round(0.50 / dx_um)))
        prod = f32_round(float(Fraction(f32_round(float(z_base))) * Fraction(f32_round(dx))))
        print(f"  {cells:2d}c nx={nx} z_base={z_base}: f32(z_base)*f32(dx) -> {prod:.10f} · f32(z_floor) = "
              f"{f32_round(z_base * dx):.10f} · passes = {prod <= f32_round(z_base * dx)}")
        cells_out = []
        for sz in (0.0, 0.25, 0.50, 0.75):
            zf = (float(z_base) + sz) * dx
            ka, kb, kc = kmax_numpy(dx, zf), kmax_exact_once(dx, zf), kmax_reassoc(dx, zf)
            same = "same" if ka == kb == kc else f"DIFF A{ka} B{kb} C{kc}"
            cells_out.append(f"sz {sz:.2f}: k={ka} ({ka - (z_base + sz):+.2f} dx, {same})")
        print("      " + " | ".join(cells_out))

    # ------------------------------------------------------------------ K3 floor offset of every receipt
    print("\n[K3] every receipt: nominal floor z_floor_box/dx, pinned plane k_max (float32), offset = k_max - nominal [dx]")
    print("     z_floor_box rebuilt as (z_base + sz)*dx like the producer (the receipt keeps it rounded to 6 decimals)")
    groups = {}
    for wave, p, a in R:
        dx = grid_dx(a)
        dx_um = dx * a["box_um"][0]
        z_base = max(2, int(round(0.50 / dx_um)))
        sz = float(a["grid_origin_shift_dx"][2])
        zf = (float(z_base) + sz) * dx
        if abs(zf - a["z_floor_box"]) > 1e-6:
            print(f"  !! {p.stem}: rebuilt z_floor_box {zf!r} != receipt {a['z_floor_box']!r}")
        k = kmax_numpy(dx, zf)
        if k != kmax_exact_once(dx, zf) or k != kmax_numpy(dx, a["z_floor_box"]):
            print(f"  !! {p.stem}: k_max differs between paths")
        off = round(k - zf / dx, 4)
        groups.setdefault(off, []).append(f"{wave}:{p.stem}")
        print(f"  {wave} {p.stem:34s} cells {a['cells_per_d_se']:2d} shift {a['grid_origin_shift_dx']} "
              f"z_floor/dx {zf / dx:.4f} k_max {k} offset {off:+.2f}")
    for off in sorted(groups):
        print(f"  offset {off:+.2f} dx: {len(groups[off])} arms")

    # ------------------------------------------------------------------ K4 shift pairs: which floor model fits
    print("\n[K4] shift pairs (sh05 vs base): observed absolute moves vs three floor models [dx]")
    print("     M0 floor follows nominal z_floor_box (+0.50) · M1 integer planes, exact arithmetic · M2 integer planes, float32")
    pairs = [
        ("W1E 8c", "w1e_m3_mu25_v0025_8c_s101", "w1e_m3_mu25_v0025_8c_sh05"),
        ("W1D 8c", "w1d_m3_mu25_v0025_8c", "w1d_m3_mu25_v0025_8c_sh05"),
        ("W1D 6c", "w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v0025_6c_sh05"),
        ("W1C 6c", "w1c_m3_mu25_v005_s101", "w1c_m3_mu25_v005_6c_sh05"),
    ]
    for lbl, kb, ks in pairs:
        b, s = by[kb], by[ks]
        dx = grid_dx(b)
        dx_um = dx * b["box_um"][0]
        d_lid = (s["z_after_load_box"] - b["z_after_load_box"]) / dx
        am_b = np.array(b["am_centers_load_um"], dtype=np.float64)[:, 2] + b["z_floor_um"]
        am_s = np.array(s["am_centers_load_um"], dtype=np.float64)[:, 2] + s["z_floor_um"]
        d_am = float(np.mean(am_s - am_b)) / dx_um
        m0 = (s["z_floor_box"] - b["z_floor_box"]) / dx
        zb, zs = b["z_floor_box"] / dx, s["z_floor_box"] / dx
        m1 = math.floor(zs + 1e-9) - math.floor(zb + 1e-9)
        m2 = kmax_numpy(dx, s["z_floor_box"]) - kmax_numpy(dx, b["z_floor_box"])
        obs = 0.5 * (d_lid + d_am)
        res = {"M0": abs(obs - m0), "M1": abs(obs - m1), "M2": abs(obs - m2)}
        best = min(res.values())
        fits = " = ".join(k for k in ("M0", "M1", "M2") if abs(res[k] - best) < 1e-12)
        print(f"  {lbl}: lid {d_lid:+.4f} · mean AM centre {d_am:+.4f} · models M0 {m0:+.2f} M1 {m1:+d} M2 {m2:+d} "
              f"-> closest {fits} (|residual| {best:.3f}) · M0 residual {res['M0']:.3f}")

    # ------------------------------------------------------------------ K5 the 8c pair numbers
    print("\n[K5] W1E 8c base vs sh05 (receipt fields)")
    b, s = by["w1e_m3_mu25_v0025_8c_s101"], by["w1e_m3_mu25_v0025_8c_sh05"]
    dx = grid_dx(b)
    dx_um = dx * b["box_um"][0]
    h_b = b["z_after_load_box"] - b["z_floor_box"]
    h_s = s["z_after_load_box"] - s["z_floor_box"]
    print(f"  d(h)/dx from z_after_load_box - z_floor_box = {(h_s - h_b) / dx:+.4f} · from z_lid_load_target_um = "
          f"{(s['z_lid_load_target_um'] - b['z_lid_load_target_um']) / dx_um:+.4f}")
    for tag, a in (("base", b), ("sh05", s)):
        vl = a["voxel_load"]
        k = kmax_numpy(dx, a["z_floor_box"])
        nzb = int(vl["vox_grid"][2])
        win_lo = a["z_floor_box"] / dx
        win_hi = win_lo + nzb
        lid = a["z_after_load_box"] / dx
        print(f"  {tag}: eps_z first/last bin {vl['eps_z_10bins'][0]} / {vl['eps_z_10bins'][-1]} · voxel window "
              f"[{win_lo:.2f}, {win_hi:.2f}] dx (nz_bed {nzb}) · pinned plane {k} · window bottom - pinned "
              f"{win_lo - k:+.2f} · window top - lid {win_hi - lid:+.3f} · phi_se_voxel {vl['phi_se_voxel']} · tau2 {vl['tau2_bulk_fv']}")
    print("  voxel window of every W1E arm (window = [z_floor_box, z_floor_box + nz_bed*dx], nz_bed = round(h/dx)):")
    for wave, p, a in R:
        if wave != "W1E":
            continue
        dxa = grid_dx(a)
        nzb = int(a["voxel_load"]["vox_grid"][2])
        lo = a["z_floor_box"] / dxa
        k = kmax_numpy(dxa, a["z_floor_box"])
        top_minus_lid = lo + nzb - a["z_after_load_box"] / dxa
        print(f"    {p.stem:30s} window bottom - pinned plane {lo - k:+.2f} dx · window top - lid {top_minus_lid:+.3f} dx")
    # phi with the floor at the pinned plane (F0) and at pinned - 0.5 dx (F1)
    def phi_ref(a, extra_dx):
        h_um = a["z_lid_load_target_um"]
        k = kmax_numpy(grid_dx(a), a["z_floor_box"])
        gap_um = (a["z_floor_box"] / grid_dx(a) - k + extra_dx) * grid_dx(a) * a["box_um"][0]
        return a["phi_at_target"] * h_um / (h_um + gap_um)
    raw = abs(s["phi_at_target"] - b["phi_at_target"])
    f0 = abs(phi_ref(s, 0.0) - phi_ref(b, 0.0))
    f1 = abs(phi_ref(s, 0.5) - phi_ref(b, 0.5))
    print(f"  shift |d phi|: recorded {raw:.5f} ({raw / 0.005:.3f} of 0.005) · floor at pinned plane {f0:.5f} "
          f"({f0 / 0.005:.3f}) · floor at pinned - 0.5 dx {f1:.5f} ({f1 / 0.005:.3f}) · from absolute lid move "
          f"{b['phi_at_target'] * abs(s['z_after_load_box'] - b['z_after_load_box']) / h_b:.5f}")
    h_um = b["z_lid_load_target_um"]
    for sz in (0.25, 0.50, 0.75):
        bias = b["phi_at_target"] * (sz * dx_um) / (h_um - sz * dx_um)
        print(f"  scalar shift {sz:.2f} on 8c (floor stays at k=4, same bed): recorded phi would read +{bias:.5f} high "
              f"({bias / 0.005:.3f} of the 0.005 line)")
    c6, c8, c10 = by["w1e_m3_mu25_v0025_6c_s101"], b, by["w1e_m3_mu25_v0025_10c_s101"]
    for tag, extra in (("recorded", None), ("floor at pinned plane", 0.0), ("floor at pinned - 0.5 dx", 0.5)):
        if extra is None:
            p6, p8, p10 = c6["phi_at_target"], c8["phi_at_target"], c10["phi_at_target"]
        else:
            p6, p8, p10 = phi_ref(c6, extra), phi_ref(c8, extra), phi_ref(c10, extra)
        r_phi = abs(p8 - p6) / abs(p10 - p8)
        print(f"  6c -> 8c -> 10c phi ({tag}): {p6:.5f} {p8:.5f} {p10:.5f} · 6c-8c {abs(p8 - p6):.5f} · "
              f"8c-10c {abs(p10 - p8):.5f} · R(phi) {r_phi:.4f}")

    print("  past pair readings with the floor at the pinned plane (reading only · recorded numbers and verdicts unchanged):")
    past = [
        ("W1C 6c shift (Mach 0.005)", "w1c_m3_mu25_v005_s101", "w1c_m3_mu25_v005_6c_sh05"),
        ("W1D 6c shift", "w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v0025_6c_sh05"),
        ("W1D 8c shift (report-only)", "w1d_m3_mu25_v0025_8c", "w1d_m3_mu25_v0025_8c_sh05"),
        ("W1E 8c shift (gate)", "w1e_m3_mu25_v0025_8c_s101", "w1e_m3_mu25_v0025_8c_sh05"),
        ("W1C 6c -> 8c (Mach 0.005)", "w1c_m3_mu25_v005_s101", "w1c_m3_mu25_v005_8c"),
        ("W1D 6c -> 8c", "w1d_m3_mu25_v0025_s101", "w1d_m3_mu25_v0025_8c"),
        ("W1E 6c -> 8c", "w1e_m3_mu25_v0025_6c_s101", "w1e_m3_mu25_v0025_8c_s101"),
        ("W1E 8c -> 10c (gate)", "w1e_m3_mu25_v0025_8c_s101", "w1e_m3_mu25_v0025_10c_s101"),
    ]
    for lbl, ka, kb in past:
        a1, a2 = by[ka], by[kb]
        raw_d = abs(a2["phi_at_target"] - a1["phi_at_target"])
        cor_d = abs(phi_ref(a2, 0.0) - phi_ref(a1, 0.0))
        print(f"    {lbl:28s} |d phi| recorded {raw_d:.5f} -> floor at pinned plane {cor_d:.5f}")

    # ------------------------------------------------------------------ K6 lid plane crossings vs top-pressure jumps
    print(f"\n[K6] lid crossings vs top-pressure jumps (>= {JUMP_GPA * 1000:.0f} MPa between rows) · last {LAST_ROWS} load rows")
    print("     d_after = (plane just above the lid) - lid  [dx] = how far the lid is past the last plane it crossed")

    def crossing_table(a, verbose=False):
        dx = grid_dx(a)
        lx = a["box_um"][0]
        lr = [r for r in a["trace"] if r["phase"] == "load"][-LAST_ROWS:]
        z = np.array([(a["z_floor_box"] + r["z_lid_um"] / lx) / dx for r in lr])
        pt = np.array([r["p_top_gpa"] for r in lr])
        jump = np.diff(pt) >= JUMP_GPA
        cross = np.floor(z[:-1]) != np.floor(z[1:])
        d_after = np.ceil(z[1:]) - z[1:]
        bins = [0.0, 0.25, 0.5, 0.75, 1.0000001]
        hj = np.histogram(d_after[jump], bins=bins)[0].tolist()
        ha = np.histogram(d_after, bins=bins)[0].tolist()
        if verbose:
            for i in np.nonzero(jump)[0]:
                print(f"      jump step {lr[i]['step']}->{lr[i + 1]['step']} lid {z[i]:.4f}->{z[i + 1]:.4f} dx "
                      f"p_top {pt[i]:.5f}->{pt[i + 1]:.5f} · crossed in this interval {bool(cross[i])} · d_after {d_after[i]:.3f}")
        return dict(n_jump=int(jump.sum()), n_cross=int(cross.sum()), hj=hj, ha=ha,
                    travel=float(np.median(-np.diff(z))))

    one = by["w1e_m3_mu25_v0025_8c_s101"]
    t = crossing_table(one, verbose=True)
    print(f"  w1e_m3_mu25_v0025_8c_s101: lid travel {t['travel']:.4f} dx/row ({1.0 / t['travel']:.2f} rows per cell) · "
          f"crossings {t['n_cross']} · jumps {t['n_jump']} · jumps by d_after quarter {t['hj']} · all rows by quarter {t['ha']}")
    tot = {}
    for wave, p, a in R:
        if wave == "W1C":
            continue
        t = crossing_table(a)
        k = (wave, a["platen_mach"] <= 0.0025)
        tt = tot.setdefault(k, [0, 0])
        tt[0] += t["hj"][0]
        tt[1] += t["n_jump"]
        if wave == "W1E":
            print(f"  {p.stem:30s} travel {t['travel']:.4f} · crossings {t['n_cross']:2d} · jumps {t['n_jump']:2d} · "
                  f"jumps by quarter {t['hj']} · rows by quarter {t['ha']}")
    for (wave, slow), (n_in, n_all) in sorted(tot.items()):
        print(f"  {wave} Mach {'<= 0.0025' if slow else '>  0.0025'}: jumps within 0.25 dx after a crossing {n_in}/{n_all}")

    # ------------------------------------------------------------------ K7 target moment vs crossing
    print("\n[K7] target moment: lid position past the last crossed plane (d_after = 1 - frac) · W1E eight arms")
    n_near = 0
    w1e = [(p, a) for w, p, a in R if w == "W1E"]
    for p, a in w1e:
        zt = a["z_after_load_box"] / grid_dx(a)
        frac = zt - math.floor(zt)
        d_after = 1.0 - frac
        near = d_after <= 0.25
        n_near += near
        print(f"  {p.stem:30s} frac {frac:.3f} · d_after {d_after:.3f} · within 0.25 dx after a crossing {near} · "
              f"p_bot-p_top at target {a['p_bot_at_target_gpa'] - a['p_top_at_target_gpa']:+.5f} GPa")
    n = len(w1e)
    tail = sum(math.comb(n, k) * 0.25 ** k * 0.75 ** (n - k) for k in range(n_near, n + 1))
    print(f"  {n_near}/{n} arms reached the target within 0.25 dx after a crossing · chance if the phase were uniform "
          f"= P(X >= {n_near}), X ~ Bin({n}, 0.25) = {tail:.5f}")
    for stem in ("w1e_m3_mu25_v0025_8c_s101", "w1e_m3_mu25_v0025_8c_s202", "w1e_m3_mu25_v0025_8c_s303"):
        a = by[stem]
        dx = grid_dx(a)
        lx = a["box_um"][0]
        lr = [r for r in a["trace"] if r["phase"] == "load"]
        z = [(a["z_floor_box"] + r["z_lid_um"] / lx) / dx for r in lr]
        last = max(i for i in range(1, len(lr)) if math.floor(z[i - 1]) != math.floor(z[i]))
        peak = max(r["p_top_gpa"] for r in lr[last:last + 3])
        print(f"  {stem}: last crossing in rows {lr[last - 1]['step']}->{lr[last]['step']} (plane {math.floor(z[last - 1])}) · "
              f"p_top {lr[last - 1]['p_top_gpa']:.5f}->{lr[last]['p_top_gpa']:.5f} · peak within 2 rows {peak:.5f} · "
              f"target step {a['steps_load']} = {a['steps_load'] - lr[last]['step']} steps after that row")

    # ------------------------------------------------------------------ K8 hold-end ratio · damping arithmetic
    print("\n[K8] hold end: p_bot/p_top correlations (27 receipts) · hold damping arithmetic")
    mach = np.array([a["platen_mach"] for _, _, a in R])
    famb = np.array([a["f_am_bot_at_target"] for _, _, a in R])
    ratio = np.array([a["p_bot_hold_end_gpa"] / a["p_top_hold_end_gpa"] for _, _, a in R])
    sel = mach == 0.0025
    print(f"  corr(ratio, Mach) {np.corrcoef(ratio, mach)[0, 1]:+.4f} · corr(ratio, f_am_bot) {np.corrcoef(ratio, famb)[0, 1]:+.4f} "
          f"· Mach 0.0025 only (n {int(sel.sum())}) corr(ratio, f_am_bot) {np.corrcoef(ratio[sel], famb[sel])[0, 1]:+.4f}")
    for m in sorted(set(mach.tolist())):
        r = ratio[mach == m]
        print(f"    Mach {m}: n {len(r)} · ratio mean {float(np.mean(r)):.3f} · range {float(np.min(r)):.3f}-{float(np.max(r)):.3f}")
    a = by["w1e_m3_mu25_v0025_8c_s101"]
    c_p = a["v_wall"] / a["platen_mach"]
    m_se = a["e_se_gpa"] * (1 - a["nu_se"]) / ((1 + a["nu_se"]) * (1 - 2 * a["nu_se"]))
    h_ref = a["h_bed_init_um"] / a["box_um"][0]
    cdt = 2.0 * a["damp_unload_zeta"] * (math.pi * c_p / (2.0 * h_ref)) * a["dt"]
    print(f"  8c: c_p = v_wall/Mach = {c_p:.5f} box/time · c_p^2 = {c_p ** 2:.4f} vs E(1-nu)/((1+nu)(1-2nu)) = {m_se:.4f} GPa · "
          f"c_m*dt = {cdt:.4e} per step · velocity factor over {a['steps_hold']} hold steps = {(1.0 + cdt) ** (-a['steps_hold']):.4f}")
    for p, a in w1e:
        dpt = a["p_top_at_target_gpa"] - a["p_top_hold_end_gpa"]
        print(f"    {p.stem:30s} hold drop of p_top / (M*Mach) = {dpt / (m_se * a['platen_mach']):.3f} · "
              f"p_bot/p_top at hold end {a['p_bot_hold_end_gpa'] / a['p_top_hold_end_gpa']:.3f}")

    # ------------------------------------------------------------------ K9 small P2/P3 spot checks
    print("\n[K9] spot checks (P2-03 · P3-01 · P3-02)")
    sums = [ln.split() for ln in (W1E_OUT / "SHA256SUMS").read_text(encoding="utf-8").splitlines() if ln.strip()]
    print(f"  SHA256SUMS entries {len(sums)} · of which .npz {sum(1 for x in sums if x[-1].endswith('.npz'))}")
    ar = ARITH.read_text(encoding="utf-8").splitlines()
    hits = [n for n, ln in enumerate(ar, 1) if "relative_to(ROOT)" in ln]
    print(f"  arithmetic script prints relative_to(ROOT) at L{hits} · as_posix used there: "
          f"{any('as_posix' in ar[n - 1] for n in hits)}")
    r8 = sorted((a["p_bot_hold_end_gpa"] / a["p_top_hold_end_gpa"], p.stem, a["mu_am_se"]) for p, a in w1e
                if a["cells_per_d_se"] == 8 and a["platen_mach"] == 0.0025)
    print("  8c Mach 0.0025 hold-end p_bot/p_top: " + " · ".join(f"{s} mu {m} {v:.4f}" for v, s, m in r8))
    sps = sorted((a["steps_per_sec"], p.stem) for p, a in w1e if a["cells_per_d_se"] == 8)
    print(f"  slowest 8c arm: {sps[0][1]} {sps[0][0]} steps/s · fastest {sps[-1][1]} {sps[-1][0]}")

    print("\nend · exit 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
