import sys, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); sys.path.insert(0, ".")
import famdiag_rules_v2 as r, mybeds as mb
rng = np.random.default_rng(1)
# weight function: mine vs the reference
w = max(abs(mb.weight(g, 1 / v, p) - r.lid_weight(g, 1 / v, 180 + p)).max() for v in (12, 14) for p in rng.random(50) for g in [rng.uniform(-0.1, 0.4, 400)])
print("weight: max |mine - reference| = %.1e" % w)
for c in (12, 14):
    d, k, m = mb.am_layers(c); print(c, "AM first layers depth", np.round(d[:3], 5), "count", k[:3], "point mass", m)
print("cap area at depth 0.1 um: exact", np.pi * (6 * .1 - .01), " lattice 12c", )
print("dead depth: weight at depth 1 dx, 1.5 dx, 2 dx for phase 0, .25, .5-, .5, .75:")
for p in (0, .25, .499, .5, .75): print("  phase %.3f" % p, np.round(mb.weight(np.array([0, .5, 1, 1.5, 1.99]) / 12, 1 / 12, p), 4))
