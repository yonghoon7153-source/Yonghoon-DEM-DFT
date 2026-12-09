#!/usr/bin/env python3
"""Route (ii) producer wall-BC fix for Suyoung 3D Wave 1E — tests first (ledger W1EH-P101 floor · W1EH-P102 lid).

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님 · physics_result / stage3_go / three_dimensional_go = false.
Plan: docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/plan_after_hold_v2_20261208.md §5-1 · §5-2 · Q7 · Q8
(first author 12-09: route (ii), floor = host integer plane, lid = (a) linear weighting first).

Two modes (environment BCFIX_MODE):
  fixed  (default) — the producer is called WITH the new arguments floor_bc='k_floor', lid_bc='linear'.
  legacy           — the producer is called WITHOUT them (the Wave 1C/1D/1E kernel).  Reproduction mode:
                     the tests marked [repro] fail there because of the bugs:
                       (가) 6c / 12c at sz 0 fix the plane z_base - 1 (float32 product, W1EH-P101)
                       (나) a sub-cell z shift (8c sz 0.5) moves only the nominal floor, not the bed (W1EH-P101)
                       (다) lid spikes lock to the grid-plane crossings (W1EH-P102)
Layer A = pure NumPy (no taichi, seconds).  Layer B = small taichi CPU runs of the real producer (minutes each):
they run only when taichi imports AND BCFIX_CPU_RUNS=1.  Bound the threads with TI_CPU_MAX_NUM_THREADS.
Run outputs are cached under BCFIX_RUN_DIR (default: a fresh temporary folder), keyed by mode, run id, the
producer + stage-4 file sha256 and the run config, so a changed producer is never read from the cache.

    BCFIX_MODE=legacy python3 scripts/test_suyoung_3d_bc_fix.py -v          # layer A reproduction
    BCFIX_CPU_RUNS=1 TI_CPU_MAX_NUM_THREADS=1 BCFIX_RUN_DIR=DIR VENV_PY scripts/test_suyoung_3d_bc_fix.py -v
    VENV_PY scripts/test_suyoung_3d_bc_fix.py --run RUN_ID                 # one cached run (parallel prefetch)
"""
from __future__ import annotations

import hashlib
import importlib.util
import inspect
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402  (the producer under test)
import suyoung_3d_wave1e_stage0 as st0  # noqa: E402  (f32_fixed_floor_k = replay of the legacy floor predicate)

MODE = os.environ.get("BCFIX_MODE", "fixed").strip().lower()
if MODE not in ("fixed", "legacy"):
    raise SystemExit(f"BCFIX_MODE must be 'fixed' or 'legacy', got {MODE!r}")
HAVE_TAICHI = importlib.util.find_spec("taichi") is not None
CPU_RUNS = HAVE_TAICHI and os.environ.get("BCFIX_CPU_RUNS", "") == "1"

PROD_LX_UM = 20.0          # Wave 1C/1D/1E box: nx = 20 * cells (6c 120 · 8c 160 · 10c 200 · 12c 240)
JUMP_GPA = 0.012           # (다) jump = p_top rise between two trace rows >= 12 MPa (= intake check K6)
LOCK_ALPHA = 0.01          # (다) lock = binomial tail P(X >= n_first_quarter | n, 1/4) < 0.01 with n >= 4
LOCK_MIN_JUMPS = 4
FLOOR_TOL_DX = 0.1         # (가) particles may sit 0.5 dx below the fixed plane (B-spline); + 0.1 dx slack
SHIFT_TOL_DX = 0.25        # (나) absolute height change must equal the z shift within 0.25 dx


# ---------------------------------------------------------------------------------------------------------------
# Layer A helpers — the floor and lid predicates of the two modes
# ---------------------------------------------------------------------------------------------------------------
def nominal_floor(cells, sz, lx_um=PROD_LX_UM):
    """prepare_shifted_3way_initial_state (producer L3231-3232) formula: nx, dx, z_floor_base_cells, z_floor_box."""
    nx = int(round(float(lx_um) * int(cells)))
    dx = 1.0 / float(nx)
    dx_um = float(lx_um) / float(nx)
    z_base = max(2, int(round(0.50 / dx_um)))
    return nx, dx, z_base, (float(z_base) + float(sz)) * dx


def fixed_floor_plane(cells, sz, lx_um=PROD_LX_UM):
    """Grid plane the floor BC of the selected mode fixes (largest pinned k)."""
    nx, _dx, z_base, zf = nominal_floor(cells, sz, lx_um)
    if MODE == "legacy":
        return st0.f32_fixed_floor_k(nx, zf)   # `ti.cast(k, ti.f32) * dx <= z_floor_box` in float32
    return bm.resolve_k_floor(z_base, sz)


