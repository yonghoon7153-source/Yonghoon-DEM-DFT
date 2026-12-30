#!/usr/bin/env python3
"""Tests of suyoung_3d_release_dev.py (opening in small steps, stress inside by material, ties between grains).  DEVELOPMENT_DATA_ONLY, physics_result false.

The lines below were fixed before the first run (where something was chosen after a look, the test says so).  Everything on ONE CPU thread.  A block fills the periodic box sideways (3 x 3
cells): it has no free side, what happens in it happens along the height alone and can be worked out by hand.

  NodeLaw    one grid node with ties: hand cases; random nodes against the law (written apart from the solver)
  Stress     the sums of the engine against plain numpy, for strains drawn at random; a confined block: side stress = nu / (1 - nu) x axial stress, two materials one over the other
  Program    the opening with a spring in place of the points: loads at the stops, heights, speeds, cut anywhere and gone on, states of other lid programs, what is refused
  Opening    a block that yielded: heights and side stress on the way down and what is left of the side stress when the lid is gone, against the hand calculation; files on the disk; an
             opening cut at a stop goes on bit for bit; without a program and without ties every number is the engine's
  Ties       two blocks pulled apart or sideways: tied they are one piece; they part at strength x area, wherever the seam lies in the grid; the energy it takes; then they are free
  Map        which surface points are tied: against the areas of the contact reader; strength of a contact by hand (needs SciPy)
  Bed        six balls pressed and opened with ties: books, momentum, cut and gone on bit for bit

  python test_suyoung_3d_release_dev.py                    all
  python test_suyoung_3d_release_dev.py NodeLaw Ties       chosen classes
  python test_suyoung_3d_release_dev.py --mutants [name]   breaks the program on purpose, one change at a time: the named test must go red
$RELEASE_DEV: another file in place of suyoung_3d_release_dev.py.
"""
from contextlib import redirect_stdout
from dataclasses import replace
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

import numpy as np

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

# --- lines, fixed before the first run -----------------------------------------------------------------------------------
LINE_HAND = 1e-6              # hand cases at one node, speed
LINE_LAW = 1e-5               # random nodes: left-over of the law / speed (the engine's own line)
LINE_SUMS = 1e-5              # stress sums against numpy / largest of them
LINE_SIDE = 0.01              # confined block: side stress / axial stress against the hand value, relative
LINE_AXIAL = 0.01             # axial stress inside against the load of the lid
LINE_LAYER = 0.05             #   the same in a layer of 8 cells that meets another one (set after the first look, 3 %: the last two cells at a seam carry too much or too little)
LINE_STOP = 0.01              # mean load at a stop against the one asked for, relative, or
LINE_STOP_GPA = 1e-4          #   so much
LINE_HEIGHT = 0.02            # height of the block on the way down against the hand calculation, cells
LINE_LEFT = 0.03              # side stress left when the lid is gone, relative
LINE_SEAM = 0.005             # tied blocks: opening or slip at the seam, cells
LINE_PULL = 0.02              # mean stress of the pulled blocks against the balance of forces
LINE_STRETCH = 0.05           # their lengthening against the hand value
LINE_PART = 0.06              # pull at which they part / strength (0.04 before the first look; the nodes of a seam do not all bear the same, and a tie that may open by 0.012 cells evens
                              #   that out only in part: 0.96 to 1.05; by 0.004 cells 0.93 to 1.03)
LINE_AREA = 0.03              # what the ties of all nodes bear together / (strength x area)
LINE_WORK = 0.05              # energy it takes to part them / (strength x opening x area)
LINE_FREE = 1e-6              # after that: change of their speed in 200 steps / speed
LINE_MADE = 0.01              # energy that appears from nowhere / energy at stake (the engine's own line)


def module():
    name = "release_dev_under_test"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, Path(os.environ.get("RELEASE_DEV", HERE / "suyoung_3d_release_dev.py")))
        sys.modules[name] = mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    return sys.modules[name]


R = module()
S, E = R.S, R.E
SECONDS = []
BITS = True                   # one thread: the same run twice is the same to the last bit (on_card.py puts this off)
RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap")
SE = E.Material("SE", 22.06, 0.36, 1e6, 1.0)                    # does not yield


class Case(unittest.TestCase):
    def setUp(self):
        E.start("cpu", threads=1)
        t0 = time.process_time()
        self.addCleanup(lambda: SECONDS.append((time.process_time() - t0, self.id().split(".", 1)[1])))

    def say(self, text):
        print(f"\n  [{type(self).__name__}] {text}", end="", flush=True)


# ---------------------------------------------------------------------------
# Known answers
# ---------------------------------------------------------------------------

def lame(mat):
    return mat.e_gpa / (2 * (1 + mat.nu)), mat.e_gpa * mat.nu / ((1 + mat.nu) * (1 - 2 * mat.nu))


def kirchhoff(F, mat):
    """Cauchy stress x volume as pressed of the engine's law, for the elastic strain F."""
    mu, lam = lame(mat)
    U, s, _ = np.linalg.svd(F)
    e = np.log(s)
    return U @ np.diag(2 * mu * e + lam * e.sum()) @ U.T


class HandBlock:
    """A block that cannot widen, pressed once and opened: elastic log strains (a, a, b); the volume is elastic, a + a + b = log of its height / the first one."""

    def __init__(self, mat):
        self.mat, self.a, self.b = mat, 0.0, 0.0
        self.mu, self.lam = lame(mat)

    def to(self, e):
        """Height to exp(e) of the first one."""
        self.b += e - (2 * self.a + self.b)
        over, most = self.b - self.a, self.mat.sigma_y_gpa / (2 * self.mu)
        if abs(over) > most:                                   # what is too much goes into plastic strain: the volume stays
            third, over = (2 * self.a + self.b) / 3, math.copysign(most, over)
            self.a, self.b = third - over / 3, third + 2 * over / 3
        return self

    def _of(self, e):
        v = 2 * self.a + self.b
        return -(2 * self.mu * e + self.lam * v) * math.exp(-v)

    axial = property(lambda self: self._of(self.b))
    side = property(lambda self: self._of(self.a))
    log_height = property(lambda self: 2 * self.a + self.b)

    def until(self, p, step):
        """In small steps of the height until the axial pressure is p."""
        up = self.axial < p
        while (self.axial < p) is up:
            self.to(self.log_height + (-step if up else step))
        return self


# ---------------------------------------------------------------------------
# One node
# ---------------------------------------------------------------------------

def solve(nodes, shear=1.0, **kw):
    size = [len(nodes), sum(len(q["m"]) for q in nodes), sum(len(q["n"]) for q in nodes) + 1]
    ns = R.BondNodes(*size, shear=shear, **kw)
    ns.put(nodes)
    hold, p = np.zeros(size[2], np.float32), 0
    for i, q in enumerate(nodes):
        hold[p: p + len(q["n"])] = np.asarray(q["hold"])[ns._order[i][1]]
        p += len(q["n"])
    ns.p_hold.from_numpy(hold)
    ns.side[None] = (0.0, 0.0)
    ns.solve(0.0)
    return ns.get(), ns


