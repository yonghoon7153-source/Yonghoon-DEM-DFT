#!/usr/bin/env python3
"""Tests-first suite for Stage 3A-1 36c 3-arm supplement runner & hit2 block (COAT3A1-RES-P2-01, P3-02, P3-03)."""
from __future__ import annotations

import copy
import hashlib
import json
import os
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

BASE_STAGE3A1_DIR = REPO / "docs/data/coating_stage3a1_20261210"
LOCKED_STAGE3A_SHA = "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2"


def _load_sealed_base_receipts() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for p in sorted(BASE_STAGE3A1_DIR.glob("S3A1_*/arm_receipt.json")):
        out[p.parent.name] = json.loads(p.read_text(encoding="utf-8"))
    return out


def _make_synthetic_supp_receipts(base: dict[str, dict]) -> dict[str, dict]:
    import coating_mpm_stage3a as cm
    import coating_stage3a1_supp_runner as sr

    specs = {sp["arm_id"]: sp for sp in sr.build_stage3a1_supp_specs()}
    res: dict[str, dict] = {}

    # 1) W5e4 (SEPARATED)
    r5 = copy.deepcopy(base["S3A1_C36_MU50_W3e4_SC05"])
    sp5 = specs["S3A1_C36_MU50_W5e4_SC05"]
    r5["arm_id"] = sp5["arm_id"]
    r5["registration"] = sp5["registration"]
    r5["study_scope"] = sp5["study_scope"]
    r5["w_ad"] = sp5["w_ad"]
    r5["dt_nominal"] = sp5["dt_nominal"]
    r5["dt_eff"] = sp5["dt_eff"]
    r5["adhesion"]["w_ad"] = sp5["w_ad"]
    r5["adhesion"]["w_star"] = sp5["w_star"]
    r5["adhesion"]["n_sub"] = sp5["n_sub"]
    r5["adhesion"]["dt_eff"] = sp5["dt_eff"]
    r5["adhesion"]["T_coh_over_dt_eff"] = sp5["T_coh_over_dt_eff"]
    res[sp5["arm_id"]] = r5

    # 2) W7e4 (ATTACHED, theta=11.5 deg between 0 and 13.84)
    r7 = copy.deepcopy(base["S3A1_C36_MU50_W1e3_SC05"])
    sp7 = specs["S3A1_C36_MU50_W7e4_SC05"]
    r7["arm_id"] = sp7["arm_id"]
    r7["registration"] = sp7["registration"]
    r7["study_scope"] = sp7["study_scope"]
    r7["w_ad"] = sp7["w_ad"]
    r7["dt_nominal"] = sp7["dt_nominal"]
    r7["dt_eff"] = sp7["dt_eff"]
    r7["adhesion"]["w_ad"] = sp7["w_ad"]
    r7["adhesion"]["w_star"] = sp7["w_star"]
    r7["adhesion"]["n_sub"] = sp7["n_sub"]
    r7["adhesion"]["dt_eff"] = sp7["dt_eff"]
    r7["adhesion"]["T_coh_over_dt_eff"] = sp7["T_coh_over_dt_eff"]
    r7["theta_react_hold_free_end_deg"] = {"eps_half": 11.5, "eps": 11.5, "eps_double": 11.5}
    r7["theta_react_hold_free_end_comp_only_deg"] = {"eps_half": 11.5, "eps": 11.5, "eps_double": 11.5}
    res[sp7["arm_id"]] = r7

    # 3) C36_W3e3_DT2 (ATTACHED, theta=17.25 deg, |dth|=0.13 deg <= 3.0 deg)
    rd = copy.deepcopy(base["S3A1_C36_MU50_W3e3_SC05"])
    spd = specs["S3A1_C36_MU50_W3e3_SC05_DT2"]
    rd["arm_id"] = spd["arm_id"]
    rd["registration"] = spd["registration"]
    rd["study_scope"] = spd["study_scope"]
    rd["w_ad"] = spd["w_ad"]
    rd["dt_nominal"] = spd["dt_nominal"]
    rd["dt_eff"] = spd["dt_eff"]
    rd["adhesion"]["w_ad"] = spd["w_ad"]
    rd["adhesion"]["w_star"] = spd["w_star"]
    rd["adhesion"]["n_sub"] = spd["n_sub"]
    rd["adhesion"]["dt_eff"] = spd["dt_eff"]
    rd["adhesion"]["T_coh_over_dt_eff"] = spd["T_coh_over_dt_eff"]
    rd["theta_react_hold_free_end_deg"] = {"eps_half": 16.90, "eps": 17.25, "eps_double": 17.25}
    rd["theta_react_hold_free_end_comp_only_deg"] = {"eps_half": 16.90, "eps": 17.25, "eps_double": 17.25}
    res[spd["arm_id"]] = rd
    assert cm.SIGMA_Y > 0.0
    return res


