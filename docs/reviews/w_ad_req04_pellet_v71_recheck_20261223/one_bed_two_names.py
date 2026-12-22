"""One saved bed read under two names (another seed, or another fabrication pressure): does the module see it?"""
import sys
from collections import Counter
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1] + "/scripts")
import test_req04_weak_boundary as t, req04_weak_boundary as wb
def fresh(r, tag):                                             # the runs were really run twice: the dumps are other files (last digits), so their fingerprints differ
    r = r._replace(S3_dump_sha256=t.sha(tag + "S3"))
    for s in wb.HOLDS:
        r = t.with_hold(r, s, dump_sha256=t.sha(tag + s))
    return r
def show(name, runs):
    p = wb.package(t.PLAN, list(runs.values()), t.TESTS)
    rows = t.read_csv(p.files["verdicts.csv"])[1]
    by = {}
    for r in rows:
        by.setdefault((r["P_fab_MPa"], r["seed"]), Counter())[r["verdict"]] += 1
    print(name, "| files", len(p.files) - 1, "| n_bed_GO", sorted({r["n_bed_GO"] for r in rows}), "|", {k: dict(v) for k, v in by.items() if set(v) != {"GO"}})
runs = t.campaign()
show("clean", runs)
for a, b in ((("10", "211"), ("10", "223")), (("10", "211"), ("100", "307"))):
    new = dict(runs)
    for k in runs:
        if k[1:3] == b:
            src = runs[k[0], a[0], a[1], k[3]]
            new[k] = fresh(src._replace(P_fab_MPa=b[0], seed=b[1]), "again" + str(k))
    show(f"bed {a} stands in for {b}", new)
