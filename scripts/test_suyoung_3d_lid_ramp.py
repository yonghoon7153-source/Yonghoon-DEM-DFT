#!/usr/bin/env python3
"""Route (ii) lid (a′) — wider / smoother lid ramp for Suyoung 3D (ledger W1EH-P102) — tests first.

DEVELOPMENT_DATA_ONLY · 개발 자료 · 판정 아님 · physics_result / stage3_go / three_dimensional_go = false.
Plan: docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/README.md §11
(first author 12-09 "다 권고대로" = lid (a′) first on the same small CPU bed, (b) after).

(a′) = a sub-option of the (a) lid (`--lid-bc linear`): `--lid-ramp-cells W` (ramp width in cells, centred on the lid)
and `--lid-ramp-shape {linear,smoothstep}`.  Default = no ramp argument = the (a) kernel and its receipts unchanged;
`--lid-bc legacy` stays the Wave 1C/1D/1E clamp.  The ramp weight of grid node k is
    t_k = clamp((k + W/2 - z_lid/dx) / W, 0, 1)      c_k = t_k (linear) or t_k^2 (3 - 2 t_k) (smoothstep)
so W = 1 linear is the (a) weight (k + 1/2 - z_lid/dx clamped).

Layer A only (pure NumPy + a CLI subprocess that is refused before taichi; seconds).  The kernel itself is checked by
short CPU runs (docs/reviews/suyoung_3d_wave1e_m3_8c_qual_20261208/bcfix_route_ii_20261209/lidramp_bitcheck.py).

    python3 scripts/test_suyoung_3d_lid_ramp.py -v
"""
from __future__ import annotations

import inspect
import math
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

WIDTHS = (1.0, 1.5, 2.0, 3.0)
SHAPES = ("linear", "smoothstep")


def _ref_weight(k, z_lid, dx, w, shape):
    """Independent reference of the (a′) node weight (float64)."""
    t = min(max((float(k) + 0.5 * w - float(z_lid) / float(dx)) / w, 0.0), 1.0)
    return t if shape == "linear" else t * t * (3.0 - 2.0 * t)


