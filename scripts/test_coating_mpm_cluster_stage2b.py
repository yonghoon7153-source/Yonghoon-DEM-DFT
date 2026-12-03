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

    def test_r4a_summary_invariants_and_resume_guard(self) -> None:
        import json
        sum_path = REPO / "docs/reviews/coating_mpm_cluster_stage2b_20261203/results/stage2b_summary.json"
        data = json.loads(sum_path.read_text(encoding="utf-8"))
        # 4A-C01: S/SHEAR/mu=0 excludes DOMAIN_EXIT_RELEASE s303 from RELEASE endpoint medians
        cells = {(c["contact"], c["mode"], c["mu"]): c for c in data["balanced_36arm_factorial_medians"]}
        c_ss0 = cells[("S", "SHEAR", 0.0)]
        self.assertEqual(c_ss0["n_peak_seeds"], 3)
        self.assertEqual(c_ss0["n_endpoint_complete"], 2)
        self.assertEqual(c_ss0["endpoint_complete_seed_ids"], [101, 202])
        self.assertEqual(c_ss0["touch_end_by_seed"], [0, 0, None])
        self.assertAlmostEqual(c_ss0["flat_vs_init_median_pct"], 5.0325, delta=0.005)
        self.assertAlmostEqual(c_ss0["mean_grain_ar_median"], 1.13084, delta=0.001)
        # 4A-C02: s101 mu=0.5 restored from raw NPZ -> exact 3-seed medians & 16/18 F <= 0.2%
        self.assertAlmostEqual(cells[("S", "NORM", 0.5)]["flat_vs_init_median_pct"], 9.221, delta=0.005)
        self.assertAlmostEqual(cells[("S", "SHEAR", 0.5)]["flat_vs_init_median_pct"], 9.550, delta=0.005)
        self.assertAlmostEqual(cells[("F", "NORM", 0.5)]["flat_vs_init_median_pct"], 0.182, delta=0.005)
        self.assertAlmostEqual(cells[("F", "SHEAR", 0.5)]["flat_vs_init_median_pct"], 0.196, delta=0.005)
        r4a = data["r4a_audit_corrections"]
        self.assertEqual(r4a["p1_02_s101_mu50_flattening_restored"]["f_arms_le_0p2_pct"], "16/18")
        self.assertAlmostEqual(
            r4a["p1_02_s101_mu50_flattening_restored"]["f_max_individual_arm"]["flat_pct_vs_init_discrete"],
            0.60658, delta=1e-4,
        )
        self.assertEqual(r4a["p1_01_domain_exit_release"]["planned_steps_breakdown"]["total"], 13060)
        self.assertEqual(r4a["p1_01_domain_exit_release"]["steps_recorded"], 12090)
        # Verify runner resume guard checks trace.csv, trace_sha256, & result_sha256
        src = (REPO / "scripts/coating_mpm_cluster_stage2b.py").read_text(encoding="utf-8")
        self.assertIn("actual_res_sha = hashlib.sha256(res_bytes).hexdigest()", src)

    def test_3a_c01_resume_valid_legacy_and_tampered_result(self) -> None:
        import hashlib
        import json

        with tempfile.TemporaryDirectory(prefix="ct2b_resume_") as td:
            arm_dir = Path(td) / "ARM_OK"
            arm_dir.mkdir()
            trace_bytes = b"step,phase,p_blade_n_over_sy\n0,PINCH,0.0\n"
            (arm_dir / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            res_obj = {"arm_id": "ARM_OK", "status": "COMPLETE", "trace_sha256": t_sha, "peak_p_blade_over_sy": 0.42}
            res_bytes = (json.dumps(res_obj) + "\n").encode("utf-8")
            (arm_dir / "result.json").write_bytes(res_bytes)
            r_sha = hashlib.sha256(res_bytes).hexdigest()

            # 1) Legacy receipt (NO arm_id in receipt.json) MUST return WITHOUT touching solver (engine=None!)
            (arm_dir / "receipt.json").write_text(json.dumps({"trace_sha256": t_sha, "result_sha256": r_sha}), encoding="utf-8")
            got = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)
            self.assertEqual(got["peak_p_blade_over_sy"], 0.42)

            # 2) New receipt (WITH matching arm_id) MUST also return WITHOUT touching solver
            (arm_dir / "receipt.json").write_text(json.dumps({"arm_id": "ARM_OK", "trace_sha256": t_sha, "result_sha256": r_sha}), encoding="utf-8")
            got2 = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)
            self.assertEqual(got2["peak_p_blade_over_sy"], 0.42)

            # 3) Tampered result.json (even with intact trace.csv!) MUST reject skip and attempt solver (AttributeError on engine=None)
            tampered = dict(res_obj, peak_p_blade_over_sy=0.99)
            (arm_dir / "result.json").write_text(json.dumps(tampered) + "\n", encoding="utf-8")
            with self.assertRaises(AttributeError):
                c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)

            # 4) Mismatched arm_id in receipt MUST reject skip
            (arm_dir / "result.json").write_bytes(res_bytes)
            (arm_dir / "receipt.json").write_text(json.dumps({"arm_id": "OTHER_ARM", "trace_sha256": t_sha, "result_sha256": r_sha}), encoding="utf-8")
            with self.assertRaises(AttributeError):
                c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)

    def test_integer_cell_xshift_exact_parity(self) -> None:
        eng = cl.load_engine(REPO)
        with tempfile.TemporaryDirectory(prefix="ct2b_xshift_") as td:
            r0 = c2b.run_cluster_arm_seeded(
                eng, "PAR_0", contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0,
                seed=303, cells=8, out=Path(td) / "p0", n_steps_override=2, x_shift_cells=0,
            )
            r1 = c2b.run_cluster_arm_seeded(
                eng, "PAR_M20", contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0,
                seed=303, cells=8, out=Path(td) / "pm20", n_steps_override=2, x_shift_cells=-20,
            )
            self.assertAlmostEqual(r0["peak_p_blade_over_sy"], r1["peak_p_blade_over_sy"], places=12)
            self.assertAlmostEqual(r0["mean_grain_ar_final"], r1["mean_grain_ar_final"], places=12)
            self.assertAlmostEqual(r0["flat_pct_vs_init_discrete"], r1["flat_pct_vs_init_discrete"], places=12)


if __name__ == "__main__":
    unittest.main()
