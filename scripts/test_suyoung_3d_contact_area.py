"""Shapes whose contacts are known: does the reader of contact area, coverage and direction say what they are?

    python3 -B scripts/test_suyoung_3d_contact_area.py --selftest       # NumPy + SciPy, seconds
    python3 -B scripts/test_suyoung_3d_contact_area.py --mutants        # break the reader on purpose: every fault must turn a test red
"""
from concurrent.futures import ThreadPoolExecutor
import math
import os
import subprocess
import sys
import tempfile
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import suyoung_3d_contact_area as A

SIDES = (20.0, 20.0)
CELL = 0.125                                                 # um, 8 cells per um
SE, AM = 0.5, 3.0                                            # radii


def dots(n):
    """The directions in which the engine puts its surface points."""
    i = np.arange(n) + 0.5
    polar, turn = np.arccos(1 - 2 * i / n), math.pi * (1 + math.sqrt(5)) * i
    return np.column_stack([np.cos(turn) * np.sin(polar), np.sin(turn) * np.sin(polar), np.cos(polar)])


SPACING = 0.35                                               # cells between the points; the engine has 0.7.  Finer here: these shapes have sharp rims, there they are round


def many(r):
    return int(math.ceil(4 * math.pi * r * r / (SPACING * CELL) ** 2))


def ball(centre, r):
    return np.asarray(centre, float) + r * dots(many(r))


def cut(centre, r, axis, at):
    """A ball whose cap beyond the plane axis.(p - centre) = at is pushed back onto that plane: a flat disc of the radius sqrt(r^2 - at^2)."""
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    p = r * dots(many(r))
    over = np.maximum(p @ axis - at, 0.0)
    return np.asarray(centre, float) + p - over[:, None] * axis


def grains(shapes, kinds, sides=SIDES, wrap=True):
    """Input of the reader: places as the engine keeps them (folded into the box), grain of every point, kind of every grain, directions as made."""
    p, body = np.vstack(shapes), np.repeat(np.arange(len(shapes)), [len(s) for s in shapes])
    if wrap:
        p[:, 0] %= sides[0]
        p[:, 1] %= sides[1]
    return dict(points_um=p, body=body, is_am=np.array([k == "AM" for k in kinds]), made=np.vstack([dots(len(s)) for s in shapes]),
                radius_um=np.array([AM if k == "AM" else SE for k in kinds]), sides_um=sides, cell_um=CELL)


REST = -0.1 * CELL                                           # pressed surfaces come to rest a tenth of a cell inside each other


def disc(at, gap=REST, r=SE, other=None):
    """um2 of the contact of two balls cut at the distance at from their middles, the flat faces gap apart (< 0: inside each other): beside the discs the surfaces part, and
    count until they are TOUCH cells apart.  other: against a flat face."""
    both = 0.5 if other is None else 1.0
    h = at - both * (A.TOUCH * CELL * r / at - gap)
    return math.pi * (r ** 2 - h ** 2)


def turned(p, about, spin):
    return (p - about) @ spin.T + about


def some_turn(seed):
    q, r = np.linalg.qr(np.random.default_rng(seed).normal(size=(3, 3)))
    q *= np.sign(np.diag(r))
    return q if np.linalg.det(q) > 0 else -q


def pressed_pair(at=0.4, gap=REST, axis=(0, 0, 1), middle=(10.0, 10.0, 5.0), r=SE):
    axis = np.asarray(axis, float) / np.linalg.norm(axis)
    middle = np.asarray(middle, float)
    return [cut(middle - (at + gap / 2) * axis, r, axis, at), cut(middle + (at + gap / 2) * axis, r, -axis, at)]


