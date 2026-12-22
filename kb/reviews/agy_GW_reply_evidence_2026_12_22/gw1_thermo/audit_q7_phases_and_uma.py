#!/usr/bin/env python3
"""GW-1 Audit Script 4: Q7 Reference Phases (0.10 eV/atom Shell Pool), LP Explosion & UMA Errors."""
import json
from collections import Counter
from math import comb
from pathlib import Path

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/q7_audit.json")

ms = json.loads((ROOT / "db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json").read_text())
designs_doc = json.loads((ROOT / "db/properties/space_htcs_designs.json").read_text())
cr1014 = json.loads((ROOT / "db/raw/cascade_dissolution_2026_10_14/result/combine_report.json").read_text())

print("=== 1. REAL MP 2026.09.28 shell-fetch (window=0.10) STATISTICS FROM li2s_stage0 ===")
sub_counts = {}
for cs, ent in ms["chemsys"].items():
    sel = ent["selected"]
    sub_counts[cs] = {
        "n_selected": len(sel), "n_unique_formulas": len({x["formula_pretty"] for x in sel}),
        "n_gt100_sites": sum((x.get("nsites") or 0) > 100 for x in sel),
        "max_nsites": max((x.get("nsites") or 0) for x in sel),
    }
for cs in ("Li-P-S", "Cl-Li-S", "Ag-Li-S", "Al-Li-S", "Li-Mg-S", "Li-S-Si", "Li-S-Zn", "Li-S-Y", "La-Li-S", "In-Li-S", "Ga-Li-S", "Li-S-Sb", "Li-S-Ta", "Cu-Li-S", "Ge-Li-S", "Li-S-Sn", "Li-S-Zr"):
    if cs in sub_counts:
        print(f"  {cs:10s}: {sub_counts[cs]}")

lps_ids = {x["material_id"]: x for x in ms["chemsys"]["Li-P-S"]["selected"]}
cls_ids = {x["material_id"]: x for x in ms["chemsys"]["Cl-Li-S"]["selected"]}
base_host_3sub = {**lps_ids, **cls_ids}
base_host_forms = {x["formula_pretty"] for x in base_host_3sub.values()}
print(f"\n(Li-P-S U Cl-Li-S) ALONE = {len(base_host_3sub)} structs ({len(base_host_forms)} unique formulas) — BEFORE P-Cl, Li-P-Cl, Li-P-S-Cl, or ANY M-phases!")

mol_vdw = [(x["formula_pretty"], x["material_id"], x["nsites"], round(x["energy_above_hull"] or -1, 4))
           for x in base_host_3sub.values() if x["formula_pretty"] in ("S", "Cl2", "P", "SCl4", "P4S3", "P4S7", "P4S9", "P4S10", "P2S5", "Li2S2")]
print(f"Elemental/molecular/vdW phases in (Li-P-S U Cl-Li-S): {len(mol_vdw)} structures (sample 12):")
for item in sorted(mol_vdw)[:12]:
    print("  ", item)

print("\n=== 2. shell_lp BRUTE-FORCE comb(N, 5) COMPLEXITY EXPLOSION ===")
lp_complexity = {}
for m_cs in ("Ag-Li-S", "Al-Li-S", "Li-S-Si", "Li-S-Y", "Li-S-Sb", "Li-S-Sn", "Li-S-Zr"):
    m_ids = {x["material_id"]: x for x in ms["chemsys"][m_cs]["selected"]}
    u = {**base_host_3sub, **m_ids}
    u_forms = {x["formula_pretty"] for x in u.values()}
    n_s, n_f = len(u), len(u_forms)
    lp_complexity[m_cs] = {"lb_structs": n_s, "lb_formulas": n_f, "comb5_structs": comb(n_s, 5), "comb5_formulas": comb(n_f, 5)}
    print(f"  Li-P-S-Cl+{m_cs:8s} (LOWER BOUND): {n_s:3d} structs ({n_f:3d} formulas) -> C(n_s,5)={comb(n_s,5):>13,d} | C(n_f,5)={comb(n_f,5):>11,d}")

