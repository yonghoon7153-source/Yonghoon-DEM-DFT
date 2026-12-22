#!/usr/bin/env python3
"""How far is Hertz itself from the pressed elastic sphere at the depths of V3?  DEVELOPMENT_DATA_ONLY, physics_result false.

Axisymmetric finite elements (nine-node quads, 3 x 3 Gauss points, large deformation, the engine's own elastic law: Kirchhoff
stress = 2 mu ln V + lambda tr(ln V)) of ONE sphere between two rigid, frictionless plates.  By symmetry the same answer holds for
two equal spheres pressed together: the contact plane between them is flat and carries no shear.  Upper half only (z = 0 is the
mid-plane), contact = nodes held at the plate as long as they push.  Needs scipy; no Taichi, nothing from the engine.

  python3 hertz_reference.py            writes hertz_reference.json next to this file
"""
import json
import math
from pathlib import Path

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2 / HERTZ_REFERENCE"
DEPTHS = (0.0025, 0.005, 0.01, 0.015, 0.02, 0.025, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.1, 0.12, 0.14, 0.16, 0.18, 0.2, 0.225, 0.25)   # flattening of one side / R


def shape(a, b):
    """Nine-node shape functions and derivatives at (a, b) in [-1, 1]^2."""
    q = lambda t: np.array([0.5 * t * (t - 1), 1 - t * t, 0.5 * t * (t + 1)])
    d = lambda t: np.array([t - 0.5, -2 * t, t + 0.5])
    return np.outer(q(a), q(b)).ravel(), np.outer(d(a), q(b)).ravel(), np.outer(q(a), d(b)).ravel()


def mesh(n, grade=2.0):
    """Quarter disc from the unit square (u to the equator, v to the pole), finer towards the pole u = 0, v = 1."""
    s = np.linspace(0, 1, 2 * n + 1)
    u, v = s ** grade, 1 - (1 - s) ** grade
    U, V = np.meshgrid(u, v, indexing="ij")
    X = np.stack([U * np.sqrt(1 - V ** 2 / 2), V * np.sqrt(1 - U ** 2 / 2)], -1).reshape(-1, 2)
    m = 2 * n + 1
    el = np.array([[(2 * i + a) * m + 2 * j + b for a in range(3) for b in range(3)] for i in range(n) for j in range(n)])
    idx = np.arange(m * m).reshape(m, m)
    return X, el, dict(axis=idx[0, :], mid=idx[:, 0], arc=np.unique(np.concatenate([idx[:, -1], idx[-1, :]])))


def stress(F, mu, lam):
    """First Piola-Kirchhoff stress, components rr rz zr zz tt, for F with the same components."""
    a, b, c, d, t = np.moveaxis(F, -1, 0)
    det = a * d - b * c
    b11, b12, b22 = a * a + b * b, a * c + b * d, c * c + d * d
    m, r = 0.5 * (b11 + b22), np.sqrt(0.25 * (b11 - b22) ** 2 + b12 ** 2)
    l1, l2 = m + r, m - r
    x = r / m
    beta = np.where(x > 1e-4, (np.log(l1) - np.log(l2)) / np.where(r > 0, 2 * r, 1), (1 + x * x / 3) / m)       # ln b = alpha + beta b
    alpha = 0.5 * np.log(l1 * l2) - beta * m
    lnj = np.log(det * t)
    t11, t12, t22 = mu * (alpha + beta * b11) + lam * lnj, mu * beta * b12, mu * (alpha + beta * b22) + lam * lnj
    tt = 2 * mu * np.log(t) + lam * lnj
    return np.stack([(t11 * d - t12 * b) / det, (-t11 * c + t12 * a) / det, (t12 * d - t22 * b) / det, (-t12 * c + t22 * a) / det, tt / t], -1)


