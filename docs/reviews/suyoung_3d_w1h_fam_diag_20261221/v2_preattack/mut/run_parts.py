"""run_parts.py <dir with check_v2.py + rules> <parts e.g. acdef> -> prints the parts' output; exit 1 if any FAIL"""
import sys, os, time
d, parts = sys.argv[1], sys.argv[2]
sys.argv = ["check_v2.py", "v2"]; sys.dont_write_bytecode = True; sys.path.insert(0, d)
import check_v2 as k
t = {}
for p in parts:
    s = time.time(); getattr(k, "part_" + p)(); t[p] = time.time() - s
print("tally", k.tally)
print("time " + " ".join("%s %.1f" % x for x in t.items()), file=sys.stderr)
sys.exit(1 if k.tally["FAIL"] else 0)
