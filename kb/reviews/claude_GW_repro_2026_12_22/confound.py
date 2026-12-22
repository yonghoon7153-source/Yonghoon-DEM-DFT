"""agy P0-2 재현 — 두 변수 지름길 · 상관 있는 우연 · Sn 을 넣으면 (에너지 계산 0)."""
import json, sys, itertools
from fractions import Fraction as F
from pathlib import Path
R = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]
sys.path.insert(0, str(R/'tools/space'))
import htcs_designs as h
mc = json.loads((R/h.CARD).read_text())[h.MACHINE]; D = {d['id']: d for d in json.loads((R/h.OUT).read_text())['designs']}
cls = {c['id']: c['class'] for c in mc['controls']}
G = [k for k, v in cls.items() if v == '녹음']; P = [k for k, v in cls.items() if v == '거의 안 녹음']; TS = mc['TS_eV_per_M']
Z = lambda k: h.atomic_number(D[k]['M']); Q = lambda k: D[k]['q']; sites = lambda k: [(c['site'], Q(k)) for c in D[k]['cells']]
def pairs(good, poor, extra=('Al3',)):
    g2 = list(good) + [e for e in extra if e not in good]
    return [(a, b) for a in g2 for b in poor if Q(a) == Q(b)], [(a, b) for a in good for b in poor if Z(a) > Z(b)]
def g4(z, good, poor, extra=('Al3',)):
    s, c = pairs(good, poor, extra)
    u = sum((z[a] > z[b]) + .5*(z[a] == z[b]) for a in good for b in poor)
    return u, sum(z[a] < z[b] for a, b in s), len(s), sum(z[a] < z[b] for a, b in c), len(c)
passed = lambda r, umax=3: r[0] <= umax and r[1] == r[2] and r[3] == r[4]
def score(A, B, lam, ks): return {k: min(A*abs(q-(1 if s == 'Li' else 5)) + B*Z(k) - lam*TS[f'{s}{q}'] for s, q in sites(k)) for k in ks}
ctl = G + P + ['Al3']
for lam in (0, 1): print(f'E = 1.5·|q − 자리 전하| + 0.05·Z · 섞임 {lam}:', g4(score(1.5, .05, lam, ctl), G, P), '통과', passed(g4(score(1.5, .05, lam, ctl), G, P)))
ok = [r/10000 for r in range(1, 2000) if all(passed(g4(score(1.0*50, r/10000*50, l, ctl), G, P)) for l in (0, 1))]
ok0 = [r/10000 for r in range(1, 2000) if passed(g4(score(1.0, r/10000, 0, ctl), G, P))]
print(f'통과하는 비 B/A: 0 K 열 {min(ok0)}–{max(ok0)} · A = 50 으로 크게 해서 두 열 다 {min(ok)}–{max(ok)}')
z = score(1.5, .05, 0, list(D)); g, b = max(z[k] for k in G), min(z[k] for k in P)
sol = [k for k in D if z[k] <= g and z[k] <= b-.1]; ins = [k for k in D if z[k] >= b and z[k] >= g+.1]
print('이 자가 녹는 쪽이라 하는 것:', sol); print('안 녹는 쪽이라 하는 것 가운데:', [k for k in ('Ca2', 'Sr2', 'Ba2', 'Ge4', 'Sn4', 'Ti4', 'Zr4', 'Hf4') if k in ins])
def survive(good, poor, extra=()):
    ks = list(good)+list(poor)+[e for e in extra]
    return [r/1000 for r in range(0, 400) if passed(g4(score(1.0, r/1000, 0, ks), good, poor, extra), umax=max(1, len(good)*len(poor)//8))]
g2 = G + ['Sn4']; print('Sn 을 녹음에 넣으면 남는 비:', survive(g2, P, ('Al3',)), '· q×Z:', passed(g4({k: Q(k)*Z(k) for k in ctl+['Sn4']}, g2, P)))
# 실제로 손에 있는 근거로 라벨을 바꾸면 (In 미정 · Al 녹음 = Choi 원문 · Zn 녹음 = Shanbhag 초록)
g3 = G + ['Al3']; p3 = [k for k in P if k != 'In3']; g4_ = g3 + ['Zn2']; p4 = [k for k in p3 if k != 'Zn2']
def rep(nm, good, poor):
    s = survive(good, poor); ks = good+poor
    qz = g4({k: Q(k)*Z(k) for k in ks}, good, poor, ())
    print(f'{nm}: 짝 {len(good)*len(poor)} · 같은 산화수 {len(pairs(good, poor, ())[0])} · 번호 반대 {len(pairs(good, poor, ())[1])} · 두 변수 지름길이 넘는 비 {(min(s), max(s)) if s else "없음"} · q×Z 뒤집힌 짝 {qz[0]}')
rep('In 미정 · Al 녹음', g3, p3); rep('〃 · Zn 녹음', g4_, p4)
for add in ('K1', 'Na1', 'B3', 'Rb1'):
    rep(f'〃 + 가벼운데 안 녹는 {add} (가정)', g4_, p4+[add])
rep('〃 + 무거운데 녹는 Ge (가정)', g4_+['Ge4'], p4); rep('〃 + 무거운데 녹는 Sn (가정)', g4_+['Sn4'], p4)
# 상관 있는 우연: 화학족끼리 묶어 섞는다 (묶음 안은 동점 — 동점은 0.5 · 꼭 짝은 엄격)
def blocks(bl):
    n = ok = 0; names = list(bl)
    for perm in itertools.permutations(range(len(names))):
        z = {k: perm[i] for i, nm in enumerate(names) for k in bl[nm]}; n += 1; ok += passed(g4(z, G, P))
    return F(ok, n)
b8 = {'Ag': ['Ag1'], 'Mg': ['Mg2'], 'Si': ['Si4'], 'Al': ['Al3'], 'Zn': ['Zn2'], 'RE': ['Y3', 'La3', 'Nd3'], 'G13': ['In3', 'Ga3'], 'Q5': ['Sb5', 'Ta5']}
b7 = {k: v for k, v in b8.items() if k not in ('RE', 'G13')} | {'Q3': ['Y3', 'La3', 'Nd3', 'In3', 'Ga3']}
for nm, bl in (('여덟 묶음', b8), ('일곱 묶음', b7)): v = blocks(bl); print(f'상관 있는 우연 ({nm}): {v} = {float(v):.4f} · 독립일 때의 {float(v)/(1501/166320):.2f} 배')
