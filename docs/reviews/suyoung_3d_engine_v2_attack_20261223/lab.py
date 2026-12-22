"""Shared by the attack scripts: path to the engine under attack, bodies of any shape, small output files.  The engine is imported, never changed."""
import hashlib
import json
import math
import os
from pathlib import Path
import sys

os.environ.setdefault("TI_SKIP_VERSION_CHECK", "ON")
HERE = Path(__file__).resolve().parent


def _scripts():
    for p in ([Path(os.environ["WT"])] if "WT" in os.environ else []) + list(HERE.parents):
        if (p / "scripts" / "suyoung_3d_engine_v2.py").is_file():
            return p / "scripts"
    raise SystemExit("engine not found: set WT to the repository")


SCRIPTS = _scripts()
sys.path.insert(0, str(SCRIPTS))
import numpy as np  # noqa: E402
import suyoung_3d_engine_v2 as eng  # noqa: E402

ENGINE_SHA256 = hashlib.sha256((SCRIPTS / "suyoung_3d_engine_v2.py").read_bytes()).hexdigest()
OUT = Path(os.environ.get("ATTACK_OUT", HERE / "out"))
OUT.mkdir(parents=True, exist_ok=True)


def write(name, doc):
    doc = dict(label="DEVELOPMENT_DATA_ONLY / ATTACK ON SUYOUNG3D_ENGINE_V2", physics_result=False, engine_sha256=ENGINE_SHA256, **doc)
    (OUT / f"{name}.json").write_text(json.dumps(doc, indent=1, default=lambda a: a.tolist() if hasattr(a, "tolist") else float(a)) + "\n")


def solid(inside, lo, hi, cells, off=(0.5, 0.5, 0.5)):
    """Points (um) of a body, two per cell and axis: all lattice points of the box lo..hi for which inside(p) is true."""
    h = 0.5 / cells
    ax = [np.arange(math.floor(lo[a] / h), math.ceil(hi[a] / h)) * h + off[a] * h for a in range(3)]
    p = np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3)
    return p[inside(p)]


def cap_points(centre, r_um, depth, half, side, cells):
    """Part of a sphere (radius r_um): side = +1 its top cap (apex up), -1 its bottom cap; depth of the cap, cylinder of radius half around the axis."""
    c = np.asarray(centre, float)
    n = int(math.ceil(r_um * 2 * cells)) + 1
    o = (np.arange(-n, n) + 0.5) * 0.5 / cells
    g = o[np.abs(o) <= half]
    z = o[(side * o > r_um - depth)]
    q = np.stack(np.meshgrid(g, g, z, indexing="ij"), -1).reshape(-1, 3)
    q = q[((q ** 2).sum(1) <= r_um ** 2) & (q[:, 0] ** 2 + q[:, 1] ** 2 <= half ** 2)]
    return c + q


def cap_surface(centre, r_um, depth, half, side, cells, spacing=0.7):
    """Surface points and areas of the same cap: round face, flat back, cylinder wall."""
    c, s = np.asarray(centre, float), spacing / cells
    n = int(math.ceil(4 * math.pi * r_um ** 2 / s ** 2))
    d = eng.sphere_surface(n)
    keep = (side * d[:, 2] * r_um > r_um - depth) & (np.hypot(d[:, 0], d[:, 1]) * r_um <= half)
    face, a_face = c + r_um * d[keep], np.full(int(keep.sum()), 4 * math.pi * r_um ** 2 / n)
    zb = side * (r_um - depth)
    m = max(1, int(math.ceil(2 * half / s)))
    g = (np.arange(m) + 0.5) * 2 * half / m - half
    q = np.stack(np.meshgrid(g, g, indexing="ij"), -1).reshape(-1, 2)
    q = q[np.hypot(q[:, 0], q[:, 1]) <= half]
    back = c + np.column_stack([q, np.full(len(q), zb)])
    top = side * math.sqrt(r_um ** 2 - half ** 2)
    k, l = int(math.ceil(2 * math.pi * half / s)), max(1, int(math.ceil(abs(top - zb) / s)))
    t, z = np.meshgrid((np.arange(k) + 0.5) * 2 * math.pi / k, zb + (np.arange(l) + 0.5) * (top - zb) / l, indexing="ij")
    wall = c + np.column_stack([half * np.cos(t.ravel()), half * np.sin(t.ravel()), z.ravel()])
    return np.vstack([face, back, wall]), np.concatenate([a_face, np.full(len(back), (2 * half / m) ** 2), np.full(len(wall), 2 * math.pi * half * abs(top - zb) / (k * l))])


