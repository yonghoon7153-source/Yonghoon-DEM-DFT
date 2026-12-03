#!/usr/bin/env python3
"""Adversarial unit tests for Suyoung 2D Step A-2C R3 (A-01..A-03, X-01, R2-01..R2-08)."""
from __future__ import annotations

import csv
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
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
    theta_val: float = 0.02,
    omit_theta_col: bool = False,
) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    cols = list(a2c.REQUIRED_TRACE_COLUMNS)
    if omit_theta_col:
        cols.remove("mean_abs_theta_AM_rad")
    w.writerow(cols)
    init_row = {
        "step": 0, "time_code": 0.0, "phase": "INITIAL", "height": 1.0,
        "phi_m": phi_start, "phi_d": phi_start,
        "p_bot_over_E": 0.0, "p_bot_SE_over_E": 0.0, "p_bot_AM_over_E": 0.0, "am_load_share": 0.0,
        "p_top_over_E": 0.0, "p_top_SE_over_E": 0.0, "p_top_AM_over_E": 0.0,
        "o10_nonaff_over_d0": 0.0, "mean_abs_theta_AM_rad": 0.0,
        "kinetic_energy": 0.0, "momentum_y_residual": 0.0, "floor_max_penetration": 0.0,
    }
    w.writerow([init_row[c] for c in cols])
    for k in range(1, n_load + 1):
        frac = k / float(n_load)
        phi = phi_start + frac * (phi_end - phi_start)
        pb = float(p_profile[k - 1])
        row = {
            "step": k, "time_code": k * dt, "phase": "LOAD", "height": 1.0 - 0.2 * frac,
            "phi_m": phi, "phi_d": phi,
            "p_bot_over_E": pb, "p_bot_SE_over_E": pb, "p_bot_AM_over_E": 0.0, "am_load_share": 0.0,
            "p_top_over_E": pb, "p_top_SE_over_E": pb, "p_top_AM_over_E": 0.0,
            "o10_nonaff_over_d0": 0.01 * frac, "mean_abs_theta_AM_rad": theta_val * frac,
            "kinetic_energy": 1e-6, "momentum_y_residual": 0.0, "floor_max_penetration": 0.0,
        }
        w.writerow([row[c] for c in cols])
    return buf.getvalue().encode("ascii")


def _write_consistent_fake_arm(
    dst: Path,
    contract: dict,
    *,
    p_profile: list[float] | None = None,
    phi_start: float = 0.70,
    phi_end: float = 0.885,
    status: str = "COMPLETE",
    dt_override_trace: float | None = None,
    res_overrides: dict | None = None,
    meta_overrides: dict | None = None,
    write_meta: bool = True,
) -> dict:
    """Create a synthetic arm whose trace.csv and result.json are 100% consistent with pinned driver semantics."""
    dst.mkdir(parents=True, exist_ok=True)
    dt_use = contract["dt"] if dt_override_trace is None else dt_override_trace
    if p_profile is None:
        # 24 steps below target + 1 step hitting target (rolling 25-step avg == target + 0.005)
        n_load = 25
        p_prof = [contract["p_target_over_E"] + 0.005] * n_load
    else:
        p_prof = list(p_profile)
        n_load = len(p_prof)
    tb = _make_synthetic_trace(
        n_load=n_load, dt=dt_use, p_profile=p_prof, phi_start=phi_start, phi_end=phi_end
    )
    (dst / "trace.csv").write_bytes(tb)
    t_sha = hashlib.sha256(tb).hexdigest()

    rd = a2c.compute_trace_readouts(
        tb,
        p_target_over_E=contract["p_target_over_E"],
        aux_p_over_E=contract["aux_p_over_E"],
        p_cap_over_E=contract["p_cap_over_E"],
        window_time=contract["fixed_window_time"],
    )
    replay = rd["driver_stop_replay"]
    hit_cap = replay["stop_kind"] == "CAP"
    phi_m_tgt = replay["phi_m_at_stop"] if replay["stop_kind"] == "TARGET" else None
    phi_d_tgt = replay["phi_d_at_stop"] if replay["stop_kind"] == "TARGET" else None

    res = {
        "label": a2c.LABEL,
        "physics_result": False,
        "registration": "planA_step2_3b",
        "slim_3b_n64": True,
        "full_memo32_stage3_complete": False,
        "stage3_go": False,
        "three_dimensional_go": False,
        "kappa_target": contract["kappa_target"],
        "kappa_actual": contract["kappa_actual"],
        "contact": contract["contact"],
        "mu": contract["mu"],
        "cells_min_d": contract["cells_min_d"],
        "n_disks": contract["n_disks"],
        "n_se_disks": contract["n_se_disks"],
        "n_am_disks": contract["n_am_disks"],
        "seed": contract["seed"],
        "pack_sha256": contract["pack_sha256"],
        "phi0": contract["phi0"],
        "schedule_kind": "RUN",
        "status": status,
        "steps_done": n_load,
        "elapsed_s": 0.05,
        "dt": contract["dt"],
        "grid": contract["grid"],
        "v_wall": contract["v_wall"],
        "do_unload": contract["do_unload"],
        "p_target_over_E": contract["p_target_over_E"],
        "hit_cap": hit_cap,
        "phi_m_at_target": phi_m_tgt,
        "phi_d_at_target": phi_d_tgt,
        "u4_pass": True,  # mirrors raw load-only driver JSON
        "sources": contract["pinned_sources"],
        "trace_sha256": t_sha,
    }
    if res_overrides:
        res.update(res_overrides)
    rb = (json.dumps(res, indent=2) + "\n").encode("utf-8")
    (dst / "result.json").write_bytes(rb)
    r_sha = hashlib.sha256(rb).hexdigest()
    rcpt = {"label": a2c.LABEL, "trace_sha256": t_sha, "result_sha256": r_sha, "rows": n_load + 1}
    rcb = (json.dumps(rcpt, indent=2) + "\n").encode("utf-8")
    (dst / "receipt.json").write_bytes(rcb)
    rc_sha = hashlib.sha256(rcb).hexdigest()

    if write_meta:
        tr, disp = a2c._classify_arm_outcome(res)
        meta = {
            "label": a2c.LABEL,
            "study_scope": a2c.STUDY_SCOPE,
            "physics_result": False,
            "stage3_go": False,
            "three_dimensional_go": False,
            "registration": a2c.REGISTRATION,
            "arm_id": contract["arm_id"],
            "spec_sha256": contract["spec_sha256"],
            "limit_s": contract["limit_s"],
            "max_steps_override": None,
            "file_complete": (res["status"] == "COMPLETE"),
            "target_reached": tr,
            "outcome_disposition": disp,
            "u4_status": "NOT_MEASURED_LOAD_ONLY",
            "u4_driver_raw_history": True,
            "trace_sha256": t_sha,
            "result_sha256": r_sha,
            "receipt_sha256": rc_sha,
            "readouts": rd,
            "max_rss_mb": 120.0,
            "env": a2c._env_snapshot(),
        }
        if meta_overrides:
            meta.update(meta_overrides)
        a2c._atomic_write_json(dst / "arm_meta.json", meta)
    return res


