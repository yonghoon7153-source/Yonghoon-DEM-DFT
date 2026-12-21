"""My own beds (not the authors'): lid-weighted AM mass share S_R0 with exact AM point layers and a continuous SE filling.
Independent re-implementation of the producer weight: quadratic B-spline x linear lid, from L4328-4330 / L4443."""
import numpy as np
R, RHO, AREA = 3.0, 4.85 / 1.64, 400.0

def weight(depth_um, dx_um, phase):
    """fraction of a point's mass that sits on lid-weighted nodes.  node k: c = clamp(k + 0.5 - L, 0, 1), L = lid in cells."""
    L = 50.0 + phase
    X = L - np.asarray(depth_um, float) / dx_um
    b = np.floor(X - 0.5); f = X - b
    out = 0.0
    for k, w in enumerate((0.5 * (1.5 - f) ** 2, 0.75 - (f - 1.0) ** 2, 0.5 * (f - 0.5) ** 2)):
        out = out + w * np.minimum(np.maximum(b + k + 0.5 - L, 0.0), 1.0)
    return out

_c = {}
def am_layers(c, dmax=0.45):
    """producer lattice of one AM sphere: layer depths below the rigid top and number of points (exact integer count)."""
    if c in _c: return _c[c]
    n = int(round(R / (0.5 / c)))                    # r / (dx/2) = 72, 84 (integer)
    j = np.arange(-n - 1, n + 1) + 0.5
    q2 = np.add.outer(j * j, j * j).ravel(); q2.sort()
    lay = np.arange(0, int(dmax * 2 * c) + 1)
    h = n - 0.5 - lay                                # height of the layer in units of dx/2
    cnt = np.searchsorted(q2, n * n - h * h, side="right")
    m = RHO * (4 / 3 * np.pi * R ** 3) / sum(np.searchsorted(q2, n * n - (i - n + 0.5) ** 2, side="right") for i in range(2 * n))
    _c[c] = ((lay + 0.5) * 0.5 / c, cnt.astype(float), m)
    return _c[c]

def am_mass(gaps, c, v, phase, squash=None):
    """lid-weighted AM mass of grains whose rigid tops sit gaps [um] below the lid (cloud lattice c, weights of grid v)."""
    d, k, m = am_layers(c)
    g = np.asarray(gaps, float)[..., None] + d
    if squash is not None: g = squash(g)
    return (weight(g, 1.0 / v, phase) * k * m).sum((-1, -2))

_x = (np.arange(4000) + 0.5) / 4000 * 0.45
def se_mass(fill, v, phase, gap=0.0):
    """continuous SE filling: area fraction `fill` of the lid plane, from depth `gap` down (AM caps not subtracted)."""
    return fill * AREA * (weight(_x + gap, 1.0 / v, phase) * (_x[1] - _x[0])).sum(-1)

def se_table(v, gap=0.0, n=400):
    ph = np.arange(n + 1) / n
    return ph, np.array([se_mass(1.0, v, p, gap) for p in ph])
