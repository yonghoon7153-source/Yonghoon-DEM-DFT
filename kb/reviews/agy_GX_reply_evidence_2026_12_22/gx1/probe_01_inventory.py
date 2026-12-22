import json, hashlib, itertools, sys
from pathlib import Path
from collections import Counter
import numpy as np
from ase.io import read
from ase import units
from ase.build import make_supercell

ROOT = Path('/tmp/gx_review_3b889b39f')
card_path = ROOT / 'db/properties/space_htcs_estimand_2026_12_22.json'
designs_path = ROOT / 'db/properties/space_htcs_designs.json'
dec_path = ROOT / 'db/governance/decisions.json'
htcs_path = ROOT / 'tools/space/htcs_designs.py'
cif_path = ROOT / 'db/structures/comp1_V0_k444.cif'

def sha256(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

print('=== FILE SHA256 ===')
for name, p in [('card', card_path), ('designs', designs_path), ('htcs_designs.py', htcs_path), ('cif', cif_path)]:
    print(f'{name}: {sha256(p)}')

dups_found = []
def dup_hook(pairs):
    seen = set()
    d = {}
    for k, v in pairs:
        if k in seen:
            dups_found.append(k)
        seen.add(k)
        d[k] = v
    return d

card = json.loads(card_path.read_text(encoding='utf-8'), object_pairs_hook=dup_hook)
designs = json.loads(designs_path.read_text(encoding='utf-8'), object_pairs_hook=dup_hook)
print('Duplicate JSON keys in card/designs:', dups_found)

decs = json.loads(dec_path.read_text(encoding='utf-8'))['decisions']
d_ent = [x for x in decs if x.get('id') == 'D-2026-12-22-space-htcs-solubility-map'][0]
print('\n=== FULL DECISION ENTRY ===')
print(json.dumps(d_ent, ensure_ascii=False, indent=2))

mc = card['machine (도구가 읽는 칸)']
ids = {d['id']: d for d in designs['designs']}
cls = {c['id']: c['class'] for c in mc['controls']}

print('\n=== CONTROLS BREAKDOWN ===')
by_cls = {}
for c in mc['controls']:
    d = ids[c['id']]
    by_cls.setdefault(c['class'], []).append((c['id'], d['q'], len(d['cells']), d['shortlist_ok'], d['order_group'], d['flags']))
for k, rows in by_cls.items():
    print(f'  {k} ({len(rows)} ids, {sum(r[2] for r in rows)} cells): {rows}')

SAMPLED = {('Li', 3), ('Li', 4), ('P', 3), ('P', 7)}
sampled_ctl_cells = []
for c in mc['controls']:
    if c['class'] in ('녹음', '거의 안 녹음'):
        d = ids[c['id']]
        for cell in d['cells']:
            if (cell['site'], d['q']) in SAMPLED:
                sampled_ctl_cells.append(f"{c['id']}@{cell['site']}")
print(f'\nSampled judgment control cells ({len(sampled_ctl_cells)}): {sampled_ctl_cells}')

pool = [d for d in designs['designs'] if d['shortlist_ok'] and cls.get(d['id']) not in ('녹음', '거의 안 녹음', '기록만')]
print(f'\nPick-eligible pool: {len(pool)} rows, {sum(len(d["cells"]) for d in pool)} cells')
by_q_pool = {}
for d in pool:
    by_q_pool.setdefault(d['q'], []).append((d['id'], len(d['cells']), d['order_group'], cls.get(d['id']), d['flags']))
for q, rows in sorted(by_q_pool.items()):
    print(f'  q={q} ({len(rows)} ids, {sum(r[1] for r in rows)} cells): {rows}')

m_to_ids_all = {}
for d in designs['designs']:
    m_to_ids_all.setdefault(d['M'], []).append((d['id'], d['shortlist_ok'], cls.get(d['id'])))
print('\nMulti-q elements in 76:', {m: v for m, v in m_to_ids_all.items() if len(v) > 1})
m_to_ids_pool = {}
for d in pool:
    m_to_ids_pool.setdefault(d['M'], []).append(d['id'])
print('Multi-q elements in 27 pool:', {m: v for m, v in m_to_ids_pool.items() if len(v) > 1})

ctl_and_note = {c['id'] for c in mc['controls'] if c['class'] in ('녹음', '거의 안 녹음', '기록만')}
stage3_designs = [d for d in designs['designs'] if d['id'] not in ctl_and_note]
stage3_first = [d for d in stage3_designs if d['shortlist_ok']]
stage3_rest = [d for d in stage3_designs if not d['shortlist_ok']]
print(f'\nStage 3 total: {len(stage3_designs)} rows, {sum(len(d["cells"]) for d in stage3_designs)} cells')
print(f'  Stage 3 first: {len(stage3_first)} rows, {sum(len(d["cells"]) for d in stage3_first)} cells')
print(f'  Stage 3 rest: {len(stage3_rest)} rows, {sum(len(d["cells"]) for d in stage3_rest)} cells')
print('  Any ctl/note with shortlist_ok=False:', [(k, ids[k]['shortlist_ok']) for k in ctl_and_note if not ids[k]['shortlist_ok']])

new39 = [d for d in designs['designs'] if not d['in_91']]
new_ok = [d for d in new39 if d['shortlist_ok']]
print(f'\nNew (not in 91): {len(new39)} rows; shortlist_ok: {len(new_ok)} -> {[(d["id"], d["flags"]) for d in new_ok]}')
known37 = [d for d in designs['designs'] if d['in_91']]
known_ok = [d for d in known37 if d['shortlist_ok']]
print(f'Known (in 91): {len(known37)} rows; shortlist_ok: {len(known_ok)}')

f4_in_ok = [d['id'] for d in designs['designs'] if d['shortlist_ok'] and '4f' in d['flags']]
print('4f remaining in shortlist_ok:', f4_in_ok)
f4_in_pool = [d['id'] for d in pool if '4f' in d['flags']]
print('4f remaining in 27 pool:', f4_in_pool)

# Check prose §2-3 vs machine.controls
prose_ctr = card['2-3_대조_라벨 (실험 · 라벨 논문 다섯을 읽고 다시 냄 12-22 · 첫 UMA 값 전에 봉인)']['라벨']
print('\n=== PROSE §2-3 VS MACHINE.CONTROLS DIFF ===')
p_map = {r['id']: r for r in prose_ctr}
m_map = {r['id']: r for r in mc['controls']}
print('ID order identical?', [r['id'] for r in prose_ctr] == [r['id'] for r in mc['controls']])
for cid in p_map:
    pr, mr = p_map[cid], m_map[cid]
    diffs = []
    if pr['라벨'] != mr['class']: diffs.append(f"class: {pr['라벨']} vs {mr['class']}")
    if mr['class'] != '기록만':
        if pr['단상 최대 x'] != mr.get('x_single_max'): diffs.append(f"x_s: {pr['단상 최대 x']} vs {mr.get('x_single_max')}")
        if pr['둘째 상 최소 x'] != mr.get('x_second_min'): diffs.append(f"x_2: {pr['둘째 상 최소 x']} vs {mr.get('x_second_min')}")
    if pr.get('약함 · 까닭') != (mr.get('약함') or mr.get('why')):
        diffs.append(f"weak/why: {pr.get('약함 · 까닭')} vs {mr.get('약함') or mr.get('why')}")
    m_digests = ([mr['digest']] if mr.get('digest') else []) + [a['digest'] for a in mr.get('also', [])]
    p_digests = [Path(x).name for x in pr['근거']]
    if set(m_digests) != set(p_digests):
        diffs.append(f'digests: prose {p_digests} vs machine {m_digests}')
    if diffs:
        print(f'  DIFF {cid}: {diffs}')

# Check G5 supercell symmetry and geometry
print('\n=== G5 SUPERCELL & SYMMETRY CHECK ===')
h2 = read(str(cif_path))
print('H2 cellpar:', h2.cell.cellpar(), 'natoms:', len(h2))
P = np.array([[1, 1, 0], [0, 1, 1], [1, 0, 1]])
sc = make_supercell(h2, P)
print('G5 cell vectors:\n', sc.cell.array)
print('G5 cellpar:', sc.cell.cellpar(), 'natoms:', len(sc), 'vol ratio:', sc.get_volume() / h2.get_volume())

# Nearest lattice image distance in G5
lat = sc.cell.array
dists = sorted({round(float(np.linalg.norm(np.array(n) @ lat)), 6) for n in itertools.product(range(-2, 3), repeat=3) if any(n)})
print('G5 shortest M-M image distances (A):', dists[:5])

# Check subcell cosets of Z^3 / P Z^3
# Lattice vectors of P are rows: (1,1,0), (0,1,1), (1,0,1) -> parity x+y+z is EVEN!
# So Z^3 / P Z^3 has 2 cosets: even parity (0,0,0) and odd parity (1,0,0) == (0,1,0) == (0,0,1)!
P_inv = np.linalg.inv(P)
for shift in [(0,0,0), (1,0,0), (0,1,0), (0,0,1), (1,1,1)]:
    frac = np.array(shift) @ P_inv
    print(f'  shift {shift} in G5 frac = {frac}, mod 1 = {np.round(frac % 1, 6)}')

# Check spglib symmetry of H2 and G5 supercell
try:
    import spglib
    for name, at in [('H2 (52)', h2), ('G5 FCC (104)', sc)]:
        cell = (at.cell.array, at.get_scaled_positions(), at.get_atomic_numbers())
        ds = spglib.get_symmetry_dataset(cell, symprec=1e-2)
        print(f'  spglib {name}: sg={ds["international"]} (#{ds["number"]}), n_ops={len(ds["rotations"])}, pointgroup={ds["pointgroup"]}')
        # Check symprec=0.2 (card tolerance)
        ds2 = spglib.get_symmetry_dataset(cell, symprec=0.2)
        print(f'  spglib {name} (symprec=0.2): sg={ds2["international"]} (#{ds2["number"]}), n_ops={len(ds2["rotations"])}, pointgroup={ds2["pointgroup"]}')
except Exception as e:
    print('  spglib error:', e)

# Also check if G5 preserves all 16 H2 symmetry ops under exact supercell transform
# Wait: does P = [[1,1,0],[0,1,1],[1,0,1]] stay invariant under ALL cubic signed permutations?
# Let R be any 3x3 signed permutation matrix. For R to map P-lattice to itself, P R P^-1 must be integer!
# Since P-lattice = {v in Z^3 : sum(v) is even}, ANY signed permutation preserves parity of sum(v)!
# So EVERY signed permutation preserves P-lattice!! Let's verify explicitly:
all_int = True
for perm in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        R = np.zeros((3, 3))
        for i, j in enumerate(perm): R[i, j] = sg[i]
        M = P @ R @ P_inv
        if not np.allclose(M, np.round(M)):
            all_int = False
print('Does FCC P preserve ALL 48 cubic signed-permutation operations (hence ALL Imm2 ops)?', all_int)

# Check ASE friction conversion
print('\n=== ASE FRICTION CONVERSION ===')
ase_time_fs = 1.0 / units.fs
fric_ase = 0.02
fric_inv_fs = fric_ase / ase_time_fs
fric_inv_ps = fric_inv_fs * 1000.0
print(f'1 ASE time unit = {ase_time_fs:.6f} fs; friction=0.02 ASE = {fric_inv_fs:.6f} fs^-1 = {fric_inv_ps:.4f} ps^-1')

# Check 10-14 demo readout & local MP phases for Li6PS5Cl / Ag6PS5Cl / Cu6PS5Cl
demo_p = ROOT / 'db/properties/cascade_dissolution_energy_demo_readout_2026_10_14.json'
if demo_p.exists():
    demo = json.loads(demo_p.read_text(encoding='utf-8'))
    print('\n=== 10-14 DEMO KEYS ===', list(demo.keys())[:15])
    # Search for Li6PS5Cl or mp-985592 in db/
hits = []
for p in (ROOT / 'db').rglob('*.json'):
    if 'codex' in p.name.lower() or 'claude' in p.name.lower():
        continue
    try:
        txt = p.read_text(encoding='utf-8')
        for kw in ('mp-985592', 'Ag6PS5Cl', 'Cu6PS5Cl', 'Li6PS5Cl'):
            if kw in txt and ('energy_above_hull' in txt or 'e_above_hull' in txt or 'hull' in txt):
                hits.append((str(p.relative_to(ROOT)), kw))
    except Exception:
        pass
print('\nLocal JSONs mentioning Li6PS5Cl/Ag6PS5Cl/Cu6PS5Cl + hull:', hits[:30])
