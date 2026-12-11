"""Run from the isolated checkout with Python 3.11+. Decimal arithmetic only."""
import itertools
import json
import re
from decimal import Decimal as D, getcontext
from pathlib import Path

getcontext().prec = 60
directory = Path("docs/data/suyoung_3d_wave1f_20261211")
records = directory / "return_402802/out"
def read(name):
    return json.loads(name.read_bytes(), parse_float=D)

def markdown_cells(line):
    return [part.replace("**", "").replace("`", "").strip() for part in line.strip().strip("|").split("|")]

def same_rounded(value, shown):
    token = D(shown)
    return abs(value-token) <= D("0.5").scaleb(token.as_tuple().exponent)

sealed = read(directory / "tau2_geom16_all8.json")
manifest = read(directory / "npz_external_manifest.json")["files"]
arms = [row["arm"] for row in sealed["results"]]
assert len(set(arms)) == len(arms) == 8
assert set(arms) == set(sealed["derived"]) == set(sealed["offset0_vs_gpu_receipt_parity"])
assert set(arms) == {path.stem for path in records.glob("w1f_m3_*.json")}
assert arms == [r["role"] for r in sealed["inputs"]]
report = (directory/"README.md").read_text(encoding="utf-8")
arm_table = {}
for line in report.splitlines():
    if re.match(r"^\| [①②③④⑤⑥⑦⑧] \|", line):
        cells = markdown_cells(line)
        if cells[2] == "AM_3WAY_PASS":
            assert cells[1] not in arm_table
            arm_table[cells[1]] = cells
assert set(arms) == set(arm_table)
coverage = set(itertools.product([D(i)/4 for i in range(4)], repeat=2))
differences = {"results": {}, "derived": {}}
output = []
for item, tag in zip(sealed["results"], sealed["inputs"]):
    name = item["arm"]
    original = item["tau2_geom16"]
    offsets = original["offsets"]
    pairs = [(r["ox_dx"], r["oy_dx"]) for r in offsets]
    assert len(offsets) == 16 and set(pairs) == coverage and pairs[0] == (0, 0)
    assert original["state"] == "load" and original["r_gb"] == 0
    tau = [r["tau2_bulk_fv"] for r in offsets]
    assert all(v.is_finite() and v > 0 for v in tau)
    mean = sum(tau) / len(tau)
    variance = sum((v-mean)**2 for v in tau) / (len(tau)-1)
    geometric = (sum(v.ln() for v in tau) / len(tau)).exp()
    assert all(r["sigma_se_rel_fv"] > 0 and r["phi_se_voxel"] > 0 for r in offsets)
    measures = {
        "tau2_geom16": geometric, "tau2_single": tau[0],
        "cv_pct": 100 * variance.sqrt() / mean,
        "n_percolating": sum(r["se_percolating"] is True for r in offsets),
        "n_converged": sum(r["fv_converged"] is True for r in offsets),
        "tau2_min": min(tau), "tau2_max": max(tau), "n_offsets":len(offsets),
        "mean_phi_over_mean_sigma_rel": sum(r["phi_se_voxel"] for r in offsets)/sum(r["sigma_se_rel_fv"] for r in offsets)
    }
    assert measures["n_percolating"] == measures["n_converged"] == 16
    for group, saved in (("results", original), ("derived", sealed["derived"][name])):
        assert saved["status"] == "OK"
        for field in (measures if group == "results" else set(saved)-{"status"}):
            error = abs(measures[field] - saved[field])
            assert error < D("1e-13"), (name, group, field, error)
            differences[group][field] = max(float(error), differences[group].get(field, 0))
    receipt = read(records / (name + ".json"))
    load = receipt["voxel_load"]
    assert load["tau2_bulk_fv"] == tau[0]
    assert load["phi_se_voxel"] == offsets[0]["phi_se_voxel"]
    assert load["sigma_se_rel_fv"] == offsets[0]["sigma_se_rel_fv"]
    assert load["se_percolating"] is load["fv_converged"] is True
    assert tag["sha256_ok"] is True
    assert tag["sha256"] == tag["sha256_expected"] == tag["sha256_after"] == manifest[name+".npz"]["sha256"] == receipt["state_npz_sha256"]
    assert sealed["offset0_vs_gpu_receipt_parity"][name] == {
        "gpu_receipt_tau2": load["tau2_bulk_fv"], "cpu_offset0_tau2": tau[0], "abs_diff":0}
    single, geom_cv = arm_table[name][8:10]
    pair = re.fullmatch(r"(\d+\.\d+) \((\d+\.\d+)%\)", geom_cv)
    assert pair and same_rounded(tau[0], single) and same_rounded(geometric,pair[1]) and same_rounded(measures["cv_pct"],pair[2])
    output.append(dict(name=name, **{key:float(value) if isinstance(value,D) else value for key,value in measures.items()},
        offset0_minus_raw_receipt=0.0, registered_xy_pairs=16, readme_single_geom_cv_match=True))

rolls = {r["arm"]:r["tau2_geom16"]["c1r_roll"] for r in sealed["results"] if "c1r_roll" in r["tau2_geom16"]}
reference="w1f_m3_mu25_v0025_8c_s101"
assert set(rolls)=={reference}
c=rolls[reference]
assert c==dict(status="EXACT",rel_tau2_diff=0,abs_phi_diff=0,tol=D("1e-6"))
assert sealed["w1es0_p201_check"]==dict(rc=0,status="OK",reasons=[])
readme_recorr = []
for arms_grid, field, observed in [(("6c","8c","10c"),"tau2_geom16","8.4973 → 6.3294 → 5.5881"),
                                  (("6c","8c","10c"),"cv_pct","2.35% → 1.19% → 0.83%")]:
    by_name={row["name"]:row for row in output}
    values=[by_name[f"w1f_m3_mu25_v0025_{grid}_s101"][field] for grid in arms_grid]
    places=4 if field=="tau2_geom16" else 2
    formatted=" → ".join(f"{v:.{places}f}"+("%" if field=="cv_pct" else "") for v in values)
    assert formatted==observed and observed in report
    readme_recorr.append(dict(field=field, values=values, in_readme=True))

print(json.dumps(dict(arithmetic="60-digit Decimal, sample SD (n-1), geometric mean via ln/exp",
    source="tau2_geom16_all8.json and arm JSON receipts", arms=output,
    max_absolute_difference=differences, readme_grid_sequences=readme_recorr, offset0_exact=8,
    unique_registered_offsets=128, percolating=128, converged=128,
    c1r={"status":c["status"],"rel_tau2_diff":float(c["rel_tau2_diff"]),"abs_phi_diff":float(c["abs_phi_diff"]),
         "evidence":"Recorded differences reclassified. Raw rolled operand grids are external."},
    p201_saved_rc=sealed["w1es0_p201_check"]["rc"],
    external_archive_limit="NPZ reconstruction of offsets and roll unverified."), indent=2, sort_keys=True, allow_nan=False))
