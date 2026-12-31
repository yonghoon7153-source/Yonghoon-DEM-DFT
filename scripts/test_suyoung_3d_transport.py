"""Beds whose conductivity is known: does the reader of ion and electron flow say what it is?

    python3 -B scripts/test_suyoung_3d_transport.py --selftest       # NumPy + SciPy, about half a minute
    python3 -B scripts/test_suyoung_3d_transport.py --mutants        # break the reader on purpose: every fault must turn a test red
"""
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import suyoung_3d_contact_area as A  # noqa: E402
import suyoung_3d_transport as T  # noqa: E402

CELL = 0.125                    # um
REST = -0.1 * CELL              # pressed surfaces come to rest a tenth of a cell inside each other


def shape(centre, radius_of, many=6000):
    """A grain whose surface lies radius_of(direction) from its middle."""
    u = A.directions(many)
    return np.asarray(centre, float) + radius_of(u)[:, None] * u


def brick(low, high, many=6000):
    low, high = np.asarray(low, float), np.asarray(high, float)
    half = 0.5 * (high - low)
    return shape(0.5 * (low + high), lambda u: (half / np.maximum(np.abs(u), 1e-12)).min(1), many)


def ball(centre, r, cuts=(), many=6000):
    """A ball cut by planes: cuts = (axis, distance from the middle)."""
    def radius_of(u):
        out = np.full(len(u), float(r))
        for axis, at in cuts:
            s = u @ np.asarray(axis, float)
            out = np.where(s > 1e-12, np.minimum(out, at / np.maximum(s, 1e-12)), out)
        return out
    return shape(centre, radius_of, many)


def bed(shapes, kinds, sides, lid, floor=0.0, **more):
    p, body = np.vstack(shapes), np.repeat(np.arange(len(shapes)), [len(q) for q in shapes])
    p[:, 0] %= sides[0]
    p[:, 1] %= sides[1]
    return T.read(p, body, np.array([k == "AM" for k in kinds]), np.vstack([A.directions(len(q)) for q in shapes]), np.ones(len(shapes)), sides, CELL, floor, lid, **more)


def one(answer, kind="SE", k=0):
    return answer["carriers"][kind]["answers"][k]


def of_a_cut_ball(r, at, n=160):
    """Conductance (um) of a ball between two discs that are its cut faces, from its section (r, z): another solver, ring by ring."""
    dr, dz = r / n, 2 * at / n
    rr, zz = (np.arange(n) + 0.5) * dr, -at + (np.arange(n) + 0.5) * dz
    inside = rr[:, None] ** 2 + zz[None] ** 2 <= r * r
    number = np.full((n, n), -1)
    number[inside] = np.arange(int(inside.sum()))
    m, rows, d, b = int(inside.sum()), [], np.zeros(int(inside.sum())), np.zeros(int(inside.sum()))
    for a, c, g in ((number[:-1], number[1:], (2 * math.pi * np.arange(1, n) * dr * dz / dr)[:, None] * np.ones(n)), (number[:, :-1], number[:, 1:], (2 * math.pi * rr * dr / dz)[:, None] * np.ones(n - 1))):
        k = (a >= 0) & (c >= 0)
        rows.append((a[k], c[k], g[k]))
        d += np.bincount(a[k], g[k], m) + np.bincount(c[k], g[k], m)
    end = 2 * math.pi * rr * dr / (0.5 * dz)
    low, high = number[:, 0], number[:, -1]
    for wall, level in ((low, 1.0), (high, 0.0)):
        k = wall >= 0
        d += np.bincount(wall[k], end[k], m)
        b += np.bincount(wall[k], end[k] * level, m)
    i, j, g = (np.concatenate(q) for q in zip(*rows))
    phi = spsolve(coo_matrix((np.concatenate([d, -g, -g]), (np.concatenate([np.arange(m), i, j]), np.concatenate([np.arange(m), j, i])))).tocsc(), b)
    k = high >= 0
    return float((end[k] * phi[high[k]]).sum())


