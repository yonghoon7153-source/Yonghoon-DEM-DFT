"""Shared loader of the attack scripts (attack29): the test module of the copied tree, nothing of the real core is run."""
import os, sys, importlib, contextlib, io, json, shutil, subprocess, tempfile, time, signal
from pathlib import Path
A29 = Path(os.environ["A29"])
TREE = Path(os.environ.get("A29_TREE", str(A29 / "tree")))
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ["S3R3_SKIP_HEAVY"] = "1"
os.environ["USER"] = "tester"
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
os.environ.pop("SLURM_JOB_ID", None)
sys.dont_write_bytecode = True
sys.path.insert(0, str(TREE / "scripts"))
import test_coating_mpm_stage3b0_r3 as T   # noqa: E402
drv = T._drv()
assert str(TREE) in drv.__file__, drv.__file__
ids = {t: drv.spec_by_tag()[t]["arm_id"] for t in T.TAGS}
assert not hasattr(drv, "__attack_real__")
_real_arm = drv.run_r3_arm
def _never(*_a, **_k):
    raise SystemExit("ATTACK SCRIPT TRIED TO RUN THE REAL ARM")
# outside the stand-in no arm function can be reached at all
drv.run_r3_arm = _never
drv.run_smoke = _never

def last(p):
    return (p.stdout.strip().splitlines() or [""])[-1]

def show(title, p):
    print(f"--- {title}  rc={p.returncode}")
    for ln in p.stdout.strip().splitlines():
        if ln.startswith(("  OK", "=== ", "  ACTIVE", "ACTIVE")):
            continue
        print("    " + ln.replace(str(Path(p.args[1]).parent), "<runner>")[:420])
    if p.stderr.strip():
        print("    [stderr] " + p.stderr.strip()[:300])
