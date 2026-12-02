"""Test-first unit & smoke checks for 2D Coating MPM Stage 2 (7-SE Cluster S vs F)."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))

import coating_mpm_cluster_pilot as cmc  # noqa: E402


class TestCoatingMPMClusterPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = cmc.load_engine(REPO)

    def test_pinned_sources_and_7disk_zero_overlap(self):
        self.engine.verify()
        self.assertEqual(len(self.engine.source_record()), 7)
        c7 = cmc.build_7disk_se_cluster(np.array([0.50, 0.22]), 0.18, 0.03, 200)
        self.assertEqual(c7.shape, (7, 2))

    def test_smoke_s_and_f_cluster_wiring(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            for contact in ("S", "F"):
                r = cmc.run_cluster_arm(
                    self.engine, f"SMOKE_{contact}", contact=contact,
                    pinch_frac=0.40, shear_over_d=1.20, mu=0.5, cells=8,
                    out=root / contact, n_steps_override=4,
                )
                self.assertEqual(r["status"], "COMPLETE")
                self.assertEqual(r["n_se_disks"], 7)
                self.assertGreaterEqual(r["min_blade_n_over_sy"], 0.0)
                self.assertGreaterEqual(r["min_am_n_over_sy"], 0.0)


if __name__ == "__main__":
    unittest.main()
