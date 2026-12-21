"""2D (plane strain) toy of the producer's lid mechanics - my own code, synthetic only.
Same pieces as scripts/suyoung_3d_am_benchmark.py substep_kernel: quadratic B-spline MLS-MPM, Hencky + J2, one velocity field per
colour, linear lid c = clamp(k + 0.5 - z_lid/dx, 0, 1) applied before and after the multi-field contact, integer floor plane,
two-stage platen + proportional servo in the hold, 20 substeps per frame.  Lengths in um, rho_SE = 1, stress in GPa."""
import numpy as np, math
from numba import njit
E_SE, NU_SE, Y_SE, E_AM, NU_AM, Y_AM, RHO = 22.06, 0.36, 0.30, 140.0, 0.25, 10.0, 4.85 / 1.64

def lame(E, nu): return E / (2 * (1 + nu)), E * nu / ((1 + nu) * (1 - 2 * nu))

@njit(cache=True, fastmath=False)
def svd2(a, b, c, d):
    e, f, g, h = (a + d) / 2, (a - d) / 2, (c + b) / 2, (c - b) / 2
    q, r = math.hypot(e, h), math.hypot(f, g)
    s1, s2 = q + r, q - r
    a1, a2 = math.atan2(g, f), math.atan2(h, e)
    th, ph = (a2 - a1) / 2, (a2 + a1) / 2
    return ph, th, s1, s2                       # M = R(ph) diag(s1,s2) R(th)

