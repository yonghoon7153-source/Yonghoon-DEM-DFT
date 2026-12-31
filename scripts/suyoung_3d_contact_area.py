"""Where the pressed grains touch: contact area, coverage and direction, from the surface points of one state (3D MPM, engine v2).

DEVELOPMENT_DATA_ONLY.  Reads, never runs: NumPy and SciPy, no graphics card.

surface     the surface points of a grain are joined to triangles once, on the ball as it was made; the triangles go with the points.
left behind a surface point that has lost its grain stays where it was while the grain moves on (engine: _move_surface; at 300 MPa 9 to 12 in 100 000 with 8 cells per um, 44 to 47 with 12 and
            14): above the lid, or inside another grain.  One that stands farther than STRAY from the median of its neighbours on the ball is put on the mean of those that did not stray; left_behind
            says how many, left_behind_touching how many of them touch where they were put.  A distance alone cannot tell a lost point from a sharp fold of the surface: that is why both numbers
            stand there.  Places that have been mended once are read with stray=inf.  In beds of SE alone (stage 3) they are 0.4 to 1.1 % of all points: there the reading before 31 December
            2026 is not to be used.
distance    from a surface point to the surface of another grain (um), below 0 inside it; the nearest grain or wall takes the point.
touching    distance <= TOUCH: the surfaces meet or lie in one another, or stand at most that far apart.  In the engine pressed surfaces come to rest 0.1 to 0.2 cells inside each other.  It is an
            area by shape: whether force goes through it is not asked.
            The limit was set by finite elements of a yielding ball: with it balls pressed by the engine have their contact area, 1.05 +- 0.04 of it between SE and 0.95 +- 0.03 at AM, once
            a side is flattened by 0.15 R, and 0.9 between 0.05 and 0.1 R (docs/data/suyoung_3d_contact_area_20261230/README.md); a limit of 0.25 cells gives a third too much.  Contacts
            narrower than about two cells are not resolved: too small, or missed.  Points deeper than REACH in another grain touch it too: deep_points says how many there are (the
            engine's beds have none, or single ones that went astray).
area        of a contact = the mean of its two sides.  A triangle through which the limit runs, or whose corners lie nearest to different grains, is cut into CUT x CUT; inside a part the
            distance runs straight from corner to corner, and what lies below the limit counts.  (Until 31 December 2026 the triangles were not cut: narrow contacts read up to 11 % less.)
coverage    touched by SE / free surface of the AM grain = its surface - what other AM grains touch - what floor and lid touch
            (docs/reviews/mpm_coverage_interface_design_memo_20261103.md 4-1, Q1 and Q2).  In x and y the box repeats, in z it does not.
direction   normals: sum of area x n n / sum of area over the touching triangles;  centres: mean of l l over the contacts, l from
            middle to middle.  Trace 1; 1/3 on the diagonal = no direction.  The two are different things: grains pressed flat have normals that stand
            up while their middles lie down (docs/reviews/suyoung_3d_stage5_shear_20261230/README.md).
A kind of grain or contact that does not occur is None, not 0.
"""
import math

import numpy as np
from scipy.spatial import ConvexHull, cKDTree

LABEL = "DEVELOPMENT_DATA_ONLY"
TOUCH = 0.05                    # cells
STRAY = 1.5                     # cells.  In pressed beds of the engine the farthest good point stands 0.9 from that median, the points left behind 3 and more
REACH = 2.0                     # cells: surface points farther than this from every point of the other grain are not looked at
CUT, NEAR_THE_LIMIT = 4, 0.15       # parts along a side of a triangle; cells: how much nearer than its corners the inside of a triangle can come to another grain
KINDS = ("AM-AM", "AM-SE", "SE-SE")
FLOOR, LID, NOBODY = -2, -3, -1


