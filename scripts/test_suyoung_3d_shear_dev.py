#!/usr/bin/env python3
"""Tests of suyoung_3d_shear_dev.py (rubbing floor and lid, lid that also moves sideways, plates between walls and bed).  DEVELOPMENT_DATA_ONLY, physics_result false.

The lines below were fixed before the first run (where something was chosen after a look, the test says so).  Everything on ONE CPU thread.  A block here fills the periodic box sideways (3 x 3 cells): it has no free
side, so its shear is the same everywhere but for the last cell at floor and lid (column_model below says how much that cell matters).

  NodeLaw    one grid node: hand cases, two bodies and a wall, random nodes against the law (written apart from the solver), no energy from friction,
             the energy books of a node add up; a wall without friction is never at its limit
  Same       both coefficients 0: every number of the state and of the frame is that of the engine, bit for bit; also when the lid moves sideways.
             The programs of the lid from before the path: every number is that of the tool of then (from the history of the repository)
  Brake      a pressed block is pushed sideways: it brakes with (mu_floor + mu_lid) x normal force / mass and stops; momentum; energy
  Shear      a block that sticks to both walls: stress = G x shear, and it stays when the lid stands still; both touch rules, four places of the lid between
             two grid planes
  Damping    in a stage it takes vertical speed only: a bed that goes with the lid is not slowed, vertical ringing dies as fast with as without the
             sideways motion; a block at rest loses nothing
  SlipLimit  small mu: the force levels off at mu x normal force, at the wall with the smaller mu; any direction
  Yield      large mu: the stress levels off at yield stress / sqrt(3), the normal stress falls to its bulk part; energy
  Roll       a ball between the plates rolls: half the speed of the lid
  Bed        six spheres: along x and along y the same with the axes exchanged; momentum; energy as good as without shear; saved and gone on bit for bit,
             also with other colours
  Parallel   the loops as written for several threads, run by one thread
  PartCover  what the engine's lid does at nodes it covers in part (rule 'none')
  Program    the sideways program of the lid with a spring in place of the points (no Taichi), then a block through run_bed and the command line
  Stages     load, stage A, load, stage B with a spring in place of the points: the arms differ by the shear and by nothing else; cut anywhere; the servo; what is refused
  StagesOnDisk   the same through run_bed: a block, cut in the middle of a frame, and an arm that branches off; two balls between plates
  Plates     thin plates between walls and bed: no part of the bed in any reading; loads by grain against the momentum of the grains; the shear reaches a solid
             block at 300 MPa (and does not without them)
  Layer      a flat layer of one grain: pressed by load it rests at the right height, pressed by height the force jumps at half a cell (known property)
  Book       two grains pressed and sheared with the damping of run_bed: the book of work closes

  python test_suyoung_3d_shear_dev.py                    all
  python test_suyoung_3d_shear_dev.py NodeLaw Brake      chosen classes
  python test_suyoung_3d_shear_dev.py --mutants [name]   breaks the program on purpose, one change at a time: the named test must go red
$SHEAR_DEV: another file in place of suyoung_3d_shear_dev.py.  $SUYOUNG_SCRIPTS: folder of the engine, when it is not above this file.
"""
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import hashlib
import importlib.util
import io
import itertools
import json
import math
import os
from pathlib import Path
import re
import signal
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
LINE_SUM = 1e-6               # shear received against the sum of way / height, step by step
LINE_COAST = 1e-6             # a bed that goes sideways with the lid: part of its speed that 240 damped steps take
LINE_RING = 0.01              # struck block: difference of its vertical motion with and without sideways motion / first swing
LINE_REST = 1e-4              # what damping takes from a block at rest in 400 steps / elastic energy
LINE_READ = 1e-6              # readings between the plates against plain numpy
LINE_FLAT = 5e-3              # flat layers under 300 MPa between plates: pressure read inside / 300 - 1; part of AM in it, difference (2e-3 before the first look; rows 0.56 cell high count as cubes)
LINE_HANDED = 1e-4            # what the plates hand to a grain against the change of its momentum / impulse of the lid
LINE_PLATE = 0.10             # solid block between plates: its shear / what the lid made of it - 1
LINE_HEIGHT = 0.02            # flat layer pressed by load: resting height against the exact one, cells
ENGINE_SHA256 = "4ba7bd102d4f0c7c94b6cf37213822f9fa0dfd1021606f8c2d394b83f629414d"       # the engine this layer was written on (its solve and wall_update are repeated here)
BEFORE_SHA256 = "2a12ae9ad8ba86bb2d2cbeaeafd19593c642e36535330c2d7f9074db77e6455d"       # this tool before path, plates and the damping of vertical speed alone


def module(name="shear_dev_under_test", path=None):
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, path or Path(os.environ.get("SHEAR_DEV", HERE / "suyoung_3d_shear_dev.py")))
        sys.modules[name] = mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    return sys.modules[name]


S = module()
E = S.E
import test_suyoung_3d_engine_v2 as T  # noqa: E402  (its made-up nodes and its bed of six spheres)

SECONDS = []


def tool_before():
    """The tool of then, from the history of the repository that the engine lies in; None where there is none."""
    path, git = "scripts/suyoung_3d_shear_dev.py", lambda *a: subprocess.run(["git", "-C", str(Path(E.__file__).resolve().parents[1]), *a], capture_output=True).stdout
    for commit in git("log", "--format=%H", "--", path).decode().split():
        text = git("show", f"{commit}:{path}")
        if hashlib.sha256(text).hexdigest() == BEFORE_SHA256:
            with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, SUYOUNG_SCRIPTS=str(Path(E.__file__).parent)):
                (Path(d) / "before.py").write_bytes(text)
                return module("shear_dev_before", Path(d) / "before.py")
    return None


class Case(unittest.TestCase):
    def setUp(self):
        E.start("cpu", threads=1)
        t0 = time.process_time()                                                               # seconds of the processor: this machine has other work
        self.addCleanup(lambda: SECONDS.append((time.process_time() - t0, self.id().split(".", 1)[1])))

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

    def test_a_wall_without_friction_is_never_at_its_limit(self):
        """Second reader: floor without friction under a lid with it: all of the floor counted as slipping.  First reader: friction that only just ends the slip is at its limit, though nothing
        slips.  So the number is called what it is, and a wall without friction has none."""
        for mu_floor, mu_lid, node, want in ((0.0, 0.5, dict(m=[1.0], v=[[0.5, 0.0, -1.0]], n=[], mu=[], allow=[], floor=[0.0]), (0.0, 0.0)),
                                             (0.5, 0.0, dict(m=[1.0], v=[[0.0, 0.0, 1.0]], n=[], mu=[], allow=[], lid=(1.0, [0.0]), v_lid=0.0), (0.0, 0.0)),
                                             (0.0, 0.25, dict(m=[1.0], v=[[0.0, 0.0, 1.0]], n=[], mu=[], allow=[], lid=(1.0, [0.0]), v_lid=0.0), (0.0, 1.0))):
            (r,), ns = solve([dict(dict(v_lid=0.0), **node)], mu_floor=mu_floor, mu_lid=mu_lid, side=(0.25, 0.0))
            self.assertGreater(ns.s_floor[None] + ns.s_lid[None], 0.9)
            self.assertEqual((ns.s_floor_at_limit[None], ns.s_lid_at_limit[None]), want)
        self.assertAlmostEqual(r["v"][0, 0], 0.25, delta=LINE_HAND)                            # the last one: carried along, no slip left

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


def pressed(cells=8, off=0.0, p=0.1, wall="local_gap", settle=200, sigma_y=1e6, soft=None, plates=0, mu_plate=1.0, **kw):
    """A block between floor and lid, pressed by hand with p, `cells + off` cells high; it then comes to rest for `settle` damped steps.
    soft = (from, to, yield stress): these cells are a layer of their own; the three layers hold on to each other (friction 10).
    plates: between plates of so many cells, pressed by hand too (the lid then stands lower by what they give way, 0.01 cell)."""
    mats = [E.Material("SE", 22.06, 0.36, sigma_y, 1.0)] + ([E.Material("soft", 22.06, 0.36, soft[2], 1.0)] if soft else [])
    e, w, h = strain_for(p, mats[0]), 3.0 / 8.0, (cells + off) / 8.0
    cuts = [0.0, *(q / 8.0 for q in (soft or ())[:2]), h]
    bodies = [E.Box((0.0, 0.0, a * math.exp(-e)), (w, w, b * math.exp(-e)), i % 2) for i, (a, b) in enumerate(zip(cuts, cuts[1:]))]
    bed = E.bed_from_bodies(bodies, materials=mats, friction=np.full((len(mats),) * 2, 10.0 if soft else 0.0), box_um=(w, w, h + 0.5), cells_per_um=8, lid_um=h)
    n, t, f = len(bodies), 0.0, 1.0
    if plates:
        bed = S.with_plates(bed, plates, mu_plate)
        t, f, kw = plates * bed.dx, math.exp(strain_for(p, bed.materials[-1])), dict(touch_rule="local_gap", **kw)
    sim = S.ShearEngine(bed, wall_touch_rule=wall, **kw)
    st = sim.state()
    for k, body in (("x", bed.body), ("mx", bed.mbody)):
        z, high = st[k][:, 2] - bed.z_floor, h / bed.lx_um                                     # high: of the block, pressed
        st[k][:, 2] = bed.z_floor + np.select([body < n, z < t + 0.5 * high], [t * f + (z - t) * math.exp(e), z * f], t * f + high + (z - t - high) * f)
    st["F"][:, 2, 2] = np.where(bed.body < n, math.expm1(e), f - 1.0)
    st["host"][0] -= 2.0 * t * (1.0 - f)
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
                rows.append((fr["momentum"][0] / m / v0, want / v0, fr["shear_lid_gpa"][0] / fr["p_lid_gpa"], fr["shear_floor_gpa"][0] / fr["p_floor_gpa"], fr["at_limit_lid"], fr["at_limit_floor"], q))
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
            self.assertLess(max(fr["at_limit_lid"], fr["at_limit_floor"]), 0.01)


def damping_of_run_bed(sim, mat, part=0.05):
    """What run_bed makes of --damp-hold 0.05 for this bed."""
    return E.s3d.compute_rayleigh_damp_coeff(part, E.wave_speeds(mat)[0], sim.z_lid - sim.bed.z_floor, sim.dt)