@njit(cache=True)
def step(x, v, C, F, e3, fid, am, m, vol, mu, la, y, gm, gv, gg, act, dx, nx, nz, kf, zl, vp, damp, dt, k_am, mus, out, zf, aff, lf):
    nf = gm.shape[0]; inv = 1.0 / dx
    gm[:] = 0.0; gv[:] = 0.0; gg[:] = 0.0
    for p in range(x.shape[0]):
        X0 = x[p, 0] * inv; X1 = x[p, 1] * inv
        b0 = int(math.floor(X0 - 0.5)); b1 = int(math.floor(X1 - 0.5))
        f0 = X0 - b0; f1 = X1 - b1
        w0 = (0.5 * (1.5 - f0) ** 2, 0.75 - (f0 - 1.0) ** 2, 0.5 * (f0 - 0.5) ** 2)
        w1 = (0.5 * (1.5 - f1) ** 2, 0.75 - (f1 - 1.0) ** 2, 0.5 * (f1 - 0.5) ** 2)
        g0 = ((f0 - 1.5) * inv, 2.0 * (1.0 - f0) * inv, (f0 - 0.5) * inv)   # true gradient (d/dx)
        g1 = ((f1 - 1.5) * inv, 2.0 * (1.0 - f1) * inv, (f1 - 0.5) * inv)
        a00 = 1 + dt * C[p, 0, 0]; a01 = dt * C[p, 0, 1]; a10 = dt * C[p, 1, 0]; a11 = 1 + dt * C[p, 1, 1]
        t00 = a00 * F[p, 0, 0] + a01 * F[p, 1, 0]; t01 = a00 * F[p, 0, 1] + a01 * F[p, 1, 1]
        t10 = a10 * F[p, 0, 0] + a11 * F[p, 1, 0]; t11 = a10 * F[p, 0, 1] + a11 * F[p, 1, 1]
        ph, th, s1, s2 = svd2(t00, t01, t10, t11)
        e1 = math.log(max(s1, 1e-3)); e2 = math.log(max(s2, 1e-3)); ez = e3[p]
        tr = (e1 + e2 + ez) / 3.0
        d1 = e1 - tr; d2 = e2 - tr; d3 = ez - tr
        dn = math.sqrt(d1 * d1 + d2 * d2 + d3 * d3 + 1e-16)
        ys = y[p] / (math.sqrt(6.0) * mu[p])
        cp, sp, ct, st = math.cos(ph), math.sin(ph), math.cos(th), math.sin(th)
        if dn > ys:
            q = ys / dn
            e1 = d1 * q + tr; e2 = d2 * q + tr; e3[p] = d3 * q + tr; ez = e3[p]
            s1 = math.exp(e1); s2 = math.exp(e2)
            t00 = cp * s1 * ct - sp * s2 * st; t01 = -cp * s1 * st - sp * s2 * ct
            t10 = sp * s1 * ct + cp * s2 * st; t11 = -sp * s1 * st + cp * s2 * ct
        F[p, 0, 0] = t00; F[p, 0, 1] = t01; F[p, 1, 0] = t10; F[p, 1, 1] = t11
        ts = la[p] * (e1 + e2 + ez)
        k1 = 2 * mu[p] * e1 + ts; k2 = 2 * mu[p] * e2 + ts
        s00 = k1 * cp * cp + k2 * sp * sp; s11 = k1 * sp * sp + k2 * cp * cp; s01 = (k1 - k2) * cp * sp
        cst = -dt * vol[p] * 4.0 * inv * inv
        A00 = cst * s00 + m[p] * C[p, 0, 0]; A01 = cst * s01 + m[p] * C[p, 0, 1]
        A10 = cst * s01 + m[p] * C[p, 1, 0]; A11 = cst * s11 + m[p] * C[p, 1, 1]
        f = fid[p]
        for i in range(3):
            ii = (b0 + i) % nx; dp0 = (i - f0) * dx
            for k in range(3):
                kk = b1 + k; dp1 = (k - f1) * dx; w = w0[i] * w1[k]
                gm[f, ii, kk] += w * m[p]
                gv[f, ii, kk, 0] += w * (m[p] * v[p, 0] + A00 * dp0 + A01 * dp1)
                gv[f, ii, kk, 1] += w * (m[p] * v[p, 1] + A10 * dp0 + A11 * dp1)
                gg[f, ii, kk, 0] += m[p] * g0[i] * w1[k]; gg[f, ii, kk, 1] += m[p] * w0[i] * g1[k]
    mc = 1e-6 * vol[-1]; mk = 1e-4 * vol[-1]
    imp0 = 0.0; imp1 = 0.0; L = zl * inv; sd = 1.0 / (1.0 + damp)
    for pas in range(2):
        for f in range(nf):
            for i in range(nx):
                for k in range(nz):
                    mm = gm[f, i, k]
                    if pas == 0:
                        if mm > mc:
                            va = vp * min(max((k * dx - zf) / (zl - zf), 0.0), 1.0) if aff else 0.0   # producer damp_dev (load) / damp_ul (hold)
                            gv[f, i, k, 0] *= sd / mm; gv[f, i, k, 1] = va + (gv[f, i, k, 1] / mm - va) * sd
                        else:
                            gv[f, i, k, 0] = 0.0; gv[f, i, k, 1] = 0.0
                    if mm > mc:
                        if lf < 0:
                            if k <= kf and gv[f, i, k, 1] < 0.0: gv[f, i, k, 1] = 0.0
                        else:                                # mirror image of the lid weight for a floor at lf cells
                            cf = min(max(lf - k + 0.5, 0.0), 1.0)
                            if cf > 0.0 and gv[f, i, k, 1] < 0.0: gv[f, i, k, 1] = (1.0 - cf) * gv[f, i, k, 1]
                        c = min(max(k + 0.5 - L, 0.0), 1.0)
                        if c > 0.0 and gv[f, i, k, 1] > vp:
                            q = mm * c * (gv[f, i, k, 1] - vp)
                            if f < k_am: imp1 += q
                            else: imp0 += q
                            gv[f, i, k, 1] = vp + (1.0 - c) * (gv[f, i, k, 1] - vp)
        if pas == 0:
            for i in range(nx):
                for k in range(nz):
                    na = 0
                    for f in range(nf):
                        if gm[f, i, k] > mk: act[na] = f; na += 1
                    if na < 2: continue
                    for sw in range(1 if na == 2 else 8):
                        for ia in range(na):
                            a = act[ia]; ma = gm[a, i, k]
                            for ib in range(ia + 1, na):
                                b = act[ib]; mb = gm[b, i, k]
                                # producer: n = grad_b/m_b - grad_a/m_a with its gw = -d(weight)/dx_p; gg here = +d(weight)/dx_p
                                n0 = -(gg[b, i, k, 0] / mb - gg[a, i, k, 0] / ma); n1 = -(gg[b, i, k, 1] / mb - gg[a, i, k, 1] / ma)
                                nn = math.hypot(n0, n1)
                                if nn <= 1e-12: continue
                                n0 /= nn; n1 /= nn
                                r0 = gv[a, i, k, 0] - gv[b, i, k, 0]; r1 = gv[a, i, k, 1] - gv[b, i, k, 1]
                                vn = r0 * n0 + r1 * n1
                                if vn > 0.0:
                                    ms = ma * mb / (ma + mb); jn = ms * vn
                                    t0 = r0 - vn * n0; t1 = r1 - vn * n1; tn = math.hypot(t0, t1)
                                    muf = mus[0] if (a >= k_am) else (mus[2] if b < k_am else mus[1])
                                    j0 = jn * n0; j1 = jn * n1
                                    if muf > 0 and tn > 1e-12:
                                        jt = min(muf * jn, ms * tn) / tn
                                        j0 += jt * t0; j1 += jt * t1
                                    gv[a, i, k, 0] -= j0 / ma; gv[a, i, k, 1] -= j1 / ma
                                    gv[b, i, k, 0] += j0 / mb; gv[b, i, k, 1] += j1 / mb
    out[0] = imp0; out[1] = imp1
    Lx = nx * dx
    for p in range(x.shape[0]):
        X0 = x[p, 0] * inv; X1 = x[p, 1] * inv
        b0 = int(math.floor(X0 - 0.5)); b1 = int(math.floor(X1 - 0.5))
        f0 = X0 - b0; f1 = X1 - b1
        w0 = (0.5 * (1.5 - f0) ** 2, 0.75 - (f0 - 1.0) ** 2, 0.5 * (f0 - 0.5) ** 2)
        w1 = (0.5 * (1.5 - f1) ** 2, 0.75 - (f1 - 1.0) ** 2, 0.5 * (f1 - 0.5) ** 2)
        n0 = 0.0; n1 = 0.0; c00 = 0.0; c01 = 0.0; c10 = 0.0; c11 = 0.0; f = fid[p]
        for i in range(3):
            ii = (b0 + i) % nx; dp0 = (i - f0) * dx
            for k in range(3):
                kk = b1 + k; dp1 = (k - f1) * dx; w = w0[i] * w1[k]
                a0 = gv[f, ii, kk, 0]; a1 = gv[f, ii, kk, 1]
                n0 += w * a0; n1 += w * a1
                c00 += w * a0 * dp0; c01 += w * a0 * dp1; c10 += w * a1 * dp0; c11 += w * a1 * dp1
        q = 4.0 * inv * inv
        v[p, 0] = n0; v[p, 1] = n1
        C[p, 0, 0] = q * c00; C[p, 0, 1] = q * c01; C[p, 1, 0] = q * c10; C[p, 1, 1] = q * c11
        x[p, 0] = (x[p, 0] + dt * n0) % Lx
        x[p, 1] = min(max(x[p, 1] + dt * n1, 0.5 * dx), (nz - 2) * dx)