def directions(n):
    """The directions in which the engine puts the surface points of a ball (suyoung_3d_engine_v2.sphere_surface)."""
    i = np.arange(n) + 0.5
    polar, turn = np.arccos(1.0 - 2.0 * i / n), math.pi * (1.0 + math.sqrt(5.0)) * i
    return np.column_stack([np.cos(turn) * np.sin(polar), np.sin(turn) * np.sin(polar), np.cos(polar)])


def folded(away, sides):
    """Differences in x and y brought to the nearest side of the box."""
    out = np.array(away, float)
    for a, side in enumerate(sides):
        out[..., a] -= np.round(out[..., a] / side) * side
    return out


def in_one_piece(p, sides):
    """(places of a grain that may lie across the border, its middle): first the mean direction on the circle of the period, then the mean of what is left."""
    c = p.mean(0)
    for a, side in enumerate(sides):
        turn = 2.0 * math.pi * p[:, a] / side
        c[a] = side / (2.0 * math.pi) * math.atan2(np.sin(turn).mean(), np.cos(turn).mean())
    away = folded(p - c, sides)
    return c + away, c + away.mean(0)


def triangles(made):
    """Triangles over points on a ball, corners in the order that lets them look outwards."""
    tri = ConvexHull(made).simplices.copy()
    a, b, c = (made[tri[:, i]] for i in range(3))
    turn = (np.cross(b - a, c - a) * (a + b + c)).sum(1) < 0
    tri[turn] = tri[turn][:, [0, 2, 1]]
    return tri


class Mesh:
    """The triangles of a ball with so many points, kept for all balls alike."""

    def __init__(self, made):
        self.tri = triangles(made)
        a, b, c = (made[self.tri[:, i]] for i in range(3))
        self.full = 4.0 * math.pi / (0.5 * np.linalg.norm(np.cross(b - a, c - a), axis=1).sum())          # the triangles lie a little inside the ball
        at = np.argsort(self.tri.ravel(), kind="stable")
        corner, many = self.tri.ravel()[at], np.bincount(self.tri.ravel(), minlength=len(made))
        self.fan = np.full((len(made), many.max()), -1)                                                     # the triangles around every point
        self.fan[corner, np.arange(len(at)) - np.repeat(np.cumsum(many) - many, many)] = at // 3
        self.ring = np.where(self.fan >= 0, np.take_along_axis(np.roll(self.tri, -1, 1)[self.fan], (self.tri[self.fan] == np.arange(len(made))[:, None, None]).argmax(2)[..., None], 2)[..., 0], -1)   # its neighbours: the next corner of each


