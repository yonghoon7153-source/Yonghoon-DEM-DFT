"""Accounting answers read by the runner's status (fake sacct / squeue in a temp folder; no server).  Same as Codex
surface.py's first loop with more answer forms; runs on v2.3 and v2.4 copies."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, tempfile
from pathlib import Path
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False))
sp = d.spec_by_tag()["R1"]
aid = sp["arm_id"]
def trial(label, sacct_body, squeue_state=None):
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        fake = t._FakeSlurm(root)
        run = root / "run"
        run.mkdir()
        (run / ".s3r3_stage_marker").write_text(t.REGISTRATION + "\n")
        env = t._renv(root, fake, run)
        jid = "999123"
        (run / "jobid.txt").write_text(jid + "\n")
        if squeue_state is None:
            fake.set("jrc", "1")
        else:
            fake.set("jrc", "0")
            (fake.ctl / "state").write_text(squeue_state, encoding="utf-8")
        rr = t.run_record(d, "R1", cause="STARTED", job_id=jid)
        out = run / "out"
        arm = out / aid / "attempt_1"
        arm.mkdir(parents=True)
        (arm / d.RUN_RECORD_NAME).write_text(json.dumps(rr))
        t._mkexe(fake.bin / "sacct", sacct_body)
        status = t._rsh(env, "status")
        acc = d.load_accounting(out)
        res = d.classify_attempt(None, rr, sp, accounting=acc)
        allow = d.rerun_allowed(d.load_out(out), aid, accounting=acc)
        line = next((ln for ln in status.stdout.splitlines() if "state=" in ln), "")
        st = next((w for w in line.split() if w.startswith("state=")), None)
        show(label, status_rc=status.returncode, shown=st, recorded=acc.get(jid), cls=res["class"], allowed=allow["allowed"],
             submitted=fake.calls())
def echo(*lines, rc=0):
    body = "".join("printf '%s\\n' " + json.dumps(x) + "\n" for x in lines)
    return body + f"exit {rc}\n"
for raw in ["TIMEOUT|", "TIMEOUT", "CANCELLED by 123", "CANCELLED by 123|", "CANCELLED by \u0661\u0662\u0663", "CANCELLED by 12 3",
            "CANCELLED by ", "CANCELLED by 123||", "TIMEOUT||", " TIMEOUT|", "TIMEOUT |", "timeout|", "OUT_OF_MEMORY|",
            "OUT_OF_MEMORY+", "COMPLETED|", "TIMEOUT|\r"]:
    trial(repr(raw), echo(raw))
trial("two lines TIMEOUT|", echo("TIMEOUT|", "TIMEOUT|"))
trial("blank line then TIMEOUT|", echo("", "TIMEOUT|"))
trial("squeue RUNNING2 (sacct TIMEOUT|)", echo("TIMEOUT|"), squeue_state="RUNNING2\n")
trial("squeue two lines (sacct TIMEOUT|)", echo("TIMEOUT|"), squeue_state="RUNNING\nRUNNING\n")
trial("squeue TIMEOUT| (sacct TIMEOUT|)", echo("TIMEOUT|"), squeue_state="TIMEOUT|\n")
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
