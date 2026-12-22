"""PA7-10, column by column: each column of the three kinds of CSV that leave is put wrong in two ways.  Does a test see it?

    python3 column_check.py

stuck = the column has one and the same value in every file.  swapped = the column has changed places with the next one.
Only a column that really has one value in every file that leaves (a limit, a unit rule, "GO") may go unseen when it is stuck.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SCRIPTS = str(Path(__file__).resolve().parents[4] / "scripts")
DRIVER = '''
import sys, unittest
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import req04_weak_boundary as w
cols, col, how = {"faces": w.COPY_COLUMNS, "table": w.OUT_TABLE_COLUMNS, "verdicts": w.VERDICT_COLUMNS}[sys.argv[2]], sys.argv[3], sys.argv[4]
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
for case in (t.TestFiles, t.TestPackage):          # A101 hands blank cells to the writer itself: left out, it would "see" everything
    suite.addTests(case(n) for n in find.getTestCaseNames(case) if not n.startswith("test_A101"))
sys.exit(0 if unittest.TextTestRunner(verbosity=0, failfast=True, stream=open("/dev/null", "w")).run(suite).wasSuccessful() else 1)
'''

if __name__ == "__main__":
    sys.path.insert(0, SCRIPTS)
    import req04_weak_boundary as wb
    jobs = [(kind, col, how) for kind, cols in (("faces", wb.COPY_COLUMNS), ("table", wb.OUT_TABLE_COLUMNS), ("verdicts", wb.VERDICT_COLUMNS))
            for col in cols for how in ("stuck", "swapped")]
    with ThreadPoolExecutor(4) as pool:
        codes = list(pool.map(lambda j: subprocess.run([sys.executable, "-B", "-c", DRIVER, SCRIPTS, *j], stderr=subprocess.DEVNULL).returncode, jobs))
    for how in ("stuck", "swapped"):
        mine = [(j, c) for j, c in zip(jobs, codes) if j[2] == how]
        print(f"{how}: {sum(c != 0 for _j, c in mine)} of {len(mine)} seen | not seen:", ", ".join(f"{j[0]}/{j[1]}" for j, c in mine if c == 0) or "none")
