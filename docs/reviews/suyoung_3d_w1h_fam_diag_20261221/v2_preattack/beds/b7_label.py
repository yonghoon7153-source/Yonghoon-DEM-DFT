"""What does the tag '위상 몫' separate?  Authors' first layer bed, authors' functions, authors' 40 x 40 phases."""
import sys, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); sys.argv = ["x", "v2"]
import famdiag_rules_v2 as r, check_v2 as k
from itertools import product
n = 40; H = {c: [15 + i / (c * n) for i in range(n)] for c in (12, 14)}
still = r.signal(k.DEEP, k.DEEP)
def scan(name, cl):
    cl = dict(zip((12, 14), cl)); own = {(v, p, w): [r.share(cl[p], 1 / v, z * v) for z in H[w]] for v in (12, 14) for p in (12, 14) for w in (12, 14)}
    th = {(p, w): [r.share(cl[p], 1 / 14, z * w) - r.share(cl[p], 1 / 12, z * w) for z in H[w]] for p in (12, 14) for w in (12, 14)}
    lab = []; un = []
    for i, j in product(range(n), repeat=2):
        at = {12: i, 14: j}; c = {(v, p): own[v, p, v][at[v]] for v in (12, 14) for p in (12, 14)}
        if r.one(r.class_iii(c, k.EVEN, still, still)) != r.MET: continue
        same = [th[p, w][at[w]] for p in (12, 14) for w in (12, 14)]; q = r.parts(c); rep = (float(q["rep12"]) + float(q["rep14"])) / 2
        (lab if min(same) < .025 else un).append((np.mean(same) / rep, min(same), rep))
    f = lambda a: "%d (grid-spacing part / rep: median %.2f, range %.2f – %.2f; smallest same-phase part %.4f)" % (len(a), np.median([x[0] for x in a]), min(x[0] for x in a), max(x[0] for x in a), min(x[1] for x in a)) if a else "0"
    print(name, "| 충족 with tag", f(lab), "| without tag", f(un))
scan("층 AM 위 SE 아래", (k.layers((0.005, 0.055, 1.0, 1), (0.065, 0.180, 3.0, 0)),) * 2)
import mybeds as mb
for nt, gap, fill in ((16, -.10, .95), (12, -.10, .8), (8, -.10, .6), (12, -.05, .4)):
    cl = []
    for c in (12, 14):
        d, cnt, m = mb.am_layers(c); t = (np.arange(400) + .5) / 400 * .45
        cl.append((np.r_[gap + d, t], np.r_[nt * cnt * m, np.full(400, fill * 400 * .45 / 400)], np.r_[np.ones(len(d), bool), np.zeros(400, bool)]))
    scan("내 침대 AM %d · 간격 %+.2f · SE %.2f" % (nt, gap, fill), cl)
