#!/usr/bin/env python3
"""product_bvse_bvlain.py — cascade 묶음 3C 새 축 ⑦ 러너 (bvlain 0.25.1 · lock venv · CPU · QE 아님 · GPU 0).

카드  db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json (⏩ 개정 1 = EZ 반영 — 원문과 부딪히면 개정이 이긴다)
결정  D-2026-12-01-cascade-bundle3c-space (active · 원장에서 다시 본다)
순서  카드 §3b 순서_봉인 (이 도구가 맡는 것은 ①' · ② · ③):
  ①  구조 받기 — gabia uma env · `tools/oxidation/interface_reactivity_v2.py --fetch_structures` (한 실행 · fetch_log.json)
  ①' 류 정하기 — `--classify` (지도 전 · 산화수 규칙 · X 류 · 부분 점유) → classes.json (해시 · '류는 지도 값을 보기 전에 정해 해시')
  ②  기준 물질만 — `--refs` (다섯 × Niggli · 관용 두 셀 · 첫 기준 물질 두 번 · G6 · G3 · τ · τ±) → refs_bvse.jsonl · tau_record.json (해시)
  ③  산물 — `--products --tau_sha256 <τ 기록 해시>` (τ 기록 전에 돈 산물 행은 버린다) → products_bvse.jsonl
  ②' G6 로 멈춘 기준 물질 시도 다시 — `--archive_attempt RUN --name attempt<N>_<설명>` (덮어쓰지 않는다: classes · refs · τ · selftest 로그를
      RUN/<이름>/ 로 옮기고 해시를 보관 기록 · manifest · SHA256SUMS 에) → 새 봉인으로 `--classify` (1 차 시도 류와 같아야) → `--refs`
  덧붙임 2 (사용자 12-01 저녁 '가로 해') — Niggli 셀이 §3b 초셀 덮음을 못 지나는 기준 물질은 G6 두 셀 대조 '해당 없음 (§3b 관용 셀)' ·
      덮는 기준 물질은 대조 필수 (|ΔE_3D| ≤ 0.02) · 대조할 수 있는 기준 물질이 0 이면 멈춤 · 나머지 G6 (간격 · 실제로 쓴 셀의 덮음 ·
      k 번째 이웃 · 결정론) 은 그대로 · 해당 없음 목록 · 한계 문장 ('상자 독립은 기준 물질 N 중 M') 을 τ 기록에
  ④  판독 — `tools/cascade/analyze_cathode_reactivity.py --bundle3c <RUN>` (분류 C/N · ⑦ · 게이트 · 1등 — 판정은 판독기 한 곳)

  <lock venv>/bin/python -I tools/cascade/product_bvse_bvlain.py --selftest            # 토이 구조만 (가짜 KLiTe · K2LiP) — 순수 + bvlain 길
  python3 tools/cascade/product_bvse_bvlain.py --selftest_pure                        # 순수 함수만 (bvlain · pymatgen 없이 · 어느 env 든)
  <lock venv>/bin/python -I tools/cascade/product_bvse_bvlain.py --classify RUN --seal SEAL --seal_sha256 H
  <lock venv>/bin/python -I tools/cascade/product_bvse_bvlain.py --refs     RUN --seal SEAL --seal_sha256 H
  <lock venv>/bin/python -I tools/cascade/product_bvse_bvlain.py --products RUN --seal SEAL --seal_sha256 H --tau_sha256 T
  python3 tools/cascade/product_bvse_bvlain.py --status RUN                           # 진행만 (값 없음)

러너가 시작하는 조건 (하나라도 아니면 거부 · 종료 ≠ 0 · 아무것도 안 쓴다):
  봉인 기록 = 최종 (stage final) · 그 sha256 = --seal_sha256 · 결정 원장 그 결정의 ratification.prereg_seal_final_sha256 = 그 sha256 (덧붙임 1 의 7) ·
  봉인이 덧붙임 1 · 2 의 sha256 을 묶고 그 파일이 지금도 같다 ·
  결정 active · 카드 sha256 = 봉인 · 카드 조각 대조 (CARD_FRAGMENTS) · 이 러너 sha256 = 봉인 · pip freeze sha256 = lock = 봉인 ·
  Python 3.13 · bvlain 0.25.1 · 설치된 bvlain 파일 해시 (개정 1 의 2 · data 여섯 + core.py · potentials.py) = 봉인 ·
  bvlain Li⁺ 음이온 표 (cation.pkl · 제한 unpickler) = 카드 표 · 설정 = 봉인 · fetch_log sha256 = 봉인 · 구조 파일 해시 = fetch_log ·
  이 러너 selftest 통과 (실행마다 다시 돈다 · G0).

⛔ 이 도구가 못 하는 것
  · C / N 분류 · ⑦ · 1등 · 게이트 G4 · G5 · G7 판정을 내지 않는다 — 판독기 몫 (판정은 한 곳). 여기서 내는 판정은 G6 (수치 설정) ·
    G3 (기준 물질 순서) · τ · τ± 뿐이다 (τ 는 산물보다 먼저 봉인해야 해서).
  · τ · E_1D · E_2D · E_3D 는 **bvlain 0.25.1 내부 eV 척도의 분류 문턱 · 퍼콜레이션 에너지**다 — 활성화 에너지 · 장벽 · 홉 속도 ·
    확산계수 · 전도도가 아니다 (카드 개정 1 의 1 · 홉 수 검산 줄을 달지 않는다). 문헌 softBV 값과 같은 축에 놓지 않는다.
  · 빈 격자 정적 지형이다 (Li 를 다 빼고 시험 Li 하나 · 온도 · 운반자 · 공공 · 이완 · Li–Li 상관 없음 · 카드 §3).
  · 산화수 · 구조를 고치지 않는다 — 규칙 (§3b 산화수) 을 못 지나면 U-oxi · 부분 점유면 U-disorder · 받은 구조가 기록과 다르면 U-struct.
  · bvlain 의 알려진 버릇 (Morse ×½ · 격자 양 끝 포함 · _scale_cell 이 c 축에 β 를 두 번 · 나눠 돌리기 없음 · stdout 오류 줄) 을
    고치지 않는다 — 재고 (실제 간격 · 초셀 덮음 · k 번째 이웃) 기록하고, 카드 규칙대로만 대체한다 (관용 셀 · k = 200 · 아니면 모름).
  · 메모리가 모자란 기계에서 돌리지 않는다 — 어림 (격자점 × k × 100 B) 이 기계 총량의 90 % 를 넘으면 U-run (메모리 한계) 으로
    기록하고, 지금 남은 메모리만 모자라면 기록 없이 멈춘다 (다른 잡이 비운 뒤 다시). 자식이 신호로 죽어도 기록 없이 멈춘다.
  · 실제 MP 구조 · 기준 물질 · 산물을 selftest 에 넣지 않는다 — 토이 (가짜 KLiTe · K2LiP) 와 가짜 실행 함수만.
"""
from __future__ import annotations

import contextlib
import datetime
import decimal
import hashlib
import io
import json
import math
import os
import pickle
import platform
import re
import subprocess
import sys
import tempfile
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SELF = Path(__file__).resolve()
SELF_REL = "tools/cascade/product_bvse_bvlain.py"
CARD_REL = "db/properties/cascade_axes_bundle3c_space_estimand_2026_12_01.json"
CARD = ROOT / CARD_REL
DECISION = "D-2026-12-01-cascade-bundle3c-space"
LEDGER = ROOT / "db" / "governance" / "decisions.json"
LOCK_REL = "db/inputs/cascade_bundle3c_space_2026_12_01/bvse_venv_freeze_2026_12_01.txt"
LOCK_SHA256 = "e3c259bd641ac26c14afccf9aa1916238bd34b7db10748086534d7eb1454b84e"
PYTHON_LOCK = "3.13.18"            # 카드 §3b 구현 (lock 과 같이 적힌 판) — 러너는 3.13 을 요구하고 전체 판을 기록한다 (질문 Q-python)
BVLAIN_VERSION = "0.25.1"
WHEEL = {"name": "bvlain-0.25.1-py3-none-any.whl", "sha256": "8c785978dc69c0dab1939ec3b5e1832518ccd3237eea2c572ba65b0a5ae78701"}
#: 카드 개정 1 의 2 '변수_파일_해시' 그대로 (bvlain 패키지 폴더 기준 상대 경로)
BVLAIN_FILES = {"data/anion.pkl": "85e265b90c2af2d97fe751728d33356e43c47b8ee53011b6f974e964f3b4143d",
                "data/cation.pkl": "d5dd61b013db6f59e8e835f2152a7826d09a5c91034539a9bd9c680aae00ad8f",
                "data/covalent_radii_softvb.pkl": "746a2060a09c0850d9b0119b081412aa3e40b7e1bcdec0aa18a5f1166b07c2db",
                "data/covalent_radii.py": "991f0dc99102590873c1436f785fe1d8610efdca291a23981f2d2c14ecc4ef46",
                "data/quantum_n.pkl": "66b1c93c830083a5e35d6fc032c9ad794fcbb68617be8f5dfbd7d03e444bfa36",
                "data/shannon-radii.json": "70c4adede3a5434b45013c1fe463d20ab752ae2a7276a145a6cf61300a013e65",
                "core.py": "9dc668a840b5039da99c0abb9b04cdcc80cec44145602ed2b26e1c31ba045187",
                "potentials.py": "c54c5157c1b0bd1ff8eff0d6eaf8005027530cc93a038c1d6af284d21b186a15"}
#: 카드 §3b 설정 (결과 전 봉인 — 봉인 기록의 settings 와 같아야 시작한다 · CARD_FRAGMENTS 가 카드 본문과 대조)
SETTINGS = {"mobile_ion": "Li1+", "resolution_A": 0.09, "max_spacing_A": 0.10, "r_cut_A": 10.0, "k": 100, "k_fallback": 200,
            "kth_min_A": 6.0, "f": 0.74, "use_softbv_covalent_radii": True, "encut_eV": 5.0, "n_jobs": 1, "backend": "threading",
            "bvlain_oxi_check": False, "forbidden_species": ["O-"], "conventional_symprec": 0.01, "ref_cell_check_dE3D_eV": 0.02,
            "bisection_resolution_eV": 0.01, "li_removal": "bvlain 기본 — 골격 = Li 를 뺀 원자 (시험 Li 하나 · Li–Li 반발 없음)"}
#: bvlain Li⁺ 표의 음이온 (카드 §2 ⑧ · 실행 가능성 점검 §11) — 런타임에 cation.pkl 과 대조한다
LI_ANIONS = (("N", -3), ("O", -2), ("F", -1), ("S", -2), ("Cl", -1), ("Se", -2), ("Br", -1), ("Te", -2), ("I", -1))
#: 류 (카드 §2 산물_류 · 앞 칸이 이긴다) — ①–④ 는 판독기가 묶음 2 등급으로 · ⑤–⑧ 은 --classify · ⑨ ⑩ 은 지도 뒤
CLASS_ORDER = ("M", "U-gap", "V", "B0", "U-struct", "U-disorder", "U-oxi", "X", "U-run", "C/N")
U_CLASSES = ("U-gap", "U-struct", "U-disorder", "U-oxi", "U-run")
STRUCT_STAGE = ("U-struct", "U-disorder", "U-oxi", "X", "MAP")
#: G3 (개정 1 의 4 · 간격 0.10 eV) · τ-R (§3b · 사용자 12-01) · w (⑦)
G3_GAP_EV = decimal.Decimal("0.10")
TAU_QUANT = decimal.Decimal("0.01")
TAU_ROUNDING = decimal.ROUND_HALF_UP       # 카드는 '0.01 eV 로 반올림' 만 적었다 — 반값은 위로 (질문 Q-round)
W7 = 0.01
#: 운영 가드 (물리 설정 아님) — 실행 하나의 메모리 어림 = 격자점 × k × 이 바이트 (탐침 3.17 GB / 3.58e5 점 / k 100 ≈ 88.5 B)
MEM_BYTES_PER_POINT_NEIGHBOR = 100.0
MEM_TOTAL_FRACTION = 0.90
STAMP_FMT = "%Y-%m-%dT%H:%M:%S.%fZ"          # 시각 — 길이가 같아서 문자열 순서 = 시간 순서
#: 카드 본문 조각 (G5 꼴) — 상수가 카드에서 왔다는 대조 · 결과를 보고 상수를 바꾸면 여기서 걸린다
CARD_FRAGMENTS = ("mobile_ion 'Li1+'", "resolution 0.09 Å", "r_cut 10.0 Å", "k 100", "f 0.74", "use_softbv_covalent_radii True",
                  "encut 5.0 eV", "n_jobs 1 (결정론)", "실제 격자 간격 ≤ 0.10 Å", "L/(N−1)", "≥ 6.0 Å", "k = 200", "이웃 부족",
                  "|ΔE_3D| ≤ 0.02 eV", "Niggli 환원 셀", "(SpacegroupAnalyzer symprec 0.01)", "**0.10 eV**", "¼ (min_P − max_F)",
                  "0.01 eV 로 반올림", "τ = ½ (max_F E_3D + min_P E_3D)", "τ± = τ ± s", "E_3D ≤ τ → C", "forbidden_species ['O-']",
                  "N³⁻ O²⁻ F⁻ S²⁻ Cl⁻ Se²⁻ Br⁻ Te²⁻ I⁻", "is_ordered 거짓", "0.5 %", "bvlain 0.25.1", "Python 3.13.18",
                  LOCK_SHA256, WHEEL["sha256"], "Fm-3m 최저 엔트리", "공간군 225 · 에너지 최저")
FILES = {"fetch": "fetch_log.json", "classes": "classes.json", "refs": "refs_bvse.jsonl", "tau": "tau_record.json",
         "products": "products_bvse.jsonl", "manifest": "manifest.json", "sums": "SHA256SUMS"}
#: 덧붙임 (카드 파일은 sha 로 묶여 안 고친다 — 결정 항목 + 이 파일들 · 최종 봉인이 sha256 을 묶는다)
ADDENDA_REL = ("db/properties/cascade_axes_bundle3c_space_addendum1_2026_12_01.json",
               "db/properties/cascade_axes_bundle3c_space_addendum2_2026_12_01.json")
LEDGER_SEAL_FIELD = "prereg_seal_final_sha256"     # 덧붙임 1 의 7 — 결정 ratification 의 봉인 해시 자리
#: --archive_attempt 가 옮기는 기준 물질 시도 파일 (있는 것만 · refs_bvse_aborted_* 도) — products_bvse.jsonl 이 있으면 보관하지 않는다
ARCHIVE_FILES = ("classes.json", "refs_bvse.jsonl", "tau_record.json", "selftest_runner_classify.log", "selftest_runner_refs.log")
NA_WHY = "Niggli 셀 초셀 덮음 < r_cut — §3b 관용 셀 하나만 쓴다 (기준 물질 · 산물 같은 셀) · 두 셀 대조 해당 없음 (덧붙임 2)"


class Refuse(Exception):
    """시작 조건을 못 지났다 — 아무것도 안 쓰고 끝낸다 (종료 2)."""


class StopRun(Exception):
    """기계 사정 (남은 메모리 · 자식 신호) — 기록 없이 멈춘다 (종료 3 · 다시 돌리면 이어 간다)."""


# ══════════════════════════════════ 순수 함수 (bvlain · pymatgen 없이) ══════════════════════════════════
def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(Path(p).read_bytes())


def canon(obj):
    """정렬 · 공백 없는 JSON (해시용)."""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime(STAMP_FMT)


