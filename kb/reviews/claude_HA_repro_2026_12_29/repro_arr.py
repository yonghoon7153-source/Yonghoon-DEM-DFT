#!/usr/bin/env python3
"""HA 재현 3 — 배치의 가짓수 · 판정 폭 · 조화 진동의 몫 · 병진 채움. 리뷰어의 코드는 쓰지 않았다. 에너지 계산 0 건.
python3 repro_arr.py"""
import math, itertools
P = lambda *a: print(*a)
kB = 8.617333e-5; T = 823; kT = kB * T; lnC = lambda n, k: math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) if 0 <= k <= n else -math.inf
M = (('Zn', 2), ('3+', 3), ('Ge', 4)); f = lambda v: ' / '.join(f'{x:+.3f}' for x in v)
# 카드의 네 셈: F_P − F_L = −kT [ln W_P − ln W_L]. 금속 자리: P 4 · Li 48. 빈자리 C(m, q−1). Li: (가) 넣은 Li 을 C(n, 5−q) 로 · 바탕 0.15–0.35 / (나) Li 마다 늘 0.56
C7 = -.28; per = -C7 / kT / 7; P(f'1. 카드의 셈을 다시 (823 K · kT {kT:.5f} eV) · Li7PS6 배치 몫 −0.28 eV 를 Li 하나로 나누면 {per:.3f} k')
def ga(q, m, n, bg): return -kT * (math.log(4) + lnC(n, 5 - q) + bg * (29 - q) - math.log(48) - lnC(m, q - 1) - bg * (24 - q))
def na(q, m, s=per): return -kT * (math.log(4) + s * (29 - q) - math.log(48) - lnC(m, q - 1) - s * (24 - q))
#  (가) 의 n 과 바탕은 Li7PS6 (Li 넷이 더 든 셀) 이 −0.28×4 가 되게 맞춘다: 28 bg + ln C(n,4) = 4×0.28/kT
bgs = {n: (4 * .28 / kT - lnC(n, 4)) / 28 for n in (16, 48, 12)}; P('   (가) 의 바탕 Li 몫:', {k: round(v, 2) for k, v in bgs.items()})
rows = {}
for nm, m, ns in (('(가) 흩어진 빈자리', 23, (16, 48)), ('(가) 묶인 빈자리', 5, (16, 48, 12))):
    for n in ns: rows[f'{nm} n={n}'] = [ga(q, m, n, bgs[n]) for _, q in M]
rows['(나) 묶인 빈자리 m=5'] = [na(q, 5) for _, q in M]; rows['(나) 흩어진 빈자리 m=23'] = [na(q, 23) for _, q in M]
rows['(나) 빈자리 항을 뺌'] = [-kT * (math.log(4 / 48) + per * 5)] * 3
#  대칭으로 세면: 짝 24 개에 Li 하나씩이 바탕 → Li 쪽 빈 짝 C(23,q−1) · P 쪽 두 번 찬 짝 C(24,5−q)
rows['(나) 두 쪽 다 셈 (빈 짝 · 찬 짝)'] = [na(q, 23) - kT * lnC(24, 5 - q) for _, q in M]
#  고른 격자 기체: N 자리에 Li 을 아무렇게나 (겹침 없음)
for N in (48, 72): rows[f'고른 격자 기체 N={N}'] = [-kT * (math.log(4) + lnC(N, 29 - q) - math.log(N) - lnC(N - 1, 24 - q)) for _, q in M]
#  짝마다 많아야 하나 (24 짝 × 2 자리) 를 넘는 Li 은 둘째 꼴의 구멍 48 에
P('   F_P − F_L (eV · 823 K)      Zn / 3가 / Ge')
for k, v in rows.items(): P(f'   {k:28s} {f(v)}')
four = [k for k in rows if k.startswith('(가)') or 'm=' in k]; lo = [min(rows[k][i] for k in four) for i in range(3)]; hi = [max(rows[k][i] for k in four) for i in range(3)]
P(f'   카드의 셈들의 끝: 낮은 {f(lo)} · 높은 {f(hi)} · 가운데 {f([(a + b) / 2 for a, b in zip(lo, hi)])} (카드 0.00/+0.15/+0.28 · 끝 −0.21…+0.20 · −0.01…+0.37 · +0.09…+0.51)')
al = [k for k in rows]; lo2 = [min(rows[k][i] for k in al) for i in range(3)]; hi2 = [max(rows[k][i] for k in al) for i in range(3)]; P(f'   여기 적은 셈 전부의 끝: 낮은 {f(lo2)} · 높은 {f(hi2)} → 가운데에서 가장 멀리 {f([(b - a) / 2 for a, b in zip(lo2, hi2)])}')
# 2. 판정 폭
q = lambda *x: math.sqrt(sum(y * y for y in x)); sh = (.20, .12, .10, .10, .10, .05, .05)
P(f'2. W: 일곱 몫의 제곱합 {q(*sh):.4f} · 배치를 뺀 여섯 {q(*sh[1:]):.4f} · 그대로 더하면 {sum(sh):.2f} · 배치만 그대로 더하면 {.20 + q(*sh[1:]):.3f}')
for g1, g2 in ((.14, .14), (.30, .30), (.10, .10)):
    gap = q(g1, g2); mine = q(max(.20, gap), *sh[1:]); agy = q(.20, *sh[1:5], sh[6], g1, g2); P(f'   틈 {g1:.2f}/{g2:.2f}: 개정 C 의 식 (배치 몫을 바꿔 넣음) W {mine:.3f} · 배치 몫을 두고 더하면 {agy:.3f}')
