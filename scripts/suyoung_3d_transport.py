"""How well ions and electrons get through a pressed bed: its conductivity as a part of that of the grains, from the surface points of one state (3D MPM, engine v2).

DEVELOPMENT_DATA_ONLY, physics_result false.  Reads, never runs: NumPy and SciPy, no graphics card.

shape       a grain is what its surface encloses (the surfaces of scripts/suyoung_3d_contact_area.py).  A voxel belongs to the grain in which its middle lies deepest, else it is pore.
            The sides of a voxel are chosen so that whole ones fit between the sides of the box and between floor and lid.
carrier     ions go through SE, electrons through AM.  Inside a grain the conductivity is 1; pores and the other kind of grain carry nothing.
touching    a face between voxels of two grains of the carrier is open only where the two surfaces lie at most TOUCH apart, the limit of the contact area reader.  The necks between the
            grains are then as wide as the contacts, and what they cost (constriction) is in the answer.
rim         at the edge of a contact the flow crowds as 1 / sqrt(distance).  Two voxel middles beside such an edge show only 0.644 of the flow through the face between them: the open faces
            that meet at the end of a shut one conduct RIM times as much.  RIM comes from the field at the end of a slit, nothing is fitted; for a disc of 3 voxels radius in a round bar
            the resistance is then 5 % too low instead of 20 % too high.
boundary    what a boundary between two grains resists by itself, given as a length of the same material (um) = resistance (Ohm cm2) x conductivity (S/cm) x 1e4: 0.05 Ohm cm2 at 3 mS/cm
            are 1.5 um.  0 unless asked for.  A slanted boundary has more faces than area: every face counts with its share.
across      z: from the floor (1) to the lid (0), which touch a grain by the same limit.  x, y: a mean fall of 1 per um, the box repeats; nothing passes floor and lid.
f           conductivity of the bed / of the grains (no unit).  f_z_inner: the same flow with the fall between 1/4 and 3/4 of the height, without the two ends.  level_z: mean potential of
            the carrier in every layer of voxels, floor 1, lid 0.
f_z_inside  z once more, with plates that do not press but cut: every voxel of the carrier in the layers at 1/4 and 3/4 of the height is held.  Nothing in it depends on how floor and lid touch
            the grains: for beds that are being opened, where the lid still stands on AM and has left the SE.
transport tortuosity   volume part of the carrier / f, no square root (CLAUDE.md: tau2 of the literature).  Volume part: from the surfaces, not from the voxels.
network     beside it, from the contact areas alone: every contact 2 sqrt(area / pi), floor and lid 4 sqrt(area / pi), grains that resist nothing.

An answer is given only if the flow into the bed, the flow out of it and what the grains burn (sum of conductance x fall^2, whose error is of second order) agree within FLOW.
No way through: f = 0, tortuosity None."""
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
RIM = 2 ** 0.25 / (2 * math.sin(math.pi / 8))          # field sqrt(r) sin(angle / 2) around the end of a slit: flow through one voxel side / what the two middles beside it say, across and along
RESIDUAL, FLOW = 1e-8, 1e-4
AXES = "xyz"


class Grid:
    def __init__(self, sides_um, floor_um, lid_um, voxel_um):
        size = np.array([sides_um[0], sides_um[1], lid_um - floor_um], float)
        self.n = tuple(max(1, int(round(q))) for q in size / voxel_um)
        self.h, self.size, self.from_um = size / self.n, size, np.array([0.0, 0.0, floor_um])
        self.face = np.array([self.h[1] * self.h[2], self.h[0] * self.h[2], self.h[0] * self.h[1]])

    def middles(self, at):
        return self.from_um + (np.asarray(at) + 0.5) * self.h


def skins_of(points_um, body, made, sides_um):
    n = int(body.max()) + 1
    first = np.append(np.flatnonzero(np.diff(body, prepend=-1)), len(body))
    meshes, out = {}, []
    for g in range(n):
        s = slice(first[g], first[g + 1])
        key = made[s].tobytes()
        if key not in meshes:
            meshes[key] = A.Mesh(made[s])
        out.append(A.Skin(*A.in_one_piece(points_um[s], sides_um), meshes[key]))
    return out


def near(skin, p, chunk=40_000):
    """(signed distance, direction outwards) of many places."""
    parts = [skin.nearest(p[a:a + chunk], np.inf) for a in range(0, len(p), chunk)]
    return np.concatenate([q[0] for q in parts]), np.concatenate([q[1] for q in parts])


