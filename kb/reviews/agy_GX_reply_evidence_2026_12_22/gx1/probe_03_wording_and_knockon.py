import json, re, itertools
from pathlib import Path
import numpy as np
from ase.io import read
from ase.build import make_supercell

ROOT = Path('/tmp/gx_review_3b889b39f')
card_path = ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json'
card_lines = card_path.read_text(encoding='utf-8').splitlines()
card = json.loads(card_path.read_text(encoding='utf-8'))
mc = card['machine (도구가 읽는 칸)']

print('=== 1. QUOTE CONTEXT AUDIT IN LITDB/PAPERS ===')
for c in mc['controls']:
    cid = c['id']
    entries = ([c] if c.get('digest') else []) + c.get('also', [])
    for idx, e in enumerate(entries):
        p = ROOT / 'litdb/papers' / e['digest']
        txt = p.read_text(encoding='utf-8')
        q = e['quote']
        cnt = txt.count(q)
        # find line number
        lno = None
        ctx = ''
        for li, ln in enumerate(txt.splitlines(), 1):
            if q in ln:
                lno = li
                ctx = ln.strip()
                break
        print(f'  {cid} [{idx}] ({c["class"]}) {e["digest"]}:L{lno} (count={cnt}, len={len(q)}):')
        print(f'    quote: «{q}»')
        print(f'    line : {ctx[:180]}')

print('\n=== 2. WORDING SCAN FOR OVERCLAIM TERMS IN CARD ===')
# Find every line in card outside machine (L1..584) containing solubility/lattice/grade terms
terms = ['녹는', '안 녹', '들어가', '들어간', '고용', '격자', '단상', '둘째 상', '용해', '성공', '실패', '호스트', 'Ca', 'Cu', 'Ga', 'Zn', 'In', 'W6', '13', '9 개', '48', '39', '27', '43', '61', '104', '15', '30', '31', '12', '7']
print('--- Overclaim / grade-name wording lines (L1..584) ---')
over_re = re.compile(r'(녹는|안 녹|녹음|들어가|들어간|고용|격자에|단상|둘째 상)')
for i, ln in enumerate(card_lines[:584], 1):
    if over_re.search(ln):
        print(f'  L{i:3d}: {ln.strip()[:200]}')

print('\n=== 3. STALE NUMBER / REVISION-1 LEFTOVER SCAN ===')
# Check specific potentially stale patterns
stale_re = re.compile(r'(13 개|48|0\.009|166320|1501|W6|Ca 를|속도.*Ca|24 개|3/24|6 개|11 개|12 개|43|61|104|27|15|30|31|9 개|5 대 5|4 대 6|3 대 8|질문을 좁|갈래|대조 10|원소 10|셀 5|다섯)')
for i, ln in enumerate(card_lines[:584], 1):
    if stale_re.search(ln):
        print(f'  L{i:3d}: {ln.strip()[:200]}')

print('\n=== 4. EXACT SYMMETRY CHECK ON 104-ATOM G5 SUPERCELL ===')
h2 = read(str(ROOT / 'db/structures/comp1_V0_k444.cif'))
P = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 1]])
sc = make_supercell(h2, P)

def count_ops_cartesian(atoms, tol=0.2):
    cell = atoms.cell.array
    inv = np.linalg.inv(cell)
    sy = np.array(atoms.get_chemical_symbols())
    pos = atoms.get_positions()
    fr = atoms.get_scaled_positions() % 1.0
    by = {e: fr[sy == e] for e in ('Li', 'P', 'S', 'Cl')}
    def dist(f, others):
        d = others - f
        return np.linalg.norm((d - np.round(d)) @ cell, axis=1)
    def ok_map(R_frac, t_frac, x):
        for y in (x @ R_frac.T + t_frac) % 1.0:
            if dist(y, x).min() > tol:
                return False
        return True
    # Try all 48 cubic Cartesian point-group ops R_cart; convert to frac: R_frac = inv.T @ R_cart @ cell.T ?
    # Wait: x_cart = x_frac @ cell -> x_cart' = x_cart @ R_cart.T = x_frac @ cell @ R_cart.T -> x_frac' = x_frac @ (cell @ R_cart.T @ inv)
    # So R_frac.T = cell @ R_cart.T @ inv => R_frac = inv.T @ R_cart @ cell.T
    ops = []
    pg_rots = []
    for perm in itertools.permutations(range(3)):
        for sg in itertools.product((1, -1), repeat=3):
            R_cart = np.zeros((3, 3))
            for i, j in enumerate(perm): R_cart[i, j] = sg[i]
            R_frac = inv.T @ R_cart @ cell.T
            if not np.allclose(R_frac, np.round(R_frac), atol=1e-6):
                continue
            R_frac = np.round(R_frac)
            for c in by['Cl']:
                t_frac = (c - R_frac @ by['Cl'][0]) % 1.0
                if all(ok_map(R_frac, t_frac, by[e]) for e in ('Cl', 'P', 'S', 'Li')):
                    ops.append((R_cart, t_frac))
                    if not any(np.allclose(R_cart, r) for r in pg_rots):
                        pg_rots.append(R_cart)
    return len(ops), len(pg_rots), [np.diag(r).tolist() if np.allclose(r, np.diag(np.diag(r))) else r.tolist() for r in pg_rots]