# 3. 조화 진동 하나의 자유에너지 · 0.5 THz 바닥 · 병진 채움
h = 4.135667e-15
F = lambda nu, T=823: .5 * h * nu * 1e12 + kB * T * math.log(1 - math.exp(-h * nu * 1e12 / (kB * T)))
P('3. 진동 하나의 자유에너지 823 K (eV):', ' · '.join(f'{nu} THz {F(nu):+.3f}' for nu in (.2, .5, 1, 1.5, 2, 3, 5)))
P(f'   0.5 THz 바닥에 걸린 모드 하나가 1.5 THz 였다면 {F(.5) - F(1.5):+.3f} eV 가 더해진다')
#  병진 셋을 버릴 때 · 채울 때: 진짜 음향 가지는 격자 크기의 파장까지 이어진다 (디바이). 화학식 하나에 버려지는 모드 수 × (평균 모드 − 음향 모드)
def mean_ac(nuD, n=4000):  # 디바이 분포 g ∝ ν² 를 0..nuD 까지
    s = 0
    for i in range(n): x = nuD * ((i + .5) / n) ** (1 / 3); s += F(x)
    return s / n
P('   Γ 만 볼 때 빠지는 모드 (화학식당): Li7PS6 56 원자 셀 %.3f · β 128 원자 셀 %.3f · Li2S 96 원자 셀 %.3f · 도핑 셀 하나에 3 (두 자리에서 지워진다)' % (3 / 4, 3 / 16, 3 / 32))
for av in (-.10, -.12):
    for nuD in (1.5, 2.0, 2.5):
        d = mean_ac(nuD) - av; n7, nb, nl = 3 / 4, 3 / 16, 3 / 32
        P(f'   보통 모드 평균 {av:+.2f} eV · 음향 {nuD} THz 까지: 버리면 X 가 {-(n7 - nb - 2 * nl) * mean_ac(nuD):+.3f} · 평균으로 채우면 {-(n7 - nb - 2 * nl) * d:+.3f} eV/화학식 → D* 로는 두 배와 β 셋 때문에 {2 * (n7 - nb - 2 * nl) * d * 1 + 0:+.3f} 쯤')
    
# 4. 쌍극자: 정육면체로 늘어놓은 쌍극자의 격자 합 (금속박 경계). 2×1×1 은 정육면체가 아니다
import numpy as np
def ew(cell, p, eta=None):  # 쌍극자 하나와 그 되풀이의 에너지 (eV, p 는 e·Å) · 금속박 경계
    V = abs(np.linalg.det(cell)); B = 2 * np.pi * np.linalg.inv(cell).T; a = 5 / V ** (1 / 3); ke = 14.399645; E = 0
    for n in itertools.product(range(-4, 5), repeat=3):
        if n == (0, 0, 0): continue
        R = np.dot(n, cell); r = np.linalg.norm(R); e = math.erfc(a * r); g = math.exp(-a * a * r * r)
        B1 = e / r ** 3 + 2 * a / math.sqrt(math.pi) * g / r ** 2; C1 = 3 * e / r ** 5 + 2 * a / math.sqrt(math.pi) * (2 * a * a + 3 / r ** 2) * g / r ** 2
        E += .5 * ke * (p @ p * B1 - (p @ R) ** 2 * C1)
    for n in itertools.product(range(-9, 10), repeat=3):
        if n == (0, 0, 0): continue
        G = np.dot(n, B); g2 = G @ G; E += .5 * ke * 4 * np.pi / V * math.exp(-g2 / 4 / a / a) / g2 * (p @ G) ** 2
    return E - ke * 2 * a ** 3 / 3 / math.sqrt(math.pi) * (p @ p)
L = 10.0551; one = ew(np.eye(3) * L, np.array([1., 0, 0]))
P('4. 쌍극자 1 e·Å 의 되풀이 에너지 (유전 상수 1): 1×1×1 %.4f eV · 2×2×2 %.4f (비 %.3f) · 2×1×1 에서 긴 쪽 %.4f · 짧은 쪽 %.4f (비 %.2f · %.2f)' % (one, ew(np.eye(3) * 2 * L, np.array([1., 0, 0])), ew(np.eye(3) * 2 * L, np.array([1., 0, 0])) / one, ew(np.diag([2 * L, L, L]), np.array([1., 0, 0])), ew(np.diag([2 * L, L, L]), np.array([0, 1., 0])), ew(np.diag([2 * L, L, L]), np.array([1., 0, 0])) / one, ew(np.diag([2 * L, L, L]), np.array([0, 1., 0])) / one))