def pack(seed, Lx, n_am, rng_tries=400000, dens=0.42, n_se=None):
    """AM discs alternate low / high (so that the high ones meet the lid) with jitter; SE discs by random insertion."""
    rng = np.random.default_rng(seed); R, r = 3.0, 0.5
    if n_se is None: n_se = int(round(n_am * math.pi * R * R * 0.25 * RHO / (math.pi * r * r)))
    H = (n_am * math.pi * R * R + n_se * math.pi * r * r) / Lx / dens
    def dist(a, b):
        d = a[0] - b[0]; d -= round(d / Lx) * Lx
        return math.hypot(d, a[1] - b[1])
    A = []
    for a in range(n_am):
        for _ in range(100000):
            low = a % 2 == 0
            c = ((a + .5) * Lx / n_am + rng.uniform(-.35, .35), (R + .05 + rng.uniform(0, .5)) if low else (H - R - .03 - rng.uniform(0, .25)))
            if all(dist(c, q) > 2 * R + .05 for q in A): A.append(c); break
        else: raise RuntimeError("AM pack")
    B = []; t = 0
    while len(B) < n_se:
        c = (rng.uniform(0, Lx), rng.uniform(r + .02, H - r - .02)); t += 1
        if all(dist(c, a) > R + r + .02 for a in A) and all(dist(c, b) > 2 * r + .02 for b in B): B.append(c)
        if t > rng_tries: raise RuntimeError("SE pack %d/%d" % (len(B), n_se))
    return np.array(A), np.array(B), H

