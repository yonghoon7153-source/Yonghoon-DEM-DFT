#!/usr/bin/env python3
"""Tests of scripts/suyoung_3d_engine_v2.py (3D MPM compaction engine v2).  DEVELOPMENT_DATA_ONLY, physics_result false.

Written before the engine (design: docs/reviews/suyoung_3d_engine_v2_20261222/design.md).  Lines marked [design] come from
its table, the others were fixed here before the first run.  Everything on ONE CPU thread.

  NodeLaw    V1, one grid node: hand cases, exact answer without friction (every set of active conditions tried, float64),
             the accepted 2D solver for coplanar nodes with friction, a manufactured sliding answer, renumbering, balance,
             unsolved nodes are counted, a full list stops the run
  Flight     V0, one sphere flies through the periodic boundary and spins
  Block      V2, laterally confined block pressed through yield, against the hand solution; energy ledger of the same run
  Volume     thousands of yielding steps do not change the volume a point believes to have (float32)
  Reading    centre of a body that is wider than half the periodic box
  Walls      lid and floor: never pull, load per body adds up, a body that does not touch gets exactly zero;  (slow) the optional
             wall rule 'mirror' does not give way
  Colours    two bodies of one colour cannot share a node before the next colouring; the counter and the stops work; other
             colours give the same run bit for bit
  Gap        surface points measure the local distance; the touch rule 'local_gap' waits for the surfaces, 'none' does not; the two
             numbers of its lead come from the kinematics of a contact edge alone
  Restart    a run from a saved state repeats the uninterrupted run bit for bit; states of other beds or rules are refused
  Ledger     no energy is made in an oblique collision with friction, all parts are booked
  PackedBed  (slow) a tiny packed bed pressed, held and opened in one go; resumed from the end of loading = the same numbers
  TwoSpheres (slow) force between two spheres against finite elements, 12 cells per diameter
  Schedule   load -> hold -> unload as one schedule: same lid speeds as the locked program's rules (no Taichi)
  Guard      the locked old program is unchanged; registered defaults
  Legacy     (slow) old contact rule: agreement with the locked program after a few hundred loading steps

  python scripts/test_suyoung_3d_engine_v2.py --selftest           fast part
  python scripts/test_suyoung_3d_engine_v2.py --selftest --slow    all
  python scripts/test_suyoung_3d_engine_v2.py NodeLaw Block        chosen classes
"""
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

import numpy as np

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
SLOW = "--slow" in sys.argv or os.environ.get("SUYOUNG_ENGINE_SLOW") == "1"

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


SECONDS, KEPT = [], {}


def engine():
    try:
        import taichi  # noqa: F401
    except ImportError as exc:
        raise unittest.SkipTest("Taichi not installed") from exc
    import suyoung_3d_engine_v2 as eng
    return eng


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


    @unittest.skipUnless(SLOW, "slow part (--slow)")
    def test_mirror_wall_does_not_give_way(self):
        """A confined elastic block at 1.5 % strain: lid travel that is not strain in its middle half (cells, both walls).  The lid
        passes through positions between the nodes."""
        eng = self.eng
        mat = eng.Material("SE_elastic", 22.06, 0.36, 1e6, 1.0)
        cp, _ = eng.wave_speeds(mat)
        cells, h, w, v, give = 8, 1.5, 3.0 / 8.0, 0.002 * cp, {}
        for rule in ("local_gap", "mirror"):
            eng.start("cpu", threads=1)
            bed = eng.bed_from_bodies([eng.Box((0.0, 0.0, 0.0), (w, w, h), 0, squeeze=v / (h / w))], materials=(mat,), friction=((0.0,),),
                                      box_um=(w, w, h + 1.0), cells_per_um=cells, lid_um=h)
            sim = eng.Engine(bed, wall_touch_rule=rule)
            z0 = sim.points()[:, 2]
            low, high = np.abs(z0 - 0.25 * h) < 0.1, np.abs(z0 - 0.75 * h) < 0.1
            for _ in range(22):
                sim.run(20, -v)
                fr = sim.frame()
            z = sim.points()[:, 2]
            middle = math.log((z[high].mean() - z[low].mean()) / (z0[high].mean() - z0[low].mean()))
            whole = math.log((sim.z_lid - bed.z_floor) * bed.lx_um / h)
            give[rule] = (middle - whole) * h * cells
            self.assertLess(abs(fr["d_slip"]), 0.02 * fr["w_lid"])                  # a wall at rest does no work, the lid only its own
        print(f"\n  [Walls] at {-whole:.4f} strain both walls give way by " + ", ".join(f"'{k}' {q:+.4f}" for k, q in give.items()) + " cell", end="")
        self.assertLess(abs(give["mirror"]), 0.25 * give["local_gap"])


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

    def test_when_the_two_rules_start_to_push(self):
        """Approach at 0.004 c each ('none' from 2.5 cells, 'local_gap' from 0.4): distance of the surfaces when 1 % of the approach speed is gone."""
        at = {}
        for touch in ("none", "local_gap") if SLOW else ("local_gap",):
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
        self.assertGreater(at.get("none", 1.0), 0.5)
        self.assertLess(abs(at["local_gap"]), 0.25)


