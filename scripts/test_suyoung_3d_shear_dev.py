#!/usr/bin/env python3
"""Tests of suyoung_3d_shear_dev.py (rubbing floor and lid, lid that also moves sideways).  DEVELOPMENT_DATA_ONLY, physics_result false.

The lines below were fixed before the first run.  Everything on ONE CPU thread.  A block here fills the periodic box sideways (3 x 3 cells): it has no free
side, so its shear is the same everywhere but for the last cell at floor and lid (column_model below says how much that cell matters).

  NodeLaw    one grid node: hand cases, two bodies and a wall, random nodes against the law (written apart from the solver), no energy from friction,
             the energy books of a node add up
  Same       both coefficients 0: every number of the state and of the frame is that of the engine, bit for bit; also when the lid moves sideways
  Brake      a pressed block is pushed sideways: it brakes with (mu_floor + mu_lid) x normal force / mass and stops; momentum; energy
  Shear      a block that sticks to both walls: stress = G x shear, and it stays when the lid stands still; both touch rules, four places of the lid between
             two grid planes
  Damping    rests while the lid moves sideways
  SlipLimit  small mu: the force levels off at mu x normal force, at the wall with the smaller mu; any direction
  Yield      large mu: the stress levels off at yield stress / sqrt(3), the normal stress falls to its bulk part; energy
  Roll       a ball between the plates rolls: half the speed of the lid
  Bed        six spheres: along x and along y the same with the axes exchanged; momentum; energy as good as without shear; saved and gone on bit for bit,
             also with other colours
  Parallel   the loops as written for several threads, run by one thread
  PartCover  what the engine's lid does at nodes it covers in part (rule 'none')
  Program    the sideways program of the lid with a spring in place of the points (no Taichi), then a block through run_bed and the command line

  python test_suyoung_3d_shear_dev.py                    all
  python test_suyoung_3d_shear_dev.py NodeLaw Brake      chosen classes
  python test_suyoung_3d_shear_dev.py --mutants [name]   breaks the program on purpose, one change at a time: the named test must go red
$SHEAR_DEV: another file in place of suyoung_3d_shear_dev.py.  $SUYOUNG_SCRIPTS: folder of the engine, when it is not above this file.
"""
from contextlib import redirect_stderr, redirect_stdout
import importlib.util
import io
import itertools
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
import unittest
from unittest import mock

import numpy as np

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent

# --- lines, fixed before the first run -----------------------------------------------------------------------------------
LINE_HAND = 1e-6              # hand cases at one node, speed
LINE_LAW = 1e-5               # random nodes: left-over of the law / speed (the engine's own line)
LINE_BRAKE = 0.01             # deceleration of the sliding block
LINE_WAY = 0.02               # way until it stops
LINE_MOMENTUM = 1e-4          # sideways momentum that no wall impulse explains / momentum at stake
LINE_SHEAR = 0.01             # stress against G x strain measured in the middle; and strain in the middle against the column model
LINE_CREEP = 0.01             # change of the shear stress of a held block in 400 steps
LINE_SLIP = 0.005             # sliding: force / (mu x normal force) - 1
LINE_YIELD = 0.01             # plateau of the shear stress
LINE_BULK = 0.02              # normal stress of the yielded block
LINE_ROLL_CELLS = 0.75        # a rolling ball turns as if it were so much higher at most, cells (set after the first look: the walls hold whole planes of nodes)
LINE_AXES = 1e-3              # x and y exchanged: difference of point speeds / lid speed
LINE_LEDGER = 0.02            # work in no named account / work put in (the engine's own line for its block)
LINE_MADE = 0.01              # energy that appears from nowhere / energy at stake (the engine's own line)
ENGINE_SHA256 = "4ba7bd102d4f0c7c94b6cf37213822f9fa0dfd1021606f8c2d394b83f629414d"       # the engine this layer was written on (its solve and wall_update are repeated here)


def module():
    path = Path(os.environ.get("SHEAR_DEV", HERE / "suyoung_3d_shear_dev.py"))
    if "shear_dev_under_test" not in sys.modules:
        spec = importlib.util.spec_from_file_location("shear_dev_under_test", path)
        sys.modules["shear_dev_under_test"] = mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    return sys.modules["shear_dev_under_test"]


S = module()
E = S.E
import test_suyoung_3d_engine_v2 as T  # noqa: E402  (its made-up nodes and its bed of six spheres)

SECONDS = []


class Case(unittest.TestCase):
    def setUp(self):
        E.start("cpu", threads=1)
        t0 = time.monotonic()
        self.addCleanup(lambda: SECONDS.append((time.monotonic() - t0, self.id().split(".", 1)[1])))

    def say(self, text):
        print(f"\n  [{type(self).__name__}] {text}", end="", flush=True)


# ---------------------------------------------------------------------------
# Known answers
# ---------------------------------------------------------------------------

def lame(mat):
    return mat.e_gpa / (2 * (1 + mat.nu)), mat.e_gpa * mat.nu / ((1 + mat.nu) * (1 - 2 * mat.nu))


def stress(F, mat):
    """Cauchy stress of the engine's law without yielding (log strain)."""
    mu, lam = lame(mat)
    U, s, _ = np.linalg.svd(F)
    e = np.log(s)
    return U @ np.diag(2 * mu * e + lam * e.sum()) @ U.T / s.prod()


def strain_for(p, mat):
    """Log strain that presses a confined block with p."""
    mu, lam = lame(mat)
    e = 0.0
    for _ in range(50):
        e = -p * math.exp(e) / (lam + 2 * mu)
    return e


def column_model(h, n, held, pressed=False):
    """One column of n points on the grid between two walls that hold it, at rest, by plain linear algebra (no engine code): h = height in cells, held(k) = node k
    belongs to the lid.  pressed=False: the lid has gone sideways; stress / (G x way / height).  What misses to 1 is the last cell at the walls: 0.34 cell / height
    for a lid on a grid plane.  pressed=True: every point was given the same strain; part of its load that is left when the free nodes have come to rest."""
    z, k = (np.arange(n) + 0.5) * h / n, np.arange(-3, int(math.ceil(h)) + 5)
    d = k[None, :] - z[:, None]
    a = np.abs(d)
    w = np.where(a < 0.5, 0.75 - a ** 2, np.where(a < 1.5, 0.5 * (1.5 - a) ** 2, 0.0))
    g = 4.0 * w * d
    K, f = h / n * g.T @ g, h / n * g.sum(0) if pressed else np.zeros(len(k))
    lid, floor = np.array([held(q) for q in k]), k <= 0
    free, u = ~(lid | floor), np.where(lid, 0.0 if pressed else 1.0, 0.0)
    u[free] = np.linalg.lstsq(K[np.ix_(free, free)], -K[np.ix_(free, lid)] @ u[lid] - f[free], rcond=None)[0]
    return (K @ u + f)[lid].sum() * (1.0 if pressed else h)


# ---------------------------------------------------------------------------
# One node
# ---------------------------------------------------------------------------

def solve(nodes, mu_floor=0.0, mu_lid=0.0, side=(0.0, 0.0), **kw):
    size = [len(nodes), sum(len(q["m"]) for q in nodes), sum(len(q["n"]) for q in nodes) + 1]
    ns = S.WallNodes(*size, mu_floor=mu_floor, mu_lid=mu_lid, **kw)
    ns.put(nodes, heaviest_first=False)
    ns.side[None] = side
    ns.solve(nodes[0]["v_lid"])
    return ns.get(), ns


def misses_law(q, r, mu_floor, mu_lid, side):
    """How far speeds and impulses miss the law (speed units): written from the law, not from the solver."""
    n, m = len(q["m"]), q["m"]
    dv, worst = np.zeros((n, 3)), 0.0

    def cut(t, limit):
        s = np.linalg.norm(t)
        return t * limit / s if s > limit else t
    for p, (a, b) in enumerate(itertools.combinations(range(n), 2)):
        w, nn = 1.0 / m[a] + 1.0 / m[b], q["n"][p] / np.linalg.norm(q["n"][p])
        lam, tau, rel = r["lam"][p], r["tau"][p], r["v"][a] - r["v"][b]
        worst = max(worst, abs(lam - max(0.0, lam + (rel @ nn - q["allow"][p]) / w)) * w)
        worst = max(worst, np.linalg.norm(tau - cut(tau + (rel - (rel @ nn) * nn) / w, q["mu"][p] * lam)) * w)
        dv[a] -= (lam * nn + tau) / m[a]
        dv[b] += (lam * nn + tau) / m[b]
    for a in range(n):
        if "floor" in q:
            j, t = r["floor"][a], r["rub_floor"][a]
            worst = max(worst, abs(j - max(0.0, j - m[a] * (r["v"][a, 2] + q["floor"][a]))) / m[a], np.linalg.norm(t - cut(t - m[a] * r["v"][a, :2], mu_floor * j)) / m[a])
            dv[a] += np.array([*t, j]) / m[a]
        if "lid" in q:
            (c, up), j, t = q["lid"], r["lid"][a], r["rub_lid"][a]
            worst = max(worst, abs(j - max(0.0, c * m[a] * (r["v"][a, 2] + j / m[a] - q["v_lid"] - up[a]))) / m[a],
                        np.linalg.norm(t - cut(t + m[a] * (np.asarray(side) - r["v"][a, :2]), mu_lid * j)) / m[a])
            dv[a] += np.array([*t, -j]) / m[a]
    return max(worst, np.abs(q["v"] + dv - r["v"]).max())


