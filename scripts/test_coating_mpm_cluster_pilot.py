"""Test-first unit & smoke checks for 2D Coating MPM Stage 2 (7-SE Cluster S vs F)."""
import csv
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
                with (root / contact / "trace.csv").open("r", encoding="ascii") as f_csv:
                    rows = list(csv.DictReader(f_csv))
                i_pk = max(range(len(rows)), key=lambda i: float(rows[i]["p_blade_n_over_sy"]))
                i_arc = max(range(len(rows)), key=lambda i: float(rows[i]["theta_cov_deg"]))
                self.assertEqual(r["max_load_step"], int(rows[i_pk]["step"]))
                self.assertEqual(r["max_arc_step"], int(rows[i_arc]["step"]))
                self.assertAlmostEqual(r["theta_cov_at_max_load_deg"], float(rows[i_pk]["theta_cov_deg"]), places=12)
                self.assertAlmostEqual(r["theta_cov_whole_trace_max_deg"], float(rows[i_arc]["theta_cov_deg"]), places=12)


if __name__ == "__main__":
    unittest.main()