class Damping(Case):
    """The rule: in a stage (upright), and in every step in which a rubbing lid goes sideways, the damping takes vertical speed only."""

    def test_vertical_speed_only(self):
        """A pressed block on a floor without friction is struck upwards, at rest or going sideways with the lid.  Second reader: with sideways motion nothing at all was damped."""
        c, (sim, mat, _) = 0.01, pressed(cells=8, mu_floor=0.0, mu_lid=0.3)
        cp, st, m = E.wave_speeds(mat)[0], sim.state(), sim.body_mass(0)
        v, strike = 0.002 * cp, 0.001 * cp * np.sin(math.pi * (st["x"][:, 2] - sim.bed.z_floor) / (sim.z_lid - sim.bed.z_floor))

        def go(side, upright, damping):
            sim.set_state(dict(st, v=np.column_stack([np.full(sim.n_pts, side), np.zeros(sim.n_pts), strike])))
            sim.side_v, sim.upright, sim.damping, rows = (side, 0.0), upright, damping, []
            for _ in range(40):
                sim.run(6, 0.0)
                rows.append(sim.frame()["momentum"][[0, 2]] / m)
            return np.array(rows).T
        still, engine, moving, by_itself, free = go(0.0, True, c), go(0.0, False, c), go(v, True, c), go(v, False, c), go(v, True, 0.0)
        swing, late = np.abs(free[1]).max(), lambda q: np.abs(q[1][-14:]).max()                 # 14 x 6 steps: a whole swing
        off, slowed = {k: np.abs(q[1] - still[1]).max() / swing for k, q in dict(engine=engine, moving=moving, by_itself=by_itself).items()}, [abs(q[0][-1] / v - 1.0) for q in (moving, by_itself, free)]
        self.say(f"struck block, 240 steps with damping {c}: what is left of the swing {late(still) / late(free):.3f} of that without damping; difference of the vertical motion: with sideways motion {off['moving']:.1e}, "
                 f"the same without being told (upright) {off['by_itself']:.1e}, the engine's damping {off['engine']:.1e} of the first swing; sideways speed lost {max(slowed):.1e}")
        self.assertLess(late(still) / late(free), 0.6)
        self.assertLessEqual(max(off.values()), LINE_RING)
        self.assertLessEqual(max(slowed), LINE_COAST)
        self.assertIsNone(sim.frame()["at_limit_floor"])                                       # a wall without friction has no limit

    def test_a_block_at_rest_loses_nothing(self):
        """What the damping takes is its impulse x the speed after the step, as the engine books friction.  The engine's own account of the damping (half m v^2 before - after, both before the wall answers)
        counts in every step the push of the stress that the wall takes up: it goes on growing at rest, and over the 10^5 steps of a stage it would outgrow the work of pressing."""
        sim, mat, _ = pressed(cells=8, p=0.3, mu_floor=0.3, mu_lid=0.3)
        sim.damping, got = damping_of_run_bed(sim, mat), {}
        for upright in (False, True):
            sim.upright, a = upright, sim.frame()
            sim.run(400, 0.0)
            b = sim.frame()
            got[upright] = [(b[k] - a[k]) / b["e_elastic"] for k in ("d_damping", "remainder")]
        self.say(f"pressed block at rest, 400 steps with damping {sim.damping:.1e}: booked {got[True][0]:+.1e} of its elastic energy, left over {got[True][1]:+.1e} (the engine's account: {got[False][0]:+.1e}, {got[False][1]:+.1e})")
        self.assertLessEqual(max(map(abs, got[True])), LINE_REST)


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
                rows.append((*fr["shear_lid_gpa"], *fr["shear_floor_gpa"], fr["p_lid_gpa"], fr["p_floor_gpa"], fr["at_limit_lid"], fr["at_limit_floor"], *(fr["momentum"][:2] / sim.body_mass(0) / v)))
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
    q = [1, 0, 2]
    return replace(bed, x=bed.x[:, q], v=bed.v[:, q], C=bed.C[:, q][:, :, q], mx=bed.mx[:, q], body_accel=bed.body_accel[:, q])


class Same(Case):
    def test_the_old_programs_give_the_old_numbers(self):
        """The whole way through run_bed with the tool of then and with this one: rubbing plates with a damped hold; sideways with the press and after it.  Every number of every frame.
        Changed on purpose, and not run here: the shear after the target at constant load ends by the sum of way / height, and damping goes on while the lid goes sideways."""
        old = tool_before()
        if old is None:
            self.skipTest("the tool of then is not in the history of this repository")
        for side, damp in ((dict(), 0.05), (dict(with_press=0.5, after=0.02, keep="height", angle_deg=30.0), 0.0)):
            ends = []
            for tool in (old, S):
                E.start("cpu", threads=1)
                with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
                    r = tool.run_bed(block()[0], d, name="a", target_gpa=0.2, platen_mach=0.01, hold_steps=40, damp_hold=damp, engine_options=dict(RULES), state_every_steps=0, mu_floor=0.4, mu_lid=0.3, side=tool.SideProgram(**side))
                self.assertEqual(r["status"], "OK")
                ends.append(r)
            before, now = (q["frames"] for q in ends)
            named = lambda q: {k.replace("slipping", "at_limit"): v for k, v in q.items()}
            self.assertEqual(len(before), len(now))
            for a, b in zip(before, now):
                self.assertEqual({k: b[k] for k in named(a)}, named(a))
            a, b = (q["parts"][-1]["schedule"] for q in ends)
            self.assertAlmostEqual(b.pop("shear_after"), side.get("after", 0.0), delta=1e-9)   # the tool of then divided by the height at the end of the hold
            a.pop("shear_after")
            self.assertEqual({k: b[k] for k in a}, a)
            self.say(f"{side or 'no sideways motion'}, damping {damp}: {len(now)} frames equal to those of the tool of then, bit for bit")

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
                if side is not None:                                                      # the way that beds between plates are read: but for the band the engine's numbers too
                    other = sim.readings_between(sim.bed.z_floor, sim.z_lid)
                    for k in ("solid_fraction", "beyond_floor_pct", "beyond_lid_pct"):
                        self.assertTrue(np.array_equal(np.asarray(ends[0][2][k]), np.asarray(other[k])), k)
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
        """The loops as they are compiled for several threads or a card (additions one at a time), still run by one thread: the same to rounding.  With plates and the damping of a stage: all loops of this layer."""
        cp, ends = E.wave_speeds(E.material_se())[0], []
        for one in (True, False):
            E.start("cpu", threads=1)
            with S.names_in_engine(_one_thread=lambda: one):
                sim = S.ShearEngine(S.with_plates(T.little_bed(E), 3, 0.3), mu_floor=0.3, mu_lid=0.3, book_stops=True, **RULES)
            self.assertEqual((sim.serial, sim.ns.serial), (one, one))
            sim.side_v, sim.damping, sim.upright = (0.05 * cp, 0.0), 0.01, True
            sim.run(60, -0.05 * cp)
            ends.append((sim.state(), sim.frame()))
        (a, fa), (b, fb) = ends
        off = max(np.abs(a["v"] - b["v"]).max() / (0.05 * cp), np.abs(a["x"] - b["x"]).max())
        pull = abs(fa["shear_lid_gpa"][0] / fb["shear_lid_gpa"][0] - 1.0)
        books, loads = max(abs(fa[k] / fb[k] - 1.0) for k in ("d_rub", "d_damping", "w_side")), np.abs(fa["lid_by_body_gpa"] - fb["lid_by_body_gpa"]).max() / fa["lid_by_body_gpa"].sum()
        self.say(f"loops for many threads, run by one: speeds and places differ by {off:.1e}, force of the lid by {pull:.1e}, accounts by {books:.1e}, loads of the plates on the grains by {loads:.1e}")
        self.assertGreater(min(fa["d_damping"], fa["lid_by_body_gpa"].sum()), 0.0)
        self.assertLessEqual(max(off, pull, books, loads), 1e-4)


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
            def make(mu=0.3):
                E.start("cpu", threads=1)                                                      # from scratch: the compiled kernels are then found again
                return S.ShearEngine(T.little_bed(E), mu_floor=mu, mu_lid=0.2, **RULES)
            ends = []
            for cut in (False, True):
                sim = make()
                for i in range(4):
                    sim.side_v = (0.03 * cp, -0.01 * cp)
                    sim.run(15 if i == 1 else 20, -0.05 * cp)
                    if i == 1:                                                                 # in the middle of a frame
                        if cut:
                            sim.save(Path(d) / "s.npz")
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
            E.start("cpu", threads=1)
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
        """tired: part of its stiffness that the spring loses in every frame of the hold (then the lid has to follow downwards; below 0: upwards)."""
        self.side_program, self.side_v, self.dt, self.tired, self.stiff = side, None, 0.01, tired, 2.0
        self.frame_steps, self.upright, self.stage, self.push = 0, False, None, 0.0         # push: load / speed downwards, the answer of a hard plate to the lid
        self.p_inside, self.meets = 0.0, math.inf                                            # meets: height of the lid from which on the two halves of the bed touch; above it nothing is felt inside
        self.plate, self.p_floor, self.hits, self.hit = 0.0, 0.0, 0, 0                      # hits: at full speed the lid runs into its plate once in so many frames, three frames long, and feels nothing in between
        self.bed_shear = np.zeros(2)                                                        # gets half of what the lid makes, and loses a hundredth of it in every frame without motion
        self.p = dict(target_gpa=0.3, v_wall=0.02, dt=self.dt, z_lid0=2.0, z_floor=1.0, dx=0.05, solid_volume=0.4, box_area=1.0, hold_steps=100, max_unload_steps=5000, detach_confirm_steps=40, detach_rest_steps=40)
        self.p.update(program)

    def load(self, z):
        return max(0.0, self.stiff * (1.9 - z))

    def go(self, sch, z, frames=10 ** 6):
        rows = []
        while sch.status is None and len(rows) < frames:
            phase, (n, v) = sch.phase, sch.plan()
            loads, way, shear = [], np.zeros(2), 0.0
            for self.frame_steps in range(n):
                new = sch.move(z, v)
                rows_v = (z - new) / self.dt
                way += np.array(self.side_v) * self.dt
                shear += float(np.hypot(*self.side_v)) * self.dt / (0.5 * (z + new) - self.p["z_floor"])
                z = new
                loads.append(max(0.0, self.load(z) + self.push * rows_v))
            rows.append(dict(phase=phase, n=n, v=v, z=z, down=rows_v, side=self.side_v, way=way, load=np.mean(loads), shearing=getattr(sch, "shearing", None), shear=shear, stage=self.stage, upright=self.upright))
            self.p_floor = rows[-1]["floor"] = float(np.mean(loads))
            self.p_inside = rows[-1]["inside"] = self.p_floor if z <= self.meets else -0.009
            if self.hits and phase == "load":
                fast = v < -0.01
                self.hit = 3 if fast and len(rows) % self.hits == 0 else self.hit
                loads, self.hit = [0.7] * n if self.hit else [0.0] * n if fast else loads, max(0, self.hit - 1)
            self.bed_shear = self.bed_shear + 0.5 * shear * np.array([1.0, 0.0]) if shear else 0.99 * self.bed_shear
            sch.update(z, float(np.mean(loads)), float(np.max(loads)))
            self.stiff *= 1.0 - self.tired * (phase == "hold")
        return rows, z


def noted(sch):
    """What a state on the disk keeps of a lid program."""
    return json.loads(json.dumps(sch.dump()))