class NodeLaw(Case):
    def test_one_body_by_hand(self):
        N, up = T.node, [[0, 0, 1]]
        #  floor: normal impulse 2 x 0.5 = 1, slip 0.5 needs 1 to end
        for mu, want in ((0.2, [0.24, 0.32, 0.0]), (2.0, [0.0, 0.0, 0.0])):
            r = solve([T.ordered(N([2.0], [[0.3, 0.4, -0.5]], up, floor=0.0))], mu_floor=mu)[0][0]
            np.testing.assert_allclose(r["v"][0], want, atol=LINE_HAND)
        #  leaves the floor: nothing holds it
        r = solve([T.ordered(N([2.0], [[0.3, 0.4, 0.5]], up, floor=0.0))], mu_floor=2.0)[0][0]
        np.testing.assert_allclose(r["v"][0], [0.3, 0.4, 0.5], atol=LINE_HAND)
        #  lid comes down with 0.3 on a body that rises with 0.2 and moves sideways with 0.1: normal impulse 2 x 0.5 = 1, slip 0.1 needs 0.2 to end
        for mu, vx in ((0.05, 0.025), (1.0, 0.1)):
            r = solve([T.ordered(N([2.0], [[0.0, 0.0, 0.2]], up, lid=(1.0, 0.0), v_lid=-0.3))], mu_lid=mu, side=(0.1, 0.0))[0][0]
            np.testing.assert_allclose(r["v"][0], [vx, 0.0, -0.3], atol=LINE_HAND)
        #  the same lid covers a quarter: normal impulse 1/4, so friction ends at 0.25 mu; a wall that holds sideways holds all of the node
        for mu, vx in ((0.4, 0.05), (1.0, 0.1)):
            r = solve([T.ordered(N([2.0], [[0.0, 0.0, 0.2]], up, lid=(0.25, 0.0), v_lid=-0.3))], mu_lid=mu, side=(0.1, 0.0))[0][0]
            np.testing.assert_allclose(r["v"][0], [vx, 0.0, 0.075], atol=LINE_HAND)

    def test_two_bodies_and_a_floor_by_hand(self):
        """B (mass 3, speed 1 sideways, 1 down) on A (mass 1, at rest) on the floor, B itself far from the floor (its gap says so): both normal impulses are 3."""
        N, x, v = T.node, [[0, 0, -1], [0, 0, 1]], [[0, 0, 0], [1, 0, -1]]
        for mu_pair, mu_floor, a, b in ((0.2, 0.1, 0.3, 0.8), (0.2, 0.5, 0.0, 0.8), (1.0, 0.1, 0.675, 0.675)):
            r = solve([T.ordered(N([1.0, 3.0], v, x, mu_pair, floor=[0.0, 9.0]))], mu_floor=mu_floor)[0][0]
            np.testing.assert_allclose(r["v"], [[a, 0, 0], [b, 0, 0]], atol=3 * LINE_HAND)
            np.testing.assert_allclose(r["floor"], [3.0, 0.0], atol=1e-5)
            self.assertTrue(r["solved"])
        #  side by side, only A is pressed on the floor: B glides on, the load of A does not hold it
        r = solve([T.ordered(N([1.0, 3.0], [[1, 0, -1], [1, 0, 0]], [[0, -1, 0], [0, 1, 0]], 0.0, floor=0.0))], mu_floor=0.4)[0][0]
        np.testing.assert_allclose(r["v"], [[0.6, 0, 0], [1.0, 0, 0]], atol=3 * LINE_HAND)

    def test_random_nodes_obey_the_law(self):
        rng, side, sample = np.random.default_rng(31), (0.25, -0.15), {}
        for walls, n in itertools.product(("floor", "lid"), (2, 3, 4)):
            nds = T.random_nodes(n, 30, rng, mu=0.25, walls=walls, gaps=walls == "floor")
            if walls == "lid":
                for nd in nds[::2]:
                    nd["lid"] = (1.0, 0.1 * rng.random(n))
            sample[walls, n] = [T.ordered(nd) for nd in nds]
        def run(mu, sweeps):
            ns, res = S.WallNodes(30, 120, 181, mu_floor=mu["floor"], mu_lid=mu["lid"], max_sweeps=sweeps), {}
            for key, qs in sample.items():
                ns.put(qs, heaviest_first=False)
                ns.side[None] = side
                ns.solve(qs[0]["v_lid"])
                res[key] = ns.get()
            return res
        late = lambda res: sum(not r["solved"] for got in res.values() for r in got)
        plain = late(run(dict(floor=0.0, lid=0.0), 200))
        for mu in (dict(floor=0.3, lid=0.2), dict(floor=1.5, lid=1.2)):
            res, worst, slides = run(mu, 20000), 0.0, []
            for (walls, n), got in res.items():
                for q, r in zip(sample[walls, n], got):
                    self.assertTrue(r["solved"])
                    worst = max(worst, misses_law(q, r, mu["floor"], mu["lid"], side) / max(T.speed(q), 0.3))
                    slides += [np.linalg.norm(r["rub_" + walls][a]) >= mu[walls] * r[walls][a] * (1 - 1e-6) for a in range(n) if r[walls][a] > 1e-9]
                    wall, m = np.array([0.0, 0.0, 0.0] if walls == "floor" else [*side, q["v_lid"]]), q["m"][:, None]         # seen from the wall no energy appears
                    self.assertLessEqual((m * (r["v"] - wall) ** 2).sum(), (m * (q["v"] - wall) ** 2).sum() * (1 + 1e-6))
            more = late(run(mu, 200))
            self.say(f"{sum(map(len, sample.values()))} random nodes of 2 - 4 bodies, mu {mu['floor']} floor, {mu['lid']} lid: left over of the law {worst:.1e}, {np.mean(slides):.0%} of the bodies slide; "
                     f"{more} need more than 200 sweeps (without friction at the walls {plain})")
            self.assertLessEqual(worst, LINE_LAW)
            self.assertTrue(np.mean(slides) > 0.5 if mu["floor"] < 1.0 else np.mean(slides) < 0.9, np.mean(slides))
            self.assertLessEqual(more, plain + 10)


    def test_the_books_balance_at_a_node(self):
        """Change of the kinetic energy of random nodes = work of the lid (down and sideways) - rubbing of pairs - rubbing at the walls - slip through - stops: an identity, whatever the impulses."""
        rng, side, out = np.random.default_rng(5), (0.25, -0.15), []
        ns = S.WallNodes(40, 160, 241, mu_floor=0.4, mu_lid=0.3, book_stops=True)
        for walls in ("floor", "lid"):
            qs = [T.ordered(nd) for n in (2, 4) for nd in T.random_nodes(n, 20, rng, mu=0.25, walls=walls, gaps=walls == "floor")]
            ns.put(qs, heaviest_first=False)
            ns.side[None], v0 = side, ns.b_v.to_numpy()
            ns.b_old.from_numpy(v0.astype(np.float32))                                         # no stress in this step: the bodies come with these speeds
            ns.solve(qs[0]["v_lid"])
            m, get = ns.b_m.to_numpy().astype(float)[:, None], lambda k: getattr(ns, k)[None]
            gain = 0.5 * float((m * (ns.b_v.to_numpy() ** 2 - v0 ** 2)).sum())
            work, lost = -get("s_lid") * qs[0]["v_lid"] + get("s_side"), {k: get(k) for k in ("s_friction", "s_rub", "s_slip", "s_stop")}
            out.append(f"{walls}: gain {gain:+.4f}, work {work:+.4f}, " + ", ".join(f"{k[2:]} {q:.4f}" for k, q in lost.items()) + f", left over {(work - sum(lost.values()) - gain) / abs(gain):+.1e}")
            self.assertLessEqual(abs(work - sum(lost.values()) - gain) / abs(gain), 1e-6, out[-1])
            self.assertGreater(min(lost["s_rub"], lost["s_stop"]) / abs(gain), 0.01)
        self.say("books of 40 random nodes: " + "; ".join(out))


# ---------------------------------------------------------------------------
# Blocks
# ---------------------------------------------------------------------------

ELASTIC = dict(e_gpa=22.06, nu=0.36, sigma_y_gpa=1e6)


