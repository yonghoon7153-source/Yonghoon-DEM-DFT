#!/usr/bin/env python3
"""How much of the load would AM carry if the pressed bed were one glued elastic body?  Counted on the grain map that stage 4 keeps of every bed (which grain fills which voxel of 0.125 um).
DEVELOPMENT_DATA_ONLY, physics_result false.  Asked for in docs/reviews/suyoung_3d_stage4_grid_20261224/registration_draft.md 5; it judges nothing.

    python3 scripts/suyoung_3d_elastic_share.py MAP.npz ...              one map or several
    python3 scripts/suyoung_3d_elastic_share.py --tar RETURN.tgz [RUN ...]   maps out of the tar file of stage 4, the reading of the run beside them
    ... --coarse                                                         only with voxels twice as wide (a quick look)
    ... --save FILE.json                                                 the numbers

The body: every voxel of a grain is isotropic and elastic (AM 140 GPa, 0.25; SE 22.06 GPa, 0.36: the numbers of the beds), grains that share a face of a voxel are glued there, pores carry
nothing.  Periodic in x and y; floor and lid flat, without friction, and nothing comes off them.  The lid goes down a little; everything is linear, so how far does not matter.
Trilinear elements, one per voxel; conjugate gradients.  First with voxels twice as wide (majority of the eight): its answer is where the fine one starts, and the two shares side by side say
what the voxel does.  A solution is taken only if the force through every layer of voxels is the force on the lid within FORCE.

The share: vertical load of the AM voxels over that of all voxels between 1/4 and 3/4 of the height, as in the beds.  Written down before any map of stage 4 was here (30 December 2026): 0.75 to
0.85: what the beds have above it comes from SE that yields and slides; above 0.90: from the thin bed; what lies outside of both is told as a number."""
import argparse
import io
import json
import math
import os
from pathlib import Path
import sys
import tarfile
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")          # on a busy machine several threads are thirty times slower than one
import numpy as np  # noqa: E402

AM, SE = (140.0, 0.25), (22.06, 0.36)          # GPa, Poisson
BAND = (0.25, 0.75)                            # of the height
RESIDUAL, FORCE = 1e-4, 2e-3                 # at 1e-3 the share of a small bed stood within 0.0001 of its last value
NODES = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]


def lame(e, nu):
    return e * nu / ((1 + nu) * (1 - 2 * nu)), e / (2 * (1 + nu))


def element(h):
    """Stiffness of one voxel for lambda = 1 and for mu = 1 (24 x 24 each; node by node, x y z), and the gradient of the shape functions at its middle, which is also their mean over the voxel."""
    g = 0.5 / math.sqrt(3.0)
    pts = [(0.5 + a * g, 0.5 + b * g, 0.5 + c * g) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]

    def grad(p):
        out = np.empty((8, 3))
        for n, node in enumerate(NODES):
            f = [p[a] if node[a] else 1.0 - p[a] for a in range(3)]
            for a in range(3):
                out[n, a] = (1.0 if node[a] else -1.0) / h[a] * f[(a + 1) % 3] * f[(a + 2) % 3]
        return out
    lam, mu, w = np.zeros((24, 24)), np.zeros((24, 24)), h[0] * h[1] * h[2] / 8.0
    for p in pts:
        d = grad(p)
        div = d.reshape(24)
        lam += w * np.outer(div, div)
        gg = d @ d.T
        for a in range(3):
            for b in range(3):
                mu[a::3, b::3] += w * (np.outer(d[:, b], d[:, a]) + (gg if a == b else 0.0))      # 2 eps:eps = grad u : grad u + grad u : (grad u)^T
    return lam, mu, grad((0.5, 0.5, 0.5))


