"""How well ions and electrons get through a pressed bed: its conductivity as a part of that of the grains, from the surface points of one state (3D MPM, engine v2).

DEVELOPMENT_DATA_ONLY, physics_result false.  Reads, never runs: NumPy and SciPy, no graphics card.

shape       a grain is what its surface encloses (the surfaces of scripts/suyoung_3d_contact_area.py).  It has an unknown of its own in every voxel that it reaches into; two of them that
            lie side by side conduct with the part of the face between them that lies inside the grain (cut cells; within a voxel the surface is a plane).  Grains that lie in each other
            share what both claim: each goes as far as the middle between the two surfaces.  Whole voxels fit between the sides of the box and between floor and lid.
carrier     ions go through SE, electrons through AM.  Inside a grain the conductivity is 1; pores and the other kind of grain carry nothing.
touching    two grains of the carrier are one in a voxel at whose middle their surfaces stand at most TOUCH apart, the limit of the contact area reader.  The necks between the grains are then
            as wide as the contacts, and what they cost (constriction) is in the answer.
edge        the flow crowds at the edge of a contact, as in the field at the end of a slit: potential sqrt(r) sin(angle / 2).  A voxel whose middle lies outside, but the edge less than half a
            voxel from it, lets through what that field sends through its touching part, per difference of the two unknowns; the same field stands at the edge of what touches floor and lid.
            The edge is searched for along the slope of the gap, not taken from that slope: pressed surfaces part slowly.  Nothing is fitted.  Pressed balls whose conductance is known, at any
            place and in any direction in the voxels: 0.3 to 0.7 % too little on average, a single contact within 3 % from 5 voxels of width on and within 7 % from 3 on.
boundary    what a boundary between two grains resists by itself, given as a length of the same material (um) = resistance (Ohm cm2) x conductivity (S/cm) x 1e4: 0.05 Ohm cm2 at 3 mS/cm
            are 1.5 um.  0 unless asked for.  It counts with the area of the boundary.
across      z: from the floor (1) to the lid (0), which touch a grain by the same limit.  x, y: a mean fall of 1 per um, the box repeats; nothing passes floor and lid.
f           conductivity of the bed / of the grains (no unit).  f_z_inner: the same flow with the fall between 1/4 and 3/4 of the height, without the two ends.  level_z: mean potential of
            the carrier in every layer of voxels, floor 1, lid 0.
f_z_inside  z once more, with plates that do not press but cut: the bed is held where the planes at 1/4 and 3/4 of the height (the nearest between two layers) cut the carrier.  Nothing in it
            depends on how floor and lid touch the grains: for beds that are being opened, where the lid still stands on AM and has left the SE.
transport tortuosity   volume part of the carrier / f, no square root (CLAUDE.md: tau2 of the literature).  Volume part: from the surfaces, not from the voxels.
network     beside it, from the contact areas alone: every contact 2 sqrt(area / pi), floor and lid 4 sqrt(area / pi), grains that resist nothing.

An answer is given only if the search came to its end, by the residual taken once more from the equations themselves, and if what flows in, what flows out and what the grains burn (sum of
conductance x fall^2, whose error is of second order) agree within FLOW.  An axis that gives no answer is None and says why in not_read; the others stand.
No way through: f = 0, tortuosity None.

The reader of 31 December 2026 gave every voxel to one grain: narrow contacts read 3 to 7 % too low (up to 17 % where the contact ran through the middles of a layer of voxels), and two grains
that met just there were not joined at all (docs/data/suyoung_3d_transport_20261231/README.md).
"""
import math

import numpy as np
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import splu, spsolve

import suyoung_3d_contact_area as A

LABEL = "DEVELOPMENT_DATA_ONLY"
VOXEL = 0.5                     # cells of the engine
TOUCH = A.TOUCH
BAND = (0.25, 0.75)             # of the height
LEAST = 0.01                    # faces of which a smaller part lies inside the grain are left out
TILT = 1e-3                     # no plane is flatter against the voxels: one that lies just between two layers belongs to both by halves, whichever way its last digits fall
RESIDUAL, FLOW, MOST = 1e-8, 1e-4, 20_000
AXES = "xyz"