def pressed(cells=8, off=0.0, p=0.1, wall="local_gap", settle=200, sigma_y=1e6, soft=None, **kw):
    """A block between floor and lid, pressed by hand with p, `cells + off` cells high; it then comes to rest for `settle` damped steps.
    soft = (from, to, yield stress): these cells are a layer of their own; the three layers hold on to each other (friction 10)."""
    mats = [E.Material("SE", 22.06, 0.36, sigma_y, 1.0)] + ([E.Material("soft", 22.06, 0.36, soft[2], 1.0)] if soft else [])
    e, w, h = strain_for(p, mats[0]), 3.0 / 8.0, (cells + off) / 8.0
    cuts = [0.0, *(q / 8.0 for q in (soft or ())[:2]), h]
    bodies = [E.Box((0.0, 0.0, a * math.exp(-e)), (w, w, b * math.exp(-e)), i % 2) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
    bed = E.bed_from_bodies(bodies, materials=mats, friction=np.full((len(mats),) * 2, 10.0 if soft else 0.0), box_um=(w, w, h + 0.5), cells_per_um=8, lid_um=h)
    sim = S.ShearEngine(bed, wall_touch_rule=wall, **kw)
    st = sim.state()
    for k in ("x", "mx"):
        st[k][:, 2] = bed.z_floor + (st[k][:, 2] - bed.z_floor) * math.exp(e)
    st["F"][:, 2, 2] = math.expm1(e)
    sim.set_state(st)
    sim.damping = 0.05
    sim.run(settle, 0.0)
    sim.damping = 0.0
    sim.frame()
    return sim, mats[0], e


def push(sim, vx, vy=0.0, profile=False):
    """Give all points a sideways speed: the same for all, or (profile) growing from the floor to the lid.  Vertical speeds are taken away."""
    st = sim.state()
    h, up = sim.z_lid - sim.bed.z_floor, st["x"][:, 2] - sim.bed.z_floor
    f = up / h if profile else np.ones(len(up))
    st["v"][:] = np.column_stack([vx * f, vy * f, 0.0 * f])
    st["C"][:] = 0.0
    if profile:
        st["C"][:, 0, 2], st["C"][:, 1, 2] = vx / h, vy / h
    sim.set_state(st)


def lean(sim):
    """Shear (x, y) of the middle half of the block, from the places of its points; call it before and after."""
    q, h = sim.points(), (sim.z_lid - sim.bed.z_floor) * sim.bed.lx_um
    use = np.abs(q[:, 2] / h - 0.5) < 0.25
    z = q[use, 2] - q[use, 2].mean()
    side = sim.x0 + sim._around(q - sim.x0) if hasattr(sim, "x0") else q
    sim.x0 = side
    return (z @ side[use][:, :2]) / (z @ z)


class Brake(Case):
    def test_a_sliding_block_brakes_and_stops(self):
        """The normal force is read from the stress inside the block, not from the walls' own book.  With rule 'none' it falls while the lid stands still (see
        PartCover): there the speed is compared with the braking by the load of the moment."""
        mu, v0, p = (0.2, 0.1), 0.1, 0.1
        for wall in ("local_gap", "none"):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=8, p=p, wall=wall, mu_floor=mu[0], mu_lid=mu[1])
            push(sim, v0)
            m, last, way, impulse, rows = sim.body_mass(0), sim.points(), 0.0, 0.0, []
            sim.e_start = 0.0
            fr = sim.frame()
            p0, e0, left0, load, want = fr["momentum"][0], fr["e_kinetic"], fr["remainder"], sim.readings()["p_inside_gpa"], v0
            brake = lambda q: sum(mu) * q * sim.ly / m
            t_stop = v0 / brake(load)
            self.assertAlmostEqual(p0, m * v0, delta=1e-6 * m * v0)
            for i in range(int(1.4 * t_stop / (20 * sim.dt)) if wall == "local_gap" else 40):
                sim.run(20, 0.0)
                fr, now, q = sim.frame(), sim.points(), sim.readings()["p_inside_gpa"]
                way, last = way + float(sim._around(now - last)[:, 0].mean()) / sim.bed.lx_um, now
                want, load = want - 0.5 * (brake(load) + brake(q)) * 20 * sim.dt, q
                impulse += (fr["shear_lid_gpa"][0] + fr["shear_floor_gpa"][0]) * 20 * sim.dt * sim.ly
                rows.append((fr["momentum"][0] / m / v0, want / v0, fr["shear_lid_gpa"][0] / fr["p_lid_gpa"], fr["shear_floor_gpa"][0] / fr["p_floor_gpa"], fr["slipping_lid"], fr["slipping_floor"], q))
            v, ideal, lid, floor, sl, sf, loads = np.array(rows).T
            use, left = ideal > 0.2, (fr["remainder"] - left0) / e0
            off, short = np.abs(v - ideal)[use].max(), way / (v0 * t_stop / 2)
            self.say(f"{wall}: speed / first speed off by {off:.4f} at most down to {v[use].min():.2f}" + (f"; way until it stops / expected {short:.4f}; speed at the end {v[-1]:+.4f}" if wall == "local_gap" else "")
                     + f"; walls {lid[use].mean():+.5f} (lid), {floor[use].mean():+.5f} (floor) x their load; load {loads[0]:.4f} -> {loads[-1]:.4f} GPa; momentum left over {(fr['momentum'][0] - p0 - impulse) / p0:+.1e}; "
                       f"energy: rubbed {fr['d_rub'] / e0:.3f}, left over {left:+.4f} of the first")
            self.assertLessEqual(off, LINE_BRAKE)
            np.testing.assert_allclose([lid[use].mean(), floor[use].mean()], [-mu[1], -mu[0]], rtol=LINE_SLIP)
            self.assertGreater(min(sl[use].min(), sf[use].min()), 0.999)
            self.assertLessEqual(abs(fr["momentum"][0] - p0 - impulse) / p0, LINE_MOMENTUM)
            self.assertTrue(-LINE_MADE <= left <= LINE_LEDGER, left)
            if wall == "local_gap":
                self.assertLessEqual(abs(short - 1.0), LINE_WAY)
                self.assertLess(np.abs(v[int(1.1 * t_stop / (20 * sim.dt)):]).max(), 0.05)       # it stands (and still swings a little)
                self.assertGreater(fr["d_rub"] / e0, 0.95)


