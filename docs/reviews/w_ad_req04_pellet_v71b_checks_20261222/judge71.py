#!/usr/bin/env python3
"""The module against the text as it stands after PA71 (`oracle71b`): verdict and reason names of all eight cells of the bed.

    judge71.py single part n · judge71.py random SEED SECONDS · judge71.py released SECONDS part n      (released = every pair of out/pairs_*.json)
"""
import glob, json, random, sys, time
from collections import Counter
from atk import *
import oracle71b as oracle
from q1_defects import catalogue
from q1c_pairs import extra
from pairs71 import more, aslist
wb.check_run = __import__("q1c_pairs")._real
D = {**catalogue(), **extra(), **more()}
PLACES = {("cmp" if k[0] != "main" else "W" + k[3]): k for k in BEDKEYS}


def both(runs):
    rows = [r for v in runs.values() for r in aslist(v)]
    mod = {(c.key, c.state): (c.verdict, set(c.why)) for c in wb.decide(PLAN, rows, TESTS) if c.key[1:3] == BED}
    txt = {k: v for k, v in oracle.verdicts(rows, t.SEEDS, TESTS, 8).items() if k[0][1:3] == BED}
    out = {}
    for k in txt:
        if mod[k] != txt[k]:
            out[k] = "LEAVES" if mod[k][0] == "GO" else "STAYS" if txt[k][0] == "GO" else "word" if mod[k][0] != txt[k][0] else "reasons"
    return mod, txt, out


def show(tag, mod, txt, out):
    k = next(iter(out))
    print(f"{out[k]:8s} {tag} | {short(k)}: module {mod[k][0]} {sorted(mod[k][1])} / text {txt[k][0]} {sorted(txt[k][1])}")


base, tally = bed(), Counter()
if sys.argv[1] == "single":
    todo = [(n, k) for n in D for k in BEDKEYS][int(sys.argv[2])::int(sys.argv[3])]
    for name, key in todo:
        mod, txt, out = both({**base, key: D[name](base[key])})
        tally["n"] += 1
        for kind in set(out.values()): tally[kind] += 1
        if out: show(f"{name} in {short((key, HOLDS[0])).split('@')[0]}", mod, txt, out)
elif sys.argv[1] == "random":
    rng, t0, seen = random.Random(int(sys.argv[2])), time.time(), set()
    while time.time() - t0 < float(sys.argv[3]):
        runs, tag = dict(base), []
        for _ in range(rng.choice((2, 2, 3, 3, 4))):
            name, key = rng.choice(list(D)), rng.choice(BEDKEYS)
            if runs[key] is None or isinstance(runs[key], list):
                continue
            try:
                runs[key] = D[name](runs[key])
            except Exception:                                  # noqa: BLE001
                continue
            tag.append(f"{name}@{short((key, HOLDS[0])).split('@')[0]}")
        mod, txt, out = both(runs)
        tally["n"] += 1
        for kind in set(out.values()): tally[kind] += 1
        if out:
            k = next(iter(out)); sig = (out[k], tuple(sorted(mod[k][1] ^ txt[k][1])))
            if sig not in seen: seen.add(sig); show(" + ".join(tag), mod, txt, out)
else:
    todo, t0 = [], time.time()
    for f in sorted(glob.glob("out/pairs_*.json")):
        todo += json.load(open(f))["rows"]
    mine = todo[int(sys.argv[3])::int(sys.argv[4])]
    for why, p, q, how, a, b, *_ in mine:
        if time.time() - t0 > float(sys.argv[2]):
            break
        ka, kb = PLACES[a], PLACES[b]
        first = D[p](base[ka])
        runs = {**base, ka: [x for r in aslist(first) for x in aslist(D[q](r))]} if how == "same run" else {**base, ka: first, kb: D[q](base[kb])}
        mod, txt, out = both(runs)
        tally["judged"] += 1; tally[why] += 1
        for kind in set(out.values()): tally["text: " + kind] += 1; tally[f"{why} · {kind}"] += 1
        if out: show(f"{why}: {p}@{a} + {q}@{b}", mod, txt, out)
    print("of", len(mine), "released in all", len(todo))
print(dict(tally))
