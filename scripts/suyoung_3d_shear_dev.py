#!/usr/bin/env python3
"""Pressing plus shear: floor and lid with Coulomb friction, and a lid that also moves sideways.  DEVELOPMENT_DATA_ONLY, physics_result false.

A layer on scripts/suyoung_3d_engine_v2.py (E below), which is used as it is.  Tests: test_suyoung_3d_shear_dev.py beside this file.  Units and names as in E.

New in the contact step (step 4 of E, the one solve of all bodies and walls of a grid node)
  A wall that pushes a body with the impulse j also gives it a sideways impulse t: against the slip that is left (speed of the body - speed of the wall),
  as large as it takes to end the slip, at most mu x j.  j is this body's own normal impulse at this node; j and t are added up over the sweeps like the
  impulses of the pairs, and walls and pairs are swept together.  The floor is at rest, the lid moves with (v_x, v_y).
  mu_floor, mu_lid: one number per wall for all materials, default 0.  Both 0: the compiled text is that of E, so are the numbers, bit for bit.
  The lid is flat and has no end (the box is periodic sideways): only its speed matters, not its place, and nothing meets a side wall.

What the walls of E cannot do (measured by the tests; it is E's choice of the nodes that a wall holds, not the friction)
  Lid nodes covered in part (share c < 1, only with wall_touch_rule 'none') cannot rub properly: E takes only the part c of the speed away there, so such a node creeps on until it
  carries nothing.  Under a standing lid a block 8 cells high keeps 84 % of its load when the lid is 0.45 cell above a grid plane, 8 % when it is on one, nothing below: and as
  little of a shear stress.  With 'local_gap' every covered node holds.  run_bed and the command line refuse rubbing walls with 'none'.
  A wall holds whole planes of nodes: for shear and for rolling the bed is -0.1 to 1.6 cells higher than floor to lid, depending on where the lid is between two planes.
  The last cell at a wall that sticks hands over only part of the yield stress in shear: at rest 0.92 at the floor and under a lid on a grid plane or above one, 0.75 a quarter
  cell below one, 0.56 at 0.45 cell below (0.97, 0.81, 0.62 with a lid at 0.0025 of the wave speed); finer cells do not help.  Where mu x contact pressure is larger than that,
  the force of the plate is the grid's number, not that of mu.
  A lid that goes sideways fast drives the stress above yield: 0.7 % at 0.0004 of the wave speed, 1.6 % at 0.0025.  A ball that rolls between the plates needs 6 % of its load
  to go on at 6 cells per diameter, 2 to 4 % at 10.

Sideways program of the lid (SideProgram; ShearSchedule adds it to the load - hold - unload of E)
  with_press    while the bed is loaded: sideways speed = with_press x speed downwards
  after         once the target load is there: sideways until way / bed height = after, with after_speed x the lid speed of the loading, the lid kept at its
                height (keep='height') or at the target load by the servo of E (keep='load').  The hold of E follows, without sideways motion.
  angle_deg     direction, from x towards y
  Damping (E: every grid speed / (1 + c) in each step) would be a brake on a bed that moves with the lid: it is off in every step in which a rubbing lid moves sideways.

Records of a frame, besides those of E
  shear_lid_gpa, shear_floor_gpa   force of the lid, of the floor, ON THE BED / box area, [x, y], mean over the frame.  At rest the two add up to zero.
  slipping_lid, slipping_floor     part of the wall's normal load on nodes where friction is at its limit (0: the wall holds everywhere, 1: it slides everywhere)
  side_v, side_travel_um           lid: sideways speed in the last step, way since the start, [x, y]
  bed_shear                        shear the bed itself has gone through since the start, [x, y]: slope of the straight line through sideways speed over height of all its points,
                                   added up over the frames.  Rolling grains count, sliding at the plates does not: compare it with way / height
  layers_vx, layers_vy             sideways speed of the solid at the end of the frame in 8 layers of equal height, floor to lid (null: nothing there)
  w_side                           work the lid does by moving sideways        d_rub: lost by rubbing at floor and lid        (both since the start)
      w_lid + w_side + w_body = change of (e_kinetic + e_elastic) + d_plastic + d_friction + d_slip + d_stop + d_damping + d_rub + remainder

Command line: RUN with every option of E, and --mu-floor --mu-lid --shear-with-press --shear-after --shear-after-speed --shear-keep --shear-angle.
The engine is looked for beside this file, in a folder 'scripts' above it, and in $SUYOUNG_SCRIPTS.  Memory: 32 bytes more for every body in the lists of nodes.
Run on one CPU thread only so far; several threads and a card (arch 'cuda') are untested.
"""
import argparse
from contextlib import contextmanager
from dataclasses import asdict, dataclass
import functools
import math
import os
from pathlib import Path
import sys

