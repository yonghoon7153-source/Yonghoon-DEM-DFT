"""cx01 — (ii) |dS_0.10| >= 0.025 from point-lattice representation alone (same rigid geometry).

Setup (synthetic): RVE top area 20 x 20 um.  n_touch AM grains (R = 3 um, unrotated producer lattice)
with rigid tops exactly at the lid (gap 0) in BOTH grids = identical physical geometry.  SE fills a
fraction `fill` of the rest of the 0.10 um band.  SE models: 'cont' = exact volume (no lattice bias);
'plane' = SE point planes parallel to the lid, first plane s/2 below the lid (same seeding bias as AM).
Band reading A (0 <= g <= 0.10).  Masses: AM point = rho_am_rel * s^3, SE point = s^3.
Also a random-lattice-phase variant (proxy for grain rotation): per grain lattice shift U(-1/2,1/2)^3.
"""
import numpy as np

import fdcommon as fc

AREA = 400.0
BAND = 0.10


def am_band_vol(cells, t=0.0, shift=(0.0, 0.0, 0.0)):
    g = fc.am_grain_depths(cells, t, shift)
    n = int(np.count_nonzero((g >= 0.0) & (g <= BAND)))
    return n * fc.S_PT[cells] ** 3


def se_band_vol(cells, fill, am_area_profile, model):
    if model == "cont":
        # continuous: fill * (band volume - AM volume)
        return None
    s = fc.S_PT[cells]
    vol = 0.0
    d = s / 2.0
    while d <= BAND + 1e-12:
        vol += fill * s * (AREA - am_area_profile(d))
        d += s
    return vol


def main():
    lines = []
    v_cont = fc.cap_volume(BAND)
    v12 = am_band_vol(12)
    v14 = am_band_vol(14)
    v10 = am_band_vol(10)
    lines.append(f"one grain, rigid top at lid, band 0.10 um: continuous cap = {v_cont:.5f} um^3")
    lines.append(f"  producer lattice (no rotation): 10c {v10:.5f} ({v10 / v_cont:.3f}x) · 12c {v12:.5f} "
                 f"({v12 / v_cont:.3f}x) · 14c {v14:.5f} ({v14 / v_cont:.3f}x) · 14c/12c = {v14 / v12:.3f}")
    # random phase statistics
    rng = np.random.default_rng(20261221)
    st = {}
    for c in (12, 14):
        vals = [am_band_vol(c, 0.0, tuple(rng.uniform(-0.5, 0.5, 3))) for _ in range(400)]
        st[c] = (float(np.mean(vals)), float(np.std(vals)))
        lines.append(f"  random lattice phase {c}c: mean {st[c][0]:.5f} ({st[c][0] / v_cont:.3f}x) · "
                     f"sd {st[c][1]:.5f} ({st[c][1] / v_cont:.3f}x)")

    def am_area(d, n):
        # AM cross-section area at depth d for n grains with tops at the lid
        return n * np.pi * max(0.0, 2 * fc.R_AM_UM * d - d * d)

    lines.append("")
    lines.append("S_0.10 (reading A) for identical rigid geometry; dS = S(14c) - S(12c); flag = |dS| >= 0.025")
    lines.append("n_touch fill | S_cont | SEcont: S12 S14 dS flag | SEplane: S12 S14 dS flag")
    flips = 0
    total = 0
    for n in (4, 8, 12):
        for fill in (0.9, 0.6, 0.3, 0.15):
            am_c = n * v_cont
            se_c = fill * (AREA * BAND - am_c)
            S_cont = fc.RHO_AM_REL * am_c / (fc.RHO_AM_REL * am_c + se_c)
            res = []
            for model in ("cont", "plane"):
                Ss = {}
                for c, vv in ((12, v12), (14, v14)):
                    am = n * vv
                    se = se_c if model == "cont" else se_band_vol(c, fill, lambda d: am_area(d, n), "plane")
                    Ss[c] = fc.RHO_AM_REL * am / (fc.RHO_AM_REL * am + se)
                dS = Ss[14] - Ss[12]
                flag = abs(dS) >= fc.SHARE
                flips += int(flag)
                total += 1
                res.append(f"{Ss[12]:.4f} {Ss[14]:.4f} {dS:+.4f} {'SIGNAL' if flag else '-'}")
            lines.append(f"{n:2d} {fill:.2f} | {S_cont:.4f} | {res[0]} | {res[1]}")
    lines.append(f"cases with representation-only (ii) signal: {flips}/{total}")
    # random-phase: probability that 8 touching grains, fill 0.6, SE continuous, give |dS| >= 0.025
    n, fill = 8, 0.6
    am_c = n * v_cont
    se_c = fill * (AREA * BAND - am_c)
    hits = 0
    trials = 300
    for _ in range(trials):
        a12 = sum(am_band_vol(12, 0.0, tuple(rng.uniform(-0.5, 0.5, 3))) for _ in range(n))
        a14 = sum(am_band_vol(14, 0.0, tuple(rng.uniform(-0.5, 0.5, 3))) for _ in range(n))
        s12 = fc.RHO_AM_REL * a12 / (fc.RHO_AM_REL * a12 + se_c)
        s14 = fc.RHO_AM_REL * a14 / (fc.RHO_AM_REL * a14 + se_c)
        hits += int(abs(s14 - s12) >= fc.SHARE)
    lines.append(f"random phase (rotation proxy), n_touch 8, fill 0.6, SE cont: P(|dS|>=0.025) = {hits}/{trials}")
    txt = "\n".join(lines)
    print(txt)