class Grid:
    def __init__(self, sides_um, floor_um, lid_um, voxel_um):
        size = np.array([sides_um[0], sides_um[1], lid_um - floor_um], float)
        self.n = tuple(max(1, int(round(q))) for q in size / voxel_um)
        self.h, self.size, self.from_um = size / self.n, size, np.array([0.0, 0.0, floor_um])
        self.face = np.array([self.h[1] * self.h[2], self.h[0] * self.h[2], self.h[0] * self.h[1]])

    def middles(self, at):
        return self.from_um + (np.asarray(at) + 0.5) * self.h


def near(skin, p, chunk=40_000):
    """(signed distance, direction outwards) of many places."""
    parts = [skin.nearest(p[a:a + chunk], np.inf) for a in range(0, len(p), chunk)]
    return np.concatenate([q[0] for q in parts]), np.concatenate([q[1] for q in parts])


def from_grains(skins, grain, p, grid):
    """Signed distance of every place from the surface of the grain that is named for it."""
    out, order = np.empty(len(p)), np.argsort(grain, kind="stable")
    for at in np.split(order, np.flatnonzero(np.diff(grain[order])) + 1) if len(order) else []:
        s = skins[grain[at[0]]]
        out[at] = near(s, s.centre + A.folded(p[at] - s.centre, grid.size[:2]))[0]
    return out


def to_the_edge(p, way, gap, touch_um, most):
    """How far it is from places beside a contact, along way, to where the gap is no wider than touch_um; inf where that is farther than most.  gap(places, which of them)."""
    out, way = np.full(len(p), np.inf), way / np.maximum(np.linalg.norm(way, axis=1), 1e-30)[:, None]
    k = np.arange(len(p))
    k = k[gap(p + most * way, k) <= touch_um]
    low, high = np.zeros(len(k)), np.full(len(k), most)
    for _ in range(5):
        middle = 0.5 * (low + high)
        closed = gap(p[k] + middle[:, None] * way[k], k) <= touch_um
        low, high = np.where(closed, low, middle), np.where(closed, middle, high)
    out[k] = 0.5 * (low + high)
    return out


def pieces(i, j, n):
    return connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(n, n)), directed=False)[1]


# ---------------------------------------------------------------------------
# 1. Planes in squares and voxels, and the field at the edge of a contact
# ---------------------------------------------------------------------------

def part_of_square(e, normal, h):
    """Part of the side of a voxel (sides h [2]) in which e + normal . u is below 0, u from its middle."""
    (a, b), t = np.moveaxis(np.maximum(np.abs(normal), TILT) * h, -1, 0), np.abs(e)
    most, least = 0.5 * (a + b), 0.5 * np.abs(a - b)
    away = np.where(t >= most, 0.0, np.where(t <= least, 0.5 - t / np.maximum(a, b), (most - t) ** 2 / (2.0 * a * b)))
    return np.where(e > 0.0, away, 1.0 - away)


def in_a_voxel(e, normal, h):
    """(part of a voxel in which e + normal . x is below 0, x from its middle; area of the plane inside the voxel).  e is a distance, normal has length 1."""
    m = np.maximum(np.abs(normal), TILT) * h
    a, total = -np.asarray(e, float) + 0.5 * m.sum(-1), m.sum(-1)
    over = lambda q, k: np.maximum(q, 0.0) ** k
    one, two = [a - m[..., k] for k in range(3)], [a - total + m[..., k] for k in range(3)]
    by = lambda k: over(a, k) - sum(over(q, k) for q in one) + sum(over(q, k) for q in two) - over(a - total, k)
    return np.clip(by(3) / (6.0 * m.prod(-1)), 0.0, 1.0), np.maximum(by(2) / (2.0 * m.prod(-1)), 0.0) * math.prod(h)


def beside_an_edge(out, up):
    """What the touching part of a voxel lets through per difference of the two potentials in its middle, in voxel sides: the middle lies out (0 to 1/2) beyond the edge of the contact and up from its
    plane, the voxel is touched from there on.  Field sqrt(r) sin(angle / 2) on one side of the plane, the same with the other sign on the other."""
    r = np.maximum(np.hypot(out, up), 1e-9)
    return np.sqrt(np.maximum(0.5 - out, 0.0)) / (2.0 * np.sqrt(r) * np.sqrt(np.maximum(0.5 * (1.0 + out / r), 1e-12)))


