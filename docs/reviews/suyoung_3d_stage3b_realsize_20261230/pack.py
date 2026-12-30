"""Pure electrolyte beds for the follow-up of stage 3: one size or five sizes (equal volumes), placed loose (0.30) or brought together until they touch.
Periodic in x and y.  Neighbour lists through a tree, so a few thousand grains take minutes."""
import hashlib, math, sys, time
import numpy as np
from scipy.spatial import cKDTree

SIZES = (0.71, 0.80, 0.90, 1.15, 1.46)          # um; 10, 50 and 90 % of the volume from the measured powder, the two between them the middle in log


def grains(volume, sizes):
    each = volume / len(sizes)
    n = [int(round(each / (math.pi / 6 * d ** 3))) for d in sizes]
    return np.repeat(sizes, n) / 2.0


def loose(r, lx, phi, seed, clear=0.02):
    """Largest first, at random without overlap."""
    lz = (4 / 3 * math.pi * r ** 3).sum() / (phi * lx * lx)
    rng, r = np.random.default_rng(seed), np.sort(r)[::-1]
    P = np.empty((len(r), 3)); k = 0; tries = 0
    while k < len(r):
        q = np.array([rng.uniform(0, lx), rng.uniform(0, lx), rng.uniform(r[k] + clear, lz - r[k] - clear)])
        e = P[:k] - q
        e[:, :2] -= lx * np.round(e[:, :2] / lx)
        tries += 1
        if tries > 4000 * len(r):
            raise SystemExit("no room")
        if k == 0 or ((e ** 2).sum(1) >= (r[:k] + r[k] + clear) ** 2).all():
            P[k] = q; k += 1
    return P, r, lz


def pairs(c, r, lx, reach):
    """All pairs whose surfaces are closer than reach (periodic x, y through images)."""
    m = r.max()
    img, idx = [c], [np.arange(len(c))]
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            if sx or sy:
                q = c + np.array([sx * lx, sy * lx, 0.0])
                k = (q[:, 0] > -2 * m - reach) & (q[:, 0] < lx + 2 * m + reach) & (q[:, 1] > -2 * m - reach) & (q[:, 1] < lx + 2 * m + reach)
                img.append(q[k]); idx.append(np.flatnonzero(k))
    A, I = np.vstack(img), np.concatenate(idx)
    t = cKDTree(A)
    p = t.query_pairs(2 * m + reach, output_type="ndarray")
    i, j = I[p[:, 0]], I[p[:, 1]]
    first = np.minimum(p[:, 0], p[:, 1]) < len(c)
    p, i, j = p[first], i[first], j[first]
    keep = np.linalg.norm(A[p[:, 0]] - A[p[:, 1]], axis=1) < r[i] + r[j] + reach
    i, j = i[keep], j[keep]
    lo, hi = np.minimum(i, j), np.maximum(i, j)
    u = np.unique(np.stack([lo, hi], 1)[lo != hi], axis=0)
    return u[:, 0], u[:, 1]


def apart(c, r, lx, h, tol, rounds=6000):
    """Move overlapping spheres apart (each by half); None when it does not come below tol."""
    c = c.copy(); reach = 0.15; i, j = pairs(c, r, lx, reach); c0 = c.copy()
    for k in range(rounds):
        if np.abs(c - c0).max() > reach / 2 / 1.001:
            c[:, :2] %= lx
            i, j = pairs(c, r, lx, reach); c0 = c.copy()
        d = c[i] - c[j]
        d[:, :2] -= lx * np.round(d[:, :2] / lx)
        s = np.linalg.norm(d, axis=1)
        o = r[i] + r[j] - s
        w = np.maximum(r - c[:, 2], 0) - np.maximum(c[:, 2] + r - h, 0)
        worst = max(o.max(initial=0.0), np.abs(w).max())
        if worst < tol:
            return c, worst, k
        t = o > 0
        m = 0.5 * 1.2 * (o[t] / np.maximum(s[t], 1e-9))[:, None] * d[t]
        np.add.at(c, i[t], m); np.add.at(c, j[t], -m)
        c[:, 2] += w
    return None


def together(c, r, lx, h, tol=0.004, step=0.04, last=0.002):
    t0 = time.time()
    while step >= last:
        lower = h * (1 - step)
        q = c.copy(); q[:, 2] = r + (c[:, 2] - r) * (lower - 2 * r) / (h - 2 * r)
        got = apart(q, r, lx, lower, tol)
        if got is None:
            step *= 0.5
        else:
            c, h = got[0], lower
        print(f"  height {h:.3f} solid {(4/3*math.pi*r**3).sum()/(lx*lx*h):.4f} step {step:.3f} {'ok' if got else 'back'} {time.time()-t0:.0f} s", flush=True)
    return c, h


if __name__ == "__main__":
    kind, start, lx, high, seed = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    vol = lx * lx * high * 0.885
    r = grains(vol, SIZES if kind == "five" else (1.0,))
    c, r, h = loose(r, lx, 0.30, seed)
    print(kind, start, "grains", len(r), "start height %.2f" % h, flush=True)
    if start == "touch":
        c, h = together(c, r, lx, h)
    out = f"{kind}_{start}_{lx:g}_{seed}.npz"
    np.savez(sys.argv[6] + "/" + out, c=c, r=r, h=h, lx=lx)
    print(out, "solid %.4f" % ((4 / 3 * math.pi * r ** 3).sum() / (lx * lx * h)), hashlib.sha256(np.ascontiguousarray(np.column_stack([c, r])).tobytes()).hexdigest()[:16])
