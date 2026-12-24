#!/usr/bin/env python3
"""repro.py — GZ 두 회신 (Codex · agy ⚑보조) 의 지적을 우리 코드로 다시 확인한다 (기하 · 산수 · 코드 길만 · UMA · DFT 0 건 · 분리 일 값 안 읽음).
  OPENBLAS_NUM_THREADS=1 python3 -B kb/reviews/claude_GZ_repro_2026_12_24/repro.py [저장소 뿌리]   → 같은 폴더의 repro.json (30 초쯤 · numpy · scipy · ase)
리뷰어의 스크립트는 쓰지 않는다. ⛔ 못 하는 것: 실제 g(τ) 는 모른다 — 숫자 예는 '규칙이 뒤집힐 수 있나' 를 보는 가짜 값이다."""
import json, math, os, sys
from collections import Counter
import numpy as np
from scipy.special import j1

ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
HERE = os.path.dirname(os.path.abspath(__file__)); O = {}
d = json.load(open(os.path.join(ROOT, "db/inputs/dem_req03_gb_sep_2026_12_07/source/010_0.25.json")))["relaxed_structures"]
M = np.array(d["lattice"]["matrix"], float); X = np.array([s["xyz"] for s in d["sites"]], float)
S = np.array([s["species"][0]["element"] for s in d["sites"]]); c = M[2, 2]; t1, t2 = M[1, :2], (M[0] + M[1])[:2]
A = abs(np.linalg.det(M[:2, :2])); B = np.array([t1, t2]); R3 = np.array([i * t1 + j * t2 for i in range(-5, 6) for j in range(-5, 6)])


def near2(v):                                   # 면내 벡터의 가장 가까운 상까지 거리² (t1 · t2 는 89° 라 ±2 면 넉넉하다 — ±5 로 본다)
    return ((v[..., None, :] + R3) ** 2).sum(-1).min(-1)


# ── Codex P0-1 · 한 접촉의 원판이 어긋남 칸을 얼마나 덮나 ────────────────────────────────
n = 700; u, v = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing="ij")
r = np.sqrt(near2(np.stack([u, v], -1).reshape(-1, 2) @ B)); a1, a2, a3 = np.linalg.norm(t1), np.linalg.norm(t2), np.linalg.norm(t2 - t1)
rho = lambda th: 2 * 2500 * math.sin(math.radians(th) / 2)
O["C-P0-1"] = {"덮인_면적": {f"{th:.3f}": round(float((r <= rho(th)).mean()), 4) for th in (0.08, 0.1, 0.116, 0.12, 0.15)},
               "피복_반지름_A": round(a1 * a2 * a3 / (2 * A), 4), "다_덮는_각": round(2 * math.degrees(math.asin(a1 * a2 * a3 / (2 * A) / 5000)), 5)}
q = 2 * math.pi * rho(0.1) * a1 / A; amp = 0.4 * 2 * j1(q) / q                   # g = 0.6 + 0.4 cos 2πv 의 원판 평균
O["C-P0-1"]["가짜_지도_평균 (0.1° · 중심 0 · ½)"] = [round(0.6 + amp, 4), round(0.6 - amp, 4)]
x, y = np.meshgrid(np.linspace(-1, 1, 1201), np.linspace(-1, 1, 1201)); k = x * x + y * y <= 1
P = np.stack([x[k], y[k]], -1) * rho(0.1); fv = (P @ np.linalg.inv(B))[:, 1]         # 원판 위 점의 t2 분율좌표 — 적분으로 되짚기
O["C-P0-1"]["같은_것을_점으로_적분"] = [round(float((0.6 + 0.4 * np.cos(2 * np.pi * (fv + s))).mean()), 4) for s in (0, .5)]

# ── Codex P0-2 · P0-4 · P0-5 ───────────────────────────────────────────────────
O["C-P0-2"] = {"따로_고른_간격의_평균": np.max([[.8, .1], [.1, .8]], 1).mean(), "같은_간격의_평균": float(np.mean([[.8, .1], [.1, .8]], 0).max())}
O["C-P0-4"] = {"평균": .625, "한꺼번에_떨어질_때의_최대 (√평균)": round(math.sqrt(.625), 4),
               "차례로 (첫 조각 0.25 가 √0.25 에서 · 남은 반이 1 에서)": [math.sqrt(.25), 0.5 * 1.0], "견줄_√0.5": round(math.sqrt(.5), 4)}
