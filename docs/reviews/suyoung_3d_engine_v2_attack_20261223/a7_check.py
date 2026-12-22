"""Does a7_bed_counts.py count neighbours and colours as the engine does?  40 SE spheres dropped at random (no overlap), 8 cells; first the engine's own painting, then the count of a7."""
import json
import subprocess
import sys

import numpy as np

if len(sys.argv) == 1:
    from lab import OUT, eng
    eng.start("cpu", 1)
    rng, c = np.random.default_rng(5), []
    while len(c) < 40:
        q = rng.uniform((0, 0, 0.5), (4, 4, 4.0))
        if all(np.linalg.norm([(q[0] - p[0] + 2) % 4 - 2, (q[1] - p[1] + 2) % 4 - 2, q[2] - p[2]]) > 1.0 for p in c):
            c.append(q)
    bed = eng.bed_from_bodies([eng.Sphere(tuple(q), 0.5, 0) for q in c], materials=(eng.material_se(),), friction=((0.0,),), box_um=(4.0, 4.0, 4.6), cells_per_um=8, lid_um=4.55)
    sim = eng.Engine(bed, n_colours=(20,))
    near = sim.near.to_numpy() > 0
    near |= near.T
    for k in range(1, 40):
        try:
            eng.paint(near, k)
            break
        except eng.EngineStop:
            pass
    np.savez(OUT / "a7_check.npz", c=np.array(c), near=near, k=k)
    print(subprocess.run(["python3", __file__, "count"], capture_output=True, text=True).stdout)
else:
    import os
    from pathlib import Path
    import a7_bed_counts as a7
    out = Path(os.environ.get("ATTACK_OUT", Path(__file__).resolve().parent / "out"))
    d = np.load(out / "a7_check.npz")
    lab = a7.label(d["c"], np.full(40, 0.5), 0, 4.0, 4.6, 16)
    keep = {}
    old = a7.engine_paint
    def spy():
        paint, stop = old()
        def p(near, k):
            keep["near"] = near
            return paint(near, k)
        return p, stop
    a7.engine_paint = spy
    r = a7.colours(lab, 16, 8, 0, 40, 4.0)
    mine, theirs = keep["near"], d["near"]
    res = json.dumps(dict(engine=dict(neighbour_pairs=int(theirs.sum() // 2), colours_needed=int(d["k"])), a7=dict(neighbour_pairs=int(mine.sum() // 2), colours_needed=r["SE"]["colours_needed"]), pairs_that_differ=int((mine != theirs).sum() // 2)))
    print(res)
    (out / "a7_check.json").write_text(res + "\n")
    (out / "a7_check.npz").unlink()
