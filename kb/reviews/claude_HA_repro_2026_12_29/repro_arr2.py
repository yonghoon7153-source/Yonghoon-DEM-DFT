"""배치 몫을 두 자리에 같은 잣대로 다시 센다 — 개정 1 의 '되돌아갈 셈'. python3 repro_arr2.py

세는 법: 호스트의 Li 24 개는 저마다 s·k 를 준다. Li 자리 쪽은 거기서 Li 이 q 개 빠지고 빈 짝 q−1 개가 갈 곳 (m) 을 센다. P 자리 쪽은 더 든 Li 5−q 개가 갈 곳 (n · 금속 곁이면 nb) 을 센다.
더 든 Li 하나가 곁에서 빼앗는 몫 c 는 Li7PS6 (더 든 Li 넷) 의 배치 자유에너지가 Kam 2023 의 값 (SI 그림 S7) 이 되게 정한다.
모르는 것 셋을 다 바꾼다: 호스트의 제 몫 (s — 카드의 −0.17 eV/화학식이면 0.40, 짝마다 두 곳을 똑같이 쓰면 ln 2) · 더 든 Li 의 자리 · 빈 짝과 더 든 Li 이 금속 곁에 묶이는가."""
from math import lgamma, log
KB = 8.617333e-5; lnC = lambda n, k: lgamma(n + 1) - lgamma(k + 1) - lgamma(n - k + 1)
C7 = {723: -0.2723, 823: -0.3411}                                # eV/화학식


def share(T, q, n, nb, m, s):
    """→ (F_P − F_L eV, c)"""
    kT = KB * T; c = (24 * s + lnC(n, 4) + 4 * C7[T] / kT) / 4
    return -kT * ((log(4) + 24 * s + lnC(nb, 5 - q) - (5 - q) * c) - (log(48) + (24 - q) * s + lnC(m, q - 1))), c


NM = (('Zn', 2), ('3가', 3), ('Ge', 4))
for T in (723, 823):
    kT = KB * T; R = {}
    print(f'{T} K (kT {kT:.4f} eV) · Li7PS6 의 배치 몫 {C7[T]:+.4f} eV/화학식 = Li 하나에 {-4 * C7[T] / kT / 28:.3f} k')
    for nm, s in (('호스트의 제 몫 −0.17 × T/823 (카드)', 0.17 * T / 823 / 6 / kT), ('짝마다 두 곳을 똑같이', log(2))):
        print(f'  {nm}: Li 하나에 {s:.3f} k · 호스트 {-6 * s * kT:+.3f} eV/화학식')
        for n, bs in ((16, (6, 16)), (48, (12, 48)), (12, (6, 12))):
            for nb in bs:
                for m in (5, 23):
                    v = {q: share(T, q, n, nb, m, s) for _, q in NM}
                    for q in v: R.setdefault(q, []).append(v[q][0])
                    print(f'    더 든 Li 의 자리 {n:2d} (쓰는 것 {nb:2d}) · 빈 짝의 자리 {m:2d}: ' + ' · '.join(f'{x} {v[q][0]:+.3f}' for x, q in NM) + f'   (c {v[2][1]:+.2f} k)')
    card = {723: (0.0, 0.13, 0.25), 823: (0.0, 0.15, 0.28)}[T]
    print('  두 끝: ' + ' · '.join(f'{x} {min(R[q]):+.2f} … {max(R[q]):+.2f} (가운데 {(min(R[q]) + max(R[q])) / 2:+.2f} ± {(max(R[q]) - min(R[q])) / 2:.2f} · 카드 {k:+.2f} ± 0.20)' for (x, q), k in zip(NM, card)))