def median_around(place, ring):
    """Coordinate by coordinate the median of the places around every point: one or two of them that strayed do not move it."""
    there = ring >= 0
    q, many, at = np.sort(np.where(there[..., None], place[ring], np.inf), axis=1), there.sum(1), np.arange(len(ring))
    return 0.5 * (q[at, (many - 1) // 2] + q[at, many // 2])


def brought_back(place, ring, much):
    """(places, which of them had been left behind)"""
    place, gone = place.copy(), np.zeros(len(place), bool)
    while True:                                                                                          # a point all of whose neighbours strayed with it is seen once those are back
        new = ~gone & (np.linalg.norm(place - median_around(place, ring), axis=1) > much)
        if not new.any():
            return place, gone
        gone |= new
        left = gone.copy()
        while left.any():                                                                                 # all of them once more, from the border of a hole inwards
            at = np.flatnonzero(left)
            told = (ring[at] >= 0) & ~left[ring[at]]
            at, told = at[told.any(1)], told[told.any(1)]
            if not len(at) or gone.mean() > 0.5:
                raise ValueError(f"NOT_READ: a grain has lost {gone.mean():.0%} of its surface points")
            place[at] = (place[ring[at]] * told[..., None]).sum(1) / told.sum(1)[:, None]
            left[at] = False


def surfaces(points_um, body, made, sides_um, cell_um, stray=STRAY, which=None):
    """([Skin of every grain], how many surface points had been left behind).  which: a list that takes their numbers.  stray=inf: they have been put back before."""
    first, meshes, out, many = np.append(np.flatnonzero(np.diff(body, prepend=-1)), len(body)), {}, [], 0
    for a, b in zip(first[:-1], first[1:]):
        key = made[a:b].tobytes()
        if key not in meshes:
            meshes[key] = Mesh(made[a:b])
        place, centre = in_one_piece(points_um[a:b], sides_um)
        back, gone = brought_back(place, meshes[key].ring, stray * cell_um)
        if gone.any():
            if which is not None:
                which.extend((a + np.flatnonzero(gone)).tolist())
            place, centre, many = back, back.mean(0), many + int(gone.sum())
        out.append(Skin(place, centre, meshes[key]))
    return out, many


class Skin:
    """The surface of one grain as it is now."""

    def __init__(self, place, centre, mesh):
        self.place, self.centre, self.mesh, tri = place, centre, mesh, mesh.tri
        corner = place[tri]
        twice = np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0])
        n = len(place)
        size = np.linalg.norm(twice, axis=1)
        self.area, self.normal_of = 0.5 * size * mesh.full, twice / np.maximum(size, 1e-300)[:, None]           # of the triangles
        out = np.column_stack([np.bincount(tri.ravel(), np.repeat(twice[:, a], 3), n) for a in range(3)])
        self.normal = out / np.maximum(np.linalg.norm(out, axis=1), 1e-300)[:, None]
        self.volume = float(((corner[:, 0] - centre) * twice).sum() / 6.0) * mesh.full ** 1.5
        self.far = float(np.linalg.norm(place - centre, axis=1).max())
        self.tree = cKDTree(place)

    def distance(self, p, reach):
        """From places p to this surface (um), below 0 inside; inf where no point of it lies within reach."""
        return self.nearest(p, reach)[0]

    def nearest(self, p, reach):
        """The same, and which way is out where the surface lies nearest."""
        out, facing = np.full(len(p), np.inf), np.zeros((len(p), 3))
        d, near = self.tree.query(p, k=3, distance_upper_bound=reach)
        at = np.flatnonzero(np.isfinite(d[:, 0]))
        if not len(at):
            return out, facing
        near = np.where(np.isfinite(d[at]), near[at], near[at][:, :1])
        fan = self.mesh.fan[near].reshape(len(at), -1)
        fan = np.where(fan < 0, fan[:, :1], fan)
        corner = self.mesh.tri[fan]                                                                          # [point, triangle, corner]
        a, b, c = (self.place[corner[:, :, i]] for i in range(3))
        q = p[at][:, None, :]
        v, w = nearest_in_triangle(q, a, b, c)
        away = q - (a + v[..., None] * (b - a) + w[..., None] * (c - a))
        size = np.sqrt((away ** 2).sum(-1))
        best = size.argmin(1)
        take = np.arange(len(at)), best
        share = np.stack([1.0 - v - w, v, w], -1)[take]
        outwards = (share[..., None] * self.normal[corner[take]]).sum(1)
        out[at], facing[at] = signed(size[take], (away[take] * outwards).sum(1) < 0.0), outwards
        return out, facing


def signed(far, inside):
    return np.where(inside, -far, far)


