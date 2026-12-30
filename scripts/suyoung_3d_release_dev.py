#!/usr/bin/env python3
"""Taking the load off a pressed bed: opening in small steps, the stress inside by material and direction, grains that may stick together.  DEVELOPMENT_DATA_ONLY, physics_result false.

A layer on scripts/suyoung_3d_shear_dev.py (S below) and through it on scripts/suyoung_3d_engine_v2.py (E), both used as they are.  Tests: test_suyoung_3d_release_dev.py beside this
file.  Units and names as in E.  What it is for: docs/reviews/suyoung_3d_stage5_release_20261228/README.md.

Opening (ReleaseProgram; without it E's opening: one speed until the lid is free)
  E lets go of 300 MPa within a few passes of the wave through the bed: the lid sets out at once and the load falls in steps of density x wave speed x lid speed.  Here the load that the
  lid is asked for falls smoothly, to 1/e in every fold_steps, and the servo of E's hold follows it.
    stops_gpa     loads at which the lid waits for rest_steps, falling.  Means over the second half of each rest stand in the receipt (stops), and a state is saved there
                  (.state_end_stop_100MPa.npz): contacts, coverage and gaps are read from it afterwards (suyoung_3d_contact_area.py)
    after the last stop the lid opens with free_mach x wave speed of SE, set out to softly (soft_frames), until it is free by E's rule; to_free=False ends the run at the last stop
    servo         lid speed / wave speed of SE = firm x (running mean of the load over mean_frames frames - load asked for) / (stiffness of SE in one direction, 37 GPa) x (target / load
                  asked for) ^ softer, at most cap_mach.  firm 2.5 is the hold of stages 3 and 4 (1 % of 300 MPa short: Mach 2e-4).  A bed gets softer as it opens: with softer 0 the
                  lid would fall behind at the low loads.  firm and mean_frames belong together: a servo that looks at few frames answers the short waves in the bed too late
                  and drives them.  A solid block, which damps nothing, needs a tenth of the default (firm 0.5, softer 0; with 2.5 its load swung between 0 and twice the mean).
  fold_steps and rest_steps are counted like E's hold_steps (steps of the old program at 6 cells).
  The start may be a state of any lid program (stages 3 and 4, shear): what counts is that its hold is over.  Only the opening of this file can go on from a state inside an opening.

Stress inside (records of every frame)
  stress_inside_gpa   per material [xx, yy, zz, yz, xz, xy], pressure positive: sum of -tau x point volume over the points between 1/4 and 3/4 of the height / volume of that slice.  The
                      materials add up to the mean stress there; zz is E's p_inside_gpa
  solid_inside        per material its part of the volume of that slice, as pressed.  Stress IN a material = stress_inside_gpa / solid_inside
  The share of the load that a material carries loses its meaning in an opening bed (E gives null once one of them pulls); these numbers do not.

Bonds (bonds=..., from bonds_of_state; default none: E's grains only push)
  Surface points that touch another grain when the opening begins are tied to it.  At a grid node the tied area of a pair can pull with strength x area at most, and hold sideways with as
  much (shear x) on top of friction.  A tie lets go for good when its two sides have moved apart, or slid, by more than opening; then the pair only pushes, as before.
    never apart       strength far above the yield stress, no opening at which it ends: one end of what can be, the other is no bond at all
    an energy W       strength of a flat round contact of the size of this one: sqrt(8 E* W / (pi a)), E* = joint plane modulus, a = radius of the touching area (Griffith; pull-off force
                      of a flat punch); opening = W / strength.  A larger, harder pressed contact holds more force: its memory of the pressing is its area.  The opening is about a
                      hundredth of a cell: the force and the energy are those of W, the crack inside a contact is not resolved
  d_bond        energy lost in ties that open or slide without pressure (with pressure it stands in d_friction, as in E)
  bonds_um2     tied area left, AM-AM, AM-SE, SE-SE, mean of the two sides
"""
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import functools
import hashlib
import math
from pathlib import Path
import sys

import numpy as np
import taichi as ti

if str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
import suyoung_3d_shear_dev as S  # noqa: E402

