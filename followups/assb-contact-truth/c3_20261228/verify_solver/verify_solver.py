#!/usr/bin/env python3
"""Independent check of the C3 particle-population half cell (written from DESIGN_C3_v1.md only).

ENGINE 1 (all reported results; deliberately different from a stretched finite-volume grid + BDF)
  radius : Galerkin in Jacobi polynomials P_n^(0,1/2)(2 rho^2 - 1) (even in rho, orthogonal for rho^2 d rho),
           then diagonalised -> every particle is a set of independent first-order lags of its surface flux.
  time   : on each step the surface current j_p(t) of every group is a quadratic through three Radau points and
           the lags are integrated EXACTLY for that quadratic (exponential collocation). The step size is chosen from
           the cubic interpolation defect of j_p. Events are found by re-solving the last step with another length.
  phi    : common potential, solved together with the j_p (Newton on the three Radau points at once).
ENGINE 2 (cross-check on some cases): quadratic finite elements in radius, scipy Radau, phi eliminated in the rhs.
DIAGNOSTIC (never used for the reported results): engine 1 with an own finite-volume radial operator on the document's
  grid (80 cells, surface cell 4.993 nm -> exponential stretch 4.0) to see what the grid alone does to the numbers.

Sign: j_p > 0 = charge (Li leaves the particle). Currents are given as C-rate of 6.44775 A (all active material = 1).
Charges are in units of W = x0 - x_top. Time in seconds.

usage (python verify_solver.py PART ...):
  map      OUT.json [--ops O2,O7] [--shapes fw1,rw3] [--extra] [--ids ...]     slow-particle map, 3 cycles each
  readout  OUT.json [--app chg] [--soc 0.8] [--groups G1,N2] [--ids ...]       re-contact readout
           both take --N 32 --tol 1e-7 --h0 1e-3 --hfac 1 ; --docgrid switches the diagnostic radial operator on
  converge                                   own convergence on some cases (N, tol, h0)
  engines                                    engine 2 against engine 1 on some cases
  readings OUT.json [OWN.json,...] --alt NAME   other readings of the document (see ALT below) and how far they move the numbers
  compare  CYCLES.csv TRUTHS.csv OUT_PREFIX MAP.json[,MAP2.json] READOUT.json[,READOUT2.json]     CSV + maxima
  margins  OUT.csv TRUTHS.csv OWN.json[,...] [ALT.json ...]    beyond the table check: r_P / f_P of 4-6 rule 1 under each reading
"""
import argparse, csv, json, math, sys, time
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq
from scipy.special import eval_jacobi, roots_jacobi

# ------------------------------------------------------------------ constants (DESIGN 1-4, App. A, s6_registered.json)
R_GAS, TEMP, FAR = 8.314462618, 298.15, 96485.33212
VT = R_GAS * TEMP / FAR
CMAX, RP0, DS0 = 63104.0, 5.22e-6, 4e-15
X_TOP, X0 = 0.2614169554718571, 0.9997948995433517
W_X = X0 - X_TOP
SOC_X = {"0.8": 0.4071878164441787, "0.5": 0.6258441079026611, "0.2": 0.8445003993611435}
X_MID, J0_MID = 0.6258441079069478, 0.13473163329017315
AL, AREA, I1C = 28.89310344827586, 0.1027, 6.4477513960060735
I1 = I1C / (AREA * AL)                      # A per m2 of real particle area (all active material) at 1C
DEL2 = 1e-6                                 # delta^2, delta = 1e-3


def U(x):
    return (-0.8090 * x + 4.4875 - 0.0428 * np.tanh(18.5138 * (x - 0.5542)) - 17.7326 * np.tanh(15.7890 * (x - 0.3117))
            + 17.5842 * np.tanh(15.9308 * (x - 0.3120)) + 1e-4 * (1.0 / x + 1.0 / (x - 1.0)))


def U_dU(x):
    a, b, c = np.tanh(18.5138 * (x - 0.5542)), np.tanh(15.7890 * (x - 0.3117)), np.tanh(15.9308 * (x - 0.3120))
    ix, iy = 1.0 / x, 1.0 / (x - 1.0)
    u = -0.8090 * x + 4.4875 - 0.0428 * a - 17.7326 * b + 17.5842 * c + 1e-4 * (ix + iy)
    du = (-0.8090 - 0.0428 * 18.5138 * (1 - a * a) - 17.7326 * 15.7890 * (1 - b * b) + 17.5842 * 15.9308 * (1 - c * c)
          - 1e-4 * (ix * ix + iy * iy))
    return u, du


def _g(x):
    y = x * (1.0 - x)
    return y * (y * y + DEL2) ** -0.25


G_MID = _g(X_MID)


def i0(x):
    return J0_MID * _g(x) / G_MID


def dln_i0(x):
    y = x * (1.0 - x)
    return (1.0 / y - 0.5 * y / (y * y + DEL2)) * (1.0 - 2.0 * x)


# ------------------------------------------------------------------ radial basis: eigenmodes of the Galerkin operator
_BASIS = {}


def basis(N):
    """eigenvalues lam_k and squared surface values psi_k(1)^2 of the sphere operator (no-flux), k = 0..N-1."""
    if N not in _BASIS:
        t, wq = roots_jacobi(N + 6, 0.0, 0.5)
        s = 0.5 * (t + 1.0)
        n = np.arange(N)
        P = np.array([eval_jacobi(k, 0.0, 0.5, t) for k in n])
        dP = np.array([np.zeros_like(t) if k == 0 else (k + 1.5) * eval_jacobi(k - 1, 1.0, 1.5, t) for k in n])  # d/ds
        c = 2.0 ** -1.5
        M = 0.5 * c * (P * wq) @ P.T
        K = 2.0 * c * (dP * (wq * s)) @ dP.T
        lam, V = eigh(0.5 * (K + K.T), 0.5 * (M + M.T))
        lam[0] = 0.0
        psi2 = V.sum(axis=0) ** 2                # P_n(1) = 1 for alpha = 0
        _BASIS[N] = (lam, psi2)
    return _BASIS[N]


def basis_fv(n, alpha, extrap):
    """DIAGNOSTIC ONLY: own cell-centred finite volumes on an exponentially stretched grid (surface refined), written as modes.
    alpha = 0 -> uniform. extrap 'lin' = straight line through the last two cell centres, 'bc' = last cell + known gradient.
    returns lam, (output x input) weights, direct term d with x_s = sum z - d kappa / rate j"""
    u = np.arange(n + 1) / n
    e = u if alpha == 0 else (1 - np.exp(-alpha * u)) / (1 - math.exp(-alpha))
    c = 0.5 * (e[1:] + e[:-1])
    vol = (e[1:] ** 3 - e[:-1] ** 3) / 3
    k = e[1:-1] ** 2 / np.diff(c)
    L = np.zeros((n, n))
    i = np.arange(n - 1)
    L[i, i] += k; L[i + 1, i + 1] += k; L[i, i + 1] -= k; L[i + 1, i] -= k
    sq = np.sqrt(vol)
    lam, V = np.linalg.eigh(L / sq[:, None] / sq[None, :])                 # y = sqrt(vol) x is symmetric
    lam[0] = 0.0
    inp = V[-1] / sq[-1]                                                    # unit surface flux enters the last cell
    if extrap == "lin":
        a = (1 - c[-1]) / (c[-1] - c[-2])
        out = V[-1] / sq[-1] * (1 + a) - V[-2] / sq[-2] * a
        d = 0.0
    else:
        out, d = V[-1] / sq[-1], 1 - c[-1]
    return lam, inp * out, d, e


# ------------------------------------------------------------------ exponential collocation coefficients
S6 = math.sqrt(6.0)
CN = np.array([(4 - S6) / 10, (4 + S6) / 10, 1.0])
# Lagrange basis through CN in monomials: ell_j(s) = sum_m LAG[j, m] s^m
LAG = np.linalg.inv(np.vander(CN, 3, increasing=True)).T
_p3 = np.array([-CN[0] * CN[1] * CN[2], CN[0] * CN[1] + CN[0] * CN[2] + CN[1] * CN[2], -CN.sum(), 1.0])
CUB = _p3 / _p3[0]                                 # cubic with value 1 at s = 0 and 0 at the nodes
_gx, _gw = np.polynomial.legendre.leggauss(10)
_gx, _gw = 0.5 * (_gx + 1), 0.5 * _gw


def _moments(z):
    """I[i, m, k] = int_0^{c_i} exp(-z_k (c_i - s)) s^m ds, m = 0..3"""
    I = np.empty((3, 4, z.size))
    big = z >= 1.0
    zb = z[big]
    zs = z[~big]
    for i in range(3):
        c = CN[i]
        if zb.size:
            prev = -np.expm1(-zb * c) / zb
            I[i, 0, big] = prev
            for m in range(1, 4):
                prev = (c ** m - m * prev) / zb
                I[i, m, big] = prev
        if zs.size:
            s = c * _gx
            ker = np.exp(-np.outer(c - s, zs)) * (c * _gw)[:, None]
            for m in range(4):
                I[i, m, ~big] = (s ** m) @ ker
    return I