# ---------------------------------------------------------------------------
# 2. The grains in the voxels
# ---------------------------------------------------------------------------

def reached(skins, grid, carrier, touch_um):
    """One line for every grain in every voxel into which it may reach, in the order of the voxels: voxel, grain, signed distance of the middle from its surface (-inf: far inside), direction outwards.  Of the other
    kind of grain only the voxels near its surface."""
    half, lines = 0.5 * float(np.linalg.norm(grid.h)), []
    for g, s in enumerate(skins):
        reach = s.far + half + touch_um
        low, high = np.floor((s.centre - reach - grid.from_um) / grid.h).astype(int), np.ceil((s.centre + reach - grid.from_um) / grid.h).astype(int)
        low[2], high[2] = max(low[2], 0), min(high[2], grid.n[2])
        at = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(low, high)], indexing="ij"), -1).reshape(-1, 3)
        p = grid.middles(at)
        r, least = np.linalg.norm(p - s.centre, axis=1), float(np.linalg.norm(s.place - s.centre, axis=1).min())
        shell = r > least - 2.0 * half                                                       # the others lie farther inside than any face of theirs reaches out
        keep = r <= reach if carrier[g] else (r <= reach) & shell
        at, p, shell = at[keep], p[keep], shell[keep]
        d, out = np.full(len(p), -np.inf), np.zeros((len(p), 3), np.float32)
        if shell.any():
            d[shell], out[shell] = near(s, p[shell])
        keep = d < half + touch_um
        at = at[keep]
        lines.append((np.ravel_multi_index((at[:, 0] % grid.n[0], at[:, 1] % grid.n[1], at[:, 2]), grid.n), np.full(len(at), g, np.int32), d[keep], out[keep]))
    voxel, grain, d, out = (np.concatenate(q) for q in zip(*lines))
    order = np.argsort(voxel, kind="stable")
    return voxel[order], grain[order], d[order], out[order]


def between_two(i, j, voxel, d, out):
    """Whether the plane between two grains is theirs alone: at its place nearest to the middle of the voxel no third grain lies deeper than they do."""
    alone, most = np.ones(len(i), bool), int(np.bincount(np.cumsum(np.diff(voxel, prepend=-1) != 0)).max()) if len(voxel) else 0
    with np.errstate(invalid="ignore"):
        off, half, way = 0.5 * (d[i] - d[j]), 0.5 * (d[i] + d[j]), out[i] - out[j]
        way = way / np.maximum(np.linalg.norm(way, axis=1), 1e-30)[:, None]
        for step in range(1 - most, most):
            k = np.clip(i + step, 0, len(voxel) - 1)
            other = (k == i + step) & (voxel[k] == voxel[i]) & (k != i) & (k != j)
            alone &= ~other | (d[k] - off * (way * out[k]).sum(1) >= half - 1e-9)
    return alone