E = S.E
CODE_SHA256 = E._text_as_loaded(__file__)
NEVER = 1e20                    # opening (box units) at which a tie lets go that never does
KINDS = ("AM-AM", "AM-SE", "SE-SE")
TENSOR = ("xx", "yy", "zz", "yz", "xz", "xy")


@contextmanager
def names_in(module, **new):
    """Code in a module calls classes and functions by name: inside this block it finds ours.  The file is not touched, the names are put back."""
    before = {k: getattr(module, k) for k in new}
    try:
        for k, q in new.items():
            setattr(module, k, q)
        yield
    finally:
        for k, q in before.items():
            setattr(module, k, q)


# ---------------------------------------------------------------------------
# 1. A grid node whose bodies may hold together
# ---------------------------------------------------------------------------

@ti.data_oriented
class BondNodes(S.WallNodes):
    """S's node solver; a pair may also pull, up to p_hold (impulse of one step), and hold sideways with shear x p_hold on top of friction.  With p_hold 0 the law is E's."""

    def __init__(self, *room, shear=1.0, **kw):
        super().__init__(*room, **kw)
        self.shear, self.p_hold = float(shear), ti.field(ti.f32, self.cap[2])

    @ti.func
    def pair_update(self, p, a, b):
        out, none = ti.cast(0.0, ti.f64), ti.cast(0.0, ti.f64)
        if self.p_allow[p] < 0.5 * E.NO_CONTACT:
            ia, ib = 1.0 / ti.cast(self.b_m[a], ti.f64), 1.0 / ti.cast(self.b_m[b], ti.f64)
            w = ia + ib
            n, hold, before = ti.cast(self.p_n[p], ti.f64), ti.cast(self.p_hold[p], ti.f64), self.p_lam[p]
            rel = self.b_v[a] - self.b_v[b]
            lam = ti.max(none, before + (rel.dot(n) - ti.cast(self.p_allow[p], ti.f64)) / w)       # push, as in E
            if hold > 0.0 and lam == 0.0:
                lam = ti.max(-hold, ti.min(none, before + rel.dot(n) / w))                         # pull: what it takes to stay together, no more than the tie bears
            dj = (lam - before) * n
            self.p_lam[p] = lam
            if self.p_mu[p] > 0.0 or hold > 0.0:
                rel -= w * dj
                tau = self.p_tau[p] + (rel - rel.dot(n) * n) / w
                bound, size = ti.cast(self.p_mu[p], ti.f64) * ti.max(none, lam) + self.shear * hold, tau.norm()
                if size > bound:
                    tau *= bound / size
                dj += tau - self.p_tau[p]
                self.p_tau[p] = tau
            self.b_v[a] -= ia * dj
            self.b_v[b] += ib * dj
            out = dj.norm() * ti.max(ia, ib)
        return out


# ---------------------------------------------------------------------------
# 2. The engine
# ---------------------------------------------------------------------------