def misses_law(q, r, shear):
    """How far speeds and impulses miss the law (speed units): written from the law, not from the solver.  Of every pair: with the impulse taken back the two bodies close with c.  Faster
    than allowed: pushed until they are not.  Apart: pulled until they are not, or as hard as the tie bears.  Between: nothing."""
    m, dv, worst = q["m"], np.zeros_like(q["v"]), 0.0
    for p, (a, b) in enumerate(itertools.combinations(range(len(m)), 2)):
        w, n = 1.0 / m[a] + 1.0 / m[b], q["n"][p] / np.linalg.norm(q["n"][p])
        lam, tau, rel = r["lam"][p], r["tau"][p], r["v"][a] - r["v"][b]
        c = rel @ n + w * lam
        right = (c - q["allow"][p]) / w if c > q["allow"][p] else max(c / w, -q["hold"][p]) if c < 0.0 else 0.0
        t = tau + (rel - (rel @ n) * n) / w
        most = q["mu"][p] * max(lam, 0.0) + shear * q["hold"][p]
        size = np.linalg.norm(t)
        worst = max(worst, abs(lam - right) * w, np.linalg.norm(tau - (t * most / size if size > most else t)) * w)
        dv[a] -= (lam * n + tau) / m[a]
        dv[b] += (lam * n + tau) / m[b]
    return max(worst, np.abs(q["v"] + dv - r["v"]).max())


class NodeLaw(Case):
    def nodes(self, seed, holds=(0.0, 0.05, 0.3, 50.0), count=240):
        rng, out = np.random.default_rng(seed), []
        for i in range(count):
            n = 2 + i % 4
            pairs = n * (n - 1) // 2
            x = rng.normal(size=(n, 3))                                 # places: normals from a to b, as mass gradients give them
            nn = np.array([x[b] - x[a] for a, b in itertools.combinations(range(n), 2)])
            out.append(dict(m=rng.uniform(0.3, 1.0, n), v=rng.normal(size=(n, 3)), n=nn / np.linalg.norm(nn, axis=1)[:, None], mu=rng.choice([0.0, 0.25, 0.5], pairs),
                            allow=rng.choice([0.0, 0.0, 0.3], pairs), hold=rng.choice(holds, pairs)))
        return out

    def test_two_bodies_by_hand(self):
        x, y = np.eye(3)[0], np.eye(3)[1]
        two = lambda va, vb, hold, allow=0.0, mu=0.0: dict(m=np.array([2.0, 1.0]), v=np.array([va, vb], float), n=x[None], mu=[mu], allow=[allow], hold=[hold])
        cases = [("apart, the tie bears half", two(-x, x, 0.5), (-0.75 * x, 0.5 * x)), ("apart, held", two(-x, x, 100.0), (-x / 3, -x / 3)), ("apart, no tie", two(-x, x, 0.0), (-x, x)),
                 ("slides, the tie bears half", two(y, -y, 0.5), (0.75 * y, -0.5 * y)), ("slides, held", two(y, -y, 100.0), (y / 3, y / 3)),
                 ("closes as slowly as it may", two(x, 0.0 * x, 0.1, allow=1.5), (x, 0.0 * x)), ("closes too fast", two(x, 0.0 * x, 0.1, allow=0.25), (0.75 * x, 0.5 * x)),
                 ("pressed and slides: friction and tie", two(x + y, 0.0 * x, 0.1, mu=0.3), (2 / 3 * x + (1 - 0.15) * y, 2 / 3 * x + 0.3 * y))]
        out, _ = solve([q for _, q, _ in cases])
        for (name, _, want), got in zip(cases, out):
            with self.subTest(name):
                np.testing.assert_allclose(got["v"], np.array(want), atol=LINE_HAND)

    def test_random_nodes_obey_the_law(self):
        for shear in (1.0, 0.4):
            nodes = self.nodes(7)
            out, ns = solve(nodes, shear=shear, tol=1e-9, max_sweeps=20000)
            miss = [misses_law(q, r, shear) for q, r in zip(nodes, out)]
            self.say(f"240 nodes, shear {shear:g}: law missed by {max(miss):.1e} at most, {sum((r['lam'] < -1e-9).sum() for r in out)} pairs pull, {ns.totals()['unsolved']} unsolved")
            self.assertLess(max(miss), LINE_LAW)
            self.assertGreater(sum((r["lam"] < -1e-9).sum() for r in out), 50)

    def test_with_nothing_tied_it_is_the_old_law(self):
        nodes = self.nodes(3, holds=(0.0,))
        size = [len(nodes), sum(len(q["m"]) for q in nodes), sum(len(q["n"]) for q in nodes) + 1]
        old = E.NodeSystem(*size)
        old.put(nodes)
        old.solve(0.0)
        for a, b in zip(solve(nodes)[0], old.get()):
            np.testing.assert_allclose(a["v"], b["v"], atol=1e-13)                      # the last digit: the compiler orders the terms anew


# ---------------------------------------------------------------------------
# Stress inside
# ---------------------------------------------------------------------------

def layers(mats, high=6, gap=0.05, cells=1.0):
    """Blocks of so many cells one over the other on the floor, the lid a little above; friction none."""
    side = 3.0 / cells
    bodies = [E.Box((0.0, 0.0, i * high / cells), (side, side, (i + 1) * high / cells), i) for i in range(len(mats))]
    top = len(mats) * high / cells
    bed = E.bed_from_bodies(bodies, materials=tuple(mats), friction=np.zeros((len(mats), len(mats))), box_um=(side, side, top + 2.0 / cells), cells_per_um=cells, lid_um=top + gap / cells)
    return bed


