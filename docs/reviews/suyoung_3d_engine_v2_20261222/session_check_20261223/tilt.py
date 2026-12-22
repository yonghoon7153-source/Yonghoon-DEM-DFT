"""My own test: does the force of a contact depend on how the pair lies in the grid?  Two equal elastic spheres fly at each other along d and bounce.
Same speed, same resolution, other directions d and other places inside a cell.  No wall is touched, no gravity: the answer must not depend on d.
usage: tilt.py REPO cells touch speed/c out.json [dirs...]"""
import json, os, sys, math, time
os.environ["TI_SKIP_VERSION_CHECK"] = "ON"
sys.path.insert(0, sys.argv[1] + "/scripts"); sys.dont_write_bytecode = True          # argv[1] = the repository
import numpy as np
import suyoung_3d_engine_v2 as eng
cells, touch, speed, out = int(sys.argv[2]), sys.argv[3], float(sys.argv[4]), sys.argv[5]
threads = int(os.environ.get("THREADS", "1"))
DIRS = {"001": (0, 0, 1), "101": (1, 0, 1), "111": (1, 1, 1), "123": (1, 2, 3), "110": (1, 1, 0)}
names = sys.argv[6:] or list(DIRS)
mat = eng.Material("EL", 10.0, 0.25, 1e6, 1.0)                  # never yields
c = eng.wave_speeds(mat)[0]
D, R = 1.0, 0.5
res = {}
for name in names:
    eng.start("cpu", threads)
    d = np.array(DIRS[name], float); d /= np.linalg.norm(d)
    box = 2.75
    mid = np.array([box / 2 + 0.013, box / 2 + 0.007, box / 2 + 0.003])
    gap = 1.0 / cells                                          # one cell between the surfaces at the start
    h = 0.5 * (D + gap)
    v = 0.5 * speed * c
    bodies = [eng.Sphere(tuple(mid - h * d), R, 0, tuple(v * d)), eng.Sphere(tuple(mid + h * d), R, 0, tuple(-v * d))]
    bed = eng.bed_from_bodies(bodies, materials=(mat,), friction=[[0.0]], box_um=(box, box, box), cells_per_um=cells, lid_um=box)
    sim = eng.Engine(bed, touch_rule=touch, wall_touch_rule="none")
    # engine lengths are per box side: speeds are in sqrt(GPa/rho), lengths in box units
    M = sim.body_mass(0); mu = M / 2
    rows, t0 = [], time.time()
    n_per = 5
    vrel0 = float((sim.body_velocity(0) - sim.body_velocity(1)) @ d)
    ke0 = None
    for f in range(4000):
        sim.run(n_per, 0.0)
        fr = sim.frame()
        v0, v1 = sim.body_velocity(0), sim.body_velocity(1)
        dx = sim.body_centre(1) - sim.body_centre(0); dx = sim._around(dx[None])[0]
        dist = float(np.linalg.norm(dx))
        rows.append((sim.steps * sim.dt, dist, float((v0 - v1) @ d), float(np.linalg.norm((v0 - v1) - ((v0 - v1) @ d) * d)), fr["e_kinetic"] + fr["e_elastic"], fr["unsolved"], float(np.linalg.norm(fr["momentum"]))))
        if rows[-1][2] < 0 and dist > D + 1.5 / cells:
            break
    a = np.array(rows)
    t, dist, vr, vt, en = a[:, 0], a[:, 1], a[:, 2], a[:, 3], a[:, 4]
    F = -mu * np.gradient(vr, t)                               # force between the bodies
    k = int(np.argmin(dist))
    res[name] = dict(cells=cells, touch=touch, speed_over_c=speed, largest_approach_cells=float((D - dist.min()) * cells), largest_force=float(F.max()), rebound=float(-vr[-1] / vrel0),
                     contact_time=float(t[F > 1e-3 * F.max()][-1] - t[F > 1e-3 * F.max()][0]), sideways_speed=float(vt.max() / vrel0), energy_end_over_start=float(en[-1] / en[0]), energy_max_over_start=float(en.max() / en[0]),
                     unsolved=float(a[:, 5].sum()), momentum=float(a[:, 6].max() / (M * abs(vrel0))), steps=sim.steps, wall_s=round(time.time() - t0, 1),
                     curve=[(float((D - x) * cells), float(y)) for x, y in zip(dist[:k + 1], F[:k + 1])])
    q = res[name]
    print(name, {kk: (round(vv, 5) if isinstance(vv, float) else vv) for kk, vv in q.items() if kk != "curve"}, flush=True)
json.dump(res, open(out, "w"))
