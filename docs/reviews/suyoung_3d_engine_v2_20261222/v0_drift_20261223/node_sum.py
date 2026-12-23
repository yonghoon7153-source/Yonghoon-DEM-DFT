"""One grid node of a full region: 216 points (8 per cell) add weight x mass and weight x mass x velocity in float32.  Bias of (p / m) / v - 1 for different orders of arrival."""
import numpy as np
f = np.float32; rng = np.random.default_rng(2)
def nodes(n):
    off = rng.uniform(0, 1, (n, 1, 3)); g = (np.stack(np.meshgrid(*[np.arange(6)] * 3, indexing="ij"), -1).reshape(1, 216, 3) + 0.5) * 0.5 - 1.5
    d = np.abs(g + (off - 0.5) * 0.5)
    w = np.where(d < 0.5, 0.75 - d ** 2, np.where(d < 1.5, 0.5 * (1.5 - d) ** 2, 0)).prod(-1).astype(f)
    return w                                                    # n x 216
def add(a, order):
    s = np.zeros(len(a), f); a = np.take_along_axis(a, order, 1)
    for k in range(a.shape[1]): s = s + a[:, k]
    return s
n = 60000; w = nodes(n); lattice = np.broadcast_to(np.arange(216), (n, 216)).copy()
rnd = lambda: np.argsort(rng.random((n, 216)), 1)
for mp in (f(0.7312), f(0.5203), f(0.9871)):
    row = []
    for v in (0.30444881, 0.12177952, 0.0243559):
        a, b = w * mp, w * f(mp * f(v)); A = rnd(); B = rnd()
        for name, x, y in (("lattice", lattice, lattice), ("random, same", A, A), ("random, each its own", A, B)):
            q = (add(b, y) / add(a, x)).astype(np.float64) / np.float64(f(mp * f(v))) * np.float64(mp) - 1
            row.append(f"{name} {q.mean():+.1e}")
    print("mass", mp, "|", " · ".join(row[:3]), "|", " · ".join(row[3:6]), "|", " · ".join(row[6:]), f"(+- {q.std() / n ** 0.5:.0e})")
