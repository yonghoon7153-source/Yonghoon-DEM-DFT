"""The answer of the lost submission; the queue then answers the question by name in an odd form."""
import h29, os, tempfile
from pathlib import Path
from h29 import T, drv, ids, show, last
label, suite, cmd = T._v29_kinds(drv)[1]
for odd in ("700001", "700001;c1", "  700001  ", "700001\\n700002", "700001_3", "700001_[0-3]", "CLUSTER: c1\\n700001", "\\n", "700001+0"):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        slurm, run, out, env = T._v29_folder(drv, Path(td), suite); mark = T._v29_mark(run, suite, drv)
        real = (slurm.fake.bin / "squeue").read_text()
        (slurm.d / "mode").write_text("lost_silent\n"); T._rsh(env, *cmd); (slurm.d / "mode").unlink(); (slurm.d / "silent").unlink()
        T._mkexe(slurm.fake.bin / "squeue", f'case "$*" in *"%q %C"*) ;; *"-n s3b0r3 "*|*"-n s3b0r3") ;; *"-n "*) printf "{odd}\\n"; exit 0 ;; esac\n' + real.split("\n", 1)[1])
        r = T._rsh(env, "release"); lock = (run / T._V29_LOCK).is_dir()
        q = T._rsh(env, *cmd)
        print(f"{odd!r:28s} release rc {r.returncode} marker {mark.read_text().strip() if mark.exists() else None} lock {lock} | {last(r)[:150]}")
        print(f"{'':28s} the same command rc {q.returncode} jobs {slurm.submitted()} | {last(q)[:120]}")
