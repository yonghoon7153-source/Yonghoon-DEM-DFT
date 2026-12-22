#!/usr/bin/env python3
"""Runs a reviewer's v2.6 probe on the v2.7 tool with one difference: a run record or receipt that the probe puts on disk as
plain text (Path.write_text) goes through the tool's writer, as the worker does (DEVELOPMENT_DATA_ONLY).

    PYTHONPATH=. python3 -B docs/reviews/coating_stage3b0_r3_run_20261216/v27/evidence/scripts/probe_shim.py <probe.py>

The probe itself is not changed.  Without this, such a record has no write-time hash and is record damage by rule."""
from __future__ import annotations

import json
import runpy
import sys
from pathlib import Path

sys.path.insert(0, ".")
import scripts.test_coating_mpm_stage3b0_r3 as T  # noqa: E402

DRV = T._drv()
REAL = Path.write_text
WRITERS: dict = {}   # one writer per attempt folder, as one worker writes one attempt


def write_text(self, data, *a, **k):
    if self.name in (DRV.RECEIPT_NAME, DRV.RUN_RECORD_NAME) and self.parent.name.startswith("attempt_"):
        if self.parent not in WRITERS or not DRV.record_hashes_path(self.parent).is_file():
            WRITERS[self.parent] = DRV.AttemptWriter(self.parent)
        WRITERS[self.parent].write(self.name, json.loads(data))
        return len(data)
    return REAL(self, data, *a, **k)


Path.write_text = write_text
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