def filled(skins, grid):
    """Grain of every voxel, -1 = pore."""
    label, depth = np.full(math.prod(grid.n), -1, np.int32), np.zeros(math.prod(grid.n))
    for g, s in enumerate(skins):
        low, high = np.floor((s.centre - s.far - grid.from_um) / grid.h).astype(int), np.ceil((s.centre + s.far - grid.from_um) / grid.h).astype(int)
        low[2], high[2] = max(low[2], 0), min(high[2], grid.n[2])
        at = np.stack(np.meshgrid(*[np.arange(a, b) for a, b in zip(low, high)], indexing="ij"), -1).reshape(-1, 3)
        p = grid.middles(at)
        r, least = np.linalg.norm(p - s.centre, axis=1), float(np.linalg.norm(s.place - s.centre, axis=1).min())
        at, p, r = at[r <= s.far], p[r <= s.far], r[r <= s.far]
        d, shell = r - least, r > 0.8 * least                                                 # far inside: no need to ask the surface
        d[shell] = near(s, p[shell])[0]
        k = np.ravel_multi_index((at[:, 0] % grid.n[0], at[:, 1] % grid.n[1], at[:, 2]), grid.n)
        take = d < depth[k]
        label[k[take]], depth[k[take]] = g, d[take]
    return label.reshape(grid.n)


class Faces:
    """Faces between neighbouring voxels of the carrier along one axis: voxel below, voxel above, grains differ, faces per area of a slanted boundary, open."""

    def __init__(self, below, above, differ=None, slant=None, open_=None):
        self.below, self.above, self.differ, self.slant, self.open, self.rims = below, above, differ, slant, open_, None

    def only(self, m, new):
        out = Faces(new[self.below[m]], new[self.above[m]], self.differ[m], self.slant[m])
        out.rims = self.rims[m]
        return out


class Net:
    """The voxels of the carrier, numbered one after another: grain and layer of each, the open faces between them, those that touch the floor and the lid."""

    def __init__(self, faces, grain, layer, floor, lid):
        self.faces, self.grain, self.layer, self.floor, self.lid = faces, grain, layer, floor, lid

    def only(self, m):
        new = np.full(len(m), -1)
        new[m] = np.arange(int(m.sum()))
        return Net([f.only(m[f.below] & m[f.above], new) for f in self.faces], self.grain[m], self.layer[m], new[self.floor[m[self.floor]]], new[self.lid[m[self.lid]]])


def neighbours(label, carrier, skins, grid, sides_um, touch_um):
    """Faces between voxels of the carrier, per axis."""
    number, out = np.arange(label.size).reshape(label.shape), []
    good = np.append(carrier, False)                                                             # -1: pore
    for axis in range(3):
        if axis < 2:
            a, b, i, j = label, np.roll(label, -1, axis), number, np.roll(number, -1, axis)
        else:
            a, b, i, j = label[:, :, :-1], label[:, :, 1:], number[:, :, :-1], number[:, :, 1:]
        both = good[a] & good[b]
        a, b, i, j = a[both], b[both], i[both], j[both]
        differ, slant, open_ = a != b, np.ones(len(a)), np.ones(len(a), bool)
        at = np.flatnonzero(differ)
        if len(at):
            middle = grid.middles(np.column_stack(np.unravel_index(i[at], label.shape)))
            middle[:, axis] += 0.5 * grid.h[axis]
            gap, normal = np.zeros(len(at)), np.zeros((len(at), 3))
            for grain, sign in ((a[at], 1.0), (b[at], -1.0)):
                order = np.argsort(grain, kind="stable")
                for part in np.split(order, np.flatnonzero(np.diff(grain[order])) + 1):
                    s = skins[grain[part[0]]]
                    d, n = near(s, s.centre + A.folded(middle[part] - s.centre, sides_um))
                    gap[part] += d
                    normal[part] += sign * n
            size = np.linalg.norm(normal, axis=1)
            slant[at] = np.where(size > 1e-9, np.abs(normal).sum(1) / np.maximum(size, 1e-9), 1.0)
            open_[at] = gap <= touch_um
        out.append(Faces(i, j, differ, slant, open_))
    return out


def with_rims(three, shape):
    """Counts for every face the voxel edges at which it meets the end of a shut one: four voxels of the carrier around an edge, one of the four faces between them shut."""
    state, count = [np.zeros(shape, np.int8) for _ in range(3)], [np.zeros(shape, np.int8) for _ in range(3)]
    for axis, f in enumerate(three):
        state[axis].reshape(-1)[f.below] = np.where(f.open, 1, 2)
    for u, v in ((0, 1), (0, 2), (1, 2)):
        around = [state[u], np.roll(state[u], -1, v), state[v], np.roll(state[v], -1, u)]
        end = np.logical_and.reduce([q > 0 for q in around]) & (sum((q == 2).astype(np.int8) for q in around) == 1)
        for axis, other in ((u, v), (v, u)):
            count[axis] += end
            count[axis] += np.roll(end, 1, other)
    for axis, f in enumerate(three):
        f.rims = count[axis].reshape(-1)[f.below]
    return three


