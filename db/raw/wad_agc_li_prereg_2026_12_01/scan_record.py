#!/usr/bin/env python3
"""scan_record.py — W_ad Ag–C|Li 세부 사전등록 (2026-12-01) 의 격자 맞춤 · 원자 수 · 메모리 어림 기록 (계산 0 · DFT/UMA 없음).

    python3 scan_record.py --out prereg_scan_2026_12_01.json

입력 = 잠정 격자 상수 (아래 PROV) — 우리 PBE+D3(BJ) 고정셀 EOS 값이 나오면 같은 규칙으로 다시 돌린다 (사전등록 §3 규칙).
이 스크립트가 못 하는 것: 에너지 · 구조 이완 · 대칭 등가 판정 (registry 격자는 합 격자 Λ 의 3×3 균일 격자일 뿐) ·
  메모리 어림은 우리 프로브 장부 (V4 · v5lite · V5) 에 맞춘 경험식이다 — 판정은 CPU 메모리 프로브 (검사용) 가 한다.
"""
import argparse, json, math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from match import match, sq, hexl, rect, li110, li100, li111, lagrange
from design import mem_GB

PROV = {"a_Li_bcc": 3.43, "a_SE_comp1": 10.0550956357, "a_Li2S": 5.69, "a_Li3P": 4.25, "c_Li3P": 7.58, "a_LiCl": 5.10,
        "a_Ag": 4.07045, "a_C": 2.46604, "d_graphite": 3.35}
VAC, MARGIN = 15.0, 1.0


