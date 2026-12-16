"""Q5 synthetic archive round trip. Run beside q5_runner.py from the pinned checkout."""
import hashlib
import json
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

from q5_runner import env_for, r, runner, simulate, t


def bundle(test, foreign):
    with TemporaryDirectory() as td:
        run, fake, env = env_for(td)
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
        if foreign:
            (out / "extra").mkdir()
        summ = r.make_summary(out, wall_s=1.0)
        a = runner._sh(env, "bundle")
        assert fake.calls() == 0
        if a.returncode:
            print(test, "bundle_rc=", a.returncode)
            return
        back = Path(td) / "restored"
        with tarfile.open(run / "r3_receipt.tgz", "r:gz") as tf:
            assert all((m.uid, m.gid, m.uname, m.gname) == (0, 0, "", "") for m in tf.getmembers())
            tf.extractall(back, filter="data")
        lines = (back / "SHA256SUMS.txt").read_text().splitlines()
        for line in lines:
            h, rel = line.split("  ", 1)
            assert hashlib.sha256((back / rel).read_bytes()).hexdigest() == h
        stored = json.loads((back / r.SUMMARY_NAME).read_text())
        assert (back / r.SUMMARY_NAME).read_bytes() == (out / r.SUMMARY_NAME).read_bytes()
        inp = r.load_out(back)
        replay = r.evaluate_r3(inp, accounting=r.load_accounting(back))
        verified = r.verify_summary(stored, inp, accounting=r.load_accounting(back))
        cls = json.loads((back / "env_host.json").read_text())["bundle_class"]
        print(test, "prior=", summ["verdict"], summ.get("suite_reasons", []),
              "bundle_rc=", a.returncode, cls, "neutral=True sums_ok=", len(lines),
              "extra_dir=", (back / "extra").exists(), "stored=", stored["verdict"],
              "replayed=", replay["verdict"], "summary_matches=", verified["pass"])


if __name__ == "__main__":
    bundle("baseline", False)
    bundle("plus_one_empty_dir", True)
