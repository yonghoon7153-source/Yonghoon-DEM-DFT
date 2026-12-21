"""Registered quantities on the toy pairs (same bed solved on 12c and 14c by the same lid mechanics): the only planted difference is the grid."""
import sys, os, itertools, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
from collections import Counter
P = []
K = 2 if len(sys.argv) > 2 and sys.argv[2] == "67" else 1      # 6c/7c beds: same 6:7 grid ratio, lengths halved so that dx = 1/12, 1/14
for sd in range(1, 17):
    f = ["p_c%d_s%d.npz" % (c // K, sd) for c in (12, 14)]
    if not all(map(os.path.exists, f)): continue
    d = {c: np.load(x) for c, x in zip((12, 14), f)}
    cl = {c: ((float(d[c]["zl"]) - d[c]["x"][:, 1]) / K, d[c]["m"], d[c]["am"]) for c in d}; lid = {c: float(d[c]["zl"]) / K for c in d}
    cells = r.cells_v2(cl, lid); p = {k: float(v) for k, v in r.parts(cells).items()}; same = r.same_phase(cl, lid)
    H = {c: d[c]["hold"] for c in d}
    u = {12: (20, 300, 600, 900, 990), 14: (20, 300, 600, 900, 1155)}; rows = {c: [int(round(1e4 * H[c][np.argmin(abs(H[c][:, 0] / H[c][-1, 0] - q / u[c][-1])), 3])) for q in u[c]] for c in d}
    dif = [float(x) for x in r.diffs(rows[12], rows[14])]; gaps = {c: d[c]["gaps"] / K for c in d}
    fe = {c: H[c][-1, 3] for c in d}; q = {c: H[c][len(H[c]) // 3:, 3] for c in d}
    P.append(dict(sd=sd, cells=cells, same=same, dif=dif, gaps=gaps, rows=rows, p=p, df=fe[14] - fe[12]))
    print("seed %d | f_end %.4f %.4f d %+.4f | mean f (last 2/3 of hold) %.4f %.4f d %+.4f · frame sd %.4f %.4f | d(1/3) %+.4f d(2/3) %+.4f | p_end %.3f %.3f | lid %.4f %.4f um phase %.2f %.2f | AM top gap %s %s" % (
        sd, fe[12], fe[14], fe[14] - fe[12], q[12].mean(), q[14].mean(), q[14].mean() - q[12].mean(), q[12].std(), q[14].std(), *dif, H[12][-1, 2], H[14][-1, 2], lid[12] - .5, lid[14] - .5, (lid[12] * 12) % 1, (lid[14] * 14) % 1, np.round(gaps[12], 3), np.round(gaps[14], 3)))
    print("        S %.4f -> %.4f | rep %+.4f %+.4f · geo %+.4f %+.4f · total %+.4f | same-phase dx only %s" % (cells[12, 12], cells[14, 14], p["rep12"], p["rep14"], p["geo12"], p["geo14"], p["total"], " ".join("%+.4f" % x for x in same)))
if len(P) > 1:
    c = Counter(); ci = Counter()
    for a, b in itertools.permutations(P, 2):
        fa, fb = (r.signal([float(x) for x in y["gaps"][12]], [float(x) for x in y["gaps"][14]]) for y in (a, b))
        c[r.one(r.class_iii({k: float(v) for k, v in a["cells"].items()}, {k: float(v) for k, v in b["cells"].items()}, fa, fb))] += 1
        ci[r.class_i(r.diffs(a["rows"][12], a["rows"][14]), r.diffs(b["rows"][12], b["rows"][14]))[0]] += 1
    print("target/control over all ordered seed pairs: (iii)", dict(c), "· (i)", dict(ci))
    print("|geo| >= 0.025 in %d of %d beds · median max|geo| %.4f · median max|rep| %.4f · corr(total, d f_end) %.2f · corr(total, mean-f difference) see rows" % (sum(max(abs(x["p"]["geo12"]), abs(x["p"]["geo14"])) >= .025 for x in P), len(P),
        np.median([max(abs(x["p"]["geo12"]), abs(x["p"]["geo14"])) for x in P]), np.median([max(abs(x["p"]["rep12"]), abs(x["p"]["rep14"])) for x in P]), np.corrcoef([x["p"]["total"] for x in P], [x["df"] for x in P])[0, 1]))