class Area(unittest.TestCase):
    def test_a_ball_as_made_has_the_area_of_a_ball(self):
        got = A.read(**grains([ball((10, 10, 5), SE), ball((4, 4, 5), AM)], ["SE", "AM"]))
        self.assertAlmostEqual(got["surface_um2"]["SE"], 4 * math.pi * SE ** 2, delta=1e-6)
        self.assertAlmostEqual(got["surface_um2"]["AM"], 4 * math.pi * AM ** 2, delta=1e-4)
        self.assertEqual(got["pairs"], [])

    def test_two_flattened_balls_touch_over_their_disc(self):
        for at in (0.45, 0.4, 0.3):
            with self.subTest(at=at):
                got = A.read(**grains(pressed_pair(at), ["SE", "SE"]))
                self.assertEqual(len(got["pairs"]), 1)
                self.assertAlmostEqual(got["pairs"][0]["area_um2"] / disc(at), 1.0, delta=0.08)
                self.assertAlmostEqual(got["area_um2"]["SE-SE"], got["pairs"][0]["area_um2"], delta=1e-9)

    def test_the_edge_of_a_contact_runs_through_the_triangles(self):
        """A flattened AM ball on a flattened SE ball, points as far apart as in the engine, flat for 4.8 cells: the reader against the same triangles with 400 places asked in each (M3R-101)."""
        global SPACING
        was, SPACING = SPACING, 0.7
        try:
            flat, big = 2.4 * CELL, 12 * CELL
            up, down = math.sqrt(big ** 2 - flat ** 2), math.sqrt(SE ** 2 - flat ** 2)
            given = grains([cut((10, 10, 5 - up), big, (0, 0, 1), up), cut((10, 10, 5 + down), SE, (0, 0, -1), down)], ["AM", "SE"])
        finally:
            SPACING = was
        given["radius_um"] = np.array([big, SE])
        got, skins = A.read(**given), A.surfaces(given["points_um"], given["body"], given["made"], SIDES, CELL)[0]
        k = 20
        i, j = (q.ravel() for q in np.meshgrid(np.arange(k), np.arange(k), indexing="ij"))
        share = np.concatenate([np.column_stack([i + 1 / 3, j + 1 / 3])[i + j < k], np.column_stack([i + 2 / 3, j + 2 / 3])[i + j < k - 1]]) / k
        share = np.column_stack([1 - share.sum(1), share])
        counted = []
        for mine, other in (skins, skins[::-1]):
            near = np.flatnonzero((mine.place[mine.mesh.tri][:, :, 2].min(1) < 5 + CELL) & (mine.place[mine.mesh.tri][:, :, 2].max(1) > 5 - CELL))
            far = other.distance(np.einsum("pc,tcx->tpx", share, mine.place[mine.mesh.tri[near]]).reshape(-1, 3), np.inf).reshape(len(near), -1)
            counted.append(float(((far <= A.TOUCH * CELL).mean(1) * mine.area[near]).sum()))
        for side, want in zip(("area_a_um2", "area_b_um2"), counted):
            self.assertAlmostEqual(got["pairs"][0][side] / want, 1.0, delta=0.02)
        was, A.CUT = A.CUT, 1
        try:
            self.assertLess(A.read(**given)["pairs"][0]["area_a_um2"] / counted[0], 0.93)          # what the reader said before
        finally:
            A.CUT = was

    def test_a_disc_on_two_grains_at_once(self):
        """A flattened ball that lies on two blocks side by side, points as far apart as in the engine: each block has the part of the disc that lies on it, triangles across the line in parts."""
        global SPACING
        off, was, SPACING = [], SPACING, 0.7
        try:
            for shift in (0.35, 0.9, 1.3, 1.7):
                flat, line = 2.8 * CELL, 10 + shift * CELL
                down, half = math.sqrt(SE ** 2 - flat ** 2), 0.55
                turn = dots(2500)
                blocks = [np.array([line + side * half, 10, 5 - half]) + turn * (half / np.abs(turn).max(1))[:, None] for side in (-1, 1)]
                given = grains([cut((10, 10, 5 + down - 0.1 * CELL), SE, (0, 0, -1), down), *blocks], ["SE"] * 3)
                given["radius_um"] = np.array([SE, *(half * (6 / math.pi) ** (1 / 3),) * 2])
                got, (ball_, *other) = A.read(**given), A.surfaces(given["points_um"], given["body"], given["made"], SIDES, CELL)[0]
                k = 24
                i, j = (q.ravel() for q in np.meshgrid(np.arange(k), np.arange(k), indexing="ij"))
                share = np.concatenate([np.column_stack([i + 1 / 3, j + 1 / 3])[i + j < k], np.column_stack([i + 2 / 3, j + 2 / 3])[i + j < k - 1]]) / k
                share = np.column_stack([1 - share.sum(1), share])
                near = np.flatnonzero(ball_.place[ball_.mesh.tri][:, :, 2].min(1) < 5 + CELL)
                p = np.einsum("pc,tcx->tpx", share, ball_.place[ball_.mesh.tri[near]]).reshape(-1, 3)
                far = np.array([q.distance(q.centre + A.folded(p - q.centre, SIDES), np.inf) for q in other]).reshape(2, len(near), -1)
                for b in (0, 1):
                    want = float((((far[b] <= A.TOUCH * CELL) & (far[b] < far[1 - b])).mean(1) * ball_.area[near]).sum())
                    off.append(next(q["area_a_um2"] for q in got["pairs"] if (q["a"], q["b"]) == (0, b + 1)) / want - 1)
        finally:
            SPACING = was
        self.assertLess(np.mean(np.abs(off)), 0.012, off)

    def test_no_contact_across_a_gap_of_one_cell(self):
        got = A.read(**grains(pressed_pair(0.4, gap=CELL), ["SE", "SE"]))
        self.assertEqual(got["pairs"], [])

    def test_points_as_far_apart_as_in_the_engine(self):
        """At a sharp rim the triangles lose a third of the spacing all around: with the points of the engine 7 to 14 % of these discs."""
        global SPACING
        fine = [A.read(**grains(pressed_pair(at), ["SE", "SE"]))["area_um2"]["SE-SE"] / disc(at) for at in (0.45, 0.4, 0.3)]
        SPACING, was = 0.7, SPACING
        try:
            wide = [A.read(**grains(pressed_pair(at), ["SE", "SE"]))["area_um2"]["SE-SE"] / disc(at) for at in (0.45, 0.4, 0.3)]
        finally:
            SPACING = was
        for f, w in zip(fine, wide):
            self.assertLess(abs(f - 1), abs(w - 1))
            self.assertAlmostEqual(w, 1.0, delta=0.16)

    def test_the_limit_is_where_it_is_said_to_be(self):
        """Flat faces a little nearer than TOUCH count, a little farther ones do not; what the surfaces share does not matter."""
        for cells, there in ((A.TOUCH - 0.03, True), (A.TOUCH + 0.03, False), (-0.3, True), (-0.5, True)):
            got = A.read(**grains(pressed_pair(0.35, gap=cells * CELL), ["SE", "SE"]))["area_um2"]["SE-SE"]
            with self.subTest(cells=cells):
                self.assertAlmostEqual(got / disc(0.35, cells * CELL), 1.0, delta=0.09) if there else self.assertLess(got, 0.02 * disc(0.35))
        self.assertEqual(len(A.read(**grains(pressed_pair(0.35, gap=-0.9 * CELL), ["SE", "SE"]))["pairs"]), 1)

    def test_other_limits_on_request(self):
        got = A.read(**grains(pressed_pair(0.35, gap=0.5 * CELL), ["SE", "SE"]), also=(0.25, 0.75))
        self.assertEqual(got["area_um2"]["SE-SE"], 0.0)
        self.assertEqual(got["area_at_um2"]["0.25"]["SE-SE"], 0.0)
        self.assertGreater(got["area_at_um2"]["0.75"]["SE-SE"], math.pi * (SE ** 2 - 0.35 ** 2))

    def test_the_part_of_a_triangle(self):
        """Against counting: a distance that runs straight between the corners."""
        r = np.random.default_rng(3)
        u = r.random((40000, 2))
        u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u)
        weight = np.column_stack([1 - u.sum(1), u])
        for d in list(r.uniform(-1, 1, (60, 3))) + [np.array(q, float) for q in ((-1, -1, -1), (1, 1, 1), (0, 0, 0), (0, 1, 1), (-1, 0, 1), (-1, 0, 0), (0, 0, 1))]:
            self.assertAlmostEqual(float(A.part_below(d[None])[0]), 1.0 if (d == 0).all() else float(((weight @ d) <= 0).mean()), delta=0.012)

    def test_the_two_sides_of_a_contact(self):
        """A small ball in a large flat: both sides see the same disc."""
        at = 0.35
        big, small = cut((10, 10, 5), AM, (0, 0, 1), 2.9), cut((10, 10, 5 + 2.9 + at + REST), SE, (0, 0, -1), at)
        got = A.read(**grains([big, small], ["AM", "SE"]))["pairs"][0]
        for side in ("area_a_um2", "area_b_um2"):
            self.assertAlmostEqual(got[side] / disc(at, other="flat"), 1.0, delta=0.06)
        self.assertGreater(abs(got["area_a_um2"] - got["area_b_um2"]), 1e-6)
        self.assertAlmostEqual(got["area_um2"], (got["area_a_um2"] + got["area_b_um2"]) / 2, places=12)
        whole = A.read(**grains([big, small], ["AM", "SE"]), also=(A.TOUCH,))
        self.assertAlmostEqual(whole["area_um2"]["AM-SE"], got["area_um2"], places=12)
        self.assertAlmostEqual(whole["area_at_um2"][f"{A.TOUCH:g}"]["AM-SE"], got["area_um2"], places=12)

    def test_what_lies_deep_in_another_grain_touches_it(self):
        """Found on 2026-12-30 with whole balls pushed into each other as a trial bed: the same shapes had 16.6 % coverage with coarse cells and 11.6 % with fine ones, because points deeper than REACH in
        another grain found no surface near them and passed for free ones.  Whole balls: what lies inside is a cap, 2 pi r h, however fine the cells are."""
        for apart, across, cell in ((0.85, 0.0, CELL), (0.4, 0.0, CELL), (0.4, 9.8, CELL), (0.4, 0.0, 2 * CELL), (0.7, 0.0, CELL / 2)):       # 1.2, 3.2, 3.2, 1.6 and 4.8 cells deep
            q = grains([ball((10.0 + across, 10.0, 5.0), SE), ball((10.0 + across + apart, 10.0, 5.0), SE)], ["SE", "SE"])
            got = A.read(**dict(q, cell_um=cell), touch=0.0)
            self.assertAlmostEqual(got["area_um2"]["SE-SE"] / (2 * math.pi * SE * (SE - 0.5 * apart)), 1.0, delta=0.03, msg=(apart, across, cell))
            self.assertEqual((got["contacts"]["SE-SE"], got["deep_points"] > 0), (1, min(apart, 2 * SE - apart) > A.REACH * cell), (apart, across, cell))
        flat = cut((10, 10, 5.0), AM, (0, 0, 1), 1.5)                                              # a small ball over its flat face, 4 cells away: nearer to its middle than its rim is, yet beside it
        for q in (grains(pressed_pair(0.4), ["SE", "SE"]), grains([flat, ball((10, 10, 7.0 + SE), SE)], ["AM", "SE"])):
            self.assertEqual(A.read(**q)["deep_points"], 0)
        self.assertEqual((A.read(**q)["contacts"]["AM-SE"], A.read(**q)["coverage"]), (0, 0.0))

    def test_the_distance_against_every_triangle(self):
        """The reader looks at the triangles around the three nearest points only."""
        r = np.random.default_rng(5)
        p = cut((0, 0, 0), SE, (0.3, 0.2, 1), 0.3) * [1.15, 0.9, 1.0]
        skin = A.Skin(p, np.zeros(3), A.Mesh(dots(len(p))))
        ask = p[r.integers(0, len(p), 400)] + r.normal(0, 0.5 * CELL, (400, 3))
        corner = p[skin.mesh.tri]
        a, b, c = (corner[None, :, i] for i in range(3))
        v, w = A.nearest_in_triangle(ask[:, None], a, b, c)
        far = np.linalg.norm(ask[:, None] - (a + v[..., None] * (b - a) + w[..., None] * (c - a)), axis=2).min(1)
        got = skin.distance(ask, A.REACH * CELL)
        near = np.isfinite(got)
        self.assertGreater(near.sum(), 300)
        np.testing.assert_allclose(np.abs(got[near]), far[near], atol=1e-3 * CELL)
        self.assertGreater(far[~near].min() if (~near).any() else 1.0, (A.REACH - 0.5) * CELL)
        beside = (ask[near] ** 2).sum(1)
        self.assertTrue((got[near][beside < 0.2 ** 2] < 0).all())


