"""Several arms never started (a storage fault at the launch); their first runs were allowed and submitted, and the jobs start in the
same second.  Each job is a process of its own with the stand-in arm.  argv: number of arms, trials, seconds the arm function takes"""
import h29, os, sys, tempfile, time, json, random
from pathlib import Path
from h29 import T, drv, ids
k, trials, arm_s = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
J = T._V28_LAUNCH
random.seed(29)
ms = float(os.environ.get("A29_FSYNC_MS", "0"))   # a slower storage: every fsync takes this much longer
if ms:
    _sync = os.fsync
    os.fsync = lambda fd: (time.sleep(ms / 1000.0), _sync(fd))[1]
late = list(T.TAGS)[:k]
rest = [t for t in T.TAGS if t not in late]
def make(sp, att):
    time.sleep(arm_s)
    return T.make_receipt(drv, sp["tag"], vals=T.s202_values()[sp["tag"]], attempt=att)
refused = {}
others = {}
bad_trials = 0
for n in range(trials):
    with tempfile.TemporaryDirectory(dir=str(h29.A29)) as td:
        out = Path(td) / "out"
        T._v2_write(drv, out, T._v28_done(drv, rest, vals=T.s202_values()))
        acc = Path(td) / "acc.txt"; acc.write_text(f"{J} COMPLETED\n")
        # what the runner asked at submission: every one of them is allowed
        inp = drv.load_out(out)
        assert all(drv.rerun_allowed(inp, ids[t], accounting={J: "COMPLETED"})["allowed"] for t in late)
        t0 = time.time() + 0.3
        pids = {}
        for i, t in enumerate(late):
            pid = os.fork()
            if pid == 0:
                code = 9
                try:
                    delay = random.Random(1000 * n + i).uniform(0.0, 0.05)   # jobs of one scheduling cycle: a few tens of ms apart
                    time.sleep(max(0.0, t0 + delay - time.time()))
                    err = open(Path(td) / f"err_{t}", "w")
                    os.dup2(err.fileno(), 2)
                    real_err = sys.stderr
                    with T._v27_arm(drv, make, job=str(700001 + i)):
                        sys.stderr = err
                        code = drv.main(["--run", "--out", str(out), "--workers", "1", "--attempt", "1", "--arms", ids[t], "--accounting", str(acc)])
                    err.flush()
                except BaseException as exc:
                    err.write(f"RAISED {type(exc).__name__} in {exc.__traceback__.tb_next.tb_frame.f_code.co_name if exc.__traceback__.tb_next else '?'}: {str(exc)[:60]}\n"); err.flush()
                finally:
                    os._exit(code)
            pids[pid] = t
        res = {}
        for pid, t in pids.items():
            _p, st = os.waitpid(pid, 0)
            res[t] = os.waitstatus_to_exitcode(st)
        no = [t for t, c in res.items() if c == 2]
        for t in [t for t, c in res.items() if c not in (0, 2)]:
            line = ((Path(td) / f"err_{t}").read_text().strip().splitlines() or ["(nothing said)"])[-1][:100]
            others[line] = others.get(line, 0) + 1
        for t in no:
            line = ((Path(td) / f"err_{t}").read_text().strip().splitlines() or ["(nothing said)"])[-1][:100]
            refused[line.replace(ids[t], "<arm>")] = refused.get(line.replace(ids[t], "<arm>"), 0) + 1
        bad_trials += bool(no)
        if no and bad_trials == 1:
            print("first case: exit codes", res, "| arms without any attempt afterwards:", [t for t in late if not (out / ids[t]).exists()],
                  "| asked again when the others run or are over:", {t: drv.rerun_allowed(drv.load_out(out), ids[t], accounting={J: "COMPLETED"})["allowed"] for t in no})
print(f"{k} first runs starting together: {bad_trials} of {trials} trials had a permitted job refuse itself")
for line, c in refused.items():
    print("   ", c, "x", line)
for line, c in others.items():
    print("    other:", c, "x", line.replace(str(h29.A29), "<dir>"))