class Stress(Case):
    def test_sums_against_numpy(self):
        am = E.material_am()
        bed = E.bed_from_bodies([E.Sphere((1.0, 1.0, 1.0), 0.9, 0), E.Sphere((2.6, 2.4, 1.2), 0.8, 1), E.Box((0.0, 0.0, 2.4), (4.0, 4.0, 3.4), 1)], materials=(am, SE), friction=np.zeros((2, 2)),
                                box_um=(4.0, 4.0, 5.0), cells_per_um=5, lid_um=4.0)
        sim = R.ReleaseEngine(bed, **RULES)
        st, rng = sim.state(), np.random.default_rng(5)
        st["F"] = rng.normal(scale=0.03, size=st["F"].shape).astype(np.float32)
        sim.set_state(st)
        got, z, h = sim.readings(), st["x"][:, 2] - bed.z_floor, bed.z_lid0 - bed.z_floor
        want, solid, size = np.zeros((2, 6)), np.zeros(2), 0.0
        for p in np.flatnonzero(np.abs(z - 0.5 * h) <= 0.25 * h):
            b = bed.body[p]
            m, F = bed.body_material[b], np.eye(3) + st["F"][p].astype(float)
            t = kirchhoff(F, bed.materials[m])
            want[m] -= bed.body_pvol[b] * np.array([t[0, 0], t[1, 1], t[2, 2], t[1, 2], t[0, 2], t[0, 1]])
            solid[m] += bed.body_pvol[b] * np.linalg.det(F)
            size += bed.body_pvol[b] * np.linalg.norm(t)
        slab = 0.5 * h * bed.area
        self.assertGreater(solid.min(), 0.0)
        off = np.abs(np.array(got["stress_inside_gpa"]) - want / slab).max() / (size / slab)      # random strains cancel in the sum: measured against the sum of their sizes
        self.say(f"stress sums miss numpy by {off:.1e}")
        self.assertLess(off, LINE_SUMS)
        np.testing.assert_allclose(got["solid_inside"], solid / slab, rtol=LINE_SUMS)
        self.assertAlmostEqual(sum(q[2] for q in got["stress_inside_gpa"]), got["p_inside_gpa"], delta=LINE_SUMS * size / slab)

    def test_a_confined_block_and_two_materials(self):
        am = replace(E.material_am(), sigma_y_gpa=1e6)
        for mats in ((SE,), (SE, am), (am, SE)):
            bed = layers(mats, high=8 if len(mats) > 1 else 14)
            sim, (cp, _) = R.ReleaseEngine(bed, **RULES), E.wave_speeds(SE)
            sim.damping = 0.02
            way = 0.02 * (bed.z_lid0 - bed.z_floor)
            n = int(way / (0.004 * cp * sim.dt))
            sim.run(n, -way / (n * sim.dt))
            sim.run(3000, 0.0)
            sim.damping = 0.0                                       # the engine's damping takes c / (1 + c) of what the stress gives a wall in every step: the lid would read 2 % too little
            sim.frame()
            sim.run(200, 0.0)
            fr, got = sim.frame(), sim.readings()
            for m, mat in enumerate(mats):
                inside = np.array(got["stress_inside_gpa"][m]) / got["solid_inside"][m]
                ratio = mat.nu / (1 - mat.nu)
                self.say(f"{'over'.join(q.name for q in mats)}: {mat.name} axial {inside[2]:.4f} lid {fr['p_lid_gpa']:.4f} GPa, side / axial {inside[0] / inside[2]:.4f} (hand {ratio:.4f})")
                self.assertAlmostEqual(inside[2] / fr["p_lid_gpa"], 1.0, delta=LINE_AXIAL if len(mats) == 1 else LINE_LAYER)
                self.assertAlmostEqual(inside[0] / inside[2] / ratio, 1.0, delta=LINE_SIDE)
                self.assertAlmostEqual(inside[1] / inside[2] / ratio, 1.0, delta=LINE_SIDE)
                self.assertLess(np.abs(inside[3:]).max(), 1e-3 * inside[2])


# ---------------------------------------------------------------------------
# The program of the lid, with a spring in place of the points
# ---------------------------------------------------------------------------

class Spring:
    """load = stiff x (way below 1.9) ^ power; what the lid program sees is a height and loads.  The step is such that the servo closes a gap within about 500 steps, as in the bed of stage 3 at
    300 MPa (chosen after the first look: with a spring that answers in 28 steps the mean over 400 steps came too late and the lid swung)."""
    BASE = dict(target_gpa=0.3, v_wall=0.02, dt=6e-4, z_lid0=2.0, z_floor=1.0, dx=0.05, solid_volume=0.4, box_area=1.0, hold_steps=400, max_unload_steps=50000, detach_confirm_steps=40, detach_rest_steps=40,
                servo_kp=2.0)
    WAVE = 6.0

    def __init__(self, stiff=60.0, power=2.0, **program):
        self.stiff, self.power, self.p = stiff, power, dict(self.BASE, **program)

    def load(self, z):
        return self.stiff * max(0.0, 1.9 - z) ** self.power

    def height(self, load):
        return 1.9 - (load / self.stiff) ** (1.0 / self.power)

    def schedule(self, release, **k):
        return R.ReleaseSchedule(release, self.WAVE, **dict(self.p, **k))

    def go(self, sch, z, frames=10 ** 6):
        rows = []
        while sch.status is None and len(rows) < frames:
            phase, mode, wish, (n, v), loads = sch.phase, sch.s.get("mode"), sch.s.get("wish"), sch.plan(), []
            for _ in range(n):
                z = sch.move(z, v)
                loads.append(self.load(z))
            sch.update(z, float(np.mean(loads)), float(np.max(loads)))
            rows.append(dict(phase=phase, mode=mode, wish=wish, n=n, v=v, z=z, load=float(np.mean(loads)), stop=sch.s.get("stop")))
        return rows, z


def noted(sch):
    """What a state on the disk keeps of a lid program."""
    return json.loads(json.dumps(sch.dump()))