def lid_weight(k, z_lid, dx):
    """Share of the platen velocity the lid BC of the selected mode imposes on grid node k (0 = free, 1 = clamped)."""
    if MODE == "legacy":
        return 1.0 if np.float32(np.float32(k) * np.float32(dx)) >= np.float32(z_lid) else 0.0  # `z_node >= z_lid`
    return bm.lid_cover_fraction(k, z_lid, dx)


def binom_tail(x, n, p=0.25):
    return sum(math.comb(n, k) * p ** k * (1.0 - p) ** (n - k) for k in range(x, n + 1))


# ---------------------------------------------------------------------------------------------------------------
# Layer B helpers — small CPU runs of the real producer (subprocess · one taichi init per run)
# ---------------------------------------------------------------------------------------------------------------
TINY = dict(
    am_model="full_mpm", lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4, seed=101,
    dens_gen="lab20261014", mu_am_se=0.25, platen_mach=0.015, arch="cpu",
)
# lx = 2.5 um keeps the legacy float32 floor of the production grids: 6c nx 15 fixes k = 2 (= nx 120),
# 8c nx 20 fixes k = 4 at sz 0 and 0.5 (= nx 160)  [stage-0 f32_fixed_floor_k · checked in test_a0]
RUNS = {
    "f6": dict(TINY, name="bcfix_f6", cells_per_d_se=6, target_gpa=1.0, max_load_steps=20000,
               grid_origin_shift_dx=[0.0, 0.0, 0.0]),
    "s8_0": dict(TINY, name="bcfix_s8", cells_per_d_se=8, target_gpa=0.30, max_load_steps=20000,
                 trace_every_frames=1, grid_origin_shift_dx=[0.0, 0.0, 0.0]),
    "s8_h": dict(TINY, name="bcfix_s8", cells_per_d_se=8, target_gpa=0.30, max_load_steps=20000,
                 trace_every_frames=1, grid_origin_shift_dx=[0.0, 0.0, 0.5]),
    "s8_1": dict(TINY, name="bcfix_s8", cells_per_d_se=8, target_gpa=0.30, max_load_steps=20000,
                 trace_every_frames=1, grid_origin_shift_dx=[0.0, 0.0, 1.0]),
}
NEW_ARGS = dict(floor_bc="k_floor", lid_bc="linear")

