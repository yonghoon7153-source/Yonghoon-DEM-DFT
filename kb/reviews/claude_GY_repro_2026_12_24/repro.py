#!/usr/bin/env python3
"""GY (Ag–C 리튬 확산 카드) 회신의 지적을 우리 코드로 다시 본다. 리뷰어의 스크립트를 쓰지 않는다 — 셈법도 다르게 했다.
  python3 kb/reviews/claude_GY_repro_2026_12_24/repro.py            → 항목마다 ✅ (지적대로 재현) / ⛔ (재현 안 됨) · repro.json
합성 숫자 (R1 · R2 · R4) 는 규칙의 허점을 보이는 예이지 물질의 값이 아니다. 에너지 계산 0 건."""
import csv
import importlib.util
import itertools
import json
import math
import os
import sys
from fractions import Fraction
import numpy as np
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
P = lambda *a: os.path.join(ROOT, *a)
CARD = json.load(open(P("db/properties/agc_li_diffusion_estimand_2026_12_23.json"), encoding="utf-8"))
OUT, BAD = {}, []


def mod(name, path):
    s = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


def item(key, ok, **facts):
    OUT[key] = {"재현": bool(ok), **facts}
    if not ok: BAD.append(key)
    print("✅" if ok else "⛔", key, json.dumps(facts, ensure_ascii=False)[:420])


# R1 — 카드의 운반자 규칙 (Q 가 낮은 쪽 · E_m 도 그 운반자의 값) 으로 창의 두 끝만 보면 통과하지만 안에서 E_m 순서가 뒤집히는 예
F = Fraction
A = {"+": (F("0.50"), F("0.12")), "-": (F("0.54"), F("0.37"))}      # (0 V 의 Q, E_m)
B = {"+": (F("0.75"), F("0.24")), "-": (F("0.87"), F("0.49"))}
def pick(X, phi):
    q = {"+": X["+"][0] + phi, "-": X["-"][0] - phi}
    c = min(q, key=q.get); return c, q[c], X[c][1]
def order(phi):
    a, b = pick(A, phi), pick(B, phi); return a[0] + b[0], a[1] - b[1], a[2] - b[2]
lo, hi = F(0), F("0.072")
inside = [order(lo + (hi - lo) * k / 200) for k in range(201)]
ends_ok = order(lo)[1] <= -F("0.10") and order(hi)[1] <= -F("0.10") and order(lo)[2] <= -F("0.10") and order(hi)[2] <= -F("0.10")
flips = [k for k, r in enumerate(inside) if r[2] >= F("0.10")]
same_carrier = all(A[s][1] - B[s][1] <= -F("0.10") for s in "+-")      # 고친 규칙: 같은 운반자끼리
item("R1_운반자를_Q로_고르면_E_m_순서가_창_안에서_뒤집힌다", ends_ok and flips and same_carrier,
     끝_0V=[order(lo)[0], float(order(lo)[1]), float(order(lo)[2])], 가운데_0p04V=[order(F("0.04"))[0], float(order(F("0.04"))[1]), float(order(F("0.04"))[2])],
     끝_0p072V=[order(hi)[0], float(order(hi)[1]), float(order(hi)[2])], 뒤집힌_구간_몫=round(len(flips) / 201, 2), 고친_규칙이면="같은 운반자끼리는 둘 다 A 가 낮다 (−0.12 · −0.12)")

# R2 — 이어짐: 대각선 홉 하나는 두 축에 다 닿지만 1 차원이다. 같은 성분 안의 병진 벡터의 계수 (rank) 로 세야 한다
def ranks(n, edges):
    """주기 그래프의 성분마다 닫힌 길이 만드는 병진의 계수 (0 · 1 · 2)."""
    adj = {i: [] for i in range(n)}
    for a, b, t in edges:
        adj[a].append((b, np.array(t))); adj[b].append((a, -np.array(t)))
    pos, out = {}, []
    for s in range(n):
        if s in pos: continue
        pos[s] = np.zeros(2, int); st, loops = [s], []
        while st:
            u = st.pop()
            for v, t in adj[u]:
                if v not in pos: pos[v] = pos[u] + t; st.append(v)
                else: loops.append(pos[u] + t - pos[v])
        L = np.array([x for x in loops if x.any()]) if any(x.any() for x in loops) else np.zeros((1, 2), int)
        out.append((int(np.linalg.matrix_rank(L)), bool(L[:, 0].any() and L[:, 1].any())))
    return out