@ti.data_oriented
class ReleaseEngine(S.ShearEngine):
    """S's engine (S.ShearEngine without friction at the walls is E's) with the stress inside and, if bonds are given, ties between surface points and grains.
    bonds: what bonds_of_state gives.  program: only kept for the record."""
    _SUMS = S.ShearEngine._SUMS + ("a_bond",)
    _allowances_before, _write_back_before = E.Engine._allowances, S.ShearEngine._write_back

    def __init__(self, bed, *rules, bonds=None, program=None, **more):
        self.bonds, self.release_program, self.bonded = bonds, program, bonds is not None
        self.a_bond, nm = ti.field(ti.f64, ()), len(bed.materials)
        self.m_stress, self.m_there = ti.Vector.field(6, ti.f64, nm), ti.field(ti.f64, nm)
        nodes = S.WallNodes
        if self.bonded:
            if not len(bonds["to"]) == len(bed.mx):
                raise ValueError("bonds: one entry for every surface point of the bed")
            if "local_gap" not in (more.get("touch_rule"), *rules[1:2]):
                raise ValueError("bonds go with touch_rule 'local_gap': the surface points carry them")
            n, nodes = len(bed.mx), functools.partial(BondNodes, shear=bonds["shear"])
            self.bd_to, self.bd_force, self.bd_open, self.bd_limit = ti.field(ti.i32, n), ti.field(ti.f32, n), ti.field(ti.f32, n), ti.field(ti.f32, n)
        with names_in(S, WallNodes=nodes):
            super().__init__(bed, *rules, **more)

    def _begin(self):
        super()._begin()
        if self.bonded:
            to, um = np.asarray(self.bonds["to"], dtype=np.int32), self.bed.lx_um
            self.bd_to.from_numpy(to)
            self.bd_force.from_numpy((np.asarray(self.bonds["area_um2"]) * np.asarray(self.bonds["strength_gpa"]) / um ** 2).astype(np.float32))
            self.bd_limit.from_numpy(np.minimum(np.asarray(self.bonds["opening_um"], float) / um, NEVER).astype(np.float32))
            self.bd_open.fill(0.0)
            am = np.array([m.name == "AM" for m in self.bed.materials])[self.bed.body_material]
            self._kind = 2 - am[self.bed.mbody].astype(int) - np.where(to >= 0, am[np.maximum(to, 0)], False).astype(int)
            self._ends = bool(np.any((to >= 0) & (self.bd_limit.to_numpy() < 0.5 * NEVER)))

    # --- ties -----------------------------------------------------------------------------------------------------------------
    @ti.func
    def _pair_of(self, q, f, g):
        """(place in the list of pairs, first body, second body) of two colours at node q; the first number is -1 where they do not meet."""
        b0, nb, s, t = self.ns.q_b0[q], self.ns.q_nb[q], -1, -1
        for c in range(nb):
            h = self.ns.b_colour[b0 + c]
            if h == f:
                s = c
            if h == g:
                t = c
        i, j, p = ti.min(s, t), ti.max(s, t), -1
        if i >= 0 and i < j:
            p = self.ns.q_p0[q] + i * nb - i * (i + 1) // 2 + j - i - 1
        return p, b0 + i, b0 + j

    def _allowances(self, lid_cells):
        self._allowances_before(lid_cells)
        if self.bonded:
            self._tie_pairs()

    @ti.kernel
    def _tie_pairs(self):
        """What the ties of every pair at every node bear in this step.  Both sides of a contact are tied: each counts half.  A surface point hands its share to those of its nodes at which
        the two grains meet: nowhere else could it pull."""
        ti.loop_config(serialize=self.serial)
        for p in range(self.ns.n_p[None]):
            self.ns.p_hold[p] = 0.0
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            to = self.bd_to[m]
            if to >= 0:
                base, fx, w = self._stencil(self.mx[m] * self.inv_dx)
                f, g, there = self.b_colour[self.mbody[m]], self.b_colour[to], ti.cast(0.0, ti.f32)
                for turn in range(2):
                    for o in range(27):
                        i, j, k = o // 9, (o // 3) % 3, o % 3
                        n = self._node(base, i, j, k)
                        q = self.node_q[n[0], n[1], n[2]]
                        if q >= 0:
                            p, a, b = self._pair_of(q, f, g)
                            if p >= 0:
                                if self.ns.p_allow[p] < 0.5 * E.NO_CONTACT:
                                    if turn == 0:
                                        there += w[i, 0] * w[j, 1] * w[k, 2]
                                    else:
                                        self.ns.p_hold[p] += 0.5 * w[i, 0] * w[j, 1] * w[k, 2] / there * self.bd_force[m] * self.dt

    def _write_back(self, v_lid):
        if self.bonded:
            self._book_ties()
            if self._ends:
                self._open_ties()
        self._write_back_before(v_lid)

    @ti.kernel
    def _book_ties(self):
        """Work of the pairs that pull or hold without pressure (E books only those that push)."""
        ti.loop_config(serialize=self.serial)
        for q in range(self.ns.n_q[None]):
            b0, p = self.ns.q_b0[q], self.ns.q_p0[q]
            for a in range(b0, b0 + self.ns.q_nb[q]):
                for b in range(a + 1, b0 + self.ns.q_nb[q]):
                    if self.ns.p_hold[p] > 0.0 and self.ns.p_lam[p] <= 0.0:
                        self.a_bond[None] += (self.ns.p_lam[p] * ti.cast(self.ns.p_n[p], ti.f64) + self.ns.p_tau[p]).dot(self.ns.b_v[a] - self.ns.b_v[b])
                    p += 1

    @ti.kernel
    def _open_ties(self):
        """How far the two sides of a tie have moved apart or slid; beyond its limit, or out of reach of the other grain, it lets go."""
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mark):
            to = self.bd_to[m]
            if to >= 0 and self.bd_limit[m] < 0.5 * NEVER:
                base, fx, w = self._stencil(self.mx[m] * self.inv_dx)
                f, g = self.b_colour[self.mbody[m]], self.b_colour[to]
                rate, there = ti.cast(0.0, ti.f64), ti.cast(0.0, ti.f64)
                for o in range(27):
                    i, j, k = o // 9, (o // 3) % 3, o % 3
                    n = self._node(base, i, j, k)
                    q = self.node_q[n[0], n[1], n[2]]
                    if q >= 0:
                        p, a, b = self._pair_of(q, f, g)
                        if p >= 0:
                            if self.ns.p_allow[p] < 0.5 * E.NO_CONTACT:
                                wt = ti.cast(w[i, 0] * w[j, 1] * w[k, 2], ti.f64)
                                normal, rel = ti.cast(self.ns.p_n[p], ti.f64), self.ns.b_v[a] - self.ns.b_v[b]
                                along = rel.dot(normal)
                                rate += wt * (ti.max(-along, 0.0) + (rel - along * normal).norm())
                                there += wt
                if there > 0.0:
                    self.bd_open[m] += ti.cast(rate / there * self.dt, ti.f32)
                if there <= 0.0 or self.bd_open[m] > self.bd_limit[m]:
                    self.bd_to[m] = -1

    def ties_left(self):
        """Tied area (um2) by kind of contact, mean of the two sides."""
        left = self.bd_to.to_numpy() >= 0
        return (0.5 * np.bincount(self._kind[left], np.asarray(self.bonds["area_um2"])[left], 3)).tolist()

    # --- records --------------------------------------------------------------------------------------------------------------
    def frame(self):
        out = super().frame()
        if self.bonded:
            out.update(d_bond=self.a_bond[None], bonds_um2=self.ties_left())
            out["remainder"] -= out["d_bond"]
        return out

    @ti.kernel
    def _stress_sums(self, low: ti.f64, high: ti.f64):
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mat):
            self.m_stress[m], self.m_there[m] = ti.Vector([0.0, 0.0, 0.0, 0.0, 0.0, 0.0], ti.f64), 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            if ti.abs(ti.cast(self.x[p][2], ti.f64) - 0.5 * (low + high)) <= 0.25 * (high - low):
                b = self.body[p]
                m, vol = self.colour_mat[self.b_colour[b]], ti.cast(self.b_vol[b], ti.f64)
                F = ti.cast(self.F[p], ti.f64) + ti.Matrix.identity(ti.f64, 3)
                U, sig, V = ti.svd(ti.cast(F, ti.f32))
                e = ti.Vector([ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)), ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)), ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3))])
                t = 2.0 * self.b_mu[b] * e + self.b_lam[b] * (e[0] + e[1] + e[2])
                tau = U @ ti.Matrix([[t[0], 0.0, 0.0], [0.0, t[1], 0.0], [0.0, 0.0, t[2]]]) @ U.transpose()
                self.m_stress[m] -= vol * ti.cast(ti.Vector([tau[0, 0], tau[1, 1], tau[2, 2], tau[1, 2], tau[0, 2], tau[0, 1]]), ti.f64)
                self.m_there[m] += vol * F.determinant()

    def readings(self):
        low, high = self.span()
        self._stress_sums(low, high)
        slab = 0.5 * self.ly * max(high - low, self.dx)
        return dict(super().readings(), stress_inside_gpa=(self.m_stress.to_numpy() / slab).tolist(), solid_inside=(self.m_there.to_numpy() / slab).tolist())

    # --- state ----------------------------------------------------------------------------------------------------------------
    def state(self):
        out = super().state()
        if self.bonded:
            out.update(bd_to=self.bd_to.to_numpy(), bd_open=self.bd_open.to_numpy())
        return out

    def set_state(self, st):
        super().set_state(st)
        if self.bonded and "bd_to" in st:
            self.bd_to.from_numpy(np.asarray(st["bd_to"], dtype=np.int32))
            self.bd_open.from_numpy(np.asarray(st["bd_open"], dtype=np.float32))

    def load(self, path, **k):
        """E's, and the ties: from a state inside an opening as they were then; at a state without them those this engine was made with are new."""
        change = super().load(path, **k)
        with np.load(path, allow_pickle=False) as st:
            if self.bonded and "bd_to" in st.files:
                self.bd_to.from_numpy(st["bd_to"])
                self.bd_open.from_numpy(st["bd_open"])
        return change

    def settings(self):
        return dict(super().settings(), release=None if self.release_program is None else asdict(self.release_program), bonds=None if self.bonds is None else self.bonds["told"],
                    release_code_sha256=CODE_SHA256)