def block():
    """A block that yields and the lid 0.1 um above it: the lid program wants pores to close."""
    mat, w, h = E.Material("SE", 22.06, 0.36, 0.3, 1.0), 3.0 / 8.0, 1.1
    bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (w, w, 1.0), 0)], materials=(mat,), friction=((0.0,),), box_um=(w, w, h + 0.5), cells_per_um=8, lid_um=h)
    bed.info.update(cells_per_d_se=8, d_se_um=1.0)
    return bed, h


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

    def test_the_shear_received_is_the_sum_of_way_over_height(self):
        """Second reader: the lid goes sideways at constant load while the bed gets 20 % lower.  Way / last height is 12 % more than the bed was given, and the lid stopped that much too early."""
        fake = FakeBed(S.SideProgram(after=1.0), v_wall=1.0, dt=0.001, z_lid0=1.0, z_floor=0.0, solid_volume=0.5)
        sch, z, true = S.ShearSchedule(fake, **fake.p), 0.80, 0.0
        sch.s.update(phase="hold", z=z, p_last=0.30)
        while sch.shearing:
            n, _ = sch.plan()
            new = max(0.64, z - 0.25 * n * 0.001)
            z, true = new, true + n * 0.001 / (0.5 * (z + new))
            sch.update(z, 0.30, 0.30)
        self.assertEqual(z, 0.64)
        self.assertAlmostEqual(sch.report()["shear_after"], true, delta=LINE_SUM)
        self.assertAlmostEqual(true, 1.0, delta=0.001 / 0.64)                                  # one step

    def test_a_finished_shear_stays_finished(self):
        """First reader: 1 % more load than asked after the shear lifts the lid, the bed is higher than when the shear ended, and a run that goes on from there gave it one step more (and held it once more)."""
        ask = dict(target_gpa=0.3, v_wall=0.01, dt=0.01, z_lid0=1.0, z_floor=0.0, dx=0.01, solid_volume=0.60, hold_steps=200, servo_kp=4.0, stop_after="hold")
        for mean in (0.300, 0.303, 0.330):
            def tick(sch):
                n, v = sch.plan()
                z = sch.s["z"]
                for _ in range(n):
                    z = sch.move(z, v)
                p = mean if sch.phase == "hold" else 0.3 if z < 0.86 else 0.01
                sch.update(z, p, p)
                return n if fake.side_v[0] else 0
            fake = FakeBed(S.SideProgram(after=0.10, keep="height"), **ask)
            sch, notes = S.ShearSchedule(fake, **fake.p), []
            while not sch.done:
                tick(sch)
                notes.append(noted(sch))
            self.assertEqual(sch.status, "OK")
            self.assertGreaterEqual(sch.s["z"], notes[-11]["z"] - 1e-12)
            after = [q for q in notes if q["phase"] != "load" and q["sheared"]]
            self.assertGreater(len(after), 9)
            for q in after:
                again, more = S.ShearSchedule(fake, **fake.p), 0
                again.restore(q)
                while not again.done:
                    more += tick(again)
                self.assertEqual((more, again.s), (0, sch.s))
            again = S.ShearSchedule(fake, **fake.p)                                            # finished is what the state calls finished, not what a new measurement finds: here a hair is missing
            again.restore(dict(after[0], got=0.0999))
            self.assertFalse(again.shearing)
        #  another target counts what was received: more is given up to it, less is enough
        for after, more in ((0.10, False), (0.15, True), (0.05, False)):
            fake.side_program = S.SideProgram(after=after, keep="height")
            later = S.ShearSchedule(fake, **fake.p)
            later.restore(notes[-1])
            self.assertEqual(later.shearing, more)
            while not later.done:
                tick(later)
            self.assertAlmostEqual(later.report()["shear_after"], max(after, 0.10), delta=0.0001 / 0.85)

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

    def test_without_friction_the_run_is_the_engines(self):
        """The whole way through run_bed, load and hold: every number of every frame."""
        rows = []
        for run in (S.ENGINE_RUN_BED, S.run_bed):
            E.start("cpu", threads=1)
            with tempfile.TemporaryDirectory() as d:
                r = run(block()[0], d, name="a", target_gpa=0.2, platen_mach=0.01, hold_steps=40, damp_hold=0.05, engine_options=dict(RULES), state_every_steps=0)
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
        bed, h = block()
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


