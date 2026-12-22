#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W1H s202 — was the 12c / 14c difference of the AM load share there during the hold, or only at its last instant?

    python3 scripts/suyoung_3d_w1h_hold_check.py --selftest
    python3 -I -B scripts/suyoung_3d_w1h_hold_check.py --root . --registration-sha256 <sealed sha256> --out <new folder>

Registration: docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md.  Reads only the five hold rows of four stored
receipts (nothing is run).  The W1H verdict (machine SCIENTIFIC_HOLD) does not change whatever comes out.
Until every gate has passed for all four receipts nothing but a fixed code is printed.  Standard library only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys
from decimal import Decimal
from fractions import Fraction as F
from pathlib import Path

REGISTRATION = "docs/reviews/suyoung_3d_w1h_hold_check_20261222/registration.md"
GATE = F(1, 20)                                                # the W1H threshold of |d f_AM| (0.05); no other threshold is used
HOLD_STEPS = {12: 990, 14: 1155}
ROW_STEPS = {12: (20, 300, 600, 900, 990), 14: (20, 300, 600, 900, 1155)}       # end step of each recorded frame, counted from the hold
TIMES = (F(300, 990), F(600, 1155), F(600, 990), F(900, 1155), F(900, 990), F(1))    # every kink of the difference from 10/33 of the hold on, and the end
W1G = "docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"
W1H = "docs/data/suyoung_3d_wave1h_12c14c_20261217/return_420783"
# (cells, seed) -> receipt, sha256 (None = the line of the return list SHA256SUMS.txt), end value (public, four digits), git
# object id of the committed file (taken from the tree listing, no receipt opened): the inputs do not rest on the list alone
ARMS = {
    (12, 101): (W1G + "/out_wave1g/w1g_m3_mu25_v0025_12c_s101.json", "da14847012c407b6539d0cefc63c8f11d35fa1edda5ceac795b8e5daed0cbf8c", 8098,
                "23ae6643c613c35c563826baf026a2f88b17c63d"),
    (14, 101): (W1H + "/out_w1h/w1h_m3_mu25_v0025_14c_s101.json", None, 8078, "cc02948c65a787886f38048a7f5e5817a956359e"),
    (12, 202): (W1G + "/out_wave1g/w1g_m3_mu25_v0025_12c_s202.json", "@W1H_PIN", 5300, "91a06fa53002b76772cfa62048a9d56618288647"),
    (14, 202): (W1H + "/out_w1h/w1h_m3_mu25_v0025_14c_s202.json", None, 5881, "0ce45a1a4974b690bb5c2659a86da1ae15d29d83"),
}
ANSWERS = ("THROUGHOUT", "MOVES", "UNDECIDED")


class Gate(Exception):
    """A gate that did not pass: fixed code only, never a value."""


def _number(text: str) -> Decimal:
    """A number with a point or an exponent, exactly as it is written (never through a float)."""
    d = Decimal(text)
    if d and abs(d.adjusted()) > 300:                              # 1e400 has no place in a receipt, used or not
        raise ValueError("number out of range")
    return d


def _strict(data: bytes):
    def pairs(items):
        out = dict(items)
        if len(out) != len(items):
            raise ValueError("duplicate key")
        return out

    def bad(_):
        raise ValueError("not finite")
    return json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=bad, parse_float=_number)


def digits(x) -> int:
    """A stored four-digit number as an integer of 10^-4; anything else is refused."""
    if isinstance(x, bool) or not isinstance(x, (int, Decimal)) or not 0 <= x <= 1:
        raise Gate("ROW_VALUE")
    n = F(x) * 10000
    if n.denominator != 1:
        raise Gate("ROW_VALUE")
    return int(n)


def whole(x, want: int | None = None) -> bool:
    """A whole number written as one (202, not 202.0), and the wanted one."""
    return type(x) is int and (want is None or x == want)


def hold_rows(rec: dict, cells: int, seed: int, end: int) -> list:
    """The five hold values of one receipt, after its gates."""
    if not whole(rec.get("cells_per_d_se"), cells) or not whole(rec.get("seed"), seed):
        raise Gate("ARM_IDENTITY")
    if not whole(rec.get("nonfinite_count"), 0):
        raise Gate("NONFINITE_COUNT")
    load, trace = rec.get("steps_load"), rec.get("trace")
    if not whole(load) or load <= 0 or not whole(rec.get("steps_hold"), HOLD_STEPS[cells]):
        raise Gate("HOLD_STEPS")
    if not isinstance(trace, list) or not all(isinstance(r, dict) for r in trace):
        raise Gate("TRACE_FORM")
    rows = [r for r in trace if r.get("phase") == "hold_servo"]
    if len(rows) != len(ROW_STEPS[cells]) or not all(whole(r.get("step"), load + s) for r, s in zip(rows, ROW_STEPS[cells])):
        raise Gate("ROW_STEPS")
    vals = [digits(r.get("f_am_top")) for r in rows]
    if vals[-1] != end or digits(rec.get("f_am_top_hold_end")) != end:
        raise Gate("END_VALUE")
    return vals


def at(vals, cells: int, u: F) -> F:
    """The recorded share at the fraction u of the hold (straight line between the two rows around it)."""
    s, t = ROW_STEPS[cells], u * HOLD_STEPS[cells]
    for k in range(len(s) - 1):
        if s[k] <= t <= s[k + 1]:
            w = (t - s[k]) / (s[k + 1] - s[k])
            return ((1 - w) * vals[k] + w * vals[k + 1]) / 10000
    raise Gate("TIME_OUTSIDE")


def differences(v12, v14) -> list:
    return [at(v14, 14, u) - at(v12, 12, u) for u in TIMES]


