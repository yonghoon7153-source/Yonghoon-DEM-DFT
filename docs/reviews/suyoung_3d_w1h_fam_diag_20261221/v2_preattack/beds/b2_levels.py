"""S_R0 level, phase-only and dx-only representation shares of beds with IDENTICAL rigid geometry on both grids."""
import numpy as np, mybeds as mb
n = 80; ph = np.arange(n) / n
print("n_AM fill gap | S12 mean | rep over 80x80 phases: min max, share of >=0.025 | dx-only (same phase): min max | phase-only 14c: max swing | geo max (lattice)")
res = {}
for fill in (0.95, 0.8, 0.6, 0.4, 0.2):
    se = {v: np.array([mb.se_mass(fill, v, p) for p in ph]) for v in (12, 14)}
    for na, gap in ((4, 0.0), (8, 0.0), (12, 0.0), (8, -0.05), (12, -0.05), (16, -0.1), (8, 0.03)):
        am = {(c, v): np.array([mb.am_mass([gap], c, v, p) for p in ph]) * na for c in (12, 14) for v in (12, 14)}
        Sh = {k: am[k] / (am[k] + se[k[1]]) for k in am}            # (cloud lattice, weight grid) over phase of that grid
        rep12 = Sh[12, 14][None, :] - Sh[12, 12][:, None]; rep14 = Sh[14, 14][None, :] - Sh[14, 12][:, None]
        geo12 = Sh[14, 12] - Sh[12, 12]; geo14 = Sh[14, 14] - Sh[12, 14]
        tot = Sh[14, 14][None, :] - Sh[12, 12][:, None]
        ok = (rep12 >= .025) & (rep14 >= .025) & (tot >= .025) & (abs(geo12)[:, None] < .025) & (abs(geo14)[None, :] < .025)
        opp = (rep12 <= -.025) & (rep14 <= -.025)
        dxonly = np.concatenate([Sh[12, 14] - Sh[12, 12], Sh[14, 14] - Sh[14, 12]])
        print("%4d %.2f %+.2f | %.3f | %+.4f %+.4f  met %.1f %%  opposite %.1f %% | %+.4f %+.4f | %.4f | %.4f" % (na, fill, gap, Sh[12, 12].mean(), min(rep12.min(), rep14.min()),
              max(rep12.max(), rep14.max()), 100 * ok.mean(), 100 * opp.mean(), dxonly.min(), dxonly.max(), np.ptp(Sh[14, 14]), max(abs(geo12).max(), abs(geo14).max())))
