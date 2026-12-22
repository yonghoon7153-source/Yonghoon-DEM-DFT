"""EXP 7.  The run folder is read-only for the job (a real read-only bind mount in a private mount namespace), its results folder is not; the number is in the marker or not.
Then the folder is read-only for the operator's commands as well while a finished / cut set is in it.   (run by: unshare -m)"""
from c291 import *
def sh(*c): return subprocess.run(c, capture_output=True, text=True, check=True)
sh("mount", "--make-rprivate", "/")
def ro(run, out): sh("mount", "--bind", str(run), str(run)); sh("mount", "--bind", str(out), str(out)); sh("mount", "-o", "remount,bind,ro", str(run)); sh("mount", "--bind", "-o", "rw", "/proc/self/cwd", "/proc/self/cwd") if False else None
for kind in (0, 1):
    for numbered in (True, False):
        with tmp() as td:
            f = F(td, kind); f.out.mkdir(exist_ok=True); hold = f.td / "rw_out"; hold.mkdir()
            p = f.submit(None if numbered else "late"); j = f.jobs()[-1]
            sh("mount", "--bind", str(f.run), str(f.run)); sh("mount", "-o", "remount,bind,ro", str(f.run)); sh("mount", "--bind", str(f.run / "out"), str(hold))
            # the results folder writable again: a second bind of the same folder from the writable side
            sh("umount", str(hold)); sh("umount", str(f.run)); sh("mount", "--bind", str(f.out), str(hold)); sh("mount", "--bind", str(f.run), str(f.run)); sh("mount", "-o", "remount,bind,ro", str(f.run)); sh("mount", "--bind", str(hold), str(f.out))
            try: (f.run / "x").touch(); w = "writable?!"
            except OSError as e: w = type(e).__name__ + f" errno {e.errno}"
            (f.out / "y").touch(); (f.out / "y").unlink()
            rc = f.job(j); said = f.said(j)[:150]; c1 = len(f.computed()); st = f.sh("status"); b = f.sh("bundle"); r = f.sh("release")
            a = f.sh(*f.cmd); again = [l for l in a.stdout.splitlines() if l.startswith(("STOP", "SUBMITTED", "CHECK_STOP"))][-1:]
            sh("umount", str(f.out)); sh("umount", str(f.run)); sh("umount", str(hold))
            print(f"  {f.label}, run folder {w}, number {'in' if numbered else 'not in'} the marker: job rc {rc} | {said} | computed {c1} | status rc {st.returncode}, bundle rc {b.returncode} {last(b)[:60]}, release rc {r.returncode} {last(r)[:60]}, same command rc {a.returncode} {again}")
            print("     writable again:", f.close() or "ends in " + f.end, "| computed", len(f.computed()), f.faults(), flush=True)
