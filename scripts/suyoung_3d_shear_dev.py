#!/usr/bin/env python3
"""Pressing plus shear: floor and lid with Coulomb friction, a lid that also moves sideways, thin plates between walls and bed.  DEVELOPMENT_DATA_ONLY, physics_result false.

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
  For the same reason the force on a lid of given height jumps when it passes the middle between two planes: a flat layer of 8 cells, pressed to its height for 300 MPa,
  carries 0.99 of that just below and 0.88 just above.  Pressed by load, as all programs here press, it rests within 0.01 cell of the right height on both sides.
  The last cell at a wall that sticks hands over only part of the yield stress in shear: at rest 0.92 at the floor and under a lid on a grid plane or above one, 0.75 a quarter
  cell below one, 0.56 at 0.45 cell below (0.97, 0.81, 0.62 with a lid at 0.0025 of the wave speed), 0.50 at half a cell; finer cells do not help.  Where mu x contact
  pressure is larger than that, the force of the wall is the grid's number, not that of mu, and the last cell gives way instead of the bed: at 300 MPa a solid SE block gets
  0.3 to 0.7 of the shear that the lid makes.  Plates help (below).
  A lid that goes sideways fast drives the stress above yield: 0.7 % at 0.0004 of the wave speed, 1.6 % at 0.0025.  A ball that rolls between the plates needs 6 % of its load
  to go on at 6 cells per diameter, 2 to 4 % at 10.

Plates (run_bed: plate_cells, mu_plate; default none)
  Between each wall and the bed lies a plate, so many cells thick (meant: 3), of a material of its own: PLATE, elasticity and density of AM, does not yield; friction mu_plate
  with every grain.  The wall drags the plate through the last cell, the plate drags the bed: the solid block at 300 MPa gets 0.99 to 1.01 of the shear that the lid makes,
  wherever the lid stands between two grid planes.  Smooth plates: mu_plate 0, the walls as they are.  Rough plates need walls with friction, or they slide along them
  (refused: PLATES_NOT_HELD).
  A plate is part of its wall: neither an AM grain nor solid of the bed.  E cannot be told so from outside (it reads from wall to wall, over all materials), so for a bed
  between plates this layer computes, with E's formulas, between the inner faces of the plates and over the grains alone:
      lid_height_um, porosity, solid_fraction, beyond_floor_pct, beyond_lid_pct, bed_shear, layers_vx, layers_vy
      p_inside_gpa, share_inside, am_share_inside                                        in the band from 1/4 to 3/4 of the height between the plates
      lid_by_body_gpa, floor_by_body_gpa, am_lid_gpa, am_floor_gpa, am_share_lid, am_share_floor     what the plates, not the walls, hand to each grain (all impulses of its
                                                                                         pairs with a plate, added up in every step)
  Without plates all of these are E's own.  Lists per material keep a last entry for the plates: 0.  A plate counts as thick as it was made (300 MPa squeeze both together by
  0.01 cell).  Not told apart: loads, sideways forces and at_limit of lid and floor are those of the walls on the plates; momentum, energies and work are those of grains and
  plates together.
  The band from 1/4 to 3/4 (p_inside_gpa, share_inside) and solid_fraction look at the faces where they are now, and a point counts with the part of its own height that lies in the
  band.  E counts it in or out by its middle: in flat layers 9 cells high a whole row of points fell out, and 300 MPa read as 267.  In a bed of random grains the two ways differ by
  0.1 % of the pressure and by 0.0002 of the share (74 cells high, 16 grains of AM).
  A hard plate answers every move of the lid at once, with density x wave speed x speed: a servo that commands more than the missing load by that clatters (0 to 700 MPa in the
  block; refused: SERVO_TOO_FIRM).

Programs of the lid
  Shear received = sum of way / height of the bed at that moment, frame by frame: it ends a shear, and it is what the receipt tells.  (Way / last height is 12 % too much for a
  bed that gets 20 % lower.)  A shear that has ended stands in the state and is not taken up again when the height changes.  Another program than in a state is refused unless a
  reason is given, like E's own settings.
  SideProgram (ShearSchedule adds it to the load - hold - unload of E)
    with_press    while the bed is loaded: sideways speed = with_press x speed downwards
    after         once the target load is there: sideways until the shear received = after, with after_speed x the lid speed of the loading, the lid kept at its
                  height (keep='height') or at the target load by the servo of E (keep='load').  The hold of E follows, without sideways motion.
    angle_deg     direction, from x towards y
  PathProgram (PathSchedule: E's program twice): load to a_gpa, stage A, load to the target of E, stage B = the hold of E, and the opening if asked for
    a_steps       length of stage A, counted like E's hold_steps (which are the length of stage B)
    a_shear, b_shear    shear in each stage, with speed x the lid speed of the loading, in the direction angle_deg
    servo_mean_frames   the servo looks at a running mean of the load over so many frames (1: at the last frame, as E's; stages 3 and 4 had 20).  Between plates it may then be
                  2 x frames - 1 times as firm.
    It is meant for arms that differ by the shear and by nothing else.  A stage has the same steps, frames, servo and damping whether the lid goes sideways in it or not.  The
    motion starts with the stage and ends inside it, within half a step of the shear asked for (less than half a step is none): a stage too short for that is refused at the start
    (STAGE_TOO_SHORT), with the height that the bed has then.  A bed that gets higher on the way may still fall short: the receipt says so (done false).  The loads before the stages last as long as the bed needs for them; the second one is made at the slow speed
    (slow_factor) from its start, or the lid would hit the pressed bed.
    The receipt tells of every stage: shear (what the lid made), bed_shear_moving (what the bed got of it up to the frame in which the motion ended) and bed_shear (what is left of
    it at the end of the stage), in the direction of the shear.
    Every load and stage leaves a state (.state_end_load_A, _stage_A, _load_B, _stage_B): arms can branch off there (resume, allow_change), and there the height is known.  A
    stage that is over cannot be changed.  may_change (--may-change) names what may differ from the state, as side.b_shear: anything else is refused (OTHER_CHANGES_THAN_SAID).
    While loading between plates, in both lid programs, E's rules look at the lid, at the floor and at the inside of the bed (p_inside_gpa of the same frame).  The load is over when all
    three have had the target for three frames in a row.  Slow as soon as all three have slow_at x target, however little the bed has been closed; or as soon as lid or floor has it once the
    bed has been closed by 5 % of its height (E's sign that the lid lies on it).  What the servo starts from is the load inside.  Why: at full speed the lid runs into its hard plate, 100 to
    700 MPa for three frames, and between two hits it feels nothing: in a toy bed such a hit ended the load to 100 MPa while the floor had 19, the lid had never slowed down, and it took
    400 frames of the stage until the load was there.  And lid and floor may both be hit by halves of a bed that do not touch each other, with nothing inside (two reviews, 1 January 2027).
    At the slow speed the three go together: 102, 101 and 101 MPa at the end of the load to 100, 303, 303 and 304 at that to 300.  The receipt keeps them (load_end_gpa).
    What a sheared bed loses in height costs load: the servo is proportional, and the lid goes down no faster than the slow speed.  A toy bed of 21 grains at 0.1 GPa was short
    of 20, 9 and 4 % of its load on average with the lid going sideways at 8, 2 and 1 times the slow speed, of 1 % without shear.  So: sideways no faster than the slow speed, a
    firm servo over many frames, and a look at the mean, lowest and highest load of each stage, which the receipt tells.  While a bed gets lower the damping also carries 2 to
    3 % of the load of the lid there: p_inside_gpa is what the bed feels.

Damping
  E divides every grid speed by 1 + c in each step: a brake on a bed that goes sideways with the lid.  Here only the vertical speed is divided, no sideways motion is braked, and
  vertical ringing dies as it does in E:  in the stages of a PathProgram, in every arm, sheared or not, plates rough or smooth;  otherwise (SideProgram, side_v set by hand) in
  every step in which a rubbing lid goes sideways.  Everywhere else the damping is E's.
  Its account under this rule is the impulse of the damping x the speed after the step, as E books friction.  E's own (half m v^2 before - after the damping, before walls and
  neighbours answer) counts the push of the stress in every step, also at rest: in a pressed block 6 % of its elastic energy in 400 steps.  A long hold with E's rule leaves a
  book that does not close.

Records of a frame, besides those of E
  shear_lid_gpa, shear_floor_gpa   force of the lid, of the floor, ON THE BED / box area, [x, y], mean over the frame.  At rest the two add up to zero.
  at_limit_lid, at_limit_floor     part of the wall's normal load on nodes where friction is at its limit, mu x load (0: the wall holds everywhere, 1: it may slide everywhere);
                                   null: a wall without friction
  side_v, side_travel_um           lid: sideways speed in the last step, way since the start, [x, y]
  lid_shear                        shear that the lid has made: sum of its way / height of the bed at that moment, [x, y]
  bed_shear                        shear the bed itself has gone through since the start, [x, y]: slope of the straight line through sideways speed over height of all its points,
                                   added up over the frames.  Rolling grains count, sliding at the plates does not: compare it with lid_shear
  layers_vx, layers_vy             sideways speed of the solid at the end of the frame in 8 layers of equal height, floor to lid (null: nothing there)
  stage                            A or B, only with a PathProgram: A up to the end of stage A
  w_side                           work the lid does by moving sideways        d_rub: lost by rubbing at floor and lid        (both since the start)
      w_lid + w_side + w_body = change of (e_kinetic + e_elastic) + d_plastic + d_friction + d_slip + d_stop + d_damping + d_rub + remainder
  What is left over (remainder) in a shear goes with the speed of the lid: 8 % of the work of the shear at 0.004 of the wave speed, 4 % at 0.002 (AM ball on an SE slab).

Command line: RUN with every option of E, and --mu-floor --mu-lid --plate-cells --mu-plate, --shear-with-press --shear-after --shear-after-speed --shear-keep --shear-angle,
  --stage-a-gpa --stage-a-steps --stage-a-shear --stage-b-shear --stage-speed --servo-mean-frames, --may-change.  With --stage-a-gpa it is a path; --target-gpa and --hold-steps are then
  those of stage B.
The engine is looked for beside this file, in a folder 'scripts' above it, and in $SUYOUNG_SCRIPTS.  Memory: 40 bytes more for every body in the lists of nodes, and one more
field of the grid for the plates.
Run on one CPU thread only so far; several threads and a card (arch 'cuda') are untested.
"""
import argparse
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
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
ENGINE_RUN_BED, ENGINE_CLOCK = E.run_bed, E.clock
KEEP = ("load", "height")
STAGES = ("A", "B")
PLATE = "PLATE"                 # name of the material of the plates
NO_YIELD = 1e6                  # GPa
SIDE_SUMS = ("a_side", "a_rub")
SIDE_FRAME = ("f_lid_x", "f_lid_y", "f_floor_x", "f_floor_y", "f_lid_at_limit", "f_floor_at_limit")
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
        self.s_side, self.s_rub, self.s_floor_at_limit, self.s_lid_at_limit = (ti.field(ti.f64, ()) for _ in range(4))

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
            self.s_side[None], self.s_rub[None], self.s_floor_at_limit[None], self.s_lid_at_limit[None] = 0.0, 0.0, 0.0, 0.0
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
        if ti.static(self.mu_floor > 0.0):                                         # a wall without friction has no limit to be at
            if self.b_floor[a] > 0.0 and tf.norm() >= (1.0 - 1e-6) * ti.f64(self.mu_floor) * self.b_floor[a]:
                self.s_floor_at_limit[None] += self.b_floor[a]
        if ti.static(self.mu_lid > 0.0):
            if self.b_lid[a] > 0.0 and tl.norm() >= (1.0 - 1e-6) * ti.f64(self.mu_lid) * self.b_lid[a]:
                self.s_lid_at_limit[None] += self.b_lid[a]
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
# 2. Plates between walls and bed
# ---------------------------------------------------------------------------

