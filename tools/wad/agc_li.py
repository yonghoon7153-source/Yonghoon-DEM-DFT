#!/usr/bin/env python3
"""agc_li.py — W_ad Ag–C 층 계면 (Li 안 찬 · 찬 · 반응 전 · 반응 뒤) **U 단계** (UMA + D3 · 모든 쌍 · 모든 겹침 위치) + **S0** bulk 격자 (DFT 고정셀 EOS).

카드 db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json (개정 1–3) · 세부 사전등록 PREREG (아래 · sha256 결속 · 덧붙임 1 포함) · 결정
D-2026-12-01-wad-agc-li-interfaces-prereg · -amend3 · D-2026-12-01-wad-agc-li-prereg-addendum1 (active) · 공존 예외 D-2026-12-01-gabia-uma-coexist-bsite-wad-u (러너가 검사).

    python3 tools/wad/agc_li.py --selftest                                         # 모의 계산기 (LJ) · 합성 원자료 · 음성 경로
    # S0 — kgy · QE GPU · 고정셀 EOS (사전등록 §8 S0) · 실행은 tools/doping/run_force_check_scf.sh
    python3 tools/wad/agc_li.py --s0_inputs --out <dir> --pseudo_dir <dir> [--li3ag_dir <받은 Li₃Ag 폴더>]
    python3 tools/wad/agc_li.py --s0_collect <dir> --out <s0_lattice.json>        # 게이트만 찍는다 (격자 · 에너지 값은 파일에만)
    # Li₃Ag — gabia uma env (mp_api · 키 = 환경변수 MP_API_KEY · 찍지 않는다)
    python3 tools/wad/agc_li.py --fetch_li3ag --out_dir db/structures
    python3 tools/wad/agc_li.py --li3ag_report --li3ag_dir db/structures           # 기하만 (bcc 초격자 판정 · (110) 면 격자 · d_hkl) — 사전등록 덧붙임 재료
    # U 단계 — gabia (러너 tools/wad/agc_li_queue_gabia.sh 가 부른다)
    python3 tools/wad/agc_li.py --match [--lattice <s0_lattice.json>]             # §3 맞춤 표 (기하만) · 사전등록 표와 다르면 둘 다
    python3 tools/wad/agc_li.py --plan <RUN> --lattice <s0_lattice.json>           # 계획 + P0 잡 (포아송 · Li₁₅Ag UMA EOS)
    python3 tools/wad/agc_li.py --next_jobs <RUN>                                  # 준비된 잡 id (필요하면 모형을 만든다 · 값은 안 찍는다)
    python3 tools/wad/agc_li.py --run_job <RUN> <JOB> [--calc uma] [--gpu_start_max_mib 38000 --gpu_kill_total_mib 45500 --vram_cap_mib 6000]
    python3 tools/wad/agc_li.py --status <RUN>                                     # 진행만 (잡 · 스텝 · 벽시계 · 상 별 끝/전체)
    python3 tools/wad/agc_li.py --verify <RUN>                                     # 모형 sha256 · 같은 입력으로 다시 만들어 바이트 대조
    # 판독 — 사용자가 부를 때만 (W 값을 찍는다)
    python3 tools/wad/agc_li.py --readout <RUN> --out <result.json>

U 단계 (사전등록 §6 · §7): W_sep = [E_A + E_B − E_bound]/A (개정 1 · 같은 상자 · 고립 슬랩 둘 따로 이완) · E = E_UMA(uma-s-1p1 · omat · default)
  + E_D3(BJ 2체) · FIRE fmax 0.02 · 3000 스텝 · 셀 고정 (CLAUDE.md: vc-relax 없음 · argyrodite 슬랩도 고정셀) · 격자 = S0 의 PBE+D3 값.
  B1 (LPSCl|Li) = 강체 d 훑기 (1.4–3.6 Å · 12 점 · 가장 낮은 셋 포물선) + Li 이완판 (G7) · 위치 = Λ 위 3×3 · 정합 쌍은 bcc 이어짐 점 덧.
⛔ 결과 전 규칙: 화면 · 로그에는 잡 id · 스텝 · 벽시계 · 게이트 통과 여부만 — W · 에너지 · γLi 는 원자료 파일에만 (판독은 --readout).
⛔ 못 하는 것: DFT 확인 (V 단계 B7 · 개정 3) 입력을 만들지 않는다 · B8a (Li₃Ag) 모형을 만들지 않는다 (받은 뒤 사전등록 덧붙임이 먼저 —
   §17 U8 '받은 뒤 이 파일에 덧붙임' · 이 도구는 받기 · 기하 보고만) · B2 · B4 의 DFT 프로브 · 외주 · LiCl(110) 대체 (U4 갈래) 는 안 한다 ·
   UMA 값을 DEM 에 넘기지 않는다 (개정 1 · 3) · 표면 에너지로 면 · 종단을 고르지 않는다 · 대칭 등가 위치를 줄이지 않는다 (다 돈다).
"""
import argparse
import hashlib
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import se_sym_slab as S                      # noqa: E402
import build_aprime_interfaces as B          # noqa: E402

SlabError = S.SlabError
REPO = S.REPO
PREREG = "db/properties/wad_agc_li_interfaces_prereg_2026_12_01.json"
PREREG_SHA256 = "14bd1d4e2cac474f7436a2200fe1bdd3ba622b316531cf42fe09b8398bafc551"   # 비준 판 83ecdabb + 덧붙임 1 2bbf48e9 (사용자 비준 2026-12-01)
# ⚠ 12-01: 덧붙임 1 을 사전등록에 적은 뒤 이 줄을 안 고쳐서 gabia 블록 1 · kgy S0 가 ③ 에서 멈췄다 (옛 결속 70bc4909 = 덧붙임 전 판) —
#   결속된 파일을 고치면 이 줄과 selftest 를 **같은 커밋**에서 같이 본다.
CARD = "db/properties/wad_agc_li_interfaces_estimand_2026_12_01.json"
DECISIONS_REQUIRED = ("D-2026-12-01-wad-agc-li-interfaces-prereg", "D-2026-12-01-wad-agc-li-interfaces-amend3",
                      "D-2026-12-01-wad-agc-li-prereg-addendum1")
EXCEPTION_ID = "D-2026-12-01-gabia-uma-coexist-bsite-wad-u"
SCHEMA_PLAN, SCHEMA_S0, SCHEMA_LAT = "wad_agc_li_plan/v1", "wad_agc_li_s0_plan/v1", "wad_agc_li_s0_lattice/v1"

# ── 사전등록 값 (결과를 보고 바꾸지 않는다 · selftest '사전등록 대조' 가 PREREG 본문과 맞춰 본다) ──
PROV = {"a_Li": 3.43, "a_SE": 10.0550956357, "a_Li2S": 5.69, "a_Li3P": 4.25, "c_Li3P": 7.58, "a_LiCl": 5.10,
        "a_Ag": 4.07045, "a_C": 2.46604, "d_gr": 3.35, "a_Li15Ag": 3.40}      # §3 잠정 격자 (scan_record.PROV) · Li₁₅Ag 3.40 = §3 B8b 가정 — 시험용
A_AG, A_C, D_GR, A_SE = B.A_AG_PBE_D3, B.A_C_PBE_D3, 3.35, B.SE_A        # §1: Ag · 흑연 · SE 는 기존 상수 그대로 (S0 안 함)
FMAX, MAX_STEPS = 0.02, 3000                  # §7 · G0
FIX_TOL_A = 1e-4                              # G0 고정 · 면내 고정 원자 이동
VAC_A, MARGIN_A = 15.0, 1.0                   # §4 상자 · G3 ①
EPS_MAX, AREA_MAX, AREA_LABEL = B.STRAIN_MAX_PCT, B.STRAIN_AREA_MAX_PCT, B.STRAIN_AREA_LABEL_PCT   # G6 3.0 · 6.0 · 5.0
G5_SPREAD = 0.15                              # G5 (max − min)/|평균|
G7_DISP_A, G7_ANION_WIN_A = 0.8, 1.0          # G7
G9_GAMMA_TOL, G9_FIT_N = 0.01, 4              # G9 ① γLi 두께 · 직선 맞춤 가장 큰 N 넷
THICK_LABEL_J = 0.02                          # §4 U 두께 대조 라벨
G10_CH_MAX, G10_HLI_MIN, G10_CC_MAX = 1.25, 1.8, 1.6
G11_TOL_J, G12_TOL_J = 0.05, 0.02
SLIP_A = 0.2                                  # §5 미끄러짐 라벨
D0 = {"Li-S": 2.6, "Li-Cl": 2.6, "Li-P": 2.6, "Li-C": 2.4, "Li-adLi": 2.6, "Li-Ag": 2.7, "Li-Li": 2.43}   # §4 d₀ 시작
D0_E2_SCAN, D0_E1_OPEN = 2.3, 2.6             # 덧붙임 1 ② (비준) — E2 = scan_record 의 2.3 · E1 2.6 (LPSCl 접촉과 같은 값) · 시작값이고 이완이 정한다
B1L_A_SE = {"Li": 20, "P": 4, "S": 18, "Cl": 4}   # 덧붙임 1 ① (비준) — B1 Li 바깥 2 층 SE = 46 원자 · 중성 (사전등록 §1 의 '48 · Li₂₂' 는 전하 +2 오기)
ADLI_H_A = 1.8                                # B6 흡착 Li 높이 시작 (scan_record B6 두께 8.5 = 흑연 6.7 + 1.8) — 이완이 정한다
B1_D_SCAN = tuple(round(1.4 + 0.2 * k, 2) for k in range(12))        # §6 B1 U: 1.4–3.6 Å · 0.2 Å · 12 점
POISSON_PTS = (-0.03, -0.02, -0.01, 0.0, 0.01, 0.02, 0.03)           # §4 포아송 7 점 ±3 %
EOS_V_PTS = (-0.06, -0.04, -0.02, 0.0, 0.02, 0.04, 0.06)              # §8 S0 부피 ±6 % 7 점
LI3P_PTS = (-0.02, -0.01, 0.0, 0.01, 0.02)                            # §8 S0 Li₃P a · c ±2 % 5×5
K_SPACING = 0.20                              # §8 k: n_i = ceil(|b_i| / 0.20 Å⁻¹)
REG_N = 3                                     # §5 3×3
CH_A = 1.09                                   # §2 C–H 시작
LI_LAYERS = {"110": 5, "100": 7, "111": 11}   # §4 D 모형
LI_THICK_ADD, PARTNER_THICK_ADD = 4, 2        # §4 두께 대조 (Li +4 층 · 상대 +2 단위)
GAMMA_N = {"110": (5, 7, 9, 11, 13), "100": (7, 9, 11, 13, 15, 17), "111": (11, 13, 15, 17, 19, 21, 23, 25)}   # G9 ①
EV_A2_J = 16.02176634


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _jdump(obj, path):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, default=float)
        fh.write("\n")
    os.replace(tmp, path)


def check_prereg(repo=REPO):
    p = os.path.join(repo, PREREG)
    s = _sha(p)
    if s != PREREG_SHA256:
        raise SlabError(f"사전등록 {PREREG} sha256 {s[:16]} ≠ 결속 {PREREG_SHA256[:16]} — 이 도구는 비준 판에만 쓴다 (덧붙임이 있으면 도구와 함께 새 판으로)")
    return s


def decision_states(ids, repo=REPO):
    D = json.load(open(os.path.join(repo, "db", "governance", "decisions.json"), encoding="utf-8"))
    L = D["decisions"] if isinstance(D, dict) else D
    out = {}
    for i in ids:
        x = [e for e in L if e.get("id") == i]
        out[i] = x[0].get("decision_state", "") if x else ""
    return out


# ─────────────────────────────── 격자 (S0 또는 잠정) ───────────────────────────────
def hexl(a):
    return np.array([[a, a / 2.0], [0.0, a * math.sqrt(3) / 2.0]])


def sq(a):
    return np.array([[a, 0.0], [0.0, a]])


def rect(a, b):
    return np.array([[a, 0.0], [0.0, b]])


def li2d(a, facet):
    """match.py 의 Li 면 원시 격자 (열) — li110 · li100 · li111."""
    if facet == "110":
        return np.array([[a, a / 2.0], [0.0, a / math.sqrt(2)]])
    if facet == "100":
        return sq(a)
    if facet == "111":
        s = a * math.sqrt(2)
        return np.array([[s, s / 2.0], [0.0, s * math.sqrt(3) / 2.0]])
    raise SlabError(f"모르는 Li 면 {facet}")


def load_lattice(path=None, allow_provisional=False):
    """S0 격자 JSON (s0_collect 산출) → 격자 dict. path 없이 부르면 잠정 격자 (시험 · 맞춤 표 재현만 · allow_provisional 필수).
    ⛔ 사전등록 §7: U 단계 격자 = S0 의 PBE+D3 값 — 실행 계획 (--plan) 은 잠정 격자를 거부한다."""
    if path is None:
        if not allow_provisional:
            raise SlabError("격자 JSON 이 없다 — U 단계는 S0 (PBE+D3 고정셀 EOS) 격자로만 만든다 (사전등록 §7 · §3 다시 맞춤 규칙)")
        L = dict(PROV); L.update({"source": "provisional (사전등록 §3 잠정 · 시험용)", "sha256": None, "li3ag": None})
        return L
    d = json.load(open(path, encoding="utf-8"))
    if d.get("schema") != SCHEMA_LAT:
        raise SlabError(f"격자 파일 schema {d.get('schema')!r} ≠ {SCHEMA_LAT}")
    ph = d.get("phases", {})
    need = {"Li_bcc": "a_A", "Li2S": "a_A", "LiCl": "a_A", "Li3P": ("a_A", "c_A"), "Li15Ag": "a_bcc_A"}
    for k in need:
        if k not in ph or ph[k].get("gate") != "PASS":
            raise SlabError(f"S0 격자 {k} 가 없거나 게이트 PASS 가 아니다 ({(ph.get(k) or {}).get('gate')}) — 그 격자로 만들지 않는다")
    L = {"a_Li": ph["Li_bcc"]["a_A"], "a_Li2S": ph["Li2S"]["a_A"], "a_LiCl": ph["LiCl"]["a_A"], "a_Li3P": ph["Li3P"]["a_A"],
         "c_Li3P": ph["Li3P"]["c_A"], "a_Li15Ag": ph["Li15Ag"]["a_bcc_A"], "a_Ag": A_AG, "a_C": A_C, "d_gr": D_GR, "a_SE": A_SE,
         "source": f"S0 {os.path.basename(path)}", "sha256": _sha(path), "li3ag": ph.get("Li3Ag")}
    for k, v in L.items():
        if k.startswith(("a_", "c_", "d_")) and not (isinstance(v, (int, float)) and np.isfinite(v) and 1.0 < v < 20.0):
            raise SlabError(f"격자 {k} = {v!r} — 유한한 Å 값이 아니다")
    return L


# ─────────────────────────────── 메모리 모형 (scan_record pick 규칙) ───────────────────────────────
ZV = {"Li": 3, "P": 5, "S": 6, "Cl": 7, "C": 4, "H": 1, "Ag": 19}
NH = {"Li": 13, "P": 18, "S": 18, "Cl": 18, "C": 8, "H": 2, "Ag": 18}
US = {"Li", "P", "S", "Cl", "C", "H"}