class Turned(unittest.TestCase):
    def test_a_turned_pair_has_the_same_area_and_a_turned_normal(self):
        flat = A.read(**grains(pressed_pair(0.35), ["SE", "SE"]))
        for seed in range(4):
            spin = some_turn(seed)
            shapes = [turned(p, np.array([10.0, 10.0, 5.0]), spin) for p in pressed_pair(0.35)]
            got = A.read(**grains(shapes, ["SE", "SE"]))
            self.assertAlmostEqual(got["area_um2"]["SE-SE"] / flat["area_um2"]["SE-SE"], 1.0, delta=0.04)
            normal = spin @ np.array([0.0, 0.0, 1.0])
            np.testing.assert_allclose(got["normals"]["SE-SE"], np.outer(normal, normal), atol=0.03)
            np.testing.assert_allclose(got["centres"]["SE-SE"], np.outer(normal, normal), atol=0.03)

    def test_across_the_border_of_the_box(self):
        want = A.read(**grains(pressed_pair(0.35, axis=(1, 0, 0)), ["SE", "SE"]))
        for middle in ((0.0, 10.0, 5.0), (0.3, 19.9, 5.0), (20.0, 0.0, 5.0)):
            for axis in ((1, 0, 0), (0, 1, 0)):
                got = A.read(**grains(pressed_pair(0.35, axis=axis, middle=middle), ["SE", "SE"]))
                self.assertAlmostEqual(got["area_um2"]["SE-SE"] / want["area_um2"]["SE-SE"], 1.0, delta=0.04)
                np.testing.assert_allclose(got["centres"]["SE-SE"], np.outer(axis, axis), atol=0.03)

    def test_no_contact_through_the_floor_and_the_lid(self):
        """The box repeats in x and y only."""
        got = A.read(**grains([ball((10, 10, 0.5), SE), ball((10, 10, 19.5), SE)], ["SE", "SE"]))
        self.assertEqual(got["pairs"], [])

    def test_a_pair_that_meets_on_both_sides_of_a_narrow_box(self):
        """Two flattened balls fill a box of 1.6 um in x: they touch twice."""
        at, sides = 0.4, (1.6 + 2 * REST, 20.0)
        shapes = []
        for x in (0.4, 1.2 + REST):
            p = SE * dots(many(SE))
            p[:, 0] = np.clip(p[:, 0], -at, at)
            shapes.append(np.array([x, 10.0, 5.0]) + p)
        got = A.read(**grains(shapes, ["SE", "SE"], sides=sides))
        self.assertAlmostEqual(got["area_um2"]["SE-SE"] / (2 * disc(at)), 1.0, delta=0.05)
        self.assertEqual(got["contacts"]["SE-SE"], 2)


