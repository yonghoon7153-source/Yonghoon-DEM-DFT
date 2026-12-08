#!/usr/bin/env python3
"""Tests for the W_ad binder-strength screen option B (registration draft 12-08, results 0).

Registration: docs/reviews/wad_binder_screen_optionB_prereg_20261208.md

Written BEFORE the implementation (tests first).  Groups:
  G   bit identity — every deck the existing Stage 2 / Stage 5 code paths write keeps its 12-08 sha256
      (captured by scripts/wad_binder_deck_golden.py on base 93ad7bf15, before the change)
  A   per-bridge-type multipliers in carbon_peel_stage2_run.pair_coeff_block_custom
  B   carbon_peel_stage5_p1_closure_run.build_bonded_pull_deck opt-in keys (step_mult · eq_cycles · diag)
      and the bond_eq_diag helper (same numbers as the old inline code)
  C   dt rule with the shear lever-arm damping term (agy WADB-P3-02 numbers reproduced)
  D   break records: stale / duplicate rows · compression / tension / unresolved · skeleton forces · heights
  E   registered decision labels and the screen summary
  F   pre-stability test (PST) verdict · two-sphere classifier check deck + verdict
  H   runner keeps raw outputs · readout end-to-end on a synthetic run directory
  I   constants tied to their sources (Stage 6 B input thresholds · Stage 5 pairing counts)

No LAMMPS is needed (decks are text · LAMMPS output is synthetic).
"""
from __future__ import annotations

import json
import math
import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
REPO = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

import carbon_peel_stage1_run as s1  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage5_p1_closure_run as s5  # noqa: E402
import wad_binder_deck_golden as golden  # noqa: E402

try:  # the option B module does not exist before the change — feature tests then fail one by one
    import wad_binder_screen_optB as wbs  # noqa: E402
except ImportError:  # pragma: no cover - exercised only before the implementation
    wbs = None

PTBL = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)

# Printed by scripts/wad_binder_deck_golden.py on base 93ad7bf15 (12-08, before the option B change).
GOLDEN_DECK_SHA256 = {
    "s2.pair_coeff_block_custom[0.1]": "8c7203b7d0f99ac9cb7354c29023be296f440800c458db3583920b026555b4ae",
    "s2.pair_coeff_block_custom[1.0]": "1c194bfea7c1bc73e767fd1e36ff26f770a9b223464c9d676003651f55652b34",
    "s2.pair_coeff_block_custom[10.0]": "e3bcbdee6f728db82c821b6de2bbe6d29dbda6704ab85ce19dd60d9dab9803d8",
    "s2.pair_coeff_block_custom[None]": "184369e821684564e644ffa3b05e1f78d27f6afd73e5c7bed38ab693cccb9488",
    "s2.prepare_eq_zero_for_bonds[mold_s101]": "3584cb6efde6c38fe5143330808180032abc17f66f39ee9f89e14ad7b21c1e29",
    "s2.prepare_eq_zero_for_bonds[pouch_s101]": "a3fa65a175b8861c6e97df39364f435bd5a94cee174680d1985ab39a91bfe36f",
    "s2.run_block2a_case[S2_Esoft_pouch1_B_s101]": "7520b052411036438a00286af61ee4bc623b952fa6c1099f120869c247bda2ea",
    "s2.run_block2a_case[S2_W370_mold20_B_s101]": "316d9cc87063b007706d6454c9a664687dd00c49fe8464cf054bf1bad7569afc",
    "s2.run_block2a_case[S2_W370_pouch1_B_s101]": "68079be6612834e04048d3f736f29416a5c4e6783b7fbfdcf0faeafd06587e0f",
    "s2.run_block2a_case[S2_W3body_pouch1_B_s101]": "e07aa5aefb0ec9e1e994cd4ad842f7fbd21bf1baadaf8ee314b079cad1c36848",
    "s2.run_block2a_case[S2_modeA_mold20_s101]": "aad16214957eaf3ec00554d1b97b39f5e4b771dfc30748ff0a97510e06feb7c7",
    "s2.run_block2a_case[S2_modeA_pouch1_s101]": "a21fa94e03929725a3afa4084c43cbe02f7e52f04b50290146bae1e11dd28fac",
    "s2.run_block2a_case[S2_pouch2_B_s101]": "de1fa9502b4650b94091b5e10e740e0757ac7aed59589119d4ec48396322aacf",
    "s2.run_block2b_case[S2_bind0p1x_pouch1_B_s101]": "002463c1426bff7af08ada7997f7b5adf2587f8f2118fb3de2f148f70c19e557",
    "s2.run_block2b_case[S2_bind10x_mold20_B_s101]": "71a9619e79e9ea94663e20abfde370b5318356fa71253b320ac236d8981ca59f",
    "s2.run_block2b_case[S2_bind10x_pouch1_B_s101]": "71a9619e79e9ea94663e20abfde370b5318356fa71253b320ac236d8981ca59f",
    "s2.run_block2b_case[S2_bind1x_mold20_B_s101]": "84da06653300bc362c69b7160680cdef504bc7594ef01f32989b1159ad10c3fc",
    "s2.run_block2b_case[S2_bind1x_pouch1_B_s101]": "84da06653300bc362c69b7160680cdef504bc7594ef01f32989b1159ad10c3fc",
    "s5.build_bonded_pull_deck[S5_bind0p1x_pouch1_B_s101]": "2403211ddf94647a06520ea5572f5c5ba73ba5124a030e8871159cf28484adc9",
    "s5.build_bonded_pull_deck[S5_bind10x_mold20_B_s101]": "9a430308ffc59e999af408797382046a46235b623cf151d36388e3506a2138c1",
    "s5.build_bonded_pull_deck[S5_bind10x_pouch1_B_s101]": "5a3b8c1e4c6e38f527fd81a17f2499f4c06b7eb67252e5e83099628ba7839408",
    "s5.build_bonded_pull_deck[S5_bind1x_mold20_B_s101]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.build_bonded_pull_deck[S5_bind1x_mold20_B_s202]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.build_bonded_pull_deck[S5_bind1x_mold20_B_s303]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.build_bonded_pull_deck[S5_bind1x_pouch1_B_s101]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.build_bonded_pull_deck[S5_bind1x_pouch1_B_s101_vhalf]": "99e10ea3798605326759e769aa6e7ebe95447ea0a554cd6f04dfe03484ab01ee",
    "s5.build_bonded_pull_deck[S5_bind1x_pouch1_B_s202]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.build_bonded_pull_deck[S5_bind1x_pouch1_B_s303]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.build_bonded_pull_deck_eq_only[S5_bind0p1x_pouch1_B_s101]": "f35dcaab2f7fef94f886367fceb9b4faffc8985176457c1f93b5e1ab32a05320",
    "s5.build_bonded_pull_deck_eq_only[S5_bind10x_mold20_B_s101]": "476befd2c10c485ff126748d277b538fba0b11382214edf275221af239f8b588",
    "s5.build_bonded_pull_deck_eq_only[S5_bind10x_pouch1_B_s101]": "476befd2c10c485ff126748d277b538fba0b11382214edf275221af239f8b588",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_mold20_B_s101]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_mold20_B_s202]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_mold20_B_s303]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_pouch1_B_s101]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_pouch1_B_s101_vhalf]": "eed57cbda75413baf3685444bbf83e31bc76dabc7990ee4693c89b40ba7880f4",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_pouch1_B_s202]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_bonded_pull_deck_eq_only[S5_bind1x_pouch1_B_s303]": "d71aa3b190ddd80c26ae36390ef12b890e51add9b275d51a47c66b02b21064ac",
    "s5.build_none_ext_deck[S5_modeA_mold20_s101_ext1p2]": "a708e43092c83afd7102eee48d67e223947167bbd9d87b711dea1cffc985c66b",
    "s5.build_none_ext_deck[S5_mold20_B_s101_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
    "s5.build_none_ext_deck[S5_mold20_B_s202_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
    "s5.build_none_ext_deck[S5_mold20_B_s303_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
    "s5.run_stage5_bonded_case[S5_bind0p1x_pouch1_B_s101]": "2403211ddf94647a06520ea5572f5c5ba73ba5124a030e8871159cf28484adc9",
    "s5.run_stage5_bonded_case[S5_bind10x_mold20_B_s101]": "9a430308ffc59e999af408797382046a46235b623cf151d36388e3506a2138c1",
    "s5.run_stage5_bonded_case[S5_bind10x_pouch1_B_s101]": "5a3b8c1e4c6e38f527fd81a17f2499f4c06b7eb67252e5e83099628ba7839408",
    "s5.run_stage5_bonded_case[S5_bind1x_mold20_B_s101]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.run_stage5_bonded_case[S5_bind1x_mold20_B_s202]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.run_stage5_bonded_case[S5_bind1x_mold20_B_s303]": "2979cd83aca87157a848842e95dc4bae8c8ed91088d35eceffe906d2e176cd0e",
    "s5.run_stage5_bonded_case[S5_bind1x_pouch1_B_s101]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.run_stage5_bonded_case[S5_bind1x_pouch1_B_s101_vhalf]": "99e10ea3798605326759e769aa6e7ebe95447ea0a554cd6f04dfe03484ab01ee",
    "s5.run_stage5_bonded_case[S5_bind1x_pouch1_B_s202]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.run_stage5_bonded_case[S5_bind1x_pouch1_B_s303]": "695f90e6d0133129737704b7e6b295a6cdad7a045c603da667d2db6570474fbb",
    "s5.run_stage5_none_ext_case[S5_modeA_mold20_s101_ext1p2]": "a708e43092c83afd7102eee48d67e223947167bbd9d87b711dea1cffc985c66b",
    "s5.run_stage5_none_ext_case[S5_mold20_B_s101_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
    "s5.run_stage5_none_ext_case[S5_mold20_B_s202_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
    "s5.run_stage5_none_ext_case[S5_mold20_B_s303_ext1p2]": "4cb8a0cc0eb6e4973a5520b93a3a0fb7e7a5cfde51b99c45551d956221f216ba",
}
GOLDEN_COMBINED = "d0d3a68e989f32db60a05a0378a97077d9f9393735ef56b254d5e807611eee11"


