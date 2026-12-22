import json, sys, copy
from pathlib import Path
from collections import Counter

ROOT = Path('/tmp/gx_review_3b889b39f')
sys.path.insert(0, str(ROOT / 'tools/space'))
import htcs_designs as hd

print('=== 1. structures_summary_shell.json INNER STATS ===')
p_sum = ROOT / 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/structures_summary_shell.json'
s = json.loads(p_sum.read_text(encoding='utf-8'))
k0 = list(s.keys())[0]
rows = s[k0]
print(f'top key={k0}, len={len(rows)}, sample={rows[0]}')
within = [d for d in rows if d.get('reason') == 'within_window']
obs = [d for d in rows if d.get('reason') == 'lowest_observed']
print(f'within_window={len(within)}, lowest_observed={len(obs)}')
fc = Counter(d.get('formula_pretty') for d in within)
print('top formulas within_window:', fc.most_common(10))
big = sorted([(d.get('nsites') or 0, d.get('formula_pretty'), d.get('material_id'), round(d.get('energy_above_hull') or 0, 4)) for d in within if (d.get('nsites') or 0) >= 80], reverse=True)
print(f'within_window nsites>=80 ({len(big)}), >=100 ({sum(x[0]>=100 for x in big)}): {big[:12]}')

print('\n=== 2. JUDGE() ADDITIONAL EDGE-CASE PROBES ===')
card = hd.read_json(hd.CARD)
mc = card[hd.MACHINE]
dz = hd.build(hd.read_json(hd.S6), hd.read_json(hd.OXI))['designs']
cls = {c['id']: c['class'] for c in mc['controls']}
jc = {k: v for k, v in cls.items() if v in (hd.GOOD, hd.POOR)}
site_of = {d['id']: [c['site'] for c in d['cells']] for d in dz}

ctl_clean = {
    'Ag1': {'Li': [0.00, 0.00]}, 'Mg2': {'Li': [0.05, 0.05]}, 'Ca2': {'Li': [0.08, 0.08]},
    'Si4': {'Li': [0.10, 0.10], 'P': [0.12, 0.12]}, 'Al3': {'Li': [0.15, 0.15], 'P': [0.18, 0.18]},
    'Y3':  {'Li': [0.90, 0.90], 'P': [0.95, 0.95]}, 'La3': {'Li': [1.00, 1.00], 'P': [1.05, 1.05]},
    'Nd3': {'Li': [1.10, 1.10], 'P': [1.15, 1.15]}, 'Sb5': {'P': [1.20, 1.20]}, 'Ta5': {'P': [1.30, 1.30]},
}
# Test 2a: Candidate has a site with empty list [] or wrong batch length or None
vals = copy.deepcopy(ctl_clean)
for i, d in enumerate(dz):
    k = d['id']
    if k not in jc:
        vals[k] = {s: [0.05 + 0.05*(i % 30)] for s in site_of[k]}

# Test 2a: Candidate where BOTH sites failed (vals[k] = {'Li': [None], 'P': [None]})
vals_none = copy.deepcopy(vals)
vals_none['Sc3'] = {'Li': [None], 'P': [None]}
r = hd.judge(vals_none, cls, dz, 28)
print('Candidate both sites None -> Sc3:', r['등급']['Sc3'])

# Test 2b: GOOD control Al3 has Li=[0.15, 0.15], P=[None, 0.18] (batch 1 P failed) -> Al3@P silently omitted from G1 gaps!
vals_pdrop = copy.deepcopy(vals)
vals_pdrop['Al3']['P'] = [None, 0.18]
r = hd.judge(vals_pdrop, cls, dz, 28)
print('Al3@P batch1 None -> 멈춤:', r.get('멈춤'), 'G1:', r['G1'])

# Test 2c: GOOD control Si4 has Li=[0.10, None], P=[0.12, 0.12] -> Si4@Li silently dropped from G1, AND Si4 uses P-site only!
# WAIT: What about batch 1 vs batch 2 in ctl = lowest(vals[k], sites[k], b)?!
# LOOK AT htcs_designs.py:545 & 603!!
# In batch='평균' (batch=None): Si4@Li has [0.10, None] -> None in v -> Li DROPPED -> Si4 uses P=0.12!
# In batch='묶음 1' (batch=0): Si4@Li has [0.10] -> NOT None -> Si4 uses Li=0.10!
# In batch='묶음 2' (batch=1): Si4@Li has [None] -> None -> Si4 uses P=0.12!
vals_asym = copy.deepcopy(vals)
vals_asym['Si4'] = {'Li': [-0.50, None], 'P': [0.50, 0.50]}  # Li batch 1 is -0.50, batch 2 is None; P is 0.50!
r = hd.judge(vals_asym, cls, dz, 28)
print('Si4 Li=[-0.50, None], P=[0.50, 0.50] ->')
print('  멈춤:', r.get('멈춤'), 'G1:', r['G1'], '기준:', r['기준'])
print('  Notice: 평균 uses P=0.50 (T_good=0.50), 묶음 1 uses Li=-0.50 (T_good=0.15!), 묶음 2 uses P=0.50 (T_good=0.50)!!')
print('  Result: EVERY candidate between 0.15 and 0.50 gets graded 보류 solely because batch 1 used failed site Li while 평균/batch 2 dropped Li!!')
n_hold = sum(1 for v in r['등급'].values() if v['등급'] == '보류')
print('  Number of candidates forced to 보류:', n_hold)