class Coverage(unittest.TestCase):
    def setup_grains(self):
        """AM grain with a flat AM neighbour below and one SE pressed flat on its top."""
        am_flat, se_flat = 2.8, 2.9
        at = 0.3
        axis = np.array([0.0, 0.0, 1.0])
        a = cut((10, 10, 6), AM, axis, se_flat)
        a = np.where((a[:, 2] < 6 - am_flat)[:, None], a * [1, 1, 0] + [0, 0, 6 - am_flat], a)
        b = cut((10, 10, 6 - 2 * am_flat - REST), AM, axis, am_flat)
        s = cut((10, 10, 6 + se_flat + at + REST), SE, -axis, at)
        return [a, b, s], disc(am_flat, r=AM), disc(at, other="flat")

    def test_covered_part_of_the_free_surface(self):
        shapes, shared, small = self.setup_grains()
        got = A.read(**grains(shapes, ["AM", "AM", "SE"]))
        self.assertAlmostEqual(got["area_um2"]["AM-AM"] / shared, 1.0, delta=0.03)
        self.assertAlmostEqual(got["area_um2"]["AM-SE"] / small, 1.0, delta=0.06)
        whole = [got["grains"][i]["surface_um2"] for i in (0, 1)]
        of_se, of_am = (sum(got["grains"][i][k] for i in (0, 1)) for k in ("touches_SE_um2", "touches_AM_um2"))
        self.assertAlmostEqual(got["coverage"], of_se / (sum(whole) - of_am), places=9)
        self.assertGreater(got["coverage"], of_se / sum(whole))
        self.assertAlmostEqual(got["grains"][1]["coverage"], 0.0, places=12)

    def test_the_part_at_a_wall_is_not_free(self):
        at = 2.8
        p = cut((10, 10, at + REST), AM, (0, 0, -1), at)
        got = A.read(**grains([p], ["AM"]), floor_um=0.0, lid_um=50.0)
        self.assertAlmostEqual(got["grains"][0]["touches_floor_um2"] / disc(at, r=AM, other="flat"), 1.0, delta=0.03)
        self.assertEqual(got["grains"][0]["touches_lid_um2"], 0.0)
        shapes = [p, cut((10, 10, at + REST + 2.9 + 0.35 + REST), SE, (0, 0, -1), 0.35)]
        shapes[0] = np.minimum(shapes[0], [99, 99, at + REST + 2.9])
        got = A.read(**grains(shapes, ["AM", "SE"]), floor_um=0.0, lid_um=50.0)
        q = got["grains"][0]
        self.assertGreater(q["touches_SE_um2"], 0.3)
        self.assertAlmostEqual(q["coverage"], q["touches_SE_um2"] / (q["surface_um2"] - q["touches_floor_um2"]), places=12)
        got = A.read(**grains([p + [0, 0, 1.0]], ["AM"]), floor_um=0.0, lid_um=1.0 + at + AM + 2 * REST)
        self.assertEqual(got["grains"][0]["touches_floor_um2"], 0.0)
        self.assertGreater(got["grains"][0]["touches_lid_um2"], 0.0)

    def test_nothing_of_a_kind_is_none_not_zero(self):
        got = A.read(**grains(pressed_pair(0.4), ["SE", "SE"]))
        self.assertIsNone(got["coverage"])
        self.assertIsNone(got["surface_um2"]["AM"])
        self.assertIsNone(got["normals"]["AM-SE"])
        self.assertEqual(got["contacts"]["AM-SE"], 0)


class Direction(unittest.TestCase):
    def cage(self, axes):
        """One ball flattened on both sides along every axis given, with a flattened neighbour there."""
        at, middle, shapes = 0.42, np.array([10.0, 10.0, 5.0]), []
        p = SE * dots(many(SE))
        for ax in axes:
            p[:, ax] = np.clip(p[:, ax], -at, at)
        shapes.append(middle + p)
        for ax in axes:
            for side in (-1, 1):
                e = np.zeros(3)
                e[ax] = side
                shapes.append(cut(middle + (2 * at + REST) * e, SE, -e, at))
        return shapes

    def test_neighbours_all_around_have_no_direction(self):
        shapes = self.cage((0, 1, 2))
        got = A.read(**grains(shapes, ["SE"] * len(shapes)))
        self.assertEqual(got["contacts"]["SE-SE"], 6)
        for k in ("normals", "centres"):
            np.testing.assert_allclose(got[k]["SE-SE"], np.eye(3) / 3, atol=0.02)

    def test_neighbours_in_the_plane(self):
        shapes = self.cage((0, 1))
        got = A.read(**grains(shapes, ["SE"] * len(shapes)))
        for k in ("normals", "centres"):
            np.testing.assert_allclose(got[k]["SE-SE"], np.diag([0.5, 0.5, 0.0]), atol=0.03)

    def test_the_normals_are_weighted_by_area(self):
        """A wide contact along z, a narrow one along x: the middles count them alike, the normals do not."""
        middle, wide, narrow = np.array([10.0, 10.0, 5.0]), 0.3, 0.47
        p = SE * dots(many(SE))
        p[:, 2], p[:, 0] = np.minimum(p[:, 2], wide), np.minimum(p[:, 0], narrow)
        shapes = [middle + p, cut(middle + [0, 0, 2 * wide + REST], SE, (0, 0, -1), wide), cut(middle + [2 * narrow + REST, 0, 0], SE, (-1, 0, 0), narrow)]
        got = A.read(**grains(shapes, ["SE"] * 3))
        np.testing.assert_allclose(got["centres"]["SE-SE"], np.diag([0.5, 0.0, 0.5]), atol=0.02)
        self.assertGreater(got["normals"]["SE-SE"][2][2], 0.75)

    def test_the_numbering_of_the_grains_does_not_matter(self):
        shapes = self.cage((0, 1, 2)) + [cut((10, 10, 5.0 + 3 * 0.42 + 2 * REST + 2.9), AM, (0, 0, -1), 2.9)]
        shapes[6] = np.minimum(shapes[6], [99, 99, 5.0 + 3 * 0.42 + REST])                   # the upper neighbour is flat where the large one sits on it
        kinds = ["SE"] * 7 + ["AM"]
        want = A.read(**grains(shapes, kinds))
        order = np.random.default_rng(1).permutation(len(shapes))
        got = A.read(**grains([shapes[i] for i in order], [kinds[i] for i in order]))
        for k in ("area_um2", "contacts"):
            for kind in want[k]:
                self.assertAlmostEqual(want[k][kind], got[k][kind], places=9)
        np.testing.assert_allclose(want["normals"]["SE-SE"], got["normals"]["SE-SE"], atol=1e-9)
        self.assertAlmostEqual(want["coverage"], got["coverage"], places=9)