def tube(b, a, n, off=(0.0, 0.0), long=1.5):
    """The net of two halves of a round bar (radius b, n voxels to it) that meet only inside a disc of radius a (off: its middle, in voxels); the section of the bar and the radius of the disc
    as the voxels show them."""
    grid = T.Grid((2.25 * b, 2.25 * b), 0.0, 2 * long * b, b / n)
    p = [(np.arange(q) + 0.5) * h - 0.5 * s for q, h, s in zip(grid.n, grid.h, grid.size)]
    r, near = np.hypot(p[0][:, None], p[1][None]), np.hypot(p[0][:, None] - off[0] * grid.h[0], p[1][None] - off[1] * grid.h[1]) < a
    label = np.where((r <= b)[:, :, None], (p[2] > 0).astype(int)[None, None], -1)
    number, out = np.arange(label.size).reshape(label.shape), []
    for axis in range(3):
        i, j, u, v = (np.moveaxis(q, axis, 0) for q in (number, number, label, label))
        i, j, u, v = i[:-1].ravel(), j[1:].ravel(), u[:-1].ravel(), v[1:].ravel()
        k = (u >= 0) & (v >= 0)
        open_ = np.ones(len(i), bool) if axis < 2 else (u == v) | np.broadcast_to(near, (grid.n[2] - 1,) + r.shape).ravel()
        out.append(T.Faces(i[k], j[k], (u != v)[k], np.ones(int(k.sum())), open_[k]))
    net = T.joined(T.with_rims(out, label.shape), label, number[:, :, 0][label[:, :, 0] >= 0], number[:, :, -1][label[:, :, -1] >= 0])
    return net, grid, float((r <= b).sum() * grid.face[2]), math.sqrt(near.sum() * grid.face[2] / math.pi)


def neck(e):
    """What a disc resists in a round bar of radius 1, both sides (Roess): e = its radius."""
    return (1 - 1.40925 * e + 0.29591 * e ** 3 + 0.05254 * e ** 5 + 0.02105 * e ** 7) / (2 * e)


def slab(low, high):
    """Four grains that fill the box of 2 x 2 um between two heights."""
    d = -REST / 2
    return [brick((x - d, y - d, low), (x + 1 + d, y + 1 + d, high), many=8000) for x in (0, 1) for y in (0, 1)]


class Plain(unittest.TestCase):
    def test_a_full_box_lets_everything_through(self):
        got = one(bed(slab(-0.01, 1.51), ["SE"] * 4, (2.0, 2.0), 1.5, axes="xyz"))
        for axis in "xyz":
            self.assertAlmostEqual(got[f"f_{axis}"], 1.0, delta=1e-6)
        self.assertAlmostEqual(got["f_z_inner"], 1.0, delta=1e-6)

    def test_a_column_counts_with_its_section(self):
        q = bed([brick((0.5, 0.5, -0.002), (1.5, 1.5, 1.502), many=20000)], ["SE"], (2.0, 2.0), 1.5)
        self.assertAlmostEqual(one(q)["f_z"], 0.25, delta=0.004)
        self.assertAlmostEqual(q["carriers"]["SE"]["part"], 0.25, delta=0.002)
        self.assertAlmostEqual(one(q)["tortuosity_z"], 1.0, delta=0.02)
        self.assertEqual(q["carriers"]["AM"]["answers"], [])

    def test_ions_and_electrons_have_their_own_way(self):
        """Two columns side by side, one of each kind; and a floor of the other kind that shuts the ions out."""
        columns = [brick((0.0, 0.0, -0.002), (0.5, 1.5, 1.502), many=20000), brick((0.75, 0.0, -0.002), (1.5, 1.5, 1.502), many=20000)]
        q = bed(columns, ["SE", "AM"], (2.0, 2.0), 1.5)
        self.assertAlmostEqual(one(q, "SE")["f_z"], 0.5 * 1.5 / 4, delta=0.004)
        self.assertAlmostEqual(one(q, "AM")["f_z"], 0.75 * 1.5 / 4, delta=0.006)
        self.assertAlmostEqual(q["carriers"]["SE"]["part"], 0.5 * 1.5 / 4, delta=0.003)
        self.assertAlmostEqual(q["carriers"]["AM"]["part"], 0.75 * 1.5 / 4, delta=0.004)
        level = one(q, "SE")["level_z"]
        self.assertAlmostEqual(max(abs(v - 1 + (k + 0.5) / len(level)) for k, v in enumerate(level)), 0.0, delta=1e-3)                  # an even fall
        shut = bed(slab(0.5 + REST, 1.502) + slab(-0.002, 0.5), ["SE"] * 4 + ["AM"] * 4, (2.0, 2.0), 1.5)
        for kind in ("SE", "AM"):
            self.assertEqual(one(shut, kind)["f_z"], 0.0)
            self.assertIsNone(one(shut, kind)["tortuosity_z"])
            self.assertEqual(shut["carriers"][kind]["connected"], 0.0)

    def test_the_floor_need_not_lie_at_zero(self):
        low = bed([brick((0.5, 0.5, 0.248), (1.5, 1.5, 1.752), many=20000)], ["SE"], (2.0, 2.0), 1.75, floor=0.25)
        self.assertAlmostEqual(one(low)["f_z"], 0.25, delta=0.004)


    def test_a_grain_that_hangs_free_is_not_on_the_way(self):
        """A column from floor to lid, and beside it a grain that touches nothing: it carries nothing and has no part in the mean potential of the layers."""
        q = bed([brick((0.0, 0.0, -0.002), (0.75, 1.5, 1.502), many=20000), brick((1.0, 0.0, 0.25), (1.75, 1.5, 1.0), many=20000)], ["SE", "SE"], (2.0, 2.0), 1.5)["carriers"]["SE"]
        self.assertAlmostEqual(q["connected"], 1.5 / (1.5 + 0.75), delta=0.01)
        a = q["answers"][0]
        self.assertAlmostEqual(a["f_z"], 0.75 * 1.5 / 4, delta=0.006)
        self.assertLess(max(abs(v - 1 + (k + 0.5) / len(a["level_z"])) for k, v in enumerate(a["level_z"])), 1e-3)
        self.assertLess(a["unknowns_z"], 0.7 * sum((0.75 * 1.5 * 1.5, 0.75 * 1.5 * 0.75)) / 0.0625 ** 3)