def _need_wbs(tc: unittest.TestCase) -> None:
    if wbs is None:
        tc.fail("scripts/wad_binder_screen_optB.py is missing (option B not implemented)")


def _lines(text: str, prefix: str) -> list[str]:
    return [ln for ln in text.splitlines() if ln.startswith(prefix)]


def _write_local_dump(path: Path, snapshots: list[tuple[int, list[str], list[list[Any]]]]) -> None:
    """LAMMPS 'dump local' text: one block per (step, column names, rows)."""
    out: list[str] = []
    for step, cols, rows in snapshots:
        out += ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ENTRIES", str(len(rows)),
                "ITEM: BOX BOUNDS pp pp ff", "0 2", "0 2", "-0.25 4", "ITEM: ENTRIES " + " ".join(cols)]
        for r in rows:
            out.append(" ".join(str(v) for v in r))
    path.write_text("\n".join(out) + "\n", encoding="utf-8")


BRK_COLS = ["index"] + [f"f_brkbond[{k}]" for k in range(1, 7)]
BOND_COLS = ["index", "c_bprop_d[1]", "c_bprop_d[2]", "c_bprop_d[3]", "c_bloc_d[1]", "c_bloc_d[2]"]
SKEL_COLS = ["index", "c_bprop_sk[1]", "c_bprop_sk[2]", "c_bprop_sk[3]"] + [f"c_bloc_sk[{k}]" for k in range(1, 9)]


def _uniform_spec(case_id: str, scale: float, branch: str = "mold") -> dict[str, Any]:
    return {
        "case_id": case_id, "supersedes": "none", "pressure_branch": branch,
        "P_form_MPa": 150.0, "P_oper_MPa": 20.0, "mode": "B", "binder": "bonds",
        "binder_scale": scale, "seed": 101, "velocity_mps": 0.10, "max_disp_um": 1.20,
        "limits_note": "test", "W_scenario": "x", "W_CC_Jm2": 0.332, "W_AgC_Jm2": 0.493,
        "W_label": "x", "E_CB_GPa": 5.0, "E_CNF_GPa": 20.0,
    }


BED101 = s1.build_stage1_bed(seed=101, include_agc=True)
DIAG_BASE = {"brk_every": 2000, "bond_every": 2000, "skel_every": 1000, "thermo_every": 1000}


# --------------------------------------------------------------------------------------------- G
class G_BitIdentity(unittest.TestCase):
    def test_G1_existing_decks_unchanged(self) -> None:
        hashes = golden.deck_hashes()
        self.assertEqual(set(hashes), set(GOLDEN_DECK_SHA256), "captured deck set changed")
        diff = sorted(k for k in hashes if hashes[k] != GOLDEN_DECK_SHA256[k])
        self.assertEqual(diff, [], f"decks changed: {diff}")
        self.assertEqual(golden.combined_hash(hashes), GOLDEN_COMBINED)
        self.assertEqual(len(hashes), 56)


