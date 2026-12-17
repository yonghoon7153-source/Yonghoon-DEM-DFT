"""PA counterexamples part 2: return-site records that contradict the returned value; DWELL window record alone."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short
vals = T.s202_values()
spec7 = d.spec_by_tag()["R7"]
n_dw = [p for p in spec7["phases"] if p[0] == "DWELL"][0][1]
w_start = d.dwell_window_first_step(n_dw)
lo_dw = [b for b in d.phase_bounds(spec7["phases"]) if b[0] == "DWELL"][0][1]

def two(tag, mk):
    r1 = T.classify(d, tag, mk(1), T.run_record(d, tag, attempt=1))
    r2 = T.classify(d, tag, mk(2), T.run_record(d, tag, attempt=2))
    return r1, d.resolve_arm([r1, r2])

cases = {
    "core_return_unknown_key": lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf("no_such_key")]),
    "core_return_P_bar_W_but_value_finite": lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf("P_bar_W")]),
    "core_return_n_attached_but_value_finite": lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf("n_attached")]),
    "observer_unknown_path": lambda att: T.make_receipt(d, "R7", vals=vals["R7"], attempt=att,
                                                       extra_records=[T.nf("no_such_obs", site="observer", reason="NONFINITE_OBSERVER")]),
    "dwell_window_jbn_record_but_observed_P_dwell_finite": lambda att: T.make_receipt(
        d, "R7", vals=vals["R7"], attempt=att, extra_records=[T.nf_step("j_bn", "DWELL", w_start, lo_dw + w_start - 1)]),
    "site_with_trailing_newline": lambda att: T.make_receipt(
        d, "R7", vals=vals["R7"], attempt=att, extra_records=[dict(T.nf("P_bar_W"), site="core_return\n")]),
}
for name, mk in cases.items():
    try:
        r1, fin = two("R7", mk)
        emit("C10_" + name, first=short(r1), final_class=fin["class"], deterministic_fail=fin.get("deterministic_fail"),
             fail_gate=fin.get("fail_gate"))
    except Exception as e:
        emit("C10_" + name, error=type(e).__name__ + ":" + str(e)[:160])