diag, cross, split = ranks(1, [(0, 0, (1, 1))]), ranks(1, [(0, 0, (1, 1)), (0, 0, (1, -1))]), ranks(2, [(0, 0, (1, 0)), (1, 1, (0, 1))])
item("R2_이어짐의_정의", diag == [(1, True)] and cross[0][0] == 2 and max(r for r, _ in split) == 1,
     대각선_하나="두 축에 다 닿는데 계수 1", 대각선_둘="계수 2", 끊긴_x길과_y길="성분마다 계수 1 — 합쳐 2 로 세면 틀린다",
     카드의_글=CARD["2_그것을_재는_양"]["② E_perc (이어지는 높이)"][-60:])
omega = {-1: 0.12, 0: 0.0, 1: 0.10, 2: -0.04}
item("R2b_하나씩_넣고_빼면_둘_넣는_쪽이_낮은_것을_놓친다", omega[1] > omega[0] < omega[-1] and omega[2] < omega[0], 합성_eV=omega, 카드의_글=CARD["3_이_계에서_잘_정의되는가"]["호스트가 정해지나 (여기가 약하다 ①)"][60:150])

# R3 — 큰 셀과 작은 셀은 같은 (111) 이어도 덮임 · 두께가 다르다
cc = mod("cells_check", P("db/inputs/agc_li_diffusion_2026_12_23/cells_check.py"))
cells = json.load(open(P("db/inputs/agc_li_diffusion_2026_12_23/cells_check.json"), encoding="utf-8"))
unit = math.sqrt(3) / 2 * 4.30 ** 2
big = cells["contact_cells_uma"]["LiC6|Li3Ag(111)"][0]
nbig, nsmall = round(big["area_A2"] / unit), round(math.sqrt(3) / 2 * 8.60 ** 2 / unit)
item("R3_큰_셀과_작은_셀의_덮임", (nbig * 6, nsmall * 6, big["alloy_planes"]) == (78, 24, 11), 넓이_A2=[big["area_A2"], round(nsmall * unit, 1)], 면의_C=[nbig * 6, nsmall * 6], 합금_면_수=[big["alloy_planes"], 12])

# R4 — 닿지 않은 입자만으로 Maxwell 값을 넘는다: 직교 막대 셋을 합친 입자를 격자에 풀어 본다 (유한 부피 · CG)
def keff(N, L, w, k):
    import scipy.sparse as sp, scipy.sparse.linalg as sl
    x = (np.arange(N) + .5) / N - .5
    X = np.meshgrid(x, x, x, indexing="ij"); i, s = [abs(a) < L / 2 for a in X], [abs(a) < w / 2 for a in X]
    inc = (i[0] & s[1] & s[2]) | (s[0] & i[1] & s[2]) | (s[0] & s[1] & i[2])
    c = np.where(inc, k, 1.0); n = N ** 3; idx = np.arange(n).reshape(N, N, N)
    rows, cols, vals, rhs, face0 = [], [], [], np.zeros(n), None
    for ax in range(3):
        j = np.roll(idx, -1, ax); g = 2 * c * np.roll(c, -1, ax) / (c + np.roll(c, -1, ax))
        a, b, gg = idx.ravel(), j.ravel(), g.ravel()
        rows += [a, b, a, b]; cols += [a, b, b, a]; vals += [gg, gg, -gg, -gg]
        if ax == 0:
            jump = np.zeros((N, N, N)); jump[-1] = 1.0            # 주기 경계에서 전위가 1 떨어진다
            np.add.at(rhs, a, -(g * jump).ravel()); np.add.at(rhs, b, (g * jump).ravel()); face0 = (g, jump)
    M = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (n, n))
    d = sp.diags(1 / M.diagonal()); u, info = sl.cg(M, rhs, rtol=1e-7, maxiter=20000, M=d)
    U = u.reshape(N, N, N); g, jump = face0
    flux = g * (U - np.roll(U, -1, 0) + jump)            # 면마다 흐름 (전위차 + 경계의 1) — 단면마다 같아야 한다 (spread 로 확인)
    q = [float(flux[i].sum()) / N ** 2 * N for i in range(N)]
    return float(inc.mean()), float(np.mean(q)), float(np.ptp(q)), info
