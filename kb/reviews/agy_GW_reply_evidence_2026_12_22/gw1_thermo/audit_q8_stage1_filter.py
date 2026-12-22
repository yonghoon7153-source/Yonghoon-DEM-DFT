#!/usr/bin/env python3
"""GW-1 Audit Script 5: Q8 Stage 1 Cheap Filter (MP Metal Precipitation against Li0.5NiO2)."""
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/q8_audit.json")

designs_doc = json.loads((ROOT / "db/properties/space_htcs_designs.json").read_text())
host_rows = [json.loads(l) for l in (ROOT / "db/raw/cascade_axis_ncm_v2_2026_11_04/host.jsonl").read_text().splitlines() if l.strip()]
lno_rows = [json.loads(l) for l in (ROOT / "db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl").read_text().splitlines() if l.strip()]
li_rows = [json.loads(l) for l in (ROOT / "db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl").read_text().splitlines() if l.strip()]

def parse_rxn_products(rxn):
    rhs = rxn.split("->")[1]
    out = []
    for term in rhs.split("+"):
        parts = term.strip().split()
        c, f = (float(parts[0]), parts[1]) if len(parts) == 2 else (1.0, parts[0])
        els = {e: (float(n) if n else 1.0) for e, n in re.findall(r"([A-Z][a-z]?)([\d.]*)", f)}
        out.append((c, f, els))
    return out

ANIONS_STRICT = {"O", "S", "Cl", "F", "Br", "I", "N"}
ANIONS_WITH_P = ANIONS_STRICT | {"P"}

host_lno_h = [r for r in host_rows if r["cathode"] == "LNO_half"][0]
host_prods = parse_rxn_products(host_lno_h["reaction"])
host_ni_metal = sum(c for c, f, els in host_prods if set(els) == {"Ni"})
host_ni_tot = sum(c * els.get("Ni", 0) for c, f, els in host_prods)
print("=== 1. UNDOPED HOST Li6PS5Cl | Li0.5NiO2 (LNO_half) ===")
print("Reaction:", host_lno_h["reaction"])
print(f"Mixing x = {host_lno_h['mixing_x']}, dE = {host_lno_h['dE_eV_per_atom']} eV/atom")
print(f"Host precipitates {host_ni_metal:.4f} / {host_ni_tot:.4f} = {100*host_ni_metal/host_ni_tot:.1f}% of cathode Ni as METALLIC Ni!")

lno_h = [r for r in lno_rows if r["cathode"] == "LNO_half"]
ni_metal_designs = 0
m_metal_strict, m_phosphide = [], []
m_to_prods = defaultdict(list)

for r in lno_h:
    sp = r["species"]
    prods = parse_rxn_products(r["reaction"])
    if any(set(els) == {"Ni"} for _, _, els in prods):
        ni_metal_designs += 1
    f_els = set(re.findall(r"([A-Z][a-z]?)", r["formula"]))
    m_els = sorted(f_els - {"Li", "P", "S", "Cl", "O", "F", "Br", "I", "N", "Ni"})
    for m in m_els:
        m_tot = sum(c * els.get(m, 0) for c, f, els in prods)
        for c, f, els in prods:
            if m in els:
                frac = (c * els[m]) / m_tot if m_tot > 0 else 0
                m_to_prods[m].append((sp, f, round(frac, 4), r["mixing_x"]))
                if not (set(els) & ANIONS_WITH_P):
                    m_metal_strict.append((sp, m, f, round(frac, 4), r["reaction"]))
                elif not (set(els) & ANIONS_STRICT) and "P" in els:
                    m_phosphide.append((sp, m, f, round(frac, 4)))

print(f"\n=== 2. 91 SEALED DESIGNS AGAINST Li0.5NiO2 (LNO_half) ===")
print(f"Designs precipitating metallic Ni: {ni_metal_designs}/{len(lno_h)} ({100*ni_metal_designs/len(lno_h):.1f}%)")
print(f"Designs precipitating M metal/anion-free alloy: {len(m_metal_strict)} -> {[(x[0], x[1], x[2], x[3]) for x in m_metal_strict]}")
print(f"Designs forming M-phosphides: {len(m_phosphide)} -> {m_phosphide}")

for sp_name in ("Ag2O", "Cu2O"):
    r = [x for x in lno_h if x["species"] == sp_name][0]
    prods = parse_rxn_products(r["reaction"])
    m_el = sp_name[:2]
    m_amt = sum(c for c, f, els in prods if set(els) == {m_el})
    ni_amt = sum(c for c, f, els in prods if set(els) == {"Ni"})
    print(f"  {sp_name}: {m_el} metal={m_amt:.5f} vs Ni metal={ni_amt:.5f} (Ni/{m_el} ratio = {ni_amt/m_amt:.2f}x!)")

print("\n=== 3. CROSS-MAP OF 48 shortlist_ok DOPANTS TO STAGE 1 ===")
covered_elements = set(m_to_prods.keys())
shortlist_ok = [d for d in designs_doc["designs"] if d["shortlist_ok"]]
shortlist_in_91 = [d for d in shortlist_ok if d["M"] in covered_elements]
shortlist_new_el = [d for d in shortlist_ok if d["M"] not in covered_elements]
print(f"48 shortlist_ok: {len(shortlist_in_91)} have M already in 91-design LNO_half; {len(shortlist_new_el)} have new M")
print("  shortlist_ok NEW M:", [d["id"] for d in shortlist_new_el])

print("\n  Exact LNO_half products for shortlist_ok elements already in 91 designs:")
for m in sorted({d["M"] for d in shortlist_in_91}):
    prods_set = sorted({(f, frac) for sp, f, frac, x in m_to_prods[m]})
    print(f"    {m:2s}: {prods_set[:6]}")

li_metal_by_m = defaultdict(set)
for r in li_rows:
    prods = parse_rxn_products(r["reaction"])
    f_els = set(re.findall(r"([A-Z][a-z]?)", r["formula"]))
    m_els = sorted(f_els - {"Li", "P", "S", "Cl", "O", "F", "Br", "I", "N"})
    for m in m_els:
        for c, f, els in prods:
            if m in els and not (set(els) & ANIONS_WITH_P):
                li_metal_by_m[m].add((r["species"], f))
print(f"\n=== 4. Li-ANODE METAL/ALLOY PRECIPITATION (RECORD ONLY IN CARD!) ===")
for m, s in sorted(li_metal_by_m.items()):
    print(f"  {m:2s}: {sorted(s)}")

print("\n=== 5. STAGE 1 ANION-ROUTE STOICHIOMETRY CHECK ===")
for q in range(1, 8):
    print(f"  q={q}: O_route delta=(S -{q/2:.3f}, O +{q/2:.3f}) | N_route delta=(S -{q/3:.3f}, N +{q/3:.3f}, Li +{q/3:.3f})")

OUT.write_text(json.dumps({
    "host_LNO_half_ni_metal_frac": round(host_ni_metal / host_ni_tot, 4),
    "designs_91_precipitating_Ni_metal": ni_metal_designs,
    "designs_91_precipitating_M_metal": [(x[0], x[1], x[2], x[3]) for x in m_metal_strict],
    "shortlist_ok_in_91_elements": sorted({d["M"] for d in shortlist_in_91}),
    "shortlist_ok_new_elements": sorted({d["M"] for d in shortlist_new_el}),
    "li_anode_metal_alloy_elements": sorted(li_metal_by_m.keys()),
}, indent=2, ensure_ascii=False))
