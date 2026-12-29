#!/usr/bin/env python3
"""HA 재현 2 — 호스트 파일의 Li 자리 · 자리 수 · 개정 E 의 후보 수 · 결정 셀의 부피와 k 간격 · 쌍극자. 리뷰어의 코드는 쓰지 않았다. 에너지 계산 0 건.
python3 -B repro_struct.py <저장소>     (numpy · ase)"""
import sys, itertools, math, json
import numpy as np
from ase.io import read
R = sys.argv[1]; P = lambda *a: print(*a)
h = read(f'{R}/db/structures/comp1_V0_k444.xyz'); a = h.cell.lengths()[0]; s = np.array(h.get_chemical_symbols()); X = h.get_scaled_positions()
D = h.get_all_distances(mic=True); idx = lambda e: np.where(s == e)[0]
P(f'1. 호스트 파일: {h.get_chemical_formula()} · a {a:.4f} Å · V {h.get_volume():.2f} Å³')
# FCC 옮김 셋에 대해 모든 원자가 겹치는가
worst = 0
for t in ([.5, .5, 0], [.5, 0, .5], [0, .5, .5]):
    for i in range(len(h)):
        d = X[i] + t - X[s == s[i]]; d -= np.round(d); worst = max(worst, (np.linalg.norm(d, axis=1) * a).min())
P(f'   네 화학식의 Li 배치가 면심 옮김으로 서로 같은가: 가장 큰 어긋남 {worst:.4f} Å → {"같다 (네 바구니가 한 꼴 · 배치 하나)" if worst < .01 else "다르다"}')
# 48h 자리 (틀 = 이상적인 F-43m · P 를 4b 에) : 24g 를 사이에 둔 짝. 유리 S 와 Cl 은 한 자리로 나뉜다
PP = idx('P'); free = [i for i in idx('S') if D[i][PP].min() > 3]; org = X[PP[0]] - .5
u_ = .11877; tet = {tuple(np.round((np.array(c) + np.array(v) * u_) % 1, 5)) for c in ([.5, .5, .5], [.5, 0, 0], [0, .5, 0], [0, 0, .5]) for v in ([1, 1, 1], [-1, -1, 1], [-1, 1, -1], [1, -1, -1])}
S4 = [i for i in idx('S') if i not in free]
# 바구니 중심 = 유리 S (4c) · 거기서 24g 는 <100> 방향 여섯 · 24g 마다 48h 둘
fs = np.array([1 / 4, 1 / 4, 1 / 4]); g24, h48 = [], []
sites = set()
import fractions
xh, zh = .1830, .0240  # kraft2017 · 48h (x, x, z) 의 흔한 값 — 24g (1/4 를 지나는) 를 가운데 둔 짝. 아래에서 Li 와의 거리로 확인
T4 = [np.array(v) for v in itertools.product((0, .5), repeat=3) if sum(v) in (0, 1.0)]
ops = []
for p in itertools.permutations(range(3)):
    for sg in itertools.product((1, -1), repeat=3):
        M = np.zeros((3, 3)); [M.__setitem__((i, p[i]), sg[i]) for i in range(3)]
        par = 1 if p in ((0, 1, 2), (1, 2, 0), (2, 0, 1)) else -1
        if sg[0] * sg[1] * sg[2] == 1: ops.append(M)           # -43m 의 Td (S4 와 거울 포함) = 부호곱 +1 인 순열 24 개
P(f'   Td 연산 {len(ops)} 개')
def orbit(v):
    o = []
    for M in ops:
        for t in T4:
            w = (M @ np.array(v) + t) % 1
            if not any(np.linalg.norm((w - q) - np.round(w - q)) * a < .02 for q in o): o.append(w)
    return np.array(o)
Li = (X[idx('Li')] - org) % 1
best = None
for sx in (1, -1):
    H = orbit([sx * xh, sx * xh, zh] if sx == 1 else [-xh, -xh, zh]);
    dd = np.array([(np.linalg.norm((l - H) - np.round(l - H), axis=1) * a).min() for l in Li]); best = min([best, (dd.max(), sx, H)] if best else [(dd.max(), sx, H)], key=lambda z: z[0])