class Shear(Case):
    def test_a_block_that_sticks(self):
        """Stress = G x shear.  The strain is read from the points in the middle; way / height differs from it by the last cell at the walls (column_model)."""
        G = lame(E.Material("SE", 22.06, 0.36, 1e6, 1.0))[0]
        for off in (0.0, 0.25, 0.45, -0.25, -0.45):
            E.start("cpu", threads=1)
            sim, mat, e = pressed(cells=12, off=off, mu_floor=5.0, mu_lid=5.0)
            h, v = sim.z_lid - sim.bed.z_floor, 0.001 * E.wave_speeds(mat)[0]
            lean0 = lean(sim)[0]
            push(sim, v, profile=True)
            sim.frame()
            sim.side_v = (v, 0.0)
            old, got = 0.0, []
            for _ in range(12):
                sim.run(30, 0.0)
                fr, now = sim.frame(), lean(sim)[0] - lean0
                mid, old = 0.5 * (now + old), now
                want = stress(np.array([[1, 0, mid * math.exp(e)], [0, 1, 0], [0, 0, math.exp(e)]]), mat)[0, 2]
                got.append((fr["shear_lid_gpa"][0] / want, -fr["shear_floor_gpa"][0] / want))
            shear, own, (lid, floor) = sim.side_travel[0] / h, fr["bed_shear"][0], np.array(got)[4:].T
            #  the lid stops, and so does the block
            sim.side_v = (0.0, 0.0)
            push(sim, 0.0)
            sim.run(100, 0.0)
            first = sim.frame()["shear_lid_gpa"][0]
            sim.run(400, 0.0)
            sim.frame()
            sim.run(100, 0.0)
            fr = sim.frame()
            self.assertLessEqual(abs(own / now - 1.0), LINE_SHEAR)                             # the record of the bed's own shear against the places of its points
            creep, seen, model = fr["shear_lid_gpa"][0] / first - 1.0, now / shear, column_model(12 + off, sim.n_pts // 36, lambda k: k + 0.5 > 12 + off)
            row = (f"lid {off:+.2f} cell from a grid plane: stress / (G x shear) {lid.mean():.4f} (lid), {floor.mean():.4f} (floor); shear in the middle / (way / height) {seen:.4f}, column model {model:.4f}; "
                   f"at rest for 500 steps {creep:+.4f}")
            self.say(row)
            self.assertAlmostEqual((sim.z_lid * sim.inv_dx) % 1.0, off % 1.0, places=6)
            self.assertLessEqual(max(abs(lid.mean() - 1.0), abs(floor.mean() - 1.0)), LINE_SHEAR, row)
            self.assertLessEqual(abs(seen / model - 1.0), LINE_SHEAR, row)
            self.assertLessEqual(abs(creep), LINE_CREEP, row)
            self.assertAlmostEqual(shear, 360 * sim.dt * v / h, delta=1e-9)
            self.assertGreater(G * shear, 0.02)
            self.assertLess(max(fr["slipping_lid"], fr["slipping_floor"]), 0.01)


class Damping(Case):
    def test_it_rests_while_the_lid_moves_sideways(self):
        """Damping pulls every grid speed to zero: on a bed that goes with the lid it would be a brake.  With and without it the same while the lid moves sideways, and there again afterwards."""
        ends = []
        for c in (0.01, 0.0):
            sim, mat, _ = pressed(cells=4, settle=20, mu_floor=0.3, mu_lid=0.3)
            sim.damping, sim.side_v = c, (0.001 * E.wave_speeds(mat)[0], 0.0)
            before = sim.frame()["d_damping"]
            sim.run(60, 0.0)
            fr = sim.frame()
            self.assertEqual((fr["d_damping"], sim.damping), (before, c))
            ends.append(sim.state())
            if c:
                sim.side_v = (0.0, 0.0)
                sim.run(20, 0.0)
                self.assertGreater(sim.frame()["d_damping"], before)
            E.start("cpu", threads=1)
        for k in ends[0]:
            self.assertTrue(np.array_equal(ends[0][k], ends[1][k]), k)


class SlipLimit(Case):
    def test_the_force_levels_off(self):
        """The wall with the smaller coefficient slides; the other one holds the block.  Second: with the float64 transfer (for a card); third: a slanting direction."""
        for mu_floor, mu_lid, angle, transfer in ((0.3, 0.1, 0.0, "single"), (0.1, 0.3, 0.0, "double"), (0.3, 0.1, 30.0, "single")):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=8, mu_floor=mu_floor, mu_lid=mu_lid, transfer=transfer)
            v, d = 0.0002 * E.wave_speeds(mat)[0], np.array([math.cos(math.radians(angle)), math.sin(math.radians(angle))])
            push(sim, *(v * d), profile=True)
            sim.frame()
            sim.side_v = tuple(v * d)
            rows, layers = [], []
            for _ in range(50):
                sim.run(40, 0.0)
                fr = sim.frame()
                layers.append(np.array([fr["layers_vx"], fr["layers_vy"]]).T @ d / v)
                rows.append((*fr["shear_lid_gpa"], *fr["shear_floor_gpa"], fr["p_lid_gpa"], fr["p_floor_gpa"], fr["slipping_lid"], fr["slipping_floor"], *(fr["momentum"][:2] / sim.body_mass(0) / v)))
            q = np.array(rows)
            end = q[-20:]
            lid, floor = end[:, :2] @ d / end[:, 4], end[:, 2:4] @ d / end[:, 5]
            slides, holds = (lid, -floor) if mu_lid < mu_floor else (-floor, lid)
            limit = min(mu_floor, mu_lid)
            across = np.abs(end[:, :2] @ np.array([-d[1], d[0]])).max() / end[:, 4].mean()
            self.say(f"floor {mu_floor}, lid {mu_lid}, {angle:g} deg: sliding wall {slides.mean() / limit:.4f} (from {slides.min() / limit:.4f} to {slides.max() / limit:.4f}) of mu x normal load, other wall "
                     f"{holds.mean() / limit:.4f}; block goes with {end[:, 8:] @ d @ np.ones(20) / 20:.3f} of the lid's speed; force across the way {across / limit:.1e}")
            np.testing.assert_allclose(slides / limit, 1.0, atol=LINE_SLIP)
            self.assertLess(abs(holds.mean() / limit - 1.0), 0.03)
            self.assertAlmostEqual((end[:, 8:] @ d).mean(), 0.0 if mu_lid < mu_floor else 1.0, delta=0.1)
            self.assertLess(across / limit, 0.01)
            self.assertLess(end[:, 7 if mu_lid < mu_floor else 6].max(), 0.5)
            self.assertLess((q[0, :2] @ d) / q[0, 4], 0.5 * limit)                             # it began below the limit
            way, own, still = sim.side_travel @ d / (sim.z_lid - sim.bed.z_floor), fr["bed_shear"] @ d, np.mean(layers[-20:], 0)
            self.say(f"  way / height {way:.4f}, shear of the block itself {own:.4f} (mu p / G = {limit * end[:, 4].mean() / lame(mat)[0]:.4f}); mean speed of the lowest and of the highest layer / lid {still[0]:.3f}, {still[-1]:.3f}")
            self.assertGreater(way, 0.005)
            self.assertLess(abs(own / (limit * end[:, 4].mean() / lame(mat)[0]) - 1.0), 0.5)   # the block swings a little; it does not go with the lid (or it goes as a whole)
            self.assertLess(np.abs(still - (0.0 if mu_lid < mu_floor else 1.0)).max(), 0.15)


def last_cell(h):
    """The largest shear stress (1 = yield) that the points in reach of the wall's nodes can hand over to them, lid or floor, whichever is less.  A linear program over the
    whole column (scipy, checked by hand on 2026-12-30 for 4 to 16 cells) gives the same numbers: 0.922 for a lid on a grid plane, 0.746 a quarter cell below one, 0.556 at 0.45."""
    n = max(1, int(np.rint(2.0 * h)))
    z, k = (np.arange(n) + 0.5) * h / n, np.arange(-3, int(math.ceil(h)) + 5)
    d = k[None, :] - z[:, None]
    a = np.abs(d)
    g = h / n * 4.0 * d * np.where(a < 0.5, 0.75 - a ** 2, np.where(a < 1.5, 0.5 * (1.5 - a) ** 2, 0.0))
    return min(np.abs(g[:, k + 0.5 > h].sum(1)).sum(), np.abs(g[:, k <= 0].sum(1)).sum())


class Yield(Case):
    def shear(self, sim, mat, mach, to):
        h, v = sim.z_lid - sim.bed.z_floor, mach * E.wave_speeds(mat)[0]
        push(sim, v, profile=True)
        start, rows = sim.frame()["remainder"], []
        sim.side_v = (v, 0.0)
        while sim.side_travel[0] / h < to:
            sim.run(40, 0.0)
            fr = sim.frame()
            rows.append((sim.side_travel[0] / h, fr["shear_lid_gpa"][0], -fr["shear_floor_gpa"][0], fr["p_lid_gpa"]))
        q = np.array(rows)
        return q, q[q[:, 0] > 0.75 * to].mean(0), fr, (fr["remainder"] - start) / fr["w_side"]

    def test_the_stress_levels_off_at_yield(self):
        """A soft layer between two hard ones that stick to the walls, sheared slowly: sigma_y / sqrt(3) (von Mises).  Yielding has no hardening and does not change the volume: in the end
        the flowing points are under a pressure and a shear.  Their normal stresses stay apart by +- tau^2 / G along and across the flow (an elastic strain that is carried along:
        with b = 1 + s / G the steady state of db/dt = L b + b L^T - 2 q s b gives s_xx = -s_zz = tau^2 / G), 0.0214 of the yield stress here.  The normal load falls, at the same height
        down to 10 / (4 M / K + 6) = 0.859 once all of the layer flows.
        A faster lid drives the stress higher (the grid passes momentum on: a viscosity of the numbers, not of the material)."""
        got, tau = {}, 0.3 / math.sqrt(3.0)
        for mach, to in ((0.0004, 0.06), (0.0025, 0.06)):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=10, soft=(3, 7, 0.3), mu_floor=10.0, mu_lid=10.0)
            first = sim.readings()["p_inside_gpa"]
            q, end, fr, left = self.shear(sim, mat, mach, to)
            got[mach] = end[1] / tau
            up = sim.points()[:, 2] * 8.0                                                      # cells
            s = np.mean([stress(np.eye(3) + F, mat) for F in sim.F.to_numpy()[np.abs(up - 5.0) < 0.5].astype(float)], 0)
            aside = np.abs(np.diag(s) - np.trace(s) / 3.0).max() / tau
            self.say(f"soft layer, lid sideways with {mach} of the wave speed: plateau {end[1] / tau:.4f} (lid), {end[2] / tau:.4f} (floor) of sigma_y / sqrt(3); in the middle of it {-s[0, 2] / tau if s[0, 2] < 0 else s[0, 2] / tau:.4f}, "
                     f"normal stresses apart by {aside:.4f} (by hand {tau / lame(mat)[0]:.4f}); normal load {q[-1, 3] / first:.4f} of the first; plastic {fr['d_plastic'] / fr['w_side']:.3f} of the work, left over {left:+.4f}")
            if mach < 0.001:
                self.assertLessEqual(max(abs(end[1] / tau - 1.0), abs(end[2] / tau - 1.0)), LINE_YIELD)
                self.assertLessEqual(abs(aside - tau / lame(mat)[0]), 0.25 * LINE_BULK)
                self.assertTrue(0.859 - LINE_BULK < q[-1, 3] / first < 0.95)
                self.assertLessEqual(abs(left), LINE_LEDGER)
        self.assertTrue(got[0.0004] < got[0.0025] < 1.03)                                      # (this line set after the first look)

    def test_a_plate_that_sticks_gives_way_in_its_last_cell(self):
        """Known limit, not a pass of the law: a block that yields right up to the plates levels off too low, because the walls hold only the nodes at their plane and the last cell
        hands over less than its stress.  The more so the farther the lid stands below a grid plane; more cells do not help.  (Lines of this test set after the first look.)"""
        for off in (0.0, -0.45):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=8, off=off, sigma_y=0.3, mu_floor=10.0, mu_lid=10.0)
            _, end, _, left = self.shear(sim, mat, 0.0025, 0.08)
            tau, low = 0.3 / math.sqrt(3.0), last_cell(8 + off)
            self.say(f"soft up to the plates, lid {off:+.2f} cell from a grid plane: plateau {end[1] / tau:.4f} of sigma_y / sqrt(3); what the last cell can hand over at rest {low:.4f}; left over {left:+.4f} of the work")
            self.assertTrue(low - 0.01 < end[1] / tau < low + 0.10)


