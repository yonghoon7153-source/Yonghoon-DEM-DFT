#!/usr/bin/env python3
"""Suyoung 3D MPM compaction engine v2.  DEVELOPMENT_DATA_ONLY, physics_result false.

Design and pass lines: docs/reviews/suyoung_3d_engine_v2_20261222/design.md.  Tests: scripts/test_suyoung_3d_engine_v2.py.
Same material law, transfer and lid program as the locked scripts/suyoung_3d_am_benchmark.py (bed packing, densities and lid
clock are imported from there); new are the contact step, the touch rule, the painting of the bodies, the records, the restart.

Units as in the old program: lengths / box length lx, stress in GPa, density / SE density; so speeds are sqrt(GPa / rho_SE).

One step
  1  points -> grid, one velocity field per colour (quadratic B-spline, log-strain J2 return mapping in the points)
  2  list of the grid nodes where bodies meet or stand at a wall; normals from the mass gradients (from body a to body b)
  3  touch rule: how far the two surfaces are still apart at that node ('none': 0, 'local_gap': from the surface points, less a small lead
     where the gap is a wedge or curved).  Surfaces that overlap count as touching, they are not pushed apart: that would make energy
  4  all pairs and both walls of a node in ONE solve: accumulated projected Gauss-Seidel, stop when no body's speed changes by
     more than tol x (largest speed at the node), at most max_sweeps, nodes that do not get there are counted
       pair   normal impulse >= 0, closing speed <= gap / dt, one of both zero; friction <= mu x normal impulse, against the slip
       floor  v_z >= 0 on the integer planes k <= k_floor
       lid    impulse max(0, c m (v_z without the lid impulse - lid speed)), c = covered share of the node's cell
       with wall_touch_rule 'local_gap' a wall holds the surface points at its plane: closing speed <= gap / dt as for a pair, and the
       lid acts with c = 1 on every node it covers at all
       wall_touch_rule 'mirror' (not in the design, proposed after V3): the wall is the mirror image of the body.  Points near a wall
       are also carried to the grid mirrored at the wall plane, and body and image meet at a node like two bodies, no closing beyond
       twice the gap.  The wall then stands at its true height and does not give way (known_solutions/wall_give_1d.py)
     two bodies without a wall and one body at a wall: one sweep is the closed form
  5  grid -> points; surface points move with the grid velocity of their own body
contact_rule='legacy_pairwise' = the old program's step 4 (walls, pairs one after the other in the order of the colours, walls).

Painting: a colour field may be shared by bodies that cannot reach one common node.  After painting, the largest possible
travel of any point is summed up; beyond travel_limit_cells (0.5) the bodies are painted again.  Two bodies of one material
get different colours when any of their points lie within 4 cells in EVERY axis (cell numbers differ by at most 4, so up to
just under 5 cells): 3 cells of common reach + 0.5 cell of travel each.  Every frame the shared nodes are counted; one is a stop.

The bodies of a node are taken heaviest first: numbers and colours then play no part in the answer, not even where Coulomb
friction has several answers or where a node is left unsolved.

Return mapping: the points keep F - 1 and yielding is added as a small correction of it.  The old program rebuilds F from its
float32 singular vectors at every yielding step; that loses about 5e-7 of the volume each time (test class Volume).

Energy account (all sums since the start, unit GPa x box volume)
  w_lid + w_body = change of (e_kinetic + e_elastic) + d_plastic + d_friction + d_slip + d_stop + d_damping + remainder
  d_friction, d_slip = impulses x speeds after the step: rubbing between bodies; passing a partly covered lid node, closing a gap
  d_stop = kinetic energy that ends where bodies are stopped by each other or by a wall (a node does not rebound); booked only with
  book_stops=True, otherwise 0 and part of the remainder
  remainder = losses in the transfer between points and grid, time stepping of the stress work, rounding.  It should grow; when it
  falls, energy was made.

Places are float64.  In float32 (old program) one step of a point is only about 25 times the smallest change a coordinate can make
at 14 cells and lid Mach 0.0025: slow points move in wrong amounts and points slower than 2 % of the lid do not move at all.

Not run on a GPU here (arch 'cuda' is untested).
"""
import argparse
from dataclasses import dataclass, field, replace
import hashlib
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import taichi as ti

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

import suyoung_3d_am_benchmark as old  # noqa: E402  (locked; bed packing, densities, lid clock, servo rule)
import suyoung_3d_stage4_dev as s3d  # noqa: E402

LABEL = "DEVELOPMENT_DATA_ONLY / SUYOUNG3D_ENGINE_V2"
CONTACT_RULES = ("simultaneous", "legacy_pairwise")
TOUCH_RULES, WALL_RULES = ("none", "local_gap"), ("none", "local_gap", "mirror")
REACH_CELLS = 4                 # painting: see above
EDGE_LEAD, TIP_LEAD = 0.235, 0.35   # touch rule: a node closes 0.235 cell x slope + 0.35 cell^2 x curvature of the gap early, see _gap_slope
NO_CONTACT = 1e30               # allowed closing speed of a pair that is not to be treated
EMPTY = 1e9


class EngineStop(RuntimeError):
    """Technical stop: fixed code first.  Whatever was computed up to here is not a result."""


# ---------------------------------------------------------------------------
# 1. Materials, bodies, beds (NumPy)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Material:
    name: str
    e_gpa: float
    nu: float
    sigma_y_gpa: float          # uniaxial yield (von Mises, no hardening)
    rho: float                  # density / SE density


def material_se():
    return Material("SE", 22.06, 0.36, 0.30, 1.0)


def material_am(dens_gen="lab20261014"):
    return Material("AM", 140.0, 0.25, 10.0, float(old._resolve_benchmark_densities(dens_gen)[2]))


def wave_speeds(mat):
    """(pressure wave, shear wave) in engine units."""
    mu, lam = s3d.lame_3d(mat.e_gpa, mat.nu)
    return math.sqrt((lam + 2.0 * mu) / mat.rho), math.sqrt(mu / mat.rho)


@dataclass(frozen=True)
class Sphere:
    centre_um: tuple            # x, y, height above the floor
    radius_um: float
    material: int = 0
    velocity: tuple = (0.0, 0.0, 0.0)
    spin: tuple = (0.0, 0.0, 0.0)
    accel: tuple = (0.0, 0.0, 0.0)          # body force / mass


@dataclass(frozen=True)
class Box:
    lo_um: tuple
    hi_um: tuple
    material: int = 0
    velocity: tuple = (0.0, 0.0, 0.0)
    squeeze: float = 0.0        # start with v_z = -squeeze * (height above the box bottom)
    accel: tuple = (0.0, 0.0, 0.0)


@dataclass
class Bed:
    lx_um: float
    ly_um: float
    nx: int
    ny: int
    nz: int
    k_floor: int
    z_lid0: float               # box units, floor at k_floor * dx
    materials: tuple
    friction: np.ndarray        # [material, material]
    x: np.ndarray               # points: positions (n, 3), box units
    v: np.ndarray
    C: np.ndarray
    body: np.ndarray            # body number of every point
    body_material: np.ndarray
    body_pvol: np.ndarray       # volume of one point of this body
    body_accel: np.ndarray
    body_curvature: np.ndarray  # 1 / radius as made, 0 for a box
    mx: np.ndarray              # surface points: positions, body, area (box units)
    mbody: np.ndarray
    marea: np.ndarray
    colours: np.ndarray = None  # only for the legacy rule: the old program's fixed colours
    n_colours: tuple = None
    info: dict = field(default_factory=dict)

    @property
    def dx(self):
        return 1.0 / float(self.nx)

    @property
    def area(self):
        return float(self.ly_um) / float(self.lx_um)

    @property
    def z_floor(self):
        return float(self.k_floor) * self.dx

    def solid_volume(self):
        return float(np.sum(self.body_pvol[self.body]))

    def fingerprint(self):
        h = hashlib.sha256()
        for a in (self.x, self.body, self.body_material, self.body_pvol, self.mx, self.friction):
            h.update(np.ascontiguousarray(a).tobytes())
        h.update(repr((self.nx, self.ny, self.nz, self.k_floor, self.z_lid0, self.materials)).encode())
        return h.hexdigest()


def sphere_surface(n):
    """n nearly equally spaced directions (Fibonacci spiral)."""
    i = np.arange(n) + 0.5
    polar, turn = np.arccos(1.0 - 2.0 * i / n), math.pi * (1.0 + math.sqrt(5.0)) * i
    return np.column_stack([np.cos(turn) * np.sin(polar), np.sin(turn) * np.sin(polar), np.cos(polar)])


def _surface_of_sphere(c, r, spacing):
    n = max(12, int(math.ceil(4.0 * math.pi * r * r / spacing ** 2)))
    return c + r * sphere_surface(n), np.full(n, 4.0 * math.pi * r * r / n)


def _surface_of_box(lo, hi, spacing, period):
    pts, areas = [], []
    for ax in range(3):
        if ax < 2 and hi[ax] - lo[ax] >= period[ax] * (1 - 1e-9):
            continue                                   # the box closes on itself through the periodic boundary: no surface there
        o = [a for a in range(3) if a != ax]
        n = [max(1, int(math.ceil((hi[a] - lo[a]) / spacing))) for a in o]
        g = np.stack(np.meshgrid(*[lo[a] + (np.arange(m) + 0.5) * (hi[a] - lo[a]) / m for a, m in zip(o, n)], indexing="ij"), -1).reshape(-1, 2)
        for side in (lo[ax], hi[ax]):
            q = np.empty((len(g), 3))
            q[:, o], q[:, ax] = g, side
            pts.append(q)
            areas.append(np.full(len(g), (hi[o[0]] - lo[o[0]]) * (hi[o[1]] - lo[o[1]]) / len(g)))
    return np.vstack(pts), np.concatenate(areas)


def bed_from_bodies(bodies, *, materials, friction, box_um, cells_per_um, lid_um, floor_cells=4, surface_spacing_cells=0.7):
    """Bed from a list of spheres and boxes.  Two points per cell and axis; the points of a body share its exact volume."""
    lx, ly, lz = (float(q) for q in box_um)
    nx, ny = int(round(lx * cells_per_um)), int(round(ly * cells_per_um))
    if abs(nx - lx * cells_per_um) > 1e-6 or abs(ny - ly * cells_per_um) > 1e-6 or min(nx, ny) < 3:
        raise ValueError("box sides must be whole numbers of cells (3 at least)")
    dx = 1.0 / nx
    period = np.array([1.0, ny * dx, np.inf])
    up = np.array([0.0, 0.0, floor_cells * dx])
    x, v, C, body, mx, mbody, marea, pvol, acc, curv = [], [], [], [], [], [], [], [], [], []
    for b, q in enumerate(bodies):
        if isinstance(q, Sphere):
            c, r = np.asarray(q.centre_um, float) / lx + up, q.radius_um / lx
            n = int(math.ceil(r / (0.5 * dx)))
            o = (np.arange(-n, n) + 0.5) * 0.5 * dx
            off = np.stack(np.meshgrid(o, o, o, indexing="ij"), -1).reshape(-1, 3)
            off = off[(off ** 2).sum(1) <= r * r]
            w = np.asarray(q.spin, float)
            pts, vel = c + off, np.asarray(q.velocity, float) + np.cross(w, off)
            grad = np.array([[0.0, -w[2], w[1]], [w[2], 0.0, -w[0]], [-w[1], w[0], 0.0]])
            vol = 4.0 / 3.0 * math.pi * r ** 3
            surf, area = _surface_of_sphere(c, r, surface_spacing_cells * dx)
            curv.append(1.0 / r)
        else:
            lo, hi = np.asarray(q.lo_um, float) / lx + up, np.asarray(q.hi_um, float) / lx + up
            n = np.maximum(1, np.rint((hi - lo) / (0.5 * dx)).astype(int))
            pts = np.stack(np.meshgrid(*[lo[a] + (np.arange(n[a]) + 0.5) * (hi[a] - lo[a]) / n[a] for a in range(3)], indexing="ij"), -1).reshape(-1, 3)
            vel = np.tile(np.asarray(q.velocity, float), (len(pts), 1))
            vel[:, 2] -= q.squeeze * (pts[:, 2] - lo[2])
            grad = np.diag([0.0, 0.0, -q.squeeze])
            vol = float(np.prod(hi - lo))
            surf, area = _surface_of_box(lo, hi, surface_spacing_cells * dx, period)
            curv.append(0.0)
        for arr, new in ((x, pts), (v, vel), (C, np.tile(grad, (len(pts), 1, 1))), (body, np.full(len(pts), b)), (mx, surf), (mbody, np.full(len(surf), b)), (marea, area)):
            arr.append(new)
        pvol.append(vol / len(pts))
        acc.append(np.asarray(q.accel, float))
    x, mx = np.vstack(x), np.vstack(mx)
    for a in (x, mx):
        a[:, 0] %= period[0]
        a[:, 1] %= period[1]
    z_lid0 = floor_cells * dx + float(lid_um) / lx
    nz = max(int(math.ceil(lz * cells_per_um)) + floor_cells, int(math.ceil(z_lid0 / dx)) + 3) + 5
    return Bed(lx, ly, nx, ny, nz, int(floor_cells), z_lid0, tuple(materials), np.asarray(friction, dtype=np.float64).reshape(len(materials), -1),
               x, np.vstack(v).astype(np.float32), np.vstack(C).astype(np.float32), np.concatenate(body).astype(np.int32),
               np.array([q.material for q in bodies], dtype=np.int32), np.array(pvol), np.array(acc), np.array(curv), mx,
               np.concatenate(mbody).astype(np.int32), np.concatenate(marea), info=dict(kind="bodies", n_bodies=len(bodies)))


