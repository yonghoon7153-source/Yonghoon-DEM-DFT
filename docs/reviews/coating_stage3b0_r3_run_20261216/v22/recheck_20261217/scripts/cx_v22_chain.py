"""v2.2 recheck - synthetic receipts (run with RC_VER=v21 and RC_VER=v22, same constructs; compare the two outputs).

A. honest chain forms (what the observer / kernel write for one non-finite read) -> must keep their v2.1 class
B. the v2.1 recheck's bad records at suite level (all seven) -> v2.2 should give 3B0_R3_TECH_HOLD / rc 2
C. per-disk residual: a core_return record at a float-typed null leaf of a NON-separated per-disk entry
D. observer-leaf edges (null observer leaves the observer arithmetic can / cannot make non-finite)
E. record cap: 5,000 step records cut mid-chain at the last step (unit call of record_receipt_problems)"""
import copy
from _common import T, drv, short, fin_short, emit, VER

nf, nf_step, make_receipt, classify = T.nf, T.nf_step, T.make_receipt, T.classify
R7 = drv.spec_by_tag()["R7"]
ph = {name: (lo, hi) for name, lo, hi in drv.phase_bounds(list(R7["phases"]))}
CONTRA = "NONFINITE_RECORD_CONTRADICTS_RECEIPT"


def chain(field, phase, ps, st, kind="nan", w_b="nan", w_blade="nan"):
    """the honest records of one observer call (same rule as the v2.2 test helper chain_step, written here so the
    v2.1 process builds the same list)"""
    out = [nf_step(field, phase, ps, st, kind)]
    if field in ("j_bn", "j_bt"):
        out.append(nf_step("W_b", phase, ps, st, w_b))
    if field != "w_blade":
        out.append(nf_step("w_blade", phase, ps, st, w_blade))
    return out


def null_sums(c):
    for k in ("sum_pos_blade", "sum_pos_subproj", "cum_D_c"):
        c["ledger_summary"][k] = float("nan")


def twice(label, **kw):
    r1, fin = T._v21_twice(drv, "R7", **kw)
    emit(label, {"first": short(r1), "final": fin_short(fin)})


def nan_core_obs(field, extra_core=None):
    def cm_(c):
        c[field] = float("nan")
        if extra_core:
            extra_core(c)
    return {"core_mut": cm_, "obs_mut": lambda o: o["loads_observed"].__setitem__(field, float("nan"))}


# ---------------- A. honest chain forms ----------------
n_dw = ph["DWELL"][1] - ph["DWELL"][0] + 1
ps = n_dw // 2 + 1
twice("A1_DWELL_jbn_chain_null_sums_P_dwell_NaN", **nan_core_obs("P_dwell", null_sums),
      extra_records=chain("j_bn", "DWELL", ps, ph["DWELL"][0] + ps - 1))
rl = ph["RELEASE"][0]
twice("A2_RELEASE_jbt_chain_null_sums", core_mut=null_sums, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=chain("j_bt", "RELEASE", 7, rl + 6))
twice("A3_K_before_chain_null_sums", core_mut=null_sums, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=chain("K_before", "PINCH", 9, 9))
# K_after +inf, W_b finite: w_blade = +inf -> sums +inf (null)
twice("A4_K_after_+inf_chain_w_blade_+inf_null_sums", core_mut=null_sums, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=chain("K_after", "PINCH", 9, 9, "+inf", w_blade="+inf"))
# RELEASE j_bn -inf (vy>0 in RELEASE? use w_blade -inf: max(-inf,0)=0 -> finite sums are honest)
twice("A5_RELEASE_jbn_chain_w_blade_-inf_finite_sums", extra_records=chain("j_bn", "RELEASE", 9, rl + 8, "-inf",
                                                                             w_b="+inf", w_blade="-inf"))
# two different steps each with its own full chain
twice("A6_two_steps_full_chains_null_sums", core_mut=null_sums, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")),
      extra_records=chain("K_after", "PINCH", 9, 9) + chain("j_bt", "RELEASE", 7, rl + 6))
# a K read that failed (counted, placed) stops the call before W_b: j record alone at that step is honest
def mem_before_step(o, step=9):
    o["memory_errors"] = 1
    o["extra_call_failures"] = [{"step": step, "phase": "PINCH", "phase_step": step, "which": "after", "type": "MemoryError"}]


twice("A7_K_after_read_MemoryError_placed_then_lone_jbn_at_that_step", core_mut=null_sums, rows=[],
      obs_mut=lambda o: (mem_before_step(o), o.__setitem__("sum_pos_blade_observed", 0.0)),
      extra_records=[nf_step("j_bt", "PINCH", 9, 9)])

# ---------------- B. bad records at suite level ----------------
vals = T.s202_values()
base = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}