class Roll(Case):
    def test_a_ball_rolls_between_the_plates(self):
        """A pressed ball that rolls goes with half the speed of the lid and turns with lid speed / height; it needs no force to go on, also over a whole cell of the grid."""
        mat = E.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, R, L = E.wave_speeds(mat)[0], 0.5, 1.5
        bed = E.bed_from_bodies([E.Sphere((0.75, 0.75, R), R, 0)], materials=(mat,), friction=((0.0,),), box_um=(L, L, 1.3), cells_per_um=10, lid_um=2 * R)
        sim = S.ShearEngine(bed, wall_touch_rule="local_gap", mu_floor=0.5, mu_lid=0.5)
        sim.run(round(0.02 / L / (0.002 * cp * sim.dt)), -0.002 * cp)
        sim.damping = 0.02
        sim.run(200, 0.0)
        sim.damping = 0.0
        sim.frame()                                                                            # the speeds set by hand below belong to a new frame
        h, v, st = sim.z_lid - bed.z_floor, 0.01 * cp, sim.state()
        mid = sim.body_centre(0)
        r = sim._around(sim.points() - mid) / L
        st["v"][:] = np.column_stack([0.5 * v + v / h * r[:, 2], 0.0 * r[:, 0], -v / h * r[:, 0]])
        st["C"][:] = 0.0
        st["C"][:, 0, 2], st["C"][:, 2, 0] = v / h, -v / h
        sim.set_state(st)
        sim.frame()
        sim.side_v = (v, 0.0)
        top = int(np.argmax(r[:, 0] ** 2 + r[:, 2] ** 2))
        way, turn, last, arm, pull = 0.0, 0.0, mid, r[top], []
        for _ in range(20):
            sim.run(50, 0.0)
            fr, c = sim.frame(), sim.body_centre(0)
            way, last = way + sim._around((c - last)[None])[0, 0] / L, c
            new = sim._around((sim.points()[top] - c)[None])[0] / L
            turn, arm = turn + math.atan2(new[0] * arm[2] - new[2] * arm[0], new[0] * arm[0] + new[2] * arm[2]), new
            pull.append((fr["shear_lid_gpa"][0] / fr["p_lid_gpa"], fr["shear_floor_gpa"][0] / fr["p_floor_gpa"]))
        lid = sim.side_travel[0]
        high = h * sim.inv_dx * (lid / (turn * h) - 1.0)
        self.say(f"ball, 10 cells wide, over {way * sim.inv_dx:.2f} cells: centre / lid {way / lid:.4f}, turn x height / way of the lid {turn * h / lid:.4f} (as if {high:+.2f} cell higher); force of the walls at most {np.abs(pull).max():.3f} of the load (mu 0.5), "
                 f"on average {np.mean(pull, 0)[0]:+.4f} (lid), {np.mean(pull, 0)[1]:+.4f} (floor)")
        self.assertGreater(way * sim.inv_dx, 0.9)
        self.assertLess(abs(fr["bed_shear"][0] / turn - 1.0), 0.05)                            # a rolling ball is sheared, for the record, by its turn
        self.assertLessEqual(abs(way / lid - 0.5), 0.01)
        self.assertLessEqual(abs(high), LINE_ROLL_CELLS)


# ---------------------------------------------------------------------------
# Six spheres
# ---------------------------------------------------------------------------

RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap")


def exchanged(bed):
    """The same bed with x and y exchanged."""
    from dataclasses import replace
    q = [1, 0, 2]
    return replace(bed, x=bed.x[:, q], v=bed.v[:, q], C=bed.C[:, q][:, :, q], mx=bed.mx[:, q], body_accel=bed.body_accel[:, q])


class Same(Case):
    def test_without_friction_it_is_the_engine(self):
        """Pressed bed of six spheres, three bodies at a node, both touch rules, both transfers, the account of stops: every number."""
        cp, _ = E.wave_speeds(E.material_se())
        for rules in (dict(RULES, book_stops=True, damping=1e-4), dict(transfer="double"), dict(RULES, transfer="double")):
            ends = []
            for make, side in ((E.Engine, None), (S.ShearEngine, (0.0, 0.0)), (S.ShearEngine, (0.05 * cp, 0.02 * cp))):
                E.start("cpu", threads=1)
                sim = make(T.little_bed(E), **rules)
                if side is not None:
                    self.assertEqual((sim.mu_floor, sim.mu_lid), (0.0, 0.0))
                    sim.side_v = side
                sim.run(60, -0.05 * cp)
                fr = sim.frame()
                ends.append((sim.state(), fr, sim.readings()))
            self.assertGreater(ends[0][1]["p_lid_gpa"], 0.0)
            self.assertGreater(ends[0][1]["nodes_three_or_more"], 0)
            for st, fr, rd in ends[1:]:
                for a, b in ((ends[0][0], st), (ends[0][1], fr), (ends[0][2], rd)):
                    for k in a:
                        n = len(a[k]) if k in ("host", "sums", "frame") else None              # ours are longer: the sideways entries stand behind
                        self.assertTrue(np.array_equal(np.asarray(a[k]), np.asarray(b[k])[:n] if n else np.asarray(b[k]), equal_nan=True), k)
                self.assertEqual(max(np.abs(fr["shear_lid_gpa"]).max(), np.abs(fr["shear_floor_gpa"]).max(), fr["w_side"], fr["d_rub"]), 0.0)
            self.say(f"{rules}: {len(ends) - 1} runs equal to the engine's, bit for bit")

    def test_the_new_lines_alone_do_not_change_it(self):
        """The friction compiled in, with a coefficient of 1e-30: the compiler may order the float32 sums anew, so this one has a line and not 'bit for bit'."""
        cp, _ = E.wave_speeds(E.material_se())
        ends = []
        for mu in (0.0, 1e-30):
            E.start("cpu", threads=1)
            sim = S.ShearEngine(T.little_bed(E), mu_floor=mu, mu_lid=mu, **RULES)
            sim.run(60, -0.05 * cp)
            ends.append(sim.state())
        off = {k: float(np.abs(np.asarray(ends[0][k], float) - np.asarray(ends[1][k], float)).max()) for k in ("x", "v", "F")}
        self.say(f"friction compiled in, coefficient 1e-30: largest difference of places {off['x']:.1e} (box), speeds {off['v'] / (0.05 * cp):.1e} (lid), strain {off['F']:.1e}")
        self.assertLessEqual(max(off["x"], off["v"] / (0.05 * cp), off["F"]), 1e-6)


class Parallel(Case):
    def test_loops_written_for_many_threads(self):
        """The loops as they are compiled for several threads or a card (additions one at a time), still run by one thread: the same to rounding."""
        cp, ends = E.wave_speeds(E.material_se())[0], []
        for one in (True, False):
            E.start("cpu", threads=1)
            with S.names_in_engine(_one_thread=lambda: one):
                sim = S.ShearEngine(T.little_bed(E), mu_floor=0.3, mu_lid=0.3, book_stops=True, **RULES)
            self.assertEqual((sim.serial, sim.ns.serial), (one, one))
            sim.side_v = (0.05 * cp, 0.0)
            sim.run(60, -0.05 * cp)
            ends.append((sim.state(), sim.frame()))
        (a, fa), (b, fb) = ends
        off = max(np.abs(a["v"] - b["v"]).max() / (0.05 * cp), np.abs(a["x"] - b["x"]).max())
        pull = abs(fa["shear_lid_gpa"][0] / fb["shear_lid_gpa"][0] - 1.0)
        self.say(f"loops for many threads, run by one: speeds and places differ by {off:.1e}, force of the lid by {pull:.1e}, account of the walls by {abs(fa['d_rub'] / fb['d_rub'] - 1.0):.1e}")
        self.assertLessEqual(max(off, pull, abs(fa["d_rub"] / fb["d_rub"] - 1.0)), 1e-4)


