#!/usr/bin/env python3
"""A small pressed bed is opened: grains that only push, grains that hold together with an energy, grains that never part.  DEVELOPMENT_DATA_ONLY, physics_result false.
README.md beside this file says what is asked.  The beds are those of the seam check (docs/data/suyoung_3d_seam_20261228/seam.py): NCM 2 um + electrolyte 1 um, 4 x 4 um, held at 300 MPa.

  python small_bed.py ARM BED STATES OUT      ARM: none | energy | never | none_slow | none_undamped ...; BED: whole | low0; STATES: folder of the seam runs; OUT: a new folder
  python small_bed.py read OUT [STATES]       the table; with STATES: also how far the grains have moved apart (stretch of the runner, scripts/suyoung_3d_stage5_release_run.py)
SEAM_CELLS as in the seam check (6 or 8 cells per electrolyte diameter)."""
import json
import os
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "docs/data/suyoung_3d_seam_20261228")]
SPEED = dict(fold_steps=3000, rest_steps=2000)                                    # one e-fold: ten passages of the wave through the lower bed
ARMS = {"none": {}, "energy": dict(bonds=dict(energy_j_m2=0.28)), "never": dict(bonds=dict(strength_gpa=1000.0)),
        "none_slow": dict(slow=2), "never_slow": dict(slow=2, bonds=dict(strength_gpa=1000.0)), "none_undamped": dict(damp=0.0), "strong": dict(bonds=dict(energy_j_m2=5.3)),
        "se_tied": dict(bonds=dict(strength_gpa=1000.0, kinds=("SE-SE",)), stops=(0.1, 0.05, 0.03, 0.01, 0.003))}       # electrolyte never parts from electrolyte, NCM parts from everything
ARMS.update(se_tied_whole=dict(ARMS["se_tied"], slow=2), none_whole=dict(slow=2, stops=ARMS["se_tied"]["stops"]))     # for BED whole, twice as high: twice the steps are the same speed


def run(arm, which, states, out):
    import seam
    import suyoung_3d_release_dev as R
    E, a = R.E, ARMS[arm]
    E.start("cpu", 1)
    bed = seam.jammed()
    if which != "whole":
        bed = seam.part_of(bed, seam.chosen(seam.places(bed), which))
    state = seam.last_state(states, which, "hold")
    st = seam.load(state)
    bonds = None if "bonds" not in a else R.bonds_of_state(bed, st["mx"], float(st["host"][0]), **a["bonds"])
    if bonds is not None:
        print(json.dumps(bonds["told"]), flush=True)
    k = a.get("slow", 1)
    program = R.ReleaseProgram(fold_steps=k * SPEED["fold_steps"], rest_steps=k * SPEED["rest_steps"], free_mach=0.0005 / k, **({"stops_gpa": a["stops"]} if "stops" in a else {}))
    pr = seam.PROGRAM
    rec = R.run_bed(bed, out, name=f"{which}_{arm}", target_gpa=pr["target_gpa"], platen_mach=pr["platen_mach"], slow_at=pr["slow_at"], slow_factor=pr["slow_factor"], hold_steps=pr["hold_steps"],
                    damp_hold=seam.DAMP_HOLD, damp_unload=a.get("damp", 0.05), stop_after="unload", max_unload_steps=60000, state_every_steps=0, resume=str(state), allow_change=f"opened: {arm}",
                    release=program, bonds=bonds, engine_options=dict(seam.RULES, n_colours=E.default_colours(bed)))
    q = rec["parts"][-1]
    print(json.dumps({k: q[k] for k in ("status", "schedule", "wall_s", "s_per_step", "changed")}), flush=True)
    return rec["exit_code"]


def read(out, states=None):
    import seam
    import suyoung_3d_release_dev as R
    import suyoung_3d_stage5_release_run as runner
    pressed = seam.jammed() if states else None
    for f in sorted(Path(out).glob("*.json")):
        rec = json.loads(f.read_text())
        q = rec["parts"][-1]
        told, frames = q.get("schedule") or {}, [json.loads(line) for line in open(f.parent / q["frames"])] if q["frames"] and (f.parent / q["frames"]).is_file() else []      # the parts before it lie with the pressed bed
        if not told.get("stops"):
            print(f.stem, rec["status"])
            continue
        start, which = told["height_start_um"], f.stem.split("_")[0]
        print(f"{f.stem}: {rec['status']}, held at {start:.4f} um")
        if states:
            bed, at = pressed if which == "whole" else seam.part_of(pressed, seam.chosen(seam.places(pressed), which)), seam.load(seam.last_state(states, which, "hold"))
        for s in R.stops_of(frames, start):
            am, se = s["axial_in"][:2], s["side_in"][:2]
            print(f"  {1e3 * s['lid_gpa']:7.2f} MPa (floor {1e3 * s['floor_gpa']:6.2f}, inside {1e3 * s['inside_gpa']:6.2f}): rise {s['rise_pct']:.3f} %, side {1e3 * s['side_gpa']:6.1f} MPa; "
                  f"axial / side stress in NCM {1e3 * am[0]:6.1f} / {1e3 * se[0]:6.1f}, in SE {1e3 * am[1]:6.1f} / {1e3 * se[1]:6.1f}" + (f"; tied {[round(b, 2) for b in s['bonds_um2']]} um2" if s["bonds_um2"] else ""))
        for g in sorted(f.parent.glob(f"{f.stem}.part*.state_end_*.npz"), key=lambda q: q.stat().st_mtime) if states else []:
            print(f"  {g.name.split('.state_end_')[1][:-4]:12s} grains apart by " + ", ".join(f"{k} {v:.2f} %" for k, v in runner.stretch(bed, at["x"], seam.load(g)["x"], float(at["host"][0])).items()))
        print(f"  lid free: rise {told['rise_free_pct'] if told['rise_free_pct'] is None else round(told['rise_free_pct'], 3)} %; opened in {told['opened_steps'] + told['steps_unload']} steps")


if __name__ == "__main__":
    if len(sys.argv) in (3, 4) and sys.argv[1] == "read":
        read(*sys.argv[2:])
    elif len(sys.argv) == 5 and sys.argv[1] in ARMS:
        Path(sys.argv[4]).mkdir(parents=True, exist_ok=True)
        sys.exit(run(*sys.argv[1:]))
    else:
        sys.exit(__doc__)
