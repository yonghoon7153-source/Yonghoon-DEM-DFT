#!/usr/bin/env python3
"""Tests-first suite for the Suyoung 3D unload-section one-GPU runner & paste block (ulsec_run.sh / ulsec_block.txt).

Development data only (no physics verdict).  Covers:
  - maker --check sync, block first line set +H, md5 gate (good paste runs unpack + check; a one-byte
    corruption runs nothing), zero bang/TAB/CR, bash -n.
  - zero alias / account / private-path leaks in maker, runner, block, README, generated sbatch and the
    collected tarball.
  - code pins in the runner == current repo file sha256 (3 producer pins == Wave 1G pin table + collect tool);
    maker --make-code-tgz packs exactly those files with neutral owner 0:0.
  - fixed interpreter ($HOME/gpu-venv/bin/python; shell PY / PY_VENV ignored, SELF-237) + version gate in
    check, GPU job and collect.
  - fake-Slurm check guards: partition up, free card >= 1 on a usable node, same job name absent,
    account GPU + 1 <= 5, CPU quota, allocation end, malformed / rc != 0 fail closed.
  - start refuses without confirm or after any prior submission / output (no automatic resubmission);
    sbatch = 1 GPU, 12 h, 16G, --no-requeue.
  - producer argv == Wave 1F build_arm_cli_args (8c s101) except arm name / label / out / save-state.
  - end criteria: PASS; each broken key rejected one at a time; recontact-only -> UNLOAD_RECONTACT_HOLD (kept);
    TIMEOUT -> TIME_LIMIT_CUT; still queued -> NOT_FINISHED.
  - collect: refuses while our job is queued; neutral-owner tar (uid/gid 0, empty names); SHA256SUMS; state npz
    stays on the server (sha256 only); hygiene + runtime identity refusals.
  - sacct only with -j (no time-window query, SELF-247); scancel only with our own recorded job id.
"""
from __future__ import annotations

import hashlib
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

BLOCK_DIR = REPO / "docs" / "reviews" / "suyoung_3d_unload_section_20261221"
RUN_SH = BLOCK_DIR / "ulsec_run.sh"
BLOCK_TXT = BLOCK_DIR / "ulsec_block.txt"
README = BLOCK_DIR / "README.md"
MAKER = SCRIPTS / "make_suyoung_3d_ulsec_block.py"
BASE_RECEIPT = (
    REPO / "docs" / "data" / "suyoung_3d_wave1f_20261211" / "return_402802" / "out"
    / "w1f_m3_mu25_v0025_8c_s101.json"
)

ARM = "ulsec_m3_mu25_v0025_8c_s101"
SRC_ARM = "w1f_m3_mu25_v0025_8c_s101"
LABEL = "DEVELOPMENT_DATA_ONLY / ULSEC_M3_8C_UNLOAD_SECTION_GRID_UNCONVERGED_LAB20261014"
OUT_REL = "out_ulsec"
JSON_REL = OUT_REL + "/" + ARM + ".json"
NPZ_REL = OUT_REL + "/" + ARM + "_state.npz"
DONE_REL = OUT_REL + "/done/" + ARM + ".done"
FAILED_REL = OUT_REL + "/failed/" + ARM + ".failed"
JOBNAME = "ulsec_8c"
JOBID = "990001"
CODE_FILES = ("suyoung_3d_am_benchmark.py", "suyoung_3d_stage4_dev.py", "additives.py", "suyoung_3d_wave1g.py")
PIN_LINE_RE = re.compile(r"^([0-9a-f]{64})  code/scripts/([A-Za-z0-9_.]+)$", re.M)
RECONTACT_VERDICT = {
    "real_load_reached": True,
    "u4_unload_clean": True,
    "finite_ok": True,
    "stabilization_complete": True,
    "recontact_free": False,
    "detach_ok": False,
    "u4_real_load_verified": False,
}
ALLOC_END_EPOCH = 1798815600  # 2027-01-02T00:00:00+09:00 = end of the GPU allocation in the cluster record
TWELVE_H = 43200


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


def _write_exec(path: Path, text: str) -> None:
    path.write_text(text.replace("\r\n", "\n"), encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def _expected_producer_argv() -> tuple[list[str], list[str]]:
    import suyoung_3d_wave1f as w1f  # noqa: PLC0415

    base = w1f.build_arm_cli_args(SRC_ARM, out_dir=Path(OUT_REL))
    want = list(base)
    for flag, val in (("--name", ARM), ("--out", JSON_REL), ("--save-state", NPZ_REL), ("--label", LABEL)):
        i = want.index(flag)
        want[i + 1] = val
    return base, want


STUB_SRC = r'''
import hashlib, json, os, sys
from pathlib import Path
args = sys.argv[1:]
rec_dir = Path(os.environ["STUB_REC_DIR"])
with open(rec_dir / "producer_calls.txt", "a", encoding="utf-8") as fh:
    fh.write(args[0] + "\n")
if args[0] == "U10_UNIT":
    if os.environ.get("STUB_U10_FAIL") == "1":
        print("U10 synthetic failure")
        sys.exit(1)
    out = Path(args[args.index("--out") + 1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"status": "U10_AM_3WAY_PASS"}) + "\n", encoding="utf-8")
    print("U10 ok")
    sys.exit(0)
(rec_dir / "producer_argv.json").write_text(json.dumps(args), encoding="utf-8")
(rec_dir / "producer_cwd.txt").write_text(os.getcwd(), encoding="utf-8")
mode = os.environ.get("STUB_MODE", "pass")
if mode == "fail":
    print("synthetic producer failure before any receipt")
    sys.exit(23)
base = json.loads(Path(os.environ["STUB_BASE_RECEIPT"]).read_text(encoding="utf-8"))
nm = args[args.index("--name") + 1]
outp = Path(args[args.index("--out") + 1])
npz = Path(args[args.index("--save-state") + 1])
npz_b = b"synthetic-state-npz-" + nm.encode("ascii") * 32
npz.parent.mkdir(parents=True, exist_ok=True)
npz.write_bytes(npz_b)
rec = dict(base)
rec["name"] = nm
rec["label"] = args[args.index("--label") + 1]
rec["save_state_path"] = str(npz)
rec["state_npz_sha256"] = hashlib.sha256(npz_b).hexdigest()
rc = 0
if mode == "recontact":
    rec["status"] = "AM_3WAY_INCOMPLETE"
    rec["recontact_after_detach"] = True
    rec["recontact_event_count"] = 2
    rec["verdict"] = dict(real_load_reached=True, u4_unload_clean=True, finite_ok=True, stabilization_complete=True,
                          recontact_free=False, detach_ok=False, u4_real_load_verified=False)
    rc = 1
outp.parent.mkdir(parents=True, exist_ok=True)
outp.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf-8")
print("stub producer done")
sys.exit(rc)
'''

FAKE_SINFO = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sinfo_calls.txt"
if [ "${FAKE_SINFO_FAIL:-0}" = "1" ]; then exit 1; fi
case " $* " in
  *" -N "*)
    if [ "${FAKE_SINFO_NODES_FAIL:-0}" = "1" ]; then exit 1; fi
    if [ -n "${FAKE_SINFO_NODES:-}" ]; then printf '%s\n' "$FAKE_SINFO_NODES"; exit 0; fi
    printf '%-16s%-24s%-48s%-64s\n' "mix" "20/60/0/80" "gpu:rtx3090:4" "gpu:rtx3090:2(IDX:0-1)"
    printf '%-16s%-24s%-48s%-64s\n' "alloc" "80/0/0/80" "gpu:rtx3090:4" "gpu:rtx3090:4(IDX:0-3)"
    ;;
  *)
    printf '%s\n' "${FAKE_SINFO_PART:-rtx3090|up|14-00:00:00|2|mix|100/60/0/160}"
    ;;
