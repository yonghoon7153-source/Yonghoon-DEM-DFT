"""A launch accepted, its command killed at once (or: the queue silent), and the job is over before 'release' is given."""
import h29, os, signal, json, tempfile, sys
from pathlib import Path
from h29 import T, drv, ids, show, last
which = sys.argv[1]
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v29_folder(drv, Path(td), None)
    if which in ("killed_done", "killed_nodefail"):
        with T._v29_held(slurm, env, T._V28_START) as p:
            os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=60)
    elif which == "ctrl_c_twice":   # the queue answers slowly while the EXIT trap asks it: the operator presses Ctrl-C again
        import time
        d = slurm.d; sq = slurm.fake.bin / "squeue"; real = sq.read_text()
        T._mkexe(sq, f'if [ -f "{d}/reached" ]; then case "$*" in *"-n "*) touch "{d}/trap_asks"; sleep 4 ;; esac; fi\n' + real.split("\n", 1)[1])
        with T._v29_held(slurm, env, T._V28_START) as p:
            os.killpg(p.pid, signal.SIGINT)
            while not (d / "trap_asks").exists(): time.sleep(0.02)
            time.sleep(0.3); os.killpg(p.pid, signal.SIGINT); p.wait(timeout=60)
            print("start, Ctrl-C twice: the last line on the screen:", p.stdout.read().strip().splitlines()[-1][:120])
        sq.write_text(real)
        p = T._rsh(env, *T._V28_START); show("start again while the job waits in the queue", p)
    else:   # sbatch answers with an error, the queue is silent at that moment
        (slurm.d / "mode").write_text("lost_silent\n")
        p = T._rsh(env, *T._V28_START); show("start (sbatch: socket timed out, the queue silent)", p)
        (slurm.d / "mode").unlink()
    print("submitted so far:", slurm.submitted(), "| lock:", (run / T._V29_LOCK).is_dir(), "| jobid.txt:", (run / "jobid.txt").exists())
    slurm.queued("700001", "RUNNING")
    if which == "killed_nodefail":
        # the node dies: nine start records, no receipt
        T._v2_write(drv, out, T._v28_cut(drv, T.TAGS, env=drv.env_record(), job="700001"))
        slurm.over("700001", "NODE_FAIL")
    else:
        rc, said = T._v28_job(drv, slurm, "700001")
        print("job 700001 ran: rc", rc, last(type("P", (), {"stdout": said})()))
        slurm.over("700001", "COMPLETED")
    (slurm.d / "silent").unlink(missing_ok=True)
    snap = T._v28_snap(out)
    print("verdict of the records on disk:", T._v28_verdict(drv, out))
    print("what the records say about their job:", {json.loads((out / a / "attempt_1" / drv.RUN_RECORD_NAME).read_text())["job_id"] for a in ids.values()})
    show("status", T._rsh(env, "status"))
    show("bundle", T._rsh(env, "bundle"))
    show("release", T._rsh(env, "release"))
    show("status after release", T._rsh(env, "status"))
    for c in (("summary",), ("bundle",), ("bundle-partial",), ("rerun", "--arm", ids["R1"], *T._V28_GO)):
        show(" ".join(c[:3]), T._rsh(env, *c))
    p = T._rsh(env, *T._V28_START)
    show("start again, as release says", p)
    print("submitted now:", slurm.submitted())
    if "700002" in slurm.submitted():
        rc, said = T._v28_job(drv, slurm, "700002")
        print("job 700002 (nine arms asked for again): rc", rc)
        slurm.over("700002", "FAILED")
        same = {k: v for k, v in T._v28_snap(out).items() if "/" in k} == {k: v for k, v in snap.items() if "/" in k}
        print("records untouched:", same)
        show("status", T._rsh(env, "status"))
        show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO))
        show("bundle", T._rsh(env, "bundle"))
        print("verdict:", T._v28_verdict(drv, out))
        fin = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids["R1"]]
        print("R1:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:2])
        print("R1 if the number of the launch were asked:", (lambda r: (r["allowed"], r.get("reason"), r.get("next_attempt")))(
            drv.rerun_allowed(drv.load_out(out), ids["R1"], accounting={"700001": "NODE_FAIL" if which == "killed_nodefail" else "COMPLETED"})))
