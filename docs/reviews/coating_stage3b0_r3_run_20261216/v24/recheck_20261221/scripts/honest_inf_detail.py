"""Detail of the honest +inf run: which observer record trips OBSERVER_RECORD_AT_NON_VALUE_LEAF (same on v2.3 / v2.4)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, math
d = t._drv()
t.setUpModule()
eng = t.cm.load_engine(t.REPO)
dt = 0.5 * t.cm.dt_cfl(12)
for inj in ({3: math.inf}, {3: 1e300}):
    rec = d.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -t.cm.V_B)], y_blade0=t.r2.Y_BLADE0_R2,
                      y_b_end_snap=None, test_hook=t._hook_inject_energy(inj, {}))
    print("inj", {k: str(v) for k, v in inj.items()}, "status", rec["status"])
    for r in rec["nonfinite_records"]:
        if r["site"] != "step":
            print("  rec", json.dumps(r, sort_keys=True))
    ob = rec["observer"]
    pp = ob["per_phase"]["PINCH"]
    print("  per_phase", json.dumps({k: (str(v) if isinstance(v, float) else v) for k, v in pp.items()}, sort_keys=True))
    print("  obs sum", ob.get("sum_pos_blade_observed"), "rows", [(r["step"], r["w_blade"]) for r in ob.get("positive_rows", [])][:3])
    print("  la", json.dumps(ob.get("loads_observed"), default=str)[:300])
    print("  ratio", ob.get("ratio_max_b"), "viol", ob.get("n_viol_b"), [ (v["step"], v["w_blade"]) for v in ob.get("viol_rows", [])][:3])
t.tearDownModule()
