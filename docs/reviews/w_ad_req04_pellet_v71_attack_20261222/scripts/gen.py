#!/usr/bin/env python3
"""My own bed generator (closed Laguerre-like cells, any areas) → four runs of one bed, all of them good input."""
import math
import random
from decimal import Decimal
from fractions import Fraction as F

import oracle
from atk import *

A_, B_ = HOLDS


def close(faces, inner, edge):
    """faces = {(i, j): [vx, vy, vz]} (A n, i -> j).  Adds one face per inner cell to an own plate cell, then closes the plate cells in x, y over the last one."""
    def left(p):
        s = [0.0, 0.0, 0.0]
        for (i, j), v in faces.items():
            for k in range(3):
                s[k] += v[k] * ((i == p) - (j == p))
        return s
    for m, p in enumerate(inner):
        q = edge[m % (len(edge) - 1)]
        while (min(p, q), max(p, q)) in faces:
            q = edge[(edge.index(q) + 1) % (len(edge) - 1)]
        s = left(p)
        sign = 1 if p < q else -1
        faces[min(p, q), max(p, q)] = [-sign * x for x in s]
    last = edge[-1]
    for q in edge[:-1]:
        s = left(q)
        sign = 1 if q < last else -1
        faces[min(q, last), max(q, last)] = [-sign * s[0], -sign * s[1], 0.013 * q]
    return faces


def make_bed(rng, P="100", seed="311", n_in=5, n_ed=5, area=lambda g: g.uniform(0.02, 0.5), radius=lambda g: g.uniform(0.04, 0.3), p_bond=0.6, p_multi=0.15, n_nofaces=1, n_zero=1,
             breaks=True, zdir=None, grid=None, faces=None, Ws=("0.11", "0.28", "0.56"), inner_first=True):
    """Returns ({key: run}, n_particles)."""
    n = n_in + n_ed
    inner, edge = list(range(1, n_in + 1)), list(range(n_in + 1, n + 1))
    if faces is None:
        faces = {}
        for i in inner:
            for j in inner:
                if i < j and rng.random() < 0.8:
                    a = area(rng)
                    if zdir and rng.random() < 0.5:
                        z = rng.choice(zdir)
                        ph = rng.uniform(0, 2 * math.pi)
                        s = math.sqrt(1 - z * z)
                        v = [s * math.cos(ph), s * math.sin(ph), z]
                    else:
                        v = [rng.gauss(0, 1) for _ in range(3)]
                        z = math.sqrt(sum(x * x for x in v))
                        v = [x / z for x in v]
                    faces[i, j] = [a * x for x in v]
        faces = close(faces, inner, edge)
    raw, ids = [], rng.sample(range(1, 5000), len(faces) + 40)
    pairs = [p for p in faces if any(faces[p])]
    R = {p: repr(round(0.5 + 0.003 * rng.random(), 6)) for p in range(1, n + 1)}
    bonds = []
    free = [(i, j) for i in range(1, n + 1) for j in range(i + 1, n + 1) if (i, j) not in faces]
    rng.shuffle(free)
    bid = iter(rng.sample(range(1, 900), 300))
    for p in pairs:
        if rng.random() < p_bond:
            for _ in range(1 + (rng.random() < p_multi)):
                bonds.append((next(bid), *p, radius(rng)))
    zero = free[:n_zero]
    for p in zero:
        if rng.random() < 0.7:
            bonds.append((next(bid), *p, radius(rng)))
    for p in free[n_zero:n_zero + n_nofaces]:
        bonds.append((next(bid), *p, radius(rng)))
    bonded = {(i, j) for _b, i, j, _a in bonds}
    m = 0
    for (i, j), v in list(faces.items()) + [(p, None) for p in zero]:
        if v is None:
            a, nn = 0.0, (0.0, 0.6, 0.8)
        else:
            a = math.sqrt(sum(x * x for x in v))
            if not a:
                continue
            nn = tuple(x / a for x in v)
        touching = float(R[i]) + float(R[j])
        d = 0.97 if (i, j) in bonded else rng.choice((touching * 0.99, touching * 1.1))
        raw.append(wb.RawFace(ids[m], i, j, repr(a), repr(d), tuple(map(repr, nn)), tuple(repr(round(rng.uniform(0, 12), 5)) for _ in range(3))))
        m += 1
    rng.shuffle(raw)
    out = {}
    for arm, W in [("main", W) for W in Ws] + [("comp_fixed025", "0.11")]:
        req = [repr(float(a)) if arm == "main" else "0.25" for *_x, a in bonds]
        used = [repr(float(x)) for x in oracle.bins([oracle.num(x) for x in req])] if req else []
        ev = []
        if breaks and bonds:
            for b, *_x in rng.sample(bonds, rng.randint(0, min(4, len(bonds)))):
                ev.append((b, rng.choice((5001, 9000, END[A_], END[A_] + 1, 20000, END[B_], END[B_] + 1, 40000))))
        holds = {}
        force = {b: (repr((-1) ** k * (1.0 + k)), repr(0.3 + 0.01 * k), repr(0.02), repr(0.01 + 0.001 * k)) for k, (b, *_x) in enumerate(bonds)}
        for s in HOLDS:
            dead = {b for b, st in ev if st <= END[s]}
            holds[s] = wb.Hold(t.records(s), END[s], t.sha(f"{arm}{P}{seed}{W}{s}"), {b: v for b, v in force.items() if b not in dead}, rng.choice(("none", "qualified", "pure_bond_network")))
        rb = tuple(wb.RawBond(b, i, j, q, u, "%.12e" % t.map_bpm_bond(E_GPa=22.06, nu=0.356, R_um=0.5, a_um=float(u), W_Jm2=float(W)).f_rc_micro) for (b, i, j, _a), q, u in zip(bonds, req, used))
        order = list(rb)
        rng.shuffle(order)
        r = wb.RunInput(arm, P, seed, W, tuple(wb.Particle(p, R[p], p > n_in) for p in range(1, n + 1)), (), tuple(order), tuple(ev), t.S3_STEP, t.sha(f"S3{arm}{P}{seed}{W}"), holds,
                        (t.sha("lmp"), 8, "2.5e-05"), "dump_rebuild", rng.choice(("MDR", "G-O 대리")))
        r = r._replace(faces=tuple(raw))
        out[arm, P, seed, W] = r._replace(face_list=(len(raw), oracle.fingerprint(raw)))
    return out, n
