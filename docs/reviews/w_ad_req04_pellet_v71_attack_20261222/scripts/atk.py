#!/usr/bin/env python3
"""Shared helpers of the attack on pellet v7.1 (synthetic beds only).

Uses the bed generator of the module's own tests (`campaign()`); everything else here is written from the text.
"""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, os.environ.get("ATK_MOD", str(HERE / "tree" / "scripts")))

import req04_weak_boundary as wb  # noqa: E402
import test_req04_weak_boundary as t  # noqa: E402

PLAN, TESTS = t.PLAN, t.TESTS
HOLDS = ("hold_2p5", "hold_3p0")
END = t.END
BED = ("100", "311")
WS = ("0.11", "0.28", "0.56")
KM = {W: ("main",) + BED + (W,) for W in WS}
KC = ("comp_fixed025",) + BED + ("0.11",)
BEDKEYS = [KM[W] for W in WS] + [KC]


def bed(P="100", seed="311"):
    return {k: r for k, r in t.campaign().items() if k[1:3] == (P, seed)}


def look(runs, tests=TESTS, plan=PLAN):
    """{(key, state): (verdict, sorted reasons)} for the runs that are there (dict or list)."""
    rows = list(runs.values()) if isinstance(runs, dict) else list(runs)
    here = {(r.arm, r.P_fab_MPa, r.seed, r.W_Jm2) for r in rows}
    return {(c.key, c.state): (c.verdict, {k: dict(v) for k, v in c.why.items()}) for c in wb.decide(plan, rows, tests) if c.key in here}


def pack(runs, tests=TESTS, plan=PLAN):
    return wb.package(plan, list(runs.values()) if isinstance(runs, dict) else list(runs), tests)


def short(k):
    (arm, P, s, W), st = k
    return f"{'cmp' if arm != 'main' else 'W' + W}@{st[-3:].replace('p', '.')}"


hold = t.with_hold


def fset(run, state, bond, comp, value):
    """The run with one force component of one bond in one hold set to value."""
    f = dict(run.holds[state].forces)
    v = list(f[bond])
    v[comp] = value
    f[bond] = tuple(v)
    return hold(run, state, forces=f)


def all_forces(run, state, fn):
    return hold(run, state, forces={b: fn(b, v) for b, v in run.holds[state].forces.items()})


def rep(seq, m, **ch):
    seq = list(seq)
    seq[m] = seq[m]._replace(**ch)
    return tuple(seq)
