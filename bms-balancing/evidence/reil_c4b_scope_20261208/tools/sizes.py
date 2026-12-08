"""stdlib only — record sizes in C4-A STORE_A / ROWS_A and Phase B grid counts from the sealed H-array INDEX (our own committed files).
Usage: /usr/bin/python3.11 -I sizes.py <run dir> <H arrays INDEX.json>"""
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

run = Path(sys.argv[1])
rows = json.load(open(run / "ROWS_A.json", encoding="utf-8"))["rows"]
sz = [len(json.dumps(r, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()) for r in rows]
conv = [s for s, r in zip(sz, rows) if r.get("termination") != "solver_error"]
err = [s for s, r in zip(sz, rows) if r.get("termination") == "solver_error"]
print("row bytes (compact) mean all", round(statistics.mean(sz)), "converged", round(statistics.mean(conv)), "error", round(statistics.mean(err)),
      "max", max(sz))
raw = (run / "ROWS_A.json").stat().st_size
print("ROWS_A.json bytes", raw, "per row", round(raw / len(rows)))
store = json.load(open(run / "STORE_A.json", encoding="utf-8"))
print("STORE_A keys", list(store.keys()))
for k, v in store.items():
    b = len(json.dumps(v, ensure_ascii=False).encode())
    print("   ", k, type(v).__name__, (len(v) if hasattr(v, "__len__") else v), b)
print("STORE_A bytes", (run / "STORE_A.json").stat().st_size)

idx = json.load(open(sys.argv[2], encoding="utf-8"))
ents = idx["entries"]
print("INDEX entries", len(ents), "keys", sorted(ents[0].keys()))
gated = {u for u in {e["unit"] for e in ents} if u.startswith("J_Vs|")}
prof = Counter()
sim = Counter()
for e in ents:
    if e["unit"] in gated:
        continue
    if e["stage"] == "profile":
        prof[e["unit"]] += 1
    elif e["stage"] == "simultaneous":
        sim[e["unit"]] += 1
print("profile grid points (55 fit units)", sum(prof.values()), "units", len(prof))
print("simultaneous searches", sum(sim.values()), "units with any", len(sim))
by_kind = defaultdict(lambda: [0, 0, 0])
for u in set(prof) | set(sim):
    o, r, c = u.split("|")
    by_kind[(o, r)][0] += 1
    by_kind[(o, r)][1] += prof[u]
    by_kind[(o, r)][2] += sim[u]
for k in sorted(by_kind):
    n, p, s = by_kind[k]
    print("   ", k, "units", n, "profile points", p, "(per unit %.1f)" % (p / n), "sim searches", s)
sim_none = sorted({e["unit"] for e in ents if e["unit"] not in gated} - set(sim))
print("fit units with no simultaneous label (PRIOR_INCOMPATIBLE both tau)", sim_none)