class Coef:
    __slots__ = ("E", "B", "bend", "Bq")

    def __init__(self, mu, psi2, h):
        z = mu * h
        I = _moments(z)
        self.E = np.exp(-np.outer(CN, z))                                   # (3, N)
        b = np.tensordot(LAG, I[:, :3, :], axes=(1, 1)).transpose(1, 0, 2) * (h * psi2)   # (node i, basis j, N)
        self.B = b.sum(axis=2)                                             # (3, 3)
        self.bend = b[2]                                                   # (3, N)
        self.Bq = float((CUB @ I[2]) @ psi2) * h                           # surface error of the cubic defect


# ------------------------------------------------------------------ scalar relations at one instant
def j_of_phi(phi, xs, F, r):
    """surface current of one group for given potential, frozen surface composition"""
    if F <= 0:
        return 0.0
    d = phi - float(U(xs))
    jf = 2.0 * F * float(i0(xs))
    if r <= 0:
        a = d / (2 * VT)
        return jf * math.sinh(max(min(a, 600.0), -600.0))
    sg = 1.0 if d >= 0 else -1.0
    d = abs(d)
    if d == 0:
        return 0.0
    eta = min(d, 2 * VT * math.asinh(d / (r * jf)))
    for _ in range(100):
        e = eta / (2 * VT)
        f = eta + r * jf * math.sinh(e) - d
        de = f / (1 + r * jf * math.cosh(e) / (2 * VT))
        eta -= de
        if abs(de) < 1e-15:
            break
    return sg * (d - eta) / r if (d - eta) > 1e-3 * d else sg * jf * math.sinh(eta / (2 * VT))


def instant(xs, F, r, Wt, ctrl):
    """(phi, j[]) at one instant. ctrl = ('I', real-area current) or ('V', phi)."""
    if ctrl[0] == "V":
        phi = ctrl[1]
        return phi, np.array([j_of_phi(phi, xs[p], F[p], r[p]) for p in range(len(xs))])
    I = ctrl[1]
    act = [p for p in range(len(xs)) if F[p] > 0]
    us = [float(U(xs[p])) for p in act]
    iref = 1e-3

    def f(phi):
        s = sum(Wt[p] * j_of_phi(phi, xs[p], F[p], r[p]) for p in act)
        return math.asinh(s / iref) - math.asinh(I / iref)

    lo, hi = min(us) - 0.02, max(us) + 0.02
    k = 0
    while f(lo) > 0 and k < 60:
        lo -= 0.1 * 1.3 ** k
        k += 1
    k = 0
    while f(hi) < 0 and k < 60:
        hi += 0.1 * 1.3 ** k
        k += 1
    phi = brentq(f, lo, hi, xtol=1e-15, rtol=1e-15, maxiter=300) if hi > lo else lo
    return phi, np.array([j_of_phi(phi, xs[p], F[p], r[p]) for p in range(len(xs))])


class SolveFail(RuntimeError):
    pass


