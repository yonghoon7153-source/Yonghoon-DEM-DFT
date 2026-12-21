#!/usr/bin/env python3
"""One line per failing / erroring sub-test of a unittest output (coating r3 tests; DEVELOPMENT_DATA_ONLY, tests only).

    python3 -B failure_lines.py <unittest output> [<comment line> ...] > <evidence file>

FAIL / ERROR, test number, sub-test label and the first exception line; temporary paths are replaced by <tmp> and a
line longer than 300 characters is cut."""
from __future__ import annotations

import re
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    lines = Path(argv[0]).read_text(encoding="utf-8").splitlines()
    for c in argv[1:]:
        print(f"# {c}")
    rows = []
    for i, ln in enumerate(lines):
        m = re.match(r"(FAIL|ERROR): (test_\d+)\w* \([^)]*\)\s*(.*)$", ln)
        if not m:
            continue
        label = m.group(3).strip()
        if not label.startswith("["):
            label = f"[{label}]"
        first = ""
        for x in lines[i + 1:]:
            if re.match(r"(FAIL|ERROR): test_|Ran \d+ tests", x):
                break
            if re.match(r"\w*(Error|Exception|Exit)\b.*", x):
                first = x
                break
        row = re.sub(r"/tmp/tmp\w+", "<tmp>", f"{m.group(1):5s} {m.group(2)} {label} :: {first}")
        row = re.sub(r"/[\w./-]*/scratchpad/[\w./-]*?(?=/scripts/|[' ])", "<tree>", row)
        rows.append(row if len(row) <= 300 else row[:297] + "...")
    for r in sorted(rows):
        print(r)
    tail = [ln for ln in lines if ln.startswith(("Ran ", "OK", "FAILED"))]
    print(f"# {' | '.join(tail)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