def answer(d) -> str:
    """One answer for every input, asked in this order (registration section 2)."""
    if min(d) >= GATE:
        return "THROUGHOUT"
    return "MOVES" if max(d) - min(d) >= GATE else "UNDECIDED"


def knife(d) -> bool:
    """Does a safe bound on the rounding of the stored values (half a digit each: 10^-4 in a difference, twice that in the
    spread) reach a border of the rule?  A warning, not a proof that the answer could change: two times that share a row do not
    err independently."""
    e = F(1, 10000)
    lo, spread = min(d), max(d) - min(d)
    return abs(lo - GATE) <= e or (lo < GATE + e and abs(spread - GATE) <= 2 * e)


def evaluate(rows: dict) -> dict:
    d202, d101 = differences(rows[12, 202], rows[14, 202]), differences(rows[12, 101], rows[14, 101])
    tags = []
    if knife(d202):
        tags.append("KNIFE_EDGE")
    if answer(d202) == "THROUGHOUT" and max(d202) - min(d202) >= GATE:
        tags.append("MOVES_ABOVE_GATE")
    if max(d101) - min(d101) >= GATE or max(abs(x) for x in d101) >= GATE:
        tags.append("CONTROL_OVER_GATE")
    return {"answer": answer(d202), "tags": tags, "d_s202": d202, "d_s101": d101}


def listed_sha(sums: str, name: str) -> str:
    """The one line of a sha256sum list with exactly this name (or ./name)."""
    lines = [re.fullmatch(r"([0-9a-f]{64}) [ *](?:\./)?(.+)", ln) for ln in sums.splitlines()]
    hits = [m.group(1) for m in lines if m and m.group(2) == name]
    if len(hits) != 1:
        raise Gate("RETURN_LIST")
    return hits[0]


def read_all(root: Path, arms: dict, pin_202: str) -> tuple:
    """The rows of the four receipts, and what was read: the sha256 and git object id of each, the sha256 of the list."""
    out = {}
    sums = (root / W1H / "SHA256SUMS.txt").read_text(encoding="utf-8")
    read = {"SHA256SUMS.txt": hashlib.sha256(sums.encode("utf-8")).hexdigest()}
    for (cells, seed), (rel, sha, end, blob) in arms.items():
        data = (root / rel).read_bytes()
        want = pin_202 if sha == "@W1H_PIN" else sha or listed_sha(sums, rel[len(W1H) + 1:])
        if hashlib.sha256(data).hexdigest() != want:
            raise Gate("RECEIPT_SHA256")
        if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != blob:
            raise Gate("RECEIPT_OBJECT_ID")
        try:
            rec = _strict(data)
        except (ValueError, ArithmeticError):
            raise Gate("RECEIPT_JSON") from None
        out[cells, seed] = hold_rows(rec, cells, seed, end)
        read[f"{cells}c_s{seed}"] = {"sha256": want, "git_object_id": blob}
    return out, read


def _pin_202(root: Path) -> str:
    """The sealed pin of the 12c s202 receipt as the W1H tool holds it (read as text, not imported)."""
    text = (root / "scripts/suyoung_3d_wave1h.py").read_text(encoding="utf-8")
    part = text.split("WAVE1H_REUSE_12C", 1)[1].split('"seed": 202', 1)[1]
    return part.split('"repo_masked_receipt_sha256": "', 1)[1][:64]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--selftest", action="store_true", help="run scripts/test_suyoung_3d_w1h_hold_check.py")
    ap.add_argument("--root", type=Path, default=Path("."), help="repository root")
    ap.add_argument("--registration-sha256", default="", help="sha256 of the sealed registration")
    ap.add_argument("--out", type=Path, default=None, help="new folder for the result")
    a = ap.parse_args(argv)
    if a.selftest:
        import unittest
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import test_suyoung_3d_w1h_hold_check as t
        return 0 if unittest.main(module=t, argv=[sys.argv[0]], exit=False).result.wasSuccessful() else 1
    try:
        if hashlib.sha256((a.root / REGISTRATION).read_bytes()).hexdigest() != a.registration_sha256:
            raise Gate("REGISTRATION_SHA256")
        if a.out is None or os.path.lexists(a.out):
            raise Gate("OUT_FOLDER")
        rows, read = read_all(a.root, ARMS, _pin_202(a.root))
        res = evaluate(rows)
    except Gate as exc:
        print(f"TECH_ERROR {exc}")
        return 2
    except Exception as exc:  # noqa: BLE001 - anything else stops as well: the type's name only, never its text
        print(f"TECH_ERROR {type(exc).__name__}")
        return 2
    doc = {"label": "W1H_HOLD_CHECK · DEVELOPMENT_DATA_ONLY", "w1h_verdict_changed": False, "registration_sha256": a.registration_sha256,
           "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "inputs": read, "answer": res["answer"], "tags": res["tags"],
           "times": [str(u) for u in TIMES], "d_s202": [str(x) for x in res["d_s202"]], "d_s101": [str(x) for x in res["d_s101"]],
           "rows_e4": {f"{c}c_s{s}": v for (c, s), v in rows.items()}}
    part = a.out.with_name(a.out.name + ".part")     # the result takes its name in one step: whole or not at all
    try:
        part.mkdir(parents=True, exist_ok=True)
        (part / "hold_check.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        part.rename(a.out)
    except OSError:
        shutil.rmtree(part, ignore_errors=True)
        print("TECH_ERROR OUTPUT_IO")
        return 2
    print(f"ANSWER {res['answer']} tags={','.join(res['tags']) or 'none'}")
    for name, d in (("s202", res["d_s202"]), ("s101", res["d_s101"])):
        print(f"14c - 12c {name}: " + "  ".join(f"u={float(u):.3f} {float(x):+.4f}" for u, x in zip(TIMES, d)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
