#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Tests of scripts/suyoung_3d_w1h_hold_check.py — synthetic receipts only; no stored receipt is opened.

    python3 scripts/test_suyoung_3d_w1h_hold_check.py --selftest
"""
import contextlib
import hashlib
import io
import itertools
import json
import random
import sys
import tempfile
import unittest
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import suyoung_3d_w1h_hold_check as m  # noqa: E402

REPO = HERE.parent
END = {k: v[2] for k, v in m.ARMS.items()}


def receipt(cells, seed, mid, load=5000):
    """mid = the four values before the end (10^-4)."""
    vals = [*mid, END[cells, seed]]
    rows = [{"phase": "load_target", "step": load, "f_am_top": 0.1}]
    rows += [{"phase": "hold_servo", "step": load + s, "f_am_top": v / 10000} for s, v in zip(m.ROW_STEPS[cells], vals)]
    return {"cells_per_d_se": cells, "seed": seed, "steps_load": load, "steps_hold": m.HOLD_STEPS[cells], "trace": rows,
            "f_am_top_hold_end": END[cells, seed] / 10000}


def flat(cells, seed):
    return [END[cells, seed]] * 4


class World:
    """A small repository: the registration, the W1H tool's pin text, four receipts and the return list."""

    def __init__(self, td, recs, listed=None, pin=None):
        self.root = Path(td)
        blobs = {}
        for k, rec in recs.items():
            data = rec if isinstance(rec, bytes) else json.dumps(rec).encode()
            blobs[k] = data
            p = self.root / m.ARMS[k][0]
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
        sha = {k: hashlib.sha256(b).hexdigest() for k, b in blobs.items()}
        lines = listed or "".join(f"{sha[k]}  {m.ARMS[k][0][len(m.W1H) + 1:]}\n" for k in recs if k[0] == 14)
        (self.root / m.W1H / "SHA256SUMS.txt").write_text(lines)
        (self.root / "scripts").mkdir()
        (self.root / "scripts/suyoung_3d_wave1h.py").write_text(
            'WAVE1H_REUSE_12C = {"a": {"seed": 101, "repo_masked_receipt_sha256": "' + "0" * 64 + '"}, "b": {"seed": 202, '
            '"repo_masked_receipt_sha256": "' + (pin or sha[12, 202]) + '"}}\n')
        reg = self.root / m.REGISTRATION
        reg.parent.mkdir(parents=True)
        reg.write_text("sealed\n")
        self.reg = hashlib.sha256(reg.read_bytes()).hexdigest()
        self.arms = dict(m.ARMS)
        self.arms[12, 101] = (m.ARMS[12, 101][0], sha[12, 101], m.ARMS[12, 101][2])

    def run(self, reg=None):
        old, m.ARMS = m.ARMS, self.arms
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                rc = m.main(["--root", str(self.root), "--registration-sha256", reg or self.reg, "--out", str(self.root / "out")])
        finally:
            m.ARMS = old
        return rc, out.getvalue()


def recs(**mid):
    base = {(c, s): flat(c, s) for c in (12, 14) for s in (101, 202)}
    base.update({(int(k[1:3]), int(k[4:])): v for k, v in mid.items()})
    return {k: receipt(*k, v) for k, v in base.items()}


