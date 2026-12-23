"""Where the surface points that left their grain had been: the points that left and a random sample of the others; and, on both grids, how the losses gather on contacts and what the two faces do there."""
import json, glob, math
from pathlib import Path
import numpy as np
import os; W = Path(os.environ.get("PILOTS", "pilots"))
def load(path):
    with np.load(path, allow_pickle=False) as st: return st["x"].astype(np.float32), st["mx"].astype(np.float32), float(st["host"][0])
def near(d): d[..., :2] -= np.round(d[..., :2]); return d
def left(x0, m0, x1, m1, n, nx):
    a, b = len(x0) // n, len(m0) // n; out = []
    for i in range(n):
        for x, m, keep in ((x1, m1, 1),):
            p, q = x[i * a:(i + 1) * a], m[i * b:(i + 1) * b]
            # coarse sieve first: only points far from every 8th material point are looked at closely
            r = np.sqrt((near(q[:, None] - p[None, ::8]) ** 2).sum(-1)).min(1) * nx; k = np.where(r > 1.2)[0]
            if len(k): r2 = np.sqrt((near(q[k, None] - p[None]) ** 2).sum(-1)).min(1) * nx; out += [i * b + int(j) for j, v in zip(k, r2) if v > 0.75]
    return np.array(out)
def around(x, m, who, n, nx):
    a, b = len(x) // n, len(m) // n; body = np.repeat(np.arange(n), a); res = []
    for s in who:
        d = np.sqrt((near(m[s][None] - x) ** 2).sum(-1)) * nx; i = s // b; o = body != i
        j = int(body[o][d[o].argmin()]); res.append((float(d[o].min()), len(set(body[o & (d < 1.5)])), int(((d < 1.5) & ~o).sum()), i, j))
    return res
for words, start, end, nx in (("6 cells", W / "B/load.part1.state_end_load.npz", W / "BS/k0.44m20.part2.state_end_hold.npz", 15), ("12 cells", W / "R/refined.npz", Path(sorted(glob.glob(str(W / "R/k4m20r.part*.state_stopped*.npz")))[-1]), 30)):
    x0, m0, _ = load(start); x1, m1, _ = load(end); s = left(x0, m0, x1, m1, 24, nx); rng = np.random.default_rng(2); every = rng.choice(len(m0), 400, replace=False)
    A, S = around(x0, m0, every, 24, nx), around(x0, m0, s, 24, nx)
    med = lambda r, k: float(np.median([q[k] for q in r])); share = lambda r: " ".join(f"{100 * np.mean([min(q[1], 4) == g for q in r]):.0f}" for g in range(5))
    print(f"{words}: {len(s)} of {len(m0)} left. median gap to another grain: all {med(A, 0):.2f}, left {med(S, 0):.2f} cells; own points near: {med(A, 2):.0f} / {med(S, 2):.0f}; other grains near (0 1 2 3 4+ in %): all {share(A)} | left {share(S)}")
    c = {}
    for q in S: c[tuple(sorted(q[3:5]))] = c.get(tuple(sorted(q[3:5])), 0) + 1
    print("   losses per contact:", sorted(c.values(), reverse=True), "on", len(c), "contacts;", sorted(c, key=lambda k: -c[k])[:6])
    # how the two faces of a contact slid past each other during the hold: mean motion of the material points within 1 cell of the other grain
    a = len(x0) // 24; body = np.repeat(np.arange(24), a); step = 1 if nx == 15 else 6; slip = {}
    for i in range(24):
        for j in range(i + 1, 24):
            p, q = x0[i * a:(i + 1) * a:step], x0[j * a:(j + 1) * a:step]; r = np.sqrt((near(p[:, None] - q[None]) ** 2).sum(-1)) * nx; lim = 1.0 if step == 1 else 1.6
            kp, kq = np.where(r.min(1) < lim)[0], np.where(r.min(0) < lim)[0]
            if len(kp) < 6 or len(kq) < 6: continue
            mp = near(x1[i * a:(i + 1) * a:step][kp] - p[kp]).mean(0); mq = near(x1[j * a:(j + 1) * a:step][kq] - q[kq]).mean(0)
            nrm = near(q[kq].mean(0) - p[kp].mean(0)) if True else None; cc = near((x0[j * a:(j + 1) * a].mean(0) if False else q[kq][0]) - p[kp][0]); u = near(q[kq] - q[kq][0]).mean(0) + q[kq][0]; w = near(p[kp] - p[kp][0]).mean(0) + p[kp][0]; g = near(u - w); g /= np.linalg.norm(g) + 1e-12
            rel = (mq - mp) * nx; slip[(i, j)] = (float(np.linalg.norm(rel - rel.dot(g) * g)), len(kp) + len(kq))
    hit, rest = [slip[k][0] for k in slip if k in c], [slip[k][0] for k in slip if k not in c]
    print(f"   slip of the two faces during the hold, cells: contacts that lost points: median {np.median(hit):.2f} (n {len(hit)}), the others: {np.median(rest):.2f} (n {len(rest)}); the three with most losses: {[round(slip[k][0], 2) for k in sorted(c, key=lambda k: -c[k])[:3] if k in slip]}")
