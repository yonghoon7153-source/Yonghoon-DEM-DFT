"""agy P0-5 재현 — 우리 shell_lp 를 상 수를 늘려 가며 재고 · 같은 답을 내는 선형계획과 견준다 · 호스트 자신이 LP 안에 있을 때 (에너지는 지어낸 수)."""
import sys, time, random
from pathlib import Path
import numpy as np
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/cascade'))
import dissolution_energy as de
r = random.Random(3); T = {'Li': 21, 'Y': 1, 'P': 4, 'S': 20, 'Cl': 4}; mu = {'Li': -2, 'Y': -7, 'P': -5.4, 'S': -4.3, 'Cl': -3.2}
base = [('Li2S', {'Li': 2, 'S': 1}), ('LiCl', {'Li': 1, 'Cl': 1}), ('Li3PS4', {'Li': 3, 'P': 1, 'S': 4}), ('Y2S3', {'Y': 2, 'S': 3}), ('YCl3', {'Y': 1, 'Cl': 3})] + [(e, {e: 1}) for e in T]
def phases(n):
    out = [{'name': k, 'counts': c, 'energy': sum(mu[e]*v for e, v in c.items()) - (0 if len(c) == 1 else 1.0*sum(c.values()))} for k, c in base]
    while len(out) < n:
        c = {e: r.randint(0, 4) for e in T}; c = {e: v for e, v in c.items() if v}
        if len(c) > 1: out.append({'name': f'X{len(out)}', 'counts': c, 'energy': sum(mu[e]*v for e, v in c.items()) - r.uniform(.3, 1.05)*sum(c.values())})
    return out
def highs(P):
    from scipy.optimize import linprog
    A = [[p['counts'].get(e, 0) for p in P] for e in T]; s = linprog([p['energy'] for p in P], A_eq=A, b_eq=list(T.values()), method='highs'); assert s.status == 0; return s.fun
per = None
for n in (12, 20, 28, 36):
    P = phases(n); t = time.time(); v = de.shell_lp(T, P)['E_min_eV']; dt = time.time()-t; t = time.time()
    try: w = highs(P); msg = f'선형계획 {time.time()-t:.4f} s · 차이 {abs(w-v):.1e} eV'
    except ImportError: msg = 'scipy 없음'
    from math import comb
    per = dt/comb(n, 5); print(f'상 {n:3d} 개: 꼭짓점 전수 {dt:7.2f} s · {msg}')
from math import comb
print('같은 속도로 어림한 전수 시간:', {n: f'{per*comb(n,5)/3600:.2f} h' for n in (60, 88, 150)}, '(조성 하나당)')
# 호스트 자신 (아지로다이트) 이 LP 후보에 있으면?
H = {'Li': 24, 'P': 4, 'S': 20, 'Cl': 4}; ph = [{'name': k, 'counts': c, 'energy': sum(mu[e]*v for e, v in c.items()) - (0 if len(c) == 1 else 1.0*sum(c.values()))} for k, c in base]
e3 = de.shell_lp(H, ph)['E_min_eV']; host = {'name': 'Li6PS5Cl', 'counts': {'Li': 6, 'P': 1, 'S': 5, 'Cl': 1}}
for up in (.040, 0.0, -.010):
    x = dict(host, energy=(e3/52 + up)*13); s = de.shell_lp(H, ph+[x]); print(f'호스트가 이원 · 삼원 분해보다 {up*1000:+.0f} meV/atom 일 때 LP 가 고른 것:', [w['name'] for w in s['winner']])