class Cell:
    """a set of connected groups sharing phi. state: z[p, k] with surface x = sum_k z, mean x = z[p, 0]"""

    EPS = 0.0      # DIAGNOSTIC ONLY (always 0 in the reported results): relative error of the quasi-steady surface-mean offset
    FV = None      # DIAGNOSTIC ONLY (None in the reported results): (n, alpha, extrap) -> own finite-volume radial operator

    def __init__(self, groups, N=32, tol=1e-7, h0=1e-3, hfac=1.0):
        # groups: list of dict(w, x, R (rel), D (rel), f, r)
        self.N, self.tol, self.h0, self.hfac = N, tol, h0, hfac
        self.direct = 0.0
        if Cell.FV:
            if Cell.FV not in _BASIS:
                _BASIS[Cell.FV] = basis_fv(*Cell.FV)
            self.lam, self.psi2, self.direct, _ = _BASIS[Cell.FV]
            self.N = N = Cell.FV[0]
        else:
            self.lam, self.psi2 = basis(N)
        self.g = []
        self.z = np.zeros((0, N))
        self.nstep = 0
        self.stat = {"steps": 0, "rej": 0, "newton": 0}
        self.clock = 0.0                                                      # protocol time of this branch [s]
        self.cache = {}
        for q in groups:
            self.add(**q)

    def add(self, w, x, R=1.0, D=1.0, f=1.0, r=0.0, name=""):
        self.g.append(dict(w=w, R=R, D=D, f=f, r=r, name=name))
        row = np.zeros((1, self.N))
        row[0, 0] = x
        self.z = np.vstack([self.z, row])
        self._setup()

    def _setup(self):
        self.w = np.array([q["w"] for q in self.g])
        self.R = np.array([q["R"] for q in self.g])
        self.Wt = self.w / self.R                                     # w_p a_p / a
        self.kap = 1.0 / (FAR * CMAX * RP0 * self.R)
        self.rate = np.array([q["D"] * DS0 / (RP0 * q["R"]) ** 2 for q in self.g])
        keys = sorted(set(self.rate.tolist()))
        self.tid = [keys.index(v) for v in self.rate.tolist()]
        self.rates = keys

    def copy(self):
        c = Cell([], self.N, self.tol, self.h0, self.hfac)
        c.g = [dict(q) for q in self.g]
        c.z = self.z.copy()
        c.cache = self.cache
        c.clock = self.clock
        c._setup()
        return c

    def mean(self, p=None):
        return self.z[:, 0].copy() if p is None else float(self.z[p, 0])

    def total(self):
        return float(self.w @ self.z[:, 0])

    def coef(self, rate, h, keep):
        key = (rate, h)
        c = self.cache.get(key)
        if c is None:
            c = Coef(self.lam * rate, self.psi2, h)
            if keep:
                self.cache[key] = c
        return c

    # -------------------------------------------------------------- one step for the active groups
    def _step(self, act, h, ctrl, Fi, ri, J, phi, keep=False):
        """Fi, ri: (3, P) values at the nodes; J, phi initial guesses. returns J, phi, znew, coefs"""
        P = len(act)
        co = [self.coef(self.rate[p], h, keep) for p in act]
        kap, Wt = self.kap[act], self.Wt[act]
        al = np.stack([co[k].E @ self.z[act[k]] for k in range(P)], axis=1)        # (3, P)
        KB = np.stack([kap[k] * co[k].B for k in range(P)])                        # (P, 3, 3)
        if Cell.EPS or self.direct:
            KB[:, [0, 1, 2], [0, 1, 2]] += ((Cell.EPS * 0.2 + self.direct) * kap / self.rate[act])[:, None]
        isI = ctrl[0] == "I"
        if isI and P == 1:
            J = np.full((3, 1), ctrl[1] / Wt[0])
            x = al - (KB @ J.T[..., None])[..., 0].T
            if not (np.all(x > 0) and np.all(x < 1)):
                raise SolveFail("x out of range")
            jf = 2 * Fi * i0(x)
            phi = (U(x) + ri * J + 2 * VT * np.arcsinh(J / jf))[:, 0]
        else:
            J = J.copy()
            phi = np.array(phi, dtype=float) if isI else np.full(3, ctrl[1])
            x = al - (KB @ J.T[..., None])[..., 0].T
            k = 0
            while not (np.all(x > 0) and np.all(x < 1)):
                J *= 0.5
                x = al - (KB @ J.T[..., None])[..., 0].T
                k += 1
                if k > 40:
                    raise SolveFail("no admissible start")
            ok = False
            for it in range(40):
                self.stat["newton"] += 1
                u, du = U_dU(x)
                jf = 2 * Fi * i0(x)
                q = J / jf
                sq = np.sqrt(1 + q * q)
                Res = phi[:, None] - u - ri * J - 2 * VT * np.arcsinh(q)            # (3, P)
                G = -du + 2 * VT * q / sq * dln_i0(x)
                dg = ri + 2 * VT / (jf * sq)
                M = G.T[:, :, None] * KB                                            # (P, 3, 3)
                M[:, [0, 1, 2], [0, 1, 2]] += dg.T
                Mi = np.linalg.inv(M)
                dJ0 = (Mi @ Res.T[..., None])[..., 0]                               # (P, 3)
                if isI:
                    A = np.tensordot(Wt, Mi, axes=(0, 0))
                    cur = J @ Wt
                    rhs = ctrl[1] - cur - Wt @ dJ0
                    dphi = np.linalg.solve(A, rhs)
                    dJ = dJ0 + Mi @ dphi
                    cerr = np.max(np.abs(ctrl[1] - cur))
                else:
                    dphi = np.zeros(3)
                    dJ = dJ0
                    cerr = 0.0
                dJ = dJ.T
                den = np.sqrt(J * J + jf * jf)
                ds = dJ / den
                rerr = np.max(np.abs(Res))
                m = np.max(np.abs(ds))
                if rerr < 1e-12 and cerr < 1e-14 + 1e-13 * (abs(ctrl[1]) if isI else 1.0):
                    ok = True
                    break
                if m > 0.5:
                    Jn = jf * np.sinh(np.arcsinh(q) + np.clip(ds, -2.0, 2.0))
                    damp = m > 2.0
                else:
                    Jn = J + dJ
                    damp = False
                fac = 1.0
                for _ in range(60):
                    Jt = J + fac * (Jn - J)
                    xt = al - (KB @ Jt.T[..., None])[..., 0].T
                    lo_ok = np.all(xt > 0.1 * np.minimum(x, 1)) and np.all(1 - xt > 0.1 * (1 - x))
                    if lo_ok:
                        break
                    fac *= 0.5
                else:
                    raise SolveFail("wall")
                J, x = Jt, xt
                phi = phi + fac * np.clip(dphi, -0.3, 0.3)
                if not damp and fac == 1.0 and m < 1e-13 and rerr < 1e-10:
                    ok = True
                    break
            if not ok:
                if rerr < 1e-10 and cerr < 1e-12:
                    ok = True
                else:
                    raise SolveFail(f"newton rerr {rerr:.2e} cerr {cerr:.2e}")
        return J, phi, co

    def _advance(self, act, J, co):
        z = self.z.copy()
        for k, p in enumerate(act):
            z[p] = z[p] * co[k].E[2] - self.kap[p] * (J[:, k] @ co[k].bend)
        return z

    # -------------------------------------------------------------- one protocol segment
    def seg(self, ctrl, dur=None, vlim=None, icut=None, ramp=None, mark=None, h0=None, tmax=None, trace=None):
        """ctrl ('C', c_rate) or ('V', volt). Ends at dur [s], or when phi crosses vlim in the direction of the current,
        or when |cell current| <= icut [C-rate] (not later than dur). ramp = list of (f_end, r_end) per group:
        linear in time over dur. mark = voltage whose crossing charge is reported.
        returns dict(q, t, end, I_end, phi_end, q_mark)"""
        n = len(self.g)
        f0 = np.array([q["f"] for q in self.g], float)
        r0 = np.array([q["r"] for q in self.g], float)
        if ramp is not None:
            f1 = np.array([a[0] for a in ramp], float)
            r1 = np.array([a[1] for a in ramp], float)
        else:
            f1, r1 = f0, r0
        act = [p for p in range(n) if f0[p] > 0 or f1[p] > 0]
        fa0, fa1, ra0, ra1 = f0[act], f1[act], r0[act], r1[act]
        Wt = self.Wt[act]
        isI = ctrl[0] == "C"
        c = ("I", ctrl[1] * I1) if isI else ("V", ctrl[1])
        sgn = 0.0 if not isI else (1.0 if ctrl[1] > 0 else -1.0 if ctrl[1] < 0 else 0.0)
        x_start = self.total()
        # consistent start
        xs = self.z[act].sum(axis=1)
        phi_n, J_n = instant(xs, fa0, ra0, Wt, c) if np.any(fa0 > 0) else (np.nan, np.zeros(len(act)))
        cur_n = float(Wt @ J_n) / I1
        out = dict(end="time", q_mark=None)
        T = dur if dur is not None else (tmax if tmax is not None else 200 * 3600.0)
        q_of = lambda: (x_start - self.total()) / W_X
        if vlim is not None and sgn * (phi_n - vlim) >= 0:
            out.update(q=0.0, t=0.0, end="vlim0", I_end=cur_n, phi_end=phi_n)
            return out
        if icut is not None and abs(cur_n) <= icut:
            out.update(q=0.0, t=0.0, end="icut0", I_end=cur_n, phi_end=phi_n)
            return out
        t = 0.0
        hq = h0 if h0 is not None else (self.h0 if ramp is None else 1e-6)
        m = int(round(4 * math.log2(hq)))                                      # quantised steps 2^(m/4)
        first, prev = True, None
        phi_e = phi_n
        while True:
            h = 2.0 ** (m / 4.0)
            last = False
            if t + h >= T * (1 - 1e-14):
                h, last = T - t, True
            keep = not last

            def nodes(hh):
                if ramp is None:
                    return np.broadcast_to(fa0, (3, len(act))), np.broadcast_to(ra0, (3, len(act)))
                fr = np.minimum((t + CN * hh) / T, 1.0)[:, None]
                return fa0 + (fa1 - fa0) * fr, ra0 + (ra1 - ra0) * fr

            def guess(hh, Fi, ri):
                if prev is not None:
                    hp, Jp, ph, Jn0, pn0 = prev
                    # cubic through (0, J_n0) and the three nodes of the previous step, extrapolated
                    s = 1.0 + CN * hh / hp
                    if hh <= 1.3 * hp:
                        Lg = np.stack([(LAG @ np.array([1, a, a * a])) for a in s])       # (3, 3)
                        return Lg @ Jp, Lg @ ph
                    return np.repeat(Jp[2:3], 3, 0), np.repeat(ph[2:3], 3)
                al = np.stack([self.coef(self.rate[p], hh, False).E @ self.z[p] for p in act], axis=1)
                Jg, pg = np.empty((3, len(act))), np.empty(3)
                for i in range(3):
                    pg[i], Jg[i] = instant(al[i], Fi[i], ri[i], Wt, c)
                return Jg, pg

            def robust(hh, Fi, ri):
                al = np.stack([self.coef(self.rate[p], hh, False).E @ self.z[p] for p in act], axis=1)
                Jg, pg = np.empty((3, len(act))), np.empty(3)
                for i in range(3):
                    pg[i], Jg[i] = instant(al[i], Fi[i], ri[i], Wt, c)
                return Jg, pg

            def do(hh, kp, G=None):
                Fi, ri = nodes(hh)
                Jg, pg = G if G is not None else guess(hh, Fi, ri)
                try:
                    return self._step(act, hh, c, Fi, ri, Jg, pg, kp)
                except (SolveFail, np.linalg.LinAlgError):
                    Jg, pg = robust(hh, Fi, ri)
                    return self._step(act, hh, c, Fi, ri, Jg, pg, kp)

            try:
                J, phi, co = do(h, keep)
            except (SolveFail, np.linalg.LinAlgError, OverflowError, ValueError) as e:
                m -= 8
                self.stat["rej"] += 1
                if m < -140:
                    raise SolveFail(f"step underflow at t={t}: {e}")
                continue
            self.stat["steps"] += 1
            # local error: cubic defect of the current polynomial
            p0 = LAG[:, 0] @ J
            dj = np.abs(J_n - p0)
            xe = self.z[act].sum(axis=1)
            _, du = U_dU(xe)
            Bq = np.array([abs(k.Bq) for k in co])
            kap = self.kap[act]
            e_x = kap * dj * (Bq + 0.02 * 3 * h)
            err = float(np.max(e_x * (1 + np.abs(du))))
            if err > self.tol and not (first and h < 1e-9):
                self.stat["rej"] += 1
                fac = max(0.1, 0.8 * (self.tol / err) ** (1 / 3.5))
                m = min(m - 1, int(math.floor(4 * math.log2(h * fac))))
                if m < -140:
                    raise SolveFail(f"step underflow (error) at t={t}")
                continue
            # events
            hit = None
            if vlim is not None and sgn * (phi[2] - vlim) >= 0:
                hit = ("vlim", lambda pj: sgn * (pj[1][2] - vlim), sgn * (phi_n - vlim))
            elif icut is not None and abs(float(Wt @ J[2])) / I1 <= icut:
                hit = ("icut", lambda pj: icut - abs(float(Wt @ pj[0][2])) / I1, icut - abs(cur_n))
            if mark is not None and out["q_mark"] is None:
                if sgn * (phi_n - mark) < 0 <= sgn * (phi[2] - mark):
                    G0 = (J, phi)
                    fm = lambda hh: sgn * (do(hh, False, G0)[1][2] - mark) if hh > 0 else sgn * (phi_n - mark)
                    hm = brentq(fm, 0.0, h, xtol=1e-9 * max(h, 1e-3), rtol=1e-14)
                    out["q_mark"] = q_of() + ctrl[1] * hm / 3600.0
            if hit is not None:
                name, fe, f_at0 = hit
                G0 = (J, phi)
                fh = lambda hh: fe(do(hh, False, G0)) if hh > 0 else f_at0
                hs = brentq(fh, 0.0, h, xtol=1e-10 * max(h, 1e-3), rtol=1e-12)
                J, phi, co = do(hs, False, G0)
                self.z = self._advance(act, J, co)
                t += hs
                out["end"] = name
                J_n, phi_n = J[2], phi[2]
                if trace is not None:
                    trace.append((t, phi[2], *J[2]))
                break
            self.z = self._advance(act, J, co)
            t += h
            prev = (h, J, phi, J_n, phi_n)
            J_n, phi_n, first = J[2].copy(), float(phi[2]), False
            cur_n = float(Wt @ J_n) / I1
            if trace is not None:
                trace.append((t, phi_n, *J_n))
            if last:
                break
            grow = 2.0 if err <= 0 else min(2.0, max(0.3, 0.85 * (self.tol / err) ** (1 / 3.5)))
            m = min(int(math.floor(4 * math.log2(h * grow) + 1e-9)), int(4 * math.log2(3600.0 * self.hfac)))
        for p, a in zip(range(n), zip(f1, r1)):
            self.g[p]["f"], self.g[p]["r"] = float(a[0]), float(a[1])
        self.clock += t
        out.update(q=q_of(), t=t, I_end=float(Wt @ J_n) / I1, phi_end=float(phi_n))
        return out

    # shorthand
    def charge(self, rate, icut=None, cap_h=None, hold_h=None, vtop=4.3, cv=True):
        """CC to vtop, then CV: until icut [C] (cap cap_h hours, None = none) or for hold_h hours"""
        a = self.seg(("C", rate), vlim=vtop)
        if not cv:
            return a["q"], 0.0, a["I_end"], [a]
        if hold_h is not None:
            b = self.seg(("V", vtop), dur=hold_h * 3600.0)
        else:
            b = self.seg(("V", vtop), icut=icut, dur=None if cap_h is None else cap_h * 3600.0)
        return a["q"] + b["q"], b["q"], b["I_end"], [a, b]


