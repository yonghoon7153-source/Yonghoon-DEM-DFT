#!/usr/bin/env python3
"""Q1g: every threshold of 7-4 at the limit and one unit in the last place beside it: module = oracle (text)?  Expected answers are written next to each case."""
import math
import random

import oracle
from atk import *

X = KM["0.56"]
up = lambda x: math.nextafter(x, math.inf)                     # noqa: E731
dn = lambda x: math.nextafter(x, -math.inf)                    # noqa: E731
A, B = HOLDS


def const(P, s, fn=None, vir=None):
    """Records: three below the band, then 101 at P (changed by fn(k))."""
    start = 5100 if s == A else 15500
    ramp = (1.1, 1.9, 2.4) if s == A else (2.6, 2.8)
    rows = [(p, 1.02 * p) for p in ramp] + [((fn(k) if fn else P), (vir(k) if vir else P)) for k in range(101)]
    return tuple((start + 100 * m, repr(p), repr(v)) for m, (p, v) in enumerate(rows))


def run_cases():
    out = []
    base = bed()[X]

    def add(name, want, r, tests=TESTS):
        out.append((name, want, r, tests))
    for s, P, lo, hi in ((A, 2.5, 2.475, 2.525), (B, 3.0, 2.97, 3.03)):
        t_ = s[-3:]
        for v, w in ((lo, "yes"), (dn(lo), "no"), (up(lo), "yes"), (hi, "yes"), (up(hi), "no"), (dn(hi), "yes")):
            add(f"{t_} last record {v!r}", w, hold(base, s, records=const(P, s, lambda k: v if k == 100 else P)))
        add(f"{t_} all records at the upper limit {hi}", "yes", hold(base, s, records=const(P, s, lambda k: hi)))
        add(f"{t_} all at the limit, one an ulp above", "no", hold(base, s, records=const(P, s, lambda k: up(hi) if k == 7 else hi)))
        add(f"{t_} all at the lower limit {lo}", "yes", hold(base, s, records=const(P, s, lambda k: lo)))
        add(f"{t_} all at the lower limit, one an ulp below", "no", hold(base, s, records=const(P, s, lambda k: dn(lo) if k == 7 else lo)))
        d = P * 0.00051                                        # 100 d / 51 = P / 1000 exactly in decimals
        lo2, hi2 = float(f"{P - d:.10f}"), float(f"{P + d:.10f}")
        half = lambda k: lo2 if k < 50 else hi2 if k > 50 else P                                            # noqa: E731
        add(f"{t_} halves differ by exactly 1/1000", "no", hold(base, s, records=const(P, s, half)))
        add(f"{t_} halves: middle record an ulp higher (mean a little larger)", "yes", hold(base, s, records=const(P, s, lambda k: up(P) if k == 50 else half(k))))
        add(f"{t_} halves: middle record an ulp lower", "no", hold(base, s, records=const(P, s, lambda k: dn(P) if k == 50 else half(k))))
        add(f"{t_} virial halves differ by exactly 1/1000", "no", hold(base, s, records=const(P, s, None, half)))
        add(f"{t_} virial 0 once", "no", hold(base, s, records=const(P, s, None, lambda k: 0.0 if k == 3 else P)))
        add(f"{t_} virial 5e-324 is refused as out of range", "no", hold(base, s, records=const(P, s, None, lambda k: 5e-324 if k == 3 else P)))
    recs = base.holds[A].records
    add("first record at S3 + 100", "yes", base)
    add("first record at S3 + 101", "no", base._replace(S3_step=4999))
    add("first record at S3 + 99", "yes", base._replace(S3_step=5001))
    add("first record at the S3 step itself", "yes", base._replace(S3_step=5100))
    # break events
    for step, want in ((15400, "gone at 2.5"), (15401, "there at 2.5"), (5001, "gone at 2.5"), (5000, "HOLD")):
        r = base._replace(breaks=((36, step),))
        for s in HOLDS:
            if 5000 < step <= END[s]:
                r = hold(r, s, forces={b: v for b, v in r.holds[s].forces.items() if b != 36})
        add(f"break at step {step}", want, r)
    # force test
    for read, want in (("3.000003", "yes"), ("3.0000030000000003", "no"), ("2.999997", "yes"), ("2.9999969999999996", "no")):
        pairs = tuple(("Fn", "3.0", read) if p[:2] == ("Fn", "3.0") else p for p in t.FORCE_PAIRS["dump_rebuild"])
        add(f"force test 3.0 read {read}", want, base, TESTS._replace(force={"dump_rebuild": pairs}))
    # area tool
    for cl, pr, want in (("1e-12", "1.0", "yes"), ("1.0000000000000002e-12", "1.0", "no"), ("0.0", "1.00005", "no"), ("0.0", "1.0000499999999999", "yes"), ("0.0", "0.99995", "no"),
                         ("0.0", "0.9999500000000001", "yes"), ("-1e-13", "1.0", "text: <= 1e-12 (a signed error)")):
        add(f"area tool closure {cl} projected {pr}", want, base, TESTS._replace(laguerre=(cl, pr)))
    # W check: F_s of the boundary bond 36 in W 0.56 against 0.9 in W 0.28; inner maximum of F_s
    inner = max(abs(float(v[1])) for r in (bed()[KM["0.28"]], base) for b, v in r.holds[A].forces.items() if b in (31, 32, 33, 34, 35))
    lim = oracle.num(repr(inner)) / 200
    exact = oracle.num("0.9") + lim
    e = float(exact)
    for v in (dn(e), e, up(e)):
        w = "no" if oracle.num(repr(v)) - oracle.num("0.9") > lim else "yes"
        add(f"W check: 36 has {v!r}, limit {float(lim)!r}", w, fset(base, A, 36, 1, repr(v)))
    return out


if __name__ == "__main__":
    bad = 0
    for name, want, r, tests in run_cases():
        runs = bed()
        runs[X] = r
        mod = {(c.key, c.state): (c.verdict, sorted(c.why)) for c in wb.decide(PLAN, list(runs.values()), tests) if c.key[1:3] == BED}
        txt = oracle.verdicts(list(runs.values()), t.SEEDS, tests, 8, whole_run=False)
        diff = [k for k in mod if mod[k][0] != txt[k][0]]
        bad += bool(diff)
        print(f"{'DIFF' if diff else 'same'} {name:62s} want {want:12s} module {mod[X, A][0]}/{mod[X, B][0]} {'+'.join(sorted(set(mod[X, A][1] + mod[X, B][1])))}" + (f"  text {txt[X, A]}" if diff else ""))
    print("differences", bad)
    # radius bins: 4,000 random lists, module against the oracle's own bins
    rng, n = random.Random(5), 0
    for _ in range(4000):
        lo = 10 ** rng.uniform(-3, -0.8)
        a = [repr(float(f"{lo * rng.choice((1, 1.02, 1.0404, rng.uniform(1, 30))):.{rng.choice((3, 6, 12, 16))}g}")) for _k in range(rng.randint(1, 9))]
        a = [x for x in a if float(x) < 0.49] or ["0.1"]
        m = wb.log_radius_bins(a, "0.5")
        o = oracle.bins([oracle.num(x) for x in a])
        n += [oracle.num(x) for x in m.a_used] != o
    print("radius bins: 4000 random lists, different from the text", n)
