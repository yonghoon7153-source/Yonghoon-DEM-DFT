#!/usr/bin/env python3
"""Runs the pre-attack's v1adapt_agy.py against this work tree (DEVELOPMENT_DATA_ONLY; tool v2.1 re-run, 12-17).

The pre-attack script has one hard-coded REPO line (the pre-attack's own scratch tree, no longer there).  This wrapper
reads the script, replaces exactly that line with this tree's root (found from this file) and runs the rest unchanged.
Run from the tree root, as the pre-attack did:  python3 -I -B <this file>
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
SRC = ROOT / "docs" / "reviews" / "coating_stage3b0_r3_v2_preattack_20261217" / "scripts" / "v1adapt_agy.py"
text = SRC.read_text(encoding="utf-8")
new, n = re.subn(r"^REPO = Path\('[^'\n]*'\)$", "REPO = Path(__ROOT__)", text, flags=re.M)
if n != 1:
    raise SystemExit(f"STOP expected exactly one REPO line in {SRC.name}, found {n}")
exec(compile(new, str(SRC), "exec"), {"__name__": "__main__", "__file__": str(SRC), "__ROOT__": str(ROOT)})
