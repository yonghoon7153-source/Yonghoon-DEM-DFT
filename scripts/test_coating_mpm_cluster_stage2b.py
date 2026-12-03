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

        def _make_valid_arm(
            arm_dir: Path,
            arm_id: str,
            *,
            contact: str = "S",
            seed: int = 303,
            mu: float = 0.0,
            cells: int = 8,
            x_shift_cells: int = 0,
            pinch_frac: float = 0.40,
            shear_over_d: float = 1.20,
            legacy_receipt: bool = True,
        ) -> tuple[dict, bytes, str, str, str]:
            arm_dir.mkdir(parents=True, exist_ok=True)
            contract = c2b._expected_arm_contract(
                contact=contact, pinch_frac=pinch_frac, shear_over_d=shear_over_d,
                mu=mu, seed=seed, cells=cells, x_shift_cells=x_shift_cells,
            )
            x, se_ids, volume = cl.seed_cluster_disks(contract["se_centers0"], contract["r_se"], contract["grid"])
            ar_end, dmin_end = c2b._grain_minor_and_ar(x, se_ids, volume, contract["n_se_disks"], contract["d_se"])
            cl_ar_end = float(c2b.pilot.compute_shape_metrics(x, volume, contract["d_se"])["aspect_ratio"])
            cov_end, _ = c2b.pilot.compute_conformal_arc_deg(x, contract["am_center"], contract["r_am"], contract["grid"])
            cutoff = contract["r_am"] + 1.5 / float(contract["grid"])
            nt_end = sum(
                1 for b in range(contract["n_se_disks"])
                if np.any(np.sqrt((x[se_ids == b, 0] - contract["am_center"][0]) ** 2 + (x[se_ids == b, 1] - contract["am_center"][1]) ** 2) <= cutoff)
            )
            trace_bytes = b"step,phase,p_blade_n_over_sy\n0,INITIAL,0.0\n1,PINCH,0.42\n"
            (arm_dir / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            npz_path = arm_dir / "final_state.npz"
            np.savez_compressed(
                npz_path,
                se_x=x, se_ids=se_ids, se_vol=volume,
                se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
            )
            npz_sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()
            res_obj = {
                "label": c2b.LABEL,
                "physics_result": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "registration": c2b.REGISTRATION,
                "arm_id": arm_id,
                "contact": contact,
                "seed": seed,
                "mu": mu,
                "cells": cells,
                "grid": contract["grid"],
                "pinch_frac": pinch_frac,
                "shear_over_d": shear_over_d,
                "n_se_disks": contract["n_se_disks"],
                "n_se_points": contract["n_se_points"],
                "status": "COMPLETE",
                "steps_done": 1,
                "dup_steps": 0,
                "nonfinite_count": 0,
                "min_blade_n_over_sy": 0.0,
                "min_am_n_over_sy": 0.0,
                "peak_p_blade_over_sy": 0.42,
                "cluster_ar_final": cl_ar_end,
                "mean_grain_ar_final": ar_end,
                "mean_d_minor_final": round(dmin_end, 6),
                "flat_pct_vs_init_discrete": 0.0,
                "theta_cov_at_max_load_deg": cov_end,
                "theta_cov_final_deg": cov_end,
                "n_se_touch_final": int(nt_end),
                "elapsed_s": 0.01,
                "trace_sha256": t_sha,
            }
            res_bytes = (json.dumps(res_obj, indent=2) + "\n").encode("utf-8")
            (arm_dir / "result.json").write_bytes(res_bytes)
            r_sha = hashlib.sha256(res_bytes).hexdigest()
            rcpt = {"trace_sha256": t_sha, "result_sha256": r_sha, "rows": 2}
            if not legacy_receipt:
                rcpt["arm_id"] = arm_id
                rcpt["final_state_sha256"] = npz_sha
            (arm_dir / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")
            return contract, res_bytes, t_sha, r_sha, npz_sha

        with tempfile.TemporaryDirectory(prefix="ct2b_resume_") as td:
            arm_dir = Path(td) / "ARM_OK"
            contract, res_bytes, t_sha, r_sha, npz_sha = _make_valid_arm(
                arm_dir, "ARM_OK", contact="S", seed=303, mu=0.0, cells=8, x_shift_cells=0, legacy_receipt=True
            )

            # 1) Legacy receipt (NO arm_id, NO final_state_sha256) with valid geometry MUST skip WITHOUT solver (engine=None!)
            got = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", seed=303, mu=0.0, cells=8, out=arm_dir)
            self.assertEqual(got["peak_p_blade_over_sy"], 0.42)

            # 2) R2-C02 legacy NPZ counterexamples (NO final_state_sha256!):
            # 2a) 1-element / wrong-rank coordinate array -> REJECTED!
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=np.array([0.5]), se_ids=np.array([0]), se_vol=np.array([1.0]),
                se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))

            # 2b) Mismatched points vs IDs (N points, N-1 IDs) -> REJECTED!
            x_ok, ids_ok, vol_ok = cl.seed_cluster_disks(contract["se_centers0"], contract["r_se"], contract["grid"])
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=x_ok, se_ids=ids_ok[:-1], se_vol=vol_ok,
                se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))

            # 2c) Different seed's isomorphic NPZ (s202 swapped into s303!) -> REJECTED!
            c202 = c2b._expected_arm_contract(contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=202, cells=8, x_shift_cells=0)
            x202, ids202, vol202 = cl.seed_cluster_disks(c202["se_centers0"], c202["r_se"], c202["grid"])
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=x202, se_ids=ids202, se_vol=vol202,
                se_centers0=c202["se_centers0"], am_x=c202["am_center"], am_r=np.array([c202["r_am"]]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))

            # 2d) Same seed but stretched endpoint se_x (AR mismatch vs result.json) -> REJECTED!
            x_stretch = x_ok.copy()
            x_stretch[:, 0] *= 1.5
            np.savez_compressed(
                arm_dir / "final_state.npz",
                se_x=x_stretch, se_ids=ids_ok, se_vol=vol_ok,
                se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))

            # Restore valid NPZ and test new receipt + tamper + JSON-array + 3B-C04 parameter mismatch
            _make_valid_arm(arm_dir, "ARM_OK", contact="S", seed=303, mu=0.0, cells=8, x_shift_cells=0, legacy_receipt=False)
            got2 = c2b.run_cluster_arm_seeded(None, "ARM_OK", contact="S", seed=303, mu=0.0, cells=8, out=arm_dir)
            self.assertEqual(got2["peak_p_blade_over_sy"], 0.42)

            # 3) 3B-C04: requesting different cells (12 vs 8) or x_shift (-30 vs 0) or steps_done=0 MUST REJECT!
            c_12 = c2b._expected_arm_contract(contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=303, cells=12, x_shift_cells=0)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=c_12))
            c_shift = c2b._expected_arm_contract(contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=303, cells=8, x_shift_cells=-10)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=c_shift))
            # With full engine contract (planned_steps >> 1), a 1-step checkpoint MUST be rejected!
            eng = cl.load_engine(REPO)
            c_full = c2b._expected_arm_contract(contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=303, cells=8, x_shift_cells=0, engine=eng)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=c_full))

            # 4) Tampered result.json or JSON array [] MUST reject cleanly
            (arm_dir / "result.json").write_text("[1, 2, 3]\n", encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))
            (arm_dir / "result.json").write_bytes(res_bytes)
            (arm_dir / "receipt.json").write_text("[]\n", encoding="utf-8")
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "ARM_OK", contract=contract))

            # 5) 3B-C03: Crash between two renames (dst missing, valid .staging + orphan .stale) recovers cleanly & removes orphans!
            rec_dir = Path(td) / "ARM_RECOVER"
            stg_dir = Path(td) / ".ARM_RECOVER.staging.99999"
            stl_dir = Path(td) / ".ARM_RECOVER.stale.88888"
            _make_valid_arm(stg_dir, "ARM_RECOVER", contact="S", seed=303, mu=0.0, cells=8, legacy_receipt=False)
            stl_dir.mkdir()
            (stl_dir / "garbage.txt").write_text("leftover", encoding="utf-8")
            got_rec = c2b.run_cluster_arm_seeded(None, "ARM_RECOVER", contact="S", seed=303, mu=0.0, cells=8, out=rec_dir)
            self.assertEqual(got_rec["peak_p_blade_over_sy"], 0.42)
            self.assertTrue(rec_dir.is_dir())
            self.assertFalse(stg_dir.exists())
            self.assertFalse(stl_dir.exists())

    def test_r2_c01_end_to_end_run_all_and_s303_wide_twice_valid_partial_corrupt(self) -> None:
        """R2-C01/C02/3B-C04: Real main(RUN_ALL) & main(RUN_S303_WIDE) reject tampered summaries & recover partial/corrupt dirs."""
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

        def _seed_valid_arm(arm_dir: Path, sp: dict, *, legacy_receipt: bool = False) -> None:
            arm_dir.mkdir(parents=True, exist_ok=True)
            contract = c2b._expected_arm_contract(
                contact=sp["contact"], pinch_frac=sp["pinch_frac"], shear_over_d=sp["shear_over_d"],
                mu=sp["mu"], seed=sp["seed"], cells=sp["cells"], x_shift_cells=0,
            )
            x, se_ids, volume = cl.seed_cluster_disks(contract["se_centers0"], contract["r_se"], contract["grid"])
            ar_end, dmin_end = c2b._grain_minor_and_ar(x, se_ids, volume, contract["n_se_disks"], contract["d_se"])
            cl_ar_end = float(c2b.pilot.compute_shape_metrics(x, volume, contract["d_se"])["aspect_ratio"])
            cov_end, _ = c2b.pilot.compute_conformal_arc_deg(x, contract["am_center"], contract["r_am"], contract["grid"])
            cutoff = contract["r_am"] + 1.5 / float(contract["grid"])
            nt_end = sum(
                1 for b in range(contract["n_se_disks"])
                if np.any(np.sqrt((x[se_ids == b, 0] - contract["am_center"][0]) ** 2 + (x[se_ids == b, 1] - contract["am_center"][1]) ** 2) <= cutoff)
            )
            trace_bytes = b"step,phase,p_blade_n_over_sy\n0,INITIAL,0.0\n1,PINCH,0.25\n"
            (arm_dir / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            npz_path = arm_dir / "final_state.npz"
            np.savez_compressed(
                npz_path,
                se_x=x, se_ids=se_ids, se_vol=volume,
                se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
            )
            npz_sha = hashlib.sha256(npz_path.read_bytes()).hexdigest()
            res = {
                "label": c2b.LABEL,
                "physics_result": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "registration": c2b.REGISTRATION,
                "arm_id": sp["arm_id"],
                "contact": sp["contact"],
                "seed": sp["seed"],
                "mu": sp["mu"],
                "cells": sp["cells"],
                "grid": contract["grid"],
                "pinch_frac": sp["pinch_frac"],
                "shear_over_d": sp["shear_over_d"],
                "n_se_disks": contract["n_se_disks"],
                "n_se_points": contract["n_se_points"],
                "status": "COMPLETE",
                "steps_done": 1,
                "dup_steps": 0,
                "nonfinite_count": 0,
                "min_blade_n_over_sy": 0.0,
                "min_am_n_over_sy": 0.0,
                "peak_p_blade_over_sy": 0.25,
                "cluster_ar_final": cl_ar_end,
                "theta_cov_at_max_load_deg": cov_end,
                "theta_cov_final_deg": cov_end,
                "n_se_touch_final": int(nt_end),
                "mean_grain_ar_final": ar_end,
                "mean_d_minor_final": round(dmin_end, 6),
                "flat_pct_vs_init_discrete": 0.0,
                "elapsed_s": 0.01,
                "trace_sha256": t_sha,
            }
            res_bytes = (json.dumps(res, indent=2) + "\n").encode("utf-8")
            (arm_dir / "result.json").write_bytes(res_bytes)
            r_sha = hashlib.sha256(res_bytes).hexdigest()
            rcpt = {"trace_sha256": t_sha, "result_sha256": r_sha, "rows": 2}
            if not legacy_receipt:
                rcpt["arm_id"] = sp["arm_id"]
                rcpt["final_state_sha256"] = npz_sha
            (arm_dir / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")

        eng = cl.load_engine(REPO)
        orig_run_arm = c2b.run_cluster_arm_seeded
        solve_calls: list[str] = []

        def _fast_real_arm(engine, arm_id, **kwargs):
            out = Path(kwargs["out"])
            c_no_eng = c2b._expected_arm_contract(
                contact=kwargs.get("contact", "F"),
                pinch_frac=kwargs.get("pinch_frac", 0.40),
                shear_over_d=kwargs.get("shear_over_d", 1.20),
                mu=kwargs.get("mu", 0.5),
                seed=kwargs.get("seed", 101),
                cells=kwargs.get("cells", 12),
                x_shift_cells=kwargs.get("x_shift_cells", 0),
                engine=None,
            )
            if c2b._try_load_verified_arm(out, arm_id, contract=c_no_eng) is not None:
                return orig_run_arm(None, arm_id, **kwargs)
            solve_calls.append(arm_id)
            kw = dict(kwargs)
            kw["n_steps_override"] = 1
            return orig_run_arm(eng, arm_id, **kw)

        with tempfile.TemporaryDirectory(prefix="ct2b_r2c01_") as td:
            # --- Case 1: RUN_ALL on 32 valid arms called TWICE + R2-C01 tampered summary rejection ---
            out_valid = Path(td) / "run_all_valid"
            specs = c2b.build_stage2b_specs(out_valid)
            for idx, sp in enumerate(specs):
                sp_fast = dict(sp, cells=6)
                _seed_valid_arm(out_valid / sp["arm_id"], sp_fast, legacy_receipt=(idx % 2 == 0))
            specs_fast = [dict(sp, cells=6) for sp in specs]
            solve_calls.clear()
            with mock.patch.object(c2b, "build_stage2b_specs", return_value=specs_fast), \
                 mock.patch.object(c2b.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                self.assertEqual(c2b.main(["RUN_ALL", "--out", str(out_valid), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                sum1_bytes = (out_valid / "stage2b_summary.json").read_bytes()
                self.assertEqual(c2b.main(["RUN_ALL", "--out", str(out_valid), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual((out_valid / "stage2b_summary.json").read_bytes(), sum1_bytes)

                # R2-C01 counterexample: tamper endpoint AR/flat/touch & physics_result=True in stage2b_summary.json!
                bad_sum = json.loads(sum1_bytes.decode("utf-8"))
                bad_sum["physics_result"] = True
                bad_sum["stage3_go"] = True
                first_id = specs_fast[0]["arm_id"]
                bad_sum["arms"][first_id]["mean_grain_ar_final"] = 9.25
                bad_sum["arms"][first_id]["flat_pct_vs_init_discrete"] = 64.0
                bad_sum["arms"][first_id]["n_se_touch_final"] = 7
                (out_valid / "stage2b_summary.json").write_text(json.dumps(bad_sum, indent=2) + "\n", encoding="utf-8")
                self.assertEqual(c2b.main(["RUN_ALL", "--out", str(out_valid), "--workers", "1"]), 0)
                repaired = json.loads((out_valid / "stage2b_summary.json").read_text(encoding="utf-8"))
                self.assertIs(repaired["physics_result"], False)
                self.assertIs(repaired["stage3_go"], False)
                self.assertAlmostEqual(repaired["arms"][first_id]["mean_grain_ar_final"], 1.0, delta=0.05)
                self.assertEqual(repaired["arms"][first_id]["n_se_touch_final"], 2)

            # --- Case 2: RUN_ALL partial + corrupt arms & corrupt summary called TWICE ---
            out_mixed = Path(td) / "run_all_mixed"
            specs_m = [dict(sp, cells=6) for sp in c2b.build_stage2b_specs(out_mixed)]
            for sp in specs_m:
                _seed_valid_arm(out_mixed / sp["arm_id"], sp)
            for fn in ("receipt.json", "trace.csv", "final_state.npz"):
                (out_mixed / specs_m[0]["arm_id"] / fn).unlink()
            for fn in ("result.json", "trace.csv", "final_state.npz"):
                (out_mixed / specs_m[1]["arm_id"] / fn).unlink()
            (out_mixed / specs_m[2]["arm_id"] / "result.json").write_text("[]\n", encoding="utf-8")
            (out_mixed / specs_m[3]["arm_id"] / "final_state.npz").write_bytes(b"")
            (out_mixed / "stage2b_summary.json").write_text("[]\n", encoding="utf-8")

            solve_calls.clear()
            with mock.patch.object(c2b, "build_stage2b_specs", return_value=specs_m), \
                 mock.patch.object(c2b.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                self.assertEqual(c2b.main(["RUN_ALL", "--out", str(out_mixed), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [specs_m[i]["arm_id"] for i in range(4)])
                leftovers = [p.name for p in out_mixed.iterdir() if ".staging." in p.name or ".stale." in p.name]
                self.assertEqual(leftovers, [])
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_ALL", "--out", str(out_mixed), "--workers", "1"]), 0)
                self.assertEqual(solve_calls, [])

            # --- Case 3: RUN_S303_WIDE valid, tampered summary (R2-C01), partial, corrupt each called TWICE ---
            wide_dir = Path(td) / "wide"
            wide_arm = "CLUST7_S_SHEAR_MU00_S303_XSHIFT-30"
            solve_calls.clear()
            with mock.patch.object(c2b, "run_cluster_arm_seeded", side_effect=_fast_real_arm):
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
                wsum_path = wide_dir / f"{wide_arm}_summary.json"
                wsum1 = wsum_path.read_bytes()
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual(wsum_path.read_bytes(), wsum1)

                # R2-C01 counterexample on RUN_S303_WIDE: tamper AR=9.25 & physics_result=True!
                wbad = json.loads(wsum1.decode("utf-8"))
                wbad["mean_grain_ar_final"] = 9.25
                wbad["flat_pct_vs_init_discrete"] = 64.0
                wbad["n_se_touch_final"] = 7
                wbad["physics_result"] = True
                wsum_path.write_text(json.dumps(wbad, indent=2) + "\n", encoding="utf-8")
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])
                wrepaired = json.loads(wsum_path.read_text(encoding="utf-8"))
                worig = json.loads(wsum1.decode("utf-8"))
                self.assertEqual(wrepaired, worig)

                # Partial -> repair & repeat
                for fn in ("receipt.json", "trace.csv", "final_state.npz"):
                    (wide_dir / wide_arm / fn).unlink()
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [])

                # Corrupt -> repair & repeat
                (wide_dir / wide_arm / "receipt.json").write_text("[]\n", encoding="utf-8")
                (wide_dir / wide_arm / "final_state.npz").write_bytes(b"corrupt")
                wsum_path.write_text("[]\n", encoding="utf-8")
                solve_calls.clear()
                self.assertEqual(c2b.main(["RUN_S303_WIDE", "--out", str(wide_dir), "--x-shift-cells", "-30"]), 0)
                self.assertEqual(solve_calls, [wide_arm])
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

    def test_r3c_c02_c04_type_equality_and_pre_rename_recovery(self) -> None:
        """Round 3C counterexamples: R2-C02 rigid translation, 3B-C04 equal-sum phase split, 3C-C01a JSON types, 3C-C03a pre-rename recovery."""
        import hashlib
        import json

        eng = cl.load_engine(REPO)
        with tempfile.TemporaryDirectory(prefix="ct2b_r3c_") as td:
            tp = Path(td)
            # 1) R2-C02: rigid y+0.020 translation on legacy receipt (no final_state_sha256) preserves AR/d_minor
            #    but shifts n_se_touch_final and theta_cov_final_deg -> MUST REJECT!
            arm_dir = tp / "CLUST7_F_NORM_MU00_S202"
            c_norm = c2b._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=0.0, mu=0.0, seed=202, cells=12, x_shift_cells=0, engine=eng
            )
            self.assertEqual(c_norm["n_pinch"], 4616)
            self.assertEqual(c_norm["n_shear"], 0)
            self.assertEqual(c_norm["n_rel"], 3818)
            self.assertEqual(c_norm["planned_steps"], 8434)

            x0, se_ids, vol0 = cl.seed_cluster_disks(c_norm["se_centers0"], c_norm["r_se"], c_norm["grid"])
            ar_end, dmin_end = c2b._grain_minor_and_ar(x0, se_ids, vol0, c_norm["n_se_disks"], c_norm["d_se"])
            cl_ar_end = float(c2b.pilot.compute_shape_metrics(x0, vol0, c_norm["d_se"])["aspect_ratio"])
            cov_end, _ = c2b.pilot.compute_conformal_arc_deg(x0, c_norm["am_center"], c_norm["r_am"], c_norm["grid"])
            cutoff = c_norm["r_am"] + 1.5 / float(c_norm["grid"])
            nt_end = sum(
                1 for b in range(c_norm["n_se_disks"])
                if np.any(np.sqrt((x0[se_ids == b, 0] - c_norm["am_center"][0]) ** 2 + (x0[se_ids == b, 1] - c_norm["am_center"][1]) ** 2) <= cutoff)
            )
            self.assertGreater(nt_end, 0)
            self.assertGreater(cov_end, 10.0)

            def _build_trace(n_p: int, n_r: int, *, freeze_y_blade: bool = False) -> bytes:
                step_d = float(c_norm["v_blade"]) * float(c_norm["dt_expected"])
                y0 = float(c_norm["y_blade0"])
                lines = ["step,phase,y_blade,blade_x_disp_over_D"]
                lines.append(f"0,INITIAL,{y0:.12g},0")
                y = y0
                for s in range(1, n_p + 1):
                    if not freeze_y_blade:
                        y -= step_d
                    lines.append(f"{s},PINCH,{y:.12g},0")
                for s in range(n_p + 1, n_p + n_r + 1):
                    if not freeze_y_blade:
                        y += step_d
                    lines.append(f"{s},RELEASE,{y:.12g},0")
                return ("\n".join(lines) + "\n").encode("ascii")

            def _write_arm(d: Path, *, trace_bytes: bytes, se_x_arr: np.ndarray, pinch_travel: float, legacy: bool = True) -> None:
                d.mkdir(parents=True, exist_ok=True)
                (d / "trace.csv").write_bytes(trace_bytes)
                t_sha = hashlib.sha256(trace_bytes).hexdigest()
                npz_p = d / "final_state.npz"
                np.savez_compressed(
                    npz_p, se_x=se_x_arr, se_ids=se_ids, se_vol=vol0,
                    se_centers0=c_norm["se_centers0"], am_x=c_norm["am_center"], am_r=np.array([c_norm["r_am"]]),
                )
                res = {
                    "label": c2b.LABEL, "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                    "registration": c2b.REGISTRATION, "arm_id": "CLUST7_F_NORM_MU00_S202", "contact": "F",
                    "seed": 202, "mu": 0.0, "cells": 12, "grid": c_norm["grid"], "dt": c_norm["dt_expected"],
                    "pinch_frac": 0.40, "shear_over_d": 0.0,
                    "pinch_travel_actual": pinch_travel, "shear_travel_actual": 0.0,
                    "n_se_disks": c_norm["n_se_disks"], "n_se_points": c_norm["n_se_points"],
                    "status": "COMPLETE", "steps_done": 8434, "dup_steps": 0, "nonfinite_count": 0,
                    "cluster_ar_final": cl_ar_end, "mean_grain_ar_final": ar_end,
                    "mean_d_minor_final": round(dmin_end, 6), "theta_cov_final_deg": cov_end,
                    "n_se_touch_final": int(nt_end), "trace_sha256": t_sha,
                }
                rb = (json.dumps(res, indent=2) + "\n").encode("utf-8")
                (d / "result.json").write_bytes(rb)
                rcpt = {"trace_sha256": t_sha, "result_sha256": hashlib.sha256(rb).hexdigest(), "rows": 8435}
                if not legacy:
                    rcpt["arm_id"] = "CLUST7_F_NORM_MU00_S202"
                    rcpt["final_state_sha256"] = hashlib.sha256(npz_p.read_bytes()).hexdigest()
                (d / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")

            tr_valid = _build_trace(4616, 3818)
            _write_arm(arm_dir, trace_bytes=tr_valid, se_x_arr=x0, pinch_travel=c_norm["pinch_travel_actual"], legacy=True)
            self.assertIsNotNone(c2b._try_load_verified_arm(arm_dir, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # Shift se_x y += 0.020 (AR & d_minor unchanged, contact 2->0 & arc 30+ -> 0) -> MUST REJECT!
            x_shift = x0.copy()
            x_shift[:, 1] += 0.020
            _write_arm(arm_dir, trace_bytes=tr_valid, se_x_arr=x_shift, pinch_travel=c_norm["pinch_travel_actual"], legacy=True)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 2) 3B-C04: Equal total steps 8434 (4217 PINCH + 4217 RELEASE) -> MUST REJECT (even if pinch_travel forged)!
            tr_split = _build_trace(4217, 4217)
            _write_arm(arm_dir, trace_bytes=tr_split, se_x_arr=x0, pinch_travel=c_norm["pinch_travel_actual"], legacy=False)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "CLUST7_F_NORM_MU00_S202", contract=c_norm))
            # Also wrong pinch_travel with valid trace -> REJECT!
            _write_arm(arm_dir, trace_bytes=tr_valid, se_x_arr=x0, pinch_travel=0.066752, legacy=False)
            self.assertIsNone(c2b._try_load_verified_arm(arm_dir, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 3) 3C-C01a: Strict JSON type check rejects False->0 and 1->True in summary JSON!
            sp = tp / "sum.json"
            exp = {"physics_result": False, "n_se_touch_final": 1, "arms": {"A": {"n_se_touch_final": 0}}}
            sp.write_text(json.dumps(exp), encoding="utf-8")
            self.assertTrue(c2b._summary_matches_expected(sp, exp))
            sp.write_text(json.dumps({"physics_result": 0, "n_se_touch_final": 1, "arms": {"A": {"n_se_touch_final": 0}}}), encoding="utf-8")
            self.assertFalse(c2b._summary_matches_expected(sp, exp))
            sp.write_text(json.dumps({"physics_result": False, "n_se_touch_final": True, "arms": {"A": {"n_se_touch_final": False}}}), encoding="utf-8")
            self.assertFalse(c2b._summary_matches_expected(sp, exp))

            # 4) 3C-C03a: Crash right BEFORE first rename (corrupted dst exists + valid .staging exists) -> recovers staging cleanly!
            dst_corrupt = tp / "CLUST7_F_NORM_MU00_S202_REC"
            dst_corrupt.mkdir()
            (dst_corrupt / "result.json").write_text("corrupt", encoding="utf-8")
            stg_ok = tp / ".CLUST7_F_NORM_MU00_S202_REC.staging.12345"
            _write_arm(stg_ok, trace_bytes=tr_valid, se_x_arr=x0, pinch_travel=c_norm["pinch_travel_actual"], legacy=False)
            # Fix arm_id inside staged arm to match dst_corrupt name
            res_s = json.loads((stg_ok / "result.json").read_text(encoding="utf-8"))
            res_s["arm_id"] = "CLUST7_F_NORM_MU00_S202_REC"
            rb_s = (json.dumps(res_s, indent=2) + "\n").encode("utf-8")
            (stg_ok / "result.json").write_bytes(rb_s)
            rc_s = json.loads((stg_ok / "receipt.json").read_text(encoding="utf-8"))
            rc_s["arm_id"] = "CLUST7_F_NORM_MU00_S202_REC"
            rc_s["result_sha256"] = hashlib.sha256(rb_s).hexdigest()
            (stg_ok / "receipt.json").write_text(json.dumps(rc_s, indent=2) + "\n", encoding="utf-8")

            c2b._recover_interrupted_publish(dst_corrupt, "CLUST7_F_NORM_MU00_S202_REC", contract=c_norm)
            self.assertFalse(stg_ok.exists())
            self.assertIsNotNone(c2b._try_load_verified_arm(dst_corrupt, "CLUST7_F_NORM_MU00_S202_REC", contract=c_norm))

    def test_r3d_missing_fields_domain_exit_shift_and_frozen_blade_travel(self) -> None:
        """Round 3D R2-C02 & 3B-C04 counterexamples: missing endpoint/travel fields, frozen y_blade, and DOMAIN_EXIT NPZ x-shift."""
        import hashlib
        import json

        eng = cl.load_engine(REPO)
        with tempfile.TemporaryDirectory(prefix="ct2b_r3d_") as td:
            tp = Path(td)
            c_norm = c2b._expected_arm_contract(
                contact="F", pinch_frac=0.40, shear_over_d=0.0, mu=0.0, seed=202, cells=12, x_shift_cells=0, engine=eng
            )
            x0, se_ids, vol0 = cl.seed_cluster_disks(c_norm["se_centers0"], c_norm["r_se"], c_norm["grid"])
            ar_end, dmin_end = c2b._grain_minor_and_ar(x0, se_ids, vol0, c_norm["n_se_disks"], c_norm["d_se"])
            cl_ar_end = float(c2b.pilot.compute_shape_metrics(x0, vol0, c_norm["d_se"])["aspect_ratio"])
            cov_end, _ = c2b.pilot.compute_conformal_arc_deg(x0, c_norm["am_center"], c_norm["r_am"], c_norm["grid"])
            cutoff = c_norm["r_am"] + 1.5 / float(c_norm["grid"])
            nt_end = sum(
                1 for b in range(c_norm["n_se_disks"])
                if np.any(np.sqrt((x0[se_ids == b, 0] - c_norm["am_center"][0]) ** 2 + (x0[se_ids == b, 1] - c_norm["am_center"][1]) ** 2) <= cutoff)
            )
            step_d = float(c_norm["v_blade"]) * float(c_norm["dt_expected"])
            y0 = float(c_norm["y_blade0"])

            def _make_tr(n_p: int, n_r: int, *, freeze_y: bool = False) -> bytes:
                lines = ["step,phase,y_blade,blade_x_disp_over_D", f"0,INITIAL,{y0:.12g},0"]
                y = y0
                for s in range(1, n_p + 1):
                    if not freeze_y:
                        y -= step_d
                    lines.append(f"{s},PINCH,{y:.12g},0")
                for s in range(n_p + 1, n_p + n_r + 1):
                    if not freeze_y:
                        y += step_d
                    lines.append(f"{s},RELEASE,{y:.12g},0")
                return ("\n".join(lines) + "\n").encode("ascii")

            def _write_custom(
                d: Path,
                contract: dict,
                *,
                arm_id: str,
                trace_bytes: bytes,
                se_x_arr: np.ndarray,
                status: str = "COMPLETE",
                steps_done: int = 8434,
                domain_exit: dict | None = None,
                drop_keys: tuple[str, ...] = (),
                legacy: bool = True,
            ) -> None:
                d.mkdir(parents=True, exist_ok=True)
                (d / "trace.csv").write_bytes(trace_bytes)
                t_sha = hashlib.sha256(trace_bytes).hexdigest()
                npz_p = d / "final_state.npz"
                x_s, ids_s, v_s = cl.seed_cluster_disks(contract["se_centers0"], contract["r_se"], contract["grid"])
                np.savez_compressed(
                    npz_p, se_x=se_x_arr, se_ids=ids_s, se_vol=v_s,
                    se_centers0=contract["se_centers0"], am_x=contract["am_center"], am_r=np.array([contract["r_am"]]),
                )
                ar_v, dmin_v = c2b._grain_minor_and_ar(se_x_arr, ids_s, v_s, contract["n_se_disks"], contract["d_se"])
                cl_v = float(c2b.pilot.compute_shape_metrics(se_x_arr, v_s, contract["d_se"])["aspect_ratio"])
                cov_v, _ = c2b.pilot.compute_conformal_arc_deg(se_x_arr, contract["am_center"], contract["r_am"], contract["grid"])
                cf = contract["r_am"] + 1.5 / float(contract["grid"])
                nt_v = sum(
                    1 for b in range(contract["n_se_disks"])
                    if np.any(np.sqrt((se_x_arr[ids_s == b, 0] - contract["am_center"][0]) ** 2 + (se_x_arr[ids_s == b, 1] - contract["am_center"][1]) ** 2) <= cf)
                )
                res = {
                    "label": c2b.LABEL, "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                    "registration": c2b.REGISTRATION, "arm_id": arm_id, "contact": contract["contact"],
                    "seed": contract["seed"], "mu": contract["mu"], "cells": contract["cells"],
                    "grid": contract["grid"], "dt": contract["dt_expected"],
                    "pinch_frac": contract["pinch_frac"], "shear_over_d": contract["shear_over_d"],
                    "pinch_travel_actual": contract["pinch_travel_actual"],
                    "shear_travel_actual": contract["shear_travel_actual"],
                    "n_se_disks": contract["n_se_disks"], "n_se_points": contract["n_se_points"],
                    "status": status, "domain_exit": domain_exit, "steps_done": steps_done,
                    "dup_steps": 0, "nonfinite_count": 0,
                    "cluster_ar_final": cl_v, "mean_grain_ar_final": ar_v,
                    "mean_d_minor_final": round(dmin_v, 6), "theta_cov_final_deg": cov_v,
                    "n_se_touch_final": int(nt_v), "trace_sha256": t_sha,
                }
                for dk in drop_keys:
                    res.pop(dk, None)
                rb = (json.dumps(res, indent=2) + "\n").encode("utf-8")
                (d / "result.json").write_bytes(rb)
                rcpt = {"trace_sha256": t_sha, "result_sha256": hashlib.sha256(rb).hexdigest(), "rows": steps_done + 1}
                if not legacy:
                    rcpt["arm_id"] = arm_id
                    rcpt["final_state_sha256"] = hashlib.sha256(npz_p.read_bytes()).hexdigest()
                (d / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")

            tr_ok = _make_tr(4616, 3818, freeze_y=False)
            d_ok = tp / "ok"
            _write_custom(d_ok, c_norm, arm_id="CLUST7_F_NORM_MU00_S202", trace_bytes=tr_ok, se_x_arr=x0, legacy=True)
            self.assertIsNotNone(c2b._try_load_verified_arm(d_ok, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 1) R2-C02: Deleting n_se_touch_final and/or theta_cov_final_deg (even with recomputed result_sha256) MUST REJECT!
            for drop in (("n_se_touch_final",), ("theta_cov_final_deg",), ("n_se_touch_final", "theta_cov_final_deg")):
                dm = tp / ("drop_" + "_".join(drop))
                _write_custom(dm, c_norm, arm_id="CLUST7_F_NORM_MU00_S202", trace_bytes=tr_ok, se_x_arr=x0, drop_keys=drop, legacy=False)
                self.assertIsNone(c2b._try_load_verified_arm(dm, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 2) 3B-C04: Deleting pinch_travel_actual and/or shear_travel_actual MUST REJECT!
            for drop in (("pinch_travel_actual",), ("shear_travel_actual",), ("pinch_travel_actual", "shear_travel_actual")):
                dm = tp / ("drop_trv_" + "_".join(drop))
                _write_custom(dm, c_norm, arm_id="CLUST7_F_NORM_MU00_S202", trace_bytes=tr_ok, se_x_arr=x0, drop_keys=drop, legacy=False)
                self.assertIsNone(c2b._try_load_verified_arm(dm, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 3) 3B-C04: Frozen y_blade in trace.csv (0 actual displacement vs 0.073068 in result.json) MUST REJECT!
            tr_frozen = _make_tr(4616, 3818, freeze_y=True)
            d_frz = tp / "frozen_blade"
            _write_custom(d_frz, c_norm, arm_id="CLUST7_F_NORM_MU00_S202", trace_bytes=tr_frozen, se_x_arr=x0, legacy=False)
            self.assertIsNone(c2b._try_load_verified_arm(d_frz, "CLUST7_F_NORM_MU00_S202", contract=c_norm))

            # 4) R2-C02: Legacy DOMAIN_EXIT_RELEASE arm where ONLY NPZ is shifted x -= 0.150 back inside supported grid
            #    (preserving 0 contact / 0 arc / AR!) MUST REJECT!
            c_s303 = c2b._expected_arm_contract(
                contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=303, cells=12, x_shift_cells=0, engine=eng
            )
            xs0, _, _ = cl.seed_cluster_disks(c_s303["se_centers0"], c_s303["r_se"], c_s303["grid"])
            # Shift cluster right so max_x = 0.997516 (violates base+2 <= 200 stencil support!) and no contact with AM
            x_exit = xs0.copy()
            x_exit[:, 0] += (0.997516 - float(x_exit[:, 0].max()))
            # Build exact prefix trace up to step 12,090 (PINCH + SHEAR + partial RELEASE)
            sd_s = float(c_s303["v_blade"]) * float(c_s303["dt_expected"])
            y_s0 = float(c_s303["y_blade0"])
            d_se = float(c_s303["d_se"])
            n_p, n_sh = int(c_s303["n_pinch"]), int(c_s303["n_shear"])
            n_r_part = 12090 - n_p - n_sh
            tr_lines = ["step,phase,y_blade,blade_x_disp_over_D", f"0,INITIAL,{y_s0:.12g},0"]
            y_c, x_c = y_s0, 0.0
            for k in range(1, n_p + 1):
                y_c -= sd_s
                tr_lines.append(f"{k},PINCH,{y_c:.12g},0")
            for k in range(n_p + 1, n_p + n_sh + 1):
                x_c += sd_s
                tr_lines.append(f"{k},SHEAR,{y_c:.12g},{x_c / d_se:.12g}")
            for k in range(n_p + n_sh + 1, 12091):
                y_c += sd_s
                tr_lines.append(f"{k},RELEASE,{y_c:.12g},{x_c / d_se:.12g}")
            tr_s303 = ("\n".join(tr_lines) + "\n").encode("ascii")
            de_info = {
                "exit_phase": "RELEASE",
                "exit_step": 12091,
                "exit_reason": "material point left supported grid",
                "x_bounds": [round(float(x_exit[:, 0].min()), 6), round(float(x_exit[:, 0].max()), 6)],
                "y_bounds": [round(float(x_exit[:, 1].min()), 6), round(float(x_exit[:, 1].max()), 6)],
            }
            d_ex = tp / "s303_exit"
            _write_custom(
                d_ex, c_s303, arm_id="CLUST7_S_SHEAR_MU00_S303", trace_bytes=tr_s303,
                se_x_arr=x_exit, status="DOMAIN_EXIT_RELEASE", steps_done=12090, domain_exit=de_info, legacy=True,
            )
            self.assertIsNotNone(c2b._try_load_verified_arm(d_ex, "CLUST7_S_SHEAR_MU00_S303", contract=c_s303))

            # Now shift ONLY final_state.npz se_x by x -= 0.150 (max_x = 0.847516, inside grid; AR/contact=0/arc=0 unchanged!) -> MUST REJECT!
            x_in = x_exit.copy()
            x_in[:, 0] -= 0.150
            _, ids_303, vol_303 = cl.seed_cluster_disks(c_s303["se_centers0"], c_s303["r_se"], c_s303["grid"])
            np.savez_compressed(
                d_ex / "final_state.npz", se_x=x_in, se_ids=ids_303, se_vol=vol_303,
                se_centers0=c_s303["se_centers0"], am_x=c_s303["am_center"], am_r=np.array([c_s303["r_am"]]),
            )
            self.assertIsNone(c2b._try_load_verified_arm(d_ex, "CLUST7_S_SHEAR_MU00_S303", contract=c_s303))

    def test_r3e_c01_per_row_blade_xy_trajectory_rejects_single_step_and_midphase_tamper(self) -> None:
        """Round 3E 3B-C04 (3E-C01): reject single-row x reset in RELEASE, y shift in SHEAR/RELEASE, and peak-load y tamper."""
        import hashlib
        import json

        eng = cl.load_engine(REPO)
        c_wide = c2b._expected_arm_contract(
            contact="S", pinch_frac=0.40, shear_over_d=1.20, mu=0.0, seed=303, cells=12, x_shift_cells=-30, engine=eng
        )
        sd = float(c_wide["v_blade"]) * float(c_wide["dt_expected"])
        y0 = float(c_wide["y_blade0"])
        d_se = float(c_wide["d_se"])
        n_p, n_sh, n_r = int(c_wide["n_pinch"]), int(c_wide["n_shear"]), int(c_wide["n_rel"])
        tot_steps = n_p + n_sh + n_r
        xw0, ids_w, vol_w = cl.seed_cluster_disks(c_wide["se_centers0"], c_wide["r_se"], c_wide["grid"])
        ar_w, dmin_w = c2b._grain_minor_and_ar(xw0, ids_w, vol_w, c_wide["n_se_disks"], c_wide["d_se"])
        cl_w = float(c2b.pilot.compute_shape_metrics(xw0, vol_w, c_wide["d_se"])["aspect_ratio"])
        cov_w, _ = c2b.pilot.compute_conformal_arc_deg(xw0, c_wide["am_center"], c_wide["r_am"], c_wide["grid"])
        cf = c_wide["r_am"] + 1.5 / float(c_wide["grid"])
        nt_w = sum(
            1 for b in range(c_wide["n_se_disks"])
            if np.any(np.sqrt((xw0[ids_w == b, 0] - c_wide["am_center"][0]) ** 2 + (xw0[ids_w == b, 1] - c_wide["am_center"][1]) ** 2) <= cf)
        )

        def _build_wide_trace(*, reset_last_x: bool = False, shift_shear_rel_y: float = 0.0, reset_pinch_mid_y: bool = False) -> bytes:
            lines = ["step,phase,y_blade,blade_x_disp_over_D", f"0,INITIAL,{y0:.12g},0"]
            yc, xc = y0, 0.0
            for k in range(1, n_p + 1):
                yc -= sd
                y_out = y0 if (reset_pinch_mid_y and k == min(1691, n_p)) else yc
                lines.append(f"{k},PINCH,{y_out:.12g},0")
            for k in range(n_p + 1, n_p + n_sh + 1):
                xc += sd
                lines.append(f"{k},SHEAR,{yc + shift_shear_rel_y:.12g},{xc / d_se:.12g}")
            for k in range(n_p + n_sh + 1, tot_steps + 1):
                yc += sd
                x_out = 0.0 if (reset_last_x and k == tot_steps) else (xc / d_se)
                lines.append(f"{k},RELEASE,{yc + shift_shear_rel_y:.12g},{x_out:.12g}")
            return ("\n".join(lines) + "\n").encode("ascii")

        def _write_wide(dst: Path, trace_bytes: bytes) -> None:
            dst.mkdir(parents=True, exist_ok=True)
            (dst / "trace.csv").write_bytes(trace_bytes)
            t_sha = hashlib.sha256(trace_bytes).hexdigest()
            npz_p = dst / "final_state.npz"
            np.savez_compressed(
                npz_p, se_x=xw0, se_ids=ids_w, se_vol=vol_w,
                se_centers0=c_wide["se_centers0"], am_x=c_wide["am_center"], am_r=np.array([c_wide["r_am"]]),
            )
            res = {
                "label": c2b.LABEL, "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                "registration": c2b.REGISTRATION, "arm_id": "CLUST7_S_SHEAR_MU00_S303_WIDE",
                "contact": "S", "seed": 303, "mu": 0.0, "cells": 12, "grid": c_wide["grid"], "dt": c_wide["dt_expected"],
                "pinch_frac": 0.40, "shear_over_d": 1.20,
                "pinch_travel_actual": c_wide["pinch_travel_actual"],
                "shear_travel_actual": c_wide["shear_travel_actual"],
                "n_se_disks": c_wide["n_se_disks"], "n_se_points": c_wide["n_se_points"],
                "status": "COMPLETE", "domain_exit": None, "steps_done": tot_steps,
                "dup_steps": 0, "nonfinite_count": 0,
                "cluster_ar_final": cl_w, "mean_grain_ar_final": ar_w, "mean_d_minor_final": round(dmin_w, 6),
                "theta_cov_final_deg": cov_w, "n_se_touch_final": int(nt_w), "trace_sha256": t_sha,
            }
            rb = (json.dumps(res, indent=2) + "\n").encode("utf-8")
            (dst / "result.json").write_bytes(rb)
            rcpt = {
                "arm_id": res["arm_id"], "trace_sha256": t_sha,
                "result_sha256": hashlib.sha256(rb).hexdigest(),
                "final_state_sha256": hashlib.sha256(npz_p.read_bytes()).hexdigest(),
                "rows": tot_steps + 1,
            }
            (dst / "receipt.json").write_text(json.dumps(rcpt, indent=2) + "\n", encoding="utf-8")

        with tempfile.TemporaryDirectory(prefix="r3e_c_") as td:
            tp = Path(td)
            # Positive control: exact trajectory passes!
            d_ok = tp / "wide_ok"
            _write_wide(d_ok, _build_wide_trace())
            self.assertIsNotNone(c2b._try_load_verified_arm(d_ok, "CLUST7_S_SHEAR_MU00_S303_WIDE", contract=c_wide))

            # Codex 3E-C01 counterexamples 1, 2, 3 -> ALL MUST REJECT!
            for tag, kw in (
                ("last_step_x_reset_to_0", {"reset_last_x": True}),
                ("shear_release_y_shifted_m002", {"shift_shear_rel_y": -0.020}),
                ("peak_load_step1691_y_reset", {"reset_pinch_mid_y": True}),
            ):
                d_bad = tp / tag
                _write_wide(d_bad, _build_wide_trace(**kw))
                self.assertIsNone(
                    c2b._try_load_verified_arm(d_bad, "CLUST7_S_SHEAR_MU00_S303_WIDE", contract=c_wide),
                    f"Should reject 3E-C01 counterexample {tag}",
                )

            # Codex 3F-C01: Duplicate CSV header columns (e.g. second y_blade differing at step 1691, duplicate step/phase/x/extra, or ragged row) MUST REJECT!
            base_lines = _build_wide_trace().decode("ascii").splitlines()
            # 1) Exact 3F-C01 counterexample: duplicate y_blade column where 2nd y_blade diverges by +0.02677 at peak step 1691
            dup_y_lines = [base_lines[0] + ",y_blade"]
            for idx_r, ln in enumerate(base_lines[1:]):
                y_orig = float(ln.split(",")[2])
                y_dup = (y_orig + 0.0267674234) if idx_r == 1691 else y_orig
                dup_y_lines.append(f"{ln},{y_dup:.12g}")
            d_dupy = tp / "dup_y_blade"
            _write_wide(d_dupy, ("\n".join(dup_y_lines) + "\n").encode("ascii"))
            self.assertIsNone(c2b._try_load_verified_arm(d_dupy, "CLUST7_S_SHEAR_MU00_S303_WIDE", contract=c_wide))

            # 2) Duplicate blade_x_disp_over_D, stripped whitespace alias (" y_blade"), duplicate non-required col, and ragged row
            for tag, hdr_sfx, row_sfx in (
                ("dup_x_col", ",blade_x_disp_over_D", ",0"),
                ("dup_y_space", ", y_blade", ",0"),
                ("dup_extra_col", ",extra,extra", ",0,0"),
                ("ragged_row", "", ",0"),
            ):
                bad_lines = [base_lines[0] + hdr_sfx]
                for idx_r, ln in enumerate(base_lines[1:]):
                    bad_lines.append(ln + (row_sfx if (tag != "ragged_row" or idx_r == 10) else ""))
                d_b = tp / tag
                _write_wide(d_b, ("\n".join(bad_lines) + "\n").encode("ascii"))
                self.assertIsNone(
                    c2b._try_load_verified_arm(d_b, "CLUST7_S_SHEAR_MU00_S303_WIDE", contract=c_wide),
                    f"Should reject 3F-C01 case {tag}",
                )


if __name__ == "__main__":
    unittest.main()