if __name__ == "__main__":
    main()


def t_scan():
    """Rigid-gap sensitivity of the unrotated-lattice bias (reading A, 0 <= g <= 0.10)."""
    lines = ["", "rigid gap t scan (unrotated lattice): AM band volume / continuous, 12c · 14c · ratio 14/12"]
    for t in np.round(np.arange(-0.02, 0.0601, 0.005), 4):
        vc = fc.cap_volume(BAND - t) - (fc.cap_volume(-t) if t < 0 else 0.0)
        out = []
        for c in (12, 14):
            g = fc.am_grain_depths(c, float(t))
            n = int(np.count_nonzero((g >= 0.0) & (g <= BAND)))
            out.append(n * fc.S_PT[c] ** 3 / vc)
        lines.append(f"  t {t:+.3f} um: 12c {out[0]:.3f} · 14c {out[1]:.3f} · 14/12 {out[1] / out[0]:.3f}")
    print("\n".join(lines))


if __name__ == "__main__":
    t_scan()


def fractional_fix():
    """Fix candidate: count each point by the fraction of its vertical extent [g - s/2, g + s/2]
    that lies inside the band (volume-consistent), instead of the point-centre indicator."""
    lines = ["", "fix candidate (fractional slab overlap) vs indicator, unrotated lattice: estimate / continuous"]
    worst = {12: [9.0, 0.0], 14: [9.0, 0.0]}
    for t in np.round(np.arange(0.0, 0.0601, 0.0025), 4):
        vc = fc.cap_volume(BAND - t)
        row = []
        for c in (12, 14):
            s = fc.S_PT[c]
            g = fc.am_grain_depths(c, float(t))
            ind = np.count_nonzero((g >= 0.0) & (g <= BAND)) * s ** 3 / vc
            frac = np.clip(np.minimum(g + s / 2, BAND) - np.maximum(g - s / 2, 0.0), 0.0, s) / s
            fr = float(np.sum(frac)) * s ** 3 / vc
            worst[c][0] = min(worst[c][0], fr)
            worst[c][1] = max(worst[c][1], fr)
            row.append(f"{c}c ind {ind:.3f} frac {fr:.3f}")
        lines.append(f"  t {t:+.4f}: " + " · ".join(row))
    lines.append(f"  fractional range 12c [{worst[12][0]:.3f}, {worst[12][1]:.3f}] · 14c [{worst[14][0]:.3f}, {worst[14][1]:.3f}]")
    print("\n".join(lines))


if __name__ == "__main__":
    fractional_fix()
