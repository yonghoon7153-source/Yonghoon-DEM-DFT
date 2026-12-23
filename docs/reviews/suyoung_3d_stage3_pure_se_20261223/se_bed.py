"""Pilot (DEVELOPMENT_DATA_ONLY): one small bed of SE alone, grains placed at random or on the old lattice, pressed with the new engine on the CPU."""
import argparse, hashlib, json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts"))
import suyoung_3d_engine_v2 as eng
import suyoung_3d_stage4_dev as s3d


def random_pack(n, lx, ly, phi, seed, d=1.0, clear=0.02):
    """n grains one after the other at random places without overlap (periodic x, y); refuses when it cannot place all."""
    lz = n * math.pi / 6 * d ** 3 / (phi * lx * ly)
    rng, P = np.random.default_rng(seed), np.empty((n, 3))
    k = 0
    for _ in range(4000 * n):
        q = np.array([rng.uniform(0, lx), rng.uniform(0, ly), rng.uniform(d / 2 + clear, lz - d / 2 - clear)])
        e = P[:k] - q
        e[:, 0] -= lx * np.round(e[:, 0] / lx)
        e[:, 1] -= ly * np.round(e[:, 1] / ly)
        if k == 0 or (e ** 2).sum(1).min() >= (d + clear) ** 2:
            P[k] = q
            k += 1
            if k == n:
                return P, lz
    raise SystemExit(f"REFUSED: only {k} of {n} grains placed")


p = argparse.ArgumentParser()
for a, t, v in (("--name", str, None), ("--mu", float, 0.0), ("--sy", float, 0.30), ("--seed", int, 101), ("--cells", int, 6), ("--mach", float, 0.02), ("--n", int, 210), ("--lx", float, 5.0),
                ("--phi", float, 0.30), ("--place", str, "random"), ("--threads", int, 1), ("--hold", int, 400)):
    p.add_argument(a, type=t, default=v)
p.add_argument("--resume", default=None)
p.add_argument("--colours", type=int, default=None)
a = p.parse_args()
if a.place == "random":
    c, lz = random_pack(a.n, a.lx, a.lx, a.phi, a.seed)
else:                                                            # the old pure-SE function, with the height that gives about as many grains
    lz = a.n * math.pi / 6 / (0.30 * a.lx * a.lx)
    q = s3d.generate_loose_3d_sphere_packing(a.lx, a.lx, lz, d_se_um=1.0, target_phi=0.45, seed=a.seed)
    c = q["centers_um"]
print("grains", len(c), "start height", round(lz, 3), "um  pack", hashlib.sha256(np.ascontiguousarray(c).tobytes()).hexdigest()[:16], flush=True)
eng.start("cpu", threads=a.threads)
se = eng.material_se(sigma_y_gpa=a.sy)
bed = eng.bed_from_bodies([eng.Sphere(tuple(x), 0.5, 0) for x in c], materials=(se,), friction=[[a.mu]], box_um=(a.lx, a.lx, math.ceil(lz) + 1), cells_per_um=a.cells, lid_um=float(c[:, 2].max()) + 0.5 + 0.5 / a.cells)
bed.info.update(d_se_um=1.0, place=a.place, seed=a.seed, n_se=len(c), n_am=0, cells_per_d_se=a.cells)
r = eng.run_bed(bed, Path(a.name), name=a.name, target_gpa=0.30, platen_mach=a.mach, stop_after="hold", hold_steps=a.hold, damp_hold=0.05,
                engine_options=dict(contact_rule="simultaneous", touch_rule="local_gap", wall_touch_rule="local_gap", **({"n_colours": (a.colours,)} if a.colours else {})), resume=a.resume)
f = r["frames"]
hit = next((x for x in f if x["phase"] == "hold"), None)
print(json.dumps(dict(status=r["parts"][-1]["status"], frames=len(f), porosity_first_hold=hit and hit["porosity"], p_first=hit and hit["p_lid_gpa"], porosity_end=f[-1]["porosity"], p_end=f[-1]["p_lid_gpa"],
                      height_end=f[-1]["lid_height_um"], s_per_step=r["parts"][-1]["s_per_step"], steps=f[-1]["steps"])))