class Boundaries(unittest.TestCase):
    def slabs(self, gap, **more):
        return bed(slab(-0.002, 0.75 - gap / 2) + slab(0.75 + gap / 2, 1.502), ["SE"] * 8, (2.0, 2.0), 1.5, **more)

    def test_a_boundary_adds_its_length(self):
        got = self.slabs(REST, boundaries_um=(0.0, 1.5, 6.0))
        for k, more in enumerate((0.0, 1.5, 6.0)):
            self.assertAlmostEqual(one(got, k=k)["f_z"] * (1.5 + more) / 1.5, 1.0, delta=0.01)        # at the edges of the bricks the nearest side is another one
            self.assertAlmostEqual(one(got, k=k)["tortuosity_z"] / ((1.5 + more) / 1.5), 1.0, delta=0.05)        # no square root; the bricks lie a little in each other

    def test_open_only_where_the_surfaces_touch(self):
        """Neighbouring voxels on both sides of a gap that is narrower than a voxel."""
        self.assertAlmostEqual(one(self.slabs(0.02 * CELL))["f_z"], 1.0, delta=0.02)
        got = self.slabs(0.12 * CELL)
        self.assertEqual(one(got)["f_z"], 0.0)
        self.assertGreater(got["carriers"]["SE"]["faces_shut"], 200)
        self.assertAlmostEqual(one(self.slabs(0.12 * CELL, touch=0.2))["f_z"], 1.0, delta=0.05)

    def test_a_grain_that_does_not_reach_the_floor(self):
        short = bed([brick((0.5, 0.5, 0.2 * CELL), (1.5, 1.5, 1.502))], ["SE"], (2.0, 2.0), 1.5)
        self.assertEqual(one(short)["f_z"], 0.0)
        self.assertEqual(one(bed([brick((0.5, 0.5, -0.002), (1.5, 1.5, 1.5 - 0.2 * CELL))], ["SE"], (2.0, 2.0), 1.5))["f_z"], 0.0)

    def test_a_slanted_boundary_counts_with_its_area(self):
        """A column cut by a plane that rises with 25 and 38 degrees: when the boundary resists far more than the grains, what gets through is its area / its length."""
        w, h, long = 1.0, 3.0, 400.0

        def half(sign, middle, n):
            c = middle + np.array([0.0, 0.0, sign * 0.95])
            low, high = np.array([0.5, 0.5, -0.002]), np.array([1.5, 1.5, 3.002])
            def radius_of(u):
                out = np.full(len(u), np.inf)
                for a in range(3):
                    out = np.minimum(out, np.where(u[:, a] > 0, (high[a] - c[a]) / np.maximum(u[:, a], 1e-12), (low[a] - c[a]) / np.minimum(u[:, a], -1e-12)))
                s, d = -sign * (u @ n), sign * ((c - middle) @ n) - 0.5 * REST                      # a little beyond the plane: the halves lie 0.1 cells in each other
                return np.where(s > 1e-12, np.minimum(out, d / np.maximum(s, 1e-12)), out)
            return shape(c, radius_of, 20000)
        for tilt in (math.radians(25), math.radians(38)):
            plane = np.array([1.0, 1.0, 1.517]), np.array([-math.sin(tilt), 0.0, math.cos(tilt)])                     # not through the middles of the voxels
            got = one(bed([half(-1.0, *plane), half(1.0, *plane)], ["SE", "SE"], (2.0, 2.0), h, boundaries_um=(long,)))["f_z"]
            self.assertAlmostEqual(got / (1.0 / (h / w ** 2 + long * math.cos(tilt) / w ** 2) * h / 4.0), 1.0, delta=0.03)


    def test_between_two_cuts_floor_and_lid_do_not_count(self):
        """A column that stands on the floor and does not reach the lid; one with a boundary at half its height; and nothing where nothing leads across."""
        short = bed([brick((0.5, 0.5, -0.002), (1.5, 1.5, 1.5 - 0.5 * CELL), many=20000)], ["SE"], (2.0, 2.0), 1.5)
        self.assertEqual(one(short)["f_z"], 0.0)
        self.assertAlmostEqual(one(short)["f_z_inside"], 0.25, delta=0.004)
        self.assertAlmostEqual(short["carriers"]["SE"]["part_inside"], 0.25, delta=0.004)
        got = self.slabs(REST, boundaries_um=(0.0, 1.5))
        self.assertAlmostEqual(one(got)["f_z_inside"], 1.0, delta=1e-6)
        self.assertAlmostEqual(one(got, k=1)["f_z_inside"] * (0.75 + 1.5) / 0.75, 1.0, delta=0.01)
        self.assertEqual(one(self.slabs(0.12 * CELL))["f_z_inside"], 0.0)

    def test_what_lies_between_two_heights(self):
        """A bed with one boundary: below it 1 / area per um, with the boundary in between its length more; the three parts make the whole."""
        got = self.slabs(REST, boundaries_um=(0.0, 1.5))
        for k, more in enumerate((0.0, 1.5)):
            low, across, high = (T.resistance(got, "SE", a, b, k) for a, b in ((0.0, 0.5), (0.5, 1.0), (1.0, 1.5)))
            self.assertAlmostEqual(low * 4.0, 0.5, delta=0.01)
            self.assertAlmostEqual(across * 4.0, 0.5 + more, delta=0.03)
            self.assertAlmostEqual(1.5 / (4.0 * (low + across + high)), one(got, k=k)["f_z"], delta=1e-6)
        self.assertEqual(T.resistance(self.slabs(0.12 * CELL), "SE", 0.0, 1.0), math.inf)


