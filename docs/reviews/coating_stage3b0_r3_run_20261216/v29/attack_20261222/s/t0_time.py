import h29, tempfile, time
from pathlib import Path
from h29 import T, drv, ids, last
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    label, suite, cmd = T._v29_kinds(drv)[1]
    slurm, run, out, env = T._v29_folder(drv, Path(td), suite)
    for c in (("status",), ("release",), cmd, ("status",), cmd):
        t = time.time(); p = T._rsh(env, *c); print(c[0], round(time.time() - t, 2), "s", last(p)[:80])
    import subprocess
    for a in (["--check"], ["--rerun-check", "--arm", ids["R1"], "--out", str(out)]):
        t = time.time(); subprocess.run([env["S3R3_PY"], "-I", str(h29.TREE / "scripts/coating_mpm_stage3b0_r3.py"), *a], capture_output=True, env=env); print(a[0], round(time.time() - t, 2), "s")
    print(env["S3R3_PY"])
