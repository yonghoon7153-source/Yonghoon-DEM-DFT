"""stdlib only — solver_error pattern across units in C4-A ROWS_A.json (our own committed evidence).
Usage: /usr/bin/python3.11 -I err_pattern.py <ROWS_A.json>"""
import json
import sys
from collections import Counter, defaultdict

rows = json.load(open(sys.argv[1], encoding="utf-8"))["rows"]
err_by_unit = defaultdict(dict)
all_by_unit = defaultdict(dict)
for r in rows:
    all_by_unit[r["unit"]][r["run_id"]] = r
    if r.get("termination") == "solver_error":
        err_by_unit[r["unit"]][r["run_id"]] = r
units = sorted(err_by_unit)
sets = {u: set(err_by_unit[u]) for u in units}
common = set.intersection(*sets.values())
union = set.union(*sets.values())
print("units with errors", len(units), "common run_ids", len(common), "union", len(union))
extra = {u: sorted(sets[u] - common) for u in units}
print("per-unit extra (beyond common):", {u: (len(v), v) for u, v in extra.items() if v})
# same error line per common run_id across units?
line_of = lambda r: [t for t in (r["error"].get("traceback") or []) if t.startswith("util_LFP.py")][0]
cons_line = sum(1 for rid in common if len({line_of(err_by_unit[u][rid]) for u in units}) == 1)
cons_neval = sum(1 for rid in common if len({err_by_unit[u][rid]["n_eval"] for u in units}) == 1)
print("common run_ids with identical util line across 22 units", cons_line, "/", len(common))
print("common run_ids with identical n_eval across 22 units", cons_neval, "/", len(common))
# n_eval distribution of common set (taking first unit)
u0 = units[0]
print("n_eval of common set (unit %s)" % u0, sorted(Counter(err_by_unit[u0][rid]["n_eval"] for rid in common).items()))
print("util line of common set", dict(Counter(line_of(err_by_unit[u0][rid]) for rid in common)))
# extra rows details
for u, v in extra.items():
    for rid in v:
        r = err_by_unit[u][rid]
        print("  extra", u, rid, "n_eval", r["n_eval"], line_of(r))
# A1 vs A2 per cell: same run_ids?
for c in range(11):
    a1, a2 = sets.get(f"J_V|A1|{c}", set()), sets.get(f"J_V|A2|{c}", set())
    if a1 != a2:
        print("  cell", c, "A1 only", sorted(a1 - a2), "A2 only", sorted(a2 - a1))
# x0 features of the n_eval == 1 errors (x0 itself fails)
first = sorted(rid for rid in common if err_by_unit[u0][rid]["n_eval"] == 1)
print("run_ids failing at first evaluation (x0):", len(first), first)
def feat(x):
    mP, mN, dP, dN = x
    return {"mP": round(mP, 3), "mN": round(mN, 3), "dP": round(dP, 3), "dN": round(dN, 3), "dP-dN": round(dP - dN, 3)}
for rid in first[:16]:
    print("   x0", rid, feat(err_by_unit[u0][rid]["x0"]))
# compare simple coordinate summaries for x0 of: first-eval errors vs. never-error runs (in same unit)
never = [all_by_unit[u0][rid] for rid in all_by_unit[u0] if rid not in union]
fx = [err_by_unit[u0][rid]["x0"] for rid in first]
nx = [r["x0"] for r in never]
for j, n in enumerate(("m_P", "m_N", "d_P", "d_N")):
    print("  coord", n, "first-eval-error x0 range", round(min(v[j] for v in fx), 3), round(max(v[j] for v in fx), 3),
          "| never-error x0 range", round(min(v[j] for v in nx), 3), round(max(v[j] for v in nx), 3))
print("never-error runs in", u0, len(never))
# J_V A0: errors?
print("J_V|A0 error rows", sum(1 for r in rows if r["unit"].startswith("J_V|A0") and r.get("termination") == "solver_error"))
# valid witness value best in error units vs A0 (record only — not a result summary; we print nothing about J values)
