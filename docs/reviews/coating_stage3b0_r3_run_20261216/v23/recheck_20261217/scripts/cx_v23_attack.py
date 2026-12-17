"""v2.3 recheck - RC2-01 waiver breadth attacks and RC2-02 honest controls, RC_VER = v22 | v23 (same inputs on both).

R7 exception receipts (no core result unless stated) with a minimal observer, built like the v2.3 tests build them
(own copy of the helper so the v2.2 copy runs it too).  Each line: class, record<->receipt contradiction codes, the
single-attempt next action.  Labels say which receipts are honest (H) and which cannot come from an honest run (X):
X cases are damaged / contradictory receipts (section 6-4: TECH-tool), H cases must not be TECH-tool.

Honest signal cut inside the observer (the only case the waiver is needed for): the worker's SIGTERM handler raises
TerminationSignal inside on_step of call N; the kernel frame is in the traceback (timing IN_STEP, its locals steps_done =
N, pname, ph_step) and the observer counted call N before on_step (real_projection_calls = N)."""
import copy, math
from _common import T, drv, short, emit, VER

spec7 = drv.spec_by_tag()["R7"]
R5 = 61645                      # R7 RELEASE phase step 5
OLD = T._V2_OLD_ENV
nf, nf_step, chain_step, run_record = T.nf, T.nf_step, T.chain_step, T.run_record
CONTRA = "NONFINITE_RECORD_CONTRADICTS_RECEIPT"


def sig_ex(kind="TerminationSignal", **over):
    et = drv.TerminationSignal if kind == "TerminationSignal" else KeyboardInterrupt
    try:
        raise et("SIGTERM")
    except BaseException as exc:  # noqa: BLE001
        ex = drv.attribute_exception(exc, core_returned=False)
    ex.update(over)
    return ex


def honest_sig(step=R5, phase="RELEASE", ph_step=5, kind="TerminationSignal"):
    """What attribute_exception writes for a signal raised inside on_step of call `step` (kernel frame IN_STEP)."""
    return sig_ex(kind, first_repo_module="scripts/coating_mpm_stage3b0_r3.py", first_repo_function="_raise_term",
                  first_repo_line=4371, timing="IN_STEP", phase=phase, phase_step=ph_step, steps_done=step)


def kernel_ex(kind):
    return {"type": kind, "message": "synthetic", "first_repo_module": "scripts/coating_mpm_stage3b.py",
            "first_repo_line": 1400, "first_repo_function": "_run_multifield_7disk_core", "timing": "IN_STEP",
            "phase": "RELEASE", "phase_step": 5, "steps_done": R5, "locked_core": True, "python_cause_type": None,
            "wrapped_cause": None, "derived_from_nonfinite": False}


def exc_receipt(recs, *, calls="last", ex=None, obs_extra=None, attempt=1, core_raw=None):
    ex = ex if ex is not None else honest_sig()
    obs = {"memory_errors": 0, "internal_errors": 0, "unmapped_calls": 0, "n_viol_b": 0}
    if calls == "last":
        calls = max(r["step"] for r in recs if r.get("site") == "step")
    if calls is not None:
        obs["real_projection_calls"] = calls
    obs.update(copy.deepcopy(obs_extra or {}))
    rec = drv.build_receipt(spec7, None, obs, attempt=attempt, env=OLD, code=drv.code_sha256_record(),
                            nonfinite_records=recs, exception=ex, smoke=False)
    if core_raw is not None:
        rec["core_result_raw"] = core_raw
    rr = run_record(drv, "R7", attempt=attempt, cause=drv.cause_from_status(rec["status"]), exception=ex, env=OLD)
    return rec, rr


def show(label, rec, rr, extra=None):
    res = drv.classify_attempt(rec, rr, spec7)
    out = {"class": res["class"], "contra": [r[len(CONTRA) + 1:] for r in (res.get("tech_reasons_tool") or [])
                                             if str(r).startswith(CONTRA)],
           "other_tool": [r for r in (res.get("tech_reasons_tool") or []) if not str(r).startswith(CONTRA)][:4],
           "next": drv.resolve_arm([res]).get("next_action")}
    if extra:
        out.update(extra)
    emit(label, out)
    return res


def phase_max(phase, at_step, *, k_before=0.0, phase_step=None):
    return {"calls": 3, "n_jbn_positive": 0, "max_jbn": 0.0, "n_w_blade_positive": 2, "sum_w_blade_positive": 3e-15,
            "max_w_blade_positive": 2e-15, "max_at_phase_step": phase_step, "max_at_step": at_step,
            "k_before_at_max": k_before, "w_b_at_max": 0.0, "n_mass_nodes_at_max": 100, "ulp_ratio_at_max": None}


def obs_rec(path):
    return nf(path, site="observer", reason="NONFINITE_OBSERVER")


lone = lambda s=R5, ps=5, ph="RELEASE": [nf_step("j_bn", ph, ps, s)]   # noqa: E731
fin0 = {"sum_pos_blade_observed": 0.0}
print(f"VER {VER}")

