"""FINDING 1.  'start' looks for attempts on disk first and asks the queue / accounting afterwards.  A launch that is waiting in the queue (its number is in jobid.txt)
starts and is gone between the two: the command calls it 'over and recorded no attempt', sets its number aside and submits a second launch.
argv: [state]    A29_TREE=.../tree29 or tree291b"""
import os, sys
sys.path.insert(0, os.environ["A29"] + "/s")
import h29, subprocess, tempfile, time, json
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids, last
state = (sys.argv[1:] or ["NODE_FAIL"])[0]
from f1_lib import lost, show
if os.environ.get("RUNNER_COPY"): T.RUNNER = Path(os.environ["RUNNER_COPY"])
print("tool:", Path(drv.__file__).parents[1].name)
with tempfile.TemporaryDirectory(dir=os.environ["C291"]) as td:
    slurm, run, out, env = T._v29_folder(drv, Path(td), None); d = slurm.d
    sq = slurm.fake.bin / "squeue"; t = sq.read_text(); a = f'if [ -f "{d}/queue_$j" ]; then cat'
    assert t.count(a) == 1
    sq.write_text(t.replace(a, f'if [ -f "{d}/ask_hold" ]; then touch "{d}/asked"; while [ ! -f "{d}/ask_go" ]; do sleep 0.02; done; fi\n' + a))   # a queue that takes its time
    show("start", T._rsh(env, *T._V28_START)); print("   jobid.txt:", (run / "jobid.txt").read_text().strip(), "- the job waits in the queue")
    (d / "ask_hold").touch()
    p = subprocess.Popen(["bash", str(T.RUNNER), *T._V28_START], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)
    while not (d / "asked").exists() and p.poll() is None: time.sleep(0.01)
    lost(slurm, "700001"); slurm.over("700001", state)
    print(f"   ... start is given again; while it asks the queue for job 700001 that job starts, lands the start records of {len(list(out.glob('*/attempt_1/run_record.json')))} arms and is gone ({state})")
    (d / "ask_hold").unlink(); (d / "ask_go").touch(); o = p.communicate(timeout=60)[0]
    show("start (again)", subprocess.CompletedProcess([], p.returncode, o, ""))
    print("   jobid.txt:", (run / "jobid.txt").read_text().strip(), "| set aside:", sorted(x.name for x in run.glob("jobid.txt.over_*")), "| submitted:", slurm.submitted())
    if "700002" in slurm.submitted():
        rc, said = T._v28_job(drv, slurm, "700002"); slurm.over("700002", "FAILED"); print("job 700002 starts: rc", rc, "|", said.strip().splitlines()[-1][:120])
    show("status", T._rsh(env, "status"))
    fin = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids["R1"]]; print("   arm R1 reads:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:1])
    show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO)); show("start (third)", T._rsh(env, *T._V28_START)); show("release", T._rsh(env, "release"))
    (run / "jobid.txt").write_text("700001\n"); print("-- by hand: 700001 into jobid.txt"); show("status", T._rsh(env, "status")); show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO))
