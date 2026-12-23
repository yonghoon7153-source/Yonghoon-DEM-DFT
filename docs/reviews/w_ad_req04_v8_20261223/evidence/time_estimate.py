#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""등록 크기 (구 2,112 개) 침대 하나를 10 · 100 · 400 MPa 까지 누르는 데 걸리는 시간 어림 — v7.2 때와 같은 방법 (걸음 × 입자 ÷ 잰 빠르기).  [추정]

    python3 time_estimate.py > time_estimate.txt

등록 침대를 돌려 본 값이 아니다.  빠르기 = 클라우드 한 코어 · 구 1,000 개 · 다른 숫자 (v7.2 의 looks.txt ⑤).  멈춤마다의 충전율 = 작은 침대 (stops.txt · s1end_check.txt).
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "scripts"))
import req04_f0_runner as R  # noqa: E402
import req04_v8_press as P  # noqa: E402

num = R.registered_numbers()
N, d = num["N"], R.derive(num, 400)
SPEED = [(float(a), float(b)) for a, b in re.findall(r"쌓인 정도 \(질량 ÷ 상자\) ([\d.]+) .*?→ ([\d.e+]+) 입자", (ROOT / "docs/reviews/w_ad_req04_f0_runner_20261223/evidence/looks.txt").read_text(encoding="utf-8"))]
assert len(SPEED) == 7
PHI = {10: 0.601, 30: 0.630, 100: 0.736, 200: 0.877, 300: 0.965, 400: 1.013}                # 작은 침대의 질량 충전율 (10 · 30 · 200 = 누르는 도중 처음 닿은 기록 · 100 = 유지 끝 · 300 · 400 = 250 과 380 – 420 MPa 사이를 이은 값)
RECORD, SHORT, DENSE = 1.15, 1.25, 3.3e5                       # 기록 일 · 20 걸음씩 끊는 덧짐 · 잰 것보다 더 눌린 곳의 빠르기 (낮춰 잡음)


def speed(phi):
    if phi >= SPEED[-1][0]:
        return DENSE
    lo = [s for s in SPEED if s[0] <= phi] or [SPEED[0]]
    hi = [s for s in SPEED if s[0] > phi]
    (a, u), (b, v) = lo[-1], hi[0]
    return u if b == a or phi <= a else u + (v - u) * (phi - a) / (b - a)


solid = N * d["V0_um3"] / num["L_um"] ** 2
for stops in ((10, 100, 400), (10, 30, 100, 200, 300, 400)):
    H, steps, sec = d["H0_um"], 0.0, 0.0
    for stop, v in P.plan(stops):
        end = solid / PHI[stop]
        for k in range(20):
            n = (H - end) / 20 / (v * d["dt_us"])
            steps, sec = steps + n, sec + n * N / speed(solid / (H - (k + 0.5) * (H - end) / 20))
        slow = 0.1 * num["hold_S1_steps"] + 2.0e4 * (stop <= 30)                             # 목표압 앞에서 느려지는 몫 (작은 침대: 20 MPa 에서 2 × 10⁴ 걸음 · 위에서는 10⁴ 밑)
        n = num["hold_S1_steps"] + slow
        steps, sec, H = steps + n, sec + SHORT * n * N / speed(PHI[stop]), end
    h = RECORD * sec / 3600.0
    print(f"  멈춤 {' · '.join(map(str, stops))} MPa: {steps:.2e} 걸음 → 침대 하나 {h:.1f} 시간 (한 코어 · 기계 차를 보아 {0.8 * h:.1f}–{1.4 * h:.1f}) · 걸음 상한은 멈춤마다 {d['cap_S1']:.1e}")
print("  메모리: 침대 하나 0.1 GB 안 (구 1,000 개에서 0.02 GB) · 침대 아홉을 한꺼번에 = 코어 아홉 · 1 GB 안")
print("  면 · 몫 · 표: 상태 하나에 약 4 초 (구 2,028 개로 지어낸 구름에서 면 세기 3.3 초) · 상태 27–54 개 = 몇 분")
print("  당겨 보기 (있어도 되고 없어도 됨): 75,000 걸음 × 구 2,112 ÷ 10⁶ = 침대마다 약 3 분")