class Program(unittest.TestCase):
    RELEASE = dict(stops_gpa=(0.1, 0.03, 0.01), fold_steps=4000, rest_steps=4000, free_mach=0.001, cap_mach=0.01, mean_frames=2)

    def test_loads_heights_and_speeds(self):
        spring, r = Spring(), R.ReleaseProgram(**self.RELEASE)
        sch = spring.schedule(r)
        rows, _ = spring.go(sch, 2.0)
        told = sch.report()
        self.assertEqual(sch.status, "OK")
        self.assertEqual([q["asked_gpa"] for q in told["stops"]], [0.1, 0.03, 0.01])
        start = spring.height(np.mean([q["load"] for q in rows if q["phase"] == "hold"][-1]))
        for q in told["stops"]:
            self.assertAlmostEqual(q["p_mean_gpa"] / q["asked_gpa"], 1.0, delta=LINE_STOP)
            h = spring.height(q["p_mean_gpa"]) - 1.0
            self.assertAlmostEqual(q["height_um"], h, delta=1e-4)
            self.assertAlmostEqual(q["rise_pct"], 100.0 * (h / (start - 1.0) - 1.0), delta=0.02)
            self.assertEqual(q["read_steps"], 2000)                                       # the second half of the rest
        self.assertAlmostEqual(told["height_free_um"], 0.9, delta=2e-3)            # the spring lets go at 1.9
        opened = [q for q in rows if q["phase"] == "unload"]
        self.assertLess(max(q["v"] for q in opened), 0.01 * Spring.WAVE * (1 + 1e-9))
        go = [q for q in opened if q["mode"] == "go"]
        self.assertGreaterEqual(min(q["v"] for q in go), 0.0)
        legs = {i: sum(q["n"] for q in go if q["wish"] <= a * 1.0001 and q["wish"] > b * 0.9999) for i, (a, b) in enumerate(((0.3, 0.1), (0.1, 0.03), (0.03, 0.01)))}
        for i, (a, b) in enumerate(((0.3, 0.1), (0.1, 0.03), (0.03, 0.01))):
            self.assertAlmostEqual(legs[i], 4000 * math.log(a / b), delta=60)          # 1/e in every 4000 steps, whole frames
        free = [q["v"] for q in opened if q["mode"] == "free"]
        self.assertAlmostEqual(free[-1], 0.001 * Spring.WAVE, delta=1e-4 * Spring.WAVE)
        self.assertLess(max([free[0]] + list(np.diff(free))), 0.06 * 0.001 * Spring.WAVE)      # it sets out softly

    def test_twice_as_slow_is_twice_as_long(self):
        spring, steps = Spring(), []
        for k in (1, 2):
            sch = spring.schedule(R.ReleaseProgram(**dict(self.RELEASE, fold_steps=4000 * k, rest_steps=4000 * k)))
            spring.go(sch, 2.0)
            steps.append(sch.report()["opened_steps"])
        self.assertAlmostEqual(steps[1] / steps[0], 2.0, delta=0.01)
        sch = R.ReleaseSchedule(R.ReleaseProgram(**self.RELEASE), Spring.WAVE, unit=2.0, **spring.p)
        spring.go(sch, 2.0)
        self.assertAlmostEqual(sch.report()["opened_steps"], steps[1], delta=1)          # the unit turns steps of the option into steps of the engine

    def test_cut_after_any_frame_it_goes_on_as_if_nothing_had_happened(self):
        spring, r = Spring(), R.ReleaseProgram(**self.RELEASE)
        whole = spring.schedule(r)
        rows, _ = spring.go(whole, 2.0)
        turns = [i for i, (a, b) in enumerate(zip(rows, rows[1:]), 1) if a["mode"] != b["mode"] or a["stop"] != b["stop"]]
        self.assertGreater(len(turns), 6)
        for cut in sorted({c + d for c in turns for d in (-1, 0, 1)} | {5, len(rows) - 1}):
            first = spring.schedule(r)
            some, z = spring.go(first, 2.0, cut)
            second = spring.schedule(r)
            second.restore(noted(first))
            more, _ = spring.go(second, z)
            self.assertEqual([q["z"] for q in some + more], [q["z"] for q in rows], cut)
            self.assertEqual(second.report(), whole.report())

    def test_it_opens_from_the_end_of_other_programs(self):
        spring, r = Spring(), R.ReleaseProgram(**self.RELEASE)
        plain = E.LidSchedule(**dict(spring.p, stop_after="hold"))
        _, z = spring.go(plain, 2.0)
        self.assertEqual(plain.status, "OK")
        for note in (noted(plain), dict(noted(plain), still=dict(met=True), rows=[[0, None, None, 1.0]], stages=[dict(stage="A")], hold=20)):      # a hold that ended before its longest time is over
            sch = spring.schedule(r)
            sch.restore(note)
            self.assertEqual((sch.phase, sch.s["mode"]), ("unload", "go"))
            spring.go(sch, z)
            self.assertEqual(sch.status, "OK")
            self.assertAlmostEqual(sch.report()["stops"][0]["p_mean_gpa"], 0.1, delta=1e-3)
            self.assertAlmostEqual(sch.report()["height_start_um"], z - 1.0, delta=1e-12)

    def test_it_may_end_at_the_last_stop(self):
        spring = Spring()
        sch = spring.schedule(R.ReleaseProgram(**dict(self.RELEASE, to_free=False)))
        rows, z = spring.go(sch, 2.0)
        self.assertEqual((sch.status, len(sch.report()["stops"])), ("OK", 3))
        self.assertAlmostEqual(spring.load(z), 0.01, delta=2e-4)

    def test_what_is_refused(self):
        spring = Spring()
        for bad in (dict(stops_gpa=()), dict(stops_gpa=(0.1, 0.1)), dict(stops_gpa=(0.1, 0.2)), dict(stops_gpa=(0.1, 0.0)), dict(fold_steps=0), dict(free_mach=0.0), dict(softer=-1.0)):
            with self.assertRaises(ValueError):
                R.ReleaseProgram(**dict(self.RELEASE, **bad))
        with self.assertRaisesRegex(E.Refused, "RELEASE_GOES_DOWN"):
            spring.schedule(R.ReleaseProgram(**dict(self.RELEASE, stops_gpa=(0.3, 0.1))))
        sch = spring.schedule(R.ReleaseProgram(**self.RELEASE))
        spring.go(sch, 2.0)
        other = spring.schedule(R.ReleaseProgram(**dict(self.RELEASE, stops_gpa=(0.2, 0.03, 0.01))))
        with self.assertRaisesRegex(E.Refused, "STOP_IS_OVER"):
            other.restore(noted(sch))


# ---------------------------------------------------------------------------
# A block pressed beyond yield and opened, on the disk
# ---------------------------------------------------------------------------

TALL = 5.0                    # um, 40 cells


def block(sigma_y=0.3, cells=8, high=TALL):
    """A block and the lid a tenth of its height above it: the lid program wants pores to close."""
    mat, w, h = E.Material("SE", 22.06, 0.36, sigma_y, 1.0), 3.0 / cells, 1.1 * high
    bed = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (w, w, high), 0)], materials=(mat,), friction=((0.0,),), box_um=(w, w, h + 0.5), cells_per_um=cells, lid_um=h)
    bed.info.update(cells_per_d_se=cells, d_se_um=1.0)
    return bed


class Opening(Case):
    RUN = dict(target_gpa=1.0, platen_mach=0.004, hold_steps=1500, damp_hold=0.05, damp_unload=0.05, slow_at=0.5, slow_factor=0.25, servo_kp=2.0, stop_after="unload", state_every_steps=0, max_unload_steps=60000)

    def go(self, d, name, **kw):
        with redirect_stdout(io.StringIO()):
            return R.run_bed(block(), d, name=name, engine_options=dict(RULES, n_colours=(1,)), **{**self.RUN, **kw})

    def test_a_yielded_block_on_the_way_down(self):
        r = R.ReleaseProgram(stops_gpa=(0.6, 0.3, 0.1, 0.03), fold_steps=1500, rest_steps=2500, mean_frames=3, firm=0.5, softer=0.0)      # a servo for a solid block: head of the program
        with tempfile.TemporaryDirectory() as d:
            rec = self.go(d, "whole", release=r)
            self.assertEqual(rec["status"], "OK")
            frames, names = E.read_frames(Path(d) / "whole.json"), sorted(q.name for q in Path(d).iterdir())
            told = rec["parts"][-1]["schedule"]
            for q in ("600", "300", "100", "30"):
                self.assertIn(f"whole.part1.state_end_stop_{q}MPa.npz", names)
            # cut at the second stop, gone on: the same numbers
            again = self.go(d, "again", release=r, resume=str(Path(d) / "whole.part1.state_end_stop_300MPa.npz"))
            rest = E.read_frames(Path(d) / "again.json")
            self.assertEqual(again["parts"][-1]["changed"], {})
            cut = [q["steps"] for q in frames if q.get("mode") == "rest" and q["stop"] == 1][-1]
            if BITS:
                self.assertEqual([q for q in rest if q["steps"] > cut], [q for q in frames if q["steps"] > cut])
        hand = HandBlock(E.Material("SE", 22.06, 0.36, 0.3, 1.0))
        more = 1.0 + rec["parts"][-1]["damping_per_step"]["unload"]                            # the engine's damping keeps this part of the load from the lid (0.7 % in so low a block)
        low = min(q["lid_height_um"] for q in frames if q["phase"] != "unload")                 # as low as it ever was: that sets what stays
        hand.to(math.log(low / TALL))
        top = hand.axial
        yielded, first = hand.side, frames[[q["phase"] for q in frames].index("unload") - 1]
        self.say(f"lowest {low:.5f} um, there by hand {top:.4f} GPa axial, {yielded:.4f} side; held at {first['p_lid_gpa']:.4f} and {first['lid_height_um']:.5f} um")
        for q, one in zip(R.stops_of(frames), told["stops"]):
            hand.until(q["lid_gpa"] * more, 1e-6)
            self.assertLess(abs(q["lid_gpa"] - q["asked_gpa"]), max(LINE_STOP * q["asked_gpa"], LINE_STOP_GPA))
            self.assertAlmostEqual(q["lid_gpa"], one["p_mean_gpa"], delta=1e-9)
            off = 8 * (q["height_um"] - TALL * math.exp(hand.log_height))
            self.say(f"asked {q['asked_gpa']:g} lid {q['lid_gpa']:.5f} floor {q['floor_gpa']:.5f} inside {q['inside_gpa']:.5f}: height off {off:+.4f} cells, side {q['side_in'][0]:.4f} (hand {hand.side:.4f})")
            self.assertLess(abs(off), LINE_HEIGHT)
            self.assertLess(abs(q["side_in"][0] - hand.side), LINE_SIDE * yielded)
            self.assertLess(abs(q["axial_in"][0] - q["lid_gpa"] * more), LINE_AXIAL * max(q["lid_gpa"], 0.1))
        hand.until(0.0, 1e-7)
        left = frames[-1]["stress_inside_gpa"][0][0] / frames[-1]["solid_inside"][0]
        self.say(f"lid gone: side stress left {left:.4f} (hand {hand.side:.4f}), axial {frames[-1]['stress_inside_gpa'][0][2]:.5f}")
        self.assertAlmostEqual(left / hand.side, 1.0, delta=LINE_LEFT)
        self.assertGreater(hand.side, 0.1)
        self.assertAlmostEqual(told["height_free_um"], TALL * math.exp(hand.log_height), delta=LINE_HEIGHT / 8)

    def test_without_program_and_ties_it_is_the_engine(self):
        with tempfile.TemporaryDirectory() as d:
            self.go(d, "ours", target_gpa=0.2)
            with redirect_stdout(io.StringIO()):
                E.start("cpu", threads=1)
                E.run_bed(block(), d, name="engine", engine_options=dict(RULES, n_colours=(1,)), **dict(self.RUN, target_gpa=0.2))
            ours, engine = (E.read_frames(Path(d) / f"{q}.json") for q in ("ours", "engine"))
        self.assertEqual(len(ours), len(engine))
        for a, b in zip(ours, engine):
            self.assertEqual({k: a[k] for k in b}, b)
        self.assertGreater(sum(q["phase"] == "unload" for q in engine), 20)