N, k = 50, 1e3
f, ke, spread, info = keff(N, 0.98, 0.24, k)
bound = 0.24 ** 2 / (0.02 + 0.98 / k); maxw = (1 + 2 * f) / (1 - f)
f0 = 3 * F("0.24") ** 2 * F("0.99") - 2 * F("0.24") ** 3; b0 = F("0.24") ** 2 / (F("0.01") + F("0.99") / 10 ** 6)
_, hom, hom_spread, _ = keff(12, 0.0, 0.0, 1.0)
item("R4_닿지_않은_입자도_Maxwell_값을_넘는다", info == 0 and spread < 1e-3 * ke and abs(hom - 1) < 1e-6 > hom_spread and ke > bound * 0.999 > maxw and float(b0) > 5.75,
     회신의_예={"f": float(f0), "Maxwell": round(float((1 + 2 * f0) / (1 - f0)), 3), "아래_한계": round(float(b0), 3)},
     우리가_푼_것={"격자": N, "틈": 0.02, "전도도비": k, "f": round(f, 4), "푼_값": round(ke, 3), "단면마다_다른_폭": round(spread, 6), "아래_한계": round(bound, 3), "Maxwell": round(maxw, 3)}, 균일한_매질의_점검=round(hom, 6))

# R5 — LiC6 0 단계 기준: 어느 자리에서 재나에 따라 ± 0.05 의 통과가 바뀐다
D = {r["id"]: r for r in json.load(open(P("db/properties/diffusion.json"), encoding="utf-8"))["results"]}
e, uma = D["lic6_0001_dft_scf"]["rel_energies_eV"], D["lic6_0001_uma"]["barrier_eV"]
fwd, low = max(e) - e[0], max(e) - min(e)
col = [float(r["LiC6_DFT_eV"]) for r in csv.DictReader(open(P("db/properties/li3n_barrier_origin.csv"), encoding="utf-8")) if r.get("LiC6_DFT_eV")]
item("R5_LiC6_기준의_정의", abs(fwd - uma) <= 0.05 < abs(low - uma), 출발점_기준=round(fwd, 4), 가장_낮은_점_기준=round(low, 4), 옛_UMA=uma, 차=[round(abs(fwd - uma), 4), round(abs(low - uma), 4)],
     카드의_0p290=f"li3n_barrier_origin.csv 의 이은 곡선 최댓값 {max(col):.4f} — 같은 일곱 점을 매끄럽게 이은 것이라 따로 잰 값이 아니다")

# R6 — 옛 그래핀 틈 DFT 는 D3 세 몸 항이 켜져 있다
note = json.dumps(json.load(open(P("db/properties/vgcf_hbn_neb.json"), encoding="utf-8")), ensure_ascii=False)
ours = json.dumps(CARD, ensure_ascii=False)
item("R6_옛_DFT_의_분산은_세_몸까지", "D3(BJ)+ATM(3체)" in note and "PBE + D3(BJ) 두 몸 · 52/520 Ry" in ours, 옛="D3(BJ) + ATM (dftd3_threebody 의 QE 기본값)", 카드="D3(BJ) 두 몸")

# R7 — 비직교 셀의 최단 거리
ad = mod("adatom", P("tools/neb_diffusion/adatom_diffusion.py"))
cell = np.array([[8.6, 0, 0], [4.3, 8.6 * math.sqrt(3) / 2, 0], [0, 0, 30.0]])
p = 0.49 * cell[0] + 0.25 * cell[1]
got = float(ad.pbc_xy_dist(p, np.zeros(3), cell))
true = min(np.linalg.norm((p + i * cell[0] + j * cell[1])[:2]) for i, j in itertools.product(range(-3, 4), repeat=2))
rng = np.random.default_rng(1); wrong = worst = 0
for _ in range(4000):
    q = rng.random(2) @ cell[:2]; g = float(ad.pbc_xy_dist(q, np.zeros(3), cell)); t = min(np.linalg.norm((q + i * cell[0] + j * cell[1])[:2]) for i, j in itertools.product((-1, 0, 1), repeat=2))
    wrong += g > t + 1e-6; worst = max(worst, g - t)
