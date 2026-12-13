#!/usr/bin/env python3
"""Tests-first suite for de-identified Wave 1G runner & paste block (w1g_run.sh / w1g_block.txt).

Covers:
  - Block lint & generator sync (--check), zero bang/TAB/CR, bash -n syntax check.
  - Zero host alias, account, IP, or private path leaks across script, block, and fake-Slurm bundle.
  - Fake-Slurm end-to-end:
      1. check passes on clean cluster + assigned-device free VRAM >= 16384 MiB (12c)
      2. check refuses malformed squeue/sinfo or rc!=0 (fail-closed)
      3. check refuses GPU quota > 5 or CPU quota > 100
      4. check refuses assigned GPU 1 with 6144 MiB free even when GPU 0 has 22528 MiB free (W1G-06!)
      5. start-stage1 refuses without --confirm-first-author-go
      6. start-stage1 submits 2-GPU or 3-GPU LPT sbatch with --time=36:00:00 and CUDA_VISIBLE_DEVICES binding
      7. bundle verifies SHA256SUMS (self-excluded), neutral tar owner, and runs full hygiene check
         (rejecting alias in log or filename!)
      8. post-cpu-check refuses when W1G-02 RAM preflight fails (rc=2 REFUSED_INSUFFICIENT_RAM)
"""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parent
REPO = SCRIPTS.parent
BLOCK_DIR = REPO / "docs" / "reviews" / "suyoung_3d_wave1g_10c12c_conv_20261211"
RUN_SH = BLOCK_DIR / "w1g_run.sh"
BLOCK_TXT = BLOCK_DIR / "w1g_block.txt"
MAKER = SCRIPTS / "make_suyoung_3d_wave1g_block.py"

def _build_forbidden_alias_re() -> re.Pattern[str]:
    # Assembled programmatically so the test suite itself contains zero literal forbidden aliases/paths.
    nb = r"(?<![A-Za-z0-9])"
    na = r"(?![A-Za-z0-9])"
    toks = [
        r"C:\\" + "Users",
        "/" + "home/",
        "".join(("y", "ong", "hoon")),
        nb + "".join(("b", "m", "l")) + na,
        nb + "".join(("i", "b", "b")) + na,
        nb + "".join(("h", "i", "t", "2")) + na,
        nb + "".join(("k", "g", "y")) + na,
        nb + "".join(("g", "a", "b", "i", "a")) + na,
        r"166\." + r"104\.",
        r"121\." + r"78\.",
    ]
    return re.compile("(" + "|".join(toks) + ")", re.IGNORECASE)


FORBIDDEN_ALIAS_RE = _build_forbidden_alias_re()


def _write_exec(path: Path, text: str) -> None:
    path.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


