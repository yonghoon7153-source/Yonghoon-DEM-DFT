"""Honest in-process cuts while a positive row is being written (energy injected by the test module's own hook).
Positions are found by source text, so the same script runs on v2.3 and v2.4.  No OS signal."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import sys, json
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False))
with open(d.__file__, encoding="utf-8") as fh:
    src = fh.read().splitlines()
def find(pat, after="def on_step"):
    start = next(i for i, s in enumerate(src) if after in s)
    for i in range(start, len(src)):
        if pat in src[i]:
            return i + 1
    return None
POS = {
    "pos_npos": find('st["n_w_blade_positive"] += 1'),
    "pos_sum": find('st["sum_w_blade_positive"] += w'),
    "pos_nmass": find("n_mass = int(np.count_nonzero("),
    "pos_maxset": find('st["max_w_blade_positive"] = w'),
    "pos_maxstep": find('st["max_at_step"] = step'),
    "pos_ulp": find('st["ulp_ratio_at_max"] = '),
    "pos_rowcap": find("if len(self.pos_rows) < POS_ROW_CAP:"),
    "pos_append": find('self.pos_rows.append({"phase": name'),
}
eng = t.cm.load_engine(t.REPO)
lim = 1e-12 * 7.0 * t.cm.U_REF
def run(kind, k, label, inj):
    line = POS[label]
    fired = {"n": 0}
    def watch(fr, event, arg):
        if fr.f_code.co_filename != d.__file__:
            return None
        if fr.f_code.co_name == "on_step" and event == "line" and fr.f_lineno == line and fr.f_locals["self"].real_calls == k:
            sys.settrace(None)
            fired["n"] += 1
            if kind == "MemoryError":
                raise MemoryError("test")
            raise d.TerminationSignal("synthetic")
        return watch
    log = {}
    dt = 0.5 * t.cm.dt_cfl(12)
    try:
        if kind != "none":
            sys.settrace(watch)
        try:
            rec = d.run_smoke(eng, cells=12, seed=202, phases=[("PINCH", 6, dt, 0.0, -t.cm.V_B)], y_blade0=t.r2.Y_BLADE0_R2,
                              y_b_end_snap=None, test_hook=t._hook_inject_energy(inj, log))
        finally:
            sys.settrace(None)
    except Exception as exc:
        ex = d.attribute_exception(exc, core_returned=False)
        show(kind, label=label, k=k, fired=fired["n"], report_error=type(exc).__name__, timing=ex["timing"],
             classified_exception=d.classify_exception(ex))
        return
    ob = rec["observer"]
    e = rec.get("exception") or {}
    pp = (ob.get("per_phase") or {}).get("PINCH") or {}
    a = d.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    show(kind, label=label, k=k, fired=fired["n"], timing=e.get("timing"), steps=e.get("steps_done"),
         calls=ob["real_projection_calls"], extra=ob["extra_observation_calls"], ph_calls=ob["calls_by_phase"],
         npos=pp.get("n_w_blade_positive"), max_step=pp.get("max_at_step"), rows=[r["step"] for r in ob.get("positive_rows", [])],
         me=ob.get("memory_errors"), ie=ob.get("internal_errors"), cls=a["class"], tool=a["tech_reasons_tool"][:4],
         core=rec["core_result_raw"] is not None, action=d.resolve_arm([a]).get("next_action"))
inj = {2: 3.0 * lim, 3: 5.0 * lim, 4: 2.0 * lim}
run("none", 0, "pos_npos", inj)
for kind in ("signal", "MemoryError"):
    for lab in POS:
        run(kind, 3, lab, inj)
    run(kind, 2, "pos_append", inj)
    run(kind, 4, "pos_rowcap", inj)
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
