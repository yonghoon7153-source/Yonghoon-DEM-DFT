"""a15 (the runner stopped before its k-th simple command from the lock on), and then the job - if there is one - runs to its end BEFORE 'release' is given:
CA29-01 at every place.  Expected: the number in the marker, one job, the nine arms bundled.  argv: kind, first k, last k"""
import h29, os, sys, signal, tempfile, subprocess, collections
from pathlib import Path
from h29 import T, drv, ids, last
kind, k0, k1 = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
label, suite, cmd = T._v29_kinds(drv)[kind]
src = T.RUNNER.read_text(encoding="utf-8")
hook = r'''
set -o functrace
A29_N=0; A29_ON=0
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then case "$BASH_COMMAND" in "mkdir \"\$SUBMIT_LOCK\""*) A29_ON=1 ;; esac; if [ "$A29_ON" = 1 ]; then A29_N=$((A29_N + 1)); if [ "$A29_N" -eq "${A29_K:-0}" ]; then printf "%s\n" "${FUNCNAME[0]:-main}: $BASH_COMMAND" > "$A29_WHERE"; kill -KILL $$; fi; fi; fi' DEBUG
'''
bad = 0; n = 0; states = collections.Counter(); ended = False
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td0:
    copy = Path(td0) / "r3_run.sh"; copy.write_text(src.replace("set -u\n", "set -u\n" + hook, 1), encoding="utf-8")
    env0 = T._renv(Path(td0), type("F", (), {"bin": Path(td0)})(), Path(td0) / "none")
    chk = subprocess.run([env0["S3R3_PY"], "-I", str(h29.TREE / "scripts/coating_mpm_stage3b0_r3.py"), "--check"], capture_output=True, text=True, env=env0); (Path(td0) / "check.json").write_text(chk.stdout)
    for k in range(k0, k1 + 1):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            slurm, run, out, env = T._v29_folder(drv, Path(td), suite); mark = T._v29_mark(run, suite, drv)
            T._mkexe(Path(td) / "py", f'case "$*" in *"coating_mpm_stage3b0_r3.py --check"*) cat "{td0}/check.json"; exit 0 ;; esac\nexec "{env["S3R3_PY"]}" "$@"\n')
            env = dict(env, S3R3_PY=str(Path(td) / "py"), A29_K=str(k), A29_WHERE=str(Path(td) / "where"))
            p = subprocess.run(["bash", str(copy), *cmd], env=env, capture_output=True, text=True, timeout=60)
            where = (Path(td) / "where").read_text().strip() if (Path(td) / "where").exists() else None
            if where is None: ended = True; break
            n += 1; env["A29_K"] = "0"
            jobs = slurm.submitted(); states[(len(jobs), mark.is_file(), (run / T._V29_LOCK).is_dir())] += 1
            if jobs:
                rc, said = T._v28_job(drv, slurm, "700001"); slurm.over("700001", "COMPLETED")
            r = T._rsh(env, "release")
            if not jobs:
                a = T._rsh(env, *cmd); rc, said = T._v28_job(drv, slurm, "700001"); slurm.over("700001", "COMPLETED")
            a = T._rsh(env, *cmd); b = T._rsh(env, "bundle")
            ok = (rc == 0 and slurm.submitted() == ["700001"] and mark.is_file() and mark.read_text() == "700001\n" and not (run / T._V29_LOCK).exists()
                  and (r.returncode, a.returncode, b.returncode) == (0, 2, 0) and T._v28_verdict(drv, out) == drv.VERDICT_PASS)
            if not ok:
                bad += 1
                print(f"  k={k} {where[:90]!r}: jobs {jobs}; job rc {rc}; release rc {r.returncode} {last(r)[:70]!r}; again rc {a.returncode} {last(a)[:80]!r}; bundle rc {b.returncode}; jobs {slurm.submitted()} marker {mark.read_text().strip() if mark.is_file() else None}")
print(f"{label}: killed at {n} places (k {k0}..{k1 if not ended else k - 1}), the job over before 'release': wrong ends {bad} | states after the kill (jobs, marker, lock): {dict(states)}")
