"""FINDING 2.  set_marker_aside renames whatever number the marker holds, and a command does not look at its lock again before it goes on.  The unchanged runner; nothing is suspended:
the queue's answer to one command (A, on login node 1) comes late.  On login node 2 'ps' does not show A.   argv: launch | rerun     RUNNER_COPY = a changed runner"""
import os, sys
sys.path.insert(0, os.environ["A29"] + "/s")
import h29, subprocess, tempfile, time, json, shutil
from pathlib import Path
from unittest import mock
from h29 import T, drv, ids, last
from f1_lib import lost, show
if os.environ.get("RUNNER_COPY"): T.RUNNER = Path(os.environ["RUNNER_COPY"])
kind = {"launch": 0, "rerun": 1}[(sys.argv[1:] or ["launch"])[0]]
label, suite, cmd = T._v29_kinds(drv)[kind]
if kind:      # a first run made later (attempt 1 of an arm that never started): its one rerun is still open
    suite = T._v28_done(drv, [t for t in T.TAGS if t != "R1"], vals=T.s202_values()); cmd = ("rerun", "--arm", ids["R1"], *T._V28_GO)
with tempfile.TemporaryDirectory(dir=os.environ["C291"]) as td:
    slurm, run, out, env = T._v29_folder(drv, Path(td), suite); d = slurm.d; mark = run / ("jobid.txt" if kind == 0 else f"rerun_{ids['R1']}_attempt_1.jobid")
    if kind: slurm.over(T._V28_LAUNCH, "COMPLETED")
    sq = slurm.fake.bin / "squeue"; real = slurm.fake.bin / "squeue_real"; sq.rename(real)
    T._mkexe(sq, f'case "$*" in *" -n "*"%i"*) if [ -f "{d}/late" ]; then rm -f "{d}/late"; a=$("{real}" "$@"); r=$?; touch "{d}/late_asked"; while [ ! -f "{d}/late_go" ]; do sleep 0.02; done; printf "%s\\n" "$a"; exit $r; fi ;; esac\nexec "{real}" "$@"\n')
    node2 = Path(td) / "node2"; node2.mkdir(); T._mkexe(node2 / "ps", "exit 1\n"); env2 = dict(env, PATH=f"{node2}:{env['PATH']}")
    marker = lambda: (mark.read_text().strip() if mark.exists() else None, {x.name.split(mark.name)[1]: x.read_text().strip() for x in run.glob(mark.name + ".over_*")})
    show(f"{cmd[0]} (an earlier submission)", T._rsh(env, *cmd)); slurm.over("700001", "CANCELLED"); print("   job 700001 is cancelled while it waits | marker", marker())
    (d / "late").touch()
    A = subprocess.Popen(["bash", str(T.RUNNER), *cmd], env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, stdin=subprocess.DEVNULL)
    while not (d / "late_asked").exists() and A.poll() is None: time.sleep(0.02)
    print(f"   login node 1: {cmd[0]} (A) waits for the queue's answer; the connection to node 1 is lost")
    show("   login node 2: " + cmd[0], T._rsh(env2, *cmd)); show("   login node 2: release", T._rsh(env2, "release")); show("   login node 2: " + cmd[0], T._rsh(env2, *cmd)); print("   marker", marker())
    if kind == 0: lost(slurm, "700002")
    else:
        pid = os.fork()
        if pid == 0:
            try: T._v28_job(drv, slurm, "700002", lambda sp, att: os._exit(66))
            finally: os._exit(9)
        os.waitpid(pid, 0)
    print("   job 700002 starts, writes its number, computes:", len(list(out.glob("*/attempt_1/run_record.json"))), "run records in the folder | marker", marker())
    slurm.queued("700002", "RUNNING")      # it goes on computing
    (d / "late_go").touch(); o = A.communicate(timeout=60)[0]; show("   login node 1: A gets its answer and goes on", subprocess.CompletedProcess([], A.returncode, o, "")); print("   marker", marker(), "| submitted", slurm.submitted())
    if "700003" in slurm.submitted():
        rc, said = T._v28_job(drv, slurm, "700003"); slurm.over("700003", "FAILED"); print("   job 700003 starts: rc", rc, "|", said.strip().splitlines()[-1][:150])
    slurm.over("700002", "TIMEOUT"); print("   job 700002 is cut by its time limit")
    show("status", T._rsh(env, "status")); fin = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids["R1"]]
    print("   arm R1 (cut by TIMEOUT, one rerun is allowed) reads:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:1])
    show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO)); show("release", T._rsh(env, "release")); show("start", T._rsh(env, *T._V28_START))
    mark.write_text("700002\n"); print("-- by hand: 700002 into", mark.name); show("rerun R1", T._rsh(env, "rerun", "--arm", ids["R1"], *T._V28_GO))
