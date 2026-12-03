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
                "mean_grain_ar_final": ar_end,
                "mean_d_minor_final": round(dmin_end, 6),
                "flat_pct_vs_init_discrete": 0.0,
                "theta_cov_at_max_load_deg": 20.0,
                "theta_cov_final_deg": 18.0,
                "n_se_touch_final": 0,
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
                "theta_cov_at_max_load_deg": 20.0,
                "theta_cov_final_deg": 18.0,
                "n_se_touch_final": 0,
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
                self.assertEqual(repaired["arms"][first_id]["n_se_touch_final"], 0)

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


if __name__ == "__main__":
    unittest.main()
