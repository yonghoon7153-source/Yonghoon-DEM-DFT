#!/usr/bin/env python3
"""Q1d: the module against the oracle (section 7-4 from the text): every single defect in every run, then random pairs / triples.

usage: q1d_oracle.py single | random SEED N
"""
import random
import sys
import time
from collections import Counter

import oracle
from atk import *
from q1_defects import catalogue


def flat(runs):
    out = []
    for r in runs:
        out += [] if r is None else r if isinstance(r, list) else [r]
    return out


def compare(runs, **kw):
    mod = {(c.key, c.state): (c.verdict, set(c.why)) for c in wb.decide(PLAN, runs, TESTS) if c.key[1:3] == BED}
    txt = {k: v for k, v in oracle.verdicts(runs, t.SEEDS, TESTS, 8, **kw).items() if k[0][1:3] == BED}
    leaves = [k for k in txt if mod[k][0] == "GO" and txt[k][0] != "GO"]
    stays = [k for k in txt if mod[k][0] != "GO" and txt[k][0] == "GO"]
    word = [k for k in txt if mod[k][0] != txt[k][0] and k not in leaves + stays]
    why = [k for k in txt if mod[k][1] != txt[k][1] and k not in leaves + stays + word]
    return mod, txt, leaves, stays, word, why


if __name__ == "__main__":
    D = catalogue()
    base = bed()
    if sys.argv[1] == "single":
        for kw in (dict(whole_run=True), dict(whole_run=False)):
            print("==", kw)
            tally = Counter()
            for name, d in D.items():
                for key in BEDKEYS:
                    mod, txt, leaves, stays, word, why = compare(flat([d(r) if k == key else r for k, r in base.items()]), **kw)
                    for tag, ks in (("LEAVES", leaves), ("STAYS", stays), ("word", word), ("reasons", why)):
                        if ks:
                            tally[tag] += 1
                            print(f"{tag:8s} {name:20s} in {'cmp' if key[0] != 'main' else key[3]:5s} " + " ".join(f"{short(k)}: module {mod[k][0]} {sorted(mod[k][1])} / text {txt[k][0]} {sorted(txt[k][1])}" for k in ks[:2]))
            print("tally", dict(tally))
    else:
        rng, N = random.Random(int(sys.argv[2])), int(sys.argv[3])
        t0, tally, examples = time.time(), Counter(), {}
        names = list(D)
        for _ in range(N):
            if time.time() - t0 > 80:
                break
            runs, tag = dict(base), []
            for _k in range(rng.choice((2, 2, 3))):
                name, key = rng.choice(names), rng.choice(BEDKEYS)
                if runs[key] is None or isinstance(runs[key], list):
                    continue
                try:
                    runs[key] = D[name](runs[key])
                except Exception:                              # noqa: BLE001
                    continue
                tag.append(f"{name}@{'cmp' if key[0] != 'main' else key[3]}")
            mod, txt, leaves, stays, word, why = compare(flat(runs.values()), whole_run=False)
            tally["n"] += 1
            for kind, ks in (("LEAVES", leaves), ("STAYS", stays), ("word", word)):
                if ks:
                    tally[kind] += 1
                    examples.setdefault((kind, tuple(sorted(txt[ks[0]][1])), tuple(sorted(mod[ks[0]][1]))), []).append(tag)
        print(dict(tally), f"{time.time() - t0:.0f} s")
        for k, v in sorted(examples.items(), key=lambda x: (x[0][0], -len(x[1]))):
            print(len(v), k, "e.g.", v[0], v[1] if len(v) > 1 else "")