class Necks(unittest.TestCase):
    def test_a_disc_in_a_round_bar(self):
        """Two halves that meet inside a disc: length / section + (1 - 1.40925 e + 0.29591 e^3 + 0.05254 e^5 + 0.02105 e^7) / (2 a), e = a / b (Roess)."""
        def off(n, e, where):
            net, grid, area, a = tube(1.0, e, n, where)
            whole = grid.size[2] / (T.through(net, grid)["f"] * grid.size[0] * grid.size[1])
            return (whole - grid.size[2] / area) / neck(a) - 1
        coarse, fine = ([off(n, e, where) for e in (0.2, 0.3, 0.5) for where in ((0.0, 0.0), (0.31, 0.17))] for n in (12, 24))
        self.assertLess(max(abs(q) for q in coarse), 0.075)
        self.assertLess(max(abs(q) for q in fine), 0.04)
        was, T.RIM = T.RIM, 1.0                                                                 # without it: 15 and 8 % too much
        try:
            self.assertGreater(min(off(12, e, (0.31, 0.17)) for e in (0.2, 0.3, 0.5)), 0.13)
        finally:
            T.RIM = was

    def test_which_faces_lie_at_a_rim(self):
        """Two layers of 4 x 3 voxels, shut between them for the first two of the four columns: the slit ends between columns 1 and 2, and (the box repeats) between 3 and 0."""
        shape, number, three = (4, 3, 2), np.arange(24).reshape(4, 3, 2), []
        for axis in range(3):
            i, j = (number, np.roll(number, -1, axis)) if axis < 2 else (number[:, :, :1], number[:, :, 1:])
            column = np.argwhere(np.ones(i.shape, bool))[:, 0]
            three.append(T.Faces(i.ravel(), j.ravel(), np.full(i.size, axis == 2), np.ones(i.size), column >= 2 if axis == 2 else np.ones(i.size, bool)))
        x, y, z = T.with_rims(three, shape)
        self.assertEqual(x.rims.reshape(shape)[:, 0].tolist(), [[0, 0], [1, 1], [0, 0], [1, 1]])
        self.assertTrue((x.rims.reshape(shape) == x.rims.reshape(shape)[:, :1]).all() and (y.rims == 0).all())
        self.assertEqual(z.rims[z.open].tolist(), [1] * 6)
        self.assertEqual(T.weights([x, y, z], T.Grid((4.0, 3.0), 0.0, 2.0, 1.0), 0.0)[2][z.open].round(3).tolist(), [1.554] * 6)
        self.assertLess(T.weights([x, y, z], T.Grid((4.0, 3.0), 0.0, 2.0, 1.0), 1e6)[0].max(), 1.001)               # a boundary that resists far more than a voxel: no crowding

    def test_two_flattened_balls_between_floor_and_lid(self):
        """Against the same ball solved ring by ring; and finer voxels come nearer."""
        r, at = 0.5, 0.42
        want = 0.5 * of_a_cut_ball(r, at)                                                       # two in a row
        stack = [ball((0.8, 0.8, at), r, (((0, 0, 1), at - REST / 2), ((0, 0, -1), at + 0.002))), ball((0.8, 0.8, 3 * at), r, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - REST / 2)))]
        off = [one(bed(stack, ["SE", "SE"], (1.6, 1.6), 4 * at, voxel=v))["f_z"] * 1.6 ** 2 / (4 * at) / want - 1 for v in (0.5, 0.25)]
        self.assertLess(abs(off[0]), 0.12)
        self.assertLess(abs(off[1]), 0.06)

    def test_the_same_balls_lying_along_x_across_the_side_of_the_box(self):
        r, at = 0.5, 0.42
        want = 0.5 * of_a_cut_ball(r, at)
        cuts = (((1, 0, 0), at - REST / 2), ((-1, 0, 0), at - REST / 2))
        for along, sides in ((0, (4 * at, 1.6)), (1, (1.6, 4 * at))):
            turned = tuple((np.roll(np.array(axis), along), d) for axis, d in cuts)
            places = [np.array([0.1 + k * 2 * at, 0.8, 0.7]) for k in (0, 1)]
            if along:
                places = [q[[1, 0, 2]] for q in places]
            got = one(bed([ball(q, r, turned) for q in places], ["SE", "SE"], sides, 1.4, voxel=0.25, axes="xy"))
            self.assertAlmostEqual(got[f"f_{'xy'[along]}"] * 1.6 * 1.4 / (4 * at) / want, 1.0, delta=0.07)
            self.assertLess(got[f"f_{'yx'[along]}"], 1e-6)

    def test_grains_that_touch_no_plate_are_solved_as_well(self):
        """A full box of eight grains with boundaries, asked along x: only differences of the potential are fixed.  A constant that runs away would keep the search from its end."""
        was, T.RESIDUAL = T.RESIDUAL, 1e-10
        try:
            r = bed(slab(-0.002, 0.75 - REST / 2) + slab(0.75 + REST / 2, 1.502), ["SE"] * 8, (2.0, 2.0), 1.5, boundaries_um=(1.5, 30.0), axes="xy")
        finally:
            T.RESIDUAL = was
        for k, more in enumerate((1.5, 30.0)):
            for axis in "xy":
                self.assertAlmostEqual(one(r, k=k)[f"f_{axis}"] * (2.0 + 2 * more) / 2.0, 1.0, delta=0.02)          # two boundaries on the way
                self.assertLess(one(r, k=k)[f"steps_{axis}"], 300)

    def test_where_the_box_begins_does_not_matter(self):
        r, at = 0.5, 0.42
        def stack(x, y):
            return [ball((x, y, at), r, (((0, 0, 1), at - REST / 2), ((0, 0, -1), at + 0.002))), ball((x, y, 3 * at), r, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - REST / 2)))]
        a, b = (one(bed(stack(*q), ["SE", "SE"], (1.5, 1.5), 4 * at))["f_z"] for q in ((0.75, 0.75), (0.0, 0.25)))
        self.assertAlmostEqual(a / b, 1.0, delta=1e-6)