class Bed(Case):
    def go(self, bed, side, mu=0.3, steps=120, **kw):
        cp, _ = E.wave_speeds(E.material_se())
        sim = S.ShearEngine(bed, mu_floor=mu, mu_lid=mu, **{**RULES, **kw})
        sim.side_v, frames = (side[0] * 0.05 * cp, side[1] * 0.05 * cp), []
        for _ in range(steps // 20):
            sim.run(20, -0.05 * cp)
            frames.append(sim.frame())
        return sim, frames

    def test_x_and_y_are_alike(self):
        cp, _ = E.wave_speeds(E.material_se())
        sim, fa = self.go(T.little_bed(E), (1.0, 0.0))
        a = sim.state()
        E.start("cpu", threads=1)
        sim, fb = self.go(exchanged(T.little_bed(E)), (0.0, 1.0))
        b, q = sim.state(), [1, 0, 2]
        dv = np.abs(a["v"] - b["v"][:, q]).max() / (0.05 * cp)
        dx = np.abs(a["x"] - b["x"][:, q])
        dx[:, :2] -= np.round(dx[:, :2])
        f = [np.array([w["shear_lid_gpa"], w["shear_floor_gpa"]]) for w in (fa[-1], fb[-1])]
        big = np.abs(f[0]).max()
        self.say(f"x and y exchanged: speeds differ by {dv:.1e} of the lid's, places by {np.abs(dx).max() * 18:.1e} cells, wall forces by {np.abs(f[0] - f[1][:, ::-1]).max() / big:.1e}; "
                 f"force of the lid {1e3 * f[0][0]} MPa, of the floor {1e3 * f[0][1]} MPa under {1e3 * fa[-1]['p_lid_gpa']:.1f} MPa")
        self.assertLessEqual(dv, LINE_AXES)
        self.assertLessEqual(np.abs(f[0] - f[1][:, ::-1]).max() / big, 10 * LINE_AXES)
        self.assertGreater(f[0][0][0], 0.1 * 0.3 * fa[-1]["p_lid_gpa"])                        # the lid does pull the bed along x

    def test_momentum_and_energy(self):
        """Sideways momentum = impulses of the two walls; what stands in no account is as small a part of the work as in the engine without friction."""
        left = {}
        for mu in (0.0, 0.3):
            E.start("cpu", threads=1)
            sim, frames = self.go(T.little_bed(E), (0.8, 0.6), mu=mu, book_stops=True)
            fr = frames[-1]
            work = fr["w_lid"] + fr["w_side"]
            left[mu] = fr["remainder"] / work
            if mu:
                got = sum((w["shear_lid_gpa"] + w["shear_floor_gpa"]) for w in frames) * 20 * sim.dt * sim.ly
                size = sum(np.abs(w["shear_lid_gpa"]).max() for w in frames) * 20 * sim.dt * sim.ly
                self.assertLessEqual(np.abs(fr["momentum"][:2] - got).max() / size, LINE_MOMENTUM)
                self.say(f"momentum left over {np.abs(fr['momentum'][:2] - got).max() / size:.1e}; work of the lid: down {fr['w_lid'] / work:.3f}, sideways {fr['w_side'] / work:.3f}; rubbed at the walls {fr['d_rub'] / work:.3f}")
                self.assertGreater(min(fr["w_side"], fr["d_rub"]) / work, 0.02)
                low = min(np.diff([0.0] + [w["d_rub"] for w in frames]))
                self.assertGreaterEqual(low, 0.0)                                              # friction never gives energy
        self.say(f"left over / work: without friction {left[0.0]:+.4f}, with friction and shear {left[0.3]:+.4f}")
        self.assertLessEqual(abs(left[0.3]), 2.0 * abs(left[0.0]) + LINE_LEDGER)

    def test_saved_and_gone_on(self):
        """Half of the run, a state on the disk, a new engine, other colours for the bodies: the same as in one go, bit for bit.  A state with other walls is refused."""
        cp, _ = E.wave_speeds(E.material_se())
        with tempfile.TemporaryDirectory() as d:
            ends = []
            for cut in (False, True):
                E.start("cpu", threads=1)
                make = lambda mu=0.3: S.ShearEngine(T.little_bed(E), mu_floor=mu, mu_lid=0.2, **RULES)
                sim = make()
                for i in range(4):
                    sim.side_v = (0.03 * cp, -0.01 * cp)
                    sim.run(15 if i == 1 else 20, -0.05 * cp)
                    if i == 1:                                                                 # in the middle of a frame
                        if cut:
                            sim.save(Path(d) / "s.npz")
                            E.start("cpu", threads=1)
                            sim = make()
                            sim.side_v = (0.03 * cp, -0.01 * cp)
                            self.assertEqual(sim.load(Path(d) / "s.npz"), {})
                            sim.set_state(dict(sim.state(), colour=np.array([0, 4, 1, 5, 3, 2], dtype=np.int32)))
                        sim.run(5, -0.05 * cp)
                    fr = sim.frame()
                ends.append((sim.state(), fr))
            for a, b in zip(*ends):
                self.assertEqual(sorted(a), sorted(b))
                for k in a:
                    self.assertEqual(np.array_equal(np.asarray(a[k]), np.asarray(b[k])), k != "colour", k)
            self.assertGreater(np.abs(ends[0][0]["host"][5:]).min(), 0.0)
            with self.assertRaisesRegex(E.Refused, "mu_floor"):
                make(0.31).load(Path(d) / "s.npz")
            plain = E.Engine(T.little_bed(E), **RULES)
            plain.run(5, -0.05 * cp)
            plain.save(Path(d) / "e.npz")
            with self.assertRaisesRegex(E.Refused, "mu_lid"):
                make().load(Path(d) / "e.npz")
            sim = make()
            sim.side_v = (0.03 * cp, 0.0)
            sim.run(20, -0.05 * cp)
            self.assertEqual(sorted(sim.load(Path(d) / "e.npz", allow_change="test")), ["mu_floor", "mu_lid", "shear_code_sha256", "side"])
            self.assertEqual((sim.frame()["w_side"], *sim.side_travel), (0.0, 0.0, 0.0))        # nothing sideways in a state of the engine itself


class PartCover(Case):
    def test_a_standing_lid_lets_go_at_nodes_it_covers_in_part(self):
        """A property of the engine's wall rule 'none', not of the friction: at a node with share c < 1 only the part c of the upward speed is taken away in a step, so the
        node keeps creeping up until it carries nothing.  Load and friction are then left to the first plane that is covered whole, 0.5 to 1.5 cells above the lid.
        Rule 'local_gap' holds every node covered at all.  Load that is left against the column model."""
        for wall, off, steps in (("local_gap", 0.0, 400), ("local_gap", 0.45, 400), ("local_gap", -0.45, 400), ("none", 0.45, 400), ("none", 0.25, 800), ("none", 0.0, 1600)):
            E.start("cpu", threads=1)
            sim, mat, e = pressed(cells=8, off=off, wall=wall, settle=0, mu_floor=0.3, mu_lid=0.3)
            sim.damping = 0.05 if wall == "local_gap" else 0.0
            sim.run(steps, 0.0)
            sim.damping = 0.0                                                                  # a damped step also takes 1 / (1 + c) off the load that a wall is seen to carry
            sim.frame()
            sim.run(100, 0.0)
            fr = sim.frame()
            nq = sim.ns.n_q[None]
            k = sim.ns.q_at.to_numpy()[:nq] % sim.nz - sim.k_floor
            j = np.bincount(np.maximum(k, 0), np.add.reduceat(sim.ns.b_lid.to_numpy()[: sim.ns.n_b[None]], sim.ns.q_b0.to_numpy()[:nq]), 13)
            first = next(q for q in range(20) if (q + 0.5 > 8 + off if wall == "local_gap" else q - 0.5 >= 8 + off))
            low, kept = j[:first].sum() / j.sum(), fr["p_lid_gpa"] / 0.1
            model = column_model(8 + off, sim.n_pts // 36, (lambda q: q + 0.5 > 8 + off) if wall == "local_gap" else (lambda q: q - 0.5 >= 8 + off), pressed=True)
            row = f"{wall}, lid {off:+.2f} cell from a grid plane: {kept:.4f} of the load is left, column model {model:.4f}; first plane that holds {first - 8 - off:+.2f} cell from the lid, {low:.4f} of the load below it"
            self.say(row)
            self.assertLessEqual(abs(kept - model), 0.02, row)
            self.assertLess(low, 0.02 if wall == "local_gap" else 0.1, row)


# ---------------------------------------------------------------------------
# The lid program
# ---------------------------------------------------------------------------

class FakeBed:
    """A spring under the lid: load = stiffness x way below 0.9 of the height; enough for the lid program, which sees only heights and loads."""
    def __init__(self, side, tired=0.0, **program):
        """tired: part of its stiffness that the spring loses in every frame of the hold (then the lid has to follow downwards)."""
        self.side_program, self.side_v, self.dt, self.tired, self.stiff = side, None, 0.01, tired, 2.0
        self.p = dict(target_gpa=0.3, v_wall=0.02, dt=self.dt, z_lid0=2.0, z_floor=1.0, dx=0.05, solid_volume=0.4, box_area=1.0, hold_steps=100, max_unload_steps=5000, detach_confirm_steps=40, detach_rest_steps=40)
        self.p.update(program)

    def load(self, z):
        return max(0.0, self.stiff * (1.9 - z))

    def go(self, sch, z, frames=10 ** 6):
        rows = []
        while sch.status is None and len(rows) < frames:
            phase, (n, v) = sch.phase, sch.plan()
            loads, way = [], np.zeros(2)
            for _ in range(n):
                new = sch.move(z, v)
                rows_v = (z - new) / self.dt
                way += np.array(self.side_v) * self.dt
                z = new
                loads.append(self.load(z))
            rows.append(dict(phase=phase, n=n, v=v, z=z, down=rows_v, side=self.side_v, way=way, load=np.mean(loads), shearing=sch.shearing))
            sch.update(z, float(np.mean(loads)), float(np.max(loads)))
            self.stiff *= 1.0 - self.tired * (phase == "hold")
        return rows, z


class Program(unittest.TestCase):
    def test_sideways_with_the_press(self):
        fake = FakeBed(S.SideProgram(with_press=1.5, angle_deg=90.0), tired=0.02)
        sch = S.ShearSchedule(fake, **fake.p)
        rows, _ = fake.go(sch, 2.0)
        self.assertEqual(sch.status, "OK")
        self.assertEqual({r["phase"] for r in rows}, {"load", "hold", "unload"})
        for r in rows:
            want = 1.5 * r["down"] if r["phase"] == "load" else 0.0
            np.testing.assert_allclose(r["side"], (0.0, want), atol=1e-12)
        self.assertGreater(len({round(r["down"], 6) for r in rows if r["phase"] == "load"}), 1)          # fast and slow part, the same ratio
        self.assertGreater(max(r["down"] for r in rows if r["phase"] == "hold"), 0.0)                    # in the hold the lid sinks too, and does not go sideways

    def test_shear_after_the_target(self):
        for keep in ("height", "load"):
            fake = FakeBed(S.SideProgram(after=0.3, after_speed=2.0, keep=keep), stop_after="hold")
            sch = S.ShearSchedule(fake, **fake.p)
            rows, z = fake.go(sch, 2.0)
            on = [r for r in rows if r["shearing"]]
            way = sum(r["way"][0] for r in rows)
            self.assertEqual(sch.status, "OK")
            self.assertEqual({r["phase"] for r in on}, {"hold"})
            self.assertAlmostEqual(way / (z - 1.0), 0.3, delta=2.0 * 0.02 * 0.01 / (z - 1.0) + 1e-3)       # one step, and what the hold afterwards does to the height
            self.assertEqual(sum(r["n"] for r in rows if r["phase"] == "hold" and not r["shearing"]), 100)  # the hold keeps its length
            self.assertTrue(all(r["way"][0] == 0.0 for r in rows if not r["shearing"]))
            if keep == "height":
                self.assertEqual(max(abs(r["v"]) for r in on), 0.0)
            else:
                self.assertTrue(any(r["v"] != 0.0 for r in on))
                self.assertLess(abs(on[-1]["load"] / 0.3 - 1.0), 0.02)
            #  from a note in the middle of the shear, and from a bed that was only pressed and held
            fake2 = FakeBed(fake.side_program, stop_after="hold")
            half = S.ShearSchedule(fake2, **fake2.p)
            first, z1 = fake2.go(half, 2.0, frames=len(rows) - len(on) // 2 - 6)
            again = S.ShearSchedule(fake2, **fake2.p)
            again.restore(json.loads(json.dumps(half.dump())))
            rest, z2 = fake2.go(again, z1)
            self.assertEqual((len(first) + len(rest), z2, again.s), (len(rows), z, sch.s))
            fake3 = FakeBed(S.SideProgram(), stop_after="hold")
            flat = S.ShearSchedule(fake3, **fake3.p)
            _, z3 = fake3.go(flat, 2.0)
            later = S.ShearSchedule(fake, **fake.p)
            later.restore(dict(flat.dump()))
            self.assertIsNone(later.status)
            more, z4 = fake.go(later, z3)
            self.assertAlmostEqual(sum(r["way"][0] for r in more) / (z4 - 1.0), 0.3, delta=1e-2)
        with self.assertRaisesRegex(E.Refused, "SHEAR_AFTER_NEEDS_HOLD"):
            S.ShearSchedule(fake, **dict(fake.p, hold_steps=0))

    def test_without_a_program_it_is_the_engines(self):
        fake = FakeBed(S.SideProgram())
        ours, theirs = S.ShearSchedule(fake, **fake.p), E.LidSchedule(**fake.p)
        z = q = 2.0
        while ours.status is None:
            self.assertEqual(ours.plan(), theirs.plan())
            n, v = ours.plan()
            for _ in range(n):
                z, q = ours.move(z, v), theirs.move(q, v)
            self.assertEqual((z, fake.side_v), (q, (0.0, 0.0)))
            for s in (ours, theirs):
                s.update(z, fake.load(z), fake.load(z))
        self.assertEqual(theirs.status, "OK")

    def test_what_is_refused(self):
        for bad in (dict(keep="both"), dict(after=-0.1), dict(with_press=float("nan")), dict(after_speed=0.0)):
            with self.assertRaises(ValueError):
                S.SideProgram(**bad)
        np.testing.assert_allclose(S.SideProgram(angle_deg=180.0).direction, (-1.0, 0.0))
        np.testing.assert_allclose(S.SideProgram(angle_deg=45.0).direction, (math.sqrt(0.5),) * 2)

    def test_the_command_line_hands_everything_on(self):
        got, bed = {}, ["--cells", "5", "--lx", "3", "--ly", "3", "--lz", "4.5", "--d-am", "2", "--n-am", "2", "--threads", "1", "--touch", "local_gap"]

        def run(bed, out, **kw):
            got.update(kw, n=len(bed.x))
            return dict(parts=[dict(run="a", part=1, status="OK", go_on_from=None, schedule={}, wall_s=0.0, s_per_step=0.0)], exit_code=0)
        with mock.patch.object(S, "run_bed", run), redirect_stdout(io.StringIO()):
            code = S.main(["RUN", "--name", "a", "--out", "nowhere", *bed, "--wall-touch", "local_gap", "--mu-floor", "0.2", "--mu-lid", "0.3", "--shear-with-press", "0.5", "--shear-after", "0.1",
                           "--shear-after-speed", "2", "--shear-keep", "height", "--shear-angle", "90", "--target-gpa", "0.25"])
        self.assertEqual((code, got["mu_floor"], got["mu_lid"], got["target_gpa"], got["engine_options"]["wall_touch_rule"]), (0, 0.2, 0.3, 0.25, "local_gap"))
        self.assertEqual(got["side"], S.SideProgram(0.5, 0.1, 2.0, "height", 90.0))
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
            code = S.main(["RUN", "--name", "a", "--out", d, *bed, "--wall-touch", "none", "--mu-lid", "0.3", "--damp-hold", "0.05"])
            self.assertEqual((code, os.listdir(d)), (2, []))
        self.assertIn("RUBBING_WALLS_NEED_LOCAL_GAP", err.getvalue())

    def block(self):
        mat, w, h = E.Material("SE", 22.06, 0.36, 0.3, 1.0), 3.0 / 8.0, 1.1                    # the lid starts 0.1 um above the block: the lid program wants pores to close
        bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (w, w, 1.0), 0)], materials=(mat,), friction=((0.0,),), box_um=(w, w, h + 0.5), cells_per_um=8, lid_um=h)
        bed.info.update(cells_per_d_se=8, d_se_um=1.0)
        return bed, h

    def test_without_friction_the_run_is_the_engines(self):
        """The whole way through run_bed, load and hold: every number of every frame."""
        rows = []
        for run in (S.ENGINE_RUN_BED, S.run_bed):
            E.start("cpu", threads=1)
            with tempfile.TemporaryDirectory() as d:
                r = run(self.block()[0], d, name="a", target_gpa=0.2, platen_mach=0.01, hold_steps=40, damp_hold=0.05, engine_options=dict(RULES), state_every_steps=0)
            self.assertEqual(r["status"], "OK")
            rows.append(r["frames"])
        self.assertEqual(len(rows[0]), len(rows[1]))
        self.assertEqual({r["phase"] for r in rows[0]}, {"load", "hold"})
        for a, b in zip(*rows):
            self.assertEqual({k: b[k] for k in a}, a)
            self.assertEqual((b["side_travel_um"], b["w_side"], b["d_rub"]), ([0.0, 0.0], 0.0, 0.0))

    def test_a_block_on_the_disk(self):
        """run_bed of the engine with our classes: files, states, going on after a stop."""
        E.start("cpu", threads=1)
        bed, h = self.block()
        ask = dict(target_gpa=0.2, platen_mach=0.01, hold_steps=40, damp_hold=0.05, engine_options=dict(RULES), mu_floor=0.5, mu_lid=0.5, side=S.SideProgram(with_press=0.5, after=0.02, keep="load"), state_every_steps=0)
        with tempfile.TemporaryDirectory() as d:
            whole = S.run_bed(bed, d, name="whole", **ask)
            self.assertEqual((whole["status"], whole["exit_code"]), ("OK", 0))
            self.assertIn("lid 0.5", whole["walls"])
            last = whole["parts"][-1]
            self.assertEqual(last["settings"]["side"]["after"], 0.02)
            self.assertTrue(last["schedule"]["sheared"])
            self.assertAlmostEqual(last["schedule"]["shear_after"], 0.02, delta=1e-3)
            rows = whole["frames"]
            load = [r for r in rows if r["phase"] == "load"]
            hold = [r for r in rows if r["phase"] == "hold"]
            z0 = h
            self.assertAlmostEqual(load[-1]["side_travel_um"][0], 0.5 * (z0 - load[-1]["lid_height_um"]), delta=1e-6)
            self.assertGreater(hold[-1]["side_travel_um"][0], load[-1]["side_travel_um"][0] + 0.019 * hold[-1]["lid_height_um"])
            self.assertEqual(hold[-1]["side_v"], [0.0, 0.0])
            cut = len(load) + 3
            S.run_bed(bed, d, name="parts", max_frames=cut, **ask)
            state = json.loads((Path(d) / "parts.json").read_text())["go_on_from"]
            S.run_bed(bed, d, name="parts", resume=Path(d) / state, **ask)
            again = E.read_frames(Path(d) / "parts.json")
            self.assertEqual(json.loads(json.dumps(rows)), again)
            with self.assertRaisesRegex(E.Refused, "side"):
                S.run_bed(bed, d, name="other", resume=Path(d) / state, **dict(ask, side=S.SideProgram(with_press=0.4, after=0.02)))
            self.say = print
            print(f"\n  [Program] block on the disk: {len(rows)} frames, shear stress at the end of the shear {max(r['shear_lid_gpa'][0] for r in hold):.4f} GPa under {hold[0]['p_lid_gpa']:.3f}", end="")
        self.assertIs(E.run_bed, S.ENGINE_RUN_BED)
        self.assertIs(E.Engine, S.ShearEngine.__mro__[1])