def write_json(p, obj):
    Path(p).write_text(json.dumps(obj, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def read_jsonl(p):
    """jsonl → 행 목록 · 못 읽는 줄은 ValueError (조용히 버리지 않는다)."""
    out = []
    for i, ln in enumerate(Path(p).read_text(encoding="utf-8").splitlines(), 1):
        if ln.strip():
            try:
                out.append(json.loads(ln))
            except ValueError as ex:
                raise ValueError(f"{Path(p).name} {i} 번째 줄을 못 읽는다 ({ex})") from ex
    return out


def append_jsonl(p, row):
    with open(p, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def e_out(v):
    """bvlain 에너지 → JSON (유한 실수 · 아니면 'inf')."""
    v = float(v)
    return v if math.isfinite(v) else "inf"


def e_in(v):
    """JSON → 에너지 (float · 'inf' → inf · None 은 None)."""
    if v is None:
        return None
    return math.inf if v == "inf" else float(v)


def dec(x):
    """float → Decimal (최단 repr 그대로 — bvlain 은 round(·, 4) 를 낸다)."""
    return decimal.Decimal(repr(float(x)))


def card_check(card_text, fragments=CARD_FRAGMENTS):
    """카드 본문에 없는 조각 목록 (빈 목록 = 통과)."""
    return [f for f in fragments if f not in (card_text or "")]


def _g3_section(card):
    g = card["4_검증_게이트_결과_보기_전에_정한다"]
    keys = [k for k in g if k.startswith("G3_기준_물질_순서")]
    if len(keys) != 1:
        raise KeyError(f"카드 §4 의 G3 기준 물질 절이 {len(keys)} 개")
    return g[keys[0]]


def parse_card_refs(card):
    """카드 §4 G3 기준 물질 — ([{name, group, mp_id, spacegroup, nsites_card}], problems). 카드 순서 그대로 (F 다음 P)."""
    out, prob = [], []
    try:
        sec = _g3_section(card)
        for grp, key in (("F", "빠른_무리_F"), ("P", "느린_무리_P")):
            for name, text in sec[key].items():
                m = re.match(r"^(mp-[0-9a-z]+) · (\S+)", str(text))
                if not m:
                    prob.append(f"{name}: mp-id · 공간군을 못 읽는다")
                    continue
                ns = re.search(r"(\d+) 자리", str(text))
                out.append({"name": name, "group": grp, "mp_id": m.group(1), "spacegroup": m.group(2),
                            "nsites_card": int(ns.group(1)) if ns else None})
    except (KeyError, TypeError) as ex:
        prob.append(f"카드 G3 절을 못 읽는다 ({type(ex).__name__}: {ex})")
    names = {r["name"]: r["group"] for r in out}
    if names != {"Li3N": "F", "Li6PS5Cl": "F", "Li2S": "P", "LiF": "P", "Li3PO4": "P"}:
        prob.append(f"기준 물질 · 무리가 비준 판과 다르다 {names}")
    return out, prob


def _vsub(a, b):
    return [a[i] - b[i] for i in range(3)]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def _dot(a, b):
    return sum(a[i] * b[i] for i in range(3))


def _norm(a):
    return math.sqrt(_dot(a, a))


def cellpar(matrix):
    """격자 행렬 (행 = a · b · c) → (a, b, c, α, β, γ [라디안]) — ASE cellpar 관례 (α = ∠(b, c) · β = ∠(a, c) · γ = ∠(a, b))."""
    a, b, c = (list(map(float, v)) for v in matrix)
    la, lb, lc = _norm(a), _norm(b), _norm(c)
    ang = lambda u, v, lu, lv: math.acos(max(-1.0, min(1.0, _dot(u, v) / (lu * lv))))
    return la, lb, lc, ang(b, c, lb, lc), ang(a, c, la, lc), ang(a, b, la, lb)


def bvlain_scale(matrix, r_cut):
    """bvlain 0.25.1 Lain._scale_cell 그대로 (c 축에 β 를 두 번 쓰는 근사 포함) — 축마다 초셀 배수 (홀수)."""
    a, b, c, al, be, ga = cellpar(matrix)
    sa = 2 * math.ceil(r_cut / min(a * math.sin(ga), a * math.sin(be))) + 1
    sb = 2 * math.ceil(r_cut / min(b * math.sin(ga), b * math.sin(be))) + 1
    sc = 2 * math.ceil(r_cut / min(c * math.sin(be), c * math.sin(be))) + 1
    return [int(sa), int(sb), int(sc)]


def plane_spacings(matrix):
    """축마다 면 간격 d_i = V / |a_j × a_k| (중앙 셀에서 초셀 경계까지 한 셀이 더하는 정확한 거리)."""
    a, b, c = (list(map(float, v)) for v in matrix)
    V = abs(_dot(a, _cross(b, c)))
    return [V / _norm(_cross(b, c)), V / _norm(_cross(a, c)), V / _norm(_cross(a, b))]


def coverage(matrix, r_cut):
    """bvlain 이웃 초셀이 중앙 셀 밖으로 축마다 덮는 거리 = ((배수 − 1)/2) × d_i — 모든 축에서 ≥ r_cut 이어야 한다 (카드 §3b 셀)."""
    sc = bvlain_scale(matrix, r_cut)
    d = plane_spacings(matrix)
    cov = [((s - 1) // 2) * di for s, di in zip(sc, d)]
    return {"scale": sc, "plane_spacing_A": d, "coverage_A": cov, "ok": all(x >= r_cut for x in cov)}


def grid_n(L, r):
    """bvlain _mesh 의 축 점 수 (int(L // r) 그대로)."""
    return int(L // r)


def actual_spacing(L, r):
    """bvlain 격자는 양 끝 포함 (linspace(0, 1, N)) — 실제 간격 = L / (N − 1)."""
    n = grid_n(L, r)
    return L / (n - 1) if n >= 2 else math.inf


def spacing_ok(lengths, r=SETTINGS["resolution_A"], vmax=SETTINGS["max_spacing_A"]):
    sp = [actual_spacing(L, r) for L in lengths]
    return all(s <= vmax for s in sp), sp


def kth_decision(kmin_first, kmin_fallback=None, kmin_A=SETTINGS["kth_min_A"]):
    """k 번째 이웃 거리 최소 (inf = 그 점의 r_cut 안 이웃이 k 보다 적다 — 잘림 없음) → ('ok', k) · ('retry', k_fallback) ·
    ('U-run', '이웃 부족') — 카드 G6 + 개정 1 의 5 (다른 대체 규칙 없음)."""
    if kmin_first is None:
        raise ValueError("k 번째 이웃 거리가 없다")
    if kmin_first >= kmin_A:
        return "ok", SETTINGS["k"]
    if kmin_fallback is None:
        return "retry", SETTINGS["k_fallback"]
    if kmin_fallback >= kmin_A:
        return "ok", SETTINGS["k_fallback"]
    return "U-run", "이웃 부족"


def anions_outside(oxi):
    """산화수 사전 → 표 밖 음이온 [(원소, 전하)] (카드 §2 ⑧ · bvlain Li⁺ 표)."""
    table = set(LI_ANIONS)
    return sorted((el, int(q)) for el, q in oxi.items() if q < 0 and (el, int(q)) not in table)


def oxi_decide(site_symbols, valences, guess_first):
    """§3b 산화수 규칙 ① ③ ④ — (산화수 사전, None) | (None, 사유). valences = BVAnalyzer 자리별 원자가 · guess_first =
    Composition.oxi_state_guesses() 첫 추정 (없으면 None)."""
    by = {}
    for el, v in zip(site_symbols, valences):
        by.setdefault(el, set()).add(int(v))
    multi = {el: sorted(s) for el, s in by.items() if len(s) > 1}
    if multi:
        return None, f"한 원소에 원자가 둘 이상 {multi}"
    oxi = {el: next(iter(s)) for el, s in by.items()}
    if oxi.get("Li") != 1:
        return None, f"Li 가 +1 이 아니다 ({oxi.get('Li')})"
    if not guess_first:
        return None, "Composition.oxi_state_guesses() 가 비었다"
    if set(guess_first) != set(oxi) or any(abs(float(guess_first[el]) - oxi[el]) > 1e-9 for el in oxi):
        return None, f"두 판정 불일치 (BVAnalyzer {oxi} · oxi_state_guesses {dict(guess_first)})"
    return oxi, None


def structure_class(fetch_verdict, is_ordered, oxi, oxi_why):
    """§2 ⑤ → ⑧ (앞 칸이 이긴다) — (류, 사유). 'MAP' = 지도를 그린다 (⑨ U-run · ⑩ C/N 은 지도 뒤)."""
    if fetch_verdict != "ok":
        return "U-struct", f"받은 구조가 기록과 다르다 · 못 받음 ({fetch_verdict})"
    if not is_ordered:
        return "U-disorder", "부분 점유 (is_ordered 거짓)"
    if oxi is None:
        return "U-oxi", oxi_why
    out = anions_outside(oxi)
    if out:
        return "X", f"bvlain Li⁺ 표 밖 음이온 {out}"
    return "MAP", None


def g3_tau(refs, e3d):
    """카드 §4 G3 + §3b τ-R + 개정 1 의 4. refs = [{name, group}] · e3d = {이름: float | inf | None}.
    통과 = 다섯 모두 유한 그리고 max_F + 0.10 ≤ min_P · τ = ½ (max_F + min_P) 를 0.01 로 반올림 (반값 위로) ·
    s = ¼ (min_P − max_F) · τ± = τ ± s (반올림 안 함) · τ± 가 두 무리 사이에 엄격히 남는지 확인 (아니면 AssertionError — 카드 산술)."""
    out = {"rule": "τ-R 기준 물질 중간점 (카드 §3b · 사용자 12-01)", "g3_gap_eV": str(G3_GAP_EV),
           "rounding": f"{TAU_QUANT} {TAU_ROUNDING} (Decimal · bvlain 값의 최단 repr)", "e3d": {}, "pass": False}
    vals = {}
    for r in refs:
        v = e3d.get(r["name"])
        out["e3d"][r["name"]] = None if v is None else e_out(v)
        vals[r["name"]] = v
    bad = [n for n, v in vals.items() if v is None or not math.isfinite(float(v))]
    groups = {g: [r["name"] for r in refs if r["group"] == g] for g in ("F", "P")}
    if not groups["F"] or not groups["P"]:
        out["why"] = "기준 물질 무리 F · P 가 다 있지 않다"
        return out
    if bad:
        out["why"] = f"E_3D 가 유한하지 않다 (encut 안에서 3D 로 안 이어짐 · 모름) {bad} — G3 불통과"
        return out
    mF = max(dec(vals[n]) for n in groups["F"])
    mP = min(dec(vals[n]) for n in groups["P"])
    gap = mP - mF
    out.update(max_F=str(mF), min_P=str(mP), gap=str(gap))
    if gap < G3_GAP_EV:
        out["why"] = f"max_F + {G3_GAP_EV} > min_P (간격 {gap}) — G3 불통과"
        return out
    tau = ((mF + mP) / 2).quantize(TAU_QUANT, rounding=TAU_ROUNDING)
    s = gap / 4
    tm, tp = tau - s, tau + s
    if not (mF < tm and tp < mP and mF < tau < mP):
        raise AssertionError(f"τ± 가 두 무리 사이에 엄격히 남지 않는다 (카드 산술 · τ {tau} · s {s})")
    out.update({"pass": True, "why": None, "tau": str(tau), "s": str(s), "tau_minus": str(tm), "tau_plus": str(tp),
                "tau_eV": float(tau), "tau_minus_eV": float(tm), "tau_plus_eV": float(tp),
                "note": "τ 는 bvlain 0.25.1 내부 eV 척도의 분류 문턱 — 활성화 에너지 · 장벽 · 홉 속도가 아니다 (카드 개정 1 의 1 · 홉 수 줄 없음)"})
    return out


def classify_cn(e3d, tau):
    """⑩ — E_3D ≤ τ 면 'C' (3D Li 길 열림) · 아니면 'N' (inf 포함). τ = Decimal 문자열 | Decimal. 모름 (None) 은 ValueError."""
    if e3d is None:
        raise ValueError("E_3D 가 없다 (U-run 은 분류하지 않는다)")
    t = decimal.Decimal(str(tau))
    v = e_in(e3d) if isinstance(e3d, str) else float(e3d)
    return "C" if (math.isfinite(v) and dec(v) <= t) else "N"


def mem_estimate(lengths, k, r=SETTINGS["resolution_A"]):
    """격자점 × k × 100 B (운영 어림 · bytes)."""
    n = 1
    for L in lengths:
        n *= max(grid_n(L, r), 1)
    return n, n * k * MEM_BYTES_PER_POINT_NEIGHBOR


def meminfo():
    """/proc/meminfo → (총량, 남은 것) bytes · 못 읽으면 (None, None)."""
    try:
        d = {}
        for ln in Path("/proc/meminfo").read_text().splitlines():
            k, v = ln.split(":", 1)
            d[k] = int(v.split()[0]) * 1024
        return d.get("MemTotal"), d.get("MemAvailable")
    except (OSError, ValueError, IndexError):
        return None, None


def mem_decision(n_bytes, total, avail):
    """('ok' | 'U-run' (어림 > 총량 90 % · 기계가 못 담는다) | 'stop' (지금 남은 것이 모자람 — 기록 없이 멈춘다))."""
    if total is None or avail is None:
        return "stop", "메모리 정보를 못 읽는다 (/proc/meminfo)"
    if n_bytes > MEM_TOTAL_FRACTION * total:
        return "U-run", f"메모리 한계 — 어림 {n_bytes / 2**30:.1f} GiB > 기계 총량 {total / 2**30:.1f} GiB 의 90 %"
    if n_bytes > avail:
        return "stop", f"지금 남은 메모리 {avail / 2**30:.1f} GiB < 어림 {n_bytes / 2**30:.1f} GiB — 다른 잡이 비운 뒤 다시"
    return "ok", None


# ── 봉인 · 원장 · lock · bvlain 파일 ────────────────────────────────────────────────────────────────────
def ledger_check(seal_sha, ledger_path=None, decision=DECISION, card_rel=CARD_REL):
    """결정 원장 — (ok, 사유). 결정 active · 카드 경로 같음 · 비준 칸 (ratification) 에 봉인 sha256 이 있다."""
    try:
        d = json.loads(Path(ledger_path or LEDGER).read_text(encoding="utf-8"))
    except (OSError, ValueError) as ex:
        return False, f"결정 원장을 못 읽는다 ({type(ex).__name__})"
    x = [y for y in d.get("decisions", []) if y.get("id") == decision]
    if len(x) != 1:
        return False, f"결정 {decision} 이 원장에 {len(x)} 개"
    x = x[0]
    if x.get("decision_state") != "active" or x.get("card") != card_rel:
        return False, f"결정 {decision} 이 active 가 아니거나 카드가 다르다 ({x.get('decision_state')} · {x.get('card')})"
    if (x.get("ratification") or {}).get(LEDGER_SEAL_FIELD) != seal_sha:
        return False, (f"결정 원장 ratification.{LEDGER_SEAL_FIELD} 이 이 봉인 기록 sha256 이 아니다 — 최종 봉인 해시를 그 칸에 적은 뒤 돈다 "
                       f"(카드 §3b 봉인_기록 · 덧붙임 1 의 7)")
    return True, None


def addenda_problems(seal, root=None):
    """최종 봉인의 덧붙임 결속 — 문제 목록. ADDENDA_REL 마다 봉인 addenda 에 (path · sha256) 가 있고 그 파일의 지금 sha256 이 같아야 한다."""
    root = Path(root or ROOT)
    have = {a.get("path"): a for a in (seal.get("addenda") or []) if isinstance(a, dict)}
    prob = []
    for rel in ADDENDA_REL:
        a = have.get(rel)
        if a is None:
            prob.append(f"봉인에 덧붙임 {Path(rel).name} 이 없다 (최종 봉인 v2 가 묶어야 한다)")
        elif not (root / rel).is_file() or sha256_file(root / rel) != a.get("sha256"):
            prob.append(f"덧붙임 {Path(rel).name} sha256 ≠ 봉인 (덧붙임 파일이 봉인 뒤 바뀌었다)")
    return prob


def seal_check(seal_path, seal_sha, ledger_path=None, card_path=None, need_final=True, self_sha=None, addenda_root=None):
    """봉인 기록 — (seal, problems). sha256 · 최종 판 · 원장 · 덧붙임 · 카드 해시 · 카드 조각 · 설정 · lock · bvlain 해시 · 이 러너 해시."""
    prob = []
    try:
        raw = Path(seal_path).read_bytes()
    except OSError as ex:
        return None, [f"봉인 기록을 못 읽는다 ({ex})"]
    got = sha256_bytes(raw)
    if got != seal_sha:
        return None, [f"봉인 기록 sha256 {got} ≠ 받은 값 {seal_sha}"]
    try:
        seal = json.loads(raw.decode("utf-8"))
    except ValueError:
        return None, ["봉인 기록 JSON 을 못 읽는다"]
    if need_final:
        if seal.get("stage") != "final":
            prob.append(f"봉인 기록이 최종 판이 아니다 (stage {seal.get('stage')}) — 구조 받기 뒤 --bundle3c_seal_finalize")
        if any(v is None for v in (seal.get("halide_rocksalt") or {"?": None}).values()):
            prob.append("할라이드 암염 판 mp-id 칸이 비었다")
        ok, why = ledger_check(seal_sha, ledger_path)
        if not ok:
            prob.append(why)
        prob += addenda_problems(seal, addenda_root)
    cp = Path(card_path or CARD)
    try:
        ct = cp.read_text(encoding="utf-8")
    except OSError:
        ct = ""
    if sha256_bytes(ct.encode("utf-8")) != (seal.get("card") or {}).get("sha256"):
        prob.append("카드 sha256 이 봉인과 다르다 (카드가 바뀌었다 — 새 카드로)")
    miss = card_check(ct)
    if miss:
        prob.append(f"카드에 없는 설정 조각 {miss[:4]}")
    if seal.get("settings") != SETTINGS:
        prob.append("봉인 설정 ≠ 러너 설정")
    if (seal.get("lock") or {}).get("sha256") != LOCK_SHA256:
        prob.append("봉인 lock sha256 ≠ 러너 상수")
    if (seal.get("bvlain") or {}).get("files_sha256") != BVLAIN_FILES or (seal.get("bvlain") or {}).get("version") != BVLAIN_VERSION:
        prob.append("봉인 bvlain 판 · 파일 해시 ≠ 러너 상수 (카드 개정 1 의 2)")
    if list(map(tuple, (seal.get("class_rules") or {}).get("li_plus_anions") or [])) != list(LI_ANIONS):
        prob.append("봉인 Li⁺ 음이온 표 ≠ 러너 상수")
    want = self_sha if self_sha is not None else sha256_file(SELF)
    if (seal.get("tools_sha256") or {}).get(SELF_REL) != want:
        prob.append("이 러너 sha256 ≠ 봉인 기록 (도구가 봉인 뒤 바뀌었다 — 봉인을 다시)")
    return seal, prob


def lock_check(freeze_text=None, lock_path=None):
    """(ok, 기록). pip freeze (이 해석기) sha256 = lock 파일 = LOCK_SHA256 · Python 3.13."""
    lp = Path(lock_path or (ROOT / LOCK_REL))
    rec = {"python": platform.python_version(), "executable": sys.executable}
    try:
        lock_sha = sha256_file(lp)
    except OSError:
        return False, {**rec, "why": f"lock 파일이 없다 ({lp})"}
    if freeze_text is None:
        try:
            freeze_text = subprocess.run([sys.executable, "-m", "pip", "freeze"], capture_output=True, text=True, timeout=120,
                                         check=True).stdout
        except (OSError, subprocess.SubprocessError) as ex:
            return False, {**rec, "why": f"pip freeze 를 못 돌린다 ({type(ex).__name__})"}
    fz = sha256_bytes(freeze_text.encode("utf-8"))
    rec.update(lock_sha256=lock_sha, freeze_sha256=fz)
    why = []
    if lock_sha != LOCK_SHA256:
        why.append("lock 파일 sha256 ≠ 카드")
    if fz != LOCK_SHA256:
        why.append("pip freeze sha256 ≠ lock (이 venv 의 패키지 판이 다르다)")
    if not rec["python"].startswith("3.13."):
        why.append(f"Python {rec['python']} — 3.13 이 아니다 (lock 은 {PYTHON_LOCK})")
    rec["why"] = "; ".join(why) or None
    rec["python_equals_lock"] = rec["python"] == PYTHON_LOCK
    return not why, rec


def bvlain_dir():
    import importlib.util
    spec = importlib.util.find_spec("bvlain")
    if spec is None or not spec.origin:
        return None
    return Path(spec.origin).parent


def bvlain_files_check(pkg_dir=None, version=None):
    """(ok, 기록) — bvlain 판 · 파일 해시 (카드 개정 1 의 2). 패키지를 import 하지 않고 파일만 읽는다 (판은 _version.py 문자열)."""
    d = Path(pkg_dir) if pkg_dir else bvlain_dir()
    if d is None or not d.is_dir():
        return False, {"why": "bvlain 이 이 해석기에 없다"}
    got = {}
    for rel in BVLAIN_FILES:
        p = d / rel
        got[rel] = sha256_file(p) if p.is_file() else None
    if version is None:
        m = re.search(r'__version__\s*=\s*"([^"]+)"', (d / "_version.py").read_text() if (d / "_version.py").is_file() else "")
        version = m.group(1) if m else None
    bad = sorted(k for k in BVLAIN_FILES if got[k] != BVLAIN_FILES[k])
    why = ([f"bvlain 판 {version} ≠ {BVLAIN_VERSION}"] if version != BVLAIN_VERSION else []) + \
          ([f"파일 해시가 다르다 {bad}"] if bad else [])
    return not why, {"dir": str(d), "version": version, "files_sha256": got, "why": "; ".join(why) or None}


class _NumpyOnly(pickle.Unpickler):
    """bvlain 표 pkl 을 읽되 numpy dtype · scalar 말고는 아무 전역도 안 푼다 (임의 코드 없음 · 탐침과 같은 규칙)."""
    ALLOWED = {("numpy", "dtype"), ("numpy.core.multiarray", "scalar"), ("numpy._core.multiarray", "scalar")}

    def find_class(self, module, name):
        if (module, name) not in self.ALLOWED:
            raise pickle.UnpicklingError(f"막은 전역 {module}.{name}")
        return super().find_class(module, name)


SYMBOLS = ("X H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc "
           "Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Ce Pr Nd Pm Sm Eu Gd Tb Dy Ho Er Tm Yb Lu Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po "
           "At Rn Fr Ra Ac Th Pa U").split()


def bvlain_li_anions(pkg_dir=None):
    """bvlain cation.pkl 의 Li⁺ 줄 음이온 [(원소, 전하)] (제한 unpickler)."""
    d = Path(pkg_dir) if pkg_dir else bvlain_dir()
    with open(d / "data" / "cation.pkl", "rb") as fh:
        cat = _NumpyOnly(fh).load()
    li = cat[3][1]
    return sorted((SYMBOLS[int(z)], int(q)) for z, byq in li.items() for q in byq)


# ══════════════════════════════════ pymatgen · bvlain (lock venv) ══════════════════════════════════
def load_structure(path, want_sha=None):
    """구조 JSON (pymatgen Structure.as_dict) → Structure · 해시가 다르면 Refuse."""
    from pymatgen.core import Structure
    raw = Path(path).read_bytes()
    if want_sha is not None and sha256_bytes(raw) != want_sha:
        raise Refuse(f"구조 파일 해시가 fetch_log 와 다르다 ({Path(path).name})")
    return Structure.from_dict(json.loads(raw.decode("utf-8")))


def oxi_rule(st, forbidden=None):
    """§3b 산화수 규칙 — (산화수 사전, None) | (None, 사유). ② BVAnalyzer (forbidden_species ['O-'] · P3- 허용) ·
    ③ Composition.oxi_state_guesses() 첫 추정과 같음 · ④ 원소당 원자가 하나 · ① Li +1."""
    from pymatgen.analysis.bond_valence import BVAnalyzer
    forbidden = list(SETTINGS["forbidden_species"] if forbidden is None else forbidden)
    try:
        vals = BVAnalyzer(forbidden_species=forbidden).get_valences(st)
    except Exception as ex:  # noqa: BLE001 — 실패 길이 규칙의 일부다 (U-oxi)
        return None, f"BVAnalyzer 실패 ({type(ex).__name__}: {str(ex)[:80]})"
    try:
        g = st.composition.reduced_composition.oxi_state_guesses()
    except Exception as ex:  # noqa: BLE001
        return None, f"oxi_state_guesses 실패 ({type(ex).__name__})"
    return oxi_decide([s.specie.symbol for s in st], vals, g[0] if g else None)


def cell_candidates(st):
    """{'niggli': (구조, 덮음), 'conventional': (구조, 덮음)} — 카드 §3b 셀 (Niggli 환원 · 표준 관용 symprec 0.01)."""
    from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
    nig = st.get_reduced_structure(reduction_algo="niggli")
    conv = SpacegroupAnalyzer(st, symprec=SETTINGS["conventional_symprec"]).get_conventional_standard_structure()
    r = SETTINGS["r_cut_A"]
    return {"niggli": (nig, coverage(nig.lattice.matrix.tolist(), r)), "conventional": (conv, coverage(conv.lattice.matrix.tolist(), r))}


def rule_cell(cands):
    """카드 §3b — Niggli 셀이 덮으면 Niggli · 못 덮으면 관용 (바꾼 사유를 같이)."""
    if cands["niggli"][1]["ok"]:
        return "niggli", None
    return "conventional", f"Niggli 셀 초셀 덮음 {[round(x, 3) for x in cands['niggli'][1]['coverage_A']]} < r_cut — 표준 관용 셀"


def child_main(spec_path, out_path):
    """--_one — 자식 프로세스 한 번 = bvlain 실행 하나 (메모리는 끝나면 돌려준다 · 부모는 결과 JSON 만 읽는다)."""
    import numpy as np
    import resource
    from pymatgen.core import Structure
    from bvlain import Lain

    class _Probe(Lain):
        """_neighbors 를 감싸 k 번째 이웃 거리 최소 · bvlain 이 쓴 초셀 배수를 잡는다 (bvlain 파일은 안 고친다)."""

        def _neighbors(self, r_cut=10.0, resolution=0.1, k=100):
            sites, distances, indexes, numbers = super()._neighbors(r_cut=r_cut, resolution=resolution, k=k)
            self._kth_min = float(np.min(distances[:, -1])) if distances.size else math.inf
            self._scale_used = [int(x) for x in np.diag(self._scale_cell(self.atoms.cell, r_cut=r_cut))]
            return sites, distances, indexes, numbers

    spec = json.loads(Path(spec_path).read_text(encoding="utf-8"))
    S = spec["settings"]
    out = {"status": "error", "why": None, "k": spec["k"]}
    buf = io.StringIO()
    t0 = time.time()
    with warnings.catch_warnings(record=True) as wl:
        warnings.simplefilter("always")
        try:
            st = Structure.from_dict(spec["structure"])
            with contextlib.redirect_stdout(buf):
                calc = _Probe(verbose=False)
                calc.read_structure(st, oxi_check=S["bvlain_oxi_check"])
                calc.bvse_distribution(mobile_ion=S["mobile_ion"], r_cut=S["r_cut_A"], resolution=S["resolution_A"], k=spec["k"],
                                       f=S["f"], use_softbv_covalent_radii=S["use_softbv_covalent_radii"])
                L = [float(x) for x in calc.cell.cellpar()[:3]]
                out["grid"] = [int(n) for n in calc.size]
                out["spacing_A"] = [Lx / (n - 1) for Lx, n in zip(L, calc.size)]
                out["framework_has_Li"] = bool((calc.atoms.numbers == 3).any())
                out["kth_min_A"] = e_out(calc._kth_min)
                out["scale_used"] = calc._scale_used
                out["map_sha256"] = sha256_bytes(np.ascontiguousarray(calc.data, dtype="<f8").tobytes())
                if out["framework_has_Li"]:
                    out["why"] = "골격에 Li 가 남았다 (Li 빼기 규칙이 안 돌았다)"
                elif any(s > S["max_spacing_A"] for s in out["spacing_A"]):
                    out["status"], out["why"] = "G6-spacing", f"실제 간격 {out['spacing_A']} > {S['max_spacing_A']} Å"
                elif math.isfinite(calc._kth_min) and calc._kth_min < S["kth_min_A"]:
                    out["status"], out["why"] = "kth_short", f"k 번째 이웃 거리 최소 {calc._kth_min:.3f} < {S['kth_min_A']} Å"
                else:
                    bar = calc.percolation_barriers(encut=S["encut_eV"], n_jobs=S["n_jobs"], backend=S["backend"])
                    out["barriers"] = {k_: e_out(v) for k_, v in bar.items()}
                    out["status"] = "ok"
        except MemoryError:
            out["status"], out["why"] = "memory", "MemoryError"
        except Exception as ex:  # noqa: BLE001 — 실패 길 (U-run) 은 기록한다
            out["status"], out["why"] = "error", f"{type(ex).__name__}: {str(ex)[:160]}"
    out["bvlain_stdout"] = [ln for ln in buf.getvalue().splitlines() if ln.strip()]
    out["warnings"] = sorted({f"{w.category.__name__}: {str(w.message)[:160]}" for w in wl})
    out["wall_s"] = round(time.time() - t0, 2)
    out["peak_rss_MB"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)
    write_json(out_path, out)
    return 0


def spawn_child(spec, tmp_dir):
    """자식 하나를 띄우고 결과를 읽는다 — 신호로 죽거나 결과가 없으면 StopRun (기록 없이 멈춘다)."""
    tmp_dir = Path(tmp_dir)
    tmp_dir.mkdir(parents=True, exist_ok=True)
    sp = tmp_dir / "spec.json"
    op = tmp_dir / "out.json"
    if op.exists():
        op.unlink()
    write_json(sp, spec)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    env.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    p = subprocess.run([sys.executable, "-I", str(SELF), "--_one", str(sp), str(op)], env=env, capture_output=True, text=True)
    if p.returncode < 0:
        raise StopRun(f"자식이 신호 {-p.returncode} 로 죽었다 (메모리 · OOM 추정) — 기록 없이 멈춘다 · 메모리를 비운 뒤 다시")
    if not op.is_file():
        raise StopRun(f"자식 결과가 없다 (rc {p.returncode} · {p.stderr[-300:]})")
    out = json.loads(op.read_text(encoding="utf-8"))
    if out.get("status") == "memory":
        raise StopRun("자식이 MemoryError — 기록 없이 멈춘다 · 메모리를 비운 뒤 다시")
    return out


def run_structure(st, oxi, cell_mode, tmp_dir, runner=None, mem=None):
    """구조 하나 → 실행 기록. cell_mode = 'rule' | 'niggli' | 'conventional'. runner = 자식 함수 (selftest 는 가짜) ·
    mem = (총량, 남은 것) 주입 (selftest). 돌려주는 status: ok · U-run · G6-coverage · G6-spacing · G6-scale."""
    runner = runner or spawn_child
    cands = cell_candidates(st)
    rec = {"cell_switch_why": None}
    if cell_mode == "rule":
        cell_mode, rec["cell_switch_why"] = rule_cell(cands)
    cell, cov = cands[cell_mode]
    rec.update(cell=cell_mode, lattice_abc_A=[float(x) for x in cell.lattice.abc], lattice_angles_deg=[float(x) for x in cell.lattice.angles],
               nsites_cell=len(cell), coverage=cov)
    sp_ok, sp = spacing_ok(cell.lattice.abc)
    rec["spacing_A_pre"] = sp
    if not cov["ok"]:
        return {**rec, "status": "G6-coverage", "why": f"초셀 덮음 {[round(x, 3) for x in cov['coverage_A']]} < r_cut ({cell_mode})"}
    if not sp_ok:
        return {**rec, "status": "G6-spacing", "why": f"실제 간격 {sp} > {SETTINGS['max_spacing_A']} Å"}
    dcell = cell.copy()
    dcell.add_oxidation_state_by_element(oxi)
    tries = []
    k = SETTINGS["k"]
    while True:
        npts, nb = mem_estimate(cell.lattice.abc, k)
        total, avail = mem if mem is not None else meminfo()
        md, mwhy = mem_decision(nb, total, avail)
        if md == "stop":
            raise StopRun(mwhy)
        if md == "U-run":
            return {**rec, "status": "U-run", "why": mwhy, "tries": tries, "n_grid_points": npts}
        out = runner({"structure": dcell.as_dict(), "k": k, "settings": SETTINGS}, tmp_dir)
        tries.append({k_: out.get(k_) for k_ in ("k", "status", "why", "kth_min_A", "wall_s", "peak_rss_MB")})
        if out.get("status") == "kth_short":
            d, kk = kth_decision(e_in(out["kth_min_A"]), None if k == SETTINGS["k"] else e_in(out["kth_min_A"]))
            if d == "retry":
                k = kk
                continue
            return {**rec, "status": "U-run", "why": "이웃 부족 — k = 200 뒤에도 k 번째 이웃 거리 최소 < 6.0 Å (카드 개정 1 의 5)",
                    "tries": tries, "n_grid_points": npts}
        break
    res = {**rec, **{k_: out.get(k_) for k_ in ("status", "why", "k", "grid", "spacing_A", "kth_min_A", "scale_used", "map_sha256",
                                                 "barriers", "bvlain_stdout", "warnings", "wall_s", "peak_rss_MB", "framework_has_Li")},
           "tries": tries, "n_grid_points": npts, "oxidation_states": oxi}
    if res["status"] == "error":
        res["status"] = "U-run"
    elif res["status"] == "ok" and res.get("scale_used") != cov["scale"]:
        res.update(status="G6-scale", why=f"bvlain 초셀 배수 {res.get('scale_used')} ≠ 덮음 계산 {cov['scale']}")
    return res


# ══════════════════════════════════ 실행 폴더 · 단계 ══════════════════════════════════
def write_sums(run_dir):
    """SHA256SUMS — 폴더 안 모든 파일 (SHA256SUMS · _tmp 빼고 · 이름 순)."""
    d = Path(run_dir)
    lines = []
    for p in sorted(x for x in d.rglob("*") if x.is_file()):
        rel = p.relative_to(d).as_posix()
        if rel == FILES["sums"] or rel.startswith("_tmp/"):
            continue
        lines.append(f"{sha256_file(p)}  {rel}")
    (d / FILES["sums"]).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return len(lines)


def manifest_add(run_dir, inv):
    p = Path(run_dir) / FILES["manifest"]
    m = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"schema": "cascade_bundle3c_manifest/v1", "invocations": []}
    m["invocations"].append(inv)
    write_json(p, m)


def repo_head():
    try:
        return subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=30).stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def preflight(run_dir, seal_path, seal_sha, step, ledger_path=None, card_path=None, freeze_text=None, pkg_dir=None,
              run_selftest=True, self_sha=None):
    """시작 조건 (모듈 머리글) — 못 지나면 Refuse. 돌려주는 것: (seal, fetch_log, 기록)."""
    run_dir = Path(run_dir)
    seal, prob = seal_check(seal_path, seal_sha, ledger_path=ledger_path, card_path=card_path, self_sha=self_sha)
    if seal is None:
        raise Refuse("; ".join(prob))
    lk_ok, lk = lock_check(freeze_text)
    if not lk_ok:
        prob.append(f"lock: {lk['why']}")
    bv_ok, bv = bvlain_files_check(pkg_dir)
    if not bv_ok:
        prob.append(f"bvlain: {bv['why']}")
    else:
        try:
            tab = bvlain_li_anions(pkg_dir)
            if tab != sorted(LI_ANIONS):
                prob.append(f"bvlain Li⁺ 음이온 표 {tab} ≠ 카드 표")
        except (OSError, pickle.UnpicklingError, KeyError) as ex:
            prob.append(f"bvlain Li⁺ 표를 못 읽는다 ({type(ex).__name__})")
    fp = run_dir / FILES["fetch"]
    fl = None
    if not fp.is_file():
        prob.append("fetch_log.json 이 없다")
    else:
        if sha256_file(fp) != (seal.get("fetch_log") or {}).get("sha256"):
            prob.append("fetch_log.json sha256 ≠ 봉인 기록")
        fl = json.loads(fp.read_text(encoding="utf-8"))
        if fl.get("ok") is not True or fl.get("same_mp_version") is not True:
            prob.append("fetch_log 가 통과가 아니다 (ok · MP 판 앞뒤 같음)")
    if prob:
        raise Refuse("; ".join(prob))
    st_ok = None
    if run_selftest:
        p = subprocess.run([sys.executable, "-I", str(SELF), "--selftest"], capture_output=True, text=True)
        st_ok = p.returncode == 0
        (run_dir / f"selftest_runner_{step}.log").write_text(p.stdout + p.stderr, encoding="utf-8")
        if not st_ok:
            raise Refuse(f"러너 selftest 실패 — {run_dir / f'selftest_runner_{step}.log'}")
    inv = {"step": step, "started_utc": utc_now(), "host": platform.node(), "repo_head": repo_head(),
           "runner_sha256": self_sha if self_sha is not None else sha256_file(SELF), "seal_sha256": seal_sha,
           "lock": lk, "bvlain": bv, "settings": SETTINGS, "selftest_ok": st_ok}
    return seal, fl, inv


def items_by_key(fl):
    return {it["key"]: it for it in fl.get("items") or []}


def class_view(cl):
    """류 비교용 꼴 — 구조 항목 (류 · 산화수 · 표 밖 음이온) 과 산물 (류 · 항목) 만 (봉인 · 시각 · 러너 해시는 뺀다 · JSON 왕복 꼴)."""
    v = {"items": {k: [c.get("class"), c.get("oxidation_states"), c.get("anions_outside_table")] for k, c in (cl.get("items") or {}).items()},
         "products": {f: [c.get("class"), c.get("item_key")] for f, c in (cl.get("products") or {}).items()}}
    return json.loads(json.dumps(v, sort_keys=True))


def archive_main(run_dir, name):
    """②' — G6 로 멈춘 기준 물질 시도를 RUN/<name>/ 로 옮긴다 (지우지 않는다 · 덮어쓰지 않는다). 조건: τ 기록이 있고 g6.ok 거짓 ·
    산물 단계를 안 열었다 (ok_for_products 거짓) · products_bvse.jsonl 없음 · 이름 = attempt<N>_<소문자 · 숫자 · _> · 그 폴더가 없다.
    보관 기록 (파일 sha256 · τ 문 상태 · 가리키는 manifest 실행 번호) 을 그 폴더 · manifest 에 적고 SHA256SUMS 를 다시 쓴다.
    ⛔ G3 불통과 (닫힘) · 산물을 연 τ 는 보관 · 다시 하지 않는다. τ · E 값은 화면에 안 낸다."""
    run_dir = Path(run_dir)
    if not re.fullmatch(r"attempt\d+_[a-z0-9_]+", str(name or "")):
        raise Refuse("보관 이름은 attempt<N>_<설명> (소문자 · 숫자 · _) 꼴")
    dest = run_dir / name
    if dest.exists():
        raise Refuse(f"{name} 이 이미 있다 — 보관은 덮어쓰지 않는다")
    if (run_dir / FILES["products"]).exists():
        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 보관 · 다시 하지 않는다")
    tp = run_dir / FILES["tau"]
    if not tp.is_file():
        raise Refuse("tau_record.json 이 없다 — 보관할 멈춘 기준 물질 시도가 없다")
    tau = json.loads(tp.read_text(encoding="utf-8"))
    if (tau.get("g6") or {}).get("ok") is not False or tau.get("ok_for_products") is not False:
        raise Refuse("τ 기록이 G6 불통과 (멈춤) 가 아니다 — G6 로 멈춘 시도만 보관하고 다시 돈다 (G3 불통과는 닫힘 · 산물을 연 τ 는 다시 하지 않는다)")
    files = [f for f in ARCHIVE_FILES if (run_dir / f).is_file()] + sorted(x.name for x in run_dir.glob("refs_bvse_aborted_*.jsonl"))
    if FILES["refs"] not in files:
        raise Refuse("refs_bvse.jsonl 이 없다 — τ 기록과 짝이 안 맞는다")
    mp = run_dir / FILES["manifest"]
    invs = (json.loads(mp.read_text(encoding="utf-8")) if mp.is_file() else {}).get("invocations") or []
    done = set()
    for x in invs:
        if x.get("step") == "archive_attempt":
            done |= set(x.get("archived_invocations") or [])
    idx = [i for i, x in enumerate(invs) if x.get("step") != "archive_attempt" and i not in done]
    rec = {"schema": "cascade_bundle3c_archive/v1", "name": name, "archived_utc": utc_now(),
           "why": "G6 불통과로 멈춘 기준 물질 시도 — 산물 실행 0 건 · 다시 돈 시도만 판독에 쓴다 (덧붙임 2)",
           "files_sha256": {f: sha256_file(run_dir / f) for f in files},
           "tau_gate": {"g6_ok": False, "g6_problems": (tau.get("g6") or {}).get("problems"), "g3_pass": (tau.get("g3") or {}).get("pass"),
                        "ok_for_products": False, "cell_check_ok": {k: v.get("ok") for k, v in ((tau.get("g6") or {}).get("cell_check") or {}).items()}},
           "manifest_invocations_archived": idx, "runner_sha256": sha256_file(SELF)}
    dest.mkdir()
    for f in files:
        (run_dir / f).rename(dest / f)
    if any(sha256_file(dest / f) != h for f, h in rec["files_sha256"].items()):
        raise RuntimeError("옮긴 파일의 해시가 다르다 (보관 중 손상)")
    write_json(dest / "archive_record.json", rec)
    manifest_add(run_dir, {"step": "archive_attempt", "name": name, "started_utc": rec["archived_utc"], "finished_utc": utc_now(),
                           "archived_invocations": idx, "files_sha256": rec["files_sha256"],
                           "archive_record_sha256": sha256_file(dest / "archive_record.json"), "runner_sha256": rec["runner_sha256"]})
    n = write_sums(run_dir)
    print(f"보관 {name}: 파일 {len(files)} · manifest 실행 {idx} 를 이 시도로 묶음 · SHA256SUMS {n} 줄 (τ · E 값은 화면에 안 낸다)")
    return 0


def classify_main(run_dir, seal_path, seal_sha, **kw):
    """①' — fetch_log 의 구조마다 ⑤–⑧ (U-struct · U-disorder · U-oxi · X · MAP) + 봉인의 ①–④ → classes.json (지도 전 · 해시)."""
    run_dir = Path(run_dir)
    seal, fl, inv = preflight(run_dir, seal_path, seal_sha, "classify", **kw)
    for nm in ("classes", "refs", "tau", "products"):
        if (run_dir / FILES[nm]).exists():
            raise Refuse(f"{FILES[nm]} 이 이미 있다 — 류는 한 번만 정한다 (지도 전 · 순서 봉인)")
    items = {}
    for key, it in sorted(items_by_key(fl).items()):
        if it.get("verdict") != "ok":
            items[key] = {"formula": it["formula"], "roles": it["roles"], "class": "U-struct", "why": "; ".join(it.get("why") or [])}
            continue
        st = load_structure(run_dir / it["files"]["json"], it["files"]["json_sha256"])
        oxi, why = (None, "부분 점유 — 산화수 안 정함") if not st.is_ordered else oxi_rule(st)
        c, cwhy = structure_class("ok", st.is_ordered, oxi, why)
        items[key] = {"formula": it["formula"], "roles": it["roles"], "class": c, "why": cwhy, "oxidation_states": oxi,
                      "anions_outside_table": anions_outside(oxi) if oxi else None}
    prods = {}
    for f, p in sorted((seal.get("products") or {}).items()):
        if p["pre_class"] != "needs_structure":
            prods[f] = {"class": p["pre_class"], "basis": p.get("pre_basis"), "item_key": None}
            continue
        k_ = p.get("item_key")
        if k_ not in items:
            raise Refuse(f"산물 {f} 의 구조 항목 {k_} 이 fetch_log 에 없다 (G2)")
        prods[f] = {"class": items[k_]["class"], "basis": items[k_]["why"], "item_key": k_}
    for r in seal.get("refs") or []:
        if items.get(r["key"], {}).get("class") != "MAP":
            raise Refuse(f"기준 물질 {r['name']} 이 지도를 그릴 류가 아니다 ({items.get(r['key'], {}).get('class')}) — 멈춘다")
    for f, rs in (seal.get("halide_rocksalt") or {}).items():
        if not rs or rs.get("key") not in items:
            raise Refuse(f"할라이드 암염 판 {f} 구조가 fetch_log 에 없다")
    same_as = []
    for ar in sorted(run_dir.glob("attempt*/archive_record.json")):
        pc = ar.parent / FILES["classes"]
        if pc.is_file():
            if class_view(json.loads(pc.read_text(encoding="utf-8"))) != class_view({"items": items, "products": prods}):
                raise Refuse(f"다시 정한 류가 보관된 시도 {ar.parent.name} 의 류와 다르다 — 멈춘다 (류는 지도 값을 보기 전에 정해 해시 · 바뀌면 안 된다)")
            same_as.append(ar.parent.name)
    cnt = {}
    for p in prods.values():
        cnt[p["class"]] = cnt.get(p["class"], 0) + 1
    out = {"schema": "cascade_bundle3c_classes/v1", "created_utc": utc_now(), "seal_sha256": seal_sha, "same_as_archived_attempts": same_as,
           "fetch_log_sha256": sha256_file(run_dir / FILES["fetch"]), "runner_sha256": inv["runner_sha256"],
           "lock_python": inv["lock"]["python"], "items": items, "products": prods, "product_class_counts": cnt,
           "rule": "§2 ①–④ = 봉인 (묶음 2 등급) · ⑤–⑧ = 받은 구조 (U-struct → U-disorder → U-oxi → X · 앞 칸이 이긴다) · 지도 값을 보기 전"}
    write_json(run_dir / FILES["classes"], out)
    inv.update(finished_utc=utc_now(), classes_sha256=sha256_file(run_dir / FILES["classes"]), product_class_counts=cnt)
    manifest_add(run_dir, inv)
    write_sums(run_dir)
    print(f"류 {len(prods)} 산물 · 구조 {len(items)} · 셈 {cnt} → {run_dir / FILES['classes']} (sha256 {inv['classes_sha256']})")
    return 0


def _ref_cell_check(a, b):
    """G6 두 셀 대조 — (ok, |ΔE_3D| | None). 둘 다 status ok 여야 하고 · 둘 다 inf 면 같다 · 하나만 inf 면 다르다."""
    if a.get("status") != "ok" or b.get("status") != "ok":
        return False, None
    x, y = e_in(a["barriers"]["E_3D"]), e_in(b["barriers"]["E_3D"])
    if math.isinf(x) and math.isinf(y):
        return True, 0.0
    if math.isinf(x) or math.isinf(y):
        return False, math.inf
    d = abs(float(dec(x) - dec(y)))
    return d <= SETTINGS["ref_cell_check_dE3D_eV"] + 1e-12, d


def refs_judge(refs, rows):
    """G6 (기준 물질) + G3 + τ — rows = refs_bvse.jsonl 행. ({g6, g3, ok_for_products}, e3d_rule).
    덧붙임 2: Niggli 행이 실제로 초셀 덮음 실패 (status G6-coverage · coverage.ok 거짓) 이고 규칙 셀이 관용이면 두 셀 대조 '해당 없음' —
    그 물질은 관용 셀 실행 (실제로 쓴 셀) 이 status ok · 덮음 ok 여야 한다 (해당 없음이 그 셀의 G6 실패를 가리지 않는다).
    Niggli 셀이 덮는 기준 물질은 두 셀 다 ok · |ΔE_3D| ≤ 0.02 · 대조한 기준 물질이 0 이면 멈춘다. 화면에 내는 문제 문장에는 E 값을 넣지 않는다."""
    by = {}
    for r in rows:
        by.setdefault((r["ref"], r["purpose"]), []).append(r)
    g6 = {"problems": [], "cell_check": {}, "determinism": None}
    e3d = {}
    for i, rf in enumerate(refs):
        n = rf["name"]
        rr = {p: (by.get((n, p)) or [None])[0] for p in ("niggli", "conventional")}
        if any(v is None for v in rr.values()):
            g6["problems"].append(f"{n}: Niggli · 관용 실행 행이 다 없다")
            continue
        rule_mode = rr["niggli"].get("rule_cell")
        if rule_mode not in ("niggli", "conventional") or rr["conventional"].get("rule_cell") != rule_mode:
            g6["problems"].append(f"{n}: 규칙 셀 기록이 없거나 두 행이 다르다")
            continue
        nig = rr["niggli"]
        nig_short = nig.get("status") == "G6-coverage" and (nig.get("coverage") or {}).get("ok") is False
        if rule_mode == "conventional" and nig_short:
            used = rr["conventional"]
            if used.get("status") != "ok" or (used.get("coverage") or {}).get("ok") is not True:
                g6["problems"].append(f"{n} (관용 · 실제로 쓴 셀): {used.get('status')} — {used.get('why')} (해당 없음이 이 셀의 G6 를 가리지 않는다)")
            g6["cell_check"][n] = {"ok": None, "applicable": False, "abs_dE3D_eV": None, "n_a_why": NA_WHY,
                                   "niggli_coverage_A": (nig.get("coverage") or {}).get("coverage_A")}
        else:
            if rule_mode == "conventional" or nig_short:
                g6["problems"].append(f"{n}: Niggli 덮음 기록 · 규칙 셀이 서로 안 맞다 (해당 없음으로 보지 않는다)")
            for p, v in rr.items():
                if v.get("status") != "ok":
                    g6["problems"].append(f"{n} ({p}): {v.get('status')} — {v.get('why')}")
            ok, d = _ref_cell_check(rr["niggli"], rr["conventional"])
            g6["cell_check"][n] = {"ok": ok, "applicable": True, "abs_dE3D_eV": d}
            if not ok and all(v.get("status") == "ok" for v in rr.values()):
                g6["problems"].append(f"{n}: Niggli · 관용 |ΔE_3D| > {SETTINGS['ref_cell_check_dE3D_eV']} eV — 셀 규칙이 모자라다 (멈춘다)")
        rule = rr[rule_mode]
        e3d[n] = e_in(rule["barriers"]["E_3D"]) if rule.get("status") == "ok" else None
        if i == 0:
            rep = (by.get((n, "determinism")) or [None])[0]
            same = bool(rep and rep.get("status") == "ok" and rule.get("status") == "ok" and rep.get("barriers") == rule.get("barriers")
                        and rep.get("map_sha256") == rule.get("map_sha256") and rep.get("cell") == rule.get("cell"))
            g6["determinism"] = {"ref": n, "same": same}
            if not same:
                g6["problems"].append(f"{n}: 두 번 돌린 출력이 다르다 (결정론 · 멈춘다)")
    app = [n for n, v in g6["cell_check"].items() if v["applicable"]]
    na = [n for n, v in g6["cell_check"].items() if not v["applicable"]]
    if refs and not app:
        g6["problems"].append("두 셀로 대조할 수 있는 기준 물질이 하나도 없다 — 셀 선택 독립을 보일 수 없다 (덧붙임 2 · 멈춘다)")
    g6["cell_check_summary"] = {"applicable": app, "n_a": na, "n_refs": len(refs), "n_applicable": len(app),
                                "limit": f"상자 (셀 선택) 독립은 기준 물질 {len(refs)} 중 {len(app)} 에서만 보였다 (두 셀 대조 해당 없음: "
                                         f"{' · '.join(na) if na else '없음'} — §3b 관용 셀 · 덧붙임 2)"}
    g6["ok"] = not g6["problems"]
    g3 = g3_tau(refs, e3d) if g6["ok"] else {"pass": False, "why": "G6 불통과 — G3 를 판정하지 않는다 (멈춘다)"}
    return {"g6": g6, "g3": g3, "ok_for_products": bool(g6["ok"] and g3.get("pass"))}, e3d


def refs_main(run_dir, seal_path, seal_sha, runner=None, mem=None, **kw):
    """② — 기준 물질 다섯 × (Niggli · 관용) + 첫 기준 물질 규칙 셀 한 번 더 → refs_bvse.jsonl → G6 · G3 · τ → tau_record.json."""
    run_dir = Path(run_dir)
    seal, fl, inv = preflight(run_dir, seal_path, seal_sha, "refs", **kw)
    if (run_dir / FILES["products"]).exists():
        raise Refuse("products_bvse.jsonl 이 있다 — 산물 단계가 돈 τ 는 다시 봉인하지 않는다")
    if (run_dir / FILES["tau"]).exists():
        raise Refuse("tau_record.json 이 이미 있다 — τ 는 한 번만 봉인한다 · G6 로 멈춘 시도를 다시 돌리려면 먼저 "
                     "--archive_attempt RUN --name attempt<N>_<설명> (덮어쓰지 않고 RUN 안에 보관) → --classify → --refs")
    cp = run_dir / FILES["classes"]
    if not cp.is_file():
        raise Refuse("classes.json 이 없다 — --classify 먼저 (류는 지도 전에 정해 해시)")
    cl = json.loads(cp.read_text(encoding="utf-8"))
    if cl.get("seal_sha256") != seal_sha or cl.get("fetch_log_sha256") != sha256_file(run_dir / FILES["fetch"]):
        raise Refuse("classes.json 의 봉인 · fetch_log 해시가 지금과 다르다")
    rp = run_dir / FILES["refs"]
    if rp.exists():
        rp.rename(run_dir / f"refs_bvse_aborted_{utc_now().replace(':', '')}.jsonl")
        inv["aborted_refs_file_kept"] = True
    its = items_by_key(fl)
    refs = seal["refs"]
    tmp = run_dir / "_tmp"
    for i, rf in enumerate(refs):
        it = its[rf["key"]]
        c = cl["items"][rf["key"]]
        if c["class"] != "MAP":
            raise Refuse(f"기준 물질 {rf['name']} 류 {c['class']}")
        st = load_structure(run_dir / it["files"]["json"], it["files"]["json_sha256"])
        rule_mode, rule_why = rule_cell(cell_candidates(st))
        plan = [("niggli", "niggli"), ("conventional", "conventional")] + ([("determinism", rule_mode)] if i == 0 else [])
        for purpose, mode in plan:
            t0 = utc_now()
            res = run_structure(st, c["oxidation_states"], mode, tmp, runner=runner, mem=mem)
            append_jsonl(rp, {"kind": "ref", "ref": rf["name"], "group": rf["group"], "key": rf["key"], "purpose": purpose,
                              "rule_cell": rule_mode, "rule_cell_why": rule_why, **res, "started_utc": t0, "finished_utc": utc_now(),
                              "runner_sha256": inv["runner_sha256"], "seal_sha256": seal_sha, "classes_sha256": sha256_file(cp)})
            print(f"  기준 물질 {rf['name']:9s} {purpose:13s} {res['status']}", flush=True)
    rows = read_jsonl(rp)
    judge, _ = refs_judge(refs, rows)
    tau = {"schema": "cascade_bundle3c_tau/v1", "created_utc": utc_now(), "seal_sha256": seal_sha, "classes_sha256": sha256_file(cp),
           "refs_bvse_sha256": sha256_file(rp), "gate_pass_sha256": (seal.get("gate_pass") or {}).get("sha256"),
           "runner_sha256": inv["runner_sha256"], "refs": [{k: r[k] for k in ("name", "group", "key")} for r in refs], **judge,
           "⛔": "τ · E_xD 는 bvlain 0.25.1 내부 eV 척도의 분류 문턱 · 퍼콜레이션 에너지 — 활성화 에너지 · 장벽 · 홉 속도로 읽지 않는다"}
    write_json(run_dir / FILES["tau"], tau)
    ts = sha256_file(run_dir / FILES["tau"])
    inv.update(finished_utc=utc_now(), tau_record_sha256=ts, g6_ok=judge["g6"]["ok"], g3_pass=judge["g3"].get("pass"))
    manifest_add(run_dir, inv)
    write_sums(run_dir)
    if tmp.is_dir():
        for x in tmp.iterdir():
            x.unlink()
        tmp.rmdir()
    print(f"G6 {'⭕' if judge['g6']['ok'] else '⛔ ' + '; '.join(judge['g6']['problems'][:3])} · "
          f"G3 {'⭕' if judge['g3'].get('pass') else '⛔ ' + str(judge['g3'].get('why'))} · 산물 단계 {'열림' if judge['ok_for_products'] else '닫힘'}")
    print(f"τ 기록 sha256 {ts}  ← 산물 단계 블록에 이 값을 넣는다 (τ 값은 화면에 안 낸다 · 파일에만)")
    return 0 if judge["ok_for_products"] else 1


def stale_product_rows(rows, tau_sha, tau_created, runner_sha, seal_sha):
    """τ 기록 전에 돌았거나 다른 τ · 러너 · 봉인으로 돈 산물 행 — (남길 행, 버릴 행)."""
    keep, drop = [], []
    for r in rows:
        ok = (r.get("tau_record_sha256") == tau_sha and str(r.get("started_utc", "")) >= tau_created
              and r.get("runner_sha256") == runner_sha and r.get("seal_sha256") == seal_sha)
        (keep if ok else drop).append(r)
    return keep, drop


def products_main(run_dir, seal_path, seal_sha, tau_sha, runner=None, mem=None, **kw):
    """③ — τ 기록 해시가 맞아야 시작 · τ 기록 전에 돈 행은 버린다 · 지도를 그릴 산물 + 할라이드 암염 판 → products_bvse.jsonl."""
    run_dir = Path(run_dir)
    seal, fl, inv = preflight(run_dir, seal_path, seal_sha, "products", **kw)
    tp, cp, rp = run_dir / FILES["tau"], run_dir / FILES["classes"], run_dir / FILES["refs"]
    if not tp.is_file():
        raise Refuse("tau_record.json 이 없다 — 기준 물질 단계 (--refs) 먼저 (τ 기록 없이 산물을 돌리지 않는다)")
    if sha256_file(tp) != tau_sha:
        raise Refuse(f"τ 기록 sha256 {sha256_file(tp)} ≠ 받은 값 {tau_sha}")
    tau = json.loads(tp.read_text(encoding="utf-8"))
    if tau.get("ok_for_products") is not True:
        raise Refuse("τ 기록이 산물 단계를 열지 않았다 (G6 · G3 불통과 — 카드 §9)")
    if tau.get("seal_sha256") != seal_sha or tau.get("classes_sha256") != sha256_file(cp) or tau.get("refs_bvse_sha256") != sha256_file(rp):
        raise Refuse("τ 기록의 봉인 · classes · refs 해시가 지금 파일과 다르다")
    if tau.get("runner_sha256") != inv["runner_sha256"]:
        raise Refuse("τ 기록을 낸 러너와 지금 러너가 다르다")
    cl = json.loads(cp.read_text(encoding="utf-8"))
    pp = run_dir / FILES["products"]
    rows = read_jsonl(pp) if pp.is_file() else []
    keep, drop = stale_product_rows(rows, tau_sha, tau["created_utc"], inv["runner_sha256"], seal_sha)
    if drop:
        dp = run_dir / f"products_bvse_dropped_{utc_now().replace(':', '')}.jsonl"
        for r in drop:
            append_jsonl(dp, r)
        pp.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in keep), encoding="utf-8")
        inv["dropped_rows"] = {"n": len(drop), "file": dp.name}
        print(f"  ⚠ τ 기록 전 · 다른 τ 로 돈 산물 행 {len(drop)} 개를 버렸다 → {dp.name}")
    done = {r["key"] for r in keep}
    ref_rule = {}
    for r in read_jsonl(rp):
        if r["purpose"] == r["rule_cell"]:
            ref_rule[r["key"]] = r
    its = items_by_key(fl)
    todo = sorted(k for k, c in cl["items"].items() if c["class"] == "MAP" and set(c["roles"]) & {"product", "halide_rocksalt"})
    tmp = run_dir / "_tmp"
    for key in todo:
        if key in done:
            continue
        c = cl["items"][key]
        t0 = utc_now()
        base = {"kind": "product", "key": key, "formula": c["formula"], "roles": c["roles"]}
        if key in ref_rule:
            r = ref_rule[key]
            res = {k: v for k, v in r.items() if k not in ("kind", "ref", "group", "purpose", "started_utc", "finished_utc", "key",
                                                           "runner_sha256", "seal_sha256", "classes_sha256")}
            row = {**base, **res, "source": "refs_bvse.jsonl (기준 물질 규칙 셀 실행 그대로 · 분류는 τ 기록 뒤)",
                   "source_row_sha256": sha256_bytes(canon(r).encode("utf-8"))}
        else:
            st = load_structure(run_dir / its[key]["files"]["json"], its[key]["files"]["json_sha256"])
            res = run_structure(st, c["oxidation_states"], "rule", tmp, runner=runner, mem=mem)
            row = {**base, **res, "source": "run"}
        append_jsonl(pp, {**row, "tau_record_sha256": tau_sha, "seal_sha256": seal_sha, "runner_sha256": inv["runner_sha256"],
                          "started_utc": t0, "finished_utc": utc_now()})
        print(f"  산물 {key:40s} {row['status']}", flush=True)
    inv.update(finished_utc=utc_now(), tau_record_sha256=tau_sha, n_todo=len(todo),
               products_bvse_sha256=sha256_file(pp) if pp.is_file() else None)
    manifest_add(run_dir, inv)
    write_sums(run_dir)
    if tmp.is_dir():
        for x in tmp.iterdir():
            x.unlink()
        tmp.rmdir()
    n_rows = len(read_jsonl(pp)) if pp.is_file() else 0
    print(f"산물 행 {n_rows} / {len(todo)} → {pp} (값은 파일에만 · 판독은 analyze_cathode_reactivity.py --bundle3c)")
    return 0


def status_main(run_dir):
    """진행만 — 파일 · 행 수 · 상태 셈 (에너지 · τ 값 없음)."""
    d = Path(run_dir)
    for nm in ("fetch", "classes", "refs", "tau", "products"):
        p = d / FILES[nm]
        if not p.exists():
            print(f"  {FILES[nm]:22s} 없음")
            continue
        if p.suffix == ".jsonl":
            rows = read_jsonl(p)
            cnt = {}
            for r in rows:
                cnt[r.get("status")] = cnt.get(r.get("status"), 0) + 1
            print(f"  {FILES[nm]:22s} 행 {len(rows)} · 상태 {cnt}")
        else:
            j = json.loads(p.read_text(encoding="utf-8"))
            extra = {"fetch": lambda: f"ok {j.get('ok')} · 항목 {len(j.get('items') or [])}",
                     "classes": lambda: f"셈 {j.get('product_class_counts')}",
                     "tau": lambda: f"G6 {j.get('g6', {}).get('ok')} · G3 {j.get('g3', {}).get('pass')} · 산물 단계 {j.get('ok_for_products')}"}
            print(f"  {FILES[nm]:22s} {extra.get(nm, lambda: '')()}")
    return 0


# ══════════════════════════════════ selftest ══════════════════════════════════
def _toy_klite(a=6.0):
    """가짜 토이 A — half-Heusler 꼴 KLiTe (Te 4a · K 4b · Li 4c) · 이 캠페인의 기준 물질 · 산물이 아니다 (탐침과 같은 꼴 · 작은 a)."""
    from pymatgen.core import Lattice, Structure
    return Structure(Lattice.cubic(a), ["Te"] * 4 + ["K"] * 4 + ["Li"] * 4,
                     [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0], [.5, .5, .5], [.5, 0, 0], [0, .5, 0], [0, 0, .5],
                      [.25, .25, .25], [.25, .75, .75], [.75, .25, .75], [.75, .75, .25]])


def _toy_k2lip(a=7.6):
    """가짜 토이 B — L2_1 꼴 K2LiP (P³⁻ 는 bvlain Li⁺ 표에 없다 · X 류 길)."""
    from pymatgen.core import Lattice, Structure
    fcc = [[0, 0, 0], [0, .5, .5], [.5, 0, .5], [.5, .5, 0]]
    sp, xyz = [], []
    for p in fcc:
        sp.append("P"); xyz.append(p)
    for p in fcc:
        sp.append("Li"); xyz.append([(c + .5) % 1 for c in p])
    for p in fcc:
        for s in (.25, .75):
            sp.append("K"); xyz.append([(c + s) % 1 for c in p])
    return Structure(Lattice.cubic(a), sp, xyz)


def _selftest_pure(chk):
    """bvlain · pymatgen 없이 도는 시험 (순수 함수 · 판정 · 순서 가드)."""
    ct = CARD.read_text(encoding="utf-8") if CARD.is_file() else ""
    chk(ct and not card_check(ct), f"[양성] 카드 본문에 설정 조각 {len(CARD_FRAGMENTS)} 개가 다 있다 (상수 = 카드)")
    chk(card_check(ct.replace("r_cut 10.0 Å", "r_cut 12.0 Å")) == ["r_cut 10.0 Å"],
        "[음성] 카드에서 r_cut 을 바꾸면 그 조각이 빠진 것으로 잡힌다")
    refs, rp = parse_card_refs(json.loads(ct)) if ct else ([], ["카드 없음"])
    want = [("Li3N", "F", "mp-aaaaadip", "P6/mmm", 4), ("Li6PS5Cl", "F", "mp-aaacebzk", "F-43m", 13), ("Li2S", "P", "mp-aaaaabsj", "Fm-3m", None),
            ("LiF", "P", "mp-aaaaabru", "Fm-3m", None), ("Li3PO4", "P", "mp-aaaaauhx", "Pmn2_1", None)]
    chk(not rp and [(r["name"], r["group"], r["mp_id"], r["spacegroup"], r["nsites_card"]) for r in refs] == want,
        f"[양성] 카드 G3 기준 물질 다섯 (무리 · mp-id · 공간군 · 카드가 적은 자리 수) — 첫 기준 물질 = Li3N ({rp})")
    if ct:
        bad = json.loads(ct)
        _g3_section(bad)["느린_무리_P"].pop("LiF")
        chk(bool(parse_card_refs(bad)[1]), "[음성] 기준 물질이 하나 빠진 카드는 문제로 잡힌다")
    # 실제 간격 (양 끝 포함) — 탐침 실측 0.1029 · r 0.09 이면 L ≥ 1.8 Å 에서 늘 ≤ 0.10
    chk(abs(actual_spacing(7.2, 0.10) - 0.10285714) < 1e-6 and grid_n(7.2, 0.10) == 71,
        "[양성] 실제 간격 = L/(N−1) · N = int(L // r) (탐침 7.2 Å · r 0.10 → 71 점 · 0.1029 Å)")
    sweep = [actual_spacing(1.8 + 0.001 * i, 0.09) for i in range(28200)]
    chk(max(sweep) <= 0.10 and spacing_ok([5.0, 7.3, 11.2])[0], "[양성] r = 0.09 · L 1.8–30 Å 모든 0.001 Å 에서 실제 간격 ≤ 0.10 Å")
    chk(not spacing_ok([5.0, 0.95, 6.0])[0] and actual_spacing(0.95, 0.09) > 0.10,
        "[음성] 축 0.95 Å 이면 실제 간격 0.106 > 0.10 → 거부 (G6)")
    # 초셀 덮음 — 직교 셀은 덮는다 · bvlain 의 c 축 근사가 모자라는 기울어진 셀을 잡는다
    cub = [[4.0, 0, 0], [0, 4.0, 0], [0, 0, 4.0]]
    cv = coverage(cub, 10.0)
    chk(cv["ok"] and cv["scale"] == [7, 7, 7] and abs(cv["coverage_A"][0] - 12.0) < 1e-9,
        "[양성] 입방 4 Å: bvlain 배수 7 · 중앙 셀 밖 덮음 3 × 4 = 12 ≥ 10 Å")
    al = math.radians(30.0)
    tri = [[5.0, 0.0, 0.0], [5.0 * math.cos(math.radians(90)), 5.0, 0.0],
           [0.0, 5.0 * math.cos(al), 5.0 * math.sin(al)]]          # α = ∠(b, c) = 30° · β = ∠(a, c) = 90° · bvlain 은 c 에 β 를 두 번
    tv = coverage(tri, 10.0)
    chk(not tv["ok"] and tv["coverage_A"][2] < 10.0, f"[음성] α 30° 셀: bvlain c 축 배수 {tv['scale'][2]} 가 모자라다 → 덮음 "
        f"{tv['coverage_A'][2]:.2f} < 10 Å (관용 셀로 바꿀 사유)")
    cg = {"niggli": (None, {"ok": True, "coverage_A": [11, 11, 11]}), "conventional": (None, {"ok": True})}
    cb = {"niggli": (None, {"ok": False, "coverage_A": [9.1, 11, 11]}), "conventional": (None, {"ok": True})}
    chk(rule_cell(cg) == ("niggli", None) and rule_cell(cb)[0] == "conventional" and "Niggli" in rule_cell(cb)[1],
        "[양성 · 음성] 셀 규칙: Niggli 가 덮으면 Niggli · 못 덮으면 표준 관용 셀 (바꾼 사유 기록)")
    # k 번째 이웃
    chk(kth_decision(6.5) == ("ok", 100) and kth_decision(math.inf) == ("ok", 100) and kth_decision(5.0) == ("retry", 200)
        and kth_decision(5.0, 6.2) == ("ok", 200) and kth_decision(5.0, 5.9) == ("U-run", "이웃 부족") and kth_decision(6.0) == ("ok", 100),
        "[양성 · 음성] k 번째 이웃: ≥ 6.0 → k 100 · < 6 → k 200 다시 · 그래도 < 6 → U-run '이웃 부족' (개정 1 의 5) · inf = 잘림 없음")
    # G3 · τ
    R5 = [{"name": n, "group": g} for n, g in (("a", "F"), ("b", "F"), ("c", "P"), ("d", "P"), ("e", "P"))]
    g = g3_tau(R5, {"a": 0.30, "b": 0.40, "c": 0.60, "d": 0.75, "e": 0.62})
    chk(g["pass"] and g["tau"] == "0.50" and g["s"] == "0.05" and g["tau_minus"] == "0.45" and g["tau_plus"] == "0.55",
        "[양성] G3: max_F 0.40 · min_P 0.60 → 간격 0.20 ≥ 0.10 · τ 0.50 · s 0.05 · τ± 0.45 / 0.55")
    g_tie = g3_tau(R5, {"a": 0.4123, "b": 0.5176, "c": 0.6324, "d": 1.0, "e": 0.9})
    chk(g_tie["pass"] and g_tie["tau"] == "0.58" and g_tie["s"] == "0.0287",
        "[양성] 반값 0.575 → 0.58 (반올림 위로 · Decimal) · s = 0.1148 / 4 = 0.0287 (반올림 안 함)")
    g_edge = g3_tau(R5, {"a": 0.30, "b": 0.40, "c": 0.50, "d": 0.75, "e": 0.62})
    chk(g_edge["pass"] and g_edge["tau"] == "0.45", "[양성] 간격 정확히 0.10 은 통과 (≤ 를 지킨다)")
    chk(not g3_tau(R5, {"a": 0.30, "b": 0.41, "c": 0.50, "d": 0.75, "e": 0.62})["pass"],
        "[음성] 간격 0.09 < 0.10 → G3 불통과 (개정 1 의 4 — 옛 0.05 가 아니다)")
    chk(not g3_tau(R5, {"a": 0.30, "b": math.inf, "c": 0.60, "d": 0.75, "e": 0.62})["pass"]
        and not g3_tau(R5, {"a": 0.30, "b": 0.40, "c": None, "d": 0.75, "e": 0.62})["pass"]
        and not g3_tau(R5, {"a": 0.30, "b": 0.40, "c": math.inf, "d": 0.75, "e": 0.62})["pass"],
        "[음성] 하나라도 inf (encut 안에서 안 이어짐 · F 든 P 든) · 모름이면 G3 불통과 (다섯 모두 유한)")
    chk(g3_tau(R5, {"a": 0.30, "b": 0.40, "c": 0.73, "d": 0.75, "e": 0.80})["tau"] == "0.57",
        "[양성] 반값 0.565 → 0.57 (반올림 위로 — 짝수 쪽 0.56 이 아니다)")
    t = g["tau"]
    chk(classify_cn(0.50, t) == "C" and classify_cn(0.5001, t) == "N" and classify_cn("inf", t) == "N" and classify_cn(0.40, g["tau_minus"]) == "C"
        and classify_cn(0.60, g["tau_plus"]) == "N",
        "[양성] ⑩: E_3D ≤ τ → C (같으면 C) · 넘으면 N · inf → N · F 의 최대는 τ− 에서도 C · P 의 최소는 τ+ 에서도 N")
    try:
        classify_cn(None, t)
        nc = False
    except ValueError:
        nc = True
    chk(nc, "[음성] E_3D 모름 (U-run) 을 C/N 으로 분류하지 않는다 (ValueError)")
    # 류 순서 (⑤ → ⑧ · 앞 칸이 이긴다)
    chk(structure_class("U-struct: 공간군", False, None, "x")[0] == "U-struct" and structure_class("ok", False, {"Li": 1, "P": -3}, None)[0] == "U-disorder"
        and structure_class("ok", True, None, "BVAnalyzer 실패")[0] == "U-oxi" and structure_class("ok", True, {"Li": 1, "P": -3}, None)[0] == "X"
        and structure_class("ok", True, {"Li": 1, "S": -2}, None)[0] == "MAP",
        "[양성 · 음성] 류 ⑤ → ⑧: 기록과 다른 구조 = U-struct (부분 점유여도) · 부분 점유 = U-disorder (P³⁻ 여도) · 산화수 실패 = U-oxi · P³⁻ = X · S²⁻ = 지도")
    chk(anions_outside({"Li": 1, "P": -3}) == [("P", -3)] and anions_outside({"Li": 1, "S": -1}) == [("S", -1)]
        and anions_outside({"Li": 1, "O": -1}) == [("O", -1)] and anions_outside({"Li": 1, "N": -3, "P": 5}) == []
        and anions_outside({"Li": 1, "Sb": -3}) == [("Sb", -3)] and anions_outside({"Li": 1, "H": -1}) == [("H", -1)],
        "[양성 · 음성] X 판정: P³⁻ · Sb³⁻ · H⁻ · 다황화 S⁻ · 과산화 O⁻ 는 표 밖 · N³⁻ (P⁵⁺ 는 양이온) 는 표 안")
    chk(oxi_decide(["Li", "Li", "S"], [1, 1, -2], {"Li": 1.0, "S": -2.0}) == ({"Li": 1, "S": -2}, None)
        and oxi_decide(["Li", "Fe", "Fe", "O"], [1, 2, 3, -2], {"Li": 1, "Fe": 2.5, "O": -2})[0] is None
        and oxi_decide(["Li", "Fe", "Fe", "O"], [1, 2, 3, -2], {"Li": 1, "Fe": 2, "O": -2})[0] is None
        and oxi_decide(["Li", "Fe", "Fe", "O"], [1, 2, 3, -2], {"Li": 1, "Fe": 3, "O": -2})[0] is None
        and oxi_decide(["Li", "S"], [2, -2], {"Li": 2, "S": -2})[0] is None
        and oxi_decide(["Li", "Li", "S"], [1, 1, -2], {"Li": 1.0, "S": -1.0})[0] is None
        and oxi_decide(["Li", "Li", "S"], [1, 1, -2], None)[0] is None,
        "[양성 · 음성] 산화수 규칙: 원자가 둘 이상인 원소 · Li ≠ +1 · 두 판정 불일치 · 추정 없음 → U-oxi")
    # 메모리 가드
    chk(mem_decision(10e9, 64e9, 40e9)[0] == "ok" and mem_decision(10e9, 64e9, 8e9)[0] == "stop" and mem_decision(60e9, 64e9, 63e9)[0] == "U-run"
        and mem_decision(1, None, None)[0] == "stop",
        "[양성 · 음성] 메모리: 어림 ≤ 남은 것 → 돈다 · 남은 것 부족 → 기록 없이 멈춤 · 어림 > 총량 90 % → U-run (메모리 한계)")
    # τ 기록 전 산물 행 버리기
    rows = [{"key": "a", "tau_record_sha256": "T", "started_utc": "2026-12-02T00:00:01.000000Z", "runner_sha256": "R", "seal_sha256": "S"},
            {"key": "b", "tau_record_sha256": "T", "started_utc": "2026-12-01T23:59:59.000000Z", "runner_sha256": "R", "seal_sha256": "S"},
            {"key": "c", "tau_record_sha256": "OLD", "started_utc": "2026-12-02T00:00:02.000000Z", "runner_sha256": "R", "seal_sha256": "S"},
            {"key": "d", "tau_record_sha256": "T", "started_utc": "2026-12-02T00:00:03.000000Z", "runner_sha256": "R2", "seal_sha256": "S"}]
    k_, d_ = stale_product_rows(rows, "T", "2026-12-02T00:00:00.000000Z", "R", "S")
    chk([r["key"] for r in k_] == ["a"] and [r["key"] for r in d_] == ["b", "c", "d"],
        "[음성] τ 기록 전에 시작한 행 · 다른 τ 해시 · 다른 러너로 돈 산물 행은 버린다 (카드 §3b 순서_봉인 · §6)")
    # ── 덧붙임 2 — G6 두 셀 대조 '해당 없음' (refs_judge · 순수) ──
    def rrow(ref, purpose, status="ok", e3=0.3, rule="niggli", cov_ok=True):
        return {"ref": ref, "purpose": purpose, "status": status, "rule_cell": rule,
                "cell": purpose if purpose != "determinism" else rule, "coverage": {"ok": cov_ok, "coverage_A": [11.0] * 3 if cov_ok else [9.4] * 3},
                "barriers": {"E_1D": e3, "E_2D": e3, "E_3D": e3} if status == "ok" else None, "map_sha256": "m", "why": None if status == "ok" else "x"}
    E5 = {"a": 0.30, "b": 0.40, "c": 0.60, "d": 0.75, "e": 0.62}

    def rows5(na=(), conv_bad=(), diff=None, odd=None):
        out = []
        for n in "abcde":
            rule = "conventional" if n in na else "niggli"
            out.append(rrow(n, "niggli", status="G6-coverage" if n in na else "ok", e3=E5[n], rule=rule, cov_ok=n not in na))
            ce = E5[n] + (diff[1] if diff and diff[0] == n else 0.0)
            out.append(rrow(n, "conventional", status="G6-coverage" if n in conv_bad else "ok", e3=ce, rule=rule, cov_ok=n not in conv_bad))
        out.append(rrow("a", "determinism", e3=E5["a"], rule="conventional" if "a" in na else "niggli"))
        if odd:
            odd(out)
        return out
    jn, _ = refs_judge(R5, rows5(na=("c",)))
    cs = jn["g6"]["cell_check_summary"]
    chk(jn["g6"]["ok"] and jn["g6"]["cell_check"]["c"]["applicable"] is False and "§3b 관용" in jn["g6"]["cell_check"]["c"]["n_a_why"]
        and cs["n_a"] == ["c"] and cs["n_applicable"] == 4 and "5 중 4" in cs["limit"] and jn["g3"]["pass"] and jn["ok_for_products"],
        "[양성] 덧붙임 2: Niggli 셀이 덮음 실패 (G6-coverage · 규칙 셀 관용) 인 기준 물질은 두 셀 대조 '해당 없음' · 관용 셀 실행으로 G3 · τ · 한계 '5 중 4'")
    jd, _ = refs_judge(R5, rows5(na=("c",), diff=("b", 0.03)))
    chk(not jd["g6"]["ok"] and jd["g6"]["cell_check"]["b"]["ok"] is False and any("셀 규칙이 모자라다" in x for x in jd["g6"]["problems"])
        and not any("0.03" in x for x in jd["g6"]["problems"]) and not jd["ok_for_products"],
        "[음성] 대조할 수 있는 쌍이 |ΔE_3D| 0.03 > 0.02 로 갈리면 다른 물질이 해당 없음이어도 멈춘다 (문제 문장에 E 값 없음)")
    j0, _ = refs_judge(R5, rows5(na=tuple("abcde")))
    chk(not j0["g6"]["ok"] and any("하나도 없다" in x for x in j0["g6"]["problems"]) and j0["g6"]["cell_check_summary"]["n_applicable"] == 0,
        "[음성] 두 셀로 대조할 수 있는 기준 물질이 0 이면 멈춘다 (덧붙임 2)")
    jh, _ = refs_judge(R5, rows5(na=("c",), conv_bad=("c",)))
    chk(not jh["g6"]["ok"] and any("실제로 쓴 셀" in x for x in jh["g6"]["problems"]),
        "[음성] 해당 없음이 실제로 쓴 셀 (관용) 의 덮음 실패를 가리지 않는다 — 두 셀 다 못 덮으면 멈춘다")

    def tamper_cov(rows):
        for r in rows:
            if r["ref"] == "c" and r["purpose"] == "conventional":
                r["coverage"]["ok"] = False
    jt, _ = refs_judge(R5, rows5(na=("c",), odd=tamper_cov))

    def rule_niggli(rows):
        for r in rows:
            if r["ref"] == "c":
                r["rule_cell"] = "niggli"
    jr, _ = refs_judge(R5, rows5(na=("c",), odd=rule_niggli))

    def cov_true(rows):
        for r in rows:
            if r["ref"] == "c" and r["purpose"] == "niggli":
                r["coverage"]["ok"] = True
    jc, _ = refs_judge(R5, rows5(na=("c",), odd=cov_true))

    def rule_mix(rows):
        for r in rows:
            if r["ref"] == "d" and r["purpose"] == "conventional":
                r["rule_cell"] = "conventional"
    jm, _ = refs_judge(R5, rows5(odd=rule_mix))

    def rule_conv_ok(rows):
        for r in rows:
            if r["ref"] == "e":
                r["rule_cell"] = "conventional"
    jo, _ = refs_judge(R5, rows5(odd=rule_conv_ok))
    chk(not jo["g6"]["ok"] and any("서로 안 맞다" in x for x in jo["g6"]["problems"]),
        "[음성] Niggli 셀이 덮고 두 셀 다 정상인데 규칙 셀이 관용으로 적혀 있으면 (§3b 와 다름) 멈춘다")
    chk(not jt["g6"]["ok"] and not jr["g6"]["ok"] and not jc["g6"]["ok"] and not jm["g6"]["ok"],
        "[음성] 해당 없음은 기록이 맞을 때만: 관용 행 status ok 인데 덮음 거짓 · Niggli 덮음 실패인데 규칙 셀 Niggli · Niggli status G6-coverage 인데 덮음 참 · "
        "두 행의 규칙 셀이 다름 → 멈춘다")
    # 원장 · lock
    with tempfile.TemporaryDirectory() as td:
        lp = Path(td) / "dec.json"
        dec_ok = {"id": DECISION, "decision_state": "active", "card": CARD_REL, "ratification": {LEDGER_SEAL_FIELD: "ab" * 32}}
        write_json(lp, {"decisions": [dec_ok]})
        a1 = ledger_check("ab" * 32, lp)
        a2 = ledger_check("cd" * 32, lp)
        write_json(lp, {"decisions": [{**dec_ok, "decision_state": "proposed"}]})
        a3 = ledger_check("ab" * 32, lp)
        write_json(lp, {"decisions": [{**dec_ok, "ratification": {LEDGER_SEAL_FIELD: "00" * 32, "old": {"seal": "ab" * 32}}}]})
        a4 = ledger_check("ab" * 32, lp)
        chk(a1[0] and not a2[0] and not a3[0] and not a4[0],
            "[양성 · 음성] 원장: ratification.prereg_seal_final_sha256 = 봉인 sha256 이어야 (덧붙임 1 의 7) · 다른 칸에만 있거나 · 결정이 active 가 아니면 거부")
        lk = Path(td) / "lock.txt"
        lk.write_text("x==1\n")
        ok1, r1 = lock_check("x==1\n", lk)
        chk(not ok1 and "lock 파일" in (r1["why"] or ""), "[음성] lock 파일 해시가 카드와 다르면 거부")
        if (ROOT / LOCK_REL).is_file():
            ok2, r2 = lock_check((ROOT / LOCK_REL).read_text(encoding="utf-8"))
            ok3, r3 = lock_check((ROOT / LOCK_REL).read_text(encoding="utf-8") + "extra==0\n")
            chk((ok2 or not platform.python_version().startswith("3.13.")) and not ok3 and "pip freeze" in (r3["why"] or ""),
                "[양성 · 음성] pip freeze = lock 이면 통과 (3.13) · 패키지 하나 더 있으면 거부")


def _selftest_bvlain(chk):
    """pymatgen · bvlain 이 있는 lock venv 에서 — 토이 구조만 (실제 물질 · 산물 아님)."""
    try:
        import bvlain  # noqa: F401
        from pymatgen.core import Lattice, Structure
    except ImportError:
        chk(False, "[전제] bvlain · pymatgen 이 이 해석기에 없다 — lock venv 에서 돌린다 (안 돈 것은 통과가 아니다)")
        return
    bv_ok, bv = bvlain_files_check()
    chk(bv_ok, f"[양성] 설치된 bvlain 판 · 파일 해시 = 카드 개정 1 의 2 ({bv.get('why')})")
    chk(bvlain_li_anions() == sorted(LI_ANIONS), "[양성] bvlain cation.pkl Li⁺ 줄 음이온 = 카드 표 (N O F S Cl Se Br Te I · P³⁻ 없음)")
    with tempfile.TemporaryDirectory() as td:
        cp = Path(td) / "bv"
        import shutil
        shutil.copytree(bvlain_dir(), cp, ignore=shutil.ignore_patterns("__pycache__"))
        (cp / "potentials.py").write_text((cp / "potentials.py").read_text() + "\n# tampered\n")
        chk(not bvlain_files_check(cp)[0], "[음성] bvlain 파일 하나 (potentials.py) 를 바꾸면 거부")
    A = _toy_klite()
    oxiA, whyA = oxi_rule(A)
    chk(oxiA == {"Li": 1, "K": 1, "Te": -2} and structure_class("ok", A.is_ordered, oxiA, whyA)[0] == "MAP",
        f"[양성] 토이 KLiTe: BVAnalyzer (O- 만 금지) = 첫 추정 → 지도 ({oxiA} · {whyA})")
    B = _toy_k2lip()
    oxiB, whyB = oxi_rule(B)
    oxiBd, whyBd = oxi_rule(B, forbidden=("O-", "P3-"))
    chk(oxiB == {"Li": 1, "K": 1, "P": -3} and structure_class("ok", True, oxiB, whyB)[0] == "X"
        and oxiBd is None and structure_class("ok", True, oxiBd, whyBd)[0] == "U-oxi",
        f"[양성 · 음성] 토이 K2LiP: P3- 허용 → X 류 (지도 안 그림) · bvlain 기본 금지 (O- · P3-) 이면 U-oxi 길 ({whyBd})")
    D = A.copy()
    D.replace_species({"K": {"K": 0.5, "Na": 0.5}})
    chk(not D.is_ordered and structure_class("ok", D.is_ordered, None, "x")[0] == "U-disorder",
        "[음성] 부분 점유 토이 → U-disorder (지도 안 그림)")
    with tempfile.TemporaryDirectory() as td:
        Ap = A.get_primitive_structure()
        r1 = run_structure(Ap, oxiA, "rule", Path(td) / "t")
        r2 = run_structure(Ap, oxiA, "rule", Path(td) / "t")
        chk(r1["status"] == "ok" and r1["cell"] == "niggli" and max(r1["spacing_A"]) <= 0.10 and r1["framework_has_Li"] is False
            and r1["scale_used"] == r1["coverage"]["scale"] and e_in(r1["kth_min_A"]) >= 6.0 and r1["k"] == 100
            and set(r1["barriers"]) == {"E_1D", "E_2D", "E_3D"} and r1.get("oxidation_states") == oxiA,
            f"[양성] 토이 bvlain 실행 (자식 프로세스): 규칙 셀 Niggli · 실제 간격 ≤ 0.10 · 골격 Li 0 · bvlain 초셀 = 덮음 계산 · "
            f"k 번째 이웃 ≥ 6 Å · k 100 ({r1['status']} · {r1.get('why')})")
        chk(r2["barriers"] == r1["barriers"] and r2["map_sha256"] == r1["map_sha256"], "[양성] 결정론: 같은 토이 두 번 → 장벽 · 지도 sha256 같음")
        # 자식에 k 5 를 주면 k 번째 이웃이 짧다 — 잡는 길 (설정은 바꾸지 않는다 · 자식 직접 호출)
        dA = Ap.copy()
        dA.add_oxidation_state_by_element(oxiA)
        o5 = spawn_child({"structure": dA.as_dict(), "k": 5, "settings": SETTINGS}, Path(td) / "t5")
        chk(o5["status"] == "kth_short" and e_in(o5["kth_min_A"]) < 6.0 and "barriers" not in o5,
            "[음성] k 번째 이웃 거리 < 6 Å 를 잡아 지도를 쓰지 않는다 (k 5 자식 · 퍼콜레이션 안 함)")
        dB = B.copy()
        dB.add_oxidation_state_by_element(oxiB)
        oB = spawn_child({"structure": dB.as_dict(), "k": 100, "settings": SETTINGS}, Path(td) / "tB")
        chk(oB["status"] == "error" and any("Oops" in ln for ln in oB["bvlain_stdout"]),
            "[음성] P³⁻ 를 그대로 bvlain 에 넣으면 KeyError — bvlain 이 stdout 에 쓰는 오류 줄을 잡아 기록한다 (U-run 길)")


def _selftest_bvlain_memstop(chk):
    """남은 메모리 부족 → StopRun (기록 없이)."""
    try:
        import bvlain  # noqa: F401
    except ImportError:
        return
    A = _toy_klite().get_primitive_structure()
    try:
        run_structure(A, {"Li": 1, "K": 1, "Te": -2}, "rule", tempfile.mkdtemp(), runner=lambda s, d: {"status": "ok"}, mem=(64e9, 1e3))
        stopped = False
    except StopRun:
        stopped = True
    chk(stopped, "[음성] 남은 메모리 < 어림 → StopRun (기록 없이 멈춘다 · 다시 돌리면 이어 간다)")
    calls = []

    def fake(spec, d):
        calls.append(spec["k"])
        return {"status": "kth_short", "kth_min_A": 5.5 if spec["k"] == 100 else 5.9, "k": spec["k"]}
    r = run_structure(A, {"Li": 1, "K": 1, "Te": -2}, "rule", tempfile.mkdtemp(), runner=fake, mem=(64e9, 60e9))
    chk(calls == [100, 200] and r["status"] == "U-run" and "이웃 부족" in r["why"],
        "[음성] k 100 짧음 → k 200 다시 → 그래도 짧음 → U-run '이웃 부족' (자식 두 번 · 다른 대체 없음)")
    calls.clear()

    def fake2(spec, d):
        calls.append(spec["k"])
        if spec["k"] == 100:
            return {"status": "kth_short", "kth_min_A": 5.5, "k": 100}
        return {"status": "ok", "k": 200, "kth_min_A": 6.4, "scale_used": coverage(A.get_reduced_structure("niggli").lattice.matrix.tolist(), 10.0)["scale"],
                "barriers": {"E_1D": 0.1, "E_2D": 0.1, "E_3D": 0.1}, "map_sha256": "m", "spacing_A": [0.09] * 3}
    r = run_structure(A, {"Li": 1, "K": 1, "Te": -2}, "rule", tempfile.mkdtemp(), runner=fake2, mem=(64e9, 60e9))
    chk(calls == [100, 200] and r["status"] == "ok" and r["k"] == 200, "[양성] k 100 짧음 → k 200 에서 ≥ 6 Å → 그 실행을 쓴다 (k 200 기록)")
    from pymatgen.core import Lattice, Structure
    obl = Structure(Lattice.from_parameters(4.0, 5.0, 5.0, 70.0, 90.0, 90.0), ["Te", "K", "Li"], [[0, 0, 0], [.5, .5, .5], [.5, 0, 0]])
    calls.clear()

    def fake3(spec, d):
        calls.append(spec["k"])
        return {"status": "ok", "k": spec["k"], "kth_min_A": "inf", "scale_used": [1, 1, 1], "barriers": {"E_1D": 0.1, "E_2D": 0.1, "E_3D": 0.1},
                "map_sha256": "m", "spacing_A": [0.09] * 3}
    rn = run_structure(obl, {"Li": 1, "K": 1, "Te": -2}, "niggli", tempfile.mkdtemp(), runner=fake3, mem=(64e9, 60e9))
    chk(rn["status"] == "G6-coverage" and not calls and not rn["coverage"]["ok"],
        "[음성] 셀이 r_cut 을 못 덮으면 (Niggli 4 · 5 · 5 Å · α 110° — bvlain 배수 근사가 b · c 에서 9.4 Å) 실행하지 않고 G6-coverage (자식 안 띄움)")
    rr_ = run_structure(obl, {"Li": 1, "K": 1, "Te": -2}, "rule", tempfile.mkdtemp(), runner=fake3, mem=(64e9, 60e9))
    chk(rr_["cell"] == "conventional" and "Niggli" in str(rr_["cell_switch_why"]) and rr_["status"] == "G6-scale" and "초셀 배수" in rr_["why"],
        "[음성 · 양성] 규칙 셀: Niggli 가 못 덮으면 표준 관용 셀로 바꾸고 사유를 적는다 · 자식이 쓴 초셀 배수가 덮음 계산과 다르면 G6-scale")


def _e2e_world(td, e3d_by_key, ledger_hash=True, tamper=None):
    """가짜 실행 폴더 (토이 구조 · 가짜 봉인 · 가짜 원장) — 단계 흐름 시험용. 돌려주는 것: (run_dir, seal_path, seal_sha, ledger, kw)."""
    td = Path(td)
    run = td / "run"
    (run / "structures").mkdir(parents=True)
    toys = {}
    names = [("tF1", "F", 6.0), ("tF2", "F", 6.2), ("tP1", "P", 6.4), ("tP2", "P", 5.6), ("tP3", "P", 6.8)]
    items = []
    for n, g, a in names:
        toys[n] = _toy_klite(a).get_primitive_structure()
    toys["pA"] = _toy_klite(7.0).get_primitive_structure()
    toys["pX"] = _toy_k2lip()
    toys["rsA"] = _toy_klite(7.2).get_primitive_structure()
    for key, st in toys.items():
        raw = json.dumps(st.as_dict(), sort_keys=True).encode("utf-8")
        (run / "structures" / f"{key}.json").write_bytes(raw)
        roles = ["ref"] if key.startswith("t") else (["halide_rocksalt"] if key.startswith("rs") else ["product"])
        if key == "tP1":
            roles = ["ref", "product"]
        items.append({"key": key, "formula": st.composition.reduced_formula, "roles": roles, "verdict": "ok", "why": [],
                      "files": {"json": f"structures/{key}.json", "json_sha256": sha256_bytes(raw)}})
    fl = {"schema": "cascade_bundle3c_fetch/v1", "ok": True, "same_mp_version": True, "items": items}
    if tamper == "fetch_fail":
        fl["ok"] = False
    write_json(run / FILES["fetch"], fl)
    card_text = CARD.read_text(encoding="utf-8")
    seal = {"schema": "cascade_bundle3c_prereg_seal/v1", "stage": "final", "card": {"path": CARD_REL, "sha256": sha256_bytes(card_text.encode("utf-8"))},
            "settings": SETTINGS, "lock": {"path": LOCK_REL, "sha256": LOCK_SHA256, "python": PYTHON_LOCK},
            "bvlain": {"version": BVLAIN_VERSION, "wheel": WHEEL, "files_sha256": BVLAIN_FILES},
            "class_rules": {"li_plus_anions": [list(x) for x in LI_ANIONS]}, "tools_sha256": {SELF_REL: "SELF"},
            "refs": [{"name": n, "group": g, "key": n} for n, g, _ in names],
            "products": {"KLiTe": {"pre_class": "needs_structure", "item_key": "pA"}, "K2LiP": {"pre_class": "needs_structure", "item_key": "pX"},
                         "Ag": {"pre_class": "M", "pre_basis": "원소 금속"}},
            "halide_rocksalt": {"toyHal": {"key": "rsA"}}, "fetch_log": {"sha256": sha256_file(run / FILES["fetch"])},
            "gate_pass": {"sha256": "g" * 64}, "addenda": [{"path": rel, "sha256": sha256_file(ROOT / rel)} for rel in ADDENDA_REL]}
    if tamper == "settings":
        seal["settings"] = {**SETTINGS, "k": 50}
    if tamper == "addendum":
        seal["addenda"][1]["sha256"] = "0" * 64
    if tamper == "addendum_missing":
        seal.pop("addenda")
    sp = td / "seal.json"
    write_json(sp, seal)
    ss = sha256_file(sp)
    lp = td / "dec.json"
    write_json(lp, {"decisions": [{"id": DECISION, "decision_state": "active", "card": CARD_REL,
                                   "ratification": {LEDGER_SEAL_FIELD: ss if ledger_hash else "0" * 64}}]})
    lock_txt = (ROOT / LOCK_REL).read_text(encoding="utf-8")

    def fake_runner(spec, d):
        key = spec.get("_key")
        return {"status": "ok", "k": spec["k"], "kth_min_A": "inf", "scale_used": spec["_scale"], "map_sha256": "m-" + str(spec["_key"]),
                "barriers": {"E_1D": 0.1, "E_2D": 0.1, "E_3D": e3d_by_key.get(key, 0.3)}, "spacing_A": [0.09] * 3,
                "bvlain_stdout": [], "warnings": [], "wall_s": 0.0, "peak_rss_MB": 1.0, "framework_has_Li": False}
    kw = {"ledger_path": lp, "freeze_text": lock_txt, "run_selftest": False, "self_sha": "SELF"}
    return run, sp, ss, kw, fake_runner, toys


def _selftest_e2e(chk):
    """단계 흐름 (가짜 실행 함수 · 토이 구조 · bvlain 없이) — classify → refs → τ → products · 순서 · 해시 가드 · 행 버리기."""
    try:
        from pymatgen.core import Structure  # noqa: F401
    except ImportError:
        chk(False, "[전제] pymatgen 이 없다 — lock venv 에서 돌린다")
        return
    if not platform.python_version().startswith("3.13."):
        chk(False, "[전제] e2e 는 lock 판 Python 3.13 에서만 (lock_check 가 막는다)")
        return
    E = {"tF1": 0.30, "tF2": 0.40, "tP1": 0.62, "tP2": 0.75, "tP3": 0.60, "pA": 0.45, "rsA": 0.9}
    real_bv = globals()["bvlain_files_check"]
    globals()["bvlain_files_check"] = lambda pkg_dir=None, version=None: (True, {"why": None, "version": BVLAIN_VERSION})
    real_tab = globals()["bvlain_li_anions"]
    globals()["bvlain_li_anions"] = lambda pkg_dir=None: sorted(LI_ANIONS)
    try:
        with tempfile.TemporaryDirectory() as td:
            run, sp, ss, kw, fr, toys = _e2e_world(td, E)
            key_of = {}

            def runner(spec, d):
                from pymatgen.core import Structure as S_
                st = S_.from_dict(spec["structure"])
                kk = None
                for k_, t_ in toys.items():
                    if abs(st.volume - t_.volume) < 1e-6 or abs(st.volume / len(st) - t_.volume / len(t_)) < 1e-6:
                        kk = k_
                        break
                spec = {**spec, "_key": kk, "_scale": coverage(st.lattice.matrix.tolist(), 10.0)["scale"]}
                key_of[kk] = key_of.get(kk, 0) + 1
                return fr(spec, d)
            try:
                products_main(run, sp, ss, "0" * 64, runner=runner, mem=(64e9, 60e9), **kw)
                pre_tau = False
            except Refuse as ex:
                pre_tau = "tau_record" in str(ex) or "classes" in str(ex)
            chk(pre_tau, "[음성] τ 기록 없이 산물 단계 → 거부")
            try:
                refs_main(run, sp, ss, runner=runner, mem=(64e9, 60e9), **kw)
                pre_cls = False
            except Refuse as ex:
                pre_cls = "classes.json" in str(ex)
            chk(pre_cls, "[음성] 류 (classes.json) 없이 기준 물질 단계 → 거부 (류는 지도 전에 정해 해시)")
            rc0 = classify_main(run, sp, ss, **kw)
            cl = json.loads((run / FILES["classes"]).read_text(encoding="utf-8"))
            chk(rc0 == 0 and cl["products"]["KLiTe"]["class"] == "MAP" and cl["products"]["K2LiP"]["class"] == "X"
                and cl["products"]["Ag"]["class"] == "M" and cl["items"]["pX"]["anions_outside_table"] == [["P", -3]],
                "[양성] classify: 토이 KLiTe = 지도 · 토이 K2LiP = X (P³⁻) · 봉인의 ①–④ (Ag = M) 그대로 → classes.json")
            try:
                classify_main(run, sp, ss, **kw)
                again = False
            except Refuse:
                again = True
            chk(again, "[음성] classify 두 번 → 거부 (류는 한 번)")
            (run / FILES["products"]).write_text("", encoding="utf-8")
            try:
                refs_main(run, sp, ss, runner=runner, mem=(64e9, 60e9), **kw)
                prod_first = False
            except Refuse as ex:
                prod_first = "products_bvse.jsonl" in str(ex)
            (run / FILES["products"]).unlink()
            chk(prod_first and not (run / FILES["tau"]).exists(), "[음성] products_bvse.jsonl 이 있으면 (τ 가 없어도) 기준 물질 단계를 돌리지 않는다")
            rc1 = refs_main(run, sp, ss, runner=runner, mem=(64e9, 60e9), **kw)
            tau = json.loads((run / FILES["tau"]).read_text(encoding="utf-8"))
            refrows = read_jsonl(run / FILES["refs"])
            chk(rc1 == 0 and tau["ok_for_products"] and tau["g3"]["tau"] == "0.50" and len(refrows) == 11
                and sum(1 for r in refrows if r["purpose"] == "determinism") == 1 and tau["g6"]["determinism"]["same"]
                and tau["classes_sha256"] == sha256_file(run / FILES["classes"]) and tau["gate_pass_sha256"] == "g" * 64,
                f"[양성] refs: 다섯 × 두 셀 + 첫 기준 물질 한 번 더 = 11 행 · G6 · G3 통과 · τ 0.50 · τ 기록이 classes · 문 통과 목록 해시를 묶는다 ({rc1})")
            cc = tau["g6"]["cell_check"]
            chk(cc["tP2"]["applicable"] is False and cc["tF1"]["applicable"] is True and tau["g6"]["cell_check_summary"]["n_a"] == ["tP2"]
                and "5 중 4" in tau["g6"]["cell_check_summary"]["limit"]
                and [r["status"] for r in refrows if r["ref"] == "tP2" and r["purpose"] == "niggli"] == ["G6-coverage"]
                and [r["rule_cell"] for r in refrows if r["ref"] == "tP2"] == ["conventional", "conventional"] and key_of.get("tP2") == 1,
                "[양성] 덧붙임 2 (refs 흐름): Niggli 셀이 못 덮는 토이 (fcc 원시 · a 5.6 Å · 덮음 9.70) 는 Niggli 를 안 돌리고 G6-coverage 행 · 규칙 셀 관용 · "
                "두 셀 대조 해당 없음 · 나머지 넷 대조 통과 · 한계 '5 중 4'")
            try:
                archive_main(run, "attempt1_ok_tau")
                arc_ok = False
            except Refuse as ex:
                arc_ok = "G6 불통과" in str(ex)
            chk(arc_ok and not (run / "attempt1_ok_tau").exists(), "[음성] 산물 단계를 연 τ (G6 · G3 통과) 는 보관 · 다시 하지 않는다")
            ts = sha256_file(run / FILES["tau"])
            try:
                refs_main(run, sp, ss, runner=runner, mem=(64e9, 60e9), **kw)
                twice = False
            except Refuse:
                twice = True
            chk(twice, "[음성] τ 기록이 있으면 기준 물질 단계를 다시 돌리지 않는다 (τ 한 번)")
            try:
                products_main(run, sp, ss, "f" * 64, runner=runner, mem=(64e9, 60e9), **kw)
                badtau = False
            except Refuse as ex:
                badtau = "τ 기록 sha256" in str(ex)
            chk(badtau, "[음성] 산물 단계에 다른 τ 해시 → 거부")
            stale = {"kind": "product", "key": "pA", "status": "ok", "tau_record_sha256": ts, "started_utc": "2000-01-01T00:00:00.000000Z",
                     "runner_sha256": "SELF", "seal_sha256": ss}
            append_jsonl(run / FILES["products"], stale)
            rc2 = products_main(run, sp, ss, ts, runner=runner, mem=(64e9, 60e9), **kw)
            prows = read_jsonl(run / FILES["products"])
            dropped = list(run.glob("products_bvse_dropped_*.jsonl"))
            byk = {r["key"]: r for r in prows}
            chk(rc2 == 0 and set(byk) == {"pA", "rsA", "tP1"} and byk["tP1"]["source"].startswith("refs_bvse") and byk["pA"]["source"] == "run"
                and byk["pA"]["started_utc"] >= tau["created_utc"] and len(dropped) == 1 and "pX" not in byk,
                "[양성 · 음성] products: τ 기록 전 행 (2000 년) 은 버리고 다시 돈다 · 기준 물질 겸 산물 (tP1) 은 기준 물질 실행 그대로 · "
                "X 류 (pX) 는 지도 안 그림 · 할라이드 암염 판 (rsA) 은 돈다")
            n_before = sum(key_of.values())
            products_main(run, sp, ss, ts, runner=runner, mem=(64e9, 60e9), **kw)
            chk(sum(key_of.values()) == n_before, "[양성] products 다시 → 끝난 산물은 건너뛴다 (이어 돌리기)")
            sums = (run / FILES["sums"]).read_text(encoding="utf-8")
            chk("tau_record.json" in sums and "classes.json" in sums and "products_bvse.jsonl" in sums and "_tmp" not in sums,
                "[양성] SHA256SUMS 가 단계마다 다시 쓰인다 (τ · classes · products 포함 · _tmp 제외)")
            try:
                archive_main(run, "attempt1_after_products")
                arc_p = False
            except Refuse as ex:
                arc_p = "products_bvse.jsonl" in str(ex)
            chk(arc_p, "[음성] 산물 단계가 돈 뒤에는 보관 · 다시 하지 않는다")
        for tamper, word in (("settings", "설정"), ("fetch_fail", "fetch_log"), ("addendum", "덧붙임"), ("addendum_missing", "덧붙임")):
            with tempfile.TemporaryDirectory() as td:
                run, sp, ss, kw, fr, toys = _e2e_world(td, E, tamper=tamper)
                try:
                    classify_main(run, sp, ss, **kw)
                    ok_ = False
                except Refuse as ex:
                    ok_ = word in str(ex)
                chk(ok_, f"[음성] {word} 이 봉인 · 통과와 다르면 시작 거부")
        with tempfile.TemporaryDirectory() as td:
            run, sp, ss, kw, fr, toys = _e2e_world(td, E, ledger_hash=False)
            try:
                classify_main(run, sp, ss, **kw)
                ok_ = False
            except Refuse as ex:
                ok_ = f"ratification.{LEDGER_SEAL_FIELD}" in str(ex)
            chk(ok_, "[음성] 원장 ratification.prereg_seal_final_sha256 이 봉인 해시가 아니면 시작 거부")
            try:
                classify_main(run, sp, "1" * 64, **kw)
                ok_ = False
            except Refuse as ex:
                ok_ = "봉인 기록 sha256" in str(ex)
            chk(ok_, "[음성] 봉인 sha256 이 다르면 시작 거부")
            kw2 = {**kw, "self_sha": "OTHER"}
            try:
                classify_main(run, sp, ss, **kw2)
                ok_ = False
            except Refuse as ex:
                ok_ = "러너 sha256" in str(ex)
            chk(ok_, "[음성] 러너가 봉인 뒤 바뀌면 시작 거부")
            kw3 = {**kw, "freeze_text": kw["freeze_text"] + "numpy==9.9\n"}
            try:
                classify_main(run, sp, ss, **kw3)
                ok_ = False
            except Refuse as ex:
                ok_ = "pip freeze" in str(ex)
            chk(ok_, "[음성] pip freeze 가 lock 과 다르면 시작 거부")
        # G3 불통과 · G6 두 셀 대조 불통과 → 산물 단계 닫힘
        for E2, word in (({**E, "tP3": 0.45}, "G3"), ({**E, "tF1": 0.30}, "G6"), (dict(E), "결정론")):
            with tempfile.TemporaryDirectory() as td:
                run, sp, ss, kw, fr, toys = _e2e_world(td, E2)
                flip = {"n": 0}

                def runner2(spec, d, toys=toys, fr=fr, word=word):
                    from pymatgen.core import Structure as S_
                    st = S_.from_dict(spec["structure"])
                    kk = None
                    for k_, t_ in toys.items():
                        if abs(st.volume / len(st) - t_.volume / len(t_)) < 1e-6:
                            kk = k_
                            break
                    out = fr({**spec, "_key": kk, "_scale": coverage(st.lattice.matrix.tolist(), 10.0)["scale"]}, d)
                    if word == "G6" and kk == "tF1" and len(st) > 3:
                        out["barriers"] = {**out["barriers"], "E_3D": 0.35}      # 관용 셀만 0.05 eV 다르게
                    if word == "결정론" and kk == "tF1" and len(st) == 3:
                        flip["n"] += 1
                        if flip["n"] == 2:
                            out["map_sha256"] = "m-다름"                          # 두 번째 규칙 셀 실행 (결정론) 만 다른 지도
                    return out
                classify_main(run, sp, ss, **kw)
                rcx = refs_main(run, sp, ss, runner=runner2, mem=(64e9, 60e9), **kw)
                tx = json.loads((run / FILES["tau"]).read_text(encoding="utf-8"))
                try:
                    products_main(run, sp, ss, sha256_file(run / FILES["tau"]), runner=runner2, mem=(64e9, 60e9), **kw)
                    closed = False
                except Refuse as ex:
                    closed = "산물 단계를 열지 않았다" in str(ex)
                good = (not tx["ok_for_products"]) and rcx == 1 and closed
                if word == "G3":
                    good = good and tx["g6"]["ok"] and not tx["g3"]["pass"]
                elif word == "G6":
                    good = good and not tx["g6"]["ok"] and "셀 규칙이 모자라다" in " ".join(tx["g6"]["problems"])
                else:
                    good = good and not tx["g6"]["ok"] and tx["g6"]["determinism"]["same"] is False
                why_ = {"G3": "간격 0.05 < 0.10", "G6": "Niggli · 관용 |ΔE_3D| 0.05 > 0.02", "결정론": "첫 기준 물질 두 번째 실행 지도가 다르다"}[word]
                chk(good, f"[음성] {word} 불통과 → τ 기록은 남되 산물 단계 거부 ({why_})")
                if word == "G3":
                    try:
                        archive_main(run, "attempt1_g3")
                        a3 = False
                    except Refuse as ex:
                        a3 = "G6 불통과 (멈춤) 가 아니다" in str(ex)
                    chk(a3, "[음성] G3 불통과 (닫힘) 시도는 보관 · 다시 하지 않는다 — G6 로 멈춘 시도만")
                elif word == "G6":
                    try:
                        refs_main(run, sp, ss, runner=runner2, mem=(64e9, 60e9), **kw)
                        again = False
                    except Refuse as ex:
                        again = "--archive_attempt" in str(ex)
                    try:
                        archive_main(run, "Attempt-1")
                        badname = False
                    except Refuse:
                        badname = True
                    t_sha, r_sha = sha256_file(run / FILES["tau"]), sha256_file(run / FILES["refs"])
                    (run / "attempt9_preexisting").mkdir()
                    try:
                        archive_main(run, "attempt9_preexisting")
                        pre = False
                    except Refuse as ex:
                        pre = "이미 있다" in str(ex)
                    chk(pre and (run / FILES["tau"]).is_file() and not any((run / "attempt9_preexisting").iterdir()),
                        "[음성] 보관 폴더가 이미 있으면 (τ 가 있어도) 거부 · 아무것도 옮기지 않는다 (덮어쓰기 없음)")
                    (run / "attempt9_preexisting").rmdir()
                    rca = archive_main(run, "attempt1_g6_stop_test")
                    dst = run / "attempt1_g6_stop_test"
                    rec = json.loads((dst / "archive_record.json").read_text(encoding="utf-8"))
                    man = json.loads((run / FILES["manifest"]).read_text(encoding="utf-8"))["invocations"]
                    sums = (run / FILES["sums"]).read_text(encoding="utf-8")
                    chk(again and badname and rca == 0 and not (run / FILES["tau"]).exists() and not (run / FILES["refs"]).exists()
                        and not (run / FILES["classes"]).exists() and sha256_file(dst / FILES["tau"]) == t_sha and rec["files_sha256"][FILES["refs"]] == r_sha
                        and man[-1]["step"] == "archive_attempt" and man[-1]["archived_invocations"] == [0, 1]
                        and f"attempt1_g6_stop_test/{FILES['tau']}" in sums and "attempt1_g6_stop_test/archive_record.json" in sums,
                        "[양성 · 음성] 다시 돌리기: τ 가 있으면 --refs 거부 (보관 안내) · 이름 꼴 검사 · 보관 = classes · refs · τ 를 RUN/attempt…/ 로 옮기고 "
                        "해시를 보관 기록 · manifest (실행 0 · 1 을 묶음) · SHA256SUMS 에 (덮어쓰기 없음)")
                    try:
                        archive_main(run, "attempt1_g6_stop_test")
                        dup = False
                    except Refuse:
                        dup = True
                    classify_main(run, sp, ss, **kw)
                    cl2 = json.loads((run / FILES["classes"]).read_text(encoding="utf-8"))
                    clean = lambda spec, d, toys=toys, fr=fr: fr({**spec, "_key": next(k_ for k_, t_ in toys.items() if abs(
                        __import__("pymatgen.core", fromlist=["Structure"]).Structure.from_dict(spec["structure"]).volume
                        / len(spec["structure"]["sites"]) - t_.volume / len(t_)) < 1e-6),
                        "_scale": coverage(__import__("pymatgen.core", fromlist=["Structure"]).Structure.from_dict(spec["structure"]).lattice.matrix.tolist(), 10.0)["scale"]}, d)
                    rcb = refs_main(run, sp, ss, runner=clean, mem=(64e9, 60e9), **kw)
                    tb = json.loads((run / FILES["tau"]).read_text(encoding="utf-8"))
                    chk(dup and cl2["same_as_archived_attempts"] == ["attempt1_g6_stop_test"] and rcb == 0 and tb["ok_for_products"]
                        and tb["g6"]["cell_check_summary"]["n_a"] == ["tP2"],
                        "[양성] 보관 뒤: 같은 이름 다시 보관 거부 · --classify 다시 (1 차 시도 류와 같음 확인) · --refs 다시 → 새 τ 기록 (산물 단계 열림)")
                else:
                    archive_main(run, "attempt1_det")
                    pa = run / "attempt1_det" / FILES["classes"]
                    j0 = pa.read_text(encoding="utf-8")
                    res_ = []
                    for change in ("class", "oxi"):
                        j = json.loads(j0)
                        if change == "class":
                            j["items"]["pA"]["class"] = "X"
                        else:
                            j["items"]["pA"]["oxidation_states"]["K"] = 2
                        pa.write_text(json.dumps(j, ensure_ascii=False), encoding="utf-8")
                        try:
                            classify_main(run, sp, ss, **kw)
                            res_.append(False)
                        except Refuse as ex:
                            res_.append("류와 다르다" in str(ex))
                    chk(all(res_) and not (run / FILES["classes"]).exists(),
                        "[음성] 다시 정한 류가 보관된 시도와 다르면 (류 · 산화수 어느 하나라도) 멈춘다 (classes.json 을 쓰지 않는다)")
    finally:
        globals()["bvlain_files_check"] = real_bv
        globals()["bvlain_li_anions"] = real_tab


def selftest(pure_only=False):
    n = [0, 0]

    def chk(c, msg):
        n[0 if c else 1] += 1
        print(("  ⭕ " if c else "  ⛔ ") + msg, flush=True)
    _selftest_pure(chk)
    if not pure_only:
        _selftest_bvlain(chk)
        _selftest_bvlain_memstop(chk)
        _selftest_e2e(chk)
    ok = n[1] == 0
    print(f"product_bvse_bvlain selftest{' (순수)' if pure_only else ''}: ⭕ {n[0]} · ⛔ {n[1]} — {'✅' if ok else '❌'} {n[0]}/{sum(n)}")
    return 0 if ok else 1


def _arg(argv, name, need=True):
    if name in argv:
        i = argv.index(name)
        if i + 1 < len(argv) and not argv[i + 1].startswith("--"):
            return argv[i + 1]
    if need:
        raise Refuse(f"{name} 가 없다")
    return None


def main(argv):
    try:
        if "--_one" in argv:
            i = argv.index("--_one")
            return child_main(argv[i + 1], argv[i + 2])
        if "--selftest_pure" in argv:
            return selftest(pure_only=True)
        if "--selftest" in argv:
            return selftest()
        if "--status" in argv:
            return status_main(_arg(argv, "--status"))
        if "--archive_attempt" in argv:
            return archive_main(_arg(argv, "--archive_attempt"), _arg(argv, "--name"))
        for mode, fn in (("--classify", classify_main), ("--refs", refs_main)):
            if mode in argv:
                return fn(_arg(argv, mode), _arg(argv, "--seal"), _arg(argv, "--seal_sha256"))
        if "--products" in argv:
            return products_main(_arg(argv, "--products"), _arg(argv, "--seal"), _arg(argv, "--seal_sha256"), _arg(argv, "--tau_sha256"))
        print(__doc__)
        return 2
    except Refuse as ex:
        print(f"⛔ 시작 거부 — {ex}")
        return 2
    except StopRun as ex:
        print(f"⛔ 멈춤 (기록 안 함) — {ex}")
        return 3


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
