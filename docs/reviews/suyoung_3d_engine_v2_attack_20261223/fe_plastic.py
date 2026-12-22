#!/usr/bin/env python3
"""Outside answer for a yielding sphere pressed from two opposite sides.  Nothing from the engine is used (NumPy, SciPy).

Axisymmetric finite elements (nine-node quads, 3 x 3 Gauss points, large deformation), the same law as the engine's text says:
Kirchhoff stress = 2 mu eps + lambda tr eps with the elastic log strain eps, von Mises yield |dev eps| <= Y / (sqrt(6) mu), no hardening,
exponential return.  Upper half of the sphere (z = 0 is the mirror plane between the two pressed sides).
Counter-body: rigid flat plate (= equal sphere, or wall) or rigid sphere of radius RIGID x R (AM against SE), frictionless or Coulomb.
Contact by penalty at Gauss points of the surface edges.

  python3 fe_plastic.py --rigid inf --mu 0    --mesh 24   # SE on wall, SE on SE
  python3 fe_plastic.py --rigid 6   --mu 0.25 --mesh 24   # SE between two AM (6 um : 1 um)
prints  flattening of one side / R,  force / (Y D^2),  contact radius / R,  mean J
"""
import argparse
import json
import math

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl


def shape(a, b):
    q = lambda t: np.array([0.5 * t * (t - 1), 1 - t * t, 0.5 * t * (t + 1)])
    d = lambda t: np.array([t - 0.5, -2 * t, t + 0.5])
    return np.outer(q(a), q(b)).ravel(), np.outer(d(a), q(b)).ravel(), np.outer(q(a), d(b)).ravel()


def mesh(n, grade=1.5):
    s = np.linspace(0, 1, 2 * n + 1)
    u, v = s ** grade, 1 - (1 - s) ** grade
    U, V = np.meshgrid(u, v, indexing="ij")
    X = np.stack([U * np.sqrt(1 - V ** 2 / 2), V * np.sqrt(1 - U ** 2 / 2)], -1).reshape(-1, 2)
    m = 2 * n + 1
    el = np.array([[(2 * i + a) * m + 2 * j + b for a in range(3) for b in range(3)] for i in range(n) for j in range(n)])
    idx = np.arange(m * m).reshape(m, m)
    arc = np.concatenate([idx[:, -1], idx[-1, ::-1][1:]])          # pole -> along the top edge of the square, then down its right side
    return X, el, idx[0, :], idx[:, 0], arc


