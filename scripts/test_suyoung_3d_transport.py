"""Beds whose conductivity is known: does the reader of ion and electron flow say what it is?

    python3 -B scripts/test_suyoung_3d_transport.py --selftest       # NumPy + SciPy, about a minute; the classes may run side by side (Plain, Boundaries, Necks, Search, Pieces, Beside)
    python3 -B scripts/test_suyoung_3d_transport.py --mutants        # break the reader on purpose: every fault must turn a test red
"""
import math
import os
from concurrent.futures import ThreadPoolExecutor
import functools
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
    """Conductance (um) of a ball between two discs that are its cut faces, from its section (r, z): another solver, ring by ring.  About n rings to its radius, the discs end just between two of them."""
    a = math.sqrt(r * r - at * at)
    dr = a / max(1, round(n * a / r))
    n, high = math.ceil(r / dr), 2 * max(1, round(at / dr))
    dz = 2 * at / high
    rr, zz = (np.arange(n) + 0.5) * dr, -at + (np.arange(high) + 0.5) * dz
    inside = rr[:, None] ** 2 + zz[None] ** 2 <= r * r
    number = np.full((n, high), -1)
    number[inside] = np.arange(int(inside.sum()))
    m, rows, d, b = int(inside.sum()), [], np.zeros(int(inside.sum())), np.zeros(int(inside.sum()))
    for a, c, g in ((number[:-1], number[1:], (2 * math.pi * np.arange(1, n) * dr * dz / dr)[:, None] * np.ones(high)), (number[:, :-1], number[:, 1:], (2 * math.pi * rr * dr / dz)[:, None] * np.ones(high - 1))):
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


@functools.lru_cache(None)
def between_flats(r, at):
    """The conductance of that ball for rings of no size: what is left goes with their size."""
    a, b = (of_a_cut_ball(r, at, n) for n in (120, 240))
    return 2 * b - a


def chain(r, flat, turn, place, cell=CELL, many_points=3000):
    """(what the reader asks for, the f_x that is right) of a row of balls that touch with flats, at an angle to x; it closes on itself through the sides of the box.  flat: height that is cut
    off / radius.  Touching reaches as far as the surfaces stand 0.05 cells apart, so the known ball is cut 0.025 cells farther in."""
    at, u = r * (1 - flat), np.array([math.cos(turn), math.sin(turn), 0.0])
    many = 2 if turn == 0 else max(3, math.ceil(2.3 * r / (2 * at * u[0] * u[1])))
    sides, high = (4 * at, 2.4 * r) if turn == 0 else (many * 2 * at * u[0], many * 2 * at * u[1]), 2.5 * r
    start = np.array([place[0], place[1], 1.25 * r + place[2]])
    shapes = [ball(start + k * 2 * at * u, r, ((u, at + 0.05 * cell), (-u, at + 0.05 * cell)), many_points) for k in range(many)]
    p, body = np.vstack(shapes), np.repeat(np.arange(many), many_points)
    p[:, 0] %= sides[0]
    p[:, 1] %= sides[1]
    given = dict(points_um=p, body=body, is_am=np.zeros(many, bool), made=np.vstack([A.directions(many_points)] * many), radius_um=np.full(many, r), sides_um=sides, cell_um=cell, floor_um=0.0, lid_um=high)
    return given, between_flats(r, at - 0.025 * cell) * 2 * at * u[0] / (sides[1] * high)


def slab(low, high):
    """Four grains that fill the box of 2 x 2 um between two heights."""
    d = -REST / 2
    return [brick((x - d, y - d, low), (x + 1 + d, y + 1 + d, high), many=8000) for x in (0, 1) for y in (0, 1)]


