#!/usr/bin/env python3
"""Cross-check CSVs vs JSONs, flip_per_O (29 vs 36), V3 units, onset without LiS4, and lai2025."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import csv, json, os, re
import numpy as np

REPO = _REPO_ROOT
BASE = _BASE_DIR

result = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_result_2026_12_28.json"))
estimand = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_estimand_2026_12_28.json"))
roster = json.load(open(f"{REPO}/db/properties/cascade_neutral_roster_2026_12_28.json"))
reading = json.load(open(f"{BASE}/out.json"))
own = json.load(open(f"{BASE}/own.json"))
part = json.load(open(f"{BASE}/part.json"))
ranking = json.load(open(f"{REPO}/db/raw/cascade_neutral_recalc_2026_12_28/ranking.json"))
raw_vals = json.load(open(f"{REPO}/db/raw/cascade_neutral_recalc_2026_12_28/values.json"))

with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_oxides.csv") as f:
    oxides_csv = list(csv.DictReader(f))
with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_designs.csv") as f:
    designs_csv = list(csv.DictReader(f))
with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_onset.csv") as f:
    onset_csv = list(csv.DictReader(f))

print("=== 1. flip_per_O and D/E checks: 29 judged vs 7 seen vs 36 all ===")
for side, label in [("half", "Li0.5NiO2"), ("li", "Li metal")]:
    for grp_name, grp in [("29 judged", [g for g in own if not g["seen"]]),
                          ("7 seen", [g for g in own if g["seen"]]),
                          ("36 all", own)]:
        fl = sorted((g[side]["flip_per_O"], g["species"]) for g in grp)
        ex_ok = sum(g[side]["V1_excess"] > 0 for g in grp)
        h5_ok = sum(g[side]["V1_0.5"] > 0 for g in grp)
        h25_ok = sum(g[side]["V1_0.25"] > 0 for g in grp)
        print(f"  {label:9s} | {grp_name:9s}: flip_per_O min={fl[0][0]:.3f} ({fl[0][1]}), med={np.median([x[0] for x in fl]):.3f}, max={fl[-1][0]:.3f} ({fl[-1][1]}) | "
              f"excess={ex_ok}/{len(grp)}, 0.5x={h5_ok}/{len(grp)}, 0.25x={h25_ok}/{len(grp)}")

print("\n=== 2. Check V3 units (meV per NON-Li atom vs per total atom) ===")
# In neutral_recalc.py:251: n -= c.get("Li", 0), so open-system react() returns eV per non-Li atom!
# Check atom fractions for HOST (Li24P4S20Cl4 -> 52 total, 28 non-Li) and LiNiO2 (4 total, 3 non-Li)
def parse(f):
    c = {}
    for a, x in re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", f):
        c[a] = c.get(a, 0) + float(x or 1)
    return c
host_c = parse("Li24P4S20Cl4")
print(f"  HOST Li24P4S20Cl4: total atoms = {sum(host_c.values()):.0f}, non-Li atoms = {sum(v for k,v in host_c.items() if k!='Li'):.0f} (ratio total/non-Li = {sum(host_c.values())/sum(v for k,v in host_c.items() if k!='Li'):.3f})")
print(f"  estimand L46 says: {estimand['2_그것을_재는_양']['열린계_반응_에너지']}")
print(f"  result L130 key:   산소_하나당_meV_per_atom (2.50 – 4.25 V 여덟 점) = {result['1_판정']['V3_전압']['산소_하나당_meV_per_atom (2.50 – 4.25 V 여덟 점)']}")
print(f"  oxides.csv cols:   {[c for c in oxides_csv[0].keys() if '2.50' in c]}")

print("\n=== 3. Exhaustive CSV vs reading.json vs result.json consistency ===")
rp_by = {p["species"]: p for p in reading["pairs"]}
rd_by = {d["species"]: d for d in reading["designs"]}
# Check every numeric cell in oxides.csv
ox_diffs = 0
for row in oxides_csv:
    p = rp_by[row["oxide"]]
    checks = [
        ("cathode_oxygen_share_meV_per_atom", p["half"]["oxygen"]),
        ("cathode_metal_share_meV_per_atom", p["half"]["metal"]),
        ("cathode_oxygen_alone_meV_per_atom", p["half"]["oxygen_alone"]),
        ("cathode_total_vs_host_meV_per_atom", p["half"]["design"]),
        ("cathode_metal_on_P_vs_host_meV_per_atom", p["half"]["site_P"]),
        ("cathode_metal_on_Li_vs_host_meV_per_atom", p["half"]["site_Li"]),
        ("li_metal_oxygen_share_meV_per_atom", p["li"]["oxygen"]),
        ("li_metal_metal_share_meV_per_atom", p["li"]["metal"]),
        ("li_metal_oxygen_alone_meV_per_atom", p["li"]["oxygen_alone"]),
        ("li_metal_total_vs_host_meV_per_atom", p["li"]["design"]),
        ("li_metal_metal_on_P_vs_host_meV_per_atom", p["li"]["site_P"]),
        ("li_metal_metal_on_Li_vs_host_meV_per_atom", p["li"]["site_Li"]),
    ]
    for col, ref in checks:
        if abs(float(row[col]) - ref) > 1e-6:
            ox_diffs += 1
            print(f"  OXIDE DIFF: {row['oxide']} {col}: csv={row[col]} vs json={ref}")
print(f"  oxides.csv diffs vs reading.json: {ox_diffs}")

# Check designs.csv vs reading.json + ranking.json
des_diffs = 0
for row in designs_csv:
    d = rd_by[row["precursor"]]
    k = ranking["rows"][row["precursor"]]
    if abs(float(row["cathode_vs_host_meV_per_atom"]) - d["half"]) > 1e-6:
        des_diffs += 1
    if abs(float(row["li_metal_vs_host_meV_per_atom"]) - d["li"]) > 1e-6:
        des_diffs += 1
    if row["group"] != k["group"]:
        des_diffs += 1
print(f"  designs.csv diffs vs reading/ranking.json: {des_diffs} (rows={len(designs_csv)})")

# Check result.json summary numbers vs reading.json directly
new_p = [p for p in reading["pairs"] if not p["seen"]]
all_p = reading["pairs"]
print("\n  Check result.json V1/V2/V3/V4/V5 summary stats vs reading.json:")
for side, kside in [("half", "양극 쪽"), ("li", "Li 금속 쪽")]:
    v1_arr = [p[side]["oxygen"] for p in new_p]
    v1_per = [p[side]["oxygen_per_O"] for p in new_p]
    v2_arr = [p[side]["site_P"] - p[side]["site_Li"] for p in all_p]
    print(f"    V1 {kside}: calc={[round(min(v1_arr),1), round(float(np.median(v1_arr)),1), round(max(v1_arr),1)]} vs result={result['1_판정']['V1_산소']['산소의_몫_meV_per_atom_최소_가운데_최대'][kside]}")
    print(f"    V1/O {kside}: calc={[round(min(v1_per),1), round(float(np.median(v1_per)),1), round(max(v1_per),1)]} vs result={result['1_판정']['V1_산소']['산소_하나당'][kside]}")
    print(f"    V2 {kside}: calc={[round(min(v2_arr),1), round(float(np.median(v2_arr)),1), round(max(v2_arr),1)]} vs result={result['1_판정']['V2_자리']['자리의_몫_meV_per_atom_최소_가운데_최대'][kside]}")

# Check result.json V1 'Li 금속과 만난 뒤' phase homes!
print("\n=== 4. Check Li metal oxygen_in products in values.json ===")
host_f = "Li24P4S20Cl4"
by_name = {r["name"]: r["formula"] for r in roster["rows"]}
V = raw_vals["values"]
li_ox_in = {}
for p in all_p:
    s = p["species"]
    f = by_name[s]
    prods = V[f]["li"][2]
    # O weight in each product
    w = {}
    for ph, a in prods:
        pc = parse(ph)
        if pc.get("O", 0) > 0:
            w[ph] = a * pc["O"] / sum(pc.values())
    tot = sum(w.values())
    dom = sorted(((ph, round(val/tot, 3)) for ph, val in w.items()), key=lambda t: -t[1])
    li_ox_in[s] = dom
non_li2o = {s: dom for s, dom in li_ox_in.items() if dom[0][0] != "Li2O"}
print(f"  Li metal reaction products: O goes to Li2O in {36 - len(non_li2o)}/36, other in {len(non_li2o)}/36:")
for s, dom in sorted(non_li2o.items()):
    print(f"    {s:7s}: {dom}")

print("\n=== 5. Check onset_csv stats & CrO3 / WO3 / Nb2O5 high-valence sulfide artifacts ===")
for s in ["CrO3", "MoO3", "WO3", "V2O5", "Sb2O5", "Nb2O5", "Ta2O5"]:
    f_mo = by_name[s + "/metal"]
    f_ox = by_name[s]
    print(f"  {s:7s} (q={roster['rows'][[r['name'] for r in roster['rows']].index(s)]['q']:g}):")
    print(f"    metal_only self ({f_mo}): {V[f_mo]['self']}")
    print(f"    oxide      self ({f_ox}): {V[f_ox]['self']}")

print("\n=== 6. Check lai2025_haml_li_metal_lpscl_interface_doping_seFO.md summary ===")
lai = open(f"{REPO}/litdb/papers/lai2025_haml_li_metal_lpscl_interface_doping_seFO.md", encoding="utf-8").read().splitlines()
for i, l in enumerate(lai[:60], 1):
    if l.strip():
        print(f"  L{i:3d}: {l[:170]}")
