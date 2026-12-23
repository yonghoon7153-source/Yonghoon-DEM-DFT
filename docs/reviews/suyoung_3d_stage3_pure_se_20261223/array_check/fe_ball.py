#!/usr/bin/env python3
"""Outside answer for touching spheres on a cubic lattice pressed flat (DEVELOPMENT_DATA_ONLY).

One eighth of one ball, finite elements that follow the material (no grid, no shared code with the engine).
By symmetry the neighbours on the sides are frictionless planes at half the lattice spacing, and the lid is a frictionless plane coming down.
--side free leaves the side planes out: one ball between two plates (the problem V4 of the engine, answered before by another program).
Eight-node bricks, constant pressure in a brick (K ln V/V0), Jaumann rate for the rest of the stress, von Mises without hardening, explicit steps.
Units: length = ball diameter, density 1, stress GPa.
"""
import argparse, json, math, sys, time
import numpy as np


def ball(n, nr, R=0.5, core=0.52, bulge=0.45):
    t = np.linspace(0, 1, n + 1)
    pts, cells = [], []

    def inner(u):
        m = u.max(-1, keepdims=True)
        w = np.tan(math.pi / 4 * np.divide(u, np.where(m > 0, m, 1))) * m
        r = np.linalg.norm(w, axis=-1, keepdims=True)
        round_ = np.where(r > 0, w / np.where(r > 0, r, 1), 0) * m * 1.2
        return core * R * ((1 - bulge) * u + bulge * round_)

    def add(P):
        a, b, c = P.shape[:3]
        base = sum(len(p) for p in pts)
        pts.append(P.reshape(-1, 3))
        i, j, k = np.meshgrid(np.arange(a - 1), np.arange(b - 1), np.arange(c - 1), indexing="ij")
        f = lambda i, j, k: base + (i * b + j) * c + k
        q = np.stack([f(i, j, k), f(i + 1, j, k), f(i + 1, j + 1, k), f(i, j + 1, k), f(i, j, k + 1), f(i + 1, j, k + 1), f(i + 1, j + 1, k + 1), f(i, j + 1, k + 1)], -1)
        cells.append(q.reshape(-1, 8))

    g = np.stack(np.meshgrid(t, t, t, indexing="ij"), -1)
    add(inner(g))
    s = np.linspace(0, 1, nr + 1)
    for ax in range(3):
        a, b = np.meshgrid(t, t, indexing="ij")
        u = np.ones(a.shape + (3,)); u[..., (ax + 1) % 3] = a; u[..., (ax + 2) % 3] = b
        q = inner(u)
        d = np.tan(math.pi / 4 * u); d /= np.linalg.norm(d, axis=-1, keepdims=True)
        add((1 - s)[:, None, None, None] * q + s[:, None, None, None] * R * d)
    P, C = np.concatenate(pts), np.concatenate(cells)
    key = np.round(P / 1e-9).astype(np.int64)
    _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[first], inv.reshape(-1)[C]


GP = np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]) / math.sqrt(3)
SG = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
DN = np.stack([np.stack([SG[:, d] / 8 * np.prod([(1 + SG[:, e] * g[e]) for e in range(3) if e != d], axis=0) for d in range(3)], -1) for g in GP])   # q, node, dir


def grads(X):
    J = np.einsum("eai,qaj->eqij", X, DN, optimize=True)
    c0 = np.cross(J[..., 1, :], J[..., 2, :]); c1 = np.cross(J[..., 2, :], J[..., 0, :]); c2 = np.cross(J[..., 0, :], J[..., 1, :])
    det = (J[..., 0, :] * c0).sum(-1)
    inv = np.stack([c0, c1, c2], -1) / det[..., None, None]          # inv[j, i] = d xi_j / d x_i
    return np.einsum("qaj,eqji->eqai", DN, inv, optimize=True), det


