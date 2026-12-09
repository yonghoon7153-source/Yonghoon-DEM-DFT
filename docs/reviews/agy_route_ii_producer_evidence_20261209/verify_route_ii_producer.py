#!/usr/bin/env python3
"""Independent deterministic verification script for W1E-RII-1209.

Scope: Suyoung 3D Wave 1E Route (ii) producer wall-BC fix
  - Main diff: 66c2349de..662634c3d (scripts/suyoung_3d_am_benchmark.py)
  - Auxiliary Q9 diff: 662634c3d..afd05b631 (lid (a') ramp args; legacy/(a) non-regression only)
Pure Python + NumPy only (no Taichi execution, no network, no timestamps, no host paths).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import zipfile

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
BCFIX_DIR = REPO / "docs" / "reviews" / "suyoung_3d_wave1e_m3_8c_qual_20261208" / "bcfix_route_ii_20261209"
sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def binom_tail(k: int, n: int, p: float = 0.25) -> float:
    return sum(math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i)) for i in range(k, n + 1))


def sim_ramp_impulse(dz_dx: float, w: float = 1.0, shape: str = "linear") -> tuple[float, float, float, float]:
    """Single-node kinematic double-clamp (Stage 3 + Stage 7) impulse profile across a lid ramp."""
    k = 20.0
    z = k + 0.5 * w
    v = 1.0
    imps = []
    zs = []
    for _ in range(int(math.ceil(w / dz_dx)) + 5):
        z -= dz_dx
        t = min(max((k + 0.5 * w - z) / w, 0.0), 1.0)
        c = t if shape == "linear" else t * t * (3.0 - 2.0 * t)
        imp1 = c * v
        v = (1.0 - c) * v
        imp2 = c * v
        v = (1.0 - c) * v
        imps.append(imp1 + imp2)
        zs.append(k + 0.5 * w - z)
    arr = np.asarray(imps, dtype=np.float64)
    zarr = np.asarray(zs, dtype=np.float64)
    cum = np.cumsum(arr)
    s50 = float(zarr[int(np.searchsorted(cum, 0.50))])
    s90 = float(zarr[int(np.searchsorted(cum, 0.90))])
    s_pk = float(zarr[int(np.argmax(arr))])
    return s_pk, s50, s90, float(arr.max())


def main() -> int:
    print("W1E-RII-1209 INDEPENDENT DETERMINISTIC VERIFICATION")
    print("DEVELOPMENT_DATA_ONLY | pure Python + NumPy | deterministic output")

    # ------------------------------------------------------------------
    # [E1] File SHA-256 pins, git revision checks, CI/gate wiring
    # ------------------------------------------------------------------
    print("\n=== [E1] PRODUCER PINS, REVISION HASHES & GATE WIRING ===")
    prod_p = SCRIPTS / "suyoung_3d_am_benchmark.py"
    st4_p = SCRIPTS / "suyoung_3d_stage4_dev.py"
    add_p = SCRIPTS / "additives.py"
    print(f"  HEAD scripts/suyoung_3d_am_benchmark.py : bytes={prod_p.stat().st_size} sha256={sha256_file(prod_p)}")
    print(f"  HEAD scripts/suyoung_3d_stage4_dev.py   : bytes={st4_p.stat().st_size} sha256={sha256_file(st4_p)}")
    print(f"  HEAD scripts/additives.py               : bytes={add_p.stat().st_size} sha256={sha256_file(add_p)}")
    for rev, label in (("66c2349de", "old_W1E"), ("662634c3d", "route_ii_fix")):
        raw = subprocess.check_output(["git", "-C", str(REPO), "show", f"{rev}:scripts/suyoung_3d_am_benchmark.py"])
        print(f"  git:{rev} ({label:12s})             : bytes={len(raw)} sha256={sha256_bytes(raw)}")
    for rel in ("scripts/check_all.sh", ".github/workflows/discipline.yml"):
        txt = (REPO / rel).read_text(encoding="utf-8", errors="replace").lower()
        hits = sum(1 for l in txt.splitlines() if any(tok in l for tok in ("wave1e", "suyoung_3d", "bc_fix", "lid_ramp")))
        print(f"  gate_hits {rel:34s}: {hits}")

    # ------------------------------------------------------------------
    # [E2] Q1: Floor float32 replay vs resolve_k_floor, z_floor_box, B-spline
    # ------------------------------------------------------------------
    print("\n=== [E2] Q1: FLOOR FIX EXACTNESS, z_floor_box & B-SPLINE BARRIER ===")
    n_valid_pairs = 0
    n_f64_exact = 0
    n_r6_exact = 0
    legacy_mismatches = []
    subcell_refused = 0
    subcell_total = 0
    k_lt2_refused = 0
    for lx in (20.0, 2.5):
        for cells in (4, 6, 8, 10, 12):
            nx = int(round(lx * cells))
            dx = 1.0 / float(nx)
            dx_um = lx / float(nx)
            z_base = max(2, int(round(0.50 / dx_um)))
            for sz in (-1.0, 0.0, 0.25, 0.5, 0.75, 1.0):
                zf = (float(z_base) + sz) * dx
                k_f32 = -1
                for k in range(z_base + 5):
                    if np.float32(k) * np.float32(dx) <= np.float32(zf):
                        k_f32 = k
                if sz == math.floor(sz):
                    if z_base + int(sz) >= 2:
                        n_valid_pairs += 1
                        kf = bm.resolve_k_floor(z_base, sz)
                        if float(kf) * dx == float(zf):
                            n_f64_exact += 1
                        if round(float(kf) * dx, 6) == round(zf, 6):
                            n_r6_exact += 1
                        if k_f32 != kf:
                            legacy_mismatches.append(f"lx={lx:g} {cells}c sz={sz:g}: legacy={k_f32} fix={kf}")
                    else:
                        try:
                            bm.resolve_k_floor(z_base, sz)
                        except ValueError:
                            k_lt2_refused += 1
                else:
                    subcell_total += 1
                    try:
                        bm.validate_bc_modes("k_floor", "legacy", (0.0, 0.0, sz))
                    except ValueError:
                        subcell_refused += 1
    print(f"  valid integer (lx,cells,sz) pairs: {n_valid_pairs} | f64_exact={n_f64_exact}/{n_valid_pairs} | round6_exact={n_r6_exact}/{n_valid_pairs}")
    print(f"  subcell sz refused by validate_bc_modes: {subcell_refused}/{subcell_total} | k_floor<2 refused by resolve_k_floor: {k_lt2_refused}/2")
    print(f"  legacy float32 mismatches ({len(legacy_mismatches)}): " + "; ".join(legacy_mismatches))

    # B-spline floor barrier at Xp = k_floor - 0.5
    k_floor_ex = 3
    for dz_rel in (-0.6, -0.5001, -0.5, -0.4999, -0.4, -0.25, 0.0):
        xp = k_floor_ex + dz_rel
        base = int(math.floor(xp - 0.5))
        fx = xp - base
        w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
        ks = [base, base + 1, base + 2]
        w_unp = sum(wi for ki, wi in zip(ks, w) if ki > k_floor_ex)
        print(f"  bspline z-z_floor={dz_rel:+.4f} dx: ks={ks} w_unpinned={w_unp:.8f}")

    # ------------------------------------------------------------------
    # [E3] Q1(다) & Q2: Adversarial counterexamples
    # ------------------------------------------------------------------
    print("\n=== [E3] Q1(다) & Q2: ADVERSARIAL COUNTEREXAMPLES ===")
    # P2-01: k_floor < 2 not refused in validate_bc_modes / CLI before work
    val_4c_neg1 = bm.validate_bc_modes("k_floor", "legacy", (0.0, 0.0, -1.0))
    print(f"  P2-01 validate_bc_modes('k_floor','legacy',(0,0,-1)) -> ACCEPTED {val_4c_neg1}")
    for tag, extra in (
        ("8c_sz0.5", ["--cells", "8", "--grid-origin-shift", "0", "0", "0.5", "--floor-bc", "k_floor"]),
        ("4c_sz-1",  ["--cells", "4", "--lx", "2.5", "--ly", "2.5", "--lz", "3.0", "--d-am", "1.2", "--n-am", "4", "--grid-origin-shift", "0", "0", "-1", "--floor-bc", "k_floor"]),
    ):
        cmd = [sys.executable, str(prod_p), "RUN_3WAY", "--name", "t", "--am-model", "full_mpm", "--arch", "cpu"] + extra
        r = subprocess.run(cmd, capture_output=True, text=True)
        refused_msg = "RUN_3WAY refused before any work" in r.stderr
        print(f"  P2-01 CLI {tag:8s}: rc={r.returncode} refused_before_work_msg={refused_msg}")

    # P2-02: receipt 5 keys vs npz 4 members + floor_plane_k=-1 sentinel
    meta_both = bm.make_bc_fix_meta("k_floor", "linear", 3, 1.0 / 15.0)
    meta_lid_only = bm.make_bc_fix_meta("legacy", "linear", -1, 1.0 / 20.0)
    meta_ramp = bm.make_bc_fix_meta("k_floor", "linear", 4, 1.0 / 20.0, lid_ramp_cells=2.0, lid_ramp_shape="smoothstep")
    print(f"  P2-02 make_bc_fix_meta(k_floor,linear) keys ({len(meta_both)}): {list(meta_both.keys())}")
    print(f"  P2-02 make_bc_fix_meta(legacy,linear)  vals     : floor_plane_k={meta_lid_only['floor_plane_k']!r} floor_plane_box={meta_lid_only['floor_plane_box']!r}")
    print(f"  Q9    make_bc_fix_meta(with ramp)      keys ({len(meta_ramp)}): {list(meta_ramp.keys())}")
    with tempfile.TemporaryDirectory() as td:
        for lbl, m in (("legacy_none", None), ("k_floor_linear", meta_both), ("legacy_linear", meta_lid_only), ("with_ramp", meta_ramp)):
            out_npz = Path(td) / f"{lbl}.npz"
            bm.save_benchmark_state_npz(
                out_npz,
                se_pts_load=np.zeros((2, 3), dtype=np.float32),
                se_pts_ul=np.zeros((2, 3), dtype=np.float32),
                se_gids=np.array([0, 1], dtype=np.int32),
                se_fids=np.array([0, 1], dtype=np.int32),
                am_centers_load_box=np.zeros((1, 3), dtype=np.float32),
                am_centers_ul_box=np.zeros((1, 3), dtype=np.float32),
                am_radii_box=np.array([0.1], dtype=np.float32),
                z_floor_box=0.2,
                z_after_load=0.8,
                z_bed_ul_um=1.5,
                dx=0.05,
                lx_um=2.5,
                ly_um=2.5,
                lz_um=3.0,
                nx=20,
                ny=20,
                pvol_se_box=1e-5,
                bc_fix_meta=m,
            )
            with zipfile.ZipFile(out_npz, "r") as zf:
                names = sorted(n.removesuffix(".npy") for n in zf.namelist())
            bc_in_npz = [n for n in names if n in ("bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box", "lid_ramp_cells", "lid_ramp_shape")]
            with np.load(out_npz, allow_pickle=False) as d:
                fk_val = int(d["floor_plane_k"][0]) if "floor_plane_k" in d else None
            print(f"  P2-02 npz({lbl:14s}): bc_members({len(bc_in_npz)})={bc_in_npz} floor_plane_k={fk_val}")

    # Iterator exhaustion edge case in legacy mode
    gen = (x for x in (0.0, 0.0, 0.0))
    bm.validate_bc_modes("legacy", "legacy", gen)
    gen_err = "NONE"
    try:
        bm.parse_grid_origin_shift_dx(gen)
    except ValueError:
        gen_err = "ValueError_exhausted"
    print(f"  Q2    legacy generator 2nd parse_grid_origin_shift_dx: {gen_err}")

    # ------------------------------------------------------------------
    # [E4] Q3: Lid (a) impulse conservation, f32 error & double-clamp Mach scaling
    # ------------------------------------------------------------------
    print("\n=== [E4] Q3: LID (a) IMPULSE LEDGER & DOUBLE-CLAMPING MACH SCALING ===")
    rng = np.random.default_rng(42)
    ms = rng.uniform(1e-6, 1.0, 10000).astype(np.float32)
    vs = rng.uniform(-5.0, 5.0, 10000).astype(np.float32)
    vps = rng.uniform(-2.0, 2.0, 10000).astype(np.float32)
    ks_arr = rng.integers(5, 30, 10000)
    zlids = (ks_arr + rng.uniform(-0.8, 0.8, 10000)).astype(np.float32)
    inv_dx_f32 = np.float32(20.0)
    c_f32 = np.clip(ks_arr.astype(np.float32) + np.float32(0.5) - (zlids / inv_dx_f32) * inv_dx_f32, np.float32(0.0), np.float32(1.0))
    act = (c_f32 > 0) & (vs > vps)
    imp = ms[act] * c_f32[act] * (vs[act] - vps[act])
    v_new = vps[act] + (np.float32(1.0) - c_f32[act]) * (vs[act] - vps[act])
    dp = ms[act] * (vs[act] - v_new)
    rel_err = np.abs(imp.astype(np.float64) - dp.astype(np.float64)) / np.maximum(np.abs(imp.astype(np.float64)), 1e-30)
    print(f"  f32 impulse==m*(v-v_new): n_active={int(act.sum())} max_rel_err={float(rel_err.max()):.3e} p99={float(np.percentile(rel_err, 99)):.3e}")

    # Verify lid_ramp_fraction(W=1, linear) == lid_cover_fraction
    max_w1_diff = 0.0
    for k in range(5, 25):
        for iz in range(100):
            zl = (k - 1.0 + 0.02 * iz) * 0.05
            d = abs(bm.lid_ramp_fraction(k, zl, 0.05, 1.0, "linear") - bm.lid_cover_fraction(k, zl, 0.05))
            if d > max_w1_diff:
                max_w1_diff = d
    print(f"  Q9 max |lid_ramp_fraction(W=1,linear) - lid_cover_fraction| = {max_w1_diff:.3e}")

    dz_by_cfg = {}
    for cname, lx, cells, mach in (
        ("tiny_8c_M0.015",  2.5,  8, 0.015),
        ("tiny_6c_M0.015",  2.5,  6, 0.015),
        ("prod_8c_M0.0025", 20.0, 8, 0.0025),
        ("prod_8c_M0.00125", 20.0, 8, 0.00125),
    ):
        clk = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=lx, d_se_um=1.0, cells_per_d_se=cells,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
            platen_mach=mach, dens_gen="lab20261014",
        )
        nx = int(round(lx * cells))
        dz_step = clk["v_wall"] * clk["dt"] * float(nx)
        dz_by_cfg[cname] = dz_step
        pk, s50, s90, imax = sim_ramp_impulse(dz_step, 1.0, "linear")
        pk2, s50_2, s90_2, _ = sim_ramp_impulse(dz_step, 2.0, "smoothstep")
        print(
            f"  {cname:16s}: dz/step={dz_step:.6f} dx dz/20={20*dz_step:.5f} dx rows/cell={1/(20*dz_step):6.2f} "
            f"600s={600*dz_step:.4f} dx | (a) pk={pk:.4f} s90={s90:.4f} | (ref smW2) pk={pk2:.4f} s90={s90_2:.4f}"
        )

    # ------------------------------------------------------------------
    # [E5] Q4 & Q5: Independent binomial tails & plane-crossing normalization
    # ------------------------------------------------------------------
    print("\n=== [E5] Q4 & Q5: BINOMIAL TAILS, CROSSING RATES & Q2 n=4 BLIND SPOT ===")
    st8 = bm.prepare_shifted_3way_initial_state(
        am_model="full_mpm", lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, d_se_um=1.0,
        n_am_target=4, cells_per_d_se=8, seed=101, grid_origin_shift_dx=(0.0, 0.0, 0.0), dens_gen="lab20261014",
    )
    dz_s8 = dz_by_cfg["tiny_8c_M0.015"]
    z0_dx = st8["z_lid_init"] * st8["nx"]
    trav_leg = 3140 * dz_s8
    trav_fix = 4400 * dz_s8
    z_leg_end = z0_dx - trav_leg
    z_fix_end = z0_dx - trav_fix
    nc_leg = int(math.floor(z0_dx)) - int(math.floor(z_leg_end))
    nc_fix = int(math.floor(z0_dx)) - int(math.floor(z_fix_end))
    print(f"  s8_0 z_lid_init={z0_dx:.4f} dx | leg_end={z_leg_end:.4f} dx (trav={trav_leg:.4f} dx, crossings={nc_leg}) | fix_end={z_fix_end:.4f} dx (trav={trav_fix:.4f} dx, crossings={nc_fix}) | len_ratio={trav_fix/trav_leg:.4f}")
    for thr, nl, ql, nf, qf in (
        (4,  29, [28, 1, 0, 0], 40, [5, 0, 18, 17]),
        (8,  21, [21, 0, 0, 0],  9, [0, 0, 8, 1]),
        (12, 17, [17, 0, 0, 0],  4, [0, 0, 4, 0]),
        (20, 10, [10, 0, 0, 0],  0, [0, 0, 0, 0]),
    ):
        tl1 = binom_tail(ql[0], nl)
        tla = min(1.0, 4.0 * binom_tail(max(ql), nl))
        tf1 = binom_tail(qf[0], nf) if nf > 0 else 1.0
        tfa = min(1.0, 4.0 * binom_tail(max(qf), nf)) if nf > 0 else 1.0
        print(
            f"  >={thr:2d} MPa: leg n={nl:2d} ({nl/nc_leg:.3f}/cross) Q1={tl1:.3e} 4*max={tla:.3e} | "
            f"fix n={nf:2d} ({nf/nc_fix:.3f}/cross) Q1={tf1:.3e} 4*max={tfa:.3e}"
        )
    print(f"  max_rise_ratio 82.62/14.18 = {82.62/14.18:.4f} (inv={14.18/82.62:.4f} vs 1/6={1/6:.4f})")
    print(f"  Q2 any-quarter min 4*binom_tail: n=4 (4/4) -> {4*binom_tail(4,4):.6f} (>0.01, CANNOT trigger); n=5 (5/5) -> {4*binom_tail(5,5):.6f} (<0.01)")

    # ------------------------------------------------------------------
    # [E6] Q6 & Q9: Bitproof / Long-Legacy / Lid-Ramp JSON verification
    # ------------------------------------------------------------------
    print("\n=== [E6] Q6 & Q9: BITPROOF, LONG-LEGACY & LID-RAMP ARTIFACT AUDIT ===")
    bp = json.loads((BCFIX_DIR / "bitproof_summary_20261209.json").read_text(encoding="utf-8"))
    ll = json.loads((BCFIX_DIR / "long_legacy_compare_20261209.json").read_text(encoding="utf-8"))
    lr = json.loads((BCFIX_DIR / "lidramp_bitcheck_20261209.json").read_text(encoding="utf-8"))
    print(f"  bitproof all_pass={bp['all_pass']} cases={len(bp['cases'])} "
          f"verdicts={[(k, v['compare']['verdict'], v['pass']) for k, v in bp['cases'].items()]}")
    print(f"  long_leg all_identical={ll['all_identical']} "
          f"runs={[(k, v['compare']['verdict'], v['compare']['npz_file_bytes_same']) for k, v in ll['runs'].items()]}")
    print(f"  lidramp  all_pass={lr['all_pass']} "
          f"cases={[(k, v['compare']['verdict'], v['pass']) for k, v in lr['cases'].items()]}")
    # Check new_keys_b recorded values against make_bc_fix_meta
    exp_p1 = bm.make_bc_fix_meta("k_floor", "legacy", 4, 1.0 / 20.0)
    exp_p2 = bm.make_bc_fix_meta("k_floor", "legacy", 5, 1.0 / 25.0)
    exp_n1 = bm.make_bc_fix_meta("k_floor", "legacy", 3, 1.0 / 15.0)
    exp_n2 = bm.make_bc_fix_meta("legacy", "linear", -1, 1.0 / 20.0)
    for cname, exp in (("P1", exp_p1), ("P2", exp_p2), ("N1", exp_n1), ("N2", exp_n2)):
        got = bp["cases"][cname]["compare"]["new_keys_b"]
        print(f"  bitproof {cname} new_keys_b == make_bc_fix_meta: {got == exp}")

    # ------------------------------------------------------------------
    # [E7] Q7 & Q9: Layer-A unit tests & 4-mutation discrimination
    # ------------------------------------------------------------------
    print("\n=== [E7] Q7 & Q9: LAYER-A TESTS & MUTATION DISCRIMINATION ===")
    env_no_b = dict(os.environ, BCFIX_CPU_RUNS="0")
    for mode in ("legacy", "fixed"):
        env_m = dict(env_no_b, BCFIX_MODE=mode)
        r = subprocess.run([sys.executable, str(SCRIPTS / "test_suyoung_3d_bc_fix.py")], env=env_m, capture_output=True, text=True)
        summary_lines = [l for l in r.stderr.splitlines() if l.startswith("OK") or l.startswith("FAILED")]
        ran_n = next((l.split()[1] for l in r.stderr.splitlines() if l.startswith("Ran ")), "?")
        print(f"  test_suyoung_3d_bc_fix.py ({mode:6s}): rc={r.returncode} ran={ran_n} status={summary_lines[-1] if summary_lines else '?'}")
    r_lr = subprocess.run([sys.executable, str(SCRIPTS / "test_suyoung_3d_lid_ramp.py")], env=env_no_b, capture_output=True, text=True)
    lr_st = [l for l in r_lr.stderr.splitlines() if l.startswith("OK") or l.startswith("FAILED")]
    lr_n = next((l.split()[1] for l in r_lr.stderr.splitlines() if l.startswith("Ran ")), "?")
    print(f"  test_suyoung_3d_lid_ramp.py       : rc={r_lr.returncode} ran={lr_n} status={lr_st[-1] if lr_st else '?'}")

    # 4 in-memory mutations on Layer A
    os.environ["BCFIX_MODE"] = "fixed"
    os.environ["BCFIX_CPU_RUNS"] = "0"
    spec = importlib.util.spec_from_file_location("test_bc_fix_mod", str(SCRIPTS / "test_suyoung_3d_bc_fix.py"))
    mod_t = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod_t)

    def run_la() -> tuple[int, list[str], list[str]]:
        had_ti = "taichi" in sys.modules
        prev_ti = sys.modules.get("taichi")
        sys.modules["taichi"] = None  # keep Layer-A mutation runs pure-NumPy & identical with/without taichi
        try:
            suite = unittest.defaultTestLoader.loadTestsFromTestCase(mod_t.LayerA)
            res = unittest.TestResult()
            suite.run(res)
            return (
                res.testsRun,
                sorted(t.id().split(".")[-1] for t, _ in res.failures),
                sorted(t.id().split(".")[-1] for t, _ in res.errors),
            )
        finally:
            if had_ti:
                sys.modules["taichi"] = prev_ti
            else:
                sys.modules.pop("taichi", None)

    print(f"  mutation baseline   : {run_la()}")
    orig_rk, orig_lcf, orig_vbc = bm.resolve_k_floor, bm.lid_cover_fraction, bm.validate_bc_modes
    try:
        bm.resolve_k_floor = lambda zb, sz: orig_rk(zb, sz) - 1
        print(f"  mutation k_floor-1  : {run_la()}")
        bm.resolve_k_floor = orig_rk

        bm.lid_cover_fraction = lambda k, zl, dx: min(max((float(k) - 0.5) - float(zl) / float(dx), 0.0), 1.0)
        print(f"  mutation k-0.5_sign : {run_la()}")
        bm.lid_cover_fraction = orig_lcf

        def _mut_vbc(floor_bc="legacy", lid_bc="legacy", grid_origin_shift_dx=0.0):
            if floor_bc not in bm.FLOOR_BC_MODES:
                raise ValueError("bad floor")
            if lid_bc not in bm.LID_BC_MODES:
                raise ValueError("bad lid")
            return floor_bc, lid_bc

        bm.validate_bc_modes = _mut_vbc
        print(f"  mutation drop_sz_chk: {run_la()}")
        bm.validate_bc_modes = orig_vbc

        bm.lid_cover_fraction = lambda k, zl, dx: 1.0 if float(k) * float(dx) >= float(zl) else 0.0
        print(f"  mutation legacy_step: {run_la()}")
    finally:
        bm.resolve_k_floor, bm.lid_cover_fraction, bm.validate_bc_modes = orig_rk, orig_lcf, orig_vbc

    # ------------------------------------------------------------------
    # [E8] Q8: Wave 1E pin failure & findings.json W1EH-P101 / W1EH-P102
    # ------------------------------------------------------------------
    print("\n=== [E8] Q8: WAVE 1E PIN CHECK & LEDGER STATUS ===")
    r_w1e = subprocess.run([sys.executable, str(SCRIPTS / "test_suyoung_3d_wave1e.py")], capture_output=True, text=True)
    w1e_fails = [l.split()[1] for l in r_w1e.stderr.splitlines() if l.startswith("FAIL: ")]
    w1e_st = [l for l in r_w1e.stderr.splitlines() if l.startswith("OK") or l.startswith("FAILED")]
    print(f"  test_suyoung_3d_wave1e.py on HEAD: rc={r_w1e.returncode} status={w1e_st[-1] if w1e_st else '?'} fails={w1e_fails}")

    findings = json.loads((REPO / "docs" / "reviews" / "findings.json").read_text(encoding="utf-8"))
    fmap = {f["id"]: f for f in findings.get("findings", [])}
    for fid in ("W1EH-P101", "W1EH-P102"):
        it = fmap[fid]
        print(
            f"  ledger {fid}: severity={it['severity']} status={it['status']} "
            f"claimed_fixed_sha={it.get('claimed_fixed_sha')} has_partial_note={bool(it.get('partial_note'))}"
        )
    print("\nALL_CHECKS_COMPLETED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