class Engine(unittest.TestCase):
    def fake(self, shapes, kinds, sides=SIDES, lid=12.0, plates=()):
        """A bed as the engine keeps it (box units, floor 4 cells up), with thin plates as bodies without curvature."""
        um, body, places, curved = sides[0], [], [], []
        for i, p in enumerate(shapes):
            places.append(p)
            body.append(np.full(len(p), i))
            curved.append(um / (AM if kinds[i] == "AM" else SE) if i not in plates else 0.0)
        mx = np.vstack(places) / um + [0, 0, 4 * CELL / um]
        mx[:, 0] %= 1.0
        mx[:, 1] %= sides[1] / um
        bed = SimpleNamespace(lx_um=um, ly_um=sides[1], dx=CELL / um, z_floor=4 * CELL / um, mbody=np.concatenate(body), body_curvature=np.array(curved),
                              body_material=np.array([0 if k == "AM" else 1 for k in kinds]), materials=(SimpleNamespace(name="AM"), SimpleNamespace(name="SE")))
        return bed, mx, lid / um + bed.z_floor

    def test_a_bed_of_the_engine(self):
        shapes = pressed_pair(0.35, middle=(19.9, 10.0, 5.0), axis=(1, 0, 0)) + [ball((5, 5, 6), AM)]
        want = A.read(**grains(shapes, ["SE", "SE", "AM"]), floor_um=0.0, lid_um=12.0)
        got = A.of_engine(*self.fake(shapes, ["SE", "SE", "AM"]))
        self.assertAlmostEqual(got["area_um2"]["SE-SE"], want["area_um2"]["SE-SE"], places=9)
        self.assertEqual((got["floor_um"], round(got["lid_um"], 9), got["bodies"]), (0.0, 12.0, [0, 1, 2]))

    def test_thin_plates_are_walls(self):
        """Plates of 3 cells at floor and lid, a ball pressed flat on each side against them."""
        g, thick = np.stack(np.meshgrid(np.arange(0.1, 20, 0.5), np.arange(0.1, 20, 0.5), indexing="ij"), -1).reshape(-1, 2), 3 * CELL
        plate = lambda lo: np.vstack([np.column_stack([g, np.full(len(g), z)]) for z in (lo, lo + thick)])
        at, lid = 0.4, 2 * thick + 2 * 0.4 + 2 * REST
        p = SE * dots(many(SE))
        p[:, 2] = np.clip(p[:, 2], -at, at)
        got = A.of_engine(*self.fake([p + [10, 10, thick + at + REST], plate(0.0), plate(lid - thick)], ["SE", "AM", "AM"], lid=lid, plates=(1, 2)))
        self.assertEqual(got["bodies"], [0])
        self.assertAlmostEqual(got["floor_um"], thick, places=9)
        self.assertAlmostEqual(got["lid_um"], lid - thick, places=9)
        for side in ("touches_floor_um2", "touches_lid_um2"):
            self.assertAlmostEqual(got["grains"][0][side] / disc(at, other="flat"), 1.0, delta=0.08)
        self.assertIsNone(got["coverage"])

    def test_pressed_by_the_engine_against_finite_elements(self):
        """Two yielding balls pressed by the engine at 6, 8 and 12 cells per um (their surface points as they were) against the contact radius of finite elements."""
        folder = Path(os.environ.get("AREA_REPO", HERE.parent)) / "docs" / "data" / "suyoung_3d_contact_area_20261230"
        z = np.load(folder / "pressed_balls.npz")
        fe = np.array(json.loads((folder / "fe_flat.json").read_text())["rows"])
        ratio = []
        for cells in (6, 8, 12):
            body = z[f"body_{cells}"]
            for k in range(len(z[f"flat_{cells}"])):
                flat, w = float(z[f"flat_{cells}"][k]), float(z[f"box_{cells}"])
                got = A.read(z[f"points_{cells}"][k].astype(float), body, [False, False], np.vstack([dots(q) for q in np.bincount(body)]), [SE, SE], (w, w), 1.0 / cells, floor_um=0.0,
                             lid_um=float(z[f"lid_{cells}"][k]))
                ratio.append(got["area_um2"]["SE-SE"] / (math.pi * (SE * np.interp(flat, fe[:, 0], fe[:, 2])) ** 2))
        self.assertEqual(len(ratio), 12)
        self.assertGreater(min(ratio), 0.83)
        self.assertLess(max(ratio), 1.13)
        self.assertAlmostEqual(float(np.mean(ratio)), 1.0, delta=0.04)


