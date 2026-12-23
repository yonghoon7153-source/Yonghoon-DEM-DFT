"""How random is the old pure-SE packing?  Neighbour distances and the share of grains near ideal BCC sites, against a random sequential packing."""
import sys, math, numpy as np
sys.path.insert(0, "scripts")  # run from the top of the repository
import suyoung_3d_stage4_dev as s3d
from scipy.spatial import cKDTree

def rsa(lx, ly, lz, phi, seed, d=1.0):
    rng = np.random.default_rng(seed); n = int(round(phi * lx * ly * lz / (math.pi / 6 * d**3)))
    cell = d; g = {}; P = []
    nx, ny = max(1, int(lx // cell)), max(1, int(ly // cell)); sx, sy = lx / nx, ly / ny
    tries = 0
    while len(P) < n and tries < 4_000_000:
        tries += 1
        q = np.array([rng.uniform(0, lx), rng.uniform(0, ly), rng.uniform(d / 2, lz - d / 2)])
        i, j, k = int(q[0] / sx) % nx, int(q[1] / sy) % ny, int(q[2] / cell); ok = True
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for c in (-1, 0, 1):
                    for m in g.get(((i + a) % nx, (j + b) % ny, k + c), ()):
                        e = P[m] - q; e[0] -= lx * round(e[0] / lx); e[1] -= ly * round(e[1] / ly)
                        if e @ e < d * d: ok = False; break
                    if not ok: break
                if not ok: break
            if not ok: break
        if ok: g.setdefault((i, j, k), []).append(len(P)); P.append(q)
    return np.array(P), tries

def look(c, lx, ly, name):
    # periodic copies in x, y
    im = np.vstack([c + np.array([a * lx, b * ly, 0]) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    t = cKDTree(im); d, _ = t.query(c, k=2); nn = d[:, 1]
    # g(r) in the middle of the bed
    z = c[:, 2]; mid = c[(z > z.min() + 2.5) & (z < z.max() - 2.5)]
    L = t.query_ball_point(mid, 2.4); r = np.concatenate([np.linalg.norm(im[i] - p, axis=1) for i, p in zip(L, mid)]); r = r[r > 1e-6]
    rho = len(c) / (lx * ly * (z.max() - z.min() + 1.0)); H, e = np.histogram(r, bins=np.arange(1.0, 2.41, 0.1))
    gr = H / (len(mid) * rho * 4 * math.pi / 3 * (e[1:]**3 - e[:-1]**3)) if len(mid) else H * np.nan
    # order parameter Q6 over the whole bed (1 crystal ~0.5, random ~ 0)
    from scipy.special import sph_harm_y as Y
    q = np.zeros(13, complex); nb = 0
    for i, p in zip(t.query_ball_point(mid, 1.45), mid):
        v = im[i] - p; s = np.linalg.norm(v, axis=1); v = v[s > 1e-6]; s = s[s > 1e-6]
        if not len(s): continue
        th, ph = np.arccos(v[:, 2] / s), np.arctan2(v[:, 1], v[:, 0])
        q += np.array([Y(6, m, th, ph).sum() for m in range(-6, 7)]); nb += len(s)
    Q6 = math.sqrt(4 * math.pi / 13 * np.sum(np.abs(q / max(nb, 1))**2))
    print(f"{name}: n {len(c)}  solid fraction {len(c)*math.pi/6/(lx*ly*(z.max()-z.min()+1)):.3f}  nearest neighbour {nn.min():.3f} / {np.median(nn):.3f} / {nn.max():.3f} um  global Q6 {Q6:.3f} (random for {nb} bonds {1/math.sqrt(max(nb,1)):.3f})")
    print("   g(r) 1.0-2.4 step 0.1:", " ".join(f"{x:.2f}" for x in gr))

for lx, ly, lz, phi in ((25, 25, 15, 0.45), (12, 12, 20, 0.45), (10, 10, 25, 0.35), (4, 4, 11, 0.35)):
    p = s3d.generate_loose_3d_sphere_packing(lx, ly, lz, target_phi=phi, seed=101)
    look(p["centers_um"], lx, ly, f"old generator {lx}x{ly}x{lz} asked {phi} got {p['phi0']:.3f}")
c, n = rsa(10, 10, 25, 0.33, 101); look(c, 10, 10, f"random sequential 10x10x25 asked 0.33 ({n} tries)")
