"""stdlib only — reads C4-A ROWS_A.json (our own committed evidence) and prints cost / termination / error statistics.
Usage: /usr/bin/python3.11 -I rows_stats.py <ROWS_A.json>
No repository code is imported. No raw data (xlsx / util) is opened."""
import json
import statistics
import sys
from collections import Counter, defaultdict

rows = json.load(open(sys.argv[1], encoding="utf-8"))["rows"]
print("n_rows", len(rows))
print("keys(first)", sorted(rows[0].keys()))

term = Counter(r.get("termination") for r in rows)
print("termination", dict(term))
st = Counter((r.get("termination"), r.get("status"), (r.get("message") or "")[:80]) for r in rows)
print("termination x status x message:")
for k, v in st.most_common():
    print("   ", v, k)
wit = Counter(r.get("witness") for r in rows)
print("witness", dict(wit))
fc = Counter((r.get("witness"), r.get("feasibility_class")) for r in rows)
print("witness x feasibility_class", dict(fc))

# error rows
err = [r for r in rows if r.get("termination") == "solver_error"]
print("solver_error rows", len(err))
ek = Counter()
for r in err:
    e = r.get("error") or {}
    ek[(e.get("kind"), e.get("origin"), e.get("stage"), e.get("type"), (e.get("message") or "")[:90], tuple(e.get("traceback") or []))] += 1
for k, v in ek.most_common():
    print("   ", v, k)
by_unit = Counter(r["unit"] for r in err)
print("error rows by unit:", len(by_unit))
for u in sorted(by_unit, key=lambda s: (s.split("|")[0], s.split("|")[1], int(s.split("|")[2]))):
    print("   ", u, by_unit[u])
print("objective x region of error rows", dict(Counter((r["objective"], r["region"]) for r in err)))
ne = Counter(r.get("n_eval") for r in err)
print("n_eval of error rows", sorted(ne.items()))
print("error rows per seed", dict(Counter(r.get("seed") for r in err)))

# cost by objective x region (all rows, and non-error rows)
groups = defaultdict(list)
for r in rows:
    groups[(r["objective"], r["region"])].append(r)
print("\nper objective x region: n · wall sum · wall median · wall max · n_eval sum · n_eval mean (non-error) · ms/eval (non-error)")
tot_wall = 0.0
tot_eval = 0
for k in sorted(groups):
    g = groups[k]
    w = [float(r["wall"]) for r in g]
    ok = [r for r in g if r.get("termination") != "solver_error"]
    nev = [int(r["n_eval"]) for r in ok]
    wok = [float(r["wall"]) for r in ok]
    tot_wall += sum(w)
    tot_eval += sum(int(r["n_eval"]) for r in g)
    print("   ", k, len(g), round(sum(w), 3), round(statistics.median(w), 4), round(max(w), 3), sum(int(r["n_eval"]) for r in g),
          round(statistics.mean(nev), 1) if nev else None, round(1000 * sum(wok) / sum(nev), 4) if nev else None,
          "n_err", len(g) - len(ok))
print("total wall (sum of run walls)", round(tot_wall, 3), "total n_eval", tot_eval, "ms/eval overall", round(1000 * tot_wall / tot_eval, 4))
werr = [float(r["wall"]) for r in err]
if werr:
    print("error rows wall sum", round(sum(werr), 3), "median", round(statistics.median(werr), 4), "max", round(max(werr), 4))
nev_all = [int(r["n_eval"]) for r in rows if r.get("termination") != "solver_error"]
print("n_eval (non-error) min/median/max", min(nev_all), statistics.median(nev_all), max(nev_all), "count==2000", sum(1 for v in nev_all if v >= 2000))
print("budget rows", sum(1 for r in rows if r.get("termination") == "budget"))
# warnings captured in rows
wt = [int(r.get("warnings_n_total") or 0) for r in rows]
print("row warnings_n_total sum", sum(wt), "per row mean", round(sum(wt) / len(wt), 2))
# nonfinite
print("rows with n_nonfinite>0", sum(1 for r in rows if (r.get("n_nonfinite") or 0) > 0), "sum n_nonfinite", sum(int(r.get("n_nonfinite") or 0) for r in rows))
# n_out labels
print("n_out_PE>0 rows", sum(1 for r in rows if isinstance(r.get("n_out_PE"), int) and r["n_out_PE"] > 0),
      "n_out_NE>0 rows", sum(1 for r in rows if isinstance(r.get("n_out_NE"), int) and r["n_out_NE"] > 0))
# units valid counts for error units
vu = defaultdict(lambda: [0, 0])
for r in rows:
    vu[r["unit"]][0] += 1
    vu[r["unit"]][1] += int(r.get("witness") == "valid")
mins = sorted(((v[1], u) for u, v in vu.items()))[:8]
print("units with fewest valid witnesses", mins)
print("valid witnesses per unit (error units)", sorted((u, vu[u][1]) for u in by_unit)[:30])
