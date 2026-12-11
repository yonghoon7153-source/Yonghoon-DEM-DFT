"""Offline contract checks for Wave 1G. Run from the pinned checkout with NumPy."""
import ast
import copy
import hashlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path

sys.path.insert(0, str(Path("scripts").resolve()))
import suyoung_3d_wave1f as frozen

frozen_path = Path("scripts/suyoung_3d_wave1f.py")
frozen_source = frozen_path.read_bytes()
assert hashlib.sha256(frozen_source).hexdigest() == "5f69e3a26345e9e5565ef5256740de697a06e5ea7ce3c59a4754aba1105b3a82"
spec_path = Path("docs/reviews/suyoung_3d_wave1g_10c12c_conv_20261211/preregistration_draft.md")
spec = spec_path.read_text(encoding="utf-8")
def evidence_lines(*parts):
    return [i for i, line in enumerate(spec.splitlines(), 1) if all(s in line for s in parts)]

assert evidence_lines("C1R", "G0–G3", "abs_diff == 0.0") == [119]
assert evidence_lines("EVAL_W1G_SEEDS_10C", "3개 등록 비교쌍") == [139]
assert evidence_lines("min(am_pts_load[:, 2])","0.6 * dx") == [124]

tol = {"qs": ("0.01", "0.05", "0.05"), "ref": ("0.01", "0.05", "0.10"),
       "shift": ("0.005", "0.03", "0.05")}
for kind, expected in tol.items():
    assert tuple(frozen.WAVE1F_THRESHOLDS[kind + "_" + k] for k in ("d_phi", "d_f_am", "rel_tau2")) == tuple(map(D, expected))
assert frozen.WAVE1F_GATE_KEYS["phi_primary"] == "phi_deformed_j_load"
assert frozen.WAVE1F_GATE_KEYS["f_am_primary"] == "f_am_top_hold_end"

def pair(a,b,threshold):
    row = lambda x: {"tau2_geom16":{"status":"OK","tau2_geom16":float(x)}}
    technical, scientific, rel = frozen._tau2_pair_rel(row(a), row(b), D(threshold))
    expected = abs(D(a)-D(b))/max(D(a),D(b))
    assert not technical and bool(scientific) == (expected >= D(threshold)) and float(expected)==rel
    return {"ratio":str(expected), "verdict": "SCIENTIFIC_HOLD" if scientific else "GO"}

seeds = [pair("10","9.8","0.10"), pair("10","9","0.10")]
assert sum(D(r["ratio"]) for r in seeds)/2 < D(".10") and seeds[1]["verdict"] == "SCIENTIFIC_HOLD"
stage2_equal = pair("10","9.5","0.05")
assert stage2_equal["verdict"] == "SCIENTIFIC_HOLD"

def pressure(p):
    return dict(target_gpa=0.3,p_top_at_target_gpa=p,p_bot_at_target_gpa=p,
                p_top_hold_last25_gpa=p,p_bot_hold_last25_gpa=p)
bad,values = frozen._pair_pressure_parity(pressure(0.30), pressure(0.33))
assert len(bad)==6 and set(values.values())=={0.1}

good = {"tau2_bulk_fv": 2, "se_percolating": True, "fv_converged": True, "sigma_se_rel_fv": 0.2, "phi_se_voxel":0.4}
origin = dict(good, tau2_bulk_fv=None, se_percolating=False, sigma_se_rel_fv=0.0)
rows = [origin] + [good.copy() for _ in range(15)]
aggregate = frozen.aggregate_tau2_geom16(rows)
assert aggregate["status"] == "SCIENTIFIC_HOLD" and aggregate["n_converged"] == 16
# Replay exactly the frozen C1R decision subtree using post-FV synthetic rows.
func = next(n for n in ast.parse(frozen_source).body if isinstance(n,ast.FunctionDef) and n.name=="run_tau2_geom16_from_npz")
outer = next(n for n in func.body if isinstance(n,ast.If) and isinstance(n.test,ast.Name) and n.test.id=="run_c1r")
decision = next(n for n in outer.body if isinstance(n,ast.If))
env = dict(rows=rows, r_roll=origin.copy(), agg={}, evaluate_c1r_roll=frozen.evaluate_c1r_roll)
exec(compile(ast.Module(body=[decision], type_ignores=[]), "<frozen-c1r-subtree>", "exec"),env)
c1r=env["agg"]["c1r_roll"]["status"]
assert c1r=="SCIENTIFIC_HOLD_NON_PERCOLATING"
try:
    parity=abs(origin["tau2_bulk_fv"] - origin["tau2_bulk_fv"])