# ---------------------------------------------------------------------------
# Ties between two blocks
# ---------------------------------------------------------------------------

HIGH = 8                      # cells of each block


def two_blocks(shift=0.0, mu=0.0, part=1.0, gap=0.0, **tie):
    """Two blocks of SE one on the other, floating (floor 4 cells below, lid far above), or so many cells apart; all surface points of the seam tied, or those of a part of the width.  One cell
    = 1 um."""
    seam = 4.0 + HIGH + shift
    bed = E.bed_from_bodies([E.Box((0.0, 0.0, 4.0 + shift), (3.0, 3.0, seam), 0), E.Box((0.0, 0.0, seam + gap), (3.0, 3.0, seam + gap + HIGH), 0)], materials=(SE,), friction=((mu,),),
                            box_um=(3.0, 3.0, 26.0), cells_per_um=1, lid_um=26.0)
    z = (bed.mx[:, 2] - bed.z_floor) * 3.0
    at = np.flatnonzero(((np.abs(z - seam) < 1e-6) | (np.abs(z - seam - gap) < 1e-6)) & (bed.mx[:, 0] < part))
    n, tie = len(z), dict(dict(strength=1.0, opening=math.inf, shear=1.0), **tie)
    bonds = dict(to=np.full(n, -1, np.int32), area_um2=np.zeros(n), strength_gpa=np.zeros(n), opening_um=np.full(n, math.inf), shear=tie["shear"], told=dict(made="by hand"))
    bonds["to"][at], bonds["area_um2"][at], bonds["strength_gpa"][at], bonds["opening_um"][at] = 1 - bed.mbody[at], bed.marea[at] * 9.0, tie["strength"], tie["opening"]
    return bed, bonds, at


def pulls(sim, stress, along=2):
    """Body forces that pull the upper block one way and the lower one the other: at the seam they make this stress."""
    a = np.zeros((2, 3), np.float32)
    a[1, along] = stress / (HIGH / 3.0)                                                   # density 1; heights in box units
    a[0] = -a[1]
    sim.b_acc.from_numpy(a)


def engine_of(bed, bonds, **kw):
    bed.body_accel[:] = 1e-30                                                             # the engine leaves body forces out unless there are some
    return R.ReleaseEngine(bed, bonds=bonds, n_colours=(2,), **{**RULES, **kw})


