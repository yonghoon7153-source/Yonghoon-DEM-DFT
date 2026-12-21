"""Synthetic receipts for the 22 items not covered by the Codex v2.3 scripts (same input on v2.3 and v2.4).
Run at the root of one extracted copy (run_in.sh).  No engine run except --check's own load; no OS signal."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, copy, math
from unittest import mock
d = t._drv()
t.setUpModule()
def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=False, default=str))
SP = d.spec_by_tag()
def one(tag, label, att):
    r = d.classify_attempt(att["receipt"], att["run_record"], SP[tag])
    show(label, cls=r["class"], tool=r["tech_reasons_tool"][:3], action=d.resolve_arm([r]).get("next_action"))
    return r
def pair(label, atts, tag="R7"):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s[tag] = atts
    aid = SP[tag]["arm_id"]
    inp = {SP[j]["arm_id"]: k for j, k in s.items()}
    first = d.resolve_suite(inp)["results"][aid][0]
    v = t._v21_suite(d, s)
    end = v["per_arm"][tag]
    show(label, first=first["class"], reasons=first["tech_reasons_tool"][:3], final=end["class"],
         det=end.get("deterministic_fail", False), verdict=v["verdict"], verify_rc=v["verify_rc"])
def twice(label, tag="R7", **kw):
    pair(label, [t._v2_att(d, tag, i, **kw) for i in (1, 2)], tag)

# ---- R3T-P102: impossible observer counters / row-cut counts / null max position (single attempt)
def setp(path, val):
    def f(o):
        cur = o
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = val
    return f
for label, path, val in [
        ("P102 PINCH calls -1", ("per_phase", "PINCH", "calls"), -1),
        ("P102 PINCH n_jbn_positive -5", ("per_phase", "PINCH", "n_jbn_positive"), -5),
        ("P102 PINCH n_w_blade_positive -1", ("per_phase", "PINCH", "n_w_blade_positive"), -1),
        ("P102 pos_rows_dropped -1", ("positive_rows_dropped",), -1),
        ("P102 n_viol_b -1", ("n_viol_b",), -1),
        ("P102 real_projection_calls -1", ("real_projection_calls",), -1),
        ("P102 PINCH n_jbn_positive > calls", ("per_phase", "PINCH", "n_jbn_positive"), 10 ** 9),
        ("P102 PINCH n_w_blade_positive True", ("per_phase", "PINCH", "n_w_blade_positive"), True),
        ("P102 n_viol_b 2.0", ("n_viol_b",), 2.0)]:
    try:
        one("R7", label, t._v2_att(d, "R7", 1, obs_mut=setp(path, val)))
    except Exception as exc:
        show(label, error=type(exc).__name__)
# R3 = the arm with one positive PINCH row in the s202 values: null max position / null ULP ratio
for label, key, val in [("P102 R3 max_at_step None", "max_at_step", None),
                        ("P102 R3 max_at_phase_step None", "max_at_phase_step", None),
                        ("P102 R3 k_before_at_max None", "k_before_at_max", None)]:
    one("R3", label, t._v2_att(d, "R3", 1, obs_mut=setp(("per_phase", "PINCH", key), val)))
one("R3", "P102 R3 control", t._v2_att(d, "R3", 1))

# ---- R3T-P105: run record <-> receipt contradictions (single attempt)
def rr_mut(**over):
    a = t._v2_att(d, "R7", 1)
    a["run_record"] = dict(a["run_record"], **over)
    return a
for label, over in [("P105 rr arm_id other", {"arm_id": SP["R3"]["arm_id"]}), ("P105 rr attempt 2", {"attempt": 2}),
                    ("P105 rr attempt True", {"attempt": True}), ("P105 rr cause EXCEPTION", {"cause": "EXCEPTION"}),
                    ("P105 rr env_key other", {"env_key": d.env_key(t._V2_NEW_ENV)}),
                    ("P105 rr input_pin other", {"input_pin": "0" * 64}),
                    ("P105 rr registration other", {"registration": "OTHER"})]:
    one("R7", label, rr_mut(**over))

# ---- R3T-P106: repeat with evidence missing / complete run-record exception repeat
pair("P106 two attempts no receipt no run record", [dict(attempt=i, receipt=None, run_record=None) for i in (1, 2)])
def rr_exc(i):
    a = t._v2_att(d, "R7", i, receipt=False, cause="EXCEPTION")
    a["run_record"] = dict(a["run_record"], exception=t._v23_kernel_ex())
    return a
pair("P106 run-record locked-core IN_STEP exception twice", [rr_exc(i) for i in (1, 2)])

# ---- R3PA-P101: contradictory non-finite records, given twice
for label, recs, cm_ in [
        ("PA101 unknown phase", [t.nf_step("w_blade", "NOPHASE", 9, 9)], None),
        ("PA101 unknown field", [t.nf_step("foo", "PINCH", 9, 9)], None),
        ("PA101 step mismatch", [t.nf_step("w_blade", "PINCH", 9, 10)], None),
        ("PA101 step out of range", [t.nf_step("w_blade", "PINCH", 10 ** 7, 10 ** 7)], None),
        ("PA101 return record, stored finite", [t.nf("per_disk_separation[2].separation_ke")], None)]:
    twice(label, extra_records=recs)

# ---- R3RC-P101: B cases (records whose cause/result chain the receipt contradicts), given twice
for label, recs in [
        ("RC101 B1a w_blade nan, sums finite", [t.nf_step("w_blade", "PINCH", 9, 9)]),
        ("RC101 B1b w_blade +inf, sums finite", [t.nf_step("w_blade", "PINCH", 9, 9, "+inf")]),
        ("RC101 B1c K_before nan alone", [t.nf_step("K_before", "PINCH", 9, 9)]),
        ("RC101 B2a j_bn nan alone", [t.nf_step("j_bn", "PINCH", 9, 9)]),
        ("RC101 B2b j_bt nan alone", [t.nf_step("j_bt", "PINCH", 9, 9)]),
        ("RC101 B4 observer record at a null leaf", [t.nf("per_phase.HOLD_FREE.ulp_ratio_at_max", site="observer", reason="NONFINITE_OBSERVER")]),
        ("RC101 B3 float record at domain_exit_info", [t.nf("domain_exit_info")])]:
    twice(label, extra_records=recs)

# ---- R3R2-P201: honest signal inside the last call's bookkeeping after a non-finite j_bn (IN_STEP form)
n = t._R7_R5
sig = t._v23_signal_ex(d)
ok = dict(sig, timing="IN_STEP", steps_done=n, phase="RELEASE", phase_step=5)
for label, recs, extra in [
        ("R2P201 lone j_bn", [t.nf_step("j_bn", "RELEASE", 5, n)], None),
        ("R2P201 j_bn + W_b", [t.nf_step("j_bn", "RELEASE", 5, n), t.nf_step("W_b", "RELEASE", 5, n)], None),
        ("R2P201 chain, observed sum finite", t.chain_step("j_bn", "RELEASE", 5, n), {"sum_pos_blade_observed": 0.0}),
        ("R2P201 lone K_before +inf", [t.nf_step("K_before", "RELEASE", 5, n, "+inf")], None)]:
    rec, rr = t._v23_exc_receipt(d, "R7", recs, calls=n, ex=ok, obs_extra=extra)
    one("R7", label, dict(receipt=rec, run_record=rr))

# ---- R3R2-P203: sums non-finite with no cause record, given twice
def obs_nan_sum(o):
    o["sum_pos_blade_observed"] = math.nan
twice("R2P203 (ga) observed sum NaN, no step record", obs_mut=obs_nan_sum,
      extra_records=[t.nf("sum_pos_blade_observed", site="observer", reason="NONFINITE_OBSERVER")])
twice("R2P203 (na) kernel sum NaN, no step record", core_mut=lambda c: c["ledger_summary"].update(sum_pos_blade=math.nan),
      extra_records=[t.nf("ledger_summary.sum_pos_blade")])
twice("R2P203 (da) lone w_blade NaN + null sums", extra_records=[t.nf_step("w_blade", "PINCH", 9, 9)], core_mut=t.null_blade_sums,
      obs_mut=lambda o: o.update(sum_pos_blade_observed=None))

# ---- R3V23-Q701: --check with an incomplete key
full = dict(t._V2_OLD_ENV)
for label, envx in [("Q701 complete synthetic key", full), ("Q701 blas_core None", dict(full, blas_core=None)),
                    ("Q701 cpu_model blank", dict(full, cpu_model="  ")),
                    ("Q701 blas version empty", dict(full, blas_lapack={"blas": {"name": "x", "version_parts": []}}))]:
    base = d.env_record()
    e = dict(base, **{k: v for k, v in envx.items() if k in ("blas_core", "cpu_model", "blas_lapack")})
    with mock.patch.object(d, "env_record", lambda e=e: copy.deepcopy(e)):
        rc, rep = d.cmd_check()
    show(label, rc=rc, status=rep.get("status"), errors=rep.get("errors"))
show("guard", blocked=t._S404_GUARD["blocked"])
t.tearDownModule()
