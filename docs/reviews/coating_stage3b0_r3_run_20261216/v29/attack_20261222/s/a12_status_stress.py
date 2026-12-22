"""Two terminals ask for the status all the time (watch), a third changes what the accounting answers; does status ever fail or leave a mixed file?"""
import h29, os, tempfile, time, subprocess, collections, random
from pathlib import Path
from h29 import T, drv, ids
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
    slurm, run, out, env = T._v28_folder(drv, Path(td), T._v28_cut(drv, ["R1"]))
    (run / f"rerun_{ids['R1']}_attempt_2.jobid").write_text("700001\n"); slurm.over("700001", "RUNNING")
    slurm.over(T._V28_LAUNCH, "TIMEOUT")
    loop = f'n=0; bad=0; end=$((SECONDS+30)); while [ $SECONDS -lt $end ]; do bash "{T.RUNNER}" status > "$1.txt" 2> "$1.err"; rc=$?; n=$((n+1)); if [ $rc -ne 0 ] || [ -s "$1.err" ]; then bad=$((bad+1)); cat "$1.txt" "$1.err" >> "$1.bad"; fi; done; echo "$n calls, $bad with rc != 0 or a message on stderr"'
    ps = [subprocess.Popen(["bash", "-c", loop, "x", str(Path(td) / f"t{i}")], env=env, stdout=subprocess.PIPE, text=True) for i in (1, 2)]
    seen = collections.Counter(); t = time.time(); r = random.Random(1)
    while any(p.poll() is None for p in ps):
        slurm.over(T._V28_LAUNCH, r.choice(["TIMEOUT", "", "COMPLETED"])); slurm.over("700001", r.choice(["RUNNING", "", "FAILED"]))
        f = out / "job_accounting.txt"
        try: seen[f.read_text().replace("\n", ";")] += 1
        except FileNotFoundError: seen["(no file)"] += 1
        time.sleep(0.01)
    for p in ps: print(p.stdout.read().strip())
    print("contents seen of job_accounting.txt:", dict(seen))
    print("left over:", sorted(p.name for p in [*run.iterdir(), *out.iterdir()] if p.name.startswith(".") and p.name != ".s3r3_stage_marker"))
