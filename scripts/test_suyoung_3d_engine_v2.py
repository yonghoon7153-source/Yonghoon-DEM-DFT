#!/usr/bin/env python3
"""Tests of scripts/suyoung_3d_engine_v2.py (3D MPM compaction engine v2).  DEVELOPMENT_DATA_ONLY, physics_result false.

Written before the engine (design: docs/reviews/suyoung_3d_engine_v2_20261222/design.md).  Lines marked [design] come from
its table, the others were fixed here before the first run.  Everything on ONE CPU thread.  EV2A-nn = finding of the independent attack
of 2026-12-23; its tests were written before the repair (v2.1).

  NodeLaw    V1, one grid node: hand cases, exact answer without friction (every set of active conditions tried, float64),
             the accepted 2D solver for coplanar nodes with friction, a manufactured sliding answer, renumbering, balance,
             unsolved nodes are counted, a full list stops the run
  Flight     (slow) V0, one sphere flies through the periodic boundary and spins
  Transfer   (V0 on a card, 2026-12-23) the way points -> grid -> points in float64: a ball in flight keeps its momentum, the nodes do not depend on the
             order of the points, nodes with next to no mass keep their speed; left alone, the engine is the one that ran before, bit for bit
  Block      V2, laterally confined block pressed through yield, against the hand solution; energy ledger of the same run
  Volume     thousands of yielding steps do not change the volume a point believes to have (float32)
  Reading    centre of a body that is wider than half the periodic box
  Walls      lid and floor: never pull, load per body adds up, a body that does not touch gets exactly zero
  Colours    two bodies of one colour cannot share a node before the next colouring; the counter and the stops work; other
             colours give the same run bit for bit; colours that run out: the state is saved, more colours go on with the same numbers
             (slow: the same for the lists)
  Readings   (EV2A-04, 09) solid behind floor and lid, solid fraction as pressed, share of a material in the load inside the bed
  Gap        surface points measure the local distance; the touch rule 'local_gap' waits for the surfaces, 'none' does not; the two
             numbers of its lead come from the kinematics of a contact edge alone
  Restart    a run from a saved state repeats the uninterrupted run bit for bit (fast part: with other colours); states of other beds or
             rules are refused
  Ledger     no energy is made in an oblique collision with friction, all parts are booked
  LidProgram (EV2A-01, 02, 03, 05, 06, 07, 11) runs on the disk: next phase in a later run, used-up limits, damping per phase, states and frames
             written as it goes, signals, stops, other settings only with a reason.  A yielding spring stands in for the material points,
             all the rest is the engine's own code
  PureSE     (EV2A-10) a bed of SE alone with other material numbers, from the command line
  PackedBed  (slow) a tiny packed bed from the command line, pressed, held and opened in one go and in parts (ended by a signal, killed): same numbers
  TwoSpheres (slow) force between two spheres against finite elements, 12 cells per diameter
  Schedule   load -> hold -> unload as one schedule: same lid speeds as the locked program's rules (no Taichi)
  Guard      the locked old program is unchanged; registered defaults
  Legacy     (slow) old contact rule: agreement with the locked program after a few hundred loading steps, and (EV2A-02) over a whole
             press, hold and opening on another bed with the old damping

  python scripts/test_suyoung_3d_engine_v2.py --selftest           fast part
  python scripts/test_suyoung_3d_engine_v2.py --selftest --slow    all
  python scripts/test_suyoung_3d_engine_v2.py --selftest --double  every engine of these tests with transfer='double' where nothing else is asked for (not the old rule)
  python scripts/test_suyoung_3d_engine_v2.py NodeLaw Block        chosen classes
"""
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
import functools
import hashlib
import importlib.util
import inspect
import io
import itertools
import json
import math
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time
import types
import unittest
from unittest import mock

import numpy as np

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
SLOW = "--slow" in sys.argv or os.environ.get("SUYOUNG_ENGINE_SLOW") == "1"
DOUBLE = "--double" in sys.argv

LOCKED_SHA256 = "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de"
# --- lines, fixed before the first run -----------------------------------------------------------------------------------
LINE_NUMBERING = 1e-5         # [design V1] change of an outgoing velocity by renumbering / largest speed at the node
LINE_2D = 1e-4                # [design V1] against the accepted 2D solver, where the answer is unique
LINE_EXACT = 1e-4             # against the exact frictionless answer (same line as for the 2D solver)
LINE_LAW = 1e-5               # residual of the contact law itself (independent check, float64) at nodes reported as solved
LINE_MOMENTUM = 1e-5          # [design V0]
LINE_SHAPE_CELLS = 0.02       # V0: largest change of a point's distance from the centre
LINE_BLOCK = 0.01             # [design V2] stress
LINE_LEDGER_BLOCK = 0.02      # part of the lid work of the block run that is in no named account
LINE_ENERGY_MADE = 0.01       # collision: energy that appears from nowhere / starting energy
LINE_GAP_MEAN_CELLS = 0.1     # surface-point distance of two spheres (R = 12 cells), mean error weighted with reduced mass
LINE_LEGACY_X_CELLS = 1e-3    # legacy rule: largest difference of a point position from the locked program
LINE_LEGACY_P_REL = 1e-3      # legacy rule: difference of the frame lid pressure / target pressure
LINE_LEGACY_SPRINGBACK = 0.01 # legacy rule with the old damping: springback, percentage points
LINE_SHARE = 0.01             # share of the load inside two columns of known stiffness
LINE_DRIFT = 2e-10            # transfer='double': part of its momentum a ball in flight may lose per step = a tenth of what V0 allows (1e-5 in 5,020 steps)
BEFORE_SHA256 = "39245fcc429d49211950a4f3fa26f7d5b10c79b1805a73975cb06708695bdf95"        # the engine of GPU stage 2, blocks 1 and 2: what 'single' must stay


SECONDS, KEPT = [], {}


def engine():
    try:
        import taichi  # noqa: F401
    except ImportError as exc:
        raise unittest.SkipTest("Taichi not installed") from exc
    import suyoung_3d_engine_v2 as eng
    if DOUBLE and not hasattr(eng.Engine, "made_single"):
        eng.Engine.made_single = make = eng.Engine.__init__

        @functools.wraps(make)
        def init(self, *a, **k):
            make(self, *a, **(k if k.get("contact_rule") == "legacy_pairwise" else {"transfer": "double", **k}))
        eng.Engine.__init__ = init
    return eng


def engine_before():
    """The engine that ran on the card on 2026-12-23, from the history of this repository; None where there is none."""
    path, git = "scripts/suyoung_3d_engine_v2.py", lambda *a: subprocess.run(["git", "-C", str(HERE.parent), *a], capture_output=True)
    for commit in git("log", "--format=%H", "--", path).stdout.decode().split():
        text = git("show", f"{commit}:{path}").stdout
        if hashlib.sha256(text).hexdigest() == BEFORE_SHA256:
            return text
    return None


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------
# One node: description by body positions, so that renumbering is trivial
# ---------------------------------------------------------------------------

def node(m, v, x, mu=0.0, gap=None, floor=None, lid=None, v_lid=0.0):
    """Bodies around one node.  Normal of a pair a -> b = direction x[b] - x[a].  gap = allowed closing speed (matrix),
    floor = allowed downward speeds or None, lid = (share, allowed upward speeds) or None."""
    n = len(m)
    return dict(m=np.asarray(m, float), v=np.asarray(v, float).reshape(n, 3), x=np.asarray(x, float).reshape(n, 3),
                mu=np.broadcast_to(np.asarray(mu, float), (n, n)), gap=np.zeros((n, n)) if gap is None else np.asarray(gap, float),
                floor=None if floor is None else np.broadcast_to(np.asarray(floor, float), n).copy(),
                lid=None if lid is None else (float(lid[0]), np.broadcast_to(np.asarray(lid[1], float), n).copy()), v_lid=float(v_lid))


def ordered(nd, perm=None):
    """The node as the engine takes it, bodies stored in the order perm; pairs (0,1) (0,2) .. (1,2) .."""
    p = np.arange(len(nd["m"])) if perm is None else np.asarray(perm)
    pairs = list(itertools.combinations(range(len(p)), 2))
    d = np.array([nd["x"][p[b]] - nd["x"][p[a]] for a, b in pairs]).reshape(-1, 3)
    n = (d / np.linalg.norm(d, axis=1)[:, None]).astype(np.float32).astype(float)     # the engine keeps normals in float32
    out = dict(m=nd["m"][p].astype(np.float32).astype(float), v=nd["v"][p], n=n, v_lid=nd["v_lid"],
               mu=np.array([nd["mu"][p[a], p[b]] for a, b in pairs]), allow=np.array([nd["gap"][p[a], p[b]] for a, b in pairs]))
    if nd["floor"] is not None:
        out["floor"] = nd["floor"][p]
    if nd["lid"] is not None:
        out["lid"] = (nd["lid"][0], nd["lid"][1][p])
    return out


