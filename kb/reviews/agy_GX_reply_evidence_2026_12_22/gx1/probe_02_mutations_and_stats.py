import json, sys, copy, tempfile
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.optimize import linprog

ROOT = Path('/tmp/gx_review_3b889b39f')
sys.path.insert(0, str(ROOT / 'tools/space'))
import htcs_designs as hd

card = hd.read_json(hd.CARD)
designs = hd.read_json(hd.OUT)
s6 = hd.read_json(hd.S6)
oxi = hd.read_json(hd.OXI)
rebuilt = hd.build(s6, oxi)
decs = hd.read_json(hd.DECISIONS)['decisions']
mc_orig = card[hd.MACHINE]

print('=== 1. MUTATION PROBES AGAINST htcs_designs.py check() ===')
def run_mut(name, fn):
    c = copy.deepcopy(card)
    d = copy.deepcopy(designs)
    fn(c, d)
    try:
        res = hd.check(c, d, rebuilt, root=ROOT, digests=hd.DIGESTS)
        print(f'  [{ "PASS(HOLE!)" if not res else "CAUGHT" }] {name}: {res[:3]}')
    except Exception as e:
        print(f'  [CRASH!] {name}: {type(e).__name__}: {e}')

# Test holes
run_mut('baseline clean', lambda c, d: None)
run_mut('mutate designs.inputs sha256', lambda c, d: d['inputs'].update({hd.S6: '0'*64}))
run_mut('mutate designs.host_cell', lambda c, d: d['host_cell'].update({'Li': 99}))
run_mut('mutate designs.mp_database_version', lambda c, d: d.update({'mp_database_version': '1999.01.01'}))
run_mut('mutate prose §2-3 Ag1 class to 거의 안 녹음', lambda c, d: c['2-3_대조_라벨 (실험 · 라벨 논문 다섯을 읽고 다시 냄 12-22 · 첫 UMA 값 전에 봉인)']['라벨'][0].update({'라벨': '거의 안 녹음'}))
run_mut('mutate prose §4 G4 u_max to 20', lambda c, d: c['4_검증_게이트 (결과 전)']['G4_도구_시험'].update({'(가)': '뒤집힌 짝 20 이하'}))
run_mut('mutate prose §8 caps to 9999', lambda c, d: c['8_비용과_순서'].update({'⚠_상한과의_차이': '상한 9999'}))
run_mut('mutate card results_seen=True', lambda c, d: c.update({'results_seen': True}))
run_mut('mutate card citable=True', lambda c, d: c.update({'citable': True}))
run_mut('quote="0" (1-char trivial quote on Ag1)', lambda c, d: c[hd.MACHINE]['controls'][0].update({'quote': '0'}))
run_mut('quote=" " (whitespace quote on Ag1)', lambda c, d: c[hd.MACHINE]['controls'][0].update({'quote': ' '}))
run_mut('duplicate identical quote in also', lambda c, d: c[hd.MACHINE]['controls'][0].update({'also': [{'digest': c[hd.MACHINE]['controls'][0]['digest'], 'quote': c[hd.MACHINE]['controls'][0]['quote']}]}))
run_mut('also = "bad_type" (string instead of list)', lambda c, d: c[hd.MACHINE]['controls'][0].update({'also': 'oops'}))
run_mut('NOTE row with x_single_max=0.99 (unvalidated)', lambda c, d: c[hd.MACHINE]['controls'][13].update({'x_single_max': 0.99, 'x_second_min': None}))
run_mut('x_single_max=0.2, x_second_min=0.2 (both equal > 0.1, Si4 actual!)', lambda c, d: None)
run_mut('x_single_max=True (boolean masquerading as float>0.1!)', lambda c, d: c[hd.MACHINE]['controls'][0].update({'x_single_max': True}))
run_mut('path traversal digest=../properties/space_htcs_estimand_2026_12_22.json', lambda c, d: c[hd.MACHINE]['controls'][0].update({'digest': '../../db/properties/space_htcs_estimand_2026_12_22.json', 'quote': 'estimand_card/v1'}))
run_mut('controls[0] missing id key (crash?)', lambda c, d: c[hd.MACHINE]['controls'][0].pop('id'))
run_mut('G4 extra key in simple_rulers', lambda c, d: c[hd.MACHINE]['G4']['simple_rulers'].update({'fake': [0, True]}))