class Plain(unittest.TestCase):
    def test_a_full_box_lets_everything_through(self):
        got = one(bed(slab(-0.01, 1.51), ["SE"] * 4, (2.0, 2.0), 1.5, axes="xyz"))
        for axis in "xyz":                                                                       # the corners of the bricks are a little rounded
            self.assertAlmostEqual(got[f"f_{axis}"], 1.0, delta=0.01)
        self.assertAlmostEqual(got["f_z_inner"], 1.0, delta=0.01)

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
        self.assertLess(a["unknowns_z"], 1.35 * 0.75 * 1.5 * 1.5 / 0.0625 ** 3)                       # those of the column, with the voxels that it only grazes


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
        self.assertEqual(got["carriers"]["SE"]["connected"], 0.0)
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
        self.assertAlmostEqual(one(got)["f_z_inside"], 1.0, delta=0.02)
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
    def test_pressed_balls_at_any_place_in_any_direction(self):
        """Contacts 3.6, 6.5 and 8.8 voxels wide.  The reader of 31 December 2026 was 3 to 7 % too low here."""
        rng, off = np.random.default_rng(5), {}
        for flat in (0.02, 0.08, 0.16):
            off[flat] = []
            for turn in (0.0, 0.35, 0.6, 0.785, 1.1):
                given, want = chain(0.5, flat, turn, rng.uniform(0, 0.0625, 3))
                off[flat].append(one(T.read(**given, axes="x", carriers=("SE",)))["f_x"] / want - 1)
            self.assertLess(abs(np.mean(off[flat])), 0.015, off)
            self.assertLess(max(abs(q) for q in off[flat]), 0.06 if flat == 0.02 else 0.025, off)

    def test_the_edge_counts(self):
        """Without the field at the edge the narrow contacts let too little through."""
        was, T.beside_an_edge = T.beside_an_edge, lambda out, up: 0.0 * out
        try:
            off = [one(T.read(**given, axes="x", carriers=("SE",)))["f_x"] / want - 1 for given, want in (chain(0.5, 0.04, turn, (0.01, 0.02, 0.03)) for turn in (0.35, 0.6, 1.1))]
        finally:
            T.beside_an_edge = was
        self.assertLess(np.mean(off), -0.025)

    def test_two_flattened_balls_between_floor_and_lid(self):
        """Against the same ball solved ring by ring; and finer voxels come nearer."""
        r, at = 0.5, 0.42
        want = 0.5 * between_flats(r, at - 0.0375 * CELL)                                       # two in a row; touching reaches farther (chain), at a plate by the whole 0.05 cells
        stack = [ball((0.8, 0.8, at), r, (((0, 0, 1), at - REST / 2), ((0, 0, -1), at + 0.002))), ball((0.8, 0.8, 3 * at), r, (((0, 0, 1), at + 0.002), ((0, 0, -1), at - REST / 2)))]
        off = [one(bed(stack, ["SE", "SE"], (1.6, 1.6), 4 * at, voxel=v))["f_z"] * 1.6 ** 2 / (4 * at) / want - 1 for v in (0.5, 0.25)]
        self.assertLess(abs(off[0]), 0.02)
        self.assertLess(abs(off[1]), 0.02)

    def test_the_same_balls_lying_along_x_across_the_side_of_the_box(self):
        r, at = 0.5, 0.42
        want = 0.5 * between_flats(r, at - 0.025 * CELL)
        cuts = (((1, 0, 0), at - REST / 2), ((-1, 0, 0), at - REST / 2))
        for along, sides in ((0, (4 * at, 1.6)), (1, (1.6, 4 * at))):
            turned = tuple((np.roll(np.array(axis), along), d) for axis, d in cuts)
            places = [np.array([0.1 + k * 2 * at, 0.8, 0.7]) for k in (0, 1)]
            if along:
                places = [q[[1, 0, 2]] for q in places]
            got = one(bed([ball(q, r, turned) for q in places], ["SE", "SE"], sides, 1.4, axes="xy"))
            self.assertAlmostEqual(got[f"f_{'xy'[along]}"] * 1.6 * 1.4 / (4 * at) / want, 1.0, delta=0.025)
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
                self.assertAlmostEqual(one(r, k=k)[f"f_{axis}"] * (2.0 + 2 * more) / 2.0, 1.0, delta=0.025)          # two boundaries on the way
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