class Stage4(unittest.TestCase):
    def folder(self, d):
        """A run folder of stage 4 with one state: an AM ball, two SE balls pressed together, one of them across the border of the box."""
        import suyoung_3d_stage4_areas as Q
        lx, cells, up = 20.0, 8, 4 * CELL / 20.0
        dots_of = lambda r: dots(max(12, int(math.ceil(4 * math.pi * r * r / (0.7 * CELL) ** 2 - 1e-6))))
        made = [np.array([5, 5, 9.0]) + AM * dots_of(AM), np.array([19.9, 10, 3]) + SE * dots_of(SE), np.array([0.6, 10, 3]) + SE * dots_of(SE)]
        now = [p.copy() for p in made]
        now[0][:, 2] -= 9.0 - 3.0                                                             # stands on the floor, the lid on its top
        now[1][:, 0], now[2][:, 0] = np.minimum(now[1][:, 0], 20.25), np.maximum(now[2][:, 0], 0.25)
        run = Path(d)
        for k in ("beds", "marks"):
            (run / "out" / k).mkdir(parents=True)
        box = lambda q: (lambda p: np.column_stack([p[:, 0] % 1.0, p[:, 1] % 1.0, p[:, 2] + up]))(np.vstack(q) / lx)
        np.save(run / "out" / "marks" / "s1_c8_0.5_0.npy", box(made))
        np.savez(run / "out" / "beds" / "s1_c8_x.part1.state_end_hold.npz", mx=0 * box(now), host=np.array([0.0]))
        np.savez(run / "out" / "beds" / "s1_c8_x.part2.state_end_hold.npz", mx=box(now), host=np.array([6.0 / lx + up, 7, 0, 0, 0]))
        plan = dict(box=dict(lx_um=lx, ly_um=lx, d_am_um=2 * AM, d_se_um=2 * SE), packs=dict(s1=dict(n_am=1, n_se=2)),
                    walk=dict(runs=[dict(run="s1_c8_x", pack="s1", cells=cells, shift=[0.5, 0]), dict(run="s1_c8", pack="s1", cells=cells, shift=[0, 0])]))
        (run / "plan.json").write_text(json.dumps(plan))
        was, Q.VOXEL_UM = Q.VOXEL_UM, 0.25                                                    # coarse: whether the flow is read, not how well
        self.addCleanup(setattr, Q, "VOXEL_UM", was)
        return Q, run, now, plan

    def test_the_states_of_stage_4(self):
        with tempfile.TemporaryDirectory() as d:
            Q, run, now, plan = self.folder(d)
            Q.main(run, run / "areas.json")
            got = json.loads((run / "areas.json").read_text())
            self.assertEqual(list(got), ["s1_c8_x"])
            q = got["s1_c8_x"]
            self.assertEqual((q["state"], q["contacts"]["SE-SE"], q["contacts"]["AM-SE"]), ("s1_c8_x.part2.state_end_hold.npz", 1, 0))
            p = np.vstack(now)
            p[:, :2] %= 20.0
            want = A.read(p, np.repeat([0, 1, 2], [len(s) for s in now]), [True, False, False], np.vstack([dots(len(s)) for s in now]), [AM, SE, SE], SIDES, CELL, floor_um=0.0, lid_um=6.0)
            self.assertAlmostEqual(q["area_um2"]["SE-SE"], want["area_um2"]["SE-SE"], places=6)
            self.assertAlmostEqual(q["normals_xx_yy_zz_xz_yz_xy"]["SE-SE"][0], want["normals"]["SE-SE"][0][0], places=6)
            for part, there in (("0/2", ["s1_c8_x"]), ("1/2", [])):                                  # two processes share the beds
                Q.main(run, run / f"part{part[0]}.json", part)
                self.assertEqual(list(json.loads((run / f"part{part[0]}.json").read_text())) if there else (run / f"part{part[0]}.json").is_file(), there or False)
            self.assertEqual(json.loads((run / "part0.json").read_text())["s1_c8_x"]["area_um2"], q["area_um2"])
            before = (run / "areas.json").read_text()
            Q.main(run, run / "areas.json")                                                     # what is there is not read again
            self.assertEqual(before, (run / "areas.json").read_text())
            self.assertEqual(q["deep_points"], 0)
            self.assertEqual((q["flow"]["state"], q["flow"]["voxels"]), (q["state"], [80, 80, 24]))
            ion, electron = q["flow"]["carriers"]["SE"], q["flow"]["carriers"]["AM"]
            self.assertEqual((ion["answers"][0]["f_z"], len(ion["answers"])), (0.0, 2))                     # two SE balls that lead nowhere, one AM ball between floor and lid
            self.assertGreater(electron["answers"][0]["f_z"], 0.0)
            self.assertAlmostEqual(electron["part"], 4 / 3 * math.pi * AM ** 3 / (20 * 20 * 6), delta=0.002)
            self.assertEqual(Q.VOXEL_UM * 4, 1.0)

    def test_a_state_that_cannot_be_read_does_not_stop_the_others(self):
        """It is listed with the reason, and tried again the next time."""
        with tempfile.TemporaryDirectory() as d:
            Q, run, now, plan = self.folder(d)
            plan["walk"]["runs"][1]["shift"] = [0.5, 0]
            (run / "plan.json").write_text(json.dumps(plan))
            with np.load(run / "out" / "beds" / "s1_c8_x.part2.state_end_hold.npz") as good:
                mx, host = good["mx"].copy(), good["host"]
            for broken, word in ((dict(mx=mx * np.nan, host=host), "FLOOR_OR_LID"), (dict(mx=mx[:-1], host=host), "ANOTHER_BED"), (dict(mx=np.where(np.arange(len(mx))[:, None] == 40, np.nan, mx), host=host), "")):
                np.savez(run / "out" / "beds" / "s1_c8.part1.state_end_hold.npz", **broken)
                Q.main(run, run / "areas.json")
                got = json.loads((run / "areas.json").read_text())
                self.assertEqual((sorted(got), list(got["s1_c8"]), "coverage" in got["s1_c8_x"]), (["s1_c8", "s1_c8_x"], ["run", "state", "not_read"], True))
                self.assertIn(word, got["s1_c8"]["not_read"])
            (run / "out" / "beds" / "s1_c8.part1.state_end_hold.npz").write_bytes(b"PK\x03\x04 cut off")
            Q.main(run, run / "areas.json")
            self.assertIn("not_read", json.loads((run / "areas.json").read_text())["s1_c8"])
            np.savez(run / "out" / "beds" / "s1_c8.part1.state_end_hold.npz", mx=mx, host=host)
            Q.main(run, run / "areas.json")
            got = json.loads((run / "areas.json").read_text())
            self.assertEqual(got["s1_c8"]["area_um2"], got["s1_c8_x"]["area_um2"])

    def test_points_left_behind_do_not_cost_the_bed(self):
        """(31 December 2026: all fourteen beds of the server were refused for a few points above the lid.)  A floor or a lid that stands a cell from the bed is still refused."""
        with tempfile.TemporaryDirectory() as d:
            Q, run, now, plan = self.folder(d)
            state = run / "out" / "beds" / "s1_c8_x.part2.state_end_hold.npz"
            with np.load(state) as good:
                mx, host = good["mx"].copy(), good["host"].copy()
            Q.main(run, run / "clean.json")
            lost, cell = mx.copy(), 1.0 / (8 * 20.0)
            lost[5000, 2], lost[len(now[0]) + 100] = host[0] + 9 * cell, [0.25, 0.25, 6 * cell]
            np.savez(state, mx=lost, host=host)
            Q.main(run, run / "areas.json")
            clean, got = (json.loads((run / q).read_text())["s1_c8_x"] for q in ("clean.json", "areas.json"))
            self.assertEqual((clean["left_behind"], got["left_behind"], got["contacts"]), (0, 2, clean["contacts"]))
            self.assertAlmostEqual(got["area_um2"]["SE-SE"], clean["area_um2"]["SE-SE"], delta=0.01)
            self.assertAlmostEqual(got["flow"]["carriers"]["AM"]["answers"][0]["f_z"], clean["flow"]["carriers"]["AM"]["answers"][0]["f_z"], delta=1e-3)
            self.assertEqual(len(got["walls_cells"]), 2)
            for by, wall in ((1.6, "lid"), (-1.6, "lid"), (1.6, "floor"), (-1.6, "floor")):
                shifted = mx + [0, 0, by * cell] if wall == "floor" else mx
                np.savez(state, mx=shifted, host=host + (by * cell if wall == "lid" else 0.0) * np.eye(1, len(host))[0])
                Q.main(run, run / f"{wall}{by}.json")
                self.assertIn("FLOOR_OR_LID", json.loads((run / f"{wall}{by}.json").read_text())["s1_c8_x"]["not_read"])

    def test_a_bed_that_is_not_the_plans(self):
        with tempfile.TemporaryDirectory() as d:
            Q, run, _, plan = self.folder(d)
            marks = np.load(run / "out" / "marks" / "s1_c8_0.5_0.npy")
            for sizes in (((1, AM), (3, SE)), ((2, SE), (1, AM))):
                with self.assertRaises(SystemExit):
                    Q.grains_of(marks, 20.0, 8, sizes)


