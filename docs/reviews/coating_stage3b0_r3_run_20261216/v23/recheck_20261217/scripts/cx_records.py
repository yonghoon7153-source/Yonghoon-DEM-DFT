"""PA-P1-01 re-check: honest non-finite forms still classify as before; record <-> receipt contradictions that v2.1
still accepts (B1-B5).  Synthetic receipts via the v2.1 test helpers (make_receipt / classify / _v21_twice)."""
import math, copy
from _common import T, drv, short, fin_short, emit

nf, nf_step, make_receipt, classify = T.nf, T.nf_step, T.make_receipt, T.classify
R7 = drv.spec_by_tag()["R7"]
ph = {name: (lo, hi) for name, lo, hi in drv.phase_bounds(list(R7["phases"]))}
emit("R7_phase_bounds", ph)

base = make_receipt(drv, "R7")
core_nulls = sorted(drv._null_leaves(base["core_result_raw"]))
obs_nulls = sorted(drv._null_leaves(base["observer"]))
emit("R7_plain_core_null_leaves", core_nulls)
emit("R7_plain_observer_null_leaves_first12", obs_nulls[:12])
emit("H1_plain_R7", short(classify(drv, "R7", base)))


def twice(label, **kw):
    r1, fin = T._v21_twice(drv, "R7", **kw)
    emit(label, {"first": short(r1), "contra": T._v21_contra(r1), "final": fin_short(fin)})
    return r1, fin


# ---- honest controls ----
def nan_core_obs(field):
    return {"core_mut": lambda c: c.__setitem__(field, float("nan")),
            "obs_mut": lambda o: o["loads_observed"].__setitem__(field, float("nan"))}


twice("H2_core_and_observed_P_bar_W_NaN_auto_records", **nan_core_obs("P_bar_W"))


def h3_core(c):
    c["ledger_summary"]["sum_pos_blade"] = float("nan")
    c["ledger_summary"]["sum_pos_subproj"] = float("nan")
    c["ledger_summary"]["cum_D_c"] = float("nan")


twice("H3_test18_form_K_after_w_blade_NaN_with_null_totals", core_mut=h3_core, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=[nf_step("K_after", "PINCH", 9, 9), nf_step("w_blade", "PINCH", 9, 9)])
n_dw = ph["DWELL"][1] - ph["DWELL"][0] + 1
twice("H5_DWELL_window_j_bn_record_with_P_dwell_NaN", **nan_core_obs("P_dwell"),
      extra_records=[T._r7_dwell_nan(n_dw // 2 + 1)])
rl = ph["RELEASE"][0]
twice("H6_RELEASE_j_bn_NaN_with_W_b_w_blade_records_and_null_totals", core_mut=h3_core, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=[nf_step(f, "RELEASE", 5, rl + 4) for f in ("j_bn", "W_b", "w_blade")])
twice("H7_w_blade_minus_inf_with_finite_totals (max(-inf,0)=0: honest finite totals)",
      extra_records=[nf_step("W_b", "PINCH", 9, 9, "+inf"), nf_step("w_blade", "PINCH", 9, 9, "-inf")])

# ---- bad records v2.1 should refuse (record contradicts the receipt) ----
print("# Python max(nan, 0.0) =", max(float("nan"), 0.0), " max(inf,0.0) =", max(float("inf"), 0.0),
      " max(-inf,0.0) =", max(float("-inf"), 0.0))
twice("B1a_w_blade_NaN_record_at_valid_PINCH_step_but_finite_totals", extra_records=[nf_step("w_blade", "PINCH", 9, 9)])
twice("B1b_w_blade_+inf_record_finite_totals", extra_records=[nf_step("w_blade", "PINCH", 9, 9, "+inf")])
twice("B1c_K_before_NaN_record_alone_finite_totals (honest: w_blade NaN record + null totals too)",
      extra_records=[nf_step("K_before", "PINCH", 9, 9)])
twice("B2a_lone_RELEASE_j_bn_NaN_no_W_b_w_blade_records_no_extra_failure",
      extra_records=[nf_step("j_bn", "RELEASE", 5, rl + 4)])
hf = ph["HOLD_FREE"][0]
twice("B2b_lone_HOLD_FREE_j_bt_NaN", extra_records=[nf_step("j_bt", "HOLD_FREE", 3, hf + 2)])
for p in ("domain_exit_info", "adhesion.T_coh", "L_c_theta_over_L_c_jn"):
    if p in core_nulls:
        twice(f"B3_core_return_record_at_normal_null_leaf:{p}", extra_records=[nf(p)])
    else:
        emit(f"B3_skip_not_null_in_plain_receipt:{p}", None)
for p in ("per_phase.HOLD_FREE.max_at_phase_step", "per_phase.PINCH.ulp_ratio_at_max"):
    if p in obs_nulls:
        twice(f"B4_observer_record_at_normal_null_leaf:{p}",
              extra_records=[nf(p, site="observer", reason="NONFINITE_OBSERVER")])
    else:
        emit(f"B4_skip_not_null:{p}", None)

# B5: exception receipt (core None) - core_return records are not checked at all
case = T.TestR3V04PostLoop()
d2, rec = case._run(T._fake_core_factory(nan_field="L_c_theta_total"))
emit("B5_base_exception_receipt", {"status": rec["status"], "core_none": rec.get("core_result_raw") is None,
                                   "records": [(r["site"], r["path"]) for r in rec["nonfinite_records"]]})
emit("B5_base_class", short(case._classify(d2, rec)))
for label, mut in (("append_bogus_core_record_no_such_key", lambda rs: rs.append(T.nf("no_such_key"))),
                   ("prepend_bogus_core_record_I_pinch", lambda rs: rs.insert(0, T.nf("I_pinch")))):
    r2c = copy.deepcopy(rec)
    mut(r2c["nonfinite_records"])
    res = case._classify(d2, r2c)
    emit(f"B5_{label}", {"res": short(res), "identity_first": (res.get("identity") or {}).get("nonfinite_first")})
