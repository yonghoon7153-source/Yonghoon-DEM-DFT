#!/usr/bin/env python3
"""REQ03B rerun — ibb cpu-60 paste block tests (fake HOME · fake squeue / sbatch / sacct · fake LAMMPS).

    python3 scripts/test_req03b_rerun_ibb_block.py            # all tests
    python3 scripts/test_req03b_rerun_ibb_block.py --selftest # same (inventory entry point)

No server, no LAMMPS, no measured values.  The committed block must refuse the fake inputs (pins = the real
binary · ZIP).  A test build of the same block (pins = the fake binary · a synthetic ZIP and dt pin · container
python/numpy · `--smoke-test`) must pass `check`, submit exactly once on `start`, run the job inside the fake
sbatch, refuse a second `start`, and keep the job log free of measured values.
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

_THIS_DIR = Path(__file__).resolve().parent
ROOT = _THIS_DIR.parent
sys.path.insert(0, str(_THIS_DIR))

import numpy as np  # noqa: E402

import make_req03b_rerun_ibb_block as mkb  # noqa: E402
import test_req03b_rerun_runner as T  # noqa: E402

BANG = chr(33)
BLOCK = mkb.BLOCK_PATH
RUNDIR = "req03b_rerun_20261209"


class TestBlockStatic(unittest.TestCase):
    def test_block_in_sync(self):
        r = subprocess.run([sys.executable, "-B", str(_THIS_DIR / "make_req03b_rerun_ibb_block.py"), "--check"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_block_shape_and_pins(self):
        txt = BLOCK.read_text(encoding="utf-8")
        self.assertTrue(txt.startswith("set +H\n"))
        self.assertNotIn(BANG, txt)
        self.assertNotIn("\t", txt)
        self.assertNotIn("\r", txt)
        self.assertTrue(txt.endswith("\n"))
        plain = mkb.block_without_payloads(txt)
        for pat in mkb._PRIVATE:
            self.assertIsNone(re.search(pat, plain, re.I), pat)
        job = mkb.extract_job_script(txt)
        for need in ("#SBATCH --partition=cpu", "#SBATCH --qos=cpu-60", "#SBATCH --job-name=rr_req03b", "#SBATCH -N 1",
                     "QOS_CPU_MAX=60", "squeue -h -u", "sinfo -p cpu", "watch -n 30", "fixture_no_engpot",
                     "--rerun-record", "--aux-zeta0", "--grammar-fixture",
                     f"LMP_SHA={mkb.LMP_SHA}", f"ZIP_SHA={mkb.ZIP_SHA}", "MIN_FREE_GB=60"):
            self.assertIn(need, job, need)
        m = re.search(r"#SBATCH --cpus-per-task=(\d+)", job)
        self.assertTrue(m and int(m.group(1)) == 16)
        self.assertIn("NEED_CPU=16", job)
        self.assertEqual(job.count("sbatch --parsable"), 1, "only do_start may submit")
        self.assertNotIn("--smoke-test", job)
        self.assertIn(hashlib.sha256(mkb.DT_PIN.read_bytes()).hexdigest(), job)
        self.assertEqual(mkb.extract_payload(txt, mkb.DELIMS[1]), mkb.RUNNER.read_bytes())
        self.assertEqual(mkb.extract_payload(txt, mkb.DELIMS[2]), mkb.MAPPING.read_bytes())
        self.assertEqual(mkb.extract_payload(txt, mkb.DELIMS[3]), mkb.DT_PIN.read_bytes())
        gate = txt.rstrip("\n").splitlines()[-1]
        self.assertTrue(gate.startswith("if "))
        self.assertIn(hashlib.md5(job.encode("utf-8")).hexdigest(), gate)
        for data in (mkb.RUNNER.read_bytes(), mkb.MAPPING.read_bytes(), mkb.DT_PIN.read_bytes()):
            self.assertIn(hashlib.md5(data).hexdigest(), gate)
        self.assertIn("rr_job.sh check;", gate)
        self.assertNotIn("start", gate)


def _fake_bin(folder: Path, *, squeue_out: str = "", squeue_rc: int = 0, sinfo_rc: int = 0) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    scripts = {
        "squeue": f"#{BANG}/bin/bash\nprintf '%s\\n' '{squeue_out}'\nexit {squeue_rc}\n",
        "sinfo": f"#{BANG}/bin/bash\necho 'cpu up 7-00:00:00 2 idle 0/64/0/64'\nexit {sinfo_rc}\n",
        "sbatch": (f"#{BANG}/bin/bash\n"
                   "echo \"$@\" >> \"$HOME/sbatch_calls.txt\"\n"
                   "script=\"\"; for a in \"$@\"; do case \"$a\" in --*) ;; *) if [ -z \"$script\" ]; then script=$a; fi;; esac; done\n"
                   "mkdir -p logs\n"
                   "SLURM_JOB_ID=424242 bash \"$script\" job > logs/rr_req03b_424242.out 2>&1\n"
                   "echo 424242\n"),
        "sacct": f"#{BANG}/bin/bash\necho '424242|COMPLETED|0:0|00:01:00'\n",
    }
    for name, body in scripts.items():
        p = folder / name
        p.write_text(body)
        p.chmod(p.stat().st_mode | stat.S_IXUSR)
    return folder


class TestBlockFakeSlurm(unittest.TestCase):
    def setUp(self):
        self.home = Path(tempfile.mkdtemp(prefix="rr_home_"))
        self.inp = T.make_rerun_inputs(self.home / "_inputs")
        run = self.home / RUNDIR
        (run / "bin").mkdir(parents=True)
        (run / "in").mkdir(parents=True)
        lmp = T.write_fake_lmp(self.home / "_fakelmp")
        shutil.copy(lmp, run / "bin" / "lmp_serial")
        (run / "bin" / "lmp_serial").chmod(0o755)
        shutil.copy(self.inp["zip"], run / "in" / "AGY_REQ03B-TRACES-1208.zip")
        venv = self.home / "gpu-venv" / "bin"
        venv.mkdir(parents=True)
        (venv / "python").symlink_to(sys.executable)
        self.scen = self.home / "_scenario.json"
        import json
        self.scen.write_text(json.dumps(T.default_scenario(T.make_lattice_geom())))
        self.lmp_sha = hashlib.sha256((run / "bin" / "lmp_serial").read_bytes()).hexdigest()

    def tearDown(self):
        shutil.rmtree(self.home, ignore_errors=True)

    def _env(self, **kw) -> dict:
        fb = _fake_bin(self.home / "_fakebin", **kw)
        env = dict(os.environ)
        env.update(HOME=str(self.home), USER="tester", PATH=f"{fb}:{env.get('PATH', '')}",
                   FAKE_LMP_SCENARIO=str(self.scen))
        env.pop("FAKE_LMP_CAPTURE", None)
        return env

    def _paste(self, text: str, env: dict):
        p = self.home / "_block.txt"
        p.write_text(text, encoding="utf-8")
        return subprocess.run(["bash", str(p)], capture_output=True, text=True, env=env, cwd=self.home, timeout=900)

    def _tool(self, sub: str, env: dict):
        return subprocess.run(["bash", str(self.home / RUNDIR / "rr_job.sh"), sub], capture_output=True, text=True,
                              env=env, cwd=self.home, timeout=900)

    def _test_block(self, **kw) -> str:
        o = dict(lmp_sha=self.lmp_sha, zip_sha=self.inp["zip_sha"], dt_path=str(self.inp["dt"]),
                 exp_python_prefix="%d.%d." % sys.version_info[:2], exp_numpy=np.__version__, extra="--smoke-test",
                 min_free_gb=0.001)
        o.update(kw)
        return mkb.build_block(test_overrides=o)

    def _calls(self) -> int:
        p = self.home / "sbatch_calls.txt"
        return len(p.read_text().strip().splitlines()) if p.exists() else 0

    def test_committed_block_refuses_fake_inputs(self):
        env = self._env()
        r = self._paste(BLOCK.read_text(encoding="utf-8"), env)
        self.assertIn("점검 실패", r.stdout, r.stdout + r.stderr)
        self.assertIn("PREFLIGHT STOP code=lmp_sha256_mismatch", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)
        r2 = self._tool("start", env)
        self.assertNotEqual(r2.returncode, 0)
        self.assertEqual(self._calls(), 0)

    def test_check_start_job_status_bundle(self):
        env = self._env()
        r = self._paste(self._test_block(), env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("점검 통과", r.stdout, r.stdout)
        self.assertEqual(self._calls(), 0, "check must not submit")
        r2 = self._tool("start", env)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(self._calls(), 1)
        out = self.home / RUNDIR / "out"
        self.assertTrue((out / "registered" / "RERUN_DONE.json").is_file(), r2.stdout)
        log = (self.home / RUNDIR / "logs" / "rr_req03b_424242.out").read_text()
        self.assertIn("=== RR_REQ03B_RC=0 ===", log)
        self.assertIn("=== RERUN COMPLETE main 5/5 aux 2/2 failed 0", log)
        self.assertNotIn(" E=", log)
        self.assertNotIn("sig_pk", log)
        self.assertNotIn("lateral", log.lower().replace("lateral_rows", ""), "no lateral verdict counts in the log")
        r3 = self._tool("start", env)
        self.assertNotEqual(r3.returncode, 0)
        self.assertIn("RERUN_DONE.json", r3.stdout)
        self.assertEqual(self._calls(), 1, "a finished rerun must not be submitted again")
        r4 = self._tool("bundle", env)
        self.assertEqual(r4.returncode, 0, r4.stdout + r4.stderr)
        tgz = self.home / RUNDIR / "rr_receipt.tgz"
        with tarfile.open(tgz) as tf:
            names = tf.getnames()
        self.assertTrue(any(n.endswith("registered/RERUN_DONE.json") for n in names))
        self.assertTrue(any(n.endswith("S101_Cmean_A1.json") for n in names))
        self.assertTrue(any(n.endswith("raw/S101_Cmean_A1/SHA256SUMS") for n in names))
        self.assertTrue(any(n.endswith("raw/S101_Cmean_A1/lateral_rows.csv") for n in names))
        self.assertFalse(any(n.startswith(("raw/S101", "./raw/S101")) and n.endswith(".dump.gz") for n in names),
                         "raw dumps of the runs stay on ibb")
        r5 = self._tool("status", env)
        self.assertIn("끝 표지 RERUN_DONE.json sha256", r5.stdout)
        self.assertIn("완료 주 5/5 · 보조 2/2 · 실패 0", r5.stdout)
        self.assertIn("dt_pin_check", r5.stdout)
        self.assertIn("grammar_fixture", r5.stdout)
        self.assertIn("SHA256SUMS", r5.stdout)
        self.assertIn("watch -n 30", r5.stdout)
        self.assertIn("<PORT>", r5.stdout)
        self.assertIsNone(re.search(r"\d\.\d{4,}", r5.stdout), "status must not print measured values")

    def test_bundle_includes_fixture_no_engpot_and_excludes_raw_logs(self):
        # SELF-230 + REQ03B-RR-P2-02 + REQ03B-RR-P1-01 fallback end-to-end through ibb block
        import json
        self.scen.write_text(json.dumps(T.default_scenario(T.make_lattice_geom(), pbc_engpot_bug=True)))
        env = self._env()
        r = self._paste(self._test_block(), env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r2 = self._tool("start", env)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertIn("watch -n 30", r2.stdout)
        r4 = self._tool("bundle", env)
        self.assertEqual(r4.returncode, 0, r4.stdout + r4.stderr)
        tgz = self.home / RUNDIR / "rr_receipt.tgz"
        with tarfile.open(tgz) as tf:
            names = tf.getnames()
        self.assertTrue(any(n.endswith("fixture/grammar_fixture_result.json") for n in names), names)
        self.assertTrue(any(n.endswith("fixture_no_engpot/grammar_fixture_result.json") for n in names), names)
        self.assertFalse(any("fixture" in n and (n.endswith(".dump.gz") or n.endswith("stdout.txt") or n.endswith("in.pellet"))
                             for n in names), "must not bundle raw fixture logs/dumps")
        self.assertTrue(any(n.endswith("registered/node_env.json") for n in names), names)

    def test_sinfo_failure_blocks_submission(self):
        env = self._env(sinfo_rc=1)
        r = self._paste(self._test_block(), env)
        self.assertIn("sinfo 실패", r.stdout)
        self.assertNotEqual(self._tool("start", env).returncode, 0)
        self.assertEqual(self._calls(), 0)

    def test_same_name_job_blocks_submission(self):
        env = self._env(squeue_out="1|rr_req03b|RUNNING|cpu-60|16")
        r = self._paste(self._test_block(), env)
        self.assertIn("같은 이름 잡 (rr_req03b) 이 큐에 있음", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)
        self.assertNotEqual(self._tool("start", env).returncode, 0)
        self.assertEqual(self._calls(), 0)

    def test_squeue_failure_is_not_an_empty_queue(self):
        env = self._env(squeue_rc=1)
        r = self._paste(self._test_block(), env)
        self.assertIn("squeue 실패", r.stdout)
        self.assertNotEqual(self._tool("start", env).returncode, 0)
        self.assertEqual(self._calls(), 0)

    def test_cpu60_budget(self):
        env = self._env(squeue_out="7|other_job|RUNNING|cpu-60|50")
        r = self._paste(self._test_block(), env)
        self.assertIn("계정 CPU 자리 없음", r.stdout)
        self.assertNotEqual(self._tool("start", env).returncode, 0)
        self.assertEqual(self._calls(), 0)
        env2 = self._env(squeue_out="8|other_job|RUNNING|rtx3090-5|50")
        r2 = self._paste(self._test_block(), env2)
        self.assertIn("점검 통과", r2.stdout, "another qos does not count against cpu-60")

    def test_missing_binary_and_zip_are_reported(self):
        (self.home / RUNDIR / "bin" / "lmp_serial").unlink()
        (self.home / RUNDIR / "in" / "AGY_REQ03B-TRACES-1208.zip").unlink()
        env = self._env()
        r = self._paste(self._test_block(), env)
        self.assertIn("bin/lmp_serial 없음", r.stdout)
        self.assertIn("AGY_REQ03B-TRACES-1208.zip 없음", r.stdout)
        self.assertNotIn("점검 통과", r.stdout)

    def test_broken_paste_does_nothing(self):
        env = self._env()
        txt = self._test_block()
        self.assertIn("#SBATCH --qos=cpu-60\n", txt)
        r = self._paste(txt.replace("#SBATCH --qos=cpu-60\n", "#SBATCH --qos=cpu-61\n", 1), env)
        self.assertIn("붙여넣기가 깨짐", r.stdout)
        self.assertNotIn("점검", r.stdout.replace("붙여넣기가 깨짐", ""))
        self.assertEqual(self._calls(), 0)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv = [a for a in sys.argv if a != "--selftest"]
    unittest.main(verbosity=1)
