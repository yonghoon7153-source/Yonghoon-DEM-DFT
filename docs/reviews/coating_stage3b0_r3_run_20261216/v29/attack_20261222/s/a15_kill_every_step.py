"""The runner (a copy with a DEBUG trap) is stopped before its k-th simple command counted from the lock's mkdir; afterwards 'release' and the same
command.  Expected: one job for the submission, its number in the marker, no lock.  argv: kind, signal, first k, last k"""
import h29, os, sys, signal, tempfile, subprocess, collections, json, shutil
from pathlib import Path
from h29 import T, drv, ids, last
kind, sig, k0, k1 = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
label, suite, cmd = T._v29_kinds(drv)[kind]
src = T.RUNNER.read_text(encoding="utf-8")
hook = r'''
set -o functrace
A29_N=0; A29_ON=0
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then case "$BASH_COMMAND" in "mkdir \"\$SUBMIT_LOCK\""*) A29_ON=1 ;; esac; if [ "$A29_ON" = 1 ]; then A29_N=$((A29_N + 1)); if [ "$A29_N" -eq "${A29_K:-0}" ]; then printf "%s\n" "${FUNCNAME[0]:-main}: $BASH_COMMAND" > "$A29_WHERE"; kill -"$A29_SIG" $$; fi; fi; fi' DEBUG
'''
real_runner = T.RUNNER
bad = collections.Counter(); n = 0; states = collections.Counter(); ended = False
with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td0:
    copy = Path(td0) / "r3_run.sh"; copy.write_text(src.replace("set -u\n", "set -u\n" + hook, 1), encoding="utf-8")
    # the driver's --check answers the same every time: asked once, then replayed (nothing of the submission depends on it)
    env0 = T._renv(Path(td0), type("F", (), {"bin": Path(td0)})(), Path(td0) / "none")
    chk = subprocess.run([env0["S3R3_PY"], "-I", str(h29.TREE / "scripts/coating_mpm_stage3b0_r3.py"), "--check"], capture_output=True, text=True, env=env0); (Path(td0) / "check.json").write_text(chk.stdout)
    for k in range(k0, k1 + 1):
        with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
            slurm, run, out, env = T._v29_folder(drv, Path(td), suite); mark = T._v29_mark(run, suite, drv)
            T._mkexe(Path(td) / "py", f'case "$*" in *"coating_mpm_stage3b0_r3.py --check"*) cat "{td0}/check.json"; exit 0 ;; esac\nexec "{env["S3R3_PY"]}" "$@"\n')
            env = dict(env, S3R3_PY=str(Path(td) / "py"), A29_K=str(k), A29_SIG=sig, A29_WHERE=str(Path(td) / "where"))
            p = subprocess.run(["bash", str(copy), *cmd], env=env, capture_output=True, text=True, timeout=60)
            where = (Path(td) / "where").read_text().strip() if (Path(td) / "where").exists() else None
            if where is None: ended = True; print(f"  k={k}: the command ends before that ({p.returncode}, {last(p)[:60]})"); break
            n += 1
            env["A29_K"] = "0"
            st = (len(slurm.submitted()), mark.is_file(), (run / T._V29_LOCK).is_dir()); states[st] += 1
            r = subprocess.run(["bash", str(real_runner), "release"], env=env, capture_output=True, text=True, timeout=60)
            a = subprocess.run(["bash", str(real_runner), *cmd], env=env, capture_output=True, text=True, timeout=60)
            ok = len(slurm.submitted()) == 1 and mark.is_file() and mark.read_text() == "700001\n" and not (run / T._V29_LOCK).exists() and r.returncode == 0 and (kind != 0 or (run / "launched.txt").is_file())
            if not ok:
                bad[where[:70]] += 1
                print(f"  k={k} {where[:90]!r}: after the stop (jobs, marker, lock) {st}; release rc {r.returncode} {last(r)[:70]!r}; again rc {a.returncode} {last(a)[:80]!r}; jobs {slurm.submitted()} marker {mark.read_text().strip() if mark.is_file() else None} launched.txt {(run / 'launched.txt').exists()}")
print(f"{label}, {sig}: stopped at {n} places (k {k0}..{k1 if not ended else k - 1}), not settled afterwards: {sum(bad.values())} | states after the stop (jobs, marker, lock): {dict(states)}")
