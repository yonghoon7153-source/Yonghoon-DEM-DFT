"""start (or a rerun) with exactly k free names / k free pages left in the run folder's file system; afterwards there is room again, 'release'
is given at once, the job (if there is one) runs clean; can the stage be bundled / the arm be finished?   unshare -m ; argv: kind, what"""
import h29, os, signal, tempfile, sys, subprocess, shutil
from pathlib import Path
from h29 import T, drv, ids, show, last
kind, what = int(sys.argv[1]), sys.argv[2]
label, suite, cmd = T._v29_kinds(drv)[kind]
print("===", label, "| free", what)
for k in range(0, int(sys.argv[3])):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        root = Path(td)
        slurm, run, out, env = T._v29_folder(drv, root, suite); out.mkdir(exist_ok=True)
        keep = root / "keep"; shutil.copytree(run, keep)
        subprocess.run(["mount", "-t", "tmpfs", "-o", "size=4m,nr_inodes=400", "tmpfs", str(run)], check=True)
        try:
            for p in keep.iterdir(): (shutil.copytree if p.is_dir() else shutil.copy2)(p, run / p.name)
            other = run / "out" / "other"
            fill = []
            if what == "names":
                (run / ".fill").mkdir(); n = 0
                while True:
                    try: q = run / ".fill" / str(n); q.touch(); fill.append(q); n += 1
                    except OSError: break
                for q in fill[:k]: q.unlink()
            else:
                n = 0; (run / ".fill").mkdir()
                try:
                    while True:
                        q = run / ".fill" / str(n)
                        with open(q, "wb", buffering=0) as fh: fh.write(b"x" * 4096)
                        n += 1
                except OSError: q.unlink(missing_ok=True)
                fs = sorted((run / ".fill").iterdir(), key=lambda p: int(p.name))
                for q in fs[:k]: q.unlink()
            p = T._rsh(env, *cmd); sub = slurm.submitted()
            shutil.rmtree(run / ".fill")
            first = f"rc {p.returncode} submitted {len(sub)} | {last(p)[:95]}"
            r = T._rsh(env, "release")
            if not sub:
                p = T._rsh(env, *cmd); again = f"again rc {p.returncode} {last(p)[:60]}"; sub = slurm.submitted()
            else: again = ""
            if sub:
                rc, said = T._v28_job(drv, slurm, sub[-1]); slurm.over(sub[-1], "COMPLETED")
            T._rsh(env, "summary"); b = T._rsh(env, "bundle")
            end = f"bundle rc {b.returncode} {last(b)[:70]}"
            print(f"  k={k}: {first} || release rc {r.returncode} {again} || {T._v28_verdict(drv, out)} {end}")
        finally:
            subprocess.run(["umount", str(run)], check=False)
