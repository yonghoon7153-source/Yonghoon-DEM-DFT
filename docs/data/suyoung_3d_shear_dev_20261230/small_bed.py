#!/usr/bin/env python3
"""Reads the three runs of the small bed (uniaxial, rubbing plates, rubbing plates and shear).  DEVELOPMENT_DATA_ONLY, physics_result false.

  python small_bed.py FOLDER [FOLDER ..]     table at the end of the loading and of the hold, at common lid pressures and at common porosities, for the runs uni, rub, shear in each folder
  bed_sh = shear of the bed itself (record bed_shear), to be compared with way / height of the lid: the rest is sliding at the plates.  nan: run made before that record

Plastic strain of the electrolyte = plastic work / (yield stress x its volume): exact for a material without hardening, as long as the active material does not yield (here it
stays elastic: 10 GPa).  It is the mean over all of the electrolyte.
"""
import json
from pathlib import Path
import sys

import numpy as np

RUNS = ("uni", "rub", "shear")


def frames(folder, name):
    """All frames of a run in order; of a part that another one went on from only those up to that state."""
    d = json.loads((folder / f"{name}.json").read_text())
    rows = []
    for q in d["parts"]:
        if q["used_to_step"] != 0:
            for line in (folder / q["frames"]).read_text().splitlines():
                fr = json.loads(line)
                if q["used_to_step"] is None or fr["steps"] <= q["used_to_step"]:
                    rows.append(fr)
    return d, rows


def volumes(d, rows):
    """Volume of the electrolyte / box area (um), from what the receipt says: AM and SE spheres."""
    b, s = d["bed"], d["parts"][-1]["settings"]
    r = rows[0]
    solid = (1.0 - r["porosity"]) * r["lid_height_um"]                             # um
    return solid, s["material_1_SE_sigma_y_gpa"], b


def table(folder):
    out = {}
    for name in RUNS:
        if not (folder / f"{name}.json").is_file():
            continue
        d, rows = frames(folder, name)
        solid, sy, b = volumes(d, rows)
        area = 16.0                                                                # um^2, 4 x 4
        se = b["n_se"] * np.pi / 6.0 * b["d_se_um"] ** 3
        lx = 4.0
        gone = [r["d_plastic"] * lx ** 3 / (sy * se) for r in rows]                # account in GPa x box length^3
        out[name] = dict(d=d, rows=rows, strain=np.array(gone), solid=solid, se=se / area)
    return out


def line(name, r, strain):
    side, floor = r.get("shear_lid_gpa", [0.0, 0.0]), r.get("shear_floor_gpa", [0.0, 0.0])
    p = max(r["p_lid_gpa"], 1e-9)
    share = lambda q: "  -  " if q is None else f"{q:.3f}"
    return (f"{name:6s} {r['phase']:5s} {r['steps']:6d} {1e3 * r['p_lid_gpa']:7.1f} {100 * r['porosity']:8.2f} {r['lid_height_um']:7.3f} {share(r['am_share_lid']):>6s} {share(r['am_share_inside']):>6s} {strain:8.3f} "
            f"{1e3 * side[0]:8.1f} {1e3 * side[1]:7.1f} {1e3 * floor[0]:8.1f} {side[0] / p:7.3f} {r.get('slipping_lid', 0):5.2f} {r.get('slipping_floor', 0):5.2f} {r.get('side_travel_um', [0])[0]:7.3f} {r.get('side_travel_um', [0])[0] / r['lid_height_um']:6.3f} {r.get('bed_shear', [float('nan')])[0]:6.3f} {r['unsolved']:5d}")


HEAD = "run    phase  steps lid MPa porosity  height AM lid AM ins plastic  lid x   lid y  floor x  / load  slips lid / floor  way um  /height bed_sh unsolved"


def at_pressure(rows, p):
    """Mean of the frames around the first time the lid pressure (mean of 5 frames) reaches p while loading."""
    load = [i for i, r in enumerate(rows) if r["phase"] == "load"]
    q = np.array([rows[i]["p_lid_gpa"] for i in load])
    if len(q) < 5:
        return None
    m = np.convolve(q, np.ones(5) / 5, "same")
    hit = np.flatnonzero(m[: len(m) - 2] >= p)
    return None if not len(hit) else load[hit[0]]


def at_porosity(rows, q):
    load = [i for i, r in enumerate(rows) if r["phase"] == "load"]
    hit = [i for i in load if rows[i]["porosity"] <= q]
    return hit[0] if hit else None


def mean_row(rows, i, n=2):
    part = rows[max(0, i - n): i + n + 1]
    out = dict(rows[i])
    for k in ("p_lid_gpa", "porosity", "lid_height_um", "am_share_lid", "am_share_inside", "slipping_lid", "slipping_floor"):
        v = [r[k] for r in part if r.get(k) is not None]
        out[k] = float(np.mean(v)) if v else None
    for k in ("shear_lid_gpa", "shear_floor_gpa"):
        out[k] = np.mean([r[k] for r in part], 0).tolist() if k in rows[i] else [0.0, 0.0]
    return out


def main(folders):
    for folder in map(Path, folders):
        runs = table(folder)
        print(f"\n{folder.name}: " + "; ".join(f"{k}: {q['d']['status']}, {sum(p.get('wall_s') or 0 for p in q['d']['parts']) / 60:.0f} min in {len(q['d']['parts'])} parts, {q['rows'][-1]['steps']} steps" for k, q in runs.items()))
        print("at the end of the loading (last frame) and of the hold\n" + HEAD)
        for name, q in runs.items():
            for phase in ("load", "hold"):
                i = [i for i, r in enumerate(q["rows"]) if r["phase"] == phase]
                if i:
                    print(line(name, mean_row(q["rows"], i[-1], 1), q["strain"][i[-1]]))
        print("at the same lid pressure while loading (means of 5 frames)\n" + HEAD)
        for p in (0.05, 0.10, 0.20, 0.29):
            for name, q in runs.items():
                i = at_pressure(q["rows"], p)
                if i is not None:
                    print(line(name, mean_row(q["rows"], i), q["strain"][i]))
        print("at the same porosity while loading (means of 5 frames)\n" + HEAD)
        for p in (0.35, 0.30, 0.27):
            for name, q in runs.items():
                i = at_porosity(q["rows"], p)
                if i is not None:
                    print(line(name, mean_row(q["rows"], i), q["strain"][i]))
        print("energy: lid down, lid sideways, plastic, friction of the grains, rubbing at the walls, left over (GPa um)")
        for name, q in runs.items():
            r = q["rows"][-1]
            print(f"{name:6s} " + " ".join(f"{4.0 * r[k]:9.4f}" for k in ("w_lid", "w_side", "d_plastic", "d_friction", "d_rub", "remainder")) + f"   left over / work {r['remainder'] / (r['w_lid'] + r['w_side']):+.3f}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["."])