def suite(label, tag, recs, **kw):
    s = dict(base)
    s[tag] = [T._v2_att(drv, tag, i, vals=vals, extra_records=recs, **kw) for i in (1, 2)]
    r = T._v21_suite(drv, s)
    pa = r["per_arm"][tag]
    emit(label, {"verdict": r["verdict"], "arm_class": r["cls"][tag], "det_fail": pa.get("deterministic_fail"),
                 "contra": [x for x in (pa.get("tech_reasons") or []) if str(x).startswith(CONTRA)][:3],
                 "verified": r["verified"], "verify_rc": r["verify_rc"]})


hf = ph["HOLD_FREE"][0]
suite("B1a_w_blade_NaN_finite_sums", "R7", [nf_step("w_blade", "PINCH", 9, 9)])
suite("B1b_w_blade_+inf_finite_sums", "R7", [nf_step("w_blade", "PINCH", 9, 9, "+inf")])
suite("B1c_K_before_alone_finite_sums", "R7", [nf_step("K_before", "PINCH", 9, 9)])
suite("B2a_lone_RELEASE_jbn", "R7", [nf_step("j_bn", "RELEASE", 5, rl + 4)])
suite("B2b_lone_HOLD_FREE_jbt", "R7", [nf_step("j_bt", "HOLD_FREE", 3, hf + 2)])
suite("B3_domain_exit_info_R8", "R8", [nf("domain_exit_info")])
suite("B4a_obs_HOLD_FREE_max_at_phase_step_R3", "R3",
      [nf("per_phase.HOLD_FREE.max_at_phase_step", site="observer", reason="NONFINITE_OBSERVER")])
suite("B4b_obs_PINCH_ulp_ratio_at_max_R3", "R3",
      [nf("per_phase.PINCH.ulp_ratio_at_max", site="observer", reason="NONFINITE_OBSERVER")])
# honest repeat (chain + null sums) at suite level = deterministic FAIL -> HOLD (must stay)
suite("H_suite_K_after_chain_null_sums_twice", "R7", chain("K_after", "PINCH", 9, 9), core_mut=null_sums, rows=[],
      obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))
# a bad record WITH a matching honest-looking companion: w_blade NaN + null sums but no upstream record at all
suite("B6_lone_w_blade_NaN_with_null_sums (no upstream read record)", "R7", [nf_step("w_blade", "PINCH", 9, 9)],
      core_mut=null_sums, rows=[], obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))


# ---------------- C. per-disk residual ----------------
def attached0(c):
    cats = c.get("per_disk_categories")
    if isinstance(cats, list) and cats[0] == "SEPARATED":
        cats[0] = "ATTACHED"
        c["n_attached"] = int(c["n_attached"]) + 1
        c["n_separated"] = int(c["n_separated"]) - 1
    c["per_disk_tail_am_jn_max"][0] = 1.0e-6   # the frozen tail classifier then says ATTACHED (r2 verifier consistent)
    e = c["per_disk_separation"][0]
    e.update(outcome_category="ATTACHED", separation_step=None, separation_phase=None, separation_time=None,
             separation_com_v=None, separation_ke=None, exit_step=None, exit_phase=None)


rec0 = make_receipt(drv, "R7", core_mut=attached0)
emit("C0_control_disk0_attached_no_record", short(classify(drv, "R7", rec0)))
emit("C0_core_null_leaves_disk0", sorted(p for p in drv._null_leaves(rec0["core_result_raw"]) if p.startswith("per_disk_separation[0]")))
for leaf in ("separation_ke", "separation_time", "separation_step", "separation_com_v"):
    twice(f"C1_core_record_at_attached_disk0.{leaf}", core_mut=attached0,
          extra_records=[nf(f"per_disk_separation[0].{leaf}")])
suite("C2_suite_core_record_attached_disk0.separation_ke", "R7", [nf("per_disk_separation[0].separation_ke")],
      core_mut=attached0)


# ---------------- D. observer-leaf edges (unit level: record_receipt_problems codes, crosschecks excluded) --------
def obs_case(label, keys, rec_path, extra_mut=None):
    def mut(o):
        o.setdefault("pinch_window", {"W": {"duration": 1.0, "full_coverage": True, "max_mean": 0.5, "start_time": 0.0,
                                            "end_time": 1.0}})
        d = o
        for k in keys[:-1]:
            d = d[k]
        d[keys[-1]] = None
        if extra_mut:
            extra_mut(o)
    rec = make_receipt(drv, "R7", obs_mut=mut, records=[])
    r = nf(rec_path, site="observer", reason="NONFINITE_OBSERVER")
    out = {"codes": drv.record_receipt_problems(rec, [r], list(R7["phases"]))}
    if hasattr(drv, "observer_leaf_can_be_nonfinite"):
        out["leaf_ok"] = drv.observer_leaf_can_be_nonfinite(rec["observer"], rec_path, list(R7["phases"]), True)
    emit(label, out)


obs_case("D1_HOLD_FREE_max_jbn_null_n_jbn_positive_0", ["per_phase", "HOLD_FREE", "max_jbn"], "per_phase.HOLD_FREE.max_jbn")
obs_case("D2_PINCH_max_jbn_null_n_jbn_positive_ge1 (honest +inf possible)", ["per_phase", "PINCH", "max_jbn"],
         "per_phase.PINCH.max_jbn")
