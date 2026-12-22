import json, os, re
from pathlib import Path
from collections import defaultdict

ROOT = Path('/tmp/gw_review_cd0a03148')
d = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text())
card = json.loads((ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text())

print("=== COUNTS ===")
print(json.dumps(d['counts'], ensure_ascii=False, indent=2))

by_q_all = defaultdict(list)
by_q_ok = defaultdict(list)
for x in d['designs']:
    by_q_all[x['q']].append(x['id'])
    if x['shortlist_ok']:
        by_q_ok[x['q']].append((x['id'], bool(x['in_91']), x['flags'], x['order_group']))

print("\n=== ALL 76 BY q ===")
for q in sorted(by_q_all):
    print(f"q={q} (n={len(by_q_all[q])}): {', '.join(by_q_all[q])}")

controls = {c['id']: c['class'] for c in card['machine (도구가 읽는 칸)']['controls']}
print("\n=== ELIGIBLE (shortlist_ok=True, n=48) BY q ===")
for q in sorted(by_q_ok):
    items = by_q_ok[q]
    non_ctrl_sol = [it for it in items if controls.get(it[0]) != '녹음']
    print(f"q={q}: total_eligible={len(items)}, excluding Ag/Mg/Si={len(non_ctrl_sol)}")
    for cid, in91, flags, og in items:
        ccls = controls.get(cid, '-')
        print(f"  {cid:5s}  in_91={str(in91):5s}  og={og}  ctrl={ccls:8s}  flags={flags}")

print("\n=== CHECK 6 CANDIDATE PAPERS IN LITDB ===")
lit_dir = ROOT / 'litdb/papers'
cand_queries = [
    ("Adeli 2021", r"0c03090|adeli.*2021|chem\.?\s*mater\.?.*33.*146|10\.1021/acs\.chemmater\.0c03090"),
    ("Zhang 2020", r"227601|10\.1016/j\.jpowsour\.2019\.227601|zhang.*2020.*450"),
    ("Toan 2024", r"d4ra02621g|toan.*2024|rsc\s*adv.*14.*16240"),
    ("Choi 2022", r"nano12244355|10\.3390/nano12244355|4355.*2022"),
    ("Kang 2023", r"ma16072751|10\.3390/ma16072751|kang.*2023.*2751"),
    ("Cho 2025", r"d5qm00394f|10\.1039/d5qm00394f|cho.*2025.*2404"),
]
all_files = sorted(lit_dir.glob('*.md'))
for name, pat in cand_queries:
    rx = re.compile(pat, re.I)
    hits = []
    for f in all_files:
        txt = f.read_text(errors='ignore')
        if rx.search(txt):
            hits.append(f.name)
    print(f"  {name}: {hits}")

print("\n=== CHECK OTHER ARGYRODITE DOPING PAPERS IN LITDB (Sn, Al, Ca, Mg, Zn, Sb, Ta, Ge, Si, Ag, Cu, Bi, Zr, Nb, Ti, Ba, Sr, Na, K) ===")
dop_hits = []
for f in all_files:
    fn = f.name.lower()
    if any(w in fn for w in ['argyrodite', 'lpsc', 'li6ps5', 'li7ps6', 'ps5']):
        first = f.read_text(errors='ignore').splitlines()[:3]
        dop_hits.append((f.name, " | ".join(first)))
print(f"Total argyrodite-named digests: {len(dop_hits)}")
for fn, hdr in dop_hits:
    if any(w in fn for w in ['sn', 'al', 'ca', 'mg', 'zn', 'sb', 'ta', 'ge', 'si', 'ag', 'cu', 'bi', 'zr', 'nb', 'ti', 'ba', 'sr', 'na', 'k', 'ga', 'in', 'la', 'nd', 'y', 'dop', 'sub', 'cho2025', 'bai2020', 'he2023', 'muy2025', 'adeli', 'lee2024']):
        print(f"  {fn}")