def colour(P, rad, Lx, extra=0.5):
    col = []
    for i, p in enumerate(P):
        bad = set()
        for j in range(i):
            d = p[0] - P[j][0]; d -= round(d / Lx) * Lx
            if math.hypot(d, p[1] - P[j][1]) < 2 * rad + extra: bad.add(col[j])
        c = 0
        while c in bad: c += 1
        col.append(c)
    return np.array(col)

class Toy:
    def __init__(s, c, seed, Lx=14.0, n_am=2, sz=0.0, dens=0.42, n_se=None):
        s.c, s.dx, s.Lx = c, 1.0 / c, Lx
        A, B, H = pack(seed, Lx, n_am, dens=dens, n_se=n_se)
        s.A, s.B = A, B
        dx = s.dx; s.nx = int(round(Lx * c)); s.kf = int(round(0.5 * c)); s.zf = (s.kf + sz) * dx
        h = dx / 2; P, G, K = [], [], []
        ca, cb = colour(A, 3.0, Lx), colour(B, 0.5, Lx); s.k_am = max(2, ca.max() + 1); s.nf = s.k_am + cb.max() + 1
        for a, q in enumerate(A):
            n = int(math.ceil(3.0 / h)); o = (np.arange(-n, n + 1) + .5) * h
            X, Z = np.meshgrid(o, o, indexing="ij"); k = X * X + Z * Z <= 9.0
            P.append(np.c_[(q[0] + X[k]) % Lx, q[1] + Z[k] + s.zf]); G.append(np.full(k.sum(), a)); K.append(np.full(k.sum(), ca[a]))
        n_ampt = sum(map(len, P))
        for b, q in enumerate(B):
            n = int(math.ceil(0.5 / h)); o = np.arange(-n, n + 1) * h
            X, Z = np.meshgrid(o, o, indexing="ij"); k = X * X + Z * Z <= 0.25 + 1e-12
            P.append(np.c_[(q[0] + X[k]) % Lx, q[1] + Z[k] + s.zf]); G.append(np.full(k.sum(), b)); K.append(np.full(k.sum(), s.k_am + cb[b]))
        s.x = np.vstack(P); s.gid = np.concatenate(G); s.fid = np.concatenate(K).astype(np.int64); N = len(s.x)
        s.am = np.arange(N) < n_ampt
        va, vs = len(A) * math.pi * 9 / n_ampt, len(B) * math.pi * .25 / (N - n_ampt)
        s.vol = np.where(s.am, va, vs); s.m = np.where(s.am, RHO * va, vs)
        (ma, laa), (ms, ls) = lame(E_AM, NU_AM), lame(E_SE, NU_SE)
        s.mu, s.la, s.y = np.where(s.am, ma, ms), np.where(s.am, laa, ls), np.where(s.am, Y_AM, Y_SE)
        s.cp_se, cam = math.sqrt(ls + 2 * ms), math.sqrt((laa + 2 * ma) / RHO)
        s.dt = 0.2 * dx / max(cam, s.cp_se)
        s.v, s.C, s.F, s.e3 = np.zeros((N, 2)), np.zeros((N, 2, 2)), np.tile(np.eye(2), (N, 1, 1)), np.zeros(N)
        s.zl = s.x[:, 1].max() + .5 * dx; s.nz = int(math.ceil(s.zl / dx)) + 6
        s.alloc(); s.H0 = s.zl - s.zf; s.solid = s.vol.sum() / Lx
        s.damp = 2 * .05 * math.pi * s.cp_se / (2 * s.H0) * s.dt
        s.damp_load = s.damp / .05 * 1.0                # toy only: strong affine-free damping in the load (producer: 0)
        s.hist = []; s.nstep = 0; s.lf = -1.0
    def alloc(s):
        s.gm = np.zeros((s.nf, s.nx, s.nz)); s.gv = np.zeros((s.nf, s.nx, s.nz, 2)); s.gg = np.zeros((s.nf, s.nx, s.nz, 2)); s.act = np.zeros(32, np.int64); s.o = np.zeros(2)
    def frame(s, vp, n=20, hold=False, mus=(0.0, .25, .25)):
        p0 = p1 = 0.0
        for _ in range(n):
            s.zl += vp * s.dt
            step(s.x, s.v, s.C, s.F, s.e3, s.fid, s.am, s.m, s.vol, s.mu, s.la, s.y, s.gm, s.gv, s.gg, s.act, s.dx, s.nx, s.nz, s.kf, s.zl, vp,
                 s.damp if hold else s.damp_load, s.dt, s.k_am, mus, s.o, s.zf, 0 if hold else 1, s.lf)
            p0 += s.o[0]; p1 += s.o[1]; s.nstep += 1
        q = s.dt * s.Lx * n
        return p0 / q, p1 / q
    def por(s): return 1 - s.solid / (s.zl - s.zf)
    def load(s, target=.30, mach=(.02, .0075, .0025), por_fast=.26):
        """fast (porosity > por_fast) -> normal -> slow (5-frame mean pressure >= 0.75 target) until three 5-frame means at target"""
        above = 0; slow = False; last = []
        while True:
            m = mach[0] if s.por() > por_fast else mach[2] if slow else mach[1]
            a, b = s.frame(-m * s.cp_se); p = a + b
            s.hist.append(("load", s.nstep, s.zl - s.zf, p, b / max(p, 1e-12)))
            if s.por() > por_fast: continue
            last = (last + [p])[-5:]; q = sum(last) / len(last)
            if len(last) == 5 and q >= .75 * target: slow = True
            above = above + 1 if (slow and q >= target) else 0
            if above >= 3: break
            if s.por() < -.1: raise RuntimeError("no target")
        s.p = p; s.vslow = mach[2] * s.cp_se
    def hold(s, steps, target=.30, kp=.5):
        done = 0
        while done < steps:
            n = min(20, steps - done); e = (target - s.p) / target
            vp = float(np.clip(-kp * e * s.vslow, -s.vslow, s.vslow))
            a, b = s.frame(vp, n, True); s.p = a + b; done += n
            s.hist.append(("hold", done, s.zl - s.zf, s.p, b / max(s.p, 1e-12)))
    def cloud(s): return s.zl - s.x[:, 1], s.m.copy(), s.am.copy()
    def top_gaps(s): return np.array([s.zl - s.x[s.am & (s.gid == a), 1].max() for a in range(len(s.A))])

