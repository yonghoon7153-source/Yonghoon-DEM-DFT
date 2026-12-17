"""PA counterexamples (records / classification).  Synthetic receipts only (test helpers); no MPM step; no s404 core.
Run: cd <wt> && PYTHONDONTWRITEBYTECODE=1 python3 -B <this>"""
import copy, json, math, sys, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short

vals = T.s202_values()
spec7 = d.spec_by_tag()["R7"]
n_dw = [p for p in spec7["phases"] if p[0] == "DWELL"][0][1]
n_pi = [p for p in spec7["phases"] if p[0] == "PINCH"][0][1]
w_start = d.dwell_window_first_step(n_dw)
b = {n: (lo, hi) for n, lo, hi in d.phase_bounds(spec7["phases"])}
emit("info", n_pinch=n_pi, n_dwell=n_dw, w_start=w_start, bounds=b)

def cl(tag, rec, rr="auto"):
    return T.classify(d, tag, rec, rr)

def two(tag, mk):
    r1 = cl(tag, mk(1), T.run_record(d, tag, attempt=1))
    r2 = cl(tag, mk(2), T.run_record(d, tag, attempt=2))
    fin = d.resolve_arm([r1, r2])
    return r1, r2, fin

W = 1.0e-22

def base_pos(attempt=1, extra=(), obs_mut=None, core_mut=None):
    def cm_(c):
        T.set_ledger_positive(c, blade=W)
        if core_mut: core_mut(c)
    return T.make_receipt(d, "R7", vals=vals["R7"], attempt=attempt, core_mut=cm_,
                          rows=[T.row("PINCH", 7, 7, W)], extra_records=list(extra), obs_mut=obs_mut)

# control: positive row, no records
r = cl("R7", base_pos()); emit("C00_control_positive_row", **short(r))

# ---- C03: a step record that contradicts a finite positive row at the same step
for path in ("K_after", "w_blade", "j_bn"):
    mk = lambda att, p=path: base_pos(att, extra=[T.nf_step(p, "PINCH", 7, 7)])
    r1, r2, fin = two("R7", mk)
    emit("C03_record_vs_finite_row_same_step", path=path, first=short(r1), final_class=fin["class"],
         deterministic_fail=fin.get("deterministic_fail"), fail_gate=fin.get("fail_gate"), expected="TECH_TOOL (record contradiction, never FAIL)")

# ---- C04: step record whose step does not match (phase, phase_step) in the phase table
pinch_step = 3
mk = lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("j_bn", "DWELL", w_start, pinch_step)])
r1, r2, fin = two("R7", mk)
emit("C04a_dwell_record_with_pinch_step", first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"),
     expected="TECH_TOOL (step/phase contradict the phase table)")
# record names a phase that is not in the table
mk = lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("w_blade", "NOT_A_PHASE", 3, 3)])
r1, r2, fin = two("R7", mk)
emit("C04b_unknown_phase_name", first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"), expected="TECH_TOOL")
# record names an unknown step field
mk = lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("no_such_field", "PINCH", 3, 3)])
r1, r2, fin = two("R7", mk)
emit("C04c_unknown_step_path", first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"), expected="TECH_TOOL")
# record step beyond the planned steps (and beyond real_projection_calls)
big = int(spec7["planned_steps"]) + 5
mk = lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("w_blade", "HOLD_FREE", 10**6, big)])
r1, r2, fin = two("R7", mk)
emit("C04d_step_beyond_plan", first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"), expected="TECH_TOOL")
# phase_step beyond that phase's length
mk = lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("w_blade", "PINCH", n_pi + 1, n_pi + 1)])
r1, r2, fin = two("R7", mk)
emit("C04e_phase_step_beyond_phase", first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"), expected="TECH_TOOL")

# ---- C05: a DWELL j_bn record inside the window with an inconsistent step masks a P_dwell tamper
orig = T.make_receipt(d, "R7")["core_result_raw"]["P_dwell"]
def tamper(att, ps):
    rec = T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, core_mut=lambda c: c.__setitem__("P_dwell", orig * (1 + 2**-40)),
                         extra_records=[T.nf_step("j_bn", "DWELL", w_start, ps)])
    rec["observer"]["loads_observed"]["P_dwell"] = orig
    return rec
for lab, ps in (("consistent_step", b["DWELL"][0] + w_start - 1), ("pinch_step", 7)):
    r = cl("R7", tamper(1, ps))
    emit("C05_dwell_window_record_masks_P_dwell_tamper", step_kind=lab, **short(r))