def solve(eng, nodes, heaviest_first=False, **kw):
    """Engine's own node solver on made-up nodes (all with one lid speed).  The engine itself takes the heaviest body of a node
    first; here the given order is kept unless asked otherwise, so that the solver and not that rule is tested."""
    import taichi as ti
    run, need = ti.lang.impl.get_runtime(), (len(nodes), sum(len(q["m"]) for q in nodes), sum(len(q["m"]) * (len(q["m"]) - 1) // 2 for q in nodes) + 1)
    if KEPT.get("of") != (id(run), kw) or any(a > b for a, b in zip(need, KEPT["ns"].cap)):       # compiled once per Taichi start
        KEPT.update(of=(id(run), kw), run=run, ns=eng.NodeSystem(*(max(a, b) for a, b in zip(need, (360, 1500, 3000))), **kw))
    ns = KEPT["ns"]
    v_lid = nodes[0]["v_lid"]
    assert all(q["v_lid"] == v_lid for q in nodes)
    ns.put(nodes, heaviest_first)
    ns.solve(v_lid)
    return ns.get(), ns


def exact_frictionless(q):
    """The one answer without friction: smallest mass-weighted change of the velocities under all one-sided conditions.
    Every set of active conditions is tried; its impulses must be >= 0 and all other conditions must hold.  A lid share
    c < 1 is a condition with the give (1 - c) / (c m)."""
    n = len(q["m"])
    rows, rhs, give = [], [], []
    for (a, b), nn, g in zip(itertools.combinations(range(n), 2), q["n"], q["allow"]):
        r = np.zeros((n, 3)); r[a], r[b] = nn, -nn
        rows.append(r.ravel()); rhs.append(g); give.append(0.0)
    for a in range(n):
        if "floor" in q:
            r = np.zeros((n, 3)); r[a, 2] = -1.0
            rows.append(r.ravel()); rhs.append(q["floor"][a]); give.append(0.0)
        if "lid" in q:
            c = q["lid"][0]
            r = np.zeros((n, 3)); r[a, 2] = 1.0
            rows.append(r.ravel()); rhs.append(q["v_lid"] + q["lid"][1][a]); give.append((1.0 - c) / (c * q["m"][a]))
    J, b, s = np.array(rows), np.array(rhs), np.array(give)
    w, v0 = 1.0 / np.repeat(q["m"], 3), q["v"].ravel()
    A, d = (J * w) @ J.T + np.diag(s), J @ v0 - b
    tol = 1e-10 * max(1.0, np.abs(v0).max())
    for k in range(len(d) + 1):
        for S in itertools.combinations(range(len(d)), k):
            S = list(S)
            lam = np.linalg.lstsq(A[np.ix_(S, S)], d[S], rcond=None)[0] if S else np.zeros(0)
            if len(lam) and lam.min() < 0.0:
                continue
            full = np.zeros(len(d)); full[S] = lam
            r = d - A @ full                          # left-over closing speed of every condition
            if r.max(initial=0.0) <= tol and (not S or np.abs(r[S]).max() <= tol):
                return (v0 - w * (J.T @ full)).reshape(n, 3)
    raise ArithmeticError("no active set found")


def law_residual(q, r):
    """How far velocities and impulses miss the law (speed units), written apart from the engine: impulses explain the
    velocities; normal impulse >= 0, no closing beyond the allowance, one of both zero; friction inside its bound and
    against the slip that is left."""
    n, m = len(q["m"]), q["m"]
    dv = np.zeros((n, 3))
    worst = 0.0
    for p, (a, b) in enumerate(itertools.combinations(range(n), 2)):
        w = 1.0 / m[a] + 1.0 / m[b]
        nn = q["n"][p] / np.linalg.norm(q["n"][p])
        lam, tau = r["lam"][p], r["tau"][p]
        rel = r["v"][a] - r["v"][b]
        c = rel @ nn - q["allow"][p]
        t = tau + (rel - (rel @ nn) * nn) / w
        lim = q["mu"][p] * lam
        if np.linalg.norm(t) > lim:
            t = t * (lim / np.linalg.norm(t))
        worst = max(worst, abs(lam - max(0.0, lam + c / w)) * w, np.linalg.norm(tau - t) * w)
        dv[a] -= (lam * nn + tau) / m[a]
        dv[b] += (lam * nn + tau) / m[b]
    for a in range(n):
        if "floor" in q:
            f = r["floor"][a]
            worst = max(worst, abs(f - max(0.0, f + m[a] * (-r["v"][a, 2] - q["floor"][a]))) / m[a])
            dv[a, 2] += f / m[a]
        if "lid" in q:
            l, c = r["lid"][a], q["lid"][0]
            worst = max(worst, abs(l - max(0.0, c * m[a] * (r["v"][a, 2] + l / m[a] - q["v_lid"] - q["lid"][1][a]))) / m[a])
            dv[a, 2] -= l / m[a]
    return max(worst, np.abs(q["v"] + dv - r["v"]).max())


def speed(q):
    return max(np.linalg.norm(q["v"], axis=1).max(), abs(q["v_lid"]) if "lid" in q else 0.0)


def random_nodes(n_bodies, count, rng, mass_low=0.3, mu=0.0, walls=None, gaps=False):
    """Bodies that all come towards the node (as in the foundation check: outgoing speeds change by 0.4 - 0.6 there)."""
    out = []
    for _ in range(count):
        c = rng.normal(size=(n_bodies, 3))
        c -= c.mean(0)
        c /= np.linalg.norm(c, axis=1)[:, None]
        m = np.exp(rng.uniform(math.log(mass_low), 0.0, n_bodies))
        v = -c * rng.uniform(0.5, 1.0, (n_bodies, 1)) + 0.2 * rng.normal(size=(n_bodies, 3))
        g = np.triu(rng.uniform(0.0, 0.5, (n_bodies, n_bodies)) * (rng.random((n_bodies, n_bodies)) < 0.5), 1) if gaps else None
        kw = {}
        if walls == "floor":
            kw = dict(floor=0.2 * rng.random(n_bodies) * (rng.random(n_bodies) < 0.5) if gaps else 0.0)
        elif walls == "lid":
            kw = dict(lid=(rng.uniform(0.05, 1.0), 0.0), v_lid=-0.3)
        out.append(node(m, v, c, mu=mu, gap=None if g is None else g + g.T, **kw))
    return out


# ---------------------------------------------------------------------------

class TiCase(unittest.TestCase):
    """Taichi starts anew for every test: one CPU thread."""
    def setUp(self):
        self.eng = engine()
        self.eng.start("cpu", threads=1)
        t0 = time.monotonic()
        self.addCleanup(lambda: SECONDS.append((time.monotonic() - t0, self.id().split(".", 1)[1])))


class NodeLaw(TiCase):
    def say(self, text):
        print(f"\n  [{type(self).__name__}.{self._testMethodName[5:]}] {text}", end="", flush=True)

    def test_two_bodies_by_hand(self):
        x = [[-1, 0, 0], [1, 0, 0]]
        cases = [
            # stick: reduced mass 3/4, normal 1.5, tangential 0.6 < 0.5 * 1.5
            (node([1, 3], [[2, 0.8, 0], [0, 0, 0]], x, 0.5), [[0.5, 0.2, 0], [0.5, 0.2, 0]]),
            # slide: tangential impulse at its bound 0.75
            (node([1, 3], [[2, 4, 0], [0, 0, 0]], x, 0.5), [[0.5, 3.25, 0], [0.5, 0.25, 0]]),
            # leaving, and moving along each other: nothing happens
            (node([1, 3], [[-1, 4, 0], [0, 0, 0]], x, 0.5), [[-1, 4, 0], [0, 0, 0]]),
            (node([1, 3], [[0, 4, 0], [0, 0, 0]], x, 0.5), [[0, 4, 0], [0, 0, 0]]),
            # a gap that lets half of the closing speed through (the 2D rule's own hand case)
            (node([1, 1], [[1, 1, 0], [0, 0, 0]], x, 0.5, gap=[[0, 0.5], [0.5, 0]]), [[0.75, 0.875, 0], [0.25, 0.125, 0]]),
        ]
        got, _ = solve(self.eng, [ordered(c[0]) for c in cases])
        for (nd, want), r in zip(cases, got):
            np.testing.assert_allclose(r["v"], want, atol=1e-6)
            self.assertTrue(r["solved"])

    def test_one_body_at_a_wall_by_hand(self):
        cases = [
            (node([2.0], [[0.3, 0.1, -0.5]], [[0, 0, 1]], floor=0.0), [[0.3, 0.1, 0.0]], 1.0, 0.0),
            (node([2.0], [[0.3, 0.1, 0.5]], [[0, 0, 1]], floor=0.0), [[0.3, 0.1, 0.5]], 0.0, 0.0),
            (node([2.0], [[0.0, 0.0, -0.5]], [[0, 0, 1]], floor=0.1), [[0.0, 0.0, -0.1]], 0.8, 0.0)]
        got, _ = solve(self.eng, [ordered(c[0]) for c in cases])
        for (nd, want, f, l), r in zip(cases, got):
            np.testing.assert_allclose(r["v"], want, atol=1e-7)
            self.assertAlmostEqual(r["floor"][0], f, places=6)
        # lid share 1/4, lid at -1, body at +1: a quarter of the relative speed 2 is taken, impulse 2 * 1/4 * 2 = 1
        got, _ = solve(self.eng, [ordered(node([2.0], [[0, 0, 1.0]], [[0, 0, 1]], lid=(0.25, 0.0), v_lid=-1.0)),
                                  ordered(node([2.0], [[0, 0, -1.5]], [[0, 0, 1]], lid=(1.0, 0.0), v_lid=-1.0))])
        self.assertAlmostEqual(got[0]["v"][0, 2], 0.5, places=6)
        self.assertAlmostEqual(got[0]["lid"][0], 1.0, places=6)
        self.assertEqual(got[1]["lid"][0], 0.0)                 # faster than the lid: no pull
        self.assertEqual(got[1]["v"][0, 2], -1.5)

    def test_exact_answer_without_friction(self):
        rng = np.random.default_rng(11)
        worst = {}
        for tag, n, kw in [("3", 3, {}), ("4", 4, {}), ("5", 5, {}), ("3 floor", 3, dict(walls="floor")), ("4 floor", 4, dict(walls="floor")),
                           ("3 lid", 3, dict(walls="lid")), ("4 lid", 4, dict(walls="lid")), ("4 floor gaps", 4, dict(walls="floor", gaps=True)),
                           ("4 wide masses", 4, dict(mass_low=1e-3))]:
            qs = [ordered(nd) for nd in random_nodes(n, 12 if SLOW else (3 if n == 5 else 6), rng, **kw)]
            got, ns = solve(self.eng, qs)
            err = [(r["solved"], np.abs(r["v"] - exact_frictionless(q)).max() / speed(q)) for q, r in zip(qs, got)]
            worst[tag] = (max(e for s, e in err if s), sum(not s for s, _ in err), max((e for s, e in err if not s), default=0.0))
            self.assertEqual(ns.totals()["unsolved"], worst[tag][1])       # 200 sweeps are not always enough: counted, not hidden
        self.say("; ".join(f"{k}: {a:.1e}" + (f" ({b} unsolved, off by {c:.1e})" if b else "") for k, (a, b, c) in worst.items()))
        self.assertLessEqual(max(w[0] for w in worst.values()), LINE_EXACT)

    def test_numbering_with_friction_and_walls(self):
        """Every order of the bodies.  Given order kept: the answers agree where the node has one answer (Coulomb friction can have
        several; such a node keeps its spread when solved to 1e-9).  In the engine's own order the number plays no part at all."""
        rng = np.random.default_rng(12)
        worst, several, unsolved, total, law = {}, [], 0, 0, 0.0
        for n in (3, 4, 5, 6) if SLOW else (3, 5):
            perms = list(itertools.permutations(range(n)))
            if len(perms) > 24:
                perms = [perms[i] for i in rng.choice(len(perms), 24, replace=False)]
            for walls in (None, "floor", "lid"):
                nds = random_nodes(n, 6 if SLOW else 3, rng, mu=0.25, walls=walls, gaps=walls != "lid")
                qs = [ordered(nd, p) for nd in nds for p in perms]
                got, _ = solve(self.eng, qs)
                law = max([law] + [law_residual(q, r) / speed(q) for q, r in zip(qs, got) if r["solved"]])
                total, unsolved = total + len(qs), unsolved + sum(not r["solved"] for r in got)

                def spread(res, i, only_solved=True):
                    sols = []
                    for j, p in enumerate(perms):
                        r = res[i * len(perms) + j]
                        if r["solved"] or not only_solved:
                            back = np.empty((n, 3)); back[list(p)] = r["v"]
                            sols.append(back)
                    return max((np.abs(s - sols[0]).max() for s in sols), default=0.0) / speed(ordered(nds[i]))
                d = [spread(got, i) for i in range(len(nds))]
                if max(d) > LINE_NUMBERING:
                    tight, _ = solve(self.eng, qs, max_sweeps=20000, tol=1e-9)
                    for i in range(len(nds)):
                        if d[i] > LINE_NUMBERING and spread(tight, i) > LINE_NUMBERING:
                            several.append((n, walls, round(d[i], 6)))
                            d[i] = 0.0
                worst[n, walls or "-"] = max(d)
                own, _ = solve(self.eng, qs, heaviest_first=True)
                self.assertEqual(max(spread(own, i, only_solved=False) for i in range(len(nds))), 0.0)
        self.say(f"given order: unsolved {unsolved}/{total}, law residual {law:.1e}, nodes with several answers {several}, spread of the others "
                 + "; ".join(f"{k[0]} {k[1]}: {v:.1e}" for k, v in worst.items()) + "; heaviest first: spread 0 for all")
        self.assertLessEqual(max(worst.values()), LINE_NUMBERING)
        self.assertLessEqual(law, LINE_LAW)
        self.assertLessEqual(len(several), 0.05 * 72)              # rare: 1 of 72 with this seed

    def test_accepted_2d_solver_on_its_own_nodes(self):
        """The 72 (slow part: and 360) made-up nodes of the 2D acceptance (same seeds, mass ranges up to 1e12), friction 0.5."""
        import suyoung_multicontact_dev as mc2
        mats = []
        rng = np.random.default_rng(61807)
        for n, lo in itertools.product((3, 4), (0.0, 2.0, 6.0)):
            for _ in range(12):
                x = rng.uniform(-1.0, 1.0, (n, 2)); m = 10 ** (-rng.uniform(0.0, lo, n)); mats.append(("72", lo, m, x, rng.normal(size=(n, 2))))
        rng = np.random.default_rng(173411)
        for n, lo in itertools.product((3, 4, 5), (0, 6, 12) if SLOW else ()):
            for _ in range(40):
                m = 10.0 ** -rng.uniform(0.0, lo, n); v = rng.normal(size=(n, 2)); mats.append(("360", lo, m, rng.normal(size=(n, 2)), v))
        flat = lambda a: np.column_stack([a[:, 0], np.zeros(len(a)), a[:, 1]])       # plane x-z
        qs = [ordered(node(m, flat(v), flat(x), 0.5)) for _, _, m, x, v in mats]
        got, _ = solve(self.eng, qs)
        rows = {}
        for (tag, lo, m, x, v), q, r in zip(mats, qs, got):
            row = rows.setdefault((tag, lo), dict(n=0, unsolved=0, two_answers=0, worst=0.0))
            row["n"] += 1
            if not r["solved"]:
                row["unsolved"] += 1
                continue
            ref = v.copy()
            mc2.project_contacts(np.arange(len(m)), np.zeros(len(m), int), q["m"], q["m"][:, None] * x, ref, x, 0.5)
            d = np.abs(r["v"] - flat(ref)).max() / speed(q)
            if d > LINE_2D and law_residual(q, r) / speed(q) <= LINE_LAW:
                row["two_answers"] += 1                 # both obey the law: the node has more than one answer
                continue
            row["worst"] = max(row["worst"], d)
        self.say("; ".join(f"{k[0]} mass range 1e{k[1]:g}: {w['n']} nodes, unsolved {w['unsolved']}, two answers {w['two_answers']}, worst {w['worst']:.1e}" for k, w in rows.items()))
        self.assertLessEqual(max(w["worst"] for w in rows.values()), LINE_2D)
        self.assertEqual(sum(w["unsolved"] for k, w in rows.items() if k[1] == 0), 0)

    def test_manufactured_sliding(self):
        ms = load_file("manufactured_sliding", HERE.parent / "docs/reviews/suyoung_u6c_friction_candidate_20261122/manufactured_sliding.py")
        flat = lambda a: np.column_stack([a[:, 0], np.zeros(len(a)), a[:, 1]])
        for spin in (0.70, -0.85):
            vin, vout, _ = ms.manufactured(spin)
            nd = node(ms.MASSES, flat(vin), flat(ms.POSITIONS), ms.MU)
            qs = [ordered(nd, p) for p in itertools.permutations(range(3))]
            got, _ = solve(self.eng, qs)
            for p, r in zip(itertools.permutations(range(3)), got):
                self.assertTrue(r["solved"])
                self.assertLessEqual(np.abs(r["v"] - flat(vout)[list(p)]).max(), LINE_EXACT)

    def test_momentum_and_energy(self):
        rng = np.random.default_rng(13)
        qs = [ordered(nd) for n in (2, 3, 4, 5) for w in (None, "floor") for nd in random_nodes(n, 20, rng, mu=0.4, walls=w, gaps=True, mass_low=0.05)]
        got, _ = solve(self.eng, qs)
        for q, r in zip(qs, got):
            m = q["m"][:, None]
            want = (m * q["v"]).sum(0) + (np.array([0, 0, r["floor"].sum()]) if "floor" in q else 0.0)
            self.assertLessEqual(np.abs((m * r["v"]).sum(0) - want).max(), 1e-6 * m.sum() * speed(q))
            self.assertLessEqual((m * r["v"] ** 2).sum(), (m * q["v"] ** 2).sum() * (1 + 1e-6))

    def test_unsolved_nodes_are_counted(self):
        rng = np.random.default_rng(14)
        qs = [ordered(nd) for nd in random_nodes(5, 30, rng, mass_low=1e-3, mu=0.25)]
        got, ns = solve(self.eng, qs, max_sweeps=3)
        n_bad = sum(not r["solved"] for r in got)
        self.assertGreater(n_bad, 20)
        tot = ns.totals()
        self.assertEqual(tot["unsolved"], n_bad)
        self.assertGreater(tot["worst_change"], 1e-6)

    def test_full_list_stops(self):
        eng = self.eng
        bed = little_bed(eng)
        sim = eng.Engine(bed, list_fraction=1e-4)
        with self.assertRaisesRegex(eng.EngineStop, "LIST_FULL"):
            sim.run(1, 0.0)
            sim.frame()


# ---------------------------------------------------------------------------
# Small beds
# ---------------------------------------------------------------------------

def little_bed(eng, **kw):
    """One hard 1.6 um sphere on four soft 1 um spheres that almost touch each other (three bodies meet there) and a fifth one, 6 cells per um."""
    AM, SE = eng.material_am(), eng.material_se()
    S, a = eng.Sphere, 0.52
    bodies = [S((1.0, 1.0, 1.62), 0.8, 0)] + [S((1.0 + i * a, 1.0 + j * a, 0.52), 0.5, 1) for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1))] + [S((2.4, 2.4, 0.6), 0.5, 1)]
    return eng.bed_from_bodies(bodies, materials=(AM, SE), friction=((0.25, 0.25), (0.25, 0.0)), box_um=(3.0, 3.0, 3.6), cells_per_um=6,
                               lid_um=2.43, **kw)


@unittest.skipUnless(SLOW, "slow part (--slow)")
class Flight(TiCase):
    def test_sphere_flies_and_spins(self):
        eng = self.eng
        mat = eng.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        R, dx_um = 0.5, 1.0 / 8.0
        spin = np.array([0.0, 0.6, 0.8]) * (0.05 * cp / (R / 2.0))        # rim speed 0.05 c (box length 2 um = 1)
        bed = eng.bed_from_bodies([eng.Sphere((1.7, 1.0, 1.5), R, 0, velocity=(0.05 * cp, 0.02 * cp, -0.01 * cp), spin=tuple(spin))],
                                  materials=(mat,), friction=((0.0,),), box_um=(2.0, 2.0, 3.0), cells_per_um=8, lid_um=2.9)
        sim = eng.Engine(bed)
        p0, r0 = sim.frame()["momentum"], sim.body_shape(0)
        sim.run(600, 0.0)
        fr = sim.frame()
        self.assertGreater(np.abs(sim.body_centre(0)[0] - 1.7), 0.5)                     # went through the periodic boundary
        d_p = np.abs(fr["momentum"] - p0).max() / np.linalg.norm(p0)
        d_r = np.abs(sim.body_shape(0) - r0).max() / dx_um
        d_m = np.abs(sim.marker_radius(0) - R).max() / dx_um
        print(f"\n  [Flight] momentum {d_p:.1e}, shape {d_r:.4f} cell, surface points {d_m:.4f} cell", end="")
        self.assertLessEqual(d_p, LINE_MOMENTUM)
        self.assertLessEqual(d_r, LINE_SHAPE_CELLS)
        self.assertEqual(fr["p_lid_gpa"], 0.0)
        self.assertEqual(fr["p_floor_gpa"], 0.0)