def with_plates(bed, cells, mu=1.0, lid_v=0.0):
    """The bed with a plate of so many cells under it and one on top (head of the file): two more bodies, the last ones, of one more material, the last one.  The bed goes up by
    whole cells, so its points keep their places between the grid planes.  mu: friction of the plates with every grain.  lid_v: speed that the upper plate starts with, that of
    the lid: at rest it would be hit by it."""
    if cells == 0:
        return bed
    if cells != int(cells) or cells < 3:
        raise ValueError("a plate is 3 whole cells thick at least: through two cells a yielding block at 300 MPa got 0.65 to 0.88 of the shear of the lid, through three 0.99 to 1.09")
    am = next((m for m in bed.materials if m.name == "AM"), None) or E.material_am(bed.info.get("dens_gen", "lab20261014"))
    plate, n, nm = E.Material(PLATE, am.e_gpa, am.nu, NO_YIELD, am.rho), len(bed.body_material), len(bed.materials)
    side, thick, low = (bed.lx_um, bed.ly_um), cells * bed.dx * bed.lx_um, (bed.z_lid0 - bed.z_floor + cells * bed.dx) * bed.lx_um
    two = E.bed_from_bodies([E.Box((0.0, 0.0, 0.0), (*side, thick)), E.Box((0.0, 0.0, low), (*side, low + thick), velocity=(0.0, 0.0, lid_v))], materials=(plate,),
                            friction=((mu,),), box_um=(*side, low + thick), cells_per_um=bed.nx / bed.lx_um, lid_um=low + thick, floor_cells=bed.k_floor)
    friction, up = np.full((nm + 1, nm + 1), float(mu)), np.array([0.0, 0.0, cells * bed.dx])
    friction[:nm, :nm] = bed.friction
    both = {k: np.concatenate([a, b]) for k, a, b in ((k, getattr(bed, k), getattr(two, k)) for k in ("v", "C", "body_pvol", "body_accel", "body_curvature", "marea"))}
    join = lambda *a: np.concatenate(a).astype(np.int32)
    return replace(bed, nz=bed.nz + 2 * int(cells), z_lid0=bed.z_lid0 + 2 * cells * bed.dx, materials=(*bed.materials, plate), friction=friction,
                   x=np.vstack([bed.x.astype(np.float64) + up, two.x]), mx=np.vstack([bed.mx + up, two.mx]), body=join(bed.body, two.body + n), mbody=join(bed.mbody, two.mbody + n),
                   body_material=join(bed.body_material, [nm, nm]), info=dict(bed.info, plate_cells=int(cells), mu_plate=float(mu)), **both)