def restore(path):
    d = np.load(path); s = Toy.__new__(Toy); s.c = int(d["c"]); s.dx = 1.0 / s.c; s.Lx = float(d["Lx"]); s.nx = int(round(s.Lx * s.c)); s.kf = int(round(.5 * s.c)); s.zf = float(d["zf"])
    for k in ("x", "v", "C", "F", "e3", "fid", "gid", "am", "m", "vol"): setattr(s, k, d[k].copy())
    (ma, laa), (ms, ls) = lame(E_AM, NU_AM), lame(E_SE, NU_SE)
    s.mu, s.la, s.y = np.where(s.am, ma, ms), np.where(s.am, laa, ls), np.where(s.am, Y_AM, Y_SE)
    s.cp_se, cam = math.sqrt(ls + 2 * ms), math.sqrt((laa + 2 * ma) / RHO); s.dt = 0.2 * s.dx / max(cam, s.cp_se)
    s.zl = float(d["zl"]); s.k_am = int(d["k_am"]); s.nf = int(s.fid.max()) + 1; s.nz = int(math.ceil(s.zl / s.dx)) + 8; s.alloc()
    s.solid = s.vol.sum() / s.Lx; s.damp = float(d["damp"]); s.damp_load = 0.0; s.vslow = float(d["vslow"]); s.hist = []; s.nstep = 0; s.p = float(d["hold"][-1, 2]); s.lf = -1.0
    s.A = np.zeros(int(d["nam"])); return s