# --------------------------------------------------------------------------------------------- A
class A_PerTypeMultipliers(unittest.TestCase):
    def test_A1_t4_only_scaled(self) -> None:
        txt = s2.pair_coeff_block_custom(PTBL, 1.0, binder_scale_t3=1.0, binder_scale_t4=3.0)
        one = s2.pair_coeff_block_custom(PTBL, 1.0)
        three = s2.pair_coeff_block_custom(PTBL, 3.0)
        self.assertEqual(_lines(txt, "bond_coeff 3 "), _lines(one, "bond_coeff 3 "))
        self.assertEqual(_lines(txt, "bond_coeff 4 "), _lines(three, "bond_coeff 4 "))
        for p in ("bond_coeff 1 ", "bond_coeff 2 ", "bond_style ", "pair_coeff ", "pair_style "):
            self.assertEqual(_lines(txt, p), _lines(one, p), p)
        t4 = _lines(txt, "bond_coeff 4 ")[0].split()[2:]
        self.assertEqual(len(t4), 12)
        self.assertAlmostEqual(float(t4[0]), 3941.0 * 3.0, places=3)      # k_r
        self.assertAlmostEqual(float(t4[4]), 19.70 * 3.0, places=4)       # f_rc
        self.assertAlmostEqual(float(t4[10]), 0.02 * math.sqrt(3.0), places=8)  # rolling damping x sqrt(s)

    def test_A2_equal_scales_equal_uniform_text(self) -> None:
        for sc in (0.1, 1.0, 3.0, 10.0, 30.0):
            self.assertEqual(
                s2.pair_coeff_block_custom(PTBL, sc, binder_scale_t3=sc, binder_scale_t4=sc),
                s2.pair_coeff_block_custom(PTBL, sc), sc)

    def test_A3_rejects_bad_inputs(self) -> None:
        with self.assertRaises(ValueError):
            s2.pair_coeff_block_custom(PTBL, None, binder_scale_t4=3.0)
        with self.assertRaises(ValueError):
            s2.pair_coeff_block_custom(PTBL, None, bond_style_suffix="store/local brkbond 2000 id1")
        for bad in (0.0, -1.0, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                s2.pair_coeff_block_custom(PTBL, 1.0, binder_scale_t4=bad)
        for bad in ("store/local x 10 id1\nrun 0", "smooth yes", "frame particle"):
            with self.assertRaises(ValueError):
                s2.pair_coeff_block_custom(PTBL, 1.0, bond_style_suffix=bad)

    def test_A4_store_local_suffix_on_bond_style_line_only(self) -> None:
        sfx = "store/local brkbond 6000 id1 id2 time x y z"
        txt = s2.pair_coeff_block_custom(PTBL, 1.0, binder_scale_t4=3.0, bond_style_suffix=sfx)
        style = _lines(txt, "bond_style ")
        self.assertEqual(style, ["bond_style bpm/rotational overlay/pair yes smooth no break yes " + sfx])
        self.assertNotIn("frame", style[0])  # frame stays the LAMMPS default (average), as in Stage 2-5
        base = s2.pair_coeff_block_custom(PTBL, 1.0, binder_scale_t4=3.0)
        self.assertEqual(txt.replace(" " + sfx, ""), base)

    def test_A5_one_x_constants(self) -> None:
        c3, c4 = s2.BINDER_BOND_COEFF_1X[3], s2.BINDER_BOND_COEFF_1X[4]
        self.assertEqual(len(c3), 12)
        self.assertEqual(len(c4), 12)
        self.assertAlmostEqual(c3[4] / c3[0], 0.040, places=4)  # u_break SBR-like 40 nm
        self.assertAlmostEqual(c4[4] / c4[0], 0.005, places=5)  # u_break PVDF-like 5 nm
        self.assertEqual(c4[10], c4[11])  # rolling = twisting damping
        self.assertEqual(sorted(s2.SKELETON_BOND_COEFF_BINDER), [1, 2])


# --------------------------------------------------------------------------------------------- B
class B_DeckOptIn(unittest.TestCase):
    def _optB(self, s4: float, m: int, **extra: Any) -> dict[str, Any]:
        sp = _uniform_spec("WBSB_test", 1.0)
        sp.update({"binder_scale_t3": 1.0, "binder_scale_t4": s4, "step_mult": m})
        sp.update(extra)
        return sp

    def test_B1_per_type_needs_explicit_step_mult(self) -> None:
        sp = _uniform_spec("x", 1.0)
        sp["binder_scale_t4"] = 3.0
        with self.assertRaises(ValueError):
            s5.build_bonded_pull_deck(sp, BED101, PTBL)
        for bad in (0, -2, 2.5, "3"):
            sp2 = self._optB(3.0, 3)
            sp2["step_mult"] = bad
            with self.assertRaises(ValueError):
                s5.build_bonded_pull_deck(sp2, BED101, PTBL)

    def test_B2_step_mult_and_scales_in_deck(self) -> None:
        dk = s5.build_bonded_pull_deck(self._optB(30.0, 9), BED101, PTBL)
        self.assertIn("timestep 5.55555556e-07", dk)
        self.assertIn("  run 180000", dk)                      # pull chunk 20000 x 9
        self.assertIn("fix ftrace all print 1800 ", dk)        # trace every 200 x 9
        self.assertIn("dump dpair all local 18000 pairs.dump", dk)
        self.assertIn("  run 315000", dk)                      # damped eq 35000 x 9
        self.assertIn("  run 225000", dk)                      # free eq 25000 x 9
        one = s2.pair_coeff_block_custom(PTBL, 1.0)
        thirty = s2.pair_coeff_block_custom(PTBL, 30.0)
        self.assertEqual(_lines(dk, "bond_coeff 3 "), _lines(one, "bond_coeff 3 "))
        self.assertEqual(_lines(dk, "bond_coeff 4 "), _lines(thirty, "bond_coeff 4 "))
        self.assertIn("variable c loop 120", dk)               # 1.20 um / (0.10 um/us x 0.1 us chunk)

    def test_B3_eq_cycles(self) -> None:
        dk = s5.build_bonded_pull_deck(self._optB(3.0, 3, eq_cycles=1), BED101, PTBL, eq_only=True)
        self.assertIn("variable eq_cyc loop 1", dk)
        self.assertNotIn("label pull_loop", dk)
        for bad in (0, 4, 1.5):
            with self.assertRaises(ValueError):
                s5.build_bonded_pull_deck(self._optB(3.0, 3, eq_cycles=bad), BED101, PTBL)

    def test_B4_diag_blocks_placement(self) -> None:
        m = 3
        dk = s5.build_bonded_pull_deck(self._optB(3.0, m, diag=dict(DIAG_BASE)), BED101, PTBL)
        L = dk.splitlines()

        def idx(pred: Any) -> int:
            return next(i for i, ln in enumerate(L) if pred(ln))

        style = _lines(dk, "bond_style ")[0]
        self.assertTrue(style.endswith(f"store/local brkbond {2000 * m} id1 id2 time x y z"), style)
        i_comp = idx(lambda s: s.startswith("compute bloc_d all bond/local dist b1"))
        i_sk = idx(lambda s: s.startswith("compute bloc_sk cnf_grp bond/local dist b1 dx dy dz b5 b6 b7"))
        i_thermo = idx(lambda s: s.startswith("thermo "))
        i_run0 = idx(lambda s: s == "run 0")
        i_nbpre = idx(lambda s: s.startswith("variable nb_pre_eq"))
        i_eqdump = idx(lambda s: s.startswith("dump dbrk_eq all local "))
        i_eqdone = idx(lambda s: s == "label eq_done")
        i_undump = idx(lambda s: s == "undump dbrk_eq")
        i_reset = idx(lambda s: s == "reset_timestep 0")
        i_pulldump = idx(lambda s: s.startswith("dump dbrk_pull all local "))
        self.assertLess(i_comp, i_thermo)
        self.assertLess(i_sk, i_thermo)
        self.assertLess(i_thermo, i_run0)
        self.assertLess(i_nbpre, i_eqdump)
        self.assertEqual(i_undump, i_eqdone + 1)              # undump before any later 'run 0'
        self.assertLess(i_undump, i_reset)
        self.assertLess(i_reset, i_pulldump)
        self.assertEqual(L[i_thermo], f"thermo {1000 * m}")
        self.assertIn("thermo_style custom step ke c_erot_d c_wmax_d c_vmax_d pe ebond v_nb_live", dk)
        self.assertIn("thermo_style custom step v_disp_grip v_F_top v_nb_live ke c_erot_d c_wmax_d c_vmax_d", dk)
        self.assertIn(f"dump dbrk_eq all local {2000 * m} breaks_eq.dump index "
                      + " ".join(f"f_brkbond[{k}]" for k in range(1, 7)), dk)
        self.assertIn(f"dump dbond_pull all local {2000 * m} bonds_pull.dump index c_bprop_d[1] c_bprop_d[2] "
                      "c_bprop_d[3] c_bloc_d[1] c_bloc_d[2]", dk)
        self.assertIn(f"dump dskel_pull all local {1000 * m} skel_pull.dump index", dk)
        for ph in ("eq", "pull"):
            for d in ("dbrk", "dbond", "dskel"):
                self.assertIn(f"dump_modify {d}_{ph} format float %.12g", dk)
        eq_only = s5.build_bonded_pull_deck(self._optB(3.0, m, diag=dict(DIAG_BASE)), BED101, PTBL, eq_only=True)
        self.assertIn("dump dbrk_eq all local", eq_only)
        self.assertIn("undump dskel_eq", eq_only)
        self.assertNotIn("_pull all local", eq_only)

    def test_B5_diag_cadence_validation(self) -> None:
        for key, bad in (("brk_every", 3000), ("bond_every", 7000), ("skel_every", 0), ("thermo_every", -5)):
            dg = dict(DIAG_BASE)
            dg[key] = bad
            with self.assertRaises(ValueError):
                s5.build_bonded_pull_deck(self._optB(3.0, 3, diag=dg), BED101, PTBL)
        dg = dict(DIAG_BASE)
        dg["extra"] = 1
        with self.assertRaises(ValueError):
            s5.build_bonded_pull_deck(self._optB(3.0, 3, diag=dg), BED101, PTBL)

    def test_B6_bond_eq_diag_equals_old_inline(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            pe_path = Path(td) / "pairs_eq.dump"
            _write_local_dump(pe_path, [(0, ["index", "c_ploc_eq[1]", "c_ploc_eq[2]", "c_ploc_eq[3]", "c_ploc_eq[4]",
                                              "c_pdat_eq[1]", "c_pdat_eq[2]"],
                                         [[1, 5, 9, 2, 2, 0.1395, 3.0], [2, 6, 7, 2, 3, 0.0995, -1.0]])])
            for stdout in (
                "x\nSTATE_BOND_EQ nb_pre=7341 nb_post=7340 ke=2e-9 pe=1.5 ebond=0.25 sig_start=0.0012 z_agc_top=2.8 z_cnf_top=1.45\n",
                "STATE_BOND_EQ nb_pre=10 nb_post=10 ke=0 pe=0 ebond=0 sig_start=-0.05 z_agc_top=1 z_cnf_top=1\n",
                "no state line\n",
            ):
                got_diag, got_state = s5.bond_eq_diag(stdout, pe_path, PTBL)
                ref_state: dict[str, float] = {}
                for ln in stdout.splitlines():
                    if ln.startswith("STATE_BOND_EQ "):
                        for tok in ln.split()[1:]:
                            if "=" in tok:
                                k, v = tok.split("=", 1)
                                ref_state[k] = float(v)
                pe_contact = s5.estimate_contact_pe_micro(pe_path, PTBL)
                ebond = ref_state.get("ebond", 0.0)
                pe_tot = max(ebond + pe_contact, 1e-18)
                ke_eq = ref_state.get("ke", 0.0)
                nb_pre = int(round(ref_state.get("nb_pre", 0.0)))
                nb_post = int(round(ref_state.get("nb_post", 0.0)))
                ref = {
                    "nbonds_pre_eq": nb_pre, "nbonds_post_eq": nb_post,
                    "nbonds_broken_during_eq": max(0, nb_pre - nb_post), "ke_post_eq": ke_eq,
                    "ebond_post_eq": ebond, "pe_contact_est_post_eq": round(pe_contact, 6),
                    "ke_over_pe_total": ke_eq / pe_tot,
                    "ke_over_ebond": (ke_eq / ebond) if ebond > 1e-18 else None,
                    "sigma_start_eq_MPa": round(ref_state.get("sig_start", 0.0), 6),
                    "pass_sigma_start_lt_0p03": abs(ref_state.get("sig_start", 999.0)) < 0.03,
                    "pass_ke_over_pe_le_1e4": (ke_eq / pe_tot) <= 1.0e-4,
                }
                self.assertEqual(got_diag, ref)
                self.assertEqual(got_state, ref_state)


# --------------------------------------------------------------------------------------------- C
class C_DtRule(unittest.TestCase):
    def test_C1_known_answers_agy_B4(self) -> None:
        _need_wbs(self)
        f = wbs.ag_rot_damping_bound_us
        self.assertEqual(f"{f(8, 1.0, lever=True):.2e}", "5.00e-06")
        self.assertEqual(f"{f(10, 3.0, lever=True):.2e}", "2.31e-06")
        self.assertEqual(f"{f(4, 1.0, lever=False):.2e}", "1.07e-05")
        self.assertEqual(f"{f(8, 1.0, lever=False):.2e}", "5.34e-06")
        self.assertEqual(f"{f(10, 30.0, lever=True):.2e}", "7.30e-07")

    def _small(self) -> tuple[dict[int, int], list[tuple[int, int, int]]]:
        types = {1: 1, 2: 1, 3: 2, 4: 3, 5: 3, 6: 2}
        bonds = [(1, 1, 2), (3, 2, 3), (4, 3, 4), (4, 4, 5), (4, 4, 6), (4, 5, 6)]
        return types, bonds

    def test_C2_rule_on_small_bed(self) -> None:
        _need_wbs(self)
        types, bonds = self._small()
        r = wbs.dt_rule(types, bonds, {3: 1.0, 4: 30.0}, exclude_ids={1})
        self.assertEqual(r["argmin_atom"], 4)
        self.assertEqual(r["argmin_type"], 3)
        self.assertEqual(r["argmin_n_bonds"], 3)
        R, rho = s1.RADII_BY_TYPE[3], s1.RHO_BY_TYPE[3]
        m_ag = (4.0 / 3.0) * math.pi * R ** 3 * rho
        I_ag = 0.4 * m_ag * R ** 2
        c = 3 * math.sqrt(30.0) * (0.02 + R ** 2 * 1.5)
        k = 3 * 30.0 * (1.5 + R ** 2 * 1458.0)
        a, b = c / I_ag, k / I_ag
        self.assertAlmostEqual(r["bound_damping_only_us"] / (2.0 / a), 1.0, places=9)
        self.assertAlmostEqual(r["bound_us"] / ((-a + math.sqrt(a * a + 4 * b)) / b), 1.0, places=9)
        self.assertLess(r["bound_us"], r["bound_damping_only_us"])
        self.assertEqual(r["step_mult"], math.ceil(5.0e-6 / (0.8 * r["bound_us"])))
        self.assertAlmostEqual(r["dt_us"], 5.0e-6 / r["step_mult"], places=18)
        self.assertLessEqual(r["dt_us"], 0.8 * r["bound_us"])
        self.assertGreater(r["step_mult"], 1)
        self.assertGreater(5.0e-6 / (r["step_mult"] - 1), 0.8 * r["bound_us"])  # smallest integer that fits
        self.assertLess(r["conservative_bound_us"], r["bound_us"])
        self.assertAlmostEqual(r["dt_over_bound"], r["dt_us"] / r["bound_us"], places=12)
        r2 = wbs.dt_rule(types, bonds, {3: 1.0, 4: 30.0}, exclude_ids={1, 4})
        self.assertNotEqual(r2["argmin_atom"], 4)
        r1 = wbs.dt_rule(types, bonds, {3: 1.0, 4: 1.0}, exclude_ids={1})
        self.assertEqual(r1["step_mult"], 1)  # three bonds on one Ag at 1x stay under 5e-6 us x 1/0.8

    def test_C3_read_data_atoms_bonds(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "eq.data"
            s1.write_lammps_data(BED101, p)
            atoms = BED101["atoms"]
            cnf = next(a[0] for a in atoms if a[1] == 1)
            cb = [a[0] for a in atoms if a[1] == 2][:2]
            ag = next(a[0] for a in atoms if a[1] == 3)
            bonded = Path(td) / "bonded.data"
            st = s2.inject_binder_bridges(p, [(cnf, cb[0], 1, 2), (cb[0], cb[1], 2, 2), (cb[1], ag, 2, 3)], bonded)
            types, bonds = wbs.read_data_atoms_bonds(bonded)
            self.assertEqual(len(types), BED101["n_total"])
            self.assertEqual(len(bonds), st["total_bonds"])
            self.assertEqual(sum(1 for b in bonds if b[0] == 3), 1)
            self.assertEqual(sum(1 for b in bonds if b[0] == 4), 2)
            bad = Path(td) / "bad.data"
            bad.write_text(bonded.read_text(encoding="utf-8").replace(f"4 {cb[1]} {ag}", f"4 {cb[1]} 999999"),
                           encoding="utf-8")
            with self.assertRaises(ValueError):
                wbs.read_data_atoms_bonds(bad)


# --------------------------------------------------------------------------------------------- D
class D_Breaks(unittest.TestCase):
    def test_D1_stale_and_duplicate_rows(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "breaks_pull.dump"
            _write_local_dump(p, [
                (0, BRK_COLS, [[1, 7, 3, 180000, 1.0, 1.0, 2.0]]),        # stale (eq time > T=0)
                (6000, BRK_COLS, [[1, 5, 9, 4100, 1.0, 1.0, 2.1], [2, 9, 5, 4100, 1.0, 1.0, 2.1]]),  # dup pair
                (12000, BRK_COLS, [[1, 11, 12, 6000, 1.1, 1.0, 2.2]]),     # boundary t = T - N (valid)
                (18000, BRK_COLS, []),
            ])
            brks, st = wbs.collect_breaks(p, "pull", 6000)
            self.assertEqual([b["pair"] for b in brks], [(5, 9), (11, 12)])
            self.assertEqual(st["stale"], 1)
            self.assertEqual(st["duplicate"], 1)
            self.assertEqual(st["rows"], 4)

    def test_D2_classification(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            bd = Path(td) / "bonds_pull.dump"
            # pair (1,2) type 4 compressed 4 nm at the last record; (3,4) type 4 stretched 4.5 nm;
            # (5,6) type 4 nearly unloaded (0.5 nm); (7,8) type 3 stretched 30 nm; (9,10) never recorded
            _write_local_dump(bd, [
                (0, BOND_COLS, [[1, 1, 2, 4, 0.1, 0.1], [2, 3, 4, 4, 0.1, 0.1], [3, 5, 6, 4, 0.1, 0.1],
                                [4, 7, 8, 3, 0.2, 0.2]]),
                (6000, BOND_COLS, [[1, 1, 2, 4, 0.096, 0.1], [2, 3, 4, 4, 0.1045, 0.1], [3, 5, 6, 4, 0.1005, 0.1],
                                   [4, 7, 8, 3, 0.23, 0.2]]),
                (12000, BOND_COLS, [[1, 5, 6, 4, 0.0985, 0.1]]),   # same step as a break -> must NOT be used
            ])
            breaks = {"pull": [
                {"pair": (1, 2), "t": 7000, "x": 0, "y": 0, "z": 2.0, "T": 12000, "phase": "pull"},
                {"pair": (3, 4), "t": 9000, "x": 0, "y": 0, "z": 2.0, "T": 12000, "phase": "pull"},
                {"pair": (5, 6), "t": 12000, "x": 0, "y": 0, "z": 2.0, "T": 12000, "phase": "pull"},
                {"pair": (7, 8), "t": 11000, "x": 0, "y": 0, "z": 2.0, "T": 12000, "phase": "pull"},
                {"pair": (9, 10), "t": 3000, "x": 0, "y": 0, "z": 2.0, "T": 6000, "phase": "pull"},
            ]}
            pair_type = {(1, 2): 4, (3, 4): 4, (5, 6): 4, (7, 8): 3, (9, 10): 4}
            res = wbs.classify_breaks(breaks, {"pull": bd}, pair_type)
            cls = {tuple(b["pair"]): b["class"] for b in res["breaks"]}
            self.assertEqual(cls[(1, 2)], "compression")
            self.assertEqual(cls[(3, 4)], "tension")
            self.assertEqual(cls[(5, 6)], "unresolved")
            self.assertEqual(cls[(7, 8)], "tension")
            self.assertEqual(cls[(9, 10)], "no_record")
            lag = {tuple(b["pair"]): b["lag_steps"] for b in res["breaks"]}
            self.assertEqual(lag[(1, 2)], 1000)
            self.assertEqual(lag[(5, 6)], 6000)
            c = res["counts"]["pull"]
            self.assertEqual(c["4"], {"compression": 1, "tension": 1, "unresolved": 1, "no_record": 1})
            self.assertEqual(c["3"], {"compression": 0, "tension": 1, "unresolved": 0, "no_record": 0})
            self.assertAlmostEqual(res["shares"]["pull"]["4"]["compression_of_resolved"], 0.5)
            self.assertAlmostEqual(res["shares"]["pull"]["4"]["unresolved_or_no_record"], 0.5)

    def test_D3_duplicates_across_phases_keep_eq(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            be, bp = Path(td) / "bonds_eq.dump", Path(td) / "bonds_pull.dump"
            _write_local_dump(be, [(0, BOND_COLS, [[1, 1, 2, 4, 0.1, 0.1]]),
                                   (6000, BOND_COLS, [[1, 1, 2, 4, 0.1046, 0.1]])])
            _write_local_dump(bp, [(0, BOND_COLS, [])])
            brk = {"pair": (1, 2), "t": 7000, "x": 0, "y": 0, "z": 1.0, "T": 12000}
            res = wbs.classify_breaks({"eq": [dict(brk, phase="eq")], "pull": [dict(brk, phase="pull")]},
                                      {"eq": be, "pull": bp}, {(1, 2): 4})
            self.assertEqual(len(res["breaks"]), 1)
            self.assertEqual(res["breaks"][0]["phase"], "eq")
            self.assertEqual(res["duplicates_across_phases"], 1)

    def test_D4_skeleton_summary(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            sk = Path(td) / "skel_pull.dump"
            kr2 = 2.0e6
            d_ok = 0.25 + 500.0 / kr2       # 500 nN tension on a cross-link (type 2)
            d_hi = 0.25 + 1500.0 / kr2      # 1500 nN > 1200 nN Stage 6 B reference
            _write_local_dump(sk, [
                (0, SKEL_COLS, [[1, 1, 2, 1, 0.25, 0.25, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0],
                                [2, 3, 4, 2, d_ok, 0.25, 0.0, 0.0, d_ok, 0.0, 0.0, 500.0]]),
                (3000, SKEL_COLS, [[1, 1, 2, 1, 0.25, 0.25, 0.0, 0.0, 0.25, 30.0, 0.0, 0.0],
                                   [2, 3, 4, 2, d_hi, 0.25, 0.0, 0.0, d_hi, 0.0, 0.0, 1500.0]]),
            ])
            res = wbs.summarize_skeleton([("pull", sk)])
            t2 = res["by_type"]["2"]
            self.assertAlmostEqual(t2["max_abs_fr_el_nN"], 1500.0, delta=1e-3)
            self.assertEqual(t2["max_abs_fr_el_sign"], "tension")
            self.assertTrue(t2["ref_exceeded"])
            self.assertTrue(res["ref_exceeded_any"])
            self.assertFalse(res["deck_threshold_reached_any"])
            t1 = res["by_type"]["1"]
            self.assertAlmostEqual(t1["max_shear_nN"], 30.0, delta=1e-6)
            self.assertFalse(t1["ref_exceeded"])
            sk2 = Path(td) / "skel_eq.dump"
            _write_local_dump(sk2, [(0, SKEL_COLS, [[1, 3, 4, 2, d_ok, 0.25, 0.0, 0.0, d_ok, 0.0, 0.0, 500.0]])])
            self.assertFalse(wbs.summarize_skeleton([("eq", sk2)])["ref_exceeded_any"])

    def test_D5_break_heights_and_grip(self) -> None:
        _need_wbs(self)
        brks = [
            {"pair": (1, 2), "t": 0, "z": 1.50, "phase": "pull"},
            {"pair": (3, 4), "t": 100000, "z": 2.55, "phase": "pull"},   # grip moved 0.05 um -> at grip edge
            {"pair": (5, 6), "t": 100000, "z": 1.60, "phase": "pull"},
            {"pair": (7, 8), "t": 0, "z": 1.45, "phase": "pull"},
        ]
        pair_type = {(1, 2): 4, (3, 4): 4, (5, 6): 4, (7, 8): 3}
        res = wbs.break_heights(brks, pair_type, z_int_eq=1.40, z_grip_cut0=2.50, v_pull_um_per_us=0.10, dt_us=5.0e-6)
        t4 = res["4"]
        self.assertEqual(t4["n"], 3)
        self.assertAlmostEqual(t4["grip_band_fraction"], 1.0 / 3.0)
        self.assertAlmostEqual(t4["median_z_above_interface_um"], 0.20)
        self.assertEqual(res["3"]["n"], 1)

    def test_D6_grip_fraction(self) -> None:
        _need_wbs(self)
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "atoms_key.dump"
            rows = [(1, 1, 1.0), (2, 2, 1.5), (3, 3, 2.0), (4, 2, 2.6), (5, 3, 2.8)]
            txt = ["ITEM: TIMESTEP", "0", "ITEM: NUMBER OF ATOMS", str(len(rows)), "ITEM: BOX BOUNDS pp pp ff",
                   "0 2", "0 2", "-0.25 4", "ITEM: ATOMS id type x y z"]
            txt += [f"{i} {t} 0.5 0.5 {z}" for i, t, z in rows]
            p.write_text("\n".join(txt * 1) + "\n", encoding="utf-8")
            g = wbs.grip_fraction(p, z_grip_cut=2.55)
            self.assertEqual(g["n_agc"], 4)
            self.assertEqual(g["n_agc_grip"], 2)
            self.assertAlmostEqual(g["f_grip"], 0.5)


# --------------------------------------------------------------------------------------------- E
class E_Decision(unittest.TestCase):
    def _arm(self, loc: str, frac_up: float, f_grip: float = 0.22, **kw: Any) -> dict[str, Any]:
        _need_wbs(self)
        res = {"break_location": loc, "frac_agc_moved_up": frac_up, "truncated": kw.get("truncated", False)}
        skel = {"ref_exceeded_any": kw.get("ref", False), "deck_threshold_reached_any": kw.get("deck", False),
                "skeleton_bonds_broken": kw.get("skel_broken", 0)}
        shares = {"compression_of_resolved": kw.get("comp", 0.0), "unresolved_or_no_record": kw.get("unres", 0.0)}
        numerics = {"suspect": kw.get("suspect", False)}
        return wbs.decide_arm(res, f_grip=f_grip, skeleton=skel, t4_pull_shares=shares, numerics=numerics,
                              pst_fallback=kw.get("pst_fallback", False), s4=kw.get("s4", 10.0))

    def test_E1_labels(self) -> None:
        _need_wbs(self)
        self.assertEqual(self._arm("interlayer", 0.99)["label"], "moved_to_interface")
        self.assertEqual(self._arm("mixed_interlayer_AgC", 0.7)["label"], "partly_moved_to_interface")
        self.assertEqual(self._arm("intralayer_AgC", 0.58)["label"], "not_moved")
        self.assertEqual(self._arm("intralayer_AgC", 0.30, f_grip=0.22)["label"], "grip_limited")
        self.assertEqual(self._arm("intralayer_AgC", 0.33, f_grip=0.22)["label"], "not_moved")
        self.assertEqual(self._arm("intralayer_VGCF", 0.95)["label"], "into_VGCF")
        self.assertEqual(self._arm("mixed_interlayer_VGCF", 0.95)["label"], "into_VGCF")
        self.assertEqual(self._arm("mixed", 0.5)["label"], "mixed")

    def test_E2_qualifiers_and_usability(self) -> None:
        _need_wbs(self)
        a = self._arm("interlayer", 0.99, truncated=True, ref=True, comp=0.12, unres=0.6, s4=30.0, pst_fallback=True)
        q = " | ".join(a["qualifiers"])
        for key in ("truncated", "skeleton_reference", "compression_mixed", "split_unresolved",
                    "model_response_only", "pst_fallback", "one_x_assumption", "one_seed"):
            self.assertIn(key, q)
        self.assertTrue(a["usable"])
        self.assertFalse(self._arm("interlayer", 0.99, deck=True)["usable"])
        self.assertFalse(self._arm("interlayer", 0.99, skel_broken=1)["usable"])
        self.assertFalse(self._arm("interlayer", 0.99, suspect=True)["usable"])
        b = self._arm("interlayer", 0.99, comp=0.09, unres=0.49, s4=10.0)
        qb = " | ".join(b["qualifiers"])
        self.assertNotIn("compression_mixed", qb)
        self.assertNotIn("split_unresolved", qb)
        self.assertNotIn("model_response_only", qb)

    def test_E3_screen_summary(self) -> None:
        _need_wbs(self)

        def rec(s4: float, label: str, usable: bool = True) -> dict[str, Any]:
            return {"s4": s4, "decision": {"label": label, "usable": usable, "qualifiers": []}}

        r = wbs.screen_summary([rec(3, "not_moved"), rec(10, "moved_to_interface"), rec(30, "moved_to_interface")])
        self.assertEqual(r["s_star"], 10)
        self.assertFalse(r["non_monotonic"])
        self.assertEqual(r["verdict"], "moved")
        r = wbs.screen_summary([rec(3, "not_moved"), rec(10, "partly_moved_to_interface"), rec(30, "grip_limited")])
        self.assertEqual(r["s_star"], 10)
        self.assertTrue(r["non_monotonic"])
        r = wbs.screen_summary([rec(3, "not_moved"), rec(10, "not_moved"), rec(30, "not_moved")])
        self.assertIsNone(r["s_star"])
        self.assertEqual(r["verdict"], "not_moved_up_to_30x")
        r = wbs.screen_summary([rec(3, "not_moved"), rec(10, "moved_to_interface", usable=False), rec(30, "not_moved")])
        self.assertIsNone(r["s_star"])
        self.assertEqual(r["unusable_arms"], [10])
        with self.assertRaises(ValueError):
            wbs.screen_summary([rec(3, "not_moved"), rec(10, "not_moved")])


# --------------------------------------------------------------------------------------------- F
PST_OK = """LAMMPS (30 Sep 2026)
   Step          KinEng        c_erot_d       c_wmax_d       c_vmax_d        PotEng         E_bond       v_nb_live
         0   0              0              0              0              0.5            0.25           7341
      3000   1.2e-05        3.0e-06        120.0          2.5            0.5            0.25           7341
Loop time of 1.0 on 1 procs for 3000 steps with 3063 atoms
STATE_BOND_EQ nb_pre=7341 nb_post=7341 ke=1e-9 pe=0.5 ebond=0.25 sig_start=0.001 z_agc_top=2.8 z_cnf_top=1.45
"""


class F_PstAndTwoSphere(unittest.TestCase):
    def test_F1_pst_verdict(self) -> None:
        _need_wbs(self)
        dt = 5.0e-6 / 3
        ok = wbs.evaluate_pst(0, PST_OK, "", dt)
        self.assertTrue(ok["pass"], ok["reasons"])
        self.assertAlmostEqual(ok["max_omega_dt_rad"], 120.0 * dt)
        self.assertEqual(ok["n_breaks_pst"], 0)
        bad_cases = {
            "rc": (1, PST_OK, ""),
            "error": (0, PST_OK + "ERROR: Lost atoms: original 3063 current 3062\n", ""),
            "nan": (0, PST_OK.replace("120.0", "nan"), ""),
            "omega": (0, PST_OK.replace("120.0", "9000.0"), ""),
            "vel": (0, PST_OK.replace(" 2.5 ", " 400.0 "), ""),
            "breaks": (0, PST_OK.replace("nb_post=7341", "nb_post=7330"), ""),
            "no_state": (0, PST_OK.replace("STATE_BOND_EQ", "STATE_XX"), ""),
            "no_diag": (0, PST_OK.replace("c_wmax_d", "c_other"), ""),
        }
        for key, (rc, out, err) in bad_cases.items():
            self.assertFalse(wbs.evaluate_pst(rc, out, err, dt)["pass"], key)

    def test_F2_twosphere_deck(self) -> None:
        _need_wbs(self)
        for case in wbs.TWOSPHERE_CASES:
            dk = wbs.build_twosphere_deck(case, s4=3.0, step_mult=3)
            self.assertIn("create_bonds single/bond 4 1 2", dk)
            self.assertIn("create_bonds single/bond 1 3 4", dk)
            self.assertIn("store/local brkbond 6000 id1 id2 time x y z", dk)
            self.assertIn("reset_timestep 0", dk)
            self.assertIn("dump dbrk_pull all local 6000 breaks_pull.dump", dk)
            self.assertIn("undump dbrk_eq", dk)
            self.assertIn("TWOSPHERE_DONE", dk)
            self.assertEqual(_lines(dk, "bond_coeff 4 "),
                             _lines(s2.pair_coeff_block_custom(PTBL, 3.0), "bond_coeff 4 "))
        self.assertIn("fix fm2 g2 move linear 0.0 0.0 -", wbs.build_twosphere_deck("C2_compression_pull", 3.0, 3))

    def _synthetic_twosphere(self, td: Path, case: str, m: int, flip: bool = False) -> str:
        n_brk = 2000 * m
        u_c = 0.005
        r0 = 0.06
        sign = -1.0 if (case == "C2_compression_pull") != flip else 1.0
        eq_phase = case == "C3_tension_eq"
        t_break = 2 * n_brk + n_brk // 2
        rows_moving = []
        for T in range(0, t_break + 1, n_brk):
            frac = min(T / (t_break + 0.5 * n_brk), 0.999) * 1.0
            rows_moving.append((T, r0 + sign * frac * u_c))
        snaps = [(T, BOND_COLS, [[1, 1, 2, 4, f"{d:.12g}", r0], [2, 3, 4, 1, 0.25, 0.25]]) for T, d in rows_moving]
        after = [(T, BOND_COLS, [[2, 3, 4, 1, 0.25, 0.25]]) for T in range(t_break + n_brk - (t_break % n_brk), 6 * n_brk, n_brk)]
        static = [(T, BOND_COLS, [[2, 3, 4, 1, 0.25, 0.25]]) for T in range(0, 3 * n_brk, n_brk)]
        brk_snap = (t_break + n_brk - (t_break % n_brk), BRK_COLS, [[1, 1, 2, t_break, 0.5, 0.5, 1.03]])
        sk = [(T, SKEL_COLS, [[1, 3, 4, 1, 0.25, 0.25, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0]]) for T in range(0, 3 * n_brk, n_brk)]
        if eq_phase:
            _write_local_dump(td / "bonds_eq.dump", snaps + after)
            _write_local_dump(td / "breaks_eq.dump", [(0, BRK_COLS, []), brk_snap])
            _write_local_dump(td / "bonds_pull.dump", static)
            _write_local_dump(td / "breaks_pull.dump", [(0, BRK_COLS, [[1, 1, 2, t_break, 0.5, 0.5, 1.03]])])
        else:
            _write_local_dump(td / "bonds_eq.dump", static)
            _write_local_dump(td / "breaks_eq.dump", [(0, BRK_COLS, [])])
            _write_local_dump(td / "bonds_pull.dump", snaps + after)
            _write_local_dump(td / "breaks_pull.dump", [(0, BRK_COLS, []), brk_snap])
        _write_local_dump(td / "skel_eq.dump", sk)
        _write_local_dump(td / "skel_pull.dump", sk)
        return "TWOSPHERE_DONE nb=1\n"

    def test_F3_twosphere_verdict(self) -> None:
        _need_wbs(self)
        m = 3
        for case in wbs.TWOSPHERE_CASES:
            with tempfile.TemporaryDirectory() as td:
                out = self._synthetic_twosphere(Path(td), case, m)
                v = wbs.evaluate_twosphere(case, Path(td), 0, out, m)
                self.assertTrue(v["pass"], (case, v))
            with tempfile.TemporaryDirectory() as td:
                out = self._synthetic_twosphere(Path(td), case, m, flip=True)
                self.assertFalse(wbs.evaluate_twosphere(case, Path(td), 0, out, m)["pass"], case)
            with tempfile.TemporaryDirectory() as td:
                out = self._synthetic_twosphere(Path(td), case, m)
                self.assertFalse(wbs.evaluate_twosphere(case, Path(td), 1, out, m)["pass"], case)
                self.assertFalse(wbs.evaluate_twosphere(case, Path(td), 0, "TWOSPHERE_DONE nb=2\n", m)["pass"], case)


# --------------------------------------------------------------------------------------------- H
class H_RunnerAndReadout(unittest.TestCase):
    def test_H1_raw_outputs_kept_and_no_overwrite(self) -> None:
        _need_wbs(self)

        def fake(lmp_bin: str, deck_name: str, run_dir: Path) -> tuple[int, str, str, float]:
            (run_dir / "pairs.dump").write_text("x\n", encoding="utf-8")
            (run_dir / "log.lammps").write_text("log\n", encoding="utf-8")
            return 0, "stdout text\n", "stderr text\n", 0.5

        with tempfile.TemporaryDirectory() as td:
            rd = Path(td) / "arms" / "WBSB_x"
            with mock.patch.object(wbs, "_run_lammps", side_effect=fake):
                rc, out, err, wall = wbs.run_in_dir(rd, "in.wbsb", "units micro\n", "lmp_stub")
            self.assertEqual(rc, 0)
            for name in ("in.wbsb", "pairs.dump", "log.lammps", "stdout.txt", "stderr.txt", "run_meta.json"):
                self.assertTrue((rd / name).is_file(), name)
            self.assertEqual((rd / "stdout.txt").read_text(encoding="utf-8"), "stdout text\n")
            with mock.patch.object(wbs, "_run_lammps", side_effect=fake):
                with self.assertRaises(FileExistsError):
                    wbs.run_in_dir(rd, "in.wbsb", "units micro\n", "lmp_stub")

    def _synthetic_run_dir(self, rd: Path, moved: bool) -> dict[str, Any]:
        rd.mkdir(parents=True)
        atoms = []
        aid = 0
        for k in range(10):          # CNF beads, bottom layer z 0.125-0.5
            aid += 1
            atoms.append((aid, 1, 0.1 * k, 0.5, 0.125 + 0.04 * k))
        for k in range(20):          # Ag-C, z 1.5-2.45
            aid += 1
            atoms.append((aid, 2 if k % 2 else 3, 0.1 * k, 1.0, 1.5 + 0.05 * k))
        z0 = {a[0]: a[4] for a in atoms}
        z1 = dict(z0)
        for a in atoms:
            if a[1] in (2, 3) and (moved or a[4] >= 2.0):
                z1[a[0]] = a[4] + 0.6
        txt: list[str] = []
        for step, zz in ((0, z0), (40000, z1)):
            txt += ["ITEM: TIMESTEP", str(step), "ITEM: NUMBER OF ATOMS", str(len(atoms)),
                    "ITEM: BOX BOUNDS pp pp ff", "0 2", "0 2", "-0.25 4", "ITEM: ATOMS id type x y z"]
            txt += [f"{a[0]} {a[1]} {a[2]} {a[3]} {zz[a[0]]}" for a in atoms]
        (rd / "atoms_key.dump").write_text("\n".join(txt) + "\n", encoding="utf-8")
        pcols = ["index", "c_ploc[1]", "c_ploc[2]", "c_ploc[3]", "c_ploc[4]", "c_pdat[1]", "c_pdat[2]"]
        inter_start = [[i + 1, 1, 11 + i, 1, 2, 0.1945, 10.0] for i in range(5)]
        inter_end = [] if moved else inter_start
        _write_local_dump(rd / "pairs.dump", [(0, pcols, inter_start), (40000, pcols, inter_end)])
        _write_local_dump(rd / "pairs_eq.dump", [(0, ["index", "c_ploc_eq[1]", "c_ploc_eq[2]", "c_ploc_eq[3]",
                                                      "c_ploc_eq[4]", "c_pdat_eq[1]", "c_pdat_eq[2]"],
                                                  [[1, 11, 12, 2, 3, 0.0995, 1.0]])])
        tr = ["step time_us disp_band_um disp_grip_um F_top_nN F_bot_nN ke nbonds"]
        for k in range(0, 41):
            st = k * 1000
            dg = 0.10 * st * 5.0e-6
            f = 400.0 * math.sin(math.pi * min(k, 20) / 20.0) if k <= 20 else 0.0
            tr.append(f"{st} {st * 5e-6:.6e} {dg:.6e} {dg:.6e} {f:.6f} {f:.6f} 1e-9 {7 - (1 if k > 10 else 0)}")
        (rd / "pull_trace.txt").write_text("\n".join(tr) + "\n", encoding="utf-8")
        _write_local_dump(rd / "bonds_eq.dump", [(0, BOND_COLS, [[1, 11, 12, 4, 0.1, 0.1], [2, 1, 11, 3, 0.195, 0.195]])])
        _write_local_dump(rd / "breaks_eq.dump", [(0, BRK_COLS, [])])
        _write_local_dump(rd / "bonds_pull.dump", [(0, BOND_COLS, [[1, 11, 12, 4, 0.1, 0.1], [2, 1, 11, 3, 0.195, 0.195]]),
                                                   (6000, BOND_COLS, [[1, 11, 12, 4, 0.1045, 0.1], [2, 1, 11, 3, 0.2, 0.195]])])
        # record interval at step_mult 1 = 2000 steps: a break at step 7000 is published at step 8000
        _write_local_dump(rd / "breaks_pull.dump", [(0, BRK_COLS, []), (8000, BRK_COLS, [[1, 11, 12, 7000, 0.5, 1.0, 1.6]])])
        _write_local_dump(rd / "skel_eq.dump", [(0, SKEL_COLS, [[1, 1, 2, 1, 0.25, 0.25, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0]])])
        _write_local_dump(rd / "skel_pull.dump", [(0, SKEL_COLS, [[1, 1, 2, 1, 0.25, 0.25, 0.0, 0.0, 0.25, 0.0, 0.0, 0.0]])])
        stdout = PST_OK.replace("z_agc_top=2.8", "z_agc_top=2.55").replace("z_cnf_top=1.45", "z_cnf_top=0.95")
        (rd / "stdout.txt").write_text(stdout, encoding="utf-8")
        return {"stdout": stdout, "bed": {"A_app_um2": 4.0, "n_total": len(atoms)},
                "pair_type": {(11, 12): 4, (1, 11): 3, (1, 2): 1}}

    def test_H2_readout_end_to_end(self) -> None:
        _need_wbs(self)
        for moved in (True, False):
            with tempfile.TemporaryDirectory() as td:
                rd = Path(td) / "WBSB_t4x10_mold20_B_s101"
                syn = self._synthetic_run_dir(rd, moved)
                spec = wbs.make_arm_spec("WBSB_t4x10_mold20_B_s101", 10.0, 1)
                rec = wbs.readout_arm(
                    run_dir=rd, spec=spec, bed=syn["bed"], prep_states={"STATE_FORM": {"Ptop": 150, "Pbot": 150},
                                                                         "STATE_OPER": {"Ptop": 20, "Pbot": 20}},
                    ptbl=PTBL, bond_stats={"n_inter_bridges": 1, "n_agc_bridges": 1, "total_bonds": 3},
                    pair_type=syn["pair_type"], stdout=syn["stdout"], rc=0, wall_s=1.0, dt_us=5.0e-6)
                self.assertEqual(rec["registration"], wbs.REGISTRATION)
                self.assertEqual(rec["s4"], 10.0)
                self.assertEqual(rec["decision"]["label"], "moved_to_interface" if moved else "not_moved",
                                 rec["stage5_postprocess"]["break_location"])
                self.assertEqual(rec["breaks"]["counts"]["pull"]["4"]["tension"], 1)
                self.assertIn("one_x_assumption", " | ".join(rec["decision"]["qualifiers"]))
                self.assertTrue((rd / "readout.json").is_file())
                self.assertTrue((rd / "peel_curve_WBSB_t4x10_mold20_B_s101.csv").is_file())
                self.assertIn("pull_trace.txt", rec["raw_sha256"])

    def test_H4_prep_keeps_stdout_opt_in(self) -> None:
        stdout = "STATE_FORM Ptop=150 Pbot=150 ztop=3\nSTATE_ZERO z_agc_top=2.8 z_cnf_top=1.4 ke=0 Pbot=0\n"

        def stub(argv: list[str], cwd: Any = None, **_kw: Any) -> Any:
            _write_local_dump(Path(cwd) / "pairs_zero.dump", [(0, ["index", "c_ploc[1]", "c_ploc[2]", "c_ploc[3]",
                                                                   "c_ploc[4]", "c_pdat[1]", "c_pdat[2]"],
                                                               [[1, 1, 30, 1, 2, 0.1945, 10.0]])])
            return __import__("subprocess").CompletedProcess(argv, 0, stdout=stdout, stderr="warn\n")

        for keep in (False, True):
            with tempfile.TemporaryDirectory() as td:
                wd = Path(td) / "prep"
                with mock.patch.object(s2.subprocess, "run", side_effect=stub):
                    res = s2.prepare_eq_zero_for_bonds("mold", 150.0, 20.0, 101, "lmp_stub", wd, keep_stdout=keep)
                self.assertEqual(res["states"]["STATE_ZERO"]["z_agc_top"], 2.8)
                self.assertEqual((wd / "prep_stdout.txt").is_file(), keep)
                if keep:
                    self.assertEqual((wd / "prep_stdout.txt").read_text(encoding="utf-8"), stdout)
                    self.assertEqual((wd / "prep_stderr.txt").read_text(encoding="utf-8"), "warn\n")

    def test_H3_arm_specs(self) -> None:
        _need_wbs(self)
        self.assertEqual([a[1] for a in wbs.ARMS], [3.0, 10.0, 30.0])
        for case_id, s4 in wbs.ARMS:
            sp = wbs.make_arm_spec(case_id, s4, 7)
            self.assertEqual(sp["binder_scale_t3"], 1.0)
            self.assertEqual(sp["binder_scale_t4"], s4)
            self.assertEqual(sp["step_mult"], 7)
            self.assertEqual(sp["pressure_branch"], "mold")
            self.assertEqual(sp["seed"], 101)
            self.assertEqual(sp["max_disp_um"], 1.20)
            self.assertEqual(sp["velocity_mps"], 0.10)
            self.assertEqual(sp["diag"], wbs.DIAG)
            dk = s5.build_bonded_pull_deck(sp, BED101, PTBL)
            self.assertIn("store/local brkbond", dk)


# --------------------------------------------------------------------------------------------- I
class I_Sources(unittest.TestCase):
    def test_I1_skeleton_reference_matches_stage6b_input(self) -> None:
        _need_wbs(self)
        src = (SCRIPT_DIR / "carbon_peel_stage6b_fcr_sweep_run.py").read_text(encoding="utf-8")
        b1 = re.search(r"B1_THRESH_BASE = \(([^)]*)\)", src).group(1).split(",")
        b2 = re.search(r"B2_THRESH_BASE = \(([^)]*)\)", src).group(1).split(",")
        self.assertEqual(wbs.SKELETON_REF[1], {"Fcr": float(b1[0]), "Fcs": float(b1[1])})
        self.assertEqual(wbs.SKELETON_REF[2], {"Fcr": float(b2[0]), "Fcs": float(b2[1])})

    def test_I2_stage5_pairing_counts(self) -> None:
        _need_wbs(self)
        exp = wbs.stage5_pairing_expected()
        self.assertEqual(exp["case_id"], "S5_bind1x_mold20_B_s101")
        self.assertEqual((exp["n_inter_bridges"], exp["n_agc_bridges"]), (599, 6594))
        self.assertEqual(exp["break_location"], "intralayer_AgC")


if __name__ == "__main__":
    unittest.main(verbosity=2)
