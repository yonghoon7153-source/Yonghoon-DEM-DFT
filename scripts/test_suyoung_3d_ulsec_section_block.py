#!/usr/bin/env python3
"""Tests-first suite for the Suyoung 3D unload-section CPU section runner & paste block
(section_run.sh / section_block.txt / section_code.tgz).

Development data only (no physics verdict).  The section tool scripts/suyoung_3d_unload_section.py runs once on
the CPU queue with --no-render, reading the state file of the finished GPU job.  Zero real submissions: fake
sinfo / squeue / sbatch / sacct / scancel / watch and a stand-in for the fixed interpreter path under a temp HOME.
The real 267 MB state is not here: the end-to-end path uses the section tool test's small synthetic state
(2 cells) and a runner copy whose input pins (receipt sha256, state bytes / sha256, expected cells) are replaced
by the maker helper runner_with_pins; every other byte equals the production runner.  The production runner and
block run unchanged up to UNPACK_OK and a CHECK_STOP on exactly those input pins.
Covers:
  - maker --check prints CHECK_OK; block first line set +H; one md5 gate line; the paste writes a stamp and runs
    unpack + check only; a one-byte corruption runs nothing; a missing run folder writes nothing.
  - pins: tool sha256 == repo; 4 producer pins == the GPU runner pins == repo (3 = Wave 1G pin table); receipt /
    state pins == the return record; bundle = one member, neutral owner, byte-reproducible, sha256 == runner pin.
  - unpack: producer re-verify first, bundle sha256, never overwrites a different tool file.
  - check: interpreter versions (python 3.10.x, numpy 1.26.4), runner md5 == pasted stamp, code pins 5/5, receipt
    sha256, state bytes + sha256, ulsec_section / section_job / job id absent, partition up with idle CPUs,
    same-name job absent, CPU in QoS cpu-60 + 2 <= 60, malformed / rc != 0 fail closed.
  - start: one sbatch (cpu, cpu-60, 1 node, 1 task, 2 CPUs, 8G, 1 h, --no-requeue, no GPU, no dependency);
    the job runs the real tool with --no-render; end criteria PASS; status / watch / stop / collect.
  - end criteria (written first): each broken key rejected one at a time; TIMEOUT or wall > 1 h -> TIME_LIMIT_CUT;
    accounting not COMPLETED 0:0 -> not PASS; still queued / no record -> NOT_FINISHED; never resubmits.
  - in-job gates (versions, pins, receipt, state) stop before the tool; real tool refusal (rc 1) and partial
    (rc 3) -> TECH_ERROR; a re-run of the job script refuses.
  - collect: pinned hygiene tool + identity scan (account, host, home, run folder); only
    ulsec_section/section_data.npz may be binary and must hold numeric arrays only; neutral-owner tar.
  - sacct only with -j (SELF-247); scancel only with our own recorded job id.
"""
from __future__ import annotations

import copy
import hashlib
import io
import json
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
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import numpy as np  # noqa: E402

import test_suyoung_3d_unload_section as tus  # noqa: E402  (shared synthetic 2-cell state fixture)

BLOCK_DIR = REPO / "docs" / "reviews" / "suyoung_3d_unload_section_20261221"
RUN_SH = BLOCK_DIR / "section_run.sh"
BLOCK_TXT = BLOCK_DIR / "section_block.txt"
GUIDE = BLOCK_DIR / "SECTION_RUN.md"
GPU_RUN_SH = BLOCK_DIR / "ulsec_run.sh"
MAKER = SCRIPTS / "make_suyoung_3d_ulsec_section_block.py"
RET_DIR = REPO / "docs" / "data" / "suyoung_3d_unload_section_20261221" / "return_434737"
ARM = "ulsec_m3_mu25_v0025_8c_s101"
SRC_REL = "out_ulsec"
OUT_REL = "ulsec_section"
JOB_REL = "section_job"
JOBNAME = "ulsec_sec"
JOBID = "990002"
TOOL = "suyoung_3d_unload_section.py"
PRODUCERS = ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py", "suyoung_3d_wave1g.py")
RESULTS = ("summary.json", "section_data.npz", "void_fraction_z.csv", "caption.txt")
RECEIPT_PIN = "cc95c9ea2161635197a40138e5ff63f7a1b7f033d2e31aeaf5db69732ade60df"
STATE_BYTES_PIN = 267066228
STATE_PIN = "546de3e90c48b55d14f7f7aff3b34e921b7e4e5a974be9c747e6e2bb67005b57"
FIG_LABEL = "개발 자료 · 격자 미수렴"
SEC_LABEL = "DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_CPU_NO_RENDER_GRID_UNCONVERGED"
PIN_LINE_RE = re.compile(r"^([0-9a-f]{64})  code/scripts/([A-Za-z0-9_.]+)$", re.M)
TGZ_MEMBER = "scripts/" + TOOL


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


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _md5(b: bytes) -> str:
    return hashlib.md5(b).hexdigest()


def _write_exec(path: Path, text: str) -> None:
    path.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _maker():
    import make_suyoung_3d_ulsec_section_block as mk  # noqa: PLC0415

    return mk


FAKE_SINFO = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sinfo_calls.txt"
if [ "${FAKE_SINFO_FAIL:-0}" = "1" ]; then exit 1; fi
printf '%s\n' "${FAKE_SINFO_PART:-cpu*|up|14-00:00:00|4|mix|200/408/0/608}"
'''

FAKE_SQUEUE = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/squeue_calls.txt"
if [ "${FAKE_SQUEUE_FAIL:-0}" = "1" ]; then exit 1; fi
case " $* " in
  *" -n "*)
    if [ -n "${FAKE_SQUEUE_OURJOB:-}" ]; then
      case "$*" in
        *"%T"*) echo "${FAKE_SQUEUE_OURJOB} RUNNING 0:42 1:00:00 None" ;;
        *) echo "${FAKE_SQUEUE_OURJOB}" ;;
      esac
    fi
    exit 0
    ;;
esac
if [ "${FAKE_SQUEUE_GARBAGE:-0}" = "1" ]; then echo "corrupted-line"; exit 0; fi
printf '%s\n' "${FAKE_SQUEUE_QUOTA:-rtx3090-5 20}"
'''

FAKE_SBATCH = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sbatch_calls.txt"
cp "${@: -1}" "@LOG@/submitted.sbatch"
if [ "${FAKE_SBATCH_FAIL:-0}" = "1" ]; then echo "sbatch: error: synthetic" >&2; exit 1; fi
echo "${FAKE_JOBID:-990002}"
'''

FAKE_SCANCEL = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/scancel_calls.txt"
'''

FAKE_SACCT = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sacct_calls.txt"
if [ "${FAKE_SACCT_FAIL:-0}" = "1" ]; then exit 1; fi
st="${FAKE_SACCT_STATE:-COMPLETED}"
if [ "$st" = "NONE" ]; then exit 0; fi
el="00:01:10"
if [ "$st" = "TIMEOUT" ]; then el="01:00:09"; fi
ex="${FAKE_SACCT_EXIT:-0:0}"
case " $* " in
  *AllocTRES*) echo "${FAKE_JOBID:-990002}|ulsec_sec|$st|$el|01:00:00|$ex||billing=2,cpu=2,mem=8G,node=1"; exit 0 ;;
esac
echo "${FAKE_JOBID:-990002}|$st|$el|01:00:00|$ex"
'''

FAKE_WATCH = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/watch_calls.txt"
pwd >> "@LOG@/watch_cwd.txt"
'''

SHIM_PY = r'''#!/bin/bash
# test stand-in for the fixed interpreter path (fakes the version probe line; everything else runs the real python)
if [ "${1:-}" = "-B" ]; then shift; fi
if [ "${1:-}" = "-c" ]; then
  case "${2:-}" in
    *ULSEC_SECTION_VERSION_PROBE*)
      echo "ULSEC_SECTION_VERSION_PROBE ${FAKE_PYVER-3.10.20 1.26.4}"
      exit 0
      ;;
  esac
fi
exec "@REALPY@" -B "$@"
'''