class Net:
    """The unknowns of one kind of carrier (one line of reached() each) and what joins them: faces per axis (line below, line above, part of the face inside the grain), meet (two grains that touch at the middle
    of a voxel: lines, area of the contact in it), edge (beside a contact: lines, touching area, what the field at the edge lets through), floor and lid (lines, um)."""

    def __init__(self, skins, grid, carrier, touch_um):
        self.grid = grid
        voxel, grain, d, out = reached(skins, grid, carrier, touch_um)
        mine, h = carrier[grain], grid.h
        e, plane, shared = d.copy(), out.copy(), np.zeros(len(d), bool)                       # the end of a grain: its surface, or the middle between it and one that it touches
        side, meet, edge = float(h.mean()), [], []
        for k in range(1, len(skins)):
            i = np.flatnonzero(voxel[k:] == voxel[:-k])
            if not len(i):
                break
            j = i + k
            some = mine[i] | mine[j]
            i, j = i[some], j[some]
            gap, both = d[i] + d[j], mine[i] & mine[j]
            touch = gap <= np.where(both, touch_um, 0.0)
            for a, b in ((i[touch], j[touch]), (j[touch], i[touch])):
                with np.errstate(invalid="ignore"):
                    middle = np.nan_to_num(0.5 * (d[a] - d[b]), nan=0.0, posinf=np.inf, neginf=-np.inf)
                m = ~shared[a] | (middle > e[a])
                a, b, middle = a[m], b[m], middle[m]
                q = out[a] - out[b]
                e[a], plane[a], shared[a] = middle, q / np.maximum(np.linalg.norm(q, axis=1), 1e-30)[:, None], True
            m = touch & both
            meet.append((i[m], j[m]))
            m = both & ~touch & np.isfinite(gap)
            i, j, gap = i[m], j[m], gap[m]
            m = gap - touch_um < 0.5 * side * np.linalg.norm(out[i] + out[j], axis=1)            # between convex surfaces the gap closes later than its slope says, not sooner
            edge.append((i[m], j[m]))
        self.grain, self.layer = grain, voxel % grid.n[2]
        finite = np.isfinite(e)
        self.full, area = np.ones(len(e)), np.zeros(len(e))
        self.full[finite], area[finite] = in_a_voxel(e[finite], plane[finite], h)
        self.full[~mine] = 0.0
        i, j = (np.concatenate([q[k] for q in meet]) if meet else np.zeros(0, int) for k in (0, 1))
        self.meet = i, j, area[i] * between_two(i, j, voxel, d, out)
        i, j = (np.concatenate([q[k] for q in edge]) if edge else np.zeros(0, int) for k in (0, 1))
        place = grid.middles(np.column_stack(np.unravel_index(voxel[i], grid.n)))
        beyond = to_the_edge(place, -(out[i] + out[j]), lambda q, k: from_grains(skins, grain[i[k]], q, grid) + from_grains(skins, grain[j[k]], q, grid), touch_um, 0.5 * side) / side
        m = np.isfinite(beyond)
        i, j, beyond = i[m], j[m], beyond[m]
        middle = 0.5 * (d[i] - d[j])
        turned = out[i] - out[j]
        turned /= np.maximum(np.linalg.norm(turned, axis=1), 1e-30)[:, None]
        self.edge = i, j, (0.5 - beyond) * in_a_voxel(middle, turned, h)[1] * between_two(i, j, voxel, d, out), side * beside_an_edge(beyond, np.abs(middle) / side)
        self.faces = self._faces(voxel, grain, e, plane, finite, mine)
        self.floor, self.lid = (self._plate(s, voxel, grain, d, out, mine, skins, touch_um) for s in (0, 1))

    def _faces(self, voxel, grain, e, plane, finite, mine):
        n, h, faces, own = self.grid.n, self.grid.h, [], np.flatnonzero(mine)
        many = math.prod(n)
        key = grain[own].astype(np.int64) * many + voxel[own]
        order = np.argsort(key, kind="stable")
        key, lines = key[order], own[order]
        for axis, step in enumerate((n[1] * n[2], n[2], 1)):
            place = (voxel[lines] // step) % n[axis]
            last = place == n[axis] - 1
            want = key + np.where(last, step * (1 - n[axis]), step)
            at = np.minimum(np.searchsorted(key, want), len(key) - 1)
            hit = key[at] == want
            if axis == 2:
                hit &= ~last
            i, j = lines[hit], lines[at[hit]]
            u, v = (q for q in range(3) if q != axis)
            fi, fj = finite[i].astype(float), finite[j].astype(float)
            by = fi + fj
            cut = by > 0
            part = np.ones(len(i))
            i_, j_, fi, fj, by = i[cut], j[cut], fi[cut], fj[cut], by[cut]
            # the plane at the middle of the face, as each of its two voxels sees it
            low, high = (np.where(f > 0, np.where(f > 0, e[q], 0.0) + s * 0.5 * h[axis] * plane[q, axis], 0.0) for f, q, s in ((fi, i_, 1.0), (fj, j_, -1.0)))
            normal = (plane[i_] * fi[:, None] + plane[j_] * fj[:, None]) / by[:, None]
            part[cut] = part_of_square((low + high) / by, normal[:, [u, v]], h[[u, v]])
            m = part > LEAST
            faces.append((i[m], j[m], part[m]))
        return faces

    def _plate(self, wall, voxel, grain, d, out, mine, skins, touch_um):
        """(lines, um) of what touches the floor (0) or the lid (1)."""
        h, z = self.grid.h, self.grid.from_um[2] + wall * self.grid.size[2]
        i, side = np.flatnonzero(mine & (self.layer == wall * (self.grid.n[2] - 1))), float(h[:2].mean())
        p = self.grid.middles(np.column_stack(np.unravel_index(voxel[i], self.grid.n)))
        p[:, 2] = z
        off, slope = np.full(len(i), -np.inf), np.zeros((len(i), 3))
        for g in np.unique(grain[i]):
            m = np.flatnonzero((grain[i] == g) & np.isfinite(d[i]))
            if len(m):
                off[m], slope[m] = near(skins[g], skins[g].centre + A.folded(p[m] - skins[g].centre, self.grid.size[:2]))
        slope[:, 2] = 0.0
        let = (off <= touch_um).astype(float)                                                # the face touches; or, half a voxel from the middle, what the field at the edge lets through
        k = np.flatnonzero((off > touch_um) & (off - touch_um < 0.5 * side * np.linalg.norm(slope, axis=1)))
        beyond = to_the_edge(p[k], -slope[k], lambda q, m: from_grains(skins, grain[i[k[m]]], q, self.grid), touch_um, 0.5 * side) / side
        m = np.isfinite(beyond)
        let[k[m]] = beside_an_edge(beyond[m], 0.5)
        return i[let > 0.0], let[let > 0.0] * self.grid.face[2] / (0.5 * h[2])

    def system(self, boundary_um=0.0):
        """The equations: with a boundary that resists nothing the unknowns of two grains that meet in a voxel are one."""
        n, h, (a, b, area), (c, d, some, through_) = len(self.grain), self.grid.h, self.meet, self.edge
        if boundary_um > 0.0:
            number, join = np.arange(n), [(a, b, area / boundary_um), (c, d, some * through_ / np.maximum(some + boundary_um * through_, 1e-30))]
        else:
            number, join = pieces(a, b, n), [(c, d, through_)]
        edges = [(i, j, part * self.grid.face[k] / h[k], np.full(len(i), k, np.int8)) for k, (i, j, part) in enumerate(self.faces)] + [(i, j, w, np.full(len(i), 3, np.int8)) for i, j, w in join]
        i, j, w, axis = (np.concatenate(q) for q in zip(*edges))
        i, j = number[i], number[j]
        m = (i != j) & (w > 1e-9 * h.min())
        s, many = System(), int(number.max()) + 1 if n else 0
        s.grid, s.i, s.j, s.w, s.axis = self.grid, i[m], j[m], w[m], axis[m]
        s.floor, s.lid = (np.bincount(number[q], g, many) for q, g in (self.floor, self.lid))
        s.grain, s.layer = np.zeros(many, int), np.zeros(many, int)
        s.grain[number], s.layer[number], s.full = self.grain, self.layer, np.bincount(number, self.full, many)
        return s.only((np.bincount(s.i, minlength=many) + np.bincount(s.j, minlength=many) > 0) | (s.floor + s.lid > 0))


class System:
    """grain, layer, volume part of every unknown; joints (i, j, conductance in um, axis of the face or 3); what holds the unknowns to floor and lid (um)."""

    def only(self, m):
        out, new = System(), np.cumsum(m) - 1
        e = m[self.i] & m[self.j]
        out.grid, out.i, out.j, out.w, out.axis = self.grid, new[self.i[e]], new[self.j[e]], self.w[e], self.axis[e]
        out.grain, out.layer, out.full, out.floor, out.lid = (q[m] for q in (self.grain, self.layer, self.full, self.floor, self.lid))
        return out

    def way(self):
        """Unknowns from which there is a way to the floor and to the lid."""
        piece = pieces(self.i, self.j, len(self.grain))
        return np.isin(piece, np.intersect1d(piece[self.floor > 0], piece[self.lid > 0]))

    def between(self, low, high):
        """The layers from low to high (without high), held where the planes below and above them cut the carrier."""
        out, z = System(), self.axis == 2
        out.__dict__.update(self.__dict__)
        n, down, up = len(self.grain), z & (self.layer[self.j] == low) & (self.layer[self.i] == low - 1), z & (self.layer[self.i] == high - 1) & (self.layer[self.j] == high)
        out.floor, out.lid = np.bincount(self.j[down], 2.0 * self.w[down], n), np.bincount(self.i[up], 2.0 * self.w[up], n)
        out = out.only((self.layer >= low) & (self.layer < high))
        out.layer = out.layer - low
        return out


# ---------------------------------------------------------------------------
# 3. The flow
# ---------------------------------------------------------------------------

class Search:
    """The equations of a net of joints, some unknowns held (held: um to a given potential), solved by conjugate gradients with the help of the diagonal and of a small system in which every grain is
    one unknown (what resists are the necks between them).  In a piece that nothing holds the potential is open by a constant."""

    def __init__(self, i, j, w, held, grain):
        n = len(held)
        self.d = np.bincount(i, w, n) + np.bincount(j, w, n) + held
        k = np.arange(n)
        self.a = csr_matrix(coo_matrix((np.concatenate([self.d, -w, -w]), (np.concatenate([k, i, j]), np.concatenate([k, j, i]))), shape=(n, n)))
        self.inverse = np.divide(1.0, self.d, out=np.zeros(n), where=self.d > 0)
        self.piece = pieces(i, j, n)
        self.many, self.loose = np.bincount(self.piece), np.bincount(self.piece, held) == 0.0
        # the small system, from what joins different grains and what holds them: summed over all voxels of a grain the rest would leave its rounding, and that must not look like a hold
        names, self.of = np.unique(grain, return_inverse=True)
        m, x = len(names), self.of[i] != self.of[j]
        a, b, g, hold = self.of[i][x], self.of[j][x], w[x], np.bincount(self.of, held, len(names))
        own, piece = np.bincount(a, g, m) + np.bincount(b, g, m) + hold, pieces(a, b, m)
        for q in np.flatnonzero(np.bincount(piece, hold) == 0.0):                              # held at its stiffest grain
            at = np.flatnonzero(piece == q)
            at = at[own[at].argmax()]
            hold[at] = max(own[at], 1e-3 * self.d.max())
        own, k = np.bincount(a, g, m) + np.bincount(b, g, m) + hold, np.arange(m)
        self.small = splu(coo_matrix((np.concatenate([own, -g, -g]), (np.concatenate([k, a, b]), np.concatenate([k, b, a]))), shape=(m, m)).tocsc())

    def even(self, r):
        """In a loose piece as much has to come in as goes out."""
        return r - np.where(self.loose, np.bincount(self.piece, r) / self.many, 0.0)[self.piece] if self.loose.any() else r

    def size(self, r):
        return math.sqrt(float((r * r * self.inverse).sum()))

    def solve(self, b, start, residual):
        """(x, steps); refuses an answer that is none."""
        b = self.even(b)
        x, first, steps = start.copy(), self.size(b), 0
        if first == 0.0:
            return np.zeros_like(b), 0
        help_ = lambda r: self.inverse * r + self.small.solve(np.bincount(self.of, r, self.small.shape[0]))[self.of]
        r = self.even(b - self.a @ x)
        z = help_(r)
        p, rz = z.copy(), float(r @ z)
        while self.size(r) > residual * first and steps < MOST:
            q = self.a @ p
            s = rz / float(p @ q)
            if not (math.isfinite(s) and s > 0.0):
                break
            x += s * p
            r -= s * q
            steps += 1
            if steps % 50 == 0:
                r = self.even(r)
            z = help_(r)
            rz, before = float(r @ z), rz
            p = z + rz / before * p
        left = self.size(self.even(b - self.a @ x)) / first
        if not left <= 10.0 * residual:
            raise RuntimeError(f"NOT_READ: {left:.1e} left after {steps} steps")
        return x, steps


def through(s, layers):
    """z: what flows from the floor (1) to the lid (0), as a part of what the full box of so many layers would carry.  s: only unknowns that lie on a way."""
    search, phi, steps, residual = Search(s.i, s.j, s.w, s.floor + s.lid, s.grain), 1.0 - (s.layer + 0.5) / layers, 0, RESIDUAL
    while True:
        phi, more = search.solve(s.floor, phi, residual)
        steps += more
        into, out = float((s.floor * (1.0 - phi)).sum()), float((s.lid * phi).sum())
        flow = float((s.floor * (1.0 - phi) ** 2 + s.lid * phi ** 2).sum()) + float((s.w * (phi[s.i] - phi[s.j]) ** 2).sum())
        if max(abs(into - flow), abs(out - flow)) <= FLOW * flow:
            break
        if residual < 1e-12:
            raise RuntimeError(f"NOT_READ: {into:.6g} flows in, {out:.6g} out, {flow:.6g} is burnt ({steps} steps)")
        residual *= 1e-2
    g = s.grid
    f, many = flow / (g.size[0] * g.size[1] / (layers * g.h[2])), np.bincount(s.layer, s.full, layers)
    there, at = many > 0, (np.arange(layers) + 0.5) / layers
    mean = np.bincount(s.layer, s.full * phi, layers) / np.where(there, many, 1.0)
    fall = float(np.interp(BAND[0], at[there], mean[there]) - np.interp(BAND[1], at[there], mean[there]))
    return dict(f=f, f_inner=f * (BAND[1] - BAND[0]) / fall if fall > 0 else None, steps=steps, unknowns=len(phi), level=[float(q) if k else None for q, k in zip(mean, there)])


def across(s, layers):
    """through(), or nothing where nothing leads across."""
    way = s.way()
    return through(s.only(way), layers) if way.any() else dict(f=0.0, f_inner=0.0, steps=0, unknowns=0, level=None)


def along(axis, s):
    """x or y: the mean flow for a mean fall of 1 per um in a box that repeats, as a part of what the full box would carry."""
    n, drop = len(s.grain), np.where(s.axis == axis, s.grid.h[axis], 0.0)
    if not n:
        return dict(f=0.0, steps=0, unknowns=0)
    b = np.bincount(s.j, s.w * drop, n) - np.bincount(s.i, s.w * drop, n)                        # the mean fall drives h per face from i to j
    psi, steps = Search(s.i, s.j, s.w, np.zeros(n), s.grain).solve(b, np.zeros(n), RESIDUAL)
    fall = psi[s.i] - psi[s.j] + drop
    flow, burnt, most = float((s.w * fall * drop).sum()), float((s.w * fall ** 2).sum()), float((s.w * drop ** 2).sum())
    if abs(flow - burnt) > FLOW * max(burnt, FLOW * most):
        raise RuntimeError(f"NOT_READ: {flow:.6g} flows, {burnt:.6g} is burnt ({steps} steps)")
    return dict(f=max(0.0, flow) / math.prod(s.grid.size), steps=steps, unknowns=n)


def network(contacts, carrier):
    """From the reading of the contact area reader: f of the grains that resist nothing, joined by their contacts.  None: no way."""
    n, rows = len(contacts["grains"]), [(p["a"], p["b"], 2.0 * math.sqrt(p["area_um2"] / math.pi)) for p in contacts["pairs"] if carrier[p["a"]] and carrier[p["b"]] and p["area_um2"] > 0]
    to = np.array([[4.0 * math.sqrt(q[f"touches_{w}_um2"] / math.pi) if c else 0.0 for w in ("floor", "lid")] for q, c in zip(contacts["grains"], carrier)])
    i, j, g = (np.array(q) for q in zip(*rows)) if rows else (np.zeros(0, int), np.zeros(0, int), np.zeros(0))
    piece = pieces(i, j, n)
    way = np.isin(piece, np.intersect1d(piece[to[:, 0] > 0], piece[to[:, 1] > 0]))
    if not way.any():
        return None
    new, m, many = np.cumsum(way) - 1, way[i], int(way.sum())
    i, j, g, k = new[i[m]], new[j[m]], g[m], np.arange(many)
    d = np.bincount(i, g, many) + np.bincount(j, g, many) + to[way].sum(1)
    phi = np.atleast_1d(spsolve(coo_matrix((np.concatenate([d, -g, -g]), (np.concatenate([k, i, j]), np.concatenate([k, j, i]))), shape=(many, many)).tocsc(), to[way, 0]))
    return float((to[way, 0] * (1.0 - phi)).sum())


def read(points_um, body, is_am, made, radius_um, sides_um, cell_um, floor_um, lid_um, voxel=VOXEL, touch=TOUCH, boundaries_um=(0.0,), carriers=("SE", "AM"), axes="z", contacts=None, stray=A.STRAY):
    """The bed as scripts/suyoung_3d_contact_area.read takes it (floor and lid are needed here; stray as there).  contacts: its answer, for the network beside it."""
    points, body, is_am = np.asarray(points_um, float), np.asarray(body), np.asarray(is_am, bool)
    if not (points.shape == np.shape(made) == (len(body), 3) and np.isfinite(points).all() and np.array_equal(np.unique(body), np.arange(len(is_am))) and (np.diff(body) >= 0).all() and lid_um > floor_um):
        raise ValueError("NOT_READ: places, grains and directions do not belong together, or a place is no number")
    skins, left_behind = A.surfaces(points, body, np.asarray(made, float), sides_um, cell_um, stray)
    grid, touch_um, box = Grid(sides_um, floor_um, lid_um, voxel * cell_um), touch * cell_um, sides_um[0] * sides_um[1] * (lid_um - floor_um)
    volume, layers = np.array([q.volume for q in skins]), grid.n[2]
    low, high = (int(round(q * layers)) for q in BAND)
    out = dict(label=LABEL, physics_result=False, voxels=list(grid.n), voxel_um=grid.h.tolist(), touch_cells=touch, cell_um=float(cell_um), left_behind=left_behind, solid_part=float(volume.sum() / box), carriers={})
    for kind in carriers:
        carrier = is_am == (kind == "AM")
        part = float(volume[carrier].sum() / box)
        q = dict(part=part, answers=[])
        if carrier.any():
            net = Net(skins, grid, carrier, touch_um)
            q["part_of_voxels"], q["part_inside"] = float(net.full.sum() / math.prod(grid.n)), float(net.full[(net.layer >= low) & (net.layer < high)].sum() / (grid.n[0] * grid.n[1] * (high - low)))
            for boundary in boundaries_um:
                s, a = net.system(boundary), dict(boundary_um=float(boundary))
                q.setdefault("connected", float(s.full[s.way()].sum() / max(s.full.sum(), 1e-300)))
                for axis in axes:
                    try:
                        got = along(AXES.index(axis), s) if axis != "z" else across(s, layers)
                    except RuntimeError as why:
                        got = dict(f=None, f_inner=None, level=None, steps=None, unknowns=None)
                        a.setdefault("not_read", {})[axis] = str(why)
                    a[f"f_{axis}"], a[f"steps_{axis}"], a[f"unknowns_{axis}"] = got["f"], got["steps"], got["unknowns"]
                    if axis == "z":
                        a["f_z_inner"], a["level_z"] = got["f_inner"], got["level"]
                        try:
                            a["f_z_inside"] = across(s.between(low, high), high - low)["f"]
                        except RuntimeError as why:
                            a["f_z_inside"] = None
                            a.setdefault("not_read", {})["z_inside"] = str(why)
                    for k in (axis, "z_inner") if axis == "z" else (axis,):
                        a[f"tortuosity_{k}"] = part / a[f"f_{k}"] if (a[f"f_{k}"] or 0.0) > 1e-9 else None
                q["answers"].append(a)
            if contacts is not None:
                flow = network(contacts, carrier)
                q["f_z_network"] = 0.0 if flow is None else flow * (lid_um - floor_um) / (sides_um[0] * sides_um[1])
        out["carriers"][kind] = q
    return out


def resistance(reading, kind, low_um, high_um, k=0):
    """What the bed resists between two heights above its floor (1 / um; times the conductivity of the grains it is a resistance), from the fall of the mean potential of the carrier; inf if
    nothing flows.  Parts of a bed that were pressed on their own are put in series with it, each read away from the ends it was cut at: f = sum of heights / (area x sum of these)."""
    a, (nx, ny, nz), (hx, hy, hz) = reading["carriers"][kind]["answers"][k], reading["voxels"], reading["voxel_um"]
    if a["f_z"] is None:
        raise ValueError("NOT_READ: " + a["not_read"]["z"])
    if not a["f_z"]:
        return math.inf
    there = [(q, v) for q, v in enumerate(a["level_z"]) if v is not None]
    at, level = [0.0] + [(q + 0.5) * hz for q, _ in there] + [nz * hz], [1.0] + [v for _, v in there] + [0.0]
    return float(np.interp(low_um, at, level) - np.interp(high_um, at, level)) / (a["f_z"] * nx * hx * ny * hy / (nz * hz))


def of_engine(bed, mx, z_lid, contacts=False, **more):
    """A bed of the engine in a state of it: mx, z_lid as the state has them.  contacts: read the contact areas too and put the network beside the answer."""
    _, given = A.balls_of(bed, mx, z_lid)
    return read(**given, contacts=A.read(**given) if contacts else None, **more)
