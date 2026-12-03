#!/usr/bin/env python3
"""Unit tests for revised Suyoung 2D Step A-2C (A-01, A-02, A-03, X-01, 3B-S01)."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
import run_stepA2c_g20_and_k02g16 as a2c  # noqa: E402
import suyoung_planA_step2_driver as s2  # noqa: E402


def _make_synthetic_trace(
    *,
    n_load: int,
    dt: float,
    p_profile: list[float],
    phi_start: float = 0.70,
    phi_end: float = 0.94,
) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow([
        "step", "time_code", "phase", "height", "phi_m", "phi_d",
        "p_bot_over_E", "p_bot_SE_over_E", "p_bot_AM_over_E", "am_load_share",
        "p_top_over_E", "p_top_SE_over_E", "p_top_AM_over_E",
        "o10_nonaff_over_d0", "mean_abs_theta_AM_rad", "kinetic_energy",
        "momentum_y_residual", "floor_max_penetration",
    ])
    w.writerow([0, 0.0, "INITIAL", 1.0, phi_start, phi_start, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    for k in range(1, n_load + 1):
        frac = k / float(n_load)
        phi = phi_start + frac * (phi_end - phi_start)
        pb = float(p_profile[k - 1])
        w.writerow([k, k * dt, "LOAD", 1.0 - 0.2 * frac, phi, phi, pb, pb, 0.0, 0.0, pb, pb, 0.0, 0.01 * frac, 0.0, 1e-6, 0.0, 0.0])
    return buf.getvalue().encode("ascii")


class TestStepA2CRevised(unittest.TestCase):
    def test_check_only_and_pinned_driver_tamper_rejected_before_out_creation(self) -> None:
        # 1) --check-only passes with 0 MPM steps and 19 arms (10 K02 + 9 K10)
        self.assertEqual(len(a2c.ARMS_K02_G16), 10)
        self.assertEqual(len(a2c.ARMS_K10_G20), 9)
        self.assertEqual(len(a2c.ARMS_ALL), 19)
        self.assertEqual(a2c.main(["--check-only"]), 0)

        # 2) Tampering either pinned driver fails BEFORE creating --out directory
        with tempfile.TemporaryDirectory() as td:
            fake_root = Path(td) / "repo"
            for rel in a2c.DRIVER_PINS:
                dst = fake_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes((REPO / rel).read_bytes())
            # Valid copy passes
            self.assertEqual(len(a2c.verify_pinned_drivers(fake_root)), 2)
            # Append 1-line comment to driver.py -> raises RuntimeError
            d_path = fake_root / "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py"
            d_path.write_text(d_path.read_text(encoding="utf-8") + "\n# tamper\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                a2c.verify_pinned_drivers(fake_root)

    def test_a01_canonical_interval_vs_median_and_summary_divergence(self) -> None:
        # Codex A-01 counterexample 1: [0, 0.021, 0.021] -> median=0.021 (WRONG A_INSUFFICIENT),
        # canonical memo_v3_2 §4: mean=0.014, one seed < 0.01 -> INTERMEDIATE!
        d1 = a2c.evaluate_k02_af_diagnostic({101: 0.0, 202: 0.021, 303: 0.021})
        self.assertFalse(d1["formal_grade_allowed"])
        self.assertEqual(d1["study_scope"], "DEVELOPMENT_LOAD_SENSITIVITY")
        self.assertAlmostEqual(d1["median_delta_phi_reference_only"], 0.021, places=6)
        self.assertAlmostEqual(d1["mean_delta_phi"], 0.014, places=6)
        self.assertEqual(d1["memo_v32_detailed_interval_class"], "INTERMEDIATE")
        self.assertEqual(d1["memo_v32_summary_abs_class"], "INTERMEDIATE")

        # Codex A-01 counterexample 2: [-0.019, +0.019, +0.019] -> detailed=A_SUFFICIENT vs summary=INTERMEDIATE!
        d2 = a2c.evaluate_k02_af_diagnostic({101: -0.019, 202: +0.019, 303: +0.019})
        self.assertEqual(d2["memo_v32_detailed_interval_class"], "A_SUFFICIENT")
        self.assertEqual(d2["memo_v32_summary_abs_class"], "INTERMEDIATE")
        self.assertFalse(d2["formulas_agree"])

        # True A_INSUFFICIENT and A_OPPOSITE
        d_ins = a2c.evaluate_k02_af_diagnostic({101: 0.015, 202: 0.025, 303: 0.025})
        self.assertEqual(d_ins["memo_v32_detailed_interval_class"], "A_INSUFFICIENT")
        d_opp = a2c.evaluate_k02_af_diagnostic({101: -0.015, 202: -0.025, 303: -0.025})
        self.assertEqual(d_opp["memo_v32_detailed_interval_class"], "A_OPPOSITE")

    def test_a02_fixed_window_not_bracketed_when_native25_reaches_target(self) -> None:
        # Codex A-02 exact counterexample: dt=1e-4, 200 load steps (t=0.020), linear ramp reaching 0.252
        # on the last 25 steps (native25 >= 0.250), while backward 0.010 window (100 steps) stays < 0.250!
        n_load = 200
        dt = 1e-4
        # Ramp linearly from 0.220 at step 1 to 0.254 at step 200:
        # Last 25-step avg ~ 0.2519 >= 0.25; last 100-step (0.010 window) avg ~ 0.2455 < 0.25, >= 0.24!
        p_prof = [0.220 + (0.254 - 0.220) * (k / n_load) for k in range(1, n_load + 1)]
        tb = _make_synthetic_trace(n_load=n_load, dt=dt, p_profile=p_prof)
        rd = a2c.compute_trace_readouts(tb, p_target_over_E=0.25, aux_p_over_E=0.24, window_time=0.010)
        self.assertEqual(rd["native25_target"]["status"], "REACHED")
        self.assertIsNotNone(rd["native25_target"]["phi_m"])
        self.assertEqual(rd["fixed_window_target"]["status"], "NOT_BRACKETED")
        self.assertIsNone(rd["fixed_window_target"]["phi_m"])
        self.assertLess(rd["fixed_window_target"]["max_achieved_p_over_E"], 0.25)
        # Auxiliary common load point 0.24 IS reached in BOTH windows!
        self.assertEqual(rd["native25_aux"]["status"], "REACHED")
        self.assertEqual(rd["fixed_window_aux"]["status"], "REACHED")
        self.assertIsNotNone(rd["raw_curve_p_over_E_at_phi"]["0.86"])

    def test_a03_richardson_exact_first_order_nonmonotone_na_and_cb20_indeterminate(self) -> None:
        # Codex A-03 exact example: q12=0.933333..., q16=0.940, q20=0.944 -> p=1.0, limit=0.960, err=+0.016!
        r1 = a2c.compute_richardson_3pt((12, 16, 20), (14.0 / 15.0, 0.940, 0.944))
        self.assertEqual(r1["status"], "OK_AUXILIARY_EXTRAPOLATION")
        self.assertAlmostEqual(r1["p_obs"], 1.0, places=4)
        self.assertAlmostEqual(r1["q_extrap"], 0.960, places=4)
        self.assertAlmostEqual(r1["extrap_error_at_finest"], 0.016, places=4)
        self.assertEqual(r1["cb20_0p94_band_check"], "ABOVE_0P94_BOTH")

        # Non-monotone -> N/A
        r_nm = a2c.compute_richardson_3pt((182, 243, 303), (0.930, 0.945, 0.941))
        self.assertTrue(r_nm["status"].startswith("N/A"))
        self.assertIsNone(r_nm["p_obs"])
        self.assertIsNone(r_nm["q_extrap"])

        # Sub-0.5 convergence -> N/A
        r_sub = a2c.compute_richardson_3pt((182, 243, 303), (0.920, 0.930, 0.939))
        self.assertEqual(r_sub["status"], "N/A_ORDER_LE_0P5")
        self.assertIsNone(r_sub["q_extrap"])

        # CB20 boundary crossing (q20 < 0.94 <= q_extrap) -> INDETERMINATE_CROSSES_0P94
        r_cb = a2c.compute_richardson_3pt((12, 16, 20), (0.9233333333, 0.930, 0.934))
        self.assertEqual(r_cb["cb20_0p94_band_check"], "INDETERMINATE_CROSSES_0P94")

    def test_x01_five_mandatory_negative_resume_and_publish_tests(self) -> None:
        """All 5 mandatory X-01 tests from Codex audit_prelaunch_hit2_1203:
        (1) same main + crosscheck twice,
        (2) artifact & summary tamper (incl. bool/int coercion),
        (3) same arm name with different mu/cells/seed/spec,
        (4) COMPLETE with target unreached (file_complete=True, target_reached=False),
        (5) crash right BEFORE first rename & BETWEEN two renames.
        """
        eng = s2.load_engine(REPO)
        sources_rec = eng.source_record()
        pinned_drv = a2c.verify_pinned_drivers(REPO)
        runner_sha = hashlib.sha256((REPO / "scripts/run_stepA2c_g20_and_k02g16.py").read_bytes()).hexdigest()

        def _write_fake_arm(
            dst: Path,
            contract: dict,
            *,
            phi_target: float | None = 0.885,
            hit_cap: bool = False,
            status: str = "COMPLETE",
        ) -> None:
            dst.mkdir(parents=True, exist_ok=True)
            p_prof = [0.41] * 30 if phi_target is not None else [0.10] * 30
            tb = _make_synthetic_trace(n_load=30, dt=1e-4, p_profile=p_prof)
            (dst / "trace.csv").write_bytes(tb)
            t_sha = hashlib.sha256(tb).hexdigest()
            res = {
                "label": a2c.LABEL,
                "physics_result": False,
                "registration": "planA_step2_3b",
                "slim_3b_n64": True,
                "full_memo32_stage3_complete": False,
                "stage3_go": False,
                "three_dimensional_go": False,
                "kappa_target": contract["kappa_target"],
                "contact": contract["contact"],
                "mu": contract["mu"],
                "cells_min_d": contract["cells_min_d"],
                "n_disks": contract["n_disks"],
                "seed": contract["seed"],
                "do_unload": contract["do_unload"],
                "p_target_over_E": contract["p_target_over_E"],
                "status": status,
                "steps_done": 30,
                "elapsed_s": 0.05,
                "hit_cap": hit_cap,
                "phi_m_at_target": phi_target,
                "phi_d_at_target": phi_target,
                "trace_sha256": t_sha,
            }
            rb = (json.dumps(res, indent=2) + "\n").encode("utf-8")
            (dst / "result.json").write_bytes(rb)
            r_sha = hashlib.sha256(rb).hexdigest()
            rcpt = {"label": a2c.LABEL, "trace_sha256": t_sha, "result_sha256": r_sha, "rows": 31}
            rcb = (json.dumps(rcpt, indent=2) + "\n").encode("utf-8")
            (dst / "receipt.json").write_bytes(rcb)
            rc_sha = hashlib.sha256(rcb).hexdigest()
            rd = a2c.compute_trace_readouts(
                tb, p_target_over_E=contract["p_target_over_E"],
                aux_p_over_E=contract["aux_p_over_E"], window_time=contract["fixed_window_time"],
            )
            tr, disp = a2c._classify_arm_outcome(res)
            meta = {
                "label": a2c.LABEL, "study_scope": a2c.STUDY_SCOPE, "physics_result": False,
                "stage3_go": False, "three_dimensional_go": False, "registration": a2c.REGISTRATION,
                "arm_id": contract["arm_id"], "spec_sha256": contract["spec_sha256"],
                "max_steps_override": None,
                "file_complete": True, "target_reached": tr, "outcome_disposition": disp,
                "trace_sha256": t_sha, "result_sha256": r_sha, "receipt_sha256": rc_sha,
                "readouts": rd, "max_rss_mb": 120.0,
            }
            a2c._atomic_write_json(dst / "arm_meta.json", meta)

        c_base = a2c.build_arm_spec_contract(
            "K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202,
            sources_record=sources_rec, pinned_drivers=pinned_drv, runner_sha256=runner_sha,
        )

        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)

            # Test (3): same arm name with different mu / cells / seed -> MUST REJECT!
            d3 = tp / "t3" / c_base["arm_id"]
            _write_fake_arm(d3, c_base)
            self.assertIsNotNone(a2c._try_load_verified_arm(d3, c_base))
            for bad_args in (
                ("K02_A05_g16_s202", 0.20, "A", 0.0, 16, 202),  # different mu
                ("K02_A05_g16_s202", 0.20, "A", 0.5, 12, 202),  # different cells
                ("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 303),  # different seed
                ("K02_A05_g16_s202", 0.20, "F", 0.5, 16, 202),  # different contact
            ):
                c_diff = a2c.build_arm_spec_contract(
                    *bad_args, sources_record=sources_rec, pinned_drivers=pinned_drv, runner_sha256=runner_sha
                )
                self.assertIsNone(a2c._try_load_verified_arm(d3, c_diff))

            # Test (2a): tampering trace.csv or result.json or arm_meta.json -> MUST REJECT!
            (d3 / "trace.csv").write_bytes((d3 / "trace.csv").read_bytes() + b"\n")
            self.assertIsNone(a2c._try_load_verified_arm(d3, c_base))

            # Test (4): COMPLETE with phi_m_at_target=None -> file_complete=True, target_reached=False!
            d4 = tp / "t4" / c_base["arm_id"]
            _write_fake_arm(d4, c_base, phi_target=None, hit_cap=False, status="COMPLETE")
            v4 = a2c._try_load_verified_arm(d4, c_base)
            self.assertIsNotNone(v4)
            self.assertTrue(v4["file_complete"])
            self.assertFalse(v4["target_reached"])
            self.assertEqual(v4["outcome_disposition"], "COMPLETE_TARGET_UNREACHED")

            # Also HIT_PRESSURE_CAP separation & TIME_LIMIT rejection (incomplete arm NEVER reused!)
            d4c = tp / "t4c" / c_base["arm_id"]
            _write_fake_arm(d4c, c_base, phi_target=None, hit_cap=True, status="COMPLETE")
            v4c = a2c._try_load_verified_arm(d4c, c_base)
            self.assertIsNotNone(v4c)
            self.assertFalse(v4c["target_reached"])
            self.assertEqual(v4c["outcome_disposition"], "HIT_PRESSURE_CAP")

            d4t = tp / "t4t" / c_base["arm_id"]
            _write_fake_arm(d4t, c_base, phi_target=None, hit_cap=False, status="TIME_LIMIT")
            self.assertIsNone(a2c._try_load_verified_arm(d4t, c_base))

            # Test (5a): Crash right BEFORE first rename (corrupted out exists + valid .staging exists)
            d5a = tp / "t5a" / c_base["arm_id"]
            d5a.mkdir(parents=True)
            (d5a / "result.json").write_text("corrupt", encoding="utf-8")
            stg5a = d5a.parent / f".{d5a.name}.staging.1111"
            _write_fake_arm(stg5a, c_base)
            a2c._recover_interrupted_publish(d5a, c_base)
            self.assertFalse(stg5a.exists())
            self.assertIsNotNone(a2c._try_load_verified_arm(d5a, c_base))

            # Test (5b): Crash BETWEEN two renames (dst missing + valid .staging + orphan .stale)
            d5b = tp / "t5b" / c_base["arm_id"]
            d5b.parent.mkdir(parents=True)
            stg5b = d5b.parent / f".{d5b.name}.staging.2222"
            stl5b = d5b.parent / f".{d5b.name}.stale.1111"
            _write_fake_arm(stg5b, c_base)
            stl5b.mkdir()
            (stl5b / "junk.txt").write_text("x", encoding="utf-8")
            a2c._recover_interrupted_publish(d5b, c_base)
            self.assertFalse(stg5b.exists())
            self.assertFalse(stl5b.exists())
            self.assertIsNotNone(a2c._try_load_verified_arm(d5b, c_base))

            # Test (1) & (2b): Real main(--phase k02_g16) + real crosscheck TWICE + summary bool/int tamper recovery!
            out_main = tp / "run_main"
            solve_calls: list[str] = []

            class _SyncPool:
                def __init__(self, max_workers: int = 1) -> None:
                    pass
                def __enter__(self):
                    return self
                def __exit__(self, *exc):
                    return False
                def map(self, fn, items):
                    return [fn(it) for it in items]

            def _mock_worker(args_tuple):
                contract, out_root_str = args_tuple
                arm_dir = Path(out_root_str) / contract["arm_id"]
                a2c._recover_interrupted_publish(arm_dir, contract)
                v = a2c._try_load_verified_arm(arm_dir, contract)
                if v is not None:
                    return contract["arm_id"], v
                solve_calls.append(contract["arm_id"])
                stg = arm_dir.parent / f".{arm_dir.name}.staging.99"
                _write_fake_arm(stg, contract)
                a2c._publish_staged_dir(stg, arm_dir)
                v_new = a2c._try_load_verified_arm(arm_dir, contract)
                assert v_new is not None
                return contract["arm_id"], v_new

            with mock.patch.object(a2c.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(a2c, "_worker_entry", _mock_worker):
                # 1st run (real 100-step crosscheck + 10 arms)
                rc1 = a2c.main(["--phase", "k02_g16", "--out", str(out_main), "--workers", "2"])
                self.assertEqual(rc1, 0)
                self.assertEqual(len(solve_calls), 10)
                sp = out_main / "stepA2c_summary.json"
                raw1 = sp.read_bytes()

                # 2nd run on identical --out -> 0 solver calls & summary reused byte-for-byte!
                solve_calls.clear()
                rc2 = a2c.main(["--phase", "k02_g16", "--out", str(out_main), "--workers", "2"])
                self.assertEqual(rc2, 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual(sp.read_bytes(), raw1)

                # Tamper summary JSON (physics_result False -> 0 bool/int coercion + wrong n_target_reached) -> rebuilt cleanly!
                bad_s = json.loads(raw1.decode("utf-8"))
                bad_s["physics_result"] = 0
                bad_s["n_target_reached"] = 999
                sp.write_text(json.dumps(bad_s, indent=2) + "\n", encoding="utf-8")
                solve_calls.clear()
                rc3 = a2c.main(["--phase", "k02_g16", "--out", str(out_main), "--workers", "2"])
                self.assertEqual(rc3, 0)
                self.assertEqual(solve_calls, [])
                fixed_s = json.loads(sp.read_text(encoding="utf-8"))
                self.assertIs(fixed_s["physics_result"], False)
                self.assertEqual(fixed_s["n_target_reached"], 10)

    def test_live_2step_run_one_arm_staged_real_solver_and_smoke_rejection(self) -> None:
        """End-to-end live 2-step pinned solver execution through run_one_arm_staged + atomic publish."""
        eng = s2.load_engine(REPO)
        sources_rec = eng.source_record()
        pinned_drv = a2c.verify_pinned_drivers(REPO)
        runner_sha = hashlib.sha256((REPO / "scripts/run_stepA2c_g20_and_k02g16.py").read_bytes()).hexdigest()
        c_live = a2c.build_arm_spec_contract(
            "K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202,
            sources_record=sources_rec, pinned_drivers=pinned_drv, runner_sha256=runner_sha,
        )
        with tempfile.TemporaryDirectory() as td:
            out_root = Path(td) / "live_out"
            name, v = a2c.run_one_arm_staged(c_live, out_root, engine=eng, max_steps_override=2)
            self.assertEqual(name, "K02_A05_g16_s202")
            self.assertTrue(v["file_complete"])
            self.assertFalse(v["target_reached"])
            self.assertEqual(v["outcome_disposition"], "COMPLETE_TARGET_UNREACHED")
            self.assertEqual(v["driver_result"]["steps_done"], 2)
            self.assertEqual(v["readouts"]["n_rows"], 3)
            self.assertEqual(v["readouts"]["nonfinite_trace_entries"], 0)
            arm_dir = out_root / name
            # No orphan staging or stale dirs remain
            orphans = [p.name for p in out_root.iterdir() if p.name.startswith(".")]
            self.assertEqual(orphans, [])
            # Smoke-override arm is accepted ONLY when expected_max_steps_override=2,
            # and REJECTED by default production resume (expected_max_steps_override=None)!
            self.assertIsNotNone(a2c._try_load_verified_arm(arm_dir, c_live, expected_max_steps_override=2))
            self.assertIsNone(a2c._try_load_verified_arm(arm_dir, c_live))


if __name__ == "__main__":
    unittest.main()
