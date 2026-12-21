"""(i) alone: how often is a REAL time fluctuation named, and what do late events of another kind get called?  Rules = the authors' reference module."""
import sys, numpy as np
sys.path.insert(0, sys.argv[1] + "/v2_check"); import famdiag_rules_v2 as r
from collections import Counter
rng = np.random.default_rng(7); N = 6000
pub = np.array([.0183, -.0018, -.0020, .0581]); s = np.sqrt((pub ** 2).mean())
print("published f_AM end-value steps 10c->12c, 12c->14c of both seeds: %s -> rms %.4f, the jump = %.2f sigma" % (pub, s, .0581 / s))
u = {12: np.array([20, 300, 600, 900, 990]) / 990, 14: np.array([20, 300, 600, 900, 1155]) / 1155}
def ou(c, sig, tau):                     # stationary Gaussian frames with correlation time tau (in hold fractions); values at the five rows
    t = u[c]; K = sig ** 2 * np.exp(-abs(t[:, None] - t[None, :]) / tau) if tau > 0 else sig ** 2 * np.eye(5)
    return np.linalg.cholesky(K + 1e-18 * np.eye(5))
def draw(n, sig, tau, end, mean):        # rows of both grids, conditioned on the two published end values (common unknown mean = integrated by weighting)
    out = []
    for c, e in zip((12, 14), end):
        L = ou(c, sig, tau); K = L @ L.T; k = K[:4, 4] / K[4, 4]; cond = K[:4, :4] - np.outer(k, K[4, :4]); C = np.linalg.cholesky(cond + 1e-15 * np.eye(4))
        out.append(lambda m, e=e, k=k, C=C: np.r_[m + k * (e - m) + C @ rng.normal(size=4), e])
    v = sig ** 2 / 2; res = []
    for _ in range(n):
        m = rng.normal((end[0] + end[1]) / 2, np.sqrt(v)); res.append([f(m) for f in out])    # flat prior on the common mean
    return res
rows = lambda x: [int(round(v * 1e4)) for v in x]
print("true cause = time fluctuation (same mean on both grids).  jump size in sigma of a difference of two frames, correlation time tau of the hold")
for tau in (0.0, .1, .3):
    for ks in (1.0, 1.5, .0581 / s, 2.5, 3.0):
        sg = .0581 / (2 ** .5 * ks); line = []
        for ratio in (1.0, .5):
            a = draw(N, sg, tau, (.5300, .5881), None); b = draw(N, sg * ratio, tau, (.8098, .8078), None); c = Counter()
            for x, y in zip(a, b): c[r.class_i(r.diffs(rows(x[0]), rows(x[1])), r.diffs(rows(y[0]), rows(y[1])))[0]] += 1
            line.append("충족 %4.1f · 미충족 %4.1f · 판단 불가 %4.1f %%" % tuple(100 * c[k] / N for k in (r.MET, r.NOT, r.UNK)))
        print("  tau %.1f | %.2f sigma (frame sd %.4f) | s101 같은 크기: %s | s101 절반: %s" % (tau, ks, sg, line[0], line[1]))
print("other causes: planted difference d(u), frame sd as given on both seeds")
for lab, f in (("처음부터 지속 +0.0581", lambda x: .0581 + 0 * x), ("유지 시작부터 고르게 자람", lambda x: .0581 * x), ("u = 0.70 에서 한 번에 바뀌어 그대로", lambda x: .0581 * (x > .70)), ("u = 0.80 뒤에 바뀜", lambda x: .0581 * (x > .80)), ("u = 0.50 에서 바뀜", lambda x: .0581 * (x > .5))):
    for sg in (0.0, .003, .006, .012):
        c = Counter()
        for _ in range(3000):
            a = .53 + rng.normal(0, 1, 5) * sg; b = .53 + f(u[14]) + rng.normal(0, 1, 5) * sg; a[4], b[4] = .53, .5881
            p = .8098 + rng.normal(0, 1, 5) * sg; q = .8078 + rng.normal(0, 1, 5) * sg; p[4], q[4] = .8098, .8078
            c[r.class_i(r.diffs(rows(a), rows(b)), r.diffs(rows(p), rows(q)))[0]] += 1
        print("  %-28s frame sd %.3f | 충족 %5.1f · 미충족 %5.1f · 판단 불가 %5.1f %%" % (lab, sg, *(100 * c[k] / 3000 for k in (r.MET, r.NOT, r.UNK))))