class Rule(unittest.TestCase):
    def test_every_input_has_one_answer(self):
        """The order of the text, written a second time, over a grid around the threshold and random inputs."""
        rng, vals = random.Random(1), [F(x, 10000) for x in (-600, -1, 0, 80, 81, 82, 250, 499, 500, 501, 581, 1000, 1080, 1081)]
        cases = [list(c) + [F(581, 10000)] for c in itertools.product(vals, repeat=4)]
        cases += [[F(rng.randint(-2000, 2000), 10000) for _ in range(4)] + [F(581, 10000)] for _ in range(4000)]
        seen = set()
        for d in cases:
            everywhere = all(x >= F(1, 20) for x in d)
            moved = any(x - y >= F(1, 20) for x in d for y in d)
            want = "THROUGHOUT" if everywhere else "MOVES" if moved else "UNDECIDED"
            self.assertEqual(m.answer(d), want, d)
            seen.add(want)
        self.assertEqual(seen, set(m.ANSWERS))

    def test_edges_are_exact(self):
        e = F(581, 10000)
        self.assertEqual(m.answer([F(1, 20)] * 4 + [e]), "THROUGHOUT")
        self.assertEqual(m.answer([F(499, 10000)] * 4 + [e]), "UNDECIDED")
        self.assertEqual(m.answer([F(81, 10000)] * 4 + [e]), "MOVES")          # 0.0581 - 0.0081 = 0.05 exactly
        self.assertEqual(m.answer([F(82, 10000)] * 4 + [e]), "UNDECIDED")
        for v, k in ((500, True), (501, True), (502, False), (499, True), (498, False), (81, True), (79, True), (78, False), (84, False)):
            self.assertEqual(m.knife([F(v, 10000)] * 4 + [e]), k, v)

    def test_times_are_every_kink_of_the_difference(self):
        """Between two neighbouring times the difference is a straight line, so nothing is missed in between."""
        rng = random.Random(2)
        for _ in range(200):
            a, b = [rng.randint(0, 10000) for _ in range(5)], [rng.randint(0, 10000) for _ in range(5)]
            d = m.differences(a, b)
            for u0, u1, x0, x1 in zip(m.TIMES, m.TIMES[1:], d, d[1:]):
                for k in range(1, 8):
                    u = u0 + (u1 - u0) * F(k, 8)
                    self.assertEqual(m.at(b, 14, u) - m.at(a, 12, u), x0 + (x1 - x0) * F(k, 8))

    def test_reading_by_hand(self):
        self.assertEqual(m.at([0, 1000, 2000, 3000, 9999], 12, F(1, 2)), F(1000 + F(195, 300) * 1000, 10000))
        self.assertEqual(m.at([0, 1000, 2000, 3000, 9999], 14, F(600, 1155)), F(2000, 10000))
        self.assertEqual(m.at([0, 1000, 2000, 3000, 9999], 14, F(1)), F(9999, 10000))


