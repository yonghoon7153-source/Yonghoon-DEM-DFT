"""Honest +inf / 1e300 state change at step 3 without the test hook's injection log (that log is a test-only leaf),
run twice: attempt classes and final.  Same script on v2.3 and v2.4."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, math
from unittest import mock
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False, default=str))
eng = t.cm.load_engine(t.REPO)
dt = 0.5 * t.cm.dt_cfl(12)
E = d.env_record()
E.setdefault("blas_core", None)
if not E.get("blas_core"):
    E["blas_core"], E["blas_core_status"] = "SyntheticCore", "OK"
if not E.get("cpu_model"):
    E["cpu_model"] = "Synthetic CPU"
def hook_for(k, tgt):
    def hook(obs, *, call, mass, gv, k_before, ret, vxb, vyb, dt_ph, phase, phase_step):
        if call != k:
            return
        i = int(t.np.argmax(mass)); m = float(mass[i]); v = float(gv[i, 0])
        gv[i, 0] = math.copysign(math.sqrt(v * v + 2.0 * float(tgt) / m), v if v != 0.0 else 1.0)
    return hook
for label, k, tgt in [("inf at 3 (no log)", 3, math.inf), ("1e300 at 3", 3, 1e300)]:
    atts = []
    with mock.patch.object(d, "env_record", lambda: dict(E)):
        for att in (1, 2):
            rec = d.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -t.cm.V_B)], y_blade0=t.r2.Y_BLADE0_R2,
                              y_b_end_snap=None, attempt=att, test_hook=hook_for(k, tgt))
            rr = d.build_run_record(rec["arm_id"], attempt=att, cause=d.cause_from_status(rec["status"]),
                                    env_key=d.env_key(rec["env"]), input_pin=d.code_pin(), **({"exception": rec["exception"]} if rec.get("exception") else {}))
            res = d.classify_attempt(rec, rr, None, check_identity=False)
            atts.append(res)
            show(label, att=att, status=rec["status"], cls=res["class"], tool=res["tech_reasons_tool"][:4],
                 recs=sorted({(r["site"], r["path"], r["kind"]) for r in rec["nonfinite_records"]})[:8])
    fin = d.resolve_arm(atts)
    show(label + " final", cls=fin["class"], det=fin.get("deterministic_fail"), gate=fin.get("fail_gate"))
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