import numpy as np
import taichi as ti


def _engine_folder():
    here = Path(__file__).resolve().parent
    for d in (here, *(q / "scripts" for q in (here, *here.parents)), Path(os.environ.get("SUYOUNG_SCRIPTS", "."))):
        if (d / "suyoung_3d_engine_v2.py").is_file():
            return str(d)
    raise ImportError("suyoung_3d_engine_v2.py not found: set SUYOUNG_SCRIPTS")


if _engine_folder() not in sys.path:
    sys.path.insert(0, _engine_folder())
import suyoung_3d_engine_v2 as E  # noqa: E402

CODE_SHA256 = E._text_as_loaded(__file__)
ENGINE_RUN_BED = E.run_bed
KEEP = ("load", "height")
SIDE_SUMS = ("a_side", "a_rub")
SIDE_FRAME = ("f_lid_x", "f_lid_y", "f_floor_x", "f_floor_y", "f_lid_slipping", "f_floor_slipping")
LAYERS = 8                      # for the sideways speeds


@contextmanager
def names_in_engine(**new):
    """E's own code calls its classes by name: inside this block it finds ours.  The file is not touched, the names are put back."""
    before = {k: getattr(E, k) for k in new}
    try:
        for k, q in new.items():
            setattr(E, k, q)
        yield
    finally:
        for k, q in before.items():
            setattr(E, k, q)


# ---------------------------------------------------------------------------
# 1. A grid node with rubbing walls
# ---------------------------------------------------------------------------

