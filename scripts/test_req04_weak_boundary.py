#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""W_ad request 4 pellet registration v7 — tests for scripts/req04_weak_boundary.py.

    python3 scripts/test_req04_weak_boundary.py            # all tests
    python3 scripts/test_req04_weak_boundary.py --selftest # same (inventory entry point)
    python3 scripts/test_req04_weak_boundary.py --examples # hand examples (= the output block in the v7 map, section 4)

No server, no DEM run, no measured value: every input below is made up or is one of the reviewers' hand examples.
Test names carry the finding: C101 = R4V6C-P101 (Codex), A103 = R4V6A-P103 (Antigravity), PA01 = PA7-01 (attack review of v7).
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
    """A closed little bed: cells 1-4 inside, 5-8 at the plates; every area differs from bed to bed.  Returns [(i, j, A, n)]."""
    g = 1.0 + 0.11 * kp + 0.017 * ks
    given = [(1, 2, 0.31, (0.2, 0.1, 0.9)), (1, 3, 0.25, (0.9, 0.3, 0.2)), (1, 4, 0.11, (0.3, -0.6, 0.7)), (2, 3, 0.40, (-0.4, 0.8, -0.45)),
             (2, 4, 0.05, (0.1, 0.2, -0.97)), (3, 4, 0.22, (-0.5, -0.5, 0.71)), (5, 6, 0.17, (0.7, -0.2, 0.1)), (6, 7, 0.21, (0.1, 0.9, -0.3))]
    left = {p: [0.0, 0.0, 0.0] for p in range(1, 9)}
    out = []

    def add(i, j, v):
        size = math.sqrt(sum(x * x for x in v))
        out.append((i, j, size, tuple(x / size for x in v)))
        for k in range(3):
            left[i][k] += v[k]
            left[j][k] -= v[k]
    for i, j, A, n in given:
        size = math.sqrt(sum(x * x for x in n))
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
    return wb.RunInput(arm, P, seed, W, tuple(wb.Particle(p, wb.canon(R[p]), p > 4) for p in range(1, 9)), tuple(faces), bonds, breaks,
                       S3_STEP, sha(tag + "S3"), holds, (sha("lmp"), 8, "2.5e-05"), "dump_rebuild", "MDR")


@functools.lru_cache(maxsize=None)
def clean_runs():
    return tuple(((arm, P, s, W), raw_run(arm, P, s, W)) for P in SEEDS for s in SEEDS[P]
                 for arm, W in (("main", "0.11"), ("main", "0.28"), ("main", "0.56"), ("comp_fixed025", "0.11")))


def campaign():
    """{(arm, P_fab, seed, W): run}, 36 runs.  Untouched, all 72 cells are eligible.  (Runs are never changed in place.)"""
    return dict(clean_runs())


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
    for W in ("0.11", "0.28", "0.56"):                         # one neighbour pair with a face of no area, and a bond on it
        k = ("main", "400", "409", W)
        r = runs[k]
        a_req = [b.a_req_um for b in r.bonds] + ["0.0912"]
        bonds = tuple(b._replace(a_used_um=u, F_rc_nN=Text.F_rc(u, W)) for b, u in zip(r.bonds + (wb.RawBond(39, 3, 5, "0.0912", None, None),), Text.bins(a_req)))
        r = r._replace(faces=r.faces + (wb.RawFace(999, 3, 5, "0.0", "1.2", ("0.0", "0.6", "0.8"), ("0.0", "0.0", "0.0")),), bonds=bonds)
        for s in ("hold_2p5", "hold_3p0"):
            r = with_hold(r, s, forces={**r.holds[s].forces, 39: ("1.5", "0.1", "0.01", "0.01")})
        runs[k] = r
    k = ("main", "400", "419", "0.28")
    runs[k] = runs[k]._replace(pressure_history="G-O 대리")
    return runs


