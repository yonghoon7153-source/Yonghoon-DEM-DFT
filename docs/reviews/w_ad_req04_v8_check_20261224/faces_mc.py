"""Independent check of the face and share tool: count points on the plane between two spheres (no polygon clipping, no exact formula)."""
import sys, math, random
import numpy as np
sys.path.insert(0, sys.argv[1] + "/scripts")
import req04_v8_faces as F
rng = np.random.default_rng(424242)
N, L = 70, 4.0
R = rng.uniform(0.40, 0.65, N)
H = float((4 / 3 * math.pi * R ** 3).sum() / (0.93 * L * L))
x = np.c_[rng.uniform(0, L, N), rng.uniform(0, L, N), rng.uniform(0.3, H - 0.3, N)]
for _ in range(4000):                                       # push overlapping spheres apart a little: a dense bed with overlaps
    d = x[:, None] - x[None]
    d[..., :2] -= L * np.round(d[..., :2] / L)
    r = np.linalg.norm(d, axis=2) + np.eye(N)
    o = np.clip(R[:, None] + R[None] - r, 0, None) * (1 - np.eye(N))
    x += 0.1 * (d / r[..., None] * o[..., None]).sum(1)
    x[:, 2] += 0.2 * np.clip(R - x[:, 2], 0, None) - 0.2 * np.clip(x[:, 2] + R - H, 0, None)
    x[:, :2] %= L
sp = {i + 1: (float(x[i, 0]), float(x[i, 1]), float(x[i, 2]), float(R[i])) for i in range(N)}
cells = F.tessellate(sp, L, H)
img = np.array([[a * L, b * L, 0.0] for a in (-1, 0, 1) for b in (-1, 0, 1)])
C = (x[None] + img[:, None]).reshape(-1, 3); RR = np.tile(R, 9)
def on_plane(i, j, half, n=240):
    """Points of the plane between i and the nearest image of j that no other sphere claims, inside the plates.  Returns the cell size, the mask and the distance from the line of centres."""
    v = x[j] - x[i]; v[:2] -= L * np.round(v[:2] / L)
    d = np.linalg.norm(v); e = v / d
    h = (d * d + R[i] ** 2 - R[j] ** 2) / (2 * d)
    a = np.cross(e, [1, 0, 0] if abs(e[0]) < 0.9 else [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(e, a)
    t = (np.arange(n) + 0.5) / n * 2 * half - half
    U, V = np.meshgrid(t, t); U, V = U.ravel(), V.ravel()
    P = x[i] + h * e + U[:, None] * a + V[:, None] * b
    mine = ((P - x[i]) ** 2).sum(1) - R[i] ** 2
    near = C[((C - (x[i] + h * e)) ** 2).sum(1) < (half * 1.5 + 2.2) ** 2]; rn = RR[((C - (x[i] + h * e)) ** 2).sum(1) < (half * 1.5 + 2.2) ** 2]
    ok = (P[:, 2] >= 0) & (P[:, 2] <= H)
    for c, q in zip(near, rn):
        ok &= ((P - c) ** 2).sum(1) - q * q >= mine - 1e-9
    return (2 * half / n) ** 2, ok, np.hypot(U, V)
faces = {(f.i, f.j): f for f in cells.faces}
rnd = random.Random(7); picked = rnd.sample(sorted(faces), min(150, len(faces)))
dA, dS, worst = [], [], (0, None)
for key in picked:
    f = faces[key]; i, j = key[0] - 1, key[1] - 1
    half = 1.05 * max(math.hypot(*q) for q in f.poly)
    cell, ok, r = on_plane(i, j, half)
    a = rnd.uniform(0.25, 1.0) * min(R[i], R[j])            # contact radii from small to as large as the sphere: circles that stick out of the face included
    A, inside = cell * ok.sum(), cell * (ok & (r <= a)).sum()
    share, mine = F.circle_inside(f.poly, a) / f.area, inside / A if A else 0
    dA.append((A - f.area)); dS.append(mine - share)
    if f.area > 0.02 and abs(mine - share) > worst[0]: worst = (abs(mine - share), key, f.area, share, mine)
big = [k for k, key in enumerate(picked) if faces[key].area > 0.05]
print(f"spheres {N}, height {H:.2f}, faces {len(faces)}, checked {len(picked)}")
print(f"area: sum by points / by tool = {sum(faces[k].area + d for k, d in zip(picked, dA)) / sum(faces[k].area for k in picked):.5f}; largest difference {max(map(abs, dA)):.4f} um2")
print(f"share: mean difference {np.mean([dS[k] for k in big]):+.5f}, largest {max(abs(dS[k]) for k in big):.4f} (faces above 0.05 um2: {len(big)}); worst {worst}")
missing = 0; tried = 0
for i in range(N):
    for j in range(i + 1, N):
        if (i + 1, j + 1) in faces: continue
        v = x[j] - x[i]; v[:2] -= L * np.round(v[:2] / L)
        if np.linalg.norm(v) < 1.9 and tried < 250:
            tried += 1; cell, ok, _ = on_plane(i, j, 1.2, 90); missing += cell * ok.sum() > 0.003
print(f"pairs without a face looked at: {tried}, with area after all: {missing}")
print(f"volume of the cells / box: {sum(cells.volume.values()) / (L * L * H):.12f}")