g = np.append(np.linspace(.42, .62, 53), 1.0); s = np.sort(g); t = s - .06
for i in (5, 26, 27, 53): t[i] = s[i]                                                # 아래에서 6 · 27 · 28 째와 공개 자리만 맞는 DFT
O["C-P0-5"] = {"δ": float(np.abs(s - t)[[5, 26, 27]].max()), "UMA_평균": round(float(s.mean()), 4), "DFT_평균": round(float(t.mean()), 4),
               "빠진_셋을_1_로": round(26.7 / 54, 4), "실제_1.2_면": round((23.7 + 3.6) / 54, 4)}

# ── 마스크 · 겹침 (Codex P1-1 · P1-4 / agy P0-3 · P0-5) ──────────────────────────────
mask = lambda cut, cc: (X[:, 2] < cut) | (X[:, 2] > cc - cut)
xyz = X[:, None] - X[None]; xy2 = near2(xyz[..., :2].reshape(-1, 2)).reshape(len(X), -1); dz = np.abs(xyz[..., 2]); dz = np.minimum(dz, c - dz)
D0 = np.sqrt(xy2 + dz ** 2); PS = [(i, j) for i in np.where(S == "P")[0] for j in np.where(S == "S")[0] if D0[i, j] < 2.4]
O["마스크"] = {f"{cut:.1f}": {"원자": int(mask(cut, c).sum()), "조성": dict(Counter(S[mask(cut, c)].tolist())),
                          "경계에_걸친_PS4": sorted({f"P{i}–S{j}" for i, j in PS if mask(cut, c)[i] != mask(cut, c)[j]})} for cut in (7.5, 8.0, 11.1)}
O["마스크"]["다시_고르면 (e 0.25 · 10 Å)"] = [int(mask(8, c + .25).sum()), int(((X[:, 2] < 8) | (X[:, 2] > c + 10 - 8)).sum())]
O["마스크"]["7.5_Å_둘레의_빈_층_A"] = [round(float(X[X[:, 2] < 7.5, 2].max()), 3), round(float(X[X[:, 2] > 7.5, 2].min()), 3)]
O["마스크"]["P–S_쌍"] = len(PS)
top, bot = X[:, 2] > c - 8, X[:, 2] < 8; an = (S == "S") | (S == "Cl")
G = [(i, j, i / 6 * t1 + j / 9 * t2) for i in range(6) for j in range(9)]


def cross(tau, m1, m2):                          # 아래 알갱이의 위끝 (m1) 과 다음 셀의 아래끝 (m2): 면내 거리² · 높이 차
    w = X[m2][None, :, :2] + tau - X[m1][:, None, :2]
    return near2(w.reshape(-1, 2)).reshape(w.shape[:2]), X[m2][None, :, 2] + c - X[m1][:, None, 2]


C = [cross(tau, top, bot) for _, _, tau in G]; dmin = lambda k, e: float(np.sqrt(C[k][0] + (C[k][1] + e) ** 2).min())
O["겹침 (< 1.5 Å 인 자리)"] = {f"{e:+.2f}": sum(dmin(k, e) < 1.5 for k in range(54)) for e in (-.25, 0, .25, .5, .75, 1.0)}
k13 = 1 * 9 + 3; O["겹침 (< 1.5 Å 인 자리)"]["(1,3)_최단 (0 · 0.75 · 1.00 Å)"] = [round(dmin(k13, e), 3) for e in (0, .75, 1.0)]


def gap(tau, dm=3.4):                            # 딱딱한 음이온 공으로 본 필요한 벌어짐
    r2, z = cross(tau, top & an, bot & an); m = r2 < dm ** 2
    return max(float((np.sqrt(dm ** 2 - r2[m]) - z[m]).max()), -.5) if m.any() else -.5


