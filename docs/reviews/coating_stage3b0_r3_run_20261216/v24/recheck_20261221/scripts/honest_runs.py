"""Honest short runs (smoke scale, seed 202, cells 12): a non-finite state injected by the test module's own hook,
run twice -> attempt classes and the arm's final class.  Same script on v2.3 and v2.4."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, math
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False, default=str))
eng = t.cm.load_engine(t.REPO)
dt = 0.5 * t.cm.dt_cfl(12)
def env_complete():
    e = d.env_record()
    if not e.get("blas_core"):
        e["blas_core"], e["blas_core_status"] = "SyntheticCore", "OK"
    if not e.get("cpu_model"):
        e["cpu_model"] = "Synthetic CPU"
    return e
from unittest import mock
E = env_complete()
for label, inj, n in [("nan at 3", {3: "nan"}, 6), ("inf at 3", {3: math.inf}, 6), ("nan at 5 of 5", {5: "nan"}, 5)]:
    atts = []
    with mock.patch.object(d, "env_record", lambda: dict(E)):
        for att in (1, 2):
            log = {}
            rec = d.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", n, dt, 0.0, -t.cm.V_B)], y_blade0=t.r2.Y_BLADE0_R2,
                              y_b_end_snap=None, attempt=att, test_hook=t._hook_inject_energy(inj, log))
            rr = d.build_run_record(rec["arm_id"], attempt=att, cause=d.cause_from_status(rec["status"]) if hasattr(d, "cause_from_status") else "EXCEPTION",
                                    env_key=d.env_key(rec["env"]), input_pin=d.code_pin(), **({"exception": rec["exception"]} if rec.get("exception") else {}))
            try:
                res = d.classify_attempt(rec, rr, None, check_identity=False)
            except Exception as exc:
                show(label, att=att, error=type(exc).__name__ + ":" + str(exc)[:100]); res = None
            if res:
                atts.append(res)
                ex = rec.get("exception") or {}
                show(label, att=att, status=rec["status"], timing=ex.get("timing"), cls=res["class"], tool=res["tech_reasons_tool"][:3],
                     kinds=sorted({(r["path"], r["kind"], r.get("step")) for r in rec["nonfinite_records"] if r["site"] == "step"})[:6])
    if len(atts) == 2:
        fin = d.resolve_arm(atts)
        show(label + " final", cls=fin["class"], det=fin.get("deterministic_fail"), gate=fin.get("fail_gate"), same_id=atts[0].get("identity") == atts[1].get("identity"))
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
