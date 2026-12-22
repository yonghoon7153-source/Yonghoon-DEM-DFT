"""A13: nine arms finished, only the last step (r3_summary.json) is lost - the driver is stopped while it writes the summary (SIGTERM at
that moment, or a storage error).  Which command can write it again?"""
from common import *
import errno, signal
for how in ("SIGTERM while the summary is made (one-worker rerun job)", "no space for the summary"):
    with tempfile.TemporaryDirectory(dir="/dev/shm") as td:
        out = Path(td) / "out"
        def make(sp, att):
            if sp["tag"] == "R9" and att == 1:
                return T.make_receipt(drv, "R9", vals=VALS["R9"], core_mut=lambda c: c.update(status="TIME_LIMIT", pinch_dwell_completed=False))
            return T.make_receipt(drv, sp["tag"], vals=VALS[sp["tag"]], attempt=att)
        with fake_arm(make):
            drv.main(["--run", "--out", str(out), "--workers", "1", "--arms", "all"])
        real_eval, real_w = drv.evaluate_r3, drv._atomic_write_json
        def ev(*a, **k):
            r = real_eval(*a, **k)
            if how.startswith("SIGTERM") and len(a[0]) == 9 and all(a[0].values()) and any(len(x) == 2 for x in a[0].values()):
                signal.raise_signal(signal.SIGTERM)
            return r
        def w(p, o):
            if not how.startswith("SIGTERM") and Path(p).name == drv.SUMMARY_NAME and any((out / AID["R9"] / "attempt_2").glob("*")):
                raise OSError(errno.ENOSPC, "No space left on device")
            return real_w(p, o)
        keep = signal.getsignal(signal.SIGTERM)
        with fake_arm(make, job="900002"), mock.patch.object(drv, "make_summary", drv.make_summary), mock.patch.object(drv, "_atomic_write_json", w):
            real_ms = drv.make_summary
            def ms(o, **k):
                with mock.patch.object(drv, "evaluate_r3", ev):
                    return real_ms(o, **k)
            with mock.patch.object(drv, "make_summary", ms):
                rc = cli("--run", "--out", str(out), "--workers", "1", "--attempt", "2", "--arms", AID["R9"])[0]
        signal.signal(signal.SIGTERM, keep)
        print(f"{VNAME} {how}: driver {rc} | summary on disk {(out / drv.SUMMARY_NAME).is_file()} | --evaluate-only {verdict(out)[0]}")
        kw = dict(out_dir=out, run_dir=Path(td), extra_paths=[], deny_tokens=[])
        print("     --verify-out rc", cli("--verify-out", "--out", str(out))[0], "| formal bundle", drv.make_bundle(dest=Path(td) / "f.tgz", partial=False, **kw)[1][:90])
        with fake_arm(make, job="900003"):
            again = [cli("--run", "--out", str(out), "--workers", "1", "--attempt", str(k), "--arms", AID["R9"])[0] for k in (1, 2, 3)]
        print("     --run again (attempt 1, 2, 3): rc", again, "| summary", (out / drv.SUMMARY_NAME).is_file())