_DRIVER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import suyoung_3d_am_benchmark as bm
cfg = json.loads(sys.argv[2])
cfg["save_state_path"] = sys.argv[4]
res = bm.run_am_3way_benchmark(**cfg)
open(sys.argv[3], "w", encoding="utf-8").write(json.dumps(res, indent=2) + "\n")
"""


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _run_dir():
    d = os.environ.get("BCFIX_RUN_DIR")
    if not d:
        d = os.environ.setdefault("BCFIX_RUN_DIR", tempfile.mkdtemp(prefix="bcfix_runs_"))
    Path(d).mkdir(parents=True, exist_ok=True)
    return Path(d)


def run_config(run_id):
    cfg = dict(RUNS[run_id])
    if MODE == "fixed":
        cfg.update(NEW_ARGS)
    return cfg


def ensure_run(run_id):
    """Run (or reuse a cached run of) the producer for run_id in the selected mode; returns (receipt, npz path)."""
    cfg = run_config(run_id)
    key = dict(mode=MODE, run_id=run_id, cfg=cfg,
               producer_sha256=_sha256(SCRIPTS / "suyoung_3d_am_benchmark.py"),
               stage4_sha256=_sha256(SCRIPTS / "suyoung_3d_stage4_dev.py"))
    tag = hashlib.sha256(json.dumps(key, sort_keys=True).encode()).hexdigest()[:16]
    base = _run_dir() / f"{MODE}_{run_id}_{tag}"
    rj, rn, rk = base.with_suffix(".json"), base.with_suffix(".npz"), base.with_suffix(".key.json")
    if not (rj.is_file() and rn.is_file() and rk.is_file() and json.loads(rk.read_text()) == key):
        for p in (rj, rn, rk):
            if p.exists():
                p.unlink()
        r = subprocess.run([sys.executable, "-c", _DRIVER, str(SCRIPTS), json.dumps(cfg), str(rj), str(rn)],
                           capture_output=True, text=True)
        if r.returncode != 0 or not rj.is_file():
            raise RuntimeError(f"producer run {run_id} ({MODE}) failed rc={r.returncode}: {r.stderr[-1500:]}")
        rk.write_text(json.dumps(key, sort_keys=True, indent=1) + "\n")
    return json.loads(rj.read_text()), rn


def min_z_rel_floor_dx(npz_path):
    """Lowest SE / AM material point after the hold, relative to the nominal floor z_floor_box, in dx."""
    with np.load(npz_path, allow_pickle=False) as d:
        dx = float(d["dx"][0])
        zf = float(d["z_floor_box"][0])
        z = np.concatenate([d["se_pts_load"][:, 2].astype(np.float64), d["am_pts_load"][:, 2].astype(np.float64)])
    return float((z.min() - zf) / dx)


def absolute_heights_dx(rec):
    """(lid at the load target, mean AM centre) as absolute heights in dx units (intake check K4 fields)."""
    nx = int(rec["grid"][0])
    dx_um = float(rec["box_um"][0]) / nx
    lid = float(rec["z_after_load_box"]) * nx
    am = (float(np.mean(np.asarray(rec["am_centers_load_um"], dtype=np.float64)[:, 2])) + float(rec["z_floor_um"])) / dx_um
    return lid, am


def lid_spike_lock(rec):
    """Jumps of p_top between consecutive load-trace rows by the lid distance past the last crossed plane (dx)."""
    nx = int(rec["grid"][0])
    lx = float(rec["box_um"][0])
    rows = [r for r in rec["trace"] if r["phase"] == "load"]
    z = np.array([(float(rec["z_floor_box"]) + float(r["z_lid_um"]) / lx) * nx for r in rows])
    pt = np.array([float(r["p_top_gpa"]) for r in rows])
    jump = np.diff(pt) >= JUMP_GPA
    d_after = np.ceil(z[1:]) - z[1:]
    quarters = np.histogram(d_after[jump], bins=[0.0, 0.25, 0.5, 0.75, 1.0000001])[0].tolist()
    n = int(jump.sum())
    tail = binom_tail(quarters[0], n) if n else 1.0
    return dict(n_rows=len(rows), n_jumps=n, quarters=quarters, tail=tail,
                locked=bool(n >= LOCK_MIN_JUMPS and tail < LOCK_ALPHA))


# ---------------------------------------------------------------------------------------------------------------
class LayerA(unittest.TestCase):
    """Pure NumPy — floor plane, sub-cell shift, lid clamp continuity (no taichi)."""

    def test_a0_tiny_beds_keep_the_production_float32_floor(self):
        """The CPU test beds (lx 2.5 um) reproduce the legacy float32 floor of the production grids (lx 20 um)."""
        for cells, sz in ((6, 0.0), (8, 0.0), (8, 0.5), (12, 0.0)):
            nx_p, _, _, zf_p = nominal_floor(cells, sz)
            nx_t, _, _, zf_t = nominal_floor(cells, sz, lx_um=2.5)
            self.assertEqual(st0.f32_fixed_floor_k(nx_t, zf_t), st0.f32_fixed_floor_k(nx_p, zf_p), (cells, sz))

    def test_a1_floor_plane_is_the_nominal_floor_production_grids(self):
        """[repro 가] The fixed floor plane must be z_floor_base_cells + sz and equal z_floor_box exactly."""
        bad = []
        for cells in (4, 6, 8, 10, 12):
            for sz in (0.0, 1.0):
                _nx, dx, z_base, zf = nominal_floor(cells, sz)
                k = fixed_floor_plane(cells, sz)
                if k != z_base + int(sz) or float(k) * dx != zf:
                    bad.append(f"{cells}c sz {sz:g}: fixed plane {k} vs nominal {z_base + int(sz)}")
        self.assertEqual(bad, [], "fixed floor plane != nominal floor (window origin / porosity floor): " + "; ".join(bad))

    def test_a2_subcell_z_shift_moves_the_floor_or_is_refused(self):
        """[repro 나] A sub-cell z shift must move the fixed floor with the nominal floor, or be refused."""
        if MODE == "fixed":
            for sz in (0.25, 0.5, 0.75, -0.5):
                with self.assertRaises(ValueError, msg=f"sz {sz}"):
                    bm.validate_bc_modes("k_floor", "legacy", (0.0, 0.0, sz))
            for sz in (-1.0, 0.0, 1.0):
                self.assertEqual(bm.validate_bc_modes("k_floor", "linear", (0.5, 0.5, sz)), ("k_floor", "linear"))
            return
        bad = []
        for sz in (0.25, 0.5, 0.75):
            nx, dx, _z_base, zf = nominal_floor(8, sz)
            k = st0.f32_fixed_floor_k(nx, zf)
            if float(k) * dx != zf:
                bad.append(f"8c sz {sz:g}: fixed plane {k} stays, nominal floor {zf / dx:.2f} dx moved")
        self.assertEqual(bad, [], "; ".join(bad))

    def test_a3_lid_clamp_changes_continuously(self):
        """[repro 다] The clamped amount sum_k w_k(z_lid) must change by at most the lid travel (no whole-layer step)."""
        nx = 160
        dx = 1.0 / nx
        step = 1.0 / 64.0
        z_cells = np.arange(20.0, 16.0 - 1e-12, -step)
        tot = np.array([sum(lid_weight(k, zc * dx, dx) for k in range(0, 40)) for zc in z_cells])
        worst = float(np.max(np.abs(np.diff(tot))))
        self.assertLessEqual(worst, step + 1e-9, f"clamped layers jump by {worst:g} for a lid move of {step:g} dx")

    def test_a4_lid_cover_fraction_reference(self):
        """[fixed] c_k = 1 below (k - 1/2) dx, 0 above (k + 1/2) dx, 1/2 at the plane; mean clamping = legacy step."""
        if MODE != "fixed":
            self.skipTest("new helper (fixed mode)")
        dx = 1.0 / 160.0
        for k in (3, 30, 87):
            self.assertEqual(bm.lid_cover_fraction(k, (k - 0.5) * dx, dx), 1.0)
            self.assertEqual(bm.lid_cover_fraction(k, (k - 2.0) * dx, dx), 1.0)
            self.assertEqual(bm.lid_cover_fraction(k, (k + 0.5) * dx, dx), 0.0)
            self.assertEqual(bm.lid_cover_fraction(k, (k + 3.0) * dx, dx), 0.0)
            self.assertAlmostEqual(bm.lid_cover_fraction(k, k * dx, dx), 0.5, places=12)
            zs = (k - 1.0 + (np.arange(4096) + 0.5) / 2048.0) * dx   # uniform lid positions over [k-1, k+1] dx
            lin = np.mean([bm.lid_cover_fraction(k, z, dx) for z in zs])
            step_mean = np.mean([1.0 if k * dx >= z else 0.0 for z in zs])
            self.assertAlmostEqual(lin, step_mean, places=9)

    def test_a5_bc_modes_defaults_refusals_and_cli(self):
        """[fixed] defaults stay legacy · bad modes and k_floor < 2 refused · CLI refuses a sub-cell z with rc 2."""
        if MODE != "fixed":
            self.skipTest("new arguments (fixed mode)")
        self.assertEqual(bm.FLOOR_BC_MODES, ("legacy", "k_floor"))
        self.assertEqual(bm.LID_BC_MODES, ("legacy", "linear"))
        sig = inspect.signature(bm.run_am_3way_benchmark).parameters
        self.assertEqual((sig["floor_bc"].default, sig["lid_bc"].default), ("legacy", "legacy"))
        for bad in (("integer", "legacy"), ("legacy", "smooth"), ("", "")):
            with self.assertRaises(ValueError):
                bm.validate_bc_modes(*bad)
        self.assertEqual(bm.resolve_k_floor(4, 0.0), 4)
        self.assertEqual(bm.resolve_k_floor(4, -1.0), 3)
        with self.assertRaises(ValueError):
            bm.resolve_k_floor(2, -1.0)
        with self.assertRaises(ValueError):
            bm.resolve_k_floor(4, 0.5)
        # refused before packing / taichi: no prepare call happens
        orig = bm.prepare_shifted_3way_initial_state

        def boom(**_kw):
            raise AssertionError("prepare called before the refusal")
        bm.prepare_shifted_3way_initial_state = boom
        try:
            with self.assertRaises(ValueError):
                bm.run_am_3way_benchmark(name="x", am_model="full_mpm", floor_bc="k_floor",
                                         grid_origin_shift_dx=(0.0, 0.0, 0.5), arch="cpu")
        finally:
            bm.prepare_shifted_3way_initial_state = orig
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "r.json"
            r = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"), "RUN_3WAY", "--name", "x",
                                "--am-model", "full_mpm", "--floor-bc", "k_floor", "--grid-origin-shift", "0", "0", "0.5",
                                "--arch", "cpu", "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(r.returncode, 2, r.stderr[-800:])
            self.assertIn("refused", r.stderr)
            self.assertFalse(out.exists())
        h = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"), "RUN_3WAY", "--help"],
                           capture_output=True, text=True)
        self.assertEqual(h.returncode, 0)
        flat = " ".join(h.stdout.split())
        for frag in ("--floor-bc {legacy,k_floor}", "--lid-bc {legacy,linear}"):
            self.assertIn(frag, flat)


@unittest.skipUnless(CPU_RUNS, "needs taichi and BCFIX_CPU_RUNS=1 (small producer runs on CPU, minutes each)")
class LayerB(unittest.TestCase):
    """Small taichi CPU runs of the real producer (lx = ly = 2.5 um bed)."""

    def test_b1_floor_run_6c_material_stays_above_the_nominal_floor(self):
        """[repro 가] 6c (legacy fixes k = 2 < z_base 3): after a 1 GPa press no material point may sit lower than
        0.5 dx (+0.1 slack) below the nominal floor — that is the zero-velocity line of a floor fixed at z_base."""
        rec, npz = ensure_run("f6")
        mz = min_z_rel_floor_dx(npz)
        self.assertTrue(rec["reached_target"], "6c run did not reach the 1 GPa target")
        self.assertGreaterEqual(mz, -0.5 - FLOOR_TOL_DX,
                                f"lowest material point {mz:+.4f} dx below the nominal floor (fixed plane below it)")
        if MODE == "fixed":
            self.assertEqual(rec["floor_plane_k"], 3)
            self.assertEqual(rec["floor_plane_box"], rec["z_floor_box"])
            with np.load(npz, allow_pickle=False) as d:
                self.assertEqual(int(d["floor_plane_k"][0]), 3)
                self.assertEqual(float(d["z_floor_box"][0]), 3.0 * float(d["dx"][0]))

    def test_b2_subcell_z_shift_run_8c_moves_the_bed(self):
        """[repro 나] 8c: a z shift of s dx must move the absolute bed height by s dx (or be refused)."""
        rec0, _ = ensure_run("s8_0")
        if MODE == "fixed":
            with self.assertRaises(ValueError):
                bm.run_am_3way_benchmark(**dict(run_config("s8_h"), save_state_path=None))
            run_id, s = "s8_1", 1.0
        else:
            run_id, s = "s8_h", 0.5
        rec1, _ = ensure_run(run_id)
        lid0, am0 = absolute_heights_dx(rec0)
        lid1, am1 = absolute_heights_dx(rec1)
        self.assertTrue(rec0["reached_target"] and rec1["reached_target"])
        msg = f"z shift {s} dx: lid moved {lid1 - lid0:+.4f} dx, mean AM centre moved {am1 - am0:+.4f} dx"
        self.assertLessEqual(abs((lid1 - lid0) - s), SHIFT_TOL_DX, msg)
        self.assertLessEqual(abs((am1 - am0) - s), SHIFT_TOL_DX, msg)

    def test_b3_no_lid_plane_crossing_spike_lock_8c(self):
        """[repro 다] p_top jumps >= 12 MPa must not pile up right after a lid plane crossing (first quarter dx)."""
        rec, _ = ensure_run("s8_0")
        lk = lid_spike_lock(rec)
        self.assertGreater(lk["n_rows"], 100, "too few load rows to judge the crossing phase")
        self.assertFalse(lk["locked"], f"spike lock: {lk['n_jumps']} jumps by quarter after crossing {lk['quarters']} "
                                       f"(binomial tail {lk['tail']:.2e} < {LOCK_ALPHA})")

    def test_b4_receipt_and_state_keys_only_when_a_fix_is_on(self):
        """Legacy receipts / states carry no new keys; fixed ones record the generation and both modes."""
        rec, npz = ensure_run("s8_0")
        keys = ("bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box")
        with np.load(npz, allow_pickle=False) as d:
            members = set(d.files)
        if MODE == "legacy":
            self.assertEqual([k for k in keys if k in rec], [])
            self.assertEqual(sorted(members & {"bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k"}), [])
        else:
            self.assertEqual(rec["bc_fix_generation"], bm.BC_FIX_GENERATION)
            self.assertEqual((rec["floor_bc"], rec["lid_bc"], rec["floor_plane_k"]), ("k_floor", "linear", 4))
            self.assertTrue({"bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k"} <= members)


def _cli_run(argv):
    if len(argv) == 2 and argv[0] == "--run" and argv[1] in RUNS:
        rec, npz = ensure_run(argv[1])
        print(f"BCFIX run {MODE} {argv[1]} done reached={rec['reached_target']} steps={rec['steps_load']}/"
              f"{rec['steps_hold']}/{rec['steps_unload']} dir={_run_dir()}")
        return 0
    return None


if __name__ == "__main__":
    rc = _cli_run(sys.argv[1:])
    if rc is not None:
        raise SystemExit(rc)
    unittest.main()
