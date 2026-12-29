#!/usr/bin/env python3
"""HA 재현 1 — 눈금 · 판정선 · 배치 셈 · 폭. 리뷰어의 코드는 쓰지 않았다. 에너지 계산 0 건 (식과 카드의 숫자만).
python3 repro_thermo.py          (numpy · scipy)"""
import itertools, math
from fractions import Fraction as Fr
import numpy as np
from scipy.optimize import linprog
from scipy.special import gammaln
kB = 8.617333e-5; kT = lambda T: kB * T
P = lambda *a: print(*a)
# ── 1. 눈금: 같은 논문의 네 수가 닫히는가 (g = −X − C7 + h) ─────────────────────────────────────────
P('1. 닫힘 g = −X − C7 + h (eV/식)')
for name, X, C7, h, g in (('카드 723 K', .09, None, -.04, .06), ('카드 823 K', .07, -.28, -.07, .11),
                          ('그림 S7 723 K', .1465, -.2723, -.0659, .0599), ('그림 S7 823 K', .1370, -.3411, -.0954, .1087)):
    if C7 is None: P(f'   {name}: 카드에 C7 없음'); continue
    P(f'   {name}: −X − C7 + h = {-X - C7 + h:+.3f} · 적힌 g {g:+.3f} · 어긋남 {-X - C7 + h - g:+.3f}')
P('   공개 원고만으로: 전체 차 (그림 2a) −0.109 / −0.180 · C7 (그림 13 의 직접 차 −0.213 @640 K 를 S 0.65–0.70 meV/K 로 늘리면 −0.267 / −0.335) · Cβ −0.018 / −0.026')
for T, tot, C7, Cb in ((723, -.109, -.267, -.018), (823, -.180, -.335, -.026)): P(f'     X({T}) = {tot - C7 + Cb:+.3f}  (S7 를 읽은 값 {dict([(723, .1465), (823, .1370)])[T]:+.3f} · 카드 {dict([(723, .09), (823, .07)])[T]:+.2f})')
P('   X 만 바꾸면 D* 가 움직이는 양 = 2 ΔX: 723 K %+.3f · 823 K %+.3f eV/M' % (2 * (.1465 - .09), 2 * (.1370 - .07)))
# ── 2. 항등식 D* + 4ε* = D_T + 4ε_raw ─────────────────────────────────────────────────────────────
rng = np.random.default_rng(1); worst = 0
for _ in range(2000):
    PM, LM, A, B, C, H, U, XK = rng.normal(size=8); D = PM + B - LM - 4 * A; X = U - B - 2 * A; eps = B + A + C - H
    Ds, es = D + 2 * (XK - X), eps - .5 * (XK - X); worst = max(worst, abs(Ds + 4 * es - D - 4 * eps))
    assert abs(Ds - (PM - LM + 3 * B - 2 * U + 2 * XK)) < 1e-9
P(f'2. D* + 4ε* = D_T + 4ε_raw : 가장 큰 어긋남 {worst:.1e} · D* = P − L + 3B − 2U + 2X_Kam (Li2S 가 지워진다) 확인')
# ── 3. 판정선 (선형 계획) ─────────────────────────────────────────────────────────────────────────
def rng4ab(eps, g, extra=()):  # a = G(Li2S)−μ, b = G(Li3PS4)−μ, c = G(LiCl)−μ ≥ 0 · a+b+c = ε · 2a+b ≥ g · extra: (ca, cb, cc, rhs) : ca a + cb b + cc c ≥ rhs
    A_ub = [[-2, -1, 0]] + [[-x[0], -x[1], -x[2]] for x in extra]; b_ub = [-g] + [-x[3] for x in extra]; r = []
    for s in (1, -1):
        q = linprog([4 * s, -s, 0], A_ub=A_ub, b_ub=b_ub, A_eq=[[1, 1, 1]], b_eq=[eps], bounds=[(0, None)] * 3, method='highs')
        if q.status != 0: return None
        r.append(s * q.fun)
    return r
bad = n = empty = 0
for eps in np.arange(.02, .421, .02):
    for g in np.arange(0, .301, .02):
        r = rng4ab(eps, g); n += 1
        if r is None: empty += 1; assert eps < g / 2 + 1e-9; continue
        lo, hi = max(-eps, 5 * g - 6 * eps), 4 * eps; bad += abs(r[0] - lo) > 1e-7 or abs(r[1] - hi) > 1e-7
P(f'3. 네 상: 4a − b 의 구간 = [max(−ε, 5g − 6ε), 4ε] — {n} 조합 가운데 빈 영역 {empty} (다 ε < g/2) · 식과 다른 것 {bad}')
#   Cl 이 적은 argyrodite A(y) = Li(6+y)PS(5+y)Cl(1−y): (1+... ) Li3PS4 + (1.5+y ...)  → y=0.5: Li6.5PS5.5Cl0.5 = Li3PS4 + 1.5 Li2S + 0.5 LiCl
r0 = rng4ab(.20, .1087); r1 = rng4ab(.20, .1087, extra=[(1.5, 1, .5, .285)])
P(f'   ε 0.20 · g 0.109: 4a − b ∈ [{r0[0]:.3f}, {r0[1]:.3f}] · 거기에 Li6.5PS5.5Cl0.5 (ε_x 0.285) 를 넣으면 [{r1[0]:.3f}, {r1[1]:.3f}] → D* −0.55 에서 P − L 의 가장 낮은 값 {-.55 + r1[0]:+.2f} (줄 ④ 인데 뒤집힌다)')
P('   그 예에서 호스트는 아직 안정한가: Li6.5PS5.5Cl0.5 가 2 H → … 로 갈라지지 않는 여유: ε − (ε_x + ε_x\')/2 꼴은 Cl 이 많은 쪽이 없으면 걸리지 않는다. 뒤집히는 조건 t > (ε + 2g)/5 = %.3f, 이 예의 t = (ε_x − ε)/0.5 = %.3f' % ((.20 + 2 * .1087) / 5, (.285 - .20) / .5))
# ── 4. 남는 호스트가 있어야 하는 한도 ─────────────────────────────────────────────────────────────────
P('4. 물질 수지: 금속 하나에 남는 호스트 1/x − 4. L→P 는 호스트 4 개, P→L 는 1 개 (Li2S 로) 나 6 개 (Li7PS6 로) 를 쓴다 → x ≤ ' + ' · '.join(str(Fr(1, 4 + k)) for k in (4, 1, 6)) + ' (우리 셀은 x = 1/4 → 남는 호스트 0)')
# ── 5. MPS4 가 섞여 나올 때 ───────────────────────────────────────────────────────────────────────
el = lambda **k: np.array([k.get(x, 0) for x in ('Li', 'M', 'P', 'S', 'Cl')], float)
x = .1; lhs = el(Li=6 - 3 * x, M=x, P=1, S=5, Cl=1); rhs = (1 - x) * el(Li=6, P=1, S=5, Cl=1) + x * el(M=1, P=1, S=4) + x * el(Li=2, S=1) + x * el(Li=1, Cl=1)
P('5. Li(6−3x)M(x)PS5Cl = (1−x) 호스트 + x MPS4 + x Li2S + x LiCl : 원자 수 맞음 %s → 남은 M 은 a = c = 0, b = ε 에서 P − L = D* − ε (Li 식의 D* + 4ε 가 아니다)' % np.allclose(lhs, rhs))
