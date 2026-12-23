"""The independent reader of section 7-4 (`second_reading.py`, not changed) against v7.2: which of its differences are the rules that v7.2 replaced?

    python3 second_reading_v72.py TREE SEED BEDS [none | half | both]

none  the reader as it is (it knows the rule of v7.1 for a component that only some bonds have)
half  that one rule replaced, in memory: a force component is there for every living bond of a hold or for none; some but not all = a damaged dump = a defect of the run, and for a main run the bed is held (R471C-P101)
both  and the exemption of R471A-P203: a run whose source failed its test and that hands in no force is left out and holds only its own cells
Every replacement has to fit the reader's text exactly once.  The reader shows its first 12 differences; here it says the numbers of all of them as well.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
READER = next(p for p in (HERE.parent / "w_ad_req04_pellet_v71_recheck_20261223/second_reading.py", Path(sys.argv[1]).resolve() / "docs/reviews/w_ad_req04_pellet_v71_recheck_20261223/second_reading.py") if p.exists())
HALF = (("""            if torn or lost or still:
                self.bed.add("not seen")
                continue
""", """            here = [rows[s][b] for b in (live & set(rows[s])) - torn]
            part = any(0 < sum(r[c][1] in ("none", "word") for r in here) < len(here) for c in range(4))
            if part:
                both("HOLD", "a component that only some of the living bonds have")
            if torn or lost or still or part:
                self.bed.add("not seen")
                continue
"""),)
NO_FORCE = (("""            if s not in rows:
                both("HOLD", "forces no table")
                self.bed.add("not seen")
""", """            if not SOURCES[ri.force_source] and (ri.holds[s].forces is None or s in rows and all(len(r) == 4 and all(k == "none" for _v, k in r) for r in rows[s].values())):
                continue
            if s not in rows:
                both("HOLD", "forces no table")
                self.bed.add("not seen")
"""),)
mode = sys.argv.pop(4) if len(sys.argv) > 4 else "both"
text = READER.read_text(encoding="utf-8")
NUMBERS = (("    sys.exit(bool(wrong))\n", "    print('beds that differ:', [n for n, _names, _diff in wrong])\n    sys.exit(bool(wrong))\n"),)
for a, b in {"none": (), "half": HALF, "both": HALF + NO_FORCE}[mode] + NUMBERS:
    assert text.count(a) == 1, (text.count(a), a)
    text = text.replace(a, b)
print(f"reader with [{mode}] on {sys.argv[2:]}:", flush=True)
exec(compile(text, str(READER), "exec"), {"__name__": "__main__", "__file__": str(READER)})
