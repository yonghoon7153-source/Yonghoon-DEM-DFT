"""Every finished toy pair (only the grid differs) through the registered rules with a perfectly QUIET control seed."""
import sys, os, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
q = r.signal([1.0] * 2, [1.0] * 2); quiet = {(v, p): .5 for v in (12, 14) for p in (12, 14)}; n = 0; X = []
for K, tag in ((1, "12c/14c"), (2, "6c/7c ")):
    for sd in range(1, 17):
        f = ["p_c%d_s%d.npz" % (c // K, sd) for c in (12, 14)]
        if not all(map(os.path.exists, f)): continue
        d = {c: np.load(x) for c, x in zip((12, 14), f)}; u = {12: (20, 300, 600, 900, 990), 14: (20, 300, 600, 900, 1155)}
        cl = {c: ((float(d[c]["zl"]) - d[c]["x"][:, 1]) / K, d[c]["m"], d[c]["am"]) for c in d}; lid = {c: float(d[c]["zl"]) / K for c in d}
        H = {c: d[c]["hold"] for c in d}; rows = {c: [int(round(1e4 * H[c][np.argmin(abs(H[c][:, 0] / H[c][-1, 0] - a / u[c][-1])), 3])) for a in u[c]] for c in d}
        cells = r.cells_v2(cl, lid); p = {k: float(v) for k, v in r.parts(cells).items()}; dd = r.diffs(rows[12], rows[14])
        i = r.class_i(dd, (r.F(0), r.F(0)))[0]; s = r.signal([float(x) / K for x in d[12]["gaps"]], [float(x) / K for x in d[14]["gaps"]])
        ii, iii = r.one(r.class_ii(s, q)), r.one(r.class_iii(cells, quiet, s, q)); df = H[14][-1, 3] - H[12][-1, 3]; X.append((df, p["total"], max(abs(p["rep12"]), abs(p["rep14"])), max(abs(p["geo12"]), abs(p["geo14"])), iii, i))
        print("%s seed %2d | end jump %+.4f | mid-hold %+.4f %+.4f | static: rep %+.4f %+.4f geo %+.4f %+.4f total %+.4f | (i) %s · (ii) %s · (iii) %s · (iv) %s" % (tag, sd, df, *map(float, dd), p["rep12"], p["rep14"], p["geo12"], p["geo14"], p["total"], i, ii, iii, r.class_iv(i, ii, iii)))
A = np.array([x[:4] for x in X]); print("pairs %d · jump %+.3f – %+.3f · corr(jump, static total) %.2f · (iii) named %d · jumps >= 0.05: %d, any name %d" % (len(X), A[:, 0].min(), A[:, 0].max(), np.corrcoef(A[:, 0], A[:, 1])[0, 1], sum(x[4] == r.MET for x in X), sum(x[0] >= .05 for x in X), sum(x[0] >= .05 and r.MET in (x[4], x[5]) for x in X)))