class Sphere:
    def __init__(self, n, e=1.0, nu=0.25):
        self.mu, self.lam, self.star = e / 2 / (1 + nu), e * nu / (1 + nu) / (1 - 2 * nu), e / (1 - nu ** 2)
        self.X, self.el, self.sets = mesh(n)
        g, w = np.array([-math.sqrt(0.6), 0, math.sqrt(0.6)]), np.array([5, 8, 5]) / 9
        B, W = [], []
        for a, wa in zip(g, w):
            for b, wb in zip(g, w):
                N, Na, Nb = shape(a, b)
                xe = self.X[self.el]                                           # (elements, 9, 2)
                J = np.stack([np.einsum("k,ekj->ej", Na, xe), np.einsum("k,ekj->ej", Nb, xe)], 1)
                det = np.abs(np.linalg.det(J))
                G = np.linalg.solve(J, np.broadcast_to(np.stack([Na, Nb]), (len(xe), 2, 9)))                    # d N / d (r, z)
                r = np.einsum("k,ek->e", N, xe[:, :, 0])
                b5 = np.zeros((len(xe), 5, 18))
                b5[:, 0, 0::2], b5[:, 1, 0::2], b5[:, 2, 1::2], b5[:, 3, 1::2], b5[:, 4, 0::2] = G[:, 0], G[:, 1], G[:, 0], G[:, 1], N / r[:, None]
                B.append(b5)
                W.append(2 * math.pi * r * det * wa * wb)
        self.B, self.W = np.concatenate(B), np.concatenate(W)
        el9 = np.tile(self.el, (9, 1))
        self.dof = np.stack([2 * el9, 2 * el9 + 1], -1).reshape(len(el9), 18)
        self.ndof = 2 * len(self.X)
        self.u = np.zeros(self.ndof)
        arc = self.sets["arc"]
        self.arc = arc[np.argsort(np.arctan2(self.X[arc, 0], self.X[arc, 1]))]      # surface nodes from the pole outwards
        self.n_held = 1

    def assemble(self):
        F = np.einsum("gij,gj->gi", self.B, self.u[self.dof]) + np.array([1.0, 0, 0, 1.0, 1.0])
        P = stress(F, self.mu, self.lam)
        A = np.empty((len(F), 5, 5))
        h = 1e-6
        for k in range(5):
            d = np.zeros(5)
            d[k] = h
            A[:, :, k] = (stress(F + d, self.mu, self.lam) - stress(F - d, self.mu, self.lam)) / (2 * h)
        f = np.bincount(self.dof.ravel(), (np.einsum("gij,gi->gj", self.B, P) * self.W[:, None]).ravel(), self.ndof)
        K = np.einsum("gia,gij,gjb,g->gab", self.B, A, self.B, self.W, optimize=True)
        return f, sp.csc_matrix((K.ravel(), (np.repeat(self.dof, 18, 1).ravel(), np.tile(self.dof, (1, 18)).ravel())), shape=(self.ndof, self.ndof))

    def press(self, depth):
        """Plate at z = 1 - depth; returns (force on the plate, contact radius).  The surface nodes held at the plate are the first
        n_held from the pole: the outermost one must push, the next one must stay below the plate."""
        plate, arc, seen = 1.0 - depth, self.arc, set()
        height = lambda: self.X[arc, 1] + self.u[2 * arc + 1]
        self.n_held = max(self.n_held, int(np.argmin(height() > plate)))
        while True:
            held = arc[:self.n_held]
            fixed = np.concatenate([2 * self.sets["axis"], 2 * self.sets["mid"] + 1, 2 * held + 1])
            value = np.concatenate([np.zeros(len(self.sets["axis"]) + len(self.sets["mid"])), plate - self.X[held, 1]])
            free = np.setdiff1d(np.arange(self.ndof), fixed)
            for _ in range(40):
                f, K = self.assemble()
                du = np.zeros(self.ndof)
                du[fixed] = value - self.u[fixed]
                du[free] = spl.spsolve(K[free][:, free], -f[free] - K[free][:, fixed] @ du[fixed])
                self.u += du
                if np.abs(du).max() < 1e-10:
                    break
            f, _ = self.assemble()
            new = self.n_held
            if f[2 * held[-1] + 1] > 0 and new > 1:                         # the plate would have to pull
                new -= 1
            elif height()[new] > plate:
                new += 1
            if new == self.n_held or (self.n_held, new) in seen:
                return -f[2 * held + 1].sum(), self.X[held[-1], 0] + self.u[2 * held[-1]]
            seen.add((self.n_held, new))
            self.n_held = new


def hertz(depth, star):
    """Force of one flattened side: 4/3 E / (1 - nu^2) sqrt(R) depth^1.5 with R = 1."""
    return 4.0 / 3.0 * star * depth ** 1.5


def run(n, nu):
    s, out, last = Sphere(n, nu=nu), [], 0.0
    for d in DEPTHS:
        for part in np.linspace(last, d, 1 + max(1, int(math.ceil(8 * (d - last) / d))))[1:]:      # small steps for Newton
            f, a = s.press(part)
        if not np.isfinite(f):
            raise ArithmeticError("not converged")
        out.append((f / hertz(d, s.star), a))
        last = d
    return np.array(out)


def main():
    res = dict(label=LABEL, physics_result=False, what="force of one sphere between rigid frictionless plates / Hertz, large deformation, log-strain elasticity",
               flattening_per_side_over_R=list(DEPTHS), meshes=[16, 28, 44])
    for nu in (0.25,):
        r = [run(n, nu) for n in res["meshes"]]
        res[f"nu_{nu:g}"] = dict(force_over_hertz=[round(float(q), 5) for q in r[-1][:, 0]], contact_radius_over_R=[round(float(q), 4) for q in r[-1][:, 1]],
                                 change_from_middle_mesh=[round(float(q), 5) for q in r[-1][:, 0] - r[-2][:, 0]],
                                 change_from_coarse_mesh=[round(float(q), 5) for q in r[-1][:, 0] - r[0][:, 0]])
        for d, q, dq in zip(DEPTHS, r[-1], r[-1][:, 0] - r[-2][:, 0]):
            print(f"nu {nu:.2f}  flattening / R {d:.4f}  force / Hertz {q[0]:.4f}  (last mesh step {dq:+.4f})  contact radius / R {q[1]:.3f}")
    Path(__file__).with_name("hertz_reference.json").write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
