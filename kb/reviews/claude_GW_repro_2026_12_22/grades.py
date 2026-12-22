"""agy P0-6 · P0-8 · P1-5 재현 — 되풀이 시험이 놓칠 확률 · 라벨 하나 빼기 규칙 · U = 3 일 때 등급 (에너지 계산 0)."""
import json, sys, random
from math import comb
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
mc = json.loads((R/h.CARD).read_text())[h.MACHINE]; TS = mc['TS_eV_per_M']; D = {d['id']: d for d in json.loads((R/h.OUT).read_text())['designs']}
cls = {c['id']: c['class'] for c in mc['controls']}
G = [k for k, v in cls.items() if v == '녹음']; P = [k for k, v in cls.items() if v == '거의 안 녹음']
# (가) 낮은 골이 m 개뿐이고 이완이 골을 옮기지 않는다고 보면, 두 묶음이 다 놓칠 확률 (그때 두 묶음 차이는 작게 나온다)
print('두 묶음이 낮은 골 3 개를 다 놓칠 확률 (전체에서 40 개씩):', {k: round((comb(n-3, 40)/comb(n, 40))**2, 3) for k, n in (('Li3', 386), ('Li4', 2672), ('P3', 106), ('P7', 79))})
# (나) 등급 규칙
def cut(g, p, w): return min(max(g), min(p) - w)
def ts(q, table): return max(table[f'{s}{q}'] for s in ('Li', 'P') if f'{s}{q}' in table)
zero = {k: 0 for k in TS}
def loo(q, gap, sd, n=60000, seed=5, w=.10, tabs=(zero, TS)):
    r = random.Random(seed); grade = kept = 0
    for _ in range(n):
        g = {k: r.gauss(0, sd) for k in G}; p = {k: gap + r.gauss(0, sd) for k in P}; c = r.gauss(0, sd)
        ok = all(c - ts(q, t) <= cut([g[a]-ts(D[a]['q'], t) for a in G], [p[b]-ts(D[b]['q'], t) for b in P], w) for t in tabs)
        if not ok: continue
        grade += 1
        def still(t):
            ga = {a: g[a]-ts(D[a]['q'], t) for a in G}; pa = {b: p[b]-ts(D[b]['q'], t) for b in P}; x = c - ts(q, t)
            return all(x <= cut([v for k, v in ga.items() if k != a], list(pa.values()), w) for a in G) and all(x <= cut(list(ga.values()), [v for k, v in pa.items() if k != b], w) for b in P)
        kept += all(still(t) for t in tabs)
    return grade/n, 1 - kept/grade if grade else None
print('녹는 원소 (녹음 대조와 같은 분포) 가 녹는 쪽 등급을 받는 비율 · 받은 것 가운데 라벨 하나 빼기로 잃는 비율:')
for q in (1, 2, 3, 4, 5):
    a = loo(q, .8, .15, tabs=(zero,)); b = loo(q, .8, .15)
    f = lambda t: f'{t[0]:.2f} · {"—" if t[1] is None else f"{t[1]:.2f}"}'
    print(f'  q = {q}: 0 K 열만 {f(a)} | 두 열 {f(b)}')
g, p = [0., .1, .2], [-.2] + [.6]*7
print('뒤집힌 짝 3 (안 녹는 대조 하나가 맨 아래) 이면 녹는 쪽 문턱', round(cut(g, p, .1), 2), '→ 녹는 대조 셋 가운데 녹는 쪽', sum(x <= cut(g, p, .1) for x in g), '/ 3 · 둘째로 낮은 것을 쓰면', sum(x <= min(max(g), sorted(p)[1]-.1) for x in g), '/ 3')