class Transfer(TiCase):
    """On a card the ball of V0 lost 1e-8 of its momentum per step (line of V0: 2e-9), the same with fast and with precise arithmetic.  What takes momentum
    away always on the same side: docs/reviews/suyoung_3d_engine_v2_20261222/v0_drift_20261223/README.md."""

    def ball(self, cells=10, spin=1.0, mixed=None, at=(0.9, 0.75, 1.0)):
        """The ball of V0, coarser.  mixed: seed; its points stored in a random order, which is nearer to the way they arrive on a card."""
        eng = self.eng
        mat = eng.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        w = 0.05 * cp * 3.0 * spin
        bed = eng.bed_from_bodies([eng.Sphere(at, 0.5, 0, velocity=(0.05 * cp, 0.02 * cp, -0.004 * cp), spin=(0.0, 0.6 * w, 0.8 * w))], materials=(mat,), friction=((0.0,),),
                                  box_um=(1.5, 1.5, 2.0), cells_per_um=cells, lid_um=1.95)
        if mixed is not None:
            q = np.random.default_rng(mixed).permutation(len(bed.x))
            bed = replace(bed, x=bed.x[q], v=bed.v[q], C=bed.C[q], body=bed.body[q])
        return bed

    def nodes(self, sim, bed):
        """Mass, momentum and speed of every node after the first half of a step that starts from this bed."""
        for f, a in ((sim.x, bed.x.astype(np.float64)), (sim.v, bed.v), (sim.C, bed.C)):
            f.from_numpy(a)
        sim.F.fill(0.0)
        k = sim._k_hi()
        sim._p2g(k)
        m, p = sim.grid_m.to_numpy()[0].astype(float), sim.grid_p.to_numpy()[0].astype(float)
        sim._grid_speeds(k, 0.0)
        return m, p, sim.grid_v.to_numpy()[0].astype(float)

    def test_a_ball_in_flight_keeps_its_momentum(self):
        eng, n, lost = self.eng, 600, {}
        for transfer in ("single", "double"):
            eng.start("cpu", threads=1)
            sim = eng.Engine(self.ball(mixed=1), transfer=transfer)
            p0 = sim.frame()["momentum"]
            sim.run(n, 0.0)
            p = sim.frame()["momentum"]
            lost[transfer] = (float(p @ p0 / (p0 @ p0)) - 1.0) / n
            self.assertLessEqual(np.abs(sim.body_shape(0) - eng.Engine(self.ball(mixed=1), transfer=transfer).body_shape(0)).max() * 10, LINE_SHAPE_CELLS)
        print(f"\n  [Transfer] change of the momentum per step: single {lost['single']:+.1e}, double {lost['double']:+.1e} (line {LINE_DRIFT:g})", end="")
        self.assertLessEqual(abs(lost["double"]), LINE_DRIFT)
        self.assertGreater(abs(lost["single"]), 3 * LINE_DRIFT)                                  # else this test could not tell the two apart

    def test_nodes_do_not_depend_on_the_order_of_the_points(self):
        off = {}
        for transfer in ("single", "double"):
            sim = self.eng.Engine(self.ball(), transfer=transfer)
            (m, p, _), (m2, p2, _) = (self.nodes(sim, self.ball(mixed=q)) for q in (None, 2))
            use = m > 1e-3 * m.max()
            off[transfer] = max(np.abs(m2[use] / m[use] - 1.0).max(), (np.abs(p2 - p)[use].max(-1) / np.abs(p[use]).max(-1)).max())
        print(f"\n  [Transfer] other order of the points: a node changes by up to {off['single']:.1e} (single), {off['double']:.1e} (double) of itself", end="")
        self.assertLess(off["double"], 1e-13)
        self.assertGreater(off["single"], 1e-8)

    def test_nodes_with_next_to_no_mass_keep_their_speed(self):
        """Nodes lighter than a millionth of a point were given the speed zero: they took their momentum away, in every step."""
        bed = self.ball(spin=0.0, at=(0.92495, 0.77505, 1.02495))                    # here 168 of its 1,341 nodes are that light
        v0, still = bed.v[0].astype(float), {}
        for transfer in ("single", "double"):
            m, p, v = self.nodes(self.eng.Engine(bed, transfer=transfer), bed)
            there = m > 1e-10 * m.max()
            still[transfer] = int((np.abs(v[there]).max(-1) == 0.0).sum())
            if transfer == "double":
                np.testing.assert_allclose(v[there], np.broadcast_to(v0, v[there].shape), rtol=0, atol=5e-7 * np.abs(v0).max())
        self.assertEqual(still["double"], 0)
        self.assertGreater(still["single"], 100)

    def test_what_it_is_called_and_what_it_costs(self):
        eng = self.eng
        bed = little_bed(eng)
        for transfer, sums, one in (("single", np.float32, 28), ("double", np.float64, 56)):
            sim = eng.Engine(bed, transfer=transfer)
            grids = {id(q): q for q in (sim.grid_p, sim.grid_v, sim.grid_m, sim.grid_grad)}.values()
            self.assertEqual({q.to_numpy().dtype for q in (sim.grid_p, sim.grid_m)}, {np.dtype(sums)})
            self.assertEqual(sum(q.to_numpy().nbytes for q in grids) / (sim.K * sim.nx * sim.ny * sim.nz), one)          # bytes of one node in one colour
            self.assertEqual(sim.settings()["transfer"], transfer)
        self.assertEqual(inspect.signature(eng.Engine.__init__).parameters["transfer"].default, "single")
        now, more = (eng.memory_estimate(8, 26, transfer=q) for q in ("single", "double"))
        self.assertEqual(eng.memory_estimate(8, 26), now)
        self.assertAlmostEqual(more["total_gb"] - now["total_gb"], 28.0 * 26 * now["nodes_m"] / 1e3, places=9)
        self.assertLess(more["total_gb"], 10.0)                                                  # the registered bed: half a card of 24 GB is left
        with self.assertRaises(ValueError):
            eng.Engine(bed, transfer="half")
        with self.assertRaisesRegex(ValueError, "old rule"):
            eng.Engine(bed, contact_rule="legacy_pairwise", transfer="double")

    def test_a_state_goes_on_with_the_same_transfer(self):
        """Bit for bit as in Restart, with contacts and other colours; a state made with the other one is refused, one from before there was a choice is 'single'."""
        eng = self.eng
        cp, _ = eng.wave_speeds(eng.material_se())
        rules = dict(touch_rule="local_gap", wall_touch_rule="local_gap")
        frames = Restart.compare(self, little_bed(eng), -0.05 * cp, dict(rules, transfer="double"), colour=[0, 4, 1, 5, 3, 2])
        self.assertGreater(frames[-1]["nodes_three_or_more"], 0)
        with tempfile.TemporaryDirectory() as d:
            for a, b in (("single", "double"), ("double", "single")):
                eng.Engine(little_bed(eng), transfer=a, **rules).save(Path(d) / f"{a}.npz")
                with self.assertRaisesRegex(eng.Refused, f"STATE_WITH_OTHER_RULES: transfer: {a} -> {b}"):
                    eng.Engine(little_bed(eng), transfer=b, **rules).load(Path(d) / f"{a}.npz")
            with np.load(Path(d) / "single.npz") as st:
                old = {k: st[k] for k in st.files}
            settings = json.loads(str(old["settings"]))
            del settings["transfer"]
            np.savez(Path(d) / "old.npz", **dict(old, settings=np.array(json.dumps(settings))))
            self.assertEqual(eng.Engine(little_bed(eng), transfer="single", **rules).load(Path(d) / "old.npz"), {})
            with self.assertRaisesRegex(eng.Refused, "transfer: single -> double"):
                eng.Engine(little_bed(eng), transfer="double", **rules).load(Path(d) / "old.npz")

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_single_is_the_engine_that_ran_before(self):
        """Pressed bed with contacts, ball, old rule: every array of the state and every number of the frame as with the program of blocks 1 and 2."""
        text = engine_before()
        if text is None:
            self.skipTest("the earlier program is not in the history of this copy")
        with tempfile.TemporaryDirectory() as d:
            path = list(sys.path)
            (Path(d) / "engine_before.py").write_bytes(text)
            before = load_file("engine_before", Path(d) / "engine_before.py")
            sys.path[:] = path
            cp, _ = self.eng.wave_speeds(self.eng.material_se())
            for what, make, v, kw in (("pressed", little_bed, -0.05 * cp, dict(touch_rule="local_gap", wall_touch_rule="local_gap", book_stops=True, damping=1e-4)), ("ball", lambda _: self.ball(mixed=1), 0.0, {}),
                                      ("old rule", lambda eng: eng.bed_from_packing(old_colours=True, mu_am_se=0.25, **LEGACY_BED), -0.05 * cp, dict(contact_rule="legacy_pairwise"))):
                ends = []
                for eng, more in ((before, {}), (self.eng, dict(transfer="single"))):
                    eng.start("cpu", threads=1)
                    sim = eng.Engine(make(eng), **kw, **more)
                    sim.run(60, v)
                    fr = sim.frame()
                    ends.append({**sim.state(), **{f"frame {k}": np.asarray(q) for k, q in fr.items()}, **{f"reading {k}": np.asarray(q) for k, q in sim.readings().items()}})
                self.assertEqual(sorted(ends[0]), sorted(ends[1]))
                for k in ends[0]:
                    self.assertTrue(np.array_equal(ends[0][k], ends[1][k], equal_nan=True), f"{what}: {k}")


def hand_block(eps, mat):
    """Uniaxial strain of the engine's material law (log strain, J2 without hardening): lid pressure for eps = ln(h / h0) < 0."""
    mu, lam = mat.e_gpa / (2 * (1 + mat.nu)), mat.e_gpa * mat.nu / ((1 + mat.nu) * (1 - 2 * mat.nu))
    yielded = -eps > mat.sigma_y_gpa / (2 * mu)
    tau = np.where(yielded, (lam + 2 * mu / 3) * eps - 2.0 / 3.0 * mat.sigma_y_gpa, (lam + 2 * mu) * eps)
    return -tau / np.exp(eps)


class Block(TiCase):
    def test_confined_block_through_yield(self):
        eng = self.eng
        mat = eng.material_se()
        cp, _ = eng.wave_speeds(mat)
        h_um, cells = 12.0 / 8.0, 8
        v = 0.001 * cp                                              # at 0.002 the block still swings by 1.4 % (lid and floor in turn)
        w = 3.0 / 8.0
        bed = eng.bed_from_bodies([eng.Box((0.0, 0.0, 0.0), (w, w, h_um), 0, squeeze=v / (h_um / w))], materials=(mat,), friction=((0.0,),),
                                  box_um=(w, w, h_um + 1.0), cells_per_um=cells, lid_um=h_um)
        sim = eng.Engine(bed)
        z0 = sim.points()[:, 2]
        low, high = np.abs(z0 - 0.25 * h_um) < 0.1, np.abs(z0 - 0.75 * h_um) < 0.1
        l0 = z0[high].mean() - z0[low].mean()
        strain = lambda: math.log((sim.points()[high, 2].mean() - sim.points()[low, 2].mean()) / l0)
        sim.frame()
        e_old, rows, fr = 0.0, [], None
        for _ in range(180):
            sim.run(20, -v)
            fr, e = sim.frame(), strain()
            rows.append((0.5 * (e + e_old), fr["p_lid_gpa"], fr["p_floor_gpa"]))
            e_old = e
        eps, top, bot = np.array(rows).T
        use = -eps >= 0.004
        rel = np.abs(top[use] / hand_block(eps[use], mat) - 1.0)
        rel_f = np.abs(bot[use] / hand_block(eps[use], mat) - 1.0)
        print(f"\n  [Block] strain to {eps[-1]:.4f} (yield at {-mat.sigma_y_gpa / (mat.e_gpa / (1 + mat.nu)):.4f}): lid stress off by {rel.max():.4f}, "
              f"floor {rel_f.max():.4f}; ledger left over {fr['remainder'] / fr['w_lid']:.4f} of the lid work, plastic {fr['d_plastic'] / fr['w_lid']:.3f}", end="")
        self.assertLess(eps[-1], -1.5 * mat.sigma_y_gpa / (mat.e_gpa / (1 + mat.nu)))          # well beyond yield
        self.assertLessEqual(rel.max(), LINE_BLOCK)
        self.assertLessEqual(rel_f.max(), LINE_BLOCK)
        self.assertLessEqual(abs(fr["remainder"]) / fr["w_lid"], LINE_LEDGER_BLOCK)


class Volume(TiCase):
    def test_yielding_does_not_change_the_volume(self):
        """A block that shears far beyond yield at constant volume for 2,000 steps: log det F stays.  (The old program's float32 return
        mapping loses about 5e-7 of the volume per yielding step: 100 MPa in SE after 7,000 steps.)"""
        import taichi as ti
        eng = self.eng
        bed = eng.bed_from_bodies([eng.Box((0.0, 0.0, 0.0), (0.5, 0.5, 0.5), 0)], materials=(eng.material_se(),), friction=((0.0,),),
                                  box_um=(0.5, 0.5, 1.0), cells_per_um=8, lid_um=0.5)
        rate = {}
        for old_mapping in (False, True) if SLOW else (False,):
            eng.start("cpu", threads=1)
            sim = eng.Engine(bed)
            sim.old_mapping = old_mapping
            G = np.zeros((sim.n_pts, 3, 3), np.float32)
            G[:, 0, 2] = 1e-5 / sim.dt                              # simple shear: det(1 + dt G) = 1 exactly
            H = np.zeros_like(G)
            H[:, 0, 0], H[:, 1, 1], H[:, 2, 2] = 0.012, -0.004, -0.008   # starts at yield
            if old_mapping:
                H += np.eye(3, dtype=np.float32)
            sim.F.from_numpy(H)
            det = lambda: np.log(np.linalg.det(sim.F.to_numpy().astype(float) + (0.0 if old_mapping else np.eye(3)))).mean()
            d0 = det()
            for _ in range(2000):
                sim.C.from_numpy(G)
                sim._p2g(sim._k_hi())
            rate[old_mapping] = (det() - d0) / 2000
            ti.sync()
        print(f"\n  [Volume] change of ln det F per yielding step: {rate[False]:+.1e}" + (f", with the old mapping {rate[True]:+.1e}" if SLOW else ""), end="")
        self.assertLessEqual(abs(rate[False]), 1e-8)


class Reading(TiCase):
    def test_centre_of_a_body_wider_than_half_the_box(self):
        eng = self.eng
        mat = eng.material_se()
        for place in ((0.5, 0.75, 0.6), (0.02, 1.47, 0.6)):
            bed = eng.bed_from_bodies([eng.Sphere(place, 0.5, 0)], materials=(mat,), friction=((0.0,),), box_um=(1.5, 1.5, 1.2), cells_per_um=8, lid_um=1.15)
            sim = eng.Engine(bed)
            np.testing.assert_allclose(sim.body_centre(0), place, atol=1e-9)
            np.testing.assert_allclose(sim.body_shape(0).max(), 0.5, atol=0.04)
            np.testing.assert_allclose(sim.marker_radius(0), 0.5, atol=1e-9)


class Walls(TiCase):
    def test_lid_and_floor_loads(self):
        """Two spheres stand on the floor, only the taller one reaches the lid."""
        eng = self.eng
        mat = eng.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        bed = eng.bed_from_bodies([eng.Sphere((0.8, 0.8, 0.70), 0.7, 0), eng.Sphere((2.3, 2.3, 0.5), 0.5, 0)], materials=(mat,), friction=((0.0,),),
                                  box_um=(3.0, 3.0, 2.0), cells_per_um=8, lid_um=1.40)
        sim = eng.Engine(bed, wall_touch_rule="local_gap")
        v = 0.02 * cp
        for _ in range(8):
            sim.run(20, -v)
            fr = sim.frame()
            self.assertGreaterEqual(fr["p_lid_min_gpa"], 0.0)
            self.assertAlmostEqual(fr["lid_by_body_gpa"].sum(), fr["p_lid_gpa"], delta=1e-9)
            self.assertAlmostEqual(fr["floor_by_body_gpa"].sum(), fr["p_floor_gpa"], delta=1e-9)
            self.assertEqual(fr["lid_by_body_gpa"][1], 0.0)
        self.assertGreater(fr["lid_by_body_gpa"][0], 0.0)
        for _ in range(6):                                        # lid goes away: no pull, then nothing
            sim.run(20, +4 * v)
            fr = sim.frame()
            self.assertGreaterEqual(fr["p_lid_min_gpa"], 0.0)
        self.assertEqual(fr["p_lid_gpa"], 0.0)

    def test_wall_rules_are_those_of_the_design(self):
        """EV2A-04, EV2A-08: the rule 'mirror' let the AM reach the wall through the SE and fed energy in; it is gone."""
        eng = self.eng
        bed = eng.bed_from_bodies([eng.Sphere((0.5, 0.5, 0.5), 0.4, 0)], materials=(eng.material_se(),), friction=((0.0,),), box_um=(1.0, 1.0, 1.0), cells_per_um=6, lid_um=0.95)
        with self.assertRaises(ValueError):
            eng.Engine(bed, wall_touch_rule="mirror")
        with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
            eng.main(["RUN", "--name", "a", "--out", "nowhere", "--touch", "local_gap", "--wall-touch", "mirror"])


