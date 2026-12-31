"""hold_chance.py — 기준 확인을 '여섯 짝 다' 로 볼 때와 '재는 양마다' 로 볼 때, Na⁺ 의 짝 열다섯이 통째로 막힐 확률을 어림한다 (표준 라이브러리만 · ≈ 20 초).
⚠ 오차의 크기는 agy 의 회신이 가정한 세 경우 그대로다 — 잰 값이 아니다. 셈은 우리가 따로 했다.
가정: 기준 분자 넷 = 다 같이 흔들리는 몫 + 저마다의 몫 (문턱 0.08 V) · 방법 둘 × 세 분자의 닫힌 꼴 b 와 고비 t = 저마다 따로 흔들린다 (분자끼리의 차 셋이 다 0.10 eV 안이어야 넘는다).
"""
import random

random.seed(1); N, g = 200000, random.gauss
CASES = (("작게", 0.02, 0.03, 0.035, 0.050, 0.035, 0.045), ("보통", 0.03, 0.04, 0.045, 0.075, 0.045, 0.060), ("크게", 0.04, 0.05, 0.055, 0.095, 0.055, 0.075))
near = lambda s: (lambda e: max(e) - min(e) <= 0.10)([g(0, s) for _ in range(3)])
print("오차를 잡는 크기 | 여섯 짝 다 볼 때 전위도 장벽도 막힘 | 양마다 볼 때 전위가 막힘 | 양마다 볼 때 장벽이 막힘")
for name, com, ind, vb, vt, mb, mt in CASES:
    six = one = 0
    for _ in range(N):
        c = g(0, com)
        if any(abs(c + g(0, ind)) > 0.08 for _ in range(4)):
            continue
        b = near(vb) and near(mb); one += b; six += b and near(vt) and near(mt)
    print(f"{name} | {100 * (1 - six / N):.0f} % | {100 * (1 - one / N):.0f} % | {100 * (1 - six / N):.0f} %")