# Test duplicate JSON keys in read_json
with tempfile.TemporaryDirectory() as td:
    p = Path(td) / 'dup.json'
    p.write_text('{"a": 1, "a": 2}', encoding='utf-8')
    got = hd.read_json(p, root=td)
    print(f'  [HOLE!] read_json duplicate keys {{"a":1,"a":2}} -> {got} (no error!)')

# Test check_decision when decision_state is proposed (does check_decision check active?)
dec_chk = hd.check_decision(card, hd.sha256_file(ROOT / hd.CARD), decs)
print('  check_decision on proposed card:', dec_chk, '(note: does not verify decision_state or results_seen)')

print('\n=== 2. JUDGE() EDGE CASES & BUG PROBES ===')
dz = rebuilt['designs']
ids = {d['id']: d for d in dz}
cls = {c['id']: c['class'] for c in mc_orig['controls']}
jc = {k: v for k, v in cls.items() if v in (hd.GOOD, hd.POOR)}
site_of = {d['id']: [c['site'] for c in d['cells']] for d in dz}

def make_vals(ctl_map, cand_map=None):
    vals = {}
    for k, v in ctl_map.items():
        if isinstance(v, dict):
            vals[k] = v
        else:
            vals[k] = {s: [v, v] for s in site_of[k]}
    for d in dz:
        k = d['id']
        if k in jc:
            continue
        if cand_map and k in cand_map:
            v = cand_map[k]
            vals[k] = v if isinstance(v, dict) else {s: [v] for s in site_of[k]}
        else:
            # spread across values so G6 passes
            base = 0.05 + 0.04 * (hash(k) % 40)
            vals[k] = {s: [base] for s in site_of[k]}
    return vals

# Probe 2A: Asymmetric cuts() bug when 1 GOOD control (Ca2!) is a high outlier
ctl_ca_outlier = {
    'Ag1': 0.00, 'Mg2': 0.05, 'Si4': 0.10, 'Al3': 0.15, 'Ca2': 1.25,  # Ca2 > Ta5, Y3, La3 -> U = 3 <= 3!
    'Ta5': 0.80, 'Y3': 0.90, 'La3': 1.00, 'Nd3': 1.50, 'Sb5': 1.60,
}
cands_2a = {d['id']: (0.75 if d['id'] == 'Na1' else 0.79 if d['id'] == 'Sr2' else 1.30 if d['id'] == 'Ba2' else 0.05 + 0.05*(i%30))
            for i, d in enumerate(dz) if d['id'] not in jc}
r_2a = hd.judge(make_vals(ctl_ca_outlier, cands_2a), cls, dz, 28)
print('Probe 2A (Ca2=1.25 high outlier, U=3):')
print('  멈춤:', r_2a.get('멈춤'), 'G4 평균:', r_2a['G4']['평균'])
print('  기준 (T_good, T_poor):', r_2a['기준']['평균'], 'w8:', r_2a['w8'])
print('  틀린_대조:', r_2a['틀린_대조'])
print('  Na1(0.75) grade:', r_2a['등급']['Na1']['등급'], '| Sr2(0.79) grade:', r_2a['등급']['Sr2']['등급'], '| Ba2(1.30) grade:', r_2a['등급']['Ba2']['등급'])
print('  NOTE: All 4 normal solubles are <=0.15, poor Ta5=0.80, yet Sr2=0.79 is graded 녹는 쪽 and Ba2=1.30 (>Y3,La3,Ta5!) is 애매, while 틀린_대조==[]!!')

# Probe 2B: Even worse — Ca2=2.0 > ALL 3 poor (Ta5, Y3, La3), poor=[0.8, 0.9, 1.0, 2.5, 2.6]
# Every poor control 0.8, 0.9, 1.0 would be graded 애매, and candidates up to 0.80 graded 녹는 쪽!
ctl_ca_extreme = dict(ctl_ca_outlier, Ca2=2.0, Nd3=2.5, Sb5=2.6)
r_2b = hd.judge(make_vals(ctl_ca_extreme, cands_2a), cls, dz, 28)
print('Probe 2B (Ca2=2.0, U=3): 기준=', r_2b['기준']['평균'], '틀린_대조=', r_2b['틀린_대조'], 'Sr2(0.79)=', r_2b['등급']['Sr2']['등급'], 'Ba2(1.30)=', r_2b['등급']['Ba2']['등급'])

