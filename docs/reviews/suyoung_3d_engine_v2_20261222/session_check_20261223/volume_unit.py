"""My own check of the volume loss: the locked program's yield update (its lines 4342-4371) alone, copied word for word, on points that keep yielding.
Every step: F <- (I + dtC) F with a small traceless strain increment (float32), svd, log, radial return, F = U exp(eps) V^T.
Exact volume change = product of det(I + dtC) in float64 of the very float32 increments."""
import os, sys
os.environ["TI_SKIP_VERSION_CHECK"] = "ON"
import numpy as np, taichi as ti
ti.init(arch=ti.cpu, default_fp=ti.f32, log_level=ti.ERROR, cpu_max_num_threads=1)
N, STEPS = 4000, int(sys.argv[1])
F = ti.Matrix.field(3, 3, ti.f32, N); G = ti.Matrix.field(3, 3, ti.f32, N); hit = ti.field(ti.i32, N)
E, nu, sy = float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4])
mu_p, la = E / 2 / (1 + nu), E * nu / (1 + nu) / (1 - 2 * nu)
K = E / 3 / (1 - 2 * nu)
y_p = sy
@ti.kernel
def step():
    for p in range(N):
        Fp = (ti.Matrix.identity(ti.f32, 3) + G[p]) @ F[p]
        U, sig, V = ti.svd(Fp)
        eps = ti.Vector([
            ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)),
            ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)),
            ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3)),
        ])
        tr = (eps[0] + eps[1] + eps[2]) / 3.0
        dev = eps - ti.Vector([tr, tr, tr])
        dev_norm = ti.sqrt(dev[0] ** 2 + dev[1] ** 2 + dev[2] ** 2 + 1e-16)
        y_strain = y_p / (ti.sqrt(6.0) * mu_p)
        if dev_norm > y_strain:
            hit[p] += 1
            dev = dev * (y_strain / dev_norm)
            eps_new = dev + ti.Vector([tr, tr, tr])
            sig_new = ti.Matrix([
                [ti.exp(eps_new[0]), 0.0, 0.0],
                [0.0, ti.exp(eps_new[1]), 0.0],
                [0.0, 0.0, ti.exp(eps_new[2])],
            ])
            Fp = U @ sig_new @ V.transpose()
            eps = eps_new
        F[p] = Fp
rng = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else 0)
def rot(n):
    q = rng.normal(size=(n, 4)); q /= np.linalg.norm(q, axis=1)[:, None]; w, x, y, z = q.T
    return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], 1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], 1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], 1)], 1)
F.from_numpy(rot(N).astype(np.float32))                        # any elastic state, any rotation
A = rng.normal(size=(N, 3, 3)); A = 0.5 * (A + A.transpose(0, 2, 1)) if "sym" in sys.argv else A
A -= np.trace(A, axis1=1, axis2=2)[:, None, None] / 3 * np.eye(3)
A *= float(os.environ.get("RATE", "1e-5")) / np.linalg.norm(A, axis=(1, 2))[:, None, None]
G.from_numpy(A.astype(np.float32))
g = G.to_numpy().astype(float)
exact = np.log(np.linalg.det(np.eye(3) + g))
burn = int(3 * sy / (6 ** 0.5 * mu_p) / float(os.environ.get("RATE", "1e-5"))) + 200
for _ in range(burn): step()
hit.fill(0)
l0 = np.log(np.linalg.det(F.to_numpy().astype(float)))
for _ in range(STEPS): step()
l1 = np.log(np.linalg.det(F.to_numpy().astype(float)))
h = hit.to_numpy()
d = (l1 - l0 - STEPS * exact)
ok = h > STEPS * 0.5
print(f"E {E} nu {nu} sy {sy} | points {ok.sum()} yielding steps/point {h[ok].mean():.0f} | drift of ln det F per yielding step {np.mean(d[ok]/h[ok]):+.2e} (spread between points {np.std(d[ok]/h[ok]):.1e}) | after 10000: volume {1e4*np.mean(d[ok]/h[ok])*100:+.2f} %, pressure believed {-K*1e4*np.mean(d[ok]/h[ok])*1000:.0f} MPa (K {K:.1f} GPa)")
