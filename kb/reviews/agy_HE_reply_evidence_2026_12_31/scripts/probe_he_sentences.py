#!/usr/bin/env python3
"""Comprehensive audit of Letter HE Sentences A-E, Q5, Q6, and CSV/JSON/baseline consistency."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import csv
import json
import os
import re
from collections import Counter, defaultdict
import numpy as np

REPO = _REPO_ROOT
BASE = _BASE_DIR

estimand = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_estimand_2026_12_28.json"))
result = json.load(open(f"{REPO}/db/properties/cascade_neutral_recalc_result_2026_12_28.json"))
roster = json.load(open(f"{REPO}/db/properties/cascade_neutral_roster_2026_12_28.json"))
reading = json.load(open(f"{BASE}/out.json"))
own = json.load(open(f"{BASE}/own.json"))
part = json.load(open(f"{BASE}/part.json"))

with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_oxides.csv") as f:
    oxides_csv = list(csv.DictReader(f))
with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_designs.csv") as f:
    designs_csv = list(csv.DictReader(f))
with open(f"{REPO}/db/properties/cascade_neutral_recalc_2026_12_28_onset.csv") as f:
    onset_csv = list(csv.DictReader(f))

# Load raw values if present
raw_vals_path = f"{REPO}/db/raw/cascade_neutral_recalc_2026_12_28/values.json"
raw_vals = json.load(open(raw_vals_path)) if os.path.exists(raw_vals_path) else None
print(f"raw values.json exists: {os.path.exists(raw_vals_path)}")

def parse(f):
    c = {}
    for a, x in re.findall(r"([A-Z][a-z]?)(\d*\.?\d*)", f):
        c[a] = c.get(a, 0) + float(x or 1)
    return c

# Index helpers
roster_designs = {r["species"]: r for r in roster["rows"] if r["kind"] == "design"}
reading_pairs = {p["species"]: p for p in reading["pairs"]}
own_by = {g["species"]: g for g in own}
part_by = {(g["species"], g["site"]): g for g in part}
ox_csv_by = {r["oxide"]: r for r in oxides_csv}

print("\n" + "="*80)
print("0. BASIC COUNTS & CONSISTENCY CHECKS")
print("="*80)
ox_species = sorted(reading_pairs.keys())
metals = [reading_pairs[s]["metal"] for s in ox_species]
metal_counts = Counter(metals)
dup_metals = {m: c for m, c in metal_counts.items() if c > 1}
seen_list = sorted([s for s in ox_species if reading_pairs[s]["seen"]])
unseen_list = sorted([s for s in ox_species if not reading_pairs[s]["seen"]])
print(f"Total oxides: {len(ox_species)}, unique metals: {len(set(metals))}, duplicated metals: {dup_metals}")
print(f"Seen (excluded from V1/V3/V4/V5, n={len(seen_list)}): {seen_list}")
print(f"Judged (unseen, n={len(unseen_list)}): {unseen_list}")

# Cross-check oxides.csv vs reading.json vs own.json
mismatches = []
for s in ox_species:
    rp = reading_pairs[s]
    rc = ox_csv_by[s]
    og = own_by[s]
    for side_r, side_c in (("half", "cathode"), ("li", "li_metal")):
        v_r = rp[side_r]["oxygen"]
        v_c = float(rc[f"{side_c}_oxygen_share_meV_per_atom"])
        v_o = round(og[side_r]["V1"] * 1000, 2)
        if abs(v_r - v_c) > 1e-6 or abs(v_r - v_o) > 0.02:
            mismatches.append((s, side_r, v_r, v_c, v_o))
print(f"Cross-check reading vs oxides.csv vs own.json mismatches (>0.02 meV): {len(mismatches)} {mismatches[:5]}")

# Check raw host values
host_half_meV = -own[0]["half"]["host"] * 1000
host_li_meV = -own[0]["li"]["host"] * 1000
print(f"Undoped host reaction energy: Li0.5NiO2 = -{host_half_meV:.3f} meV/atom, Li metal = -{host_li_meV:.3f} meV/atom")

print("\n" + "="*80)
print("1. SENTENCE A AUDIT (29 vs 36, %, k/n scaling, shaking, stoichiometry)")
print("="*80)
for label, group in [("JUDGED 29", unseen_list), ("SEEN 7", seen_list), ("ALL 36", ox_species)]:
    for side, hval, sname in [("half", host_half_meV, "Li0.5NiO2"), ("li", host_li_meV, "Li metal")]:
        vals = [reading_pairs[s][side]["oxygen"] for s in group]
        pcts = [100.0 * v / hval for v in vals]
        per_o = [reading_pairs[s][side]["oxygen_per_O"] for s in group]
        h1 = [reading_pairs[s][side]["oxygen_hold"] for s in group]
        h2 = [reading_pairs[s][side]["oxygen_hold_2x"] for s in group]
        print(f"  [{label:9s} | {sname:9s}] O_share meV: min={min(vals):.2f} ({[s for s in group if reading_pairs[s][side]['oxygen']==min(vals)][0]}), "
              f"med={np.median(vals):.2f}, max={max(vals):.2f} ({[s for s in group if reading_pairs[s][side]['oxygen']==max(vals)][0]})")
        print(f"      % of host: min={min(pcts):.2f}%, med={np.median(pcts):.2f}%, max={max(pcts):.2f}%  | rounded: {min(pcts):.0f}/{np.median(pcts):.0f}/{max(pcts):.0f}%")
        print(f"      per O (meV/atom/O): min={min(per_o):.2f}, med={np.median(per_o):.2f}, max={max(per_o):.2f} | hold1x min={min(h1):.3f}, hold2x min={min(h2):.3f}")

# Check k, n, q distribution and linear scaling with k
print("\n  --- k (oxygen count out of 20 S) & n (metal count) scaling ---")
by_k = defaultdict(list)
for s in ox_species:
    rd = roster_designs[s]
    rp = reading_pairs[s]
    by_k[rd["k"]].append((s, rd["site"], rd["n"], rd["q"], rp["seen"], rp["half"]["oxygen"], rp["li"]["oxygen"], sum(parse(rd["formula"]).values())))
for k in sorted(by_k):
    items = by_k[k]
    h_vals = [x[5] for x in items]
    l_vals = [x[6] for x in items]
    print(f"  k={k} ({k}/20 = {100*k/20:.0f}% of S): count={len(items)} (seen={sum(x[4] for x in items)}, judged={sum(not x[4] for x in items)})")
    print(f"     cathode O_share: {min(h_vals):.2f}..{max(h_vals):.2f} (med {np.median(h_vals):.2f}), pct host: {100*min(h_vals)/host_half_meV:.2f}..{100*max(h_vals)/host_half_meV:.2f}%")
    print(f"     Li_met  O_share: {min(l_vals):.2f}..{max(l_vals):.2f} (med {np.median(l_vals):.2f}), pct host: {100*min(l_vals)/host_li_meV:.2f}..{100*max(l_vals)/host_li_meV:.2f}%")
    print(f"     species: {[(x[0], x[1], f'n={x[2]},q={x[3]:g},N={int(x[7])}') for x in items]}")

ks_all = np.array([roster_designs[s]["k"] for s in ox_species], dtype=float)
h_all = np.array([reading_pairs[s]["half"]["oxygen"] for s in ox_species])
l_all = np.array([reading_pairs[s]["li"]["oxygen"] for s in ox_species])
r2_h = np.corrcoef(ks_all, h_all)[0, 1] ** 2
r2_l = np.corrcoef(ks_all, l_all)[0, 1] ** 2
print(f"  Linear correlation with k (all 36): cathode R^2 = {r2_h:.4f}, Li metal R^2 = {r2_l:.4f}")
ks_29 = np.array([roster_designs[s]["k"] for s in unseen_list], dtype=float)
h_29 = np.array([reading_pairs[s]["half"]["oxygen"] for s in unseen_list])
l_29 = np.array([reading_pairs[s]["li"]["oxygen"] for s in unseen_list])
print(f"  Linear correlation with k (29 judged): cathode R^2 = {np.corrcoef(ks_29, h_29)[0,1]**2:.4f}, Li metal R^2 = {np.corrcoef(ks_29, l_29)[0,1]**2:.4f}")

# Check oxygen_in breakdown for 29 vs 36
ox_in_36 = Counter([list(reading_pairs[s]["oxygen_in"].keys())[0] for s in ox_species])
ox_in_29 = Counter([list(reading_pairs[s]["oxygen_in"].keys())[0] for s in unseen_list])
print(f"  oxygen_in (all 36): {dict(ox_in_36)}")
print(f"  oxygen_in (29 judged): {dict(ox_in_29)}")

print("\n" + "="*80)
print("2. SENTENCE B AUDIT (P-site vs Li-site stoichiometry artifact)")
print("="*80)
for side, sname in [("half", "Li0.5NiO2"), ("li", "Li metal")]:
    ratios = []
    for s in ox_species:
        og = own_by[s][side]
        r = og["no_metal_P"] / og["V2"]
        ratios.append((r, s, og["no_metal_P"]*1000, og["V2"]*1000, (og["V2"] - og["no_metal_P"])*1000, roster_designs[s]["n"], roster_designs[s]["q"], roster_designs[s]["site"]))
    ratios.sort()
    rs = [x[0] for x in ratios]
    print(f"\n  [{sname}] no_metal_P / V2: min={min(rs):.4f}, med={np.median(rs):.4f}, max={max(rs):.4f}")
    print(f"    Smallest ratios (where metal contributes MOST to site diff):")
    for x in ratios[:8]:
        print(f"      {x[1]:7s} (n={x[5]},q={x[6]:g},tbl={x[7]:2s}): bare={x[2]:6.2f}, V2={x[3]:6.2f}, metal_diff={x[4]:+6.2f} meV, bare/V2={x[0]:.3f} (metal frac={1-x[0]:+.3f})")
    print(f"    Largest ratios (where metal OPPOSES the bare shift):")
    for x in ratios[-5:]:
        print(f"      {x[1]:7s} (n={x[5]},q={x[6]:g},tbl={x[7]:2s}): bare={x[2]:6.2f}, V2={x[3]:6.2f}, metal_diff={x[4]:+6.2f} meV, bare/V2={x[0]:.3f} (metal frac={1-x[0]:+.3f})")

# Check atom counts of P-site vs Li-site cells
print("\n  --- Cell atom counts for n=1 vs n=2 ---")
for s in ["BaO", "GeO2", "Al2O3", "Nb2O5", "CrO3", "Cr2O3"]:
    rd = roster_designs[s]
    rp = reading_pairs[s]
    # Find formulas from roster
    by_name = {r["name"]: r["formula"] for r in roster["rows"]}
    o = "Li" if rd["site"] == "P" else "P"
    f_ox = by_name[s]
    f_mo = by_name[s + "/metal"]
    f_sw = by_name[f"{s}/{o}-site/metal"]
    print(f"    {s:7s} (n={rd['n']}, q={rd['q']:g}, k={rd['k']}, tbl={rd['site']:2s}): ox={f_ox} (N={int(sum(parse(f_ox).values()))}), "
          f"metal_only={f_mo} (N={int(sum(parse(f_mo).values()))}), swap_metal={f_sw} (N={int(sum(parse(f_sw).values()))})")

print("\n" + "="*80)
print("3. SENTENCE C AUDIT (2.50-4.25 V open-Li + r2SCAN)")
print("="*80)
volts = ["2.50", "2.75", "3.00", "3.25", "3.50", "3.75", "4.00", "4.25"]
for label, group in [("JUDGED 29", unseen_list), ("SEEN 7", seen_list), ("ALL 36", ox_species)]:
    all_v = []
    all_v_per_o = []
    min_hold = 1.0
    none_cnt = 0
    neg_cnt = 0
    for s in group:
        k = reading_pairs[s]["k"]
        for v in volts:
            val = reading_pairs[s]["volt"][v]
            if val is None:
                none_cnt += 1
            else:
                all_v.append((val[0], s, v))
                all_v_per_o.append((val[0] / k, s, v))
                min_hold = min(min_hold, val[1])
                if val[0] <= 0:
                    neg_cnt += 1
    vs = [x[0] for x in all_v]
    vpo = [x[0] for x in all_v_per_o]
    min_item = min(all_v_per_o)
    max_item = max(all_v_per_o)
    print(f"  [{label:9s}] points={len(all_v)}, None={none_cnt}, <=0={neg_cnt}, min_hold={min_hold:.3f}")
    print(f"      raw meV/non-Li-atom: min={min(vs):.2f}, med={np.median(vs):.2f}, max={max(vs):.2f}")
    print(f"      per-O meV/non-Li-atom/O: min={min_item[0]:.2f} ({min_item[1]}@{min_item[2]}V), med={np.median(vpo):.2f}, max={max_item[0]:.2f} ({max_item[1]}@{max_item[2]}V)")

# Check LiCoO2 open voltage if raw values exist
if raw_vals:
    print("\n  --- Check LiCoO2 open voltage (co@2.50..4.25) in raw values.json ---")
    Vraw = raw_vals["values"]
    by_name = {r["name"]: r["formula"] for r in roster["rows"]}
    co_ok = 0
    co_none = 0
    co_vals = []
    for s in ox_species:
        f_ox = by_name[s]
        f_mo = by_name[s + "/metal"]
        all_pos = True
        for v in volts:
            k_lane = f"co@{v}"
            e_ox, x_ox, _ = Vraw[f_ox][k_lane]
            e_mo, x_mo, _ = Vraw[f_mo][k_lane]
            if x_ox <= 1e-6 or x_ox >= 1 - 1e-6 or x_mo <= 1e-6 or x_mo >= 1 - 1e-6:
                co_none += 1
            else:
                d = (e_ox - e_mo) * 1000
                co_vals.append((d, s, v))
                if d <= 0:
                    all_pos = False
        if all_pos:
            co_ok += 1
    print(f"  LiCoO2 open-Li (all 36): all-positive oxides={co_ok}/36, skipped endpoint pts={co_none}, min={min(co_vals)}, max={max(co_vals)}")
    # Check r2scan_missing in raw values.json!
    r2m = raw_vals.get("r2scan_missing", {})
    print("\n  --- r2SCAN missing phases for the 36 oxides ---")
    for s in ox_species:
        f_ox = by_name[s]
        f_mo = by_name[s + "/metal"]
        m_ox = r2m.get(f_ox, [])
        m_mo = r2m.get(f_mo, [])
        if m_ox or m_mo:
            print(f"    {s:7s} (seen={reading_pairs[s]['seen']}): oxide missing={m_ox}, metal_only missing={m_mo}")

# Check r2SCAN counts for 29 vs 7 vs 36
print("\n  --- r2SCAN counts (29 judged vs 7 seen vs 36 all) ---")
for label, group in [("JUDGED 29", unseen_list), ("SEEN 7", seen_list), ("ALL 36", ox_species)]:
    have = [s for s in group if reading_pairs[s]["half"]["oxygen_r2scan"] is not None and reading_pairs[s]["li"]["oxygen_r2scan"] is not None]
    pos = [s for s in have if reading_pairs[s]["half"]["oxygen_r2scan"] > 0 and reading_pairs[s]["li"]["oxygen_r2scan"] > 0]
    miss = [s for s in group if s not in have]
    rh = [reading_pairs[s]["half"]["oxygen_r2scan"] / reading_pairs[s]["half"]["oxygen"] for s in have]
    rl = [reading_pairs[s]["li"]["oxygen_r2scan"] / reading_pairs[s]["li"]["oxygen"] for s in have]
    print(f"  [{label:9s}] have={len(have)}/{len(group)}, positive_both={len(pos)}/{len(have)}, missing={miss}")
    print(f"      r2SCAN/GGA ratio: cathode {min(rh):.2f}/{np.median(rh):.2f}/{max(rh):.2f}, Li {min(rl):.2f}/{np.median(rl):.2f}/{max(rl):.2f}")

print("\n" + "="*80)
print("4. SENTENCE D / Q5 AUDIT (WHOLE OXIDE '15 of 36' & STOICHIOMETRY ARTIFACT!)")
print("="*80)
print(f"{'Oxide':7s} {'Site':4s} {'q':>2s} {'n':>2s} {'k':>2s} | {'C_tot':>6s} {'C_O':>6s} {'C_bare':>7s} {'C_Mown':>7s} | {'L_tot':>7s} {'L_O':>6s} {'L_bare':>7s} {'L_Mown':>7s} {'L_O+Mown':>8s} | {'L_onLi':>7s} {'In15?':>5s}")
print("-"*125)
in_15 = []
p_site_in_15_where_Mown_beats_O = []
li_site_in_15 = []
p_site_in_15 = []
stoich_controlled_both_pos = []

for s in sorted(ox_species, key=lambda x: (roster_designs[x]["site"], x)):
    rd = roster_designs[s]
    site = rd["site"]
    p_tbl = part_by[(s, site)]
    p_li = part_by[(s, "Li")]
    rp = reading_pairs[s]
    # On table site:
    c_tot = p_tbl["half"]["oxide"]
    c_bare = p_tbl["half"]["without_the_metal"]
    c_mown = p_tbl["half"]["metal_only"] - c_bare
    c_o = rp["half"]["oxygen"]
    l_tot = p_tbl["li"]["oxide"]
    l_bare = p_tbl["li"]["without_the_metal"]
    l_mown = p_tbl["li"]["metal_only"] - l_bare
    l_o = rp["li"]["oxygen"]
    l_o_plus_mown = l_o + l_mown
    c_o_plus_mown = c_o + c_mown
    l_on_li = p_li["li"]["oxide"]
    is15 = (c_tot > 0 and l_tot > 0)
    if is15:
        in_15.append((s, site))
        if site == "Li":
            li_site_in_15.append(s)
        else:
            p_site_in_15.append(s)
            if l_o_plus_mown < 0:
                p_site_in_15_where_Mown_beats_O.append((s, l_o, l_mown, l_o_plus_mown, l_bare, l_tot))
    if c_o_plus_mown > 0 and l_o_plus_mown > 0:
        stoich_controlled_both_pos.append((s, site, c_o_plus_mown, l_o_plus_mown))
    print(f"{s:7s} {site:4s} {int(rd['q']):2d} {rd['n']:2d} {rd['k']:2d} | {c_tot:+6.1f} {c_o:+6.1f} {c_bare:+7.1f} {c_mown:+7.1f} | "
          f"{l_tot:+7.1f} {l_o:+6.1f} {l_bare:+7.1f} {l_mown:+7.1f} {l_o_plus_mown:+8.1f} | {l_on_li:+7.1f} {'YES' if is15 else 'no':>5s}")

print(f"\nSummary of '15 of 36' (total_vs_host > 0 on BOTH sides using table site):")
print(f"  Total in 15: {len(in_15)}")
print(f"  Li-site in 15 ({len(li_site_in_15)}): {li_site_in_15}")
print(f"  P-site  in 15 ({len(p_site_in_15)}): {p_site_in_15}")
print(f"  Of the 10 P-site oxides in 15, how many have Li_tot > 0 if counted on Li-site? "
      f"{sum(part_by[(s, 'Li')]['li']['oxide'] > 0 for s in p_site_in_15)}/10")
print(f"  Of the 10 P-site oxides in 15, where metal's OWN part ALREADY outweighs oxygen on Li metal (L_O + L_Mown < 0): {len(p_site_in_15_where_Mown_beats_O)}/10:")
for x in p_site_in_15_where_Mown_beats_O:
    print(f"    {x[0]:7s}: O_share={x[1]:+6.1f}, M_own={x[2]:+7.1f}, O+M_own={x[3]:+7.1f} (NEGATIVE!), bare_P2S5->Li2S={x[4]:+7.1f}, reported_total={x[5]:+7.1f}")
print(f"  Stoichiometry-controlled (O_share + M_own > 0 on BOTH sides at table site): {len(stoich_controlled_both_pos)}/36:")
for x in stoich_controlled_both_pos:
    print(f"    {x[0]:7s} ({x[1]:2s}): C_O+Mown={x[2]:+6.1f}, L_O+Mown={x[3]:+6.1f}")

# Check ALL 36 if ALL counted on Li-site vs ALL counted on P-site
li_all_both = [s for s in ox_species if part_by[(s, "Li")]["half"]["oxide"] > 0 and part_by[(s, "Li")]["li"]["oxide"] > 0]
p_all_both = [s for s in ox_species if part_by[(s, "P")]["half"]["oxide"] > 0 and part_by[(s, "P")]["li"]["oxide"] > 0]
print(f"\n  If ALL 36 counted on Li-site: {len(li_all_both)}/36 lower on both sides: {li_all_both}")
print(f"  If ALL 36 counted on P-site:  {len(p_all_both)}/36 lower on both sides!")
# Also check stoichiometry-controlled on Li-site for all 36:
sc_li = []
for s in ox_species:
    p_li = part_by[(s, "Li")]
    # Wait: need O_share on Li-site for P-site oxides too! Let's check using own or raw_vals
    c_mown = p_li["half"]["metal_only"] - p_li["half"]["without_the_metal"]
    l_mown = p_li["li"]["metal_only"] - p_li["li"]["without_the_metal"]
    c_o_li = p_li["half"]["oxide"] - p_li["half"]["metal_only"]
    l_o_li = p_li["li"]["oxide"] - p_li["li"]["metal_only"]
    if c_o_li + c_mown > 0 and l_o_li + l_mown > 0:
        sc_li.append((s, c_o_li + c_mown, l_o_li + l_mown, p_li["li"]["without_the_metal"]))
print(f"  Stoichiometry-controlled (O + M_own > 0 on BOTH) when ALL counted on Li-site: {len(sc_li)}/36:")
for x in sc_li:
    print(f"    {x[0]:7s}: C_O+Mown={x[1]:+6.1f}, L_O+Mown={x[2]:+6.1f}, L_bare(-qn/2 Li2S)={x[3]:+6.1f}")

print("\n" + "="*80)
print("5. SENTENCE E / Q6 AUDIT (OXIDATION ONSET 32/36, 2.14 V)")
print("="*80)
onset_by = {r["composition"]: r for r in onset_csv}
host_v = float(onset_by["HOST"]["oxidation_onset_V_vs_Li"])
host_v_noli = float(onset_by["HOST"]["oxidation_onset_without_LiS4_V_vs_Li"])
print(f"HOST: with LiS4 = {host_v:.4f} V ({onset_by['HOST']['phases_just_below']} -> {onset_by['HOST']['phases_just_above']}), without LiS4 = {host_v_noli:.4f} V")

print("\n  --- 4 shifted oxygen pairs (default site) ---")
o_shifts = []
for s in ox_species:
    v_ox = float(onset_by[s]["oxidation_onset_V_vs_Li"])
    v_mo = float(onset_by[s + "/metal"]["oxidation_onset_V_vs_Li"])
    v_ox_nl = float(onset_by[s]["oxidation_onset_without_LiS4_V_vs_Li"])
    v_mo_nl = float(onset_by[s + "/metal"]["oxidation_onset_without_LiS4_V_vs_Li"])
    dv = v_ox - v_mo
    dv_nl = v_ox_nl - v_mo_nl
    if abs(dv) > 0.002 or abs(dv_nl) > 0.002:
        o_shifts.append(s)
        print(f"  {s:7s} (site={roster_designs[s]['site']}, seen={reading_pairs[s]['seen']}): "
              f"with_LiS4: {v_mo:.4f} -> {v_ox:.4f} (dV={dv:+.4f} V) | no_LiS4: {v_mo_nl:.4f} -> {v_ox_nl:.4f} (dV={dv_nl:+.4f} V)")
        print(f"      metal_only: {onset_by[s+'/metal']['phases_just_below']}  ==>  {onset_by[s+'/metal']['phases_just_above']}")
        print(f"      oxide:      {onset_by[s]['phases_just_below']}  ==>  {onset_by[s]['phases_just_above']}")

print(f"\n  --- Count of unchanged (|dV|<=0.002) among 29 judged vs 7 seen vs 36 all ---")
for label, group in [("JUDGED 29", unseen_list), ("SEEN 7", seen_list), ("ALL 36", ox_species)]:
    same_l = sum(abs(float(onset_by[s]["oxidation_onset_V_vs_Li"]) - float(onset_by[s+"/metal"]["oxidation_onset_V_vs_Li"])) <= 0.002 for s in group)
    same_nl = sum(abs(float(onset_by[s]["oxidation_onset_without_LiS4_V_vs_Li"]) - float(onset_by[s+"/metal"]["oxidation_onset_without_LiS4_V_vs_Li"])) <= 0.002 for s in group)
    print(f"  [{label:9s}] unchanged with_LiS4: {same_l}/{len(group)}, without_LiS4: {same_nl}/{len(group)}")

print("\n  --- Metal-only onset shifts vs HOST (all 36 on default site) ---")
higher_m, lower_m, same_m = [], [], []
for s in ox_species:
    v_mo = float(onset_by[s + "/metal"]["oxidation_onset_V_vs_Li"])
    dv = v_mo - host_v
    rec = (dv, s, roster_designs[s]["site"], roster_designs[s]["n"], int(roster_designs[s]["q"]), onset_by[s+"/metal"]["formula"],
           onset_by[s+"/metal"]["phases_just_below"], onset_by[s+"/metal"]["phases_just_above"])
    if dv > 0.002:
        higher_m.append(rec)
    elif dv < -0.002:
        lower_m.append(rec)
    else:
        same_m.append(rec)

print(f"  HIGHER ({len(higher_m)}):")
for x in sorted(higher_m):
    has_li2s = "Li2S" in x[6].split(" + ")
    print(f"    {x[1]:7s} (site={x[2]}, n={x[3]}, q={x[4]}, {x[5]}): dV={x[0]:+.4f} V, Li2S_present={has_li2s} | {x[6]} -> {x[7]}")
print(f"  LOWER ({len(lower_m)}):")
for x in sorted(lower_m):
    has_li2s = "Li2S" in x[6].split(" + ")
    print(f"    {x[1]:7s} (site={x[2]}, n={x[3]}, q={x[4]}, {x[5]}): dV={x[0]:+.4f} V, Li2S_present={has_li2s} | {x[6]} -> {x[7]}")
print(f"  SAME ({len(same_m)}): {[x[1] for x in sorted(same_m, key=lambda z: z[1])]}")

print("\n  --- Check Li2S presence & swapped-site onset shifts ---")
sw_diff = []
for s in ox_species:
    other = "Li" if roster_designs[s]["site"] == "P" else "P"
    v_ox = float(onset_by[f"{s}/{other}-site/oxide"]["oxidation_onset_V_vs_Li"])
    v_mo = float(onset_by[f"{s}/{other}-site/metal"]["oxidation_onset_V_vs_Li"])
    if abs(v_ox - v_mo) > 0.002:
        sw_diff.append((s, other, v_mo, v_ox, v_ox - v_mo))
print(f"  Swapped-site oxygen shifts (>2 mV): {sw_diff}")

# Check ALL 36 on P-site vs ALL 36 on Li-site: how many metal-only have HIGHER onset than 2.1401 V?
hi_p, hi_li = [], []
for s in ox_species:
    site = roster_designs[s]["site"]
    k_p = s + "/metal" if site == "P" else s + "/P-site/metal"
    k_l = s + "/metal" if site == "Li" else s + "/Li-site/metal"
    if float(onset_by[k_p]["oxidation_onset_V_vs_Li"]) > host_v + 0.002:
        hi_p.append((s, float(onset_by[k_p]["oxidation_onset_V_vs_Li"]), onset_by[k_p]["phases_just_below"]))
    if float(onset_by[k_l]["oxidation_onset_V_vs_Li"]) > host_v + 0.002:
        hi_li.append((s, float(onset_by[k_l]["oxidation_onset_V_vs_Li"]), onset_by[k_l]["phases_just_below"]))
print(f"  Metal-only onset > 2.1401 V when on P-site:  {len(hi_p)}/36 {hi_p}")
print(f"  Metal-only onset > 2.1401 V when on Li-site: {len(hi_li)}/36 {[(x[0], x[1], 'Li2S' in x[2].split(' + ')) for x in hi_li]}")

print("\n" + "="*80)
print("6. CHECK OLD TABLE SITE ASSIGNMENT ORIGIN (cascade_interface_90.jsonl)")
print("="*80)
old_p = f"{REPO}/db/properties/cascade_interface_90.jsonl"
if os.path.exists(old_p):
    rows_old = [json.loads(ln) for ln in open(old_p) if json.loads(ln).get("cathode") == "LNO"]
    print(f"Old table LNO rows: {len(rows_old)}, sample keys: {list(rows_old[0].keys())}")
    for s in ["GeO2", "SiO2", "SnO2", "TiO2", "ZrO2", "HfO2", "MoO3", "WO3", "CrO3", "Nb2O5", "Sb2O5", "Ta2O5", "V2O5", "Al2O3", "B2O3", "Ga2O3", "In2O3", "La2O3", "Y2O3"]:
        r = next((x for x in rows_old if x["species"] == s), None)
        if r:
            print(f"  {s:7s}: formula={r['formula']:22s} extra={ {k:v for k,v in r.items() if k not in ('cathode','dE_eV_per_atom','products','rxn_str','decomposition')} }")