def nearest_in_triangle(p, a, b, c):
    """(v, w) of the point a + v (b - a) + w (c - a) of the triangle that lies nearest to p."""
    dot = lambda x, y: (x * y).sum(-1)
    ab, ac = b - a, c - a
    d1, d2 = dot(ab, p - a), dot(ac, p - a)
    d3, d4 = dot(ab, p - b), dot(ac, p - b)
    d5, d6 = dot(ab, p - c), dot(ac, p - c)
    va, vb, vc = d3 * d6 - d5 * d4, d5 * d2 - d1 * d6, d1 * d4 - d3 * d2
    over = lambda x, y: x / np.where(np.abs(y) > 0.0, y, 1.0)
    one, none = np.ones_like(d1), np.zeros_like(d1)
    cases = [((d1 <= 0) & (d2 <= 0), none, none), ((d3 >= 0) & (d4 <= d3), one, none), ((vc <= 0) & (d1 >= 0) & (d3 <= 0), over(d1, d1 - d3), none), ((d6 >= 0) & (d5 <= d6), none, one),
             ((vb <= 0) & (d2 >= 0) & (d6 <= 0), none, over(d2, d2 - d6))]
    edge = (va <= 0) & (d4 - d3 >= 0) & (d5 - d6 >= 0)
    w = over(d4 - d3, (d4 - d3) + (d5 - d6))
    cases.append((edge, 1.0 - w, w))
    whole = va + vb + vc
    ask = [q[0] for q in cases]
    return np.select(ask, [q[1] for q in cases], over(vb, whole)), np.select(ask, [q[2] for q in cases], over(vc, whole))


def part_below(d):
    """Part of a triangle in which a distance that runs straight between its corners d [.., 3] is 0 or less."""
    a, b, c = np.moveaxis(np.sort(d, axis=-1), -1, 0)
    over = lambda x, y: x / np.where(y > 0.0, y, 1.0)
    return np.select([c <= 0.0, b <= 0.0, a < 0.0], [np.ones_like(a), 1.0 - over(c * c, (c - a) * (c - b)), over(a * a, (b - a) * (c - a))], 0.0)


def cut_corners(k):
    """The k x k parts of a triangle: (the places of all their corners in shares of its three corners, the corners of every part)."""
    at = {q: n for n, q in enumerate((i, j) for i in range(k + 1) for j in range(k + 1 - i))}
    parts = [(at[i, j], at[i + 1, j], at[i, j + 1]) for i in range(k) for j in range(k - i)] + [(at[i + 1, j], at[i + 1, j + 1], at[i, j + 1]) for i in range(k) for j in range(k - i - 1)]
    share = np.array(list(at), float) / k
    return np.column_stack([1.0 - share.sum(1), share]), np.array(parts)


def tensor(n, weight):
    """Sum of weight x n n / sum of weight; None without weight."""
    return ((weight[:, None, None] * n[:, :, None] * n[:, None, :]).sum(0) / weight.sum()).tolist() if len(n) and weight.sum() > 0 else None


