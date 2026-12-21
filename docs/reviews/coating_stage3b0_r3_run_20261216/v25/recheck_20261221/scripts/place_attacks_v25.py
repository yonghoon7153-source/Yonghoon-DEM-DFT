"""Recheck 12-21 (v2.5 RC4-01 closure): exception places at the R7 schedule boundaries and field forms.
R7 = PINCH 54962 · DWELL 6678 · RELEASE 30324 · HOLD_FREE 13355 (boundaries 54962 · 61640 · 91964 · 105319).
Each row: R7 attempt 1 = an exception receipt (no core result, observer of `calls` calls) then a clean attempt 2
('then clean'), and the same record twice ('twice').  The other eight arms are clean.  Prints the attempt classes,
the final class, deterministic FAIL, verdict and verify rc; with v2.5 also exception_place_problems' codes.
Synthetic receipts only; run at a copy root (run_in.sh)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, sys

d = t._drv()
t.setUpModule()
PH = d.spec_by_tag()["R7"]["phases"]
HAS = hasattr(d, "exception_place_problems")
WHICH = sys.argv[1] if len(sys.argv) > 1 else "all"


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=True))


def kx(**kw):
    return dict(t._v23_kernel_ex(), **kw)


def sx(**kw):
    """IN_STEP signal record (TerminationSignal raised in the locked core frame) with fields replaced."""
    return dict(t._v23_kernel_ex(), type="TerminationSignal", message="SIGTERM", **kw)


def att(ex, i, calls, obs_extra=None):
    rec, rr = t._v23_exc_receipt(d, "R7", [], calls=calls, ex=ex, attempt=i, obs_extra=obs_extra)
    return dict(attempt=i, receipt=rec, run_record=rr)


def rr_att(ex, i, cause):
    return {"attempt": i, "receipt": None,
            "run_record": t.run_record(d, "R7", attempt=i, env=t._V2_OLD_ENV, cause=cause, exception=ex)}


def run(tag, a1, a2):
    s = {j: [t._v2_att(d, j, 1)] for j in t.TAGS}
    s["R7"] = [a1, a2]
    inp = {d.spec_by_tag()[j]["arm_id"]: k for j, k in s.items()}
    aid = d.spec_by_tag()["R7"]["arm_id"]
    res = d.resolve_suite(inp)["results"][aid]
    v = t._v21_suite(d, s)
    end = v["per_arm"]["R7"]
    show(tag, a1=res[0]["class"], a1_tool=[r for r in res[0]["tech_reasons_tool"] if "PLACE" in r or "LINE" in r][:2],
         a2=res[1]["class"], final=end["class"], det=end.get("deterministic_fail", False), verdict=v["verdict"],
         verify_rc=v["verify_rc"])


def codes(ex, obs=None):
    if not HAS:
        return "n/a"
    return d.exception_place_problems(ex, PH, observer=obs, recs=[])


def row(tag, ex, calls, both=True, obs_extra=None):
    print("#", tag, "codes", codes(ex), "class", d.classify_exception(ex))
    run(tag + " | then clean", att(ex, 1, calls, obs_extra), t._v2_att(d, "R7", 2))
    if both:
        run(tag + " | twice", att(ex, 1, calls, obs_extra), att(ex, 2, calls, obs_extra))


if WHICH in ("all", "bound"):
    # --- honest boundary places (expected: TECH_ARM; then clean = PASS, twice = deterministic FAIL)
    for nm, ph, ps, sd in (("K01 form1 (PINCH,1)@0", "PINCH", 1, 0), ("K02 form2 (PINCH,1)@1", "PINCH", 1, 1),
                           ("K03 form2 (PINCH,54962)@54962", "PINCH", 54962, 54962),
                           ("K04 form1 (DWELL,1)@54962", "DWELL", 1, 54962),
                           ("K05 form3 (DWELL,54962)@54962", "DWELL", 54962, 54962),
                           ("K06 form3 (RELEASE,6678)@61640", "RELEASE", 6678, 61640),
                           ("K07 form1 (RELEASE,1)@61640", "RELEASE", 1, 61640),
                           ("K08 form3 (HOLD_FREE,30324)@91964", "HOLD_FREE", 30324, 91964),
                           ("K09 form2 last (HOLD_FREE,13355)@105319", "HOLD_FREE", 13355, 105319),
                           ("K10 form4 (PINCH,None)@0", "PINCH", None, 0)):
        row(nm, kx(phase=ph, phase_step=ps, steps_done=sd), sd)
    # --- impossible places next to the boundaries (expected: TECH_TOOL -> TECH_HOLD)
    for nm, ph, ps, sd in (("F01 (PINCH,54963)@54962", "PINCH", 54963, 54962),
                           ("F02 (DWELL,6679)@61640", "DWELL", 6679, 61640),
                           ("F03 (RELEASE,6678)@61641 prep form one step late", "RELEASE", 6678, 61641),
                           ("F04 (RELEASE,6677)@61640", "RELEASE", 6677, 61640),
                           ("F05 (HOLD_FREE,13356)@105319", "HOLD_FREE", 13356, 105319),
                           ("F06 (HOLD_FREE,13355)@105320 beyond total", "HOLD_FREE", 13355, 105320),
                           ("F07 (None,None)@0 TECH-arm (async-only form)", None, None, 0),
                           ("F08 (DWELL,100)@99 TECH-arm (async-only form 5)", "DWELL", 100, 99),
                           ("F09 (PINCH,None)@1", "PINCH", None, 1),
                           ("F10 (HOLD_FREE,None)@91964", "HOLD_FREE", None, 91964)):
        row(nm, kx(phase=ph, phase_step=ps, steps_done=sd), min(sd, 105319), both=False)
    # --- async-only forms with a signal (expected: TECH_RESOURCE -> rerun -> PASS)
    for nm, ph, ps, sd in (("S01 signal (None,None)@0", None, None, 0),
                           ("S02 signal (DWELL,100)@99 next phase before early-stop break", "DWELL", 100, 99),
                           ("S03 signal (DWELL,100)@100 after-increment break", "DWELL", 100, 100),
                           ("S04 signal (HOLD_FREE,5)@61645 next phase of RELEASE 5", "HOLD_FREE", 5, 61645),
                           ("S05 signal (PINCH,5)@61645 (no form)", "PINCH", 5, 61645),
                           ("S06 signal (HOLD_FREE,13356)@105319 (no form)", "HOLD_FREE", 13356, 105319)):
        row(nm, sx(phase=ph, phase_step=ps, steps_done=sd), sd, both=False)

if WHICH in ("all", "form"):
    # --- field forms (expected: TECH_TOOL)
    for nm, kw in (("N01 phase ' RELEASE'", {"phase": " RELEASE"}), ("N02 phase 'release'", {"phase": "release"}),
                   ("N03 phase 'RELEASE'+ZWSP", {"phase": "RELEASE\u200b"}),
                   ("N04 phase fullwidth", {"phase": "\uff32\uff25\uff2c\uff25\uff21\uff33\uff25"}),
                   ("N05 phase 5 (int)", {"phase": 5}), ("N06 phase ''", {"phase": ""}),
                   ("P01 phase_step 5.0", {"phase_step": 5.0}), ("P02 phase_step '5'", {"phase_step": "5"}),
                   ("P03 phase_step False", {"phase_step": False}), ("P04 phase_step 10**13", {"phase_step": 10 ** 13}),
                   ("D01 steps_done None", {"steps_done": None}), ("D02 steps_done 61645.0", {"steps_done": 61645.0}),
                   ("D03 steps_done '61645'", {"steps_done": "61645"}), ("D04 steps_done 10**12+1", {"steps_done": 10 ** 12 + 1}),
                   ("L01 first_repo_line None (locked module)", {"first_repo_line": None}),
                   ("L02 first_repo_line True", {"first_repo_line": True}),
                   ("L03 first_repo_line 1400.0", {"first_repo_line": 1400.0}),
                   ("L04 first_repo_line '1400'", {"first_repo_line": "1400"}),
                   ("L05 first_repo_line 10**12+1", {"first_repo_line": 10 ** 12 + 1}),
                   ("L06 first_repo_function None", {"first_repo_function": None}),
                   ("L07 first_repo_function 'other'", {"first_repo_function": "other"}),
                   ("L08 locked_core False (locked module)", {"locked_core": False}),
                   ("T01 timing 'in_step'", {"timing": "in_step"}), ("T02 timing None", {"timing": None})):
        row(nm, kx(**kw), t._R7_R5, both=nm.startswith("L01"))
    # --- PRE_STEP signal with observer counters of other forms (honest calls 0; expected TECH_TOOL)
    pre = t._v23_signal_ex(d)
    print("# pre record", pre.get("timing"), pre.get("phase"), pre.get("phase_step"), pre.get("steps_done"),
          pre.get("python_cause_type"))
    for nm, calls, extra in (("O01 PRE_STEP calls 0 honest", 0, None),
                             ("O02 PRE_STEP calls 61645.0", 61645.0, {"extra_observation_calls": 0, "calls_by_phase": {}}),
                             ("O03 PRE_STEP calls '61645'", "61645", {"extra_observation_calls": 0, "calls_by_phase": {}}),
                             ("O04 PRE_STEP calls True", True, {"extra_observation_calls": 0, "calls_by_phase": {}}),
                             ("O05 PRE_STEP calls -1", -1, {"extra_observation_calls": 0, "calls_by_phase": {}}),
                             ("O06 PRE_STEP calls 0, extra KE 2", 0, {"extra_observation_calls": 2}),
                             ("O07 PRE_STEP calls 0, calls_by_phase list", 0, {"calls_by_phase": [["PINCH", 5]]}),
                             ("O08 PRE_STEP calls 0, calls_by_phase PINCH 5", 0, {"calls_by_phase": {"PINCH": 5}})):
        row(nm, pre, calls, both=False, obs_extra=extra)
    for nm, pct in (("C01 PRE_STEP calls 61645 + python_cause_type ''", ""),
                    ("C02 PRE_STEP calls 61645 + python_cause_type '   '", "   "),
                    ("C03 PRE_STEP calls 61645 + python_cause_type 'ArithmeticError'", "ArithmeticError"),
                    ("C04 PRE_STEP calls 61645 + python_cause_type 5 (int)", 5)):
        row(nm, dict(pre, python_cause_type=pct), t._R7_R5, both=False)

if WHICH in ("all", "rr"):
    # --- run record only (no receipt): the worker's writers
    mem_bare = {"type": "MemoryError", "first_repo_module": None, "timing": None}
    for nm, ex, cause in (("R01 bare MemoryError, cause MEMORY (honest)", mem_bare, "MEMORY"),
                          ("R02 bare MemoryError, cause EXCEPTION", mem_bare, "EXCEPTION"),
                          ("R03 bare MemoryError + phase RELEASE", dict(mem_bare, phase="RELEASE"), "MEMORY"),
                          ("R04 bare MemoryError + first_repo_line 1400", dict(mem_bare, first_repo_line=1400), "MEMORY"),
                          ("R05 MemoryError timing None, module locked", dict(mem_bare, first_repo_module="scripts/coating_mpm_stage3b.py"), "MEMORY"),
                          ("R06 KeyError timing None (not MemoryError)", dict(mem_bare, type="KeyError"), "EXCEPTION"),
                          ("R07 signal PRE_STEP run record (honest)", t._v23_signal_ex(d), "SIGNAL"),
                          ("R08 signal IN_STEP (RELEASE,5)@61645 run record", sx(), "SIGNAL"),
                          ("R09 signal IN_STEP (RELEASE,5)@61650 run record", sx(steps_done=61650), "SIGNAL")):
        print("#", nm, "codes", codes(ex) if HAS else "n/a")
        try:
            run(nm + " | then clean", rr_att(ex, 1, cause), t._v2_att(d, "R7", 2))
        except Exception as exc:  # noqa: BLE001
            print(nm, "ERROR", type(exc).__name__, str(exc)[:120])
t.tearDownModule()
