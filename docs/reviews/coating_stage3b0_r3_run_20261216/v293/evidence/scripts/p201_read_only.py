"""R3V9A-P201 (a): an older batch file of the same name that cannot be written over is in the run folder.  Is it submitted?  All three commands.
Root may write any file; so run it without that right, whoever you are:

    setpriv --bounding-set -dac_override,-dac_read_search --inh-caps -dac_override,-dac_read_search python3 -B p201_read_only.py TREE
Fake Slurm; nothing is computed."""
import os, sys, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts"))
import coating_mpm_stage3b0_r3 as d  # noqa: E402
import test_coating_mpm_stage3b0_r3 as t  # noqa: E402

t.setUpModule()
r1 = d.spec_by_tag()["R1"]["arm_id"]
names = {"the launch": "r3_slurm.sbatch", "one arm": f"r3_rerun_{r1}_attempt_2.sbatch", "the nine-arm change": "r3_rerun_env.sbatch"}
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / "f"
    p.write_text("old")
    p.chmod(0o400)
    try:
        p.write_text("new")
        print("this process may write a read-only file: the check says nothing")
        raise SystemExit(1)
    except PermissionError:
        print("a read-only file cannot be written by this process")
for label, suite, cmd in t._v29_kinds(d):
    for where in ("the file is read-only", "the file and the run folder are read-only"):
        with tempfile.TemporaryDirectory() as td:
            slurm, run, out, env = t._v29_folder(d, Path(td), suite)
            old = run / names[label]
            old.write_text("#" + chr(33) + "/bin/bash\n# an older batch file\n", encoding="utf-8")
            old.chmod(0o400)
            out.mkdir(exist_ok=True)
            if "folder" in where:
                run.chmod(0o500)
            p = t._rsh(env, *cmd)
            run.chmod(0o700)
            sent = [slurm.script(j) for j in slurm.submitted()]
            print(f"{label}, {where}: rc {p.returncode}, submitted {len(sent)}" + "".join(", the OLDER file" if "an older batch file" in s else ", a new and whole file" for s in sent)
                  + " | " + p.stdout.strip().splitlines()[-1].replace(td, "<tmp>")[:150])