n_h2, pg_h2, rots_h2 = count_ops_cartesian(h2)
n_sc, pg_sc, rots_sc = count_ops_cartesian(sc)
# Compare against 2x1x1 and 1x2x1 for reference
sc_211 = make_supercell(h2, np.diag([2, 1, 1]))
sc_121 = make_supercell(h2, np.diag([1, 2, 1]))
n_211, pg_211, _ = count_ops_cartesian(sc_211)
n_121, pg_121, _ = count_ops_cartesian(sc_121)
print(f'H2 (52 atoms):        n_ops={n_h2}, pg_order={pg_h2}, pg_rots={rots_h2}')
print(f'G5 FCC (104 atoms):   n_ops={n_sc}, pg_order={pg_sc}, pg_rots={rots_sc}')
print(f'2x1x1 (104 atoms):    n_ops={n_211}, pg_order={pg_211}')
print(f'1x2x1 (104 atoms):    n_ops={n_121}, pg_order={pg_121}')
# Also check polar x-shift in H2 and G5 (does Imm2 remain intact with 2x centering translations?)
print(f'G5 ops == 2 * H2 ops (exact Imm2 + 2-subcell centering)? {n_sc == 2 * n_h2 and pg_sc == pg_h2}')

print('\n=== 5. CHECK 10-14 DEMO AND LOCAL MP SHELLS FOR Li6PS5Cl / Ag6PS5Cl / Cu6PS5Cl ===')
demo = json.loads((ROOT / 'db/properties/cascade_dissolution_energy_demo_readout_2026_10_14.json').read_text(encoding='utf-8'))
print('10-14 demo:', json.dumps(demo, ensure_ascii=False, indent=2)[:2500])

for p in sorted((ROOT / 'db').rglob('*manifest_shell*.json')):
    print('\nFound local shell manifest:', p.relative_to(ROOT))
    m = json.loads(p.read_text(encoding='utf-8'))
    print('  keys:', list(m.keys()))
    # Check total structs and any argyrodite/large/multi-polymorph phases
    if 'chemsys' in m:
        all_docs = []
        for cs, docs in m['chemsys'].items():
            if isinstance(docs, list):
                all_docs.extend(docs)
        print(f'  chemsys count={len(m["chemsys"])}, total entries={len(all_docs)}')
        by_id = {d['material_id']: d for d in all_docs if isinstance(d, dict) and 'material_id' in d}
        print(f'  unique material_ids={len(by_id)}')
        big_sites = sorted([(d.get('nsites',0), d.get('formula_pretty'), d.get('material_id'), d.get('energy_above_hull')) for d in by_id.values() if (d.get('nsites') or 0) >= 80], reverse=True)
        print(f'  nsites >= 80 ({len(big_sites)}): {big_sites[:10]}')
        argy = [d for d in by_id.values() if d.get('formula_pretty') in ('Li6PS5Cl', 'Ag6PS5Cl', 'Cu6PS5Cl', 'Li7PS6', 'Li10GeP2S12', 'Li10SiP2S12', 'Li10SnP2S12')]
        print(f'  argyrodite/LGPS hits: {[(d.get("material_id"), d.get("formula_pretty"), d.get("energy_above_hull"), d.get("theoretical"), d.get("reason")) for d in argy]}')
