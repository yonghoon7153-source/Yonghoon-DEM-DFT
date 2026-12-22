import json, re
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')

# 1. Inspect cascade_axis_ncm_readout_2026_11_04.json for NiO, Ag2O, Cu2O, metallic, and na rows!
ncm_ro = json.loads((ROOT / 'db/properties/cascade_axis_ncm_readout_2026_11_04.json').read_text(encoding='utf-8'))
print("=== NCM READOUT: metallic / na / Ag / Cu / Ni / Co / Mn / Fe / Bi / Sn / Sb ===")
for r in ncm_ro['rows']:
    cls = r.get('class_LNO_half')
    sp = r.get('species')
    if cls in ('metallic', 'na', 'intermediate') or any(sp.startswith(p) for p in ('Ag','Cu','Ni','Co','Mn','Fe','Sn','Sb','Bi','Ge','Zn','In','Ga','W','Mo','Nb','Ta','V')):
        print(f"  {sp:8s} tracked={str(r.get('tracked_LNO')):5s} cls={str(cls):12s} letter={str(r.get('letter_LNO_half')):4s} fate={r.get('fate_LNO_half')}")

# 2. Check cascade_axes_bundle2_readout_2026_11_11.json for Nb2O5, Ta2O5, Ag2O, Cu2O, NiO, V2O5, Sb2O5, Sb2S3
b2_ro = json.loads((ROOT / 'db/properties/cascade_axes_bundle2_readout_2026_11_11.json').read_text(encoding='utf-8'))
print("\n=== BUNDLE 2 READOUT KEYS ===")
print(list(b2_ro.keys()))
rows_b2 = b2_ro.get('rows') or b2_ro.get('designs') or []
if isinstance(rows_b2, list) and rows_b2:
    print("Sample b2 row keys:", list(rows_b2[0].keys()))
    for r in rows_b2:
        sp = r.get('species')
        if sp in ('Ag2O','Cu2O','NiO','Nb2O5','Ta2O5','V2O5','Sb2O5','Sb2S3','BaO','SrCl2','Na2O','SiO2','CaO','CaCl2','CaS','MgS','MgCl2'):
            print(f"  {sp:8s} group={r.get('group')} flags={r.get('flags')} f_win={r.get('F_win')} rank={r.get('leximin_rank', r.get('rank'))}")

# 3. Check tools/cascade/dissolution_energy.py and tools/oxidation/interface_reactivity_v2.py existence & functions!
print("\n=== TOOL PLAN CROSS-CHECK ===")
for rel in ['tools/oxidation/interface_reactivity_v2.py', 'tools/oxidation/sei_product_gaps.py', 'tools/cascade/dissolution_energy.py', 'tools/doping/run_uma_screening.py']:
    p = ROOT / rel
    exists = p.exists()
    info = ""
    if exists:
        txt = p.read_text(encoding='utf-8', errors='ignore')
        lines = len(txt.splitlines())
        has_shell_fetch = 'shell-fetch' in txt or 'shell_fetch' in txt
        has_shell_lp = 'shell_lp' in txt
        has_use_hull = 'use_hull_energy' in txt
        info = f"lines={lines} shell_fetch={has_shell_fetch} shell_lp={has_shell_lp} use_hull={has_use_hull}"
    print(f"  {rel}: exists={exists} {info}")

# 4. Check dopant_pool_audit.json raw metadata
s6 = json.loads((ROOT / 'db/properties/dopant_pool_audit.json').read_text(encoding='utf-8'))
print("\n=== S6 METADATA ===")
for k, v in s6.items():
    if k not in ('primary_lists', 'sensitivity', 'records'):
        print(f"  {k}: {json.dumps(v, ensure_ascii=False)[:250]}")

# 5. Check multi-q duplicates in the 48 eligible list AND effective pool per q=1..5!
des = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8'))
ctrls = {c['id']: c['class'] for c in card['machine (도구가 읽는 칸)']['controls']}

elig = [d for d in des['designs'] if d['shortlist_ok']]
from collections import defaultdict
by_el = defaultdict(list)
for d in elig:
    by_el[d['M']].append(d['id'])
dup_els = {m: ids for m, ids in sorted(by_el.items()) if len(ids) > 1}
print("\n=== ELEMENTS APPEARING IN MULTIPLE q GROUPS WITHIN THE 48 ELIGIBLE ===")
print(dup_els)

# Effective pickable pool per q=1..5 (excluding calibration '녹음' controls Ag1, Mg2, Si4 per §2-5;
# also noting known '거의 안 녹음' controls, open-4f, +U, Cu1/Stage1, etc.)
Z_LANTH = {'La':57,'Ce':58,'Pr':59,'Nd':60,'Pm':61,'Sm':62,'Eu':63,'Gd':64,'Tb':65,'Dy':66,'Ho':67,'Er':68,'Tm':69,'Yb':70,'Lu':71}
def is_open_f(m, q):
    if m not in Z_LANTH: return False
    fe = (Z_LANTH[m] - 54) - q
    return 1 <= fe <= 13

