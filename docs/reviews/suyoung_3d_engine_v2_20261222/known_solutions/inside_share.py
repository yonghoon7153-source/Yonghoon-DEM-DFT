#!/usr/bin/env python3
"""Share of the vertical load inside a pressed bed, from a saved state, slice by slice.  DEVELOPMENT_DATA_ONLY, physics_result false.

Two uses.  (1) A check of the engine's read-outs am_share_inside and p_inside_gpa that shares no code with them: NumPy, float64, eigenvalues of
F F^T instead of the engine's singular values.  (2) The share is no single number in a thin bed: it follows the part of the section that AM fills.
Balance is the test of the reading: every slice must carry about the pressure of the walls.

  python3 inside_share.py STATE.npz RUN.json      (state and receipt of the small bed, command in bed_gaps.py)
"""
import argparse
import json

import numpy as np

import common

BED = dict(cells_per_d_se=6, seed=101, lx_um=4.0, ly_um=4.0, lz_um=5.5, d_am_um=2.0, n_am_target=4)
LINE = 1e-4                                                                       # engine against NumPy, relative (float32 strain in the state)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("state")
    ap.add_argument("receipt")
    ap.add_argument("--slices", type=int, default=10)
    ap.add_argument("--out", default=str(common.HERE / "out"))
    a = ap.parse_args()
    eng = common.engine()
    bed = eng.bed_from_packing(**BED)
    with np.load(a.state, allow_pickle=False) as st:
        if str(st["bed"]) != bed.fingerprint(materials=False):
            raise SystemExit("the state belongs to another bed")
        z, F, z_lid, steps = st["x"][:, 2] - bed.z_floor, st["F"].astype(float) + np.eye(3), float(st["host"][0]), int(st["host"][1])
    kind, vol, h = bed.body_material[bed.body], bed.body_pvol[bed.body], z_lid - bed.z_floor
    mu, lam = (np.array([m.e_gpa / 2 / (1 + m.nu) if k == 0 else m.e_gpa * m.nu / (1 + m.nu) / (1 - 2 * m.nu) for m in bed.materials])[kind] for k in (0, 1))
    w, U = np.linalg.eigh(np.einsum("pij,pkj->pik", F, F))
    e = 0.5 * np.log(w)
    push, pressed = -vol * (lam * e.sum(1) + 2.0 * mu * (U[:, 2, :] ** 2 * e).sum(1)), vol * np.linalg.det(F)

    def part(lo, hi):
        """(load / section, share of AM in it, part of the slice filled by AM and by SE) between two heights, in parts of the lid height."""
        s, room = (z >= lo * h) & (z < hi * h), (hi - lo) * h * bed.area
        load, full = ([float(q[s & (kind == k)].sum() / room) for k in (0, 1)] for q in (push, pressed))
        return dict(load_gpa=sum(load), am_share=load[0] / sum(load), filled_by_am=full[0], filled_by_se=full[1])
    mine, n = part(0.25, 0.75), a.slices
    row = next(q for q in eng.read_frames(a.receipt) if q["steps"] == steps)
    off = dict(am_share_inside=row["am_share_inside"] / mine["am_share"] - 1.0, p_inside_gpa=row["p_inside_gpa"] / mine["load_gpa"] - 1.0,
               solid_fraction=row["solid_fraction"] / float(pressed.sum() / (bed.area * h)) - 1.0)
    slices = [dict(height=[i / n, (i + 1) / n], **part(i / n, (i + 1) / n)) for i in range(n)]
    walls = {k: row[k] for k in ("steps", "phase", "lid_height_um", "p_lid_gpa", "p_inside_gpa", "p_floor_gpa", "am_share_lid", "am_share_inside", "am_share_floor", "porosity", "solid_fraction", "beyond_floor_pct", "beyond_lid_pct")}
    common.write("inside_share", a.out, dict(bed=BED, am_diameters_high=row["lid_height_um"] / BED["d_am_um"]), f"engine and NumPy agree within {LINE:g}", dict(engine_over_numpy_minus_1=off, frame=walls, slices=slices),
                 dict(inside_share=bool(max(abs(q) for q in off.values()) <= LINE)))
    for q in slices:
        print("%.1f - %.1f of the height: AM fills %.2f, SE %.2f; load %.3f GPa, AM share %.2f" % (*q["height"], q["filled_by_am"], q["filled_by_se"], q["load_gpa"], q["am_share"]))


if __name__ == "__main__":
    main()
