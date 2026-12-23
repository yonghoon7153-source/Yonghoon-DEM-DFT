#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""F0 가 걸리는 시간 어림 — 등록 걸음 × 입자 ÷ 잰 빠르기 (looks.txt ⑤ · 클라우드 기계의 한 코어 · 다른 일과 나눠 쓰는 중).  [추정]

    python3 time_estimate.py > time_estimate.txt

등록 침대를 돌려 본 값이 아니다.  되돌아옴 · 구동압까지의 거리는 모르므로 범위로 적는다.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "scripts"))
import req04_f0_runner as R  # noqa: E402

num = R.registered_numbers()
N = num["N"]
MDR = [(float(a), float(b)) for a, b in re.findall(r"쌓인 정도 \(질량 ÷ 상자\) ([\d.]+) .*?→ ([\d.e+]+) 입자", (Path(__file__).with_name("looks.txt")).read_text(encoding="utf-8"))]      # looks.txt ⑤: 쌓인 정도 → 입자·걸음/초
assert len(MDR) == 7
RECORD = 1.15                                                  # 기록 일 (겹침 다시 세기) 의 몫
SHORT = 1.25                                                   # 20 걸음씩 끊어 도는 구간의 덧짐
BPM = 1.0e6                                                    # 결합 격자 2,016 개 · 20 걸음씩


def speed(phi):
    """그 쌓임까지 고르게 눌러 갈 때의 평균 빠르기 (잰 구간의 조화 평균)."""
    use = [v for p, v in MDR if p <= phi + 1e-9] or [MDR[0][1]]
    return len(use) / sum(1.0 / v for v in use)


print(f"구 {N} 개 · 한 침대 = 코어 하나 · [추정]")
total = 0.0
for P, phi, back in ((400, 1.0, (0.05, 0.12)), (100, 0.86, (0.02, 0.06)), (10, 0.78, (0.0, 0.02))):
    d = R.derive(num, P)
    H = N * d["V0_um3"] / num["L_um"] ** 2 / phi                # 등록 창의 위 끝 (가장 오래 걸리는 쪽) 까지 눌렀을 때의 높이
    s1 = (d["H0_um"] - H) / (d["v_S1"] * d["dt_us"])
    hold = num["hold_S1_steps"]
    s2 = [x * H / (num["v_S2"] * d["dt_us"]) + num["settle_S2_steps"] for x in back]
    v = speed(phi)
    dense = [q for p, q in MDR if p <= phi + 1e-9][-1]
    t = [RECORD * N * (s1 / v + SHORT * hold / dense + x / dense) / 3600.0 for x in s2]
    worst = RECORD * N * (d["steps_S1"] / v + s2[1] / dense) / 3600.0
    print(f"  {P:>3} MPa: S1 {s1:.2e} 걸음 (등록 상한 {d['cap_S1']:.2e}) · 유지 {hold} · S2 {s2[0]:.1e}–{s2[1]:.1e} 걸음 → {t[0]:.1f}–{t[1]:.1f} 시간 (등록 기대 걸음 = 완전 치밀까지면 {worst:.1f})")
    total += t[1]
print("  F0-1 · F0-2: 1 분 안 · F0-5: 1 분 안")
print(f"  F0-6: 침대마다 1 × 10⁴ 걸음 × 1–2 번 → 셋 합쳐 {3 * N * 1e4 / BPM / 60:.1f}–{6 * N * 1e4 / BPM / 60:.1f} 분")
dt = R.bond_type(num, "0.45", num["W_F07"], 0.0).T_b_us / 200
for name, steps in (("보통 (구동압까지 2 × 10⁴ 걸음 + 유지 둘)", 4e4), ("상한 (되돌아옴 0.9 µm 를 다 내려갈 때의 3 배)", 3 * (0.9 / (num["v_S4"] * dt) + 2e4))):
    print(f"  F0-7: {name} → 침대 하나 {N * steps / BPM / 3600:.2f} 시간 · 셋 {3 * N * steps / BPM / 3600:.1f} 시간  (dt {dt * 1e6:.1f} ps · 결합 반지름 0.45 µm 일 때)")