class Colours(TiCase):
    def three(self):
        """A starts just above C and flies on to B and round again; two colours are enough only if A is painted again."""
        eng = self.eng
        mat = eng.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        S = eng.Sphere
        return eng.bed_from_bodies([S((1.0, 1.0, 2.05), 0.5, 0, velocity=(0.3 * cp, 0.0, 0.0)), S((3.0, 1.0, 1.0), 0.5, 0), S((1.0, 1.0, 1.0), 0.5, 0)],
                                   materials=(mat,), friction=((0.0,),), box_um=(4.0, 2.0, 3.0), cells_per_um=6, lid_um=2.9)

    def test_no_shared_node_between_two_colourings(self):
        eng = self.eng
        bed = self.three()
        sim = eng.Engine(bed, n_colours=(2,))
        n0 = sim.recolourings
        for _ in range(12):
            sim.run(20, 0.0)
            fr = sim.frame()                                      # stops the run if one node is shared
            self.assertEqual(fr["same_colour_nodes"], 0)
        self.assertGreater(sim.recolourings, n0 + 2)
        # brute force on the end state: bodies of one colour are more than 4 cells apart in at least one axis at the last colouring
        sim.recolour()
        x, g, col = sim.points() * 6.0, sim.point_body(), sim.colours()
        for a, b in itertools.combinations(range(3), 2):
            if col[a] == col[b]:
                d = np.abs(x[g == a][:, None] - x[g == b][None])
                d[..., 0] = np.minimum(d[..., 0], 24.0 - d[..., 0]); d[..., 1] = np.minimum(d[..., 1], 12.0 - d[..., 1])
                self.assertGreater(d.max(-1).min(), 4.0)

    def test_counter_sees_a_shared_node_and_stops(self):
        eng = self.eng
        bed = self.three()
        sim = eng.Engine(bed, n_colours=(2,))
        sim.travel_limit_cells = math.inf                          # painting again switched off: the guard must catch it
        st = sim.state()
        st["colour"] = np.array([0, 0, 1], dtype=np.int32)         # A and B alike: allowed now, not when they meet
        sim.set_state(st)
        with self.assertRaisesRegex(eng.EngineStop, "SAME_COLOUR_NODE"):
            for _ in range(20):
                sim.run(20, 0.0)
                sim.frame()

    def test_too_few_colours_stops(self):
        eng = self.eng
        bed = little_bed(eng)
        with self.assertRaisesRegex(eng.EngineStop, "COLOURS_NOT_ENOUGH"):
            eng.Engine(bed, n_colours=(1, 2))

    @unittest.skipUnless(SLOW, "slow part (--slow); the fast part has it inside Restart.test_pressed_bed")
    def test_colours_do_not_matter_bit_for_bit(self):
        eng = self.eng
        cp, _ = eng.wave_speeds(eng.material_se())
        ends = []
        for colour in (None, [0, 4, 1, 5, 3, 2]):
            sim = eng.Engine(little_bed(eng), touch_rule="local_gap", wall_touch_rule="local_gap")
            if colour is not None:
                self.assertFalse(np.array_equal(sim.colours(), colour))
                sim.set_state(dict(sim.state(), colour=np.array(colour, dtype=np.int32)))
            for _ in range(3):
                sim.run(20, -0.05 * cp)
                fr = sim.frame()
            ends.append((sim.state(), fr))
        self.assertGreater(ends[0][1]["nodes_three_or_more"], 0)
        for k in ("x", "v", "C", "F", "mx", "sums"):
            self.assertTrue(np.array_equal(ends[0][0][k], ends[1][0][k]), k)
        self.assertTrue(np.array_equal(ends[0][1]["lid_by_body_gpa"], ends[1][1]["lid_by_body_gpa"]))

    def test_colours_run_out_and_more_go_on(self):
        """EV2A-05: a ball flies up to another one, only then two colours are needed.  The stop comes in the middle of a frame; its state goes on with
        more colours, and every number is that of a run that had them from the start."""
        eng = self.eng
        mat, S = eng.Material("ball", 22.06, 0.36, 1e6, 1.0), eng.Sphere
        cp, _ = eng.wave_speeds(mat)
        bed = eng.bed_from_bodies([S((0.6, 0.5, 0.5), 0.4, 0, velocity=(0.3 * cp, 0.0, 0.0)), S((2.7, 0.5, 0.5), 0.4, 0), S((0.6, 0.5, 2.2), 0.4, 0)], materials=(mat,), friction=((0.0,),),
                                  box_um=(4.0, 1.0, 3.0), cells_per_um=6, lid_um=2.9)
        kw, frames, n = dict(touch_rule="local_gap", wall_touch_rule="local_gap"), {}, 9
        for colours in ((2,), (1,)):
            sim = poor = eng.Engine(bed, n_colours=colours, **kw)
            frames[colours] = []
            try:
                while len(frames[colours]) < n:
                    sim.run(20, 0.0)
                    frames[colours].append(sim.frame())
            except eng.NoRoom as stop:
                self.assertIn("COLOURS_NOT_ENOUGH: needed now ball 2; there 1", str(stop))
                self.assertTrue(stop.whole)
            if colours == (2,):
                end = sim.state()
        self.assertTrue(0 < len(frames[(1,)]) < n - 1)
        with tempfile.TemporaryDirectory() as d:
            sim.save(Path(d) / "s.npz")
            self.assertNotEqual(sim.frame_steps, 0)                                     # in the middle of a frame
            sim = eng.Engine(bed, n_colours=(2,), **kw)
            sim.load(Path(d) / "s.npz")
            for i in range(len(frames[(1,)]), n):
                sim.run(20 - sim.frame_steps, 0.0)
                frames[(1,)].append(sim.frame())
            sim.save(Path(d) / "two.npz")
            with self.assertRaisesRegex(eng.Refused, "STATE_WITH_MORE_COLOURS"):
                poor.load(Path(d) / "two.npz")
        for a, b in zip(frames[(2,)], frames[(1,)]):
            for k in a:
                self.assertTrue(np.array_equal(np.asarray(a[k]), np.asarray(b[k])), k)
        self.assertGreater(a["nodes_two"], 0)
        for k, q in sim.state().items():
            self.assertTrue(np.array_equal(q, end[k]), k)

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_lists_run_out_and_longer_ones_go_on(self):
        """The same for the lists of nodes: the need is counted before the points are touched, so the state is that of the last whole step.  This little
        bed needs a room of 0.129 at first and 0.140 when it is pressed (seventh frame)."""
        eng = self.eng
        cp, _ = eng.wave_speeds(eng.material_se())
        kw, frames, n = dict(touch_rule="local_gap", wall_touch_rule="local_gap"), {}, 8
        for room in (1.0, 0.135):
            sim = eng.Engine(little_bed(eng), list_fraction=room, **kw)
            frames[room] = []
            try:
                while len(frames[room]) < n:
                    sim.run(20, -0.05 * cp)
                    frames[room].append(sim.frame())
            except eng.NoRoom as stop:
                self.assertRegex(str(stop), "LIST_FULL.*list_fraction 0.15 at least, it was 0.135")
                self.assertTrue(stop.whole)
        print(f"\n  [Colours] lists at 0.135: full in frame {len(frames[0.135]) + 1}", end="")
        self.assertTrue(0 < len(frames[0.135]) < n - 1)
        with tempfile.TemporaryDirectory() as d:
            sim.save(Path(d) / "s.npz")
            broken = eng.Engine(little_bed(eng), list_fraction=0.135, **kw)
            broken.load(Path(d) / "s.npz")
            broken.tight = False                                                        # as if the last fifth of the room had gone in one step
            with self.assertRaisesRegex(eng.NoRoom, "LIST_FULL") as caught:
                broken.run(20 - broken.frame_steps, -0.05 * cp)
            self.assertFalse(caught.exception.whole)                                    # the points are in the middle of a step: such a state is no start
            sim = eng.Engine(little_bed(eng), list_fraction=1.0, **kw)
            sim.load(Path(d) / "s.npz")
            for i in range(len(frames[0.135]), n):
                sim.run(20 - sim.frame_steps, -0.05 * cp)
                frames[0.135].append(sim.frame())
        for a, b in zip(frames[1.0], frames[0.135]):
            for k in a:
                if k != "list_use":
                    self.assertTrue(np.array_equal(np.asarray(a[k]), np.asarray(b[k])), k)

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_random_bed_is_painted_safely(self):
        eng = self.eng
        rng = np.random.default_rng(5)
        mat, c = eng.material_se(), []
        while len(c) < 28:
            q = rng.uniform((0, 0, 0.5), (4, 4, 3.0))
            if all(np.linalg.norm([(q[0] - p[0] + 2) % 4 - 2, (q[1] - p[1] + 2) % 4 - 2, q[2] - p[2]]) > 1.0 for p in c):
                c.append(q)
        bed = eng.bed_from_bodies([eng.Sphere(tuple(q), 0.5, 0) for q in c], materials=(mat,), friction=((0.0,),), box_um=(4.0, 4.0, 4.0), cells_per_um=6, lid_um=3.6)
        sim = eng.Engine(bed, n_colours=(12,))
        x, g, col = sim.points() * 6.0, sim.point_body(), sim.colours()
        close = 0
        for a, b in itertools.combinations(range(28), 2):
            e = np.abs(c[a] - c[b]) * 6.0
            e[:2] = np.minimum(e[:2], 24.0 - e[:2])
            if e.max() > 11.0:                                    # 6 (two radii) + 5 cells: certainly more than 4 apart
                continue
            d = np.abs(x[g == a][:, None] - x[g == b][None])
            d[..., :2] = np.minimum(d[..., :2], 24.0 - d[..., :2])
            near = d.max(-1).min()
            close += near <= 4.0
            if col[a] == col[b]:
                self.assertGreater(near, 4.0)
        print(f"\n  [Colours] 28 spheres: {close} pairs within 4 cells, {col.max() + 1} colours", end="")
        self.assertGreater(close, 28)


class Gap(TiCase):
    def two(self, gap_cells, touch, speed_c, R_um, cells):
        eng = self.eng
        mat = eng.Material("ball", 140.0, 0.25, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        u = np.array([0.5, 0.3, 0.812]); u /= np.linalg.norm(u)
        d = u * (R_um + 0.5 * gap_cells / cells)
        mid = np.array([2.03, 2.01, 1.97])
        bed = eng.bed_from_bodies([eng.Sphere(tuple(mid - d), R_um, 0, velocity=tuple(speed_c * cp * u)), eng.Sphere(tuple(mid + d), R_um, 0, velocity=tuple(-speed_c * cp * u))],
                                  materials=(mat,), friction=((0.0,),), box_um=(4.0, 4.0, 4.2), cells_per_um=cells, lid_um=4.1)
        return eng.Engine(bed, touch_rule=touch), u, cp

    def test_surface_points_measure_the_local_distance(self):
        sim, u, _ = self.two(0.5, "local_gap", 0.0, 1.0, 12)
        rows = sim.pair_gaps()              # per pair at a common node: node (um), normal, measured gap (cells), masses
        c = [sim.body_centre(b) * 12.0 for b in (0, 1)]
        err, w = [], []
        for nd, n, g, ma, mb in rows:
            pos = []
            first = 0 if n @ (c[1] - c[0]) > 0 else 1                 # the normal points from the first body of the pair to the second
            for q, sgn in ((nd * 12.0 - c[first], 1), (nd * 12.0 - c[1 - first], -1)):
                b = q @ n
                disc = b * b - (q @ q - 144.0)
                pos.append(-b + sgn * math.sqrt(disc) if disc > 0 else math.nan)
            if not any(map(math.isnan, pos)):
                err.append(g - (pos[1] - pos[0])); w.append(ma * mb / (ma + mb))
        err, w = np.array(err), np.array(w)
        mean, rms = (w @ err) / w.sum(), math.sqrt((w @ err ** 2) / w.sum())
        print(f"\n  [Gap] two spheres R 12 cells, 0.5 cell apart: {len(err)} nodes, measured - exact: mean {mean:+.3f}, rms {rms:.3f} cell", end="")
        self.assertGreater(len(err), 50)
        self.assertLessEqual(abs(mean), LINE_GAP_MEAN_CELLS)

    def test_lost_surface_points_are_counted(self):
        """A surface point without its body does nothing and is counted; more than one in a thousand is a stop."""
        eng = self.eng
        bed = eng.bed_from_bodies([eng.Sphere((1.0, 1.0, 1.0), 0.8, 0)], materials=(eng.material_se(),), friction=((0.0,),), box_um=(2.0, 2.0, 2.4), cells_per_um=8, lid_um=2.3)
        sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="local_gap")
        self.assertGreater(sim.n_mark, 650)
        for away, stops in ((0, False), (1, sim.n_mark < 1000), (30, True)):
            st = sim.state()
            st["mx"] = bed.mx.copy()
            st["mx"][:away, 2] = bed.z_floor + 2.2 / 2.0                          # far above the sphere's edge
            st["mx"][:away, :2] = 0.0
            sim.set_state(st)
            sim.run(1, 0.0)
            if stops:
                with self.assertRaisesRegex(eng.EngineStop, "SURFACE_POINTS_LOST"):
                    sim.frame()
            else:
                self.assertEqual(sim.frame()["surface_points_lost"], away)

    def test_lead_comes_from_the_kinematics_alone(self):
        """The two numbers of the lead against the edge model (no material, no force): nothing is left behind a growing contact."""
        em = load_file("edge_model", HERE.parent / "docs/reviews/suyoung_3d_engine_v2_20261222/known_solutions/edge_model.py")
        self.assertEqual((em.EDGE_LEAD, em.TIP_LEAD), (self.eng.EDGE_LEAD, self.eng.TIP_LEAD))
        self.assertLess(abs(em.wedge(em.EDGE_LEAD, n=16, dt=0.01)), 0.02)
        self.assertGreater(abs(em.wedge(0.0, n=16, dt=0.01)), 0.2)
        self.assertLess(max(abs(q) for q in em.bowl(em.EDGE_LEAD, em.TIP_LEAD, dt=0.02)), 0.05)

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_when_the_two_rules_start_to_push(self):
        """Approach at 0.004 c each ('none' from 2.5 cells, 'local_gap' from 0.4): distance of the surfaces when 1 % of the approach speed is gone."""
        at = {}
        for touch in ("none", "local_gap"):
            self.eng.start("cpu", threads=1)
            sim, u, cp = self.two(2.5 if touch == "none" else 0.4, touch, 0.004, 0.5, 8)
            v0, gap = None, None
            for _ in range(180 if touch == "none" else 70):
                sim.run(10, 0.0)
                c, v = [sim.body_centre(b) for b in (0, 1)], [sim.body_velocity(b) for b in (0, 1)]
                app = (v[0] - v[1]) @ u
                v0 = app if v0 is None else v0
                gap = (np.linalg.norm(c[1] - c[0]) - 1.0) * 8.0
                if app < 0.99 * v0:
                    break
            at[touch] = gap
        print("\n  [Gap] distance of the surfaces when the rule starts to push: " + ", ".join(f"'{k}' {v:+.2f} cell" for k, v in at.items()), end="")
        self.assertGreater(at["none"], 0.5)
        self.assertLess(abs(at["local_gap"]), 0.25)