class Beside(unittest.TestCase):
    def test_the_network_of_contacts(self):
        """floor - 1 - 2 - lid, and a grain that hangs on 1 and leads nowhere."""
        grains = [dict(touches_floor_um2=math.pi * 0.09, touches_lid_um2=0.0), dict(touches_floor_um2=0.0, touches_lid_um2=math.pi * 0.04), dict(touches_floor_um2=0.0, touches_lid_um2=0.0),
                  dict(touches_floor_um2=1.0, touches_lid_um2=1.0)]
        pairs = [dict(a=0, b=1, area_um2=math.pi * 0.16), dict(a=0, b=2, area_um2=0.5), dict(a=1, b=3, area_um2=0.5)]
        got = T.network(dict(grains=grains, pairs=pairs), np.array([True, True, True, False]))
        self.assertAlmostEqual(got, 1 / (1 / (4 * 0.3) + 1 / (2 * 0.4) + 1 / (4 * 0.2)), delta=1e-9)
        self.assertIsNone(T.network(dict(grains=grains, pairs=pairs[1:]), np.array([True, True, True, False])))

    def test_beside_the_voxels(self):
        r, at = 0.5, 0.46
        stack = [ball((0.8, 0.8, at), r, (((0, 0, 1), at - REST / 2), ((0, 0, -1), at + 0.002))), ball((0.8, 0.8, 3 * at), r, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - REST / 2)))]
        p, body = np.vstack(stack), np.repeat([0, 1], [len(q) for q in stack])
        given = dict(points_um=p, body=body, is_am=np.array([False, False]), made=np.vstack([A.directions(len(q)) for q in stack]), radius_um=np.array([r, r]), sides_um=(1.6, 1.6), cell_um=CELL, floor_um=0.0, lid_um=4 * at)
        contacts = A.read(**given)
        got = T.read(**given, contacts=contacts, voxel=0.25)["carriers"]["SE"]
        a, f, u = (math.sqrt(q / math.pi) for q in (contacts["pairs"][0]["area_um2"], contacts["grains"][0]["touches_floor_um2"], contacts["grains"][1]["touches_lid_um2"]))
        self.assertAlmostEqual(got["f_z_network"], 1 / (1 / (4 * f) + 1 / (2 * a) + 1 / (4 * u)) * 4 * at / 1.6 ** 2, delta=1e-9)
        self.assertTrue(0.7 < got["f_z_network"] / got["answers"][0]["f_z"] < 1.5)

    def test_a_bed_of_the_engine(self):
        """Box units, bodies in the order of the engine; a plate without curvature is a wall."""
        um, r = 2.0, 0.5
        at = 0.45
        cuts = lambda low, high: (((0, 0, 1), high), ((0, 0, -1), low))
        shapes = [ball((1.0, 1.0, at), r, cuts(at + 0.002, at - REST / 2)), ball((1.0, 1.0, 3 * at), r, cuts(at - REST / 2, at + 0.002))]
        want = bed(shapes, ["SE", "SE"], (um, um), 4 * at)
        p, body = np.vstack(shapes), np.repeat([0, 1], [len(q) for q in shapes])
        e = SimpleNamespace(lx_um=um, ly_um=um, dx=CELL / um, z_floor=0.125, mbody=body, body_curvature=np.array([um / r, um / r]), body_material=np.array([1, 1]), materials=[SimpleNamespace(name="AM"), SimpleNamespace(name="SE")])
        got = T.of_engine(e, p / um + np.array([0, 0, 0.125]), 0.125 + 4 * at / um, contacts=True)
        self.assertAlmostEqual(one(got)["f_z"], one(want)["f_z"], delta=1e-9)
        self.assertGreater(got["carriers"]["SE"]["f_z_network"], 0.0)

    def test_what_is_refused(self):
        self.assertRaises(ValueError, T.read, np.zeros((3, 3)), np.array([0, 1, 0]), np.array([False, False]), np.zeros((3, 3)), np.ones(2), (1.0, 1.0), CELL, 0.0, 1.0)
        shapes = [brick((0.5, 0.5, -0.002), (1.5, 1.5, 1.502))]
        self.assertRaises(ValueError, bed, shapes, ["SE"], (2.0, 2.0), -1.0)
        r, at, solved = 0.5, 0.42, T.solved
        stack = [ball((0.8, 0.8, at), r, (((0, 0, 1), at - REST / 2), ((0, 0, -1), at + 0.002))), ball((0.8, 0.8, 3 * at), r, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - REST / 2)))]
        try:
            for wrong in (lambda a, b, start, *_: (0.3 + 0.0 * start, 0, 1.0), lambda a, b, start, *_: (start, 0, 1.0)):       # more in than out; an even fall: as much in as out, more burnt
                T.solved = wrong
                self.assertRaises(RuntimeError, bed, stack, ["SE", "SE"], (1.6, 1.6), 4 * at)
        finally:
            T.solved = solved