def line(many, layers, w=1.0):
    """The net of a wire that goes up, across, down, across and up again (many layers down of the way), every joint alike: s of System, what it resists between floor and lid."""
    up = list(range(layers // 2 + many // 2))
    down = [up[-1] - q for q in range(many)]
    again = list(range(down[-1], layers))
    layer = np.array(up + down + again)
    s, n = T.System(), len(layer)
    s.grid = T.Grid((1.0, 1.0), 0.0, float(layers), 1.0)
    s.i, s.j, s.w, s.axis = np.arange(n - 1), np.arange(1, n), np.full(n - 1, w), np.where(np.diff(layer) == 0, 0, 2)
    s.grain, s.layer, s.full = np.zeros(n, int), layer, np.ones(n)
    s.floor, s.lid = np.where(np.arange(n) == 0, 2.0 * w, 0.0), np.where(np.arange(n) == n - 1, 2.0 * w, 0.0)
    return s, n / w


class Solving(unittest.TestCase):
    def test_a_search_that_was_cut_off_gives_no_answer(self):
        """A wire that goes up, down and up again: after a few steps as much flows in as out and as is burnt, and yet nothing gets through the middle (M3R-103)."""
        s, resists = line(12, 40)
        self.assertAlmostEqual(T.through(s, 40)["f"], 40 / resists, delta=1e-6)
        was = T.MOST
        try:
            for T.MOST in (3, 10, 25):
                with self.assertRaisesRegex(RuntimeError, "NOT_READ"):
                    T.through(s, 40)
        finally:
            T.MOST = was

    def test_a_piece_that_nothing_holds(self):
        """A box with one empty layer across x, sides of the voxels that are no round numbers: no flow along x, 7 of 8 along y (M3R-205)."""
        n, h = (8, 40, 60), (0.0625, 0.0626003132412, 0.0625)
        at = np.stack(np.meshgrid(*[np.arange(q) for q in n], indexing="ij"), -1).reshape(-1, 3)
        number, edges = np.where(at[:, 0] < 7, np.arange(len(at)), -1).reshape(n), []
        for axis in range(3):
            i, j = (number, np.roll(number, -1, axis)) if axis < 2 else (number[:, :, :-1], number[:, :, 1:])
            m = (i >= 0) & (j >= 0)
            edges.append((i[m], j[m], np.full(int(m.sum()), h[(axis + 1) % 3] * h[(axis + 2) % 3] / h[axis]), np.full(int(m.sum()), axis)))
        s = T.System()
        s.grid = T.Grid((n[0] * h[0], n[1] * h[1]), 0.0, n[2] * h[2], 0.0625)
        s.grid.n, s.grid.h, s.grid.face = n, np.array(h), np.array([h[1] * h[2], h[0] * h[2], h[0] * h[1]])
        s.i, s.j, s.w, s.axis = (np.concatenate(q) for q in zip(*edges))
        s.grain, s.layer, s.full, s.floor, s.lid = (at[:, 1] >= 20).astype(int), at[:, 2], np.ones(len(at)), np.zeros(len(at)), np.zeros(len(at))
        s = s.only(at[:, 0] < 7)
        for f, axis in ((0.0, 0), (7 / 8, 1)):
            got = T.along(axis, s)
            self.assertAlmostEqual(got["f"], f, delta=1e-6)
            self.assertLess(got["steps"], 400)

    def test_an_axis_without_an_answer_does_not_cost_the_others_theirs(self):
        was = T.along
        def fails(axis, s):
            raise RuntimeError("NOT_READ: for a reason")
        try:
            T.along = fails
            q = bed([brick((0.5, 0.5, -0.002), (1.5, 1.5, 1.502), many=20000)], ["SE"], (2.0, 2.0), 1.5, axes="xz")
        finally:
            T.along = was
        self.assertIsNone(one(q)["f_x"])
        self.assertIsNone(one(q)["tortuosity_x"])
        self.assertEqual(one(q)["not_read"], {"x": "NOT_READ: for a reason"})
        self.assertAlmostEqual(one(q)["f_z"], 0.25, delta=0.004)


class Pieces(unittest.TestCase):
    """The small sums that the voxels are made of, against counting."""

    def test_planes_in_squares_and_voxels(self):
        rng, h = np.random.default_rng(0), np.array([0.9, 1.1, 1.0])
        normal = rng.normal(size=(60, 3))
        normal[:4] = [[0, 0, 1], [1, 0, 0], [1, 1, 0], [0, -1, 1]]
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        e = rng.uniform(-0.7, 0.7, 60)
        dots = (np.arange(60) + 0.5) / 60 - 0.5
        x, y, z = (q.ravel() for q in np.meshgrid(dots * h[0], dots * h[1], dots * h[2], indexing="ij"))
        part, area = T.in_a_voxel(e, normal, h)
        for k in range(60):
            far = e[k] + normal[k, 0] * x + normal[k, 1] * y + normal[k, 2] * z
            self.assertAlmostEqual(part[k], (far < 0).mean(), delta=0.012)
            self.assertAlmostEqual(area[k], (np.abs(far) < 0.03).mean() * h.prod() / 0.06, delta=0.13 if k < 4 else 0.06)          # along the rows of dots their number jumps
            flat = x[z == z[0]], y[z == z[0]]
            self.assertAlmostEqual(T.part_of_square(e[k], normal[k, :2], h[:2]), (e[k] + normal[k, 0] * flat[0] + normal[k, 1] * flat[1] < 0).mean(), delta=0.02)
        self.assertAlmostEqual(T.part_of_square(1e-17, np.zeros(2), h[:2]), 0.5, delta=1e-6)          # a plane just between two layers belongs to both by halves
        self.assertAlmostEqual(T.in_a_voxel(0.5 + 1e-17, np.array([0.0, 0.0, 1.0]), h)[1] / (h[0] * h[1]), 0.5, delta=2e-3)

    def test_the_field_at_the_edge(self):
        """What flows through the touching part of a voxel / difference of the two potentials in its middle, for sqrt(r) sin(angle / 2) above and the same with the other sign below."""
        for out, up in ((0.1, 0.0), (0.3, 0.0), (0.2, 0.25), (0.45, 0.5), (0.05, 0.5)):
            x = (np.arange(200000) + 0.5) / 200000 * (0.5 - out)                                 # from the edge on
            flow = (0.5 / np.sqrt(x)).mean() * (0.5 - out)
            r, angle = math.hypot(out, up), math.atan2(up, -out)
            self.assertAlmostEqual(T.beside_an_edge(out, up) / (flow / (2 * math.sqrt(r) * math.sin(angle / 2))), 1.0, delta=3e-3)

    def test_two_that_only_come_near_each_other_do_not_touch(self):
        """Balls whose surfaces pass each other at 0.07 cells, though the slope of the gap says that it closes half a voxel farther on."""
        r, gap = 0.5, 0.07 * CELL
        q = bed([ball((0.8, 0.8, r), r), ball((0.8, 0.8, 3 * r + gap), r)], ["SE", "SE"], (1.6, 1.6), 4 * r + gap)
        self.assertEqual(one(q)["f_z"], 0.0)

    def test_grains_that_meet_in_the_middle_of_a_layer(self):
        """Two prisms, face to face, on, between and beside the middles of the voxels, a little in each other or a little apart (M3R-102)."""
        d = CELL
        for z in (5.25, 5.375, 5.5):
            for gap in (-0.04, 0.0, 0.02, 0.049):
                q = bed([brick((1.5 * d, 1.5 * d, -0.05 * d), (6.5 * d, 6.5 * d, (z - gap / 2) * d), 12000), brick((1.5 * d, 1.5 * d, (z + gap / 2) * d), (6.5 * d, 6.5 * d, 10.55 * d), 12000)], ["SE", "SE"], (8 * d, 8 * d), 10.5 * d)
                self.assertAlmostEqual(one(q)["f_z"] / (25 / 64), 1.0, delta=0.01)
                self.assertAlmostEqual(one(q)["f_z_inside"] / (25 / 64), 1.0, delta=0.01)

    def test_what_lies_beyond_the_cuts_does_not_count_inside(self):
        """The same grain with another one on it, or none: between the cuts nothing changes (M3R-301)."""
        a = one(bed([brick((0.25, 0.25, -0.002), (1.25, 1.25, 1.502), 12000)], ["SE"], (2.0, 2.0), 1.5))["f_z_inside"]
        b = one(bed([brick((0.25, 0.25, -0.002), (1.25, 1.25, 1.252), 12000), brick((0.25, 0.25, 1.252), (0.75, 1.25, 1.502), 12000)], ["SE", "SE"], (2.0, 2.0), 1.5))["f_z_inside"]
        self.assertAlmostEqual(a / b, 1.0, delta=1e-3)


FAULTS = {
    "grains that touch are not one": ("number, join = pieces(a, b, n), [(c, d, through_)]", "number, join = np.arange(n), [(c, d, through_)]"),
    "whatever shares a voxel is one": ("touch = gap <= np.where(both, touch_um, 0.0)", "touch = gap <= np.where(both, 1e9, 0.0)"),
    "touching only where they lie in each other": ("touch = gap <= np.where(both, touch_um, 0.0)", "touch = gap <= np.where(both, -touch_um, 0.0)"),
    "no field at the edge": ("beyond, np.abs(middle) / side)", "beyond, np.abs(middle) / side) * 0.0"),
    "the edge lets through what a whole face does": ("return np.sqrt(np.maximum(0.5 - out, 0.0)) / (2.0 * np.sqrt(r) * np.sqrt(np.maximum(0.5 * (1.0 + out / r), 1e-12)))", "return 1.0 + 0.0 * r"),
    "the edge as far away as the slope says": ("        middle = 0.5 * (low + high)\n        closed", "        middle = low + 0.0 * high\n        closed"),
    "surfaces that pass each other are joined by the slope of the gap": ("k = k[gap(p + most * way, k) <= touch_um]", "k = k + 0"),
    "grains keep what both claim": ("e[a], plane[a], shared[a] = middle,", "e[a], plane[a], shared[a] = d[a],"),
    "a face counts whole": ("part[cut] = part_of_square(", "part[cut] = 1.0 + 0.0 * part_of_square("),
    "the plane seen by one voxel only": ("(low + high) / by, normal", "(2.0 * low) / by, normal"),
    "half a voxel too far": ("s * 0.5 * h[axis] * plane[q, axis]", "s * 1.0 * h[axis] * plane[q, axis]"),
    "planes have no tilt at all": ("TILT = 1e-3 ", "TILT = 1e-300 "),
    "the boundary has no area of its own": ("(a, b, area / boundary_um)", "(a, b, 0.0 * area + 0.5 * h[0] * h[1] / boundary_um)"),
    "a boundary that three claim counts for all": ("self.meet = i, j, area[i] * between_two(i, j, voxel, d, out)", "self.meet = i, j, area[i]"),
    "voxels without a way stay": ("return through(s.only(way), layers) if way.any()", "return through(s, layers) if way.any()"),
    "the plates are not where the fall begins": ("[1.0] + [v for _, v in there] + [0.0]", "[there[0][1]] + [v for _, v in there] + [there[-1][1]]"),
    "the cuts lie at floor and lid": ("low, high = (int(round(q * layers)) for q in BAND)", "low, high = 0, layers"),
    "the bed between the cuts keeps its whole height": ('across(s.between(low, high), high - low)["f"]', 'across(s.between(low, high), layers)["f"]'),
    "a whole voxel before the cuts": ("np.bincount(self.j[down], 2.0 * self.w[down], n), np.bincount(self.i[up], 2.0 * self.w[up], n)", "np.bincount(self.j[down], self.w[down], n), np.bincount(self.i[up], self.w[up], n)"),
    "layers counted along another side": ("self.grain, self.layer = grain, voxel % grid.n[2]", "self.grain, self.layer = grain, voxel % grid.n[1]"),
    "a whole voxel before the plates": ("self.grid.face[2] / (0.5 * h[2])", "self.grid.face[2] / h[2]"),
    "the plates touch whatever lies in the layer": ("let = (off <= touch_um).astype(float)", "let = np.ones(len(off))"),
    "the lid is asked where the floor is": ("self.grid.from_um[2] + wall * self.grid.size[2]", "self.grid.from_um[2]"),
    "the box repeats in height": ("            if axis == 2:\n                hit &= ~last\n", ""),
    "the box does not repeat in x and y": ("            if axis == 2:\n                hit &= ~last\n", "            hit &= ~last\n"),
    "electrons and ions change places": ('carrier = is_am == (kind == "AM")', 'carrier = is_am != (kind == "AM")'),
    "square root of the tortuosity": ('part / a[f"f_{k}"] if', 'math.sqrt(part / a[f"f_{k}"]) if'),
    "the part counted in the whole solid": ("part = float(volume[carrier].sum() / box)", "part = float(volume.sum() / box)"),
    "the inner fall over the whole height": ("(BAND[1] - BAND[0]) / fall", "1.0 / fall"),
    "contact network with half a contact": ("2.0 * math.sqrt(p[\"area_um2\"] / math.pi)", "1.0 * math.sqrt(p[\"area_um2\"] / math.pi)"),
    "plates in the network like contacts": ("4.0 * math.sqrt(q[f\"touches_{w}_um2\"] / math.pi)", "2.0 * math.sqrt(q[f\"touches_{w}_um2\"] / math.pi)"),
    "grains across the side of the box are lost": ("(at[:, 0] % grid.n[0], at[:, 1] % grid.n[1], at[:, 2])", "(np.clip(at[:, 0], 0, grid.n[0] - 1), np.clip(at[:, 1], 0, grid.n[1] - 1), at[:, 2])"),
    "what a search leaves over is not looked at": ("if not left <= 10.0 * residual:", "if False:"),
    "the small system adds up rounding": ("own, k = np.bincount(a, g, m) + np.bincount(b, g, m) + hold, np.arange(m)", "own, k = np.bincount(self.of, self.a @ np.ones(n), m) + np.bincount(a, g, m) + np.bincount(b, g, m), np.arange(m)"),
    "the first search is good enough": ("RESIDUAL, FLOW, MOST = 1e-8, 1e-4, 20_000", "RESIDUAL, FLOW, MOST = 1e-2, 1.0, 20_000"),
    "the mean fall is not counted along x": ("fall = psi[s.i] - psi[s.j] + drop", "fall = psi[s.i] - psi[s.j]"),
    "the floor lies at zero": ("np.array([0.0, 0.0, floor_um])", "np.array([0.0, 0.0, 0.0])"),
    "an axis without an answer stops the reading": ("                    except RuntimeError as why:\n                        got = dict(", "                    except KeyError as why:\n                        got = dict("),
}


def red(name):
    was, now = FAULTS.get(name, ("", ""))
    source = (HERE / "suyoung_3d_transport.py").read_text(encoding="utf-8")
    assert not was or source.count(was) >= 1, name
    with tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR")) as d:
        (Path(d) / "suyoung_3d_transport.py").write_text(source.replace(was, now) if was else source, encoding="utf-8")
        for f in ("suyoung_3d_contact_area.py", "test_suyoung_3d_transport.py"):
            (Path(d) / f).write_bytes((HERE / f).read_bytes())
        r = subprocess.run([sys.executable, "-B", str(Path(d) / "test_suyoung_3d_transport.py"), "--selftest", "-f"], capture_output=True, text=True, env=dict(os.environ, OPENBLAS_NUM_THREADS="1"))
    return r.returncode != 0


def mutants(at_once=3):
    names, left = ["(no fault)"] + list(FAULTS), []
    with ThreadPoolExecutor(at_once) as pool:
        for name, seen in zip(names, pool.map(red, names)):
            print(f"{'red  ' if seen else 'GREEN'} {name}", flush=True)
            if seen == (name == "(no fault)"):
                left.append(name)
    print("every fault turned a test red" if not left else f"NOT SEEN: {left}")
    return 1 if left else 0


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        sys.exit(mutants())
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
