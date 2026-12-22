#!/usr/bin/env python3
"""Attack 7: do the lists (35 % room) and the colours (4 + 12 at 8 cells, 4 + 9 at 12 and 14) last until the planned beds are pressed?  No Taichi, no MPM run.

The registered packing (old program's own function, seed given) is brought to the final lid height HEIGHT um: the centres are squeezed evenly, then all overlaps are
relaxed (AM hard, SE soft, periodic sides, walls).  SE grains that still overlap share the space (power diagram) and are blown up until each has its own volume
again, AM spheres stay spheres: this is what a pressed bed of rigid AM and volume-keeping SE looks like, without any claim about the exact places.
On a lattice of two points per cell and axis (the engine's point density) the script then does what the engine does in _find_nodes and recolour:
  nodes in the lists: two or more bodies with more than 1e-4 of the lightest point's mass (or one body at a wall layer);  bodies and pairs of these nodes;
  room = nx ny (lid cells at the START + 3) x 0.35, x 2.5 bodies, x 2 pairs   (engine: Engine.__init__, NodeSystem(...));
  near = any points in cells whose numbers differ by at most 4 in every axis; colours = the engine's own function paint() (its source text is run here).
"""
import argparse
import ast
import json
import math
import os
from pathlib import Path
import sys
import time

import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
WT = next(p for p in ([Path(os.environ["WT"])] if "WT" in os.environ else []) + list(HERE.parents) if (p / "scripts/suyoung_3d_engine_v2.py").is_file())
sys.path.insert(0, str(WT / "scripts"))
import suyoung_3d_am_benchmark as old  # noqa: E402


def engine_paint():
    src = (WT / "scripts/suyoung_3d_engine_v2.py").read_text()
    names = dict(np=np, EngineStop=type("EngineStop", (RuntimeError,), {}))
    for f in ast.parse(src).body:
        if isinstance(f, ast.FunctionDef) and f.name == "paint":
            exec(compile(ast.Module([f], []), "paint", "exec"), names)
    return names["paint"], names["EngineStop"]


def relax(c, r, n_am, L, H, steps=1500):
    c = c.copy()
    mob = np.where(np.arange(len(r)) < n_am, 0.02, 1.0)
    for it in range(steps):
        t = cKDTree(np.column_stack([c[:, 0] % L, c[:, 1] % L, np.clip(c[:, 2], 0, H - 1e-9)]), boxsize=[L, L, 0])
        q = t.data
        big = t.query_pairs(1.0, output_type="ndarray")
        near = [big[(big >= n_am).all(1)]]
        for a in range(n_am):                                                         # AM with everything
            o = np.array(t.query_ball_point(q[a], 6.0), int)
            o = o[(o >= n_am) | (o > a)]
            near.append(np.column_stack([np.full(len(o), a), o]))
        p = np.vstack(near)
        d = c[p[:, 1]] - c[p[:, 0]]
        d[:, :2] -= np.round(d[:, :2] / L) * L
        s = np.linalg.norm(d, axis=1)
        o = r[p].sum(1) - s
        k = o > 0
        p, d, s, o = p[k], d[k] / np.maximum(s[k], 1e-9)[:, None], s[k], o[k]
        w = mob[p]
        share = w / w.sum(1, keepdims=True)
        am = (p < n_am).any(1)
        step = np.where(am, 0.5, 0.2) * o
        move = np.zeros_like(c)
        for a in range(3):
            move[:, a] += np.bincount(p[:, 1], step * share[:, 1] * d[:, a], len(c)) - np.bincount(p[:, 0], step * share[:, 0] * d[:, a], len(c))
        c += move
        low, high = r - c[:, 2], c[:, 2] + r - H
        c[:, 2] += np.where(np.arange(len(r)) < n_am, 1.0, 0.4) * (np.maximum(low, 0) - np.maximum(high, 0))
        c[:, :2] %= L
    aa = (p < n_am).all(1)
    return c, dict(worst_am_am_overlap_um=float(o[aa].max(initial=0)), mean_se_se_overlap_um=float(o[(p >= n_am).all(1)].mean()), worst_am_se_overlap_um=float(o[am[k] if len(am) != len(o) else am].max(initial=0)))


def lattice(L, H, per_um):
    n, m = int(round(L * per_um)), int(math.floor(H * per_um))
    x = (np.arange(n) + 0.5) / per_um
    z = (np.arange(m) + 0.5) / per_um
    return n, m, x, z


