#!/usr/bin/env python3
"""Tests-first suite for Suyoung 3D Wave 1F producer w1f_route_ii_bc_v2 (lid (b) two_stage_servo)
and W1E-RII / W1F-LRP P2 closures (k_floor < 2 pre-Taichi rc=2 refusal & v2 .npz 1:1 alignment).

DEVELOPMENT_DATA_ONLY · physics_result / stage3_go / three_dimensional_go = false.
Basis: docs/reviews/suyoung_3d_wave1f_m3_qual_20261209/preregistration.md (v2, §1-1, §1-2, §4-1).
"""
from __future__ import annotations

import inspect
import math
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_am_benchmark as bm  # noqa: E402


class TestWave1FLidServoV2LayerA(unittest.TestCase):
    """Pure-NumPy & pre-Taichi CLI contract tests (seconds, zero Taichi required)."""

    def test_v2_01_constants_and_backward_compatible_defaults(self):
        self.assertEqual(bm.BC_FIX_GENERATION, "w1f_route_ii_bc_v1")
        self.assertEqual(bm.BC_FIX_GENERATION_V2, "w1f_route_ii_bc_v2")
        self.assertEqual(bm.LID_CONTROL_MODES, ("constant_v_fixed_hold", "two_stage_servo"))
        self.assertEqual(bm.LID_SLOW_TRIGGER_FRAC_DEFAULT, 0.75)
        self.assertEqual(bm.LID_SLOW_FACTOR_DEFAULT, 0.25)
        self.assertEqual(bm.LID_SERVO_KP_DEFAULT, 0.5)
        sig = inspect.signature(bm.run_am_3way_benchmark).parameters
        self.assertEqual(sig["lid_control"].default, "constant_v_fixed_hold")
        self.assertEqual(sig["lid_slow_trigger_frac"].default, 0.75)
        self.assertEqual(sig["lid_slow_factor"].default, 0.25)
        self.assertEqual(sig["lid_servo_kp"].default, 0.5)

    def test_v2_02_k_floor_lt2_refused_before_taichi_and_cli_rc2(self):
        # W1E-RII-P2-01 / W1F-LRP-P2-02: 4c sz=-1 -> k_floor=1 < 2 MUST fail in validate_bc_modes & CLI rc=2 before Taichi
        self.assertEqual(bm.compute_z_floor_base_cells(20.0, 4), 2)
        self.assertEqual(bm.compute_z_floor_base_cells(20.0, 6), 3)
        self.assertEqual(bm.compute_z_floor_base_cells(20.0, 8), 4)
        self.assertEqual(bm.compute_z_floor_base_cells(20.0, 12), 6)
        with self.assertRaises(ValueError):
            bm.validate_bc_modes("k_floor", "linear", (0.0, 0.0, -1.0), cells_per_d_se=4, lx_um=20.0)
        with self.assertRaises(ValueError):
            bm.validate_bc_modes("k_floor", "legacy", (0.0, 0.0, -2.0), cells_per_d_se=6, lx_um=20.0)
        # 6c sz=-1 -> k_floor = 3 - 1 = 2 >= 2 is valid
        self.assertEqual(
            bm.validate_bc_modes("k_floor", "linear", (0.0, 0.0, -1.0), cells_per_d_se=6, lx_um=20.0),
            ("k_floor", "linear"),
        )
        # CLI subprocess check: 4c sz=-1 MUST exit rc=2 before import taichi or packing
        cmd = [
            sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"),
            "RUN_3WAY", "--name", "bad_kfloor", "--am-model", "full_mpm",
            "--cells", "4", "--floor-bc", "k_floor", "--lid-bc", "linear",
            "--grid-origin-shift", "0", "0", "-1", "--arch", "cpu",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 2, f"Expected rc=2, got {res.returncode}: stderr={res.stderr}")
        self.assertIn("refused before any work", res.stderr)
        self.assertIn("k_floor", res.stderr)

    def test_v2_03_validate_lid_control_accepts_and_refuses_fail_closed(self):
        v = bm.validate_lid_control
        self.assertEqual(v(), ("constant_v_fixed_hold", 0.75, 0.25, 0.5))
        self.assertEqual(v("two_stage_servo", 0.75, 0.25, 0.5), ("two_stage_servo", 0.75, 0.25, 0.5))
        self.assertEqual(v("two_stage_servo", 0.80, 0.20, 0.4), ("two_stage_servo", 0.80, 0.20, 0.4))
        bad = [
            ("unknown_mode", 0.75, 0.25, 0.5),
            ("constant_v_fixed_hold", 0.80, 0.25, 0.5),   # non-default param with default mode
            ("constant_v_fixed_hold", 0.75, 0.20, 0.5),
            ("constant_v_fixed_hold", 0.75, 0.25, 0.8),
            ("two_stage_servo", 0.0, 0.25, 0.5),
            ("two_stage_servo", 1.0, 0.25, 0.5),
            ("two_stage_servo", 0.75, 0.0, 0.5),
            ("two_stage_servo", 0.75, 1.5, 0.5),
            ("two_stage_servo", 0.75, 0.25, -0.1),
            ("two_stage_servo", 0.75, 0.25, float("nan")),
            ("two_stage_servo", True, 0.25, 0.5),
        ]
        for args in bad:
            with self.assertRaises(ValueError, msg=repr(args)):
                v(*args)
        # CLI pre-Taichi rc=2 refusal for invalid lid-control combo
        cmd = [
            sys.executable, str(SCRIPTS / "suyoung_3d_am_benchmark.py"),
            "RUN_3WAY", "--name", "bad_servo", "--am-model", "full_mpm",
            "--lid-control", "two_stage_servo", "--lid-slow-factor", "0.0", "--arch", "cpu",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        self.assertEqual(res.returncode, 2, f"Expected rc=2, got {res.returncode}: stderr={res.stderr}")
        self.assertIn("refused before any work", res.stderr)

    def test_v2_04_servo_velocity_sign_clip_and_qs_linearity(self):
        fn = bm.compute_two_stage_servo_velocity
        v_slow = 0.01
        # Exact target -> zero velocity
        self.assertEqual(fn(0.30, 0.30, v_slow, 0.5), 0.0)
        # Under-pressure (p_top < target) -> negative velocity (move lid DOWN to compress)
        v_down = fn(0.24, 0.30, v_slow, 0.5)
        self.assertAlmostEqual(v_down, -0.5 * (0.06 / 0.30) * v_slow, places=15)
        self.assertLess(v_down, 0.0)
        # Over-pressure (p_top > target) -> positive velocity (move lid UP to relieve)
        v_up = fn(0.36, 0.30, v_slow, 0.5)
        self.assertAlmostEqual(v_up, +0.5 * (0.06 / 0.30) * v_slow, places=15)
        self.assertGreater(v_up, 0.0)
        # Extreme errors strictly clipped to [-v_slow, +v_slow]
        self.assertEqual(fn(0.0, 0.30, v_slow, 2.0), -v_slow)
        self.assertEqual(fn(1.5, 0.30, v_slow, 2.0), +v_slow)
        # QS speed-halving linearity: halving v_slow halves v_servo identically
        self.assertAlmostEqual(fn(0.27, 0.30, 0.5 * v_slow, 0.5) / fn(0.27, 0.30, v_slow, 0.5), 0.5, places=15)

    def test_v2_05_bc_fix_meta_and_npz_1to1_alignment_preserves_v1(self):
        base = dict(
            se_pts_load=np.zeros((2, 3)), se_pts_ul=np.zeros((2, 3)), se_gids=np.array([0, 1]),
            se_fids=np.array([1, 1]), am_centers_load_box=np.zeros((1, 3)), am_centers_ul_box=np.zeros((1, 3)),
            am_radii_box=np.array([0.1]), z_floor_box=0.2, z_after_load=0.8, z_bed_ul_um=1.0, dx=0.05,
            lx_um=2.5, ly_um=2.5, lz_um=3.0, nx=20, ny=20, pvol_se_box=1e-6,
        )
        # v1 (constant_v_fixed_hold) MUST stay completely unchanged
        m_v1 = bm.make_bc_fix_meta("k_floor", "linear", 4, 0.05)
        self.assertEqual(m_v1["bc_fix_generation"], "w1f_route_ii_bc_v1")
        self.assertEqual(list(m_v1), ["bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box"])
        # v2 (two_stage_servo) gets w1f_route_ii_bc_v2 AND 1:1 npz alignment incl. floor_plane_box & lid_control
        m_v2 = bm.make_bc_fix_meta(
            "k_floor", "linear", 4, 0.05,
            lid_control="two_stage_servo", lid_slow_trigger_frac=0.75, lid_slow_factor=0.25, lid_servo_kp=0.5,
        )
        self.assertEqual(m_v2["bc_fix_generation"], "w1f_route_ii_bc_v2")
        self.assertEqual(m_v2["lid_control"], "two_stage_servo")
        self.assertEqual(m_v2["floor_plane_box"], round(4.0 * 0.05, 6))
        # Also test legacy floor + two_stage_servo (floor_plane_k=None -> -1 sentinel, floor_plane_box=None -> NaN)
        m_v2_leg = bm.make_bc_fix_meta(
            "legacy", "linear", -1, 0.05,
            lid_control="two_stage_servo", lid_slow_trigger_frac=0.75, lid_slow_factor=0.25, lid_servo_kp=0.5,
        )
        self.assertEqual(m_v2_leg["bc_fix_generation"], "w1f_route_ii_bc_v2")
        self.assertIsNone(m_v2_leg["floor_plane_k"])
        self.assertIsNone(m_v2_leg["floor_plane_box"])

        with tempfile.TemporaryDirectory() as td:
            p_v1 = bm.save_benchmark_state_npz(Path(td) / "v1.npz", bc_fix_meta=m_v1, **base)
            p_v2 = bm.save_benchmark_state_npz(Path(td) / "v2.npz", bc_fix_meta=m_v2, **base)
            p_v2l = bm.save_benchmark_state_npz(Path(td) / "v2l.npz", bc_fix_meta=m_v2_leg, **base)
            with np.load(p_v1, allow_pickle=False) as d1, np.load(p_v2, allow_pickle=False) as d2, \
                    np.load(p_v2l, allow_pickle=False) as d2l:
                self.assertNotIn("floor_plane_box", d1.files)
                self.assertNotIn("lid_control", d1.files)
                for k in ("bc_fix_generation", "floor_bc", "lid_bc", "floor_plane_k", "floor_plane_box",
                          "lid_control", "lid_slow_trigger_frac", "lid_slow_factor", "lid_servo_kp"):
                    self.assertIn(k, d2.files, f"Missing v2 npz member {k}")
                self.assertEqual(str(d2["bc_fix_generation"]), "w1f_route_ii_bc_v2")
                self.assertEqual(str(d2["lid_control"]), "two_stage_servo")
                self.assertAlmostEqual(float(d2["floor_plane_box"][0]), 0.2, places=12)
                self.assertAlmostEqual(float(d2["lid_slow_trigger_frac"][0]), 0.75, places=12)
                self.assertAlmostEqual(float(d2["lid_slow_factor"][0]), 0.25, places=12)
                self.assertAlmostEqual(float(d2["lid_servo_kp"][0]), 0.5, places=12)
                self.assertEqual(int(d2l["floor_plane_k"][0]), -1)
                self.assertTrue(math.isnan(float(d2l["floor_plane_box"][0])))

    def test_v2_06_qs_clock_and_speed_ratios_locked(self):
        # EVAL_W1F_QS §1-2.2 & §1-2.3: v_wall ratio, v_slow ratio in [0.49, 0.51], t_hold_phys diff <= 0.5%
        c1 = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
            platen_mach=0.0025, hold_steps=400, substeps_per_frame=20,
            clock_ref_cells_per_d_se=6, dens_gen="lab20261014",
        )
        c2 = bm.compute_3way_physical_clock_schedule(
            am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=8,
            e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25,
            platen_mach=0.00125, hold_steps=400, substeps_per_frame=20,
            clock_ref_cells_per_d_se=6, dens_gen="lab20261014",
        )
        r_v = c2["v_wall"] / c1["v_wall"]
        r_vs = (0.25 * c2["v_wall"]) / (0.25 * c1["v_wall"])
        t1 = c1["hold_steps_eff"] * c1["dt"]
        t2 = c2["hold_steps_eff"] * c2["dt"]
        self.assertTrue(0.49 <= r_v <= 0.51, r_v)
        self.assertTrue(0.49 <= r_vs <= 0.51, r_vs)
        self.assertLessEqual(abs(t1 - t2) / t1, 0.005)


if __name__ == "__main__":
    unittest.main(verbosity=2)
