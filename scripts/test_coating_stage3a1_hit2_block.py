#!/usr/bin/env python3
"""Unit & isolated-sandbox tests for Coating Stage 3A-1 hit2 run block (0 remote calls, 0 production runs)."""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPTS = REPO / "scripts"
BLOCK_DIR = REPO / "docs" / "reviews" / "coating_stage3a1_hit2_20261209"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as s3a  # noqa: E402
import make_coating_stage3a1_hit2_block as mk  # noqa: E402


class TestCoatingStage3A1Hit2Block(unittest.TestCase):
    def test_01_generator_check_and_hygiene(self) -> None:
        """Generator --check passes, 18 pins match repo, and zero CRLF/bang/private leaks."""
        rc = mk.main(["--check"])
        self.assertEqual(rc, 0)
        for p in (BLOCK_DIR / "s3a1_hit2.sh", BLOCK_DIR / "hit2_block.txt", BLOCK_DIR / "README.md"):
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw, f"CR found in {p.name}")
            txt = raw.decode("utf-8")
            for forbidden in ("/home/", "/Users/", "C:\\Users\\"):
                self.assertNotIn(forbidden, txt, f"Hygiene hit {forbidden!r} in {p.name}")
            self.assertIsNone(re.search(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", txt), f"IP-like string in {p.name}")
            self.assertIsNone(re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", txt), f"Email-like string in {p.name}")

    @unittest.skipIf(sys.platform.startswith("win"), "POSIX bash sandbox test runs on Linux/WSL")
    def test_02_isolated_code_tgz_check_refuse_and_bundle(self) -> None:
        """End-to-end sandbox test of --make-code-tgz, check, start refusal, status, and sanitized bundle."""
        with tempfile.TemporaryDirectory() as td:
            td_p = Path(td)
            code_tgz = td_p / "stage3a1_code.tgz"
            self.assertEqual(mk.main(["--make-code-tgz", str(code_tgz)]), 0)
            self.assertTrue(code_tgz.is_file())

            run_dir = td_p / "run"
            code_root = run_dir / "code"
            out_dir = run_dir / "out"
            code_root.mkdir(parents=True, exist_ok=True)
            with tarfile.open(code_tgz, "r:gz") as tf:
                tf.extractall(code_root, filter="data")

            sh_path = BLOCK_DIR / "s3a1_hit2.sh"
            base_env = dict(os.environ)
            base_env.update({
                "RUN_DIR": str(run_dir),
                "CODE_ROOT": str(code_root),
                "OUT_DIR": str(out_dir),
                "MIN_FREE_GB": "1",
                "WORKERS": "4",
            })

            # 1. Missing PY_VENV -> fail-closed rc=2
            env_no_py = dict(base_env)
            env_no_py.pop("PY_VENV", None)
            p_nopy = subprocess.run(["bash", str(sh_path), "check"], capture_output=True, text=True, env=env_no_py, timeout=30)
            self.assertEqual(p_nopy.returncode, 2, p_nopy.stdout + p_nopy.stderr)
            self.assertIn("FAIL PY_VENV unset", p_nopy.stdout)

            # 2. Valid PY_VENV -> CHECK_OK rc=0
            env_ok = dict(base_env, PY_VENV=sys.executable)
            p_ok = subprocess.run(["bash", str(sh_path), "check"], capture_output=True, text=True, env=env_ok, timeout=60)
            self.assertEqual(p_ok.returncode, 0, p_ok.stdout + p_ok.stderr)
            self.assertIn("OK code sha256 pins: 18/18 matched", p_ok.stdout)
            self.assertIn("CHECK_OK arms=11", p_ok.stdout)

            # 3. start without flags or with only 1 flag -> refused rc=2
            p_s0 = subprocess.run(["bash", str(sh_path), "start"], capture_output=True, text=True, env=env_ok, timeout=30)
            self.assertEqual(p_s0.returncode, 2)
            self.assertIn("launch refused", p_s0.stdout)

            p_s1 = subprocess.run(
                ["bash", str(sh_path), "start", "--confirm-first-author-go"],
                capture_output=True, text=True, env=env_ok, timeout=30,
            )
            self.assertEqual(p_s1.returncode, 2)
            self.assertIn("launch refused", p_s1.stdout)

            # 4. status reports NOT_STARTED and 0/11
            p_st = subprocess.run(["bash", str(sh_path), "status"], capture_output=True, text=True, env=env_ok, timeout=30)
            self.assertEqual(p_st.returncode, 0)
            self.assertIn("state=NOT_STARTED", p_st.stdout)
            self.assertIn("arms_done=0/11", p_st.stdout)

            # 5. bundle with synthetic 11 receipts -> redacted tgz with 0 $HOME/$USER/PY_VENV leaks
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "stage3a1_summary.json").write_text('{"verdict":"SYNTHETIC"}\n', encoding="utf-8")
            (out_dir / "run.log").write_text(f"SECRET_LEAK {os.environ.get('HOME', '')} {sys.executable}\n", encoding="utf-8")
            for sp in s3a.build_stage3a1_specs():
                ad = out_dir / sp["arm_id"]
                ad.mkdir(parents=True, exist_ok=True)
                (ad / "arm_receipt.json").write_text(json.dumps({"arm_id": sp["arm_id"]}) + "\n", encoding="utf-8")

            p_bnd = subprocess.run(["bash", str(sh_path), "bundle"], capture_output=True, text=True, env=env_ok, timeout=30)
            self.assertEqual(p_bnd.returncode, 0, p_bnd.stdout + p_bnd.stderr)
            self.assertIn("BUNDLED file=stage3a1_receipt.tgz arms=11", p_bnd.stdout)
            rec_tgz = run_dir / "stage3a1_receipt.tgz"
            self.assertTrue(rec_tgz.is_file())
            with tarfile.open(rec_tgz, "r:gz") as tf:
                names = sorted(m.name.lstrip("./") for m in tf.getmembers() if m.isfile())
                self.assertEqual(len(names), 14)  # 11 arm_receipt + summary + env_hit2 + SHA256SUMS
                self.assertNotIn("run.log", names)
                for m in tf.getmembers():
                    if m.isfile():
                        content = tf.extractfile(m).read().decode("utf-8")
                        self.assertNotIn("SECRET_LEAK", content)
                        if os.environ.get("HOME"):
                            self.assertNotIn(os.environ["HOME"], content)
                        self.assertNotIn(sys.executable, content)


if __name__ == "__main__":
    unittest.main()