@ti.data_oriented
class WallNodes(E.NodeSystem):
    """E's node solver plus friction at floor and lid.  Lines with '# +' are new, the rest of wall_update and solve is E's text."""

    def __init__(self, *room, mu_floor=0.0, mu_lid=0.0, **kw):
        super().__init__(*room, **kw)
        self.mu_floor, self.mu_lid = float(mu_floor), float(mu_lid)
        self.rough = self.mu_floor > 0.0 or self.mu_lid > 0.0
        n, vec = self.cap[1] if self.rough else 1, lambda shape: ti.Vector.field(2, ti.f64, shape)
        self.b_tfloor, self.b_tlid = vec(n), vec(n)                                # sideways impulse of floor / lid on the body
        self.side = vec(())                                                        # sideways speed of the lid
        self.s_tfloor, self.s_tlid = vec(()), vec(())                              # sums over the nodes of one solve
        self.s_side, self.s_rub, self.s_floor_slips, self.s_lid_slips = (ti.field(ti.f64, ()) for _ in range(4))

    @ti.func
    def rub(self, b, m, t: ti.template(), bound, v_wall):
        """Friction of one wall on body b, t: its impulse so far.  Returns the change of the body's speed."""
        v = ti.Vector([self.b_v[b][0], self.b_v[b][1]])
        want = t[b] + m * (v_wall - v)                                             # this much would end the slip
        size = want.norm()
        if size > bound:
            want *= bound / size
        dv = (want - t[b]) / m
        t[b] = want
        self.b_v[b][0] += dv[0]
        self.b_v[b][1] += dv[1]
        return dv.norm()

    @ti.func
    def wall_update(self, b, floor, share, v_lid):
        m = ti.cast(self.b_m[b], ti.f64)
        out = ti.cast(0.0, ti.f64)
        if floor == 1:
            j = ti.max(ti.cast(0.0, ti.f64), self.b_floor[b] - m * (self.b_v[b][2] + ti.cast(self.b_gfloor[b], ti.f64)))
            dv = (j - self.b_floor[b]) / m
            self.b_floor[b] = j
            self.b_v[b][2] += dv
            out = ti.abs(dv)
            if ti.static(self.mu_floor > 0.0):                                     # +
                out = ti.max(out, self.rub(b, m, self.b_tfloor, ti.f64(self.mu_floor) * j, ti.Vector([0.0, 0.0], ti.f64)))
        if share > 0.0:
            free = self.b_v[b][2] + self.b_lid[b] / m                              # speed without the lid impulse
            j = ti.max(ti.cast(0.0, ti.f64), share * m * (free - v_lid - ti.cast(self.b_glid[b], ti.f64)))
            dv = (self.b_lid[b] - j) / m
            self.b_lid[b] = j
            self.b_v[b][2] += dv
            out = ti.max(out, ti.abs(dv))
            if ti.static(self.mu_lid > 0.0):                                       # +
                out = ti.max(out, self.rub(b, m, self.b_tlid, ti.f64(self.mu_lid) * j, self.side[None]))
        return out

    @ti.kernel
    def solve(self, v_lid: ti.f64):
        self.s_friction[None], self.s_slip[None], self.s_stop[None] = 0.0, 0.0, 0.0
        self.s_lid[None], self.s_floor[None], self.s_sweeps[None], self.s_worst[None] = 0.0, 0.0, 0.0, 0.0
        self.s_unsolved[None], self.s_iterated[None] = 0, 0
        if ti.static(self.rough):                                                  # +
            self.s_tfloor[None], self.s_tlid[None] = ti.Vector([0.0, 0.0], ti.f64), ti.Vector([0.0, 0.0], ti.f64)
            self.s_side[None], self.s_rub[None], self.s_floor_slips[None], self.s_lid_slips[None] = 0.0, 0.0, 0.0, 0.0
        ti.loop_config(serialize=self.serial)
        for q in range(self.n_q[None]):
            b0, p0 = self.q_b0[q], self.q_p0[q]
            b1 = b0 + self.q_nb[q]
            floor, share = self.q_floor[q], ti.cast(self.q_lid[q], ti.f64)
            scale = ti.cast(1e-30, ti.f64)
            if share > 0.0:
                scale = ti.max(scale, ti.abs(v_lid))
                if ti.static(self.mu_lid > 0.0):                                   # +
                    scale = ti.max(scale, self.side[None].norm())
            for b in range(b0, b1):
                scale = ti.max(scale, self.b_v[b].norm())
                if ti.static(self.rough):                                          # +
                    self.b_tfloor[b], self.b_tlid[b] = ti.Vector([0.0, 0.0], ti.f64), ti.Vector([0.0, 0.0], ti.f64)
            closed_form = b1 - b0 == 1 or (b1 - b0 == 2 and floor == 0 and share == 0.0)
            if ti.static(self.rough):                                              # + one body between two rubbing walls takes sweeps
                closed_form = closed_form and not (floor == 1 and share > 0.0)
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
                if ti.static(self.rough):                                          # +
                    self.book_walls(a)

    @ti.func
    def book_walls(self, a):
        """Work of the sideways impulses: impulse x wall speed goes in, impulse x slip after the step is lost (as E books the friction of a pair)."""
        tf, tl, v, w = self.b_tfloor[a], self.b_tlid[a], ti.Vector([self.b_v[a][0], self.b_v[a][1]]), self.side[None]
        self.s_tfloor[None] += tf
        self.s_tlid[None] += tl
        self.s_side[None] += tl.dot(w)
        self.s_rub[None] += tl.dot(w - v) - tf.dot(v)
        if self.b_floor[a] > 0.0 and tf.norm() >= (1.0 - 1e-6) * ti.f64(self.mu_floor) * self.b_floor[a]:
            self.s_floor_slips[None] += self.b_floor[a]
        if self.b_lid[a] > 0.0 and tl.norm() >= (1.0 - 1e-6) * ti.f64(self.mu_lid) * self.b_lid[a]:
            self.s_lid_slips[None] += self.b_lid[a]
        if ti.static(self.book_stops):
            self.s_stop[None] += 0.5 * (tf + tl).dot(v - ti.cast(ti.Vector([self.b_old[a][0], self.b_old[a][1]]), ti.f64))

    def get(self):
        """For the tests, as in E, with the sideways impulses of the walls."""
        out = super().get()
        if self.rough:
            b0, tf, tl = self.q_b0.to_numpy(), self.b_tfloor.to_numpy(), self.b_tlid.to_numpy()
            for i, d in enumerate(out):
                s = b0[i] + np.argsort(self._order[i][0])
                d.update(rub_floor=tf[s], rub_lid=tl[s])
        return out