esac
'''

FAKE_SQUEUE = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/squeue_calls.txt"
if [ "${FAKE_SQUEUE_FAIL:-0}" = "1" ]; then exit 1; fi
case " $* " in
  *" -n "*)
    if [ -n "${FAKE_SQUEUE_OURJOB:-}" ]; then
      case "$*" in
        *"%T"*) echo "${FAKE_SQUEUE_OURJOB} RUNNING 1:02:03 12:00:00 None" ;;
        *) echo "${FAKE_SQUEUE_OURJOB}" ;;
      esac
    fi
    exit 0
    ;;
esac
if [ "${FAKE_SQUEUE_GARBAGE:-0}" = "1" ]; then echo "corrupted line without count"; exit 0; fi
printf '%s\n' "${FAKE_SQUEUE_QUOTA:-rtx3090-5 20 1 gres/gpu:rtx3090=2}"
'''

FAKE_SBATCH = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sbatch_calls.txt"
cp "${@: -1}" "@LOG@/submitted.sbatch"
if [ "${FAKE_SBATCH_FAIL:-0}" = "1" ]; then echo "sbatch: error: synthetic" >&2; exit 1; fi
echo "${FAKE_JOBID:-990001}"
'''

FAKE_SCANCEL = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/scancel_calls.txt"
'''

FAKE_SACCT = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/sacct_calls.txt"
if [ "${FAKE_SACCT_FAIL:-0}" = "1" ]; then exit 1; fi
st="${FAKE_SACCT_STATE:-COMPLETED}"
if [ "$st" = "NONE" ]; then exit 0; fi
el="02:40:00"
if [ "$st" = "TIMEOUT" ]; then el="12:00:13"; fi
echo "${FAKE_JOBID:-990001}|$st|$el|12:00:00|0:0"
'''

FAKE_NVSMI = r'''#!/bin/bash
echo "24576, 21184"
'''

FAKE_WATCH = r'''#!/bin/bash
printf '%s\n' "$*" >> "@LOG@/watch_calls.txt"
pwd >> "@LOG@/watch_cwd.txt"
'''

FAKE_DATE = r'''#!/bin/bash
if [ -n "${FAKE_NOW_EPOCH:-}" ] && [ "$*" = "+%s" ]; then echo "$FAKE_NOW_EPOCH"; exit 0; fi
exec "@REALDATE@" "$@"
'''

SHIM_PY = r'''#!/bin/bash
# test stand-in for the fixed interpreter path (fakes the version probe, routes the producer to the stub)
if [ "${1:-}" = "-B" ]; then shift; fi
if [ "${1:-}" = "-c" ]; then
  case "${2:-}" in
    *ULSEC_VERSION_PROBE*)
      echo "[Taichi] version banner line"
      echo "ULSEC_VERSION_PROBE ${FAKE_PYVER-3.10.20 1.26.4 1.7.3}"
      exit 0
      ;;
  esac
fi
if [ "${1:-}" = "-" ]; then
  case "${2:-}" in
    */suyoung_3d_am_benchmark.py) shift 2; exec "@REALPY@" -B - "@STUB@" "$@" ;;
  esac
fi
case "${1:-}" in
  */suyoung_3d_am_benchmark.py) shift; exec "@REALPY@" -B "@STUB@" "$@" ;;