# ================================================================== second own engine: method of lines (FE or FV) + scipy Radau
def fe_mesh(ne, grade):
    """element edges on rho in [0, 1], refined towards the surface"""
    u = np.linspace(0.0, 1.0, ne + 1)
    return 1.0 - (1.0 - u) ** grade


def fe_matrices(ne, grade=2.0):
    """quadratic Lagrange elements with weight rho^2: returns dense -M^-1 K, -M^-1 e_surface, mean weights, nodes"""
    e = fe_mesh(ne, grade)
    n = 2 * ne + 1
    M, K, xn = np.zeros((n, n)), np.zeros((n, n)), np.zeros(n)
    gp, gw = np.polynomial.legendre.leggauss(6)
    N_ = np.array([0.5 * gp * (gp - 1), 1 - gp ** 2, 0.5 * gp * (gp + 1)])
    dN = np.array([gp - 0.5, -2 * gp, gp + 0.5])
    for k in range(ne):
        a, b = e[k], e[k + 1]
        h2 = 0.5 * (b - a)
        rho = 0.5 * (a + b) + h2 * gp
        idx = np.arange(2 * k, 2 * k + 3)
        xn[idx] = [a, 0.5 * (a + b), b]
        M[np.ix_(idx, idx)] += (N_ * (gw * rho ** 2 * h2)) @ N_.T
        K[np.ix_(idx, idx)] += (dN * (gw * rho ** 2 / h2)) @ dN.T
    es = np.zeros(n)
    es[-1] = 1.0
    return -np.linalg.solve(M, K), -np.linalg.solve(M, es), 3.0 * M.sum(axis=0), xn


class MolCell:
    """same interface as Cell, but nodal finite elements in radius and scipy's Radau in time; phi eliminated in the rhs"""
    DEF = dict(ne=24, grade=2.0, rtol=1e-9, atol=1e-11)

    def __init__(self, groups, N=None, tol=None, h0=None, hfac=None, **opt):
        self.opt = dict(MolCell.DEF, **opt)
        self.A, self.b, self.mw, self.nodes = fe_matrices(self.opt["ne"], self.opt["grade"])
        self.n = self.A.shape[0]
        self.g, self.y = [], []
        self.stat = {"steps": 0, "rej": 0}
        self.clock = 0.0
        for q in groups:
            self.add(**q)

    def add(self, w, x, R=1.0, D=1.0, f=1.0, r=0.0, name=""):
        self.g.append(dict(w=w, R=R, D=D, f=f, r=r, name=name))
        self.y.append(np.full(self.n, float(x)))
        self.w = np.array([q["w"] for q in self.g])

    def copy(self):
        c = MolCell([], **self.opt)
        c.g, c.y, c.w, c.clock = [dict(q) for q in self.g], [v.copy() for v in self.y], self.w.copy(), self.clock
        return c

    def mean(self, p=None):
        m = np.array([self.mw @ v for v in self.y])
        return m if p is None else float(m[p])

    def total(self):
        return float(self.w @ self.mean())

    @staticmethod
    def _rates(phi, xs, F, r):
        """current and its derivatives d/dphi, d/dxs of one group (own scalar solve in j)"""
        if F <= 0:
            return 0.0, 0.0, 0.0
        u, du = U_dU(xs)
        jf = 2 * F * i0(xs)
        d = phi - u
        if r <= 0:
            a = d / (2 * VT)
            j = jf * math.sinh(a)
        else:
            sg, dd = (1.0, d) if d >= 0 else (-1.0, -d)
            lo, hi = 0.0, min(dd / r, jf * math.sinh(min(dd / (2 * VT), 700.0)))
            j = hi
            for _ in range(200):
                f = r * j + 2 * VT * math.asinh(j / jf) - dd
                if f > 0:
                    hi = j
                else:
                    lo = j
                jn = j - f / (r + 2 * VT / math.sqrt(j * j + jf * jf))
                if not lo <= jn <= hi:
                    jn = 0.5 * (lo + hi)
                if abs(jn - j) <= 1e-16 + 1e-15 * abs(j):
                    j = jn
                    break
                j = jn
            j *= sg
        s = math.sqrt(j * j + jf * jf)
        gphi = 1.0 / (r + 2 * VT / s)
        return j, gphi, gphi * (-du + 2 * VT * (j / s) * dln_i0(xs))

    def seg(self, ctrl, dur=None, vlim=None, icut=None, ramp=None, mark=None, **kw):
        from scipy.integrate import solve_ivp
        n, P = self.n, len(self.g)
        f0, r0 = [q["f"] for q in self.g], [q["r"] for q in self.g]
        f1, r1 = ([a[0] for a in ramp], [a[1] for a in ramp]) if ramp is not None else (f0, r0)
        act = [p for p in range(P) if f0[p] > 0 or f1[p] > 0]
        na = len(act)
        Wt = [self.g[p]["w"] / self.g[p]["R"] for p in act]
        rate = [self.g[p]["D"] * DS0 / (RP0 * self.g[p]["R"]) ** 2 for p in act]
        kap = [1.0 / (FAR * CMAX * RP0 * self.g[p]["R"]) for p in act]
        isI = ctrl[0] == "C"
        Icell = ctrl[1] * I1 if isI else None
        T = dur if dur is not None else 200 * 3600.0
        sgn = (1.0 if ctrl[1] > 0 else -1.0 if ctrl[1] < 0 else 0.0) if isI else 0.0
        last = [None]

        def par(t, k):
            p = act[k]
            if ramp is None:
                return f0[p], r0[p]
            a = min(max(t / T, 0.0), 1.0)
            return f0[p] + (f1[p] - f0[p]) * a, r0[p] + (r1[p] - r0[p]) * a

        def alg(t, y):
            xs = [min(max(y[(k + 1) * n - 1], 1e-9), 1 - 1e-9) for k in range(na)]
            fr = [par(t, k) for k in range(na)]
            if not isI:
                return ctrl[1], [self._rates(ctrl[1], xs[k], *fr[k]) for k in range(na)]
            us = [float(U(xs[k])) for k in range(na) if fr[k][0] > 0]
            lo, hi = min(us) - 1e-6, max(us) + 1e-6
            ev = lambda ph: [self._rates(ph, xs[k], *fr[k]) for k in range(na)]
            tot = lambda q: sum(Wt[k] * q[k][0] for k in range(na)) - Icell
            while tot(ev(lo)) > 0:
                lo -= 0.05
            while tot(ev(hi)) < 0:
                hi += 0.05
            ph = last[0] if last[0] is not None and lo < last[0] < hi else 0.5 * (lo + hi)
            for _ in range(200):
                q = ev(ph)
                f = tot(q)
                if f > 0:
                    hi = ph
                else:
                    lo = ph
                # Newton on asinh(current) for a near-linear function
                J = f + Icell
                c = 1e-3
                num = math.asinh(J / c) - math.asinh(Icell / c)
                den = sum(Wt[k] * q[k][1] for k in range(na)) / math.sqrt(J * J + c * c)
                pn = ph - num / den
                if not lo <= pn <= hi:
                    pn = 0.5 * (lo + hi)
                if abs(pn - ph) < 2e-15 * 4:
                    ph = pn
                    break
                ph = pn
            last[0] = ph
            return ph, ev(ph)

        def rhs(t, y):
            ph, q = alg(t, y)
            return np.concatenate([rate[k] * (self.A @ y[k * n:(k + 1) * n]) + kap[k] * q[k][0] * self.b for k in range(na)])

        def jac(t, y):
            ph, q = alg(t, y)
            G = np.zeros((na * n, na * n))
            S = sum(Wt[k] * q[k][1] for k in range(na))
            for k in range(na):
                sl = slice(k * n, (k + 1) * n)
                G[sl, sl] += rate[k] * self.A
                G[sl, (k + 1) * n - 1] += kap[k] * q[k][2] * self.b
                if isI:
                    for m in range(na):
                        G[sl, (m + 1) * n - 1] -= kap[k] * self.b * q[k][1] * Wt[m] * q[m][2] / S
            return G

        def cur(t, y):
            return sum(Wt[k] * q_[0] for k, q_ in enumerate(alg(t, y)[1])) / I1

        y0 = np.concatenate([self.y[p] for p in act])
        x_start = self.total()
        ph0 = alg(0.0, y0)[0] if any(par(0.0, k)[0] > 0 for k in range(na)) else float("nan")
        evs, names = [], []
        if vlim is not None:
            if sgn * (ph0 - vlim) >= 0:
                return dict(q=0.0, t=0.0, end="vlim0", I_end=ctrl[1], phi_end=ph0, q_mark=None)
            e = lambda t, y: sgn * (alg(t, y)[0] - vlim)
            e.terminal, e.direction = True, 1
            evs.append(e); names.append("vlim")
        if icut is not None:
            if abs(cur(0.0, y0)) <= icut:
                return dict(q=0.0, t=0.0, end="icut0", I_end=cur(0.0, y0), phi_end=ph0, q_mark=None)
            e = lambda t, y: icut - abs(cur(t, y))
            e.terminal, e.direction = True, 1
            evs.append(e); names.append("icut")
        if mark is not None:
            e = lambda t, y: sgn * (alg(t, y)[0] - mark)
            e.terminal, e.direction = False, 1
            evs.append(e); names.append("mark")
        kw_ = dict(method="Radau", jac=jac, rtol=self.opt["rtol"], atol=self.opt["atol"])
        sol = solve_ivp(rhs, (0.0, T), y0, events=evs or None, first_step=min(1e-6 if ramp is not None else 1e-4, T), **kw_)
        if sol.status < 0:
            raise SolveFail(sol.message)
        self.stat["steps"] += len(sol.t)
        te, ye, end = float(sol.t[-1]), sol.y[:, -1], "time"

        def refine(fun, t_guess):
            """polish an event: re-integrate the last step from its start instead of trusting the dense output"""
            i = max(0, int(np.searchsorted(sol.t, t_guess)) - 1)
            ta, ya = float(sol.t[i]), sol.y[:, i]
            pts = []
            tt = t_guess
            for it in range(8):
                sb = solve_ivp(rhs, (ta, tt), ya, first_step=(tt - ta) / 4, **kw_)
                v = fun(tt, sb.y[:, -1])
                pts.append((tt, v, sb.y[:, -1]))
                if abs(v) < 1e-10 or it == 7:
                    break
                if len(pts) == 1:
                    tt = tt * (1 - 1e-9) if v > 0 else tt * (1 + 1e-9)
                    tt = max(tt, ta + 0.5 * (t_guess - ta))
                else:
                    (t1, v1, _), (t2, v2, _) = pts[-2], pts[-1]
                    if v2 == v1:
                        break
                    tt = t2 - v2 * (t2 - t1) / (v2 - v1)
            b = min(pts, key=lambda a: abs(a[1]))
            return b[0], b[2]

        if sol.status == 1:
            for k, nm in enumerate(names):
                if nm != "mark" and len(sol.t_events[k]):
                    end = nm
                    te, ye = refine(evs[k], float(sol.t_events[k][0]))
        qm = None
        if mark is not None and len(sol.t_events[names.index("mark")]):
            tm, _ = refine(evs[names.index("mark")], float(sol.t_events[names.index("mark")][0]))
            qm = ctrl[1] * tm / 3600.0
        for k, p in enumerate(act):
            self.y[p] = ye[k * n:(k + 1) * n].copy()
        phe, _ = alg(te, ye)
        Ie = cur(te, ye)
        for p in range(P):
            self.g[p]["f"], self.g[p]["r"] = float(f1[p]), float(r1[p])
        self.clock += te
        return dict(q=(x_start - self.total()) / W_X, t=te, end=end, I_end=Ie, phi_end=phe, q_mark=qm)

    charge = Cell.charge


