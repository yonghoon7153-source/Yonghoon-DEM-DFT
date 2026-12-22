#!/usr/bin/env python3
"""The nine P1 counterexamples that change a written record (ledger R3V6C-P101 · P103 - P106 · R3V6A-P101 - P104), done as
the task asks: a set written by the tool's writer, then the files edited on disk, then every reading path
(DEVELOPMENT_DATA_ONLY; synthetic receipts, no arm is computed).

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/nine_edits.py

Run from the root of a tree that has the v2.7 test file (its case list _v27_nine and helpers are used; on the v2.6 tool the
helper writes the same records as plain text).  One line per case: verdict before the edit -> after it, rc of --verify-out
after a new summary, rc of the formal bundle, class and first reason of an edited arm."""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, ".")
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()


def main() -> int:
    print(f"tool sha256 {T._sha256(Path(DRV.__file__))[:16]} · python {sys.version.split()[0]} · numpy {T.np.__version__}")
    n = stopped = 0
    for fid, label, suite, edits, _v26 in T._v27_nine(DRV):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            out = root / "out"
            T._v2_write(DRV, out, suite)
            before = DRV.make_summary(out, wall_s=0)["verdict"]
            T._v27_apply(DRV, out, edits)
            summ = DRV.make_summary(out, wall_s=0)
            verify = T._v27_cli(DRV, "--verify-out", "--out", str(out))[0]
            bundle = DRV.make_bundle(out_dir=out, run_dir=root, dest=root / "b.tgz", partial=False, extra_paths=[], deny_tokens=[])[0]
            aid = DRV.spec_by_tag()[edits[0][0]]["arm_id"]
            fin = DRV.resolve_suite(DRV.load_out(out))["per_arm"][aid]
            n += 1
            stop = summ["verdict"] == DRV.VERDICT_TECH and fin["class"] == DRV.CLASS_TECH_TOOL and verify == 2 and bundle == 2
            stopped += stop
            print(f"{'STOP' if stop else 'PASSED THROUGH'} {fid} {label!a}: {before} -> {summ['verdict']} · verify rc {verify} · "
                  f"formal bundle rc {bundle} · {fin['class']} {((fin.get('tech_reasons') or ['-'])[0])[:60]}")
    print(f"{stopped} of {n} edited sets stopped in every path")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
