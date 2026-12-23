"""F, the four mutants no test sees: is the guard they take out worth a test?  M32 (one round file for all commands, under a fixed name) opens
CA27-10 again: a status call that was stopped leaves its round with the launch's TIMEOUT, the job runs again, the next status goes on
writing into that file.  The unchanged runner beside it (control: it never reads such a file).

    python3 f_m32_hole.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

import common
import f_mutants


def main() -> int:
    new = common.tree("new")
    if len(sys.argv) < 2:
        work = Path(os.environ["COAT_ATK_WORK"]) / "m32"
        shutil.rmtree(work, ignore_errors=True)
        shutil.copytree(new, work, ignore=shutil.ignore_patterns("__pycache__"))
        m = next(x for x in f_mutants.MUTANTS if x[0] == "M32")
        p = work / m[2]
        p.write_text(p.read_text(encoding="utf-8").replace(m[3], m[4]), encoding="utf-8")
        subprocess.run([sys.executable, "-B", str(work / "scripts" / "make_coating_stage3b0_r3_block.py")], check=True, capture_output=True)
        for name in ("new", "m32"):
            subprocess.run([sys.executable, "-B", __file__, name], check=True)
        return 0
    from b_lib import Site
    t, drv = common.load(sys.argv[1])
    s = Site(t, drv, {**t._v28_done(drv, t.TAGS[1:]), **t._v28_cut(drv, ["R1"], env=drv.env_record())}, states={})
    s.slurm.queued("999123", "RUNNING")
    (s.out / ".job_accounting_round").write_text("999123 TIMEOUT\n", encoding="utf-8")      # what a stopped status had collected
    p = s.sh("status")
    acc = drv.load_accounting(s.out)
    ask = t._v27_cli(drv, "--rerun-check", "--out", str(s.out), "--arm", drv.spec_by_tag()["R1"]["arm_id"])
    print(f"{sys.argv[1]:4s} the job is RUNNING; status rc={p.returncode} records {acc or 'nothing'}; the evaluator on the folder: {ask[1].strip()[:60]}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
