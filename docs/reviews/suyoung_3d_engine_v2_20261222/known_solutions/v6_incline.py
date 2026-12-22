#!/usr/bin/env python3
"""V6: a ball on a slope, rolling and sliding.  DEVELOPMENT_DATA_ONLY, physics_result false.

The slope is a slab of the ball's material that fills the periodic box and lies on the (frictionless) floor, so it is pushed along by the
ball; that is part of the rigid answer below.  Gravity acts on the ball only and is tilted by THETA: g (sin, 0, -cos).
Inputs   ball and slab E 140 GPa, nu 0.25, density 4.85 / 1.64, elastic; ball diameter CELLS cells, slab 4 cells thick; rho g D / E = 2e-3
         (Hertz: the ball sinks in by 0.03 R, contact radius 0.18 R); friction 0.25 (registered AM-AM)
Start    P = period of the bounce on the contact by Hertz.  1.5 P with g cos only and critical damping (the ball comes to rest on the slope),
         then damping off and g sin switched on smoothly (sin^2 over 1.5 P), then the measured part: until the rigid answer has moved the ball
         by half a diameter more
Measured acceleration of the ball relative to the slab = slope of a straight line through the relative speed against time in the measured
         part; spin rate from the points (reported: rim / centre acceleration is 1 when the ball rolls)
Rigid answer (m ball, M slab, theta 30 deg: friction needed is below 0.25 m g cos, rolls; theta 60 deg: it is above, slides)
         friction f = min(m g sin / (1 + m / M + 5/2), mu m g cos),   relative acceleration = g sin - f / m - f / M
Lines    [design V6] acceleration within 5 %
Earlier set-ups, given up because they do not ask the question (their numbers are in the notes):
  a  slab 1000 x denser than the ball so that it stays at rest: a node weighs the bodies by their mass there, so the outermost cell of the
     ball follows the slab and the ball rolls as if it were smaller (--slab-density shows it)
  b  ball let go when just touching (--drop): it bounces with the full static sink as amplitude, the contact is nearly free of load once per
     bounce and the ball slips and sticks by turns; the measured acceleration then depends on the part of the bounce one stops at
"""
import argparse
import math

import numpy as np

import common

