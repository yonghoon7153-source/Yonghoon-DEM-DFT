#!/usr/bin/env python3
"""V3 and V5: elastic spheres between two plates.  DEVELOPMENT_DATA_ONLY, physics_result false.  Written before the first run.

Problem 'one'  one sphere between floor and lid.       d = 2 R - lid height = lid travel since the true touch  (tests the walls)
Problem 'two'  two equal spheres on top of each other. d = 2 R - distance of the mass centres     (tests the pair contact)
In both the sphere is pressed equally from two sides, so force and d belong together as in
  Hertz: F = 4/3 E / (1 - nu^2) sqrt(R) (d / 2)^1.5.
Hertz is a small-depth formula.  hertz_reference.json holds the force of the same sphere from finite elements with the engine's
elastic law (F_fe / F_hertz at flattening d / 2 / R); its excess over Hertz is the finite-size error of Hertz at that depth.

Inputs   elastic AM: E 140 GPa, nu 0.25, density 4.85 / 1.64 (registered), yield 1e6 GPa (never reached); friction 0.25;
         diameter 1 um = CELLS cells; box 1.25 diameters wide, periodic; lid speed MACH x pressure wave speed, no damping;
         start: open gaps of START_GAP cells at the contact under test (one: at floor and lid; two: between the spheres, half of it at
         the walls), so that a rule that pushes too early shows it; every sphere already moves with its final mean speed (one: 1/2,
         two: 1/4 and 3/4 of the lid), then all gaps close at the same time and gently
Guide    after every frame (20 steps) the rigid motion of each sphere is set right: no sideways speed, no spin, and a fifth of the
         deviation of its mean vertical speed from the even one (parts of the lid speed as above) is taken away (24 cells; 1 / cells).
         Hertz and finite elements ask for a pressed column that stays upright and does not swing.  Without the guide (first run,
         --free; 24 cells, Mach 0.01) the two spheres rolled off sideways on opening, and the column swung: one swing lasts as long as
         the contact edge needs from one ring of grid nodes to the next, the force went up and down by 5 %.
Measured F = mean of lid and floor load of a frame, d at the middle of the frame;  energy the guide takes away / work of the lid
Lines    [design V3] |F / F_hertz - 1| <= 5 % for every frame with d >= 2 cells, and smaller with smaller cells
         [added]     the same line against the finite-element force of the same problem
         [design V5] (--unload) work given back on opening >= 95 % of the work put in; lid load never negative, zero after parting
"""
import argparse
import json
import math

import numpy as np

import common

E, NU, RHO = 140.0, 0.25, 4.85 / 1.64
FRICTION = 0.25
WIDTH = 1.25                 # box side / diameter
FROM_CELLS = 2.0
START_GAP = 3.0
LINE = 0.05
LINE_WORK = 0.95