class LeftBehind(unittest.TestCase):
    """A surface point that has lost its grain stays where it was (engine: _move_surface), above the lid perhaps, or deep in another grain."""

    def setUp(self):
        global SPACING
        self.was, SPACING = SPACING, 0.7                                                       # as in the engine

    def tearDown(self):
        global SPACING
        SPACING = self.was

    def bed(self):
        """An AM ball on the floor with an SE ball pressed on its top, across the border of the box, and the lid on that; beside them an SE ball that touches nothing."""
        return dict(grains([cut((19.6, 10, 2.9), AM, (0, 0, 1), 2.8), cut((19.6, 10, 6.09), SE, (0, 0, -1), 0.4), ball((8, 10, 3), SE)], ["AM", "SE", "SE"]), floor_um=0.0, lid_um=6.55)

    def some_lost(self, given, which, to):
        p = given["points_um"].copy()
        p[which] = to
        return dict(given, points_um=p)

    def ring(self, given, point):
        body = given["body"]
        first = int(np.flatnonzero(body == body[point])[0])
        tri = A.triangles(given["made"][body == body[point]]) + first
        return np.setdiff1d(np.unique(tri[(tri == point).any(1)]), [point])

    def test_they_change_nothing(self):
        good = self.bed()
        clean, on_am, on_se = A.read(**good), 700, int(np.flatnonzero(good["body"] == 1)[200])
        self.assertEqual(clean["left_behind"], 0)
        self.assertGreater(clean["area_um2"]["AM-SE"], 0.3)
        for name, which, to in (("one far above the lid", [on_se], (19.7, 10.1, 7.9)), ("one deep in the AM grain", [on_se], (19.6, 10, 3.5)), ("one of AM in the open", [on_am], (15, 14, 6)),
                                ("two neighbours, side by side", [on_se, int(self.ring(good, on_se)[0])], (19.6, 10, 3.6)),
                                ("a point and all around it", [on_am, *self.ring(good, on_am)], (17.0, 10, 9.0))):
            with self.subTest(name):
                got = A.read(**self.some_lost(good, which, to))
                self.assertEqual((got["left_behind"], got["contacts"], got["deep_points"]), (len(which), clean["contacts"], clean["deep_points"]))
                for k in ("AM-SE", "SE-SE", "AM-AM"):
                    self.assertAlmostEqual(got["area_um2"][k], clean["area_um2"][k], delta=0.01)
                self.assertAlmostEqual(got["coverage"], clean["coverage"], delta=1e-4)
                self.assertAlmostEqual(got["surface_um2"]["AM"], clean["surface_um2"]["AM"], delta=0.02)
                self.assertAlmostEqual(got["surface_um2"]["SE"], clean["surface_um2"]["SE"], delta=0.02)

    def test_they_come_back_to_where_they_belong(self):
        good = self.bed()
        clean, _ = A.surfaces(good["points_um"], good["body"], good["made"], SIDES, CELL)
        k = int(np.flatnonzero(good["body"] == 1)[200])
        got, many = A.surfaces(**{q: self.some_lost(good, [k], (19.7, 10.1, 7.9))[q] for q in ("points_um", "body", "made", "sides_um", "cell_um")})
        at = k - int(np.flatnonzero(good["body"] == 1)[0])
        self.assertEqual(many, 1)
        self.assertLess(np.linalg.norm(got[1].centre - got[1].place.mean(0)), 1e-9)
        self.assertLess(np.linalg.norm(A.folded(got[1].place[at] - clean[1].place[at], SIDES)), 0.3 * CELL)
        self.assertTrue(np.array_equal(np.delete(np.round(got[1].place, 9), at, 0), np.delete(np.round(clean[1].place, 9), at, 0)))

    def test_places_that_have_been_mended_are_not_mended_again(self):
        good = self.bed()
        clean = A.read(**good)
        touching, free = (int(np.flatnonzero((good["body"] == 1) & m)[0]) for m in (clean["points"]["distance_um"] <= A.TOUCH * CELL, clean["points"]["distance_um"] > 4 * CELL))
        for lost, touch in ((touching, 1), (free, 0)):
            bad = self.some_lost(good, [lost], (15, 14, 6))
            first = A.read(**bad)
            again = A.read(**dict(bad, points_um=np.vstack([q.place for q in A.surfaces(bad["points_um"], bad["body"], bad["made"], SIDES, CELL)[0]])), stray=math.inf)
            self.assertEqual((first["left_behind"], first["left_behind_touching"], again["left_behind"], again["left_behind_touching"]), (1, touch, 0, 0))
            for k in ("AM-SE", "SE-SE", "AM-AM"):
                self.assertAlmostEqual(first["area_um2"][k], again["area_um2"][k], delta=1e-9)

    def test_where_none_is_lost_nothing_is_moved(self):
        """Two balls that the engine pressed until they yielded, and shapes with sharp rims."""
        folder = Path(os.environ.get("AREA_REPO", HERE.parent)) / "docs" / "data" / "suyoung_3d_contact_area_20261230"
        z = np.load(folder / "pressed_balls.npz")
        beds = [(z[f"points_{c}"][k].astype(float), z[f"body_{c}"], (float(z[f"box_{c}"]),) * 2, 1.0 / c) for c in (6, 8, 12) for k in range(len(z[f"flat_{c}"]))]
        good = self.bed()
        beds.append((good["points_um"], good["body"], SIDES, CELL))
        for p, body, sides, cell in beds:
            made = np.vstack([dots(q) for q in np.bincount(body)])
            got, many = A.surfaces(p, body, made, sides, cell)
            self.assertEqual(many, 0)
            for g, s in enumerate(got):
                self.assertTrue(np.array_equal(s.place, A.in_one_piece(p[body == g], sides)[0]))

    def test_a_grain_that_has_lost_all_is_refused(self):
        good = self.bed()
        with self.assertRaises(ValueError):
            A.read(**self.some_lost(good, good["body"] == 2, np.random.default_rng(1).random((int((good["body"] == 2).sum()), 3)) * 6.0))