E, NU, RHO, MU = 140.0, 0.25, 4.85 / 1.64, 0.25
LOAD = 2e-3                  # rho g D / E
LINE = 0.05


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--theta", type=float, required=True)
    ap.add_argument("--cells", type=int, default=16)
    ap.add_argument("--touch", choices=("none", "local_gap"), required=True)
    ap.add_argument("--load", type=float, default=LOAD, help="rho g D / E of the ball")
    ap.add_argument("--drop", action="store_true", help="let go when just touching, no settling")
    ap.add_argument("--slab-density", type=float, default=1.0, help="x density of the ball")
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    eng.start(a.arch, 1 if a.arch == "cpu" else None)
    ball, slab = eng.Material("ball", E, NU, 1e6, RHO), eng.Material("slab", E, NU, 1e6, a.slab_density * RHO)
    lx, th, thick = 1.5, math.radians(a.theta), 4.0 / a.cells
    g = a.load * E / (RHO * (1.0 / lx))                                   # engine units: lengths in box widths
    bed = eng.bed_from_bodies([eng.Sphere((0.5, 0.75, thick + 0.5), 0.5, 0, accel=(g * math.sin(th), 0.0, -g * math.cos(th))), eng.Box((0, 0, 0), (lx, lx, thick), 1)],
                              materials=(ball, slab), friction=((MU, MU), (MU, MU)), box_um=(lx, lx, thick + 1.3), cells_per_um=a.cells, lid_um=thick + 1.25)
    sim = eng.Engine(bed, touch_rule=a.touch, wall_touch_rule="local_gap")
    ratio = (math.pi / 6.0) / (lx * lx * thick) / a.slab_density                 # ball mass / slab mass
    need, limit = g * math.sin(th) / (1.0 + ratio + 2.5), MU * g * math.cos(th)     # friction / ball mass
    rolls = need <= limit
    exact = g * math.sin(th) - min(need, limit) * (1.0 + ratio)
    t_run, m = math.sqrt(2.0 * 0.5 / lx / exact), RHO * math.pi / 6.0 / lx ** 3
    sink = (0.75 * m * g * math.cos(th) * 2.0 * (1.0 - NU ** 2) / E) ** (2.0 / 3.0) * (0.5 / lx) ** (-1.0 / 3.0)      # Hertz, ball on a plane, both elastic
    period = 0.0 if a.drop else 2.0 * math.pi * math.sqrt(sink / (1.5 * g * math.cos(th)))
    t_rest, t_full = 1.5 * period, 3.0 * period
    t_end = t_full + t_run
    rows, tilt = [], None

    def gravity(part):
        nonlocal tilt
        if part != tilt:
            sim.b_acc.from_numpy(np.array([(g * math.sin(th) * part, 0.0, -g * math.cos(th)), (0.0, 0.0, 0.0)], dtype=np.float32))
            tilt = part

    def spin():
        x = sim._around(sim.points()[bed.body == 0] - sim.body_centre(0)) / lx
        v = sim.v.to_numpy()[bed.body == 0].astype(float)
        return float(np.cross(x, v - v.mean(0)).sum(0)[1] / (x[:, 0] ** 2 + x[:, 2] ** 2).sum())
    while sim.steps * sim.dt < t_end:
        now = sim.steps * sim.dt
        resting = now < t_rest
        gravity(0.0 if resting else 1.0 if now >= t_full else math.sin(0.5 * math.pi * (now + 10 * sim.dt - t_rest) / (t_full - t_rest)) ** 2)
        sim.damping = 2.0 * 2.0 * math.pi / period * sim.dt if resting else 0.0
        sim.run(20, 0.0)
        fr = sim.frame()
        rows.append((sim.steps * sim.dt, sim.body_velocity(0)[0], sim.body_velocity(1)[0], sim.body_centre(0)[2], fr["remainder"], spin()))
    r = np.array(rows)
    use = r[:, 0] > (0.25 * t_end if a.drop else t_full)
    fit = lambda y: float(np.polyfit(r[use, 0], r[use, y], 1)[0])
    acc = fit(1) - fit(2)
    height = (r[use, 3].mean() - thick - 0.5) * a.cells
    rim = float(fit(5) * 0.5 / lx / acc)
    res = dict(points=sim.n_pts, steps=sim.steps, motion="rolls" if rolls else "slides", exact_over_g=exact / g, measured_over_g=acc / g, relative_error=acc / exact - 1.0,
               hertz_sink_cells=sink / sim.dx, hertz_contact_radius_cells=math.sqrt(sink * 0.5 / lx) / sim.dx, bounce_period_steps=period / sim.dt, rim_over_centre_acceleration=rim, ball_rides_at_cells=float(height), ball_over_slab_mass=ratio, up_down_cells=float(np.ptp(r[use, 3]) * a.cells))
    name = f"v6_{'roll' if rolls else 'slide'}_{a.theta:g}deg_{a.cells}c_pair-{a.touch}" + ("" if a.slab_density == 1.0 else f"_slab{a.slab_density:g}x") + ("" if a.load == LOAD else f"_load{a.load:g}") + ("_drop" if a.drop else "")
    common.write(name, a.out, dict(e_gpa=E, nu=NU, rho=RHO, friction=MU, theta_deg=a.theta, rho_g_D_over_E=a.load, cells_per_diameter=a.cells, touch_rule=a.touch, slab_density_ratio=a.slab_density, start="let go when just touching" if a.drop else "at rest on the slope, then tilted smoothly"),
                 f"|a / a_exact - 1| <= {LINE}", res, {"V6": bool(abs(res["relative_error"]) <= LINE)})


if __name__ == "__main__":
    main()