item("R7_비직교_셀의_이웃_거리", got > 4 > true, 함수가_낸_것=round(got, 3), 진짜=round(true, 3), 틀리는_몫=round(wrong / 4000, 3), 가장_큰_차_A=round(float(worst), 2))

# R8 — LiC12 의 빈 층까지 리튬을 넣어 셌다
rows = {}
for nm in ("LiC12|LiAg(110)", "LiC12|LiAg(111)"):
    x = cells["contact_cells_uma"][nm][0]; nP = round(x["area_A2"] / unit); alloy = x["atoms"] - nP * 20
    rows[nm] = [x["atoms"], nP * (3 * 6 + 1) + alloy]
item("R8_LiC12_원자_수", rows == {"LiC12|LiAg(110)": [500, 484], "LiC12|LiAg(111)": [392, 379]}, 적은_것과_맞는_것=rows)

# R9 — 2 단계 예산의 여유
cap = CARD["4b_비용과_상한"]["상한_GPU_시간"]["2 단계"]
item("R9_2단계_예산_여유", cap - (50 * 2.5 + 4 * 12) == 7 and 53 * 2.5 + 48 > cap, 상한_h=cap, 어림_h=50 * 2.5 + 48, SCF_셋을_더하면_h=53 * 2.5 + 48)

# R10 — 셀 맞춤의 종횡비 검사 · HS 의 끝값 · 카드 대조의 범위
over = []
for n in range(1, 61):
    for H in cc.sublattices(n):
        S = H @ cc.hexl(4.30).T; v1, v2 = cc._m.lagrange(S[0], S[1]); r = np.linalg.norm(v2) / np.linalg.norm(v1); r = max(r, 1 / r)
        if r > 2.6: over.append(n)
passed = []
keep, cc._m.hnf2 = cc._m.hnf2, cc.sublattices
try:
    for n, H, V in cc._m.reduced_supercells(cc.hexl(4.30), 60, 2.6):
        a, b = np.linalg.norm(V[:, 0]), np.linalg.norm(V[:, 1])
        if max(a, b) / min(a, b) > 2.6 + 1e-9: passed.append(n)
finally:
    cc._m.hnf2 = keep
item("R10_종횡비_검사가_긴_셀을_넘긴다", len(passed) > 0, 넘어간_긴_셀=len(passed), 까닭="lagrange 가 두 벡터를 바꿔 돌려주면 둘째/첫째가 1 보다 작아져 늘 통과한다", 카드가_쓰는_셀="상한 안 (회신의 gy_aspect.txt 와 같음)")
nan, zero = cc.hs_bounds(float("nan"), 1.0, 0.5), cc.hs_bounds(1e-20, 1.0, 0.0)
item("R10b_HS_끝값", any(math.isnan(v) for v in nan) and zero[1] != 1e-20, NaN_입력=[str(v) for v in nan], f0에서=list(zero))
fresh = json.load(open(P("db/inputs/agc_li_diffusion_2026_12_23/cells_check.json"), encoding="utf-8"))
mut = json.loads(json.dumps(CARD)); mut["machine_checks"]["order_min_eV"] = 0.01; mut["machine_checks"]["cost_cap_gpu_h"]["stage2"] = 1
try: same = cc.card_lines(fresh, CARD) == cc.card_lines(fresh, mut) == []
except Exception as ex: same = repr(ex)
item("R10c_카드_대조는_옮긴_수만_본다", same is True, 바꿔도_통과한_것=["순위 문턱 0.10 → 0.01", "2 단계 상한 180 → 1"])

json.dump(OUT, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "repro.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("재현 안 된 것:", BAD or "없음")