# ---------------------------------------------------------------------------
# 3. The engine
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


@dataclass(frozen=True)
class PathProgram:
    """Meaning: head of the file.  Load and length of stage B are target and hold of E."""
    a_gpa: float
    a_steps: int
    a_shear: float = 0.0
    b_shear: float = 0.0
    speed: float = 1.0
    angle_deg: float = 0.0
    servo_mean_frames: int = 1

    def __post_init__(self):
        if not all(math.isfinite(q) for q in (self.a_gpa, self.a_shear, self.b_shear, self.speed, self.angle_deg)) or min(self.a_gpa, self.speed) <= 0.0 \
                or min(self.a_shear, self.b_shear) < 0.0 or min(self.a_steps, self.servo_mean_frames) < 1:
            raise ValueError("a_gpa, a_steps, speed and servo_mean_frames are above 0, the shears are not negative (the direction is angle_deg)")

    direction = SideProgram.direction


@ti.data_oriented
class ShearEngine(E.Engine):
    """E's engine with rubbing walls.  side_v = (v_x, v_y) of the lid holds for the next steps, and upright (True: the damping takes vertical speed only): set them between two
    calls of run, or let the lid program set them.  side: the program, here only kept for the record (settings)."""
    _SUMS = E.Engine._SUMS + SIDE_SUMS
    _OF_FRAME = E.Engine._OF_FRAME + SIDE_FRAME
    _speeds_of_E, _owners_of_E, _write_back_of_E = E.Engine._grid_speeds, E.Engine._owners, E.Engine._write_back

    def __init__(self, bed, *rules, mu_floor=0.0, mu_lid=0.0, side=None, **more):
        if not (0.0 <= mu_floor < math.inf and 0.0 <= mu_lid < math.inf):
            raise ValueError("friction coefficients of the walls are not negative")
        if "legacy_pairwise" in (more.get("contact_rule"), *rules[:1]):
            raise ValueError("the old rule has no friction at the walls")
        self.mu_floor, self.mu_lid, self.side_program = float(mu_floor), float(mu_lid), side or SideProgram()
        self.rough, self.side_v, self._side_told = max(self.mu_floor, self.mu_lid) > 0.0, (0.0, 0.0), None
        self.upright = self.vertical = False                                       # asked for by the lid program; so in the step at hand
        self.stage = None                                                          # name of the stage, told by the lid program for the record
        self.side_travel, self.bed_shear, self.shear_rate, self.lid_shear = np.zeros(2), np.zeros(2), np.zeros(2), np.zeros(2)
        self.plate = bed.info.get("plate_cells", 0) * bed.dx                       # thickness of one plate, 0: none
        self.n_grains = len(bed.body_material) - (2 if self.plate else 0)
        self.may_change, self._late = None, []                                     # names of the settings that may differ from a state (None: E's rule); signals that wait for the end of a frame
        for k in SIDE_SUMS + SIDE_FRAME:
            setattr(self, k, ti.field(ti.f64, ()))
        self.l_m, self.l_v, self.l_sum = ti.field(ti.f64, LAYERS), ti.Vector.field(2, ti.f64, LAYERS), ti.Vector.field(7, ti.f64, ())
        with names_in_engine(NodeSystem=functools.partial(WallNodes, mu_floor=self.mu_floor, mu_lid=self.mu_lid)):
            super().__init__(bed, *rules, **more)
        self.b_vz = ti.field(ti.f64, self.ns.cap[1])                               # vertical speed of the listed bodies before the solve
        self.told_at = self.told = self.p_inside = None                            # readings of the last frame, and the load inside
        if self.plate:                                                             # surface points on the inner faces of the plates
            z, near = bed.mx[:, 2], 1e-3 * bed.dx
            self.on_faces = [np.flatnonzero((bed.mbody == self.n_grains + k) & (np.abs(z - at) < near)) for k, at in enumerate((bed.z_floor + self.plate, bed.z_lid0 - self.plate))]

    def span(self):
        """Heights of the two faces that press the bed: floor and lid, or the inner faces of the plates."""
        return self.bed.z_floor + self.plate, self.z_lid - self.plate

    def faces(self):
        """The same as they are now: mean height of the surface points on each.  Under 300 MPa a plate of 3 cells is 0.005 cell thinner than it was made."""
        z = self.mx.to_numpy()[:, 2].astype(float)
        return tuple(float(z[q].mean()) for q in self.on_faces)

    def run(self, n, lid_v, move=None, halt=()):
        """E's.  A signal in the last step of a frame waits until the frame is written: E would save the state first, and what only that step knows (stage, sideways speed, use of the lists)
        would be lost to the frame."""
        if self._late:                                                             # it is written, and nothing was done since
            halt.extend(self._late)
            self._late = []
            return
        before = self.steps
        super().run(n, lid_v, move, halt)
        if halt and n and self.steps - before == n:
            self._late = list(halt)
            del halt[:]

    def substep(self, lid_v):
        side = (float(self.side_v[0]), float(self.side_v[1]))
        if side != self._side_told:
            self.ns.side[None] = self._side_told = side
        self.vertical = self.damping > 0.0 and (self.upright or (self.rough and any(side)))
        super().substep(lid_v)
        if self.rough:
            self._book_side()
        if any(side):
            low, high = self.span()
            self.side_travel = self.side_travel + np.array(side) * self.dt
            self.lid_shear = self.lid_shear + np.array(side) * self.dt / (high - low)

    # --- damping of vertical speed alone (head of the file) -------------------------------------------------------------------
    def _grid_speeds(self, k_hi, damping):
        if self.vertical and damping > 0.0:
            self._vertical_speeds(k_hi, damping)
        else:
            self._speeds_of_E(k_hi, damping)

    @ti.kernel
    def _vertical_speeds(self, k_hi: ti.i32, damping: ti.f32):
        """E's _grid_speeds, but for the damping and its account: impulse of the damping x speed after it (at nodes in the lists the solve changes that speed: _damping_at_contacts)."""
        ti.loop_config(serialize=self.serial)
        for f, i, j, k in ti.ndrange(self.K, self.nx, self.ny, k_hi):
            m = self.grid_m[f, i, j, k]
            if m > self.cut_speed:
                gv = self._over(self.grid_p[f, i, j, k], m)
                vz = gv[2] / (1.0 + damping)
                self.a_damping[None] += ti.cast(m, ti.f64) * ti.cast((gv[2] - vz) * vz, ti.f64)
                gv[2] = vz
                self.grid_v[f, i, j, k] = ti.cast(gv, ti.f32)
            else:
                self.grid_v[f, i, j, k] = ti.Vector([0.0, 0.0, 0.0])

    def _owners(self, lid_cells):
        self._owners_of_E(lid_cells)
        if self.vertical:
            self._before_the_solve()

    @ti.kernel
    def _before_the_solve(self):
        ti.loop_config(serialize=self.serial)
        for b in range(self.ns.n_b[None]):
            self.b_vz[b] = self.ns.b_v[b][2]

    @ti.kernel
    def _damping_at_contacts(self, damping: ti.f32):
        """The account of the damping at nodes where a wall or another body answers: its impulse (m x damping x speed after it) x the speed that the solve leaves.  At rest that is
        nothing, while E's account (half m v^2 before - after the damping, both before the solve) goes on counting there the push of the stress that wall or neighbour take up."""
        ti.loop_config(serialize=self.serial)
        for b in range(self.ns.n_b[None]):
            self.a_damping[None] += ti.cast(self.ns.b_m[b], ti.f64) * damping * self.b_vz[b] * (self.ns.b_v[b][2] - self.b_vz[b])

    # --- what the plates hand to the grains -----------------------------------------------------------------------------------
    def _write_back(self, v_lid):
        self._write_back_of_E(v_lid)
        if self.vertical:
            self._damping_at_contacts(self.damping)
        if self.plate:
            low, high = (q * self.inv_dx for q in self.span())
            self._owners_at_plates(low, high)
            self._loads_of_plates(0.5 * (low + high))

    @ti.kernel
    def _owners_at_plates(self, low: ti.f64, high: ti.f64):
        """Body numbers of the grains in the lists near the plates (E looks for them at the walls only)."""
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            b, z = self.body[p], self.x[p][2] * self.inv_dx
            if b < self.n_grains and (z < low + 4.0 or z > high - 4.0):
                base = ti.cast(ti.floor(self.x[p] * self.inv_dx - 0.5), ti.i32)
                for o in range(27):
                    n = self._node(base, o // 9, (o // 3) % 3, o % 3)
                    q = self.node_q[n[0], n[1], n[2]]
                    if q >= 0:
                        for c in range(self.ns.q_b0[q], self.ns.q_b0[q] + self.ns.q_nb[q]):
                            if self.ns.b_colour[c] == self.b_colour[b]:
                                self.ns.b_owner[c] = b

    @ti.kernel
    def _loads_of_plates(self, middle: ti.f64):
        """Vertical part of the impulses (push and friction) of every pair of a plate and a grain, booked for the grain where E books what a wall gives it."""
        ti.loop_config(serialize=self.serial)
        for q in range(self.ns.n_q[None]):
            b0, p, low = self.ns.q_b0[q], self.ns.q_p0[q], self.ns.q_at[q] % self.nz < middle
            for a in range(b0, b0 + self.ns.q_nb[q]):
                for b in range(a + 1, b0 + self.ns.q_nb[q]):
                    a_plate, b_plate = self.colour_mat[self.ns.b_colour[a]] == self.n_mat - 1, self.colour_mat[self.ns.b_colour[b]] == self.n_mat - 1
                    if self.ns.p_lam[p] > 0.0 and a_plate != b_plate:              # up: on b
                        up, grain = self.ns.p_lam[p] * ti.cast(self.ns.p_n[p][2], ti.f64) + self.ns.p_tau[p][2], self.ns.b_owner[b]
                        if b_plate:
                            up, grain = -up, self.ns.b_owner[a]
                        if grain >= 0:
                            if low:
                                self.body_floor[grain] += up
                            else:
                                self.body_lid[grain] -= up
                    p += 1

    @ti.kernel
    def _book_side(self):
        self.f_lid_x[None] += self.ns.s_tlid[None][0]
        self.f_lid_y[None] += self.ns.s_tlid[None][1]
        self.f_floor_x[None] += self.ns.s_tfloor[None][0]
        self.f_floor_y[None] += self.ns.s_tfloor[None][1]
        self.f_lid_at_limit[None] += self.ns.s_lid_at_limit[None]
        self.f_floor_at_limit[None] += self.ns.s_floor_at_limit[None]
        self.a_side[None] += self.ns.s_side[None]
        self.a_rub[None] += self.ns.s_rub[None]

    @ti.kernel
    def _layers(self, z_floor: ti.f64, z_lid: ti.f64):
        """Mass and sideways momentum of the points of the bed in layers, and the sums for the line through speed over height (0 floor, 1 lid)."""
        ti.loop_config(serialize=self.serial)
        for n in range(LAYERS):
            self.l_m[n], self.l_v[n] = 0.0, ti.Vector([0.0, 0.0], ti.f64)
        self.l_sum[None] = ti.Vector([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0], ti.f64)
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            if ti.static(self.plate > 0.0):
                if self.body[p] >= self.n_grains:
                    continue
            m, z = ti.cast(self.b_mass[self.body[p]], ti.f64), (ti.cast(self.x[p][2], ti.f64) - z_floor) / (z_lid - z_floor)
            v = ti.cast(ti.Vector([self.v[p][0], self.v[p][1]]), ti.f64)
            n = ti.max(0, ti.min(LAYERS - 1, ti.cast(ti.floor(z * LAYERS), ti.i32)))
            self.l_m[n] += m
            self.l_v[n] += m * v
            self.l_sum[None] += m * ti.Vector([1.0, z, z * z, v[0], v[1], z * v[0], z * v[1]], ti.f64)

    def _side_motion(self):
        """Speeds of the layers; the shear of the bed goes on by the mean of its rate now and at the last frame."""
        low, high = self.span()
        height = high - low
        self._layers(low, high)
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
        limit = lambda mu, wall: q[f"f_{wall}_at_limit"] / max(q[f"f_{wall}"], 1e-300) if mu > 0.0 else None
        out = super().frame()
        out.update(shear_lid_gpa=np.array([q["f_lid_x"], q["f_lid_y"]]) * to_gpa, shear_floor_gpa=np.array([q["f_floor_x"], q["f_floor_y"]]) * to_gpa,
                   at_limit_lid=limit(self.mu_lid, "lid"), at_limit_floor=limit(self.mu_floor, "floor"), side_v=np.array(self.side_v, dtype=float),
                   side_travel_um=self.side_travel * self.bed.lx_um, lid_shear=self.lid_shear.copy(), w_side=self.a_side[None], d_rub=self.a_rub[None],
                   bed_shear=self.bed_shear.copy(), layers_vx=layers[:, 0].tolist(), layers_vy=layers[:, 1].tolist())
        out["remainder"] += out["w_side"] - out["d_rub"]
        self.p_floor, self.p_inside = out["p_floor_gpa"], None
        if self.stage is not None:
            out["stage"] = self.stage
        if self.plate:                                                             # the bed is what lies between the plates
            low, high = self.span()
            out["lid_height_um"] = (high - low) * self.bed.lx_um
            for k in ("lid_by_body_gpa", "floor_by_body_gpa"):                     # there E has written what the walls give the plates
                out[k][self.n_grains:] = 0.0
            self.told_at, self.told = self.steps, self.readings_between(*self.faces())      # the lid program asks for the load inside before E writes the frame
            self.p_inside = float(self.told["p_inside_gpa"])
        return out

    def readings(self):
        if not self.plate:
            return super().readings()
        return self.told if self.told_at == self.steps else self.readings_between(*self.faces())

    @ti.kernel
    def _read_bed(self, low: ti.f64, high: ti.f64):
        """E's _read_points over the grains alone; in the band a point counts with the part of its height that lies there (it stands for a cube of its volume)."""
        ti.loop_config(serialize=self.serial)
        for m in range(self.n_mat):
            self.m_behind[m, 0], self.m_behind[m, 1], self.m_pressed[m], self.m_load[m] = 0.0, 0.0, 0.0, 0.0
        ti.loop_config(serialize=self.serial)
        for p in range(self.n_pts):
            b = self.body[p]
            if b < self.n_grains:
                m, vol, z = self.colour_mat[self.b_colour[b]], ti.cast(self.b_vol[b], ti.f64), ti.cast(self.x[p][2], ti.f64)
                one = 1.0
                if ti.static(self.old_mapping):
                    one = 0.0
                Fd = ti.cast(self.F[p], ti.f64) + one * ti.Matrix.identity(ti.f64, 3)
                now = vol * Fd.determinant()
                self.m_pressed[m] += now
                if z < low:
                    self.m_behind[m, 0] += vol
                if z > high:
                    self.m_behind[m, 1] += vol
                side = ti.max(now, 1e-3 * vol) ** (1.0 / 3.0)
                part = ti.min(1.0, (0.25 * (high - low) + 0.5 * side - ti.abs(z - 0.5 * (low + high))) / side)
                if part > 0.0:
                    U, sig, V = ti.svd(ti.cast(Fd, ti.f32))
                    eps = ti.Vector([ti.log(ti.min(ti.max(sig[0, 0], 1e-3), 1e3)), ti.log(ti.min(ti.max(sig[1, 1], 1e-3), 1e3)), ti.log(ti.min(ti.max(sig[2, 2], 1e-3), 1e3))])
                    tau_zz = self.b_lam[b] * (eps[0] + eps[1] + eps[2]) + 2.0 * self.b_mu[b] * (U[2, 0] ** 2 * eps[0] + U[2, 1] ** 2 * eps[1] + U[2, 2] ** 2 * eps[2])
                    self.m_load[m] -= part * vol * ti.cast(tau_zz, ti.f64)

    def readings_between(self, low, high):
        """E's readings (its formulas), but from one height to another, over the grains alone, and in the band by the part of every point that lies there."""
        h = max(high - low, self.dx)
        self._read_bed(low, high)
        load, pressed, behind = self.m_load.to_numpy(), self.m_pressed.to_numpy(), 100.0 * self.m_behind.to_numpy() / np.maximum(self.mat_volume, 1e-300)[:, None]
        total = float(load.sum())
        p = total / (0.5 * self.ly * h)
        return dict(solid_fraction=float(pressed.sum()) / (self.ly * h), beyond_floor_pct=behind[:, 0], beyond_lid_pct=behind[:, 1],
                    p_inside_gpa=p, share_inside=load / total if p > E.NO_LOAD_GPA and load.min() >= 0.0 else np.full(self.n_mat, np.nan))

    def state(self):
        out = super().state()
        out["host"] = np.concatenate([out["host"], self.side_travel, self.bed_shear, self.shear_rate, self.lid_shear])
        return out

    def set_state(self, st):
        super().set_state(st)
        for k in self._SUMS[len(st["sums"]):] + self._OF_FRAME[len(st["frame"]) - 1:]:      # a state of E itself: nothing sideways so far
            getattr(self, k)[None] = 0.0
        ours = np.zeros(8)
        ours[: len(st["host"]) - 5] = st["host"][5:]
        self.side_travel, self.bed_shear, self.shear_rate, self.lid_shear = ours[:2], ours[2:4], ours[4:6], ours[6:]

    def load(self, path, program=None, allow_change=None):
        """E's; with may_change set, every setting that differs has to be named there."""
        change = super().load(path, program=program, allow_change=allow_change)
        if self.may_change is not None:
            names = [q for k, (was, now) in change.items() for q in ([f"{k}.{q}" for q in sorted({*was, *now}) if was.get(q) != now.get(q)] if isinstance(was, dict) and isinstance(now, dict) else [k])]
            other = [q for q in names if q not in self.may_change]
            if other:
                raise E.Refused(f"OTHER_CHANGES_THAN_SAID: {', '.join(other)}; said: {', '.join(self.may_change) or 'none'}")
        return change

    def settings(self):
        return dict(super().settings(), mu_floor=self.mu_floor, mu_lid=self.mu_lid, side=asdict(self.side_program), shear_code_sha256=CODE_SHA256)


# ---------------------------------------------------------------------------
# 4. The lid programs and runs on the disk
# ---------------------------------------------------------------------------

def clock(bed, **k):
    """E's clock.  It looks for AM by name: plates shorten the step as AM does, also in a bed of SE alone."""
    return ENGINE_CLOCK(replace(bed, materials=tuple(replace(m, name="AM") if m.name == PLATE else m for m in bed.materials)), **k)


class BetweenPlates(E.LidSchedule):
    """E's lid program; while it loads a bed between thin hard plates it asks lid, floor and inside (head of the file, 'While loading between plates')."""
    load_end = None

    def pressed(self, z, p_lid, p_max):
        """E's update of a frame of the phase 'load'."""
        if not self.sim.plate:
            return super().update(z, p_lid, p_max)
        s, floor, inside = self.s, float(self.sim.p_floor), float(self.sim.p_inside)
        least, enough = min(float(p_lid), floor, inside), self.p["slow_at"] * self.p["target_gpa"]
        if not s["slow"] and self.porosity(z) <= self.porosity0 - 0.05 and max(float(p_lid), floor) >= enough:
            s["slow"], s["slow_step"] = True, s["load"] + self.p["substeps"]
        self.load_end = [float(p_lid), floor, inside]
        was, self.porosity0 = self.porosity0, math.inf                                 # what all three bear is a load, to E's rules for slow and for over, whether the bed has been closed by 5 % or not
        try:
            super().update(z, least, p_max)
        finally:
            self.porosity0 = was
        s["p_last"] = inside


class ShearSchedule(BetweenPlates):
    """E's load -> hold -> unload.  The shear after the target is done at the beginning of the phase 'hold'; its steps do not count as hold."""

    def __init__(self, sim, **program):
        super().__init__(**program)
        self.sim, self.side, self.v_side = sim, sim.side_program, sim.side_program.after_speed * self.p["v_wall"]
        if self.side.after > 0.0 and (self.p["hold_steps"] < 1 or self.p["stop_after"] == "load"):
            raise E.Refused("SHEAR_AFTER_NEEDS_HOLD: the shear after the target is done in the phase 'hold' (hold_steps 1 at least)")
        self.s.update(way=0.0, got=0.0, z=self.p["z_lid0"], asked=self.side.after, sheared=self.side.after == 0.0)

    shearing = property(lambda self: self.s["phase"] == "hold" and not self.s["sheared"])

    def _left(self):
        """Way that is still to go at the height of now."""
        return (self.side.after - self.s["got"]) * (self.s["z"] - self.p["z_floor"])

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
            if self.phase == "load":
                self.pressed(z, p_mean, p_max)
                if self.phase != "load":
                    self.s["load_end_gpa"] = self.load_end
                return None
            return super().update(z, p_mean, p_max)
        way = self.plan()[0] * self.p["dt"] * self.v_side
        self.s.update(got=self.s["got"] + way / (0.5 * (self.s["z"] + z) - self.p["z_floor"]), z=float(z), p_last=float(p_mean), way=self.s["way"] + way)
        self.s["sheared"] = self._left() <= 1e-6 * self.v_side * self.p["dt"]

    def restore(self, s):
        """Also from a state of E, and from a bed that was pressed and held before and is now to be sheared.  A shear that is over stays over, whatever the height does; only another
        target than in the state (E's load wants a reason for that) is compared with what was received."""
        if "stages" in s:
            raise E.Refused("STATE_OF_ANOTHER_LID_PROGRAM: it was written by a program with stages")
        super().restore({"way": 0.0, "z": self.p["z_lid0"], "asked": None, **s})
        self.s.setdefault("got", self.s["way"] / max(self.s["z"] - self.p["z_floor"], self.p["dx"]))
        if self.s["asked"] != self.side.after:
            self.s.update(asked=self.side.after, sheared=self.side.after == 0.0 or self._left() <= 1e-6 * self.v_side * self.p["dt"])
        if not self.s["sheared"] and s["ended"] == "hold" and s["unload"] == 0:
            self.s.update(phase="hold", ended="load", hold=0)

    def report(self):
        return dict(super().report(), shear_after=self.s["got"], sheared=self.s["sheared"], load_end_gpa=self.s.get("load_end_gpa"))


class PathSchedule(BetweenPlates):
    """Load, stage A, load, stage B (and the opening): E's program twice, with the numbers of the half at hand in self.p.  A stage is E's hold: as many steps, cut into the same
    frames, and the servo as often asked, whether the lid goes sideways in it or not.  The sideways motion starts with the stage and may end in the middle of a frame.
    a_steps: steps of the engine; unit: so many of them are one step of the option; fresh: not to be restored, so look at once whether the stages are long enough."""

    def __init__(self, sim, *, a_steps, unit=1.0, fresh=True, **program):
        super().__init__(**program)
        self.sim, self.side, self.v_side, self.unit = sim, sim.side_program, sim.side_program.speed * self.p["v_wall"], float(unit)
        self.halves = [dict(target_gpa=float(self.side.a_gpa), hold_steps=int(a_steps), stop_after="unload"), {k: self.p[k] for k in ("target_gpa", "hold_steps", "stop_after")}]
        if self.side.a_gpa >= self.p["target_gpa"]:
            raise E.Refused(f"PATH_GOES_UP: the load of stage B ({self.p['target_gpa']:g} GPa) has to be above that of stage A ({self.side.a_gpa:g})")
        self.shears = (float(self.side.a_shear), float(self.side.b_shear))
        self.s.update(z=self.p["z_lid0"], stages=[], asked=self._asked(), v_side=self.v_side)
        self._begin()
        if fresh:
            self._look_for_room()

    half = property(lambda self: min(1, len(self.s["stages"])))

    def _asked(self):
        return [[q["target_gpa"], q["hold_steps"], g] for q, g in zip(self.halves, self.shears)]

    def _begin(self):
        """The half at hand from its beginning.  The second load sets out from a pressed bed, so at the slow speed: at full speed the lid would hit it (a toy bed between plates had
        1.5 GPa in that frame)."""
        slow = self.half == 1
        self.p.update(self.halves[self.half])
        self.s.update(phase="load", ended=None, slow=slow, slow_step=self.s["load"] if slow else None, above=0, reached=False, hold=0, load_from=self.s["load"],
                      got=0.0, sheared=self.shears[self.half] == 0.0, p_sum=0.0, p_low=None, p_high=None, bed_from=0.0, bed_moving=0.0)

    def _bed_shear(self):
        """What the bed has gone through so far, in the direction of the shear."""
        return float(np.dot(self.sim.bed_shear, self.side.direction))

    def _steps_left(self, shear, height):
        return shear * height / (self.v_side * self.p["dt"])

    def _look_for_room(self):
        """The sideways motion has to end inside its stage.  Counted with the height of now: from here on the bed only gets lower, and then the same way shears it more."""
        height = self.s["z"] - self.p["z_floor"]
        for n in range(len(self.s["stages"]), 2):
            need, have = self._steps_left(self.shears[n], height), self.halves[n]["hold_steps"]
            if n == len(self.s["stages"]):                                         # the stage at hand, or the one after this load
                need, have = 0.0 if self.s["sheared"] else self._steps_left(self.shears[n] - self.s["got"], height), have - self.s["hold"]
            if have < 1 or need > have + 1e-6:
                raise E.Refused(f"STAGE_TOO_SHORT: stage {STAGES[n]}: {have} steps are left, a shear of {self.shears[n]:g} takes {math.ceil(need)} at the height of now: the stage "
                                f"needs {math.ceil((need - have) / self.unit)} steps more in the count of the option, or a faster lid.  (From the state at the end of a load the "
                                "height is known, and less than at the start.)")

    def _sideways(self):
        """So many steps of the frame at hand go sideways, from its first on: the shear ends within half a step of what was asked (so less than half a step is none)."""
        if self.s["phase"] != "hold" or self.s["sheared"]:
            return 0, 0.0
        left = self._steps_left(self.shears[self.half] - self.s["got"], self.s["z"] - self.p["z_floor"])
        return min(self.plan()[0], math.floor(left + 0.5)), left

    def move(self, z, v):
        new, stay = super().move(z, v), self.s["phase"] == "hold"
        speed = self.v_side if self.sim.frame_steps < self._sideways()[0] else 0.0
        self.sim.side_v, self.sim.upright, self.sim.stage = (speed * self.side.direction[0], speed * self.side.direction[1]), stay, STAGES[self.half]
        return new

    def update(self, z, p_mean, p_max):
        s, low, seen = self.s, self.p["z_floor"], self.s["p_last"]
        stay = s["phase"] == "hold"
        if stay:
            n, (m, left) = self.plan()[0], self._sideways()
            if m:
                s["got"] += m * self.v_side * self.p["dt"] / (s["z"] - low + 0.5 * (z - s["z"]) * m / n)
                s["bed_moving"] = self._bed_shear() - s["bed_from"]
            s["sheared"] = m + 0.5 >= left
            first, p = s["p_low"] is None, float(p_mean)
            s.update(p_sum=s["p_sum"] + n * p, p_low=p if first else min(p, s["p_low"]), p_high=p if first else max(p, s["p_high"]))
        s["z"] = float(z)
        if s["phase"] == "load":
            self.pressed(z, p_mean, p_max)
        else:
            super().update(z, p_mean, p_max)
        if stay and self.side.servo_mean_frames > 1:                                   # what the servo sees next; after the last frame too: the stage may be asked to go on from its state
            s["p_last"] = seen + (float(p_mean) - seen) / self.side.servo_mean_frames

    def _end(self, phase):
        super()._end(phase)
        if phase == "load":
            self.s["bed_from"], self.s["load_end_gpa"] = self._bed_shear(), self.load_end
        if phase == "hold":
            self.s["stages"].append(self._told())
            if len(self.s["stages"]) == 1:
                self._begin()

    def _told(self):
        s = self.s
        return dict(stage=STAGES[self.half], target_gpa=self.p["target_gpa"], load_steps=s["load"] - s["load_from"], load_end_gpa=s.get("load_end_gpa"), steps=s["hold"], asked=self.shears[self.half],
                    shear=s["got"], done=bool(s["sheared"]), bed_shear_moving=s["bed_moving"], bed_shear=self._bed_shear() - s["bed_from"], p_mean_gpa=s["p_sum"] / max(1, s["hold"]), p_low_gpa=s["p_low"], p_high_gpa=s["p_high"])

    def restore(self, s):
        """What still comes may have changed (E's load wants a reason for that), a stage that is over may not; but the last one may go on, by E's rule."""
        if "stages" not in s:
            raise E.Refused("STATE_OF_ANOTHER_LID_PROGRAM: it was written by a program without stages")
        was, now, over = s["asked"], self._asked(), len(s["stages"])
        longer = over == 2 and s["unload"] == 0 and was[1][::2] == now[1][::2] and now[1][1] > s["hold"]
        for n in range(over):
            if was[n] != now[n] and not (n == 1 and longer):
                raise E.Refused(f"STAGE_IS_OVER: stage {STAGES[n]} was {was[n]} (GPa, steps, shear) and is over in the state, now asked for: {now[n]}")
        self.p.update(self.halves[min(1, over)])
        super().restore(s)
        self.s.update(asked=now, v_side=self.v_side, stages=s["stages"][:1] if longer else list(s["stages"]))
        n = len(self.s["stages"])
        if n < 2 and (was != now or s["v_side"] != self.v_side):
            if was[n][2] != now[n][2]:
                self.s["sheared"] = self._steps_left(now[n][2] - s["got"], s["z"] - self.p["z_floor"]) < 0.5
            self._look_for_room()

    def report(self):
        return dict(super().report(), stages=self.s["stages"] + ([self._told()] if len(self.s["stages"]) < 2 else []))


class PathFiles(E.RunFiles):
    """Both loads and both stages leave a state: E would give two of them one name."""

    def state(self, sim, sch, program, what, whole=True):
        over = len(sch.s["stages"])
        what = {"end_load": f"end_load_{STAGES[min(1, over)]}", "end_hold": f"end_stage_{STAGES[over - 1]}"}.get(what, what)
        super().state(sim, sch, program, what, whole)


def run_bed(bed, out_dir, *, mu_floor=0.0, mu_lid=0.0, side=None, plate_cells=0, mu_plate=1.0, may_change=None, **kw):
    """E.run_bed (same files, states, exit codes) with rubbing walls, a sideways program (SideProgram or PathProgram) and plates.  bed: without plates, they are put in here.
    may_change: names of what may differ from the state of resume (head of the file)."""
    if may_change is not None and kw.get("resume") is None:
        raise ValueError("may_change goes with resume")
    made, side, path = [], side or SideProgram(), isinstance(side, PathProgram)
    options = dict(kw.get("engine_options", {}))
    if bed.info.get("plate_cells"):
        raise ValueError("this bed has plates already")
    if max(mu_floor, mu_lid) > 0.0 and options.get("wall_touch_rule", "none") != "local_gap":
        raise E.Refused("RUBBING_WALLS_NEED_LOCAL_GAP: with wall_touch_rule 'none' the nodes that the lid covers in part let go of the bed (head of the file)")
    if plate_cells and mu_plate > 0.0 and min(mu_floor, mu_lid) <= 0.0:
        raise E.Refused("PLATES_NOT_HELD: rough plates would slide along a wall without friction: give floor and lid friction too (they hold the plates), or mu_plate 0")
    if path:
        if max(side.a_shear, side.b_shear) > 0.0 and min(mu_floor, mu_lid, mu_plate if plate_cells else 1.0) <= 0.0:
            raise E.Refused("SHEAR_WITHOUT_FRICTION: the lid would slide over the bed: friction of floor, lid and plates has to be above 0")
        if kw.get("resume") is None:
            E._need_damping(dict(hold=kw.get("damp_hold")), ("hold",))                # E asks only when the run goes on to the last hold: stage A is one too
    volume = bed.solid_volume()
    if plate_cells:
        bed = with_plates(bed, plate_cells, mu_plate, -clock(bed, platen_mach=kw["platen_mach"])["v_wall"])
        colours = tuple(options.get("n_colours") or E.default_colours(bed)[:-1])
        if len(colours) < len(bed.materials):                                         # both plates in one field, unless no body shares its field anyway
            options["n_colours"] = (*colours, 1 if any(k < np.count_nonzero(bed.body_material == m) for m, k in enumerate(colours)) else 2)
        kw["engine_options"] = options

    def engine(*a, **k):
        made.append(ShearEngine(*a, mu_floor=mu_floor, mu_lid=mu_lid, side=side, **k))
        made[-1].may_change = None if may_change is None else tuple(may_change)
        return made[-1]

    def lid(**k):
        k.update(solid_volume=volume, z_floor=k["z_floor"] + 2.0 * made[-1].plate)     # the bed between the plates: porosity, height and shear of the lid program
        if path:
            steps = clock(bed, platen_mach=kw["platen_mach"], hold_steps=side.a_steps)["hold_steps_eff"]
            sch = PathSchedule(made[-1], a_steps=steps, unit=steps / side.a_steps, fresh=kw.get("resume") is None, **k)
        else:
            sch = ShearSchedule(made[-1], **k)
        if plate_cells:                                                               # in a path the first load is the lower one, so the one to ask
            m, load, frames = bed.materials[-1], sch.p["target_gpa"], side.servo_mean_frames if path else 1
            firm = m.rho * E.wave_speeds(m)[0] * sch.p["servo_kp"] * sch.v_slow / load
            if firm >= 2 * frames - 1:
                raise E.Refused(f"SERVO_TOO_FIRM: the plate answers the speed that the servo commands for a missing load with a push of {firm:.2g} times that load (at {load:g} GPa), "
                                f"and the lid clatters from {2 * frames - 1} on: a lower servo_kp or slow speed, or in a path a servo that looks at the mean of more frames")
        return sch
    walls = f"Coulomb friction: floor {float(mu_floor):g}, lid {float(mu_lid):g}; sideways program of the lid: {asdict(side)}" + (
        f"; plates of {PLATE}, {plate_cells} cells thick, friction with the grains {float(mu_plate):g}" if plate_cells else "")
    with names_in_engine(Engine=engine, LidSchedule=lid, clock=clock, WALLS=walls, RunFiles=PathFiles if path else E.RunFiles):
        return ENGINE_RUN_BED(bed, out_dir, **kw)


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=False, allow_abbrev=False, usage="suyoung_3d_shear_dev.py RUN [options of the engine] [options below]")
    p, q = SideProgram(), PathProgram(1.0, 1)                                          # for their defaults
    ap.add_argument("--mu-floor", type=float, default=0.0, help="friction at the floor (default 0)")
    ap.add_argument("--mu-lid", type=float, default=0.0, help="friction at the lid (default 0)")
    ap.add_argument("--plate-cells", type=int, default=0, help="plates of AM between walls and bed, so many cells thick (default 0: none; meant: 3)")
    ap.add_argument("--mu-plate", type=float, default=1.0, help="friction of the plates with every grain (default 1)")
    ap.add_argument("--shear-with-press", type=float, default=p.with_press, help="while loading: sideways speed / speed downwards (default 0)")
    ap.add_argument("--shear-after", type=float, default=p.after, help="after the target: sum of way / bed height (default 0)")
    ap.add_argument("--shear-after-speed", type=float, default=p.after_speed, help="its speed / lid speed of the loading (default 1)")
    ap.add_argument("--shear-keep", choices=KEEP, default=p.keep, help="what is kept meanwhile (default load)")
    ap.add_argument("--shear-angle", type=float, default=p.angle_deg, help="direction, degrees from x (default 0), also of the stages")
    ap.add_argument("--stage-a-gpa", type=float, default=None, help="path: load of stage A, below --target-gpa; stage B follows at --target-gpa for --hold-steps")
    ap.add_argument("--stage-a-steps", type=int, default=None, help="path: length of stage A, counted as --hold-steps")
    ap.add_argument("--stage-a-shear", type=float, default=q.a_shear, help="path: shear in stage A, sum of way / bed height (default 0)")
    ap.add_argument("--stage-b-shear", type=float, default=q.b_shear, help="path: shear in stage B (default 0)")
    ap.add_argument("--stage-speed", type=float, default=q.speed, help="path: sideways speed / lid speed of the loading (default 1)")
    ap.add_argument("--servo-mean-frames", type=int, default=q.servo_mean_frames, help="path: the servo looks at the mean load of so many frames (default 1: the last one, as E's)")
    ap.add_argument("--may-change", default=None, help="with --resume and --allow-change: what may differ from the state, names with commas between them (side.b_shear); anything else is refused")
    argv = sys.argv[1:] if argv is None else list(argv)
    a, rest = ap.parse_known_args(argv)
    if {"-h", "--help"} & set(rest):
        ap.print_help()
    side = SideProgram(a.shear_with_press, a.shear_after, a.shear_after_speed, a.shear_keep, a.shear_angle)
    stages = dict(a_shear=a.stage_a_shear, b_shear=a.stage_b_shear, speed=a.stage_speed, servo_mean_frames=a.servo_mean_frames)
    if a.stage_a_gpa is None and (a.stage_a_steps is not None or stages != {k: getattr(q, k) for k in stages}):
        ap.error("the options of the stages go with --stage-a-gpa")
    if a.stage_a_gpa is not None:
        if a.stage_a_steps is None or side != SideProgram(angle_deg=a.shear_angle):
            ap.error("--stage-a-gpa goes with --stage-a-steps, and not with the other program (--shear-with-press, --shear-after and their options)")
        side = PathProgram(a.stage_a_gpa, a.stage_a_steps, angle_deg=a.shear_angle, **stages)
    with names_in_engine(run_bed=functools.partial(run_bed, mu_floor=a.mu_floor, mu_lid=a.mu_lid, side=side, plate_cells=a.plate_cells, mu_plate=a.mu_plate,
                                                  may_change=None if a.may_change is None else tuple(a.may_change.split(",")))):
        return E.main(rest)


if __name__ == "__main__":
    sys.exit(main())