def bed_from_packing(cells_per_d_se=8, seed=101, lx_um=20.0, ly_um=20.0, lz_um=18.0, d_am_um=6.0, d_se_um=1.0, am_wt_frac=0.80, n_am_target=16,
                     dens_gen="lab20261014", mu_am_am=0.25, mu_am_se=0.25, mu_se_se=0.0, old_colours=False, surface_spacing_cells=0.7):
    """The old program's bed, point for point (material 0 = AM first, then 1 = SE; SE body numbers follow the AM ones)."""
    st = old.prepare_shifted_3way_initial_state(am_model="full_mpm", lx_um=lx_um, ly_um=ly_um, lz_um=lz_um, d_am_um=d_am_um, d_se_um=d_se_um,
                                                am_wt_frac=am_wt_frac, n_am_target=n_am_target, cells_per_d_se=cells_per_d_se, seed=seed, dens_gen=dens_gen)
    n_am, n_se, dx = st["n_am"], st["n_se"], st["dx"]
    body = np.concatenate([st["am_gid_pts"], st["se_gid_pts"] + n_am]).astype(np.int32)
    centre = np.vstack([st["am_c_box_init"], st["pack"]["se_centers_um"] / float(lx_um) + np.array([0.0, 0.0, st["z_floor_box"]])])
    radius = np.concatenate([st["am_r_box"], st["pack"]["se_radii_um"] / float(lx_um)])
    surf = [_surface_of_sphere(c, r, surface_spacing_cells * dx) for c, r in zip(centre, radius)]
    mx = np.vstack([s[0] for s in surf])
    mx[:, 0] %= 1.0
    mx[:, 1] %= st["ly_box"]
    n = len(body)
    colours = None
    if old_colours:
        colours = np.empty(n_am + n_se, dtype=np.int32)
        colours[body] = st["fids_all"]
    return Bed(float(lx_um), float(ly_um), st["nx"], st["ny"], st["nz"], int(st["z_floor_base_cells"]), float(st["z_lid_init"]), (material_am(dens_gen), material_se()),
               np.array([[mu_am_am, mu_am_se], [mu_am_se, mu_se_se]]), st["pts_all"], np.zeros((n, 3), np.float32), np.zeros((n, 3, 3), np.float32), body,
               np.array([0] * n_am + [1] * n_se, dtype=np.int32), np.array([st["pvol_am"]] * n_am + [st["pvol_se"]] * n_se), np.zeros((n_am + n_se, 3)), 1.0 / radius,
               mx, np.repeat(np.arange(n_am + n_se, dtype=np.int32), [len(s[0]) for s in surf]), np.concatenate([s[1] for s in surf]),
               colours=colours, n_colours=(st["k_am"], st["k_se"]) if old_colours else None,
               info=dict(kind="packing", n_am=n_am, n_se=n_se, seed=int(seed), cells_per_d_se=int(cells_per_d_se), d_se_um=float(d_se_um), dens_gen=dens_gen,
                         pack_sha256=st["pack"]["pack_sha256"], porosity_start=float(st["por0"])))


def renumber(bed, seed):
    """The same bed with other body numbers (within each material) and the points stored in the new order."""
    rng = np.random.default_rng(int(seed))
    new = np.empty(len(bed.body_material), dtype=np.int32)              # new number of old body b
    for m in range(len(bed.materials)):
        ids = np.flatnonzero(bed.body_material == m)
        new[ids] = rng.permutation(ids)
    old_of = np.argsort(new)
    p, q = np.argsort(new[bed.body], kind="stable"), np.argsort(new[bed.mbody], kind="stable")
    return replace(bed, x=bed.x[p], v=bed.v[p], C=bed.C[p], body=new[bed.body][p], mx=bed.mx[q], mbody=new[bed.mbody][q], marea=bed.marea[q],
                   body_material=bed.body_material[old_of], body_pvol=bed.body_pvol[old_of], body_accel=bed.body_accel[old_of], body_curvature=bed.body_curvature[old_of], colours=None,
                   info=dict(bed.info, renumbered=int(seed)))


def shake(bed, seed):
    """The same bed with every point coordinate moved by -1, 0 or +1 step of float32 (the size of one rounding)."""
    r = np.random.default_rng(int(seed)).integers(-1, 2, bed.x.shape)
    return replace(bed, x=bed.x.astype(np.float64) + r * np.spacing(np.abs(bed.x).astype(np.float32)), info=dict(bed.info, shaken=int(seed)))


# ---------------------------------------------------------------------------
# 2. Painting on the host
# ---------------------------------------------------------------------------

def paint(near, n_colours):
    """Colours 0 .. n_colours-1 so that near bodies differ (most hemmed-in body first).  Raises when they do not suffice."""
    n = len(near)
    nbr = [np.flatnonzero(row) for row in near]
    degree = np.array([len(q) for q in nbr], dtype=np.int64)
    taken = np.zeros((n, n_colours + 1), dtype=bool)
    hemmed, col = np.zeros(n, dtype=np.int64), np.full(n, -1, dtype=np.int32)
    for _ in range(n):
        i = int(np.argmax(np.where(col < 0, hemmed * (n + 1) + degree, -1)))
        c = int(np.argmin(taken[i]))
        if c >= n_colours:
            raise EngineStop(f"COLOURS_NOT_ENOUGH: more than {n_colours} needed")
        col[i] = c
        new = nbr[i][~taken[nbr[i], c]]
        taken[new, c] = True
        hemmed[new] += 1
    return col


# ---------------------------------------------------------------------------
# 3. The contact solve: bodies that meet at grid nodes
# ---------------------------------------------------------------------------

def start(arch="cpu", threads=None, gpu_mem_gb=None):
    """Taichi from scratch (all earlier fields are gone).  threads: CPU threads; one thread repeats bit for bit."""
    kw = dict(arch=ti.cuda if arch == "cuda" else ti.cpu, default_fp=ti.f32, log_level=ti.WARN)
    if threads is not None:
        kw["cpu_max_num_threads"] = int(threads)
    if arch == "cuda" and gpu_mem_gb is not None:
        kw["device_memory_GB"] = float(gpu_mem_gb)
    ti.init(**kw)


def _one_thread():
    """True on one CPU thread: loops may then be written as plain serial code (no atomic additions, about 3 times faster)."""
    return ti.cfg.arch != ti.cuda and ti.cfg.cpu_max_num_threads == 1