class Guard(unittest.TestCase):
    def test_the_engine_is_the_one_this_was_written_on(self):
        self.assertEqual(E.CODE_SHA256, ENGINE_SHA256)


# ---------------------------------------------------------------------------
# Broken on purpose
# ---------------------------------------------------------------------------

MUTANTS = {
    # name: (text, text instead of it, tests that must go red)
    "lid speed left out of the slip": ("ti.f64(self.mu_lid) * j, self.side[None])", "ti.f64(self.mu_lid) * j, 0.0 * self.side[None])", "NodeLaw.test_one_body_by_hand Shear Roll"),
    "load of the whole node, not the body's own": ("ti.f64(self.mu_floor) * j, ti.Vector", "ti.f64(self.mu_floor) * (j + self.b_floor[b ^ 1]), ti.Vector", "NodeLaw.test_two_bodies_and_a_floor_by_hand"),
    "impulse of the earlier sweeps forgotten": ("want = t[b] + m * (v_wall - v) ", "want = m * (v_wall - v) ", "NodeLaw.test_two_bodies_and_a_floor_by_hand NodeLaw.test_random_nodes_obey_the_law"),
    "floor and lid coefficients exchanged": ("self.mu_floor, self.mu_lid = float(mu_floor), float(mu_lid)\n        self.rough", "self.mu_floor, self.mu_lid = float(mu_lid), float(mu_floor)\n        self.rough", "SlipLimit"),
    "x and y limited one by one": ("        if size > bound:\n            want *= bound / size\n", "        want = ti.max(-bound, ti.min(bound, want)) + 0.0 * size\n", "SlipLimit"),
    "friction multiplied by the share once more": ("ti.f64(self.mu_lid) * j, self.side[None])", "share * ti.f64(self.mu_lid) * j, self.side[None])", "NodeLaw.test_one_body_by_hand"),
    "a tenth of the sideways work of the lid left out": ("self.s_side[None] += tl.dot(w)", "self.s_side[None] += 0.9 * tl.dot(w)", "Yield.test_the_stress_levels_off_at_yield"),
    "rubbing at the floor booked with the wrong sign": ("tl.dot(w - v) - tf.dot(v)", "tl.dot(w - v) + tf.dot(v)", "Brake"),
    "stops at the walls sideways not booked": ("self.s_stop[None] += 0.5 * (tf + tl).dot(", "self.s_stop[None] += 0.0 * (tf + tl).dot(", "NodeLaw.test_the_books_balance_at_a_node"),
    "force of the floor not written down": ("self.f_floor_x[None] += self.ns.s_tfloor[None][0]", "self.f_floor_x[None] += 0.0 * self.ns.s_tfloor[None][0]", "Brake"),
    "a thousandth of the impulse does not reach the body": ("        dv = (want - t[b]) / m\n        t[b] = want", "        dv = 0.999 * (want - t[b]) / m\n        t[b] = want", "Brake"),
    "sideways speed of the lid along y lost": ("self.ns.side[None] = self._side_told = side", "self._side_told = side\n            self.ns.side[None] = (side[0], 0.0)", "Bed.test_x_and_y_are_alike"),
    "damping goes on": ("self.damping = 0.0 if self.rough and any(side) else damping", "self.damping = damping", "Damping"),
    "way of the lid not saved": ("out[\"host\"], self.side_travel, self.bed_shear", "out[\"host\"], 0.0 * self.side_travel, self.bed_shear", "Bed.test_saved_and_gone_on"),
    "E's text repeated with a slip": ("closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and floor == 0 and share == 0.0)", "closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and share == 0.0)", "Same.test_without_friction_it_is_the_engine"),
    "ratio of the lid program taken from the plan of the hold too": ("if self.phase == \"load\" else 0.0", "if self.phase != \"unload\" else 0.0", "Program.test_sideways_with_the_press"),
    "steps of the shear count as hold": ("        self.s[\"sheared\"] = self._left() <= 1e-6 * self.v_side * self.p[\"dt\"]\n\n    def restore", "        self.s[\"hold\"] += 1\n        self.s[\"sheared\"] = self._left() <= 1e-6 * self.v_side * self.p[\"dt\"]\n\n    def restore", "Program.test_shear_after_the_target"),
}