def main():
    p = argparse.ArgumentParser()
    for k, t, d in (("--n", int, 8), ("--nr", int, 6), ("--mach", float, 0.004), ("--e", float, 22.06), ("--nu", float, 0.36), ("--sy", float, 0.30), ("--to", float, 0.95),
                    ("--damp", float, 0.5), ("--cfl", float, 0.6)):
        p.add_argument(k, type=t, default=d)
    p.add_argument("--side", choices=("die", "free", "iso_sc", "iso_fcc"), default="die"); p.add_argument("--out", required=True)
    a = p.parse_args()
    x, el = ball(a.n, a.nr)
    X = x[el]
    g, det = grads(X)
    if det.min() <= 0: sys.exit("bad mesh %g" % det.min())
    V0 = det.sum(1); mass = np.bincount(el.ravel(), np.repeat(V0 / 8, 8), len(x))
    mu = a.e / 2 / (1 + a.nu); K = a.e / 3 / (1 - 2 * a.nu); c = math.sqrt(K + 4 * mu / 3)
    print("elements %d nodes %d volume %.6f of %.6f c %.3f" % (len(el), len(x), V0.sum() * 8, math.pi / 6, c), flush=True)
    sym = [np.flatnonzero(np.abs(x[:, i]) < 1e-9) for i in range(3)]
    v = np.zeros_like(x); s = np.zeros(det.shape + (3, 3)); I = np.eye(3)
    edges = np.array([(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)])
    lid, V = 0.5, a.mach * c
    iso = a.side.startswith("iso")
    # iso: planes all round come in together; every one of them is a mirror plane of the lattice (cubic: 6 neighbours, face-centred cubic: 12)
    N = np.eye(3) if a.side == "iso_sc" else np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1]]) / math.sqrt(2)
    kv = 1.0 if a.side == "iso_sc" else 1 / math.sqrt(2)                 # volume of the eighth of the cell = kv d^3
    lids, rows, acc, sidef, t0, step, tnow, work = lid, [], 0.0, 0.0, time.time(), 0, 0.0, 0.0
    lid_end = math.pi / 6 / a.to / 2 if a.side == "die" else 0.5 * (1 - a.to) if a.side == "free" else (math.pi / 48 / kv / a.to) ** (1 / 3)
    tacc, hmark = 0.0, 0.5
    dh = (0.5 - lid_end) / 120
    dt = 0.0
    while lid > lid_end:
        if step % 10 == 0:
            Xe = x[el]
            L = np.linalg.norm(Xe[:, edges[:, 0]] - Xe[:, edges[:, 1]], axis=-1).min(1)
            thick = np.minimum(L, (det.sum(1) / np.maximum.reduce([np.linalg.norm(np.cross(Xe[:, q[1]] - Xe[:, q[0]], Xe[:, q[3]] - Xe[:, q[0]]), axis=-1) for q in ((0, 1, 2, 3), (0, 1, 5, 4), (0, 3, 7, 4))])))
            dt = a.cfl * thick.min() / c
        ramp = min(1.0, tnow * c / 2.0)
        vl = V * ramp
        G = np.einsum("eai,eqaj->eqij", v[el], g, optimize=True)      # dv_i/dx_j
        D = 0.5 * (G + np.swapaxes(G, -1, -2)); W = G - D
        dev = D - np.trace(D, axis1=-2, axis2=-1)[..., None, None] / 3 * I
        s += dt * (W @ s - s @ W + 2 * mu * dev)
        q = np.sqrt(1.5 * (s * s).sum((-1, -2)))
        s *= np.minimum(1.0, a.sy / np.maximum(q, 1e-30))[..., None, None]
        pr = K * np.log(det.sum(1) / V0)
        T = s + pr[:, None, None, None] * I
        fe = -np.einsum("eqij,eqaj,eq->eai", T, g, det, optimize=True)
        f = np.stack([np.bincount(el.ravel(), fe[..., i].ravel(), len(x)) for i in range(3)], -1)
        v = (v + dt * f / mass[:, None]) * (1 - a.damp * dt * c * 0.5)
        for i in range(3): v[sym[i], i] = 0
        new = x + dt * v
        lid -= vl * dt
        if iso:
            F, free = 0.0, new.copy()
            for _ in range(6):
                for nn in N:
                    q = new @ nn - lid; h = q > 0
                    F += (mass[h] * q[h]).sum() / dt ** 2
                    new[h] -= q[h, None] * nn
            hit = (new != free).any(1)
            v[hit] = (new[hit] - x[hit]) / dt
        else:
            hit = new[:, 2] > lid
            F = (mass[hit] * (new[hit, 2] - lid)).sum() / dt ** 2
            new[hit, 2] = lid; v[hit, 2] = (lid - x[hit, 2]) / dt
        S = 0.0
        if a.side == "die":
            for i in (0, 1):
                h = new[:, i] > 0.5
                S += (mass[h] * (new[h, i] - 0.5)).sum() / dt ** 2 / 2
                new[h, i] = 0.5; v[h, i] = (0.5 - x[h, i]) / dt
        x = new
        g, det = grads(x[el])
        acc += F * dt; sidef += S * dt; tacc += dt; work += F * vl * dt; tnow += dt; step += 1
        if det.min() <= 0:
            print("STOP a brick turned inside out at height %.4f" % (2 * lid)); break
        if hmark - lid >= dh:
            flat = 1 - 2 * lid
            dens = math.pi / 48 / (kv * lid ** 3) if iso else math.pi / 6 / (2 * lid)
            ke = 0.5 * (mass * (v * v).sum(1)).sum()
            rows.append(dict(height=2 * lid, flat=flat, D=dens, p_lid=acc / tacc / (3 * kv * lid ** 2 if iso else 0.25), f_ball=4 * acc / tacc, p_side=sidef / tacc / (0.5 * lid) if a.side == "die" else None,
                             contact=float((hit).sum()), ke_over_work=ke / max(work, 1e-30), vol=float(det.sum() / V0.sum()), step=step))
            acc = sidef = tacc = 0.0; hmark = lid
            if len(rows) % 10 == 0:
                r = rows[-1]; print("step %d D %.3f flat %.3f p/sy %.3f side/sy %s ke/w %.4f vol %.4f dt %.2e  %.0f s" % (step, dens, flat, r["p_lid"] / a.sy, "-" if r["p_side"] is None else "%.3f" % (r["p_side"] / a.sy), r["ke_over_work"], r["vol"], dt, time.time() - t0), flush=True)
    json.dump(dict(args=vars(a), elements=len(el), rows=rows), open(a.out, "w"))
    print("end", step, "steps", round(time.time() - t0), "s")


main()
