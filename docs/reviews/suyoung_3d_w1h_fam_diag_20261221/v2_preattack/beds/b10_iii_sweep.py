"""Class (iii) when representation IS the cause and force share follows static share: sweep of SE filling, top shape and grain-lid mismatch between grids."""
import sys, numpy as np
D, N = sys.argv[1], int(sys.argv[2]); sys.argv = ["b4", D, str(N), "flat"]
src = open("b4_power.py").read().split('print("beds per cell"')[0]; exec(src)
def run(tops, lofill, hifill, sg):
    global flat
    flat = (lambda z, w=.04: (z + np.sqrt(z * z + w * w)) / 2) if tops == "flat" else (lambda z: z)
    globals()["flat"] = flat
    keep2, keep1, tries = [], [], 0
    def B(lo, hi):
        g12, g14, fi, p, q = bed(4000, lo, hi, sg); return g12, g14, rng.uniform(lofill, hifill, 4000), p, q
    while (len(keep2) < N or len(keep1) < N) and tries < 300:
        tries += 1
        for (lo, hi), f0, tgt, kp in (((5, 9), .53, .0581, keep2), ((9, 14), .8098, -.002, keep1)):
            b = B(lo, hi); s = shares(*b); d = force(s, f0) - f0
            for i in np.flatnonzero(abs(d - tgt) < .006): kp.append(([x[i] for x in b], {k: v[i] for k, v in s.items()}))
    n = min(N, len(keep2), len(keep1)); c = {}
    for i in range(n):
        (b2, c2), (b1, c1) = keep2[i], keep1[i]
        f, h = r.signal(top(b2[0], 12), top(b2[1], 14)), r.signal(top(b1[0], 12), top(b1[1], 14))
        x = r.one(r.class_iii({k: float(v) for k, v in c2.items()}, {k: float(v) for k, v in c1.items()}, f, h)); c[x] = c.get(x, 0) + 1
    S12 = np.median([x[1][12, 12] for x in keep2[:n]]) if n else float("nan")
    print("tops %-5s SE fill %.2f–%.2f mismatch %4.0f nm | beds %3d (of %d tried) S12 median %.3f | 충족 %3.0f · 미충족 %3.0f · 판단 불가 %3.0f · 분리 불가 %3.0f %%" % (tops, lofill, hifill, sg * 1e3, n, 4000 * tries, S12, *(100 * c.get(k, 0) / max(n, 1) for k in (r.MET, r.NOT, r.UNK, r.INSEP))), flush=True)
for tops in ("flat", "above"):
    for lf, hf in ((.6, .95), (.2, .5)):
        for sg in (.002, .005, .01, .02): run(tops, lf, hf, sg)