esac
exec "@REALPY@" -B "$@"
'''


class _Rig:
    """Temp fake cluster: fake Slurm tools, fixed-interpreter shim under a temp HOME, run folder + code tarball."""

    def __init__(self, tmp: Path, code_tgz: Path, run_name: str = "run_ulsec"):
        self.tmp = tmp
        self.fbin = tmp / "fbin"
        self.logs = tmp / "fakelogs"
        self.rec = tmp / "stubrec"
        self.home = tmp / "home"
        for d in (self.fbin, self.logs, self.rec, self.home):
            d.mkdir(parents=True, exist_ok=True)
        self.run_dir = tmp / run_name
        self.run_dir.mkdir(parents=True, exist_ok=True)
        # A RUN_DIR left in the shell by another paste block (e.g. a Wave 1H folder) must never be used.
        self.decoy = tmp / "decoy_other_block_run"
        self.decoy.mkdir(parents=True, exist_ok=True)
        shutil.copy2(RUN_SH, self.run_dir / "ulsec_run.sh")
        shutil.copy2(code_tgz, self.run_dir / "ulsec_code.tgz")
        stub = tmp / "stub_prod.py"
        stub.write_text(STUB_SRC, encoding="utf-8", newline="\n")
        real_date = shutil.which("date") or "/bin/date"
        for name, src in (
            ("sinfo", FAKE_SINFO), ("squeue", FAKE_SQUEUE), ("sbatch", FAKE_SBATCH), ("scancel", FAKE_SCANCEL),
            ("sacct", FAKE_SACCT), ("nvidia-smi", FAKE_NVSMI), ("watch", FAKE_WATCH), ("date", FAKE_DATE),
        ):
            _write_exec(self.fbin / name, src.replace("@LOG@", str(self.logs)).replace("@REALDATE@", real_date))
        vbin = self.home / "gpu-venv" / "bin"
        vbin.mkdir(parents=True, exist_ok=True)
        self.shim = vbin / "python"
        _write_exec(self.shim, SHIM_PY.replace("@REALPY@", sys.executable).replace("@STUB@", str(stub)))
        self.env = dict(os.environ)
        self.env.update(
            PATH=f"{self.fbin}:{os.environ.get('PATH', '/usr/bin:/bin')}",
            HOME=str(self.home),
            RUN_DIR=str(self.decoy),
            USER="fakeacct",
            STUB_REC_DIR=str(self.rec),
            STUB_BASE_RECEIPT=str(BASE_RECEIPT),
            PYTHONDONTWRITEBYTECODE="1",
            OMP_NUM_THREADS="1",
            MKL_NUM_THREADS="1",
            OPENBLAS_NUM_THREADS="1",
            # SELF-237: shell-exported interpreters must be ignored by the runner and the job.
            PY="/nonexistent/shell/py",
            PY_VENV="/nonexistent/shell/venv/python",
        )
        for k in ("SLURM_JOB_ID", "SLURM_SUBMIT_DIR", "CUDA_VISIBLE_DEVICES", "FAKE_PYVER"):
            self.env.pop(k, None)

    def runner(self, *args: str, extra: dict | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        e = dict(self.env)
        e.update(extra or {})
        return subprocess.run(
            ["bash", str(self.run_dir / "ulsec_run.sh"), *args],
            env=e, cwd=str(cwd or self.run_dir), capture_output=True, text=True, timeout=600,
        )

    def job(self, extra: dict | None = None) -> subprocess.CompletedProcess:
        e = dict(self.env, SLURM_SUBMIT_DIR=str(self.run_dir), SLURM_JOB_ID=JOBID, CUDA_VISIBLE_DEVICES="0")
        e.update(extra or {})
        return subprocess.run(
            ["bash", str(self.run_dir / "ulsec_job.sbatch")],
            env=e, cwd=str(self.run_dir), capture_output=True, text=True, timeout=600,
        )

    def calls(self, name: str) -> list[str]:
        p = self.logs / f"{name}_calls.txt"
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []

    def producer_calls(self) -> list[str]:
        p = self.rec / "producer_calls.txt"
        return p.read_text(encoding="utf-8").splitlines() if p.exists() else []


def _valid_receipt(npz_b: bytes) -> dict:
    rec = json.loads(BASE_RECEIPT.read_text(encoding="utf-8"))
    rec["name"] = ARM
    rec["label"] = LABEL
    rec["save_state_path"] = NPZ_REL
    rec["state_npz_sha256"] = _sha(npz_b)
    return rec


def _write_set(run_dir: Path, rec: dict | None, npz_b: bytes | None, marker: dict | None,
               raw_json: bytes | None = None) -> None:
    out = run_dir / OUT_REL
    if out.exists():
        shutil.rmtree(out)
    (out / "done").mkdir(parents=True)
    jb = raw_json if raw_json is not None else (json.dumps(rec, indent=2) + "\n").encode("utf-8") if rec is not None else None
    if jb is not None:
        (run_dir / JSON_REL).write_bytes(jb)
    if npz_b is not None:
        (run_dir / NPZ_REL).write_bytes(npz_b)
    if marker is not None:
        txt = "".join(f"{k}={v}\n" for k, v in marker.items())
        (run_dir / DONE_REL).write_text(txt, encoding="utf-8", newline="\n")


def _marker_for(jb: bytes, npz_b: bytes, rc: str = "0") -> dict:
    return {
        "arm": ARM,
        "rc": rc,
        "wall_s": "9600",
        "ru_maxrss_kb": "123456",
        "json_sha256": _sha(jb),
        "npz_bytes": str(len(npz_b)),
        "npz_sha256": _sha(npz_b),
    }


class TestUlsecOneGpuBlock(unittest.TestCase):
    _code_tgz_dir: tempfile.TemporaryDirectory | None = None
    _code_tgz: Path | None = None

    @classmethod
    def tearDownClass(cls):
        if cls._code_tgz_dir is not None:
            cls._code_tgz_dir.cleanup()

    def _code_tgz_path(self) -> Path:
        cls = type(self)
        if cls._code_tgz is None:
            self.assertTrue(MAKER.is_file(), "make_suyoung_3d_ulsec_block.py missing")
            cls._code_tgz_dir = tempfile.TemporaryDirectory(prefix="ulsec_codetgz_")
            p = Path(cls._code_tgz_dir.name) / "ulsec_code.tgz"
            r = subprocess.run([sys.executable, "-B", str(MAKER), "--make-code-tgz", str(p)],
                               capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("PACKED_OK", r.stdout)
            cls._code_tgz = p
        return cls._code_tgz

    def _rig(self, td: str, run_name: str = "run_ulsec") -> _Rig:
        self.assertTrue(RUN_SH.is_file(), "ulsec_run.sh missing")
        return _Rig(Path(td), self._code_tgz_path(), run_name=run_name)

    def _assert_clean_text(self, txt: str, where: str, rig: _Rig | None = None) -> None:
        m = FORBIDDEN_ALIAS_RE.search(txt)
        self.assertIsNone(m, f"forbidden alias/path in {where}: {m.group(0) if m else ''}")
        if rig is not None:
            self.assertNotIn(str(rig.tmp), txt, f"absolute temp path leaked into {where}")
            self.assertNotIn("fakeacct", txt, f"account name leaked into {where}")

    # ------------------------------------------------------------------ 01
    def test_01_maker_sync_block_shape_and_hygiene(self):
        for fp in (MAKER, RUN_SH, BLOCK_TXT, README):
            self.assertTrue(fp.is_file(), f"{fp.name} missing")
        r = subprocess.run([sys.executable, "-B", str(MAKER), "--check"], capture_output=True, text=True, timeout=600)
        self.assertEqual(r.returncode, 0, f"--check failed:\n{r.stdout}\n{r.stderr}")
        self.assertIn("SYNC_OK", r.stdout)
        for fp in (MAKER, RUN_SH, BLOCK_TXT, README):
            raw = fp.read_bytes()
            self.assertNotIn(b"\r", raw, f"CR in {fp.name}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"BOM in {fp.name}")
            self._assert_clean_text(raw.decode("utf-8"), fp.name)
        run_txt = RUN_SH.read_text(encoding="utf-8")
        first, _, body = run_txt.partition("\n")
        self.assertEqual(first, "#" + chr(33) + "/bin/bash")
        self.assertNotIn(chr(33), body, "bang character in runner body")
        self.assertNotIn("\t", run_txt)
        self.assertEqual(subprocess.run(["bash", "-n", str(RUN_SH)], capture_output=True).returncode, 0)
        blk = BLOCK_TXT.read_text(encoding="utf-8")
        self.assertEqual(blk.splitlines()[0], "set +H", "block must start with set +H")
        self.assertNotIn(chr(33), blk)
        self.assertNotIn("\t", blk)
        self.assertIn(body, blk, "block must embed the runner body verbatim")
        md5_run = hashlib.md5(RUN_SH.read_bytes()).hexdigest()
        gate = [ln for ln in blk.splitlines() if "md5sum" in ln]
        self.assertEqual(len(gate), 1, "exactly one md5 gate line")
        self.assertIn(md5_run, gate[0])
        self.assertIn("PASTE_CORRUPTED", gate[0])
        self.assertIn(" unpack ", gate[0] + " ")
        self.assertIn(" check", gate[0])
        self.assertNotIn("start", gate[0], "the paste block must not submit")

    # ------------------------------------------------------------------ 02
    def test_02_code_pins_equal_repo_and_neutral_code_tgz(self):
        import suyoung_3d_wave1g as w1g  # noqa: PLC0415

        self.assertTrue(RUN_SH.is_file(), "ulsec_run.sh missing")
        pins = {fn: sha for sha, fn in PIN_LINE_RE.findall(RUN_SH.read_text(encoding="utf-8"))}
        self.assertEqual(set(pins), set(CODE_FILES), f"pin table names: {sorted(pins)}")
        for fn, sha in pins.items():
            self.assertEqual(sha, _sha((SCRIPTS / fn).read_bytes()), f"pin for {fn} != current repo file")
        for fn, sha in w1g.WAVE1G_PRODUCER_SHA256.items():
            self.assertEqual(pins.get(fn), sha, f"producer pin {fn} differs from the Wave 1G pin table")
        tgz = self._code_tgz_path()
        with tarfile.open(tgz, "r:gz") as tf:
            mems = tf.getmembers()
            self.assertEqual(sorted(m.name for m in mems), sorted("scripts/" + f for f in CODE_FILES))
            for m in mems:
                self.assertTrue(m.isreg(), m.name)
                self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""), m.name)
                data = tf.extractfile(m).read()
                self.assertEqual(_sha(data), pins[m.name.split("/", 1)[1]], m.name)

    # ------------------------------------------------------------------ 03
    def test_03_paste_block_md5_gate_runs_unpack_check_or_nothing(self):
        self.assertTrue(BLOCK_TXT.is_file(), "ulsec_block.txt missing")
        with tempfile.TemporaryDirectory(prefix="ulsec_paste_") as td:
            rig = self._rig(td)
            paste = Path(td) / "paste_here"
            paste.mkdir()
            shutil.copy2(self._code_tgz_path(), paste / "ulsec_code.tgz")
            run_dir = paste / "ulsec_run_test"
            e = dict(rig.env, ULSEC_RUN_DIR=str(run_dir))
            r = subprocess.run(["bash", str(BLOCK_TXT)], env=e, cwd=str(paste), capture_output=True, text=True, timeout=600)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("UNPACK_OK", r.stdout)
            self.assertIn("CHECK_OK", r.stdout)
            self.assertNotIn("PASTE_CORRUPTED", r.stdout)
            self.assertEqual((run_dir / "ulsec_run.sh").read_bytes(), RUN_SH.read_bytes())
            for fn in CODE_FILES:
                self.assertTrue((run_dir / "code" / "scripts" / fn).is_file(), fn)
            self.assertEqual(rig.calls("sbatch"), [], "paste block must not submit")
            self.assertEqual(list(rig.decoy.iterdir()), [], "a RUN_DIR from another block must stay untouched")
            self._assert_clean_text(r.stdout + r.stderr, "paste output", rig)

            # default folder = <paste folder>/ulsec_run_20261221, still ignoring the stale RUN_DIR
            e_def = dict(rig.env)
            e_def.pop("ULSEC_RUN_DIR", None)
            r_def = subprocess.run(["bash", str(BLOCK_TXT)], env=e_def, cwd=str(paste), capture_output=True, text=True, timeout=600)
            self.assertEqual(r_def.returncode, 0, r_def.stdout + r_def.stderr)
            self.assertIn("CHECK_OK", r_def.stdout)
            self.assertTrue((paste / "ulsec_run_20261221" / "ulsec_run.sh").is_file())
            self.assertEqual(list(rig.decoy.iterdir()), [], "a RUN_DIR from another block must stay untouched")

            blk = BLOCK_TXT.read_text(encoding="utf-8")
            body_start = blk.index("<<'ULSEC_RUNNER_EOF'\n") + len("<<'ULSEC_RUNNER_EOF'\n")
            i = blk.index("CHECK_OK", body_start)
            bad_blk = blk[:i] + "CHECK_0K" + blk[i + len("CHECK_OK"):]
            bad_path = Path(td) / "bad_block.txt"
            bad_path.write_text(bad_blk, encoding="utf-8", newline="\n")
            run_bad = paste / "ulsec_run_bad"
            e2 = dict(rig.env, ULSEC_RUN_DIR=str(run_bad))
            r2 = subprocess.run(["bash", str(bad_path)], env=e2, cwd=str(paste), capture_output=True, text=True, timeout=600)
            self.assertIn("PASTE_CORRUPTED", r2.stdout)
            self.assertNotIn("UNPACK_OK", r2.stdout)
            self.assertNotIn("CHECK_", r2.stdout.replace("PASTE_CORRUPTED", ""))
            self.assertFalse((run_bad / "code").exists(), "corrupted paste must not unpack code")

    # ------------------------------------------------------------------ 04
    def test_04_check_guards_fixed_interpreter_and_fail_closed(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_check_") as td:
            rig = self._rig(td)
            ru = rig.runner("unpack")
            self.assertEqual(ru.returncode, 0, ru.stdout + ru.stderr)
            self.assertIn("UNPACK_OK", ru.stdout)
            for fn in CODE_FILES:
                self.assertTrue((rig.run_dir / "code" / "scripts" / fn).is_file(), fn)

            ok = rig.runner("check")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("CHECK_OK", ok.stdout)
            self._assert_clean_text(ok.stdout + ok.stderr, "check output", rig)

            def must_stop(tag: str, extra: dict) -> None:
                r = rig.runner("check", extra=extra)
                self.assertNotEqual(r.returncode, 0, f"{tag}: check must stop\n{r.stdout}{r.stderr}")
                self.assertIn("CHECK_STOP", r.stdout, tag)
                self.assertNotIn("CHECK_OK", r.stdout, tag)

            def must_pass(tag: str, extra: dict) -> None:
                r = rig.runner("check", extra=extra)
                self.assertEqual(r.returncode, 0, f"{tag}: check must pass\n{r.stdout}{r.stderr}")
                self.assertIn("CHECK_OK", r.stdout, tag)

            # SELF-237 version gate (python 3.10.x, numpy 1.26.4, taichi 1.7.3)
            must_stop("dft_env_versions", {"FAKE_PYVER": "3.11.18 2.4.6 1.6.0"})
            must_stop("numpy_mismatch", {"FAKE_PYVER": "3.10.20 2.4.6 1.7.3"})
            must_stop("taichi_mismatch", {"FAKE_PYVER": "3.10.20 1.26.4 1.6.0"})
            must_stop("python_mismatch", {"FAKE_PYVER": "3.11.4 1.26.4 1.7.3"})
            must_stop("probe_missing", {"FAKE_PYVER": ""})
            rig.shim.rename(rig.shim.with_name("python.off"))
            must_stop("interpreter_missing", {})
            rig.shim.with_name("python.off").rename(rig.shim)

            # code pins
            tgt = rig.run_dir / "code" / "scripts" / "additives.py"
            orig = tgt.read_bytes()
            tgt.write_bytes(orig + b"\n# drift\n")
            must_stop("pin_mismatch", {})
            tgt.write_bytes(orig)
            must_pass("pin_restored", {})

            # partition / free card
            must_stop("sinfo_rc", {"FAKE_SINFO_FAIL": "1"})
            must_stop("partition_down", {"FAKE_SINFO_PART": "rtx3090|down|14-00:00:00|2|down|0/0/160/160"})
            must_stop("partition_malformed", {"FAKE_SINFO_PART": "rtx3090 up"})
            must_stop("node_query_rc", {"FAKE_SINFO_NODES_FAIL": "1"})
            must_stop("no_free_card", {"FAKE_SINFO_NODES": "mix 20/60/0/80 gpu:rtx3090:4 gpu:rtx3090:4(IDX:0-3)\n"
                                                         "alloc 80/0/0/80 gpu:rtx3090:4 gpu:rtx3090:4(IDX:0-3)"})
            must_stop("free_card_only_on_drain_node", {"FAKE_SINFO_NODES": "drain 0/80/0/80 gpu:rtx3090:4 gpu:rtx3090:0"})
            must_stop("free_card_without_cpus", {"FAKE_SINFO_NODES": "mix 70/10/0/80 gpu:rtx3090:4 gpu:rtx3090:3(IDX:0-2)"})
            must_stop("node_line_malformed", {"FAKE_SINFO_NODES": "mix gpu:rtx3090:4"})
            must_stop("node_query_empty", {"FAKE_SINFO_NODES": " "})
            must_pass("idle_node_free", {"FAKE_SINFO_NODES": "idle 0/80/0/80 gpu:rtx3090:4 gpu:rtx3090:0"})

            # same job name / account quota
            must_stop("same_name_queued", {"FAKE_SQUEUE_OURJOB": "123456"})
            # quota line = '%q %C %D %b' (GPU per node x node count, as the Wave 1F block counted it)
            must_pass("gpu_4_plus_1_le_5", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 20 1 gres/gpu:rtx3090=4"})
            must_stop("gpu_5_plus_1_gt_5", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 20 1 gres/gpu:rtx3090=5"})
            must_pass("two_node_2x2_plus_1_le_5", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 40 2 gres/gpu:rtx3090=2"})
            must_stop("two_node_2x3_plus_1_gt_5", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 40 2 gres/gpu:rtx3090=3"})
            must_pass("cpu_only_job_other_qos", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 20 1 gres/gpu:rtx3090=2\nnormal 64 1 N/A"})
            must_stop("cpu_quota", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 90 1 gres/gpu:rtx3090=1"})
            must_stop("node_count_not_digits", {"FAKE_SQUEUE_QUOTA": "rtx3090-5 20 x gres/gpu:rtx3090=1"})
            must_stop("squeue_garbage", {"FAKE_SQUEUE_GARBAGE": "1"})
            must_stop("squeue_rc", {"FAKE_SQUEUE_FAIL": "1"})

            # allocation end (now + 12 h must end by 2027-01-02 00:00 KST)
            must_pass("deadline_edge_ok", {"FAKE_NOW_EPOCH": str(ALLOC_END_EPOCH - TWELVE_H)})
            must_stop("deadline_passed", {"FAKE_NOW_EPOCH": str(ALLOC_END_EPOCH - TWELVE_H + 1)})
            self.assertEqual(rig.calls("sbatch"), [], "check must never submit")

    # ------------------------------------------------------------------ 05
    def test_05_start_job_pass_argv_status_collect_watch_stop(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_e2e_") as td:
            rig = self._rig(td)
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
            self.assertTrue((rig.run_dir / "logs").is_dir())
            self.assertTrue((rig.run_dir / OUT_REL).is_dir())
            jid_line = (rig.run_dir / "ulsec_jobid.txt").read_text(encoding="utf-8").splitlines()[-1]
            self.assertEqual(jid_line.split()[0], JOBID)
            self._assert_clean_text(r1.stdout + r1.stderr, "start output", rig)

            sb = (rig.run_dir / "ulsec_job.sbatch").read_text(encoding="utf-8")
            self.assertEqual(sb, (rig.logs / "submitted.sbatch").read_text(encoding="utf-8"))
            sb_lines = sb.splitlines()
            self.assertEqual(sb_lines[0], "#" + chr(33) + "/bin/bash")
            for want in (
                "#SBATCH --job-name=" + JOBNAME, "#SBATCH --partition=rtx3090", "#SBATCH --qos=rtx3090-5",
                "#SBATCH -N 1", "#SBATCH --gres=gpu:rtx3090:1", "#SBATCH --cpus-per-task=20",
                "#SBATCH --mem=16G", "#SBATCH --time=12:00:00", "#SBATCH --output=logs/%x_%j.out",
                "#SBATCH --no-requeue",
            ):
                self.assertIn(want, sb_lines, want)
            self.assertEqual(sum(1 for ln in sb_lines if ln.startswith("#SBATCH --gres=")), 1)
            self.assertEqual(subprocess.run(["bash", "-n", str(rig.run_dir / "ulsec_job.sbatch")]).returncode, 0)
            self._assert_clean_text(sb, "generated sbatch", rig)

            r_again = rig.runner("start", "--confirm-first-author-go")
            self.assertNotEqual(r_again.returncode, 0, "second start must refuse (no resubmission)")
            self.assertEqual(len(rig.calls("sbatch")), 1)

            # GPU job (simulated on the "compute node")
            rj = rig.job()
            self.assertEqual(rj.returncode, 0, rj.stdout + rj.stderr)
            self.assertIn("END_CLASS=PASS", rj.stdout)
            self.assertTrue((rig.run_dir / DONE_REL).is_file())
            self.assertFalse((rig.run_dir / FAILED_REL).exists())
            self.assertEqual(rig.producer_calls(), ["U10_UNIT", "RUN_3WAY"])
            got = json.loads((rig.rec / "producer_argv.json").read_text(encoding="utf-8"))
            base, want = _expected_producer_argv()
            self.assertEqual(got, want, "producer argv must equal the Wave 1F 8c s101 builder except name/label/out/save-state")
            diff_idx = [i for i, (a, b) in enumerate(zip(base, want)) if a != b]
            self.assertEqual(len(diff_idx), 4)
            self.assertEqual(Path((rig.rec / "producer_cwd.txt").read_text(encoding="utf-8")).resolve(), rig.run_dir.resolve())
            self.assertEqual(len(rig.calls("sbatch")), 1, "the job must never resubmit")

            # status while queued and after
            rs_q = rig.runner("status", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(rs_q.returncode, 0, rs_q.stdout + rs_q.stderr)
            self.assertIn("RUNNING", rs_q.stdout)
            rs = rig.runner("status")
            self.assertEqual(rs.returncode, 0, rs.stdout + rs.stderr)
            self.assertIn("END_CLASS=PASS", rs.stdout)
            self.assertIn("COMPLETED", rs.stdout)
            self._assert_clean_text(rs.stdout + rs.stderr, "status output", rig)

            # collect refuses while our job is still queued
            rc_q = rig.runner("collect", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(rc_q.returncode, 2, rc_q.stdout + rc_q.stderr)
            self.assertIn("COLLECT_STOP", rc_q.stdout)
            self.assertEqual(list(rig.run_dir.glob("ulsec_return_*.tgz")), [])

            rc = rig.runner("collect")
            self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
            self.assertIn("COLLECTED_OK", rc.stdout)
            self.assertIn("class=PASS", rc.stdout)
            self._assert_clean_text(rc.stdout + rc.stderr, "collect output", rig)
            tgz = rig.run_dir / f"ulsec_return_{JOBID}.tgz"
            self.assertTrue(tgz.is_file())
            self.assertFalse((rig.run_dir / f"collect_{JOBID}").exists(), "staging folder must be removed after packing")
            receipt_sha_npz = json.loads((rig.run_dir / JSON_REL).read_text(encoding="utf-8"))["state_npz_sha256"]
            with tarfile.open(tgz, "r:gz") as tf:
                mems = tf.getmembers()
                names = [m.name for m in mems]
                data = {}
                for m in mems:
                    self.assertTrue(m.isreg(), m.name)
                    self.assertEqual((m.uid, m.gid, m.uname, m.gname), (0, 0, "", ""), m.name)
                    self.assertFalse(m.name.startswith("/") or m.name.startswith("./") or ".." in m.name.split("/"), m.name)
                    self.assertFalse(m.name.endswith(".npz"), "state npz must stay on the server")
                    data[m.name] = tf.extractfile(m).read()
            for want in (JSON_REL, DONE_REL, OUT_REL + "/end_check.json", OUT_REL + "/env_ulsec.json",
                         OUT_REL + "/ulsec_job.log", OUT_REL + "/arm_logs/" + ARM + ".log",
                         OUT_REL + "/u10_cuda.json", "state_npz_record.txt", "slurm_stdout_record.txt",
                         "SHA256SUMS", "ulsec_job.sbatch", f"sacct_{JOBID}.txt"):
                self.assertIn(want, names, want)
            sums = {}
            for ln in data["SHA256SUMS"].decode("utf-8").splitlines():
                h, _, p = ln.partition("  ")
                sums[p] = h
            self.assertEqual(set(sums), set(names) - {"SHA256SUMS"})
            for p, h in sums.items():
                self.assertEqual(_sha(data[p]), h, p)
            self.assertIn(receipt_sha_npz, data["state_npz_record.txt"].decode("utf-8"))
            ec = json.loads(data[OUT_REL + "/end_check.json"].decode("utf-8"))
            self.assertEqual(ec["class"], "PASS")
            self.assertIs(ec["auto_resubmit"], False)
            for p, b in data.items():
                self._assert_clean_text(b.decode("utf-8", errors="ignore"), "collected " + p, rig)

            # sacct only with -j <our job id>; never a time-window query
            sacct_calls = rig.calls("sacct")
            self.assertTrue(sacct_calls)
            for c in sacct_calls:
                self.assertIn("-j " + JOBID, c)
                self.assertIsNone(re.search(r"(^|\s)(-S|--starttime|-E|--endtime)(\s|=|$)", c), c)

            # watch = 30 s status loop
            rw = rig.runner("watch")
            self.assertEqual(rw.returncode, 0, rw.stdout + rw.stderr)
            self.assertEqual(rig.calls("watch"), ["-n 30 bash ulsec_run.sh status"])
            self.assertEqual(Path((rig.logs / "watch_cwd.txt").read_text(encoding="utf-8").strip()).resolve(), rig.run_dir.resolve())

            # stop = our own job id only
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

    # ------------------------------------------------------------------ 06
    def test_06_collect_hygiene_and_identity_refusals(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_hyg_") as td:
            rig = self._rig(td)
            self.assertEqual(rig.runner("unpack").returncode, 0)
            self.assertEqual(rig.runner("start", "--confirm-first-author-go").returncode, 0)
            self.assertEqual(rig.job().returncode, 0)
            jlog = rig.run_dir / OUT_REL / "ulsec_job.log"
            orig = jlog.read_bytes()
            for tag, inj in (
                ("server_alias", "".join(("i", "b", "b")) + "-master"),
                ("home_path", "/" + "home/" + "someone/x"),
                ("account_name", "fakeacct"),
                ("runtime_home", str(rig.home)),
            ):
                jlog.write_bytes(orig + f"leak {inj}\n".encode("utf-8"))
                r = rig.runner("collect")
                self.assertEqual(r.returncode, 2, f"{tag}: collect must refuse\n{r.stdout}{r.stderr}")
                self.assertIn("COLLECT_REFUSED_HYGIENE", r.stdout, tag)
                self.assertNotIn("COLLECTED_OK", r.stdout, tag)
                self.assertEqual(list(rig.run_dir.glob("ulsec_return_*.tgz")), [], tag)
                self.assertFalse((rig.run_dir / f"collect_{JOBID}").exists(), f"{tag}: staging folder left behind")
                self.assertNotIn(inj, r.stdout + r.stderr, f"{tag}: refusal must not echo the matched text")
                self.assertIn("ulsec_job.log", r.stdout, f"{tag}: refusal must name the offending file")
                self._assert_clean_text(r.stdout + r.stderr, f"{tag} refusal output", rig)
            jlog.write_bytes(orig)
            ok = rig.runner("collect")
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("COLLECTED_OK", ok.stdout)
            # SELF-237 gate also guards collect
            bad = rig.runner("collect", extra={"FAKE_PYVER": "3.11.18 2.4.6 1.6.0"})
            self.assertNotEqual(bad.returncode, 0)
            self.assertNotIn("COLLECTED_OK", bad.stdout)
            # collect runs the pinned hygiene tool only: a drifted tool refuses before packing
            tool = rig.run_dir / "code" / "scripts" / "suyoung_3d_wave1g.py"
            tool_orig = tool.read_bytes()
            tool.write_bytes(tool_orig + b"\n# drift\n")
            drift = rig.runner("collect")
            self.assertEqual(drift.returncode, 2, drift.stdout + drift.stderr)
            self.assertIn("COLLECT_STOP", drift.stdout)
            self.assertNotIn("COLLECTED_OK", drift.stdout)
            tool.write_bytes(tool_orig)

    # ------------------------------------------------------------------ 07
    def test_07_recontact_fail_timeout_gates_and_no_resubmit(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_classes_") as td:
            base = Path(td)

            # recontact-only -> kept, marked UNLOAD_RECONTACT_HOLD
            rig = self._rig(str(base / "a"))
            self.assertEqual(rig.runner("unpack").returncode, 0)
            self.assertEqual(rig.runner("start", "--confirm-first-author-go").returncode, 0)
            rj = rig.job({"STUB_MODE": "recontact"})
            self.assertEqual(rj.returncode, 10, rj.stdout + rj.stderr)
            self.assertIn("END_CLASS=UNLOAD_RECONTACT_HOLD", rj.stdout)
            self.assertTrue((rig.run_dir / DONE_REL).is_file())
            rc = rig.runner("collect")
            self.assertEqual(rc.returncode, 0, rc.stdout + rc.stderr)
            self.assertIn("class=UNLOAD_RECONTACT_HOLD", rc.stdout)
            ec = json.loads((rig.run_dir / OUT_REL / "end_check.json").read_text(encoding="utf-8"))
            self.assertEqual(ec["class"], "UNLOAD_RECONTACT_HOLD")
            self.assertIn("탈압 재접촉", ec["mark"])
            self.assertEqual(len(rig.calls("sbatch")), 1)

            # producer failure -> TECH_ERROR, no automatic resubmission, rerun of the job script refuses
            rig = self._rig(str(base / "b"))
            self.assertEqual(rig.runner("unpack").returncode, 0)
            self.assertEqual(rig.runner("start", "--confirm-first-author-go").returncode, 0)
            rf = rig.job({"STUB_MODE": "fail"})
            self.assertNotEqual(rf.returncode, 0)
            self.assertIn("END_CLASS=TECH_ERROR", rf.stdout)
            self.assertTrue((rig.run_dir / FAILED_REL).is_file())
            self.assertFalse((rig.run_dir / DONE_REL).exists())
            self.assertEqual(len(rig.calls("sbatch")), 1, "no automatic resubmission after a failure")
            n_calls = len(rig.producer_calls())
            rr = rig.job()
            self.assertNotEqual(rr.returncode, 0, "a re-run of the job script must refuse (outputs exist)")
            self.assertEqual(len(rig.producer_calls()), n_calls, "producer must not run again")
            rs = rig.runner("start", "--confirm-first-author-go")
            self.assertNotEqual(rs.returncode, 0)
            self.assertEqual(len(rig.calls("sbatch")), 1)
            rcol = rig.runner("collect")
            self.assertEqual(rcol.returncode, 0, rcol.stdout + rcol.stderr)
            self.assertIn("class=TECH_ERROR", rcol.stdout)

            # time limit -> TIME_LIMIT_CUT (no resubmission); still queued -> NOT_FINISHED
            rig = self._rig(str(base / "c"))
            self.assertEqual(rig.runner("unpack").returncode, 0)
            self.assertEqual(rig.runner("start", "--confirm-first-author-go").returncode, 0)
            rq = rig.runner("endcheck", extra={"FAKE_SQUEUE_OURJOB": JOBID})
            self.assertEqual(rq.returncode, 12, rq.stdout + rq.stderr)
            self.assertIn("END_CLASS=NOT_FINISHED", rq.stdout)
            rt = rig.runner("endcheck", extra={"FAKE_SACCT_STATE": "TIMEOUT"})
            self.assertEqual(rt.returncode, 11, rt.stdout + rt.stderr)
            self.assertIn("END_CLASS=TIME_LIMIT_CUT", rt.stdout)
            rct = rig.runner("collect", extra={"FAKE_SACCT_STATE": "TIMEOUT"})
            self.assertEqual(rct.returncode, 0, rct.stdout + rct.stderr)
            self.assertIn("class=TIME_LIMIT_CUT", rct.stdout)
            ec = json.loads((rig.run_dir / OUT_REL / "end_check.json").read_text(encoding="utf-8"))
            self.assertIn("시간 제한 끊김", ec["mark"])
            self.assertEqual(len(rig.calls("sbatch")), 1)

            # in-job gates: U10, GPU count, interpreter versions, code pins -> producer RUN_3WAY never starts
            for tag, extra, prep in (
                ("u10", {"STUB_U10_FAIL": "1"}, None),
                ("two_gpus", {"CUDA_VISIBLE_DEVICES": "0,1"}, None),
                ("no_gpu", {"CUDA_VISIBLE_DEVICES": ""}, None),
                ("versions", {"FAKE_PYVER": "3.11.18 2.4.6 1.6.0"}, None),
                ("pins", {}, "drift"),
            ):
                rig = self._rig(str(base / ("g_" + tag)))
                self.assertEqual(rig.runner("unpack").returncode, 0)
                self.assertEqual(rig.runner("start", "--confirm-first-author-go").returncode, 0)
                if prep == "drift":
                    p = rig.run_dir / "code" / "scripts" / "suyoung_3d_stage4_dev.py"
                    p.write_bytes(p.read_bytes() + b"\n# drift\n")
                rg = rig.job(extra)
                self.assertNotEqual(rg.returncode, 0, f"{tag}: gate must stop the job\n{rg.stdout}{rg.stderr}")
                self.assertIn("GATE_FAIL", rg.stdout, tag)
                self.assertNotIn("RUN_3WAY", rig.producer_calls(), tag)
                self.assertTrue((rig.run_dir / FAILED_REL).is_file(), tag)
                self.assertEqual(len(rig.calls("sbatch")), 1, tag)

    # ------------------------------------------------------------------ 08
    def test_08_end_criteria_reject_each_broken_key_one_at_a_time(self):
        with tempfile.TemporaryDirectory(prefix="ulsec_endcrit_") as td:
            rig = self._rig(td)
            npz_b = b"synthetic-state-npz-" + ARM.encode("ascii") * 32

            def run_end() -> subprocess.CompletedProcess:
                return rig.runner("endcheck", "--files-only")

            def write_valid(rec_mut=None, marker_mut=None, rc="0", raw=None, npz_mut=None):
                rec = _valid_receipt(npz_b)
                if rec_mut is not None:
                    rec_mut(rec)
                jb = raw(rec) if raw is not None else (json.dumps(rec, indent=2) + "\n").encode("utf-8")
                marker = _marker_for(jb, npz_b, rc=rc)
                if marker_mut is not None:
                    marker_mut(marker)
                _write_set(rig.run_dir, None, npz_b, marker, raw_json=jb)
                if npz_mut is not None:
                    npz_mut(rig.run_dir / NPZ_REL)

            write_valid()
            ok = run_end()
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            self.assertIn("END_CLASS=PASS", ok.stdout)

            def setk(k, v):
                return lambda r: r.__setitem__(k, v)

            def delk(k):
                return lambda r: r.pop(k)

            def setv(k, v):
                return lambda r: r["verdict"].__setitem__(k, v)

            rec_breaks = [
                ("status_incomplete", setk("status", "AM_3WAY_INCOMPLETE")),
                ("status_missing", delk("status")),
                ("reached_target_false", setk("reached_target", False)),
                ("reached_target_str", setk("reached_target", "true")),
                ("reached_target_missing", delk("reached_target")),
                ("detached_false", setk("detached", False)),
                ("detached_int", setk("detached", 1)),
                ("detached_missing", delk("detached")),
                ("stabilization_false", setk("detach_stabilization_complete", False)),
                ("stabilization_missing", delk("detach_stabilization_complete")),
                ("recontact_true", setk("recontact_after_detach", True)),
                ("recontact_missing", delk("recontact_after_detach")),
                ("recontact_count_1", setk("recontact_event_count", 1)),
                ("nonfinite_1", setk("nonfinite_count", 1)),
                ("physics_result_true", setk("physics_result", True)),
                ("name_other", setk("name", SRC_ARM)),
                ("label_other", setk("label", "DEVELOPMENT_DATA_ONLY / WAVE1F_M3_8C_ROUTE_II_LAB20261014")),
                ("save_path_other", setk("save_state_path", "out_other/" + ARM + "_state.npz")),
                ("save_path_abs", setk("save_state_path", "/tmp/x/" + NPZ_REL)),
                ("cells_10", setk("cells_per_d_se", 10)),
                ("seed_202", setk("seed", 202)),
                ("pack_sha_other", setk("pack_sha256", "0" * 64)),
                ("bc_generation_other", setk("bc_fix_generation", "legacy")),
                ("mach_other", setk("platen_mach", 0.00125)),
                ("mu_am_se_other", setk("mu_am_se", 0.0)),
                ("target_other", setk("target_gpa", 0.25)),
                ("receipt_npz_sha_other", setk("state_npz_sha256", "0" * 64)),
                ("verdict_u4_false", setv("u4_real_load_verified", False)),
                ("verdict_detach_false", setv("detach_ok", False)),
                ("verdict_missing", delk("verdict")),
            ]
            for tag, mut in rec_breaks:
                write_valid(rec_mut=mut)
                r = run_end()
                self.assertNotEqual(r.returncode, 0, f"{tag}: must not pass\n{r.stdout}{r.stderr}")
                self.assertNotIn("END_CLASS=PASS", r.stdout, tag)
                self.assertIn("END_CLASS=TECH_ERROR", r.stdout, tag)

            marker_breaks = [
                ("rc_1", lambda m: m.__setitem__("rc", "1")),
                ("rc_2", lambda m: m.__setitem__("rc", "2")),
                ("arm_other", lambda m: m.__setitem__("arm", SRC_ARM)),
                ("json_sha_other", lambda m: m.__setitem__("json_sha256", "0" * 64)),
                ("npz_bytes_other", lambda m: m.__setitem__("npz_bytes", str(len(npz_b) + 1))),
                ("npz_sha_other", lambda m: m.__setitem__("npz_sha256", "0" * 64)),
                ("wall_over_12h", lambda m: m.__setitem__("wall_s", str(TWELVE_H + 1))),
                ("wall_not_digits", lambda m: m.__setitem__("wall_s", "9e3")),
            ]
            for tag, mut in marker_breaks:
                write_valid(marker_mut=mut)
                r = run_end()
                self.assertNotEqual(r.returncode, 0, f"{tag}: must not pass\n{r.stdout}{r.stderr}")
                self.assertNotIn("END_CLASS=PASS", r.stdout, tag)
                self.assertIn("END_CLASS=TECH_ERROR", r.stdout, tag)

            def flip(p: Path) -> None:
                b = bytearray(p.read_bytes())
                b[0] ^= 1
                p.write_bytes(bytes(b))

            file_breaks = [
                ("npz_bitflip", dict(npz_mut=flip)),
                ("npz_missing", dict(npz_mut=lambda p: p.unlink())),
                ("dup_key_json", dict(raw=lambda rec: (json.dumps(rec, indent=2)[:-2] + ',\n  "status": "AM_3WAY_PASS"\n}\n').encode("utf-8"))),
                ("nan_json", dict(raw=lambda rec: (json.dumps(dict(rec, springback_pct=float("nan")), indent=2) + "\n").encode("utf-8"))),
            ]
            for tag, kw in file_breaks:
                write_valid(**kw)
                r = run_end()
                self.assertNotEqual(r.returncode, 0, f"{tag}: must not pass\n{r.stdout}{r.stderr}")
                self.assertNotIn("END_CLASS=PASS", r.stdout, tag)

            write_valid()
            (rig.run_dir / DONE_REL).unlink()
            r = run_end()
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("END_CLASS=TECH_ERROR", r.stdout)

            # recontact-only record -> UNLOAD_RECONTACT_HOLD (kept); near-misses -> TECH_ERROR
            def recontact(rec):
                rec["status"] = "AM_3WAY_INCOMPLETE"
                rec["recontact_after_detach"] = True
                rec["recontact_event_count"] = 1
                rec["verdict"] = dict(RECONTACT_VERDICT)

            write_valid(rec_mut=recontact, rc="1")
            rr = run_end()
            self.assertEqual(rr.returncode, 10, rr.stdout + rr.stderr)
            self.assertIn("END_CLASS=UNLOAD_RECONTACT_HOLD", rr.stdout)
            for tag, extra_mut, rc in (
                ("recontact_rc0", None, "0"),
                ("recontact_rc2", None, "2"),
                ("recontact_count0", lambda r: r.__setitem__("recontact_event_count", 0), "1"),
                ("recontact_nonfinite", lambda r: r.__setitem__("nonfinite_count", 3), "1"),
                ("recontact_not_detached", lambda r: r.__setitem__("detached", False), "1"),
                ("recontact_verdict_finite_false", lambda r: r["verdict"].__setitem__("finite_ok", False), "1"),
                ("recontact_status_pass", lambda r: r.__setitem__("status", "AM_3WAY_PASS"), "1"),
            ):
                def mut(rec, _e=extra_mut):
                    recontact(rec)
                    if _e is not None:
                        _e(rec)

                write_valid(rec_mut=mut, rc=rc)
                r = run_end()
                self.assertNotIn(r.returncode, (0, 10), f"{tag}\n{r.stdout}{r.stderr}")
                self.assertIn("END_CLASS=TECH_ERROR", r.stdout, tag)

            # self-consistent INCOMPLETE records whose failure is NOT recontact -> TECH_ERROR, never HOLD
            def incomplete(verdict_key):
                def _m(rec):
                    rec["status"] = "AM_3WAY_INCOMPLETE"
                    rec["verdict"][verdict_key] = False
                    rec["verdict"]["u4_real_load_verified"] = False
                return _m

            for tag, vk in (("incomplete_unload_not_clean", "u4_unload_clean"),
                            ("incomplete_real_load_not_reached", "real_load_reached")):
                write_valid(rec_mut=incomplete(vk), rc="1")
                r = run_end()
                self.assertNotIn(r.returncode, (0, 10), f"{tag}\n{r.stdout}{r.stderr}")
                self.assertIn("END_CLASS=TECH_ERROR", r.stdout, tag)

    # ------------------------------------------------------------------ 09
    def test_09_static_rules_sacct_scancel_tar_interpreter(self):
        self.assertTrue(RUN_SH.is_file(), "ulsec_run.sh missing")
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
        self.assertIn("SELF-237", txt)
        self.assertIn("SELF-247", txt)
        self.assertIn("--no-requeue", txt)
        self.assertIn("watch -n 30", txt)
        for bad in ("NodeList", "%N", "%R", "--deadline"):
            self.assertNotIn(bad, txt, bad)
        self.assertIn(LABEL, txt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