# ---- C06: type attacks on counters / record fields
def obs_set(k, v):
    return lambda o: o.__setitem__(k, v)
for k, v in (("memory_errors", True), ("memory_errors", 1.0), ("internal_errors", False), ("n_viol_b", False),
             ("real_projection_calls", float(1)), ("positive_rows_dropped", True), ("extra_call_failures_dropped", True)):
    try:
        r = cl("R7", T.make_receipt(d, "R7", vals=vals["R7"], obs_mut=obs_set(k, v)))
        emit("C06_counter_type", key=k, value=repr(v), **short(r))
    except Exception as e:
        emit("C06_counter_type", key=k, value=repr(v), error=type(e).__name__ + ":" + str(e)[:120])
for fld, v in (("phase_step", True), ("step", True), ("phase_step", 3.0), ("step", "3"), ("kind", "NaN"), ("phase", " PINCH")):
    rec_ = T.nf_step("w_blade", "PINCH", 3, 3)
    rec_[fld] = v
    try:
        r = cl("R7", T.make_receipt(d, "R7", vals=vals["R7"], extra_records=[rec_]))
        emit("C06_record_field_type", field=fld, value=repr(v), **short(r))
    except Exception as e:
        emit("C06_record_field_type", field=fld, value=repr(v), error=type(e).__name__)

# ---- C07: run record field types
for k, v in (("attempt", True), ("attempt", 1.0), ("job_id", "\u0661\u0662\u0663"), ("job_id", "123\n"), ("cause", "NORMAL "),
             ("input_pin", d.code_pin().upper())):
    rr = T.run_record(d, "R7", attempt=1)
    rr[k] = v
    try:
        r = cl("R7", T.make_receipt(d, "R7", vals=vals["R7"]), rr)
        emit("C07_run_record_type", key=k, value=repr(v), **short(r))
    except Exception as e:
        emit("C07_run_record_type", key=k, value=repr(v), error=type(e).__name__ + ":" + str(e)[:100])

# ---- C08: row field attacks (bool / int-valued float / negative zero) with otherwise valid totals
def rows_mut(fn):
    def m(o):
        fn(o["positive_rows"][0])
    return m
for lab, fn in (("n_mass_bool", lambda r_: r_.__setitem__("n_mass_nodes", True)),
                ("step_float", lambda r_: r_.__setitem__("step", 7.0)),
                ("phase_step_float", lambda r_: r_.__setitem__("phase_step", 7.0)),
                ("j_bn_negzero", lambda r_: r_.__setitem__("j_bn", -0.0)),
                ("phase_lower", lambda r_: r_.__setitem__("phase", "pinch"))):
    try:
        r = cl("R7", base_pos(obs_mut=rows_mut(fn)))
        emit("C08_row_field", sub=lab, **short(r))
    except Exception as e:
        emit("C08_row_field", sub=lab, error=type(e).__name__ + ":" + str(e)[:100])

# ---- C09: identity = first record only: same first record, different later records -> FAIL?
def mk_pair(att):
    extra = [T.nf_step("w_blade", "PINCH", 3, 3)]
    if att == 1:
        extra.append(T.nf_step("w_blade", "PINCH", 9, 9))
    else:
        extra.append(T.nf_step("K_after", "DWELL", 2, b["DWELL"][0] + 1, kind="+inf"))
    return T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=extra)
r1, r2, fin = two("R7", mk_pair)
emit("C09_same_first_record_different_rest", final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"),
     expected="registration 6-4: same reason/field/phase/step/kind of the pre-sanitize record (wording: the record) - judged on first only")

# ---- C04f: the same contradiction classes inside a full nine-arm suite on disk (verdict level)
import tempfile
from pathlib import Path as _P
bad = T.nf_step("no_such_field", "NOT_A_PHASE", 10**6, int(spec7["planned_steps"]) + 5)
suite = {t: [T._v2_att(d, t, 1)] for t in T.TAGS}
suite["R7"] = [T._v2_att(d, "R7", i, extra_records=[dict(bad)]) for i in (1, 2)]
with tempfile.TemporaryDirectory() as td:
    root = _P(td)
    T._v2_write(d, root, suite)
    summ = d.make_summary(root, wall_s=0)
    inp = d.load_out(root)
    emit("C04f_suite_verdict_from_contradictory_record_twice", verdict=summ["verdict"], reasons=summ.get("reasons"),
         r7=(summ.get("arms") or {}).get(spec7["arm_id"], {}).get("class"), verified=d.verify_summary(summ, inp)["pass"],
         expected="3B0_R3_TECH_HOLD (TECH-tool never becomes FAIL)")