def plate(label, carrier, skins, grid, sides_um, touch_um, wall):
    """Voxels of the first (wall 0) or last layer that touch the floor or the lid."""
    layer = label[:, :, 0 if wall == 0 else -1]
    at = np.argwhere(np.append(carrier, False)[layer])
    if not len(at):
        return np.zeros(0, int)
    grain, k = layer[at[:, 0], at[:, 1]], 0 if wall == 0 else grid.n[2] - 1
    p = grid.middles(np.column_stack([at, np.full(len(at), k)]))
    p[:, 2] = grid.from_um[2] + (0.0 if wall == 0 else grid.size[2])
    d = np.empty(len(at))
    for g in np.unique(grain):
        s, m = skins[g], grain == g
        d[m] = near(s, s.centre + A.folded(p[m] - s.centre, sides_um))[0]
    keep = d <= touch_um
    return np.ravel_multi_index((at[keep, 0], at[keep, 1], np.full(int(keep.sum()), k)), label.shape)


def joined(three, label, floor, lid):
    """The open faces as a net of the voxels that have one, or touch a plate."""
    used = np.zeros(label.size, bool)
    for f in three:
        used[f.below[f.open]] = used[f.above[f.open]] = True
    used[floor] = used[lid] = True
    at, new = np.flatnonzero(used), np.full(label.size, -1)
    new[at] = np.arange(len(at))
    return Net([f.only(f.open, new) for f in three], label.reshape(-1)[at], at % label.shape[2], new[floor], new[lid])


def solved(a, b, start, residual, group, most=20_000):
    """a x = b by conjugate gradients, helped by the diagonal and by a small system in which every grain is one unknown (what resists are the necks between them); a may leave a constant
    open.  (x, steps, what is left of |b|)"""
    d = a.diagonal()
    inverse = np.divide(1.0, d, out=np.zeros_like(d), where=d > 0)
    entries = a.tocoo()
    names, of = np.unique(group, return_inverse=True)
    small = coo_matrix((entries.data, (of[entries.row], of[entries.col])), shape=(len(names), len(names))).tocsr()
    own, piece = small.diagonal(), connected_components(small, directed=False)[1]
    tied = np.bincount(piece, np.asarray(small.sum(1)).ravel()) > 1e-9 * d.max()                          # to a plate; a piece that floats is held at its stiffest grain
    hold = np.zeros(len(names))
    for q in np.flatnonzero(~tied):
        g = np.flatnonzero(piece == q)
        g = g[own[g].argmax()]
        hold[g] = max(own[g], 1e-3 * d.max())
    small = splu((small + diags(hold)).tocsc())
    help_ = lambda r: inverse * r + small.solve(np.bincount(of, r, len(names)))[of]
    size = lambda q: math.sqrt(float((q * q * inverse).sum()))
    x, first = start.copy(), size(b)
    if first == 0.0:
        return np.zeros_like(b), 0, 0.0
    r = b - a @ x
    z = help_(r)
    p, rz, steps = z.copy(), float(r @ z), 0
    while size(r) > residual * first and steps < most:
        q = a @ p
        s = rz / float(p @ q)
        x += s * p
        r -= s * q
        z = help_(r)
        rz, before = float(r @ z), rz
        p = z + rz / before * p
        steps += 1
    return x, steps, size(r) / first


def weights(open_faces, grid, boundary_um):
    """Conductance of every open face (um): way through the voxels, and through the boundary where there is one.  A boundary that resists more than a voxel does keeps the flow from crowding at
    the rim."""
    out = []
    for f, area, h in zip(open_faces, grid.face, grid.h):
        crowded = 1.0 + (RIM ** np.minimum(f.rims, 2) - 1.0) / (1.0 + boundary_um / h)
        out.append(area / (h / crowded + boundary_um * f.differ * f.slant))
    return out


def laplace(open_faces, g, n, extra=None):
    i, j, w = (np.concatenate(q) for q in ([f.below for f in open_faces], [f.above for f in open_faces], g))
    d = np.bincount(i, w, n) + np.bincount(j, w, n) + (0.0 if extra is None else extra)
    k = np.arange(n)
    return csr_matrix(coo_matrix((np.concatenate([d, -w, -w]), (np.concatenate([k, i, j]), np.concatenate([k, j, i]))), shape=(n, n)))