mx, sx, H = best
near = np.array([np.argmin(np.linalg.norm((l - H) - np.round(l - H), axis=1)) for l in Li])
HH = np.linalg.norm((H[:, None] - H[None]) - np.round(H[:, None] - H[None]), axis=2) * a; np.fill_diagonal(HH, 99); mate = HH.argmin(1); dbl = {tuple(sorted((i, mate[i]))) for i in range(len(H))}
cnt = [sum(near == i) + sum(near == j) for i, j in dbl]
P(f'   48h 자리 {len(H)} · 짝 (24g) {len(dbl)} · 짝 안 거리 {HH.min():.3f} Å · Li 와 가장 가까운 자리까지 최대 {mx:.2f} Å · 짝마다 든 Li 수: 0 이 {cnt.count(0)} · 1 이 {cnt.count(1)} · 2 가 {cnt.count(2)}  (이상 = 짝마다 하나)')
dL = D[np.ix_(idx('Li'), idx('Li'))]; np.fill_diagonal(dL, 99); P(f'   Li–Li 최단 {dL.min():.3f} Å · 3 Å 안 짝 {int((dL < 3).sum() / 2)}')
v = [h.get_distance(free[0], j, mic=True, vector=True) for j in idx('Li') if D[free[0]][j] < 3]; P(f'   유리 S 하나 둘레의 Li {len(v)} 개 벡터의 합 {np.round(np.sum(v, 0), 3)} Å → {"한쪽으로 쏠림 (극성)" if np.linalg.norm(np.sum(v, 0)) > .5 else "치우침 없음"} · 네 바구니가 다 같은 방향')
# 2. 개정 E: 자리 둘레 4.5 Å 안의 후보
def cand(center, occ, r=4.5, clash=1.8):
    d = np.linalg.norm((H - center) - np.round(H - center), axis=1) * a; near_ = np.where(d <= r)[0]
    dl = np.array([np.linalg.norm((H[i] - occ) - np.round(H[i] - occ), axis=1).min() * a for i in near_]); return near_, d[near_], dl
P0 = np.array([.5, .5, .5]); n, d, dl = cand(P0, Li); P(f'2. 개정 E · P 자리 둘레 4.5 Å: 48h 자리 {len(n)} · 비어 있는 것 (Li 와 1.0 Å 밖) {(dl > 1.0).sum()} · Li 와 {1.8} Å 넘게 떨어진 것 {(dl > 1.8).sum()} (호스트 파일의 배치)')
#   바구니마다 짝에 하나씩 놓인 배치 (낮은 배치의 꼴) 1000 개를 고르게 뽑아 P 둘레에 겹치지 않고 하나 더 넣을 자리가 있는가
rng = np.random.default_rng(3); db = sorted(dbl); ok1 = []; 
for _ in range(1000):
    occ = H[[p[rng.integers(2)] for p in db]]; n, d, dl = cand(P0, occ); ok1.append(int((dl > 1.8).sum()))
P(f'   짝마다 Li 하나인 배치 1000 개: 4.5 Å 안에서 1.8 Å 넘게 떨어진 빈 48h 자리 수 = 최대 {max(ok1)} (빈 자리는 다 짝의 맞은편이라 {HH.min():.2f} Å) → 이 자리표로는 후보가 있다. 사면체의 가운데를 자리로 쓰면 짝 안 거리가 1.78 Å 라 1.8 Å 문턱에 다 걸려 0 개가 된다: 되고 안 되고가 자리표에 달렸다')
for ion, k in (('Zn', 1), ('3+', 2), ('Ge', 3)): P(f'   {ion}: Li 자리 쪽 빼는 후보 (금속 둘레 첫 껍질 6 개에서 {k} 개) = {math.comb(6, k)}')
Lsite = Li[0]; dd = np.sort(np.linalg.norm((Li - Lsite) - np.round(Li - Lsite), axis=1) * a)[1:]; P(f'   Li 자리 둘레 Li 거리: {np.round(dd[:12], 2)}')
# 3. 결정 셀 부피 · k 간격
from ase.io import read as rd
b = rd(f'{R}/db/structures/li3ps4_mp-985583.cif')
P(f'3. β Li3PS4 의 부피: 파일 (mp-985583.cif) {b.get_volume():.2f} Å³ · 우리 DFT 로 푼 것 664.41 Å³ (도구가 쓰는 값) → {100 * (664.41 / b.get_volume() - 1):.2f} % 차')
dk = lambda V, n, prim: None
aL = (4 * 46.48146) ** (1 / 3); P(f'   Li2S 우리 기준 격자 {aL:.4f} Å · 기본 셀 4×4×4 의 k 간격 = {2 * math.pi * math.sqrt(3) / aL / 4:.3f} Å⁻¹ (축마다 |b|/n) · 도핑 셀 2×2×2 = {2 * math.pi / a / 2:.3f} Å⁻¹ · 6×6×6 = {2 * math.pi * math.sqrt(3) / aL / 6:.3f}')
# 4. 두 셀의 압력 고침: 셀마다 B 를 따로 바꾸면
PV = lambda p, V, B: p * p * V / (2 * B) / 160.21766
V = h.get_volume(); P(f'4. 압력 고침 P²V/2B · P 2 GPa · V {V:.0f}: B 21.7 → {PV(2, V, 21.7):.3f} · 32.5 → {PV(2, V, 32.5):.3f} eV → 두 셀의 B 를 따로 두면 D 가 ±{PV(2, V, 21.7) - PV(2, V, 32.5):.3f} · 한 셀만 눌리면 가운데에서 ±{(PV(2, V, 21.7) - PV(2, V, 32.5)) / 2:.3f} eV')
