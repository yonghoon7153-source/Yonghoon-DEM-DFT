"""The change's own sub-tests that it runs for 'one arm' only, given to the launch (0) and the nine-arm change (2)."""
import h29, os, signal as sg, tempfile, sys, shutil
from pathlib import Path
from h29 import T, drv, ids, show, last
kind = int(sys.argv[1]); label, suite, cmd = T._v29_kinds(drv)[kind]
L = T._V29_LOCK
def folder(td):
    s, r, o, e = T._v29_folder(drv, Path(td), suite); return s, r, o, e, T._v29_mark(r, suite, drv)
def once(what, slurm, run, mark, env, sub=("700001",)):
    p = T._rsh(env, *cmd)
    ok = mark.is_file() and mark.read_text() == "700001\n" and not (run / L).exists() and p.returncode == 2 and slurm.submitted() == list(sub)
    print(f"  {'ok  ' if ok else 'FAIL'} {what}: marker {mark.read_text().strip() if mark.is_file() else None}, lock {(run / L).exists()}, again rc {p.returncode} submitted {slurm.submitted()} | {last(p)[:110]}")
print("===", label)
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env, mark = folder(td); (slurm.d / "mode").write_text("refuse\n"); p = T._rsh(env, *cmd)
    print("  refused by the scheduler: rc", p.returncode, slurm.submitted(), mark.exists(), (run / L).exists()); (slurm.d / "mode").unlink()
    print("  later: rc", T._rsh(env, *cmd).returncode); once("refused, later submitted", slurm, run, mark, env)
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env, mark = folder(td); (slurm.d / "mode").write_text("lost_silent\n"); p = T._rsh(env, *cmd)
    (slurm.d / "mode").unlink(); (slurm.d / "silent").unlink(); q = T._rsh(env, *cmd)
    print("  lost + silent: rc", p.returncode, "| again rc", q.returncode, "names release:", "r3_run.sh release" in q.stdout, "|", last(q)[:80]); print("  release rc", T._rsh(env, "release").returncode); once("lost + silent, released", slurm, run, mark, env)
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env, mark = folder(td); mark.mkdir(); p = T._rsh(env, *cmd); q = T._rsh(env, *cmd); r = T._rsh(env, "release")
    print("  the number cannot be written: rc", p.returncode, q.returncode, r.returncode, slurm.submitted(), "|", last(p)[:90]); mark.rmdir(); print("  release rc", T._rsh(env, "release").returncode); once("number not written, released", slurm, run, mark, env)
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env, mark = folder(td)
    with T._v29_held(slurm, env, cmd) as p: os.killpg(p.pid, sg.SIGKILL); p.wait(timeout=60)
    shutil.rmtree(run / L, ignore_errors=True); p = T._rsh(env, *cmd); print("  lock removed by hand: rc", p.returncode, slurm.submitted(), "|", last(p)[:90]); once("lock removed by hand", slurm, run, mark, env)