class Ties(Case):
    def test_tied_they_are_one_piece(self):
        mu, lam = lame(SE)
        for along, stiff in ((2, lam + 2 * mu), (0, mu)):
            for shift in (0.0, 0.3):
                bed, bonds, at = two_blocks(shift, strength=50.0)
                sim, stress = engine_of(bed, bonds), 0.01 * stiff
                sim.damping = 0.05
                pulls(sim, stress, along)
                sim.run(3000, 0.0)
                side = bed.mbody[at]
                moved = (sim.mx.to_numpy() - bed.mx)[:, along] * 3.0
                moved -= 3.0 * np.round(moved / 3.0)
                seam = moved[at][side == 1].mean() - moved[at][side == 0].mean()
                F, half = np.eye(3) + sim.F.to_numpy().astype(float), np.zeros(2)
                for b in (0, 1):
                    half[b] = np.mean([kirchhoff(q, SE)[2, along] for q in F[bed.body == b]])
                z = bed.mx[:, 2]
                ends = [np.flatnonzero((bed.mbody == b) & (np.abs(z - z[bed.mbody == b].__getattribute__(("min", "max")[b])()) < 1e-9)) for b in (0, 1)]
                longer = moved[ends[1]].mean() - moved[ends[0]].mean()
                self.say(f"{'xyz'[along]} seam at +{shift:g}: moves {seam:+.4f} cells; mean stress {half[0] / stress:.4f} {half[1] / stress:.4f} (balance 0.5); ends {longer:.4f} cells apart (hand {0.01 * HIGH:.4f})")
                self.assertLess(abs(seam), LINE_SEAM)
                np.testing.assert_allclose(half / stress, 0.5, rtol=LINE_PULL)
                self.assertAlmostEqual(longer / (0.01 * HIGH), 1.0, delta=LINE_STRETCH)

    def test_without_ties_they_part_at_once(self):
        bed, bonds, _ = two_blocks()
        bonds["to"][:] = -1
        sim = engine_of(bed, bonds)
        pulls(sim, 0.01)
        sim.run(200, 0.0)
        v = [sim.body_velocity(b)[2] for b in (0, 1)]
        want = 200 * sim.dt * 0.01 / (HIGH / 3.0)
        self.assertAlmostEqual(v[1] / want, 1.0, delta=1e-3)
        self.assertAlmostEqual(v[0] / want, -1.0, delta=1e-3)

    def test_they_part_at_the_strength(self):
        strength, seen = 0.05, []
        for along, shift, part in ((2, 0.0, 1.0), (2, 0.25, 1.0), (2, 0.5, 1.0), (0, 0.0, 1.0), (0, 0.4, 1.0)):
            bed, bonds, at = two_blocks(shift, strength=strength, opening=0.012, part=part)
            sim = engine_of(bed, bonds)
            sim.damping, last = 0.002, None                                                # more would hold them back (0.05 and an opening of 0.02 cells: apart at 1.16, first look)
            pulls(sim, 1e-6, along)
            sim.run(1, 0.0)
            bears = float(sim.ns.p_hold.to_numpy()[: sim.ns.n_p[None]].sum()) / sim.dt / (strength * bed.area)
            self.assertAlmostEqual(bears, 1.0, delta=LINE_AREA)
            for k in range(1, 241):                                                       # 200 pieces to the strength, then on
                stress = strength * k / 200
                pulls(sim, stress, along)
                sim.run(40, 0.0)
                if (sim.bd_to.to_numpy() < 0).all():
                    last = stress / strength
                    break
            seen.append(last)
            self.say(f"{'xyz'[along]} seam at +{shift:g}: the nodes bear {bears:.4f}, apart at {last if last is None else round(last, 4)} of the strength")
            self.assertIsNotNone(last)
            self.assertAlmostEqual(last, 1.0, delta=LINE_PART)

    def test_the_energy_it_takes_and_then_they_are_free(self):
        (cp, _), wide = E.wave_speeds(SE), 0.4
        v0 = 0.002 * cp
        strength = 0.5 * HIGH / 3.0 * v0 ** 2 / (wide / 3.0)                               # half of the energy of motion, 2 x half m v^2
        bed, bonds, _ = two_blocks(0.2, strength=strength, opening=wide)
        bed.v[:, 2] = np.where(bed.body == 1, v0, -v0)
        sim = engine_of(bed, bonds, book_stops=False)
        start = sim.frame()
        for _ in range(200):
            sim.run(20, 0.0)
            if (sim.bd_to.to_numpy() < 0).all():
                break
        sim.run(1, 0.0)
        fr = sim.frame()
        want = strength * wide / 3.0 * bed.area
        lost = start["e_kinetic"] - fr["e_kinetic"] - fr["e_elastic"]
        self.say(f"ties took {fr['d_bond'] / want:.4f} of strength x opening x area; motion lost {lost / want:.4f}; left over {fr['remainder'] / want:+.4f}; steps {sim.steps}")
        self.assertAlmostEqual(fr["d_bond"] / want, 1.0, delta=LINE_WORK)
        self.assertAlmostEqual(lost / want, 1.0, delta=LINE_WORK)
        self.assertGreater(fr["remainder"], -LINE_MADE * start["e_kinetic"])
        self.assertEqual(fr["bonds_um2"], [0.0, 0.0, 0.0])
        before = sim._kinetic()[4]
        up = float(np.sum(sim.v.to_numpy()[bed.body == 1, 2]))
        sim.run(200, 0.0)
        self.assertAlmostEqual(float(np.sum(sim.v.to_numpy()[bed.body == 1, 2])) / up, 1.0, delta=1e3 * LINE_FREE)
        self.assertLess(abs(float(sim._kinetic()[4]) - float(before)), 1e-6)

    def test_coming_together_does_not_wear_them(self):
        bed, bonds, at = two_blocks(0.2, gap=0.4, strength=0.05, opening=0.1)
        cp, _ = E.wave_speeds(SE)
        bed.v[:, 2] = np.where(bed.body == 1, -0.0005 * cp, 0.0005 * cp)                      # slowly: they rebound with less than the ties bear
        sim = engine_of(bed, bonds)
        sim.run(int(0.6 / 3.0 / (0.001 * cp * sim.dt)), 0.0)                                   # half as far again as the gap
        apart = (sim.mx.to_numpy()[at][bed.mbody[at] == 1, 2].mean() - sim.mx.to_numpy()[at][bed.mbody[at] == 0, 2].mean()) * 3.0
        self.say(f"the gap of 0.4 cells is now {apart:.3f}, ties opened by {3.0 * sim.bd_open.to_numpy().max():.4f} cells at most")
        self.assertLess(apart, 0.2)
        self.assertTrue((sim.bd_to.to_numpy()[at] >= 0).all())
        self.assertLess(3.0 * sim.bd_open.to_numpy().max(), 0.01)

    def test_a_state_on_the_disk_keeps_them(self):
        bed, bonds, at = two_blocks(strength=0.05, opening=0.3)
        one = engine_of(bed, bonds)
        pulls(one, 0.08)
        one.run(120, 0.0)
        some = one.bd_to.to_numpy()
        some[at[::3]] = -1                                                                    # a part has let go
        one.bd_to.from_numpy(some)
        with tempfile.TemporaryDirectory() as d:
            one.save(Path(d) / "s.npz")
            two = engine_of(bed, bonds)
            self.assertEqual(two.load(Path(d) / "s.npz"), {})
            other = engine_of(bed, dict(bonds, told=dict(made="otherwise")))
            with self.assertRaisesRegex(E.Refused, "STATE_WITH_OTHER_RULES: bonds"):
                other.load(Path(d) / "s.npz")
        self.assertGreater(one.bd_open.to_numpy().max(), 0.0)
        for sim in (one, two):
            pulls(sim, 0.08)
            sim.run(60, 0.0)
        for k, q in one.state().items():
            np.testing.assert_array_equal(q, two.state()[k], k)

    def test_what_is_refused(self):
        bed, bonds, _ = two_blocks()
        with self.assertRaisesRegex(ValueError, "local_gap"):
            R.ReleaseEngine(bed, bonds=bonds, n_colours=(2,))
        with self.assertRaisesRegex(ValueError, "one entry"):
            R.ReleaseEngine(bed, bonds=dict(bonds, to=bonds["to"][1:]), n_colours=(2,), **RULES)


# ---------------------------------------------------------------------------
# Which points are tied
# ---------------------------------------------------------------------------

def six_balls():
    """Two balls of AM and two of SE side by side in a small box, two more of SE in the hollows over them: every ball touches both materials."""
    spots = [((0.5, 1.5, 0.5), 0), ((1.5, 0.5, 0.5), 0), ((0.5, 0.5, 0.5), 1), ((1.5, 1.5, 0.5), 1), ((1.0, 1.0, 1.21), 1), ((0.0, 0.0, 1.21), 1)]
    bed = E.bed_from_bodies([E.Sphere(c, 0.5, m) for c, m in spots], materials=(E.material_am(), E.material_se()), friction=((0.5, 0.5), (0.5, 0.5)), box_um=(2.0, 2.0, 2.0), cells_per_um=8, lid_um=1.75)
    bed.info.update(cells_per_d_se=8, d_se_um=1.0)
    return bed


def pressed():
    """The six balls pressed to 0.8 of their height, at rest."""
    bed = six_balls()
    sim, (cp, _) = R.ReleaseEngine(bed, **RULES), E.wave_speeds(E.material_se())
    way = 0.2 * (bed.z_lid0 - bed.z_floor)
    n = int(way / (0.02 * cp * sim.dt))
    sim.run(n, -way / (n * sim.dt))
    sim.damping = 0.01
    sim.run(1200, 0.0)
    return bed, sim