# ---------------------------------------------------------------------------
# 2. The engine
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SideProgram:
    """Meaning: head of the file."""
    with_press: float = 0.0
    after: float = 0.0
    after_speed: float = 1.0
    keep: str = "load"
    angle_deg: float = 0.0

    def __post_init__(self):
        if self.keep not in KEEP:
            raise ValueError(f"keep: {KEEP}")
        if not all(math.isfinite(q) for q in (self.with_press, self.after, self.after_speed, self.angle_deg)) or min(self.with_press, self.after) < 0.0 or self.after_speed <= 0.0:
            raise ValueError("with_press and after are not negative, after_speed is above 0 (the direction is angle_deg)")

    @property
    def direction(self):
        q, r = divmod(self.angle_deg, 90.0)
        return ((1.0, 0.0), (0.0, 1.0), (-1.0, 0.0), (0.0, -1.0))[int(q) % 4] if r == 0.0 else (math.cos(math.radians(self.angle_deg)), math.sin(math.radians(self.angle_deg)))


@ti.data_oriented
class ShearEngine(E.Engine):
    """E's engine with rubbing walls.  side_v = (v_x, v_y) of the lid holds for the next steps: set it between two calls of run, or let ShearSchedule set it.
    side: the SideProgram, here only kept for the record (settings); the engine itself moves the lid with side_v."""
    _SUMS = E.Engine._SUMS + SIDE_SUMS
    _OF_FRAME = E.Engine._OF_FRAME + SIDE_FRAME

    def __init__(self, bed, *rules, mu_floor=0.0, mu_lid=0.0, side=None, **more):
        if not (0.0 <= mu_floor < math.inf and 0.0 <= mu_lid < math.inf):
            raise ValueError("friction coefficients of the walls are not negative")
        if "legacy_pairwise" in (more.get("contact_rule"), *rules[:1]):
            raise ValueError("the old rule has no friction at the walls")
        self.mu_floor, self.mu_lid, self.side_program = float(mu_floor), float(mu_lid), side or SideProgram()
        self.rough, self.side_v, self._side_told = max(self.mu_floor, self.mu_lid) > 0.0, (0.0, 0.0), None
        self.side_travel, self.bed_shear, self.shear_rate = np.zeros(2), np.zeros(2), np.zeros(2)
        for k in SIDE_SUMS + SIDE_FRAME:
            setattr(self, k, ti.field(ti.f64, ()))
        self.l_m, self.l_v, self.l_sum = ti.field(ti.f64, LAYERS), ti.Vector.field(2, ti.f64, LAYERS), ti.Vector.field(7, ti.f64, ())
        with names_in_engine(NodeSystem=functools.partial(WallNodes, mu_floor=self.mu_floor, mu_lid=self.mu_lid)):
            super().__init__(bed, *rules, **more)

    def substep(self, lid_v):
        side, damping = (float(self.side_v[0]), float(self.side_v[1])), self.damping
        if side != self._side_told:
            self.ns.side[None] = self._side_told = side
        self.damping = 0.0 if self.rough and any(side) else damping
        try:
            super().substep(lid_v)
        finally:
            self.damping = damping
        if self.rough:
            self._book_side()
        if any(side):
            self.side_travel = self.side_travel + np.array(side) * self.dt

    @ti.kernel
    def _book_side(self):
        self.f_lid_x[None] += self.ns.s_tlid[None][0]
        self.f_lid_y[None] += self.ns.s_tlid[None][1]
        self.f_floor_x[None] += self.ns.s_tfloor[None][0]
        self.f_floor_y[None] += self.ns.s_tfloor[None][1]
        self.f_lid_slipping[None] += self.ns.s_lid_slips[None]
        self.f_floor_slipping[None] += self.ns.s_floor_slips[None]
        self.a_side[None] += self.ns.s_side[None]
        self.a_rub[None] += self.ns.s_rub[None]

    @ti.kernel
    def _layers(self, z_floor: ti.f64, z_lid: ti.f64):
        """Mass and sideways momentum of the points in layers, and the sums for the line through speed over height (0 floor, 1 lid)."""
        ti.loop_config(serialize=self.serial)
        for n in range(LAYERS):
            self.l_m[n], self.l_v[n] = 0.0, ti.Vector([0.0, 0.0], ti.f64)
        self.l_sum[None] = ti.Vector([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], ti.f64)
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            m, z = ti.cast(self.b_mass[self.body[p]], ti.f64), (ti.cast(self.x[p][2], ti.f64) - z_floor) / (z_lid - z_floor)
            v = ti.cast(ti.Vector([self.v[p][0], self.v[p][1]]), ti.f64)
            n = ti.max(0, ti.min(LAYERS - 1, ti.cast(ti.floor(z * LAYERS), ti.i32)))
            self.l_m[n] += m
            self.l_v[n] += m * v
            self.l_sum[None] += m * ti.Vector([1.0, z, z * z, v[0], v[1], z * v[0], z * v[1]], ti.f64)

    def _side_motion(self):
        """Speeds of the layers; the shear of the bed goes on by the mean of its rate now and at the last frame."""
        height = self.z_lid - self.bed.z_floor
        self._layers(self.bed.z_floor, self.z_lid)
        m, z, zz, vx, vy, zx, zy = self.l_sum.to_numpy()
        rate = np.array([m * zx - z * vx, m * zy - z * vy]) / max(m * zz - z * z, 1e-300) / height
        self.bed_shear = self.bed_shear + 0.5 * (self.shear_rate + rate) * self.frame_steps * self.dt
        self.shear_rate, mass = rate, self.l_m.to_numpy()[:, None]
        return np.where(mass > 0.0, self.l_v.to_numpy() / np.maximum(mass, 1e-300), np.nan)

    def _frame_zero(self):
        for k in SIDE_FRAME:
            getattr(self, k)[None] = 0.0
        super()._frame_zero()

    def frame(self):
        to_gpa = 1.0 / (max(1, self.frame_steps) * self.dt * self.ly)
        q, layers = {k: getattr(self, k)[None] for k in SIDE_FRAME + ("f_lid", "f_floor")}, self._side_motion()
        out = super().frame()
        out.update(shear_lid_gpa=np.array([q["f_lid_x"], q["f_lid_y"]]) * to_gpa, shear_floor_gpa=np.array([q["f_floor_x"], q["f_floor_y"]]) * to_gpa,
                   slipping_lid=q["f_lid_slipping"] / max(q["f_lid"], 1e-300), slipping_floor=q["f_floor_slipping"] / max(q["f_floor"], 1e-300),
                   side_v=np.array(self.side_v, dtype=float), side_travel_um=self.side_travel * self.bed.lx_um, w_side=self.a_side[None], d_rub=self.a_rub[None],
                   bed_shear=self.bed_shear.copy(), layers_vx=layers[:, 0].tolist(), layers_vy=layers[:, 1].tolist())
        out["remainder"] += out["w_side"] - out["d_rub"]
        return out

    def state(self):
        out = super().state()
        out["host"] = np.concatenate([out["host"], self.side_travel, self.bed_shear, self.shear_rate])
        return out

    def set_state(self, st):
        super().set_state(st)
        for k in self._SUMS[len(st["sums"]):] + self._OF_FRAME[len(st["frame"]) - 1:]:      # a state of E itself: nothing sideways so far
            getattr(self, k)[None] = 0.0
        ours = np.zeros(6)
        ours[: len(st["host"]) - 5] = st["host"][5:]
        self.side_travel, self.bed_shear, self.shear_rate = ours[:2], ours[2:4], ours[4:]

    def settings(self):
        return dict(super().settings(), mu_floor=self.mu_floor, mu_lid=self.mu_lid, side=asdict(self.side_program), shear_code_sha256=CODE_SHA256)