class Body:
    """lam, mu: GPa per voxel [x, y, height], 0 in pores; h: sides of a voxel (um)."""

    def __init__(self, lam, mu, h, layers=8):
        self.lam, self.mu, self.h, self.layers, self.shape = np.asarray(lam, float), np.asarray(mu, float), tuple(float(q) for q in h), layers, np.shape(lam)
        self.k_lam, self.k_mu, self.middle = element(self.h)
        nx, ny, nz = self.shape
        self.free = np.ones((3, nx, ny, nz + 1), bool)
        self.free[2, :, :, [0, nz]] = False
        d = self._scatter(lambda a, b: np.diag(self.k_lam)[:, None] * self._flat(self.lam, a, b) + np.diag(self.k_mu)[:, None] * self._flat(self.mu, a, b))
        self.diagonal = np.where(self.free, d, 0.0)

    def _flat(self, q, a, b):
        return q[:, :, a:b].reshape(1, -1)

    def _scatter(self, of):
        nx, ny, nz = self.shape
        out = np.zeros((3, nx + 1, ny + 1, nz + 1))
        for a in range(0, nz, self.layers):
            b = min(nz, a + self.layers)
            f = of(a, b).reshape(24, nx, ny, b - a)
            for n, (i, j, k) in enumerate(NODES):
                out[:, i:nx + i, j:ny + j, a + k:b + k] += f[3 * n:3 * n + 3]
        out[:, 0] += out[:, nx]
        out[:, :, 0] += out[:, :, ny]
        return out[:, :nx, :ny]

    def _gather(self, u, a, b):
        nx, ny, _ = self.shape
        e = np.empty((24, nx, ny, b - a))
        for n, (i, j, k) in enumerate(NODES):
            e[3 * n:3 * n + 3] = u[:, i:nx + i, j:ny + j, a + k:b + k]
        return e.reshape(24, -1)

    @staticmethod
    def _wrapped(u):
        return np.pad(u, ((0, 0), (0, 1), (0, 1), (0, 0)), mode="wrap")

    def forces(self, u):
        """Forces that the nodes feel."""
        w = self._wrapped(u)

        def of(a, b):
            e = self._gather(w, a, b)
            return (self.k_lam @ e) * self._flat(self.lam, a, b) + (self.k_mu @ e) * self._flat(self.mu, a, b)
        return self._scatter(of)

    def pressed(self, strain=1.0, start=None, most=6000, residual=RESIDUAL):
        """Displacements (um) when the lid has come down by strain x height; and how the search went.  start: displacements to begin with."""
        nx, ny, nz = self.shape
        u = np.zeros((3, nx, ny, nz + 1)) if start is None else np.array(start, float)
        u[2, :, :, 0], u[2, :, :, nz] = 0.0, -strain * nz * self.h[2]
        even = np.zeros_like(u)
        even[2] = -strain * self.h[2] * np.arange(nz + 1)
        inverse = np.divide(1.0, self.diagonal, out=np.zeros_like(self.diagonal), where=self.diagonal > 0)
        size = lambda r: math.sqrt(float((r * r * inverse).sum()))
        first = size(np.where(self.free, self.forces(even), 0.0))                               # what an even strain leaves over: the measure of the residual, wherever the search starts
        if first < 1e-12 * strain * float(self.mu.max()) * nx * ny * self.h[0] * self.h[1]:
            return even, dict(steps=0, residual=0.0)
        r = -np.where(self.free, self.forces(u), 0.0)
        z = inverse * r
        p, rz, steps = z.copy(), float((r * z).sum()), 0
        while size(r) > residual * first and steps < most:
            q = np.where(self.free, self.forces(p), 0.0)
            a = rz / float((p * q).sum())
            u += a * p
            r -= a * q
            z = inverse * r
            rz, before = float((r * z).sum()), rz
            p = z + (rz / before) * p
            steps += 1
        return u, dict(steps=steps, residual=size(r) / first)

    def push(self, u):
        """-sigma_zz of every voxel (GPa, mean over it; 0 in pores)."""
        nx, ny, nz = self.shape
        w, out = self._wrapped(u), np.empty(self.shape)
        for a in range(0, nz, self.layers):
            b = min(nz, a + self.layers)
            e = self._gather(w, a, b)
            div, zz = self.middle.reshape(24) @ e, self.middle[:, 2] @ e[2::3]
            out[:, :, a:b] = -(self._flat(self.lam, a, b)[0] * div + 2.0 * self._flat(self.mu, a, b)[0] * zz).reshape(nx, ny, b - a)
        return out


