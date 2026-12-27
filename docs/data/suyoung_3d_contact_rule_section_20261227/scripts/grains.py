"""Grains of one state as closed surfaces, and their cut with a vertical plane.  Scratch for the seminar figure.

The engine keeps surface points on every grain: they start on the exact ball and move with the speed of their own grain.  The surface drawn here = those points joined by
the triangles of the ball they started on; between them the surface keeps the bulge of the ball (so the grains as poured are exact circles in a cut).  Nothing is smoothed.
A surface point that has lost its grain (more than FAR cells from every material point of its own grain; old rule only) is left out and its neighbours are joined.
The material points themselves are only used to check the surfaces."""
import numpy as np
from scipy.spatial import ConvexHull, cKDTree

FAR = 0.75                                                        # cells; as poured the farthest is 0.51, in the bed pressed with the new rule 0.72


def icosphere(level):
    g = (1 + 5 ** 0.5) / 2
    v = np.array([(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)], float)
    v /= np.linalg.norm(v, axis=1)[:, None]
    f = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
    for _ in range(level):
        e = np.sort(np.vstack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), axis=1)
        u, inv = np.unique(e, axis=0, return_inverse=True)
        inv = inv.ravel()
        m = v[u].mean(1)
        m /= np.linalg.norm(m, axis=1)[:, None]
        a, b, c = (inv[i * len(f):(i + 1) * len(f)] + len(v) for i in range(3))
        f = np.vstack([np.column_stack([f[:, 0], a, c]), np.column_stack([f[:, 1], b, a]), np.column_stack([f[:, 2], c, b]), np.column_stack([a, b, c])])
        v = np.vstack([v, m])
    return v, f


BALL = {5: icosphere(5)}


def fine_ball(d, level):
    """Weights that put the vertices of a fine ball into the triangles of the coarse one (directions d): (corner numbers, weights with the bulge), triangles of the fine ball."""
    v, f = BALL[level]
    h = ConvexHull(d)
    s = h.simplices
    M = np.linalg.inv(np.transpose(d[s], (0, 2, 1)))              # direction = M^-1 .. : weights of the three corners along the ray
    w = np.einsum("tij,vj->vti", M, v)
    t = np.argmax(w.min(2), axis=1)
    w = w[np.arange(len(v)), t]
    assert w.min() > -1e-6, w.min()
    return s[t], w.clip(0), f                                     # sum of weights >= 1: the bulge (on the ball the weighted corners lie exactly on it)


class Bed:
    def __init__(self, path):
        z = np.load(path, allow_pickle=False)
        self.__dict__.update({k: z[k] for k in z.files})
        self.lx, self.ly = float(self.lx_um), float(self.ly_um)
        self.n, self.cell = len(self.body_material), self.lx / int(self.nx)
        self.period = np.array([self.lx, self.ly])
        self.lid0 = (float(self.z_lid0) - float(self.z_floor)) * self.lx
        self.of = [np.flatnonzero(self.mbody == b) for b in range(self.n)]
        self.pts_of = [np.flatnonzero(self.body == b) for b in range(self.n)]
        self.is_am = self.body_material == 0
        self.volume0 = 4 / 3 * np.pi * self.radius_um ** 3
        self.dirs = []                                            # directions of the surface points seen from the centre of the ball they were made on
        for b in range(self.n):
            q = self.fold(self.mx[self.of[b]] - self.mx[self.of[b]][0])
            A = np.column_stack([2 * q, np.ones(len(q))])
            c = np.linalg.lstsq(A, (q ** 2).sum(1), rcond=None)[0][:3]
            d = q - c
            assert np.ptp(np.linalg.norm(d, axis=1)) < 1e-5
            self.dirs.append(d / np.linalg.norm(d, axis=1)[:, None])

    def fold(self, q):
        q = np.array(q, float)
        for a in (0, 1):
            q[:, a] -= np.round(q[:, a] / self.period[a]) * self.period[a]
        return q

    def centre(self, q):
        c = np.zeros(3)
        c[2] = q[:, 2].mean()
        for a in (0, 1):
            t = 2 * np.pi * q[:, a] / self.period[a]
            c[a] = self.period[a] / (2 * np.pi) * np.arctan2(np.sin(t).mean(), np.cos(t).mean())
        c += self.fold(q - c).mean(0)
        c[:2] %= self.period
        return c


