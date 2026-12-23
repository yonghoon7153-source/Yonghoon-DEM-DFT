"""An honest run from its start to its end: the real runner, the real tool, the fake queue, the stand-in arm (no engine, no MPM step).

    python3 -B h1_honest_run.py TREE
Story 1  check, launch (nine workers), R9 stops itself at its wall limit, status, a second look at the finished arms (no rerun of them), the one rerun of
         R9, no third one, status, summary, bundle, the archive unpacked and verified.
Story 2  launch, the node is lost while all nine arms compute, status, the nine-arm environment change, no second one, status, summary, bundle.
Every job gets the arguments of its own batch file, word for word."""
import contextlib, copy, io, json, os, shlex, signal, sys, tarfile, tempfile, time
from pathlib import Path
from unittest import mock

TREE = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(TREE / "scripts"))
import coating_mpm_stage3b0_r3 as d  # noqa: E402
import test_coating_mpm_stage3b0_r3 as t  # noqa: E402

IDS = {tag: s["arm_id"] for tag, s in d.spec_by_tag().items()}
VALS = t.s202_values()
GO = t._V28_GO
wrong = []


def want(what, ok):
    if not ok:
        wrong.append(what)
    print(f"      {'ok ' if ok else 'NOT'} {what}")


def sh(env, td, *cmd, rc=0):
    p = t._rsh(env, *cmd)
    last = [ln for ln in p.stdout.strip().splitlines() if not ln.startswith("watch:")][-1]
    print(f"$ r3_run.sh {' '.join(cmd)}\n   rc {p.returncode}: " + last.replace(str(TREE), "<code>").replace(td, "<tmp>")[:330])
    want(f"rc {rc}", p.returncode == rc)
    return p.stdout


def job(slurm, jid, make, env_record=None, lost=False):
    """the submitted job in a process of its own, its workers in processes of theirs"""
    line = next(ln for ln in slurm.script(jid).splitlines() if " --run " in ln)
    argv = shlex.split(line)
    argv = argv[argv.index("--run"):]
    slurm.queued(jid, "RUNNING")
    pid = os.fork()
    if pid == 0:
        code = 7
        try:
            with t._v27_arm(d, make, job=jid), contextlib.ExitStack() as st:
                if env_record is not None:
                    st.enter_context(mock.patch.object(d, "env_record", env_record))
                code = d.main(argv)
        except BaseException:  # noqa: BLE001 - a lost pool ends the job
            code = 1
        finally:
            os._exit(code)
    rc = os.waitstatus_to_exitcode(os.waitpid(pid, 0)[1])
    print(f"  job {jid}: {' '.join(a if '/' not in a else '<' + Path(a).name + '>' for a in argv)[:300]}\n   ends with {rc}")
    slurm.over(jid, "NODE_FAIL" if lost else "COMPLETED" if rc == 0 else "FAILED")
    return rc


def unpack(run, name):
    with tempfile.TemporaryDirectory() as td, tarfile.open(run / name, "r:gz") as tf:
        tf.extractall(td, filter="data")
        said = io.StringIO()
        with contextlib.redirect_stdout(said):
            rc = d.main(["--verify-out", "--out", td])
        return rc, d.evaluate_r3(d.load_out(Path(td)), accounting=d.load_accounting(Path(td)))["verdict"]


def left(run):
    names = [p.name for p in run.rglob("*")]
    return sorted(n for n in names if n.startswith((".s3r3_call", ".s3r3_submitting", ".attempt_")) or ".tmp" in n or n.endswith((".turn", ".new")))


print("=== story 1: one arm stops at its wall limit, and gets its one rerun")
with tempfile.TemporaryDirectory() as td:
    slurm, run, out, env = t._v29_folder(d, Path(td), None)

    def make(sp, att):
        if sp["tag"] == "R9" and att == 1:
            return t.make_receipt(d, "R9", vals=VALS["R9"], core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
        return t.make_receipt(d, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
    sh(env, td, "check")
    sh(env, td, *t._V28_START)
    sh(env, td, "status")
    want("the job ends with 0", job(slurm, "700001", make) == 0)
    want("nine arms, one mark in every attempt folder", len(list(out.glob("*/attempt_1/owner.txt"))) == 9 and len(list(out.glob("*/attempt_1/arm_receipt.json"))) == 9)
    want("arms_done=9/9", "arms_done=9/9" in sh(env, td, "status"))
    sh(env, td, *t._V28_START, rc=2)
    sh(env, td, "rerun", "--arm", IDS["R1"], *GO, rc=2)
    sh(env, td, "rerun", "--arm", IDS["R9"], *GO)
    want("the rerun's job ends with 0", job(slurm, "700002", make) == 0)
    sh(env, td, "rerun", "--arm", IDS["R9"], *GO, rc=2)
    sh(env, td, "status")
    want("two submissions in all", slurm.submitted() == ["700001", "700002"])
    sh(env, td, "summary")
    sh(env, td, "bundle")
    want("the archive verifies and says PASS (synthetic numbers)", unpack(run, "r3_receipt.tgz") == (0, d.VERDICT_PASS))
    sh(env, td, "bundle-partial")
    want(f"no temporary file or folder is left {left(run) or ''}", not left(run))

print("=== story 2: the node is lost with all nine arms, and the software environment is another one by now")
with tempfile.TemporaryDirectory() as td:
    slurm, run, out, env = t._v29_folder(d, Path(td), None)
    flags = Path(td) / "computing"
    flags.mkdir()

    def cut(sp, att):
        signal.signal(signal.SIGTERM, signal.SIG_IGN)   # the node takes all workers at once: none of them has time for an ending
        (flags / sp["tag"]).touch()
        end = time.time() + 60
        while len(list(flags.iterdir())) < 9 and time.time() < end:
            time.sleep(0.01)
        os._exit(66)
    sh(env, td, *t._V28_START)
    want("the job is lost", job(slurm, "700001", cut, lambda: copy.deepcopy(t._V2_OLD_ENV), lost=True) != 0)
    want("nine start records, no receipt", len(list(out.glob("*/attempt_1/run_record.json"))) == 9 and not list(out.glob("*/attempt_*/arm_receipt.json")))
    sh(env, td, "status")
    sh(env, td, "bundle", rc=2)
    sh(env, td, *t._V28_CHANGE)
    want("the change's job ends with 0", job(slurm, "700002", lambda sp, att: t.make_receipt(d, sp["tag"], vals=VALS[sp["tag"]], attempt=att)) == 0)
    sh(env, td, *t._V28_CHANGE, rc=2)
    sh(env, td, "status")
    rr = json.loads((out / IDS["R1"] / "attempt_2" / d.RUN_RECORD_NAME).read_text(encoding="utf-8"))
    want(f"the reason and the launch's end stand in the records: {rr['env_change_reason']} {rr['earlier_job_states']}",
         (rr["env_change_reason"], rr["earlier_job_states"]) == ("synthetic_change", {"700001": "NODE_FAIL"}))
    want("two submissions in all", slurm.submitted() == ["700001", "700002"])
    sh(env, td, "summary")
    sh(env, td, "bundle")
    want("the archive verifies and says PASS (synthetic numbers)", unpack(run, "r3_receipt.tgz") == (0, d.VERDICT_PASS))
    want(f"no temporary file or folder is left, but those of the lost workers {left(run)}", all(n.startswith(".attempt_1.reserve.") for n in left(run)))
print("=== " + ("everything as wanted" if not wrong else f"{len(wrong)} NOT as wanted: {wrong}"))
raise SystemExit(bool(wrong))