def label(c, rho, n_am, L, H, per_um):
    """Body number of every lattice point (-1: pore)."""
    n, m, x, z = lattice(L, H, per_um)
    t = cKDTree(np.column_stack([c[n_am:, :2] % L, np.clip(c[n_am:, 2], 0, H * 1.5)]), boxsize=[L, L, 0])
    out = np.full((n, n, m), -1, np.int32)
    gx, gy = np.meshgrid(x, x, indexing="ij")
    for k in range(m):
        q = np.column_stack([gx.ravel(), gy.ravel(), np.full(n * n, z[k])])
        far, i = t.query(q, k=8)
        rr = rho[n_am + np.minimum(i, len(rho) - n_am - 1)]
        power = np.where(far < rr, far ** 2 - rr ** 2, 1e9)
        b = power.argmin(1)
        lab = np.where(power[np.arange(len(q)), b] < 1e8, n_am + i[np.arange(len(q)), b], -1)
        for a in range(n_am):
            d = q - c[a]
            d[:, :2] -= np.round(d[:, :2] / L) * L
            lab[(d ** 2).sum(1) < rho[a] ** 2] = a
        out[:, :, k] = lab.reshape(n, n)
    return out


def counts(lab, cells, H, n_am, n_bodies, lid0_cells, rho_am, floor=4):
    """Lists of _find_nodes for lattice labels with two points per cell; walls: 'local_gap' (floor layers <= floor, lid layers above lid - 0.5) or 'mirror' (three layers each)."""
    n = lab.shape[0] // 2
    lid = floor + H * cells
    nz = int(math.ceil(lid)) + 3
    w1 = np.array([0.5 * (1.5 - abs(q)) ** 2 if abs(q) > 0.5 else 0.75 - q * q for q in (-1.25, -0.75, -0.25, 0.25, 0.75, 1.25)])
    W = (w1[:, None, None] * w1[None, :, None] * w1[None, None, :]).ravel()
    pad = np.full((lab.shape[0], lab.shape[1], 2 * (nz + 4)), -1, np.int32)
    pad[:, :, 2 * floor:2 * floor + lab.shape[2]] = lab
    ix = (2 * np.arange(n)[:, None] + np.arange(-3, 3)[None]) % (2 * n)
    res = {}
    tot = {w: np.zeros(3) for w in ("local_gap", "mirror")}
    hist = np.zeros(12)
    layer0 = math.floor(lid - 1.5) + 1
    for k in range(1, nz):
        kz = 2 * k + np.arange(-3, 3)
        sl = pad[:, :, kz]
        win = sl[ix][:, :, ix]                                                         # (n, 6, n, 6, 6)
        win = win.transpose(0, 2, 1, 3, 4).reshape(n * n, 216)
        if (win < 0).all():
            continue
        o = np.argsort(win, axis=1, kind="stable")
        s = np.take_along_axis(win, o, 1)
        ww = W[o] * np.where((s >= 0) & (s < n_am), rho_am, 1.0) * (s >= 0)
        new = np.ones_like(s, bool)
        new[:, 1:] = s[:, 1:] != s[:, :-1]
        start = np.flatnonzero(new.ravel())
        m = np.add.reduceat(ww.ravel(), start)
        row = start // 216
        body = s.ravel()[start]
        ok = body >= 0
        nb = np.bincount(row[ok & (m > 1e-6)], minlength=n * n)
        nc = np.bincount(row[ok & (m > 1e-4)], minlength=n * n)
        hist += np.bincount(np.minimum(nb[nc >= 2], 11), minlength=12)
        for wall in tot:
            at_wall = (k <= floor or k + 0.5 > lid) if wall == "local_gap" else (floor - 1 <= k <= floor + 1 or layer0 <= k <= layer0 + 2)
            use = (nc >= 2) | (at_wall & (nb >= 1))
            tot[wall] += [use.sum(), nb[use].sum(), (nb[use] * (nb[use] - 1) // 2).sum()]
    room = int(math.ceil(n * n * (math.ceil(floor + lid0_cells) + 3) * 0.35))
    cap = np.array([room, int(room * 2.5), int(room * 2)])
    res["room_nodes_bodies_pairs"] = cap.tolist()
    for wall, t in tot.items():
        res[wall] = dict(nodes_bodies_pairs=t.astype(int).tolist(), use_of_room=[round(float(q), 3) for q in t / cap], list_fraction_needed=round(float(0.35 * (t / cap).max()), 3))
    res["contact_nodes_by_number_of_bodies"] = {str(i): int(q) for i, q in enumerate(hist) if q}
    return res


def colours(lab, per_um, cells, n_am, n_bodies, L):
    paint, Stop = engine_paint()
    n = int(round(L * cells))
    pts = np.argwhere(lab >= 0)
    b = lab[lab >= 0]
    cell = np.floor((pts + 0.5) / per_um * cells).astype(np.int64)
    nz = int(cell[:, 2].max()) + 1
    key = np.unique(((cell[:, 0] * n + cell[:, 1]) * nz + cell[:, 2]) * n_bodies + b)
    c, b = key // n_bodies, key % n_bodies
    grid = [np.zeros((n, n, nz), np.int32) - 1 for _ in range(8)]                      # up to 8 bodies per cell
    first = np.flatnonzero(np.r_[True, c[1:] != c[:-1]])
    slot = np.arange(len(c)) - np.repeat(first, np.diff(np.r_[first, len(c)]))
    for s in range(8):
        g = grid[s].reshape(-1)
        g[c[slot == s]] = b[slot == s]
    near = np.zeros((n_bodies, n_bodies), bool)
    i, j, k = c // nz // n, c // nz % n, c % nz
    for body in range(n_bodies):
        on = b == body
        x, y, z = i[on], j[on], k[on]
        # a cell box around the body, moved into the middle
        x0, y0 = x[0], y[0]
        x, y = (x - x0 + n // 2) % n, (y - y0 + n // 2) % n
        lo = [x.min() - 4, y.min() - 4, max(0, z.min() - 4)]
        hi = [x.max() + 5, y.max() + 5, min(nz, z.max() + 5)]
        mask = np.zeros([h - l for l, h in zip(lo, hi)], bool)
        mask[x - lo[0], y - lo[1], z - lo[2]] = True
        for ax in range(3):                                                            # grow by 4 cells along each axis: a box, as in the engine
            m2 = mask.copy()
            for d in range(1, 5):
                m2 |= np.roll(mask, d, ax) & (np.arange(mask.shape[ax]).reshape([-1 if a == ax else 1 for a in range(3)]) >= d)
                m2 |= np.roll(mask, -d, ax) & (np.arange(mask.shape[ax]).reshape([-1 if a == ax else 1 for a in range(3)]) < mask.shape[ax] - d)
            mask = m2
        xx, yy = (np.arange(lo[0], hi[0]) + x0 - n // 2) % n, (np.arange(lo[1], hi[1]) + y0 - n // 2) % n
        for g in grid:
            v = g[np.ix_(xx, yy, np.arange(lo[2], hi[2]))][mask]
            v = v[v >= 0]
            if not len(v):
                break
            near[body, np.unique(v)] = True
    near |= near.T
    np.fill_diagonal(near, False)
    out = dict(bodies_in_one_cell_max=int(slot.max()) + 1)
    for name, ids in (("AM", np.arange(n_am)), ("SE", np.arange(n_am, n_bodies))):
        if not len(ids):
            continue
        for k in range(1, 40):
            try:
                paint(near[np.ix_(ids, ids)], k)
                break
            except Stop:
                continue
        out[name] = dict(colours_needed=k, neighbours_mean=round(float(near[np.ix_(ids, ids)].sum(1).mean()), 1), neighbours_max=int(near[np.ix_(ids, ids)].sum(1).max()))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--height", type=float, default=9.2)
    ap.add_argument("--cells", type=int, nargs="*", default=[8])
    ap.add_argument("--colours-at", type=int, nargs="+", default=[8, 12, 14])
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    t0 = time.time()
    L, lz = 20.0, 18.0
    pack = old.generate_composite_3d_packing(seed=a.seed, dens_gen="lab20261014")
    n_am = pack["n_am"]
    c = np.vstack([pack["am_centers_um"], pack["se_centers_um"]])
    r = np.concatenate([pack["am_radii_um"], pack["se_radii_um"]])
    st = c.copy()
    st[:, 2] = r + (c[:, 2] - r) * (a.height - 2 * r) / (lz - 2 * r)
    c, how = relax(st, r, n_am, L, a.height)
    solid = float((4 / 3 * math.pi * r ** 3).sum())
    rho, want = r.copy(), 4 / 3 * math.pi * r ** 3
    for _ in range(8):                                                                   # SE keeps its volume
        v = np.bincount(label(c, rho, n_am, L, a.height, 8).ravel() + 1, minlength=len(r) + 1)[1:] / 8.0 ** 3
        rho[n_am:] *= np.clip(want[n_am:] / np.maximum(v[n_am:], 1e-3), 0.7, 1.6) ** (1 / 3)
    res = dict(label="DEVELOPMENT_DATA_ONLY / ATTACK ON SUYOUNG3D_ENGINE_V2", physics_result=False, inputs=vars(a), porosity=1 - solid / (L * L * a.height), relaxed=how, se_volume_kept=round(float(v[n_am:].sum() / want[n_am:].sum()), 4))
    print(json.dumps(res), round(time.time() - t0, 1), flush=True)
    for cells in a.cells:
        lab = label(c, rho, n_am, L, a.height, 2 * cells)
        res[f"lists_{cells}_cells"] = counts(lab, cells, a.height, n_am, len(r), 18.0 * cells, 4.85 / 1.64)
        print(cells, json.dumps(res[f"lists_{cells}_cells"]), round(time.time() - t0, 1), flush=True)
    lab = label(c, rho, n_am, L, a.height, 16)
    for cells in a.colours_at:
        res[f"colours_{cells}_cells"] = colours(lab, 16, cells, n_am, len(r), L)
        print(cells, json.dumps(res[f"colours_{cells}_cells"]), round(time.time() - t0, 1), flush=True)
    Path(a.out).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()