@unittest.skipUnless(importlib.util.find_spec("scipy"), "the contact reader needs SciPy")
class Map(Case):
    def test_ties_are_the_contacts_of_the_reader(self):
        import suyoung_3d_contact_area as area
        bed, sim = pressed()
        mx = sim.mx.to_numpy()
        seen = area.of_engine(bed, mx, sim.z_lid)
        self.assertGreater(min(seen["contacts"][k] for k in ("AM-SE", "SE-SE")), 0)
        self.say(f"contacts {seen['contacts']}, areas um2 {({k: round(q, 4) for k, q in seen['area_um2'].items()})}")
        am = np.array([bed.materials[m].name == "AM" for m in bed.body_material])
        got = R.bonds_of_state(bed, mx, sim.z_lid, energy_j_m2=0.28)
        tied = np.flatnonzero(got["to"] >= 0)
        kind = 2 - am[bed.mbody[tied]].astype(int) - am[got["to"][tied]].astype(int)
        for i, k in enumerate(R.KINDS):
            want = seen["area_um2"][k] if k != "AM-AM" else 0.0
            self.assertAlmostEqual(0.5 * got["area_um2"][tied][kind == i].sum(), want, delta=1e-3 * sum(seen["area_um2"].values()))
        # every tied point is near the grain it is tied to
        points = sim._um(mx)
        for g in np.unique(got["to"][tied]):
            mine = tied[got["to"][tied] == g]
            other = points[bed.mbody == g]
            d = points[mine][:, None, :] - other[None]
            d[..., 0] -= 2.0 * np.round(d[..., 0] / 2.0)
            d[..., 1] -= 2.0 * np.round(d[..., 1] / 2.0)
            self.assertLess(np.sqrt((d ** 2).sum(-1)).min(1).max(), 1.5 / 8)
        # strength and opening of one contact, by hand
        one = max((q for q in seen["pairs"] if q["kind"] == "AM-SE"), key=lambda q: q["area_um2"])
        size = sum(q["area_um2"] for q in seen["pairs"] if (q["a"], q["b"]) == (one["a"], one["b"]))
        a, b = (bed.materials[bed.body_material[q]] for q in (one["a"], one["b"]))
        radius, e = math.sqrt(size / math.pi) * 1e-6, 1e9 / ((1 - a.nu ** 2) / a.e_gpa + (1 - b.nu ** 2) / b.e_gpa)
        force = math.sqrt(8 * math.pi * radius ** 3 * e * 0.28)                                # N: flat punch of radius a, energy 0.28 J/m2
        at = tied[(bed.mbody[tied] == one["a"]) & (got["to"][tied] == one["b"])]
        self.assertGreater(len(at), 3)
        np.testing.assert_allclose(got["strength_gpa"][at], 1e-9 * force / (size * 1e-12), rtol=1e-9)
        np.testing.assert_allclose(got["strength_gpa"][at] * 1e9 * got["opening_um"][at] * 1e-6, 0.28, rtol=1e-9)
        # the other ways to ask
        never = R.bonds_of_state(bed, mx, sim.z_lid, strength_gpa=1000.0, kinds=("AM-AM", "AM-SE", "SE-SE"))
        self.assertEqual(set(never["strength_gpa"][never["to"] >= 0]), {1000.0})
        self.assertTrue(np.isinf(never["opening_um"]).all())
        only = R.bonds_of_state(bed, mx, sim.z_lid, energy_j_m2={"AM-SE": 0.5, "SE-SE": 0.0})
        there = only["to"] >= 0
        self.assertTrue((am[bed.mbody[there]] != am[only["to"][there]]).all() and there.any())
        soft = R.bonds_of_state(bed, mx, sim.z_lid, energy_j_m2=0.28, kinds=("SE-SE",))
        there = soft["to"] >= 0
        self.assertFalse((am[bed.mbody[there]] | am[soft["to"][there]]).any())
        self.assertGreater(there.sum(), 0)
        with self.assertRaises(ValueError):
            R.bonds_of_state(bed, mx, sim.z_lid)

    def test_a_bed_opened_with_ties(self):
        bed, sim = pressed()
        st, (cp, _) = sim.state(), E.wave_speeds(E.material_se())
        rise = {}
        for name, tie in (("free", None), ("energy", dict(energy_j_m2=0.28)), ("never", dict(strength_gpa=1000.0))):
            bonds = None if tie is None else R.bonds_of_state(bed, st["mx"], sim.z_lid, **tie)
            one = R.ReleaseEngine(bed, bonds=bonds, **RULES)
            one.set_state(st)
            one.frame()
            one.damping, books = 0.001, []
            first = one.z_lid
            while True:
                one.run(20, 0.001 * cp)
                fr = one.frame()
                books.append(fr)
                if fr["p_lid_gpa"] < 1e-4 or len(books) > 600:
                    break
            rise[name] = 100.0 * (one.z_lid - first) / (first - bed.z_floor)
            made = min(b["remainder"] - a["remainder"] for a, b in zip([dict(remainder=books[0]["remainder"])] + books, books))
            self.say(f"{name}: lid free after {rise[name]:.2f} %, left over {books[-1]['remainder'] - books[0]['remainder']:+.2e} of elastic {books[0]['e_elastic']:.2e}, ties took {books[-1].get('d_bond', 0.0):.2e}, "
                     f"tied um2 {books[0].get('bonds_um2')} -> {books[-1].get('bonds_um2')}")
            self.assertLess(len(books), 600)
            self.assertGreater(made, -LINE_MADE * books[0]["e_elastic"])
            if name == "energy":                                                              # cut and gone on, bit for bit
                two = R.ReleaseEngine(bed, bonds=bonds, **RULES)
                two.set_state(st)
                two.damping = 0.001
                two.run(60, 0.001 * cp)
                half = two.state()
                two.run(40, 0.001 * cp)
                three = R.ReleaseEngine(bed, bonds=bonds, **RULES)
                three.set_state(half)
                three.damping = 0.001
                three.run(40, 0.001 * cp)
                for k, q in two.state().items():
                    np.testing.assert_array_equal(q, three.state()[k], k)
        self.assertLess(rise["never"], rise["free"])


class Guard(unittest.TestCase):
    def test_what_this_was_written_on(self):
        self.assertEqual(E.CODE_SHA256, "4ba7bd102d4f0c7c94b6cf37213822f9fa0dfd1021606f8c2d394b83f629414d")


