#!/usr/bin/env python3
"""Unit tests for Coating 2D MPM Stage 2B (7-SE cluster friction x 3-seed pack)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import coating_mpm_cluster_pilot as cl  # noqa: E402
import coating_mpm_cluster_stage2b as c2b  # noqa: E402


class TestCoatingClusterStage2B(unittest.TestCase):
    def test_seeded_geometry_strict_non_overlap_and_parity(self) -> None:
        am_c = np.array([0.50, 0.22])
        c101_ref = cl.build_7disk_se_cluster(am_c, 0.18, 0.03, 200)
        c101 = c2b.build_7disk_se_cluster_seeded(am_c, 0.18, 0.03, 200, seed=101)
        np.testing.assert_allclose(c101, c101_ref, rtol=0.0, atol=0.0)

        c202 = c2b.build_7disk_se_cluster_seeded(am_c, 0.18, 0.03, 200, seed=202)
        c303 = c2b.build_7disk_se_cluster_seeded(am_c, 0.18, 0.03, 200, seed=303)
        # Reproducible & distinct from baseline and each other
        np.testing.assert_allclose(c202, c2b.build_7disk_se_cluster_seeded(am_c, 0.18, 0.03, 200, seed=202))
        self.assertGreater(float(np.linalg.norm(c202 - c101)), 1e-3)
        self.assertGreater(float(np.linalg.norm(c303 - c202)), 1e-3)

    def test_32_arm_matrix_balanced(self) -> None:
        specs = c2b.build_stage2b_specs(Path("."))
        self.assertEqual(len(specs), 32)
        self.assertEqual(len({s["arm_id"] for s in specs}), 32)
        # Verify s101 omits already-archived mu=0.5 while s202/s303 include all 3 frictions
        s101_mus = {s["mu"] for s in specs if s["seed"] == 101}
        s202_mus = {s["mu"] for s in specs if s["seed"] == 202}
        s303_mus = {s["mu"] for s in specs if s["seed"] == 303}
        self.assertEqual(s101_mus, {0.0, 0.25})
        self.assertEqual(s202_mus, {0.0, 0.25, 0.5})
        self.assertEqual(s303_mus, {0.0, 0.25, 0.5})

    def test_live_2step_smoke_S_and_F_on_s202(self) -> None:
        eng = cl.load_engine(REPO)
        with tempfile.TemporaryDirectory(prefix="ct2b_smoke_") as td:
            for contact in ("S", "F"):
                r = c2b.run_cluster_arm_seeded(
                    eng,
                    f"SMOKE_{contact}_S202",
                    contact=contact,
                    pinch_frac=0.40,
                    shear_over_d=1.20,
                    mu=0.25,
                    seed=202,
                    cells=8,
                    out=Path(td) / contact,
                    n_steps_override=2,
                )
                self.assertEqual(r["status"], "COMPLETE")
                self.assertEqual(r["dup_steps"], 0)
                self.assertEqual(r["nonfinite_count"], 0)
                self.assertGreaterEqual(r["min_blade_n_over_sy"], 0.0)
                self.assertGreaterEqual(r["min_am_n_over_sy"], 0.0)
                self.assertFalse(r["physics_result"])
                self.assertIn("flat_pct_vs_init_discrete", r)
                self.assertIn("flat_pct_vs_nominal_d_se", r)


if __name__ == "__main__":
    unittest.main()