def pieces(i, j, n):
    return connected_components(coo_matrix((np.ones(len(i), np.int8), (i, j)), shape=(n, n)), directed=False)[1]


def live(net):
    """Voxels from which there is a way to the floor and to the lid."""
    piece = pieces(np.concatenate([f.below for f in net.faces]), np.concatenate([f.above for f in net.faces]), len(net.grain))
    return np.isin(piece, np.intersect1d(piece[net.floor], piece[net.lid]))


def through(net, grid, boundary_um=0.0):
    """z: what flows from the floor (1) to the lid (0), as a part of what the full box would carry.  net: only voxels that lie on a way."""
    n, half, g = len(net.grain), grid.face[2] / (0.5 * grid.h[2]), weights(net.faces, grid, boundary_um)
    floor, lid = np.bincount(net.floor, minlength=n) * half, np.bincount(net.lid, minlength=n) * half
    phi, steps, residual, matrix = 1.0 - (net.layer + 0.5) / grid.n[2], 0, RESIDUAL, laplace(net.faces, g, n, floor + lid)
    while True:
        phi, more, left = solved(matrix, floor, phi, residual, net.grain)
        steps += more
        into, out = float((floor * (1.0 - phi)).sum()), float((lid * phi).sum())
        flow = float((floor * (1.0 - phi) ** 2 + lid * phi ** 2).sum()) + sum(float((w * (phi[f.below] - phi[f.above]) ** 2).sum()) for f, w in zip(net.faces, g))
        if max(abs(into - flow), abs(out - flow)) <= FLOW * flow:
            break
        if residual < 1e-13:
            raise RuntimeError(f"NOT_READ: {into:.6g} flows in, {out:.6g} out, {flow:.6g} is burnt ({steps} steps, {left:.1e} left)")
        residual *= 1e-2
    f, many = flow / (grid.size[0] * grid.size[1] / grid.size[2]), np.bincount(net.layer, minlength=grid.n[2])
    mean, at = np.bincount(net.layer, phi, grid.n[2]) / np.maximum(many, 1), (np.arange(grid.n[2]) + 0.5) / grid.n[2]
    fall = float(np.interp(BAND[0], at[many > 0], mean[many > 0]) - np.interp(BAND[1], at[many > 0], mean[many > 0]))
    return dict(f=f, f_inner=f * (BAND[1] - BAND[0]) / fall if fall > 0 else None, steps=steps, unknowns=n, level=[float(q) if k else None for q, k in zip(mean, many)])


def inside(net, grid, boundary_um=0.0, band=BAND):
    """(z between two cuts through the bed, volume part of the carrier there)"""
    low, high = (int(round(q * grid.n[2])) for q in band)
    m = (net.layer >= low) & (net.layer < high)
    cut, less = net.only(m), Grid((grid.size[0], grid.size[1]), 0.0, (high - low) * grid.h[2], 1.0)
    less.n = (grid.n[0], grid.n[1], high - low)
    less.h, less.face = grid.h, grid.face
    cut.layer = cut.layer - low
    cut.floor, cut.lid = np.flatnonzero(cut.layer == 0), np.flatnonzero(cut.layer == high - low - 1)
    way, part = live(cut), len(cut.layer) / math.prod(less.n)
    return (through(cut.only(way), less, boundary_um)["f"] if way.any() else 0.0), part


def along(axis, net, grid, boundary_um=0.0):
    """x or y: the mean flow for a mean fall of 1 per um in a box that repeats, as a part of what the full box would carry."""
    n, g = len(net.grain), weights(net.faces, grid, boundary_um)
    if not n:
        return dict(f=0.0, steps=0, unknowns=0)
    i, j, w, h = net.faces[axis].below, net.faces[axis].above, g[axis], grid.h[axis]
    b = np.bincount(j, w * h, n) - np.bincount(i, w * h, n)                                        # the mean fall drives h per face from i to j
    psi, steps, left = solved(laplace(net.faces, g, n), b, np.zeros(n), RESIDUAL, net.grain)
    if left > 10 * RESIDUAL:
        raise RuntimeError(f"NOT_READ: {left:.1e} left after {steps} steps")
    return dict(f=max(0.0, float((w * (psi[i] - psi[j] + h) * h).sum())) / math.prod(grid.size), steps=steps, unknowns=n)