except TypeError:
    parity="UNDEFINED_BOTH_NULL"
assert parity=="UNDEFINED_BOTH_NULL"
mixed = copy.deepcopy(rows)
mixed[-1]["fv_converged"]=False
assert frozen.aggregate_tau2_geom16(mixed)["status"]=="TECH_ERROR"

data=Path("docs/data/suyoung_3d_wave1f_20261211")
seedrow=json.loads((data/"return_402802/out/w1f_m3_mu25_v0025_10c_s101.json").read_bytes())
assert frozen.classify_w1f_arm_completion("G0",seedrow)["completion_class"]=="PASS"
recontact=dict(seedrow, status=frozen.STATUS_INCOMPLETE, verdict=frozen.RECONTACT_ONLY_VERDICT.copy(),
               recontact_after_detach=True, recontact_event_count=1,detached=True,detach_stabilization_complete=True,nonfinite_count=0)
recontact_result=frozen.classify_w1f_arm_completion("G0",recontact)
assert recontact_result["completion_class"]=="RECONTACT_ONLY_INCOMPLETE" and recontact_result["unload_side_status"]=="UNLOAD_RECONTACT_HOLD"
assert frozen.classify_w1f_arm_completion("G0", dict(recontact, nonfinite_count=1))["completion_class"]=="TECH_ERROR"

# T[mechanical-state resolution, FV observation resolution].
conditional_examples=[]
for cross in (8,12):
    t_10_10,t_12_10,t_12_12,t_10_12 = 10,8,6,cross
    state_fixed10=t_12_10-t_10_10
    voxel_fixed12=t_12_12-t_12_10
    assert state_fixed10+voxel_fixed12==t_12_12-t_10_10
    conditional_examples.append({"registered_diagonal_and_cross_12_10":[t_10_10,t_12_10,t_12_12],
        "counterfactual_10_12":t_10_12,"state_change_at_voxel10":state_fixed10,
        "voxel_change_at_state12":voxel_fixed12,"voxel_change_at_state10":t_10_12-t_10_10,
        "interaction":(t_12_12-t_12_10)-(t_10_12-t_10_10)})

sealed_offsets=json.loads((data/"tau2_geom16_all8.json").read_bytes())
old_rolls=[r["arm"] for r in sealed_offsets["results"] if "c1r_roll" in r["tau2_geom16"]]
assert old_rolls==["w1f_m3_mu25_v0025_8c_s101"]
# Fit the registered, report-only three-grid power law to its displayed values.
q6,q8,q10=8.4973,6.3294,5.5881
ratio=(q6-q8)/(q8-q10)
lo,hi=0.01,12.0
for iteration in range(60):
    p=(lo+hi)/2
    if (6**-p - 8**-p)/(8**-p - 10**-p)>ratio:
        hi=p
    else:
        lo=p
p=(lo+hi)/2
q12=q10+(q10-q8)*(12**-p-10**-p)/(10**-p-8**-p)
assert round(p,2)==3.15 and round(q12,2)==5.27

print(json.dumps({"g0_roll_in_prior_aggregate":False,"previous_roll_arms":old_rolls,"reported_powerlaw_replay":{"p":p,"q12":q12},"scope":"arithmetic, decision logic and sealed receipt only",
    "frozen_thresholds_phi_f_tau":tol, "main_columns":["phi_deformed_j_load","f_am_top_hold_end"],
    "stage1_seed_outcomes":seeds, "stage1_mean_relative_difference":"0.06", "stage1_and":"SCIENTIFIC_HOLD",
    "stage2_qs_or_shift_tau_exact_boundary":stage2_equal,"pressure_030_to_033":"SCIENTIFIC_HOLD at 10%",
    "origin_nonpercolating":{"offset_aggregate":aggregate,"offset_zero_cpu_gpu_difference":parity,
        "c1r":c1r,"listed_as_c1r_success_in_draft":False,"another_offset_nonconverged":frozen.aggregate_tau2_geom16(mixed)["status"]},
    "recontact_only":recontact_result,
    "conditional_cpu_projection_examples":conditional_examples},indent=2,sort_keys=True))