# Test 2d: Same bug for G4! Suppose Al3 Li=[0.10, None], P=[1.05, 1.05], Y3=0.90, La3=1.00, Nd3=1.10!
# Batch 1 uses Al3@Li = 0.10 (passes Al3 < Y,La,Nd!), while 평균 and Batch 2 drop Li and use Al3@P = 1.05 (fails!).
# Or conversely: Al3 Li=[0.15, 0.15], P=[0.05, None] -> 평균 uses Li=0.15, Batch 1 uses P=0.05, Batch 2 uses Li=0.15 -> batch 1 uses a half-failed site!

# Test 2e: Check LOO ('라벨 하나에 기댐') when dropping a control causes T_good or T_poor to move
# Wait: what if dropping 1 GOOD control when n_good=5 or 1 POOR control when n_poor=5?
# Notice L619: drop = [cuts(val['평균'], {k: v for k, v in jc.items() if k != x}) for x in jc]
# When dropping 1 GOOD control, T_good changes ONLY if we drop max(good).
# When dropping 1 POOR control, T_poor = poor[1] changes ONLY if we drop poor[0] or poor[1] (shifting T_poor up to poor[2]!).
# Wait: in L635, LOO holds w fixed (good, pinned in code!).

# Test 2f: Check mix_ts formula in Rev 2 vs our GW P0-1 52-site disordered-Li formula!
print('\n=== 3. VERIFY REV 2 mix_ts ("다 퍼짐" vs "자리 짝마다 하나") ===')
for model in hd.MIX_MODELS:
    print(f'  {model}:', hd.ts_table(28)[model])

# Check '다 퍼짐' for Li1..Li4, P3..P7: exact Stirling delta S_mix on 52-site (24 Li + 28 empty) lattice!
# Check '자리 짝마다 하나' for Li2..Li4:
# Line 183: k = x(li) - x(q - 1) - x(li - q) - (q - 1) * log(2)
# Wait: in '자리 짝마다 하나', host has 24 Li each in a 2-site pair -> host entropy = 24 * ln(2)!
# Doped Li site with M (charge q): M occupies 1 Li site (or 1 pair?), removing q Li -> (24 - q) Li left in (23) pairs ->
# Wait: picking M among 24 sites (1 of 24), picking (q-1) vacancies among remaining 23 sites (Wait: Stirling ln(24! / ((q-1)!(24-q)!)) = x(24) - x(q-1) - x(24-q)!),
# AND each of the (24-q) remaining Li has 2 sites -> (24-q)*ln(2); subtracting host 24*ln(2) gives -q*ln(2) (NOT -(q-1)*ln(2) unless M itself has 2 sites!!).
# WAIT A SECOND! CHECK THAT!
# For q=1 (Li1): M occupies 1 site, 23 Li left -> host has 24*ln(2), doped has 23*ln(2) + ln(24) (or if M also has 2 sites in its pair, 24*ln(2) cancels!).
# Let's check what k gives at q=1: x(24) - x(0) - x(23) - 0*log(2) = 24*ln(24) - 23*ln(23) -> M assumed to have 2 sites in its pair (or M fixed to 1 of 48 = 24*2 sites -> ln(48) - ln(2) = ln(24), which cancels 1*ln(2)!)
# YES! Placing M in 48 sites (24 pairs × 2) gives +ln(2) which cancels -1*ln(2), leaving -(q-1)*ln(2)! Clean and consistent!
print('  Note: "자리 짝마다 하나" places M in 48 sites (canceling 1*ln2 -> -(q-1)*ln2) and vacancies remove pairs -> physically consistent upper-bound toy model.')

print('\n=== 4. CHECK PROSE WORDING IN decisions.json AND card ===')
decs = hd.read_json(hd.DECISIONS)['decisions']
d_ent = [x for x in decs if x['id'] == card['decision']][0]
for field in ('title', 'statement', 'rationale'):
    print(f'decisions.{field}:')
    print(' ', d_ent[field])