def mem_model_GB(comp, V_A3):
    """design.py mem_GB 그대로 (52/520 Ry) — 맞춤 고르기 (§3 '메모리 모형이 가장 작은 셀') 에만 쓴다 · 판정 아님."""
    ngm, npw = 1351.0 * V_A3, 42.7 * V_A3
    nel = sum(ZV[e] * n for e, n in comp.items())
    nbnd = int(max(1.2 * nel / 2, nel / 2 + 4))
    nbeta = sum(NH[e] * n for e, n in comp.items())
    dense = max([(NH[e] * (NH[e] + 1) // 2 + n) for e, n in comp.items() if e in US] or [0])
    return 16.0 * (ngm * (dense + 137) + npw * (nbeta + nbnd)) / 1e9


# scan_record.py 의 D 표 (std 행) — (상대 원시칸 조성, 상대 두께 Å, Li 면, Li 층, d₀, NP) · 고르기 규칙의 일부라 그대로 옮긴다
PICK = {"B1": ({"Li": 28, "P": 4, "S": 22, "Cl": 4}, 8.6, "100", 7, 2.6, 2),
        "B2": ({"Li": 8, "S": 4}, 11.5, "100", 7, 2.6, 12), "B3": ({"Li": 9, "P": 3}, 10.1, "110", 5, 2.6, 12),
        "B4": ({"Li": 5, "Cl": 5}, 10.2, "110", 5, 2.6, 16), "B5": ({"C": 6}, 6.7, "110", 5, 2.4, 30),
        "B5ctl": ({"C": 6}, 6.7, "111", 11, 2.4, 8), "B6": ({"C": 18, "Li": 1}, 8.5, "110", 5, 2.6, 10),
        "B7": ({"Ag": 4}, 7.05, "110", 5, 2.7, 16), "E2": ({"C": 24, "H": 4}, 10.7, "110", 5, 2.3, 4)}


def partner_lattice(pair, L):
    if pair == "B1":
        return sq(L["a_SE"])
    if pair == "B2":
        return hexl(L["a_Li2S"] / math.sqrt(2))
    if pair == "B3":
        return hexl(L["a_Li3P"])
    if pair == "B4":
        return sq(L["a_LiCl"] / math.sqrt(2))
    if pair in ("B5", "B5ctl"):
        return hexl(L["a_C"])
    if pair == "B6":
        return hexl(L["a_C"] * math.sqrt(3))
    if pair == "B7":
        return hexl(L["a_Ag"] / math.sqrt(2))
    if pair == "E2":
        return rect(L["a_C"], 2 * L["d_gr"])
    raise SlabError(f"맞춤 상대 격자 없음 {pair}")


def pick_match(pair, L):
    """§3 맞춤 + 고르기 (scan_record 와 같은 규칙: 상위 10 개 중 메모리 모형 최소 · 같으면 최대 변형 작은 쪽) → (r, P, Lf)."""
    pc, tA, f, NL, d0, NP = PICK[pair]
    P, Lf = partner_lattice(pair, L), li2d(L["a_Li"], f)
    m = B.coincidence_match(P, Lf, NP=NP, NL=80, max_aspect=6.0)
    if not m:
        raise SlabError(f"{pair}: 변형 ≤ {EPS_MAX} % · 면적 ≤ {AREA_MAX} % 맞춤이 없다 — §17 U3 · U4 갈래 (사용자)")
    dL = {"110": L["a_Li"] / math.sqrt(2), "100": L["a_Li"] / 2, "111": L["a_Li"] / (2 * math.sqrt(3))}[f]
    best = None
    for r in m[:10]:
        nLi = r["nLi_per_layer"] * NL
        cb = {e: n * r["nP"] for e, n in pc.items()}
        cb["Li"] = cb.get("Li", 0) + nLi
        c = tA + d0 + (NL - 1) * dL + VAC_A + MARGIN_A
        cand = (mem_model_GB(cb, r["area_A2"] * c), r["max_eps_pct"])
        if best is None or cand < best[0]:
            best = (cand, r)
    return best[1], P, Lf


def match_table(L):
    """--match 표 (기하만) — 쌍마다 셀 · 변형 · Λ · 지수."""
    rows = {}
    for pair in PICK:
        try:
            r, P, Lf = pick_match(pair, L)
        except SlabError as e:
            rows[pair] = {"match": None, "why": str(e)}
            continue
        lam, la = B.registry_lattice(P, Lf, r)
        rows[pair] = {"Li_facet": PICK[pair][2], "cell_A": r["V_A"], "area_A2": r["area_A2"], "partner_index": r["nP"], "HNF_partner": r["HNF_P"],
                      "Li_per_layer": r["nLi_per_layer"], "HNF_Li": r["HNF_Li"], "eps_Li_principal_pct": r["eps_principal_pct"],
                      "area_strain_pct": r["area_strain_pct"], "Lambda_A": lam.round(4).tolist(), "Lambda_area_A2": round(la, 4)}
    return rows


# 사전등록 §3 표 (잠정 격자) — selftest 가 위 맞춤으로 다시 낸다 (셀 · 지수 · 변형 · Λ 넓이)
PREREG_TABLE = {
    "B1": {"cell_A": [[10.0551, 0.0], [0.0, 10.0551]], "HNF_Li": [[3, 0], [0, 3]], "eps": [-2.283, -2.283], "area_pct": -4.514},
    "B2": {"cell_A": [[12.0703, -6.9688], [8.0469, 6.9688]], "HNF_P": [[5, 0], [1, 2]], "HNF_Li": [[4, 0], [1, 3]], "eps": [-2.249, 1.586], "lam_area": 2.3365},
    "B3": {"cell_A": [[8.5, -7.3612], [8.5, 7.3612]], "HNF_P": [[4, 0], [1, 2]], "HNF_Li": [[5, 0], [1, 3]], "eps": [-0.875, 1.169], "lam_area": 1.0428},
    "B4": {"cell_A": [[14.425, 0.0], [3.6062, 10.8187]], "HNF_P": [[4, 0], [1, 3]], "HNF_Li": [[6, 0], [1, 3]], "eps": [1.376, 2.804], "lam_area": 0.7225},
    "B5": {"cell_A": [[7.3981, 8.5426], [-7.3981, 8.5426]], "HNF_P": [[6, 0], [1, 4]], "HNF_Li": [[5, 0], [1, 3]], "eps": [-0.378, 1.677], "lam_area": 1.0533},
    "B5ctl": {"cell_A": [[2.466, 4.2713], [-2.466, 4.2713]], "eps": [1.677, 1.677], "lam_area": 5.2666},
    "B6": {"cell_A": [[8.5426, -7.3981], [8.5426, 7.3981]], "eps": [-0.378, 1.677], "lam_area": 1.0533},
    "B7": {"cell_A": [[8.6347, 0.0], [2.8782, 9.9705]], "HNF_P": [[3, 0], [2, 4]], "HNF_Li": [[5, 0], [1, 2]], "eps": [0.697, 2.773], "lam_area": 1.4349},
    "E2": {"cell_A": [[0.0, 6.7], [-4.9321, 0.0]], "HNF_Li": [[2, 0], [1, 2]], "eps": [-2.332, 1.677], "lam_area": 4.1306},
}


def compare_prereg_table(rows, tol=2e-3):
    """맞춤 표 ↔ 사전등록 §3 표 — 다른 칸을 돌려준다 (S0 격자에서는 달라도 된다: §3 '둘 다 적고 새 셀을 쓴다')."""
    diff = {}
    for k, want in PREREG_TABLE.items():
        got = rows.get(k) or {}
        if not got.get("cell_A"):
            diff[k] = "맞춤 없음"
            continue
        bad = []
        if np.abs(np.array(got["cell_A"]) - np.array(want["cell_A"])).max() > tol:
            bad.append("셀")
        if "HNF_P" in want and got["HNF_partner"] != want["HNF_P"]:
            bad.append("HNF_P")
        if "HNF_Li" in want and got["HNF_Li"] != want["HNF_Li"]:
            bad.append("HNF_Li")
        if np.abs(np.array(got["eps_Li_principal_pct"]) - np.array(want["eps"])).max() > 2e-3:
            bad.append("변형")
        if "lam_area" in want and abs(got["Lambda_area_A2"] - want["lam_area"]) > 2e-3:
            bad.append("Λ")
        if "area_pct" in want and abs(got["area_strain_pct"] - want["area_pct"]) > 2e-3:
            bad.append("면적")
        if bad:
            diff[k] = bad
    return diff


# ─────────────────────────────── S0: bulk 고정셀 EOS (kgy · QE GPU) ───────────────────────────────
S0_PP = ("li_pbe_v1.4.uspp.F.UPF", "P.pbe-n-rrkjus_psl.1.0.0.UPF", "s_pbe_v1.4.uspp.F.UPF", "cl_pbe_v1.4.uspp.F.UPF", "Ag_ONCV_PBE-1.0.oncvpsp.upf")
MP_FILES = {"Li2S": "db/structures/sei_li2s_mp-1153.vasp", "Li3P": "db/structures/sei_li3p_mp-736.vasp", "LiCl": "db/structures/sei_licl_mp-22905.vasp"}


def kgrid(cell, spacing=K_SPACING):
    """§8 k 규칙 — Γ 중심 · n_i = ceil(|b_i| / 0.20 Å⁻¹) (|b| 에 2π 포함 · 사전등록 B1 4×4 · B7 4×4 와 같은 값)."""
    rec = 2 * math.pi * np.linalg.inv(np.asarray(cell, float)).T
    return tuple(int(math.ceil(np.linalg.norm(b) / spacing - 1e-9)) for b in rec)


def _nn_fingerprint(at, n=12, rcut=6.0):
    """원자마다 (원소, 가까운 이웃 n 개의 (거리, 원소)) — 집합으로 견준다 (원시 셀 · 관습 셀 무관)."""
    from ase.neighborlist import neighbor_list
    i, j, d = neighbor_list("ijd", at, rcut)
    sy = at.get_chemical_symbols()
    fp = set()
    for k in range(len(at)):
        m = i == k
        fp.add((sy[k],) + tuple(sorted(zip(np.round(d[m], 3).tolist(), [sy[x] for x in j[m]]))[:n]))
    return fp


def li3p_ideal(a=None, c=None):
    """MP mp-736 (Li₃P · P6₃/mmc) 를 **이상 육방** 셀로 — MP 파일 반올림 (격자 1e-7 · 분수 1/3 = 0.333333) 을 맞춘다 (내부 z(4f) 는 그대로) ·
    a · c 를 주면 그 값으로 (S0 · 모형). 맞춤 (hexl) 과 같은 계량이어야 Li 쪽 사상이 같은 셀에 닿는다 (2026-12-01 실측: 1.2e-6 Å 어긋남)."""
    from ase.io import read
    mp = read(os.path.join(REPO, MP_FILES["Li3P"]))
    C0 = mp.cell.array
    a = a or float(np.linalg.norm(C0[0])); c = c or float(np.linalg.norm(C0[2]))
    fr = mp.get_scaled_positions(wrap=True)
    for k in range(3):
        for t_ in (1 / 3, 2 / 3):
            m = np.abs(fr[:, k] - t_) < 1e-5
            fr[m, k] = t_
    at = mp.copy()
    at.set_cell([[a, 0, 0], [-a / 2, a * math.sqrt(3) / 2, 0], [0, 0, c]], scale_atoms=False)
    at.set_scaled_positions(fr)
    return at


def s0_prototypes(L=None):
    """S0 상 (사전등록 §8): 입방 bcc Li · Li₂S · LiCl · Li₁₅Ag (16 자리) — 원형에서 · Li₃P 는 MP 파일 (육방 · 내부 좌표 그대로).
    Li₂S · LiCl 은 MP 파일과 같은 구조임을 거리 지문으로 확인한다 (원시 셀 · 데카르트 축을 맞추려고 원형을 쓴다 · 자유 좌표 없음)."""
    from ase.build import bulk
    from ase.io import read
    L = L or PROV
    out = {"Li_bcc": bulk("Li", "bcc", a=L["a_Li"])}
    mp_li2s, mp_licl = read(os.path.join(REPO, MP_FILES["Li2S"])), read(os.path.join(REPO, MP_FILES["LiCl"]))
    a_li2s_mp = float(np.linalg.norm(mp_li2s.cell.array[0])) * math.sqrt(2)
    a_licl_mp = float(mp_licl.cell.array[0, 0])
    for name, proto, mp in (("Li2S", bulk("SLi2", "fluorite", a=a_li2s_mp), mp_li2s), ("LiCl", bulk("LiCl", "rocksalt", a=a_licl_mp), mp_licl)):
        if _nn_fingerprint(proto) != _nn_fingerprint(mp):
            raise SlabError(f"S0 {name}: 원형이 MP 파일 ({MP_FILES[name]}) 과 거리 지문이 다르다 — 원형을 쓰지 않는다")
        out[name] = proto
    li15 = bulk("Li", "bcc", a=L["a_Li"], cubic=True).repeat((2, 2, 2))
    sy = li15.get_chemical_symbols(); sy[0] = "Ag"; li15.set_chemical_symbols(sy)
    out["Li15Ag"] = li15
    out["Li3P"] = li3p_ideal()
    return out, {"Li2S_a_MP_A": a_li2s_mp, "LiCl_a_MP_A": a_licl_mp}


def s0_inputs(out, pseudo_dir, li3ag_dir=None, L=None):
    """S0 입력 — <out>/<상>_<점>/scf.in (run_force_check_scf.sh 가 그대로 받는 꼴) + s0_plan.json.
    설정 = §8 (52/520 · PBE+D3(BJ) 2체 · mv 0.01 · nspin 1 · local-TF 0.3 · conv 1e-8 · 'relax' 고정셀 = 이온만 · tstress) ·
    k = 상 가운데 셀에서 0.20 규칙 (그 상의 점은 같은 k) · 입방 = 부피 ±6 % 7 점 · Li₃P = a · c ±2 % 5×5 · Li₃Ag = 받은 구조가 입방일 때만.
    ⛔ vc-relax 를 쓰지 않는다 (CLAUDE.md) · 격자 값은 여기서 정하지 않는다 (집계 --s0_collect)."""
    import build_aprime_s3 as B3
    protos, mp = s0_prototypes(L)
    if li3ag_dir:
        pv = load_li3ag(li3ag_dir)
        if pv["cubic"]:
            from ase.io import read
            protos["Li3Ag"] = read(pv["prim_path"])
    os.makedirs(out, exist_ok=True)
    plan = {"schema": SCHEMA_S0, "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "settings": "§8 S0 — 52/520 · PBE+D3(BJ) 2체 · mv 0.01 · nspin 1 · local-TF 0.3 · conv 1e-8 · relax (이온만 · 셀 고정) · tstress",
            "pseudo_dir": pseudo_dir, "pp_files": list(S0_PP), "pp_sha256": {f: B3.PP_SHA[f] for f in S0_PP}, "mp_reference": mp, "phases": {}}
    if li3ag_dir:
        plan["li3ag"] = {k: pv[k] for k in ("material_id", "spacegroup_mp", "spacegroup_check", "cubic", "prim_sha256")}
        if not pv["cubic"]:
            plan["li3ag"]["⚠"] = "입방이 아니다 — §8 은 'Li₃Ag (입방이면)' 만 정했다 → S0 에 넣지 않는다 (사용자 결정)"
    for name, at in protos.items():
        A0 = at.cell.array.copy()
        k = kgrid(A0)
        pts = []
        if name == "Li3P":
            grid = [(x, y) for x in LI3P_PTS for y in LI3P_PTS]
        else:
            grid = [(x, None) for x in EOS_V_PTS]
        for x, y in grid:
            a = at.copy()
            if name == "Li3P":
                C = A0.copy(); C[:2] *= (1 + x); C[2] *= (1 + y)
                tag = f"a{int(round(x * 100)):+d}_c{int(round(y * 100)):+d}"
            else:
                C = A0 * (1 + x) ** (1.0 / 3.0)
                tag = f"v{int(round(x * 100)):+d}"
            a.set_cell(C, scale_atoms=True)
            d = os.path.join(out, f"{name}_{tag}")
            os.makedirs(d, exist_ok=True)
            txt = B3.qe_input(a, f"s0_{name}_{tag}", k, pseudo_dir, calc="relax", smearing=("mv", 0.01), tstress=True)
            p = os.path.join(d, "scf.in")
            open(p, "w", encoding="utf-8").write(txt)
            pts.append({"tag": tag, "dir": f"{name}_{tag}", "x": x, "y": y, "V_A3": float(abs(np.linalg.det(C))), "cell_A": C.tolist(), "scf_in_sha256": _sha(p)})
        plan["phases"][name] = {"n_atoms": len(at), "formula": at.get_chemical_formula(), "k": list(k), "ref_cell_A": A0.tolist(),
                                "kind": "a_c_grid" if name == "Li3P" else "volume_eos", "points": pts}
    _jdump(plan, os.path.join(out, "s0_plan.json"))
    return plan


_RE_E = r"^!\s+total energy\s+=\s+(-?\d+\.\d+)\s+Ry"


def parse_s0_out(path):
    """S0 점 하나 — 완료 (JOB DONE · SCF 수렴 · 힘 · bfgs converged · 응력) 와 마지막 '!' 에너지 (eV · 원자료)."""
    import re
    if not os.path.isfile(path):
        return {"ok": False, "why": "출력 없음"}
    t = open(path, encoding="utf-8", errors="replace").read()
    need = {"JOB DONE": "JOB DONE", "convergence has been achieved": "SCF 수렴", "Forces acting on atoms": "힘", "bfgs converged in": "bfgs 수렴",
            "total   stress": "응력"}
    miss = [v for k, v in need.items() if k not in t]
    if "bfgs failed" in t:
        miss.append("bfgs failed")
    es = re.findall(_RE_E, t, flags=re.M)
    if not es:
        miss.append("에너지 줄")
    if miss:
        return {"ok": False, "why": "없음/실패: " + " · ".join(miss)}
    return {"ok": True, "E_eV": float(es[-1]) * 13.605693122994}


def s0_collect(run_dir):
    """S0 집계 → s0_lattice.json 내용. 게이트 = 점 전부 완료 · 극소가 훑은 범위 **안** (끝점 아님) · (Li₃P) 2 차 맞춤 헤시안 양정치.
    입방 = ase EquationOfState BM3 (b2o3_eos_fit 방식) → V₀ → a · Li₃P = E(a, c) 2 차 다항 최소 → a₀ · c₀.
    ⛔ 화면에는 게이트만 (격자 · E₀ · B₀ 는 파일에만)."""
    from ase.eos import EquationOfState
    plan = json.load(open(os.path.join(run_dir, "s0_plan.json"), encoding="utf-8"))
    if plan.get("schema") != SCHEMA_S0:
        raise SlabError("s0_plan.json schema 불일치")
    res = {"schema": SCHEMA_LAT, "s0_plan_sha256": _sha(os.path.join(run_dir, "s0_plan.json")), "prereg_sha256": plan["prereg_sha256"], "phases": {}}
    for name, ph in plan["phases"].items():
        rows, bad = [], []
        for pt in ph["points"]:
            if _sha(os.path.join(run_dir, pt["dir"], "scf.in")) != pt["scf_in_sha256"]:
                bad.append(f"{pt['dir']}: scf.in 이 계획과 다르다")
                continue
            r = parse_s0_out(os.path.join(run_dir, pt["dir"], "scf.out"))
            if not r["ok"]:
                bad.append(f"{pt['dir']}: {r['why']}")
                continue
            rows.append((pt, r["E_eV"]))
        rec = {"n_points": len(ph["points"]), "n_ok": len(rows), "problems": bad}
        if bad:
            rec["gate"] = "INCOMPLETE"
            res["phases"][name] = rec
            continue
        if ph["kind"] == "volume_eos":
            import warnings
            V = np.array([p["V_A3"] for p, _ in rows]); E = np.array([e for _, e in rows])
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")                    # 맞춤 실패는 아래 게이트가 FAIL 로 적는다 (경고 줄은 찍지 않는다)
                try:
                    v0, e0, Bm = EquationOfState(V, E, eos="birchmurnaghan").fit()
                except Exception:  # noqa: BLE001
                    v0, e0, Bm = float("nan"), float("nan"), float("nan")
                v0 = float(v0) if np.isfinite(v0) and v0 > 0 else float("nan")
            inside = bool(np.isfinite(v0) and V.min() < v0 < V.max())
            s = (v0 / abs(np.linalg.det(np.array(ph["ref_cell_A"])))) ** (1.0 / 3.0) if np.isfinite(v0) else float("nan")
            rec.update({"V0_A3": float(v0), "E0_eV_raw": float(e0), "B0_GPa_raw": float(Bm * 160.21766208), "scale_vs_ref": float(s),
                        "gate": "PASS" if inside else "FAIL", "gate_rule": "BM3 V₀ 가 7 점 부피 범위 안 (끝점 아님)"})
            if name == "Li_bcc":
                rec["a_A"] = float((2 * v0) ** (1 / 3))
            elif name in ("Li2S", "LiCl"):
                rec["a_A"] = float((4 * v0) ** (1 / 3))
            elif name == "Li15Ag":
                rec["a_bcc_A"] = float((v0 / 8) ** (1 / 3))
            else:
                rec["cell_A"] = (np.array(ph["ref_cell_A"]) * s).tolist()
        else:
            A0 = np.array(ph["ref_cell_A"]); a0, c0 = float(np.linalg.norm(A0[0])), float(np.linalg.norm(A0[2]))
            X = np.array([[p["x"], p["y"]] for p, _ in rows]); E = np.array([e for _, e in rows])
            a, c = a0 * (1 + X[:, 0]), c0 * (1 + X[:, 1])
            M = np.column_stack([np.ones_like(a), a, c, a * a, c * c, a * c])
            p = np.linalg.lstsq(M, E, rcond=None)[0]
            H = np.array([[2 * p[3], p[5]], [p[5], 2 * p[4]]])
            ok_h = bool(np.all(np.linalg.eigvalsh(H) > 0))
            amin, cmin = np.linalg.solve(H, -np.array([p[1], p[2]])) if ok_h else (np.nan, np.nan)
            inside = ok_h and a.min() < amin < a.max() and c.min() < cmin < c.max()
            rec.update({"a_A": float(amin), "c_A": float(cmin), "hessian_pos_def": ok_h, "gate": "PASS" if inside else "FAIL",
                        "gate_rule": "2 차 맞춤 헤시안 양정치 · 극소 (a, c) 가 5×5 격자 안"})
        res["phases"][name] = rec
    return res


# ─────────────────────────────── Li₃Ag 받기 (gabia uma env · mp_api) ───────────────────────────────
SCHEMA_LI3AG = "wad_agc_li_li3ag_fetch/v1"


def _mp_fetcher_default(formula):
    """mp_api + pymatgen (gabia uma env) — 키는 환경변수 MP_API_KEY 에서만 읽고 찍지 않는다. MP 의 공간군과 우리 대칭 검사 (spglib) 를 둘 다 낸다."""
    key = os.environ.get("MP_API_KEY")
    if not key:
        raise SlabError("MP_API_KEY 가 없다 — 키 줄을 따로 붙여넣고 다시 (키는 찍지 않는다)")
    from mp_api.client import MPRester
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
    from pymatgen.io.vasp import Poscar
    with MPRester(key) as mpr:
        docs = mpr.materials.summary.search(formula=formula, fields=["material_id", "formula_pretty", "energy_above_hull", "nsites", "symmetry", "structure"])
        try:
            ver = str(mpr.get_database_version())
        except Exception:  # noqa: BLE001
            ver = None
    out = []
    for d in docs:
        st = d.structure
        sga = SpacegroupAnalyzer(st, symprec=0.01)
        prim = sga.get_primitive_standard_structure()
        sym = d.symmetry
        out.append({"material_id": str(d.material_id), "formula_pretty": str(d.formula_pretty), "energy_above_hull": d.energy_above_hull,
                    "nsites": int(d.nsites), "spacegroup_mp": {"symbol": getattr(sym, "symbol", None), "number": getattr(sym, "number", None),
                                                               "crystal_system": str(getattr(sym, "crystal_system", None))},
                    "spacegroup_check": {"symbol": sga.get_space_group_symbol(), "number": sga.get_space_group_number(), "symprec": 0.01, "tool": "pymatgen SpacegroupAnalyzer (spglib)"},
                    "poscar": Poscar(st).get_str(), "prim_poscar": Poscar(prim).get_str(),
                    "raw_doc_keys": sorted(k for k in ("material_id", "formula_pretty", "energy_above_hull", "nsites", "symmetry"))})
    return out, ver


def fetch_li3ag(out_dir, fetcher=None, formula="Li3Ag"):
    """사전등록 §1 B8a 규칙: summary 검색 formula 'Li3Ag' · e_above_hull 최소 · 같으면 원자 수 적은 쪽 (그래도 같으면 material_id 사전순 — 결정적 ·
    사전등록에 없는 마지막 칸) → 파일 셋 (MP 구조 · 원시 표준 셀 · 받은 기록). 공간군은 MP 값과 우리 검사 둘 다 적고 지어내지 않는다 —
    둘이 다르면 기록에 '불일치' 를 남기고 멈춘다 (rc ≠ 0 · 사람이 본다). 옛 id: MP 문서에 따로 없으면 '없음 (받은 id 하나)' 로 적는다."""
    docs, ver = (fetcher or _mp_fetcher_default)(formula)
    if not docs:
        raise SlabError(f"MP 에 {formula} 가 없다 — B8a 는 사용자 결정 (지어내지 않는다)")
    for d in docs:
        if d.get("energy_above_hull") is None or d.get("nsites") is None:
            raise SlabError(f"{d.get('material_id')}: e_above_hull · nsites 가 비었다 — 고를 수 없다")
    docs = sorted(docs, key=lambda d: (float(d["energy_above_hull"]), int(d["nsites"]), str(d["material_id"])))
    d = docs[0]
    ties = [x["material_id"] for x in docs if abs(float(x["energy_above_hull"]) - float(d["energy_above_hull"])) < 1e-12]
    mid = d["material_id"]
    safe = mid.replace("/", "_")
    os.makedirs(out_dir, exist_ok=True)
    p1, p2 = os.path.join(out_dir, f"li3ag_{safe}.vasp"), os.path.join(out_dir, f"li3ag_{safe}_prim.vasp")
    open(p1, "w", encoding="utf-8").write(d["poscar"]); open(p2, "w", encoding="utf-8").write(d["prim_poscar"])
    sgm, sgc = d.get("spacegroup_mp") or {}, d.get("spacegroup_check") or {}
    agree = sgm.get("number") is not None and sgm.get("number") == sgc.get("number")
    num = sgc.get("number") if agree else None
    rec = {"schema": SCHEMA_LI3AG, "prereg": PREREG, "rule": "§1 B8a: formula Li3Ag · e_above_hull 최소 · 같으면 원자 수 적은 쪽 · (그래도 같으면 id 사전순)",
           "material_id": mid, "material_id_old": d.get("material_id_old") or "MP 문서에 따로 없음 (받은 id 하나 — id 이전 중이라 새 · 옛 짝은 MP 쪽에서 확인)",
           "id_scheme": "새 체계 (문자)" if not mid.replace("mp-", "").isdigit() else "옛 체계 (숫자)",
           "formula_pretty": d["formula_pretty"], "energy_above_hull_eV_atom": float(d["energy_above_hull"]), "nsites": int(d["nsites"]),
           "candidates": [{"material_id": x["material_id"], "energy_above_hull": float(x["energy_above_hull"]), "nsites": int(x["nsites"])} for x in docs],
           "tie_at_min_hull": ties, "spacegroup_mp": sgm, "spacegroup_check": sgc, "spacegroup_agree": agree,
           "cubic": bool(agree and num is not None and 195 <= int(num) <= 230), "database_version": ver,
           "files": {"mp": os.path.basename(p1), "prim": os.path.basename(p2)}, "sha256": {"mp": _sha(p1), "prim": _sha(p2)},
           "fetched_at": time.strftime("%Y-%m-%d %H:%M:%S"), "⛔": "에너지 값은 MP 의 e_above_hull 하나만 (고르기 규칙) — 우리 계산값 아님"}
    pv = os.path.join(out_dir, f"li3ag_{safe}_provenance.json")
    _jdump(rec, pv)
    return rec, pv


def load_li3ag(dir_):
    """받은 기록 → 원시 셀 경로 · sha256 대조 (손댄 파일 거부)."""
    import glob
    ps = sorted(glob.glob(os.path.join(dir_, "li3ag_*_provenance.json")))
    if len(ps) != 1:
        raise SlabError(f"{dir_}: Li₃Ag 받은 기록이 {len(ps)} 개 — 하나여야 한다")
    rec = json.load(open(ps[0], encoding="utf-8"))
    if rec.get("schema") != SCHEMA_LI3AG:
        raise SlabError("Li₃Ag 기록 schema 불일치")
    pp = os.path.join(dir_, rec["files"]["prim"])
    if _sha(pp) != rec["sha256"]["prim"] or _sha(os.path.join(dir_, rec["files"]["mp"])) != rec["sha256"]["mp"]:
        raise SlabError("Li₃Ag 파일 sha256 가 받은 기록과 다르다 (손댄 구조?)")
    if not rec.get("spacegroup_agree"):
        raise SlabError("Li₃Ag 공간군: MP 값과 우리 검사가 다르다 — 지어내지 않는다 · 사람이 본다")
    return {"material_id": rec["material_id"], "spacegroup_mp": rec["spacegroup_mp"], "spacegroup_check": rec["spacegroup_check"],
            "cubic": rec["cubic"], "prim_path": pp, "prim_sha256": rec["sha256"]["prim"], "record": rec}


def li3ag_report(dir_, tol=0.3):
    """기하 보고 (사전등록 덧붙임 재료 · 에너지 없음): ① 규칙 (a) — 원시 셀의 모든 원자가 한 Bravais 격자 (자리 하나에 원자 하나) 위에 0.3 Å 안인가
    (아핀 사상 뒤 bcc 자리 · 사전등록 문구) + 가장 가까운 이상 bcc · fcc 계량과의 주 늘임 (⚠ 아핀이면 fcc 질서도 통과한다 — 질문) ·
    ② 규칙 (b) 후보 — |h|,|k|,|l| ≤ 2 면의 d_hkl 내림차순 (같으면 지수 합 작은 쪽) 상위 8 개."""
    import itertools
    from ase.io import read
    pv = load_li3ag(dir_)
    at = read(pv["prim_path"])
    C = at.cell.array; N = len(at); X = at.get_positions()
    found = []
    for a_ in range(1, N + 1):
        if N % a_:
            continue
        for b_ in range(1, N // a_ + 1):
            if (N // a_) % b_:
                continue
            c_ = N // a_ // b_
            for d1 in range(b_):
                for e1 in range(c_):
                    for f1 in range(c_):
                        H = np.array([[a_, 0, 0], [d1, b_, 0], [e1, f1, c_]], float)
                        Ab = np.linalg.solve(H, C)          # 부분격자 기저 (행) — 셀 = H @ Ab
                        fr = X @ np.linalg.inv(Ab)
                        dev = np.linalg.norm((fr - np.rint(fr)) @ Ab, axis=1).max()
                        if dev <= tol:
                            found.append((float(dev), H.astype(int).tolist(), Ab))
    rep = {"material_id": pv["material_id"], "spacegroup": pv["spacegroup_check"], "n_prim": N, "rule_a_simple_lattice": bool(found)}
    if found:
        dev, H, Ab = min(found, key=lambda q: q[0])
        from ase.geometry import minkowski_reduce
        R, _ = minkowski_reduce(Ab)
        G = R @ R.T
        V = abs(np.linalg.det(R))
        best = {}
        for kind, base in (("bcc", 0.5 * np.array([[-1, 1, 1], [1, -1, 1], [1, 1, -1]], float)), ("fcc", 0.5 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float))):
            aa = (V / abs(np.linalg.det(base))) ** (1 / 3)
            Bi = base * aa
            sbest = None
            for perm in itertools.permutations(range(3)):
                for sg in itertools.product((1, -1), repeat=3):
                    Bv = Bi[list(perm)] * np.array(sg)[:, None]
                    Gi = Bv @ Bv.T
                    w = np.linalg.eigvalsh(np.linalg.solve(Gi, G))
                    st = float(np.max(np.abs(np.sqrt(np.abs(w)) - 1)))
                    sbest = st if sbest is None else min(sbest, st)
            best[kind] = {"a_ideal_A": round(aa, 4), "max_principal_stretch_pct": round(100 * sbest, 2)}
        rep.update({"rule_a_max_dev_A": round(dev, 4), "sublattice_HNF": H, "nearest_metric": best})
    rec = 2 * math.pi * np.linalg.inv(C).T
    cands = []
    for h, k, l in itertools.product(range(-2, 3), repeat=3):
        if (h, k, l) == (0, 0, 0) or math.gcd(math.gcd(abs(h), abs(k)), abs(l)) != 1:
            continue
        if (h, k, l) < (0, 0, 0) and (-h, -k, -l) != (h, k, l):
            continue
        g = h * rec[0] + k * rec[1] + l * rec[2]
        cands.append((round(2 * math.pi / np.linalg.norm(g), 6), abs(h) + abs(k) + abs(l), (h, k, l)))
    cands = sorted(set(cands), key=lambda q: (-q[0], q[1], q[2]))
    rep["rule_b_candidates_d_hkl_A"] = [{"hkl_prim": list(c[2]), "d_A": c[0]} for c in cands[:8]]
    rep["⛔"] = "기하만 — 면 · 셀 · 두께는 사전등록 덧붙임 (U8 · 결과 전) 에서 정한다 · 이 도구는 B8a 모형을 만들지 않는다"
    return rep


# ─────────────────────────────── 슬랩 (상대 · Li) ───────────────────────────────
LI_ORIENT = {"110": ((1, 1, 0), (0, 0, 1), (0.5, -0.5, 0.5)), "100": ((0, 0, 1), (1, 0, 0), (0, 1, 0)), "111": ((1, 1, 1), (1, -1, 0), (1, 0, -1))}
FCC111 = ((1, 1, 1), (0.5, -0.5, 0.0), (0.5, 0.0, -0.5))
PAIRS_U = ("B1s", "B1l", "B2", "B3", "B4", "B5", "B5ctl", "B6", "B7", "B7rev", "B8b", "E1", "E2")   # B8a 는 덧붙임 뒤 (U8)
B1_TERM = {"B1s": "s_outer", "B1l": "li_outer"}
PAIR_NOTE = {"B1s": "LPSCl(001) S 바깥 | Li(100) — 반응 전 · 강체 + Li 이완판", "B1l": "LPSCl(001) Li·PS₄ 바깥 | Li(100) — 반응 전 · 강체 + Li 이완판",
             "B2": "Li₂S(111) | Li(100)", "B3": "Li₃P(0001) | Li(110)", "B4": "LiCl(100) | Li(110)", "B5": "흑연(0001) AB 3 | Li(110)",
             "B5ctl": "흑연 2×2 | Li(111) 1×1 (면 대조 · 정보)", "B6": "Li √3 흡착 흑연 | Li(110) (면 (i))", "B7": "Ag(111) | Li(110)",
             "B7rev": "Ag(111) | Li(110) 역하중 (Li 무변형 · Ag 변형 · 민감도)", "B8b": "Li(Ag) 6.25 % bcc(110) | Li(110) (정합 · bcc 이어짐 덧점)",
             "E1": "흑연 zigzag 가장자리 (ABC) | LPSCl(001) 1×1 (S 바깥)", "E2": "흑연 zigzag 가장자리 (AB) | Li(110)"}


def _slab(sym, pos, cell2, c=40.0):
    from ase import Atoms
    C = np.zeros((3, 3)); C[:2, :2] = np.asarray(cell2, float); C[2, 2] = c
    return Atoms(sym, positions=np.asarray(pos, float), cell=C, pbc=(True, True, False))


def bcc_prim(a, el="Li"):
    from ase.build import bulk
    return bulk(el, "bcc", a=a)


def li_period(a, facet):
    n, u1, u2 = LI_ORIENT[facet]
    per = B.oriented_period(bcc_prim(a), n, a * np.array(u1, float), a * np.array(u2, float))
    if np.abs(per["B2"] - li2d(a, facet)).max() > 1e-9:
        raise SlabError(f"Li({facet}) 면내 기저가 맞춤 기저 (match.py) 와 다르다")
    return per


def fcc111_period(a, el):
    from ase.build import bulk
    n, u1, u2 = FCC111
    return B.oriented_period(bulk(el, "fcc", a=a), n, a * np.array(u1), a * np.array(u2))


def layer_slab(per, n_planes, M, spacing=None, F=None, start=0, el_map=None):
    """주기 면을 n_planes 개 쌓아 초격자 M 으로 — spacing 을 주면 면 간격을 그 값으로 (원 간격 비례 · 포아송) · F = 면내 사상."""
    planes = B.stack_planes(per, n_planes, start)
    zs = None
    if spacing is not None:
        if len(per["planes"]) != 1:
            raise SlabError("layer_slab: 층간 (포아송) 은 주기당 면 하나인 슬랩 (bcc · fcc) 에만")
        zs = [z * (spacing / per["h"]) for z, _ in planes]
    sym, pos, lay, c2 = B.layer_supercell(planes, per["B2"], M, zs=zs, F=F)
    return _slab(sym, pos, c2), lay


def graphite_planes(a, n, start_type=0, d=None):
    d = d or D_GR
    A_ = [(0.0, 0.0), (1 / 3, 1 / 3)]; B_ = [(1 / 3, 1 / 3), (2 / 3, 2 / 3)]
    return [(k * d, [("C", f) for f in (A_ if (k + start_type) % 2 == 0 else B_)]) for k in range(n)]


def sqrt3_frame_planes(a, n_c, d=None, adlayer=True, h_ad=ADLI_H_A):
    """흑연 AB n_c 장 + (맨 위 시트 육각 중심) Li √3×√3R30° — **√3 셀 틀** (hexl(a√3)) 의 분수좌표로 (B6 맞춤 상대 격자와 같은 틀)."""
    d = d or D_GR
    g = hexl(a)
    P6g = np.column_stack([g[:, 0] + g[:, 1], -g[:, 0] + 2 * g[:, 1]])      # 흑연 틀의 √3 셀 (a√3 · 30° · 90°)
    rot = np.array([[math.cos(-math.pi / 6), -math.sin(-math.pi / 6)], [math.sin(-math.pi / 6), math.cos(-math.pi / 6)]])
    if np.abs(rot @ P6g - hexl(a * math.sqrt(3))).max() > 1e-9:
        raise SlabError("√3 틀 회전 검산 실패")
    out = []
    for k, (z, at) in enumerate(graphite_planes(a, n_c, d=d)):
        fr = []
        for s, f in at:
            for i in range(-3, 4):
                for j in range(-3, 4):
                    q = np.linalg.solve(P6g, g @ (np.array(f) + [i, j]))
                    q = np.where(np.abs(q) < 1e-9, 0.0, q); q = np.where(np.abs(q - 1) < 1e-9, 1.0, q)
                    if (q >= 0).all() and (q < 1).all():
                        fr.append((s, (round(float(q[0]), 10), round(float(q[1]), 10))))
        fr = sorted(set(fr), key=lambda x: (x[1], x[0]))
        if len(fr) != 6:
            raise SlabError(f"√3 셀 시트 원자 {len(fr)} ≠ 6")
        out.append((z, fr))
    if adlayer:
        top_type = (n_c - 1) % 2
        hol = (2 / 3, 2 / 3) if top_type == 0 else (0.0, 0.0)
        hs = []
        for i in range(-3, 4):
            for j in range(-3, 4):
                q = np.linalg.solve(P6g, g @ (np.array(hol) + [i, j]))
                q = np.where(np.abs(q) < 1e-9, 0.0, q); q = np.where(np.abs(q - 1) < 1e-9, 1.0, q)
                if (q >= 0).all() and (q < 1).all():
                    hs.append((round(float(q[0]), 10), round(float(q[1]), 10)))
        hs = sorted(set(hs))
        if len(hs) != 3:
            raise SlabError(f"√3 셀 육각 중심 {len(hs)} ≠ 3")
        out.append((out[-1][0] + h_ad, [("Li", hs[0])]))            # 셋은 흑연 병진으로 등가 — 사전순 첫째 (결정적)
    return out


def zigzag_edge(a, n_along, stacking, depth, d=None, ch=CH_A):
    """흑연 zigzag 가장자리 판 (사전등록 §1 · §2): 시트가 계면에 수직 · x = zigzag (주기 a) · y = 시트 쌓임 (간격 d) · z = 깊이 (판 법선).
    깊이 주기 √3a 마다 시트당 C 4 개 ((0,0) (a/2,δ) (a/2,3δ) (0,4δ) · δ = a/(2√3)) · 양쪽 면 가장자리 C 에 H (C–H 1.09 · 대칭 판 · 쌍극자 0).
    쌓임 AB / ABC: 시트 k 의 시트 안 이동 = k·(a/2, δ) 를 |z 이동| 최소인 대표로 (ABC 셋째 = (−a/2, −δ)).
    반환 (sym, pos, rect (2×2 행 = (n_along·a, 0) · (0, n_sheet·d)), layer_id) — layer_id = 시트마다 zigzag 사슬 번호 (H 는 붙은 C 의 사슬)."""
    d = d or D_GR
    dl = a / (2 * math.sqrt(3))
    nsh = {"AB": 2, "ABC": 3}[stacking]
    offs = [(0.0, 0.0), (a / 2, dl), (-a / 2, -dl)][:nsh]
    sym, pos, lid = [], [], []
    base = [(0.0, 0.0, 0), (a / 2, dl, 0), (a / 2, 3 * dl, 1), (0.0, 4 * dl, 1)]     # (x, z, 사슬)
    per = 6 * dl
    for k in range(nsh):
        ox, oz = offs[k]
        for p in range(depth):
            for i in range(n_along):
                for bx, bz, ch_ in base:
                    sym.append("C"); pos.append([(bx + ox + i * a) % (n_along * a), k * d, bz + oz + p * per]); lid.append((k, 2 * p + ch_))
        zb, zt = oz, oz + (depth - 1) * per + 4 * dl
        for i in range(n_along):
            sym.append("H"); pos.append([(0.0 + ox + i * a) % (n_along * a), k * d, zb - ch]); lid.append((k, 0))
            sym.append("H"); pos.append([(0.0 + ox + i * a) % (n_along * a), k * d, zt + ch]); lid.append((k, 2 * depth - 1))
    pos = np.array(pos); pos[:, 2] -= pos[:, 2].min()
    return sym, pos, np.array([[n_along * a, 0.0], [0.0, nsh * d]]), lid


def _wrap_to_cell(pos, cell2):
    fr = np.linalg.solve(np.asarray(cell2, float).T, pos[:, :2].T).T
    fr = fr - np.floor(fr + 1e-12)
    out = pos.copy(); out[:, :2] = fr @ np.asarray(cell2, float)
    return out


def far_half(at, idx=None):
    """사전등록 §4 A (아래) 고정 = 계면 반대쪽 절반 (원자 단위 · 중심면 (z_min + z_max)/2 이하 · 동률은 고정 쪽) — se_sym_slab.fixed_mask_policy far_half 와 같은 뜻."""
    idx = list(range(len(at))) if idx is None else list(idx)
    z = at.get_positions()[idx, 2]
    mid = 0.5 * (z.min() + z.max())
    return sorted(int(i) for i, zz in zip(idx, z) if zz <= mid + 1e-6)


def far_half_lpscl(A, sentinel_z=None):
    """LPSCl 은 그 함수 그대로 (사전등록 §4) — se_sym_slab.fixed_mask_policy 를 A + 표지 원자 (Ag · 계면 쪽 위) 에 부른다 (원소 역할을 쓰려고)."""
    from ase import Atoms
    x = A.get_positions()
    top = x[:, 2].max() + (3.0 if sentinel_z is None else sentinel_z)
    prox = A.copy() + Atoms("Ag", positions=[[x[:, 0].mean(), x[:, 1].mean(), top]])
    got = S.fixed_mask_policy(prox, ads_elements=("Ag",), substrate_elements=S.SE_ELEMENTS)
    mine = far_half(A)
    if got != mine:
        raise SlabError("LPSCl far_half: fixed_mask_policy 와 원자 단위 규칙이 다르다")
    return got


def back_layers(at, idx, n=2, tol=0.1, from_top=True, layer_id=None):
    """사전등록 §4 B (위) = 계면 반대쪽 n 층 (면내 고정 · z 자유) — 층 = z 가 tol 안인 원자 묶음 · 가장자리 판은 layer_id (시트마다 사슬)."""
    idx = list(idx)
    if layer_id is not None:
        out = []
        for sh in sorted({li[0] for li in layer_id}):
            ch = sorted({li[1] for li in layer_id if li[0] == sh})
            keep = ch[-n:] if from_top else ch[:n]
            out += [i for i, li in zip(idx, layer_id) if li[0] == sh and li[1] in keep]
        return sorted(out)
    z = at.get_positions()[idx, 2]
    groups = []
    for zz in sorted(z, reverse=from_top):
        if not groups or abs(zz - groups[-1]) > tol:
            groups.append(zz)
    sel = groups[:n]
    return sorted(int(i) for i, zz in zip(idx, z) if any(abs(zz - g) <= tol for g in sel))


# ─────────────────────────────── 쌍 조립 ───────────────────────────────
_PG_CACHE = {}


def pair_geometry(pair, L):
    """쌍마다 맞춤 · 변형 · Λ · 셀 (원자 없이) — 계획 · 포아송 키 · 시험이 같은 함수를 쓴다 (같은 격자 · 같은 쌍은 한 번만 맞춘다 · 사본을 돌려준다)."""
    key = (pair, tuple(sorted((k, float(v)) for k, v in L.items() if isinstance(v, (int, float)) and not isinstance(v, bool))))
    if key not in _PG_CACHE:
        _PG_CACHE[key] = _pair_geometry(pair, L)
    return dict(_PG_CACHE[key])


def _pair_geometry(pair, L):
    g = {"pair": pair, "note": PAIR_NOTE[pair]}
    if pair in ("B1s", "B1l", "B2", "B3", "B4", "B5", "B5ctl", "B6", "B7", "B7rev", "E2"):
        base = "B1" if pair in ("B1s", "B1l") else ("B7" if pair == "B7rev" else pair)
        r, P, Lf = pick_match(base, L)
        Vr, U = r["_Vr"], r["_U"]
        F = Vr @ np.linalg.inv(U)
        lam, la = B.registry_lattice(P, Lf, r)
        g.update({"facet": PICK[base][2], "P": P, "Lf": Lf, "Vr": Vr, "U": U, "nP": r["nP"], "nLi": r["nLi_per_layer"],
                  "M_P": B.int_matrix(P, Vr, f"{pair} 상대 초격자").T, "M_L": B.int_matrix(Lf, U, f"{pair} Li 초격자").T,
                  "eps_pct": r["eps_principal_pct"], "area_pct": r["area_strain_pct"]})
        if pair == "B7rev":
            Fr = U @ np.linalg.inv(Vr)
            e = B.principal_stretch(U, Vr)
            g.update({"F": np.eye(2), "F_partner": Fr, "cell2": U.T, "lam": B.lagrange2(*(Fr @ lam.T).T), "strained": "partner",
                      "eps_pct": [round(100 * float(x), 3) for x in e], "area_pct": round(100 * (abs(np.linalg.det(U)) / abs(np.linalg.det(Vr)) - 1), 3)})
            g["lam"] = np.array(g["lam"])
        else:
            g.update({"F": F, "F_partner": np.eye(2), "cell2": Vr.T, "lam": lam, "strained": "Li"})
    elif pair == "B8b":
        aA, aL = L["a_Li15Ag"], L["a_Li"]
        P = li2d(aA, "110"); Lf = li2d(aL, "110"); M = np.array([[4, 0], [0, 2]])
        Vr, U = P @ M.T, Lf @ M.T
        F = Vr @ np.linalg.inv(U)
        r = {"_Vr": Vr, "_U": U, "nP": 1, "nLi_per_layer": 8}
        lam, la = B.registry_lattice(Vr, Lf, r)
        e = B.principal_stretch(Vr, U)
        g.update({"facet": "110", "P": Vr, "Lf": Lf, "Vr": Vr, "U": U, "nP": 1, "nLi": 8, "M_P": M, "M_L": M, "F": F, "F_partner": np.eye(2),
                  "cell2": Vr.T, "lam": lam, "strained": "Li", "eps_pct": [round(100 * float(x), 3) for x in e],
                  "area_pct": round(100 * (abs(np.linalg.det(Vr)) / abs(np.linalg.det(U)) - 1), 3)})
    elif pair == "E1":
        aS, a = L["a_SE"], L["a_C"]
        Vr = sq(aS); Ue = rect(4 * a, 3 * L["d_gr"])
        Fe = Vr @ np.linalg.inv(Ue)
        r = {"_Vr": Vr, "_U": Ue, "nP": 1, "nLi_per_layer": 4}
        lam, la = B.registry_lattice(Vr, rect(a, 3 * L["d_gr"]), r)
        g.update({"facet": None, "P": Vr, "Vr": Vr, "U": Ue, "F": np.eye(2), "F_partner": Fe, "cell2": Vr.T, "lam": lam, "strained": "carbon (A1 규약 · SE 고정)",
                  "eps_pct": [round(100 * (aS / (4 * a) - 1), 3), round(100 * (aS / (3 * L["d_gr"]) - 1), 3)],
                  "area_pct": round(100 * (aS * aS / (4 * a * 3 * L["d_gr"]) - 1), 3)})
    else:
        raise SlabError(f"모르는 쌍 {pair}")
    g["label_area"] = B.principal_strain_guard(g["eps_pct"], g["area_pct"], f"{pair} G6")
    g["lam_area"] = float(abs(np.linalg.det(np.asarray(g["lam"]))))
    return g


def _poisson_cell(per, F, lam_scale, el):
    """변형된 bulk (포아송 훑기) — 면내 F·B2 · 법선 λ·h · 한 주기 원자 → 3D 주기 (≥ 8 Å 로 늘려 UMA 이웃 안전)."""
    from ase import Atoms
    B2 = per["B2"]; FB = F @ B2
    a3 = np.array([*(F @ (B2 @ per["t"])), lam_scale * per["h"]])
    C = np.array([[*FB[:, 0], 0.0], [*FB[:, 1], 0.0], a3])
    pos = []
    sym = []
    for z, at in per["planes"]:
        for s, fr in at:
            xy = FB @ np.array(fr) + (z / per["h"]) * 0.0
            pos.append([xy[0], xy[1], z * lam_scale]); sym.append(s)
    a = Atoms(sym, positions=pos, cell=C, pbc=True)
    rep = [max(1, int(math.ceil(8.0 / (abs(np.linalg.det(C)) / np.linalg.norm(np.cross(C[(k + 1) % 3], C[(k + 2) % 3])))))) for k in range(3)]
    return a.repeat(rep)


def poisson_specs(L):
    """포아송 훑기 목록 — 변형된 쪽 (Li · B7rev 는 Ag) 마다 7 점 (±3 %) · 키 = <면>__<쌍>."""
    out = {}
    for pair in PAIRS_U:
        if pair in ("E1",):
            continue
        g = pair_geometry(pair, L)
        if pair == "B7rev":
            per = fcc111_period(L["a_Ag"], "Ag"); F = g["F_partner"]; el = "Ag"; key = f"Ag111__{pair}"
        else:
            per = li_period(L["a_Li"], g["facet"]); F = g["F"]; el = "Li"; key = f"Li{g['facet']}__{pair}"
        out[key] = {"pair": pair, "el": el, "facet": "111" if el == "Ag" else g["facet"], "F": F.tolist(), "h_A": per["h"], "lams": [1 + x for x in POISSON_PTS]}
    return out


def poisson_spacing(scan):
    """포아송 7 점 → 2 차 맞춤 극소 λ* (훑은 범위 안 · 곡률 > 0 이어야 한다 · 아니면 거부) → 층간 λ*·h · 극소 원자당 에너지 (γLi 변형본 E_bulk(F) · 원자료)."""
    x = np.array(scan["lams"]); e = np.array(scan["E_per_atom_eV"])
    p = np.polyfit(x, e, 2)
    if p[0] <= 0:
        raise SlabError(f"포아송 {scan.get('key')}: 곡률 ≤ 0 — 극소가 없다 (사용자 결정)")
    lm = -p[1] / (2 * p[0])
    if not (x.min() < lm < x.max()):
        raise SlabError(f"포아송 {scan.get('key')}: 극소 λ* 가 ±3 % 밖 — 외삽하지 않는다 (사용자 결정)")
    return float(lm), float(np.polyval(p, lm))


def partner_slab(pair, g, L, n_units=None, se_layers=2):
    """상대 (아래 · A) 슬랩 — 최종 셀 틀 · z 0 부터. 반환 (Atoms, 메타 dict (종단 · 단위 수 · 기준 원자 · 고정 규칙))."""
    from ase.build import bulk
    from ase.io import read
    meta = {}
    if pair in ("B1s", "B1l", "E1"):
        term = B1_TERM.get(pair, "s_outer")
        if se_layers == 2:
            slab, sm = S.build_slab(read(S.BULK_DEFAULT), term, n_layers=2, vacuum=16.0)
            meta["se_cut"] = sm
        elif se_layers == 4:
            slab, _sp = B.se_slab_from_relaxed(term)
            meta["se_source"] = slab.info.get("source")
        else:
            raise SlabError("SE 두께는 2 (D 모형) · 4 (대조) 만")
        sp = B.RELAXED[term][2]
        if np.abs(slab.cell.array[:2, :2] - np.asarray(g["cell2"])).max() > 1e-6:
            raise SlabError(f"{pair}: SE 슬랩 면내 셀이 맞춤 셀과 다르다")
        x = slab.get_positions(); x[:, 2] -= x[:, 2].min(); slab.set_positions(x)
        reg = B.registry_select(slab, sp, sgn=1.0)
        meta.update({"term": term, "se_layers": se_layers, "a_ref": int(reg["A"]), "a_ref_rule": f"registry_select({sp}) A", "formula": slab.get_chemical_formula()})
        return _slab(slab.get_chemical_symbols(), slab.get_positions(), g["cell2"]), meta, "lpscl"
    if pair == "B2":
        per = B.oriented_period(bulk("SLi2", "fluorite", a=L["a_Li2S"]), FCC111[0], L["a_Li2S"] * np.array(FCC111[1]), L["a_Li2S"] * np.array(FCC111[2]))
        st, npl = B.units_by_largest_gap(per, {"Li": 2, "S": 1})
        nu = n_units or 4
        at, lay = layer_slab(per, nu * npl, g["M_P"], start=st)
        meta.update({"term": "Li–S–Li 삼중층 (Tasker II)", "units": nu})
    elif pair == "B3":
        mp = li3p_ideal(L["a_Li3P"], L["c_Li3P"])
        C1 = mp.cell.array
        per = B.oriented_period(mp, C1[2], C1[0], C1[0] + C1[1])
        st, npl = B.units_by_largest_gap(per, {"Li": 3, "P": 1})
        nu = n_units or 3
        at, lay = layer_slab(per, nu * npl, g["M_P"], start=st)
        meta.update({"term": "Li(4f)–[Li(2b)P]–Li(4f) 샌드위치 (가장 넓은 틈에서 자름)", "units": nu, "internal_z": "MP 분수좌표 그대로 (S0 a · c 로 늘임)"})
    elif pair == "B4":
        a = L["a_LiCl"]
        per = B.oriented_period(bulk("LiCl", "rocksalt", a=a), (0, 0, 1), a * np.array([0.5, 0.5, 0.0]), a * np.array([-0.5, 0.5, 0.0]))
        nu = n_units or 5
        at, lay = layer_slab(per, nu, g["M_P"])
        meta.update({"term": "암염 (100) 층마다 화학량론", "units": nu})
    elif pair in ("B5", "B5ctl"):
        nu = n_units or 3
        planes = graphite_planes(L["a_C"], nu, d=L["d_gr"])
        sym, pos, lay, c2 = B.layer_supercell(planes, hexl(L["a_C"]), g["M_P"])
        at = _slab(sym, pos, c2)
        meta.update({"term": "흑연 기저면 AB (Bernal)", "units": nu})
    elif pair == "B6":
        nu = n_units or 3
        planes = sqrt3_frame_planes(L["a_C"], nu, d=L["d_gr"])
        sym, pos, lay, c2 = B.layer_supercell(planes, hexl(L["a_C"] * math.sqrt(3)), g["M_P"])
        at = _slab(sym, pos, c2)
        meta.update({"term": "흑연 AB + Li √3×√3R30° (맨 위 시트 육각 중심 · C 6 당 Li 1)", "units": nu, "adlayer_h_A": ADLI_H_A})
    elif pair in ("B7", "B7rev"):
        per = fcc111_period(L["a_Ag"], "Ag")
        nu = n_units or 4
        Fp = g["F_partner"]
        at, lay = layer_slab(per, nu, g["M_P"], F=Fp, spacing=None if pair == "B7" else g.get("partner_spacing"))
        meta.update({"term": "fcc(111)", "units": nu})
    elif pair == "B8b":
        per = li_period(L["a_Li15Ag"], "110")
        nu = n_units or 6
        at, lay = layer_slab(per, nu, g["M_P"])
        at = _place_ag_b8b(at, lay, nu)
        meta.update({"term": "Li(Ag) bcc(110) · Ag 3 (계면층 · 3 · 5 층 · 위 층 Ag 와 가장 먼 자리)", "units": nu})
    elif pair == "E2":
        nu = n_units or 3
        sym, pos, rc, lid = zigzag_edge(L["a_C"], 2, "AB", nu, d=L["d_gr"])
        Bm = B.int_matrix(rc.T, g["Vr"], "E2 가장자리 셀")
        if abs(round(abs(np.linalg.det(Bm)))) != 1:
            raise SlabError("E2: 맞춤 셀이 가장자리 직사각과 같은 격자가 아니다")
        at = _slab(sym, _wrap_to_cell(pos, g["cell2"]), g["cell2"])
        meta.update({"term": "zigzag (10-10) H 종단 대칭 판 · AB", "units": nu, "layer_id": lid})
        lay = None
    else:
        raise SlabError(f"상대 슬랩 없음 {pair}")
    x = at.get_positions(); x[:, 2] -= x[:, 2].min(); at.set_positions(x)
    meta["a_ref"] = B.top_layer_min_id(at)
    meta["a_ref_rule"] = "맨 위층 (0.1 Å) 원자 ID 최소"
    meta["formula"] = at.get_chemical_formula()
    return at, meta, "plain"


def _place_ag_b8b(at, lay, n):
    """사전등록 §2 B8b: 6 층 × 8 자리 중 Ag 3 — 계면층 (맨 위) · 3 · 5 층 (계면층부터 홀수) · 층 안 = 위 층 Ag 와 면내 (최소영상) 거리가 가장 먼 자리 ·
    같으면 자리 번호 작은 쪽 · 계면층은 위 층 Ag 가 없어 자리 번호 최소."""
    x = at.get_positions(); C2 = at.cell.array[:2, :2]
    order = sorted(set(lay.tolist()), reverse=True)           # 맨 위 = 계면층
    sy = at.get_chemical_symbols()
    prev = None
    for k in range(0, len(order), 2):                          # 계면층부터 홀수 층 (1 · 3 · 5 …) — 6 층 Ag 3 · 8 층 Ag 4 (6.25 % 유지)
        sites = [int(i) for i in np.where(lay == order[k])[0]]
        if prev is None:
            pick = min(sites)
        else:
            def dmin(i):
                best = np.inf
                for na in (-1, 0, 1):
                    for nb in (-1, 0, 1):
                        v = x[i, :2] - x[prev, :2] + na * C2[0] + nb * C2[1]
                        best = min(best, float(np.hypot(*v)))
                return round(best, 6)
            pick = sorted(sites, key=lambda i: (-dmin(i), i))[0]
        sy[pick] = "Ag"; prev = pick
    at.set_chemical_symbols(sy)
    if sy.count("Ag") != (len(order) + 1) // 2 or abs(sy.count("Ag") / len(sy) - 0.0625) > 1e-9:
        raise SlabError(f"B8b: Ag {sy.count('Ag')} / {len(sy)} — 6.25 % 가 아니다")
    return at


def li_side(pair, g, L, spacing, n_layers=None, facet=None):
    facet = facet or g["facet"]
    n = n_layers or LI_LAYERS[facet]
    per = li_period(L["a_Li"], facet)
    at, lay = layer_slab(per, n, g["M_L"], spacing=spacing, F=g["F"])
    return at, lay


def edge_side_e1(g, L, depth=2):
    sym, pos, rc, lid = zigzag_edge(L["a_C"], 4, "ABC", depth, d=L["d_gr"])
    Fe = g["F_partner"]
    p2 = pos.copy(); p2[:, :2] = (Fe @ pos[:, :2].T).T
    at = _slab(sym, _wrap_to_cell(p2, g["cell2"]), g["cell2"])
    return at, lid


# ─────────────────────────────── 계획 · 모형 · 잡 ───────────────────────────────
PHASES = ("P0", "P1", "P2", "P3", "P4", "P5")
PHASE_NOTE = {"P0": "포아송 층간 (변형된 쪽) · Li₁₅Ag UMA EOS (정보)", "P1": "고립 슬랩 (A · B) · γLi 두께 사다리 · B1 고립 SE · Li",
              "P2": "붙은 상태 9 위치 (+ bcc 이어짐) · B7 역하중", "P3": "B1 강체 d 훑기 (위치마다 12 점)",
              "P4": "B1 Li 이완판 (강체 극소에서)", "P5": "평균형 위치 두께 대조 · G11 SE 4 층 · G12 B6 면 (ii) · γLi 변형본"}
THICK_PAIRS = ("B2", "B3", "B4", "B5", "B5ctl", "B6", "B7", "B8b", "E2")      # §4 두께 대조 (B1 · E1 은 아래 따로) — B7rev 는 B7 의 민감도라 뺀다
THICK_UNITS = {"B2": 4, "B3": 3, "B4": 5, "B5": 3, "B5ctl": 3, "B6": 3, "B7": 4, "B8b": 6, "E2": 3}
PAIR_D0 = {"B1s": None, "B1l": None, "B2": 2.6, "B3": 2.6, "B4": 2.6, "B5": 2.4, "B5ctl": 2.4, "B6": D0["Li-adLi"], "B7": D0["Li-Ag"],
           "B7rev": D0["Li-Ag"], "B8b": D0["Li-Li"], "E1": D0_E1_OPEN, "E2": D0_E2_SCAN}


def tools_sha():
    return {f: _sha(os.path.join(HERE, f)) for f in ("agc_li.py", "build_aprime_interfaces.py", "relax_uma_d3.py", "se_sym_slab.py", "build_aprime_s3.py")}


def _jpath(run, jid, *a):
    return os.path.join(run, "jobs", jid, *a)


def write_model(run, jid, kind, structs, meta, phase, deps=()):
    """잡 하나 = 모형 폴더 jobs/<id>/ (start.extxyz 또는 sp_XX.extxyz · job.json) — 이미 있으면 sha 를 대조만 한다 (다시 쓰지 않는다)."""
    from ase.io import write
    d = _jpath(run, jid)
    jp = os.path.join(d, "job.json")
    if os.path.isfile(jp):
        old = json.load(open(jp, encoding="utf-8"))
        for k, v in old["sha256"].items():
            if _sha(os.path.join(d, k)) != v:
                raise SlabError(f"{jid}: {k} sha256 가 job.json 과 다르다 (손댄 모형?)")
        return old
    os.makedirs(d, exist_ok=True)
    names = ["start.extxyz"] if kind == "relax" else [f"sp_{k:02d}.extxyz" for k in range(len(structs))]
    sha = {}
    for nm, s in zip(names, structs):
        a = s.copy(); a.calc = None; a.set_constraint(); a.set_pbc((True, True, False))
        write(os.path.join(d, nm), a); sha[nm] = _sha(os.path.join(d, nm))
    spec = {"schema": "wad_agc_li_job/v1", "id": jid, "phase": phase, "kind": kind, "deps": list(deps), "files": names, "sha256": sha,
            "n_atoms": len(structs[0]), "meta": meta}
    _jdump(spec, jp)
    return spec


def job_done(run, jid):
    p = _jpath(run, jid, "raw_result.json")
    if not os.path.isfile(p):
        return False
    try:
        r = json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return False
    if r.get("job") != jid:
        return False
    if r.get("kind") == "relax":
        rp = _jpath(run, jid, "relaxed.extxyz")
        return os.path.isfile(rp) and _sha(rp) == r.get("relaxed_sha256")
    return True


def job_failed(run, jid):
    return os.path.isfile(_jpath(run, jid, "failed.json"))


def load_raw(run, jid):
    return json.load(open(_jpath(run, jid, "raw_result.json"), encoding="utf-8"))


def all_jobs(run):
    d = os.path.join(run, "jobs")
    out = []
    for jid in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        p = os.path.join(d, jid, "job.json")
        if os.path.isfile(p):
            out.append(json.load(open(p, encoding="utf-8")))
    return out


def make_plan(run, lattice_path, allow_provisional=False, li3ag_dir=None):
    """계획 — 격자 · 쌍 기하 (맞춤 · 변형 · Λ) · 결속 sha · P0 잡 둘. ⛔ 격자는 S0 만 (잠정 격자는 시험에서만 allow_provisional)."""
    check_prereg()
    L = load_lattice(lattice_path, allow_provisional=allow_provisional)
    if os.path.isfile(os.path.join(run, "plan.json")):
        raise SlabError(f"{run}/plan.json 이 이미 있다 — 다른 계획을 덮지 않는다 (새 RUN 폴더를 쓴다)")
    pairs = {}
    for p in PAIRS_U:
        g = pair_geometry(p, L)
        pairs[p] = {"note": g["note"], "facet": g.get("facet"), "cell2_A": np.asarray(g["cell2"]).tolist(), "eps_pct": g["eps_pct"], "area_pct": g["area_pct"],
                    "label_area": g["label_area"], "strained": g["strained"], "Lambda_A": np.asarray(g["lam"]).tolist(), "Lambda_area_A2": g["lam_area"],
                    "n_registry": REG_N * REG_N + (1 if p == "B8b" else 0)}
    plan = {"schema": SCHEMA_PLAN, "created": time.strftime("%Y-%m-%d %H:%M:%S"), "prereg": PREREG, "prereg_sha256": PREREG_SHA256, "card": CARD,
            "decisions": list(DECISIONS_REQUIRED), "exception": EXCEPTION_ID, "lattice": L, "lattice_file": os.path.abspath(lattice_path) if lattice_path else None,
            "tools_sha256": tools_sha(), "pairs": pairs, "poisson": poisson_specs(L),
            "uma": {"model": "uma-s-1p1", "task": "omat", "inference_settings": "default", "d3": "BJ 2체 (simple-dftd3 · PBE s6 1 · s8 0.7875 · a1 0.4289 · a2 4.4407)",
                    "fmax_eV_A": FMAX, "max_steps": MAX_STEPS, "optimizer": "FIRE", "cell": "고정"},
            "not_in_plan": {"B8a": "Li₃Ag — 받은 뒤 사전등록 덧붙임 (U8 · 결과 전) 이 먼저 · 이 계획에 없다",
                            "B4alt": "LiCl(110) — U4 갈래 (외주가 안 될 때만 · 사용자)"},
            "⛔": "결과 전 — 화면 · 로그에는 진행만 · 값은 jobs/*/raw_result.json (판독은 --readout)"}
    os.makedirs(run, exist_ok=True)
    _jdump(plan, os.path.join(run, "plan.json"))
    write_model(run, "P0__poisson", "sp", [_poisson_cell(li_period(L["a_Li"], "110"), np.eye(2), 1.0, "Li")], {"what": "포아송 훑기 — 계획의 poisson 표를 잡이 직접 만든다 (자리 표시 구조)"}, "P0")
    from ase.build import bulk
    li15 = bulk("Li", "bcc", a=L["a_Li15Ag"], cubic=True).repeat((2, 2, 2)); sy = li15.get_chemical_symbols(); sy[0] = "Ag"; li15.set_chemical_symbols(sy)
    eos = []
    for x in EOS_V_PTS:
        a = li15.copy(); a.set_cell(li15.cell.array * (1 + x) ** (1 / 3), scale_atoms=True); a.set_pbc(True); eos.append(a)
    write_model(run, "P0__eos_Li15Ag", "eos", eos, {"what": "Li₁₅Ag UMA 고정셀 EOS (정보 · 판정은 DFT S0)", "x": list(EOS_V_PTS)}, "P0")
    return plan


def _plan(run):
    p = json.load(open(os.path.join(run, "plan.json"), encoding="utf-8"))
    if p.get("schema") != SCHEMA_PLAN or p.get("prereg_sha256") != PREREG_SHA256:
        raise SlabError("plan.json schema · 사전등록 결속이 다르다")
    return p


def spacings(run, plan):
    r = load_raw(run, "P0__poisson")
    out = {}
    for k, sc in r["scans"].items():
        sc = dict(sc); sc["key"] = k
        lm, eb = poisson_spacing(sc)
        out[k] = {"lam": lm, "d_A": lm * plan["poisson"][k]["h_A"], "E_bulk_per_atom_eV": eb}
    return out


def _masks_A(A, kind):
    return far_half_lpscl(A) if kind == "lpscl" else far_half(A)


def build_base(run):
    """P0 뒤 기본 모형 (P1 · P2) — 쌍마다 고립 A · B · 9 위치 붙음 (+ bcc 이어짐) · B1 고립 SE · Li (강체 상자) · γLi 사다리."""
    plan = _plan(run); L = plan["lattice"]; sp = spacings(run, plan)
    made = []
    for pair in PAIRS_U:
        g = pair_geometry(pair, L)
        if pair == "B7rev":
            g["partner_spacing"] = sp["Ag111__B7rev"]["d_A"]
        A, am, akind = partner_slab(pair, g, L)
        if pair == "E1":
            Bs, blid = edge_side_e1(g, L, depth=2)
            b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=blid)
        else:
            spc = None if pair == "B7rev" else sp[f"Li{g['facet']}__{pair}"]["d_A"]      # B7rev: Li 무변형 → bulk 층간
            Bs, _ = li_side(pair, g, L, spc)
            b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
        b_ref = B.top_layer_min_id(Bs, top=False)
        fixA = _masks_A(A, akind)
        nA = len(A)
        base_meta = {"pair": pair, "note": PAIR_NOTE[pair], "partner": {k: v for k, v in am.items() if k != "layer_id"}, "eps_pct": g["eps_pct"], "area_pct": g["area_pct"],
                     "label_area": g["label_area"], "strained": g["strained"], "area_A2": float(abs(np.linalg.det(np.asarray(g["cell2"])))), "n_A": nA, "n_B": len(Bs)}
        if pair in ("B1s", "B1l"):
            tb = B.three_box(A, Bs, (0.0, 0.0), max(B1_D_SCAN), am["a_ref"], b_ref)
            meta = base_meta | {"box": tb["meta"], "d_rule": "상자 = d 3.6 Å (훑기 최대) 로 — 강체 점 모두 같은 c · 진공 ≥ 15"}
            made.append(write_model(run, f"{pair}__A", "relax", [tb["A"]], meta | {"role": "A", "fixed": fixA, "lateral": []}, "P1"))
            made.append(write_model(run, f"{pair}__B", "relax", [tb["B"]], meta | {"role": "B", "fixed": [], "lateral": b_back}, "P1"))
            continue
        regs = [(n, f, s) for n, f, s in B.registry_grid(g["lam"], REG_N)]
        if pair == "B8b":
            per = li_period(L["a_Li"], "110")
            t_cart = g["F"] @ (per["B2"] @ per["t"])
            regs.append(("bccx", None, t_cart))
        d0 = PAIR_D0[pair]
        for name, fr, s in regs:
            tb = B.three_box(A, Bs, s, d0, am["a_ref"], b_ref)
            if name == "r00":
                meta0 = base_meta | {"box": tb["meta"]}
                made.append(write_model(run, f"{pair}__A", "relax", [tb["A"]], meta0 | {"role": "A", "fixed": fixA, "lateral": []}, "P1"))
                made.append(write_model(run, f"{pair}__B", "relax", [tb["B"]], meta0 | {"role": "B", "fixed": [], "lateral": b_back}, "P1"))
            meta = base_meta | {"box": tb["meta"], "registry": name, "registry_frac": fr, "s_xy_A": [float(v) for v in s],
                                "role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back],
                                "b_interface_idx": [nA + i for i in np.where(Bs.get_positions()[:, 2] < Bs.get_positions()[:, 2].min() + 0.1)[0].tolist()]}
            made.append(write_model(run, f"{pair}__{name}", "relax", [tb["bound"]], meta, "P2", deps=[f"{pair}__A", f"{pair}__B"]))
    for facet, Ns in GAMMA_N.items():
        per = li_period(L["a_Li"], facet)
        for N in Ns:
            at, lay = layer_slab(per, N, np.eye(2, dtype=int))
            x = at.get_positions(); x[:, 2] += VAC_A / 2 + MARGIN_A / 2 - x[:, 2].min(); at.set_positions(x)
            C = at.cell.array.copy(); C[2, 2] = float(x[:, 2].max() - x[:, 2].min()) + VAC_A + MARGIN_A; at.set_cell(C)
            mid = [int(i) for i in np.where(lay == (N - 1) // 2)[0]]
            made.append(write_model(run, f"gam{facet}__N{N:02d}", "relax", [at], {"pair": f"gam{facet}", "facet": facet, "N": N, "strain": "없음",
                                                                                  "area_A2": float(abs(np.linalg.det(at.cell.array[:2, :2]))),
                                                                                  "role": "gamma", "fixed": mid, "lateral": []}, "P1"))
    _jdump({"built": time.strftime("%Y-%m-%d %H:%M:%S"), "n_jobs": len(made), "tools_sha256": tools_sha(), "plan_sha256": _sha(os.path.join(run, "plan.json")),
            "poisson_raw_sha256": _sha(_jpath(run, "P0__poisson", "raw_result.json"))}, os.path.join(run, "build_base.json"))
    return made


# ─────────────────────────────── 게이트 · W (판독과 파생 잡이 같은 함수를 쓴다) ───────────────────────────────
def _read_struct(run, jid, name):
    from ase.io import read
    a = read(_jpath(run, jid, name)); a.set_pbc((True, True, False))
    return a


def ps4_check(init, final):
    """PS₄ 온전 (interface_check 와 같은 정의: P 마다 R_PS 안 S 넷 · 짝 불변 · 면내 최소영상) — P · S 가 없으면 None (해당 없음)."""
    from ase.neighborlist import neighbor_list
    sy = np.array(init.get_chemical_symbols())
    if not ((sy == "P").any() and (sy == "S").any()):
        return None

    def partners(at):
        i, j = neighbor_list("ij", at, {("P", "S"): S.R_PS})
        return {int(p): sorted(int(v) for v, w in zip(j, i) if w == p and sy[v] == "S") for p in np.where(sy == "P")[0]}
    p0, p1 = partners(init), partners(final)
    flags = []
    broken = [p for p, v in p1.items() if len(v) != 4]
    if broken:
        flags.append(f"PS₄ 깨짐 P {broken[:5]}")
    changed = [p for p in p0 if p0[p] != p1[p] and p not in broken]
    if changed:
        flags.append(f"PS₄ 짝 바뀜 P {changed[:5]}")
    return flags


def g10_check(init, final):
    """G10 가장자리 무결성 — 모든 C–H ≤ 1.25 · H 와 Li ≥ 1.8 · 처음 C–C 결합 (≤ 1.6) 이 끝에도 ≤ 1.6 · H 가 없으면 None."""
    from ase.neighborlist import neighbor_list
    sy = np.array(final.get_chemical_symbols())
    if not (sy == "H").any():
        return None
    flags = []
    iH = np.where(sy == "H")[0]; iC = np.where(sy == "C")[0]
    D = final.get_all_distances(mic=True)
    ch = D[np.ix_(iH, iC)].min(axis=1)
    if (ch > G10_CH_MAX).any():
        flags.append(f"C–H > {G10_CH_MAX} Å ({int((ch > G10_CH_MAX).sum())} 개)")
    iL = np.where(sy == "Li")[0]
    if len(iL) and D[np.ix_(iH, iL)].min() < G10_HLI_MIN:
        flags.append(f"H–Li < {G10_HLI_MIN} Å")
    i, j = neighbor_list("ij", init, {("C", "C"): G10_CC_MAX})
    bad = [(a, b) for a, b in zip(i, j) if a < b and D[a, b] > G10_CC_MAX]
    if bad:
        flags.append(f"C–C 결합 끊김 {len(bad)}")
    return flags


def g0(run, jid):
    """G0 — UMA: fmax ≤ 0.02 를 3000 스텝 안 · 고정 원자 · 면내 고정 원자 이동 ≤ 1e-4 Å · LPSCl PS₄ (붙은 E1 은 interface_check 깃발 0) · 가장자리 G10.
    반환 (ok, 이유 목록) — INCOMPLETE 는 세고 뺀다 (교체 없음)."""
    if not job_done(run, jid):
        return False, ["끝나지 않음" if not job_failed(run, jid) else "실패 (failed.json)"]
    raw = load_raw(run, jid); spec = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    why = []
    f, n = raw.get("fmax_free_final_eV_A"), raw.get("steps_taken")
    if not (raw.get("converged_fmax") and f is not None and f <= FMAX + 1e-12 and n is not None and n <= MAX_STEPS):
        why.append("미수렴 (fmax · 스텝)")
    if raw.get("fixed_disp_max_A") is None or raw["fixed_disp_max_A"] > FIX_TOL_A:
        why.append("고정 원자 이동")
    if raw.get("lateral_inplane_disp_max_A") is None or raw["lateral_inplane_disp_max_A"] > FIX_TOL_A:
        why.append("면내 고정 원자 이동")
    init, fin = _read_struct(run, jid, "start.extxyz"), _read_struct(run, jid, "relaxed.extxyz")
    m = spec["meta"]
    if m.get("pair") == "E1" and m.get("role") in ("bound",):
        nA = m["n_A"]
        chk = S.interface_check(init, fin, ads_elements=("C", "H"), substrate_elements=S.SE_ELEMENTS, fixed_idx=m["fixed"], lateral_fixed_idx=())
        if chk["flags"]:
            why.append("interface_check: " + " | ".join(chk["flags"])[:200])
    else:
        pf = ps4_check(init, fin)
        if pf:
            why += pf
    gf = g10_check(init, fin)
    if gf:
        why += ["G10 가장자리 반응: " + x for x in gf]
    return (not why), why


def _E(run, jid):
    return float(load_raw(run, jid)["E_final_eV"])


def _atm(run, jid):
    v = load_raw(run, jid).get("E_ATM_eV")
    return None if v is None else float(v)


def w_triplet(run, idA, idB, idb, area):
    """W_sep = [E_A + E_B − E_bound]/A (개정 1) · ATM 열 따로 · G0 셋 다 통과해야 값 (아니면 INCOMPLETE · 이유)."""
    oks = {j: g0(run, j) for j in (idA, idB, idb)}
    bad = {j: w for j, (ok, w) in oks.items() if not ok}
    if bad:
        return {"W_J_m2": None, "status": "INCOMPLETE", "why": bad}
    eA, eB, eb = _E(run, idA), _E(run, idB), _E(run, idb)
    aA, aB, ab = _atm(run, idA), _atm(run, idB), _atm(run, idb)
    return {"W_J_m2": (eA + eB - eb) / area * EV_A2_J, "dW_ATM_J_m2": None if None in (aA, aB, ab) else (aA + aB - ab) / area * EV_A2_J,
            "status": "OK", "E_raw_eV": {"A": eA, "B": eB, "bound": eb}}


def slip_of(run, jid):
    spec = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    idx = spec["meta"].get("b_interface_idx") or []
    if not idx or not job_done(run, jid):
        return None
    a, b = _read_struct(run, jid, "start.extxyz"), _read_struct(run, jid, "relaxed.extxyz")
    v = (b.get_positions()[idx, :2] - a.get_positions()[idx, :2]).mean(axis=0)
    return float(np.hypot(*v))


def pair_points(run, pair):
    plan = _plan(run)
    area = float(abs(np.linalg.det(np.array(plan["pairs"][pair]["cell2_A"]))))
    names = [f"r{i}{j}" for i in range(REG_N) for j in range(REG_N)] + (["bccx"] if pair == "B8b" else [])
    out = {}
    for nm in names:
        r = w_triplet(run, f"{pair}__A", f"{pair}__B", f"{pair}__{nm}", area)
        s = slip_of(run, f"{pair}__{nm}")
        r["slip_A"] = s
        r["label_slip"] = "미끄러짐" if (s is not None and s > SLIP_A) else None
        out[nm] = r
    return out, area


def select_positions(pts, coherent=False):
    """§10 · G5 — 9 점 격자 통계 (평균 · 표준편차 · [min, max]) · 최대 W (정합 쌍은 bcc 이어짐 포함) · 평균형 (|W − 평균| 최소 · 같으면 앞 번호 ·
    최대와 같으면 다음) · G5 (max − min)/|평균| > 0.15 면 최소 위치도."""
    grid = [(k, v["W_J_m2"]) for k, v in pts.items() if k != "bccx" and v["W_J_m2"] is not None]
    if not grid:
        return {"n_valid": 0}
    w = np.array([x for _, x in grid]); mean = float(w.mean())
    allv = [(k, v["W_J_m2"]) for k, v in pts.items() if v["W_J_m2"] is not None and (coherent or k != "bccx")]
    kmax = max(allv, key=lambda q: (q[1], -[k for k, _ in allv].index(q[0])))[0]
    order = sorted(grid, key=lambda q: (abs(q[1] - mean), [k for k, _ in grid].index(q[0])))
    kmean = order[0][0] if order[0][0] != kmax or len(order) == 1 else order[1][0]
    spread = float((w.max() - w.min()) / abs(mean)) if mean != 0 else float("inf")
    kmin = min(grid, key=lambda q: q[1])[0]
    return {"n_valid": len(grid), "n_grid": sum(1 for k in pts if k != "bccx"), "mean": mean, "std": float(w.std(ddof=0)), "min": float(w.min()), "max": float(w.max()),
            "G5_spread": spread, "G5_add_min": spread > G5_SPREAD, "pick_max": kmax, "pick_mean_type": kmean, "pick_min": kmin if spread > G5_SPREAD else None}


def rigid_fit(ds, es):
    """B1 강체 훑기 — 가장 낮은 셋에 포물선 → d* · E_min (셋이 이웃이고 꼭짓점이 셋 안이면) · 아니면 가장 낮은 격자점 + 라벨."""
    ds, es = np.asarray(ds, float), np.asarray(es, float)
    o = np.argsort(es)[:3]
    lab = None
    if sorted(o.tolist()) == list(range(min(o), min(o) + 3)):
        p = np.polyfit(ds[o], es[o], 2)
        if p[0] > 0:
            dm = -p[1] / (2 * p[0])
            if ds[o].min() <= dm <= ds[o].max():
                return float(dm), float(np.polyval(p, dm)), None
        lab = "포물선 꼭짓점이 세 점 밖"
    else:
        lab = "가장 낮은 셋이 이웃하지 않음"
    k = int(np.argmin(es))
    if k in (0, len(ds) - 1):
        lab = (lab + " · " if lab else "") + "끝점 극소 (U 훑기 범위 끝)"
    return float(ds[k]), float(es[k]), lab


def rigid_place(Arel, Brel, s_xy, d, a_ref, b_ref, c):
    """B1 강체 배치 — 이완한 고립 SE · Li 를 좌표 그대로 · B 면내 (A[a_ref] − B[b_ref]) + s · B 바닥 = SE 꼭대기 + d · 같은 c (고립 상자) · 진공 ≥ 15."""
    from ase import Atoms
    xa, xb = Arel.get_positions().copy(), Brel.get_positions().copy()
    C2 = Arel.cell.array[:2, :2]
    xb[:, :2] += (xa[a_ref, :2] - xb[b_ref, :2]) + np.asarray(s_xy, float)
    xb[:, 2] += (xa[:, 2].max() + d) - xb[:, 2].min()
    fr = np.linalg.solve(C2.T, xb[:, :2].T).T; fr -= np.floor(fr + 1e-12); xb[:, :2] = fr @ C2
    C = np.zeros((3, 3)); C[:2, :2] = C2; C[2, 2] = c
    at = Atoms(Arel.get_chemical_symbols() + Brel.get_chemical_symbols(), positions=np.vstack([xa, xb]), cell=C, pbc=(True, True, False))
    z = at.get_positions()[:, 2]
    if c - (z.max() - z.min()) < VAC_A - 1e-6 or z.min() < 0 or z.max() >= c:
        raise SlabError(f"B1 강체 d {d}: 진공 {c - (z.max() - z.min()):.3f} < {VAC_A} Å 또는 상자 밖 — 거부")
    return at


# ─────────────────────────────── 파생 잡 (P3 · P4 · P5) ───────────────────────────────
def _ok_all(run, ids):
    return all(job_done(run, j) for j in ids)


def derive(run):
    """준비된 파생 잡을 만든다 (결정적 · 이미 있으면 sha 대조만) — 값은 찍지 않는다. 반환 새로 만든 잡 수."""
    plan = _plan(run); L = plan["lattice"]; n_new = 0
    have = {j["id"] for j in all_jobs(run)}

    def add(jid, kind, structs, meta, phase, deps):
        nonlocal n_new
        if jid not in have:
            write_model(run, jid, kind, structs, meta, phase, deps); have.add(jid); n_new += 1
    regs9 = [f"r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
    for b1 in ("B1s", "B1l"):
        A_id, B_id = f"{b1}__A", f"{b1}__B"
        if all(f"{b1}__{k}_{r}" in have for k in ("rigid", "lirelax") for r in regs9):
            continue
        if not (_ok_all(run, (A_id, B_id)) and g0(run, A_id)[0] and g0(run, B_id)[0]):
            continue
        sa = json.load(open(_jpath(run, A_id, "job.json"), encoding="utf-8"))["meta"]
        Ar, Br = _read_struct(run, A_id, "relaxed.extxyz"), _read_struct(run, B_id, "relaxed.extxyz")
        c = sa["box"]["c_A"]; a_ref = sa["partner"]["a_ref"]; b_ref = sa["box"]["b_ref_in_B"]
        lam = np.array(plan["pairs"][b1]["Lambda_A"])
        for nm, fr, s in B.registry_grid(lam, REG_N):
            rid = f"{b1}__rigid_{nm}"
            structs = [rigid_place(Ar, Br, s, d, a_ref, b_ref, c) for d in B1_D_SCAN] if rid not in have else None
            if rid not in have:
                add(rid, "sp", structs, {"pair": b1, "role": "rigid", "registry": nm, "s_xy_A": [float(v) for v in s], "d_A": list(B1_D_SCAN),
                                         "n_A": len(Ar), "n_B": len(Br), "area_A2": sa["area_A2"], "c_A": c}, "P3", [A_id, B_id])
            if job_done(run, rid) and f"{b1}__lirelax_{nm}" not in have:
                rr = load_raw(run, rid)
                dstar, _, lab = rigid_fit(B1_D_SCAN, [q["E_eV"] for q in rr["rows"]])
                lat = [len(Ar) + i for i in json.load(open(_jpath(run, B_id, "job.json"), encoding="utf-8"))["meta"]["lateral"]]
                st = rigid_place(Ar, Br, s, dstar, a_ref, b_ref, c)
                zB = st.get_positions()[len(Ar):, 2]
                add(f"{b1}__lirelax_{nm}", "relax", [st], {"pair": b1, "role": "lirelax", "registry": nm, "s_xy_A": [float(v) for v in s], "d_start_A": dstar,
                                                          "d_label": lab, "n_A": len(Ar), "n_B": len(Br), "area_A2": sa["area_A2"],
                                                          "fixed": list(range(len(Ar))), "lateral": lat,
                                                          "b_interface_idx": [len(Ar) + int(i) for i in np.where(zB < zB.min() + 0.1)[0]]}, "P4", [rid])
    # P5 — 평균형 위치가 필요한 대조 (쌍의 9 점 + 고립 둘이 다 끝나야)
    sp = spacings(run, plan)
    for pair in THICK_PAIRS + ("E1",):                       # B6 는 THICK_PAIRS 안 (G12 도 여기서)
        want = [f"thick__{pair}__{r}" for r in ("A", "B", "bound")] + ([f"g11__E1__{r}" for r in ("A", "B", "bound")] if pair == "E1" else []) \
            + (["g12__B6__A2", "g12__B6__B2"] if pair == "B6" else [])
        if all(w in have for w in want):
            continue
        ids = [f"{pair}__A", f"{pair}__B"] + [f"{pair}__r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
        if not all(job_done(run, j) or job_failed(run, j) for j in ids):
            continue
        pts, area = pair_points(run, pair)
        sel = select_positions(pts)
        if not sel.get("n_valid"):
            continue
        reg = sel["pick_mean_type"]
        g = pair_geometry(pair, L)
        s = dict((n, s_) for n, _f, s_ in B.registry_grid(g["lam"], REG_N))[reg]
        if pair in THICK_PAIRS or pair == "E1":
            _add_thick(run, add, pair, g, L, sp, reg, s)
        if pair == "E1":
            _add_e1_g11(run, add, g, L, reg, s)
        if pair == "B6":
            _add_b6_g12(run, add, reg)
    for b1 in ("B1s", "B1l"):
        if all(f"{tg}__{b1}__{r}" in have for tg in ("thick", "g11") for r in ("A", "B", "rigid")):
            continue
        rig = [f"{b1}__rigid_r{i}{j}" for i in range(REG_N) for j in range(REG_N)]
        if not all(job_done(run, j) or job_failed(run, j) for j in rig) or not job_done(run, f"{b1}__A"):
            continue
        pts = b1_rigid_points(run, b1)
        sel = select_positions({k: {"W_J_m2": v.get("W_rigid_J_m2")} for k, v in pts.items()})
        if not sel.get("n_valid"):
            continue
        reg = sel["pick_mean_type"]
        s = np.array(pts[reg]["s_xy_A"])
        _add_b1_controls(run, add, b1, L, sp, reg, s)
    _add_gamma_strained(run, add, L, sp, have)
    return n_new


def _add_thick(run, add, pair, g, L, sp, reg, s):
    if pair == "B7rev":
        return
    if pair == "E1":
        A, am, akind = partner_slab(pair, g, L, se_layers=4)
        Bs, lid = edge_side_e1(g, L, depth=2 + PARTNER_THICK_ADD)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=lid)
    else:
        A, am, akind = partner_slab(pair, g, L, n_units=THICK_UNITS[pair] + PARTNER_THICK_ADD)
        Bs, _ = li_side(pair, g, L, sp[f"Li{g['facet']}__{pair}"]["d_A"], n_layers=LI_LAYERS[g["facet"]] + LI_THICK_ADD)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
    b_ref = B.top_layer_min_id(Bs, top=False)
    tb = B.three_box(A, Bs, s, PAIR_D0[pair], am["a_ref"], b_ref)
    fixA = _masks_A(A, akind); nA = len(A)
    m0 = {"pair": f"thick_{pair}", "base_pair": pair, "registry": reg, "role": "thick", "area_A2": float(abs(np.linalg.det(tb["bound"].cell.array[:2, :2]))),
          "box": tb["meta"], "n_A": nA, "n_B": len(Bs), "partner": {k: v for k, v in am.items() if k != "layer_id"}}
    deps = [f"{pair}__{reg}"]
    add(f"thick__{pair}__A", "relax", [tb["A"]], m0 | {"role": "A", "fixed": fixA, "lateral": []}, "P5", deps)
    add(f"thick__{pair}__B", "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", deps)
    add(f"thick__{pair}__bound", "relax", [tb["bound"]], m0 | {"role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back]}, "P5", deps)


def _add_e1_g11(run, add, g, L, reg, s):
    A, am, akind = partner_slab("E1", g, L, se_layers=4)
    Bs, lid = edge_side_e1(g, L, depth=2)
    b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True, layer_id=lid)
    tb = B.three_box(A, Bs, s, PAIR_D0["E1"], am["a_ref"], B.top_layer_min_id(Bs, top=False))
    fixA = _masks_A(A, akind); nA = len(A)
    m0 = {"pair": "g11_E1", "base_pair": "E1", "registry": reg, "area_A2": float(abs(np.linalg.det(tb["bound"].cell.array[:2, :2]))), "box": tb["meta"], "n_A": nA, "n_B": len(Bs)}
    add("g11__E1__A", "relax", [tb["A"]], m0 | {"role": "A", "fixed": fixA, "lateral": []}, "P5", [f"E1__{reg}"])
    add("g11__E1__B", "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", [f"E1__{reg}"])
    add("g11__E1__bound", "relax", [tb["bound"]], m0 | {"role": "bound", "fixed": fixA, "lateral": [nA + i for i in b_back]}, "P5", [f"E1__{reg}"])


def _add_b6_g12(run, add, reg):
    """G12 B6 면 (ii) — A′ = 흑연 · B′ = 흡착층 + Li 판 · 붙은 상태 = 면 (i) 의 평균형 위치 그 배치 (같은 원자 · 같은 좌표 · 같은 상자)."""
    from ase import Atoms
    jb = json.load(open(_jpath(run, f"B6__{reg}", "job.json"), encoding="utf-8"))
    b = _read_struct(run, f"B6__{reg}", "start.extxyz"); nA = jb["meta"]["n_A"]
    sy = b.get_chemical_symbols(); x = b.get_positions()
    ad = [i for i in range(nA) if sy[i] == "Li"]; gr = [i for i in range(nA) if sy[i] != "Li"]
    Bi = ad + list(range(nA, len(b)))
    mk = lambda idx: Atoms([sy[i] for i in idx], positions=x[idx], cell=b.cell.array, pbc=(True, True, False))
    fixA = [gr.index(i) for i in jb["meta"]["fixed"] if i in gr]
    if len(fixA) != len(jb["meta"]["fixed"]):
        raise SlabError("G12: A 고정 집합에 흡착 Li 가 들어 있다 — 면 (ii) 를 같은 제약으로 못 나눈다")
    lat = [Bi.index(i) for i in jb["meta"]["lateral"]]
    m0 = {"pair": "g12_B6", "base_pair": "B6", "registry": reg, "area_A2": jb["meta"]["area_A2"], "plane": "(ii) 흑연 | 흡착층 + Li"}
    add("g12__B6__A2", "relax", [mk(gr)], m0 | {"role": "A2", "fixed": fixA, "lateral": []}, "P5", [f"B6__{reg}"])
    add("g12__B6__B2", "relax", [mk(Bi)], m0 | {"role": "B2", "fixed": [], "lateral": lat}, "P5", [f"B6__{reg}"])


def _add_b1_controls(run, add, b1, L, sp, reg, s):
    """B1 대조 둘 (평균형 위치): thick = SE 4 층 + Li(100) 11 층 · g11 = SE 4 층 + Li(100) 7 층 — 고립 둘을 먼저 이완 → 강체 12 점."""
    g = pair_geometry(b1, L)
    for tag, nli in (("thick", LI_LAYERS["100"] + LI_THICK_ADD), ("g11", LI_LAYERS["100"])):
        A, am, akind = partner_slab(b1, g, L, se_layers=4)
        Bs, _ = li_side(b1, g, L, sp[f"Li100__{b1}"]["d_A"], n_layers=nli)
        b_back = back_layers(Bs, range(len(Bs)), 2, from_top=True)
        b_ref = B.top_layer_min_id(Bs, top=False)
        tb = B.three_box(A, Bs, (0.0, 0.0), max(B1_D_SCAN), am["a_ref"], b_ref)
        m0 = {"pair": f"{tag}_{b1}", "base_pair": b1, "registry": reg, "area_A2": float(abs(np.linalg.det(tb["A"].cell.array[:2, :2]))), "box": tb["meta"],
              "partner": {k: v for k, v in am.items() if k != "layer_id"}, "n_A": len(A), "n_B": len(Bs)}
        idA, idB = f"{tag}__{b1}__A", f"{tag}__{b1}__B"
        add(idA, "relax", [tb["A"]], m0 | {"role": "A", "fixed": _masks_A(A, akind), "lateral": []}, "P5", [f"{b1}__rigid_{reg}"])
        add(idB, "relax", [tb["B"]], m0 | {"role": "B", "fixed": [], "lateral": b_back}, "P5", [f"{b1}__rigid_{reg}"])
        if job_done(run, idA) and job_done(run, idB) and g0(run, idA)[0] and g0(run, idB)[0]:
            Ar, Br = _read_struct(run, idA, "relaxed.extxyz"), _read_struct(run, idB, "relaxed.extxyz")
            structs = [rigid_place(Ar, Br, s, d, am["a_ref"], b_ref, tb["meta"]["c_A"]) for d in B1_D_SCAN]
            add(f"{tag}__{b1}__rigid", "sp", structs, m0 | {"role": "rigid", "s_xy_A": [float(v) for v in s], "d_A": list(B1_D_SCAN)}, "P5", [idA, idB])


def gamma_ladder(run, facet):
    """G9 ① — 무변형 원시 슬랩 사다리 → E_bulk = 가장 큰 N 넷의 E(N) 직선 기울기 · γ(N) · |γ(N) − γ(N+2)| ≤ 0.01 인 가장 작은 N."""
    rows = []
    for N in GAMMA_N[facet]:
        jid = f"gam{facet}__N{N:02d}"
        ok, why = g0(run, jid)
        rows.append((N, _E(run, jid) if ok else None, why))
    val = [(N, e) for N, e, _ in rows if e is not None]
    if len(val) < G9_FIT_N:
        return {"status": "INCOMPLETE", "rows": [(N, w) for N, _, w in rows]}
    spec = json.load(open(_jpath(run, f"gam{facet}__N{GAMMA_N[facet][0]:02d}", "job.json"), encoding="utf-8"))
    A = spec["meta"]["area_A2"]
    big = sorted(val)[-G9_FIT_N:]
    slope, icpt = np.polyfit([n for n, _ in big], [e for _, e in big], 1)
    gam = {N: (e - N * slope) / (2 * A) * EV_A2_J for N, e in val}
    Nc = None
    for N in sorted(gam):
        if N + 2 in gam and abs(gam[N] - gam[N + 2]) <= G9_GAMMA_TOL:
            Nc = N
            break
    return {"status": "OK", "E_bulk_eV": float(slope), "gamma_J_m2": {str(k): v for k, v in gam.items()}, "N_conv": Nc,
            "label": None if Nc else "γ 두께 미수렴 (사다리 안에서 |Δγ| ≤ 0.01 없음 · 가장 큰 N 을 쓴다)", "area_A2": A}


def _add_gamma_strained(run, add, L, sp, have=()):
    for facet in GAMMA_N:
        if not all(job_done(run, f"gam{facet}__N{N:02d}") or job_failed(run, f"gam{facet}__N{N:02d}") for N in GAMMA_N[facet]):
            continue
        gl = gamma_ladder(run, facet)
        if gl["status"] != "OK":
            continue
        N = gl["N_conv"] or max(GAMMA_N[facet])
        for pair in PAIRS_U:
            if pair in ("E1", "B7rev", "B1l") or f"gamstr__{pair}" in have:
                continue
            g = pair_geometry(pair, L)
            if g.get("facet") != facet:
                continue
            per = li_period(L["a_Li"], facet)
            at, lay = layer_slab(per, N, np.eye(2, dtype=int), spacing=sp[f"Li{facet}__{pair}"]["d_A"], F=g["F"])
            x = at.get_positions(); x[:, 2] += VAC_A / 2 + MARGIN_A / 2 - x[:, 2].min(); at.set_positions(x)
            C = at.cell.array.copy(); C[2, 2] = float(x[:, 2].max() - x[:, 2].min()) + VAC_A + MARGIN_A; at.set_cell(C)
            mid = [int(i) for i in np.where(lay == (N - 1) // 2)[0]]
            add(f"gamstr__{pair}", "relax", [at], {"pair": f"gamstr_{pair}", "base_pair": pair, "facet": facet, "N": N, "N_rule": "사다리 N_conv (없으면 가장 큰 N)",
                                                   "area_A2": float(abs(np.linalg.det(at.cell.array[:2, :2]))), "role": "gamma_strained", "fixed": mid, "lateral": [],
                                                   "poisson_key": f"Li{facet}__{pair}"}, "P5", [f"gam{facet}__N{N:02d}"])


def b1_rigid_points(run, b1):
    plan = _plan(run)
    A_id, B_id = f"{b1}__A", f"{b1}__B"
    out = {}
    okA, okB = g0(run, A_id)[0], g0(run, B_id)[0]
    area = float(abs(np.linalg.det(np.array(plan["pairs"][b1]["cell2_A"]))))
    for i in range(REG_N):
        for j in range(REG_N):
            nm = f"r{i}{j}"; rid = f"{b1}__rigid_{nm}"
            rec = {"s_xy_A": None, "W_rigid_J_m2": None}
            if os.path.isfile(_jpath(run, rid, "job.json")):
                rec["s_xy_A"] = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]["s_xy_A"]
            if okA and okB and job_done(run, rid):
                rr = load_raw(run, rid)
                es = [q["E_eV"] for q in rr["rows"]]
                dm, em, lab = rigid_fit(B1_D_SCAN, es)
                k = int(np.argmin(es)); F = np.array(rr["rows"][k]["forces_eV_A"]); nA = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]["n_A"]
                fn = np.linalg.norm(F, axis=1)
                rec.update({"d_star_A": dm, "d_label": lab, "W_rigid_J_m2": (_E(run, A_id) + _E(run, B_id) - em) / area * EV_A2_J,
                            "force_at_min_grid": {"SE_max": float(fn[:nA].max()), "SE_rms": float(np.sqrt((fn[:nA] ** 2).mean())),
                                                  "Li_max": float(fn[nA:].max()), "Li_rms": float(np.sqrt((fn[nA:] ** 2).mean())), "d_A": B1_D_SCAN[k]}})
            lid = f"{b1}__lirelax_{nm}"
            if job_done(run, lid) and okA and okB:
                ok, why = g0(run, lid)
                st, fi = _read_struct(run, lid, "start.extxyz"), _read_struct(run, lid, "relaxed.extxyz")
                nA = json.load(open(_jpath(run, lid, "job.json"), encoding="utf-8"))["meta"]["n_A"]
                dmax = float(np.linalg.norm(fi.get_positions()[nA:] - st.get_positions()[nA:], axis=1).max())
                xs = fi.get_positions()[:nA]; sy = np.array(fi.get_chemical_symbols()[:nA])
                an = np.isin(sy, ["S", "Cl"]); ztop = xs[an, 2].max()
                plane = float(xs[an & (xs[:, 2] > ztop - G7_ANION_WIN_A), 2].mean())
                g7 = dmax < G7_DISP_A and float(fi.get_positions()[nA:, 2].min()) > plane
                rec["lirelax"] = {"G0": ok, "G0_why": why, "G7": g7, "G7_disp_max_A": dmax, "G7_rule": f"Li 최대 변위 < {G7_DISP_A} · Li z 최소 > 음이온 면 (맨 위 S·Cl {G7_ANION_WIN_A} Å 창 평균)",
                                  "W_relax_J_m2": ((_E(run, A_id) + _E(run, B_id) - _E(run, lid)) / area * EV_A2_J) if (ok and g7) else None,
                                  "label": None if g7 else "자발 반응 — Li 이완값 버림 · 강체값만"}
            out[nm] = rec
    return out


# ─────────────────────────────── 큐 · 잡 실행 · 진행 · 대조 ───────────────────────────────
def next_jobs(run):
    """준비된 잡 id (상 순서 → id) — P0 이 끝났으면 기본 모형을 한 번 만들고 · 파생 잡을 만든다 · 값은 안 찍는다."""
    _plan(run)
    if all(job_done(run, j) for j in ("P0__poisson", "P0__eos_Li15Ag")) and not os.path.isfile(os.path.join(run, "build_base.json")):
        build_base(run)
    if os.path.isfile(os.path.join(run, "build_base.json")):
        derive(run)
    jobs = all_jobs(run)
    done = {j["id"] for j in jobs if job_done(run, j["id"])}
    ready = [j for j in jobs if j["id"] not in done and not job_failed(run, j["id"]) and all(d in done for d in j.get("deps", []))]
    ready.sort(key=lambda j: (PHASES.index(j["phase"]), j["id"]))
    return [j["id"] for j in ready]


def _poisson_structs(plan, key):
    L = plan["lattice"]; s = plan["poisson"][key]
    per = fcc111_period(L["a_Ag"], "Ag") if s["el"] == "Ag" else li_period(L["a_Li"], s["facet"])
    return [_poisson_cell(per, np.array(s["F"]), lam, s["el"]) for lam in s["lams"]]


def run_job(run, jid, calc_kind="uma", device="cuda", d3="auto", vram_cap_mib=None, gpu_kill_total_mib=None, gpu_start_max_mib=None, gpu_wait_s=3600,
            progress_s=60.0):
    """잡 하나 — UMA (uma-s-1p1 · omat · default) + D3(BJ 2체) · 셀 고정 · 원자료는 jobs/<id>/raw_result.json · 화면은 진행만.
    GPU 안전장치 (relax_uma_d3 그대로): 시작 문턱 (못 열면 계산 0 · 종료 4) · 합계 감시 (넘으면 이 프로세스만 종료 3) · torch 상한."""
    import relax_uma_d3 as R
    from ase.io import read
    plan = _plan(run)
    sp = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    out = _jpath(run, jid)
    if job_done(run, jid):
        print(f"{jid} · 이미 끝 (건너뜀)"); return 0
    for k, v in sp["sha256"].items():
        if _sha(os.path.join(out, k)) != v:
            raise SlabError(f"{jid}: {k} sha256 가 job.json 과 다르다 — 손댄 모형은 돌리지 않는다")
    if calc_kind == "uma" and d3 == "none":
        raise SlabError("UMA 본 실행에 --d3 none 은 허용되지 않는다 (사전등록 §7 UMA + D3(BJ))")
    if gpu_start_max_mib is not None:
        g = R.gpu_start_gate(gpu_start_max_mib, gpu_wait_s)
        if not g["ok"]:
            print(f"⛔ 시작 문턱: {g['reason']} — 계산하지 않는다 (종료 4)", flush=True)
            return 4
    if gpu_kill_total_mib is not None:
        R.start_gpu_watchdog(gpu_kill_total_mib, out)
    calc, info = R.make_calc(calc_kind, device, d3 if calc_kind == "uma" else "none", vram_cap_mib)
    t0 = time.time()
    print(f"[{time.strftime('%F %T')}] ▶ {jid} · {sp['kind']} · 원자 {sp['n_atoms']} · {calc_kind}", flush=True)
    base = {"job": jid, "kind": sp["kind"], "phase": sp["phase"], "calculator": info, "plan_sha256": _sha(os.path.join(run, "plan.json")),
            "tools_sha256": tools_sha(), "⛔": "원자료 — 화면 · 로그 · 노트에 옮기지 않는다 (판독은 --readout)"}
    if sp["kind"] == "relax":
        at = read(os.path.join(out, "start.extxyz")); at.set_pbc((True, True, False))
        raw, rc = R.relax_masked(at, sp["meta"]["fixed"], sp["meta"]["lateral"], calc, out, jid, FMAX, MAX_STEPS, progress_s=progress_s)
        fin = read(os.path.join(out, "relaxed.extxyz"))
        raw.update(base); raw["E_ATM_eV"] = R.atm_term(fin); raw["peak_mem"] = R._peak_mem()
    elif sp["kind"] in ("sp", "eos", "poisson"):
        if sp["kind"] == "poisson":
            scans = {}
            for key in sorted(plan["poisson"]):
                st = _poisson_structs(plan, key)
                rows = R.single_points(st, calc, out, f"{jid}:{key}")
                scans[key] = {"lams": plan["poisson"][key]["lams"], "E_per_atom_eV": [r["E_eV"] / len(s) for r, s in zip(rows, st)]}
            raw = dict(base, scans=scans)
        elif sp["kind"] == "eos":
            rows = []
            for k, f in enumerate(sp["files"]):
                a = read(os.path.join(out, f)); a.set_pbc(True)
                r_, _rc = R.relax_masked(a, [], [], calc, os.path.join(out, f"pt{k}"), f"{jid}:{k}", FMAX, MAX_STEPS, progress_s=progress_s, quiet=True)
                rows.append({"V_A3": float(a.get_volume()), "E_eV": r_["E_final_eV"], "converged": r_["converged_fmax"]})
            raw = dict(base, rows=rows, x=sp["meta"]["x"])
        else:
            st = [read(os.path.join(out, f)) for f in sp["files"]]
            rows = R.single_points(st, calc, out, jid)
            raw = dict(base, rows=rows, atm=[R.atm_term(s) for s in st])
        raw["wall_s"] = round(time.time() - t0, 1); raw["peak_mem"] = R._peak_mem(); rc = 0
    else:
        raise SlabError(f"모르는 잡 종류 {sp['kind']}")
    _jdump(raw, os.path.join(out, "raw_result.json"))
    print(f"[{time.strftime('%F %T')}] ■ {jid} · 끝 · {time.time() - t0:.0f} s", flush=True)
    return rc


def status(run):
    """진행만 — 상마다 정의 · 끝 · 실패 · 남음 / 지금 도는 잡 (진행 기록) — 값 없음."""
    jobs = all_jobs(run)
    rows = {p: [0, 0, 0] for p in PHASES}
    for j in jobs:
        r = rows[j["phase"]]; r[0] += 1
        if job_done(run, j["id"]):
            r[1] += 1
        elif job_failed(run, j["id"]):
            r[2] += 1
    cur = None
    for j in jobs:
        p = _jpath(run, j["id"], "progress.json")
        if os.path.isfile(p) and not job_done(run, j["id"]) and not job_failed(run, j["id"]):
            q = json.load(open(p, encoding="utf-8"))
            if cur is None or os.path.getmtime(p) > cur[0]:
                cur = (os.path.getmtime(p), j["id"], q.get("step"), q.get("wall_s"))
    lines = [f"{p}: 끝 {r[1]}/{r[0]} · 실패 {r[2]}" + ("" if r[0] else " (아직 안 만듦)") + f" — {PHASE_NOTE[p]}" for p, r in rows.items()]
    if cur:
        lines.append(f"지금: {cur[1]} · 스텝 {cur[2]} · {cur[3]:.0f} s (기록 {time.strftime('%H:%M:%S', time.localtime(cur[0]))})")
    for b1 in ("B1s", "B1l"):
        ids = (f"{b1}__A", f"{b1}__B")
        if all(os.path.isfile(_jpath(run, i, "job.json")) for i in ids) and all(job_done(run, i) or job_failed(run, i) for i in ids):
            bad = [i for i in ids if not g0(run, i)[0]]
            if bad:
                lines.append(f"⚠ {b1} 강체 훑기 막힘 — 고립 이완 G0 실패 {bad} (그 종단은 판독에 INCOMPLETE · 사용자 결정)")
    return lines


def verify(run):
    """대조 — ① 모든 잡 파일 sha256 = job.json ② 같은 계획 + P0 원자료로 기본 모형을 다시 만들어 바이트 대조 (결정성)."""
    import shutil
    import tempfile
    bad = []
    for j in all_jobs(run):
        for k, v in j["sha256"].items():
            if _sha(_jpath(run, j["id"], k)) != v:
                bad.append(f"{j['id']}/{k}")
    n_cmp = 0
    if os.path.isfile(os.path.join(run, "build_base.json")):
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "jobs", "P0__poisson"))
            shutil.copy(os.path.join(run, "plan.json"), os.path.join(T, "plan.json"))
            shutil.copy(_jpath(run, "P0__poisson", "raw_result.json"), os.path.join(T, "jobs", "P0__poisson", "raw_result.json"))
            for j in build_base(T):
                n_cmp += 1
                ref = json.load(open(_jpath(run, j["id"], "job.json"), encoding="utf-8"))
                if ref["sha256"] != j["sha256"] or ref["meta"].get("fixed") != j["meta"].get("fixed") or ref["meta"].get("lateral") != j["meta"].get("lateral"):
                    bad.append(f"다시 만듦 다름: {j['id']}")
    return {"n_jobs": len(all_jobs(run)), "rebuilt_compared": n_cmp, "mismatch": bad}


# ─────────────────────────────── 판독 (사용자가 부를 때만) ───────────────────────────────
def theta_eff(W, g):
    """§12 유효 Young–Dupré 각 (고체 Li 등방 근사): W ≥ 2γ → 0° · W ≤ 0 → 180° · 그 사이 arccos(W/γ − 1)."""
    if W is None or g is None or g <= 0:
        return None
    if W >= 2 * g:
        return 0.0
    if W <= 0:
        return 180.0
    return math.degrees(math.acos(W / g - 1))


def readout(run):
    """U 단계 판독 — 쌍마다 위치 W (UMA 표지) · G0 · G5 · §10 고르기 · 미끄러짐 · 두께 · G10 · G11 · G12 · B1 강체 · Li 이완판 (G7) ·
    γLi 사다리 (G9 ①) · 변형본 · 판정 둘. ⛔ UMA 값 — 훑기 · 위치 고르기로만 (개정 1 · 3) · DEM 에 넘기지 않는다 · 보고값 아님."""
    plan = _plan(run); L = plan["lattice"]
    res = {"schema": "wad_agc_li_u_readout/v1", "run": os.path.abspath(run), "plan_sha256": _sha(os.path.join(run, "plan.json")), "prereg_sha256": PREREG_SHA256,
           "label": "UMA (uma-s-1p1 omat + D3(BJ) 2체) — U 단계 훑기 · 위치 고르기 전용 · 보고값 · DEM 넘김 아님 (카드 개정 1 · 3)", "pairs": {}, "gamma": {}}
    sp = spacings(run, plan)
    for facet in GAMMA_N:
        res["gamma"][facet] = gamma_ladder(run, facet)
    gmin = [v["gamma_J_m2"][str(v["N_conv"] or max(GAMMA_N[f]))] for f, v in res["gamma"].items() if v["status"] == "OK"]
    gmin = min(gmin) if gmin else None
    for pair in PAIRS_U:
        rec = {"note": PAIR_NOTE[pair], "geometry": plan["pairs"][pair]}
        if pair in ("B1s", "B1l"):
            pts = b1_rigid_points(run, pair)
            rec["rigid"] = pts
            rec["selection_rigid"] = select_positions({k: {"W_J_m2": v.get("W_rigid_J_m2")} for k, v in pts.items()})
            for tag in ("thick", "g11"):
                rid = f"{tag}__{pair}__rigid"
                if job_done(run, rid) and g0(run, f"{tag}__{pair}__A")[0] and g0(run, f"{tag}__{pair}__B")[0]:
                    sp_ = json.load(open(_jpath(run, rid, "job.json"), encoding="utf-8"))["meta"]
                    dm, em, lab = rigid_fit(B1_D_SCAN, [q["E_eV"] for q in load_raw(run, rid)["rows"]])
                    Wc = (_E(run, f"{tag}__{pair}__A") + _E(run, f"{tag}__{pair}__B") - em) / sp_["area_A2"] * EV_A2_J
                    W0 = pts[sp_["registry"]]["W_rigid_J_m2"]
                    tol = THICK_LABEL_J if tag == "thick" else G11_TOL_J
                    rec[tag] = {"registry": sp_["registry"], "W_J_m2": Wc, "dW_J_m2": None if W0 is None else Wc - W0,
                                "label": None if (W0 is None or abs(Wc - W0) <= tol) else (f"두께 민감 (+Δ_U {Wc - W0:+.3f})" if tag == "thick" else f"SE 2 층 모형 (4 층 대비 {Wc - W0:+.3f})")}
            res["pairs"][pair] = rec
            continue
        pts, area = pair_points(run, pair)
        rec["points"] = pts
        rec["selection"] = select_positions(pts, coherent=(pair == "B8b"))
        sel = rec["selection"]
        if sel.get("n_valid"):
            reg = sel["pick_mean_type"]
            for tag, tol, ids in (("thick", THICK_LABEL_J, (f"thick__{pair}__A", f"thick__{pair}__B", f"thick__{pair}__bound")),
                                  ("g11", G11_TOL_J, ("g11__E1__A", "g11__E1__B", "g11__E1__bound"))):
                if tag == "g11" and pair != "E1":
                    continue
                if all(os.path.isfile(_jpath(run, i, "job.json")) for i in ids):
                    ar = json.load(open(_jpath(run, ids[2], "job.json"), encoding="utf-8"))["meta"]["area_A2"]
                    w = w_triplet(run, ids[0], ids[1], ids[2], ar)
                    W0 = pts[reg]["W_J_m2"]
                    if w["W_J_m2"] is not None and W0 is not None:
                        d = w["W_J_m2"] - W0
                        w["label"] = None if abs(d) <= tol else (f"두께 민감 (+Δ_U {d:+.3f})" if tag == "thick" else f"SE 2 층 모형 (4 층 대비 {d:+.3f})")
                    rec[tag] = w
            if pair == "B6" and all(os.path.isfile(_jpath(run, i, "job.json")) for i in ("g12__B6__A2", "g12__B6__B2")):
                w2 = w_triplet(run, "g12__B6__A2", "g12__B6__B2", f"B6__{reg}", area)
                if w2["W_J_m2"] is not None and pts[reg]["W_J_m2"] is not None:
                    w2["label"] = "다른 면이 더 약할 수 있다 (UMA)" if w2["W_J_m2"] < pts[reg]["W_J_m2"] - G12_TOL_J else None
                rec["g12_plane_ii"] = w2
        facet = plan["pairs"][pair].get("facet")
        if facet:
            gs = None
            key = f"gamstr__{pair}" if pair != "B7rev" else None
            if key and job_done(run, key) and g0(run, key)[0]:
                m = json.load(open(_jpath(run, key, "job.json"), encoding="utf-8"))["meta"]
                eb = sp[m["poisson_key"]]["E_bulk_per_atom_eV"]
                gs = (_E(run, key) - m["N"] * eb) / (2 * m["area_A2"]) * EV_A2_J
            gl = res["gamma"].get(facet, {})
            g_un = gl["gamma_J_m2"][str(gl["N_conv"] or max(GAMMA_N[facet]))] if gl.get("status") == "OK" else None
            gp = gs if gs is not None else g_un
            Wm = sel.get("mean") if sel.get("n_valid") else None
            Wmx = (rec["points"][sel["pick_max"]]["W_J_m2"] if sel.get("n_valid") else None)
            Wrep = Wmx if pair == "B8b" else Wm
            rec["gamma_pair"] = {"strained_same_F_J_m2": gs, "unstrained_same_facet_J_m2": g_un, "min_unstrained_J_m2": gmin,
                                 "used": "변형본" if gs is not None else "무변형 (변형본 없음)"}
            rec["judgement_U"] = {"W_rep_J_m2": Wrep, "W_rep_rule": "정합 쌍 = 최대 W · 부정합 = 9 점 평균 (§10 · U 표지)",
                                  "theta_eff_deg": theta_eff(Wrep, gp), "W_gt_gamma": None if (Wrep is None or gp is None) else Wrep > gp,
                                  "W_over_2gamma": None if (Wrep is None or gp is None) else Wrep / (2 * gp),
                                  "theta_eff_deg_gamma_min": theta_eff(Wrep, gmin)}
        res["pairs"][pair] = rec
    return res


# ─────────────────────────────── selftest ───────────────────────────────
PREREG_TEXT_CHECKS = (   # (이 코드 값, 사전등록 본문에 있어야 하는 문구) — 문턱 상수 ↔ 사전등록 값 대조 (§14)
    (FMAX == 0.02 and MAX_STEPS == 3000, "fmax 0.02 eV/Å · 최대 3000 스텝"),
    (VAC_A == 15.0 and MARGIN_A == 1.0, "진공 15 Å + 여유 1 Å"),
    (B1_D_SCAN[0] == 1.4 and B1_D_SCAN[-1] == 3.6 and len(B1_D_SCAN) == 12, "d = 1.4–3.6 Å 0.2 Å 간격 12 점"),
    (G5_SPREAD == 0.15, "(max − min)/|평균| > 0.15"),
    (G7_DISP_A == 0.8 and G7_ANION_WIN_A == 1.0, "Li 판 원자 최대 변위 < 0.8 Å"),
    (G7_ANION_WIN_A == 1.0, "1.0 Å 안 원자들의 평균 z"),
    (G9_GAMMA_TOL == 0.01 and G9_FIT_N == 4, "|γ(N) − γ(N+2)| ≤ 0.01 J/m² 인 가장 작은 N"),
    (G9_FIT_N == 4, "가장 큰 N 넷"),
    (THICK_LABEL_J == 0.02, "|W_U(두꺼운) − W_U(D 모형)| > 0.02 J/m²"),
    (G10_CH_MAX == 1.25 and G10_HLI_MIN == 1.8 and G10_CC_MAX == 1.6, "C–H ≤ 1.25 Å · H 와 금속 Li 거리 ≥ 1.8 Å"),
    (G10_CC_MAX == 1.6, "C–C ≤ 1.6 Å"),
    (G11_TOL_J == 0.05, "|W_U(4층) − W_U(2층)| > 0.05 J/m²"),
    (G12_TOL_J == 0.02, "W_U(ii) < W_U(i) − 0.02 J/m²"),
    (SLIP_A == 0.2, "0.2 Å 를 넘으면 그 점에 '미끄러짐'"),
    (FIX_TOL_A == 1e-4, "고정 원자 이동 ≤ 1e-4 Å"),
    (POISSON_PTS[0] == -0.03 and len(POISSON_PTS) == 7, "고정셀 점 7 개 (±3 %)"),
    (EOS_V_PTS[-1] == 0.06 and len(EOS_V_PTS) == 7, "부피 ±6 % 7 점"),
    (LI3P_PTS[-1] == 0.02 and len(LI3P_PTS) == 5, "a · c 각 ±2 % 5×5"),
    (K_SPACING == 0.20, "ceil(|b_i| / 0.20 Å⁻¹)"),
    (D0 == {"Li-S": 2.6, "Li-Cl": 2.6, "Li-P": 2.6, "Li-C": 2.4, "Li-adLi": 2.6, "Li-Ag": 2.7, "Li-Li": 2.43}, "Li–S 2.6 · Li–Cl 2.6 · Li–P 2.6 · Li–C 2.4 (흡착 Li 2.6) · Li–Ag 2.7 · Li–Li 2.43"),
    (LI_LAYERS == {"110": 5, "100": 7, "111": 11}, "\"Li(110)\": \"5 층"),
    (D0_E1_OPEN == 2.6 and D0_E2_SCAN == 2.3, "d₀ = 2.6 Å (E1) · 2.3 Å (E2)"),          # 덧붙임 1 ②
    (sum(B1L_A_SE.values()) == 46 and B1L_A_SE["Li"] == 20, "46 원자 Li₂₀P₄S₁₈Cl₄"),     # 덧붙임 1 ①
    (GAMMA_N["110"] == (5, 7, 9, 11, 13) and GAMMA_N["100"][-1] == 17 and GAMMA_N["111"][-1] == 25, "(110) 5–13 · (100) 7–17 · (111) 11–25 층"),
    (CH_A == 1.09, "C–H 1.09 Å 시작"),
    (REG_N == 3, "3×3 균일 격자"),
    (EPS_MAX == 3.0 and AREA_MAX == 6.0 and AREA_LABEL == 5.0, "|ε_i| ≤ 3.0 % · 면적 |ΔA/A₀| ≤ 6.0 % (5.0 % 넘으면"),
)


def _fake_s0_out(path, E_eV, V_A3):
    E_ry = E_eV / 13.605693122994
    open(path, "w").write(f"     unit-cell volume = {V_A3 / 0.148184711:.4f} (a.u.)^3\n!    total energy              = {E_ry:.10f} Ry\n"
                          "     convergence has been achieved in  10 iterations\n     Forces acting on atoms (cartesian axes, Ry/au):\n"
                          "     total   stress  (Ry/bohr**3)                   (kbar)     P=       0.10\n"
                          "     bfgs converged in   1 scf cycles and   0 bfgs steps\n\n     JOB DONE.\n")


def _poscar_text(at):
    import io
    from ase.io import write
    b = io.StringIO(); write(b, at, format="vasp", direct=True); return b.getvalue()


def _synth_done(run, jid, E, relaxed=None, **kw):
    """합성 원자료 (시험 전용) — relax 는 start 를 그대로 (또는 relaxed) 이완본으로 · sp 는 rows."""
    from ase.io import write, read
    sp = json.load(open(_jpath(run, jid, "job.json"), encoding="utf-8"))
    out = _jpath(run, jid)
    if sp["kind"] == "relax":
        a = relaxed if relaxed is not None else read(os.path.join(out, "start.extxyz"))
        a.set_pbc((True, True, False)); write(os.path.join(out, "relaxed.extxyz"), a)
        raw = {"job": jid, "kind": "relax", "converged_fmax": True, "fmax_free_final_eV_A": 0.01, "steps_taken": 50, "fixed_disp_max_A": 0.0,
               "lateral_inplane_disp_max_A": 0.0, "relaxed_sha256": _sha(os.path.join(out, "relaxed.extxyz")), "E_final_eV": float(E), "E_ATM_eV": None}
    else:
        raw = {"job": jid, "kind": sp["kind"], "rows": [{"E_eV": float(e), "forces_eV_A": np.zeros((sp["n_atoms"], 3)).tolist()} for e in E]}
    raw.update(kw)
    _jdump(raw, os.path.join(out, "raw_result.json"))


def _selftest(quick=False):
    import contextlib
    import io
    import re
    import shutil
    import tempfile
    from ase.io import read, write
    n_ok = n_bad = 0

    def ck(name, cond, info=""):
        nonlocal n_ok, n_bad
        if cond:
            n_ok += 1
        else:
            n_bad += 1
            print(f"  ✗ {name} {str(info)[:300]}")
    # ① 사전등록 결속 · 문턱 상수 ↔ 본문
    ck("사전등록 sha256 = 결속 판", check_prereg() == PREREG_SHA256)
    txt = open(os.path.join(REPO, PREREG), encoding="utf-8").read()
    for ok, phrase in PREREG_TEXT_CHECKS:
        ck(f"상수 ↔ 사전등록 문구 '{phrase[:40]}'", ok and phrase in txt, phrase)
    st = decision_states(DECISIONS_REQUIRED + (EXCEPTION_ID,))
    ck("결정 넷 (사전등록 · 개정 3 · 덧붙임 1 · 공존 예외) 이 원장에서 active", all(v == "active" for v in st.values()), st)
    with tempfile.TemporaryDirectory() as T:
        os.makedirs(os.path.join(T, "db", "properties")); os.makedirs(os.path.join(T, "db", "governance"))
        open(os.path.join(T, PREREG), "w", encoding="utf-8").write(txt.replace("0.15", "0.16", 1))
        try:
            check_prereg(T); bad = False
        except SlabError as e:
            bad = "sha256" in str(e)
        ck("⛔음성 사전등록 한 글자 바뀜 (0.15 → 0.16) → 거부", bad)
    # ② 맞춤 = 사전등록 §3 표 (잠정 격자) · 음성
    L0 = load_lattice(allow_provisional=True)
    rows = match_table(L0)
    ck("맞춤: 사전등록 §3 표 9 쌍 재현 (셀 · HNF · 주 변형 · Λ · 면적)", compare_prereg_table(rows) == {}, compare_prereg_table(rows))
    try:
        pick_match("B1", dict(L0, a_Li=3.50)); bad = False
    except SlabError as e:
        bad = "맞춤이 없다" in str(e)
    ck("⛔음성 a_Li 3.50 → B1 Li(100) 3×3 −4.2 % → 맞춤 없음 (U1 갈래)", bad)
    try:
        load_lattice(None); bad = False
    except SlabError as e:
        bad = "S0" in str(e)
    ck("⛔음성 격자 파일 없이 계획 → 거부 (U 단계 = S0 격자)", bad)
    # ③ S0 입력 · 집계 (합성 출력)
    import build_aprime_s3 as B3
    from ase import Atoms
    a3 = Atoms("LiAgC", positions=[[0, 0, 0], [1.5, 1.5, 2.0], [0, 1.5, 4.0]], cell=[[3, 0, 0], [0, 3, 0], [0, 0, 20]], pbc=(True, True, False))
    hs = [hashlib.sha256(B3.qe_input(a3, "p", (3, 3, 1), "/x", **kw).encode()).hexdigest()[:16] for kw in ({}, {"calc": "relax", "fixed": [0], "lateral": [2]})]
    ck("qe_input 회귀: 기본 호출 출력 바이트 그대로 (smearing · tstress 인자 추가 전 sha)", hs == ["bbee24c78963bbb7", "0dafc9fb69e316d7"], hs)
    with tempfile.TemporaryDirectory() as T:
        plan = s0_inputs(os.path.join(T, "s0"), "/home/kgy/work/pseudo_wadu")
        ins = sorted(os.path.join(T, "s0", p["dir"], "scf.in") for ph in plan["phases"].values() for p in ph["points"])
        keyset = set()
        for p in ins:
            t = open(p).read()
            keyset.add(tuple(sorted(re.findall(r"^ *(ecutwfc|ecutrho|occupations|smearing|degauss|conv_thr|mixing_mode|mixing_beta|electron_maxstep|nspin) *=.*$", t, re.M))))
        knobs = "\n".join(sorted(set(re.findall(r"^ *(?:ecutwfc|ecutrho|occupations|smearing|degauss|conv_thr|mixing_mode|mixing_beta|electron_maxstep|nspin) *=.*$", open(ins[0]).read(), re.M))))
        ck("S0: 점 수 = 7 × 4 (Li · Li₂S · LiCl · Li₁₅Ag) + 25 (Li₃P) · 설정 균일 (실행기 화이트리스트)", len(ins) == 53 and len(keyset) == 1, (len(ins), len(keyset)))
        t0 = open(ins[0]).read()
        ck("S0: relax (이온만) · vc-relax 없음 · mv 0.01 · tstress · D3 2체 · 52/520", "calculation = 'relax'" in t0 and "vc-relax" not in "".join(open(p).read() for p in ins)
           and "smearing = 'mv'" in t0 and "degauss = 0.01" in t0 and "tstress = .true." in t0 and "dftd3_threebody = .false." in t0 and "ecutwfc = 52.0" in t0, knobs)
        ck("S0: bcc Li 원시 k = 13 13 13 (0.20 규칙) · Li₃P k = 9 9 5", plan["phases"]["Li_bcc"]["k"] == [13, 13, 13] and plan["phases"]["Li3P"]["k"] == [9, 9, 5],
           (plan["phases"]["Li_bcc"]["k"], plan["phases"]["Li3P"]["k"]))
        ck("S0: PP 다섯 sha256 가 build_aprime_s3.PP_SHA 와 같다", plan["pp_sha256"] == {f: B3.PP_SHA[f] for f in S0_PP})
        # 합성 출력: 입방 E(V) = 2 차 (극소 V* = 1.01 V_ref) · Li₃P E(a,c) 2 차 (극소 a*·c* 안)
        for name, ph in plan["phases"].items():
            Vr = abs(np.linalg.det(np.array(ph["ref_cell_A"])))
            for p in ph["points"]:
                if ph["kind"] == "volume_eos":
                    E = 0.5 * ((p["V_A3"] - 1.01 * Vr) / Vr) ** 2 * 50.0
                else:
                    A0 = np.array(ph["ref_cell_A"]); a = np.linalg.norm(A0[0]) * (1 + p["x"]); c = np.linalg.norm(A0[2]) * (1 + p["y"])
                    E = 3.0 * (a - 1.005 * np.linalg.norm(A0[0])) ** 2 + 1.0 * (c - 0.995 * np.linalg.norm(A0[2])) ** 2
                _fake_s0_out(os.path.join(T, "s0", p["dir"], "scf.out"), E, p["V_A3"])
        lat = s0_collect(os.path.join(T, "s0"))
        ok = all(v["gate"] == "PASS" for v in lat["phases"].values())
        aLi = lat["phases"]["Li_bcc"]["a_A"]
        ck("S0 집계 (합성): 다섯 상 PASS · bcc a = 3.43·1.01^(1/3) · Li₃P a·c 극소 복원", ok and abs(aLi - 3.43 * 1.01 ** (1 / 3)) < 2e-3
           and abs(lat["phases"]["Li3P"]["a_A"] / (4.2192739 * 1.005) - 1) < 1e-6, {k: v["gate"] for k, v in lat["phases"].items()})
        _jdump(lat, os.path.join(T, "lat.json"))
        L1 = load_lattice(os.path.join(T, "lat.json"))
        ck("격자 파일 → load_lattice (S0 출처 · sha)", L1["source"].startswith("S0") and L1["sha256"] == _sha(os.path.join(T, "lat.json")))
        p0 = plan["phases"]["Li_bcc"]["points"][0]
        _fake_s0_out(os.path.join(T, "s0", p0["dir"], "scf.out"), 99.0, p0["V_A3"])
        for p in plan["phases"]["Li_bcc"]["points"]:
            _fake_s0_out(os.path.join(T, "s0", p["dir"], "scf.out"), -p["V_A3"], p["V_A3"])          # 단조 → 극소가 범위 밖
        ck("⛔음성 S0: E(V) 단조 (극소 범위 밖) → FAIL", s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["gate"] == "FAIL")
        os.remove(os.path.join(T, "s0", p0["dir"], "scf.out"))
        ck("⛔음성 S0: 점 하나 출력 없음 → INCOMPLETE", s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["gate"] == "INCOMPLETE")
        open(os.path.join(T, "s0", p0["dir"], "scf.in"), "a").write("\n")
        ck("⛔음성 S0: scf.in 이 계획과 다르면 문제로 센다", any("계획과 다르다" in x for x in s0_collect(os.path.join(T, "s0"))["phases"]["Li_bcc"]["problems"]))
        bad_lat = dict(lat); bad_lat["phases"] = dict(lat["phases"]); bad_lat["phases"]["Li3P"] = dict(lat["phases"]["Li3P"], gate="FAIL")
        _jdump(bad_lat, os.path.join(T, "lat_bad.json"))
        try:
            load_lattice(os.path.join(T, "lat_bad.json")); bad = False
        except SlabError as e:
            bad = "PASS" in str(e)
        ck("⛔음성 격자 파일에 FAIL 상 → 그 격자로 안 만든다", bad)
        # ④ Li₃Ag 받기 (가짜 받기) · 보고
        from ase.build import bulk
        d03 = bulk("Ag", "fcc", a=6.6) + Atoms("Li3", scaled_positions=[[0.25, 0.25, 0.25], [0.5, 0.5, 0.5], [0.75, 0.75, 0.75]], cell=bulk("Ag", "fcc", a=6.6).cell)
        d03 = Atoms(["Ag", "Li", "Li", "Li"], scaled_positions=[[0, 0, 0], [0.25, 0.25, 0.25], [0.5, 0.5, 0.5], [0.75, 0.75, 0.75]], cell=bulk("Ag", "fcc", a=6.6).cell, pbc=True)
        doc = lambda mid, e, n, num=225, sym="Fm-3m", chk=225: {"material_id": mid, "formula_pretty": "Li3Ag", "energy_above_hull": e, "nsites": n,
                                                              "spacegroup_mp": {"symbol": sym, "number": num}, "spacegroup_check": {"symbol": sym, "number": chk},
                                                              "poscar": _poscar_text(d03), "prim_poscar": _poscar_text(d03)}
        fk = lambda f: ([doc("mp-zzz", 0.0, 16), doc("mp-aaa", 0.0, 4), doc("mp-bbb", 0.01, 4)], "2026.09.28")
        rec, pv = fetch_li3ag(os.path.join(T, "li3ag"), fetcher=fk)
        ck("Li₃Ag: hull 최소 → 같으면 원자 적은 쪽 (mp-aaa · 4) · 같은 hull 둘 기록 · 입방 · DB 판", rec["material_id"] == "mp-aaa" and rec["tie_at_min_hull"] == ["mp-aaa", "mp-zzz"]
           and rec["cubic"] and rec["database_version"] == "2026.09.28", rec)
        rp = li3ag_report(os.path.join(T, "li3ag"))
        ck("Li₃Ag 보고: D0₃ 꼴 → 규칙 (a) 한 격자 위 · bcc 계량 늘임 0 · fcc 늘임 큼 (질문 표지)", rp["rule_a_simple_lattice"] and rp["nearest_metric"]["bcc"]["max_principal_stretch_pct"] < 0.01
           and rp["nearest_metric"]["fcc"]["max_principal_stretch_pct"] > 5, rp.get("nearest_metric"))
        s0b = s0_inputs(os.path.join(T, "s0b"), "/x", li3ag_dir=os.path.join(T, "li3ag"))
        ck("S0: Li₃Ag 가 입방이면 7 점 더 (Fm-3m)", "Li3Ag" in s0b["phases"] and len(s0b["phases"]["Li3Ag"]["points"]) == 7)
        open(os.path.join(T, "li3ag", rec["files"]["prim"]), "a").write("\n")
        try:
            load_li3ag(os.path.join(T, "li3ag")); bad = False
        except SlabError as e:
            bad = "sha256" in str(e)
        ck("⛔음성 Li₃Ag: 받은 파일을 손대면 거부", bad)
        try:
            fetch_li3ag(os.path.join(T, "x"), fetcher=lambda f: ([], None)); bad = False
        except SlabError as e:
            bad = "지어내지" in str(e)
        ck("⛔음성 Li₃Ag: MP 에 없음 → 거부 (지어내지 않는다)", bad)
        rec2, _ = fetch_li3ag(os.path.join(T, "li3ag2"), fetcher=lambda f: ([doc("mp-q", 0.0, 4, num=225, chk=221)], None))
        try:
            load_li3ag(os.path.join(T, "li3ag2")); bad = False
        except SlabError as e:
            bad = "공간군" in str(e)
        ck("⛔음성 Li₃Ag: MP 공간군 ≠ 우리 검사 → 기록 · 쓰지 않는다 (cubic False)", bad and not rec2["cubic"] and not rec2["spacegroup_agree"])
    # ⑤ 모형 (잠정 격자 · 합성 포아송) — 쌍 · 위치 · 원자 수 · 진공 · 마스크 · 화학량론 · 대칭
    with tempfile.TemporaryDirectory() as T:
        run = os.path.join(T, "run")
        plan = make_plan(run, None, allow_provisional=True)
        ck("계획: P0 잡 둘 · 쌍 13 · 포아송 키 12 (Li 11 + Ag 1)", len(all_jobs(run)) == 2 and len(plan["pairs"]) == 13 and len(plan["poisson"]) == 12, sorted(plan["poisson"]))
        try:
            make_plan(run, None, allow_provisional=True); bad = False
        except SlabError as e:
            bad = "덮지" in str(e)
        ck("⛔음성 계획: 같은 RUN 에 두 번 → 거부", bad)
        ck("next_jobs: P0 둘만 (아직 모형 없음)", next_jobs(run) == ["P0__eos_Li15Ag", "P0__poisson"], next_jobs(run))
        sc = {k: {"lams": v["lams"], "E_per_atom_eV": [10 * (l - 1.0) ** 2 - 1.9 for l in v["lams"]]} for k, v in plan["poisson"].items()}
        _jdump({"job": "P0__poisson", "kind": "poisson", "scans": sc}, _jpath(run, "P0__poisson", "raw_result.json"))
        _synth_done(run, "P0__eos_Li15Ag", [0.0] * 7)
        t1 = time.time(); ready = next_jobs(run); tb = time.time() - t1
        js = {j["id"]: j for j in all_jobs(run)}
        cnt = {}
        for j in js.values():
            cnt[j["meta"].get("pair", "P0")] = cnt.get(j["meta"].get("pair", "P0"), 0) + 1
        want = {"B1s": 2, "B1l": 2, "B2": 11, "B3": 11, "B4": 11, "B5": 11, "B5ctl": 11, "B6": 11, "B7": 11, "B7rev": 11, "B8b": 12, "E1": 11, "E2": 11,
                "gam110": 5, "gam100": 6, "gam111": 8}
        ck(f"기본 모형: 쌍마다 잡 수 (고립 2 + 위치 9 · B8b +1 · B1 고립 2 · γ 사다리 19) · {tb:.0f} s", all(cnt.get(k) == v for k, v in want.items()), cnt)
        nat = {p: js[f"{p}__r00"]["n_atoms"] for p in ("B2", "B3", "B4", "B5", "B5ctl", "B6", "B7", "B8b", "E1", "E2")}
        nat.update({"B1s": js["B1s__A"]["n_atoms"] + js["B1s__B"]["n_atoms"], "B1l": js["B1l__A"]["n_atoms"] + js["B1l__B"]["n_atoms"]})
        want_n = {"B1s": 121, "B1l": 109, "B2": 204, "B3": 171, "B4": 210, "B5": 219, "B5ctl": 35, "B6": 227, "B7": 98, "B8b": 88, "E1": 178, "E2": 76}
        ck("원자 수 = 사전등록 §3 표준 (B1 Li 바깥만 109 = SE 46 + Li 63 — 덧붙임 1 ① 이 '48 · Li₂₂' 오기를 고침)", nat == want_n, nat)
        vac = [js[k]["meta"]["box"]["vacuum_bound_A"] for k in js if js[k]["meta"].get("role") == "bound"]
        ck("붙은 상태 진공 ≥ 15 Å (G3 ①) · 모든 위치", vac and min(vac) >= 15.0, min(vac) if vac else None)
        mask_ok, sto_ok, near_ok = True, True, True
        for k, j in js.items():
            m = j["meta"]
            if m.get("role") == "bound":
                nA = m["n_A"]
                if any(i >= nA for i in m["fixed"]) or any(i < nA for i in m["lateral"]) or not m["fixed"] or not m["lateral"]:
                    mask_ok = False
                a = read(_jpath(run, k, "start.extxyz"))
                D = a.get_all_distances(mic=True); np.fill_diagonal(D, 9)
                if D.min() < 1.0:
                    near_ok = False
        ck("마스크: A 쪽만 고정 · B 쪽만 면내 고정 (붙은 상태 전부)", mask_ok)
        ck("붙은 상태: 원자 사이 최단 ≥ 1.0 Å (겹침 없음)", near_ok)
        from collections import Counter
        for p, f in (("B2", {"Li": 2, "S": 1}), ("B3", {"Li": 3, "P": 1}), ("B4", {"Li": 1, "Cl": 1})):
            a = read(_jpath(run, f"{p}__A", "start.extxyz")); c = Counter(a.get_chemical_symbols())
            r_ = {e: c[e] / n for e, n in f.items()}
            if len({round(v, 9) for v in r_.values()}) != 1:
                sto_ok = False
            z = a.get_positions()[:, 2]; zc = 0.5 * (z.min() + z.max())
            pat = sorted((round(abs(zz - zc), 3), s) for zz, s in zip(z, a.get_chemical_symbols()))
            if Counter(pat) != Counter(pat):
                sto_ok = False
            up = sorted((round(zz - zc, 3), s) for zz, s in zip(z, a.get_chemical_symbols()) if zz > zc + 1e-3)
            dn = sorted((round(zc - zz, 3), s) for zz, s in zip(z, a.get_chemical_symbols()) if zz < zc - 1e-3)
            if up != dn:
                sto_ok = False
        ck("산물 슬랩 (Li₂S · Li₃P · LiCl): 화학량론 · z 거울 (쌍극자 0 종단)", sto_ok)
        b8 = read(_jpath(run, "B8b__r00", "start.extxyz")); ag = [i for i, s in enumerate(b8.get_chemical_symbols()) if s == "Ag"]
        nA8 = js["B8b__r00"]["meta"]["n_A"]
        ck("B8b: Ag 3 / Li(Ag) 48 = 6.25 % · 계면층에 하나", len(ag) == 3 and nA8 == 48 and max(b8.get_positions()[ag, 2]) > b8.get_positions()[:nA8, 2].max() - 0.1)
        e2 = read(_jpath(run, "E2__A", "start.extxyz"))
        ck("E2 가장자리: C 48 · H 8 · 대칭 판 (양면 H)", Counter(e2.get_chemical_symbols()) == Counter({"C": 48, "H": 8}))
        b6 = read(_jpath(run, "B6__A", "start.extxyz"))
        ck("B6: 흡착 Li 8 = C 144 / 18 · 맨 위", Counter(b6.get_chemical_symbols()) == Counter({"C": 144, "Li": 8}) and all(
            s != "Li" or z > b6.get_positions()[:, 2].max() - 0.01 for s, z in zip(b6.get_chemical_symbols(), b6.get_positions()[:, 2])))
        ck("B1 Li 바깥 A = Li₂₀P₄S₁₈Cl₄ (전하 0 · se_sym_slab.build_slab n_layers=2)", Counter(read(_jpath(run, "B1l__A", "start.extxyz")).get_chemical_symbols()) == Counter(B1L_A_SE))
        ck("next_jobs: 다음 = P1 (고립 · γ) 먼저 · 값 없는 id 만", ready and all(js[r]["phase"] == "P1" for r in ready[:5]), ready[:5])
        vr = verify(run)
        ck("verify: 파일 sha · 기본 모형 다시 만들기 바이트 같음", not vr["mismatch"] and vr["rebuilt_compared"] > 100, vr)
        open(_jpath(run, "B3__r11", "start.extxyz"), "a").write("\n")
        ck("⛔음성 verify: 모형 하나 손대면 잡힌다", any("B3__r11" in x for x in verify(run)["mismatch"]))
        try:
            run_job(run, "B3__r11", calc_kind="lj", device="cpu"); bad = False
        except SlabError as e:
            bad = "손댄" in str(e)
        ck("⛔음성 run_job: 손댄 모형은 돌리지 않는다", bad)
        # ⑥ 잡 실행 (LJ 모의 · 작은 잡) — 화면에 값 없음 · 원자료 · 끝 표지
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = run_job(run, "gam110__N05", calc_kind="lj", device="cpu", progress_s=0.0)
        raw = load_raw(run, "gam110__N05")
        out_txt = buf.getvalue()
        ck("run_job (LJ): 끝 표지 · 원자료 에너지 · 화면에 값 없음 (진행 줄만)", job_done(run, "gam110__N05") and np.isfinite(raw["E_final_eV"])
           and f"{raw['E_final_eV']:.3f}" not in out_txt and "eV" not in out_txt and "▶ gam110__N05" in out_txt, out_txt[-300:])
        ck("status: 상 줄 · 값 없음", all("eV" not in x and "J/m" not in x for x in status(run)) and any(x.startswith("P1:") for x in status(run)))
        try:
            run_job(run, "gam110__N07", calc_kind="uma", d3="none"); bad = False
        except Exception as e:  # noqa: BLE001 — 계산기를 만들기 전에 SlabError 로 막혀야 한다 (다른 예외 = 막지 못한 것)
            bad = isinstance(e, SlabError) and "d3" in str(e).lower()
        ck("⛔음성 run_job: UMA + --d3 none → 거부", bad)
        gv = os.path.join(T, "gv"); fake = os.path.join(T, "fake-nvsmi")
        open(fake, "w").write(f"#!/bin/sh\ncat {gv}\n"); os.chmod(fake, 0o755); open(gv, "w").write("43000\n")
        env0 = {k: os.environ.get(k) for k in ("WAD_NVSMI", "WAD_GUARD_POLL")}
        os.environ.update({"WAD_NVSMI": fake, "WAD_GUARD_POLL": "0.1"})
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rc4 = run_job(run, "gam110__N07", calc_kind="lj", device="cpu", gpu_start_max_mib=38000, gpu_wait_s=1)
        finally:
            for k, v in env0.items():
                os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        ck("⛔음성 run_job 시작 문턱: 합계 43000 > 38000 → 종료 4 · 원자료 없음", rc4 == 4 and not job_done(run, "gam110__N07"))
        # ⑦ 합성 원자료로 파생 · 판독 (W 식 · G0 · G5 · §10 · 미끄러짐 · G7 · G10 · γ · θ)
        js = {j["id"]: j for j in all_jobs(run)}
        rng = np.random.default_rng(7)
        for jid, j in js.items():
            if j["phase"] not in ("P1", "P2"):                    # LJ 로 돈 gam110__N05 도 합성값으로 덮는다 (판독 시험용)
                continue
            m = j["meta"]
            if m.get("role") == "gamma":
                E = -1.9 * m["N"] + 0.5 * m["area_A2"] / EV_A2_J * 2      # γ = 0.5 J/m² 정확히
            elif m.get("role") == "A":
                E = -100.0
            elif m.get("role") == "B":
                E = -50.0
            else:
                w = {"r00": 0.30, "r01": 0.31, "r02": 0.32, "r10": 0.33, "r11": 0.34, "r12": 0.35, "r20": 0.36, "r21": 0.37, "r22": 0.38, "bccx": 0.50}[m["registry"]]
                E = -150.0 - w * m["area_A2"] / EV_A2_J
            _synth_done(run, jid, E)
        pts, area = pair_points(run, "B3")
        ck("판독 W 식: W = (E_A + E_B − E_bound)/A × 16.0218 (합성 0.30–0.38 복원)", abs(pts["r00"]["W_J_m2"] - 0.30) < 1e-9 and abs(pts["r22"]["W_J_m2"] - 0.38) < 1e-9, pts["r00"])
        sel = select_positions(pts)
        ck("§10 · G5: 평균 0.34 · 최대 r22 · 평균형 r11 · 퍼짐 0.235 > 0.15 → 최소 r00 더함", abs(sel["mean"] - 0.34) < 1e-9 and sel["pick_max"] == "r22" and sel["pick_mean_type"] == "r11"
           and sel["G5_add_min"] and sel["pick_min"] == "r00", sel)
        sb = select_positions(pair_points(run, "B8b")[0], coherent=True)
        ck("정합 쌍 B8b: 최대 = bcc 이어짐 (0.50) · 평균은 9 점만", sb["pick_max"] == "bccx" and abs(sb["mean"] - 0.34) < 1e-9, sb)
        a = read(_jpath(run, "B3__r12", "relaxed.extxyz")); x = a.get_positions(); idx = js["B3__r12"]["meta"]["b_interface_idx"]; x[idx, 0] += 0.3; a.set_positions(x)
        _synth_done(run, "B3__r12", -150.0 - 0.35 * area / EV_A2_J, relaxed=a)
        ck("미끄러짐: B 계면층 면내 평균 0.3 Å > 0.2 → 라벨 (빼지 않는다)", pair_points(run, "B3")[0]["r12"]["label_slip"] == "미끄러짐")
        _synth_done(run, "B3__r10", -150.0, fixed_disp_max_A=2e-4)
        ck("⛔음성 G0: 고정 원자 2e-4 Å 이동 → 그 점 INCOMPLETE (세고 뺀다)", pair_points(run, "B3")[0]["r10"]["status"] == "INCOMPLETE")
        _synth_done(run, "B3__r10", -150.0, converged_fmax=False, fmax_free_final_eV_A=0.05)
        ck("⛔음성 G0: 미수렴 → INCOMPLETE", pair_points(run, "B3")[0]["r10"]["status"] == "INCOMPLETE")
        a = read(_jpath(run, "B1s__A", "relaxed.extxyz")); x = a.get_positions(); sy = a.get_chemical_symbols()
        iS = [i for i, s in enumerate(sy) if s == "S"]; x[iS[0], 2] += 3.0; a.set_positions(x)
        _synth_done(run, "E1__A", -100.0)
        a1 = read(_jpath(run, "E1__A", "relaxed.extxyz")); x1 = a1.get_positions(); sy1 = a1.get_chemical_symbols()
        pS = [i for i, s in enumerate(sy1) if s == "S"]; x1[pS[0], 2] += 3.0; a1.set_positions(x1)
        _synth_done(run, "E1__A", -100.0, relaxed=a1)
        ok_e1, why = g0(run, "E1__A")
        ck("⛔음성 G0 LPSCl: S 하나 3 Å 뗌 → PS₄ 깨짐 → INCOMPLETE", not ok_e1 and any("PS₄" in w for w in why), why)
        _synth_done(run, "E1__A", -100.0)
        e2b = read(_jpath(run, "E2__r00", "relaxed.extxyz")); x2 = e2b.get_positions(); s2 = e2b.get_chemical_symbols()
        iH = [i for i, s in enumerate(s2) if s == "H"][0]; x2[iH, 2] -= 0.5; e2b.set_positions(x2)
        _synth_done(run, "E2__r00", -150.0, relaxed=e2b)
        ok_e2, why2 = g0(run, "E2__r00")
        ck("⛔음성 G10: C–H 1.59 Å → '가장자리 반응' INCOMPLETE", not ok_e2 and any("G10" in w for w in why2), why2)
        gl = gamma_ladder(run, "110")
        ck("G9 ①: 합성 γ = 0.5 J/m² 복원 · 가장 작은 수렴 N = 5 · E_bulk 기울기 −1.9", gl["status"] == "OK" and abs(gl["gamma_J_m2"]["5"] - 0.5) < 1e-6 and gl["N_conv"] == 5
           and abs(gl["E_bulk_eV"] + 1.9) < 1e-9, gl)
        ck("θ_eff: W ≥ 2γ → 0° · W ≤ 0 → 180° · W = γ → 90°", theta_eff(1.0, 0.5) == 0.0 and theta_eff(-0.1, 0.5) == 180.0 and abs(theta_eff(0.5, 0.5) - 90.0) < 1e-9)
        # 파생: B1 강체 → Li 이완판 · 평균형 대조 · γ 변형본
        nj = next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        ck("파생 P3: B1 강체 18 (위치 9 × 종단 2 · 점 12) · P5: 두께 대조 · G11 · G12 · γ 변형본", sum(1 for k in js if "__rigid_r" in k) == 18
           and all(len(js[k]["files"]) == 12 for k in js if "__rigid_r" in k) and "thick__B3__bound" in js and "g11__E1__bound" in js and "g12__B6__B2" in js
           and "gamstr__B3" in js, sorted(k for k in js if js[k]["phase"] == "P5")[:12])
        ck("파생 P5: 평균형 위치 = r11 (합성) 에서 두께 대조", js["thick__B3__bound"]["meta"]["registry"] == "r11")
        ck("두께 대조 B3: 상대 +2 단위 (샌드위치 5) · Li +4 층 (9) → 원자 = 5·32 + 9·15", js["thick__B3__bound"]["n_atoms"] == 5 * 32 + 9 * 15, js["thick__B3__bound"]["n_atoms"])
        for k in [k for k in js if "__rigid_r" in k]:
            ds = np.array(B1_D_SCAN); _synth_done(run, k, list(5.0 * (ds - 2.4) ** 2 - 160.0))
        next_jobs(run)
        js = {j["id"]: j for j in all_jobs(run)}
        ck("파생 P4: Li 이완판 18 · 시작 d* = 2.4 (합성 포물선 꼭짓점)", sum(1 for k in js if "__lirelax_" in k) == 18
           and abs(js["B1s__lirelax_r11"]["meta"]["d_start_A"] - 2.4) < 1e-6, js.get("B1s__lirelax_r11", {}).get("meta", {}).get("d_start_A"))
        lid = "B1s__lirelax_r11"
        _synth_done(run, lid, -160.0 - 0.2)
        rp = b1_rigid_points(run, "B1s")
        ck("B1 강체 W = (E_A + E_B − E_min)/A · Li 이완판 G7 통과 (변위 0) · W_relax 있음", rp["r11"]["W_rigid_J_m2"] is not None and rp["r11"]["lirelax"]["G7"]
           and rp["r11"]["lirelax"]["W_relax_J_m2"] is not None
           and abs(rp["r11"]["W_rigid_J_m2"] - ((-100 - 50 + 160) / js[lid]["meta"]["area_A2"] * EV_A2_J)) < 1e-6, rp["r11"])
        a = read(_jpath(run, lid, "start.extxyz")); x = a.get_positions(); nA = js[lid]["meta"]["n_A"]; x[nA, 0] += 1.0; a.set_positions(x)
        _synth_done(run, lid, -160.2, relaxed=a)
        ck("⛔음성 G7: Li 원자 1.0 Å 이동 → '자발 반응' · Li 이완값 버림", (b1_rigid_points(run, "B1s")["r11"]["lirelax"]["label"] or "").startswith("자발 반응")
           and b1_rigid_points(run, "B1s")["r11"]["lirelax"]["W_relax_J_m2"] is None)
        _synth_done(run, "B1l__A", -100.0, converged_fmax=False, fmax_free_final_eV_A=0.5)
        ck("status: B1 고립 G0 실패 → '강체 훑기 막힘' 줄", any("B1l 강체 훑기 막힘" in x for x in status(run)), status(run)[-2:])
        _synth_done(run, "B1l__A", -100.0)
        res = readout(run)
        ck("판독: 13 쌍 · γ 세 면 · UMA 표지 · B3 θ (γ 변형본 없으면 무변형)", len(res["pairs"]) == 13 and set(res["gamma"]) == {"110", "100", "111"}
           and "보고값" in res["label"] and res["pairs"]["B3"]["judgement_U"]["theta_eff_deg"] is not None, res["pairs"]["B3"].get("judgement_U"))
    print(f"{'✅' if n_bad == 0 else '⛔'} agc_li selftest {n_ok}/{n_ok + n_bad} 통과")
    return 0 if n_bad == 0 else 1


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--s0_inputs", action="store_true"); ap.add_argument("--s0_collect", metavar="DIR")
    ap.add_argument("--pseudo_dir"); ap.add_argument("--li3ag_dir")
    ap.add_argument("--fetch_li3ag", action="store_true"); ap.add_argument("--li3ag_report", action="store_true"); ap.add_argument("--out_dir")
    ap.add_argument("--match", action="store_true"); ap.add_argument("--lattice")
    ap.add_argument("--plan", metavar="RUN"); ap.add_argument("--next_jobs", metavar="RUN"); ap.add_argument("--one", action="store_true")
    ap.add_argument("--run_job", nargs=2, metavar=("RUN", "JOB"))
    ap.add_argument("--status", metavar="RUN"); ap.add_argument("--verify", metavar="RUN"); ap.add_argument("--readout", metavar="RUN")
    ap.add_argument("--out")
    ap.add_argument("--calc", choices=["uma", "lj"], default="uma"); ap.add_argument("--device", default="cuda")
    ap.add_argument("--d3", choices=["auto", "dftd3", "torch_dftd", "dftd3_cli", "none"], default="auto")
    ap.add_argument("--vram_cap_mib", type=float); ap.add_argument("--gpu_kill_total_mib", type=int); ap.add_argument("--gpu_start_max_mib", type=int)
    ap.add_argument("--gpu_wait_s", type=int, default=3600); ap.add_argument("--progress_s", type=float, default=60.0)
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.s0_inputs:
        if not (a.out and a.pseudo_dir):
            ap.error("--s0_inputs 에는 --out · --pseudo_dir")
        p = s0_inputs(a.out, a.pseudo_dir, a.li3ag_dir)
        for k, v in p["phases"].items():
            print(f"  {k}: 점 {len(v['points'])} · 원자 {v['n_atoms']} · k {' '.join(map(str, v['k']))}")
        print(f"→ {a.out}/s0_plan.json (입력 {sum(len(v['points']) for v in p['phases'].values())} 개 · relax 고정셀 · 실행기 tools/doping/run_force_check_scf.sh)")
        return 0
    if a.s0_collect:
        if not a.out:
            ap.error("--s0_collect 에는 --out")
        r = s0_collect(a.s0_collect)
        _jdump(r, a.out)
        for k, v in r["phases"].items():
            print(f"  {k}: {v['n_ok']}/{v['n_points']} 점 · 게이트 {v['gate']}" + (f" · 문제 {len(v['problems'])}" if v.get("problems") else ""))
        print(f"→ {a.out} (격자 · 에너지 값은 파일에만 — 화면에 안 찍는다)")
        return 0 if all(v["gate"] == "PASS" for v in r["phases"].values()) else 1
    if a.fetch_li3ag:
        rec, pv = fetch_li3ag(a.out_dir or os.path.join(REPO, "db", "structures"))
        print(f"Li₃Ag 받음: {rec['material_id']} ({rec['id_scheme']}) · 공간군 MP {rec['spacegroup_mp'].get('symbol')} ({rec['spacegroup_mp'].get('number')}) · "
              f"우리 검사 {rec['spacegroup_check'].get('symbol')} ({rec['spacegroup_check'].get('number')}) · 일치 {rec['spacegroup_agree']} · 원자 {rec['nsites']} · "
              f"입방 {rec['cubic']} · DB {rec['database_version']} · 같은 hull {rec['tie_at_min_hull']}")
        print(f"  sha256 mp {rec['sha256']['mp'][:16]} · prim {rec['sha256']['prim'][:16]} → {pv}")
        return 0 if rec["spacegroup_agree"] else 2
    if a.li3ag_report:
        print(json.dumps(li3ag_report(a.li3ag_dir or os.path.join(REPO, "db", "structures")), ensure_ascii=False, indent=1, default=float))
        return 0
    if a.match:
        L = load_lattice(a.lattice, allow_provisional=a.lattice is None)
        rows = match_table(L)
        for k, v in rows.items():
            print(f"  {k}: " + (f"셀 {v['cell_A']} · {v['area_A2']} Å² · Li({v['Li_facet']}) 층당 {v['Li_per_layer']} · 주 변형 {v['eps_Li_principal_pct']} % · 면적 {v['area_strain_pct']} % · Λ {v['Lambda_area_A2']} Å²"
                                if v.get("cell_A") else v.get("why")))
        d = compare_prereg_table(rows)
        print(f"사전등록 §3 표와 다른 칸: {d if d else '없음'} (격자 출처 {L['source']}) — S0 격자에서는 달라도 된다 (§3: 둘 다 적고 새 셀)")
        return 0
    if a.plan:
        if not a.lattice:
            ap.error("--plan 에는 --lattice (S0 격자 JSON)")
        p = make_plan(a.plan, a.lattice)
        print(f"계획 → {a.plan}/plan.json · 쌍 {len(p['pairs'])} · 포아송 {len(p['poisson'])} · P0 잡 2 · B8a 는 덧붙임 뒤")
        return 0
    if a.next_jobs:
        ids = next_jobs(a.next_jobs)
        print("\n".join(ids[:1] if a.one else ids))
        return 0
    if a.run_job:
        return run_job(a.run_job[0], a.run_job[1], a.calc, a.device, a.d3, a.vram_cap_mib, a.gpu_kill_total_mib, a.gpu_start_max_mib, a.gpu_wait_s, a.progress_s)
    if a.status:
        print("\n".join(status(a.status)))
        return 0
    if a.verify:
        v = verify(a.verify)
        print(f"verify: 잡 {v['n_jobs']} · 다시 만들어 견준 기본 모형 {v['rebuilt_compared']} · 다름 {len(v['mismatch'])}" + (f" {v['mismatch'][:5]}" if v["mismatch"] else ""))
        return 0 if not v["mismatch"] else 1
    if a.readout:
        r = readout(a.readout)
        if a.out:
            _jdump(r, a.out)
        for k, v in r["pairs"].items():
            s = v.get("selection") or v.get("selection_rigid") or {}
            if s.get("n_valid"):
                print(f"  {k}: W_U 평균 {s['mean']:.3f} · [{s['min']:.3f}, {s['max']:.3f}] J/m² · 유효 {s['n_valid']}/{s.get('n_grid', 9)} · 최대 {s['pick_max']} · 평균형 {s['pick_mean_type']}"
                      + (f" · 최소 {s['pick_min']}" if s.get("pick_min") else ""))
            else:
                print(f"  {k}: 유효 위치 없음")
        print(f"UMA 표지 — {r['label']}" + (f" → {a.out}" if a.out else ""))
        return 0
    ap.error("명령이 없다 — --selftest · --s0_inputs · --s0_collect · --fetch_li3ag · --li3ag_report · --match · --plan · --next_jobs · --run_job · --status · --verify · --readout")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SlabError as e:
        print(f"⛔ {e}")
        sys.exit(2)
