#!/usr/bin/env python3
"""Round-8 mutants U01-U32: every failing test and subtest label, untruncated (DEVELOPMENT_DATA_ONLY).

run_mutations.py keeps a 600-character tail per mutant; this helper applies the same U mutations one at a time to a
scratch copy (the harness's own copy, replace and restore functions) and lists each failing test with its subtest
label, so the 'caught for the right reason' column of README section 15-4 can be read in full.

    python3 -B round8_fail_labels.py <harness run_mutations.py> <empty scratch folder>
"""
from __future__ import annotations

import importlib.util
import re
import subprocess
import sys
from pathlib import Path


def main() -> int:
    harness, dest = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    spec = importlib.util.spec_from_file_location("run_mutations", harness)
    rm = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(rm)
    if dest.exists() and any(dest.iterdir()):
        print("STOP dest must be empty")
        return 2
    dest.mkdir(parents=True, exist_ok=True)
    rm._copy_tree(dest)
    saved = {rel: (dest / rel).read_bytes() for rel in (rm.DRV, rm.RUN, rm.BLK, rm.MK)}
    for mid, rel, old, new, tests, what in [m for m in rm.MUTATIONS if m[0].startswith("U")]:
        p = dest / rel
        src = p.read_text(encoding="utf-8")
        pairs = list(zip(old, new)) if isinstance(old, tuple) else [(old, new)]
        if any(src.count(o) != 1 for o, _n in pairs):
            print(f"{mid} NOT_APPLIED")
            continue
        for o, n_ in pairs:
            src = src.replace(o, n_)
        p.write_text(src, encoding="utf-8")
        rm._clear_pyc(dest)
        if rel in (rm.DRV, rm.RUN, rm.MK):
            rm._maker(dest)
        ids = rm._test_ids(dest, tests)
        out = subprocess.run([sys.executable, "-B", "-m", "unittest", *ids], cwd=str(dest), env=rm._env(),
                             capture_output=True, text=True, timeout=1800)
        text = out.stdout + out.stderr
        fails = []
        for ln in text.splitlines():
            m = re.match(r"(FAIL|ERROR): (test_[0-9]+)\w* \([^)]*\)(?: \[(.*)\])?$", ln)
            if m:
                fails.append(f"{m.group(2)} [{m.group(3) or '-'}]" + (" ERROR" if m.group(1) == "ERROR" else ""))
        for r, raw in saved.items():
            (dest / r).write_bytes(raw)
        rm._clear_pyc(dest)
        print(f"{mid} rc={out.returncode} listed={','.join(t.split('_')[1] for t in tests)} | {what}")
        for f in fails:
            print(f"    {f}")
    for r, raw in saved.items():
        if (dest / r).read_bytes() != raw:
            print("STOP restore check failed")
            return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
