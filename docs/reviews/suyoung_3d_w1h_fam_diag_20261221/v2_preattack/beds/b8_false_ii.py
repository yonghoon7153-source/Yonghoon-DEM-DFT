"""(ii) named although the jump has nothing to do with a contact: grains that are not under the lid load just sit at slightly different depths on the two grids."""
import sys, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
import mybeds as mb
rng = np.random.default_rng(3); N = 4000
def seed(nt, sd, common):
    g = np.r_[np.full(nt, .01), rng.uniform(0, 2.5, 16 - nt)]; free = np.arange(16) >= nt
    a = g + free * rng.normal(0, sd, 16); b = g + free * (rng.normal(0, sd, 16) + common); return list(np.maximum(a, 0)), list(np.maximum(b, 0))
print("free grains spread evenly over 0-2.5 um below the lid; per-grid scatter sd, common lid-height change of the free grains")
for common in (0.0, .10, .15, .20):
    for sd in (.02, .05, .10):
        c = {}
        for _ in range(N):
            x = r.one(r.class_ii(r.signal(*seed(7, sd, common)), r.signal(*seed(11, sd, common)))); c[x] = c.get(x, 0) + 1
        print("  common %.2f um · scatter %.2f um | (ii) 충족 %4.1f %% · 고유 아님 %4.1f %% · 미충족 %4.1f %%" % (common, sd, *(100 * c.get(k, 0) / N for k in (r.MET, r.BOTH, r.NOT))))
print("a grain that counts as 'near' but has no lid weight at all: 14c, gap 0.095 um")
for p in (.5, .6, .7, .8, .9, 0, .1, .2, .3, .4): print("  phase %.1f weight %.6f" % (p, float(mb.weight(np.array([.095]), 1 / 14, p)[0])), end="")
print(); print("weight share of a 0.095 um point relative to a point at the lid, 12c:", ["%.4f" % float(mb.weight(np.array([.095]), 1 / 12, p)[0] / mb.weight(np.array([0.0]), 1 / 12, p)[0]) for p in (.5, .6, .7, .8, .9, 0, .1, .2, .3, .4)])
a, b = r.signal([.26] + [1.0] * 15, [.095] + [1.0] * 15), r.signal([1.0] * 16, [1.0] * 16); print("gap .26 (12c) / .095 (14c):", r.one(r.class_ii(a, b)))