gg = np.array([gap(tau) for _, _, tau in G]); eg = np.arange(-.25, 3.01, .25)
er = np.array([max(min(e for e in eg if dmin(k, e) >= 1.5), .25 * round(max(gg[k], 0) / .25)) for k in range(54)])   # 카드: 1.5 Å 보다 가까운 e 는 건너뛴다
bad = [min(dmin(k, er[k] + s) for s in (-.5, -.25, 0, .25, .5)) for k in range(54)]
O["창"] = {"필요한 벌어짐이 1.25 Å 이상 (그대로 · 0.25 Å 칸으로 반올림)": [int((gg >= 1.25).sum()), int((er >= 1.25).sum())],
          "다섯 점 창에 1.5 Å 미만이 드는 자리": sum(b < 1.5 for b in bad), "가장_가까움_A": round(min(bad), 3),
          "주의": "강체로 가장 낮은 e 를 딱딱한 공이 필요한 벌어짐으로 대신 어림했다 — 실제로는 UMA 가 정한다"}

# ── agy P0-1 · DEM 식과 쪼개짐 역학 ───────────────────────────────────────────────
Es, a, W = 12.631e9, 250e-9, 1.0
dem, lefm = math.sqrt(2 * (2 * Es / (math.pi * a)) * W), math.sqrt(8 * math.pi * Es * W * a ** 3) / (math.pi * a * a)
P_ = lefm * math.pi * a * a; h = 1e-6; U = lambda r_: P_ ** 2 / (4 * Es * r_)                    # 붙은 반지름 r_ 의 탄성 에너지 (힘 고정)
rel = (U(a * (1 - h)) - U(a * (1 + h))) / (2 * h * a) / (2 * math.pi * a)                         # 수치 미분으로 되짚은 에너지 해방률
D = lambda b, th: b * 1e-10 / (2 * math.sin(math.radians(th) / 2)) * 1e9
O["A-P0-1"] = {"DEM_식 ÷ 테두리 균열 식": round(dem / lefm, 4), "수치로_본_G ÷ W (테두리 균열 하중에서 1 이어야)": round(rel, 5),
               "까닭": "DEM 식은 탄성 에너지 전체 ÷ 넓이 = W, 균열 식은 넓이를 조금 줄일 때의 변화 = W 다 — 힘으로 √2 배 다르다",
               "응집 구역 길이 nm (W 0.475 · 3 GPa)": round(math.pi / 8 * 2 * Es * .475 / (3e9) ** 2 * 1e9, 2),
               "비틀림_주기_nm (0.081° · 0.116°)": [round(D(b, th), 1) for th in (.081, .116) for b in (a1, a2)],
               "테두리가 50 · 75 nm 먹히면 G 배수": [round((250 / z) ** 3, 2) for z in (200, 175)]}

# ── agy P0-2 · P0-3 전단 · P0-5 · P1-3 · P1-5 ────────────────────────────────────────
O["A-P0-2"] = {"g_held": 1 - .30 / .80, "g_freed": round(1 - .25 / .45, 4), "g_rel (g_rig 0.65 · 비 1.6)": round(1 - 1.6 * .35, 4)}
O["A-P0-3"] = {"두 층 8 Å 를 1 · 2 Å 미는 값 J/m² (G 8.13 GPa)": [round(8.132e9 * (x * 1e-10) ** 2 / (4 * 8e-10), 4) for x in (1, 2)]}
O["A-P0-5"] = {"0 대입 (진짜 −0.5)": [round((51 * .58 + 0) / 54 - .04, 4), round((51 * .58 - 1.5) / 54 - .04, 4)],
               "1 대입 (진짜 1.5)": [round((51 * .41 + 3) / 54 + .04, 4), round((51 * .41 + 4.5) / 54 + .04, 4)]}
taus = np.array([t_ for *_, t_ in G]); w = np.sqrt(near2(taus))
O["A-P1-3"] = {"가장 큰 기울기 (그대로 · 가까운 상으로 옮기면)": [round(math.degrees(math.atan(np.linalg.norm(taus, axis=1).max() / c)), 2), round(math.degrees(math.atan(w.max() / c)), 2)],
               "가까운 상까지의 어긋남 (가운데 · 가장 큼)": [round(float(np.median(w)), 2), round(float(w.max()), 2)]}
