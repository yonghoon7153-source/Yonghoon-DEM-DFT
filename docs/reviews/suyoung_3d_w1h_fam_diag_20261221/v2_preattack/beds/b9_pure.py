"""rep + geo = total re-derived, and three PURE changes sent through the registered decomposition (my weights, my bed)."""
import sys, numpy as np, mybeds as mb
from fractions import Fraction as F
def cloud(c, gap=-.05, nt=8, fill=.8, shift=0.0):
    d, k, m = mb.am_layers(c); t = (np.arange(600) + .5) / 600 * .45
    return np.r_[gap + d, t] + shift, np.r_[nt * k * m, np.full(600, fill * 400 * .45 / 600)], np.r_[np.ones(len(d), bool), np.zeros(600, bool)]
def S(cl, dx, ph): g, m, a = cl; e = m * mb.weight(g, dx, ph); return e[a].sum() / e.sum()
def deco(lab, A, B, dxA, dxB, pA, pB):
    s = {(v, p): S(cl, dx, ph) for v, dx, ph in (("A", dxA, pA), ("B", dxB, pB)) for p, cl in (("A", A), ("B", B))}
    f = {k: F(v) for k, v in s.items()}; repA, repB = f["B", "A"] - f["A", "A"], f["B", "B"] - f["A", "B"]; geoA, geoB = f["A", "B"] - f["A", "A"], f["B", "B"] - f["B", "A"]; t = f["B", "B"] - f["A", "A"]
    print("%-66s rep %+.4f %+.4f · geo %+.4f %+.4f · total %+.4f · identity exact %s" % (lab, *map(float, (repA, repB, geoA, geoB, t)), t == repB + geoA == repA + geoB))
a = cloud(12); d12, d14 = 1 / 12, 1 / 14
deco("pure lid phase (same cloud, dx 1/12, phase .20 -> .70)", a, a, d12, d12, .2, .7)
deco("pure cloud shift (same dx and phase, all points +0.010 um deeper)", a, cloud(12, shift=.010), d12, d12, .2, .2)
deco("pure cloud shift of the AM grains only (+0.010 um)", a, cloud(12, gap=-.04), d12, d12, .2, .2)
deco("pure grid spacing (same cloud, same phase .20, 1/12 -> 1/14)", a, a, d12, d14, .2, .2)
deco("grid spacing with its own point lattice (cloud re-seeded at dx/2)", a, cloud(14), d12, d14, .2, .2)
deco("phase + cloud shift that cancel in the total", a, cloud(12, shift=.0135), d12, d12, .2, .95)
