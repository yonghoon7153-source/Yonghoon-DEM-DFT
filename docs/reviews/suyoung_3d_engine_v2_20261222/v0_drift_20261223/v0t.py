"""V0 for part of a turn on N processor threads: drift of the momentum per step.   usage: v0t.py <threads> <parts of 0.1 turn> [label]"""
import math, sys
sys.path.insert(0, "docs/reviews/suyoung_3d_engine_v2_20261222/known_solutions"); sys.path.insert(0, "scripts")
import numpy as np, common
threads, parts = int(sys.argv[1]), int(sys.argv[2])
eng = common.engine(); eng.start("cpu", threads)
CELLS = 16; mat = eng.Material("SE_elastic", 22.06, 0.36, 1e6, 1.0); cp, _ = eng.wave_speeds(mat); omega = 0.05 * cp / (0.5 / 1.5)
bed = eng.bed_from_bodies([eng.Sphere((0.9, 0.75, 1.0), 0.5, 0, velocity=(0.05 * cp, 0.02 * cp, -0.004 * cp), spin=(0.0, 0.6 * omega, 0.8 * omega))], materials=(mat,), friction=((0.0,),), box_um=(1.5, 1.5, 2.0), cells_per_um=CELLS, lid_um=1.95)
sim = eng.Engine(bed)
if len(sys.argv) > 3 and sys.argv[3] == "shuffle":
    q = np.random.default_rng(3).permutation(sim.n_pts)
    for f in (sim.x, sim.v, sim.C, sim.F, sim.body):
        f.from_numpy(f.to_numpy()[q])
p0 = np.array(sim.frame()["momentum"]); steps = int(math.ceil(2 * math.pi / (omega * sim.dt)))
print("threads", threads, "serial code", sim.serial, "dt", sim.dt, "p0/m", p0 / (sim.n_pts * float(sim.b_mass[0])))
for i in range(parts):
    sim.run(steps // 10, 0.0); p = np.array(sim.frame()["momentum"])
    print(sim.steps, "momentum change %.2e" % (np.abs(p - p0).max() / np.linalg.norm(p0)), "each part", np.array2string((p - p0) / np.linalg.norm(p0), precision=2), "per step %.1e" % ((np.dot(p, p0) / np.dot(p0, p0) - 1) / sim.steps), flush=True)
