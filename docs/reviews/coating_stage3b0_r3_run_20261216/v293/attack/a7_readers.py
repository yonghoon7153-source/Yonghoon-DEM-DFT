"""A7 · A8: what the readers make of what the new start leaves on disk.  Every folder below is judged by load_out + evaluate (verdict, class
and permission of each arm), packed (bundle or bundle-partial), unpacked and judged again; 'same as' is the folder it must be equal to.

    python3 a7_readers.py --tree new
"""
from __future__ import annotations

import argparse
import contextlib
import io
import shutil
import tarfile
import tempfile
from pathlib import Path

import common


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    aid = drv.spec_by_tag()["R9"]["arm_id"]
    vals = t.s202_values()
    full = {x: [t._v2_att(drv, x, 1, vals=vals, env=drv.env_record())] for x in t.TAGS}
    limit = dict(full, R9=[t.TestR3V291Start._limit(drv)])
    no_r9 = {x: v for x, v in full.items() if x != "R9"}

    def killed_after_name(arm: Path, n: int = 2) -> None:
        (arm / f"attempt_{n}").mkdir(parents=True)
        (arm / f"attempt_{n}" / "owner.txt").write_text(f".attempt_{n}.own.0123456789abcdef")

    def private(arm: Path, n: int = 2) -> None:
        """What a killed worker leaves under names of its own."""
        arm.mkdir(parents=True, exist_ok=True)
        for x in ("own.0123456789abcdef", "own.0123456789abcde0.gone"):
            (arm / f".attempt_{n}.{x}").mkdir()
            (arm / f".attempt_{n}.{x}" / "owner.txt").write_text(f".attempt_{n}.own.0123456789abcdef")
        (arm / f".attempt_{n}.reserve.0123456789abcdef").write_bytes(b"x" * 100)
        (arm / f"..attempt_{n}.reserve.0123456789abcdef.77.0011223344556677.tmp").write_bytes(b"x" * 100)
        (arm / f".attempt_{n}.record_hashes.json.77.0011223344556677.tmp").write_bytes(b"{")

    def marks(out: Path) -> None:
        for p in out.glob("*/attempt_*"):
            if p.is_dir():
                (p / "owner.txt").write_text(".attempt_1.own.0123456789abcdef")
    cases = [
        ("nine finished arms, no marks (written by the version before)", full, lambda o: None, None),
        ("nine finished arms, each with its mark", full, marks, "nine finished arms, no marks (written by the version before)"),
        ("R9 cut by its wall limit", limit, lambda o: None, None),
        ("R9 cut, and private left-overs of a killed second start", limit, lambda o: private(o / aid), "R9 cut by its wall limit"),
        ("R9 cut, second start killed: an empty folder (version before)", limit, lambda o: (o / aid / "attempt_2").mkdir(), None),
        ("R9 cut, second start killed: a folder with the mark only", limit, lambda o: killed_after_name(o / aid), "R9 cut, second start killed: an empty folder (version before)"),
        ("R9 never started", no_r9, lambda o: None, None),
        ("R9 never started, private left-overs of a killed start", no_r9, lambda o: private(o / aid, 1), "R9 never started"),
        ("R9's first start killed: a folder with the mark only", no_r9, lambda o: killed_after_name(o / aid, 1), None),
    ]
    said, bad = {}, 0
    for name, suite, more, same in cases:
        with tempfile.TemporaryDirectory() as td:
            run = Path(td) / "run"
            out = run / "out"
            t._v2_write(drv, out, suite)
            for p in out.glob("*/attempt_1/run_record.json"):
                pass
            more(out)
            jobs = {str((e.get("run_record") or {}).get("job_id")) for atts in drv.load_out(out).values() for e in atts}
            with contextlib.redirect_stdout(io.StringIO()):
                drv.make_summary(out, wall_s=1)
            here = t._v29_state(drv, out)
            for partial in (False, True):
                rc, line = drv.make_bundle(out_dir=out, run_dir=run, dest=run / "x.tgz", partial=partial, extra_paths=[], deny_tokens=[])
                if rc == 0:
                    back = Path(td) / f"back{partial}"
                    with tarfile.open(run / "x.tgz") as tf:
                        names = tf.getnames()
                        tf.extractall(back)
                    there = t._v29_state(drv, back)
                    ok = there == here and not any("owner" in n or "/." in n for n in names)
                    bad += not ok
                    print(f"{'ok ' if ok else 'BAD'} {name} | {'partial' if partial else 'full'} archive: the unpacked folder says the same: {there == here}")
                    if not partial:
                        break
            said[name] = here
            if same is not None:
                ok = said[same] == here
                bad += not ok
                print(f"{'ok ' if ok else 'BAD'} {name} | judged like '{same}': {ok}")
            print(f"      verdict {here['verdict']}, R9 = {here['R9']}")
    print(f"tree={a.tree} cases={len(cases)} bad={bad}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
