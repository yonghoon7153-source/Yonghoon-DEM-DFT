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
            self.assertEqual(sp.get("study_status"), "EXPLORATORY_POST_STRUCTURAL_HOLD")
            self.assertEqual(sp.get("prereg_b1_disposition"), "STRUCTURAL_HOLD_FINAL")
            deck = s8b1.build_stage8_b1_deck(sp, bed, ptbl)
            self.assertIn("label p95_loop", deck)
            self.assertIn("ERROR_NGRIP_TOO_LOW", deck)
            self.assertIn("STATE_GRIP ngrip=${ngrip_top}", deck)

    def test_r2_7b02_legacy_ngrip_guard_and_receipt_rejection(self) -> None:
        """R2-7B02: legacy branch MUST enforce ngrip >= 100 in deck and reject ngrip < 100 receipts."""
        specs = s7b.build_stage7b_specs()
        legacy_sp = specs[0]
        self.assertFalse(legacy_sp.get("p95_grip", False))
        # Python post-check rejects ngrip=1/2/99 and accepts >=100
        for bad_n in (-1, 0, 1, 2, 99):
            with self.assertRaises(RuntimeError):
                s7b.validate_grip_qc(legacy_sp["case_id"], bad_n, legacy_sp)
        s7b.validate_grip_qc(legacy_sp["case_id"], 100, legacy_sp)
        # p95 branch requires >=300
        p95_sp = s7b.build_stage7b_p95_patch_specs()[0]
        with self.assertRaises(RuntimeError):
            s7b.validate_grip_qc(p95_sp["case_id"], 299, p95_sp)
        s7b.validate_grip_qc(p95_sp["case_id"], 300, p95_sp)
        # Existing low-ngrip checkpoint MUST be rejected on resume (not silently accepted as PASS)
        with tempfile.TemporaryDirectory() as td:
            ckpt = Path(td) / f"_done_{legacy_sp['case_id']}.json"
            ckpt.write_text('{"case_id": "x", "n_top_grip": 1}\n', encoding="utf-8")
            with self.assertRaises(RuntimeError):
                s7b._worker_run_case(legacy_sp, "lmp_serial", td, {})

    def test_r2_6b03_missing_engine_state_markers_never_verify_true(self) -> None:
        """R2-6B03: analyze_bond_stages MUST return None/False when engine STATE_BONDS_* markers are absent."""
        import carbon_peel_stage6b_fcr_sweep_run as s6b

        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            for st in s6b.STAGE_ORDER:
                hdr = (
                    "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n2\n"
                    "ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\n"
                    "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
                    "1 1 1 2\n2 2 1 10\n"
                )
                (tdir / f"bonds_{st}.dump").write_text(hdr, encoding="utf-8")
            # Empty engine state table -> MUST NOT return True!
            aud_missing = s6b.analyze_bond_stages(tdir, {})
            for st in s6b.STAGE_ORDER:
                c = aud_missing["stages"][st]
                self.assertEqual(c["total"], 2)
                self.assertIsNone(c["lammps_bonds_var"])
                self.assertIs(c["engine_marker_present"], False)
                self.assertIsNone(c["dump_matches_lammps"])
            # Mismatched engine state table -> MUST return False!
            bad_states = {f"STATE_BONDS_{st.upper()}": {"nb": 99.0} for st in s6b.STAGE_ORDER}
            aud_bad = s6b.analyze_bond_stages(tdir, bad_states)
            for st in s6b.STAGE_ORDER:
                c = aud_bad["stages"][st]
                self.assertEqual(c["lammps_bonds_var"], 99)
                self.assertIs(c["engine_marker_present"], True)
                self.assertIs(c["dump_matches_lammps"], False)
            # Exact matching engine state table -> MUST return True!
            good_states = {f"STATE_BONDS_{st.upper()}": {"nb": 2.0} for st in s6b.STAGE_ORDER}
            aud_ok = s6b.analyze_bond_stages(tdir, good_states)
            for st in s6b.STAGE_ORDER:
                c = aud_ok["stages"][st]
                self.assertEqual(c["lammps_bonds_var"], 2)
                self.assertIs(c["engine_marker_present"], True)
                self.assertIs(c["dump_matches_lammps"], True)


if __name__ == "__main__":
    unittest.main()
