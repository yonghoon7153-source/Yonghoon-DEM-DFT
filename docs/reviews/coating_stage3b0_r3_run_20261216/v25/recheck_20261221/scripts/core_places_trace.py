"""Recheck 12-21 (v2.5 RC4-01, honest side): every (phase, phase step, steps done) state the locked core 3B frame holds
on a line of its phase loop [1209, 1644], collected by a Python line trace on real 12-cell smoke runs, checked against
exception_place_set (signal = asynchronous; ArithmeticError = TECH-arm).  Schedules: normal, zero-length phases, a
time-limit break (fake monotonic clock in the locked module), domain-exit breaks (patched per-disk bounds check in the
locked module; pre-step stencil ValueError raised from the trace) and all disks isolated in RELEASE.  Then end-to-end
cuts: TerminationSignal / ArithmeticError raised from the trace at chosen states -> receipt -> classify_attempt.
No OS signal; the locked file is not edited (module attributes are swapped back after each run)."""
from scripts import test_coating_mpm_stage3b0_r3 as t
import json, sys, time as _real_time

d = t._drv()
t.setUpModule()
s3b = d.s3b
CORE_FILE = s3b.__file__
CORE_NAME = d.CORE_FUNC_NAME
LO, HI = d._core_loop()
HAS = hasattr(d, "exception_place_problems")
eng = t.cm.load_engine(t.REPO)
DT = 0.5 * t.cm.dt_cfl(12)
VB = t.cm.V_B


def show(tag, **kw):
    print(tag, json.dumps(kw, sort_keys=True, ensure_ascii=True, default=str))


def sched(n):
    return [("PINCH", n[0], DT, 0.0, -VB), ("DWELL", n[1], DT, 0.0, 0.0), ("RELEASE", n[2], DT, 0.0, VB),
            ("HOLD_FREE", n[3], DT, 0.0, 0.0)]


class FakeTime:
    """time module stand-in for the locked module: monotonic() = 0 for the first `n_zero` calls, then 1e12."""

    def __init__(self, n_zero):
        self.n, self.n_zero = 0, n_zero

    def monotonic(self):
        self.n += 1
        return 0.0 if self.n <= self.n_zero else 1e12

    def __getattr__(self, k):
        return getattr(_real_time, k)


def is_core(fr):
    return fr.f_code.co_name == CORE_NAME and fr.f_code.co_filename == CORE_FILE


def run(phases, *, states=None, raise_at=None, pre_stencil_exit=None, fake_time=None, bounds_exit=None):
    """One smoke run; states (set) collects (line, pname, ph_step, steps_done); raise_at = (pred, exc factory)."""
    fired = {"n": 0, "at": None}
    calls = {"bounds": 0}
    real_bounds = s3b._check_stencil_bounds_per_disk
    real_time = s3b.time

    def bounds(x, se_ids, active, g):
        calls["bounds"] += 1
        if bounds_exit is not None and calls["bounds"] == bounds_exit[0]:
            return sorted(active) if bounds_exit[1] == "all" else sorted(active)[:1]
        return real_bounds(x, se_ids, active, g)

    def local(fr, ev, arg):
        if ev != "line" or not (LO <= fr.f_lineno <= HI):
            return local
        L = fr.f_locals
        st = (fr.f_lineno, L.get("pname"), L.get("ph_step"), L.get("steps_done"))
        if states is not None:
            states.add(st)
        if pre_stencil_exit is not None and fr.f_lineno == pre_stencil_exit[0] and st[1:3] == pre_stencil_exit[1] \
                and fired["n"] == 0:
            fired["n"] += 1
            fired["at"] = st
            raise ValueError("synthetic: left supported grid")
        if raise_at is not None and fired["n"] == 0 and raise_at[0](st):
            fired["n"] += 1
            fired["at"] = st
            sys.settrace(None)
            raise raise_at[1]()
        return local

    def glob(fr, ev, arg):
        if ev == "call" and is_core(fr):
            return local
        return None

    s3b._check_stencil_bounds_per_disk = bounds
    if fake_time is not None:
        s3b.time = fake_time
    try:
        sys.settrace(glob)
        try:
            rec = d.run_smoke(eng, cells=12, seed=202, phases=phases, y_blade0=t.r2.Y_BLADE0_R2, y_b_end_snap=None)
        finally:
            sys.settrace(None)
    finally:
        s3b._check_stencil_bounds_per_disk = real_bounds
        s3b.time = real_time
    return rec, fired


