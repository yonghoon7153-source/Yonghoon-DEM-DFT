"""v2.2 additions to the rerun of the 12-17 recheck (not in the recheck's scripts).
H5p = the honest form of the recheck's H5: one DWELL projection call writes the whole record chain (j_bn -> W_b ->
w_blade) and its w_blade NaN makes the stored positive sums null (observer and kernel) - this keeps the v2.1 class
(TECH-arm, the same form twice = deterministic FAIL), while the recheck's literal H5 (j_bn record alone, finite sums)
is no observer output and is TECH-tool in v2.2.  c_summary = the recheck's case (c) with the summary's arm entry
printed (N6: the arm's environment notes in the summary)."""
from _common import T, drv, short, fin_short, emit

R7 = drv.spec_by_tag()["R7"]
ph = {name: (lo, hi) for name, lo, hi in drv.phase_bounds(list(R7["phases"]))}
n_dw = ph["DWELL"][1] - ph["DWELL"][0] + 1
ps = n_dw // 2 + 1


def twice(label, **kw):
    r1, fin = T._v21_twice(drv, "R7", **kw)
    emit(label, {"first": short(r1), "contra": T._v21_contra(r1), "final": fin_short(fin)})


def core_h5p(c):
    c["P_dwell"] = float("nan")
    T.null_blade_sums(c)          # sum_pos_blade · sum_pos_subproj · cum_D_c NaN (make_obs copies the observed sum)


def obs_h5p(o):
    o["loads_observed"]["P_dwell"] = float("nan")
    o["sum_pos_blade_observed"] = float("nan")


emit("H5p_records", [(r["path"], r["phase"], r["phase_step"], r["step"], r["kind"]) for r in T._r7_dwell_chain(ps)])
twice("H5p_DWELL_window_j_bn_chain_P_dwell_NaN_null_sums (honest form of H5)", core_mut=core_h5p, obs_mut=obs_h5p,
      rows=[], extra_records=T._r7_dwell_chain(ps))
twice("H5_literal (j_bn record alone, P_dwell NaN, sums finite)",
      core_mut=lambda c: c.__setitem__("P_dwell", float("nan")),
      obs_mut=lambda o: o["loads_observed"].__setitem__("P_dwell", float("nan")),
      extra_records=[T._r7_dwell_nan(ps)])

# (c) of the recheck: TECH-arm, then FAIL in another software key - the FAIL stands; v2.2 also writes the arm's notes
# into the summary's arm entry (env_notes).
vals = T.s202_values()
OLD, NEW = dict(T._V2_OLD_ENV), dict(T._V2_NEW_ENV)
base = {t: [T._v2_att(drv, t, 1, vals=vals)] for t in T.TAGS}
s = dict(base)
s["R7"] = [T._v2_nan_load(drv, "R7", 1, vals=vals, env=OLD),
           T._v2_att(drv, "R7", 2, vals=vals, env=NEW, core_mut=lambda c: T.set_ledger_positive(c, blade=1.0e-10),
                     rows=[T.row("PINCH", 7, 7, 1.0e-10)])]
r = T._v21_suite(drv, s)
aid = R7["arm_id"]
emit("c_summary_arm_entry_R7", {"verdict": r["verdict"], "verify_rc": r["verify_rc"],
                                "entry": {k: r["summary"]["arms"][aid].get(k)
                                          for k in ("class", "fail_gate", "deterministic_fail", "env_notes")}})