def sphere_body(c, r, cells, material, velocity=(0, 0, 0), surface_spacing=0.7):
    n = int(math.ceil(r * 2 * cells))
    o = (np.arange(-n, n) + 0.5) * 0.5 / cells
    q = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
    q = q[(q ** 2).sum(1) <= r * r]
    m, a = eng._surface_of_sphere(np.asarray(c, float), r, surface_spacing / cells)
    return dict(x=np.asarray(c, float) + q, mx=m, ma=a, vol=4 / 3 * math.pi * r ** 3, curv=1.0 / r, material=material, v=velocity)


def bed_from_clouds(bodies, *, materials, friction, box_um, cells_per_um, lid_um, floor_cells=4):
    """Bed (engine's own class) from dicts x (points, um above the floor), mx, ma, curv (1/um), material, v (engine units), vol (um3, optional: 1/8 cell a point)."""
    lx, ly, lz = box_um
    nx, ny = int(round(lx * cells_per_um)), int(round(ly * cells_per_um))
    dx = 1.0 / nx
    up = np.array([0.0, 0.0, floor_cells * dx])
    x = np.vstack([b["x"] for b in bodies]) / lx + up
    mx = np.vstack([b["mx"] for b in bodies]) / lx + up
    for a in (x, mx):
        a[:, 0] %= 1.0
        a[:, 1] %= ny * dx
    n = [len(b["x"]) for b in bodies]
    z_lid0 = floor_cells * dx + lid_um / lx
    nz = max(int(math.ceil(lz * cells_per_um)) + floor_cells, int(math.ceil(z_lid0 / dx)) + 3) + 5
    return eng.Bed(lx, ly, nx, ny, nz, floor_cells, z_lid0, tuple(materials), np.asarray(friction, float).reshape(len(materials), -1), x,
                   np.repeat([b["v"] for b in bodies], n, axis=0).astype(np.float32), np.zeros((sum(n), 3, 3), np.float32), np.repeat(np.arange(len(bodies)), n).astype(np.int32),
                   np.array([b["material"] for b in bodies], np.int32), np.array([(b["vol"] / lx ** 3 / len(b["x"])) if "vol" in b else dx ** 3 / 8 for b in bodies]),
                   np.zeros((len(bodies), 3)), np.array([b["curv"] * lx for b in bodies]), mx, np.repeat(np.arange(len(bodies)), [len(b["mx"]) for b in bodies]).astype(np.int32),
                   np.concatenate([b["ma"] for b in bodies]) / lx ** 2, info=dict(kind="clouds"))


class Guide:
    """Rigid motion of bodies set right between frames (NumPy): chosen mean velocity, no spin.  Returns the momentum put in per body."""

    def __init__(self, sim):
        self.sim, self.b = sim, sim.bed.body
        self.n = np.bincount(self.b).astype(float)
        self.m = np.array([sim.bed.materials[m].rho for m in sim.bed.body_material]) * sim.bed.body_pvol * self.n

    def means(self):
        v = self.sim.v.to_numpy().astype(float)
        return np.column_stack([np.bincount(self.b, v[:, a]) for a in range(3)]) / self.n[:, None], v

    def centres(self):
        """Mass centres (box units, unwrapped around the first point of each body)."""
        x = self.sim.x.to_numpy().astype(float)
        first = np.unique(self.b, return_index=True)[1]
        d = x - x[first][self.b]
        for a, side in ((0, 1.0), (1, self.sim.ly)):
            d[:, a] -= np.round(d[:, a] / side) * side
        return x[first] + np.column_stack([np.bincount(self.b, d[:, a]) for a in range(3)]) / self.n[:, None], d + x[first][self.b]

    def set(self, want, spin=True):
        mean, v = self.means()
        c, x = self.centres()
        r = x - c[self.b]
        new = v - mean[self.b] + want[self.b]
        if spin:
            L = np.cross(r, v - mean[self.b])
            inertia = np.bincount(self.b, (r ** 2).sum(1)) * 2.0 / 3.0
            w = np.column_stack([np.bincount(self.b, L[:, a]) for a in range(3)]) / inertia[:, None]
            new -= np.cross(w[self.b], r)
            C, W = self.sim.C.to_numpy(), w[self.b]
            z = np.zeros(len(W))
            C -= np.stack([np.stack([z, -W[:, 2], W[:, 1]], 1), np.stack([W[:, 2], z, -W[:, 0]], 1), np.stack([-W[:, 1], W[:, 0], z], 1)], 1).astype(np.float32)
            self.sim.C.from_numpy(C)
        self.sim.v.from_numpy(new.astype(np.float32))
        return (want - mean) * self.m[:, None]
