#!/usr/bin/env python3
"""검사용 (에너지 계산 0 건) — Ag–C 리튬 확산 카드의 셀 · 메모리 어림 · 부피 몫 · 섞임 한계를 한 번에 다시 셈한다.

  python3 cells_check.py --write     cells_check.json 을 새로 쓴다
  python3 cells_check.py --check     저장된 json · 카드의 machine_checks 와 다시 셈한 값이 같은지 본다 (다르면 rc 1)
  python3 cells_check.py --selftest  음성 포함 자가 시험

기하는 W_ad Ag–C 사전등록의 맞춤 도구 (db/raw/wad_agc_li_prereg_2026_12_01/match.py) 를,
메모리는 같은 자리의 어림식 (design.py · 우리 QE 견적 다섯 점에 맞춘 식 × 1.15 × 1.15) 을 부른다.
⚠ 그 맞춤 도구의 부분격자 목록 (hnf2) 은 빠진 것이 있다 — 지수 3 이면 4 개 가운데 2 개만 낸다.
여기서는 온전한 목록 (지수 n 이면 약수 합 σ(n) 개) 으로 바꿔 부른다 (기록 db/properties/wad_agc_li_matcher_gap_2026_12_23.json).

이 도구가 못 하는 것: 에너지 · 장벽 · 실제 GPU 메모리 · 실제 걸리는 시간을 내지 않는다 (1 단계 시간은 두 속도 실측에서 이은 어림이다). 격자는 0 단계 전의 어림값
(MP · 실험 · PBE+D3 어림) 이라, 진짜 셀은 0 단계 격자로 다시 고른다. 섞임 한계는 두 상이 고르게 섞인
등방 층의 Hashin–Shtrikman 식일 뿐이고 입자 크기 · 접촉 · 기공을 넣지 않는다.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "db/raw/wad_agc_li_prereg_2026_12_01"))
import match as _m  # noqa: E402
from match import hexl, li100, li110, li111  # noqa: E402
from design import mem_GB  # noqa: E402


def sublattices(n):
    """지수 n 인 2 차원 부분격자 전부 (행 Hermite 꼴 [[a, 0], [b, n/a]] · 0 ≤ b < a) — σ(n) 개."""
    return [np.array([[a, 0], [b, n // a]]) for a in range(1, n + 1) if n % a == 0 for b in range(a)]


def match(*args, **kw):
    """W_ad 맞춤 함수를 온전한 부분격자 목록으로 부른다 (원본 파일은 봉인이라 고치지 않는다)."""
    keep, _m.hnf2 = _m.hnf2, sublattices
    try:
        return _m.match(*args, **kw)
    finally:
        _m.hnf2 = keep


CARD = ROOT / "db/properties/agc_li_diffusion_estimand_2026_12_23.json"
OUT = HERE / "cells_check.json"
S3 = math.sqrt(3.0)
KB = 8.617333262e-5
T0 = 298.15
VAC = 15.0            # Å 진공
A_LIC6 = 4.30         # Å LiC6 · LiC12 의 √3 셀 (0 단계에서 바꾼다)
# 결정 자료 (부피 몫에만): 흑연 a 2.461 c 6.708 · LiC12 a 4.288 c 7.065 · LiC6 a 4.305 c 3.706 Å · Ag a 4.0857 · LiAg a 3.17 · Li3Ag a 6.404
V_C = {"graphite": S3 / 2 * 2.461 ** 2 * 6.708 / 4, "LiC12": S3 / 2 * 4.288 ** 2 * 7.065 / 12, "LiC6": S3 / 2 * 4.305 ** 2 * 3.706 / 6}
V_AG = {"Ag": 4.0857 ** 3 / 4, "LiAg": 3.17 ** 3, "Li3Ag": 6.404 ** 3 / 4}
RHO_CB = 1.9          # g/cm3 카본 블랙 진밀도 가정 (1.8–2.0)
M_AG, M_C, NA = 107.868, 12.011, 0.602214


def plane(phase, a, face):
    """면 안 단위 셀 (열 = 벡터) · 그 셀의 면당 원자 수 · 면 사이 거리. a = bcc 로 본 격자 상수."""
    if phase == "LiAg":
        return {"110": (np.array([[a, 0.0], [0.0, a * math.sqrt(2)]]), 2, a / math.sqrt(2)),
                "111": (hexl(a * math.sqrt(2)), 1, a / (2 * S3))}[face]
    if phase == "Li3Ag":
        b = 2 * a
        return {"110": (np.array([[b, 0.0], [0.0, b / math.sqrt(2)]]), 4, b / (2 * math.sqrt(2))),
                "111": (hexl(b / math.sqrt(2)), 1, b / (4 * S3))}[face]
    if phase == "Li":
        return {"110": (li110(a), 1, a / math.sqrt(2)), "100": (li100(a), 1, a / 2), "111": (li111(a), 1, a / (2 * S3))}[face]
    raise ValueError(phase)


def contact_uma(phase, a, face, a_c=A_LIC6, max_eps=0.03, max_area=330.0):
    """UMA 크기 맞닿은 셀 — 탄소 격자를 두고 합금 쪽만 늘인다. 가장 작은 셀과 변형이 가장 작은 셀."""
    lat, per, dz = plane(phase, a, face)
    npl = max(5, int(round(9.0 / dz)) + 1)
    rows = []
    for r in match(hexl(a_c), lat, NP=20, NL=60, max_eps=max_eps, max_area=0.09, max_aspect=2.6):
        if r["area_A2"] <= max_area:
            rows.append({"area_A2": round(float(r["area_A2"]), 1), "strain_pct": round(float(r["max_eps_pct"]), 2),
                         "atoms": int(r["nP"] * (3 * 6 + 2) + r["nLi_per_layer"] * per * npl), "alloy_planes": npl})
    if not rows:
        return []
    small = min(rows, key=lambda x: (x["atoms"], x["strain_pct"]))
    least = min(rows, key=lambda x: (x["strain_pct"], x["atoms"]))
    return [small] if small == least else [small, least]


def dft_cells():
    """24 GB 카드에서 견줄 작은 셀 — 어림 메모리 (52/520 Ry)."""
    d = 2 * A_LIC6
    hexa = S3 / 2 * d * d
    la, l3, li = 3.17, 3.202, 3.43
    rows = [
        ("graphite(0001) 4x4 · 3 sheets + Li", {"C": 96, "Li": 1}, S3 / 2 * (4 * 2.466) ** 2 * (2 * 3.35 + VAC), 0.0),
        ("LiC12(0001) 2x2 · 3 sheets (one filled, one empty gallery) + Li", {"C": 72, "Li": 4 + 1}, hexa * (2 * 3.53 + VAC), 0.0),
        ("LiC6(0001) 2x2 · 4 sheets + Li", {"C": 96, "Li": 12 + 1}, hexa * (3 * 3.7 + VAC), 0.0),
        ("LiAg(110) 3x2 · 5 planes + Li", {"Li": 30 + 1, "Ag": 30}, 3 * la * 2 * la * math.sqrt(2) * (4 * la / math.sqrt(2) + VAC), 0.0),
        ("Li3Ag(111) 2x2 · 12 planes + Li", {"Li": 36 + 1, "Ag": 12}, S3 / 2 * (2 * 2 * l3 / math.sqrt(2)) ** 2 * (11 * 2 * l3 / (4 * S3) + VAC), 0.0),
        ("Li3Ag(110) 1x2 · 5 planes + Li", {"Li": 30 + 1, "Ag": 10}, 2 * l3 * 4 * l3 / math.sqrt(2) * (4 * 2 * l3 / (2 * math.sqrt(2)) + VAC), 0.0),
        ("Li(110) 3x3 · 7 planes + Li", {"Li": 63 + 1}, 9 * li * li / math.sqrt(2) * (6 * li / math.sqrt(2) + VAC), 0.0),
        ("bulk LiAg 3x3x3 (one Li vacancy)", {"Li": 26, "Ag": 27}, (3 * la) ** 3, 0.0),
        ("bulk Li3Ag primitive 3x3x3 (one Li vacancy)", {"Li": 80, "Ag": 27}, 27 * (2 * l3) ** 3 / 4, 0.0),
        ("bulk Li 3x3x3 (one vacancy)", {"Li": 53}, (3 * li) ** 3, 0.0),
        ("LiC6 | Li3Ag(111) 2x2 · 2 sheets · 8 planes + Li", {"C": 48, "Li": 4 + 24 + 1, "Ag": 8}, hexa * (3.7 + 2.5 + 7 * 0.95 + VAC), A_LIC6 / (2 * l3 / math.sqrt(2)) - 1),
        ("LiC6 | Li3Ag(111) 2x2 · 3 sheets · 12 planes + Li", {"C": 72, "Li": 8 + 36 + 1, "Ag": 12}, hexa * (7.4 + 2.5 + 11 * 0.95 + VAC), A_LIC6 / (2 * l3 / math.sqrt(2)) - 1),
        ("LiC12 | LiAg(111) 2x2 · 3 sheets · 12 planes + Li", {"C": 72, "Li": 4 + 24 + 1, "Ag": 24}, hexa * (7.06 + 2.5 + 11 * 0.93 + VAC), A_LIC6 / (la * math.sqrt(2)) - 1),
        ("LiC6 2x2 | Li(111) r3xr3 · 3 sheets · 10 planes + Li", {"C": 72, "Li": 8 + 30 + 1}, hexa * (7.4 + 2.5 + 9 * li / (2 * S3) + VAC), 2 * A_LIC6 / (li * math.sqrt(6)) - 1),
    ]
    out = []
    for name, comp, vol, eps in rows:
        m = mem_GB(comp, vol)
        out.append({"cell": name, "atoms": m["nat"], "electrons": m["nelec"], "V_A3": m["V_A3"], "gpu_est_GB": m["gpu_gabia_GB"], "alloy_strain_pct": round(100 * eps, 2)})
    ref = mem_GB({"C": 128, "Li": 1}, S3 / 2 * (4 * 2.466) ** 2 * 28.0)
    return out, {"cell": "2L|2L graphene gap + Li (129 atoms) — 이 3090 에서 실제로 돌았다 (60/480 Ry)", "gpu_est_GB_at_52_520": ref["gpu_gabia_GB"]}


def silver_share(c_per_ag_mass, alloy, carbon):
    """질량비 Ag:C = 1 : r 인 층에서 합금이 고체 부피에서 차지하는 몫."""
    n_c = c_per_ag_mass * M_AG / M_C
    v_c = M_C / RHO_CB / NA * V_C[carbon] / V_C["graphite"]
    va = V_AG[alloy]
    return va / (va + n_c * v_c)


def hs_bounds(k1, k2, f2):
    """등방 두 상 섞임의 Hashin–Shtrikman 아래 · 위 한계 (3 차원). f2 = 상 2 의 부피 몫."""
    if not (0.0 <= f2 <= 1.0) or k1 <= 0 or k2 <= 0:
        raise ValueError("몫은 0–1 · 전도는 양수여야 한다")
    if k1 == k2:
        return k1, k1
    lo, hi, f_hi = (k1, k2, f2) if k1 < k2 else (k2, k1, 1 - f2)
    f_lo = 1 - f_hi
    low = lo + f_hi / (1 / (hi - lo) + f_lo / (3 * lo)) if f_hi > 0 else lo
    up = hi + f_lo / (1 / (lo - hi) + f_hi / (3 * hi)) if f_lo > 0 else hi
    return low, up


def separated_factor(f):
    """고르게 떨어져 흩어진 합금이 무한히 빠를 때 층 전체가 빨라지는 배수 (Maxwell 식 = 아래 한계의 극한).
    ⚠ 위쪽 끝이 아니다 — 합금끼리 닿거나 이어지면 이보다 커진다."""
    return (1 + 2 * f) / (1 - f)


def step_s(n):
    """UMA + D3 힘 한 번의 초 (3090 어림). UMA 0.05 + 0.00047 N — 558 원자 400 ps 가 17.2 h (kgy) 인 데 맞췄다.
    D3 0.00025 N — simple-dftd3 1.6.0 을 이 컨테이너 CPU 에서 잰 값 (400 원자 0.09–0.11 s · 500 원자 0.12–0.14 s)."""
    return 0.05 + 0.00047 * n + 0.00025 * n


def stage1_hours(contacts):
    """1 단계 (UMA 지도) 의 GPU 시간 어림. 가정: 이완 60 걸음 · 홉 하나 = 움직이는 그림 5 × 80 걸음 ·
    맞닿은 모형 홉 150 (두 운반자) · 작은 모형 (자유 면 · 덩어리 아홉 · 120 원자) 시작점 200 · 홉 25 · MD 100 ps = 5 만 걸음."""
    h = {"start_grid": 0.0, "hops": 0.0, "md": 0.0}
    for c in contacts:
        t = step_s(c["atoms"])
        h["start_grid"] += (c["area_A2"] / 0.8 ** 2 + c["area_A2"] / 0.55 ** 2 + 60) * 60 * t / 3600
        h["hops"] += 150 * 5 * 80 * t / 3600
        h["md"] += 5e4 * t / 3600
    t = step_s(120)
    h["start_grid"] += 9 * 200 * 60 * t / 3600
    h["hops"] += 9 * 25 * 5 * 80 * t / 3600
    h["md"] += 9 * 5e4 * t / 3600
    c = contacts[0]
    h["other_face_end_state"] = ((c["area_A2"] / 0.8 ** 2 + 60) * 60 + 150 * 5 * 80 + 5e4) * step_s(c["atoms"]) / 3600
    h["registry_layer_strain_host"] = (6 * 12 * 200 * step_s(400) + 9 * 2000 * step_s(400)) / 3600
    h = {k: round(v, 1) for k, v in h.items()}
    h["total"] = round(sum(h.values()), 0)
    return h


def build():
    cells, ref = dft_cells()
    share = {}
    for name, r in (("1:9", 9.0), ("1:3", 3.0), ("1:1", 1.0)):
        share[name] = {}
        for st, al, ca in (("start", "Ag", "graphite"), ("mid", "LiAg", "LiC12"), ("end", "Li3Ag", "LiC6")):
            f = silver_share(r, al, ca)
            share[name][st] = {"alloy_volume_share": round(f, 3), "separated_silver_factor": round(separated_factor(f), 2)}
    kt = KB * T0
    uma = {
        "LiC6|Li3Ag(110)": contact_uma("Li3Ag", 3.202, "110"), "LiC6|Li3Ag(111)": contact_uma("Li3Ag", 3.202, "111"),
        "LiC12|LiAg(110)": contact_uma("LiAg", 3.17, "110"), "LiC12|LiAg(111)": contact_uma("LiAg", 3.17, "111"),
        "LiC6|Li(110)": contact_uma("Li", 3.43, "110"), "LiC6|Li(111)": contact_uma("Li", 3.43, "111")}
    return {
        "schema": "agc_li_diffusion_cells_check/v1", "date": "2026-12-23", "energies_computed": 0,
        "lattice_note": "0 단계 전 어림 격자: LiC6 · LiC12 √3 셀 4.30 Å · Li 3.43 · LiAg 3.17 · Li3Ag 6.404 (bcc 로 3.202) Å",
        "contact_cells_uma": uma,
        "largest_strain_pct": {"uma": max(c["strain_pct"] for v in uma.values() for c in v), "dft_small": max(abs(c["alloy_strain_pct"]) for c in cells)},
        "stage1_gpu_h_estimate": stage1_hours([uma[k][0] for k in ("LiC6|Li3Ag(110)", "LiC12|LiAg(110)", "LiC6|Li(110)")]),
        "dft_cells": cells, "memory_reference": ref, "silver_share": share,
        "threshold": {"kT_ln10_298K_eV": round(kt * math.log(10), 4), "factor_at_0.10_eV": round(math.exp(0.10 / kt), 1)},
    }


def diff(a, b, path=""):
    if isinstance(a, dict) and isinstance(b, dict):
        out = [path + "/" + k + " 한쪽에만 있다" for k in sorted(set(a) ^ set(b))]
        for k in sorted(set(a) & set(b)):
            out += diff(a[k], b[k], path + "/" + k)
        return out
    if isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [path + " 길이 다름"]
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in diff(p, q, "%s[%d]" % (path, i))]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        return [] if abs(a - b) <= 1e-6 + 1e-9 * abs(a) else ["%s %r ≠ %r" % (path, a, b)]
    return [] if a == b else ["%s %r ≠ %r" % (path, a, b)]


def card_lines(fresh, card):
    """카드가 옮겨 적은 수 (machine_checks.from_cells_check) 가 다시 셈한 값과 같은가."""
    want = (card.get("machine_checks") or {}).get("from_cells_check")
    if not want:
        return ["카드에 machine_checks.from_cells_check 가 없다"]
    big = max(c["gpu_est_GB"] for c in fresh["dft_cells"])
    have = {"factor_at_0.10_eV": fresh["threshold"]["factor_at_0.10_eV"], "kT_ln10_298K_eV": fresh["threshold"]["kT_ln10_298K_eV"],
            "alloy_share_1to3": {s: fresh["silver_share"]["1:3"][s]["alloy_volume_share"] for s in ("start", "mid", "end")},
            "separated_factor_1to3": {s: fresh["silver_share"]["1:3"][s]["separated_silver_factor"] for s in ("start", "mid", "end")},
            "separated_factor_1to1_end": fresh["silver_share"]["1:1"]["end"]["separated_silver_factor"],
            "largest_used_dft_cell_GB": big, "largest_strain_pct": fresh["largest_strain_pct"],
            "stage1_gpu_h_estimate": fresh["stage1_gpu_h_estimate"]["total"]}
    mc, bad = card["machine_checks"], []
    lim = mc.get("strain_max_pct") or {}
    for k, v in fresh["largest_strain_pct"].items():
        if not v <= lim.get(k, -1):
            bad.append("카드의 변형 한도 (%s) 를 넘는 셀이 있다: %.2f %%" % (k, v))
    if not fresh["stage1_gpu_h_estimate"]["total"] <= (mc.get("cost_cap_gpu_h") or {}).get("stage1", -1):
        bad.append("1 단계 시간 어림이 카드의 상한을 넘는다")
    if not big <= (mc.get("dft") or {}).get("gpu_est_max_GB", -1):
        bad.append("DFT 셀의 메모리 어림이 카드의 상한을 넘는다")
    return bad + diff(want, have, "카드")


def selftest():
    ok, n = True, 0

    def t(name, cond):
        nonlocal ok, n
        n += 1
        ok &= bool(cond)
        print(("  ✓ " if cond else "  ✗ ") + name)

    lo, up = hs_bounds(1.0, 100.0, 0.2)
    wl, wu = 1 / (0.8 / 1.0 + 0.2 / 100.0), 0.8 * 1.0 + 0.2 * 100.0
    t("HS 한계가 직렬 · 병렬 사이", wl <= lo <= up <= wu)
    t("상을 바꿔 넣어도 같다", np.allclose(hs_bounds(100.0, 1.0, 0.8), (lo, up)))
    t("끝 (몫 0 · 1) 은 순상", np.allclose(hs_bounds(1, 9, 0.0), (1, 1)) and np.allclose(hs_bounds(1, 9, 1.0), (9, 9)))
    t("아래 한계의 극한 = (1+2f)/(1−f)", abs(hs_bounds(1.0, 1e12, 0.171)[0] - separated_factor(0.171)) < 1e-6)
    try:
        hs_bounds(1.0, 2.0, 1.2)
        t("음성: 몫 1.2 는 거부", False)
    except ValueError:
        t("음성: 몫 1.2 는 거부", True)
    f = [silver_share(3.0, a, c) for a, c in (("Ag", "graphite"), ("LiAg", "LiC12"), ("Li3Ag", "LiC6"))]
    t("리튬이 들수록 합금 몫이 커진다", f[0] < f[1] < f[2])
    t("은이 많을수록 합금 몫이 커진다", silver_share(9.0, "Ag", "graphite") < f[0] < silver_share(1.0, "Ag", "graphite"))
    t("Ag:C 1:3 처음 부피 몫 0.05–0.07", 0.05 < f[0] < 0.07)
    t("면 원자 밀도: Li3Ag(110) = bcc(110) 와 같다", abs(plane("Li3Ag", 3.2, "110")[1] / abs(np.linalg.det(plane("Li3Ag", 3.2, "110")[0])) - plane("Li", 3.2, "110")[1] / abs(np.linalg.det(plane("Li", 3.2, "110")[0]))) < 1e-9)
    sig = lambda n: sum(d for d in range(1, n + 1) if n % d == 0)
    def uniq(hs):
        out = set()
        for h in hs:
            (a, _), (b, d) = h.tolist()
            out.add((a, b % a, d))
        return len(out)
    t("부분격자 목록이 온전하다 (지수 1–12 · σ(n) 개 · 겹침 없음)", all(uniq(sublattices(n)) == len(sublattices(n)) == sig(n) for n in range(1, 13)))
    t("음성: 옛 목록은 지수 3 · 7 에서 빠진다", uniq(_m.hnf2(3)) == 2 < sig(3) and uniq(_m.hnf2(7)) == 2 < sig(7))
    before = _m.hnf2
    contact_uma("Li", 3.43, "111")
    t("맞춤을 부른 뒤 원본 목록 함수가 제자리로 돌아온다", _m.hnf2 is before)
    t("Li(111) √3×√3 | LiC6 2×2 (64 Å²) 를 찾는다 — 옛 목록은 못 찾던 셀", any(abs(c["area_A2"] - 64.1) < 0.2 for c in contact_uma("Li", 3.43, "111")))
    t("UMA 셀은 변형 3 % 안", all(c["strain_pct"] <= 3.0 for c in contact_uma("Li3Ag", 3.202, "110")))
    t("음성: 변형 0.01 % 로 조이면 셀이 없다", contact_uma("Li3Ag", 3.202, "110", max_eps=0.0001) == [])
    a = {"x": 1.0, "y": [1, 2]}
    t("같으면 차이 없음", diff(a, {"x": 1.0, "y": [1, 2]}) == [])
    t("음성: 숫자 하나 바뀌면 잡는다", len(diff(a, {"x": 1.1, "y": [1, 2]})) == 1)
    t("음성: 목록 길이 · 빠진 칸을 잡는다", len(diff(a, {"y": [1]})) == 2)
    t("음성: 칸이 없는 카드는 걸린다", card_lines({}, {"machine_checks": {}}) != [])
    fresh = build()
    good = {"machine_checks": {"from_cells_check": None}}
    good["machine_checks"]["from_cells_check"] = {"factor_at_0.10_eV": 1.0}
    t("음성: 카드 수가 다르면 걸린다", card_lines(fresh, good) != [])
    lim = {"strain_max_pct": {"uma": 3.0, "dft_small": 6.0}, "cost_cap_gpu_h": {"stage1": 120}, "dft": {"gpu_est_max_GB": 22}}
    def caught(word, **ch):
        mc = json.loads(json.dumps(lim))
        for k, v in ch.items():
            mc[k].update(v)
        return any(word in x for x in card_lines(fresh, {"machine_checks": dict(mc, from_cells_check={"x": 1})}))
    t("한도 안이면 한도 경고가 없다", not (caught("변형 한도") or caught("시간 어림") or caught("메모리 어림")))
    t("음성: 변형 한도 5 % 면 DFT 작은 셀 (5.04 %) 이 걸린다", caught("변형 한도", strain_max_pct={"dft_small": 5.0}))
    t("음성: 1 단계 상한이 어림보다 작으면 걸린다", caught("시간 어림", cost_cap_gpu_h={"stage1": 50}))
    t("음성: 메모리 상한 20 GB 면 걸린다", caught("메모리 어림", dft={"gpu_est_max_GB": 20}))
    t("힘 한 번의 시간: 558 원자 UMA 몫이 실측 17.2 h / 20 만 걸음과 3 % 안", abs((step_s(558) - 0.00025 * 558) / (17.2 * 3600 / 2e5) - 1) < 0.03)
    print("selftest %s (%d)" % ("통과" if ok else "실패", n))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    for f in ("write", "check", "selftest"):
        g.add_argument("--" + f, action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    fresh = build()
    if a.write:
        OUT.write_text(json.dumps(fresh, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("썼다", OUT.name)
        return 0
    bad = diff(json.loads(OUT.read_text(encoding="utf-8")), fresh)
    bad += card_lines(fresh, json.loads(CARD.read_text(encoding="utf-8"))) if CARD.exists() else ["카드 파일이 없다"]
    print("✅ 저장된 수 · 카드 = 다시 셈한 값" if not bad else "⛔ 다르다:\n  " + "\n  ".join(bad[:20]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
