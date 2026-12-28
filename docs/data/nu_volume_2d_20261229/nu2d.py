"""The comparison of 2026-06-28 (docs/mpm_wallP_conditional_troubleshooting.md, 17-C: only Poisson's ratio changed) done again as a small 2D bed, with the material law of the first model:
one velocity field, fixed-corotated stress, von Mises return mapping, E 1.53 GPa, yield 0.30 GPa.  Pressed to 0.30 GPa and held.   python nu2d.py NU OUT.npz [E]"""
import sys, time, numpy as np, taichi as ti
NU, OUT = float(sys.argv[1]), sys.argv[2]; EY = float(sys.argv[3]) if len(sys.argv) > 3 else 1.53
ti.init(arch=ti.cpu, default_fp=ti.f32, cpu_max_num_threads=2, offline_cache=False, log_level=ti.WARN)
NX, SY, RHO, TARGET = 160, 0.30, 2.0, 0.30; dx = 1.0 / NX; inv = float(NX); PAD = 4; W = 1.0 - 2 * PAD * dx; X0 = PAD * dx; Y0 = PAD * dx
# --- loose bed that just touches: discs of three sizes let down and pushed apart
rng = np.random.default_rng(3); r = rng.choice([0.058, 0.068, 0.078], 44); c = np.c_[rng.uniform(X0 + .08, 1 - X0 - .08, len(r)), np.linspace(.1, 2.2, len(r))]
for k in range(30000):
    c[:, 1] -= 0.0006 if k < 26000 else 0.0
    for _ in range(2):
        d = c[:, None] - c[None]; q = np.sqrt((d ** 2).sum(-1)) + np.eye(len(r)); o = (r[:, None] + r[None]) - q; np.fill_diagonal(o, 0); m = o > 0
        c += 0.5 * ((d / q[..., None]) * (o * m)[..., None]).sum(1); c[:, 0] = np.clip(c[:, 0], X0 + r, 1 - X0 - r); c[:, 1] = np.maximum(c[:, 1], Y0 + r)
P, ID = [], []
for i, (p, a) in enumerate(zip(c, r)):
    n = int(a / (dx / 2)) + 2; g = np.stack(np.meshgrid(*[np.arange(-n, n + 1) * dx / 2] * 2), -1).reshape(-1, 2) + dx / 4; g = g[(g ** 2).sum(1) <= (a - .1 * dx) ** 2]; P.append(p + g); ID += [i] * len(g)
P, ID = np.concatenate(P).astype(np.float32), np.array(ID); n = len(P); top0 = float(P[:, 1].max()) + dx; NY = int(top0 * NX) + 8; vol = (dx / 2) ** 2
mu, la = EY / (2 * (1 + NU)), EY * NU / ((1 + NU) * (1 - 2 * NU)); cs = ((la + 2 * mu) / RHO) ** .5; dt = 0.22 * dx / cs; V = 0.006 * ((25.2 + 1.03) / RHO) ** .5
x, v = ti.Vector.field(2, ti.f32, n), ti.Vector.field(2, ti.f32, n); C, F = ti.Matrix.field(2, 2, ti.f32, n), ti.Matrix.field(2, 2, ti.f32, n); ep = ti.field(ti.f32, n)
gv, gm = ti.Vector.field(2, ti.f32, (NX, NY)), ti.field(ti.f32, (NX, NY)); wall, vw, load = ti.field(ti.f32, ()), ti.field(ti.f32, ()), ti.field(ti.f64, ())
x.from_numpy(P); m0 = vol * RHO
@ti.kernel
def start():
    for p in x: F[p] = ti.Matrix.identity(ti.f32, 2)