# ================================================================== C3b: slow-particle map
SHAPES = ["fw1", "fw0.1", "fw0.01", "fw0.001", "fw0.0001", "fw1e-05", "fw1e-06", "fw0", "rw0.3", "rw1", "rw3", "rw10", "rw30", "rw100"]
OPS = [f"O{k}" for k in range(1, 13)]


def map_run(op, w, shape, scale=1.0, N=32, tol=1e-7, h0=1e-3, hfac=1.0, cv_cap=10.0, engine=None, ncyc=3):
    kind, val = (shape[:2], float(shape[2:])) if shape != "none" else ("none", 0.0)
    groups = [dict(w=1.0 - w, x=X0, name="body")]
    frozen_slow = kind == "fw" and val == 0.0
    if w > 0 and not frozen_slow:
        groups.append(dict(w=w, x=X0, f=val if kind == "fw" else 1.0, r=val if kind == "rw" else 0.0, name="slow"))
    cell = (engine or Cell)(groups, N, tol, h0, hfac)
    cut = 0.01 * scale
    rows = []
    for cyc in range(1, ncyc + 1):
        chg = 0.025 if op == "O11" else 0.1
        if op == "O9":
            qc, qcv, ic, sg = cell.charge(chg * scale, cv=False)
        elif op == "O12":
            qc, qcv, ic, sg = cell.charge(chg * scale, hold_h=24.0)
        else:
            qc, qcv, ic, sg = cell.charge(chg * scale, icut=cut, cap_h=cv_cap)
        dr = {"O1": 0.2, "O2": 0.1, "O3": 0.05, "O4": 0.025, "O11": 0.025}.get(op, 0.1) * scale
        vlow = 2.6 if op in ("O8", "O12") else 3.0
        segs = [cell.seg(("C", -dr), vlim=vlow)]
        if op in ("O5", "O6"):
            segs.append(cell.seg(("C", 0.0), dur=(1.0 if op == "O5" else 10.0) * 3600))
            segs.append(cell.seg(("C", -0.05 * scale), vlim=vlow))
        elif op == "O7":
            segs.append(cell.seg(("V", vlow), icut=cut, dur=24 * 3600.0))
        elif op in ("O8", "O10", "O12"):
            segs.append(cell.seg(("V", vlow), dur=24 * 3600.0))
        qd = -sum(s["q"] for s in segs)
        rows.append(dict(cycle=cyc, Qc=qc, Qd=qd, CE=qd / qc, cv_share=qcv / qc, end_cur=segs[-1]["I_end"], end_cur_chg=ic,
                         x_slow=(X0 if frozen_slow else (cell.mean(1) if w > 0 else None)), x_body=cell.mean(0),
                         ends=[s["end"] for s in sg] + [s["end"] for s in segs], t_h=[s["t"] / 3600 for s in sg] + [s["t"] / 3600 for s in segs]))
    return rows, dict(cell.stat)


# ================================================================== C3c: re-contact readout
CUT = 0.01


def z_of(soc):
    return (X0 - SOC_X[soc]) / W_X


def truth_spec(tid):
    """translate a truth id into physics (DESIGN 4-4, 12-2 items 13-18)"""
    p = tid.split("|")
    s = dict(id=tid, group=p[0], app=p[1], soc=p[2], t1=float(p[3][1:]), qb=0.9, D=1.0, body="one", fb=1.0, fr=1.0,
             ret=[], slow=None, cancel=False, Rr=1.0)
    rest = p[4:]
    end = {"top": X_TOP, "x0": X0}
    g = p[0]
    if g == "G1":
        r = float(rest[0][1:])
        s["ret"] = [(r, end[rest[1]])]
        s["fr"] = float(rest[2][2:])
    elif g == "G2":
        s["ret"] = [(0.05, SOC_X[rest[0][3:]])]
    elif g == "G3":
        if rest[0] == "cancel":
            s["cancel"] = True
        else:
            s["ret"] = [(float(rest[0][2:]), X0), (float(rest[1][2:]), X_TOP)]
    elif g == "G4":
        s["qb"] = float(rest[0][2:])
        s["ret"] = [(0.05, end[rest[1]])]
    elif g == "G5":
        s["D"], s["Rr"] = 0.1, float(rest[0][1:])
        s["ret"] = [(0.05, end[rest[1]])]
    elif g == "G6":
        s["fb"] = 2.0
        s["ret"] = [(0.05, end[rest[0]])]
    elif g == "N0":
        pass
    elif g == "N1":
        s["fb"] = 10.0
    elif g in ("N2", "N3"):
        s["slow"] = (rest[0][:2], float(rest[0][2:]))
        if g == "N3":
            s["fb"] = 10.0
    elif g == "N4":
        s["body"], s["D"] = rest[0], float(rest[1][1:])
        if s["body"] == "two":
            s["fb"] = 10.0
    else:
        raise ValueError(tid)
    return s