# ---------------------------------------------------------------------------
# 3. Which surface points are tied to which grain, and how firmly
# ---------------------------------------------------------------------------

def plane_modulus(a, b):
    """E* of two materials that touch (GPa)."""
    return 1.0 / ((1.0 - a.nu ** 2) / a.e_gpa + (1.0 - b.nu ** 2) / b.e_gpa)


def griffith(energy_j_m2, area_um2, e_star_gpa):
    """(mean stress GPa that pulls a flat round contact of this area off, opening um that then uses up the energy)."""
    w, radius = 1e-3 * energy_j_m2, math.sqrt(area_um2 / math.pi)                    # 1 J/m2 = 1e-3 GPa um
    pull = math.sqrt(8.0 * e_star_gpa * w / (math.pi * radius))
    return pull, w / pull


def bonds_of_state(bed, mx, z_lid, *, energy_j_m2=None, strength_gpa=None, opening_um=math.inf, kinds=("AM-SE", "SE-SE"), shear=1.0, reading=None):
    """The ties of a pressed bed: every surface point that touches another grain in this state (mx, z_lid as in a state of the engine; touching as in suyoung_3d_contact_area.py).
    energy_j_m2: strength and opening of every contact from its own size (a number, or one per kind);  strength_gpa: the same strength for all, with opening_um.  kinds: which contacts
    are tied at all.  reading: what suyoung_3d_contact_area.of_engine says, when it is there already."""
    if (energy_j_m2 is None) == (strength_gpa is None):
        raise ValueError("either energy_j_m2 or strength_gpa")
    if reading is None:
        import suyoung_3d_contact_area as area
        reading = area.of_engine(bed, mx, z_lid)
    balls, points = np.asarray(reading["bodies"]), reading["points"]
    near, who, corner, touching = (np.asarray(points[k]) for k in ("distance_um", "partner", "corner", "touching_um2"))
    mine = np.flatnonzero(np.isin(bed.mbody, balls))                                 # surface points of balls, in the order of the reading
    of = who[corner[np.arange(len(corner)), near[corner].argmin(1)]]                   # a triangle belongs to what its nearest corner is nearest to
    at = np.flatnonzero((touching > 0.0) & (of >= 0))
    same = who[corner[at]] == of[at][:, None]                                         # its area goes to those of its corners that say the same
    part = same * (touching[at] / same.sum(1))[:, None]
    much = np.bincount(corner[at].ravel(), part.ravel(), len(who))
    to = np.where((much > 0.0) & (who >= 0), who, -1)
    size, kind_of = {}, {}
    for q in reading["pairs"]:                                                         # a pair may touch through two sides of the box: together one entry in the engine
        size[q["a"], q["b"]] = size.get((q["a"], q["b"]), 0.0) + q["area_um2"]
        kind_of[q["a"], q["b"]] = q["kind"]
    n, own, tied = len(bed.mx), np.searchsorted(balls, bed.mbody[mine]), np.flatnonzero(to >= 0)
    pairs, back = np.unique(np.sort(np.column_stack([own[tied], to[tied]]), axis=1), axis=0, return_inverse=True)
    firm, wide = np.zeros(len(pairs)), np.full(len(pairs), math.inf)                 # of every pair; 0: not tied
    for i, (a, b) in enumerate(pairs):
        if kind_of[a, b] in kinds:
            if strength_gpa is None:
                w = energy_j_m2[kind_of[a, b]] if isinstance(energy_j_m2, dict) else energy_j_m2
                if w > 0.0:
                    firm[i], wide[i] = griffith(w, size[a, b], plane_modulus(*(bed.materials[bed.body_material[balls[q]]] for q in (a, b))))
            else:
                firm[i], wide[i] = strength_gpa, opening_um
    out = dict(to=np.full(n, -1, np.int32), area_um2=np.zeros(n), strength_gpa=np.zeros(n), opening_um=np.full(n, math.inf))
    use = firm[back.ravel()] > 0.0
    tied, of_pair = tied[use], back.ravel()[use]
    for k, q in (("to", balls[to[tied]]), ("area_um2", much[tied]), ("strength_gpa", firm[of_pair]), ("opening_um", wide[of_pair])):
        out[k][mine[tied]] = q
    h = hashlib.sha256()
    for k in ("to", "area_um2", "strength_gpa", "opening_um"):
        h.update(np.ascontiguousarray(out[k]).tobytes())
    return dict(out, shear=float(shear), told=dict(energy_j_m2=energy_j_m2, strength_gpa=strength_gpa, opening_um=None if math.isinf(opening_um) else opening_um, kinds=list(kinds),
                                                   shear=float(shear), tied_points=int((out["to"] >= 0).sum()), sha256=h.hexdigest()))


