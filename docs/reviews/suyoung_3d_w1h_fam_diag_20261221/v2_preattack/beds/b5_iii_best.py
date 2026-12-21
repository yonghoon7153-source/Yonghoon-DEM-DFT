"""Best case for (iii): the force share really follows the static share (constant stress ratio), geometry IDENTICAL on both grids,
control assumed perfectly quiet.  Of all phase pairs that reproduce the observed jump (+0.0581 +- 0.006), how many are named (iii)?"""
import numpy as np, mybeds as mb
flat = lambda z, w=.04: (z + np.sqrt(z * z + w * w)) / 2
n = 100; ph = np.arange(n) / n
print("tops | AM fill gap | S12 mean | phase pairs that give the jump | named 충족 | row 3 (too small) | row 5 | row 2 (geo) | of the named: tag 위상 몫 | dx-only sign")
tot = {}
for lab, sq in (("flattened", flat), ("mass above lid", None)):
    for fill in (.9, .7, .5, .3):
        se = {v: np.array([mb.se_mass(fill, v, p) for p in ph]) for v in (12, 14)}
        for nt in (4, 6, 8, 10, 14):
            for gap in (-.10, -.05, 0.0):
                S = {}
                for c in (12, 14):
                    for v in (12, 14):
                        a = np.array([mb.am_mass([gap], c, v, p, sq) for p in ph]) * nt; S[v, c] = a / (a + se[v])
                f12 = .53; r = f12 / (1 - f12) * (1 - S[12, 12]) / S[12, 12]
                x = r[:, None] * (S[14, 14] / (1 - S[14, 14]))[None, :]; df = x / (1 + x) - f12
                hit = abs(df - .0581) < .006
                rep12 = S[14, 12][None, :] - S[12, 12][:, None]; rep14 = S[14, 14][None, :] - S[12, 14][:, None]
                g12 = np.broadcast_to((S[12, 14] - S[12, 12])[:, None], hit.shape); g14 = np.broadcast_to((S[14, 14] - S[14, 12])[None, :], hit.shape)
                t = S[14, 14][None, :] - S[12, 12][:, None]
                geo = (abs(g12) >= .025) | (abs(g14) >= .025); met = ~geo & (rep12 >= .025) & (rep14 >= .025) & (t >= .025); small = ~geo & (abs(rep12) < .025) & (abs(rep14) < .025)
                # same-phase (dx only) shares: phase of grid w, both dx
                d1 = {}
                for c in (12, 14):
                    d1[c, 12] = S[14, c] - S[12, c]      # arrays over a common phase
                tag = np.zeros_like(met)
                for c in (12, 14): tag |= (d1[c, 12][:, None] < .025) | (d1[c, 12][None, :] < .025)
                k = hit.sum()
                if k == 0: continue
                key = lab; T = tot.setdefault(key, np.zeros(5)); T += [k, (hit & met).sum(), (hit & small).sum(), (hit & geo).sum(), (hit & met & tag).sum()]
                if fill in (.9, .5) and nt in (6, 10): print("%-14s | %2d %.1f %+.2f | %.3f | %5.1f %% | %5.1f %% | %5.1f %% | %5.1f %% | %5.1f %% | %5.1f %% | %+.4f %+.4f" % (lab, nt, fill, gap, S[12, 12].mean(),
                    100 * hit.mean(), 100 * (hit & met).sum() / k, 100 * (hit & small).sum() / k, 100 * (hit & ~geo & ~met & ~small).sum() / k, 100 * (hit & geo).sum() / k, 100 * (hit & met & tag).sum() / max((hit & met).sum(), 1), min(x.min() for x in d1.values()), max(x.max() for x in d1.values())))
for k, T in tot.items(): print("ALL %-14s | pairs with the jump %d | named %.1f %% | too small %.1f %% | geo %.1f %% | tag among named %.1f %%" % (k, T[0], 100 * T[1] / T[0], 100 * T[2] / T[0], 100 * T[3] / T[0], 100 * T[4] / max(T[1], 1)))