class TestStepA2CRevisedR3(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.eng = s2.load_engine(REPO)
        cls.sources_rec = cls.eng.source_record()
        cls.pinned_drv = a2c.verify_pinned_drivers(REPO)
        cls.runner_sha = hashlib.sha256((REPO / "scripts/run_stepA2c_g20_and_k02g16.py").read_bytes()).hexdigest()

    def _contract(self, name: str, kappa: float, contact: str, mu: float, cells: int, seed: int, **kw) -> dict:
        return a2c.build_arm_spec_contract(
            name, kappa, contact, mu, cells, seed,
            sources_record=self.sources_rec,
            pinned_drivers=self.pinned_drv,
            runner_sha256=self.runner_sha,
            root=REPO,
            **kw,
        )

    def test_check_only_pinned_drivers_and_r2_08_env_vars(self) -> None:
        self.assertEqual(len(a2c.ARMS_K02_G16), 10)
        self.assertEqual(len(a2c.ARMS_K10_G20), 9)
        self.assertEqual(len(a2c.ARMS_ALL), 19)
        # R2-08: All 4 thread env vars set & present in env snapshot
        env = a2c._env_snapshot()
        for k in a2c.THREAD_ENV_KEYS:
            self.assertIn(k, env)
            self.assertIsNotNone(env[k])
        # Actual integer grids match Codex audit (182/242/303, 180/240/299, 179/239/299)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 12, 101, root=REPO)["grid"], 182)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 16, 101, root=REPO)["grid"], 242)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 20, 101, root=REPO)["grid"], 303)
        self.assertEqual(a2c.expected_arm_physics_params(0.2, 16, 202, root=REPO)["grid"], 240)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 20, 202, root=REPO)["grid"], 299)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 16, 303, root=REPO)["grid"], 239)
        self.assertEqual(a2c.expected_arm_physics_params(1.0, 20, 303, root=REPO)["grid"], 299)

        with tempfile.TemporaryDirectory() as td:
            out_never = Path(td) / "must_not_exist"
            self.assertEqual(a2c.main(["--check-only", "--out", str(out_never)]), 0)
            self.assertFalse(out_never.exists())

            # Tampering pinned driver fails BEFORE creating --out
            fake_root = Path(td) / "repo"
            for rel in a2c.DRIVER_PINS:
                dst = fake_root / rel
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes((REPO / rel).read_bytes())
            self.assertEqual(len(a2c.verify_pinned_drivers(fake_root)), 2)
            d_path = fake_root / "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py"
            d_path.write_text(d_path.read_text(encoding="utf-8") + "\n# tamper\n", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                a2c.verify_pinned_drivers(fake_root)

    def test_r2_01_k02_diagnostic_edge_cases_and_full_19arm_summary_analysis(self) -> None:
        # 1) Codex A-01 counterexamples
        d1 = a2c.evaluate_k02_af_diagnostic({101: 0.0, 202: 0.021, 303: 0.021})
        self.assertFalse(d1["formal_grade_allowed"])
        self.assertEqual(d1["memo_v32_detailed_interval_class"], "INTERMEDIATE")
        self.assertEqual(d1["memo_v32_summary_abs_class"], "INTERMEDIATE")

        d2 = a2c.evaluate_k02_af_diagnostic({101: -0.019, 202: +0.019, 303: +0.019})
        self.assertEqual(d2["memo_v32_detailed_interval_class"], "A_SUFFICIENT")
        self.assertEqual(d2["memo_v32_summary_abs_class"], "INTERMEDIATE")
        self.assertFalse(d2["formulas_agree"])

        # 2) Codex R2-01: 2 seeds only MUST return INCOMPLETE_SEEDS (NEVER A_INSUFFICIENT!)
        d_2seed = a2c.evaluate_k02_af_diagnostic({202: 0.021, 303: 0.021})
        self.assertEqual(d_2seed["status"], "INCOMPLETE_SEEDS")
        self.assertEqual(d_2seed["missing_seeds"], [101])
        self.assertEqual(d_2seed["memo_v32_detailed_interval_class"], "INCOMPLETE_SEEDS")
        self.assertEqual(d_2seed["memo_v32_summary_abs_class"], "INCOMPLETE_SEEDS")

        # 3) Codex R2-01: passing only ONE side of interval MUST raise ValueError (not silently collapse!)
        with self.assertRaises(ValueError):
            a2c.evaluate_k02_af_diagnostic(
                {101: 0.0, 202: 0.0, 303: 0.0},
                delta_lo_by_seed={101: -0.03, 202: -0.03, 303: -0.03},
            )

        # 3b) Codex R3 R2-01: all 3 seeds d=0 with [-0.015, +0.015] -> worst-case mean(|Delta|)=0.015 > 0.01 -> INTERMEDIATE!
        d_wc = a2c.evaluate_k02_af_diagnostic(
            {101: 0.0, 202: 0.0, 303: 0.0},
            delta_lo_by_seed={101: -0.015, 202: -0.015, 303: -0.015},
            delta_hi_by_seed={101: +0.015, 202: +0.015, 303: +0.015},
        )
        self.assertEqual(d_wc["mean_worst_abs_delta_phi"], 0.015)
        self.assertEqual(d_wc["memo_v32_detailed_interval_class"], "INTERMEDIATE")
        self.assertEqual(d_wc["memo_v32_summary_abs_class"], "INTERMEDIATE")
        self.assertEqual(d_wc["memo_v32_summary_point_only_class"], "A_SUFFICIENT")
        self.assertTrue(d_wc["formulas_agree"])

        # 3c) Positive narrow interval [-0.008, +0.008] -> BOTH detailed and summary return A_SUFFICIENT!
        d_ok = a2c.evaluate_k02_af_diagnostic(
            {101: 0.0, 202: 0.0, 303: 0.0},
            delta_lo_by_seed={101: -0.008, 202: -0.008, 303: -0.008},
            delta_hi_by_seed={101: +0.008, 202: +0.008, 303: +0.008},
        )
        self.assertEqual(d_ok["memo_v32_detailed_interval_class"], "A_SUFFICIENT")
        self.assertEqual(d_ok["memo_v32_summary_abs_class"], "A_SUFFICIENT")

        # 3d) Codex R3 R2-01: canonical key rejects mu=0.25; baseline ignores mu=0.25 (order-invariant), rejects tampered sources & conflicting duplicates!
        with self.assertRaises(ValueError):
            a2c._canonical_arm_key(0.20, "F", 0.25, 16, 101)
        with tempfile.TemporaryDirectory() as td_b:
            tp_b = Path(td_b)
            c_f05 = self._contract("K02_F05_g16_s101", 0.20, "F", 0.5, 16, 101)
            c_f025 = self._contract("K02_F025_g16_s101", 0.20, "F", 0.25, 16, 101)
            dir_norm = tp_b / "norm"
            dir_mu25 = tp_b / "mu25"
            dir_dup = tp_b / "dup_diff"
            dir_tsrc = tp_b / "tamper_src"
            _write_consistent_fake_arm(dir_norm / "K02_F05_g16_s101", c_f05, phi_end=0.880, write_meta=False)
            _write_consistent_fake_arm(dir_mu25 / "K02_F025_g16_s101", c_f025, phi_end=0.935, write_meta=False)
            _write_consistent_fake_arm(dir_dup / "K02_F05_g16_s101_rep2", c_f05, phi_end=0.920, write_meta=False)
            bad_src = dict(self.sources_rec)
            first_k = next(iter(bad_src))
            bad_src[first_k] = "0" * 64
            _write_consistent_fake_arm(dir_tsrc / "K02_F05_g16_s101", c_f05, phi_end=0.880, res_overrides={"sources": bad_src}, write_meta=False)

            # mu=0.25 alone loads 0 arms; combined with norm in EITHER order loads identical K02_F05_g16_s101!
            a_only25, _ = a2c.load_baseline_arms_from_sources([dir_mu25], root=REPO)
            self.assertEqual(a_only25, {})
            a_ord1, _ = a2c.load_baseline_arms_from_sources([dir_norm, dir_mu25], root=REPO)
            a_ord2, _ = a2c.load_baseline_arms_from_sources([dir_mu25, dir_norm], root=REPO)
            self.assertEqual(list(a_ord1.keys()), ["K02_F05_g16_s101"])
            self.assertEqual(a_ord1["K02_F05_g16_s101"]["hashes"], a_ord2["K02_F05_g16_s101"]["hashes"])
            # Same exact arm twice (idempotent duplicate) succeeds!
            a_idem, _ = a2c.load_baseline_arms_from_sources([dir_norm, dir_norm], root=REPO)
            self.assertEqual(list(a_idem.keys()), ["K02_F05_g16_s101"])
            # Conflicting duplicate for same canonical key MUST raise RuntimeError in BOTH orders!
            with self.assertRaises(RuntimeError):
                a2c.load_baseline_arms_from_sources([dir_norm, dir_dup], root=REPO)
            with self.assertRaises(RuntimeError):
                a2c.load_baseline_arms_from_sources([dir_dup, dir_norm], root=REPO)
            # Tampered 7-source hash inside result.json MUST raise RuntimeError!
            with self.assertRaises(RuntimeError):
                a2c.load_baseline_arms_from_sources([dir_tsrc], root=REPO)

        # 4) Codex §4 edge case: point estimates all 0, intervals [-0.03, +0.03] -> BOTH interval rules give INTERMEDIATE!
        d_wide = a2c.evaluate_k02_af_diagnostic(
            {101: 0.0, 202: 0.0, 303: 0.0},
            delta_lo_by_seed={101: -0.03, 202: -0.03, 303: -0.03},
            delta_hi_by_seed={101: +0.03, 202: +0.03, 303: +0.03},
        )
        self.assertEqual(d_wide["memo_v32_detailed_interval_class"], "INTERMEDIATE")
        self.assertEqual(d_wide["memo_v32_summary_abs_class"], "INTERMEDIATE")
        self.assertEqual(d_wide["memo_v32_summary_point_only_class"], "A_SUFFICIENT")

        # 5) Full 19-arm main(--phase all --baseline <dir>) with flipped s303 ordering + 3-seed K02 + 9-series K10!
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            base_dir = tp / "baselines"
            out_dir = tp / "out_all"

            # Create synthetic verified baseline arms: K02 s101 g16 (A05/F05) + K02 g12 (all 3 seeds) + K10 g12 & g16 (all 18 arms)
            # Make K02 s101 delta_phi = 0.0 while s202/s303 = +0.021 -> 3-seed K02 MUST be INTERMEDIATE!
            for c_type, phi_e in (("A", 0.880), ("F", 0.880)):
                cb = self._contract(f"K02_{c_type}05_g16_s101", 0.20, c_type, 0.5, 16, 101)
                _write_consistent_fake_arm(base_dir / cb["arm_id"], cb, phi_end=phi_e, write_meta=False)
            for s in (101, 202, 303):
                for c_type, phi_e in (("A", 0.875), ("F", 0.875 if s == 101 else 0.896)):
                    cb = self._contract(f"K02_{c_type}05_g12_s{s}", 0.20, c_type, 0.5, 12, s)
                    _write_consistent_fake_arm(base_dir / cb["arm_id"], cb, phi_end=phi_e, write_meta=False)
            def _exact_stop_profile(p_target: float, p_low: float, p_hi: float) -> list[float]:
                prof = [float(p_low)] * 20
                while len(prof) < 25 or float(np.mean(prof[-25:])) < p_target:
                    prof.append(float(p_hi))
                return prof

            # K10 g12 & g16 across all 3 seeds & 3 contacts with monotone 1st-order trend
            for cells, shift in ((12, -0.008), (16, -0.003)):
                for s in (101, 202, 303):
                    for c_tag, c_type, mu_v, base_phi, p_low in (
                        ("S", "S", 0.5, 0.890, 0.22),
                        ("F05", "F", 0.5, 0.915, 0.14),
                        ("F00", "F", 0.0, 0.945, 0.10),
                    ):
                        cb = self._contract(f"K10_{c_tag}_g{cells}_s{s}", 1.00, c_type, mu_v, cells, s)
                        p_prof = _exact_stop_profile(cb["p_target_over_E"], p_low, 0.30)
                        _write_consistent_fake_arm(
                            base_dir / cb["arm_id"], cb, p_profile=p_prof, phi_end=base_phi + shift, write_meta=False
                        )

            # Define mock worker for all 19 Step A-2C arms:
            # - K02 g16 s202/303 mu=0.5: F=0.901, A=0.880 -> delta_phi = +0.021 (combined with s101=0.0 -> INTERMEDIATE!)
            # - K10 g20 s303: FLIPPED ordering F00=0.88, F05=0.92, S=0.90 (exact Codex R2-01 counterexample!)
            # - K10 g20 s101/s202: valid ordering F00=0.948 > F05=0.918 > S=0.892
            phi_targets_new: dict[str, float] = {}
            for name, kappa, contact, mu, cells, seed in a2c.ARMS_K02_G16:
                phi_targets_new[name] = 0.901 if (contact == "F" and mu == 0.5) else 0.880
            for name, kappa, contact, mu, cells, seed in a2c.ARMS_K10_G20:
                if seed == 303:
                    phi_targets_new[name] = 0.880 if (contact == "F" and mu == 0.0) else (0.920 if contact == "F" else 0.900)
                else:
                    phi_targets_new[name] = 0.948 if (contact == "F" and mu == 0.0) else (0.918 if contact == "F" else 0.892)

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
                stg = arm_dir.parent / f".{arm_dir.name}.staging.9999999.1"
                p_low = 0.22 if contract["contact"] == "S" else (0.14 if contract["mu"] > 0 else 0.10)
                p_hi = contract["p_target_over_E"] + 0.05
                p_prof = _exact_stop_profile(contract["p_target_over_E"], p_low, p_hi)
                _write_consistent_fake_arm(stg, contract, p_profile=p_prof, phi_end=phi_targets_new[contract["arm_id"]])
                a2c._publish_staged_dir(stg, arm_dir)
                v = a2c._try_load_verified_arm(arm_dir, contract)
                assert v is not None
                return contract["arm_id"], v

            with mock.patch.object(a2c.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(a2c, "_worker_entry", _mock_worker), \
                 mock.patch.object(a2c, "run_crosscheck_100", return_value={"crosscheck_ok": True, "diffs": {"d_phi_m": 0.0, "d_phi_d": 0.0, "d_p_bot_over_E": 0.0, "d_o10": 0.0}}):
                rc = a2c.main(["--phase", "all", "--out", str(out_dir), "--workers", "2", "--baseline", str(base_dir)])
                self.assertEqual(rc, 0)

            summ = json.loads((out_dir / "stepA2c_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summ["n_arms"], 19)
            an = summ["analysis"]

            # K02 3-seed g16 mu=0.5 MUST include s101=0, s202=+0.021, s303=+0.021 -> INTERMEDIATE!
            k02_diag = an["k02_analysis"]["g16_mu05"]["native25_target"]["diagnostic"]
            self.assertEqual(k02_diag["status"], "OK_3SEED_DIAGNOSTIC")
            self.assertEqual(k02_diag["seeds"], [101, 202, 303])
            self.assertEqual(k02_diag["memo_v32_detailed_interval_class"], "INTERMEDIATE")
            self.assertEqual(k02_diag["memo_v32_summary_abs_class"], "INTERMEDIATE")
            self.assertFalse(k02_diag["formal_grade_allowed"])
            # Cross-grid g12..g16 envelope ALSO populated!
            k02_env = an["k02_analysis"]["g12_g16_envelope_mu05"]["native25_target"]
            self.assertEqual(k02_env["status"], "OK_3SEED_DIAGNOSTIC")

            # K10 g20 s303 flipped ordering MUST be caught in final summary!
            k10_ord = an["k10_analysis"]["g20_per_seed_ordering"]["native25_target"]
            self.assertEqual(k10_ord["per_seed"]["101"]["status"], "ORDER_OK")
            self.assertEqual(k10_ord["per_seed"]["202"]["status"], "ORDER_OK")
            self.assertEqual(k10_ord["per_seed"]["303"]["status"], "ORDER_REVERSED")
            self.assertFalse(k10_ord["all_seeds_order_ok"])
            self.assertTrue(k10_ord["any_seed_reversed"])

            # K10 9-series Richardson MUST be evaluated across all 9 series on actual integer grids!
            r9 = an["k10_analysis"]["richardson_9_series"]
            self.assertEqual(len(r9), 9)
            for sid, rec in r9.items():
                self.assertEqual(rec["status"], "EVALUATED", f"Series {sid} not evaluated")
            self.assertEqual(r9["K10_S_s101"]["actual_grids"], [182, 242, 303])
            self.assertEqual(r9["K10_F05_s202"]["actual_grids"], [180, 240, 299])
            self.assertEqual(r9["K10_F00_s303"]["actual_grids"], [179, 239, 299])

            # Per-seed pressure ratios P(S)/P(F0.5) populated for g12, g16, g20!
            pr20 = an["k10_analysis"]["pressure_ratios_S_over_F05"]["g20"]["0.86"]
            for s_str in ("101", "202", "303"):
                self.assertIn(s_str, pr20["per_seed"])
                self.assertIsNotNone(pr20["per_seed"][s_str]["ratio_S_over_F05"])

            # Offline --analyze-only writes SEPARATE stepA2c_offline_analysis.json and NEVER overwrites production stepA2c_summary.json!
            prod_summary_before = (out_dir / "stepA2c_summary.json").read_bytes()
            rc_an = a2c.main(["--analyze-only", "--phase", "all", "--out", str(out_dir), "--baseline", str(base_dir)])
            self.assertEqual(rc_an, 0)
            self.assertEqual((out_dir / "stepA2c_summary.json").read_bytes(), prod_summary_before)
            off_path = out_dir / "stepA2c_offline_analysis.json"
            self.assertTrue(off_path.is_file())
            off_sum = json.loads(off_path.read_text(encoding="utf-8"))
            self.assertIs(off_sum["crosscheck_ok"], True)
            self.assertIsNotNone(off_sum["production_summary_link"])
            self.assertEqual(off_sum["production_summary_link"]["sha256"], hashlib.sha256(prod_summary_before).hexdigest())
            # Offline --analyze-only MUST also respect the root exclusive lock!
            with a2c._ExclusiveFileLock(out_dir / ".stepA2c.lock", owner_label="active_run"):
                with self.assertRaises(RuntimeError):
                    a2c.main(["--analyze-only", "--phase", "all", "--out", str(out_dir)])

    def test_r2_02_exact_driver_stop_parity_cap_precedence_and_r2_07_required_column(self) -> None:
        # 1) Codex R2-02 exact float precision case: 25 steps of 0.39 + 25 steps of 0.40 -> MUST hit target at step 50!
        p_prof_edge = [0.39] * 25 + [0.40] * 25
        tb_edge = _make_synthetic_trace(n_load=50, dt=1e-4, p_profile=p_prof_edge)
        rd_edge = a2c.compute_trace_readouts(tb_edge, p_target_over_E=0.40, aux_p_over_E=0.38, p_cap_over_E=0.50)
        self.assertEqual(rd_edge["driver_stop_replay"]["stop_kind"], "TARGET")
        self.assertEqual(rd_edge["driver_stop_replay"]["stop_load_step"], 50)
        self.assertEqual(rd_edge["native25_target"]["status"], "REACHED")
        self.assertEqual(rd_edge["native25_target"]["load_step"], 50)

        # 2) Codex R2-02 cap-before-target precedence: 25 steps all 0.50 -> HIT_PRESSURE_CAP & native25_target.phi_m=None!
        tb_cap = _make_synthetic_trace(n_load=25, dt=1e-4, p_profile=[0.50] * 25)
        rd_cap = a2c.compute_trace_readouts(tb_cap, p_target_over_E=0.40, aux_p_over_E=0.38, p_cap_over_E=0.50)
        self.assertEqual(rd_cap["driver_stop_replay"]["stop_kind"], "CAP")
        self.assertEqual(rd_cap["native25_target"]["status"], "HIT_PRESSURE_CAP")
        self.assertIsNone(rd_cap["native25_target"]["phi_m"])
        self.assertEqual(rd_cap["native25_threshold_crossing_ignoring_cap"]["status"], "REACHED")

        # 3) Codex R2-02 trace-vs-result contradiction: 40 steps p=0.0 claiming phi_m_at_target=0.94 MUST be REJECTED!
        c_k02 = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202)
        with tempfile.TemporaryDirectory() as td:
            d_bad = Path(td) / "forged_target"
            _write_consistent_fake_arm(
                d_bad, c_k02,
                p_profile=[0.0] * 40,
                res_overrides={"phi_m_at_target": 0.94, "phi_d_at_target": 0.94, "hit_cap": False},
            )
            self.assertIsNone(a2c._try_load_verified_arm(d_bad, c_k02))

            # Codex R3 R2-02: Truncated 40-step unreached COMPLETE (40 < natural_max_load_steps=41169) MUST be REJECTED!
            d_trunc = Path(td) / "truncated_unreached"
            _write_consistent_fake_arm(d_trunc, c_k02, p_profile=[0.0] * 40)
            self.assertEqual(c_k02["natural_max_load_steps"], 41169)
            self.assertIsNone(a2c._try_load_verified_arm(d_trunc, c_k02))
            # And run_one_arm_staged MUST NOT publish a truncated 40-step COMPLETE arm!
            out_trunc = Path(td) / "out_trunc"
            with mock.patch.object(
                s2, "run_3b_arm",
                side_effect=lambda eng, **kw: _write_consistent_fake_arm(Path(kw["out"]), c_k02, p_profile=[0.0] * 40, write_meta=False),
            ):
                with self.assertRaises(RuntimeError):
                    a2c.run_one_arm_staged(c_k02, out_trunc, engine=self.eng)
            self.assertFalse((out_trunc / c_k02["arm_id"]).exists())
            inc_vf = list((out_trunc / "_incomplete").glob(f"{c_k02['arm_id']}.VERIFY_FAILED.*"))
            self.assertEqual(len(inc_vf), 1)
            vf_meta = json.loads((inc_vf[0] / "arm_meta.json").read_text(encoding="utf-8"))
            self.assertIs(vf_meta["file_complete"], False)

            # Genuine full-stroke COMPLETE_TARGET_UNREACHED (exact natural_max_load_steps=41169, p=0.0) IS accepted!
            d_unr = Path(td) / "genuine_full_stroke_unreached"
            _write_consistent_fake_arm(d_unr, c_k02, p_profile=[0.0] * c_k02["natural_max_load_steps"])
            v_unr = a2c._try_load_verified_arm(d_unr, c_k02)
            self.assertIsNotNone(v_unr)
            assert v_unr is not None
            self.assertTrue(v_unr["file_complete"])
            self.assertFalse(v_unr["target_reached"])
            self.assertEqual(v_unr["outcome_disposition"], "COMPLETE_TARGET_UNREACHED")
            self.assertEqual(v_unr["u4_status"], "NOT_MEASURED_LOAD_ONLY")

        # 4) Codex A-02: native25 hits 0.25 while fixed 0.010 window stays < 0.25 -> NOT_BRACKETED!
        p_ramp = [0.220 + (0.254 - 0.220) * (k / 200.0) for k in range(1, 201)]
        tb_ramp = _make_synthetic_trace(n_load=200, dt=1e-4, p_profile=p_ramp)
        rd_ramp = a2c.compute_trace_readouts(tb_ramp, p_target_over_E=0.25, aux_p_over_E=0.24, window_time=0.010)
        self.assertEqual(rd_ramp["native25_target"]["status"], "REACHED")
        self.assertEqual(rd_ramp["fixed_window_target"]["status"], "NOT_BRACKETED")
        self.assertIsNone(rd_ramp["fixed_window_target"]["phi_m"])
        self.assertEqual(rd_ramp["fixed_window_aux"]["status"], "REACHED")

        # 5) Codex R2-07: missing mean_abs_theta_AM_rad column MUST raise ValueError (never silently 0!)
        tb_no_th = _make_synthetic_trace(n_load=30, dt=1e-4, p_profile=[0.41] * 30, omit_theta_col=True)
        with self.assertRaises(ValueError):
            a2c.compute_trace_readouts(tb_no_th, p_target_over_E=0.40, aux_p_over_E=0.38)

    def test_r2_03_pack_grid_dt_limit_s_bound_in_spec_and_rejected_on_mismatch(self) -> None:
        c_base = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202)
        c_lim = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202, limit_s=43201.0)
        # R2-03: limit_s change MUST change spec_sha256!
        self.assertNotEqual(c_base["spec_sha256"], c_lim["spec_sha256"])

        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            # Valid baseline passes
            d_ok = tp / "ok"
            _write_consistent_fake_arm(d_ok, c_base)
            self.assertIsNotNone(a2c._try_load_verified_arm(d_ok, c_base))
            # Rejected under different limit_s contract!
            self.assertIsNone(a2c._try_load_verified_arm(d_ok, c_lim))

            # Individual mismatches: grid=999, result dt=1.0, trace dt=0.0003, zeroed pack_sha256,
            # plus Codex R3 R2-03 optional contradicting limit_s/p_cap_over_E, wrong schedule_kind, tampered sources!
            bad_src = dict(self.sources_rec)
            bad_src[next(iter(bad_src))] = "0" * 64
            for label, kw in (
                ("bad_grid", {"res_overrides": {"grid": 999}}),
                ("bad_res_dt", {"res_overrides": {"dt": 1.0}}),
                ("bad_trace_dt", {"dt_override_trace": 0.0003}),
                ("bad_pack_sha_str", {"res_overrides": {"pack_sha256": "0" * 64}}),
                ("bad_pack_sha_list", {"res_overrides": {"pack_sha256": ["0" * 64, "0" * 64, "0" * 64]}}),
                ("bad_meta_limit", {"meta_overrides": {"limit_s": 43201.0}}),
                ("bad_res_opt_limit", {"res_overrides": {"limit_s": 1.0}}),
                ("bad_res_opt_pcap", {"res_overrides": {"p_cap_over_E": 0.10}}),
                ("bad_res_schedule_kind", {"res_overrides": {"schedule_kind": "CROSSCHECK_100"}}),
                ("bad_res_sources", {"res_overrides": {"sources": bad_src}}),
            ):
                d_m = tp / label
                _write_consistent_fake_arm(d_m, c_base, **kw)
                self.assertIsNone(a2c._try_load_verified_arm(d_m, c_base), f"Should reject {label}")

    def test_r2_04_crosscheck_100_rejects_nan_in_every_column_and_blocks_stage1(self) -> None:
        """Codex R2-04: NaN in ANY of phi_m, phi_d, p_bot_over_E, o10_nonaff_over_d0 MUST fail crosscheck & block Stage 1."""
        for nan_col in ("phi_m", "phi_d", "p_bot_over_E", "o10_nonaff_over_d0"):
            with tempfile.TemporaryDirectory() as td:
                tp = Path(td)
                worker_called: list[str] = []

                def _fake_run_3b_nan(eng, **kwargs):
                    out = Path(kwargs["out"])
                    out.mkdir()
                    buf = io.StringIO()
                    w = csv.writer(buf, lineterminator="\n")
                    w.writerow(a2c.REQUIRED_TRACE_COLUMNS)
                    for k in range(0, 101):
                        row = {c: 0.0 for c in a2c.REQUIRED_TRACE_COLUMNS}
                        row["step"] = k
                        row["time_code"] = k * 1e-4
                        row["phase"] = "INITIAL" if k == 0 else "LOAD"
                        row["phi_m"] = a2c.REF_S100["phi_m"]
                        row["phi_d"] = a2c.REF_S100["phi_d"]
                        row["p_bot_over_E"] = a2c.REF_S100["p_bot_over_E"]
                        row["o10_nonaff_over_d0"] = a2c.REF_S100["o10_nonaff_over_d0"]
                        if k == 100:
                            row[nan_col] = float("nan")
                        w.writerow([row[c] for c in a2c.REQUIRED_TRACE_COLUMNS])
                    (out / "trace.csv").write_text(buf.getvalue(), encoding="ascii")
                    return {"status": "COMPLETE"}

                with mock.patch.object(s2, "run_3b_arm", side_effect=_fake_run_3b_nan), \
                     mock.patch.object(a2c, "_worker_entry", side_effect=lambda x: worker_called.append("called")):
                    with self.assertRaises(RuntimeError):
                        a2c.main(["--phase", "k02_g16", "--out", str(tp / "out"), "--workers", "1"])
                    self.assertFalse((tp / "out" / "_crosscheck_K02_F00_100").exists(), f"Published xc despite NaN in {nan_col}")
                    self.assertEqual(worker_called, [], f"Stage 1 started despite NaN in {nan_col}")

    def test_r2_05_time_limit_preserved_and_single_writer_lock_protects_live_staging(self) -> None:
        c_k02 = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202)
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)

            # 1) TIME_LIMIT arm: NOT published to out/<arm>, raw trace/result/receipt/arm_meta PRESERVED under _incomplete/!
            out_tl = tp / "tl_out"

            def _fake_time_limit_run(eng, **kwargs):
                stg = Path(kwargs["out"])
                return _write_consistent_fake_arm(
                    stg, c_k02, p_profile=[0.10] * 40, status="TIME_LIMIT", write_meta=False
                )

            with mock.patch.object(s2, "run_3b_arm", side_effect=_fake_time_limit_run):
                with self.assertRaises(RuntimeError):
                    a2c.run_one_arm_staged(c_k02, out_tl, engine=self.eng)

            self.assertFalse((out_tl / c_k02["arm_id"]).exists())
            inc_dirs = list((out_tl / "_incomplete").glob(f"{c_k02['arm_id']}.TIME_LIMIT.*"))
            self.assertEqual(len(inc_dirs), 1)
            inc = inc_dirs[0]
            for fn in ("trace.csv", "result.json", "receipt.json", "arm_meta.json"):
                self.assertTrue((inc / fn).is_file(), f"Missing preserved {fn}")
            inc_meta = json.loads((inc / "arm_meta.json").read_text(encoding="utf-8"))
            self.assertIs(inc_meta["file_complete"], False)
            self.assertEqual(inc_meta["outcome_disposition"], "TIME_LIMIT")

            # 2) Concurrent live writer holding exclusive arm lock -> second writer fails cleanly!
            out_lk = tp / "lk_out"
            with a2c._ExclusiveFileLock(out_lk / f".{c_k02['arm_id']}.lock", owner_label="holder"):
                with self.assertRaises(RuntimeError):
                    a2c.run_one_arm_staged(c_k02, out_lk, engine=self.eng)

            # 3) Live-PID in-progress staging dir MUST NOT be deleted by recovery!
            out_live = tp / "live_stg" / c_k02["arm_id"]
            out_live.parent.mkdir(parents=True)
            # Spawn a real short-lived sleeping child process so _is_pid_alive(proc.pid) is genuinely True!
            proc = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(15)"])
            try:
                live_stg = out_live.parent / f".{out_live.name}.staging.{proc.pid}.12345"
                live_stg.mkdir()
                in_prog_trace = live_stg / "trace.csv"
                in_prog_trace.write_text("partial_in_progress", encoding="ascii")
                with self.assertRaises(RuntimeError):
                    a2c._recover_interrupted_publish(out_live, c_k02)
                self.assertTrue(live_stg.exists(), "Live writer staging dir was erroneously deleted!")
                self.assertTrue(in_prog_trace.is_file())
            finally:
                proc.terminate()
                proc.wait(timeout=5)

            # 4) Dead-PID crash BEFORE first rename & BETWEEN renames -> cleanly recovered!
            dead_pid = 9999999
            self.assertFalse(a2c._is_pid_alive(dead_pid))
            d5a = tp / "t5a" / c_k02["arm_id"]
            d5a.mkdir(parents=True)
            (d5a / "result.json").write_text("corrupt", encoding="utf-8")
            stg5a = d5a.parent / f".{d5a.name}.staging.{dead_pid}.1"
            _write_consistent_fake_arm(stg5a, c_k02)
            a2c._recover_interrupted_publish(d5a, c_k02)
            self.assertFalse(stg5a.exists())
            self.assertIsNotNone(a2c._try_load_verified_arm(d5a, c_k02))

            d5b = tp / "t5b" / c_k02["arm_id"]
            d5b.parent.mkdir(parents=True)
            stg5b = d5b.parent / f".{d5b.name}.staging.{dead_pid}.2"
            stl5b = d5b.parent / f".{d5b.name}.stale.{dead_pid}.1"
            _write_consistent_fake_arm(stg5b, c_k02)
            stl5b.mkdir()
            (stl5b / "junk.txt").write_text("x", encoding="utf-8")
            a2c._recover_interrupted_publish(d5b, c_k02)
            self.assertFalse(stg5b.exists())
            self.assertFalse(stl5b.exists())
            self.assertIsNotNone(a2c._try_load_verified_arm(d5b, c_k02))

            # 5) Codex R3 R2-05: Dead-PID TIME_LIMIT staging dir interrupted BEFORE archiving -> ALL 4 raw files PRESERVED under _incomplete/!
            d5c = tp / "t5c" / c_k02["arm_id"]
            d5c.parent.mkdir(parents=True)
            stg5c = d5c.parent / f".{d5c.name}.staging.{dead_pid}.99"
            _write_consistent_fake_arm(stg5c, c_k02, p_profile=[0.10] * 40, status="TIME_LIMIT", write_meta=True)
            orig_hashes = {
                fn: hashlib.sha256((stg5c / fn).read_bytes()).hexdigest()
                for fn in ("trace.csv", "result.json", "receipt.json", "arm_meta.json")
            }
            a2c._recover_interrupted_publish(d5c, c_k02)
            self.assertFalse(stg5c.exists())
            self.assertFalse(d5c.exists())
            rec_inc = list((d5c.parent / "_incomplete").glob(f"{c_k02['arm_id']}.TIME_LIMIT.*"))
            self.assertEqual(len(rec_inc), 1)
            for fn, h_exp in orig_hashes.items():
                self.assertTrue((rec_inc[0] / fn).is_file(), f"Lost {fn} on recovery!")
                self.assertEqual(hashlib.sha256((rec_inc[0] / fn).read_bytes()).hexdigest(), h_exp)

            # 6) Codex R3 R2-05: Exception during readout parsing (dt mismatch) MUST preserve raw trace/result/receipt under _incomplete/!
            out_dt_err = tp / "dt_err_out"
            with mock.patch.object(
                s2, "run_3b_arm",
                side_effect=lambda eng, **kw: _write_consistent_fake_arm(
                    Path(kw["out"]), c_k02, dt_override_trace=0.0003, write_meta=False
                ),
            ):
                with self.assertRaises(ValueError):
                    a2c.run_one_arm_staged(c_k02, out_dt_err, engine=self.eng)
            inc_exc = list((out_dt_err / "_incomplete").glob(f"{c_k02['arm_id']}.EXCEPTION.*"))
            self.assertEqual(len(inc_exc), 1)
            for fn in ("trace.csv", "result.json", "receipt.json", "arm_meta.json"):
                self.assertTrue((inc_exc[0] / fn).is_file(), f"Lost {fn} on dt exception!")
            exc_meta = json.loads((inc_exc[0] / "arm_meta.json").read_text(encoding="utf-8"))
            self.assertIs(exc_meta["file_complete"], False)

    def test_r2_06_richardson_strict_gt_0p5_and_cb20_upper_bound(self) -> None:
        # Exact p=1.0 standard case
        r1 = a2c.compute_richardson_3pt((12, 16, 20), (14.0 / 15.0, 0.940, 0.944))
        self.assertEqual(r1["status"], "OK_AUXILIARY_EXTRAPOLATION")
        self.assertAlmostEqual(r1["p_obs"], 1.0, places=4)
        self.assertAlmostEqual(r1["q_extrap"], 0.960, places=4)
        self.assertAlmostEqual(r1["extrap_error_at_finest"], 0.016, places=4)
        self.assertEqual(r1["cb20_0p94_1p00_band_check"], "IN_CB20_0P94_1P00_BOTH")

        # Codex R2-06: exact p = 0.5 MUST return N/A_ORDER_LE_0P5!
        r_p05_a = a2c.compute_richardson_3pt((4, 16, 64), (0.5, 0.25, 0.125))
        self.assertEqual(r_p05_a["status"], "N/A_ORDER_LE_0P5")
        self.assertIsNone(r_p05_a["p_obs"])
        self.assertIsNone(r_p05_a["q_extrap"])

        r_p05_b = a2c.compute_richardson_3pt((182, 242, 303), (182 ** -0.5, 242 ** -0.5, 303 ** -0.5))
        self.assertEqual(r_p05_b["status"], "N/A_ORDER_LE_0P5")
        self.assertIsNone(r_p05_b["q_extrap"])

        # Non-monotone -> N/A
        r_nm = a2c.compute_richardson_3pt((182, 242, 303), (0.930, 0.945, 0.941))
        self.assertTrue(r_nm["status"].startswith("N/A"))
        self.assertIsNone(r_nm["q_extrap"])

        # CB20 lower boundary crossing -> INDETERMINATE_CROSSES_0P94
        r_cb = a2c.compute_richardson_3pt((12, 16, 20), (0.9233333333, 0.930, 0.934))
        self.assertEqual(r_cb["cb20_0p94_1p00_band_check"], "INDETERMINATE_CROSSES_0P94")

        # Codex R2-06: CB20 upper bound > 1.00 (g20=0.995, q_extrap=1.035) MUST be flagged separately!
        # 1st order with q_inf=1.035, C=-0.8: q(12)=1.035-0.8/12, q(16)=1.035-0.8/16=0.985, q(20)=1.035-0.8/20=0.995
        r_hi = a2c.compute_richardson_3pt((12, 16, 20), (1.035 - 0.8 / 12.0, 0.985, 0.995))
        self.assertAlmostEqual(r_hi["q_extrap"], 1.035, places=4)
        self.assertEqual(r_hi["cb20_0p94_1p00_band_check"], "EXTRAP_EXCEEDS_1P00_UPPER_BOUND")

        # Codex R3 R2-06: Exact mathematical limit q_extrap == 1.0 on s303 grids (179, 239, 299) MUST stay IN_CB20!
        q_exact1 = tuple(1.0 - 12791519.0 / (1048576.0 * g) for g in (179, 239, 299))
        r_ex1 = a2c.compute_richardson_3pt((179, 239, 299), q_exact1)
        self.assertEqual(r_ex1["status"], "OK_AUXILIARY_EXTRAPOLATION")
        self.assertAlmostEqual(r_ex1["p_obs"], 1.0, places=6)
        self.assertAlmostEqual(r_ex1["q_extrap"], 1.0, places=6)
        self.assertEqual(r_ex1["cb20_0p94_1p00_band_check"], "IN_CB20_0P94_1P00_BOTH")
        # Genuine tiny upper exceedance (1.0005) MUST still be caught as EXTRAP_EXCEEDS_1P00_UPPER_BOUND!
        q_over1 = tuple(1.0005 - 12791519.0 / (1048576.0 * g) for g in (179, 239, 299))
        r_ov1 = a2c.compute_richardson_3pt((179, 239, 299), q_over1)
        self.assertEqual(r_ov1["cb20_0p94_1p00_band_check"], "EXTRAP_EXCEEDS_1P00_UPPER_BOUND")

    def test_live_2step_run_one_arm_staged_real_solver_and_smoke_rejection(self) -> None:
        c_live = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202)
        with tempfile.TemporaryDirectory() as td:
            out_root = Path(td) / "live_out"
            name, v = a2c.run_one_arm_staged(c_live, out_root, engine=self.eng, max_steps_override=2)
            self.assertEqual(name, "K02_A05_g16_s202")
            self.assertTrue(v["file_complete"])
            self.assertFalse(v["target_reached"])
            self.assertEqual(v["outcome_disposition"], "SHORT_OVERRIDE_COMPLETE")
            self.assertEqual(v["u4_status"], "NOT_MEASURED_LOAD_ONLY")
            self.assertEqual(v["driver_result"]["steps_done"], 2)
            self.assertEqual(v["driver_result"]["grid"], 240)
            self.assertEqual(v["readouts"]["n_rows"], 3)
            self.assertEqual(v["readouts"]["nonfinite_trace_entries"], 0)
            arm_dir = out_root / name
            meta = json.loads((arm_dir / "arm_meta.json").read_text(encoding="utf-8"))
            for k in a2c.THREAD_ENV_KEYS:
                self.assertIn(k, meta["env"])
            # Production resume (expected_max_steps_override=None) MUST reject smoke output!
            self.assertIsNotNone(a2c._try_load_verified_arm(arm_dir, c_live, expected_max_steps_override=2))
            self.assertIsNone(a2c._try_load_verified_arm(arm_dir, c_live))

    def test_x01_real_main_twice_with_real_crosscheck_and_summary_tamper_rebuild(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            out_main = Path(td) / "run_main"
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
                stg = arm_dir.parent / f".{arm_dir.name}.staging.9999999.1"
                _write_consistent_fake_arm(stg, contract)
                a2c._publish_staged_dir(stg, arm_dir)
                v_new = a2c._try_load_verified_arm(arm_dir, contract)
                assert v_new is not None
                return contract["arm_id"], v_new

            with mock.patch.object(a2c.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(a2c, "_worker_entry", _mock_worker):
                rc1 = a2c.main(["--phase", "k02_g16", "--out", str(out_main), "--workers", "2"])
                self.assertEqual(rc1, 0)
                self.assertEqual(len(solve_calls), 10)
                sp = out_main / "stepA2c_summary.json"
                raw1 = sp.read_bytes()

                solve_calls.clear()
                rc2 = a2c.main(["--phase", "k02_g16", "--out", str(out_main), "--workers", "2"])
                self.assertEqual(rc2, 0)
                self.assertEqual(solve_calls, [])
                self.assertEqual(sp.read_bytes(), raw1)

                # Tamper summary JSON (bool/int coercion + n_target_reached) -> rebuilt atomically!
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

    def test_r4_01_duplicate_tar_members_and_r4_p2_polish(self) -> None:
        """Codex HIT2_A2C_R4: R4-01 duplicate tar member paths (both orders fail, byte-identical passes) + 4 P2 polish checks."""
        c_f05 = self._contract("K02_F05_g16_s101", 0.20, "F", 0.5, 16, 101)
        c_k02 = self._contract("K02_A05_g16_s202", 0.20, "A", 0.5, 16, 202)
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)
            d880 = tp / "rec_880"
            d935 = tp / "rec_935"
            _write_consistent_fake_arm(d880, c_f05, phi_end=0.880, write_meta=False)
            _write_consistent_fake_arm(d935, c_f05, phi_end=0.935, write_meta=False)

            def _build_dup_tar(tar_path: Path, seq: list[tuple[str, Path]]) -> None:
                with tarfile.open(tar_path, "w:gz") as tf:
                    for prefix, src_dir in seq:
                        for fn in ("trace.csv", "result.json", "receipt.json"):
                            b = (src_dir / fn).read_bytes()
                            ti = tarfile.TarInfo(name=f"{prefix}/{fn}")
                            ti.size = len(b)
                            tf.addfile(ti, io.BytesIO(b))

            # 1) R4-01: Conflicting duplicate normalized/exact tar members -> BOTH orders MUST fail
            #    (both direct API and public CLI --analyze-only non-zero rc with zero output published)!
            t_ab = tp / "dup_880_935.tar.gz"
            t_ba = tp / "dup_935_880.tar.gz"
            t_exact = tp / "dup_exact_880_935.tar.gz"
            t_id = tp / "dup_880_880.tar.gz"
            _build_dup_tar(t_ab, [("K02_F05_g16_s101", d880), ("./K02_F05_g16_s101", d935)])
            _build_dup_tar(t_ba, [("K02_F05_g16_s101", d935), ("./K02_F05_g16_s101", d880)])
            _build_dup_tar(t_exact, [("K02_F05_g16_s101", d880), ("K02_F05_g16_s101", d935)])
            _build_dup_tar(t_id, [("K02_F05_g16_s101", d880), ("./K02_F05_g16_s101", d880)])
            runner_py = str(REPO / "scripts" / "run_stepA2c_g20_and_k02g16.py")
            for idx_bad, bad_tar in enumerate((t_ab, t_ba, t_exact)):
                with self.assertRaises(RuntimeError):
                    a2c.load_baseline_arms_from_sources([bad_tar], root=REPO)
                out_cli_bad = tp / f"cli_bad_{idx_bad}"
                cp_bad = subprocess.run(
                    [sys.executable, runner_py, "--analyze-only", "--phase", "k02_g16", "--out", str(out_cli_bad), "--baseline", str(bad_tar)],
                    capture_output=True,
                    text=True,
                )
                self.assertNotEqual(cp_bad.returncode, 0, f"CLI unexpectedly succeeded on conflicting tar {bad_tar.name}")
                self.assertFalse((out_cli_bad / "stepA2c_offline_analysis.json").exists())
            # Byte-identical duplicate normalized tar members -> idempotent PASS in API & public CLI!
            arms_id, _ = a2c.load_baseline_arms_from_sources([t_id], root=REPO)
            self.assertEqual(list(arms_id.keys()), ["K02_F05_g16_s101"])
            out_cli_ok = tp / "cli_ok_dup_id"
            cp_ok = subprocess.run(
                [sys.executable, runner_py, "--analyze-only", "--phase", "k02_g16", "--out", str(out_cli_ok), "--baseline", str(t_id)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(cp_ok.returncode, 0, cp_ok.stderr)
            ok_off = json.loads((out_cli_ok / "stepA2c_offline_analysis.json").read_text(encoding="utf-8"))
            self.assertEqual(ok_off["analysis"]["baseline_sources"][0]["n_arms_verified"], 1)

            # 2) R2-03 P2: Baseline arm with limit_s=-1 MUST fail in both API and public CLI!
            d_neglim = tp / "neg_lim"
            _write_consistent_fake_arm(d_neglim / "K02_F05_g16_s101", c_f05, res_overrides={"limit_s": -1.0}, write_meta=False)
            with self.assertRaises(RuntimeError):
                a2c.load_baseline_arms_from_sources([d_neglim], root=REPO)
            out_cli_lim = tp / "cli_bad_lim"
            cp_lim = subprocess.run(
                [sys.executable, runner_py, "--analyze-only", "--phase", "k02_g16", "--out", str(out_cli_lim), "--baseline", str(d_neglim)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(cp_lim.returncode, 0)
            self.assertFalse((out_cli_lim / "stepA2c_offline_analysis.json").exists())

            # 3) R4 P2: Interrupted unverified staging dir with tentative TARGET_REACHED (grid=999)
            #    MUST be preserved under INTERRUPTED_UNVERIFIED (never TARGET_REACHED) with file_complete=False!
            d_unv = tp / "unv_rec" / c_k02["arm_id"]
            d_unv.parent.mkdir(parents=True)
            stg_unv = d_unv.parent / f".{d_unv.name}.staging.9999999.77"
            _write_consistent_fake_arm(stg_unv, c_k02, res_overrides={"grid": 999}, write_meta=True)
            a2c._recover_interrupted_publish(d_unv, c_k02)
            self.assertFalse(d_unv.exists())
            inc_unv = list((d_unv.parent / "_incomplete").glob(f"{c_k02['arm_id']}.INTERRUPTED_UNVERIFIED.*"))
            self.assertEqual(len(inc_unv), 1)
            umeta = json.loads((inc_unv[0] / "arm_meta.json").read_text(encoding="utf-8"))
            self.assertIs(umeta["file_complete"], False)
            self.assertIs(umeta["target_reached"], False)
            self.assertEqual(umeta["outcome_disposition"], "INTERRUPTED_UNVERIFIED")
            self.assertEqual(umeta["tentative_outcome_disposition"], "TARGET_REACHED")

            # 4) R4 P2: Offline --analyze-only MUST NOT propagate crosscheck_ok=True from forged parent diffs!
            out_forged = tp / "forged_xc"
            out_forged.mkdir()
            for bad_diffs in ({"d_phi_m": 0.5, "d_phi_d": 0.0, "d_p_bot_over_E": 0.0, "d_o10": 0.0}, {}):
                fake_parent = {
                    "label": a2c.LABEL,
                    "registration": a2c.REGISTRATION,
                    "physics_result": False,
                    "stage3_go": False,
                    "three_dimensional_go": False,
                    "pinned_drivers": self.pinned_drv,
                    "pinned_sources": self.sources_rec,
                    "crosscheck_ok": True,
                    "diffs": bad_diffs,
                }
                (out_forged / "stepA2c_summary.json").write_text(json.dumps(fake_parent) + "\n", encoding="utf-8")
                rc_off = a2c.main(["--analyze-only", "--phase", "k02_g16", "--out", str(out_forged)])
                self.assertEqual(rc_off, 0)
                off_j = json.loads((out_forged / "stepA2c_offline_analysis.json").read_text(encoding="utf-8"))
                self.assertIsNone(off_j["crosscheck_ok"])
                self.assertIs(off_j["production_summary_link"]["parent_crosscheck_verified"], False)

            # 5) R4 P2: Direct run_one_arm_staged(max_steps_override=2) MUST refuse to overwrite verified production arm!
            out_prot = tp / "prot_prod"
            _write_consistent_fake_arm(out_prot / c_k02["arm_id"], c_k02)
            orig_tr_sha = hashlib.sha256((out_prot / c_k02["arm_id"] / "trace.csv").read_bytes()).hexdigest()
            with self.assertRaises(RuntimeError):
                a2c.run_one_arm_staged(c_k02, out_prot, engine=self.eng, max_steps_override=2)
            self.assertEqual(
                hashlib.sha256((out_prot / c_k02["arm_id"] / "trace.csv").read_bytes()).hexdigest(),
                orig_tr_sha,
            )


if __name__ == "__main__":
    unittest.main()