# ---------------------------------------------------------------------------
# 4. The lid program and runs on the disk
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class ReleaseProgram:
    """Meaning: head of the file."""
    stops_gpa: tuple = (0.1, 0.03, 0.01, 0.003)
    fold_steps: int = 6000
    rest_steps: int = 6000
    to_free: bool = True
    free_mach: float = 0.0005
    cap_mach: float = 0.0025
    firm: float = 2.5
    mean_frames: int = 20
    softer: float = 0.5
    soft_frames: int = 50

    def __post_init__(self):
        s = tuple(self.stops_gpa)
        if not s or min(s) <= 0.0 or any(b >= a for a, b in zip(s, s[1:])):
            raise ValueError("stops_gpa: at least one load above 0, falling")
        if min(self.fold_steps, self.rest_steps, self.mean_frames, self.soft_frames) < 1 or min(self.free_mach, self.cap_mach, self.firm) <= 0.0 or self.softer < 0.0:
            raise ValueError("fold_steps, rest_steps, mean_frames, soft_frames 1 at least; free_mach, cap_mach and firm above 0; softer not negative")
        object.__setattr__(self, "stops_gpa", s)


class ReleaseSchedule(E.LidSchedule):
    """E's load and hold, then the opening of the head of the file.  wave: wave speed of SE;  unit: so many steps of the engine are one step of fold_steps and rest_steps."""
    OURS = dict(mode=None, stop=0, leg=0, opened=0, load_from=None, wish=None, mean=None, v=0.0, z=None, z_start=None, z_free=None, window=None, stops=())

    def __init__(self, release, wave, unit=1.0, **program):
        super().__init__(**program)
        self.r, self.wave, self.fold, self.rest = release, wave, max(1, round(release.fold_steps * unit)), max(1, round(release.rest_steps * unit))
        if release.stops_gpa[0] >= self.p["target_gpa"]:
            raise E.Refused(f"RELEASE_GOES_DOWN: the first stop ({release.stops_gpa[0]:g} GPa) has to be below the target ({self.p['target_gpa']:g})")
        self.s.update(self.OURS, stops=[])

    opening = property(lambda self: self.s["phase"] == "unload" and self.s["mode"] in ("go", "rest"))

    @property
    def status(self):
        if self.p["stop_after"] == "unload" and self.s["phase"] == "unload" and str(self.s["ended"]).startswith("stop"):      # a stop on the way is not the end of a phase
            if self.s["mode"] == "over":
                return "OK"
            return f"LID_NOT_FREE: after {self.s['unload']} opening steps" if self.s["unload"] >= self.p["max_unload_steps"] else None
        return super().status

    def _open(self):
        self.s.update(self.OURS, stops=[], mode="go", load_from=self.s["p_last"], wish=self.s["p_last"], mean=self.s["p_last"], z=self.s["z"])

    def _speed(self):
        s, p, r = self.s, self.p, self.r
        if s["mode"] == "free":
            return s["v"] + (r.free_mach * self.wave - s["v"]) / r.soft_frames
        want = r.firm * (s["mean"] - s["wish"]) / self.wave * (p["target_gpa"] / s["wish"]) ** r.softer      # density 1: density x wave speed = the wave speed
        return min(max(want, -r.cap_mach * self.wave), r.cap_mach * self.wave)

    def plan(self):
        if self.s["phase"] != "unload":
            return super().plan()
        return (self.p["substeps"] if self.opening else super().plan()[0]), self._speed()

    def move(self, z, v):
        if self.s["phase"] == "unload" and self.s["z_start"] is None:
            self.s.update(z_start=float(z), z=float(z))
        return super().move(z, v)

    def update(self, z, p_mean, p_max):
        s, r = self.s, self.r
        if not self.opening:
            v = self._speed() if s["phase"] == "unload" else 0.0
            super().update(z, p_mean, p_max)
            if v:
                s["v"] = v
                if p_mean > self.p["detach_gpa"]:
                    s["z_free"] = float(z)
            elif s["phase"] == "unload":
                self._open()
            return
        (n, s["v"]), before, stop = self.plan(), s["z"], r.stops_gpa[s["stop"]]
        s.update(leg=s["leg"] + n, opened=s["opened"] + n, mean=s["mean"] + (float(p_mean) - s["mean"]) / r.mean_frames, p_last=float(p_mean), z=float(z))
        if s["mode"] == "go":
            s["wish"] = max(stop, s["load_from"] * math.exp(-s["leg"] / self.fold))
            if s["wish"] <= stop:
                s.update(mode="rest", leg=0, window=None)
            return
        if 2 * (s["leg"] - n) >= self.rest:                                                # the second half of the rest is read
            w = s["window"] or dict(z=before, steps=0, load=0.0, low=math.inf, high=-math.inf)
            s["window"] = dict(w, steps=w["steps"] + n, load=w["load"] + n * float(p_mean), low=min(w["low"], float(p_mean)), high=max(w["high"], float(p_mean)))
        if s["leg"] >= self.rest and s["window"]:
            w = s["window"]
            s["stops"] = s["stops"] + [dict(asked_gpa=stop, p_mean_gpa=w["load"] / w["steps"], p_low_gpa=w["low"], p_high_gpa=w["high"], height=s["z"] - self.p["z_floor"], drift=s["z"] - w["z"],
                                            opened_steps=s["opened"], read_steps=w["steps"])]
            s.update(ended=f"stop_{s['stop']}", stop=s["stop"] + 1, leg=0, load_from=stop, window=None)
            s["mode"] = "go" if s["stop"] < len(r.stops_gpa) else "free" if r.to_free else "over"

    def restore(self, s):
        """From a state inside an opening of this program, or from the end of the hold of any program: that hold is over, whatever its length was."""
        if s.get("mode") is None:
            if s["phase"] == "unload" and s["unload"] == 0:
                self.s.update({k: q for k, q in s.items() if k in self.s and k not in self.OURS})
                self._open()
            else:
                super().restore({**self.OURS, "stops": [], **{k: q for k, q in s.items() if k in self.s}})
            return
        if list(s["stops"]) and [q["asked_gpa"] for q in s["stops"]] != list(self.r.stops_gpa[: len(s["stops"])]):
            raise E.Refused("STOP_IS_OVER: the stops that are over in the state are not those asked for now")
        self.s = dict(s)

    def report(self):
        um = lambda z: None if z is None else z * self.um
        s, start = self.s, None if self.s["z_start"] is None else self.s["z_start"] - self.p["z_floor"]
        rise = lambda h: None if start is None or h is None else 100.0 * (h / start - 1.0)
        return dict(super().report(), opened_steps=s["opened"], height_start_um=um(start), height_free_um=None if s["z_free"] is None else um(s["z_free"] - self.p["z_floor"]),
                    rise_free_pct=None if s["z_free"] is None else rise(s["z_free"] - self.p["z_floor"]),
                    stops=[dict({k: q[k] for k in q if k not in ("height", "drift")}, height_um=um(q["height"]), drift_um=um(q["drift"]), rise_pct=rise(q["height"])) for q in s["stops"]])

    um = 1.0                        # um per box unit, told by run_bed


