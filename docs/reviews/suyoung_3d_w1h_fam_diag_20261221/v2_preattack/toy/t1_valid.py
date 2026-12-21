import numpy as np, math, toy2d as T, time
def block(c, H=3.0, Lx=2.0, split=None, seed=0):
    s = T.Toy.__new__(T.Toy); s.c, s.dx, s.Lx = c, 1.0 / c, Lx; dx = s.dx; s.nx = int(round(Lx * c)); s.kf = int(.5 * c); s.zf = s.kf * dx
    h = dx / 2; X, Z = np.meshgrid((np.arange(int(round(Lx / h))) + .5) * h, (np.arange(int(round(H / h))) + .5) * h, indexing="ij")
    s.x = np.c_[X.ravel(), Z.ravel() + s.zf]; N = len(s.x); s.vol = np.full(N, h * h); s.am = np.zeros(N, bool)
    s.fid = np.zeros(N, np.int64); s.k_am = 0; s.nf = 1
    if split is not None: s.fid[Z.ravel() > split] = 1; s.nf = 2
    s.gid = s.fid.copy(); s.A = []; s.m = s.vol.copy(); (ms, ls) = T.lame(T.E_SE, T.NU_SE)
    s.mu, s.la, s.y = np.full(N, ms), np.full(N, ls), np.full(N, 50.0)
    s.cp_se = math.sqrt(ls + 2 * ms); s.dt = 0.2 * dx / 7.54
    s.v, s.C, s.F, s.e3 = np.zeros((N, 2)), np.zeros((N, 2, 2)), np.tile(np.eye(2), (N, 1, 1)), np.zeros(N)
    s.zl = s.zf + H; s.nz = int(math.ceil(s.zl / dx)) + 6; s.alloc(); s.H0 = H; s.solid = H; s.damp = 2 * .05 * math.pi * s.cp_se / (2 * H) * s.dt; s.damp_load = s.damp; s.hist = []; s.nstep = 0; s.vslow = .0025 * s.cp_se
    return s
def run(c, split, phase, eps=0.01, H=3.0):
    s = block(c, H=H, split=split); s.damp *= 6
    s.zl += 0.0
    # stop height: strain eps, then moved to the requested lid phase (fraction of a cell)
    L = (s.zf + H * (1 - eps)) / s.dx; L = math.floor(L) + phase; stop = L * s.dx
    v = .004 * s.cp_se
    while s.zl - v * s.dt * 20 > stop: s.frame(-v, 20, True)
    n = 20; s.frame(-(s.zl - stop) / (n * s.dt), n, True)
    out = []
    for _ in range(300): a, b = s.frame(0.0, 20, True); out.append(a + b)
    lid = s.zl - s.zf; g = s.zl - s.x[:, 1].max(); e = -math.log(lid / H)
    top = s.x[:, 1].max() + s.dx / 4 - s.zf                    # half a point spacing above the top row
    print("c %d %s phase %.2f | p at 100/200/300 frames %.4f %.4f %.4f | M*strain(lid) %.4f · M*strain(top of points) %.4f | top point gap %+.3f dx" % (
        c, "2 fields" if split else "1 field ", phase, out[99], out[199], out[299], 37.07 * e, 37.07 * -math.log(top / H), g / s.dx), flush=True)
if __name__ == "__main__":
    for c in (6,):
        for sp in (None, 1.5):
            for ph in (0.0, .25, .5, .75): run(c, sp, ph)
