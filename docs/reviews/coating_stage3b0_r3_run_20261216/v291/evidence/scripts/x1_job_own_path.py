"""CA29-01 again on v2.9.1 with the job's own path: a1 (killed_nodefail) and a5 of the attack review write the cut job's records by hand, so
no job number is written there either.  Here the submitted job starts with its script's own arguments (the marker first), lands the start
record of every arm and is gone; it is over before anyone asks.  Stand-in arm, fake Slurm."""
import h29, os, signal, tempfile
from pathlib import Path
from h29 import T, drv, ids, show, last
R = T.TestR3V291Submission
for label, suite, cmd, name, tags, att in R._kinds(drv):
    for state in ("NODE_FAIL",) if label != "the launch" else ("NODE_FAIL", "TIMEOUT", "CANCELLED", "OUT_OF_MEMORY"):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            slurm, run, out, env = T._v29_folder(drv, Path(td), suite)
            R._cut(slurm, env, cmd)
            T._v291_node_lost(drv, slurm, "700001"); slurm.over("700001", state)
            print(f"== {label}, {state}: {name} holds", (run / name).read_text().strip() if (run / name).exists() else None, "| records of job", R._jobs(drv, out, tags, att))
            p = T._rsh(env, "release"); print("   release -> rc", p.returncode, "|", last(p)[:170])
            T._rsh(env, "status")
            fin = drv.resolve_suite(drv.load_out(out), accounting=drv.load_accounting(out))["per_arm"][ids[tags[0]]]
            print("  ", tags[0], "reads:", fin["class"], fin.get("next_action"), fin["tech_reasons"][:1])
            p = T._rsh(env, "rerun", "--arm", ids[tags[0]], *T._V28_GO); print("   rerun -> rc", p.returncode, "|", last(p)[:150], "| submitted", slurm.submitted())
