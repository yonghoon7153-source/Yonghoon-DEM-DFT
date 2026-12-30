"""R3 – R6 이 서로 맞물리는지 — 지어낸 오차로 본다 (agy P0-4 · P1-2 · Codex P1-1 · Q5). 확률과 개수만 찍는다.
  python3 -B kb/reviews/claude_HC_repro_2026_12_30/repro_rules.py"""
import itertools, os, sys, types
import numpy as np
R = os.environ.get("HC_REPO") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); os.chdir(R); sys.path.insert(0, os.path.join(R, "tools/doping"))
import li2s_stage1 as T
a = types.SimpleNamespace(expect_seal="0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe", expect_plan=None, cmd="read", manifest=None)
for k in ("shard", "run", "raw", "out", "selftest"): setattr(a, k, None)
ctx, src, plan = T._open(a); run = T.load_raw(ctx, src, plan, "db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0")
TOP = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]; TIE = 0.05; rng = np.random.default_rng(1230); N = 50000
def key(k, n):
    e2, e3 = run.e2(k, n)["E2"]["value"], run.e3(k, n); return -e2 + e3["E3_far_KRA"]["value"]       # 여섯 다 이 항이 정한다 (repro_size.py 3)
K = {n: np.array([key(k, n) for k in TOP]) for n in (3, 4)}
def hold(d3, m):
    """R6: 3×3×3 의 UMA 에서 0.05 eV 넘게 갈린 쌍이 0.05 eV 넘게 뒤집힌 것이 없나 → 참 = '유지'."""
    k3 = K[3][:m]; q = k3 + d3[:, :m]; bad = np.zeros(len(q), bool)
    for i, j in itertools.permutations(range(m), 2):
        if k3[i] < k3[j] - TIE: bad |= q[:, i] > q[:, j] + TIE
    return ~bad
for m in (5, 6):
    e = rng.uniform(-.1, .1, (N, m)) + rng.uniform(-.1, .1, (N, m)); h = hold(e, m)
    print(f"도펀트 {m}: 축마다 허용 차 안에서 고르게 흔들면 (다 R3 을 지난다) R6 이 뒤집힘을 잡는 경우 {100 * (~h).mean():.0f} %")
    q4 = K[4][:m] + e; flip4 = np.zeros(N, bool); lost = np.zeros(N, bool)
    for i, j in itertools.permutations(range(m), 2):
        if K[4][i] < K[4][j] - TIE: flip4 |= q4[:, i] > q4[:, j] + TIE; lost |= q4[:, i] > q4[:, j] - TIE
    print(f"    R6 이 '유지' 라고 한 경우 가운데, 같은 오차를 4×4×4 값에 넣었을 때 거기서 갈린 짝이 뒤집힌 경우 {100 * flip4[h].mean():.0f} % · 하나라도 동점으로 묻힌 경우 {100 * lost[h].mean():.0f} %")
b = rng.normal(0, .08, (N, 1)) + rng.normal(0, .04, (N, 5)); f = rng.normal(0, .08, (N, 1)) + rng.normal(0, .04, (N, 5)); allbad = ((abs(b) > .1) | (abs(f) > .1)).all(1); h = hold(b + f, 5)
print(f"다섯에 같은 쪽 오차가 실리면 (같이 0.08 · 따로 0.04 eV): 다섯 다 R3 밖인 {allbad.sum()} 번 가운데 R6 이 '유지' 라고 한 경우 {100 * h[allbad].mean():.0f} %")
d = 0.1; print(f"개정 B (원소마다 변화의 차 ≤ {d}): Mg −0.9d · Zn +0.9d 를 넣으면 둘 다 지나는데 두 원소의 차는 {1.8 * d:.2f} eV 움직인다 — UMA 가 큰 셀에서 벌린 차보다 {'크다' if 1.8 * d > (K[4][3] - K[4][0]) - (K[3][3] - K[3][0]) else '작다'}")
print("안장점에 남은 힘 (조화 어림 ½F²/k): 원자 하나의 최대로만 자르면")
for lab, F, k in (("원자 10 개 · 0.20 eV/Å · k 2 eV/Å²", [.20] * 10, 2.0), ("원자 10 개 · 0.24 eV/Å · k 2 eV/Å²", [.24] * 10, 2.0), ("원자 1 개 · 0.25 eV/Å · k 2 eV/Å²", [.25], 2.0)):
    print(f"  {lab}: 최대 {max(F):.2f} (문턱 0.25 안) · 에너지 차 {sum(x * x for x in F) / 2 / k:.3f} eV · 힘의 제곱합의 제곱근 {np.sqrt(sum(x * x for x in F)):.2f}")
