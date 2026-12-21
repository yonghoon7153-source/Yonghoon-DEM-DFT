"""GW Codex 회신의 논리 반례를 우리 카드 · 우리 도구로 다시 낸다 (리뷰어 코드 import 없음 · 에너지 계산 0)."""
import json, sys, math, itertools, statistics as st
from fractions import Fraction
from pathlib import Path
R = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
card = json.loads((R/h.CARD).read_text()); mc = card[h.MACHINE]
D = json.loads((R/h.OUT).read_text())['designs']; ids = {d['id']: d for d in D}
cls = {c['id']: c['class'] for c in mc['controls']}
good = [k for k, v in cls.items() if v == '녹음']; poor = [k for k, v in cls.items() if v == '거의 안 녹음']
same = [tuple(p) for p in mc['G4']['same_q_pairs']]; heavy = [tuple(p) for p in mc['G4']['heavy_pairs']]
TS = mc['TS_eV_per_M']
sites = lambda k: [c['site'] + str(ids[k]['q']) for c in ids[k]['cells']]
def col(site_e, lam):            # 자리마다 섞임을 빼고 자리 최소
    return {k: min(e - lam * TS[s] for s, e in v.items()) for k, v in site_e.items()}
def g4(z):
    u = h.inverted_pairs([z[k] for k in good], [z[k] for k in poor])
    b = sum(z[a] < z[c] for a, c in same); c = sum(z[a] < z[b2] for a, b2 in heavy)
    return u, b, c, (u <= mc['G4']['u_max'] and b == len(same) and c == len(heavy))
print('라벨: 녹음', good, '· 거의 안 녹음', poor, '· 짝', len(same), '+', len(heavy))

print('\n[1] q×Z/20 (구조 · 에너지 없음)')
qz = {k: ids[k]['q'] * h.atomic_number(ids[k]['M']) / 20 for k in ids}
for lam, nm in ((0, '⑧₀'), (1, '⑧₈₂₃')):
    z = col({k: {s: qz[k] for s in sites(k)} for k in good + poor + ['Al3']}, lam)
    print(f'  {nm}: 뒤집힌 짝 {g4(z)[0]} · 같은 산화수 짝 {g4(z)[1]}/6 · 원자번호 반대 짝 {g4(z)[2]}/3 · 통과 {g4(z)[3]}')
z0 = col({k: {s: qz[k] for s in sites(k)} for k in ids}, 0)
g, b, w = max(z0[k] for k in good), min(z0[k] for k in poor), 0.10
print('  녹는 쪽으로 분류되는 것 (자격 있음):', [k for k in ids if ids[k]['shortlist_ok'] and z0[k] <= g and z0[k] <= b - w])
# 배율에 안 기대나
ok = [s for s in (0.01, .02, .03, .05, .1, .5, 1, 10) if all(g4(col({k: {x: s*ids[k]['q']*h.atomic_number(ids[k]['M']) for x in sites(k)} for k in good+poor+['Al3']}, l))[3] for l in (0, 1))]
print('  두 열 모두 통과하는 배율:', ok)
mp = [k for k in ids if k not in cls]
qs = {}
for k in mp: qs.setdefault(ids[k]['q'], []).append(z0[k])
import numpy as np
v = [z0[k] for k in mp]; iqr = float(np.subtract(*np.percentile(v, [75, 25])))
sd = (sum(sum((x-st.mean(r))**2 for x in r) for r in qs.values())/(len(v)-len(qs)))**.5
print(f'  G6: 사분위 범위 {iqr:.2f} ≥ {2*w} · 산화수 안 SD {sd:.2f} ≥ {w} → 통과 {iqr >= 2*w and sd >= w}')

print('\n[2] 문턱을 0 으로 조이면'); 
print('  우연 확률', h.gate_chance(good, poor, same + heavy, 0), '· q×Z 는 그대로 U = 0')
print('\n[3] In3 를 미정으로 빼면')
p2 = [k for k in poor if k != 'In3']; s2 = [p for p in same if p[1] != 'In3']
print('  짝', len(good)*len(p2), '· 같은 산화수 짝', len(s2), '· 확률 (U ≤ 3)', h.gate_chance(good, p2, s2 + heavy, 3))

