"""Every column of every file of v7.1 put wrong in two ways (frozen to one value, exchanged with the next column).  Does a test see it?

    python3 column_check_v71.py verdicts|inside|faces|table [first [last]]     # numbers of the columns, both ends included

The check of docs/reviews/w_ad_req04_pellet_v7_preattack_20261222/after_fix/column_check.py with the list that stays inside added.
stuck = the column has one and the same value in every file · swapped = the column has changed places with the next one.
Only a column that really has one value in every file (a limit, a unit rule, "GO") may go unseen when it is stuck.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = str(Path(__file__).resolve().parents[3] / "scripts")
KINDS = {"faces": "COPY_COLUMNS", "table": "OUT_TABLE_COLUMNS", "verdicts": "VERDICT_COLUMNS", "inside": "INSIDE_VERDICT_COLUMNS"}
DRIVER = '''
import sys, unittest
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import req04_weak_boundary as w
cols, col, how, kind = getattr(w, sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
write, first, after = w._csv, {}, cols[(cols.index(col) + 1) % len(cols)]
def wrong(columns, rows):
    rows = [dict(r) for r in rows]
    if columns is cols:
        for r in rows:
            if how == "stuck":
                r[col] = first.setdefault(col, r.get(col, ""))
            else:
                r[col], r[after] = r.get(after, ""), r.get(col, "")
    return write(columns, rows)
w._csv = wrong
import test_req04_weak_boundary as t
suite, find = unittest.TestSuite(), unittest.TestLoader()
for case in (t.TestFiles, t.TestPackage) + ((t.TestV71,) if kind == "inside" else ()):          # A101 hands blank cells to the writer itself: left out, it would "see" everything; so would the one digest over all files
    suite.addTests(case(n) for n in find.getTestCaseNames(case) if not n.startswith("test_A101"))
sys.exit(0 if unittest.TextTestRunner(verbosity=0, failfast=True, stream=open("/dev/null", "w")).run(suite).wasSuccessful() else 1)
'''

if __name__ == "__main__":
    sys.path.insert(0, SCRIPTS)
    sys.dont_write_bytecode = True
    import req04_weak_boundary as wb
    kind = sys.argv[1]
    cols = getattr(wb, KINDS[kind])
    first, last = int(sys.argv[2]) if len(sys.argv) > 2 else 0, min(int(sys.argv[3]) if len(sys.argv) > 3 else len(cols) - 1, len(cols) - 1)
    jobs = [(col, how) for col in cols[first:last + 1] for how in ("stuck", "swapped")]
    with ThreadPoolExecutor(2) as pool:
        codes = list(pool.map(lambda j: subprocess.run([sys.executable, "-B", "-c", DRIVER, SCRIPTS, KINDS[kind], *j, kind], stderr=subprocess.DEVNULL).returncode, jobs))
    for how in ("stuck", "swapped"):
        mine = [(j, c) for j, c in zip(jobs, codes) if j[1] == how]
        print(f"{kind} {first}-{last} of {len(cols) - 1} {how}: {sum(c != 0 for _j, c in mine)} of {len(mine)} seen | not seen:", ", ".join(j[0] for j, c in mine if c == 0) or "none", flush=True)
