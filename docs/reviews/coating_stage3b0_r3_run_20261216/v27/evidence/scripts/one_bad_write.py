#!/usr/bin/env python3
"""A whole --run in which the receipt of one arm (R4) cannot be put into text for lack of memory (DEVELOPMENT_DATA_ONLY; a
stand-in arm function, no arm is computed).

    python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/one_bad_write.py

Run from the root of a tree that has the v2.7 test file (its helpers are used)."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, ".")
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
R4 = DRV.spec_by_tag()["R4"]["arm_id"]
REAL = json.dumps


def dumps(obj, *a, **k):
    if isinstance(obj, dict) and obj.get("schema") == DRV.RECEIPT_SCHEMA and obj.get("arm_id") == R4:
        raise MemoryError("synthetic")
    return REAL(obj, *a, **k)


def main() -> int:
    print(f"tool sha256 {T._sha256(Path(DRV.__file__))[:16]}")
    for workers in ("1", "3"):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "out"
            try:
                with T._v27_arm(DRV), mock.patch.object(json, "dumps", dumps):
                    rc = f"rc {DRV.main(['--run', '--out', str(out), '--workers', workers, '--arms', 'all'])}"
            except BaseException as exc:  # noqa: BLE001 - what the tool does is the result
                rc = f"stopped by {type(exc).__name__}"
            inp = DRV.load_out(out)
            fin = DRV.resolve_suite(inp)["per_arm"][R4]
            n = sum((out / sp["arm_id"] / "attempt_1" / DRV.RECEIPT_NAME).is_file() for sp in DRV.arm_specs())
            print(f"workers {workers}: --run {rc} · summary written {(out / DRV.SUMMARY_NAME).is_file()} · receipts {n}/9 · "
                  f"R4 {fin['class']} {fin.get('next_action')} · verdict {DRV.evaluate_r3(inp)['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