# ---- A. the exception's own place (timing / steps_done / phase) is not read by the waiver ----
show("A0 H control: honest in-observer cut (IN_STEP, steps_done = calls = 61645) + lone j_bn at 61645", *exc_receipt(lone()))
show("A1 X timing PRE_STEP (no loop step ran; the v2.3 tests' own signal record) + lone j_bn at 61645",
     *exc_receipt(lone(), ex=sig_ex()))
show("A2 X timing POST_LOOP (every call finished) + lone j_bn at 61645", *exc_receipt(lone(), ex=honest_sig() | {
    "timing": "POST_LOOP", "phase": None, "phase_step": None, "steps_done": None}))
show("A3 X IN_STEP steps_done = calls + 1 (signal before call 61646 was counted: call 61645 finished) + lone j_bn at 61645",
     *exc_receipt(lone(), ex=honest_sig(step=R5 + 1, ph_step=6)))
show("A4 X IN_STEP steps_done = calls but phase PINCH / phase_step 9 (record place RELEASE 5) + lone j_bn at 61645",
     *exc_receipt(lone(), ex=honest_sig(phase="PINCH", ph_step=9)))
show("A5 H/X earlier-step defect (lone j_bn at 61643) + lone j_bn at the cut step 61645",
     *exc_receipt(lone(R5 - 2, 3) + lone()))
for k in ("SystemExit", "GeneratorExit", "ArithmeticError"):
    show(f"A6 X not a signal: {k} (kernel IN_STEP record) + lone j_bn at 61645", *exc_receipt(lone(), ex=kernel_ex(k)))
show("A6 X not a signal: worker MemoryError record (no place) + lone j_bn at 61645",
     *exc_receipt(lone(), ex={"type": "MemoryError", "first_repo_module": None, "timing": None}))
show("A7 H KeyboardInterrupt (honest place) + lone j_bn at 61645", *exc_receipt(lone(), ex=honest_sig(kind="KeyboardInterrupt")))

# ---- B. real_projection_calls: missing / invalid / forged ----
show("B1 X calls missing (an honest report always has it) + lone j_bn at 61645", *exc_receipt(lone(), calls=None))
for v in (-1, 10 ** 13):
    show(f"B2 X calls = {v} (int, _counter -> None, not flagged) + lone j_bn at 61645", *exc_receipt(lone(), calls=v))
for v in (True, 61645.0, "61645"):
    show(f"B3 X calls = {v!r} (wrong type) + lone j_bn at 61645", *exc_receipt(lone(), calls=v))
cbp = {"PINCH": 54962, "DWELL": 6678, "RELEASE": 5, "HOLD_FREE": 0}
show("B4 X calls forged to 61643 = the defect step (calls_by_phase sums to 61645, RELEASE calls 5, exception steps_done "
     "61645) + lone j_bn at 61643 only", *exc_receipt(lone(R5 - 2, 3), calls=R5 - 2, obs_extra={
         "calls_by_phase": cbp, "per_phase": {"RELEASE": phase_max("RELEASE", None) | {"calls": 5}}}))
show("B5 H/X calls = 105319 (planned; cut far after) + lone j_bn at 61645", *exc_receipt(lone(), calls=105319))

# ---- C. w_blade at the cut step and the observed sum ----
show("C1 X lone w_blade NaN at the cut step + finite observed sum (NaN needs a non-finite operand = an upstream record)",
     *exc_receipt([nf_step("w_blade", "RELEASE", 5, R5, "nan")], obs_extra=fin0))
show("C2 H lone w_blade +inf at the cut step + finite observed sum (finite operands overflowed)",
     *exc_receipt([nf_step("w_blade", "RELEASE", 5, R5, "+inf")], obs_extra=fin0))
show("C3 H/X lone w_blade NaN at the cut step + null observed sum (v2.2 known-limit class RC2-03 (c))",
     *exc_receipt([nf_step("w_blade", "RELEASE", 5, R5, "nan")], obs_extra={"sum_pos_blade_observed": None}))
show("C4 X lone w_blade NaN at an earlier step 61643 + cut at 61645 + finite observed sum",
     *exc_receipt([nf_step("w_blade", "RELEASE", 3, R5 - 2, "nan")], calls=R5, obs_extra=fin0))

# ---- D. maxima: cut_leaves trusts max_at_step == cut step without the phase bounds ----
show("D0 H control: RELEASE max at the cut step (max_at_phase_step 5 = 61645) + its ULP ratio record",
     *exc_receipt([obs_rec("per_phase.RELEASE.ulp_ratio_at_max")], calls=R5,
                  obs_extra={"per_phase": {"RELEASE": phase_max("RELEASE", R5, phase_step=5)}}))
show("D1 X PINCH max_at_step = 61645 (a RELEASE step, outside PINCH 1..54962) + PINCH ULP ratio record",
     *exc_receipt([obs_rec("per_phase.PINCH.ulp_ratio_at_max")], calls=R5,
                  obs_extra={"per_phase": {"PINCH": phase_max("PINCH", R5, phase_step=5)}}))
