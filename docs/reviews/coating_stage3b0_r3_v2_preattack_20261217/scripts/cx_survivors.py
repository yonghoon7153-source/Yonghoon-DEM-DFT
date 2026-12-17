"""Characterize surviving mutants X03 / X04 / X17 / X18 on the unmutated tool vs an in-process patched copy."""
import sys, copy
from pathlib import Path
from unittest import mock
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import T, d, emit, short
vals = T.s202_values()
spec7 = d.spec_by_tag()["R7"]

# X03: PINCH j_bn record + observed P_bar_W null without an observer record (core value finite)
def mk():
    rec = T.make_receipt(d, "R7", vals=vals["R7"], extra_records=[T.nf_step("j_bn", "PINCH", 3, 3)])
    rec["observer"]["loads_observed"]["P_bar_W"] = None
    return rec
r_real = T.classify(d, "R7", mk())
with mock.patch.object(d, "_load_value_ok", lambda *a, **k: True):
    r_mut = T.classify(d, "R7", mk())
emit("X03_observed_null_without_record_under_pinch_nf", real=short(r_real), mutant=short(r_mut))

# X04: early exit in PINCH; suite gate report with and without the L gate flag
mut = T.early_stop_mut(d, spec7, "DOMAIN_EXIT_PINCH", 500, {"exit_phase": "PINCH", "exit_step": 500, "exit_disks": [2]})
recs = {t: T.make_receipt(d, t, vals=vals[t], core_mut=mut if t == "R7" else None) for t in T.TAGS}
ev_real = d.evaluate_r3(T.suite_input(d, recs))
src = Path(d.__file__).read_text(encoding="utf-8")
emit("X04_early_exit_gate_report", real_verdict=ev_real["verdict"], real_gates=ev_real.get("gates"), real_reasons=ev_real.get("reasons"),
     note="suite a_l is also set from the FAIL reason, so the per-arm gates['L'] flag is redundant here")

# X17: record with an extra key / a return-site record missing phase_step and step keys
extra_key = dict(T.nf_step("w_blade", "PINCH", 3, 3), note="x")
miss = T.nf("P_bar_W"); miss.pop("phase_step"); miss.pop("step")
for lab, rr_ in (("extra_key", extra_key), ("return_site_missing_keys", miss)):
    r = T.classify(d, "R7", T.make_receipt(d, "R7", vals=vals["R7"], extra_records=[rr_]))
    emit("X17_record_key_set", sub=lab, real=short(r))

# X18: nine-arm environment change with two different reason strings
OLD, NEW = T._V2_OLD_ENV, T._V2_NEW_ENV
import tempfile
s = {t: [T._v2_nan_load(d, t, 1, env=OLD), T._v2_att(d, t, 2, env=NEW, reason=("upgrade_a" if t in ("R1", "R2") else "upgrade_b"))] for t in T.TAGS}
with tempfile.TemporaryDirectory() as td:
    root = Path(td); T._v2_write(d, root, s)
    inp = d.load_out(root)
    emit("X18_two_reasons_real", plan=d.env_change_plan(inp), verdict=d.make_summary(root, wall_s=0)["verdict"])
