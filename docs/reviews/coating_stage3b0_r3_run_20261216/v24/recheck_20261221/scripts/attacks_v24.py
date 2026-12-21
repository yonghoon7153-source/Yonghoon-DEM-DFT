"""Attacks on the v2.4 guards (HOLD classes): forms of the signal waiver, row maximum, stored sums, record forms,
summary run fields and environment-change reasons/keys.  Synthetic receipts only; same input on v2.3 and v2.4."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, copy, math, tempfile
from pathlib import Path
from unittest import mock
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False, default=str))
SP = d.spec_by_tag()
def one(tag, label, rec, rr):
    try:
        r = d.classify_attempt(rec, rr, SP[tag])
    except Exception as exc:
        show(label, error=type(exc).__name__ + ":" + str(exc)[:80]); return None
    show(label, cls=r["class"], tool=r["tech_reasons_tool"][:3], action=d.resolve_arm([r]).get("next_action"))
    return r
def pair(label, atts, tag="R7"):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s[tag] = atts
    aid = SP[tag]["arm_id"]
    try:
        inp = {SP[j]["arm_id"]: k for j, k in s.items()}
        first = d.resolve_suite(inp)["results"][aid][0]
        v = t._v21_suite(d, s)
    except Exception as exc:
        show(label, error=type(exc).__name__ + ":" + str(exc)[:80]); return
    end = v["per_arm"][tag]
    show(label, first=first["class"], reasons=first["tech_reasons_tool"][:3], final=end["class"],
         det=end.get("deterministic_fail", False), verdict=v["verdict"], verify_rc=v["verify_rc"])
def twice(label, tag="R7", **kw):
    pair(label, [t._v2_att(d, tag, i, **kw) for i in (1, 2)], tag)

# ---- 1. signal waiver: forms of the bound fields (records need the waiver: lone j_bt at the cut call)
n = t._R7_R5
sig = t._v23_signal_ex(d)
ok = dict(sig, timing="IN_STEP", steps_done=n, phase="RELEASE", phase_step=5)
REC = [t.nf_step("j_bt", "RELEASE", 5, n)]
def cut(label, ex=ok, recs=REC, calls=n, extra=None, core="absent"):
    rec, rr = t._v23_exc_receipt(d, "R7", recs, calls=calls, ex=ex, obs_extra=extra)
    if core != "absent":
        rec["core_result_raw"] = core
    one("R7", label, rec, rr)
cut("W control IN_STEP prefix")
cut("W steps_done float", dict(ok, steps_done=float(n)))
cut("W phase_step float", dict(ok, phase_step=5.0))
cut("W phase_step True", dict(ok, phase_step=True))
cut("W phase trailing space", dict(ok, phase="RELEASE "))
cut("W KeyboardInterrupt", dict(ok, type="KeyboardInterrupt"))
cut("W MemoryError type", dict(ok, type="MemoryError"))
cut("W extra float 2n", extra={"extra_observation_calls": float(2 * n)})
cut("W extra 2n-1", extra={"extra_observation_calls": 2 * n - 1})
cut("W calls_by_phase RELEASE 4", extra={"calls_by_phase": {**d.expected_calls(n, None, SP["R7"]["phases"])["per_phase"], "RELEASE": 4}})
cut("W calls_by_phase HOLD_FREE 1", extra={"calls_by_phase": {**{k: v for k, v in d.expected_calls(n, None, SP["R7"]["phases"])["per_phase"].items() if v > 0}, "HOLD_FREE": 1}})
cut("W calls_by_phase extra key", extra={"calls_by_phase": {**{k: v for k, v in d.expected_calls(n, None, SP["R7"]["phases"])["per_phase"].items() if v > 0}, "X": 0}})
cut("W record step float", recs=[dict(t.nf_step("j_bt", "RELEASE", 5, n), step=float(n))])
cut("W record at n-1 (earlier step)", recs=[t.nf_step("j_bt", "RELEASE", 4, n - 1)])
cut("W two calls' records", recs=[t.nf_step("j_bt", "RELEASE", 4, n - 1), t.nf_step("j_bt", "RELEASE", 5, n)])
cut("W memory_errors 1 + on_step entry", extra={"memory_errors": 1, "extra_call_failures": [{"step": n, "phase": "RELEASE", "phase_step": 5, "which": "on_step", "type": "MemoryError"}], "extra_call_failures_dropped": 0})
cut("W core {}", core={})
# repeat: two IN_STEP signal receipts then nothing else (attempt limit)
atts = []
for i in (1, 2):
    rec, rr = t._v23_exc_receipt(d, "R7", REC, calls=n, ex=ok, attempt=i)
    atts.append(dict(attempt=i, receipt=rec, run_record=rr))
pair("W signal twice", atts)
atts = []
for i in (1, 2):
    if i == 1:
        rec, rr = t._v23_exc_receipt(d, "R7", REC, calls=n, ex=ok, attempt=1)
        atts.append(dict(attempt=1, receipt=rec, run_record=rr))
    else:
        atts.append(t._v2_att(d, "R7", 2))
pair("W signal then clean", atts)
atts = []
rec, rr = t._v23_exc_receipt(d, "R7", REC, calls=n, ex=dict(ok, phase="PINCH"), attempt=1)
atts = [dict(attempt=1, receipt=rec, run_record=rr), t._v2_att(d, "R7", 2)]
pair("W forged phase then clean", atts)

# ---- 2. positive-row maximum: ties, cap
w = 1e-22
def two_rows(**over):
    rows = [t.row("PINCH", 7, 7, w), t.row("PINCH", 8, 8, w)]
    kw = dict(rows=rows, core_mut=lambda c: t.set_ledger_positive(c, blade=w + w))
    kw.update(over)
    return t._v2_att(d, "R7", 1, **kw)
a = two_rows(); one("R7", "M tie control (max at first)", a["receipt"], a["run_record"])
def to_second(o):
    st = o["per_phase"]["PINCH"]
    st["max_at_step"], st["max_at_phase_step"] = 8, 8
a = two_rows(obs_mut=to_second); one("R7", "M tie max at second", a["receipt"], a["run_record"])
rows3 = [t.row("PINCH", 7, 7, w), t.row("PINCH", 8, 8, 2 * w)]
def kept_first(o):
    o["positive_rows"] = o["positive_rows"][:1]
    o["positive_rows_dropped"] = 1
with mock.patch.object(d, "POS_ROW_CAP", 1):
    a = t._v2_att(d, "R7", 1, rows=rows3, core_mut=lambda c: t.set_ledger_positive(c, blade=w + 2 * w), obs_mut=kept_first)
    one("R7", "M cap 1, max on dropped row (honest)", a["receipt"], a["run_record"])
    def kept_second(o):
        o["positive_rows"] = o["positive_rows"][1:]
        o["positive_rows_dropped"] = 1
    a = t._v2_att(d, "R7", 1, rows=rows3, core_mut=lambda c: t.set_ledger_positive(c, blade=w + 2 * w), obs_mut=kept_second)
    one("R7", "M cap 1, kept row is the later one", a["receipt"], a["run_record"])
rows_dw = [t.row("PINCH", 7, 7, 2 * w)]
def mm(**kv):
    def f(o):
        o["per_phase"]["PINCH"].update(kv)
    return f
a = t._v2_att(d, "R7", 1, rows=rows_dw, core_mut=lambda c: t.set_ledger_positive(c, blade=2 * w), obs_mut=mm(max_w_blade_positive=3 * w))
one("R7", "M max value larger than its row", a["receipt"], a["run_record"])
a = t._v2_att(d, "R7", 1, rows=rows_dw, core_mut=lambda c: t.set_ledger_positive(c, blade=2 * w), obs_mut=mm(n_mass_nodes_at_max=99))
one("R7", "M n_mass at max differs", a["receipt"], a["run_record"])
a = t._v2_att(d, "R7", 1, rows=rows_dw, core_mut=lambda c: t.set_ledger_positive(c, blade=2 * w), obs_mut=mm(ulp_ratio_at_max=1.0))
one("R7", "M ULP ratio at max 1.0 (k_before 0)", a["receipt"], a["run_record"])

# ---- 3. stored sums: null-ness and kinds (no step records), given twice
obs_r = lambda p, k="nan": t.nf(p, k, site="observer", reason="NONFINITE_OBSERVER")
twice("S observed +inf, kernel nan", obs_mut=lambda o: o.update(sum_pos_blade_observed=math.inf),
      core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.nan, sum_pos_subproj=math.nan),
      records=[obs_r("sum_pos_blade_observed", "+inf"), t.nf("ledger_summary.sum_pos_blade"), t.nf("ledger_summary.sum_pos_subproj")])
twice("S both +inf, no step record", obs_mut=lambda o: o.update(sum_pos_blade_observed=math.inf),
      core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.inf, sum_pos_subproj=math.inf),
      records=[obs_r("sum_pos_blade_observed", "+inf"), t.nf("ledger_summary.sum_pos_blade", "+inf"), t.nf("ledger_summary.sum_pos_subproj", "+inf")])
twice("S both nan, no step record", obs_mut=lambda o: o.update(sum_pos_blade_observed=math.nan),
      core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.nan, sum_pos_subproj=math.nan),
      records=[obs_r("sum_pos_blade_observed"), t.nf("ledger_summary.sum_pos_blade"), t.nf("ledger_summary.sum_pos_subproj")])
twice("S observed sum None (no record), kernel finite", obs_mut=lambda o: o.update(sum_pos_blade_observed=None))
twice("S lone w_blade nan + both sums nan", obs_mut=lambda o: o.update(sum_pos_blade_observed=math.nan),
      core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.nan, sum_pos_subproj=math.nan),
      records=[t.nf_step("w_blade", "PINCH", 9, 9), obs_r("sum_pos_blade_observed"), t.nf("ledger_summary.sum_pos_blade"), t.nf("ledger_summary.sum_pos_subproj")])
twice("S lone w_blade +inf + both sums +inf", obs_mut=lambda o: o.update(sum_pos_blade_observed=math.inf),
      core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.inf, sum_pos_subproj=math.inf),
      records=[t.nf_step("w_blade", "PINCH", 9, 9, "+inf"), obs_r("sum_pos_blade_observed", "+inf"), t.nf("ledger_summary.sum_pos_blade", "+inf"), t.nf("ledger_summary.sum_pos_subproj", "+inf")])

# ---- 4. record forms (given twice; a FAIL here = an impossible record taken as repeat evidence)
base = t.nf_step("w_blade", "PINCH", 9, 9)
for label, r in [("F site int", dict(base, site=1)), ("F site 'step '", dict(base, site="step ")),
                 ("F kind 'NaN'", dict(base, kind="NaN")), ("F kind '-nan'", dict(base, kind="-nan")),
                 ("F step True", dict(base, step=True)), ("F step 9.0", dict(base, step=9.0)),
                 ("F phase_step '9'", dict(base, phase_step="9")), ("F path 'w_blade '", dict(base, path="w_blade ")),
                 ("F extra key", dict(base, extra=1)), ("F reason observer", dict(base, reason="NONFINITE_OBSERVER")),
                 ("F step record duplicated", None)]:
    if r is None:
        twice(label, extra_records=[base, dict(base)], core_mut=t.null_blade_sums, obs_mut=lambda o: o.update(sum_pos_blade_observed=None))
    else:
        twice(label, extra_records=[r], core_mut=t.null_blade_sums, obs_mut=lambda o: o.update(sum_pos_blade_observed=None))

# ---- 5. summary run fields (TECH summary): wall_s / env / code_sha256 forms
with tempfile.TemporaryDirectory() as td:
    out = Path(td) / "out"
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = [t._v2_nan_load(d, "R7", 1)]
    t._v2_write(d, out, s)
    lo = d.load_out(out)
    base_sum = d.make_summary(out, wall_s=0)
    def ver(label, mut):
        sm = copy.deepcopy(base_sum)
        mut(sm)
        try:
            vr = d.verify_summary(sm, lo)
            show(label, verdict=sm.get("verdict"), verified=vr["pass"], why=(vr.get("errors") or vr.get("mismatch") or [])[:2] if isinstance(vr, dict) else None)
        except Exception as exc:
            show(label, error=type(exc).__name__)
    ver("R control", lambda sm: None)
    ver("R wall_s True", lambda sm: sm.update(wall_s=True))
    ver("R wall_s 1.0", lambda sm: sm.update(wall_s=1.0))
    ver("R wall_s -1", lambda sm: sm.update(wall_s=-1))
    ver("R wall_s 10**30", lambda sm: sm.update(wall_s=10 ** 30))
    ver("R env extra key", lambda sm: sm["env"].update(x=1) if isinstance(sm.get("env"), dict) else sm.update(env={"x": 1}))
    ver("R env python_version int", lambda sm: sm["env"].update(python_version=3) if isinstance(sm.get("env"), dict) else None)
    def cs(mut):
        def f(sm):
            c = sm.get("code_sha256")
            if isinstance(c, dict):
                mut(c)
        return f
    ver("R code files upper hex", cs(lambda c: c["files"].update({k: (v.upper() if isinstance(v, str) else v) for k, v in list(c["files"].items())[:1]}) if isinstance(c.get("files"), dict) else None))
    ver("R code frozen_pins_ok 'true'", cs(lambda c: c.update(frozen_pins_ok="true")))
    ver("R code files extra key", cs(lambda c: c["files"].update({"x.py": "0" * 64}) if isinstance(c.get("files"), dict) else None))
    show("R summary keys", keys=sorted(base_sum)[:40], code=sorted((base_sum.get("code_sha256") or {}).keys()) if isinstance(base_sum.get("code_sha256"), dict) else type(base_sum.get("code_sha256")).__name__)

# ---- 6. environment change: reason and key forms (nine first runs: R1 TECH_ARM, others OK; nine second runs new env)
vals = t.s202_values()
def suite(reason="synthetic_change", env2=None, first_env=None):
    e2 = env2 if env2 is not None else t._V2_NEW_ENV
    s = {u: [t._v2_att(d, u, 1, vals=vals, env=first_env), t._v2_att(d, u, 2, vals=vals, env=e2, reason=reason)] for u in t.TAGS}
    s["R1"][0] = t._v2_nan_load(d, "R1", 1, env=first_env)
    return s
def ev(label, s):
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        t._v2_write(d, p, s)
        two = d.load_out(p)
        try:
            sm = d.make_summary(p, wall_s=0)
            vr = d.verify_summary(sm, two)
            show(label, verdict=sm["verdict"], verified=vr["pass"], reasons=(sm.get("reasons") or [])[:3])
        except Exception as exc:
            show(label, error=type(exc).__name__ + ":" + str(exc)[:60])
ev("E valid change", suite())
ev("E reason trailing newline", suite(reason="synthetic_change\n"))
ev("E reason unicode digit", suite(reason="change_\u0661"))
ev("E reason 81 chars", suite(reason="a" * 81))
ev("E new key = old key (no change)", suite(env2=t._V2_OLD_ENV))
ev("E new key differs only in blas_core", suite(env2=dict(t._V2_OLD_ENV, blas_core="other")))
ev("E new key differs only by trailing space", suite(env2=dict(t._V2_OLD_ENV, python_version="3.10.0 ")))
ev("E new key python_version None", suite(env2=dict(t._V2_OLD_ENV, python_version=None)))
ev("E new key blas name list", suite(env2=dict(t._V2_OLD_ENV, blas_lapack={"blas": {"name": ["x"], "version_parts": ["1"]}})))
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