class TestStage3A1Supp(unittest.TestCase):
    def test_01_locked_stage3a_solver_unmodified(self) -> None:
        got = hashlib.sha256((REPO / "scripts/coating_mpm_stage3a.py").read_bytes()).hexdigest()
        self.assertEqual(got, LOCKED_STAGE3A_SHA)

    def test_02_supp_3arm_specs_exact(self) -> None:
        import coating_mpm_stage3a as cm
        import coating_stage3a1_supp_runner as sr

        specs = sr.build_stage3a1_supp_specs()
        self.assertEqual(len(specs), 3)
        by_id = {sp["arm_id"]: sp for sp in specs}
        self.assertEqual(
            list(by_id.keys()),
            [
                "S3A1_C36_MU50_W5e4_SC05",
                "S3A1_C36_MU50_W7e4_SC05",
                "S3A1_C36_MU50_W3e3_SC05_DT2",
            ],
        )
        dt36 = cm.dt_cfl(36)
        self.assertEqual(by_id["S3A1_C36_MU50_W5e4_SC05"]["n_sub"], 2)
        self.assertAlmostEqual(by_id["S3A1_C36_MU50_W5e4_SC05"]["dt_eff"], 0.5 * dt36, places=15)
        self.assertEqual(by_id["S3A1_C36_MU50_W7e4_SC05"]["n_sub"], 1)
        self.assertAlmostEqual(by_id["S3A1_C36_MU50_W7e4_SC05"]["dt_eff"], dt36, places=15)
        self.assertEqual(by_id["S3A1_C36_MU50_W3e3_SC05_DT2"]["n_sub"], 1)
        self.assertAlmostEqual(by_id["S3A1_C36_MU50_W3e3_SC05_DT2"]["dt_nominal"], 0.5 * dt36, places=15)
        self.assertAlmostEqual(by_id["S3A1_C36_MU50_W3e3_SC05_DT2"]["dt_eff"], 0.5 * dt36, places=15)
        for sp in specs:
            self.assertEqual(sp["cells"], 36)
            self.assertEqual(sp["mu"], 0.5)
            self.assertEqual(sp["contact_mode"], "legacy_node")
            self.assertAlmostEqual(sp["sigma_c"], 0.5 * cm.SIGMA_Y, places=15)
            self.assertGreaterEqual(sp["T_coh_over_dt_eff"], 20.0)

    def test_03_eval_supp_pass_and_json_safe(self) -> None:
        import coating_stage3a1_supp_runner as sr

        base = _load_sealed_base_receipts()
        supp = _make_synthetic_supp_receipts(base)
        ev = sr.evaluate_stage3a1_supp(supp, base)
        self.assertEqual(ev["verdict"], "3A1_SUPP_PASS")
        self.assertTrue(ev["gates"]["G1-SUPP-LEDGER"])
        self.assertTrue(ev["gates"]["G1-DT36"])
        self.assertTrue(ev["gates"]["G1-BRACKET"])
        self.assertFalse(ev["physics_result"])
        self.assertFalse(ev["stage3_go"])
        self.assertFalse(ev["three_dimensional_go"])
        self.assertEqual(ev["label"], "DEVELOPMENT_DATA_ONLY")
        # Transition bracket tightened to (5e-4, 7e-4]
        br = ev["details"]["G1-BRACKET"]
        self.assertAlmostEqual(br["critical_w_star_bracket"][0], 5e-4, places=12)
        self.assertAlmostEqual(br["critical_w_star_bracket"][1], 7e-4, places=12)
        # DT36 diagnostics include theta_gap, comp_only, cum_D_coh (COAT3A1-RES-P2-01)
        dt36d = ev["details"]["G1-DT36"]
        for key in ("delta_theta_react_eps_deg", "delta_theta_gap_eps_deg", "comp_only_base_deg", "comp_only_dt2_deg", "cum_D_coh_base", "cum_D_coh_dt2"):
            self.assertIn(key, dt36d)
        # Must serialize cleanly with allow_nan=False
        json.dumps(ev, allow_nan=False)

    def test_04_eval_supp_fail_closed_mutations(self) -> None:
        import coating_stage3a1_supp_runner as sr

        base = _load_sealed_base_receipts()

        # (a) DT36 > 3.0 deg fails G1-DT36
        s_a = _make_synthetic_supp_receipts(base)
        s_a["S3A1_C36_MU50_W3e3_SC05_DT2"]["theta_react_hold_free_end_deg"]["eps"] = 20.5
        ev_a = sr.evaluate_stage3a1_supp(s_a, base)
        self.assertFalse(ev_a["gates"]["G1-DT36"])
        self.assertEqual(ev_a["verdict"], "3A1_SUPP_HOLD")

        # (b) Bracket non-monotonic reversal (W5e4 ATTACHED, W7e4 SEPARATED) fails G1-BRACKET
        s_b = _make_synthetic_supp_receipts(base)
        s_b["S3A1_C36_MU50_W5e4_SC05"]["separation"]["outcome_category"] = "ATTACHED"
        s_b["S3A1_C36_MU50_W5e4_SC05"]["theta_react_hold_free_end_deg"] = {"eps_half": 10.0, "eps": 10.0, "eps_double": 10.0}
        s_b["S3A1_C36_MU50_W7e4_SC05"]["separation"]["outcome_category"] = "SEPARATED"
        s_b["S3A1_C36_MU50_W7e4_SC05"]["theta_react_hold_free_end_deg"] = {"eps_half": 0.0, "eps": 0.0, "eps_double": 0.0}
        ev_b = sr.evaluate_stage3a1_supp(s_b, base)
        self.assertFalse(ev_b["gates"]["G1-BRACKET"])
        self.assertEqual(ev_b["verdict"], "3A1_SUPP_HOLD")

        # (c) Wrong n_sub on W5e4 fails G1-SUPP-LEDGER
        s_c = _make_synthetic_supp_receipts(base)
        s_c["S3A1_C36_MU50_W5e4_SC05"]["adhesion"]["n_sub"] = 1
        ev_c = sr.evaluate_stage3a1_supp(s_c, base)
        self.assertFalse(ev_c["gates"]["G1-SUPP-LEDGER"])
        self.assertEqual(ev_c["verdict"], "3A1_SUPP_HOLD")

    def test_05_hit2_supp_block_check_and_bundle_sha256sum_c(self) -> None:
        """Closes COAT3A1-RES-P3-02 (no self-hash in SHA256SUMS.txt + sha256sum -c PASS) and P3-03 (os_cpu_count)."""
        import make_coating_stage3a1_supp_hit2_block as mk

        res = subprocess.run(
            [sys.executable, str(REPO / "scripts/make_coating_stage3a1_supp_hit2_block.py"), "--check"],
            cwd=str(REPO), capture_output=True, text=True,
        )
        self.assertEqual(res.returncode, 0, f"--check failed: {res.stdout}\n{res.stderr}")

        out_dir = REPO / "docs/reviews/coating_stage3a1_supp_hit2_20261210"
        sh_path = out_dir / "s3a1_supp_hit2.sh"
        blk_path = out_dir / "hit2_supp_block.txt"
        self.assertTrue(sh_path.is_file())
        self.assertTrue(blk_path.is_file())
        sh_bytes = sh_path.read_bytes()
        blk_bytes = blk_path.read_bytes()
        self.assertNotIn(b"\r", sh_bytes)
        self.assertNotIn(b"\r", blk_bytes)
        self.assertNotIn(b"!", blk_bytes)
        # bash -n lint (POSIX)
        if os.name == "posix":
            r_syn = subprocess.run(["bash", "-n", str(sh_path)], capture_output=True, text=True)
            self.assertEqual(r_syn.returncode, 0, r_syn.stderr)

            # Fake bundle E2E test verifying sha256sum -c SHA256SUMS.txt passes 100% (COAT3A1-RES-P3-02)
            with tempfile.TemporaryDirectory(prefix="s3a1_supp_e2e_") as td:
                td_p = Path(td)
                run_d = td_p / "run"
                out_d = run_d / "out"
                out_d.mkdir(parents=True)
                for aid in (
                    "S3A1_C36_MU50_W5e4_SC05",
                    "S3A1_C36_MU50_W7e4_SC05",
                    "S3A1_C36_MU50_W3e3_SC05_DT2",
                ):
                    (out_d / aid).mkdir()
                    (out_d / aid / "arm_receipt.json").write_text(json.dumps({"arm_id": aid}) + "\n", encoding="utf-8")
                (out_d / "stage3a1_supp_summary.json").write_text(json.dumps({"verdict": "3A1_SUPP_PASS"}) + "\n", encoding="utf-8")

                sh_copy = run_d / "s3a1_supp_hit2.sh"
                sh_copy.write_bytes(sh_bytes)
                sh_copy.chmod(sh_copy.stat().st_mode | stat.S_IXUSR)

                env = os.environ.copy()
                env["RUN_DIR"] = str(run_d)
                env["OUT_DIR"] = str(out_d)
                env["PY_VENV"] = sys.executable
                r_b = subprocess.run(["bash", str(sh_copy), "bundle"], env=env, capture_output=True, text=True)
                self.assertEqual(r_b.returncode, 0, f"bundle failed: {r_b.stdout}\n{r_b.stderr}")

                tgz = run_d / "stage3a1_supp_receipt.tgz"
                self.assertTrue(tgz.is_file())
                unpack = td_p / "unpack"
                unpack.mkdir()
                with tarfile.open(tgz, "r:gz") as tf:
                    tf.extractall(unpack, filter="data")
                # P3-02: SHA256SUMS.txt MUST NOT contain itself and sha256sum -c MUST PASS 100%!
                sums_txt = (unpack / "SHA256SUMS.txt").read_text(encoding="utf-8")
                self.assertNotIn("SHA256SUMS.txt", sums_txt)
                r_c = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS.txt"], cwd=str(unpack), capture_output=True, text=True)
                self.assertEqual(r_c.returncode, 0, f"sha256sum -c failed: {r_c.stderr}")
                # P3-03: env_hit2.json records both nproc and os_cpu_count
                env_j = json.loads((unpack / "env_hit2.json").read_text(encoding="utf-8"))
                self.assertIn("os_cpu_count", env_j)
                self.assertIn("nproc_count", env_j)
                self.assertGreaterEqual(int(env_j["os_cpu_count"]), 1)
        self.assertTrue(callable(mk.build_script_and_block))

    def test_06_eval_supp_hardening_nan_none_invalid_cat_and_standalone_ledger(self) -> None:
        """Tests-first hardening for SUPP3B-A-P2-01, SUPP3B-A-P2-02, SUPP3B-A-P3-01."""
        import coating_stage3a1_supp_runner as sr

        base = _load_sealed_base_receipts()

        # SUPP3B-A-P2-01: NaN in dt_eff, mu, sigma_c, w_ad must fail-closed (never pass) & JSON-safe
        for field in ("dt_eff", "mu", "sigma_c", "w_ad"):
            s_nan = _make_synthetic_supp_receipts(base)
            s_nan["S3A1_C36_MU50_W5e4_SC05"][field] = float("nan")
            ev = sr.evaluate_stage3a1_supp(s_nan, base)
            self.assertFalse(ev["gates"]["G1-SUPP-LEDGER"], f"NaN {field} must fail G1-SUPP-LEDGER")
            self.assertEqual(ev["verdict"], "3A1_SUPP_HOLD", f"NaN {field} must HOLD")
            json.dumps(ev, allow_nan=False)

        # SUPP3B-A-P2-01: min_j_bn=None and separation=None must fail-closed without crashing
        s_jbn = _make_synthetic_supp_receipts(base)
        s_jbn["S3A1_C36_MU50_W5e4_SC05"]["min_j_bn"] = None
        ev_jbn = sr.evaluate_stage3a1_supp(s_jbn, base)
        self.assertFalse(ev_jbn["gates"]["G1-SUPP-LEDGER"])
        self.assertEqual(ev_jbn["verdict"], "3A1_SUPP_HOLD")
        json.dumps(ev_jbn, allow_nan=False)

        s_sep = _make_synthetic_supp_receipts(base)
        s_sep["S3A1_C36_MU50_W5e4_SC05"]["separation"] = None
        ev_sep = sr.evaluate_stage3a1_supp(s_sep, base)
        self.assertFalse(ev_sep["gates"]["G1-BRACKET"])
        self.assertEqual(ev_sep["verdict"], "3A1_SUPP_HOLD")
        json.dumps(ev_sep, allow_nan=False)

        # SUPP3B-A-P2-02: outcome_category=None or unknown string must fail G1-BRACKET and G1-DT36
        for bad_cat in (None, "UNKNOWN_CAT"):
            s_cat = _make_synthetic_supp_receipts(base)
            s_cat["S3A1_C36_MU50_W5e4_SC05"]["separation"]["outcome_category"] = bad_cat
            ev_cat = sr.evaluate_stage3a1_supp(s_cat, base)
            self.assertFalse(ev_cat["gates"]["G1-BRACKET"], f"bad_cat={bad_cat!r} must fail G1-BRACKET")
            self.assertEqual(ev_cat["verdict"], "3A1_SUPP_HOLD")

            s_dt = _make_synthetic_supp_receipts(base)
            s_dt["S3A1_C36_MU50_W3e3_SC05_DT2"]["separation"]["outcome_category"] = bad_cat
            b_dt = copy.deepcopy(base)
            b_dt["S3A1_C36_MU50_W3e3_SC05"]["separation"]["outcome_category"] = bad_cat
            ev_dt = sr.evaluate_stage3a1_supp(s_dt, b_dt)
            self.assertFalse(ev_dt["gates"]["G1-DT36"], f"matching bad_cat={bad_cat!r} must fail G1-DT36")
            self.assertEqual(ev_dt["verdict"], "3A1_SUPP_HOLD")

        # SUPP3B-A-P3-01: CLI --evaluate-only without base_dir records standalone G1-SUPP-LEDGER
        supp = _make_synthetic_supp_receipts(base)
        with tempfile.TemporaryDirectory(prefix="s3a1_supp_nobase_") as td:
            td_p = Path(td)
            out_d = td_p / "out"
            empty_base = td_p / "empty_base"
            empty_base.mkdir()
            for aid, rec in supp.items():
                (out_d / aid).mkdir(parents=True)
                (out_d / aid / "arm_receipt.json").write_text(json.dumps(rec) + "\n", encoding="utf-8")
            r_cli = subprocess.run(
                [
                    sys.executable,
                    str(REPO / "scripts/coating_stage3a1_supp_runner.py"),
                    "--evaluate-only",
                    "--out", str(out_d),
                    "--base-dir", str(empty_base),
                    "--allow-no-git",
                ],
                cwd=str(REPO), capture_output=True, text=True,
            )
            self.assertEqual(r_cli.returncode, 0, r_cli.stderr)
            summ = json.loads((out_d / "stage3a1_supp_summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summ["verdict"], "PENDING_BASE_EVAL")
            self.assertIn("standalone_g1_supp_ledger", summ)
            self.assertTrue(summ["standalone_g1_supp_ledger"]["pass"])


if __name__ == "__main__":
    unittest.main()
