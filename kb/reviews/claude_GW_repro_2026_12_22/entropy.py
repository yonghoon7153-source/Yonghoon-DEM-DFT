"""agy P0-1 재현 — 섞임 엔트로피의 두 끝과 G4 검정력 (에너지 계산 0)."""
import json, sys, random
from math import log
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
mc = json.loads((R/h.CARD).read_text())[h.MACHINE]; D = {d['id']: d for d in json.loads((R/h.OUT).read_text())['designs']}
kT = h.K_B * h.T_SYN; x = lambda n: n*log(n) if n > 0 else 0.0
SITES = [('Li', q) for q in (1, 2, 3, 4)] + [('P', q) for q in (3, 4, 5, 6, 7)]
# (가) 카드 = 호스트 Li 가 얼어 있다 · (나) Li 24 개가 24 + 28 자리에 다 섞여 있다 (agy) · (다) Li 가 두 자리 짝마다 하나 (사이 자리 안 씀)
card = {f'{s}{q}': h.mix_ts(s, q, 28) for s, q in SITES}
def full(s, q, n=52):
    li = 24 - q if s == 'Li' else 24 + 5 - q
    d = x(24) + x(n - 24)
    return kT * ((d - x(li) - x(n - li - 1) if s == 'Li' else d - x(li) - x(n - li) + x(4) - x(3)))
def pair(s, q):
    if s == 'Li': return kT * (x(24) - x(24 - q) - x(q - 1) - (q - 1) * log(2))
    add = 5 - q; v = x(4) - x(3)
    return kT * (v + (x(28) - x(add) - x(28 - add) if add >= 0 else x(24) - x(-add) - x(24 + add) + add * log(2)))
dis = {f'{s}{q}': full(s, q) for s, q in SITES}; d48 = {f'{s}{q}': full(s, q, 48) for s, q in SITES}; prs = {f'{s}{q}': pair(s, q) for s, q in SITES}
print('T·S (eV/M · 823 K)      ' + '  '.join(f'{k:>6}' for k in card))
for n, t in (('카드 (얼어 있는 호스트)', card), ('다 섞인 호스트 52 자리', dis), ('다 섞인 호스트 48 자리', d48), ('두 자리 짝에 하나씩   ', prs)):
    print(n, '  '.join(f'{v:6.3f}' for v in t.values()), f'  폭 {max(t.values())-min(t.values()):.3f}')
out = []
ks = list(card)
for i, a in enumerate(ks):
    for b in ks[i+1:]:
        c, d = card[a]-card[b], dis[a]-dis[b]; lo, hi = min(0, c), max(0, c)
        out.append((max(lo-d, d-hi, 0), a, b, c, d))
out.sort(reverse=True)
print(f"'실제 섞임은 두 끝 사이' 가 깨지는 짝 (다 섞인 호스트 기준): {sum(o[0] > 1e-9 for o in out)}/{len(out)} · 가장 큰 벗어남 {out[0][0]:.3f} eV ({out[0][1]} 대 {out[0][2]})")
print('Li3 − Li1: 카드 %.3f · 다 섞임 %.3f · 짝마다 하나 %.3f' % tuple(-(t['Li3']-t['Li1']) for t in (card, dis, prs)))
# 검정력: 진짜로 잘 가르는 모델 (녹음 0 · 거의 안 녹음 +0.50 eV · 원소마다 잡음 0.10) 이 G4 를 두 열에서 넘는 비율
cls = {c['id']: c['class'] for c in mc['controls']}
good = [k for k, v in cls.items() if v == '녹음']; poor = [k for k, v in cls.items() if v == '거의 안 녹음']; both = good + poor + ['Al3']
same = [tuple(p) for p in mc['G4']['same_q_pairs']]; heavy = [tuple(p) for p in mc['G4']['heavy_pairs']]
S = {k: [c['site'] + str(D[k]['q']) for c in D[k]['cells']] for k in both}
def ok(z):
    return (sum((z[a] > z[b]) + .5*(z[a] == z[b]) for a in good for b in poor) <= 3 and all(z[a] < z[b] for a, b in same) and all(z[a] < z[b] for a, b in heavy))
def power(mean, tab, n=20000, seed=7, mode='and'):
    r = random.Random(seed); p0 = pb = 0
    for _ in range(n):
        e = {k: mean[k] + r.gauss(0, .10) for k in both}
        a = ok(e); b = ok({k: e[k] - max(tab[s] for s in S[k]) for k in both}); p0 += a; pb += a and b
    return p0/n, pb/n
base = {k: 0.0 if k in good or k == 'Al3' else .5 for k in both}; close = dict(base, Mg2=0.0, Zn2=0.05)
for nm, mean in (('녹음 0 · 안 녹음 +0.50', base), ('〃 이지만 Zn 만 +0.05', close)):
    for tn, t in (('카드', card), ('다 섞인 52', dis), ('짝마다 하나', prs)):
        a, b = power(mean, t); print(f'  [{nm}] ⑧₀ 만 {a:.3f} · ⑧₀ 과 {tn} 열 둘 다 {b:.3f}')
