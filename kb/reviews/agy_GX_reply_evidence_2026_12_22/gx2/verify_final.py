#!/usr/bin/env python3
import json, math, os, subprocess, sys
from fractions import Fraction

REPO = "/tmp/gx_review_3b889b39f"
PROBE = "/tmp/gx_probe_2"

# 1. Git status check
st = subprocess.check_output(["git", "-C", REPO, "status", "--porcelain"], text=True)
head = subprocess.check_output(["git", "-C", REPO, "rev-parse", "--short", "HEAD"], text=True).strip()
print(f"GIT HEAD={head} DIRTY={bool(st.strip())!r}")

# 2. Exact line numbers in card JSON and htcs_designs.py
card_path = f"{REPO}/db/properties/space_htcs_estimand_2026_12_22.json"
code_path = f"{REPO}/tools/space/htcs_designs.py"

with open(card_path) as f:
    card_lines = f.readlines()
with open(code_path) as f:
    code_lines = f.readlines()

print("\n=== CARD LINE ANCHORS ===")
card_needles = [
    '"0_문서의_성격"', '"1_진짜_질문"', '"1a_지금_물어볼_수_있는_것"',
    '"2_이_판의_대조군과_규칙"', '"2-3_대조군_표"', '"2-4_표_밖과_보류"',
    '"3_두_가설"', '"4_실험_설계"', '"5_일정과_품"', '"5a_실패하면_어떻게_되는가"',
    '"6_지표와_통과_기준"', '"7_등급_규칙"', '"8_이번_개정의_핵심_변경"',
    '"9_솔직한_예상"', '"10_검토자에게_묻는_질문"', '"machine"',
    '"Ca2"', '"Al3"', '"Ga3"', '"Zn2"', '"Si4"', '"In3"', '"Ag1"', '"Mg2"',
    '"Y3"', '"La3"', '"Nd3"', '"Sb5"', '"Ta5"', '"Cu1"', '"Ge4"',
    'Kang 2023', 'Hikima', 'Toan', 'W6', 'Ko 2026', '49/2400', 'G4', 'G1'
]
for needle in card_needles:
    hits = [i + 1 for i, l in enumerate(card_lines) if needle in l]
    print(f"  {needle}: {hits[:8]}")

print("\n=== CODE LINE ANCHORS ===")
code_needles = [
    'def label_class', 'def must_pairs', 'def exact_g4_prob',
    'def judge_g1', 'def judge_g4', 'def judge(', 'median(',
    'poor_sorted[1]', 'good_max', 'u_max', 'G6', 'LOO'
]
for needle in code_needles:
    hits = [i + 1 for i, l in enumerate(code_lines) if needle in l]
    print(f"  {needle}: {hits[:8]}")

# 3. Load manifest and quant results
with open(f"{PROBE}/copied_pages_manifest.json") as f:
    manifest = json.load(f)
print(f"\n=== COPIED PAGES MANIFEST (total={len(manifest)}) ===")
for item in manifest:
    print(f"  {item}")

# 4. Extra minimal-label checks using gx2_quant_audit functions
sys.path.insert(0, PROBE)
import gx2_quant_audit as q

# Inspect keys in gx2_quant_results.json
with open(f"{PROBE}/gx2_quant_results.json") as f:
    res = json.load(f)
print("\n=== QUANT RESULTS KEYS ===")
for k in res:
    print(f"  {k}")

print("\n=== EXTRA MINIMAL-LABEL KILL TESTS ===")
# Check what thermal_conductivity values exist in q.DESC
if hasattr(q, "DESC"):
    for ion in ["Ag1","Mg2","Si4","Al3","Ca2","Y3","La3","Nd3","Sb5","Ta5","Zn2","Ga3","In3","Sn4","Zr4","Ti4","Sc3","B3","Ba2","Ge4"]:
        if ion in q.DESC:
            d = q.DESC[ion]
            print(f"  {ion:4s}: Z={d.get('Z')}, q={d.get('q')}, k_th={d.get('thermal_conductivity')}, a_th={d.get('thermal_diffusivity')}, B/rho={d.get('specific_bulk_B_over_rho')}, r6={d.get('r_ion_6')}")

# Run minimal label scenarios checking ALL 87 1D descriptors + q*Z + gap+cZ + BLK null!
def eval_scenario(name, good, poor, blocks_map, u_max=None):
    ng, np_ = len(good), len(poor)
    if u_max is None:
        # match card rule: floor(0.15 * ng * np) or max U with p_U <= 0.05? Let's check exact card u_max!
        # Let's inspect exact p_U for u = 0..5
        u_max = 0
        for u in range(ng * np_ + 1):
            # exact MWU
            pass
    # Use q's functions if available
    pass

# Print functions available in gx2_quant_audit
print("\nAvailable funcs in gx2_quant_audit:", [x for x in dir(q) if not x.startswith("__")])