class Run(unittest.TestCase):
    def go(self, r, **kw):
        with tempfile.TemporaryDirectory() as td:
            w = World(td, r, **kw)
            rc, out = w.run()
            doc = json.loads((w.root / "out/hold_check.json").read_text()) if rc == 0 else None
            self.assertEqual((w.root / "out").exists(), rc == 0)
            return rc, out, doc

    def test_three_answers_from_receipts(self):
        for mid, want in ((flat(14, 202), "THROUGHOUT"), ([5300] * 4, "MOVES"), ([5600] * 4, "UNDECIDED"), ([5600, 5900, 5250, 5880], "MOVES")):
            rc, out, doc = self.go(recs(c14s202=mid))
            self.assertEqual((rc, doc["answer"], doc["w1h_verdict_changed"]), (0, want, False), out)
            self.assertEqual(doc["rows_e4"]["14c_s202"], [*mid, 5881])

    def test_control_only_adds_a_tag(self):
        """s101: a spread of the gate, or a difference of the gate at one time (its end is -0.0020, so the spread may be less)."""
        for mid, tags in (([8078, 8078, 7000, 8078], ["CONTROL_OVER_GATE"]), ([8078, 8078, 7590, 8078], ["CONTROL_OVER_GATE"]),
                          ([8078, 8078, 7800, 8078], [])):
            rc, _out, doc = self.go(recs(c14s202=flat(14, 202), c14s101=mid))
            self.assertEqual((rc, doc["answer"], doc["tags"]), (0, "THROUGHOUT", tags), mid)

    def test_throughout_says_when_it_moved_as_well(self):
        rc, _out, doc = self.go(recs(c14s202=[6900, 6900, 6900, 6900]))
        self.assertEqual((rc, doc["answer"], doc["tags"]), (0, "THROUGHOUT", ["MOVES_ABOVE_GATE"]))

    def test_first_row_does_not_count(self):
        """The first row (2 % of the hold) is before the first common time."""
        a = self.go(recs(c14s202=[0, 5881, 5881, 5881]))[2]
        b = self.go(recs(c14s202=[9999, 5881, 5881, 5881]))[2]
        self.assertEqual((a["answer"], a["d_s202"]), (b["answer"], b["d_s202"]))

    def test_gates_print_a_code_and_no_value(self):
        def edit(k, f):
            r = recs(c14s202=[1234, 2345, 3456, 4567])
            f(r[k])
            return r
        rows = {
            "ARM_IDENTITY": edit((14, 202), lambda r: r.update(seed=101)), "HOLD_STEPS": edit((12, 202), lambda r: r.update(steps_hold=825)),
            "ROW_STEPS": edit((14, 202), lambda r: r["trace"].pop()), "END_VALUE": edit((14, 202), lambda r: r.update(f_am_top_hold_end=0.588)),
            "ROW_VALUE": edit((14, 202), lambda r: r["trace"][2].update(f_am_top=0.23456)),
        }
        rows["ROW_STEPS "] = edit((14, 202), lambda r: r["trace"][3].update(step=5750))
        rows["ROW_VALUE "] = edit((14, 202), lambda r: r["trace"][2].update(f_am_top=True))
        rows["ROW_STEPS  "] = edit((14, 202), lambda r: r["trace"].insert(3, dict(r["trace"][3])))
        for code, r in rows.items():
            rc, out, _ = self.go(r)
            self.assertEqual((rc, out), (2, f"TECH_ERROR {code.strip()}\n"))
        for odd in ("1e400", "-1e400", "-0.1", "1.5", '"0.5881"', "null", "[0.5]"):
            r = recs()
            r[14, 202] = json.dumps(edit((14, 202), lambda x: x["trace"][2].update(f_am_top="odd"))[14, 202]).replace('"odd"', odd).encode()
            self.assertEqual(self.go(r)[:2], (2, "TECH_ERROR ROW_VALUE\n"), odd)
        for odd in (b"[]", b"3", b"\xff"):                                       # not a receipt at all
            r = recs()
            r[14, 202] = odd
            rc, out, _ = self.go(r)
            self.assertEqual((rc, out.split()[0], len(out.split())), (2, "TECH_ERROR", 2), odd)
        bad = recs()
        bad[14, 202] = json.dumps(bad[14, 202]).replace("0.5881}", "NaN}").encode()
        self.assertEqual(self.go(bad)[1], "TECH_ERROR RECEIPT_JSON\n")
        bad[14, 202] = b'{"seed": 202, "seed": 202}'
        self.assertEqual(self.go(bad)[1], "TECH_ERROR RECEIPT_JSON\n")
        self.assertEqual(self.go(recs(), pin="1" * 64)[1], "TECH_ERROR RECEIPT_SHA256\n")
        self.assertEqual(self.go(recs(), listed="0" * 64 + "  other.json\n")[1], "TECH_ERROR RETURN_LIST\n")

    def test_seal_and_folder(self):
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            self.assertEqual(w.run(reg="2" * 64), (2, "TECH_ERROR REGISTRATION_SHA256\n"))
            self.assertEqual(w.run()[0], 0)
            self.assertEqual(w.run(), (2, "TECH_ERROR OUT_FOLDER\n"))            # a result is never written over


class Text(unittest.TestCase):
    def test_pin_and_names_come_from_the_w1h_tool(self):
        """The pins and arm names are those of the frozen W1H tool (its text; no receipt is opened)."""
        text = (REPO / "scripts/suyoung_3d_wave1h.py").read_text(encoding="utf-8")
        self.assertIn(m._pin_202(REPO), text)
        self.assertTrue(m._pin_202(REPO).startswith("57e6301d"))
        self.assertIn(m.ARMS[12, 101][1], text)
        for (_c, _s), (rel, _sha, _end) in m.ARMS.items():
            self.assertIn(Path(rel).stem, text)

    def test_registration_says_what_the_tool_does(self):
        doc = (REPO / m.REGISTRATION).read_text(encoding="utf-8")
        for needle in ("0.05", "300/990", "600/1155", "600/990", "900/1155", "900/990", "THROUGHOUT", "MOVES", "UNDECIDED", "KNIFE_EDGE",
                       "MOVES_ABOVE_GATE", "CONTROL_OVER_GATE", "SCIENTIFIC_HOLD", "DEVELOPMENT_DATA_ONLY", "scripts/suyoung_3d_w1h_hold_check.py"):
            self.assertIn(needle, doc)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
