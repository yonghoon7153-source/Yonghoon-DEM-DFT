"""The mend as it goes to the server, on a tiny bed: the lane's own attempt() twice (it dies twice), fix.py, attempt() once more.  Beside it the same without grown colours.
Python with Taichi 1.7.3:  python -B trial.py grown   /   python -B trial.py same      (45 seconds each, one processor thread)"""
import json, os, subprocess, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import test_suyoung_3d_stage3 as t
from unittest import mock
rn, HERE = t.rn, Path(__file__).resolve().parent


class Mend(t.Press):
    def go(self, kind, room):
        one = self.folder(kind); name = "mu05_y40_p1"
        os.environ["TI_OFFLINE_CACHE_FILE_PATH"] = str(Path(tempfile.gettempdir()) / f"stage3_mend_{kind}")
        base, hold2 = dict(self.spec, run=name), dict(self.spec, run="q_hold2", lid="longer", of=name)
        with mock.patch.multiple(rn, RUN=one, OUT=one / "out", BEDS=one / "out/beds", CLAIMS=one / "out/claims"):
            if room:
                rn.note(dict(rn.ledger(name), room=room))
            one_try = lambda spec: rn.attempt(self.p, spec, rn.newest(spec["run"])[0] + 1, rn.take(spec["run"], rn.newest(spec["run"])[0] + 1, "1"), [], [None])
            print(kind, "| base:", one_try(base), flush=True)
            for i in range(2 if room else 1):
                print(kind, "| hold twice as long:", one_try(hold2), "|", rn.ledger("q_hold2")["why"][-90:], flush=True)
            if room:
                for i in range(2):
                    r = subprocess.run([sys.executable, "-B", str(HERE / "fix.py")], cwd=one, capture_output=True, text=True); print(r.stdout + r.stderr, "exit", r.returncode, flush=True)
                    if i == 0:
                        print(kind, "| after the mend:", one_try(hold2), flush=True)
            got = rn.reading_of("q_hold2"); print(kind, "| read:", got["inner_pct"], got["steps_hold"], "| by hand:", sorted(p.name for p in (one / "out").rglob("by_hand/*")), flush=True)
            rn.note(dict(rn.ledger("q_hold2"), status="CRASHED", why="another reason", room={}))
            r = subprocess.run([sys.executable, "-B", str(HERE / "fix.py")], cwd=one, capture_output=True, text=True); print(r.stdout.splitlines()[-1] if r.stdout else r.stderr[-300:], "exit", r.returncode, "| room now", rn.ledger("q_hold2")["room"], flush=True)

    def test_grown(self):
        self.go("grown", dict(colours=10))

    def test_same(self):
        self.go("same", None)


if __name__ == "__main__":
    unittest.main(argv=["mend", "Mend.test_" + sys.argv[1]])