class TestWave1GDeidentifiedBlock(unittest.TestCase):
    def test_01_maker_check_sync_and_hygiene_zero_aliases(self):
        self.assertTrue(MAKER.is_file(), "make_suyoung_3d_wave1g_block.py missing")
        self.assertTrue(RUN_SH.is_file(), "w1g_run.sh missing")
        self.assertTrue(BLOCK_TXT.is_file(), "w1g_block.txt missing")

        res = subprocess.run([sys.executable, str(MAKER), "--check"], capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, f"--check failed:\n{res.stdout}\n{res.stderr}")

        for fp in (MAKER, RUN_SH, BLOCK_TXT):
            raw = fp.read_bytes()
            self.assertNotIn(b"\r", raw, f"CR found in {fp.name}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM found in {fp.name}")
            txt = raw.decode("utf-8")
            m = FORBIDDEN_ALIAS_RE.search(txt)
            self.assertIsNone(m, f"Forbidden alias/path in {fp.name}: {m.group(0) if m else ''}")

    @unittest.skipIf(sys.platform.startswith("win"), "Fake-Slurm bash execution runs on POSIX/WSL")
    def test_02_fake_slurm_check_vram_start_bundle_and_hygiene(self):
        with tempfile.TemporaryDirectory(prefix="w1g_fakeslurm_") as td:
            tmp = Path(td)
            fbin = tmp / "fbin"
            fbin.mkdir()
            run_dir = tmp / "run_w1g"
            code_root = run_dir / "code"
            out_dir = run_dir / "out"
            run_dir.mkdir()

            # Build real code tarball via maker --make-code-tgz and extract into code_root
            tgz_code = tmp / "w1g_code.tgz"
            r_mk = subprocess.run([sys.executable, str(MAKER), "--make-code-tgz", str(tgz_code)], capture_output=True, text=True)
            self.assertEqual(r_mk.returncode, 0, r_mk.stdout + r_mk.stderr)
            code_root.mkdir(parents=True)
            with tarfile.open(tgz_code, "r:gz") as tf:
                # Verify neutral owner 0:0
                for m in tf.getmembers():
                    self.assertEqual(m.uid, 0)
                    self.assertEqual(m.gid, 0)
                if sys.version_info >= (3, 12):
                    tf.extractall(code_root, filter="data")
                else:
                    tf.extractall(code_root)

            shutil.copy2(RUN_SH, run_dir / "w1g_run.sh")
            (run_dir / "w1g_run.sh").chmod(0o755)

            # Fake Slurm & nvidia-smi tools
            _write_exec(fbin / "sinfo", """#!/bin/bash
if [ "${FAKE_SINFO_FAIL:-0}" = "1" ]; then exit 1; fi
echo "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"
""")
            _write_exec(fbin / "squeue", """#!/bin/bash
if [ "${FAKE_SQUEUE_FAIL:-0}" = "1" ]; then exit 1; fi
if [ "${FAKE_SQUEUE_GARBAGE:-0}" = "1" ]; then echo "corrupted line without count"; exit 0; fi
if echo "$*" | grep -q -- "-n "; then
  exit 0
fi
echo "${FAKE_SQUEUE_QUOTA:-rtx3090-5 12 gres/gpu:rtx3090=2}"
""")
            _write_exec(fbin / "sbatch", f"""#!/bin/bash
echo "$@" > "{tmp}/sbatch_args.txt"
cat "${{@: -1}}" > "{tmp}/submitted.sbatch"
echo "990001"
""")
            _write_exec(fbin / "nvidia-smi", """#!/bin/bash
if [ "${FAKE_NVSMI_LOW_GPU1:-0}" = "1" ]; then
  echo "0, GPU-aaa, 24576, 22528"
  echo "1, GPU-bbb, 24576, 6144"
else
  echo "0, GPU-aaa, 24576, 22528"
  echo "1, GPU-bbb, 24576, 22000"
  echo "2, GPU-ccc, 24576, 21500"
fi
""")

            base_env = os.environ.copy()
            base_env["PATH"] = f"{fbin}:{base_env['PATH']}"
            base_env["RUN_DIR"] = str(run_dir)
            base_env["CODE_ROOT"] = str(code_root)
            base_env["OUT_DIR"] = str(out_dir)
            base_env["PY_VENV"] = sys.executable
            base_env["GPU_LANES"] = "2"
            base_env["ASSIGNED_GPU_IDS"] = "0,1"

            # 1. Clean check passes
            r1 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "check"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertIn("CHECK_OK", r1.stdout)

            # 2. Malformed squeue fails closed
            e_badq = dict(base_env, FAKE_SQUEUE_GARBAGE="1")
            r2 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "check"], env=e_badq, capture_output=True, text=True)
            self.assertNotEqual(r2.returncode, 0)

            # 3. GPU quota exceeded (4 used + 2 req > 5) fails closed
            e_gpu = dict(base_env, FAKE_SQUEUE_QUOTA="rtx3090-5 16 gres/gpu:rtx3090=4")
            r3 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "check"], env=e_gpu, capture_output=True, text=True)
            self.assertNotEqual(r3.returncode, 0)

            # 4. W1G-06: assigned GPU 1 has 6144 MiB (< 16384 MiB) even though GPU 0 has 22528 MiB -> REFUSED!
            e_low1 = dict(base_env, FAKE_NVSMI_LOW_GPU1="1")
            r4 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "check"], env=e_low1, capture_output=True, text=True)
            self.assertNotEqual(r4.returncode, 0, r4.stdout + r4.stderr)
            self.assertIn("REFUSED_INSUFFICIENT_VRAM", r4.stdout + r4.stderr)

            # 5. start-stage1 refuses without --confirm-first-author-go
            r5 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage1"], env=base_env, capture_output=True, text=True)
            self.assertNotEqual(r5.returncode, 0)

            # 6. start-stage1 with --confirm-first-author-go generates valid 36h sbatch binding CUDA_VISIBLE_DEVICES
            r6 = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "start-stage1", "--confirm-first-author-go"],
                env=base_env, capture_output=True, text=True,
            )
            self.assertEqual(r6.returncode, 0, r6.stdout + r6.stderr)
            sb_txt = (tmp / "submitted.sbatch").read_text(encoding="utf-8")
            self.assertIn("--time=36:00:00", sb_txt)
            self.assertIn("--mem=96G", sb_txt)
            self.assertIn("CUDA_VISIBLE_DEVICES", sb_txt)
            self.assertIsNone(FORBIDDEN_ALIAS_RE.search(sb_txt))

            # 7. bundle on clean complete Stage 1 outputs passes SHA256SUMS + hygiene; alias leak fails closed!
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "done").mkdir(parents=True, exist_ok=True)
            for arm in ("w1g_m3_mu25_v0025_12c_s101", "w1g_m3_mu25_v0025_10c_s202", "w1g_m3_mu25_v0025_12c_s202"):
                npz_b = b"synthetic-npz-" + arm.encode("ascii")
                (out_dir / f"{arm}.npz").write_bytes(npz_b)
                npz_sha = hashlib.sha256(npz_b).hexdigest()
                j_txt = '{"name":"' + arm + '","physics_result":false,"state_npz_sha256":"' + npz_sha + '"}\n'
                (out_dir / f"{arm}.json").write_text(j_txt, encoding="utf-8", newline="\n")
                j_sha = hashlib.sha256(j_txt.encode("utf-8")).hexdigest()
                (out_dir / "done" / f"{arm}.done").write_text(
                    f"arm={arm}\nlane=0\nrc=0\nwall_s=1\nru_maxrss_kb=1024\njson_sha256={j_sha}\nnpz_bytes={len(npz_b)}\nnpz_sha256={npz_sha}\n",
                    encoding="utf-8", newline="\n",
                )
            r7 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r7.returncode, 0, r7.stdout + r7.stderr)
            self.assertIn("BUNDLED_OK", r7.stdout)

            # Inject forbidden alias into a log file -> bundle MUST fail closed!
            bad_host = "".join(("i", "b", "b")) + "-master"
            (out_dir / "lane0.log").write_text(f"leaked host {bad_host}\n", encoding="utf-8", newline="\n")
            r7_bad = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=base_env, capture_output=True, text=True)
            self.assertNotEqual(r7_bad.returncode, 0)
            (out_dir / "lane0.log").unlink()

            # 8. post-cpu-check refuses when W1G-02 RAM preflight fails (rc=2 REFUSED_INSUFFICIENT_RAM)
            gib = 1024 ** 3
            e_lowram = dict(
                base_env,
                W1G_OVERRIDE_HOST_AVAIL_BYTES=str(80 * gib),
                W1G_OVERRIDE_CGROUP_AVAIL_BYTES=str(64 * gib),
                W1G_OVERRIDE_SLURM_LIMIT_BYTES=str(64 * gib),
                W1G_OVERRIDE_RSS_BYTES=str(2 * gib),
                W1G_OVERRIDE_RLIMIT_AS_BYTES=str(50 * gib),
                W1G_OVERRIDE_VMSIZE_BYTES=str(36 * gib),
            )
            r8 = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "post-cpu-check", "12c_layer2"],
                env=e_lowram, capture_output=True, text=True,
            )
            self.assertEqual(r8.returncode, 2, r8.stdout + r8.stderr)
            self.assertIn("REFUSED_INSUFFICIENT_RAM", r8.stdout + r8.stderr)

            # 9. W1GT-08: start-stage2 MUST refuse when --stage1-verdict is omitted OR SCIENTIFIC_HOLD, and allow GO/GO!
            r9a = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-first-author-go"],
                env=base_env, capture_output=True, text=True,
            )
            self.assertNotEqual(r9a.returncode, 0)
            r9_omit = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go"],
                env=base_env, capture_output=True, text=True,
            )
            self.assertEqual(r9_omit.returncode, 2, r9_omit.stdout + r9_omit.stderr)
            s1_hold = tmp / "s1_hold.json"
            s1_hold.write_text('{"mechanical_verdict":"GO","transport_verdict":"SCIENTIFIC_HOLD","stage2_eligible":false}\n', encoding="utf-8", newline="\n")
            r9b = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(s1_hold)],
                env=base_env, capture_output=True, text=True,
            )
            self.assertNotEqual(r9b.returncode, 0)
            s1_go = tmp / "s1_go.json"
            s1_go.write_text(
                '{"gate":"EVAL_W1G_REFINE_10C_12C","stage":1,"label":"DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014",'
                '"physics_result":false,"stage3_go":false,"three_dimensional_go":false,'
                '"z_alignment_tested":false,"contact_area_role":"diagnostic_only","contact_area_gated":false,"auto_rerun_on_recontact":false,'
                '"mechanical_verdict":"GO","transport_verdict":"GO","stage2_eligible":true,'
                '"g0_evidence_errors":[],"tech_reasons":[],"mech_reasons":[],"transport_reasons":[],'
                '"seeds":{"s101":{"seed_tag":"s101","mechanical_verdict":"GO","transport_verdict":"GO","tech_reasons":[],"mech_reasons":[],"transport_reasons":[]},'
                '"s202":{"seed_tag":"s202","mechanical_verdict":"GO","transport_verdict":"GO","tech_reasons":[],"mech_reasons":[],"transport_reasons":[]}}}\n',
                encoding="utf-8", newline="\n",
            )
            r9c = subprocess.run(
                ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(s1_go)],
                env=base_env, capture_output=True, text=True,
            )
            self.assertEqual(r9c.returncode, 0, r9c.stdout + r9c.stderr)
            self.assertIn("SUBMITTED_STAGE2", r9c.stdout)

            # 10. bash -n syntax validation on BOTH generated sbatch files + paste-block md5 E2E execution
            for sb in (run_dir / "w1g_stage1.sbatch", run_dir / "w1g_stage2.sbatch"):
                self.assertTrue(sb.is_file(), f"Missing {sb.name}")
                r_syn = subprocess.run(["bash", "-n", str(sb)], capture_output=True, text=True)
                self.assertEqual(r_syn.returncode, 0, f"bash -n failed on {sb.name}: {r_syn.stderr}")
                self.assertIsNone(FORBIDDEN_ALIAS_RE.search(sb.read_text(encoding="utf-8")))

            paste_dir = tmp / "pasted_run"
            shutil.copytree(code_root, paste_dir / "code")
            e_paste = dict(base_env, RUN_DIR=str(paste_dir), CODE_ROOT=str(paste_dir / "code"), OUT_DIR=str(paste_dir / "out"))
            r_paste = subprocess.run(["bash", str(BLOCK_TXT)], env=e_paste, capture_output=True, text=True)
            self.assertEqual(r_paste.returncode, 0, r_paste.stdout + r_paste.stderr)
            self.assertIn("CHECK_OK", r_paste.stdout)
            self.assertNotIn("PASTE_CORRUPTED", r_paste.stdout)

    @unittest.skipIf(sys.platform.startswith("win"), "Fake-Slurm bash execution runs on POSIX/WSL")
    def test_03_w1gt07_failed_producer_resume_strict_bundle_and_w1gt05_row0_guard(self):
        """W1GT-07 & W1GT-05: Failed producer propagates non-zero rc, writes 0 .done, re-runs on resume, strict bundle refuses; GPU0 busy refuses before init."""
        with tempfile.TemporaryDirectory(prefix="w1g_w1gt07_") as td:
            tmp = Path(td)
            fbin = tmp / "fbin"
            fbin.mkdir()
            run_dir = tmp / "run_w1g"
            code_root = run_dir / "code"
            fail_out = tmp / "fail_out"
            run_dir.mkdir()

            tgz_code = tmp / "w1g_code.tgz"
            r_mk = subprocess.run([sys.executable, str(MAKER), "--make-code-tgz", str(tgz_code)], capture_output=True, text=True)
            self.assertEqual(r_mk.returncode, 0, r_mk.stdout + r_mk.stderr)
            code_root.mkdir(parents=True)
            with tarfile.open(tgz_code, "r:gz") as tf:
                if sys.version_info >= (3, 12):
                    tf.extractall(code_root, filter="data")
                else:
                    tf.extractall(code_root)
            shutil.copy2(RUN_SH, run_dir / "w1g_run.sh")
            (run_dir / "w1g_run.sh").chmod(0o755)

            _write_exec(fbin / "sinfo", '#!/bin/bash\necho "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
            _write_exec(fbin / "squeue", '#!/bin/bash\ncase " $* " in *" -n "*) exit 0 ;; esac\necho "rtx3090-5 12 gres/gpu:rtx3090=2"\n')
            _write_exec(fbin / "sbatch", f'#!/bin/bash\necho "990002"\n')
            _write_exec(fbin / "nvidia-smi", """#!/bin/bash
if [ "${FAKE_NVSMI_LOW_GPU0:-0}" = "1" ]; then
  echo "0, GPU-aaa, 24576, 1024"
  echo "1, GPU-bbb, 24576, 22528"
  echo "2, GPU-ccc, 24576, 22528"
else
  echo "0, GPU-aaa, 24576, 22528"
  echo "1, GPU-bbb, 24576, 22528"
  echo "2, GPU-ccc, 24576, 22528"
fi
""")
            stub_prod = tmp / "stub_prod.py"
            _write_exec(stub_prod, """#!/usr/bin/env python3
import hashlib, json, os, sys
from pathlib import Path
args = sys.argv[1:]
if args[0] == "U10_UNIT":
    sys.exit(0)
if os.environ.get("STUB_FAIL") == "1":
    sys.exit(23)
nm = args[args.index("--name") + 1]
npz_b = b"ok-npz"
Path(args[args.index("--save-state") + 1]).write_bytes(npz_b)
Path(args[args.index("--out") + 1]).write_text(json.dumps({"name": nm, "physics_result": False, "state_npz_sha256": hashlib.sha256(npz_b).hexdigest()}) + "\\n")
""")
            pyshim = fbin / "pyshim"
            _write_exec(pyshim, f"""#!/bin/bash
if [ "$1" = "-" ]; then
  case "${{2:-}}" in
    */suyoung_3d_am_benchmark.py) shift 2; exec "{sys.executable}" - "{stub_prod}" "$@" ;;
  esac
fi
case "$1" in
  */suyoung_3d_am_benchmark.py) shift; exec "{sys.executable}" "{stub_prod}" "$@" ;;
esac
exec "{sys.executable}" "$@"
""")
            base_env = os.environ.copy()
            base_env["PATH"] = f"{fbin}:{base_env['PATH']}"
            base_env["RUN_DIR"] = str(run_dir)
            base_env["CODE_ROOT"] = str(code_root)
            base_env["OUT_DIR"] = str(fail_out)
            base_env["PY_VENV"] = str(pyshim)
            base_env["GPU_LANES"] = "2"
            base_env["ASSIGNED_GPU_IDS"] = "0,1"

            # W1GT-05 via runner check: assigned GPUs 1,2 have 22528 MiB free, but GPU 0 has 1024 MiB -> locked producer cap=2.0 GB < 8.373 GiB -> REFUSED!
            e_low0 = dict(base_env, ASSIGNED_GPU_IDS="1,2", FAKE_NVSMI_LOW_GPU0="1")
            r_low0 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "check"], env=e_low0, capture_output=True, text=True)
            self.assertNotEqual(r_low0.returncode, 0, r_low0.stdout + r_low0.stderr)
            self.assertIn("REFUSED_INSUFFICIENT_VRAM", r_low0.stdout + r_low0.stderr)

            # Generate stage1 sbatch via start-stage1
            r_st = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage1", "--confirm-first-author-go"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r_st.returncode, 0, r_st.stdout + r_st.stderr)

            # W1GT-07: Failed producer (rc=23, 0 JSON/NPZ) -> batch non-zero, no WAVE1G_STAGE_DONE, 0 .done, strict bundle rc=2!
            e_fail = dict(base_env, CUDA_VISIBLE_DEVICES="0,1", STUB_FAIL="1")
            r_bfail = subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=e_fail, capture_output=True, text=True)
            self.assertNotEqual(r_bfail.returncode, 0, r_bfail.stdout + r_bfail.stderr)
            self.assertNotIn("WAVE1G_STAGE_DONE", r_bfail.stdout)
            self.assertEqual(len(list((fail_out / "done").glob("*.done"))), 0)

            r_bnd_fail = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r_bnd_fail.returncode, 2, r_bnd_fail.stdout + r_bnd_fail.stderr)
            self.assertNotIn("BUNDLED_OK", r_bnd_fail.stdout)

            # Partial bundle subcommand explicitly tags partial_incomplete
            r_bnd_part = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle-partial"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r_bnd_part.returncode, 0, r_bnd_part.stdout + r_bnd_part.stderr)
            self.assertIn("BUNDLED_PARTIAL", r_bnd_part.stdout)

            # Resume with healthy producer MUST re-run all 3 arms and succeed!
            e_ok = dict(e_fail, STUB_FAIL="0")
            r_bres = subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=e_ok, capture_output=True, text=True)
            self.assertEqual(r_bres.returncode, 0, r_bres.stdout + r_bres.stderr)
            self.assertIn("WAVE1G_STAGE_DONE", r_bres.stdout)
            self.assertEqual(len(list((fail_out / "done").glob("*.done"))), 3)
            r_bnd_ok = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=base_env, capture_output=True, text=True)
            self.assertEqual(r_bnd_ok.returncode, 0, r_bnd_ok.stdout + r_bnd_ok.stderr)
            self.assertIn("BUNDLED_OK", r_bnd_ok.stdout)

    @unittest.skipIf(sys.platform.startswith("win"), "Fake-Slurm bash execution runs on POSIX/WSL")
    def test_04_w1gt2_c7_artifact_revalidation_and_c8_nested_seed_verdict_guard(self):
        """W1G-TOOLS2-1213: W1GT-07 post-completion corruption re-run & bundle refusal; W1GT-08 sub-seed HOLD & gate/stage refusal."""
        import json as _json
        with tempfile.TemporaryDirectory(prefix="w1g_w1gt2_") as td:
            tmp = Path(td)
            fbin = tmp / "fbin"
            fbin.mkdir()
            run_dir = tmp / "run_w1g"
            code_root = run_dir / "code"
            out_dir = tmp / "out_reval"
            run_dir.mkdir()

            tgz_code = tmp / "w1g_code.tgz"
            r_mk = subprocess.run([sys.executable, str(MAKER), "--make-code-tgz", str(tgz_code)], capture_output=True, text=True)
            self.assertEqual(r_mk.returncode, 0, r_mk.stdout + r_mk.stderr)
            code_root.mkdir(parents=True)
            with tarfile.open(tgz_code, "r:gz") as tf:
                if sys.version_info >= (3, 12):
                    tf.extractall(code_root, filter="data")
                else:
                    tf.extractall(code_root)
            shutil.copy2(RUN_SH, run_dir / "w1g_run.sh")
            (run_dir / "w1g_run.sh").chmod(0o755)

            sub_log = tmp / "subs.txt"
            call_log = tmp / "calls.txt"
            _write_exec(fbin / "sinfo", '#!/bin/bash\necho "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
            _write_exec(fbin / "squeue", '#!/bin/bash\ncase " $* " in *" -n "*) exit 0 ;; esac\necho "rtx3090-5 12 gres/gpu:rtx3090=2"\n')
            _write_exec(fbin / "sbatch", f'#!/bin/bash\necho "sub" >> "{sub_log}"\necho "990003"\n')
            _write_exec(fbin / "nvidia-smi", '#!/bin/bash\necho "0, GPU-a, 24576, 22528"\necho "1, GPU-b, 24576, 22528"\n')
            stub_prod = tmp / "stub_prod.py"
            _write_exec(stub_prod, f"""#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
args = sys.argv[1:]
if args[0] == "U10_UNIT": sys.exit(0)
nm = args[args.index("--name") + 1]
with open("{call_log}", "a") as cf: cf.write(nm + "\\n")
npz_b = (b"valid-npz-payload-" + nm.encode("ascii")) * 8
Path(args[args.index("--save-state") + 1]).write_bytes(npz_b)
Path(args[args.index("--out") + 1]).write_text(json.dumps({{"name": nm, "physics_result": False, "state_npz_sha256": hashlib.sha256(npz_b).hexdigest()}}) + "\\n")
""")
            pyshim = fbin / "pyshim"
            _write_exec(pyshim, f"""#!/bin/bash
if [ "$1" = "-" ]; then
  case "${{2:-}}" in */suyoung_3d_am_benchmark.py) shift 2; exec "{sys.executable}" - "{stub_prod}" "$@" ;; esac
fi
case "$1" in */suyoung_3d_am_benchmark.py) shift; exec "{sys.executable}" "{stub_prod}" "$@" ;; esac
exec "{sys.executable}" "$@"
""")
            env = dict(os.environ, PATH=f"{fbin}:{os.environ['PATH']}", RUN_DIR=str(run_dir), CODE_ROOT=str(code_root),
                       OUT_DIR=str(out_dir), PY_VENV=str(pyshim), GPU_LANES="2", ASSIGNED_GPU_IDS="0,1", CUDA_VISIBLE_DEVICES="0,1")
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage1", "--confirm-first-author-go"], env=env, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=env, capture_output=True).returncode, 0)
            self.assertEqual(len(call_log.read_text().splitlines()), 3)

            arm0 = "w1g_m3_mu25_v0025_12c_s101"
            npz_p = out_dir / f"{arm0}.npz"
            json_p = out_dir / f"{arm0}.json"
            raw_npz = npz_p.read_bytes()
            raw_json = json_p.read_bytes()

            # W1GT-07: Corrupt NPZ (1-bit flip, 1-byte truncate), corrupt JSON, or delete NPZ -> bundle rc=2 & resume re-runs ONLY corrupted arm!
            for mode in ("bitflip", "trunc1b", "json_mod", "npz_del"):
                if mode == "bitflip":
                    npz_p.write_bytes(bytes([raw_npz[0] ^ 1]) + raw_npz[1:])
                elif mode == "trunc1b":
                    npz_p.write_bytes(b"X")
                elif mode == "json_mod":
                    d = _json.loads(raw_json)
                    d["phi_deformed_j_load"] = 0.999
                    json_p.write_text(_json.dumps(d) + "\n", encoding="utf-8", newline="\n")
                elif mode == "npz_del":
                    npz_p.unlink()
                r_b = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
                self.assertEqual(r_b.returncode, 2, f"{mode}: bundle must refuse: {r_b.stdout + r_b.stderr}")
                n_before = len(call_log.read_text().splitlines())
                r_res = subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=env, capture_output=True, text=True)
                self.assertEqual(r_res.returncode, 0, r_res.stdout + r_res.stderr)
                self.assertEqual(len(call_log.read_text().splitlines()) - n_before, 1, f"{mode}: must re-run exactly 1 corrupted arm")
                r_bok = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
                self.assertEqual(r_bok.returncode, 0, f"{mode}: bundle after clean re-run failed: {r_bok.stdout + r_bok.stderr}")

            # W1GT-08: Nested sub-seed HOLD, g0_evidence_errors, wrong gate/stage -> rc=2 and 0 submissions!
            base_go = {
                "gate": "EVAL_W1G_REFINE_10C_12C", "stage": 1,
                "label": "DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014",
                "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                "z_alignment_tested": False, "contact_area_role": "diagnostic_only", "contact_area_gated": False, "auto_rerun_on_recontact": False,
                "mechanical_verdict": "GO", "transport_verdict": "GO", "stage2_eligible": True,
                "g0_evidence_errors": [], "tech_reasons": [], "mech_reasons": [], "transport_reasons": [],
                "seeds": {
                    "s101": {"seed_tag": "s101", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                    "s202": {"seed_tag": "s202", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                },
            }
            s_before = len(sub_log.read_text().splitlines())
            for tag, mutate in (
                ("nested_hold", lambda d: d["seeds"]["s202"].update({"transport_verdict": "SCIENTIFIC_HOLD"})),
                ("nested_reason", lambda d: d["seeds"]["s202"].update({"transport_reasons": ["s202:rel_tau2_geom16=0.100000>=0.1"]})),
                ("g0_err", lambda d: d.update({"g0_evidence_errors": ["missing"]})),
                ("wrong_gate", lambda d: d.update({"gate": "EVAL_W1G_SHIFT_10C"})),
                ("wrong_stage", lambda d: d.update({"stage": 2})),
                ("missing_s202", lambda d: d["seeds"].pop("s202")),
            ):
                cand = _json.loads(_json.dumps(base_go))
                mutate(cand)
                vp = tmp / f"bad_{tag}.json"
                vp.write_text(_json.dumps(cand) + "\n", encoding="utf-8", newline="\n")
                r_bad = subprocess.run(
                    ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(vp)],
                    env=env, capture_output=True, text=True,
                )
                self.assertEqual(r_bad.returncode, 2, f"{tag}: must refuse: {r_bad.stdout + r_bad.stderr}")
            self.assertEqual(len(sub_log.read_text().splitlines()), s_before)

    @unittest.skipIf(sys.platform.startswith("win"), "Fake-Slurm bash execution runs on POSIX/WSL")
    def test_05_w1gt3_mixed_six_arm_bundle_producer_digest_and_seed_tag_bool_stage(self):
        """W1G-TOOLS3-1213 regressions: W1GT-07 (mandatory producer state_npz_sha256 + 6-arm zero-unverified strict bundle) and W1GT-08 (seed_tag match + strict int stage)."""
        import json as _json
        with tempfile.TemporaryDirectory(prefix="w1g_w1gt3_") as td:
            tmp = Path(td)
            fbin = tmp / "fbin"
            fbin.mkdir()
            run_dir = tmp / "run_w1g"
            code_root = run_dir / "code"
            out_dir = tmp / "out_6arm"
            run_dir.mkdir()

            tgz_code = tmp / "w1g_code.tgz"
            r_mk = subprocess.run([sys.executable, str(MAKER), "--make-code-tgz", str(tgz_code)], capture_output=True, text=True)
            self.assertEqual(r_mk.returncode, 0, r_mk.stdout + r_mk.stderr)
            code_root.mkdir(parents=True)
            with tarfile.open(tgz_code, "r:gz") as tf:
                if sys.version_info >= (3, 12):
                    tf.extractall(code_root, filter="data")
                else:
                    tf.extractall(code_root)
            shutil.copy2(RUN_SH, run_dir / "w1g_run.sh")
            (run_dir / "w1g_run.sh").chmod(0o755)

            sub_log = tmp / "subs.txt"
            call_log = tmp / "calls.txt"
            _write_exec(fbin / "sinfo", '#!/bin/bash\necho "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
            _write_exec(fbin / "squeue", '#!/bin/bash\ncase " $* " in *" -n "*) exit 0 ;; esac\necho "rtx3090-5 12 gres/gpu:rtx3090=2"\n')
            _write_exec(fbin / "sbatch", f'#!/bin/bash\necho "sub" >> "{sub_log}"\necho "990004"\n')
            _write_exec(fbin / "nvidia-smi", '#!/bin/bash\necho "0, GPU-a, 24576, 22528"\necho "1, GPU-b, 24576, 22528"\n')
            stub_prod = tmp / "stub_prod.py"
            _write_exec(stub_prod, f"""#!/usr/bin/env python3
import hashlib, json, os, sys
from pathlib import Path
args = sys.argv[1:]
if args[0] == "U10_UNIT": sys.exit(0)
nm = args[args.index("--name") + 1]
with open("{call_log}", "a") as cf: cf.write(nm + "\\n")
npz_b = (b"valid-npz-6arm-" + nm.encode("ascii")) * 8
Path(args[args.index("--save-state") + 1]).write_bytes(npz_b)
rec = {{"name": nm, "physics_result": False, "state_npz_sha256": hashlib.sha256(npz_b).hexdigest()}}
mode = os.environ.get("DECL_MODE", "ok")
if mode == "missing": del rec["state_npz_sha256"]
elif mode == "null": rec["state_npz_sha256"] = None
elif mode == "wrong": rec["state_npz_sha256"] = "0" * 64
Path(args[args.index("--out") + 1]).write_text(json.dumps(rec) + "\\n")
""")
            pyshim = fbin / "pyshim"
            _write_exec(pyshim, f"""#!/bin/bash
if [ "$1" = "-" ]; then
  case "${{2:-}}" in */suyoung_3d_am_benchmark.py) shift 2; exec "{sys.executable}" - "{stub_prod}" "$@" ;; esac
fi
case "$1" in */suyoung_3d_am_benchmark.py) shift; exec "{sys.executable}" "{stub_prod}" "$@" ;; esac
exec "{sys.executable}" "$@"
""")
            env = dict(os.environ, PATH=f"{fbin}:{os.environ['PATH']}", RUN_DIR=str(run_dir), CODE_ROOT=str(code_root),
                       OUT_DIR=str(out_dir), PY_VENV=str(pyshim), GPU_LANES="2", ASSIGNED_GPU_IDS="0,1", CUDA_VISIBLE_DEVICES="0,1")

            # Generate both sbatch files using valid GO verdict
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage1", "--confirm-first-author-go"], env=env, capture_output=True).returncode, 0)
            valid_go = {
                "gate": "EVAL_W1G_REFINE_10C_12C", "stage": 1,
                "label": "DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014",
                "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                "z_alignment_tested": False, "contact_area_role": "diagnostic_only", "contact_area_gated": False, "auto_rerun_on_recontact": False,
                "mechanical_verdict": "GO", "transport_verdict": "GO", "stage2_eligible": True,
                "g0_evidence_errors": [], "tech_reasons": [], "mech_reasons": [], "transport_reasons": [],
                "seeds": {
                    "s101": {"seed_tag": "s101", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                    "s202": {"seed_tag": "s202", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                },
            }
            vp_ok = tmp / "valid_go.json"
            vp_ok.write_text(_json.dumps(valid_go) + "\n", encoding="utf-8", newline="\n")
            self.assertEqual(
                subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(vp_ok)], env=env, capture_output=True).returncode,
                0,
            )

            # W1GT-07 Part A: missing / null / wrong state_npz_sha256 from producer MUST fail batch, write 0 .done, refuse strict bundle, and re-run on resume!
            for dmode in ("missing", "null", "wrong"):
                alt = tmp / f"decl_{dmode}"
                e_d = dict(env, OUT_DIR=str(alt), DECL_MODE=dmode)
                r1 = subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=e_d, capture_output=True, text=True)
                self.assertNotEqual(r1.returncode, 0, f"DECL_MODE={dmode} must fail batch")
                self.assertEqual(len(list((alt / "done").glob("*.done"))), 0, f"DECL_MODE={dmode} must write 0 .done")
                rb = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=e_d, capture_output=True, text=True)
                self.assertEqual(rb.returncode, 2, f"DECL_MODE={dmode} strict bundle must return rc=2")
                n_before = len(call_log.read_text().splitlines())
                r2 = subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=e_d, capture_output=True, text=True)
                self.assertNotEqual(r2.returncode, 0, f"DECL_MODE={dmode} resume must still fail")
                self.assertEqual(len(call_log.read_text().splitlines()) - n_before, 3, f"DECL_MODE={dmode} resume must re-run all 3 arms")

            # W1GT-07 Part B: 6-arm mixed Stage 1 + Stage 2 folder -> damaging G1 OR G6 (JSON, NPZ bitflip, NPZ absent, or whole arm deleted) MUST refuse strict bundle (rc=2) with zero stale tgz!
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=env, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage2.sbatch")], env=env, capture_output=True).returncode, 0)
            r_b6 = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
            self.assertEqual(r_b6.returncode, 0, r_b6.stdout + r_b6.stderr)

            for arm_name in ("w1g_m3_mu25_v0025_12c_s101", "w1g_m3_mu25_v0025_10c_s303"):
                jp = out_dir / f"{arm_name}.json"
                np_p = out_dir / f"{arm_name}.npz"
                orig_j, orig_n = jp.read_bytes(), np_p.read_bytes()
                for dmg in ("json_changed", "npz_byte_flip", "npz_absent"):
                    if dmg == "json_changed":
                        d = _json.loads(orig_j)
                        d["phi_deformed_j_load"] = 0.999
                        jp.write_text(_json.dumps(d) + "\n", encoding="utf-8", newline="\n")
                    elif dmg == "npz_byte_flip":
                        np_p.write_bytes(bytes([orig_n[0] ^ 1]) + orig_n[1:])
                    elif dmg == "npz_absent":
                        np_p.unlink()
                    r_bad = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
                    self.assertEqual(r_bad.returncode, 2, f"{arm_name}/{dmg}: strict bundle MUST return rc=2, got:\n{r_bad.stdout}\n{r_bad.stderr}")
                    self.assertNotIn("BUNDLED_OK", r_bad.stdout)
                    self.assertFalse((run_dir / "w1g_return_bundle.tgz").exists(), f"{arm_name}/{dmg}: stale strict bundle must be removed")
                    jp.write_bytes(orig_j)
                    np_p.write_bytes(orig_n)

            # Removing ALL artifacts of G6 while G4/G5 remain present -> Stage 2 incomplete -> strict bundle rc=2, partial rc=0
            g6 = "w1g_m3_mu25_v0025_10c_s303"
            saved_g6 = {}
            for rel in (f"{g6}.json", f"{g6}.npz", f"done/{g6}.done", f"arm_logs/{g6}.log"):
                fp = out_dir / rel
                if fp.exists():
                    saved_g6[rel] = fp.read_bytes()
                    fp.unlink()
            r_inc = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
            self.assertEqual(r_inc.returncode, 2, f"5/6 present arms must refuse strict bundle: {r_inc.stdout + r_inc.stderr}")
            r_part = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle-partial"], env=env, capture_output=True, text=True)
            self.assertEqual(r_part.returncode, 0, r_part.stdout + r_part.stderr)
            for rel, b in saved_g6.items():
                (out_dir / rel).write_bytes(b)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True).returncode, 0)

            # W1GT-08: duplicated seed_tag, swapped seed_tag, missing/null seed_tag, stage=True/1.0/"1", extra seed -> rc=2 and 0 submissions!
            s_before = len(sub_log.read_text().splitlines())
            for tag, mutate in (
                ("dup_s101_as_s202", lambda d: d["seeds"].__setitem__("s202", dict(d["seeds"]["s101"]))),
                ("dup_s202_as_s101", lambda d: d["seeds"].__setitem__("s101", dict(d["seeds"]["s202"]))),
                ("swapped_tags", lambda d: (d["seeds"]["s101"].__setitem__("seed_tag", "s202"), d["seeds"]["s202"].__setitem__("seed_tag", "s101"))),
                ("missing_seed_tag", lambda d: d["seeds"]["s202"].pop("seed_tag")),
                ("null_seed_tag", lambda d: d["seeds"]["s202"].__setitem__("seed_tag", None)),
                ("stage_bool_true", lambda d: d.__setitem__("stage", True)),
                ("stage_float_1", lambda d: d.__setitem__("stage", 1.0)),
                ("stage_str_1", lambda d: d.__setitem__("stage", "1")),
                ("extra_seed", lambda d: d["seeds"].__setitem__("s303", dict(d["seeds"]["s101"], seed_tag="s303"))),
            ):
                cand = _json.loads(_json.dumps(valid_go))
                mutate(cand)
                vp = tmp / f"w1gt3_bad_{tag}.json"
                vp.write_text(_json.dumps(cand) + "\n", encoding="utf-8", newline="\n")
                r_v = subprocess.run(
                    ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(vp)],
                    env=env, capture_output=True, text=True,
                )
                self.assertEqual(r_v.returncode, 2, f"{tag}: must refuse rc=2, got rc={r_v.returncode}: {r_v.stdout + r_v.stderr}")
            self.assertEqual(len(sub_log.read_text().splitlines()), s_before)

    @unittest.skipIf(sys.platform.startswith("win"), "Fake-Slurm bash execution runs on POSIX/WSL")
    def test_06_w1gt4_quarantine_exclusion_dup_json_keys_and_explicit_scope_booleans(self):
        """W1G-TOOLS4-1213 regressions: W1GT-07 (strict bundle excludes partial/ quarantine after resume), W1GT-08 (duplicate JSON keys refused both orders), T4-N01 (explicit false required for scope booleans)."""
        import json as _json
        with tempfile.TemporaryDirectory(prefix="w1g_w1gt4_") as td:
            tmp = Path(td)
            fbin = tmp / "fbin"
            fbin.mkdir()
            run_dir = tmp / "run_w1g"
            code_root = run_dir / "code"
            out_dir = tmp / "out_q"
            run_dir.mkdir()

            tgz_code = tmp / "w1g_code.tgz"
            r_mk = subprocess.run([sys.executable, str(MAKER), "--make-code-tgz", str(tgz_code)], capture_output=True, text=True)
            self.assertEqual(r_mk.returncode, 0, r_mk.stdout + r_mk.stderr)
            code_root.mkdir(parents=True)
            with tarfile.open(tgz_code, "r:gz") as tf:
                if sys.version_info >= (3, 12):
                    tf.extractall(code_root, filter="data")
                else:
                    tf.extractall(code_root)
            shutil.copy2(RUN_SH, run_dir / "w1g_run.sh")
            (run_dir / "w1g_run.sh").chmod(0o755)

            sub_log = tmp / "subs.txt"
            _write_exec(fbin / "sinfo", '#!/bin/bash\necho "rtx3090|up|14-00:00:00|2|idle|0/80/0/80"\n')
            _write_exec(fbin / "squeue", '#!/bin/bash\ncase " $* " in *" -n "*) exit 0 ;; esac\necho "rtx3090-5 12 gres/gpu:rtx3090=2"\n')
            _write_exec(fbin / "sbatch", f'#!/bin/bash\necho "sub" >> "{sub_log}"\necho "990005"\n')
            _write_exec(fbin / "nvidia-smi", '#!/bin/bash\necho "0, GPU-a, 24576, 22528"\necho "1, GPU-b, 24576, 22528"\n')
            stub_prod = tmp / "stub_prod.py"
            _write_exec(stub_prod, """#!/usr/bin/env python3
import hashlib, json, sys
from pathlib import Path
args = sys.argv[1:]
if args[0] == "U10_UNIT": sys.exit(0)
nm = args[args.index("--name") + 1]
npz_b = (b"valid-npz-q-" + nm.encode("ascii")) * 8
Path(args[args.index("--save-state") + 1]).write_bytes(npz_b)
rec = {"name": nm, "physics_result": False, "state_npz_sha256": hashlib.sha256(npz_b).hexdigest()}
Path(args[args.index("--out") + 1]).write_text(json.dumps(rec) + "\\n")
""")
            pyshim = fbin / "pyshim"
            _write_exec(pyshim, f"""#!/bin/bash
if [ "$1" = "-" ]; then
  case "${{2:-}}" in */suyoung_3d_am_benchmark.py) shift 2; exec "{sys.executable}" - "{stub_prod}" "$@" ;; esac
fi
case "$1" in */suyoung_3d_am_benchmark.py) shift; exec "{sys.executable}" "{stub_prod}" "$@" ;; esac
exec "{sys.executable}" "$@"
""")
            env = dict(os.environ, PATH=f"{fbin}:{os.environ['PATH']}", RUN_DIR=str(run_dir), CODE_ROOT=str(code_root),
                       OUT_DIR=str(out_dir), PY_VENV=str(pyshim), GPU_LANES="2", ASSIGNED_GPU_IDS="0,1", CUDA_VISIBLE_DEVICES="0,1")

            valid_go = {
                "gate": "EVAL_W1G_REFINE_10C_12C", "stage": 1,
                "label": "DEVELOPMENT_DATA_ONLY / WAVE1G_M3_10C12C_CONV_LAB20261014",
                "physics_result": False, "stage3_go": False, "three_dimensional_go": False,
                "z_alignment_tested": False, "contact_area_role": "diagnostic_only", "contact_area_gated": False, "auto_rerun_on_recontact": False,
                "mechanical_verdict": "GO", "transport_verdict": "GO", "stage2_eligible": True,
                "g0_evidence_errors": [], "tech_reasons": [], "mech_reasons": [], "transport_reasons": [],
                "seeds": {
                    "s101": {"seed_tag": "s101", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                    "s202": {"seed_tag": "s202", "mechanical_verdict": "GO", "transport_verdict": "GO", "tech_reasons": [], "mech_reasons": [], "transport_reasons": []},
                },
            }
            vp_ok = tmp / "valid_go.json"
            vp_ok.write_text(_json.dumps(valid_go) + "\n", encoding="utf-8", newline="\n")
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage1", "--confirm-first-author-go"], env=env, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(vp_ok)], env=env, capture_output=True).returncode, 0)

            # W1GT-07: Complete 6 arms -> tamper G1 JSON (phi=0.999) -> strict bundle refuses -> resume Stage 1 (quarantines old G1 into partial/) -> strict bundle succeeds with ZERO partial/ or tainted files!
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=env, capture_output=True).returncode, 0)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage2.sbatch")], env=env, capture_output=True).returncode, 0)
            g1_jp = out_dir / "w1g_m3_mu25_v0025_12c_s101.json"
            orig_g1 = g1_jp.read_bytes()
            tainted = _json.loads(orig_g1)
            tainted["phi_deformed_j_load"] = 0.999
            g1_jp.write_text(_json.dumps(tainted) + "\n", encoding="utf-8", newline="\n")
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True).returncode, 2)
            self.assertEqual(subprocess.run(["bash", str(run_dir / "w1g_stage1.sbatch")], env=env, capture_output=True).returncode, 0)
            self.assertTrue((out_dir / "partial").is_dir(), "Resume must quarantine corrupt artifacts under partial/")
            r_b = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle"], env=env, capture_output=True, text=True)
            self.assertEqual(r_b.returncode, 0, r_b.stdout + r_b.stderr)
            with tarfile.open(run_dir / "w1g_return_bundle.tgz", "r:gz") as tf:
                names = tf.getnames()
                self.assertFalse(any(n.startswith("partial/") for n in names), f"Strict bundle MUST exclude partial/: {names}")
                receipt_names = [n for n in names if Path(n).name.startswith("w1g_") and n.endswith(".json")]
                self.assertEqual(len(receipt_names), 6, f"Expected exactly 6 top-level arm JSONs, got {receipt_names}")
                self.assertFalse(any("/" in n for n in receipt_names), f"Unexpected nested receipts: {receipt_names}")
                sums_txt = tf.extractfile("SHA256SUMS.txt").read().decode("utf-8")
                self.assertNotIn("partial/", sums_txt)
            # Partial bundle still preserves quarantine diagnostics
            r_bp = subprocess.run(["bash", str(run_dir / "w1g_run.sh"), "bundle-partial"], env=env, capture_output=True, text=True)
            self.assertEqual(r_bp.returncode, 0, r_bp.stdout + r_bp.stderr)
            with tarfile.open(run_dir / "w1g_partial_bundle.tgz", "r:gz") as tfp:
                self.assertTrue(any(n.startswith("partial/") for n in tfp.getnames()))

            # W1GT-08: Duplicate JSON keys (s202 HOLD/GO both orders, duplicate seed_tag both orders) -> rc=2 and 0 mock submissions!
            s_before = len(sub_log.read_text().splitlines())
            base_s = _json.dumps(valid_go, separators=(",", ":"))
            s202_go_s = '"s202":' + _json.dumps(valid_go["seeds"]["s202"], separators=(",", ":"))
            s202_hold = dict(valid_go["seeds"]["s202"], transport_verdict="SCIENTIFIC_HOLD", transport_reasons=["s202:rel_tau2_geom16=0.100000>=0.1"])
            s202_hold_s = '"s202":' + _json.dumps(s202_hold, separators=(",", ":"))
            dup_cases = {
                "dup_s202_hold_first": base_s.replace(s202_go_s, s202_hold_s + "," + s202_go_s, 1),
                "dup_s202_hold_last": base_s.replace(s202_go_s, s202_go_s + "," + s202_hold_s, 1),
                "dup_seed_tag_wrong_first": base_s.replace('"seed_tag":"s202"', '"seed_tag":"s101","seed_tag":"s202"', 1),
                "dup_seed_tag_wrong_last": base_s.replace('"seed_tag":"s202"', '"seed_tag":"s202","seed_tag":"s101"', 1),
            }
            # T4-N01: Omitting any of the 3 scope booleans or contact_area_role -> rc=2 and 0 mock submissions!
            for k in ("z_alignment_tested", "contact_area_gated", "auto_rerun_on_recontact", "contact_area_role"):
                d_om = {kk: vv for kk, vv in valid_go.items() if kk != k}
                dup_cases[f"omit_{k}"] = _json.dumps(d_om, separators=(",", ":"))
            for tag, raw_txt in dup_cases.items():
                vp = tmp / f"w1gt4_{tag}.json"
                vp.write_text(raw_txt + "\n", encoding="utf-8", newline="\n")
                r_v = subprocess.run(
                    ["bash", str(run_dir / "w1g_run.sh"), "start-stage2", "--confirm-stage1-go", "--confirm-first-author-go", "--stage1-verdict", str(vp)],
                    env=env, capture_output=True, text=True,
                )
                self.assertEqual(r_v.returncode, 2, f"{tag}: must refuse rc=2, got rc={r_v.returncode}: {r_v.stdout + r_v.stderr}")
            self.assertEqual(len(sub_log.read_text().splitlines()), s_before)


if __name__ == "__main__":
    unittest.main()