def fe_over_hertz(flat):
    r = json.loads((common.HERE / "hertz_reference.json").read_text())
    x, y = np.array([0.0] + r["flattening_per_side_over_R"]), np.array([1.0] + r["nu_0.25"]["force_over_hertz"])
    return np.interp(np.sqrt(flat), np.sqrt(x), y)            # the excess starts like sqrt(depth)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--problem", choices=("one", "two"), required=True)
    ap.add_argument("--cells", type=int, required=True)
    ap.add_argument("--touch", choices=("none", "local_gap"), default="local_gap")
    ap.add_argument("--wall-touch", choices=("none", "local_gap", "mirror"), default="local_gap")
    ap.add_argument("--mach", type=float, default=0.005)
    ap.add_argument("--depth-cells", type=float, required=True, help="last d")
    ap.add_argument("--start-gap", type=float, default=START_GAP, help="cells (1 is enough for 'local_gap')")
    ap.add_argument("--unload", action="store_true")
    ap.add_argument("--free", action="store_true", help="no guide")
    ap.add_argument("--shift-cells", type=float, nargs=3, default=(0.0, 0.0, 0.0), help="place of the spheres on the grid (x, y; z must be 0)")
    ap.add_argument("--arch", default="cpu")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--gpu-mem-gb", type=float, default=None)
    ap.add_argument("--tag", default="")
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    eng.start(a.arch, a.threads, a.gpu_mem_gb)
    mat = eng.Material("AM_elastic", E, NU, 1e6, RHO)
    cp, _ = eng.wave_speeds(mat)
    v, n = a.mach * cp, 1 if a.problem == "one" else 2
    h = 1.0 / a.cells
    place = (0.5 * WIDTH + a.shift_cells[0] * h, 0.5 * WIDTH + a.shift_cells[1] * h)
    part, g0 = [0.5] if n == 1 else [0.25, 0.75], a.start_gap * h
    heights, top = ([0.5 + g0], 1.0 + 2.0 * g0) if n == 1 else ([0.5 + 0.5 * g0, 1.5 + 1.5 * g0], 2.0 + 2.0 * g0)
    bed = eng.bed_from_bodies([eng.Sphere((*place, heights[i]), 0.5, 0, velocity=(0.0, 0.0, -part[i] * v)) for i in range(n)], materials=(mat,),
                              friction=((FRICTION,),), box_um=(WIDTH, WIDTH, top + 0.1), cells_per_um=a.cells, lid_um=top)
    sim = eng.Engine(bed, touch_rule=a.touch, wall_touch_rule=a.wall_touch)
    R, area, star = 0.5 * a.cells, (WIDTH * a.cells) ** 2, E / (1.0 - NU ** 2)
    rows, low, aside, taken = [], 0.0, 0.0, 0.0
    of, keep = [bed.body == b for b in range(n)], 1.0 - 0.2 * 24.0 / a.cells

    def depth():
        if n == 1:
            return (1.0 - (sim.z_lid - bed.z_floor) * bed.lx_um) * a.cells
        c = [sim.body_centre(b) for b in (0, 1)]
        return (1.0 - (c[1][2] - c[0][2])) * a.cells

    def guide(speed):
        """Takes sideways speed, spin and part of the swing out of the rigid motion of every sphere; returns the energy taken away."""
        x, v0, C = sim.points(), sim.v.to_numpy(), sim.C.to_numpy()
        new, gone = v0.copy(), 0.0
        for b, m in enumerate(of):
            r = sim._around(x[m] - sim.body_centre(b)) / bed.lx_um
            mean = v0[m].astype(float).mean(0)
            spin = np.cross(r, v0[m] - mean).sum(0) / (2.0 / 3.0 * (r ** 2).sum())
            even = part[b] * speed
            want = np.array([0.0, 0.0, even + keep * (mean[2] - even)])
            new[m] = v0[m] - mean - np.cross(spin, r) + want
            C[m] -= np.array([[0.0, -spin[2], spin[1]], [spin[2], 0.0, -spin[0]], [-spin[1], spin[0], 0.0]], dtype=np.float32)
            gone += 0.5 * RHO * bed.body_pvol[b] * float((v0[m].astype(float) ** 2).sum() - (new[m].astype(float) ** 2).sum())
        sim.v.from_numpy(new)
        sim.C.from_numpy(C)
        return gone

    def frame(speed, phase):
        nonlocal low, aside, taken
        d0 = depth()
        sim.run(20, speed)
        fr = sim.frame()
        low = min(low, fr["p_lid_min_gpa"])
        if n == 2:
            aside = max(aside, float(np.linalg.norm((sim.body_centre(1) - sim.body_centre(0))[:2])) * a.cells)
        if not a.free:
            taken += guide(speed)
        rows.append((dict(load=0, unload=1)[phase], 0.5 * (d0 + depth()), fr["p_lid_gpa"] * area, fr["p_floor_gpa"] * area, fr["w_lid"], fr["remainder"], fr["e_kinetic"]))
        return fr

    fr, stopped, pressed = sim.frame(), "", False
    try:
        while depth() < a.depth_cells:
            fr = frame(-v, "load")
        w_in, travel, aside_load, taken_load, pressed = fr["w_lid"], 0.0, aside, taken, True
        while a.unload and travel < a.depth_cells * n + 3.0:                 # opens 3 cells beyond the height at which all touched ('none' still pushes at 2)
            fr = frame(+v, "unload")
            travel += 20 * v * sim.dt * bed.nx
    except eng.EngineStop as exc:
        stopped = f"{exc} while {'opening' if pressed else 'pressing'}, d = {rows[-1][1]:.2f} cells"
        print(stopped, flush=True)
        if not pressed:
            w_in, aside_load, taken_load = fr["w_lid"], aside, taken
    r = np.array(rows)
    up = r[r[:, 0] == 0]
    d, F = up[:, 1], 0.5 * (up[:, 2] + up[:, 3])
    with np.errstate(divide="ignore", invalid="ignore"):
        hz = F / (4.0 / 3.0 * star * math.sqrt(R) * np.maximum(d, 0.0) / 2.0 * np.sqrt(np.maximum(d, 0.0) / 2.0))      # inf before the touch
    fe = hz / fe_over_hertz(np.maximum(d, 0.0) / 2.0 / R)
    use = d >= FROM_CELLS
    res = dict(points=sim.n_pts, frames=len(up), window_cells=[FROM_CELLS, round(float(d[-1]), 3)],
               worst_against_hertz=float(np.abs(hz[use] - 1).max()), mean_against_hertz=float((hz[use] - 1).mean()),
               worst_against_fe=float(np.abs(fe[use] - 1).max()), mean_against_fe=float((fe[use] - 1).mean()),
               hertz_own_error_in_window=[float(q) for q in fe_over_hertz(np.array([d[use][0], d[-1]]) / 2.0 / R) - 1],
               at_cells={f"{q:g}": [round(float(np.interp(q, d[d > 0], hz[d > 0])), 4), round(float(np.interp(q, d[d > 0], fe[d > 0])), 4)] for q in np.arange(0.5, d[-1], 0.5)},
               load_begins_at_d_cells=float(d[np.argmax(F > 1e-3 * F.max())]), lid_floor_difference=float(np.abs(up[use, 2] - up[use, 3]).max() / F.max()),
               sideways_cells=aside_load, guide_takes_of_lid_work=taken_load / w_in, stopped=stopped)
    passed = {"V3 against Hertz": bool(res["worst_against_hertz"] <= LINE), "V3 against finite elements": bool(res["worst_against_fe"] <= LINE)}
    if a.unload and pressed:
        back = r[r[:, 0] == 1]
        res.update(sideways_cells_unload=aside, guide_takes_of_lid_work_all=taken / w_in, work_back=float((w_in - fr["w_lid"]) / w_in), lowest_lid_load=float(low), lid_load_at_end=float(back[-1, 2]),
                   opens_at_d_cells=float(back[np.argmax(back[:, 2] <= 1e-6 * F.max()), 1]))
        passed["V5"] = bool(res["work_back"] >= LINE_WORK and low >= 0.0 and back[-1, 2] == 0.0 and not stopped)
    name = f"v3_{a.problem}_{a.cells}c_pair-{a.touch}_wall-{a.wall_touch}{'_unload' if a.unload else ''}{'_free' if a.free else ''}{a.tag}"
    common.write(name, a.out, dict(e_gpa=E, nu=NU, rho=RHO, friction=FRICTION, cells_per_diameter=a.cells, box_diameters=WIDTH, start_gap_cells=a.start_gap, mach=a.mach, depth_cells=a.depth_cells,
                                   shift_cells=list(a.shift_cells), touch_rule=a.touch, wall_touch_rule=a.wall_touch, guide=not a.free, dt=sim.dt),
                 dict(hertz=f"|F/F_hertz - 1| <= {LINE} for d >= {FROM_CELLS} cells", fe=f"|F/F_fe - 1| <= {LINE} for d >= {FROM_CELLS} cells", v5=f"work back >= {LINE_WORK}, no pull"),
                 res, passed)
    keep = r[:: max(1, len(r) // 250)]
    np.savetxt(f"{a.out}/{name}.csv", keep, delimiter=",", fmt="%.6g", header="phase(0 load 1 unload),d_cells,F_lid_GPa_cell2,F_floor_GPa_cell2,w_lid,remainder,e_kinetic", comments="")


if __name__ == "__main__":
    main()
