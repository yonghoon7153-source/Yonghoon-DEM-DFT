#!/usr/bin/env python3
import json

with open("/tmp/gx_review_3b889b39f/db/properties/space_htcs_estimand_2026_12_22.json") as f:
    lines = f.readlines()

print("=== CARD SECTION ANCHORS ===")
for i, l in enumerate(lines, 1):
    # top-level or level-2 keys (indent 2 or 4 spaces)
    if l.startswith('  "') or (l.startswith('    "') and any(k in l for k in ["§", "G1", "G4", "G6", "controls", "Q", "milling", "밀링", "Kang", "표_밖", "보류", "대조군", "질문", "예상", "실패", "규칙", "등급", "가설", "판정"])):
        print(f"L{i}: {l.strip()[:100]}")

print("\n=== CARD EXPLICIT NEEDLES ===")
for needle in ["Kang 2023", "Hikima", "Toan", "W6+", "W6", "Ko 2026", "49/2400", "29/420", "1/20", "3/35", "Zn2", "Ga3", "Ca2", "Al3", "Si4", "In3", "Ag1", "Mg2", "Y3", "La3", "Nd3", "Sb5", "Ta5", "Cu1", "Ge4", "안 쓸 것", "쓰지 않는", "밀링"]:
    hits = [i for i, l in enumerate(lines, 1) if needle in l]
    if hits:
        print(f"  {needle}: {hits[:10]}")

with open("/tmp/gx_review_3b889b39f/tools/space/htcs_designs.py") as f:
    clines = f.readlines()

print("\n=== CODE DEF & JUDGE ANCHORS ===")
for i, l in enumerate(clines, 1):
    if l.startswith("def "):
        print(f"L{i}: {l.strip()[:100]}")
    elif 585 <= i <= 760 and any(k in l for k in ["median", "poor", "good", "sol_cut", "insol", "loo", "보류", "grade", "u_max", "G4", "G1", "G6"]):
        print(f"  L{i}: {l.rstrip()[:100]}")

with open("/tmp/gx_probe_2/milling_sn_search.txt") as f:
    ms = f.read()
print("\n=== MILLING & SN SEARCH (first 60 lines) ===")
print("\n".join(ms.splitlines()[:60]))
