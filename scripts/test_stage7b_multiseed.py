#!/usr/bin/env python3
"""Unit tests for Stage 7B multiseed + 35 MPa bridge runner (offline, zero LAMMPS needed)."""
from __future__ import annotations

import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import carbon_peel_stage7b_multiseed_run as s7b


class TestStage7BMultiseed(unittest.TestCase):
    def test_spec_matrix_and_ordering(self) -> None:
        specs = s7b.build_stage7b_specs()
        self.assertEqual(len(specs), 16)
        self.assertEqual(len({s["case_id"] for s in specs}), 16)
        # First 4 cases are Arm A long runs so 14-worker pool schedules them at t=0
        self.assertTrue(all(s["arm"] == "A_cbcluster" for s in specs[:4]))
        self.assertEqual({s["seed"] for s in specs[:4]}, {202, 303})
        # 35 MPa bridge covers all 3 seeds
        p35 = [s for s in specs if s["P_form_MPa"] == 35.0]
        self.assertEqual({s["seed"] for s in p35}, {101, 202, 303})
        # Hard Hertz cap <= 150 MPa across all 16 cases
        self.assertLessEqual(max(s["P_form_MPa"] for s in specs), 150.0)
        # Exactly 1 gentle unload recovery case (150 MPa s101)
        gentle = [s for s in specs if s.get("gentle_unload")]
        self.assertEqual(len(gentle), 1)
        self.assertEqual(gentle[0]["case_id"], "S7B_plam150_B_s101_gentle")

    def test_dry_run_all_16_decks(self) -> None:
        res = s7b.dry_run_self_test()
        self.assertEqual(res["dry_run"], "PASS")
        self.assertEqual(res["n_specs"], 16)
        self.assertEqual(res["plam_max_MPa_cap"], 150.0)
        self.assertEqual(res["n_gentle_unload"], 1)

    def test_audit_peel_curve_csv_detects_dup_and_nan(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "curve.csv"
            with p.open("w", newline="", encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["step", "disp_um", "sigma_MPa"])
                w.writerow([0, 0.0, 0.01])
                w.writerow([200, 0.001, 0.05])
                w.writerow([200, 0.002, float("nan")])
            qc = s7b.audit_peel_curve_csv(p)
            self.assertTrue(qc["exists"])
            self.assertEqual(qc["n_rows"], 3)
            self.assertEqual(qc["dup_steps"], 1)
            self.assertEqual(qc["non_monotonic_steps"], 1)
            self.assertEqual(qc["nonfinite_count"], 1)

    def test_p95_patch_3runs_decks_and_gate(self) -> None:
        patch_specs = s7b.build_stage7b_p95_patch_specs()
        self.assertEqual(len(patch_specs), 3)
        self.assertEqual(
            [s["case_id"] for s in patch_specs],
            ["S7B_plam50_B_s202_p95", "S7B_plam100_B_s202_p95", "S7B_plam150_B_s101_gentle_p95"],
        )
        nw_mock = dict(s7b.s6.build_nonwoven_initial_cnf(seed=101))
        nw_mock["bot_grip_ids"] = list(range(1, 25))
        nw_mock["n_cross_bonds"] = 20
        ptbl = s7b.s2.build_pair_table_custom()
        for sp in patch_specs:
            self.assertTrue(sp.get("p95_grip"))
            bed = s7b.s6.add_agc_layer_on_cnf(nw_mock, seed=sp["seed"])
            deck = s7b.build_stage7b_peel_deck(sp, bed, ptbl)
            self.assertIn("label p95_loop", deck)
            self.assertIn("variable n_p95_tgt equal $(0.05 * v_n_agc_tot)", deck)
            self.assertIn("ERROR_NGRIP_TOO_LOW", deck)
            self.assertIn("${z_grip_cut} ${z_grip_hi}", deck)
            if sp["P_form_MPa"] == 150.0:
                self.assertIn("variable v_p equal 0.12", deck)

    def test_p95_complement_4runs_and_stage8_multiseed_18pack(self) -> None:
        import carbon_peel_stage8_mode2_run as s8b1

        comp_specs = s7b.build_stage7b_p95_complement_specs()
        self.assertEqual(len(comp_specs), 4)
        self.assertEqual(
            [s["case_id"] for s in comp_specs],
            [
                "S7B_plam150_B_s202_gentle_p95",
                "S7B_plam150_B_s303_gentle_p95",
                "S7B_plam50_B_s101_p95",
                "S7B_plam100_B_s101_p95",
            ],
        )
        nw_mock = dict(s7b.s6.build_nonwoven_initial_cnf(seed=101))
        nw_mock["bot_grip_ids"] = list(range(1, 25))
        nw_mock["n_cross_bonds"] = 20
        ptbl = s7b.s2.build_pair_table_custom()
        for sp in comp_specs:
            bed = s7b.s6.add_agc_layer_on_cnf(nw_mock, seed=sp["seed"])
            deck = s7b.build_stage7b_peel_deck(sp, bed, ptbl)
            self.assertIn("label p95_loop", deck)
            self.assertIn("ERROR_NGRIP_TOO_LOW", deck)

        s8_specs = s8b1.build_stage8_b1_multiseed_pack_specs()
        self.assertEqual(len(s8_specs), 18)
        self.assertEqual(len({s["case_id"] for s in s8_specs}), 18)
        bed = s7b.s6.add_agc_layer_on_cnf(nw_mock, seed=101)
        for sp in s8_specs:
            self.assertTrue(sp.get("p95_grip"))
            deck = s8b1.build_stage8_b1_deck(sp, bed, ptbl)
            self.assertIn("label p95_loop", deck)
            self.assertIn("ERROR_NGRIP_TOO_LOW", deck)
            self.assertIn("STATE_GRIP ngrip=${ngrip_top}", deck)


if __name__ == "__main__":
    unittest.main()