class Readout:
    def __init__(self, N=32, tol=1e-7, h0=1e-3, hfac=1.0, xinit=X0, cv_cap=None, engine=None):
        self.kw = dict(N=N, tol=tol, h0=h0, hfac=hfac)
        self.engine = engine or Cell
        self.xinit, self.cv_cap = xinit, cv_cap
        self.mem_ab, self.mem_d, self.mem_un = {}, {}, {}

    # a + b
    def prefix_ab(self, s):
        key = (s["app"], s["qb"], s["D"], s["body"], s["slow"])
        if key in self.mem_ab:
            return self.mem_ab[key]
        qb, D = s["qb"], s["D"]
        if s["body"] == "one":
            wb = qb - (0.05 if s["slow"] else 0.0)
            gr = [dict(w=wb, x=self.xinit, D=D, name="body")]
        else:
            gr = [dict(w=qb / 2, x=self.xinit, D=D, R=0.5, name="body"), dict(w=qb / 2, x=self.xinit, D=D, R=2.0, name="body")]
        if s["slow"]:
            k, v = s["slow"]
            gr.append(dict(w=0.05, x=X_TOP if s["app"] == "chg" else X0, D=D, f=v if k == "fw" else 1.0, r=v if k == "rw" else 0.0, name="slow"))
        c = self.engine(gr, **self.kw)
        info = {}
        for cyc in range(3):
            c.charge(0.1, icut=CUT, cap_h=self.cv_cap)
            d = c.seg(("C", -0.05), vlim=3.0, mark=3.57)
        info["Qb"], info["Qb357"] = -d["q"], -d["q_mark"]
        if s["app"] == "chg":
            c.seg(("V", 3.0), dur=36000.0)
        else:
            c.charge(0.1, icut=CUT, cap_h=self.cv_cap)
            c.seg(("V", 4.3), dur=36000.0)
        info["hold_means"] = c.mean().tolist()
        info["hold_total"] = c.total()
        self.mem_ab[key] = (c, info)
        return self.mem_ab[key]

    # c + d
    def prefix_d(self, s):
        c0, info = self.prefix_ab(s)
        key = (s["app"], s["qb"], s["D"], s["body"], s["slow"], s["soc"], s["t1"])
        if key in self.mem_d:
            return self.mem_d[key]
        c = c0.copy()
        z = z_of(s["soc"])
        chg = s["app"] == "chg"
        q = (z if chg else 1 - z) * info["Qb"]
        a = c.seg(("C", 0.1 if chg else -0.1), dur=q / 0.1 * 3600.0, vlim=4.3 if chg else 3.0)
        e = dict(c_end=a["end"], c_phi=a["phi_end"])
        b = c.seg(("C", 0.0), dur=s["t1"] * 3600.0)
        body = [i for i, g in enumerate(c.g) if g["name"] == "body"]
        m = c.mean()
        e["xc"] = float(c.w[body] @ m[body] / c.w[body].sum())
        e["means"] = m.tolist()
        e["V1"] = b["phi_end"]
        self.mem_d[key] = (c, info, e)
        return self.mem_d[key]

    def after(self, c, s, pressed, sp=None):
        """e..h"""
        o = {}
        chg = s["app"] == "chg"
        if pressed:
            ramp = []
            for g in c.g:
                if g["name"] == "ret":
                    ramp.append((s["fr"], 0.0))
                else:                                       # body and slow group end at the body's new factor, no resistance
                    ramp.append((s["fb"], 0.0))
            c.seg(("C", 0.0), dur=60.0, ramp=ramp)
        else:
            c.seg(("C", 0.0), dur=60.0)
        o["V2"] = c.seg(("C", 0.0), dur=7200.0 - 60.0)["phi_end"]
        o["means2"] = c.mean().tolist()
        o["V10"] = c.seg(("C", 0.0), dur=36000.0 - 7200.0)["phi_end"]
        o["means10"] = c.mean().tolist()
        if chg:
            a = c.charge(0.05, icut=CUT, cap_h=self.cv_cap)
            o["g"], o["g357"] = a[0], 0.0
        else:
            a = c.seg(("C", -0.05), vlim=3.0, mark=3.57)
            o["g"], o["g357"] = -a["q"], (-a["q_mark"] if a["q_mark"] is not None else 0.0)
            c.charge(0.1, icut=CUT, cap_h=self.cv_cap)
        d = c.seg(("C", -0.05), vlim=3.0, mark=3.57)
        o["Qa"], o["Qa357"] = -d["q"], -d["q_mark"]
        o["x_end"] = c.mean().tolist()
        o["time_s"] = c.clock
        return o

    def run(self, tid):
        s = truth_spec(tid)
        c0, info, e = self.prefix_d(s)
        ukey = (s["app"], s["qb"], s["D"], s["body"], s["slow"], s["soc"], s["t1"])
        if ukey not in self.mem_un:
            self.mem_un[ukey] = self.after(c0.copy(), s, False)
        u = self.mem_un[ukey]
        if s["cancel"]:
            r = 0.10
            ra = r * (e["xc"] - X_TOP) / W_X
            s["ret"] = [(ra, X0), (r - ra, X_TOP)]
        if s["group"] == "N0" or (s["group"] == "N4" and s["body"] == "one"):
            p = u
        else:
            c = c0.copy()
            for (r, x) in s["ret"]:
                c.add(w=r, x=x, R=s["Rr"], D=s["D"], f=0.0, r=0.0, name="ret")
            p = self.after(c, s, True)
        rr = sum(r for r, _ in s["ret"])
        xm = (s["qb"] * e["xc"] + sum(r * x for r, x in s["ret"])) / (s["qb"] + rr)
        chg = s["app"] == "chg"
        names = [g["name"] for g in c0.g]
        res = dict(id=tid, xc=e["xc"], V1=e["V1"], c_end=e["c_end"], Qb=info["Qb"], Qb357=info["Qb357"],
                   xhold=(info["hold_means"][names.index("slow")] if "slow" in names else None), hold_body=info["hold_means"][0],
                   x_slow_press=(e["means"][names.index("slow")] if "slow" in names else None),
                   V2=p["V2"], V10=p["V10"], D2=(p["V2"] - u["V2"]) * 1e3, D10=(p["V10"] - u["V10"]) * 1e3,
                   Grem=p["g"] - u["g"], Grem357=p["g357"] - u["g357"], g=p["g"], g357=p["g357"], ug=u["g"], u357=u["g357"],
                   Qa=p["Qa"], Qa357=p["Qa357"], G=p["Qa"] - info["Qb"], G357=p["Qa357"] - info["Qb357"], uQa=u["Qa"], uQa357=u["Qa357"],
                   uV2=u["V2"], uV10=u["V10"], time_s=p["time_s"],
                   step_mV=(float(U(xm)) - float(U(e["xc"]))) * 1e3, G_formula=rr,
                   Grem_formula=sum(r * ((x - X_TOP) if chg else (X0 - x)) / W_X for r, x in s["ret"]), ret=s["ret"])
        return res


def all_truths():
    """the 444 truths, enumerated from DESIGN 4-4 (names follow the pattern group|approach|SOC|t1|details)"""
    out = []
    for app in ("chg", "dis"):
        for soc in ("0.8", "0.5", "0.2"):
            for t1 in ("t2", "t10"):
                h = f"{app}|{soc}|{t1}"
                out += [f"G1|{h}|r{r}|{e}|fr{f}" for r in ("0.002", "0.01", "0.05", "0.1") for e in ("top", "x0") for f in ("1.0", "0.1")]
                out += [f"N0|{h}", f"N1|{h}"]
                out += [f"N2|{h}|{k}" for k in ("rw1", "rw3", "rw10", "rw30", "rw100", "fw0.01", "fw0.001", "fw0.0001", "fw1e-06")]
            h = f"{app}|{soc}|t10"
            out += [f"G2|{h}|iso{x}" for x in ("0.8", "0.5", "0.2")]
            out += [f"G3|{h}|ra0.05|rc0.05", f"G3|{h}|ra0.02|rc0.08", f"G3|{h}|ra0.08|rc0.02", f"G3|{h}|cancel"]
            if app == "chg":
                out += [f"G4|{h}|qb{q}|{e}" for q in ("0.7", "0.95") for e in ("top", "x0")]
            out += [f"G5|{h}|R{R}|{e}" for R in ("0.5", "2.0") for e in ("top", "x0")]
            out += [f"G6|{h}|{e}" for e in ("top", "x0")]
            out += [f"N3|{h}|{k}" for k in ("rw10", "fw0.0001")]
            out += [f"N4|{h}|one|D0.1", f"N4|{h}|two|D1.0", f"N4|{h}|two|D0.1"]
    return out


# ================================================================== other readings of the document
ALT = {
    "body_from_top": "C3c: the body starts the first cycle at x_top instead of x0 (the document does not state the value)",
    "t2_from_ramp_end": "t2 counted from the end of the 60 s ramp instead of its start",
    "rates_per_connected": "C-rates and C/100 counted on the connected share q_b instead of all active material",
    "z_nominal": "c step uses z = 0.8 / 0.5 / 0.2 instead of the registered 0.8026 / 0.5064 / 0.2103",
    "ramp_6s": "re-contact ramp of 6 s (reading times unchanged)",
    "n3_factor_1": "N3: the slow group ends at factor 1 instead of the body's new factor 10",
}


