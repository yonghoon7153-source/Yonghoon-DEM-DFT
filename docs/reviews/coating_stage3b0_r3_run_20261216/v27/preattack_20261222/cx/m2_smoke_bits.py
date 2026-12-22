"""(마) the same short smoke runs (not an arm; seeds s202 / s101) with either tool version: every number of the receipt written as hex."""
from common import *
import numpy as np
r2 = T.r2
def hexall(o):
    if isinstance(o, bool) or o is None or isinstance(o, (int, str)): return o
    if isinstance(o, float): return o.hex()
    if isinstance(o, dict): return {k: hexall(v) for k, v in o.items() if k not in ("elapsed_s", "ms_per_step", "code_sha256", "input_pin")}
    if isinstance(o, (list, tuple)): return [hexall(v) for v in o]
    return str(o)
eng = cm.load_engine(ROOT)
res = {}
for cells, seed, ns in ((12, 202, (300, 200, 80, 80)), (12, 101, (300, 201, 80, 80)), (18, 202, (120, 80, 40, 40))):
    dt = cm.dt_cfl(cells)
    ph = [("PINCH", ns[0], dt, 0.0, -cm.V_B), ("DWELL", ns[1], dt, 0.0, 0.0), ("RELEASE", ns[2], dt, 0.0, cm.V_B), ("HOLD_FREE", ns[3], dt, 0.0, 0.0)]
    gm = r2.build_stage3b_r2_cluster_geometry(seed=seed, cells=cells)
    t0 = time.time()
    rec = drv.run_smoke(eng, cells=cells, seed=seed, phases=ph, y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
    res[f"{cells}c_s{seed}"] = hexall(rec)
    print(VNAME, cells, seed, rec["status"], rec["steps_done"], rec["core_result_raw"]["P_dwell"], rec["observer"]["loads_observed"]["P_dwell"], f"{time.time()-t0:.1f}s", drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)["class"])
(W / "out" / f"m2_{VER}.json").write_text(json.dumps(res, sort_keys=True, indent=1))