@ti.data_oriented
class NodeSystem:
    """Compact lists: nodes q, their bodies (q_b0 .. + q_nb), their pairs (q_p0 .. in the order 01 02 .. 12 ..).

    Speeds and impulses are float64 here: a light body between two heavy ones carries impulses many times its own momentum, and
    float32 rounding of those would keep its speed from settling to 1e-6.
    """

    def __init__(self, cap_nodes, cap_bodies, cap_pairs, max_sweeps=200, tol=1e-6, book_stops=False, mirror=False):
        self.cap = (int(cap_nodes), int(cap_bodies), int(cap_pairs))
        self.book_stops, self.mirror = book_stops, mirror
        self.max_sweeps, self.tol, self.serial = int(max_sweeps), float(tol), _one_thread()
        nq, nb, np_ = self.cap
        f32, f64, i32 = ti.f32, ti.f64, ti.i32
        self.n_q, self.n_b, self.n_p = (ti.field(i32, ()) for _ in range(3))
        self.q_b0, self.q_nb, self.q_p0, self.q_floor, self.q_sweeps, self.q_at = (ti.field(i32, nq) for _ in range(6))
        self.q_lid, self.q_change = ti.field(f32, nq), ti.field(f32, nq)          # lid share c; change of the last sweep / speed
        self.b_colour, self.b_owner = ti.field(i32, nb), ti.field(i32, nb)
        self.b_m, self.b_v, self.b_old = ti.field(f32, nb), ti.Vector.field(3, f64, nb), ti.Vector.field(3, f32, nb if book_stops else 1)
        self.b_floor, self.b_lid = ti.field(f64, nb), ti.field(f64, nb)           # wall impulses (>= 0)
        self.b_gfloor, self.b_glid = ti.field(f32, nb), ti.field(f32, nb)         # allowed speeds towards floor / lid
        self.b_mi, self.b_vi = (ti.field(k, nb if mirror else 1) for k in (f32, f64))       # mirror wall: mass and vertical speed of the image
        self.p_n, self.p_allow, self.p_mu = ti.Vector.field(3, f32, np_), ti.field(f32, np_), ti.field(f32, np_)
        self.p_lam, self.p_tau = ti.field(f64, np_), ti.Vector.field(3, f64, np_)
        # sums over the nodes of one solve
        self.s_friction, self.s_slip, self.s_stop, self.s_lid, self.s_floor = (ti.field(f64, ()) for _ in range(5))
        self.s_unsolved, self.s_iterated = ti.field(i32, ()), ti.field(i32, ())
        self.s_sweeps, self.s_worst = ti.field(f64, ()), ti.field(f32, ())

    @ti.func
    def pair_update(self, p, a, b):
        """One projected update of pair p; returns the larger speed change of the two bodies."""
        out = ti.cast(0.0, ti.f64)
        if self.p_allow[p] < 0.5 * NO_CONTACT:
            ia, ib = 1.0 / ti.cast(self.b_m[a], ti.f64), 1.0 / ti.cast(self.b_m[b], ti.f64)
            w = ia + ib
            n = ti.cast(self.p_n[p], ti.f64)
            rel = self.b_v[a] - self.b_v[b]
            lam = ti.max(ti.cast(0.0, ti.f64), self.p_lam[p] + (rel.dot(n) - ti.cast(self.p_allow[p], ti.f64)) / w)
            dj = (lam - self.p_lam[p]) * n
            self.p_lam[p] = lam
            if self.p_mu[p] > 0.0:
                rel -= w * dj
                tau = self.p_tau[p] + (rel - rel.dot(n) * n) / w
                bound, size = ti.cast(self.p_mu[p], ti.f64) * lam, tau.norm()
                if size > bound:
                    tau *= bound / size
                dj += tau - self.p_tau[p]
                self.p_tau[p] = tau
            self.b_v[a] -= ia * dj
            self.b_v[b] += ib * dj
            out = dj.norm() * ti.max(ia, ib)
        return out

    @ti.func
    def wall_update(self, b, floor, share, v_lid):
        m = ti.cast(self.b_m[b], ti.f64)
        out = ti.cast(0.0, ti.f64)
        if ti.static(self.mirror):
            if self.b_mi[b] > 0.0:
                up, mi = 1.0 if floor == 1 else -1.0, ti.cast(self.b_mi[b], ti.f64)
                before, allow = self.b_lid[b], self.b_glid[b]
                if floor == 1:
                    before, allow = self.b_floor[b], self.b_gfloor[b]
                close = up * (self.b_vi[b] - self.b_v[b][2]) - 2.0 * ti.cast(allow, ti.f64)
                j = ti.max(ti.cast(0.0, ti.f64), before + close / (1.0 / m + 1.0 / mi))
                self.b_v[b][2] += up * (j - before) / m
                self.b_vi[b] -= up * (j - before) / mi
                if floor == 1:
                    self.b_floor[b] = j
                else:
                    self.b_lid[b] = j
                out = ti.abs(j - before) * ti.max(1.0 / m, 1.0 / mi)
        elif floor == 1:
            j = ti.max(ti.cast(0.0, ti.f64), self.b_floor[b] - m * (self.b_v[b][2] + ti.cast(self.b_gfloor[b], ti.f64)))
            dv = (j - self.b_floor[b]) / m
            self.b_floor[b] = j
            self.b_v[b][2] += dv
            out = ti.abs(dv)
        if not ti.static(self.mirror) and share > 0.0:
            free = self.b_v[b][2] + self.b_lid[b] / m                              # speed without the lid impulse
            j = ti.max(ti.cast(0.0, ti.f64), share * m * (free - v_lid - ti.cast(self.b_glid[b], ti.f64)))
            dv = (self.b_lid[b] - j) / m
            self.b_lid[b] = j
            self.b_v[b][2] += dv
            out = ti.max(out, ti.abs(dv))
        return out

    @ti.kernel
    def solve(self, v_lid: ti.f64):
        self.s_friction[None], self.s_slip[None], self.s_stop[None] = 0.0, 0.0, 0.0
        self.s_lid[None], self.s_floor[None], self.s_sweeps[None], self.s_worst[None] = 0.0, 0.0, 0.0, 0.0
        self.s_unsolved[None], self.s_iterated[None] = 0, 0
        ti.loop_config(serialize=self.serial)
        for q in range(self.n_q[None]):
            b0, p0 = self.q_b0[q], self.q_p0[q]
            b1 = b0 + self.q_nb[q]
            floor, share = self.q_floor[q], ti.cast(self.q_lid[q], ti.f64)
            scale = ti.cast(1e-30, ti.f64)
            if share > 0.0:
                scale = ti.max(scale, ti.abs(v_lid))
            for b in range(b0, b1):
                scale = ti.max(scale, self.b_v[b].norm())
            closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and floor == 0 and share == 0.0)
            sweeps, change = 0, ti.cast(0.0, ti.f64)
            for _ in range(self.max_sweeps):
                change = 0.0
                p = p0
                for a in range(b0, b1):
                    for b in range(a + 1, b1):
                        change = ti.max(change, self.pair_update(p, a, b))
                        p += 1
                if floor == 1 or share > 0.0:
                    for b in range(b0, b1):
                        change = ti.max(change, self.wall_update(b, floor, share, v_lid))
                sweeps += 1
                if closed_form or change <= self.tol * scale:
                    break
            if closed_form:
                change = 0.0
            else:
                self.s_iterated[None] += 1
                self.s_sweeps[None] += sweeps
            self.q_sweeps[q], self.q_change[q] = sweeps, ti.cast(change / scale, ti.f32)
            if change > self.tol * scale:
                self.s_unsolved[None] += 1
                ti.atomic_max(self.s_worst[None], ti.cast(change / scale, ti.f32))
            # work of the impulses: with the speeds after the step (lasting contact), and half of impulse x speed change since the
            # end of the last step (b_old; the speeds just before the solve would contain the stress kick of this step)
            p = p0
            for a in range(b0, b1):
                va = self.b_v[a]
                for b in range(a + 1, b1):
                    if self.p_lam[p] > 0.0:
                        rel, normal = va - self.b_v[b], self.p_lam[p] * ti.cast(self.p_n[p], ti.f64)
                        self.s_friction[None] += self.p_tau[p].dot(rel)
                        self.s_slip[None] += normal.dot(rel)
                        if ti.static(self.book_stops):
                            self.s_stop[None] += 0.5 * (normal + self.p_tau[p]).dot(ti.cast(self.b_old[a] - self.b_old[b], ti.f64) - rel)
                    p += 1
                self.s_floor[None] += self.b_floor[a]
                self.s_lid[None] += self.b_lid[a]
                self.s_slip[None] += self.b_lid[a] * (va[2] - v_lid) - self.b_floor[a] * va[2]
                if ti.static(self.book_stops):
                    self.s_stop[None] += 0.5 * (self.b_lid[a] - self.b_floor[a]) * (ti.cast(self.b_old[a][2], ti.f64) - va[2])

    # --- made-up nodes for the tests -------------------------------------------------------------------------------------
    def put(self, nodes, heaviest_first=True):
        """nodes: dicts m [N], v [N,3], n [P,3], mu [P], allow [P] and, at a wall, floor [N] / lid (share, [N]) allowances.
        heaviest_first: bodies in the engine's order; False keeps the given order (to test the solver itself)."""
        nq, nb, np_ = self.cap
        a = {k: np.zeros(s, t) for k, s, t in (("b0", nq, "i4"), ("nb", nq, "i4"), ("p0", nq, "i4"), ("floor", nq, "i4"), ("lid", nq, "f4"), ("m", nb, "f4"),
                                              ("v", (nb, 3), "f8"), ("gf", nb, "f4"), ("gl", nb, "f4"), ("n", (np_, 3), "f4"), ("mu", np_, "f4"), ("allow", np_, "f4"))}
        b = p = 0
        self._order = []
        for q, d in enumerate(nodes):
            nn, npr = len(d["m"]), len(d["n"])
            o = np.argsort(-np.asarray(d["m"], np.float32), kind="stable") if heaviest_first else np.arange(nn)
            pair = {(i, j): r for r, (i, j) in enumerate((i, j) for i in range(nn) for j in range(i + 1, nn))}
            r = np.array([pair[min(o[i], o[j]), max(o[i], o[j])] for i, j in pair], dtype=int)
            turn = np.array([1.0 if o[i] < o[j] else -1.0 for i, j in pair])           # the normal points from the first to the second body
            self._order.append((o, r, turn))
            a["b0"][q], a["nb"][q], a["p0"][q] = b, nn, p
            a["m"][b:b + nn], a["v"][b:b + nn] = np.asarray(d["m"])[o], np.asarray(d["v"])[o]
            if npr:
                a["n"][p:p + npr], a["mu"][p:p + npr], a["allow"][p:p + npr] = np.asarray(d["n"])[r] * turn[:, None], np.asarray(d["mu"])[r], np.asarray(d["allow"])[r]
            if "floor" in d:
                a["floor"][q], a["gf"][b:b + nn] = 1, np.asarray(d["floor"])[o]
            if "lid" in d:
                a["lid"][q], a["gl"][b:b + nn] = d["lid"][0], np.asarray(d["lid"][1])[o]
            b, p = b + nn, p + npr
        for f, k in ((self.q_b0, "b0"), (self.q_nb, "nb"), (self.q_p0, "p0"), (self.q_floor, "floor"), (self.q_lid, "lid"), (self.b_m, "m"), (self.b_v, "v"),
                     (self.b_gfloor, "gf"), (self.b_glid, "gl"), (self.p_n, "n"), (self.p_mu, "mu"), (self.p_allow, "allow")):
            f.from_numpy(a[k])
        for f in (self.p_lam, self.p_tau, self.b_floor, self.b_lid):
            f.fill(0.0)
        self.n_q[None], self.n_b[None], self.n_p[None] = len(nodes), b, p

    def get(self):
        q = {k: getattr(self, k).to_numpy() for k in ("q_b0", "q_nb", "q_p0", "q_sweeps", "q_change", "b_v", "b_floor", "b_lid", "p_lam", "p_tau")}
        out = []
        for i in range(self.n_q[None]):
            o, r, turn = self._order[i]
            s = q["q_b0"][i] + np.argsort(o)
            back = np.argsort(r) if len(r) else r
            w = q["q_p0"][i] + back
            out.append(dict(v=q["b_v"][s], floor=q["b_floor"][s], lid=q["b_lid"][s], lam=q["p_lam"][w], tau=q["p_tau"][w] * turn[back][:, None], sweeps=int(q["q_sweeps"][i]),
                            change=float(q["q_change"][i]), solved=bool(q["q_change"][i] <= self.tol)))
        return out

    def totals(self):
        return dict(unsolved=int(self.s_unsolved[None]), worst_change=float(self.s_worst[None]), iterated=int(self.s_iterated[None]),
                    sweeps_mean=float(self.s_sweeps[None]) / max(1, int(self.s_iterated[None])))


# ---------------------------------------------------------------------------
# 4. The engine
# ---------------------------------------------------------------------------

