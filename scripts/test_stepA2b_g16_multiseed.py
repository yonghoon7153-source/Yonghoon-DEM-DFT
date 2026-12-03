#!/usr/bin/env python3
"""Offline unit tests for Suyoung 2D Step A-2B 13-arm multiseed pack."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import run_stepA2b_g16_multiseed as a2b  # noqa: E402


class TestStepA2BG16Multiseed(unittest.TestCase):
    def test_13_arm_matrix_and_no_duplicates_with_stepA2(self) -> None:
        self.assertEqual(len(a2b.ARMS), 13)
        names = [a[0] for a in a2b.ARMS]
        self.assertEqual(len(set(names)), 13)
        # First 6 arms are K10 g16 so they schedule immediately at t=0
        self.assertTrue(all(a[4] == 16 and a[1] == 1.00 for a in a2b.ARMS[:6]))
        self.assertEqual({a[5] for a in a2b.ARMS[:6]}, {202, 303})
        # No overlap with already-archived Step A-2 s101/s202 g12 or s101 g16 arms
        existing_stepA2 = {
            "K10_S_g16_s101", "K10_F05_g16_s101", "K10_F00_g16_s101",
            "K10_S_g12_s101", "K10_S_g12_s202", "K10_F05_g12_s101", "K10_F05_g12_s202",
            "K10_F00_g12_s101", "K10_F00_g12_s202",
            "K02_A00_g12_s101", "K02_A00_g12_s202", "K02_F00_g12_s101", "K02_F00_g12_s202",
            "K02_A05_g12_s101_UL", "K02_A05_g12_s202", "K02_F05_g12_s101_UL", "K02_F05_g12_s202",
        }
        self.assertTrue(existing_stepA2.isdisjoint(set(names)))
        # Generous 12h timeout cap for g16
        self.assertGreaterEqual(a2b.LIMIT_S, 43200.0)

    def test_check_only_7_pinned_sources(self) -> None:
        rc = a2b.main(["--check-only"])
        self.assertEqual(rc, 0)


if __name__ == "__main__":
    unittest.main()