class ReleaseFiles(E.RunFiles):
    """Every stop leaves a state of its own."""

    def state(self, sim, sch, program, what, whole=True):
        ended = str(sch.s["ended"])
        if what == "end_unload" and ended.startswith("stop_"):
            what = f"end_stop_{1e3 * sch.r.stops_gpa[int(ended[5:])]:g}MPa"
        super().state(sim, sch, program, what, whole)


def run_bed(bed, out_dir, *, release=None, bonds=None, **kw):
    """S.run_bed (and with it E.run_bed: same files, states, exit codes) with an opening by ReleaseProgram and with ties between grains.  A state whose hold is over: resume=STATE,
    stop_after='unload', allow_change='why': the record of the receipt (changed) then names what is new against that state."""
    if release is not None and isinstance(kw.get("side"), S.PathProgram):
        raise ValueError("press and shear first, then open from the state at the end of stage B")
    now, row_before, shear_lid = {}, E._frame_row, S.ShearSchedule

    class Told(ReleaseSchedule):
        """Notes for the record what the frame at hand was part of (at its end the next leg may begin)."""

        def update(self, *a):
            now.update(mode=self.s["mode"], stop=self.s["stop"], asked_gpa=self.s["wish"])
            super().update(*a)

    def lid(sim, **k):
        if release is None:
            return shear_lid(sim, **k)
        steps = S.clock(sim.bed, platen_mach=kw["platen_mach"], hold_steps=100000)["hold_steps_eff"]
        sch = Told(release, wave=k["v_wall"] / kw["platen_mach"], unit=steps / 100000, **k)
        sch.um = sim.bed.lx_um
        return sch

    def row(bed, sim, sch, fr, phase, v):
        return dict(row_before(bed, sim, sch, fr, phase, v), **(now if release is not None and phase == "unload" else {}))
    with names_in(S, ShearEngine=functools.partial(ReleaseEngine, bonds=bonds, program=release), ShearSchedule=lid), \
            names_in(E, _frame_row=row, RunFiles=ReleaseFiles if release is not None else E.RunFiles):
        return S.run_bed(bed, out_dir, **kw)


