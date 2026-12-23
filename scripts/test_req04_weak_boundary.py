#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad request 4 pellet registration v7.2 — tests for scripts/req04_weak_boundary.py.

    python3 scripts/test_req04_weak_boundary.py            # all tests
    python3 scripts/test_req04_weak_boundary.py --selftest # same (inventory entry point)
    python3 scripts/test_req04_weak_boundary.py --examples # hand examples (= the output block in the v7 map, section 4)

No server, no DEM run, no measured value: every input below is made up or is one of the reviewers' hand examples.
Test names carry the finding: C101 = R4V6C-P101 (Codex), A103 = R4V6A-P103 (Antigravity), PA01 = PA7-01 (attack review of v7);
V71C101 = R4V7C-P101 and V71A201 = R4V7A-P201 (the two reviews of v7, fixed in v7.1); PA71_01 = PA71-01 (attack review of v7.1);
V72C101 = R471C-P101 and V72A201 = R471A-P201 (the two reviews of v7.1, fixed in v7.2).
`v6_*` = the rule as v6 wrote it, kept here so that each counterexample shows the wrong answer of the old rule next to the right one.
`Text` = the whole output once more, written from the registration text alone, without any function of the module.
"""
from __future__ import annotations

import functools
import hashlib
import itertools
import math
import random
import re
import subprocess
import sys
import tempfile
import unittest
from decimal import ROUND_CEILING, ROUND_FLOOR, Context, Decimal, localcontext
from fractions import Fraction as F
from pathlib import Path
from unittest import mock

_THIS_DIR = Path(__file__).resolve().parent
ROOT = _THIS_DIR.parent
sys.path.insert(0, str(_THIS_DIR))

import req04_weak_boundary as wb  # noqa: E402
from req03_trackb_bpm_mapping import map_bpm_bond  # noqa: E402

try:
    import numpy as np
except ImportError:                                            # the runner needs numpy; everything else is stdlib only
    np = None


# ───────────────────────── the rules as v6 wrote them (map sec 4 · draft L325 · L345 · L420) ─────────────────────────

def v6_q_count(v, k):
    s = sorted(v); n = len(s); i = -(-n * k // 100)            # noqa: E702
    return s[i - 1], i == 1, i == n


def v6_q_area(v, A, k):
    pairs = sorted(zip(v, range(len(v)), A)); tot = sum(A); c = 0.0      # noqa: E702
    for m, (x, _id, a) in enumerate(pairs, start=1):
        c += a
        if 100.0 * c >= k * tot:
            return x, m == 1, m == len(pairs)


def v6_components(p):
    """'법선 항만 점검됐거나 다른 세 항 가운데 하나라도 N/A 면 normal_only'."""
    ok = {c: p[c] == "pass" for c in p}
    if all(ok.values()):
        return "four"
    if (ok["Fn"] and not any(ok[c] for c in ("Fs", "taub", "taut"))) or not all(ok[c] for c in ("Fs", "taub", "taut")):
        return "normal_only"
    return "(정해지지 않음)"


# ───────────────────────── a resolved run (faces and bonds already sorted out) ─────────────────────────

def normal(nz):
    z = float(nz)
    return (wb.canon(math.sqrt(1.0 - z * z)), "0.0", wb.canon(nz))


def make_run(W="0.11", a_req=("0.05", "0.1", "0.25", "0.07", "0.12"), broken=("hold_2p5", "", "hold_3p0", "", ""), rule=None):
    b = (rule or wb.log_radius_bins)(list(a_req), "0.5")
    faces = (wb.Face(1, 1, 2, "1.0", normal("0.9"), ("1.0", "1.0", "1.0"), "inner", "pore_nbr"),
             wb.Face(2, 1, 3, "1.0", normal("0.9"), ("1.0", "2.0", "1.0"), "inner", "bonded"),
             wb.Face(3, 2, 3, "2.0", normal("0.1"), ("2.0", "2.0", "1.0"), "inner", "bonded"),
             wb.Face(4, 3, 4, "0.5", normal("-0.6"), ("2.0", "3.0", "1.0"), "inner", "bonded"),
             wb.Face(5, 1, 4, "0.05", normal("0.6"), ("1.0", "3.0", "1.0"), "inner", "geo_only"),
             wb.Face(6, 4, 5, "0.4", normal("0.3"), ("3.0", "3.0", "0.0"), "boundary", "bonded"))
    where = (2, 3, 3, 4, 6)                                    # face 3 carries two bonds
    bonds = tuple(wb.Bond(k + 1, where[k], b.a_req[k], b.a_used[k], wb.critical_force_nN(b.a_used[k], W), broken[k]) for k in range(5))
    keys = dict(run_id=f"P010_s1_W{W}_main", arm="main", P_fab_MPa="10", seed="1", W_Jm2=W, a_b_rule="a_c",
                a_bin_rule="log_rel2pct", a_rel_err_max=wb.canon(float(b.rel_err_max)))
    return wb.Run(keys, faces, bonds)


def two_bond_face(radii, A_GB, W="0.11", broken=("", "")):
    f = wb.Face(1, 1, 2, A_GB, ("0", "0", "1"), ("0", "0", "0"), "inner", "bonded")
    return f, [wb.Bond(k + 1, 1, wb.canon(a), wb.canon(a), wb.critical_force_nN(a, W), broken[k]) for k, a in enumerate(radii)]


# ───────────────────────── a little campaign: 9 beds x (3 + 1) runs, measured values only ─────────────────────────

def new(name, *args):
    """An input type of the module.  A module that does not have it yet fails test by test, not at import."""
    return getattr(wb, name)(*args) if hasattr(wb, name) else None


SEEDS = {"10": ("211", "223", "227"), "100": ("307", "311", "313"), "400": ("401", "409", "419")}
PLAN = new("Plan", SEEDS, 8)                                   # 8 particles per bed instead of 2,112
FORCE_PAIRS = {"dump_rebuild": (("Fn", "3.0", "3.000002"), ("Fn", "-2.0", "-1.999999"), ("Fs", "0.5", "0.5"), ("taub", "0.25", "0.25"),
                                ("taut", "-0.125", "-0.125"), ("Fs", "0.0", "1e-09")),
               "bond_local_force": (("engpot0", "0.0", "0.0375"), ("Fn", "3.0", "3.0"), ("Fn", "-2.0", "2.0"), ("Fn_moving", "3.0", "3.4"))}    # the direct path fails F0-1
DIRECT_PATH = (("engpot0", "0.0", "0.0"), ("Fn", "3.0", "3.0"), ("Fn", "-2.0", "-2.0"), ("Fn_moving", "3.0", "3.000001"))                       # a direct path that passes
TESTS = new("Tests", FORCE_PAIRS, ("3e-13", "0.99999"))
sha = lambda text: hashlib.sha256(text.encode()).hexdigest()   # noqa: E731


def bed_faces(kp, ks):
    """A closed little bed: cells 1-4 inside, 5-8 at the plates; every area differs from bed to bed.  Returns [(i, j, A, n)].

    math.fsum, not sum(): the built-in sum of floats changed in Python 3.12, and the bed has to be the same bed on every version.
    """
    g = 1.0 + 0.11 * kp + 0.017 * ks
    given = [(1, 2, 0.31, (0.2, 0.1, 0.9)), (1, 3, 0.25, (0.9, 0.3, 0.2)), (1, 4, 0.11, (0.3, -0.6, 0.7)), (2, 3, 0.40, (-0.4, 0.8, -0.45)),
             (2, 4, 0.05, (0.1, 0.2, -0.97)), (3, 4, 0.22, (-0.5, -0.5, 0.71)), (5, 6, 0.17, (0.7, -0.2, 0.1)), (6, 7, 0.21, (0.1, 0.9, -0.3))]
    left = {p: [0.0, 0.0, 0.0] for p in range(1, 9)}
    out = []

    def add(i, j, v):
        size = math.sqrt(math.fsum(x * x for x in v))
        out.append((i, j, size, tuple(x / size for x in v)))
        for k in range(3):
            left[i][k] += v[k]
            left[j][k] -= v[k]
    for i, j, A, n in given:
        size = math.sqrt(math.fsum(x * x for x in n))
        add(i, j, tuple(g * A * x / size for x in n))
    for p in (1, 2, 3, 4):                                     # inner cells close in all three directions
        add(p, p + 4, tuple(-x for x in left[p]))
    for p in (5, 6, 7):                                        # cells at a plate close in x and y (cell 8 then closes by itself)
        add(p, 8, (-left[p][0], -left[p][1], 0.07 * (p - 4)))
    return out


BONDS = ((31, 1, 3, 0.06), (32, 1, 3, 0.11), (33, 1, 4, 0.09), (34, 2, 3, 0.17), (35, 2, 4, 0.20), (36, 1, 5, 0.13), (37, 6, 7, 0.08),
         (38, 1, 8, 0.07))                                     # every particle has one · 31 + 32 share a face · 35 is wider than its face · 38 has no face
BREAKS = {("main", "0.11"): ((33, 9000), (31, 20000)), ("main", "0.28"): ((36, 30000),), ("main", "0.56"): (),    # 30000 = after the 3.0 hold
          ("comp_fixed025", "0.11"): ((34, 15400), (35, 25700))}                                                # the very last step of each hold
S3_STEP, END = 5000, {"hold_2p5": 15400, "hold_3p0": 25700}
RHO = {"hold_2p5": "qualified", "hold_3p0": "pure_bond_network"}


def records(state, wobble=0.002):
    """Ramp (three records), then the 101 records of the hold."""
    P, start, ramp = (2.5, 5100, (1.1, 1.9, 2.45)) if state == "hold_2p5" else (3.0, 15500, (2.61, 2.88))
    hold = [(P * (1 + wobble * ((k * 37) % 11 - 5) / 5), 1.01 * P * (1 + wobble * ((k * 23) % 7 - 3) / 3)) for k in range(101)]
    rows = [(p, 1.02 * p) for p in ramp] + hold
    return tuple((start + 100 * m, wb.canon(p), wb.canon(v)) for m, (p, v) in enumerate(rows))


def from_the_area_tool(run, faces):
    """The run with this face list, and with the number and fingerprint the area tool wrote down when it made this very list."""
    run = run._replace(faces=tuple(faces))
    return run._replace(face_list=Text.face_list(run.faces)) if "face_list" in run._fields else run


def raw_run(arm, P, seed, W):
    kp, ks = list(SEEDS).index(P), SEEDS[P].index(seed)
    tag = f"{arm}|{P}|{seed}|{W}"
    R = {p: 0.5 + 0.004 * p for p in range(1, 9)}
    bonded = {(i, j) for _b, i, j, _a in BONDS}
    faces = []
    for m, (i, j, A, n) in enumerate(bed_faces(kp, ks)):
        d = 0.95 if (i, j) in bonded else 1.12 if (i, j) == (1, 2) else 0.93 + 0.001 * m
        faces.append(wb.RawFace(101 + 3 * m, i, j, wb.canon(A), wb.canon(d), tuple(map(wb.canon, n)),
                                (wb.canon(0.1 * m + 0.05), wb.canon(0.2 * m + 0.01 + ks), wb.canon(0.3 * m + 0.02 + kp))))
    a_req = [a * (1 + 0.05 * kp + 0.007 * ks) if arm == "main" else 0.25 for _b, _i, _j, a in BONDS]
    a_used = Text.bins(a_req)
    bonds = tuple(wb.RawBond(b, i, j, wb.canon(q), u, Text.F_rc(u, W)) for (b, i, j, _a), q, u in zip(BONDS, a_req, a_used))
    breaks = BREAKS[arm, W]
    shift = {"0.11": 0.0, "0.28": 0.0, "0.56": 1e-4}[W]
    holds = {}
    for s in ("hold_2p5", "hold_3p0"):
        dead = {b for b, step in breaks if step <= END[s]}
        force = {b: tuple(wb.canon(x * (1 + shift)) for x in ((-1) ** m * (3.0 + m + kp), 0.4 + 0.1 * m, 0.02 * (m + 1), 0.01 * (m + 2)))
                 for m, (b, _i, _j, _a) in enumerate(BONDS) if b not in dead}
        holds[s] = wb.Hold(records(s), END[s], sha(tag + s), force, RHO[s])
    run = wb.RunInput(arm, P, seed, W, tuple(wb.Particle(p, wb.canon(R[p]), p > 4) for p in range(1, 9)), (), bonds, breaks,
                      S3_STEP, sha(tag + "S3"), holds, (sha("lmp"), 8, "2.5e-05"), "dump_rebuild", "MDR")
    return from_the_area_tool(run, faces)


@functools.lru_cache(maxsize=None)
def clean_runs():
    return tuple(((arm, P, s, W), raw_run(arm, P, s, W)) for P in SEEDS for s in SEEDS[P]
                 for arm, W in (("main", "0.11"), ("main", "0.28"), ("main", "0.56"), ("comp_fixed025", "0.11")))


def campaign():
    """{(arm, P_fab, seed, W): run}, 36 runs.  Untouched, all 72 cells are eligible.  (Runs are never changed in place.)"""
    return dict(clean_runs())


WIDE = "φ > 1 인 면 {} 개 (런 전체 · 결합 넓이의 합이 면보다 크다 · G_face > W · 자르지 않은 값)"
NO_FACE = "면이 없는 S3 결합 {} 개는 φ · σ_face · G_face 와 줄마다의 결합 수 · 파단 수에 들지 않았다"


def with_hold(run, state, **changes):
    return run._replace(holds=dict(run.holds, **{state: run.holds[state]._replace(**changes)}))


def mixed_campaign():
    """The campaign with the odd cases that put a label on a file that still leaves."""
    runs = campaign()
    k = ("main", "10", "223", "0.11")                          # one bed without its 3.0 hold: n = 2 there
    runs[k] = with_hold(runs[k], "hold_3p0", records=runs[k].holds["hold_3p0"].records[:-7])
    for W in ("0.28", "0.56"):                                 # twisting could not be read: normal_only
        k = ("main", "100", "307", W)
        for s in ("hold_2p5", "hold_3p0"):
            runs[k] = with_hold(runs[k], s, forces={b: v[:3] + (None,) for b, v in runs[k].holds[s].forces.items()})
    for k in [k for k in runs if k[1:3] == ("400", "409")]:    # one neighbour pair with a face of no area, and a bond on it: in all four runs, a bed has one face list
        r, W = runs[k], k[3]
        a_req = [b.a_req_um for b in r.bonds] + ["0.0912" if k[0] == "main" else "0.25"]
        bonds = tuple(b._replace(a_used_um=u, F_rc_nN=Text.F_rc(u, W)) for b, u in zip(r.bonds + (wb.RawBond(39, 3, 5, a_req[-1], None, None),), Text.bins(a_req)))
        r = from_the_area_tool(r, r.faces + (wb.RawFace(999, 3, 5, "0.0", "1.2", ("0.0", "0.6", "0.8"), ("0.0", "0.0", "0.0")),))._replace(bonds=bonds)
        for s in ("hold_2p5", "hold_3p0"):
            r = with_hold(r, s, forces={**r.holds[s].forces, 39: ("1.5", "0.1", "0.01", "0.01")})
        runs[k] = r
    k = ("main", "400", "419", "0.28")
    runs[k] = runs[k]._replace(pressure_history="G-O 대리")
    k = ("main", "400", "419", "0.56")                         # nothing worth a word was left out: no label for the omitted repulsion
    for s in ("hold_2p5", "hold_3p0"):
        runs[k] = with_hold(runs[k], s, rho_class="none")
    return runs


@functools.lru_cache(maxsize=None)
def packaged():
    """The mixed campaign is packaged once and only read after that → (runs, package)."""
    runs = mixed_campaign()
    return runs, wb.package(PLAN, list(runs.values()), TESTS)


@functools.lru_cache(maxsize=None)
def clean_package():
    """The untouched campaign, packaged once: 72 cells GO, 217 files."""
    return wb.package(PLAN, list(campaign().values()), TESTS)


def read_csv(blob):
    lines = blob.decode("utf-8").split("\n")
    assert lines[-1] == "" and "\r" not in lines[0]
    cols = lines[0].split(",")
    return cols, [dict(zip(cols, x.split(","))) for x in lines[1:-1]]


# ───────────────────────── the same output from the text alone ─────────────────────────

class Text:
    """Sections 5, 6-3-6, 7-3, 7-4 and 7-5 read as they are written: exact decimals and plain loops, nothing from the module."""
    LIMIT = "전 접촉 결합과 결정 입계 W 를 가정한 상한 쪽 시나리오다.  냉간 성형체 실측 보정과 펠릿 강도의 엄밀한 상한은 확인하지 않았다."
    P_OP = {"hold_2p5": "2.5", "hold_3p0": "3.0"}

    @classmethod
    def bins(cls, a_req):
        return cls._bins(tuple(map(float, a_req)))

    @staticmethod
    @functools.lru_cache(maxsize=None)
    def _bins(a_req):
        """Section 5: more and more bins until every bond is within 2 %; an exact tie goes to the upper bin."""
        a = [Decimal(repr(x)) for x in a_req]
        lo, hi = min(a), max(a)
        if lo == hi:
            return tuple(repr(x) for x in a_req)
        with localcontext(Context(prec=60)):
            for n in itertools.count(1):
                u = [Decimal(f"{lo * ((hi / lo).ln() * (2 * k + 1) / (2 * n)).exp():.11E}") for k in range(n)]
                used = [u[sum(1 for k in range(n - 1) if x * x >= u[k] * u[k + 1])] for x in a]
                if all(abs(w - x) <= Decimal("0.02") * x for w, x in zip(used, a)):
                    return tuple(repr(float(w)) for w in used)

    @staticmethod
    @functools.lru_cache(maxsize=None)
    def F_rc(a_used, W):
        return "%.12e" % map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(a_used), W_Jm2=float(W)).f_rc_micro

    @staticmethod
    def face_list(faces):
        """Section 6-3-6: how many faces, and the sha256 of 'id,i,j,A_GB,d,n_x,n_y,n_z,c_x,c_y,c_z' line by line in the order of the ids."""
        lines = [",".join([str(f.face_id), str(f.i), str(f.j), f.A_GB_um2, f.d_um, *f.n, *f.c]) for f in sorted(faces, key=lambda f: f.face_id)]
        return len(lines), sha("\n".join(lines))

    @staticmethod
    def percent(part, whole):
        """Section 6-3-6: three significant digits, rounded once from the exact share, ties to even; 0 and 100 only where nothing or everything is meant."""
        x = 100 * F(part) / F(whole)
        if x in (0, 100):
            return f"{int(x)} %"
        top = len(str(int(x))) if x >= 1 else 1 - next(k for k in itertools.count(1) if x * 10 ** k >= 1)             # 10^(top-1) <= x < 10^top
        for digits in itertools.count(3):
            e = top - digits
            n = round(x / F(10) ** e)                          # round() of a fraction: exact, ties to even
            if n == 10 ** digits:                              # 9.996 is 10.0, not 10.00
                n, e = n // 10, e + 1
            if n * F(10) ** e != 100:
                return f"{Decimal(n).scaleb(e):f} %"

    @staticmethod
    def side(nz):
        z = abs(F(nz))
        return "nz_ge_0.866" if z >= F("0.866") else "nz_0.5_0.866" if z >= F("0.5") else "nz_lt_0.5"

    @classmethod
    def faces(cls, run, state):
        """One dict per face of area > 0 (face id order)."""
        edge = {p.pid for p in run.particles if p.boundary}
        R = {p.pid: F(p.R_um) for p in run.particles}
        gone = {b for b, step in run.breaks if step <= END[state]}
        used = dict(zip([b.bond_id for b in run.bonds], cls.bins([b.a_req_um for b in run.bonds])))
        out = []
        for f in sorted(run.faces):
            A = F(f.A_GB_um2)
            if not A:
                continue
            here = sorted((b for b in run.bonds if (b.i, b.j) == (f.i, f.j)), key=lambda b: b.bond_id)
            live = [b for b in here if b.bond_id not in gone]
            a2, load = sum((F(used[b.bond_id]) ** 2 for b in live), F(0)), sum((F(cls.F_rc(used[b.bond_id], run.W_Jm2)) for b in live), F(0))
            out.append(dict(face_id=str(f.face_id), i=str(f.i), j=str(f.j), population="boundary" if {f.i, f.j} & edge else "inner", orient_bin=cls.side(f.n[2]),
                            A_GB_um2=f.A_GB_um2, n_x=f.n[0], n_y=f.n[1], n_z=f.n[2], c_x_um=f.c[0], c_y_um=f.c[1], c_z_um=f.c[2], n_bond_S3=str(len(here)), n_alive=str(len(live)),
                            n_broken_cum=str(len(here) - len(live)), face_class="bonded" if live else "broken" if here else "geo_only" if F(f.d_um) < R[f.i] + R[f.j] else "pore_nbr",
                            bond_ids=";".join(str(b.bond_id) for b in live), a_req_um=";".join(b.a_req_um for b in live), a_used_um=";".join(used[b.bond_id] for b in live),
                            F_rc_nN=";".join(cls.F_rc(used[b.bond_id], run.W_Jm2) for b in live), A=A, a2=a2,
                            phi_f=math.pi * float(a2 / A), sigma_face_MPa=float(load / 1000 / A), G_face_Jm2=math.pi * float(F(run.W_Jm2) * a2 / A)))
        return out

    @staticmethod
    def quantile(xs, k):                                       # ⌈n k / 100⌉-th value
        return sorted(xs)[-(-len(xs) * k // 100) - 1]

    @staticmethod
    def area_quantile(pairs, k):                               # smallest x with 100 · area(values ≤ x) ≥ k · total
        total = sum(a for _x, a in pairs)
        return min(x for x, _a in pairs if 100 * sum(a for y, a in pairs if y <= x) >= k * total)

    @classmethod
    def row(cls, faces, state, side, pop, rows):
        """The distribution cells and the cumulative pair of one row, from the faces of the file."""
        sel = [f for f in faces if f["population"] == pop and side in ("all", f["orient_bin"])]
        use = [f for f in sel if rows == "all_faces" or f["face_class"] == "bonded"]
        total = sum((f["A"] for f in use), F(0))
        out = dict(state=state, P_op_MPa=cls.P_OP[state], orient_bin=side, population=pop, rows=rows, n_face=str(len(use)), A_face_um2=repr(float(total)),
                   n_face_bonded=str(sum(f["face_class"] == "bonded" for f in sel)), n_face_phi_gt1=str(sum(f["phi_f"] > 1 for f in use)),
                   n_face_multi_bond=str(sum(";" in f["bond_ids"] for f in use)), n_bond_S3=str(sum(int(f["n_bond_S3"]) for f in sel)),
                   n_break_cum_since_S3=str(sum(int(f["n_broken_cum"]) for f in sel)))
        flags, aflags = [], []
        for name, col, unit in (("phi", "phi_f", ""), ("sigma_face", "sigma_face_MPa", "_MPa"), ("G_face", "G_face_Jm2", "_Jm2")):
            xs = [f[col] for f in use]
            for k in (10, 50, 90):
                if not use:
                    out[f"{name}_p{k}{unit}"] = out[f"{name}_aw_p{k}{unit}"] = "N/A"
                    continue
                q, w, place = cls.quantile(xs, k), cls.area_quantile([(x, f["A"]) for x, f in zip(xs, use)], k), -(-len(xs) * k // 100)
                out[f"{name}_p{k}{unit}"], out[f"{name}_aw_p{k}{unit}"] = repr(q), repr(w)
                flags += [f"{name}_p{k}=q_eq_min"] * (place == 1) + [f"{name}_p{k}=q_eq_max"] * (place == len(xs))
                aflags += [f"{name}_aw_p{k}=qa_eq_min"] * (w == min(xs)) + [f"{name}_aw_p{k}=qa_eq_max"] * (w == max(xs))
        out["q_flags"], out["qa_flags"] = set(flags), set(aflags)
        out["phi_area_total"] = math.pi * float(sum(f["a2"] for f in use) / total) if use else "N/A"
        wide = any(math.pi * float(f["a2"] / f["A"]) > 1 for f in use)
        out["phi_area_total_cap1"] = float(sum(min(F(math.pi * float(f["a2"])), f["A"]) for f in use) / total) if wide else out["phi_area_total"]           # nothing to cut: the same number
        for c in ("pore_nbr", "geo_only", "broken"):
            hit = [f["A"] for f in use if f["face_class"] == c]
            shown = use and rows == "all_faces" and pop == "inner"
            out[f"ub_{c}_count_frac"] = repr(len(hit) / len(use)) if shown else "N/A"
            out[f"ub_{c}_area_frac"] = repr(float(sum(hit, F(0)) / total)) if shown else "N/A"
        out["dist_na_reason"] = ";".join(["no_bonded_face_in_bin" if sel else "no_face_in_bin"] * (not use)
                                         + (["bonded_only_row"] if rows == "bonded_faces" else ["boundary_row"] if pop == "boundary" else []))
        return out

    @classmethod
    def cell(cls, runs, key, state, n_bed_GO=3):
        """The columns that are the same in every row of a cell (both files)."""
        run = runs[key]
        arm, P, seed, W = key
        q, u = [[F(x) for x in xs] for xs in ([b.a_req_um for b in run.bonds], cls.bins([b.a_req_um for b in run.bonds]))]
        broken = {k: any(step <= END[state] for _b, step in r.breaks) for k, r in runs.items()}
        partners = [k for k in runs if k[:3] == key[:3] and k != key and not broken[k] and not broken[key]]
        lost = any(v[3] is None for v in run.holds[state].forces.values())
        edge = {p.pid for p in run.particles if p.boundary}
        faces = {(f.i, f.j): F(f.A_GB_um2) for f in run.faces}
        why = {}
        for b in run.bonds:
            for name, hit in (("boundary_bond", {b.i, b.j} & edge), ("no_face", (b.i, b.j) not in faces), ("zero_area", faces.get((b.i, b.j)) == 0)):
                if hit:
                    why.setdefault(name, set()).add(b.bond_id)
        n_dead = sum(step <= END[state] for _b, step in run.breaks)
        live = [sum((b.i, b.j) == p and not any(x == b.bond_id and step <= END[state] for x, step in run.breaks) for b in run.bonds) for p in faces if faces[p]]
        wide, rho = sum(f["phi_f"] > 1 for f in cls.faces(run, state)), run.holds[state].rho_class
        labels = ["출력 (예비)"]
        labels += ["반경 규칙을 바꾼 짝 비교"] * (arm != "main") + ["압력 · 제하 이력 없음 · 요청 ③ 미충족"] * (run.pressure_history != "MDR")
        labels += [f"n = {n_bed_GO}"] * (n_bed_GO < 3) + ["점검 없음 (그 런이 든 W 짝이 없다)"] * (not partners)
        labels += ["normal_only (법선만 확인 · 전단 쪽은 확인 안 됨 · 결합 생존은 네 성분에 다 기댄다)"] * bool(partners and lost)
        labels += [f"반발력을 뺀 결합망 값 (ρ 등급 {rho})"] * (rho != "none")
        labels += [f"생존 결합 한정 (런 전체 S3 뒤 파단 {n_dead} 건)"] * bool(n_dead)
        labels += [f"φ > 1 인 면 {wide} 개 (런 전체 · 결합 넓이의 합이 면보다 크다 · G_face > W · 자르지 않은 값)"] * bool(wide)
        labels += [f"결합이 둘 이상인 면 {sum(n > 1 for n in live)} 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)"] * any(n > 1 for n in live)
        labels += [f"넓이 0 인 면 {sum(not a for a in faces.values())} 개를 뺐다"] * any(not a for a in faces.values())
        off = sum(not faces.get((b.i, b.j)) for b in run.bonds)
        labels += [f"면이 없는 S3 결합 {off} 개는 φ · σ_face · G_face 와 줄마다의 결합 수 · 파단 수에 들지 않았다"] * bool(off)
        return dict(run_id=f"P{int(P):03d}_s{seed}_W{W}_{arm}", arm=arm, P_fab_MPa=P, seed=seed, W_Jm2=W, a_b_rule="a_c" if arm == "main" else "fixed_0.25",
                    a_bin_rule="log_rel2pct", a_rel_err_max=repr(float(max(abs(y - x) / x for x, y in zip(q, u)))), state=state, P_op_MPa=cls.P_OP[state],
                    s4_settled="yes", s4_wcheck="wcheck_no_pair" if arm != "main" else "pass" if partners else "wcheck_na_breaks",
                    s4_wcheck_components="na" if not partners else "normal_only" if lost else "four", force_source="dump_rebuild", force_sign_test="pass",
                    pressure_history=run.pressure_history, omitted_repulsion_class=rho, n_excluded_source="0", n_excluded_geom=str(len(set().union(*why.values()))),
                    frac_excluded_geom_S3=repr(len(set().union(*why.values())) / len(run.bonds)), frac_excluded_geom_S4_increment="0.0",
                    exclusion_reasons=";".join(f"{k}:{len(v)}" for k, v in sorted(why.items())), area_basis="GB_face_S3_Laguerre", n_bed_GO=str(n_bed_GO),
                    labels=";".join(labels), W_basis="crystalline_GB_upper_bound_Xie2024", bonding_fraction_basis="all_contacts_bonded_upper_bound",
                    limit_statement=cls.LIMIT, handover="GO", na_reason="")


# ───────────────────────── hand examples (`--examples`) = the output block in the v7 map, section 4 ─────────────────────────

def outward(x, digits, up):
    """A bound is rounded away from the inside: the low end down, the high end up."""
    return f"{Decimal(x).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_CEILING if up else ROUND_FLOOR)}"


def between(center, power, digits):
    """center · 1.02^±power, rounded outward (exact radii: the binary noise of the bound itself is taken off first)."""
    lo, hi = float(f"{center / 1.02 ** power:.12g}"), float(f"{center * 1.02 ** power:.12g}")
    return f"{outward(repr(lo), digits, False)}-{outward(repr(hi), digits, True)}"


def examples():
    """Every number the v7 text uses for the first time.  Same bytes on every Python version (checked against the map by a test)."""
    out = []
    say = lambda label, text: out.append(f"{label} {text}")    # noqa: E731
    aq = lambda v, A, k: wb.area_quantiles(v, A, (k,))[k]      # noqa: E731
    show = lambda q: f"{q.value:g} [{' '.join(q.flags) or '-'}]"                                  # noqa: E731
    T = lambda a, W: map_bpm_bond(a_um=a, W_Jm2=W, E_GPa=22.06, nu=0.356).T_n_max_MPa             # noqa: E731
    Frc = lambda a, W: float(wb.exact(wb.critical_force_nN(a, W))) / 1000.0                       # noqa: E731  [uN]

    v, A = [0, 1], [0.29, 2.61]
    say("01", f"area quantile 29/290 k=10: v7 {show(aq(v, A, 10))} | v6 function {v6_q_area(v, A, 10)[0]} (100*c {100.0 * A[0]!r} < {10 * (A[0] + A[1])!r})")
    v, A = [0, 1], [0.9999999999999999, 1.0]
    say("02", f"area quantile k=50, areas 0.9999999999999999 and 1: registered text {show(aq(v, A, 50))} | 15-digit text {show(aq(v, ['%.15g' % a for a in A], 50))}")
    v, A = [0.0, 0.0, 0.3, 0.5, 0.6], [0.06, 0.06, 0.30, 0.30, 0.30]
    say("03", "v6 map example k=10/50/90: " + " / ".join(show(aq(v, A, k)) for k in (10, 50, 90)))
    say("04", "exact shares k=10/50/90: " + " / ".join(show(aq(v, A, k)) for k, v, A in (
        (10, [0.0, 0.0, 0.5], [0.011, 0.011, 0.198]), (50, [0.0, 0.0, 0.0, 0.5], [0.009, 0.009, 0.009, 0.027]), (90, [0.0] * 9 + [0.5], [0.1] * 10))))
    v, A = [0.0] * 30 + [0.4] * 70, [0.003] * 30 + [0.013] * 70
    say("05", f"30 % of faces but 9 % of area at zero: count p10 {show(wb.count_quantiles(v)[10])} | area p10 {show(aq(v, A, 10))}")

    for lo, hi in ((0.005, 0.35), (0.01, 0.35), (0.05, 0.25)):
        c = wb.compare_radius_rules([lo, hi], "0.5")
        g, n = c["log"], c["linear80"]
        say("06", f"a_c {lo:g}-{hi:g} um: log bins {g['n_bins']}, weakest bond phi x{g['weakest_phi_ratio']:.4f} F x{g['weakest_F_ratio']:.4f}"
                  f" | linear 80: phi x{n['weakest_phi_ratio']:.4f} F x{n['weakest_F_ratio']:.4f} | linear bins for the same 2 %: {math.ceil((hi - lo) / (2 * 0.02 * lo) - 1e-9)}")
    say("07", "log bins at 2 %: " + ", ".join(f"{lo:g}-{hi:g} um {wb.log_radius_bins([lo, hi], '0.6').n_bins}" for lo, hi in (
        (0.0001, 0.35), (0.001, 0.35), (0.02, 0.35), (0.05, 0.35), (0.001, 0.499))) + f" | at 1 %: 0.005-0.35 um {wb.log_radius_bins([0.005, 0.35], '0.5', '0.01').n_bins}")
    say("08", f"radius within 2 % (ends rounded outward): phi and G x{between(1.0, 2, 4)}, F_rc and sigma x{between(1.0, 1.5, 4)}"
              f" | smallest radius of 0.01-0.35 um: phi x{(float(wb.log_radius_bins([0.01, 0.35], '0.5').a_used[0]) / 0.01) ** 2:.6f}")
    r = {name: (0.25 / float(b)) for name, b in (("requested", 0.05), ("linear 80", wb.linear80_radius_bins([0.05, 0.25]).a_used[0]), ("log", wb.log_radius_bins([0.05, 0.25], "0.5").a_used[0]))}
    say("09", "comparison (0.25) / main (requested 0.05) phi and sigma ratio: " + " | ".join(f"{k} {x ** 2:.4f} {x ** 1.5:.4f}" for k, x in r.items()))
    say("10", "comparison / main at the requested radius, then its range inside the log bins (ends rounded outward): " + " | ".join(
        f"a_c {a:g}: phi {(0.25 / a) ** 2:.3f} ({between((0.25 / a) ** 2, 2, 3)}) sigma {(0.25 / a) ** 1.5:.3f} ({between((0.25 / a) ** 1.5, 1.5, 3)})" for a in (0.05, 0.07, 0.30)))

    say("11", f"radii (1,7) and (5,5): sum a^2 {1 + 49} and {25 + 25} | capacity {1 + 7 * math.sqrt(7):.4f} and {10 * math.sqrt(5):.4f}")
    a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
    p, q = [wb.face_record(*two_bond_face(x, "0.322"), "S3", "0.11") for x in ((0.10, 0.25), (a_eq, a_eq))]
    say("12", f"radii (0.10,0.25) and ({a_eq:.6f} twice), A_GB 0.322, W 0.11: phi {p.phi:.6f} and {q.phi:.6f} | sigma_face {p.sigma:.4f} and {q.sigma:.4f} MPa ({(q.sigma / p.sigma - 1) * 100:+.2f} %)")
    f, two = two_bond_face((0.10, 0.25), "0.322", broken=("hold_2p5", "hold_3p0"))
    say("13", "two bonds, one lost, then both: " + " | ".join(f"{s} {x.face_class} phi {x.phi:.4f} sigma {x.sigma:.2f}" for s, x in ((s, wb.face_record(f, two, s, "0.11")) for s in wb.STATES)))
    say("14", f"compression P_op 3, t_f -3, F_n -3, A_GB 1: definition {wb.k_sc_tf(-3.0, -3.0, 1.0):+g} | v7 1*3/|-3| = {wb.k_sc_tf_from_abs(1.0, 3.0, -3.0):+g} | v6 1*3/(-3) = {1.0 * 3.0 / -3.0:+g}"
              f" ;; P_op 3.0, t_f -0.06, F_n -0.012, A_GB 0.3: definition {wb.k_sc_tf(-0.012, -0.06, 0.3):.4f} | v7 {0.012 / 0.9:.5f}*50 = {wb.k_sc_tf_from_abs(0.012 / 0.9, 3.0, -0.06):.4f}")
    b = wb.break_counts([wb.Bond(k, k, "0.1", "0.1", "1", br) for k, br in enumerate(("hold_2p5", "hold_2p5", ""))], "hold_3p0")
    say("15", "S3 3 bonds, 2 lost up to the 2.5 hold, 0 more up to 3.0: interval {n_break_S4_interval}/{n_entry_alive} | since S3 {n_break_cum_since_S3}/{n_bond_S3}".format(**b))
    say("16", f"F_n/F_rc 0.6 + F_s/F_sc 0.4: B 1, 1/B 1 | normal ratio lambda {1 / 0.6:.4f}")
    say("17", f"unbonded area share, one orientation (areas 1,1; one bond lost) next to another (area 2): in the row {0.5:g} | of all faces {0.25:g}"
              f" | isotropic |n_z| >= 0.866 holds {1 - 0.866:.3f} of the faces -> x{1 / (1 - 0.866):.2f}")
    say("18", f"sum A_bond / sum A_GB, bonded faces only over all faces: 9 % unbonded area x{1 / 0.91:.4f} | 50 % x{1 / 0.5:.4f}")
    say("19", "one 0.25 um bond on a small face (W 0.11): " + " | ".join(
        f"A_GB {A_GB}: phi {x.phi:.3f}, G_face {x.phi:.3f} W, sigma {x.sigma:.1f} MPa" for A_GB, x in ((A_GB, wb.face_record(*two_bond_face((0.25,), A_GB), "S3", "0.11")) for A_GB in ("0.10", "0.059"))))
    par = []
    for a1, a2 in ((0.10, 0.25), (0.12, 0.25)):
        F1, F2 = Frc(a1, 0.11), Frc(a2, 0.11)
        peak = max(F1 * (a1 + a2) / a1, F2)                    # same opening, k = 2 E* a: the weaker bond breaks first
        par.append(f"{a1:.2f}+{a2:.2f} um: sum {F1 + F2:.3f} uN, peak {peak:.3f} uN, sum is {((F1 + F2) / peak - 1) * 100:.1f} % larger")
    say("20", "two bonds pulled together (W 0.11): " + " | ".join(par))
    say("21", f"short form 84.1*sqrt(0.25/a)*sqrt(W/0.11): relative difference {abs(T(0.25, 0.11) - 84.1) / T(0.25, 0.11):.4e}")
    say("22", "W pairs for 3, 2, 1, 0 unbroken runs of a bed: " + ", ".join(str(n * (n - 1) // 2) for n in (3, 2, 1, 0)))

    # E4 · E6: face area borrowed (0.322 um2), one bond, no break.  Rounded once, at the end, to the digits the text shows.
    A_GB, beds = 0.322, (("10 MPa", 0.05, 0.07, 3), ("100 MPa", 0.14, 0.20, 2), ("400 MPa", 0.24, 0.30, 2))
    for tag, w in (("requested radius", 1.0), ("used radius within 2 %", 1.02)):
        say("23", f"E4 load/F_rc at 3.0 MPa, {tag}: " + " ; ".join(
            f"{name} " + " | ".join(f"W {W} {3.0 * A_GB / Frc(hi * w, W):.2f}-{3.0 * A_GB / Frc(lo / w, W):.2f}" for W in (0.11, 0.56))
            for name, lo, hi, _d in beds))
    say("23", f"E4 load/F_rc at 3.0 MPa, comparison arm 0.25 um: W 0.11 {3.0 * A_GB / Frc(0.25, 0.11):.2f}")
    for tag, w in (("requested radius", 1.0), ("used radius within 2 %", 1.02)):
        for name, lo, hi, d in beds:
            phi = [math.pi * a * a / A_GB for a in (lo / w, hi * w)]
            say("24", f"E6 {name}, {tag}: phi {phi[0]:.2f}-{phi[1]:.2f} | " + " | ".join(
                f"W {W} sigma {Frc(lo / w, W) / A_GB:.0f}-{Frc(hi * w, W) / A_GB:.0f} MPa, G {W * phi[0]:.{d}f}-{W * phi[1]:.{d}f} J/m2" for W in (0.11, 0.56)))

    b = wb.log_radius_bins(["1", "1.04040000000001"], "10")
    say("25", f"radii 1 and 1.04040000000001 (just past 1.02^2): bins {b.n_bins}, used {float(b.a_used[0]):g}, largest error {float(b.rel_err_max):.6f} | all radii equal: bins {wb.log_radius_bins(['0.25'] * 3, '0.5').n_bins}")
    rows, recs = three_equal_faces()
    every, only = [next(r for r in rows if (r["orient_bin"], r["population"], r["rows"]) == ("all", "inner", x)) for x in ("all_faces", "bonded_faces")]
    say("26", f"three equal faces, one bonded (0.25 um, W 0.11): phi p10 all {float(every['phi_p10']):g} bonded only {float(only['phi_p10']):.3f} | sigma_face median all {float(every['sigma_face_p50_MPa']):g} bonded only {float(only['sigma_face_p50_MPa']):.1f} MPa")
    say("26", wb.sentences(rows, recs).split("\n")[0])
    P = lambda *s: dict(zip(wb.COMPONENTS, s))                 # noqa: E731
    ok = P("pass", "pass", "pass", "pass")
    say("27", "bed with W 0.11 broken, 0.28 and 0.56 not: W 0.11 " + " ".join(wb.wcheck_status([])) + " | W 0.28 and 0.56 " + " ".join(wb.wcheck_status([ok])) + " | comparison arm " + " ".join(wb.wcheck_status([], False)))
    a, b = [wb.face_record(*two_bond_face((0.2,), "0.322"), "S3", "0.11").phi for _ in range(2)]
    say("28", f"unbonded neighbour face left out of the list: phi p10 {wb.count_quantiles([0.0, a])[10].value:g} becomes {wb.count_quantiles([b])[10].value:.4f}; the cell it closed stays open by the share of that face")
    say("29", "normal (0.4, 0, 0.8) is not a unit vector: as written " + wb.orient_bin("0.8") + " | direction " + wb.orient_bin(wb.canon(0.8 / math.sqrt(0.4 ** 2 + 0.8 ** 2))))

    # v7.1: the counterexamples of the two reviews of v7
    say("30", "unbonded share in the sentence: " + " | ".join(f"{a} of {b} -> {wb._percent(F(a), F(b))}" for a, b in ((1, 5001), (1, 2112), (2111, 2112), (0, 2112), (2112, 2112), (1, 2))))
    fs = lambda b2: {b: (F(1), v if v is None else F(v), F(1), F(1)) for b, v in ((1, b2 and "0.80008"), (2, b2), (3, b2 and "0.7"))}                  # noqa: E731
    say("31", f"W check of F_s, inner maximum 0.80008, allowed difference {float(F('0.80008') / 200)}: " + " | ".join(
        f"boundary bond off by {d}: {wb.compare_pair(fs('0.9'), fs(str(Decimal('0.9') + Decimal(d))), [1])['Fs']}" for d in ("0.004000401", "0.0040004"))
        + f" | F_s of no bond of one run read: {wb.compare_pair(fs('0.9'), fs(None), [1])['Fs']}")
    cut = [F(x) for x in ("0.25", "0.11", "0.05")]
    say("32", f"three faces of 0.25, 0.11, 0.05 um2, each narrower than its bond: cut share with exact sums {float(sum(cut) / sum(cut))} | the same with doubles {math.fsum(map(float, cut)) / float(sum(cut))!r}")
    b = wb.log_radius_bins(("0.1", "0.104040000000001"), "0.5")
    say("33", f"requested 0.1 and 0.104040000000001 um: bins {b.n_bins}, used {b.a_used[1]}, used/requested of the larger {float(F('0.102') / F('0.104040000000001')):.15f}, 1/1.02 = {float(1 / F('1.02')):.15f}, relative error {float(b.rel_err_max) * 100:.2f} % (largest) and {float(1 - F('0.102') / F('0.104040000000001')) * 100:.2f} %")
    u = [wb.exact(wb.log_radius_bins(x, "0.5").a_used[m]) for x, m in ((("0.1", "0.10404"), 0), (("0.096117", "0.1"), 1))]
    say("34", f"requested 0.1 um in two beds: used {float(u[0])} and {float(u[1])}, apart by {float((u[0] - u[1]) / F('0.1')) * 100:.2f} % of the requested radius, {float((u[0] - u[1]) / u[1]) * 100:.2f} % of the smaller used one")
    late = ((5100, "2.5", "2.5"),) + records("hold_2p5")[1:]
    say("35", "S3 ends at 5000, the record of 5100 is in the band: " + " | ".join(f"{note}: hold ends at {end}, {' '.join(why) or 'settled'}" for note, (end, why) in (
        ("all records", wb.settle(late, "2.5")), ("5100 lost, start not looked at", wb.settle(late[1:], "2.5")), ("5100 lost", wb.settle(late[1:], "2.5", 5000)))))
    say("36", "T_b,min/200 of a bond network whose largest used radius is " + " | ".join(f"{a} um: {map_bpm_bond(a_um=a, W_Jm2=0.11).T_b_ns * 1000 / 200:.2f} ps" for a in (0.07, 0.25)))

    # v7.2: the counterexamples of the two reviews of v7.1
    say("37", f"record of step 57700, hold of 10000 steps: ends at {wb.settle([(57700 + 100 * k, '3.0', '3.0') for k in range(101)], '3.0')[0]} | added in 16 bits {(57700 + 10000) % 65536}")
    for u, v in (("0.9025", "0.902500000005415"), ("0.90253", "0.9025300000054152")):
        six = [(1, k, u, n) for k, n in ((2, ("1.0", "0.0", "0.0")), (4, ("0.0", "1.0", "0.0")), (5, ("0.0", "-1.0", "0.0")), (6, ("0.0", "0.0", "1.0")), (7, ("0.0", "0.0", "-1.0")))] + [(1, 3, v, ("-1.0", "0.0", "0.0"))]
        say("38", f"cell with five faces of {u} um2 and one of {v}: open part over area {float(abs(F(u) - F(v)) / (5 * F(u) + F(v))):.13g} in exact fractions, {abs(float(u) - float(v)) / math.fsum([float(u)] * 5 + [float(v)]):.13g} in doubles"
                  f" -> {'open' if 1 in wb.open_cells(dict.fromkeys(range(1, 8), False), six) else 'closed'}")
    x = wb.face_record(*two_bond_face(("0.25",), "0.19634954084936204", "0.28"), "S3", "0.28")
    say("39", f"bond of 0.25 um on a face of 0.19634954084936204 um2, W 0.28: phi {x.phi!r}, G_face written {wb.canon(x.G)}")
    return out


def three_equal_faces():
    """Two unbonded faces and one bonded face of the same area → (table rows, face records) of the 2.5 MPa cell."""
    f = lambda i, c: wb.Face(i, i, i + 1, "0.322", ("0.0", "0.0", "1.0"), ("0.0", "0.0", "0.0"), "inner", c)       # noqa: E731
    run = make_run()._replace(faces=(f(1, "pore_nbr"), f(2, "pore_nbr"), f(3, "bonded")), bonds=(wb.Bond(1, 3, "0.25", "0.25", wb.critical_force_nN("0.25", "0.11")),))
    return wb.table_rows(run, "hold_2p5", cell=dict(labels="출력 (예비)")), wb.face_records(run, "hold_2p5")


# ───────────────────────── tests ─────────────────────────

class Case(unittest.TestCase):
    def refuse(self, reason, fn, *a, **k):
        with self.assertRaises(wb.WeakBoundaryError) as cm:
            fn(*a, **k)
        self.assertEqual(cm.exception.reason, reason)
        return cm.exception.counts


class TestNumbers(Case):
    def test_the_text_is_the_number(self):
        self.assertEqual([wb.canon(x) for x in (0.1, 0.29, 0.9999999999999999, 3, 1e-9, "5.09988759078e-06")],
                         ["0.1", "0.29", "0.9999999999999999", "3.0", "1e-09", "5.09988759078e-06"])
        self.assertEqual(wb.exact(0.29), F(29, 100))           # the decimal, not the binary neighbour
        self.assertEqual(wb.exact("5.9e-02"), F(59, 1000))
        self.assertEqual(float(wb.exact(0.07123456789012345)), 0.07123456789012345)
        self.assertEqual((wb.canon(1e-300), wb.canon("1e-300"), wb.canon("9.5e300")), ("1e-300", "1e-300", "9.5e+300"))
        if np is not None:
            self.assertEqual((wb.canon(np.float64(0.1)), wb.canon(np.int64(7)), wb.canon(np.float32(0.5))), ("0.1", "7.0", "0.5"))

    def test_PA16_one_number_has_one_text(self):
        for same in (("0.05", "0.050", "5e-2", ".05", "+0.05", 0.05), ("1.0", "1", "1.", 1, "1e0"), ("0.0", "-0.0", "0", -0.0, "0e5", "0e-400"), ("5.09988759078e-06", "0.00000509988759078")):
            self.assertEqual({wb.canon(x) for x in same}, {same[0]})
        for t in ("1.000000000000000000000001", "0.12345678901234567890", "0.9999999999999999999"):     # a double cannot carry these digits
            self.refuse("not_canonical", wb.canon, t)
        self.refuse("not_canonical", wb.canon, 2 ** 53 + 1)
        run = campaign()["main", "100", "311", "0.28"]
        again = run._replace(bonds=tuple(b._replace(a_req_um=format(Decimal(b.a_req_um), "f") + "0", a_used_um=format(Decimal(b.a_used_um), "f") + "00") for b in run.bonds[::-1]))
        self.assertNotEqual(run.bonds[0].a_req_um, again.bonds[-1].a_req_um)
        self.assertEqual(wb.bond_list_sha256(run.bonds), wb.bond_list_sha256(again.bonds))
        self.assertEqual(wb.bond_list_sha256(run.bonds[:1]), sha("31,1,3,%s,%s" % (run.bonds[0].a_req_um, run.bonds[0].a_used_um)))
        others = [run.bonds[1:] + (run.bonds[0]._replace(**{k: v}),) for k, v in (("bond_id", 30), ("i", 2), ("j", 4), ("a_req_um", "0.0637"), ("a_used_um", "0.0637"), ("a_used_um", None))]
        self.assertEqual(len({wb.bond_list_sha256(x) for x in [run.bonds] + others}), 7)

    def test_refuses_text_that_python_versions_read_differently(self):
        for t in ("1_0", " 0.1", "0.1 ", "0.1\n", "\uff10.\uff11", "1/3", "", "-", ".", "0x1", "nan "):
            self.refuse("not_a_decimal_text", wb.exact, t)
        for x in (None, True, [1], F(1, 3)):
            self.refuse("not_a_number", wb.canon, x)
        for x in (float("nan"), float("inf"), "nan", "-nan", "inf", "-Infinity"):
            self.refuse("nonfinite", wb.exact, x)
        for t in ("1e999", "1e-999", "1e99999999999999999999999", 1e-305, "1e301", 1e301):
            self.refuse("out_of_range", wb.exact, t)


class TestAreaQuantile(Case):
    def test_C103_29_of_290_is_ten_percent(self):
        v, A = [0, 1], [0.29, 2.61]
        self.assertEqual(v6_q_area(v, A, 10), (1, False, True))                 # 28.999999999999996 < 29.0
        q = wb.area_quantiles(v, A)[10]
        self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)))

    def test_C103_fifteen_digit_copy_changes_the_answer(self):
        v, A = [0, 1], [0.9999999999999999, 1.0]
        self.assertEqual(wb.area_quantiles(v, A)[50].value, 1.0)
        self.assertEqual(wb.area_quantiles(v, ["%.15g" % a for a in A])[50].value, 0.0)     # what a 15-digit file would give
        self.assertEqual(wb.area_quantiles(v, [wb.canon(a) for a in A])[50].value, 1.0)     # our file

    def test_C103_A102_flag_belongs_to_the_merged_value(self):
        v, A = [0.0, 0.0, 0.3, 0.5, 0.6], [0.06, 0.06, 0.30, 0.30, 0.30]        # the v6 map's own example
        self.assertEqual(v6_q_area(v, A, 10), (0.0, False, False))
        q = wb.area_quantiles(v, A)
        self.assertEqual([(q[k].value, q[k].flags) for k in (10, 50, 90)],
                         [(0.0, ("qa_eq_min",)), (0.5, ()), (0.6, ("qa_eq_max",))])

    def test_A102_exact_shares_at_k10_k50_k90(self):
        for k, v, A in ((10, [0.0, 0.0, 0.5], [0.011, 0.011, 0.198]),
                        (50, [0.0, 0.0, 0.0, 0.5], [0.009, 0.009, 0.009, 0.027]),
                        (90, [0.0] * 9 + [0.5], [0.1] * 10)):
            q = wb.area_quantiles(v, A, (k,))[k]
            self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)), k)
        self.assertEqual(v6_q_area([0.0, 0.0, 0.5], [0.011, 0.011, 0.198], 10)[0], 0.5)     # wrong on every version

    def test_A102_face_order_does_not_matter(self):
        self.assertNotEqual(v6_q_area([0.0, 0.0, 0.5], [0.05, 0.15, 0.80], 10), v6_q_area([0.0, 0.0, 0.5], [0.15, 0.05, 0.80], 10))
        self.assertEqual(wb.area_quantiles([0.0, 0.0, 0.5], [0.05, 0.15, 0.80]), wb.area_quantiles([0.0, 0.0, 0.5], [0.15, 0.05, 0.80]))
        rng = random.Random(4)
        v = [rng.choice((0.0, 0.0, 0.1, 0.25, 0.3)) for _ in range(40)]
        A = [rng.choice((0.1, 0.2, 0.3, 0.011, 0.198)) for _ in range(40)]
        want = wb.area_quantiles(v, A), wb.count_quantiles(v)
        for _ in range(20):
            p = list(range(40)); rng.shuffle(p)                # noqa: E702
            self.assertEqual((wb.area_quantiles([v[i] for i in p], [A[i] for i in p]), wb.count_quantiles([v[i] for i in p])), want)

    def test_empty_zero_area_and_single_value(self):
        self.assertEqual({q[:3] + (q.reason,) for q in wb.area_quantiles([], []).values()}, {(None, None, (), "no_face")})
        self.assertEqual({q[:3] + (q.reason,) for q in wb.area_quantiles([0, 1], [0, 0]).values()}, {(None, None, (), "zero_area")})
        self.assertEqual({(q.value, q.flags) for q in wb.area_quantiles([0.3, "0.30"], [1, 2]).values()},
                         {(0.3, ("qa_eq_min", "qa_eq_max"))})                   # one merged value = first and last group
        q = wb.area_quantiles([-1, 0, 1], [0, 1, 9], (10,))[10]                 # a face without area is not the minimum
        self.assertEqual((q.value, q.flags), (0.0, ("qa_eq_min",)))

    def test_refuses_bad_input(self):
        self.refuse("area_negative", wb.area_quantiles, [0], [-1])
        self.refuse("length_mismatch", wb.area_quantiles, [0, 1], [1])
        self.refuse("not_a_decimal_text", wb.area_quantiles, ["1_0"], [1])
        self.refuse("nonfinite", wb.area_quantiles, [float("nan")], [1])
        self.refuse("nonfinite", wb.area_quantiles, [float("nan"), 1.0], [1, 99], (90,))          # also where the chosen value is a good one
        self.refuse("nonfinite", wb.count_quantiles, [float("nan"), 1.0, 1.0], (90,))
        for ks in ((0,), (100,), (50.0,), (True,), ()):
            self.refuse("bad_quantile", wb.area_quantiles, [0], [1], ks)
            self.refuse("bad_quantile", wb.count_quantiles, [0], ks)

    def test_against_the_definition_by_enumeration(self):
        """Every small case: p_k = smallest x with 100 * area(values <= x) >= k * total (written out directly)."""
        for v in itertools.product((0, 1, 2), repeat=3):
            for A in itertools.product((1, 2, 7), repeat=3):
                q = wb.area_quantiles(v, [F(a, 10) for a in A], (10, 33, 50, 90))
                for k in q:
                    want = min(x for x in v if 100 * sum(a for y, a in zip(v, A) if y <= x) >= k * sum(A))
                    self.assertEqual(q[k].exact, want)
                    self.assertEqual(q[k].flags, (("qa_eq_min",) if want == min(v) else ()) + (("qa_eq_max",) if want == max(v) else ()))

    def test_count_rule_is_v6_unchanged(self):
        rng = random.Random(1)
        for n in list(range(1, 45)) + [100, 101]:
            v = [rng.choice((0.0, 0.1, 0.2, 0.7)) for _ in range(n)]
            q = wb.count_quantiles(v, (1, 10, 50, 90, 99))
            for k in q:
                x, lo, hi = v6_q_count(v, k)
                self.assertEqual((q[k].value, q[k].exact, q[k].flags), (x, F(str(x)), (("q_eq_min",) if lo else ()) + (("q_eq_max",) if hi else ())))
        self.assertEqual(wb.count_quantiles([])[50], wb.Quantile(None, None, (), "no_face"))        # no flag at n = 0

    def test_count_and_area_differ_on_purpose(self):
        v, A = [0.0] * 30 + [0.4] * 70, [0.09 / 30] * 30 + [0.91 / 70] * 70     # 30 % of faces, 9 % of area
        self.assertEqual((wb.count_quantiles(v)[10].value, wb.area_quantiles(v, A)[10].value), (0.0, 0.4))


class TestRadius(Case):
    @unittest.skipIf(np is None or sys.version_info < (3, 10), "the runner itself needs numpy and Python 3.10+ (Path.write_text newline)")
    def test_linear80_is_the_runner_rule(self):
        import req03_trackb_pellet_runner as runner
        rng = random.Random(7)
        for lo, hi in ((0.005, 0.35), (0.05, 0.25), (0.0001, 0.52), (0.25, 0.25)):
            a = [lo, hi] + [rng.uniform(lo, hi) for _ in range(300)]
            geom = {"positions": [[0.0, 0.0, 0.0]] * 2, "pairs": [(1, 2, 0.9, x, 0.0) for x in a], "box_final_um": 12.0, "lz_bed_um": 9.0}
            with tempfile.TemporaryDirectory() as td:
                meta = runner._write_pellet_data_and_coeffs(
                    Path(td), geom, ["w"] * len(a), [0.11] * len(a), E_GPa=22.06, nu=0.356, r_s=1.0,
                    law_form="linear_brittle_energy_equivalent", Kn_law="flat_punch", zeta_damp=0.08)[2]
            b = wb.linear80_radius_bins(a)
            ours = [map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(u), W_Jm2=0.11) for u in b.a_used]
            self.assertEqual([(p.k_r_micro, p.f_rc_micro) for p in ours], [(r[8], r[5]) for r in meta["bond_records"]])
            self.assertEqual(b.n_types, meta["n_btypes"])

    def test_linear80_source_lines_are_still_there(self):
        src = (_THIS_DIR / "req03_trackb_pellet_runner.py").read_text(encoding="utf-8")
        for line in ("n_a_bins: int = 80,", "a_lo = max(1e-3, float(np.min(a_arr)))", "a_hi = min(0.495, float(np.max(a_arr)))",
                     "edges = np.linspace(a_lo, a_hi + 1e-9, n_a_bins + 1)", "centers = 0.5 * (edges[:-1] + edges[1:])",
                     'bidx = int(np.clip(np.searchsorted(edges, a_val, side="right") - 1, 0, n_a_bins - 1))'):
            self.assertIn(line, src)

    def test_Q3_weakest_bond_two_rules_side_by_side(self):
        for (lo, hi), phi, F_, n_log in (((0.005, 0.35), 2.05, 1.71, 108), ((0.01, 0.35), 1.47, 1.34, 90), ((0.05, 0.25), 1.05, 1.04, 41)):
            c = wb.compare_radius_rules([hi, lo], "0.5")
            self.assertEqual((round(c["linear80"]["weakest_phi_ratio"], 2), round(c["linear80"]["weakest_F_ratio"], 2)), (phi, F_))
            self.assertEqual((c["log"]["n_bins"], c["log"]["n_moved"], c["log"]["n_types"], c["linear80"]["n_types"]), (n_log, 0, 2, 2))
            self.assertEqual({c[r]["weakest_a_req"] for r in c}, {wb.canon(lo)})
            self.assertEqual(c["log"]["weakest_a_used"], wb.log_radius_bins([hi, lo], "0.5").a_used[1])
            self.assertLessEqual(c["log"]["weakest_phi_ratio"], 1.02 ** 2)
            self.assertLessEqual(c["log"]["weakest_F_ratio"], 1.02 ** 1.5)

    def test_A104_clamp_moves_weak_bonds_only_in_the_old_rule(self):
        c = wb.compare_radius_rules([1e-4, 0.35], "0.5")
        self.assertEqual((round(c["linear80"]["weakest_phi_ratio"], 1), c["linear80"]["n_moved"]), (1012.0, 1))
        self.assertEqual(c["log"]["n_moved"], 0)
        self.assertLessEqual(c["log"]["rel_err_max"], 0.02)
        self.assertEqual(wb.linear80_radius_bins([1e-4, 0.2, 0.498]).moved, (0, 2))
        self.refuse("linear80_degenerate", wb.linear80_radius_bins, [1e-4, 2e-4])

    def test_C107_ratio_uses_the_radius_that_was_calculated_with(self):
        def ratios(rule):
            main = rule(["0.05", "0.25"], "0.5").a_used[0]
            return float((F("0.25") / wb.exact(main)) ** 2), float(F("0.25") / wb.exact(main)) ** 1.5
        want = ratios(lambda a, R: wb.RadiusBins("none", 0, 0, tuple(a), tuple(a), F(0), ()))
        self.assertEqual([round(x, 4) for x in want], [25.0, 11.1803])
        self.assertEqual([round(x, 4) for x in ratios(lambda a, R: wb.linear80_radius_bins(a))], [23.7954, 10.7738])
        got = ratios(wb.log_radius_bins)
        self.assertTrue(25.0 / 1.02 ** 2 <= got[0] <= 25.0 * 1.02 ** 2, got)
        self.assertEqual(set(wb.log_radius_bins(["0.25"] * 5, "0.5").a_used), {"0.25"})           # comparison arm = exactly 0.25
        self.assertEqual(wb.log_radius_bins([0.07123456789012345] * 2, "0.5").a_used, ("0.07123456789012345",) * 2)

    def test_log_rule_bound_holds_for_every_bond(self):
        rng = random.Random(11)
        for lo, hi, eps in ((0.005, 0.35, "0.02"), (1e-4, 0.499, "0.02"), (0.2, 0.2001, "0.02"), (0.03, 0.3, "0.01"), (0.1, 0.1 * 1.02 ** 2, "0.02")):
            a = [lo, hi] + [math.exp(rng.uniform(math.log(lo), math.log(hi))) for _ in range(500)]
            b = wb.log_radius_bins(a, 0.6, eps)
            for r, u in zip(b.a_req, b.a_used):
                self.assertLessEqual(abs(wb.exact(u) - wb.exact(r)), F(eps) * wb.exact(r))
            self.assertEqual(b.rel_err_max, max(abs(wb.exact(u) / wb.exact(r) - 1) for r, u in zip(b.a_req, b.a_used)))
            self.assertEqual((b.moved, b.a_req, b.rule), ((), tuple(repr(x) for x in a), "log"))
            self.assertEqual(b.n_types, len(set(b.a_used)))
            need = math.log(hi / lo) / (2 * math.log(1 + float(eps)))
            self.assertIn(b.n_bins, (max(1, math.ceil(need - 1e-9)), max(1, math.ceil(need - 1e-9)) + 1))

    def test_log_rule_is_the_smallest_number_of_bins(self):
        self.assertEqual([wb.log_radius_bins([0.005, 0.35], "0.5", e).n_bins for e in ("0.02", "0.01")], [108, 214])
        self.assertEqual(math.ceil((0.35 - 0.005) / (2 * 0.02 * 0.005)), 1725)                    # equal steps for the same 2 %

    def test_PA12_edges_of_the_rule(self):
        """All radii equal: one bin, the value itself.  Exactly 2 % is allowed.  A radius exactly on an edge goes to the upper bin."""
        for a, n, used in ((("0.25", "0.250", 0.25), 1, ("0.25",) * 3), (("1", "1.0404"), 1, ("1.02", "1.02")), (("1", "1.04040000000001"), 1, ("1.02", "1.02")),
                           (("1", "1.0201", "1.04060401"), 2, ("1.01", "1.030301", "1.030301"))):         # 1.01^0, ^2, ^4: centres 1.01 and 1.01^3, edge 1.01^2
            b = wb.log_radius_bins(a, "10")
            self.assertEqual((b.n_bins, b.n_types, b.a_used, Text.bins(a)), (n, n, used, used))
        self.assertEqual(wb.log_radius_bins(("1", "1.0404"), "10").rel_err_max, F(1, 50))
        self.assertEqual(wb.log_radius_bins(("1", "1.0405"), "10").n_bins, 2)                      # just past 2 %: one bin more

    def test_log_rule_same_digits_everywhere(self):
        """Literal digits: ln and exp come from `decimal`, so machine and Python version do not matter."""
        a = [0.05, 0.0621, 0.07, 0.11, 0.2, 0.25]
        want = ("0.0509910586642", "0.06204892664", "0.0698036962253", "0.111803398875", "0.201453928003", "0.245141017415")
        b = wb.log_radius_bins(a, "0.5")
        self.assertEqual((b.n_bins, b.a_used), (41, want))
        for x, u in zip(a, b.a_used):                          # the same centres from the plain formula
            k = min(range(41), key=lambda k: abs(math.log(0.05 * 5.0 ** ((2 * k + 1) / 82.0) / x)))
            self.assertAlmostEqual(float(u) / (0.05 * 5.0 ** ((2 * k + 1) / 82.0)), 1.0, places=11)
        self.assertEqual(wb.log_radius_bins(a[::-1], "0.5").a_used, want[::-1])                   # bond order does not matter
        self.assertEqual(wb.log_radius_bins([repr(x) for x in a], "0.5").a_used, want)            # text or float
        self.assertEqual(wb.log_radius_bins(["0.000005", "0.35"], "0.5").a_used[0], "5.09988759078e-06")                 # canonical text, not 0.0000050…

    def test_A104_bad_radius_is_refused_by_name(self):
        ok = 0.1
        for bad, why in ((None, "ac_missing"), (float("nan"), "ac_nonfinite"), ("nan", "ac_nonfinite"), (float("inf"), "ac_nonfinite"), (0.0, "ac_nonpositive"),
                         (-0.1, "ac_nonpositive"), (0.5, "ac_ge_R"), (0.52, "ac_ge_R"), ("x", "ac_not_a_number")):
            self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, [ok, bad, ok], "0.5"), {why: 1})
        self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, [0.1, 0.52], ["0.6", "0.51"]), {"ac_ge_R": 1})   # its own pair: min(R_i, R_j)
        self.assertEqual(wb.log_radius_bins([0.1, 0.52], ["0.6", "0.6"]).a_req, ("0.1", "0.52"))  # grown radius is allowed
        self.refuse("ac_no_bond", wb.log_radius_bins, [], "0.5")
        self.refuse("length_mismatch", wb.log_radius_bins, [0.1, 0.2], ["0.5"])
        for eps in (0, 1, -0.02):
            self.refuse("bad_rel_err", wb.log_radius_bins, [0.1, 0.2], "0.5", eps)
        with self.assertRaises(ValueError):                                                       # the mapping itself refuses too
            map_bpm_bond(a_um=0.5, R_um=0.5)

    def test_PA03_every_bad_radius_is_counted_in_any_order(self):
        bad = [float("nan"), 0.0, 0.6, None, -1.0, "x", 0.1]
        want = {"ac_nonfinite": 1, "ac_nonpositive": 2, "ac_ge_R": 1, "ac_missing": 1, "ac_not_a_number": 1}
        for a in (bad, bad[::-1], bad[3:] + bad[:3]):
            self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, a, "0.5"), want)
        # below its own R as requested, but the bin value 0.50492 is not: refused as well, under its own name
        self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, [0.4999, 0.51], ["0.5", "0.6"]), {"a_used_ge_R": 1})
        self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, [0.4999, 0.4999, 0.51], ["0.5", "0.5", "0.6"]), {"a_used_ge_R": 2})
        self.assertEqual(self.refuse("ac_source_invalid", wb.log_radius_bins, ("1", "1.0404"), ["1.02", "2"]), {"a_used_ge_R": 1})       # exactly R is not below R
        self.assertEqual(wb.log_radius_bins(("1", "1.0404"), ["1.0200001", "2"]).n_bins, 1)

    def test_A104_grown_radius_changes_nothing_when_mass_is_kept(self):
        base = map_bpm_bond(a_um=0.2, W_Jm2=0.11, R_um=0.5, rho_g_cm3=1.64)
        for R in (0.53, 0.61):                                 # R = min(R_i, R_j) after compaction, density 1.64 (R0/R)^3
            p = map_bpm_bond(a_um=0.2, W_Jm2=0.11, R_um=R, rho_g_cm3=1.64 * (0.5 / R) ** 3)
            self.assertEqual((p.k_r_micro, p.f_rc_micro), (base.k_r_micro, base.f_rc_micro))
            self.assertAlmostEqual(p.T_b_ns / base.T_b_ns, 1.0, places=12)


class TestFaces(Case):
    def test_C107_phi_and_strength_use_the_same_radius_as_the_coefficients(self):
        r = wb.face_records(make_run(), "S3")[1]
        (b,), A = r.bonds, 1.0
        self.assertNotEqual(wb.exact(b.a_req_um), wb.exact(b.a_used_um))
        self.assertEqual(r.phi, math.pi * float(wb.exact(b.a_used_um) ** 2) / A)
        p = map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(b.a_used_um), W_Jm2=0.11)
        self.assertAlmostEqual(r.sigma / (p.T_n_max_MPa * p.A_b_um2 / A), 1.0, places=11)        # one bond: T_n,max * phi

    def test_the_order_of_the_bonds_does_not_matter(self):
        f, b = two_bond_face((0.2, 0.1, 0.15), "0.322", broken=("", "", "hold_3p0"))
        for s in wb.STATES:
            self.assertEqual(wb.face_record(f, b[::-1], s, "0.11"), wb.face_record(f, b, s, "0.11"))
        self.assertEqual([x.bond_id for x in wb.face_record(f, b[::-1], "hold_3p0", "0.11").bonds], [1, 2])

    def test_orientation_edges_are_the_written_numbers(self):
        self.assertEqual([wb.orient_bin(z) for z in ("0.4999999", "0.5", "0.8659999", "0.866", "-0.866", "-1", "0", "-0.4999999", "-0.5")],
                         ["nz_lt_0.5", "nz_0.5_0.866", "nz_0.5_0.866", "nz_ge_0.866", "nz_ge_0.866", "nz_ge_0.866", "nz_lt_0.5", "nz_lt_0.5", "nz_0.5_0.866"])

    def test_C101_radii_1_7_and_5_5_are_different_faces(self):
        rec = {}
        for pair in ((1, 7), (5, 5)):
            f = wb.Face(1, 1, 2, "1", ("0", "0", "1"), ("0", "0", "0"), "inner", "bonded")
            all4 = [wb.Bond(k + 1, 1, str(a), str(a), wb.canon(1000.0 * a * math.sqrt(a)), "" if k in ((0, 1) if pair == (1, 7) else (2, 3)) else "hold_2p5")
                    for k, a in enumerate((1, 7, 5, 5))]
            rec[pair] = wb.face_record(f, all4, "hold_2p5", "0.11")
        a, b = rec[(1, 7)], rec[(5, 5)]
        self.assertEqual((a.key, len(a.bonds), a.n_bond_S3), (b.key, len(b.bonds), b.n_bond_S3))  # same phi, alive, broken
        self.assertEqual((round(a.sigma, 4), round(b.sigma, 4)), (19.5203, 22.3607))
        self.assertEqual([[x.bond_id for x in r.bonds] for r in (a, b)], [[1, 2], [3, 4]])

    def test_A103_same_phi_different_strength(self):
        a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
        r = [wb.face_record(*two_bond_face(p, "0.322"), "S3", "0.11") for p in ((0.10, 0.25), (a_eq, a_eq))]
        self.assertEqual([round(x.phi, 6) for x in r], [0.707346, 0.707346])
        self.assertEqual([round(x.sigma, 2) for x in r], [64.27, 68.18])
        self.assertEqual(r[0].G, 0.11 * r[0].phi)

    def test_C101_only_the_last_bond_makes_a_face_unbonded(self):
        f, two = two_bond_face((0.10, 0.25), "0.322", broken=("hold_2p5", "hold_3p0"))
        got = [wb.face_record(f, two, s, "0.11") for s in wb.STATES]
        self.assertEqual([(r.face_class, len(r.bonds), r.n_bond_S3) for r in got], [("bonded", 2, 2), ("bonded", 1, 2), ("broken", 0, 2)])
        self.assertEqual((got[2].phi, got[2].sigma, got[2].G), (0.0, 0.0, 0.0))
        self.assertTrue(got[0].phi > got[1].phi > 0.0)

    def test_A201_phi_above_one_is_not_cut(self):
        for A_GB, phi, sigma in (("0.10", 1.963, 165.2), ("0.059", 3.328, 279.9)):
            f, b = two_bond_face((0.25,), A_GB)
            r = wb.face_record(f, b, "S3", "0.11")
            self.assertEqual((round(r.phi, 3), round(r.sigma, 1), round(r.G / 0.11, 3)), (phi, sigma, phi))

    def test_refuses_records_that_do_not_fit(self):
        f, b = two_bond_face((0.10, 0.25), "0.322")
        self.refuse("s3_class_mismatch", wb.face_record, f._replace(s3_class="pore_nbr"), b, "S3", "0.11")
        self.refuse("s3_class_mismatch", wb.face_record, f._replace(s3_class="broken"), [], "S3", "0.11")
        self.refuse("s3_class_mismatch", wb.face_record, f, [], "S3", "0.11")
        self.refuse("bond_face_mismatch", wb.face_record, f, [b[0], b[0]], "S3", "0.11")
        self.refuse("bond_face_mismatch", wb.face_record, f, [b[0], b[1]._replace(face_id=2)], "S3", "0.11")
        self.refuse("area_nonpositive", wb.face_record, f._replace(A_GB_um2="0"), b, "S3", "0.11")
        self.refuse("bad_population", wb.face_record, f._replace(population="Inner"), b, "S3", "0.11")
        self.refuse("bad_state", wb.face_record, f, [b[0]._replace(broken_in="S5")], "S3", "0.11")
        self.refuse("bad_state", wb.face_record, f, b, "hold_2.5", "0.11")
        run = make_run()
        self.refuse("bond_face_mismatch", wb.face_records, run._replace(faces=run.faces[1:] + run.faces[1:2]), "S3")
        self.refuse("bond_face_mismatch", wb.face_records, run._replace(faces=run.faces[:-1]), "S3")
        self.refuse("bond_face_mismatch", wb.face_records, run._replace(bonds=run.bonds[:-1] + (run.bonds[-1]._replace(bond_id=1),)), "S3")     # one id on two faces

    def test_PA07_a_closed_cell_has_no_missing_face(self):
        faces = bed_faces(1, 2)
        cells = {p: p > 4 for p in range(1, 9)}
        text = [(i, j, wb.canon(A), tuple(map(wb.canon, n))) for i, j, A, n in faces]
        self.assertEqual(wb.open_cells(cells, text), [])
        for k, (i, j, _A, n) in enumerate(faces):              # any face that is left out opens the cells on both of its sides
            want = [p for p in (i, j) if p <= 4 or max(abs(n[0]), abs(n[1])) > 1e-9]
            self.assertEqual((wb.open_cells(cells, text[:k] + text[k + 1:]), len(want) > 0), (want, True))
        self.assertEqual(wb.open_cells({**cells, 9: False}, text), [9])                     # a cell without any face
        up = [(1, 2, "1.0", ("0.0", "0.0", "1.0"))]                                               # the wall face of a cell at a plate is not in the list: z is not looked at
        self.assertEqual((wb.open_cells({1: True, 2: True}, up), wb.open_cells({1: False, 2: True}, up)), ([], [1]))
        for n in (("1.0", "0.0", "0.0"), ("0.0", "1.0", "0.0")):                                       # at a plate x and y both have to close
            self.assertEqual(wb.open_cells({1: True, 2: True}, [(1, 2, "1.0", n)]), [1, 2])
        tiny = [(1, 2, "1.0", ("1.0", "0.0", "0.0")), (1, 2, "1.0", ("-1.0", "0.0", "0.0")), (1, 2, "3e-12", ("0.0", "1.0", "0.0"))]
        self.assertEqual((wb.open_cells({1: False, 2: False}, tiny), wb.open_cells({1: False, 2: False}, tiny[:2] + [(1, 2, "1e-12", ("0.0", "1.0", "0.0"))])), ([1, 2], []))


class TestTable(Case):
    def row(self, recs, bin_="all", pop="inner", rows="all_faces"):
        return wb.distribution_row(recs, bin_, pop, rows)

    @staticmethod
    def codex_203():
        """One orientation: areas 1 and 1 (never bonded; last bond broken).  Another: area 2, alive."""
        mk = lambda i, A, nz, cls: wb.Face(i, i, i + 1, A, normal(nz), ("0", "0", "0"), "inner", cls)      # noqa: E731
        bond = lambda i, br: wb.Bond(i, i, "0.1", "0.1", wb.critical_force_nN("0.1", "0.11"), br)          # noqa: E731
        run = make_run()
        return run._replace(faces=(mk(1, "1", "0.9", "pore_nbr"), mk(2, "1", "0.9", "bonded"), mk(3, "2", "0.1", "bonded")),
                            bonds=(bond(2, "hold_2p5"), bond(3, "")))

    def test_C203_A103_unbonded_share_is_of_the_row_it_stands_in(self):
        recs = wb.face_records(self.codex_203(), "hold_2p5")
        top, whole = self.row(recs, "nz_ge_0.866"), self.row(recs)
        self.assertEqual((top["ub_broken_area_frac"], top["ub_broken_count_frac"]), ("0.5", "0.5"))
        self.assertEqual((whole["ub_broken_area_frac"], whole["A_face_um2"], top["A_face_um2"]), ("0.25", "4.0", "2.0"))
        # 'share of the whole' follows from the two areas on the rows: 0.5 * 2 / 4
        self.assertEqual(0.5 * float(top["A_face_um2"]) / float(whole["A_face_um2"]), 0.25)

    def test_C203_zero_stays_zero_where_no_bond_is_left(self):
        recs = wb.face_records(self.codex_203(), "hold_2p5")
        every, only = self.row(recs, "nz_ge_0.866"), self.row(recs, "nz_ge_0.866", rows="bonded_faces")
        self.assertEqual([every[c] for c in ("phi_p10", "phi_p90", "phi_aw_p50", "sigma_face_p50_MPa", "G_face_aw_p90_Jm2", "phi_area_total")], ["0.0"] * 6)
        self.assertEqual((every["n_face"], every["n_face_bonded"], every["dist_na_reason"]), ("2", "0", ""))
        self.assertIn("phi_aw_p10=qa_eq_min", every["qa_flags"])
        self.assertEqual({only[c] for c in ("phi_p10", "phi_aw_p50", "phi_area_total", "sigma_face_p50_MPa", "ub_broken_area_frac")}, {"N/A"})
        self.assertEqual((only["n_face"], only["dist_na_reason"], only["q_flags"]), ("0", "no_bonded_face_in_bin;bonded_only_row", ""))

    def test_A103_bonded_row_has_its_own_area(self):
        for share, ratio in (("9", 1.0989), ("50", 2.0)):      # percent of area without a bond
            A = (share, str(100 - int(share)))
            run = self.codex_203()
            run = run._replace(faces=(run.faces[0]._replace(A_GB_um2=A[0]), run.faces[1]._replace(A_GB_um2=A[1])), bonds=(run.bonds[0]._replace(broken_in=""),))
            recs = wb.face_records(run, "hold_2p5")
            every, only = self.row(recs), self.row(recs, rows="bonded_faces")
            self.assertAlmostEqual(float(only["phi_area_total"]) / float(every["phi_area_total"]), ratio, places=4)
            self.assertEqual((only["ub_pore_nbr_area_frac"], only["dist_na_reason"], every["ub_pore_nbr_area_frac"]), ("N/A", "bonded_only_row", str(int(share) / 100)))

    def test_A201_cut_at_one_is_a_side_column(self):
        run = self.codex_203()
        f, b = two_bond_face((0.25,), "0.10")
        recs = wb.face_records(run._replace(faces=(f, run.faces[0]._replace(face_id=2, A_GB_um2="0.10")), bonds=tuple(b)), "hold_2p5")
        r = self.row(recs)
        self.assertEqual((round(float(r["phi_p90"]), 3), r["n_face_phi_gt1"]), (1.963, "1"))
        self.assertEqual((round(float(r["phi_area_total"]), 4), r["phi_area_total_cap1"]), (0.9817, "0.5"))

    def test_G_is_W_times_phi_and_two_bond_faces_are_counted(self):
        r = wb.distribution_row(wb.face_records(make_run(W="0.28"), "hold_2p5"), "all", "inner", "bonded_faces")
        for tag in ("p10", "p50", "p90", "aw_p10", "aw_p50", "aw_p90"):
            self.assertAlmostEqual(float(r[f"G_face_{tag}_Jm2"]) / float(r[f"phi_{tag}"]), 0.28, places=12)
        self.assertEqual((r["n_face"], r["n_face_multi_bond"]), ("2", "1"))

    def test_boundary_and_empty_rows(self):
        recs = wb.face_records(make_run(), "hold_2p5")
        b = self.row(recs, pop="boundary")
        self.assertEqual((b["n_face"], b["ub_pore_nbr_count_frac"], b["dist_na_reason"]), ("1", "N/A", "boundary_row"))
        e = self.row(recs, "nz_ge_0.866", pop="boundary")
        self.assertEqual((e["n_face"], e["phi_p50"], e["dist_na_reason"]), ("0", "N/A", "no_face_in_bin;boundary_row"))
        for bad in (("up", "inner", "all_faces"), ("all", "outer", "all_faces"), ("all", "inner", "faces")):
            self.refuse("bad_row_key", wb.distribution_row, recs, *bad)

    def test_A301_S3_rows_have_fixed_cells(self):
        rows = wb.table_rows(make_run(), "S3")
        self.assertEqual(len(rows), 16)
        for r in rows:
            self.assertEqual({r[c] for c in ("P_op_MPa", "s4_settled", "s4_wcheck", "n_break_S4_interval", "n_entry_alive", "face_list_ref", "n_bed_GO", "labels")}, {"N/A"})
            self.assertEqual((r["n_break_cum_since_S3"], r["handover"], r["area_basis"]), ("0", "report_only", "GB_face_S3_Laguerre"))

    def test_C106_counts_belong_to_the_row(self):
        rows = {(r["orient_bin"], r["population"]): r for r in wb.table_rows(make_run(), "hold_3p0") if r["rows"] == "all_faces"}
        got = {k: tuple(rows[k][c] for c in wb.BREAK_COLUMNS) for k in (("all", "inner"), ("nz_ge_0.866", "inner"), ("nz_lt_0.5", "inner"), ("all", "boundary"))}
        self.assertEqual(got, {("all", "inner"): ("1", "3", "2", "4"), ("nz_ge_0.866", "inner"): ("0", "0", "1", "1"),
                               ("nz_lt_0.5", "inner"): ("1", "2", "1", "2"), ("all", "boundary"): ("0", "1", "0", "1")})


class TestSmallRules(Case):
    def test_PA01_settling_is_counted_from_the_records(self):
        good = records("hold_2p5")
        self.assertEqual((len(good), good[3][0], wb.settle(good, "2.5")), (104, 5400, (15400, [])))
        self.assertEqual(wb.settle(records("hold_3p0"), "3.0"), (25700, []))
        P = lambda k, p=None, v=None: good[:3 + k] + ((good[3 + k][0], p or good[3 + k][1], v or good[3 + k][2]),) + good[4 + k:]        # noqa: E731
        lacks = "(ㄱ)"
        for name, rows in (("a record is missing", good[:43] + good[44:]), ("stopped early", good[:-1]), ("held longer", good + ((15500, "2.5", "2.5"),)),
                           ("nan", P(40, p="nan")), ("nan in p_vir", P(40, v="nan")), ("zero", P(40, p="0.0")), ("negative p_vir", P(40, v="-0.1")), ("p_vir zero", P(40, v="0.0")),
                           ("steps 50 apart", tuple((5100 + 50 * m, p, v) for m, (_s, p, v) in enumerate(good))), ("nan before the hold", (good[0], (5200, "nan", "2.0")) + good[2:]),
                           ("the first record of all is nan", ((5100, "nan", "2.0"),) + good[1:])):
            self.assertEqual(wb.settle(rows, "2.5")[1], [lacks], name)
        self.assertEqual(wb.settle([], "2.5"), (None, ["no_band_entry"]))
        self.assertEqual(wb.settle(good, "3.0"), (None, ["no_band_entry"]))
        flat = lambda f, g=lambda k: 2.5: tuple((100 * k, wb.canon(f(k)), wb.canon(g(k))) for k in range(101))   # noqa: E731
        self.assertEqual(wb.settle(flat(lambda k: 2.5), "2.5"), (10000, []))
        self.assertEqual(wb.settle(flat(lambda k: 2.5 if k in (0, 100) else 2.53), "2.5")[1], ["(ㄴ)"])
        self.assertEqual(wb.settle(flat(lambda k: 2.5 if k in (0, 100) else 2.47), "2.5")[1], ["(ㄴ)"])
        self.assertEqual(wb.settle(flat(lambda k: 2.5 if k in (0, 100) else 2.5255), "2.5")[1], [])          # the mean is taken over all 101: without its first or last record it would leave the band
        self.assertEqual(wb.settle(flat(lambda k: 2.5 * (1 + 0.0012 * (k - 50) / 50)), "2.5")[1], ["(ㄷ) P_plate"])
        self.assertEqual(wb.settle(flat(lambda k: 2.5, lambda k: 2.4 * (1 - 0.0012 * (k - 50) / 50)), "2.5")[1], ["(ㄷ) p_vir"])
        self.assertEqual(wb.settle(flat(lambda k: 2.526 if k == 100 else 2.5), "2.5")[1], ["(ㄹ)"])
        self.assertEqual(wb.settle(flat(lambda k: 2.474 if k == 100 else 2.5), "2.5")[1], ["(ㄹ)"])
        self.assertEqual(wb.settle(flat(lambda k: 2.52 if k < 50 else 2.54, lambda k: 2.3 if k < 50 else 2.5), "2.5")[1], ["(ㄴ)", "(ㄷ) P_plate", "(ㄷ) p_vir", "(ㄹ)"])
        for edge in (2.475, 2.525):                            # both ends of the band belong to it
            self.assertEqual(wb.settle(flat(lambda k: edge), "2.5"), (10000, []))
        # halves 0-50 and 50-100 share the middle record; a difference of exactly 1/1000 is not settled
        step = lambda b: flat(lambda k: 2.49848775 if k <= 50 else b)                             # noqa: E731
        self.assertEqual([wb.settle(step(b), "2.5")[1] for b in (2.501037495, 2.501037494)], [["(ㄷ) P_plate"], []])
        for first, middle, low, high in ((2.51, 2.49844, 2.49844, 2.501), (2.4985, 2.5085, 2.4985, 2.500948)):      # settled only because record 0 counts in the first half · and record 50 in both
            line = [first] + [low] * 49 + [middle] + [high] * 50
            for values in (line, [5.0 - x for x in line], line[::-1]):
                self.assertEqual(wb.settle(flat(lambda k: values[k]), "2.5")[1], [], values[:2])
        self.assertEqual([wb.settle(flat(lambda k: 0.5 if k == 40 and col == 1 else 2.5, lambda k: 0.5 if k == 40 and col == 2 else 2.5), "2.5")[1] for col in (1, 2)], [["(ㄷ) P_plate"], ["(ㄷ) p_vir"]])       # small is not missing

    def test_PA05_the_test_of_the_source_that_was_used(self):
        rebuild, direct = FORCE_PAIRS["dump_rebuild"], DIRECT_PATH
        self.assertEqual([wb.force_test("dump_rebuild", rebuild), wb.force_test("bond_local_force", direct)], ["pass", "pass"])
        self.assertEqual(wb.force_test("bond_local_force", FORCE_PAIRS["bond_local_force"]), "fail")
        for k, bad in ((0, ("Fn", "nan", "3.0")), (0, ("Fn", "3.0", "-3.0")), (0, ("Fn", "3.0", "3.0000031")), (0, ("Fn", "3.0", "2.9999969")), (1, ("Fn", "-2.0", "2.0")), (2, ("Fs", "0.5", "0.0")), (4, ("taut", "-0.125", "nan"))):
            self.assertEqual(wb.force_test("dump_rebuild", rebuild[:k] + (bad,) + rebuild[k + 1:]), "fail", bad)
        for read in ("3.000003", "2.999997"):                  # exactly one part in a million is allowed
            self.assertEqual(wb.force_test("dump_rebuild", (("Fn", "3.0", read),) + rebuild[1:]), "pass", read)
        self.assertEqual(wb.force_test("dump_rebuild", (("Fn", "0.5", "0.5"), ("Fn", "-0.5", "-0.5")) + rebuild[2:]), "pass")
        for k in range(5):                                     # a pair that has to be there is not there
            self.assertEqual(wb.force_test("dump_rebuild", rebuild[:k] + rebuild[k + 1:]), "na", rebuild[k])
        self.assertEqual(wb.force_test("dump_rebuild", (("Fs", "0.0", "0.0"),) + rebuild[:2] + rebuild[3:5]), "na")                    # a component that is only ever 0
        self.assertEqual(wb.force_test("dump_rebuild", rebuild[:1] + (("Fn", "2.0", "2.0"),) + rebuild[2:]), "na")                    # tension only
        for k in range(4):
            self.assertEqual(wb.force_test("bond_local_force", direct[:k] + direct[k + 1:]), "na", direct[k])
        for k, bad in ((0, ("engpot0", "0.0", "1e-12")), (3, ("Fn_moving", "3.0", "3.4"))):                            # energy at step 0 · damping in the force of the moving pair
            self.assertEqual(wb.force_test("bond_local_force", direct[:k] + (bad,) + direct[k + 1:]), "fail", bad)
        for bad in (("engpot0", "0.0", "0.5"), ("Fn", "3.0", "-3.0"), ("Fn", "nan", "3.0")):                           # one bad pair is enough, wherever it stands
            self.assertEqual({wb.force_test("bond_local_force", direct[:k] + (bad,) + direct[k:]) for k in range(5)}, {"fail"}, bad)
        self.assertEqual([wb.force_test(s, rebuild) for s in ("guess", "")], ["na", "na"])

    def test_C104_normal_only_needs_a_normal_that_was_compared(self):
        P = lambda *s: dict(zip(wb.COMPONENTS, s))             # noqa: E731
        case = P("na", "pass", "pass", "pass"), P("na", "pass", "pass", "na")
        self.assertEqual([v6_components(c) for c in case], ["(정해지지 않음)", "normal_only"])
        for c in case:
            self.assertEqual(wb.wcheck_status([c]), ("wcheck_normal_na", "normal_na"))
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "na")]), ("pass", "normal_only"))
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "pass")] * 2), ("pass", "four"))
        self.assertEqual(wb.wcheck_status([P("na", "exceed", "pass", "pass")]), ("fail", "exceed:Fs;na:Fn"))   # an excess is not hidden
        self.assertEqual(wb.wcheck_status([P("pass", "pass", "pass", "pass"), P("na", "pass", "pass", "pass")])[0], "wcheck_normal_na")
        for bad in ({"Fn": "pass"}, P("pass", "pass", "pass", "ok")):
            self.refuse("bad_wcheck_input", wb.wcheck_status, [bad])

    def test_C104_a_pair_is_compared_component_by_component(self):
        x = {b: (F(b), F(1), F(1, 100), F(1, 200)) for b in (1, 2, 3, 4)}
        inner = [1, 2]                                         # D comes from the inner bonds (2, 1, 0.01, 0.005) although bond 4 is larger
        same = lambda k, b, new: {i: v if i != b else v[:k] + (new,) + v[k + 1:] for i, v in x.items()}        # noqa: E731
        self.assertEqual(wb.compare_pair(x, x, inner), dict.fromkeys(wb.COMPONENTS, "pass"))
        minus = lambda v: {b: tuple(None if c is None else -c for c in t) for b, t in v.items()}               # noqa: E731
        for k, comp in enumerate(wb.COMPONENTS):
            D = (F(2), F(1), F(1, 100), F(1, 200))[k]
            for b in (1, 4):                                   # the largest difference is looked for in all bonds, boundary bonds too
                at, over = x[b][k] - D / 200, x[b][k] - D / 200 - F(1, 10 ** 9)
                self.assertEqual(wb.compare_pair(x, same(k, b, at), inner), dict.fromkeys(wb.COMPONENTS, "pass"), (comp, b))
                self.assertEqual(wb.compare_pair(minus(x), minus(same(k, b, at)), inner), dict.fromkeys(wb.COMPONENTS, "pass"), (comp, b))      # D is a size
                self.assertEqual(wb.compare_pair(same(k, b, over), x, inner), {**dict.fromkeys(wb.COMPONENTS, "pass"), comp: "exceed"}, (comp, b))
            self.assertEqual(wb.compare_pair(x, same(k, 3, None), inner)[comp], "na")
        none = {b: (F(0) if b < 3 else F(1), F(1), F(1), F(1)) for b in x}                         # Codex: inner normal forces all 0, boundary +1 and -1
        other = {b: (-v[0],) + v[1:] for b, v in none.items()}
        self.assertEqual((wb.compare_pair(none, other, inner)["Fn"], wb.compare_pair(x, x, [])["Fn"]), ("na", "na"))
        big = {b: (F(1000) if b == 2 else F(b),) + v[1:] for b, v in x.items()}                    # D is the larger of the two runs
        self.assertEqual([wb.compare_pair(*p, inner)["Fn"] for p in ((x, big), (big, x))], ["exceed"] * 2)
        far = {b: (v[0] * F(100502, 100000),) + v[1:] for b, v in x.items() if b < 3}              # 0.5 % of the larger, but more than 0.5 % of the smaller
        near = {1: x[1], 2: x[2]}
        self.assertEqual([wb.compare_pair(*p, inner)["Fn"] for p in ((near, far), (far, near), (minus(near), minus(far)), (minus(far), minus(near)))], ["pass"] * 4)

    def test_C302_no_pair_is_not_the_same_as_no_comparison(self):
        self.assertEqual((wb.wcheck_status([], has_partner_arm=False), wb.wcheck_status([])), (("wcheck_no_pair", "na"), ("wcheck_na_breaks", "na")))
        self.assertEqual([math.factorial(3 - k) // 2 for k in range(2)] + [0, 0], [3, 1, 0, 0])   # unbroken runs 3, 2, 1, 0 -> pairs

    def test_C105_compression_keeps_its_sign(self):
        P_op, t_f, F_n, A = 3.0, -3.0, -3.0, 1.0
        k_abs = abs(F_n) / (P_op * A)
        self.assertEqual((wb.k_sc_tf(F_n, t_f, A), wb.k_sc_tf_from_abs(k_abs, P_op, t_f), k_abs * P_op / t_f), (1.0, 1.0, -1.0))
        self.assertEqual(wb.k_sc_tf(3.0, 3.0, 1.0), wb.k_sc_tf_from_abs(1.0, 3.0, 3.0))
        for F_n, t_f in ((-0.012, -0.06), (0.012, 0.06)):
            self.assertAlmostEqual(wb.k_sc_tf(F_n, t_f, 0.3), wb.k_sc_tf_from_abs(0.012 / (3.0 * 0.3), 3.0, t_f), places=12)
        for F_n, t_f in ((-1.0, 1.0), (1.0, -1.0), (0.0, 1.0), (0.0, 0.0)):
            self.refuse("sign_mismatch", wb.k_sc_tf, F_n, t_f, 1.0)

    def test_lists_may_be_iterators_and_a_refusal_says_its_counts(self):
        self.assertEqual(wb.area_quantiles([0.0, 1.0], ["1", "1"], iter((50, 90))), wb.area_quantiles([0.0, 1.0], ["1", "1"], (50, 90)))
        self.assertEqual(wb.log_radius_bins(iter(("0.05", "0.25")), "0.5"), wb.log_radius_bins(("0.05", "0.25"), "0.5"))
        bonds = two_bond_face((0.1, 0.2), "0.322", broken=("hold_2p5", ""))[1]
        self.assertEqual(wb.break_counts(iter(bonds), "hold_2p5"), wb.break_counts(bonds, "hold_2p5"))
        with self.assertRaises(wb.WeakBoundaryError) as cm:
            wb.log_radius_bins([None, "nan", "nan"], "0.5")
        self.assertEqual((str(cm.exception), str(wb.WeakBoundaryError("x", "y")), str(wb.WeakBoundaryError("x"))), ("ac_source_invalid: ac_missing:1 · ac_nonfinite:2", "x: y", "x"))
        r = subprocess.run([sys.executable, "-B", str(_THIS_DIR / "req04_weak_boundary.py")], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual((r.returncode, b"--selftest" in r.stderr, r.stdout), (1, True, b""))

    def test_C106_interval_and_cumulative_are_two_pairs(self):
        bonds = [wb.Bond(k, k, "0.1", "0.1", "1", br) for k, br in enumerate(("hold_2p5", "hold_2p5", ""))]
        self.assertEqual(tuple(wb.break_counts(bonds, "hold_2p5").values()), (2, 3, 2, 3))
        self.assertEqual(tuple(wb.break_counts(bonds, "hold_3p0").values()), (0, 1, 2, 3))        # v6 wording gave 2 / 1


BED = ("100", "311")                                           # the bed the conditions are tried on
RUN = ("main",) + BED + ("0.28",)


def cells_of(*runs, states=("hold_2p5", "hold_3p0")):
    return [k + (s,) for k in runs for s in states]


MISSING = ("N/A", {"run_missing": {"": 1}})


def two_beds():
    """The bed of the trials and its neighbour with another seed (the other 28 runs are simply not there)."""
    return {k: r for k, r in campaign().items() if k[1:3] in (BED, ("100", "313"))}


WHOLE_BED = [("main",) + BED + (W,) for W in ("0.11", "0.28", "0.56")] + [("comp_fixed025",) + BED + ("0.11",)]
MAIN_BED = WHOLE_BED[:3]


class Cells(Case):
    """What is decided, cell by cell: {cell: [(verdict, {reason: {detail: n}})]}."""
    maxDiff = None

    def look(self, runs, tests=TESTS, plan=PLAN):
        out = {}
        for c in wb.decide(plan, list(runs.values()) if isinstance(runs, dict) else runs, tests):
            out.setdefault(c.key + (c.state,), []).append((c.verdict, {r: dict(box) for r, box in c.why.items()}))
        return out

    def expect(self, name, runs, want, tests=TESTS):
        """want = {cell: (verdict, {reason: {detail: n}})}; every other cell of the runs that are there has to be GO without a reason."""
        got = self.look(runs, tests)
        self.assertEqual(len(got), 72)
        here = {k: v for k, v in got.items() if k[:4] in runs}
        self.assertEqual({k: v for k, v in here.items() if v != [("GO", {})]}, {k: [v] for k, v in want.items()}, name)
        self.assertEqual({str(v) for k, v in got.items() if k not in here} - {str([MISSING])}, set())

    def one(self, name, change, want, key=RUN, tests=TESTS):
        runs = two_beds()
        runs[key] = change(runs[key])
        self.expect(name, runs, want, tests)

    @staticmethod
    def bed_held(tech, own=None, key=RUN):
        """What `expect` wants when a fault of one run holds its whole bed: `tech` on all eight cells, and that run's own reasons (for both holds, or {hold: reasons})."""
        by_hold = own if set(own or {}) & set(wb.HOLDS) else dict.fromkeys(wb.HOLDS, own or {})
        return {k + (s,): ("HOLD", {"wcheck_tech_hold": tech, **(by_hold.get(s, {}) if k == key else {})}) for k in WHOLE_BED for s in wb.HOLDS}


class TestDecision(Cells):
    """Every condition of section 7-4 with at least one bad value: which cells change, to what, and why (all other cells stay GO)."""

    def test_all_72_cells_of_a_clean_campaign_are_GO(self):
        got = self.look(campaign())
        self.assertEqual((len(got), {str(v) for v in got.values()}), (72, {str([("GO", {})])}))
        self.assertEqual({k[0]: sum(1 for x in got if x[0] == k[0]) for k in got}, {"main": 54, "comp_fixed025": 18})
        self.assertEqual({(k[1], k[2]) for k in got}, {(P, s) for P in SEEDS for s in SEEDS[P]})

    def test_G1_settling(self):
        two, three = RUN + ("hold_2p5",), RUN + ("hold_3p0",)
        cut = lambda s, n: lambda r: with_hold(r, s, records=r.holds[s].records[:n])               # noqa: E731
        lost = {"S4_not_settled": {"(ㄱ)": 1}}
        self.one("3.0 stopped early", cut("hold_3p0", -7), {three: ("N/A", lost)})
        self.one("2.5 stopped early: the 3.0 cell goes too", cut("hold_2p5", -7), {two: ("N/A", lost), three: ("N/A", {"prior_hold_unsettled": {"": 1}})})
        self.one("both", lambda r: cut("hold_3p0", -7)(cut("hold_2p5", -7)(r)), {two: ("N/A", lost), three: ("N/A", dict(lost, prior_hold_unsettled={"": 1}))})
        low = tuple((s, wb.canon(0.9 * float(p)), v) for s, p, v in records("hold_3p0"))
        self.one("3.0 never reached", lambda r: with_hold(r, "hold_3p0", records=low), {three: ("N/A", {"S4_not_settled": {"no_band_entry": 1}, "no_hold_end_dump": {"": 1}})})
        self.one("no 3.0 hold at all", lambda r: r._replace(holds={"hold_2p5": r.holds["hold_2p5"]}), {three: ("N/A", {"S4_not_settled": {"no_band_entry": 1}, "no_hold_end_dump": {"": 1}})})
        drift = tuple((s, p if m < 2 else wb.canon(3.0 * (1 + 0.0012 * (m - 52) / 50)), v) for m, (s, p, v) in enumerate(records("hold_3p0")))
        self.one("3.0 drifts", lambda r: with_hold(r, "hold_3p0", records=drift), {three: ("N/A", {"S4_not_settled": {"(ㄷ) P_plate": 1}})})
        order = {c: ("HOLD", {"input_defect": {"record_order": 1}}) for c in (two, three)}                  # a defect of the input is a defect of the run: both holds
        for shift, want in ((-100, {}), (-200, order)):        # the first record at the very end of the 2.5 hold · one before it
            moved = tuple((s + shift, p, v) for s, p, v in records("hold_3p0"))
            self.one("where 3.0 starts", lambda r: with_hold(r, "hold_3p0", records=moved, dump_step=25700 + shift), want)
        for step, want in ((5100, {}), (5101, order)):
            self.one("where 2.5 starts", lambda r: r._replace(S3_step=step), want)

    def test_G2_force_source_and_dumps(self):
        every = [k + (s,) for k in two_beds() for s in ("hold_2p5", "hold_3p0")]
        for word, pairs in (("fail", (("Fn", "3.0", "-3.0"),) + FORCE_PAIRS["dump_rebuild"][1:]), ("na", FORCE_PAIRS["dump_rebuild"][:4]), ("na", ())):
            self.expect(word, two_beds(), {k: ("N/A", {"force_source_unqualified": {word: 1}}) for k in every}, wb.Tests({"dump_rebuild": pairs}, TESTS.laguerre))
        both = cells_of(RUN)
        self.one("the direct path was used although it fails its test", lambda r: r._replace(force_source="bond_local_force"), {k: ("N/A", {"force_source_unqualified": {"fail": 1}}) for k in both})
        self.one("the direct path was used and passes", lambda r: r._replace(force_source="bond_local_force"), {},
                 tests=wb.Tests(dict(FORCE_PAIRS, bond_local_force=DIRECT_PATH), TESTS.laguerre))
        self.one("an unknown source", lambda r: r._replace(force_source="N/A"), self.bed_held({"forces_not_compared": 2}, {"force_source_unqualified": {"na": 1}, "input_defect": {"unknown_force_source": 1}}))
        for bad in (None, "", "abc", "g" * 64):
            self.one("no S3 dump", lambda r: r._replace(S3_dump_sha256=bad), {k: ("N/A", {"no_S3_reference_dump": {"": 1}}) for k in both})
            self.one("no dump at the end of 2.5", lambda r: with_hold(r, "hold_2p5", dump_sha256=bad), {both[0]: ("N/A", {"no_hold_end_dump": {"": 1}})})
        self.one("no 3.0 hold, but a file", lambda r: with_hold(r, "hold_3p0", records=(), dump_step=None), {both[1]: ("N/A", {"S4_not_settled": {"no_band_entry": 1}, "no_hold_end_dump": {"": 1}})})
        for step in (None, 15300, 15500):
            self.one("a dump of another step", lambda r: with_hold(r, "hold_2p5", dump_step=step), {both[0]: ("N/A", {"no_hold_end_dump": {"": 1}})})

    def test_G3_area_source(self):
        every = [k + (s,) for k in two_beds() for s in ("hold_2p5", "hold_3p0")]
        unit = {k: ("N/A", {"area_source_invalid": {"laguerre_unit_test": 1}}) for k in every}
        for numbers in (("1.1e-12", "1.0"), ("-1e-13", "1.0"), ("3e-13", "0.9999"), ("3e-13", "1.0001"), ("3e-13", "0.99995")):
            self.expect(numbers, two_beds(), unit, wb.Tests(FORCE_PAIRS, numbers))
        for numbers in (("1e-12", "1.00004"), ("0.0", "0.999951")):
            self.expect(numbers, two_beds(), {}, wb.Tests(FORCE_PAIRS, numbers))
        for numbers, name in ((("nan", "1.0"), "nonfinite"), (("3e-13", "done"), "not_a_decimal_text"), (("3e-13", None), "not_a_number")):              # a unit test without its numbers
            self.expect(numbers, two_beds(), {k: ("HOLD", {"input_defect": {name: 1}}) for k in every}, wb.Tests(FORCE_PAIRS, numbers))
        both = cells_of(RUN)
        bed = lambda why, others: {**{k: ("HOLD", others) for k in cells_of(*WHOLE_BED)}, **{k: ("HOLD", {**why, **others}) for k in both}}          # noqa: E731
        tech = {"wcheck_tech_hold": {"bond_list": 2}}          # the three W runs of a bed have to share one bond list
        used = lambda f: lambda r: r._replace(bonds=tuple(b._replace(a_used_um=f(b)) for b in r.bonds))        # noqa: E731
        self.one("linear 80 bins", lambda r: r._replace(bonds=tuple(b._replace(a_used_um=u) for b, u in zip(r.bonds, wb.linear80_radius_bins([b.a_req_um for b in r.bonds]).a_used))),
                 bed({"area_source_invalid": {"a_used_not_the_rule": 8}}, tech))
        self.one("three times the radius", used(lambda b: wb.canon(3 * float(b.a_used_um))), bed({"area_source_invalid": {"a_used_not_the_rule": 8}}, tech))
        self.one("no used radius", used(lambda b: None if b.bond_id == 34 else b.a_used_um), bed({"area_source_invalid": {"a_used_missing": 1}}, tech))
        self.one("the requested radius was used (within 2 %, but not the rule)", used(lambda b: b.a_req_um), bed({"area_source_invalid": {"a_used_not_the_rule": 8}}, tech))
        comp = ("comp_fixed025",) + BED + ("0.11",)
        self.one("a comparison run with the radii of the main arm", lambda r: r._replace(bonds=tuple(b._replace(a_req_um=m.a_req_um, a_used_um=m.a_used_um, F_rc_nN=Text.F_rc(m.a_used_um, "0.11"))
                                                                                                     for b, m in zip(r.bonds, campaign()[RUN].bonds))),
                 {k: ("N/A", {"area_source_invalid": {"a_req_not_0.25": 8}}) for k in cells_of(comp)}, key=comp)
        some = Text.bins([0.25] * 5 + [0.26] * 3)
        self.one("three of its bonds", lambda r: r._replace(bonds=tuple(b._replace(a_req_um="0.25" if k < 5 else "0.26", a_used_um=some[k], F_rc_nN=Text.F_rc(some[k], "0.11")) for k, b in enumerate(r.bonds))),
                 {k: ("N/A", {"area_source_invalid": {"a_req_not_0.25": 3}}) for k in cells_of(comp)}, key=comp)

    def test_G3_requested_radii(self):
        """All three W runs of the bed carry the same bad list, so only the radius reasons are left; every bad bond is counted.
        Bonds 31 and 32 join one pair, and no main run has a radius for them that can be read: nothing shows that the comparison arm has two bonds there (V72A202)."""
        bad = {31: None, 32: "nan", 33: "0.0", 34: "-0.1", 35: "0.508", 36: "0.6", 37: "x"}
        runs = two_beds()
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(bonds=tuple(b._replace(a_req_um=bad.get(b.bond_id, b.a_req_um)) for b in runs[k].bonds))
        why = {"ac_source_invalid": {"ac_missing": 1, "ac_nonfinite": 1, "ac_nonpositive": 2, "ac_ge_R": 2, "ac_not_a_number": 1}}
        self.expect("seven bad radii", runs, {**{k: ("HOLD", why) for k in cells_of(*MAIN_BED)}, **{k: ("HOLD", {"input_defect": {"bond_twice": 1}}) for k in cells_of(WHOLE_BED[3])}})
        runs = campaign()                                      # radii 0.5035 (R 0.504) and 0.519 (R 0.52): the bin value 0.5093 no longer fits into the smaller one
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(bonds=tuple(b._replace(a_req_um={31: "0.5035", 37: "0.519"}.get(b.bond_id, b.a_req_um)) for b in runs[k].bonds))
        self.expect("bin value above R", runs, {k: ("HOLD", {"ac_source_invalid": {"a_used_ge_R": 1}}) for k in cells_of(*MAIN_BED)})

    def test_G3_strength_belongs_to_W_and_radius(self):
        both = cells_of(RUN)
        for name, f in (("of W 0.56", lambda b: Text.F_rc(b.a_used_um, "0.56")), ("in uN", lambda b: wb.canon(float(b.F_rc_nN) / 1000)), ("missing", lambda b: None), ("negative", lambda b: "-" + b.F_rc_nN)):
            self.one(name, lambda r: r._replace(bonds=tuple(b._replace(F_rc_nN=f(b)) for b in r.bonds)), {k: ("HOLD", {"coefficient_mismatch": {"": 8}}) for k in both})
        self.one("one bond", lambda r: r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(F_rc_nN="1.0"),)), {k: ("HOLD", {"coefficient_mismatch": {"": 1}}) for k in both})

    def test_G3_PA07_every_face_is_missed(self):
        n = len(campaign()[RUN].faces)
        self.assertEqual(n, 15)
        for m in range(n):
            run = campaign()[RUN]
            f = run.faces[m]
            got = self.look([run._replace(faces=run.faces[:m] + run.faces[m + 1:])])[RUN + ("hold_2p5",)]
            n_open = 2 if f.i <= 4 or f.j <= 4 or max(abs(float(x)) for x in f.n[:2]) > 1e-9 else 0
            self.assertEqual(got, [("HOLD", {"face_list_open": {"open_cell": n_open, "original_count": 1, "original_sha256": 1}})], (f.i, f.j))
            got = self.look([from_the_area_tool(run, run.faces[:m] + run.faces[m + 1:])])[RUN + ("hold_2p5",)]                    # lost before the area tool counted: only the cells tell
            self.assertEqual(got, [("HOLD", {"face_list_open": {"open_cell": n_open}})], (f.i, f.j))
        self.one("the faces of a whole cell", lambda r: r._replace(faces=tuple(f for f in r.faces if 7 not in (f.i, f.j))),               # its three sisters still have them: not the same bed
                 self.bed_held({"face_list": 2}, {"face_list_open": {"open_cell": 4, "original_count": 3, "original_sha256": 1}}))
        for name, change in (("a face twice", lambda f: f + (f[0]._replace(face_id=1),)), ("one id twice", lambda f: f + (f[0]._replace(j=8),)), ("i = j", lambda f: f + (f[0]._replace(face_id=1, j=1),)),
                             ("j < i", lambda f: f[:-1] + (f[-1]._replace(i=8, j=7),)), ("unknown particle", lambda f: f + (f[0]._replace(face_id=1, j=9),)),
                             ("unknown first particle", lambda f: (f[0]._replace(face_id=1, i=9, j=10),) + f)):
            self.one(name, lambda r: from_the_area_tool(r, change(r.faces)), self.bed_held({"face_list": 2, "face_list_original": 2}, {"input_defect": {"face_pair": 1}}))

    def test_G3_numbers_of_the_faces_and_particles(self):
        both = cells_of(RUN)
        face = lambda **c: lambda r: from_the_area_tool(r, (r.faces[0]._replace(**c),) + r.faces[1:])          # noqa: E731
        for name, change, why in (("not a unit vector", face(n=("0.4", "0.0", "0.8")), "normal_not_unit"), ("just not a unit vector", face(n=("0.0", "0.0", "1.000000000001")), "normal_not_unit"),
                                  ("two numbers", face(n=("0.0", "1.0")), "face_vector"), ("two numbers", face(c=("0.0", "1.0")), "face_vector"), ("negative area", face(A_GB_um2="-0.3"), "face_area"), ("no distance", face(d_um="0.0"), "face_area"),
                                  ):
            self.one(name, change, self.bed_held({"face_list": 2, "face_list_original": 2}, {"input_defect": {why: 1}}))
        self.one("an unknown pressure history", lambda r: r._replace(pressure_history="측정, 안 함"), {k: ("HOLD", {"input_defect": {"unknown_pressure_history": 1}}) for k in both})
        for name, bad, why in (("25 digits", dict(A_GB_um2="1.000000000000000000000001"), "face_not_canonical"), ("nan", dict(A_GB_um2="nan"), "face_nonfinite"), ("text", dict(c=("a", "0", "0")), "face_not_a_decimal_text")):
            self.one(name, lambda r: r._replace(faces=(r.faces[0]._replace(**bad),) + r.faces[1:]),               # spoiled after the area tool wrote its list: the fingerprint does not fit either
                     self.bed_held({"face_list": 2}, {"input_defect": {why: 1}, "face_list_open": {"original_sha256": 1}}))
        for name, k, bad, n in (("a radius of 0", 7, {"R_um": "0.0"}, (4, 1)), ("a word where yes or no belongs", 0, {"boundary": "inner"}, (4, 5))):      # with its faces and bonds
            self.one(name, lambda r: r._replace(particles=r.particles[:k] + (r.particles[k]._replace(**bad),) + r.particles[k + 1:]),
                     self.bed_held({"particle_table": 2, "forces_not_compared": 2}, {"input_defect": {"particle": 1, "face_pair": n[0], "bond_pair": n[1]}}))
        for grow, want in ((4e-13, {}), (7e-13, {k: ("HOLD", {"input_defect": {"normal_not_unit": 1}}) for k in cells_of(*WHOLE_BED)})):          # |n|^2 - 1 = 8e-13 and 1.4e-12, in the one list of the bed
            self.expect("the length of a normal", {k: face(n=tuple(wb.canon(float(x) * (1 + grow)) for x in r.faces[0].n))(r) if k in WHOLE_BED else r for k, r in two_beds().items()}, want)
        self.one("a particle too many", lambda r: r._replace(particles=r.particles + (wb.Particle(9, "0.5", True),)),
                 self.bed_held({"particle_table": 2}, {"input_defect": {"particle_count": 1}, "face_list_open": {"open_cell": 1}}))
        self.one("a particle twice", lambda r: r._replace(particles=r.particles + r.particles[-1:]), self.bed_held({"particle_table": 2}, {"input_defect": {"particle": 1, "particle_count": 1}}))
        self.one("a ρ word that belongs to D3", lambda r: with_hold(r, "hold_3p0", rho_class="not_applicable_mdr_kept"), {k: ("HOLD", {"input_defect": {"unknown_omitted_repulsion_class": 1}}) for k in both})
        touch = campaign()[RUN]._replace(faces=(campaign()[RUN].faces[0]._replace(d_um="1.012"),) + campaign()[RUN].faces[1:])            # R 0.504 + 0.508: they touch, they do not overlap
        self.assertEqual([wb.check_run(r, TESTS, 8).faces[1, 2].s3_class for r in (touch, touch._replace(faces=(touch.faces[0]._replace(d_um="1.0119999"),) + touch.faces[1:]))], ["pore_nbr", "geo_only"])
        zero = wb.RawFace(999, 3, 5, "0.0", "1.2", ("0.0", "0.6", "0.8"), ("0.0", "0.0", "0.0"))
        self.expect("a face without area is not a refusal", {k: from_the_area_tool(r, r.faces + (zero,)) if k in WHOLE_BED else r for k, r in two_beds().items()}, {})

    def test_G4_W_check(self):
        bed = cells_of(*WHOLE_BED)
        other = ("main",) + BED + ("0.56",)
        force = lambda s, b, k, f: lambda r: with_hold(r, s, forces={i: v if i != b else v[:k] + (f(v[k]),) + v[k + 1:] for i, v in r.holds[s].forces.items()})  # noqa: E731
        for k, comp in enumerate(wb.COMPONENTS):               # an excess anywhere holds the whole bed: both holds, all W, and the comparison arm
            name = f"hold_3p0/{comp}/W0.28-W0.56"
            self.one(name, force("hold_3p0", 36, k, lambda x: wb.canon(float(x) * 1.5)), {c: ("HOLD", {"wcheck_fail": {name: 1}}) for c in bed}, key=other)
        self.one("a force that is not finite", force("hold_2p5", 34, 1, lambda x: "nan"), self.bed_held({"nonfinite_force": 1}, {"input_defect": {"nonfinite_force": 1}}, key=other), key=other)
        exe, mpi, dt = campaign()[other].setup
        for name, setup in (("executable", (sha("another"), mpi, dt)), ("mpi", (exe, 16, dt)), ("dt", (exe, mpi, "1.25e-05"))):
            self.one(name, lambda r: r._replace(setup=setup), {c: ("HOLD", {"wcheck_tech_hold": {name: 2}}) for c in bed}, key=other)
        for name, setup in (("executable", ("", mpi, dt)), ("mpi", (exe, 0, dt)), ("mpi", (exe, "8", dt)), ("mpi", (exe, None, dt)), ("dt", (exe, mpi, "0.0")), ("dt", (exe, mpi, "nan"))):          # not written down = cannot be the same
            runs = two_beds()
            for k in MAIN_BED:
                runs[k] = runs[k]._replace(setup=setup)
            self.expect(name, runs, {c: ("HOLD", {"wcheck_tech_hold": {name: 1}}) for c in bed})
        for k, change in ((other, lambda r: force("hold_3p0", 36, 0, lambda x: wb.canon(float(x) * 1.5))(r._replace(setup=(exe, mpi, "1.25e-05")))),):         # nothing is compared across two setups
            self.one("another dt and other forces", change, {c: ("HOLD", {"wcheck_tech_hold": {"dt": 2}}) for c in bed}, key=k)
        runs = two_beds()
        for k in WHOLE_BED:
            runs[k] = runs[k]._replace(setup=(exe, 1, dt))
        self.expect("one process", runs, {})
        self.one("the same dt in another spelling", lambda r: r._replace(setup=(exe, mpi, "0.000025")), {}, key=other)
        self.one("the comparison arm may have its own dt", lambda r: r._replace(setup=(exe, mpi, "1e-05")), {}, key=WHOLE_BED[3])                         # dt goes with the bond network (section 2, L9)
        self.one("not finite in the comparison arm", force("hold_2p5", 35, 0, lambda x: "inf"), {c: ("HOLD", {"input_defect": {"nonfinite_force": 1}}) for c in cells_of(WHOLE_BED[3])}, key=WHOLE_BED[3])
        wrong = {b: ("9.0",) * 4 for b in campaign()[other].holds["hold_3p0"].forces}                  # forces that must not be compared: of another step, or read by a path that fails its test
        self.one("a dump of another step is no partner", lambda r: with_hold(r, "hold_3p0", dump_step=25600, forces=wrong), {other + ("hold_3p0",): ("N/A", {"no_hold_end_dump": {"": 1}})}, key=other)
        self.one("a path that fails its test is no partner", lambda r: with_hold(r._replace(force_source="bond_local_force"), "hold_3p0", forces=wrong),
                 {c: ("N/A", {"force_source_unqualified": {"fail": 1}}) for c in cells_of(other)}, key=other)
        near = lambda r: r._replace(bonds=tuple(b._replace(a_req_um=repr(float(b.a_req_um) * (1 + 1e-15))) if b.bond_id == 34 else b for b in r.bonds))         # noqa: E731
        self.one("a requested radius that differs in its last digits", near, {c: ("HOLD", {"wcheck_tech_hold": {"bond_list": 2}}) for c in bed}, key=other)

    def test_G4_C104_no_normal_to_compare(self):
        runs = two_beds()
        for W in ("0.28", "0.56"):
            k = ("main",) + BED + (W,)
            for s, zero in (("hold_2p5", (31, 32, 33, 34, 35)), ("hold_3p0", (31, 32))):          # all inner normals zero in the 2.5 hold only
                runs[k] = with_hold(runs[k], s, forces={b: (("0.0",) if b in zero else v[:1]) + v[1:] for b, v in runs[k].holds[s].forces.items()})
        self.expect("inner normals are all 0", runs, {("main",) + BED + (W, "hold_2p5"): ("N/A", {"wcheck_normal_na": {"": 1}}) for W in ("0.28", "0.56")})

    def test_G4_PA04_only_a_run_that_is_in_a_pair_can_pass(self):
        got = {c.key + (c.state,): c.checked.qual[c.state] for c in wb.decide(PLAN, list(two_beds().values()), TESTS) if c.checked}
        words = {k: (q["s4_wcheck"], q["s4_wcheck_components"]) for k, q in got.items() if k[1:3] == BED}
        self.assertEqual(words, dict([(("main",) + BED + ("0.11", s), ("wcheck_na_breaks", "na")) for s in wb.HOLDS] + [(("main",) + BED + (W, s), ("pass", "four")) for W in ("0.28", "0.56") for s in wb.HOLDS]
                                     + [(("comp_fixed025",) + BED + ("0.11", s), ("wcheck_no_pair", "na")) for s in wb.HOLDS]))
        runs = campaign()                                      # W 0.56 loses a bond in the 3.0 hold: from then on W 0.28 has no partner either
        k = ("main",) + BED + ("0.56",)
        runs[k] = with_hold(runs[k]._replace(breaks=((34, 15401),)), "hold_3p0", forces={b: v for b, v in runs[k].holds["hold_3p0"].forces.items() if b != 34})
        got = {(c.key[3], c.state): c.checked.qual[c.state]["s4_wcheck"] for c in wb.decide(PLAN, list(runs.values()), TESTS) if c.checked and c.key[:3] == ("main",) + BED}
        self.assertEqual(got, {("0.11", "hold_2p5"): "wcheck_na_breaks", ("0.11", "hold_3p0"): "wcheck_na_breaks", ("0.28", "hold_2p5"): "pass", ("0.56", "hold_2p5"): "pass",
                               ("0.28", "hold_3p0"): "wcheck_na_breaks", ("0.56", "hold_3p0"): "wcheck_na_breaks"})
        self.expect("and that alone holds nothing", runs, {})
        for W, partner in (("0.28", "0.56"), ("0.56", "0.28")):                                     # a run without its normal forces, or with a bond nobody made, is nobody's partner
            for change in (lambda f: {b: (None,) + v[1:] for b, v in f.items()}, lambda f: {**f, 77: ("1.0",) * 4}):
                k, runs = ("main",) + BED + (W,), two_beds()
                runs[k] = with_hold(runs[k], "hold_2p5", forces=change(runs[k].holds["hold_2p5"].forces))
                got = {(c.key[3], c.state): (c.verdict, c.checked.qual[c.state]["s4_wcheck"]) for c in wb.decide(PLAN, list(runs.values()), TESTS) if c.checked and c.key[:3] == ("main",) + BED and c.key[3] != "0.11"}
                self.assertEqual(got, {(W, "hold_2p5"): ("HOLD", "wcheck_na_breaks"), (partner, "hold_2p5"): ("GO", "wcheck_na_breaks"), (W, "hold_3p0"): ("GO", "pass"), (partner, "hold_3p0"): ("GO", "pass")})

    def test_G6_exclusions_and_survivors(self):
        two, three = cells_of(RUN)
        less = lambda s, *ids: lambda r: with_hold(r, s, forces={b: v for b, v in r.holds[s].forces.items() if b not in ids})                    # noqa: E731
        self.one("two living bonds that are not in the dump", less("hold_3p0", 34, 36), self.bed_held({"events_against_dump": 2}, {"hold_3p0": {"bond_missing_in_dump": {"": 2}}}))
        self.one("no normal force could be read", lambda r: with_hold(r, "hold_3p0", forces={b: (None,) + v[1:] for b, v in r.holds["hold_3p0"].forces.items()}),
                 {three: ("HOLD", {"exclusion_source": {"force_source": 8}})})
        part = {"input_defect": {"partly_read_Fn": 1}}
        self.one("one normal force could not be read, the others could", lambda r: with_hold(r, "hold_3p0", forces={b: ((None,) + v[1:] if b == 34 else v) for b, v in r.holds["hold_3p0"].forces.items()}),
                 self.bed_held({"forces_not_compared": 1}, {"hold_2p5": part, "hold_3p0": {**part, "exclusion_source": {"force_source": 1}}}))
        dead = ("main",) + BED + ("0.11",)
        more = lambda s, b: lambda r: with_hold(r, s, forces={**r.holds[s].forces, b: ("1.0",) * 4})                                             # noqa: E731
        self.one("the dump still has a bond that broke", more("hold_2p5", 33), self.bed_held({"events_against_dump": 1}, {"hold_2p5": {"survivor_mismatch": {"broken_bond_in_dump": 1}}}, key=dead), key=dead)
        self.one("the dump has a bond nobody made", more("hold_3p0", 77), {three: ("HOLD", {"survivor_mismatch": {"unknown_bond_in_dump": 1}})})
        for name, breaks in (("a break of a bond nobody made", ((77, 9000),)), ("one bond breaks twice", ((36, 30000), (36, 30100))), ("a break before S3", ((36, 5000),))):
            got = self.look([campaign()[RUN]._replace(breaks=breaks)])[two][0]
            self.assertEqual(got, ("HOLD", {"input_defect": {"break_event": len(breaks)}}), name)
        got = self.look([campaign()[dead]._replace(breaks=((33, 9000),))])      # the store/local list lost the second break: the dump disagrees
        self.assertEqual(got[dead + ("hold_3p0",)], [("HOLD", {"bond_missing_in_dump": {"": 1}, "wcheck_tech_hold": {"events_against_dump": 1}})])
        runs = two_beds()
        for k in WHOLE_BED:
            runs[k] = runs[k]._replace(bonds=(), breaks=(), holds={s: h._replace(forces={}) for s, h in runs[k].holds.items()})
        self.expect("no bond in S3", runs, {c: ("N/A", {"no_S3_bond": {"": 1}}) for c in cells_of(*WHOLE_BED)})
        for name, change in (("i = j", dict(j=1)), ("j < i", dict(i=3, j=1)), ("unknown particle", dict(j=9)), ("unknown first particle", dict(i=9, j=10)), ("one id twice", dict(bond_id=32))):
            got = self.look([campaign()[RUN]._replace(bonds=(campaign()[RUN].bonds[0]._replace(**change),) + campaign()[RUN].bonds[1:])])[two][0]
            self.assertEqual((got[0], got[1]["input_defect"]["bond_pair"]), ("HOLD", 1), name)

    def test_G6_a_run_with_nothing_to_exclude(self):
        run = campaign()[RUN]
        keep = {31, 32, 33, 34, 35}                            # the bonds between inner cells, all of them with a face
        run = run._replace(bonds=tuple(b for b in run.bonds if b.bond_id in keep), breaks=(), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b in keep}) for s, h in run.holds.items()})
        used = Text.bins([b.a_req_um for b in run.bonds])
        run = run._replace(bonds=tuple(b._replace(a_used_um=u, F_rc_nN=Text.F_rc(u, "0.28")) for b, u in zip(run.bonds, used)))
        pack = wb.package(PLAN, [run], TESTS)
        rows = read_csv(pack.files["P100_s311_W0.28_main__hold_3p0__table.csv"])[1]
        self.assertEqual({tuple(r[c] for c in ("n_excluded_source", "n_excluded_geom", "frac_excluded_geom_S3", "frac_excluded_geom_S4_increment", "exclusion_reasons")) for r in rows}, {("0", "0", "0.0", "0.0", "")})

    def test_nothing_is_dropped_without_a_reason(self):
        runs = two_beds()
        del runs[RUN]
        self.expect("a run that is not there", runs, {})
        self.assertEqual(self.look(runs)[RUN + ("hold_2p5",)], [MISSING])
        got = self.look([])
        self.assertEqual({str(v) for v in got.values()}, {str([("N/A", {"run_missing": {"": 1}})])})
        self.assertEqual(len(got), 72)
        got = self.look(list(two_beds().values()) + [campaign()[RUN]])
        self.assertEqual({k: v for k, v in got.items() if v not in ([("GO", {})], [MISSING])}, {k: [v] for k, v in self.bed_held({"duplicate_run": 1}, {"duplicate_run": {"": 2}}).items()})
        for arm in ("D2", "D3", "aux_zeta0"):                  # internal runs have a line, never a file
            got = self.look(list(two_beds().values()) + [campaign()[RUN]._replace(arm=arm)])
            self.assertEqual({k: v for k, v in got.items() if v not in ([("GO", {})], [MISSING])}, {(arm,) + RUN[1:] + (s,): [("N/A", {"internal_only": {"": 1}})] for s in wb.HOLDS})
        for name, change in (("W", dict(W_Jm2="0.43")), ("W in another spelling", dict(W_Jm2="0.280")), ("seed", dict(seed="1")), ("P", dict(P_fab_MPa="300")), ("arm", dict(arm="Main")), ("comparison W", dict(arm="comp_fixed025"))):
            runs = two_beds()
            runs[RUN] = runs[RUN]._replace(**change)
            stray = tuple(getattr(runs[RUN], f) for f in ("arm", "P_fab_MPa", "seed", "W_Jm2"))
            got = {k: v for k, v in self.look(list(runs.values())).items() if v != [("GO", {})] and (k[:4] == RUN or v != [MISSING])}
            self.assertEqual(got, {**{k: [MISSING] for k in cells_of(RUN)}, **{stray + (s,): [("N/A", {"not_in_plan": {"": 1}})] for s in wb.HOLDS}}, name)
        for bad in (dict(SEEDS, **{"10": ("1", "2")}), dict(SEEDS, **{"10": ("1", "2", "307")}), dict(SEEDS, **{"10": ("1", "2", "x")}), {"10": ("1", "2", "3")}, dict(SEEDS, **{"300": ("7", "8", "9")})):
            self.refuse("bad_plan", wb.decide, wb.Plan(bad, 8), [], TESTS)
        self.assertEqual((wb.Plan(SEEDS).n_particles, len(wb.plan_keys(PLAN))), (2112, 36))

    def test_HOLD_wins_over_NA_and_every_reason_is_kept(self):
        run = campaign()[RUN]
        run = with_hold(run._replace(S3_dump_sha256=None, pressure_history="?", bonds=tuple(b._replace(F_rc_nN="1.0") for b in run.bonds), faces=run.faces[1:]), "hold_2p5", dump_step=1)
        runs = {**two_beds(), RUN: run}
        common = {"no_S3_reference_dump": {"": 1}, "coefficient_mismatch": {"": 8}, "face_list_open": {"open_cell": 2, "original_count": 1, "original_sha256": 1}, "input_defect": {"unknown_pressure_history": 1}}
        self.expect("five things at once", runs, self.bed_held({"face_list": 2}, {"hold_2p5": dict(common, no_hold_end_dump={"": 1}), "hold_3p0": common}))

    def test_PA01_reasons_add_up_in_every_combination(self):
        """Seven things that can go wrong, all 128 combinations: the reasons of a cell are the reasons of its parts, none hides another."""
        two, three = wb.HOLDS
        drift = tuple((s, p if m < 3 else wb.canon(2.5 * (1 + 0.0012 * (m - 53) / 50)), v) for m, (s, p, v) in enumerate(records(two)))
        parts = (                                              # (change, {hold: reason → kind})
            (lambda r: with_hold(r, two, records=drift), {two: {"S4_not_settled"}, three: {"prior_hold_unsettled"}}),
            (lambda r: with_hold(r, three, records=r.holds[three].records[:-1]), {three: {"S4_not_settled"}}),
            (lambda r: with_hold(r, two, dump_sha256=""), {two: {"no_hold_end_dump"}}),
            (lambda r: r._replace(S3_dump_sha256=None), {two: {"no_S3_reference_dump"}, three: {"no_S3_reference_dump"}}),
            (lambda r: r._replace(bonds=tuple(b._replace(F_rc_nN="1.0") for b in r.bonds)), {two: {"coefficient_mismatch"}, three: {"coefficient_mismatch"}}),
            (lambda r: r._replace(faces=r.faces[1:]), {two: {"face_list_open"}, three: {"face_list_open"}}),
            (lambda r: with_hold(r, three, forces={b: v for b, v in r.holds[three].forces.items() if b != 34}), {two: {"wcheck_tech_hold"}, three: {"bond_missing_in_dump", "wcheck_tech_hold"}}))
        kind = {name: k for name, k, _text in wb.REASONS}
        for pick in itertools.product((False, True), repeat=len(parts)):
            run, want = campaign()[RUN], {two: set(), three: set()}
            for on, (change, why) in zip(pick, parts):
                if on:
                    run = change(run)
                    for s in why:
                        want[s] |= why[s]
            got = self.look([run])
            for s in wb.HOLDS:
                verdict, why = got[RUN + (s,)][0]
                kinds = {kind[x] for x in want[s]}
                self.assertEqual((set(why), verdict), (want[s], "HOLD" if "HOLD" in kinds else "N/A" if kinds else "GO"), (pick, s))

    def test_garbage_is_a_technical_hold_not_a_crash(self):
        run = campaign()[RUN]
        for name, bad in (("no records", with_hold(run, "hold_2p5", records=None)), ("no particles", run._replace(particles=None)), ("no faces", run._replace(faces=None)), ("no bonds", run._replace(bonds=None)),
                          ("no breaks", run._replace(breaks=None)), ("forces as a list", with_hold(run, "hold_3p0", forces=[1, 2])), ("three components", with_hold(run, "hold_3p0", forces={b: v[:3] for b, v in run.holds["hold_3p0"].forces.items()})),
                          ("a step as text", run._replace(breaks=((36, "30000"),))), ("no holds", run._replace(holds=None))):
            got = self.look([bad])
            cell = got[RUN + ("hold_3p0",)][0]
            self.assertEqual((cell[0], bool(cell[1].get("input_defect"))), ("HOLD", True), name)
            self.assertEqual({n for n in wb.package(PLAN, [bad], TESTS).files if "hold_3p0" in n}, set(), name)
        everything = [run._replace(**{f: None}) for f in wb.RunInput._fields[4:]] + [with_hold(run, "hold_2p5", **{f: None}) for f in wb.Hold._fields]
        for bad in everything:                                 # any field that is simply not there
            self.assertNotEqual(self.look([bad])[RUN + ("hold_2p5",)][0][0], "GO")
            wb.package(PLAN, [bad], TESTS)
        self.assertEqual({str(v) for k, v in self.look([run], tests=wb.Tests(FORCE_PAIRS, None)).items() if k[:4] == RUN}, {str([("HOLD", {"input_defect": {"TypeError": 1}})])})


class TestPackage(Case):
    maxDiff = None

    def test_C102_only_GO_states_get_a_file(self):
        runs, pack = packaged()
        cols, lines = read_csv(pack.files["verdicts.csv"])
        self.assertEqual((cols, len(lines)), (list(wb.VERDICT_COLUMNS), 72))
        go = [x for x in lines if x["verdict"] == "GO"]
        self.assertEqual((len(go), len(pack.files)), (71, 1 + 3 * 71))
        named = {}
        for x in go:
            base = f"{x['run_id']}__{x['state']}"
            self.assertEqual([x[c] for c in ("faces_file", "table_file", "sentences_file")], [f"{base}__faces.csv", f"{base}__table.csv", f"{base}__sentences.txt"])
            for kind in ("faces", "table", "sentences"):
                named[x[f"{kind}_file"]] = x[f"{kind}_sha256"]
            self.assertEqual(x["reasons"], "")
        self.assertEqual(named, {k: hashlib.sha256(v).hexdigest() for k, v in pack.files.items() if k != "verdicts.csv"})
        self.assertEqual([tuple(x[c] for c in ("arm", "P_fab_MPa", "seed", "W_Jm2", "state", "P_op_MPa")) for x in lines],
                         [(arm, P, s, W, h, Text.P_OP[h]) for P in SEEDS for s in SEEDS[P] for arm, W in (("main", "0.11"), ("main", "0.28"), ("main", "0.56"), ("comp_fixed025", "0.11")) for h in Text.P_OP])

    def test_PA01_the_line_of_a_cell_that_stays(self):
        runs, pack = packaged()
        lines = [x for x in read_csv(pack.files["verdicts.csv"])[1] if x["verdict"] != "GO"]
        self.assertEqual(lines, [dict(dict.fromkeys(wb.VERDICT_COLUMNS, ""), run_id="P010_s223_W0.11_main", arm="main", P_fab_MPa="10", seed="223", W_Jm2="0.11", state="hold_3p0", P_op_MPa="3.0",
                                      verdict="N/A", reasons="S4_not_settled", n_bed_GO="2")])
        inside = [x for x in read_csv(pack.inside_verdicts)[1] if x["verdict"] != "GO"]
        self.assertEqual(inside, [dict(lines[0], reason_counts="S4_not_settled/(ㄱ):1", n_bond_S3_list="8", n_bond_S3_on_face="7")])
        run = campaign()[RUN]
        run = with_hold(run._replace(bonds=tuple(b._replace(F_rc_nN=None) for b in run.bonds)), "hold_3p0", records=run.holds["hold_3p0"].records[:-1])
        stray = campaign()[RUN]._replace(arm="D3")
        odd = campaign()[RUN]._replace(seed='7,"\n;')
        pack = wb.package(PLAN, [run, stray, odd], TESTS)
        lines = read_csv(pack.inside_verdicts)[1]
        self.assertEqual([{c: x[c] for c in wb.VERDICT_COLUMNS} for x in lines], read_csv(pack.files["verdicts.csv"])[1])          # the same lines, less the counts
        self.assertEqual(len(lines), 76)
        by = {(x["arm"], x["seed"], x["W_Jm2"], x["state"]): x for x in lines}
        a, b = by["main", "311", "0.28", "hold_2p5"], by["main", "311", "0.28", "hold_3p0"]
        self.assertEqual((a["verdict"], a["reasons"], a["reason_counts"]), ("HOLD", "coefficient_mismatch", "coefficient_mismatch:8"))
        self.assertEqual((b["verdict"], b["reasons"], b["reason_counts"]), ("HOLD", "S4_not_settled;coefficient_mismatch", "S4_not_settled/(ㄱ):1;coefficient_mismatch:8"))
        bad = campaign()[RUN]
        bad = bad._replace(bonds=tuple(b._replace(a_req_um={31: "0.6", 33: None, 34: "nan"}.get(b.bond_id, b.a_req_um)) for b in bad.bonds))
        for order in (1, -1):                                  # the details stand in one order, whatever the order of the list
            line = read_csv(wb.package(PLAN, [bad._replace(bonds=tuple(b._replace(bond_id=100 + order * b.bond_id) for b in bad.bonds))], TESTS).inside_verdicts)[1][26 + 8]
            self.assertIn("ac_source_invalid/ac_ge_R:1;ac_source_invalid/ac_missing:1;ac_source_invalid/ac_nonfinite:1", line["reason_counts"])
        self.assertEqual({(x["run_id"], x["verdict"], x["reasons"]) for x in lines[72:]}, {("N/A", "N/A", "internal_only"), ("N/A", "N/A", "not_in_plan")})
        self.assertEqual(lines[74]["seed"], "7____")
        self.assertEqual((by["main", "307", "0.28", "hold_2p5"]["run_id"], by["main", "307", "0.28", "hold_2p5"]["reasons"]), ("P100_s307_W0.28_main", "run_missing"))

    def test_PA01_no_verdict_can_be_handed_in(self):
        """GO, HOLD, pass … are results: no input has a place for them, and a file exists exactly where the count says GO."""
        names = {f for cls in (wb.RunInput, wb.Hold, wb.RawBond, wb.RawFace, wb.Particle, wb.Tests, wb.Plan) for f in cls._fields}
        self.assertEqual(names & (set(wb.QUAL_COLUMNS) - {"force_source", "pressure_history"} | {"handover", "verdict", "na_reason", "reasons", "a_rel_err_max", "population", "face_class", "s3_class", "broken_in"}), set())
        run = campaign()[RUN]
        self.assertEqual([k for k in wb.package(PLAN, [run], TESTS).files], ["P100_s311_W0.28_main__hold_2p5__faces.csv", "P100_s311_W0.28_main__hold_2p5__table.csv", "P100_s311_W0.28_main__hold_2p5__sentences.txt",
                                                                             "P100_s311_W0.28_main__hold_3p0__faces.csv", "P100_s311_W0.28_main__hold_3p0__table.csv", "P100_s311_W0.28_main__hold_3p0__sentences.txt", "verdicts.csv"])
        self.assertEqual(list(wb.package(PLAN, [run._replace(S3_dump_sha256="")], TESTS).files), ["verdicts.csv"])
        with mock.patch.object(wb, "read_face_copy", return_value=[]):                             # a fault of the module stops everything, it does not lose one cell
            self.refuse("copy_does_not_rebuild", wb.package, PLAN, [run], TESTS)


class TestFiles(Case):
    maxDiff = None
    CLOSE = ("phi_f", "sigma_face_MPa", "G_face_Jm2", "phi_area_total", "phi_area_total_cap1")      # last digit depends on the order of the sum (PA7-15)

    def same(self, want, got, note):
        """Every key of `want` in the file row `got`; sets for the flag lists; the five computed numbers within 1e-12."""
        for c, v in want.items():
            if isinstance(v, set):
                self.assertEqual((v, len(v)), (set(filter(None, got[c].split(";"))), len(list(filter(None, got[c].split(";"))))), (note, c))
            elif c in self.CLOSE and v != "N/A" and got[c] != "N/A":
                self.assertLessEqual(abs(float(got[c]) - v), 1e-12 * abs(v), (note, c))
                self.assertEqual(repr(float(got[c])), got[c])
            else:
                self.assertEqual(v, got[c], (note, c))

    def test_PA10_every_column_of_every_file_is_what_the_text_says(self):
        """All files, every column: the expected values come from `Text` (raw input + registration text, no module function)."""
        runs, pack = packaged()
        missing = ("main", "10", "223", "0.11", "hold_3p0")    # the one cell that is not handed over: its two sister beds say n = 2
        cells = [(key, state) for key in runs for state in Text.P_OP if key + (state,) != missing]
        self.assertEqual((len(cells), len(pack.files)), (71, 1 + 3 * 71))
        for key, state in cells:
            cell = Text.cell(runs, key, state, 2 if key[:2] + key[3:] + (state,) == missing[:2] + missing[3:] else 3)
            base = f"{cell['run_id']}__{state}"
            cols, lines = read_csv(pack.files[f"{base}__faces.csv"])
            faces = Text.faces(runs[key], state)
            self.assertEqual((tuple(cols), len(lines)), (wb.COPY_COLUMNS, len(faces)))
            for want, got in zip(faces, lines):
                full = {**{c: cell[c] for c in cols if c in cell}, **{c: want[c] for c in cols if c in want}}
                self.assertEqual(set(cols), set(full))
                self.same(full, got, (base, got["face_id"]))
                want.update({c: float(got[c]) for c in self.CLOSE[:3]})                           # the table is counted from the numbers written in the file
            ref = f"{base}__faces.csv:sha256={hashlib.sha256(pack.files[f'{base}__faces.csv']).hexdigest()}"
            cols, lines = read_csv(pack.files[f"{base}__table.csv"])
            self.assertEqual((tuple(cols), len(lines)), (wb.OUT_TABLE_COLUMNS, 16))
            order = itertools.product(("all", "nz_ge_0.866", "nz_0.5_0.866", "nz_lt_0.5"), ("inner", "boundary"), ("all_faces", "bonded_faces"))
            for (side, pop, which), got in zip(order, lines):
                want = dict(cell, face_list_ref=ref, **Text.row(faces, state, side, pop, which))
                self.assertEqual(set(cols) - set(want), set())
                self.same({c: want[c] for c in cols}, got, (base, side, pop, which))

    def test_PA10_the_expected_values_are_not_all_zero_or_alike(self):
        """The comparison above can only see a wrong column if the right one is not 0, not blank and not the same everywhere."""
        runs, pack = packaged()
        only_one = {"faces": {"area_basis", "W_basis", "bonding_fraction_basis", "limit_statement"},
                    "table": {"a_bin_rule", "area_basis", "W_basis", "bonding_fraction_basis", "limit_statement", "s4_settled", "force_source", "force_sign_test", "n_excluded_source",
                              "frac_excluded_geom_S4_increment", "handover", "na_reason"}}         # a file only leaves with these values (the other force source is tried below)
        for kind in only_one:
            rows = [r for name, blob in pack.files.items() if name.endswith(f"__{kind}.csv") for r in read_csv(blob)[1]]
            for c in rows[0]:
                seen = {r[c] for r in rows} - {"N/A"}
                self.assertEqual(len(seen) > 1 and bool(seen - {"", "0", "0.0"}), c not in only_one[kind], (kind, c, sorted(seen)[:3]))
        rows = [r for name, blob in pack.files.items() if name.endswith("__faces.csv") for r in read_csv(blob)[1]]
        direct = wb.package(PLAN, [campaign()[RUN]._replace(force_source="bond_local_force")], wb.Tests(dict(FORCE_PAIRS, bond_local_force=DIRECT_PATH), TESTS.laguerre))
        self.assertEqual([{r["force_source"] for name, blob in files.items() if name.endswith("__table.csv") for r in read_csv(blob)[1]} for files in (pack.files, direct.files)], [{"dump_rebuild"}, {"bond_local_force"}])
        for a, b in (("seed", "P_fab_MPa"), ("P_op_MPa", "W_Jm2"), ("i", "j"), ("n_bond_S3", "n_alive"), ("a_req_um", "a_used_um"), ("n_x", "n_y"), ("n_y", "n_z"), ("c_x_um", "c_y_um"), ("c_y_um", "c_z_um"),
                     ("phi_f", "sigma_face_MPa"), ("sigma_face_MPa", "G_face_Jm2")):               # neighbours that could be swapped differ
            self.assertTrue(any(r[a] != r[b] for r in rows), (a, b))

    def test_PA10_one_cell_written_out_by_hand(self):
        """Literal values, so that a mistake shared by the module and `Text` is seen too (F_rc 84.119 MPa · π · 0.25² = 16.517 uN for a = 0.25)."""
        _runs, pack = packaged()
        rows = {r["face_id"]: r for r in read_csv(pack.files["P400_s419_W0.11_comp_fixed025__hold_3p0__faces.csv"])[1]}
        A = 0.25 * (1 + 0.11 * 2 + 0.017 * 2)                  # face 1-3 of the third bed at 400 MPa: 0.3135 um2, two bonds of 0.25 um
        r = rows["104"]
        self.assertEqual([r[c] for c in ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "a_b_rule", "state", "P_op_MPa", "i", "j", "population", "orient_bin", "bond_ids", "a_req_um", "a_used_um", "n_bond_S3", "n_alive", "n_broken_cum", "face_class")],
                         ["P400_s419_W0.11_comp_fixed025", "comp_fixed025", "400", "419", "0.11", "fixed_0.25", "hold_3p0", "3.0", "1", "3", "inner", "nz_lt_0.5", "31;32", "0.25;0.25", "0.25;0.25", "2", "2", "0", "bonded"])
        self.assertAlmostEqual(float(r["A_GB_um2"]), A, places=12)
        self.assertAlmostEqual(float(r["phi_f"]), 2 * math.pi * 0.0625 / A, places=12)
        self.assertAlmostEqual(float(r["G_face_Jm2"]), 0.11 * 2 * math.pi * 0.0625 / A, places=12)
        self.assertEqual([round(float(x)) for x in r["F_rc_nN"].split(";")], [16517, 16517])
        self.assertAlmostEqual(float(r["sigma_face_MPa"]), 2 * 16.517 / A, places=1)
        self.assertEqual((r["labels"], r["n_bed_GO"], r["omitted_repulsion_class"], r["pressure_history"]),
                         ("출력 (예비);반경 규칙을 바꾼 짝 비교;점검 없음 (그 런이 든 W 짝이 없다);반발력을 뺀 결합망 값 (ρ 등급 pure_bond_network);생존 결합 한정 (런 전체 S3 뒤 파단 2 건);"
                          + WIDE.format(2) + ";결합이 둘 이상인 면 1 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽);" + NO_FACE.format(1), "3", "pure_bond_network", "MDR"))
        self.assertEqual({r["face_id"]: r["face_class"] for r in rows.values() if r["population"] == "inner"},
                         {"101": "pore_nbr", "104": "bonded", "107": "bonded", "110": "broken", "113": "broken", "116": "geo_only"})
        t = read_csv(pack.files["P400_s419_W0.11_comp_fixed025__hold_3p0__table.csv"])[1][0]
        self.assertEqual([t[c] for c in ("orient_bin", "population", "rows", "n_face", "n_face_bonded", "n_face_phi_gt1", "n_face_multi_bond", "n_break_cum_since_S3", "n_bond_S3", "phi_p10", "ub_broken_count_frac",
                                         "n_excluded_geom", "frac_excluded_geom_S3", "exclusion_reasons", "s4_wcheck", "handover")],
                         ["all", "inner", "all_faces", "6", "2", "2", "1", "2", "5", "0.0", "0.3333333333333333", "3", "0.375", "boundary_bond:3;no_face:1", "wcheck_no_pair", "GO"])

    def test_PA09_a_3p0_file_does_not_tell_what_the_2p5_hold_did(self):
        """The two interval columns stay inside: from a 3.0 file the breaks of a held 2.5 cell cannot be worked out."""
        self.assertEqual(set(wb.TABLE_COLUMNS) - set(wb.OUT_TABLE_COLUMNS), {"n_break_S4_interval", "n_entry_alive"})
        key = ("main",) + BED + ("0.11",)
        run = campaign()[key]
        files = []
        for first, second in ((9000, 20000), (9000, 9100), (20000, 20100)):                       # broken in the 2.5 or in the 3.0 interval
            forces = run.holds["hold_3p0"].forces
            early = {b for b, step in ((33, first), (31, second)) if step <= END["hold_2p5"]}
            all2 = {**forces, **{b: ("1.0", "1.0", "1.0", "1.0") for b in (31, 33) if b not in early}}
            r = with_hold(run._replace(breaks=((33, first), (31, second))), "hold_2p5", forces=all2, dump_sha256=None)                     # 2.5 is not handed over
            pack = wb.package(PLAN, [r], TESTS)
            self.assertEqual({x["state"]: x["verdict"] for x in read_csv(pack.files["verdicts.csv"])[1] if x["run_id"] == "P100_s311_W0.11_main"}, {"hold_2p5": "N/A", "hold_3p0": "GO"})
            files.append(pack.files)
        self.assertEqual(files[0], files[1])
        self.assertEqual(files[0], files[2])
        self.assertEqual({n for n in files[0] if "hold_2p5" in n}, set())

    def test_PA13_C102_nothing_of_the_other_state_is_in_the_copy(self):
        key = ("main",) + BED + ("0.11",)
        run = campaign()[key]
        base = {n: b for n, b in wb.package(PLAN, [run], TESTS).files.items() if "__hold_2p5__" in n}
        self.assertEqual(len(base), 3)
        text = b"".join(base.values()).decode("utf-8")
        self.assertNotIn("hold_3p0", text)
        for gone in ((), (31,), (32, 34), (31, 32, 34, 35, 36, 37, 38)):                          # whatever breaks in the 3.0 interval, the 2.5 files keep their bytes
            forces = {b: v for b, v in run.holds["hold_2p5"].forces.items() if b not in gone}
            r = with_hold(run._replace(breaks=((33, 9000),) + tuple((b, 16000 + b) for b in gone)), "hold_3p0", forces=forces, dump_sha256=None)
            self.assertEqual({n: b for n, b in wb.package(PLAN, [r], TESTS).files.items() if "__hold_2p5__" in n}, base)

    def test_C106_PA09_the_inside_table_keeps_both_pairs(self):
        runs, pack = packaged()
        cols, rows = read_csv(pack.inside)
        self.assertEqual((tuple(cols), len(rows)), (wb.TABLE_COLUMNS, 36 * 3 * 16))
        at = {(r["run_id"], r["state"], r["orient_bin"], r["population"], r["rows"]): r for r in rows}
        r = {s: at["P100_s311_W0.11_main", s, "all", "inner", "all_faces"] for s in wb.STATES}
        self.assertEqual({s: tuple(r[s][c] for c in wb.BREAK_COLUMNS) for s in r}, {"S3": ("N/A", "N/A", "0", "5"), "hold_2p5": ("1", "5", "1", "5"), "hold_3p0": ("1", "4", "2", "5")})
        held = at["P010_s223_W0.11_main", "hold_3p0", "all", "inner", "all_faces"]
        self.assertEqual((held["handover"], held["na_reason"], held["s4_settled"], held["n_bed_GO"], held["labels"], held["face_list_ref"], held["n_break_cum_since_S3"]), ("N/A", "S4_not_settled", "S4_not_settled", "2", "N/A", "N/A", "2"))
        two = with_hold(campaign()[RUN], "hold_2p5", records=records("hold_2p5")[:-1])
        rows = read_csv(wb.package(PLAN, [two], TESTS).inside)[1]
        self.assertEqual({(x["state"], x["s4_settled"], x["handover"], x["na_reason"]) for x in rows}, {("S3", "N/A", "report_only", ""), ("hold_2p5", "S4_not_settled", "N/A", "S4_not_settled"), ("hold_3p0", "prior_hold_unsettled", "N/A", "prior_hold_unsettled")})
        rows = read_csv(wb.package(PLAN, [with_hold(campaign()[RUN], "hold_3p0", records=())], TESTS).inside)[1]
        self.assertEqual({(x["state"], x["handover"]) for x in rows}, {("S3", "report_only"), ("hold_2p5", "GO")})                      # a hold that never was has no rows
        less = with_hold(campaign()[RUN], "hold_3p0", forces={b: v for b, v in campaign()[RUN].holds["hold_3p0"].forces.items() if b not in (34, 36)})
        rows = [x for x in read_csv(wb.package(PLAN, [less], TESTS).inside)[1] if x["state"] == "hold_3p0"]                         # 36 (at a plate) has no force either: it counts as a source, not as geometry
        self.assertEqual({tuple(x[c] for c in ("n_excluded_source", "n_excluded_geom", "frac_excluded_geom_S3", "exclusion_reasons", "handover")) for x in rows}, {("2", "2", "0.375", "boundary_bond:3;force_source:2;no_face:1", "HOLD")})
        nan = with_hold(campaign()[RUN], "hold_3p0", forces={b: ("nan",) + v[1:] for b, v in campaign()[RUN].holds["hold_3p0"].forces.items()})
        rows = read_csv(wb.package(PLAN, [nan], TESTS).inside)[1]
        self.assertEqual({(x["state"], x["s4_wcheck"], x["handover"], x["na_reason"]) for x in rows}, {("S3", "N/A", "report_only", ""), ("hold_2p5", "wcheck_tech_hold", "HOLD", "wcheck_tech_hold;input_defect"), ("hold_3p0", "wcheck_tech_hold", "HOLD", "wcheck_tech_hold;input_defect")})

    def test_PA02_the_sentence_has_both_rows_and_both_weights(self):
        rows, recs = three_equal_faces()                       # two of three equal faces are unbonded: the two readings are 0 and 51.3 MPa
        first = wb.sentences(rows, recs).split("\n")[0]
        self.assertEqual(first, "보이드 연속체가 방전 중 어느 입계부터 손상되나를 판단할 입력으로, 제작압 10 MPa 침대의 구동압 2.5 MPa 유지 끝 (지지 상태 · 보이드 없음) 결합망의 입계 면 (안쪽 면 · 모든 방위) 에서 "
                                "결합 몫 φ 의 p10 · 중앙 · p90 = 전 면 3 개 (결합 없는 면의 φ = 0) 0 · 0 · 0.61 (수 기준) · 0 · 0 · 0.61 (넓이 가중) / 결합 있는 면 1 개 0.61 · 0.61 · 0.61 (수 기준) · 0.61 · 0.61 · 0.61 (넓이 가중) · "
                                "결합 없는 면 = 수 66.7 % · 넓이 66.7 % · 면 기준 결합 용량 σ_face 중앙 = 전 면 0 (수 기준) · 0 (넓이 가중) / 결합 있는 면 51.3 (수 기준) · 51.3 (넓이 가중) MPa (W 0.11 J/m² · 입력 × 기하 × 생존 · 상한 쪽) · "
                                "S3 뒤 누적 파단 0 / S3 결합 1 (시드 1 · 반경 규칙 a_c · 계수 구간 = 로그 2 % · 출력 (예비)).  " + Text.LIMIT)
        self.assertEqual([wb._three(x) for x in ("0.0", "1234.5", "0.012345", "0.12350", "0.12450", "99.96", "N/A")], ["0", "1230", "0.0123", "0.124", "0.124", "100", "N/A"])

    def test_PA02_every_sentence_says_what_its_table_says(self):
        _runs, pack = packaged()
        show = lambda x: x if x == "N/A" else f"{Decimal(x):.3g}" if "E" not in f"{Decimal(x):.3g}".upper() else f"{float(f'{Decimal(x):.2e}'):.0f}"            # noqa: E731  (own formatting)
        plain = lambda x: x if x == "N/A" else repr(float(show(x))).rstrip("0").rstrip(".") if float(show(x)) >= 1e-4 or float(x) == 0 else show(x)               # noqa: E731
        name_of = {"all": "모든 방위", "nz_ge_0.866": "|n_z| ≥ 0.866", "nz_0.5_0.866": "0.5 ≤ |n_z| < 0.866", "nz_lt_0.5": "|n_z| < 0.5"}
        n = 0
        for name in [x for x in pack.files if x.endswith("__sentences.txt")]:
            text = pack.files[name].decode("utf-8").split("\n")
            table = read_csv(pack.files[name.replace("__sentences.txt", "__table.csv")])[1]
            faces = read_csv(pack.files[name.replace("__sentences.txt", "__faces.csv")])[1]
            self.assertEqual((len(text), text[-1]), (9, ""))
            for line, (pop, side) in zip(text, itertools.product(("inner", "boundary"), name_of)):
                a, b = [next(r for r in table if (r["orient_bin"], r["population"], r["rows"]) == (side, pop, x)) for x in ("all_faces", "bonded_faces")]
                num = lambda r, col, ks=(10, 50, 90), unit="": " · ".join(plain(r[f"{col}_p{k}{unit}"]) for k in ks)                                             # noqa: E731
                sel = [f for f in faces if f["population"] == pop and side in ("all", f["orient_bin"])]
                bare = [F(f["A_GB_um2"]) for f in sel if not f["bond_ids"]]
                share = ["N/A", "N/A"] if pop == "boundary" or not sel else [Text.percent(len(bare), len(sel)), Text.percent(sum(bare, F(0)), sum(F(f["A_GB_um2"]) for f in sel))]
                for piece in (f"제작압 {a['P_fab_MPa']} MPa 침대의 구동압 {a['P_op_MPa']} MPa 유지 끝", f"결합망의 입계 면 ({'안쪽 면' if pop == 'inner' else '경계 낀 면'} · {name_of[side]}) 에서",
                              f"전 면 {a['n_face']} 개 (결합 없는 면의 φ = 0) {num(a, 'phi')} (수 기준) · {num(a, 'phi_aw')} (넓이 가중) / 결합 있는 면 {b['n_face']} 개 {num(b, 'phi')} (수 기준) · {num(b, 'phi_aw')} (넓이 가중)",
                              f" · 결합 없는 면 = 수 {share[0]} · 넓이 {share[1]} · ", f"σ_face 중앙 = 전 면 {num(a, 'sigma_face', (50,), '_MPa')} (수 기준) · {num(a, 'sigma_face_aw', (50,), '_MPa')} (넓이 가중) / 결합 있는 면 "
                              f"{num(b, 'sigma_face', (50,), '_MPa')} (수 기준) · {num(b, 'sigma_face_aw', (50,), '_MPa')} (넓이 가중) MPa", f"(W {a['W_Jm2']} J/m²", f"누적 파단 {a['n_break_cum_since_S3']} / S3 결합 {a['n_bond_S3']} ",
                              f"(시드 {a['seed']} · 반경 규칙 {'a_c' if a['a_b_rule'] == 'a_c' else '0.25 µm 고정'} · 계수 구간 = 로그 2 % · {a['labels'].replace(';', ' · ')}).  {Text.LIMIT}"):
                    self.assertIn(piece, line, name)
                self.assertNotIn("구간 파단", line)             # the interval pair stays inside (PA7-09)
                n += 1
        self.assertEqual(n, 71 * 8)

    def test_PA06_every_label_reaches_both_files(self):
        _runs, pack = packaged()
        seen = set()
        for name in [x for x in pack.files if x.endswith("__faces.csv")]:
            faces, table = read_csv(pack.files[name])[1], read_csv(pack.files[name.replace("__faces", "__table")])[1]
            self.assertEqual(len({r["labels"] for r in faces + table}), 1)
            for r in faces + table:
                self.assertEqual((r["area_basis"], r["W_basis"], r["bonding_fraction_basis"], r["limit_statement"]),
                                 ("GB_face_S3_Laguerre", "crystalline_GB_upper_bound_Xie2024", "all_contacts_bonded_upper_bound", Text.LIMIT))
                self.assertIn(r["pressure_history"], ("MDR", "G-O 대리"))
                self.assertIn(r["omitted_repulsion_class"], ("none", "qualified", "pure_bond_network"))
            seen |= set(faces[0]["labels"].split(";"))
            self.assertTrue(faces[0]["labels"].startswith("출력 (예비)"))
        for _name, text in wb.LABELS:                          # every label of the list is on at least one file, and nothing else is
            hit = {x for x in seen if re.match(re.escape(text).replace(re.escape("{n}"), "(?:[1-9][0-9]*|qualified|pure_bond_network)") + r"\Z", x)}
            self.assertTrue(hit, text)
            seen -= hit
        self.assertEqual(seen, set())
        at = lambda name: read_csv(pack.files[name])[1][0]["labels"]                               # noqa: E731
        self.assertIn("전단 쪽은 확인 안 됨", at("P100_s307_W0.28_main__hold_2p5__table.csv"))
        self.assertIn("압력 · 제하 이력 없음 · 요청 ③ 미충족", at("P400_s419_W0.28_main__hold_3p0__faces.csv"))
        self.assertIn("넓이 0 인 면 1 개를 뺐다", at("P400_s409_W0.56_main__hold_3p0__faces.csv"))
        self.assertEqual(at("P100_s313_W0.28_main__hold_2p5__faces.csv"), "출력 (예비);반발력을 뺀 결합망 값 (ρ 등급 qualified);" + WIDE.format(1) + ";결합이 둘 이상인 면 1 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽);" + NO_FACE.format(1))

    def test_A101_every_required_column_and_the_sentence(self):
        need = ("omitted_repulsion_class", "force_source", "force_sign_test", "pressure_history", "n_excluded_source", "n_excluded_geom",
                "frac_excluded_geom_S3", "frac_excluded_geom_S4_increment", "exclusion_reasons", "n_break_cum_since_S3", "n_bond_S3", "s4_settled",
                "s4_wcheck", "s4_wcheck_components", "a_b_rule", "W_basis", "bonding_fraction_basis", "limit_statement", "handover", "face_list_ref", "labels", "n_bed_GO", "area_basis")
        _runs, pack = packaged()
        table, faces = [read_csv(pack.files[f"P100_s311_W0.28_main__hold_2p5__{x}.csv"]) for x in ("table", "faces")]
        for (cols, rows), more in ((table, need), (faces, ("P_fab_MPa", "pressure_history", "omitted_repulsion_class", "area_basis", "labels", "W_basis", "bonding_fraction_basis", "limit_statement"))):
            self.assertEqual({k for row in rows for k in more if not row[k]}, set())
        self.assertEqual((wb.LIMIT_STATEMENT, len(table[1]), len(faces[1])), (Text.LIMIT, 16, 15))
        self.refuse("column_missing", wb._csv, ("seed", "arm"), [{"seed": "1", "arm": ""}])
        self.refuse("column_missing", wb._csv, ("seed",), [{"seed": None}])
        for bad in ("a,b", 'a"b', "a\nb", "a\rb"):
            self.refuse("bad_cell", wb._csv, ("seed", "arm"), [{"seed": bad, "arm": "x"}])
        self.assertEqual(wb._csv(("seed", "bond_ids"), [{"seed": "1"}]), b"seed,bond_ids\n1,\n")
        blank = {"bond_ids", "a_req_um", "a_used_um", "F_rc_nN", "q_flags", "qa_flags", "dist_na_reason", "na_reason", "exclusion_reasons", "reasons", "reason_counts",
                 "faces_file", "faces_sha256", "table_file", "table_sha256", "sentences_file", "sentences_sha256"}
        for cols in (wb.COPY_COLUMNS, wb.TABLE_COLUMNS, wb.OUT_TABLE_COLUMNS, wb.VERDICT_COLUMNS, wb.INSIDE_VERDICT_COLUMNS):
            for c in cols:                                     # a blank cell is refused in every column that has no meaning for it
                row = dict(dict.fromkeys(cols, "x"), **{c: ""})
                if c in blank:
                    wb._csv(cols, [row])
                else:
                    self.refuse("column_missing", wb._csv, cols, [row])

    def test_hash_is_the_hash_of_that_very_copy(self):
        _runs, pack = packaged()
        name = "P100_s311_W0.28_main__hold_2p5__faces.csv"
        blob = pack.files[name]
        self.assertEqual(pack.files[name.replace("__faces", "__table")].decode("utf-8").count(f"{name}:sha256={hashlib.sha256(blob).hexdigest()}"), 16)
        self.refuse("face_list_hash_mismatch", wb.read_face_copy, blob.replace(b"inner", b"Inner", 1), hashlib.sha256(blob).hexdigest())
        self.assertNotIn(b"\r", b"".join(pack.files.values()) + pack.inside)

    def test_the_copy_alone_gives_the_same_numbers(self):
        _runs, pack = packaged()
        for name in ("P010_s211_W0.11_main__hold_3p0", "P100_s307_W0.28_main__hold_2p5", "P400_s409_W0.56_main__hold_3p0", "P400_s419_W0.11_comp_fixed025__hold_3p0"):
            blob = pack.files[f"{name}__faces.csv"]
            back = wb.read_face_copy(blob, hashlib.sha256(blob).hexdigest())
            for row in read_csv(pack.files[f"{name}__table.csv"])[1]:
                again = wb.distribution_row(back, row["orient_bin"], row["population"], row["rows"])
                self.assertEqual({c: row[c] for c in again}, again)
            self.assertEqual(len(back), 15)

    def test_C101_shortened_bond_list_or_edited_value_is_refused(self):
        _runs, pack = packaged()
        text = pack.files["P100_s311_W0.28_main__hold_2p5__faces.csv"].decode("utf-8")
        line = next(x for x in text.split("\n") if ",31;32," in x)
        cells = dict(zip(wb.COPY_COLUMNS, line.split(",")))
        self.assertEqual([len(cells[k].split(";")) for k in ("bond_ids", "a_req_um", "a_used_um", "F_rc_nN")], [2] * 4)
        for old, new, why in ((cells["F_rc_nN"], cells["F_rc_nN"].split(";")[0], "bond_list_collapsed"), (",31;32,", ",31,", "bond_list_collapsed"), (",2,2,0,bonded", ",3,2,0,bonded", "bond_list_collapsed"),
                              ("," + cells["sigma_face_MPa"] + ",", ",1.5,", "face_value_mismatch"), ("," + cells["phi_f"] + ",", ",1.5,", "face_value_mismatch"),
                              ("," + cells["G_face_Jm2"] + ",", ",1.5,", "face_value_mismatch"), (",bonded,31;32", ",broken,31;32", "face_value_mismatch"), (",nz_lt_0.5,", ",nz_ge_0.866,", "face_value_mismatch")):
            self.assertEqual(line.count(old), 1, old)
            data = text.replace(line, line.replace(old, new)).encode("utf-8")
            self.refuse(why, wb.read_face_copy, data, hashlib.sha256(data).hexdigest())

    def test_PA07_the_reader_misses_no_line(self):
        _runs, pack = packaged()
        lines = pack.files["P100_s311_W0.28_main__hold_2p5__faces.csv"].decode("utf-8").split("\n")
        read = lambda rows: wb.read_face_copy(*(lambda b: (b, hashlib.sha256(b).hexdigest()))("\n".join(rows).encode("utf-8")))                          # noqa: E731
        self.assertEqual(len(read(lines)), 15)
        for m in range(1, 16):
            self.refuse("face_list_open", read, lines[:m] + lines[m + 1:])
            self.refuse("face_list_duplicate", read, lines[:m + 1] + lines[m:])
        self.assertEqual(read([lines[0]] + lines[1:-1][::-1] + [""]), read(lines)[::-1])           # the order of the lines says nothing
        for bad in (lines[:-1], [x + "\r" for x in lines[:-1]] + [""], ["\ufeff" + lines[0]] + lines[1:], lines[1:], [lines[0].replace("n_x,n_y", "n_y,n_x")] + lines[1:], lines[:3] + [lines[3] + ",1"] + lines[4:], lines[:3] + [""] + lines[3:]):
            self.refuse("face_list_columns", read, bad)

    def test_C103_an_area_keeps_its_digits_through_the_file(self):
        _runs, pack = packaged()
        rows = read_csv(pack.files["P100_s311_W0.28_main__hold_2p5__faces.csv"])[1]
        faces = {str(f.face_id): f for f in campaign()[RUN].faces}
        self.assertTrue(any(len(r["A_GB_um2"].replace("0.", "")) >= 16 for r in rows))
        for r in rows:
            f = faces[r["face_id"]]
            self.assertEqual((float(r["A_GB_um2"]), r["n_z"]), (float(f.A_GB_um2), f.n[2]))

    def test_PA15_ordinary_double_arithmetic_differs_only_in_the_last_digit(self):
        _runs, pack = packaged()
        worst, differ, n = 0.0, 0, 0
        for name in [x for x in pack.files if x.endswith("__faces.csv")]:
            for r in read_csv(pack.files[name])[1]:
                if not r["bond_ids"]:
                    continue
                A, W = float(r["A_GB_um2"]), float(r["W_Jm2"])
                a = [float(x) for x in r["a_used_um"].split(";")]
                phi = sum(math.pi * x * x for x in a) / A
                for mine, written in ((phi, r["phi_f"]), (sum(float(x) for x in r["F_rc_nN"].split(";")) / 1000 / A, r["sigma_face_MPa"]), (W * phi, r["G_face_Jm2"])):
                    worst, differ, n = max(worst, abs(mine / float(written) - 1)), differ + (repr(mine) != written), n + 1
        self.assertGreater(differ, n // 10)                    # so a reader must not ask for equal text …
        self.assertLess(worst, 1e-14)                          # … and 1e-12 is a safe allowance

    def test_A102_order_and_names_of_faces_do_not_matter(self):
        run = campaign()[RUN]
        want = wb.package(PLAN, [run], TESTS)
        self.assertEqual(wb.package(PLAN, [run._replace(faces=run.faces[::-1], bonds=run.bonds[::-1], particles=run.particles[::-1], breaks=run.breaks[::-1])], TESTS), want)
        other = from_the_area_tool(run, (f._replace(face_id=1000 - 7 * k) for k, f in enumerate(run.faces)))
        got = wb.package(PLAN, [other], TESTS)
        name = "P100_s311_W0.28_main__hold_2p5__table.csv"
        self.assertEqual([{c: v for c, v in r.items() if c != "face_list_ref"} for r in read_csv(got.files[name])[1]], [{c: v for c, v in r.items() if c != "face_list_ref"} for r in read_csv(want.files[name])[1]])

    def test_the_numbers_of_the_particles_do_not_matter(self):
        """Numbered the other way round (9 - p) the cells at the plates come first.  A pair is still written i < j, so its normal turns round too."""
        other = lambda r: from_the_area_tool(r, (f._replace(i=9 - f.j, j=9 - f.i, n=tuple(wb.canon(-float(x)) for x in f.n)) for f in r.faces))._replace(                    # noqa: E731
            particles=tuple(p._replace(pid=9 - p.pid) for p in r.particles), bonds=tuple(b._replace(i=9 - b.j, j=9 - b.i) for b in r.bonds))
        want, got = (wb.package(PLAN, runs, TESTS).files for runs in (list(two_beds().values()), [other(r) for r in two_beds().values()]))
        self.assertEqual((sorted(want), len(want)), (sorted(got), 49))
        ours = {"i", "j", "n_x", "n_y", "n_z", "face_list_ref", "faces_sha256", "table_sha256"}
        for name in want:
            if name.endswith(".txt"):
                self.assertEqual(want[name], got[name])
            else:
                a, b = ([{c: v for c, v in r.items() if c not in ours} for r in read_csv(x[name])[1]] for x in (want, got))
                self.assertEqual(a, b, name)
        runs = two_beds()                                      # a bond at a plate does not enlarge the scale of the W check, whichever end is at the plate
        for W, x in (("0.28", 1.0), ("0.56", 1.02)):
            k = ("main",) + BED + (W,)
            force = runs[k].holds["hold_3p0"].forces
            runs[k] = with_hold(runs[k], "hold_3p0", forces={**force, 34: (wb.canon(5.0 * x),) + force[34][1:], 36: ("900.0",) + force[36][1:]})
        for change in (lambda r: r, other):
            got = {c.key + (c.state,): c.verdict for c in wb.decide(PLAN, [change(r) for r in runs.values()], TESTS)}
            self.assertEqual({got[c] for c in cells_of(*WHOLE_BED)}, {"HOLD"})

    def test_A202_three_W_runs_share_one_bond_list(self):
        runs = campaign()
        same = {wb.bond_list_sha256(runs["main", "100", "311", W].bonds) for W in ("0.11", "0.28", "0.56")}
        self.assertEqual(len(same), 1)
        self.assertEqual(len(same | {wb.bond_list_sha256(runs[k].bonds) for k in (("main", "100", "313", "0.11"), ("comp_fixed025", "100", "311", "0.11"))}), 3)

    def test_same_files_from_floats_and_from_text(self):
        run = campaign()[RUN]
        f = lambda t: tuple(float(x) for x in t)               # noqa: E731
        loose = run._replace(faces=tuple(x._replace(A_GB_um2=float(x.A_GB_um2), d_um=float(x.d_um), n=f(x.n), c=f(x.c)) for x in run.faces),
                             bonds=tuple(b._replace(a_req_um=float(b.a_req_um), a_used_um=float(b.a_used_um), F_rc_nN=float(b.F_rc_nN)) for b in run.bonds),
                             holds={s: h._replace(records=tuple((k, float(p), float(v)) for k, p, v in h.records), forces={b: f(v) for b, v in h.forces.items()}) for s, h in run.holds.items()})
        self.assertEqual(wb.package(PLAN, [loose], TESTS), wb.package(PLAN, [run], TESTS))
        long = lambda t: format(Decimal(t), "f") + "0"         # noqa: E731
        padded = run._replace(faces=tuple(x._replace(A_GB_um2=long(x.A_GB_um2), n=tuple(map(long, x.n)), c=tuple(map(long, x.c))) for x in run.faces))
        self.assertNotEqual(padded, run)
        self.assertEqual(wb.package(PLAN, [padded], TESTS), wb.package(PLAN, [run], TESTS))                # one number, one text, one hash


class TestV71(Case):
    """The fifteen findings of the two reviews of v7 (R4V7C = Codex, R4V7A = Antigravity): their counterexamples, and the values next to them."""
    maxDiff = None
    TEN = ("10", "211")                                        # the bed of Codex's probe

    def bed(self, **changes):
        """The four runs of one bed; changes = {W or 'comp': run → run}."""
        runs = {k: r for k, r in campaign().items() if k[1:3] == self.TEN}
        for who, change in changes.items():
            k = next(k for k in runs if (k[0] != "main" if who == "comp" else k[0] == "main" and k[3] == who.replace("W", "0.")))
            runs[k] = change(runs[k])
        return runs

    def verdicts(self, runs, plan=PLAN):
        """{(arm, W, hold): (verdict, reasons)} of the runs that are there, and how many files leave."""
        pack = wb.package(plan, list(runs.values()) if isinstance(runs, dict) else runs, TESTS)
        lines = [x for x in read_csv(pack.files["verdicts.csv"])[1] if x["reasons"] != "run_missing"]
        return {(x["arm"], x["W_Jm2"], x["state"]): (x["verdict"], x["reasons"]) for x in lines}, len(pack.files) - 1

    @staticmethod
    def inside(pack):
        """The lines of the verdict list that stays inside (a module without one: the list that leaves)."""
        return read_csv(getattr(pack, "inside_verdicts", pack.files["verdicts.csv"]))[1]

    # ── R4V7C-P101 ──
    def test_V71C101_an_excess_is_an_excess_whatever_else_is_missing(self):
        """Inner bonds 1, 2 (D = 0.80008), boundary bonds 3, 4: the allowed difference is 0.0040004.  Component by component, and whichever other components a run lacks.

        A component is there for every bond of a run or for none (V72C101), so 'missing' is a whole component; a run that has it for some bonds only never comes this far."""
        allowed = F("0.80008") / 200
        for k, comp in enumerate(wb.COMPONENTS):
            force = lambda *c: {b: tuple(v if m == k else F(1) for m in range(4)) for b, v in enumerate(c, 1)}                        # noqa: E731
            x = force(F("0.80008"), F("0.5"), F("0.9"), F("0.7"))
            for note, diff in (("same", F(0)), ("half the allowance", allowed / 2), ("exactly the allowance", allowed), ("just above", allowed + F(1, 10 ** 12)), ("ten times", 10 * allowed)):
                over = diff > allowed
                lack = lambda run, gone: {b: tuple(None if m in gone else v for m, v in enumerate(row)) for b, row in run.items()}              # noqa: E731
                for n in range(4):
                    for gone in itertools.combinations([m for m in range(4) if m != k], n):             # the other components that one of the runs, or both, could not read at all
                        for sign in (1, -1):
                            y = force(F("0.80008"), F("0.5"), F("0.9") + sign * diff, F("0.7"))
                            for a, b in ((lack(x, gone), y), (x, lack(y, gone)), (lack(x, gone), lack(y, gone))):
                                got = wb.compare_pair(a, b, [1, 2])
                                self.assertEqual((got[comp], {c for c in got if got[c] == "na"}), ("exceed" if over else "pass", {wb.COMPONENTS[m] for m in gone}), (comp, note, gone))
                                self.assertEqual(wb.compare_pair(b, a, [1, 2]), got)
                y = force(F("0.80008"), F("0.5"), F("0.9") + diff, F("0.7"))
                for a, b in ((lack(x, (k,)), y), (x, lack(y, (k,))), (lack(x, (k,)), lack(y, (k,)))):    # the component itself is not there: it is not compared
                    self.assertEqual(wb.compare_pair(a, b, [1, 2])[comp], "na", (comp, note))
            zero = force(F(0), F(0), F(1), F(1))
            self.assertEqual(wb.compare_pair(zero, force(F(0), F(0), F(2), F(1)), [1, 2])[comp], "na")                                    # no scale at all

    def test_V71C101_the_bed_is_held_when_another_bond_could_not_be_read(self):
        """Codex's table: W 0.28 against 0.56 in the 2.5 hold, F_s of boundary bond 36 changed, F_s of boundary bond 37 read or not.
        A dump with F_s for all bonds but one is damaged (V72C101): the bed is held whatever 36 shows."""
        def fs(b36, lost):
            def change(r):
                f = dict(r.holds["hold_2p5"].forces)
                f[36] = f[36][:1] + (b36,) + f[36][2:]
                if lost:
                    f[37] = f[37][:1] + (None,) + f[37][2:]
                return with_hold(r, "hold_2p5", forces=f)
            return change
        for b36, over in (("0.9", False), ("0.9040004", False), ("0.904000401", True), ("1.0", True)):
            for lost in (False, True):
                got, n = self.verdicts(self.bed(W56=fs(b36, lost)))
                want = {("HOLD", "wcheck_tech_hold"), ("HOLD", "wcheck_tech_hold;input_defect")} if lost else {("HOLD", "wcheck_fail")} if over else {("GO", "")}
                self.assertEqual((set(got.values()), len(got), n), (want, 8, 24 if want == {("GO", "")} else 0), (b36, lost))

    def test_V71C101_a_run_that_lacks_a_normal_force_still_shows_its_excess(self):
        """A run without any normal force (or one whose dump has a bond nobody made) is held for itself and is nobody's partner; what it shows beyond doubt in another component holds the bed all the same."""
        def change(b36, gone=()):
            def f(r):
                f = {b: (None,) + v[1:] for b, v in r.holds["hold_2p5"].forces.items() if b not in gone}
                return with_hold(r, "hold_2p5", forces={**f, 36: f[36][:1] + (b36,) + f[36][2:]})
            return f
        mine = ("main", "0.56", "hold_2p5")
        got, n = self.verdicts(self.bed(W56=change("1.0")))    # the rows are there, no normal force could be read
        self.assertEqual((got[mine], n), (("HOLD", "wcheck_fail;survivor_dump_fault"), 0))
        self.assertEqual({v for k, v in got.items() if k != mine}, {("HOLD", "wcheck_fail")})
        got, n = self.verdicts(self.bed(W56=change("0.9")))    # no excess: only its own cell stays
        self.assertEqual(({k: v for k, v in got.items() if v[0] != "GO"}, n), ({mine: ("HOLD", "survivor_dump_fault")}, 21))
        for b36 in ("1.0", "0.9"):                             # a row is not there: more likely broken than unread, so there is no pair and no `fail` (PA71_07)
            got, n = self.verdicts(self.bed(W56=change(b36, (37,))))
            self.assertEqual((got[mine], n), (("HOLD", "wcheck_tech_hold;survivor_dump_fault"), 0))
            self.assertEqual({v for k, v in got.items() if k != mine}, {("HOLD", "wcheck_tech_hold")})

        def stranger(b36):
            """Bond 77, which nobody made, stands in the dump of the 2.5 hold."""
            def f(r):
                f = r.holds["hold_2p5"].forces
                return with_hold(r, "hold_2p5", forces={**f, 36: f[36][:1] + (b36,) + f[36][2:], 77: ("1.0",) * 4})
            return f
        got, n = self.verdicts(self.bed(W56=stranger("1.0")))
        self.assertEqual(({v for k, v in got.items() if k != mine}, got[mine], n), ({("HOLD", "wcheck_fail")}, ("HOLD", "wcheck_fail;survivor_dump_fault"), 0))
        got, n = self.verdicts(self.bed(W56=stranger("0.9")))
        self.assertEqual(({k: v for k, v in got.items() if v[0] != "GO"}, n), ({mine: ("HOLD", "survivor_dump_fault")}, 21))
        nothing = lambda r: with_hold(r, "hold_2p5", forces={b: (None,) * 4 for b in r.holds["hold_2p5"].forces})                          # noqa: E731   no number at all: nothing is compared, nothing is beyond doubt
        got, _n = self.verdicts(self.bed(W56=nothing))
        self.assertEqual({k: v for k, v in got.items() if v[0] != "GO"}, {mine: ("HOLD", "survivor_dump_fault")})

    # ── R4V7C-P303 ──
    def test_V71C303_a_failure_names_what_exceeded_and_what_was_not_compared(self):
        P = lambda *s: dict(zip(wb.COMPONENTS, s))             # noqa: E731
        self.assertEqual(wb.wcheck_status([P("exceed", "na", "pass", "pass")]), ("fail", "exceed:Fn;na:Fs"))
        self.assertEqual(wb.wcheck_status([P("pass", "exceed", "pass", "exceed"), P("exceed", "pass", "pass", "na")]), ("fail", "exceed:Fn;exceed:Fs;exceed:taut;na:taut"))
        self.assertEqual(wb.wcheck_status([P("pass", "exceed", "pass", "pass")]), ("fail", "exceed:Fs"))

        def change(r):                                         # 2.5: taut not read anywhere · 3.0: F_n of a boundary bond is off
            r = with_hold(r, "hold_2p5", forces={b: v[:3] + (None,) for b, v in r.holds["hold_2p5"].forces.items()})
            f = r.holds["hold_3p0"].forces
            return with_hold(r, "hold_3p0", forces={**f, 36: ("99.0",) + f[36][1:]})
        rows = read_csv(wb.package(PLAN, list(self.bed(W56=change).values()), TESTS).inside)[1]
        got = {(x["s4_wcheck"], x["s4_wcheck_components"]) for x in rows if x["state"] != "S3"}
        self.assertEqual(got, {("fail", "exceed:Fn;na:taut")})  # the bed fails as a whole, so all its cells carry the same two lists; normal_only does not stand next to fail

    # ── R4V7C-P102 ──
    def test_V71C102_a_small_share_is_not_written_as_nothing(self):
        for part, whole, want in ((1, 5001, "0.0200 %"), (1, 2112, "0.0473 %"), (0, 2112, "0 %"), (2112, 2112, "100 %"), (1, 2, "50.0 %"), (2, 3, "66.7 %"), (31, 36, "86.1 %"), (1, 20, "5.00 %"),
                                  (1, 10 ** 9, "0.000000100 %"), (2111, 2112, "99.95 %"), (5001, 5002, "99.98 %"), (9994, 10000, "99.9 %"), (9996, 100000, "10.0 %"),
                                  (49, 400, "12.2 %"), (247, 2000, "12.4 %"), (F("0.12250000000001"), 1, "12.3 %"), (F("0.12249999999999"), 1, "12.2 %"),                                       # ties go to the even digit, and only true ties
                                  (F("0.124499999"), 1, "12.4 %"), (F("0.00000000012345"), F("0.1"), "0.000000123 %")):
            self.assertEqual((wb._percent(F(part), F(whole)), Text.percent(part, whole)), (want, want), (part, whole))
        rng = random.Random(102)
        for _ in range(3000):
            whole = rng.randint(1, 10 ** rng.randint(1, 12))
            part = rng.choice((rng.randint(0, whole), min(whole, rng.randint(0, 9)), max(0, whole - rng.randint(0, 9))))
            text = wb._percent(F(part), F(whole))
            self.assertEqual(text, Text.percent(part, whole), (part, whole))
            self.assertEqual((text == "0 %", text == "100 %", float(text[:-2]) == 0), (part == 0, part == whole, part == 0), (part, whole))

    def test_V71C102_the_sentence_of_the_bed_with_a_sliver_of_an_unbonded_face(self):
        """Codex: the pore face 1-2 is shrunk to 0.00001 um2 along a closed path, so the cells stay closed: 1 of 2 faces, 1/5001 of the area."""
        def shrink(r):
            faces = {(f.i, f.j): f for f in r.faces}
            f = faces[1, 2]
            delta = [(0.00001 - float(f.A_GB_um2)) * float(x) for x in f.n]
            faces[1, 2] = f._replace(A_GB_um2="1e-05")
            for ij, sign in (((2, 6), 1), ((6, 8), 1), ((5, 8), -1), ((1, 5), -1)):
                f = faces[ij]
                v = [float(f.A_GB_um2) * float(x) + sign * y for x, y in zip(f.n, delta)]
                a = math.sqrt(math.fsum(x * x for x in v))
                faces[ij] = f._replace(A_GB_um2=wb.canon(a), n=tuple(wb.canon(x / a) for x in v))
            return from_the_area_tool(r, faces.values())
        for change, want in ((lambda r: r, "수 50.0 % · 넓이 86.1 %"), (shrink, "수 50.0 % · 넓이 0.0200 %")):
            pack = wb.package(PLAN, [change(r) for r in self.bed().values()], TESTS)
            self.assertEqual(len(pack.files), 25)
            line = pack.files["P010_s211_W0.56_main__hold_2p5__sentences.txt"].decode("utf-8").split("\n")[1]
            self.assertIn("(안쪽 면 · |n_z| ≥ 0.866)", line)
            self.assertIn(f" · 결합 없는 면 = {want} · ", line)
            self.assertIn("(결합 없는 면의 φ = 0)", line)       # what is 0 is the bond share of those faces, not their number
            self.assertNotIn("결합 없는 면 = 0", line)

    # ── R4V7C-P103 ──
    def test_V71C103_when_a_bond_broke_does_not_show_outside(self):
        """Same survivors at the end of 3.0, but broken before or after the end of 2.5; 2.5 is held.  Every file that leaves is the same, the verdict list too."""
        lost = lambda f: {b: (None,) + v[1:] for b, v in f.items()}                                   # noqa: E731
        for key, gone in ((("comp_fixed025",) + self.TEN + ("0.11",), (34, 35)), (("main",) + self.TEN + ("0.11",), (31, 33, 36)), (("main",) + self.TEN + ("0.28",), (31, 32, 34))):
            inputs = {k: r for k, r in campaign().items() if k[1:3] == self.TEN}
            base = inputs[key]
            force = inputs[("main",) + self.TEN + ("0.56",)].holds["hold_2p5"].forces           # a run that lost no bond: the values its W partners have too
            for cause in ("no normal force", "another step", "no dump"):
                outs, counts = [], []
                for early in [(e,) * len(gone) for e in (False, True)] + [tuple(b == x for b in gone) for x in gone]:          # none, all, or one of them in the 2.5 interval, the others in the 3.0 interval
                    when = {b: 9000 + b if e else 20000 + b for b, e in zip(gone, early)}
                    alive2 = {b: v for b, v in force.items() if when.get(b, 10 ** 9) > END["hold_2p5"]}
                    r = base._replace(breaks=tuple(when.items()))
                    r = with_hold(r, "hold_3p0", forces={b: v for b, v in force.items() if b not in gone})
                    r = with_hold(r, "hold_2p5", forces=lost(alive2), **{"another step": dict(dump_step=15300), "no dump": dict(dump_sha256=None)}.get(cause, {}))
                    pack = wb.package(PLAN, list({**inputs, key: r}.values()), TESTS)
                    mine = {x["state"]: x["verdict"] for x in read_csv(pack.files["verdicts.csv"])[1] if (x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"]) == key}
                    self.assertEqual(mine, {"hold_2p5": "HOLD" if cause == "no normal force" else "N/A", "hold_3p0": "GO"})
                    outs.append(pack.files)
                    counts.append(next(x["reason_counts"] for x in self.inside(pack) if (x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"], x["state"]) == key + ("hold_2p5",)))
                self.assertEqual({name for o in outs for name in o if o[name] != outs[0][name]}, set(), (key, cause))
                self.assertEqual({tuple(o) for o in outs}, {tuple(outs[0])})
                self.assertEqual(len(set(counts)) > 1, cause == "no normal force", (key, counts))                  # the list that stays inside still says how many

    def test_V71C103_the_verdict_list_has_reasons_and_no_counts(self):
        self.assertEqual(wb.VERDICT_COLUMNS, ("run_id", "arm", "P_fab_MPa", "seed", "W_Jm2", "state", "P_op_MPa", "verdict", "reasons", "n_bed_GO",
                                              "faces_file", "faces_sha256", "table_file", "table_sha256", "sentences_file", "sentences_sha256"))
        self.assertEqual(set(wb.INSIDE_VERDICT_COLUMNS) - set(wb.VERDICT_COLUMNS), {"reason_counts", "n_bond_S3_list", "n_bond_S3_on_face"})
        many = campaign()[RUN]
        many = with_hold(many._replace(bonds=tuple(b._replace(a_req_um={31: "0.6", 33: None, 34: "nan"}.get(b.bond_id, b.a_req_um)) for b in many.bonds), S3_dump_sha256=None), "hold_3p0", records=many.holds["hold_3p0"].records[:-1])
        pack = wb.package(PLAN, [many, campaign()[RUN]._replace(arm="D3")], TESTS)
        cols, lines = read_csv(pack.files["verdicts.csv"])
        self.assertEqual((tuple(cols), list(pack.files)), (wb.VERDICT_COLUMNS, ["verdicts.csv"]))
        known = {name for name, _k, _t in wb.REASONS}
        for x in lines:
            self.assertLessEqual(set(x["reasons"].split(";")), known)                              # a reason of the table, never a detail, a step or a number
            self.assertEqual([x[c] for c in wb.VERDICT_COLUMNS[10:]], [""] * 6)
        self.assertEqual({x["reasons"] for x in lines if x["run_id"] == "P100_s311_W0.28_main"}, {"no_S3_reference_dump;ac_source_invalid", "S4_not_settled;no_S3_reference_dump;ac_source_invalid"})
        inside = pack.inside_verdicts.decode("utf-8")
        self.assertIn("ac_source_invalid/ac_ge_R:1;ac_source_invalid/ac_missing:1;ac_source_invalid/ac_nonfinite:1", inside)
        self.assertNotIn(b"ac_missing", pack.files["verdicts.csv"])
        for pack in (pack, packaged()[1]):                     # the list that stays says the same as the one that leaves, line by line and with the same files, plus the three columns
            cols, lines = read_csv(pack.inside_verdicts)
            self.assertEqual((tuple(cols), [{c: x[c] for c in wb.VERDICT_COLUMNS} for x in lines]), (wb.INSIDE_VERDICT_COLUMNS, read_csv(pack.files["verdicts.csv"])[1]))

    # ── R4V7C-P201 ──
    def test_V71C201_the_list_of_bonds_is_what_can_be_empty(self):
        """Codex: only bond 38 is left (at a plate, and its pair has no face): the list has one bond, no face carries any.  Without it the list is empty."""
        def only(ids):
            def change(r):
                bonds = tuple(b._replace(a_used_um=b.a_req_um, F_rc_nN=Text.F_rc(b.a_req_um, r.W_Jm2)) for b in r.bonds if b.bond_id in ids)
                return r._replace(bonds=bonds, breaks=(), holds={s: h._replace(forces={38: ("1.5", "0.4", "0.02", "0.01")} if ids else {}) for s, h in r.holds.items()})
            return change
        for ids, comp, main, counts in (((38,), ("GO", ""), ("N/A", "wcheck_normal_na"), ("1", "0")), ((), ("N/A", "no_S3_bond"), ("N/A", "no_S3_bond"), ("0", "0"))):
            runs = {k: only(ids)(r) for k, r in self.bed().items()}
            got, n = self.verdicts(runs)
            self.assertEqual(({v for k, v in got.items() if k[0] == "main"}, {v for k, v in got.items() if k[0] != "main"}, n), ({main}, {comp}, 6 if ids else 0))
            inside = self.inside(wb.package(PLAN, list(runs.values()), TESTS))
            self.assertEqual({(x["n_bond_S3_list"], x["n_bond_S3_on_face"]) for x in inside if x["reasons"] != "run_missing"}, {counts})
        inside = self.inside(packaged()[1])                    # the ordinary bed: 8 bonds, 7 of them on a face; with the zero-area pair 9 and 7
        self.assertEqual({(x["n_bond_S3_list"], x["n_bond_S3_on_face"]) for x in inside}, {("8", "7"), ("9", "7")})

    # ── R4V7C-P202 ──
    def test_V71C202_the_first_records_are_expected_where_the_stage_begins(self):
        def expect(state, rows, want, note):
            got = {k[2]: v for k, v in self.verdicts({RUN: with_hold(campaign()[RUN], state, records=rows)})[0].items()}
            self.assertEqual(got, want, note)
        lost, after = ("N/A", "S4_not_settled"), ("N/A", "prior_hold_unsettled")
        for state in wb.HOLDS:
            rows = campaign()[RUN].holds[state].records
            want = dict(zip(wb.HOLDS, (lost, after) if state == "hold_2p5" else (("GO", ""), lost)))
            expect(state, rows, dict.fromkeys(wb.HOLDS, ("GO", "")), "all records")
            for cut, note in ((rows[1:], "first record"), (rows[2:], "first two"), (rows[:1] + rows[2:], "second record"), (rows[next(m for m, r in enumerate(rows) if float(r[1]) > float(wb.P_OP_MPA[state]) * 0.99):], "the whole ramp")):
                expect(state, cut, want, (state, note))
        good = records("hold_2p5")                             # 5100, 5200, 5300 (ramp), 5400 = first in the band … 15400
        self.assertEqual(wb.settle(good, "2.5", 5000), (15400, []))
        for start in (5100, 5000):                             # the record of the very step where the stage before ended is allowed, 100 steps later as well
            self.assertEqual(wb.settle(good, "2.5", start)[1], [], start)
        for start in (4999, 4900, 0):                          # one step more than the period: a record is missing in front
            self.assertEqual(wb.settle(good, "2.5", start)[1], ["(ㄱ)"], start)
        early = ((5100, "2.5", "2.5"),) + good[1:]             # Codex: in the band at 5100, so the hold ends at 15100, not where the dump was taken
        self.assertEqual((wb.settle(early, "2.5", 5000), wb.settle(early[1:], "2.5", 5000)), ((15100, ["(ㄱ)"]), (15400, ["(ㄱ)"])))

    # ── R4V7C-P203 · R4V7A-P203 ──
    @staticmethod
    def grid():
        """Codex: 3 x 3 x 4 particles, periodic in x and y, plates below and above.  → (run, plan, the ids of three unbonded faces that form a closed ring)."""
        pid = lambda x, y, z: 1 + x + 3 * y + 9 * z            # noqa: E731
        faces, bonds, ring, particles = [], [], [], []
        F_rc = Text.F_rc("0.25", "0.11")
        for x, y, z in itertools.product(range(3), range(3), range(4)):
            particles.append(wb.Particle(pid(x, y, z), "0.5", z in (0, 3)))
            for axis in range(3 if z < 3 else 2):
                to = [x, y, z]
                to[axis] += 1
                u, v = pid(x, y, z), pid(to[0] % 3, to[1] % 3, to[2])
                n = tuple(wb.canon((1 if u < v else -1) if k == axis else 0) for k in range(3))
                at = tuple(wb.canon(str(Decimal("0.475") * (2 * c + 1 + (k == axis)))) for k, c in enumerate((x, y, z)))
                faces.append(wb.RawFace(len(faces) + 1, min(u, v), max(u, v), "0.9025", "0.95", n, at))
                if axis == 0 and y == 0 and z == 1:
                    ring.append(faces[-1].face_id)
                elif (axis, x, y, z) != (0, 0, 0, 2):
                    bonds.append(wb.RawBond(len(bonds) + 1, min(u, v), max(u, v), "0.25", "0.25", F_rc))
        run = campaign()["comp_fixed025", "10", "211", "0.11"]
        holds = {s: h._replace(forces={b.bond_id: ("1.0",) * 4 for b in bonds}) for s, h in run.holds.items()}
        run = from_the_area_tool(run._replace(particles=tuple(particles), bonds=tuple(bonds), breaks=(), holds=holds), faces)
        return run, PLAN._replace(n_particles=len(particles)), ring

    def test_V71C203_a_ring_of_faces_that_cancel_is_missed_by_its_count(self):
        run, plan, ring = self.grid()
        name = "P010_s211_W0.11_comp_fixed025__hold_2p5"

        def look(r):
            got = {(c.state, c.verdict): {k: dict(v) for k, v in c.why.items()} for c in wb.decide(plan, [r], TESTS) if c.checked}
            self.assertEqual(len({str(v) for v in got.values()}), 1)
            return {v for _s, v in got}, next(iter(got.values()))
        self.assertEqual(look(run), ({"GO"}, {}))
        less = lambda ids: tuple(f for f in run.faces if f.face_id not in ids)                       # noqa: E731
        cells = {p.pid: p.boundary for p in run.particles}
        self.assertEqual([len(wb.open_cells(cells, [(f.i, f.j, f.A_GB_um2, f.n) for f in less(ids)])) for ids in ((), ring[:1], ring[:2], ring)], [0, 2, 2, 0])          # closed again without the ring
        for ids, closed in ((ring, {}), (ring[:1], {"open_cell": 2}), (ring[:2], {"open_cell": 2})):
            self.assertEqual(look(run._replace(faces=less(ids))), ({"HOLD"}, {"face_list_open": {**closed, "original_count": len(ids), "original_sha256": 1}}), len(ids))
        for note, mark, why in (("not written down", None, {"original_missing": 1}), ("of another bed", campaign()[RUN].face_list, {"original_count": 84, "original_sha256": 1}), ("only the count", (99, None), {"original_missing": 1}),
                                ("not a count", (True, run.face_list[1]), {"original_missing": 1}), ("one count off", (98, run.face_list[1]), {"original_count": 1}), ("another fingerprint", (99, "0" * 64), {"original_sha256": 1})):
            self.assertEqual(look(run._replace(face_list=mark)), ({"HOLD"}, {"face_list_open": why}), note)
        swap = tuple(f._replace(face_id=1000) if f.face_id == ring[0] else f for f in run.faces)      # the number is right, one id is not
        self.assertEqual(look(run._replace(faces=swap)), ({"HOLD"}, {"face_list_open": {"original_sha256": 1}}))
        self.assertEqual(look(run._replace(faces=run.faces[::-1])), ({"GO"}, {}))                     # the order of the list says nothing
        # the file that leaves: the digest of the verdict list and the face count of the table each miss the ring; the file alone cannot
        files = wb.package(plan, [run], TESTS).files
        digest = next(x["faces_sha256"] for x in read_csv(files["verdicts.csv"])[1] if x["faces_file"] == f"{name}__faces.csv")
        n_face = sum(int(x["n_face"]) for x in read_csv(files[f"{name}__table.csv"])[1] if (x["orient_bin"], x["rows"]) == ("all", "all_faces"))
        lines = files[f"{name}__faces.csv"].decode("utf-8").split("\n")
        self.assertEqual((n_face, len(wb.read_face_copy(files[f"{name}__faces.csv"], digest, n_face))), (99, 99))
        cut = "\n".join(x for x in lines if x.split(",")[8:9] not in [[str(i)] for i in ring]).encode("utf-8")
        again = hashlib.sha256(cut).hexdigest()
        self.refuse("face_list_hash_mismatch", wb.read_face_copy, cut, digest)
        self.refuse("face_list_count", wb.read_face_copy, cut, again, n_face)
        self.assertEqual(len(wb.read_face_copy(cut, again)), 96)                                      # stated as a limit in the text

    def test_V71C203_the_fingerprint_is_of_the_values_not_of_their_spelling(self):
        faces = campaign()[RUN].faces
        self.assertEqual((len(faces), wb.face_list_sha256(faces)), Text.face_list(faces))
        long = lambda t: format(Decimal(t), "f") + "0"         # noqa: E731
        again = [f._replace(A_GB_um2=long(f.A_GB_um2), d_um=float(f.d_um), n=tuple(map(long, f.n))) for f in faces[::-1]]
        self.assertEqual(wb.face_list_sha256(again), wb.face_list_sha256(faces))
        others = [faces[1:] + (faces[0]._replace(**{k: v}),) for k, v in (("face_id", 100), ("i", 0), ("j", 9), ("A_GB_um2", "0.3"), ("d_um", "1.13"), ("n", ("0.0", "0.0", "1.0")), ("c", ("0.0", "0.0", "0.0")))]
        self.assertEqual(len({wb.face_list_sha256(x) for x in [faces, faces[1:]] + others}), 9)

    def eight(self):
        """Antigravity: inner particle 1 touches only particles at the plates (2 to 8), eleven faces, one bond."""
        h = math.sqrt(3.0) / 2.0
        given = ((1, 2, 1, 0, 0), (1, 3, -0.5, h, 0), (1, 4, -0.5, -h, 0), (1, 5, 0, 0, 1), (1, 6, 0, 0, -1), (2, 3, 0.5, -h, 0), (2, 4, 0.5, h, 0), (5, 6, 1, 0, 0), (5, 7, -1, 0, 0), (6, 8, 1, 0, 0), (7, 8, -1, 0, 0))
        faces = [wb.RawFace(100 + k, i, j, "1.0", "0.95" if (i, j) == (1, 2) else "1.1", tuple(map(wb.canon, n)), ("0.0", "0.0", "0.0")) for k, (i, j, *n) in enumerate(given)]
        run = campaign()[RUN]
        run = run._replace(particles=tuple(wb.Particle(p, "0.5", p > 1) for p in range(1, 9)), bonds=(wb.RawBond(1, 1, 2, "0.1", "0.1", Text.F_rc("0.1", "0.28")),), breaks=(),
                           holds={s: h_._replace(forces={1: ("2.0", "0.1", "0.01", "0.01")}) for s, h_ in run.holds.items()})
        return from_the_area_tool(run, faces)

    def test_V71A203_three_ways_to_spoil_a_copy(self):
        """An inner cell hidden behind boundary cells loses a face; a negative number of broken bonds; a normal of length 2 (area halved)."""
        name = "P100_s311_W0.28_main__hold_2p5"
        _runs, pack = packaged()
        text = pack.files[f"{name}__faces.csv"].decode("utf-8")
        rows = [dict(zip(wb.COPY_COLUMNS, x.split(","))) for x in text.split("\n")[1:-1]]
        two, bare = next(r for r in rows if r["bond_ids"] == "31;32"), next(r for r in rows if not r["bond_ids"])

        def read(*changed, drop=()):
            """The copy with these rows changed (row, {column: text}), under a fresh digest."""
            new = [dict(r, **next((c for x, c in changed if x is r), {})) for r in rows if r not in drop]
            data = "\n".join([",".join(wb.COPY_COLUMNS)] + [",".join(r[c] for c in wb.COPY_COLUMNS) for r in new] + [""]).encode("utf-8")
            return wb.read_face_copy(data, hashlib.sha256(data).hexdigest())
        self.assertEqual(len(read()), 15)
        self.refuse("face_row_range", read, (two, dict(n_bond_S3="1", n_broken_cum="-1")))
        half = dict(A_GB_um2=wb.canon(float(bare["A_GB_um2"]) / 2), **{c: wb.canon(2 * float(bare[c])) for c in ("n_x", "n_y", "n_z")})
        self.refuse("normal_not_unit", read, (bare, half))
        flat = next(r for r in rows if r["orient_bin"] == "nz_lt_0.5")
        self.refuse("face_list_open", read, (flat, dict(n_x="1.0", n_y="0.0", n_z="1e-06")))               # |n|^2 - 1 = 1e-12 exactly: still a unit vector (the cells no longer close with it)
        self.refuse("normal_not_unit", read, (flat, dict(n_x="1.0", n_y="0.0", n_z="1.00001e-06")))
        for change in (dict(n_alive="2.0"), dict(n_alive="+2"), dict(n_alive=" 2"), dict(n_alive="\uff12"), dict(n_bond_S3="2_"), dict(face_id="0"), dict(face_id="-104"), dict(face_id="1_04"), dict(i="0"), dict(i=two["j"]), dict(i=two["j"], j=two["i"]),
                       dict(bond_ids="0;32"), dict(bond_ids="-1;32"), dict(bond_ids="x;32")):
            self.refuse("face_row_range", read, (two, change))
        other = next(r for r in rows if r["bond_ids"] and ";" not in r["bond_ids"])
        self.refuse("bond_id_twice", read, (other, dict(bond_ids="31")))                                    # one bond on two faces
        for c in ("run_id", "arm", "P_fab_MPa", "seed", "a_b_rule", "state", "P_op_MPa", "pressure_history", "omitted_repulsion_class", "area_basis", "n_bed_GO", "labels", "W_basis", "bonding_fraction_basis", "limit_statement"):
            self.refuse("face_list_mixed", read, (bare, {c: "hold_3p0" if c == "state" else "x"}))           # a line of another cell
        self.refuse("face_list_mixed", read, (bare, dict(W_Jm2="0.56")))
        self.refuse("face_list_open", read, drop=rows)                                                      # a header and nothing else

        whole = campaign()[RUN]                                # the same edge where the run is read
        for z, want in (("1e-06", {"face_list_open"}), ("1.00001e-06", {"input_defect"})):
            tilted = from_the_area_tool(whole, (whole.faces[0]._replace(n=("1.0", "0.0", z)),) + whole.faces[1:])
            self.assertEqual({k for c in wb.decide(PLAN, [tilted], TESTS) if c.checked for k in c.why}, want, z)

        run = self.eight()                                     # the hidden inner cell: the digest of the verdict list and the face count of the table each see it
        files = wb.package(PLAN, [run], TESTS).files
        blob = files[f"{name}__faces.csv"]
        digest = next(x["faces_sha256"] for x in read_csv(files["verdicts.csv"])[1] if x["faces_file"] == f"{name}__faces.csv")
        n_face = sum(int(x["n_face"]) for x in read_csv(files[f"{name}__table.csv"])[1] if (x["orient_bin"], x["rows"]) == ("all", "all_faces"))
        self.assertEqual((n_face, len(wb.read_face_copy(blob, digest, n_face))), (11, 11))
        lines = blob.decode("utf-8").split("\n")
        cut = "\n".join(x for x in lines if x.split(",")[8:11] != ["103", "1", "5"]).encode("utf-8")
        self.refuse("face_list_hash_mismatch", wb.read_face_copy, cut, digest)
        self.refuse("face_list_count", wb.read_face_copy, cut, hashlib.sha256(cut).hexdigest(), n_face)
        self.assertEqual(len(wb.read_face_copy(cut, hashlib.sha256(cut).hexdigest())), 10)                  # the file alone cannot show it: stated as a limit in the text
        self.assertEqual({k: d for c in wb.decide(PLAN, [run._replace(faces=tuple(f for f in run.faces if f.face_id != 103))], TESTS) if c.checked for k, d in c.why.items()},
                         {"face_list_open": {"open_cell": 1, "original_count": 1, "original_sha256": 1}})          # with the list of the particles at hand the open cell is seen

    # ── R4V7C-P204 ──
    def test_V71C204_the_cut_share_is_never_above_one(self):
        seen, plain = [], 0
        for pack in (packaged()[1], clean_package()):
            for name in [x for x in pack.files if x.endswith("__table.csv")]:
                faces = read_csv(pack.files[name.replace("__table", "__faces")])[1]
                for r in read_csv(pack.files[name])[1]:
                    if r["phi_area_total_cap1"] == "N/A":
                        continue
                    use = [f for f in faces if f["population"] == r["population"] and r["orient_bin"] in ("all", f["orient_bin"]) and (r["rows"] == "all_faces" or f["bond_ids"])]
                    cap, whole = float(r["phi_area_total_cap1"]), float(r["phi_area_total"])
                    self.assertTrue(cap <= 1 and cap <= whole, (name, r["orient_bin"], r["rows"]))
                    if not any(float(f["phi_f"]) > 1 for f in use):            # nothing to cut: the two columns are the same text, so a difference always means that a face was cut
                        self.assertEqual(r["phi_area_total_cap1"], r["phi_area_total"], (name, r["orient_bin"], r["rows"]))
                        plain += 1
                    seen.append(all(float(f["phi_f"]) > 1 for f in use))
                    if seen[-1]:                               # every disk is wider than its face: exactly 1, and the uncut share is above it
                        self.assertEqual((r["phi_area_total_cap1"], whole > 1, r["n_face_phi_gt1"]), ("1.0", True, str(len(use))))
        self.assertGreater(min(sum(seen), plain), 20)
        f = lambda k, A: wb.Face(k, k, k + 1, A, ("0.0", "0.0", "1.0"), ("0.0", "0.0", "0.0"), "inner", "bonded")                   # noqa: E731
        run = make_run()._replace(faces=(f(1, "0.25"), f(2, "0.11"), f(3, "0.05")), bonds=tuple(wb.Bond(k, k, "0.3", "0.3", wb.critical_force_nN("0.3", "0.11")) for k in (1, 2, 3)))
        row = wb.distribution_row(wb.face_records(run, "S3"), "all", "inner", "all_faces")
        edge = make_run()._replace(faces=(f(1, "1.2566370614359172e-07"), f(2, "0.9")), bonds=tuple(wb.Bond(k, k, "0.0002", "0.0002", wb.critical_force_nN("0.0002", "0.11")) for k in (1, 2)))
        recs = wb.face_records(edge, "S3")
        one = wb.distribution_row(recs, "all", "inner", "all_faces")
        self.assertEqual((recs[0].phi, one["n_face_phi_gt1"], one["phi_area_total"], one["phi_area_total_cap1"]), (1.0, "0") + ("2.792526413280685e-07",) * 2)          # phi exactly 1 is not cut (cutting would write ...684e-07)
        self.assertEqual((row["phi_area_total_cap1"], round(float(row["phi_area_total"]), 6), round(float(row["phi_p90"]), 6)), ("1.0", round(3 * math.pi * 0.09 / 0.41, 6), round(math.pi * 0.09 / 0.05, 6)))          # Codex: 0.25 + 0.11 + 0.05 gave 1.0000000000000002; φ itself is not cut

    # ── R4V7A-P201 ──
    def test_V71A201_a_bad_id_holds_its_run_and_nothing_stops(self):
        """Twice the same bond id, a bond id of -1 (both from Antigravity), and other things that are not a number of a particle, a face or a bond."""
        runs = {k: campaign()[k] for k in (RUN, ("main",) + self.TEN + ("0.28",))}                    # the run of the trial and a run of another bed at another pressure
        neighbour = {n: b for n, b in wb.package(PLAN, list(runs.values()), TESTS).files.items() if "_s211_" in n}
        self.assertEqual(len(neighbour), 6)
        run = runs[RUN]

        def rename(old, new):
            """Bond `old` is called `new` everywhere in this run."""
            it = lambda b: new if b == old else b              # noqa: E731
            return run._replace(bonds=tuple(b._replace(bond_id=it(b.bond_id)) for b in run.bonds), breaks=tuple((it(b), s) for b, s in run.breaks),
                                holds={s: h._replace(forces={it(b): v for b, v in h.forces.items()}) for s, h in run.holds.items()})
        first = lambda box, **c: run._replace(**{box: (getattr(run, box)[0]._replace(**c),) + getattr(run, box)[1:]})                   # noqa: E731
        lost_one = lambda r: with_hold(with_hold(r._replace(breaks=((32, 9000),)), "hold_2p5", forces={b: v for b, v in r.holds["hold_2p5"].forces.items() if b != 32}),                 # noqa: E731
                                       "hold_3p0", forces={b: v for b, v in r.holds["hold_3p0"].forces.items() if b != 32})
        cases = [("one bond id twice", first("bonds", bond_id=32), "bond_pair"), ("the same bond twice", run._replace(bonds=run.bonds + run.bonds[:1]), "bond_pair")]
        cases += [(f"bond id {x!r}", rename(31, x), "bond_id") for x in (-1, 0, True, "31", 31.5, None)]
        cases += [("bond id -1 next to a broken one", lost_one(rename(31, -1)), "bond_id")]
        cases += [(f"face id {x!r}", first("faces", face_id=x), "face_id") for x in (-1, 0, True, "101", None, ())]
        cases += [(f"particle id {x!r} in a face", first("faces", i=x), "face_id") for x in (True, 1.0, "1")]
        cases += [(f"particle id {x!r} in a bond", first("bonds", i=x), "bond_id") for x in (True, 1.0, "1")]
        cases += [(f"second particle id {x!r} in a {box[:-1]}", first(box, j=x), f"{box[:-1]}_id") for box in ("faces", "bonds") for x in (float(getattr(run, box)[0].j), str(getattr(run, box)[0].j), None, ())]
        cases += [(f"particle id {x!r}", first("particles", pid=x), "particle") for x in (True, 0, -1, "1", None)]
        for note, bad, name in cases:
            pack = wb.package(PLAN, list({**runs, RUN: bad}.values()), TESTS)                       # does not raise
            inside = {(x["run_id"], x["state"]): x for x in self.inside(pack)}
            for s in wb.HOLDS:
                x = inside["P100_s311_W0.28_main", s]
                self.assertEqual((x["verdict"], x["faces_file"]), ("HOLD", ""), note)
                self.assertIn(f"input_defect/{name}:", x["reason_counts"], note)
                self.assertNotIn("Error", x["reason_counts"], note)                                         # the reason has its name, not that of an exception
            self.assertEqual({n for n in neighbour if pack.files.get(n) != neighbour[n]}, set(), note)      # the other bed leaves as it did
            if name != "particle":                             # and no table is made of what is left of the list, not even inside
                self.assertNotIn("P100_s311_W0.28_main", {x["run_id"] for x in read_csv(pack.inside)[1]}, note)
        more = self.bed(W28=lambda r: r._replace(bonds=r.bonds + (r.bonds[0]._replace(bond_id=-1),)))          # one bond more than the runs of the other W, and its id is bad: the lists are not the same list
        got, n = self.verdicts(more)
        self.assertEqual((got, n), ({k: ("HOLD", "wcheck_tech_hold;input_defect" if k[1] == "0.28" else "wcheck_tech_hold") for k in self.verdicts(self.bed())[0]}, 0))
        for odd in ({"arm": ["main"]}, {"seed": {}}, {"W_Jm2": []}, {"P_fab_MPa": ""}, {"arm": None}, {"seed": 311}):       # a name that is no name: one line without a file, and the planned cell has no run
            pack = wb.package(PLAN, list({**runs, RUN: run._replace(**odd)}.values()), TESTS)
            lines = read_csv(pack.files["verdicts.csv"])[1]
            self.assertEqual(([x["reasons"] for x in lines[72:]], {x["reasons"] for x in lines[:72] if x["run_id"] == "P100_s311_W0.28_main"}), (["not_in_plan"] * 2, {"run_missing"}), odd)
            self.assertEqual({n for n in neighbour if pack.files.get(n) != neighbour[n]}, set())

    # ── R4V7A-P202 ──
    def test_V71A202_the_setup_of_the_comparison_arm(self):
        exe, mpi, dt = campaign()[RUN].setup
        every = {("main", W, s): ("GO", "") for W in ("0.11", "0.28", "0.56") for s in wb.HOLDS}
        held = {**every, **{("comp_fixed025", "0.11", s): ("HOLD", "wcheck_tech_hold") for s in wb.HOLDS}}
        good = {**every, **{("comp_fixed025", "0.11", s): ("GO", "") for s in wb.HOLDS}}
        for note, setup, want in (("the same", (exe, mpi, dt), good), ("another spelling of dt", (exe, mpi, "0.000025"), good), ("its own dt: its own bond network", (exe, mpi, "1e-05"), good),
                                  ("absent", None, held), ("garbage", ("BAD", -1, "nan"), held), ("no executable", ("", mpi, dt), held), ("no split", (exe, None, dt), held), ("no dt", (exe, mpi, None), held), ("dt 0", (exe, mpi, "0.0"), held),
                                  ("True is not a number of processes", (exe, True, dt), held), ("another executable", (sha("another"), mpi, dt), held), ("another split", (exe, 16, dt), held)):
            got, n = self.verdicts(self.bed(comp=lambda r: r._replace(setup=setup)))
            self.assertEqual((got, n), (want, 24 if want is good else 18), note)
        pack = wb.package(PLAN, list(self.bed(comp=lambda r: r._replace(setup=(sha("another"), 16, None))).values()), TESTS)
        self.assertEqual({x["reason_counts"] for x in self.inside(pack) if x["run_id"] == "P010_s211_W0.11_comp_fixed025"}, {";".join(f"wcheck_tech_hold/comparison_{x}:1" for x in ("dt", "executable", "mpi"))})
        one = {k: r._replace(setup=(exe, True, dt)) for k, r in self.bed().items()}
        self.assertEqual(self.verdicts(one), ({k: ("HOLD", "wcheck_tech_hold") for k in good}, 0))                 # True == 1, but it is not 1
        same = {k: r._replace(setup=(exe, 1, dt)) for k, r in self.bed().items()}
        self.assertEqual(self.verdicts(same), (good, 24))
        less = lambda r: r._replace(bonds=tuple(b for b in r.bonds if b.bond_id != 32), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 32}) for s, h in r.holds.items()})          # noqa: E731
        alone = {k: less(r) for k, r in self.bed().items() if k[0] != "main"}                                      # no main run to compare with: the form is still looked at (one bond per pair: see PA71_10)
        self.assertEqual([self.verdicts({k: r._replace(setup=x) for k, r in alone.items()})[1] for x in ((exe, 16, dt), None)], [6, 0])
        if np is not None:                                     # a whole number of numpy is a whole number
            self.assertEqual(self.verdicts({k: r._replace(setup=(exe, np.int64(8), dt)) for k, r in self.bed().items()}), (good, 24))

    # ── R4V7A-P204 ──
    def test_V71A204_the_sentences_carry_the_two_conditions(self):
        """Values of the bond network without the repulsion that was left out; faces whose bonds are wider than the face."""
        def out(rho, radius):
            def change(r):
                req = [wb.canon(float(radius) * 1.01) if b.bond_id == 32 else radius for b in r.bonds]
                r = r._replace(bonds=tuple(b._replace(a_req_um=q, a_used_um=u, F_rc_nN=Text.F_rc(u, "0.11")) for b, q, u in zip(r.bonds, req, Text.bins(req))), breaks=(),
                               holds={s: h._replace(rho_class=rho, forces={b.bond_id: ("1.0",) * 4 for b in r.bonds}) for s, h in r.holds.items()})
                return r
            files = wb.package(PLAN, [change(self.bed()["main", "10", "211", "0.11"])], TESTS).files
            table, faces = [read_csv(files[f"P010_s211_W0.11_main__hold_3p0__{x}.csv"])[1] for x in ("table", "faces")]
            return files["P010_s211_W0.11_main__hold_3p0__sentences.txt"].decode("utf-8").split("\n")[:-1], table, faces
        for rho in wb.RHO_CLASSES:
            for radius in ("0.05", "0.25", "0.4"):
                lines, table, faces = out(rho, radius)
                wide = sum(float(f["phi_f"]) > 1 for f in faces)
                self.assertEqual((wide > 0, any(float(f["phi_f"]) > 1 and f["population"] == "boundary" for f in faces)), (radius != "0.05", radius == "0.4"))           # among the inner faces only, then at the plates too
                self.assertEqual(sum(int(r["n_face_phi_gt1"]) for r in table if (r["orient_bin"], r["rows"]) == ("all", "all_faces")), wide)
                for word, on in ((f"반발력을 뺀 결합망 값 (ρ 등급 {rho})", rho != "none"), ("반발력을 뺀", rho != "none"), (WIDE.format(wide), wide > 0), ("φ > 1", wide > 0)):
                    self.assertEqual({word in x for x in lines} | {word in r["labels"] for r in table + faces}, {on}, (rho, radius, word))
        cell = next(c for c in wb.decide(PLAN, [self.bed()["main", "10", "211", "0.11"]], TESTS) if c.checked)
        recs = [r._replace(phi=0.5) for r in wb.face_records(cell.checked.run, cell.state)]
        labels = lambda x: [y for y in wb.cell_labels(cell, [recs[0]._replace(phi=x)] + recs[1:]) if y.startswith("φ > 1")]                   # noqa: E731
        self.assertEqual((labels(1.0), labels(1.0000000000000002)), ([], [WIDE.format(1)]))                     # exactly 1 is not above 1

    # ── R4V7A-P301 ──
    def test_V71A301_minus_zero_tiny_numbers_and_the_written_NA(self):
        for x in (-0.0, 0.0, "-0.0", "0", -0):
            for q in (wb.area_quantiles([x, 1.0], [1, 9], (10,))[10], wb.count_quantiles([x, 1.0], (10,))[10]):
                self.assertEqual((q.value, math.copysign(1.0, q.value), q.exact), (0.0, 1.0, 0))
        for tiny in (1e-305, "1e-305", 5e-324, -1e-301, 1e301):                                     # one range for text and for floats
            self.refuse("out_of_range", wb.area_quantiles, [tiny, 1.0], [1, 99], (90,))
            self.refuse("out_of_range", wb.count_quantiles, [1.0, 1.0, tiny], (10,))
        self.assertEqual(wb.count_quantiles([1e-300, 9e300], (10, 90))[10].value, 1e-300)
        _runs, pack = packaged()
        n = 0
        for name in [x for x in pack.files if x.endswith("__sentences.txt")]:
            text = pack.files[name].decode("utf-8")
            self.assertNotIn("N/A %", text)
            n += text.count("결합 없는 면 = 수 N/A · 넓이 N/A · ")
        self.assertEqual(n, 71 * 4)                            # the four lines of the boundary faces
        # only a bond without a face broke: 0 in every row, 1 in the run; the label says that it speaks of the run
        run = campaign()[RUN]._replace(breaks=((38, 9000),))
        for s in wb.HOLDS:
            run = with_hold(run, s, forces={b: v for b, v in run.holds[s].forces.items() if b != 38})
        lines = wb.package(PLAN, [run], TESTS).files["P100_s311_W0.28_main__hold_2p5__sentences.txt"].decode("utf-8").split("\n")
        self.assertIn("S3 뒤 누적 파단 0 / S3 결합 5 ", lines[0])
        self.assertIn("생존 결합 한정 (런 전체 S3 뒤 파단 1 건)", lines[0])

    # ── the same bytes on every Python version (asked by the session) ──
    def test_V71_no_float_goes_through_the_built_in_sum(self):
        """sum() of floats rounds differently from Python 3.12 on.  Exact numbers and math.fsum do not."""
        def strict(xs, start=0):
            xs = list(xs)
            self.assertFalse(any(isinstance(x, float) for x in xs + [start]))
            return sum(xs, start)
        with mock.patch.object(wb, "sum", strict, create=True):
            self.assertEqual(wb.package(PLAN, list(mixed_campaign().values()), TESTS), packaged()[1])

    ALL_FILES = "58f91212e436f403b276d7afc011615e811ef801d6db5e5bbed98030468e64c3"

    def test_V71_the_217_files_have_the_same_bytes_on_every_python(self):
        """The whole plan from the same input: one digest over the names and bytes of all files that leave.  Every version that runs this test has to find it."""
        files = clean_package().files
        whole = hashlib.sha256(b"".join(k.encode("utf-8") + b"\0" + files[k] for k in sorted(files))).hexdigest()
        self.assertEqual((len(files), whole), (217, self.ALL_FILES))


class TestPA71(Cells):
    """The attack on v7.1 (PA71-01 … 13): faulty input that still left as GO, and the values next to it that have to stay."""
    maxDiff = None
    COMP, OTHER = WHOLE_BED[3], WHOLE_BED[2]                   # the comparison run of the bed · W 0.56, the only unbroken partner of RUN (W 0.28)
    NEXT = ("100", "313")                                      # the neighbour bed of `two_beds`

    # ── one change of one run ──
    @staticmethod
    def forces(state, f):
        """The whole force table of that hold, rewritten (if a change before this one left a table)."""
        return lambda r: with_hold(r, state, forces=f(dict(r.holds[state].forces))) if isinstance(r.holds[state].forces, dict) else r

    @classmethod
    def force(cls, state, bond, k, value):
        """One component of one bond in the dump of that hold."""
        return cls.forces(state, lambda f: {**f, bond: tuple(value if m == k else x for m, x in enumerate(f[bond]))} if bond in f else f)

    @staticmethod
    def bonds(f):
        """The bond list rewritten; radii of the rule and forces follow, a new bond gets the force of the one it was copied from."""
        def change(r):
            bonds, copied = f(r.bonds)
            used = Text.bins([b.a_req_um for b in bonds])
            r = r._replace(bonds=tuple(b._replace(a_used_um=u, F_rc_nN=Text.F_rc(u, r.W_Jm2)) for b, u in zip(bonds, used)))
            for s, h in r.holds.items():
                r = with_hold(r, s, forces={b.bond_id: h.forces[copied.get(b.bond_id, b.bond_id)] for b in bonds if copied.get(b.bond_id, b.bond_id) in h.forces})
            return r
        return change

    def bed_wide(self, off="1.4"):
        """Faults that hold all eight cells of the bed on their own: {name: (change of one main run, the reason)}.  off = the wrong F_s (the same one in both runs would be no difference)."""
        exe, mpi, dt = campaign()[RUN].setup
        near = lambda r: r._replace(bonds=tuple(b._replace(a_req_um=repr(float(b.a_req_um) * (1 + 1e-15))) if b.bond_id == 34 else b for b in r.bonds))         # noqa: E731
        return {"excess at 2.5": (self.force("hold_2p5", 36, 1, off), "wcheck_fail"), "excess at 3.0": (self.force("hold_3p0", 36, 1, off), "wcheck_fail"),
                "not finite at 3.0": (self.force("hold_3p0", 34, 0, "nan"), "wcheck_tech_hold"), "another executable": (lambda r: r._replace(setup=(sha("another"), mpi, dt)), "wcheck_tech_hold"),
                "another bond list": (near, "wcheck_tech_hold")}

    def not_compared(self, s):
        """A dump that is there, and whose forces nobody can compare: {name: (change, the detail in the list that stays inside)}."""
        rows = lambda f: self.forces(s, f)                     # noqa: E731
        return {**{f"{n} at {s}": x for n, x in {
                "a row cut short": (rows(lambda f: {**f, 37: ("1.5", "0.4", "0.02")}), "force_row"), "a row too long": (rows(lambda f: {**f, 37: ("1.0",) * 5}), "force_row"), "a row that is one number": (rows(lambda f: {**f, 37: 1.0}), "force_row"),
                "a row that is one text": (rows(lambda f: {**f, 37: "1234"}), "force_row"), "a row by names": (rows(lambda f: {**f, 37: {0: "1.5", 1: "0.4", 2: "0.02", 3: "0.01"}}), "force_row"), "no table": (lambda r: with_hold(r, s, forces=None), "forces_not_a_table"), "a list": (lambda r: with_hold(r, s, forces=[1, 2]), "forces_not_a_table"),
                "a record of two numbers": (lambda r: with_hold(r, s, records=r.holds[s].records[:50] + (r.holds[s].records[50][:2],) + r.holds[s].records[51:]), "ValueError"), "no records": (lambda r: with_hold(r, s, records=None), "TypeError")}.items()},
                "S3 step missing": (lambda r: r._replace(S3_step=None), "S3_step"), "a radius missing": (lambda r: r._replace(particles=r.particles[:7] + (r.particles[7]._replace(R_um=None),)), "particle"),
                "a particle missing": (lambda r: r._replace(particles=r.particles[:7]), "particle_count"), "a source nobody knows": (lambda r: r._replace(force_source="by_hand"), "unknown_force_source"),
                "a bond of an unknown particle": (lambda r: r._replace(bonds=r.bonds[:7] + (r.bonds[7]._replace(j=9),)), "bond_pair"), "the events are not a list": (lambda r: r._replace(breaks=None), "TypeError")}

    OWN = {"an event before S3": lambda r: r._replace(breaks=r.breaks + ((37, 4000),)), "an event of an unknown bond": lambda r: r._replace(breaks=r.breaks + ((77, 9000),)),
           "an event that is not a pair": lambda r: r._replace(breaks=r.breaks + (36,)), "an event of three numbers": lambda r: r._replace(breaks=r.breaks + ((37, 9000, 1),)), "an event of bond 37.0": lambda r: r._replace(breaks=r.breaks + ((37.0, 9000),)), "an event of a list": lambda r: r._replace(breaks=r.breaks + (([37], 9000),)), "an event at half a step": lambda r: r._replace(breaks=r.breaks + ((37, 9000.5),)), "an event with a text for its step": lambda r: r._replace(breaks=r.breaks + ((37, "9000"),)),
           "one bond breaks twice": lambda r: r._replace(breaks=((36, 30000), (36, 30100))), "another word for the history": lambda r: r._replace(pressure_history="?")}

    # ── 01 ──
    def test_PA71_01_a_fault_of_the_bed_is_not_lost_by_a_second_defect(self):
        """The bed-wide faults one by one, and with a second defect in the same run or in its partner: all eight cells stay."""
        second = {n: f for s in wb.HOLDS for n, (f, _d) in self.not_compared(s).items()}
        second.update(self.OWN)
        for name, (fault, reason) in self.bed_wide().items():
            runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
            runs[RUN] = fault(runs[RUN])
            for note, change in [("alone", None)] + list(second.items()):
                for who in (RUN, self.OTHER) if change else (RUN,):
                    now = dict(runs)
                    if change:
                        now[who] = change(now[who])
                    cells = {k: v[0] for k, v in self.look(now).items() if k[:4] in now}
                    self.assertEqual({v[0] for v in cells.values()}, {"HOLD"}, (name, note, who[3]))
                    self.assertTrue(all({"wcheck_fail", "wcheck_tech_hold"} & set(v[1]) for v in cells.values()), (name, note, who[3]))
                    if not change or note in self.OWN and name != "an event before S3":                          # nothing hides the fault itself: it is still listed under its own name
                        self.assertTrue(all(reason in v[1] for v in cells.values()), (name, note, who[3]))

    def test_PA71_01_a_dump_that_is_there_but_cannot_be_compared_holds_the_bed(self):
        for s in wb.HOLDS:
            for name, (change, detail) in self.not_compared(s).items():
                for key in (RUN, WHOLE_BED[0]):                # an unbroken run and one that lost bonds: nobody knows what the dump would have shown
                    runs = two_beds()
                    runs[key] = change(runs[key])
                    got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs}
                    self.assertEqual({k for k, v in got.items() if v[0] != "GO"}, set(cells_of(*WHOLE_BED)), (name, key[3]))
                    self.assertTrue(all("wcheck_tech_hold" in got[c][1] for c in cells_of(*WHOLE_BED)), (name, key[3]))
                    self.assertTrue(all(detail in got[c][1]["input_defect"] for c in cells_of(key)), (name, key[3], got[key + (s,)]))
                runs = two_beds()                              # the same in the comparison arm: its own two cells (a particle table that differs says the bed is not one bed: PA71_09)
                runs[self.COMP] = change(runs[self.COMP])
                got = {k: v[0][0] for k, v in self.look(runs).items() if k[:4] in runs}
                self.assertEqual({k for k, v in got.items() if v != "GO"}, set(cells_of(*(WHOLE_BED if "missing" in name and "S3" not in name else (self.COMP,)))), name)

    def test_PA71_01_defects_of_a_run_that_can_be_compared_stay_its_own(self):
        for name, change in self.OWN.items():
            for key in (RUN, self.COMP):
                runs = two_beds()
                runs[key] = change(runs[key])
                got = {k: v[0][0] for k, v in self.look(runs).items() if k[:4] in runs}
                self.assertEqual({k: v for k, v in got.items() if v != "GO"}, dict.fromkeys(cells_of(key), "HOLD"), (name, key))

    def test_PA71_01_runs_whose_settings_nobody_knows_are_not_compared(self):
        """All three main runs lack the time step, and one shows an excess: the bed is held because nothing says that the runs are the same calculation, not because W leaks."""
        runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
        exe, mpi, _dt = runs[RUN].setup
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(setup=(exe, mpi, None))
        runs[RUN] = self.force("hold_2p5", 36, 1, "1.4")(runs[RUN])
        self.assertEqual({k: v[0] for k, v in self.look(runs).items() if k[:4] in runs}, dict.fromkeys(cells_of(*WHOLE_BED), ("HOLD", {"wcheck_tech_hold": {"dt": 1}})))

    def test_PA71_01_one_break_reported_twice(self):
        """The same step twice: the bond did break, and the list has a defect of its own (that run).  Two steps: nobody knows when, so it is no break, and the dump speaks against the bond being alive."""
        dead = WHOLE_BED[0]                                    # 33 broke at 9000, 31 at 20000
        for breaks, n in ((((33, 9000), (33, 9000), (31, 20000)), 1), (((33, 9000), (31, 20000), (33, 9000), (33, 9000)), 2)):
            self.one(breaks, lambda r: r._replace(breaks=breaks), {c: ("HOLD", {"input_defect": {"break_event": n}}) for c in cells_of(dead)}, key=dead)
        self.one("two steps", lambda r: r._replace(breaks=((33, 9000), (33, 9100), (31, 20000))),
                 self.bed_held({"events_against_dump": 2}, {s: {"input_defect": {"break_event": 2}, "bond_missing_in_dump": {"": 1}} for s in wb.HOLDS}, key=dead), key=dead)
        self.one("the same step twice, and an excess in that run: its bond is gone, so it is in no pair", lambda r: self.force("hold_2p5", 36, 1, "1.4")(r)._replace(breaks=((33, 9000), (33, 9000), (31, 20000))),
                 {c: ("HOLD", {"input_defect": {"break_event": 1}}) for c in cells_of(dead)}, key=dead)

    def test_PA71_01_where_the_text_takes_a_run_out_of_the_pairs(self):
        """Five things take a run out of the comparison.  Then an excess is not looked for; what that run says about the whole bed is still counted."""
        two, three = wb.HOLDS
        dead = lambda r: r._replace(breaks=((37, 9000),), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 37}) for s, h in r.holds.items()})          # noqa: E731
        out = {"no dump": (lambda r: with_hold(with_hold(r, two, dump_sha256=None), three, dump_sha256=None), ("N/A", {"no_hold_end_dump"})),
               "a dump of another step": (lambda r: with_hold(with_hold(r, two, dump_step=15300), three, dump_step=25600), ("N/A", {"no_hold_end_dump"})),
               "a bond broke": (dead, ("GO", set())), "the source fails its test": (lambda r: r._replace(force_source="bond_local_force"), ("N/A", {"force_source_unqualified"}))}
        for name, (change, own) in out.items():
            for fault, (f, _reason) in self.bed_wide().items():
                runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
                runs[RUN] = change(f(runs[RUN]))
                got = {k: (v[0][0], set(v[0][1])) for k, v in self.look(runs).items() if k[:4] in runs}
                if fault.startswith("excess"):
                    self.assertEqual({k: v for k, v in got.items() if v != ("GO", set())}, {} if own[0] == "GO" else dict.fromkeys(cells_of(RUN), own), (name, fault))
                else:
                    self.assertTrue(all(v[0] == "HOLD" and "wcheck_tech_hold" in v[1] for v in got.values()), (name, fault))
        runs = {k: r for k, r in campaign().items() if k in WHOLE_BED and k != RUN}                          # the fifth: the run is not there
        self.assertEqual({v[0][0] for k, v in self.look(runs).items() if k[:4] in runs}, {"GO"})

    def test_PA71_01_a_run_given_twice(self):
        clean = {k: r for k, r in campaign().items() if k in WHOLE_BED}
        for name, (fault, reason) in self.bed_wide().items():
            for pair in ((fault(clean[RUN]), clean[RUN]), (clean[RUN], fault(clean[RUN]))):                   # two results of the same run, an old build and a new one
                got = {k: v[0] for k, v in self.look([r for k, r in clean.items() if k != RUN] + list(pair)).items() if k[:4] in clean}
                self.assertEqual({v[0] for v in got.values()}, {"HOLD"}, name)
                self.assertTrue(all("wcheck_tech_hold" in v[1] and (reason in v[1]) for v in got.values()), (name, got[RUN + ("hold_2p5",)]))
                self.assertEqual({k for k, v in got.items() if "duplicate_run" in v[1]}, set(cells_of(RUN)))
                self.assertEqual({d.split("/")[2] for v in got.values() for d in v[1].get("wcheck_fail", {})}, {"W0.28-W0.56"} if reason == "wcheck_fail" else set())        # two results of one run are not a pair
                self.assertEqual({k for k, v in got.items() if "input_defect" in v[1]}, set())               # which of the two is the run is not known: their own reasons are not taken over
        got = {k: v[0] for k, v in self.look(list(clean.values()) + [clean[self.COMP]]).items() if k[:4] in clean}         # the comparison run twice: only its own cells
        self.assertEqual({k: v for k, v in got.items() if v[0] != "GO"}, dict.fromkeys(cells_of(self.COMP), ("HOLD", {"duplicate_run": {"": 2}})))
        pack = wb.package(PLAN, list(campaign().values()) + [clean[RUN]], TESTS)
        self.assertEqual(len(pack.files), 1 + 3 * 64)
        self.assertEqual({x["reason_counts"] for x in read_csv(pack.inside_verdicts)[1] if (x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"]) == RUN}, {"wcheck_tech_hold/duplicate_run:1;duplicate_run:2"})

    def test_PA71_01_the_same_bad_list_in_every_run_does_not_stop_the_count(self):
        """A bond of an unknown particle in all four runs: no inner bonds are known, so nothing can be compared, and nothing breaks off."""
        for name, change in (("unknown particle", dict(j=9)), ("i = j", dict(j=1)), ("one id twice", dict(bond_id=32)), ("an id that is a text", dict(bond_id="31"))):
            runs = two_beds()
            for k in WHOLE_BED:
                runs[k] = runs[k]._replace(bonds=(runs[k].bonds[0]._replace(**change),) + runs[k].bonds[1:])
            got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs}
            self.assertEqual({k for k, v in got.items() if v[0] != "GO"}, set(cells_of(*WHOLE_BED)), name)
            self.assertTrue(all({"input_defect", "wcheck_tech_hold"} <= set(got[c][1]) for c in cells_of(*MAIN_BED)), name)

    def test_PA71_01_all_pairs_of_a_small_set_of_defects(self):
        """Any two defects of the bed together hold at least what each of them holds alone.  Only the text's own five may take an excess away (not tried here)."""
        two, three = wb.HOLDS
        some = {f"{n} · W 0.28": (RUN, f) for n, (f, _r) in self.bed_wide().items()}
        some["excess at 3.0 · W 0.56"] = (self.OTHER, self.bed_wide("2.4")["excess at 3.0"][0])
        some.update({f"{n} · {k[0][:4]} {k[3]}": (k, self.not_compared(s)[n][0]) for k, s, n in ((RUN, two, f"a row cut short at {two}"), (RUN, two, "S3 step missing"), (self.OTHER, three, f"no table at {three}"),
                                                                                                    (self.OTHER, two, "a radius missing"), (self.COMP, two, f"a row cut short at {two}"))})
        some.update({f"{n} · {k[0][:4]} {k[3]}": (k, self.OWN[n]) for k in (RUN, self.COMP) for n in ("an event before S3", "another word for the history")})
        some.update({"a bond is not in the dump": (RUN, self.forces(two, lambda f: {b: v for b, v in f.items() if b != 37})), "text for a number": (self.OTHER, self.force(two, 37, 0, "-")), "a stranger": (RUN, self.forces(three, lambda f: {**f, 77: ("1.0",) * 4})),
                     "a normal force not read": (self.OTHER, self.force(three, 37, 0, None)), "one dump twice": (self.OTHER, lambda r: with_hold(r, two, dump_sha256=campaign()[RUN].holds[two].dump_sha256)),
                     "coefficients": (RUN, lambda r: r._replace(bonds=tuple(b._replace(F_rc_nN="1.0") for b in r.bonds))), "a face missing": (self.COMP, lambda r: r._replace(faces=r.faces[1:]))})
        clean = {k: r for k, r in campaign().items() if k in WHOLE_BED}

        def held(*names):
            runs = dict(clean)
            for n in names:
                k, f = some[n]
                runs[k] = f(runs[k])
            return {k for k, v in self.look(runs).items() if k[:4] in runs and v[0][0] != "GO"}
        alone = {n: held(n) for n in some}
        self.assertTrue(all(alone.values()))
        for a, b in itertools.combinations(some, 2):
            self.assertEqual((alone[a] | alone[b]) - held(a, b), set(), (a, b))

    # ── 02 ──
    def test_PA71_02_one_file_in_two_places(self):
        two, three = wb.HOLDS
        far, shas = ("main", "10", "211", "0.28"), {(k, s): (r.S3_dump_sha256 if s == "S3" else r.holds[s].dump_sha256) for k, r in campaign().items() for s in wb.STATES}

        def put(runs, key, state, value):
            runs[key] = runs[key]._replace(S3_dump_sha256=value) if state == "S3" else with_hold(runs[key], state, dump_sha256=value)
        both = lambda *k: set(cells_of(*k))                    # noqa: E731
        far_bed = {k + (s,) for k in campaign() if k[1:3] == far[1:3] for s in wb.HOLDS}
        for name, a, b, held in (("2.5 of W 0.28 read for W 0.56 as well", (RUN, two), (self.OTHER, two), both(*WHOLE_BED)), ("2.5 read again as 3.0", (RUN, two), (RUN, three), both(*WHOLE_BED)), ("S3 given as 2.5", (RUN, "S3"), (RUN, two), both(*WHOLE_BED)),
                                 ("the comparison run has a dump of the main arm", (WHOLE_BED[0], three), (self.COMP, three), both(*WHOLE_BED)), ("two comparison runs", (self.COMP, two), (("comp_fixed025",) + self.NEXT + ("0.11",), two), {self.COMP + (two,), ("comp_fixed025",) + self.NEXT + ("0.11", two)}),
                                 ("another bed", (RUN, two), (far, three), both(*WHOLE_BED) | far_bed)):
            runs = campaign()
            put(runs, *b, shas[a])
            got = {k: v[0] for k, v in self.look(runs).items()}
            self.assertEqual({k for k, v in got.items() if v[0] != "GO"}, held, name)
            for bed in {k[1:3] for k, _s in (a, b) if k[0] == "main"}:                                         # the bed says how many of its main runs' places are concerned
                self.assertEqual({v[1]["wcheck_tech_hold"].get("same_dump_twice") for c, v in got.items() if c[1:3] == bed}, {sum(k[0] == "main" and k[1:3] == bed for k, _s in (a, b))}, name)
            for (k, s) in (a, b):                              # both places are marked: which of the two is right is not known
                reason, cells = ("no_S3_reference_dump", cells_of(k)) if s == "S3" else ("no_hold_end_dump", [k + (s,)])
                self.assertTrue(all(got[c][1].get(reason) == {"same_dump_twice": 1} for c in cells), (name, k, s))
        # W leaks into the forces, but the dumps of W 0.28 are read for W 0.56 as well: the files would agree with themselves
        runs = campaign()
        for s in wb.HOLDS:
            runs[self.OTHER] = with_hold(runs[self.OTHER], s, forces=campaign()[RUN].holds[s].forces, dump_sha256=shas[RUN, s])
        self.assertEqual({k for k, v in self.look(runs).items() if v[0][0] != "GO"}, both(*WHOLE_BED))
        # honest input: an internal run may share the S3 dump of the main arm · a hash that is not one · runs without any bond (no threshold in their dumps)
        runs = campaign()
        extra = [runs[RUN]._replace(arm="D3"), runs[RUN]._replace(arm="D2")]
        self.assertEqual({v[0][0] for k, v in self.look(list(runs.values()) + extra).items() if k[0] in wb.ARMS}, {"GO"})
        for k in WHOLE_BED:
            runs[k] = runs[k]._replace(bonds=(), breaks=(), S3_dump_sha256=sha("empty"), holds={s: h._replace(forces={}, dump_sha256=sha("empty" + s)) for s, h in runs[k].holds.items()})
        self.assertEqual({k: v for k, v in self.look(runs).items() if v != [("GO", {})]}, {c: [("N/A", {"no_S3_bond": {"": 1}})] for c in cells_of(*WHOLE_BED)})
        runs = campaign()                                      # both hashes are missing: each is its own missing dump, not one file twice
        for k in (RUN, self.OTHER):
            put(runs, k, two, None)
        self.assertEqual({k: v for k, v in self.look(runs).items() if v != [("GO", {})]}, {k + (two,): [("N/A", {"no_hold_end_dump": {"": 1}})] for k in (RUN, self.OTHER)})

    # ── 03 ──
    def test_PA71_03_the_S3_step_is_a_whole_number(self):
        late = lambda r: with_hold(r, "hold_2p5", records=r.holds["hold_2p5"].records[3:])                    # noqa: E731   the first three records are lost
        for bad in (None, float("nan"), float("inf"), -float("inf"), "5000", 5000.0, True, -1, (5000,)):
            for change in (lambda r: r, late):
                self.one(repr(bad), lambda r: change(r)._replace(S3_step=bad), self.bed_held({"forces_not_compared": 2}, {"input_defect": {"S3_step": 1}}))
            comp = {c: ("HOLD", {"input_defect": {"S3_step": 1}}) for c in cells_of(self.COMP)}
            self.one(repr(bad), lambda r: r._replace(S3_step=bad), comp, key=self.COMP)
        self.one("the records are lost, the step is there", late, {RUN + ("hold_2p5",): ("N/A", {"S4_not_settled": {"(ㄱ)": 1}}), RUN + ("hold_3p0",): ("N/A", {"prior_hold_unsettled": {"": 1}})})
        early = lambda r: r._replace(S3_step=0, breaks=tuple((b, s - 5000) for b, s in r.breaks),             # noqa: E731   a run whose S3 is step 0
                                     holds={s: h._replace(records=tuple((x - 5000, p, v) for x, p, v in h.records), dump_step=h.dump_step - 5000) for s, h in r.holds.items()})
        self.one("step 0 is a step", early, {})

    # ── 04 ──
    def test_PA71_04_a_defect_of_the_input_holds_both_holds(self):
        two, three = wb.HOLDS
        for s in wb.HOLDS:
            cases = {"a word nobody knows": (lambda r: with_hold(r, s, rho_class="?"), "unknown_omitted_repulsion_class"),
                     "a text for every twisting moment": (self.forces(s, lambda f: {b: v[:3] + ("abc",) for b, v in f.items()}), "force_not_a_number"),
                     "not finite": (self.force(s, 37, 2, "inf"), "nonfinite_force"), "a row cut short": (self.forces(s, lambda f: {**f, 37: f[37][:2]}), "force_row"), "no table": (lambda r: with_hold(r, s, forces=None), "forces_not_a_table"),
                     "records of the stage before": (lambda r: with_hold(r, s, records=((4000 if s == two else 15000, "0.1", "0.1"),) + r.holds[s].records), "record_order"),
                     "a list for the table": (lambda r: with_hold(r, s, forces=[1, 2]), "forces_not_a_table")}
            for name, (change, detail) in cases.items():       # in the comparison arm nothing of this reaches another run
                runs = two_beds()
                runs[self.COMP] = change(runs[self.COMP])
                got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs and v[0][0] != "GO"}
                n = {"force_not_a_number": len(runs[self.COMP].holds[s].forces or ())}.get(detail, 1)
                self.assertEqual({k: (v[0], v[1]["input_defect"]) for k, v in got.items()}, dict.fromkeys(cells_of(self.COMP), ("HOLD", {detail: n})), (name, s))
                self.assertEqual({n for n in wb.package(PLAN, list(runs.values()), TESTS).files if "P100_s311_W0.11_comp" in n}, set())
            for name, (change, detail) in list(cases.items())[1:5]:                                           # the dump is of another step: nothing is compared, and the list is still not in its form
                runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
                runs[RUN] = with_hold(change(runs[RUN]), s, dump_step=1)
                got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs and v[0][0] != "GO"}
                honest = name == "no table"                    # no dump of the end of the hold and no table: that hold was simply not read
                self.assertEqual(set(got), {RUN + (s,)} if honest else set(cells_of(*WHOLE_BED)) if name == "not finite" else set(cells_of(RUN)), (name, s))
                self.assertEqual({detail in v[1].get("input_defect", {}) for k, v in got.items() if k[:4] == RUN}, {not honest}, (name, s))

    # ── 05 ──
    def test_PA71_05_the_neighbours_say_nothing_about_a_held_run(self):
        """W 0.28 is held for a reason of its own.  Whatever broke in it and when, every file that leaves is the same, letter by letter."""
        full = {s: campaign()[self.OTHER].holds[s].forces for s in wb.HOLDS}
        own = {"coefficients": lambda r: r._replace(bonds=r.bonds[:-1] + (r.bonds[-1]._replace(F_rc_nN="1.0"),)), "history": self.OWN["another word for the history"], "no S3 dump": lambda r: r._replace(S3_dump_sha256=None),
               "an event of an unknown bond": self.OWN["an event of an unknown bond"], "unsettled": lambda r: with_hold(r, "hold_2p5", records=r.holds["hold_2p5"].records[:-1]), "the source fails": lambda r: r._replace(force_source="bond_local_force"),
               "a text for every normal force": self.forces("hold_2p5", lambda f: {b: ("-",) + v[1:] for b, v in f.items()})}
        for name, hold in own.items():
            outs = []
            for when in ((), ((34, 9000),), ((34, 20000),), ((36, 9000), (38, 20000))):
                runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
                gone = dict(when)
                r = runs[RUN]._replace(breaks=when, holds={s: h._replace(forces={b: v for b, v in full[s].items() if gone.get(b, 10 ** 9) > END[s]}) for s, h in runs[RUN].holds.items()})
                runs[RUN] = hold(r)
                pack = wb.package(PLAN, list(runs.values()), TESTS)
                outs.append(pack.files)
                word = {x["s4_wcheck"] for x in read_csv(pack.files["P100_s311_W0.56_main__hold_2p5__table.csv"])[1]}
                self.assertEqual(word, {"wcheck_na_breaks"}, (name, when))                                    # not `pass`: its only partner did not leave
            self.assertEqual((len(outs[0]), {n for o in outs for n in o if o[n] != outs[0][n]}), (19, set()), name)

    def test_PA71_05_a_pass_needs_a_partner_that_leaves(self):
        """W 0.28 is held at 2.5 only.  W 0.56 passes at 3.0, where both leave, and not at 2.5; with an unbroken W 0.11 it has a partner at 2.5 too."""
        runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
        runs[RUN] = with_hold(runs[RUN], "hold_2p5", dump_sha256=None)
        words = lambda x: {(c.key[3], c.state): c.checked.qual[c.state]["s4_wcheck"] for c in wb.decide(PLAN, list(x.values()), TESTS) if c.checked and c.key[0] == "main" and c.verdict == "GO"}        # noqa: E731
        na = "wcheck_na_breaks"
        self.assertEqual(words(runs), {("0.11", "hold_2p5"): na, ("0.11", "hold_3p0"): na, ("0.28", "hold_3p0"): "pass", ("0.56", "hold_2p5"): na, ("0.56", "hold_3p0"): "pass"})
        k = WHOLE_BED[0]
        runs[k] = runs[k]._replace(breaks=(), holds={s: h._replace(forces=campaign()[RUN].holds[s].forces) for s, h in runs[k].holds.items()})
        self.assertEqual(words(runs), {("0.11", "hold_2p5"): "pass", ("0.11", "hold_3p0"): "pass", ("0.28", "hold_3p0"): "pass", ("0.56", "hold_2p5"): "pass", ("0.56", "hold_3p0"): "pass"})

    def test_PA71_05_what_follows_from_the_copy_of_the_other_hold(self):
        """What the text names as still following: a run without a break at the end of 3.0 had the same bonds at the end of 2.5, so its two copies agree face by face."""
        files = clean_package().files
        two, three = (read_csv(files[f"P100_s311_W0.56_main__{s}__faces.csv"])[1] for s in wb.HOLDS)
        own = {"state", "P_op_MPa", "omitted_repulsion_class", "labels"}
        self.assertEqual({r["n_broken_cum"] for r in three}, {"0"})
        self.assertEqual([{c: v for c, v in r.items() if c not in own} for r in two], [{c: v for c, v in r.items() if c not in own} for r in three])
        two, three = (read_csv(files[f"P100_s311_W0.11_main__{s}__faces.csv"])[1] for s in wb.HOLDS)            # bond 31 broke in the 3.0 interval, 33 in the 2.5 interval
        differ = [b["bond_ids"] for a, b in zip(two, three) if a["phi_f"] != b["phi_f"]]
        self.assertEqual((differ, [b["n_broken_cum"] for a, b in zip(two, three) if a["phi_f"] != b["phi_f"]]), (["32"], ["1"]))                # only a face with a break can differ

    def test_PA71_05_what_the_name_survivor_mismatch_says(self):
        """Inside, the name stands for a bond nobody made and for a broken bond that is still in the dump (so one had broken; in the main arm that holds the whole bed).  Outside it is the one word of V72C104, which says neither."""
        for key, broken in ((self.COMP, 34), (WHOLE_BED[0], 33)):
            full = campaign()[self.OTHER].holds["hold_2p5"].forces
            runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
            for name, table, bed in (("a stranger", lambda f: {**f, 77: ("1.0",) * 4}, False), ("a broken bond with its forces", lambda f: {**f, broken: full[broken]}, key[0] == "main")):
                now = {**runs, key: self.forces("hold_2p5", table)(runs[key])}
                got = {k: v[0] for k, v in self.look(now).items() if k[:4] in now and v[0][0] != "GO"}
                self.assertEqual(set(got), set(cells_of(*WHOLE_BED)) if bed else {key + ("hold_2p5",)}, (key, name))
                self.assertIn("survivor_mismatch", got[key + ("hold_2p5",)][1])
                out = {x["reasons"] for x in read_csv(wb.package(PLAN, list(now.values()), TESTS).files["verdicts.csv"])[1] if (x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"], x["state"]) == key + ("hold_2p5",)}
                self.assertEqual(out, {"wcheck_tech_hold;survivor_dump_fault" if bed else "survivor_dump_fault"}, (key, name))

    # ── 06 ──
    def test_PA71_06_a_number_has_at_most_18_digits(self):
        """What the reader of the copy refuses has to hold its run; the files of the other bed leave all the same."""
        def rename(field, old, new):
            def change(r):
                if field == "bond":
                    return r._replace(bonds=tuple(b._replace(bond_id=new) if b.bond_id == old else b for b in r.bonds), breaks=tuple((new if b == old else b, s) for b, s in r.breaks),
                                      holds={s: h._replace(forces={(new if b == old else b): v for b, v in h.forces.items()}) for s, h in r.holds.items()})
                if field == "face":
                    return from_the_area_tool(r, [f._replace(face_id=new) if f.face_id == old else f for f in r.faces])
                swap = lambda x: new if x == old else x        # noqa: E731
                r = r._replace(particles=tuple(p._replace(pid=swap(p.pid)) for p in r.particles), bonds=tuple(b._replace(i=swap(b.i), j=swap(b.j)) for b in r.bonds))
                return from_the_area_tool(r, [f._replace(i=swap(f.i), j=swap(f.j)) for f in r.faces])
            return change
        for field, old, detail in (("bond", 38, "bond_id"), ("face", 143, "face_id"), ("particle", 8, "particle")):
            self.assertIn(old, [b.bond_id for b in campaign()[RUN].bonds] + [f.face_id for f in campaign()[RUN].faces] + [8])
            for new, leaves in ((10 ** 18 - 1, 48), (10 ** 18, 24), (2 ** 63 + 11, 24), (10 ** 40, 24)):
                runs = two_beds()
                for k in WHOLE_BED:
                    runs[k] = rename(field, old, new)(runs[k])
                pack = wb.package(PLAN, list(runs.values()), TESTS)
                self.assertEqual(len(pack.files) - 1, leaves, (field, new))
                if leaves == 24:
                    self.assertTrue(all(detail in v[0][1]["input_defect"] for k, v in self.look(runs).items() if k[:4] in WHOLE_BED), (field, new))

    def test_PA71_06_an_area_no_number_can_carry(self):
        for area, ok in (("1e-250", True), ("1e-300", False), ("1e299", False)):
            runs = two_beds()
            for k in WHOLE_BED:                                # the face of bond 37 (6-7, both at a plate)
                runs[k] = from_the_area_tool(runs[k], [f._replace(A_GB_um2=area) if (f.i, f.j) == (6, 7) else f for f in runs[k].faces])
            pack = wb.package(PLAN, list(runs.values()), TESTS)                                               # never stops; the open cells of so changed a bed hold it in any case
            self.assertEqual(len(pack.files) - 1, 24, area)
            self.assertEqual({"face_area" in v[0][1].get("input_defect", {}) for k, v in self.look(runs).items() if k[:4] in WHOLE_BED}, {not ok}, area)

    # ── 07 ──
    def test_PA71_07_a_living_bond_that_is_not_in_the_dump(self):
        """Bond 36 of W 0.28 breaks at 15300 and its neighbours carry 3 % more.  Without the line of the event this is a missing bond, not a leak of W."""
        more = lambda f: {b: tuple(None if x is None else wb.canon(float(x) * 1.03) for x in v) for b, v in f.items() if b != 36}                  # noqa: E731
        broke = lambda r: r._replace(holds={s: h._replace(forces=more(h.forces)) for s, h in r.holds.items()})                                    # noqa: E731
        self.one("with its event", lambda r: broke(r)._replace(breaks=((36, 15300),)), {})
        self.one("the event is lost", lambda r: broke(r)._replace(breaks=()), self.bed_held({"events_against_dump": 2}, {"bond_missing_in_dump": {"": 1}}))
        self.one("the same in the comparison arm", lambda r: with_hold(r, "hold_2p5", forces={b: v for b, v in r.holds["hold_2p5"].forces.items() if b != 36}), {self.COMP + ("hold_2p5",): ("HOLD", {"bond_missing_in_dump": {"": 1}})}, key=self.COMP)
        there = lambda r: with_hold(r, "hold_2p5", forces={**r.holds["hold_2p5"].forces, 37: (None,) * 4})    # noqa: E731   its row is there, nothing in it could be read: a component for all bonds but one (V72C101)
        part = {"input_defect": {f"partly_read_{c}": 1 for c in wb.COMPONENTS}}
        damaged = self.bed_held({"forces_not_compared": 1}, {"hold_2p5": {**part, "exclusion_source": {"force_source": 1}}, "hold_3p0": part})
        for name, change in (("there but not read", there), ("a row that is None", lambda r: with_hold(r, "hold_2p5", forces={**r.holds["hold_2p5"].forces, 37: None})),
                             ("there but not read, and an excess elsewhere: a damaged dump is not compared", lambda r: self.force("hold_2p5", 36, 1, "1.4")(there(r)))):
            self.one(name, change, damaged)
        inside = read_csv(wb.package(PLAN, [broke(campaign()[RUN])._replace(breaks=())], TESTS).inside)[1]
        self.assertEqual({(x["n_excluded_source"], x["exclusion_reasons"]) for x in inside if x["state"] != "S3"}, {("1", "boundary_bond:3;force_source:1;no_face:1")})

    def test_PA71_07_events_and_dump_have_to_agree(self):
        """The other direction: an event says that bond 37 broke, and the dump still has its forces.  The run cannot be called broken, so its excess is not let go."""
        for state, step in (("hold_2p5", 9000), ("hold_3p0", 20000)):
            for value in ("1.4", "0.9"):                       # with an excess of bond 36 and without
                holds = [s for s in wb.HOLDS if END[s] >= step]
                self.one((state, value), lambda r: self.force(state, 36, 1, value)(r)._replace(breaks=((37, step),)),
                         self.bed_held({"events_against_dump": len(holds)}, {s: {"survivor_mismatch": {"broken_bond_in_dump": 1}} if s in holds else {} for s in wb.HOLDS}))

    # ── 08 ──
    def test_PA71_08_text_that_is_not_a_number(self):
        """A text is a value that is not there: in one row it makes the component one that all bonds but one have (a damaged dump); in every row the component is not there, and only that run is held."""
        two, three = RUN + ("hold_2p5",), RUN + ("hold_3p0",)
        for text in ("", "-", "abc", " 1.0", "1,0", "1e-400", "0.10000000000000000000001", [], True):
            for k, comp in enumerate(wb.COMPONENTS):           # an unread normal force has its own reason besides
                unread = lambda n: {"exclusion_source": {"force_source": n}} if k == 0 else {}               # noqa: E731
                own = {"input_defect": {"force_not_a_number": 1, f"partly_read_{comp}": 1}}
                self.one((text, k), self.force("hold_2p5", 37, k, text), self.bed_held({"forces_not_compared": 1}, {"hold_2p5": {**own, **unread(1)}, "hold_3p0": own}))
                own = {"input_defect": {"force_not_a_number": 8}}
                every = self.forces("hold_2p5", lambda f: {b: v[:k] + (text,) + v[k + 1:] for b, v in f.items()})
                self.one((text, k, "every row"), every, {two: ("HOLD", {**own, **unread(8)}), three: ("HOLD", own)})
            runs = two_beds()
            runs[RUN] = self.force("hold_2p5", 36, 1, "1.4")(self.forces("hold_2p5", lambda f: {b: (text,) + v[1:] for b, v in f.items()})(runs[RUN]))        # the other components still show an excess
            self.assertEqual({k for k, v in self.look(runs).items() if "wcheck_fail" in v[0][1]}, set(cells_of(*WHOLE_BED)), text)
        for blown in ("nan", "inf", "-Infinity", "1e400", "-1e301", float("nan"), float("inf"), 1e305):
            self.one(blown, self.force("hold_3p0", 37, 3, blown), self.bed_held({"nonfinite_force": 1}, {"input_defect": {"nonfinite_force": 1}}))
        for where in (33, 77):                                 # in the row of a bond that broke, or that nobody made: still a calculation that blew up
            runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
            k = WHOLE_BED[0]
            runs[k] = self.forces("hold_2p5", lambda f: {**f, where: ("nan",) * 4})(runs[k])
            self.assertTrue(all(v[0][1]["wcheck_tech_hold"]["nonfinite_force"] == 4 for c, v in self.look(runs).items() if c[:4] in runs), where)

    # ── 09 ──
    def test_PA71_09_the_runs_of_a_bed_have_one_bed(self):
        near, far = self.COMP, ("comp_fixed025", "400", "401", "0.11")
        runs = campaign()                                      # the comparison runs of 100 and 400 MPa exchanged: each has a good bed, just not this one
        a, b = runs[near], runs[far]
        runs[near], runs[far] = (y._replace(P_fab_MPa=x.P_fab_MPa, seed=x.seed) for x, y in ((a, b), (b, a)))
        got = {k: v[0] for k, v in self.look(runs).items() if v[0][0] != "GO"}
        self.assertEqual(set(got), {k + (s,) for k in campaign() if k[1:3] in (near[1:3], far[1:3]) for s in wb.HOLDS})
        self.assertEqual({str(v) for v in got.values()}, {str(("HOLD", {"wcheck_tech_hold": {"face_list": 2, "face_list_original": 2}}))})
        plate = lambda r: r._replace(particles=tuple(p._replace(boundary=True) if p.pid == 4 else p for p in r.particles))                       # noqa: E731
        radius = lambda r: r._replace(particles=tuple(p._replace(R_um=repr(float(p.R_um) * (1 + 1e-15))) if p.pid == 4 else p for p in r.particles))         # noqa: E731
        other = lambda r: from_the_area_tool(r, campaign()["main", "100", "313", "0.28"].faces)               # noqa: E731
        for key in (RUN, self.COMP):
            self.one("one particle marked as a plate cell", plate, self.bed_held({"particle_table": 2}), key=key)
            self.one("a radius off in its last digit", radius, self.bed_held({"particle_table": 2}), key=key)
            self.one("the face list of seed 313", other, self.bed_held({"face_list": 2, "face_list_original": 2}), key=key)
            self.one("one coordinate of one face", lambda r: from_the_area_tool(r, (r.faces[0]._replace(c=("0.051",) + r.faces[0].c[1:]),) + r.faces[1:]), self.bed_held({"face_list": 2, "face_list_original": 2}), key=key)
            self.one("the record of another bed", lambda r: r._replace(face_list=campaign()["main", "100", "313", "0.28"].face_list),
                     self.bed_held({"face_list_original": 2}, {"face_list_open": {"original_sha256": 1}}, key=key), key=key)
            self.one("no record: only that run", lambda r: r._replace(face_list=None), {c: ("HOLD", {"face_list_open": {"original_missing": 1}}) for c in cells_of(key)}, key=key)
        long = lambda t: format(Decimal(t), "f") + "0"         # noqa: E731
        same = lambda r: r._replace(particles=tuple(p._replace(R_um=long(p.R_um)) for p in r.particles[::-1]), faces=tuple(f._replace(A_GB_um2=long(f.A_GB_um2)) for f in r.faces[::-1]))   # noqa: E731
        self.one("the same bed in another order and spelling", same, {})
        lone = {k: r for k, r in campaign().items() if k in (RUN, self.COMP)}                                 # one main run and the comparison run are enough to see it
        lone[self.COMP] = plate(lone[self.COMP])
        self.assertEqual({v[0][0] for k, v in self.look(lone).items() if k[:4] in lone}, {"HOLD"})
        self.assertEqual({v[0][0] for k, v in self.look({RUN: plate(lone[RUN])}).items() if k[:4] == RUN}, {"GO"})                          # nothing to compare it with: section 12

    def test_PA71_09_a_comparison_run_on_its_own_is_compared_with_nothing(self):
        """No main run of its bed is there: a radius that cannot be read is a defect of that run, and nothing is said about a bed."""
        r = campaign()[self.COMP]
        r = r._replace(bonds=tuple(b for b in r.bonds if b.bond_id != 32), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 32}) for s, h in r.holds.items()},
                       particles=r.particles[:7] + (r.particles[7]._replace(R_um=None),))
        self.assertEqual({(v[0][0], tuple(v[0][1])) for k, v in self.look({self.COMP: r}).items() if k[:4] == self.COMP}, {("HOLD", ("input_defect",))})
        two = [r, r._replace(face_list=campaign()["main", "100", "313", "0.28"].face_list)]                    # given twice, with the records of two beds
        self.assertEqual({(v[0][0], tuple(v[0][1])) for k, v in self.look(two).items() if k[:4] == self.COMP}, {("HOLD", ("duplicate_run",))})

    def test_PA71_09_the_comparison_arm_has_the_bonds_of_the_main_arm(self):
        two = lambda r, keep, new: self.bonds(lambda bs: (tuple(new(b) for b in bs if keep(b)), {}))(r)       # noqa: E731
        cases = {"one bond less": lambda r: two(r, lambda b: b.bond_id != 37, lambda b: b), "another pair": lambda r: two(r, lambda b: True, lambda b: b._replace(i=5) if b.bond_id == 37 else b),
                 "one more": self.bonds(lambda bs: (bs + (bs[-1]._replace(bond_id=39, i=2, j=8),), {39: 38}))}
        for name, change in cases.items():
            self.one(name, change, {c: ("HOLD", {"wcheck_tech_hold": {"comparison_bond_list": 1}}) for c in cells_of(self.COMP)}, key=self.COMP)
        ids = lambda r: r._replace(bonds=tuple(b._replace(bond_id=b.bond_id + 100) for b in r.bonds), breaks=tuple((b + 100, s) for b, s in r.breaks),            # noqa: E731
                                   holds={s: h._replace(forces={b + 100: v for b, v in h.forces.items()}) for s, h in r.holds.items()})
        got = {k: v[0] for k, v in self.look({**two_beds(), self.COMP: ids(campaign()[self.COMP])}).items() if k[1:3] == BED and v[0][0] != "GO"}
        self.assertEqual((set(got), {"comparison_bond_list" in v[1]["wcheck_tech_hold"] for v in got.values()}), (set(cells_of(self.COMP)), {True}))
        self.one("in another order", lambda r: r._replace(bonds=r.bonds[::-1]), {}, key=self.COMP)
        runs = two_beds()                                      # the main arm hands in empty lists: an empty list is a list, and the comparison arm has another one
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(bonds=(), breaks=(), holds={s: h._replace(forces={}) for s, h in runs[k].holds.items()})
        runs[self.COMP] = cases["one bond less"](self.bonds(lambda bs: (tuple(b for b in bs if b.bond_id != 32), {}))(runs[self.COMP]))                                    # one bond per pair
        got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in WHOLE_BED}
        self.assertEqual(got, {**dict.fromkeys(cells_of(*MAIN_BED), ("N/A", {"no_S3_bond": {"": 1}})), **dict.fromkeys(cells_of(self.COMP), ("HOLD", {"wcheck_tech_hold": {"comparison_bond_list": 1}}))})
        self.one("a number that cannot be read: that is its own defect, and no word about another list", lambda r: r._replace(bonds=(r.bonds[0]._replace(bond_id="31"),) + r.bonds[1:]),
                 {c: ("HOLD", {"input_defect": {"bond_id": 1}, "survivor_mismatch": {"unknown_bond_in_dump": 1}}) for c in cells_of(self.COMP)}, key=self.COMP)

    # ── 10 ──
    def test_S267_one_bed_under_two_names(self):
        """A bed is packed once for its pressure and seed.  The same saved bed read under another name would make three beds out of two, or carry the values of 10 MPa under the name 100 MPa."""
        def again(r, P, seed):                                 # run once more under the other name: the dumps are other files, the area tool made the same list
            r = r._replace(P_fab_MPa=P, seed=seed, S3_dump_sha256=sha(f"again S3 {r.arm} {P} {seed} {r.W_Jm2}"))
            for s in wb.HOLDS:
                r = with_hold(r, s, dump_sha256=sha(f"again {s} {r.arm} {P} {seed} {r.W_Jm2}"))
            return r
        A, HELD = ("10", "211"), ("HOLD", {"wcheck_tech_hold": {"bed_under_two_names": 2}})
        for B in (("10", "223"), ("100", "307")):              # another seed of the same pressure · another pressure
            runs = campaign()
            runs.update({k: again(runs[k[0], A[0], A[1], k[3]], *B) for k in runs if k[1:3] == B})
            self.expect(B, runs, {k + (s,): HELD for k in runs if k[1:3] in (A, B) for s in wb.HOLDS})
            left = wb.package(PLAN, list(runs.values()), TESTS)
            self.assertEqual({r["n_bed_GO"] for r in read_csv(left.files["verdicts.csv"])[1] if r["verdict"] == "GO" and r["P_fab_MPa"] == "10"}, {"1"} if B[0] == "10" else {"2"})
            alone = {k: r for k, r in runs.items() if k[1:3] == A or k == ("main",) + B + ("0.28",)}                              # one run of the second name is enough
            self.expect((B, "one run"), alone, {k + (s,): HELD for k in alone for s in wb.HOLDS})

    def test_S267_a_bed_that_disagrees_with_itself_does_not_hold_the_other_one(self):
        """Only a list that a whole bed agrees on is a bed's list: one run with the list of the neighbour holds its own bed (PA71-09), not the neighbour.  No list at all is nobody's bed."""
        near = ("main", "100", "313", "0.28")
        runs = two_beds()
        runs[RUN] = runs[RUN]._replace(faces=runs[near].faces, face_list=runs[near].face_list)
        got = self.look(runs)
        self.assertEqual({got[k][0][0] for k in cells_of(*WHOLE_BED)}, {"HOLD"})
        self.assertEqual({str(got[k + (s,)]) for k in runs if k[1:3] == near[1:3] for s in wb.HOLDS}, {str([("GO", {})])})
        runs = {k: r._replace(faces=(), face_list=None) for k, r in two_beds().items()}
        self.assertEqual({"bed_under_two_names" in why.get("wcheck_tech_hold", {}) for v in self.look(runs).values() for _verdict, why in v}, {False})
        runs = {k: r._replace(faces=(r.faces[0]._replace(face_id=0),) + r.faces[1:]) for k, r in two_beds().items()}               # a list that cannot be read is not a list two beds share
        self.assertEqual({"bed_under_two_names" in why.get("wcheck_tech_hold", {}) for v in self.look(runs).values() for _verdict, why in v}, {False})

    def test_PA71_10_a_bond_written_twice(self):
        """Every bond twice in all four runs doubled phi, sigma and G and left as GO."""
        double = self.bonds(lambda bs: (bs + tuple(b._replace(bond_id=b.bond_id + 100) for b in bs), {b.bond_id + 100: b.bond_id for b in bs}))
        runs = {k: double(r)._replace(breaks=()) for k, r in campaign().items() if k in WHOLE_BED}
        full = {s: campaign()[self.OTHER].holds[s].forces for s in wb.HOLDS}
        runs = {k: r._replace(holds={s: h._replace(forces={b.bond_id: full[s][b.bond_id % 100] for b in r.bonds}) for s, h in r.holds.items()}) for k, r in runs.items()}
        got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs}
        self.assertEqual({k: (v[0], v[1].get("input_defect")) for k, v in got.items()}, {c: ("HOLD", {"bond_twice": 9 if c[0] != "main" else 8}) for c in cells_of(*WHOLE_BED)})
        once = self.bonds(lambda bs: (bs + (bs[6]._replace(bond_id=40),), {40: 37}))                         # one bond of one run: its list also differs from the two others
        self.one("one bond of one run", once, self.bed_held({"bond_list": 2}, {"input_defect": {"bond_twice": 1}}))
        self.assertEqual(len(read_csv(wb.package(PLAN, [once(campaign()[RUN])], TESTS).inside)[1]), 0)                                              # nothing is counted from such a list, not even for the table that stays inside
        spelled = self.bonds(lambda bs: (bs + (bs[6]._replace(bond_id=40, a_req_um=bs[6].a_req_um + "0"),), {40: 37}))
        self.assertEqual(self.look([spelled(campaign()[RUN])])[RUN + ("hold_2p5",)], [("HOLD", {"input_defect": {"bond_twice": 1}})])                  # the same number in another spelling
        off = self.bonds(lambda bs: (bs + (bs[6]._replace(bond_id=40, a_req_um=repr(float(bs[6].a_req_um) * (1 + 1e-15))),), {40: 37}))
        self.assertEqual(self.look([off(campaign()[RUN])])[RUN + ("hold_2p5",)], [("GO", {})])                # one digit off is another bond (section 12)

    def test_PA71_10_the_comparison_arm_has_one_radius(self):
        """31 and 32 join the same pair.  In the comparison arm both have 0.25, so only the main arm can tell two bonds from one bond written twice."""
        self.assertEqual([(b.i, b.j, b.a_req_um) for b in campaign()[self.COMP].bonds[:2]], [(1, 3, "0.25")] * 2)
        self.assertEqual({v[0][0] for v in self.look(campaign()).values()}, {"GO"})                           # the main runs have 31 and 32 with two radii
        one = lambda keep: {k: r for k, r in campaign().items() if k in keep}                                  # noqa: E731
        self.assertEqual({v[0][0] for k, v in self.look(one((self.COMP, RUN))).items() if k[:4] in (self.COMP, RUN)}, {"GO"})                      # one main run is enough
        alone = {k: v[0] for k, v in self.look(one((self.COMP,))).items() if k[:4] == self.COMP}
        self.assertEqual(alone, dict.fromkeys(cells_of(self.COMP), ("HOLD", {"wcheck_tech_hold": {"comparison_pair_unconfirmed": 1}})))
        less = lambda r: r._replace(bonds=tuple(b for b in r.bonds if b.bond_id != 32), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 32}) for s, h in r.holds.items()})      # noqa: E731
        self.assertEqual({v[0][0] for k, v in self.look({self.COMP: less(campaign()[self.COMP])}).items() if k[:4] == self.COMP}, {"GO"})        # one bond per pair: nothing to confirm

    # ── 11 ──
    def test_PA71_11_bonds_without_a_face_are_named_on_every_file(self):
        runs, pack = packaged()
        label = lambda n: f"면이 없는 S3 결합 {n} 개는 φ · σ_face · G_face 와 줄마다의 결합 수 · 파단 수에 들지 않았다"                           # noqa: E731
        for name, n in (("P100_s311_W0.28_main__hold_2p5", 1), ("P100_s311_W0.11_comp_fixed025__hold_3p0", 1), ("P400_s409_W0.56_main__hold_3p0", 2)):          # bond 38 has no face · 39 has one without area
            for kind in ("faces", "table"):
                self.assertEqual({r["labels"].split(";")[-1] for r in read_csv(pack.files[f"{name}__{kind}.csv"])[1]}, {label(n)}, name)
            lines = pack.files[f"{name}__sentences.txt"].decode("utf-8").split("\n")[:-1]
            self.assertEqual((len(lines), all(label(n) in x for x in lines)), (8, True), name)
            row = read_csv(pack.files[f"{name}__table.csv"])[1][0]
            why = dict(x.split(":") for x in row["exclusion_reasons"].split(";"))
            self.assertEqual(int(why["no_face"]) + int(why.get("zero_area", 0)), n)                           # the same number as in the column of the table
        keep = lambda bs: (tuple(b for b in bs if b.bond_id != 38), {})                                        # noqa: E731
        runs = {k: self.bonds(keep)(r) for k, r in campaign().items() if k in WHOLE_BED}
        files = wb.package(PLAN, list(runs.values()), TESTS).files
        self.assertEqual((len(files), any("면이 없는 S3 결합".encode("utf-8") in x for x in files.values())), (25, False))                       # every bond on a face: no label
        broke = {k: r._replace(breaks=((38, 9000),), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 38}) for s, h in r.holds.items()}) if k == RUN else r
                 for k, r in campaign().items() if k in WHOLE_BED}                                           # only that bond breaks: the rows say 0, the two labels say why
        rows = read_csv(wb.package(PLAN, list(broke.values()), TESTS).files["P100_s311_W0.28_main__hold_2p5__table.csv"])[1]
        self.assertEqual({r["n_break_cum_since_S3"] for r in rows}, {"0"})
        self.assertTrue(all("생존 결합 한정 (런 전체 S3 뒤 파단 1 건)" in r["labels"] and label(1) in r["labels"] for r in rows))

    # ── 12 ──
    def test_PA71_12_the_order_of_the_runs_says_nothing(self):
        runs = campaign()
        extra = [runs[RUN]._replace(arm="D3"), runs[self.OTHER]._replace(arm="D2"), runs[RUN]._replace(arm="D2"), runs[RUN]._replace(seed="999"), runs[RUN]._replace(W_Jm2="0.43"), runs[RUN]._replace(arm="D2", P_fab_MPa="400")]
        packs = [wb.package(PLAN, x, TESTS) for x in (list(runs.values()) + extra, extra[::-1] + list(runs.values()), extra[3:] + list(runs.values())[::-1] + extra[:3])]
        self.assertEqual({len(p.files) for p in packs}, {217})
        self.assertEqual([n for p in packs[1:] for n in p.files if p.files[n] != packs[0].files[n]], [])
        self.assertEqual({(p.inside, p.inside_verdicts) for p in packs}, {(packs[0].inside, packs[0].inside_verdicts)})
        tail = [(x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"], x["state"]) for x in read_csv(packs[0].files["verdicts.csv"])[1][72:]]
        self.assertEqual((len(tail), tail), (12, sorted(tail)))

    # ── 13 (items 13, 14, 15 of the report) ──
    def test_PA71_13_a_dead_bond_without_a_value_is_not_in_the_dump(self):
        """A dump that lists all S3 bonds and leaves the dead ones empty: the same as one that lists the living ones, so no reason tells which bonds had gone."""
        def dump(r, full):
            """2.5 is held (no normal force read); the dead bonds have an empty row or none."""
            f = {b: (None,) + v[1:] for b, v in r.holds["hold_2p5"].forces.items()}
            return with_hold(r, "hold_2p5", forces={**({b.bond_id: (None,) * 4 for b in r.bonds} if full else {}), **f})
        force = campaign()[self.OTHER].holds["hold_2p5"].forces
        outs = []
        for step in (9000, 20000):                             # bond 34 gone before the end of 2.5, or after it
            for full in (False, True):
                runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
                r = runs[RUN]._replace(breaks=((34, step),))
                r = with_hold(with_hold(r, "hold_2p5", forces={b: v for b, v in force.items() if b != 34 or step > END["hold_2p5"]}), "hold_3p0", forces={b: v for b, v in force.items() if b != 34})
                runs[RUN] = dump(r, full)
                outs.append(wb.package(PLAN, list(runs.values()), TESTS).files)
                line = next(x for x in read_csv(outs[-1]["verdicts.csv"])[1] if (x["arm"], x["P_fab_MPa"], x["seed"], x["W_Jm2"], x["state"]) == RUN + ("hold_2p5",))
                self.assertEqual((line["verdict"], line["reasons"]), ("HOLD", "survivor_dump_fault"), (step, full))
        self.assertEqual({n for o in outs for n in o if o[n] != outs[0][n]}, set())
        empty = lambda b: self.forces("hold_3p0", lambda f: {**f, b: (None,) * 4})                            # noqa: E731
        self.one("an empty row of a bond nobody made", empty(77), {RUN + ("hold_3p0",): ("HOLD", {"survivor_mismatch": {"unknown_bond_in_dump": 1}})})
        dead = WHOLE_BED[0]
        self.one("an empty row of a dead bond", empty(33), {}, key=dead)
        text = {"broken_bond_in_dump": 1}
        self.one("one text in it: something stands there", self.forces("hold_3p0", lambda f: {**f, 33: ("-", None, None, None)}),
                 self.bed_held({"events_against_dump": 1}, {"hold_2p5": {"input_defect": {"force_not_a_number": 1}}, "hold_3p0": {"input_defect": {"force_not_a_number": 1}, "survivor_mismatch": text}}, key=dead), key=dead)
        self.one("a row that is no row", self.forces("hold_3p0", lambda f: {**f, 33: 1.0}),
                 self.bed_held({"forces_not_compared": 1}, {"hold_2p5": {"input_defect": {"force_row": 1}}, "hold_3p0": {"input_defect": {"force_row": 1}, "survivor_mismatch": text}}, key=dead), key=dead)
        self.one("one number in it", self.forces("hold_3p0", lambda f: {**f, 33: (None, None, None, "0.0")}), self.bed_held({"events_against_dump": 1}, {"hold_3p0": {"survivor_mismatch": {"broken_bond_in_dump": 1}}}, key=dead), key=dead)

    def test_PA71_13_the_inside_table_has_what_left(self):
        _runs, pack = packaged()
        rows, lines = read_csv(pack.inside)[1], read_csv(pack.files["verdicts.csv"])[1]
        left = {(x["run_id"], x["state"]): f"{x['faces_file']}:sha256={x['faces_sha256']}" for x in lines if x["verdict"] == "GO"}
        self.assertEqual(len(left), 71)
        for r in rows:
            key = r["run_id"], r["state"]
            self.assertEqual(r["face_list_ref"], left.get(key, "N/A"), key)
            if key not in left:
                self.assertEqual(r["labels"], "N/A", key)
        for (run, state) in left:
            out = read_csv(pack.files[f"{run}__{state}__table.csv"])[1]
            mine = [{c: r[c] for c in wb.OUT_TABLE_COLUMNS} for r in rows if (r["run_id"], r["state"]) == (run, state)]
            self.assertEqual(mine, out, (run, state))          # the inside rows of a GO cell are the rows that left, plus the two inside columns

    def test_PA71_13_p_vir_is_read_inside_the_window_only(self):
        for state in wb.HOLDS:
            rows = campaign()[RUN].holds[state].records
            first = next(m for m, r in enumerate(rows) if float(r[1]) > float(wb.P_OP_MPA[state]) * 0.99)
            for m, col, bad, ok in ((0, 2, None, True), (first - 1, 2, "x", True), (first - 1, 2, "nan", True), (0, 1, None, False), (first - 1, 1, "x", False), (first, 2, None, False), (first + 50, 2, "x", False), (first + 100, 1, None, False)):
                bad_rows = rows[:m] + (tuple(bad if k == col else x for k, x in enumerate(rows[m])),) + rows[m + 1:]
                got = self.look({RUN: with_hold(campaign()[RUN], state, records=bad_rows)})[RUN + (state,)][0]
                self.assertEqual(got, ("GO", {}) if ok else ("N/A", {"S4_not_settled": {"(ㄱ)": 1}}), (state, m, col, bad))

    def test_PA71_13_the_flags_of_the_area_tool(self):
        """numpy's own true and false (kind b, no axis) are taken as such, an array of them or a word is not."""
        class Flag:
            def __init__(self, x, kind="b", ndim=0):
                self.x, self.dtype, self.ndim = x, type("T", (), {"kind": kind})(), ndim

            def __bool__(self):
                return self.x
        change = lambda f: lambda r: r._replace(particles=tuple(p._replace(boundary=f(p.boundary)) for p in r.particles))                          # noqa: E731
        runs = {k: r for k, r in campaign().items() if k in WHOLE_BED}
        plain = wb.package(PLAN, list(runs.values()), TESTS).files
        self.assertEqual(wb.package(PLAN, [change(Flag)(r) for r in runs.values()], TESTS).files, plain)
        for bad in (lambda x: str(x), lambda x: int(x), lambda x: None, lambda x: Flag(x, "i"), lambda x: Flag(x, "b", 1)):
            got = self.look([change(bad)(r) for r in runs.values()])
            self.assertEqual({v[0][1]["input_defect"]["particle"] for k, v in got.items() if k[:4] in runs}, {8})

    def test_PA71_incomplete_but_honest_input_is_not_held_more_widely(self):
        """What the text lets through: a shear or a moment that was not read for any bond, a pair without a partner, a run that is not there, a hold that was not run."""
        two, three = wb.HOLDS
        clean = {k: r for k, r in campaign().items() if k in WHOLE_BED}
        shear = {k: self.forces(two, lambda f: {b: v[:1] + (None,) + v[2:] for b, v in f.items()})(r) if k == RUN else r for k, r in clean.items()}             # F_s not read: that component is N/A, the cell leaves as normal_only
        got = {c.key + (c.state,): c for c in wb.decide(PLAN, list(shear.values()), TESTS) if c.checked}
        self.assertEqual({c.verdict for c in got.values()}, {"GO"})
        self.assertEqual({got[k + (two,)].checked.qual[two]["s4_wcheck_components"] for k in (RUN, self.OTHER)}, {"normal_only"})
        for n in range(1, 4):                                  # any one, two or three runs missing
            for gone in itertools.combinations(WHOLE_BED, n):
                runs = {k: r for k, r in clean.items() if k not in gone}
                held = {k for k, v in self.look(runs).items() if k[:4] in runs and v[0][0] != "GO"}
                self.assertEqual(held, set(cells_of(self.COMP)) if set(runs) == {self.COMP} else set(), gone)                                  # alone, the comparison run cannot show that 31 and 32 are two bonds
        for change, own in ((lambda r: r._replace(holds={two: r.holds[two]}), {RUN + (three,)}), (lambda r: with_hold(r, two, dump_sha256=None), {RUN + (two,)}), (lambda r: r._replace(holds={}), set(cells_of(RUN)))):
            runs = dict(clean)
            runs[RUN] = change(runs[RUN])
            self.assertEqual({k for k, v in self.look(runs).items() if k[:4] in runs and v[0][0] != "GO"}, own)


class Narrow(int):
    """A whole number of 16 bits as numpy has it: a sum or a difference wraps at 65,536 (numpy warns and goes on), and a number that does not fit cannot be added to it (numpy 2)."""
    def __new__(cls, x):
        return super().__new__(cls, int(x) % 65536)

    @staticmethod
    def fits(x):
        if not 0 <= int(x) < 65536:
            raise OverflowError(f"Python integer {int(x)} out of bounds for uint16")
        return int(x)

    def __add__(self, other):
        return Narrow(int(self) + self.fits(other))

    def __sub__(self, other):
        return Narrow(int(self) - self.fits(other))

    def __rsub__(self, other):
        return Narrow(self.fits(other) - int(self))
    __radd__ = __add__


class TestV72(Cells):
    """The ten findings of the two reviews of v7.1 (R471C = Codex, R471A = Antigravity): their counterexamples, and the values next to them that have to stay."""
    maxDiff = None
    COMP, OTHER, TEN = WHOLE_BED[3], WHOLE_BED[2], TestV71.TEN          # the comparison run of the bed · W 0.56, the only unbroken partner of RUN (W 0.28) · the bed of Codex's probe
    forces, force = staticmethod(TestPA71.forces), TestPA71.force
    bed, verdicts = TestV71.bed, TestV71.verdicts

    @staticmethod
    def alone():
        """The four runs of the bed of the trials."""
        return {k: r for k, r in campaign().items() if k in WHOLE_BED}

    def held(self, name, change, want, key=RUN, tests=TESTS):
        """`one`, without the neighbour bed: twice as fast."""
        runs = self.alone()
        runs[key] = change(runs[key])
        self.expect(name, runs, want, tests)

    def own(self, key, own):
        """What `expect` wants when only this run is held: {hold: reasons}."""
        return {key + (s,): ("HOLD", why) for s, why in own.items() if why}

    # ── R471C-P101 ──
    def test_V72C101_a_component_is_there_for_every_living_bond_or_for_none(self):
        """In every hold, component and run: missing for some of the living bonds = the file is damaged; missing for all of them = that component is not compared, as before."""
        for s, (k, comp), key in itertools.product(wb.HOLDS, enumerate(wb.COMPONENTS), WHOLE_BED):
            rows = campaign()[key].holds[s].forces
            self.assertTrue({32, 37} < set(rows))              # an inner bond and a bond at a plate, alive in all four runs
            unread = lambda n: {"exclusion_source": {"force_source": n}} if k == 0 else {}                    # noqa: E731
            drop = lambda which: self.forces(s, lambda f: {b: v[:k] + (None,) + v[k + 1:] if b in which else v for b, v in f.items()})                       # noqa: E731
            for lack in ((32,), (37,), tuple(b for b in rows if b != 32)):                                    # one bond without it · all but one
                own = {q: {"input_defect": {f"partly_read_{comp}": len(lack)}, **(unread(len(lack)) if q == s else {})} for q in wb.HOLDS}
                self.held((s, comp, key, lack), drop(lack), self.own(key, own) if key == self.COMP else self.bed_held({"forces_not_compared": 1}, own, key=key), key=key)
            self.held((s, comp, key, "none"), drop(tuple(rows)), self.own(key, {s: unread(len(rows))}), key=key)

    def test_V72C101_an_excess_is_not_lost_with_one_value(self):
        """Codex: W 0.28 against 0.56 at 2.5, F_s of bond 36 just above the allowance, F_s of the inner bond 31 missing on one side.  Whatever it was, the pair fails; the bed left with 24 files."""
        def fs(lost, b36="0.9"):
            def change(r):
                f = {b: v[:1] + (None,) + v[2:] if b in lost else v for b, v in r.holds["hold_2p5"].forces.items()}
                return with_hold(r, "hold_2p5", forces={**f, 36: f[36][:1] + (b36,) + f[36][2:]})
            return change
        for b36, over in (("0.9", False), ("0.9040004", False), ("0.904000401", True), ("1.0", True)):
            for lost28, lost56 in (((), ()), ((), (31,)), ((31,), ()), ((31,), (31,)), ((), (37,)), ((37,), (37,))):
                got, n = self.verdicts(self.bed(W28=fs(lost28), W56=fs(lost56, b36)))
                torn = {W for W, lost in (("0.28", lost28), ("0.56", lost56)) if lost}
                want = {k: ("HOLD", "wcheck_tech_hold" + ";input_defect" * (k[0] == "main" and k[1] in torn)) if torn else ("HOLD", "wcheck_fail") if over else ("GO", "") for k in got}
                self.assertEqual((got, n), (want, 24 if not torn and not over else 0), (b36, lost28, lost56))

    def test_V72C101_what_counts_as_there(self):
        two, three = wb.HOLDS
        nan = {"input_defect": {"nonfinite_force": 1}}
        self.held("a value that is not finite is a value: its own fault and no other", self.force(two, 37, 1, "nan"), self.bed_held({"nonfinite_force": 1}, nan))
        only = self.forces(two, lambda f: {b: v[:1] + ("inf" if b == 37 else None,) + v[2:] for b, v in f.items()})
        self.held("the only one there", only, self.bed_held({"nonfinite_force": 1, "forces_not_compared": 1}, {"input_defect": {"nonfinite_force": 1, "partly_read_Fs": 7}}))
        self.held("a bond nobody made has none", self.forces(two, lambda f: {**f, 77: (None,) * 4}), self.own(RUN, {two: {"survivor_mismatch": {"unknown_bond_in_dump": 1}}}))
        dead = WHOLE_BED[0]                                    # W 0.11: 33 broke before the end of 2.5
        self.held("a bond that broke has none", self.forces(two, lambda f: {**f, 33: (None,) * 4}), {}, key=dead)
        self.held("a run with broken bonds, one living one without its F_t", self.force(two, 37, 3, None), self.bed_held({"forces_not_compared": 1}, {"input_defect": {"partly_read_taut": 1}}, key=dead), key=dead)
        self.held("a dump that is not there is not damaged", lambda r: with_hold(self.force(two, 37, 1, None)(r), two, dump_sha256=None), {RUN + (two,): ("N/A", {"no_hold_end_dump": {"": 1}})})
        x = {1: (F(1),) * 4, 2: (F(1),) * 4}                   # no bond between two inner cells: there is no scale, and nothing is compared
        self.assertEqual(wb.compare_pair(x, {**x, 2: (F(9),) * 4}, []), dict.fromkeys(wb.COMPONENTS, "na"))
        for left, k, want in (((32,), 0, {two: {"exclusion_source": {"force_source": 1}}}), ((32,), 1, {}), ((), 1, {})):              # the last living bond is all of them
            def few(r):
                r = r._replace(breaks=tuple((b.bond_id, 9000) for b in r.bonds if b.bond_id not in left), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b in left}) for s, h in r.holds.items()})
                return self.forces(two, lambda f: {b: v[:k] + (None,) + v[k + 1:] for b, v in f.items()})(r)
            self.held((left, k), few, self.own(RUN, want))
        torn = self.forces(two, lambda f: {**f, 37: f[37][:3], 32: f[32][:3] + (None,)})                      # a short row next to it: which number is missing there is not known, the other rows still say theirs
        self.held("a short row as well", torn, self.bed_held({"forces_not_compared": 1}, {"input_defect": {"force_row": 1, "partly_read_taut": 1}}))
        lost = self.forces(two, lambda f: {b: v if b != 32 else (None,) + v[1:] for b, v in f.items() if b != 37})
        self.held("a living bond without a row as well", lost, self.bed_held({"forces_not_compared": 1}, {two: {"input_defect": {"partly_read_Fn": 1}, "exclusion_source": {"force_source": 1}, "bond_missing_in_dump": {"": 1}}, three: {"input_defect": {"partly_read_Fn": 1}}}))

    def test_V72_a_component_with_a_value_that_is_not_finite_is_not_compared(self):
        """SELF-271 (the session's second reading): the value holds the bed; an excess in the same component is not named any more, one in another component still is."""
        two, excess = wb.HOLDS[0], (32, 1, "1.1")
        for more, names in (((), {"wcheck_fail"}), (((37, 1, "nan"),), {"wcheck_tech_hold", "input_defect"}), (((37, 2, "nan"),), {"wcheck_tech_hold", "input_defect", "wcheck_fail"})):
            runs = self.alone()
            for bond, k, x in (excess,) + more:
                runs[RUN] = self.force(two, bond, k, x)(runs[RUN])
            cells = [c for c in wb.decide(PLAN, runs.values(), TESTS) if c.key in runs]
            self.assertEqual(({c.verdict for c in cells}, {w for c in cells for w in c.why}, len(cells)), ({"HOLD"}, names, 8), more)
        text = TestRegistrationText.REG.read_text(encoding="utf-8")
        self.assertEqual(text.count("비유한 값이 하나라도 낀 성분은 견주지 않는다"), 1)

    # ── R471C-P102 · R471A-P201 ──
    @staticmethod
    def steps(r, f):
        """Every step that comes in passed through f: S3, breaks, pressure records, dumps at the end of a hold."""
        return r._replace(S3_step=f(r.S3_step), breaks=tuple((b, f(x)) for b, x in r.breaks),
                          holds={s: h._replace(records=tuple((f(x), p, v) for x, p, v in h.records), dump_step=f(h.dump_step)) for s, h in r.holds.items()})

    def test_V72C102_a_step_says_the_same_in_every_integer_type(self):
        """Codex: all steps 42,000 later, the 3.0 MPa band entered at 57,700.  The hold ends at 67,700; added in 16 bits it ended at 2,164, the dump was not found and an excess in it was not seen.
        And 60,500 later: S3 at 65,500 is the last step that fits."""
        types = {"one record of 16 bits": lambda x: Narrow(x) if x == 57700 else x, "16 bits where they fit": lambda x: Narrow(x) if x < 65536 else x}
        for name, f in types.items():
            end, why = wb.settle(tuple((f(x + 42000), p, v) for x, p, v in records("hold_3p0")[2:]), "3.0", f(57600))
            self.assertEqual((end, type(end), why), (67700, int, []), name)
        self.assertEqual(wb.settle(tuple((x + 49900, p, v) for x, p, v in records("hold_3p0")[2:]), "3.0", Narrow(65500)), (75600, []))                             # the end of the stage before is subtracted as well
        if np is not None:
            types.update({T.__name__: lambda x, T=T: T(x) if x <= np.iinfo(T).max else x for T in (np.uint16, np.int32, np.uint32, np.int64, np.uint64)})
        k = ("main",) + self.TEN + ("0.56",)
        for later, b36, n in ((42000, None, 24), (42000, "1.0", 0), (60500, None, 24)):
            runs = {q: self.steps(r, lambda x: x + later) for q, r in self.bed().items()}
            if b36:
                runs[k] = self.force("hold_3p0", 36, 1, b36)(runs[k])
            plain = wb.package(PLAN, list(runs.values()), TESTS)
            self.assertEqual(len(plain.files) - 1, n)
            for name, f in types.items():
                for some in ((k,), tuple(runs)):               # in one run · in all four
                    self.assertEqual(wb.package(PLAN, [self.steps(r, f) if q in some else r for q, r in runs.items()], TESTS), plain, (later, b36, name, len(some)))
        less = campaign()[RUN]._replace(face_list=(Narrow(3), campaign()[RUN].face_list[1]))                  # the number of faces is subtracted too: 15 against 3
        self.assertEqual(self.look([less])[RUN + ("hold_2p5",)], [("HOLD", {"face_list_open": {"original_count": 12}})])

    def test_V72A201_what_is_not_a_step_is_a_defect_of_its_run(self):
        """Antigravity: steps written 5100.0, or a NaN among them, left as GO or silenced the order of the records.  One check for every step, and where a hold ends is not known without it."""
        two, three = wb.HOLDS
        bad_steps = (None, float("nan"), float("inf"), -float("inf"), "5100", 5100.0, 5100.5, True, -1, (5100,), F(5100))
        rows = {s: records(s) for s in wb.HOLDS}
        for s, unseen in ((two, 2), (three, 1)):               # at 2.5 the reading breaks off: where 3.0 begins is not known either
            put = lambda m, bad: lambda r: with_hold(r, s, records=rows[s][:m] + ((bad,) + rows[s][m][1:],) + rows[s][m + 1:])                                  # noqa: E731
            why = {"input_defect": {"record_step": 1}}
            for bad in bad_steps:
                for m in (0, 60, len(rows[s]) - 1) if bad in (None, 5100.0) else (0,):
                    self.held((s, m, bad), put(m, bad), self.bed_held({"forces_not_compared": unseen}, why))
                self.held((s, bad), put(0, bad), self.own(self.COMP, {q: why for q in wb.HOLDS}), key=self.COMP)
                if bad is not None:                            # None = there is no dump (as before)
                    step = lambda r: with_hold(r, s, dump_step=bad if bad != 5100.0 else float(END[s]))       # noqa: E731
                    self.held((s, "dump", bad), step, self.bed_held({"forces_not_compared": 1}, {"input_defect": {"dump_step": 1}}))
                    self.held((s, "dump", bad), step, self.own(self.COMP, {q: {"input_defect": {"dump_step": 1}} for q in wb.HOLDS}), key=self.COMP)
            for sha256 in (sha("a dump"), None):                # no step at all: there is no dump, with a fingerprint or without; that is no defect, and nobody else is held
                self.held((s, "no dump", sha256), lambda r: with_hold(r, s, dump_step=None, dump_sha256=sha256), {RUN + (s,): ("N/A", {"no_hold_end_dump": {"": 1}})})
            self.held((s, "all of them"), lambda r: with_hold(r, s, records=tuple((float(x), p, v) for x, p, v in rows[s])), self.bed_held({"forces_not_compared": unseen}, {"input_defect": {"record_step": len(rows[s])}}))
        for bad in bad_steps[1:]:                              # where the hold begins: asked of `settle` itself, `decide` never gives it anything but a step or nothing
            self.refuse("record_step", wb.settle, rows[two], "2.5", bad)
            self.refuse("record_step", wb.settle, ((bad,) + rows[two][0][1:],) + rows[two][1:], "2.5", bad)  # one of each does not cancel
        for bad in bad_steps:
            self.held(("break", bad), lambda r: r._replace(breaks=r.breaks + ((37, bad),)), self.own(RUN, {q: {"input_defect": {"break_event": 1}} for q in wb.HOLDS}))
        # Antigravity's three
        tail = rows[three][2:]
        for name, change in (("every step a float", lambda r: self.steps(r, float)._replace(S3_step=5000, breaks=r.breaks)), ("nan, then 100", lambda r: with_hold(r, three, records=((float("nan"), "1.0", "1.0"), (100, "1.0", "1.0")) + tail)),
                             ("2.5 ends in nan, 3.0 begins at 0", lambda r: with_hold(with_hold(r, two, records=rows[two][:-1] + ((float("nan"),) + rows[two][-1][1:],)), three, records=tuple((100 * m,) + x[1:] for m, x in enumerate(rows[three]))))):
            for key in (RUN, WHOLE_BED[0]):
                got = self.look({**self.alone(), key: change(self.alone()[key])})
                self.assertEqual({(v[0][0], "record_step" in v[0][1].get("input_defect", {})) for k, v in got.items() if k[:4] == key}, {("HOLD", True)}, name)
                self.assertEqual({v[0][0] for k, v in got.items() if k[:4] in WHOLE_BED}, {"HOLD"}, name)
        runs = self.alone()                                    # an excess in a dump whose step is written 25700.0: not 'a dump of another step', which would let the neighbours leave
        runs[self.OTHER] = with_hold(self.force(three, 36, 1, "1.4")(runs[self.OTHER]), three, dump_step=25700.0)
        self.assertEqual({v[0][0] for k, v in self.look(runs).items() if k[:4] in runs}, {"HOLD"})
        self.held("no fingerprint: there is no dump, and its step is still a defect", lambda r: with_hold(r, two, dump_step=5100.0, dump_sha256=None),
                  self.own(RUN, {two: {"no_hold_end_dump": {"": 1}, "input_defect": {"dump_step": 1}}, three: {"input_defect": {"dump_step": 1}}}))

    # ── R471C-P103 ──
    def test_V72C103_a_cell_closes_in_exact_fractions(self):
        """Codex: in doubles the list of the first line was held (1.0000003e-12) and that of the second left (0.99999876e-12); in the decimals that are written it is the other way round."""
        run, plan, ring = TestV71.grid()
        for u, v, closed in (("0.9025", "0.902500000005415", True), ("0.90253", "0.9025300000054152", False)):
            self.assertEqual((wb.canon(u), wb.canon(v), abs(F(u) - F(v)) / (5 * F(u) + F(v)) <= F(1, 10 ** 12)), (u, v, closed))
            r = from_the_area_tool(run, [f._replace(A_GB_um2=v if f.face_id == ring[0] else u) for f in run.faces])
            got = {(c.verdict, str(c.why)) for c in wb.decide(plan, [r], TESTS) if c.checked}
            files = wb.package(plan, [r], TESTS).files
            self.assertEqual((got, len(files) - 1), ({("GO", "{}")}, 6) if closed else ({("HOLD", str({"face_list_open": {"open_cell": 2}}))}, 0), (u, v))
            if closed:                                         # the reader of the copy decides with the same numbers: one digit more and it refuses
                blob = next(x for n, x in files.items() if n.endswith("hold_2p5__faces.csv"))
                self.assertEqual((len(wb.read_face_copy(blob, hashlib.sha256(blob).hexdigest())), blob.count(v.encode())), (99, 1))
                more = blob.replace(v.encode(), b"0.9025000000054151")
                self.refuse("face_list_open", wb.read_face_copy, more, hashlib.sha256(more).hexdigest())
        # total area exactly 1, open part exactly 1e-12: still closed · one digit more: open
        cell = lambda a, side="1e-12": [(1, 2, "0.5", ("1.0", "0.0", "0.0")), (1, 2, a, ("-1.0", "0.0", "0.0")), (1, 2, side, ("0.0", "1.0", "0.0"))]             # noqa: E731
        for a, open_ in (("0.499999999999", []), ("0.4999999999989", [1, 2])):
            for order in itertools.permutations(cell(a)):
                self.assertEqual(wb.open_cells({1: False, 2: False}, order), open_, a)
        slant = [(1, 2, "0.5", ("0.6", "0.8", "0.0")), (1, 2, "0.49999999999875", ("-0.6", "-0.8", "0.0")), (1, 2, "6.25e-13", ("0.0", "0.0", "1.0")), (1, 2, "6.25e-13", ("0.0", "0.0", "-1.0"))]
        self.assertEqual(wb.open_cells({1: False, 2: False}, slant), [])                                      # 0.8 x 1.25e-12 of an area of 1: the limit itself, with a normal that no double writes exactly
        for turn, at_plate in (((0, 1, 2), [1, 2]), ((2, 0, 1), [1, 2]), ((1, 2, 0), [])):                      # the open part along x, y, z: a cell at a plate is not asked for z
            turned = [(i, j, A, tuple(n[k] for k in turn)) for i, j, A, n in cell("0.4999999999989", "5e-13")]
            self.assertEqual([wb.open_cells({1: b, 2: b}, turned) for b in (False, True)], [[1, 2], at_plate], turn)

    # ── R471C-P104 ──
    def two_left(self, third):
        """Codex: every bond on a face; the comparison run has two living bonds at 2.5 (31, 33), and its 3.0 dump is `third(events, forces)`."""
        less = lambda r: r._replace(bonds=tuple(b for b in r.bonds if b.bond_id != 38), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 38}) for s, h in r.holds.items()})      # noqa: E731
        runs = {k: less(r) for k, r in self.bed().items()}
        k = ("comp_fixed025",) + self.TEN + ("0.11",)
        full = runs[k].holds["hold_2p5"].forces
        full = {b: full.get(b, ("1.0", "0.5", "0.05", "0.05")) for b in (31, 33)}
        events, forces = third(tuple((b, 9000 + b) for b in range(31, 38) if b not in (31, 33)), dict(full))
        runs[k] = with_hold(with_hold(runs[k]._replace(breaks=events), "hold_2p5", forces=full), "hold_3p0", forces=forces)
        return wb.package(PLAN, list(runs.values()), TESTS), "P010_s211_W0.11_comp_fixed025"

    def test_V72C104_two_faults_do_not_say_that_two_bonds_live(self):
        """The normal force of 31 is not read and 33 has no row: two reasons outside meant two living bonds, so none had broken since 2.5 and phi of the held cell stood in the 2.5 file."""
        unread = lambda v: (None,) + v[1:]                     # noqa: E731
        worlds = {"33 broke": lambda e, f: (e + ((33, 21000),), {31: unread(f[31])}), "33 has no row": lambda e, f: (e, {31: unread(f[31])}), "31 broke": lambda e, f: (e + ((31, 21000),), {33: unread(f[33])}),
                  "neither read": lambda e, f: (e, {b: unread(v) for b, v in f.items()}), "33 broke and a bond nobody made": lambda e, f: (e + ((33, 21000),), {31: unread(f[31]), 77: f[31]}),
                  "both broke, one is still there": lambda e, f: (e + ((31, 21000), (33, 21000)), {33: f[33]})}
        packs = {name: self.two_left(f) for name, f in worlds.items()}
        first = packs["33 broke"][0].files
        for name, (pack, run) in packs.items():
            line = {x["state"]: (x["verdict"], x["reasons"]) for x in read_csv(pack.files["verdicts.csv"])[1] if x["run_id"] == run}
            self.assertEqual(line, {"hold_2p5": ("GO", ""), "hold_3p0": ("HOLD", "survivor_dump_fault")}, name)
            self.assertEqual({n for n in first if pack.files.get(n) != first[n]} | set(pack.files) ^ set(first), set(), name)                                    # every file that leaves is the same
        inside = {name: next((x["reasons"], x["reason_counts"]) for x in read_csv(pack.inside_verdicts)[1] if (x["run_id"], x["state"]) == (run, "hold_3p0")) for name, (pack, run) in packs.items()}
        self.assertEqual(inside, {"33 broke": ("exclusion_source", "exclusion_source/force_source:1"), "31 broke": ("exclusion_source", "exclusion_source/force_source:1"), "neither read": ("exclusion_source", "exclusion_source/force_source:2"),
                                  "33 has no row": ("exclusion_source;bond_missing_in_dump", "exclusion_source/force_source:1;bond_missing_in_dump:1"),
                                  "33 broke and a bond nobody made": ("exclusion_source;survivor_mismatch", "exclusion_source/force_source:1;survivor_mismatch/unknown_bond_in_dump:1"),
                                  "both broke, one is still there": ("survivor_mismatch", "survivor_mismatch/broken_bond_in_dump:1")})

    def test_V72C104_one_word_outside_three_names_inside(self):
        """All seven mixtures of the three, in both holds of the comparison arm and next to another reason: one word, once, in the place of the reasons of the table; the names and counts stay inside."""
        names = ("exclusion_source", "bond_missing_in_dump", "survivor_mismatch")
        self.assertEqual(wb.ONE_WORD, dict.fromkeys(names, "survivor_dump_fault"))
        rank = [n for n, _k, _t in wb.REASONS]
        self.assertEqual(rank[rank.index(names[0]):][:4], list(names) + ["survivor_dump_fault"])
        full = campaign()[self.COMP].holds
        for s in wb.HOLDS:
            outs = []
            for n in range(1, 4):
                for some in itertools.combinations(names, n):
                    f = {b: (None,) + v[1:] if names[0] in some else v for b, v in full[s].forces.items() if names[1] not in some or b != 37}
                    f.update({77: ("1.0",) * 4} if names[2] in some else {})
                    for note, more in (("", lambda r: r), ("no_S3_reference_dump", lambda r: r._replace(S3_dump_sha256=None))):
                        runs = {**self.alone(), self.COMP: more(with_hold(campaign()[self.COMP], s, forces=f))}
                        pack = wb.package(PLAN, list(runs.values()), TESTS)
                        pick = lambda blob: next(x for x in read_csv(blob)[1] if (x["run_id"], x["state"]) == ("P100_s311_W0.11_comp_fixed025", s))             # noqa: E731
                        out, kept = pick(pack.files["verdicts.csv"]), pick(pack.inside_verdicts)
                        self.assertEqual((out["verdict"], out["reasons"], kept["reasons"]), ("HOLD", ";".join(filter(None, (note, "survivor_dump_fault"))), ";".join(filter(None, (note,) + some))), (s, some))
                        self.assertEqual({x.split(":")[0].split("/")[0] for x in kept["reason_counts"].split(";")}, set(some) | ({note} - {""}))
                        self.assertFalse(any(x.encode() in blob for blob in pack.files.values() for x in names), (s, some))
                        if not note:
                            outs.append(pack.files)
            self.assertEqual((len(outs), {n for o in outs for n in o if o[n] != outs[0][n]}), (7, set()), s)

    # ── R471A-P202 ──
    def test_V72A202_only_radii_that_can_be_read_show_two_bonds(self):
        """31 and 32 join one pair, and both have 0.25 in the comparison arm.  Antigravity: the only main run has no radius for 31, and 'None' against '0.0693' counted as two radii."""
        main, twice = WHOLE_BED[0], {"input_defect": {"bond_twice": 1}}
        for bad in (None, "nan", "x", "", "-0.1", "0.0"):
            for ids in ((31,), (32,), (31, 32)):
                runs = {main: campaign()[main]._replace(bonds=tuple(b._replace(a_req_um=bad) if b.bond_id in ids else b for b in campaign()[main].bonds)), self.COMP: campaign()[self.COMP]}
                got = {k: v[0] for k, v in self.look(runs).items() if k[:4] in runs}
                self.assertEqual({k: v for k, v in got.items() if k[:4] == self.COMP}, dict.fromkeys(cells_of(self.COMP), ("HOLD", twice)), (bad, ids))
                self.assertEqual({(v[0], "ac_source_invalid" in v[1]) for k, v in got.items() if k[:4] == main}, {("HOLD", True)}, (bad, ids))
        same = {31: "0.07", 32: "0.0700"}                      # one radius written in two ways is one radius
        runs = {main: campaign()[main]._replace(bonds=tuple(b._replace(a_req_um=same.get(b.bond_id, b.a_req_um)) for b in campaign()[main].bonds)), self.COMP: campaign()[self.COMP]}
        self.assertEqual({k: v[0] for k, v in self.look(runs).items() if k[:4] == self.COMP}, dict.fromkeys(cells_of(self.COMP), ("HOLD", twice)))
        runs = {main: campaign()[main], self.COMP: campaign()[self.COMP]}                                     # with both radii there the two bonds are two
        self.assertEqual({v[0][0] for k, v in self.look(runs).items() if k[:4] in runs}, {"GO"})
        runs[main] = runs[main]._replace(bonds=tuple(b._replace(a_req_um=None) if b.bond_id == 35 else b for b in runs[main].bonds))                       # a radius missing elsewhere takes nothing from 31 and 32
        self.assertEqual({v[0][0] for k, v in self.look(runs).items() if k[:4] == self.COMP}, {"GO"})

    # ── R471A-P203 ──
    def test_V72A203_no_forces_from_a_source_that_failed_its_test(self):
        """Antigravity: such a run is out of the pairs, and what it does not hand in cannot disagree with its dump.  It held all eight cells."""
        two, three = wb.HOLDS
        fails, na = {"force_source_unqualified": {"fail": 1}}, {"force_source_unqualified": {"na": 1}}
        give = lambda f, *holds: lambda r: r._replace(force_source="bond_local_force", holds={s: h._replace(forces=f(h.forces)) if s in holds else h for s, h in r.holds.items()})               # noqa: E731
        nothing = {"no table": lambda f: None, "an empty table": lambda f: {}, "empty rows": lambda f: {b: (None,) * 4 for b in f}, "rows that are None": lambda f: dict.fromkeys(f)}
        no_test = wb.Tests({"dump_rebuild": FORCE_PAIRS["dump_rebuild"]}, TESTS.laguerre)
        for key in WHOLE_BED:
            for name, f in nothing.items():
                for holds in ((two, three), (two,), (three,)):
                    self.held((name, key, holds), give(f, *holds), {c: ("N/A", fails) for c in cells_of(key)}, key=key)
                self.held((name, key, "never tested"), give(f, two, three), {c: ("N/A", na) for c in cells_of(key)}, key=key, tests=no_test)
        some = {"one number": (lambda f: {b: ("1.0",) + (None,) * 3 if b == 31 else None for b in f}, {"input_defect": {"partly_read_Fn": 7}, "exclusion_source": {"force_source": 7}}, "forces_not_compared"),
                "one row": (lambda f: {31: f[31]}, {"bond_missing_in_dump": {"": 7}}, "events_against_dump"), "a list": (lambda f: [], {"input_defect": {"forces_not_a_table": 1}}, "forces_not_compared"),
                "one short row": (lambda f: {b: () if b == 31 else None for b in f}, {"input_defect": {"force_row": 1}, "exclusion_source": {"force_source": 7}}, "forces_not_compared"),
                "one text": (lambda f: {b: ("-",) + (None,) * 3 if b == 31 else None for b in f}, {"input_defect": {"force_not_a_number": 1}, "exclusion_source": {"force_source": 8}}, None)}
        for name, (f, why, tech) in some.items():              # something is handed in: judged as any other dump
            both = {s: {**fails, **({"input_defect": why["input_defect"]} if "input_defect" in why else {}), **(why if s == two else {})} for s in wb.HOLDS}
            want = self.bed_held({tech: {"events_against_dump": 7}.get(tech, 1)}, both) if tech else self.own(RUN, both)
            self.held(name, give(f, two), want)
        good = lambda f: lambda r: with_hold(r, two, forces=f(r.holds[two].forces))                           # noqa: E731   a source that passed owes its forces
        self.held("no table", good(nothing["no table"]), self.bed_held({"forces_not_compared": 1}, {"input_defect": {"forces_not_a_table": 1}}))
        self.held("an empty table", good(nothing["an empty table"]), self.bed_held({"events_against_dump": 8}, {two: {"bond_missing_in_dump": {"": 8}}}))
        self.held("empty rows", good(nothing["empty rows"]), self.own(RUN, {two: {"exclusion_source": {"force_source": 8}}}))
        word = lambda r: give(nothing["no table"], two, three)(r)._replace(force_source="by_hand")            # noqa: E731   a source nobody knows is a word that is not registered: the bed, as before
        self.held("an unknown source", word, self.bed_held({"forces_not_compared": 2}, {"force_source_unqualified": {"na": 1}, "input_defect": {"unknown_force_source": 1}}))

    # ── R471C-P201 · R471C-P301 · R471A-P301 ──
    def test_V72C201_two_arms_with_the_same_content(self):
        """All requested radii 0.25 and W 0.11 in both arms: the two S3 dumps can be the same bytes although each run made its own.  A fingerprint cannot tell that from one file read twice; both are held (a limit, named in the text)."""
        comp = campaign()[self.COMP]
        comp = comp._replace(bonds=tuple(b for b in comp.bonds if b.bond_id != 32), holds={s: h._replace(forces={b: v for b, v in h.forces.items() if b != 32}) for s, h in comp.holds.items()})             # one bond per pair
        for same, want in ((False, {("GO", "")}), (True, {("HOLD", "no_S3_reference_dump;wcheck_tech_hold")})):
            main = comp._replace(arm="main", S3_dump_sha256=comp.S3_dump_sha256 if same else sha("its own"), holds={s: h._replace(dump_sha256=sha("its own " + s)) for s, h in comp.holds.items()})
            got, n = self.verdicts([main, comp])
            self.assertEqual((set(got.values()), len(got), n), (want, 4, 0 if same else 12))

    def test_V72C301_G_above_W_before_it_is_rounded(self):
        f, bonds = two_bond_face(("0.25",), "0.19634954084936204", "0.28")
        r = wb.face_record(f, bonds, "S3", "0.28")
        self.assertEqual((r.phi, wb.canon(r.phi), wb.canon(r.G)), (1.0000000000000002, "1.0000000000000002", "0.28"))       # phi is above 1 and G is written as W
        self.assertGreater(r.key * F(math.pi), 1)

    def test_V72A301_one_pair_twice_in_a_copy(self):
        """Antigravity: two more lines for one pair, with new face ids and opposite normals, close every cell; without the number of faces nothing saw them."""
        _runs, pack = packaged()
        text = pack.files["P100_s311_W0.28_main__hold_2p5__faces.csv"].decode("utf-8")
        lines = text.split("\n")
        read = lambda rows, *n: wb.read_face_copy(*(lambda b: (b, hashlib.sha256(b).hexdigest()))("\n".join(rows).encode("utf-8")), *n)                           # noqa: E731
        bare = dict(zip(wb.COPY_COLUMNS, next(x for x in lines[1:-1] if ",pore_nbr," in x).split(",")))
        turn = {c: wb.canon(-float(bare[c])) for c in ("n_x", "n_y", "n_z")}
        line = lambda **c: ",".join(dict(bare, **c)[k] for k in wb.COPY_COLUMNS)                              # noqa: E731
        self.assertEqual(len(read(lines)), 15)
        self.refuse("face_list_duplicate", read, lines[:-1] + [line(face_id="99998"), line(face_id="99999", **turn), ""])
        first, second = (dict(zip(wb.COPY_COLUMNS, x.split(","))) for x in lines[1:3])                       # one number on two pairs is refused as before
        self.assertNotEqual((first["i"], first["j"]), (second["i"], second["j"]))
        self.refuse("face_list_duplicate", read, lines[:2] + [",".join(dict(second, face_id=first["face_id"])[k] for k in wb.COPY_COLUMNS)] + lines[3:])
        self.refuse("face_list_duplicate", read, lines[:-1] + [line(face_id="99998"), line(face_id="99999", **turn), ""], 17)                                      # the number of faces does not excuse it

    def test_V72A301_another_W_of_the_bed_shows_a_hold_without_breaks(self):
        """What the text names as following from `wcheck_normal_na`: W 0.11 leaves no file at all, and all its phi at 2.5 stand in the 3.0 copy of W 0.28, which lost no bond either."""
        full = {s: campaign()[RUN].holds[s].forces for s in wb.HOLDS}
        runs = self.alone()
        for k in MAIN_BED:                                     # nothing broke, and at 2.5 the inner normal forces are 0
            runs[k] = runs[k]._replace(breaks=(), holds={s: h._replace(forces={b: (("0.0",) + v[1:] if s == "hold_2p5" and b in (31, 32, 33, 34, 35) else v) for b, v in full[s].items()}) for s, h in runs[k].holds.items()})
        k = WHOLE_BED[0]
        runs[k] = with_hold(runs[k], "hold_3p0", dump_sha256=None)
        pack = wb.package(PLAN, list(runs.values()), TESTS)
        lines = {(x["run_id"], x["state"]): (x["verdict"], x["reasons"]) for x in read_csv(pack.files["verdicts.csv"])[1]}
        self.assertEqual([lines["P100_s311_W0.11_main", s] for s in wb.HOLDS], [("N/A", "wcheck_normal_na"), ("N/A", "no_hold_end_dump")])
        self.assertEqual([n for n in pack.files if "s311_W0.11_main" in n], [])
        copy = read_csv(pack.files["P100_s311_W0.28_main__hold_3p0__faces.csv"])[1]
        self.assertEqual({r["n_broken_cum"] for r in copy}, {"0"})
        self.assertEqual([r["phi_f"] for r in copy], [wb.canon(f["phi_f"]) for f in Text.faces(runs[k], "hold_2p5")])


class TestRegistrationText(Case):
    """The registration (v7) and its map say exactly what the module does."""
    REG = ROOT / "docs/reviews/w_ad_req04_pellet_prereg_draft_v7_20261222.md"
    MAP = ROOT / "docs/reviews/w_ad_req04_pellet_v7_changes_20261222.md"
    V6 = ROOT / "docs/reviews/w_ad_req04_pellet_prereg_draft_v6_20261221.md"

    @staticmethod
    def names(line):
        """`phi_{p10,p50}` -> phi_p10, phi_p50 (every back-quoted name of the line, in order)."""
        out = []
        for token in re.findall(r"`([^`]+)`", line):
            parts = [p.split(",") if k % 2 else [p] for k, p in enumerate(re.split(r"\{([^}]*)\}", token))]
            out += ["".join(x) for x in itertools.product(*parts)]
        return tuple(out)

    def lines(self):
        return self.REG.read_text(encoding="utf-8").split("\n")

    def line(self, start):
        hits = [x for x in self.lines() if x.startswith(start)]
        self.assertEqual(len(hits), 1, start)
        return hits[0]

    def table(self, header):
        """The body rows of the one table with this header line."""
        all_ = self.lines()
        self.assertEqual(all_.count(header), 1, header)
        k = all_.index(header) + 2
        rows = list(itertools.takewhile(lambda x: x.startswith("|"), all_[k:]))
        return [tuple(c.strip() for c in x.strip("|").split("|")) for x in rows]

    def test_column_lists_are_the_module_lists(self):
        inside = self.line("약한 입계 넘김 표의 열 (")
        self.assertEqual(self.names(inside), wb.TABLE_COLUMNS)
        self.assertEqual(self.names(self.line("면 사본의 열 (")), wb.COPY_COLUMNS)
        self.assertEqual(self.names(self.line("판정 목록의 열 (")), wb.VERDICT_COLUMNS)
        self.assertEqual(self.names(self.line("안의 판정 목록의 열 (")), wb.INSIDE_VERDICT_COLUMNS)
        for start, n in (("약한 입계 넘김 표의 열 (", len(wb.TABLE_COLUMNS)), ("면 사본의 열 (", len(wb.COPY_COLUMNS)), ("판정 목록의 열 (", len(wb.VERDICT_COLUMNS)), ("안의 판정 목록의 열 (", len(wb.INSIDE_VERDICT_COLUMNS))):
            self.assertIn(f"(차례대로 {n}", self.line(start))
        self.assertIn(f"두 열을 뺀 {len(wb.OUT_TABLE_COLUMNS)})", inside)
        out = self.line("- 구간 파단 두 열은 밖의 표에서 뺀다")
        for c in wb.INSIDE_COLUMNS:
            self.assertIn(f"`{c}`", out)

    def test_PA01_PA03_the_reasons_are_the_module_reasons(self):
        self.assertEqual(self.table("| 사유 | 판정 | 언제 |"), [(f"`{name}`", kind, text) for name, kind, text in wb.REASONS])
        self.assertEqual({kind for _n, kind, _t in wb.REASONS}, {"N/A", "HOLD"})
        source = (_THIS_DIR / "req04_weak_boundary.py").read_text(encoding="utf-8")
        used = set(re.findall(r'c\.add\("(\w+)"', source)) | {"ac_source_invalid", "run_missing", "duplicate_run", "internal_only", "not_in_plan", "wcheck_tech_hold", "wcheck_fail", "wcheck_normal_na", "input_defect", "survivor_dump_fault"}
        self.assertEqual(used, {name for name, _k, _t in wb.REASONS})         # nothing holds a cell under a name the text does not have

    def test_PA06_the_labels_are_the_module_labels(self):
        self.assertEqual([x[0] for x in self.table("| 표지 | 언제 |")], [text for _name, text in wb.LABELS])
        text = self.REG.read_text(encoding="utf-8")
        for word in ("'n = 2'", "'n = 1'", "'점검 없음'", "'생존 결합 한정'", "'출력 (예비)'", "'반경 규칙을 바꾼 짝 비교'", "'압력 · 제하 이력 없음 · 요청 ③ 미충족'"):
            self.assertIn(word, text)                          # the label words the registration already had …
            self.assertTrue(any(word.strip("'").replace("2", "{n}").replace("1", "{n}") in t if word.startswith("'n =") else t.startswith(word.strip("'")) for _n, t in wb.LABELS), word)       # … are the ones on the files

    def test_PA02_the_sentence_is_the_module_sentence(self):
        self.assertIn(f'"{wb.SENTENCE}"', self.line("- 결과 문장 틀 (목적 문서 L36 의 꼴"))
        self.assertEqual(set(re.findall(r"\{(\w+)\}", wb.SENTENCE)),
                         {"P_fab", "P_op", "population", "orient", "n_all", "n_bonded", "phi_all", "phi_aw_all", "phi_bonded", "phi_aw_bonded", "ub_count", "ub_area", "sigma_all", "sigma_aw_all",
                          "sigma_bonded", "sigma_aw_bonded", "W", "n_break", "n_bond", "seed", "rule", "labels", "limit"})

    def test_PA04_the_comparison_arm_follows_the_main_arm(self):
        text = self.REG.read_text(encoding="utf-8")
        self.assertEqual(text.count("비교 팔은 같은 침대 주 팔의 판정을 따른다"), 1)                 # stated once …
        self.assertIn("그 침대의 S4 칸을 모두 HOLD 하고 (주 팔 세 런과 비교 팔 · 두 유지", self.line("  - G-S4-4 W 무관 점검"))       # … and ① and O17 say the same
        self.assertIn("같은 침대 주 팔이 `fail` 이거나 `wcheck_tech_hold` 면 비교 팔의 두 칸도 HOLD", self.line("| O17 |"))
        self.assertIn("실제로 쓴 힘 출처의 시험 결과", self.line("- F_n,f = 그 걸음의 결합 법선 힘"))        # PA7-05: one meaning, in both places
        self.assertIn("실제로 쓴 힘 출처의 시험 결과", self.line("  - G-S4-2 힘 출처"))

    def test_limiting_sentence_and_share_sentence(self):
        text, old = self.REG.read_text(encoding="utf-8"), self.V6.read_text(encoding="utf-8")
        self.assertIn(f'"{wb.LIMIT_STATEMENT}"', text)
        share = re.search(r"이 등록의 몫 = [^\n]*?손상 길이는 내지 않는다\.", old).group(0)
        self.assertEqual((text.count(share), "문장 맞음" in text), (2, True))              # head and section 0, word for word

    def test_every_named_reason_is_in_the_text(self):
        text = self.REG.read_text(encoding="utf-8")
        for name in ("ac_missing", "ac_not_a_number", "ac_nonfinite", "ac_nonpositive", "ac_ge_R", "a_used_ge_R", "normal_na", "normal_only", "normal_not_unit", "force_source", "zero_area",
                     "no_face", "qa_eq_min", "qa_eq_max", "no_bonded_face_in_bin", "no_face_in_bin", "bonded_only_row", "boundary_row", "wcheck_na_breaks", "wcheck_no_pair",
                     "bond_list_sha256", "log_radius_bins", "linear80_radius_bins", "decide", "package", "read_face_copy", "area_quantiles", "count_quantiles", "verdicts.csv", "__sentences.txt",
                     "face_list_sha256", "n_bond_S3_list", "n_bond_S3_on_face"):
            self.assertIn(f"`{name}`", text)
        for name in ("normal_not_unit", "a_used_ge_R", "force_source", "zero_area", "ac_not_a_number"):                  # and the module really uses these words
            self.assertIn(f'"{name}"', (_THIS_DIR / "req04_weak_boundary.py").read_text(encoding="utf-8"))
        for word in wb.PRESSURE_HISTORY + wb.RHO_CLASSES + tuple(wb.FORCE_SOURCES):
            self.assertIn(word, text)

    def test_every_test_named_in_the_map_exists(self):
        have = {n for c in unittest.defaultTestLoader.loadTestsFromModule(sys.modules[__name__]) for t in c for n in [t.id().rsplit(".", 1)[1]]}
        named = set(re.findall(r"`(test_[A-Za-z0-9_]+)`", self.MAP.read_text(encoding="utf-8")))
        self.assertEqual(named - have - {"test_req04_weak_boundary"}, set())
        self.assertEqual({n for n in have if re.match(r"test_(G\d_)?(PA\d\d_)", n)} - named, set())                    # every test written for a PA7 finding is in the map
        self.assertEqual({n for n in have if n.startswith("test_V71")} - named, set())                               # and every test written for v7.1
        findings = {f"C{x}" for x in (101, 102, 103, 201, 202, 203, 204, 301, 302, 303)} | {f"A{x}" for x in (201, 202, 203, 204, 301)}
        self.assertEqual({m.group(1) for n in have for m in [re.match(r"test_V71([CA]\d{3})_", n)] if m}, findings)     # each of the fifteen findings has at least one
        self.assertEqual({m.group(1) for n in have for m in [re.match(r"test_PA71_(\d\d)_", n)] if m}, {f"{k:02d}" for k in range(1, 14)})                # and each of the thirteen of the attack on v7.1
        self.assertEqual({n for n in have if n.startswith("test_V72")} - named, set())                               # and every test written for v7.2, at least one for each of its ten findings
        self.assertEqual({m.group(1) for n in have for m in [re.match(r"test_V72([CA]\d{3})_", n)] if m}, {"C101", "C102", "C103", "C104", "C201", "C301", "A201", "A202", "A203", "A301"})

    def test_PA17_the_map_carries_the_fingerprint_of_this_text(self):
        head = self.MAP.read_text(encoding="utf-8").split("\n---\n")[0]
        self.assertIn(hashlib.sha256(self.REG.read_bytes()).hexdigest(), head)
        self.assertIn(hashlib.sha256(self.V6.read_bytes()).hexdigest(), head)

    def test_new_numbers_in_the_text_are_what_the_module_gives(self):
        text = self.REG.read_text(encoding="utf-8")
        want = []
        rules = {r: wb.compare_radius_rules(r, "0.5") for r in ((0.005, 0.35), (0.01, 0.35), (0.05, 0.25))}
        L = {r: (c["linear80"]["weakest_phi_ratio"], c["linear80"]["weakest_F_ratio"], c["log"]["n_bins"]) for r, c in rules.items()}
        a, b, c = L.values()
        want += [f"범위 0.005–0.35 µm 이면 선형 80 = {a[0]:.2f} · {a[1]:.2f} 배 ↔ 로그 {a[2]} 구간", f"0.01–0.35 이면 {b[0]:.2f} · {b[1]:.2f} ↔ 로그 {b[2]} 구간",
                 f"0.05–0.25 이면 {c[0]:.2f} · {c[1]:.2f} ↔ 로그 {c[2]} 구간", " · ".join(str(math.ceil((hi - lo) / (0.04 * lo) - 1e-9)) for lo, hi in rules) + " 구간"]
        u = float(wb.log_radius_bins([0.05, 0.25], "0.5").a_used[0])
        want += [f"n = {c[2]} · 0.05 의 구간 값 {u:.7f} (+{(u / 0.05 - 1) * 100:.2f} %) → φ {(u / 0.05) ** 2:.3f} 배 · F_rc {(u / 0.05) ** 1.5:.3f} 배"]
        lin = float(wb.linear80_radius_bins([0.05, 0.25]).a_used[0])
        want += [f"계수 반경 {lin:.5f} 로는 {(0.25 / lin) ** 2:.2f} · {(0.25 / lin) ** 1.5:.2f}", f"{u:.6f} 로는 {(0.25 / u) ** 2:.2f} · {(0.25 / u) ** 1.5:.2f} 배"]
        dash = lambda x: x.replace("-", "–")                   # noqa: E731
        span = lambda a, p: dash(between((0.25 / a) ** p, p, 2 if a < 0.25 else 3))                                      # noqa: E731  (ends rounded outward)
        want += [f"{span(0.07, 2)} · {span(0.07, 1.5)} 과 {span(0.30, 2)} · {span(0.30, 1.5)} 안", f"{span(0.07, 2)} · {span(0.05, 2)} 배", f"φ {span(0.07, 2)} (요청 반경 0.07 µm) · {span(0.05, 2)} (0.05 µm) 배",
                 f"φ_f · G_face 는 {dash(between(1.0, 2, 4))} 배", f"F_rc · σ_face 는 {dash(between(1.0, 1.5, 4))} 배", f"(넓이 {dash(between(1.0, 2, 4))} 배", f"MDR 접촉 값에서 {dash(between(1.0, 2, 4))} 배 · σ_face · F_rc 는 {dash(between(1.0, 1.5, 4))} 배 안",
                 f"가장 작은 결합은 {(float(wb.log_radius_bins([0.01, 0.35], '0.5').a_used[0]) / 0.01) ** 2:.6f} 배", "φ · G_face 가 4.04 % · σ_face 가 3.02 % 까지"]
        self.assertEqual((between(1.0, 2, 4), between(1.0, 1.5, 4)), ("0.9611-1.0404", "0.9707-1.0302"))
        small = [wb.face_record(*two_bond_face((0.25,), x), "S3", "0.11").phi for x in ("0.10", "0.059")]
        want += [f"A_GB 0.10 µm² → φ {small[0]:.3f} · G_face {small[0]:.3f} W · A_GB 0.059 µm² → {small[1]:.3f} · {small[1]:.3f} W"]
        Frc = lambda a, W: float(wb.critical_force_nN(a, W)) / 1000.0                             # noqa: E731
        pair = [(Frc(x, 0.11) + Frc(0.25, 0.11), max(Frc(x, 0.11) * (x + 0.25) / x, Frc(0.25, 0.11))) for x in (0.10, 0.12)]
        want += [f"합 {pair[0][0]:.2f} µN · 피크 {pair[0][1]:.2f} µN (합이 {(pair[0][0] / pair[0][1] - 1) * 100:.1f} % 크다)",
                 f"{pair[1][0]:.2f} · {pair[1][1]:.2f} ({(pair[1][0] / pair[1][1] - 1) * 100:.1f} %)"]
        a_eq = math.sqrt((0.10 ** 2 + 0.25 ** 2) / 2.0)
        two = [wb.face_record(*two_bond_face(x, "0.322"), "S3", "0.11") for x in ((0.10, 0.25), (a_eq, a_eq))]
        want += [f"({a_eq:.6f}, {a_eq:.6f}) µm", f"φ_f {two[0].phi:.6f} 이 같지만 σ_face 는 {two[0].sigma:.2f} ↔ {two[1].sigma:.2f} MPa",
                 f"1 + 7√7 = {1 + 7 * math.sqrt(7):.2f} ↔ 10√5 = {10 * math.sqrt(5):.2f}", f"{1 / 0.134:.2f} 배 갈린다", f"1/0.91 = {1 / 0.91:.4f} 배"]
        rows, _recs = three_equal_faces()                      # the sentence example and the missing-face example
        only = next(r for r in rows if (r["orient_bin"], r["population"], r["rows"]) == ("all", "inner", "bonded_faces"))
        lone = wb.face_record(*two_bond_face((0.2,), "0.322"), "S3", "0.11").phi
        want += [f"결합 있는 면만으로 {float(only['sigma_face_p50_MPa']):.1f} MPa 이고 φ 의 p10 은 0 과 {float(only['phi_p10']):.2f} 이다", f"φ 의 p10 이 0 에서 {lone:.3f} 으로 바뀌는데", f"단위로는 {0.8 / math.sqrt(0.8):.3f} 로 위 구간"]
        e4 = lambda lo, hi, W: f"{0.966 / Frc(hi, W):.2f}–{0.966 / Frc(lo, W):.2f}"                # noqa: E731   3.0 MPa x 0.322 um2
        w = 1.02
        want += [f"= {e4(.05, .07, .11)} (W 0.11) · {e4(.05, .07, .56)} (W 0.56) · 100 MPa = {e4(.14, .20, .11)} · {e4(.14, .20, .56)} · 400 MPa = {e4(.24, .30, .11)} · {e4(.24, .30, .56)}",
                 f"10 MPa {e4(.05 / w, .07 * w, .11)} · {e4(.05 / w, .07 * w, .56)}"]
        beds, phi, sig = ((.05, .07), (.14, .20), (.24, .30)), lambda a: math.pi * a * a / 0.322, lambda a, W: Frc(a, W) / 0.322
        three = lambda f, w=1.0: [(f(lo / w), f(hi * w)) for lo, hi in beds]                      # noqa: E731
        r2, r0 = lambda x: f"{x[0]:.2f}–{x[1]:.2f}", lambda x: f"{x[0]:.0f}–{x[1]:.0f}"
        g = lambda W, w=1.0: [f"{W * x:.3f}–{W * y:.3f}" if k == 0 else f"{W * x:.2f}–{W * y:.2f}" for k, (x, y) in enumerate(three(phi, w))]        # noqa: E731
        p0 = [r2(x) for x in three(phi)]
        want += [f"10 MPa {p0[0]} · 100 MPa {p0[1]} · 400 MPa {p0[2]}", "φ_f " + " · ".join(r2(x) for x in three(phi, w))]
        for W in (0.11, 0.56):
            want += [f"(W {W}) ≈ " + " · ".join(r0(x) for x in three(lambda a: sig(a, W))) + " MPa", f"(W {W}) " + " · ".join(r0(x) for x in three(lambda a: sig(a, W), w)) + " MPa",
                     f"(W {W}) ≈ " + " · ".join(g(W)) + " J/m²", f"(W {W}) " + " · ".join(g(W, w)) + " J/m²"]
        self.assertEqual([x for x in want if x not in text], [])

    def test_V71C301_the_contact_area_gives_the_requested_radius_only(self):
        """An equation stood in three places although a bond's area is counted with the used radius: 0.05 um is used as 0.0509910586642, 1.0400 times the contact area."""
        used = wb.log_radius_bins(["0.05", "0.25"], "0.5").a_used[0]
        self.assertEqual((used, round(float((F(used) / F("0.05")) ** 2), 4)), ("0.0509910586642", 1.04))
        text = self.REG.read_text(encoding="utf-8")
        for line in (x for x in text.split("\n") if "결합 면적 = MDR 접촉 면적" in x):
            self.assertIn("'결합 면적 = MDR 접촉 면적' 은 구간 오차가 없을 때의 값이고", line)                       # the one place that says when it would hold
        self.assertIn("주 팔은 MDR 접촉 면적에서 요청 반경을 얻고, 결합 면적에는 계수 반경을 쓴다", self.line("- 지위: φ_f 는 DEM 결합망의 기하"))
        self.assertIn("주 27 런은 MDR 접촉 면적에서 요청 반경을 얻고, 결합 면적에는 그 로그 구간의 계수 반경을 쓴다", self.line("**48 MPa 회신 한정 [G10]**"))
        self.assertIn("주 팔의 요청 반경은 MDR 접촉 면적에서 얻는다", self.line("- [v6 · 목적 정정] σ_face · G_face 는 입력"))

    def test_V71C302_the_bound_is_checked_on_the_twelve_digits(self):
        """The ideal formula (a ratio of at least 1/1.02, the smallest radius moves up) speaks of the centre before it is rounded; the check does not."""
        b = wb.log_radius_bins(("0.1", "0.104040000000001"), "0.5")
        self.assertEqual((b.n_bins, b.a_used), (1, ("0.102", "0.102")))
        self.assertTrue(F("0.98") < F("0.102") / F("0.104040000000001") < 1 / F("1.02"))
        self.assertEqual(wb.log_radius_bins(("0.1000000000001", "0.1000000000002"), "0.5").a_used, ("0.1", "0.1"))                 # here the smallest one moves down
        u = [F(wb.log_radius_bins(x, "0.5").a_used[m]) for x, m in ((("0.1", "0.10404"), 0), (("0.096117", "0.1"), 1))]                  # the same request in two beds
        self.assertTrue((u[0] - u[1]) / F("0.1") <= F("0.04") < (u[0] - u[1]) / u[1])
        rule = next(x for x in self.lines() if "**계수 반경 = 로그 간격 구간**" in x)
        for piece in ("이상식의 하한 (1/1.02) 과 최솟값 이동 방향 (가장 작은 반경은 위쪽으로 옮겨 간다) 은 반올림 전 설명이다.", "판정은 12 자리 값과 요청값의 상대 오차로 하며, 침대 간 차의 분모도 같은 요청값이다"):
            self.assertIn(piece, rule)
        self.assertIn("두 침대 사이의 차는 그 같은 요청값의 4 % 까지", self.line("| O22 |"))

    def test_V71_the_rules_stand_in_the_text(self):
        """The sentences the reviewers proposed, each in the clause it belongs to."""
        G = {k: self.line(f"  - G-S4-{k} ") for k in (1, 3, 4, 6)}
        for where, pieces in ((G[4], ("실패 시에는 실패 성분과 미확인 성분을 따로 기록하고",
                                      "`normal_only` 는 법선 통과 때만 쓴다", "비교 팔의 실행 설정도 같은 검사를 받는다", "dt 는 주 팔과 달라도 된다")),
                              (G[6], ("이 0 검사는 S3 원목록 길이에 적용한다", "연계 면을 가진 결합 수는 별도 기록한다")),
                              (G[1], ("구간 시작과 출력 주기에서 첫 기대 걸음을 독립 산출하고, 선두가 없으면 (ㄱ) 실패로 둔다",)), (G[3], ("면 수 · 지문이 따로 적은 원목록과 다르거나 그 기록이 없으면 기술 HOLD (`face_list_open`",)),
                              (self.line("- 결과 문장 틀 (목적 문서 L36 의 꼴"), ("수와 넓이의 미결합 몫도 백분율로 바꾼 뒤 유효숫자 세 자리에서 한 번만 짝수 반올림한다", "분자가 양수이면 0 으로 쓰지 않는다")),
                              (self.line("- 면 목록 [v7 · Q1"), ("닫힘은 누락 검출의 **필요 검사**다", "상쇄되는 누락은 별도 원목록과 면 번호 · 개수 · 지문을 대조한다")),
                              (self.line("- φ_f = Σ_(그 면의 생존 결합 i)"), ("절삭 보조열만 최종 상한 1 을 보장하며 원 φ 는 자르지 않는다",)),
                              (self.line("- [v7.1 · C-P103 · 1저자 12-22 Q2]"), ("사유별 원수와 세부 시점은 내부 목록에만 둔다.", "외부 비 GO 행에는 판정과 허용된 사유 부류만 적는다.")),
                              (self.line("- 표의 마지막 줄 [v7 · PA7-03]"), ("번호 (입자 · 면 · 결합) 는 양의 정수다",)),
                              (self.line("- 자기 확인: "), ("판정 목록의 `faces_sha256` 을 넣고", "단독 사본 검증은 `population == inner` 인 면의 끝점만 안쪽 입자로 복원하므로"))):
            for piece in pieces:
                self.assertEqual(where.count(piece), 1, piece)

    def test_PA71_the_rules_stand_in_the_text(self):
        """What the module does with the findings of the attack on v7.1, each in the clause it belongs to and only once there."""
        G = {k: self.line(f"  - G-S4-{k} ") for k in (1, 2, 4, 6)}
        for where, pieces in ((self.line("- **확정된 침대 결함은 다른 결함에 묻히지 않는다**"), ("런마다 · 짝마다 따로 세어 모두 모은다", "못 보았다는 것 자체를 그 침대의 `wcheck_tech_hold` 로 건다", "비교 팔 자신의 결함은 그 두 칸에만 걸고",
                                      "㉠ 그 런의 입력이 없다 ㉡ 유지 끝 걸음의 덤프가 없다", "㉢ S3 뒤 그 유지 끝까지 등록한 꼴의 파단 사건이 있다 ㉣ 힘 출처 시험을 못 넘었다 ㉤ S3 결합이 없다", "그때도 그 런의 비유한 힘 · 설정과 목록의 어긋남은 그대로 센다")),
                              (self.line("- 표의 마지막 줄 [v7 · PA7-03]"), ("어느 유지의 입력에서 나왔든 그 런의 두 칸 (2.5 · 3.0) 을 다 막는다", "많아야 18 자리", "은 있는 값이고, 그 자체로 침대 전체의 `wcheck_tech_hold` 다", "10⁻²⁸⁰ µm² 아래 · 10²⁸⁰ µm² 위",
                                                                              "걸음까지 같으면 한 번 끊긴 것으로 치고, 걸음이 다르면 어느 쪽도 파단으로 치지 않는다")),
                              (G[1], ("0 이상의 정수가 아니면", "p_vir 는 창 안에서만 본다")), (G[2], ("가운데 둘의 지문이 같으면 한 파일을 두 번 읽은 것으로 본다",)),
                              (G[4], ("**줄이 없는** 생존 결합은 못 읽은 결합이 아니다", "**자기 사유가 하나도 없음**", "은 비교 팔까지 네 런이 같다", "결합의 번호 · i · j 도 주 팔과 같아야 한다")),
                              (G[6], ("덤프에 줄이 없으면 `bond_missing_in_dump`", "끊긴 결합의 줄이 값 없이 남은 것은 덤프에 없는 것과 같다")),
                              (self.line("- 면 = S3 에서 센 Laguerre 면"), ("같은 쌍에 요청 반경까지 같은 결합이 둘이면 한 결합을 두 번 적은 것으로 보고",)),
                              (self.line("- 판정 목록 [v7 · PA7-01]"), ("이름의 글자 차례로 (팔 · 제작압 · 시드 · W) · 들어온 차례와 무관",)),
                              (self.line("- [v7.1 · C-P103 · 1저자 12-22 Q2]"), ("**그래도 따르는 것**", "3.0 의 누적 파단이 0 이면 넘기지 않은 2.5 칸의 결합 몫 전체가 3.0 사본과 같고, 1 이면 그 결합 하나가 2.5 유지 끝까지 끊겼는지만 모른다",
                                                                              "`wcheck_normal_na` = 그 칸 자신이 그 유지까지 파단 0 이었다", "'점검 없음' = 넘긴 런 가운데 그 유지까지 무파단인 상대가 없다"))):
            for piece in pieces:
                self.assertEqual(where.count(piece), 1, piece)

    def test_S267_the_rule_stands_in_the_text(self):
        """One bed under two names, in the clause of the bed check; and what F_rc is compared with, in both places."""
        self.assertEqual(self.line("  - G-S4-4 ").count("서로 다른 두 침대 (제작압 · 시드) 의 면 목록이 같으면 한 침대를 두 이름으로 읽은 것이다"), 1)
        self.assertEqual(self.line("  - G-S4-3 ").count("그 W 와 §5 규칙의 계수 반경으로 다시 센 값과 다르면"), 1)
        self.assertIn("§5 규칙의 계수 반경", dict((name, text) for name, _kind, text in wb.REASONS)["coefficient_mismatch"])

    def test_V72_the_rules_stand_in_the_text(self):
        """What the module does with the ten findings on v7.1, each in the clause it belongs to and only once there; the rule it replaces is gone."""
        G = {k: self.line(f"  - G-S4-{k} ") for k in (2, 4, 6)}
        for where, pieces in ((self.line("- **확정된 침대 결함은 다른 결함에 묻히지 않는다**"), ("**힘 성분은 한 런의 한 유지에서 생존 결합 전부에 있거나 하나도 없다.**", "하나도 없으면 그 항만 견주지 않는다", "그 런의 `input_defect` 이고, 주 팔이면 그 침대의 `wcheck_tech_hold` 다",
                                      "한 힘 성분이 생존 결합의 일부에만 있음", "S3 · 압력 기록 · 덤프의 걸음이나 힘 출처 이름이 등록한 꼴이 아님", "㉣ 의 런이 그 유지의 힘을 비워 두면 (힘 표가 없거나 줄이 모두 비었으면) 덤프와 견줄 것이 없다 — 어긋남으로 세지 않고 그 런의 두 칸만 넘기지 않는다")),
                              (self.line("- 표의 마지막 줄 [v7 · PA7-03]"), ("**들어오는 걸음** (S3 기준 덤프 · 파단 사건 · 압력 기록 · 유지 끝 덤프) 은 모두 한 검사를 지난다: 참/거짓이 아닌 0 이상의 정수다.", "더하고 빼고 견주기 전에 파이썬 정수로 바꾼다", "그 값은 없는 것으로 친다")),
                              (G[2], ("지문은 내용이 같다는 것만 말한다",)), (G[4], ("어느 한 런에 없는 성분은 견주지 않는다 (그 항 N/A).", "일부에만 있는 덤프는 짝을 만들지 않고 그 침대를 막는다")),
                              (G[6], ("밖의 목록에는 `exclusion_source` · `bond_missing_in_dump` · `survivor_mismatch` 를 `survivor_dump_fault` 한 낱말로 적는다",)),
                              (self.line("- 면 목록 [v7 · Q1"), ("닫힘은 정본 글자가 적은 십진수의 정확한 분수로 정한다: 성분마다 10¹² × \\|Σ A_GB n_k\\| ≤ Σ A_GB 면 닫힌 칸이다 (같으면 닫힘).",)), (self.line("| O24 |"), ("정본 십진수의 정확한 분수로 · 같으면 닫힘",)),
                              (self.line("- 면 = S3 에서 센 Laguerre 면"), ("양수로 읽히는 요청 반경만 증거가 된다",)), (self.line("- φ_f = Σ_(그 면의 생존 결합 i)"), ("반올림 전 G_face 는 W 보다 크다 — 저장 정밀도에서는 둘이 같아 보일 수 있다",)),
                              (self.line("| S4 | 유지 끝 덤프 |"), ("한 힘 성분은 그 결합들 전부에 있거나 하나도 없다", "하나는 예외다: W 0.11 이고 요청 반경이 모두 0.25 인 주 팔 런은 비교 팔 런과 입력이 같아")),
                              (self.line("- 판정 목록 [v7 · PA7-01]"), ("생존 결합과 덤프에 대한 셋은 한 낱말 `survivor_dump_fault`",)),
                              (self.line("- [v7.1 · C-P103 · 1저자 12-22 Q2]"), ("**생존 결합과 덤프에 대한 세 사유는 밖에 `survivor_dump_fault` 한 낱말로 한 번만 적는다**", "파단 0 인 유지는 같은 침대의 다른 W 런의 사본으로도 보인다", "이 낱말 하나로는 살아 있던 결합의 수도 파단의 유무도 정해지지 않는다", "③ `wcheck_fail`")),
                              (self.line("- 자기 확인: "), ("한 쌍 (i · j) 의 면이 둘인 줄",)), (self.line("- [v7.2 · R471C-P201] 두 덤프의 지문이 같다는 것은"), ("그때도 두 팔을 막는다", "실행기는 바꾸지 않는다"))):
            for piece in pieces:
                self.assertEqual(where.count(piece), 1, piece)
        text = self.REG.read_text(encoding="utf-8")
        for gone in ("초과가 확정되지 않는 것이다", "미측정 경계 성분이 있어도 초과다", "④ 비교 팔의 `survivor_mismatch`", "같은 바이트가 될 수 없다"):
            self.assertNotIn(gone, text)
        for name in ("R471C-P101", "R471C-P102", "R471C-P103", "R471C-P104", "R471C-P201", "R471C-P301", "R471A-P201", "R471A-P202", "R471A-P203", "R471A-P301"):
            self.assertRegex(text, r"\[v7\.2 · [^\]]*" + name)                                            # every finding marks the place it changed

    def test_V72_the_new_numbers_in_the_text_are_what_the_module_gives(self):
        text, out = self.REG.read_text(encoding="utf-8"), examples()
        line = {k: [x for x in out if x.startswith(k)] for k in ("37", "38", "39")}
        self.assertEqual({k: len(v) for k, v in line.items()}, {"37": 1, "38": 2, "39": 1})
        ratio = [re.search(r"area ([0-9.e-]+) in exact fractions, ([0-9.e-]+) in doubles -> (\w+)", x).groups() for x in line["38"]]
        round8 = lambda x: f"{Decimal(x) * 10 ** 12:.7f}".rstrip("0")                                       # noqa: E731   in units of 1e-12
        want = [f"배정밀도로 셈하면 {round8(ratio[0][1])} × 10⁻¹² 이 되어 막혔다", f"비가 {round8(ratio[1][0])} × 10⁻¹² 이라 열린 칸인데, 배정밀도로는 {round8(ratio[1][1])} × 10⁻¹² 이 되어 나갔다",
                "57700 + 10000 이 67700 이 아니라 2164 가 되어", "W 0.28 → φ 1.0000000000000002 · 적힌 G_face 0.28"]
        self.assertEqual([x for x in want if x not in text], [])
        self.assertEqual((abs(F("0.9025") - F("0.902500000005415")) / (5 * F("0.9025") + F("0.902500000005415")), [x[2] for x in ratio]), (F(1, 1000000000001), ["closed", "open"]))
        self.assertIn("ends at 67700 | added in 16 bits 2164", line["37"][0])
        self.assertIn("phi 1.0000000000000002, G_face written 0.28", line["39"][0])

    def test_V71_the_new_numbers_in_the_text_are_what_the_module_gives(self):
        text, share = self.REG.read_text(encoding="utf-8"), lambda a, b: wb._percent(F(a), F(b))      # noqa: E731
        line = {x[:2]: x for x in examples()}
        run, plan, ring = TestV71.grid()
        both = []
        for faces in (run.faces, tuple(f for f in run.faces if f.face_id not in ring)):                 # the ring example, with a list the area tool itself made
            pack = wb.package(plan, [from_the_area_tool(run, faces)], TESTS)
            both.append(next(r for r in read_csv(pack.files["P010_s211_W0.11_comp_fixed025__hold_2p5__table.csv"])[1] if (r["orient_bin"], r["population"], r["rows"]) == ("nz_lt_0.5", "inner", "all_faces")))
        want = [f"안쪽 면이 {both[0]['n_face']} → {both[1]['n_face']} 개가 되고 φ 의 p10 이 {float(both[0]['phi_p10']):g} → {float(both[1]['phi_p10']):.3f} 로 바뀐다",
                f"1/5001 → {share(1, 5001)} · 1/2112 → {share(1, 2112)} · 2111/2112 → {share(2111, 2112)} · 정확히 없음 → {share(0, 1)} · 전부 → {share(1, 1)}",
                "허용 차는 0.0040004 다", "0.07 µm 면 15.48 ps · 0.25 µm 면 8.19 ps", "큰 쪽의 비 0.980392156862736 은 1/1.02 = 0.980392156862745 보다 조금 작지만 상대 오차 1.96 % 는",
                "0.102 와 0.0980392778431 이면 요청값의 3.96 % · 작은 값의 4.04 %", "유지는 15100 에서 끝난다"]
        self.assertEqual([x for x in want if x not in text], [])
        for n, pieces in (("31", ("0.0040004", "off by 0.004000401: exceed", "off by 0.0040004: pass", "F_s of no bond of one run read: na")), ("32", ("exact sums 1.0", "1.0000000000000002")),
                          ("33", ("0.980392156862736", "0.980392156862745", "1.96 %")), ("34", ("0.102 and 0.0980392778431", "3.96 %", "4.04 %")), ("35", ("ends at 15100", "5100 lost: hold ends at 15400, (ㄱ)")), ("36", ("0.07 um: 15.48 ps", "0.25 um: 8.19 ps"))):
            for piece in pieces:
                self.assertIn(piece, line[n])
        bed = [r for r in TestV71("bed").bed().values() if r.arm != "main"][0]                          # Codex's reconstruction: 8 bonds, 8 of them without a force, so nothing broke: 0.7326 follows from the 3.0 file
        faces = [f for f in Text.faces(bed._replace(breaks=()), "hold_2p5") if f["population"] == "inner"]
        self.assertIn(f"안쪽 넓이 합의 결합 몫 {math.pi * float(sum(f['a2'] for f in faces) / sum(f['A'] for f in faces)):.4f}", text)

    def test_printed_examples_are_the_output_of_this_file(self):
        blocks = [b.split("```")[0] for b in self.MAP.read_text(encoding="utf-8").split("```text\n")[1:]]
        self.assertTrue("\n".join(examples()) + "\n" in blocks, "the example block of the map is not the output of --examples")


if __name__ == "__main__":
    if "--examples" in sys.argv:
        sys.stdout.write("\n".join(examples()) + "\n")
        sys.exit(0)
    if "--selftest" in sys.argv:
        sys.argv = [a for a in sys.argv if a != "--selftest"]
    unittest.main(verbosity=1)
