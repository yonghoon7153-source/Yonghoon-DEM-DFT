"""CA27-13 without any integration: is the s404 guard on when the test module is only imported (as v27/evidence/scripts/honest_sets.py does)?
The locked core is replaced by a counter first, so nothing is ever stepped here."""
from common import *
calls = []
def stop(*a, **k):
    calls.append(1)
    raise RuntimeError("stand-in core: nothing is integrated")
s3b = T.s3b
print("guard after a plain import of the test module:", T._S404_GUARD)
with mock.patch.object(s3b, "_run_multifield_7disk_core", stop):
    gm = T.r2.build_stage3b_r2_cluster_geometry(seed=404, cells=12)
    dt = cm.dt_cfl(12)
    rec = drv.run_smoke(cm.load_engine(ROOT), cells=12, seed=404, phases=[("PINCH", 1, dt, 0.0, -cm.V_B)], y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
print("run_smoke(seed=404) reached the core entry:", len(calls), "time(s) - no guard stopped it (status", rec["status"] + ")")
src = (W / "sealed/v27/evidence/scripts/honest_sets.py").read_text()
print("honest_sets.py: seeds", src.split("for cells, seed in ")[1].split(":")[0], "| calls setUpModule:", "setUpModule" in src, "| stand-in core:", "_run_multifield_7disk_core" in src)
import re
print("steps per s404 smoke:", sum(int(x) for x in re.findall(r'\("(?:PINCH|DWELL|RELEASE|HOLD_FREE)", (\d+), dt', src)), "x 2 versions; outputs that carry its load value:", [f for f in ("honest_sets_v26.txt", "honest_sets_v27.txt") if "s404 · COMPLETE · P_dwell" in (W / "sealed/v27/evidence" / f).read_text()])
