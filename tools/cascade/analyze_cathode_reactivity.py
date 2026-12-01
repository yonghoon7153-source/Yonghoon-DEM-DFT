#!/usr/bin/env python3
"""analyze_cathode_reactivity.py — M6 결과 판정 + Li 흡수 축 추출.

cathode_reactivity.py 가 만든 94쌍 CSV 를 읽어 세 가지를 낸다.

1) **게이트 변별력 판정** — Xiao F4(|dE|<100 meV)가 우리 풀에서 vacuous 인지.
   cascade_screening_funnel.json 의 vacuous 판정 규약(unique_kill 기준)을 따른다.

2) **만충/반충 비대칭** — host LPSCl 은 반충이 더 발열(-323 -> -455, S 산화가 구동)인데
   산화물/불화물 코팅은 **반대**인 경우가 많다(Al2O3 -19.4 -> 0.0). 구동 화학이 다르다:
   host = S 산화, 코팅 = **Li 흡수(scavenging)**.

3) **Li 흡수 축** ★ — Xiao 게이트가 못 보는 위험.
   `Al2O3 -> LiAl5O8`, `WO3 -> Li2WO4`, `Nb2O5 -> LiNbO3`, `MgF2 -> LiF` 는 전부
   |dE| < 100 meV 로 **통과하지만 양극에서 Li 를 빼앗는다**. Al2O3 코팅의 Li inventory
   소모는 실험적으로 알려진 현상인데 dE_rxt 는 이를 "양성"으로 분류한다.
   → 반응식 좌변의 Li 함유 양극과 우변의 Li 함유 생성물을 비교해 **Li 이동 방향**을 센다.

   ⚠ 이 지표는 **화학량론 부호(sign)** 지 반응 속도가 아니다. "이 코팅은 열역학적으로
   Li 를 가져갈 수 있다"까지만 말하고, 얼마나·얼마나 빨리는 말하지 않는다.

실행:  python3 tools/cascade/analyze_cathode_reactivity.py

4) ⭐ **축 ① NCM 계면 분해 판독** (2026-11-04 · 카드 cascade_axis_ncm_interface_estimand_2026_11_04.json) —
   `--axis_ncm <run_dir>` 로 gabia 출력 (run_axis_ncm_gabia.sh) 을 읽어 게이트 G1–G6 · 호스트 대비 δ (R1) · 도펀트 행방 등급 (R2) ·
   양극 의존 (R4) · 산소/황 짝 (R5) 을 낸다. `--selftest` 는 이 판독기의 양성 · 음성 경로를 본다.

5) ⭐ **묶음 2 판독** (2026-11-10 · 카드 cascade_axes_bundle2_estimand_2026_11_10.json · 결정 D-2026-11-10-cascade-axes-bundle2) —
   `--bundle2 <run_dir>` (AXIS=vol · win 출력) → 축 ④ ⑤ ⑥ · G1–G8 · R7–R13 (약점 순위 · Pareto 층 · 선택 · R12 기록) ·
   `--bundle1_repro` → 묶음 1 판독 · 합치기 (V2O5) · +U 민감도 (Sb2O5 · SiO2) 재현만. 못 하는 것은 그 절 머리 주석 (pymatgen 필요).

6) ⭐ **묶음 3C 판독** (2026-12-01 · 카드 cascade_axes_bundle3c_space_estimand_2026_12_01.json · 결정 D-2026-12-01-cascade-bundle3c-space) —
   `--bundle3c_seal` (봉인 1 단계 · 결과 전) · `--bundle3c_seal_finalize` (구조 받기 뒤) · `--bundle3c <run_dir>` (⑦ 네 판 · 문 · G0–G7 · 1등) ·
   `--selftest_bundle3c`. 러너 = tools/cascade/product_bvse_bvlain.py (lock venv). 못 하는 것은 B3C 구역 머리 주석.
"""
import csv
import datetime
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROP = ROOT / "db" / "properties"
SRC = PROP / "cathode_reactivity_cascade.csv"
OUT = PROP / "cathode_reactivity_verdict.json"

GATE_MEV = 100.0
HOST_ANCHOR = {"full": -322.7, "half": -454.9}      # 우리 계산 LPSCl vs LCO
XIAO_ANCHOR = {"full": -339, "half": -493}          # 문헌 소환값 (혼합 금지)


def rows():
    if not SRC.exists():
        sys.exit(f"{SRC} 없음 — gabia 에서 회수 후 실행")
    with open(SRC) as f:
        return list(csv.DictReader(l for l in f if not l.startswith("#")))


def fnum(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# ── Li 흡수 판정 ────────────────────────────────────────────────────────────
# 반응식 예: "0.3333 LiCoO2 + 0.6667 Al2O3 -> 0.2222 LiAl5O8 + 0.1111 Li(CoO2)2 + 0.1111 Al2CoO4"
TERM = re.compile(r"([\d.]+)?\s*([A-Z][A-Za-z0-9()]*)")


def li_count(formula):
    """화학식 문자열에서 Li 원자 수. 괄호 그룹 지원 — Li(CoO2)2 는 Li 1개."""
    n, i = 0, 0
    while i < len(formula):
        if formula[i] == "L" and formula[i:i + 2] == "Li" and \
                (i + 2 >= len(formula) or not formula[i + 2].islower()):
            j = i + 2
            num = ""
            while j < len(formula) and (formula[j].isdigit() or formula[j] == "."):
                num += formula[j]
                j += 1
            n += float(num) if num else 1.0
            i = j
        else:
            i += 1
    return n


def parse_side(side):
    """'0.33 LiCoO2 + 0.67 Al2O3' → [(coef, formula), ...]"""
    out = []
    for term in side.split("+"):
        term = term.strip()
        if not term:
            continue
        m = re.match(r"^([\d.]+)\s+(.+)$", term)
        if m:
            out.append((float(m.group(1)), m.group(2).strip()))
        else:
            out.append((1.0, term))
    return out


def li_transfer(reaction, cathode_comp):
    """양극이 잃는 Li 대비 **코팅 쪽 생성물이 가져가는 Li** 를 센다.

    반환 dict 또는 None(반응 없음/파싱 실패).
      lhs_cathode_li : 좌변 양극이 들고 온 Li
      rhs_cathodic_li: 우변 생성물 중 **Co 를 포함한** 상의 Li (양극에 남은 Li)
      scavenged_li   : lhs_cathode_li - rhs_cathodic_li  (>0 이면 코팅이 가져감)
    """
    if "->" not in reaction:
        return None
    lhs, rhs = reaction.split("->", 1)
    lhs_terms, rhs_terms = parse_side(lhs), parse_side(rhs)
    # 항등 반응 (X -> X) 은 반응 없음
    if len(lhs_terms) == 1 and len(rhs_terms) == 1 and \
            lhs_terms[0][1] == rhs_terms[0][1]:
        return None

    cath_metal = "Co"          # 현재 양극이 LiCoO2 / Li0.5CoO2 계열
    lhs_cath_li = sum(c * li_count(f) for c, f in lhs_terms if cath_metal in f)
    rhs_cath_li = sum(c * li_count(f) for c, f in rhs_terms if cath_metal in f)
    scav = lhs_cath_li - rhs_cath_li
    return {"lhs_cathode_li": round(lhs_cath_li, 4),
            "rhs_cathodic_li": round(rhs_cath_li, 4),
            "scavenged_li": round(scav, 4),
            "li_bearing_products_without_Co":
                sorted({f for c, f in rhs_terms
                        if li_count(f) > 0 and cath_metal not in f})}


def main():
    R = rows()
    by = {}
    for r in R:
        by[(r["coating"], r["lithiation"])] = r
    coatings = sorted({r["coating"] for r in R})

    # ── 1. 게이트 변별력 ────────────────────────────────────────────────
    passed = [r for r in R if r["gate_pass_100meV"] == "Y"]
    failed = [r for r in R if r["gate_pass_100meV"] == "N"]
    fail_coatings = sorted({r["coating"] for r in failed})
    # 코팅 단위: 어느 한 상태라도 탈락하면 그 코팅은 탈락
    coat_fail = {c for c in coatings
                 if any(by.get((c, s), {}).get("gate_pass_100meV") == "N"
                        for s in ("full", "half"))}

    # vacuous 판정은 **우리 깔때기 규약(unique_kill)** 을 따른다 — 임의 비율 문턱 금지.
    # G6 가 죽이는 코팅 중 기존 G1–G4 를 통과해 살아 있던 것이 하나도 없으면 완전 중복.
    fp = PROP / "cascade_screening_funnel.json"
    core_survivors, unique_kill, funnel_ok = [], None, fp.exists()
    if funnel_ok:
        core_survivors = json.loads(fp.read_text()).get("survivors_before_G5", [])
        unique_kill = sorted(coat_fail & set(core_survivors))
        vacuous = len(unique_kill) == 0
    else:
        vacuous = None      # 판정 불가 — 추측하지 않는다

    # ── 2. 만충/반충 비대칭 ─────────────────────────────────────────────
    asym = []
    for c in coatings:
        f, h = by.get((c, "full")), by.get((c, "half"))
        if not (f and h):
            continue
        fv, hv = fnum(f["dE_rxt_meV_per_atom"]), fnum(h["dE_rxt_meV_per_atom"])
        if fv is None or hv is None:
            continue
        asym.append({"coating": c, "full": fv, "half": hv,
                     "half_minus_full": round(hv - fv, 1),
                     "direction": ("half_worse" if hv < fv - 1e-9
                                   else "full_worse" if fv < hv - 1e-9 else "tie")})
    host_dir = "half_worse"   # -322.7 -> -454.9
    like_host = [a for a in asym if a["direction"] == host_dir]
    unlike_host = [a for a in asym if a["direction"] == "full_worse"]

    # ── 3. Li 흡수 축 ──────────────────────────────────────────────────
    scav_rows = []
    for r in R:
        lt = li_transfer(r["reaction"], r["cathode_composition"])
        if not lt or lt["scavenged_li"] <= 1e-6:
            continue
        mev = fnum(r["dE_rxt_meV_per_atom"])
        scav_rows.append({
            "coating": r["coating"], "lithiation": r["lithiation"],
            "dE_rxt_meV": mev, "gate_pass": r["gate_pass_100meV"],
            **lt, "reaction": r["reaction"][:160]})
    scav_rows.sort(key=lambda x: -x["scavenged_li"])
    # 게이트는 통과하는데 Li 를 가져가는 것 = 게이트가 못 보는 위험
    blind_spot = [s for s in scav_rows if s["gate_pass"] == "Y"]

    verdict = {
        "property": "cathode_reactivity_verdict",
        "date": "2026-07-28",
        "source_csv": "db/properties/cathode_reactivity_cascade.csv",
        "method": ("닫힌계 pseudo-binary dE_rxt (Richards/Ong 2016 eq 2, "
                   "InterfacialReactivity, norm=True, use_hull_energy=True, MP GGA_GGA+U). "
                   "축은 양극 리튬화 상태(full=LiCoO2 / half=Li0.5CoO2) — Xiao 2019 F4 와 동일 정의."),

        "honesty_header": [
            "⛔ **게이트 통과 수를 성과로 인용하지 말 것.** 아래 gate_discrimination 이 vacuous 판정이면 "
            "'N종이 계면 반응성 게이트를 통과했다'는 서술 자체가 정보가 없다.",
            "⛔ 컷 근처 ±20 meV 순위 주장 금지 — Xiao 100 meV 는 관례컷이고, Sundar 2025 의 "
            "'분해산물 전자전도도 미고려' 비판을 그대로 받는다.",
            "⛔ Xiao 소환값(-339/-493)은 문헌값이다. 우리 값(-322.7/-454.9)과 같은 표에 넣되 "
            "**출처를 반드시 병기**하고 평균/혼합 금지.",
            "⚠ li_scavenging 은 **화학량론 부호**지 속도가 아니다. '열역학적으로 Li 를 가져갈 수 있다'"
            "까지만 말하고 얼마나·얼마나 빨리는 말하지 않는다.",
        ],

        "anchors": {"ours_LPSCl_vs_LCO": HOST_ANCHOR,
                    "xiao2019_summoned": XIAO_ANCHOR,
                    "agreement_ratio": {k: round(abs(HOST_ANCHOR[k]) / abs(XIAO_ANCHOR[k]), 3)
                                        for k in HOST_ANCHOR},
                    "note": "0.92-0.95배 = MP hull 세대 차 감안 시 사실상 논문 재현"},

        "gate_discrimination": {
            "n_pairs": len(R), "n_pass": len(passed), "n_fail": len(failed),
            "n_coatings": len(coatings),
            "n_coatings_failing_any_state": len(coat_fail),
            "failing_coatings": sorted(coat_fail),
            "failing_rows": [{"coating": r["coating"], "lithiation": r["lithiation"],
                              "dE_rxt_meV": fnum(r["dE_rxt_meV_per_atom"])} for r in failed],
            "vacuous": vacuous,
            "vacuous_criterion": ("cascade_screening_funnel.json 의 unique_kill 규약 — "
                                  "G6 가 죽이는 코팅 중 G1–G4 를 통과해 살아 있던 것이 "
                                  "하나도 없으면 완전 중복(G2 와 동종). 임의 비율 문턱 쓰지 않음."),
            "core_survivors_G1_G4": core_survivors,
            "unique_kill_vs_core": unique_kill,
            "verdict": (
                f"{len(passed)}/{len(R)} 쌍 통과, 코팅 단위로는 {len(coatings) - len(coat_fail)}"
                f"/{len(coatings)}종 통과. " +
                ("판정 불가 — cascade_screening_funnel.json 이 없다." if vacuous is None else
                 (f"탈락 {len(coat_fail)}종({', '.join(sorted(coat_fail))})이 **전부 이미 "
                  f"G1–G4 에서 죽어 있다** → unique_kill = 0, **완전 중복 게이트**(G2 와 동종). "
                  "물리는 맞다 — 황화물 SE↔산화물 양극은 큰 구동력, 산화물 코팅↔산화물 양극은 "
                  "거의 0이고, 그게 코팅을 쓰는 이유 자체다. 하지만 우리 47종 안에서는 "
                  "**새로 거르는 것이 없다**. 깔때기에 넣되 vacuous 배지 필수, "
                  "'N종이 계면 반응성을 통과했다'는 서술 금지."
                  if vacuous else
                  f"**unique_kill = {len(unique_kill)}종({', '.join(unique_kill)})** — "
                  f"G1–G4 를 통과한 코어 생존자를 새로 거른다. 유의미한 게이트."))),
        },

        "s1_condition_2": {
            "question": "host LPSCl 보다 계면 반응성이 완화되는 코팅이 있는가",
            "answer": "YES — 전 코팅이 host 보다 완화됨",
            "detail": (f"host {HOST_ANCHOR['full']} meV/atom(만충) 대비 코팅들은 "
                       "-107 ~ 0 구간. 47/47."),
            "caveat": ("⚠ 이 '성공'은 **자명하다**. 비교가 '황화물 vs 산화물 양극' 대 "
                       "'산화물 vs 산화물 양극'이라 화학이 다르다. "
                       "코팅 개념 자체의 타당성을 재현한 것이지 후보 간 변별이 아니다.")
        },

        "lithiation_asymmetry": {
            "host_direction": host_dir,
            "host_values": HOST_ANCHOR,
            "n_like_host_half_worse": len(like_host),
            "n_unlike_host_full_worse": len(unlike_host),
            "unlike_host_examples": sorted(unlike_host, key=lambda a: a["half_minus_full"],
                                           reverse=True)[:12],
            "interpretation": (
                "**구동 화학이 다르다.** host LPSCl 은 탈리튬된 양극이 더 산화적이라 반충에서 나빠진다"
                "(S 산화가 구동). 산화물/불화물 코팅은 반대로 **Li 가 있을 때** 나빠지는 경우가 많다 — "
                "구동력이 **Li 흡수**(Li 함유 삼원상 형성)이기 때문. "
                "→ 두 계를 같은 '반응성' 언어로 묶어 서술하면 기구를 뭉갠다."),
            "all": sorted(asym, key=lambda a: a["full"])
        },

        "li_scavenging": {
            "what": ("반응식 좌변 양극(Co 함유)이 들고 온 Li 와 우변 Co 함유 상에 남은 Li 를 비교. "
                     "차이가 양수면 코팅 쪽 생성물이 Li 를 가져간 것."),
            "why_it_matters": (
                "**Xiao 게이트의 사각지대다.** Al2O3 -> LiAl5O8, WO3 -> Li2WO4, Nb2O5 -> LiNbO3, "
                "MgF2 -> LiF 는 전부 |dE| < 100 meV 로 통과하지만 양극에서 Li 를 빼앗는다. "
                "Al2O3 코팅의 Li inventory 소모는 실험적으로 알려진 현상인데 dE_rxt 는 이를 "
                "'양성'으로 분류한다. 게이트 통과 = 안전이 아니다."),
            "n_rows_with_scavenging": len(scav_rows),
            "n_gate_blind_spot": len(blind_spot),
            "blind_spot_top": blind_spot[:20],
            "all": scav_rows
        },

        "next": [
            "cascade 깔때기에 G6 로 편입 — 단 vacuous 배지 + 'Li 흡수 축은 별개'라는 각주 필수",
            "Li 흡수를 별도 진단축으로 등록(게이트 아님 — 화학량론 부호일 뿐)",
            "NCM 으로 확장 시 재판정 (Ni 계는 산화력이 더 커 결과가 달라질 수 있음)",
            "Nano Convergence 2026, 13, 27 (Li3Sc2(PO4)3, 17233종) 입수 후 대조 — 우리 1위 Sc2O3 와 원소 수렴"
        ]
    }

    OUT.write_text(json.dumps(verdict, ensure_ascii=False, indent=2) + "\n")

    g = verdict["gate_discrimination"]
    print("=" * 74)
    print(f"게이트 변별력: {g['n_pass']}/{g['n_pairs']} 쌍 통과 · "
          f"코팅 {g['n_coatings'] - g['n_coatings_failing_any_state']}/{g['n_coatings']}종 통과")
    print(f"  탈락: {', '.join(g['failing_coatings']) or '(없음)'}")
    print("  → " + ("⚠ VACUOUS (unique_kill=0, 완전 중복)" if g["vacuous"] else f"OK — unique_kill {len(g['unique_kill_vs_core'] or [])}종"))
    print(f"  코어(G1-G4) 생존자와 대조: {g['unique_kill_vs_core']}")
    print("-" * 74)
    a = verdict["lithiation_asymmetry"]
    print(f"리튬화 비대칭: host 와 같은 방향(반충이 더 나쁨) {a['n_like_host_half_worse']}종 · "
          f"반대(만충이 더 나쁨) {a['n_unlike_host_full_worse']}종")
    print("-" * 74)
    s = verdict["li_scavenging"]
    print(f"Li 흡수: {s['n_rows_with_scavenging']}행에서 검출 · "
          f"그중 **게이트를 통과하면서** 흡수 {s['n_gate_blind_spot']}행 (사각지대)")
    for b in s["blind_spot_top"][:10]:
        print(f"    {b['coating']:8s} {b['lithiation']:5s} "
              f"dE={b['dE_rxt_meV']:7.1f}  Li 흡수 {b['scavenged_li']:+.3f}  "
              f"→ {', '.join(b['li_bearing_products_without_Co']) or '-'}")
    print("=" * 74)
    print(f"→ {OUT}")


# ══════════════════════════════════════════════════════════════════════════════════════════════════
# 축 ① NCM 계면 분해 판독 — 카드 db/properties/cascade_axis_ncm_interface_estimand_2026_11_04.json
#   (결정 D-2026-11-04-cascade-axis-ncm-interface · 결과를 회수하기 **전에** 커밋한다 — 카드 §3b · §8 ③)
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --axis_ncm <run_dir> [--out <json>]
#   ⛔ 이 판독기가 못 하는 것:
#     · 계산을 다시 하지 않는다 — gabia 출력 (designs_*.jsonl · host.jsonl · product_gaps.json · manifest.json) 만 읽는다.
#     · MP 갭은 외부 PBE 값 · 순서용 — 값을 고치지 않고 등급만 매긴다. 우리 DFT 띠틈과 섞지 않는다.
#     · 합치는 규칙이 없다 — 순위 · 거르기를 내지 않는다 (카드 §8 ⛔). 표는 종 이름 순이다.
#     · 반응식이 pymatgen 꼴 ('계수 화학식 + …') 이 아니거나 원자 수가 양변에서 안 맞으면 그 설계를 '판독 오류' 로 센다
#       (조용히 버리지 않는다).
#     · 도핑 격자의 초과 에너지는 원래 계산에 없다 (MP 평형 상 혼합) — 이 판독기도 보정하지 않는다 (카드 1c).
# ══════════════════════════════════════════════════════════════════════════════════════════════════
AXIS_CARD = PROP / "cascade_axis_ncm_interface_estimand_2026_11_04.json"
AXIS_DECISION = "D-2026-11-04-cascade-axis-ncm-interface"
AX_ROSTER_SRC = PROP / "cascade_interface_90.jsonl"   # 카드 개정 1 — 대상 91 종의 조성 = 1 단계 계면 표 그대로 (러너와 같은 출처)
AX_PHYS_TOOLS = ("tools/oxidation/interface_reactivity_v2.py", "tools/oxidation/sei_product_gaps.py")
AX = {"wide_eV": 2.0, "metal_eV": 0.1, "frac_metal": 0.01, "frac_wide": 0.90, "frac_und": 0.10,
      "delta_meV": 10.0, "iqr_meV": 10.0, "anchor_lo": 0.5, "anchor_hi": 2.0, "proxy_lo": 0.5, "proxy_hi": 2.0}
#: G5 — 판독기 상수가 카드 본문과 같은지 (카드 문자열에 이 조각이 다 있어야 한다)
AX_CARD_TEXT = ("MP 갭 ≥ 2.0 eV", "0.1 ≤ MP 갭 < 2.0 eV", "MP 갭 < 0.1 eV", "≥ 1 %", "≥ 90 %", "> 10 %",
                "|δ| ≥ 10 meV/atom", "(IQR) 가 10 meV/atom 미만", "0.5–2.0 배", "둘 다 0.5–2.0")
AX_HOST_ELEMS = frozenset({"Li", "P", "S", "Cl", "O"})
AX_TM_U = frozenset({"Co", "Cr", "Fe", "Mn", "Mo", "Ni", "V", "W", "Cu"})
#: ⭐ 사후 민감도 전용 스위치 (2026-11-05 · --sens_plusU_gap) — True 면 +U · Cu 분기를 건너뛰고 **같은 봉인 문턱** (AX wide_eV · metal_eV)
#: 으로 MP 갭 등급을 매긴다. 봉인 판독 (--axis_ncm · --axis_li · --axis_hyd) 은 늘 False 로 돈다 (sens_plusU 가 끝에 되돌린다).
AX_SENS = {"plusU_by_gap": False}
AX_4F = frozenset({"Nd", "Sm", "Gd"})
AX_NONMETAL = frozenset({"H", "B", "C", "N", "O", "F", "Si", "P", "S", "Cl", "Ge", "As", "Se", "Br", "Sb", "Te", "I"})
AX_CATH_TM = {"LNO": "Ni", "LCO": "Co", "NCM": None}
AX_XIAO = {"LCO_full": -339.0, "LCO_half": -493.0}     # 문헌 소환값 — G1b 비율 검사에만 (값을 섞지 않는다)
AX_M6 = {"LCO_full": -322.7, "LCO_half": -454.9}       # 8 월 M6 우리 값 — 차이만 기록 (판정에 안 쓴다)
AX_PAIRS = (("Al2O3", "Al2S3"), ("CaO", "CaS"), ("Ga2O3", "Ga2S3"), ("GeO2", "GeS2"), ("Li2O", "Li2S"),
            ("MgO", "MgS"), ("Na2O", "Na2S"), ("Sb2O5", "Sb2S3"), ("SiO2", "SiS2"), ("SnO2", "SnS2"))
AX_MANIFEST_KEYS = ("mp_db_version_before", "mp_db_version_after", "pymatgen", "mp_api", "thermo_types",
                    "correction_names_sample_Li-Ni-O", "tools_sha16", "repo_head", "lanes")
AX_LETTER = {"wide": "ⓐ", "metallic": "ⓑ", "intermediate": "ⓒ", "undetermined": "ⓓ", "no_reaction": "ⓔ", "na": "㉧",
             "fate_error": "⚠", "unconfirmed": "?"}


def _ax_pf(f):
    """화학식 → {원소: 수} — interface_reactivity_v2.parse_formula (괄호를 편다) 를 그대로 쓴다."""
    od = str(ROOT / "tools" / "oxidation")
    if od not in sys.path:
        sys.path.insert(0, od)
    from interface_reactivity_v2 import parse_formula
    return {k: float(v) for k, v in parse_formula(str(f)).items() if v}


def ax_tracked(formula, cathode_label):
    """추적 원소 — 도핑 조성에는 있고 Li · P · S · Cl · O 에는 없는 원소 · 그 양극의 전이금속은 뺀다 (카드 §2)."""
    tm = AX_CATH_TM.get(str(cathode_label).split("_")[0])
    return sorted(set(_ax_pf(formula)) - AX_HOST_ELEMS - ({tm} if tm else set()))


def ax_fate(rxn, tracked):
    """추적 원소마다 우변 산물로 가는 몫 — ({원소: [(산물, 몫)]}, None) · 문제면 (None, 이유)."""
    if not isinstance(rxn, str) or "->" not in rxn:
        return None, "반응식이 없다"
    lhs, rhs = rxn.split("->", 1)
    try:
        L, R = parse_side(lhs), parse_side(rhs)
        out = {}
        for E in tracked:
            nl = sum(c * _ax_pf(f).get(E, 0.0) for c, f in L)
            parts = [(f, c * _ax_pf(f).get(E, 0.0)) for c, f in R]
            parts = [(f, x) for f, x in parts if x > 0]
            nr = sum(x for _, x in parts)
            if nl <= 0 or nr <= 0 or abs(nr - nl) > 0.01 * nl:
                return None, f"{E} 원자 수가 양변에서 안 맞는다 (좌 {nl:.4g} · 우 {nr:.4g})"
            out[E] = [(f, x / nr) for f, x in sorted(parts, key=lambda t: -t[1])]
        return out, None
    except (ValueError, TypeError) as e:
        return None, f"반응식을 못 읽는다 ({type(e).__name__})"


def ax_product_class(f, gaps):
    """산물 MP 갭 등급 (카드 §2 R2_산물_등급) — (등급, 근거). 등급 = wide · narrow · metallic · undetermined."""
    el = _ax_pf(f)
    if not el:
        return "undetermined", "화학식을 못 읽는다"
    if len(el) == 1 and next(iter(el)) not in AX_NONMETAL:
        return "metallic", "원소 금속"
    if set(el) & AX_TM_U and not AX_SENS["plusU_by_gap"]:
        return "undetermined", "+U 전이금속 · Cu 포함 (자성 · +U 의존 · 금속 선언 아님)"
    g = gaps.get(f) if isinstance(gaps, dict) else None
    gap = g.get("band_gap_MP_eV") if isinstance(g, dict) else None
    if isinstance(gap, bool) or not isinstance(gap, (int, float)) or not math.isfinite(gap):
        return "undetermined", "MP 갭 없음"
    if set(el) & AX_4F:
        return ("wide", f"4f 하한 {gap:g} ≥ {AX['wide_eV']}") if gap >= AX["wide_eV"] else ("undetermined", f"4f 하한 {gap:g} < {AX['wide_eV']}")
    if gap < AX["metal_eV"]:
        return "metallic", f"MP 갭 {gap:g} < {AX['metal_eV']}"
    if gap < AX["wide_eV"]:
        return "narrow", f"MP 갭 {gap:g}"
    return "wide", f"MP 갭 {gap:g}"


def ax_design_class(row, tracked, gaps, classify=None, extra_classes=()):
    """한 행 (설계 × 양극 상태) → (등급, 세부). 우선순위 ⓑ 금속성 > ⓐ 넓은 갭 > ⓓ 미판정 > ⓒ 중간 · ⓔ 끝점 · ㉧ 추적 원소 없음.
    classify = 산물 등급 함수 (기본 ax_product_class · 축 ③ 은 li_product_class — 음이온 없는 금속간 = 금속성).
    extra_classes = 산물 등급 이름을 더한다 (묶음 2 '휘발' — 그 몫은 넓은 갭 · 금속성 · 미판정 어디에도 안 들어가 우선순위 셈에서 빠진다).
    기본 () 이면 몫 사전 · 판정이 묶음 1 판과 같다 (봉인 판독 재현이 본다)."""
    if not tracked:
        return "na", {}
    ep = row.get("min_kink_at_endpoint")
    if ep is True:
        return "no_reaction", {"endpoint_basis": row.get("endpoint_basis")}
    fate, why = ax_fate(row.get("reaction"), tracked)
    if fate is None:
        return "fate_error", {"why": why}
    det, raw = {}, []
    for E, parts in fate.items():
        sh = {"wide": 0.0, "narrow": 0.0, "metallic": 0.0, "undetermined": 0.0, **{k: 0.0 for k in extra_classes}}
        prods = []
        for f, x in parts:
            c, w = (classify or ax_product_class)(f, gaps)
            sh[c] += x
            prods.append({"product": f, "share": round(x, 4), "class": c, "basis": w})
        raw.append(sh)
        det[E] = {"shares": {k: round(v, 4) for k, v in sh.items()}, "products": prods}
    if any(s["metallic"] >= AX["frac_metal"] for s in raw):
        cls = "metallic"
    elif all(s["wide"] >= AX["frac_wide"] for s in raw):
        cls = "wide"
    elif any(s["undetermined"] > AX["frac_und"] for s in raw):
        cls = "undetermined"
    else:
        cls = "intermediate"
    if ep is None:
        det["⚠_endpoint_unseen"] = "끝점 판정이 기록에 없다 (None = 못 봤다)"
    return cls, det


def ax_load(run_dir):
    """gabia 출력 폴더 → 행 · 갭 · manifest. 못 읽은 줄은 problems 에 남긴다 (조용히 버리지 않는다)."""
    d, out = Path(run_dir), {"problems": []}
    for k in ("designs_lno", "designs_lco", "host"):
        p = d / f"{k}.jsonl"
        if not p.is_file():
            out[k] = None
            continue
        rows = []
        for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not ln.strip():
                continue
            try:
                r = json.loads(ln)
                if not isinstance(r, dict):
                    raise ValueError("행이 객체가 아니다")
                rows.append(r)
            except ValueError as e:
                out["problems"].append(f"{k}.jsonl {i} 번째 줄을 못 읽는다 ({type(e).__name__})")
        out[k] = rows
    for k, nm in (("gaps", "product_gaps.json"), ("manifest", "manifest.json")):
        p = d / nm
        try:
            out[k] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
        except ValueError as e:
            out[k] = None
            out["problems"].append(f"{nm} 를 못 읽는다 ({type(e).__name__})")
    return out


def ax_index(rows):
    ix = {}
    for r in rows or []:
        ix.setdefault((r.get("species"), r.get("cathode")), []).append(r)
    return ix


def _ax_ok(r):
    """정상 닫힌계 행인가 — 오류 · 건너뜀 없음 · 유한한 dE · 반응식 · mode closed_0V."""
    v = r.get("dE_eV_per_atom") if isinstance(r, dict) else None
    return (isinstance(r, dict) and "error" not in r and "skipped" not in r and isinstance(v, (int, float))
            and not isinstance(v, bool) and math.isfinite(v) and isinstance(r.get("reaction"), str) and r.get("mode") == "closed_0V")


def _ax_one(ix, key):
    rs = ix.get(key) or []
    return rs[0] if len(rs) == 1 and _ax_ok(rs[0]) else None


def ax_roster(src=None):
    """카드 §1b 대상 91 — **1 단계 계면 표 (cascade_interface_90.jsonl) 의 조성 그대로** · {종: 조성} (카드 개정 1 · 러너와 같은 출처).
    ⛔ champion_formulas 를 지금 CSV 에 다시 돌리지 않는다 — 9 종이 다른 조성 (세 라벨 중 '먼저 나온 행' 이 바뀜) · As2S3 없음 (2026-11-04 실측)."""
    f = {}
    for ln in Path(src or AX_ROSTER_SRC).read_text(encoding="utf-8").splitlines():
        if not ln.strip():
            continue
        r = json.loads(ln)
        if r.get("cathode") in ("LCO", "LNO", "LMO") and r.get("formula"):
            if f.setdefault(r["species"], r["formula"]) != r["formula"]:
                raise ValueError(f"{r['species']}: 양극마다 조성이 다르다")
    return f


def _ax_decision():
    """(decision_state, card) — 결정 원장에서."""
    d = json.loads((ROOT / "db" / "governance" / "decisions.json").read_text(encoding="utf-8"))
    x = [y for y in d["decisions"] if y.get("id") == AXIS_DECISION]
    return (x[0].get("decision_state"), x[0].get("card")) if x else (None, None)


def ax_gates(L, expected, card_text, decision_state, decision_card):
    """G1 · G1b · G2 · G3 · G5 · G6 + 결정 (카드 §4). G4 는 δ 를 낸 뒤 ax_readout 이 잰다."""
    G = {"decision": {"ok": decision_state == "active" and decision_card == "db/properties/" + AXIS_CARD.name,
                      "state": decision_state, "card": decision_card}}
    man = L.get("manifest") if isinstance(L.get("manifest"), dict) else {}
    miss = [k for k in AX_MANIFEST_KEYS if man.get(k) in (None, "", [], {})]
    ts = man.get("tools_sha16")
    if not (isinstance(ts, dict) and len(ts) >= 3 and all(isinstance(v, str) and v for v in ts.values())):
        miss.append("tools_sha16 (도구 셋)")
    invs = man.get("invocations") if isinstance(man.get("invocations"), list) and man.get("invocations") else [man]
    phys = {t: {(x.get("tools_sha16") or {}).get(t) for x in invs if isinstance(x, dict)} for t in AX_PHYS_TOOLS}
    drift = [t for t, v in phys.items() if len(v) != 1 or None in v]
    if drift:
        miss.append(f"물리 도구 sha 가 실행마다 다르거나 없다 ({drift})")
    G["G1"] = {"ok": not miss and not L["problems"], "missing": miss, "load_problems": L["problems"][:10],
               "n_invocations": len(invs)}
    vb, va = man.get("mp_db_version_before"), man.get("mp_db_version_after")
    G["G3"] = {"ok": man.get("same_mp_version") is True and vb not in (None, "") and vb == va, "before": vb, "after": va}
    ixl, ixh = ax_index(L.get("designs_lno")), ax_index(L.get("host"))
    prob = [f"{nm} 없음" for nm, k in (("designs_lno.jsonl", "designs_lno"), ("host.jsonl", "host")) if L.get(k) is None]
    for sp in expected:
        for st in ("LNO_full", "LNO_half"):
            rs = ixl.get((sp, st)) or []
            if len(rs) != 1 or not _ax_ok(rs[0]):
                prob.append(f"{sp} × {st}: 행 {len(rs)} 개 · 정상 {sum(1 for r in rs if _ax_ok(r))}")
            elif rs[0].get("formula") != expected[sp]:
                prob.append(f"{sp} × {st}: 조성 {rs[0].get('formula')} ≠ 카드 대상 {expected[sp]}")
    extra = sorted({k[0] for k in ixl} - set(expected))
    if extra:
        prob.append(f"카드에 없는 종 {extra[:5]}")
    for st in ("LNO_full", "LNO_half"):
        if _ax_one(ixh, ("HOST", st)) is None:
            prob.append(f"HOST × {st}: 정상 행 하나가 아니다")
    G["G2"] = {"ok": not prob, "n_problems": len(prob), "problems": prob[:20], "n_expected": len(expected)}
    hf, hh = _ax_one(ixh, ("HOST", "LCO_full")), _ax_one(ixh, ("HOST", "LCO_half"))
    g1b = {"ok": False}
    if hf and hh:
        f_, h_ = hf["dE_eV_per_atom"] * 1000.0, hh["dE_eV_per_atom"] * 1000.0
        rf, rh = f_ / AX_XIAO["LCO_full"], h_ / AX_XIAO["LCO_half"]
        g1b = {"ok": bool(f_ < 0 and h_ < 0 and AX["anchor_lo"] <= rf <= AX["anchor_hi"]
                          and AX["anchor_lo"] <= rh <= AX["anchor_hi"] and h_ < f_),
               "host_LCO_meV": {"full": round(f_, 2), "half": round(h_, 2)},
               "ratio_to_Xiao": {"full": round(rf, 3), "half": round(rh, 3)}, "half_more_exothermic": h_ < f_,
               "diff_vs_M6_meV_기록만": {"full": round(f_ - AX_M6["LCO_full"], 2), "half": round(h_ - AX_M6["LCO_half"], 2)}}
    else:
        g1b["why"] = "호스트 × LCO 만충 · 반충 정상 행이 없다"
    G["G1b"] = g1b
    miss5 = [t for t in AX_CARD_TEXT if t not in (card_text or "")]
    G["G5"] = {"ok": not miss5, "missing_in_card": miss5,
               "card_sha256": hashlib.sha256((card_text or "").encode("utf-8")).hexdigest()}
    rat = {}
    for s_ in ("full", "half"):
        n_, l_ = _ax_one(ixh, ("HOST", f"NCM_{s_}")), _ax_one(ixh, ("HOST", f"LNO_{s_}"))
        rat[s_] = (round(n_["dE_eV_per_atom"] / l_["dE_eV_per_atom"], 4)
                   if n_ and l_ and l_["dE_eV_per_atom"] != 0 else None)
    ok6 = all(v is not None and AX["proxy_lo"] <= v <= AX["proxy_hi"] for v in rat.values())
    G["G6"] = {"ok": ok6, "ratio_NCM_over_LNO": rat, "label": "NCM 대리 (LiNiO₂)" if ok6 else "LiNiO₂ 계면"}
    return G


def ax_readout(run_dir, expected=None, card_text=None, decision=None):
    """카드 §2 · §4 대로 판독 — 막는 게이트 (결정 · G1 · G1b · G2 · G3 · G5) 가 하나라도 불통과면 표를 내지 않는다."""
    L = ax_load(run_dir)
    if expected is None:
        expected = ax_roster()
    if card_text is None:
        card_text = AXIS_CARD.read_text(encoding="utf-8")
    if decision is None:
        decision = _ax_decision()
    G = ax_gates(L, expected, card_text, *decision)
    blocking = [k for k in ("decision", "G1", "G1b", "G2", "G3", "G5") if not G[k]["ok"]]
    res = {"card": "db/properties/" + AXIS_CARD.name, "decision": AXIS_DECISION, "run_dir": str(run_dir), "constants": AX,
           "gates": G, "blocking": blocking, "label": G["G6"]["label"],
           "⛔": "상대값 · 등급만 — 순위 · 거르기는 합치는 규칙 비준 뒤 (카드 §8) · MP 갭은 외부 PBE 값 (순서용)"}
    if blocking:
        res["⛔_표_없음"] = f"막는 게이트 불통과 {blocking} — 표를 내지 않는다 (카드 §4)"
        return res
    ixl, ixc, ixh = ax_index(L["designs_lno"]), ax_index(L.get("designs_lco")), ax_index(L["host"])
    host = {st: r["dE_eV_per_atom"] * 1000.0 for st in ("LNO_full", "LNO_half", "LCO_full", "LCO_half")
            for r in [_ax_one(ixh, ("HOST", st))] if r}
    gaps = (L.get("gaps") or {}).get("gaps") or {}
    rows = []
    for sp in sorted(expected):
        r_lf, r_lh = ixl[(sp, "LNO_full")][0], ixl[(sp, "LNO_half")][0]
        formula = r_lh.get("formula")
        trk_l, trk_c = ax_tracked(formula, "LNO"), ax_tracked(formula, "LCO")
        d_lf = r_lf["dE_eV_per_atom"] * 1000.0 - host["LNO_full"]
        d_lh = r_lh["dE_eV_per_atom"] * 1000.0 - host["LNO_half"]
        cls_l, det_l = ax_design_class(r_lh, trk_l, gaps)
        rc = _ax_one(ixc, (sp, "LCO_half"))
        if rc is not None and "LCO_half" in host:
            d_ch = rc["dE_eV_per_atom"] * 1000.0 - host["LCO_half"]
            cls_c, det_c = ax_design_class(rc, trk_c, gaps)
        else:
            d_ch, cls_c, det_c = None, "unconfirmed", {}
        if cls_c == "unconfirmed" or "na" in (cls_l, cls_c):
            r4 = None
        else:
            r4 = bool(cls_c != cls_l or (abs(d_lh) >= AX["delta_meV"] and abs(d_ch) >= AX["delta_meV"] and (d_lh > 0) != (d_ch > 0)))
        rows.append({"species": sp, "formula": formula, "tracked_LNO": trk_l,
                     "delta_LNO_full_meV": round(d_lf, 2), "delta_LNO_half_meV": round(d_lh, 2),
                     "differs_from_host": abs(d_lh) >= AX["delta_meV"],
                     "class_LNO_half": cls_l, "letter_LNO_half": AX_LETTER[cls_l], "fate_LNO_half": det_l,
                     "endpoint_LNO_half": r_lh.get("min_kink_at_endpoint"), "reaction_LNO_half": r_lh.get("reaction"),
                     "delta_LCO_half_meV": None if d_ch is None else round(d_ch, 2), "class_LCO_half": cls_c,
                     "fate_LCO_half": det_c, "R4_cathode_dependent": r4})
    ds = [r["delta_LNO_half_meV"] for r in rows]
    if len(ds) >= 4:
        q1, _, q3 = statistics.quantiles(ds, n=4, method="inclusive")
        g4 = {"q1_meV": round(q1, 2), "q3_meV": round(q3, 2), "iqr_meV": round(q3 - q1, 2), "discriminates": (q3 - q1) >= AX["iqr_meV"]}
    else:
        g4 = {"iqr_meV": None, "discriminates": False, "why": "설계가 4 개 미만"}
    g4.update({"n": len(ds), "method": "statistics.quantiles(n=4, method='inclusive')",
               "use": "R1 을 합치는 규칙에 넣을 수 있다" if g4["discriminates"] else "R1 은 이 축에서 갈리지 않는다 — 합치는 규칙에 넣지 않고 R2 만 남긴다"})
    G["G4"] = g4
    by = {r["species"]: r for r in rows}
    pairs = []
    for o, s_ in AX_PAIRS:
        if o in by and s_ in by:
            dd = by[o]["delta_LNO_half_meV"] - by[s_]["delta_LNO_half_meV"]
            co, cs = by[o]["class_LNO_half"], by[s_]["class_LNO_half"]
            pairs.append({"oxide": o, "sulfide": s_, "delta_O_minus_S_meV": round(dd, 2), "class_O": co, "class_S": cs,
                          "differs": bool(abs(dd) >= AX["delta_meV"] or co != cs)})
        else:
            pairs.append({"oxide": o, "sulfide": s_, "missing": True})
    cnt = {}
    for r in rows:
        cnt[r["class_LNO_half"]] = cnt.get(r["class_LNO_half"], 0) + 1
    res.update({"rows": rows, "pairs_R5": pairs,
                "summary": {"n_designs": len(rows), "class_LNO_half": cnt,
                            "n_differs_from_host": sum(r["differs_from_host"] for r in rows),
                            "n_R4_flag": sum(1 for r in rows if r["R4_cathode_dependent"]),
                            "n_pairs_differ": sum(1 for p_ in pairs if p_.get("differs"))}})
    return res


def ax_write_csv(res, path):
    """Origin 용 CSV — 열 이름을 명시한다 (상대값 · 등급만)."""
    cols = ["species", "formula", "tracked_LNO", "delta_LNO_full_meV", "delta_LNO_half_meV", "differs_from_host",
            "class_LNO_half", "delta_LCO_half_meV", "class_LCO_half", "R4_cathode_dependent"]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("# cascade 축 ① NCM 계면 (카드 " + res["card"] + ") — δ = 설계 − 호스트 [meV/atom · MP 닫힌계 · 상대값만] · "
                 "등급 = 도펀트 행방 MP 갭 등급 · 라벨 " + res["label"] + "\n")
        w = csv.writer(fh)
        w.writerow(cols)
        for r in res["rows"]:
            w.writerow(["/".join(r[c]) if isinstance(r[c], list) else ("" if r[c] is None else r[c]) for c in cols])


def ax_main(argv):
    i = argv.index("--axis_ncm")
    run_dir = argv[i + 1] if i + 1 < len(argv) else None
    if not run_dir:
        print("⛔ --axis_ncm <run_dir>")
        return 2
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else \
        PROP / f"cascade_axis_ncm_readout_{datetime.date.today().strftime('%Y_%m_%d')}.json"
    res = ax_readout(run_dir)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k in ("decision", "G1", "G1b", "G2", "G3", "G5", "G6", "G4"):
        g = res["gates"].get(k)
        if g is not None:
            print(f"  {k:8s} {'⭕' if g.get('ok', g.get('discriminates')) else '⛔'}  "
                  + json.dumps({x: y for x, y in g.items() if x not in ("problems", "load_problems")}, ensure_ascii=False)[:160])
    if res["blocking"]:
        print(f"⛔ 막는 게이트 불통과 {res['blocking']} — 표 없음 → {out}")
        return 2
    ax_write_csv(res, out.with_name(out.stem + "_designs.csv"))
    sm = res["summary"]
    print(f"라벨 {res['label']} · 설계 {sm['n_designs']} · 등급 (LNO 반충) {sm['class_LNO_half']} · "
          f"호스트와 다름 {sm['n_differs_from_host']} · 양극 의존 {sm['n_R4_flag']} · 짝 다름 {sm['n_pairs_differ']}/{len(AX_PAIRS)}")
    print(f"→ {out} · {out.with_name(out.stem + '_designs.csv')}")
    return 0


def ax_selftest():
    """축 ① 판독기 — 양성 하나 + 음성 경로 (막는 게이트마다 · 등급 문턱 경계 · 끝점 · 원자 수 불일치 · 대리 점검 · R4 · R5)."""
    import tempfile
    ok_all, n = True, [0, 0]
    def chk(c, msg):
        nonlocal ok_all
        n[0 if c else 1] += 1
        ok_all &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    card = AXIS_CARD.read_text(encoding="utf-8")
    EXP = ["Ag2O", "Al2O3", "Al2S3", "CoO", "Cu2O", "GeO2", "Li2O", "Li2S", "NdF3", "NiO", "SiO2"]
    FORM = {"Ag2O": "Li22Ag2P4S19Cl4O", "Al2O3": "Li21AlP4S19Cl4O", "Al2S3": "Li21AlP4S20Cl4", "CoO": "Li22CoP4S19Cl4O",
            "Cu2O": "Li22Cu2P4S19Cl4O", "GeO2": "Li20GeP4S18Cl4O2", "Li2O": "Li24P4S19Cl4O", "Li2S": "Li24P4S20Cl4",
            "NdF3": "Li21NdP4S20Cl3F", "NiO": "Li22NiP4S19Cl4O", "SiO2": "Li20SiP4S18Cl4O2"}
    # 반충 LNO 반응식 — 도펀트 산물만 의미가 있다 (나머지 산물은 같은 꼴)
    RXN = {"Ag2O": "0.5 Li0.5NiO2 + 0.1 Li22Ag2P4S19Cl4O -> 0.0985 Ag2S + 0.003 Ag + 0.3 NiS2 + 0.4 Li3PO4",
           "Al2O3": "0.5 Li0.5NiO2 + 0.1 Li21AlP4S19Cl4O -> 0.1 LiAlO2 + 0.3 NiS2",
           "Al2S3": "0.5 Li0.5NiO2 + 0.1 Li21AlP4S20Cl4 -> 0.1 LiAlS2 + 0.3 NiS2",
           "CoO": "0.5 Li0.5NiO2 + 0.1 Li22CoP4S19Cl4O -> 0.1 CoS2 + 0.3 NiS2",
           "Cu2O": "0.5 Li0.5NiO2 + 0.1 Li22Cu2P4S19Cl4O -> 0.2 Cu + 0.3 NiS2",
           "GeO2": "0.5 Li0.5NiO2 + 0.1 Li20GeP4S18Cl4O2 -> 0.3 Li4GeO4 + 0.3 NiS2",          # Ge 0.1 → 0.3 (원자 수 불일치)
           "Li2O": "0.5 Li0.5NiO2 + 0.1 Li24P4S19Cl4O -> 0.3 NiS2 + 0.4 Li3PO4",
           "Li2S": "0.5 Li0.5NiO2 + 0.1 Li24P4S20Cl4 -> 0.3 NiS2 + 0.4 Li3PO4",
           "NdF3": "0.5 Li0.5NiO2 + 0.1 Li21NdP4S20Cl3F -> 0.1 NdPO4 + 0.1 LiF + 0.3 NiS2",
           "NiO": "0.5 Li0.5NiO2 + 0.1 Li22NiP4S19Cl4O -> 0.4 NiS2",
           "SiO2": "Li20SiP4S18Cl4O2 -> Li20SiP4S18Cl4O2"}
    DE = {"Ag2O": -0.420, "Al2O3": -0.380, "Al2S3": -0.385, "CoO": -0.430, "Cu2O": -0.395, "GeO2": -0.360,
          "Li2O": -0.402, "Li2S": -0.398, "NdF3": -0.415, "NiO": -0.390, "SiO2": 0.0}
    GAPS = {"Ag2S": {"band_gap_MP_eV": 2.5}, "LiAlO2": {"band_gap_MP_eV": 5.0}, "LiAlS2": {"band_gap_MP_eV": 1.5},
            "Li4GeO4": {"band_gap_MP_eV": 4.0}, "NdPO4": {"band_gap_MP_eV": 1.5}, "LiF": {"band_gap_MP_eV": 8.7},
            "Li3PO4": {"band_gap_MP_eV": 5.9}, "NiS2": {"band_gap_MP_eV": 0.0}, "CoS2": {"band_gap_MP_eV": 0.0}}
    MAN = {"mp_db_version_before": "2025.09.25", "mp_db_version_after": "2025.09.25", "same_mp_version": True,
           "invocations": [{"tools_sha16": {AX_PHYS_TOOLS[0]: "1" * 16, AX_PHYS_TOOLS[1]: "2" * 16}},
                           {"tools_sha16": {AX_PHYS_TOOLS[0]: "1" * 16, AX_PHYS_TOOLS[1]: "2" * 16}}],
           "pymatgen": "2025.6.14", "mp_api": "0.45.7", "thermo_types": ["GGA_GGA+U"],
           "correction_names_sample_Li-Ni-O": ["MP2020 anion correction (oxide)"],
           "tools_sha16": {"a": "1" * 16, "b": "2" * 16, "c": "3" * 16}, "repo_head": "f" * 40,
           "lanes": {"designs_lno": {"rc": 0}}}
    HOST = {"LNO_full": -0.300, "LNO_half": -0.400, "LCO_full": -0.320, "LCO_half": -0.455, "NCM_full": -0.310, "NCM_half": -0.420}
    def row(sp, st, de, rxn, **k):
        r = {"species": sp, "formula": FORM.get(sp, "Li6PS5Cl"), "cathode": st, "mode": "closed_0V", "dE_eV_per_atom": de,
             "reaction": rxn, "min_kink_at_endpoint": rxn.split("->")[0].strip() == rxn.split("->")[1].strip()}
        r.update(k)
        return r
    def build(td, mut=None):
        d = Path(td)
        D = {"lno": [], "lco": [], "host": []}
        for sp in EXP:
            D["lno"].append(row(sp, "LNO_full", DE[sp] + 0.1, RXN[sp]))
            D["lno"].append(row(sp, "LNO_half", DE[sp], RXN[sp]))
            rx_c = RXN[sp].replace("Li0.5NiO2", "Li0.5CoO2")
            de_c = DE[sp] - 0.055
            if sp == "Al2O3":                    # R4 — 같은 등급 · δ 부호 반대 (둘 다 |δ| ≥ 10)
                de_c = HOST["LCO_half"] - 0.020
            if sp == "Al2S3":                    # R4 — 등급이 다르다 (LCO 에서는 넓은 갭)
                rx_c = rx_c.replace("LiAlS2", "LiAlO2")
            D["lco"].append(row(sp, "LCO_half", de_c, rx_c))
        for st, v in HOST.items():
            D["host"].append(row("HOST", st, v, "0.5 X + 0.5 Y -> 0.5 Z"))
        G_ = {"gaps": dict(GAPS)}
        M_ = dict(MAN)
        if mut:
            mut(D, G_, M_)
        for k, nm in (("lno", "designs_lno"), ("lco", "designs_lco"), ("host", "host")):
            (d / f"{nm}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D[k]), encoding="utf-8")
        (d / "product_gaps.json").write_text(json.dumps(G_), encoding="utf-8")
        (d / "manifest.json").write_text(json.dumps(M_), encoding="utf-8")
        return d
    def run(mut=None, card_text=card, decision=("active", "db/properties/" + AXIS_CARD.name), post=None):
        with tempfile.TemporaryDirectory() as td:
            d = build(td, mut)
            if post:
                post(d)
            return ax_readout(d, expected={k: FORM[k] for k in EXP}, card_text=card_text, decision=decision)
    r0 = run()
    by = {x["species"]: x for x in r0.get("rows", [])}
    want = {"Ag2O": "metallic", "Al2O3": "wide", "Al2S3": "intermediate", "CoO": "undetermined", "Cu2O": "metallic",
            "GeO2": "fate_error", "Li2O": "na", "Li2S": "na", "NdF3": "undetermined", "NiO": "na", "SiO2": "no_reaction"}
    got = {k: v["class_LNO_half"] for k, v in by.items()}
    chk(not r0["blocking"] and got == want,
        f"양성: 막는 게이트 통과 · 등급 (Ag 1.5 % 금속 → ⓑ · LiAlO2 → ⓐ · LiAlS2 1.5 eV → ⓒ · CoS2 → ⓓ · Cu → ⓑ · Ge 원자 수 불일치 → 판독 오류 · "
        f"Li2O/Li2S/NiO → ㉧ · NdPO4 4f 하한 1.5 → ⓓ · 끝점 → ⓔ) ({ {k: (got.get(k), v) for k, v in want.items() if got.get(k) != v} })")
    chk(by["Al2O3"]["delta_LNO_half_meV"] == 20.0 and by["SiO2"]["delta_LNO_half_meV"] == 400.0 and by["Li2O"]["differs_from_host"] is False
        and by["Ag2O"]["differs_from_host"] is True and r0["summary"]["n_differs_from_host"] == sum(abs(DE[s] * 1000 + 400) >= 10 for s in EXP),
        "δ = 설계 − 호스트 (반충 LNO · meV/atom) · |δ| ≥ 10 일 때만 '다르다' (Li2O 2 → 같다 · Ag2O 20 → 다르다 · 끝점 SiO2 = 0 − 호스트)")
    fa = by["Ag2O"]["fate_LNO_half"]["Ag"]
    chk(abs(fa["shares"]["metallic"] - 0.015) < 1e-4 and abs(fa["shares"]["wide"] - 0.985) < 1e-4,
        f"도펀트 행방 = 계수 × 산물 속 원자 수의 몫 (Ag: Ag2S {fa['shares']['wide']} · Ag {fa['shares']['metallic']})")
    chk(by["Al2O3"]["R4_cathode_dependent"] is True and by["Al2S3"]["R4_cathode_dependent"] is True
        and by["Ag2O"]["R4_cathode_dependent"] is False and by["NiO"]["R4_cathode_dependent"] is None
        and by["CoO"]["R4_cathode_dependent"] is None,
        "R4: 등급이 다르거나 (Al2S3) 둘 다 |δ| ≥ 10 인데 부호가 반대 (Al2O3) 면 양극 의존 · 같으면 아님 · 한쪽이 ㉧ 이면 비교 안 함")
    pr = {(p_["oxide"], p_["sulfide"]): p_ for p_ in r0["pairs_R5"]}
    chk(pr[("Al2O3", "Al2S3")]["differs"] is True and pr[("Li2O", "Li2S")]["differs"] is False
        and pr[("CaO", "CaS")].get("missing") is True,
        "R5: Al 짝은 |δ_O − δ_S| 5 < 10 이어도 등급이 달라 '다르다' · Li 짝은 |δ_O − δ_S| 4 < 10 · 등급 같음 → '같다' · 없는 짝은 missing")
    chk(r0["gates"]["G6"]["label"] == "NCM 대리 (LiNiO₂)" and r0["gates"]["G4"]["discriminates"] is True
        and r0["gates"]["G1b"]["ok"] and r0["gates"]["G1b"]["ratio_to_Xiao"]["full"] == round(-320 / -339, 3),
        "G6 비 1.03 · 1.05 → 'NCM 대리' · G4 IQR ≥ 10 → R1 사용 가능 · G1b 비율 = 호스트 / Xiao")
    # 음성 — 막는 게이트
    def drop(k):
        return lambda D, G_, M_: M_.pop(k)
    neg = {
        "manifest_no_head": (run(drop("repo_head")), "G1"),
        "manifest_tools_two": (run(lambda D, G_, M_: M_.update(tools_sha16={"a": "1", "b": "2"})), "G1"),
        "mp_version_moved": (run(lambda D, G_, M_: M_.update(mp_db_version_after="2026.01.01")), "G3"),
        "mp_same_flag_false": (run(lambda D, G_, M_: M_.update(same_mp_version=False)), "G3"),
        "anchor_positive": (run(lambda D, G_, M_: D["host"].__setitem__(2, row("HOST", "LCO_full", 0.01, "x -> y"))), "G1b"),
        "anchor_ratio": (run(lambda D, G_, M_: D["host"].__setitem__(2, row("HOST", "LCO_full", -0.15, "x -> y"))), "G1b"),   # 비 0.44 · 순서는 맞음
        "anchor_order": (run(lambda D, G_, M_: D["host"].__setitem__(3, row("HOST", "LCO_half", -0.300, "x -> y"))), "G1b"),
        "row_missing": (run(lambda D, G_, M_: D["lno"].pop(3)), "G2"),
        "row_error": (run(lambda D, G_, M_: D["lno"].__setitem__(3, {**D["lno"][3], "error": "x"})), "G2"),
        "row_dup": (run(lambda D, G_, M_: D["lno"].append(dict(D["lno"][3]))), "G2"),
        "row_open_mode": (run(lambda D, G_, M_: D["lno"].__setitem__(3, {**D["lno"][3], "mode": "grand_potential"})), "G2"),
        "row_extra_species": (run(lambda D, G_, M_: D["lno"].append(row("ZrO2", "LNO_half", -0.4, "a -> b"))), "G2"),
        "host_lno_missing": (run(lambda D, G_, M_: D["host"].pop(1)), "G2"),
        "row_other_formula": (run(lambda D, G_, M_: D["lno"].__setitem__(3, {**D["lno"][3], "formula": "Li20AlP4S19Cl4O"})), "G2"),
        "phys_tool_drift": (run(lambda D, G_, M_: M_.update(invocations=[{"tools_sha16": {AX_PHYS_TOOLS[0]: "a", AX_PHYS_TOOLS[1]: "b"}},
                                                                        {"tools_sha16": {AX_PHYS_TOOLS[0]: "c", AX_PHYS_TOOLS[1]: "b"}}])), "G1"),
        "jsonl_garbled": (run(post=lambda d: open(d / "designs_lno.jsonl", "a").write("{\"species\": \x00\n")), "G1"),
        "decision_proposed": (run(decision=("proposed", "db/properties/" + AXIS_CARD.name)), "decision"),
        "decision_other_card": (run(decision=("active", "db/properties/other.json")), "decision"),
        "card_threshold_changed": (run(card_text=card.replace("MP 갭 ≥ 2.0 eV", "MP 갭 ≥ 2.5 eV")), "G5"),
    }
    bad = {k: v[0]["blocking"] for k, v in neg.items() if v[1] not in v[0]["blocking"] or "rows" in v[0]}
    chk(not bad, f"⛔음성: 막는 게이트마다 깨면 표를 안 낸다 — manifest 필드 · 도구 sha · MP 판 이동 · 앵커 부호 · 비율 · 순서 · "
                 f"행 빠짐 · 오류 행 · 중복 · 열린계 행 · 카드 밖 종 · 호스트 행 · 다른 조성 · 실행 사이 물리 도구 바뀜 · 깨진 줄 · 결정 proposed · "
                 f"다른 카드 · 카드 문턱 변경 ({bad})")
    ro = ax_roster()
    chk(len(ro) == 91 and ro.get("As2S3") == "As2Cl4Li28P2S20" and ro.get("LiCl") == "Cl5Li24P4S19",
        f"대상 = 카드 §1b · 개정 1 의 91 종 = 1 단계 계면 표의 조성 그대로 (As2S3 · LiCl = Cl5Li24P4S19 — 지금 CSV 를 다시 뽑으면 "
        f"호스트와 같은 조성이 나오는 종) — {len(ro)} 종")
    with tempfile.TemporaryDirectory() as tdr:
        pr_ = Path(tdr) / "r.jsonl"
        pr_.write_text(json.dumps({"species": "X", "cathode": "LNO", "formula": "A"}) + "\n"
                       + json.dumps({"species": "X", "cathode": "LCO", "formula": "B"}) + "\n", encoding="utf-8")
        try:
            ax_roster(pr_); bad_r = False
        except ValueError:
            bad_r = True
    chk(bad_r, "⛔음성: 같은 종의 조성이 양극마다 다르면 대상 표를 만들지 않는다")
    # 음성 — 판정 쪽
    r_iqr = run(lambda D, G_, M_: [x.update(dE_eV_per_atom=-0.401) for x in D["lno"] if x["cathode"] == "LNO_half"])
    chk(r_iqr["gates"]["G4"]["discriminates"] is False and "갈리지 않는다" in r_iqr["gates"]["G4"]["use"],
        "⛔음성 G4: δ 가 다 1 meV/atom 안이면 IQR < 10 → 'R1 은 이 축에서 갈리지 않는다' 선언")
    r_g6 = run(lambda D, G_, M_: D["host"].__setitem__(5, row("HOST", "NCM_half", -1.2, "x -> y")))
    r_g6b = run(lambda D, G_, M_: D["host"].pop(5))
    chk(r_g6["gates"]["G6"]["label"] == "LiNiO₂ 계면" and r_g6b["gates"]["G6"]["label"] == "LiNiO₂ 계면" and not r_g6["blocking"],
        "⛔음성 G6: NCM / LNO 비 3 · NCM 행 없음 → 'LiNiO₂ 계면' 으로만 (막지는 않는다)")
    r_b = run(lambda D, G_, M_: [x.update(reaction="0.5 Li0.5NiO2 + 0.1 Li22Ag2P4S19Cl4O -> 0.0992 Ag2S + 0.0016 Ag + 0.3 NiS2")
                                 for x in D["lno"] if x["species"] == "Ag2O" and x["cathode"] == "LNO_half"])
    r_c = run(lambda D, G_, M_: [x.update(reaction="0.5 Li0.5NiO2 + 0.1 Li22Ag2P4S19Cl4O -> 0.0981 Ag2S + 0.0038 Ag + 0.3 NiS2")
                                 for x in D["lno"] if x["species"] == "Ag2O" and x["cathode"] == "LNO_half"])
    cb = {x["species"]: x for x in r_b["rows"]}["Ag2O"]
    cc = {x["species"]: x for x in r_c["rows"]}["Ag2O"]
    chk(cb["class_LNO_half"] == "wide" and cc["class_LNO_half"] == "metallic",
        f"⛔음성 문턱 경계: 금속성 몫 0.8 % → ⓐ (≥ 90 % 넓은 갭) · 1.9 % → ⓑ ({cb['fate_LNO_half']['Ag']['shares']} · {cc['fate_LNO_half']['Ag']['shares']})")
    r_w = run(lambda D, G_, M_: [x.update(reaction="0.5 Li0.5NiO2 + 0.1 Li21AlP4S19Cl4O -> 0.088 LiAlO2 + 0.012 LiAlS2 + 0.3 NiS2")
                                 for x in D["lno"] if x["species"] == "Al2O3" and x["cathode"] == "LNO_half"])
    r_m = run(lambda D, G_, M_: G_["gaps"].pop("LiAlO2"))
    cw = {x["species"]: x for x in r_w["rows"]}["Al2O3"]["class_LNO_half"]
    cm = {x["species"]: x for x in r_m["rows"]}["Al2O3"]["class_LNO_half"]
    chk(cw == "intermediate" and cm == "undetermined",
        f"⛔음성: 넓은 갭 88 % → ⓐ 아님 (ⓒ) · 갭을 못 찾은 산물 → 미판정 ({cw} · {cm})")
    r_g0 = run(lambda D, G_, M_: G_["gaps"].update(LiAlS2={"band_gap_MP_eV": 0.05}))
    r_g1 = run(lambda D, G_, M_: G_["gaps"].update(LiAlS2={"band_gap_MP_eV": 0.1}))
    c0 = {x["species"]: x for x in r_g0["rows"]}["Al2S3"]["class_LNO_half"]
    c1 = {x["species"]: x for x in r_g1["rows"]}["Al2S3"]["class_LNO_half"]
    chk(c0 == "metallic" and c1 == "intermediate",
        f"⛔음성 문턱 경계: TM 없는 산물 MP 갭 0.05 eV → 금속성 (ⓑ) · 0.1 eV → 좁은 갭 (ⓒ) ({c0} · {c1})")
    r_nd = run(lambda D, G_, M_: G_["gaps"].update(NdPO4={"band_gap_MP_eV": 2.4}))
    chk({x["species"]: x for x in r_nd["rows"]}["NdF3"]["class_LNO_half"] == "wide",
        "4f 하한 ≥ 2.0 이면 넓은 갭 (NdPO4 2.4 → F · Nd 둘 다 넓은 갭 → ⓐ)")
    print(f"axis_ncm selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all else 1


# ══════════════════════════════════════════════════════════════════════════════════════════════════
# 축 ② 가수분해 판독 — 카드 db/properties/cascade_axis_hydrolysis_estimand_2026_11_04.json (결정 D-2026-11-04-cascade-axis-hydrolysis)
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --axis_hyd <run_dir> [--out <json>] [--ncm <축 ① 판독 json>]
#   + 합치는 규칙 (D-2026-11-04-cascade-axes-combination-rule) R1 · R2 · R3 · R4 — 축 ① 판독과 합쳐 선택 집합 (또는 표시만)
#   ⛔ 못 하는 것: 계산을 다시 하지 않는다 · H₂S 를 '발생량' 으로 바꾸지 않는다 · Zhu 2020 대조는 기록만 (판정 · 게이트 아님) ·
#     합치는 규칙에 새 숫자를 넣지 않는다 (축 카드에 봉인된 표시 · 방향만).
# ══════════════════════════════════════════════════════════════════════════════════════════════════
HYD_CARD = PROP / "cascade_axis_hydrolysis_estimand_2026_11_04.json"
HYD_DECISION = "D-2026-11-04-cascade-axis-hydrolysis"
NCM_READOUT = PROP / "cascade_axis_ncm_readout_2026_11_04.json"
ZHU_CSV = PROP / "zhu2020_si_hydrolysis_energies.csv"
HY = {"delta_meV": 10.0, "iqr_meV": 10.0, "df_flag": 0.10, "pair_df": 0.10, "rho_overlap": 0.8}
HY_CARD_TEXT = ("|δ_hyd| ≥ 10 meV/atom", "IQR < 10", "Δf ≥ +0.10", "|ρ| ≥ 0.8", "δ_hyd ≤ −10 meV/atom", "|f_O − f_S| ≥ 0.10")


def _norm_comp(c):
    t = sum(c.values())
    return {k: v / t for k, v in c.items()} if t > 0 else {}


def hy_h2s_share(row, formula):
    """조성의 S 중 H₂S 로 가는 몫 f — (f | None, 문제 | None). 끝점 (반응 없음) 이면 0.
    좌변의 설계 항 = 조성 비율이 formula 와 같은 항 (없으면 판독 오류) · 우변 H₂S = 조성이 정확히 {H: 2, S: 1} 인 항."""
    if row.get("min_kink_at_endpoint") is True:
        return 0.0, None
    rxn = row.get("reaction")
    if not isinstance(rxn, str) or "->" not in rxn:
        return None, "반응식이 없다"
    try:
        lhs, rhs = rxn.split("->", 1)
        want = _norm_comp(_ax_pf(formula))
        L = [(c, f, _ax_pf(f)) for c, f in parse_side(lhs)]
        hit = [(c, comp) for c, f, comp in L if comp and all(abs(_norm_comp(comp).get(k, 0.0) - want.get(k, 0.0)) <= 1e-6
                                                           for k in set(want) | set(comp))]
        if len(hit) != 1 or not hit[0][1].get("S"):
            return None, "좌변에서 설계 항을 하나로 못 찾는다"
        c_se, comp_se = hit[0]
        n_s = c_se * comp_se["S"]
        n_h2s = sum(c for c, f in parse_side(rhs) if _ax_pf(f) == {"H": 2.0, "S": 1.0})
        return n_h2s / n_s, None
    except (ValueError, TypeError) as e:
        return None, f"반응식을 못 읽는다 ({type(e).__name__})"


def _spearman(xs, ys):
    """Spearman ρ (평균 순위 · 동률 처리) — 표본 3 미만이면 None."""
    if len(xs) < 3:
        return None
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
                j += 1
            for k in range(i, j + 1):
                r[o[k]] = (i + j) / 2.0 + 1.0
            i = j + 1
        return r
    rx, ry = rk(xs), rk(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else None


def _hy_decision():
    d = json.loads((ROOT / "db" / "governance" / "decisions.json").read_text(encoding="utf-8"))
    x = [y for y in d["decisions"] if y.get("id") == HYD_DECISION]
    return (x[0].get("decision_state"), x[0].get("card")) if x else (None, None)


def hy_gates(L, expected, card_text, decision_state, decision_card):
    """결정 · G1 · G1b · G2 · G3 · G5 (축 ② 카드 §4) — G4 · G7 은 hy_readout 이 δ 를 낸 뒤 잰다."""
    G = {"decision": {"ok": decision_state == "active" and decision_card == "db/properties/" + HYD_CARD.name,
                      "state": decision_state, "card": decision_card}}
    man = L.get("manifest") if isinstance(L.get("manifest"), dict) else {}
    miss = [k for k in AX_MANIFEST_KEYS if man.get(k) in (None, "", [], {})]
    invs = man.get("invocations") if isinstance(man.get("invocations"), list) and man.get("invocations") else [man]
    for t in AX_PHYS_TOOLS:
        v = {(x.get("tools_sha16") or {}).get(t) for x in invs if isinstance(x, dict)}
        if len(v) != 1 or None in v:
            miss.append(f"물리 도구 sha 가 실행마다 다르거나 없다 ({t})")
    G["G1"] = {"ok": not miss and not L["problems"], "missing": miss, "load_problems": L["problems"][:10]}
    vb, va = man.get("mp_db_version_before"), man.get("mp_db_version_after")
    G["G3"] = {"ok": man.get("same_mp_version") is True and vb not in (None, "") and vb == va, "before": vb, "after": va}
    ixd, ixh = ax_index(L.get("designs_hyd")), ax_index(L.get("host_hyd"))
    prob = [f"{nm} 없음" for nm, k in (("designs_hyd.jsonl", "designs_hyd"), ("host_hyd.jsonl", "host_hyd")) if L.get(k) is None]
    for sp in expected:
        rs = ixd.get((sp, "H2O")) or []
        if len(rs) != 1 or not _ax_ok(rs[0]):
            prob.append(f"{sp} × H2O: 행 {len(rs)} 개 · 정상 {sum(1 for r in rs if _ax_ok(r))}")
        elif rs[0].get("formula") != expected[sp]:
            prob.append(f"{sp} × H2O: 조성 {rs[0].get('formula')} ≠ 카드 대상 {expected[sp]}")
    extra = sorted({k[0] for k in ixd} - set(expected))
    if extra:
        prob.append(f"카드에 없는 종 {extra[:5]}")
    h = _ax_one(ixh, ("HOST", "H2O"))
    if h is None:
        prob.append("HOST × H2O: 정상 행 하나가 아니다")
    G["G2"] = {"ok": not prob, "n_problems": len(prob), "problems": prob[:20], "n_expected": len(expected)}
    g1b = {"ok": False, "why": "호스트 × H2O 정상 행이 없다"}
    if h is not None:
        fh, why = hy_h2s_share(h, h.get("formula") or "Li6PS5Cl")
        g1b = {"ok": bool(h["dE_eV_per_atom"] < 0 and fh is not None and fh > 0),
               "host_dE_negative": h["dE_eV_per_atom"] < 0, "host_H2S_share": None if fh is None else round(fh, 4),
               "host_reaction": h.get("reaction"), **({"why": why} if why else {})}
    G["G1b"] = g1b
    miss5 = [t for t in HY_CARD_TEXT if t not in (card_text or "")]
    G["G5"] = {"ok": not miss5, "missing_in_card": miss5, "card_sha256": hashlib.sha256((card_text or "").encode("utf-8")).hexdigest()}
    return G


def _zhu_dg():
    """Zhu 2020 SI — 화합물 → dG_hyd (eV/H₂O · 발표값 · + = 수분 안정). 기록만."""
    if not ZHU_CSV.is_file():
        return {}
    out = {}
    rows = [ln for ln in ZHU_CSV.read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    for r in csv.DictReader(rows):
        try:
            out.setdefault(r["compound"], float(r["dG_hyd_eV_per_H2O_as_published"]))
        except (KeyError, ValueError):
            continue
    return out


def hy_readout(run_dir, expected=None, card_text=None, decision=None, ncm=None):
    """카드 §2 · §4 대로 판독 — 막는 게이트 (결정 · G1 · G1b · G2 · G3 · G5) 가 하나라도 불통과면 표를 내지 않는다."""
    L = ax_load(run_dir)
    for k in ("designs_hyd", "host_hyd"):           # ax_load 는 축 ① 이름만 읽는다 — 축 ② 파일을 더 읽는다
        p = Path(run_dir) / f"{k}.jsonl"
        rows = []
        if p.is_file():
            for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
                if not ln.strip():
                    continue
                try:
                    r = json.loads(ln)
                    if not isinstance(r, dict):
                        raise ValueError
                    rows.append(r)
                except ValueError as e:
                    L["problems"].append(f"{k}.jsonl {i} 번째 줄을 못 읽는다 ({type(e).__name__})")
            L[k] = rows
        else:
            L[k] = None
    expected = ax_roster() if expected is None else expected
    card_text = HYD_CARD.read_text(encoding="utf-8") if card_text is None else card_text
    decision = _hy_decision() if decision is None else decision
    G = hy_gates(L, expected, card_text, *decision)
    blocking = [k for k in ("decision", "G1", "G1b", "G2", "G3", "G5") if not G[k]["ok"]]
    res = {"card": "db/properties/" + HYD_CARD.name, "decision": HYD_DECISION, "run_dir": str(run_dir), "constants": HY,
           "gates": G, "blocking": blocking,
           "⛔": "상대값만 — 순위 · 거르기는 합치는 규칙대로 (R3 · R4) · H₂S 몫은 발생량이 아니다 · Lee 2024 · Zhu 2020 과 섞지 않는다"}
    if blocking:
        res["⛔_표_없음"] = f"막는 게이트 불통과 {blocking} — 표를 내지 않는다 (카드 §4)"
        return res
    ixd, ixh = ax_index(L["designs_hyd"]), ax_index(L["host_hyd"])
    h = _ax_one(ixh, ("HOST", "H2O"))
    e_h = h["dE_eV_per_atom"] * 1000.0
    f_h = G["G1b"]["host_H2S_share"]
    rows = []
    for sp in sorted(expected):
        r = ixd[(sp, "H2O")][0]
        d_ = r["dE_eV_per_atom"] * 1000.0 - e_h
        f_, why = hy_h2s_share(r, expected[sp])
        df_ = None if f_ is None else f_ - f_h
        rows.append({"species": sp, "formula": expected[sp], "delta_hyd_meV": round(d_, 2), "differs_from_host": abs(d_) >= HY["delta_meV"],
                     "H2S_share": None if f_ is None else round(f_, 4), "dH2S_share": None if df_ is None else round(df_, 4),
                     "endpoint": r.get("min_kink_at_endpoint"), "reaction": r.get("reaction"),
                     "F1_hyd": d_ <= -HY["delta_meV"], "F2_H2S": bool(df_ is not None and df_ >= HY["df_flag"]),
                     "unknown": f_ is None, **({"why": why} if why else {})})
    ds = [x["delta_hyd_meV"] for x in rows]
    q1, _, q3 = statistics.quantiles(ds, n=4, method="inclusive")
    G["G4"] = {"q1_meV": round(q1, 2), "q3_meV": round(q3, 2), "iqr_meV": round(q3 - q1, 2), "discriminates": (q3 - q1) >= HY["iqr_meV"],
               "method": "statistics.quantiles(n=4, method='inclusive')"}
    nc = ncm if ncm is not None else (json.loads(NCM_READOUT.read_text(encoding="utf-8")) if NCM_READOUT.is_file() else None)
    nd = {x["species"]: x for x in (nc or {}).get("rows", [])}
    common = [x["species"] for x in rows if x["species"] in nd]
    rho = _spearman([nd[s_]["delta_LNO_half_meV"] for s_ in common], [x["delta_hyd_meV"] for x in rows if x["species"] in nd])
    G["G7"] = {"rho_spearman": None if rho is None else round(rho, 4), "n": len(common),
               "overlap": None if rho is None else abs(rho) >= HY["rho_overlap"],
               "use": ("판정 불가 (축 ① 판독 없음)" if rho is None else
                       "겹침 — Pareto 에는 축 ① δ 만 · 축 ② 는 위험 표시로만" if abs(rho) >= HY["rho_overlap"] else
                       "안 겹침 — 두 축 다 Pareto 에 넣는다 (G4 통과 축만)")}
    by = {x["species"]: x for x in rows}
    pairs = []
    for o, s_ in AX_PAIRS:
        a, b = by.get(o), by.get(s_)
        if not (a and b):
            pairs.append({"oxide": o, "sulfide": s_, "missing": True}); continue
        dd = a["delta_hyd_meV"] - b["delta_hyd_meV"]
        dfp = None if (a["H2S_share"] is None or b["H2S_share"] is None) else a["H2S_share"] - b["H2S_share"]
        pairs.append({"oxide": o, "sulfide": s_, "delta_O_minus_S_meV": round(dd, 2),
                      "f_O_minus_S": None if dfp is None else round(dfp, 4),
                      "differs": bool(abs(dd) >= HY["delta_meV"] or (dfp is not None and abs(dfp) >= HY["pair_df"]))})
    zd = _zhu_dg()
    zz = [(x["delta_hyd_meV"], zd[x["species"]]) for x in rows if x["species"] in zd]
    res.update({"rows": rows, "pairs_R5": pairs,
                "R6_zhu_기록만": {"n": len(zz), "rho_spearman": (None if len(zz) < 3 else round(_spearman([a for a, _ in zz], [b for _, b in zz]), 4)),
                                 "⛔": "다른 양 (이진 황화물 ΔG · 기체 분압) — 판정 · 게이트에 안 쓴다"},
                "summary": {"n_designs": len(rows), "n_differs_from_host": sum(x["differs_from_host"] for x in rows),
                            "n_F1_hyd": sum(x["F1_hyd"] for x in rows), "n_F2_H2S": sum(x["F2_H2S"] for x in rows),
                            "n_unknown": sum(x["unknown"] for x in rows), "host_H2S_share": f_h,
                            "n_pairs_differ": sum(1 for p_ in pairs if p_.get("differs"))}})
    return res


def ax_combine(ncm, hyd, li=None):
    """합치는 규칙 (D-2026-11-04-cascade-axes-combination-rule) — 새 숫자 없음.
    R1 위험 표시 (축 ① F1 금속성 · F2 δ ≤ −10 · 축 ② F1_hyd · F2_H2S) 가 하나라도 있으면 선택 집합에서 뺀다 (표에는 남긴다).
    R3 연속 축 = G4 통과 축 (축 ② 는 G7 겹침이면 빼고 표시로만) · 둘 이상이면 Pareto 비지배 집합 (모두 '클수록 좋다') · R4 하나면 표시만.
    반환 {"axes_in_pareto", "selection" | None, "rows"}."""
    if ncm.get("blocking") or hyd.get("blocking"):
        return {"⛔": "막는 게이트 불통과 축이 있다 — 합치지 않는다", "selection": None}
    if li is not None and li.get("blocking"):              # 축 ③ (2026-11-04 · D-2026-11-04-cascade-axis-li-anode)
        return {"⛔": "막는 게이트 불통과 축이 있다 (축 ③) — 합치지 않는다", "selection": None}
    nd = {x["species"]: x for x in ncm["rows"]}
    hd = {x["species"]: x for x in hyd["rows"]}
    ld = {x["species"]: x for x in li["rows"]} if li is not None else None
    sp = sorted(set(nd) & set(hd))
    if ld is not None:
        sp = sorted(set(sp) & set(ld))
    axes = []
    if ncm["gates"].get("G4", {}).get("discriminates"):
        axes.append(("delta_NCM_LNO_half_meV", lambda s_: nd[s_]["delta_LNO_half_meV"]))
    g7 = hyd["gates"].get("G7", {})
    if hyd["gates"].get("G4", {}).get("discriminates") and g7.get("overlap") is False:
        axes.append(("delta_hyd_meV", lambda s_: hd[s_]["delta_hyd_meV"]))
    if ld is not None:
        g7l = li["gates"].get("G7", {})
        if li["gates"].get("G4", {}).get("discriminates") and g7l.get("overlap") is False:     # 축 ③ 카드 G4 · G7
            axes.append(("delta_Li_meV", lambda s_: ld[s_]["delta_Li_meV"]))
    rows = []
    for s_ in sp:
        fl = [f for f, c in (("축①F1_금속성", nd[s_]["class_LNO_half"] == "metallic"),
                             ("축①F2_반응증가", nd[s_]["delta_LNO_half_meV"] <= -AX["delta_meV"]),
                             ("축②F1_가수분해증가", hd[s_]["F1_hyd"]), ("축②F2_H2S증가", hd[s_]["F2_H2S"])) if c]
        unk = [u for u, c in (("축①R2", nd[s_]["class_LNO_half"] in ("undetermined", "na")), ("축②H2S", hd[s_]["unknown"])) if c]
        if ld is not None:                                   # 축 ③ 위험 표시 · 모름 (카드 합치는_규칙_연결 — 세 축 표시를 모두 쓴다)
            fl += [f for f, c in (("축③F1_Li금속성", ld[s_]["F1_Li"]), ("축③F2_Li반응증가", ld[s_]["F2_Li"])) if c]
            unk += ["축③R2"] if ld[s_]["unknown"] else []
        rows.append({"species": s_, "flags": fl, "unknown": unk, **{a: f(s_) for a, f in axes}})
    out = {"axes_in_pareto": [a for a, _ in axes], "n_designs": len(rows), "n_flagged": sum(1 for r in rows if r["flags"])}
    if len(axes) < 2:
        out.update({"selection": None, "rule": "R4 — 연속 축이 하나 이하라 표시만 (고르지 않는다)", "rows": rows})
        return out
    cand = [r for r in rows if not r["flags"]]
    keys = [a for a, _ in axes]
    def dominated(r):
        return any(all(o[k] >= r[k] for k in keys) and any(o[k] > r[k] for k in keys) for o in cand if o is not r)
    sel = sorted(r["species"] for r in cand if not dominated(r))
    for r in rows:
        r["pareto"] = r["species"] in sel
    out.update({"selection": sel, "rule": "R3 — 표시 없는 설계의 Pareto 비지배 집합 (가중치 없음 · 순위 없음)", "rows": rows})
    return out


def hy_main(argv):
    i = argv.index("--axis_hyd")
    run_dir = argv[i + 1] if i + 1 < len(argv) else None
    if not run_dir:
        print("⛔ --axis_hyd <run_dir>")
        return 2
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else \
        PROP / f"cascade_axis_hyd_readout_{datetime.date.today().strftime('%Y_%m_%d')}.json"
    ncm_p = Path(argv[argv.index("--ncm") + 1]) if "--ncm" in argv else NCM_READOUT
    ncm = json.loads(ncm_p.read_text(encoding="utf-8")) if ncm_p.is_file() else None
    res = hy_readout(run_dir, ncm=ncm)
    if not res["blocking"] and ncm is not None:
        res["combination"] = ax_combine(ncm, res)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k in ("decision", "G1", "G1b", "G2", "G3", "G5", "G4", "G7"):
        g = res["gates"].get(k)
        if g is not None:
            print(f"  {k:8s} {'⭕' if g.get('ok', g.get('discriminates', g.get('overlap') is False)) else '⛔'}  "
                  + json.dumps({x: y for x, y in g.items() if x not in ("problems", "load_problems", "host_reaction")}, ensure_ascii=False)[:160])
    if res["blocking"]:
        print(f"⛔ 막는 게이트 불통과 {res['blocking']} — 표 없음 → {out}")
        return 2
    sm = res["summary"]
    with open(out.with_name(out.stem + "_designs.csv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("# cascade 축 ② 가수분해 (카드 " + res["card"] + ") — δ_hyd = 설계 − 호스트 [meV/atom · MP 닫힌계 · 상대값] · "
                 "H2S_share = 조성의 S 중 H₂S 로 가는 몫 (발생량 아님)\n")
        w = csv.writer(fh)
        cols = ["species", "formula", "delta_hyd_meV", "differs_from_host", "H2S_share", "dH2S_share", "F1_hyd", "F2_H2S", "unknown"]
        w.writerow(cols)
        for r in res["rows"]:
            w.writerow(["" if r.get(c) is None else r.get(c) for c in cols])
    cmb = res.get("combination") or {}
    print(f"설계 {sm['n_designs']} · 호스트와 다름 {sm['n_differs_from_host']} · F1_hyd {sm['n_F1_hyd']} · F2_H2S {sm['n_F2_H2S']} · "
          f"모름 {sm['n_unknown']} · 호스트 H₂S 몫 {sm['host_H2S_share']} · 짝 다름 {sm['n_pairs_differ']}/{len(AX_PAIRS)}")
    print(f"합치는 규칙: {cmb.get('rule')} · Pareto 축 {cmb.get('axes_in_pareto')} · 표시 {cmb.get('n_flagged')} · "
          f"선택 {None if cmb.get('selection') is None else len(cmb['selection'])}")
    print(f"→ {out}")
    return 0


def hy_selftest():
    """축 ② 판독기 + 합치는 규칙 — 양성 · 음성 경로."""
    import tempfile
    ok_all, n = True, [0, 0]
    def chk(c, msg):
        nonlocal ok_all
        n[0 if c else 1] += 1
        ok_all &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    card = HYD_CARD.read_text(encoding="utf-8")
    FORM = {"Al2O3": "Li21AlP4S19Cl4O", "Al2S3": "Li21AlP4S20Cl4", "Li2O": "Li24P4S19Cl4O", "Li2S": "Li24P4S20Cl4",
            "SnO2": "Li22SnP4S19Cl4O2", "SnS2": "Li22SnP4S21Cl4", "Ag2O": "Li22Ag2P4S19Cl4O"}
    # 반응식 — 설계 항 계수 c · S 원자 수 × 몫 f 로 H₂S 계수를 맞춘다
    def rx(sp, c, f, extra="0.2 LiOH + 0.01 LiHS"):      # LiHS = H–S 산물이지만 H₂S 가 아니다 (세지 않는다)
        S = _ax_pf(FORM[sp])["S"]
        return f"{c} {FORM[sp]} + 1.0 H2O -> {round(c * S * f, 6)} H2S + {extra}"
    F_ = {"Al2O3": 0.40, "Al2S3": 0.52, "Li2O": 0.42, "Li2S": 0.40, "SnO2": 0.25, "SnS2": 0.38, "Ag2O": 0.40}
    DE = {"Al2O3": -0.300, "Al2S3": -0.340, "Li2O": -0.305, "Li2S": -0.310, "SnO2": -0.280, "SnS2": -0.282, "Ag2O": -0.312}
    HOST = {"dE": -0.310, "f": 0.40}
    MAN = {"mp_db_version_before": "2026.09.28", "mp_db_version_after": "2026.09.28", "same_mp_version": True, "pymatgen": "x",
           "mp_api": "y", "thermo_types": ["GGA_GGA+U"], "correction_names_sample_Li-Ni-O": ["c"],
           "tools_sha16": {"a": "1", "b": "2", "c": "3"}, "repo_head": "f" * 40, "lanes": {"x": 1},
           "invocations": [{"tools_sha16": {AX_PHYS_TOOLS[0]: "1", AX_PHYS_TOOLS[1]: "2"}}]}
    def row(sp, de, rxn, form=None, **k):
        r = {"species": sp, "formula": form or FORM.get(sp, "Li6PS5Cl"), "cathode": "H2O", "mode": "closed_0V",
             "dE_eV_per_atom": de, "reaction": rxn, "min_kink_at_endpoint": False}
        r.update(k)
        return r
    def build(td, mut=None):
        d = Path(td)
        D = {"des": [row(sp, DE[sp], rx(sp, 0.05, F_[sp])) for sp in FORM],
             "host": [row("HOST", HOST["dE"], f"0.2 Li6PS5Cl + 1.0 H2O -> {0.2 * 5 * HOST['f']} H2S + 0.1 Li3PO4", form="Li6PS5Cl")]}
        M_ = json.loads(json.dumps(MAN))
        if mut:
            mut(D, M_)
        (d / "designs_hyd.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D["des"]), encoding="utf-8")
        (d / "host_hyd.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D["host"]), encoding="utf-8")
        (d / "manifest.json").write_text(json.dumps(M_), encoding="utf-8")
        return d
    NCM = {"blocking": [], "gates": {"G4": {"discriminates": True}},
           "rows": [{"species": sp, "delta_LNO_half_meV": v, "class_LNO_half": c} for sp, v, c in
                    (("Al2O3", 2.1, "wide"), ("Al2S3", -71.9, "wide"), ("Li2O", 11.4, "na"), ("Li2S", 0.0, "na"),
                     ("SnO2", 49.9, "intermediate"), ("SnS2", 27.2, "wide"), ("Ag2O", 30.0, "metallic"))]}
    def run(mut=None, card_text=card, decision=("active", "db/properties/" + HYD_CARD.name), ncm=NCM):
        with tempfile.TemporaryDirectory() as td:
            return hy_readout(build(td, mut), expected=dict(FORM), card_text=card_text, decision=decision, ncm=ncm)
    r0 = run()
    by = {x["species"]: x for x in r0.get("rows", [])}
    chk(not r0["blocking"] and abs(by["Al2S3"]["delta_hyd_meV"] - (-30.0)) < 1e-6 and abs(by["SnO2"]["delta_hyd_meV"] - 30.0) < 1e-6
        and abs(by["Al2S3"]["H2S_share"] - 0.52) < 1e-4 and abs(by["Al2S3"]["dH2S_share"] - 0.12) < 1e-4
        and r0["gates"]["G1b"]["host_H2S_share"] == 0.4,
        f"양성: 게이트 통과 · δ_hyd = 설계 − 호스트 · H₂S 몫 = H₂S 계수 / (설계 항 계수 × S 수) ({ {k: (v['delta_hyd_meV'], v['H2S_share']) for k, v in by.items()} })")
    chk(by["Al2S3"]["F1_hyd"] and by["Al2S3"]["F2_H2S"] and not by["Al2O3"]["F1_hyd"] and not by["SnO2"]["F2_H2S"],
        "위험 표시: δ_hyd ≤ −10 → F1_hyd (Al2S3 −30) · Δf ≥ +0.10 → F2_H2S (Al2S3 +0.12) · 나머지는 표시 없음")
    pr = {(p_["oxide"], p_["sulfide"]): p_ for p_ in r0["pairs_R5"]}
    chk(pr[("Al2O3", "Al2S3")]["differs"] and pr[("Li2O", "Li2S")]["differs"] is False and pr[("SnO2", "SnS2")]["differs"]
        and pr[("CaO", "CaS")].get("missing"),
        "R5: Al 짝 (δ 차 30) · Sn 짝 (δ 차 2 이지만 f 차 0.13) 다름 · Li 짝 (δ 차 5 · f 차 0.02) 같음 · 없는 짝 missing")
    ncm_rank = {x["species"]: x["delta_LNO_half_meV"] for x in NCM["rows"]}
    r_ov = run(lambda D, M_: [x.update(dE_eV_per_atom=HOST["dE"] + ncm_rank[x["species"]] / 1000.0 / 3.0) for x in D["des"]])
    chk(r_ov["gates"]["G7"]["overlap"] is True and abs(r_ov["gates"]["G7"]["rho_spearman"] - 1.0) < 1e-9,
        f"⛔음성 G7: δ_hyd 순서가 축 ① 과 같으면 ρ = 1 → 겹침 ({r_ov['gates']['G7']})")
    neg = {
        "host_positive": (run(lambda D, M_: D["host"].__setitem__(0, {**D["host"][0], "dE_eV_per_atom": 0.01})), "G1b"),
        "host_no_H2S": (run(lambda D, M_: D["host"].__setitem__(0, {**D["host"][0], "reaction": "0.2 Li6PS5Cl + 1.0 H2O -> 0.1 Li3PO4 + 0.2 LiOH"})), "G1b"),
        "row_missing": (run(lambda D, M_: D["des"].pop(0)), "G2"),
        "row_other_formula": (run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "formula": "Li20AlP4S19Cl4O"})), "G2"),
        "row_open_mode": (run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "mode": "grand_potential"})), "G2"),
        "host_missing": (run(lambda D, M_: D["host"].pop(0)), "G2"),
        "mp_moved": (run(lambda D, M_: M_.update(mp_db_version_after="2027.01.01")), "G3"),
        "manifest_head": (run(lambda D, M_: M_.pop("repo_head")), "G1"),
        "tool_drift": (run(lambda D, M_: M_["invocations"].append({"tools_sha16": {AX_PHYS_TOOLS[0]: "9", AX_PHYS_TOOLS[1]: "2"}})), "G1"),
        "decision_proposed": (run(decision=("proposed", "db/properties/" + HYD_CARD.name)), "decision"),
        "card_changed": (run(card_text=card.replace("Δf ≥ +0.10", "Δf ≥ +0.20")), "G5"),
    }
    bad = {k: v[0]["blocking"] for k, v in neg.items() if v[1] not in v[0]["blocking"] or "rows" in v[0]}
    chk(not bad, f"⛔음성: 막는 게이트마다 깨면 표를 안 낸다 — 호스트 반응 양수 · 호스트 H₂S 없음 · 행 빠짐 · 다른 조성 · 열린계 행 · MP 판 이동 · "
                 f"manifest · 도구 바뀜 · 결정 proposed · 카드 문턱 변경 ({bad})")
    r_term = run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "reaction": "1.0 H2O + 0.05 Li20AlP4S19Cl4O -> 0.3 H2S"}))
    cu = {x["species"]: x for x in r_term["rows"]}["Al2O3"]
    chk(cu["unknown"] and cu["H2S_share"] is None and not r_term["blocking"],
        "⛔음성: 좌변에 대상 조성 항이 없으면 H₂S 몫 = 모름 (판독 오류 · 0 으로 안 그린다)")
    r_ep = run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "min_kink_at_endpoint": True, "dE_eV_per_atom": 0.0,
                                                      "reaction": "Li21AlP4S19Cl4O -> Li21AlP4S19Cl4O"}))
    ce = {x["species"]: x for x in r_ep["rows"]}["Al2O3"]
    chk(ce["H2S_share"] == 0.0 and abs(ce["delta_hyd_meV"] - 310.0) < 1e-6, "끝점 (반응 없음) → H₂S 몫 0 · δ = 0 − 호스트")
    chk(r0["gates"]["G7"]["overlap"] is not None and r0["gates"]["G7"]["n"] == 7, f"G7: 축 ① 과 Spearman ρ 를 공통 7 종에서 ({r0['gates']['G7']})")
    # 합치는 규칙
    cmb = ax_combine(NCM, r0)
    chk(set(cmb["axes_in_pareto"]) == ({"delta_NCM_LNO_half_meV", "delta_hyd_meV"} if r0["gates"]["G7"]["overlap"] is False else {"delta_NCM_LNO_half_meV"}),
        f"합치는 규칙 R3: G4 통과 · 안 겹친 축만 Pareto 에 ({cmb['axes_in_pareto']} · G7 {r0['gates']['G7']['rho_spearman']})")
    syn = {"blocking": [], "gates": {"G4": {"discriminates": True}, "G7": {"overlap": False}},
           "rows": [{"species": sp, "delta_hyd_meV": v, "F1_hyd": f1, "F2_H2S": False, "unknown": False} for sp, v, f1 in
                    (("Al2O3", 5.0, False), ("Al2S3", -30.0, True), ("Li2O", 20.0, False), ("Li2S", 0.0, False),
                     ("SnO2", 30.0, False), ("SnS2", 1.0, False), ("Ag2O", 40.0, False))]}
    c2 = ax_combine(NCM, syn)
    chk(c2["selection"] == ["SnO2"] and "Ag2O" not in c2["selection"] and "Al2S3" not in c2["selection"]
        and {r["species"]: r["flags"] for r in c2["rows"]}["Ag2O"] == ["축①F1_금속성"],
        f"합치는 규칙: 위험 표시 (Ag2O 금속성 · Al2S3 반응 · 가수분해 증가) 는 빼고 · 남은 것의 Pareto 비지배 = SnO2 하나 ({c2['selection']})")
    c3 = ax_combine({**NCM, "gates": {"G4": {"discriminates": False}}}, syn)
    c4 = ax_combine(NCM, {**syn, "gates": {"G4": {"discriminates": True}, "G7": {"overlap": True}}})
    chk(c3["selection"] is None and c4["selection"] is None and "R4" in c3["rule"] and c4["axes_in_pareto"] == ["delta_NCM_LNO_half_meV"],
        "⛔음성 합치는 규칙: 축 ① G4 불통과 · 축 ② 겹침 → 연속 축 하나 → R4 (표시만 · 고르지 않음)")
    print(f"axis_hyd selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all else 1



# ══════════════════════════════════════════════════════════════════════════════════════════════════
# 축 ③ Li 금속 음극 판독 — 카드 db/properties/cascade_axis_li_anode_estimand_2026_11_04.json (결정 D-2026-11-04-cascade-axis-li-anode)
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --axis_li <run_dir> [--out <json>] [--ncm <축 ① 판독 json>] [--hyd <축 ② 판독 json>]
#   + 합치는 규칙 (ax_combine · 세 축 위험 표시 · G4 를 넘고 G7 안 겹친 연속 축만 Pareto)
#   ⛔ 이 판독기가 못 하는 것:
#     · 계산을 다시 하지 않는다 — designs_li.jsonl · host_li.jsonl · product_gaps.json · manifest.json 만 읽는다.
#     · '음이온 없는 금속간 (Li–M 합금 포함)' 의 음이온 = 축 ① 판독기의 비금속 · 준금속 목록 AX_NONMETAL (Si · Ge · As · Sb · Te 포함) —
#       그 원소가 든 Li 화합물 (Li3Sb · Li15Si4 …) 은 합금 규칙이 아니라 MP 갭으로 등급을 매긴다 (카드에 목록이 없어 판독기가 정했다 · 회수 전 커밋).
#     · 완전 환원 끝점 산물 (R3) 은 행에 kink 기록 ('kinks' · 러너 --record_kinks) 이 있을 때만 · 기록만 — 등급 · 게이트에 안 쓴다.
#     · 축 ② 와의 ρ 는 기록만 (축 ② 는 G4 불통과 · 카드 G7).
#     · MP 갭은 외부 PBE 값 · 순서용 · 도핑 격자 초과 에너지 · 계면 동역학 · SEI 성장 · 전자 터널링은 원래 계산에 없다.
# ══════════════════════════════════════════════════════════════════════════════════════════════════
LI_CARD = PROP / "cascade_axis_li_anode_estimand_2026_11_04.json"
LI_DECISION = "D-2026-11-04-cascade-axis-li-anode"
HYD_READOUT = PROP / "cascade_axis_hyd_readout_2026_11_04.json"
LIA = {"delta_meV": 10.0, "iqr_meV": 10.0, "rho_overlap": 0.8}
LI_CARD_TEXT = ("MP 갭 ≥ 2.0 eV", "0.1 ≤ MP 갭 < 2.0 eV", "MP 갭 < 0.1 eV", "≥ 1 %", "≥ 90 %", "> 10 %",
                "|δ_Li| ≥ 10 meV/atom", "IQR < 10", "|ρ| ≥ 0.8", "δ_Li ≤ −10 meV/atom", "Li2S · Li3P · LiCl")
LI_HOST_PRODUCTS = {"Li2S": {"Li": 2.0, "S": 1.0}, "Li3P": {"Li": 3.0, "P": 1.0}, "LiCl": {"Li": 1.0, "Cl": 1.0}}


def li_product_class(f, gaps):
    """축 ③ 산물 등급 (카드 §2 R2_산물_등급) — 원소 금속 · **음이온 없는 금속간 (Li–M 합금 포함)** 은 MP 갭 · +U 와 상관없이 금속성.
    나머지는 축 ① 규칙 그대로 (ax_product_class — +U · Cu 가 든 음이온 산물은 미판정 · 4f 하한 · MP 갭)."""
    el = _ax_pf(f)
    if el and not (set(el) & AX_NONMETAL):
        return "metallic", ("원소 금속" if len(el) == 1 else "음이온 없는 금속간 (합금)")
    return ax_product_class(f, gaps)


def li_rhs_products(rxn):
    """반응식 우변의 산물 화학식 목록 — 못 읽으면 None."""
    if not isinstance(rxn, str) or "->" not in rxn:
        return None
    try:
        return [f for _, f in parse_side(rxn.split("->", 1)[1])]
    except (ValueError, TypeError):
        return None


def _li_has(products, target):
    """산물 목록에 조성 비율이 target 과 같은 상이 있나 (원소 집합 · 비율 둘 다)."""
    want = _norm_comp(target)
    for f in products or []:
        try:
            c = _norm_comp(_ax_pf(f))
        except (ValueError, TypeError):
            continue
        if c and set(c) == set(want) and all(abs(c[k] - want[k]) <= 1e-6 for k in want):
            return True
    return False


def li_full_reduction(row):
    """R3 기록 — kink 기록이 있으면 끝점을 뺀 가장 작은 x (Li 쪽) 의 반응식 = 완전 환원 끝점. 기록이 없으면 None (못 봤다)."""
    ks = row.get("kinks") if isinstance(row, dict) else None
    if not isinstance(ks, list):
        return None
    inner = [k for k in ks if isinstance(k, dict) and isinstance(k.get("x"), (int, float)) and not isinstance(k.get("x"), bool)
             and 1e-6 < k["x"] < 1.0 - 1e-6 and isinstance(k.get("reaction"), str)]
    if not inner:
        return {"x": None, "reaction": None, "products": [], "why": "안쪽 kink 없음 (반응 없음)"}
    k = min(inner, key=lambda d: d["x"])
    return {"x": k["x"], "reaction": k["reaction"], "products": li_rhs_products(k["reaction"])}


def _li_decision():
    d = json.loads((ROOT / "db" / "governance" / "decisions.json").read_text(encoding="utf-8"))
    x = [y for y in d["decisions"] if y.get("id") == LI_DECISION]
    return (x[0].get("decision_state"), x[0].get("card")) if x else (None, None)


def li_load(run_dir):
    """ax_load (gaps · manifest) + 축 ③ 갈래 둘 — 못 읽은 줄은 problems 에 (조용히 버리지 않는다)."""
    L = ax_load(run_dir)
    for k in ("designs_li", "host_li"):
        p = Path(run_dir) / f"{k}.jsonl"
        if not p.is_file():
            L[k] = None
            continue
        rows = []
        for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if not ln.strip():
                continue
            try:
                r = json.loads(ln)
                if not isinstance(r, dict):
                    raise ValueError("행이 객체가 아니다")
                rows.append(r)
            except ValueError as e:
                L["problems"].append(f"{k}.jsonl {i} 번째 줄을 못 읽는다 ({type(e).__name__})")
        L[k] = rows
    return L


def li_gates(L, expected, card_text, decision_state, decision_card):
    """결정 · G1 · G1b · G2 · G3 · G5 (축 ③ 카드 §4) — G4 · G7 은 li_readout 이 δ_Li 를 낸 뒤 잰다."""
    G = {"decision": {"ok": decision_state == "active" and decision_card == "db/properties/" + LI_CARD.name,
                      "state": decision_state, "card": decision_card}}
    man = L.get("manifest") if isinstance(L.get("manifest"), dict) else {}
    miss = [k for k in AX_MANIFEST_KEYS if man.get(k) in (None, "", [], {})]
    invs = man.get("invocations") if isinstance(man.get("invocations"), list) and man.get("invocations") else [man]
    for t in AX_PHYS_TOOLS:
        v = {(x.get("tools_sha16") or {}).get(t) for x in invs if isinstance(x, dict)}
        if len(v) != 1 or None in v:
            miss.append(f"물리 도구 sha 가 실행마다 다르거나 없다 ({t})")
    G["G1"] = {"ok": not miss and not L["problems"], "missing": miss, "load_problems": L["problems"][:10]}
    vb, va = man.get("mp_db_version_before"), man.get("mp_db_version_after")
    G["G3"] = {"ok": man.get("same_mp_version") is True and vb not in (None, "") and vb == va, "before": vb, "after": va}
    ixd, ixh = ax_index(L.get("designs_li")), ax_index(L.get("host_li"))
    prob = [f"{nm} 없음" for nm, k in (("designs_li.jsonl", "designs_li"), ("host_li.jsonl", "host_li")) if L.get(k) is None]
    for sp in expected:
        rs = ixd.get((sp, "Li")) or []
        if len(rs) != 1 or not _ax_ok(rs[0]):
            prob.append(f"{sp} × Li: 행 {len(rs)} 개 · 정상 {sum(1 for r in rs if _ax_ok(r))}")
        elif rs[0].get("formula") != expected[sp]:
            prob.append(f"{sp} × Li: 조성 {rs[0].get('formula')} ≠ 카드 대상 {expected[sp]}")
    extra = sorted({k[0] for k in ixd} - set(expected))
    if extra:
        prob.append(f"카드에 없는 종 {extra[:5]}")
    h = _ax_one(ixh, ("HOST", "Li"))
    if h is None:
        prob.append("HOST × Li: 정상 행 하나가 아니다")
    if not (isinstance(L.get("gaps"), dict) and isinstance(L["gaps"].get("gaps"), dict)):
        prob.append("product_gaps.json 이 없거나 꼴이 아니다 (산물 갭 조회가 안 돌았다 — '갭 없음' 미판정과 다르다)")
    G["G2"] = {"ok": not prob, "n_problems": len(prob), "problems": prob[:20], "n_expected": len(expected)}
    g1b = {"ok": False, "why": "호스트 × Li 정상 행이 없다"}
    if h is not None:
        prods = li_rhs_products(h.get("reaction"))
        have = {k: _li_has(prods, v) for k, v in LI_HOST_PRODUCTS.items()}
        gaps = (L.get("gaps") or {}).get("gaps") if isinstance(L.get("gaps"), dict) else None
        g1b = {"ok": bool(h["dE_eV_per_atom"] < 0 and prods is not None and all(have.values())),
               "host_dE_negative": h["dE_eV_per_atom"] < 0, "host_products_have": have, "host_reaction": h.get("reaction"),
               "host_product_classes_기록만": {f: li_product_class(f, gaps or {})[0] for f in (prods or [])},
               "host_full_reduction_기록만": li_full_reduction(h)}
    G["G1b"] = g1b
    miss5 = [t for t in LI_CARD_TEXT if t not in (card_text or "")]
    G["G5"] = {"ok": not miss5, "missing_in_card": miss5, "card_sha256": hashlib.sha256((card_text or "").encode("utf-8")).hexdigest()}
    return G


def li_readout(run_dir, expected=None, card_text=None, decision=None, ncm=None, hyd=None):
    """카드 §2 · §4 대로 판독 — 막는 게이트 (결정 · G1 · G1b · G2 · G3 · G5) 가 하나라도 불통과면 표를 내지 않는다."""
    L = li_load(run_dir)
    expected = ax_roster() if expected is None else expected
    card_text = LI_CARD.read_text(encoding="utf-8") if card_text is None else card_text
    decision = _li_decision() if decision is None else decision
    G = li_gates(L, expected, card_text, *decision)
    blocking = [k for k in ("decision", "G1", "G1b", "G2", "G3", "G5") if not G[k]["ok"]]
    res = {"card": "db/properties/" + LI_CARD.name, "decision": LI_DECISION, "run_dir": str(run_dir), "constants": {**LIA, **{
               k: AX[k] for k in ("wide_eV", "metal_eV", "frac_metal", "frac_wide", "frac_und")}},
           "anion_elements_for_alloy_rule": sorted(AX_NONMETAL), "gates": G, "blocking": blocking,
           "⛔": "상대값 · 등급만 — 순위 · 거르기는 합치는 규칙대로 (R3 · R4) · MP 갭은 외부 PBE 값 (순서용)"}
    if blocking:
        res["⛔_표_없음"] = f"막는 게이트 불통과 {blocking} — 표를 내지 않는다 (카드 §4)"
        return res
    ixd, ixh = ax_index(L["designs_li"]), ax_index(L["host_li"])
    e_h = _ax_one(ixh, ("HOST", "Li"))["dE_eV_per_atom"] * 1000.0
    gaps = L["gaps"]["gaps"]
    rows = []
    for sp in sorted(expected):
        r = ixd[(sp, "Li")][0]
        d_ = r["dE_eV_per_atom"] * 1000.0 - e_h
        trk = ax_tracked(expected[sp], "Li")
        cls, det = ax_design_class(r, trk, gaps, classify=li_product_class)
        prods = li_rhs_products(r.get("reaction")) or []
        dop = [f for f in prods if set(_ax_pf(f)) & set(trk)]
        rows.append({"species": sp, "formula": expected[sp], "tracked": trk, "delta_Li_meV": round(d_, 2),
                     "differs_from_host": abs(d_) >= LIA["delta_meV"], "class": cls, "letter": AX_LETTER[cls], "fate": det,
                     "endpoint": r.get("min_kink_at_endpoint"), "reaction": r.get("reaction"),
                     "products_with_dopant": dop, "products_other": [f for f in prods if f not in dop],
                     "full_reduction_기록만": li_full_reduction(r),
                     "F1_Li": cls == "metallic", "F2_Li": d_ <= -LIA["delta_meV"],
                     "unknown": cls in ("undetermined", "na", "fate_error")})
    ds = [x["delta_Li_meV"] for x in rows]
    if len(ds) >= 4:
        q1, _, q3 = statistics.quantiles(ds, n=4, method="inclusive")
        G["G4"] = {"q1_meV": round(q1, 2), "q3_meV": round(q3, 2), "iqr_meV": round(q3 - q1, 2),
                   "discriminates": (q3 - q1) >= LIA["iqr_meV"], "method": "statistics.quantiles(n=4, method='inclusive')"}
    else:
        G["G4"] = {"iqr_meV": None, "discriminates": False, "why": "설계가 4 개 미만"}
    nc = ncm if ncm is not None else (json.loads(NCM_READOUT.read_text(encoding="utf-8")) if NCM_READOUT.is_file() else None)
    hy = hyd if hyd is not None else (json.loads(HYD_READOUT.read_text(encoding="utf-8")) if HYD_READOUT.is_file() else None)
    nd = {x["species"]: x for x in (nc or {}).get("rows", [])}
    hd = {x["species"]: x for x in (hy or {}).get("rows", [])}
    cn = [x for x in rows if x["species"] in nd]
    rho = _spearman([nd[x["species"]]["delta_LNO_half_meV"] for x in cn], [x["delta_Li_meV"] for x in cn])
    ch = [x for x in rows if x["species"] in hd]
    rho_h = _spearman([hd[x["species"]]["delta_hyd_meV"] for x in ch], [x["delta_Li_meV"] for x in ch])
    G["G7"] = {"rho_spearman": None if rho is None else round(rho, 4), "n": len(cn),
               "overlap": None if rho is None else abs(rho) >= LIA["rho_overlap"],
               "rho_vs_hyd_기록만": None if rho_h is None else round(rho_h, 4), "n_hyd": len(ch),
               "use": ("판정 불가 (축 ① 판독 없음)" if rho is None else
                       "겹침 — Pareto 에는 축 ① δ 만 · 축 ③ 은 위험 표시로만" if abs(rho) >= LIA["rho_overlap"] else
                       "안 겹침 — 두 축 다 Pareto 에 넣는다 (G4 통과 축만)")}
    by = {x["species"]: x for x in rows}
    pairs = []
    for o, s_ in AX_PAIRS:
        a, b = by.get(o), by.get(s_)
        if not (a and b):
            pairs.append({"oxide": o, "sulfide": s_, "missing": True})
            continue
        dd = a["delta_Li_meV"] - b["delta_Li_meV"]
        pairs.append({"oxide": o, "sulfide": s_, "delta_O_minus_S_meV": round(dd, 2), "class_O": a["class"], "class_S": b["class"],
                      "differs": bool(abs(dd) >= LIA["delta_meV"] or a["class"] != b["class"])})
    cnt = {}
    for x in rows:
        cnt[x["class"]] = cnt.get(x["class"], 0) + 1
    res.update({"rows": rows, "pairs_R5": pairs,
                "summary": {"n_designs": len(rows), "class": cnt, "n_differs_from_host": sum(x["differs_from_host"] for x in rows),
                            "n_F1_Li": sum(x["F1_Li"] for x in rows), "n_F2_Li": sum(x["F2_Li"] for x in rows),
                            "n_unknown": sum(x["unknown"] for x in rows), "n_fate_error": cnt.get("fate_error", 0),
                            "n_pairs_differ": sum(1 for p_ in pairs if p_.get("differs"))}})
    return res


def li_main(argv):
    i = argv.index("--axis_li")
    run_dir = argv[i + 1] if i + 1 < len(argv) else None
    if not run_dir:
        print("⛔ --axis_li <run_dir>")
        return 2
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else \
        PROP / f"cascade_axis_li_readout_{datetime.date.today().strftime('%Y_%m_%d')}.json"
    ncm_p = Path(argv[argv.index("--ncm") + 1]) if "--ncm" in argv else NCM_READOUT
    hyd_p = Path(argv[argv.index("--hyd") + 1]) if "--hyd" in argv else HYD_READOUT
    ncm = json.loads(ncm_p.read_text(encoding="utf-8")) if ncm_p.is_file() else None
    hyd = json.loads(hyd_p.read_text(encoding="utf-8")) if hyd_p.is_file() else None
    res = li_readout(run_dir, ncm=ncm, hyd=hyd)
    if not res["blocking"]:
        res["combination"] = (ax_combine(ncm, hyd, res) if ncm is not None and hyd is not None
                              else {"⛔": "축 ① · ② 판독 파일이 없다 — 합치지 않는다", "selection": None})
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for k in ("decision", "G1", "G1b", "G2", "G3", "G5", "G4", "G7"):
        g = res["gates"].get(k)
        if g is not None:
            print(f"  {k:8s} {'⭕' if g.get('ok', g.get('discriminates', g.get('overlap') is False)) else '⛔'}  "
                  + json.dumps({x: y for x, y in g.items() if x not in ("problems", "load_problems", "host_reaction",
                                                                        "host_product_classes_기록만", "host_full_reduction_기록만")},
                               ensure_ascii=False)[:160])
    if res["blocking"]:
        print(f"⛔ 막는 게이트 불통과 {res['blocking']} — 표 없음 → {out}")
        return 2
    sm = res["summary"]
    with open(out.with_name(out.stem + "_designs.csv"), "w", encoding="utf-8", newline="") as fh:
        fh.write("# cascade 축 ③ Li 금속 음극 (카드 " + res["card"] + ") — δ_Li = 설계 − 호스트 [meV/atom · MP 닫힌계 · 상대값] · "
                 "class = 도펀트 행방 MP 갭 등급 (합금 · 원소 금속 = metallic)\n")
        w = csv.writer(fh)
        cols = ["species", "formula", "tracked", "delta_Li_meV", "differs_from_host", "class", "F1_Li", "F2_Li", "unknown",
                "products_with_dopant"]
        w.writerow(cols)
        for r in res["rows"]:
            w.writerow(["/".join(r[c]) if isinstance(r.get(c), list) else ("" if r.get(c) is None else r.get(c)) for c in cols])
    cmb = res.get("combination") or {}
    print(f"설계 {sm['n_designs']} · 호스트와 다름 {sm['n_differs_from_host']} · 등급 {sm['class']} · F1_Li {sm['n_F1_Li']} · "
          f"F2_Li {sm['n_F2_Li']} · 모름 {sm['n_unknown']} (판독 오류 {sm['n_fate_error']}) · 짝 다름 {sm['n_pairs_differ']}/{len(AX_PAIRS)}")
    print(f"합치는 규칙: {cmb.get('rule', cmb.get('⛔'))} · Pareto 축 {cmb.get('axes_in_pareto')} · 표시 {cmb.get('n_flagged')} · "
          f"선택 {None if cmb.get('selection') is None else len(cmb['selection'])}")
    print(f"→ {out}")
    return 0


def li_selftest():
    """축 ③ 판독기 + 세 축 합치기 — 양성 · 음성 경로."""
    import tempfile
    ok_all, n = True, [0, 0]
    def chk(c, msg):
        nonlocal ok_all
        n[0 if c else 1] += 1
        ok_all &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    card = LI_CARD.read_text(encoding="utf-8")
    FORM = {"Al2O3": "Li21AlP4S19Cl4O", "Al2S3": "Li21AlP4S20Cl4", "Li2O": "Li24P4S19Cl4O", "Li2S": "Li24P4S20Cl4",
            "SnO2": "Li22SnP4S19Cl4O2", "SnS2": "Li22SnP4S21Cl4", "Ag2O": "Li22Ag2P4S19Cl4O", "CuO": "Li22CuP4S19Cl4O",
            "Sb2S3": "Li21SbP4S21Cl4"}
    TAIL = " + 0.9 Li2S + 0.2 Li3P + 0.2 LiCl"
    RX = {"Al2O3": "0.05 LiAlO2", "Al2S3": "0.05 LiAl", "Li2O": "0.05 Li2O", "Li2S": "0.05 Li2S", "SnO2": "0.05 Li4SnS4",
          "SnS2": "0.0125 Li17Sn4", "Ag2O": "0.1 Ag", "CuO": "0.05 LiCuS", "Sb2S3": "0.05 Li3Sb"}
    DE = {"Al2O3": -0.480, "Al2S3": -0.530, "Li2O": -0.505, "Li2S": -0.500, "SnO2": -0.470, "SnS2": -0.475, "Ag2O": -0.520,
          "CuO": -0.488, "Sb2S3": -0.497}
    GAPS = {"LiAlO2": 4.5, "LiAl": 1.5, "Li4SnS4": 1.5, "Li3Sb": 0.7, "LiCuS": 1.2, "Li2S": 3.4, "Li3P": 0.7, "LiCl": 6.3}
    HOST_RX = "0.0769 Li6PS5Cl + 0.6154 Li -> 0.3846 Li2S + 0.0769 Li3P + 0.0769 LiCl"
    HOST_K = [{"x": 0.0, "dE_eV_per_atom": 0.0, "reaction": "Li -> Li"}, {"x": 0.2, "dE_eV_per_atom": -0.5, "reaction": HOST_RX},
              {"x": 0.6, "dE_eV_per_atom": -0.3, "reaction": "0.1 Li6PS5Cl + 0.2 Li -> 0.1 LiP + 0.5 Li2S + 0.1 LiCl"},
              {"x": 1.0, "dE_eV_per_atom": 0.0, "reaction": "Li6PS5Cl -> Li6PS5Cl"}]
    MAN = {"mp_db_version_before": "2026.09.28", "mp_db_version_after": "2026.09.28", "same_mp_version": True, "pymatgen": "x",
           "mp_api": "y", "thermo_types": ["GGA_GGA+U"], "correction_names_sample_Li-Ni-O": ["c"],
           "tools_sha16": {"a": "1", "b": "2", "c": "3"}, "repo_head": "f" * 40, "lanes": {"x": 1},
           "invocations": [{"tools_sha16": {AX_PHYS_TOOLS[0]: "1", AX_PHYS_TOOLS[1]: "2"}}]}
    def row(sp, de, rxn, form=None, **k):
        r = {"species": sp, "formula": form or FORM.get(sp, "Li6PS5Cl"), "cathode": "Li", "mode": "closed_0V",
             "dE_eV_per_atom": de, "reaction": rxn, "min_kink_at_endpoint": False}
        r.update(k)
        return r
    def build(td, mut=None):
        d = Path(td)
        D = {"des": [row(sp, DE[sp], f"0.05 {FORM[sp]} + 1.0 Li -> {RX[sp]}{TAIL}") for sp in FORM],
             "host": [row("HOST", -0.500, HOST_RX, form="Li6PS5Cl", kinks=HOST_K)],
             "gaps": {"gaps": {f: {"band_gap_MP_eV": g} for f, g in GAPS.items()}}}
        M_ = json.loads(json.dumps(MAN))
        if mut:
            mut(D, M_)
        (d / "designs_li.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D["des"]), encoding="utf-8")
        (d / "host_li.jsonl").write_text("".join(json.dumps(r) + "\n" for r in D["host"]), encoding="utf-8")
        (d / "manifest.json").write_text(json.dumps(M_), encoding="utf-8")
        if D["gaps"] is not None:
            (d / "product_gaps.json").write_text(json.dumps(D["gaps"]), encoding="utf-8")
        return d
    NCM = {"blocking": [], "gates": {"G4": {"discriminates": True}},
           "rows": [{"species": sp, "delta_LNO_half_meV": v, "class_LNO_half": c} for sp, v, c in
                    (("Al2O3", 2.1, "wide"), ("Al2S3", -71.9, "wide"), ("Li2O", 11.4, "na"), ("Li2S", 0.0, "na"),
                     ("SnO2", 49.9, "intermediate"), ("SnS2", 27.2, "wide"), ("Ag2O", 30.0, "metallic"),
                     ("CuO", 5.0, "undetermined"), ("Sb2S3", -3.0, "intermediate"))]}
    HYD = {"blocking": [], "gates": {"G4": {"discriminates": False}, "G7": {"overlap": False}},
           "rows": [{"species": sp, "delta_hyd_meV": v, "F1_hyd": False, "F2_H2S": False, "unknown": False} for sp, v in
                    (("Al2O3", 1.0), ("Al2S3", -2.0), ("Li2O", 3.0), ("Li2S", 0.0), ("SnO2", 4.0), ("SnS2", -1.0),
                     ("Ag2O", 2.0), ("CuO", 0.5), ("Sb2S3", -0.5))]}
    def run(mut=None, card_text=card, decision=("active", "db/properties/" + LI_CARD.name), ncm=NCM, hyd=HYD):
        with tempfile.TemporaryDirectory() as td:
            return li_readout(build(td, mut), expected=dict(FORM), card_text=card_text, decision=decision, ncm=ncm, hyd=hyd)
    r0 = run()
    by = {x["species"]: x for x in r0.get("rows", [])}
    chk(not r0["blocking"] and abs(by["Al2S3"]["delta_Li_meV"] - (-30.0)) < 1e-6 and abs(by["SnO2"]["delta_Li_meV"] - 30.0) < 1e-6
        and r0["gates"]["G1b"]["host_products_have"] == {"Li2S": True, "Li3P": True, "LiCl": True},
        f"양성: 게이트 통과 · δ_Li = 설계 − 호스트 · 호스트 산물 Li2S · Li3P · LiCl ({ {k: v['delta_Li_meV'] for k, v in by.items()} })")
    want = {"Al2O3": "wide", "Al2S3": "metallic", "Li2O": "na", "Li2S": "na", "SnO2": "intermediate", "SnS2": "metallic",
            "Ag2O": "metallic", "CuO": "undetermined", "Sb2S3": "intermediate"}
    got = {k: v["class"] for k, v in by.items()}
    chk(got == want, f"R2 등급: 합금 LiAl (갭 1.5 이 있어도) · Li17Sn4 · 원소 Ag = 금속성 · 음이온 + Cu (LiCuS) = 미판정 · "
                     f"Li3Sb (Sb = 음이온 목록) 는 갭 0.7 → 중간 · LiAlO2 넓은 갭 · 추적 원소 없음 ㉧ ({got})")
    chk({k for k, v in by.items() if v["F1_Li"]} == {"Al2S3", "SnS2", "Ag2O"} and {k for k, v in by.items() if v["F2_Li"]} == {"Al2S3", "Ag2O"}
        and {k for k, v in by.items() if v["unknown"]} == {"CuO", "Li2O", "Li2S"},
        "위험 표시: F1_Li = 금속성 등급 · F2_Li = δ_Li ≤ −10 (Li2O −5 는 아님) · 모름 = 미판정 · 해당 없음")
    chk(by["Al2S3"]["products_with_dopant"] == ["LiAl"] and "Li3P" in by["Al2S3"]["products_other"]
        and by["Al2S3"]["full_reduction_기록만"] is None,
        "R3: 도펀트 든 산물 / 아닌 산물을 나눈다 · kink 기록이 없으면 완전 환원 끝점 = None (못 봤다)")
    fr = r0["gates"]["G1b"]["host_full_reduction_기록만"]
    chk(fr["x"] == 0.2 and fr["reaction"] == HOST_RX and "LiP" not in (fr["products"] or []),
        f"R3: kink 기록 → 끝점을 뺀 가장 작은 x (Li 쪽) = 완전 환원 끝점 (x 0.6 의 LiP 쪽이 아니다) ({fr})")
    chk(r0["gates"]["G4"]["discriminates"] is True and abs(r0["gates"]["G4"]["iqr_meV"] - 25.0) < 1e-6,
        f"G4: δ_Li IQR (inclusive 사분위) ≥ 10 → 갈린다 ({r0['gates']['G4']})")
    pr = {(p_["oxide"], p_["sulfide"]): p_ for p_ in r0["pairs_R5"]}
    chk(pr[("Al2O3", "Al2S3")]["differs"] and pr[("Li2O", "Li2S")]["differs"] is False and pr[("SnO2", "SnS2")]["differs"]
        and pr[("CaO", "CaS")].get("missing"),
        "R5: Al 짝 (δ 차 50) 다름 · Sn 짝 (δ 차 5 < 10 이지만 등급 중간 ↔ 금속성) 다름 · Li 짝 (δ 차 −5 · 둘 다 ㉧) 같음 · 없는 짝 missing")
    neg = {
        "host_positive": (run(lambda D, M_: D["host"].__setitem__(0, {**D["host"][0], "dE_eV_per_atom": 0.01})), "G1b"),
        "host_no_Li3P": (run(lambda D, M_: D["host"].__setitem__(0, {**D["host"][0], "reaction":
                         "0.1 Li6PS5Cl + 0.2 Li -> 0.1 LiP + 0.5 Li2S + 0.1 LiCl"})), "G1b"),
        "row_missing": (run(lambda D, M_: D["des"].pop(0)), "G2"),
        "row_other_formula": (run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "formula": "Li20AlP4S19Cl4O"})), "G2"),
        "row_open_mode": (run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "mode": "grand_potential"})), "G2"),
        "host_missing": (run(lambda D, M_: D["host"].pop(0)), "G2"),
        "gaps_missing": (run(lambda D, M_: D.__setitem__("gaps", None)), "G2"),
        "mp_moved": (run(lambda D, M_: M_.update(mp_db_version_after="2027.01.01")), "G3"),
        "manifest_head": (run(lambda D, M_: M_.pop("repo_head")), "G1"),
        "tool_drift": (run(lambda D, M_: M_["invocations"].append({"tools_sha16": {AX_PHYS_TOOLS[0]: "9", AX_PHYS_TOOLS[1]: "2"}})), "G1"),
        "decision_proposed": (run(decision=("proposed", "db/properties/" + LI_CARD.name)), "decision"),
        "card_changed": (run(card_text=card.replace("δ_Li ≤ −10 meV/atom", "δ_Li ≤ −20 meV/atom")), "G5"),
    }
    bad = {k: v[0]["blocking"] for k, v in neg.items() if v[1] not in v[0]["blocking"] or "rows" in v[0]}
    chk(not bad, f"⛔음성: 막는 게이트마다 깨면 표를 안 낸다 — 호스트 반응 양수 · 호스트 산물에 Li3P 없음 (LiP 는 아니다) · 행 빠짐 · "
                 f"다른 조성 · 열린계 행 · 호스트 행 없음 · 산물 갭 파일 없음 · MP 판 이동 · manifest · 도구 바뀜 · 결정 proposed · "
                 f"카드 문턱 변경 ({bad})")
    r_fe = run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "reaction": f"0.05 {FORM['Al2O3']} + 1.0 Li -> 0.02 LiAlO2{TAIL}"}))
    ce = {x["species"]: x for x in r_fe["rows"]}["Al2O3"]
    chk(ce["class"] == "fate_error" and ce["unknown"] and not ce["F1_Li"] and not r_fe["blocking"],
        "⛔음성: 추적 원소가 양변에서 안 맞으면 판독 오류 → 모름 (통과 · 표시로 둔갑하지 않는다)")
    r_ep = run(lambda D, M_: D["des"].__setitem__(0, {**D["des"][0], "min_kink_at_endpoint": True, "dE_eV_per_atom": 0.0,
                                                      "reaction": f"{FORM['Al2O3']} -> {FORM['Al2O3']}"}))
    cp = {x["species"]: x for x in r_ep["rows"]}["Al2O3"]
    chk(cp["class"] == "no_reaction" and cp["letter"] == "ⓔ" and abs(cp["delta_Li_meV"] - 500.0) < 1e-6 and not cp["unknown"],
        "끝점 (반응 없음) → ⓔ · δ = 0 − 호스트 · 모름 아님")
    r_flat = run(lambda D, M_: [x.update(dE_eV_per_atom=-0.500 + 0.001 * i) for i, x in enumerate(D["des"])])
    chk(r_flat["gates"]["G4"]["discriminates"] is False, f"⛔음성 G4: δ_Li 가 0–8 meV/atom 에 몰리면 IQR < 10 → 안 갈린다 ({r_flat['gates']['G4']})")
    ncm_rank = {x["species"]: x["delta_LNO_half_meV"] for x in NCM["rows"]}
    r_ov = run(lambda D, M_: [x.update(dE_eV_per_atom=-0.500 + ncm_rank[x["species"]] / 1000.0 / 3.0) for x in D["des"]])
    chk(r_ov["gates"]["G7"]["overlap"] is True and abs(r_ov["gates"]["G7"]["rho_spearman"] - 1.0) < 1e-9 and r_ov["gates"]["G7"]["n"] == 9,
        f"⛔음성 G7: δ_Li 순서가 축 ① 과 같으면 ρ = 1 → 겹침 ({r_ov['gates']['G7']})")
    chk(r0["gates"]["G7"]["overlap"] is False and r0["gates"]["G7"]["rho_vs_hyd_기록만"] is not None,
        f"G7: 축 ① 과 안 겹침 (ρ {r0['gates']['G7']['rho_spearman']}) · 축 ② ρ 는 기록만 ({r0['gates']['G7']['rho_vs_hyd_기록만']})")
    # 세 축 합치기
    syn = {"blocking": [], "gates": {"G4": {"discriminates": True}, "G7": {"overlap": False}},
           "rows": [{"species": sp, "delta_Li_meV": v, "F1_Li": f1, "F2_Li": v <= -10, "unknown": u} for sp, v, f1, u in
                    (("Al2O3", 40.0, False, False), ("Al2S3", -30.0, True, False), ("Li2O", -5.0, False, True), ("Li2S", 0.0, False, True),
                     ("SnO2", 30.0, False, False), ("SnS2", 5.0, True, False), ("Ag2O", -20.0, True, False), ("CuO", 12.0, False, True),
                     ("Sb2S3", 3.0, False, False))]}
    c3 = ax_combine(NCM, HYD, syn)
    fl = {r["species"]: r["flags"] for r in c3["rows"]}
    chk(c3["axes_in_pareto"] == ["delta_NCM_LNO_half_meV", "delta_Li_meV"] and c3["selection"] == ["Al2O3", "SnO2"]
        and "축③F1_Li금속성" in fl["SnS2"] and fl["Al2S3"] and {r["species"]: r["unknown"] for r in c3["rows"]}["CuO"] == ["축①R2", "축③R2"],
        f"합치기: 축 ① · ③ 이 G4 · G7 을 지나면 Pareto 두 축 · 세 축 위험 표시는 빼고 (SnS2 축 ③ 금속성) · 비지배 = Al2O3 · SnO2 ({c3['selection']})")
    c4 = ax_combine(NCM, HYD, {**syn, "gates": {"G4": {"discriminates": True}, "G7": {"overlap": True}}})
    c5 = ax_combine(NCM, HYD, {**syn, "gates": {"G4": {"discriminates": False}, "G7": {"overlap": False}}})
    chk(c4["selection"] is None and c5["selection"] is None and c4["axes_in_pareto"] == ["delta_NCM_LNO_half_meV"]
        and "R4" in c5["rule"] and "축③F1_Li금속성" in {r["species"]: r["flags"] for r in c4["rows"]}["SnS2"],
        "⛔음성 합치기: 축 ③ 겹침 · G4 불통과 → 연속 축 하나 → R4 (표시만) · 그래도 축 ③ 위험 표시는 붙는다")
    c6 = ax_combine(NCM, HYD, {**syn, "blocking": ["G1b"]})
    chk(c6["selection"] is None and "⛔" in c6, "⛔음성 합치기: 축 ③ 이 막는 게이트 불통과면 합치지 않는다")
    print(f"axis_li selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all else 1



# ══════════════════════════════════════════════════════════════════════════════════════════════════
# ⑤ +U 산물 사후 민감도 (2026-11-05 · 사용자 'V 산물 확인 카드' 선택 → 결과를 이미 본 뒤라 **사후 민감도** 로 기록)
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --sens_plusU_gap [--out <json>]
#   한 규칙만 바꾼다: 축 ① · ③ 의 '+U 전이금속 · Cu 가 든 음이온 산물 = 미판정' 을 빼고 **같은 봉인 문턱** 으로 MP 갭 등급.
#   그 밖 (문턱 · 몫 규칙 · 합금 규칙 · 4f 하한 · 위험 표시 · Pareto) 은 그대로 · 모든 설계에 같이 (V 만 고르지 않는다).
#   ⛔ 이 민감도가 못 하는 것:
#     · 맹검이 아니다 — V12P7 · Li3VO4 등의 MP 갭은 회수 파일 (product_gaps.json) 에 이미 있었고 선택 뒤에 읽었다.
#     · MP 갭이 +U 산물에서 믿을 만한지는 말하지 않는다 — MP 는 산화물 · 불화물의 +U 원소에만 U 를 건다 (그 밖은 일반 GGA ·
#       'MP_U_적용_추정' 은 화학식에 O · F 가 있는지로만 어림한 것 · 엔트리의 실제 계산 설정을 확인하지 않았다) · 자성 바닥상태도 확인 안 했다.
#     · 봉인 판독 · 봉인 선택을 고치지 않는다 — 나란히 적는 기록이다. 봉인 판독을 같은 도구로 재현하지 못하면 아무것도 내지 않는다.
# ══════════════════════════════════════════════════════════════════════════════════════════════════
SENS_SEALED = {"ncm": PROP / "cascade_axis_ncm_readout_2026_11_04.json", "hyd": PROP / "cascade_axis_hyd_readout_2026_11_04.json",
               "li": PROP / "cascade_axis_li_readout_2026_11_05.json"}
SENS_OUT = PROP / "cascade_axes_plusU_gap_sensitivity_2026_11_05.json"
SENS_CMP = {"ncm": ("class_LNO_half", "delta_LNO_half_meV", "class_LCO_half", "fate_LNO_half"),
            "li": ("class", "delta_Li_meV", "F1_Li", "F2_Li", "unknown", "fate"),
            "comb": ("flags", "unknown", "pareto")}


def _sens_repro(sealed, mine, keys, tag):
    """봉인 판독 rows 와 지금 도구의 rows 가 같은가 — 다른 곳 목록 (빈 목록 = 재현)."""
    if not isinstance(sealed, dict) or not isinstance(sealed.get("rows"), list) or not isinstance(mine, dict) or not isinstance(mine.get("rows"), list):
        return [f"{tag}: rows 가 없다"]
    a = {r.get("species"): r for r in sealed["rows"]}
    b = {r.get("species"): r for r in mine["rows"]}
    out = [f"{tag}: 설계 목록이 다르다 ({sorted(set(a) ^ set(b))})"] if set(a) != set(b) else []
    out += [f"{tag}: {sp} {k} 봉인 {a[sp].get(k)!r} ≠ 지금 {b[sp].get(k)!r}" for sp in sorted(set(a) & set(b)) for k in keys
            if a[sp].get(k) != b[sp].get(k)]
    return out


def _sens_mp_u(formula):
    """MP 가 그 산물에 U 를 걸었을지 어림 — +U 원소 (Cu 제외) 가 있고 O · F 가 있으면 True (MP 혼합 규약의 문서 기준 · 엔트리 설정 확인 아님)."""
    el = set(_ax_pf(formula))
    return bool(el & (AX_TM_U - {"Cu"}) and el & {"O", "F"})


def _sens_changes(base, sens, ckey, fkey, gaps):
    """등급이 바뀐 설계 — 종 · 전 · 후 · 도펀트 산물 (MP id · 갭 · MP U 어림)."""
    a = {r["species"]: r for r in base["rows"]}
    out = []
    for r in sens["rows"]:
        b0 = a[r["species"]]
        if b0[ckey] == r[ckey]:
            continue
        prods = []
        for E, d in (r.get(fkey) or {}).items():
            for p_ in (d.get("products") or []) if isinstance(d, dict) else []:
                g = gaps.get(p_["product"]) if isinstance(gaps, dict) else None
                prods.append({"element": E, "product": p_["product"], "share": p_.get("share"), "class_after": p_.get("class"),
                              "basis_after": p_.get("basis"), "material_id": (g or {}).get("material_id"),
                              "band_gap_MP_eV": (g or {}).get("band_gap_MP_eV"), "MP_U_적용_추정": _sens_mp_u(p_["product"])})
        out.append({"species": r["species"], "before": b0[ckey], "after": r[ckey], "products": prods})
    return out


def sens_plusU(ncm_dir, li_dir, hyd, sealed_ncm, sealed_li, _ax=None, _li=None, _gaps=None):
    """사후 민감도 — 봉인 판독을 먼저 재현하고 (못 하면 ⛔ · 아무것도 안 냄) 그 다음 +U 규칙 하나만 바꿔 다시 판독 · 합치기.
    _ax · _li · _gaps 는 selftest 용 (기본 = 진짜 판독 함수 · 회수 파일의 갭). 스위치는 예외가 나도 끝에 False 로 되돌린다."""
    _ax = _ax or ax_readout
    _li = _li or li_readout
    AX_SENS["plusU_by_gap"] = False
    try:
        bn = _ax(ncm_dir)
        bl = _li(li_dir, ncm=bn, hyd=hyd)
        if bn.get("blocking") or bl.get("blocking"):
            return {"⛔": f"막는 게이트 불통과 (축 ① {bn.get('blocking')} · 축 ③ {bl.get('blocking')}) — 민감도를 내지 않는다"}
        bc = ax_combine(bn, hyd, bl)
        rep = (_sens_repro(sealed_ncm, bn, SENS_CMP["ncm"], "축 ①") + _sens_repro(sealed_li, bl, SENS_CMP["li"], "축 ③")
               + _sens_repro((sealed_li or {}).get("combination"), bc, SENS_CMP["comb"], "합치기"))
        if (sealed_li or {}).get("combination", {}).get("selection") != bc.get("selection"):
            rep.append(f"합치기: 선택 봉인 {(sealed_li or {}).get('combination', {}).get('selection')} ≠ 지금 {bc.get('selection')}")
        if rep:
            return {"⛔": "봉인 판독을 지금 도구로 재현하지 못했다 — 민감도를 내지 않는다", "problems": rep}
        AX_SENS["plusU_by_gap"] = True
        sn = _ax(ncm_dir)
        sl = _li(li_dir, ncm=sn, hyd=hyd)
        sc = ax_combine(sn, hyd, sl)
    finally:
        AX_SENS["plusU_by_gap"] = False
    g1 = _gaps["ncm"] if _gaps else ((ax_load(ncm_dir).get("gaps") or {}).get("gaps") or {})
    g3 = _gaps["li"] if _gaps else (li_load(li_dir)["gaps"]["gaps"])
    cb = {r["species"]: r for r in bc["rows"]}
    flag_ch = [{"species": r["species"], "flags_before": cb[r["species"]]["flags"], "flags_after": r["flags"],
                "unknown_before": cb[r["species"]]["unknown"], "unknown_after": r["unknown"]}
               for r in sc["rows"] if (r["flags"], r["unknown"]) != (cb[r["species"]]["flags"], cb[r["species"]]["unknown"])]
    return {"reproduced_sealed": True, "rule_changed": "축 ① · ③ '+U 전이금속 · Cu 가 든 음이온 산물 = 미판정' → 같은 봉인 문턱으로 MP 갭 등급",
            "thresholds_unchanged": {k: AX[k] for k in ("wide_eV", "metal_eV", "frac_metal", "frac_wide", "frac_und")},
            "axis1_class_changes": _sens_changes(bn, sn, "class_LNO_half", "fate_LNO_half", g1),
            "axis3_class_changes": _sens_changes(bl, sl, "class", "fate", g3),
            "flag_changes": flag_ch,
            "selection_sealed": bc["selection"], "selection_sensitivity": sc["selection"],
            "axes_in_pareto": sc.get("axes_in_pareto"), "rule": sc.get("rule"),
            "pareto_rows_sensitivity": [{k: r.get(k) for k in ("species", "unknown", *sc.get("axes_in_pareto", []))}
                                        for r in sc["rows"] if r.get("pareto")],
            "counts": {"axis1_class_sealed": bn["summary"]["class_LNO_half"], "axis1_class_sensitivity": sn["summary"]["class_LNO_half"],
                       "axis3_class_sealed": bl["summary"]["class"], "axis3_class_sensitivity": sl["summary"]["class"],
                       "n_flagged_sealed": bc.get("n_flagged"), "n_flagged_sensitivity": sc.get("n_flagged")}}


def _sens_out_refused(out):
    """봉인 판독 파일 (또는 '_readout_' 이름) 에는 민감도를 쓰지 않는다."""
    return "_readout_" in Path(out).name or Path(out).resolve() in {p.resolve() for p in SENS_SEALED.values()}


def sens_main(argv):
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else SENS_OUT
    if _sens_out_refused(out):
        print(f"⛔ --out {out} — 봉인 판독 파일 이름에는 쓰지 않는다 (민감도는 따로)")
        return 2
    sealed = {k: json.loads(p.read_text(encoding="utf-8")) for k, p in SENS_SEALED.items()}
    res = sens_plusU(sealed["ncm"]["run_dir"], sealed["li"]["run_dir"], sealed["hyd"], sealed["ncm"], sealed["li"])
    if "⛔" in res:
        print(res["⛔"]); [print("   ", x) for x in res.get("problems", [])[:20]]
        return 2
    res = {"kind": "post_hoc_sensitivity", "tool": "tools/cascade/analyze_cathode_reactivity.py --sens_plusU_gap",
           "sealed_readouts": {k: "db/properties/" + p.name for k, p in SENS_SEALED.items()}, **res}
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"봉인 재현 ⭕ · 축 ① 등급 바뀜 {len(res['axis1_class_changes'])} · 축 ③ 등급 바뀜 {len(res['axis3_class_changes'])} · "
          f"표시 바뀜 {len(res['flag_changes'])} · 선택 봉인 {res['selection_sealed']} → 민감도 {res['selection_sensitivity']}")
    print(f"→ {out}")
    return 0


def sens_selftest():
    """+U 사후 민감도 — 스위치 · 재현 검사 · 되돌림 · 봉인 파일 보호 (양성 · 음성)."""
    ok_all, n = True, [0, 0]
    def chk(c, msg):
        nonlocal ok_all
        n[0 if c else 1] += 1
        ok_all &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    G = {"V12P7": {"band_gap_MP_eV": 0.0, "material_id": "mp-1"}, "Li3VO4": {"band_gap_MP_eV": 4.034, "material_id": "mp-2"},
         "Cu2S": {"band_gap_MP_eV": 0.5}}
    chk([ax_product_class(f, G)[0] for f in ("V12P7", "Li3VO4", "Cu2S", "Mo3P")] == ["undetermined"] * 4,
        "기본 (봉인 판독): +U · Cu 산물은 MP 갭과 상관없이 미판정")
    AX_SENS["plusU_by_gap"] = True
    try:
        got = [ax_product_class(f, G)[0] for f in ("V12P7", "Li3VO4", "Cu2S", "Mo3P")]
        li_alloy = li_product_class("LiV2", G)[0]
    finally:
        AX_SENS["plusU_by_gap"] = False
    chk(got == ["metallic", "wide", "narrow", "undetermined"] and li_alloy == "metallic",
        f"스위치 켜면 같은 문턱으로 MP 갭 등급 (V12P7 0 → 금속성 · Li3VO4 4.034 → 넓음 · Cu2S 0.5 → 좁음 · 갭 없음 → 미판정 · 합금 규칙 그대로) {got}")
    chk(AX_SENS["plusU_by_gap"] is False and ax_product_class("V12P7", G)[0] == "undetermined", "⛔음성: 스위치는 끝나면 꺼진다")
    chk(_sens_mp_u("Li3VO4") and not _sens_mp_u("V12P7") and not _sens_mp_u("Cu2O") and _sens_mp_u("MoO2F2"),
        "MP U 어림: +U 원소 (Cu 제외) + O · F 일 때만")

    def mk_ncm(cls_v):
        return {"blocking": [], "gates": {"G4": {"discriminates": True}}, "summary": {"class_LNO_half": {}},
                "rows": [{"species": sp, "class_LNO_half": c, "delta_LNO_half_meV": d, "class_LCO_half": c, "fate_LNO_half": {}}
                         for sp, c, d in (("V2O5", cls_v, 100.0), ("SiO2", "intermediate", 30.0), ("Sb2O5", "intermediate", 90.0))]}

    def mk_li(cls_v):
        return {"blocking": [], "gates": {"G4": {"discriminates": True}, "G7": {"overlap": False}}, "summary": {"class": {}},
                "rows": [{"species": sp, "class": c, "delta_Li_meV": d, "F1_Li": c == "metallic", "F2_Li": d <= -10,
                          "unknown": c == "undetermined",
                          "fate": {"V": {"products": [{"product": "V12P7", "share": 1.0, "class": c}]}} if sp == "V2O5" else {}}
                         for sp, c, d in (("V2O5", cls_v, 150.0), ("SiO2", "intermediate", 80.0), ("Sb2O5", "intermediate", 70.0))]}
    HYD = {"blocking": [], "gates": {"G4": {"discriminates": False}, "G7": {"overlap": None}},
           "rows": [{"species": sp, "delta_hyd_meV": 0.0, "F1_hyd": False, "F2_H2S": False, "unknown": False} for sp in ("V2O5", "SiO2", "Sb2O5")]}
    fa = lambda d: mk_ncm("wide" if AX_SENS["plusU_by_gap"] else "undetermined")
    fl = lambda d, ncm=None, hyd=None: mk_li("metallic" if AX_SENS["plusU_by_gap"] else "undetermined")
    s_n, s_l = mk_ncm("undetermined"), mk_li("undetermined")
    s_l["combination"] = ax_combine(s_n, HYD, s_l)
    GG = {"ncm": {}, "li": G}
    r = sens_plusU("n", "l", HYD, s_n, s_l, _ax=fa, _li=fl, _gaps=GG)
    chk(r.get("reproduced_sealed") and r["selection_sealed"] == ["V2O5"] and r["selection_sensitivity"] == ["Sb2O5", "SiO2"]
        and [c["species"] for c in r["axis3_class_changes"]] == ["V2O5"] and r["axis3_class_changes"][0]["products"][0]["band_gap_MP_eV"] == 0.0
        and r["flag_changes"][0]["flags_after"] == ["축③F1_Li금속성"] and AX_SENS["plusU_by_gap"] is False,
        f"합성 계: V2O5 축 ③ 금속성 → 빠지고 선택 {r.get('selection_sensitivity')} · 봉인 {r.get('selection_sealed')} · 스위치 꺼짐")
    bad = mk_li("undetermined"); bad["rows"][1]["class"] = "wide"; bad["combination"] = s_l["combination"]
    r2 = sens_plusU("n", "l", HYD, s_n, bad, _ax=fa, _li=fl, _gaps=GG)
    chk("⛔" in r2 and any("SiO2 class" in x for x in r2["problems"]), "⛔음성: 봉인 판독과 지금 도구가 한 칸이라도 다르면 민감도를 내지 않는다")
    bad2 = {**s_l, "combination": {**s_l["combination"], "selection": ["SiO2"]}}
    r3 = sens_plusU("n", "l", HYD, s_n, bad2, _ax=fa, _li=fl, _gaps=GG)
    chk("⛔" in r3 and any("선택" in x for x in r3["problems"]), "⛔음성: 봉인 선택이 다르면 내지 않는다")

    fa_b = lambda d: {**mk_ncm("undetermined"), "blocking": ["G1"]}
    r4 = sens_plusU("n", "l", HYD, s_n, s_l, _ax=fa_b, _li=fl, _gaps=GG)
    chk("⛔" in r4 and "막는 게이트" in r4["⛔"] and "selection_sensitivity" not in r4,
        "⛔음성: 축 ① · ③ 중 막는 게이트 불통과가 있으면 민감도를 내지 않는다")

    def boom(d, ncm=None, hyd=None):
        if AX_SENS["plusU_by_gap"]:
            raise RuntimeError("selftest")
        return mk_li("undetermined")
    try:
        sens_plusU("n", "l", HYD, s_n, s_l, _ax=fa, _li=boom, _gaps=GG)
        raised = False
    except RuntimeError:
        raised = True
    chk(raised and AX_SENS["plusU_by_gap"] is False, "⛔음성: 민감도 판독 중 예외가 나도 스위치는 꺼진다 (봉인 판독이 켜진 채로 돌지 않는다)")
    import tempfile
    with tempfile.TemporaryDirectory() as td:                # ⚠ 진짜 봉인 경로로 sens_main 을 부르지 않는다 (거부가 깨지면 덮어쓴다)
        q_ = Path(td) / "cascade_axis_li_readout_2099_01_01.json"
        rc = sens_main(["x", "--out", str(q_)])
        made = q_.exists()
    chk(rc == 2 and not made and _sens_out_refused(SENS_SEALED["li"]) and _sens_out_refused(SENS_SEALED["ncm"])
        and _sens_out_refused(SENS_SEALED["hyd"]) and not _sens_out_refused(SENS_OUT),
        "⛔음성: 봉인 판독 파일 · '_readout_' 이름에는 쓰지 않는다 (rc 2 · 파일 안 생김 · 민감도 기본 경로는 허용)")
    print(f"sens_plusU selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all else 1


# ══════════════════════════════════════════════════════════════════════════════════════════════════
# 묶음 2 판독 — 카드 db/properties/cascade_axes_bundle2_estimand_2026_11_10.json (결정 D-2026-11-10-cascade-axes-bundle2 · active)
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --bundle2 <run_dir> [--out <json>]
#          python3 tools/cascade/analyze_cathode_reactivity.py --bundle1_repro   (묶음 1 판독 · 합치기 V2O5 · +U 민감도 재현만 · 상시 절차)
#   축 ④ 작동창 도펀트 행방 · ⑤ 분해 부피 변화 · ⑥ Li 쪽 산물 품질 (새 원자료) + 축 ① · ③ · 표시 ② (묶음 1 봉인 판독을 sha 로 결속 ·
#   다시 계산 · 다시 판정하지 않는다) → 게이트 G1 · G1b · G1c · G2 · G3 · G3b · G4 · G5 · G7 · G8 → R7–R13 (약점 순위 · Pareto 층 · 선택).
#   ⛔ 이 판독기가 못 하는 것:
#     · 계산 · MP 조회를 하지 않는다 — run_dir 의 designs_vol · host_vol · designs_win · host_win · product_gaps_vol · product_gaps_win ·
#       manifest 와 묶음 1 봉인 판독 · 원자료만 읽는다.
#     · pymatgen 없이 돌지 않는다 — 반응식 · 휘발 목록 · 기체 목록을 Composition 으로 대조한다 (카드 §2 · G1c · 문자열로 세지 않는다).
#     · ⑤ ⑥ 의 부피 회계는 부피 기록의 정확한 계수 (kink_terms · 같은 Reaction 객체) 로 한다 — 기록 문자열 (4 유효숫자) 은 반응 확인 ·
#       G3b · ④ 등급 (축 ① · ③ 과 같은 ax_fate 몫) 에만 쓴다. 정확한 계수가 없거나 문자열과 반올림 폭 밖이면 그 값은 내지 않는다.
#       G1c 원자 보존 = 문자열 1e-3 상대 (반올림) · 정확한 계수 1e-8 상대.
#     · ΔV/V 를 응력 · 균열 · 공극으로, φ_wide 를 부동태로, MP 갭 등급을 전자 전도도로, 순위를 '좋은 도펀트' 로 바꾸지 않는다 (카드 §5b).
#     · 동률 폭 · 방향 · 휘발 · 기체 목록 · 문턱은 카드에 봉인된 것만 쓴다 (G5 가 카드 본문 · 방향 표 · 목록과 대조) — 새 숫자 없음.
#     · 목록 밖 분자 결정 산물은 카드가 예로 든 넷 (PCl5 · AlCl3 · NbCl5 · I2) 만 '기록만' 표시 (판정에 안 쓴다 · 목록이 아니다).
#     · 모름 설계 · 표시 모름 설계는 순위 셈에 넣지 않고 끼워 넣은 구간만 적는다 (남의 순위를 밀지 않는다 · R10).
#     · R12 판은 주 판의 순위 축 집합을 그대로 두고 그 판이 바꾸는 것 하나만 바꾼다 (판마다 G4 · G7 · G8 을 다시 걸지 않는다 · 기록만).
# ══════════════════════════════════════════════════════════════════════════════════════════════════
B2_CARD = PROP / "cascade_axes_bundle2_estimand_2026_11_10.json"
B2_DECISION = "D-2026-11-10-cascade-axes-bundle2"
B2_CLOSURE = PROP / "cascade_axes_bundle_closed_2026_11_05.json"
#: 묶음 1 봉인 판독 — 마감 기록 (cascade_axes_bundle_closed_2026_11_05.json) 이 적은 sha16 으로 결속한다
B2_SEALED = {"ncm": (PROP / "cascade_axis_ncm_readout_2026_11_04.json", "6b84dbb3dbb55c39"),
             "hyd": (PROP / "cascade_axis_hyd_readout_2026_11_04.json", "510e00e6a8cfaa5a"),
             "li": (PROP / "cascade_axis_li_readout_2026_11_05.json", "c330f604eed85bdd"),
             "sens": (SENS_OUT, "c5bce8851f854e7b")}
B2_B1_RAW = {"ncm": ROOT / "db" / "raw" / "cascade_axis_ncm_v2_2026_11_04", "li": ROOT / "db" / "raw" / "cascade_axis_li_2026_11_04"}
B2_B1_REF = (("ncm", "designs_lno.jsonl"), ("ncm", "host.jsonl"), ("li", "designs_li.jsonl"), ("li", "host_li.jsonl"))
B2_V = (2.50, 2.75, 3.00, 3.25, 3.50, 3.75, 4.00, 4.25)
B2_PARTNERS = {"LNO_half": "Li0.5NiO2", "LNO_full": "LiNiO2", "Li": "Li"}
#: G7 순서 (카드 §4 G7: ① → ③ → ⑤ NCM → ⑤ Li → ⑥ Li → ④)
B2_AXES = ("d_ncm", "d_li", "sv_ncm", "sv_li", "dphi_li", "f_ins")
B2_NEW = ("sv_ncm", "sv_li", "dphi_li", "f_ins")
B2_W = {"d_ncm": 10.0, "d_li": 10.0, "sv_ncm": 1.0, "sv_li": 1.0, "dphi_li": 0.01, "f_ins": 0.125}
#: ⭐ 방향 표 — 하나만 두고 R9 · R11 · G7 · G8 이 이것만 읽는다 (카드 합치는_규칙_묶음_2 방향_표 · G5 가 카드와 대조).
#:   *_signed 두 줄은 R12 '부호 있는 판' (Xin Li 해석 — 양의 분해 변형률이 낫다) 전용 · 카드 여섯 축이 아니다.
B2_DIR = {"d_ncm": "larger", "d_li": "larger", "sv_ncm": "smaller", "sv_li": "smaller", "dphi_li": "larger", "f_ins": "larger",
          "sv_ncm_signed": "larger", "sv_li_signed": "larger"}
B2_DIR_CARD = {"d_ncm": "축_①_δ_NCM", "d_li": "축_③_δ_Li", "sv_ncm": "축_⑤_s_V_NCM", "sv_li": "축_⑤_s_V_Li",
               "dphi_li": "축_⑥_δφ_wide_Li", "f_ins": "축_④_f_ins"}
B2_DIR_WORD = {"larger": "클수록", "smaller": "작을수록"}
#: 휘발 · 분자 산물 목록 (카드 §2 축 ④ 휘발_분자_산물_ED_P1_5 '목록 (결과 전 봉인)' 그대로 · G5 가 순서까지 대조) — Composition 으로 대조
B2_VOLATILE = ("O2", "N2", "Cl2", "Br2", "BrCl", "SO2", "SO3", "H2S", "PH3", "PF5", "PCl3", "POCl3", "SF4", "SF6", "S2Cl2", "SCl2",
               "SOCl2", "BF3", "BCl3", "SiF4", "SiCl4", "GeF4", "GeCl4", "SnCl4", "TiCl4", "VCl4", "AsCl3", "SbCl5", "MoF6", "WF6",
               "SO2Cl2", "PSCl3", "VOCl3", "CrO2Cl2")
#: ⑤ 기체 판 (카드 §2 축 ⑤ 회계 (iii)) — 반응식에 있으면 표시 · 그 부피 0 판은 기록만 · 상대 혼합에 끼면 부피 갈래를 읽지 않는다
B2_GAS = ("O2", "SO2", "SO3", "Cl2", "N2", "H2S", "PH3")
#: 목록 밖 분자 결정 (카드가 예로 든 넷 · '기록만' 표시 — 목록이 아니다 · 판정에 안 쓴다)
B2_MOLECULAR = ("PCl5", "AlCl3", "NbCl5", "I2")
B2_T = {"x": 1e-6, "dE_eV": 1e-5, "tie_dE_eV": 1e-5, "near_kink_eV": 0.010, "g1c": 1e-9, "phi_und": 0.01,
        "anchor_lo_pct": -30.0, "anchor_hi_pct": -10.0, "rho": 0.8, "top_n": 10}
B2_PHYS_TOOLS = ("tools/oxidation/interface_reactivity_v2.py", "tools/oxidation/esw_grand_potential.py", "tools/oxidation/sei_product_gaps.py")
B2_LANES = ("designs_vol", "host_vol", "designs_win", "host_win")
B2_FLAGS = ("축①F1_금속성", "축①F2_반응증가", "축②F1_가수분해증가", "축②F2_H2S증가", "축③F1_Li금속성", "축③F2_Li반응증가",
            "축④F_win_금속성")
#: G5 — 판독기 상수가 카드 본문과 같은지 (이 조각이 카드 문자열에 다 있어야 한다 · 방향 표 · 휘발 목록은 따로 구조로 대조)
B2_CARD_TEXT = ("w_④ = 1/8", "w_⑤ = 1 %p", "w_⑥ = 0.01", "w = 10 meV/atom (축 ① 카드의 '다르다' 문턱)",
                "w = 10 meV/atom (축 ③ 카드의 '다르다' 문턱)", "V = 2.50 · 2.75 · 3.00 · 3.25 · 3.50 · 3.75 · 4.00 · 4.25 V",
                "1 mV 안이면 V − 0.001 V 를 읽고 기록한다", "V_k ≤ V < V_{k+1}", "−30 % ~ −10 %", "φ_und > 0.01",
                "|Δx| ≤ 1e-6 · |ΔdE| ≤ 1e-5 eV/atom", "|ΔdE| ≤ 1e-5 eV/atom 인 kink", "10 meV/atom 안 kink",
                "statistics.quantiles(n=4, method='inclusive')", "ρ ≥ 0.8 만 겹침", "ρ ≤ −0.8 은 '상충'", "≥ 0.8 (G7 과 같은 수)",
                "|Δ| ≤ 1e-9", "{O2 · SO2 · SO3 · Cl2 · N2 · H2S · PH3}", "휘발 몫이 10 % 를 넘으면 그 점은 ⓐ 가 될 수 없다",
                "① → ③ → ⑤ NCM → ⑤ Li → ⑥ Li → ④", "비관 끝 = 모름 축 r = 1 + (줄의 설계 수)",
                "낙관 끝 = 모름 축 r = 1 · 표시 모름이면 무리 A", "표시 모름이면 무리 B", "한 축 이상에서 값이 그 축 동률 폭을 넘게 낫다",
                "문턱 2.0 eV · 0.1 eV · 1 % · 90 % · 10 %", "release onset (max μ | evolution < 0)", "IQR ≥ 그 축의 동률 폭",
                "새 연속 축이 하나도 순위에 못 들어가면 (G4 · G7 · G8) R10 · R11 을 내지 않는다", "같은 조성은 한 줄",
                "CaCl2 ≡ CaS · MgCl2 ≡ MgS", "reduced formula Li6PS5Cl 인 에너지 최저 엔트리",
                "f_ins = 8 점 중 설계 등급이 ⓐ 넓은 갭인 점의 비율", "R6c", "hull 원소에 Cl 이 없으면 원자 부피 판은 해당 없음")


def _b2_mod(name):
    """tools/oxidation 의 물리 도구 모듈 (반응식 파서 · G3b 대조기 · 구간 규칙 — 판독기가 따로 다시 쓰지 않는다)."""
    od = str(ROOT / "tools" / "oxidation")
    if od not in sys.path:
        sys.path.insert(0, od)
    import importlib
    return importlib.import_module(name)


def _b2_has_pm():
    try:
        import pymatgen.core  # noqa: F401
        return True
    except ImportError:
        return False


def _b2_key(f):
    """화학식 → 조성 열쇠 (pymatgen Composition 원자 분율 · interface_reactivity_v2.comp_key_pm)."""
    from pymatgen.core import Composition
    return _b2_mod("interface_reactivity_v2").comp_key_pm(Composition(f))


_B2_KS = {}


def b2_in_list(f, lst):
    """f 의 조성이 목록 lst (화학식들) 의 어느 조성과 같은가 — reduced Composition 대조 (S2Cl2 ≡ MP 'SCl' · 문자열 대조 아님)."""
    k = tuple(lst)
    if k not in _B2_KS:
        _B2_KS[k] = {_b2_key(x) for x in lst}
    try:
        return _b2_key(f) in _B2_KS[k]
    except Exception:
        return False


def b2_product_class(f, gaps):
    """묶음 2 산물 등급 (축 ④ · ⑥) — 휘발 목록이면 'volatile' (넓은 갭 몫에 안 넣는다) · 아니면 축 ③ 규칙 li_product_class 그대로."""
    if b2_in_list(f, B2_VOLATILE):
        return "volatile", "휘발 · 분자 산물 (상온 기체 · 액체 · 카드 목록)"
    return li_product_class(f, gaps)


def _b2_sides(row, rxn):
    """반응식 rxn 의 (좌변, 우변) [(계수, 화학식, Composition)] — 부피 기록의 **정확한 계수** (kink_terms · 같은 실행의 같은 Reaction 객체)
    를 기록 문자열과 대조해서 (interface_reactivity_v2.rxn_exact_sides). 4 유효숫자 문자열 계수로 회계하지 않는다 — 같은 반응도
    정규화가 다르면 반올림이 달라 Li2S ≡ 호스트 (G1c · |Δ| ≤ 1e-9) 가 깨진다. 기록이 없거나 문자열과 다르면 ValueError."""
    kt = (((row.get("volumes") or {}).get("kink_terms") or {}).get(rxn)) if isinstance(row, dict) else None
    if not isinstance(kt, dict) or not isinstance(kt.get("terms"), list):
        raise ValueError("이 반응식의 정확한 계수 기록 (volumes.kink_terms) 이 없다")
    return _b2_mod("interface_reactivity_v2").rxn_exact_sides(rxn, kt["terms"])


def _b2_argy_possible(f, cf):
    """설계 f · 상대 cf 의 hull 원소에 Li6PS5Cl 의 원소 (Li · P · S · Cl) 가 다 있는가 — 같은 hull 에 아지로다이트가 있을 수 있는가
    (카드 개정 2 · 2026-11-11). 판독기가 화학식에서 따로 판정한다 (기록기의 '해당 없음' 사유 문자열을 믿지 않는다)."""
    from pymatgen.core import Composition
    have = {e.symbol for e in Composition(f).elements} | {e.symbol for e in Composition(cf).elements}
    return {e.symbol for e in Composition("Li6PS5Cl").elements} <= have


def b2_argy_problem(f, cf, vol):
    """G2 — 아지로다이트 원자 부피 (⑤ 기록만 판) 의 꼴 (카드 개정 2). None = 정상 · 아니면 사유.
    원소가 다 있으면: 부피가 있어야 하고 '해당 없음' 이 없어야 한다 (예전과 같다 — MP 결손은 거부).
    원소가 모자라면 (Cl 을 F · Br 로 다 바꾼 설계): 아지로다이트 기록이 없어야 하고 '해당 없음' 사유가 있어야 한다 —
    그 설계의 원자 부피 판 ⑤ 는 모름 (주 판은 그대로 · G8 은 두 판이 다 있는 설계만)."""
    ag = vol.get("argyrodite_Li6PS5Cl")
    has_v = isinstance(ag, dict) and isinstance(ag.get("volume_per_atom_A3"), (int, float))
    na = vol.get("argyrodite_not_applicable")
    if _b2_argy_possible(f, cf):
        if not has_v:
            return "아지로다이트 원자 부피 없음"
        if na not in (None, ""):
            return "아지로다이트 원자 부피와 '해당 없음' 사유가 같이 있다"
        return None
    if ag is not None:
        return "hull 원소에 Cl 이 없는데 아지로다이트 기록이 있다"
    if not (isinstance(na, str) and na.strip()):
        return "아지로다이트 원자 부피 없음 (Cl 없는 설계인데 '해당 없음' 사유도 없다)"
    return None


def b2_dv(row, rxn=None, acc="hull"):
    """⑤ ΔV/V [%] = [V(산물) − V(반응물)] / V(반응물) — 그 반응식의 정확한 계수 (닫힌계 · 국소 x*). (값, 세부) | (None, 사유).
    acc 'hull' (주: 반응물 SE · 상대 = 같은 hull 의 평형 상 혼합 원자 부피) · 'atom' (기록만: SE = 아지로다이트 원자 부피) ·
    'gas0' (기록만: 기체 목록 산물 부피 0). 산물 부피 = 같은 hull 안정 엔트리 원자 부피 × 계수 × 원자 수."""
    vol = row.get("volumes") if isinstance(row, dict) else None
    if not (isinstance(vol, dict) and vol.get("ok") is True):
        return None, "부피 기록이 없거나 거부됐다"
    if acc == "atom" and not isinstance((vol.get("argyrodite_Li6PS5Cl") or {}).get("volume_per_atom_A3"), (int, float)):
        return None, "원자 부피 판 해당 없음 — " + str(vol.get("argyrodite_not_applicable") or "아지로다이트 원자 부피가 없다")
    ir = _b2_mod("interface_reactivity_v2")
    rxn = row.get("reaction") if rxn is None else rxn
    try:
        L, R = _b2_sides(row, rxn)
        k1, k2 = _b2_key(row["formula"]), _b2_key(row["cathode_formula"])
        rc = vol["reactants"]
        v1 = float(vol["argyrodite_Li6PS5Cl"]["volume_per_atom_A3"] if acc == "atom" else rc["c1"]["mixture_volume_per_atom_A3"])
        v2 = float(rc["c2"]["mixture_volume_per_atom_A3"])
    except (ValueError, KeyError, TypeError) as ex:
        return None, f"반응식 · 반응물 부피를 못 읽는다 ({type(ex).__name__}: {ex})"
    VR = VSE = 0.0
    for c, f, comp in L:
        k, n = ir.comp_key_pm(comp), c * float(comp.num_atoms)
        if k == k1:
            VR, VSE = VR + n * v1, VSE + n * v1
        elif k == k2:
            VR += n * v2
        else:
            return None, f"좌변 {f} 가 반응물 (SE · 상대) 이 아니다"
    pv, VP, gas = vol.get("products") or {}, 0.0, []
    for c, f, comp in R:
        p = pv.get(comp.reduced_formula) or pv.get(f)
        if not isinstance(p, dict) or not isinstance(p.get("volume_per_atom_A3"), (int, float)):
            return None, f"산물 {f} 의 부피가 없다"
        g = b2_in_list(f, B2_GAS)
        if g:
            gas.append(f)
        VP += c * float(comp.num_atoms) * (0.0 if (acc == "gas0" and g) else float(p["volume_per_atom_A3"]))
    if not VR > 0:
        return None, "반응물 부피가 0 이다"
    return 100.0 * (VP - VR) / VR, {"V_reactants_A3": VR, "V_products_A3": VP, "gas_products": gas,
                                     "dV_per_SE_pct_기록만": (100.0 * (VP - VR) / VSE) if VSE > 0 else None}


def b2_phi(row, rxn=None, gaps=None):
    """⑥ Li 쪽 산물 부피 분율 (카드 §2 축 ⑥ R6a · R6b · R6c) — 산물마다 등급 (b2_product_class · 추적 원소와 상관없이 모든 산물) ·
    부피 = 계수 × 원자 수 × 같은 hull 안정 엔트리 원자 부피. 휘발 산물은 분모에만 (φ_volatile). (사전, None) | (None, 사유)."""
    vol = row.get("volumes") if isinstance(row, dict) else None
    if not (isinstance(vol, dict) and vol.get("ok") is True):
        return None, "부피 기록이 없거나 거부됐다"
    try:
        _, R = _b2_sides(row, row.get("reaction") if rxn is None else rxn)
    except ValueError as ex:
        return None, f"반응식 · 정확한 계수를 못 읽는다 ({ex})"
    pv = vol.get("products") or {}
    V = {"wide": 0.0, "narrow": 0.0, "metallic": 0.0, "undetermined": 0.0, "volatile": 0.0}
    wh = wt = 0.0
    prods = []
    for c, f, comp in R:
        p = pv.get(comp.reduced_formula) or pv.get(f)
        if not isinstance(p, dict) or not isinstance(p.get("volume_per_atom_A3"), (int, float)):
            return None, f"산물 {f} 의 부피가 없다"
        v = c * float(comp.num_atoms) * float(p["volume_per_atom_A3"])
        cls, why = b2_product_class(f, gaps or {})
        V[cls] += v
        host_el = {e.symbol for e in comp.elements} <= AX_HOST_ELEMS
        if cls == "wide":
            if host_el:
                wh += v
            else:
                wt += v
        prods.append({"product": f, "class": cls, "basis": why, "volume_A3": v, "host_elements_only": host_el,
                      "material_id_hull": p.get("material_id"), "material_id_gap": ((gaps or {}).get(f) or {}).get("material_id")})
    tot = sum(V.values())
    if not tot > 0:
        return None, "산물 부피가 0 이다"
    out = {f"phi_{k}": V[k] / tot for k in V}
    out.update({"phi_wide_host_el": wh / tot, "phi_wide_tracked": wt / tot, "V_products_A3": tot, "products": prods})
    return out, None


def b2_kinks(row, q):
    """최소 kink 와 거의 겹치는 kink (|ΔdE| ≤ 1e-5 eV/atom · 카드 §2 축 ⑤ 거의_겹치는_kink) · 10 meV/atom 안 kink (R12) 에서 q(반응식) 값.
    ({min_index, tie: [(i, 값)], near: [(i, 값)]}, None) | (None, 사유). 최소 kink 는 (x · 반응식) 이 같은 kink 하나여야 한다."""
    ks = row.get("kinks") if isinstance(row, dict) else None
    if not isinstance(ks, list) or not ks:
        return None, "kink 기록이 없다"
    x0, d0, r0 = row.get("mixing_x"), row.get("dE_eV_per_atom"), row.get("reaction")
    try:
        hit = [i for i, k in enumerate(ks) if k.get("reaction") == r0 and abs(float(k["x"]) - float(x0)) <= B2_T["x"]]
    except (TypeError, ValueError, KeyError, AttributeError):
        return None, "kink 기록을 못 읽는다"
    if len(hit) != 1:
        return None, f"최소 kink 가 kink 목록에 {len(hit)} 번 있다 (하나여야 한다)"
    tie, near = [], []
    for i, k in enumerate(ks):
        dd = abs(float(k["dE_eV_per_atom"]) - float(d0))
        if dd <= B2_T["near_kink_eV"] + 1e-12:
            near.append((i, q(k["reaction"])))
        if i != hit[0] and dd <= B2_T["tie_dE_eV"] + 1e-12:
            tie.append((i, q(k["reaction"])))
    return {"min_index": hit[0], "tie": tie, "near": near}, None


def b2_row5(row, acc="hull"):
    """한 행 (설계 · 호스트 × 상대) 의 ⑤ — {dv, abs, value (= |ΔV/V| · 모름이면 None), why, n_tie, tie_spread, near_spread}.
    거의 겹치는 kink 의 |ΔV/V| 가 최소 kink 와 w_⑤ 를 넘게 다르면 그 행의 값은 모름 (카드 §2 · ED P2-1)."""
    dv, info = b2_dv(row, None, acc)
    if dv is None:
        return {"dv": None, "abs": None, "value": None, "why": info}
    kk, why = b2_kinks(row, lambda rx: b2_dv(row, rx, acc)[0])
    if kk is None:
        return {"dv": dv, "abs": abs(dv), "value": None, "why": why, **info}
    ta = [None if v is None else abs(v) for _, v in kk["tie"]]
    na = [abs(v) for _, v in kk["near"] if v is not None]
    out = {"dv": dv, "abs": abs(dv), "n_tie": len(ta), "n_near": len(kk["near"]),
           "tie_spread": max((abs(v - abs(dv)) for v in ta if v is not None), default=None),
           "near_spread_기록만": (max(na) - min(na)) if na else None, "n_near_unreadable": sum(1 for _, v in kk["near"] if v is None), **info}
    if any(v is None for v in ta):
        out.update(value=None, why="거의 겹치는 kink 의 ΔV/V 를 못 낸다")
    elif out["tie_spread"] is not None and out["tie_spread"] > B2_W["sv_ncm"]:
        out.update(value=None, why=f"거의 겹치는 kink (|ΔdE| ≤ 1e-5) 와 |ΔV/V| 차 {out['tie_spread']:.3f} %p > w_⑤")
    else:
        out.update(value=abs(dv), why=None)
    return out


def b2_row6(row, gaps):
    """한 행 (설계 · 호스트 × Li) 의 ⑥ — φ 들 + value (= φ_wide · 모름이면 None). φ_und > 0.01 이면 모름 (≤ 0.01 이면 미판정 산물은
    '넓은 갭 아님') · 거의 겹치는 kink 의 φ_wide 가 w_⑥ 를 넘게 다르거나 그 kink 의 φ_und > 0.01 이면 모름."""
    ph, why = b2_phi(row, None, gaps)
    if ph is None:
        return {"value": None, "why": why}
    out = dict(ph)
    if ph["phi_undetermined"] > B2_T["phi_und"]:
        out.update(value=None, why=f"미판정 산물 부피 분율 {ph['phi_undetermined']:.4f} > 0.01")
        return out
    kk, why = b2_kinks(row, lambda rx: b2_phi(row, rx, gaps)[0])
    if kk is None:
        out.update(value=None, why=why)
        return out
    tv = [v for _, v in kk["tie"]]
    nv = [v["phi_wide"] for _, v in kk["near"] if v is not None]
    out.update(n_tie=len(tv), near_spread_기록만=(max(nv) - min(nv)) if nv else None)
    if any(v is None or v["phi_undetermined"] > B2_T["phi_und"] for v in tv):
        out.update(value=None, why="거의 겹치는 kink 의 φ 를 정할 수 없다 (못 읽음 · 미판정 > 0.01)")
    elif tv and max(abs(v["phi_wide"] - ph["phi_wide"]) for v in tv) > B2_W["dphi_li"]:
        out.update(value=None, why="거의 겹치는 kink 와 φ_wide 차 > w_⑥")
    else:
        out.update(value=ph["phi_wide"], why=None)
    return out


def b2_win(row, formula, gaps):
    """④ 격자 전압 8 점 (카드 §2 축 ④ R4a–R4d) — ({'2.50': 점, …}, 요약). 점 = ax_design_class (축 ③ 산물 규칙 · 휘발 목록 ·
    같은 우선순위) · f_ins = ⓐ 점 비율 (한 점이라도 ⓓ · ㉧ · 판독 오류면 모름) · F_win = 어느 점이든 ⓑ (없고 ⓓ · 오류가 있으면 모름)."""
    trk = ax_tracked(formula, "WIN")
    pts = {}
    for V in B2_V:
        key = f"{V:.2f}"
        p = (row.get("by_voltage") or {}).get(key) or {}
        cls, det = ax_design_class({"reaction": p.get("reaction"), "min_kink_at_endpoint": False}, trk, gaps,
                                   classify=b2_product_class, extra_classes=("volatile",))
        lam = None
        if isinstance(p.get("li_released_per_fu"), (int, float)) and isinstance(row.get("n_atoms_fu"), (int, float)) and row["n_atoms_fu"] > 0:
            lam = p["li_released_per_fu"] / row["n_atoms_fu"]
        pts[key] = {"class": cls, "letter": AX_LETTER.get(cls), "fate": det,
                    "volatile_share": {E: d["shares"].get("volatile", 0.0) for E, d in det.items() if isinstance(d, dict) and "shares" in d},
                    "molecular_crystal_기록만": [f for f in (p.get("products") or []) if b2_in_list(f, B2_MOLECULAR)],
                    "lambda_Li_per_atom": lam, "products": p.get("products"), "V_read": p.get("V_read"), "shifted_1mV": p.get("shifted_1mV")}
    cl = [v["class"] for v in pts.values()]
    f_ins = None if any(c in ("undetermined", "na", "fate_error") for c in cl) else sum(c == "wide" for c in cl) / len(B2_V)
    F = True if "metallic" in cl else (None if any(c in ("undetermined", "fate_error") for c in cl) else False)
    return pts, {"tracked": trk, "f_ins": f_ins, "F_win": F, "n_wide": sum(c == "wide" for c in cl), "classes": cl,
                 "f_ins_why": None if f_ins is not None else "한 점 이상 ⓓ 미판정 · ㉧ 해당 없음 · 판독 오류 (R2 — 모름)",
                 "release_onset_V_기록만": row.get("release_onset_V")}


def b2_win_check(row):
    """④ 한 행의 교차 검사 (G1b_④) — 다른 곳 목록. ① 도구가 고른 줄을 profile 에서 구간 규칙 (esw interval_index) 으로 다시 고른다
    ② 그 줄 산물 = 기록 산물 ③ 기록 산물 = GrandPotentialPhaseDiagram 교차 산물 (Composition 열쇠) ④ 반응식 산물 = 기록 산물."""
    esw, ir = _b2_mod("esw_grand_potential"), _b2_mod("interface_reactivity_v2")
    prob = []
    prof = row.get("profile") or []
    try:
        vks = [float(s["V_vs_Li_exact"]) for s in prof]
    except (KeyError, TypeError, ValueError):
        return ["profile 에 V_vs_Li_exact 가 없다"]
    for V in B2_V:
        key = f"{V:.2f}"
        p = (row.get("by_voltage") or {}).get(key)
        if not isinstance(p, dict) or "error" in p:
            prob.append(f"{key} V 점이 없다 · 오류")
            continue
        k, vr, sh = esw.interval_index(vks, V)
        if k is None or k != p.get("row_index") or abs(vr - float(p.get("V_read", -1))) > 1e-9 or bool(sh) != bool(p.get("shifted_1mV")):
            prob.append(f"{key} V: 구간 규칙 줄 {k} ≠ 기록 {p.get('row_index')} (V_read · 1 mV 이동 포함)")
            continue
        try:
            ks = lambda fs: sorted(_b2_key(f) for f in fs if f != "Li")
            mine = ks(e["phase"] for e in prof[k].get("entries") or [])
            rec, gp = ks(p.get("products") or []), ks(p.get("gp_products") or [])
            _, R = ir.rxn_sides_pm(p.get("reaction"))
            rx = sorted(ir.comp_key_pm(c) for _, f, c in R if f != "Li")
        except Exception as ex:
            prob.append(f"{key} V: 산물 · 반응식을 못 읽는다 ({type(ex).__name__})")
            continue
        if mine != rec:
            prob.append(f"{key} V: 구간 줄 산물 ≠ 기록 산물")
        if rec != gp:
            prob.append(f"{key} V: 기록 산물 ≠ GrandPotentialPhaseDiagram 교차 산물")
        if rx != rec:
            prob.append(f"{key} V: 반응식 산물 ≠ 기록 산물")
    return prob


def _b2_jsonl(p, problems, tag):
    rows = []
    if not p.is_file():
        return None
    for i, ln in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not ln.strip():
            continue
        try:
            r = json.loads(ln)
            if not isinstance(r, dict):
                raise ValueError("행이 객체가 아니다")
            rows.append(r)
        except ValueError as e:
            problems.append(f"{tag} {i} 번째 줄을 못 읽는다 ({type(e).__name__})")
    return rows


def b2_load(run_dir):
    """묶음 2 출력 폴더 → 네 갈래 행 · 산물 갭 둘 · manifest · problems (조용히 버리지 않는다)."""
    d, L = Path(run_dir), {"problems": []}
    for k in B2_LANES:
        L[k] = _b2_jsonl(d / f"{k}.jsonl", L["problems"], f"{k}.jsonl")
    for k, nm in (("gaps_win", "product_gaps_win.json"), ("gaps_vol", "product_gaps_vol.json"), ("manifest", "manifest.json")):
        p = d / nm
        try:
            L[k] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
        except ValueError as e:
            L[k] = None
            L["problems"].append(f"{nm} 를 못 읽는다 ({type(e).__name__})")
    return L


def b2_sealed(spec=None):
    """묶음 1 봉인 판독 넷 — sha16 결속 (마감 기록이 적은 값 · 그 기록 본문에도 같은 sha16 이 있어야 한다). ({이름: dict}, 문제 목록)."""
    spec = spec or B2_SEALED
    out, prob = {}, []
    clo = B2_CLOSURE.read_text(encoding="utf-8") if B2_CLOSURE.is_file() else ""
    for k, (p, sha) in spec.items():
        p = Path(p)
        if not p.is_file():
            prob.append(f"{k}: {p.name} 없음")
            continue
        got = hashlib.sha256(p.read_bytes()).hexdigest()[:16]
        if got != sha:
            prob.append(f"{k}: {p.name} sha16 {got} ≠ 봉인 {sha}")
        if spec is B2_SEALED and sha not in clo:
            prob.append(f"{k}: 봉인 sha16 {sha} 가 마감 기록에 없다")
        out[k] = json.loads(p.read_text(encoding="utf-8"))
    return out, prob


def b2_b1_ref():
    """G3b 원자료 (묶음 1 닫힌계 jsonl 넷) · G3 MP 판 (묶음 1 manifest 둘) — {rows, versions, problems}."""
    prob, rows, vers = [], [], set()
    for k, nm in B2_B1_REF:
        got = _b2_jsonl(B2_B1_RAW[k] / nm, prob, nm)
        if got is None:
            prob.append(f"{nm} 없음")
        rows += got or []
    for k, d in B2_B1_RAW.items():
        try:
            m = json.loads((d / "manifest.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            prob.append(f"{k} manifest 를 못 읽는다")
            continue
        for x in (m.get("invocations") or [m]):
            vers |= {x.get("mp_db_version_before"), x.get("mp_db_version_after")}
    return {"rows": rows, "versions": sorted(v for v in vers if v is not None), "has_none": None in vers, "problems": prob}


def _b2_strip(d, path=()):
    if isinstance(d, dict):
        return {k: _b2_strip(v, path + (k,)) for k, v in d.items()
                if not (k == "run_dir" or (path[-2:] == ("gates", "G5") and k == "card_sha256"))}
    if isinstance(d, list):
        return [_b2_strip(x, path) for x in d]
    return d


def _b2_diff(a, b, p="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{p}/{k}: 한쪽에만")
            else:
                _b2_diff(a[k], b[k], f"{p}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{p}: 길이 {len(a)} ≠ {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            _b2_diff(x, y, f"{p}[{i}]", out)
    elif a != b:
        out.append(f"{p}: 봉인 {a!r} ≠ 지금 {b!r}")
    return out


def b2_b1_repro(sealed):
    """묶음 1 재현 (CLAUDE.md 상시 절차 · 카드 §3b 판독기) — 지금 도구로 축 ① · ② · ③ 판독 · 합치기 · +U 사후 민감도를 원자료에서 다시 내서
    봉인 파일과 통째로 비교 (run_dir · G5 카드 sha 만 뺀다 — 카드 본문에 판독 기록이 뒤에 붙었다). {problems, selection, selection_sensitivity}."""
    rt = lambda x: json.loads(json.dumps(x, ensure_ascii=False))
    prob = []
    n = rt(ax_readout(ROOT / sealed["ncm"]["run_dir"]))
    h = hy_readout(ROOT / sealed["hyd"]["run_dir"], ncm=sealed["ncm"])
    h["combination"] = ax_combine(sealed["ncm"], h)
    l_ = li_readout(ROOT / sealed["li"]["run_dir"], ncm=sealed["ncm"], hyd=sealed["hyd"])
    l_["combination"] = ax_combine(sealed["ncm"], sealed["hyd"], l_)
    s_ = sens_plusU(ROOT / sealed["ncm"]["run_dir"], ROOT / sealed["li"]["run_dir"], sealed["hyd"], sealed["ncm"], sealed["li"])
    s_ = {"kind": "post_hoc_sensitivity", "tool": "tools/cascade/analyze_cathode_reactivity.py --sens_plusU_gap",
          "sealed_readouts": {k: "db/properties/" + p.name for k, p in SENS_SEALED.items()}, **s_}
    for tag, a, b in (("축 ①", sealed["ncm"], n), ("축 ②", sealed["hyd"], rt(h)), ("축 ③", sealed["li"], rt(l_)), ("+U 민감도", sealed["sens"], rt(s_))):
        d = _b2_diff(_b2_strip(a), _b2_strip(b))
        prob += [f"{tag} {x}" for x in d[:10]] + ([f"{tag}: 다른 곳 {len(d)}"] if len(d) > 10 else [])
    return {"problems": prob, "selection": rt(l_)["combination"].get("selection"), "selection_sensitivity": rt(s_).get("selection_sensitivity")}


def b2_b1_plusU(sealed):
    """R12 '+U 산물을 MP 갭으로 등급한 판' 의 축 ① · ③ 쪽 — 묶음 1 원자료를 같은 스위치로 다시 판독 (sens_plusU 와 같은 바꿈 · 스위치는 꼭 끈다)."""
    AX_SENS["plusU_by_gap"] = True
    try:
        n = ax_readout(ROOT / sealed["ncm"]["run_dir"])
        l_ = li_readout(ROOT / sealed["li"]["run_dir"], ncm=n, hyd=sealed["hyd"])
    finally:
        AX_SENS["plusU_by_gap"] = False
    return n, l_


def b2_flags(nr, hr, lr, F_win):
    """R8 — (확정 표시, 모름 표시). 묶음 1 여섯 (봉인 판독 그대로) + 축 ④ F_win. 모름 = ⓓ 미판정 · 판독 오류 때문에 정할 수 없는 표시
    (축 ① R2 · 축 ③ R2 · 축 ② H₂S 모름 · 축 ④ 의 점) · ㉧ 해당 없음은 F1 이 정의상 거짓 (모름 아님 · ED P1-3)."""
    fl, unk = [], []
    def put(name, v):
        (fl if v is True else unk if v is None else []).append(name)
    cn, cl = nr.get("class_LNO_half"), lr.get("class")
    put(B2_FLAGS[0], True if cn == "metallic" else (None if cn in ("undetermined", "fate_error") else False))
    put(B2_FLAGS[1], nr["delta_LNO_half_meV"] <= -AX["delta_meV"])
    put(B2_FLAGS[2], bool(hr.get("F1_hyd")))
    put(B2_FLAGS[3], True if hr.get("F2_H2S") else (None if hr.get("unknown") else False))
    put(B2_FLAGS[4], True if cl == "metallic" else (None if cl in ("undetermined", "fate_error") else False))
    put(B2_FLAGS[5], bool(lr.get("F2_Li")))
    put(B2_FLAGS[6], F_win)
    return fl, unk


# ── 순위 기계 (합치는_규칙_묶음_2 R9 · R10 · R11 · R13) — 방향 표 B2_DIR 하나만 읽는다 ─────────────────────────────────────
def b2_better(a, x, y, w):
    """축 a 에서 x 가 y 보다 동률 폭 w 를 **넘게** 낫다 (방향 = B2_DIR · R9 · R11 · G7 · G8 이 이 함수만 쓴다)."""
    return (x - y) > w if B2_DIR[a] == "larger" else (y - x) > w


def b2_aligned(a, v):
    """좋은 방향으로 맞춘 값 (클수록 좋게) — G7 · G8 의 Spearman ρ 는 이 값으로 낸다."""
    return v if B2_DIR[a] == "larger" else -v


def b2_ranks(line, axes, W):
    """R9 — 줄 안에서 r_a(i) = 1 + #{j : 축 a 에서 j 가 i 보다 w_a 를 넘게 낫다}. line = [(열쇠, {축: 값})]."""
    return {k: {a: 1 + sum(1 for _, v2 in line if b2_better(a, v2[a], v[a], W[a])) for a in axes} for k, v in line}


def b2_lex(rv):
    """leximin 비교 열쇠 — 순위 벡터를 나쁜 것 (큰 r) 부터 정렬 (작은 쪽이 앞)."""
    return tuple(sorted(rv.values(), reverse=True))


def b2_positions(lex):
    """동률은 같은 번호 · 다음 번호는 건너뛴다 (1, 2, 2, 4)."""
    return {k: 1 + sum(1 for l2 in lex.values() if l2 < l) for k, l in lex.items()}


def b2_dominates(rj, ri, vj, vi, axes, W):
    """R11 지배 — 모든 순위 축에서 r 이 크지 않고 · 한 축 이상에서 **값** 이 그 축 동률 폭을 넘게 낫다 (순위 벡터만 · ε-지배 아님)."""
    return all(rj[a] <= ri[a] for a in axes) and any(b2_better(a, vj[a], vi[a], W[a]) for a in axes)


def b2_layers(line, ranks, axes, W):
    """R11 비지배 정렬 — {열쇠: 층}. 순환이 생기면 (일어나면 안 된다 · 카드 증명) RuntimeError."""
    vals, left, layer, n = dict(line), [k for k, _ in line], {}, 0
    while left:
        n += 1
        front = [i for i in left if not any(b2_dominates(ranks[j], ranks[i], vals[j], vals[i], axes, W) for j in left if j != i)]
        if not front:
            raise RuntimeError("R11 지배에 순환이 있다 — 일어나면 안 된다 (판독기 결함)")
        for i in front:
            layer[i] = n
        left = [i for i in left if i not in front]
    return layer


def b2_weakest(rv):
    m = max(rv.values())
    return sorted(a for a, r in rv.items() if r == m)


def b2_insert(uv, line, ranks, layers, axes, W, mode):
    """모름 설계 u 를 줄 L 에 끼워 넣은 자리 (R10 · R11 구간 끝 · u 는 남의 r 을 세지 않는다).
    모름 축: 낙관 'opt' → r = 1 · 그 축에서 누구도 u 보다 낫지 않다 / 비관 'pess' → r = 1 + |L| · 누구나 u 보다 넘게 낫다."""
    n = len(line)
    ru = {a: ((1 if mode == "opt" else 1 + n) if uv.get(a) is None else
              1 + sum(1 for _, v in line if b2_better(a, v[a], uv[a], W[a]))) for a in axes}
    lu = b2_lex(ru)
    def bj(a, vj):
        return (mode == "pess") if uv.get(a) is None else b2_better(a, vj[a], uv[a], W[a])
    dom = [k for k, v in line if all(ranks[k][a] <= ru[a] for a in axes) and any(bj(a, v) for a in axes)]
    return {"r": ru, "weakest_axes": b2_weakest(ru), "position": 1 + sum(1 for k, _ in line if b2_lex(ranks[k]) < lu),
            "layer": 1 + max((layers[k] for k in dom), default=0)}


def b2_rank(rows, axes, W=None, vkey="values", top_n=None):
    """R10 약점 순위 · R11 Pareto 층 · R13 선택 — rows = 설계 기록 (comp_key · group 'A'|'B'|'?' · vkey 값 사전).
    줄 = 모든 순위 축에 값이 있고 표시가 확정된 설계 · 같은 조성은 한 줄 · 무리 A 줄 먼저 · 무리 B 줄은 같은 규칙으로 따로 (번호는 A 뒤).
    모름 설계 (축 모름 · 표시 모름 '?') 는 셈에 안 넣고 구간 (낙관 끝 · 비관 끝) 만 · 표시 모름 = 낙관 무리 A · 비관 무리 B."""
    W, top_n = dict(W or B2_W), top_n or B2_T["top_n"]
    units = {}
    for r in rows:
        u = units.setdefault(r["comp_key"], {"key": r["comp_key"], "species": [], "group": r["group"], "vals": {a: r[vkey].get(a) for a in axes}})
        u["species"].append(r["species"])
        if u["group"] != r["group"] or any(u["vals"][a] != r[vkey].get(a) for a in axes):
            raise ValueError(f"같은 조성 {u['species']} 의 무리 · 값이 다르다 (G1c 가 먼저 막아야 한다)")
    known = lambda u: all(u["vals"][a] is not None for a in axes)
    lines = {}
    for g in ("A", "B"):
        L = [(u["key"], u["vals"]) for u in units.values() if u["group"] == g and known(u)]
        rk = b2_ranks(L, axes, W)
        lines[g] = {"line": L, "ranks": rk, "pos": b2_positions({k: b2_lex(rk[k]) for k, _ in L}), "layers": b2_layers(L, rk, axes, W)}
    nA = len(lines["A"]["line"])
    per = {}
    for u in units.values():
        k = u["key"]
        if u["group"] in ("A", "B") and known(u):
            t = lines[u["group"]]
            per[k] = {"species": sorted(u["species"]), "group": u["group"], "in_line": True, "ranks": t["ranks"][k],
                      "weakest_axes": b2_weakest(t["ranks"][k]), "position_in_group": t["pos"][k],
                      "position": t["pos"][k] + (nA if u["group"] == "B" else 0), "pareto_layer": t["layers"][k]}
            continue
        go, gp = ("A" if u["group"] in ("A", "?") else "B"), ("B" if u["group"] in ("B", "?") else "A")
        io = b2_insert(u["vals"], lines[go]["line"], lines[go]["ranks"], lines[go]["layers"], axes, W, "opt")
        ip = b2_insert(u["vals"], lines[gp]["line"], lines[gp]["ranks"], lines[gp]["layers"], axes, W, "pess")
        per[k] = {"species": sorted(u["species"]), "group": u["group"], "in_line": False,
                  "unknown_axes": [a for a in axes if u["vals"][a] is None],
                  "interval": {"optimistic": {"group": go, "position": io["position"] + (nA if go == "B" else 0), "layer": io["layer"],
                                              "r": io["r"], "weakest_axes": io["weakest_axes"]},
                               "pessimistic": {"group": gp, "position": ip["position"] + (nA if gp == "B" else 0), "layer": ip["layer"],
                                               "r": ip["r"], "weakest_axes": ip["weakest_axes"]}}}
    A = lines["A"]
    sel = sorted(s for k, _ in A["line"] for s in per[k]["species"] if A["layers"][k] == 1)
    top = [k for k, _ in A["line"] if A["pos"][k] <= top_n]
    return {"axes": list(axes), "widths": {a: W[a] for a in axes}, "line_A_length": nA, "line_B_length": len(lines["B"]["line"]),
            "per": per, "selection": sel, "layer1_keys": sorted((k for k, _ in A["line"] if A["layers"][k] == 1), key=str),
            "top_keys": sorted(top, key=lambda k: (A["pos"][k], str(k))),
            "top": sorted((s for k in top for s in per[k]["species"]), key=lambda s: s),
            "top_share_of_line_pct": (100.0 * len(top) / nA) if nA else None,
            "dft_resolve_candidates": sorted(({"species": per[u["key"]]["species"], "interval": per[u["key"]]["interval"]}
                                              for u in units.values() if u["group"] == "?"), key=lambda d: d["species"])}


def b2_iqr(vals):
    if len(vals) < 4:
        return None
    q1, _, q3 = statistics.quantiles(vals, n=4, method="inclusive")
    return q3 - q1


def b2_g4(recs, a):
    """G4 — 91 설계 (값 있는 설계) 의 IQR ≥ 동률 폭이면 '갈린다' · 무리 A 안 IQR · 값마다 설계 수 (분포) 기록 (ED P1-2 라)."""
    v = [r["values"][a] for r in recs if r["values"][a] is not None]
    vA = [r["values"][a] for r in recs if r["values"][a] is not None and r["group"] == "A"]
    iqr, iqrA = b2_iqr(v), b2_iqr(vA)
    cnt = {}
    for x in v:
        cnt[round(x, 6)] = cnt.get(round(x, 6), 0) + 1
    return {"n": len(v), "iqr": iqr, "w": B2_W[a], "discriminates": iqr is not None and iqr >= B2_W[a],
            "iqr_group_A_기록만": iqrA, "n_group_A": len(vA), "distribution": [[x, c] for x, c in sorted(cnt.items())],
            "method": "statistics.quantiles(n=4, method='inclusive')"}


def b2_rho(recs, a, b, vkey_b="values", group=None):
    """좋은 방향으로 맞춘 Spearman ρ (G7 · G8) — 두 값이 다 있는 설계 · group 'A' 면 무리 A 안."""
    pr = [(b2_aligned(a, r["values"][a]), b2_aligned(b if vkey_b == "values" else a, r[vkey_b][b]))
          for r in recs if r["values"][a] is not None and r[vkey_b].get(b) is not None and (group is None or r["group"] == group)]
    rho = _spearman([x for x, _ in pr], [y for _, y in pr])
    return rho, len(pr)


def b2_g8(recs, a):
    """G8 (⑤ 회계 강건) — 91 설계에서 주 판 (hull 혼합) · 원자 부피 판 s_V 의 Spearman ρ (좋은 방향) ≥ 0.8 이면 통과 ·
    두 판에서 ⑤ r 이 달라지는 무리 A 설계 수 (같은 조성은 한 줄 · w_⑤)."""
    rho, n = b2_rho(recs, a, a, vkey_b="values_atom")
    A, seen = [], set()
    for r in recs:
        if r["group"] == "A" and r["values"][a] is not None and r["values_atom"].get(a) is not None and r["comp_key"] not in seen:
            seen.add(r["comp_key"])
            A.append(r)
    r1 = b2_ranks([(r["comp_key"], {a: r["values"][a]}) for r in A], (a,), B2_W)
    r2 = b2_ranks([(r["comp_key"], {a: r["values_atom"][a]}) for r in A], (a,), B2_W)
    return {"rho": rho, "n": n, "passes": rho is not None and rho >= B2_T["rho"],
            "n_group_A_rank_differs": sum(1 for r in A if r1[r["comp_key"]][a] != r2[r["comp_key"]][a]), "n_group_A": len(A),
            "n_main_only": sum(1 for r in recs if r["values"][a] is not None and r["values_atom"].get(a) is None)}


def _b2_decision():
    d = json.loads((ROOT / "db" / "governance" / "decisions.json").read_text(encoding="utf-8"))
    x = [y for y in d["decisions"] if y.get("id") == B2_DECISION]
    return (x[0].get("decision_state"), x[0].get("card")) if x else (None, None)


def b2_card_check(card_text):
    """G5 — 카드 본문 조각 · 방향 표 · 휘발 목록이 판독기 상수와 같은가 (결과를 보고 바꾸면 여기서 걸린다)."""
    miss = [t for t in B2_CARD_TEXT if t not in (card_text or "")]
    try:
        c = json.loads(card_text or "")
        dt = c["합치는_규칙_묶음_2"]["방향_표"]
        vl = c["2_그것을_재는_양"]["축_④_작동창_도펀트_행방"]["휘발_분자_산물_ED_P1_5"]["목록 (결과 전 봉인)"]
    except (ValueError, KeyError, TypeError):
        return {"ok": False, "missing_in_card": miss, "why": "카드 JSON 의 방향 표 · 휘발 목록을 못 읽는다"}
    bad_dir = [a for a, k in B2_DIR_CARD.items() if dt.get(k) != B2_DIR_WORD[B2_DIR[a]]]
    bad_vol = list(vl) != list(B2_VOLATILE)
    return {"ok": not miss and not bad_dir and not bad_vol, "missing_in_card": miss, "direction_mismatch": bad_dir,
            "volatile_list_mismatch": bad_vol, "card_sha256": hashlib.sha256((card_text or "").encode("utf-8")).hexdigest()}


def b2_gates_static(L, expected, card_text, decision, sealed, bind_prob, b1_ref, b1_repro):
    """값을 안 보는 게이트 — 결정 · B1 (봉인 결속 · 묶음 1 재현 · 표시 일치) · G1 · G2 · G3 · G3b · G5."""
    G = {"decision": {"ok": decision[0] == "active" and decision[1] == "db/properties/" + B2_CARD.name,
                      "state": decision[0], "card": decision[1]}}
    # B1 — 묶음 1 봉인 판독을 sha 로 결속 · 지금 판독기로 재현 · 봉인 합치기 표시 = 여기서 다시 읽은 표시
    fc = []
    try:
        nd, hd, ld = ({x["species"]: x for x in sealed[k]["rows"]} for k in ("ncm", "hyd", "li"))
        for c in (sealed["li"].get("combination") or {}).get("rows") or []:
            s_ = c["species"]
            fl, _ = b2_flags(nd[s_], hd[s_], ld[s_], False)
            if fl != list(c.get("flags") or []):
                fc.append(f"{s_}: 봉인 합치기 표시 {c.get('flags')} ≠ 다시 읽은 표시 {fl}")
        miss1 = sorted(set(expected) - (set(nd) & set(hd) & set(ld)))
        if miss1:
            fc.append(f"봉인 판독에 없는 설계 {miss1[:5]}")
        for k, g in (("ncm", "G4"), ("li", "G4")):
            if not sealed[k]["gates"].get(g, {}).get("discriminates"):
                fc.append(f"봉인 판독 {k} {g} 가 '갈린다' 가 아니다 (축 ① · ③ 이 순위 축이 될 수 없다)")
        if sealed["li"]["gates"].get("G7", {}).get("overlap") is not False:
            fc.append("봉인 축 ③ G7 이 '안 겹침' 이 아니다")
    except (KeyError, TypeError) as ex:
        fc.append(f"봉인 판독을 못 읽는다 ({type(ex).__name__}: {ex})")
    G["B1"] = {"ok": not bind_prob and not b1_repro["problems"] and not fc, "binding_problems": bind_prob,
               "reproduction_problems": b1_repro["problems"][:20], "flag_consistency_problems": fc[:20],
               "selection_bundle1": b1_repro.get("selection"), "selection_bundle1_plusU_sensitivity": b1_repro.get("selection_sensitivity")}
    # G1 — manifest · 실행 사이 물리 도구 sha 같음 · 두 갈래 (vol · win) 실행
    man = L.get("manifest") if isinstance(L.get("manifest"), dict) else {}
    miss = [k for k in AX_MANIFEST_KEYS if man.get(k) in (None, "", [], {})]
    invs = man.get("invocations") if isinstance(man.get("invocations"), list) and man.get("invocations") else []
    if not invs:
        miss.append("invocations")
    for t in B2_PHYS_TOOLS:
        v = {(x.get("tools_sha16") or {}).get(t) for x in invs if isinstance(x, dict)}
        if len(v) != 1 or None in v:
            miss.append(f"물리 도구 sha 가 실행마다 다르거나 없다 ({t})")
    axes_run = {x.get("axis") for x in invs if isinstance(x, dict)}
    if not {"vol", "win"} <= axes_run:
        miss.append(f"실행 기록에 vol · win 두 갈래가 다 없다 ({sorted(a for a in axes_run if a)})")
    lanes = man.get("lanes") if isinstance(man.get("lanes"), dict) else {}
    bad_l = [k for k in B2_LANES if not isinstance(lanes.get(k), dict) or lanes[k].get("rc") != 0]
    if bad_l:
        miss.append(f"갈래 rc ≠ 0 또는 없음 {bad_l}")
    G["G1"] = {"ok": not miss and not L["problems"], "missing": miss, "load_problems": L["problems"][:10], "n_invocations": len(invs)}
    # G3 — 모든 실행의 MP 판 = 묶음 1 원자료 판
    vs = {x.get(k) for x in invs if isinstance(x, dict) for k in ("mp_db_version_before", "mp_db_version_after")}
    ref = set(b1_ref["versions"])
    G["G3"] = {"ok": bool(vs) and None not in vs and len(ref) == 1 and not b1_ref["has_none"] and vs == ref
                     and man.get("same_mp_version") is True,
               "new_versions": sorted(v for v in vs if v), "bundle1_versions": sorted(ref)}
    # G2 — 완결성 (91 + 호스트 × 두 갈래 · 조성 · 부피 · 갭 열쇠)
    exp = dict(expected)
    exp["HOST"] = "Li6PS5Cl"
    prob = [f"{k}.jsonl 없음" for k in B2_LANES if L.get(k) is None]
    ixv = ax_index((L.get("designs_vol") or []) + (L.get("host_vol") or []))
    ixw = ax_index((L.get("designs_win") or []) + (L.get("host_win") or []))
    gv = (L.get("gaps_vol") or {}).get("gaps") if isinstance(L.get("gaps_vol"), dict) else None
    gw = (L.get("gaps_win") or {}).get("gaps") if isinstance(L.get("gaps_win"), dict) else None
    if not isinstance(gv, dict):
        prob.append("product_gaps_vol.json 이 없거나 꼴이 아니다 (Li 쪽 kink 산물 갭 조회가 안 돌았다)")
    if not isinstance(gw, dict):
        prob.append("product_gaps_win.json 이 없거나 꼴이 아니다 (창 산물 갭 조회가 안 돌았다)")
    ir = _b2_mod("interface_reactivity_v2")
    for sp, f in sorted(exp.items()):
        for cat, cf in B2_PARTNERS.items():
            rs = ixv.get((sp, cat)) or []
            if len(rs) != 1 or not _ax_ok(rs[0]):
                prob.append(f"{sp} × {cat}: 행 {len(rs)} 개 · 정상 {sum(1 for r in rs if _ax_ok(r))}")
                continue
            r = rs[0]
            if r.get("formula") != f or r.get("cathode_formula") != cf:
                prob.append(f"{sp} × {cat}: 조성 {r.get('formula')} · 상대 {r.get('cathode_formula')} ≠ 대상 {f} · {cf}")
            vol = r.get("volumes")
            if not (isinstance(vol, dict) and vol.get("ok") is True):
                prob.append(f"{sp} × {cat}: 부피 기록이 없거나 거부 ({(vol or {}).get('refused', ['없음'])[:2] if isinstance(vol, dict) else '없음'})")
                continue
            if not isinstance(r.get("kinks"), list) or not r["kinks"]:
                prob.append(f"{sp} × {cat}: kink 목록이 없다")
                continue
            try:
                ps = {c.reduced_formula for k in r["kinks"] for _, _, c in ir.rxn_sides_pm(k["reaction"])[1]}
                ps |= {c.reduced_formula for _, _, c in ir.rxn_sides_pm(r["reaction"])[1]}
                rk = {_b2_key(f), _b2_key(cf)}
                odd = sorted({ff for rx in [r["reaction"]] + [k["reaction"] for k in r["kinks"]]
                              for _, ff, c in ir.rxn_sides_pm(rx)[0] if ir.comp_key_pm(c) not in rk})
            except (ValueError, KeyError, TypeError):
                prob.append(f"{sp} × {cat}: kink 반응식을 못 읽는다")
                continue
            if odd:
                prob.append(f"{sp} × {cat}: 좌변에 반응물 (SE · 상대) 이 아닌 항 {odd[:3]}")
            nov = sorted(p for p in ps if p not in (vol.get("products") or {}))
            if nov:
                prob.append(f"{sp} × {cat}: 산물 구조 부피 없음 {nov[:4]}")
            kt = vol.get("kink_terms") if isinstance(vol.get("kink_terms"), dict) else {}
            not_t = [k.get("reaction") for k in r["kinks"] if k.get("reaction") not in kt] + ([] if r["reaction"] in kt else ["(최소 kink)"])
            if not_t:
                prob.append(f"{sp} × {cat}: 정확한 계수 기록 (kink_terms) 없는 반응식 {len(not_t)}")
            for t in ("c1", "c2"):
                if not isinstance(((vol.get("reactants") or {}).get(t) or {}).get("mixture_volume_per_atom_A3"), (int, float)):
                    prob.append(f"{sp} × {cat}: 반응물 {t} 부피 없음")
            ap = b2_argy_problem(f, cf, vol)
            if ap:
                prob.append(f"{sp} × {cat}: {ap}")
            if cat == "Li" and isinstance(gv, dict):
                nog = sorted(p for p in ps if p != "Li" and p not in gv)
                if nog:
                    prob.append(f"{sp} × Li: Li 쪽 산물 갭 조회 없음 {nog[:4]}")
        rs = ixw.get((sp, "WIN")) or []
        if len(rs) != 1 or "error" in rs[0] or rs[0].get("mode") != "grand_potential_window":
            prob.append(f"{sp} × 창: 정상 행 하나가 아니다 ({len(rs)})")
            continue
        r = rs[0]
        if r.get("formula") != f:
            prob.append(f"{sp} × 창: 조성 {r.get('formula')} ≠ 대상 {f}")
        bv = r.get("by_voltage") or {}
        for V in B2_V:
            p = bv.get(f"{V:.2f}")
            if not isinstance(p, dict) or "error" in p or not isinstance(p.get("reaction"), str):
                prob.append(f"{sp} × 창 {V:.2f} V: 점이 없다 · 오류")
                continue
            if isinstance(gw, dict):
                nog = sorted(x for x in (p.get("products") or []) if x != "Li" and x not in gw)
                if nog:
                    prob.append(f"{sp} × 창 {V:.2f} V: 산물 갭 조회 없음 {nog[:4]}")
    extra = sorted({k[0] for k in list(ixv) + list(ixw)} - set(exp))
    if extra:
        prob.append(f"카드에 없는 종 {extra[:5]}")
    G["G2"] = {"ok": not prob, "n_problems": len(prob), "problems": prob[:30], "n_expected": len(exp)}
    # G3b — 부피 갈래 최소 kink 반응식 · x* · dE = 묶음 1 원자료 (interface_reactivity_v2.closed_repro_compare)
    keys = [(sp, cat) for sp in exp for cat in B2_PARTNERS]
    g3b = ir.closed_repro_compare((L.get("designs_vol") or []) + (L.get("host_vol") or []), b1_ref["rows"],
                                  labels=tuple(B2_PARTNERS), expected=keys)
    G["G3b"] = {**g3b, "ok": bool(g3b["ok"]) and not b1_ref["problems"] and g3b["n_keys"] == len(exp) * len(B2_PARTNERS),
                "ref_problems": b1_ref["problems"][:5]}
    G["G5"] = b2_card_check(card_text)
    return G


def b2_design_values(L, expected, sealed, gaps_vol, gaps_win):
    """설계 · 호스트 기록 — ④ ⑤ ⑥ 값 (주 · 기록만 판) · 축 ① · ③ 봉인 값 · 표시 · 무리. G2 를 지난 뒤에만 부른다."""
    ixv = ax_index((L["designs_vol"] or []) + (L["host_vol"] or []))
    ixw = ax_index((L["designs_win"] or []) + (L["host_win"] or []))
    def five(sp):
        return {cat: {acc: b2_row5(ixv[(sp, cat)][0], acc) for acc in ("hull", "atom", "gas0")} for cat in B2_PARTNERS}
    host = {"w5": five("HOST"), "w6": b2_row6(ixv[("HOST", "Li")][0], gaps_vol)}
    hp, hs = b2_win(ixw[("HOST", "WIN")][0], "Li6PS5Cl", gaps_win)
    host.update(w4_points=hp, w4=hs, win_row=ixw[("HOST", "WIN")][0])
    nd, hd, ld = ({x["species"]: x for x in sealed[k]["rows"]} for k in ("ncm", "hyd", "li"))
    recs = []
    for sp in sorted(expected):
        f = expected[sp]
        w5 = five(sp)
        w6 = b2_row6(ixv[(sp, "Li")][0], gaps_vol)
        pts, w4 = b2_win(ixw[(sp, "WIN")][0], f, gaps_win)
        def sv(cat, acc, signed=False):
            a, b = w5[cat][acc], host["w5"][cat][acc]
            if a.get("value") is None or b.get("value") is None:
                return None
            return (a["dv"] - b["dv"]) if signed else (a["value"] - b["value"])
        dphi = None if (w6.get("value") is None or host["w6"].get("value") is None) else w6["value"] - host["w6"]["value"]
        fl, unk = b2_flags(nd[sp], hd[sp], ld[sp], w4["F_win"])
        wr = ixw[(sp, "WIN")][0]
        hr_ = host["win_row"]
        dl = {}
        for V in B2_V:
            a, b = pts[f"{V:.2f}"]["lambda_Li_per_atom"], hp[f"{V:.2f}"]["lambda_Li_per_atom"]
            dl[f"{V:.2f}"] = None if (a is None or b is None) else a - b
        on, onh = wr.get("release_onset_V"), hr_.get("release_onset_V")
        recs.append({
            "species": sp, "formula": f, "comp_key": _b2_key(f), "flags": fl, "flags_unknown": unk,
            "group": "B" if fl else ("?" if unk else "A"),
            "class_ncm_bundle1": nd[sp].get("class_LNO_half"), "class_li_bundle1": ld[sp].get("class"),
            "values": {"d_ncm": nd[sp]["delta_LNO_half_meV"], "d_li": ld[sp]["delta_Li_meV"], "sv_ncm": sv("LNO_half", "hull"),
                       "sv_li": sv("Li", "hull"), "dphi_li": dphi, "f_ins": w4["f_ins"],
                       "sv_ncm_signed": sv("LNO_half", "hull", True), "sv_li_signed": sv("Li", "hull", True)},
            "values_atom": {"sv_ncm": sv("LNO_half", "atom"), "sv_li": sv("Li", "atom")},
            "values_gas0": {"sv_ncm": sv("LNO_half", "gas0"), "sv_li": sv("Li", "gas0")},
            "record_only": {"sv_ncm_LNO_full_pp": sv("LNO_full", "hull"), "dphi_met_Li": (None if w6.get("phi_metallic") is None or
                            host["w6"].get("phi_metallic") is None else w6["phi_metallic"] - host["w6"]["phi_metallic"]),
                            "dphi_wide_host_el_Li": (None if dphi is None else w6["phi_wide_host_el"] - host["w6"]["phi_wide_host_el"]),
                            "dphi_wide_tracked_Li": (None if dphi is None else w6["phi_wide_tracked"] - host["w6"]["phi_wide_tracked"]),
                            "d_lambda_by_V": dl, "release_onset_shift_V": None if (on is None or onh is None) else on - onh,
                            "sv_near_spread_LNO_half_pp": w5["LNO_half"]["hull"].get("near_spread_기록만"),
                            "sv_near_spread_Li_pp": w5["Li"]["hull"].get("near_spread_기록만"),
                            "phi_near_spread_Li": w6.get("near_spread_기록만")},
            "w5": w5, "w6": w6, "w4": w4, "w4_points": pts})
    return host, recs


def b2_gates_values(L, expected, host, recs, sealed):
    """값을 쓰는 막는 게이트 — G1b (⑤ 앵커 · 상대 혼합 기체 · ④ 앵커 · 교차 · 구간 재현) · G1c (Li2S ≡ 호스트 · 같은 조성 · 원자 보존)."""
    ir = _b2_mod("interface_reactivity_v2")
    G = {}
    a5 = host["w5"]["Li"]["hull"]
    gas_p = []
    for r in (L["designs_vol"] or []) + (L["host_vol"] or []):
        dec = ((((r.get("volumes") or {}).get("reactants") or {}).get("c2") or {}).get("decomposition") or [])
        g = [d.get("phase") for d in dec if b2_in_list(d.get("phase", ""), B2_GAS)]
        if g:
            gas_p.append(f"{r.get('species')} × {r.get('cathode')}: {g}")
    ok5 = a5.get("dv") is not None and a5["dv"] < 0 and B2_T["anchor_lo_pct"] <= a5["dv"] <= B2_T["anchor_hi_pct"]
    hw, hp = host["win_row"], host["w4_points"]
    rel_all = all(isinstance(((hw.get("by_voltage") or {}).get(f"{V:.2f}") or {}).get("li_released_per_fu"), (int, float))
                  and hw["by_voltage"][f"{V:.2f}"]["li_released_per_fu"] > 1e-9 for V in B2_V)
    onset = hw.get("release_onset_V")
    licl = any(_b2_key(f) == _b2_key("LiCl") for f in (hp["2.50"]["products"] or []))
    xc = []
    for r in (L["designs_win"] or []) + (L["host_win"] or []):
        xc += [f"{r.get('species')}: {x}" for x in b2_win_check(r)]
    ok4 = rel_all and isinstance(onset, (int, float)) and onset < B2_V[0] and licl and not xc
    h425 = hp["4.25"]["products"] or []
    G["G1b"] = {"ok": bool(ok5 and not gas_p and ok4),
                "⑤_host_Li_dV_pct": a5.get("dv"), "⑤_anchor_window_pct": [B2_T["anchor_lo_pct"], B2_T["anchor_hi_pct"]], "⑤_ok": bool(ok5),
                "⑤_partner_mixture_gas": gas_p[:10],
                "④_host_releases_Li_all_8": rel_all, "④_host_release_onset_V": onset, "④_host_LiCl_at_2.50": licl,
                "④_crosscheck_problems": xc[:20], "④_n_crosscheck_problems": len(xc), "④_ok": bool(ok4),
                "기록만_host_4.25V_products": h425,
                "기록만_host_4.25V_has_Li_phase": any(any(e == "Li" for e, _ in _b2_key(f)) for f in h425),
                "기록만_host_LNO_half_dV_pct": host["w5"]["LNO_half"]["hull"].get("dv")}
    # G1c
    prob = []
    hk = _b2_key("Li6PS5Cl")
    same_h = [r for r in recs if r["comp_key"] == hk]
    if "Li2S" in expected and not any(r["species"] == "Li2S" for r in same_h):
        prob.append("Li2S 설계의 조성이 호스트 (Cl4Li24P4S20 ≡ Li6PS5Cl) 와 다르다")
    def num_eq(a, b):
        if a is None or b is None:
            return a is None and b is None
        return abs(a - b) <= B2_T["g1c"]
    for r in same_h:
        for cat in B2_PARTNERS:
            for acc in ("hull", "atom", "gas0"):
                if not num_eq(r["w5"][cat][acc].get("dv"), host["w5"][cat][acc].get("dv")):
                    prob.append(f"{r['species']} ≢ 호스트: ⑤ {cat} {acc}")
        for k in ("phi_wide", "phi_metallic", "phi_undetermined", "phi_volatile"):
            if not num_eq(r["w6"].get(k), host["w6"].get(k)):
                prob.append(f"{r['species']} ≢ 호스트: ⑥ {k}")
        for V in B2_V:
            a, b = r["w4_points"][f"{V:.2f}"], host["w4_points"][f"{V:.2f}"]
            if a["class"] != b["class"] or not num_eq(a["lambda_Li_per_atom"], b["lambda_Li_per_atom"]) \
                    or sorted(map(_b2_key, a["products"] or [])) != sorted(map(_b2_key, b["products"] or [])):
                prob.append(f"{r['species']} ≢ 호스트: ④ {V:.2f} V")
        if r["w4"]["f_ins"] != host["w4"]["f_ins"] or r["w4"]["F_win"] != host["w4"]["F_win"] \
                or not num_eq(r["w4"]["release_onset_V_기록만"], host["w4"]["release_onset_V_기록만"]):
            prob.append(f"{r['species']} ≢ 호스트: ④ f_ins · F_win · 개시")
    groups = {}
    for r in recs:
        groups.setdefault(r["comp_key"], []).append(r)
    nd, hd, ld = ({x["species"]: x for x in sealed[k]["rows"]} for k in ("ncm", "hyd", "li"))
    dup = []
    for ck, rs in groups.items():
        if len(rs) < 2:
            continue
        dup.append(sorted(r["species"] for r in rs))
        a = rs[0]
        for b in rs[1:]:
            for k in a["values"]:
                if not num_eq(a["values"][k], b["values"][k]):
                    prob.append(f"{a['species']} ≢ {b['species']}: {k}")
            for vk in ("values_atom", "values_gas0", "record_only"):
                if json.dumps(a[vk], sort_keys=True, default=str) != json.dumps(b[vk], sort_keys=True, default=str):
                    prob.append(f"{a['species']} ≢ {b['species']}: {vk}")
            if (a["flags"], a["flags_unknown"]) != (b["flags"], b["flags_unknown"]):
                prob.append(f"{a['species']} ≢ {b['species']}: 표시")
            if a["w4"]["classes"] != b["w4"]["classes"]:
                prob.append(f"{a['species']} ≢ {b['species']}: ④ 등급")
            for k_, dd in (("delta_LNO_half_meV", nd), ("delta_hyd_meV", hd), ("delta_Li_meV", ld)):
                if dd[a["species"]].get(k_) != dd[b["species"]].get(k_):
                    prob.append(f"{a['species']} ≢ {b['species']}: 묶음 1 {k_}")
    nb, worst, worst_x = 0, 0.0, 0.0
    for r in (L["designs_vol"] or []) + (L["host_vol"] or []):
        for rx in [r.get("reaction")] + [k.get("reaction") for k in r.get("kinks") or []]:
            ok_, w_, why = ir.rxn_balance_pm(rx)
            nb += 1
            worst = max(worst, w_ or 0.0)
            if not ok_:
                prob.append(f"{r.get('species')} × {r.get('cathode')}: 원자 보존 ({why})")
            try:
                Lx, Rx = _b2_sides(r, rx)
                el = {}
                for sgn, side in ((1.0, Lx), (-1.0, Rx)):
                    for c, _, comp in side:
                        for e, n_ in comp.items():
                            el.setdefault(e.symbol, [0.0, 0.0])[0 if sgn > 0 else 1] += c * float(n_)
                wx = max((abs(a - b) / max(abs(a), abs(b)) for a, b in el.values() if max(abs(a), abs(b)) > 0), default=0.0)
                worst_x = max(worst_x, wx)
                if wx > 1e-8:
                    prob.append(f"{r.get('species')} × {r.get('cathode')}: 정확한 계수 원자 보존 {wx:.2e} > 1e-8")
            except ValueError as ex:
                prob.append(f"{r.get('species')} × {r.get('cathode')}: 정확한 계수를 못 읽는다 ({ex})")
    for r in (L["designs_win"] or []) + (L["host_win"] or []):
        rxs = [v.get("reaction") for v in (r.get("by_voltage") or {}).values()] + [s.get("reaction") for s in r.get("profile") or []]
        for rx in rxs:
            ok_, w_, why = ir.rxn_balance_pm(rx)
            nb += 1
            worst = max(worst, w_ or 0.0)
            if not ok_:
                prob.append(f"{r.get('species')} × 창: 원자 보존 ({why})")
    G["G1c"] = {"ok": not prob, "problems": prob[:30], "n_problems": len(prob), "same_as_host": [r["species"] for r in same_h],
                "same_composition_groups": sorted(dup), "n_reactions_checked": nb, "worst_relative_imbalance_string": worst,
                "worst_relative_imbalance_exact": worst_x,
                "rule": "Li2S ≡ 호스트 · 같은 조성 설계 ≡ (모든 축) · 반응식 원자 보존 (pymatgen Composition · 문자열 1e-3 · 정확한 계수 1e-8 상대)"}
    return G


def b2_admission(recs, sealed):
    """R7 · G4 · G8 · G7 — 순서 (① → ③ → ⑤NCM → ⑤Li → ⑥Li → ④) 대로 새 축을 넣는다. (순위 축, 게이트 기록)."""
    adm = [a for a, k in (("d_ncm", "ncm"), ("d_li", "li")) if sealed[k]["gates"].get("G4", {}).get("discriminates")]
    G4, G7, G8 = {}, {"d_li_vs_d_ncm_bundle1": sealed["li"]["gates"].get("G7")}, {}
    for a in B2_NEW:
        G4[a] = b2_g4(recs, a)
        if a in ("sv_ncm", "sv_li"):
            G8[a] = b2_g8(recs, a)
        rh = {}
        for b in adm:
            rho, n = b2_rho(recs, a, b)
            rA, nA = b2_rho(recs, a, b, group="A")
            rh[b] = {"rho_aligned": rho, "n": n, "rho_aligned_group_A_기록만": rA, "n_group_A": nA,
                     "overlap": None if rho is None else rho >= B2_T["rho"], "conflict": None if rho is None else rho <= -B2_T["rho"]}
        ok = (G4[a]["discriminates"] and (a not in G8 or G8[a]["passes"]) and all(v["rho_aligned"] is not None for v in rh.values())
              and not any(v["overlap"] for v in rh.values()))
        G7[a] = {"vs_admitted": rh, "admitted": bool(ok), "conflicts": [b for b, v in rh.items() if v["conflict"]],
                 "why_not": None if ok else ("G4 — 못 가른다" if not G4[a]["discriminates"] else
                                             "G8 — 두 회계 판 순위가 다르다" if a in G8 and not G8[a]["passes"] else
                                             "G7 — 이미 들어간 축과 겹친다 (ρ ≥ 0.8)" if any(v["overlap"] for v in rh.values()) else "G7 — ρ 를 못 낸다")}
        if ok:
            adm.append(a)
    return adm, {"G4": G4, "G7": G7, "G8": G8}


def b2_r12(recs, axes, main, plus_u=None):
    """R12 강건성 (기록만) — 판마다 무리 A 상위 10 겹침 · 선택. 판은 순위 축 집합을 그대로 두고 그 판이 바꾸는 것 하나만 바꾼다."""
    top0 = set(main["top_keys"])
    def summ(r):
        return {"axes": r["axes"], "widths": r["widths"], "line_A_length": r["line_A_length"], "top": r["top"],
                "overlap_top_with_main": len(top0 & set(r["top_keys"])), "selection": r["selection"]}
    out = {"leave_one_axis_out": {a: summ(b2_rank(recs, [x for x in axes if x != a])) for a in axes},
           "all_widths_x0.5": summ(b2_rank(recs, axes, {a: B2_W[a] * 0.5 for a in axes})),
           "all_widths_x2": summ(b2_rank(recs, axes, {a: B2_W[a] * 2.0 for a in axes})),
           "one_width_at_a_time": {f"{a}_x{f}": summ(b2_rank(recs, axes, {**B2_W, a: B2_W[a] * f}))
                                   for a in axes if a in B2_NEW for f in (0.5, 2.0)},
           "pareto_layer1_vs_top": {"layer1": main["selection"], "top": main["top"],
                                    "overlap": len(set(main["layer1_keys"]) & top0)}}
    sv = [a for a in axes if a in ("sv_ncm", "sv_li")]
    if sv:
        sg_axes = [a + "_signed" if a in sv else a for a in axes]
        out["signed_dV_Xin_Li_기록만"] = summ(b2_rank(recs, sg_axes, {**B2_W, **{a + "_signed": B2_W[a] for a in sv}}))
        out["gas0"] = summ(b2_rank([{**r, "values": {**r["values"], **{a: r["values_gas0"][a] for a in sv}}} for r in recs], axes))
        out["atom_volume"] = summ(b2_rank([{**r, "values": {**r["values"], **{a: r["values_atom"][a] for a in sv}}} for r in recs], axes))
        out["atom_volume"]["n_designs_main_only"] = sum(1 for r in recs if any(r["values"][a] is not None and r["values_atom"].get(a) is None
                                                                                for a in sv))
    else:
        out["signed_dV_Xin_Li_기록만"] = out["gas0"] = out["atom_volume"] = {"why": "⑤ 가 순위 축이 아니다"}
    if plus_u is not None:
        out["plusU_by_gap"] = summ(b2_rank(plus_u, axes))
    return out


def b2_readout(run_dir, expected=None, card_text=None, decision=None, sealed=None, b1_ref=None, b1_repro=None, plus_u_b1=None):
    """카드 §2 · §4 · 합치는_규칙_묶음_2 대로 판독 — 막는 게이트 (결정 · B1 · G1 · G1b · G1c · G2 · G3 · G3b · G5) 하나라도 불통과면
    표를 내지 않는다 · 새 연속 축이 하나도 순위에 못 들면 (G4 · G7 · G8) R10 · R11 · R12 · R13 을 내지 않는다 (§9).
    expected · card_text · decision · sealed · b1_ref · b1_repro · plus_u_b1 는 selftest 용 (기본 = 저장소의 진짜 파일)."""
    res = {"card": "db/properties/" + B2_CARD.name, "decision": B2_DECISION, "run_dir": str(run_dir),
           "constants": {"widths": B2_W, "directions": {a: B2_DIR[a] for a in B2_AXES}, "voltages_V": list(B2_V),
                         "volatile_list": list(B2_VOLATILE), "gas_list": list(B2_GAS), "thresholds": B2_T},
           "⛔": "상대값 · 등급 · 순위 (줄 안 상대 위치) 만 — 순위는 DFT 확인 후보 목록이지 결론이 아니다 (R13) · MP 갭 · 부피는 외부 PBE 값"}
    if not _b2_has_pm():
        res.update(blocking=["pymatgen"], **{"⛔_표_없음": "pymatgen 이 없다 — Composition 대조 없이 판독하지 않는다"})
        return res
    L = b2_load(run_dir)
    expected = ax_roster() if expected is None else expected
    card_text = B2_CARD.read_text(encoding="utf-8") if card_text is None else card_text
    decision = _b2_decision() if decision is None else decision
    bind = []
    if sealed is None:
        sealed, bind = b2_sealed()
    b1_ref = b2_b1_ref() if b1_ref is None else b1_ref
    b1_repro = b2_b1_repro(sealed) if b1_repro is None else b1_repro
    G = b2_gates_static(L, expected, card_text, decision, sealed, bind, b1_ref, b1_repro)
    recs = host = None
    if G["G2"]["ok"]:
        gv, gw = L["gaps_vol"]["gaps"], L["gaps_win"]["gaps"]
        host, recs = b2_design_values(L, expected, sealed, gv, gw)
        G.update(b2_gates_values(L, expected, host, recs, sealed))
    else:
        G["G1b"] = G["G1c"] = {"ok": False, "why": "G2 불통과 — 값을 내지 않는다 (부분 판독 금지)"}
    res["gates"] = G
    res["blocking"] = [k for k in ("decision", "B1", "G1", "G1b", "G1c", "G2", "G3", "G3b", "G5") if not G[k]["ok"]]
    if res["blocking"]:
        res["⛔_표_없음"] = f"막는 게이트 불통과 {res['blocking']} — 판독하지 않는다 (멈춘다 · 닫는 것이 아니다 · 카드 §9)"
        return res
    adm, gg = b2_admission(recs, sealed)
    G.update(gg)
    new_in = [a for a in adm if a in B2_NEW]
    res["axes_ranking"] = adm
    res["host"] = {"w5": host["w5"], "w6": {k: v for k, v in host["w6"].items() if k != "products"}, "w4": host["w4"]}
    cnt = {"A": 0, "B": 0, "?": 0}
    for r in recs:
        cnt[r["group"]] += 1
    res["summary"] = {"n_designs": len(recs), "groups": cnt, "n_F_win": sum(1 for r in recs if B2_FLAGS[6] in r["flags"]),
                      "n_F_win_unknown": sum(1 for r in recs if B2_FLAGS[6] in r["flags_unknown"]), "new_axes_in_ranking": new_in}
    if not new_in:
        res["ranking"] = None
        res["⛔_순위_없음"] = "새 연속 축이 하나도 순위에 못 들었다 (G4 · G7 · G8) — R10 · R11 을 내지 않는다 (카드 §9 · 축 ① · ③ 만의 순위는 묶음 1 마감의 '⛔ 순위를 매겨 보려는 것')"
        res["rows"] = [{k: r[k] for k in ("species", "formula", "group", "flags", "flags_unknown", "values", "record_only")} for r in recs]
        return res
    main_ = b2_rank(recs, adm)
    pu = b2_plus_u_rows(L, sealed, recs, plus_u_b1)
    res["ranking"] = {k: v for k, v in main_.items() if k != "per"}
    res["R12"] = b2_r12(recs, adm, main_, pu)
    per = main_["per"]
    res["rows"] = []
    for r in recs:
        p = per[r["comp_key"]]
        res["rows"].append({**{k: r[k] for k in ("species", "formula", "group", "flags", "flags_unknown", "values", "values_atom",
                                                 "values_gas0", "record_only", "class_ncm_bundle1", "class_li_bundle1")},
                            "unknown_why": {a: w for a, w in (("sv_ncm", r["w5"]["LNO_half"]["hull"].get("why")), ("sv_li", r["w5"]["Li"]["hull"].get("why")),
                                                              ("dphi_li", r["w6"].get("why")), ("f_ins", r["w4"].get("f_ins_why"))) if w},
                            "same_composition_as": [s for s in p["species"] if s != r["species"]],
                            **{k: p.get(k) for k in ("in_line", "ranks", "weakest_axes", "position", "position_in_group", "pareto_layer",
                                                     "interval", "unknown_axes")},
                            "selected": r["species"] in main_["selection"], "top": r["species"] in main_["top"],
                            "w4": {k: v for k, v in r["w4"].items()}, "w4_points": {V: {k: v for k, v in pt.items() if k != "fate"}
                                                                                   for V, pt in r["w4_points"].items()},
                            "w5": r["w5"], "w6": {k: v for k, v in r["w6"].items()}})
    return res


def b2_plus_u_rows(L, sealed, recs, plus_u_b1=None):
    """R12 +U 판의 설계 기록 — 축 ① · ③ 표시 · 등급은 같은 스위치로 다시 읽은 묶음 1 (plus_u_b1 = (축 ① 판독, 축 ③ 판독)) ·
    ④ ⑥ 는 같은 스위치로 다시 등급 · 값 (⑤ · 축 ① · ③ δ 는 그대로). 스위치는 꼭 끈다."""
    if plus_u_b1 is None:
        plus_u_b1 = b2_b1_plusU(sealed)
    nU, lU = ({x["species"]: x for x in plus_u_b1[i]["rows"]} for i in (0, 1))
    hd = {x["species"]: x for x in sealed["hyd"]["rows"]}
    gv, gw = L["gaps_vol"]["gaps"], L["gaps_win"]["gaps"]
    ixv = ax_index((L["designs_vol"] or []) + (L["host_vol"] or []))
    ixw = ax_index((L["designs_win"] or []) + (L["host_win"] or []))
    AX_SENS["plusU_by_gap"] = True
    try:
        h6 = b2_row6(ixv[("HOST", "Li")][0], gv)
        out = []
        for r in recs:
            sp = r["species"]
            w6 = b2_row6(ixv[(sp, "Li")][0], gv)
            _, w4 = b2_win(ixw[(sp, "WIN")][0], r["formula"], gw)
            fl, unk = b2_flags(nU[sp], hd[sp], lU[sp], w4["F_win"])
            v = dict(r["values"])
            v["f_ins"] = w4["f_ins"]
            v["dphi_li"] = None if (w6.get("value") is None or h6.get("value") is None) else w6["value"] - h6["value"]
            out.append({"species": sp, "comp_key": r["comp_key"], "group": "B" if fl else ("?" if unk else "A"), "values": v})
    finally:
        AX_SENS["plusU_by_gap"] = False
    return out


def b2_write_csv(res, path):
    """Origin 용 CSV — 열 이름 명시 (상대값 · 등급 · 순위). 막는 게이트를 지난 판독에서만 부른다."""
    adm = res.get("axes_ranking") or []
    cols = ["species", "formula", "group", "flags", "flags_unknown", "delta_NCM_LNO_half_meV", "delta_Li_meV", "sV_NCM_LNO_half_pp",
            "sV_Li_pp", "dphi_wide_Li", "f_ins_window", "sV_NCM_LNO_full_pp_record", "dV_signed_NCM_LNO_half_pp_record",
            "dV_signed_Li_pp_record", "sV_NCM_atomvol_pp_record", "sV_Li_atomvol_pp_record", "dphi_met_Li_record",
            "dphi_wide_host_elements_Li_record", "dphi_wide_tracked_Li_record", "release_onset_shift_V_record",
            *[f"r_{a}" for a in adm], "weakest_axes", "leximin_position", "position_optimistic", "position_pessimistic",
            "pareto_layer", "layer_optimistic", "layer_pessimistic", "selected_layer1", "top10"]
    def g(r, c):
        v, ro, iv = r.get("values") or {}, r.get("record_only") or {}, (r.get("interval") or {})
        m = {"species": r["species"], "formula": r["formula"], "group": r["group"], "flags": "/".join(r["flags"]),
             "flags_unknown": "/".join(r["flags_unknown"]), "delta_NCM_LNO_half_meV": v.get("d_ncm"), "delta_Li_meV": v.get("d_li"),
             "sV_NCM_LNO_half_pp": v.get("sv_ncm"), "sV_Li_pp": v.get("sv_li"), "dphi_wide_Li": v.get("dphi_li"), "f_ins_window": v.get("f_ins"),
             "sV_NCM_LNO_full_pp_record": ro.get("sv_ncm_LNO_full_pp"), "dV_signed_NCM_LNO_half_pp_record": v.get("sv_ncm_signed"),
             "dV_signed_Li_pp_record": v.get("sv_li_signed"), "sV_NCM_atomvol_pp_record": (r.get("values_atom") or {}).get("sv_ncm"),
             "sV_Li_atomvol_pp_record": (r.get("values_atom") or {}).get("sv_li"), "dphi_met_Li_record": ro.get("dphi_met_Li"),
             "dphi_wide_host_elements_Li_record": ro.get("dphi_wide_host_el_Li"), "dphi_wide_tracked_Li_record": ro.get("dphi_wide_tracked_Li"),
             "release_onset_shift_V_record": ro.get("release_onset_shift_V"), "weakest_axes": "/".join(r.get("weakest_axes") or []),
             "leximin_position": r.get("position"), "position_optimistic": (iv.get("optimistic") or {}).get("position"),
             "position_pessimistic": (iv.get("pessimistic") or {}).get("position"), "pareto_layer": r.get("pareto_layer"),
             "layer_optimistic": (iv.get("optimistic") or {}).get("layer"), "layer_pessimistic": (iv.get("pessimistic") or {}).get("layer"),
             "selected_layer1": r.get("selected"), "top10": r.get("top")}
        for a in adm:
            m[f"r_{a}"] = (r.get("ranks") or {}).get(a)
        x = m.get(c)
        return "" if x is None else x
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("# cascade 묶음 2 (카드 " + res["card"] + ") — 상대값 · 등급 · 순위 (줄 안 상대 위치 · 결론 아님) · "
                 "delta = 설계 − 호스트 · sV = |ΔV/V| 설계 − 호스트 [%p] · dphi = φ_wide 설계 − 호스트 · f_ins = 창 8 점 중 ⓐ 비율 · "
                 "순위 축 " + "/".join(adm) + " · 무리 A 줄 먼저\n")
        w = csv.writer(fh)
        w.writerow(cols)
        for r in res["rows"]:
            w.writerow([g(r, c) for c in cols])


def _b2_out_refused(out):
    """묶음 1 봉인 판독 · 민감도 파일에는 쓰지 않는다."""
    o = Path(out).resolve()
    return o in {p.resolve() for p, _ in B2_SEALED.values()} or "bundle2" not in Path(out).name


def b2_main(argv):
    i = argv.index("--bundle2")
    run_dir = argv[i + 1] if i + 1 < len(argv) and not argv[i + 1].startswith("--") else None
    if not run_dir:
        print("⛔ --bundle2 <run_dir>")
        return 2
    out = Path(argv[argv.index("--out") + 1]) if "--out" in argv else \
        PROP / f"cascade_axes_bundle2_readout_{datetime.date.today().strftime('%Y_%m_%d')}.json"
    if _b2_out_refused(out):
        print(f"⛔ --out {out} — 묶음 1 봉인 파일 · 'bundle2' 가 없는 이름에는 쓰지 않는다")
        return 2
    res = b2_readout(run_dir)
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    for k in ("decision", "B1", "G1", "G1b", "G1c", "G2", "G3", "G3b", "G5"):
        g = (res.get("gates") or {}).get(k)
        if g is not None:
            print(f"  {k:8s} {'⭕' if g.get('ok') else '⛔'}  " + json.dumps(
                {x: y for x, y in g.items() if x not in ("problems", "load_problems", "failures", "④_crosscheck_problems")},
                ensure_ascii=False, default=str)[:160])
    if res.get("blocking"):
        print(f"⛔ 막는 게이트 불통과 {res['blocking']} — 표 없음 → {out}")
        return 2
    b2_write_csv(res, out.with_name(out.stem + "_designs.csv"))
    sm = res["summary"]
    rk = res.get("ranking")
    print(f"설계 {sm['n_designs']} · 무리 {sm['groups']} · F_win {sm['n_F_win']} (모름 {sm['n_F_win_unknown']}) · 순위 축 {res['axes_ranking']}")
    print("순위: " + ("없음 — 새 연속 축 0 개 (§9)" if rk is None else
                     f"줄 A {rk['line_A_length']} · 선택 (층 1) {len(rk['selection'])} · 상위 {len(rk['top'])} ({rk['top_share_of_line_pct']:.0f} % of 줄)"))
    print(f"→ {out} · {out.with_name(out.stem + '_designs.csv')}")
    return 0


#: selftest 용 가상 묶음 2 세계 (지어낸 수 · MP 아님) — 종: (조성, Li 쪽 도펀트 산물, LNO 쪽 도펀트 산물, 창 세 띠의 도펀트 산물)
_B2S_D = {
    "Li2S": ("Cl4Li24P4S20", [], [], ([], [], [])),
    "CaCl2": ("Cl4Li22P4S20Ca1", ["CaS"], ["CaSO4"], (["CaS"], ["CaCl2"], ["CaCl2"])),
    "CaS": ("Cl4Li22P4S20Ca1", ["CaS"], ["CaSO4"], (["CaS"], ["CaCl2"], ["CaCl2"])),
    "MgO": ("Li22MgP4S19Cl4O", ["MgS"], ["MgSO4"], (["MgS"], ["MgCl2"], ["MgCl2"])),
    "Al2O3": ("Li21AlP4S19Cl4O", ["LiAl"], ["LiAlO2"], (["LiAlS2"], ["AlCl3"], ["AlCl3"])),
    "SiO2": ("Li20SiP4S18Cl4O2", ["Li15Si4"], ["SiO2"], (["SiS2"], ["SiS2"], ["SiCl4"])),
    "LiF": ("Li24P4S20Cl3F", ["LiF"], ["LiF"], (["LiF"], ["LiF"], ["PF5"])),
    "BaO": ("Li22BaP4S19Cl4O", ["BaS"], ["BaSO4"], (["BaS"], ["BaCl2"], ["BaCl2"])),
    "ZnO": ("Li22ZnP4S19Cl4O", ["LiZn"], ["ZnS"], (["ZnS"], ["ZnS"], ["ZnCl2"])),
    "V2O5": ("Li19VP4S19Cl4O2", ["V"], ["LiVO2"], (["VS4"], ["VS4"], ["VS4"])),
    "Ag2O": ("Li22Ag2P4S19Cl4O", ["Ag"], ["Ag2S"], (["Ag"], ["Ag2S"], ["AgCl"])),
    "SnO2": ("Li22SnP4S19Cl4O2", ["Li17Sn4"], ["SnO2"], (["SnS2"], ["SnS2"], ["SnCl4"])),
    "GeS2": ("Li20GeP4S20Cl4", ["Li15Ge4"], ["GeO2"], (["GeS2"], ["GeS2"], ["GeS2"])),
    "NaCl": ("Cl4Li22Na2P4S20", ["Na2S"], ["Na2SO4"], (["NaCl"], ["NaCl"], ["NaCl"]))}
_B2S_B1 = {"Li2S": (0.0, "na", 0.0, "na"), "CaCl2": (-2.66, "wide", -6.82, "wide"), "CaS": (-2.66, "wide", -6.82, "wide"),
           "MgO": (5.0, "wide", 12.0, "wide"), "Al2O3": (2.1, "wide", 8.0, "wide"), "SiO2": (30.0, "wide", 40.0, "intermediate"),
           "LiF": (0.5, "wide", 3.0, "wide"), "BaO": (15.0, "wide", 20.0, "wide"), "ZnO": (-5.0, "wide", -8.0, "metallic"),
           "V2O5": (100.0, "undetermined", 150.0, "undetermined"), "Ag2O": (12.0, "metallic", -15.0, "metallic"),
           "SnO2": (25.0, "intermediate", 18.0, "metallic"), "GeS2": (20.0, "wide", 22.0, "intermediate"), "NaCl": (1.0, "wide", 4.0, "wide")}
_B2S_VPA = {"Li": 20.3, "Li3P": 15.0, "Li2S": 15.8, "LiCl": 17.0, "Li2O": 12.4, "Li3PS4": 22.0, "S": 26.0, "P2S7": 24.0, "SCl": 30.0,
            "Li3PO4": 12.8, "Ni3S2": 13.0, "Li2SO4": 13.5, "Ni": 10.9, "CaS": 21.0, "CaSO4": 13.0, "CaCl2": 25.0, "MgS": 16.0,
            "MgSO4": 11.5, "MgCl2": 22.0, "LiAl": 16.0, "LiAlO2": 9.5, "LiAlS2": 18.0, "AlCl3": 25.0, "Li15Si4": 17.0, "SiO2": 15.0,
            "SiS2": 20.0, "SiCl4": 35.0, "LiF": 8.2, "PF5": 20.0, "BaS": 30.0, "BaSO4": 15.0, "BaCl2": 28.0, "LiZn": 15.0, "ZnS": 20.0,
            "ZnCl2": 22.0, "V": 13.5, "LiVO2": 11.0, "VS4": 18.0, "Ag": 17.8, "Ag2S": 19.0, "AgCl": 22.0, "Li17Sn4": 19.0, "SnO2": 12.0,
            "SnS2": 23.0, "SnCl4": 30.0, "Li15Ge4": 17.0, "GeO2": 11.0, "GeS2": 22.0, "Na2S": 23.0, "Na2SO4": 13.5, "NaCl": 22.5}
_B2S_GAP = {"Li3P": 0.7, "Li2S": 3.4, "LiCl": 6.3, "Li2O": 5.0, "Li3PS4": 2.5, "S": 2.2, "P2S7": 2.1, "SCl": 2.4, "Li3PO4": 5.9,
            "Li2SO4": 5.5, "Ni3S2": 0.0, "CaS": 3.5, "CaSO4": 6.0, "CaCl2": 5.8, "MgS": 3.0, "MgSO4": 6.0, "MgCl2": 6.0, "LiAlO2": 5.0,
            "LiAlS2": 4.0, "AlCl3": 5.2, "Li15Si4": 0.3, "SiO2": 5.5, "SiS2": 2.6, "SiCl4": 6.5, "LiF": 8.7, "PF5": 7.0, "BaS": 3.0,
            "BaSO4": 6.0, "BaCl2": 6.0, "ZnS": 2.5, "ZnCl2": 4.5, "LiVO2": 2.0, "VS4": 1.0, "Ag2S": 0.9, "AgCl": 3.0, "SnO2": 2.6,
            "SnS2": 1.2, "SnCl4": 4.0, "Li15Ge4": 0.0, "GeO2": 4.0, "GeS2": 2.6, "Na2S": 2.4, "Na2SO4": 5.5, "NaCl": 5.0, "LiAl": 0.0,
            "LiZn": 0.0, "Ag": 0.0, "V": 0.0, "Li17Sn4": 0.0, "Ni": 0.0}
_B2S_SEV = {"Li2S": 0.0, "CaCl2": 0.3, "CaS": 0.3, "MgO": -0.2, "Al2O3": -0.4, "SiO2": 0.2, "LiF": -0.1, "BaO": 0.6, "ZnO": 0.1,
            "V2O5": -0.3, "Ag2O": 0.4, "SnO2": 0.5, "GeS2": 0.25, "NaCl": 0.45}
_B2S_PART = {"LNO_half": ("Li0.5NiO2", 11.0, ["Li3PO4", "Ni3S2", "LiCl", "Li2SO4", "Ni"]),
             "LNO_full": ("LiNiO2", 10.6, ["Li2S", "Li3PO4", "Ni3S2", "LiCl", "Li2SO4"]), "Li": ("Li", 20.3, ["Li3P", "Li2S", "LiCl"])}
_B2S_BANDS = ((2.0, ["Li3PS4", "LiCl", "S"]), (3.4, ["P2S7", "LiCl", "S"]), (3.9, ["P2S7", "SCl", "S"]))
_B2S_WOV = {"SiO2": {2: ["P2S7", "S"]}, "SnO2": {2: ["P2S7", "S"]}, "V2O5": {2: ["P2S7", "LiCl", "S"]}, "GeS2": {2: ["P2S7", "SCl"]}}


def _b2_synth(td, mut=None):
    """가상 묶음 2 출력 폴더 + 봉인 판독 + G3b 원자료 — (폴더, sealed, b1_ref, expected). 반응식은 pymatgen Reaction 이 균형을 잡는다
    (원자 보존 · 정확한 계수 = kink_terms). mut(W) 로 쓰기 전에 고친다 (W = rows · gaps · man · ref · sealed)."""
    from pymatgen.core import Composition
    from pymatgen.analysis.reaction_calculator import Reaction
    ir, esw = _b2_mod("interface_reactivity_v2"), _b2_mod("esw_grand_potential")
    mix = (8 * 22.0 + 3 * 15.8 + 2 * 17.0) / 13
    def rx(lhs, rhs, norm, val):
        r = Reaction([Composition(x) for x in lhs], [Composition(x) for x in rhs])
        r.normalize_to(Composition(norm), val)
        return r
    def vol_row(sp, f, cat):
        pf, pv, base = _B2S_PART[cat]
        o = "O" in Composition(f).as_dict()
        dop = [] if sp == "HOST" else (_B2S_D[sp][1] if cat == "Li" else _B2S_D[sp][2])
        prods = list(base) + (["Li2O"] if (cat == "Li" and o) else []) + list(dop)
        r = rx([f, pf], prods, f, 0.1)
        s = str(r)
        x, dE = {"Li": (0.6, -0.5), "LNO_half": (0.35, -0.62), "LNO_full": (0.48, -0.42)}[cat]
        vol = {"schema": "closed_volumes/v1", "ok": True,
               "products": {Composition(p).reduced_formula: {"phase": Composition(p).reduced_formula, "entry_id": f"syn-{p}",
                                                             "material_id": f"syn-{p}", "volume_per_atom_A3": _B2S_VPA[p], "nsites": 4}
                            for p in prods},
               "reactants": {"c1": {"formula_given": f, "basis": "hull_mixture", "decomposition": [{"phase": "Li3PS4", "amount_atom_frac": 1.0}],
                                    "mixture_volume_per_atom_A3": mix + (_B2S_SEV.get(sp, 0.0) if sp != "HOST" else 0.0)},
                             "c2": {"formula_given": pf, "basis": "stable_entry",
                                    "decomposition": [{"phase": Composition(pf).reduced_formula, "amount_atom_frac": 1.0}],
                                    "mixture_volume_per_atom_A3": pv}},
               "argyrodite_Li6PS5Cl": {"phase": "Li6PS5Cl", "volume_per_atom_A3": 18.4, "e_above_hull_eV_per_atom": 0.01},
               "kink_terms": {s: {"x": x, "terms": ir.reaction_terms_exact(r)}}}
        return {"species": sp, "formula": f, "cathode": cat, "cathode_formula": pf, "mode": "closed_0V", "dE_eV_per_atom": dE,
                "reaction": s, "mixing_x": x, "min_kink_at_endpoint": False, "kinks": [{"x": x, "dE_eV_per_atom": dE, "reaction": s}],
                "volumes": vol}
    def win_row(sp, f):
        o = "O" in Composition(f).as_dict()
        red = rx([f, "Li"], ["Li3P", "Li2S", "LiCl"] + (["Li2O"] if o else []) + ([] if sp == "HOST" else _B2S_D[sp][1]), f, 1.0)
        prof = [(0.0, red, [c.reduced_formula for c in red.products])]
        for i, (vk, base) in enumerate(_B2S_BANDS):
            prods = list(_B2S_WOV.get(sp, {}).get(i, base)) + (["Li3PO4"] if o else []) + ([] if sp == "HOST" else _B2S_D[sp][3][i])
            prof.append((vk, rx([f], prods + ["Li"], f, 1.0), [Composition(p).reduced_formula for p in prods]))
        steps, evo = [], []
        for vk, r, ps in prof:
            e = -float(r.get_coeff(Composition("Li"))) if Composition("Li") in r.all_comp else 0.0
            evo.append(e)
            steps.append({"evolution_Li": round(e, 4), "reaction": esw.rxn_str_fixed(r), "V_vs_Li": vk, "V_vs_Li_exact": vk,
                          "entries": [{"phase": p, "entry_id": f"syn-{p}"} for p in ps]})
        vks = [s["V_vs_Li_exact"] for s in steps]
        by = {}
        for V in B2_V:
            k, vr, sh = esw.interval_index(vks, V)
            ps = sorted(e["phase"] for e in steps[k]["entries"])
            by[f"{V:.2f}"] = {"V_grid": V, "V_read": vr, "shifted_1mV": sh, "row_index": k, "products": ps, "gp_products": list(ps),
                              "gp_same": True, "reaction": steps[k]["reaction"], "evolution_Li": evo[k], "li_released_per_fu": -evo[k]}
        return {"species": sp, "formula": f, "cathode": "WIN", "mode": "grand_potential_window", "n_atoms_fu": float(Composition(f).num_atoms),
                "profile": steps, "by_voltage": by, "release_onset_V": 2.0}
    Wd = {"rows": {"designs_vol": [vol_row(s, d_[0], c) for s, d_ in _B2S_D.items() for c in _B2S_PART],
                   "host_vol": [vol_row("HOST", "Li6PS5Cl", c) for c in _B2S_PART],
                   "designs_win": [win_row(s, d_[0]) for s, d_ in _B2S_D.items()], "host_win": [win_row("HOST", "Li6PS5Cl")]},
          "gaps": {k: {"band_gap_MP_eV": v, "material_id": f"syn-{k}"} for k, v in _B2S_GAP.items()}}
    inv = lambda ax: {"axis": ax, "tools_sha16": {t: "1" * 16 for t in B2_PHYS_TOOLS}, "mp_db_version_before": "2026.09.28",
                      "mp_db_version_after": "2026.09.28"}
    Wd["man"] = {"mp_db_version_before": "2026.09.28", "mp_db_version_after": "2026.09.28", "same_mp_version": True, "pymatgen": "x",
                 "mp_api": "y", "thermo_types": ["GGA_GGA+U"], "correction_names_sample_Li-Ni-O": ["c"], "tools_sha16": {"a": "1", "b": "2", "c": "3"},
                 "repo_head": "f" * 40, "lanes": {k: {"rc": 0} for k in B2_LANES}, "invocations": [inv("vol"), inv("win")]}
    Wd["ref"] = [{k: r[k] for k in ("species", "formula", "cathode", "cathode_formula", "mode", "dE_eV_per_atom", "reaction", "mixing_x")}
                 for r in Wd["rows"]["designs_vol"] + Wd["rows"]["host_vol"]]
    B = _B2S_B1
    ncm = {"blocking": [], "gates": {"G4": {"discriminates": True}},
           "rows": [{"species": s, "formula": _B2S_D[s][0], "delta_LNO_half_meV": B[s][0], "class_LNO_half": B[s][1]} for s in _B2S_D]}
    hyd = {"blocking": [], "gates": {"G4": {"discriminates": False}, "G7": {"overlap": False}},
           "rows": [{"species": s, "delta_hyd_meV": 0.0, "F1_hyd": False, "F2_H2S": False, "unknown": False} for s in _B2S_D]}
    li = {"blocking": [], "gates": {"G4": {"discriminates": True}, "G7": {"overlap": False, "rho_spearman": 0.5}},
          "rows": [{"species": s, "formula": _B2S_D[s][0], "delta_Li_meV": B[s][2], "class": B[s][3], "F1_Li": B[s][3] == "metallic",
                    "F2_Li": B[s][2] <= -10, "unknown": B[s][3] in ("undetermined", "na", "fate_error")} for s in _B2S_D]}
    li["combination"] = ax_combine(ncm, hyd, li)
    Wd["sealed"] = {"ncm": ncm, "hyd": hyd, "li": li, "sens": {}}
    if mut:
        mut(Wd)
    d = Path(td)
    for k, v in Wd["rows"].items():
        (d / f"{k}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in v), encoding="utf-8")
    for nm in ("product_gaps_vol.json", "product_gaps_win.json"):
        (d / nm).write_text(json.dumps({"gaps": Wd["gaps"]}), encoding="utf-8")
    (d / "manifest.json").write_text(json.dumps(Wd["man"]), encoding="utf-8")
    return d, Wd["sealed"], {"rows": Wd["ref"], "versions": ["2026.09.28"], "has_none": False, "problems": []}, \
        {s: _B2S_D[s][0] for s in _B2S_D}


def _b2_leftodd(r):
    """selftest — 좌변에 반응물이 아닌 항 (0.001 Ni) 을 넣되 정확한 계수 · kink 목록은 그 문자열에 맞춘다 (G2 좌변 검사만 걸리게)."""
    old = r["reaction"]
    lhs, rhs = old.split(" -> ")
    new = lhs + " + 0.001 Ni -> " + rhs
    terms = [list(t) for t in r["volumes"]["kink_terms"][old]["terms"]] + [["Ni", -0.001]]
    r["reaction"] = new
    r["kinks"] = [{**k, "reaction": new} if k["reaction"] == old else k for k in r["kinks"]]
    r["volumes"]["kink_terms"] = {new: {"x": r["mixing_x"], "terms": terms}}


def b2_selftest():
    """묶음 2 판독기 — 순위 기계 (R9 · R10 · R11 · 구간 · 방향 표) · 게이트 (G4 분위수 · G5 · G7 맞춘 ρ · 휘발 · 기체 · 거의 겹친 kink ·
    φ_und) 단위 시험 + 가상 원자료 끝까지 (양성 · 막는 게이트마다 음성 · '새 축 0 개면 순위 없음') + 묶음 1 재현.
    ⛔ pymatgen 이 없으면 안 돈 것 — 통과로 세지 않는다."""
    import copy
    import tempfile
    ok_all, n = True, [0, 0]
    def chk(c, msg):
        nonlocal ok_all
        n[0 if c else 1] += 1
        ok_all &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    if not _b2_has_pm():
        chk(False, "[전제] 묶음 2 판독기 시험은 pymatgen 이 있어야 돈다 — 안 돈 것은 통과가 아니다")
        print(f"bundle2 selftest: ⭕ {n[0]} · ⛔ {n[1]}")
        return 1
    W1 = {a: 1.0 for a in B2_AXES}
    # ── R9 · R10 · R11 순위 기계 (카드 · ED 예) ────────────────────────────────────────────────
    L3 = [("a", {"d_ncm": 0.0}), ("b", {"d_ncm": 0.001}), ("c", {"d_ncm": 1.0005})]
    rk = b2_ranks(L3, ("d_ncm",), W1)
    rk_s = b2_ranks([(k, {"sv_li": v["d_ncm"]}) for k, v in L3], ("sv_li",), W1)
    chk([rk[k]["d_ncm"] for k in "abc"] == [2, 1, 1] and [rk_s[k]["sv_li"] for k in "abc"] == [1, 1, 2],
        "R9: r = 1 + #(w 를 넘게 나은 설계) — w = 1 · 값 0 · 0.001 · 1.0005 → 2 · 1 · 1 (w 안 차이도 제3 설계로 갈린다) · '작을수록' 축은 반대")
    rf = b2_ranks([(k, {"f_ins": v}) for k, v in (("x", 1.0), ("y", 0.875), ("z", 0.75))], ("f_ins",), B2_W)
    chk([rf[k]["f_ins"] for k in "xyz"] == [1, 1, 2],
        "R9 · w_④ = 1/8: 한 점 차이 (0.125) 는 '넘게 낫다' 가 아니다 — 두 점 이상만 순위를 가른다 (1 · 0.875 · 0.75 → 1 · 1 · 2)")
    P5 = [(i, {"d_ncm": float(5 - i), "d_li": float(1 + i)}) for i in range(5)]
    r5 = b2_ranks(P5, ("d_ncm", "d_li"), W1)
    chk(set(b2_layers(P5, r5, ("d_ncm", "d_li"), W1).values()) == {1},
        "R11 지배 = 순위 벡터 + 한 축 이상 값이 w 를 넘게 나음 — (5,1) · (4,2) · (3,3) · (2,4) · (1,5) · w = 1 은 한 층 (순위 벡터만이면 이웃이 밀린다)")
    E3 = [("A", {"d_ncm": 0.0, "d_li": 0.0, "f_ins": 0.0}), ("B", {"d_ncm": -1.5, "d_li": 0.9, "f_ins": 0.9}),
          ("C", {"d_ncm": -0.6, "d_li": 1.5, "f_ins": -0.5})]
    ax3 = ("d_ncm", "d_li", "f_ins")
    eps = lambda x, y: all(x[a] >= y[a] - 1.0 for a in ax3) and any(x[a] > y[a] + 1.0 for a in ax3)
    V3 = dict(E3)
    try:
        lay3 = b2_layers(E3, b2_ranks(E3, ax3, W1), ax3, W1)
    except RuntimeError:
        lay3 = None
    chk(eps(V3["A"], V3["B"]) and eps(V3["B"], V3["C"]) and eps(V3["C"], V3["A"]) and lay3 == {"A": 1, "B": 1, "C": 1},
        "R11: 카드의 ε-지배 순환 (A ≻ B ≻ C ≻ A · w = 1) 이 우리 지배에서는 순환 없이 한 층")
    X5 = [(i, {"d_ncm": float(10 - i), "d_li": float(6 + i)}) for i in range(5)]
    def pos(W):
        r_ = b2_ranks(X5, ("d_ncm", "d_li"), W)
        return [b2_positions({k: b2_lex(r_[k]) for k, _ in X5})[i] for i in range(5)]
    p11, p25, p2x = pos(W1), pos({**W1, "d_ncm": 2.5}), pos({a: 2.0 for a in B2_AXES})
    chk(p11 == [4, 2, 1, 2, 4] and p25 == [5, 3, 1, 1, 3] and [i for i in sorted(range(5), key=lambda i: p2x[i])][0] == 2,
        f"R10 leximin (나쁜 r 부터 사전식 · 동률 같은 번호 · 다음 건너뜀) · 동률 폭이 무게처럼 작동 (축 ① 폭만 2.5 → 순서 바뀜) {p11} · {p25}")
    L4 = [(i, {"d_ncm": v}) for i, v in enumerate((0.0, 0.2, 0.4, 0.6))]
    r4 = b2_ranks(L4, ("d_ncm",), W1)
    lay4 = b2_layers(L4, r4, ("d_ncm",), W1)
    io = b2_insert({"d_ncm": None}, L4, r4, lay4, ("d_ncm",), W1, "opt")
    ip = b2_insert({"d_ncm": None}, L4, r4, lay4, ("d_ncm",), W1, "pess")
    chk(set(x["d_ncm"] for x in r4.values()) == {1} and io["r"]["d_ncm"] == 1 and ip["r"]["d_ncm"] == 5 and io["position"] == 1
        and ip["position"] == 5 and ip["layer"] == 2 and io["layer"] == 1,
        "R10 모름 구간: 값 있는 넷이 다 w 안 (r 1 · 1 · 1 · 1) — 낙관 끝 r = 1 · 비관 끝 r = 1 + 줄 길이 = 5 (그 무리 최댓값 + 1 이 아니다)")
    def recs_of(spec):
        return [{"species": s, "comp_key": ck, "group": g, "values": v} for s, ck, g, v in spec]
    V6 = [("p0", "k0", "A", {"d_ncm": 5.0, "d_li": 1.0}), ("p1", "k1", "A", {"d_ncm": 4.0, "d_li": 2.0}), ("p2", "k2", "A", {"d_ncm": 3.0, "d_li": 3.0}),
          ("p3", "k3", "A", {"d_ncm": 2.0, "d_li": 4.0}), ("p4", "k4", "A", {"d_ncm": 1.0, "d_li": 5.0}),
          ("u", "ku", "?", {"d_ncm": 100.0, "d_li": 150.0}), ("p2b", "k2", "A", {"d_ncm": 3.0, "d_li": 3.0})]
    rr = b2_rank(recs_of(V6), ("d_ncm", "d_li"), W1)
    pu = rr["per"]["ku"]["interval"]
    chk(rr["line_A_length"] == 5 and rr["selection"] == ["p0", "p1", "p2", "p2b", "p3", "p4"] and "u" not in rr["selection"]
        and pu["optimistic"] == {**pu["optimistic"], "group": "A", "position": 1, "layer": 1} and pu["pessimistic"]["group"] == "B"
        and pu["pessimistic"]["position"] == 6 and rr["dft_resolve_candidates"][0]["species"] == ["u"]
        and rr["per"]["k2"]["species"] == ["p2", "p2b"],
        "R8 · R10 · R13: 표시 모름 (모든 축에서 제일 나은 설계) 은 무리 A 셈에서 빠져 남의 층을 안 덮는다 · 구간 = 낙관 무리 A 1 등 · 비관 무리 B · "
        "선택에서 빼고 'DFT 로 모름을 풀 후보' · 같은 조성은 한 줄 (줄 길이 5)")
    H0 = {"F1_hyd": False, "F2_H2S": False, "unknown": False}
    f_u = b2_flags({"class_LNO_half": "undetermined", "delta_LNO_half_meV": 5.0}, H0, {"class": "wide", "F2_Li": False}, False)
    f_na = b2_flags({"class_LNO_half": "na", "delta_LNO_half_meV": 0.0}, H0, {"class": "na", "F2_Li": False}, False)
    f_m = b2_flags({"class_LNO_half": "metallic", "delta_LNO_half_meV": -12.0}, {**H0, "unknown": True},
                   {"class": "undetermined", "F2_Li": True}, None)
    chk(f_u == ([], ["축①F1_금속성"]) and f_na == ([], [])
        and f_m == (["축①F1_금속성", "축①F2_반응증가", "축③F2_Li반응증가"], ["축②F2_H2S증가", "축③F1_Li금속성", "축④F_win_금속성"]),
        "R8 표시: ⓓ 미판정 → 그 표시는 모름 (무리 A 아님) · ㉧ 해당 없음 → 정의상 거짓 (무리 A) · H₂S 모름 · F_win 모름 · 확정 표시는 따로")
    ML = recs_of([("a", "ka", "A", {"d_ncm": 5.0, "d_li": 5.0}), ("b", "kb", "A", {"d_ncm": 1.0, "d_li": 1.0}),
                  ("c", "kc", "A", {"d_ncm": 5.0, "d_li": 1.0}), ("d", "kd", "B", {"d_ncm": 9.0, "d_li": 9.0}),
                  ("e", "ke", "B", {"d_ncm": 0.0, "d_li": 0.0})])
    rml = b2_rank(ML, ("d_ncm", "d_li"), W1)
    pm = rml["per"]
    chk(rml["selection"] == ["a"] and [pm[k]["pareto_layer"] for k in ("ka", "kc", "kb")] == [1, 2, 3]
        and (pm["kd"]["position"], pm["ke"]["position"], pm["kd"]["position_in_group"]) == (4, 5, 1) and "d" not in rml["selection"]
        and rml["line_A_length"] == 3 and rml["line_B_length"] == 2,
        "R11 · R13: 층 1 · 2 · 3 이 갈리는 줄에서 선택 = 무리 A 층 1 만 · 무리 B 줄은 같은 규칙으로 따로 (번호는 A 줄 뒤 4 · 5) · B 는 선택 밖")
    sv5 = recs_of([(f"s{i}", f"k{i}", "A", {"d_ncm": float(i), "sv_li": float(4 - i) * 3}) for i in range(5)])
    base_pos = [b2_rank(sv5, ("d_ncm", "sv_li"))["per"][f"k{i}"]["position"] for i in range(5)]
    B2_DIR["sv_li"] = "larger"
    try:
        flip_pos = [b2_rank(sv5, ("d_ncm", "sv_li"))["per"][f"k{i}"]["position"] for i in range(5)]
        rho_flip = b2_rho([{**r, "values": {**r["values"]}} for r in sv5], "sv_li", "d_ncm")[0]
    finally:
        B2_DIR["sv_li"] = "smaller"
    rho_ok = b2_rho(sv5, "sv_li", "d_ncm")[0]
    chk(base_pos == [5, 4, 3, 2, 1] and flip_pos == [1, 2, 3, 4, 5] and abs(rho_ok - 1.0) < 1e-12 and abs(rho_flip + 1.0) < 1e-12,
        f"⛔음성 방향 표: '작을수록' 축 하나를 뒤집으면 순위 ({base_pos} → {flip_pos}) 와 맞춘 ρ (+1 → −1) 가 바뀐다 — R9 · R11 · G7 이 표 하나를 읽는다")
    # ── G4 분위수 · G7 맞춘 ρ ────────────────────────────────────────────────────────────────
    pl = lambda k6: [{"species": f"q{i}", "comp_key": f"q{i}", "group": "A", "values": {"f_ins": 0.75 if i < k6 else 1.0}} for i in range(25)]
    g7_, g6_ = b2_g4(pl(7), "f_ins"), b2_g4(pl(6), "f_ins")
    chk(g7_["discriminates"] is True and g6_["discriminates"] is False and g6_["iqr"] == 0.0 and g6_["distribution"] == [[0.75, 6], [1.0, 19]],
        "G4: statistics.quantiles(n=4, inclusive) — 25 중 7 이 0.75 면 IQR 0.25 ≥ 1/8 (갈린다) · 6 이면 IQR 0 (안 갈린다 · exclusive 면 0.125 로 갈린다) · 값마다 설계 수 기록")
    up = recs_of([(f"t{i}", f"t{i}", "A", {"d_ncm": float(i), "sv_li": float(i)}) for i in range(6)])
    rho_c = b2_rho(up, "sv_li", "d_ncm")[0]
    chk(abs(rho_c + 1.0) < 1e-12, "G7: ρ 는 좋은 방향으로 맞춘 값 — 원값이 같이 오르는 '작을수록' 축과 '클수록' 축은 ρ = −1 (상충 · 겹침 아님)")
    def adm_recs(fv):
        out = []
        for i in range(8):
            v = {"d_ncm": 10.0 * i, "d_li": float((i * 5) % 8) * 10.0, "sv_ncm": None, "sv_li": None, "dphi_li": None, "f_ins": fv(i)}
            out.append({"species": f"a{i}", "comp_key": f"a{i}", "group": "A", "values": v, "values_atom": {"sv_ncm": None, "sv_li": None}})
        return out
    SEALED_OK = {"ncm": {"gates": {"G4": {"discriminates": True}}}, "li": {"gates": {"G4": {"discriminates": True}, "G7": {"overlap": False}}}}
    a_con, g_con = b2_admission(adm_recs(lambda i: (7 - i) / 7.0), SEALED_OK)
    a_ovl, g_ovl = b2_admission(adm_recs(lambda i: i / 7.0), SEALED_OK)
    chk("f_ins" in a_con and g_con["G7"]["f_ins"]["conflicts"] == ["d_ncm"] and "f_ins" not in a_ovl
        and g_ovl["G7"]["f_ins"]["why_not"].startswith("G7") and a_con[:2] == ["d_ncm", "d_li"],
        "G7 (순서 ① → ③ → … → ④): 맞춘 ρ ≤ −0.8 (상충) 은 순위에 넣고 적는다 · ρ ≥ 0.8 (겹침) 은 기록만 · 축 ① · ③ 이 먼저 들어 있다")
    a_pl, g_pl = b2_admission(adm_recs(lambda i: 0.5 if i == 7 else 1.0), SEALED_OK)
    a_b1, _ = b2_admission(adm_recs(lambda i: (7 - i) / 7.0),
                           {"ncm": SEALED_OK["ncm"], "li": {"gates": {"G4": {"discriminates": False}, "G7": {"overlap": False}}}})
    chk("f_ins" not in a_pl and g_pl["G7"]["f_ins"]["why_not"].startswith("G4") and g_pl["G4"]["f_ins"]["iqr"] == 0.0
        and abs(g_pl["G7"]["f_ins"]["vs_admitted"]["d_ncm"]["rho_aligned"]) < 0.8 and "d_li" not in a_b1 and a_b1[0] == "d_ncm",
        "⛔음성 R7: 한 값에 몰린 축 (8 중 7 같음 · IQR 0) 은 ρ 가 낮아도 G4 로 기록만 · 축 ③ 은 묶음 1 G4 가 '갈린다' 일 때만 순위 축")
    # ── G5 카드 대조 ────────────────────────────────────────────────────────────────────────
    card = B2_CARD.read_text(encoding="utf-8")
    cj = json.loads(card)
    cj_dir = copy.deepcopy(cj)
    cj_dir["합치는_규칙_묶음_2"]["방향_표"]["축_⑤_s_V_Li"] = "클수록"
    cj_vol = copy.deepcopy(cj)
    cj_vol["2_그것을_재는_양"]["축_④_작동창_도펀트_행방"]["휘발_분자_산물_ED_P1_5"]["목록 (결과 전 봉인)"].remove("SiCl4")
    g5 = [b2_card_check(card)["ok"], b2_card_check(card.replace("w_⑤ = 1 %p", "w_⑤ = 2 %p"))["ok"],
          b2_card_check(json.dumps(cj_dir, ensure_ascii=False))["ok"], b2_card_check(json.dumps(cj_vol, ensure_ascii=False))["ok"]]
    chk(g5 == [True, False, False, False],
        f"G5: 진짜 카드 통과 · ⛔음성 동률 폭 바꿈 · 방향 표 한 줄 뒤집음 · 휘발 목록 한 줄 뺌 → 불통과 ({g5})")
    # ── 휘발 · 기체 · 분자 결정 (Composition 대조) · 휘발 몫과 설계 등급 ────────────────────────────
    chk(b2_in_list("SCl", B2_VOLATILE) and b2_in_list("S2Cl2", B2_VOLATILE) and b2_in_list("SCl2", B2_VOLATILE)
        and not b2_in_list("PCl5", B2_VOLATILE) and b2_in_list("PCl5", B2_MOLECULAR) and b2_in_list("Cl2", B2_GAS)
        and not b2_in_list("Li2S", B2_GAS) and b2_product_class("SCl", {"SCl": {"band_gap_MP_eV": 2.4}})[0] == "volatile",
        "휘발 목록: MP 'SCl' ≡ S2Cl2 (reduced Composition · 문자열 대조 아님) · SCl2 따로 · PCl5 는 목록 밖 분자 결정 (기록만) · 기체 목록 Cl2")
    gx = {"SiS2": {"band_gap_MP_eV": 2.6}, "SiCl4": {"band_gap_MP_eV": 6.5}}
    c15 = ax_design_class({"reaction": "Li20SiP4S18Cl4O2 -> 0.85 SiS2 + 0.15 SiCl4 + 10 Li", "min_kink_at_endpoint": False}, ["Si"], gx,
                          classify=b2_product_class, extra_classes=("volatile",))
    c05 = ax_design_class({"reaction": "Li20SiP4S18Cl4O2 -> 0.95 SiS2 + 0.05 SiCl4 + 10 Li", "min_kink_at_endpoint": False}, ["Si"], gx,
                          classify=b2_product_class, extra_classes=("volatile",))
    c00 = ax_design_class({"reaction": "Li20SiP4S18Cl4O2 -> 0.95 SiS2 + 0.05 SiCl4 + 10 Li", "min_kink_at_endpoint": False}, ["Si"], gx)
    chk(c15[0] == "intermediate" and abs(c15[1]["Si"]["shares"]["volatile"] - 0.15) < 1e-9 and c05[0] == "wide"
        and "volatile" not in c00[1]["Si"]["shares"] and c00[0] == "wide",
        "휘발 몫 15 % → ⓐ 될 수 없다 (ⓒ) · 5 % → ⓐ · extra_classes 없이 부르면 몫 사전이 묶음 1 판과 같다 (휘발 열쇠 없음)")
    # ── 아지로다이트 원자 부피 판 '해당 없음' (카드 개정 2 · 2026-11-11 · Cl 을 F · Br 로 다 바꾼 설계) ─────────────────
    AG = {"phase": "Li6PS5Cl", "volume_per_atom_A3": 18.4}
    NA = "이 hull 의 원소에 Cl 가 없다 — Li6PS5Cl 가 있을 수 없다 (원자 부피 판 해당 없음)"
    ap_ok = [b2_argy_problem("Li25P3S20F4Ti1", "Li", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": NA}),
             b2_argy_problem("Li25P3S20Br4Zr1", "Li0.5NiO2", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": NA}),
             b2_argy_problem("Li24P4S20Cl3F", "Li", {"argyrodite_Li6PS5Cl": AG, "argyrodite_not_applicable": None}),
             b2_argy_problem("Li24P4S20Cl3F", "LiNiO2", {"argyrodite_Li6PS5Cl": AG})]
    ap_bad = [b2_argy_problem("Li24P4S20Cl3F", "Li", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": NA}),
              b2_argy_problem("Li25P3S20F4Ti1", "Li", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": None}),
              b2_argy_problem("Li25P3S20F4Ti1", "Li", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": "  "}),
              b2_argy_problem("Li25P3S20F4Ti1", "Li", {"argyrodite_Li6PS5Cl": AG, "argyrodite_not_applicable": NA}),
              b2_argy_problem("Li25P3S20F4Zr1", "Li", {"argyrodite_Li6PS5Cl": AG}),
              b2_argy_problem("Li24P4S20Cl3F", "Li", {"argyrodite_Li6PS5Cl": AG, "argyrodite_not_applicable": NA}),
              b2_argy_problem("Li24P4S20Cl3F", "Li", {"argyrodite_Li6PS5Cl": {"phase": "Li6PS5Cl"}}),
              b2_argy_problem("Li25P3S20F4Ti1", "LiCl", {"argyrodite_Li6PS5Cl": None, "argyrodite_not_applicable": NA})]
    chk(ap_ok == [None] * 4 and all(isinstance(x, str) and x for x in ap_bad),
        "아지로다이트 원자 부피 판 (카드 개정 2): Cl 없는 설계 (TiF4 · ZrBr4 꼴) 는 기록 없음 + '해당 없음' 사유일 때만 통과 · "
        "⛔음성 Cl 있는 설계의 '해당 없음' · 사유 없음 · 빈 사유 · Cl 없는데 기록 있음 · 부피와 사유가 같이 · 부피 숫자 없음 · "
        f"상대 쪽 Cl (hull 원소 = 설계 ∪ 상대) → G2 사유 ({[x is not None for x in ap_bad]})")
    # ── 가상 원자료 끝까지 ─────────────────────────────────────────────────────────────────────
    DEC = ("active", "db/properties/" + B2_CARD.name)
    def run(mut=None, card_text=card, decision=DEC, b1_repro=None):
        with tempfile.TemporaryDirectory() as td:
            d, sealed, ref, exp = _b2_synth(td, mut)
            return b2_readout(d, expected=exp, card_text=card_text, decision=decision, sealed=sealed, b1_ref=ref,
                              b1_repro=b1_repro or {"problems": []}, plus_u_b1=(sealed["ncm"], sealed["li"]))
    r0 = run()
    by = {r["species"]: r for r in r0.get("rows", [])}
    rk0 = r0.get("ranking") or {}
    h5 = (r0.get("host") or {}).get("w5", {}).get("Li", {}).get("hull", {}).get("dv")
    want_h5 = 100.0 * (331.0 - (257.4 + 162.4)) / (257.4 + 162.4)
    chk(not r0["blocking"] and h5 is not None and abs(h5 - want_h5) < 1e-9 and r0["gates"]["G1c"]["same_as_host"] == ["Li2S"]
        and r0["gates"]["G1c"]["same_composition_groups"] == [["CaCl2", "CaS"]] and r0["gates"]["G3b"]["n_keys"] == 45,
        f"양성 (가상 원자료): 막는 게이트 통과 · 호스트 + Li ΔV/V = 손 계산 (Li6PS5Cl + 8 Li → Li3P + 5 Li2S + LiCl · {want_h5:.4f} %) · "
        f"Li2S ≡ 호스트 (문자열 정규화가 달라도 정확한 계수로 |Δ| ≤ 1e-9) · CaCl2 ≡ CaS · G3b 15 × 3 쌍 ({r0['blocking']})")
    chk(by and by["SiO2"]["values"]["f_ins"] == 0.75 and by["LiF"]["values"]["f_ins"] == 0.75 and by["SnO2"]["values"]["f_ins"] == 0.0
        and by["Ag2O"]["group"] == "B" and "축④F_win_금속성" in by["Ag2O"]["flags"] and by["V2O5"]["group"] == "?"
        and "축④F_win_금속성" in by["V2O5"]["flags_unknown"] and by["Li2S"]["values"]["f_ins"] is None and by["Li2S"]["group"] == "A"
        and by["Li2S"]["flags_unknown"] == []
        and abs(by["SiO2"]["w4_points"]["4.25"]["volatile_share"]["Si"] - 1.0) < 1e-9 and by["SiO2"]["w4_points"]["4.25"]["class"] == "intermediate",
        "④: SiCl4 · PF5 (휘발) 점은 ⓐ 아님 → f_ins 0.75 · Ag 금속 점 → F_win (무리 B) · VS4 (+U · ⓓ) → F_win 모름 (표시 모름 '?') · Li2S ㉧ → f_ins 모름")
    chk(rk0 and set(rk0["selection"]) <= {s for s, r in by.items() if r["group"] == "A" and r.get("in_line")} and "V2O5" not in rk0["selection"]
        and [c["species"] for c in rk0["dft_resolve_candidates"]] == [["V2O5"]] and by["CaCl2"]["position"] == by["CaS"]["position"]
        and by["CaCl2"]["pareto_layer"] == by["CaS"]["pareto_layer"] and by["Li2S"]["in_line"] is False and by["Li2S"]["interval"]
        and set(r0["R12"]) >= {"leave_one_axis_out", "all_widths_x0.5", "all_widths_x2", "one_width_at_a_time", "plusU_by_gap",
                               "signed_dV_Xin_Li_기록만", "gas0", "atom_volume", "pareto_layer1_vs_top"},
        f"R10–R13: 선택 = 무리 A 줄의 층 1 ({rk0.get('selection')}) · 표시 모름 V2O5 는 'DFT 로 모름을 풀 후보' · CaCl2 ≡ CaS 같은 자리 · "
        f"Li2S (④ 모름) 는 구간 · R12 판 다 있음 · 순위 축 {r0.get('axes_ranking')}")
    chk(r0["gates"]["G8"]["sv_ncm"]["passes"] is False and "sv_ncm" not in r0["axes_ranking"]
        and r0["gates"]["G7"]["sv_ncm"]["why_not"].startswith("G8") and set(r0["axes_ranking"]) >= {"d_ncm", "d_li"},
        f"G8: 두 회계 판 (hull 혼합 · 원자 부피) ρ < 0.8 이면 ⑤ 축은 순위에 안 든다 (ρ {r0['gates']['G8']['sv_ncm']['rho']:.3f}) · 축 ① · ③ 은 묶음 1 G4 그대로")
    with tempfile.TemporaryDirectory() as td:
        pth = Path(td) / "x_bundle2_designs.csv"
        b2_write_csv(r0, pth)
        hdr = pth.read_text(encoding="utf-8").splitlines()
    chk(len(hdr) == 2 + len(by) and "sV_Li_pp" in hdr[1] and "r_f_ins" in hdr[1] and "leximin_position" in hdr[1],
        "Origin 용 CSV: 머리줄 · 열 이름 명시 · 설계마다 한 줄")
    # 카드 개정 2 배선 — 가상 LiF 를 'Cl 없는 설계' 로 보게 하고 (판독기 원소 판정만 바꿈) 그 부피 기록을 기록기의 '해당 없음' 꼴로 →
    # G2 통과 · 주 판 값 그대로 · 원자 부피 판 ⑤ 만 모름 · G8 은 두 판이 다 있는 설계만 (n − 1) · 사유 없는 기록은 G2 로 막힌다
    real_ap = globals()["_b2_argy_possible"]
    try:
        globals()["_b2_argy_possible"] = lambda f, cf: f != _B2S_D["LiF"][0] and real_ap(f, cf)
        r_na = run(lambda W: [r["volumes"].update(argyrodite_Li6PS5Cl=None, argyrodite_not_applicable="이 hull 의 원소에 Cl 가 없다 (selftest)")
                              for r in W["rows"]["designs_vol"] if r["species"] == "LiF"])
        r_na_bad = run(lambda W: [r["volumes"].update(argyrodite_Li6PS5Cl=None) for r in W["rows"]["designs_vol"] if r["species"] == "LiF"])
    finally:
        globals()["_b2_argy_possible"] = real_ap
    bn = {x["species"]: x for x in r_na.get("rows", [])}
    g8a, g8b = r0["gates"].get("G8", {}), r_na["gates"].get("G8", {})
    chk(not r_na["blocking"] and bool(bn) and bn["LiF"]["values"] == by["LiF"]["values"]
        and bn["LiF"]["values_atom"] == {"sv_ncm": None, "sv_li": None}
        and str(bn["LiF"]["w5"]["Li"]["atom"].get("why")).startswith("원자 부피 판 해당 없음")
        and all(bn[s_]["values_atom"] == by[s_]["values_atom"] for s_ in by if s_ != "LiF")
        and all(g8b[a]["n"] == g8a[a]["n"] - 1 and g8b[a]["n_main_only"] == 1 and g8a[a]["n_main_only"] == 0 for a in ("sv_ncm", "sv_li"))
        and "G2" in r_na_bad["blocking"] and "rows" not in r_na_bad,
        "카드 개정 2 배선: Cl 없는 설계 (가상 LiF) 는 G2 통과 · 주 판 값 그대로 · 원자 부피 판 ⑤ 만 모름 ('해당 없음' 사유) · "
        "G8 은 두 판이 다 있는 설계만 (n − 1 · n_main_only 1) · ⛔음성 사유 없는 기록은 G2 로 막힌다")
    # 음성 — 막는 게이트마다
    def rows_of(W, lane, sp, cat=None):
        return [r for r in W["rows"][lane] if r["species"] == sp and (cat is None or r["cathode"] == cat)]
    def m_vol(sp, cat, fn):
        return lambda W: [fn(r) for r in rows_of(W, "designs_vol" if sp != "HOST" else "host_vol", sp, cat)]
    def m_win(sp, fn):
        return lambda W: [fn(r) for r in rows_of(W, "designs_win" if sp != "HOST" else "host_win", sp)]
    def setp(r, V, **kw):
        r["by_voltage"][V].update(kw)
    neg = {
        "결정 proposed": (run(decision=("proposed", DEC[1])), "decision"),
        "카드 문턱 바꿈": (run(card_text=card.replace("φ_und > 0.01", "φ_und > 0.02")), "G5"),
        "묶음 1 재현 실패": (run(b1_repro={"problems": ["축 ① x"]}), "B1"),
        "봉인 합치기 표시 불일치": (run(lambda W: W["sealed"]["li"]["combination"]["rows"][0].update(flags=["축①F1_금속성"])), "B1"),
        "manifest repo_head 없음": (run(lambda W: W["man"].pop("repo_head")), "G1"),
        "vol · win 물리 도구 sha 다름": (run(lambda W: W["man"]["invocations"][1]["tools_sha16"].update({B2_PHYS_TOOLS[1]: "2" * 16})), "G1"),
        "win 실행 기록 없음": (run(lambda W: W["man"]["invocations"].pop(1)), "G1"),
        "MP 판 다름": (run(lambda W: W["man"]["invocations"][1].update(mp_db_version_after="2026.11.01")), "G3"),
        "G3b 산물 바꿈 (원자료)": (run(lambda W: W["ref"][0].update(reaction=W["ref"][0]["reaction"].replace("LiCl", "LiClO4"))), "G3b"),
        "G3b x + 2e-6": (run(lambda W: W["ref"][1].update(mixing_x=W["ref"][1]["mixing_x"] + 2e-6)), "G3b"),
        "G3b dE + 2e-5": (run(lambda W: W["ref"][2].update(dE_eV_per_atom=W["ref"][2]["dE_eV_per_atom"] + 2e-5)), "G3b"),
        "창 행 빠짐": (run(lambda W: W["rows"]["designs_win"].pop(3)), "G2"),
        "부피 기록 거부": (run(m_vol("MgO", "Li", lambda r: r.update(volumes={"ok": False, "refused": ["x"]}))), "G2"),
        "Cl 있는 설계의 아지로다이트 '해당 없음'": (run(m_vol("MgO", "Li", lambda r: r["volumes"].update(argyrodite_Li6PS5Cl=None, argyrodite_not_applicable="x"))), "G2"),
        "창 산물 갭 조회 없음": (run(lambda W: W["gaps"].pop("SiCl4")), "G2"),
        "정확한 계수 없음": (run(m_vol("BaO", "LNO_half", lambda r: r["volumes"].update(kink_terms={}))), "G2"),
        "좌변에 반응물 아닌 항": (run(m_vol("NaCl", "Li", lambda r: _b2_leftodd(r))), "G2"),
        "⑤ 앵커 밖 (호스트 + Li)": (run(m_vol("HOST", "Li", lambda r: r["volumes"]["reactants"]["c2"].update(mixture_volume_per_atom_A3=9.0))), "G1b"),
        "상대 혼합에 O2": (run(m_vol("ZnO", "LNO_half", lambda r: r["volumes"]["reactants"]["c2"]["decomposition"].append({"phase": "O2", "amount_atom_frac": 0.0}))), "G1b"),
        "④ 호스트 4.25 V Li 안 내놓음": (run(m_win("HOST", lambda r: setp(r, "4.25", li_released_per_fu=0.0))), "G1b"),
        "④ 호스트 개시 ≥ 2.50": (run(m_win("HOST", lambda r: r.update(release_onset_V=2.6))), "G1b"),
        "④ 교차 경로 다름": (run(m_win("MgO", lambda r: setp(r, "3.50", gp_products=["MgS", "P2S7"]))), "G1b"),
        "④ 가장 가까운 줄로 읽음": (run(m_win("BaO", lambda r: setp(r, "3.75", row_index=3))), "G1b"),
        "G1c Li2S ≢ 호스트": (run(m_vol("Li2S", "Li", lambda r: r["volumes"]["products"]["Li3P"].update(volume_per_atom_A3=15.2))), "G1c"),
        "G1c CaCl2 ≢ CaS": (run(m_vol("CaS", "LNO_full", lambda r: r["volumes"]["reactants"]["c1"].update(mixture_volume_per_atom_A3=19.0))), "G1c"),
        "G1c 원자 보존 (창 반응식)": (run(m_win("LiF", lambda r: setp(r, "2.50", reaction=r["by_voltage"]["2.50"]["reaction"].replace(" + ", " + 2 ", 1)))), "G1c"),
    }
    bad = {k: v[0]["blocking"] for k, v in neg.items() if v[1] not in v[0]["blocking"] or "rows" in v[0]}
    chk(not bad, f"⛔음성: 막는 게이트마다 깨면 표를 안 낸다 — 결정 · G5 · B1 (재현 · 표시) · G1 (manifest · 도구 sha · 실행) · G3 · "
                 f"G3b (산물 · x 2e-6 · dE 2e-5) · G2 (행 · 부피 · 갭 · 정확한 계수 · 좌변) · G1b (⑤ 앵커 · O2 · ④ Li · 개시 · 교차 · 가장 가까운 줄) · "
                 f"G1c (Li2S · CaS · 원자 보존) ({bad})")
    # 비-막는 판정 — 거의 겹친 kink · φ_und · 새 축 0 개면 순위 없음
    from pymatgen.core import Composition as _C
    from pymatgen.analysis.reaction_calculator import Reaction as _R
    def tie(W):
        r = rows_of(W, "designs_vol", "BaO", "Li")[0]
        r2 = _R([_C(r["formula"]), _C("Li")], [_C(p) for p in ("LiP", "Li2S", "LiCl", "Li2O", "BaS")])
        r2.normalize_to(_C(r["formula"]), 0.1)
        s2 = str(r2)
        r["kinks"].append({"x": r["mixing_x"] + 0.01, "dE_eV_per_atom": r["dE_eV_per_atom"] + 5e-6, "reaction": s2})
        r["volumes"]["kink_terms"][s2] = {"x": r["mixing_x"] + 0.01, "terms": _b2_mod("interface_reactivity_v2").reaction_terms_exact(r2)}
        r["volumes"]["products"]["LiP"] = {"phase": "LiP", "volume_per_atom_A3": 18.0}
        W["gaps"]["LiP"] = {"band_gap_MP_eV": 0.5}
    r_t = run(tie)
    bt = {x["species"]: x for x in r_t.get("rows", [])}
    chk(not r_t["blocking"] and bt["BaO"]["values"]["sv_li"] is None and "거의 겹치는 kink" in bt["BaO"]["unknown_why"].get("sv_li", "")
        and bt["BaO"]["w5"]["Li"]["hull"]["n_tie"] == 1,
        "거의 겹친 kink (|ΔdE| ≤ 1e-5) 의 ΔV/V 를 못 내거나 w_⑤ 를 넘게 다르면 그 설계 ⑤ Li 는 모름 (구간 · 순위 셈 밖)")
    r_u = run(lambda W: W["gaps"].update({"BaS": {"error": "no MP entry"}}))
    bu = {x["species"]: x for x in r_u.get("rows", [])}
    chk(not r_u["blocking"] and bu["BaO"]["values"]["dphi_li"] is None and "미판정" in bu["BaO"]["unknown_why"].get("dphi_li", ""),
        "⑥: 갭을 못 찾은 산물 (미판정) 부피 분율 > 0.01 → δφ_wide 모름")
    real_adm = globals()["b2_admission"]
    try:
        globals()["b2_admission"] = lambda recs, sealed: (["d_ncm", "d_li"], {"G4": {}, "G7": {}, "G8": {}})
        r_n = run()
    finally:
        globals()["b2_admission"] = real_adm
    chk(not r_n["blocking"] and r_n.get("ranking") is None and "R12" not in r_n and "⛔_순위_없음" in r_n
        and all("position" not in x and "pareto_layer" not in x for x in r_n["rows"]) and r_n["summary"]["groups"]["B"] == 3,
        "⛔음성 §9: 새 연속 축이 하나도 못 들면 R10 · R11 · R12 · R13 을 내지 않는다 (축 ① · ③ 만의 순위 금지) — 게이트 · 표시 · 무리만")
    chk(_b2_out_refused(SENS_SEALED["li"]) and _b2_out_refused(PROP / "x_readout.json") and not _b2_out_refused(PROP / "cascade_axes_bundle2_readout_x.json"),
        "⛔음성: 묶음 1 봉인 판독 · 'bundle2' 없는 이름에는 쓰지 않는다")
    # ── 묶음 1 재현 (상시 절차 — 고친 판독기로 과거 마감부터) ───────────────────────────────────
    sealed_r, bind = b2_sealed()
    rep = b2_b1_repro(sealed_r)
    chk(not bind and not rep["problems"] and rep["selection"] == ["V2O5"] and rep["selection_sensitivity"] == ["Sb2O5", "SiO2"],
        f"묶음 1 재현: 봉인 sha16 결속 · 축 ① · ② · ③ 판독 · 합치기 (선택 {rep['selection']}) · +U 민감도 (선택 {rep['selection_sensitivity']}) "
        f"를 지금 판독기로 그대로 ({len(rep['problems'])} 곳 다름)")
    with tempfile.TemporaryDirectory() as td:
        q = Path(td) / "ncm.json"
        q.write_text(B2_SEALED["ncm"][0].read_text(encoding="utf-8").replace('"G4"', '"G4" ', 1), encoding="utf-8")
        _, bind2 = b2_sealed({**B2_SEALED, "ncm": (q, B2_SEALED["ncm"][1])})
    chk(any("sha16" in x for x in bind2), "⛔음성 결속: 봉인 판독 파일이 한 글자라도 바뀌면 sha16 결속이 깨진다")
    print(f"bundle2 selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all else 1


def b1_repro_main(argv):
    """--bundle1_repro — 묶음 1 판독 (축 ① · ② · ③) · 합치기 (선택 V2O5) · +U 민감도 (Sb2O5 · SiO2) 를 지금 판독기로 재현해 보인다."""
    sealed, bind = b2_sealed()
    r = b2_b1_repro(sealed)
    print(f"봉인 결속 (sha16): {'⭕' if not bind else '⛔ ' + '; '.join(bind)}")
    print(f"재현: {'⭕ 다른 곳 0' if not r['problems'] else '⛔ ' + str(len(r['problems']))} · 선택 {r['selection']} · +U 민감도 선택 {r['selection_sensitivity']}")
    for x in r["problems"][:20]:
        print("   ", x)
    return 0 if not bind and not r["problems"] and r["selection"] == ["V2O5"] and r["selection_sensitivity"] == ["Sb2O5", "SiO2"] else 1



# ▼▼▼ B3C 구역 시작 — 묶음 3C 판독 (이 구역 텍스트의 sha256 을 봉인 기록이 묶는다 · 바꾸면 판독이 멈춘다) ▼▼▼
# 카드 db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json (⏩ 개정 1 = EZ 반영) · 결정 D-2026-12-01-cascade-bundle3c-space
#   실행:  python3 tools/cascade/analyze_cathode_reactivity.py --bundle3c_seal [--out PATH]
#              → 봉인 1 단계 (결과 전 · ⑦ 계산 0 건 · 산물 류 ①–④ · 받기 계획 · 묶음 2 문 통과 목록 · 설정 · 해시)
#          python3 tools/cascade/analyze_cathode_reactivity.py --bundle3c_seal_finalize --seal STAGE1 --seal_sha256 H --fetch_log RUN/fetch_log.json
#                  --addenda ADD1,ADD2 [--supersedes OLD_FINAL] [--out PATH]
#              → 봉인 최종 (구조 받기 뒤 · bvlain 전 · 할라이드 암염 판 mp-id 칸 · 덧붙임 sha256 · 그 sha256 을 원장 ratification.prereg_seal_final_sha256 에 — 사용자)
#          python3 tools/cascade/analyze_cathode_reactivity.py --bundle3c RUN_DIR --seal FINAL --seal_sha256 H [--out PATH]
#              → 판독 (산물 bvlain 뒤 · G0 · G1 · G2 · G3 · G5 · G6 막는 게이트 → ⑦ 네 판 · G4 · G7 · 1등 · 근접 탈락표 · 묶음 2 나란히)
#          python3 tools/cascade/analyze_cathode_reactivity.py --selftest_bundle3c   (가상 원자료 · 토이 값만)
#   ⛔ 이 판독기가 못 하는 것:
#     · bvlain · MP 조회를 하지 않는다 — 러너 (tools/cascade/product_bvse_bvlain.py) · 구조 받기 (interface_reactivity_v2.py --fetch_structures)
#       출력과 묶음 2 원자료 · 마감 판독만 읽는다. pymatgen 없이 돌지 않는다 (산물 조성 · 반응식 계수 · 휘발 목록 대조).
#     · 묶음 2 를 다시 뽑지 않는다 — G1 은 묶음 2 마감 판독을 같은 원자료에서 그대로 다시 내서 비교만 한다 (다른 곳 0 이어야 판독).
#     · ⑦ 은 빈 격자 정적 길 열림 대리다 — 전도도 · 확산 · 활성화 에너지 · 계면 저항 · SEI 성장 속도가 아니다 (카드 §1c · §5b).
#       τ · E_xD 를 장벽 · Ea · 홉 속도로 쓰지 않는다 (개정 1 의 1 — 홉 수 줄 없음).
#     · X 류 (P³⁻ · As³⁻ · Sb³⁻ …) 는 계산하지 않았다 — lo (닫힘) · hi (열림) 두 판으로 묶기만 한다.
#     · 봉인된 것 (τ 규칙 · 기준 물질 · w · 류 규칙 · 설정 · 셀 규칙 · 문 목록 · ④ 호스트 규약 · 1등 규칙 · 게이트 순서) 을 바꾸는 손잡이가 없다.
#     · 카드가 정하지 않아 정한 것 (질문으로 올림): 네 판 모두에 G4 · G7 을 건다 · +w 는 1등 (공동) 하나하나에 · τ± 1등에는 G4 · G7 을
#       다시 걸지 않는다 (표지) · 거의 겹치는 kink · φ_U 모름은 판마다 · ρ 를 못 내면 '독립 승자 없음' 쪽.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════
B3C_CARD = PROP / "cascade_axes_bundle3c_space_estimand_2026_12_01.json"
B3C_DECISION = "D-2026-12-01-cascade-bundle3c-space"
B3C_B2_CLOSED = PROP / "cascade_axes_bundle2_closed_2026_11_11.json"
B3C_B2_READOUT = PROP / "cascade_axes_bundle2_readout_2026_11_11.json"
B3C_B2_READOUT_SHA16 = "877401dffdd08592"                 # 카드 §1b · 마감 1_확정 판독
B3C_B2_RAW = ROOT / "db" / "raw" / "cascade_axes_bundle2_2026_11_11"
B3C_SEAL_DIR = ROOT / "db" / "inputs" / "cascade_bundle3c_space_2026_12_01"
B3C_MARK_START = "# ▼▼▼ " + "B3C 구역 시작"
B3C_MARK_END = "# ▲▲▲ " + "B3C 구역 끝"
B3C_W = 0.01                                             # w_⑦ (§1b · §10 · 사용자 12-01)
B3C_PHI_U = 0.01                                         # φ_U > 0.01 이면 모름 (§2 판독량)
B3C_LEDGER_TOL = 1e-9                                    # 부피 장부 (G5)
B3C_EQ_TOL = 1e-9                                        # Li2S ≡ 호스트 · 같은 조성 (G5)
B3C_G4_MIN_N = 9                                         # G4 '아는 설계가 9 개 미만이면 C 판정 못 함'
B3C_RHO = 0.8                                            # G7 |ρ| ≥ 0.8
B3C_BOUNDARY_EV = 0.02                                   # 기록만 — 경계 몫 |E_3D − τ| ≤ 0.02 eV
B3C_HALIDES = ("LiCl", "LiBr", "LiI")
#: 네 판 (개정 1 의 3 · X 두 판 × 할라이드 두 판) — 판 이름 → (X 를 열림으로?, 할라이드 구조)
B3C_BRACKETS = {"lo_hull": (False, "hull"), "hi_hull": (True, "hull"), "lo_rs": (False, "rs"), "hi_rs": (True, "rs")}
#: 비퇴보 문 다섯 (§5 · 묶음 2 봉인 폭 그대로 · ④ 호스트 = 1 규약) — 축 → (호스트 값, 이름)
B3C_GATES = {"d_ncm": (0.0, "①"), "d_li": (0.0, "③"), "f_ins": (1.0, "④"), "sv_ncm": (0.0, "⑤NCM"), "dphi_li": (0.0, "⑥")}
#: 카드 본문 조각 (G5 꼴 — 판독기 상수가 카드에서 왔다)
B3C_CARD_TEXT = ("δ_NCM ≥ −10 meV/atom", "δ_Li ≥ −10 meV/atom", "f_ins ≥ 7/8", "s_V,NCM ≤ +1 %p", "δφ_wide ≥ −0.01", "w 0.01",
                 "φ_U (U-gap + U-struct + U-disorder + U-oxi + U-run) > 0.01", "|1 − 합| ≤ 1e-9", "|ΔdE| ≤ 1e-5 eV/atom",
                 "statistics.quantiles(n=4, method='inclusive')", "9 개 미만", "|ρ| ≥ 0.8", "ρ ≤ −0.8 도 같다", "⑦ ≥ +w",
                 "lo 판 ⑦ ≥ +w", "그와 w 안인 설계 (공동)", "네 판 (lo · hi × hull · 암염) 모두에서", "Li2S 설계 (조성 = 호스트) 의 ⑦ = 0 (|Δ| ≤ 1e-9)",
                 "CaCl2 ≡ CaS · MgCl2 ≡ MgS", "|E_3D − τ| ≤ 0.02 eV", "MP 갭 < 0.1 eV", "Co Cr Fe Mn Mo Ni V W", "4f (Nd Sm Gd)",
                 "갭 하한 < 0.1 eV", "Li 운반자가 없다 → 분자 0", "묶음 2 휘발 목록", "부피 회계는 두 판 모두 ⑥ 과 같은 hull 엔트리 그대로",
                 "호스트 = 1 (도펀트가 낳는 좁은 갭 · 금속 산물이 없다)", "877401dffdd08592")


def _b3c_runner():
    """러너 모듈 (순수 함수 · 상수 · 해시 — bvlain 을 import 하지 않는다)."""
    import importlib
    cd = str(ROOT / "tools" / "cascade")
    if cd not in sys.path:
        sys.path.insert(0, cd)
    return importlib.import_module("product_bvse_bvlain")


def b3c_section_sha(path=None):
    """이 판독기의 B3C 구역 (시작 표지 ~ 끝 표지) 텍스트 sha256 — 봉인 기록이 묶는다 (다른 구역 편집은 영향 없음 · 묶음 2 길은 G1 이 본다)."""
    t = Path(path or __file__).read_text(encoding="utf-8")
    i, j = t.index(B3C_MARK_START), t.index(B3C_MARK_END)
    return hashlib.sha256(t[i:j + len(B3C_MARK_END)].encode("utf-8")).hexdigest()


def b3c_card_check(card_text):
    B = _b3c_runner()
    return B.card_check(card_text) + [t for t in B3C_CARD_TEXT if t not in (card_text or "")]


def b3c_pre_class(f, gaps):
    """§2 ① → ④ (지도 · 구조 전 · 묶음 2 등급) — (류, 근거). 류 = M · U-gap · V · B0 · needs_structure (⑤ → ⑩ 은 구조 뒤).
    4f (Nd Sm Gd) 산물은 갭 하한 ≥ 0.1 eV 면 비금속 (⑦ 은 금속 / 비금속만 가른다) — +U · Cu 가 같이 있으면 U-gap 그대로."""
    g, basis = b2_product_class(f, gaps)
    els = set(_ax_pf(f))
    if g == "metallic":
        return "M", basis
    if g == "volatile":
        return "V", basis
    if g == "undetermined":
        gp = ((gaps or {}).get(f) or {}).get("band_gap_MP_eV")
        ok4f = (els & AX_4F and not (els & AX_TM_U) and isinstance(gp, (int, float)) and not isinstance(gp, bool)
                and math.isfinite(gp) and gp >= AX["metal_eV"])
        if not ok4f:
            return "U-gap", basis
        basis = f"{basis} → 4f 갭 하한 {gp:g} ≥ {AX['metal_eV']} 이라 비금속 (⑦ 은 금속 / 비금속만)"
    elif g not in ("wide", "narrow"):
        raise ValueError(f"{f}: 묶음 2 등급 {g} 를 모른다")
    if "Li" not in els:
        return "B0", f"Li 없는 비금속 — Li 운반자가 없다 ({basis})"
    return "needs_structure", basis


def b3c_li_rows(L):
    """묶음 2 원자료 Li 쪽 행 {종: 행} (설계 91 + HOST) · 문제 목록."""
    ix = ax_index((L.get("designs_vol") or []) + (L.get("host_vol") or []))
    rows, prob = {}, []
    for (sp, cat), rs in ix.items():
        if cat != "Li":
            continue
        if len(rs) != 1 or not _ax_ok(rs[0]):
            prob.append(f"{sp} × Li: 정상 행 {len(rs)} 개")
            continue
        rows[sp] = rs[0]
    return rows, prob


def b3c_li_products(L, gaps):
    """Li 쪽 끝점 (최소 kink + |ΔdE| ≤ 1e-5 kink) 산물 종류 → {reduced formula: {printed, recorded, b2 등급, 류 ①–④, designs}} · 문제.
    부피 · 몫은 세지 않는다 (§8 입력_미리_세기 — 종류만)."""
    rows, prob = b3c_li_rows(L)
    prods = {}
    for sp in sorted(rows):
        r = rows[sp]
        kk, why = b2_kinks(r, lambda rx: rx)
        if kk is None:
            prob.append(f"{sp} × Li: {why}")
            continue
        pv = (r.get("volumes") or {}).get("products") or {}
        names = set()
        for rx in [r["reaction"]] + [x for _, x in kk["tie"]]:
            try:
                _, R = _b2_sides(r, rx)
            except ValueError as ex:
                prob.append(f"{sp} × Li: {ex}")
                continue
            for c, f, comp in R:
                rf = comp.reduced_formula
                rec = pv.get(rf) or pv.get(f)
                if not isinstance(rec, dict):
                    prob.append(f"{sp} × Li: 산물 {rf} 기록 없음")
                    continue
                d = {k: rec.get(k) for k in ("material_id", "entry_id", "spacegroup", "nsites", "volume_per_atom_A3", "energy_per_atom_eV")}
                old = prods.get(rf)
                if old is None:
                    g, basis = b2_product_class(f, gaps)
                    pc, pb = b3c_pre_class(f, gaps)
                    prods[rf] = {"printed": f, "elements": sorted({e.symbol for e in comp.elements}), "recorded": d, "b2_grade": g,
                                 "b2_basis": basis, "pre_class": pc, "pre_basis": pb, "designs": []}
                elif old["recorded"] != d:
                    prob.append(f"산물 {rf}: 설계마다 기록 (mp-id · 부피) 이 다르다")
                names.add(rf)
        for rf in names:
            prods[rf]["designs"].append(sp)
    for p in prods.values():
        p["designs"].sort()
    return prods, prob


def b3c_records_by_mid(L):
    """묶음 2 원자료의 엔트리 기록 (산물 · 반응물 분해 · 아지로다이트) — {material_id: 기록} (기준 물질 대조용)."""
    out = {}
    for r in (L.get("designs_vol") or []) + (L.get("host_vol") or []):
        v = r.get("volumes") or {}
        recs = list((v.get("products") or {}).values())
        for t in ("c1", "c2"):
            recs += ((v.get("reactants") or {}).get(t) or {}).get("decomposition") or []
        if isinstance(v.get("argyrodite_Li6PS5Cl"), dict):
            recs.append(v["argyrodite_Li6PS5Cl"])
        for x in recs:
            if isinstance(x, dict) and x.get("material_id"):
                out.setdefault(x["material_id"], {k: x.get(k) for k in ("phase", "material_id", "entry_id", "spacegroup", "nsites",
                                                                        "volume_per_atom_A3", "energy_per_atom_eV")})
    return out


def b3c_gate_eval(values):
    """비퇴보 문 다섯 — {축: {pass, margin, value}} · pass None = 모름 ('모름' 으로 탈락). 문턱 = 호스트 ± 봉인 폭 (방향 = 묶음 2 방향 표)."""
    out = {}
    for a, (h, _) in B3C_GATES.items():
        x = (values or {}).get(a)
        if x is None or (isinstance(x, float) and not math.isfinite(x)):
            out[a] = {"pass": None, "margin": None, "value": None}
            continue
        m = (x - (h - B2_W[a])) if B2_DIR[a] == "larger" else ((h + B2_W[a]) - x)
        out[a] = {"pass": m >= 0, "margin": m, "value": x}
    return out


def b3c_gates_all(ev):
    return all(v["pass"] is True for v in ev.values())


def b3c_line_a(rows):
    """묶음 2 판독 줄 A — [(조성 열쇠, [종…])] (무리 A · in_line · 같은 조성은 한 줄 · 카드 §1b)."""
    u = {}
    for r in rows:
        if r.get("group") == "A" and r.get("in_line"):
            u.setdefault(_b2_key(r["formula"]), []).append(r["species"])
    return sorted(((k, sorted(v)) for k, v in u.items()), key=lambda t: t[1])


def b3c_gate_pass(readout):
    """개정 1 의 6 — 닫힌 묶음 2 판독 (값 그대로 · 새 순위 아님) 에서 문 다섯을 지나는 설계 목록 · 개수 (줄 A · 91). 기계적."""
    rows = readout["rows"]
    per = {r["species"]: b3c_gate_eval(r.get("values")) for r in rows}
    line = b3c_line_a(rows)
    pa = [sp for _, sp in line if b3c_gates_all(per[sp[0]])]
    p91 = sorted(s for s in per if b3c_gates_all(per[s]))
    gp = {"rule": "§5 비퇴보 문 — ① δ_NCM ≥ −10 · ③ δ_Li ≥ −10 · ④ f_ins ≥ 7/8 (호스트 = 1) · ⑤NCM s_V,NCM ≤ +1 · ⑥ δφ_wide ≥ −0.01 · 모름 = 탈락",
          "line_A": {"units": [sp for _, sp in line], "n_units": len(line), "pass_units": pa, "n_pass": len(pa)},
          "all_91": {"n": len(per), "pass_species": p91, "n_pass": len(p91)},
          "per_design": {s: {a: {k: v[k] for k in ("pass", "margin")} for a, v in ev.items()} for s, ev in sorted(per.items())}}
    gp["sha256"] = hashlib.sha256(json.dumps(gp, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()
    return gp


def _b3c_sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def b3c_seal_stage1(card_path=None, readout_path=None, raw_dir=None, closed_path=None, card_refs=None, check_sha16=True, tools=None):
    """봉인 1 단계 (§3b 봉인_기록 · 결과 전) — 사전 하나. ValueError = 카드 · 묶음 2 기록과 안 맞음 (쓰지 않는다)."""
    B = _b3c_runner()
    cp = Path(card_path or B3C_CARD)
    ct = cp.read_text(encoding="utf-8")
    miss = b3c_card_check(ct)
    if miss:
        raise ValueError(f"카드에 없는 조각 {miss[:4]}")
    card = json.loads(ct)
    if card_refs is None:
        card_refs, rp = B.parse_card_refs(card)
        if rp:
            raise ValueError("; ".join(rp))
    rop = Path(readout_path or B3C_B2_READOUT)
    raw = rop.read_bytes()
    if check_sha16 and hashlib.sha256(raw).hexdigest()[:16] != B3C_B2_READOUT_SHA16:
        raise ValueError("묶음 2 판독 sha16 이 카드 §1b 와 다르다")
    ro = json.loads(raw.decode("utf-8"))
    rd = Path(raw_dir or B3C_B2_RAW)
    L = b2_load(rd)
    if L["problems"] or not isinstance(L.get("gaps_vol"), dict):
        raise ValueError(f"묶음 2 원자료를 못 읽는다 {L['problems'][:3]}")
    gv = L["gaps_vol"]["gaps"]
    prods, prob = b3c_li_products(L, gv)
    if prob:
        raise ValueError("; ".join(prob[:5]))
    bym = b3c_records_by_mid(L)
    refs = []
    for r in card_refs:
        rec = bym.get(r["mp_id"])
        if not rec or rec["phase"] != r["name"] or rec["spacegroup"] != r["spacegroup"] or r.get("nsites_card") not in (None, rec["nsites"]):
            raise ValueError(f"기준 물질 {r['name']} ({r['mp_id']}) 의 묶음 2 기록이 카드와 다르다 ({rec})")
        refs.append({**r, "key": f"{r['name']}_{r['mp_id']}", "recorded": rec})
    plan = {}
    for rf, p in sorted(prods.items()):
        if p["pre_class"] != "needs_structure":
            continue
        rec = p["recorded"]
        key = f"{rf}_{rec['material_id']}"
        p["item_key"] = key
        plan[key] = {"key": key, "formula": rf, "roles": ["product"], "chemsys": p["elements"],
                     "request": {"material_id": rec["material_id"], "entry_id": rec["entry_id"]},
                     "recorded": {k: rec[k] for k in ("spacegroup", "nsites", "volume_per_atom_A3", "energy_per_atom_eV")}}
    from pymatgen.core import Composition
    for r in refs:
        if r["key"] in plan:
            plan[r["key"]]["roles"].append("ref")
        else:
            rec = r["recorded"]
            plan[r["key"]] = {"key": r["key"], "formula": r["name"], "roles": ["ref"],
                              "chemsys": sorted({e.symbol for e in Composition(r["name"]).elements}),
                              "request": {"material_id": rec["material_id"], "entry_id": rec["entry_id"]},
                              "recorded": {k: rec[k] for k in ("spacegroup", "nsites", "volume_per_atom_A3", "energy_per_atom_eV")}}
    fetch = [plan[k] for k in sorted(plan)] + [
        {"key": None, "formula": h, "roles": ["halide_rocksalt"], "chemsys": sorted({e.symbol for e in Composition(h).elements}),
         "request": {"spacegroup_number": 225, "rule": "같은 MP 판 · GGA_GGA+U · reduced formula 같음 · 공간군 225 (symprec 0.1) · energy_per_atom 최저"},
         "recorded": None} for h in B3C_HALIDES]
    cnt = {}
    for p in prods.values():
        cnt[p["pre_class"]] = cnt.get(p["pre_class"], 0) + 1
    clo = json.loads(Path(closed_path or B3C_B2_CLOSED).read_text(encoding="utf-8"))
    sums = rd / "SHA256SUMS"
    seal = {"schema": "cascade_bundle3c_prereg_seal/v1", "stage": "stage1", "decision": B3C_DECISION,
            "card": {"path": "db/properties/" + cp.name, "sha256": hashlib.sha256(ct.encode("utf-8")).hexdigest()},
            "⛔": "결과 전 — ⑦ 값 · 산물 부피 몫 · 지도 · τ 없음 (이 기록은 규칙 · 설정 · 목록 · 해시만)",
            "bvlain": {"version": B.BVLAIN_VERSION, "wheel": B.WHEEL, "files_sha256": B.BVLAIN_FILES},
            "lock": {"path": B.LOCK_REL, "sha256": B.LOCK_SHA256, "python": B.PYTHON_LOCK},
            "settings": B.SETTINGS,
            "oxidation_rule": card["3b_계산_설정_봉인 (결과 전 · 해시로 묶는다)"]["산화수"],
            "cell_rule": card["3b_계산_설정_봉인 (결과 전 · 해시로 묶는다)"]["셀"],
            "class_rules": {"order": list(B.CLASS_ORDER), "card_text": card["2_그것을_재는_양"]["산물_류 (앞 칸이 이긴다 · 결과 전 봉인)"],
                            "li_plus_anions": [list(x) for x in B.LI_ANIONS], "phi_U_max": B3C_PHI_U, "ledger_tol": B3C_LEDGER_TOL,
                            "near_tie_dE_eV_per_atom": B2_T["tie_dE_eV"], "volatile_list": list(B2_VOLATILE),
                            "plusU_elements": sorted(AX_TM_U), "f4_elements": sorted(AX_4F), "metal_gap_eV": AX["metal_eV"]},
            "tau_rule": {"rule": "τ-R 기준 물질 중간점 (§3b · §10 ①)", "g3_gap_eV": str(B.G3_GAP_EV), "round": f"{B.TAU_QUANT} ROUND_HALF_UP",
                         "step": "s = ¼ (min_P − max_F)", "tau_pm": "τ ± s (반올림 안 함)", "classify": "E_3D ≤ τ → C · 아니면 N (inf 포함)",
                         "tau_pm_use": "표지 (거부권 아님 · §10 ⑦)"},
            "w7": B3C_W, "winner_rule": {"brackets": list(B3C_BRACKETS), "plus_w": "1등 (공동) 의 ⑦ ≥ +w (판마다)", "co_winner": "판 최대와 w 안",
                                          "g4_min_n": B3C_G4_MIN_N, "rho": B3C_RHO},
            "refs": refs, "gates_bundle2": {"widths": {a: B2_W[a] for a in B3C_GATES}, "directions": {a: B2_DIR[a] for a in B3C_GATES},
                                             "host_values": {a: h for a, (h, _) in B3C_GATES.items()}, "f_ins_host_convention": 1.0},
            "gate_pass": b3c_gate_pass(ro),
            "bundle2_side_by_side": {"pareto_layer1": clo["1_확정"]["R13_선택 (무리 A 줄의 Pareto 층 1 · DFT 확인 후보 · 결론 아님)"],
                                     "leximin_top10": clo["1_확정"]["R10_약점_순위_상위_10 (leximin 순)"]},
            "products": prods, "product_counts_pre": cnt, "fetch_plan": fetch,
            "halide_rocksalt": {h: None for h in B3C_HALIDES},
            "bundle2_sources": {"closed": {"path": str(Path(closed_path or B3C_B2_CLOSED).relative_to(ROOT)) if Path(closed_path or B3C_B2_CLOSED).is_relative_to(ROOT) else str(closed_path),
                                           "sha256": _b3c_sha(closed_path or B3C_B2_CLOSED)},
                                "readout": {"path": str(rop.relative_to(ROOT)) if rop.is_relative_to(ROOT) else str(rop), "sha256": hashlib.sha256(raw).hexdigest()},
                                "raw_SHA256SUMS": {"path": str(sums.relative_to(ROOT)) if sums.is_relative_to(ROOT) else str(sums),
                                                   "sha256": _b3c_sha(sums) if sums.is_file() else None}},
            "tools_sha256": tools if tools is not None else b3c_tools_sha(),
            "order": card["3b_계산_설정_봉인 (결과 전 · 해시로 묶는다)"]["순서_봉인"]}
    return seal


def b3c_tools_sha():
    B = _b3c_runner()
    return {B.SELF_REL: _b3c_sha(ROOT / B.SELF_REL), "tools/cascade/analyze_cathode_reactivity.py#B3C": b3c_section_sha(),
            "tools/oxidation/interface_reactivity_v2.py": _b3c_sha(ROOT / "tools" / "oxidation" / "interface_reactivity_v2.py")}


def b3c_addenda_records(paths, card_sha):
    """덧붙임 파일들 → [{path, sha256, decision}] — 파일이 있어야 하고 카드 경로 · 카드 sha256 (그 덧붙임이 적은 때) 이 지금 카드와 같아야 한다.
    러너 ADDENDA_REL 이 다 있어야 한다 (덧붙임 2 의 G6 '해당 없음' 규칙을 러너 · 판독기가 쓰므로). ValueError = 안 맞음."""
    B = _b3c_runner()
    out = []
    for raw in paths:
        rel = str(raw)
        fp = Path(rel) if Path(rel).is_absolute() else ROOT / rel
        if not fp.is_file():
            raise ValueError(f"덧붙임 {rel} 이 없다")
        j = json.loads(fp.read_text(encoding="utf-8"))
        if j.get("card") != "db/properties/" + B3C_CARD.name or j.get("card_sha256_at_addendum") != card_sha:
            raise ValueError(f"덧붙임 {fp.name} 의 카드 · 카드 sha256 이 지금 카드와 다르다")
        out.append({"path": str(fp.relative_to(ROOT)) if fp.is_relative_to(ROOT) else rel, "sha256": _b3c_sha(fp), "decision": j.get("decision")})
    miss = sorted(set(B.ADDENDA_REL) - {a["path"] for a in out})
    if miss:
        raise ValueError(f"묶어야 할 덧붙임이 빠졌다 {miss}")
    return out


def b3c_seal_finalize(stage1_path, stage1_sha, fetch_log_path, tools=None, addenda=None, supersedes=None):
    """봉인 최종 — 1 단계 + fetch_log (sha · 할라이드 암염 판 mp-id) + 덧붙임 sha256 (+ 대체하는 옛 최종 봉인 기록) — 사전. ValueError = 안 맞음."""
    raw = Path(stage1_path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != stage1_sha:
        raise ValueError("봉인 1 단계 sha256 이 받은 값과 다르다")
    s1 = json.loads(raw.decode("utf-8"))
    if s1.get("stage") != "stage1":
        raise ValueError("1 단계 봉인이 아니다")
    fp = Path(fetch_log_path)
    fl = json.loads(fp.read_text(encoding="utf-8"))
    if (fl.get("seal") or {}).get("sha256") != stage1_sha:
        raise ValueError("fetch_log 가 이 봉인 1 단계로 받은 것이 아니다")
    if fl.get("ok") is not True or fl.get("same_mp_version") is not True:
        raise ValueError(f"fetch_log 가 통과가 아니다 ({fl.get('refused')})")
    hal = {}
    for it in fl.get("items") or []:
        if "halide_rocksalt" in it.get("roles", []):
            fe = it.get("fetched") or {}
            hal[it["formula"]] = {"key": it["key"], "material_id": (it.get("returned") or {}).get("material_id"),
                                  "entry_id": (it.get("returned") or {}).get("entry_id"), "spacegroup": fe.get("spacegroup"),
                                  "spacegroup_number": fe.get("spacegroup_number"), "nsites": fe.get("nsites"),
                                  "volume_per_atom_A3": fe.get("volume_per_atom_A3"), "energy_per_atom_eV": fe.get("energy_per_atom_eV"),
                                  "n_candidates": len(it.get("rocksalt_candidates") or []), "structure_sha256": it.get("structure_sha256")}
    if sorted(hal) != sorted(B3C_HALIDES) or any(v["spacegroup_number"] != 225 for v in hal.values()):
        raise ValueError(f"할라이드 암염 판이 셋 다 없다 · 공간군 225 아님 ({sorted(hal)})")
    keys = {it["key"] for it in fl.get("items") or []}
    need = {p["key"] for p in s1["fetch_plan"] if p.get("key")}
    if not need <= keys:
        raise ValueError(f"받기 계획의 항목이 fetch_log 에 없다 {sorted(need - keys)[:4]}")
    fin = {**s1, "stage": "final", "stage1_sha256": stage1_sha, "halide_rocksalt": hal,
           "fetch_log": {"path": str(fp.relative_to(ROOT)) if fp.is_absolute() and fp.is_relative_to(ROOT) else str(fp),
                         "sha256": _b3c_sha(fp), "mp_db_version": fl.get("mp_db_version_before"),
                         "mp_version_equals_bundle2": fl.get("mp_version_equals_bundle2"), "verdict_counts": fl.get("verdict_counts")},
           "tools_sha256_stage1": s1.get("tools_sha256"), "tools_sha256": tools if tools is not None else b3c_tools_sha(),
           "addenda": b3c_addenda_records(addenda if addenda is not None else _b3c_runner().ADDENDA_REL, s1["card"]["sha256"])}
    if supersedes:
        sp_ = Path(supersedes)
        old = json.loads(sp_.read_text(encoding="utf-8"))
        if old.get("stage") != "final" or old.get("stage1_sha256") != stage1_sha:
            raise ValueError("대체하는 옛 봉인이 같은 1 단계의 최종 봉인이 아니다")
        fin["supersedes_final"] = {"path": str(sp_.relative_to(ROOT)) if sp_.is_absolute() and sp_.is_relative_to(ROOT) else str(sp_),
                                   "sha256": _b3c_sha(sp_),
                                   "why": "러너 · 판독기가 바뀌었다 (덧붙임 2 — G6 두 셀 대조 해당 없음 · G6 로 멈춘 시도 보관) — 도구 해시를 다시 묶는다"}
    return fin


# ── 판독 ────────────────────────────────────────────────────────────────────────────────────────────────────────
def b3c_classifier(classes, runs, seal, tau):
    """류 → 판마다의 이름. cls(rf, which_halide) — 'C' · 'N' · 'X' · 'B0' · 'M' · 'V' · U-*. τ = Decimal 문자열.
    지도를 그린 산물 = 실행 status ok → E_3D ≤ τ 면 C · U-run → U-run. 할라이드 rs 판 = 암염 판 구조의 류 · 실행 (부피는 hull 그대로)."""
    B = _b3c_runner()
    hal = seal.get("halide_rocksalt") or {}

    def item_label(key, e="E_3D"):
        c = classes["items"][key]["class"]
        if c != "MAP":
            return c
        r = runs[key]
        if r["status"] == "U-run":
            return "U-run"
        if r["status"] != "ok":
            raise ValueError(f"{key}: 실행 status {r['status']} (G6)")
        return B.classify_cn(r["barriers"][e], tau)

    def cls(rf, poly, e="E_3D"):
        p = classes["products"][rf]
        if poly == "rs" and rf in hal:
            return item_label(hal[rf]["key"], e)
        if p["class"] != "MAP":
            return p["class"]
        return item_label(p["item_key"], e)
    return cls


def b3c_frac(row, rxn, gaps, cls, extra=None):
    """한 반응식 (⑥ 과 같은 회계 · b2_phi 의 산물 부피) → 판마다 몫 · 장부. (사전, None) | (None, 사유).
    extra(rf, poly) → {'e3d': …, 'anions': …} (기록만 열 — 경계 몫 · 음이온 군 · 1D/2D)."""
    ph, why = b2_phi(row, rxn, gaps)
    if ph is None:
        return None, why
    from pymatgen.core import Composition
    tot = ph["V_products_A3"]
    out = {}
    for bk, (x_open, poly) in B3C_BRACKETS.items():
        V = {"C": 0.0, "N": 0.0, "B0": 0.0, "M": 0.0, "V": 0.0, "X": 0.0}
        U, prods, xs, c1, c2, bd, grp = {}, [], [], 0.0, 0.0, 0.0, {}
        for p in ph["products"]:
            rf = Composition(p["product"]).reduced_formula
            c = cls(rf, poly)
            v = float(p["volume_A3"])
            if c in V:
                V[c] += v
            elif c.startswith("U-"):
                U[c] = U.get(c, 0.0) + v
            else:
                raise ValueError(f"{rf}: 모르는 류 {c}")
            if c == "X":
                xs.append(rf)
            if extra is not None and c in ("C", "N"):
                ex = extra(rf, poly)
                c1 += v if cls(rf, poly, "E_1D") == "C" else 0.0
                c2 += v if cls(rf, poly, "E_2D") == "C" else 0.0
                bd += v if ex.get("boundary") else 0.0
                g = ex.get("anion_group") or "?"
                grp.setdefault(g, {"C": 0.0, "N": 0.0})[c] += v / tot
            prods.append({"product": rf, "class": c, "volume_share": v / tot, "material_id_hull": p.get("material_id_hull")})
        fx = V["X"] / tot
        f = V["C"] / tot + (fx if x_open else 0.0)
        phi = {"phi_N": V["N"] / tot, "phi_B0": V["B0"] / tot, "phi_met": V["M"] / tot, "phi_V": V["V"] / tot, "phi_X": fx,
               "phi_U": sum(U.values()) / tot}
        led = f + phi["phi_N"] + phi["phi_B0"] + phi["phi_met"] + phi["phi_V"] + phi["phi_U"] + (0.0 if x_open else fx)
        out[bk] = {"f": f, **phi, "phi_U_by_reason": {k: v / tot for k, v in sorted(U.items())}, "ledger_sum": led,
                   "X_phases": sorted(set(xs)), "products": prods,
                   **({"f_1D_기록만": c1 / tot + (fx if x_open else 0.0), "f_2D_기록만": c2 / tot + (fx if x_open else 0.0),
                       "boundary_share_기록만": bd / tot, "anion_group_기록만": grp} if extra is not None else {})}
    return out, None


def b3c_row7(row, gaps, cls, extra=None):
    """한 행 (설계 · 호스트 × Li) — 판마다 {value (= f · 모름이면 None), why, frac, n_tie, tie_spread}.
    φ_U > 0.01 이면 모름 (사유별 몫) · 거의 겹치는 kink (|ΔdE| ≤ 1e-5) 의 f 가 w 를 넘게 다르거나 그 kink 의 φ_U > 0.01 · 못 읽음이면 모름."""
    base, why = b3c_frac(row, None, gaps, cls, extra)
    if base is None:
        return {bk: {"value": None, "why": why} for bk in B3C_BRACKETS}
    kk, kwhy = b2_kinks(row, lambda rx: b3c_frac(row, rx, gaps, cls)[0])
    out = {}
    for bk in B3C_BRACKETS:
        b = base[bk]
        o = {"frac": b, "value": None, "why": None}
        if b["phi_U"] > B3C_PHI_U:
            o["why"] = f"φ_U {b['phi_U']:.4f} > 0.01 ({', '.join(f'{k} {v:.4f}' for k, v in b['phi_U_by_reason'].items())})"
        elif kk is None:
            o["why"] = kwhy
        else:
            tv = [v for _, v in kk["tie"]]
            o["n_tie"] = len(tv)
            if any(v is None for v in tv):
                o["why"] = "거의 겹치는 kink 의 몫을 못 낸다"
            elif any(v[bk]["phi_U"] > B3C_PHI_U for v in tv):
                o["why"] = "거의 겹치는 kink 의 φ_U > 0.01"
            else:
                sp = max((abs(v[bk]["f"] - b["f"]) for v in tv), default=0.0)
                o["tie_spread"] = sp
                if sp > B3C_W:
                    o["why"] = f"거의 겹치는 kink (|ΔdE| ≤ 1e-5) 와 f 차 {sp:.4f} > w"
                else:
                    o["value"] = b["f"]
        out[bk] = o
    return out


def b3c_iqr_g4(units_vals):
    """G4 (판 하나) — units_vals = [⑦ | None] (줄 A 조성마다). {n, iqr, pass, why}."""
    v = [x for x in units_vals if x is not None]
    if len(v) < B3C_G4_MIN_N:
        return {"n": len(v), "iqr": b2_iqr(v), "pass": False, "why": f"C 판정 못 함 (모름이 많다 · ⑦ 을 아는 줄 A 조성 {len(v)} < 9)"}
    iq = b2_iqr(v)
    if iq is None or iq < B3C_W:
        return {"n": len(v), "iqr": iq, "pass": False, "why": "C 후보 사이에서 ⑦ 이 갈리지 않는다 — 1등 없음 (IQR < w)"}
    return {"n": len(v), "iqr": iq, "pass": True, "why": None}


def b3c_rho(pairs):
    """Spearman ρ — pairs = [(⑦, ⑥)] (둘 다 '클수록' · 둘 다 아는 것만). (ρ, n)."""
    pr = [(a, b) for a, b in pairs if a is not None and b is not None]
    return _spearman([a for a, _ in pr], [b for _, b in pr]), len(pr)


def b3c_winners(cands, vals):
    """1등 규칙 (§5 · 개정 1 의 3) — cands = 문 다섯을 지나고 네 판 ⑦ 이 다 있는 줄 A 조성 · vals[조성][판] = ⑦.
    판마다: 최대 m · 1등 (공동) = ⑦ ≥ m − w 이고 ⑦ ≥ +w 인 조성 · 최종 = 네 판 1등 (공동) 의 교집합. ({판: [..]}, [최종])."""
    per = {}
    for bk in B3C_BRACKETS:
        if not cands:
            per[bk] = []
            continue
        m = max(vals[u][bk] for u in cands)
        per[bk] = sorted(u for u in cands if vals[u][bk] >= m - B3C_W and vals[u][bk] >= B3C_W)
    fin = sorted(set.intersection(*(set(v) for v in per.values()))) if per else []
    return per, fin


def b3c_overlap(rho_line_a, rho_91):
    """G7 (판 하나) — 줄 A 와 91 중 어느 쪽이든 |ρ| ≥ 0.8 이면 겹침 (ρ ≤ −0.8 도 · 사용자 12-01) · ρ 를 못 내면 독립을 보일 수 없어 겹침 쪽."""
    return any(r is None or abs(r) >= B3C_RHO for r in (rho_line_a, rho_91))


def b3c_g5(per_tau, same_groups, brackets=None):
    """G5 — 문제 목록 (빈 목록 = 통과). per_tau[τ] = {host, designs, d7} · 호스트 ⑦ 이 판마다 정의 (τ) · 장부 합 = 1 (|1 − 합| ≤ 1e-9 ·
    설계 · 호스트 · τ± 모두) · Li2S 설계 ⑦ = 0 (|Δ| ≤ 1e-9) · 같은 조성 설계 (CaCl2 ≡ CaS · MgCl2 ≡ MgS 꼴) ⑦ 같음."""
    bks = list(brackets or B3C_BRACKETS)
    g5 = []
    P0 = per_tau["tau"]
    for bk in bks:
        if P0["host"][bk]["value"] is None:
            g5.append(f"호스트 ⑦ 이 {bk} 판에서 정의되지 않는다 ({P0['host'][bk].get('why')})")
    for tn, P in per_tau.items():
        for sp, d in [("HOST", P["host"])] + list(P["designs"].items()):
            for bk, o in d.items():
                fr = o.get("frac")
                if fr is not None and abs(1.0 - fr["ledger_sum"]) > B3C_LEDGER_TOL:
                    g5.append(f"{sp} {bk} ({tn}): 부피 장부 합 {fr['ledger_sum']:.12f} ≠ 1")
    if "Li2S" in P0["d7"]:
        for bk in bks:
            v = P0["d7"]["Li2S"][bk]
            if v is None or abs(v) > B3C_EQ_TOL:
                g5.append(f"Li2S 설계 ⑦ ({bk}) = {v} ≠ 0 (조성 = 호스트)")
    for grp in same_groups:
        a = grp[0]
        for b in grp[1:]:
            for tn, P in per_tau.items():
                for bk in bks:
                    x, y = P["d7"][a][bk], P["d7"][b][bk]
                    if (x is None) != (y is None) or (x is not None and abs(x - y) > B3C_EQ_TOL):
                        g5.append(f"{a} ≢ {b}: ⑦ {bk} ({tn})")
    return g5


def b3c_tau_label(final, fin_minus, fin_plus):
    """τ± 표지 (§3b 민감도_쓰는_법 · 거부권 아님) — 주 τ 의 1등이 τ− · τ+ 모두에서도 1등 (공동 포함) 이면 'τ 강건' · 아니면 'τ 민감'."""
    return {u: ("τ 강건" if (u in fin_minus and u in fin_plus) else "τ 민감") for u in final}


def b3c_rank(units, vals, bk):
    """⑦ 순위 (기록만 · 묶음 2 R9 꼴) — r = 1 + #(⑦ 가 w 를 넘게 큰 조성)."""
    k = [u for u in units if vals[u][bk] is not None]
    return {u: 1 + sum(1 for v in k if vals[v][bk] - vals[u][bk] > B3C_W) for u in k}


def b3c_texts(card):
    """카드 §5a · §5b (+ 개정 1 의 1 이 더한 금지) · §5c 원문 (판독은 문장을 새로 쓰지 않는다)."""
    am = [v for k, v in card.items() if k.startswith("⏩_개정_1")][0]
    return {"allowed_5a": card["5a_나오면_말할_수_있는_것"], "forbidden_5b": card["5b_나와도_말하지_않을_것"],
            "forbidden_amendment1_1": am["1_홉_수_줄_빼기 (EZ Q2 P1)"], "not_same_table_5c": card["5c_한_표에_놓으면_안_되는_것"]}


def _b3c_load(run_dir):
    """실행 폴더 → {fetch, classes, refs, tau, products, manifest, problems}."""
    B = _b3c_runner()
    d, out = Path(run_dir), {"problems": []}
    for k in ("fetch", "classes", "tau", "manifest"):
        p = d / B.FILES[k]
        try:
            out[k] = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else None
        except ValueError:
            out[k] = None
            out["problems"].append(f"{p.name} 를 못 읽는다")
    for k in ("refs", "products"):
        p = d / B.FILES[k]
        try:
            out[k] = B.read_jsonl(p) if p.is_file() else None
        except ValueError as ex:
            out[k] = None
            out["problems"].append(str(ex))
    return out


def b3c_g0_invocations(invs, run_dir):
    """보관 (--archive_attempt) 을 반영한 실행 기록 — (지금 시도의 실행들, 보관된 실행 번호, 문제). 보관 실행은 앞선 번호만 가리켜야 하고
    (겹치지 않게) · 그 보관 기록 파일 sha256 · 옮긴 파일 해시가 지금과 같아야 하고 · 보관된 τ 기록은 G6 불통과 (산물 안 엶) 여야 한다.
    보관된 실행은 지금 봉인과 다른 러너 · 봉인으로 돌았어도 된다 (G0 가 지금 시도에만 같은 해시를 요구한다)."""
    archived, prob = set(), []
    for i, x in enumerate(invs):
        if x.get("step") != "archive_attempt":
            continue
        idx = x.get("archived_invocations")
        if not isinstance(idx, list) or any((not isinstance(j, int)) or j >= i or j < 0 or j in archived or invs[j].get("step") == "archive_attempt" for j in idx):
            prob.append(f"보관 {x.get('name')}: 가리키는 실행 번호가 이상하다 ({idx})")
            continue
        d = Path(run_dir) / str(x.get("name"))
        ar = d / "archive_record.json"
        if not ar.is_file() or _b3c_sha(ar) != x.get("archive_record_sha256"):
            prob.append(f"보관 {x.get('name')}: 보관 기록 파일이 없거나 해시가 다르다")
            continue
        rec = json.loads(ar.read_text(encoding="utf-8"))
        files = rec.get("files_sha256") or {}
        if files != x.get("files_sha256") or any(not (d / f).is_file() or _b3c_sha(d / f) != h for f, h in files.items()):
            prob.append(f"보관 {x.get('name')}: 옮긴 파일 해시가 보관 기록과 다르다")
            continue
        tg = rec.get("tau_gate") or {}
        if tg.get("g6_ok") is not False or tg.get("ok_for_products") is not False:
            prob.append(f"보관 {x.get('name')}: G6 로 멈춘 시도가 아니다 (그런 τ 는 보관 · 다시 하지 않는다)")
            continue
        if "tau_record.json" in files:
            t = json.loads((d / "tau_record.json").read_text(encoding="utf-8"))
            if (t.get("g6") or {}).get("ok") is not False or t.get("ok_for_products") is not False:
                prob.append(f"보관 {x.get('name')}: 보관된 τ 기록이 G6 불통과가 아니다")
                continue
        archived |= set(idx)
    active = [x for i, x in enumerate(invs) if i not in archived and x.get("step") != "archive_attempt"]
    return active, archived, prob


def b3c_readout(run_dir, seal_path, seal_sha, ov=None):
    """카드 §4 · §5 대로 판독. ov = selftest 주입 (ledger · card_path · b2_raw · b2_readout_path · closed_path · b2_overrides · card_refs ·
    skip_g1). 막는 게이트 (결정 · 봉인 · G0 · G1 · G2 · G5 · G6) 하나라도 불통과면 표 없음 (멈춘다) · G3 불통과면 'C 판정 없음' 으로 닫는다."""
    ov = ov or {}
    B = _b3c_runner()
    res = {"card": "db/properties/" + B3C_CARD.name, "decision": B3C_DECISION, "run_dir": str(run_dir),
           "constants": {"w7": B3C_W, "phi_U_max": B3C_PHI_U, "ledger_tol": B3C_LEDGER_TOL, "g4_min_n": B3C_G4_MIN_N, "rho": B3C_RHO,
                         "brackets": {k: {"X_open": v[0], "halide": v[1]} for k, v in B3C_BRACKETS.items()},
                         "gates": {a: {"host": h, "width": B2_W[a], "direction": B2_DIR[a], "name": n} for a, (h, n) in B3C_GATES.items()}},
           "⛔": "⑦ 은 빈 격자 정적 길 열림 대리 — 전도도 · 확산 · Ea · 계면 저항이 아니다 · τ · E_xD 는 bvlain 내부 eV 척도 (장벽 아님) · 값은 이 파일에서만"}
    if not _b2_has_pm():
        res.update(blocking=["pymatgen"], **{"⛔_표_없음": "pymatgen 이 없다"})
        return res
    G = {}
    ct = Path(ov.get("card_path") or B3C_CARD).read_text(encoding="utf-8")
    card = json.loads(ct)
    seal, sprob = B.seal_check(seal_path, seal_sha, ledger_path=ov.get("ledger"), card_path=ov.get("card_path"))
    miss = b3c_card_check(ct)
    if seal is not None and (seal.get("tools_sha256") or {}).get("tools/cascade/analyze_cathode_reactivity.py#B3C") != b3c_section_sha():
        sprob.append("판독기 B3C 구역 sha256 ≠ 봉인 (판독 규칙이 봉인 뒤 바뀌었다 — 새 봉인 · 재개 조건 ③)")
    G["seal"] = {"ok": seal is not None and not sprob and not miss, "problems": sprob[:10], "card_missing": miss[:10]}
    D = _b3c_load(run_dir)
    # G0 — 실행 기록 (lock · bvlain 해시 · 러너 selftest · 러너 · 봉인 해시가 실행마다 같다)
    g0 = list(D["problems"])
    invs_all = (D.get("manifest") or {}).get("invocations") or []
    invs, archived, aprob = b3c_g0_invocations(invs_all, run_dir)
    g0 += aprob
    steps = [x.get("step") for x in invs]
    for need in ("classify", "refs", "products"):
        if need not in steps:
            g0.append(f"실행 기록에 {need} 단계가 없다")
    rsh = (seal or {}).get("tools_sha256", {}).get(B.SELF_REL)
    for x in invs:
        lk = x.get("lock") or {}
        if lk.get("freeze_sha256") != B.LOCK_SHA256 or not str(lk.get("python", "")).startswith("3.13."):
            g0.append(f"{x.get('step')}: lock (pip freeze · Python 3.13) 불일치")
        if (x.get("bvlain") or {}).get("why") is not None:
            g0.append(f"{x.get('step')}: bvlain 해시 불일치")
        if x.get("selftest_ok") is not True:
            g0.append(f"{x.get('step')}: 러너 selftest 기록이 통과가 아니다")
        if x.get("runner_sha256") != rsh or x.get("seal_sha256") != seal_sha:
            g0.append(f"{x.get('step')}: 러너 · 봉인 sha256 이 봉인 기록과 다르다")
    G["G0"] = {"ok": not g0, "problems": g0[:20], "n_invocations": len(invs), "n_archived_invocations": len(archived),
               "archived_attempts": sorted({str(x.get("name")) for x in invs_all if x.get("step") == "archive_attempt"})}
    # G1 — 묶음 2 마감 판독 재현 (묶음 1 재현 포함 = B1)
    if ov.get("skip_g1"):
        G["G1"] = {"ok": True, "why": "selftest 주입 (재현 생략)"}
        b2ro = json.loads(Path(ov["b2_readout_path"]).read_text(encoding="utf-8"))
    else:
        b2ro = json.loads(Path(ov.get("b2_readout_path") or B3C_B2_READOUT).read_text(encoding="utf-8"))
        rep = b2_readout(Path(ov.get("b2_raw") or B3C_B2_RAW), **(ov.get("b2_overrides") or {}))
        dif = _b2_diff(_b2_strip(b2ro), _b2_strip(json.loads(json.dumps(rep, ensure_ascii=False, default=str))))
        G["G1"] = {"ok": not rep.get("blocking") and not dif, "n_diff": len(dif), "diff": dif[:10], "blocking": rep.get("blocking")}
    res["gates"] = G
    if seal is None:
        res["blocking"] = ["seal"]
        res["⛔_표_없음"] = "봉인 기록을 못 읽는다 — 판독하지 않는다"
        return res
    # 기준 물질 — G6 · G3 (러너 판정을 같은 순수 함수로 다시 내서 τ 기록과 같아야 한다)
    tau = D.get("tau") or {}
    rows_ref = D.get("refs") or []
    g6r = []
    if not tau:
        g6r.append("tau_record.json 이 없다")
    else:
        if tau.get("seal_sha256") != seal_sha or tau.get("runner_sha256") != rsh:
            g6r.append("τ 기록의 봉인 · 러너 해시가 다르다")
        if tau.get("gate_pass_sha256") != (seal.get("gate_pass") or {}).get("sha256"):
            g6r.append("τ 기록의 문 통과 목록 해시가 봉인과 다르다 (개정 1 의 6)")
        if tau.get("refs_bvse_sha256") != (_b3c_sha(Path(run_dir) / B.FILES["refs"]) if (Path(run_dir) / B.FILES["refs"]).is_file() else None):
            g6r.append("τ 기록의 refs_bvse 해시가 지금 파일과 다르다")
        judge, _ = B.refs_judge(seal["refs"], rows_ref)
        if json.loads(json.dumps(judge)) != {k: tau.get(k) for k in ("g6", "g3", "ok_for_products")}:
            g6r.append("기준 물질 판정을 다시 내면 τ 기록과 다르다")
        g6r += [f"기준 물질 G6: {x}" for x in (tau.get("g6") or {}).get("problems") or []]
    G["G6_refs"] = {"ok": not g6r, "problems": g6r[:10], "cell_check_summary": (tau.get("g6") or {}).get("cell_check_summary") if tau else None}
    G["G3"] = {k: (tau.get("g3") or {}).get(k) for k in ("pass", "why", "max_F", "min_P", "gap")} if tau else {"pass": None}
    pre_block = [k for k in ("seal", "G0", "G1", "G6_refs") if not G[k]["ok"]]
    if pre_block:
        res["blocking"] = pre_block
        res["⛔_표_없음"] = f"막는 게이트 불통과 {pre_block} — 판독하지 않는다 (멈춘다 · 닫는 것이 아니다 · 카드 §9)"
        return res
    texts = b3c_texts(card)
    if not G["G3"].get("pass"):
        res["blocking"] = []
        res["closure"] = {"kind": "G3 불통과", "statement_5a": texts["allowed_5a"][2],
                          "why": G["G3"].get("why"), "rule": "기준 물질 · τ 규칙을 바꾸지 않는다 · §9 'G3 불통과' 로 닫는다"}
        res["texts"] = texts
        return res
    taus = {"tau": tau["g3"]["tau"], "tau_minus": tau["g3"]["tau_minus"], "tau_plus": tau["g3"]["tau_plus"]}
    # G2 — 산물 목록 · 류 · 구조 · 실행 (부분 판독 금지)
    g2 = []
    L = b2_load(Path(ov.get("b2_raw") or B3C_B2_RAW))
    gv = (L.get("gaps_vol") or {}).get("gaps") or {}
    prods, pprob = b3c_li_products(L, gv)
    g2 += pprob
    sp_ = seal.get("products") or {}
    if sorted(prods) != sorted(sp_) or any(prods[f]["pre_class"] != sp_[f]["pre_class"] for f in prods if f in sp_):
        g2.append("산물 종류 · 류 ①–④ 가 봉인과 다르다")
    cl = D.get("classes") or {}
    if not cl:
        g2.append("classes.json 이 없다")
    else:
        if cl.get("seal_sha256") != seal_sha or _b3c_sha(Path(run_dir) / B.FILES["classes"]) != tau.get("classes_sha256"):
            g2.append("classes.json 해시가 봉인 · τ 기록과 다르다 (류는 지도 전에 정해 해시)")
        if sorted(cl.get("products") or {}) != sorted(prods):
            g2.append("classes.json 의 산물 목록이 원자료와 다르다")
    fl = D.get("fetch") or {}
    if _b3c_sha(Path(run_dir) / B.FILES["fetch"]) != (seal.get("fetch_log") or {}).get("sha256") if (Path(run_dir) / B.FILES["fetch"]).is_file() else True:
        g2.append("fetch_log.json 해시가 봉인과 다르다")
    items = {it["key"]: it for it in fl.get("items") or []}
    for f, p in prods.items():
        c = (cl.get("products") or {}).get(f) or {}
        if p["pre_class"] == "needs_structure":
            it = items.get(c.get("item_key"))
            if not it or (it.get("request") or {}).get("material_id") != p["recorded"]["material_id"]:
                g2.append(f"산물 {f}: 받은 구조 항목이 묶음 2 기록 mp-id 와 다르다")
    pr_all = D.get("products") or []
    keep, drop = B.stale_product_rows(pr_all, _b3c_sha(Path(run_dir) / B.FILES["tau"]), tau.get("created_utc", ""), rsh, seal_sha)
    runs = {}
    for r in keep:
        if r["key"] in runs:
            g2.append(f"산물 실행 {r['key']} 행이 둘 이상")
        runs[r["key"]] = r
    need = sorted(k for k, c in (cl.get("items") or {}).items() if c["class"] == "MAP" and set(c["roles"]) & {"product", "halide_rocksalt"})
    miss_r = [k for k in need if k not in runs]
    if miss_r:
        g2.append(f"지도를 그릴 산물 실행이 없다 {miss_r[:5]} (부분 판독 금지)")
    G["G2"] = {"ok": not g2, "problems": g2[:20], "n_products": len(prods), "n_dropped_rows_before_tau": len(drop),
               "product_classes_pre_map": {k: sum(1 for c in (cl.get("products") or {}).values() if c["class"] == k)
                                           for k in sorted({c["class"] for c in (cl.get("products") or {}).values()})}}
    # G6 — 산물 실행 (실제 간격 · 초셀 덮음 · k 번째 이웃 · 초셀 배수) — 기록을 다시 본다 (status 만 믿지 않는다)
    g6 = []
    for k in need:
        r = runs.get(k)
        if r is None:
            continue
        if r["status"] not in ("ok", "U-run"):
            g6.append(f"{k}: {r['status']} — {r.get('why')}")
            continue
        if r["status"] == "ok":
            if not (r.get("coverage") or {}).get("ok") or any(s > B.SETTINGS["max_spacing_A"] for s in r.get("spacing_A") or [1e9]):
                g6.append(f"{k}: 덮음 · 실제 간격 기록이 G6 를 못 지난다")
            if r.get("scale_used") != (r.get("coverage") or {}).get("scale"):
                g6.append(f"{k}: bvlain 초셀 배수 ≠ 덮음 계산")
            km = B.e_in(r.get("kth_min_A"))
            if km is None or km < B.SETTINGS["kth_min_A"] or r.get("k") not in (B.SETTINGS["k"], B.SETTINGS["k_fallback"]):
                g6.append(f"{k}: k 번째 이웃 기록이 G6 를 못 지난다")
    G["G6"] = {"ok": not g6, "problems": g6[:20]}
    blk = [k for k in ("G2", "G6") if not G[k]["ok"]]
    if blk:
        res["blocking"] = blk
        res["⛔_표_없음"] = f"막는 게이트 불통과 {blk} — 판독하지 않는다 (멈춘다 · 카드 §9)"
        return res
    # ⑦ — τ · τ− · τ+ 마다 (판마다 값 · 모름 사유)
    rows_li, rprob = b3c_li_rows(L)
    anion_of = {}
    for k_, c in (cl.get("items") or {}).items():
        an = sorted(el for el, q in (c.get("oxidation_states") or {}).items() if q < 0)
        anion_of[k_] = "·".join(an) if an else None

    def mk_extra(tv):
        def ex(rf, poly):
            hal = seal.get("halide_rocksalt") or {}
            key = hal[rf]["key"] if (poly == "rs" and rf in hal) else cl["products"][rf].get("item_key")
            r = runs.get(key) or {}
            e3 = B.e_in((r.get("barriers") or {}).get("E_3D"))
            import decimal as _d
            bd = e3 is not None and math.isfinite(e3) and abs(_d.Decimal(repr(e3)) - _d.Decimal(tv)) <= _d.Decimal(str(B3C_BOUNDARY_EV))
            return {"boundary": bd, "anion_group": anion_of.get(key)}
        return ex
    per_tau = {}
    for tn, tv in taus.items():
        cls = b3c_classifier(cl, runs, seal, tv)
        host = b3c_row7(rows_li["HOST"], gv, cls, mk_extra(tv) if tn == "tau" else None)
        designs = {sp: b3c_row7(rows_li[sp], gv, cls, mk_extra(tv) if tn == "tau" else None) for sp in sorted(rows_li) if sp != "HOST"}
        d7 = {sp: {bk: (None if (d[bk]["value"] is None or host[bk]["value"] is None) else d[bk]["value"] - host[bk]["value"])
                   for bk in B3C_BRACKETS} for sp, d in designs.items()}
        per_tau[tn] = {"host": host, "designs": designs, "d7": d7}
    # G5 — 호스트 정의 · 장부 · Li2S ≡ 호스트 · 같은 조성
    P0 = per_tau["tau"]
    groups = {}
    for r in b2ro["rows"]:
        groups.setdefault(_b2_key(r["formula"]), []).append(r["species"])
    same = sorted(sorted(v) for v in groups.values() if len(v) > 1)
    g5 = b3c_g5(per_tau, same)
    G["G5"] = {"ok": not g5, "problems": g5[:20], "same_composition_groups": same}
    if not G["G5"]["ok"]:
        res["blocking"] = ["G5"]
        res["⛔_표_없음"] = "막는 게이트 불통과 ['G5'] — 판독하지 않는다 (멈춘다 · 카드 §9)"
        return res
    res["blocking"] = []
    # 줄 A · 문 · G4 · G7 · 1등
    rows_b2 = {r["species"]: r for r in b2ro["rows"]}
    gate = {sp: b3c_gate_eval(r.get("values")) for sp, r in rows_b2.items()}
    gp_now = b3c_gate_pass(b2ro)
    G["gate_pass_list"] = {"ok": gp_now["sha256"] == (seal.get("gate_pass") or {}).get("sha256"), "line_A_n_pass": gp_now["line_A"]["n_pass"],
                           "all_91_n_pass": gp_now["all_91"]["n_pass"]}
    if not G["gate_pass_list"]["ok"]:
        res["blocking"] = ["gate_pass_list"]
        res["⛔_표_없음"] = "문 통과 목록이 봉인 (개정 1 의 6) 과 다르다 — 판독하지 않는다"
        return res
    line = b3c_line_a(b2ro["rows"])
    U = {"·".join(sp): sp for _, sp in line}

    def uval(P, u):
        return {bk: P["d7"][U[u][0]][bk] for bk in B3C_BRACKETS}
    vals = {tn: {u: uval(P, u) for u in U} for tn, P in per_tau.items()}
    g4 = {bk: b3c_iqr_g4([vals["tau"][u][bk] for u in U]) for bk in B3C_BRACKETS}
    for bk in B3C_BRACKETS:
        v91 = [P0["d7"][s][bk] for s in P0["d7"] if P0["d7"][s][bk] is not None]
        g4[bk]["iqr_91_기록만"] = b2_iqr(v91)
        cnt = {}
        for x in v91:
            cnt[round(x, 6)] = cnt.get(round(x, 6), 0) + 1
        g4[bk]["distribution_91"] = [[x, c] for x, c in sorted(cnt.items())]
    g7 = {}
    for bk in B3C_BRACKETS:
        ra, na = b3c_rho([(vals["tau"][u][bk], rows_b2[U[u][0]]["values"].get("dphi_li")) for u in U])
        r9, n9 = b3c_rho([(P0["d7"][s][bk], rows_b2[s]["values"].get("dphi_li")) for s in P0["d7"]])
        others = {}
        for a in ("d_ncm", "d_li", "f_ins", "sv_ncm"):
            rr, nn = b3c_rho([(P0["d7"][s][bk], None if rows_b2[s]["values"].get(a) is None else b2_aligned(a, rows_b2[s]["values"][a]))
                              for s in P0["d7"]])
            others[a] = {"rho": rr, "n": nn}
        over = b3c_overlap(ra, r9)
        g7[bk] = {"rho_line_A": ra, "n_line_A": na, "rho_91": r9, "n_91": n9, "overlap": over, "others_기록만": others}
    G["G4"] = {"ok": all(v["pass"] for v in g4.values()), "per_bracket": g4}
    G["G7"] = {"ok": not any(v["overlap"] for v in g7.values()), "per_bracket": g7}
    gpass = {u: b3c_gates_all(gate[U[u][0]]) for u in U}
    win = {}
    for tn in taus:
        cands = [u for u in U if gpass[u] and all(vals[tn][u][bk] is not None for bk in B3C_BRACKETS)]
        per, fin = b3c_winners(cands, vals[tn])
        win[tn] = {"candidates": cands, "per_bracket": per, "final": fin}
    final = win["tau"]["final"] if (G["G4"]["ok"] and G["G7"]["ok"]) else []
    tau_label = b3c_tau_label(final, win["tau_minus"]["final"], win["tau_plus"]["final"])
    # 근접 탈락표 (진단 · 승자 아님)
    near = {"one_gate_failed": [], "gates_passed_but_below_w": [], "unknown_7": []}
    for u in U:
        ev = gate[U[u][0]]
        bad = [a for a, v in ev.items() if v["pass"] is not True]
        if len(bad) == 1:
            near["one_gate_failed"].append({"unit": U[u], "gate": B3C_GATES[bad[0]][1], "margin": ev[bad[0]]["margin"]})
        known = all(vals["tau"][u][bk] is not None for bk in B3C_BRACKETS)
        if not bad and known and any(vals["tau"][u][bk] < B3C_W for bk in B3C_BRACKETS):
            near["gates_passed_but_below_w"].append({"unit": U[u], "margin_vs_w": {bk: vals["tau"][u][bk] - B3C_W for bk in B3C_BRACKETS}})
        if not known:
            d = P0["designs"][U[u][0]]
            near["unknown_7"].append({"unit": U[u], "why": {bk: d[bk]["why"] for bk in B3C_BRACKETS if d[bk]["value"] is None},
                                      "phi_U_by_reason": {bk: (d[bk].get("frac") or {}).get("phi_U_by_reason") for bk in B3C_BRACKETS}})
    # 결론 (§5a 문장 원문 · 채울 칸만)
    if not G["G4"]["ok"]:
        concl = {"kind": "G4 — 1등 없음", "why": {bk: v["why"] for bk, v in g4.items() if not v["pass"]}, "statement_5a": texts["allowed_5a"][2]}
    elif not G["G7"]["ok"]:
        concl = {"kind": "G7 — 독립 C 승자 없음 (⑦ 순위는 기록만)", "statement_5a": texts["allowed_5a"][2]}
    elif final:
        concl = {"kind": "1등 (공동 포함)", "winners": [U[u] for u in final], "tau_label": {"·".join(U[u]): tau_label[u] for u in final},
                 "statement_5a": texts["allowed_5a"][0],
                 "fill": {"<설계>": [U[u] for u in final], "φ_X": {"·".join(U[u]): {bk: (P0["designs"][U[u][0]][bk]["frac"] or {}).get("phi_X") for bk in B3C_BRACKETS} for u in final},
                          "X_phases": {"·".join(U[u]): sorted({x for bk in B3C_BRACKETS for x in (P0["designs"][U[u][0]][bk]["frac"] or {}).get("X_phases", [])}) for u in final}}}
    else:
        split = {"X 두 판에 달렸다": bool(set(win["tau"]["per_bracket"]["lo_hull"]) ^ set(win["tau"]["per_bracket"]["hi_hull"])
                                         or set(win["tau"]["per_bracket"]["lo_rs"]) ^ set(win["tau"]["per_bracket"]["hi_rs"])),
                 "할라이드 두 판에 달렸다": bool(set(win["tau"]["per_bracket"]["lo_hull"]) ^ set(win["tau"]["per_bracket"]["lo_rs"])
                                            or set(win["tau"]["per_bracket"]["hi_hull"]) ^ set(win["tau"]["per_bracket"]["hi_rs"]))}
        any_b = any(win["tau"]["per_bracket"][bk] for bk in B3C_BRACKETS)
        concl = {"kind": "통과 0 건" if not any_b else "네 판 모두에서 버티는 1등이 없다", "split": split if any_b else None,
                 "statement_5a": texts["allowed_5a"][1], "near_miss": "근접 탈락표는 진단이다 (승자 · 후보 아님 · 문을 느슨하게 하지 않는다)"}
    ranks = {bk: b3c_rank(list(U), vals["tau"], bk) for bk in B3C_BRACKETS}
    # 할라이드 두 판 C/N 이 갈린 산물 (결과표 표시)
    cls0 = b3c_classifier(cl, runs, seal, taus["tau"])
    hsplit = [h for h in B3C_HALIDES if h in (cl.get("products") or {}) and cls0(h, "hull") != cls0(h, "rs")]
    # 묶음 2 나란히 (§5_나란히_묶음_2 · 마감 그대로)
    side = seal.get("bundle2_side_by_side") or {}
    top = side.get("leximin_top10") or []
    sp2u = {s: u for u in U for s in U[u]}
    top_pass = [{"species": s, "passes_C_gates": bool(s in sp2u and gpass[sp2u[s]]), "rank_7_lo_hull": ranks["lo_hull"].get(sp2u.get(s))}
                for s in top]
    res["bundle2_side_by_side"] = {"pareto_layer1": side.get("pareto_layer1"), "leximin_top10": top, "top10_C": top_pass,
                                   "C_winner_in_top10": sorted(s for u in final for s in U[u] if s in top),
                                   "C_winner_in_layer1": sorted(s for u in final for s in U[u] if s in (side.get("pareto_layer1") or []))}
    res["tau"] = {"tau_record_sha256": _b3c_sha(Path(run_dir) / B.FILES["tau"]), **{k: taus[k] for k in taus},
                  "⛔": "bvlain 0.25.1 내부 eV 척도의 분류 문턱 — 장벽 · Ea 아님 (홉 수 줄 없음)"}
    res["conclusion"] = concl
    res["winners"] = {tn: w for tn, w in win.items()}
    res["near_miss"] = near
    res["halide_split_products"] = hsplit
    res["line_A"] = [{"unit": U[u], "gates": {B3C_GATES[a][1]: gate[U[u][0]][a] for a in B3C_GATES}, "gates_pass": gpass[u],
                      "d7": vals["tau"][u], "d7_tau_minus": vals["tau_minus"][u], "d7_tau_plus": vals["tau_plus"][u],
                      "rank_7": {bk: ranks[bk].get(u) for bk in B3C_BRACKETS},
                      "fractions": {bk: {k: (P0["designs"][U[u][0]][bk]["frac"] or {}).get(k)
                                         for k in ("phi_met", "phi_X", "phi_B0", "phi_U", "phi_U_by_reason", "phi_V", "phi_N", "X_phases")}
                                    for bk in B3C_BRACKETS},
                      "tau_pm_winner": {"tau_minus": u in win["tau_minus"]["final"], "tau_plus": u in win["tau_plus"]["final"]}} for u in U]
    res["rows"] = [{"species": sp, "group": rows_b2[sp]["group"], "in_line": rows_b2[sp].get("in_line"), "d7": P0["d7"][sp],
                    "f": {bk: P0["designs"][sp][bk]["value"] for bk in B3C_BRACKETS}, "why": {bk: P0["designs"][sp][bk]["why"] for bk in B3C_BRACKETS},
                    "frac": {bk: P0["designs"][sp][bk].get("frac") for bk in B3C_BRACKETS}, "gates": gate[sp]} for sp in sorted(P0["d7"])]
    res["host"] = {bk: {"f": P0["host"][bk]["value"], "frac": P0["host"][bk].get("frac")} for bk in B3C_BRACKETS}
    res["products_table"] = {k: {"formula": runs[k]["formula"], "roles": runs[k]["roles"], "status": runs[k]["status"],
                                 "barriers": runs[k].get("barriers"), "cell": runs[k].get("cell"), "k": runs[k].get("k"),
                                 "class_at_tau": (B.classify_cn(runs[k]["barriers"]["E_3D"], taus["tau"]) if runs[k]["status"] == "ok" else "U-run")}
                             for k in need}
    res["texts"] = texts
    res["limits"] = [x for x in [((tau.get("g6") or {}).get("cell_check_summary") or {}).get("limit")] if x]
    res["conclusion"]["limits"] = res["limits"]
    return res


def b3c_write_csv(res, path):
    """Origin 용 CSV (설계마다 한 줄 · 열 이름 명시) — ⑦ 네 판 · 몫 · 문 · 순위."""
    BK = list(B3C_BRACKETS)
    cols = ["species", "group", "in_line"] + [f"d7_{b}" for b in BK] + [f"f_{b}" for b in BK] + \
           [f"phi_{k}_{b}" for k in ("met", "X", "B0", "U", "V", "N") for b in BK] + [f"gate_{a}_margin" for a in B3C_GATES]
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write("# cascade 묶음 3C (카드 " + res["card"] + ") — d7 = f_cond,3D(τ) 설계 − 호스트 (lo · hi × hull · rs) · 빈 격자 정적 대리 · "
                 "bvlain 0.25.1 내부 eV 척도 · 전도도 · Ea 아님 · 값은 이 파일 · 판독 JSON 에서만\n")
        w = csv.writer(fh)
        w.writerow(cols)
        for r in res.get("rows") or []:
            line = [r["species"], r["group"], r["in_line"]] + [r["d7"][b] for b in BK] + [r["f"][b] for b in BK]
            for k in ("met", "X", "B0", "U", "V", "N"):
                line += [(r["frac"][b] or {}).get(f"phi_{k}") for b in BK]
            line += [r["gates"][a]["margin"] for a in B3C_GATES]
            w.writerow(["" if x is None else x for x in line])


def _b3c_out_refused(out):
    o = Path(out)
    return "bundle3c" not in o.name or o.resolve() in {p.resolve() for p in (B3C_B2_READOUT, B3C_B2_CLOSED, B3C_CARD)}


# ▲▲▲ B3C 구역 끝 ▲▲▲


def b3c_main(argv):
    """--bundle3c_seal · --bundle3c_seal_finalize · --bundle3c 실행 입구."""
    B = _b3c_runner()

    def arg(n):
        if n in argv and argv.index(n) + 1 < len(argv):
            return argv[argv.index(n) + 1]
        return None
    try:
        if "--bundle3c_seal" in argv:
            out = Path(arg("--out") or (B3C_SEAL_DIR / "prereg_seal_stage1_2026_12_01.json"))
            if out.exists():
                print(f"⛔ {out} 이 이미 있다 — 봉인은 덮어쓰지 않는다")
                return 2
            seal = b3c_seal_stage1()
            B.write_json(out, seal)
            print(f"봉인 1 단계 → {out}\n  sha256 {B.sha256_file(out)}\n  산물 {len(seal['products'])} 종 · 류 ①–④ {seal['product_counts_pre']} · "
                  f"받기 {len(seal['fetch_plan'])} 항목 · 문 통과 줄 A {seal['gate_pass']['line_A']['n_pass']} / {seal['gate_pass']['line_A']['n_units']} · "
                  f"91 {seal['gate_pass']['all_91']['n_pass']} / {seal['gate_pass']['all_91']['n']} (값 · ⑦ 없음)")
            return 0
        if "--bundle3c_seal_finalize" in argv:
            out = Path(arg("--out") or (B3C_SEAL_DIR / "prereg_seal_final_2026_12_01.json"))
            if out.exists():
                print(f"⛔ {out} 이 이미 있다 — 봉인은 덮어쓰지 않는다")
                return 2
            ad = arg("--addenda")
            fin = b3c_seal_finalize(arg("--seal"), arg("--seal_sha256"), arg("--fetch_log"),
                                    addenda=[x for x in ad.split(",") if x] if ad else None, supersedes=arg("--supersedes"))
            B.write_json(out, fin)
            print(f"봉인 최종 → {out}\n  sha256 {B.sha256_file(out)}  ← 이 값을 결정 원장 ratification.{B.LEDGER_SEAL_FIELD} 에 적는다 (사용자) — 그 전에는 러너가 거부한다\n"
                  f"  할라이드 암염 판 {[(h, v['material_id']) for h, v in fin['halide_rocksalt'].items()]} · 덧붙임 {[(Path(a['path']).name, a['sha256'][:16]) for a in fin['addenda']]}"
                  + (f" · 대체 {fin['supersedes_final']['sha256'][:16]}" if fin.get("supersedes_final") else ""))
            return 0
        if "--bundle3c" in argv:
            run_dir = arg("--bundle3c")
            out = Path(arg("--out") or (PROP / f"cascade_axes_bundle3c_readout_{datetime.date.today().strftime('%Y_%m_%d')}.json"))
            if _b3c_out_refused(out):
                print(f"⛔ --out {out} — 'bundle3c' 가 없는 이름 · 봉인 파일에는 쓰지 않는다")
                return 2
            res = b3c_readout(run_dir, arg("--seal"), arg("--seal_sha256"))
            out.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
            for k, g in (res.get("gates") or {}).items():
                if isinstance(g, dict):
                    print(f"  {k:15s} {'⭕' if g.get('ok', g.get('pass')) else '⛔'}  " +
                          json.dumps({x: y for x, y in g.items() if x in ("problems", "why", "n_diff", "n_pass", "line_A_n_pass")}, ensure_ascii=False, default=str)[:150])
            if res.get("blocking"):
                print(f"⛔ 막는 게이트 {res['blocking']} — 표 없음 → {out}")
                return 2
            if res.get("rows"):
                b3c_write_csv(res, out.with_name(out.stem + "_designs.csv"))
            c = res.get("conclusion") or res.get("closure") or {}
            print(f"결론: {c.get('kind')} → {out}")
            return 0
    except (ValueError, KeyError, OSError) as ex:
        print(f"⛔ {type(ex).__name__}: {ex}")
        return 2
    return 2



def _b3c_world(td, E3=None, b2_mut=None, cls_mut=None, prod_mut=None, tau_mut=None, man_mut=None, final_mut=None, ledger_hash=True,
               na_refs=(), archive=None):
    """selftest — 가상 묶음 2 (_b2_synth · 지어낸 수) + 가상 3C 실행 폴더 (토이 값 · bvlain 없음). (run_dir, seal_path, seal_sha, ov)."""
    B = _b3c_runner()
    td = Path(td)
    (td / "b2").mkdir()
    d, sealed, ref, exp = _b2_synth(td / "b2", b2_mut)
    card2 = B2_CARD.read_text(encoding="utf-8")
    b2o = {"expected": exp, "card_text": card2, "decision": ("active", "db/properties/" + B2_CARD.name), "sealed": sealed, "b1_ref": ref,
           "b1_repro": {"problems": []}, "plus_u_b1": (sealed["ncm"], sealed["li"])}
    r0 = b2_readout(d, **b2o)
    rop = td / "b2_readout.json"
    rop.write_text(json.dumps(r0, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    clo = td / "closed.json"
    clo.write_text(json.dumps({"1_확정": {"R13_선택 (무리 A 줄의 Pareto 층 1 · DFT 확인 후보 · 결론 아님)": r0["ranking"]["selection"],
                                         "R10_약점_순위_상위_10 (leximin 순)": r0["ranking"]["top"]}}, ensure_ascii=False), encoding="utf-8")
    refs = [{"name": n, "group": g, "mp_id": f"syn-{n}", "spacegroup": None, "nsites_card": None}
            for n, g in (("Li2O", "F"), ("LiF", "F"), ("Li2S", "P"), ("LiCl", "P"))]
    s1 = b3c_seal_stage1(readout_path=rop, raw_dir=d, closed_path=clo, card_refs=refs, check_sha16=False)
    s1p = td / "seal1.json"
    B.write_json(s1p, s1)
    s1s = B.sha256_file(s1p)
    run = td / "run"
    run.mkdir()
    E3 = E3 or {}
    items = []
    for p in s1["fetch_plan"]:
        key = p["key"] or f"{p['formula']}_syn-rs-{p['formula']}_rocksalt"
        mid = (p.get("request") or {}).get("material_id") or f"syn-rs-{p['formula']}"
        items.append({"key": key, "formula": p["formula"], "roles": p["roles"], "request": p.get("request"), "verdict": "ok",
                      "returned": {"material_id": mid, "entry_id": f"{mid}-GGA"}, "structure_sha256": "s" * 64,
                      "fetched": {"spacegroup": "Fm-3m" if "halide_rocksalt" in p["roles"] else None,
                                  "spacegroup_number": 225 if "halide_rocksalt" in p["roles"] else None},
                      **({"rocksalt_candidates": [{"entry_id": f"{mid}-GGA"}]} if "halide_rocksalt" in p["roles"] else {})})
    fl = {"schema": "cascade_bundle3c_fetch/v1", "seal": {"sha256": s1s}, "ok": True, "same_mp_version": True, "items": items,
          "mp_db_version_before": "2026.09.28", "mp_version_equals_bundle2": True}
    B.write_json(run / B.FILES["fetch"], fl)
    fin = b3c_seal_finalize(s1p, s1s, run / B.FILES["fetch"])
    if final_mut:
        final_mut(fin)
    fp = td / "seal_final.json"
    B.write_json(fp, fin)
    fs = B.sha256_file(fp)
    lp = td / "dec.json"
    B.write_json(lp, {"decisions": [{"id": B3C_DECISION, "decision_state": "active", "card": "db/properties/" + B3C_CARD.name,
                                     "ratification": {B.LEDGER_SEAL_FIELD: fs if ledger_hash else "0" * 64}}]})
    oxi = {"Li2O": {"Li": 1, "O": -2}, "LiF": {"Li": 1, "F": -1}, "Li2S": {"Li": 1, "S": -2}, "LiCl": {"Li": 1, "Cl": -1},
           "LiBr": {"Li": 1, "Br": -1}, "LiI": {"Li": 1, "I": -1}, "Li3P": {"Li": 1, "P": -3}}
    cit = {}
    for it in items:
        c = "X" if it["formula"] == "Li3P" else "MAP"
        cit[it["key"]] = {"formula": it["formula"], "roles": it["roles"], "class": c, "oxidation_states": oxi.get(it["formula"])}
    cprod = {}
    for f, p in fin["products"].items():
        cprod[f] = ({"class": cit[p["item_key"]]["class"], "item_key": p["item_key"]} if p["pre_class"] == "needs_structure"
                    else {"class": p["pre_class"], "item_key": None})
    cl = {"schema": "cascade_bundle3c_classes/v1", "seal_sha256": fs, "fetch_log_sha256": B.sha256_file(run / B.FILES["fetch"]),
          "items": cit, "products": cprod}
    if cls_mut:
        cls_mut(cl)
    B.write_json(run / B.FILES["classes"], cl)
    rsha = fin["tools_sha256"][B.SELF_REL]
    E = {"Li2O": 0.30, "LiF": 0.40, "Li2S": 0.62, "LiCl": 0.75, **E3}
    base = {"status": "ok", "coverage": {"ok": True, "scale": [3, 3, 3]}, "scale_used": [3, 3, 3], "spacing_A": [0.09] * 3,
            "kth_min_A": "inf", "k": 100, "map_sha256": "m"}
    t0 = "2026-12-02T00:00:00.000000Z"
    rr = []
    for i, r in enumerate(fin["refs"]):
        na = r["name"] in na_refs
        for purpose in ("niggli", "conventional") + (("determinism",) if i == 0 else ()):
            row = {"kind": "ref", "ref": r["name"], "group": r["group"], "key": r["key"], "purpose": purpose,
                   "rule_cell": "conventional" if na else "niggli", **base, "cell": "niggli" if purpose != "conventional" else "conventional",
                   "barriers": {"E_1D": E[r["name"]], "E_2D": E[r["name"]], "E_3D": E[r["name"]]}, "started_utc": t0}
            if na and purpose == "niggli":
                row.update(status="G6-coverage", coverage={"ok": False, "scale": [3, 3, 3], "coverage_A": [9.4] * 3}, barriers=None,
                           why="초셀 덮음 [9.4, 9.4, 9.4] < r_cut (niggli)")
            rr.append(row)
    (run / B.FILES["refs"]).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rr), encoding="utf-8")
    judge, _ = B.refs_judge(fin["refs"], rr)
    tau = {"schema": "cascade_bundle3c_tau/v1", "created_utc": "2026-12-02T01:00:00.000000Z", "seal_sha256": fs,
           "classes_sha256": B.sha256_file(run / B.FILES["classes"]), "refs_bvse_sha256": B.sha256_file(run / B.FILES["refs"]),
           "gate_pass_sha256": fin["gate_pass"]["sha256"], "runner_sha256": rsha, **judge}
    if tau_mut:
        tau_mut(tau)
    B.write_json(run / B.FILES["tau"], tau)
    ts = B.sha256_file(run / B.FILES["tau"])
    Ep = {"Li2O": (0.30, 0.30, 0.30), "LiF": (0.40, 0.40, 0.40), "Li2S": (0.62, 0.62, 0.62), "LiCl": (0.75, 0.75, 0.75),
          "LiCl_rs": (0.45, 0.45, 0.45), "LiBr_rs": (0.5, 0.5, 0.5), "LiI_rs": (0.5, 0.5, 0.5)}
    prow = []
    for k, c in cit.items():
        if c["class"] != "MAP" or not set(c["roles"]) & {"product", "halide_rocksalt"}:
            continue
        nm = c["formula"] + ("_rs" if "halide_rocksalt" in c["roles"] else "")
        e1, e2, e3 = Ep.get(nm, (0.9, 0.9, 0.9))
        prow.append({"kind": "product", "key": k, "formula": c["formula"], "roles": c["roles"], **base,
                     "barriers": {"E_1D": e1, "E_2D": e2, "E_3D": e3}, "tau_record_sha256": ts, "seal_sha256": fs, "runner_sha256": rsha,
                     "started_utc": "2026-12-02T02:00:00.000000Z", "source": "run"})
    if prod_mut:
        prod_mut(prow)
    (run / B.FILES["products"]).write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in prow), encoding="utf-8")
    inv = lambda st: {"step": st, "lock": {"freeze_sha256": B.LOCK_SHA256, "python": B.PYTHON_LOCK}, "bvlain": {"why": None},
                      "selftest_ok": True, "runner_sha256": rsha, "seal_sha256": fs}
    man = {"invocations": [inv("classify"), inv("refs"), inv("products")]}
    if archive:
        ad = run / "attempt1_g6_stop_test"
        ad.mkdir()
        (ad / "classes.json").write_text(json.dumps(cl, ensure_ascii=False), encoding="utf-8")
        (ad / "refs_bvse.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rr), encoding="utf-8")
        old_tau = {"g6": {"ok": archive == "g6ok", "problems": ["x"]}, "g3": {"pass": False}, "ok_for_products": False}
        B.write_json(ad / "tau_record.json", old_tau)
        files = {f: B.sha256_file(ad / f) for f in ("classes.json", "refs_bvse.jsonl", "tau_record.json")}
        rec = {"name": ad.name, "files_sha256": files, "tau_gate": {"g6_ok": archive == "g6ok_rec", "ok_for_products": False}}
        B.write_json(ad / "archive_record.json", rec)
        old = lambda st: {**inv(st), "runner_sha256": "OLD-RUNNER", "seal_sha256": "OLD-SEAL"}
        arc = {"step": "archive_attempt", "name": ad.name, "archived_invocations": [0, 1], "files_sha256": files,
               "archive_record_sha256": B.sha256_file(ad / "archive_record.json")}
        if archive == "badidx":
            arc["archived_invocations"] = [0, 1, 6]
        if archive == "empty_tampered":
            man["invocations"] = [{**arc, "archived_invocations": []}] + man["invocations"]
            B.write_json(ad / "archive_record.json", {**rec, "note": "고침"})
        else:
            man["invocations"] = [old("classify"), old("refs")] + ([] if archive == "unarchived" else [arc]) + man["invocations"]
        if archive == "tampered":
            (ad / "refs_bvse.jsonl").write_text("tampered\n", encoding="utf-8")
        if archive == "rec_tampered":
            B.write_json(ad / "archive_record.json", {**rec, "note": "고침"})
    if man_mut:
        man_mut(man)
    B.write_json(run / B.FILES["manifest"], man)
    ov = {"ledger": lp, "b2_raw": d, "b2_readout_path": rop, "b2_overrides": b2o}
    return run, fp, fs, ov


def b3c_selftest():
    """묶음 3C 판독기 — 류 ①–④ · 문 · 1등 규칙 · G4 · G7 단위 시험 + 가상 원자료 끝까지 (양성 · 막는 게이트마다 음성 · G3 닫힘 · 판마다 손 계산).
    ⛔ pymatgen 이 없으면 안 돈 것 — 통과로 세지 않는다. 실제 MP 구조 · bvlain 은 쓰지 않는다 (가상 값)."""
    import tempfile
    n, ok_all = [0, 0], [True]

    def chk(c, msg):
        n[0 if c else 1] += 1
        ok_all[0] &= bool(c)
        print(("  ⭕ " if c else "  ⛔ ") + msg)
    if not _b2_has_pm():
        chk(False, "[전제] 묶음 3C 판독기 시험은 pymatgen 이 있어야 돈다")
        print(f"bundle3c selftest: ⭕ {n[0]} · ⛔ {n[1]}")
        return 1
    B = _b3c_runner()
    ct = B3C_CARD.read_text(encoding="utf-8")
    chk(not b3c_card_check(ct), "[양성] 카드 본문에 판독기 · 러너 조각이 다 있다 (상수 = 카드)")
    chk(b3c_card_check(ct.replace("f_ins ≥ 7/8", "f_ins ≥ 6/8")) == ["f_ins ≥ 7/8"], "[음성] 카드의 ④ 문 문턱을 바꾸면 잡는다")
    # ── 류 ①–④ (묶음 2 등급) ──
    gp = {"Li2S": {"band_gap_MP_eV": 3.4}, "LiGdO2": {"band_gap_MP_eV": 0.5}, "GdP": {"band_gap_MP_eV": 0.0}, "NdP": {"band_gap_MP_eV": 0.3},
          "LiZnP": {"band_gap_MP_eV": 0.0}, "Li3P": {"band_gap_MP_eV": 0.7}, "CaS": {"band_gap_MP_eV": 3.5}, "LiFeP": {"band_gap_MP_eV": 1.0},
          "LiGdFeO3": {"band_gap_MP_eV": 1.0}}
    pc = {f: b3c_pre_class(f, gp)[0] for f in ("Li2S", "LiGdO2", "GdP", "NdP", "LiZnP", "Li3P", "CaS", "LiFeP", "LiAl", "SiCl4", "LiGdFeO3", "LiNdS2")}
    chk(pc == {"Li2S": "needs_structure", "LiGdO2": "needs_structure", "GdP": "U-gap", "NdP": "B0", "LiZnP": "M", "Li3P": "needs_structure",
               "CaS": "B0", "LiFeP": "U-gap", "LiAl": "M", "SiCl4": "V", "LiGdFeO3": "U-gap", "LiNdS2": "U-gap"},
        f"[양성 · 음성] 류 ①–④: 금속 (LiZnP 갭 0 — P 가 있어도 M · X 보다 앞) · +U (LiFeP) · 4f 하한 < 0.1 (GdP) · 4f 갭 없음 (LiNdS2) → U-gap · "
        f"4f 하한 ≥ 0.1 은 비금속 (LiGdO2 지도 · NdP 는 Li 없어 B0) · +U 가 같이 있으면 4f 예외 없음 · 휘발 SiCl4 = V · Li 없는 비금속 = B0 ({pc})")
    # ── 문 다섯 (봉인 폭 · ④ 호스트 = 1) ──
    ev = b3c_gate_eval({"d_ncm": -10.0, "d_li": -10.0, "f_ins": 0.875, "sv_ncm": 1.0, "dphi_li": -0.01})
    ev2 = b3c_gate_eval({"d_ncm": -10.01, "d_li": 5.0, "f_ins": 0.75, "sv_ncm": 1.001, "dphi_li": -0.0101})
    ev3 = b3c_gate_eval({"d_ncm": 1.0, "d_li": 1.0, "f_ins": None, "sv_ncm": 0.0, "dphi_li": 0.0})
    chk(b3c_gates_all(ev) and abs(ev["f_ins"]["margin"]) < 1e-12 and [ev2[a]["pass"] for a in B3C_GATES] == [False, True, False, False, False]
        and not b3c_gates_all(ev3) and ev3["f_ins"]["pass"] is None,
        "[양성 · 음성] 문: ① ③ ≥ −10 · ④ f_ins ≥ 7/8 (호스트 = 1 − 1/8) · ⑤NCM ≤ +1 · ⑥ ≥ −0.01 — 경계는 지난다 · 넘으면 탈락 · 모름 = 탈락")
    # ── 1등 규칙 (판마다 최대와 w 안 · ⑦ ≥ +w · 네 판 교집합) ──
    V = {"a": {"lo_hull": 0.050, "hi_hull": 0.050, "lo_rs": 0.050, "hi_rs": 0.050},
         "b": {"lo_hull": 0.041, "hi_hull": 0.041, "lo_rs": 0.041, "hi_rs": 0.041},
         "c": {"lo_hull": 0.039, "hi_hull": 0.060, "lo_rs": 0.039, "hi_rs": 0.060},
         "d": {"lo_hull": 0.012, "hi_hull": 0.012, "lo_rs": 0.012, "hi_rs": 0.012}}
    per, fin = b3c_winners(["a", "b", "c", "d"], V)
    chk(per["lo_hull"] == ["a", "b"] and per["hi_hull"] == ["a", "c"] and fin == ["a"],
        "[양성] 1등 (공동): 판 최대와 w 안 (a 0.050 · b 0.041 · c 는 lo 0.039 로 w 밖) · 판마다 달라도 네 판 교집합만 (a)")
    per2, fin2 = b3c_winners(["d", "e"], {"d": {k: 0.012 for k in B3C_BRACKETS}, "e": {k: 0.005 for k in B3C_BRACKETS}})
    per3, fin3 = b3c_winners(["e"], {"e": {k: 0.009 for k in B3C_BRACKETS}})
    chk(fin2 == ["d"] and per2["lo_hull"] == ["d"] and fin3 == [] and b3c_winners([], {})[1] == [],
        "[음성] +w: 최대 (0.012) 와 w 안이어도 ⑦ < +w (0.005) 인 설계는 1등이 아니다 · 최대가 0.009 < w 면 1등 없음 · 후보 0 → 없음")
    # ── G4 · G7 ──
    g_few = b3c_iqr_g4([0.02, 0.03, None] + [0.0] * 5)
    g_flat = b3c_iqr_g4([0.010, 0.012, 0.011, 0.013, 0.012, 0.011, 0.010, 0.014, 0.012])
    g_ok = b3c_iqr_g4([0.0, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, None])
    chk(not g_few["pass"] and "모름이 많다" in g_few["why"] and not g_flat["pass"] and "갈리지 않는다" in g_flat["why"] and g_ok["pass"] and g_ok["n"] == 9,
        "[양성 · 음성] G4: 아는 조성 9 개 미만 → 'C 판정 못 함' · IQR < w → '갈리지 않는다 · 1등 없음' · 9 개 · IQR ≥ w → 통과")
    up = [(i * 0.01, i * 0.001) for i in range(10)]
    dn = [(i * 0.01, -i * 0.001) for i in range(10)]
    mix = [(i * 0.01, ((i * 7) % 10) * 0.001) for i in range(10)]
    chk(abs(b3c_rho(up)[0] - 1.0) < 1e-12 and abs(b3c_rho(dn)[0] + 1.0) < 1e-12 and abs(b3c_rho(mix)[0]) < 0.8 and b3c_rho([(None, 1.0)] * 5)[0] is None,
        "[양성 · 음성] G7 ρ: 같은 순서 +1 · 반대 −1 · 섞이면 |ρ| < 0.8 · 둘 다 아는 것만")
    chk(b3c_overlap(-0.85, 0.1) and b3c_overlap(0.2, 0.8) and b3c_overlap(None, 0.1) and not b3c_overlap(0.79, -0.79),
        "[양성 · 음성] G7 겹침: 줄 A 든 91 이든 |ρ| ≥ 0.8 (ρ ≤ −0.8 도 · 사용자 12-01) · ρ 를 못 내면 겹침 쪽 · 둘 다 < 0.8 이면 독립")
    chk(b3c_tau_label(["a", "b"], ["a", "b"], ["a"]) == {"a": "τ 강건", "b": "τ 민감"} and b3c_tau_label([], ["a"], ["a"]) == {},
        "[양성 · 음성] τ± 표지: τ− · τ+ 둘 다에서 1등이면 'τ 강건' · 하나라도 빠지면 'τ 민감' (거부권 아님)")
    BK4 = list(B3C_BRACKETS)
    ok_o = {bk: {"value": 0.1, "frac": {"ledger_sum": 1.0}} for bk in BK4}
    def P5(host=None, li2s=0.0, ca=(0.02, 0.02), led=1.0):
        h = host or ok_o
        des = {"Li2S": {bk: {"value": 0.1, "frac": {"ledger_sum": led}} for bk in BK4}, "CaCl2": ok_o, "CaS": ok_o}
        d7 = {"Li2S": {bk: li2s for bk in BK4}, "CaCl2": {bk: ca[0] for bk in BK4}, "CaS": {bk: ca[1] for bk in BK4}}
        return {"tau": {"host": h, "designs": des, "d7": d7}}
    grp = [["CaCl2", "CaS"]]
    chk(b3c_g5(P5(), grp) == [] and any("호스트" in x for x in b3c_g5(P5(host={**ok_o, "lo_rs": {"value": None, "why": "x"}}), grp))
        and any("장부" in x for x in b3c_g5(P5(led=0.999), grp)) and any("Li2S" in x for x in b3c_g5(P5(li2s=1e-6), grp))
        and any("≢" in x for x in b3c_g5(P5(ca=(0.02, 0.021)), grp)) and any("Li2S" in x for x in b3c_g5(P5(li2s=None), grp)),
        "[양성 · 음성] G5: 호스트 ⑦ 판 하나라도 모름 · 장부 합 ≠ 1 · Li2S ⑦ ≠ 0 (1e-6 · 모름) · 같은 조성 ⑦ 다름 → 멈춤")
    # ── 가상 원자료 끝까지 ──
    with tempfile.TemporaryDirectory() as td:
        run, sp, ss, ov = _b3c_world(td)
        r = b3c_readout(run, sp, ss, ov)
        h = r.get("host") or {}
        want = {"lo_hull": 0.0, "hi_hull": 60.0 / 331.0, "lo_rs": 34.0 / 331.0, "hi_rs": 94.0 / 331.0}
        got = {bk: (h.get(bk) or {}).get("f") for bk in B3C_BRACKETS}
        chk(not r.get("blocking") and all(got[bk] is not None and abs(got[bk] - want[bk]) < 1e-12 for bk in B3C_BRACKETS),
            f"[양성] 호스트 (Li6PS5Cl + 8 Li → Li3P + 5 Li2S + LiCl · 부피 60 · 237 · 34): f lo·hull 0 (Li2S · LiCl 닫힘 · Li3P = X 닫힘) · "
            f"hi·hull 60/331 (X 열림) · lo·rs 34/331 (암염 LiCl 열림) · hi·rs 94/331 ({r.get('blocking')} · {got})")
        rows = {x["species"]: x for x in r.get("rows") or []}
        mg = rows.get("MgO", {}).get("frac", {}).get("lo_hull") or {}
        chk(rows and abs(rows["MgO"]["d7"]["lo_hull"] - 37.2 / 1298.4) < 1e-9 and abs(rows["Li2S"]["d7"]["hi_rs"]) < 1e-12
            and abs(mg.get("ledger_sum", 0) - 1.0) < 1e-12 and abs(mg.get("phi_B0", 0) - 32.0 / 1298.4) < 1e-9 and mg.get("X_phases") == ["Li3P"],
            "[양성] MgO: ⑦ lo·hull = Li2O 몫 37.2/1298.4 (MgS = B0 · 분자 0) · 장부 합 1 · X 상 이름 (Li3P) · Li2S 설계 ⑦ = 0")
        chk(r.get("halide_split_products") == ["LiCl"] and r["gates"]["G4"]["ok"] is False
            and "모름이 많다" in r["gates"]["G4"]["per_bracket"]["lo_hull"]["why"] and r["conclusion"]["kind"].startswith("G4"),
            "[양성] 할라이드 두 판 C/N 이 갈린 산물 (LiCl) 표시 · 가상 줄 A 8 조성 < 9 → G4 'C 판정 못 함' → 1등 없음")
        al = [x for x in r.get("line_A") or [] if x["unit"] == ["MgO"]]
        chk(al and al[0]["gates_pass"] and r["gates"]["gate_pass_list"]["ok"] and r["gates"]["G1"]["ok"] and r["gates"]["G1"]["n_diff"] == 0,
            "[양성] G1: 가상 묶음 2 판독을 같은 원자료에서 다시 내면 다른 곳 0 · 문 통과 목록 = 봉인 (개정 1 의 6)")
        real_min = globals()["B3C_G4_MIN_N"]
        try:
            globals()["B3C_G4_MIN_N"] = 3
            r3 = b3c_readout(run, sp, ss, ov)
        finally:
            globals()["B3C_G4_MIN_N"] = real_min
        c3 = r3.get("conclusion") or {}
        chk(c3.get("kind") == "1등 (공동 포함)" and c3.get("winners") == [["MgO"]] and r3["winners"]["tau"]["candidates"] == ["CaCl2·CaS", "MgO", "NaCl"]
            and c3["fill"]["X_phases"]["MgO"] == ["Li3P"] and c3["tau_label"]["MgO"] == "τ 강건"
            and r3["bundle2_side_by_side"]["leximin_top10"]
            and sorted("·".join(x["unit"]) for x in r3["near_miss"]["gates_passed_but_below_w"]) == ["CaCl2·CaS", "NaCl"],
            f"[양성] (G4 하한만 3 으로 바꾼 길 · 1등 길 시험) 문 지난 후보 CaCl2·CaS · MgO · NaCl 중 네 판 모두 1등 = MgO (CaCl2 0.0004 · NaCl < 0 은 +w 못 넘음) · "
            f"X 상 이름 · τ± 표지 · 묶음 2 나란히 ({c3.get('kind')} · {c3.get('winners')})")
    # ── 음성 (막는 게이트마다) ──
    def run_with(**kw):
        with tempfile.TemporaryDirectory() as td:
            run, sp, ss, ov = _b3c_world(td, **{k: v for k, v in kw.items() if k != "post"})
            if kw.get("post"):
                kw["post"](run, ov)
            return b3c_readout(run, sp, ss, ov)
    rL = run_with(ledger_hash=False)
    chk(rL.get("blocking") == ["seal"] and "rows" not in rL, "[음성] 원장 비준 칸에 최종 봉인 해시가 없으면 판독하지 않는다")
    rR = run_with(final_mut=lambda s: s["tools_sha256"].update({"tools/cascade/analyze_cathode_reactivity.py#B3C": "0" * 64}))
    chk(rR.get("blocking") == ["seal"] and any("B3C 구역" in x for x in rR["gates"]["seal"]["problems"]),
        "[음성] 판독기 B3C 구역이 봉인 뒤 바뀌면 (봉인의 구역 해시 ≠ 지금) 판독하지 않는다")

    def tamper_b2(run, ov):
        j = json.loads(Path(ov["b2_readout_path"]).read_text(encoding="utf-8"))
        j["rows"][0]["values"]["d_ncm"] = 99.0
        Path(ov["b2_readout_path"]).write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    rG1 = run_with(post=tamper_b2)
    chk("G1" in (rG1.get("blocking") or []) and rG1["gates"]["G1"]["n_diff"] >= 1, "[음성] 묶음 2 마감 판독과 다시 낸 판독이 다르면 G1 멈춤")
    rM = run_with(man_mut=lambda m: m["invocations"][1]["lock"].update(freeze_sha256="0" * 64))
    chk("G0" in (rM.get("blocking") or []), "[음성] 실행 기록의 pip freeze 해시가 lock 과 다르면 G0 멈춤")
    rP = run_with(prod_mut=lambda pr: pr.pop(0))
    chk("G2" in (rP.get("blocking") or []) and any("실행이 없다" in x for x in rP["gates"]["G2"]["problems"]),
        "[음성] 지도를 그릴 산물 실행이 하나라도 없으면 G2 멈춤 (부분 판독 금지)")
    rS = run_with(prod_mut=lambda pr: pr[0].update(started_utc="2026-12-02T00:30:00.000000Z"))
    chk("G2" in (rS.get("blocking") or []) and rS["gates"]["G2"]["n_dropped_rows_before_tau"] == 1,
        "[음성] τ 기록 전에 시작한 산물 행은 버린다 → 그 산물 실행이 없어 G2 멈춤")

    def tamper_cls(run, ov):
        p = run / "classes.json"
        j = json.loads(p.read_text(encoding="utf-8"))
        j["note"] = "τ 뒤에 고침"
        p.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
    rC = run_with(post=tamper_cls)
    chk("G2" in (rC.get("blocking") or []) and any("classes.json 해시" in x for x in rC["gates"]["G2"]["problems"]),
        "[음성] 류 (classes.json) 를 τ 기록 뒤에 고치면 G2 멈춤 (류는 지도 전에 정해 해시)")
    rG6 = run_with(prod_mut=lambda pr: pr[0].update(spacing_A=[0.09, 0.11, 0.09]))
    chk(rG6.get("blocking") == ["G6"], "[음성] 산물 실행 기록의 실제 간격 > 0.10 Å 이면 G6 멈춤 (status 만 믿지 않는다)")
    rK = run_with(prod_mut=lambda pr: pr[0].update(kth_min_A=5.0))
    chk(rK.get("blocking") == ["G6"], "[음성] 산물 실행 기록의 k 번째 이웃 < 6 Å 이면 G6 멈춤")
    r3x = run_with(E3={"Li2S": 0.45})
    chk(not r3x.get("blocking") and (r3x.get("closure") or {}).get("kind") == "G3 불통과" and "rows" not in r3x,
        "[음성] 기준 물질 간격 < 0.10 eV → G3 불통과 — '⑦ 로 C 를 판정하지 않는다' 로 닫는다 (⑦ 표 없음 · 멈춤이 아니다)")
    def u_oxi(c):
        k = c["products"]["Li3P"]["item_key"]
        c["items"][k]["class"] = "U-oxi"
        c["products"]["Li3P"]["class"] = "U-oxi"
    rU = run_with(cls_mut=u_oxi)
    chk(rU.get("blocking") == ["G5"] and any("호스트 ⑦" in x for x in rU["gates"]["G5"]["problems"]),
        "[음성] 호스트 산물 (Li3P 60/331) 이 U 류 (U-oxi) 로 0.01 을 넘으면 호스트 ⑦ 이 정의되지 않는다 → G5 멈춤")
    rGP = run_with(final_mut=lambda s: s["gate_pass"].update(sha256="0" * 64))
    chk(rGP.get("blocking") == ["gate_pass_list"], "[음성] 봉인의 문 통과 목록 해시가 닫힌 묶음 2 판독에서 다시 낸 목록과 다르면 멈춤 (개정 1 의 6)")
    rNA = run_with(na_refs=("LiCl",))
    cs = ((rNA.get("gates") or {}).get("G6_refs") or {}).get("cell_check_summary") or {}
    hNA = {bk: (rNA.get("host") or {}).get(bk, {}).get("f") for bk in B3C_BRACKETS}
    chk(not rNA.get("blocking") and cs.get("n_a") == ["LiCl"] and cs.get("n_applicable") == 3 and any("4 중 3" in x for x in rNA.get("limits") or [])
        and abs((hNA["lo_rs"] or 0) - 34.0 / 331.0) < 1e-12 and "4 중 3" in " ".join(rNA["conclusion"].get("limits") or []),
        "[양성] 덧붙임 2: Niggli 셀이 못 덮은 기준 물질 (LiCl · 규칙 셀 관용) 은 두 셀 대조 해당 없음으로 판독이 받는다 · 한계 문장 ('4 중 3') 을 결론에 싣는다")
    rA = run_with(archive="ok")
    chk(not rA.get("blocking") and rA["gates"]["G0"]["ok"] and rA["gates"]["G0"]["archived_attempts"] == ["attempt1_g6_stop_test"]
        and rA["gates"]["G0"]["n_archived_invocations"] == 2,
        "[양성] G0: G6 로 멈춰 보관된 1 차 시도 (옛 러너 · 옛 봉인 실행 둘) 는 보관 기록으로 묶여 지금 시도 검사에서 빠진다")
    for mode, why in (("unarchived", "보관 없이 섞인 옛 봉인 실행"), ("tampered", "옮긴 파일 해시가 다르다"), ("g6ok_rec", "G6 로 멈춘 시도가 아닌 보관"),
                      ("g6ok", "보관된 τ 가 G6 불통과가 아님"), ("rec_tampered", "보관 기록 파일 해시가 manifest 와 다르다"),
                      ("badidx", "보관이 뒤 실행 번호를 가리킨다"), ("empty_tampered", "아무것도 안 묶은 보관 기록이라도 해시가 다르다")):
        rx = run_with(archive=mode)
        chk("G0" in (rx.get("blocking") or []), f"[음성] G0: {why} → 멈춤")
    with tempfile.TemporaryDirectory() as td:
        bad = Path(td) / "bad_addendum.json"
        bad.write_text(json.dumps({"card": "db/properties/" + B3C_CARD.name, "card_sha256_at_addendum": "0" * 64}), encoding="utf-8")
        csha = B.sha256_file(B3C_CARD)
        errs = []
        for adds in ([B.ADDENDA_REL[0]], [B.ADDENDA_REL[0], str(bad)], [B.ADDENDA_REL[0], str(Path(td) / "none.json")]):
            try:
                b3c_addenda_records(adds, csha)
                errs.append(None)
            except ValueError as ex:
                errs.append(str(ex))
        okr = b3c_addenda_records(list(B.ADDENDA_REL), csha)
        (Path(td) / "w").mkdir()
        run2, sp2, ss2, ov2 = _b3c_world(Path(td) / "w")
        s1p = Path(td) / "w" / "seal1.json"
        fin2 = b3c_seal_finalize(s1p, B.sha256_file(s1p), run2 / B.FILES["fetch"], supersedes=sp2)
        nf = Path(td) / "notfinal.json"
        nf.write_text(json.dumps({"stage": "stage1", "stage1_sha256": B.sha256_file(s1p)}), encoding="utf-8")
        try:
            b3c_seal_finalize(s1p, B.sha256_file(s1p), run2 / B.FILES["fetch"], supersedes=nf)
            sup_bad = False
        except ValueError:
            sup_bad = True
    chk(fin2["supersedes_final"]["sha256"] == ss2 and sup_bad,
        "[양성 · 음성] 최종 봉인 v2 는 대체하는 옛 최종 봉인의 sha256 을 적는다 · 같은 1 단계의 최종 봉인이 아니면 거부")
    chk(all(errs) and "빠졌다" in errs[0] and "카드" in errs[1] and "없다" in errs[2] and [a["path"] for a in okr] == list(B.ADDENDA_REL)
        and all(a["sha256"] == B.sha256_file(ROOT / a["path"]) for a in okr),
        "[양성 · 음성] 최종 봉인의 덧붙임 결속: 덧붙임 1 · 2 둘 다 · 파일 sha256 · 카드 sha256 이 지금 카드와 같아야 (빠짐 · 다른 카드 · 없는 파일 → 거부)")
    rT = run_with(tau_mut=lambda t: t["g3"].update(tau="0.55"))
    chk("G6_refs" in (rT.get("blocking") or []), "[음성] τ 기록의 판정을 손으로 고치면 (다시 낸 판정과 다르다) 멈춤")
    # 거의 겹치는 kink — 판 하나의 f 가 w 를 넘게 다르면 그 판 모름
    real_k = globals()["b2_kinks"]
    with tempfile.TemporaryDirectory() as td:
        run, sp, ss, ov = _b3c_world(td)
        rr = None
        try:
            def fake_k(row, q):
                if str(row.get("formula", "")).startswith("Li22MgP4S19Cl4O") and row.get("cathode") == "Li":
                    v = q(row["reaction"])
                    if not (isinstance(v, dict) and "lo_hull" in v):
                        return real_k(row, q)
                    v2 = json.loads(json.dumps(v))
                    v2["lo_hull"]["f"] += 0.02
                    return {"min_index": 0, "tie": [(1, v2)], "near": []}, None
                return real_k(row, q)
            globals()["b2_kinks"] = fake_k
            rr = b3c_readout(run, sp, ss, ov)
        finally:
            globals()["b2_kinks"] = real_k
        mrow = {x["species"]: x for x in (rr or {}).get("rows") or []}.get("MgO") or {}
        chk(mrow.get("d7", {}).get("lo_hull") is None and "w" in str(mrow.get("why", {}).get("lo_hull")) and mrow["d7"]["hi_hull"] is not None,
            "[음성] 거의 겹치는 kink (|ΔdE| ≤ 1e-5) 와 f 차 > w → 그 판 ⑦ 모름 (다른 판은 그대로)")
    print(f"bundle3c selftest: ⭕ {n[0]} · ⛔ {n[1]}")
    return 0 if ok_all[0] else 1


if __name__ == "__main__":
    if "--selftest_bundle3c" in sys.argv:
        raise SystemExit(b3c_selftest())
    if "--selftest" in sys.argv:
        raise SystemExit(max(ax_selftest(), hy_selftest(), li_selftest(), sens_selftest(), b2_selftest(), b3c_selftest()))
    if any(a in sys.argv for a in ("--bundle3c", "--bundle3c_seal", "--bundle3c_seal_finalize")):
        raise SystemExit(b3c_main(sys.argv))
    if "--bundle2" in sys.argv:
        raise SystemExit(b2_main(sys.argv))
    if "--bundle1_repro" in sys.argv:
        raise SystemExit(b1_repro_main(sys.argv))
    if "--sens_plusU_gap" in sys.argv:
        raise SystemExit(sens_main(sys.argv))
    if "--axis_ncm" in sys.argv:
        raise SystemExit(ax_main(sys.argv))
    if "--axis_hyd" in sys.argv:
        raise SystemExit(hy_main(sys.argv))
    if "--axis_li" in sys.argv:
        raise SystemExit(li_main(sys.argv))
    main()