class Restart(TiCase):
    def test_pressed_bed(self):
        cp, _ = self.eng.wave_speeds(self.eng.material_se())
        frames = self.compare(little_bed(self.eng), -0.05 * cp, dict(touch_rule="local_gap", wall_touch_rule="local_gap"), colour=None if SLOW else [0, 4, 1, 5, 3, 2])
        self.assertGreater(frames[-1]["p_lid_gpa"], 0.0)
        self.assertGreater(frames[-1]["nodes_three_or_more"], 0)
        self.assertGreaterEqual(min(np.diff([f["d_slip"] for f in frames])) / frames[-1]["w_lid"], -1e-9)            # the contact rule never gives energy

    def test_a_foreign_state_is_refused(self):
        eng = self.eng
        mat = eng.material_se()
        kw = dict(materials=(mat,), friction=((0.0,),), box_um=(1.0, 1.0, 1.0), cells_per_um=6, lid_um=0.95)
        bed, other = (eng.bed_from_bodies([eng.Sphere((0.5, 0.5, z), 0.4, 0)], **kw) for z in (0.45, 0.46))
        sim = eng.Engine(bed)
        with tempfile.TemporaryDirectory() as d:
            sim.save(Path(d) / "s.npz")
            sim.load(Path(d) / "s.npz")
            with self.assertRaisesRegex(eng.EngineStop, "STATE_OF_ANOTHER_BED"):
                eng.Engine(other).load(Path(d) / "s.npz")
            with self.assertRaisesRegex(eng.EngineStop, "STATE_WITH_OTHER_RULES"):
                eng.Engine(bed, wall_touch_rule="local_gap").load(Path(d) / "s.npz")

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_with_painting_in_between(self):
        frames = self.compare(Colours.three(self), 0.0, dict(n_colours=(2,)), n=6)
        self.assertGreater(frames[-1]["recolourings"], frames[2]["recolourings"])

    def compare(self, bed, lid_v, kw, n=4, colour=None):
        """All frames in one go, and half of them + save + a new engine + load (+ other colours) + the rest."""
        eng = self.eng
        sim = eng.Engine(bed, **kw)
        frames = []
        for i in range(n):
            sim.run(20, lid_v)
            frames.append(sim.frame())
            if i == n // 2 - 1:
                with tempfile.TemporaryDirectory() as d:
                    p = Path(d) / "s.npz"
                    sim.save(p)
                    kept = dict(np.load(p, allow_pickle=False))
        end = sim.state()
        eng.start("cpu", threads=1)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "s.npz"
            np.savez(p, **kept)
            sim = eng.Engine(bed, **kw)
            sim.load(p)
        if colour is not None:
            self.assertFalse(np.array_equal(sim.colours(), colour))
            sim.set_state(dict(sim.state(), colour=np.array(colour, dtype=np.int32)))
            end["colour"] = sim.colours()
        for i in range(n // 2, n):
            sim.run(20, lid_v)
            fr = sim.frame()
            for k, a in fr.items():
                self.assertTrue(np.array_equal(np.asarray(a), np.asarray(frames[i][k])), f"frame {i} {k}")
        again = sim.state()
        self.assertEqual(sorted(end), sorted(again))
        for k in end:
            self.assertTrue(np.array_equal(end[k], again[k]), k)
        return frames


class Ledger(TiCase):
    def collide(self, cells):
        """Two spheres meet off-centre at 0.06 c and part again; energies in parts of the starting energy."""
        eng = self.eng
        mat = eng.Material("ball", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        S = eng.Sphere
        bed = eng.bed_from_bodies([S((0.95, 1.25, 1.5), 0.5, 0, velocity=(0.03 * cp, 0.02 * cp, 0.0)), S((2.05, 1.25, 1.5), 0.5, 0, velocity=(-0.03 * cp, 0.0, 0.0))],
                                  materials=(mat,), friction=((0.3,),), box_um=(3.0, 2.5, 3.0), cells_per_um=cells, lid_um=2.9)
        sim = eng.Engine(bed, touch_rule="local_gap", book_stops=True)
        fr = sim.frame()
        e0, p0, lost = fr["e_kinetic"], fr["momentum"], []
        for _ in range(3 * cells):
            sim.run(20, 0.0)
            fr = sim.frame()
            lost.append(fr["remainder"] / e0)
        self.assertGreater(np.linalg.norm(sim.body_centre(0) - sim.body_centre(1)), 1.05)            # apart again
        self.assertLessEqual(np.abs(fr["momentum"] - p0).max() / (0.03 * cp * sim.body_mass(0)), LINE_MOMENTUM)
        self.assertGreaterEqual(min(lost), -LINE_ENERGY_MADE)
        parts = {k: round(float(fr[k]) / e0, 4) for k in ("e_kinetic", "e_elastic", "d_stop", "d_slip", "d_friction", "remainder")}
        print(f"\n  [Ledger] {cells} cells per diameter: {parts}", end="")
        return parts

    def test_oblique_collision(self):
        """No energy is made; what is not booked (the grid damps the sharp waves of a hit) shrinks with the cells (slow part)."""
        coarse = self.collide(8)
        self.assertGreater(coarse["d_friction"], 0.0)
        self.assertGreater(coarse["d_stop"], 0.0)
        if not SLOW:
            return
        self.eng.start("cpu", threads=1)
        fine = self.collide(12)
        self.assertLess(fine["remainder"], 0.75 * coarse["remainder"])
        self.assertLess(fine["d_stop"], 0.75 * coarse["d_stop"])


class Readings(unittest.TestCase):
    """Two columns side by side between floor and lid, AM (100 GPa) and SE (20 GPa), made-up numbers without sideways expansion."""
    @classmethod
    def setUpClass(cls):
        cls.eng = eng = engine()
        eng.start("cpu", threads=1)
        mats = (eng.Material("AM", 100.0, 0.0, 1e6, 1.0), eng.Material("SE", 20.0, 0.0, 1e6, 1.0))
        cls.v = 0.002 * math.sqrt(20.0)
        cls.bed = eng.bed_from_bodies([eng.Box((0.0, 0.0, 0.0), (0.5, 0.5, 1.5), 0, squeeze=cls.v / 1.5), eng.Box((0.5, 0.0, 0.0), (1.0, 0.5, 1.5), 1, squeeze=cls.v / 1.5)], materials=mats,
                                      friction=((0.0, 0.0), (0.0, 0.0)), box_um=(1.0, 0.5, 1.8), cells_per_um=8, lid_um=1.5)
        cls.sim = eng.Engine(cls.bed, touch_rule="local_gap", wall_touch_rule="local_gap")
        cls.start = cls.sim.state()

    def setUp(self):
        self.sim.set_state(self.start)

    def test_share_of_the_load_inside(self):
        """Point 10: with the same strain in both, the stiffer column carries 100 / (100 + 20) of the vertical load.  First a strain put in by hand
        (exact), then pressed by the lid to 1.5 % (before 0.5 % the columns still settle at the walls and are not strained alike)."""
        bed = self.bed

        def strained(e, e_se=None):
            st = dict(self.start, F=np.zeros_like(self.start["F"]), x=self.start["x"].copy(), host=self.start["host"].copy())
            st["F"][:, 2, 2] = np.expm1(np.array([e, e if e_se is None else e_se]))[bed.body]
            st["x"][:, 2] = bed.z_floor + (st["x"][:, 2] - bed.z_floor) * math.exp(e)
            st["host"][0] = bed.z_floor + (bed.z_lid0 - bed.z_floor) * math.exp(e)
            self.sim.set_state(st)
            return self.sim.readings()
        e = -0.01
        q = strained(e)
        np.testing.assert_allclose(q["share_inside"], [100.0 / 120.0, 20.0 / 120.0], atol=1e-5)
        self.assertAlmostEqual(q["p_inside_gpa"] / (60.0 * -e / math.exp(e)), 1.0, delta=1e-4)                       # mean stress of the two / present cross section
        for e in (0.0, 1e-5, -1e-6):                                                    # not loaded, a trace of pull (a bed that was opened), a trace of push: no share
            self.assertTrue(np.isnan(strained(e)["share_inside"]).all(), e)
        q = strained(-0.002, 0.004)                                                     # one part pulls: the other would carry more than all of it
        self.assertGreater(q["p_inside_gpa"], 0.05)
        self.assertTrue(np.isnan(q["share_inside"]).all())
        self.sim.set_state(self.start)
        rows = []
        for _ in range(26):
            self.sim.run(40, -self.v)
            fr, q = self.sim.frame(), self.sim.readings()
            rows.append((q["share_inside"][0], q["p_inside_gpa"], 0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"]), fr["lid_by_body_gpa"][0] / fr["p_lid_gpa"]))
        rows = np.array(rows[-11:])
        share, ratio = rows[:-1, 0], rows[:-1, 1] / (0.5 * (rows[:-1, 2] + rows[1:, 2]))                              # readings: end of a frame; wall pressure: mean over a frame
        print(f"\n  [Readings] pressed: share of the stiff column inside {share.min():.4f} - {share.max():.4f} (100 / 120 = 0.8333), at the lid {rows[:, 3].mean():.4f}; "
              f"load inside / wall pressure {ratio.min():.3f} - {ratio.max():.3f}", end="")
        self.assertLessEqual(np.abs(share - 100.0 / 120.0).max(), LINE_SHARE)
        self.assertLess(np.abs(ratio - 1.0).max(), 0.03)

    def test_solid_behind_the_walls_is_counted(self):
        """EV2A-04: per material, in % of its volume; a point on the inner side of the plane does not count."""
        st, bed = dict(self.start, x=self.start["x"].copy()), self.bed
        n, dx, z_lid = np.bincount(bed.body), bed.dx, self.sim.z_lid
        am, se = np.flatnonzero(bed.body == 0), np.flatnonzero(bed.body == 1)
        for ids, z in ((am[:7], bed.z_floor - 0.3 * dx), (se[:20], bed.z_floor - 0.01 * dx), (se[20:50], bed.z_floor + 0.01 * dx), (se[50:55], z_lid + 0.2 * dx), (am[7:9], z_lid - 0.01 * dx)):
            st["x"][ids, 2] = z
        for rows, floor, lid in ((self.start, (0.0, 0.0), (0.0, 0.0)), (st, (700.0 / n[0], 2000.0 / n[1]), (0.0, 500.0 / n[1]))):
            self.sim.set_state(rows)
            q = self.sim.readings()
            np.testing.assert_allclose(q["beyond_floor_pct"], floor, rtol=1e-6)
            np.testing.assert_allclose(q["beyond_lid_pct"], lid, rtol=1e-6)

    def test_solid_fraction_counts_the_volume_as_pressed(self):
        """EV2A-09: sum of point volume x det F over the volume between floor and lid; 1 - porosity counts the volume before pressing."""
        e = np.array([[-0.010, 0.002, 0.001], [-0.030, 0.004, 0.006]])[self.bed.body]                           # log strains of the two columns
        st = dict(self.start, F=np.einsum("pi,ij->pij", np.expm1(e), np.eye(3)).astype(np.float32))
        self.sim.set_state(st)
        v = self.bed.body_pvol[self.bed.body]
        room = self.bed.area * (self.sim.z_lid - self.bed.z_floor)
        self.assertAlmostEqual(self.sim.readings()["solid_fraction"], float((v * np.exp(e.sum(1))).sum()) / room, delta=1e-7)
        self.sim.set_state(self.start)
        self.assertAlmostEqual(self.sim.readings()["solid_fraction"], self.bed.solid_volume() / room, delta=1e-9)


# ---------------------------------------------------------------------------
# Runs on the disk
# ---------------------------------------------------------------------------

def spring_engine(eng, each_step=None, each_frame=None, room_until=None, fail_at=None):
    """Stands in for the material points: the bed is a spring under the lid that yields (its force and its free height depend on the way it was
    pressed).  Running, states, checks, lid program, files are the engine's own.  each_step(steps), each_frame(frames so far): called in between;
    room_until: from this step on 20 SE colours are needed; fail_at: a technical failure at the end of the frame with this step."""
    class Spring(eng.Engine):
        def __init__(self, bed, n_colours, list_fraction=1.0, **rules):
            self.bed, self.n_colours, self.list_fraction, self.damping = bed, tuple(n_colours), list_fraction, 0.0
            self.contact_rule, self.touch_rule, self.wall_touch_rule, self.transfer = "simultaneous", rules["touch_rule"], rules["wall_touch_rule"], rules.get("transfer", "single")
            self.max_sweeps, self.tol, self.book_stops, self.legacy, self.own_colour, self.damping_given = 200, 1e-6, False, False, False, 0.0
            self.first_colour, self.n_pts, self.n_mark = np.concatenate([[0], np.cumsum(self.n_colours)]), len(bed.x), len(bed.mx)
            self.dt, self.h0, self.frames = eng.clock(bed, platen_mach=0.01)["dt"], bed.z_lid0 - bed.z_floor, 0
            self.set_state(dict(x=[0.95 * self.h0, 0.0], colour=self.first_colour[bed.body_material], host=[bed.z_lid0, 0], frame=[0.0, 0.0, 0.0]))

        def substep(self, lid_v):
            if each_step:
                each_step(self.steps)
            if room_until is not None and self.steps >= room_until and self.n_colours[1] < 20:
                raise eng.NoRoom("COLOURS_NOT_ENOUGH: needed now AM 1, SE 20; there " + ", ".join(map(str, self.n_colours)))
            m = self.bed.body_material
            assert np.all((self.first_colour[m] <= self.colour) & (self.colour < self.first_colour[m + 1])), "colours of another material"
            h = self.z_lid - self.bed.z_floor
            yields, p = 0.4 * max(0.0, 1.0 - h / self.h0), max(0.0, 5.0 * (self.free - h) / self.h0)
            if p > yields:
                self.free, p = h + yields * self.h0 / 5.0, yields
            self.lost += self.damping * p
            self.p_sum, self.p_max, self.steps = self.p_sum + p, max(self.p_max, p), self.steps + 1

        def frame(self):
            if each_frame:
                each_frame(self.frames)
            if fail_at is not None and self.steps >= fail_at:
                raise eng.EngineStop("SURFACE_POINTS_LOST: 9 of 10")
            p, n = self.p_sum / max(1, self.frame_steps), len(self.bed.body_material)
            out = dict(steps=self.steps, lid_height_um=(self.z_lid - self.bed.z_floor) * self.bed.lx_um, p_lid_gpa=p, p_floor_gpa=p, p_lid_max_gpa=self.p_max, lid_by_body_gpa=np.full(n, p / n),
                       floor_by_body_gpa=np.full(n, p / n), unsolved=0, recolourings=0, d_damping=self.lost)
            self.p_sum, self.p_max, self.frame_steps, self.frames = 0.0, 0.0, 0, self.frames + 1
            return out

        def readings(self):
            return dict(solid_fraction=0.5, share_inside=np.array([0.6, 0.4]))

        def state(self):
            z = np.zeros(1)
            return dict(x=np.array([self.free, self.lost]), v=z, C=z, F=z, mx=z, colour=self.colour, host=np.array([self.z_lid, self.steps]), sums=z,
                        frame=np.array([self.frame_steps, self.p_sum, self.p_max]), frame_loads=z)

        def set_state(self, st):
            (self.free, self.lost), self.colour, self.z_lid, self.steps = (float(q) for q in st["x"]), st["colour"], float(st["host"][0]), int(st["host"][1])
            self.frame_steps, self.p_sum, self.p_max = int(st["frame"][0]), float(st["frame"][1]), float(st["frame"][2])
    return Spring


class LidProgram(unittest.TestCase):
    RUN = dict(target_gpa=0.12, platen_mach=0.04, hold_steps=200, damp_hold=0.05, damp_unload=0.05)
    RULES = dict(touch_rule="local_gap", wall_touch_rule="local_gap")

    @classmethod
    def setUpClass(cls):
        cls.eng = engine()
        cls.eng.start("cpu", threads=1)

    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.d = Path(d.name)

    def bed(self, se=None, mu=0.25):
        eng = self.eng
        return eng.bed_from_bodies([eng.Sphere((0.6, 0.6, 0.5), 0.5, 0), eng.Sphere((1.6, 1.6, 0.5), 0.5, 1)], materials=(eng.material_am(), se or eng.material_se()), friction=((mu, mu), (mu, 0.0)),
                                   box_um=(2.0, 2.0, 2.0), cells_per_um=4, lid_um=1.5)

    def go(self, name, bed=None, play=None, folder=".", **kw):
        kw = {**self.RUN, "engine_options": self.RULES, **kw}
        if kw.get("resume"):
            kw["resume"] = self.d / kw["resume"]
        with mock.patch.object(self.eng, "Engine", spring_engine(self.eng, **(play or {}))), redirect_stdout(io.StringIO()):
            return self.eng.run_bed(bed or self.bed(), self.d / folder, name=name, **kw)

    def files(self, start=""):
        return {p.name: p.read_bytes() for p in sorted(self.d.iterdir()) if p.name.startswith(start)}

    def frames(self, name):
        return self.eng.read_frames(self.d / f"{name}.json")

    def refused(self, code, name, **kw):
        """Not started: the fixed code, and nothing on the disk has changed."""
        before = self.files()
        with self.assertRaisesRegex(self.eng.Refused, code) as caught:
            self.go(name, **kw)
        self.assertEqual(caught.exception.exit_code, 2)
        self.assertEqual(self.files(), before)

    def test_a_later_run_goes_on_into_the_next_phase(self):
        """EV2A-01: press today, hold tomorrow, open the lid later = the same run in one go.  Every part has its own files and stays as it was."""
        whole = self.go("whole", stop_after="unload")
        self.assertEqual(sorted({f["phase"] for f in whole["frames"]}), ["hold", "load", "unload"])
        self.assertEqual(self.frames("whole"), whole["frames"])
        last, kept = None, {}
        for phase in ("load", "hold", "unload"):
            r = self.go("press", stop_after=phase, resume=last)
            self.assertEqual((r["status"], r["exit_code"], {f["phase"] for f in r["frames"]}), ("OK", 0, {phase}))
            self.assertEqual({k: (self.d / k).read_bytes() for k in kept}, kept)
            last, kept = r["go_on_from"], self.files("press.part")
            self.assertRegex(last, f"state_end_{phase}")
        self.assertEqual(self.frames("press"), whole["frames"])
        parts = r["parts"]
        self.assertEqual([(q["part"], q["run"], q["status"]) for q in parts], [(1, "press", "OK"), (2, "press", "OK"), (3, "press", "OK")])
        self.assertEqual((parts[0]["first_step"], parts[-1]["last_step"]), (1, whole["parts"][0]["last_step"]))
        for a, b in zip(parts, parts[1:]):
            self.assertEqual((a["used_to_step"], b["first_step"], b["started_from"]["part"]), (a["last_step"], a["last_step"] + 1, a["id"]))
        for q in parts:
            self.assertEqual((q["settings"]["code_sha256"], q["settings"]["target_gpa"]), (self.eng.CODE_SHA256, 0.12))
        self.assertIn("no friction", r["walls"])                                                                  # EV2A-15: the receipt says it
        # under another name from the same state: the history comes with the state
        r = self.go("again", stop_after="unload", resume="press.part2.state_end_hold.npz")
        self.assertEqual([(q["part"], q["run"]) for q in r["parts"]], [(1, "press"), (2, "press"), (3, "again")])
        self.assertEqual(self.frames("again"), whole["frames"])
        # in another folder: how the earlier parts ended is not known there, and the receipt says where it stands instead of making something up
        r = self.go("press", folder="elsewhere", stop_after="unload", resume="press.part2.state_end_hold.npz")
        self.assertEqual([q["status"] for q in r["parts"]], ["see press.json beside the state"] * 2 + ["OK"])

    def test_a_used_up_limit_is_told_and_can_be_raised(self):
        """EV2A-01, EV2A-03: TARGET_NOT_REACHED, exit code 3, the state is there; a higher limit goes on as if there had been none."""
        r = self.go("press", max_load_steps=400)
        self.assertRegex(r["status"], "^TARGET_NOT_REACHED")
        self.assertEqual((r["exit_code"], r["parts"][0]["schedule"]["reached_target"], r["parts"][0]["last_step"]), (3, False, 400))
        self.refused("NOTHING_TO_COMPUTE", "press", max_load_steps=400, resume=r["go_on_from"])
        r = self.go("press", resume=r["go_on_from"])
        self.assertEqual((r["status"], r["exit_code"]), ("OK", 0))
        self.assertEqual(self.frames("press"), self.go("whole")["frames"])
        r = self.go("open", stop_after="unload", max_unload_steps=100, resume=r["go_on_from"])                      # the opening has a limit too
        self.assertRegex(r["status"], "^LID_NOT_FREE")
        self.assertEqual(r["exit_code"], 3)

    def test_files_of_an_earlier_run_are_never_touched(self):
        """EV2A-01: a used name is refused; so is a resume with nothing to do.  Going on from an EARLIER state leaves the part in between where it is."""
        whole = self.go("whole")
        a = self.go("press", stop_after="load", state_every_steps=300)
        self.refused("RUN_EXISTS", "press")
        self.refused("NOTHING_TO_COMPUTE", "press", stop_after="load", resume=a["go_on_from"])
        self.refused("RUN_EXISTS", "press", resume=self.go("other", stop_after="load")["go_on_from"])
        self.go("press", resume=a["go_on_from"])
        kept = self.files("press.part")
        early = sorted(k for k in kept if "part1.state_step" in k)[0]
        r = self.go("press", resume=early)
        self.assertEqual({k: (self.d / k).read_bytes() for k in kept}, kept)
        step = int(early.split("_")[-1].split(".")[0])
        self.assertEqual([(q["part"], q["used_to_step"]) for q in r["parts"]], [(1, step), (2, 0), (3, whole["parts"][0]["last_step"])])
        self.assertEqual(self.frames("press"), whole["frames"])
        (self.d / "lost.part1.frames.jsonl").write_text("{}\n")                                                     # files without a receipt are someone's too
        self.refused("RUN_EXISTS", "lost")

    def test_the_command_line_gives_the_exit_codes(self):
        """EV2A-01, 02, 03: 0 done, 2 refused, 3 limit used up; no frame computed is never 0."""
        def cli(*more):
            with mock.patch.object(self.eng, "Engine", spring_engine(self.eng)), redirect_stdout(io.StringIO()) as out, redirect_stderr(io.StringIO()) as err:
                try:
                    return self.eng.main(["RUN", "--name", "a", "--out", str(self.d), "--cells", "4", "--seed", "101", "--lx", "2.5", "--ly", "2.5", "--lz", "3", "--d-am", "1.2", "--n-am", "4", "--mach", "0.04",
                                          "--target-gpa", "0.12", "--touch", "local_gap", "--wall-touch", "local_gap", "--threads", "1", *more]), out.getvalue() + err.getvalue()
                except SystemExit as stop:
                    return stop.code, err.getvalue()
        self.assertRegex(cli()[1], "DAMPING_NOT_GIVEN: --damp-hold")
        self.assertEqual(cli()[0], 2)
        self.assertEqual(cli("--stop-after", "load", "--max-load-steps", "200")[0], 3)
        go_on = json.loads((self.d / "a.json").read_text())["go_on_from"]
        self.assertEqual(cli("--stop-after", "load")[0], 2)                                                          # the name is used
        self.assertEqual(cli("--stop-after", "load", "--resume", str(self.d / go_on))[0], 0)
        go_on = json.loads((self.d / "a.json").read_text())["go_on_from"]
        self.assertEqual(cli("--stop-after", "load", "--resume", str(self.d / go_on))[0], 2)                         # nothing to do
        self.assertEqual(cli("--stop-after", "unload", "--damp-hold", "0.05", "--damp-unload", "0.05", "--resume", str(self.d / go_on))[0], 0)
        self.assertEqual(cli("--stop-after", "load", "--allow-change", "because")[0], 2)                             # a reason without a state
        told = lambda name: [q["settings"]["transfer"] for q in json.loads((self.d / f"{name}.json").read_text())["parts"]]
        self.assertEqual(set(told("a")), {"single"})                                                                 # nothing said: as before
        self.assertEqual(cli("--name", "b", "--stop-after", "load", "--transfer", "double")[0], 0)
        self.assertEqual(told("b"), ["double"])
        on = str(self.d / json.loads((self.d / "b.json").read_text())["go_on_from"])
        self.assertRegex(cli("--name", "b", "--damp-hold", "0.05", "--resume", on)[1], "STATE_WITH_OTHER_RULES: transfer: double -> single")
        self.assertEqual(cli("--name", "b", "--damp-hold", "0.05", "--resume", on, "--transfer", "double")[0], 0)
        self.assertEqual(told("b"), ["double", "double"])
        self.assertEqual(cli("--name", "c", "--stop-after", "load", "--slow-at", "0.1", "--slow-factor", "0.5", "--servo-kp", "2")[0], 0)
        numbers = lambda name: [json.loads((self.d / f"{name}.json").read_text())["parts"][0]["settings"][k] for k in ("slow_at", "slow_factor", "servo_kp")]
        self.assertEqual((numbers("a"), numbers("c")), ([0.75, 0.25, 0.5], [0.1, 0.5, 2.0]))
        self.assertEqual(cli("--name", "d", "--stop-after", "load", "--slow-factor", "0")[0], 2)

    def test_every_phase_has_its_own_damping(self):
        """EV2A-02: hold and opening ask for their number, loading has none; the number acts as in the old program and stands in the receipt."""
        self.refused("DAMPING_NOT_GIVEN.*--damp-hold", "no", damp_hold=None)
        self.refused("DAMPING_NOT_GIVEN.*--damp-unload", "no", stop_after="unload", damp_unload=None)
        whole = self.go("whole", stop_after="unload", damp_hold=0.02)
        import suyoung_3d_stage4_dev as s3d
        bed, q, clk = self.bed(), whole["parts"][0], self.eng.clock(self.bed(), platen_mach=0.04)
        c = {k: s3d.compute_rayleigh_damp_coeff(z, clk["cfl_se"]["c_p"], bed.z_lid0 - bed.z_floor, clk["dt"]) for k, z in (("load", 0.0), ("hold", 0.02), ("unload", 0.05))}
        self.assertEqual(q["damping_per_step"], c)
        self.assertEqual([q["settings"][f"damp_{k}"] for k in c], [0.0, 0.02, 0.05])
        lost = [0.0] + [f["d_damping"] for f in whole["frames"]]                                                    # the spring books damping x pressure of every step
        steps = [0] + [f["steps"] for f in whole["frames"]]
        for i, f in enumerate(whole["frames"]):
            self.assertAlmostEqual(lost[i + 1] - lost[i], c[f["phase"]] * f["p_lid_gpa"] * (steps[i + 1] - steps[i]), delta=1e-12)
        # in parts: a number is asked for when its phase comes; a phase that is over keeps the number of the state
        r = self.go("press", stop_after="load", damp_hold=None, damp_unload=None)
        self.refused("DAMPING_NOT_GIVEN.*--damp-hold", "press", damp_hold=None, damp_unload=None, resume=r["go_on_from"])
        r = self.go("press", stop_after="hold", damp_hold=0.02, damp_unload=None, resume=r["go_on_from"])
        r = self.go("press", stop_after="unload", damp_hold=None, resume=r["go_on_from"])
        self.assertEqual(r["parts"][-1]["changed"], {})
        self.assertEqual(self.frames("press"), whole["frames"])
        with self.assertRaises(ValueError):
            self.go("all", engine_options=dict(self.RULES, damping=0.01))                                           # one number for all phases is what went wrong

    def test_frames_and_states_are_on_the_disk_while_it_runs(self):
        """EV2A-06: before a frame is computed all earlier ones can be read; states on the way by default, the last two stay, never a half one."""
        seen = []

        def look(n):
            f = self.d / "press.part1.frames.jsonl"
            seen.append((n, len(f.read_text().splitlines()), sorted(k for k in os.listdir(self.d) if "state_step" in k or k.endswith(".tmp"))))
        self.assertEqual(inspect.signature(self.eng.run_bed).parameters["state_every_steps"].default, 5000)
        r = self.go("press", stop_after="load", state_every_steps=300, play=dict(each_frame=look))
        self.assertGreater(len(seen), 40)
        self.assertEqual([a for a, _, _ in seen], [b for _, b, _ in seen])
        self.assertEqual(max(len(q) for _, _, q in seen), 2)
        self.assertFalse([k for _, _, q in seen for k in q if k.endswith(".tmp")])
        n = r["parts"][0]["last_step"] // 300
        self.assertEqual({k for k in self.files() if "state" in k}, {f"press.part1.state_step_{300 * i}.npz" for i in ((n - 1), n)} | {"press.part1.state_end_load.npz"})

        def half(fh, **_):
            fh.write(b"half a state")
            raise OSError("no space left")
        with mock.patch.object(np, "savez", half), self.assertRaisesRegex(OSError, "no space"):
            self.go("full", stop_after="load", state_every_steps=300)
        self.assertEqual(sorted(self.files("full")), ["full.json", "full.part1.frames.jsonl"])
        self.assertRegex(json.loads((self.d / "full.json").read_text())["status"], "^CRASHED: OSError")
        self.assertEqual(len(self.frames("full")), 15)

    def test_a_signal_saves_the_state(self):
        """EV2A-06: SIGTERM in the middle of a frame, and with the last step of one: the step at hand is finished, the state saved; going on gives the
        numbers of the undisturbed run."""
        whole, handler = self.go("whole"), signal.getsignal(signal.SIGTERM)
        for at in (136, 139):
            def term(steps):
                if steps == at:
                    os.kill(os.getpid(), signal.SIGTERM)
            r = self.go(f"press{at}", play=dict(each_step=term))
            self.assertEqual((r["status"], r["exit_code"], r["parts"][0]["last_step"], len(r["frames"])), ("ENDED_BY_SIGNAL: 15", 143, at + 1, 6))
            self.assertIs(signal.getsignal(signal.SIGTERM), handler)
            self.go(f"press{at}", resume=r["go_on_from"])
            self.assertEqual(self.frames(f"press{at}"), whole["frames"])

    def test_stops_save_a_state(self):
        """EV2A-05, 06: colours used up: exit code 4, the number needed, a state to go on from with more.  A failure: exit code 5, a state to look at,
        and the last good one is named."""
        r = self.go("press", play=dict(room_until=437), engine_options=dict(self.RULES, n_colours=(1, 1)))
        self.assertRegex(r["status"], "^COLOURS_NOT_ENOUGH: needed now AM 1, SE 20")
        self.assertEqual((r["exit_code"], r["parts"][0]["last_step"]), (4, 437))
        r = self.go("press", play=dict(room_until=437), engine_options=dict(self.RULES, n_colours=(2, 20)), resume=r["go_on_from"])
        self.assertEqual((r["status"], [q["n_colours"] for q in r["parts"]], r["parts"][1]["changed"]), ("OK", [[1, 1], [2, 20]], {}))
        self.assertEqual(self.frames("press"), self.go("whole")["frames"])
        self.refused("STATE_WITH_MORE_COLOURS", "press", resume=r["go_on_from"], stop_after="unload", engine_options=dict(self.RULES, n_colours=(1, 1)))
        r = self.go("bad", play=dict(fail_at=700), state_every_steps=300)
        self.assertEqual((r["status"], r["exit_code"], r["go_on_from"]), ("SURFACE_POINTS_LOST: 9 of 10", 5, "bad.part1.state_step_600.npz"))
        self.refused("STATE_OF_A_FAILED_STEP", "bad", resume="bad.part1.state_failed_step_700.npz")
        self.go("bad", resume=r["go_on_from"])
        self.assertEqual(self.frames("bad"), self.frames("whole"))

    def test_other_settings_need_a_reason(self):
        """EV2A-07, EV2A-11: target, speed, hold, damping, material, friction, rule or program text not those of the state: refused; with a reason both
        numbers and the reason stand in the receipt."""
        eng = self.eng
        a, early = self.go("early", stop_after="load", max_frames=15)["parts"][0], "early.part1.state_stopped_step_300.npz"
        self.assertEqual((a["status"], a["exit_code"]), ("MAX_FRAMES", 0))
        soft = self.bed(se=eng.material_se(sigma_y_gpa=0.2))
        other = dict(target_gpa=dict(target_gpa=0.10), platen_mach=dict(platen_mach=0.01), hold_steps=dict(hold_steps=50), damp_hold=dict(damp_hold=0.0), material_1_SE_sigma_y_gpa=dict(bed=soft),
                     friction=dict(bed=self.bed(mu=0.3)), wall_touch=dict(engine_options=dict(self.RULES, wall_touch_rule="none")), transfer=dict(engine_options=dict(self.RULES, transfer="double")),
                     slow_at=dict(slow_at=0.5), slow_factor=dict(slow_factor=0.5), servo_kp=dict(servo_kp=1.0))
        for i, (key, kw) in enumerate(other.items()):
            self.refused(f"STATE_WITH_OTHER_RULES.*{key}", "early", resume=early, **kw)
            q = self.go(f"changed{i}", resume=early, allow_change="try it", max_frames=2, **kw)["parts"][-1]
            self.assertEqual((list(q["changed"]), q["changed"][key][0], q["reason"]), ([key], a["settings"][key], "try it"))
            self.assertEqual(q["changed"][key][1], q["settings"][key])
            self.assertNotEqual(*q["changed"][key])
        for key in ("CODE_SHA256", "EDGE_LEAD"):
            with mock.patch.object(eng, key, "0" * 64 if key == "CODE_SHA256" else 0.0):
                self.refused("STATE_WITH_OTHER_RULES.*" + ("code_sha256" if key == "CODE_SHA256" else "leads"), "early", resume=early)
        self.refused("STATE_OF_ANOTHER_BED", "early", resume=early, allow_change="try it",
                     bed=eng.bed_from_bodies([eng.Sphere((0.6, 0.6, 0.5), 0.5, 0), eng.Sphere((1.5, 1.6, 0.5), 0.5, 1)], materials=(eng.material_am(), eng.material_se()), friction=((0.25, 0.25), (0.25, 0.0)),
                                             box_um=(2.0, 2.0, 2.0), cells_per_um=4, lid_um=1.5))
        q = self.go("early", resume=early)["parts"][-1]
        self.assertEqual((q["changed"], q["reason"]), ({}, None))
        # a hold asked to last longer goes on
        r = self.go("long", hold_steps=121)                                             # 121 steps of the old clock are 100 here: five whole frames
        self.assertEqual(r["parts"][0]["schedule"]["steps_hold"], 100)
        r = self.go("long", hold_steps=200, resume=r["go_on_from"], allow_change="longer")
        self.assertEqual(r["parts"][-1]["changed"], {"hold_steps": [121, 200]})
        self.assertEqual(self.frames("long"), self.go("whole")["frames"])

    def test_the_lid_program_is_set_from_outside(self):
        """Stage 3 (2026-12-23) presses to a tenth of the target at full speed, on with half of it, and holds four times as firmly as before.  Nothing said: the
        numbers of the old program, as always."""
        eng, usual = self.eng, dict(slow_at=0.75, slow_factor=0.25, servo_kp=0.5)
        for f in (eng.run_bed, eng.LidSchedule):
            self.assertEqual({k: inspect.signature(f).parameters[k].default for k in usual}, usual)
        whole, said = self.go("whole"), self.go("said", **usual)
        self.assertEqual(self.frames("said"), whole["frames"])
        self.assertEqual({k: whole["parts"][0]["settings"][k] for k in usual}, usual)

        ours = dict(slow_at=0.10, slow_factor=0.5, servo_kp=2.0)
        r = self.go("ours", **ours)
        q, v_wall = r["parts"][0], r["parts"][0]["v_wall"]
        self.assertEqual(({k: q["settings"][k] for k in ours}, r["status"]), (ours, "OK"))
        load, hold = ([f for f in r["frames"] if f["phase"] == k] for k in ("load", "hold"))
        bed = self.bed()
        loose = 1.0 - bed.solid_volume() / (bed.area * (bed.z_lid0 - bed.z_floor))
        slow = next(i for i, f in enumerate(load) if f["p_lid_gpa"] >= 0.10 * 0.12 and f["porosity"] <= loose - 0.05)                # (a bed that has not closed yet is pressed on, as ever)
        self.assertEqual([f["lid_v"] for f in load], [-v_wall] * (slow + 1) + [-0.5 * v_wall] * (len(load) - slow - 1))
        self.assertGreater(len(load) - slow - 1, 3)
        before = [load[-1]["p_lid_gpa"]] + [f["p_lid_gpa"] for f in hold]
        np.testing.assert_allclose([f["lid_v"] for f in hold], [np.clip(-2.0 * (0.12 - p) / 0.12, -1.0, 1.0) * 0.5 * v_wall for p in before[:-1]], rtol=1e-12)
        # what the draft of stage 3 asks for: pressure 1 % short -> lid at Mach 1e-4, when Mach 0.01 is the full speed; far below the servo's own limit (Mach 0.005)
        sch = eng.LidSchedule(target_gpa=0.30, v_wall=0.01, dt=1e-3, z_lid0=1.0, z_floor=0.0, dx=0.01, solid_volume=0.3, box_area=1.0, hold_steps=100, max_unload_steps=1, detach_confirm_steps=1, detach_rest_steps=1, **ours)
        for p, v in ((0.99, -1e-4), (1.01, 1e-4), (0.0, -0.005), (9.0, 0.005)):
            sch.restore(dict(sch.dump(), phase="hold", p_last=p * 0.30))
            self.assertAlmostEqual(sch.plan()[1], v, places=12)
        # the way at the slow speed is part of the step limit
        steps = lambda f: eng.LidSchedule(target_gpa=0.30, v_wall=0.01, dt=1e-3, z_lid0=1.0, z_floor=0.0, dx=0.01, solid_volume=0.3, box_area=1.0, hold_steps=100, max_unload_steps=1, detach_confirm_steps=1,
                                          detach_rest_steps=1, slow_factor=f).p["max_load_steps"]
        self.assertAlmostEqual(steps(0.25) / steps(0.5), 2.0, delta=0.01)
        for bad in (dict(slow_at=0.0), dict(slow_at=1.2), dict(slow_factor=0.0), dict(slow_factor=2.0), dict(servo_kp=-1.0), dict(servo_kp=math.nan)):
            self.refused("LID_PROGRAM", "bad", **bad)

        # a state from before these numbers could be set goes on with the usual ones, and with no others
        early = self.go("early", stop_after="load", max_frames=10)["go_on_from"]
        with np.load(self.d / early) as st:
            old = {k: st[k] for k in st.files}
        settings = json.loads(str(old["settings"]))
        for k in (*usual, "transfer"):
            del settings[k]
        np.savez(self.d / "old.npz", **dict(old, settings=np.array(json.dumps(settings))))
        self.refused("STATE_WITH_OTHER_RULES: servo_kp: 0.5 -> 2.0", "old", resume="old.npz", servo_kp=2.0)
        r = self.go("old", resume="old.npz")
        self.assertEqual((r["parts"][-1]["changed"], self.frames("old")), ({}, whole["frames"]))

    def test_the_program_text_is_the_one_that_was_loaded(self):
        """EV2A-11: the file changes while a run is going.  Receipt and kernels (Taichi reads their text at first use) stay with the text that was loaded."""
        f = self.d / "engine_copy.py"
        text = (HERE / "suyoung_3d_engine_v2.py").read_text()
        f.write_text(text)
        path = list(sys.path)
        mod = load_file("engine_copy", f)
        sys.path[:] = path
        f.write_text("# another program\n" * 3000)
        self.assertEqual(mod.CODE_SHA256, hashlib.sha256(text.encode()).hexdigest())
        self.assertIn(inspect.getsource(mod.LidSchedule.plan), text)
        self.assertIn("def plan(self)", inspect.getsource(mod.LidSchedule.plan))


class PureSE(TiCase):
    def test_bed_of_se_alone_from_the_command_line(self):
        """EV2A-10: no AM, other material numbers (made up for the test), the same command as for every bed.  Fast part: the first 15 frames;
        slow part: pressed, held and opened to the end."""
        eng = self.eng
        with self.assertRaises(ValueError):
            eng.bed_from_packing(n_am_target=0)
        with tempfile.TemporaryDirectory() as d:
            args = ["RUN", "--name", "se", "--out", d, "--cells", "4", "--seed", "3", "--lx", "2.5", "--ly", "2.5", "--lz", "3", "--n-am", "0", "--e-se", "20", "--nu-se", "0.3", "--sigma-y-se", "0.2",
                    "--target-gpa", "0.10", "--mach", "0.04", "--hold-steps", "60", "--damp-hold", "0", "--damp-unload", "0", "--stop-after", "unload", "--touch", "local_gap", "--wall-touch", "local_gap",
                    "--list-fraction", "1", "--threads", "1"] + ([] if SLOW else ["--max-frames", "15"])
            with self.assertRaises(SystemExit), redirect_stderr(io.StringIO()):
                eng.main(args)                                                          # how dense the packing is to be must be said
            with redirect_stdout(io.StringIO()):
                self.assertEqual(eng.main(args + ["--se-solid-fraction", "0.35"]), 0)
            rec, frames = json.loads((Path(d) / "se.json").read_text()), eng.read_frames(Path(d) / "se.json")
        q, end = rec["parts"][0], frames[-1]
        self.assertEqual([q["settings"][f"material_1_SE_{k}"] for k in ("e_gpa", "nu", "sigma_y_gpa")], [20.0, 0.3, 0.2])
        self.assertEqual((rec["bed"]["n_am"], q["n_colours"][0], end["am_lid_gpa"], end["am_floor_gpa"]), (0, 0, [], []))
        for f in frames:                                                                # no AM, no share of it; nothing at all while there is no load
            self.assertEqual((f["am_share_inside"], f["am_share_lid"]), tuple(0.0 if f[k] > 1e-4 else None for k in ("p_inside_gpa", "p_lid_gpa")))
        self.assertAlmostEqual(frames[0]["solid_fraction"], 1.0 - frames[0]["porosity"], delta=1e-6)                    # nothing is pressed yet
        if not SLOW:
            self.assertEqual((rec["status"], len(frames)), ("MAX_FRAMES", 15))
            return
        held = [f for f in frames if f["phase"] == "hold"][-1]
        print(f"\n  [PureSE] {rec['bed']['n_se']} grains, {q['last_step']} steps: held at {held['p_lid_gpa']:.4f} GPa, porosity {held['porosity']:.3f}, solid fraction {held['solid_fraction']:.4f}", end="")
        self.assertTrue(q["schedule"]["reached_target"] and q["schedule"]["detached"] and rec["status"] == "OK")
        self.assertLess(held["solid_fraction"], 1.0 - held["porosity"])
        self.assertGreater(held["solid_fraction"], 0.99 * (1.0 - held["porosity"]))
        self.assertEqual(end["p_lid_gpa"], 0.0)


@unittest.skipUnless(SLOW, "slow part (--slow)")
class PackedBed(TiCase):
    """A tiny packed bed from the command line, every run a process of its own."""
    BED = ["--cells", "4", "--seed", "101", "--lx", "2.5", "--ly", "2.5", "--lz", "3", "--d-am", "1.2", "--n-am", "4", "--target-gpa", "0.10", "--mach", "0.04", "--hold-steps", "200", "--damp-hold", "0.05",
           "--damp-unload", "0.05", "--touch", "local_gap", "--wall-touch", "local_gap", "--list-fraction", "1", "--threads", "1", "--state-every-steps", "200"]

    def command(self, d, name, *more):
        return subprocess.Popen([sys.executable, "-B", "-W", "ignore", str(HERE / "suyoung_3d_engine_v2.py"), "RUN", "--name", name, "--out", d, *self.BED, *more], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)

    def finish(self, p, code):
        err = p.communicate()[1]
        self.assertEqual(p.returncode, code, err[-2000:])

    def stop_at(self, d, name, part, lines, how):
        """Waits until the part has written so many frames, then sends the signal."""
        f = Path(d) / f"{name}.part{part}.frames.jsonl"
        while not f.is_file() or f.read_bytes().count(b"\n") < lines:
            time.sleep(0.05)
        how()

    def test_in_one_go_and_in_parts(self):
        eng = self.eng
        with tempfile.TemporaryDirectory() as d:
            receipt = lambda name: json.loads((Path(d) / f"{name}.json").read_text())
            on = lambda: ["--resume", str(Path(d) / receipt("parts")["go_on_from"])]
            self.finish(self.command(d, "whole", "--stop-after", "unload"), 0)
            p = self.command(d, "parts", "--stop-after", "load")                        # ended by the queue
            self.stop_at(d, "parts", 1, 12, p.terminate)
            self.finish(p, 143)
            p = self.command(d, "parts", "--stop-after", "load", *on())                 # killed: no word, no last state
            self.stop_at(d, "parts", 2, 25, p.kill)
            self.finish(p, -9)
            self.assertEqual(receipt("parts")["status"], "RUNNING")
            self.finish(self.command(d, "parts", "--stop-after", "load", *on()), 0)
            self.finish(self.command(d, "parts", "--stop-after", "hold", *on()), 0)
            self.finish(self.command(d, "parts", "--stop-after", "unload", *on()), 0)
            whole, parts, rec = eng.read_frames(Path(d) / "whole.json"), eng.read_frames(Path(d) / "parts.json"), receipt("parts")
        self.assertEqual([q["status"] for q in rec["parts"]], ["ENDED_BY_SIGNAL: 15", "NO_END_WRITTEN", "OK", "OK", "OK"])
        self.assertEqual([len(q) for q in (whole, parts)], [len(whole)] * 2)
        self.assertEqual(parts, whole)                                                  # every number of every frame
        end, held = whole[-1], [f for f in whole if f["phase"] == "hold"][-1]
        print(f"\n  [PackedBed] {rec['parts'][-1]['schedule']}; parts end at steps {[q['used_to_step'] for q in rec['parts']]}; at the end of the hold lid {held['p_lid_gpa']:.3f} floor {held['p_floor_gpa']:.3f} "
              f"inside {held['p_inside_gpa']:.3f} GPa, AM share lid {held['am_share_lid']:.2f} inside {held['am_share_inside']:.2f} floor {held['am_share_floor']:.2f}", end="")
        self.assertTrue(rec["parts"][-1]["schedule"]["reached_target"] and rec["parts"][-1]["schedule"]["detached"])
        self.assertGreater(min(held["p_lid_gpa"], held["p_inside_gpa"], held["p_floor_gpa"]), 0.02)                 # the bed stands under load in the hold
        self.assertEqual(end["p_lid_gpa"], 0.0)
        self.assertGreaterEqual(min(np.diff([f["d_slip"] for f in whole])), -1e-9 * end["w_lid"])      # rounding of the sums
        self.assertLess(end["d_plastic"] + end["d_friction"] + end["d_damping"], end["w_lid"])


@unittest.skipUnless(SLOW, "slow part (--slow)")
class TwoSpheres(TiCase):
    def test_force_against_finite_elements(self):
        """Coarse case of the known problem V3 (12 cells per diameter, it is run with 24 and 48 there): force against the finite-element
        force of the same spheres at a centre approach of 1.5 - 2.5 cells, touch rule 'local_gap'.  The 10 % here are a guard set after the
        first runs at this resolution, not a pass line; the line of the design (5 %) is for the known problem."""
        eng = self.eng
        ref = json.loads((HERE.parent / "docs/reviews/suyoung_3d_engine_v2_20261222/known_solutions/hertz_reference.json").read_text())
        mat = eng.Material("AM_elastic", 140.0, 0.25, 1e6, 4.85 / 1.64)
        cp, _ = eng.wave_speeds(mat)
        v, g = 0.02 * cp, 0.5 / 12.0
        bed = eng.bed_from_bodies([eng.Sphere((0.625, 0.625, 0.5 + 0.5 * g), 0.5, 0, velocity=(0.0, 0.0, -0.25 * v)), eng.Sphere((0.625, 0.625, 1.5 + 1.5 * g), 0.5, 0, velocity=(0.0, 0.0, -0.75 * v))],
                                  materials=(mat,), friction=((0.25,),), box_um=(1.25, 1.25, 2.2), cells_per_um=12, lid_um=2.0 + 2.0 * g)
        sim = eng.Engine(bed, touch_rule="local_gap", wall_touch_rule="local_gap")
        near, rows, d = lambda: (1.0 - sim.body_centre(1)[2] + sim.body_centre(0)[2]) * 12.0, [], 0.0
        while d < 2.5:
            before = near()
            sim.run(20, -v)
            fr, d = sim.frame(), near()
            m = 0.5 * (before + d)
            if m >= 1.5:
                fe = np.interp(math.sqrt(m / 12.0), np.sqrt(ref["flattening_per_side_over_R"]), ref["nu_0.25"]["force_over_hertz"])
                rows.append(0.5 * (fr["p_lid_gpa"] + fr["p_floor_gpa"]) * 225.0 / (4.0 / 3.0 * 140.0 / (1 - 0.25 ** 2) * math.sqrt(6.0) * (0.5 * m) ** 1.5 * fe))
        aside = np.linalg.norm((sim.body_centre(1) - sim.body_centre(0))[:2]) * 12.0
        print(f"\n  [TwoSpheres] force / finite elements {min(rows):.3f} - {max(rows):.3f}, centres aside {aside:.1e} cell", end="")
        self.assertLess(aside, 0.1)
        self.assertLessEqual(max(abs(q - 1.0) for q in rows), 0.10)


class Schedule(unittest.TestCase):
    def test_one_schedule_has_the_old_lid_speeds(self):
        """A made-up bed (pressure rises with closing) driven by the schedule and by a copy of the old program's loops."""
        eng = engine()
        import suyoung_3d_am_benchmark as old
        import suyoung_3d_stage4_dev as s3d
        dx, dt, v_wall, z0, zf = 1.0 / 40.0, 1.0e-3, 0.02, 0.8, 0.1
        bed_p = lambda z: max(0.0, 3.0 * (0.70 - z)) ** 1.5
        kw = dict(target_gpa=0.30, v_wall=v_wall, dt=dt, z_lid0=z0, z_floor=zf, dx=dx, solid_volume=0.33, box_area=1.0, hold_steps=130,
                  max_load_steps=60000, max_unload_steps=9000, detach_confirm_steps=90, detach_rest_steps=110, substeps=20)
        sch = eng.LidSchedule(**kw)
        z, got = z0, []
        while not sch.done:
            n, v = sch.plan()
            p = []
            for _ in range(n):
                z = sch.move(z, v)
                p.append(bed_p(z))
            got.append((sch.phase, n, z))
            sch.update(z, float(np.mean(p)), max(p))
        # the old loops, line by line (scripts/suyoung_3d_am_benchmark.py L4846-4926, L4942-4958, L5029-5094)
        z, want, latched, above = z0, [], False, 0
        por0 = 1.0 - 0.33 / (z0 - zf)
        while True:
            v = 0.25 * v_wall if latched else v_wall
            p = []
            for _ in range(20):
                z = max(zf + 3.0 * dx, z - v * dt)
                p.append(bed_p(z))
            want.append(("load", 20, z))
            pt, por = float(np.mean(p)), 1.0 - 0.33 / (z - zf)
            if not latched and por <= por0 - 0.05 and pt >= 0.75 * 0.30:
                latched = True
            above = above + 1 if por <= por0 - 0.05 and pt >= 0.30 else 0
            if above >= 3:
                break
        done = 0
        while done < 130:
            n = min(20, 130 - done)
            v = old.compute_two_stage_servo_velocity(pt, 0.30, 0.25 * v_wall, 0.5)
            p = []
            for _ in range(n):
                z = max(zf + 3.0 * dx, min(z0, z + v * dt))
                p.append(bed_p(z))
            done += n
            want.append(("hold", n, z))
            pt = float(np.mean(p))
        st, done = dict(consec_zero=0, detached=False, extra_rem=0, recontact_after_detach=False, recontact_event_count=0, max_recontact_substep_gpa=0.0, detach_step=None), 0
        while done < 9000:
            n = s3d.compute_next_unload_substep_count(detached=st["detached"], consec_zero_steps=st["consec_zero"], extra_steps_rem=st["extra_rem"],
                                                      rem_budget=9000 - done, sub_n=20, req_confirm_steps=90)
            p = []
            for _ in range(n):
                z = min(z0 + 5.0 * dx, z + v_wall * dt)
                p.append(bed_p(z))
            done += n
            want.append(("unload", n, z))
            st = s3d.advance_unload_detach_state(float(np.mean(p)), max(p), st["consec_zero"], st["detached"], st["extra_rem"], st["recontact_after_detach"],
                                                 st["recontact_event_count"], st["max_recontact_substep_gpa"], threshold_gpa=1e-4, steps_unload_done=done,
                                                 detach_step=st["detach_step"], step_inc=n, req_units=90, extra_units=110)
            if st["stabilization_complete"]:
                break
        self.assertEqual([w[:2] for w in want], [g[:2] for g in got])
        np.testing.assert_allclose([g[2] for g in got], [w[2] for w in want], rtol=0, atol=1e-13)
        self.assertTrue(sch.report()["detached"])
        # stop and go on from the written-down schedule state
        half = eng.LidSchedule(**kw)
        half.restore(json.loads(json.dumps(sch.dump())))
        self.assertEqual(half.dump(), sch.dump())

    def test_the_step_limit_comes_from_the_bed(self):
        """EV2A-03: registered bed (20 x 20 um, lid from 18.0 um, 3,147 um3 of grains = 7.87 um without pores) at Mach 0.0025.  A made-up pressure that reaches
        the target at 9.2 um, with a long way (2 um) at the slow speed before it: reached with the default limit, not with the old 160,000 steps."""
        eng = engine()
        import suyoung_3d_am_benchmark as old
        for cells in (8, 12, 14):
            clk = old.compute_3way_physical_clock_schedule(am_model="full_mpm", lx_um=20.0, d_se_um=1.0, cells_per_d_se=cells, e_se_gpa=22.06, nu_se=0.36, e_am_gpa=140.0, nu_am=0.25, platen_mach=0.0025, dens_gen="lab20261014")
            kw = dict(target_gpa=0.30, v_wall=clk["v_wall"], dt=clk["dt"], z_lid0=18.5 / 20.0, z_floor=0.5 / 20.0, dx=1.0 / (20 * cells), solid_volume=3147.4 / 20.0 ** 3, box_area=1.0, hold_steps=clk["hold_steps_eff"],
                      max_unload_steps=1000, detach_confirm_steps=100, detach_rest_steps=100, stop_after="load")
            for limit, status in ((None, "^OK$"), (160000, "^TARGET_NOT_REACHED")):
                sch, z = eng.LidSchedule(**kw, **({} if limit is None else dict(max_load_steps=limit))), 18.5 / 20.0
                while not sch.done:
                    n, v = sch.plan()
                    z = sch.move(z, n * v)                                             # a whole frame at once
                    p = 0.30 * (1.0 - 0.25 * (z * 20.0 - 0.5 - 9.2) / 2.0)
                    sch.update(z, max(p, 0.0), max(p, 0.0))
                self.assertRegex(sch.status, status)
            sch, z = eng.LidSchedule(**kw), 18.5 / 20.0                                 # a bed that never answers: the lid has then passed the height without pores
            while not sch.done:
                n, v = sch.plan()
                z = sch.move(z, n * v)
                sch.update(z, 0.0, 0.0)
            self.assertRegex(sch.status, "^TARGET_NOT_REACHED")
            self.assertLess(z * 20.0 - 0.5, 7.87)
            self.assertEqual(sch.report()["steps_load"], sch.report()["max_load_steps"])


class Guard(unittest.TestCase):
    def test_locked_program_unchanged(self):
        self.assertEqual(hashlib.sha256((HERE / "suyoung_3d_am_benchmark.py").read_bytes()).hexdigest(), LOCKED_SHA256)

    def test_registered_defaults(self):
        eng = engine()
        am, se = eng.material_am(), eng.material_se()
        self.assertEqual((am.e_gpa, am.nu, am.sigma_y_gpa), (140.0, 0.25, 10.0))
        self.assertEqual((se.e_gpa, se.nu, se.sigma_y_gpa, se.rho), (22.06, 0.36, 0.30, 1.0))
        self.assertAlmostEqual(am.rho, 4.85 / 1.64, places=12)
        import inspect
        d = {k: p.default for k, p in inspect.signature(eng.Engine.__init__).parameters.items()}
        self.assertEqual((d["contact_rule"], d["touch_rule"], d["wall_touch_rule"], d["max_sweeps"], d["tol"]), ("simultaneous", "none", "none", 200, 1e-6))
        self.assertIn("DEVELOPMENT_DATA_ONLY", eng.LABEL)

    def test_default_colours_have_room(self):
        """EV2A-05: more than the attack counted in the registered beds at a height of 9.2 um, and a 14-cell bed still fits a 24 GB card."""
        eng = engine()
        for cells, am, se in ((8, 5, 13), (12, 4, 8), (14, 4, 8)):
            bed = types.SimpleNamespace(materials=(eng.material_am(), eng.material_se()), body_material=np.repeat([0, 1], [16, 2555]), cells_per_se=lambda cells=cells: float(cells))
            k = eng.default_colours(bed)
            self.assertGreaterEqual(k[0], am + 2)
            self.assertGreaterEqual(k[1], se + 3)
            self.assertLess(eng.memory_estimate(cells, sum(k))["total_gb"], 21.0)

    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_registered_bed(self):
        eng = engine()
        import suyoung_3d_am_benchmark as old
        bed = eng.bed_from_packing(cells_per_d_se=4)
        ref = old.prepare_shifted_3way_initial_state(am_model="full_mpm", cells_per_d_se=4, dens_gen="lab20261014")
        self.assertEqual((bed.info["n_am"], bed.info["n_se"]), (16, 2555))
        self.assertTrue(np.array_equal(bed.x, ref["pts_all"]))
        self.assertEqual(bed.info["pack_sha256"], ref["pack"]["pack_sha256"])
        self.assertEqual((bed.nx, bed.ny, bed.nz, bed.k_floor), (ref["nx"], ref["ny"], ref["nz"], ref["z_floor_base_cells"]))
        self.assertEqual(bed.z_lid0, ref["z_lid_init"])


# ---------------------------------------------------------------------------
# Legacy rule against the locked program (slow: compiles the old kernel)
# ---------------------------------------------------------------------------

LEGACY_BED = dict(lx_um=2.5, ly_um=2.5, lz_um=3.0, d_am_um=1.2, n_am_target=4, seed=101, dens_gen="lab20261014", cells_per_d_se=4)
LEGACY_RUN = dict(mu_am_se=0.25, platen_mach=0.015, target_gpa=0.30, max_load_steps=4000, hold_steps=60, max_unload_steps=100,
                  trace_every_frames=5, floor_bc="k_floor", lid_bc="linear", lid_control="two_stage_servo")
LEGACY_STEPS = (100, 400, 1000)


def drive_old(out):
    """The locked program itself, unchanged: its own trace call is used to read x, v, C, F and the frame sums after N loading
    steps, then the run is stopped from outside.  One CPU thread."""
    import taichi as ti
    import suyoung_3d_am_benchmark as old
    made, scalar, matrix, init = [], ti.field, ti.Matrix.__dict__["field"].__func__, ti.init
    keep = lambda f: (made.append(f), f)[1]
    ti.init = lambda **k: init(cpu_max_num_threads=1, **k)
    ti.field = lambda *a, **k: keep(scalar(*a, **k))
    ti.Matrix.field = classmethod(lambda cls, *a, **k: keep(matrix(cls, *a, **k)))

    class Stop(Exception):
        pass
    snap, calls, rigid = {}, [0], old.decompose_periodic_rigid_ke_numpy

    def spy(*a, **k):
        n = calls[0]
        calls[0] += 1
        if n % LEGACY_BED["n_am_target"] == 0:                      # first grain of one trace row: frame 1, 5, 10, 15 ...
            row = n // LEGACY_BED["n_am_target"]
            step = 20 * (1 if row == 0 else row * LEGACY_RUN["trace_every_frames"])
            if step in LEGACY_STEPS:
                for key, f in zip("xvCF", made[:4]):
                    snap[f"{key}{step}"] = f.to_numpy()
                snap[f"p{step}"] = np.array([float(f[None]) / 20.0 for f in made[22:26]])      # lid SE, lid AM, floor SE, floor AM
            if step >= max(LEGACY_STEPS):
                raise Stop
        return rigid(*a, **k)
    old.decompose_periodic_rigid_ke_numpy = spy
    try:
        old.run_am_3way_benchmark("legacy_reference", am_model="full_mpm", arch="cpu", **LEGACY_BED, **LEGACY_RUN)
    except Stop:
        pass
    np.savez(out, **snap)
    return 0


WHOLE_BED = dict(lx_um=3.0, ly_um=3.0, lz_um=4.5, d_am_um=1.5, n_am_target=4, seed=102, cells_per_d_se=4, mu_am_se=0.25)          # the attack's bed (a9_old_hold.py)
WHOLE_RUN = dict(platen_mach=0.04, target_gpa=0.15, hold_steps=200)


def drive_old_whole(out):
    """The locked program from the start to the end of the opening, unchanged, with its own damping (0.05 in hold and opening); one CPU thread."""
    import taichi as ti
    import suyoung_3d_am_benchmark as old
    init = ti.init
    ti.init = lambda **k: init(cpu_max_num_threads=1, **k)
    r = old.run_am_3way_benchmark("legacy_whole", am_model="full_mpm", arch="cpu", trace_every_frames=1, dens_gen="lab20261014", floor_bc="k_floor", lid_bc="linear", lid_control="two_stage_servo", **WHOLE_BED, **WHOLE_RUN)
    Path(out).write_text(json.dumps(r, default=float))
    return 0


@unittest.skipUnless(SLOW, "slow part (--slow)")
class Legacy(TiCase):
    def test_hold_and_opening_agree_with_the_locked_program(self):
        """EV2A-02: old contact rule and the old damping: pressure in every frame, end of the hold, detaching step, springback, solid fraction as pressed."""
        eng = self.eng
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, "-B", "-W", "ignore", str(Path(__file__).resolve()), "--drive-old-whole", str(Path(d) / "old.json")], check=True, stdout=subprocess.DEVNULL)
            ref = json.loads((Path(d) / "old.json").read_text())
            bed = eng.bed_from_packing(old_colours=True, **WHOLE_BED)
            with redirect_stdout(io.StringIO()):
                r = eng.run_bed(bed, d, name="new", stop_after="unload", damp_hold=0.05, damp_unload=0.05, engine_options=dict(contact_rule="legacy_pairwise"), **WHOLE_RUN)
            height = {}
            for k in ("hold", "unload"):
                with np.load(Path(d) / f"new.part1.state_end_{k}.npz") as st:
                    z = (st["x"][:, 2].astype(float) - bed.z_floor) * bed.lx_um
                am = bed.body < bed.info["n_am"]
                height[k] = max(np.percentile(z[am], 99.5), np.percentile(z[~am], 99.5))
        old_p = {q["step"]: q["p_top_gpa"] for q in ref["trace"] if "p_top_gpa" in q}
        off = {k: max(abs(f["p_lid_gpa"] - old_p[f["steps"]]) for f in r["frames"] if f["phase"] == k) for k in ("load", "hold", "unload")}
        spring, sch, held = 100.0 * (height["unload"] / height["hold"] - 1.0), r["parts"][0]["schedule"], [f for f in r["frames"] if f["phase"] == "hold"][-1]
        print(f"\n  [Legacy] whole run: springback {spring:.3f} % (locked {ref['springback_pct']:.3f}), detached at opening step {sch['detach_step']} ({ref['detach_step']}), largest lid pressure difference "
              + ", ".join(f"{k} {q:.1e}" for k, q in off.items()) + f" GPa, solid fraction after the hold {held['solid_fraction']:.5f} ({ref['phi_deformed_j_load']:.5f})", end="")
        self.assertEqual([sch["steps_load"], sch["steps_hold"], sch["steps_unload"], sch["detach_step"], sch["detached"]], [ref[k] for k in ("steps_load", "steps_hold", "steps_unload", "detach_step", "detached")])
        self.assertLessEqual(max(off.values()) / WHOLE_RUN["target_gpa"], LINE_LEGACY_P_REL)
        self.assertLessEqual(abs(spring - ref["springback_pct"]), LINE_LEGACY_SPRINGBACK)
        self.assertAlmostEqual(held["solid_fraction"], ref["phi_deformed_j_load"], delta=2e-5)

    def test_agrees_with_the_locked_program(self):
        eng = self.eng
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, "-B", str(Path(__file__).resolve()), "--drive-old", str(Path(d) / "old.npz")], check=True,
                           stdout=subprocess.DEVNULL)
            ref = dict(np.load(Path(d) / "old.npz"))
        bed = eng.bed_from_packing(old_colours=True, mu_am_se=LEGACY_RUN["mu_am_se"], **LEGACY_BED)
        sim = eng.Engine(bed, contact_rule="legacy_pairwise")
        clk = eng.clock(bed, platen_mach=LEGACY_RUN["platen_mach"])
        self.assertEqual(clk["dt"], sim.dt)
        sim.run(1, 0.0)                                             # the old program's warm-up step
        done, rows = 0, []
        for stop in LEGACY_STEPS:
            while done < stop:
                sim.frame()
                sim.run(20, -clk["v_wall"])
                done += 20
            fr, st = sim.frame(), sim.state()
            dx = np.abs(st["x"].astype(float) - ref[f"x{stop}"])
            dx[:, :2] = np.minimum(dx[:, :2], 1.0 - dx[:, :2])
            p_old = ref[f"p{stop}"]
            rows.append((stop, dx.max() * bed.nx, np.abs(st["v"] - ref[f"v{stop}"]).max() / clk["v_wall"], np.abs(st["F"] - ref[f"F{stop}"]).max(),
                         p_old[:2].sum(), abs(fr["p_lid_gpa"] - p_old[:2].sum()), abs(fr["p_floor_gpa"] - p_old[2:].sum()),
                         float(np.mean(st["x"] == ref[f"x{stop}"]))))
        for r in rows:
            print("\n  [Legacy] step %4d: largest |dx| %.1e cell, |dv| %.1e lid speeds, |dF| %.1e; lid %.5f GPa, off by %.1e, floor off by %.1e GPa; "
                  "%.1f %% of the coordinates bit-equal" % (*r[:7], 100 * r[7]), end="")
        self.assertGreater(rows[-1][4], 0.0)
        self.assertLessEqual(max(r[1] for r in rows), LINE_LEGACY_X_CELLS)
        self.assertLessEqual(max(r[5] for r in rows) / LEGACY_RUN["target_gpa"], LINE_LEGACY_P_REL)


def main():
    if len(sys.argv) == 3 and sys.argv[1] == "--drive-old":
        return drive_old(sys.argv[2])
    if len(sys.argv) == 3 and sys.argv[1] == "--drive-old-whole":
        return drive_old_whole(sys.argv[2])
    try:
        if "--selftest" in sys.argv:
            sys.argv.remove("--selftest")
        unittest.main(argv=[a for a in sys.argv if a not in ("--slow", "--double")])
    finally:
        print("seconds (first run: with compilation):", ", ".join(f"{n} {s:.1f}" for s, n in sorted(SECONDS, reverse=True)[:12]), f"; all {sum(s for s, _ in SECONDS):.0f}")


if __name__ == "__main__":
    sys.exit(main())