# Probe 2C: G1 9-cell median loophole — 4 of 9 sampled cells (Si4@Li + Al3@Li + Y3@Li + La3@Li) fail by 1.5 eV!
ctl_g1_hole = {
    'Ag1': {'Li': [0.00, 0.00]},
    'Mg2': {'Li': [0.05, 0.05]},
    'Ca2': {'Li': [0.08, 0.08]},
    'Si4': {'Li': [0.10, 1.60], 'P': [0.09, 0.09]},   # gap 1.50 on Li4!
    'Al3': {'Li': [0.15, 1.65], 'P': [0.12, 0.12]},   # gap 1.50 on Li3!
    'Y3':  {'Li': [0.90, 2.40], 'P': [0.85, 0.86]},   # gap 1.50 on Li3!
    'La3': {'Li': [1.00, 2.50], 'P': [0.95, 0.96]},   # gap 1.50 on Li3!
    'Nd3': {'Li': [1.10, 1.11], 'P': [1.05, 1.06]},   # gap 0.01, 0.01
    'Sb5': {'P': [1.20, 1.20]},
    'Ta5': {'P': [1.30, 1.30]},
}
r_2c = hd.judge(make_vals(ctl_g1_hole), cls, dz, 28)
print('Probe 2C (4/9 sampled cells blow up by 1.50 eV):')
print('  멈춤:', r_2c.get('멈춤'), 'G1:', r_2c['G1'], 'w8:', r_2c['w8'])

# Probe 2D: Si4@Li fails G2 (None) -> 0 Li4 cells tested in G1!
ctl_no_li4 = copy.deepcopy(ctl_g1_hole)
ctl_no_li4['Si4'] = {'Li': [None, None], 'P': [0.09, 0.09]}
ctl_no_li4['Al3'] = {'Li': [0.15, 0.16], 'P': [0.12, 0.12]}
ctl_no_li4['Y3']  = {'Li': [0.90, 0.91], 'P': [0.85, 0.86]}
ctl_no_li4['La3'] = {'Li': [1.00, 1.01], 'P': [0.95, 0.96]}
r_2d = hd.judge(make_vals(ctl_no_li4), cls, dz, 28)
print('Probe 2D (Si4@Li fails G2 -> ZERO Li4 cells in G1!):')
print('  멈춤:', r_2d.get('멈춤'), 'G1:', r_2d['G1'], 'w8:', r_2d['w8'])

# Probe 2E: Global >8 pick cap STILL cancels clean winners in q=1,2,4,5 when q=3 has 6-way tie!
ctl_clean = {
    'Ag1': 0.00, 'Mg2': 0.05, 'Si4': 0.10, 'Al3': 0.15, 'Ca2': 0.12,
    'Y3': 0.90, 'La3': 1.00, 'Nd3': 1.10, 'Sb5': 1.20, 'Ta5': 1.30,
}
cands_2e = {d['id']: 0.50 for d in dz if d['id'] not in jc}
# Clean single winners in q=1,2,4,5 + 6-way tie in q=3 (B3, Sc3, Ga3, In3, Gd3, Dy3)
for k, v in [('Na1', 0.01), ('Sr2', 0.01), ('Sn4', 0.01), ('Nb5', 0.01),
             ('B3', 0.01), ('Sc3', 0.02), ('Ga3', 0.03), ('In3', 0.04), ('Gd3', 0.05), ('Dy3', 0.06),
             ('Ba2', 1.50), ('K1', 1.50), ('Ti4', 1.50), ('Lu3', 1.50), ('V5', 1.50)]:
    cands_2e[k] = v
r_2e = hd.judge(make_vals(ctl_clean, cands_2e), cls, dz, 28)
print('Probe 2E (6-way q=3 tie + 4 clean single winners -> global >8 cap):')
print('  후보:', r_2e['후보'], '후보_원소_수:', r_2e['후보_원소_수'], '후보_확정:', r_2e['후보_확정'])

print('\n=== 3. G4 POWER & NULL ANALYSIS (MEAN-ONLY vs MEAN + BATCH1 + BATCH2) ===')
rng = np.random.default_rng(42)
m_map = {k: ids[k]['M'] for k in jc}
q_map = {k: ids[k]['q'] for k in jc}
good_ids = [k for k, v in jc.items() if v == hd.GOOD]
poor_ids = [k for k, v in jc.items() if v == hd.POOR]

