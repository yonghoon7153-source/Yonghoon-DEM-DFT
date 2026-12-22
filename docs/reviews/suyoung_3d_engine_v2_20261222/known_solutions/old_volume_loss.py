#!/usr/bin/env python3
"""A finding about the locked old program (not a pass line of the engine).  DEVELOPMENT_DATA_ONLY, physics_result false.

Question  does the old program keep the volume of a point that yields?  J2 flow must not change it.
How       F of every point is read out of the locked program itself (its own trace call, as in scripts/test_suyoung_3d_engine_v2.py, class
          Legacy) after STEPS loading steps of the small CPU bed used there.  ln det F is compared with the volume change of the same motion,
          integrated in float64 from the velocity gradients of every step.  Those come from the new engine's legacy mode, which follows the
          old program to 3e-5 cell on this bed.
Reported  difference (drift of ln det F) per yielding step of SE points; the pressure the points believe in because of it = K x drift
The old program rebuilds F from its float32 singular vectors at every yielding step (its lines 4342-4371); the new engine adds the yield as
a small correction instead (test class Volume: 1e-8 per step or less).
"""
import argparse
import json
import os
import subprocess
import sys

import numpy as np

import common

STEPS = 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(common.HERE / "out"))
    ap.add_argument("--drive", default=None, help=argparse.SUPPRESS)
    a = ap.parse_args()
    common.engine()
    import test_suyoung_3d_engine_v2 as T
    if a.drive:
        T.LEGACY_STEPS = (STEPS,)
        return T.drive_old(a.drive)
    tmp = os.path.join(a.out, "_old_state.npz")
    os.makedirs(a.out, exist_ok=True)
    subprocess.run([sys.executable, "-B", "-W", "ignore", os.path.abspath(__file__), "--drive", tmp], check=True, stdout=subprocess.DEVNULL)
    ref = dict(np.load(tmp))
    os.remove(tmp)
    eng = common.engine()
    eng.start("cpu", threads=1)
    bed = eng.bed_from_packing(old_colours=True, mu_am_se=T.LEGACY_RUN["mu_am_se"], **T.LEGACY_BED)
    sim, clk = eng.Engine(bed, contact_rule="legacy_pairwise"), eng.clock(bed, platen_mach=T.LEGACY_RUN["platen_mach"])
    mat, se = bed.materials[1], bed.body_material[bed.body] == 1
    limit = mat.sigma_y_gpa / (np.sqrt(6.0) * mat.e_gpa / 2.0 / (1.0 + mat.nu))
    lndet, yields = np.zeros(sim.n_pts), np.zeros(sim.n_pts, int)
    for v in [0.0] + [-clk["v_wall"]] * STEPS:
        lndet += np.log(np.linalg.det(np.eye(3) + sim.dt * sim.C.to_numpy().astype(float)))
        sim.run(1, v)
        s = np.log(np.linalg.svd(sim.F.to_numpy().astype(float)[se], compute_uv=False))
        yields[se] += np.linalg.norm(s - s.mean(1, keepdims=True), axis=1) > limit * (1.0 - 1e-5)
    drift = np.log(np.linalg.det(ref[f"F{STEPS}"].astype(float))) - lndet
    many = se & (yields > 200)
    per, bulk = drift[many] / yields[many], mat.e_gpa / 3.0 / (1.0 - 2.0 * mat.nu)
    res = dict(points_se=int(se.sum()), points_with_more_than_200_yielding_steps=int(many.sum()), most_yielding_steps=int(yields.max()), drift_mean=float(drift[many].mean()),
               drift_per_yielding_step=float(per.mean()), spread=float(per.std()), drift_of_points_that_never_yielded=float(drift[se & (yields == 0)].mean()),
               drift_am=float(drift[~se].mean()), bulk_modulus_gpa=bulk, believed_pressure_gpa_after_10000_yielding_steps=float(-bulk * 1e4 * per.mean()),
               lid_pressure_gpa=float(ref[f"p{STEPS}"][:2].sum()))
    common.write("old_volume_loss", a.out, dict(bed=T.LEGACY_BED, run=T.LEGACY_RUN, steps=STEPS, locked_program_sha256=T.LOCKED_SHA256), "none (finding about the old program)", res, {})
    return 0


if __name__ == "__main__":
    sys.exit(main())
