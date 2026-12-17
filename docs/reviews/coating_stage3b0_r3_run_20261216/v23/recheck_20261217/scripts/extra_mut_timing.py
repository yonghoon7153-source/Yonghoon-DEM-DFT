"""Two extra mutants on the v2.3 copy: does any test reach the honest IN_STEP signal record?

M55: the waiver is switched off when the exception record's timing is IN_STEP (the form a real signal inside the
     observer's bookkeeping leaves: kernel frame in the traceback, steps_done = real projection calls).
M56: control - the waiver is switched off when the timing is PRE_STEP (the form the v2.3 tests build with
     _v23_signal_ex: raised in the test module, no kernel frame).
Each mutant = a fresh copy of copies/v23 under mut/<id> (deleted afterwards); the light suite (S3R3_SKIP_HEAVY=1) runs
for M55 (all 95 tests); M56 runs the v2.3 classes only.  One process at a time, thread 1, python3 -B.
"""
import os
import shutil
import subprocess
import sys
import time

BASE = "/tmp/claude-0/s/185331330936/scratchpad/coat_v23_recheck_out"
SRC = os.path.join(BASE, "copies", "v23")
MUT = os.path.join(BASE, "mut")
TOOL = "scripts/coating_mpm_stage3b0_r3.py"
OLD = ('    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:\n'
       '        return None\n')
NEW = {
    "M55": ('    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:\n'
            '        return None\n'
            '    if ex.get("timing") == "IN_STEP":\n'
            '        return None\n'),
    "M56": ('    if core is not None or not isinstance(ex, dict) or ex.get("type") not in SIGNAL_EXCEPTION_TYPES:\n'
            '        return None\n'
            '    if ex.get("timing") == "PRE_STEP":\n'
            '        return None\n'),
}
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
           MKL_NUM_THREADS="1", S3R3_SKIP_HEAVY="1")
V23_CLASSES = ["scripts.test_coating_mpm_stage3b0_r3.TestR3V23SignalCut",
               "scripts.test_coating_mpm_stage3b0_r3.TestR3V23PerDiskLeaves",
               "scripts.test_coating_mpm_stage3b0_r3.TestR3V23LeafGaps"]


def run(mid: str, targets: list[str]) -> None:
    root = os.path.join(MUT, mid)
    if os.path.exists(root):
        shutil.rmtree(root)
    shutil.copytree(SRC, root, symlinks=True)
    p = os.path.join(root, TOOL)
    txt = open(p, encoding="utf-8").read()
    assert txt.count(OLD) == 1, "anchor not unique"
    open(p, "w", encoding="utf-8").write(txt.replace(OLD, NEW[mid]))
    t0 = time.monotonic()
    r = subprocess.run([sys.executable, "-B", "-m", "unittest", *targets], cwd=root, env=ENV,
                       capture_output=True, text=True)
    dt = time.monotonic() - t0
    tail = [ln for ln in r.stderr.splitlines() if ln.startswith(("Ran ", "OK", "FAILED"))]
    fails = sorted({ln.split(" (")[0].replace("FAIL: ", "").replace("ERROR: ", "")
                    for ln in r.stderr.splitlines() if ln.startswith(("FAIL: ", "ERROR: "))})
    print(f"{mid} rc={r.returncode} {' | '.join(tail)} failed_functions={fails} {dt:.1f}s", flush=True)
    shutil.rmtree(root)


if __name__ == "__main__":
    run("M55", ["scripts.test_coating_mpm_stage3b0_r3"])
    run("M56", V23_CLASSES)
    print("mut dir after:", sorted(os.listdir(MUT)))


def run_neutral() -> None:
    """M57 neutral control: a comment line only (the tool sha256 changes, behaviour does not)."""
    NEW["M57"] = OLD + "    # neutral mutant (comment only)\n"
    run("M57", ["scripts.test_coating_mpm_stage3b0_r3"])
