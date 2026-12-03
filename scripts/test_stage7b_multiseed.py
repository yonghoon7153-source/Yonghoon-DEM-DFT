#!/usr/bin/env python3
"""Unit tests for Stage 7B multiseed + 35 MPa bridge runner (offline, zero LAMMPS needed)."""
from __future__ import annotations

import csv
import json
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
                self.assertIs(c["dump_file_present"], True)
                self.assertIs(c["engine_marker_present"], True)
                self.assertIs(c["dump_matches_lammps"], True)

            # Reverse direction (R2-6B03): missing dump file + engine says nb=0 MUST NOT return True!
            with tempfile.TemporaryDirectory() as empty_td:
                zero_states = {f"STATE_BONDS_{st.upper()}": {"nb": 0.0} for st in s6b.STAGE_ORDER}
                aud_nodump = s6b.analyze_bond_stages(Path(empty_td), zero_states)
                for st in s6b.STAGE_ORDER:
                    c = aud_nodump["stages"][st]
                    self.assertIs(c["dump_file_present"], False)
                    self.assertIsNone(c["total"])
                    self.assertIs(c["engine_marker_present"], True)
                    self.assertIsNone(c["dump_matches_lammps"])

            # Legacy cache replay (R2-6B03): reusing legacy receipt without engine_state_markers.txt
            # MUST preserve original file verbatim and downgrade returned derived audit to None/False!
            with tempfile.TemporaryDirectory() as replay_td:
                rdir = Path(replay_td)
                sp = s6b.build_stage6b_specs()[0]
                cid = sp["case_id"]
                legacy_rec = {
                    "case_id": cid,
                    "bond_stage_type_audit": {
                        "stages": {
                            st: {"total": 148, "lammps_bonds_var": 148, "dump_matches_lammps": True}
                            for st in s6b.STAGE_ORDER
                        },
                        "transitions": {},
                    },
                }
                ckpt = rdir / f"_done_{cid}.json"
                raw_orig = json.dumps(legacy_rec, indent=2) + "\n"
                ckpt.write_text(raw_orig, encoding="utf-8")
                got = s6b.run_one_case(sp, "lmp_serial", rdir, smoke_mode=False)
                # Original file untouched on disk
                self.assertEqual(ckpt.read_text(encoding="utf-8"), raw_orig)
                # Returned derived audit MUST NOT claim True without independent engine markers
                for st in s6b.STAGE_ORDER:
                    st_d = got["bond_stage_type_audit"]["stages"][st]
                    self.assertIs(st_d["engine_marker_present"], False)
                    self.assertIsNone(st_d["lammps_bonds_var"])
                    self.assertIsNone(st_d["dump_matches_lammps"])

    def test_r2_6b03_five_dump_cases_fresh_and_reuse_coherence(self) -> None:
        """R2-6B03 Round 3C: verify all 5 dump states (valid, missing, 0-byte/truncated, mismatch, valid 0-bond) on fresh & reuse."""
        import json
        import carbon_peel_stage6b_fcr_sweep_run as s6b

        def _valid_dump(n_bonds: int) -> str:
            rows = [f"{i + 1} 1 {2 * i + 1} {2 * i + 2}" for i in range(n_bonds)]
            body = ("\n".join(rows) + "\n") if rows else ""
            return (
                "ITEM: TIMESTEP\n0\n"
                f"ITEM: NUMBER OF ENTRIES\n{n_bonds}\n"
                "ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\n"
                "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
                + body
            )

        # Case 1: valid normal dumps (init=4 -> after_form=3, broken=1)
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            (tdir / "bonds_init.dump").write_text(_valid_dump(4), encoding="utf-8")
            for st in s6b.STAGE_ORDER[1:]:
                (tdir / f"bonds_{st}.dump").write_text(_valid_dump(3), encoding="utf-8")
            states_ok = {"STATE_BONDS_INIT": {"nb": 4.0}, **{f"STATE_BONDS_{st.upper()}": {"nb": 3.0} for st in s6b.STAGE_ORDER[1:]}}
            aud1 = s6b.analyze_bond_stages(tdir, states_ok)
            self.assertEqual(aud1["stages"]["after_form"]["total"], 3)
            self.assertIs(aud1["stages"]["after_form"]["dump_matches_lammps"], True)
            self.assertEqual(aud1["stages"]["after_form"]["verification_scope"], "independent_engine_marker_verified")
            self.assertEqual(aud1["transitions"]["init_to_after_form"]["broken_total"], 1)

            # Case 2: missing after_form file + marker nb=0 -> None / None / None
            (tdir / "bonds_after_form.dump").unlink()
            states_z = dict(states_ok, STATE_BONDS_AFTER_FORM={"nb": 0.0})
            aud2 = s6b.analyze_bond_stages(tdir, states_z)
            self.assertIsNone(aud2["stages"]["after_form"]["total"])
            self.assertIsNone(aud2["stages"]["after_form"]["dump_matches_lammps"])
            self.assertIsNone(aud2["transitions"]["init_to_after_form"]["broken_total"])

            # Case 3: 0-byte or truncated before header + marker nb=0 -> MUST fail parse & leave transition None!
            for bad_content in ("", "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n3\n"):
                (tdir / "bonds_after_form.dump").write_text(bad_content, encoding="utf-8")
                aud3 = s6b.analyze_bond_stages(tdir, states_z)
                self.assertIs(aud3["stages"]["after_form"]["dump_parse_ok"], False)
                self.assertIsNone(aud3["stages"]["after_form"]["total"])
                self.assertIsNone(aud3["stages"]["after_form"]["dump_matches_lammps"])
                self.assertEqual(aud3["stages"]["after_form"]["verification_scope"], "unverified_invalid_dump")
                self.assertIsNone(aud3["transitions"]["init_to_after_form"]["broken_total"])

            # Case 4a: 0-byte dump + marker nb=3 -> parse fails, transition None
            (tdir / "bonds_after_form.dump").write_text("", encoding="utf-8")
            aud4a = s6b.analyze_bond_stages(tdir, states_ok)
            self.assertIsNone(aud4a["stages"]["after_form"]["total"])
            self.assertIsNone(aud4a["transitions"]["init_to_after_form"]["broken_total"])

            # Case 4b: valid 0-bond dump + marker nb=3 (mismatch!) -> dump_matches=False, mismatch scope, transition None!
            (tdir / "bonds_after_form.dump").write_text(_valid_dump(0), encoding="utf-8")
            aud4b = s6b.analyze_bond_stages(tdir, states_ok)
            self.assertEqual(aud4b["stages"]["after_form"]["total"], 0)
            self.assertIs(aud4b["stages"]["after_form"]["dump_matches_lammps"], False)
            self.assertEqual(aud4b["stages"]["after_form"]["verification_scope"], "mismatch_dump_vs_engine_marker")
            self.assertIsNone(aud4b["transitions"]["init_to_after_form"]["broken_total"])

            # Case 5: syntactically valid 0-bond dump + marker nb=0 -> 0 / True / broken=4!
            aud5 = s6b.analyze_bond_stages(tdir, states_z)
            self.assertIs(aud5["stages"]["after_form"]["dump_parse_ok"], True)
            self.assertEqual(aud5["stages"]["after_form"]["total"], 0)
            self.assertIs(aud5["stages"]["after_form"]["dump_matches_lammps"], True)
            self.assertEqual(aud5["stages"]["after_form"]["verification_scope"], "independent_engine_marker_verified")
            self.assertEqual(aud5["transitions"]["init_to_after_form"]["broken_total"], 4)

            # Reuse coherence: legacy archived total=108 MUST NOT coexist with live 0-bond dump_matches=True!
            out_dir = Path(td) / "reuse_case"
            cid = "S6B_TEST"
            bdir = out_dir / "bonds_raw" / cid
            bdir.mkdir(parents=True)
            (bdir / "bonds_init.dump").write_text(_valid_dump(4), encoding="utf-8")
            for st in s6b.STAGE_ORDER[1:]:
                (bdir / f"bonds_{st}.dump").write_text(_valid_dump(0), encoding="utf-8")
            marker_txt = "STATE_BONDS_INIT step=0 nb=4\n" + "".join(
                f"STATE_BONDS_{st.upper()} step=1 nb=0\n" for st in s6b.STAGE_ORDER[1:]
            )
            (bdir / "engine_state_markers.txt").write_text(marker_txt, encoding="utf-8")
            legacy = {"case_id": cid, "bond_stage_type_audit": {"stages": {"after_form": {"total": 108}}, "transitions": {}}}
            derived = s6b.normalize_stage6b_reused_receipt(legacy, out_dir, cid)
            # Live audit is 100% coherent (total=0, match=True, broken=4); archived 108 is separated!
            self.assertEqual(derived["bond_stage_type_audit"]["stages"]["after_form"]["total"], 0)
            self.assertIs(derived["bond_stage_type_audit"]["stages"]["after_form"]["dump_matches_lammps"], True)
            self.assertEqual(derived["bond_stage_type_audit"]["transitions"]["init_to_after_form"]["broken_total"], 4)
            self.assertEqual(derived["archived_bond_stage_type_audit_verbatim"]["stages"]["after_form"]["total"], 108)

    def test_r2_b101_all_nonpilot_paths_and_legacy_cache_replay_tagged(self) -> None:
        """R2-B101: general CLI (0.05/0.025) & 18-pack MUST enforce exploratory tags on fresh & cached paths."""
        import json
        from unittest import mock
        import carbon_peel_stage8_mode2_run as s8b1

        class _SyncPool:
            def __init__(self, max_workers: int = 1) -> None:
                pass
            def __enter__(self):
                return self
            def __exit__(self, *exc):
                return False
            def submit(self, fn, *a, **kw):
                res = fn(*a, **kw)
                class _F:
                    def result(self_inner):
                        return res
                return _F()

        # 1) General non-pilot specs at BOTH v=0.05 and v=0.025 carry both tags (10/10)
        for vp in (0.05, 0.025):
            specs = s8b1.build_stage8_b1_specs(pilot_only=False, v_pull=vp)
            self.assertEqual(len(specs), 5)
            for sp in specs:
                self.assertEqual(sp["study_status"], "EXPLORATORY_POST_STRUCTURAL_HOLD")
                self.assertEqual(sp["prereg_b1_disposition"], "STRUCTURAL_HOLD_FINAL")

        # 2) Legacy untagged cache replay via real main() for general CLI (0.05 & 0.025) AND 18-pack
        with tempfile.TemporaryDirectory() as td:
            out_dir = Path(td)
            for sd in (101, 202, 303):
                (out_dir / f"_settled_nonwoven_cnf_s{sd}.json").write_text(
                    json.dumps({"settled_height_um": 1.0, "atoms": [], "bonds": []}), encoding="utf-8"
                )
            # Seed untagged legacy _done_*.json receipts for 18-pack + 5@0.05 + 5@0.025
            all_specs = (
                s8b1.build_stage8_b1_multiseed_pack_specs()
                + s8b1.build_stage8_b1_specs(pilot_only=False, v_pull=0.05)
                + s8b1.build_stage8_b1_specs(pilot_only=False, v_pull=0.025)
            )
            orig_bytes = {}
            for sp in all_specs:
                p = out_dir / f"_done_{sp['case_id']}.json"
                raw = json.dumps({"case_id": sp["case_id"], "tau_max_MPa": 0.22}) + "\n"
                p.write_text(raw, encoding="utf-8")
                orig_bytes[p] = raw

            with mock.patch.object(s8b1.concurrent.futures, "ProcessPoolExecutor", _SyncPool), \
                 mock.patch.object(s8b1.concurrent.futures, "as_completed", lambda fs: list(fs)):
                for argv, sname, n_exp in (
                    (["prog", "--out-dir", str(out_dir), "--multiseed-pack"], "stage8_b1_multiseed_pack_summary.json", 18),
                    (["prog", "--out-dir", str(out_dir), "--v-pull", "0.05"], "stage8_b1_summary_v0p05.json", 5),
                    (["prog", "--out-dir", str(out_dir), "--v-pull", "0.025"], "stage8_b1_summary_v0p025.json", 5),
                ):
                    with mock.patch.object(sys, "argv", argv):
                        s8b1.main()
                    sm = json.loads((out_dir / sname).read_text(encoding="utf-8"))
                    self.assertNotIn("Production", sm["stage"])
                    self.assertEqual(sm["study_status"], "EXPLORATORY_POST_STRUCTURAL_HOLD")
                    self.assertEqual(sm["prereg_b1_disposition"], "STRUCTURAL_HOLD_FINAL")
                    self.assertEqual(len(sm["cases"]), n_exp)
                    for c in sm["cases"]:
                        self.assertEqual(c["study_status"], "EXPLORATORY_POST_STRUCTURAL_HOLD")
                        self.assertEqual(c["prereg_b1_disposition"], "STRUCTURAL_HOLD_FINAL")
            # Original legacy receipts preserved verbatim on disk
            for p, raw in orig_bytes.items():
                self.assertEqual(p.read_text(encoding="utf-8"), raw)

    def test_r3d_w01_w02_w03_extra_rows_col_order_and_top_level_propagation(self) -> None:
        """Round 3D R2-6B03 (3D-W01/W02/W03): trailing rows, permuted columns, non-int tokens, and top-level vgcf_bond_stats null propagation."""
        import json
        from unittest import mock
        import carbon_peel_stage6b_fcr_sweep_run as s6b

        def _dump(rows: list[tuple[int, int, int]], *, declared: int | None = None, cols: str = "index c_bprop[1] c_bprop[2] c_bprop[3]", perm: tuple[int, int, int, int] = (0, 1, 2, 3)) -> str:
            n_decl = len(rows) if declared is None else declared
            hdr = (
                f"ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n{n_decl}\n"
                f"ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\nITEM: ENTRIES {cols}\n"
            )
            body_lines = []
            for i, (bt, a1, a2) in enumerate(rows, 1):
                vals = [str(i), str(bt), str(a1), str(a2)]
                body_lines.append(" ".join(vals[p] for p in perm) + "\n")
            return hdr + "".join(body_lines)

        r_init = [(1, 1, 2), (1, 2, 3), (1, 3, 4), (2, 1, 10)]
        r_post = [(1, 1, 2), (1, 2, 3), (2, 1, 10)]

        with tempfile.TemporaryDirectory(prefix="s6b_r3d_") as td:
            tp = Path(td)

            # 1) 3D-W01: declared 0 entries with 3 trailing rows MUST fail parse!
            p_extra0 = tp / "extra0.dump"
            p_extra0.write_text(_dump(r_post, declared=0), encoding="utf-8")
            b, ok, rsn = s6b.try_parse_bond_dump(p_extra0)
            self.assertIsNone(b)
            self.assertFalse(ok)
            self.assertEqual(rsn, "extra_trailing_rows_after_entries")

            # Also declared 3 with 4 rows -> MUST fail parse!
            p_extra1 = tp / "extra1.dump"
            p_extra1.write_text(_dump(r_init, declared=3), encoding="utf-8")
            b2, ok2, rsn2 = s6b.try_parse_bond_dump(p_extra1)
            self.assertIsNone(b2)
            self.assertFalse(ok2)
            self.assertEqual(rsn2, "extra_trailing_rows_after_entries")

            # 2) 3D-W02: permuted columns mapped by header name produce IDENTICAL bond set; non-int or missing header fails!
            p_canon = tp / "canon.dump"
            p_perm = tp / "perm.dump"
            p_canon.write_text(_dump(r_init), encoding="utf-8")
            p_perm.write_text(
                _dump(r_init, cols="c_bprop[3] c_bprop[1] index c_bprop[2]", perm=(3, 1, 0, 2)),
                encoding="utf-8",
            )
            bc, okc, _ = s6b.try_parse_bond_dump(p_canon)
            bp, okp, _ = s6b.try_parse_bond_dump(p_perm)
            self.assertTrue(okc and okp)
            self.assertEqual(bc, bp)

            p_float = tp / "float_tok.dump"
            p_float.write_text(_dump(r_post).replace("1 1 1 2", "1 1.5 1 2"), encoding="utf-8")
            self.assertFalse(s6b.try_parse_bond_dump(p_float)[1])

            p_badhdr = tp / "badhdr.dump"
            p_badhdr.write_text(_dump(r_post, cols="c1 c2 c3 c4"), encoding="utf-8")
            self.assertFalse(s6b.try_parse_bond_dump(p_badhdr)[1])

            # 3) 3D-W03: Fresh run_one_case() with valid 0-bond after_unload + marker nb=3 (mismatch!)
            #    MUST propagate None to top-level vgcf_bond_stats.nbonds_vgcf_post_comp & nbonds_broken_comp (NEVER 4!)
            #    AND 0-byte after_unload MUST NOT crash with TypeError(int - None)!
            spec = s6b.build_stage6b_specs()[1]
            for mode_name, unload_dump_txt in (("mismatch_zero", _dump([])), ("zero_byte", "")):
                out_dir = tp / f"fresh_{mode_name}"
                out_dir.mkdir(parents=True)

                def _fake_lmp(cmd, cwd, capture_output, text):
                    td_p = Path(cwd)
                    (td_p / "bonds_init.dump").write_text(_dump(r_init), encoding="utf-8")
                    (td_p / "bonds_after_form.dump").write_text(_dump(r_post), encoding="utf-8")
                    (td_p / "bonds_after_oper.dump").write_text(_dump(r_post), encoding="utf-8")
                    (td_p / "bonds_after_unload.dump").write_text(unload_dump_txt, encoding="utf-8")
                    (td_p / "bonds_end_peel.dump").write_text(_dump(r_post), encoding="utf-8")
                    (td_p / "pairs_peak_comp.dump").write_text("", encoding="utf-8")
                    (td_p / "pairs_step0.dump").write_text("", encoding="utf-8")
                    stdout = (
                        "STATE_BONDS_INIT nb=4\n"
                        "STATE_BONDS_AFTER_FORM nb=3\n"
                        "STATE_BONDS_AFTER_OPER nb=3\n"
                        "STATE_BONDS_AFTER_UNLOAD nb=3\n"
                        "STATE_BONDS_END_PEEL nb=3\n"
                    )
                    return mock.Mock(returncode=0, stdout=stdout, stderr="")

                fake_s5_res = {
                    "case_id": spec["case_id"], "sigma_max_MPa": 0.2,
                    "G_dem_J_m2": 0.008, "G_dem_grip_J_m2": 0.008,
                    "break_location": "intralayer_AgC", "truncated": False,
                }
                with mock.patch.object(s6b.subprocess, "run", side_effect=_fake_lmp), \
                     mock.patch.object(s6b, "compute_exact_contact_metrics", return_value={}), \
                     mock.patch.object(s6b.s5, "postprocess_stage5", return_value=dict(fake_s5_res)):
                    res = s6b.run_one_case(spec, "lmp_fake", out_dir, smoke_mode=False)

                vstats = res["vgcf_bond_stats"]
                self.assertEqual(vstats["nbonds_vgcf_init"], 4)
                self.assertIsNone(vstats["nbonds_vgcf_post_comp"])
                self.assertIsNone(vstats["nbonds_broken_comp"])
                self.assertIsNone(vstats["nbonds_broken_peel"])
                self.assertIsNone(res["bond_stage_type_audit"]["transitions"]["after_oper_to_after_unload"]["broken_total"])

                # Reusing the saved receipt keeps top-level vgcf_bond_stats coherent (still None, not 4!)
                reused = s6b.run_one_case(spec, "lmp_fake", out_dir, smoke_mode=False)
                self.assertIsNone(reused["vgcf_bond_stats"]["nbonds_vgcf_post_comp"])
                self.assertIsNone(reused["vgcf_bond_stats"]["nbonds_broken_comp"])

            # 4) 3D-W03 reuse provenance separation: archived top-level 108 vs live disk 0+0 -> live=0/broken=4, archived=108!
            r_out = tp / "reuse_top"
            cid = "S6B_REUSE_TOP"
            bdir = r_out / "bonds_raw" / cid
            bdir.mkdir(parents=True)
            (bdir / "bonds_init.dump").write_text(_dump(r_init), encoding="utf-8")
            for st in s6b.STAGE_ORDER[1:]:
                (bdir / f"bonds_{st}.dump").write_text(_dump([]), encoding="utf-8")
            (bdir / "engine_state_markers.txt").write_text(
                "STATE_BONDS_INIT nb=4\n" + "".join(f"STATE_BONDS_{st.upper()} nb=0\n" for st in s6b.STAGE_ORDER[1:]),
                encoding="utf-8",
            )
            prev_rcpt = {
                "case_id": cid,
                "vgcf_bond_stats": {"nbonds_vgcf_init": 4, "nbonds_vgcf_post_comp": 108, "nbonds_broken_comp": 40},
                "bond_stage_type_audit": {"stages": {"after_unload": {"total": 108}}, "transitions": {}},
            }
            der = s6b.normalize_stage6b_reused_receipt(prev_rcpt, r_out, cid)
            self.assertEqual(der["vgcf_bond_stats"]["nbonds_vgcf_post_comp"], 0)
            self.assertEqual(der["vgcf_bond_stats"]["nbonds_broken_comp"], 4)
            self.assertEqual(der["archived_vgcf_bond_stats_verbatim"]["nbonds_vgcf_post_comp"], 108)

    def test_r3e_w01_w02_strict_single_frame_no_preheader_no_dup_and_marker_integrity(self) -> None:
        """Round 3E R2-6B03 (3E-W01/3E-W02): reject pre-ENTRIES rows, corrupted 1st+2nd frame, duplicate bonds, fractional/NaN/Inf/conflicting markers."""
        import carbon_peel_stage6b_fcr_sweep_run as s6b

        def _valid_dump(rows: list[tuple[int, int, int]]) -> str:
            hdr = (
                f"ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
                "ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\n"
                "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
            )
            body = "".join(f"{i} {bt} {a1} {a2}\n" for i, (bt, a1, a2) in enumerate(rows, 1))
            return hdr + body

        r_init = [(1, 1, 2), (1, 2, 3), (2, 1, 10), (2, 2, 11)]
        r_post = [(1, 1, 2), (1, 2, 3), (2, 1, 10)]
        with tempfile.TemporaryDirectory(prefix="r3e_w_") as td:
            tp = Path(td)

            # 1) 3E-W01: Declared 0 entries with data rows moved BEFORE ITEM: ENTRIES -> MUST FAIL parse & return None broken!
            pre_entries = (
                "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n0\n"
                "ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\n"
                "1 1 1 2\n2 1 2 3\n3 2 1 10\n"
                "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
            )
            p_pre = tp / "pre_entries.dump"
            p_pre.write_text(pre_entries, encoding="utf-8")
            b, ok, rsn = s6b.try_parse_bond_dump(p_pre)
            self.assertIsNone(b)
            self.assertFalse(ok)
            self.assertEqual(rsn, "unexpected_record_before_entries")

            # 2) 3E-W01: Corrupted 1st frame ENTRIES + appended 2nd frame -> MUST FAIL parse (zero cross-frame splicing)!
            spliced = (
                "ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n3\n"
                "ITEM: BOX BOUNDS pp pp ff\n0 2\n0 2\n0 4\n"
                "CORRUPTED_HEADER\n1 1 1 2\n2 1 2 3\n3 2 1 10\n"
                + _valid_dump([(1, 1, 2), (2, 5, 6), (2, 7, 8)])
            )
            p_spl = tp / "spliced.dump"
            p_spl.write_text(spliced, encoding="utf-8")
            self.assertFalse(s6b.try_parse_bond_dump(p_spl)[1])

            # 3) 3E-W01: Duplicate bond key within declared n_entries -> MUST FAIL parse (len(bonds) == n_entries)!
            p_dup = tp / "dup_bond.dump"
            p_dup.write_text(_valid_dump([(1, 1, 2), (1, 2, 1), (2, 1, 10)]), encoding="utf-8")
            bd, okd, rsnd = s6b.try_parse_bond_dump(p_dup)
            self.assertIsNone(bd)
            self.assertFalse(okd)
            self.assertEqual(rsnd, "duplicate_bond_entry")

            # 4) 3E-W02: Engine markers — exact 3 and 3.0 pass; 3.49 / nan / inf / -1 / conflicting 2 vs 3 -> unverified_invalid_engine_marker (no crash, top-level None)!
            bdir = tp / "markers_case"
            bdir.mkdir()
            (bdir / "bonds_init.dump").write_text(_valid_dump(r_init), encoding="utf-8")
            for st in s6b.STAGE_ORDER[1:]:
                (bdir / f"bonds_{st}.dump").write_text(_valid_dump(r_post), encoding="utf-8")

            ok_txt = (
                "STATE_BONDS_INIT nb=4\n"
                "STATE_BONDS_AFTER_FORM nb=3.0\n"
                "STATE_BONDS_AFTER_OPER nb=3\n"
                "STATE_BONDS_AFTER_UNLOAD nb=3.0\n"
                "STATE_BONDS_END_PEEL nb=3\n"
            )
            aud_ok = s6b.analyze_bond_stages(bdir, s6b.parse_bond_engine_markers(ok_txt))
            self.assertTrue(all(aud_ok["stages"][s]["dump_matches_lammps"] is True for s in s6b.STAGE_ORDER))
            self.assertEqual(s6b.derive_vgcf_bond_stats_from_audit(aud_ok)["nbonds_broken_comp"], 1)

            for bad_line in (
                "STATE_BONDS_AFTER_UNLOAD nb=3.49\n",
                "STATE_BONDS_AFTER_UNLOAD nb=nan\n",
                "STATE_BONDS_AFTER_UNLOAD nb=inf\n",
                "STATE_BONDS_AFTER_UNLOAD nb=-1\n",
                "STATE_BONDS_AFTER_UNLOAD nb=2\nSTATE_BONDS_AFTER_UNLOAD nb=3\n",
            ):
                m_txt = (
                    "STATE_BONDS_INIT nb=4\nSTATE_BONDS_AFTER_FORM nb=3\n"
                    "STATE_BONDS_AFTER_OPER nb=3\n" + bad_line + "STATE_BONDS_END_PEEL nb=3\n"
                )
                aud_b = s6b.analyze_bond_stages(bdir, s6b.parse_bond_engine_markers(m_txt))
                st_u = aud_b["stages"]["after_unload"]
                self.assertEqual(st_u["verification_scope"], "unverified_invalid_engine_marker", bad_line)
                self.assertIs(st_u["engine_marker_valid"], False)
                self.assertIsNone(st_u["dump_matches_lammps"])
                self.assertIsNone(aud_b["transitions"]["after_oper_to_after_unload"]["broken_total"])
                self.assertIsNone(s6b.derive_vgcf_bond_stats_from_audit(aud_b)["nbonds_broken_comp"])

    def test_r3f_w01_header_box_strict_and_3e_w02_decimal_sameline_markers(self) -> None:
        """Round 3F R2-6B03 (3F-W01) & 3E-W02: exact header tokens, exact box-bounds width/finiteness, exact Decimal markers & same-line nb conflict across BOTH fresh & reuse."""
        import json
        from unittest import mock
        import carbon_peel_stage6b_fcr_sweep_run as s6b

        def _valid_dump(rows: list[tuple[int, int, int]], *, box_hdr: str = "ITEM: BOX BOUNDS pp pp ff", box_lines: str = "0 2\n0 2\n0 4\n") -> str:
            hdr = (
                f"ITEM: TIMESTEP\n0\nITEM: NUMBER OF ENTRIES\n{len(rows)}\n"
                f"{box_hdr}\n{box_lines}"
                "ITEM: ENTRIES index c_bprop[1] c_bprop[2] c_bprop[3]\n"
            )
            body = "".join(f"{i} {bt} {a1} {a2}\n" for i, (bt, a1, a2) in enumerate(rows, 1))
            return hdr + body

        r_init = [(1, 1, 2), (1, 2, 3), (2, 1, 10), (2, 2, 11)]
        r_post = [(1, 1, 2), (1, 2, 3), (2, 1, 10)]
        spec = s6b.build_stage6b_specs()[1]
        fake_s5_res = {
            "case_id": spec["case_id"], "sigma_max_MPa": 0.2,
            "G_dem_J_m2": 0.008, "G_dem_grip_J_m2": 0.008,
            "break_location": "intralayer_AgC", "truncated": False,
        }

        with tempfile.TemporaryDirectory(prefix="r3f_w_") as td:
            tp = Path(td)

            # 1) Positive triclinic box bounds (3 finite cols with lo <= hi) accepted; invalid box headers/widths/nonfinite/inverted rejected!
            p_tri = tp / "tri_ok.dump"
            p_tri.write_text(_valid_dump(r_post, box_hdr="ITEM: BOX BOUNDS xy xz yz pp pp ff", box_lines="0 2 0.1\n0 2 0.0\n0 4 -0.1\n"), encoding="utf-8")
            self.assertTrue(s6b.try_parse_bond_dump(p_tri)[1])

            for bad_name, bad_txt in (
                ("box_hdr_wrong", _valid_dump([], box_hdr="ITEM: BOX BOUNDS_WRONG pp pp ff")),
                ("box_hdr_extra", _valid_dump([], box_hdr="ITEM: BOX BOUNDS pp pp ff extra")),
                ("box_tri_nan", _valid_dump([], box_hdr="ITEM: BOX BOUNDS xy xz yz pp pp ff", box_lines="0 2 nan\n0 2 0\n0 4 0\n")),
                ("box_inverted", _valid_dump([], box_lines="0 2\n5 2\n0 4\n")),
                ("ts_extra_tok", _valid_dump([]).replace("ITEM: TIMESTEP\n0\n", "ITEM: TIMESTEP\n0 1 1 1 2\n", 1)),
                ("ne_extra_tok", _valid_dump([]).replace("ITEM: NUMBER OF ENTRIES\n0\n", "ITEM: NUMBER OF ENTRIES\n0 1 1 1 2\n", 1)),
            ):
                p_bad = tp / f"{bad_name}.dump"
                p_bad.write_text(bad_txt, encoding="utf-8")
                self.assertFalse(s6b.try_parse_bond_dump(p_bad)[1], f"Unexpectedly accepted {bad_name}")

            # 2) 3F-W01 fresh + reuse parity: valid 0-bond -> broken_comp=4; ENTRIES_WRONG & extra-box-tokens -> None in BOTH fresh & reuse!
            valid_zero_txt = _valid_dump([])
            entries_wrong_txt = valid_zero_txt.replace("ITEM: ENTRIES ", "ITEM: ENTRIES_WRONG ", 1)
            box_appended_txt = valid_zero_txt.replace("0 4\nITEM: ENTRIES", "0 4 1 1 1 2\nITEM: ENTRIES", 1)

            for case_lbl, unload_txt, exp_valid, exp_broken in (
                ("valid_zero", valid_zero_txt, True, 4),
                ("entries_wrong", entries_wrong_txt, False, None),
                ("box_appended", box_appended_txt, False, None),
            ):
                out_dir = tp / f"case_{case_lbl}"
                out_dir.mkdir(parents=True)

                def _fake_lmp(cmd, cwd, capture_output, text, _u=unload_txt):
                    td_p = Path(cwd)
                    (td_p / "bonds_init.dump").write_text(_valid_dump(r_init), encoding="utf-8")
                    (td_p / "bonds_after_form.dump").write_text(_valid_dump(r_post), encoding="utf-8")
                    (td_p / "bonds_after_oper.dump").write_text(_valid_dump(r_post), encoding="utf-8")
                    (td_p / "bonds_after_unload.dump").write_text(_u, encoding="utf-8")
                    (td_p / "bonds_end_peel.dump").write_text(_valid_dump(r_post), encoding="utf-8")
                    (td_p / "pairs_peak_comp.dump").write_text("", encoding="utf-8")
                    (td_p / "pairs_step0.dump").write_text("", encoding="utf-8")
                    stdout = (
                        "STATE_BONDS_INIT nb=4\n"
                        "STATE_BONDS_AFTER_FORM nb=3\n"
                        "STATE_BONDS_AFTER_OPER nb=3\n"
                        "STATE_BONDS_AFTER_UNLOAD nb=0\n"
                        "STATE_BONDS_END_PEEL nb=3\n"
                    )
                    return mock.Mock(returncode=0, stdout=stdout, stderr="")

                with mock.patch.object(s6b.subprocess, "run", side_effect=_fake_lmp), \
                     mock.patch.object(s6b, "compute_exact_contact_metrics", return_value={}), \
                     mock.patch.object(s6b.s5, "postprocess_stage5", return_value=dict(fake_s5_res)):
                    fresh_res = s6b.run_one_case(spec, "lmp_fake", out_dir, smoke_mode=False)
                reused_res = s6b.run_one_case(spec, "lmp_fake", out_dir, smoke_mode=False)

                for path_lbl, res in (("fresh", fresh_res), ("reuse", reused_res)):
                    st_u = res["bond_stage_type_audit"]["stages"]["after_unload"]
                    self.assertIs(st_u["dump_parse_ok"], exp_valid, f"{case_lbl}/{path_lbl}")
                    self.assertEqual(res["vgcf_bond_stats"]["nbonds_broken_comp"], exp_broken, f"{case_lbl}/{path_lbl}")
                    if not exp_valid:
                        self.assertIsNone(res["vgcf_bond_stats"]["nbonds_vgcf_post_comp"])
                        self.assertIsNone(res["vgcf_bond_stats"]["nbonds_broken_peel"])
                        self.assertIsNone(res["bond_stage_type_audit"]["transitions"]["after_oper_to_after_unload"]["broken_total"])
                        self.assertIsNone(res["bond_stage_type_audit"]["transitions"]["after_unload_to_end_peel"]["broken_total"])

            # 3) 3E-W02: Exact Decimal precision (108.000000000000001, -1e-400, 1e-400, -0.0) & same-line nb=3 nb=2 / nb=2 nb=3!
            self.assertEqual(s6b._parse_strict_nonneg_int_value("108"), (108, True, "ok"))
            self.assertEqual(s6b._parse_strict_nonneg_int_value("108.0"), (108, True, "ok"))
            self.assertEqual(s6b._parse_strict_nonneg_int_value("0.000"), (0, True, "ok"))
            for raw_bad, exp_rsn in (
                ("108.000000000000001", "non_integer_engine_marker"),
                ("3.00000000000000001", "non_integer_engine_marker"),
                ("1e-400", "non_integer_engine_marker"),
                ("-1e-400", "negative_engine_marker"),
                ("-0.0", "negative_engine_marker"),
                ("-0", "negative_engine_marker"),
            ):
                val, ok, rsn = s6b._parse_strict_nonneg_int_value(raw_bad)
                self.assertIsNone(val, raw_bad)
                self.assertFalse(ok, raw_bad)
                self.assertEqual(rsn, exp_rsn, raw_bad)

            bdir = tp / "markers_3f"
            bdir.mkdir()
            (bdir / "bonds_init.dump").write_text(_valid_dump(r_init), encoding="utf-8")
            for st in s6b.STAGE_ORDER[1:]:
                (bdir / f"bonds_{st}.dump").write_text(_valid_dump(r_post), encoding="utf-8")

            for bad_unload_line in (
                "STATE_BONDS_AFTER_UNLOAD nb=3.0000000000000001\n",
                "STATE_BONDS_AFTER_UNLOAD nb=3 nb=2\n",
                "STATE_BONDS_AFTER_UNLOAD nb=2 nb=3\n",
            ):
                m_txt = (
                    "STATE_BONDS_INIT nb=4\nSTATE_BONDS_AFTER_FORM nb=3\n"
                    "STATE_BONDS_AFTER_OPER nb=3\n" + bad_unload_line + "STATE_BONDS_END_PEEL nb=3\n"
                )
                aud = s6b.analyze_bond_stages(bdir, s6b.parse_bond_engine_markers(m_txt))
                st_u = aud["stages"]["after_unload"]
                self.assertEqual(st_u["verification_scope"], "unverified_invalid_engine_marker", bad_unload_line)
                self.assertIs(st_u["engine_marker_valid"], False)
                self.assertIsNone(aud["transitions"]["after_oper_to_after_unload"]["broken_total"])
                self.assertIsNone(s6b.derive_vgcf_bond_stats_from_audit(aud)["nbonds_broken_comp"])

            # Zero-bond dump with nb=-1e-400 MUST ALSO yield None (not broken=4!)
            (bdir / "bonds_after_unload.dump").write_text(_valid_dump([]), encoding="utf-8")
            m_negz = (
                "STATE_BONDS_INIT nb=4\nSTATE_BONDS_AFTER_FORM nb=3\n"
                "STATE_BONDS_AFTER_OPER nb=3\nSTATE_BONDS_AFTER_UNLOAD nb=-1e-400\nSTATE_BONDS_END_PEEL nb=3\n"
            )
            aud_nz = s6b.analyze_bond_stages(bdir, s6b.parse_bond_engine_markers(m_negz))
            self.assertEqual(aud_nz["stages"]["after_unload"]["verification_scope"], "unverified_invalid_engine_marker")
            self.assertIsNone(s6b.derive_vgcf_bond_stats_from_audit(aud_nz)["nbonds_broken_comp"])


if __name__ == "__main__":
    unittest.main()
