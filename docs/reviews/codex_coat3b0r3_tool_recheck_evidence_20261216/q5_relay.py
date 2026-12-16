"""Offline two-directory handoff per runner README 5.1, 5.8 and 5.9, synthetic fixtures only."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

from q5_runner import env_for, r, runner, simulate, t


def verify(code, output):
    cmd = subprocess.run([sys.executable, "-I", "-B", str(code / t.DRIVER_REL), "--verify-out",
                          "--out", str(output)], cwd=code, capture_output=True, text=True)
    return cmd.returncode, json.loads(cmd.stdout)


with TemporaryDirectory() as td:
    run, fake, env = env_for(td)
    code = run / "code"
    arch = Path(td) / "r3_code.tgz"
    maker = t._maker()
    with contextlib.redirect_stdout(io.StringIO()):
        assert maker.main(["--make-code-tgz", str(arch)]) == 0
    with tarfile.open(arch, "r:gz") as tf:
        tf.extractall(code, filter="data")
        names = {m.name for m in tf if m.isfile()}
        assert names == set(maker.CODE_PINS)
    print("files", len(names), "replay_refs", {tag: path in names for tag, (path, sha) in r.REPLAY_REFS.items()})
    out = run / "out"
    vals = t.s202_values()
    for tag in t.TAGS:
        rec = t.make_receipt(r, tag, vals=vals[tag])
        dest = out / rec["arm_id"] / "attempt_1"
        dest.mkdir(parents=True)
        (dest / r.RECEIPT_NAME).write_text(json.dumps(rec))
        (dest / r.RUN_RECORD_NAME).write_text(json.dumps(t.run_record(r, tag)))
    (run / "launched.txt").write_text("all\n")
    (run / r.PROBE_NAME).write_text(json.dumps(simulate(200, 32)))
    body = ("import sys; from pathlib import Path; sys.path.insert(0, str(Path('scripts').resolve())); "
            "import coating_mpm_stage3b0_r3 as d; d.make_summary(Path(sys.argv[1]), wall_s=1.0)")
    subprocess.run([sys.executable, "-I", "-B", "-c", body, str(out)], cwd=code, check=True)
    env["S3R3_CODE_DIR"] = str(code)
    a = runner._sh(env, "bundle")
    assert fake.calls() == 0 and a.returncode == 0
    back = Path(td) / "restored"
    with tarfile.open(run / "r3_receipt.tgz", "r:gz") as tf:
        tf.extractall(back, filter="data")
    stored = json.loads((back / r.SUMMARY_NAME).read_text())
    assert (back / r.SUMMARY_NAME).read_bytes() == (out / r.SUMMARY_NAME).read_bytes()
    print("bundle_rc", a.returncode, json.loads((back / "env_host.json").read_text())["bundle_class"])
    print("package_verify", verify(code, back))
    print("repo_verify", verify(Path.cwd(), back))
    replayed = r.evaluate_r3(r.load_out(back), accounting=r.load_accounting(back))
    for tag in ["R7", "R8"]:
        a, b = stored["replay"][tag], replayed["replay"][tag]
        print(tag, a["mode"], a.get("reason"), "=>", b["mode"], "n_compared", b["n_compared"])
    print("verdict", stored["verdict"], "=>", replayed["verdict"])