def lam_basis(P, L, r):
    from math import gcd
    Vr, U = r["_Vr"], r["_U"]
    F = Vr @ np.linalg.inv(U)
    vecs = [P[:, 0], P[:, 1], F @ L[:, 0], F @ L[:, 1]]
    D = r["nP"] * r["nLi_per_layer"]
    ints = [np.rint(np.linalg.solve(Vr, v) * D).astype(int) for v in vecs]
    rows = [list(map(int, x)) for x in ints if any(x)]
    while sum(1 for q in rows if q[0] != 0) > 1:
        rows.sort(key=lambda q: abs(q[0]) if q[0] != 0 else 10 ** 18)
        p = rows[0]
        for q in rows[1:]:
            if q[0] != 0:
                k = q[0] // p[0]; q[0] -= k * p[0]; q[1] -= k * p[1]
    piv = [q for q in rows if q[0] != 0][0]
    g = 0
    for q in rows:
        if q[0] == 0:
            g = gcd(g, abs(q[1]))
    B = np.array([piv, [0, g]], float) / D
    l1, l2 = lagrange(Vr @ B[0], Vr @ B[1])
    return [[round(float(x), 4) for x in l1], [round(float(x), 4) for x in l2]], round(float(abs(np.linalg.det(np.column_stack([l1, l2])))), 4)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    p = PROV; aLi = p["a_Li_bcc"]
    d = {"110": aLi / math.sqrt(2), "100": aLi / 2, "111": aLi / (2 * math.sqrt(3))}
    LIF = {"110": li110(aLi), "100": li100(aLi), "111": li111(aLi)}
    # 쌍: (부분 격자, 부분 원자/원시칸 (D 모형), 부분 두께 Å, Li 면, Li 층, d0, NP, 메모)
    D = {
        "B1_s_outer": (sq(p["a_SE_comp1"]), {"Li": 28, "P": 4, "S": 22, "Cl": 4}, 8.6, "100", 7, 2.6, 2),
        "B1_li_outer": (sq(p["a_SE_comp1"]), {"Li": 22, "P": 4, "S": 18, "Cl": 4}, 8.0, "100", 7, 2.6, 2),
        "B2_thin": (hexl(p["a_Li2S"] / math.sqrt(2)), {"Li": 6, "S": 3}, 8.2, "100", 5, 2.6, 12),
        "B2_std": (hexl(p["a_Li2S"] / math.sqrt(2)), {"Li": 8, "S": 4}, 11.5, "100", 7, 2.6, 12),
        "B3_thin": (hexl(p["a_Li3P"]), {"Li": 6, "P": 2}, 6.3, "110", 4, 2.6, 12),
        "B3_std": (hexl(p["a_Li3P"]), {"Li": 9, "P": 3}, 10.1, "110", 5, 2.6, 12),
        "B4_std": (sq(p["a_LiCl"] / math.sqrt(2)), {"Li": 5, "Cl": 5}, 10.2, "110", 5, 2.6, 16),
        "B4_thin": (sq(p["a_LiCl"] / math.sqrt(2)), {"Li": 4, "Cl": 4}, 7.65, "110", 4, 2.6, 16),
        "B4alt_LiCl110": (rect(p["a_LiCl"], p["a_LiCl"] / math.sqrt(2)), {"Li": 6, "Cl": 6}, 9.0, "110", 5, 2.6, 8),
        "B5_thin": (hexl(p["a_C"]), {"C": 4}, 3.35, "110", 4, 2.4, 30),
        "B5_std": (hexl(p["a_C"]), {"C": 6}, 6.7, "110", 5, 2.4, 30),
        "B5ctl_Li111": (hexl(p["a_C"]), {"C": 6}, 6.7, "111", 11, 2.4, 8),
        "B6_thin": (hexl(p["a_C"] * math.sqrt(3)), {"C": 12, "Li": 1}, 5.15, "110", 4, 2.6, 10),
        "B6_std": (hexl(p["a_C"] * math.sqrt(3)), {"C": 18, "Li": 1}, 8.5, "110", 5, 2.6, 10),
        "B7": (hexl(p["a_Ag"] / math.sqrt(2)), {"Ag": 4}, 7.05, "110", 5, 2.7, 16),
        "E2_AB": (rect(p["a_C"], 2 * p["d_graphite"]), {"C": 24, "H": 4}, 10.7, "110", 5, 2.3, 4),
    }
    rows = {}
    for k, (P, pc, tA, f, NL, d0, NP) in D.items():
        L = LIF[f]
        m = match(P, L, NP=NP, NL=80, max_aspect=6.0)
        if not m:
            rows[k] = {"match": None}
            continue
        best = None
        for r in m[:10]:
            nLi = r["nLi_per_layer"] * NL
            cA = {e: n * r["nP"] for e, n in pc.items()}
            cb = dict(cA); cb["Li"] = cb.get("Li", 0) + nLi
            c = tA + d0 + (NL - 1) * d[f] + VAC + MARGIN
            mb = mem_GB(cb, r["area_A2"] * c)
            cand = (mb["model_GB"], r["max_eps_pct"], r, cA, nLi, c, mb)
            if best is None or cand[:2] < best[:2]:
                best = cand
        _, _, r, cA, nLi, c, mb = best
        lam, lam_area = lam_basis(P, L, r)
        rows[k] = {"Li_facet": f, "Li_layers": NL, "supercell_A": r["V_A"], "len_A": r["len_A"], "gamma_deg": r["gamma_deg"], "area_A2": r["area_A2"],
                   "partner_index": r["nP"], "HNF_partner": r["HNF_P"], "Li_per_layer": r["nLi_per_layer"], "HNF_Li": r["HNF_Li"],
                   "eps_Li_principal_pct": r["eps_principal_pct"], "area_strain_pct": r["area_strain_pct"],
                   "n_partner": sum(cA.values()), "n_Li_slab": nLi, "nat_bound": mb["nat"], "box_c_A": round(c, 2),
                   "registry_Lambda_A": lam, "registry_Lambda_area_A2": lam_area,
                   "mem_model_GB": mb["model_GB"], "mem_gpu_central_GB": round(1.15 * mb["model_GB"], 1), "mem_gpu_upper_GB": mb["gpu_gabia_GB"], "nbnd": mb["nbnd"]}
    json.dump({"schema": "wad_agc_li_prereg_scan/v1", "provisional_lattice_A": PROV, "rules": {
        "matcher": "HNF 부분격자 (상대 ≤ NP · Li ≤ 80) → Lagrange 축약 → 기저 다시 붙이기 9 가지 → 오른쪽 늘임 S² = U⁻ᵀ G_V U⁻¹ → 주 변형 · 면적 변형",
        "limits": "Li 주 변형 |ε| ≤ 3.0 % · 면적 |ΔA/A| ≤ 6.0 % · 셀 긴/짧은 변 ≤ 6",
        "pick": "메모리 모형이 가장 작은 맞춤 (같으면 최대 변형이 작은 쪽)",
        "box": "c = 상대 두께 + d0 + Li 두께 + 진공 15 + 여유 1 Å (붙은 상태 · 고립 슬랩 둘도 같은 상자)",
        "memory": "M = 16 B · [ngm·(max_t(nij_t + nab_t) + 137) + N_pw·(N_β + nbnd)] (ngm = 1351·V · N_pw = 42.7·V · 52/520 Ry) — V4 33.55 GB 로 상수 137 을 맞춤 · v5lite A/B/C · V5 e70 에 −13 ~ −5 % · GPU 중심 = 1.15 × 모형 (gabia V4 실측 비 1.142 · 1.147) · 상한 = 1.32 × 모형"},
        "rows": rows}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for k, v in rows.items():
        print(k, json.dumps({x: v.get(x) for x in ("Li_facet", "area_A2", "eps_Li_principal_pct", "area_strain_pct", "nat_bound", "mem_gpu_central_GB", "mem_gpu_upper_GB")}, ensure_ascii=False))


if __name__ == "__main__":
    main()
