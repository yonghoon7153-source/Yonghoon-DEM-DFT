import json, sys
from pathlib import Path
from math import comb
from fractions import Fraction

ROOT = Path('/tmp/gx_review_3b889b39f')
sys.path.insert(0, str(ROOT / 'tools/space'))
import htcs_designs as hd

card = hd.read_json(hd.CARD)
mc = card[hd.MACHINE]
dz = hd.build(hd.read_json(hd.S6), hd.read_json(hd.OXI))['designs']
ids = {d['id']: d for d in dz}
m_all = {k: d['M'] for k, d in ids.items()}
q_all = {k: d['q'] for k, d in ids.items()}
cls0 = {c['id']: c['class'] for c in mc['controls']}

print('=== 1. VERIFY ALL PROSE PROBABILITIES IN §2-3 ===')
def check_scenario(name, cls_mod):
    t = hd.g4_table(cls_mod, m_all, q_all)
    p = Fraction(*t['p_joint'])
    p_u = Fraction(*t['p_pairs_only'])
    print(f'  {name}: {t["n_good"]}v{t["n_poor"]}, u_max={t["u_max"]}, same_q={len(t["same_q_pairs"])}, heavy={len(t["heavy_pairs"])}, p_pairs={t["p_pairs_only"]}={float(p_u):.4f}, p_joint={t["p_joint"]}={float(p):.5f}')

check_scenario('Current Rev 2 (5v5)', cls0)
c_noweak = {k: v for k, v in cls0.items() if k not in ('Mg2', 'Nd3', 'Sb5')}
check_scenario('L348 Drop weak Mg/Nd/Sb (4v3)', c_noweak)
c_ysb = {k: v for k, v in cls0.items() if k not in ('La3', 'Nd3', 'Ta5')}
check_scenario('L358 Only Y/Sb in POOR (5v2)', c_ysb)
c_ga_poor = dict(cls0, Ga3=hd.POOR)
check_scenario('L359 Ga3=POOR (5v6)', c_ga_poor)
c_ca_open = dict(cls0, Ca2=hd.OPEN)
check_scenario('L359 Ca2=OPEN (4v5)', c_ca_open)
c_monly = dict(cls0, Zn2=hd.GOOD, Ga3=hd.GOOD, Si4=hd.OPEN)
check_scenario('L364 M-only priority Zn/Ga=GOOD, Si=OPEN (6v5)', c_monly)

print('\n=== 2. VERIFY §3 L448 MISS PROBABILITIES (0.03, 0.21, 0.71, 0.96) ===')
# Stratified sampling: 20 from near (N_near) + 20 from far (N_tot - N_near), 2 independent batches
# P(both batches miss all 3) = P(1 batch misses all 3)^2
for name, n_tot, n_near in [('Li3', 386, 44), ('Li4', 2672, 87), ('P3', 106, 34), ('P7', 79, 21)]:
    n_far = n_tot - n_near
    p1_near = comb(n_near - 3, 20) / comb(n_near, 20)
    p1_far  = comb(n_far - 3, 20) / comb(n_far, 20)
    print(f'  {name} (tot={n_tot}, near={n_near}, far={n_far}): near_1b={p1_near:.4f}, near_2b={p1_near**2:.4f} | far_1b={p1_far:.4f}, far_2b={p1_far**2:.4f}')

print('\n=== 3. VERIFY G7 14 ROWS -> 12 COMPOSITIONS ===')
axes = hd.shape(ROOT)
# load formulas
v1, f1 = hd.load_axis(hd.SHAPE_SRC['①'], ROOT)
exact14 = axes['①']['똑같은_셀']
comps = {s: tuple(sorted(hd.frac_formula(f1[s]).items())) for s in exact14}
by_comp = {}
for s, c in comps.items():
    by_comp.setdefault(c, []).append(s)
print(f'  14 rows -> {len(by_comp)} unique compositions; duplicates: {[v for v in by_comp.values() if len(v)>1]}')

print('\n=== 4. INSPECT lpscl_li2s_hull_layer0_2026_09_11.json ===')
p_hull = ROOT / 'db/properties/lpscl_li2s_hull_layer0_2026_09_11.json'
if p_hull.exists():
    print(p_hull.read_text(encoding='utf-8')[:3500])

print('\n=== 5. INSPECT li2s_stage0 structures_summary_shell.json ===')
p_sum = ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/structures_summary_shell.json'
if p_sum.exists():
    s = json.loads(p_sum.read_text(encoding='utf-8'))
    print('  type:', type(s), 'len:', len(s))
    if isinstance(s, list):
        print('  sample[0]:', s[0])
        within = [d for d in s if d.get('reason') == 'within_window']
        obs_out = [d for d in s if d.get('reason') == 'lowest_observed']
        print(f'  total={len(s)}, within_window={len(within)}, lowest_observed={len(obs_out)}')
        ns = sorted([d.get('nsites', 0) for d in within], reverse=True)
        print(f'  within_window nsites>=100: {sum(x>=100 for x in ns)}, max={ns[0]}, top10={[(d.get("nsites"), d.get("formula_pretty"), d.get("material_id"), round(d.get("energy_above_hull",0),4)) for d in sorted(within, key=lambda x: -(x.get("nsites") or 0))[:10]]}')
        from collections import Counter
        fc = Counter(d.get('formula_pretty') for d in within)
        print('  within_window top formulas by polymorph count:', fc.most_common(10))

print('\n=== 6. CHECK In3 IN POOL & ORDER_GROUP ===')
for cid in ('Zn2', 'Ga3', 'In3', 'Cu1', 'Ge4', 'Ca2', 'Al3', 'Si4'):
    d = ids[cid]
    print(f'  {cid}: class={cls0.get(cid)}, shortlist_ok={d["shortlist_ok"]}, order_group={d["order_group"]}, in_91={d["in_91"]}, cells={[c["site"] for c in d["cells"]]}')

print('\n=== 7. CHECK G4 WEAK-LABEL SENSITIVITY & SIMPLE RULERS ON ALL SCENARIOS ===')
for name, cls_mod in [('Rev2 (5v5)', cls0), ('Drop weak (4v3)', c_noweak), ('Ga=POOR (5v6)', c_ga_poor), ('Ca=OPEN (4v5)', c_ca_open)]:
    t = hd.g4_table(cls_mod, m_all, q_all)
    print(f'  {name}: u_charge_gap={t["u_charge_gap"]}, u_best_q={t["u_best_charge_only"]}, u_Z={t["u_Z"]}, rulers={t["simple_rulers"]}')

print('\n=== 8. CHECK L581 / L347 / L93 / L109 / L117 / L429 / L464 / L538 NUMBERS ===')
# Verify G5 cell count: Ag1(1) + Si4(2) + Y3(2) = 5 doped cells + 1 host = 6 cells (104 atoms) -> 12 batch-equivalents
g5_ids = ['Ag1', 'Si4', 'Y3']
print('  G5 doped cells:', sum(len(ids[k]['cells']) for k in g5_ids), [(k, len(ids[k]['cells'])) for k in g5_ids])
# Verify 1-batch vs 2-batch seed mention in card
card_txt = (ROOT / hd.CARD).read_text(encoding='utf-8')
for kw in ['20261222', '20261223', '묶음 시드', '시드', '한쪽 반', '40 가지', '45 가지']:
    hits = [f'L{i}' for i, ln in enumerate(card_txt.splitlines(), 1) if kw in ln]
    print(f'  keyword "{kw}": {hits}')