def stops_of(frames, height_start_um=None):
    """Means over the second half of the rest at every stop, from the frames of a run: loads, height, and the stress in each material.  height_start_um: what the rise is counted from
    (default: the lid before the opening, from the last frame of the hold if it is there)."""
    out = []
    held = [q for q in frames if q["phase"] == "hold"]
    start = height_start_um if height_start_um is not None else held[-1]["lid_height_um"] if held else None
    for i in sorted({q["stop"] for q in frames if q.get("mode") == "rest"}):
        rest = [q for q in frames if q.get("mode") == "rest" and q["stop"] == i]
        at = rest[(len(rest) + 1) // 2:]                                                      # the frames that the lid program read
        mean = lambda k: np.mean([q[k] for q in at], axis=0)
        stress, solid = mean("stress_inside_gpa"), mean("solid_inside")
        inside = stress / np.where(solid > 0, solid, np.nan)[:, None]
        out.append(dict(asked_gpa=at[-1]["asked_gpa"], frames=len(at), lid_gpa=float(mean("p_lid_gpa")), floor_gpa=float(mean("p_floor_gpa")), inside_gpa=float(mean("p_inside_gpa")),
                        height_um=float(mean("lid_height_um")), rise_pct=None if start is None else 100.0 * (float(mean("lid_height_um")) / start - 1.0), solid_fraction=float(mean("solid_fraction")),
                        side_gpa=float(stress[:, :2].sum() / 2), axial_in=inside[:, 2].tolist(), side_in=inside[:, :2].mean(1).tolist(),
                        bonds_um2=mean("bonds_um2").tolist() if "bonds_um2" in at[-1] else None))
    return out