class State:
    """x, mx in um above the floor; every grain in one piece (not cut by the periodic sides)."""
    def __init__(self, bed, path=None):
        self.bed = bed
        if path is None:
            x, mx, self.lid, self.steps = bed.x, bed.mx, bed.lid0, 0
        else:
            with np.load(path, allow_pickle=False) as st:
                if str(st["bed"]) != str(bed.fingerprint):
                    raise SystemExit(f"{path}: another bed")
                um = lambda a: (np.asarray(a, float) - np.array([0, 0, float(bed.z_floor)])) * bed.lx
                x, mx, self.lid, self.steps = um(st["x"]), um(st["mx"]), (float(st["host"][0]) - float(bed.z_floor)) * bed.lx, int(st["host"][1])
                F = np.asarray(st["F"], float)
                self.det = np.linalg.det(F if "legacy" in str(st["settings"]) else F + np.eye(3))
        self.x, self.mx = np.empty_like(x), np.empty_like(mx)
        self.c, self.v, self.t, self.left_out = np.empty((bed.n, 3)), [], [], np.zeros(bed.n, int)
        self.far = np.empty(len(mx))
        for b in range(bed.n):
            p, m = bed.pts_of[b], bed.of[b]
            c = bed.centre(x[p])
            self.c[b] = c
            self.x[p] = c + bed.fold(x[p] - c)
            self.mx[m] = c + bed.fold(mx[m] - c)
            self.far[m] = cKDTree(self.x[p]).query(self.mx[m])[0] / bed.cell
            keep = self.far[m] <= FAR
            self.left_out[b] = int((~keep).sum())
            corners, w, tri = fine_ball(bed.dirs[b][keep], 5)
            q = self.mx[m][keep] - c
            self.v.append(c + np.einsum("vk,vkj->vj", w, q[corners]))
            self.t.append(tri)

    def surface(self, b):
        return self.v[b], self.t[b]

    def volume(self, b):
        v, t = self.surface(b)
        a = v[t] - self.c[b]
        return abs(float(np.einsum("ij,ij->i", a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() / 6.0))

    def loops(self, b, axis, at):
        """Closed polygons (horizontal coordinate, height) in which the surface of grain b cuts the plane [axis] = at.  All periodic copies in the direction of the axis."""
        v, t = self.surface(b)
        out, P = [], self.bed.period[axis]
        for shift in (-P, 0.0, P):
            d = v[:, axis] + shift - at
            d = np.where(np.abs(d) < 1e-9, 1e-9, d)
            if d.min() > 0 or d.max() < 0:
                continue
            up = d > 0
            side = up[t]
            cut = np.flatnonzero(side.any(1) & ~side.all(1))
            nxt, where = {}, {}
            for a in t[cut]:
                ends = {}
                for q in range(3):
                    p, r = int(a[q]), int(a[(q + 1) % 3])
                    if up[p] != up[r]:
                        key = (min(p, r), max(p, r))
                        ends["in" if up[p] else "out"] = key      # one sense all round, since all triangles are turned alike
                        if key not in where:
                            i, j = key
                            where[key] = v[i] + d[i] / (d[i] - d[j]) * (v[j] - v[i])
                nxt[ends["in"]] = ends["out"]
            while nxt:
                k, loop = next(iter(nxt)), []
                while k in nxt:
                    loop.append(where[k])
                    k = nxt.pop(k)
                out.append(np.array(loop)[:, [1 - axis, 2]])
        return out


def area(q):
    x, z = q[:, 0], q[:, 1]
    return 0.5 * float(np.sum(x * np.roll(z, -1) - np.roll(x, -1) * z))
