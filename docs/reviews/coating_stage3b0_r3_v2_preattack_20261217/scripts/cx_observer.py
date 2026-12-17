"""PA counterexample: MemoryError inside R3Observer.on_step after the per-phase counters moved (partial state).
Part A drives the real R3Observer.wrap with a stand-in projection (no MPM core).  Part B classifies a receipt
carrying exactly that partial state (synthetic R7 receipt)."""
import sys, math
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short
import numpy as np

cm = d.cm
dt = 1.0e-4
phases = [("PINCH", 10, dt, 0.0, -cm.V_B)]
W = 2.0 ** -40

def drive(fault_target):
    obs = d.R3Observer(phases, cm.SIGMA_Y)
    seq = {"n": 0}
    def fake_ke(mass, gv):
        seq["n"] += 1
        # call order per step: before, after.  Step 3 'after' gets +W -> w_blade = W > 0
        return 1.0 + (W if seq["n"] == 6 else 0.0)
    def real(xy, mass, gv, y_b, vxb, vyb, dt_ph, g_in, *a, **k):
        return (0.0, 0.0)
    wrapped = obs.wrap(real)
    real_cnz = np.count_nonzero
    state = {"armed": True}
    def flaky_cnz(*a, **k):
        if fault_target == "count_nonzero" and state["armed"]:
            state["armed"] = False
            raise MemoryError("synthetic")
        return real_cnz(*a, **k)
    with mock.patch.object(cm, "grid_ke", fake_ke), mock.patch.object(d.np, "count_nonzero", flaky_cnz):
        for k in range(10):
            wrapped(None, np.ones(4), np.zeros((4, 2)), 0.9, 0.0, -cm.V_B, dt, 300)
    rep = obs.report()
    st = rep["per_phase"]["PINCH"]
    return {"n_w_blade_positive": st["n_w_blade_positive"], "sum_w_blade_positive": st["sum_w_blade_positive"],
            "max_w_blade_positive": st["max_w_blade_positive"], "max_at_step": st["max_at_step"],
            "positive_rows": len(rep["positive_rows"]), "memory_errors": rep["memory_errors"],
            "internal_errors": rep["internal_errors"], "extra_call_failures": rep["extra_call_failures"],
            "sum_pos_blade_observed": rep["sum_pos_blade_observed"]}

emit("A0_control_no_fault", **drive(None))
emit("A1_memoryerror_in_on_step_count_nonzero", **drive("count_nonzero"))

# Part B: same partial state on a synthetic R7 receipt (ledger sum = W, observer sum = W)
vals = T.s202_values()
W = 1.0e-22   # inside the L-A (a) limit
def rec_with(partial):
    def cmut(c):
        T.set_ledger_positive(c, blade=W)
    def omut(o):
        o["memory_errors"] = 1
        if partial:
            st = o["per_phase"]["PINCH"]
            o["positive_rows"] = []
            st.update(max_w_blade_positive=0.0, max_at_phase_step=None, max_at_step=None, k_before_at_max=None,
                      w_b_at_max=None, n_mass_nodes_at_max=None, ulp_ratio_at_max=None)
        else:
            o["extra_call_failures"] = [{"step": 7, "phase": "PINCH", "phase_step": 7, "which": "after", "type": "MemoryError"}]
            o["extra_call_failures_dropped"] = 0
    return T.make_receipt(d, "R7", vals=vals["R7"], core_mut=cmut, rows=[T.row("PINCH", 7, 7, W)], obs_mut=omut)
r = T.classify(d, "R7", rec_with(False)); emit("B0_control_extra_call_memoryerror", expected="TECH_RESOURCE", **short(r))
r = T.classify(d, "R7", rec_with(True)); emit("B1_on_step_memoryerror_partial_state", expected="TECH_RESOURCE (MemoryError anywhere; missing row derived)", **short(r))
inp = {d.spec_by_tag()["R7"]["arm_id"]: [{"attempt": 1, "receipt": rec_with(True), "run_record": T.run_record(d, "R7"), "receipt_sha256": "x"}]}
emit("B2_rerun_permission_after_partial_state", rerun=d.rerun_allowed(inp, d.spec_by_tag()["R7"]["arm_id"]))
