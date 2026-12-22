import json, math, re
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')

# 1. Independently reproduce shape() variance decomposition directly from raw JSONLs!
def parse_frac_formula(f):
    c = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)([\d.]*)', f):
        c[e] += float(n) if n else 1.0
    return dict(c)

ANIONS = {'O', 'S', 'N', 'F', 'Cl', 'Br', 'I'}
def get_shape(f):
    c = parse_frac_formula(f)
    m_sum = sum(v for e, v in c.items() if e not in ANIONS and e not in ('Li', 'P'))
    other_an = tuple(sorted((e, v) for e, v in c.items() if e in ('O', 'N', 'F', 'Br', 'I')))
    return (c.get('Li', 0.0), c.get('P', 0.0), c.get('S', 0.0), c.get('Cl', 0.0), m_sum, other_an)

axes_cfg = {
    'axis1_NCM': (
        ROOT / 'db/raw/cascade_axis_ncm_v2_2026_11_04/host.jsonl',
        ROOT / 'db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl',
        'LNO_half'
    ),
    'axis3_Li': (
        ROOT / 'db/raw/cascade_axis_li_2026_11_04/host_li.jsonl',
        ROOT / 'db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl',
        'Li'
    ),
}

shape_repro = {}
raw_axis_data = {}
for name, (hp, dp, cath) in axes_cfg.items():
    h_rows = [json.loads(l) for l in hp.read_text(encoding='utf-8').splitlines() if l.strip()]
    h_rows = [r for r in h_rows if r.get('cathode') == cath and 'dE_eV_per_atom' in r]
    assert len(h_rows) == 1
    h_val = h_rows[0]['dE_eV_per_atom']

    d_rows = [json.loads(l) for l in dp.read_text(encoding='utf-8').splitlines() if l.strip()]
    d_rows = [r for r in d_rows if r.get('cathode') == cath and 'dE_eV_per_atom' in r]
    vals = {r['species']: (r['dE_eV_per_atom'] - h_val) * 1000.0 for r in d_rows}
    forms = {r['species']: r['formula'] for r in d_rows}
    raw_axis_data[name] = {r['species']: r for r in d_rows}

    # Variance decomposition
    n = len(vals)
    mean_all = sum(vals.values()) / n
    ss_tot = sum((v - mean_all)**2 for v in vals.values())
    groups = defaultdict(list)
    for sp, v in vals.items():
        groups[get_shape(forms[sp])].append((sp, v))
    ss_within = 0.0
    for k, items in groups.items():
        gm = sum(v for _, v in items) / len(items)
        ss_within += sum((v - gm)**2 for _, v in items)
    ss_between = ss_tot - ss_within
    dof_within = n - len(groups)
    # Also check adjusted R^2! (Since 45 groups for 91 points uses 44 dof!)
    r2 = ss_between / ss_tot
    adj_r2 = 1.0 - (ss_within / dof_within) / (ss_tot / (n - 1))
    sd_within = math.sqrt(ss_within / dof_within)
    sd_tot = math.sqrt(ss_tot / (n - 1))

    # Halide spectator groups
    hal_g = defaultdict(list)
    for sp in vals:
        c = parse_frac_formula(forms[sp])
        if c.get('O', 0) or c.get('N', 0):
            continue
        hal = sum(c.pop(e, 0.0) for e in ('F', 'Cl', 'Br', 'I'))
        key = tuple(sorted(c.items())) + (('HAL', hal),)
        hal_g[key].append((sp, vals[sp]))
    hal_spreads = [(sorted(sp for sp, _ in vs), max(v for _, v in vs) - min(v for _, v in vs)) for vs in hal_g.values() if len(vs) > 1]

    # Single-element shape groups vs multi-element shape groups!
    n_singletons = sum(1 for vs in groups.values() if len(vs) == 1)
    multi_groups = {k: vs for k, vs in groups.items() if len(vs) > 1}

    shape_repro[name] = {
        'n': n, 'n_shapes': len(groups), 'n_singleton_shapes': n_singletons,
        'dof_within': dof_within,
        'R2_between_pct': round(100 * r2, 4),
        'adj_R2_pct': round(100 * adj_r2, 4),
        'within_SD_meV_atom': round(sd_within, 4),
        'total_SD_meV_atom': round(sd_tot, 4),
        'halide_groups_n': len(hal_spreads),
        'halide_max_spread': max(w for _, w in hal_spreads),
        'halide_groups': hal_spreads,
    }

print("=== INDEPENDENT SHAPE VARIANCE REPRODUCTION ===")
print(json.dumps(shape_repro, ensure_ascii=False, indent=2))

# 2. Check metal precipitation in Bundle 2 / Axis 1 NCM readout!
print("\n=== BUNDLE 2 / AXIS 1 NCM METAL PRECIPITATION CHECK ===")
ncm_ro = json.loads((ROOT / 'db/properties/cascade_axis_ncm_readout_2026_11_04.json').read_text(encoding='utf-8'))
b2_ro = json.loads((ROOT / 'db/properties/cascade_axes_bundle2_readout_2026_11_11.json').read_text(encoding='utf-8'))
b2_closed = json.loads((ROOT / 'db/properties/cascade_axes_bundle2_closed_2026_11_11.json').read_text(encoding='utf-8'))

