"""How slow may the slow group be before the false claim reaches 5 % at the main reading (charge approach, SOC 0.5, normal noise), for another number of
pre-cycles? Independent solver, closed-form claim probability, bisection in log r_w. Post-hoc; changes no verdict."""
import math
from multiprocessing import Pool

import verify_solver as V
from precycles_check import ReadoutN


def limit(a):
    n, start = a
    ro = ReadoutN(n, xinit=V.X0 if start == "x0" else V.X_TOP)

    def p(lr):
        r = ro.run(f"N2|chg|0.5|t10|rw{math.exp(lr):.6f}")
        return V.p_claim(r["D10"], r["G"], r["xc"], "chg", "normal"), r["D10"]
    lo, hi = math.log(10.0), math.log(100.0)
    if p(lo)[0] > 0.05 or p(hi)[0] < 0.05:
        return a, None, None
    for _ in range(11):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if p(mid)[0] < 0.05 else (lo, mid)
    return a, math.exp(0.5 * (lo + hi)), p(0.5 * (lo + hi))[1]


if __name__ == "__main__":
    with Pool(4) as pool:
        for (n, s), r, d in sorted(pool.imap_unordered(limit, [(n, s) for n in (3, 4, 5, 7, 10) for s in ("x0", "top")])):
            print(f"pre-cycles {n:2d} · body starts at {s:3s}: P(false claim) reaches 0.05 at r_w {r and round(r, 1)} Ω m² (D there {d and round(d, 2)} mV)")