show("D2 X two phases (PINCH and DWELL) both with max_at_step = 61645 + both ULP ratio records",
     *exc_receipt([obs_rec("per_phase.PINCH.ulp_ratio_at_max"), obs_rec("per_phase.DWELL.ulp_ratio_at_max")], calls=R5,
                  obs_extra={"per_phase": {"PINCH": phase_max("PINCH", R5, phase_step=5),
                                           "DWELL": phase_max("DWELL", R5, phase_step=5)}}))
show("D3 X RELEASE max_at_step = 61645 but max_at_phase_step = 1 (start + 1 - 1 = 61641) + ULP ratio record",
     *exc_receipt([obs_rec("per_phase.RELEASE.ulp_ratio_at_max")], calls=R5,
                  obs_extra={"per_phase": {"RELEASE": phase_max("RELEASE", R5, phase_step=1)}}))
show("D4 X RELEASE max at 61645 with k_before_at_max = 1.0 (> 0) + its ULP ratio record (clean leaf anyway)",
     *exc_receipt([obs_rec("per_phase.RELEASE.ulp_ratio_at_max")], calls=R5,
                  obs_extra={"per_phase": {"RELEASE": phase_max("RELEASE", R5, phase_step=5, k_before=1.0)}}))

# ---- E. impulse checks at the cut step ----
show("E1 X PINCH lone j_bn at the cut step 100 + finite I_pinch (pinch_ps appended before any record)",
     *exc_receipt(lone(100, 100, "PINCH"), obs_extra={"loads_observed": {"I_pinch": 1.0}}))
show("E2 X DWELL window lone j_bn at the cut step (phase step 3340) + finite P_dwell",
     *exc_receipt(lone(54962 + 3340, 3340, "DWELL"), obs_extra={"loads_observed": {"P_dwell": 0.5}}))
show("E3 H PINCH lone j_bn at the cut step 100 + null I_pinch", *exc_receipt(lone(100, 100, "PINCH"),
                                                                             obs_extra={"loads_observed": {"I_pinch": None}}))

# ---- F. core_result_raw not a dict ----
show("F1 X core_result_raw = 'garbage' (not a dict, not null) + honest signal + lone j_bn at 61645",
     *exc_receipt(lone(), core_raw="garbage"))
show("F2 X core_result_raw = [] + honest signal + lone j_bn at 61645", *exc_receipt(lone(), core_raw=[]))

# ---- G. the downstream path: attempt 1 (X receipt) then a clean attempt 2 in the same pin ----
vals = T.s202_values()
rec2 = T.make_receipt(drv, "R7", attempt=2, env=OLD, vals=vals)
res2 = drv.classify_attempt(rec2, run_record(drv, "R7", attempt=2, env=OLD), spec7)
for lab, kw in (("A1 PRE_STEP + lone j_bn", {"ex": sig_ex()}), ("B2 calls -1 + lone j_bn", {"calls": -1}),
                ("A3 steps_done = calls + 1 + lone j_bn", {"ex": honest_sig(step=R5 + 1, ph_step=6)})):
    r1 = drv.classify_attempt(*exc_receipt(lone(), **kw), spec7)
    fin = drv.resolve_arm([r1, res2])
    emit(f"G {lab} -> attempt 2 clean (class {res2['class']})", {"a1": r1["class"], "arm": fin.get("class"),
                                                                    "next": fin.get("next_action"),
                                                                    "tech": (fin.get("tech_reasons") or [])[:3]})

# ---- H. RC2-02 honest controls (core present) ----
nan = float("nan")


def sep_nan(key, d=2, comp=None):
    def mut(c):
        if comp is None:
            c["per_disk_separation"][d][key] = nan
        else:
            c["per_disk_separation"][d][key][comp] = nan
    return mut


cats = None
_probe = T.make_core(dict(spec7))
cats = [e.get("outcome_category") for e in _probe["per_disk_separation"]]
emit("H0 R7 synthetic core per-disk categories", cats)
for lab, mut in (("SEPARATED disk 2 separation_ke NaN", sep_nan("separation_ke")),
                 ("SEPARATED disk 2 separation_com_v[0] NaN", sep_nan("separation_com_v", comp=0)),
                 ("SEPARATED disk 2 separation_com_v[1] NaN", sep_nan("separation_com_v", comp=1)),
                 ("SEPARATED disk 2 separation_ke +inf", lambda c: c["per_disk_separation"][2].__setitem__(
                     "separation_ke", math.inf))):
    r1, fin = T._v21_twice(drv, "R7", core_mut=mut)
    emit(f"H1 H {lab}: attempt 1 / twice", {"a1": r1["class"], "contra": [x for x in T._v21_contra(r1)],
                                             "arm": fin["class"], "det": fin.get("deterministic_fail")})
# r2_return form of the honest SEPARATED NaN (the same path at the r2 site)
rec = T.make_receipt(drv, "R7", core_mut=sep_nan("separation_ke"))
recs = [dict(r, site="r2_return") if r["path"].startswith("per_disk_separation") else r for r in rec["nonfinite_records"]]
emit("H2 H SEPARATED separation_ke NaN recorded at r2_return (unit)",
     drv.record_receipt_problems(rec, recs, spec7["phases"]))
