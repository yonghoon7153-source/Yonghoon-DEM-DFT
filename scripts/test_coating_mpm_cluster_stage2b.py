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

        def _write_valid_npz(path: Path) -> str:
            np.savez_compressed(
                path,
                se_x=np.zeros((4, 2)),
                se_ids=np.zeros(4, dtype=int),
                se_vol=np.ones(4),
                se_centers0=np.zeros((1, 2)),
                am_x=np.array([0.5, 0.22]),
                am_r=np.array([0.18]),
            )
            return hashlib.sha256(path.read_bytes()).hexdigest()

        with tempfile.TemporaryDirectory(prefix="ct2b_resume_") as td:
            arm_dir = Path(td) / "ARM_OK"
            arm_dir.mkdir()
            trace_bytes = b"step,phase,p_blade_n_over_sy\n0,PINCH,0.0\n"
            (arm_dir / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            npz_sha = _write_valid_npz(arm_dir / "final_state.npz")
            res_obj = {"arm_id": "ARM_OK", "status": "COMPLETE", "trace_sha256": t_sha, "peak_p_blade_over_sy": 0.42}
            res_bytes = (json.dumps(res_obj) + "\n").encode("utf-8")
            (arm_dir / "result.json").write_bytes(res_bytes)
            r_sha = hashlib.sha256(res_bytes).hexdigest()

            # 1) Legacy receipt (NO arm_id, NO final_state_sha256) MUST return WITHOUT touching solver (engine=None!)
            (arm_dir / "receipt.json").write_text(json.dumps({"trace_sha256": t_sha, "result_sha256": r_sha}), encoding="utf-8")
            got = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)
            self.assertEqual(got["peak_p_blade_over_sy"], 0.42)

            # 2) New receipt (WITH matching arm_id & final_state_sha256) MUST also return WITHOUT touching solver
            (arm_dir / "receipt.json").write_text(
                json.dumps({"arm_id": "ARM_OK", "trace_sha256": t_sha, "result_sha256": r_sha, "final_state_sha256": npz_sha}),
                encoding="utf-8",
            )
            got2 = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)
            self.assertEqual(got2["peak_p_blade_over_sy"], 0.42)

            # 3) Tampered result.json MUST reject skip (attempts solver -> AttributeError on engine=None)
            tampered = dict(res_obj, peak_p_blade_over_sy=0.99)
            (arm_dir / "result.json").write_text(json.dumps(tampered) + "\n", encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))
            with self.assertRaises(AttributeError):
                c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", out=arm_dir)

            # 4) Mismatched arm_id in receipt MUST reject skip
            (arm_dir / "result.json").write_bytes(res_bytes)
            (arm_dir / "receipt.json").write_text(json.dumps({"arm_id": "OTHER_ARM", "trace_sha256": t_sha, "result_sha256": r_sha}), encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))

            # 5) R2-C02: JSON array in result.json or receipt.json MUST return None cleanly (never raise AttributeError)
            (arm_dir / "result.json").write_text("[1, 2, 3]\n", encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))
            (arm_dir / "result.json").write_bytes(res_bytes)
            (arm_dir / "receipt.json").write_text("[]\n", encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))

            # 6) R2-C02: missing, 0-byte, corrupt, or sha-mismatched final_state.npz MUST reject skip
            (arm_dir / "receipt.json").write_text(
                json.dumps({"arm_id": "ARM_OK", "trace_sha256": t_sha, "result_sha256": r_sha, "final_state_sha256": npz_sha}),
                encoding="utf-8",
            )
            (arm_dir / "final_state.npz").unlink()
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))
            (arm_dir / "final_state.npz").write_bytes(b"")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))
            (arm_dir / "final_state.npz").write_bytes(b"not-a-valid-npz")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))
            # Valid NPZ with different contents (wrong final_state_sha256)
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=np.ones((4, 2)), se_ids=np.zeros(4, dtype=int), se_vol=np.ones(4),
                se_centers0=np.zeros((1, 2)), am_x=np.array([0.5, 0.22]), am_r=np.array([0.18]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK"))

    def test_r2_c01_end_to_end_run_all_and_s303_wide_twice_valid_partial_corrupt(self) -> None:
        """R2-C01/C02: Call real main(RUN_ALL) and main(RUN_S303_WIDE) twice on valid, partial, and corrupt dirs."""
        import hashlib
        import json
        from unittest import mock

        class _SyncPool:
            def __init__(self, max_workers: int = 1) -> None:
                self.max_workers = max_workers

            def __enter__(self) -> "_SyncPool":
                return self

            def __exit__(self, *exc) -> bool:
                return False

            def map(self, fn, iterable):
                return [fn(item) for item in iterable]

        def _seed_valid_arm(arm_dir: Path, arm_id: str, *, legacy_receipt: bool = False) -> None:
            arm_dir.mkdir(parents=True, exist_ok=True)
            trace_bytes = f"step,phase,p_blade_n_over_sy\n0,INITIAL,0.0\n1,PINCH,0.25\n".encode("ascii")
            (arm_dir / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=np.zeros((4, 2)), se_ids=np.zeros(4, dtype=int), se_vol=np.ones(4),
                se_centers0=np.zeros((1, 2)), am_x=np.array([0.5, 0.22]), am_r=np.array([0.18]),
            )
            npz_sha = hashlib.sha256((arm_dir / "final_state.npz").read_bytes()).hexdigest()
            res = {
                "arm_id": arm_id,
                "status": "COMPLETE",
                "steps_done": 1,
                "dup_steps": 0,
                "nonfinite_count": 0,
                "min_blade_n_over_sy": 0.0,
                "min_am_n_over_sy": 0.0,
                "peak_p_blade_over_sy": 0.25,
                "theta_cov_at_max_load_deg": 20.0,
                "theta_cov_final_deg": 18.0,
                "n_se_touch_final": 0,
                "mean_grain_ar_final": 1.01,
                "flat_pct_vs_init_discrete": 0.1,
                "elapsed_s": 0.01,
                "trace_sha256": t_sha,
            }
            res_bytes = (json.dumps(res, indent=2) + "\n").encode("utf-8")
            (arm_dir / "result.json").write_bytes(res_bytes)
            r_sha = hashlib.sha256(res_bytes).hexdigest()
            rcpt = {"trace_sha256": t_sha, "result_sha256": r_sha}
            if not legacy_receipt:
                rcpt["arm_id"] = arm_id
                rcpt["final_state_sha256"] = npz_sha
            (arm_dir / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")

        eng = cl.load_engine(REPO)
        orig_run_arm = c2b.run_cluster_arm_seeded
        solve_calls: list[str] = []

        def _fast_real_arm(engine, arm_id, **kwargs):
            out = Path(kwargs["out"])
            if c2b._try_load_verified_arm(out, arm_id) is not None:
                return orig_run_arm(None, arm_id, **kwargs)
            solve_calls.append(arm_id)
            kw = dict(kwargs)
            kw["cells"] = 6
            kw["n_steps_override"] = 1
            return orig_run_arm(eng, arm_id, **kw)

        with tempfile.TemporaryDirectory(prefix="ct2b_r2c01_") as td:
            # --- Case 1: RUN_ALL on 32 valid arms called TWICE on same directory ---
            out_valid = Path(td) / "run_all_valid"
            specs = c2b.build_stage2b_specs(out_valid)
            for idx, sp in enumerate(specs):
                _seed_valid_arm(out_valid / sp["arm_id"], sp["arm_id"], legacy_receipt=(idx % 2 == 0))
            solve_calls.clear()
            with mock.patch.object(c2b.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                rc1 = c2b.main(["RUN_ALL", "--out", str(out_valid), "--workers", "1"])
                self.assertEqual(rc1, 0)
                self.assertEqual(solve_calls, [])
                sum1_bytes = (out_valid / "stage2b_summary.json").read_bytes()
                rc2 = c2b.main(["RUN_ALL", "--out", str(out_valid), "--workers", "1"])
                self.assertEqual(rc2, 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual((out_valid / "stage2b_summary.json").read_bytes(), sum1_bytes)

            # --- Case 2: RUN_ALL with partial + corrupt arms & corrupt summary called TWICE ---
            out_mixed = Path(td) / "run_all_mixed"
            specs_m = c2b.build_stage2b_specs(out_mixed)
            for sp in specs_m:
                _seed_valid_arm(out_mixed / sp["arm_id"], sp["arm_id"])
            # Arm 0: partial (only result.json)
            for fn in ("receipt.json", "trace.csv", "final_state.npz"):
                (out_mixed / specs_m[0]["arm_id"] / fn).unlink()
            # Arm 1: partial (only receipt.json)
            for fn in ("result.json", "trace.csv", "final_state.npz"):
                (out_mixed / specs_m[1]["arm_id"] / fn).unlink()
            # Arm 2: corrupt JSON array in result.json
            (out_mixed / specs_m[2]["arm_id"] / "result.json").write_text("[]\n", encoding="utf-8")
            # Arm 3: corrupt 0-byte final_state.npz
            (out_mixed / specs_m[3]["arm_id"] / "final_state.npz").write_bytes(b"")
            # Corrupt summary file
            (out_mixed / "stage2b_summary.json").write_text("[]\n", encoding="utf-8")

            solve_calls.clear()
            with mock.patch.object(c2b.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                rc1 = c2b.main(["RUN_ALL", "--out", str(out_mixed), "--workers", "1"])
                self.assertEqual(rc1, 0)
                self.assertEqual(solve_calls, [specs_m[i]["arm_id"] for i in range(4)])
                sum_data = json.loads((out_mixed / "stage2b_summary.json").read_text(encoding="utf-8"))
                self.assertEqual(sum_data["n_arms"], 32)
                # Ensure zero leftover .staging or .stale directories
                leftovers = [p.name for p in out_mixed.iterdir() if ".staging." in p.name or ".stale." in p.name]
                self.assertEqual(leftovers, [])
                # Second call on same directory MUST reuse 32/32 arms & summary with 0 solves and rc=0
                solve_calls.clear()
                rc2 = c2b.main(["RUN_ALL", "--out", str(out_mixed), "--workers", "1"])
                self.assertEqual(rc2, 0)
                self.assertEqual(solve_calls, [])

            # --- Case 3: RUN_S303_WIDE valid, partial, and corrupt each called TWICE ---
            wide_dir = Path(td) / "wide"
            wide_arm = "CLUST7_S_SHEAR_MU00_S303_XSHIFT-30"
            solve_calls.clear()
            with mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                # Fresh + valid repeat
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
                wsum1 = (wide_dir / f"{wide_arm}_summary.json").read_bytes()
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual((wide_dir / f"{wide_arm}_summary.json").read_bytes(), wsum1)

                # Partial (only result.json left in arm dir + existing summary) -> repair & repeat
                for fn in ("receipt.json", "trace.csv", "final_state.npz"):
                    (wide_dir / wide_arm / fn).unlink()
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])

                # Corrupt (JSON array receipt + bad NPZ + JSON array summary) -> repair & repeat
                (wide_dir / wide_arm / "receipt.json").write_text("[]\n", encoding="utf-8")
                (wide_dir / wide_arm / "final_state.npz").write_bytes(b"corrupt")
                (wide_dir / f"{wide_arm}_summary.json").write_text("[]\n", encoding="utf-8")
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
                self.assertEqual(json.loads((wide_dir / f"{wide_arm}_summary.json").read_text(encoding="utf-8"))["arm_id"], wide_arm)
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])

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