@functools.lru_cache(maxsize=None)
def packaged():
    """The mixed campaign is packaged once and only read after that → (runs, package)."""
    runs = mixed_campaign()
    return runs, wb.package(PLAN, list(runs.values()), TESTS)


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
        out["phi_area_total_cap1"] = sum(min(math.pi * float(f["a2"]), float(f["A"])) for f in use) / float(total) if use else "N/A"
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
        labels = ["출력 (예비)"]
        labels += ["반경 규칙을 바꾼 짝 비교"] * (arm != "main") + ["압력 · 제하 이력 없음 · 요청 ③ 미충족"] * (run.pressure_history != "MDR")
        labels += [f"n = {n_bed_GO}"] * (n_bed_GO < 3) + ["점검 없음 (그 런이 든 W 짝이 없다)"] * (not partners)
        labels += ["normal_only (법선만 확인 · 전단 쪽은 확인 안 됨 · 결합 생존은 네 성분에 다 기댄다)"] * bool(partners and lost)
        labels += [f"생존 결합 한정 (S3 뒤 파단 {n_dead} 건)"] * bool(n_dead)
        labels += [f"결합이 둘 이상인 면 {sum(n > 1 for n in live)} 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)"] * any(n > 1 for n in live)
        labels += [f"넓이 0 인 면 {sum(not a for a in faces.values())} 개를 뺐다"] * any(not a for a in faces.values())
        return dict(run_id=f"P{int(P):03d}_s{seed}_W{W}_{arm}", arm=arm, P_fab_MPa=P, seed=seed, W_Jm2=W, a_b_rule="a_c" if arm == "main" else "fixed_0.25",
                    a_bin_rule="log_rel2pct", a_rel_err_max=repr(float(max(abs(y - x) / x for x, y in zip(q, u)))), state=state, P_op_MPa=cls.P_OP[state],
                    s4_settled="yes", s4_wcheck="wcheck_no_pair" if arm != "main" else "pass" if partners else "wcheck_na_breaks",
                    s4_wcheck_components="na" if not partners else "normal_only" if lost else "four", force_source="dump_rebuild", force_sign_test="pass",
                    pressure_history=run.pressure_history, omitted_repulsion_class=RHO[state], n_excluded_source="0", n_excluded_geom=str(len(set().union(*why.values()))),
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
        self.assertEqual(wb.wcheck_status([P("na", "exceed", "pass", "pass")]), ("fail", "normal_na"))         # an excess is not hidden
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


class TestDecision(Case):
    """Every condition of section 7-4 with at least one bad value: which cells change, to what, and why (all other cells stay GO)."""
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
        for shift, want in ((-100, {}), (-200, {three: ("HOLD", {"input_defect": {"record_order": 1}})})):         # the first record at the very end of the 2.5 hold · one before it
            moved = tuple((s + shift, p, v) for s, p, v in records("hold_3p0"))
            self.one("where 3.0 starts", lambda r: with_hold(r, "hold_3p0", records=moved, dump_step=25700 + shift), want)
        for step, want in ((5100, {}), (5101, {two: ("HOLD", {"input_defect": {"record_order": 1}})})):
            self.one("where 2.5 starts", lambda r: r._replace(S3_step=step), want)

    def test_G2_force_source_and_dumps(self):
        every = [k + (s,) for k in two_beds() for s in ("hold_2p5", "hold_3p0")]
        for word, pairs in (("fail", (("Fn", "3.0", "-3.0"),) + FORCE_PAIRS["dump_rebuild"][1:]), ("na", FORCE_PAIRS["dump_rebuild"][:4]), ("na", ())):
            self.expect(word, two_beds(), {k: ("N/A", {"force_source_unqualified": {word: 1}}) for k in every}, wb.Tests({"dump_rebuild": pairs}, TESTS.laguerre))
        both = cells_of(RUN)
        self.one("the direct path was used although it fails its test", lambda r: r._replace(force_source="bond_local_force"), {k: ("N/A", {"force_source_unqualified": {"fail": 1}}) for k in both})
        self.one("the direct path was used and passes", lambda r: r._replace(force_source="bond_local_force"), {},
                 tests=wb.Tests(dict(FORCE_PAIRS, bond_local_force=DIRECT_PATH), TESTS.laguerre))
        self.one("an unknown source", lambda r: r._replace(force_source="N/A"), {k: ("HOLD", {"force_source_unqualified": {"na": 1}, "input_defect": {"unknown_force_source": 1}}) for k in both})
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
        """All three W runs of the bed carry the same bad list, so only the radius reasons are left; every bad bond is counted."""
        bad = {31: None, 32: "nan", 33: "0.0", 34: "-0.1", 35: "0.508", 36: "0.6", 37: "x"}
        runs = two_beds()
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(bonds=tuple(b._replace(a_req_um=bad.get(b.bond_id, b.a_req_um)) for b in runs[k].bonds))
        why = {"ac_source_invalid": {"ac_missing": 1, "ac_nonfinite": 1, "ac_nonpositive": 2, "ac_ge_R": 2, "ac_not_a_number": 1}}
        self.expect("seven bad radii", runs, {k: ("HOLD", why) for k in cells_of(*MAIN_BED)})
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
            self.assertEqual(got, [("HOLD", {"face_list_open": {"": n_open}})], (f.i, f.j))
        both = cells_of(RUN)
        self.one("the faces of a whole cell", lambda r: r._replace(faces=tuple(f for f in r.faces if 7 not in (f.i, f.j))), {k: ("HOLD", {"face_list_open": {"": 4}}) for k in both})
        for name, change in (("a face twice", lambda f: f + (f[0]._replace(face_id=1),)), ("one id twice", lambda f: f + (f[0]._replace(j=8),)), ("i = j", lambda f: f + (f[0]._replace(face_id=1, j=1),)),
                             ("j < i", lambda f: f[:-1] + (f[-1]._replace(i=8, j=7),)), ("unknown particle", lambda f: f + (f[0]._replace(face_id=1, j=9),)),
                             ("unknown first particle", lambda f: f + (f[0]._replace(face_id=1, i=0),))):
            self.one(name, lambda r: r._replace(faces=change(r.faces)), {k: ("HOLD", {"input_defect": {"face_pair": 1}}) for k in both})

    def test_G3_numbers_of_the_faces_and_particles(self):
        both = cells_of(RUN)
        face = lambda **c: lambda r: r._replace(faces=(r.faces[0]._replace(**c),) + r.faces[1:])               # noqa: E731
        for name, change, why in (("not a unit vector", face(n=("0.4", "0.0", "0.8")), "normal_not_unit"), ("just not a unit vector", face(n=("0.0", "0.0", "1.000000000001")), "normal_not_unit"),
                                  ("two numbers", face(n=("0.0", "1.0")), "face_vector"), ("two numbers", face(c=("0.0", "1.0")), "face_vector"), ("negative area", face(A_GB_um2="-0.3"), "face_area"), ("no distance", face(d_um="0.0"), "face_area"),
                                  ("25 digits", face(A_GB_um2="1.000000000000000000000001"), "face_not_canonical"), ("nan", face(A_GB_um2="nan"), "face_nonfinite"), ("text", face(c=("a", "0", "0")), "face_not_a_decimal_text"),
                                  ("an unknown pressure history", lambda r: r._replace(pressure_history="측정, 안 함"), "unknown_pressure_history")):
            self.one(name, change, {k: ("HOLD", {"input_defect": {why: 1}}) for k in both})
        for name, k, bad, n in (("a radius of 0", 7, {"R_um": "0.0"}, (4, 1)), ("a word where yes or no belongs", 0, {"boundary": "inner"}, (4, 5))):      # with its faces and bonds
            self.one(name, lambda r: r._replace(particles=r.particles[:k] + (r.particles[k]._replace(**bad),) + r.particles[k + 1:]),
                     {c: ("HOLD", {"input_defect": {"particle": 1, "face_pair": n[0], "bond_pair": n[1]}}) for c in both})
        for grow, want in ((4e-13, {}), (7e-13, {k: ("HOLD", {"input_defect": {"normal_not_unit": 1}}) for k in both})):          # |n|^2 - 1 = 8e-13 and 1.4e-12
            self.one("the length of a normal", lambda r: face(n=tuple(wb.canon(float(x) * (1 + grow)) for x in r.faces[0].n))(r), want)
        self.one("a particle too many", lambda r: r._replace(particles=r.particles + (wb.Particle(9, "0.5", True),)),
                 {k: ("HOLD", {"input_defect": {"particle_count": 1}, "face_list_open": {"": 1}}) for k in both})
        self.one("a particle twice", lambda r: r._replace(particles=r.particles + r.particles[-1:]), {k: ("HOLD", {"input_defect": {"particle": 1, "particle_count": 1}}) for k in both})
        self.one("a ρ word that belongs to D3", lambda r: with_hold(r, "hold_3p0", rho_class="not_applicable_mdr_kept"), {both[1]: ("HOLD", {"input_defect": {"unknown_omitted_repulsion_class": 1}})})
        touch = campaign()[RUN]._replace(faces=(campaign()[RUN].faces[0]._replace(d_um="1.012"),) + campaign()[RUN].faces[1:])            # R 0.504 + 0.508: they touch, they do not overlap
        self.assertEqual([wb.check_run(r, TESTS, 8).faces[1, 2].s3_class for r in (touch, touch._replace(faces=(touch.faces[0]._replace(d_um="1.0119999"),) + touch.faces[1:]))], ["pore_nbr", "geo_only"])
        self.one("a face without area is not a refusal", lambda r: r._replace(faces=r.faces + (wb.RawFace(999, 3, 5, "0.0", "1.2", ("0.0", "0.6", "0.8"), ("0.0", "0.0", "0.0")),)), {})

    def test_G4_W_check(self):
        bed = cells_of(*WHOLE_BED)
        other = ("main",) + BED + ("0.56",)
        force = lambda s, b, k, f: lambda r: with_hold(r, s, forces={i: v if i != b else v[:k] + (f(v[k]),) + v[k + 1:] for i, v in r.holds[s].forces.items()})  # noqa: E731
        for k, comp in enumerate(wb.COMPONENTS):               # an excess anywhere holds the whole bed: both holds, all W, and the comparison arm
            name = f"hold_3p0/{comp}/W0.28-W0.56"
            self.one(name, force("hold_3p0", 36, k, lambda x: wb.canon(float(x) * 1.5)), {c: ("HOLD", {"wcheck_fail": {name: 1}}) for c in bed}, key=other)
        nan = {c: ("HOLD", {"wcheck_tech_hold": {"nonfinite_force": 1}}) for c in bed}
        nan[other + ("hold_2p5",)] = ("HOLD", {"wcheck_tech_hold": {"nonfinite_force": 1}, "input_defect": {"nonfinite_force": 1}})
        self.one("a force that is not finite", force("hold_2p5", 34, 1, lambda x: "nan"), nan, key=other)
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
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(setup=(exe, 1, dt))
        self.expect("one process", runs, {})
        self.one("the same dt in another spelling", lambda r: r._replace(setup=(exe, mpi, "0.000025")), {}, key=other)
        self.one("the comparison arm may have its own dt", lambda r: r._replace(setup=(exe, 4, "1e-05")), {}, key=WHOLE_BED[3])
        comp_nan = WHOLE_BED[3] + ("hold_2p5",)
        self.one("not finite in the comparison arm", force("hold_2p5", 35, 0, lambda x: "inf"), {comp_nan: ("HOLD", {"input_defect": {"nonfinite_force": 1}})}, key=WHOLE_BED[3])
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
        for W, partner in (("0.28", "0.56"), ("0.56", "0.28")):                                     # a run whose dump is not complete is nobody's partner
            for change in (lambda f: {b: v for b, v in f.items() if b != 34}, lambda f: {**f, 77: ("1.0",) * 4}):
                k, runs = ("main",) + BED + (W,), two_beds()
                runs[k] = with_hold(runs[k], "hold_2p5", forces=change(runs[k].holds["hold_2p5"].forces))
                got = {(c.key[3], c.state): (c.verdict, c.checked.qual[c.state]["s4_wcheck"]) for c in wb.decide(PLAN, list(runs.values()), TESTS) if c.checked and c.key[:3] == ("main",) + BED and c.key[3] != "0.11"}
                self.assertEqual(got, {(W, "hold_2p5"): ("HOLD", "wcheck_na_breaks"), (partner, "hold_2p5"): ("GO", "wcheck_na_breaks"), (W, "hold_3p0"): ("GO", "pass"), (partner, "hold_3p0"): ("GO", "pass")})

    def test_G6_exclusions_and_survivors(self):
        two, three = cells_of(RUN)
        less = lambda s, *ids: lambda r: with_hold(r, s, forces={b: v for b, v in r.holds[s].forces.items() if b not in ids})                    # noqa: E731
        self.one("two living bonds without a force", less("hold_3p0", 34, 36), {three: ("HOLD", {"exclusion_source": {"force_source": 2}})})
        self.one("a normal force that could not be read", lambda r: with_hold(r, "hold_3p0", forces={b: ((None,) + v[1:] if b == 34 else v) for b, v in r.holds["hold_3p0"].forces.items()}),
                 {three: ("HOLD", {"exclusion_source": {"force_source": 1}})})
        dead = ("main",) + BED + ("0.11",)
        more = lambda s, b: lambda r: with_hold(r, s, forces={**r.holds[s].forces, b: ("1.0",) * 4})                                             # noqa: E731
        self.one("the dump still has a bond that broke", more("hold_2p5", 33), {dead + ("hold_2p5",): ("HOLD", {"survivor_mismatch": {"": 1}})}, key=dead)
        self.one("the dump has a bond nobody made", more("hold_3p0", 77), {three: ("HOLD", {"survivor_mismatch": {"": 1}})})
        for name, breaks in (("a break of a bond nobody made", ((77, 9000),)), ("one bond breaks twice", ((36, 30000), (36, 30100))), ("a break before S3", ((36, 5000),))):
            got = self.look([campaign()[RUN]._replace(breaks=breaks)])[two][0]
            self.assertEqual((got[0], got[1]["input_defect"]), ("HOLD", {"break_event": 1}), name)
        got = self.look([campaign()[dead]._replace(breaks=((33, 9000),))])      # the store/local list lost the second break: the dump disagrees
        self.assertEqual(got[dead + ("hold_3p0",)], [("HOLD", {"exclusion_source": {"force_source": 1}})])
        runs = two_beds()
        for k in MAIN_BED:
            runs[k] = runs[k]._replace(bonds=(), breaks=(), holds={s: h._replace(forces={}) for s, h in runs[k].holds.items()})
        self.expect("no bond in S3", runs, {c: ("N/A", {"no_S3_bond": {"": 1}}) for c in cells_of(*MAIN_BED)})
        for name, change in (("i = j", dict(j=1)), ("j < i", dict(i=3, j=1)), ("unknown particle", dict(j=9)), ("unknown first particle", dict(i=0)), ("one id twice", dict(bond_id=32))):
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
        self.assertEqual({k: v for k, v in got.items() if v not in ([("GO", {})], [MISSING])}, {k: [("HOLD", {"duplicate_run": {"": 2}})] for k in cells_of(RUN)})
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
        common = {"no_S3_reference_dump": {"": 1}, "coefficient_mismatch": {"": 8}, "face_list_open": {"": 2}, "input_defect": {"unknown_pressure_history": 1}}
        self.expect("five things at once", runs, {RUN + ("hold_2p5",): ("HOLD", dict(common, no_hold_end_dump={"": 1})), RUN + ("hold_3p0",): ("HOLD", common)})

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
            (lambda r: with_hold(r, three, forces={b: v for b, v in r.holds[three].forces.items() if b != 34}), {three: {"exclusion_source"}}))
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
            self.assertEqual((x["reasons"], x["reason_counts"]), ("", ""))
        self.assertEqual(named, {k: hashlib.sha256(v).hexdigest() for k, v in pack.files.items() if k != "verdicts.csv"})
        self.assertEqual([tuple(x[c] for c in ("arm", "P_fab_MPa", "seed", "W_Jm2", "state", "P_op_MPa")) for x in lines],
                         [(arm, P, s, W, h, Text.P_OP[h]) for P in SEEDS for s in SEEDS[P] for arm, W in (("main", "0.11"), ("main", "0.28"), ("main", "0.56"), ("comp_fixed025", "0.11")) for h in Text.P_OP])

    def test_PA01_the_line_of_a_cell_that_stays(self):
        runs, pack = packaged()
        lines = [x for x in read_csv(pack.files["verdicts.csv"])[1] if x["verdict"] != "GO"]
        self.assertEqual(lines, [dict(dict.fromkeys(wb.VERDICT_COLUMNS, ""), run_id="P010_s223_W0.11_main", arm="main", P_fab_MPa="10", seed="223", W_Jm2="0.11", state="hold_3p0", P_op_MPa="3.0",
                                      verdict="N/A", reasons="S4_not_settled", reason_counts="S4_not_settled/(ㄱ):1", n_bed_GO="2")])
        run = campaign()[RUN]
        run = with_hold(run._replace(bonds=tuple(b._replace(F_rc_nN=None) for b in run.bonds)), "hold_3p0", records=run.holds["hold_3p0"].records[:-1])
        stray = campaign()[RUN]._replace(arm="D3")
        odd = campaign()[RUN]._replace(seed='7,"\n;')
        lines = read_csv(wb.package(PLAN, [run, stray, odd], TESTS).files["verdicts.csv"])[1]
        self.assertEqual(len(lines), 76)
        by = {(x["arm"], x["seed"], x["W_Jm2"], x["state"]): x for x in lines}
        a, b = by["main", "311", "0.28", "hold_2p5"], by["main", "311", "0.28", "hold_3p0"]
        self.assertEqual((a["verdict"], a["reasons"], a["reason_counts"]), ("HOLD", "coefficient_mismatch", "coefficient_mismatch:8"))
        self.assertEqual((b["verdict"], b["reasons"], b["reason_counts"]), ("HOLD", "S4_not_settled;coefficient_mismatch", "S4_not_settled/(ㄱ):1;coefficient_mismatch:8"))
        bad = campaign()[RUN]
        bad = bad._replace(bonds=tuple(b._replace(a_req_um={31: "0.6", 33: None, 34: "nan"}.get(b.bond_id, b.a_req_um)) for b in bad.bonds))
        for order in (1, -1):                                  # the details stand in one order, whatever the order of the list
            line = read_csv(wb.package(PLAN, [bad._replace(bonds=tuple(b._replace(bond_id=100 + order * b.bond_id) for b in bad.bonds))], TESTS).files["verdicts.csv"])[1][26 + 8]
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
                         ("출력 (예비);반경 규칙을 바꾼 짝 비교;점검 없음 (그 런이 든 W 짝이 없다);생존 결합 한정 (S3 뒤 파단 2 건);결합이 둘 이상인 면 1 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)", "3", "pure_bond_network", "MDR"))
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
        self.assertEqual({(x["state"], x["s4_wcheck"], x["handover"], x["na_reason"]) for x in rows}, {("S3", "N/A", "report_only", ""), ("hold_2p5", "wcheck_tech_hold", "HOLD", "wcheck_tech_hold"), ("hold_3p0", "wcheck_tech_hold", "HOLD", "wcheck_tech_hold;input_defect")})

    def test_PA02_the_sentence_has_both_rows_and_both_weights(self):
        rows, recs = three_equal_faces()                       # two of three equal faces are unbonded: the two readings are 0 and 51.3 MPa
        first = wb.sentences(rows, recs).split("\n")[0]
        self.assertEqual(first, "보이드 연속체가 방전 중 어느 입계부터 손상되나를 판단할 입력으로, 제작압 10 MPa 침대의 구동압 2.5 MPa 유지 끝 (지지 상태 · 보이드 없음) 결합망의 입계 면 (안쪽 면 · 모든 방위) 에서 "
                                "결합 몫 φ 의 p10 · 중앙 · p90 = 전 면 3 개 (결합 없는 면 = 0) 0 · 0 · 0.61 (수 기준) · 0 · 0 · 0.61 (넓이 가중) / 결합 있는 면 1 개 0.61 · 0.61 · 0.61 (수 기준) · 0.61 · 0.61 · 0.61 (넓이 가중) · "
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
                share = ["N/A", "N/A"] if pop == "boundary" or not sel else [f"{float(round(1000 * x) / 10):.1f}" for x in (F(len(bare), len(sel)), sum(bare, F(0)) / sum(F(f["A_GB_um2"]) for f in sel))]
                for piece in (f"제작압 {a['P_fab_MPa']} MPa 침대의 구동압 {a['P_op_MPa']} MPa 유지 끝", f"결합망의 입계 면 ({'안쪽 면' if pop == 'inner' else '경계 낀 면'} · {name_of[side]}) 에서",
                              f"전 면 {a['n_face']} 개 (결합 없는 면 = 0) {num(a, 'phi')} (수 기준) · {num(a, 'phi_aw')} (넓이 가중) / 결합 있는 면 {b['n_face']} 개 {num(b, 'phi')} (수 기준) · {num(b, 'phi_aw')} (넓이 가중)",
                              f"결합 없는 면 = 수 {share[0]} % · 넓이 {share[1]} %", f"σ_face 중앙 = 전 면 {num(a, 'sigma_face', (50,), '_MPa')} (수 기준) · {num(a, 'sigma_face_aw', (50,), '_MPa')} (넓이 가중) / 결합 있는 면 "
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
                self.assertIn(r["omitted_repulsion_class"], RHO.values())
            seen |= set(faces[0]["labels"].split(";"))
            self.assertTrue(faces[0]["labels"].startswith("출력 (예비)"))
        for _name, text in wb.LABELS:                          # every label of the list is on at least one file, and nothing else is
            hit = {x for x in seen if re.match(re.escape(text).replace(re.escape("{n}"), "[1-9][0-9]*") + r"\Z", x)}
            self.assertTrue(hit, text)
            seen -= hit
        self.assertEqual(seen, set())
        at = lambda name: read_csv(pack.files[name])[1][0]["labels"]                               # noqa: E731
        self.assertIn("전단 쪽은 확인 안 됨", at("P100_s307_W0.28_main__hold_2p5__table.csv"))
        self.assertIn("압력 · 제하 이력 없음 · 요청 ③ 미충족", at("P400_s419_W0.28_main__hold_3p0__faces.csv"))
        self.assertIn("넓이 0 인 면 1 개를 뺐다", at("P400_s409_W0.56_main__hold_3p0__faces.csv"))
        self.assertEqual(at("P100_s313_W0.28_main__hold_2p5__faces.csv"), "출력 (예비);결합이 둘 이상인 면 1 개 (σ_face = 용량의 합 · 함께 내는 피크의 위쪽)")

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
        for cols in (wb.COPY_COLUMNS, wb.TABLE_COLUMNS, wb.OUT_TABLE_COLUMNS, wb.VERDICT_COLUMNS):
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
        other = run._replace(faces=tuple(f._replace(face_id=1000 - 7 * k) for k, f in enumerate(run.faces)))
        got = wb.package(PLAN, [other], TESTS)
        name = "P100_s311_W0.28_main__hold_2p5__table.csv"
        self.assertEqual([{c: v for c, v in r.items() if c != "face_list_ref"} for r in read_csv(got.files[name])[1]], [{c: v for c, v in r.items() if c != "face_list_ref"} for r in read_csv(want.files[name])[1]])

    def test_the_numbers_of_the_particles_do_not_matter(self):
        """Numbered the other way round (9 - p) the cells at the plates come first.  A pair is still written i < j, so its normal turns round too."""
        other = lambda r: r._replace(particles=tuple(p._replace(pid=9 - p.pid) for p in r.particles), bonds=tuple(b._replace(i=9 - b.j, j=9 - b.i) for b in r.bonds),        # noqa: E731
                                     faces=tuple(f._replace(i=9 - f.j, j=9 - f.i, n=tuple(wb.canon(-float(x)) for x in f.n)) for f in r.faces))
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
        for start, n in (("약한 입계 넘김 표의 열 (", len(wb.TABLE_COLUMNS)), ("면 사본의 열 (", len(wb.COPY_COLUMNS)), ("판정 목록의 열 (", len(wb.VERDICT_COLUMNS))):
            self.assertIn(f"(차례대로 {n}", self.line(start))
        self.assertIn(f"두 열을 뺀 {len(wb.OUT_TABLE_COLUMNS)})", inside)
        out = self.line("- 구간 파단 두 열은 밖의 표에서 뺀다")
        for c in wb.INSIDE_COLUMNS:
            self.assertIn(f"`{c}`", out)

    def test_PA01_PA03_the_reasons_are_the_module_reasons(self):
        self.assertEqual(self.table("| 사유 | 판정 | 언제 |"), [(f"`{name}`", kind, text) for name, kind, text in wb.REASONS])
        self.assertEqual({kind for _n, kind, _t in wb.REASONS}, {"N/A", "HOLD"})
        source = (_THIS_DIR / "req04_weak_boundary.py").read_text(encoding="utf-8")
        used = set(re.findall(r'c\.add\("(\w+)"', source)) | {"ac_source_invalid", "run_missing", "duplicate_run", "internal_only", "not_in_plan", "wcheck_tech_hold", "wcheck_fail", "wcheck_normal_na", "input_defect"}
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
                     "bond_list_sha256", "log_radius_bins", "linear80_radius_bins", "decide", "package", "read_face_copy", "area_quantiles", "count_quantiles", "verdicts.csv", "__sentences.txt"):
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
