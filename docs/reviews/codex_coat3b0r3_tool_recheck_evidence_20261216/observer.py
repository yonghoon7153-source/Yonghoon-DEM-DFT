"""Q1 and Q4. Synthetic observer and receipt checks only. Run from the review root with Python -B."""
import json
import math
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.stdout.reconfigure(encoding='utf-8', newline='\n')

sys.path.insert(0, str(Path.cwd()))
import scripts.test_coating_mpm_stage3b0_r3 as t

d = t._drv()
tag = "R7"
spec = d.spec_by_tag()[tag]
pinch, dwell = spec["phases"][:2]
p, n = pinch[1], dwell[1]
cut = n // 2
nan = float("nan")


def emit(label, **fields):
    print(json.dumps(dict(case=label, **fields), allow_nan=False, sort_keys=True))


def classify(rec):
    return t.classify(d, tag, rec)


def observer(phases):
    obs = d.R3Observer(phases, sigma_y=d.cm.SIGMA_Y)
    obs.e_scale, obs.e_scale_status = 7.0 * d.cm.U_REF, "OK"
    return obs


# A. Place a NaN immediately before and after the DWELL half-window boundary.
# Only synthetic DWELL samples are supplied. Use the actual observer's step IDs.
def dwell_series(bad):
    obs = observer(spec["phases"])
    mass = np.ones(3)
    dt = dwell[2]
    for k in range(1, n + 1):
        obs.real_calls = p + k
        impulse = nan if k == bad else 0.49 * obs.norm * dt
        obs.on_step((impulse, 0.), 0., 0., mass, 0., 0., dt)
    value = obs.report()["loads_observed"]["P_dwell"]
    st = obs.per_phase["DWELL"]
    emit("A_observer", injected_at=bad, steps=st["calls"], positive=st["n_jbn_positive"],
         maximum=st["max_jbn"].hex(), P_dwell=value.hex(), nf=obs.nonfinite_records)
    return obs, value


def dwell_case(bad, edit):
    obs, pd = dwell_series(bad)
    def core_mut(core):
        core["P_dwell"] = pd
        if bad:
            core["ledger_summary"].update(sum_pos_blade=nan, sum_pos_subproj=nan)

    def obs_mut(o):
        if bad:
            o["sum_pos_blade_observed"] = nan

    results = []
    for a in (1, 2):
        rec = t.make_receipt(d, tag, extra_records=obs.nonfinite_records, core_mut=core_mut,
                             obs_mut=obs_mut, rows=[] if bad else None, attempt=a)
        if edit:
            rec["observer"]["loads_observed"]["P_dwell"] = math.nextafter(pd, math.inf)
        results.append(classify(rec))
    expected = "TECH_TOOL" if edit else ("TECH_ARM" if bad else "OK")
    emit("A_classify", injected_at=bad, edit_1ulp=edit, expected=expected,
         actual=results[0]["class"], unmasked_equal=d.crosscheck(rec)["P_dwell_bit_equal"],
         reasons=results[0]["tech_reasons"], action=d.resolve_arm(results[:1])["next_action"],
         repeat_if_allowed=d.resolve_arm(results)["class"] if results[0]["class"] == "TECH_ARM" else None)


emit("A_R7", pinch=p, dwell=n, first_in_mean=cut + 1)
for k in (0, 1, cut, cut + 1):
    dwell_case(k, False)
    if k <= cut:
        dwell_case(k, True)


# B. One wrapped projection at final DWELL. Feed a recording error only, not a core error.
def frame_case(fault, expected):
    class Frame:
        f_lineno = d.CORE_BLADE_LINE

        @property
        def f_locals(self):
            if fault is not None:
                raise fault()
            return {"kp_cur": 0.45, "el_cur": 0.55}

    obs = observer(spec["phases"])
    obs.real_calls = p + n - 1
    obs._core_frame = lambda: Frame()
    raw = (0., 0.)
    out = obs.wrap(lambda *args: raw)(np.zeros((1, 2)), np.ones(1), np.zeros((1, 2)), 0., 0., 0., dwell[2], 600)
    rep = obs.report()
    keys = ("ke_status", "ke_over_e_tot_dwell_last_step_start", "internal_errors", "memory_errors")
    observed = {k: rep[k] for k in keys}
    rec = t.make_receipt(d, tag, obs_mut=lambda o: o.update(observed))
    result = classify(rec)
    if fault:
        counter = "memory_errors" if fault is MemoryError else "internal_errors"
        rec["observer"][counter] = 1
    emit("B_frame", result_unchanged=out is raw, replayed_fields=observed, expected=expected, actual=result["class"],
         if_counted=classify(rec)["class"])


frame_case(None, "OK")
frame_case(MemoryError, "TECH_RESOURCE")
frame_case(ArithmeticError, "TECH_TOOL")


# C. Use the test receipt's one positive PINCH row. Drop a grid_ke observation only.
def extra_case(which):
    base = t.make_receipt(d, tag)
    row, = base["observer"]["positive_rows"]
    obs = observer(spec["phases"])
    obs.real_calls = row["step"] - 1
    raw = (row["j_bn"], row["j_bt"])
    reads = [row["k_before"], row["k_after"]]
    if which is not None:
        reads[which] = MemoryError()
    with patch.object(d.cm, "grid_ke", side_effect=reads):
        out = obs.wrap(lambda *args: raw)(np.zeros((1, 2)), np.ones(row["n_mass_nodes"]), np.zeros((1, 2)),
                                         0., pinch[3], pinch[4], pinch[2], 600)
    rec = t.make_receipt(d, tag, rows=obs.pos_rows)
    rec["observer"].update(memory_errors=obs.memory_errors, internal_errors=obs.internal_errors,
                           sum_pos_blade_observed=obs.sum_pos_blade)
    result = classify(rec)
    emit("C_extra", memory_error_at=which, result_unchanged=out is raw, extra_calls=obs.extra_calls,
         memory_errors=obs.memory_errors, core_sum=rec["core_result_raw"]["ledger_summary"]["sum_pos_blade"],
         observed_sum=obs.sum_pos_blade, expected="OK" if which is None else "TECH_RESOURCE",
         actual=result["class"], reasons=result["tech_reasons"], action=d.resolve_arm([result])["next_action"])


for side in (None, 0, 1):
    extra_case(side)