print('\n[4] 평균 순서 (자리별 평균 → 자리 최소  대  묶음마다 자리 최소 → 평균)')
base = {k: {s: (0., 0.) for s in sites(k)} for k in good} | {k: {s: (1.2, 1.2) for s in sites(k)} for k in poor}
base['Y3'] = {s: (.6, .6) for s in sites('Y3')}; base['Al3'] = {'Li3': (.3, 1.5), 'P3': (1.5, .3)}
for lam in (0, 1):
    A = {k: min(sum(t)/2 - lam*TS[s] for s, t in v.items()) for k, v in base.items()}
    B = {k: sum(min(v[s][i] - lam*TS[s] for s in v) for i in (0, 1))/2 for k, v in base.items()}
    print(f'  λ={lam}: 자리별 평균 먼저 {g4(A)} · 묶음마다 최저 먼저 {g4(B)}')

print('\n[5] 두 끝은 통과하는데 가운데 (λ = ½) 는 떨어지는 예')
e = {k: {s: 1.0 for s in sites(k)} for k in good + poor + ['Al3']}
for k, val in {'Ag1': -1, 'Mg2': -.9, 'Zn2': .03, 'Al3': -.8, 'Y3': -.1, 'Ga3': -.1, 'In3': -.1}.items(): e[k] = {s: val for s in sites(k)}
e['Si4'] = {'Li4': .23, 'P4': 0.}
for lam in (0, .5, 1): print('  λ', lam, g4(col(e, lam)))

print('\n[6] G1 중앙값: 13 셀 가운데 한 셀만 0.8 eV 흔들림 → 중앙값', st.median([0.]*12 + [.8]), '(문턱 0.10 통과)')
d1 = {k: {s: 2.0 for s in sites(k)} for k in poor} | {'Ag1': {'Li1': -1.5}, 'Mg2': {'Li2': -.5}, 'Si4': {'Li4': 1., 'P4': 0.}, 'Al3': {s: -1.2 for s in sites('Al3')}}
for nm, y in (('묶음 1', -.55), ('묶음 2', .25), ('평균', -.15)):
    d1['Y3'] = {'Li3': y, 'P3': 1.0}; z = col(d1, 0); g_, b_ = max(z[k] for k in good), min(z[k] for k in poor); x = -.55
    print(f'  {nm}: G4 {g4(z)} · 가상 후보 = ' + ('녹는 쪽' if x <= g_ and x <= b_ - .1 else '안 녹는 쪽' if x >= b_ and x >= g_ + .1 else '애매'))

print('\n[7] G5 의 조성 수'); 
for k in ('Ag1', 'Si4', 'Y3'): print('  ', k, [(c['site'], 52 + c['n_atoms']) for c in ids[k]['cells']])
print('\n[8] 후보 금지에 Al 이 있나 →', 'Al' in card['2-5_산출물']['후보_≤_5'], '· Al3 자격', ids['Al3']['shortlist_ok'])
elig = [k for k in ids if ids[k]['shortlist_ok']]
print('   자격 48 = 판정 대조', sum(k in cls and cls[k] != '기록만' for k in elig), '+ 기록만', sum(cls.get(k) == '기록만' for k in elig), '+ 새 지도', sum(k not in cls for k in elig))
from collections import Counter
v, f = h.load_axis(h.SHAPE_SRC['①']); c = Counter(h.shape_key(x) for x in f.values())
ex = h.sealed_exact_cells(f); uniq = {}
for s in ex: uniq.setdefault(tuple(sorted(h.frac_formula(f[s]).items())), []).append(s)
print('\n[9] 꼴', len(c), '가운데 한 줄뿐', sum(n == 1 for n in c.values()), f'· 섞어도 기대되는 몫 {(len(c)-1)/(len(v)-1):.3f}', '· G7', len(ex), '개 = 서로 다른 조성', len(uniq), [x for x in uniq.values() if len(x) > 1])
