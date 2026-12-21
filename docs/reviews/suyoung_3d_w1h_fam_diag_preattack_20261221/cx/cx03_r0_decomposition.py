"""cx03 — (iii) dS_R0 mixes 'point-cloud (geometry) difference' with 'attribution-weight (grid) difference'.

Draft §4-2 (iii): looked at only when (ii) = 미충족; 충족 = |dS_R0(s202)| >= 0.025 and |dS_R0(s101)| < 0.025,
read as "물리 기하는 같은데 귀속 층이 격자와 함께 바뀌어".  dS_R0 = S_R0(dx14; cloud14) - S_R0(dx12; cloud12).
(ii) = 미충족 only says: no grain crossed 0.10 <-> 0.25 um and |dS_0.10| < 0.025.  It does not say the
depth profile inside the band (or above the lid) is the same — and R0 weights depth strongly
(e ~ 0.5 at the lid, ~0 at 2 dx).
Synthetic: H2 (14c s202) has the same AM and the same SE mass in 0..0.10 um as G3 (12c s202), but its SE
sits closer to the lid inside the band.  s101 arms = G3 state.
Cross decomposition (W1H registration §3-2 precedent: state p evaluated on grid v, T(p, v)):
  rep(p)  = S_R0(dx14; cloud p) - S_R0(dx12; cloud p)        (weight / grid term, same cloud)
  geo(v)  = S_R0(dx v; cloud14) - S_R0(dx v; cloud12)         (cloud term, same weight)
  dS_R0 = rep(cloud14) + geo(12) = rep(cloud12) + geo(14).
"""
import numpy as np

import fdcommon as fc


def layer(g0, g1, mass, n=200):
    g = np.linspace(g0, g1, n, endpoint=False) + (g1 - g0) / (2 * n)
    return g, np.full(n, mass / n)


def cloud(se_profile):
    ga, ma = layer(0.0, 0.10, 2.0)
    parts = [(ga, ma, 1)]
    for g0, g1, mass in se_profile:
        g, m = layer(g0, g1, mass)
        parts.append((g, m, 0))
    g = np.concatenate([p[0] for p in parts])
    m = np.concatenate([p[1] for p in parts])
    ph = np.concatenate([np.full(len(p[0]), p[2]) for p in parts])
    return g, m, ph


def S_band(c, b=0.10):
    g, m, ph = c
    sel = (g >= 0.0) & (g <= b)
    return float(np.sum(m[sel & (ph == 1)]) / np.sum(m[sel]))


def S_R0(c, cells, lp):
    g, m, ph = c
    e = fc.e_weight(g, fc.DX[cells], lp)
    return float(np.sum(m * e * (ph == 1)) / np.sum(m * e))


def main():
    base = cloud([(0.0, 0.10, 24.0), (0.10, 0.50, 96.0)])                         # uniform 240 / um
    moved = cloud([(0.0, 0.05, 20.0), (0.05, 0.10, 4.0), (0.10, 0.50, 96.0)])      # same 24 in band, nearer the lid
    lines = [f"S_0.10: G3 {S_band(base):.4f} · H2 {S_band(moved):.4f} (identical in-band totals) · N_flip = 0"]
    for lp12, lp14 in ((0.25, 0.75), (0.5, 0.5), (0.0, 0.0), (0.75, 0.25)):
        lps = {12: lp12, 14: lp14}
        dR202 = S_R0(moved, 14, lp14) - S_R0(base, 12, lp12)
        dR101 = S_R0(base, 14, lp14) - S_R0(base, 12, lp12)
        rep14 = S_R0(moved, 14, lp14) - S_R0(moved, 12, lp12)
        geo12 = S_R0(moved, 12, lp12) - S_R0(base, 12, lp12)
        rep12 = S_R0(base, 14, lp14) - S_R0(base, 12, lp12)
        geo14 = S_R0(moved, 14, lp14) - S_R0(base, 14, lp14)
        res = fc.classify(dict(dmid202=0.03, eps101=[0.0, 0.0], nflip202=0, nflip101=0,
                               dS010_202=S_band(moved) - S_band(base), dS010_101=0.0,
                               dSR0_202=dR202, dSR0_101=dR101))
        lines.append(f"lid phase {lps[12]:.2f}/{lps[14]:.2f}: dS_R0 s202 {dR202:+.4f} s101 {dR101:+.4f} -> (iii) {res['iii']} | "
                     f"rep(cloud14) {rep14:+.4f} geo(dx12) {geo12:+.4f} | rep(cloud12) {rep12:+.4f} geo(dx14) {geo14:+.4f}")
    lines.append("=> lid phase 0.50/0.50 row: (iii) 충족 ('격자 귀속 표현') is declared while the weight/grid term "
                 "is ~0 and the whole difference is the cloud (depth profile) term; the other rows are the same "
                 "mechanism just under 0.025.  cx02 reading A gives the same with dS_R0 0.11-0.18 (above-lid AM).")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