def place_codes(phases, st, typ):
    line, pn, ps, sd = st
    ex = {"type": typ, "message": "x", "first_repo_module": d.CORE_FILE_REL, "first_repo_line": line,
          "first_repo_function": CORE_NAME, "timing": "IN_STEP", "phase": str(pn) if pn is not None else None,
          "phase_step": ps, "steps_done": sd, "locked_core": True, "python_cause_type": None, "wrapped_cause": None,
          "derived_from_nonfinite": False}
    return d.exception_place_problems(ex, [list(p) for p in phases], observer=None, recs=[]) if HAS else None


VARIANTS = [
    ("V1 normal [3,2,3,2]", sched((3, 2, 3, 2)), {}),
    ("V2 DWELL 0 [3,0,3,2]", sched((3, 0, 3, 2)), {}),
    ("V3 HOLD_FREE 0 [3,2,3,0]", sched((3, 2, 3, 0)), {}),
    ("V4 PINCH 0 [0,2,3,2]", sched((0, 2, 3, 2)), {}),
    ("V5 time limit at DWELL step 2 (global 5)", sched((3, 2, 3, 2)), {"fake_time": "5"}),
    ("V6 time limit at HOLD_FREE step 1 (global 9)", sched((3, 2, 3, 2)), {"fake_time": "9"}),
    ("V7 time limit at PINCH step 1 (global 1)", sched((3, 2, 3, 2)), {"fake_time": "1"}),
    ("V8 domain exit after step PINCH 2", sched((3, 2, 3, 2)), {"bounds_exit": (2, "one")}),
    ("V9 domain exit after step DWELL 2 (last DWELL step)", sched((3, 2, 3, 2)), {"bounds_exit": (5, "one")}),
    ("V10 all disks isolated at RELEASE 1", sched((3, 2, 3, 2)), {"bounds_exit": (6, "all")}),
    ("V11 pre-step stencil exit at DWELL 1", sched((3, 2, 3, 2)), {"pre_stencil_exit": (1253, ("DWELL", 1))}),
    ("V12 pre-step stencil exit at RELEASE 2", sched((3, 2, 3, 2)), {"pre_stencil_exit": (1253, ("RELEASE", 2))}),
]
census = {}
for name, ph, kw in VARIANTS:
    states = set()
    k = dict(kw)
    if "fake_time" in k:
        # t0 (L869) + one L1227 check per step before the target step return 0; the target step's check returns 1e12
        k["fake_time"] = FakeTime(int(k["fake_time"]))
    t0 = _real_time.time()
    try:
        rec, fired = run(ph, states=states, **k)
        status = rec.get("status")
        e = rec.get("exception") or {}
    except Exception as exc:  # noqa: BLE001
        status, e = "RUN_ERROR:" + type(exc).__name__ + ":" + str(exc)[:80], {}
    census[name] = (ph, states)
    bad_async = sorted({st for st in states if place_codes(ph, st, "TerminationSignal")}, key=str) if HAS else "n/a"
    bad_sync = sorted({st for st in states if st[0] not in (LO, LO + 1, LO + 2)
                       and place_codes(ph, st, "ArithmeticError")}, key=str) if HAS else "n/a"
    sds = sorted({st[3] for st in states if type(st[3]) is int})
    allowed = sum(len(d.exception_place_set([list(p) for p in ph], sd, asynchronous=True)) for sd in sds) if HAS else None
    seen = len({st[1:] for st in states})
    show(name, status=status, exc_timing=e.get("timing"), n_line_events_distinct=len(states), distinct_places=seen,
         allowed_places_async_over_seen_sd=allowed, guard_rejects_async=bad_async[:6] if HAS else bad_async,
         n_rej_async=len(bad_async) if HAS else None, guard_rejects_sync_outside_loop_head=bad_sync[:6] if HAS else bad_sync,
         n_rej_sync=len(bad_sync) if HAS else None, secs=round(_real_time.time() - t0, 1))