all_li2s_ids = {x["material_id"]: x for ent in ms["chemsys"].values() for x in ent["selected"]}
print(f"\nli2s_stage0 (32 3-el chemsys, 27 M elements, NO P/Cl!) ALREADY has {len(all_li2s_ids)} unique structures (card estimates ~1,500 for 58 elements in 5-el Li-P-S-Cl-M!)")

print("\n=== 3. UNEVEN MP 2026.09.28 BINARY S/Cl PHASE COUNTS ACROSS THE 58 ELEMENTS ===")
s_bin = json.loads((ROOT / "db/raw/dopant_pool_audit_2026_12_16/gabia/mp_binaries_S.json").read_text())
cl_bin = json.loads((ROOT / "db/raw/dopant_pool_audit_2026_12_16/gabia/mp_binaries_Cl.json").read_text())
def count_stable_by_el(bin_doc, anion):
    rows = next(v for v in bin_doc.values() if isinstance(v, list))
    c_all, c_st = Counter(), Counter()
    for r in rows:
        els = [e for e in r["elements"] if e != anion]
        if len(els) == 1:
            e = els[0]
            c_all[e] += 1
            if r.get("is_stable") or (r.get("energy_above_hull") is not None and r["energy_above_hull"] <= 0.10):
                c_st[e] += 1
    return c_all, c_st

s_all, s_10 = count_stable_by_el(s_bin, "S")
cl_all, cl_10 = count_stable_by_el(cl_bin, "Cl")
els_58 = sorted({d["M"] for d in designs_doc["designs"]})
zero_s = [e for e in els_58 if s_10[e] == 0]
zero_cl = [e for e in els_58 if cl_10[e] == 0]
low_s = [(e, s_10[e], cl_10[e]) for e in els_58 if s_10[e] <= 2 or cl_10[e] <= 2]
print(f"58 elements: zero S-binaries <=0.10: {zero_s}; zero Cl-binaries <=0.10: {zero_cl}")
print(f"Elements with <=2 S or Cl binaries within 0.10 eV/atom ({len(low_s)}): {low_s}")

pm_mismatch = [(f, v["material_id"], round(v.get("uma_gain_vs_mp_ground_eV_per_fu") or 0, 4))
               for f, v in cr1014["phases"].items() if v.get("flag") == "uma_prefers_other"]
print(f"\n=== 4. REPO-DOCUMENTED UMA ERRORS ===")
print(f"10-14 combine_report polymorph mismatches: {len(pm_mismatch)}/{len(cr1014['phases'])} = {100*len(pm_mismatch)/len(cr1014['phases']):.1f}%")
print("  Mismatches:", pm_mismatch)

d0_tm_ok = [d["id"] for d in designs_doc["designs"] if d["shortlist_ok"] and d["M"] in ("V", "Ti", "Nb", "Ta", "Zr", "Hf", "Sc", "Y", "Ce", "Eu", "Pr", "Sm", "Tb", "Tm", "Yb", "Gd", "Nd", "Dy", "Ho", "Er")]
print("shortlist_ok TMs/4f with redox-active/magnetic competing phases:", d0_tm_ok)

OUT.write_text(json.dumps({
    "li2s_manifest_subsystems": sub_counts,
    "base_host_3sub_counts": {"structs": len(base_host_3sub), "formulas": len(base_host_forms)},
    "lp_comb5_lower_bounds": lp_complexity, "li2s_total_unique_structs": len(all_li2s_ids),
    "zero_S_bin_0p10": zero_s, "zero_Cl_bin_0p10": zero_cl,
    "polymorph_mismatches_1014": pm_mismatch, "d0_tm_4f_shortlist_ok": d0_tm_ok,
}, indent=2, ensure_ascii=False))