# Check raw LNO_half reaction products in designs_lno.jsonl for ANY elemental metal or anion-free alloy containing dopant M!
ANION_SET = {'O', 'S', 'N', 'F', 'Cl', 'Br', 'I', 'P'}
# Wait: check both 'P' included and excluded as anion! What are all products in designs_lno.jsonl?
metal_hits_strict = []
metal_hits_with_phosphide = []
for sp, row in sorted(raw_axis_data['axis1_NCM'].items()):
    # parse dopant M from species
    c_sp = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', sp):
        c_sp[e] += int(n) if n else 1
    ms = [e for e in c_sp if e not in ('Li', 'P', 'S', 'Cl', 'O', 'N', 'F', 'Br', 'I')]
    if not ms:
        continue
    m = ms[0]
    prods = row.get('products') or row.get('product_phases') or {}
    # check keys of row
    if sp == 'Ag2O':
        print("  Sample row keys in designs_lno.jsonl:", list(row.keys()))
        print("  Ag2O row:", {k: row[k] for k in list(row.keys())[:15]})
    # inspect products
    rxn = row.get('reaction', '')
    pdict = row.get('products', {})
    # check if pdict is dict or list
    if isinstance(pdict, dict):
        items = list(pdict.items())
    elif isinstance(pdict, list):
        items = [(x.get('formula', str(x)), x) for x in pdict] if pdict and isinstance(pdict[0], dict) else [(x, 1) for x in pdict]
    else:
        items = []
    for pf, pval in items:
        pc = parse_frac_formula(pf)
        if m in pc:
            els = set(pc.keys())
            if els.isdisjoint({'O', 'S', 'N', 'F', 'Cl', 'Br', 'I'}):
                if 'P' not in els:
                    metal_hits_strict.append((sp, m, pf, pval, rxn))
                else:
                    metal_hits_with_phosphide.append((sp, m, pf, pval, rxn))

print(f"Metal/alloy (no O/S/N/F/Cl/Br/I/P) hits in 91 designs LNO_half: {len(metal_hits_strict)}")
for x in metal_hits_strict:
    print("  STRICT:", x[:4])
print(f"Phosphide/no-chalc-halide hits (has P, no O/S/N/F/Cl/Br/I) in 91 designs LNO_half: {len(metal_hits_with_phosphide)}")
for x in metal_hits_with_phosphide:
    print("  PHOSPHIDE:", x[:4])

# Also check what ncm_ro says about flags/metallic products!
print("\nncm_readout keys:", list(ncm_ro.keys()))
for k in ncm_ro:
    if any(w in k.lower() for w in ['flag', 'metal', '표시', '무리', '금속', 'risk']):
        print(f"  ncm_ro['{k}']:", json.dumps(ncm_ro[k], ensure_ascii=False)[:600])

# 3. Check 37 overlapping (M, q) with Bundle 2's Top 10 & Pareto Layer 1!
des = json.loads((ROOT / 'db/properties/space_htcs_designs.json').read_text(encoding='utf-8'))
b2_top10 = b2_closed['1_확정']['R10_약점_순위_상위_10 (leximin 순)']
b2_pareto1 = b2_closed['1_확정']['R13_선택 (무리 A 줄의 Pareto 층 1 · DFT 확인 후보 · 결론 아님)']
print("\nBundle 2 Pareto Layer 1:", b2_pareto1)
print("Bundle 2 Top 10:", b2_top10)

# Map each Top 10 / Pareto 1 design to space_htcs_designs.json!
for label, lst in [('Pareto Layer 1', b2_pareto1), ('Top 10', b2_top10)]:
    print(f"\nMapping {label} -> space_htcs_designs:")
    for sp in lst:
        hits = [d['id'] for d in des['designs'] if sp in d['in_91']]
        # also check element match
        c_sp = {e: int(n) if n else 1 for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', sp)}
        ms = [e for e in c_sp if e not in ('O','S','N','F','Cl','Br','I')]
        print(f"  {sp:8s} (M={ms}) -> in_91 exact match in HTCS: {hits}")

# Check Q10: Bundle 3C & K1 mentions in GW card!
card_txt = (ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json').read_text(encoding='utf-8')
print("\n=== REFERENCES TO CLOSED BUNDLES / K1 / 10-14 IN GW CARD ===")
for term in ['묶음 1', '묶음 2', '묶음_2', '3C', 'K1', 'α(T)', '10-14', 'H1', 'H2', 'bvlain', '재개', '91']:
    lns = [(i+1, ln.strip()) for i, ln in enumerate(card_txt.splitlines()) if term in ln]
    print(f"  '{term}': {len(lns)} lines")
    for lno, ln in lns[:5]:
        print(f"     L{lno}: {ln[:150]}")

(OUT_DIR / 'audit_4_closed_bundles_q10.json').write_text(json.dumps({
    'shape_repro': shape_repro,
    'metal_hits_strict': [list(x[:3]) for x in metal_hits_strict],
    'metal_hits_phosphide': [list(x[:3]) for x in metal_hits_with_phosphide],
}, ensure_ascii=False, indent=2), encoding='utf-8')
