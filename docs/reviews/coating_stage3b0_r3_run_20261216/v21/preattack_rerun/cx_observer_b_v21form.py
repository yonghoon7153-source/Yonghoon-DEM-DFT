"""v2.1 re-run note for pre-attack PA-P2-01 (cx_observer.py B1 / B2).

The pre-attack B1 receipt is hand-built in the v2 observer form: memory_errors 1 with NO extra_call_failures entry
(v2's wrap only counted the on_step MemoryError).  The v2.1 observer writes the entry
{"which": "on_step", step, phase, phase_step, type} (pre-attack A1 re-run shows it).  This script builds the same
partial state as B1 with that entry (the v2.1 form) and classifies it; B1 / B2 themselves are re-run unchanged by
the pre-attack script.  Synthetic R7 receipt only (no MPM core, no seed 404).  Run with cwd = the worktree root.
"""
import os, sys
from pathlib import Path
_here = Path(__file__).resolve()
os.environ.setdefault("WT", str(_here.parents[5]))
sys.path.insert(0, str(_here.parents[3] / "coating_stage3b0_r3_v2_preattack_20261217" / "scripts"))
from common import T, d, emit, short  # noqa: E402

vals = T.s202_values()
W = 1.0e-22   # inside the L-A (a) limit (same as pre-attack B1)


def rec_v21_form(entry=True):
    def cmut(c):
        T.set_ledger_positive(c, blade=W)

    def omut(o):
        o["memory_errors"] = 1
        st = o["per_phase"]["PINCH"]
        o["positive_rows"] = []
        st.update(max_w_blade_positive=0.0, max_at_phase_step=None, max_at_step=None, k_before_at_max=None,
                  w_b_at_max=None, n_mass_nodes_at_max=None, ulp_ratio_at_max=None)
        if entry:
            o["extra_call_failures"] = [{"step": 7, "phase": "PINCH", "phase_step": 7, "which": "on_step", "type": "MemoryError"}]
            o["extra_call_failures_dropped"] = 0
    return T.make_receipt(d, "R7", vals=vals["R7"], core_mut=cmut, rows=[T.row("PINCH", 7, 7, W)], obs_mut=omut)


r = T.classify(d, "R7", rec_v21_form(True))
emit("B1v21_on_step_memoryerror_partial_state_with_entry", expected="TECH_RESOURCE", **short(r))
aid = d.spec_by_tag()["R7"]["arm_id"]
inp = {aid: [{"attempt": 1, "receipt": rec_v21_form(True), "run_record": T.run_record(d, "R7"), "receipt_sha256": "x"}]}
emit("B2v21_rerun_permission_after_partial_state_with_entry", rerun=d.rerun_allowed(inp, aid))