# --- end to end: raise at chosen states of V1 / V5 / V8 / V2, classify the receipt
E2E = [
    ("E01 signal L1209 PINCH->DWELL (PINCH,3)@3", "V1 normal [3,2,3,2]", lambda s: s[0] == 1209 and s[1:] == ("PINCH", 3, 3), "sig"),
    ("E02 signal L1210 DWELL prep (DWELL,3)@3", "V1 normal [3,2,3,2]", lambda s: s[0] == 1210 and s[1:] == ("DWELL", 3, 3), "sig"),
    ("E03 signal L1213 RELEASE prep (RELEASE,2)@5", "V1 normal [3,2,3,2]", lambda s: s[0] == 1213 and s[1:] == ("RELEASE", 2, 5), "sig"),
    ("E04 signal L1220 HOLD_FREE prep (HOLD_FREE,3)@8", "V1 normal [3,2,3,2]", lambda s: s[0] == 1220 and s[1:] == ("HOLD_FREE", 3, 8), "sig"),
    ("E05 signal L1209 first (None,None)@0", "V1 normal [3,2,3,2]", lambda s: s[0] == 1209 and s[1:] == (None, None, 0), "sig"),
    ("E06 signal L1227 (RELEASE,1)@5", "V1 normal [3,2,3,2]", lambda s: s[0] == 1227 and s[1:] == ("RELEASE", 1, 5), "sig"),
    ("E07 signal L1269 (RELEASE,1)@6", "V1 normal [3,2,3,2]", lambda s: s[0] == 1269 and s[1:] == ("RELEASE", 1, 6), "sig"),
    ("E08 signal L1644 last (HOLD_FREE,2)@10", "V1 normal [3,2,3,2]", lambda s: s[0] == 1644 and s[1:] == ("HOLD_FREE", 2, 10), "sig"),
    ("E09 arith L1213 RELEASE prep (RELEASE,2)@5", "V1 normal [3,2,3,2]", lambda s: s[0] == 1213 and s[1:] == ("RELEASE", 2, 5), "arith"),
    ("E10 arith L1253 (DWELL,1)@3 pre-increment", "V1 normal [3,2,3,2]", lambda s: s[0] == 1253 and s[1:] == ("DWELL", 1, 3), "arith"),
    ("E11 arith L1269 (HOLD_FREE,2)@10", "V1 normal [3,2,3,2]", lambda s: s[0] == 1269 and s[1:] == ("HOLD_FREE", 2, 10), "arith"),
    ("E12 signal L1210 after time-limit break (RELEASE,2)@4", "V5 time limit at DWELL step 2 (global 5)", lambda s: s[0] == 1210 and s[1:] == ("RELEASE", 2, 4), "sig"),
    ("E13 signal L1210 after domain-exit break (DWELL,2)@2", "V8 domain exit after step PINCH 2", lambda s: s[0] == 1210 and s[1:] == ("DWELL", 2, 2), "sig"),
    ("E14 signal L1210 RELEASE prep, DWELL 0 (RELEASE,3)@3", "V2 DWELL 0 [3,0,3,2]", lambda s: s[0] == 1210 and s[1:] == ("RELEASE", 3, 3), "sig"),
    ("E15 arith L1210 after time-limit break (RELEASE,2)@4 [sync, not raisable there]", "V5 time limit at DWELL step 2 (global 5)", lambda s: s[0] == 1210 and s[1:] == ("RELEASE", 2, 4), "arith"),
]
VMAP = {n: (ph, kw) for n, ph, kw in VARIANTS}
for name, var, pred, kind in E2E:
    ph, kw = VMAP[var]
    k = dict(kw)
    if "fake_time" in k:
        k["fake_time"] = FakeTime(int(k["fake_time"]))
    fac = (lambda: d.TerminationSignal("synthetic")) if kind == "sig" else (lambda: ArithmeticError("synthetic"))
    try:
        rec, fired = run(ph, raise_at=(pred, fac), **k)
    except Exception as exc:  # noqa: BLE001
        show(name, run_error=type(exc).__name__, msg=str(exc)[:100])
        continue
    e = rec.get("exception") or {}
    a = d.classify_attempt(rec, None, None, check_identity=False, run_record_required=False)
    show(name, fired=fired["n"], at=fired["at"], status=rec.get("status"), timing=e.get("timing"),
         place=[e.get("phase"), e.get("phase_step"), e.get("steps_done"), e.get("first_repo_line")],
         cls=a["class"], tool=[r for r in a["tech_reasons_tool"]][:3], action=d.resolve_arm([a]).get("next_action"))
show("guard", blocked=t._S404_GUARD.get("blocked"))
t.tearDownModule()
