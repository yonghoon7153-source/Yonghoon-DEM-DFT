"""Codex observer.py part C (T103 second half) adapted to v2: also replay extra_call_failures (the v2 observer field)."""
import numpy as np
from unittest.mock import patch
from common import T, d, emit, short
tag = "R7"
spec = d.spec_by_tag()[tag]
pinch = spec["phases"][0]
for which in (None, 0, 1):
    base = T.make_receipt(d, tag)
    row, = base["observer"]["positive_rows"]
    obs = d.R3Observer(spec["phases"], d.cm.SIGMA_Y)
    obs.real_calls = row["step"] - 1
    raw = (row["j_bn"], row["j_bt"])
    reads = [row["k_before"], row["k_after"]]
    if which is not None:
        reads[which] = MemoryError()
    with patch.object(d.cm, "grid_ke", side_effect=reads):
        obs.wrap(lambda *a: raw)(np.zeros((1, 2)), np.ones(row["n_mass_nodes"]), np.zeros((1, 2)), 0., pinch[3], pinch[4], pinch[2], 600)
    rep = obs.report()
    rec = T.make_receipt(d, tag, rows=obs.pos_rows)
    rec["observer"].update(memory_errors=obs.memory_errors, internal_errors=obs.internal_errors,
                           sum_pos_blade_observed=obs.sum_pos_blade,
                           extra_call_failures=rep["extra_call_failures"],
                           extra_call_failures_dropped=rep["extra_call_failures_dropped"])
    r = T.classify(d, tag, rec)
    emit("C_extra_v2replay", memory_error_at=which, xf=rep["extra_call_failures"],
         expected="OK" if which is None else "TECH_RESOURCE", **short(r))
