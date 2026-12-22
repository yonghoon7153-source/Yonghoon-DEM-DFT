"""A restored partial archive used as the live results folder of a second run folder, through the runner."""
import h29, os, tempfile, shutil, tarfile, json
from pathlib import Path
from h29 import T, drv, ids, show, last
from unittest import mock
cur = drv.env_record()
def build(root, src=None):
    rest = [t for t in T.TAGS if t not in ("R1", "R8")]
    slurm, run, out, env = T._v28_folder(drv, root, {**T._v28_done(drv, rest, vals=T.s202_values()), **T._v28_cut(drv, ["R1", "R8"], env=cur)})
    slurm.over(T._V28_LAUNCH, "TIMEOUT"); T._v29_slurm(slurm)
    if src is not None:
        shutil.rmtree(out); shutil.copytree(src, out)
    return slurm, run, out, env
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    root = Path(td); (root / "a").mkdir(); (root / "b").mkdir()
    slurm, run, out, env = build(root / "a")
    (out / ids["R8"] / "attempt_2").mkdir()          # a worker killed right after it had made its folder
    (out / ids["R8"] / ".attempt_2.reserve.00ff00ff00ff00ff").write_bytes(os.urandom(4096))
    T._rsh(env, "status")
    p = T._rsh(env, "bundle-partial"); print("source: bundle-partial rc", p.returncode, last(p)[:110])
    back = root / "back"
    with tarfile.open(run / "r3_partial_receipt.tgz") as tf: tf.extractall(back, filter="data")
    print("restored: files in R8/attempt_2:", [x.name for x in (back / ids["R8"] / "attempt_2").iterdir()])
    s2, run2, out2, env2 = build(root / "b", back)
    res = {}
    for name, (s, r, o, e) in (("source", (slurm, run, out, env)), ("restored", (s2, run2, out2, env2))):
        said = []
        for t in ("R8", "R1"):
            p = T._rsh(e, "rerun", "--arm", ids[t], *T._V28_GO); said.append((t, p.returncode, last(p)[:75]))
        rc, _ = T._v28_job(drv, s, s.submitted()[-1]); s.over(s.submitted()[-1], "COMPLETED")
        st = T._rsh(e, "status"); b = T._rsh(e, "bundle"); bp = T._rsh(e, "bundle-partial")
        res[name] = (said, rc, last(st).split("job=")[1], b.returncode, bp.returncode, last(bp).split(" sha256")[0], T._v29_state(drv, o), s.submitted())
    print("the two folders behave alike:", res["source"] == res["restored"])
    for k in res: print(" ", k, res[k][:6], res[k][7], res[k][6]["verdict"], res[k][6]["R1"][:3], res[k][6]["R8"][:3])