# ---------------------------------------------------------------------------
# 3. The lid program and runs on the disk
# ---------------------------------------------------------------------------

class ShearSchedule(E.LidSchedule):
    """E's load -> hold -> unload.  The shear after the target is done at the beginning of the phase 'hold'; its steps do not count as hold."""

    def __init__(self, sim, **program):
        super().__init__(**program)
        self.sim, self.side, self.v_side = sim, sim.side_program, sim.side_program.after_speed * self.p["v_wall"]
        if self.side.after > 0.0 and (self.p["hold_steps"] < 1 or self.p["stop_after"] == "load"):
            raise E.Refused("SHEAR_AFTER_NEEDS_HOLD: the shear after the target is done in the phase 'hold' (hold_steps 1 at least)")
        self.s.update(way=0.0, z=self.p["z_lid0"], sheared=self.side.after == 0.0)

    shearing = property(lambda self: self.s["phase"] == "hold" and not self.s["sheared"])

    def _left(self):
        return self.side.after * (self.s["z"] - self.p["z_floor"]) - self.s["way"]

    def plan(self):
        if not self.shearing:
            return super().plan()
        n = min(self.p["substeps"], max(1, math.ceil(self._left() / (self.v_side * self.p["dt"]) - 1e-6)))
        return n, 0.0 if self.side.keep == "height" else E.old.compute_two_stage_servo_velocity(self.s["p_last"], self.p["target_gpa"], self.v_slow, self.p["servo_kp"])

    def move(self, z, v):
        new = super().move(z, v)
        speed = self.v_side if self.shearing else self.side.with_press * max(0.0, (z - new) / self.p["dt"]) if self.phase == "load" else 0.0
        self.sim.side_v = (speed * self.side.direction[0], speed * self.side.direction[1])
        return new

    def update(self, z, p_mean, p_max):
        if not self.shearing:
            self.s["z"] = float(z)
            return super().update(z, p_mean, p_max)
        way = self.plan()[0] * self.p["dt"] * self.v_side
        self.s.update(z=float(z), p_last=float(p_mean), way=self.s["way"] + way)
        self.s["sheared"] = self._left() <= 1e-6 * self.v_side * self.p["dt"]

    def restore(self, s):
        """Also from a state of E, and from a bed that was pressed and held before and is now to be sheared."""
        super().restore({"way": 0.0, "z": self.p["z_lid0"], **s})
        self.s["sheared"] = self.side.after == 0.0 or self._left() <= 1e-6 * self.v_side * self.p["dt"]
        if not self.s["sheared"] and s["ended"] == "hold" and s["unload"] == 0:
            self.s.update(phase="hold", ended="load", hold=0)

    def report(self):
        return dict(super().report(), shear_after=self.s["way"] / max(self.s["z"] - self.p["z_floor"], self.p["dx"]), sheared=self.s["sheared"])


