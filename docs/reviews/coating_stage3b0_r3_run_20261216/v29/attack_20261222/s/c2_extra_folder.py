"""A folder in out/ that is no arm (a copy the operator made), through the runner: from the job's end to the formal bundle."""
import h29, os, tempfile, shutil
from pathlib import Path
from h29 import T, drv, ids, show, last
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v28_folder(drv, Path(td), T._v28_done(drv, T.TAGS, vals=T.s202_values()))
    slurm.over(T._V28_LAUNCH, "COMPLETED")
    shutil.copytree(out / ids["R1"], out / "copy_2026.12.22_of_R1")
    drv.make_summary(out, wall_s=5)          # what the job writes at its end
    print("verdict with the copy in the folder:", T._v28_verdict(drv, out))
    show("bundle", T._rsh(env, "bundle")); show("bundle-partial", T._rsh(env, "bundle-partial"))
    (out / "copy_2026.12.22_of_R1").rename(run / "copy_of_R1")
    print("moved out of the folder: verdict", T._v28_verdict(drv, out))
    show("bundle", T._rsh(env, "bundle")); show("summary", T._rsh(env, "summary")); show("bundle", T._rsh(env, "bundle"))
    # hidden, empty and stray things
    (out / ".cache").mkdir(); (out / "notes.txt").write_text("x"); (out / ids["R2"] / "mine.txt").write_text("x"); (out / ids["R2"] / ".attempt_1.reserve.0123456789abcdef").write_bytes(b"x" * 262144)
    show("bundle with hidden folder, stray files, a reserve left behind", T._rsh(env, "bundle"))