def alt_readout(name, ids, **kw):
    seg0, after0, qb = Cell.seg, Readout.after, [1.0]
    global z_of
    z0 = z_of

    def seg(self, ctrl, dur=None, icut=None, ramp=None, **k):
        if name == "t2_from_ramp_end" and dur == 7200.0 - 60.0:
            dur = 7200.0
        if name == "rates_per_connected":
            icut = None if icut is None else icut * qb[0]
            if ctrl[0] == "C" and ctrl[1] != 0:
                ctrl, dur = ("C", ctrl[1] * qb[0]), None if dur is None else dur / qb[0]
        if name == "ramp_6s" and dur == 60.0:
            seg0(self, ctrl, dur=6.0, ramp=ramp)
            return seg0(self, ctrl, dur=54.0)
        if name == "n3_factor_1" and ramp is not None and any(a[0] == 10.0 for a in ramp):
            ramp = [(1.0, 0.0) if g["name"] == "slow" else a for g, a in zip(self.g, ramp)]
        return seg0(self, ctrl, dur=dur, icut=icut, ramp=ramp, **k)

    try:
        Cell.seg = seg
        if name == "z_nominal":
            z_of = float
        ro, out = Readout(xinit=X_TOP if name == "body_from_top" else X0, **kw), {}
        for t in ids:
            qb[0] = truth_spec(t)["qb"]
            out[t] = ro.run(t)
    finally:
        Cell.seg, z_of = seg0, z0
    return out


# ================================================================== comparison with the tables
MAP_Q = ("Qc", "Qd", "CE", "cv_share", "end_cur", "end_cur_chg", "x_slow", "x_body")
RO_Q = ("xc", "xhold", "D2", "D10", "Grem", "G", "Grem357", "G357", "Qb", "Qa", "Qb357", "Qa357", "V1", "V2", "V10", "g", "g357", "u357",
        "step_mV", "G_formula", "Grem_formula", "time_s")
YARD = dict(D2=0.05, D10=0.05, step_mV=0.05, V1=5e-5, V2=5e-5, V10=5e-5, time_s=60.0)   # everything else 1e-4 (V and time_s: my own choice)


def load(names):
    d = {}
    for n in names.split(","):
        d.update(json.load(open(n)))
    return d


def intervals(m, kind):
    """3-2 and 12-2 item 12: first grid pair crossing 0.05 and 0.5 from the less slow side; 0.95 = where all slower tested values are >= 0.95"""
    grid = [("rw" + g, float(g)) for g in ("0.3", "1", "3", "10", "30", "100")] if kind == "r" else [("fw" + g, float(g)) for g in ("1", "0.1", "0.01", "0.001", "0.0001", "1e-05", "1e-06")]
    y, g, out = [m[a] for a, _ in grid], [f"{x:g}" for _, x in grid], []
    for th in (0.05, 0.5):
        i = next((k for k, x in enumerate(y) if x >= th), None)
        out.append("not reached" if i is None else f"up to {g[0]}" if i == 0 else f"{g[i-1]} .. {g[i]}")
    i = len(y)
    while i > 0 and y[i - 1] >= 0.95:
        i -= 1
    out.append("not reached" if i == len(y) else f"up to {g[0]}" if i == 0 else f"{g[i-1]} .. {g[i]}")
    return out


