"""A12: a MemoryError at every executed line of the observer's step bookkeeping (real short smoke run, 12c, s202, not an arm), at chosen
steps of the four phases.  Expected: TECH-resource everywhere (L343: MemoryError wherever it occurs), never TECH-tool."""
from common import *
import collections
r2 = T.r2
dt = cm.dt_cfl(12)
NS = (5, 8, 2, 2)
ph = [("PINCH", NS[0], dt, 0.0, -cm.V_B), ("DWELL", NS[1], dt, 0.0, 0.0), ("RELEASE", NS[2], dt, 0.0, cm.V_B), ("HOLD_FREE", NS[3], dt, 0.0, 0.0)]
gm = r2.build_stage3b_r2_cluster_geometry(seed=202, cells=12)
eng = cm.load_engine(ROOT)
code = drv.R3Observer.on_step.__code__
helpers = {drv.R3Observer._stats.__code__, drv.R3Observer._read_ke_from_core_frame.__code__, drv.R3Observer._read_e_scale.__code__, drv.la_b_violation.__code__, drv.la_b_ratio.__code__, drv.R3Observer.locate.__code__}
def run(step=None, nth=None):
    hit = [None]; cnt = [0]
    def local(frame, event, _a):
        if event == "line" and hit[0] is None:
            cnt[0] += 1
            if cnt[0] == nth:
                hit[0] = (frame.f_code.co_name, frame.f_lineno)
                raise MemoryError("synthetic")
        return local
    active = [False]
    def glob(frame, event, _a):
        c = frame.f_code
        if c is code and step is not None:
            active[0] = frame.f_locals["self"].real_calls == step
            return local if active[0] and hit[0] is None else None
        if c in helpers and active[0] and hit[0] is None:
            return local
        return None
    if step is not None: sys.settrace(glob)
    try:
        rec = drv.run_smoke(eng, cells=12, seed=202, phases=ph, y_blade0=float(gm["y_top0"]), y_b_end_snap=None)
    finally:
        sys.settrace(None)
    res = drv.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    return rec, res, hit[0]
t0 = time.time(); rec, res, _ = run(); print(VNAME, "control", res["class"], res["tech_reasons"][:2], f"{time.time()-t0:.2f}s", "P_dwell", rec["core_result_raw"]["P_dwell"])
tally, bad, total = collections.Counter(), [], 0
for step in (1, 3, 5, 6, 8, 9, 10, 13, 14, 16, 17):
    n = 0
    while True:
        n += 1
        rec, res, hit = run(step, n)
        if hit is None: break
        total += 1
        tally[res["class"]] += 1
        if res["class"] != "TECH_RESOURCE":
            bad.append((step, hit, res["class"], res["tech_reasons_tool"][:2]))
print(VNAME, "lines hit", total, dict(tally), f"{time.time()-t0:.0f}s")
g = collections.defaultdict(list)
for s, h, c, r in bad: g[(h, c, tuple(r))].append(s)
for k, v in list(g.items())[:20]: print("    not resource:", k, "steps", v)