class Refusals(unittest.TestCase):
    def test_what_cannot_be_read_is_refused(self):
        good = grains(pressed_pair(0.4), ["SE", "SE"])
        bad = dict(good, points_um=np.where(np.arange(len(good["points_um"]))[:, None] == 3, np.nan, good["points_um"]))
        with self.assertRaises(ValueError):
            A.read(**bad)
        with self.assertRaises(ValueError):
            A.read(**dict(good, body=good["body"][:-1]))
        with self.assertRaises(ValueError):
            A.read(**dict(good, made=good["made"] * [1, 1, -1]))                      # a mirrored ball: the triangles look inwards


FAULTS = {                                                    # what is broken -> (text in the reader, text instead)
    "the box does not repeat": ("for i in (-1, 0, 1) for j in (-1, 0, 1)", "for i in (0,) for j in (0,)"),
    "distance without a sign": ("return np.where(inside, -far, far)", "return far"),
    "another limit": ("TOUCH = 0.05 ", "TOUCH = 0.20 "),
    "the limit of the test is that of the reader": ("- limit * cell_um", "- (limit + 0.15) * cell_um"),
    "a triangle counts whole or not": ("return np.select([c <= 0.0, b <= 0.0, a < 0.0]", "return (b <= 0.0) * 1.0\n    np.select([c <= 0.0, b <= 0.0, a < 0.0]"),
    "the AM neighbours do not shield": ("- g[\"touches_AM_um2\"] ", ""),
    "the walls do not shield": ("- g[\"touches_floor_um2\"] - g[\"touches_lid_um2\"]", ""),
    "normals not weighted by area": ("weight=much[at]", "weight=np.ones(len(at))"),
    "middles without the border": ("line = centre[b] + shift - centre[a]", "line = centre[b] - centre[a]"),
    "one side only": ("area_um2=0.5 * (one + two)", "area_um2=one"),
    "the total of one side only": ("summed[k] += 0.5 * (one + two)", "summed[k] += one"),
    "an absent kind is zero": ("else None, normals=", "else 0.0, normals="),
    "triangles that look inwards pass": ("if not ((of_ball > 0.7) & (of_ball < 1.3)).all()", "if not (np.abs(of_ball) < 1.3).all()"),
    "the edges of a triangle do not count": ("cases.append((edge, 1.0 - w, w))", ""),
    "the plates are taken from the wrong face": ("z[z > middle]", "z[z <= middle]"),
    "the lid is that of the engine, not the plate": ("lid = float(np.median(z[z <= middle]))", "pass"),
    "what lies deep in a grain passes for free": ("if len(lost):", "if False:"),
    "what lies beside a grain passes for deep in it": ("far[lost[far[lost] > 0.0]] = np.inf", "far[lost] = -np.abs(far[lost])"),
    "points left behind stay where they are": ("ring, stray * cell_um)", "ring, 1e9)"),
    "mended although it was said not to": ("stray=STRAY, which=None):", "stray=STRAY, which=None):\n    stray = min(stray, 0.3)"),
    "triangles are not cut": ("CUT, NEAR_THE_LIMIT = 4, 0.15", "CUT, NEAR_THE_LIMIT = 1, 0.15"),
    "a part counts as much as its triangle": ("area[split[small]] / len(parts)", "area[split[small]]"),
    "cut triangles count twice": ("whole_ones = np.setdiff1d(np.arange(len(corner)), split)", "whole_ones = np.arange(len(corner))"),
    "the parts of a triangle belong to its nearest corner": ("inner_who[small, at]]), np", "who[lowest[split[small]]]]), np"),
    "good points are moved": ("STRAY = 1.5 ", "STRAY = 0.2 "),
    "the mean of the neighbours, lost ones too": ("told = (ring[at] >= 0) & ~left[ring[at]]", "told = ring[at] >= 0"),
    "the middle of the neighbours is their mean": ("return 0.5 * (q[at, (many - 1) // 2] + q[at, many // 2])", "return np.where(np.isinf(q), 0.0, q).sum(1) / many[:, None]"),
    "only the new ones are put back": ("left = gone.copy()", "left = new.copy()"),
    "looked at once only": ("while True: ", "for _ in (0, 1):\n        if _:\n            return place, gone  #"),
    "the middle of the grain stays": ("back, back.mean(0), many", "back, centre + 0.02, many"),
}


def red(name):
    was, now = {"(none)": ("TOUCH", "TOUCH"), **FAULTS}[name]
    source = (HERE / "suyoung_3d_contact_area.py").read_text()
    if source.count(was) < 1:
        raise SystemExit(f"the text for the fault '{name}' is not in the reader: {was}")
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "suyoung_3d_contact_area.py").write_text(source.replace(was, now))
        for beside in (Path(__file__).name, "suyoung_3d_stage4_areas.py", "suyoung_3d_transport.py"):
            (Path(d) / beside).write_text((HERE / beside).read_text())
        return subprocess.run([sys.executable, "-B", str(Path(d) / Path(__file__).name), "-f"], capture_output=True, text=True, env={**os.environ, "AREA_REPO": str(HERE.parent), "OPENBLAS_NUM_THREADS": "1"}).returncode != 0


def mutants(at_once=3):
    """Every fault in a copy of the reader, the tests against that copy; first a copy without a fault: it must pass."""
    names, missed = ["(none)", *FAULTS], []
    with ThreadPoolExecutor(at_once) as pool:
        for name, seen in zip(names, pool.map(red, names)):
            print(f"{'red  ' if seen else 'GREEN'} {name}", flush=True)
            missed += [] if seen != (name == "(none)") else [name]
    raise SystemExit(f"{len(missed)} faults not noticed: {missed}" if missed else 0)


if __name__ == "__main__":
    if "--mutants" in sys.argv:
        mutants()
    if "--selftest" in sys.argv:
        sys.argv.remove("--selftest")
    unittest.main()
