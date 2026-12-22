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
            "nonfinite_count": 0, "f_am_top_hold_end": END[cells, seed] / 10000}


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
        self.arms = {k: (rel, sha[k] if k == (12, 101) else s, end, hashlib.sha1(b"blob %d\0" % len(blobs[k]) + blobs[k]).hexdigest())
                     for k, (rel, s, end, _blob) in m.ARMS.items()}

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
        cases = [[*c, c[rng.randrange(4)], F(581, 10000)] for c in itertools.product(vals, repeat=4)]
        cases += [[F(rng.randint(-2000, 2000), 10000) for _ in range(5)] + [F(581, 10000)] for _ in range(4000)]
        self.assertEqual({len(d) for d in cases}, {len(m.TIMES)})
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

    def test_moves_says_no_more_than_its_condition(self):
        """agy W1HHCA-01: MOVES also comes out when only the first time is low and the rest is flat at the end's value, and when
        the last rows change once; the registration may not read an unusable end value or a repeated motion into it."""
        for mid in ([5300, 5200, 5881, 5881], [5300, 5300, 5300, 5300]):
            self.assertEqual(self.go(recs(c14s202=mid))[2]["answer"], "MOVES")
        doc = (REPO / m.REGISTRATION).read_text(encoding="utf-8")
        for gone in ("끝 한 순간의 값으로는 문턱을 가를 수 없다", "오르내림", "모든 프레임의 평균**으로 바꿀지"):
            self.assertNotIn(gone, doc)

    def test_the_result_names_what_was_read(self):
        doc = self.go(recs())[2]
        self.assertEqual(sorted(doc["inputs"]), ["12c_s101", "12c_s202", "14c_s101", "14c_s202", "SHA256SUMS.txt"])
        for k, r in recs().items():
            data = json.dumps(r).encode()
            self.assertEqual(doc["inputs"][f"{k[0]}c_s{k[1]}"], {"sha256": hashlib.sha256(data).hexdigest(), "git_object_id":
                             hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()})

    def test_control_only_adds_a_tag(self):
        """s101: a spread of the gate, or a difference of the gate at one time (its end is -0.0020, so the spread may be less)."""
        for mid, tags in (([8078, 8078, 7000, 8078], ["CONTROL_OVER_GATE"]), ([8078, 8078, 7590, 8078], ["CONTROL_OVER_GATE"]),
                          ([8078, 8078, 7800, 8078], [])):
            rc, _out, doc = self.go(recs(c14s202=flat(14, 202), c14s101=mid))
            self.assertEqual((rc, doc["answer"], doc["tags"]), (0, "THROUGHOUT", tags), mid)

    def test_throughout_says_when_it_moved_as_well(self):
        rc, _out, doc = self.go(recs(c14s202=[6900, 6900, 6900, 6900]))
        self.assertEqual((rc, doc["answer"], doc["tags"]), (0, "THROUGHOUT", ["MOVES_ABOVE_GATE"]))

    def test_the_range_begins_at_ten_thirty_thirds(self):
        """Codex HC-P101: the range is [10/33, 1], not '30 %' - just before 10/33 the line to the first row still counts, and
        two sets differ in their answer between the two readings.  The first row (2 %) decides nothing here."""
        self.assertEqual(m.TIMES[0], F(10, 33))
        for b, want in ((5820, "THROUGHOUT"), (5391, "UNDECIDED")):
            for first in (8100, 5300, 0):
                doc = self.go(recs(c12s202=[first, 5300, 5300, 5300], c14s202=[b] * 4))[2]
                self.assertEqual(doc["answer"], want)
            at30 = m.at([b] * 4 + [5881], 14, F(3, 10)) - m.at([8100, 5300, 5300, 5300, 5300], 12, F(3, 10))
            self.assertLess(at30, F(1, 20))     # what a range from 30 % would have added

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
        for odd in ("1e400", "-1e400", "1e-400", "-0.1", "1.5", "0.57999999999999999", "0.58000000000000000001", '"0.5881"', "null", "[0.5]"):
            r = recs()
            r[14, 202] = json.dumps(edit((14, 202), lambda x: x["trace"][2].update(f_am_top="odd"))[14, 202]).replace('"odd"', odd).encode()
            code = "RECEIPT_JSON" if "e400" in odd or "e-400" in odd else "ROW_VALUE"     # no such number is read at all
            self.assertEqual(self.go(r)[:2], (2, f"TECH_ERROR {code}\n"), odd)
        for key, val, code in (("seed", "202.0", "ARM_IDENTITY"), ("seed", "202.00000000000000000001", "ARM_IDENTITY"),
                               ("cells_per_d_se", "14.0", "ARM_IDENTITY"), ("steps_hold", "1155.0", "HOLD_STEPS"),
                               ("steps_load", "5000.0", "HOLD_STEPS"), ("f_am_top_hold_end", "0.58810000000000000001", "END_VALUE ROW_VALUE"),
                               ("unused", "1e999999999999999999999", "RECEIPT_JSON"), ("unused", "1e400", "RECEIPT_JSON"),
                               ("steps_load", "-19", "HOLD_STEPS"), ("steps_load", "true", "HOLD_STEPS"),
                               ("nonfinite_count", "999", "NONFINITE_COUNT"), ("nonfinite_count", "0.0", "NONFINITE_COUNT"),
                               ("trace", "{}", "TRACE_FORM"), ("trace", "[3]", "TRACE_FORM")):
            r = recs()
            r[14, 202] = json.dumps({**r[14, 202], key: "odd"}).replace('"odd"', val).encode()
            rc, out, _ = self.go(r)
            self.assertEqual((rc, out.split()[0], out.split()[1] in code.split()), (2, "TECH_ERROR", True), (key, val, out))
        r = recs()
        r[14, 202] = json.dumps(edit((14, 202), lambda x: x["trace"][3].update(step="odd"))[14, 202]).replace('"odd"', "5600.0").encode()
        self.assertEqual(self.go(r)[1], "TECH_ERROR ROW_STEPS\n")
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

    def test_the_list_and_the_object_ids(self):
        """Codex HC-P301: only the exact name (or ./name) of the list counts, and a receipt replaced together with its list
        line is still another file."""
        name = m.ARMS[14, 202][0][len(m.W1H) + 1:]
        for wrong in ("../" + name, "/" + name, "././" + name, name + " ", "x/" + name):
            with tempfile.TemporaryDirectory() as td:
                w = World(td, recs())
                p = w.root / m.W1H / "SHA256SUMS.txt"
                p.write_text(p.read_text().replace(name, wrong))
                self.assertEqual(w.run(), (2, "TECH_ERROR RETURN_LIST\n"), wrong)
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            p = w.root / m.W1H / "SHA256SUMS.txt"
            p.write_text(p.read_text().replace(name, "./" + name))
            self.assertEqual(w.run()[0], 0)
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            other = json.dumps(receipt(14, 202, [5300] * 4)).encode()
            old = hashlib.sha256((w.root / m.ARMS[14, 202][0]).read_bytes()).hexdigest()
            (w.root / m.ARMS[14, 202][0]).write_bytes(other)
            p = w.root / m.W1H / "SHA256SUMS.txt"
            p.write_text(p.read_text().replace(old, hashlib.sha256(other).hexdigest()))
            self.assertEqual(w.run(), (2, "TECH_ERROR RECEIPT_OBJECT_ID\n"))

    def test_a_result_that_cannot_be_stored(self):
        """Codex HC-P302: a fixed code, no value, nothing half-written."""
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            (w.root / "file").write_text("x")
            old, m.ARMS = m.ARMS, w.arms
            said = io.StringIO()
            try:
                with contextlib.redirect_stdout(said):
                    rc = m.main(["--root", str(w.root), "--registration-sha256", w.reg, "--out", str(w.root / "file" / "out")])
            finally:
                m.ARMS = old
            self.assertEqual((rc, said.getvalue()), (2, "TECH_ERROR OUTPUT_IO\n"))
            self.assertEqual(w.run()[0], 0)
            self.assertEqual(sorted(x.name for x in w.root.iterdir()), ["docs", "file", "out", "scripts"])

    def test_seal_and_folder(self):
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            self.assertEqual(w.run(reg="2" * 64), (2, "TECH_ERROR REGISTRATION_SHA256\n"))
            self.assertEqual(w.run()[0], 0)
            self.assertEqual(w.run(), (2, "TECH_ERROR OUT_FOLDER\n"))            # a result is never written over
        with tempfile.TemporaryDirectory() as td:
            w = World(td, recs())
            (w.root / "out").symlink_to(w.root / "nowhere")
            self.assertEqual(w.run(), (2, "TECH_ERROR OUT_FOLDER\n"))