# Verify exact IID null for Rev 2
g4_t = hd.g4_table(cls, m_map, q_map)
print('Rev 2 G4 table:', g4_t)

# Block-correlated null checks for Rev 2 (5 good: Ag1, Mg2, Si4, Al3, Ca2 vs 5 poor: Y3, La3, Nd3, Sb5, Ta5)
# Natural chemistry blocks:
# {Y3, La3, Nd3} (3 RE3+ poor), {Mg2, Ca2} (2 AE2+ good), {Sb5, Ta5} (2 Q5 poor), Ag1, Si4, Al3 -> 6 blocks!
# Check exact permutation probability over the 6 blocks!
import itertools
blocks6 = [('Ag1',), ('Si4',), ('Al3',), ('Mg2','Ca2'), ('Y3','La3','Nd3'), ('Sb5','Ta5')]
hit6, tot6 = 0, 0
for perm in itertools.permutations(range(len(blocks6))):
    # assign block rank + tiny tie-break? Better: evaluate with strict block separation (all elements in earlier block < later block)
    # Within same block, all elements have same label so internal order doesn't affect U or must_pairs!
    val = {}
    for rank, bi in enumerate(perm):
        for el in blocks6[bi]:
            val[el] = float(rank)
    tot6 += 1
    if hd.gate4(val, jc, m_map, q_map)['통과']:
        hit6 += 1
print(f'6-block correlated null {{AE2, RE3, Q5, Ag, Si, Al}}: {hit6}/{tot6} = {hit6/tot6:.5f} ({(hit6/tot6)/float(Fraction(*g4_t["p_joint"])):.2f}x IID)')

# Also 7-block (split Sb5, Ta5 or split Mg2, Ca2)
blocks7a = [('Ag1',), ('Si4',), ('Al3',), ('Mg2','Ca2'), ('Y3','La3','Nd3'), ('Sb5',), ('Ta5',)]
hit7a, tot7a = 0, 0
for perm in itertools.permutations(range(len(blocks7a))):
    val = {el: float(rank) for rank, bi in enumerate(perm) for el in blocks7a[bi]}
    tot7a += 1
    if hd.gate4(val, jc, m_map, q_map)['통과']: hit7a += 1
print(f'7-block correlated null {{AE2, RE3}}: {hit7a}/{tot7a} = {hit7a/tot7a:.5f} ({(hit7a/tot7a)/float(Fraction(*g4_t["p_joint"])):.2f}x IID)')

# 8-block (only RE3 = {Y3, La3, Nd3} clustered)
blocks8 = [('Ag1',), ('Mg2',), ('Ca2',), ('Si4',), ('Al3',), ('Y3','La3','Nd3'), ('Sb5',), ('Ta5',)]
hit8, tot8 = 0, 0
for perm in itertools.permutations(range(len(blocks8))):
    val = {el: float(rank) for rank, bi in enumerate(perm) for el in blocks8[bi]}
    tot8 += 1
    if hd.gate4(val, jc, m_map, q_map)['통과']: hit8 += 1
print(f'8-block correlated null {{RE3 only}}: {hit8}/{tot8} = {hit8/tot8:.5f} ({(hit8/tot8)/float(Fraction(*g4_t["p_joint"])):.2f}x IID)')

# Favorable charge-only + tiny noise (q=1 < q=2 < q=4 < q=3 < q=5) -> order within q=3 is Al3 < {Y3,La3,Nd3} (1/4)!
# Check: under q-order 1 < 2 < 4 < 3 < 5: Ag1 < Mg2,Ca2 < Si4 < {Al3,Y3,La3,Nd3} < {Sb5,Ta5}
# U = 0 if Al3 < Y,La,Nd! Heavy pair Ag1 < Y3 auto-passes! So P(pass | favorable q-order) = 1/4 = 0.250!!
print(f'Favorable charge-order (1<2<4<3<5) + tiny noise: P(pass) = 1/4 = 0.25000 ({0.25/float(Fraction(*g4_t["p_joint"])):.2f}x IID!)')