class Stages(unittest.TestCase):
    """Load to the first pressure, stage A, load to the second, stage B."""
    ORDER = [("A", "load"), ("A", "hold"), ("B", "load"), ("B", "hold")]

    def path(self, a_shear=0.0, b_shear=0.0, a_steps=1200, b_steps=600, tired=0.0002, speed=2.0, state=None, mean=1, **program):
        """On the spring: one step sideways is 4e-4 of the height that the lid starts with.  state: gone on from there."""
        fake = FakeBed(S.PathProgram(a_gpa=0.1, a_steps=a_steps, a_shear=a_shear, b_shear=b_shear, speed=speed, servo_mean_frames=mean), tired=tired, **{**dict(hold_steps=b_steps, stop_after="hold"), **program})
        sch = S.PathSchedule(fake, a_steps=a_steps, fresh=state is None, **fake.p)
        if state is not None:
            sch.restore(state)
        return fake, sch

    def test_the_arms_differ_by_the_shear_and_by_nothing_else(self):
        """A spring does not feel the shear: every frame, lid speed, height, load and damping rule has to be the same in all arms, and a stage as long.  The sideways motion lies inside its stage."""
        plain = {}
        for arm in ((0.0, 0.0), (0.4, 0.0), (0.0, 0.2), (0.48, 0.24)):
            fake, sch = self.path(*arm, stop_after="unload")
            rows, _ = fake.go(sch, 2.0)
            self.assertEqual(sch.status, "OK")
            self.assertEqual([k for k, _ in itertools.groupby((r["stage"], r["phase"]) for r in rows)], self.ORDER + [("B", "unload")])
            plain[arm] = [(r["phase"], r["n"], r["v"], r["z"], r["load"], r["upright"]) for r in rows]
            for stage, asked, steps, gpa, told in zip("AB", arm, (1200, 600), (0.1, 0.3), sch.report()["stages"]):
                there = [r for r in rows if (r["stage"], r["phase"]) == (stage, "hold")]
                self.assertEqual((sum(r["n"] for r in there), {r["upright"] for r in there}), (steps, {True}))
                got = sum(r["shear"] for r in there)
                self.assertAlmostEqual(got, asked, delta=0.51 * 4e-4 / 0.7)                    # half a step
                self.assertAlmostEqual(told["shear"], got, delta=LINE_SUM)
                self.assertEqual(there[-1]["side"], (0.0, 0.0))                                # over before the stage is
                self.assertEqual((told["stage"], told["target_gpa"], told["steps"], told["asked"]), (stage, gpa, steps, asked))
                loads = [r["load"] for r in there]
                np.testing.assert_allclose([told["p_mean_gpa"], told["p_low_gpa"], told["p_high_gpa"]], [np.mean(loads), min(loads), max(loads)], rtol=1e-9)
                self.assertLess(max(abs(q / gpa - 1.0) for q in loads[-5:]), 0.1)
            self.assertTrue(all(r["shear"] == 0.0 and not r["upright"] for r in rows if r["phase"] != "hold"))
            speeds = [{r["v"] for r in rows if (r["stage"], r["phase"]) == (q, "load")} for q in "AB"]
            self.assertEqual(speeds, [{-0.02, -0.005}, {-0.005}])                              # the second load sets out from a pressed bed: at full speed the lid would hit it
        for arm, rows in plain.items():
            self.assertEqual(rows, plain[0.0, 0.0], arm)

    def test_cut_after_any_frame_it_goes_on_as_if_nothing_had_happened(self):
        """Also when the bed gets higher after the shear (a spring that stiffens lifts the lid), and with a servo that looks at a running mean."""
        for tired, mean in ((0.004, 5), (-0.004, 1)):
            ask = dict(a_shear=0.10, b_shear=0.05, a_steps=400, b_steps=300, tired=tired, mean=mean)
            fake, sch = self.path(**ask)
            rows, z = fake.go(sch, 2.0)
            low = [r["z"] for r in rows if (r["stage"], r["phase"]) == ("A", "hold")]
            self.assertTrue(tired > 0.0 or low[-1] > low[len(low) // 2])
            for cut in range(1, len(rows)):
                f, half = self.path(**ask)
                first, z1 = f.go(half, 2.0, frames=cut)
                g, again = self.path(**ask, state=noted(half))
                g.stiff, g.bed_shear = f.stiff, f.bed_shear                                   # both are in the state of a real bed
                rest, z2 = g.go(again, z1)
                self.assertEqual(([(r["phase"], r["n"], r["v"], r["z"], r["shear"], r["stage"]) for r in first + rest], again.s), ([(r["phase"], r["n"], r["v"], r["z"], r["shear"], r["stage"]) for r in rows], sch.s), cut)
                if half.s["sheared"] and half.s["got"] > 0.0:                                  # finished is what the state calls finished
                    self.assertEqual(self.path(**ask, state=dict(noted(half), got=half.s["got"] - 0.002))[1].s["sheared"], True)

    def test_the_servo_may_look_at_a_running_mean(self):
        """The engine's servo looks at the last frame alone.  A hard plate answers every move of the lid at once with a push: when the speed that the servo commands for a missing load makes more than that load
        the lid clatters, and a softer servo lets the load sag while a sheared bed gets lower.  As in stages 3 and 4 it may look at a running mean over so many frames; then it may be (2 x frames - 1) times as firm."""
        late = {}
        for mean in (1, 8):
            for push in (0.0, 180.0):                                                          # 180 x 0.5 x 0.005 / 0.1 = 4.5 times the missing load
                fake, sch = self.path(mean=mean, a_steps=2400)
                fake.push = push
                rows, _ = fake.go(sch, 2.0)
                a = [r for r in rows if (r["stage"], r["phase"]) == ("A", "hold")]
                late[mean, push], told = np.array([r["load"] for r in a[-20:]]) / 0.1, sch.report()["stages"][0]
                np.testing.assert_allclose([told["p_mean_gpa"], told["p_low_gpa"], told["p_high_gpa"]], [f([r["load"] for r in a]) for f in (np.mean, min, max)], rtol=1e-9)
                seen = next(r["load"] for r in rows[::-1] if (r["stage"], r["phase"]) == ("A", "load"))
                for r in a:
                    self.assertAlmostEqual(r["v"], E.old.compute_two_stage_servo_velocity(seen, 0.1, 0.005, 0.5), delta=1e-15)
                    seen += (r["load"] - seen) / mean
        self.assertGreater(np.ptp(late[1, 180.0]), 1.0)                                        # clatters
        self.assertLess(np.ptp(late[8, 180.0]), 0.02)
        self.assertLess(max(np.abs(late[k] - 1.0).max() for k in ((1, 0.0), (8, 0.0))), 0.05)
        with self.assertRaises(ValueError):
            S.PathProgram(a_gpa=0.1, a_steps=100, servo_mean_frames=0)

    def test_between_plates_a_hit_of_the_lid_is_not_the_load(self):
        """At full speed the lid runs into its hard plate: hundreds of MPa for a few frames and nothing in between.  The engine's rules (slow from a part of the target on, over when three frames in a row are at
        the target) take such a hit for the load; between plates the floor has to say the same."""
        ends = {}
        for plate, hits in ((0.0, 0), (0.0, 30), (0.1, 0), (0.1, 30)):
            fake, sch = self.path()
            fake.plate, fake.hits = plate, hits
            rows, _ = fake.go(sch, 2.0)
            self.assertEqual(sch.status, "OK")
            for stage, target in (("A", 0.1), ("B", 0.3)):
                there = [r for r in rows if (r["stage"], r["phase"]) == (stage, "load")]
                ends[plate, hits, stage] = [r["floor"] / target for r in there[-4:]], next(r["floor"] for r in there if r["v"] == -0.005) / 0.1
        for stage in "AB":
            self.assertEqual(ends[0.1, 0, stage], ends[0.0, 0, stage])                          # a smooth load: as the engine
            for hits in (0, 30):
                last, slow = ends[0.1, hits, stage]
                self.assertTrue(last[0] < 1.0 <= min(last[1:]) <= max(last) < 1.1, ends)
        self.assertLess(ends[0.1, 30, "A"][1], sch.p["slow_at"] + 0.1)                         # slow no later than without hits
        self.assertLess(max(ends[0.0, 30, "A"][0]), 0.6)                                       # the engine's own rule: over with the first hit

    def test_between_plates_the_lid_slows_down_in_time(self):
        """The plate has run ahead of the lid: the lid feels nothing, the bed is at the load where the lid has to be slow already."""
        fake, sch = self.path()
        fake.plate, fake.hits = 0.1, 10 ** 6                                                   # no hit, and nothing felt, as long as the lid is fast
        rows, _ = fake.go(sch, 2.0)
        there = [r for r in rows if (r["stage"], r["phase"]) == ("A", "load")]
        slow = next((k for k, r in enumerate(there) if r["v"] == -0.005), None)
        self.assertIsNotNone(slow, "never slow")
        self.assertTrue(sch.p["slow_at"] <= there[slow - 1]["floor"] / 0.1 < sch.p["slow_at"] + 0.1, [r["floor"] for r in there])
        self.assertEqual(sch.status, "OK")

    def test_between_plates_halves_that_stand_apart_bear_nothing(self):
        """Lid and floor both feel their half of the bed, 100 MPa and more, but the halves do not touch: that is no load on the bed (M3R-104)."""
        fake, sch = self.path()
        fake.plate, fake.meets = 0.1, 1.80
        rows, _ = fake.go(sch, 2.0)
        there = [r for r in rows if (r["stage"], r["phase"]) == ("A", "load")]
        self.assertGreater(sum(r["floor"] >= 0.1 for r in there), 10)
        self.assertLess(there[-1]["z"], 1.80)
        self.assertEqual(sch.status, "OK")
        self.assertGreaterEqual(min(sch.report()["stages"][0]["load_end_gpa"]), 0.1)

    def test_between_plates_a_dense_bed_is_not_run_over(self):
        """At its load before the lid has closed it by 5 %: the lid has to be slow in time and to stop there (MR01-P103)."""
        fake, sch = self.path(z_lid0=1.91)
        fake.plate = 0.1
        rows, _ = fake.go(sch, 1.91)
        there = [r for r in rows if (r["stage"], r["phase"]) == ("A", "load")]
        self.assertGreater(sch.porosity(there[-1]["z"]), sch.porosity0 - 0.05)
        self.assertEqual(there[-1]["v"], -0.005)
        self.assertTrue(1.0 <= there[-1]["load"] / 0.1 < 1.1, there[-1])
        self.assertEqual(sch.status, "OK")

    def test_between_plates_the_servo_starts_from_the_load_inside(self):
        fake, sch = self.path(mean=40)
        fake.plate, fake.p_floor, fake.p_inside = 0.1, 0.105, 0.3
        for _ in range(3):
            self.assertEqual(sch.phase, "load")
            sch.update(1.8, 0.55, 0.6)
        self.assertEqual((sch.phase, sch.s["p_last"], sch.report()["stages"][0]["load_end_gpa"]), ("hold", 0.3, [0.55, 0.105, 0.3]))

    def test_between_plates_the_opening_is_that_of_the_engine(self):
        """The floor is free, the lid is not: what the opening looks at is the lid (MR01-P301)."""
        fake, sch = self.path(stop_after="unload")
        z = 2.0
        while sch.phase != "unload":
            _, z = fake.go(sch, z, frames=1)
        fake.plate, fake.p_floor, fake.p_inside, told, was = 0.1, 0.0, 0.0, [], E.LidSchedule.update
        try:
            E.LidSchedule.update = lambda self, z, p_mean, p_max: told.append((p_mean, p_max))
            sch.update(1.5, 0.05, 0.06)
        finally:
            E.LidSchedule.update = was
        self.assertEqual(told, [(0.05, 0.06)])

    def test_the_other_lid_program_between_plates(self):
        """Load, hold, unload with the shear after the target: the same rule for the end of the load."""
        for hits, meets in ((30, math.inf), (0, 1.80)):
            fake = FakeBed(S.SideProgram(after=0.05), target_gpa=0.1, hold_steps=200, stop_after="hold")
            fake.plate, fake.hits, fake.meets = 0.1, hits, meets
            sch = S.ShearSchedule(fake, **fake.p)
            rows, _ = fake.go(sch, 2.0)
            last = [r for r in rows if r["phase"] == "load"][-1]
            self.assertEqual(sch.status, "OK")
            self.assertGreaterEqual(min(last["floor"], last["inside"]), 0.1)
            self.assertGreaterEqual(min(sch.report()["load_end_gpa"]), 0.1)
            self.assertLess(last["floor"], 0.11 if hits else 0.23)

    def test_a_longer_last_stage_is_the_stage_asked_for_at_once(self):
        """The state at the end of stage B, gone on with more steps, against the run that was asked for so many from the beginning: frame by frame, also when the servo looks at a running mean
        (30 December 2026: the state had kept the raw load of the last frame)."""
        for mean in (1, 5, 40):
            for shear in (0.0, 0.03):
                ask = dict(b_shear=shear, tired=0.004, mean=mean)
                fake, sch = self.path(b_steps=700, **ask)
                rows, _ = fake.go(sch, 2.0)
                f, short = self.path(b_steps=500, **ask)
                first, z = f.go(short, 2.0)
                self.assertEqual((short.status, short.s["ended"]), ("OK", "hold"))
                g, longer = self.path(b_steps=700, state=noted(short), **ask)
                g.stiff, g.bed_shear = f.stiff, f.bed_shear
                rest, _ = g.go(longer, z)
                self.assertEqual([(r["phase"], r["n"], r["v"], r["z"], r["load"]) for r in first + rest], [(r["phase"], r["n"], r["v"], r["z"], r["load"]) for r in rows], (mean, shear))
                self.assertEqual(longer.s, sch.s)

    def test_a_stage_that_is_too_short_is_refused_at_the_start(self):
        """The bed is never higher than the lid stands: 1200 steps of 4e-4 give a shear of 0.48 at least."""
        for bad in (dict(a_shear=0.4804), dict(b_shear=0.2404), dict(a_shear=0.4, a_steps=999), dict(a_shear=0.4, speed=1.0)):
            with self.assertRaisesRegex(E.Refused, "STAGE_TOO_SHORT: stage " + ("B" if "b_shear" in bad else "A")):
                self.path(**bad)
        self.path(a_shear=0.4, a_steps=1000)
        for bad in (dict(target_gpa=0.1), dict(target_gpa=0.09)):
            with self.assertRaisesRegex(E.Refused, "PATH_GOES_UP"):
                self.path(**bad)
        for bad in (dict(a_gpa=0.0), dict(a_steps=0), dict(a_shear=-0.1), dict(b_shear=float("nan")), dict(speed=0.0)):
            with self.assertRaises(ValueError):
                S.PathProgram(**dict(dict(a_gpa=0.1, a_steps=100), **bad))

    def starts(self, **ask):
        """{stage: (state at the end of the load before it, height of the lid, stiffness, shear of one step)} of an arm without shear."""
        fake, sch = self.path(**ask)
        z, at = 2.0, {}
        while sch.status is None:
            _, z = fake.go(sch, z, frames=1)
            if sch.s["phase"] == "hold" and sch.s["hold"] == 0 and sch.status is None:
                at["AB"[len(sch.s["stages"])]] = (noted(sch), z, fake.stiff, sch.v_side * fake.dt / (z - fake.p["z_floor"]))
        return at

    def test_less_than_half_a_step_is_none_on_every_way(self):
        """A shear asked for from the beginning and one asked for only in the branch at the end of the load before it: the same steps, the nearest whole number."""
        for stage, (state, z, stiff, unit) in self.starts().items():
            for part, steps in ((0.25, 0), (0.49, 0), (0.51, 1), (1.25, 1), (1.6, 2)):
                ask = {f"{stage.lower()}_shear": part * unit}
                fake, sch = self.path(**ask)
                rows, _ = fake.go(sch, 2.0)
                g, branch = self.path(**ask, state=state)
                g.stiff = stiff
                rest, _ = g.go(branch, z)
                one = sch.v_side * fake.dt
                self.assertEqual([round(sum(np.hypot(*r["way"]) for r in q) / one) for q in (rows, rest)], [steps, steps], (stage, part))
                self.assertEqual([(r["n"], r["z"], r["shear"]) for r in rows[-len(rest):]], [(r["n"], r["z"], r["shear"]) for r in rest])
                self.assertEqual([q["done"] for q in sch.report()["stages"]], [True, True])

    def test_a_shear_that_falls_short_is_told(self):
        """A spring that stiffens lifts the lid after the look at the start: the same way then shears less.  Half a step may be missing, not more."""
        for tired, done in ((0.004, True), (-0.004, False)):
            state, z, stiff, unit = self.starts(a_steps=1200, b_steps=300, tired=tired)["A"]
            fake, sch = self.path(a_shear=1199.9 * unit, a_steps=1200, b_steps=300, tired=tired, state=state)
            fake.stiff = stiff
            fake.go(sch, z)
            told = sch.report()["stages"][0]
            self.assertEqual((told["done"], told["asked"] - told["shear"] > 0.5 * unit), (done, not done), told)

    def test_what_the_bed_gets_of_a_shear(self):
        """While the lid goes sideways, and what is left of it at the end of the stage; in the direction of the shear."""
        fake, sch = self.path(a_shear=0.2, b_shear=0.1)
        rows, _ = fake.go(sch, 2.0)
        before = 0.0                                                                           # what the bed has at the start of a stage: what is left of the stage before it
        for q, r in zip("AB", sch.report()["stages"]):
            there = [p for p in rows if (p["stage"], p["phase"]) == (q, "hold")]
            before *= 0.99 ** sum((p["stage"], p["phase"]) == (q, "load") for p in rows)
            still = sum(p["shear"] == 0.0 for p in there)
            self.assertGreater(still, 3)
            self.assertAlmostEqual(r["bed_shear_moving"], 0.5 * r["shear"], delta=1e-9)
            end = (before + 0.5 * r["shear"]) * 0.99 ** still
            self.assertAlmostEqual(r["bed_shear"], end - before, delta=1e-9)
            before = end
        plain, none = self.path()
        plain.go(none, 2.0)
        self.assertEqual([(q["bed_shear_moving"], q["bed_shear"]) for q in none.report()["stages"]], [(0.0, 0.0)] * 2)

    def test_what_is_over_cannot_be_changed(self):
        """A state is taken up with another program (the settings in the state want a reason for that, see on the disk): what still comes may change, a stage that is over may not; at the height of the
        state it is known better whether a stage is long enough."""
        fake, sch = self.path()
        rows, notes, z = [], {}, 2.0
        while sch.status is None:
            more, z = fake.go(sch, z, frames=1)
            rows += more
            notes[len(rows)] = noted(sch)
        ends = [n for n, (a, b) in enumerate(zip(rows, rows[1:]), 1) if (a["stage"], a["phase"]) != (b["stage"], b["phase"])] + [len(rows)]
        load_a, stage_a, load_b, stage_b = (notes[n] for n in ends)
        self.assertEqual([len(q["stages"]) for q in (load_a, stage_a, load_b, stage_b)], [0, 1, 1, 2])
        branch = lambda state, **kw: self.path(state=state, **kw)[1]
        #  the height is known now: 1200 steps are enough for more shear than at the start, but not for any
        self.assertEqual(branch(load_a, a_shear=0.55).s["sheared"], False)
        with self.assertRaisesRegex(E.Refused, "STAGE_TOO_SHORT: stage A"):
            branch(load_a, a_shear=0.60)
        with self.assertRaisesRegex(E.Refused, "STAGE_TOO_SHORT: stage B"):
            branch(load_a, b_shear=0.60)
        with self.assertRaisesRegex(E.Refused, "STAGE_TOO_SHORT: stage A"):                    # in the middle of the stage only its rest is left
            branch(notes[ends[0] + 30], a_shear=0.40)
        #  over is over
        for state, bad in ((stage_a, dict(a_shear=0.1)), (stage_a, dict(a_steps=1300)), (load_b, dict(a_shear=0.1)), (stage_b, dict(b_shear=0.1)), (stage_b, dict(b_steps=500)), (stage_b, dict(target_gpa=0.31))):
            with self.assertRaisesRegex(E.Refused, "STAGE_IS_OVER"):
                branch(state, **bad)
        self.assertEqual(branch(load_b, b_shear=0.2).s["sheared"], False)
        self.assertTrue(branch(stage_b).done)
        #  the last stage may last longer (the engine's own rule), and is then one stage
        longer = branch(stage_b, b_steps=700)
        self.assertEqual((longer.phase, longer.status, longer.plan()[0], len(longer.s["stages"])), ("hold", None, 20, 1))
        fake.go(longer, z)
        self.assertEqual([q["steps"] for q in longer.report()["stages"]], [1200, 700])
        #  states of the other lid programs, and this one's for them
        flat = S.ShearSchedule(FakeBed(S.SideProgram()), **FakeBed(None).p)
        with self.assertRaisesRegex(E.Refused, "STATE_OF_ANOTHER_LID_PROGRAM"):
            branch(noted(flat))
        with self.assertRaisesRegex(E.Refused, "STATE_OF_ANOTHER_LID_PROGRAM"):
            flat.restore(load_a)

    def test_the_command_line_hands_everything_on(self):
        got, bed = {}, ["--cells", "5", "--lx", "3", "--ly", "3", "--lz", "4.5", "--d-am", "2", "--n-am", "2", "--threads", "1", "--touch", "local_gap", "--wall-touch", "local_gap"]

        def run(bed, out, **kw):
            got.update(kw)
            return dict(parts=[dict(run="a", part=1, status="OK", go_on_from=None, schedule={}, wall_s=0.0, s_per_step=0.0)], exit_code=0)
        path = ["--stage-a-gpa", "0.1", "--stage-a-steps", "9000", "--stage-a-shear", "1", "--stage-b-shear", "0.1", "--stage-speed", "4", "--servo-mean-frames", "20", "--shear-angle", "90"]
        go = lambda *more, name="a", out="nowhere": S.main(["RUN", "--name", name, "--out", out, *bed, *more])
        with mock.patch.object(S, "run_bed", run), redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(go(*path, "--mu-floor", "1", "--mu-lid", "1", "--plate-cells", "3", "--mu-plate", "0.8", "--hold-steps", "500", "--target-gpa", "0.3"), 0)
            self.assertEqual(got["side"], S.PathProgram(a_gpa=0.1, a_steps=9000, a_shear=1.0, b_shear=0.1, speed=4.0, angle_deg=90.0, servo_mean_frames=20))
            self.assertEqual((got["plate_cells"], got["mu_plate"], got["hold_steps"], got["target_gpa"], got["may_change"]), (3, 0.8, 500, 0.3, None))
            go(*path, "--may-change", "side.b_shear,side.a_shear")
            self.assertEqual(got["may_change"], ("side.b_shear", "side.a_shear"))
            go()
            self.assertEqual((got["side"], got["plate_cells"], got["mu_plate"]), (S.SideProgram(), 0, 1.0))
            for bad in (path + ["--shear-after", "0.1"], path + ["--shear-with-press", "0.1"], path[4:], path[:2]):       # two programs; a stage without its pressure, without its length
                with self.assertRaises(SystemExit) as stop:
                    go(*bad)
                self.assertEqual(stop.exception.code, 2)
        with self.assertRaisesRegex(ValueError, "goes with resume"):
            S.run_bed(None, "nowhere", may_change=("side.b_shear",))
        with tempfile.TemporaryDirectory() as d:
            for code, more in (("SHEAR_WITHOUT_FRICTION", path + ["--damp-hold", "0.05", "--mu-lid", "1"]), ("SHEAR_WITHOUT_FRICTION", path + ["--damp-hold", "0.05", "--mu-lid", "1", "--mu-floor", "1", "--plate-cells", "3", "--mu-plate", "0"]),
                               ("STAGE_TOO_SHORT", path + ["--damp-hold", "0.05", "--mu-lid", "1", "--mu-floor", "1"]), ("DAMPING_NOT_GIVEN", path[:4] + ["--stop-after", "load"]),
                               ("PLATES_NOT_HELD", ["--damp-hold", "0.05", "--plate-cells", "3", "--mu-lid", "1"]),
                               ("SERVO_TOO_FIRM", path[:4] + ["--damp-hold", "0.05", "--plate-cells", "3", "--mu-plate", "0", "--servo-kp", "1.7"])):         # 22.1 x 6.09 x 0.0025 x 0.25 x 1.7 / 0.1 = 1.4
                with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()) as err:
                    self.assertEqual((go(*more, out=d), os.listdir(d)), (2, []))
                self.assertIn(code, err.getvalue())


class StagesOnDisk(Case):
    ASK = dict(target_gpa=0.2, platen_mach=0.01, hold_steps=40, damp_hold=0.05, engine_options=dict(RULES), mu_floor=0.5, mu_lid=0.5, state_every_steps=0)

    def test_a_block(self):
        """The whole way through run_bed: names of the states, a run cut in the middle of a frame by a signal, a second arm that branches off from the state of the first, a changed program."""
        side = S.PathProgram(a_gpa=0.1, a_steps=80, a_shear=0.03, b_shear=0.01, speed=3.0)
        bed, _ = block()
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            def go(name, **kw):
                E.start("cpu", threads=1)                                                      # from scratch: the compiled kernels are then found again
                return S.run_bed(bed, d, name=name, **{**self.ASK, "side": side, **kw})
            state = lambda what: Path(d) / next(q for q in os.listdir(d) if re.fullmatch(what, q))
            whole = go("whole")
            rows = whole["frames"]
            self.assertEqual((whole["status"], whole["exit_code"]), ("OK", 0))
            self.assertEqual([k for k, _ in itertools.groupby((r["stage"], r["phase"]) for r in rows)], Stages.ORDER)
            self.assertEqual(sorted(q for q in os.listdir(d) if q.endswith(".npz")), [f"whole.part1.state_end_{q}.npz" for q in ("load_A", "load_B", "stage_A", "stage_B")])
            told = whole["parts"][-1]["schedule"]["stages"]
            for q, asked, steps in zip(told, (0.03, 0.01), (80, 40)):
                self.assertEqual(q["steps"], steps)
                self.assertAlmostEqual(q["shear"], asked, delta=4e-4)
            #  the sums of the engine (step by step) and of the lid program (frame by frame), and the sideways way
            self.assertAlmostEqual(rows[-1]["lid_shear"][0], sum(q["shear"] for q in told), delta=LINE_SUM)
            first, move = next(r["steps"] for r in rows if (r["stage"], r["phase"]) == ("A", "hold")), S.PathSchedule.move
            for name, stop, written in (("cut", first - 7, False), ("cut_full", first - 1, True)):          # in the middle of a frame; in its last step: then the frame is written before the state
                def cut(sch, z, v):
                    if sch.sim.steps == stop:
                        os.kill(os.getpid(), signal.SIGTERM)
                    return move(sch, z, v)
                with mock.patch.object(S.PathSchedule, "move", cut):
                    r = go(name)
                self.assertEqual((r["status"], r["exit_code"], r["frames"][-1]["steps"] == first), ("ENDED_BY_SIGNAL: 15", 143, written))
                go(name, resume=Path(d) / r["go_on_from"])
                self.assertEqual(E.read_frames(Path(d) / f"{name}.json"), json.loads(json.dumps(rows)), name)
            #  arm without shear; the arm with it goes on from its state at the end of the first load: the same as the whole run, bit for bit
            still = replace(side, a_shear=0.0, b_shear=0.0)
            arm = go("still", side=still)
            plain = arm["frames"]
            self.assertEqual([q["steps"] for q in arm["parts"][-1]["schedule"]["stages"]], [q["steps"] for q in told])
            self.assertEqual(*([r["steps"] for r in q if (r["stage"], r["phase"]) == ("A", "hold")] for q in (plain, rows)))
            self.assertEqual(plain[-1]["lid_shear"], [0.0, 0.0])
            at = state(r"still\.part1\.state_end_load_A\.npz")
            with self.assertRaisesRegex(E.Refused, "STATE_WITH_OTHER_RULES: side"):
                go("branch", resume=at)
            only = dict(resume=at, allow_change="the arm with shear", may_change=("side.a_shear", "side.b_shear"))
            for more in (dict(damp_hold=0.01), dict(side=replace(side, speed=2.0)), dict(servo_kp=0.3)):
                with self.assertRaisesRegex(E.Refused, "OTHER_CHANGES_THAN_SAID: " + ("side.speed" if "side" in more else next(iter(more)))):
                    go("branch", **only, **more)
            r = go("branch", **only)
            self.assertEqual((r["status"], list(r["parts"][-1]["changed"])), ("OK", ["side"]))
            self.assertEqual(E.read_frames(Path(d) / "branch.json"), json.loads(json.dumps(rows)))
            with self.assertRaisesRegex(E.Refused, "STAGE_IS_OVER"):
                go("late", resume=state(r"still\.part1\.state_end_stage_A\.npz"), allow_change="too late")
        print(f"\n  [StagesOnDisk] block: {len(rows)} frames; stages " + "; ".join(f"{q['stage']} {q['steps']} steps, shear {q['shear']:.4f}, load {q['p_low_gpa']:.3f} - {q['p_high_gpa']:.3f} GPa" for q in told), end="")

    def test_two_halves_that_fly_apart_between_plates(self):
        """Two blocks with 10 cells of nothing between them, thrown against the plates: 3860 steps later both plates had felt more than 100 MPa for three frames, the blocks stood 16 cells
        apart, and the stage began (M3R-104, the engine itself, no invented loads)."""
        dx, high, gap, way = 1 / 8, 18.0, 10.0, 6.0
        w, low = 4 * dx, 0.5 * way
        up, lid = low + high + gap, low + 2 * high + gap + 1.5 * way

        def column(v):
            blocks = [E.Box((0.0, 0.0, z * dx), (w, w, (z + high) * dx), 0, velocity=(0.0, 0.0, sign * 0.5 * v)) for z, sign in ((low, -1), (up, 1))]
            bed = E.bed_from_bodies(blocks, materials=(E.material_se(sigma_y_gpa=0.426),), friction=((0.5,),), box_um=(w, w, lid * dx + 0.5), cells_per_um=8, lid_um=lid * dx)
            bed.info.update(cells_per_d_se=8, d_se_um=1.0)
            return bed
        speed = S.clock(column(0.0), platen_mach=0.01)["v_wall"]
        E.start("cpu", threads=1)
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            got = S.run_bed(column(speed), d, name="pads", target_gpa=0.3, platen_mach=0.01, slow_at=0.3, slow_factor=0.25, servo_kp=10.0, hold_steps=120, damp_hold=0.05, mu_floor=1.0, mu_lid=1.0, plate_cells=3,
                            mu_plate=1.0, side=S.PathProgram(a_gpa=0.1, a_steps=1200, speed=0.25, servo_mean_frames=40), state_every_steps=0, max_frames=205,
                            engine_options=dict(touch_rule="local_gap", wall_touch_rule="local_gap", transfer="double"))
        both = [min(r["p_lid_gpa"], r["p_floor_gpa"]) >= 0.1 for r in got["frames"]]
        self.assertTrue(any(all(both[k:k + 3]) for k in range(len(both))))                       # lid and floor alone would have ended the load
        self.assertEqual((got["status"], {r["phase"] for r in got["frames"]}), ("MAX_FRAMES", {"load"}))

    def test_two_grains_between_plates(self):
        """The whole way with plates: rows and receipt speak of the bed between them; cut and gone on; a state goes with its own plates only."""
        side, lx = S.PathProgram(a_gpa=0.1, a_steps=60, a_shear=0.02, speed=2.0, servo_mean_frames=5), 2.5
        bed = E.bed_from_bodies([E.Sphere((0.6, 0.75, 0.5), 0.5, 0), E.Sphere((1.85, 0.75, 0.5), 0.5, 1)], materials=(E.material_am(), E.material_se()), friction=np.full((2, 2), 0.5), box_um=(lx, 1.5, 1.6),
                                cells_per_um=6, lid_um=1.2)
        bed.info.update(cells_per_d_se=6, d_se_um=1.0)
        solid, t = bed.solid_volume() / bed.area, 3 * bed.dx
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            def go(name, **kw):
                E.start("cpu", threads=1)
                return S.run_bed(bed, d, name=name, **{**self.ASK, "target_gpa": 0.3, "platen_mach": 0.02, "side": side, "mu_floor": 1.0, "mu_lid": 1.0, "plate_cells": 3, "mu_plate": 0.9, **kw})
            whole = go("whole")
            rows, last = whole["frames"], whole["parts"][-1]
            for stage, target in (("A", 0.1), ("B", 0.3)):                                     # a load is over when lid and floor have it, not when the lid has run into its plate
                there = [min(r["p_lid_gpa"], r["p_floor_gpa"]) / target for r in rows if (r["stage"], r["phase"]) == (stage, "load")]
                self.assertGreaterEqual(min(there[-3:]), 1.0, (stage, np.round(there[-8:], 3)))
            self.assertEqual((whole["status"], whole["materials"], last["n_colours"], whole["bed"]["plate_cells"]), ("OK", ["AM", "SE", "PLATE"], [1, 1, 2], 3))
            self.assertIn("3 cells thick, friction with the grains 0.9", whole["walls"])
            with np.load(Path(d) / last["go_on_from"]) as st:
                self.assertAlmostEqual(rows[-1]["lid_height_um"], (st["host"][0] - bed.z_floor - 2 * t) * lx, delta=1e-9)
            for r in rows:
                self.assertAlmostEqual(r["porosity"], 1.0 - solid * lx / r["lid_height_um"], delta=1e-9)
            self.assertAlmostEqual(rows[0]["porosity"], 1.0 - solid * lx / 1.2, delta=2e-3)
            r = rows[-1]
            self.assertTrue(0.8 < r["am_share_lid"] < 0.99 and 0.8 < r["am_share_inside"] < 0.99 and len(r["am_floor_gpa"]) == 1)          # the AM ball is 6 times as stiff
            self.assertAlmostEqual(last["schedule"]["stages"][0]["shear"], 0.02, delta=6e-4)   # half a step: 0.0064 cell in 5.8
            cut = go("cut", max_frames=len(rows) // 2)
            for bad, code in ((dict(mu_plate=0.8), "friction"), (dict(plate_cells=0), "STATE_OF_ANOTHER_BED")):
                with self.assertRaisesRegex(E.Refused, code):
                    go("other", resume=Path(d) / cut["go_on_from"], **bad)
            with self.assertRaisesRegex(ValueError, "plates already"):
                S.run_bed(S.with_plates(bed, 3), d, name="twice", **self.ASK)
            go("cut", resume=Path(d) / cut["go_on_from"])
            self.assertEqual(E.read_frames(Path(d) / "cut.json"), json.loads(json.dumps(rows)))
        print(f"\n  [StagesOnDisk] two balls between plates: height {r['lid_height_um']:.3f} um, porosity {r['porosity']:.4f}, load {1e3 * r['p_lid_gpa']:.0f} MPa, AM carries {r['am_share_lid']:.3f} at the upper plate, "
              f"{r['am_share_inside']:.3f} inside", end="")


# ---------------------------------------------------------------------------
# Plates
# ---------------------------------------------------------------------------

def two_balls(cells=8, plates=0, mu=0.5, mu_wall=1.0, press=0.005, squeeze=0.1, rest=200, **kw):
    """An AM and an SE ball of 1 um side by side, not in touch, pressed to 1 - squeeze of their height and held with the damping of a stage; then the lid is ready to go sideways."""
    SE, AM = E.material_se(sigma_y_gpa=0.426), E.material_am()
    bed = E.bed_from_bodies([E.Sphere((0.6, 0.75, 0.5), 0.5, 0), E.Sphere((1.85, 0.75, 0.5), 0.5, 1)], materials=(AM, SE), friction=np.full((2, 2), mu), box_um=(2.5, 1.5, 1.4), cells_per_um=cells, lid_um=1.0)
    v = press * E.wave_speeds(SE)[0]
    bed = S.with_plates(bed, plates, mu, -v) if plates else bed
    sim = S.ShearEngine(bed, mu_floor=mu_wall, mu_lid=mu_wall, transfer="double", book_stops=True, **RULES, **kw)
    sim.run(round(squeeze / bed.lx_um / (v * sim.dt)), -v)
    sim.damping, sim.upright = E.s3d.compute_rayleigh_damp_coeff(0.05, E.wave_speeds(SE)[0], bed.z_lid0 - bed.z_floor, sim.dt), True
    sim.run(rest, 0.0)
    return sim, SE


class Plates(Case):
    def test_what_is_added_to_a_bed(self):
        """Two more bodies of a material of their own; the grains go up by whole cells and stay what they were.  No plates: the bed itself."""
        bed = T.little_bed(E)
        self.assertIs(S.with_plates(bed, 0), bed)
        two = S.with_plates(bed, 3, 0.8, lid_v=-0.1)
        n, up, t = len(bed.x), [0.0, 0.0, 3 * bed.dx], 3 * bed.dx
        np.testing.assert_allclose(two.x[:n], bed.x + up, atol=1e-12)
        np.testing.assert_allclose(two.mx[:len(bed.mx)], bed.mx + up, atol=1e-12)
        self.assertTrue(np.array_equal(two.body[:n], bed.body) and np.array_equal(two.body_material, [*bed.body_material, 2, 2]) and np.array_equal(two.friction[:2, :2], bed.friction))
        self.assertEqual((two.nz - bed.nz, two.z_floor, {*two.friction[2]}, {*two.friction[:, 2]}), (6, bed.z_floor, {0.8}, {0.8}))
        self.assertAlmostEqual(two.z_lid0, bed.z_lid0 + 2 * t, delta=1e-12)
        am, plate = E.material_am(), two.materials[2]
        self.assertEqual((plate.name, plate.e_gpa, plate.nu, plate.rho), ("PLATE", am.e_gpa, am.nu, am.rho))
        self.assertGreaterEqual(plate.sigma_y_gpa, 1e6)
        for body, low, v in ((6, bed.z_floor, 0.0), (7, bed.z_lid0 + t, -0.1)):
            z, m = two.x[two.body == body], two.mx[two.mbody == body, 2]
            self.assertEqual((len(z), {*two.v[two.body == body, 2]}), (4 * bed.nx * bed.ny * 6, {np.float32(v)}))
            np.testing.assert_allclose([z[:, 2].min(), z[:, 2].max(), m.min(), m.max()], [low + bed.dx / 4, low + t - bed.dx / 4, low, low + t], atol=1e-12)
            self.assertAlmostEqual(len(z) * two.body_pvol[body], t * bed.area, delta=1e-15)
        for bad in (1, 2, -3, 3.5):
            with self.assertRaises(ValueError):
                S.with_plates(bed, bad)
        #  the plates shorten the step as AM does, also in a bed of SE alone: the lid program has to count its stages in steps of that length
        se = replace(bed, body_material=np.ones_like(bed.body_material))
        short, long = (S.clock(q, platen_mach=0.01, hold_steps=1000) for q in (S.with_plates(se, 3), se))
        self.assertEqual((short["dt"], S.clock(two, platen_mach=0.01), S.clock(bed, platen_mach=0.01)), (E.clock(bed, platen_mach=0.01)["dt"], E.clock(two, platen_mach=0.01), E.clock(bed, platen_mach=0.01)))
        self.assertGreater(long["dt"], 1.2 * short["dt"])
        self.assertAlmostEqual(short["dt"] * short["hold_steps_eff"], long["dt"] * long["hold_steps_eff"], delta=long["dt"])

    def test_no_reading_counts_the_plates(self):
        """Six grains between plates, pressed and sheared: every reading of a frame against plain numpy over the points of the grains alone, between the inner faces of the plates."""
        bare = T.little_bed(E)
        bed, cp = S.with_plates(bare, 3, 0.8), E.wave_speeds(E.material_se())[0]
        sim, n = S.ShearEngine(bed, mu_floor=1.0, mu_lid=1.0, **RULES), len(bare.x)
        sim.side_v, shear, rate, t = (0.05 * cp, 0.0), 0.0, 0.0, 3 * bed.dx
        m, vol = np.array([bed.materials[q].rho for q in bed.body_material])[bed.body] * bed.body_pvol[bed.body], bed.body_pvol[bed.body][:n]
        pz = lambda: np.bincount(bed.body, m * sim.v.to_numpy()[:, 2].astype(float))
        for _ in range(7):
            before = pz()
            sim.run(20, -0.05 * cp)
            unit, lid = 20 * sim.dt * bed.area, sim.f_lid[None]
            fr = sim.frame()
            st = sim.state()
            lo, hi, z, v = bed.z_floor + t, sim.z_lid - t, st["x"][:n, 2], st["v"][:n].astype(float)
            mz = m[:n] * (z - np.average(z, weights=m[:n]))
            new = mz @ v[:, 0] / (mz @ z)
            shear, rate = shear + 0.5 * (rate + new) * 20 * sim.dt, new
        rd, h, kind = sim.readings(), hi - lo, bed.body_material[bed.body][:n]
        self.assertAlmostEqual(fr["lid_height_um"], h * bed.lx_um, delta=1e-9)
        layers_at, face = (z - lo) / h * 8, lambda b, side: side(bed.mx[bed.mbody == b, 2])
        lo, hi = (st["mx"][bed.mbody == b, 2][bed.mx[bed.mbody == b, 2] == face(b, side)].mean(dtype=float) for b, side in ((6, np.max), (7, np.min)))
        give = [(lo - bed.z_floor - t) / bed.dx, (sim.z_lid - t - hi) / bed.dx]
        self.assertTrue(0.05 < max(map(abs, give)) < 1.0, give)                                  # cells: a plate struck like this runs ahead of the lid, so the two ways to say where it is differ
        h = hi - lo
        self.assertGreater(1.0 - fr["lid_height_um"] / 2.43, 0.05)
        F = st["F"][:n].astype(float) + np.eye(3)
        self.assertAlmostEqual(rd["solid_fraction"], (vol * np.linalg.det(F)).sum() / (bed.area * h), delta=LINE_READ)
        tall, load = np.cbrt(vol * np.linalg.det(F)), np.zeros(3)                              # a point stands for a cube of its volume
        part = np.clip(np.minimum(z + 0.5 * tall, 0.5 * (lo + hi) + 0.25 * h) - np.maximum(z - 0.5 * tall, 0.5 * (lo + hi) - 0.25 * h), 0.0, None) / tall
        self.assertGreater(((part > 0.0) & (part < 1.0)).sum(), 20)
        for q in np.flatnonzero(part):
            load[kind[q]] -= part[q] * vol[q] * stress(F[q], bed.materials[kind[q]])[2, 2] * np.linalg.det(F[q])
        np.testing.assert_allclose(rd["share_inside"], load / load.sum(), atol=1e-4)           # the engine takes the strain in float32
        self.assertAlmostEqual(rd["p_inside_gpa"] / (load.sum() / (0.5 * bed.area * h)), 1.0, delta=1e-4)
        behind = [[100.0 * vol[(kind == k) & side].sum() / vol[kind == k].sum() for k in (0, 1)] + [0.0] for side in (z < lo, z > hi)]
        np.testing.assert_allclose([rd["beyond_floor_pct"], rd["beyond_lid_pct"]], behind, atol=1e-9)
        self.assertAlmostEqual(fr["bed_shear"][0], shear, delta=1e-6 * abs(shear))
        k = np.clip(np.floor(layers_at), 0, 7)
        layers = np.array([np.average(v[k == q, 0], weights=m[:n][k == q]) if (k == q).any() else np.nan for q in range(8)])
        np.testing.assert_allclose(fr["layers_vx"], layers, rtol=1e-6)
        #  the plates hand on what the walls push and what they lose of their own speed themselves; the entries of the plates are empty
        handed, by_wall = fr["lid_by_body_gpa"], (lid + pz()[7] - before[7]) / unit
        self.say(f"six grains between plates: height {fr['lid_height_um']:.3f} um, solid {rd['solid_fraction']:.4f}, AM carries {rd['share_inside'][0]:.3f} inside, {handed[0] / handed.sum():.3f} at the upper plate; shear of the bed {shear:.4f} "
                 f"(lid {fr['lid_shear'][0]:.4f}); loads on the grains {1e3 * handed.sum():.2f} MPa, by the momentum of the plate {1e3 * by_wall:.2f}, lid {1e3 * fr['p_lid_gpa']:.2f}")
        self.assertGreater(handed.sum(), 0.01)
        self.assertLessEqual(abs(handed.sum() - by_wall) / max(handed.sum(), fr["p_lid_gpa"]), LINE_HANDED)
        self.assertEqual([*handed[6:], *fr["floor_by_body_gpa"][6:]], [0.0] * 4)

    def test_flat_layers_of_known_stress(self):
        """AM below, SE above, 9 cells together, both under 300 MPa and held sideways: the pressure inside is 300 MPa wherever the boundary lies, and AM has its part of the band.  Set, not computed: the first
        reader (E's way: a point counts by its middle, the faces as they were made) said 267 MPa for 3.002 cells of AM."""
        SE, AM = E.material_se(sigma_y_gpa=0.426), E.material_am()
        cells, w, plate, worst = 8, 0.5, 3, [0.0, 0.0]
        am, se = (math.exp(strain_for(0.3, q)) for q in (AM, SE))                              # height under 300 MPa / height before
        for low in (3.002, 3.006, 2.25, 2.4, 6.7):
            made = np.array([low / am, (9.0 - low) / se])
            bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (w, w, made[0] / cells), 0), E.Box((0.0, 0.0, made[0] / cells), (w, w, made.sum() / cells), 1)], materials=(AM, SE), friction=np.full((2, 2), 0.5),
                                    box_um=(w, w, 2.0), cells_per_um=cells, lid_um=made.sum() / cells)
            E.start("cpu", threads=1)
            sim = S.ShearEngine(S.with_plates(bed, plate), mu_floor=1.0, mu_lid=1.0, transfer="double", **RULES)
            st, b, J = sim.state(), sim.bed, np.array([am, se, am, am])
            was, now = (np.array([plate, plate + q[0], 0.0, plate + q.sum()]) for q in (made, np.array([low, 9.0 - low])))      # bottoms of AM, SE, lower and upper plate, in cells
            now += np.array([plate * am - plate, plate * am - plate, 0.0, plate * am - plate])
            for key, of in (("x", b.body), ("mx", b.mbody)):
                st[key][:, 2] = b.z_floor + b.dx * (now[of] + ((st[key][:, 2] - b.z_floor) / b.dx - was[of]) * J[of])
            st["F"][:, 2, 2] = J[b.body] - 1.0
            st["host"][0] = b.z_floor + (2 * plate * am + 9.0) * b.dx
            sim.set_state(st)
            got, share = sim.readings(), max(0.0, min(low, 6.75) - 2.25) / 4.5
            off = got["p_inside_gpa"] / 0.3 - 1.0, got["share_inside"][0] - share
            self.say(f"{low} cells of AM under {9.0 - low:.3f} of SE: pressure inside {300.0 * (1.0 + off[0]):.3f} MPa, part of AM {got['share_inside'][0]:.5f} (exact {share:.5f})")
            worst = [max(a, abs(q)) for a, q in zip(worst, off)]
            if low == 3.002:
                self.assertGreater(abs(sim.span()[1] - sim.span()[0] - 9.0 * b.dx) / b.dx, 0.01)                              # by the plates as made the bed is 0.011 cell thinner
        self.say(f"flat layers under 300 MPa: pressure inside within {100 * worst[0]:.3f} %, part of AM within {worst[1]:.5f}")
        self.assertLessEqual(max(worst), LINE_FLAT)

    def test_loads_by_grain(self):
        """Two balls that do not touch each other: what the plates hand to each of them is the change of its momentum."""
        sim, SE = two_balls(cells=6, plates=3, press=0.01, squeeze=0.05, rest=0)
        sim.frame()
        sim.side_v, sim.damping, bed = (0.01 * E.wave_speeds(SE)[0], 0.0), 0.0, sim.bed        # damping is a force too
        m, worst, loads = [sim.body_mass(b) for b in (0, 1)], 0.0, []
        for _ in range(6):
            before = np.array([m[b] * sim.body_velocity(b)[2] for b in (0, 1)])
            sim.run(20, 0.0)
            fr = sim.frame()
            lid, floor = fr["lid_by_body_gpa"][:2], fr["floor_by_body_gpa"][:2]
            gain = (np.array([m[b] * sim.body_velocity(b)[2] for b in (0, 1)]) - before) / (20 * sim.dt * bed.area)
            worst = max(worst, np.abs(floor - lid - gain).max() / lid.sum())
            loads.append(lid)
        self.say(f"two balls between plates: loads {np.round(1e3 * loads[-1], 2)} MPa (AM, SE); force that no change of momentum explains {worst:.1e} of the load")
        self.assertGreater(np.min(loads), 1e-3)
        self.assertLessEqual(worst, LINE_HANDED)

    def test_the_shear_reaches_the_bed(self):
        """A solid SE block, held at 300 MPa by the engine's servo as in a stage.  Second reader: between rubbing walls only the last cell gives way, the more so the farther the lid stands below a grid plane, and
        the block gets little of the shear.  Between plates it gets what the lid makes of it."""
        got = {}
        for plates, off in ((3, -0.45), (3, 0.0), (3, 0.25), (0, -0.45)):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=8, off=off, p=0.3, sigma_y=0.426, plates=plates, transfer="double", mu_floor=1.0, mu_lid=1.0)
            se = sim.bed.body == 0
            x0, v = sim.points()[se], 0.003 * E.wave_speeds(mat)[0]
            sim.side_v, sim.damping, sim.upright, load = (v, 0.0), damping_of_run_bed(sim, mat), True, 0.3
            while sim.lid_shear[0] < 0.08:
                sim.run(20, E.old.compute_two_stage_servo_velocity(load, 0.3, 0.002 * E.wave_speeds(mat)[0], 0.5))       # 2.5 times as firm it clatters on the plate
                fr = sim.frame()
                load = fr["p_lid_gpa"]
            by_place = np.polyfit(x0[:, 2], sim._around(sim.points()[se] - x0)[:, 0], 1)[0]
            got[plates, off] = fr["bed_shear"][0] / fr["lid_shear"][0]
            self.say(f"solid block, {plates or 'no'} cells of plate, lid {off:+.2f} cell from a grid plane: load {1e3 * fr['p_lid_gpa']:.0f} MPa, shear stress {1e3 * fr['shear_lid_gpa'][0]:.0f} MPa ({fr['shear_lid_gpa'][0] / (0.426 / math.sqrt(3.0)):.2f} of the yield in shear); "
                     f"shear of the block / of the lid {got[plates, off]:.3f} (from the places of its points {by_place / fr['lid_shear'][0]:.3f}); at the limit of friction {fr['at_limit_lid']:.2f}")
        for (plates, off), q in got.items():
            if plates:
                self.assertLessEqual(abs(q - 1.0), LINE_PLATE, off)
            else:
                self.assertLess(q, 0.5)