def compare(cycles, truths, prefix, mapj, roj):
    M, R = load(mapj), load(roj)
    summary = []

    def dump(path, rows):
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(["id", "quantity", "table_value", "own_value", "difference_own_minus_table"])
            w.writerows(rows)

    def stats(part, rows):
        by = {}
        for i, q, a, b, d in rows:
            by.setdefault(q.split(" cycle")[0], []).append((abs(d), d, i, q, a, b))
        for q, l in by.items():
            l.sort(reverse=True)
            y = YARD.get(q, 1e-4)
            summary.append((part, q, len(l), float(np.median([a[0] for a in l])), l[0][1], l[0][2], l[0][3], y, sum(a[0] > y for a in l)))

    rows, missing = [], []
    for r in csv.DictReader(open(cycles)):
        c = int(r["cycle"])
        if r["id"] not in M:
            missing.append(r["id"])
            continue
        me = dict(M[r["id"]][c - 1])
        ref = f"{r['op']}|w0.1|fw1|x1"
        if r["M"] != "" and ref in M:
            me["M"] = 1 - me["Qd"] / M[ref][c - 1]["Qd"]
        for q in MAP_Q + ("M",):
            if r[q] == "" or me.get(q) is None:
                continue
            a = float(r[q])
            rows.append((r["id"], f"{q} cycle {c}", a, me[q], me[q] - a))
    dump(prefix + "_map.csv", rows)
    stats("map", rows)
    tm = {r["id"]: float(r["M_over_w"]) for r in csv.DictReader(open(cycles)) if r["cycle"] == "3" and r["w"] == "0.1"}
    om = {k: (1 - M[k][2]["Qd"] / M[k.split("|")[0] + "|w0.1|fw1|x1"][2]["Qd"]) / 0.1 for k in M if "|w0.1|" in k}
    with open(prefix + "_intervals.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["operation", "kind", "threshold", "interval_from_table_M", "interval_from_own_M", "same"])
        for op in OPS:
            for kind, k2 in (("r_w [ohm m2]", "r"), ("f_w", "f")):
                a, b = (intervals({k.split("|")[2]: x for k, x in d.items() if k.startswith(op + "|")}, k2) for d in (tm, om))
                for t, x, y in zip(("0.05", "0.5", "0.95"), a, b):
                    w.writerow([op, kind, t, x, y, x == y])
    rows = []
    for r in csv.DictReader(open(truths)):
        me = R.get(r["id"])
        if me is None or "error" in me or r["error"]:
            missing.append(r["id"])
            continue
        for q in RO_Q:
            if r[q] == "" and me[q] is None:
                continue
            a = float(r[q])
            rows.append((r["id"], q, a, me[q], me[q] - a))
    dump(prefix + "_readout.csv", rows)
    stats("readout", rows)
    print(f"{'part':8s}{'quantity':13s}{'n':>5s} {'median':>9s} {'largest':>10s}  yardstick  outside   at")
    with open(prefix + "_summary.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["part", "quantity", "n", "median_abs_difference", "largest_difference", "at_id", "at_quantity", "yardstick", "n_outside"])
        for x in summary:
            w.writerow(x)
            print(f"{x[0]:8s}{x[1]:13s}{x[2]:5d} {x[3]:9.1e} {x[4]:+10.2e}  {x[7]:8.0e} {x[8]:7d}   {x[5]} {x[6] if 'cycle' in x[6] else ''}")
    print("rows without a counterpart:", sorted(set(missing)))


# ================================================================== beyond the table check: does a reading move rule 1 of 4-6?
NOISE = {"optimistic": (0.1, 0.0, 0.05, 1e-4), "normal": (0.3, 0.02, 0.5, 2e-3), "pessimistic": (1.0, 0.1, 2.0, 5e-3)}   # 4-5


def p_claim(D, G, xc, app, noise, t2=10.0, qb=0.9):
    """probability of the step-3 claim (4-6 rules 1 and 4, 12-2 item 19), closed form in D, one-dimensional integral for the hold rule"""
    from scipy.stats import norm
    s0, drift, delta, sq = NOISE[noise]
    sg = math.hypot(s0, drift * t2)
    crit, thr, side = 5 * sg + delta, 5 * math.sqrt(2) * sq, 1.0 if app == "chg" else -1.0
    mu = side * D + delta                                                    # offset taken towards the claim
    a = (crit - mu) / sg
    if a > 8:
        return 0.0
    n = np.linspace(max(a, -8.0), 8.0, 801)
    excess = np.maximum(mu + sg * n - crit, 0.0) * 1e-3
    xx = np.linspace(X_TOP + 1e-9, X0 - 1e-9, 20001)
    uu = U(xx)
    xm = np.interp(-(float(U(xc)) + side * excess), -uu, xx)
    rD = qb * (xc - xm) / (xm - X_TOP) if side > 0 else qb * (xm - xc) / (X0 - xm)
    gmin = np.minimum(rD - thr, rD / 1.3)                                    # not held <=> G_obs >= gmin
    f = norm.pdf(n) * norm.cdf((G - gmin) / (math.sqrt(2) * sq))
    return float(np.sum(0.5 * (f[1:] + f[:-1]) * np.diff(n)))


def margins(truths, own, alts):
    """r_P / f_P of rule 1 (N2 and N3, t1 10 h, t2 10 h) from the table, the own numbers and other readings"""
    tab = {r["id"]: dict(D10=float(r["D10"]), G=float(r["G"]), xc=float(r["xc"])) for r in csv.DictReader(open(truths))}
    base = load(own)
    sets = {"table": tab, "own": base}
    for a in alts:
        name = a.split("/")[-1].rsplit(".", 1)[0]
        sets[name] = dict(base, **load(a))
    R_, F_ = ("rw1", "rw3", "rw10", "rw30", "rw100"), ("fw0.01", "fw0.001", "fw0.0001", "fw1e-06")
    lines = ["reading,approach,SOC,noise,r_P,f_P," + ",".join("P_" + k for k in R_ + F_ + ("N3_rw10", "N3_fw0.0001"))]
    res = {}
    for name, d in sets.items():
        for app in ("chg", "dis"):
            for soc in ("0.8", "0.5", "0.2"):
                for noise in NOISE:
                    p = {}
                    for g, keys in (("N2", R_ + F_), ("N3", ("rw10", "fw0.0001"))):
                        for k in keys:
                            x = d[f"{g}|{app}|{soc}|t10|{k}"]
                            p[g + k] = p_claim(x["D10"], x["G"], x["xc"], app, noise)
                    def last(keys):
                        out = "none"
                        for k in keys:
                            if p["N2" + k] > 0.05 or p.get("N3" + k, 0.0) > 0.05:
                                break
                            out = k[2:]
                        return out
                    res[(name, app, soc, noise)] = (last(R_), last(F_), p)
                    lines.append(f"{name},{app},{soc},{noise},{last(R_)},{last(F_)}," + ",".join(f"{p[k]:.4f}" for k in ["N2" + q for q in R_ + F_] + ["N3rw10", "N3fw0.0001"]))
    print("cells (approach, SOC, noise) whose r_P or f_P differs from the table's numbers:")
    for name in sets:
        diff = [(k[1:], res[("table",) + k[1:]][:2], v[:2]) for k, v in res.items() if k[0] == name and v[:2] != res[("table",) + k[1:]][:2]]
        print(f"  {name}: {len(diff)}")
        for c, x, y in diff:
            print(f"      {' '.join(c):24s} table r_P {x[0]:5s} f_P {x[1]:7s} -> r_P {y[0]:5s} f_P {y[1]}")
    k = ("chg", "0.5", "normal")
    print("main cell (charge approach, SOC 0.5, normal noise), P(false claim) at r_w 30 and its D(10 h):")
    for name, d in sets.items():
        print(f"  {name:22s} D {d['N2|chg|0.5|t10|rw30']['D10']:+.3f} mV   P {res[(name,) + k][2]['N2rw30']:.4f}")
    return lines


# ================================================================== command line
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("part", choices=["map", "readout", "converge", "engines", "readings", "compare", "margins"])
    ap.add_argument("args", nargs="*")
    for k in ("ops", "shapes", "app", "soc", "groups", "ids", "alt"):
        ap.add_argument("--" + k, default="")
    ap.add_argument("--extra", action="store_true", help="map: also the w = 0.2 and the reference runs of 3-1")
    ap.add_argument("--docgrid", action="store_true", help="DIAGNOSTIC: own finite volumes on the document's 80-cell grid")
    ap.add_argument("--N", type=int, default=32)
    ap.add_argument("--tol", type=float, default=1e-7)
    ap.add_argument("--h0", type=float, default=1e-3)
    ap.add_argument("--hfac", type=float, default=1.0)
    a = ap.parse_args()
    kw = dict(N=a.N, tol=a.tol, h0=a.h0, hfac=a.hfac)
    if a.docgrid:
        Cell.FV = (80, 4.0, "lin")
    pick = lambda s, full: s.split(",") if s else list(full)
    t0 = time.time()
    truths = a.ids.split(",") if a.ids else [r for r in all_truths() if (not a.app or r.split("|")[1] in a.app.split(","))
                                             and (not a.soc or r.split("|")[2] in a.soc.split(","))
                                             and (not a.groups or r.split("|")[0] in a.groups.split(","))]
    if a.part == "map":
        ids = a.ids.split(",") if a.ids else [f"{op}|w0.1|{sh}|x1" for op in pick(a.ops, OPS) for sh in pick(a.shapes, SHAPES)]
        if a.extra:
            ids += [f"{op}|w0.2|{sh}|x1" for op in ("O2", "O8", "O12") for sh in ("fw0.01", "fw0.0001", "rw3", "rw30")]
            ids += [f"{op}|w0.0|none|{x}" for op in ("O2", "O8", "O12") for x in ("x1", "x1.111")]
        res = {}
        for rid in ids:
            op, w, sh, x = rid.split("|")
            res[rid], st = map_run(op, float(w[1:]), sh, scale=1 / 0.9 if x == "x1.111" else 1.0, **kw)
            print(f"{rid:24s} steps {st['steps']:5d} Qd(3) {res[rid][2]['Qd']:.8f}", flush=True)
        json.dump(res, open(a.args[0], "w"))
    elif a.part == "readout":
        ro, res = Readout(**kw), {}
        for tid in truths:
            try:
                r = res[tid] = ro.run(tid)
                print(f"{tid:44s} D10 {r['D10']:.6f} Grem {r['Grem']:.8f} G {r['G']:.8f}", flush=True)
            except Exception as e:                                    # reported, never hidden
                res[tid] = dict(id=tid, error=repr(e))
                print(f"{tid:44s} ERROR {e!r}", flush=True)
        json.dump(res, open(a.args[0], "w"))
    elif a.part == "readings":
        res = alt_readout(a.alt, truths, **kw)
        json.dump(res, open(a.args[0], "w"))
        if len(a.args) > 1:                                           # second argument: the standard readout json(s)
            base = load(a.args[1])
            print(f"# {a.alt}: {ALT[a.alt]}")
            for g in sorted({t.split("|")[0] for t in res}):
                for q in ("xc", "xhold", "D2", "D10", "Grem", "G", "Qb", "Qa"):
                    l = [(abs(r[q] - base[t][q]), r[q] - base[t][q], t) for t, r in res.items() if t.split("|")[0] == g and r[q] is not None]
                    if l:
                        m = max(l)
                        print(f"{a.alt},{g},{q},{m[1]:+.3e},{m[2]}")
    elif a.part == "converge":
        fine = dict(N=48, tol=1e-9, h0=1e-4, hfac=0.5)
        sets = [dict(N=16), dict(N=24), dict(N=48), dict(tol=1e-6), dict(tol=1e-8), dict(h0=1e-2), {}]
        name = lambda s: " ".join(f"{k}={v:g}" for k, v in s.items()) or "standard (N=32 tol=1e-7 h0=1e-3)"
        for op, sh in (("O1", "fw0.01"), ("O2", "rw3"), ("O7", "fw1e-05"), ("O8", "fw0.001"), ("O12", "rw30")):
            ref = map_run(op, 0.1, sh, **fine)[0]
            for st in sets:
                r = map_run(op, 0.1, sh, **st)[0]
                print(f"map {op}|{sh:8s} {name(st):36s}", " ".join(f"{q} {max(abs(x[q] - y[q]) for x, y in zip(r, ref)):.1e}" for q in ("Qc", "Qd", "cv_share", "x_slow", "x_body")), flush=True)
        for tid in ("G1|dis|0.5|t2|r0.1|x0|fr0.1", "G5|dis|0.5|t10|R0.5|x0", "N2|dis|0.5|t2|rw10", "N4|dis|0.2|t10|two|D0.1"):
            ref = Readout(**fine).run(tid)
            for st in sets:
                r = Readout(**st).run(tid)
                print(f"{tid:30s} {name(st):36s}", " ".join(f"{q} {abs(r[q] - ref[q]):.1e}" for q in ("xc", "D2", "D10", "Grem", "G", "Qb", "Qa")), flush=True)
    elif a.part == "engines":
        for op, sh in (("O1", "fw1"), ("O2", "rw3"), ("O7", "fw0.001"), ("O9", "fw0.01")):
            r, ref = map_run(op, 0.1, sh, engine=MolCell, ncyc=1)[0], map_run(op, 0.1, sh, tol=1e-9, ncyc=1)[0]
            print(f"map {op}|{sh:8s} engine 2 - engine 1:", " ".join(f"{q} {r[0][q] - ref[0][q]:+.1e}" for q in ("Qc", "Qd", "cv_share", "x_slow", "x_body")), flush=True)
        MolCell.DEF.update(rtol=1e-8, atol=1e-10)
        r2, r1 = Readout(engine=MolCell), Readout(tol=1e-8, N=40)
        for tid in (a.ids.split(",") if a.ids else ("G1|dis|0.5|t10|r0.1|x0|fr0.1", "G3|chg|0.5|t10|cancel", "G5|chg|0.8|t10|R2.0|x0", "G5|dis|0.5|t10|R0.5|x0",
                                                    "G6|chg|0.2|t10|x0", "N2|dis|0.5|t2|rw10", "N3|chg|0.5|t10|fw0.0001", "N4|dis|0.2|t10|two|D0.1")):
            x, y = r2.run(tid), r1.run(tid)
            print(f"{tid:30s} engine 2 - engine 1:", " ".join(f"{q} {x[q] - y[q]:+.1e}" for q in ("xc", "D2", "D10", "Grem", "G", "Qb", "Qa")), flush=True)
    elif a.part == "compare":
        compare(*a.args)
    elif a.part == "margins":
        open(a.args[0], "w").write("\n".join(margins(a.args[1], a.args[2], a.args[3:])) + "\n")
    print(f"[{a.part}] {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()
