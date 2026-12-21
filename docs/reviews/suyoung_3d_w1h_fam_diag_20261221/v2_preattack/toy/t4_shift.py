"""usage: t4_shift.py state.npz n_phase steps [servo speed factor] - pure lid-phase change in the dynamics (same grid spacing, same bed, sub-cell move of bed+lid+floor),
then the registered cross decomposition between every pair of phases: rep(p) = S(v';p) - S(v;p), geo(v) = S(v;p') - S(v;p)."""
import sys, itertools, numpy as np, toy2d_b as T
path, n, steps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fac = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
def weight(g, dx, L):
    X = L - np.asarray(g) / dx; b = np.floor(X - .5); f = X - b; o = 0.0
    for k, w in enumerate((.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2)): o = o + w * np.clip(b + k + .5 - L, 0, 1)
    return o
def S(cloud, dx, L): g, m, am = cloud; e = m * weight(g, dx, L); return e[am].sum() / e.sum()
out = []
for j in range(n):
    s = T.restore(path); sh = j / n * s.dx; s.lf = s.zf / s.dx + j / n; s.x[:, 1] += sh; s.zl += sh; s.zf += sh; s.vslow *= fac
    frozen = (s.zl - s.x[:, 1], s.m.copy(), s.am.copy()); L0 = s.zl / s.dx
    s.hold(steps); h = np.array([(a[1], a[3], a[4], a[2]) for a in s.hist]); q = h[len(h) // 2:]
    out.append(dict(phase0=L0 % 1, L=s.zl / s.dx, cloud=s.cloud(), f=(q[:, 1] * q[:, 2]).sum() / q[:, 1].sum(), fsd=q[:, 2].std(), p=q[:, 1].mean(), S0=S(frozen, s.dx, L0), gap=s.top_gaps().min(), dx=s.dx, segap=np.percentile(s.zl - s.x[~s.am, 1], 0.2)))
    o = out[-1]; print("start phase %.2f end %.2f | f_AM (2nd half) %.4f sd %.4f p %.3f | S frozen cloud %.4f · after hold %.4f | AM top gap %+.4f um · SE 0.2%% gap %+.4f" % (o["phase0"], o["L"] % 1, o["f"], o["fsd"], o["p"], o["S0"], S(o["cloud"], o["dx"], o["L"]), o["gap"], o["segap"]), flush=True)
rep, geo, tot, df = [], [], [], []; cls = dict(met=0, geo=0, small=0, other=0)
for a, b in itertools.permutations(range(n), 2):
    A, B = out[a], out[b]; dx = A["dx"]; c = {(0, 0): S(A["cloud"], dx, A["L"]), (1, 0): S(A["cloud"], dx, B["L"]), (0, 1): S(B["cloud"], dx, A["L"]), (1, 1): S(B["cloud"], dx, B["L"])}
    r = (c[1, 0] - c[0, 0], c[1, 1] - c[0, 1]); g = (c[0, 1] - c[0, 0], c[1, 1] - c[1, 0]); t = c[1, 1] - c[0, 0]
    rep += r; geo += g; tot.append(t); df.append(B["f"] - A["f"])
    k = "geo" if max(map(abs, g)) >= .025 else "met" if min(r) >= .025 and t >= .025 else "small" if max(map(abs, r)) < .025 else "other"; cls[k] += 1
fr = [o["S0"] for o in out]
print("frozen cloud: S range %.4f (all of it is 'rep', geo = 0)" % np.ptp(fr))
print("after the hold: |rep| max %.4f · |geo| max %.4f median %.4f · |total| max %.4f · |df_AM| max %.4f · corr(total, df_AM) %.2f · corr(rep mean, df) %.2f" % (np.max(np.abs(rep)), np.max(np.abs(geo)), np.median(np.abs(geo)), np.max(np.abs(tot)), np.max(np.abs(df)), np.corrcoef(tot, df)[0, 1], np.corrcoef(np.reshape(rep, (-1, 2)).mean(1), df)[0, 1]))
print("registered (iii) rows over %d ordered pairs: %s" % (len(tot), cls))