class LidRampLayerA(unittest.TestCase):
    """Pure NumPy — API, refusals, reference weight, mean clamping, continuity, receipt / npz keys."""

    def test_r0_api_defaults_and_unchanged_modes(self):
        """New names exist · the lid modes stay ('legacy', 'linear') · defaults = no ramp."""
        self.assertEqual(bm.LID_BC_MODES, ("legacy", "linear"))
        self.assertEqual(bm.FLOOR_BC_MODES, ("legacy", "k_floor"))
        self.assertEqual(bm.LID_RAMP_SHAPES, ("linear", "smoothstep"))
        self.assertEqual(bm.LID_RAMP_CELLS_MAX, 8.0)
        self.assertEqual(bm.BC_FIX_GENERATION, "w1f_route_ii_bc_v1")
        sig = inspect.signature(bm.run_am_3way_benchmark).parameters
        self.assertEqual((sig["lid_ramp_cells"].default, sig["lid_ramp_shape"].default), (None, "linear"))
        self.assertEqual((sig["floor_bc"].default, sig["lid_bc"].default), ("legacy", "legacy"))

    def test_r1_validate_lid_ramp_accepts_and_refuses(self):
        """Ramp needs lid_bc 'linear' · width finite in (0, 8] cells · shape in the list · no silent no-op args."""
        v = bm.validate_lid_ramp
        self.assertEqual(v("legacy", None, "linear"), (None, "linear"))
        self.assertEqual(v("linear", None, "linear"), (None, "linear"))
        self.assertEqual(v("linear", 1.0, "linear"), (1.0, "linear"))
        self.assertEqual(v("linear", 2, "smoothstep"), (2.0, "smoothstep"))
        self.assertEqual(v("linear", 1.5, "linear"), (1.5, "linear"))
        self.assertEqual(v("linear", 8.0, "smoothstep"), (8.0, "smoothstep"))
        bad = [
            ("legacy", 2.0, "linear"),        # ramp without the (a) lid
            ("legacy", 1.0, "linear"),        # even W = 1 must not be silently ignored
            ("legacy", None, "smoothstep"),   # shape without a width
            ("linear", None, "smoothstep"),   # shape without a width
            ("linear", 0.0, "linear"),
            ("linear", -1.0, "linear"),
            ("linear", 8.5, "linear"),
            ("linear", float("nan"), "linear"),
            ("linear", float("inf"), "linear"),
            ("linear", True, "linear"),       # bool is not a width
            ("linear", "2", "linear"),        # string is not a width
            ("linear", 2.0, "cubic"),
            ("linear", 2.0, ""),
        ]
        for args in bad:
            with self.assertRaises(ValueError, msg=repr(args)):
                v(*args)

    def test_r2_reference_weight_matches_and_is_bounded(self):
        """W = 1 linear = the (a) weight · 0 / 1 outside the ramp · 1/2 at the lid · monotone in k."""
        dx = 1.0 / 160.0
        for k in (0, 3, 30, 87, 159):
            for z_cells in np.linspace(k - 2.5, k + 2.5, 41):
                z = float(z_cells) * dx
                self.assertEqual(bm.lid_ramp_fraction(k, z, dx, 1.0, "linear"), bm.lid_cover_fraction(k, z, dx))
        for w in WIDTHS:
            for shape in SHAPES:
                for k in (3, 30, 87):
                    # ramp ends (float rounding of (k -/+ w/2) dx / dx at the very end) · exact 0 / 1 beyond them
                    self.assertAlmostEqual(bm.lid_ramp_fraction(k, (k - 0.5 * w) * dx, dx, w, shape), 1.0, places=12)
                    self.assertEqual(bm.lid_ramp_fraction(k, (k - 0.5 * w - 1.0) * dx, dx, w, shape), 1.0)
                    self.assertAlmostEqual(bm.lid_ramp_fraction(k, (k + 0.5 * w) * dx, dx, w, shape), 0.0, places=12)
                    self.assertEqual(bm.lid_ramp_fraction(k, (k + 0.5 * w + 1.0) * dx, dx, w, shape), 0.0)
                    self.assertAlmostEqual(bm.lid_ramp_fraction(k, k * dx, dx, w, shape), 0.5, places=12)
                    for z_cells in np.linspace(k - w, k + w, 33):
                        got = bm.lid_ramp_fraction(k, float(z_cells) * dx, dx, w, shape)
                        self.assertAlmostEqual(got, _ref_weight(k, float(z_cells) * dx, dx, w, shape), places=12)
                z = 40.37 * dx
                ws = [bm.lid_ramp_fraction(k, z, dx, w, shape) for k in range(30, 52)]
                self.assertTrue(all(b >= a for a, b in zip(ws, ws[1:])), (w, shape, ws))
        with self.assertRaises(ValueError):
            bm.lid_ramp_fraction(3, 3 * dx, dx, 0.0, "linear")
        with self.assertRaises(ValueError):
            bm.lid_ramp_fraction(3, 3 * dx, dx, 1.0, "cubic")

    def test_r3_mean_clamping_equals_the_legacy_step(self):
        """Over lid positions spread evenly around a node, every ramp clamps on average as much as the legacy step."""
        dx = 1.0 / 160.0
        for w in WIDTHS:
            for shape in SHAPES:
                for k in (3, 30, 87):
                    half = 0.5 * w + 1.0
                    zs = (k - half + (np.arange(8192) + 0.5) * (2.0 * half / 8192.0)) * dx
                    ramp = np.mean([bm.lid_ramp_fraction(k, z, dx, w, shape) for z in zs])
                    step = np.mean([1.0 if k * dx >= z else 0.0 for z in zs])
                    self.assertAlmostEqual(ramp, step, places=9, msg=(w, shape, k))

    def test_r4_clamped_total_changes_continuously(self):
        """sum_k c_k(z_lid) changes by at most 1.5 x the lid travel per lid step (no whole-layer step)."""
        dx = 1.0 / 160.0
        step = 1.0 / 64.0
        z_cells = np.arange(24.0, 16.0 - 1e-12, -step)
        for w in (1.0, 1.5, 2.0):
            for shape in SHAPES:
                tot = np.array([sum(bm.lid_ramp_fraction(k, zc * dx, dx, w, shape) for k in range(0, 40))
                                for zc in z_cells])
                worst = float(np.max(np.abs(np.diff(tot))))
                self.assertLessEqual(worst, 1.5 * step + 1e-9, (w, shape, worst))

    def test_r5_bc_fix_meta_keys_and_order(self):
        """Receipt keys: unchanged for legacy / k_floor / linear · the two ramp keys appended only with a ramp."""
        dx6 = 1.0 / 15.0
        self.assertIsNone(bm.make_bc_fix_meta("legacy", "legacy", -1, dx6))
        m = bm.make_bc_fix_meta("k_floor", "legacy", 3, dx6)
        self.assertEqual(list(m), ["bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box"])
        self.assertEqual(m, dict(bc_fix_generation="w1f_route_ii_bc_v1", floor_bc="k_floor", lid_bc="legacy",
                                 floor_plane_k=3, floor_plane_box=round(3.0 * dx6, 6)))
        m = bm.make_bc_fix_meta("legacy", "linear", -1, dx6)
        self.assertEqual(m, dict(bc_fix_generation="w1f_route_ii_bc_v1", floor_bc="legacy", lid_bc="linear",
                                 floor_plane_k=None, floor_plane_box=None))
        self.assertEqual(list(m), ["bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box"])
        m = bm.make_bc_fix_meta("k_floor", "linear", 4, 1.0 / 20.0, 2.0, "smoothstep")
        self.assertEqual(list(m), ["bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box",
                                   "lid_ramp_cells", "lid_ramp_shape"])
        self.assertEqual((m["lid_ramp_cells"], m["lid_ramp_shape"], m["lid_bc"]), (2.0, "smoothstep", "linear"))

    def test_r6_npz_members_only_with_a_ramp(self):
        """State npz: the two ramp members are written only for a ramp run; the (a) members stay as they were."""
        base = dict(
            se_pts_load=np.zeros((2, 3)), se_pts_ul=np.zeros((2, 3)), se_gids=np.array([0, 1]),
            se_fids=np.array([1, 1]), am_centers_load_box=np.zeros((1, 3)), am_centers_ul_box=np.zeros((1, 3)),
            am_radii_box=np.array([0.1]), z_floor_box=0.2, z_after_load=0.8, z_bed_ul_um=1.0, dx=0.05,
            lx_um=2.5, ly_um=2.5, lz_um=3.0, nx=20, ny=20, pvol_se_box=1e-6,
        )
        lin = bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05)
        ramp = bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05, 1.5, "smoothstep")
        with tempfile.TemporaryDirectory() as td:
            p_lin = bm.save_benchmark_state_npz(Path(td) / "lin.npz", bc_fix_meta=lin, **base)
            p_ramp = bm.save_benchmark_state_npz(Path(td) / "ramp.npz", bc_fix_meta=ramp, **base)
            p_none = bm.save_benchmark_state_npz(Path(td) / "none.npz", **base)
            with np.load(p_lin, allow_pickle=False) as a, np.load(p_ramp, allow_pickle=False) as b, \
                    np.load(p_none, allow_pickle=False) as c:
                self.assertEqual(sorted(set(b.files) - set(a.files)), ["lid_ramp_cells", "lid_ramp_shape"])
                self.assertEqual(sorted(set(a.files) - set(c.files)),
                                 ["bc_fix_generation", "floor_bc", "floor_plane_k", "lid_bc"])
                self.assertEqual(float(b["lid_ramp_cells"][0]), 1.5)
                self.assertEqual(b["lid_ramp_cells"].dtype, np.float64)
                self.assertEqual(str(b["lid_ramp_shape"]), "smoothstep")
                for name in a.files:
                    self.assertTrue(np.array_equal(a[name], b[name]), name)

    def test_r7_refused_before_packing_or_taichi(self):
        """A bad ramp argument is refused inside run_am_3way_benchmark before any packing or taichi work."""
        orig = bm.prepare_shifted_3way_initial_state

        def boom(**_kw):
            raise AssertionError("prepare called before the refusal")
        bm.prepare_shifted_3way_initial_state = boom
        try:
            for kw in (dict(lid_bc="legacy", lid_ramp_cells=2.0), dict(lid_bc="linear", lid_ramp_cells=0.0),
                       dict(lid_bc="linear", lid_ramp_shape="smoothstep"),
                       dict(lid_bc="linear", lid_ramp_cells=2.0, lid_ramp_shape="cubic")):
                with self.assertRaises(ValueError, msg=repr(kw)):
                    bm.run_am_3way_benchmark(name="x", am_model="full_mpm", arch="cpu", **kw)
        finally:
            bm.prepare_shifted_3way_initial_state = orig

    def test_r8_cli_refusals_and_help(self):
        """CLI: a ramp without --lid-bc linear and a bad width are refused with rc 2 before any work; help lists both."""
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "r.json"
            for extra, why in ((["--lid-bc", "legacy", "--lid-ramp-cells", "2"], "refused"),
                               (["--lid-bc", "linear", "--lid-ramp-cells", "nan"], "refused"),
                               (["--lid-bc", "linear", "--lid-ramp-cells", "0"], "refused"),
                               (["--lid-bc", "linear", "--lid-ramp-shape", "smoothstep"], "refused"),
                               (["--lid-bc", "linear", "--lid-ramp-cells", "2", "--lid-ramp-shape", "cubic"],
                                "invalid choice")):
                r = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"), "RUN_3WAY",
                                    "--name", "x", "--am-model", "full_mpm", "--arch", "cpu", "--out", str(out)] + extra,
                                   capture_output=True, text=True)
                self.assertEqual(r.returncode, 2, (extra, r.stderr[-600:]))
                self.assertIn(why, r.stderr, (extra, r.stderr[-600:]))
                self.assertFalse(out.exists(), extra)
        h = subprocess.run([sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"), "RUN_3WAY", "--help"],
                           capture_output=True, text=True)
        self.assertEqual(h.returncode, 0)
        flat = " ".join(h.stdout.split())
        for frag in ("--lid-bc {legacy,linear}", "--lid-ramp-cells", "--lid-ramp-shape {linear,smoothstep}"):
            self.assertIn(frag, flat)


if __name__ == "__main__":
    unittest.main()
