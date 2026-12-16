"""Q5 only. Local synthetic fixtures. All scheduler commands are test doubles."""
import json
import re
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path.cwd() / "scripts"))
import test_coating_mpm_stage3b0_r3 as t

r = t._drv()
runner = t.TestR3Runner()
flags = ("--confirm-first-author-go", "--confirm-dft-notified", "--confirm-r2-hold-sealed")


def env_for(td):
    base = Path(td)
    run = base / "run"
    run.mkdir()
    fake = t._FakeSlurm(base)
    env = runner._env(base, fake, run, {"PYTHONDONTWRITEBYTECODE": "1"})
    for name in ["sinfo", "squeue", "sacct", "sbatch"]:
        assert Path(shutil.which(name, path=env["PATH"])) == fake.bin / name
    (run / ".s3r3_stage_marker").write_text(t.REGISTRATION + "\n")
    return run, fake, env


def simulate(steps, mem, workers=9):
    def p(c):
        ms = r.C0_PROBE_MS[c]
        return dict(cells=c, status="COMPLETE", steps_done=steps, elapsed_s=ms * steps / 1000,
                    ms_per_step=ms, I_pinch=1e-4, peak_rss_gb=0.2, observer_consistent=True,
                    machine=dict(cpu_model="Synthetic CPU", os_cpu_count=16))
    return r.prelaunch_rule(p(36), p(48), workers=workers, slurm_mem_gb=mem, steps=steps)


def check_start(steps, mem, requested, workers=9):
    with TemporaryDirectory() as td:
        run, fake, env = env_for(td)
        stored = simulate(steps, mem, workers)
        (run / r.PROBE_NAME).write_text(json.dumps(stored))
        (run / ".s3r3_probe_status").write_text(stored["decision"] + "\n")
        env["S3R3_SLURM_MEM_GB"] = str(requested)
        cmd = runner._sh(env, "start", *flags)
        current = r.prelaunch_rule(stored["probe36"], stored["probe48"], workers=9, slurm_mem_gb=requested, steps=200)
        sb = fake.sbatch_copy.read_text() if fake.calls() else ""
        got_mem = re.search(r"--mem=(\d+)G", sb)
        print("probe", f"steps={steps} workers={workers} mem={mem}G", stored["decision"],
              f"requested=9/{requested}G", "recomputed=" + current["decision"],
              "rc=" + str(cmd.returncode), "fake_calls=" + str(fake.calls()),
              "script_mem=" + (got_mem.group(1) + "G" if got_mem else "-"))
        if cmd.returncode and current["decision"] == "LAUNCH_OK":
            raise AssertionError("Control failed")


def accounting():
    with TemporaryDirectory() as td:
        run, fake, env = env_for(td)
        (run / "jobid.txt").write_text("999123\n")
        fake.set("jrc", "1")
        spec = r.spec_by_tag()["R1"]
        aid = spec["arm_id"]
        rr = t.run_record(r, "R1", cause="STARTED", job_id="999123")
        path = run / "out" / aid / "attempt_1"
        path.mkdir(parents=True)
        (path / r.RUN_RECORD_NAME).write_text(json.dumps(rr))
        for output, rc in [("", 1), ("OUT_OF_MEMORY", 0), ("TIMEOUT", 1)]:
            (run / "out" / r.ACCOUNTING_NAME).unlink(missing_ok=True)
            t._mkexe(fake.bin / "sacct", f"echo '{output}'\nexit {rc}\n")
            cmd = runner._sh(env, "status")
            acc = r.load_accounting(run / "out")
            actual = r.classify_attempt(None, rr, spec, accounting=acc)
            allow = r.rerun_allowed(r.load_out(run / "out"), aid, accounting=acc)
            print("squeue_rc=1", "sacct_rc=" + str(rc), "text=" + (output or "-"),
                  "status=" + re.search(r"STATUS state=(\S+)", cmd.stdout).group(1),
                  "saved=" + acc.get("999123", "-"), actual["class"], "rerun=" + str(allow["allowed"]))
        p = runner._sh(env, "rerun", "--arm", aid, *flags[:2])
        print("failed_acct_rerun", "rc=" + str(p.returncode), "fake_calls=" + str(fake.calls()))


if __name__ == "__main__":
    check_start(200, 32, 32)
    check_start(200, 1, 1)
    check_start(200, 32, 1)
    check_start(200, 1, 1, 1)
    check_start(2, 32, 32)
    accounting()