obs_case("D3_pinch_window_W_start_time_null", ["pinch_window", "W", "start_time"], "pinch_window.W.start_time")
obs_case("D4_pinch_window_W_max_mean_null (honest)", ["pinch_window", "W", "max_mean"], "pinch_window.W.max_mean")
obs_case("D5_ke_ratio_null_status_OK (honest: kp=+inf)", ["ke_over_e_tot_dwell_last_step_start"],
         "ke_over_e_tot_dwell_last_step_start")
obs_case("D6_ke_ratio_null_status_NOT_REACHED", ["ke_over_e_tot_dwell_last_step_start"], "ke_over_e_tot_dwell_last_step_start",
         extra_mut=lambda o: o.__setitem__("ke_status", "NOT_REACHED"))
obs_case("D7_e_scale_observed_null", ["e_scale_observed"], "e_scale_observed")
obs_case("D8_sum_pos_blade_observed_null_kernel_sums_finite_no_step_record", ["sum_pos_blade_observed"], "sum_pos_blade_observed")
obs_case("D9_PINCH_k_before_at_max_null_no_max (max_at_phase_step None)", ["per_phase", "PINCH", "k_before_at_max"],
         "per_phase.PINCH.k_before_at_max")
obs_case("D10_PINCH_sum_w_blade_positive_null_n_w_0", ["per_phase", "PINCH", "sum_w_blade_positive"],
         "per_phase.PINCH.sum_w_blade_positive")
obs_case("D11_dwell_series_mean_0_null_no_series", ["loads_observed", "P_dwell"], "dwell_series.mean[0]")

# ---------------- E. record cap ----------------
cap = drv.NONFINITE_CAP
emit("E0_cap", cap)
base_rec = make_receipt(drv, "R7", core_mut=null_sums, rows=[],
                        obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))
phases = list(R7["phases"])
n_full = cap // 2 - 1          # K_after + w_blade per step
recs = []
for s in range(1, n_full + 1):
    recs += chain("K_after", "PINCH", s, s)
# last step: K_before + K_after written, w_blade lost to the cap
recs += [nf_step("K_before", "PINCH", n_full + 1, n_full + 1), nf_step("K_after", "PINCH", n_full + 1, n_full + 1)]
emit("E1_cut_mid_chain_last_step", {"n": len(recs), "codes": drv.record_receipt_problems(base_rec, recs, phases)
                                   if hasattr(drv, "step_chain_problems") else "v21:no_chain_check"})
recs2 = list(recs)
recs2[0:2] = [nf_step("K_after", "PINCH", 1, 1), nf_step("K_before", "PINCH", 1, 1)]   # step 1 has no w_blade now
emit("E2_cap_but_broken_earlier_step", {"n": len(recs2), "codes": drv.record_receipt_problems(base_rec, recs2, phases)})
recs3 = recs[:-1]   # 4,999 records: below the cap, the last step's chain is incomplete
emit("E3_below_cap_incomplete_last_step", {"n": len(recs3), "codes": drv.record_receipt_problems(base_rec, recs3, phases)})
print("# VER", VER)

# ---------------- F. follow-ups (labels fixed: PINCH has a positive row in the base form) ----------------
obs_case("F1_HOLD_FREE_k_before_at_max_null_no_max", ["per_phase", "HOLD_FREE", "k_before_at_max"],
         "per_phase.HOLD_FREE.k_before_at_max")
obs_case("F2_HOLD_FREE_sum_w_blade_positive_null_n_w_0", ["per_phase", "HOLD_FREE", "sum_w_blade_positive"],
         "per_phase.HOLD_FREE.sum_w_blade_positive")
# D8 at classify level: observed sum null + record, kernel sums finite, no step record (honest-impossible: same expression)
rec_d8 = make_receipt(drv, "R7", obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))
emit("F3_obs_sum_NaN_kernel_finite_no_step_record_classify", short(classify(drv, "R7", rec_d8)))
twice("F3b_twice", obs_mut=lambda o: o.__setitem__("sum_pos_blade_observed", float("nan")))


def obs_sum_finite(o):
    o["sum_pos_blade_observed"] = 0.0


twice("F4_kernel_sums_NaN_observed_finite_no_step_record", core_mut=null_sums, rows=[], obs_mut=obs_sum_finite)
twice("F5_kernel_only_sum_pos_blade_NaN_others_finite_observed_finite",
      core_mut=lambda c: c["ledger_summary"].__setitem__("sum_pos_blade", float("nan")), rows=[], obs_mut=obs_sum_finite)
twice("F6_kernel_only_cum_D_c_NaN", core_mut=lambda c: c["ledger_summary"].__setitem__("cum_D_c", float("nan")))
suite("F4s_suite_kernel_sums_NaN_observed_finite_no_step_record", "R7", [], core_mut=null_sums, rows=[], obs_mut=obs_sum_finite)