print("\n=== EFFECTIVE PICKABLE POOL PER q = 1..5 ===")
for q in range(1, 6):
    g = [d for d in elig if d['q'] == q]
    excl_cal = [d['id'] for d in g if d['id'] in ('Ag1', 'Mg2', 'Si4')]
    known_poor = [d['id'] for d in g if ctrls.get(d['id']) == '거의 안 녹음']
    open_f = [d['id'] for d in g if is_open_f(d['M'], d['q'])]
    plus_u = [d['id'] for d in g if '+U 원소' in d['flags']]
    rem_after_cal = [d['id'] for d in g if d['id'] not in ('Ag1', 'Mg2', 'Si4')]
    rem_non_poor = [d['id'] for d in g if d['id'] not in ('Ag1', 'Mg2', 'Si4') and ctrls.get(d['id']) != '거의 안 녹음']
    rem_clean_closed_shell = [d['id'] for d in g if d['id'] not in ('Ag1', 'Mg2', 'Si4') and ctrls.get(d['id']) != '거의 안 녹음' and not is_open_f(d['M'], d['q']) and '+U 원소' not in d['flags']]
    print(f"  q={q}: elig={len(g):2d} | cal_excl={excl_cal} | known_poor={known_poor} | open_4f={len(open_f)} | +U={plus_u}")
    print(f"       remaining after cal_excl ({len(rem_after_cal)}): {rem_after_cal}")
    print(f"       remaining non-poor-ctrl ({len(rem_non_poor)}): {rem_non_poor}")
    print(f"       closed-shell non-poor non-+U ({len(rem_clean_closed_shell)}): {rem_clean_closed_shell}")

# 6. Check space_htcs_estimand_2026_12_22.json for any other prose-vs-code discrepancies!
# Specifically check:
#  - 2-0 "자격 48 (아는 것 29 · 새것 19 · 새것 중 희토류 12)"
#  - 2-0 "차례: 1 = 91 에 있던 것 34 · 2 = 새것 26 · 3 = q ≥ 6 다섯 · 4 = 귀금속 11"
#  - 1b "Li 자리 = 호스트 CIF 의 Li 24 자리 (대칭으로 두 종류 16 + 8)"
#  - 2-2 "서로_다른_기본_배치 ... Li 자리 q 1 · 2 · 3 · 4 = 2 · 36 · 386 · 2672 · P 자리 q 3 · 4 · 5 · 6 · 7 = 106 · 11 · 1 · 7 · 79"
#  - 2 "두_열: T·S 는 M 하나당 Li 자리 q 1–4 = 0.29 · 0.59 · 0.78 · 0.93 eV, P 자리 q 3–5 = 0.67 · 0.47 · 0.16 eV" (missing P6=0.45, P7=0.65!)
#  - 2-1 Stage 1 "122 셀 × 음이온 길 3 × 상대 2 (Li0.5NiO₂ · Li) = 732 짝" -> 122*3*2 = 732!
#  - 2-1 Stage 2 "대조 셀 19 × 두 묶음 + 호스트 1 + 크기 확인 3 (104 원자 · Ag · Si · Y) + 기록만 14"
#  - 8 셈: "판정에 쓰는 것 45 묶음 (대조 38 + 호스트 1 + 크기 확인 3 셀 × 2 배)"
#  - 8 도구_계획: "selftest 95 · 일부러 깬 82 전부 빨강"
#  - 10 Q6: "귀금속 7 원소 · d 껍질이 일부만 찬 전이금속 · 산화수 6 이상" -> check how many of 7 noble metals are in 76 (all 7: Ru, Rh, Pd, Os, Ir, Pt, Au -> 11 (M,q) entries!)
noble_in_76 = sorted({d['M'] for d in des['designs'] if '귀금속' in d['flags']})
noble_mq_in_76 = [d['id'] for d in des['designs'] if '귀금속' in d['flags']]
open_d_in_76 = [d['id'] for d in des['designs'] if 'd 껍질 열림' in d['flags']]
q6_in_76 = [d['id'] for d in des['designs'] if 'q ≥ 6' in d['flags']]
print(f"\n=== INELIGIBLE BREAKDOWN (total 28) ===")
print(f"  NOBLE elements ({len(noble_in_76)}): {noble_in_76} -> {len(noble_mq_in_76)} (M,q): {noble_mq_in_76}")
print(f"  open_d ({len(open_d_in_76)}): {open_d_in_76}")
print(f"  q >= 6 ({len(q6_in_76)}): {q6_in_76}")
print(f"  NOBLE subset of open_d? {set(noble_mq_in_76).issubset(set(open_d_in_76))}")
print(f"  union size: {len(set(noble_mq_in_76) | set(open_d_in_76) | set(q6_in_76))}")
# Check if ALL 11 noble (M,q) entries ALSO have open_d!
# YES! Ru3(d5), Ru4(d4), Rh3(d6), Pd2(d8), Pd4(d6), Os4(d4), Ir3(d6), Ir4(d5), Pt2(d8), Pt4(d6), Au3(d8) — EVERY noble metal in 76 is ALREADY open_d!
# Wait: what about Ag1 (d10, precious metal, NOT in NOBLE)?
print("  Note: Ag1 is NOT in NOBLE (only Ru, Rh, Pd, Os, Ir, Pt, Au are in NOBLE).")
