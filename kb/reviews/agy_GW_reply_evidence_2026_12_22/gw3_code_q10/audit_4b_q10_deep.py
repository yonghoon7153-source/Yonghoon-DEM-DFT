import json, re, math
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path('/tmp/gw_review_cd0a03148')
OUT_DIR = Path('/tmp/gw_probe_3')

def parse_rxn_products(rxn_str):
    if '->' not in rxn_str:
        return []
    rhs = rxn_str.split('->', 1)[1].strip()
    out = []
    for term in rhs.split('+'):
        term = term.strip()
        m = re.match(r'^([\d.eE+-]+)\s+([A-Za-z0-9()]+)$', term)
        if m:
            coeff, form = float(m.group(1)), m.group(2)
        else:
            coeff, form = 1.0, term
        c = Counter()
        for e, n in re.findall(r'([A-Z][a-z]?)([\d.]*)', form):
            c[e] += float(n) if n else 1.0
        out.append((coeff, form, dict(c)))
    return out

def parse_sp_metal(sp):
    c = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)(\d*)', sp):
        c[e] += int(n) if n else 1
    ms = [e for e in c if e not in ('Li', 'P', 'S', 'Cl', 'O', 'N', 'F', 'Br', 'I')]
    return ms[0] if ms else None

ANIONS_NON_P = {'O', 'S', 'N', 'F', 'Cl', 'Br', 'I'}
ANIONS_WITH_P = ANIONS_NON_P | {'P'}

for label, path, cath in [
    ('axis1_LNO_half', ROOT / 'db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl', 'LNO_half'),
    ('axis3_Li', ROOT / 'db/raw/cascade_axis_li_2026_11_04/designs_li.jsonl', 'Li'),
]:
    rows = [json.loads(l) for l in path.read_text(encoding='utf-8').splitlines() if l.strip()]
    rows = [r for r in rows if r.get('cathode') == cath and 'dE_eV_per_atom' in r]
    metal_hits = []
    phosphide_hits = []
    for r in rows:
        sp = r['species']
        m = parse_sp_metal(sp)
        if not m: continue
        prods = parse_rxn_products(r.get('reaction', ''))
        tot_m = sum(coeff * pc.get(m, 0.0) for coeff, _, pc in prods)
        met_m = 0.0
        met_phases = []
        phos_m = 0.0
        phos_phases = []
        for coeff, form, pc in prods:
            if m in pc:
                els = set(pc.keys())
                if els.isdisjoint(ANIONS_WITH_P):
                    met_m += coeff * pc[m]
                    met_phases.append((form, coeff))
                elif els.isdisjoint(ANIONS_NON_P):
                    phos_m += coeff * pc[m]
                    phos_phases.append((form, coeff))
        if tot_m > 0 and met_m / tot_m >= 0.01:
            metal_hits.append((sp, m, round(met_m / tot_m, 4), met_phases, r['reaction']))
        if tot_m > 0 and phos_m / tot_m >= 0.01:
            phosphide_hits.append((sp, m, round(phos_m / tot_m, 4), phos_phases))
    print(f"\n=== {label} (n={len(rows)}) ===")
    print(f"Metal/alloy (no O/S/N/F/Cl/Br/I/P, >=1% M): {len(metal_hits)}")
    for x in metal_hits:
        print(f"  {x[0]:8s} ({x[1]}): frac={x[2]} phases={x[3]}")
        if label == 'axis1_LNO_half':
            print(f"     rxn: {x[4]}")
    print(f"Phosphide/M-P-Li (no O/S/N/F/Cl/Br/I, has P, >=1% M): {len(phosphide_hits)}")
    for x in phosphide_hits:
        print(f"  {x[0]:8s} ({x[1]}): frac={x[2]} phases={x[3]}")

# Check what cascade_axis_ncm_readout_2026_11_04.json recorded for risk flags / metallic products!
ncm_ro = json.loads((ROOT / 'db/properties/cascade_axis_ncm_readout_2026_11_04.json').read_text(encoding='utf-8'))
print("\n=== NCM READOUT SUMMARY & METAL FLAGS ===")
print(json.dumps(ncm_ro.get('summary', {}), ensure_ascii=False, indent=2)[:2000])
# Check rows with metallic dopant product in ncm_ro
rows_ro = ncm_ro.get('rows', [])
if isinstance(rows_ro, list) and rows_ro:
    print("Sample ncm_ro row keys:", list(rows_ro[0].keys()))
    flagged = [r for r in rows_ro if any(v for k, v in r.items() if 'metal' in k.lower() or 'flag' in k.lower() or 'F' == k or 'risk' in k.lower())]
    print(f"Rows with metal/flag/risk truthy ({len(flagged)}):")
    for r in flagged[:20]:
        print(" ", r.get('species'), {k: r[k] for k in r if any(w in k.lower() for w in ['flag','metal','group','gap','dopant_prod','risk','class','band'])})

# Check non-singleton shape groups in axis 1 and axis 3!
print("\n=== NON-SINGLETON SHAPE GROUPS IN AXIS 1 (NCM) ===")
hp = ROOT / 'db/raw/cascade_axis_ncm_v2_2026_11_04/host.jsonl'
dp = ROOT / 'db/raw/cascade_axis_ncm_v2_2026_11_04/designs_lno.jsonl'
h_val = [json.loads(l) for l in hp.read_text(encoding='utf-8').splitlines() if l.strip()][0]['dE_eV_per_atom']
d_rows = [json.loads(l) for l in dp.read_text(encoding='utf-8').splitlines() if l.strip() and json.loads(l).get('cathode')=='LNO_half']
def parse_frac(f):
    c = Counter()
    for e, n in re.findall(r'([A-Z][a-z]?)([\d.]*)', f):
        c[e] += float(n) if n else 1.0
    return dict(c)
def skey(f):
    c = parse_frac(f)
    m = sum(v for e, v in c.items() if e not in ANIONS_NON_P and e not in ('Li', 'P'))
    other = tuple(sorted((e, v) for e, v in c.items() if e in ('O', 'N', 'F', 'Br', 'I')))
    return (c.get('Li',0), c.get('P',0), c.get('S',0), c.get('Cl',0), m, other)
by_sh = defaultdict(list)
for r in d_rows:
    by_sh[skey(r['formula'])].append((r['species'], (r['dE_eV_per_atom'] - h_val)*1000.0, r['reaction']))
multi = sorted([(k, vs) for k, vs in by_sh.items() if len(vs) > 1], key=lambda x: -len(x[1]))
print(f"Total shapes={len(by_sh)}, singletons={sum(len(v)==1 for v in by_sh.values())}, multi={len(multi)}")
for k, vs in multi:
    vals = [x[1] for x in vs]
    sd = math.sqrt(sum((v - sum(vals)/len(vals))**2 for v in vals)/(len(vals)-1))
    print(f"  n={len(vs):2d} range=[{min(vals):+6.1f}, {max(vals):+6.1f}] sd={sd:5.2f} shape={k} -> {[x[0] for x in sorted(vs)]}")
# Print exact reactions for AlCl3, AlF3, AlI3 to see why spread is 0.0000!
print("\n=== WHY HALIDE SPREAD IS 0.0000 (AlCl3 vs AlF3 vs AlI3) ===")
for sp in ('AlCl3', 'AlF3', 'AlI3', 'CaCl2', 'CaF2', 'CaBr2', 'CaS'):
    r = [x for x in d_rows if x['species'] == sp][0]
    print(f"  {sp:6s} formula={r['formula']:22s} dE={r['dE_eV_per_atom']:.6f} rxn={r['reaction']}")