@ti.kernel
def p2g():
    for I in ti.grouped(gm): gv[I] = [0, 0]; gm[I] = 0
    for p in x:
        b = (x[p] * inv - .5).cast(int); f = x[p] * inv - b.cast(ti.f32); w = [.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2]
        U, s, Q = ti.svd(F[p]); J = s[0, 0] * s[1, 1]; st = 2 * mu * (F[p] - U @ Q.transpose()) @ F[p].transpose() + ti.Matrix.identity(ti.f32, 2) * la * J * (J - 1); A = -dt * vol * 4 * inv * inv * st + m0 * C[p]
        for i, j in ti.static(ti.ndrange(3, 3)):
            o = ti.Vector([i, j]); wt = w[i][0] * w[j][1]; gv[b + o] += wt * (m0 * v[p] + A @ ((o.cast(ti.f32) - f) * dx)); gm[b + o] += wt * m0
@ti.kernel
def grid(damp: ti.f32):
    for i, j in gm:
        if gm[i, j] > 0:
            u = gv[i, j] / gm[i, j] * (1 - damp)
            if j * dx > wall[None] and u[1] > -vw[None]: load[None] += ti.cast(gm[i, j] * (u[1] + vw[None]) / dt, ti.f64); u[1] = -vw[None]
            if j * dx < Y0 and u[1] < 0: u[1] = 0
            if (i * dx < X0 and u[0] < 0) or (i * dx > 1 - X0 and u[0] > 0): u[0] = 0
            gv[i, j] = u
    wall[None] -= vw[None] * dt
@ti.kernel
def g2p():
    for p in x:
        b = (x[p] * inv - .5).cast(int); f = x[p] * inv - b.cast(ti.f32); w = [.5 * (1.5 - f) ** 2, .75 - (f - 1) ** 2, .5 * (f - .5) ** 2]; nv = ti.Vector.zero(ti.f32, 2); nc = ti.Matrix.zero(ti.f32, 2, 2)
        for i, j in ti.static(ti.ndrange(3, 3)):
            o = ti.Vector([i, j]); g = w[i][0] * w[j][1] * gv[b + o]; nv += g; nc += 4 * inv * g.outer_product(o.cast(ti.f32) - f)
        v[p] = nv; C[p] = nc; x[p] += dt * nv; U, s, Q = ti.svd((ti.Matrix.identity(ti.f32, 2) + dt * nc) @ F[p]); e = ti.Vector([ti.log(ti.max(s[0, 0], 1e-4)), ti.log(ti.max(s[1, 1], 1e-4))]); t = .5 * e.sum(); d = e - t; q = d.norm() + 1e-12; g = q - SY / (2 * mu)
        if g > 0: ep[p] += g; d *= 1 - g / q
        F[p] = U @ ti.Matrix([[ti.exp(t + d[0]), 0], [0, ti.exp(t + d[1])]]) @ Q.transpose()
@ti.kernel
def area() -> ti.f64:
    a = ti.cast(0, ti.f64)
    for p in x: a += ti.cast(vol * F[p].determinant(), ti.f64)
    return a
start(); wall[None] = top0; vw[None] = V; t0 = time.time(); hold = 0; k = 0; A0 = n * vol; rec = []; P0 = x.to_numpy()
while k < 400000:
    load[None] = 0
    for _ in range(50): p2g(); grid(0.0 if hold == 0 else 0.002); g2p()
    k += 50; p = load[None] / 50 / W; h = wall[None] - Y0; a = area(); rec.append((k, h, p, a / A0, 1 - a / (W * h)))
    if hold == 0 and p >= TARGET and h < .9 * (top0 - Y0): hold = k; vw[None] = 0.0; print('reached', flush=True)
    if k % 5000 == 0 or (hold and k - hold >= 3000): print(f'nu {NU} step {k} height {h:.3f} pressure {p:.3f} GPa  solid volume {a / A0:.4f}  porosity {100 * (1 - a / (W * h)):.2f} %  {time.time() - t0:.0f} s', flush=True)
    if hold and k - hold >= 3000: break
np.savez_compressed(OUT, x0=P0, x=x.to_numpy(), id=ID, ep=ep.to_numpy(), J=np.linalg.det(F.to_numpy()), rec=np.array(rec), X0=X0, Y0=Y0, W=W, dx=dx, wall=wall[None], top0=top0, r=r, c=c)