MUTANTS = {
    #  the law at a node
    "ties never pull": ("lam = ti.max(-hold, ti.min(none, before + rel.dot(n) / w))", "lam = none", "NodeLaw.test_random_nodes_obey_the_law NodeLaw.test_two_bodies_by_hand"),
    "ties pull without end": ("lam = ti.max(-hold, ti.min(none, before + rel.dot(n) / w))", "lam = ti.min(none, before + rel.dot(n) / w)", "NodeLaw.test_random_nodes_obey_the_law"),
    "ties close a gap": ("if hold > 0.0 and lam == 0.0:", "if hold > 0.0:", "NodeLaw.test_random_nodes_obey_the_law"),
    "as strong sideways whatever shear says": ("self.shear * hold, tau.norm()", "hold, tau.norm()", "NodeLaw.test_random_nodes_obey_the_law"),
    "a pull makes friction": ("* ti.max(none, lam) + self.shear", "* ti.abs(lam) + self.shear", "NodeLaw.test_random_nodes_obey_the_law"),
    #  ties of the surface points
    "both sides count whole": ("self.ns.p_hold[p] += 0.5 * w[i, 0]", "self.ns.p_hold[p] += w[i, 0]", "Ties.test_they_part_at_the_strength"),
    "what a node cannot use is lost": ("* w[k, 2] / there * self.bd_force[m]", "* w[k, 2] * self.bd_force[m]", "Ties.test_they_part_at_the_strength"),
    "strength per step, not per time": ("/ there * self.bd_force[m] * self.dt", "/ there * self.bd_force[m] * 0.01", "Ties.test_they_part_at_the_strength"),
    "area in box units": ('np.asarray(self.bonds["strength_gpa"]) / um ** 2)', 'np.asarray(self.bonds["strength_gpa"]) / um)', "Ties.test_they_part_at_the_strength"),
    "ties never let go": ("self.bd_open[m] > self.bd_limit[m]:", "self.bd_open[m] > 1e6 * self.bd_limit[m]:", "Ties.test_they_part_at_the_strength"),
    "ties let go at once": ("if there <= 0.0 or self.bd_open[m] > self.bd_limit[m]:", "if there <= 0.0 or self.bd_open[m] > 0.0:", "Ties.test_the_energy_it_takes_and_then_they_are_free"),
    "a slide does not wear a tie": ("(ti.max(-along, 0.0) + (rel - along * normal).norm())", "ti.max(-along, 0.0)", "Ties.test_they_part_at_the_strength"),
    "pressing wears a tie": ("(ti.max(-along, 0.0) + (rel - along * normal).norm())", "(ti.abs(along) + (rel - along * normal).norm())", "Ties.test_coming_together_does_not_wear_them"),
    "work of the ties not booked": ("if self.ns.p_hold[p] > 0.0 and self.ns.p_lam[p] <= 0.0:", "if self.ns.p_hold[p] > 0.0 and self.ns.p_lam[p] > 0.0:", "Ties.test_the_energy_it_takes_and_then_they_are_free"),
    "a state forgets what has let go": ('                self.bd_to.from_numpy(st["bd_to"])\n', "", "Ties.test_a_state_on_the_disk_keeps_them"),
    "a state forgets how far a tie has opened": ('                self.bd_open.from_numpy(st["bd_open"])\n', "", "Ties.test_a_state_on_the_disk_keeps_them"),
    "ties not among the settings": ('bonds=None if self.bonds is None else self.bonds["told"],', "bonds=None,", "Ties.test_a_state_on_the_disk_keeps_them"),
    #  which points
    "energy in the wrong unit": ("w, radius = 1e-3 * energy_j_m2,", "w, radius = 1e-2 * energy_j_m2,", "Map.test_ties_are_the_contacts_of_the_reader"),
    "radius from the area of one side": ("math.sqrt(area_um2 / math.pi)", "math.sqrt(0.5 * area_um2 / math.pi)", "Map.test_ties_are_the_contacts_of_the_reader"),
    "area of a triangle counted at every corner": ("part = same * (touching[at] / same.sum(1))[:, None]", "part = same * touching[at][:, None]", "Map.test_ties_are_the_contacts_of_the_reader"),
    "all kinds tied": ("        if kind_of[a, b] in kinds:", "        if True:", "Map.test_ties_are_the_contacts_of_the_reader"),
    #  stress inside
    "yz and xz exchanged": ("tau[1, 2], tau[0, 2], tau[0, 1]]), ti.f64)", "tau[0, 2], tau[1, 2], tau[0, 1]]), ti.f64)", "Stress.test_sums_against_numpy"),
    "a wider slice": ("<= 0.25 * (high - low):", "<= 0.27 * (high - low):", "Stress.test_sums_against_numpy"),
    "solid as poured": ("self.m_there[m] += vol * F.determinant()", "self.m_there[m] += vol", "Stress.test_sums_against_numpy"),
    "stress without the volume part": ("+ self.b_lam[b] * (e[0] + e[1] + e[2])", "+ 0.99 * self.b_lam[b] * (e[0] + e[1] + e[2])", "Stress.test_sums_against_numpy"),
    #  the program of the lid
    "the load asked for falls twice as fast": ("math.exp(-s[\"leg\"] / self.fold)", "math.exp(-2.0 * s[\"leg\"] / self.fold)", "Program.test_loads_heights_and_speeds"),
    "the whole rest is read": ("if 2 * (s[\"leg\"] - n) >= self.rest:", "if s[\"leg\"] >= 0:", "Program.test_loads_heights_and_speeds"),
    "the servo does not follow the softer bed": ("(p[\"target_gpa\"] / s[\"wish\"]) ** r.softer", "0.05", "Program.test_loads_heights_and_speeds"),
    "no limit to the speed": ("return min(max(want, -r.cap_mach * self.wave), r.cap_mach * self.wave)", "return 4.0 * want", "Program.test_loads_heights_and_speeds"),
    "the last opening starts with a jerk": ("(r.free_mach * self.wave - s[\"v\"]) / r.soft_frames", "(r.free_mach * self.wave - s[\"v\"])", "Program.test_loads_heights_and_speeds"),
    "the unit is not used": ("max(1, round(release.fold_steps * unit))", "release.fold_steps", "Program.test_twice_as_slow_is_twice_as_long"),
    "a hold that ended early goes on": ("                self.s.update({k: q for k, q in s.items() if k in self.s and k not in self.OURS})\n                self._open()\n",
                                        "                super().restore({**self.OURS, \"stops\": [], **{k: q for k, q in s.items() if k in self.s}})\n", "Program.test_it_opens_from_the_end_of_other_programs"),
    "height from somewhere else": ("self.s.update(z_start=float(z), z=float(z))", "self.s.update(z_start=float(z) + 1e-9, z=float(z))", "Program.test_it_opens_from_the_end_of_other_programs"),
    "a cut forgets the window": ("        self.s = dict(s)\n\n    def report", "        self.s = dict(s, window=None)\n\n    def report", "Program.test_cut_after_any_frame_it_goes_on_as_if_nothing_had_happened"),
    "stops that are over may change": ("if list(s[\"stops\"]) and", "if False and", "Program.test_what_is_refused"),
}


def mutants(names):
    """Each change in a copy of the program, the named tests in a process of their own.  Right = every named test fails."""
    text, bad = Path(R.__file__).read_text(), 0
    for name, (a, b, tests) in MUTANTS.items():
        if names and not any(q in name for q in names):
            continue
        if text.count(a) != 1:
            print(f"NOT FOUND ONCE ({text.count(a)}): {name}")
            bad += 1
            continue
        with tempfile.TemporaryDirectory() as d:
            file = Path(d) / "suyoung_3d_release_dev.py"
            file.write_text(text.replace(a, b))
            for test in tests.split():
                r = subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), test], capture_output=True, text=True, timeout=1800,
                                   env=dict(os.environ, RELEASE_DEV=str(file), PYTHONPATH=os.pathsep.join([str(HERE), os.environ.get("PYTHONPATH", "")])))
                why = [q for q in r.stderr.splitlines() if re.match(r"(\w+\.)*\w*(Error|Exception|Refused|EngineStop)\b", q)]
                red = r.returncode != 0 and re.search(r"FAILED \(failures=\d+\)", r.stderr) is not None        # a wrong number, not a crash
                bad += not red
                print(f"{'red' if red else 'NOT RED'}: {name}: {test}: {why[0][:230] if why else r.stderr[-300:]}", flush=True)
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
