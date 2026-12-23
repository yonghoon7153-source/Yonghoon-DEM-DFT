"""B5: what the accounting command may answer to 'sacct -n -X -P -j <job> -o JobID,State', byte by byte, and what the runner makes of it
(status: what is recorded; rerun: whether R1 may run again).  Stand-in Slurm; nothing is submitted.

    python3 b5_sacct.py --tree new
"""
from __future__ import annotations

import argparse

import common
from b_lib import Site

J = "999123"
CASES = [
    # (what, stdout bytes, exit code, state that may be recorded or None)
    ("nothing", b"", 0, None),
    ("nothing, exit 1", b"", 1, None),
    ("one honest row", b"999123|TIMEOUT\n", 0, "TIMEOUT"),
    ("honest row, no line end", b"999123|TIMEOUT", 0, "TIMEOUT"),
    ("honest row, trailing separator (-p)", b"999123|TIMEOUT|\n", 0, "TIMEOUT"),
    ("honest cancelled row", b"999123|CANCELLED by 1000\n", 0, "CANCELLED"),
    ("honest cancelled row, trailing separator", b"999123|CANCELLED by 1000|\n", 0, "CANCELLED"),
    ("honest out of memory", b"999123|OUT_OF_MEMORY\n", 0, "OUT_OF_MEMORY"),
    ("honest node failure", b"999123|NODE_FAIL\n", 0, "NODE_FAIL"),
    ("honest row, exit 1", b"999123|TIMEOUT\n", 1, None),
    ("blank lines round it", b"\n\n999123|TIMEOUT\n\n", 0, "TIMEOUT"),
    ("still running", b"999123|RUNNING\n", 0, "RUNNING"),
    ("two rows, another job second", b"999123|TIMEOUT\n700001|FAILED\n", 0, None),
    ("two rows, another job first", b"700001|TIMEOUT\n999123|FAILED\n", 0, None),
    ("the same row twice", b"999123|TIMEOUT\n999123|TIMEOUT\n", 0, None),
    ("a requeued job: two states", b"999123|NODE_FAIL\n999123|TIMEOUT\n", 0, None),
    ("another job", b"700001|TIMEOUT\n", 0, None),
    ("batch step", b"999123.batch|TIMEOUT\n", 0, None),
    ("extern step", b"999123.extern|TIMEOUT\n", 0, None),
    ("array task", b"999123_4|TIMEOUT\n", 0, None),
    ("array, pending part", b"999123_[1-9]|TIMEOUT\n", 0, None),
    ("het job part", b"999123+0|TIMEOUT\n", 0, None),
    ("longer number", b"9991234|TIMEOUT\n", 0, None),
    ("shorter number", b"99912|TIMEOUT\n", 0, None),
    ("digit before", b"1999123|TIMEOUT\n", 0, None),
    ("leading zero", b"0999123|TIMEOUT\n", 0, None),
    ("column order changed", b"TIMEOUT|999123\n", 0, None),
    ("only the state", b"TIMEOUT\n", 0, None),
    ("only the number", b"999123\n", 0, None),
    ("only the number and the separator", b"999123|\n", 0, None),
    ("three columns", b"999123|TIMEOUT|0:0\n", 0, None),
    ("number twice", b"999123|999123|TIMEOUT\n", 0, None),
    ("CR LF", b"999123|TIMEOUT\r\n", 0, None),
    ("blank before the number", b" 999123|TIMEOUT\n", 0, None),
    ("blank round the separator", b"999123 | TIMEOUT\n", 0, None),
    ("tab instead of the separator", b"999123\tTIMEOUT\n", 0, None),
    ("padded columns (no -P)", b"999123         TIMEOUT\n", 0, None),
    ("cut state", b"999123|OUT_OF_ME+\n", 0, None),
    ("a header", b"JobID|State\n999123|TIMEOUT\n", 0, None),
    ("a warning on stdout", b"sacct: warning\n999123|TIMEOUT\n", 0, None),
    ("a NUL inside", b"999123|TIME\0OUT\n", 0, "TIMEOUT"),
    ("pattern characters", b"*|TIMEOUT\n", 0, None),
    ("a glob for the number", b"[9]99123|TIMEOUT\n", 0, None),
    ("lower case", b"999123|timeout\n", 0, None),
    ("cancelled by a name", b"999123|CANCELLED by user\n", 0, None),
    ("wide digits", "９９９１２３|TIMEOUT\n".encode(), 0, None),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", default="new")
    a = ap.parse_args()
    t, drv = common.load(a.tree)
    r1 = drv.spec_by_tag()["R1"]["arm_id"]
    s = Site(t, drv, {**t._v28_done(drv, t.TAGS[1:]), **t._v28_cut(drv, ["R1"], env=drv.env_record())}, states={})
    raw, rc = s.root / "raw", s.root / "rc"
    t._mkexe(s.slurm.fake.bin / "sacct", f': JobID\ncat "{raw}"\nexit $(cat "{rc}")\n')
    s.keep()
    wrong = 0
    for what, out, code, want in CASES:
        s.back()
        raw.write_bytes(out)
        rc.write_text(str(code))
        p = s.sh("status")
        acc = drv.load_accounting(s.out)
        q = s.sh("rerun", "--arm", r1, *t._V28_GO) if (want is None or want in ("TIMEOUT", "RUNNING", "CANCELLED")) else None
        n = len(s.slurm.submitted())
        may = want in drv.ACCOUNTING_RESOURCE_STATES
        ok = acc == ({J: want} if want else {}) and p.returncode == 0 and (q is None or (n == int(may) and q.returncode == (0 if may else 2)))
        wrong += not ok
        state = next((w for w in p.stdout.split() if w.startswith("state=")), "-")
        print(f"{'ok ' if ok else 'BAD'} {what:44s} recorded={acc.get(J, '-'):14s} rerun={'-' if q is None else ('submitted' if n else 'refused'):9s} {state}")
    print(f"tree={a.tree} cases={len(CASES)} wrong={wrong}")
    s.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
