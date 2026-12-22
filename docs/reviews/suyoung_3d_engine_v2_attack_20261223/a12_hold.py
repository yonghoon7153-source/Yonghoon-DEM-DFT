#!/usr/bin/env python3
"""Attack 3 / 8: what is the bed's state "at the end of the hold"?  The command line's own lid program at the planned lid speed (Mach 0.0025), target 0.30 GPa, tiny bed of a8_cli.py
(4 cells; after pressing about 2.3 um high), hold of 4000 reference steps, so that every shorter hold can be read from the same run.  The planned hold (400 reference steps) lasts 1.3
times a pressure wave needs through the planned bed (10 um); the table gives the lid and floor pressure and the AM share after 1.3 crossings of this bed, after 400 reference steps, and
at the end.  Damping 0 as in the command line.  One argument: the wall rule (mirror, local_gap).
"""
import io
import json
import sys
from contextlib import redirect_stdout

import numpy as np

from lab import OUT, eng, write

D = OUT.parent / "states" / "a12"
BED = ["--cells", "4", "--seed", "102", "--lx", "3", "--ly", "3", "--lz", "4.5", "--d-am", "1.5", "--n-am", "4", "--colours", "4", "16", "--touch", "local_gap", "--threads", "1", "--list-fraction", "1.0"]


def main():
    wall = sys.argv[1]                                                  # mirror or local_gap
    with redirect_stdout(io.StringIO()):
        eng.main(["RUN", "--name", f"slow_{wall}", "--out", str(D), *BED, "--target-gpa", "0.30", "--mach", "0.0025", "--hold-steps", "4000", "--max-load-steps", "60000", "--stop-after", "unload", "--wall-touch", wall])
    r = json.loads((D / f"slow_{wall}.json").read_text())
    f = r["frames"]
    hold = [q for q in f if q["phase"] == "hold"]
    n0 = r["schedule"]["steps_load"]
    dt, cp = r["dt"], eng.wave_speeds(eng.material_se())[0]
    dt_ref = 0.2 * (1.0 / 6.0 / 3.0) / cp                              # 6 cells per um, box 3 um = 1
    cross = hold[0]["lid_height_um"] / 3.0 / cp / dt
    pick = {}
    for name, n in (("just before the hold", 0), ("1.3 crossings of this bed", 1.3 * cross), ("400 reference steps", 400 * dt_ref / dt), ("4000 reference steps", 1e9)):
        q = ([k for k in f if k["phase"] == "load"][-1:] if n == 0 else [k for k in hold if k["steps"] - n0 <= n + 20])[-1]
        pick[name] = dict(steps=q["steps"] - n0, p_lid=q["p_lid_gpa"], p_floor=q["p_floor_gpa"], am_share_lid=q["am_share_lid"], am_share_floor=q["am_share_floor"], porosity=q["porosity"], kinetic_over_w=q["e_kinetic"] / q["w_lid"], slip_over_w=q["d_slip"] / q["w_lid"], remainder_over_w=q["remainder"] / q["w_lid"])
    p = np.array([[q["steps"] - n0, q["p_lid_gpa"], q["p_floor_gpa"], q["am_share_lid"], q["am_share_floor"], q["porosity"], q["lid_height_um"]] for q in hold])
    np.savetxt(OUT / f"a12_hold_{wall}.csv", p[::4], delimiter=",", fmt="%.6g", header="step_of_hold,p_lid,p_floor,am_share_lid,am_share_floor,porosity,lid_um", comments="")
    res = dict(status=r["status"], schedule=r["schedule"], steps_per_crossing=cross, lowest_lid_pressure_in_the_hold=float(p[:, 1].min()), highest=float(p[:, 1].max()), unsolved=sum(q["unsolved"] for q in f), iterated=sum(q["iterated"] for q in f), read=pick, target=0.30)
    write(f"a12_hold_{wall}", dict(bed=BED, wall=wall, results=res))
    print(json.dumps(res, indent=1), flush=True)


if __name__ == "__main__":
    main()
