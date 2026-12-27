"""How far from a ball is a grain, and how far apart are the surfaces of neighbours.  Scratch."""
import numpy as np
from scipy.spatial import cKDTree


def shape_of(state, b):
    v, t = state.surface(b)
    a = v[t]
    A = 0.5 * np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1).sum()
    V = abs(state.volume(b))
    x = state.x[state.bed.pts_of[b]]
    w = np.sqrt(np.linalg.eigvalsh(np.cov((x - x.mean(0)).T)))                 # half axes of the ball of the same second moments, up to one factor
    # largest departure of the surface from the ball of the same volume round the mass centre, in % of its radius
    r = np.linalg.norm(v - x.mean(0), axis=1)
    R = (3 * V / (4 * np.pi)) ** (1 / 3)
    return dict(sphericity=float(np.pi ** (1 / 3) * (6 * V) ** (2 / 3) / A), longest_over_shortest=float(w[2] / w[0]), radius_scatter=float(np.std(r) / r.mean()))


def neighbour_gaps(state, cell_um):
    """Smallest distance between the surface points of two grains, for every pair that comes closer than 2.5 cells: a distance > 0 is empty space between them.
    (Points of one surface are 0.7 cell apart: where two surfaces touch the value is a few tenths of a cell; overlap cannot be told from it.)"""
    bed, P = state.bed, np.array([state.bed.lx, state.bed.ly])
    trees = []
    for b in range(bed.n):
        q = state.mx[bed.of[b]]
        trees.append(np.vstack([q + np.array([i * P[0], j * P[1], 0]) for i in (-1, 0, 1) for j in (-1, 0, 1)]))
    trees = [cKDTree(q) for q in trees]
    out = []
    for a in range(bed.n):
        va, ta = state.surface(a)
        for b in range(a + 1, bed.n):
            d, _ = trees[b].query(va)
            if d.min() < 2.5 * cell_um:
                kind = "AM-AM" if bed.is_am[a] and bed.is_am[b] else "SE-SE" if not bed.is_am[a] and not bed.is_am[b] else "AM-SE"
                out.append((kind, float(d.min() / cell_um)))
    return out


def outward(v, t):
    a = v[t]
    n = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
    if np.einsum("ij,ij->i", n, a.mean(1) - v.mean(0)).sum() < 0:
        n = -n
    N = np.zeros_like(v)
    for q in range(3):
        np.add.at(N, t[:, q], n / 6.0)                                         # a third of the triangle's area to every corner
    A = np.linalg.norm(N, axis=1)
    return N / np.maximum(A, 1e-15)[:, None], A


def facing(state):
    """For the surface of every electrolyte grain: distance to the surface of the nearest other grain, along the normal there (cells, < 0 overlap), with the area it stands for."""
    bed, P = state.bed, np.array([state.bed.lx, state.bed.ly])
    S = [(*state.surface(b), ) for b in range(bed.n)]
    N = [outward(v, t) for v, t in S]
    x, n, who = [], [], []
    for b in range(bed.n):
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                x.append(S[b][0] + np.array([i * P[0], j * P[1], 0])); n.append(N[b][0]); who.append(np.full(len(S[b][0]), b))
    x, n, who = np.vstack(x), np.vstack(n), np.concatenate(who)
    gap, area = [], []
    for a in np.flatnonzero(~bed.is_am):
        v = S[a][0]
        m = who != a
        lo, hi = v.min(0) - 0.6, v.max(0) + 0.6
        m &= ((x > lo) & (x < hi)).all(1)
        i = np.flatnonzero(m)
        d, k = cKDTree(x[i]).query(v)
        j = i[k]
        gap.append(np.einsum("ij,ij->i", v - x[j], n[j]) / bed.cell)
        gap[-1] = np.where(np.abs(gap[-1]) < d / bed.cell * 0.5, np.sign(gap[-1]) * d / bed.cell, gap[-1])      # seen from the side: take the plain distance
        area.append(N[a][1])
    return np.concatenate(gap), np.concatenate(area)


def facing_pairs(state, colours):
    """The same distances, kept apart by whether the two grains share a velocity field in the old program.  {'other field' / 'same field': (distances, areas)} for electrolyte surfaces."""
    bed, P = state.bed, np.array([state.bed.lx, state.bed.ly])
    S = [state.surface(b) for b in range(bed.n)]
    N = [outward(v, t) for v, t in S]
    out = {"other field": ([], []), "same field": ([], [])}
    for a in np.flatnonzero(~bed.is_am):
        v = S[a][0]
        best, col = np.full(len(v), np.inf), np.zeros(len(v), bool)
        near = np.full(len(v), np.inf)
        for b in range(bed.n):
            if b == a:
                continue
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    x = S[b][0] + np.array([i * P[0], j * P[1], 0])
                    if (x.min(0) > v.max(0) + 0.5).any() or (x.max(0) < v.min(0) - 0.5).any():
                        continue
                    d, k = cKDTree(x).query(v)
                    g = np.einsum("ij,ij->i", v - x[k], N[b][0][k])
                    g = np.where(np.abs(g) < 0.5 * d, np.sign(g) * d, g)
                    m = d < near
                    near[m], best[m], col[m] = d[m], g[m], colours[a] == colours[b]
        for name, m in (("same field", col), ("other field", ~col)):
            m = m & np.isfinite(near)
            out[name][0].append(best[m] / bed.cell); out[name][1].append(N[a][1][m])
    return {k: (np.concatenate(g), np.concatenate(a)) for k, (g, a) in out.items()}