def run_bed(bed, out_dir, *, mu_floor=0.0, mu_lid=0.0, side=None, **kw):
    """E.run_bed (same files, states, exit codes) with rubbing walls and a sideways program."""
    made = []
    if max(mu_floor, mu_lid) > 0.0 and kw.get("engine_options", {}).get("wall_touch_rule", "none") != "local_gap":
        raise E.Refused("RUBBING_WALLS_NEED_LOCAL_GAP: with wall_touch_rule 'none' the nodes that the lid covers in part let go of the bed (head of the file)")

    def engine(*a, **k):
        made.append(ShearEngine(*a, mu_floor=mu_floor, mu_lid=mu_lid, side=side, **k))
        return made[-1]
    walls = f"Coulomb friction: floor {float(mu_floor):g}, lid {float(mu_lid):g}; sideways program of the lid: {asdict(side or SideProgram())}"
    with names_in_engine(Engine=engine, LidSchedule=lambda **k: ShearSchedule(made[-1], **k), WALLS=walls):
        return ENGINE_RUN_BED(bed, out_dir, **kw)


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False, usage="suyoung_3d_shear_dev.py RUN [options of the engine] [options below]")
    p = SideProgram()
    ap.add_argument("--mu-floor", type=float, default=0.0, help="friction at the floor (default 0)")
    ap.add_argument("--mu-lid", type=float, default=0.0, help="friction at the lid (default 0)")
    ap.add_argument("--shear-with-press", type=float, default=p.with_press, help="while loading: sideways speed / speed downwards (default 0)")
    ap.add_argument("--shear-after", type=float, default=p.after, help="after the target: way / bed height (default 0)")
    ap.add_argument("--shear-after-speed", type=float, default=p.after_speed, help="its speed / lid speed of the loading (default 1)")
    ap.add_argument("--shear-keep", choices=KEEP, default=p.keep, help="what is kept meanwhile (default load)")
    ap.add_argument("--shear-angle", type=float, default=p.angle_deg, help="direction, degrees from x (default 0)")
    argv = sys.argv[1:] if argv is None else list(argv)
    a, rest = ap.parse_known_args(argv)
    if {"-h", "--help"} & set(rest):
        ap.print_help()
    side = SideProgram(a.shear_with_press, a.shear_after, a.shear_after_speed, a.shear_keep, a.shear_angle)
    with names_in_engine(run_bed=functools.partial(run_bed, mu_floor=a.mu_floor, mu_lid=a.mu_lid, side=side)):
        return E.main(rest)


if __name__ == "__main__":
    sys.exit(main())