def read(points_um, body, is_am, made, radius_um, sides_um, cell_um, floor_um=None, lid_um=None, touch=TOUCH, also=(), stray=STRAY):
    """points_um: places of the surface points (x and y in the box); body: grain of every point, 0 1 2 .., the points of a grain together; is_am: per grain; made: direction of every
    point on the ball as it was made; radius_um: of that ball.  floor_um, lid_um: heights of the walls, None = no wall.  also: other limits (cells) for which the areas are given as well."""
    points, body, is_am, made, radius = np.asarray(points_um, float), np.asarray(body), np.asarray(is_am, bool), np.asarray(made, float), np.asarray(radius_um, float)
    n = len(is_am)
    if not (points.shape == made.shape == (len(body), 3) and np.isfinite(points).all() and len(radius) == n and np.array_equal(np.unique(body), np.arange(n)) and (np.diff(body) >= 0).all()):
        raise ValueError("NOT_READ: places, grains and directions do not belong together, or a place is no number")
    first = np.append(np.flatnonzero(np.diff(body, prepend=-1)), len(body))
    mended = []
    skins, left_behind = surfaces(points, body, made, sides_um, cell_um, stray, mended)
    of_ball = np.array([q.volume for q in skins]) / (4.0 / 3.0 * math.pi * radius ** 3)
    if not ((of_ball > 0.7) & (of_ball < 1.3)).all():
        raise ValueError(f"NOT_READ: the surface of grain {int(np.abs(of_ball - 1).argmax())} encloses {of_ball[np.abs(of_ball - 1).argmax()]:.2f} of its volume")
    normal, area = np.vstack([q.normal_of for q in skins]), np.concatenate([q.area for q in skins])               # of every triangle
    corner, of_grain = np.vstack([q.mesh.tri + first[g] for g, q in enumerate(skins)]), np.repeat(np.arange(n), [len(q.area) for q in skins])
    centre, bound, reach = np.array([q.centre for q in skins]), np.array([q.far for q in skins]), REACH * cell_um
    images = np.array([(i * sides_um[0], j * sides_um[1], 0.0) for i in (-1, 0, 1) for j in (-1, 0, 1)])

    # the nearest grain or wall of every surface point
    near, who, through, deep = np.full(len(points), np.inf), np.full(len(points), NOBODY), np.zeros(len(points), int), 0
    for a in range(n):
        s = slice(first[a], first[a + 1])
        for wall, away in ((FLOOR, None if floor_um is None else skins[a].place[:, 2] - floor_um), (LID, None if lid_um is None else lid_um - skins[a].place[:, 2])):
            if away is not None:
                closer = away < near[s]
                near[s], who[s] = np.where(closer, away, near[s]), np.where(closer, wall, who[s])
        gap = np.linalg.norm(centre[None] + images[:, None] - centre[a], axis=2) - bound[a] - bound[None]
        for image, b in zip(*np.nonzero(gap < reach)):
            if b == a:
                continue
            shift = images[image]
            apart = ((skins[a].place - centre[b] - shift) ** 2).sum(1)
            mine = np.flatnonzero(apart < (bound[b] + reach) ** 2)
            if len(mine):
                far = skins[b].distance(skins[a].place[mine] - shift, reach)
                lost = np.flatnonzero(np.isinf(far) & (apart[mine] < bound[b] ** 2))                            # no surface near them, yet not farther out than the grain goes: beside it, or deep inside it?
                if len(lost):
                    far[lost] = skins[b].distance(skins[a].place[mine[lost]] - shift, np.inf)
                    far[lost[far[lost] > 0.0]] = np.inf
                    deep += int(np.isfinite(far[lost]).sum())
                closer = far < near[s][mine]
                at = first[a] + mine[closer]
                near[at], who[at], through[at] = far[closer], b, image

    # what touches is counted by triangles, or by parts of them: each belongs to what its nearest corner is nearest to
    lowest = corner[np.arange(len(corner)), near[corner].argmin(1)]
    reached, last = near[corner], max([touch, *(q for q in also if q <= 0.25)]) * cell_um
    split = np.flatnonzero((reached.min(1) < last + NEAR_THE_LIMIT * cell_um) & ((reached.max(1) > min([touch, *also]) * cell_um) | (who[corner] != who[lowest][:, None]).any(1)))
    share, parts = cut_corners(CUT)
    inner, inner_who, inner_through = np.full((len(split), len(share)), np.inf), np.full((len(split), len(share)), NOBODY), np.zeros((len(split), len(share)), int)
    place = np.vstack([q.place for q in skins])
    sites = np.einsum("pc,tcx->tpx", share, place[corner[split]])                                             # the corners of all parts
    told = np.column_stack([np.repeat(np.arange(len(split)), 3), who[corner[split]].ravel(), through[corner[split]].ravel()])
    told = np.unique(told[told[:, 1] != NOBODY], axis=0)                                                       # triangle, what one of its corners is nearest to
    order = np.lexsort((told[:, 2], told[:, 1]))
    told = told[order]
    for at in np.split(np.arange(len(told)), np.flatnonzero((np.diff(told[:, 1:], axis=0) != 0).any(1)) + 1) if len(told) else []:
        b, image, t = told[at[0], 1], told[at[0], 2], told[at, 0]
        q = sites[t].reshape(-1, 3)
        far = (q[:, 2] - floor_um if b == FLOOR else lid_um - q[:, 2] if b == LID else skins[b].distance(q - images[image], np.inf)).reshape(len(t), -1)
        closer = far < inner[t]
        inner[t], inner_who[t], inner_through[t] = np.where(closer, far, inner[t]), np.where(closer, b, inner_who[t]), np.where(closer, image, inner_through[t])
    whole_ones = np.setdiff1d(np.arange(len(corner)), split)
    first_of, small = inner[:, parts].reshape(-1, 3), np.repeat(np.arange(len(split)), len(parts))
    at = parts[np.tile(np.arange(len(parts)), len(split)), first_of.argmin(1)]
    of_triangle = np.concatenate([whole_ones, split[small]])                                                 # of every bit: the triangle that it is, or is a part of
    reached = np.vstack([reached[whole_ones], first_of])
    partner, image_of = np.concatenate([who[lowest[whole_ones]], inner_who[small, at]]), np.concatenate([through[lowest[whole_ones]], inner_through[small, at]])
    size = np.concatenate([area[whole_ones], area[split[small]] / len(parts)])
    of_bit = of_grain[of_triangle]
    below = lambda limit: part_below(np.minimum(reached, 1e3 * cell_um) - limit * cell_um) * size                # um2 of every bit that touch

    def areas(much):
        """{(a, b, image): [bits on the side of a, bits on the side of b]}, a < b"""
        table = {}
        at = np.flatnonzero((much > 0.0) & (partner >= 0))
        key = np.column_stack([of_bit[at], partner[at], image_of[at]])
        for (a, b, image), back in zip(*rows(key)):
            name = (a, b, image) if a < b else (b, a, len(images) - 1 - image)
            table.setdefault(name, [np.zeros(0, int), np.zeros(0, int)])[0 if a < b else 1] = at[back]
        return table

    kind = lambda a, b: KINDS[2 - int(is_am[a]) - int(is_am[b])]
    much = below(touch)
    table, pairs = areas(much), []
    normals, centres, summed, count = {k: [] for k in KINDS}, {k: [] for k in KINDS}, {k: 0.0 for k in KINDS}, {k: 0 for k in KINDS}
    for (a, b, image), sides in sorted(table.items()):
        shift, k = images[image], kind(a, b)
        one, two = (float(much[q].sum()) for q in sides)
        line = centre[b] + shift - centre[a]
        pairs.append(dict(a=int(a), b=int(b), kind=k, area_um2=0.5 * (one + two), area_a_um2=one, area_b_um2=two, line_um=line.tolist()))
        summed[k] += 0.5 * (one + two)
        count[k] += 1
        normals[k].append(np.concatenate(sides))
        centres[k].append(line / np.linalg.norm(line))
    grain, is_grain = partner >= 0, is_am[np.maximum(partner, 0)]
    per_grain = lambda which: np.bincount(of_bit[which], much[which], n)
    whole, by_am, by_se, by_floor, by_lid = np.bincount(of_grain, area, n), per_grain(grain & is_grain), per_grain(grain & ~is_grain), per_grain(partner == FLOOR), per_grain(partner == LID)
    grains = []
    for g in range(n):
        q = dict(kind="AM" if is_am[g] else "SE", centre_um=centre[g].tolist(), surface_um2=float(whole[g]), volume_of_ball=float(of_ball[g]), touches_AM_um2=float(by_am[g]),
                 touches_SE_um2=float(by_se[g]), touches_floor_um2=float(by_floor[g]), touches_lid_um2=float(by_lid[g]))
        q["coverage"] = q["touches_SE_um2"] / free(q) if is_am[g] and free(q) > 0 else None
        grains.append(q)
    ams = [q for q in grains if q["kind"] == "AM"]
    open_um2 = sum(free(q) for q in ams)

    def of(k):
        at = np.concatenate(normals[k]) if normals[k] else np.zeros(0, int)
        return tensor(normal[of_triangle[at]], weight=much[at])

    def total(limit):
        some = below(limit)
        return {k: sum(0.5 * float(some[q[0]].sum() + some[q[1]].sum()) for name, q in areas(some).items() if kind(*name[:2]) == k) for k in KINDS}
    return dict(label=LABEL, physics_result=False, touch_cells=touch, cell_um=float(cell_um), left_behind=left_behind, left_behind_touching=int((near[mended] <= touch * cell_um).sum()), deep_points=deep, grains=grains, pairs=pairs, contacts=count, area_um2=summed,
                area_at_um2={f"{q:g}": total(q) for q in also}, surface_um2={k: sum(q["surface_um2"] for q in grains if q["kind"] == k) if any(q["kind"] == k for q in grains) else None for k in ("AM", "SE")},
                coverage=sum(q["touches_SE_um2"] for q in ams) / open_um2 if open_um2 > 0 else None, normals={k: of(k) for k in KINDS},
                centres={k: tensor(np.array(centres[k]), np.ones(count[k])) if count[k] else None for k in KINDS}, points=dict(distance_um=near, partner=who, corner=corner, area_um2=area, touching_um2=np.bincount(of_triangle, much, len(corner))))