FAULTS = {
    "every face between two grains is open": ("open_[at] = gap <= touch_um", "open_[at] = True"),
    "shut faces stay in the net": ("[f.only(f.open, new) for f in three]", "[f.only(slice(None), new) for f in three]"),
    "voxels without a way stay": ("ways = float(way.sum() / max(1, voxels.sum())), net.only(way)", "ways = float(way.sum() / max(1, voxels.sum())), net"),
    "a floating piece is held by almost nothing": ("hold[g] = max(own[g], 1e-3 * d.max())", "hold[g] = 1e-9 * d.max()"),
    "the plates are not where the fall begins": ("[1.0] + [v for _, v in there] + [0.0]", "[there[0][1]] + [v for _, v in there] + [there[-1][1]]"),
    "the cuts lie at floor and lid": ("low, high = (int(round(q * grid.n[2])) for q in band)", "low, high = 0, grid.n[2]"),
    "the bed between the cuts keeps its whole height": ("(high - low) * grid.h[2], 1.0)", "grid.size[2], 1.0)"),
    "layers counted along another side": ("at % label.shape[2]", "at % label.shape[1]"),
    "only one of the two surfaces is asked": ("gap[part] += d", "gap[part] = d"),
    "a slanted boundary counts face by face": ("boundary_um * f.differ * f.slant", "boundary_um * f.differ"),
    "a boundary inside every grain": ("boundary_um * f.differ * f.slant", "boundary_um * f.slant"),
    "no crowding at the rims": ("RIM = 2 ** 0.25 / (2 * math.sin(math.pi / 8))", "RIM = 1.0"),
    "rims only across the contact": ("for axis, other in ((u, v), (v, u)):", "for axis, other in ((v, u),):"),
    "rims at every shut face": ("for q in around) == 1)", "for q in around) >= 1)"),
    "rims on one side only": ("            count[axis] += np.roll(end, 1, other)\n", ""),
    "crowding whatever the boundary resists": ("(RIM ** np.minimum(f.rims, 2) - 1.0) / (1.0 + boundary_um / h)", "(RIM ** np.minimum(f.rims, 2) - 1.0)"),
    "a whole voxel before the plates": ("grid.face[2] / (0.5 * grid.h[2])", "grid.face[2] / grid.h[2]"),
    "the plates touch whatever lies in the layer": ("keep = d <= touch_um", "keep = d <= 1e9"),
    "the lid is asked where the floor is": ("(0.0 if wall == 0 else grid.size[2])", "0.0"),
    "the box repeats in height": ("            a, b, i, j = label[:, :, :-1], label[:, :, 1:], number[:, :, :-1], number[:, :, 1:]", "            a, b, i, j = label, np.roll(label, -1, 2), number, np.roll(number, -1, 2)"),
    "the box does not repeat in x and y": ("        if axis < 2:\n            a, b, i, j = label, np.roll(label, -1, axis), number, np.roll(number, -1, axis)", "        if axis < 2:\n            cut = [slice(None)] * 3\n            cut[axis] = slice(0, -1)\n            cut = tuple(cut)\n            a, b, i, j = label[cut], np.roll(label, -1, axis)[cut], number[cut], np.roll(number, -1, axis)[cut]"),
    "electrons and ions change places": ('carrier = is_am == (kind == "AM")', 'carrier = is_am != (kind == "AM")'),
    "square root of the tortuosity": ('part / a[f"f_{k}"] if', 'math.sqrt(part / a[f"f_{k}"]) if'),
    "the part counted in voxels of the whole solid": ("float(volume[carrier].sum() / box)", "float(volume.sum() / box)"),
    "the inner fall over the whole height": ("(BAND[1] - BAND[0]) / fall", "1.0 / fall"),
    "contact network with half a contact": ("2.0 * math.sqrt(p[\"area_um2\"] / math.pi)", "1.0 * math.sqrt(p[\"area_um2\"] / math.pi)"),
    "plates in the network like contacts": ("4.0 * math.sqrt(q[f\"touches_{w}_um2\"] / math.pi)", "2.0 * math.sqrt(q[f\"touches_{w}_um2\"] / math.pi)"),
    "grains across the side of the box are lost": ("(at[:, 0] % grid.n[0], at[:, 1] % grid.n[1], at[:, 2])", "(np.clip(at[:, 0], 0, grid.n[0] - 1), np.clip(at[:, 1], 0, grid.n[1] - 1), at[:, 2])"),
    "faces across the side are measured on the wrong side": ("s.centre + A.folded(middle[part] - s.centre, sides_um)", "middle[part]"),
    "in and out are enough": ("if max(abs(into - flow), abs(out - flow)) <= FLOW * flow:", "if abs(into - out) <= FLOW * flow:"),
    "the first search is good enough": ("RESIDUAL, FLOW = 1e-8, 1e-4", "RESIDUAL, FLOW = 1e-2, 1.0"),
    "the mean fall is not counted along x": ("(psi[i] - psi[j] + h) * h", "(psi[i] - psi[j]) * h"),
    "the floor lies at zero": ("np.array([0.0, 0.0, floor_um])", "np.array([0.0, 0.0, 0.0])"),
    "the first grain keeps what two claim": ("take = d < depth[k]", "take = (d < 0) & (label[k] < 0)"),
}


def mutants():
    source, left = (HERE / "suyoung_3d_transport.py").read_text(encoding="utf-8"), []
    for name, (was, now) in [("(no fault)", ("", ""))] + list(FAULTS.items()):
        assert not was or source.count(was) >= 1, name
        with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
            (Path(d) / "suyoung_3d_transport.py").write_text(source.replace(was, now) if was else source, encoding="utf-8")
            for f in ("suyoung_3d_contact_area.py", "test_suyoung_3d_transport.py"):
                (Path(d) / f).write_bytes((HERE / f).read_bytes())
            r = subprocess.run([sys.executable, "-B", str(Path(d) / "test_suyoung_3d_transport.py"), "--selftest"], capture_output=True, text=True)
        red = r.returncode != 0
        print(f"{'red  ' if red else 'GREEN'} {name}", flush=True)
        if red == (name == "(no fault)"):
            left.append(name)
    print("every fault turned a test red" if not left else f"NOT SEEN: {left}")
    return 1 if left else 0


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        sys.exit(mutants())
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
