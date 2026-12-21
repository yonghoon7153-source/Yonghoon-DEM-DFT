"""(a) how large a static-share change is the observed f_AM jump?  (b) how small a grain shift already trips the geo condition?"""
import numpy as np, mybeds as mb
o = lambda f: f / (1 - f)
q = o(.5881) / o(.5300)                       # constant AM/SE stress ratio: odds of f and odds of S move by the same factor
print("(a) odds factor of the observed jump %.5f" % q)
for S in (.03, .05, .08, .10, .108, .12, .15, .20, .30, .50):
    s2 = q * o(S) / (1 + q * o(S)); print("   S(12c) %.3f -> S(14c) %.4f · static change %+.4f %s" % (S, s2, s2 - S, "-> row 3 '미충족' although it reproduces the whole jump" if s2 - S < .025 else ""))
from math import sqrt
lo, hi = .05, .3
for _ in range(60):
    m = (lo + hi) / 2; s2 = q * o(m) / (1 + q * o(m)); lo, hi = (m, hi) if s2 - m < .025 else (lo, m)
print("   the two sizes cross at S(12c) = %.4f" % lo)
# smallest exact example of the row-3 failure
S0 = .108; s2 = q * o(S0) / (1 + q * o(S0)); r = o(.53) / o(S0); f = lambda s: r * s / (1 - s + r * s)
print("   example: S .1080 -> .1329 (rep +0.0249): f %.4f -> %.4f = %.1f %% of the jump" % (f(.108), f(.1329), 100 * (f(.1329) - .53) / .0581))

flat = lambda z, w=.04: (z + np.sqrt(z * z + w * w)) / 2       # flattened top: no AM mass above the lid
print("(b) geo of a common shift of all touching AM grains (both weights, worst of 20 phases of each grid); SE filling continuous")
for name, sq in (("flattened tops", flat), ("undeformed tops (mass above the lid)", None)):
    for nt, gap, fill in ((6, -.06, .8), (8, -.08, .8), (12, -.08, .8), (8, -.08, .5)):
        out = []
        for d in (.005, .01, .015, .02, .03, .05):
            best = 0
            for v in (12, 14):
                for p in np.arange(20) / 20:
                    se = mb.se_mass(fill, v, p)
                    A0, A1 = nt * mb.am_mass([gap], 12, v, p, sq), nt * mb.am_mass([gap - d], 12, v, p, sq)
                    best = max(best, abs(A1 / (A1 + se) - A0 / (A0 + se)))
            out.append(best)
        A0 = nt * mb.am_mass([gap], 12, 12, .25, sq); se = mb.se_mass(fill, 12, .25)
        print("   %-38s AM %2d fill %.1f S %.3f | shift 5 10 15 20 30 50 nm ->" % (name, nt, fill, A0 / (A0 + se)), " ".join("%.4f" % x for x in out))