def of_engine(bed, mx, z_lid, **more):
    """The same reading of a bed of the engine (bed: its Bed) in a state of it: mx, z_lid as the state has them (box units)."""
    balls, given = balls_of(bed, mx, z_lid)
    return dict(read(**given, **more), bodies=balls.tolist(), floor_um=given["floor_um"], lid_um=given["lid_um"])


def balls_of(bed, mx, z_lid):
    """(numbers of the bodies that are grains, what read() asks for).  Bodies without curvature (the thin plates of the shear tool) are walls: the floor is then the upper face of the
    lower one, the lid the lower face of the upper one."""
    um, body, z_floor = bed.lx_um, np.asarray(bed.mbody), bed.z_floor
    if not (np.diff(body) >= 0).all():
        raise ValueError("NOT_READ: the surface points of a grain do not lie together")
    points = (np.asarray(mx, float) - np.array([0.0, 0.0, z_floor])) * um
    balls, floor, lid = np.flatnonzero(np.asarray(bed.body_curvature) > 0.0), 0.0, (float(z_lid) - z_floor) * um
    for b in np.flatnonzero(np.asarray(bed.body_curvature) <= 0.0):
        z = points[body == b, 2]
        middle = 0.5 * (z.min() + z.max())
        if middle < 0.5 * lid:
            floor = float(np.median(z[z > middle]))
        else:
            lid = float(np.median(z[z <= middle]))
    keep, new = np.isin(body, balls), np.full(len(bed.body_curvature), -1)
    new[balls] = np.arange(len(balls))
    many = np.bincount(new[body[keep]], minlength=len(balls))
    is_am = np.array([bed.materials[m].name == "AM" for m in np.asarray(bed.body_material)[balls]])
    return balls, dict(points_um=points[keep], body=new[body[keep]], is_am=is_am, made=np.vstack([directions(k) for k in many]), radius_um=um / np.asarray(bed.body_curvature)[balls],
                       sides_um=(bed.lx_um, bed.ly_um), cell_um=bed.dx * um, floor_um=floor, lid_um=lid)


def free(g):
    """The part of the surface of a grain that SE could touch."""
    return g["surface_um2"] - g["touches_AM_um2"] - g["touches_floor_um2"] - g["touches_lid_um2"]


def rows(key):
    """(distinct rows, the places of each)"""
    if not len(key):
        return [], []
    which, back = np.unique(key, axis=0, return_inverse=True)
    order = np.argsort(back.ravel(), kind="stable")
    return [tuple(int(v) for v in r) for r in which], np.split(order, np.cumsum(np.bincount(back.ravel()))[:-1])
