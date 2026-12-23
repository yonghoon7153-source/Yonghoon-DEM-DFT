"""E: whole honest ways through the deployed kit: the block is pasted into a home folder of its own, the code bundle is unpacked beside it, the
runner is the installed one, Slurm is a stand-in, every arm function is a stand-in (no MPM step; the probe is a written record, it is
not run).  Then the return archive is unpacked elsewhere and judged by the deployed copy and by the repository's.

    python3 e_honest.py [--ways first,node,...] [--with umask,nolinks,otherfs]
"""
from __future__ import annotations

import argparse
import contextlib
import errno
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path
from unittest import mock

import common


class Kit:
    def __init__(self, t, drv, tree: Path, extra: set) -> None:
        self.t, self.drv, self.extra = t, drv, extra
        self.root = Path(tempfile.mkdtemp(prefix="atke_", dir="/dev/shm" if os.path.isdir("/dev/shm") else None))
        self.home = self.root / "home"
        self.home.mkdir()
        self.run = self.home / "coating_r3_20261216"
        self.slurm = t._V28Slurm(self.root)
        t._v29_slurm(self.slurm)
        e = {k: v for k, v in os.environ.items() if not k.startswith("S3R3_")}
        e.update(HOME=str(self.home), USER="tester", S3R3_PY=t._key_py(), PATH=f"{self.slurm.fake.bin}:{e.get('PATH', '')}")
        if os.environ.get("ATK_BASH"):       # <folder with another bash in it>[:<folder with its library>]
            d, _, lib = os.environ["ATK_BASH"].partition(":")
            e["PATH"] = f"{self.slurm.fake.bin}:{d}:{e['PATH']}"
            e["LD_LIBRARY_PATH"] = lib
        self.env = e
        v = subprocess.run([shutil.which("bash", path=e["PATH"]), "-c", "echo $BASH_VERSION"], env=e, capture_output=True, text=True).stdout.strip()
        print("   bash", v)
        self.others: list[Path] = []
        if "nolinks" in extra:
            t._mkexe(self.slurm.fake.bin / "ln", "echo 'ln: failed to create hard link: Operation not supported' >&2; exit 1\n")
        self.install(tree)
        if "otherfs" in extra:
            o = Path(tempfile.mkdtemp(prefix="atke_out_", dir=os.environ["COAT_ATK_WORK"]))
            assert os.stat(o).st_dev != os.stat(self.run).st_dev
            self.others.append(o)
            (self.run / "out").symlink_to(o)

    @property
    def out(self) -> Path:
        return self.run / "out"

    def install(self, tree: Path) -> None:
        """The code bundle of this tree, then its block pasted into bash: it runs 'check'."""
        code = self.run / "code"
        shutil.rmtree(code, ignore_errors=True)
        code.mkdir(parents=True)
        tgz = self.root / "r3_code.tgz"
        subprocess.run([sys.executable, "-B", str(tree / "scripts" / "make_coating_stage3b0_r3_block.py"), "--make-code-tgz", str(tgz)], check=True, capture_output=True)
        with tarfile.open(tgz) as tf:
            tf.extractall(code, **({"filter": "data"} if sys.version_info >= (3, 12) else {}))
        p = subprocess.run([shutil.which("bash", path=self.env["PATH"])], input=(tree / common.KIT / "r3_block.txt").read_text(encoding="utf-8"), env=self.env, capture_output=True, text=True, timeout=600, umask=self.um())
        self.need("block + check", p, 0, "CHECK_OK")

    def um(self) -> int:
        return 0o077 if "umask" in self.extra else 0o022

    def sh(self, *cmd) -> subprocess.CompletedProcess:
        return subprocess.run([shutil.which("bash", path=self.env["PATH"]), str(self.run / "r3_run.sh"), *cmd], env=self.env, capture_output=True, text=True, timeout=900, umask=self.um())

    def need(self, what: str, p, rc: int, text: str = "") -> subprocess.CompletedProcess:
        last = (p.stdout.strip().splitlines() or ["-"])[-1]
        ok = p.returncode == rc and text in p.stdout
        noise = [ln for ln in p.stderr.strip().splitlines() if "ln: failed" not in ln]
        print(f"   {'ok ' if ok else 'BAD'} {what}: rc={p.returncode} {last[:170].replace(str(self.run), '<run>')}{' | stderr: ' + noise[0][:160] if noise else ''}", flush=True)
        self.bad = getattr(self, "bad", 0) + (not ok)
        return p

    def look(self, what: str, got, want) -> None:
        ok = got == want
        self.bad = getattr(self, "bad", 0) + (not ok)
        print(f"   {'ok ' if ok else 'BAD'} {what}: {got}{'' if ok else f' (wanted {want})'}", flush=True)

    def probe_record(self) -> None:
        t, drv = self.t, self.drv
        st = drv.prelaunch_rule(t._probe_rec(36, drv.C0_PROBE_MS[36]), t._probe_rec(48, drv.C0_PROBE_MS[48]), workers=9, slurm_mem_gb=32, steps=200)
        (self.run / drv.PROBE_NAME).write_text(json.dumps(st), encoding="utf-8")
        (self.run / ".s3r3_probe_status").write_text("LAUNCH_OK\n", encoding="utf-8")

    def job(self, jid: str, *, limit=(), full=(), cut: str | None = None, env_record=None) -> int:
        """The job's own run line, given to the tool in this process with the stand-in arms.  limit: arms that stop at their wall limit;
        full: arms whose start meets a full disk; cut = 'node': the machine is lost while the first arm runs."""
        t, drv = self.t, self.drv
        vals = t.s202_values()

        def make(sp, att):
            if cut == "node":
                os._exit(77)
            if sp["tag"] in limit:
                return t.make_receipt(drv, sp["tag"], vals=vals[sp["tag"]], attempt=att, core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
            return t.make_receipt(drv, sp["tag"], vals=vals[sp["tag"]], attempt=att)
        real = drv._atomic_write_bytes

        def write(path, data):
            if any(f"/{drv.spec_by_tag()[x]['arm_id']}/" in str(path) for x in full):
                raise OSError(errno.ENOSPC, "synthetic")
            return real(path, data)

        def link(*_a, **_k):
            raise OSError(errno.EPERM, "synthetic")
        (self.slurm.d / f"queue_{jid}").write_text("RUNNING\n")
        old = os.umask(self.um())
        try:
            with contextlib.ExitStack() as st:
                if full:
                    st.enter_context(mock.patch.object(drv, "_atomic_write_bytes", write))
                if "nolinks" in self.extra:
                    st.enter_context(mock.patch.object(os, "link", link))
                if env_record is not None:
                    st.enter_context(mock.patch.object(drv, "env_record", lambda: json.loads(json.dumps(env_record))))
                if cut == "node":
                    return t._v27_child(lambda: t._v28_job(drv, self.slurm, jid, make)[0])
                rc, said = t._v28_job(drv, self.slurm, jid, make)
                self.said = said
                return rc
        finally:
            os.umask(old)

    def over(self, jid: str, state: str) -> None:
        self.slurm.over(jid, state)

    def home_again(self, kind: str = "bundle") -> dict:
        """The archive is made, taken away, unpacked in an empty folder and judged there, by the deployed copy and by the repository's."""
        tag = {"bundle": "BUNDLED", "bundle-partial": "BUNDLED_PARTIAL"}[kind]
        self.need(kind, self.sh(kind), 0, tag)
        back = self.root / f"back_{kind}_{len(list(self.root.glob('back_*')))}"
        with tarfile.open(self.run / ("r3_receipt.tgz" if kind == "bundle" else "r3_partial_receipt.tgz")) as tf:
            names = tf.getnames()
            tf.extractall(back, **({"filter": "data"} if sys.version_info >= (3, 12) else {}))
        self.look("no owner's mark or private name in the archive", [n for n in names if self.drv.__dict__.get("OWNER_NAME", "owner.txt") in n or "/." in n], [])
        rcs = []
        for root in (self.run / "code", Path(self.drv.__file__).resolve().parents[1]):
            p = subprocess.run([sys.executable, "-I", "-B", str(root / self.t.DRIVER_REL), "--verify-out", "--out", str(back)], capture_output=True, text=True, timeout=600)
            rcs.append(p.returncode)
        self.look("--verify-out there, by the deployed copy and the repository's", rcs, [0, 0] if kind == "bundle" else [2, 2])
        here, there = self.t._v29_state(self.drv, self.out), self.t._v29_state(self.drv, back)
        self.look("the unpacked folder says what the run folder says", here == there, True)
        return there

    def close(self) -> None:
        shutil.rmtree(self.root, ignore_errors=True)
        for o in self.others:
            shutil.rmtree(o, ignore_errors=True)


def rerun(k: Kit, tag: str, jid: str) -> None:
    aid = k.drv.spec_by_tag()[tag]["arm_id"]
    k.need(f"rerun {tag}", k.sh("rerun", "--arm", aid, *k.t._V28_GO), 0, f"job_id={jid}")


def way_first(k: Kit) -> None:
    """start; one arm stops at its wall limit, one could not start (full disk); both again; summary; archive."""
    k.probe_record()
    k.need("start", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.need("start again while it waits", k.sh(*k.t._V28_START), 2, "STOP")
    k.need("status while it waits", k.sh("status"), 0, "state=PENDING")
    k.look("the job's exit code", k.job("700001", limit=("R1",), full=("R9",)), 0)
    k.over("700001", "COMPLETED")
    k.need("status when it is over", k.sh("status"), 0, "state=LEFT_QUEUE_ACCOUNTING_COMPLETED")
    st = k.home_again("bundle-partial")
    k.look("may run again / for the first time", {x: st[x][3] for x in k.t.TAGS if st[x][3]}, {"R1": True, "R9": True})
    rerun(k, "R1", "700002")
    rerun(k, "R9", "700003")
    k.look("job of R1", k.job("700002"), 0)
    k.look("job of R9", k.job("700003"), 0)
    for j in ("700002", "700003"):
        k.over(j, "COMPLETED")
    k.need("status", k.sh("status"), 0, "arms_done=9/9")
    k.need("summary", k.sh("summary"), 0, "SUMMARY_WRITTEN")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def way_node(k: Kit) -> None:
    """the node is lost while the arms run, and with it the software environment: nine arms once more in another one."""
    k.probe_record()
    k.need("start", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.look("the node is lost", k.job("700001", cut="node", env_record=k.t._V2_OLD_ENV), 77)
    # the launch's nine workers have all started on a real node; here they run one after the other: the other eight get their start record
    k.t._v2_write(k.drv, k.out, {x: v for x, v in k.t._v28_cut(k.drv, k.t.TAGS, env=k.t._V2_OLD_ENV, job="700001").items() if not (k.out / k.drv.spec_by_tag()[x]["arm_id"]).is_dir()})
    k.over("700001", "NODE_FAIL")
    k.need("status", k.sh("status"), 0, "LEFT_QUEUE_ACCOUNTING_NODE_FAIL")
    k.need("one arm again, in another environment", k.sh("rerun", "--arm", k.drv.spec_by_tag()["R1"]["arm_id"], *k.t._V28_GO), 2, "RERUN_ENV_DIFFERS")
    k.need("rerun-env", k.sh(*k.t._V28_CHANGE), 0, "SUBMITTED_ENV_CHANGE job_id=700002")
    k.need("rerun-env again while it waits", k.sh(*k.t._V28_CHANGE), 2, "STOP")
    k.look("its job", k.job("700002"), 0)
    k.over("700002", "COMPLETED")
    k.need("status", k.sh("status"), 0, "arms_done=9/9")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def way_nine(k: Kit) -> None:
    """the node is lost, the environment is not: each of the nine arms again, one after the other."""
    k.probe_record()
    k.need("start", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.look("the node is lost", k.job("700001", cut="node"), 77)
    k.t._v2_write(k.drv, k.out, {x: v for x, v in k.t._v28_cut(k.drv, k.t.TAGS, env=k.drv.env_record(), job="700001").items() if not (k.out / k.drv.spec_by_tag()[x]["arm_id"]).is_dir()})
    k.over("700001", "NODE_FAIL")
    for i, tag in enumerate(k.t.TAGS):
        jid = str(700002 + i)
        rerun(k, tag, jid)
        k.look(f"job of {tag}", k.job(jid), 0)
        k.over(jid, "COMPLETED")
    k.need("status", k.sh("status"), 0, "arms_done=9/9")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def way_cancelled(k: Kit) -> None:
    """the launch is cancelled before it started; the same command again."""
    k.probe_record()
    k.need("start", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.over("700001", "CANCELLED by 1000")
    k.need("start again", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700002")
    k.look("its job", k.job("700002"), 0)
    k.over("700002", "COMPLETED")
    k.need("status", k.sh("status"), 0, "arms_done=9/9")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def way_upgrade(k: Kit) -> None:
    """the folder was made by the version before (check, probe record, start, what a killed command of it left); its job never started; then
    the new kit is installed over it."""
    k.probe_record()
    k.need("start (version before)", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.out.mkdir(exist_ok=True)
    for f in (k.run / ".s3r3_submit_accounting.77", k.run / ".s3r3_sacct_out.77", k.run / ".s3r3_squeue_err.77", k.out / ".job_accounting_round.77"):
        f.write_text("700001 TIMEOUT\n", encoding="utf-8")
    k.over("700001", "CANCELLED by 1000")
    k.install(common.tree("new"))
    k.need("status (new kit)", k.sh("status"), 0, "LEFT_QUEUE_ACCOUNTING_CANCELLED")
    k.need("start again (new kit)", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700002")
    k.look("its job", k.job("700002"), 0)
    k.over("700002", "COMPLETED")
    k.need("status", k.sh("status"), 0, "arms_done=9/9")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def way_upgrade_pending(k: Kit) -> None:
    """the same, but the old job is still waiting when the kit is replaced, and starts afterwards (its run line has no end word)."""
    k.probe_record()
    k.need("start (version before)", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700001")
    k.install_quiet = True
    (k.slurm.d / "queue_700001").unlink()          # so that the block's check does not see a job of the same name
    k.install(common.tree("new"))
    k.look("the old job starts with the new tool: it computes nothing", (k.job("700001"), [p.name for p in k.out.glob("*/attempt_*")]), (2, []))
    print("      it said:", k.said.strip().splitlines()[-1][:160])
    k.over("700001", "FAILED")
    k.need("start again (new kit)", k.sh(*k.t._V28_START), 0, "SUBMITTED job_id=700002")
    k.look("its job", k.job("700002"), 0)
    k.over("700002", "COMPLETED")
    k.look("verdict in the unpacked archive", k.home_again()["verdict"], k.drv.VERDICT_PASS)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ways", default="first,node,nine,cancelled,upgrade,upgrade_pending")
    ap.add_argument("--with", dest="extra", default="")
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    bad = 0
    print(f"python {sys.version.split()[0]} numpy {drv.np.__version__} tree={a.tree} with={a.extra or '-'}")
    for w in a.ways.split(","):
        print(f"== {w}: {globals()['way_' + w].__doc__.strip().splitlines()[0]}", flush=True)
        k = Kit(t, drv, common.tree("old" if w.startswith("upgrade") else a.tree), set(a.extra.split(",")) - {""})
        try:
            globals()["way_" + w](k)
        except Exception as exc:  # noqa: BLE001
            print(f"   BAD raised {type(exc).__name__}: {str(exc)[:300]}")
            k.bad = getattr(k, "bad", 0) + 1
        bad += k.bad
        k.close()
    print(f"python {sys.version.split()[0]} with={a.extra or '-'} ways={a.ways} bad={bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