class Layer(Case):
    def test_pressed_by_load_it_rests_at_the_right_height(self):
        """A flat layer, one grain of 8 cells thick, whose height at 300 MPa is known by hand.  First reader: pressed to that HEIGHT the lid carries 11 to 17 % less when it stands just above half a cell than just below
        (the wall takes hold of whole planes of nodes).  That is a known property of the walls, left as it is.  The programs of the lid look at the LOAD, and pressed by load the height is right on both sides."""
        force, rest = {}, {}
        for off in (0.49, 0.51):
            E.start("cpu", threads=1)
            sim, mat, _ = pressed(cells=8, off=off, p=0.3, settle=600, sigma_y=0.426, transfer="double")
            exact = sim.z_lid
            sim.run(100, 0.0)
            force[off] = sim.frame()["p_lid_gpa"] / 0.3
            sim.damping, sim.upright, load = damping_of_run_bed(sim, mat), True, force[off] * 0.3
            for _ in range(80):
                sim.run(20, E.old.compute_two_stage_servo_velocity(load, 0.3, 0.005 * E.wave_speeds(mat)[0], 0.5))
                load = sim.frame()["p_lid_gpa"]
            self.assertAlmostEqual(load, 0.3, delta=0.003)
            rest[off] = (sim.z_lid - exact) * sim.inv_dx
        self.say("; ".join(f"flat layer, lid {off} cell above a grid plane: pressed by height it carries {force[off]:.3f} of the load; pressed by load it rests {rest[off]:+.4f} cell from the exact height" for off in force))
        self.assertLessEqual(max(map(abs, rest.values())), LINE_HEIGHT)
        self.assertTrue(0.80 < force[0.51] / force[0.49] < 0.92)                               # the known property


