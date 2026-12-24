#!/usr/bin/env python3
"""contact_gap.py — 면내 어긋남 카드 (초안 1) 의 흠을 기하만으로 확인한다 (에너지 계산 없음 · ase · numpy).
  python3 db/raw/dem_req03_gb_shift_card_check_2026_12_24/contact_gap.py      (저장소 맨 위에서)
① 면내 자리를 붙들어 둔 채 어긋나게 하면, 두 알갱이의 음이온 (S · Cl) 끼리 3.4 Å 보다 가까워지지 않으려고 얼마나 벌어져야 하나 (204 자리)
② 벌리지 않았을 때 다른 알갱이 원자가 1.5 Å 보다 가까운 자리가 몇인가
③ 접촉 하나 (DEM 의 대표 반지름 0.25 µm) 안에 모든 어긋남이 다 들어가려면 몇 도 틀어지면 되나
④ 평균을 낼 때 격자를 얼마나 성기게 해도 되나 (간격 지도에서 만든 0–1 사이의 흉내 값으로 본다 — 분리 일이 아니다)
⛔ 못 하는 것: 실제 분리 일 · 이완 뒤의 구조는 모른다. 딱딱한 공으로 본 기하다."""
import json, os
import numpy as np

SRC = "db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json"
d = json.load(open(SRC))["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], float); X = np.array([s["xyz"] for s in d["sites"]], float); S = np.array([s["species"][0]["element"] for s in d["sites"]])
c = M[2, 2]; t1, t2 = M[1, :2], (M[0] + M[1])[:2]                              # 짧은 두 벡터 = b · a + b
R = np.array([i * M[0, :2] + j * M[1, :2] for i in range(-3, 4) for j in range(-3, 4)])
top, bot, an = X[:, 2] > c - 8, X[:, 2] < 8, (S == "S") | (S == "Cl")


def rz(tau, A, B):      # A (아래 알갱이의 위끝) 와 B (위 알갱이의 아래끝 · 다음 셀) 의 면내 거리² (가장 가까운 상) · 높이 차
    v = X[B][None, :, :2] + tau - X[A][:, None, :2]
    return ((v[:, :, None] + R) ** 2).sum(-1).min(-1), X[B][None, :, 2] + c - X[A][:, None, 2]


def gap(tau, dmin=3.4):
    r2, z = rz(tau, top & an, bot & an); m = r2 < dmin ** 2
    return max((np.sqrt(dmin ** 2 - r2[m]) - z[m]).max(), -0.5) if m.any() else -0.5


def near(tau, e):
    r2, z = rz(tau, top, bot); return np.sqrt(r2 + (z + e) ** 2).min()


def grid(n, m, o=(0.0, 0.0)):
    return [((i + o[0]) / n) * t1 + ((j + o[1]) / m) * t2 for i in range(n) for j in range(m)]


G = grid(12, 17); g = np.array([gap(t) for t in G])
print(f"셀 넓이 {abs(np.linalg.det(M[:2, :2])):.2f} Å² · 짧은 두 벡터 {np.linalg.norm(t1):.2f} · {np.linalg.norm(t2):.2f} Å · 원자 {len(S)}")
print(f"① 필요한 벌어짐 (Å): 공개 구조 자리 {g[0]:.2f} (음수 = 필요 없음) · 가운데 {np.median(g):.2f} · 나쁜 쪽 10 % {np.percentile(g, 90):.2f} · 가장 큼 {g.max():.2f}")
for e in (0.0, 1.0):
    print(f"② {e:.1f} Å 벌렸을 때 다른 알갱이 원자가 1.5 Å 보다 가까운 자리 {sum(near(t, e) < 1.5 for t in G)} / 204")
for t, n in ((t1, "짧은 쪽"), (t2, "긴 쪽")):
    L = np.linalg.norm(t); print(f"③ 지름 5,000 Å 접촉에서 한 주기 ({n} {L:.2f} Å) 가 다 들어가는 비틀림 {np.degrees(L / 5000):.3f}° · 한 줄에 셀 {int(5000 / L)} 개")
f = lambda q: np.exp(-np.clip(q, 0, None))
ref = f(np.array([gap(t) for t in grid(48, 68)])).mean(); rng = np.random.default_rng(3)
for n, m in ((12, 17), (6, 9), (4, 6)):
    q = np.array([f(np.array([gap(t) for t in grid(n, m, o)])).mean() for o in rng.random((12, 2))])
    print(f"④ {n} × {m} = {n * m} 자리: 흉내 값의 평균이 촘촘한 격자와 {np.abs(q - ref).max():.3f} 안 (시작 자리를 열두 번 바꿔 가며)")
k = bot | top
print(f"경계에서 8 Å 안의 원자 {int(k.sum())} (" + " · ".join(f"{e} {int((k & (S == e)).sum())}" for e in ("Li", "P", "S", "Cl")) + f") · 나머지 {int((~k).sum())}")
