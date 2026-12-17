"""PA counterexamples: scope of the derived-gap exemptions (R3T-P101 / P205 / P113).  Synthetic receipts only."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short
vals = T.s202_values()
spec7 = d.spec_by_tag()["R7"]
tl = lambda k: T.early_stop_mut(d, spec7, "TIME_LIMIT", k)
def tl_rr(att=1):
    return T.run_record(d, "R7", attempt=att, cause="TIME_LIMIT")

# control: TIME_LIMIT in PINCH, untouched
r = T.classify(d, "R7", T.make_receipt(d, "R7", core_mut=tl(20000)), tl_rr()); emit("S0_control_time_limit", **short(r))
# (i) TIME_LIMIT + observer sum differs from ledger sum (finite, not explained by the cause)
def obs_sum(o):
    o["sum_pos_blade_observed"] = (o.get("sum_pos_blade_observed") or 0.0) + 2.0 ** -90
r = T.classify(d, "R7", T.make_receipt(d, "R7", core_mut=tl(20000), obs_mut=obs_sum), tl_rr())
emit("S1_time_limit_plus_observer_sum_tamper", expected="TECH_TOOL", **short(r))
# (ii) TIME_LIMIT + calls in a phase after the stop
def obs_calls(o):
    o["calls_by_phase"]["DWELL"] = 3
r = T.classify(d, "R7", T.make_receipt(d, "R7", core_mut=tl(20000), obs_mut=obs_calls), tl_rr())
emit("S2_time_limit_plus_calls_after_stop", expected="TECH_TOOL", **short(r))
# (iii) complete run with e_scale not read (the P205 exemption must not cover a complete run)
def obs_ns(o):
    o["e_scale_status"] = "NOT_READ"; o["e_scale_observed"] = None
r = T.classify(d, "R7", T.make_receipt(d, "R7", obs_mut=obs_ns))
emit("S3_complete_run_e_scale_not_read", expected="TECH_TOOL", **short(r))
# (iv) 0-step TIME_LIMIT whose observer claims projection calls (contradiction) with e_scale NOT_READ
def zero_calls(o):
    o["e_scale_status"] = "NOT_READ"; o["e_scale_observed"] = None; o["real_projection_calls"] = 5
def tl0(c):
    tl(0)(c); T.set_ledger_positive(c, blade=0.0)
r = T.classify(d, "R7", T.make_receipt(d, "R7", core_mut=tl0, rows=[], obs_mut=zero_calls), tl_rr())
emit("S4c_control_zero_step", **short(T.classify(d, "R7", T.make_receipt(d, "R7", core_mut=tl0, rows=[], obs_mut=lambda o: (o.__setitem__("e_scale_status", "NOT_READ"), o.__setitem__("e_scale_observed", None))), tl_rr())))
emit("S4_zero_step_time_limit_but_calls_5", expected="TECH_TOOL", **short(r))
# (v) a MemoryError extra-call entry used to excuse a finite sum mismatch (extra failure exempts the whole sum compare)
def mem_sum(o):
    o["memory_errors"] = 1
    o["extra_call_failures"] = [{"step": 7, "phase": "PINCH", "phase_step": 7, "which": "before", "type": "MemoryError"}]
    o["extra_call_failures_dropped"] = 0
    o["sum_pos_blade_observed"] = (o.get("sum_pos_blade_observed") or 0.0) * 3.0 + 1e-30
r = T.classify(d, "R7", T.make_receipt(d, "R7", vals=vals["R7"], obs_mut=mem_sum))
emit("S5_memoryerror_entry_plus_sum_mismatch", note="registration: a MemoryError at an extra KE read loses that step's w; sum compare derived", **short(r))
# (vi) MemoryError entry at a step where a positive row exists (the step's w was observed) + sum mismatch
r = T.classify(d, "R7", T.make_receipt(d, "R7", vals=vals["R7"], obs_mut=lambda o: (mem_sum(o), None)[1]))
emit("S6_memoryerror_entry_at_row_step_plus_sum_mismatch", expected="TECH_TOOL (the row proves step 7's w was observed)", **short(r))