class Body:
    def __init__(self, n, mu, lam, yield_):
        self.mu, self.lam, self.y = mu, lam, yield_ / (math.sqrt(6.0) * mu)
        self.X, self.el, self.axis, self.mid, self.arc = mesh(n)
        g, w = np.array([-math.sqrt(0.6), 0, math.sqrt(0.6)]), np.array([5, 8, 5]) / 9
        B, W = [], []
        for a, wa in zip(g, w):
            for b, wb in zip(g, w):
                N, Na, Nb = shape(a, b)
                xe = self.X[self.el]
                J = np.stack([np.einsum("k,ekj->ej", Na, xe), np.einsum("k,ekj->ej", Nb, xe)], 1)
                det = np.abs(np.linalg.det(J))
                G = np.linalg.solve(J, np.broadcast_to(np.stack([Na, Nb]), (len(xe), 2, 9)))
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
        self.Fpi = np.tile([1.0, 0, 0, 1.0, 1.0], (len(self.W), 1))
        # surface edges with 4 Gauss points
        a = self.arc
        self.edges = np.array([[a[i], a[i + 1], a[i + 2]] for i in range(0, len(a) - 2, 2)])
        gp, gw = np.polynomial.legendre.leggauss(4)
        self.Ns = np.stack([0.5 * gp * (gp - 1), 1 - gp ** 2, 0.5 * gp * (gp + 1)], 1)              # (4, 3)
        dN = np.stack([gp - 0.5, -2 * gp, gp + 0.5], 1)
        xe = self.X[self.edges]
        x = np.einsum("gk,ekj->egj", self.Ns, xe)
        t = np.einsum("gk,ekj->egj", dN, xe)
        self.Ws = 2 * math.pi * x[:, :, 0] * np.linalg.norm(t, axis=2) * gw[None]
        self.anchor = np.full(self.Ws.shape, np.nan)

    def respond(self, F, Fpi, new=False):
        a, b, c, d, t = np.moveaxis(F, -1, 0)
        pa, pb, pc, pd, pt = np.moveaxis(Fpi, -1, 0)
        e11, e12, e21, e22, e33 = a * pa + b * pc, a * pb + b * pd, c * pa + d * pc, c * pb + d * pd, t * pt
        b11, b12, b22 = e11 ** 2 + e12 ** 2, e11 * e21 + e12 * e22, e21 ** 2 + e22 ** 2
        m, h = 0.5 * (b11 + b22), 0.5 * (b11 - b22)
        r = np.sqrt(h * h + b12 * b12)
        rs = np.where(r > 1e-14, r, 1.0)
        c2, s2 = np.where(r > 1e-14, h / rs, 1.0), np.where(r > 1e-14, b12 / rs, 0.0)
        l1, l2, l3 = 0.5 * np.log(m + r), 0.5 * np.log(m - r), np.log(e33)
        tr = (l1 + l2 + l3) / 3
        d1, d2, d3 = l1 - tr, l2 - tr, l3 - tr
        size = np.sqrt(d1 * d1 + d2 * d2 + d3 * d3) + 1e-300
        k = np.minimum(1.0, self.y / size) - 1.0
        t1, t2, t3 = (2 * self.mu * (q * (1 + k) + tr) + 3 * self.lam * tr for q in (d1, d2, d3))
        s, q = 0.5 * (t1 + t2), 0.5 * (t1 - t2)
        t11, t12, t22 = s + q * c2, q * s2, s - q * c2
        det = a * d - b * c
        P = np.stack([(t11 * d - t12 * b) / det, (-t11 * c + t12 * a) / det, (t12 * d - t22 * b) / det, (-t12 * c + t22 * a) / det, t3 / t], -1)
        if not new:
            return P
        x1, x2, x3 = np.exp(k * d1), np.exp(k * d2), np.exp(k * d3)
        s, q = 0.5 * (x1 + x2), 0.5 * (x1 - x2)
        g11, g12, g22 = s + q * c2, q * s2, s - q * c2
        n11, n12, n21, n22 = g11 * e11 + g12 * e21, g11 * e12 + g12 * e22, g12 * e11 + g22 * e21, g12 * e12 + g22 * e22
        Fpi2 = np.stack([(d * n11 - b * n21) / det, (d * n12 - b * n22) / det, (-c * n11 + a * n21) / det, (-c * n12 + a * n22) / det, x3 * e33 / t], -1)
        return P, Fpi2, 3 * tr, k < 0

    def assemble(self):
        F = np.einsum("gij,gj->gi", self.B, self.u[self.dof]) + np.array([1.0, 0, 0, 1.0, 1.0])
        P = self.respond(F, self.Fpi)
        A = np.empty((len(F), 5, 5))
        h = 1e-7
        for k in range(5):
            d = np.zeros(5)
            d[k] = h
            A[:, :, k] = (self.respond(F + d, self.Fpi) - self.respond(F - d, self.Fpi)) / (2 * h)
        f = np.bincount(self.dof.ravel(), (np.einsum("gij,gi->gj", self.B, P) * self.W[:, None]).ravel(), self.ndof)
        K = np.einsum("gia,gij,gjb,g->gab", self.B, A, self.B, self.W, optimize=True)
        return f, K, F

    def contact(self, rigid, top, mu, k_pen, commit=False):
        """Forces of the rigid body on the surface edges.  rigid = radius (inf: plate at z = top; else sphere with its lowest point at top)."""
        x = np.einsum("gk,ekj->egj", self.Ns, (self.X + self.u.reshape(-1, 2))[self.edges])
        if math.isinf(rigid):
            gap, n, dist, along = top - x[:, :, 1], np.zeros_like(x), None, x[:, :, 0]
            n[:, :, 1] = -1.0
        else:
            d = x - np.array([0.0, top + rigid])
            dist = np.linalg.norm(d, axis=2)
            gap, n = dist - rigid, d / dist[:, :, None]
            along = rigid * np.arctan2(x[:, :, 0], -d[:, :, 1])
        p = k_pen * np.maximum(0.0, -gap)
        on = p > 0
        tan = np.stack([-n[:, :, 1], n[:, :, 0]], -1)                       # direction of growing 'along'
        t, stick = np.zeros_like(p), np.zeros_like(on)
        if mu > 0:
            a0 = np.where(np.isnan(self.anchor), along, self.anchor)
            t = -0.3 * k_pen * (along - a0) * on
            lim = mu * p
            stick = on & (np.abs(t) <= lim)
            t = np.clip(t, -lim, lim)
            if commit:
                self.anchor = np.where(on, along + t / (0.3 * k_pen), np.nan)
        trac = (p[:, :, None] * n + t[:, :, None] * tan) * self.Ws[:, :, None]
        f = np.zeros(self.ndof)
        for c in range(2):
            np.add.at(f, 2 * self.edges + c, np.einsum("gk,eg->ek", self.Ns, trac[:, :, c]))
        # stiffness (- d f / d u)
        D = np.einsum("egi,egj,eg->egij", n, n, k_pen * on.astype(float) * self.Ws)
        if dist is not None:
            D -= np.einsum("egi,egj,eg->egij", tan, tan, p / dist * self.Ws)
        if mu > 0:
            D += np.einsum("egi,egj,eg->egij", tan, tan, 0.3 * k_pen * stick * self.Ws)
            D -= np.einsum("egi,egj,eg->egij", tan, -n, mu * k_pen * np.sign(t) * (on & ~stick) * self.Ws)
        Ke = np.einsum("gk,gl,egij->ekilj", self.Ns, self.Ns, D).reshape(len(self.edges), 6, 6)
        dof = np.stack([2 * self.edges, 2 * self.edges + 1], -1).reshape(len(self.edges), 6)
        radius = float((x[:, :, 0] * on).max())
        return f, Ke, dof, float(-trac[:, :, 1].sum()), radius

    def press(self, rigid, top, mu, k_pen):
        fixed = np.concatenate([2 * self.axis, 2 * self.mid + 1])
        free = np.setdiff1d(np.arange(self.ndof), fixed)
        for it in range(60):
            fi, K, F = self.assemble()
            fc, Kc, dc, load, radius = self.contact(rigid, top, mu, k_pen)
            R = fc - fi
            rows = np.concatenate([np.repeat(self.dof, 18, 1).ravel(), np.repeat(dc, 6, 1).ravel()])
            cols = np.concatenate([np.tile(self.dof, (1, 18)).ravel(), np.tile(dc, (1, 6)).ravel()])
            A = sp.csc_matrix((np.concatenate([K.ravel(), Kc.ravel()]), (rows, cols)), shape=(self.ndof, self.ndof))
            du = np.zeros(self.ndof)
            du[free] = spl.spsolve(A[free][:, free], R[free])
            top_du = np.abs(du).max()
            if not np.isfinite(top_du) or (it > 5 and top_du > 0.2):
                raise ArithmeticError("diverges")
            if top_du > 0.05:
                du *= 0.05 / top_du
            self.u += du
            if top_du < 1e-8:
                break
        else:
            raise ArithmeticError(f"no convergence, last change {top_du:.2e}")
        _, _, F = self.assemble()
        _, self.Fpi, lnJ, _ = self.respond(F, self.Fpi, new=True)
        _, _, _, load, radius = self.contact(rigid, top, mu, k_pen, commit=True)
        J = F[:, 4] * (F[:, 0] * F[:, 3] - F[:, 1] * F[:, 2])
        return load, radius, float((J * self.W).sum() / self.W.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rigid", type=float, default=float("inf"), help="radius of the rigid counter-body / R")
    ap.add_argument("--mu", type=float, default=0.0)
    ap.add_argument("--mesh", type=int, default=24)
    ap.add_argument("--e", type=float, default=22.06)
    ap.add_argument("--nu", type=float, default=0.36)
    ap.add_argument("--yield-gpa", type=float, default=0.30)
    ap.add_argument("--to", type=float, default=0.32, help="last flattening of one side / R")
    ap.add_argument("--step", type=float, default=0.0025)
    ap.add_argument("--pen", type=float, default=100.0, help="contact stiffness x E / R")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    mu, lam = a.e / 2 / (1 + a.nu), a.e * a.nu / (1 + a.nu) / (1 - 2 * a.nu)
    s = Body(a.mesh, mu, lam, a.yield_gpa)
    rows, d, cut = [], 0.0, 1.0
    np.seterr(all="ignore")
    while d < a.to - 1e-9:
        keep = s.u.copy(), s.Fpi.copy(), s.anchor.copy()
        step = (a.step if d > 0.01 else a.step / 5) * cut
        try:
            load, radius, J = s.press(a.rigid, 1.0 - d - step, a.mu, a.pen * a.e)
            if not (np.isfinite(load) and np.isfinite(s.u).all() and np.isfinite(s.Fpi).all()):
                raise ArithmeticError("not finite")
        except (ArithmeticError, RuntimeError, ValueError) as exc:
            s.u, s.Fpi, s.anchor = keep
            cut *= 0.5
            if cut < 1e-3:
                print("stopped", d, exc, flush=True)
                break
            continue
        d, cut = d + step, min(1.0, 1.5 * cut)
        rows.append((d, load / (a.yield_gpa * 4.0), radius, J))
        if len(rows) % 10 == 0 or d >= a.to - 1e-9:
            print(" ".join(f"{q:.5f}" for q in rows[-1]), flush=True)
            json.dump(dict(rigid_radius_over_R=str(a.rigid), friction=a.mu, mesh=a.mesh, e=a.e, nu=a.nu, yield_gpa=a.yield_gpa, columns=["flattening_of_one_side_over_R", "force_over_Y_D2", "contact_radius_over_R", "mean_J"],
                           rows=[[float(f"{q:.6g}") for q in r] for r in rows]), open(a.out, "w"))


if __name__ == "__main__":
    main()
