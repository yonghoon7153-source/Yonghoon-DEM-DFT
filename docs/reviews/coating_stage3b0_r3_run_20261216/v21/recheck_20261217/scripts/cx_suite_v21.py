"""Suite-level effect of the accepted bad records (B1a, B3, B4) vs a defect v2.1 catches (C04f form) and the honest
repeat; nine arms on disk via the v2.1 test helper _v21_suite (attempts 1 and 2 on the bad arm)."""
from _common import T, drv, emit

nf, nf_step = T.nf, T.nf_step
vals = T.s202_values()
base = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}


def run(label, tag, recs, **kw):
    suite = dict(base)
    suite[tag] = [T._v2_att(drv, tag, i, vals=vals, extra_records=recs, **kw) for i in (1, 2)]
    r = T._v21_suite(drv, suite)
    pa = r["per_arm"][tag]
    emit(label, {"verdict": r["verdict"], "arm_class": r["cls"][tag], "deterministic_fail": pa.get("deterministic_fail"),
                 "fail_gate": pa.get("fail_gate"), "verified": r["verified"], "verify_rc": r["verify_rc"],
                 "summary_reasons": (r["summary"].get("reasons") or [])[:4]})


r0 = T._v21_suite(drv, base)
emit("control_nine_clean", {"verdict": r0["verdict"], "verify_rc": r0["verify_rc"]})


def h3_core(c):
    c["ledger_summary"]["sum_pos_blade"] = float("nan")
    c["ledger_summary"]["sum_pos_subproj"] = float("nan")
    c["ledger_summary"]["cum_D_c"] = float("nan")


run("honest_repeat_R7_K_after_w_blade_NaN_null_totals", "R7",
    [nf_step("K_after", "PINCH", 9, 9), nf_step("w_blade", "PINCH", 9, 9)], core_mut=h3_core, rows=[],
    obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))
run("caught_C04f_R7 (v2.1 TECH_HOLD)", "R7", [nf_step("no_such_field", "NOT_A_PHASE", 10 ** 6, 105319 + 5)])
run("B1a_R7_w_blade_NaN_record_finite_totals", "R7", [nf_step("w_blade", "PINCH", 9, 9)])
run("B3_R8_core_record_domain_exit_info", "R8", [nf("domain_exit_info")])
run("B4_R3_observer_record_HOLD_FREE_max_at_phase_step", "R3",
    [nf("per_phase.HOLD_FREE.max_at_phase_step", site="observer", reason="NONFINITE_OBSERVER")])