class Book(Case):
    def test_two_grains_sheared_with_the_damping_of_run_bed(self):
        """Second reader: two bodies sheared with damping, 23 % of the work in no account (they were hit at a hundredth of the wave speed and damped twenty times as hard as run_bed does).
        What is left over goes with the speeds of the lid (waves that the grid swallows, a drag of the grid in the shear) and with the engine's account of the stops; the damping has no part in it any more.
        The speed of the pressing was chosen after a look: at half of it 2.2 % too much is booked, and two balls of SE leave 1.7 and 5.3 % over at 0.0025 and 0.005."""
        sim, SE = two_balls()
        a = sim.frame()
        sim.side_v = (0.004 * E.wave_speeds(SE)[0], 0.0)
        while sim.lid_shear[0] < 0.15:
            sim.run(20, 0.0)
            fr = sim.frame()
        work = lambda q: q["w_lid"] + q["w_side"] + q["w_body"]
        self.say(f"two balls, damping {sim.damping:.1e}: left over {a['remainder'] / work(a):+.4f} of the work after pressing and rest, {fr['remainder'] / work(fr):+.4f} after a shear of {fr['lid_shear'][0]:.2f} (sideways {fr['w_side'] / work(fr):.2f} of all work; "
                 + ", ".join(f"{k[2:]} {fr[k] / work(fr):.3f}" for k in ("d_plastic", "d_friction", "d_rub", "d_slip", "d_stop", "d_damping")) + ")")
        self.assertGreater(fr["w_side"] / work(fr), 0.05)
        self.assertLessEqual(abs(fr["remainder"] / work(fr)), LINE_LEDGER)