@ti.data_oriented
class Engine:
    def __init__(self, bed, contact_rule="simultaneous", touch_rule="none", wall_touch_rule="none", n_colours=None, cfl=0.20, dt=None, damping=0.0,
                 max_sweeps=200, tol=1e-6, list_fraction=1.0, book_stops=False):
        """n_colours: velocity fields per material (default: one per body, at most 12).  damping: v / (1 + damping) every step.
        list_fraction: room for nodes with contact / nodes under the starting lid.  book_stops: d_stop in the energy account
        (one more pass over the points each step)."""
        if contact_rule not in CONTACT_RULES or touch_rule not in TOUCH_RULES or wall_touch_rule not in WALL_RULES:
            raise ValueError("unknown contact or touch rule")
        self.legacy = self.old_mapping = contact_rule == "legacy_pairwise"
        if self.legacy and (touch_rule != "none" or wall_touch_rule != "none"):
            raise ValueError("the old rule has no touch rule")
        self.bed, self.contact_rule, self.touch_rule, self.wall_touch_rule = bed, contact_rule, touch_rule, wall_touch_rule
        self.gap_pairs, self.gap_walls, self.mirror = touch_rule == "local_gap", wall_touch_rule != "none", wall_touch_rule == "mirror"
        self.wider = 1.0 if self.mirror else 0.0                                  # the mirror wall acts one layer of nodes further in
        self.book_stops, self.max_sweeps, self.tol = bool(book_stops) and not self.legacy, int(max_sweeps), float(tol)
        self.nx, self.ny, self.nz, self.k_floor = bed.nx, bed.ny, bed.nz, bed.k_floor
        self.dx, self.inv_dx, self.ly = bed.dx, float(bed.nx), bed.area
        self.n_pts, self.n_mark, self.n_bodies, nm = len(bed.x), len(bed.mx), len(bed.body_material), len(bed.materials)
        used = np.bincount(bed.body_material, minlength=nm)
        if n_colours is None:
            n_colours = bed.n_colours if self.legacy else tuple(int(min(q, 12)) for q in used)
        self.n_colours = tuple(int(q) for q in n_colours)
        if len(self.n_colours) != nm or min(self.n_colours) < 0:
            raise ValueError("n_colours: one number per material")
        self.first_colour = np.concatenate([[0], np.cumsum(self.n_colours)]).astype(int)
        self.K = int(self.first_colour[-1])
        self.own_colour = all(k >= u for k, u in zip(self.n_colours, used))       # every body its own field: nothing to paint
        self.travel_limit_cells = 0.5
        self.damping, self.has_accel, self.serial = float(damping), bool(np.any(bed.body_accel)), _one_thread()
        self.dt = float(dt) if dt is not None else float(min(s3d.compute_cfl_dt_3d(m.e_gpa, m.nu, self.dx, rho=m.rho, cfl=cfl)["dt"] for m, u in zip(bed.materials, used) if u))

        mats = [bed.materials[m] for m in bed.body_material]
        rho = np.array([m.rho for m in mats])
        m_ref = float(np.min(rho * bed.body_pvol))
        self.cut_grid, self.cut_contact = m_ref * 1e-6, m_ref * 1e-4              # as in the old program
        f32, f64, i32 = ti.f32, ti.f64, ti.i32
        grid = (self.nx, self.ny, self.nz)
        self.pos, self.np_pos = (f32, np.float32) if self.legacy else (f64, np.float64)      # places: float64, see the head of the file
        self.x, self.v = ti.Vector.field(3, self.pos, self.n_pts), ti.Vector.field(3, f32, self.n_pts)
        self.C, self.F = ti.Matrix.field(3, 3, f32, self.n_pts), ti.Matrix.field(3, 3, f32, self.n_pts)     # F holds F - 1, see _p2g
        self.body = ti.field(i32, self.n_pts)
        self.mx, self.mbody = ti.Vector.field(3, self.pos, self.n_mark), ti.field(i32, self.n_mark)
        self.grid_v, self.grid_m = ti.Vector.field(3, f32, (self.K, *grid)), ti.field(f32, (self.K, *grid))
        self.grid_grad = ti.Vector.field(3, f32, (self.K, *grid))
        self.b_mu, self.b_lam, self.b_yield, self.b_vol, self.b_mass, self.b_tip = (ti.field(f32, self.n_bodies) for _ in range(6))
        self.b_colour, self.b_acc = ti.field(i32, self.n_bodies), ti.Vector.field(3, f32, self.n_bodies)
        self.colour_mat, self.mu_pair = ti.field(i32, self.K), ti.field(f32, (nm, nm))
        lame = np.array([s3d.lame_3d(m.e_gpa, m.nu) for m in mats])
        for f, a in ((self.b_mu, lame[:, 0]), (self.b_lam, lame[:, 1]), (self.b_yield, [m.sigma_y_gpa for m in mats]), (self.b_vol, bed.body_pvol),
                     (self.b_mass, rho * bed.body_pvol), (self.b_acc, bed.body_accel), (self.mu_pair, bed.friction), (self.b_tip, TIP_LEAD * self.dx * bed.body_curvature)):
            f.from_numpy(np.asarray(a, dtype=np.float32))
        self.colour_mat.from_numpy(np.repeat(np.arange(nm), self.n_colours).astype(np.int32))
        self.body.from_numpy(bed.body)
        self.mbody.from_numpy(bed.mbody)
        # step and frame sums, energy account
        self.vmax2, self.zmax, self.n_out, self.n_lost = ti.field(f32, ()), ti.field(f32, ()), ti.field(i32, ()), ti.field(i32, ())
        self.c_one, self.c_two, self.c_more, self.n_weak, self.n_unmarked = (ti.field(i32, ()) for _ in range(5))
        self.e_elastic = ti.field(f64, ())
        self.a_plastic, self.a_friction, self.a_slip, self.a_stop, self.a_damping, self.a_wlid, self.a_wbody = (ti.field(f64, ()) for _ in range(7))
        self.f_lid, self.f_floor, self.f_sweeps, self.f_iterated = (ti.field(f64, ()) for _ in range(4))
        self.f_lid_min, self.f_lid_max, self.f_worst, self.f_unsolved = (ti.field(f64, ()) for _ in range(4))
        self.body_lid, self.body_floor = ti.field(f64, self.n_bodies), ti.field(f64, self.n_bodies)
        if self.legacy:
            self.ns_lid, self.ns_floor = ti.field(f64, ()), ti.field(f64, ())
        else:
            self.node_q = ti.field(i32, grid)
            room = int(math.ceil(self.nx * self.ny * (math.ceil(bed.z_lid0 * self.inv_dx) + 3) * float(list_fraction)))
            self.ns = NodeSystem(room, int(room * min(self.K, 2.5)), int(room * min(max(1, self.K * (self.K - 1) // 2), 2)), max_sweeps, tol, self.book_stops, self.mirror)
            if self.mirror:                                                       # images at floor (0) and lid (1), three layers of nodes each
                self.im_m, self.im_p = (ti.field(f32, (2, self.K, self.nx, self.ny, 3)) for _ in range(2))
            if self.gap_pairs:
                self.p_sa, self.p_wa, self.p_sb, self.p_wb, self.p_gap, self.p_lead = (ti.field(f32, self.ns.cap[2]) for _ in range(6))
            if self.gap_walls:
                self.w_sum, self.w_w, self.w_lead = (ti.field(f32, self.ns.cap[1]) for _ in range(3))
        if not self.own_colour and not self.legacy:
            h = REACH_CELLS
            o = np.array([(i, j, k) for i in range(-h, h + 1) for j in range(-h, h + 1) for k in range(-h, h + 1) if (i, j, k) >= (0, 0, 0)], dtype=np.int32)
            self.near_off, self.n_off = ti.Vector.field(3, i32, len(o)), len(o)
            self.near_off.from_numpy(o)
            self.near = ti.field(ti.u8, (self.n_bodies, self.n_bodies))
            self.slots = min(self.K, 6)
        self._begin()

    def _begin(self):
        bed = self.bed
        self.x.from_numpy(bed.x.astype(self.np_pos))
        self.v.from_numpy(bed.v)
        self.C.from_numpy(bed.C)
        self.F.fill(0.0)
        if self.old_mapping:
            self.F.from_numpy(np.broadcast_to(np.eye(3, dtype=np.float32), (self.n_pts, 3, 3)).copy())
        self.mx.from_numpy(bed.mx.astype(self.np_pos))
        self.z_lid, self.steps, self.travel, self.recolourings = float(bed.z_lid0), 0, 0.0, 0
        for k in self._SUMS:
            getattr(self, k)[None] = 0.0
        self.n_out[None], self.n_lost[None] = 0, 0
        self._bounds()
        self._frame_zero()
        colour = np.empty(self.n_bodies, dtype=np.int32)
        for m in range(len(self.n_colours)):
            ids = np.flatnonzero(bed.body_material == m)
            colour[ids] = self.first_colour[m] + np.arange(len(ids)) % max(1, self.n_colours[m])
        if self.legacy:
            if bed.colours is None:
                raise ValueError("the old rule needs the old program's colours (bed_from_packing(old_colours=True))")
            colour = bed.colours
        self.b_colour.from_numpy(colour.astype(np.int32))
        if not self.own_colour and not self.legacy:
            self.recolour()
        ke = self._kinetic()
        self.e_start = float(ke[0] + ke[1])

    # --- step 1: points -> grid --------------------------------------------------------------------------------------------
    @ti.func
    def _stencil(self, X):
        base = ti.cast(ti.floor(X - 0.5), ti.i32)
        fx = ti.cast(X - ti.cast(base, self.pos), ti.f32)
        w = ti.Matrix.rows([0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2])
        return base, fx, w

    @ti.func
    def _node(self, base, i, j, k):
        return ti.Vector([(base[0] + i + self.nx) % self.nx, (base[1] + j + self.ny) % self.ny, ti.max(0, ti.min(self.nz - 1, base[2] + k))])

    @ti.kernel
    def _p2g(self, k_hi: ti.i32):
        dt, dx, inv_dx = self.dt, self.dx, self.inv_dx
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            self.grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
            self.grid_m[f, i, j, k] = 0.0
            self.grid_grad[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])
        self.e_elastic[None] = 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            Xp = self.x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = ti.cast(Xp - ti.cast(base, self.pos), ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            gw = [(1.5 - fx) * inv_dx, 2.0 * (fx - 1.0) * inv_dx, -(fx - 0.5) * inv_dx]
            b = self.body[p]
            mu_p, la_p, pv_p, mp_p = self.b_mu[b], self.b_lam[b], self.b_vol[b], self.b_mass[b]
            # log strain, von Mises yield without hardening (old program L4342-4371)
            one = ti.Matrix.identity(ti.f32, 3)
            H = self.F[p]
            Fp = H
            if ti.static(self.old_mapping):
                Fp = (one + dt * self.C[p]) @ H
            else:
                H += dt * self.C[p] + (dt * self.C[p]) @ H
                Fp = one + H
            U, sig, V = ti.svd(Fp)
            eps = ti.Vector([ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)), ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)),
                             ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3))])
            tr = (eps[0] + eps[1] + eps[2]) / 3.0
            dev = eps - ti.Vector([tr, tr, tr])
            dev_norm = ti.sqrt(dev[0] ** 2 + dev[1] ** 2 + dev[2] ** 2 + 1e-16)
            y_strain = self.b_yield[b] / (ti.sqrt(6.0) * mu_p)
            if dev_norm > y_strain:
                if ti.static(self.old_mapping):
                    eps = dev * (y_strain / dev_norm) + ti.Vector([tr, tr, tr])
                    Fp = U @ ti.Matrix([[ti.exp(eps[0]), 0.0, 0.0], [0.0, ti.exp(eps[1]), 0.0], [0.0, 0.0, ti.exp(eps[2])]]) @ V.transpose()
                else:
                    ch = dev * (y_strain / dev_norm - 1.0)                         # change of the log strain, sum zero
                    g = ch * (1.0 + 0.5 * ch * (1.0 + ch / 3.0))                   # exp(ch) - 1
                    H += U @ ti.Matrix([[g[0], 0.0, 0.0], [0.0, g[1], 0.0], [0.0, 0.0, g[2]]]) @ (U.transpose() @ Fp)
                    eps += ch
                self.a_plastic[None] += ti.cast(pv_p * mu_p * (dev_norm - y_strain) * (dev_norm + y_strain), ti.f64)
            if ti.static(self.old_mapping):
                H = Fp
            self.F[p] = H
            tr_sum = eps[0] + eps[1] + eps[2]
            self.e_elastic[None] += ti.cast(pv_p * (mu_p * eps.dot(eps) + 0.5 * la_p * tr_sum * tr_sum), ti.f64)
            tau = U @ ti.Matrix([[2.0 * mu_p * eps[0] + la_p * tr_sum, 0.0, 0.0], [0.0, 2.0 * mu_p * eps[1] + la_p * tr_sum, 0.0],
                                 [0.0, 0.0, 2.0 * mu_p * eps[2] + la_p * tr_sum]]) @ U.transpose()
            affine = -dt * pv_p * 4.0 * inv_dx * inv_dx * tau + mp_p * self.C[p]
            vp = self.v[p]
            if ti.static(self.has_accel):
                vp += dt * self.b_acc[b]
            f = self.b_colour[b]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                dpos = (ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                n = self._node(base, i, j, k)
                self.grid_v[f, n[0], n[1], n[2]] += weight * (mp_p * vp + affine @ dpos)
                self.grid_m[f, n[0], n[1], n[2]] += weight * mp_p
                self.grid_grad[f, n[0], n[1], n[2]] += mp_p * ti.Vector([gw[i][0] * w[j][1] * w[k][2], w[i][0] * gw[j][1] * w[k][2], w[i][0] * w[j][1] * gw[k][2]])

    @ti.kernel
    def _grid_speeds(self, k_hi: ti.i32, damping: ti.f32):
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            m = self.grid_m[f, i, j, k]
            if m > self.cut_grid:
                gv = self.grid_v[f, i, j, k] / m
                if damping > 0.0:
                    g2 = gv / (1.0 + damping)
                    self.a_damping[None] += 0.5 * ti.cast(m, ti.f64) * ti.cast(gv.dot(gv) - g2.dot(g2), ti.f64)
                    gv = g2
                self.grid_v[f, i, j, k] = gv
            else:
                self.grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])

    def _lid_layer(self, lid_cells):
        """Lowest of the three layers of nodes that a body and its image at the lid can share."""
        return int(math.floor(lid_cells - 1.5)) + 1

    @ti.kernel
    def _images(self, lid_cells: ti.f64, lid_layer: ti.i32, v_lid: ti.f32):
        """Mirror wall: mass and vertical momentum that the mirror images of the points near floor and lid give to the nodes there."""
        ti.loop_config(serialize=self.serial)
        for s, f, i, j, l in ti.ndrange(2, self.K, self.nx, self.ny, 3):
            self.im_m[s, f, i, j, l], self.im_p[s, f, i, j, l] = 0.0, 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            z = ti.cast(self.x[p][2] * self.inv_dx, ti.f64)
            if z < self.k_floor + 2.5 or z > lid_cells - 2.5:
                b = self.body[p]
                U, sig, V = ti.svd(ti.Matrix.identity(ti.f32, 3) + self.F[p])
                eps = ti.Vector([ti.log(sig[0, 0]), ti.log(sig[1, 1]), ti.log(sig[2, 2])])
                pr = self.b_lam[b] * (eps[0] + eps[1] + eps[2])
                S = ti.Matrix([[2.0 * self.b_mu[b] * eps[0] + pr, 0.0, 0.0], [0.0, 2.0 * self.b_mu[b] * eps[1] + pr, 0.0], [0.0, 0.0, 2.0 * self.b_mu[b] * eps[2] + pr]])
                A = -self.dt * self.b_vol[b] * 4.0 * self.inv_dx * self.inv_dx * (U @ S @ U.transpose()) + self.b_mass[b] * self.C[p]
                vz = self.v[p][2] + self.dt * self.b_acc[b][2]
                base, fx, w = self._stencil(self.x[p] * self.inv_dx)
                for s in range(2):
                    plane, first, v_wall = ti.cast(self.k_floor, ti.f64), self.k_floor - 1, ti.cast(0.0, ti.f32)
                    if s == 1:
                        plane, first, v_wall = lid_cells, lid_layer, v_lid
                    if ti.abs(z - plane) < 2.5:
                        for l in range(3):
                            d = ti.cast(first + l - (2.0 * plane - z), ti.f32)                   # node - image, cells
                            wz = 0.0
                            if ti.abs(d) < 0.5:
                                wz = 0.75 - d * d
                            elif ti.abs(d) < 1.5:
                                wz = 0.5 * (1.5 - ti.abs(d)) ** 2
                            if wz > 0.0:
                                for o in range(9):
                                    n, wt = self._node(base, o // 3, o % 3, 0), w[o // 3, 0] * w[o % 3, 1] * wz
                                    side = A[2, 0] * (o // 3 - fx[0]) + A[2, 1] * (o % 3 - fx[1])
                                    self.im_m[s, self.b_colour[b], n[0], n[1], l] += wt * self.b_mass[b]
                                    self.im_p[s, self.b_colour[b], n[0], n[1], l] += wt * (self.b_mass[b] * (2.0 * v_wall - vz) + (A[2, 2] * d - side) * self.dx)

    # --- step 2: nodes with something to solve -----------------------------------------------------------------------------
    @ti.func
    def _gap_slope(self, inside_a, inside_b):
        """Slope of the gap along the surface: 0 where the two inward normals are opposite, 2 r / R beside the contact of two spheres.
        At the edge of a growing contact the surface points still sink in while the next node is open.  The B-spline kinematics alone
        (known_solutions/edge_model.py: no material, no force) leave an overlap of 0.235 cell x slope + 0.35 cell^2 x curvature behind;
        a node therefore closes that much early.  Curvature = 1 / R of the two bodies as they were made (0 for a box or a wall)."""
        a, b = inside_a.norm(), inside_b.norm()
        s = ti.cast(0.0, ti.f32)
        if ti.min(a, b) * self.dx > 1e-2:
            s = (inside_a / a + inside_b / b).norm()
        return s

    @ti.kernel
    def _find_nodes(self, lid_cells: ti.f64, k_hi: ti.i32, lid_layer: ti.i32) -> ti.i32:
        """Returns 1 when the lists are too short (then nothing may be read from them)."""
        self.ns.n_q[None], self.ns.n_b[None], self.ns.n_p[None] = 0, 0, 0
        self.c_one[None], self.c_two[None], self.c_more[None], self.n_weak[None], self.n_unmarked[None] = 0, 0, 0, 0, 0
        ti.loop_config(serialize=self.serial)
        for i, j, k in ti.ndrange(self.nx, self.ny, k_hi):
            self.node_q[i, j, k] = -1
            nb, nc = 0, 0
            for f in range(self.K):
                m = self.grid_m[f, i, j, k]
                if m > self.cut_grid:
                    nb += 1
                if m > self.cut_contact:
                    nc += 1
            if nc == 1:
                self.c_one[None] += 1
            elif nc == 2:
                self.c_two[None] += 1
            elif nc > 2:
                self.c_more[None] += 1
            share = ti.cast(ti.min(ti.max(k + 0.5 - lid_cells, 0.0), 1.0), ti.f32)
            floor = 1 if k <= self.k_floor else 0
            if ti.static(self.mirror):
                floor = 1 if k >= self.k_floor - 1 and k <= self.k_floor + 1 else 0
                share = 1.0 if floor == 0 and k >= lid_layer and k <= lid_layer + 2 else 0.0
            if nc >= 2 or (nb >= 1 and (floor == 1 or share > 0.0)):
                npr = nb * (nb - 1) // 2
                q = ti.atomic_add(self.ns.n_q[None], 1)
                b0 = ti.atomic_add(self.ns.n_b[None], nb)
                p = ti.atomic_add(self.ns.n_p[None], npr)
                if q < self.ns.cap[0] and b0 + nb <= self.ns.cap[1] and p + npr <= self.ns.cap[2]:       # else: counted, the step stops
                    self.node_q[i, j, k] = q
                    self.ns.q_at[q] = (i * self.ny + j) * self.nz + k
                    if ti.static(self.gap_walls):
                        if share > 0.0:
                            share = 1.0
                    self.ns.q_b0[q], self.ns.q_nb[q], self.ns.q_p0[q], self.ns.q_floor[q], self.ns.q_lid[q] = b0, nb, p, floor, share
                    m_last, f_last = ti.cast(1e30, ti.f32), -1
                    for b in range(b0, b0 + nb):                                    # heaviest body first: the colours then do not matter
                        m, f = ti.cast(-1.0, ti.f32), -1
                        for g in range(self.K):
                            mg = self.grid_m[g, i, j, k]
                            if mg > self.cut_grid and mg > m and (mg < m_last or (mg == m_last and g > f_last)):
                                m, f = mg, g
                        self.ns.b_colour[b], self.ns.b_owner[b], self.ns.b_m[b] = f, -1, m
                        self.ns.b_v[b] = ti.cast(self.grid_v[f, i, j, k], ti.f64)
                        if ti.static(self.book_stops):
                            self.ns.b_old[b] = ti.Vector([0.0, 0.0, 0.0])
                        self.ns.b_floor[b], self.ns.b_lid[b], self.ns.b_gfloor[b], self.ns.b_glid[b] = 0.0, 0.0, 0.0, 0.0
                        if ti.static(self.mirror):
                            self.ns.b_mi[b] = 0.0
                            s, l = 1, k - lid_layer
                            if floor == 1:
                                s, l = 0, k - self.k_floor + 1
                            if l >= 0 and l <= 2:
                                if self.im_m[s, f, i, j, l] > self.cut_grid:
                                    self.ns.b_mi[b] = self.im_m[s, f, i, j, l]
                                    self.ns.b_vi[b] = ti.cast(self.im_p[s, f, i, j, l], ti.f64) / ti.cast(self.im_m[s, f, i, j, l], ti.f64)
                        if ti.static(self.gap_walls):
                            down = 1.0 if floor == 1 else -1.0                      # into the wall
                            self.w_sum[b], self.w_w[b] = 0.0, 0.0
                            self.w_lead[b] = EDGE_LEAD * self._gap_slope(self.grid_grad[f, i, j, k] / m, ti.Vector([0.0, 0.0, -down]) / self.dx)
                        m_last, f_last = m, f
                    for a in range(b0, b0 + nb):
                        fa = self.ns.b_colour[a]
                        for c in range(a + 1, b0 + nb):
                            fc = self.ns.b_colour[c]
                            d = self.grid_grad[fc, i, j, k] / self.ns.b_m[c] - self.grid_grad[fa, i, j, k] / self.ns.b_m[a]
                            size = d.norm()
                            self.ns.p_allow[p] = NO_CONTACT
                            if ti.min(self.ns.b_m[a], self.ns.b_m[c]) > self.cut_contact:
                                if size * self.dx < 1e-3:
                                    self.n_weak[None] += 1                        # normal from almost cancelling gradients
                                if size > 1e-12:
                                    self.ns.p_allow[p] = 0.0
                            self.ns.p_n[p] = d / ti.max(size, 1e-12)
                            self.ns.p_mu[p] = self.mu_pair[self.colour_mat[fa], self.colour_mat[fc]]
                            self.ns.p_lam[p], self.ns.p_tau[p] = 0.0, ti.Vector([0.0, 0.0, 0.0], ti.f64)
                            if ti.static(self.gap_pairs):
                                self.p_sa[p], self.p_wa[p], self.p_sb[p], self.p_wb[p] = 0.0, 0.0, 0.0, 0.0
                                self.p_lead[p] = EDGE_LEAD * self._gap_slope(self.grid_grad[fa, i, j, k] / self.ns.b_m[a], self.grid_grad[fc, i, j, k] / self.ns.b_m[c])
                            p += 1
        full = 0
        if self.ns.n_q[None] > self.ns.cap[0] or self.ns.n_b[None] > self.ns.cap[1] or self.ns.n_p[None] > self.ns.cap[2]:
            full = 1
        return full

    @ti.kernel
    def _speeds_before(self):
        """Speeds of the listed bodies as the points brought them, without this step's stress and body force (only for d_stop)."""
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            base, fx, w = self._stencil(self.x[p] * self.inv_dx)
            b = self.body[p]
            for o in range(27):
                i, j, k = o // 9, (o // 3) % 3, o % 3
                n = self._node(base, i, j, k)
                q = self.node_q[n[0], n[1], n[2]]
                if q >= 0:
                    for c in range(self.ns.q_b0[q], self.ns.q_b0[q] + self.ns.q_nb[q]):
                        if self.ns.b_colour[c] == self.b_colour[b]:
                            d = (ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * self.dx
                            self.ns.b_old[c] += w[i, 0] * w[j, 1] * w[k, 2] * self.b_mass[b] / self.ns.b_m[c] * (self.v[p] + self.C[p] @ d)

    # --- step 3: distance of the surfaces ----------------------------------------------------------------------------------
    @ti.kernel
    def _surface_sums(self):
        """Mean height of each body's surface points along the pair normal, B-spline weights around the node (within 1.5 cells).
        The curvature part of the lead (b_tip, cells) is added to the heights here, where the body is known."""
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            base, fx, w = self._stencil(self.mx[m] * self.inv_dx)
            f, tip = self.b_colour[self.mbody[m]], self.b_tip[self.mbody[m]]
            for o in range(27):
                i, j, k = o // 9, (o // 3) % 3, o % 3
                n = self._node(base, i, j, k)
                q = self.node_q[n[0], n[1], n[2]]
                if q >= 0:
                    b0, nb, s = self.ns.q_b0[q], self.ns.q_nb[q], -1
                    for c in range(nb):
                        if self.ns.b_colour[b0 + c] == f:
                            s = c
                    if s >= 0:
                        wt = w[i, 0] * w[j, 1] * w[k, 2]
                        d = fx - ti.Vector([i, j, k])                             # surface point - node, cells
                        if ti.static(self.gap_walls):
                            self.w_sum[b0 + s] += wt * (d[2] - tip if self.ns.q_floor[q] == 1 else d[2] + tip)
                            self.w_w[b0 + s] += wt
                        if ti.static(self.gap_pairs):
                            p = self.ns.q_p0[q]
                            for a in range(nb):
                                for c in range(a + 1, nb):
                                    if a == s:
                                        self.p_sa[p] += wt * (d.dot(self.ns.p_n[p]) + tip)
                                        self.p_wa[p] += wt
                                    elif c == s:
                                        self.p_sb[p] += wt * (d.dot(self.ns.p_n[p]) - tip)
                                        self.p_wb[p] += wt
                                    p += 1

    @ti.func
    def _allowed(self, gap):
        """Closing speed that a measured distance (cells) allows: it may be used up in one step."""
        return ti.max(gap, 0.0) * self.dx / self.dt

    @ti.kernel
    def _allowances(self, lid_cells: ti.f64):
        if ti.static(self.gap_pairs):
            ti.loop_config(serialize=self.serial)
            for p in range(self.ns.n_p[None]):
                self.p_gap[p] = 0.0
                if self.ns.p_allow[p] < 0.5 * NO_CONTACT:
                    if self.p_wa[p] > 0.0 and self.p_wb[p] > 0.0:
                        self.p_gap[p] = self.p_sb[p] / self.p_wb[p] - self.p_sa[p] / self.p_wa[p]
                        self.ns.p_allow[p] = self._allowed(self.p_gap[p] - self.p_lead[p])
                    else:
                        self.n_unmarked[None] += 1                                # no surface point in reach: taken as touching
        if ti.static(self.gap_walls):
            ti.loop_config(serialize=self.serial)
            for q in range(self.ns.n_q[None]):
                k = self.ns.q_at[q] % self.nz
                for b in range(self.ns.q_b0[q], self.ns.q_b0[q] + self.ns.q_nb[q]):
                    if self.w_w[b] > 0.0:
                        z = ti.cast(k, ti.f64) + ti.cast(self.w_sum[b] / self.w_w[b], ti.f64)
                        self.ns.b_gfloor[b] = self._allowed(ti.cast(z - self.k_floor, ti.f32) - self.w_lead[b])
                        self.ns.b_glid[b] = self._allowed(ti.cast(lid_cells - z, ti.f32) - self.w_lead[b])

    # --- step 4: solve (NodeSystem.solve) and hand the loads to the bodies -------------------------------------------------
    @ti.kernel
    def _owners(self, lid_cells: ti.f64):
        """Body number of every list entry at a wall (one body per colour and node: the painting guarantees it)."""
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            z = self.x[p][2] * self.inv_dx
            if z < self.k_floor + 1.6 + self.wider or z > lid_cells - 2.1 - self.wider:
                base = ti.cast(ti.floor(self.x[p] * self.inv_dx - 0.5), ti.i32)
                b = self.body[p]
                for o in range(27):
                    n = self._node(base, o // 9, (o // 3) % 3, o % 3)
                    q = self.node_q[n[0], n[1], n[2]]
                    if q >= 0 and (self.ns.q_floor[q] == 1 or self.ns.q_lid[q] > 0.0):
                        for c in range(self.ns.q_b0[q], self.ns.q_b0[q] + self.ns.q_nb[q]):
                            if self.ns.b_colour[c] == self.b_colour[b]:
                                self.ns.b_owner[c] = b

    @ti.kernel
    def _write_back(self, v_lid: ti.f64):
        ti.loop_config(serialize=self.serial)
        for q in range(self.ns.n_q[None]):
            at = self.ns.q_at[q]
            i, j, k = at // (self.ny * self.nz), (at // self.nz) % self.ny, at % self.nz
            for b in range(self.ns.q_b0[q], self.ns.q_b0[q] + self.ns.q_nb[q]):
                self.grid_v[self.ns.b_colour[b], i, j, k] = ti.cast(self.ns.b_v[b], ti.f32)
                if self.ns.b_owner[b] >= 0:
                    self.body_lid[self.ns.b_owner[b]] += self.ns.b_lid[b]
                    self.body_floor[self.ns.b_owner[b]] += self.ns.b_floor[b]
        self.a_friction[None] += self.ns.s_friction[None]
        self.a_slip[None] += self.ns.s_slip[None]
        if ti.static(self.book_stops):
            self.a_stop[None] += self.ns.s_stop[None]
        self.f_sweeps[None] += self.ns.s_sweeps[None]
        self.f_iterated[None] += self.ns.s_iterated[None]
        self.f_unsolved[None] += self.ns.s_unsolved[None]
        self.f_worst[None] = ti.max(self.f_worst[None], ti.cast(self.ns.s_worst[None], ti.f64))
        self._count_wall_impulse(self.ns.s_lid[None], self.ns.s_floor[None], v_lid)

    @ti.func
    def _count_wall_impulse(self, lid, floor, v_lid):
        self.a_wlid[None] -= lid * v_lid
        self.f_lid[None] += lid
        self.f_floor[None] += floor
        self.f_lid_min[None] = ti.min(self.f_lid_min[None], lid)
        self.f_lid_max[None] = ti.max(self.f_lid_max[None], lid)

    # --- the old program's contact step (its lines 4415-4458, 4247-4289, 4659-4702) ----------------------------------------
    @ti.kernel
    def _old_walls(self, z_lid: ti.f32, v_plate: ti.f32, k_hi: ti.i32):
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            m = self.grid_m[f, i, j, k]
            if m > self.cut_grid:
                gv = self.grid_v[f, i, j, k]
                if k <= self.k_floor and gv[2] < 0.0:
                    self.ns_floor[None] += ti.cast(-m * gv[2], ti.f64)
                    gv[2] = 0.0
                c = ti.min(ti.max(ti.cast(k, ti.f32) + 0.5 - z_lid * self.inv_dx, 0.0), 1.0)
                if c > 0.0 and gv[2] > v_plate:
                    self.ns_lid[None] += ti.cast(m * c * (gv[2] - v_plate), ti.f64)
                    gv[2] = v_plate + (1.0 - c) * (gv[2] - v_plate)
                self.grid_v[f, i, j, k] = gv

    @ti.kernel
    def _old_pairs(self, k_hi: ti.i32):
        ti.loop_config(serialize=self.serial)
        for i, j, k in ti.ndrange(self.nx, self.ny, k_hi):
            n_act = 0
            for f in range(self.K):
                if self.grid_m[f, i, j, k] > self.cut_contact:
                    n_act += 1
            if n_act >= 2:
                for _ in range(1 if n_act == 2 else 8):
                    for a in range(self.K):
                        ma = self.grid_m[a, i, j, k]
                        if ma > self.cut_contact:
                            for b in range(a + 1, self.K):
                                mb = self.grid_m[b, i, j, k]
                                if mb > self.cut_contact:
                                    d = self.grid_grad[b, i, j, k] / mb - self.grid_grad[a, i, j, k] / ma
                                    size = d.norm()
                                    if size > 1e-12:
                                        n = d / size
                                        va, vb = self.grid_v[a, i, j, k], self.grid_v[b, i, j, k]
                                        rel = va - vb
                                        vn = rel.dot(n)
                                        if vn > 0.0:
                                            ms = (ma * mb) / (ma + mb)
                                            jn, mu = ms * vn, self.mu_pair[self.colour_mat[a], self.colour_mat[b]]
                                            vt = rel - vn * n
                                            vts = vt.norm()
                                            jt = ti.Vector([0.0, 0.0, 0.0])
                                            if mu > 0.0 and vts > 1e-12:
                                                jt = (ti.min(mu * jn, ms * vts) / vts) * vt
                                            jj = jn * n + jt
                                            self.grid_v[a, i, j, k] = va - jj / ma
                                            self.grid_v[b, i, j, k] = vb + jj / mb

    @ti.kernel
    def _old_book(self, v_lid: ti.f64):
        self._count_wall_impulse(self.ns_lid[None], self.ns_floor[None], v_lid)

    # --- step 5: grid -> points --------------------------------------------------------------------------------------------
    @ti.kernel
    def _g2p(self, ly: ti.f64):
        dt, dx, inv_dx = self.dt, self.dx, self.inv_dx
        self.vmax2[None], self.zmax[None] = 0.0, 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            Xp = self.x[p] * inv_dx
            base = ti.cast(ti.floor(Xp - 0.5), ti.i32)
            fx = ti.cast(Xp - ti.cast(base, self.pos), ti.f32)
            w = [0.5 * (1.5 - fx) ** 2, 0.75 - (fx - 1.0) ** 2, 0.5 * (fx - 0.5) ** 2]
            new_v = ti.Vector([0.0, 0.0, 0.0])
            new_C = ti.Matrix.zero(ti.f32, 3, 3)
            f = self.b_colour[self.body[p]]
            for i, j, k in ti.static(ti.ndrange(3, 3, 3)):
                dpos = (ti.cast(ti.Vector([i, j, k]), ti.f32) - fx) * dx
                weight = w[i][0] * w[j][1] * w[k][2]
                n = self._node(base, i, j, k)
                g_v = self.grid_v[f, n[0], n[1], n[2]]
                new_v += weight * g_v
                new_C += 4.0 * inv_dx * inv_dx * weight * g_v.outer_product(dpos)
            self.v[p] = new_v
            self.C[p] = new_C
            if ti.static(self.has_accel):
                b = self.body[p]
                self.a_wbody[None] += ti.cast(self.b_mass[b] * dt * self.b_acc[b].dot(new_v), ti.f64)
            xp = self.x[p] + dt * new_v
            z = ti.max(dx * 0.5, ti.min(ti.cast(self.nz - 2, ti.f32) * dx, xp[2]))
            if not (z == xp[2]):                                                    # outside the grid or not a number
                self.n_out[None] += 1
            self.x[p] = ti.cast(ti.Vector([xp[0] - ti.floor(xp[0]), xp[1] - ti.floor(xp[1] / ly) * ly, z]), self.pos)
            ti.atomic_max(self.vmax2[None], new_v.dot(new_v))
            ti.atomic_max(self.zmax[None], ti.cast(z, ti.f32))

    @ti.kernel
    def _move_surface(self, ly: ti.f64):
        """Surface points move with the grid of their body.  One that has lost its body (no node of it in reach) stays where it is, tells no
        node anything and is counted; more than one in a thousand stops the run (frame)."""
        self.n_lost[None] = 0
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            base, fx, w = self._stencil(self.mx[m] * self.inv_dx)
            f = self.b_colour[self.mbody[m]]
            vel, ws = ti.Vector([0.0, 0.0, 0.0]), 0.0
            for o in range(27):
                n = self._node(base, o // 9, (o // 3) % 3, o % 3)
                if self.grid_m[f, n[0], n[1], n[2]] > self.cut_grid:               # nodes the body does not reach have no speed
                    wt = w[o // 9, 0] * w[(o // 3) % 3, 1] * w[o % 3, 2]
                    vel += wt * self.grid_v[f, n[0], n[1], n[2]]
                    ws += wt
            if ws > 0.0:
                vel /= ws
            else:
                self.n_lost[None] += 1
            xm = self.mx[m] + self.dt * vel
            self.mx[m] = ti.cast(ti.Vector([xm[0] - ti.floor(xm[0]), xm[1] - ti.floor(xm[1] / ly) * ly, xm[2]]), self.pos)
            ti.atomic_max(self.vmax2[None], vel.dot(vel))
            ti.atomic_max(self.zmax[None], ti.cast(xm[2], ti.f32))

    @ti.kernel
    def _bounds(self):
        self.vmax2[None], self.zmax[None] = 0.0, 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            ti.atomic_max(self.zmax[None], ti.cast(self.x[p][2], ti.f32))
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            ti.atomic_max(self.zmax[None], ti.cast(self.mx[m][2], ti.f32))

    def _k_hi(self):
        """Grid layers in use: all nodes within reach of the highest point."""
        return min(self.nz, int(math.floor(float(self.zmax[None]) * self.inv_dx - 0.5)) + 4)

    # --- painting ----------------------------------------------------------------------------------------------------------
    @ti.kernel
    def _cells_clear(self, k_hi: ti.i32):
        ti.loop_config(serialize=self.serial)
        for s, i, j, k in ti.ndrange(self.slots, self.nx, self.ny, k_hi):
            self.grid_m[s, i, j, k] = EMPTY
        ti.loop_config(serialize=self.serial)
        for a, b in ti.ndrange(self.n_bodies, self.n_bodies):
            self.near[a, b] = ti.cast(0, ti.u8)

    @ti.func
    def _cell(self, X):
        c = ti.cast(ti.floor(X * self.inv_dx), ti.i32)
        return ti.Vector([(c[0] + self.nx) % self.nx, (c[1] + self.ny) % self.ny, ti.max(0, ti.min(self.nz - 1, c[2]))])

    @ti.func
    def _cell_note(self, s, X, b):
        """s-th smallest body number (+1) in the cell: the smallest one above the number found before."""
        c = self._cell(X)
        g, before = ti.cast(b + 1, ti.f32), 0.0
        if s > 0:
            before = self.grid_m[s - 1, c[0], c[1], c[2]]
        if g > before:
            ti.atomic_min(self.grid_m[s, c[0], c[1], c[2]], g)

    @ti.kernel
    def _cells_pass(self, s: ti.i32):
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            self._cell_note(s, self.x[p], self.body[p])
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            self._cell_note(s, self.mx[m], self.mbody[m])

    @ti.kernel
    def _cells_left_over(self) -> ti.i32:
        n = 0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            c = self._cell(self.x[p])
            if self.body[p] + 1 > self.grid_m[self.slots - 1, c[0], c[1], c[2]]:
                n += 1
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            c = self._cell(self.mx[m])
            if self.mbody[m] + 1 > self.grid_m[self.slots - 1, c[0], c[1], c[2]]:
                n += 1
        return n

    @ti.kernel
    def _near_bodies(self, k_hi: ti.i32):
        ti.loop_config(serialize=self.serial)
        for i, j, k in ti.ndrange(self.nx, self.ny, k_hi):
            for s in range(self.slots):
                g = self.grid_m[s, i, j, k]
                if g > 0.5 * EMPTY:
                    break
                for o in range(self.n_off):
                    d = self.near_off[o]
                    kk = k + d[2]
                    if kk >= 0 and kk < k_hi:
                        ii, jj = (i + d[0] + REACH_CELLS * self.nx) % self.nx, (j + d[1] + REACH_CELLS * self.ny) % self.ny
                        for t in range(self.slots):
                            h = self.grid_m[t, ii, jj, kk]
                            if h > 0.5 * EMPTY:
                                break
                            if h != g:
                                self.near[ti.cast(g, ti.i32) - 1, ti.cast(h, ti.i32) - 1] = ti.cast(1, ti.u8)

    def recolour(self):
        """Paint the bodies for their present places (uses the grid masses as scratch: only between steps)."""
        k_hi = self._k_hi()
        self._cells_clear(k_hi)
        for s in range(self.slots):
            self._cells_pass(s)
        if self._cells_left_over():
            raise EngineStop(f"CELL_WITH_TOO_MANY_BODIES: more than {self.slots} bodies in one grid cell")
        self._near_bodies(k_hi)
        near = self.near.to_numpy() > 0
        near |= near.T
        colour = np.empty(self.n_bodies, dtype=np.int32)
        for m, k in enumerate(self.n_colours):
            ids = np.flatnonzero(self.bed.body_material == m)
            if len(ids):
                colour[ids] = self.first_colour[m] + paint(near[np.ix_(ids, ids)], k)
        self.b_colour.from_numpy(colour)
        self.travel = 0.0
        self.recolourings += 1

    @ti.kernel
    def _shared_nodes(self, k_hi: ti.i32) -> ti.i32:
        """Nodes that two bodies of one colour would both give mass to in the next step (gradients as scratch)."""
        n = 0
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            self.grid_grad[f, i, j, k] = ti.Vector([-1.0, EMPTY, 0.0])
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            base, fx, w = self._stencil(self.x[p] * self.inv_dx)
            b = self.body[p]
            f, g = self.b_colour[b], ti.cast(b, ti.f32)
            for o in range(27):
                if w[o // 9, 0] * w[(o // 3) % 3, 1] * w[o % 3, 2] > 0.0:
                    q = self._node(base, o // 9, (o // 3) % 3, o % 3)
                    ti.atomic_max(self.grid_grad[f, q[0], q[1], q[2]][0], g)
                    ti.atomic_min(self.grid_grad[f, q[0], q[1], q[2]][1], g)
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            g = self.grid_grad[f, i, j, k]
            if g[0] >= 0.0 and g[0] != g[1]:
                n += 1
        return n

    # --- running -----------------------------------------------------------------------------------------------------------
    def substep(self, lid_v):
        """One step with the lid already at self.z_lid, moving with lid_v (> 0 up)."""
        if self.travel > self.travel_limit_cells and not self.own_colour and not self.legacy:
            self.recolour()
        k_hi, lid = self._k_hi(), self.z_lid * self.inv_dx
        self._p2g(k_hi)
        self._grid_speeds(k_hi, self.damping)
        if self.legacy:
            self.ns_lid[None], self.ns_floor[None] = 0.0, 0.0
            self._old_walls(self.z_lid, lid_v, k_hi)
            self._old_pairs(k_hi)
            self._old_walls(self.z_lid, lid_v, k_hi)
            self._old_book(lid_v)
        else:
            layer = self._lid_layer(lid)
            if self.mirror:
                self._images(lid, layer, lid_v)
            if self._find_nodes(lid, k_hi, layer):
                raise EngineStop(f"LIST_FULL: nodes, bodies, pairs needed {self._list_need()}, room {self.ns.cap}")
            if self.gap_pairs or self.gap_walls:
                self._surface_sums()
                self._allowances(lid)
            if self.book_stops:
                self._speeds_before()
            self._owners(lid)
            self.ns.solve(lid_v)
            self._write_back(lid_v)
        self._g2p(self.ly)
        self._move_surface(self.ly)
        self.travel += math.sqrt(float(self.vmax2[None])) * self.dt * self.inv_dx
        self.steps += 1

    def run(self, n, lid_v, move=None):
        """n steps with lid speed lid_v (> 0 up).  move(z, v) -> next lid height; default z + v dt."""
        for _ in range(int(n)):
            z = self.z_lid + lid_v * self.dt if move is None else move(self.z_lid, lid_v)
            v = lid_v if z == self.z_lid + lid_v * self.dt else (z - self.z_lid) / self.dt
            self.z_lid = z
            self.substep(v)
            self.frame_steps += 1

    @ti.kernel
    def _kinetic(self) -> ti.types.vector(5, ti.f64):
        """Kinetic energy of the points: straight motion, local (affine) motion; momentum."""
        s = ti.Vector([0.0, 0.0, 0.0, 0.0, 0.0], ti.f64)
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            m = ti.cast(self.b_mass[self.body[p]], ti.f64)
            v = ti.cast(self.v[p], ti.f64)
            s += m * ti.Vector([0.5 * v.dot(v), 0.125 * self.dx * self.dx * ti.cast(self.C[p].norm_sqr(), ti.f64), v[0], v[1], v[2]], ti.f64)
        return s

    def _list_need(self):
        return tuple(int(q[None]) for q in (self.ns.n_q, self.ns.n_b, self.ns.n_p))

    def _frame_zero(self):
        for f in (self.f_lid, self.f_floor, self.f_sweeps, self.f_iterated, self.f_worst, self.f_lid_max, self.f_unsolved):
            f[None] = 0.0
        self.f_lid_min[None] = EMPTY
        self.body_lid.fill(0.0)
        self.body_floor.fill(0.0)
        self.frame_steps = 0

    def frame(self):
        """Record since the last call (means over the steps); stops the run on any technical failure."""
        if self.n_out[None]:
            raise EngineStop(f"POINT_LEFT_GRID_OR_NOT_FINITE: {self.n_out[None]}")
        if self.n_lost[None] > 1e-3 * self.n_mark:
            raise EngineStop(f"SURFACE_POINTS_LOST: {self.n_lost[None]} of {self.n_mark}")
        shared = 0
        if not self.own_colour:
            shared = self._shared_nodes(self._k_hi())
            if shared and not self.legacy:
                raise EngineStop(f"SAME_COLOUR_NODE: {shared} nodes")
        ke = self._kinetic().to_numpy()
        n = max(1, self.frame_steps)
        to_gpa = 1.0 / (n * self.dt * self.ly)
        moved = self.frame_steps > 0
        out = dict(steps=self.steps, t=self.steps * self.dt, lid_height_um=(self.z_lid - self.bed.z_floor) * self.bed.lx_um,
                   p_lid_gpa=self.f_lid[None] * to_gpa, p_floor_gpa=self.f_floor[None] * to_gpa,
                   p_lid_min_gpa=self.f_lid_min[None] * to_gpa * n if moved else 0.0, p_lid_max_gpa=self.f_lid_max[None] * to_gpa * n,
                   lid_by_body_gpa=np.full(self.n_bodies, np.nan) if self.legacy else self.body_lid.to_numpy() * to_gpa,
                   floor_by_body_gpa=np.full(self.n_bodies, np.nan) if self.legacy else self.body_floor.to_numpy() * to_gpa,
                   nodes_one=int(self.c_one[None]), nodes_two=int(self.c_two[None]), nodes_three_or_more=int(self.c_more[None]),
                   iterated=int(self.f_iterated[None]), sweeps_mean=self.f_sweeps[None] / max(1.0, self.f_iterated[None]),
                   unsolved=int(self.f_unsolved[None]), worst_change=self.f_worst[None], weak_normals=int(self.n_weak[None]),
                   pairs_without_surface_points=int(self.n_unmarked[None]), surface_points_lost=int(self.n_lost[None]), same_colour_nodes=shared, recolourings=self.recolourings,
                   list_use=0.0 if self.legacy else max(a / b for a, b in zip(self._list_need(), self.ns.cap)),
                   momentum=ke[2:5], e_kinetic=ke[0] + ke[1], e_elastic=self.e_elastic[None], w_lid=self.a_wlid[None], w_body=self.a_wbody[None],
                   d_plastic=self.a_plastic[None], d_friction=self.a_friction[None], d_slip=self.a_slip[None], d_stop=self.a_stop[None],
                   d_damping=self.a_damping[None])
        out["remainder"] = (out["w_lid"] + out["w_body"] + self.e_start - out["e_kinetic"] - out["e_elastic"]
                            - sum(out[k] for k in ("d_plastic", "d_friction", "d_slip", "d_stop", "d_damping")))
        self._frame_zero()
        return out

    # --- state -------------------------------------------------------------------------------------------------------------
    _SUMS = ("a_plastic", "a_friction", "a_slip", "a_stop", "a_damping", "a_wlid", "a_wbody", "e_elastic")

    def state(self):
        """Everything the next step reads (call between frames)."""
        out = {k: getattr(self, k).to_numpy() for k in ("x", "v", "C", "F", "mx")}
        out["colour"] = self.b_colour.to_numpy()
        out["host"] = np.array([self.z_lid, self.steps, self.travel, self.recolourings, self.e_start])
        out["sums"] = np.array([getattr(self, k)[None] for k in self._SUMS])
        return out

    def set_state(self, st):
        for k in ("x", "v", "C", "F", "mx"):
            getattr(self, k).from_numpy(np.asarray(st[k], dtype=self.np_pos if k in ("x", "mx") else np.float32))
        self.b_colour.from_numpy(np.asarray(st["colour"], dtype=np.int32))
        h = st["host"]
        self.z_lid, self.steps, self.travel, self.recolourings, self.e_start = float(h[0]), int(h[1]), float(h[2]), int(h[3]), float(h[4])
        for k, a in zip(self._SUMS, st["sums"]):
            getattr(self, k)[None] = float(a)
        self._bounds()
        self._frame_zero()

    def _rules(self):
        return json.dumps(dict(contact=self.contact_rule, touch=self.touch_rule, wall_touch=self.wall_touch_rule, colours=self.n_colours, dt=self.dt, damping=self.damping,
                               max_sweeps=self.max_sweeps, tol=self.tol, book_stops=self.book_stops))

    def save(self, path, **more):
        with open(path, "wb") as fh:
            np.savez(fh, label=np.array(LABEL), bed=np.array(self.bed.fingerprint()), rules=np.array(self._rules()), **self.state(), **more)

    def load(self, path):
        """Only a state of the same bed and the same rules (to go on with other rules on purpose: set_state)."""
        with np.load(path, allow_pickle=False) as st:
            if str(st["bed"]) != self.bed.fingerprint():
                raise EngineStop("STATE_OF_ANOTHER_BED")
            if str(st["rules"]) != self._rules():
                raise EngineStop(f"STATE_WITH_OTHER_RULES: {st['rules']}")
            self.set_state(st)

    # --- reading for tests and scripts (um, height above the floor) --------------------------------------------------------
    def _um(self, a):
        q = np.asarray(a, dtype=np.float64).copy()
        q[:, 2] -= self.bed.z_floor
        return q * self.bed.lx_um

    def points(self):
        return self._um(self.x.to_numpy())

    def point_body(self):
        return self.bed.body

    def colours(self):
        return self.b_colour.to_numpy()

    def _around(self, q):
        """Differences q folded into the periodic box."""
        for a, side in ((0, self.bed.lx_um), (1, self.bed.ly_um)):
            q[:, a] -= np.round(q[:, a] / side) * side
        return q

    def body_centre(self, b):
        """Mass centre; in x and y first the mean direction on the circle of the period, so that a body may be wider than half the box."""
        x, c = self.points()[self.bed.body == b], np.zeros(3)
        c[2] = x[:, 2].mean()
        for a, side in ((0, self.bed.lx_um), (1, self.bed.ly_um)):
            turn = 2.0 * math.pi * x[:, a] / side
            c[a] = side / (2.0 * math.pi) * math.atan2(np.sin(turn).mean(), np.cos(turn).mean())
        c += self._around(x - c).mean(0)
        return c % np.array([self.bed.lx_um, self.bed.ly_um, 1e30])

    def body_velocity(self, b):
        return self.v.to_numpy()[self.bed.body == b].astype(np.float64).mean(0)

    def body_mass(self, b):
        return float(self.bed.materials[self.bed.body_material[b]].rho * self.bed.body_pvol[b] * np.count_nonzero(self.bed.body == b))

    def body_shape(self, b):
        return np.linalg.norm(self._around(self.points()[self.bed.body == b] - self.body_centre(b)), axis=1)

    def surface_points(self, b):
        return self._um(self.mx.to_numpy())[self.bed.mbody == b]

    def marker_radius(self, b):
        return np.linalg.norm(self._around(self.surface_points(b) - self.body_centre(b)), axis=1)

    def pair_gaps(self):
        """(node um, normal, measured distance in cells without any lead, masses) of every pair at a common node, for the present places."""
        k_hi, tip = self._k_hi(), self.b_tip.to_numpy()
        self.b_tip.fill(0.0)
        self._p2g(k_hi)
        self._grid_speeds(k_hi, 0.0)
        self._find_nodes(self.z_lid * self.inv_dx, k_hi, self._lid_layer(self.z_lid * self.inv_dx))
        self._surface_sums()
        self._allowances(self.z_lid * self.inv_dx)
        self.b_tip.from_numpy(tip)
        ns, out = self.ns, []
        q = {k: getattr(ns, k).to_numpy() for k in ("q_at", "q_b0", "q_nb", "q_p0", "b_m", "p_n", "p_allow")}
        gap = self.p_gap.to_numpy()
        for i in range(ns.n_q[None]):
            at, p = int(q["q_at"][i]), int(q["q_p0"][i])
            node = np.array([at // (self.ny * self.nz), (at // self.nz) % self.ny, at % self.nz - self.k_floor]) * self.dx * self.bed.lx_um
            for a in range(q["q_nb"][i]):
                for b in range(a + 1, q["q_nb"][i]):
                    if q["p_allow"][p] < 0.5 * NO_CONTACT:
                        out.append((node, q["p_n"][p].astype(float), float(gap[p]), float(q["b_m"][q["q_b0"][i] + a]), float(q["b_m"][q["q_b0"][i] + b])))
                    p += 1
        return out


# ---------------------------------------------------------------------------
# 5. The lid program: load -> hold -> unload in one piece (pure Python)
# ---------------------------------------------------------------------------

def clock(bed, *, platen_mach, hold_steps=400, max_unload_steps=16000, detach_frames=20, detach_extra_steps=500, substeps=20):
    """Step, lid speed and phase lengths of the old program for this bed."""
    am, se = bed.materials
    return old.compute_3way_physical_clock_schedule(
        am_model="full_mpm", lx_um=bed.lx_um, d_se_um=bed.info["d_se_um"], cells_per_d_se=bed.info["cells_per_d_se"], e_se_gpa=se.e_gpa, nu_se=se.nu, e_am_gpa=am.e_gpa,
        nu_am=am.nu, platen_mach=platen_mach, hold_steps=hold_steps, max_unload_steps=max_unload_steps, detach_frames=detach_frames,
        detach_extra_steps=detach_extra_steps, substeps_per_frame=substeps, dens_gen=bed.info["dens_gen"])


class LidSchedule:
    """Old program's rules, frame by frame: press with v_wall, from slow_at x target with slow_factor x v_wall, until three frames in a
    row are at the target; hold with a proportional servo; open with v_wall until the lid has been free for a while."""

    def __init__(self, *, target_gpa, v_wall, dt, z_lid0, z_floor, dx, solid_volume, box_area, hold_steps, max_load_steps, max_unload_steps,
                 detach_confirm_steps, detach_rest_steps, substeps=20, slow_at=0.75, slow_factor=0.25, servo_kp=0.5, detach_gpa=1e-4, stop_after="unload"):
        self.p = dict(target_gpa=float(target_gpa), v_wall=float(v_wall), dt=float(dt), z_lid0=float(z_lid0), z_floor=float(z_floor), dx=float(dx),
                      solid_volume=float(solid_volume), box_area=float(box_area), hold_steps=int(hold_steps), max_load_steps=int(max_load_steps),
                      max_unload_steps=int(max_unload_steps), detach_confirm_steps=int(detach_confirm_steps), detach_rest_steps=int(detach_rest_steps),
                      substeps=int(substeps), slow_at=float(slow_at), slow_factor=float(slow_factor), servo_kp=float(servo_kp), detach_gpa=float(detach_gpa),
                      stop_after=stop_after)
        self.v_slow = self.p["slow_factor"] * self.p["v_wall"]
        self.porosity0 = self.porosity(self.p["z_lid0"])
        self.s = dict(phase="load", done=False, slow=False, slow_step=None, above=0, reached=False, p_last=0.0, load=0, hold=0, unload=0, free=0, detached=False,
                      rest=0, detach_step=None, recontact=False, recontacts=0, recontact_gpa=0.0, settled=False)

    phase = property(lambda self: self.s["phase"])
    done = property(lambda self: self.s["done"])

    def porosity(self, z):
        return 1.0 - self.p["solid_volume"] / (self.p["box_area"] * max(z - self.p["z_floor"], self.p["dx"]))

    def plan(self):
        """(steps, lid speed) of the next frame."""
        p, s = self.p, self.s
        if s["phase"] == "load":
            return p["substeps"], -(self.v_slow if s["slow"] else p["v_wall"])
        if s["phase"] == "hold":
            return min(p["substeps"], p["hold_steps"] - s["hold"]), old.compute_two_stage_servo_velocity(s["p_last"], p["target_gpa"], self.v_slow, p["servo_kp"])
        return s3d.compute_next_unload_substep_count(detached=s["detached"], consec_zero_steps=s["free"], extra_steps_rem=s["rest"], sub_n=p["substeps"],
                                                     rem_budget=p["max_unload_steps"] - s["unload"], req_confirm_steps=p["detach_confirm_steps"]), p["v_wall"]

    def move(self, z, v):
        p, z = self.p, z + v * self.p["dt"]
        if self.s["phase"] == "unload":
            return min(p["z_lid0"] + 5.0 * p["dx"], z)
        return max(p["z_floor"] + 3.0 * p["dx"], z if self.s["phase"] == "load" else min(p["z_lid0"], z))

    def update(self, z, p_mean, p_max):
        """After a frame: lid height, mean and largest lid pressure of the frame."""
        p, s = self.p, self.s
        if s["phase"] == "load":
            s["load"] += p["substeps"]
            s["p_last"] = float(p_mean)
            closed = self.porosity(z) <= self.porosity0 - 0.05
            if not s["slow"] and closed and p_mean >= p["slow_at"] * p["target_gpa"]:
                s["slow"], s["slow_step"] = True, s["load"]
            s["above"] = s["above"] + 1 if closed and p_mean >= p["target_gpa"] else 0
            if s["above"] >= 3:
                s["reached"] = True
                self._next("hold" if p["hold_steps"] > 0 else "unload", "load")
            elif s["load"] >= p["max_load_steps"]:
                s["done"] = True                                                   # target not reached: no hold at a wrong pressure
        elif s["phase"] == "hold":
            s["hold"] += self.plan()[0]
            s["p_last"] = float(p_mean)
            if s["hold"] >= p["hold_steps"]:
                self._next("unload", "hold")
        else:
            n = self.plan()[0]
            s["unload"] += n
            r = s3d.advance_unload_detach_state(float(p_mean), float(p_max), s["free"], s["detached"], s["rest"], s["recontact"], s["recontacts"], s["recontact_gpa"],
                                                threshold_gpa=p["detach_gpa"], steps_unload_done=s["unload"], detach_step=s["detach_step"], step_inc=n,
                                                req_units=p["detach_confirm_steps"], extra_units=p["detach_rest_steps"])
            s.update(free=r["consec_zero"], detached=r["detached"], rest=r["extra_rem"], detach_step=r["detach_step"], recontact=r["recontact_after_detach"],
                     recontacts=r["recontact_event_count"], recontact_gpa=r["max_recontact_substep_gpa"], settled=r["stabilization_complete"])
            s["done"] = s["settled"] or s["unload"] >= p["max_unload_steps"]

    def _next(self, phase, ended):
        if self.p["stop_after"] == ended:
            self.s["done"] = True
        else:
            self.s["phase"] = phase

    def dump(self):
        return dict(self.s)

    def restore(self, s):
        self.s = dict(s)

    def report(self):
        s = self.s
        return dict(reached_target=s["reached"], steps_load=s["load"], steps_hold=s["hold"], steps_unload=s["unload"], slow_from_step=s["slow_step"],
                    detached=bool(s["detached"] and s["settled"]), detach_step=s["detach_step"], recontacts=s["recontacts"])


# ---------------------------------------------------------------------------
# 6. Command line: one bed from packing to the end of a phase
# ---------------------------------------------------------------------------

def memory_estimate(cells, colours, n_am=16, n_se=2555, box_um=(20.0, 20.0, 18.0), d_am_um=6.0, list_fraction=0.35):
    """Bytes of the fields for the registered kind of bed, counted from the shapes above (no Taichi overhead)."""
    r_am, r_se = 0.5 * d_am_um * cells, 0.5 * cells
    pts = (n_am * r_am ** 3 + n_se * r_se ** 3) * 4.0 / 3.0 * math.pi * 8.0
    marks = (n_am * r_am ** 2 + n_se * r_se ** 2) * 4.0 * math.pi / 0.49
    nodes = box_um[0] * box_um[1] * cells ** 2 * (box_um[2] * cells + 12)
    room = list_fraction * box_um[0] * box_um[1] * cells ** 2 * (box_um[2] * cells + 0.5 * cells + 3)
    parts = dict(points=pts * 112.0, surface_points=marks * 28.0, grid=nodes * (28.0 * colours + 4.0), lists=room * (32.0 + 2.5 * 72.0 + 2 * 76.0))
    return dict(points_m=pts / 1e6, surface_points_m=marks / 1e6, nodes_m=nodes / 1e6, total_gb=sum(parts.values()) / 1e9, **{k + "_gb": q / 1e9 for k, q in parts.items()})


def plain(d):
    """JSON-ready copy without the per-body arrays."""
    out = {}
    for k, a in d.items():
        if isinstance(a, np.ndarray):
            if a.size <= 3:
                out[k] = [float(q) for q in a]
        else:
            out[k] = a.item() if isinstance(a, np.generic) else a
    return out


def run_bed(bed, out_dir, *, name, target_gpa, platen_mach, engine_options, stop_after="hold", hold_steps=400, max_load_steps=160000, max_unload_steps=16000,
            state_every_frames=0, resume=None, max_frames=None):
    """Press (hold, open) one packed bed; writes <name>.json with every frame, <name>.bodies.npz and states."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    sim = Engine(bed, **engine_options)
    clk = clock(bed, platen_mach=platen_mach, hold_steps=hold_steps, max_unload_steps=max_unload_steps)
    sch = LidSchedule(target_gpa=target_gpa, v_wall=clk["v_wall"], dt=sim.dt, z_lid0=bed.z_lid0, z_floor=bed.z_floor, dx=bed.dx, solid_volume=bed.solid_volume(),
                      box_area=bed.area, hold_steps=clk["hold_steps_eff"], max_load_steps=max_load_steps, max_unload_steps=clk["max_unload_steps_eff"],
                      detach_confirm_steps=clk["detach_confirm_steps_target"], detach_rest_steps=clk["detach_extra_steps_target"], stop_after=stop_after)
    if resume is not None:
        sim.load(resume)
        with np.load(resume, allow_pickle=False) as st:
            sch.restore(json.loads(str(st["schedule"])))
    n_am = int(np.count_nonzero(bed.body_material == 0))
    frames, loads, status, t0 = [], [], "OK", time.monotonic()
    try:
        while not sch.done and (max_frames is None or len(frames) < max_frames):
            n, v = sch.plan()
            phase = sch.phase
            sim.run(n, v, sch.move)
            fr = sim.frame()
            sch.update(sim.z_lid, fr["p_lid_gpa"], fr["p_lid_max_gpa"])
            lid, floor = fr["lid_by_body_gpa"], fr["floor_by_body_gpa"]
            loads.append(np.stack([lid[:n_am], floor[:n_am]]).astype(np.float32))
            frames.append(dict(plain(fr), phase=phase, lid_v=v, porosity=sch.porosity(sim.z_lid), am_share_lid=float(lid[:n_am].sum() / max(lid.sum(), 1e-30)),
                               am_share_floor=float(floor[:n_am].sum() / max(floor.sum(), 1e-30))))
            if len(frames) % 50 == 1:
                print(f"{phase} step {sim.steps} height {fr['lid_height_um']:.3f} um lid {fr['p_lid_gpa']:.4f} floor {fr['p_floor_gpa']:.4f} GPa "
                      f"unsolved {fr['unsolved']} painted {fr['recolourings']} {(time.monotonic() - t0) / (20 * len(frames)):.3f} s/step", flush=True)
            if sch.phase != phase or sch.done or (state_every_frames and len(frames) % state_every_frames == 0):
                sim.save(out_dir / f"{name}.state_{'end_' + phase if (sch.phase != phase or sch.done) else 'step_%d' % sim.steps}.npz", schedule=np.array(json.dumps(sch.dump())))
    except EngineStop as exc:
        status = str(exc)
    wall = time.monotonic() - t0
    sha = lambda f: hashlib.sha256(Path(f).read_bytes()).hexdigest()
    receipt = dict(label=LABEL, physics_result=False, name=name, status=status, code_sha256=sha(__file__), old_program_sha256=sha(old.__file__),
                   taichi=".".join(str(q) for q in ti.__version__), arch=str(ti.cfg.arch).split(".")[-1], bed=bed.info, bed_sha256=bed.fingerprint(), grid=[bed.nx, bed.ny, bed.nz],
                   materials=[vars(m) if hasattr(m, "__dict__") else m for m in bed.materials], friction=bed.friction.tolist(),
                   rules=dict(contact=sim.contact_rule, touch=sim.touch_rule, wall_touch=sim.wall_touch_rule, leads=[EDGE_LEAD, TIP_LEAD], damping=sim.damping),
                   resumed_from=None if resume is None else Path(resume).name, n_colours=sim.n_colours, dt=sim.dt, v_wall=clk["v_wall"],
                   target_gpa=target_gpa, platen_mach=platen_mach, points=sim.n_pts, surface_points=sim.n_mark, schedule=sch.report(), wall_s=round(wall, 1),
                   s_per_step=wall / max(1, len(frames) * 20), frames=frames)
    (out_dir / f"{name}.json").write_text(json.dumps(receipt, indent=1) + "\n")
    np.savez_compressed(out_dir / f"{name}.bodies.npz", am_lid_floor_gpa=np.array(loads))
    return receipt


def main(argv=None):
    ap = argparse.ArgumentParser(description="Suyoung 3D engine v2 (DEVELOPMENT_DATA_ONLY)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("RUN", help="press one packed bed")
    r.add_argument("--name", required=True)
    r.add_argument("--out", required=True)
    for k, t, d in (("--cells", int, 8), ("--seed", int, 101), ("--lx", float, 20.0), ("--ly", float, 20.0), ("--lz", float, 18.0), ("--d-am", float, 6.0),
                    ("--n-am", int, 16), ("--target-gpa", float, 0.30), ("--mach", float, 0.0025), ("--mu-am-am", float, 0.25), ("--mu-am-se", float, 0.25),
                    ("--mu-se-se", float, 0.0), ("--hold-steps", int, 400), ("--max-load-steps", int, 160000), ("--damping", float, 0.0), ("--list-fraction", float, 0.35)):
        r.add_argument(k, type=t, default=d)
    r.add_argument("--touch", choices=TOUCH_RULES, required=True)
    r.add_argument("--wall-touch", choices=WALL_RULES, required=True)
    r.add_argument("--colours", type=int, nargs=2, default=(4, 12), metavar=("AM", "SE"), help="4 12 at 8 cells per SE, 4 9 at 12 and 14")
    r.add_argument("--stop-after", choices=("load", "hold", "unload"), default="hold")
    r.add_argument("--renumber", type=int, default=None, help="seed: other body numbers, same bed")
    r.add_argument("--shake", type=int, default=None, help="seed: coordinates moved by one float32 step, same bed")
    r.add_argument("--state-every-frames", type=int, default=0)
    r.add_argument("--resume", default=None)
    r.add_argument("--max-frames", type=int, default=None)
    r.add_argument("--arch", choices=("cpu", "cuda"), default="cpu")
    r.add_argument("--threads", type=int, default=None)
    r.add_argument("--gpu-mem-gb", type=float, default=None)
    m = sub.add_parser("MEMORY", help="estimate for the registered bed")
    m.add_argument("--cells", type=int, nargs="+", default=[8, 12, 14])
    m.add_argument("--colours", type=int, default=14)
    a = ap.parse_args(argv)
    if a.cmd == "MEMORY":
        for c in a.cells:
            print(c, json.dumps({k: round(q, 3) for k, q in memory_estimate(c, a.colours).items()}))
        return 0
    start(a.arch, a.threads, a.gpu_mem_gb)
    bed = bed_from_packing(cells_per_d_se=a.cells, seed=a.seed, lx_um=a.lx, ly_um=a.ly, lz_um=a.lz, d_am_um=a.d_am, n_am_target=a.n_am, mu_am_am=a.mu_am_am,
                           mu_am_se=a.mu_am_se, mu_se_se=a.mu_se_se)
    if a.renumber is not None:
        bed = renumber(bed, a.renumber)
    if a.shake is not None:
        bed = shake(bed, a.shake)
    rec = run_bed(bed, a.out, name=a.name, target_gpa=a.target_gpa, platen_mach=a.mach, stop_after=a.stop_after, hold_steps=a.hold_steps,
                  max_load_steps=a.max_load_steps, state_every_frames=a.state_every_frames, resume=a.resume, max_frames=a.max_frames,
                  engine_options=dict(touch_rule=a.touch, wall_touch_rule=a.wall_touch, n_colours=tuple(a.colours), damping=a.damping, list_fraction=a.list_fraction))
    print(json.dumps({k: rec[k] for k in ("name", "status", "schedule", "wall_s", "s_per_step")}))
    return 0 if rec["status"] == "OK" else 3


if __name__ == "__main__":
    sys.exit(main())