O["A-P1-5"] = {"δ 0.15 · 셋 빠질 때 못 정하는 띠": [round((.35 * 54 - 3) / 51, 4), round(.65 * 54 / 51, 4)], "3/54": round(3 / 54, 4)}

# ── 격자 평균 (Codex P1-5) ───────────────────────────────────────────────────────
f = lambda z: np.exp(-np.clip(z, 0, None)); gr = lambda n_, m_: f(np.array([gap(i / n_ * t1 + j / m_ * t2) for i in range(n_) for j in range(m_)])).mean()
ref = gr(48, 68); al = lambda u_: .12 + .88 * ((1 + np.cos(12 * np.pi * u_)) / 2) ** 2
O["C-P1-5"] = {"6×9 · 4×6 의 치우침 (흉내 값)": [round(gr(6, 9) - ref, 6), round(gr(4, 6) - ref, 6)],
               "못 보는 지도 (6 칸 · 촘촘히)": [round(float(al(np.arange(6) / 6).mean()), 4), round(float(al((np.arange(9600) + .5) / 9600).mean()), 4)]}

# ── 도구 (agy P0-4 · P1-2 · P1-3 · P2-1) ──────────────────────────────────────────
from ase import Atoms
from ase.calculators.lj import LennardJones
import tempfile; sys.path.insert(0, os.path.join(ROOT, "tools/wad"))
import gb_rigid_separation as GR, relax_uma_d3 as RU
tau = G[k13][2]; cell = np.array([M[0], M[1], [tau[0], tau[1], c]]); at = Atoms(S.tolist(), X, cell=cell, pbc=True)
mic = lambda b_: (lambda z: float(z[z > 0].min()))(b_.get_all_distances(mic=True))
at2 = at.copy(); at2.set_pbc((True, True, False)); O["A-P0-4"] = {"세 축 주기 · 저장 꼴 (z 비주기) 의 최단거리 A": [round(mic(at), 4), round(mic(at2), 4)]}
ar = Atoms("Ar3", [[0, 0, 0], [2.6, 1.9, 1.7], [0.2, 0.1, 6.5]], cell=[[9, 0, 0], [0, 9, 0], [1.5, 1.0, 9.5]], pbc=True)
with tempfile.TemporaryDirectory() as td:
    raw, rc = RU.relax_masked(ar, [], [0, 1, 2], LennardJones(sigma=3.4, epsilon=0.0104, rc=7), td, steps=3, quiet=True)
    from ase.io import read; b = read(os.path.join(td, "relaxed.extxyz")); F = np.array(raw["forces_final_eV_A"]); b.set_pbc(True); b.calc = LennardJones(sigma=3.4, epsilon=0.0104, rc=7)
    O["A-P0-4"]["relax_masked 가 저장한 pbc"] = [bool(z) for z in read(os.path.join(td, "relaxed.extxyz")).pbc]
    O["A-P2-1"] = {"기록된 면내 힘의 최대": float(np.abs(F[:, :2]).max()), "실제 면내 힘의 최대": round(float(np.abs(b.get_forces()[:, :2]).max()), 4)}


def refuses(fn):
    try: fn(); return "받아들임"
    except ValueError as e: return "거부: " + str(e)[:60]


zs = X[:, 2].copy(); i5 = int(np.argmin(zs)); z2 = zs.copy(); z2[i5] -= .30
O["A-P1-2"] = {"가장 낮은 원자": f"{S[i5]}{i5} z {zs[i5]:.4f} Å", "그대로": "받아들임" if "거부" not in refuses(lambda: GR.dip_region(zs.tolist(), c + 10)) else "거부",
               "0.30 Å 내려가면": refuses(lambda: GR.dip_region(z2.tolist(), c + 10))}
fr = [(e, (np.linalg.solve(cell.T, x_)).tolist()) for e, x_ in zip(S.tolist(), X)]
O["A-P1-3"]["기울어진 셀을 QE 입력 도구가"] = refuses(lambda: GR.geometry(cell.tolist(), fr))
json.dump(O, open(os.path.join(HERE, "repro.json"), "w"), ensure_ascii=False, indent=1); print(json.dumps(O, ensure_ascii=False, indent=1))