class Guard(unittest.TestCase):
    def test_the_engine_is_the_one_this_was_written_on(self):
        self.assertEqual(E.CODE_SHA256, ENGINE_SHA256)


# ---------------------------------------------------------------------------
# Broken on purpose
# ---------------------------------------------------------------------------

MUTANTS = {
    # name: (text, text instead of it, tests that must go red)
    "while loading between plates the lid alone is asked": ("least, enough = min(float(p_lid), floor, inside),", "least, enough = float(p_lid),", "Stages.test_between_plates_a_hit_of_the_lid_is_not_the_load"),
    "while loading between plates the inside is not asked": ("least, enough = min(float(p_lid), floor, inside),", "least, enough = min(float(p_lid), floor),", "Stages.test_between_plates_halves_that_stand_apart_bear_nothing"),
    "while loading between plates the lid is not asked": ("least, enough = min(float(p_lid), floor, inside),", "least, enough = min(floor, inside),", "StagesOnDisk.test_two_grains_between_plates"),
    "slow only when the lid feels the load": ("max(float(p_lid), floor) >= enough:", "float(p_lid) >= enough:", "Stages.test_between_plates_the_lid_slows_down_in_time"),
    "slow and over only after 5 % of the height": ("was, self.porosity0 = self.porosity0, math.inf", "was, self.porosity0 = self.porosity0, self.porosity0", "Stages.test_between_plates_a_dense_bed_is_not_run_over"),
    "the servo starts from the least of the three": ("        s[\"p_last\"] = inside\n", "        s[\"p_last\"] = least\n", "Stages.test_between_plates_the_servo_starts_from_the_load_inside"),
    "the opening looks at the floor too": ("        if s[\"phase\"] == \"load\":\n            self.pressed(", "        if not stay:\n            self.pressed(", "Stages.test_between_plates_the_opening_is_that_of_the_engine"),
    "the other lid program asks the lid alone": ("            if self.phase == \"load\":\n                self.pressed(z, p_mean, p_max)", "            if self.phase == \"load\":\n                super().update(z, p_mean, p_max)", "Stages.test_the_other_lid_program_between_plates"),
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
    "way of the lid not saved": ("out[\"host\"], self.side_travel, self.bed_shear", "out[\"host\"], 0.0 * self.side_travel, self.bed_shear", "Bed.test_saved_and_gone_on"),
    "E's text repeated with a slip": ("closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and floor == 0 and share == 0.0)", "closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and share == 0.0)", "Same.test_without_friction_it_is_the_engine"),
    "ratio of the lid program taken from the plan of the hold too": ("if self.phase == \"load\" else 0.0", "if self.phase != \"unload\" else 0.0", "Program.test_sideways_with_the_press"),
    #  the shear received, and what is finished
    "shear counted as way / height of the end": ("got=self.s[\"got\"] + way / (0.5 * (self.s[\"z\"] + z) - self.p[\"z_floor\"])", "got=(self.s[\"way\"] + way) / (z - self.p[\"z_floor\"])", "Program.test_the_shear_received_is_the_sum_of_way_over_height"),
    "the same in the path": ("(s[\"z\"] - low + 0.5 * (z - s[\"z\"]) * m / n)", "(self.p[\"z_lid0\"] - low)", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "shear of the lid with the first height": ("np.array(side) * self.dt / (high - low)", "np.array(side) * self.dt / (self.bed.z_lid0 - self.bed.z_floor)", "StagesOnDisk.test_a_block"),
    "finished shear measured anew after a restart": ("        if self.s[\"asked\"] != self.side.after:\n", "        if True:\n", "Program.test_a_finished_shear_stays_finished"),
    "the same in the path, always": ("        if n < 2 and (was != now or s[\"v_side\"] != self.v_side):\n            if was[n][2] != now[n][2]:\n", "        if n < 2:\n            if True:\n", "Stages.test_cut_after_any_frame_it_goes_on_as_if_nothing_had_happened"),
    "another target taken up without a word": ("side=asdict(self.side_program), shear_code_sha256", "shear_code_sha256", "StagesOnDisk.test_a_block"),
    "a stage that is over may be changed": ("if was[n] != now[n] and not (n == 1 and longer):", "if False:", "Stages.test_what_is_over_cannot_be_changed"),
    "a longer last stage is told as a third one": ("stages=s[\"stages\"][:1] if longer else list(s[\"stages\"])", "stages=list(s[\"stages\"])", "Stages.test_what_is_over_cannot_be_changed"),
    #  the path
    "shear that ends a step late": ("return min(self.plan()[0], math.floor(left + 0.5)), left", "return min(self.plan()[0], math.ceil(left + 0.5)), left", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "stage B sheared like A": ("left = self._steps_left(self.shears[self.half] - self.s[\"got\"]", "left = self._steps_left(self.shears[0] - self.s[\"got\"]", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "steps with shear do not count for the stage": ("            s[\"sheared\"] = m + 0.5 >= left\n", "            s[\"sheared\"] = m + 0.5 >= left\n            s[\"hold\"] -= m\n", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "short stage not noticed": ("if have < 1 or need > have + 1e-6:", "if have < 1:", "Stages.test_a_stage_that_is_too_short_is_refused_at_the_start Stages.test_what_is_over_cannot_be_changed"),
    "stage B held at the load of A": ("        self.p.update(self.halves[self.half])\n        self.s.update(phase=\"load\"", "        self.p.update(dict(self.halves[self.half], target_gpa=self.halves[0][\"target_gpa\"]))\n        self.s.update(phase=\"load\"", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "second load at full speed": ("slow = self.half == 1", "slow = False", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "one name for the states of both halves": ("RunFiles=PathFiles if path else E.RunFiles", "RunFiles=E.RunFiles", "StagesOnDisk.test_a_block"),
    "servo looks at the last frame after all": ("self.side.servo_mean_frames > 1:", "self.side.servo_mean_frames > 1000:", "Stages.test_the_servo_may_look_at_a_running_mean"),
    "the running mean ends with the stage": ("        if stay and self.side.servo_mean_frames > 1:", "        if stay and s[\"phase\"] == \"hold\" and self.side.servo_mean_frames > 1:", "Stages.test_a_longer_last_stage_is_the_stage_asked_for_at_once"),
    "a plate of two cells passes": ("cells < 3:", "cells < 2:", "Plates.test_what_is_added_to_a_bed"),
    "lowest load of nought forgotten": ("p_low=p if first else min(p, s[\"p_low\"])", "p_low=min(p, s[\"p_low\"] or math.inf)", "Stages.test_the_servo_may_look_at_a_running_mean"),
    "servo that clatters not refused": ("if firm >= 2 * frames - 1:", "if False:", "Stages.test_the_command_line_hands_everything_on"),
    "plates that slide along the walls not refused": ("if plate_cells and mu_plate > 0.0 and min(mu_floor, mu_lid) <= 0.0:", "if False:", "Stages.test_the_command_line_hands_everything_on"),
    "shear without friction not refused": ("if max(side.a_shear, side.b_shear) > 0.0 and min(", "if False and min(", "Stages.test_the_command_line_hands_everything_on"),
    "a quarter of a step is one step": ("return min(self.plan()[0], math.floor(left + 0.5)), left", "return min(self.plan()[0], max(1, math.floor(left + 0.5))), left", "Stages.test_less_than_half_a_step_is_none_on_every_way"),
    "a shear that falls short is told as done": ("done=bool(s[\"sheared\"])", "done=True", "Stages.test_a_shear_that_falls_short_is_told"),
    "shear of the bed since the start of the run, not of the stage": ("bed_shear=self._bed_shear() - s[\"bed_from\"]", "bed_shear=self._bed_shear()", "Stages.test_what_the_bed_gets_of_a_shear"),
    "state saved before the frame is written": ("        if halt and n and self.steps - before == n:\n", "        if False:\n", "StagesOnDisk.test_a_block"),
    "a branch may change what it does not say": ("            if other:\n", "            if False:\n", "StagesOnDisk.test_a_block"),
    #  records and damping
    "wall without friction at its limit": ("        if ti.static(self.mu_floor > 0.0):                                         # a wall", "        if ti.static(True):                                         # a wall", "NodeLaw.test_a_wall_without_friction_is_never_at_its_limit"),
    "no damping while the lid goes sideways": ("            self._vertical_speeds(k_hi, damping)\n", "            self._vertical_speeds(k_hi, 0.0)\n", "Damping.test_vertical_speed_only"),
    "damping brakes the sideways motion": ("        if self.vertical and damping > 0.0:\n", "        if False:\n", "Damping.test_vertical_speed_only"),
    "arms without shear damped by the engine's rule": ("speed * self.side.direction[1]), stay, STAGES[self.half]", "speed * self.side.direction[1]), stay and speed > 0.0, STAGES[self.half]", "Stages.test_the_arms_differ_by_the_shear_and_by_nothing_else"),
    "damping booked before the walls answer": ("        if self.vertical:\n            self._damping_at_contacts(self.damping)\n", "", "Damping.test_a_block_at_rest_loses_nothing Book"),
    #  plates
    "plates that yield": ("NO_YIELD = 1e6 ", "NO_YIELD = 0.1 ", "Plates.test_what_is_added_to_a_bed Plates.test_the_shear_reaches_the_bed"),
    "plates with the friction of AM": ("friction[:nm, :nm] = bed.friction", "friction[:nm, :nm] = bed.friction\n    friction[nm, :nm] = friction[:nm, nm] = bed.friction[0]", "Plates.test_what_is_added_to_a_bed"),
    "bed read from wall to wall": ("return self.bed.z_floor + self.plate, self.z_lid - self.plate", "return self.bed.z_floor, self.z_lid", "Plates.test_no_reading_counts_the_plates StagesOnDisk.test_two_grains_between_plates"),
    "plates counted as solid": ("            if b < self.n_grains:\n                m, vol, z", "            if b >= 0:\n                m, vol, z", "Plates.test_no_reading_counts_the_plates"),
    "band from the faces as they were made": ("self.readings_between(*self.faces())", "self.readings_between(*self.span())", "Plates.test_no_reading_counts_the_plates"),
    "a point in or out of the band by its middle": ("part = ti.min(1.0, (0.25 * (high - low) + 0.5 * side - ti.abs(z - 0.5 * (low + high))) / side)", "part = ti.cast(ti.abs(z - 0.5 * (low + high)) <= 0.25 * (high - low), ti.f64)", "Plates.test_flat_layers_of_known_stress"),
    "points of the plates in the shear of the bed": ("                if self.body[p] >= self.n_grains:\n", "                if self.body[p] < 0:\n", "Plates.test_no_reading_counts_the_plates"),
    "loads of the walls left in the list of the grains": ("                out[k][self.n_grains:] = 0.0\n", "                pass\n", "Plates.test_no_reading_counts_the_plates StagesOnDisk.test_two_grains_between_plates"),
    "friction of the plates left out of the loads": ("ti.cast(self.ns.p_n[p][2], ti.f64) + self.ns.p_tau[p][2]", "ti.cast(self.ns.p_n[p][2], ti.f64)", "Plates.test_loads_by_grain"),
    "grains at the upper plate not found": ("(z < low + 4.0 or z > high - 4.0)", "z < low + 4.0", "Plates.test_loads_by_grain"),
    "lid program sees the plates as bed": ("z_floor=k[\"z_floor\"] + 2.0 * made[-1].plate)", "z_floor=k[\"z_floor\"])", "StagesOnDisk.test_two_grains_between_plates"),
    "lid program sees the plates as solid": ("k.update(solid_volume=volume, z_floor", "k.update(z_floor", "StagesOnDisk.test_two_grains_between_plates"),
    "step clock without the plates": ("replace(m, name=\"AM\") if m.name == PLATE else m", "m", "Plates.test_what_is_added_to_a_bed"),
    #  the old programs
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