def network(contacts, carrier):
    """From the reading of the contact area reader: f of the grains that resist nothing, joined by their contacts.  None: no way."""
    n, rows = len(contacts["grains"]), [(p["a"], p["b"], 2.0 * math.sqrt(p["area_um2"] / math.pi)) for p in contacts["pairs"] if carrier[p["a"]] and carrier[p["b"]] and p["area_um2"] > 0]
    to = np.array([[4.0 * math.sqrt(q[f"touches_{w}_um2"] / math.pi) if c else 0.0 for w in ("floor", "lid")] for q, c in zip(contacts["grains"], carrier)])
    i, j, g = (np.array(q) for q in zip(*rows)) if rows else (np.zeros(0, int), np.zeros(0, int), np.zeros(0))
    piece = pieces(i, j, n)
    way = np.isin(piece, np.intersect1d(piece[to[:, 0] > 0], piece[to[:, 1] > 0]))
    if not way.any():
        return None
    new, m = np.cumsum(way) - 1, way[i]
    k = laplace([Faces(new[i[m]], new[j[m]])], [g[m]], int(way.sum()), to[way].sum(1))
    phi = np.atleast_1d(spsolve(k.tocsc(), to[way, 0]))
    return float((to[way, 0] * (1.0 - phi)).sum())


def read(points_um, body, is_am, made, radius_um, sides_um, cell_um, floor_um, lid_um, voxel=VOXEL, touch=TOUCH, boundaries_um=(0.0,), carriers=("SE", "AM"), axes="z", contacts=None):
    """The bed as scripts/suyoung_3d_contact_area.read takes it (floor and lid are needed here).  contacts: its answer, for the network beside it."""
    points, body, is_am = np.asarray(points_um, float), np.asarray(body), np.asarray(is_am, bool)
    if not (points.shape == np.shape(made) == (len(body), 3) and np.isfinite(points).all() and np.array_equal(np.unique(body), np.arange(len(is_am))) and (np.diff(body) >= 0).all() and lid_um > floor_um):
        raise ValueError("NOT_READ: places, grains and directions do not belong together, or a place is no number")
    skins, grid = skins_of(points, body, np.asarray(made, float), sides_um), Grid(sides_um, floor_um, lid_um, voxel * cell_um)
    label, touch_um, box = filled(skins, grid), touch * cell_um, sides_um[0] * sides_um[1] * (lid_um - floor_um)
    volume = np.array([q.volume for q in skins])
    out = dict(label=LABEL, physics_result=False, voxels=list(grid.n), voxel_um=grid.h.tolist(), touch_cells=touch, cell_um=float(cell_um), solid_part=float(volume.sum() / box), solid_part_of_voxels=float((label >= 0).mean()), carriers={})
    for kind in carriers:
        carrier = is_am == (kind == "AM")
        part, voxels = float(volume[carrier].sum() / box), np.append(carrier, False)[label]
        q = dict(part=part, part_of_voxels=float(voxels.mean()), answers=[])
        if carrier.any():
            floor, lid = (plate(label, carrier, skins, grid, sides_um, touch_um, w) for w in (0, 1))
            three = with_rims(neighbours(label, carrier, skins, grid, sides_um, touch_um), label.shape)
            q["faces_shut"], net = sum(int((~f.open).sum()) for f in three), joined(three, label, floor, lid)
            way = live(net)
            q["connected"], ways = float(way.sum() / max(1, voxels.sum())), net.only(way)
            for boundary in boundaries_um:
                a = dict(boundary_um=float(boundary))
                for axis in axes:
                    if axis != "z":
                        s = along(AXES.index(axis), net, grid, boundary)
                    elif way.any():
                        s = through(ways, grid, boundary)
                        a["f_z_inner"], a["level_z"] = s["f_inner"], s["level"]
                    else:
                        s = dict(f=0.0, steps=0, unknowns=0)
                        a["f_z_inner"], a["level_z"] = 0.0, None
                    a[f"f_{axis}"], a[f"steps_{axis}"], a[f"unknowns_{axis}"] = s["f"], s["steps"], s["unknowns"]
                    if axis == "z":
                        a["f_z_inside"], q["part_inside"] = inside(net, grid, boundary)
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
    if not a["f_z"]:
        return math.inf
    there = [(q, v) for q, v in enumerate(a["level_z"]) if v is not None]
    at, level = [0.0] + [(q + 0.5) * hz for q, _ in there] + [nz * hz], [1.0] + [v for _, v in there] + [0.0]
    return float(np.interp(low_um, at, level) - np.interp(high_um, at, level)) / (a["f_z"] * nx * hx * ny * hy / (nz * hz))


def of_engine(bed, mx, z_lid, contacts=False, **more):
    """A bed of the engine in a state of it: mx, z_lid as the state has them.  contacts: read the contact areas too and put the network beside the answer."""
    _, given = A.balls_of(bed, mx, z_lid)
    return read(**given, contacts=A.read(**given) if contacts else None, **more)
