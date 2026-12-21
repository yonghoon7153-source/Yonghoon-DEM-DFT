"""cx02 — S_b band membership is not fixed by the draft (points above the lid, g < 0; boundary <= / <).

Draft §3-2: "g_p = (z_after_load - z_p) * lx_um ... 음수 = 상판 위로 올라간 점" and per band
"S_b = m_AM N_AM / (m_AM N_AM + m_SE N_SE) · 상판 위 점 수 (상별)".  Whether g < 0 points are in
"띠 안" is not written.  Reading A: 0 <= g <= b.  Reading B: g <= b (all above-lid points in).
Synthetic state (masses in SE-point units, AM masses already x rho):  all four arms share the same
in-band (0..0.10 um) AM and SE; only H2 (14c s202) has extra AM points just above the lid
(g in [-0.02, 0)), as a lid-penetration artefact or a real cap difference would give.
R0 weights from fdcommon.e_weight (producer linear lid + quadratic B-spline).
"""
import numpy as np

import fdcommon as fc


def layer(g0, g1, mass, n=200):
    g = np.linspace(g0, g1, n, endpoint=False) + (g1 - g0) / (2 * n)
    return g, np.full(n, mass / n)


def arm(extra_above):
    parts = []
    ga, ma = layer(0.0, 0.10, 2.0)       # AM caps in the band (total 2.0)
    gs, ms = layer(0.0, 0.50, 120.0)     # SE, 240 per um (fill ~0.6 of 400 um^2)
    parts.append((ga, ma, 1))
    parts.append((gs, ms, 0))
    if extra_above:
        gx, mx = layer(-0.02, 0.0, 1.2)  # AM points above the lid
        parts.append((gx, mx, 1))
    g = np.concatenate([p[0] for p in parts])
    m = np.concatenate([p[1] for p in parts])
    ph = np.concatenate([np.full(len(p[0]), p[2]) for p in parts])
    return g, m, ph


def S_band(g, m, ph, b, reading):
    sel = (g <= b) if reading == "B" else ((g >= 0.0) & (g <= b))
    am = float(np.sum(m[sel & (ph == 1)]))
    tot = float(np.sum(m[sel]))
    return am / tot if tot > 0 else float("nan")


def S_R0(g, m, ph, cells, lid_phase):
    e = fc.e_weight(g, fc.DX[cells], lid_phase)
    return float(np.sum(m * e * (ph == 1)) / np.sum(m * e))


def main():
    arms = {("s202", 12): arm(False), ("s202", 14): arm(True),
            ("s101", 12): arm(False), ("s101", 14): arm(False)}
    lines = []
    for lp12, lp14 in ((0.25, 0.75), (0.5, 0.5), (0.0, 0.0)):
        for reading in ("A", "B"):
            dS = {}
            dR = {}
            for s in ("s202", "s101"):
                S12 = S_band(*arms[(s, 12)], 0.10, reading)
                S14 = S_band(*arms[(s, 14)], 0.10, reading)
                dS[s] = S14 - S12
                dR[s] = S_R0(*arms[(s, 14)], 14, lp14) - S_R0(*arms[(s, 12)], 12, lp12)
            res = fc.classify(dict(dmid202=0.03, eps101=[0.0, 0.0], nflip202=0, nflip101=0,
                                   dS010_202=dS["s202"], dS010_101=dS["s101"],
                                   dSR0_202=dR["s202"], dSR0_101=dR["s101"]))
            lines.append(f"lid phase 12c {lp12:.2f} / 14c {lp14:.2f} · reading {reading}: "
                         f"dS010 s202 {dS['s202']:+.4f} s101 {dS['s101']:+.4f} · "
                         f"dSR0 s202 {dR['s202']:+.4f} s101 {dR['s101']:+.4f} -> "
                         f"(ii) {res['ii']} · (iii) {res['iii']} · (iv) {res['iv']}")
    lines.append("(dmid202 fixed at 0.03 = (i) 판단 불가, N_flip = 0 in all arms; only the band reading differs)")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