# Monte Carlo power: mean-only vs mean + batch1 + batch2
# Model: true_good = 0.0, true_poor = delta; per-element systematic error sigma_sys; per-batch sampling noise sigma_b on SAMPLED cells (Al3, Y3, La3, Nd3, Si4@Li), 0 on exact cells
# Wait: consider both uniform per-batch noise sigma_b on all sampled cells (and 0.02 on exact cells)
def mc_power(delta, sigma_sys, sigma_b, n=30000):
    p_mean, p_all3, p_b1 = 0, 0, 0
    for _ in range(n):
        sys_err = {k: rng.normal(0, sigma_sys) for k in jc}
        b1, b2, bm = {}, {}, {}
        for k in jc:
            mu = (0.0 if jc[k] == hd.GOOD else delta) + sys_err[k]
            sb = sigma_b if any((s, q_map[k]) in hd.SAMPLED for s in site_of[k]) else 0.0
            v1 = mu + rng.normal(0, sb) if sb > 0 else mu
            v2 = mu + rng.normal(0, sb) if sb > 0 else mu
            b1[k], b2[k], bm[k] = v1, v2, 0.5*(v1+v2)
        gm = hd.gate4(bm, jc, m_map, q_map)['통과']
        g1 = hd.gate4(b1, jc, m_map, q_map)['통과']
        g2 = hd.gate4(b2, jc, m_map, q_map)['통과']
        p_mean += gm
        p_b1 += g1
        p_all3 += (gm and g1 and g2)
    return p_mean/n, p_b1/n, p_all3/n

print('\nMC Power (N=30,000): (delta, sigma_sys, sigma_batch) -> P(mean), P(b1), P(mean & b1 & b2)')
for delta, s_sys, s_b in [
    (0.50, 0.15, 0.08),
    (0.40, 0.15, 0.10),
    (0.30, 0.10, 0.10),
    (0.30, 0.15, 0.10),
    (0.25, 0.10, 0.12),
    (0.50, 0.20, 0.10),
    (0.00, 0.10, 0.10),  # pure null with batch noise!
    (0.00, 0.10, 0.00),  # pure null with zero batch noise!
]:
    pm, pb1, pall = mc_power(delta, s_sys, s_b)
    print(f'  delta={delta:.2f}, s_sys={s_sys:.2f}, s_b={s_b:.2f} -> mean={pm:.4f}, b1={pb1:.4f}, all3={pall:.4f} (loss={(pm-pall)*100:+.1f} pp)')

print('\n=== 4. DILUTE-LIMIT LP (K=1000 vs K=10) PRECISION TEST ===')
# Toy 5-element Li-Y-P-S-Cl phases: Li3PS4, Li2S, LiCl, Li3YCl6, Y2S3, LiYS2
els = ['Li', 'Y', 'P', 'S', 'Cl']
phases = [
    ('Li3PS4', {'Li':3,'P':1,'S':4}, -30.0),
    ('Li2S',   {'Li':2,'S':1},       -10.0),
    ('LiCl',   {'Li':1,'Cl':1},       -8.0),
    ('Li3YCl6',{'Li':3,'Y':1,'Cl':6},-50.0),
    ('Y2S3',   {'Y':2,'S':3},        -45.0),
    ('LiYS2',  {'Li':1,'Y':1,'S':2}, -28.0),
]
A = np.array([[p[1].get(e, 0.0) for p in phases] for e in els])
c = np.array([p[2] for p in phases])
host = np.array([24.0, 0.0, 4.0, 20.0, 4.0])
doped = np.array([21.0, 1.0, 4.0, 20.0, 4.0])  # Li21 Y P4 S20 Cl4 (Li3YCl6 needs 6 Cl > 4 Cl!)

res_h = linprog(c, A_eq=A, b_eq=host, method='highs')
res_d = linprog(c, A_eq=A, b_eq=doped, method='highs')
print(f'52-atom doped E_LP={res_d.fun:.8f}, x={np.round(res_d.x, 4)}, res={np.abs(A@res_d.x-doped).max():.2e}')
for K in [2, 10, 100, 1000]:
    bK = (K - 1) * host + doped
    rK = linprog(c, A_eq=A, b_eq=bK, method='highs')
    diff_E = rK.fun - K * res_h.fun
    resid = np.abs(A @ rK.x - bK).max()
    print(f'  K={K:4d}: E_LP(bK)-K*E_LP(h) = {diff_E:.10f}, resid = {resid:.2e}, Li3YCl6 coeff = {rK.x[3]:.6f}')