def halved(kind):
    """Voxels twice as wide: solid where at least four of the eight are, AM where at least half of the solid ones are.  An odd number of layers: the uppermost stands for two."""
    if kind.shape[2] % 2:
        kind = np.concatenate([kind, kind[:, :, -1:]], 2)
    nx, ny, nz = (q // 2 for q in kind.shape)
    count = lambda q: q.reshape(nx, 2, ny, 2, nz, 2).sum((1, 3, 5))
    solid, am = count(kind > 0), count(kind == 1)
    return np.where(solid >= 4, np.where(2 * am >= solid, 1, 2), 0).astype(np.uint8)


def carried(u, shape):
    """Displacements at the nodes of a finer grid of this many voxels over the same body (linear in between)."""
    for axis, n in ((1, shape[0]), (2, shape[1]), (3, shape[2] + 1)):
        m, turn = u.shape[axis], axis < 3
        at = np.arange(n) * (m if turn else m - 1) / (n if turn else n - 1)
        low = np.minimum(np.floor(at).astype(int), m - (1 if turn else 2))
        f = (at - low).reshape([-1 if a == axis else 1 for a in range(4)])
        u = (1 - f) * np.take(u, low, axis) + f * np.take(u, (low + 1) % m, axis)
    return u


def kinds_of(grain, is_am, height, voxel):
    """0 pore, 1 AM, 2 SE for the layers that the bed fills; the uppermost voxel is cut by the lid and counts if at least half of it lies below."""
    nz = max(1, int(math.floor(height / voxel + 0.5)))
    if not nz <= grain.shape[2] <= nz + 1:
        raise SystemExit(f"MAP_AND_HEIGHT: {grain.shape[2]} layers of {voxel:g} um for {height:g} um")
    is_am = np.asarray(is_am, bool)
    g = grain[:, :, :nz].astype(np.int64)
    if g.max() > len(is_am):
        raise SystemExit(f"MAP_AND_GRAINS: grain {g.max()} of {len(is_am)}")
    return np.where(g == 0, 0, np.where(np.concatenate([[False], is_am])[g], 1, 2)).astype(np.uint8)


def shares(kind, push, height, h):
    """What the voxels say: the AM share of load and of volume in the band, the mean load of SE over the pressure, the pressure, and how far the force through a layer is from the mean."""
    nz = kind.shape[2]
    at = (np.arange(nz) + 0.5) / nz
    band = (at > BAND[0]) & (at < BAND[1])
    am, se = kind == 1, kind == 2
    layer = push.mean((0, 1))
    pressure = layer.mean()
    b_am, b_se = push[:, :, band][am[:, :, band]].sum(), push[:, :, band][se[:, :, band]].sum()
    n_am, n_se = int(am[:, :, band].sum()), int(se[:, :, band].sum())
    over = lambda p, q: float(p / q) if q else None                                     # None: nothing there, or nothing carried (a layer of pores)
    return dict(share=over(b_am, b_am + b_se), am_volume_share=over(n_am, n_am + n_se), solid=over(n_am + n_se, band.sum() * kind.shape[0] * kind.shape[1]), se_load_over_pressure=over(b_se, n_se * pressure),
                am_load_over_pressure=over(b_am, n_am * pressure), stiffness_gpa=float(pressure), layers_apart=float(np.abs(layer / pressure - 1).max()) if pressure else math.inf)


def elastic(kind, sides, height, am=AM, se=SE, start=None, **search):
    """The share in a glued elastic body of these voxels (0 pore, 1 AM, 2 SE); the displacements beside it."""
    nx, ny, nz = kind.shape
    h, (la, ma), (ls, ms) = (sides[0] / nx, sides[1] / ny, height / nz), lame(*am), lame(*se)
    body = Body(np.choose(kind, [0.0, la, ls]), np.choose(kind, [0.0, ma, ms]), h)
    t = time.time()
    u, how = body.pressed(1.0, start=None if start is None else carried(start, kind.shape), **search)
    got = dict(shares(kind, body.push(u), height, h), voxels=[nx, ny, nz], **how, wall_s=round(time.time() - t, 1))
    got["held"] = got["layers_apart"] <= FORCE
    return got, u


def of_map(q, coarse_only=False):
    """Both widths of the voxel for one map of stage 4 (keep_map of scripts/suyoung_3d_stage4_run.py)."""
    sides, height, voxel = [float(v) for v in q["sides_um"]], float(q["height_um"]), float(q["voxel_um"])
    kind = kinds_of(q["grain"], q["is_am"], height, voxel)
    wide, u = elastic(halved(kind), sides, height)
    out = dict(run=str(q["run"]) if "run" in q else None, cells_per_d_se=int(q["cells_per_d_se"]) if "cells_per_d_se" in q else None, voxel_um=voxel, height_um=height, wide=wide)
    if not coarse_only:
        out["fine"] = elastic(kind, sides, height, start=u)[0]
    return out


def meaning(share):
    return ("탄성만으로도 0.9 를 넘는다 → 얇은 침대의 몫이다" if share > 0.90 else "문헌의 탄성 계산과 같은 자리다 → 침대가 더 큰 만큼은 전해질이 항복하고 미끄러진 몫이다" if 0.75 <= share <= 0.85 else
            "미리 적은 두 칸 (0.75–0.85 · 0.90 위) 의 어느 쪽도 아니다 → 값만 적는다")


def words(name, got, bed=None):
    best = got.get("fine", got["wide"])
    if not all(q["held"] for q in (got["wide"], best)):
        return f"{name}: ⛔ 층마다의 힘이 {100 * max(got['wide']['layers_apart'], best['layers_apart']):.2f} % 어긋난다 — 읽지 않는다"
    s = f"{name}: 탄성 {best['share']:.3f}"
    if "fine" in got:
        s += f" (칸을 두 배로 하면 {got['wide']['share']:.3f})"
    if bed is not None:
        s += f" · 침대 {bed:.3f}"
    s += f" · 활물질의 부피 몫 {best['am_volume_share']:.3f} · 전해질의 평균 응력 ÷ 건 압력 {best['se_load_over_pressure']:.2f} · {best['steps']} 걸음 {best['wall_s']:g} s"
    return s


def maps_in(path):
    """{run: (map, the share that the bed had)} from the tar file of stage 4."""
    out, shares_of = {}, {}
    with tarfile.open(path) as tf:
        for m in tf.getmembers():
            if m.isfile() and m.name.startswith("out/readings/") and m.name.endswith(".json"):
                r = json.load(tf.extractfile(m))
                if isinstance(r.get("window"), dict):
                    shares_of[r["run"]] = r["window"].get("share")
        for m in tf.getmembers():
            if m.isfile() and m.name.startswith("out/maps/") and m.name.endswith(".npz"):
                with np.load(io.BytesIO(tf.extractfile(m).read()), allow_pickle=False) as z:
                    q = {k: z[k] for k in z.files}
                out[str(q["run"])] = (q, shares_of.get(str(q["run"])))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", nargs="*", help="maps, or with --tar the names of runs")
    ap.add_argument("--tar")
    ap.add_argument("--coarse", action="store_true")
    ap.add_argument("--save")
    a = ap.parse_args(argv)
    if a.tar:
        found = maps_in(a.tar)
        missing = [r for r in a.what if r not in found]
        if missing or not found:
            raise SystemExit(f"NO_MAP: {', '.join(missing) or 'none in the file'}; there are: {', '.join(sorted(found))}")
        todo = [(r, *found[r]) for r in a.what or sorted(found)]
    elif a.what:
        todo = []
        for f in a.what:
            with np.load(f, allow_pickle=False) as z:
                todo.append((Path(f).stem, {k: z[k] for k in z.files}, None))
    else:
        ap.error("a map or --tar")
    kept = {}
    for name, q, bed in todo:
        got = of_map(q, a.coarse)
        kept[name] = dict(got, bed_share=bed, label="DEVELOPMENT_DATA_ONLY", physics_result=False)
        print(words(name, got, bed), flush=True)
    best = [g.get("fine", g["wide"]) for g in kept.values()]
    if all(q["held"] for q in best):
        said = {meaning(q["share"]) for q in best}
        print("→ " + (said.pop() if len(said) == 1 else "침대마다 다른 칸에 든다 → 값만 적는다"))
    if a.save:
        Path(a.save).write_text(json.dumps(kept, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0 if all(q["held"] for q in best) else 1


if __name__ == "__main__":
    sys.exit(main())
