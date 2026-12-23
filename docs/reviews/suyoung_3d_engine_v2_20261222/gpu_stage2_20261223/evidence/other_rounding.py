#!/usr/bin/env python3
"""How far apart are two runs of the small bed of V7 when only the way of rounding is another one?  DEVELOPMENT_DATA_ONLY, physics_result false.

A card divides and takes logarithms with other last digits than a processor, in every step; the 'shaken' runs of V7 differ from the base only at the start.  This gives the
size to expect for the line "GPU against CPU" of plan.md, on a processor alone.
  python3 other_rounding.py run fast_math_off OUT       the base run with Taichi's fast_math switched off (one thread, about 10 minutes)
  python3 other_rounding.py run three_threads OUT       the base run on three threads: float32 sums in another order than on one thread (about 8 minutes; two such runs came out the same to
                                                        the bit, so the order is a fixed one here; on a card it need not be)
  python3 other_rounding.py compare FOLDER ..           against the committed base run (one thread, fast_math on)
"""
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
KNOWN = HERE.parent.parent / "known_solutions"
NAME = "v7_{}_pair-local_gap_wall-local_gap.csv"


def run(what, out):
    sys.path.insert(0, str(KNOWN))
    import common
    common.engine()
    import taichi as ti
    import v7_numbering as v7
    if what == "fast_math_off":
        init = ti.init
        ti.init = lambda **k: init(**k, fast_math=False)
    Path(out).mkdir(parents=True, exist_ok=True)
    v7.run("base", "local_gap", "local_gap", out, "cpu", 3 if what == "three_threads" else 1)


def compare(folders):
    read = lambda f: np.genfromtxt(f, delimiter=",", names=True, skip_header=1)
    base, runs = read(KNOWN / "out" / NAME.format("base")), {}
    for k in ("shake1", "shake2", "shake3"):
        runs[f"committed {k}"] = read(KNOWN / "out" / NAME.format(k))
    for f in folders:
        runs[Path(f).name] = read(Path(f) / NAME.format("base"))
    say = lambda name, d: print(f"{name:40s} rms {1e6 * np.sqrt(np.mean(d ** 2)):6.3f} kPa, largest in one frame {1e6 * np.abs(d).max():6.2f} kPa")
    print(f"lid pressure against the committed base run, 360 frames, pressure at the end {1e3 * base['p_lid_gpa'][-20:].mean():.0f} MPa")
    for name, q in runs.items():
        assert np.array_equal(q["lid_height_um"], base["lid_height_um"])
        say(name, q["p_lid_gpa"] - base["p_lid_gpa"])
    names = [Path(f).name for f in folders]
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            say(f"{b} against {a}", runs[b]["p_lid_gpa"] - runs[a]["p_lid_gpa"])


if __name__ == "__main__":
    run(sys.argv[2], sys.argv[3]) if sys.argv[1] == "run" else compare(sys.argv[2:])