def mutants(names):
    """Each change in a copy of the program, the named tests in a process of their own.  Right = every named test fails."""
    text, bad = Path(S.__file__).read_text(), 0
    for name, (a, b, tests) in MUTANTS.items():
        if names and not any(q in name for q in names):
            continue
        if text.count(a) != 1:
            print(f"NOT FOUND ONCE ({text.count(a)}): {name}")
            bad += 1
            continue
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "suyoung_3d_shear_dev.py"
            file.write_text(text.replace(a, b))
            for test in tests.split():
                r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), test], env=dict(os.environ, SHEAR_DEV=str(file), SUYOUNG_SCRIPTS=str(Path(E.__file__).parent)), capture_output=True, text=True)
                why = [q for q in r.stderr.splitlines() if re.match(r"(\w+\.)*\w*(Error|Exception|Refused|EngineStop)\b", q)]
                red = r.returncode != 0 and re.search(r"FAILED \(failures=\d+\)", r.stderr) is not None        # a wrong number, not a crash
                bad += not red
                size = re.search(r"Max absolute difference: \S+", r.stderr)
                print(f"{'red' if red else 'NOT RED'}: {name}: {test}: {why[0][:230] if why else r.stderr[-300:]}{size.group(0) if size else ''}", flush=True)
    return 1 if bad else 0


def main():
    if "--mutants" in sys.argv:
        return mutants(sys.argv[sys.argv.index("--mutants") + 1:])
    try:
        unittest.main(argv=[a for a in sys.argv])
    finally:
        print("seconds (first run: with compilation):", ", ".join(f"{n} {s:.1f}" for s, n in sorted(SECONDS, reverse=True)[:14]), f"; all {sum(s for s, _ in SECONDS):.0f}")


if __name__ == "__main__":
    sys.exit(main())
