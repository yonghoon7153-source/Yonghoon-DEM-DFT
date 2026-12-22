"""My own check of the three Codex P1 counterexamples on v7.1 (synthetic beds of the official test module, own expectations)."""
import csv, io, sys, math, itertools
from collections import Counter
from fractions import Fraction as F
root = sys.argv[1]; sys.dont_write_bytecode = True; sys.path.insert(0, root + "/scripts")
import test_req04_weak_boundary as t, req04_weak_boundary as w
S, T = "hold_2p5", "hold_3p0"
C, M, M2 = ("comp_fixed025", "10", "211", "0.11"), ("main", "10", "211", "0.56"), ("main", "10", "211", "0.28")
bed = {k: r for k, r in t.campaign().items() if k[1:3] == ("10", "211")}
rows = lambda b: list(csv.DictReader(io.StringIO(b.decode("utf8"))))
def cells(p):
    return Counter(r["verdict"] for r in rows(p.files["verdicts.csv"]) if r["seed"] == "211" and "run_missing" not in r["reasons"])
bad = []
def want(name, got, exp):
    print(("ok   " if got == exp else "WRONG"), name, got); bad.extend([] if got == exp else [name])
# 1. a known W excess must stop the whole bed whatever else is unread; without an excess an unread boundary bond must not
for v36, missing in itertools.product(("0.9", "0.9040004", "0.904000401", "1.0"), (False, True)):
    f = dict(bed[M].holds[S].forces); f[36] = f[36][:1] + (v36,) + f[36][2:]
    if missing: f[37] = f[37][:1] + (None,) + f[37][2:]
    p = w.package(t.PLAN, list({**bed, M: t.with_hold(bed[M], S, forces=f)}.values()), t.TESTS)
    exceeds = (F(v36) - F("0.9")) * 200 > F("0.80008")
    want(f"W check Fs36={v36} other bond unread={missing}", (dict(cells(p)), len(p.files) - 1), ({"HOLD": 8}, 0) if exceeds else ({"GO": 8}, 24))
# 2. percentages: three significant digits, positive never 0, not-all never 100
for a, b, exp in ((1, 5001, "0.0200"), (1, 2112, "0.0473"), (0, 7, "0"), (7, 7, "100"), (31, 36, "86.1"), (2111, 2112, "99.95"), (1, 10**9, "0.000000100")):
    got = w._percent(F(a), F(b)); num = float(got.replace("%", ""))
    want(f"percent {a}/{b} -> {got}", (num == 0, num == 100, abs(num - 100 * a / b) <= 0.0051 * max(100 * a / b, 1e-300)), (a == 0, a == b, True))
# 3. two histories that differ only inside the held-back cell: every file that leaves must be the same, byte for byte
outs = []
for step in (15400, 15500):
    r = bed[C]._replace(breaks=((34, step), (35, 25700)))
    f = {b.bond_id: (None, "0.4", "0.02", "0.01") for b in r.bonds if b.bond_id != 34 or step > 15400}
    p = w.package(t.PLAN, list({**bed, C: t.with_hold(r, S, forces=f)}.values()), t.TESTS); outs.append(p)
v = [next(r for r in rows(p.files["verdicts.csv"]) if (r["arm"], r["P_fab_MPa"], r["seed"], r["W_Jm2"], r["state"]) == C + (S,)) for p in outs]
want("held-back cell is HOLD in both", [x["verdict"] for x in v], ["HOLD", "HOLD"])
want("all outgoing files byte-identical", outs[0].files == outs[1].files, True)
want("columns of verdicts.csv", list(v[0])[:9] + ["..."] + [c for c in v[0] if "count" in c or "n_bond" in c], ["run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "state", "P_op_MPa", "verdict", "reasons", "..."])
print("reasons shown:", v[0]["reasons"])
print("WRONG:", bad or "none"); sys.exit(bool(bad))
