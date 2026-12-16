"""Independent positive PINCH rows cannot depend on a later DWELL sample."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.stdout.reconfigure(encoding="utf-8", newline="\n")
sys.path.insert(0, str(Path.cwd()))
import scripts.test_coating_mpm_stage3b0_r3 as t

d = t._drv()
tag = "R7"
spec = d.spec_by_tag()[tag]
pinch, dwell = spec["phases"][:2]
obs = d.R3Observer(spec["phases"], sigma_y=d.cm.SIGMA_Y)
obs.e_scale, obs.e_scale_status = 7.0 * d.cm.U_REF, "OK"
obs.real_calls = pinch[1] + 1
obs.on_step((0., 0.), 0., math.nan, np.ones(3), dwell[3], dwell[4], dwell[2])
rows = t.make_receipt(d, tag)["observer"]["positive_rows"]


def cm(c):
    c["ledger_summary"].update(sum_pos_blade=math.nan, sum_pos_subproj=math.nan)


def om(o):
    o["sum_pos_blade_observed"] = math.nan


print(json.dumps({"step_records": obs.nonfinite_records, "untouched_positive_rows": rows}, sort_keys=True))
for bad in (False, True):
    for edit in ("none", "sum_w_blade_positive", "n_w_blade_positive", "calls_by_phase"):
        kwargs = dict(core_mut=cm, obs_mut=om, extra_records=obs.nonfinite_records) if bad else {}
        rec = t.make_receipt(d, tag, rows=rows, **kwargs)
        o = rec["observer"]
        st = o["per_phase"]["PINCH"]
        if edit == "sum_w_blade_positive":
            st[edit] = math.nextafter(st[edit], math.inf)
        if edit == "n_w_blade_positive":
            st[edit] += 1
        if edit == "calls_by_phase":
            o[edit]["PINCH"] += 1
        pos = [r for r in o["positive_rows"] if r["phase"] == "PINCH"]
        cnt = len(pos) == st["n_w_blade_positive"]
        total = sum(r["w_blade"] for r in pos).hex() == st["sum_w_blade_positive"].hex()
        x = t.classify(d, tag, rec)
        expected = ("TECH_ARM" if bad else "OK") if edit == "none" else "TECH_TOOL"
        print(json.dumps(dict(nan_in_dwell=bad, pinch_edit=edit, expected=expected, actual=x["class"],
                              count_equal=cnt, sum_equal=total, reasons=x["tech_reasons"]), sort_keys=True))