class Text(unittest.TestCase):
    def test_pin_and_names_come_from_the_w1h_tool(self):
        """The pins and arm names are those of the frozen W1H tool (its text; no receipt is opened)."""
        text = (REPO / "scripts/suyoung_3d_wave1h.py").read_text(encoding="utf-8")
        self.assertIn(m._pin_202(REPO), text)
        self.assertTrue(m._pin_202(REPO).startswith("57e6301d"))
        self.assertIn(m.ARMS[12, 101][1], text)
        for (_c, _s), (rel, _sha, _end, _blob) in m.ARMS.items():
            self.assertIn(Path(rel).stem, text)

    def test_registration_says_what_the_tool_does(self):
        doc = (REPO / m.REGISTRATION).read_text(encoding="utf-8")
        self.assertNotIn("30 % 부터", doc)
        for needle in ("10/33", "RECEIPT_OBJECT_ID", "0.05", "300/990", "600/1155", "600/990", "900/1155", "900/990", "THROUGHOUT", "MOVES", "UNDECIDED", "KNIFE_EDGE",
                       "MOVES_ABOVE_GATE", "CONTROL_OVER_GATE", "SCIENTIFIC_HOLD", "DEVELOPMENT_DATA_ONLY", "scripts/suyoung_3d_w1h_hold_check.py"):
            self.assertIn(needle, doc)


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