FIXD: dict = {}


def setUpModule():  # noqa: N802
    tus.setUpModule()
    f = tus.FIX
    FIXD["state_bytes"] = Path(f["state_path"]).read_bytes()
    FIXD["state_sha"] = f["state_sha"]
    FIXD["receipt_bytes"] = Path(f["receipt_path"]).read_bytes()


def tearDownModule():  # noqa: N802
    tus.tearDownModule()


def _receipt_bytes(mut=None) -> bytes:
    rec = copy.deepcopy(tus.FIX["receipt"])
    if mut is not None:
        mut(rec)
    return json.dumps(rec, default=tus._json_default, indent=1).encode("utf-8")


class _Rig:
    """Temp fake cluster: fake Slurm tools, fixed-interpreter shim under a temp HOME, a run folder that already holds
    the GPU job's inputs (receipt + state) and the 4 producer files, like the server run folder."""

    def __init__(self, tmp: Path, run_text: str | None, code_tgz: Path | None, receipt_b: bytes, state_b: bytes,
                 run_name: str = "ulsec_run_20261221", stamp: bool = True, tgz_in_cwd: bool = False):
        self.tmp = tmp
        self.fbin = tmp / "fbin"
        self.logs = tmp / "fakelogs"
        self.home = tmp / "home"
        for d in (self.fbin, self.logs, self.home):
            d.mkdir(parents=True, exist_ok=True)
        self.run_dir = tmp / run_name
        (self.run_dir / SRC_REL).mkdir(parents=True, exist_ok=True)
        (self.run_dir / "code" / "scripts").mkdir(parents=True, exist_ok=True)
        (self.run_dir / "logs").mkdir(parents=True, exist_ok=True)
        self.decoy = tmp / "decoy_other_block_run"
        self.decoy.mkdir(parents=True, exist_ok=True)
        (self.run_dir / SRC_REL / (ARM + ".json")).write_bytes(receipt_b)
        (self.run_dir / SRC_REL / (ARM + "_state.npz")).write_bytes(state_b)
        for fn in PRODUCERS:
            shutil.copy2(SCRIPTS / fn, self.run_dir / "code" / "scripts" / fn)
        self.run_sh = self.run_dir / "section_run.sh"
        if run_text is not None:
            self.run_sh.write_text(run_text, encoding="utf-8", newline="\n")
            if stamp:
                (self.run_dir / ".section_run.md5").write_text(_md5(run_text.encode("utf-8")) + "\n",
                                                               encoding="utf-8", newline="\n")
        if code_tgz is not None:
            dst = (tmp if tgz_in_cwd else self.run_dir) / "section_code.tgz"
            shutil.copy2(code_tgz, dst)
        for name, src in (
            ("sinfo", FAKE_SINFO), ("squeue", FAKE_SQUEUE), ("sbatch", FAKE_SBATCH), ("scancel", FAKE_SCANCEL),
            ("sacct", FAKE_SACCT), ("watch", FAKE_WATCH),
        ):
            _write_exec(self.fbin / name, src.replace("@LOG@", str(self.logs)))
        vbin = self.home / "gpu-venv" / "bin"
        vbin.mkdir(parents=True, exist_ok=True)
        self.shim = vbin / "python"
        _write_exec(self.shim, SHIM_PY.replace("@REALPY@", sys.executable))
        self.env = dict(os.environ)
        self.env.update(
            PATH=f"{self.fbin}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            HOME=str(self.home),
            RUN_DIR=str(self.decoy),
            ULSEC_RUN_DIR=str(self.decoy),
            USER="fakeacct",
            LOGNAME="fakeacct",
            PYTHONDONTWRITEBYTECODE="1",
            OMP_NUM_THREADS="1",
            MKL_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            # SELF-237: shell-exported interpreters must be ignored by the runner and the job.
            PY="/nonexistent/shell/py",
            PY_VENV="/nonexistent/shell/venv/python",
        )
        for k in ("SLURM_JOB_ID", "SLURM_SUBMIT_DIR", "FAKE_PYVER", "SECTION_RUN_DIR"):
            self.env.pop(k, None)

    def runner(self, *args: str, extra: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        e = dict(self.env)
        e.update(extra or {})
        return subprocess.run(["bash", str(self.run_sh), *args], env=e, cwd=str(cwd or self.run_dir),
                              capture_output=True, text=True, timeout=900)

    def job(self, extra: dict | None = None) -> subprocess.CompletedProcess:
        e = dict(self.env, SLURM_SUBMIT_DIR=str(self.run_dir), SLURM_JOB_ID=JOBID)
        e.update(extra or {})
        return subprocess.run(["bash", str(self.run_dir / "section_job.sbatch")], env=e, cwd=str(self.run_dir),
                              capture_output=True, text=True, timeout=900)

    def calls(self, name: str) -> list[str]:
        p = self.logs / f"{name}_calls.txt"
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []

    def paste(self, block: Path, extra: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        e = dict(self.env)
        e.update(extra or {})
        return subprocess.run(["bash", str(block)], env=e, cwd=str(cwd or self.tmp), capture_output=True, text=True,
                              timeout=900)


class TestUlsecSectionCpuBlock(unittest.TestCase):
    _tgz_dir: tempfile.TemporaryDirectory | None = None
    _tgz: Path | None = None

    @classmethod
    def tearDownClass(cls):
        if cls._tgz_dir is not None:
            cls._tgz_dir.cleanup()

    # ----------------------------------------------------------------- helpers
    def _mk(self):
        self.assertTrue(MAKER.is_file(), "make_suyoung_3d_ulsec_section_block.py missing")
        return _maker()

    def _code_tgz(self) -> Path:
        cls = type(self)
        if cls._tgz is None:
            self.assertTrue(MAKER.is_file(), "make_suyoung_3d_ulsec_section_block.py missing")
            cls._tgz_dir = tempfile.TemporaryDirectory(prefix="ulsec_sec_tgz_")
            p = Path(cls._tgz_dir.name) / "section_code.tgz"
            r = subprocess.run([sys.executable, "-B", str(MAKER), "--make-code-tgz", str(p)],
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("PACKED_OK", r.stdout)
            cls._tgz = p
        return cls._tgz

    def _pinned_text(self, receipt_b: bytes | None = None, state_b: bytes | None = None, cells: int = 2) -> str:
        mk = self._mk()
        self.assertTrue(RUN_SH.is_file(), "section_run.sh missing")
        rb = FIXD["receipt_bytes"] if receipt_b is None else receipt_b
        sb = FIXD["state_bytes"] if state_b is None else state_b
        return mk.runner_with_pins(RUN_SH.read_text(encoding="utf-8"), receipt_sha256=_sha(rb), state_bytes=len(sb),
                                   state_sha256=_sha(sb), expect_cells=cells)

    def _rig(self, td: Path, receipt_b: bytes | None = None, **kw) -> _Rig:
        rb = FIXD["receipt_bytes"] if receipt_b is None else receipt_b
        text = kw.pop("run_text", "pinned")
        if text == "pinned":
            text = self._pinned_text(receipt_b=rb)
        tgz = kw.pop("code_tgz", "built")
        if tgz == "built":
            tgz = self._code_tgz()
        return _Rig(Path(td), text, tgz, rb, FIXD["state_bytes"], **kw)

    def _submitted_rig(self, td: Path, receipt_b: bytes | None = None) -> _Rig:
        rig = self._rig(td, receipt_b=receipt_b)
        ru = rig.runner("unpack")
        self.assertEqual(ru.returncode, 0, ru.stdout + ru.stderr)
        rs = rig.runner("start", "--confirm-first-author-go")
        self.assertEqual(rs.returncode, 0, rs.stdout + rs.stderr)
        return rig

    def _pass_rig(self, td: Path) -> _Rig:
        rig = self._submitted_rig(td)
        rj = rig.job()
        self.assertEqual(rj.returncode, 0, rj.stdout + rj.stderr)
        self.assertIn("END_CLASS=PASS", rj.stdout)
        return rig

    def _assert_clean_text(self, txt: str, where: str, rig: _Rig | None = None) -> None:
        m = FORBIDDEN_ALIAS_RE.search(txt)
        self.assertIsNone(m, f"forbidden alias/path in {where}: {m.group(0) if m else ''}")
        if rig is not None:
            self.assertNotIn(str(rig.tmp), txt, f"absolute temp path leaked into {where}")
            self.assertNotIn("fakeacct", txt, f"account name leaked into {where}")

    # ------------------------------------------------------------------ 01
    def test_01_maker_check_block_shape_and_hygiene(self):
        for fp in (MAKER, RUN_SH, BLOCK_TXT, GUIDE):
            self.assertTrue(fp.is_file(), f"{fp.name} missing")
        r = subprocess.run([sys.executable, "-B", str(MAKER), "--check"], capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, f"--check failed:\n{r.stdout}\n{r.stderr}")
        self.assertIn("CHECK_OK", r.stdout)
        for fp in (MAKER, RUN_SH, BLOCK_TXT, GUIDE):
            raw = fp.read_bytes()
            self.assertNotIn(b"\r", raw, f"CR in {fp.name}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM in {fp.name}")
            self._assert_clean_text(raw.decode("utf-8"), fp.name)
        run_txt = RUN_SH.read_text(encoding="utf-8")
        first, _, body = run_txt.partition("\n")
        self.assertEqual(first, "#" + chr(33) + "/bin/bash")
        self.assertNotIn(chr(33), body, "bang character in runner body")
        self.assertNotIn("\t", run_txt)
        self.assertNotIn("md5sum", run_txt, "the runner must not contain the block gate word")
        self.assertEqual(subprocess.run(["bash", "-n", str(RUN_SH)], capture_output=True).returncode, 0)
        blk = BLOCK_TXT.read_text(encoding="utf-8")
        self.assertEqual(blk.splitlines()[0], "set +H", "block must start with set +H")
        self.assertNotIn(chr(33), blk)
        self.assertNotIn("\t", blk)
        self.assertIn(body, blk, "block must embed the runner body verbatim")
        md5_run = _md5(RUN_SH.read_bytes())
        gate = [ln for ln in blk.splitlines() if "md5sum" in ln]
        self.assertEqual(len(gate), 1, "exactly one md5 gate line")
        self.assertIn(md5_run, gate[0])
        self.assertIn("PASTE_CORRUPTED", gate[0])
        self.assertIn(".section_run.md5", gate[0], "the gate writes the pasted md5 stamp that check compares")
        self.assertIn(" unpack ", gate[0] + " ")
        self.assertIn(" check", gate[0])
        self.assertNotIn("start", gate[0], "the paste block must not submit")
        self.assertNotIn("sbatch", blk.split("SECTION_RUNNER_EOF")[0], "nothing before the runner may submit")
        guide = GUIDE.read_text(encoding="utf-8")
        mk = self._mk()
        for want in (md5_run, _md5(BLOCK_TXT.read_bytes()), mk.tgz_sha256_pin(run_txt)):
            self.assertIn(want, guide, f"SECTION_RUN.md must state {want}")
        for want in ("<주소>", "<포트>", "set +H", "--confirm-first-author-go", "watch", "collect"):
            self.assertIn(want, guide, want)

    # ------------------------------------------------------------------ 02
    def test_02_pins_equal_repo_return_record_and_reproducible_bundle(self):
        import suyoung_3d_wave1g as w1g  # noqa: PLC0415

        mk = self._mk()
        txt = RUN_SH.read_text(encoding="utf-8")
        pins = {fn: sha for sha, fn in PIN_LINE_RE.findall(txt)}
        self.assertEqual(set(pins), set(PRODUCERS) | {TOOL}, f"pin table names: {sorted(pins)}")
        for fn, sha in pins.items():
            self.assertEqual(sha, _sha((SCRIPTS / fn).read_bytes()), f"pin for {fn} != current repo file")
        gpu = {fn: sha for sha, fn in PIN_LINE_RE.findall(GPU_RUN_SH.read_text(encoding="utf-8"))}
        self.assertEqual({k: pins[k] for k in PRODUCERS}, gpu, "producer pins must equal the GPU runner pins")
        for fn, sha in w1g.WAVE1G_PRODUCER_SHA256.items():
            self.assertEqual(pins.get(fn), sha, f"producer pin {fn} differs from the Wave 1G pin table")
        # input pins: exact lines, equal to the return record of job 434737 and to the brief
        for line in (f'RECEIPT_SHA256="{RECEIPT_PIN}"', f'STATE_BYTES="{STATE_BYTES_PIN}"',
                     f'STATE_SHA256="{STATE_PIN}"', 'EXPECT_CELLS="8"'):
            self.assertEqual(txt.splitlines().count(line), 1, line)
        rec_b = (RET_DIR / SRC_REL / (ARM + ".json")).read_bytes()
        self.assertEqual(_sha(rec_b), RECEIPT_PIN)
        rec = json.loads(rec_b.decode("utf-8"))
        self.assertEqual(rec["state_npz_sha256"], STATE_PIN)
        self.assertEqual(rec["cells_per_d_se"], 8)
        self.assertIs(rec["physics_result"], False)
        srec = dict(ln.split("=", 1) for ln in (RET_DIR / "state_npz_record.txt").read_text(encoding="utf-8").splitlines()
                    if "=" in ln)
        self.assertEqual(srec["npz_bytes"], str(STATE_BYTES_PIN))
        self.assertEqual(srec["npz_sha256"], STATE_PIN)
        # bundle: one member, neutral owner, fixed mtime, byte-reproducible, sha == runner pin
        tgz = self._code_tgz()
        b1 = tgz.read_bytes()
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_tgz2_") as td:
            p2 = Path(td) / "again.tgz"
            r = subprocess.run([sys.executable, "-B", str(MAKER), "--make-code-tgz", str(p2)],
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(p2.read_bytes(), b1, "bundle must be byte-reproducible")
        self.assertEqual(mk.code_tgz_bytes(), b1)
        self.assertEqual(_sha(b1), mk.tgz_sha256_pin(txt))
        self.assertEqual(txt.splitlines().count(f'SECTION_TGZ_SHA256="{_sha(b1)}"'), 1)
        self.assertEqual(b1[:2], b"\x1f\x8b")
        self.assertEqual(b1[4:8], b"\x00\x00\x00\x00", "gzip header mtime must be 0")
        with tarfile.open(tgz, "r:gz") as tf:
            mems = tf.getmembers()
            self.assertEqual([m.name for m in mems], [TGZ_MEMBER])
            m = mems[0]
            self.assertTrue(m.isreg())
            self.assertEqual((m.uid, m.gid, m.uname, m.gname, m.mode), (0, 0, "", "", 0o644))
            self.assertEqual(m.mtime, mk.TAR_MTIME)
            self.assertEqual(_sha(tf.extractfile(m).read()), pins[TOOL])

    # ------------------------------------------------------------------ 03
    def test_03_paste_block_gate_runs_unpack_check_or_nothing(self):
        mk = self._mk()
        tgz = self._code_tgz()
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_paste_") as td:
            base = Path(td)
            # production block on a run folder holding the small fixture: unpack OK, check stops on input pins only
            rig = self._rig(base / "prod", run_text=None, code_tgz=tgz, tgz_in_cwd=True)
            r = rig.paste(BLOCK_TXT)
            self.assertIn("UNPACK_OK", r.stdout, r.stdout + r.stderr)
            self.assertIn("CHECK_STOP failures=3", r.stdout, r.stdout + r.stderr)
            fails = [ln for ln in r.stdout.splitlines() if ln.startswith("  FAIL")]
            self.assertEqual(len(fails), 3, fails)
            for ln in fails:
                self.assertTrue(("receipt" in ln) or ("state" in ln), ln)
            self.assertNotIn("PASTE_CORRUPTED", r.stdout)
            self.assertEqual(rig.run_sh.read_bytes(), RUN_SH.read_bytes())
            self.assertEqual((rig.run_dir / ".section_run.md5").read_text(encoding="utf-8").strip(),
                             _md5(RUN_SH.read_bytes()))
            self.assertEqual(_sha((rig.run_dir / "code" / "scripts" / TOOL).read_bytes()),
                             _sha((SCRIPTS / TOOL).read_bytes()))
            self.assertEqual(rig.calls("sbatch"), [], "paste block must not submit")
            self.assertEqual(list(rig.decoy.iterdir()), [], "a RUN_DIR from another block must stay untouched")
            self._assert_clean_text(r.stdout + r.stderr, "paste output", rig)

            # pinned test block (same block builder, runner input pins replaced): unpack + CHECK_OK, no submission
            pblk = base / "pinned_block.txt"
            pblk.write_text(mk.build_block(self._pinned_text()), encoding="utf-8", newline="\n")
            rig2 = self._rig(base / "pinned", run_text=None, code_tgz=tgz, tgz_in_cwd=True)
            r2 = rig2.paste(pblk)
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
            self.assertIn("UNPACK_OK", r2.stdout)
            self.assertIn("CHECK_OK", r2.stdout)
            self.assertEqual(rig2.calls("sbatch"), [])
            self.assertEqual(list(rig2.decoy.iterdir()), [])
            # explicit SECTION_RUN_DIR from another folder (bundle inside the run folder)
            rig3 = self._rig(base / "explicit", run_text=None, code_tgz=tgz, run_name="custom_run")
            other = base / "elsewhere"
            other.mkdir()
            r3 = rig3.paste(pblk, extra={"SECTION_RUN_DIR": str(rig3.run_dir)}, cwd=other)
            self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)
            self.assertIn("CHECK_OK", r3.stdout)
            self.assertEqual(list(other.iterdir()), [], "nothing may land in the paste folder")

            # one-byte corruption inside the runner body: nothing runs, nothing unpacked, no stamp
            blk = pblk.read_text(encoding="utf-8")
            body_start = blk.index("<<'SECTION_RUNNER_EOF'\n") + len("<<'SECTION_RUNNER_EOF'\n")
            i = blk.index("CHECK_OK", body_start)
            bad = base / "bad_block.txt"
            bad.write_text(blk[:i] + "CHECK_0K" + blk[i + len("CHECK_OK"):], encoding="utf-8", newline="\n")
            rig4 = self._rig(base / "bad", run_text=None, code_tgz=tgz, tgz_in_cwd=True)
            r4 = rig4.paste(bad)
            self.assertIn("PASTE_CORRUPTED", r4.stdout)
            self.assertNotIn("UNPACK_OK", r4.stdout)
            self.assertNotIn("CHECK_", r4.stdout.replace("PASTE_CORRUPTED", ""))
            self.assertFalse((rig4.run_dir / "code" / "scripts" / TOOL).exists(), "corrupted paste must not unpack")
            self.assertFalse((rig4.run_dir / ".section_run.md5").exists(), "corrupted paste must not stamp")

            # run folder missing (or without the GPU job inputs): nothing written anywhere
            empty = base / "no_run_folder"
            empty.mkdir()
            shutil.copy2(tgz, empty / "section_code.tgz")
            r5 = subprocess.run(["bash", str(pblk)], env=dict(rig.env), cwd=str(empty), capture_output=True,
                                text=True, timeout=600)
            self.assertIn("RUN_FOLDER_MISSING", r5.stdout)
            self.assertIn("PASTE_CORRUPTED", r5.stdout)
            self.assertNotIn("UNPACK_OK", r5.stdout)
            self.assertEqual(sorted(p.name for p in empty.iterdir()), ["section_code.tgz"])
            hollow = empty / "ulsec_run_20261221"
            (hollow / "code" / "scripts").mkdir(parents=True)
            r6 = subprocess.run(["bash", str(pblk)], env=dict(rig.env), cwd=str(empty), capture_output=True,
                                text=True, timeout=600)
            self.assertIn("RUN_FOLDER_MISSING", r6.stdout)
            self.assertFalse((hollow / "section_run.sh").exists())

    # ------------------------------------------------------------------ 04
    def test_04_unpack_reverifies_producers_bundle_and_never_overwrites(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_unpack_") as td:
            base = Path(td)
            rig = self._rig(base / "u")
            tool = rig.run_dir / "code" / "scripts" / TOOL
            tg = rig.run_dir / "section_code.tgz"
            good = tg.read_bytes()

            prod = rig.run_dir / "code" / "scripts" / "additives.py"
            porig = prod.read_bytes()
            prod.write_bytes(porig + b"\n# drift\n")
            r = rig.runner("unpack")
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_STOP", r.stdout)
            self.assertFalse(tool.exists(), "a producer drift must stop unpack before extraction")
            prod.write_bytes(porig)

            tg.write_bytes(good[:-1] + bytes([good[-1] ^ 1]))
            r = rig.runner("unpack")
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_STOP", r.stdout)
            self.assertFalse(tool.exists(), "a bundle with another sha256 must not be extracted")
            tg.write_bytes(good)

            r = rig.runner("unpack")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_OK", r.stdout)
            tool_b = tool.read_bytes()
            self.assertEqual(_sha(tool_b), _sha((SCRIPTS / TOOL).read_bytes()))
            self.assertEqual([p.name for p in (rig.run_dir / "code").iterdir()], ["scripts"], "no temp leftovers")

            r = rig.runner("unpack")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_OK", r.stdout)

            tool.write_bytes(tool_b + b"# other\n")
            r = rig.runner("unpack")
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_STOP", r.stdout)
            self.assertEqual(tool.read_bytes(), tool_b + b"# other\n", "unpack must never overwrite a different file")
            tool.write_bytes(tool_b)

            tg.unlink()
            r = rig.runner("unpack")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_OK", r.stdout)
            tool.unlink()
            r = rig.runner("unpack")
            self.assertNotEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_STOP", r.stdout)

            cwd = base / "cwd"
            cwd.mkdir()
            (cwd / "section_code.tgz").write_bytes(good)
            r = rig.runner("unpack", cwd=cwd)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_OK", r.stdout)
            self.assertEqual(tool.read_bytes(), tool_b)
            self._assert_clean_text(r.stdout + r.stderr, "unpack output", rig)

    # ------------------------------------------------------------------ 05
    def test_05_check_gates_fail_closed(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_check_") as td:
            rig = self._rig(Path(td))
            self.assertEqual(rig.runner("unpack").returncode, 0)
            ok = rig.runner("check")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("CHECK_OK", ok.stdout)
            self._assert_clean_text(ok.stdout + ok.stderr, "check output", rig)

            def must_stop(tag: str, extra: dict | None = None) -> None:
                r = rig.runner("check", extra=extra)
                self.assertNotEqual(r.returncode, 0, f"{tag}: check must stop\n{r.stdout}{r.stderr}")
                self.assertIn("CHECK_STOP", r.stdout, tag)
                self.assertNotIn("CHECK_OK", r.stdout, tag)

            def must_pass(tag: str, extra: dict | None = None) -> None:
                r = rig.runner("check", extra=extra)
                self.assertEqual(r.returncode, 0, f"{tag}: check must pass\n{r.stdout}{r.stderr}")
                self.assertIn("CHECK_OK", r.stdout, tag)

            # SELF-237 version gate (python 3.10.x, numpy 1.26.4)
            must_stop("python_mismatch", {"FAKE_PYVER": "3.11.4 1.26.4"})
            must_stop("numpy_mismatch", {"FAKE_PYVER": "3.10.20 2.4.6"})
            must_stop("probe_missing", {"FAKE_PYVER": ""})
            rig.shim.rename(rig.shim.with_name("python.off"))
            must_stop("interpreter_missing")
            rig.shim.with_name("python.off").rename(rig.shim)

            # pasted md5 stamp vs runner md5
            st = rig.run_dir / ".section_run.md5"
            st_orig = st.read_bytes()
            st.unlink()
            must_stop("stamp_missing")
            st.write_bytes(b"0" * 32 + b"\n")
            must_stop("stamp_differs")
            st.write_bytes(st_orig)
            run_orig = rig.run_sh.read_bytes()
            rig.run_sh.write_bytes(run_orig + b"# edited after pasting\n")
            must_stop("runner_edited_after_paste")
            rig.run_sh.write_bytes(run_orig)
            must_pass("stamp_restored")

            # code pins: tool + 4 producers
            for fn in (TOOL, "suyoung_3d_stage4_dev.py", "suyoung_3d_wave1g.py"):
                p = rig.run_dir / "code" / "scripts" / fn
                orig = p.read_bytes()
                p.write_bytes(orig + b"\n# drift\n")
                must_stop("pin_" + fn)
                p.write_bytes(orig)
            must_pass("pins_restored")

            # receipt / state pins
            rp = rig.run_dir / SRC_REL / (ARM + ".json")
            rp_orig = rp.read_bytes()
            rp.write_bytes(rp_orig + b" ")
            must_stop("receipt_sha")
            rp.write_bytes(rp_orig)
            sp = rig.run_dir / SRC_REL / (ARM + "_state.npz")
            sp_orig = sp.read_bytes()
            mid = len(sp_orig) // 2
            sp.write_bytes(sp_orig[:mid] + bytes([sp_orig[mid] ^ 1]) + sp_orig[mid + 1:])
            must_stop("state_sha_same_size")
            sp.write_bytes(sp_orig + b"\0")
            must_stop("state_size")
            sp.unlink()
            must_stop("state_missing")
            sp.write_bytes(sp_orig)
            must_pass("inputs_restored")

            # outputs / records / job id must be absent (no resubmission)
            for rel in (OUT_REL, JOB_REL):
                (rig.run_dir / rel).mkdir()
                must_stop("exists_" + rel)
                (rig.run_dir / rel).rmdir()
            (rig.run_dir / "section_jobid.txt").write_text("123 2026-12-21T00:00:00Z\n", encoding="utf-8")
            must_stop("jobid_exists")
            (rig.run_dir / "section_jobid.txt").unlink()

            # partition up with idle CPUs
            must_stop("sinfo_rc", {"FAKE_SINFO_FAIL": "1"})
            must_stop("partition_down", {"FAKE_SINFO_PART": "cpu*|down|14-00:00:00|4|down|0/0/608/608"})
            must_stop("partition_malformed", {"FAKE_SINFO_PART": "cpu up"})
            must_stop("partition_cpus_malformed", {"FAKE_SINFO_PART": "cpu*|up|14-00:00:00|4|mix|x/1/0/608"})
            must_stop("no_idle_cpus", {"FAKE_SINFO_PART": "cpu*|up|14-00:00:00|4|alloc|607/1/0/608"})
            must_stop("partition_empty", {"FAKE_SINFO_PART": " "})
            must_pass("two_state_lines", {"FAKE_SINFO_PART": "cpu*|up|14-00:00:00|2|alloc|304/0/0/304\n"
                                                             "cpu*|up|14-00:00:00|2|mix|300/4/0/304"})

            # same job name / CPU quota in QoS cpu-60
            must_stop("same_name_queued", {"FAKE_SQUEUE_OURJOB": "123456"})
            must_pass("cpu_58_plus_2_le_60", {"FAKE_SQUEUE_QUOTA": "cpu-60 50\ncpu-60 8"})
            must_stop("cpu_59_plus_2_gt_60", {"FAKE_SQUEUE_QUOTA": "cpu-60 59"})
            must_pass("other_qos_not_counted", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 100\ncpu-60 10"})
            must_stop("quota_not_digits", {"FAKE_SQUEUE_QUOTA": "cpu-60 x"})
            must_stop("squeue_garbage", {"FAKE_SQUEUE_GARBAGE": "1"})
            must_stop("squeue_rc", {"FAKE_SQUEUE_FAIL": "1"})
            self.assertEqual(rig.calls("sbatch"), [], "check must never submit")

    # ------------------------------------------------------------------ 06
    def test_06_start_job_pass_status_collect_watch_stop(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_e2e_") as td:
            rig = self._rig(Path(td))
            self.assertEqual(rig.runner("unpack").returncode, 0)
            r0 = rig.runner("start")
            self.assertEqual(r0.returncode, 2, r0.stdout + r0.stderr)
            self.assertEqual(rig.calls("sbatch"), [])

            r1 = rig.runner("start", "--confirm-first-author-go")
            self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
            self.assertIn("SUBMITTED", r1.stdout)
            self.assertIn(JOBID, r1.stdout)
            self.assertEqual(len(rig.calls("sbatch")), 1)
            self.assertIn("--parsable", rig.calls("sbatch")[0])
            jid_line = (rig.run_dir / "section_jobid.txt").read_text(encoding="utf-8").splitlines()[-1]
            self.assertEqual(jid_line.split()[0], JOBID)
            self._assert_clean_text(r1.stdout + r1.stderr, "start output", rig)
            sb = (rig.run_dir / "section_job.sbatch").read_text(encoding="utf-8")
            self.assertEqual(sb, (rig.logs / "submitted.sbatch").read_text(encoding="utf-8"))
            sb_lines = sb.splitlines()
            self.assertEqual(sb_lines[0], "#" + chr(33) + "/bin/bash")
            for want in ("#SBATCH --job-name=" + JOBNAME, "#SBATCH --partition=cpu", "#SBATCH --qos=cpu-60",
                         "#SBATCH -N 1", "#SBATCH -n 1", "#SBATCH --cpus-per-task=2", "#SBATCH --mem=8G",
                         "#SBATCH --time=01:00:00", "#SBATCH --output=logs/%x_%j.out", "#SBATCH --no-requeue"):
                self.assertIn(want, sb_lines, want)
            self.assertEqual(sum(1 for ln in sb_lines if ln.startswith("#SBATCH")), 10)
            for bad in ("--gres", "gpu:", "--dependency"):
                self.assertNotIn(bad, sb, bad)
            self.assertEqual(subprocess.run(["bash", "-n", str(rig.run_dir / "section_job.sbatch")]).returncode, 0)
            self._assert_clean_text(sb, "generated sbatch", rig)

            r_again = rig.runner("start", "--confirm-first-author-go")
            self.assertNotEqual(r_again.returncode, 0, "second start must refuse (no resubmission)")
            self.assertEqual(len(rig.calls("sbatch")), 1)

            # CPU job (simulated on the "compute node"): the real tool, --no-render, small fixture
            rj = rig.job()
            self.assertEqual(rj.returncode, 0, rj.stdout + rj.stderr)
            self.assertIn("END_CLASS=PASS", rj.stdout)
            out = rig.run_dir / OUT_REL
            self.assertEqual(sorted(p.name for p in out.iterdir()), sorted(RESULTS))
            summ = json.loads((out / "summary.json").read_text(encoding="utf-8"))
            self.assertEqual(summ["inputs"]["state_npz_sha256"], FIXD["state_sha"])
            self.assertEqual(summ["section_data_sha256"], _sha((out / "section_data.npz").read_bytes()))
            self.assertIs(summ["options"]["no_render"], True)
            self.assertEqual(summ["rc"], 0)
            done = (rig.run_dir / JOB_REL / "done.txt").read_text(encoding="utf-8")
            self.assertIn("rc=0", done.splitlines())
            self.assertFalse((rig.run_dir / JOB_REL / "failed.txt").exists())
            ec = json.loads((rig.run_dir / JOB_REL / "end_check.json").read_text(encoding="utf-8"))
            self.assertEqual(ec["class"], "PASS")
            self.assertIs(ec["physics_result"], False)
            self.assertIs(ec["development_data_only"], True)
            self.assertIs(ec["grid_converged"], False)
            self.assertIs(ec["auto_resubmit"], False)
            env_rec = json.loads((rig.run_dir / JOB_REL / "env_section.json").read_text(encoding="utf-8"))
            self.assertIs(env_rec["physics_result"], False)
            self.assertEqual(env_rec["omp_num_threads"], "1")
            tool_log = (rig.run_dir / JOB_REL / "tool.log").read_text(encoding="utf-8")
            self.assertIn("done rc=0", tool_log)
            self.assertEqual(len(rig.calls("sbatch")), 1, "the job must never resubmit")

            rs_q = rig.runner("status", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(rs_q.returncode, 0, rs_q.stdout + rs_q.stderr)
            self.assertIn("RUNNING", rs_q.stdout)
            rs = rig.runner("status")
            self.assertEqual(rs.returncode, 0, rs.stdout + rs.stderr)
            self.assertIn("END_CLASS=PASS", rs.stdout)
            self.assertIn("COMPLETED", rs.stdout)
            self._assert_clean_text(rs.stdout + rs.stderr, "status output", rig)
            re_full = rig.runner("endcheck")
            self.assertEqual(re_full.returncode, 0, re_full.stdout + re_full.stderr)
            self.assertIn("END_CLASS=PASS", re_full.stdout)

            rc_q = rig.runner("collect", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(rc_q.returncode, 2, rc_q.stdout + rc_q.stderr)
            self.assertIn("COLLECT_STOP", rc_q.stdout)
            self.assertEqual(list(rig.run_dir.glob("section_return_*.tgz")), [])

            rc = rig.runner("collect")
            self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
            self.assertIn("COLLECTED_OK", rc.stdout)
            self.assertIn("class=PASS", rc.stdout)
            self._assert_clean_text(rc.stdout + rc.stderr, "collect output", rig)
            tgz = rig.run_dir / f"section_return_{JOBID}.tgz"
            self.assertTrue(tgz.is_file())
            self.assertFalse((rig.run_dir / f"section_collect_{JOBID}").exists(), "staging folder must be removed")
            with tarfile.open(tgz, "r:gz") as tf:
                mems = tf.getmembers()
                names = [m.name for m in mems]
                data = {}
                for m in mems:
                    self.assertTrue(m.isreg(), m.name)
                    self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""), m.name)
                    self.assertFalse(m.name.startswith("/") or m.name.startswith("./") or ".." in m.name.split("/"))
                    data[m.name] = tf.extractfile(m).read()
            self.assertEqual([n for n in names if n.endswith(".npz")], [OUT_REL + "/section_data.npz"],
                             "only the section data npz may come back (the state npz stays on the server)")
            for want in [OUT_REL + "/" + f for f in RESULTS] + [
                    JOB_REL + "/end_check.json", JOB_REL + "/done.txt", JOB_REL + "/env_section.json",
                    JOB_REL + "/section_job.log", JOB_REL + "/tool.log", JOB_REL + "/code_check.txt",
                    JOB_REL + "/input_check.txt", "section_job.sbatch", "section_jobid.txt", f"sacct_{JOBID}.txt",
                    "slurm_stdout_record.txt", "collect_manifest.json", "SHA256SUMS"]:
                self.assertIn(want, names, want)
            sums = {}
            for ln in data["SHA256SUMS"].decode("utf-8").splitlines():
                h, _, p = ln.partition("  ")
                sums[p] = h
            self.assertEqual(set(sums), set(names) - {"SHA256SUMS"})
            for p, h in sums.items():
                self.assertEqual(_sha(data[p]), h, p)
            self.assertEqual(data[OUT_REL + "/section_data.npz"], (out / "section_data.npz").read_bytes())
            man = json.loads(data["collect_manifest.json"].decode("utf-8"))
            self.assertEqual(man["class"], "PASS")
            self.assertIs(man["physics_result"], False)
            self.assertIs(man["state_npz_in_tarball"], False)
            for p, b in data.items():
                if not p.endswith(".npz"):
                    self._assert_clean_text(b.decode("utf-8", errors="ignore"), "collected " + p, rig)

            sacct_calls = rig.calls("sacct")
            self.assertTrue(sacct_calls)
            for c in sacct_calls:
                self.assertIn("-j " + JOBID, c)
                self.assertIsNone(re.search(r"(^|\s)(-S|--starttime|-E|--endtime)(\s|=|$)", c), c)

            rw = rig.runner("watch")
            self.assertEqual(rw.returncode, 0, rw.stdout + rw.stderr)
            self.assertEqual(rig.calls("watch"), ["-n 30 bash section_run.sh status"])
            self.assertEqual(Path((rig.logs / "watch_cwd.txt").read_text(encoding="utf-8").strip()).resolve(),
                             rig.run_dir.resolve())

            st0 = rig.runner("stop")
            self.assertEqual(st0.returncode, 2, st0.stdout + st0.stderr)
            self.assertEqual(rig.calls("scancel"), [])
            st1 = rig.runner("stop", "--confirm-first-author-stop")
            self.assertIn("STOP_NOTHING", st1.stdout)
            self.assertEqual(rig.calls("scancel"), [], "nothing queued -> nothing cancelled")
            st2 = rig.runner("stop", "--confirm-first-author-stop", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(st2.returncode, 0, st2.stdout + st2.stderr)
            self.assertEqual(rig.calls("scancel"), [JOBID], "scancel must receive exactly our job id")
            self.assertEqual(list(rig.decoy.iterdir()), [], "the runner and the job must ignore an inherited RUN_DIR")

    # ------------------------------------------------------------------ 07
    def test_07_end_criteria_reject_each_broken_key_one_at_a_time(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_end_") as td:
            rig = self._pass_rig(Path(td))
            out = rig.run_dir / OUT_REL
            jobd = rig.run_dir / JOB_REL
            keep = Path(td) / "keep"
            shutil.copytree(out, keep / OUT_REL)
            shutil.copytree(jobd, keep / JOB_REL)
            rp = rig.run_dir / SRC_REL / (ARM + ".json")
            rp_orig = rp.read_bytes()

            def restore():
                for rel in (OUT_REL, JOB_REL):
                    shutil.rmtree(rig.run_dir / rel)
                    shutil.copytree(keep / rel, rig.run_dir / rel)
                rp.write_bytes(rp_orig)

            def end_files():
                return rig.runner("endcheck", "--files-only")

            ok = end_files()
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("END_CLASS=PASS", ok.stdout)

            def summ_mut(fn):
                def _m():
                    p = out / "summary.json"
                    d = json.loads(p.read_text(encoding="utf-8"))
                    fn(d)
                    p.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
                return _m

            def marker_set(k, v):
                def _m():
                    p = jobd / "done.txt"
                    lines = [ln for ln in p.read_text(encoding="utf-8").splitlines() if not ln.startswith(k + "=")]
                    lines.append(f"{k}={v}")
                    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
                return _m

            def first_line_mut():
                p = out / "caption.txt"
                lines = p.read_text(encoding="utf-8").splitlines()
                lines[0] = "# section"
                p.write_text("\n".join(lines) + "\n", encoding="utf-8")

            def csv_mut():
                p = out / "void_fraction_z.csv"
                t = p.read_text(encoding="utf-8")
                p.write_text(t.replace("void_fraction", "voidfrac", 1), encoding="utf-8")

            def receipt_physics_true():
                d = json.loads(rp_orig.decode("utf-8"))
                d["physics_result"] = True
                rp.write_bytes(json.dumps(d, indent=1).encode("utf-8"))

            cases = [
                ("done_rc_1", marker_set("rc", "1")),
                ("tool_killed_by_signal", marker_set("rc", "-9")),
                ("done_missing", lambda: (jobd / "done.txt").unlink()),
                ("failed_marker_too", lambda: (jobd / "failed.txt").write_text("reason=x\n", encoding="utf-8")),
                ("ru_maxrss_invalid", marker_set("ru_maxrss_kb", "0")),
                ("extra_file", lambda: (out / "extra.txt").write_text("x\n", encoding="utf-8")),
                ("summary_not_json", lambda: (out / "summary.json").write_text("{not json", encoding="utf-8")),
                ("summary_state_sha", summ_mut(lambda d: d["inputs"].__setitem__("state_npz_sha256", "0" * 64))),
                ("summary_receipt_sha", summ_mut(lambda d: d["inputs"].__setitem__("receipt_sha256", "0" * 64))),
                ("summary_state_bytes", summ_mut(lambda d: d["inputs"].__setitem__("state_npz_bytes", 1))),
                ("summary_section_sha", summ_mut(lambda d: d.__setitem__("section_data_sha256", "0" * 64))),
                ("npz_changed", lambda: (out / "section_data.npz").write_bytes(
                    (out / "section_data.npz").read_bytes() + b"\0")),
                ("label_mark", summ_mut(lambda d: d.__setitem__("label", "section"))),
                ("run_label_mark", summ_mut(lambda d: d.__setitem__("run_label", "ULSEC_M3_8C"))),
                ("chips_mark", summ_mut(lambda d: d.__setitem__("chips", []))),
                ("endcheck_not_pass", summ_mut(lambda d: d.__setitem__("endcheck", "UNLOAD_RECONTACT_HOLD"))),
                ("a_not_drawn", summ_mut(lambda d: d.__setitem__("a_drawn", False))),
                ("rendered", summ_mut(lambda d: d["options"].__setitem__("no_render", False))),
                ("cells", summ_mut(lambda d: d["options"].__setitem__("expect_cells", 99))),
                ("tool_sha", summ_mut(lambda d: d.__setitem__("tool_sha256", "0" * 64))),
                ("producer_sha", summ_mut(lambda d: d["producer_sha256"].__setitem__("additives.py", "0" * 64))),
                ("summary_rc", summ_mut(lambda d: d.__setitem__("rc", 3))),
                ("t8_gate", summ_mut(lambda d: d["gates"]["T8"].__setitem__("passed", False))),
                ("arm", summ_mut(lambda d: d.__setitem__("arm", "other_arm"))),
                ("caption_mark", first_line_mut),
                ("csv_header", csv_mut),
                ("receipt_physics_true", receipt_physics_true),
            ] + [("missing_" + f, (lambda f=f: (out / f).unlink())) for f in RESULTS]
            for tag, mut in cases:
                mut()
                r = end_files()
                self.assertEqual(r.returncode, 1, f"{tag}: must be TECH_ERROR\n{r.stdout}{r.stderr}")
                self.assertIn("END_CLASS=TECH_ERROR", r.stdout, tag)
                restore()

            marker_set("wall_s", "3601")()
            r = end_files()
            self.assertEqual(r.returncode, 11, r.stdout + r.stderr)
            self.assertIn("END_CLASS=TIME_LIMIT_CUT", r.stdout)
            restore()
            self.assertEqual(end_files().returncode, 0)

            # full mode = files + accounting COMPLETED 0:0
            for tag, extra, rc_want, cls in (
                ("completed", {}, 0, "PASS"),
                ("exit_1", {"FAKE_SACCT_EXIT": "1:0"}, 1, "TECH_ERROR"),
                ("timeout", {"FAKE_SACCT_STATE": "TIMEOUT"}, 11, "TIME_LIMIT_CUT"),
                ("oom", {"FAKE_SACCT_STATE": "OUT_OF_MEMORY"}, 1, "TECH_ERROR"),
                ("no_record", {"FAKE_SACCT_STATE": "NONE"}, 12, "NOT_FINISHED"),
                ("queued", {"FAKE_SQUEUE_OURJOB": JOBID}, 12, "NOT_FINISHED"),
                ("sacct_rc", {"FAKE_SACCT_FAIL": "1"}, 12, "NOT_FINISHED"),
            ):
                r = rig.runner("endcheck", extra=extra)
                self.assertEqual(r.returncode, rc_want, f"{tag}\n{r.stdout}{r.stderr}")
                self.assertIn("END_CLASS=" + cls, r.stdout, tag)
            ec = json.loads((jobd / "end_check.json").read_text(encoding="utf-8"))
            self.assertIs(ec["auto_resubmit"], False)
            self.assertEqual(len(rig.calls("sbatch")), 1)

    # ------------------------------------------------------------------ 08
    def test_08_in_job_gates_tool_failures_and_no_rerun(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_gates_") as td:
            base = Path(td)
            for tag, extra, prep in (
                ("python", {"FAKE_PYVER": "3.11.4 1.26.4"}, None),
                ("numpy", {"FAKE_PYVER": "3.10.20 2.4.6"}, None),
                ("tool_pin", {}, "tool"),
                ("receipt", {}, "receipt"),
                ("state", {}, "state"),
            ):
                rig = self._submitted_rig(base / ("g_" + tag))
                if prep == "tool":
                    p = rig.run_dir / "code" / "scripts" / TOOL
                    p.write_bytes(p.read_bytes() + b"\n# drift\n")
                elif prep == "receipt":
                    p = rig.run_dir / SRC_REL / (ARM + ".json")
                    p.write_bytes(p.read_bytes() + b" ")
                elif prep == "state":
                    p = rig.run_dir / SRC_REL / (ARM + "_state.npz")
                    b = p.read_bytes()
                    p.write_bytes(b[:-1] + bytes([b[-1] ^ 1]))
                rg = rig.job(extra)
                self.assertNotEqual(rg.returncode, 0, f"{tag}: gate must stop the job\n{rg.stdout}{rg.stderr}")
                self.assertIn("GATE_FAIL", rg.stdout, tag)
                self.assertIn("END_CLASS=TECH_ERROR", rg.stdout, tag)
                self.assertFalse((rig.run_dir / OUT_REL).exists(), f"{tag}: the tool must not run")
                self.assertFalse((rig.run_dir / JOB_REL / "tool.log").exists(), tag)
                self.assertTrue((rig.run_dir / JOB_REL / "failed.txt").is_file(), tag)
                self.assertEqual(len(rig.calls("sbatch")), 1, tag)

            # real tool refusal (rc 1, nothing written): receipt says physics_result true, pinned to its own sha256
            bad_rec = _receipt_bytes(lambda r: r.__setitem__("physics_result", True))
            rig = self._submitted_rig(base / "refused", receipt_b=bad_rec)
            rf = rig.job()
            self.assertEqual(rf.returncode, 1, rf.stdout + rf.stderr)
            self.assertIn("END_CLASS=TECH_ERROR", rf.stdout)
            self.assertIn("rc=1", (rig.run_dir / JOB_REL / "done.txt").read_text(encoding="utf-8").splitlines())
            self.assertFalse((rig.run_dir / OUT_REL).exists())
            self.assertIn("tool_rc_1", (rig.run_dir / JOB_REL / "end_check.json").read_text(encoding="utf-8"))
            self.assertIn("REFUSED", (rig.run_dir / JOB_REL / "tool.log").read_text(encoding="utf-8"))

            # real tool partial (rc 3, (a) not drawn): files written, class TECH_ERROR, still collectable
            part_rec = _receipt_bytes(lambda r: r.__setitem__("h_bed_init_um", r["h_bed_init_um"] + 0.5))
            rig = self._submitted_rig(base / "partial", receipt_b=part_rec)
            rp_ = rig.job()
            self.assertEqual(rp_.returncode, 1, rp_.stdout + rp_.stderr)
            self.assertIn("END_CLASS=TECH_ERROR", rp_.stdout)
            self.assertIn("rc=3", (rig.run_dir / JOB_REL / "done.txt").read_text(encoding="utf-8").splitlines())
            self.assertTrue((rig.run_dir / OUT_REL / "summary.json").is_file())
            self.assertIn("tool_rc_3", (rig.run_dir / JOB_REL / "end_check.json").read_text(encoding="utf-8"))
            tlog = (rig.run_dir / JOB_REL / "tool.log").read_bytes()
            rr = rig.job()
            self.assertEqual(rr.returncode, 4, "a re-run of the job script must refuse (outputs exist)")
            self.assertIn("STOP_NO_RERUN", rr.stdout)
            self.assertEqual((rig.run_dir / JOB_REL / "tool.log").read_bytes(), tlog, "the tool must not run again")
            rs = rig.runner("start", "--confirm-first-author-go")
            self.assertNotEqual(rs.returncode, 0)
            self.assertEqual(len(rig.calls("sbatch")), 1, "no automatic resubmission")
            rcol = rig.runner("collect")
            self.assertEqual(rcol.returncode, 0, rcol.stdout + rcol.stderr)
            self.assertIn("class=TECH_ERROR", rcol.stdout)

            # time limit -> TIME_LIMIT_CUT, collectable, no resubmission
            rig = self._submitted_rig(base / "timeout")
            rt = rig.runner("endcheck", extra={"FAKE_SACCT_STATE": "TIMEOUT"})
            self.assertEqual(rt.returncode, 11, rt.stdout + rt.stderr)
            self.assertIn("END_CLASS=TIME_LIMIT_CUT", rt.stdout)
            rct = rig.runner("collect", extra={"FAKE_SACCT_STATE": "TIMEOUT"})
            self.assertEqual(rct.returncode, 0, rct.stdout + rct.stderr)
            self.assertIn("class=TIME_LIMIT_CUT", rct.stdout)
            ec = json.loads((rig.run_dir / JOB_REL / "end_check.json").read_text(encoding="utf-8"))
            self.assertIn("시간 제한 끊김", ec["mark"])
            self.assertEqual(len(rig.calls("sbatch")), 1)

    # ------------------------------------------------------------------ 09
    def test_09_collect_hygiene_identity_and_npz_refusals(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_sec_hyg_") as td:
            rig = self._pass_rig(Path(td))
            jlog = rig.run_dir / JOB_REL / "section_job.log"
            orig = jlog.read_bytes()
            for tag, inj in (
                ("server_alias", "".join(("i", "b", "b")) + "-master"),
                ("home_path", "/" + "home/" + "someone/x"),
                ("account_name", "fakeacct"),
                ("runtime_home", str(rig.home)),
                ("run_folder", str(rig.run_dir)),
            ):
                jlog.write_bytes(orig + f"leak {inj}\n".encode("utf-8"))
                r = rig.runner("collect")
                self.assertEqual(r.returncode, 2, f"{tag}: collect must refuse\n{r.stdout}{r.stderr}")
                self.assertIn("COLLECT_REFUSED_HYGIENE", r.stdout, tag)
                self.assertNotIn("COLLECTED_OK", r.stdout, tag)
                self.assertEqual(list(rig.run_dir.glob("section_return_*.tgz")), [], tag)
                self.assertFalse((rig.run_dir / f"section_collect_{JOBID}").exists(), f"{tag}: staging left behind")
                self.assertNotIn(inj, r.stdout + r.stderr, f"{tag}: refusal must not echo the matched text")
                self.assertIn("section_job.log", r.stdout, f"{tag}: refusal must name the offending file")
                self._assert_clean_text(r.stdout + r.stderr, f"{tag} refusal output", rig)
            jlog.write_bytes(orig + b"carriage\r\n")
            r = rig.runner("collect")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COLLECT_REFUSED_HYGIENE", r.stdout)
            jlog.write_bytes(orig)

            # the one binary that may come back must hold numeric arrays only
            npz = rig.run_dir / OUT_REL / "section_data.npz"
            npz_orig = npz.read_bytes()
            buf = io.BytesIO()
            np.savez(buf, words=np.array(["text inside the npz"]))
            npz.write_bytes(buf.getvalue())
            r = rig.runner("collect")
            self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
            self.assertIn("COLLECT_REFUSED_HYGIENE", r.stdout)
            self.assertIn("section_data.npz", r.stdout)
            npz.write_bytes(npz_orig)

            ok = rig.runner("collect")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("COLLECTED_OK", ok.stdout)
            (rig.run_dir / f"section_return_{JOBID}.tgz").unlink()

            bad = rig.runner("collect", extra={"FAKE_PYVER": "3.11.4 1.26.4"})
            self.assertNotEqual(bad.returncode, 0)
            self.assertNotIn("COLLECTED_OK", bad.stdout)
            running = rig.runner("collect", extra={"FAKE_SACCT_STATE": "RUNNING"})
            self.assertEqual(running.returncode, 2, running.stdout + running.stderr)
            self.assertIn("COLLECT_STOP", running.stdout)
            w1g = rig.run_dir / "code" / "scripts" / "suyoung_3d_wave1g.py"
            w_orig = w1g.read_bytes()
            w1g.write_bytes(w_orig + b"\n# drift\n")
            drift = rig.runner("collect")
            self.assertEqual(drift.returncode, 2, drift.stdout + drift.stderr)
            self.assertIn("COLLECT_STOP", drift.stdout)
            self.assertNotIn("COLLECTED_OK", drift.stdout)
            w1g.write_bytes(w_orig)
            self.assertEqual(list(rig.run_dir.glob("section_return_*.tgz")), [])

    # ------------------------------------------------------------------ 10
    def test_10_static_rules(self):
        self.assertTrue(RUN_SH.is_file(), "section_run.sh missing")
        txt = RUN_SH.read_text(encoding="utf-8")
        sacct_uses = re.findall(r"\bsacct\b[^\n]*", txt)
        self.assertTrue(sacct_uses, "runner must check time with sacct -j")
        for u in sacct_uses:
            self.assertIn(" -j ", u, u)
            self.assertIsNone(re.search(r"\s(-S|--starttime|-E|--endtime)(\s|=|$)", u), u)
        scancel_uses = re.findall(r"\bscancel\b[^\n]*", txt)
        self.assertTrue(scancel_uses)
        for u in scancel_uses:
            self.assertRegex(u, r'^scancel "\$JID"(\s|$|;|\))', u)
        self.assertIn("tar --owner=0 --group=0 --numeric-owner -czf", txt)
        self.assertIn('GPU_PY="$HOME/gpu-venv/bin/python"', txt)
        self.assertIsNone(re.search(r"\$\{?PY(?:_VENV)?\b", txt), "runner must not read a shell PY / PY_VENV")
        for want in ("SELF-237", "SELF-247", "--no-requeue", "watch -n 30", SEC_LABEL, "--no-render",
                     '--expect-sha256 "$STATE_SHA256"', '--out-dir "$OUT_REL"', '--expect-cells "$EXPECT_CELLS"',
                     "OMP_NUM_THREADS=1", "OPENBLAS_NUM_THREADS=1", "MKL_NUM_THREADS=1", "NUMEXPR_NUM_THREADS=1"):
            self.assertIn(want, txt, want)
        for bad in ("NodeList", "%N", "%R", "--deadline", "--gres", "--dependency", "import taichi", "nvidia-smi"):
            self.assertNotIn(bad, txt, bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
