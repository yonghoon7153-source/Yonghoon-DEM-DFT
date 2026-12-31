#!/usr/bin/env python3
"""Deep literature audit of uncited & secondary cited litdb/papers/*.md notes in <REPO_ROOT>."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import os
import re

LIT = f"{_REPO_ROOT}/litdb/papers"

# Check if the 5 missing slugs exist under other names in litdb/papers
all_files = sorted(os.listdir(LIT))
for q in ["park2026", "jain2011", "he2019", "schwietert", "zhu2015", "xu2022", "peng2022", "sun2021", "hautier", "li2026"]:
    hits = [f for f in all_files if q in f.lower()]
    print(f"Search filename '{q}': {hits}")

# Inspect key uncited O-doping / metal-doping / interface-reactivity papers in litdb/papers
targets = [
    "zhang2026_odoping_argyrodite_o2_co2_dry_air.md",
    "shi2026_o16e_se4d_dual_anion_site_preferential_argyrodite.md",
    "lai2025_haml_li_metal_lpscl_interface_doping_seFO.md",
    "wu2026_ta_argyrodite_selfpassivating.md",
    "xu2026_offstoich_composite_lpsc_highvoltage.md",
    "shanbhag2026_zn_incorporation_li6ps5x_argyrodite.md",
    "hwang2024_sn_substituted_argyrodite_air_stability_li_metal.md",
    "kang2023_sn_substituted_li6ps5cl_interfacial_atmospheric_stability.md",
    "choi2022_cl_al_codoping_li6ps5cl_argyrodite.md",
    "sundar2025_oxide_coating_screening_lpscl.md",
    "xiao2019_cathode_coating_screening.md",
    "fitzhugh2019_ht_functionally_stable_interfaces_sulfide.md",
    "park2026_ml_framework_stable_interfaces_assb.md",
    "wang2026_interface_stability_kinetics_sulfide_assb.md",
    "jung2026_sio2_cosubstitution_mechanical_argyrodite.md",
    "jiang2022_se_doped_lpscl_high_throughput_dft.md",
    "richards2016_interface_stability_pseudobinary.md",
    "zhu2016_first_principles_interface_stability_assb.md",
    "xiao2020_interface_stability_ssb_review.md",
    "cho2025_multicompositional_argyrodite_experimental_active_learning.md",
    "hikima2020_multivalent_cation_doped_li6ps5cl_mechanical_milling.md",
    "herbert2024_oxysulfide_glass_se_nanoindentation_length_scale_rate_creep.md",
    "yu2025_cng_host_suppress_argyrodite_oxidation_lis.md",
]

print("\n" + "="*80)
print("SUMMARIES OF KEY SECONDARY & UNCITED PAPERS IN litdb/papers/")
print("="*80)
for fn in targets:
    p = os.path.join(LIT, fn)
    if not os.path.exists(p):
        print(f"\n[NOT FOUND] {fn}")
        continue
    lines = open(p, encoding="utf-8").read().splitlines()
    print(f"\n--- {fn} ({len(lines)} lines) ---")
    # Print first 45 non-empty lines or key sections
    for i, l in enumerate(lines[:50], 1):
        if l.strip():
            print(f"  L{i:3d}: {l[:180]}")
    # Also grep for O-doping / Li3PO4 / onset / reaction energy / standalone control / site
    hits = []
    for i, l in enumerate(lines[50:], 51):
        if re.search(r"Li3PO4|Li₃PO₄|onset|개시|산화|전위창|반응 에너지|meV/atom|단독|O-only|M-only|4b|48h|16e|4d|site|자리|oxide|산화물", l, re.I):
            hits.append(f"  L{i:3d}: {l[:180]}")
    if hits:
        print(f"  [Key lines >L50 ({len(hits)} total, showing up to 15)]:")
        for h in hits[:15]:
            print(h)
