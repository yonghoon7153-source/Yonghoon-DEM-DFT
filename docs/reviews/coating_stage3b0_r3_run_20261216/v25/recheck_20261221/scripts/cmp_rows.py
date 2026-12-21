"""Compare two probe outputs row by row (tag {json}); prints SAME/DIFF with the class tuple of each version."""
import json, sys


def load(p):
    rows = {}
    for line in open(p, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.startswith("# ") or ' {"' not in line:
            continue
        i = line.index(' {"')
        rows[line[:i]] = json.loads(line[i + 1:])
    return rows


keys = sys.argv[3].split(",") if len(sys.argv) > 3 else ["a1", "a2", "final", "det", "verdict", "verify_rc"]
a, b = load(sys.argv[1]), load(sys.argv[2])
for k, vb in b.items():
    va = a.get(k)
    f = lambda v: None if v is None else tuple(json.dumps(v.get(x)) for x in keys)
    print(("SAME " if f(va) == f(vb) else "DIFF ") + k, "| v24", f(va), "| v25", f(vb))