class Restart(TiCase):
    def test_pressed_bed(self):
        cp, _ = self.eng.wave_speeds(self.eng.material_se())
        for wall in ("local_gap", "mirror") if SLOW else ("local_gap",):
            self.eng.start("cpu", threads=1)
            frames = self.compare(little_bed(self.eng), -0.05 * cp, dict(touch_rule="local_gap", wall_touch_rule=wall))
            self.assertGreater(frames[-1]["p_lid_gpa"], 0.0)
            self.assertGreater(frames[-1]["nodes_three_or_more"], 0)
            least = min(np.diff([f["d_slip"] for f in frames])) / frames[-1]["w_lid"]
            if wall == "local_gap":
                self.assertGreaterEqual(least, -1e-9)                                # the contact rule never gives energy
            else:
                # the images do not know the pushes between the bodies: such a wall can give or take a little
                print(f"\n  [Restart] mirror wall gives at most {max(0.0, -least):.4f} of the lid work in a frame", end="")
                self.assertGreaterEqual(least, -0.02)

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

    def compare(self, bed, lid_v, kw, n=4):
        """All frames in one go, and half of them + save + a new engine + load + the rest."""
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


@unittest.skipUnless(SLOW, "slow part (--slow)")
class PackedBed(TiCase):
    """A tiny packed bed pressed, held and opened in one go through the same function as the command line."""
    KW = dict(name="tiny", target_gpa=0.15, platen_mach=0.04, stop_after="unload", hold_steps=200, max_load_steps=12000,
              engine_options=dict(touch_rule="local_gap", wall_touch_rule="local_gap", n_colours=(4, 16)))

    def bed(self):
        return self.eng.bed_from_packing(cells_per_d_se=4, seed=102, lx_um=3.0, ly_um=3.0, lz_um=4.5, d_am_um=1.5, n_am_target=4)

    def test_press_hold_open_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            whole = self.eng.run_bed(self.bed(), Path(d) / "a", **self.KW)
            self.assertEqual(whole["status"], "OK")
            self.assertEqual(whole["code_sha256"], hashlib.sha256((HERE / "suyoung_3d_engine_v2.py").read_bytes()).hexdigest())
            self.assertEqual(whole["old_program_sha256"], LOCKED_SHA256)
            self.assertTrue(whole["schedule"]["reached_target"] and whole["schedule"]["detached"])
            held = [f for f in whole["frames"] if f["phase"] == "hold"]
            print(f"\n  [PackedBed] {whole['schedule']}; at the end of the hold lid {held[-1]['p_lid_gpa']:.3f} floor {held[-1]['p_floor_gpa']:.3f} GPa", end="")
            end = whole["frames"][-1]
            self.assertEqual(end["p_lid_gpa"], 0.0)
            self.assertGreaterEqual(min(np.diff([f["d_slip"] for f in whole["frames"]])), -1e-9 * end["w_lid"])      # rounding of the sums
            self.assertLess(end["d_plastic"] + end["d_friction"], end["w_lid"])
            self.eng.start("cpu", threads=1)
            rest = self.eng.run_bed(self.bed(), Path(d) / "b", resume=Path(d) / "a" / "tiny.state_end_load.npz", **self.KW)
            n = len(rest["frames"])
            self.assertEqual(n, sum(f["phase"] != "load" for f in whole["frames"]))
            self.assertEqual(rest["frames"], whole["frames"][-n:])                          # every number of every frame
            self.assertEqual(rest["schedule"], whole["schedule"])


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


@unittest.skipUnless(SLOW, "slow part (--slow)")
class Legacy(TiCase):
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
    try:
        if "--selftest" in sys.argv:
            sys.argv.remove("--selftest")
        unittest.main(argv=[a for a in sys.argv if a != "--slow"])
    finally:
        print("seconds (first run: with compilation):", ", ".join(f"{n} {s:.1f}" for s, n in sorted(SECONDS, reverse=True)[:12]), f"; all {sum(s for s, _ in SECONDS):.0f}")


if __name__ == "__main__":
    sys.exit(main())
