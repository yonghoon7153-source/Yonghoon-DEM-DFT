#!/usr/bin/env python3
"""Deck-text capture for the existing W_ad carbon-peel call paths (bit-identity guard, no LAMMPS).

Why: the binder-screen option B code (docs/reviews/wad_binder_screen_optionB_prereg_20261208.md) adds
opt-in keywords to ``carbon_peel_stage2_run.pair_coeff_block_custom`` and
``carbon_peel_stage5_p1_closure_run.build_bonded_pull_deck``.  Every deck that the *existing* runners
write must stay byte-for-byte the same.  This module rebuilds those decks without LAMMPS:

  * direct builders (pair block 4 scales · Stage 5 bonded decks pull + eq-only · Stage 5 none-ext decks)
  * the run functions of Stage 2 / Stage 5 with ``subprocess.run`` replaced by a stub that copies the
    deck file the runner wrote and returns rc 1 (the runner then raises — caught here)

``python3 scripts/wad_binder_deck_golden.py`` prints ``<sha256>  <name>`` for every deck plus one
combined hash.  The values frozen in ``scripts/test_wad_binder_screen_optB.py`` (GOLDEN_DECK_SHA256)
were printed by this file on the tree *before* the option B change (12-08 · base 93ad7bf15).
"""
from __future__ import annotations

import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Callable
from unittest import mock

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import carbon_peel_stage1_run as s1  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage5_p1_closure_run as s5  # noqa: E402


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class _DeckGrab:
    """Stub for subprocess.run: copies the deck the runner wrote (last argv item, relative to cwd)."""

    def __init__(self) -> None:
        self.decks: list[str] = []

    def __call__(self, argv: list[str], cwd: Any = None, **_kw: Any) -> subprocess.CompletedProcess:
        deck_path = Path(cwd) / argv[-1]
        self.decks.append(deck_path.read_text(encoding="utf-8"))
        return subprocess.CompletedProcess(argv, 1, stdout="", stderr="golden-capture stub")


def _grab(module: Any, fn: Callable[[], Any]) -> str:
    grab = _DeckGrab()
    with mock.patch.object(module.subprocess, "run", side_effect=grab):
        try:
            fn()
        except RuntimeError:
            pass
    if len(grab.decks) != 1:
        raise AssertionError(f"expected exactly one deck, got {len(grab.decks)}")
    return grab.decks[0]


def _fake_prep(bed: dict[str, Any], work: Path) -> dict[str, Any]:
    """Minimal prep dict: the deck text does not depend on the touch-pair list (only bonded.data does)."""
    work.mkdir(parents=True, exist_ok=True)
    eq = work / "eq_zero.data"
    s1.write_lammps_data(bed, eq)
    atoms = bed["atoms"]
    cnf = next(a[0] for a in atoms if a[1] == 1)
    cbs = [a[0] for a in atoms if a[1] == 2][:2]
    ag = next(a[0] for a in atoms if a[1] == 3)
    touch = [(cnf, cbs[0], 1, 2), (cbs[0], cbs[1], 2, 2), (cbs[1], ag, 2, 3)]
    return {"bed": bed, "states": {}, "eq_data_path": eq, "touch_pairs": touch, "prep_wall_s": 0.0}


def capture_all_decks() -> dict[str, str]:
    decks: dict[str, str] = {}
    ptbl = s2.build_pair_table_custom(0.332, 0.493, 5.0, 20.0, 20.0)
    for sc in (None, 0.1, 1.0, 10.0):
        decks[f"s2.pair_coeff_block_custom[{sc}]"] = s2.pair_coeff_block_custom(ptbl, binder_scale=sc)

    beds = {sd: s1.build_stage1_bed(seed=sd, include_agc=True) for sd in (101, 202, 303)}
    specs_2a, specs_2b = s2.build_stage2_specs()
    bonded5, none5 = s5.build_stage5_specs()

    with tempfile.TemporaryDirectory(prefix="wbs_golden_") as td:
        root = Path(td)
        for sp in specs_2a:
            decks[f"s2.run_block2a_case[{sp['case_id']}]"] = _grab(
                s2, lambda sp=sp: s2.run_block2a_case(sp, "lmp_stub", root / "o2a"))
        for br, pf, po in (("pouch", 1.0, 1.0), ("mold", 150.0, 20.0)):
            decks[f"s2.prepare_eq_zero_for_bonds[{br}_s101]"] = _grab(
                s2, lambda br=br, pf=pf, po=po: s2.prepare_eq_zero_for_bonds(br, pf, po, 101, "lmp_stub", root / f"prep_{br}"))
        prep101 = _fake_prep(beds[101], root / "fake_prep_101")
        for sp in specs_2b:
            decks[f"s2.run_block2b_case[{sp['case_id']}]"] = _grab(
                s2, lambda sp=sp: s2.run_block2b_case(sp, prep101, "lmp_stub", root / "o2b"))
        preps5 = {sd: _fake_prep(beds[sd], root / f"fake_prep5_{sd}") for sd in (101, 202, 303)}
        for sp in bonded5:
            bed = beds[int(sp["seed"])]
            decks[f"s5.build_bonded_pull_deck[{sp['case_id']}]"] = s5.build_bonded_pull_deck(sp, bed, ptbl)
            decks[f"s5.build_bonded_pull_deck_eq_only[{sp['case_id']}]"] = s5.build_bonded_pull_deck(sp, bed, ptbl, eq_only=True)
            decks[f"s5.run_stage5_bonded_case[{sp['case_id']}]"] = _grab(
                s5, lambda sp=sp: s5.run_stage5_bonded_case(sp, preps5[int(sp["seed"])], "lmp_stub", root / "o5b"))
        for sp in none5:
            bed = beds[int(sp["seed"])]
            decks[f"s5.build_none_ext_deck[{sp['case_id']}]"] = s5.build_none_ext_deck(sp, bed, ptbl)
            decks[f"s5.run_stage5_none_ext_case[{sp['case_id']}]"] = _grab(
                s5, lambda sp=sp: s5.run_stage5_none_ext_case(sp, "lmp_stub", root / "o5n"))
    return decks


def deck_hashes() -> dict[str, str]:
    return {name: _sha(text) for name, text in capture_all_decks().items()}


def combined_hash(hashes: dict[str, str]) -> str:
    return _sha("\n".join(f"{k} {v}" for k, v in sorted(hashes.items())))


def main() -> None:
    hashes = deck_hashes()
    for name in sorted(hashes):
        print(f"{hashes[name]}  {name}")
    print(f"COMBINED {combined_hash(hashes)}  n={len(hashes)}")


if __name__ == "__main__":
    main()
