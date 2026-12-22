import json, re
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
lit_dir = ROOT / 'litdb/papers'

print("=== FULL 6 CANDIDATE PAPERS SEARCH ===")
cand_queries = [
    ("Adeli 2021 (Chem. Mater. 33, 146)", r"0c03090|adeli.{0,20}2021|chem\.?\s*mater\.?.{0,20}33.{0,10}146"),
    ("Zhang 2020 (J. Power Sources 450, 227601)", r"227601|zhang.{0,25}2020.{0,30}(al|argyrodite|450|227601)"),
    ("Toan 2024 (RSC Adv. 14, 16240)", r"d4ra02621g|toan.{0,20}2024|16240"),
    ("Choi 2022 (Nanomaterials 12, 4355)", r"nano12244355|4355.{0,20}2022|nanomaterials.{0,20}12.{0,10}4355"),
    ("Kang 2023 (Materials 16, 2751)", r"ma16072751|kang.{0,20}2023|materials.{0,20}16.{0,10}2751"),
    ("Cho 2025 (Mater. Chem. Front. 9, 2404)", r"d5qm00394f|2404.{0,20}2025|mater\.?\s*chem\.?\s*front\.?.{0,15}9"),
]
all_files = sorted(lit_dir.glob('*.md'))
for name, pat in cand_queries:
    rx = re.compile(pat, re.I)
    print(f"\n--- {name} ---")
    found = False
    for f in all_files:
        txt = f.read_text(errors='ignore')
        matches = list(rx.finditer(txt))
        if matches:
            found = True
            print(f"  FILE: {f.name} ({len(matches)} hits)")
            for m in matches[:3]:
                s = max(0, m.start() - 100)
                e = min(len(txt), m.end() + 140)
                snippet = txt[s:e].replace('\n', ' ')
                print(f"    ...{snippet}...")
    if not found:
        print("  NO HITS in litdb/papers/")

print("\n=== CHECK cho2025 & li2025_cubr2 & pang2026_gai3 & bai2020 ===")
for fn in [
    'cho2025_multicompositional_argyrodite_experimental_active_learning.md',
    'li2025_cubr2_dualdoping_argyrodite.md',
    'pang2026_gai3_liga_lii_dual_phase_sei_li_lpscl_anode.md',
    'bai2020_argyrodite_review_progress.md',
    'zhao2021_hecs_descriptors_argyrodite_activation_energy.md',
    'xu2026_offstoich_composite_lpsc_highvoltage.md',
]:
    p = lit_dir / fn
    if p.exists():
        lines = p.read_text(errors='ignore').splitlines()
        print(f"\n*** {fn} ({len(lines)} lines) ***")
        for line in lines[:12]:
            print("  ", line)
