#!/usr/bin/env python3
"""gb_csl_bicrystal.py — Li₆PS₅Cl (F-43m) CSL 쌍결정 만들기 · 후보 · 점검 (θ UMA 카드 §4 ①–⑦ · ⑬).

카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json (비준 12-08 · 권고대로) 의 만들기 규칙을 그대로 옮긴다 ·
결과 전 개정 1 ('⏩_개정_1_2026_12_09_결과_전' · D-2026-12-09-dem-req03-gb-theta-uma-amend1 · active) 의 ① 벌크 · ② 끝면 · ③④_Xie · 후보_0 을 따른다.
    python3 tools/wad/gb_csl_bicrystal.py csl                                  # Σ · 각 · 넓이 · 층 간격 · 원자 수 검산 (카드 a 10.08 Å · comp1 a 10.0551 Å)
    python3 tools/wad/gb_csl_bicrystal.py check <쌍결정.json|cif|vasp> [...]   # ① 화학량론 · PS₄ (게이트) · ③ 쌍극자 · ④ 두 입계 같음 (기록만 — Xie 셋 등)
    python3 tools/wad/gb_csl_bicrystal.py bulk-info <벌크>                      # fcc 주기 · 화학식 단위 · Li 정렬이 주기인지
    python3 tools/wad/gb_csl_bicrystal.py build --plane 111 --out <폴더>        # 후보 (①–⑤ + ④) → candidates_<면>.json + SHA256SUMS 줄 (벌크 = comp1 V0)
    python3 tools/wad/gb_csl_bicrystal.py counts --out <폴더> [--planes 111,…]  # 면 · 꼴 · 끝면마다 후보 수 → counts.json · counts.csv · counts_summary.csv (구조만)
    python3 tools/wad/gb_csl_bicrystal.py --selftest                           # 양성 (Xie 재현 · Σ 검산 · comp1 자르기) + 음성 (⑬ 목록 · 벌크 · PS₄ 가르기 · 후보 0)
    python3 tools/wad/gb_csl_bicrystal.py --mutants                            # 점검 함수마다 한 자리를 바꿔 selftest 가 빨간불인지

벌크 (개정 1 ①): comp1 V0 = db/structures/comp1_V0_k444.xyz (sha256 COMP1_SHA256 · 52 원자 Li₂₄P₄S₂₀Cl₄ · 입방 a 10.0551 Å · 격자는 파일의 extxyz
  Lattice) — build · counts 는 이 sha256 이 아니면 거부 (종료 2) · 격자가 파일에 없으면 거부 (어림 · 기본값 없음) · 격자를 늘리거나 줄이지 않는다 (UMA · V3 · V3b 가 그 격자 그대로).
  옛 시험 벌크 (lpscl_F43m_24G_canonical.cif · Li 24g 이상 모형) 는 selftest 고정물로만 (카드 a 10.08 Å 넓이 · 층 간격 검산).
만드는 꼴 (카드 §1b): 알갱이 1 = 벌크를 (hkl) 로 세운 슬랩 (화학식 층 n = ceil(20 Å / d)) · 알갱이 2 =
  rot = 법선 둘레 180° (x, y, z) → (−x, −y, z) · ref = 입계면 반사 (x, y, z) → (x, y, −z) — 그다음 면내 이동 t · 법선 간격 δ.
  c = 2 (n d + δ) · 두 입계 틈 = 벌크 틈 + δ (두 입계에 같게) · 셀 경계 (z = 0 ≡ c) = 입계 1 (여는 입계) · z = c/2 = 입계 2.
  셀 = (u1, u2, c ẑ) — u1 ∥ x · u2 는 xy 면 · c ⟂ ab (gb_rigid_separation.load_structure · geometry 가 읽는 꼴).
점검 (카드 §4 · 개정 1):
  ① 알갱이마다 화학식 단위째 (Li₆PS₅Cl × n · 두 알갱이 n 같음) · P 와 S 넷은 같은 알갱이 · S 는 P 하나에만
  ② 끝면 = 평면 아닌 자르기 (개정 1 ②) — 배정 높이 h (PS₄ 는 P 의 z 로 통째 · 나머지는 제 z) 로 원자를 나눈다 (알갱이 = h 가 [z0, z0 + n d) 인 벌크 상) ·
     z0 후보 = 한 주기 [0, d) 로 접은 배정 높이를 정렬해 이웃 사이 가운데 전부 (주기 끝 → 처음 포함) · 같은 높이 (차 ≤ H_TIE 1e-6 Å · 수치 동일) 사이는
     안 자른다 → 나눔이 다 다르다 ('같은 나눔은 하나') · 틈 폭 문턱 없음 (겹침은 ⑤ 1.5 Å 가 거른다)
  ③ 열린 상태 (셀 경계 입계를 연 판) 의 형식 전하 쌍극자 |p_z| / A ≤ 1e-3 e/Å (se_sym_slab.FORMAL) — z 는 알갱이 표지로 펼친다
     (알갱이 1 ∈ [−c/4, 3c/4) · 2 ∈ [c/4, 5c/4) · 평면 아닌 자르기로 두 알갱이가 z 로 섞여도 판이 이어진다) → rot = 알갱이 쌍극자 × 2 · ref = 0 (상쇄)
  ④ 두 입계 같음 = 입계 1 의 면을 입계 2 의 면으로 보내는 등거리 변환 (W | τ) 이 원자마다 0.05 Å 안에서 구조를 자기 자신으로 —
     W = W∥ ⊕ (±1) · W∥ = 면내 격자의 점군 전부 · τ = 원소가 가장 적은 원자를 같은 원소마다 잇는 이동 (자리를 가정하지 않고 찾는다).
     찾은 연산의 꼴을 적는다: 2₁ 나사 (법선) · 미끄럼 거울 · 이동 · 입계면 거울 + 이동 · 면내 2 회축 · 반전 · 회전반전.
     (조정 에이전트 12-08: 카드 문구 '면내 2 회축 또는 입계면 거울 + 이동' 은 z → −z 쪽 연산뿐이다 — rot 쌍정은 z → z + c/2 인
      2₁ 나사로 어떤 t 에서도 성립한다 · 그래서 둘 다 찾는다. 극성 면 (111) · (112) 의 ref 쌍정은 어느 쪽도 안 된다.)
  ⑤ 면내 이동 = 면내 원시 셀 격자 (N_k = ceil(|u_k| / 0.5)) · 다른 알갱이 원자쌍 < 1.5 Å 면 버린다 (δ = 0 에서만 · 개정 1 ⑦)
  ⑥ 법선 간격 격자 −0.5 … +1.5 Å (0.25) — 단일점은 gb_theta_uma.py sweep 이 한다 (여기서는 격자 · assemble 만)
  ⑬ selftest = Xie 010_0.25 · 111_0.45 · 110_0.47 (db/inputs/dem_req03_gb_sep_2026_12_07/source/) 와 Σ 검산 · 음성 목록.
  주어진 쌍결정 (check · Xie 세 구조 = 외부 이완 구조): ① 화학량론 · PS₄ 만 게이트 · ③ · ④ 는 기록만 (개정 1 ③④_Xie) — 우리가 짓는 쌍결정은 ①–④ 다 게이트.

⛔ 못 하는 것:
  · 벌크를 고르지 않는다 — comp1 V0 (개정 1 ①) 만 받는다 (sha256 대조 · 다른 벌크 · 격자를 바꾼 벌크는 거부). 격자 차 (Xie 10.08 대 10.0551 Å) 는 기록만.
  · ⑬ 양성 Xie 재현은 Xie 아래 알갱이를 슬랩으로 써서 회전 · 이동 · 간격 · 대응을 본다 — comp1 '벌크 → 슬랩' 고리는 화학량론 · PS₄ · 쌍극자 · ④ 규칙으로만 시험한다
    (comp1 쌍결정이 Xie 구조와 같은지는 안 본다 · 벌크가 다르다).
  · 에너지를 셈하지 않는다 (⑥–⑫ = gb_theta_uma.py) · 이완 구조의 입계 위치는 화학량론 절단 찾기로만 정한다 (틈 가운데) ·
    면내 격자가 비틀린 벌크 (Xie 격자) 에서는 격자 점군이 ±1 로 줄어든다 (그 밖의 연산은 0.05 Å 안에서 성립할 수 없다) ·
    쌍극자는 형식 전하 (이온 전하 아님) · 겹침 1.5 Å 은 δ = 0 에서만 버리고 ⑥ 의 다른 δ 는 sweep 이 건너뛰며 적는다 (개정 1 ⑦).
  · 평면 아닌 자르기는 두 알갱이를 z 로 섞을 수 있다 (PS₄ 의 S 가 자르기 높이 밖으로 나온다 · z_gap_delta0_A < 0 = 입계 1 을 z 면 하나로 못 가른다) —
    이 도구는 그런 끝면을 빼지 않는다 (개정 1 ② 에 없는 규칙) · 기록만 한다. 그런 상태는 gb_theta_uma ⑩ 열기 · gb_rigid_separation V3 (셀 경계에서
    z 로 접어 연다) 에 못 쓴다 — 입계 상태 SCF (V3b) 에는 쓴다.
  · 높이 차 ≤ H_TIE (1e-6 Å) 는 같은 높이로 본다 (그 사이는 안 자른다) — 수치 동일 판정이지 틈 폭 문턱이 아니다 (comp1 의 거의 같은 높이 — (100) 3.7e-5 Å · (111) 3.7e-4 Å — 는 자른다 · counts.json h_step_A).
    대칭으로 같은 두 나눔 (다른 z0 · 같은 구조) 을 하나로 줄이지 않는다 (높이가 다르면 다른 나눔 · 개정 1 '같은 나눔' = 같은 원자 배정).
  · 후보 0 을 고치지 않는다 — 규칙대로 0 이면 0 으로 적는다 (counts · 대체 규칙 없음). Σ3 (111) 이 0 이면 V3 · V3b 를 판정 못 한다 → 사용자에게 묻는다 (개정 1 후보_0).
"""
import argparse
import csv
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import time
from fractions import Fraction
from itertools import product

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import se_sym_slab as S  # noqa: E402

SlabError = S.SlabError
CARD = "db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json"
AMEND1 = "⏩_개정_1_2026_12_09_결과_전 (빈칸 8 · DFT 쪽 게이트 R0–R4 · 권고대로)"
AMEND1_DECISION = "D-2026-12-09-dem-req03-gb-theta-uma-amend1"
XIE_DIR = os.path.join(REPO, "db", "inputs", "dem_req03_gb_sep_2026_12_07", "source")
TEST_BULK = os.path.join(REPO, "db", "structures", "lpscl_F43m_24G_canonical.cif")   # 시험 고정물만 (Li 24g 이상 모형) — 카드 벌크 아님
COMP1_BULK = os.path.join(REPO, "db", "structures", "comp1_V0_k444.xyz")             # 개정 1 ① 카드 벌크 (comp1 V0 · DFT k444 이완 V₀ · 음이온 정렬)
COMP1_SHA256 = "9754324ccf5961d8cf71a4033dd141d74e3e28b9ab629ba785e094a210826332"
H_TIE = 1e-6                       # ② 배정 높이 차가 이 안이면 같은 높이 (수치 동일 · 틈 폭 문턱 아님 — 개정 1 '틈 폭 문턱 없음')
SEP_MIN = 0.05                     # 기록 — 입계 1 이 z 면 하나로 갈린다 (gb_theta_uma.MARGIN_MIN 과 같은 값 · 게이트 아님)
FU = {"Li": 6, "P": 1, "S": 5, "Cl": 1}
FORMAL = S.FORMAL
A_REF = 10.08                      # 카드 §1b 셈 격자 (Å)
GRAIN_MIN_A = 20.0                 # 알갱이 두께 ≥ 20 Å (화학식 층째)
DIPOLE_MAX = 1e-3                  # ③ e/Å
TOL_EQ = 0.05                      # ④ Å
TOL_PLANE = 1.0                    # ④ 입계 1 면의 상이 입계 2 면에서 이 안 (Å · 입계 1 → 입계 1 인 연산을 빼려고)
T_STEP_MAX = 0.5                   # ⑤ Å
OVERLAP_MIN = 1.5                  # ⑤ Å
GAPS = tuple(round(-0.5 + 0.25 * k, 2) for k in range(9))   # ⑥ −0.5 … +1.5 Å
TOP_K = 10                         # ⑦
RMSD_MAX = 0.4                     # ⑬ Å
# 카드 §1b 의 세 입계 + ⑬ 의 Σ1 (Xie 꼴) — 넓이 · 원자 수 · 층 간격은 카드 값 (a 10.08 Å · 검산용)
PLANES = {
    "111": {"hkl": (1, 1, 1), "sigma": 3, "axis": (1, -1, 0), "angle_deg": 70.53, "area_A2": 44.0, "n_atoms": 104, "d_A": 5.820},
    "112": {"hkl": (1, 1, 2), "sigma": 3, "axis": (1, -1, 0), "angle_deg": 109.47, "area_A2": 124.4, "n_atoms": 260, "d_A": 2.058},
    "210": {"hkl": (2, 1, 0), "sigma": 5, "axis": (0, 0, 1), "angle_deg": 53.13, "area_A2": 113.6, "n_atoms": 234, "d_A": 2.254},
    "110": {"hkl": (1, 1, 0), "sigma": 1, "axis": None, "angle_deg": None, "area_A2": 71.8, "n_atoms": 156, "d_A": 3.564},
    "100": {"hkl": (1, 0, 0), "sigma": 1, "axis": None, "angle_deg": None, "area_A2": 50.8, "n_atoms": 104, "d_A": 5.040},
}
VARIANTS = ("rot", "ref")


def _sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def _rel(p):
    """저장소 안이면 저장소 상대 경로 · 밖이면 이름만 (홈 · 기계 경로를 기록에 남기지 않는다)."""
    ap = os.path.abspath(p)
    return os.path.relpath(ap, REPO) if ap.startswith(REPO + os.sep) else os.path.basename(ap)


class BulkRefuse(SlabError):
    """벌크 거부 (개정 1 ①) — sha256 이 comp1 V0 가 아님 · 격자가 파일에 없음 · 못 읽음 (build · counts 종료 2)."""


# ─────────────────────────────── 읽기 · 쓰기 ───────────────────────────────
def read_bulk(path=COMP1_BULK, want_sha=COMP1_SHA256):
    """개정 1 ① 벌크 = comp1 V0 — 파일 sha256 = want_sha 일 때만 (None = 시험만) · 격자는 파일 것 그대로 (늘이거나 줄이지 않는다).
    격자가 파일에 없거나 (extxyz Lattice 없음 → 0 격자) 유한하지 않으면 거부 — 격자를 어림하지 않는다 (기본값 없음).
    파일의 에너지 · 출처 칸은 읽어도 쓰지 않는다 (계산기를 떼어 낸다). 반환 (Atoms, 기록 {path · sha256 · 원자 수 · 조성 · a · cellpar})."""
    if not os.path.isfile(path):
        raise BulkRefuse(f"벌크 파일이 없다 ({os.path.basename(path)})")
    h = _sha(path)
    if want_sha is not None and h != want_sha:
        raise BulkRefuse(f"벌크 sha256 {h[:16]}… ≠ 카드 벌크 comp1 V0 {want_sha[:16]}… (개정 1 ① — 다른 벌크 · 고친 벌크는 안 받는다)")
    from ase.io import read
    try:
        a = read(path)
    except Exception as e:  # noqa: BLE001
        raise BulkRefuse(f"벌크를 못 읽는다 ({type(e).__name__})") from e
    a.calc = None
    C = np.asarray(a.cell.array, float)
    if not np.isfinite(C).all() or abs(float(np.linalg.det(C))) < 1e-6:
        raise BulkRefuse("벌크 파일에 격자가 없다 (extxyz Lattice 없음 · 0 격자) — 격자를 어림하지 않는다 (개정 1 ①)")
    if not np.isfinite(a.positions).all():
        raise BulkRefuse("벌크 좌표가 유한하지 않다")
    a.set_pbc(True)
    el = a.get_chemical_symbols()
    info = {"path": _rel(path), "sha256": h, "sha256_pinned": want_sha is not None, "n_atoms": len(a),
            "composition": {e: el.count(e) for e in sorted(set(el))}, "a_A": round(float(np.cbrt(abs(np.linalg.det(C)))), 6),
            "cellpar": [round(float(x), 6) for x in a.cell.cellpar()], "lattice": "파일의 격자 그대로 (늘이거나 줄이지 않는다 · 개정 1 ①)"}
    return a, info


def read_structure(path):
    """JSON (relaxed_structures 꼴 · pymatgen 사전) 또는 ase 가 읽는 파일 → Atoms (pbc 3 축). 에너지 · sigma 키는 읽지 않는다."""
    from ase import Atoms
    if path.endswith(".json"):
        d = json.load(open(path, encoding="utf-8"))
        st = d.get("relaxed_structures", d)
        L = np.array(st["lattice"]["matrix"], float)
        el = [s["species"][0]["element"] for s in st["sites"]]
        f = np.array([s["abc"] for s in st["sites"]], float) % 1.0
        return Atoms(el, scaled_positions=f, cell=L, pbc=True)
    from ase.io import read
    a = read(path)
    a.set_pbc(True)
    return a


def structure_dict(atoms):
    """gb_rigid_separation.load_structure 가 읽는 꼴 (relaxed_structures · lattice.matrix · sites[species · abc])."""
    f = atoms.get_scaled_positions(wrap=True)
    return {"lattice": {"matrix": atoms.cell.array.tolist()},
            "sites": [{"species": [{"element": e, "occu": 1}], "abc": [float(x) for x in fr]} for e, fr in zip(atoms.get_chemical_symbols(), f)]}


def write_structure(atoms, stem, meta):
    """stem.json (load_structure 꼴 + meta) · stem.xyz · stem.vasp 쌍 → {경로: sha256}."""
    from ase.io import write
    js = {"schema": "gb_csl_structure/v1", "meta": meta, "relaxed_structures": structure_dict(atoms)}
    with open(stem + ".json", "w", encoding="utf-8") as fh:
        json.dump(js, fh, ensure_ascii=False, indent=1)
    a = atoms.copy()
    a.wrap()
    write(stem + ".xyz", a, format="extxyz")
    write(stem + ".vasp", a, format="vasp", direct=True, sort=False)
    return {os.path.basename(stem + x): _sha(stem + x) for x in (".json", ".xyz", ".vasp")}


# ─────────────────────────────── CSL 검산 ───────────────────────────────
def rot180(n):
    n = np.asarray(n, float)
    return 2.0 * np.outer(n, n) / n.dot(n) - np.eye(3)


def sigma_of(hkl):
    """법선 둘레 180° 회전 (입방 기저) 의 Σ = 성분 분모의 최소공배수 (홀수 부분)."""
    n = [int(x) for x in hkl]
    nn = sum(x * x for x in n)
    den = 1
    for i in range(3):
        for j in range(3):
            fr = Fraction(2 * n[i] * n[j], nn) - (1 if i == j else 0)
            den = den * fr.denominator // math.gcd(den, fr.denominator)
    while den % 2 == 0 and den > 1:
        den //= 2
    return den


def cube_rotations():
    """입방 격자 고유 회전 24 개 (부호 붙은 순열 · det +1)."""
    out = []
    for perm in ((0, 1, 2), (0, 2, 1), (1, 0, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0)):
        for sg in product((1, -1), repeat=3):
            M = np.zeros((3, 3))
            for r, (cidx, s) in enumerate(zip(perm, sg)):
                M[r, cidx] = s
            if np.linalg.det(M) > 0:
                out.append(M)
    return out


def axis_angle(M):
    c = (np.trace(M) - 1.0) / 2.0
    th = math.degrees(math.acos(max(-1.0, min(1.0, c))))
    if th < 1e-6:
        return None, 0.0
    if abs(th - 180.0) < 1e-6:
        w, v = np.linalg.eigh((M + np.eye(3)) / 2.0)
        ax = v[:, int(np.argmax(w))]
    else:
        ax = np.array([M[2, 1] - M[1, 2], M[0, 2] - M[2, 0], M[1, 0] - M[0, 1]])
    return ax / np.linalg.norm(ax), th


def csl_check(key, sigma=None, axis=None, angle=None, tol_deg=0.05):
    """카드 Σ · 축 · 각이 법선 둘레 180° 회전과 맞는지 — Σ 는 회전 행렬 분모 · 각은 입방 회전 24 개와 곱한 오정렬 중에 그 (축, 각) 이 있는지."""
    p = PLANES[key]
    sigma = p["sigma"] if sigma is None else sigma
    axis = p["axis"] if axis is None else axis
    angle = p["angle_deg"] if angle is None else angle
    R = rot180(p["hkl"])
    sg = sigma_of(p["hkl"])
    found = []
    for Sm in cube_rotations():
        ax, th = axis_angle(Sm @ R)
        if ax is not None:
            found.append((ax, th))
    ang_ok = True
    if axis is not None:
        a = np.asarray(axis, float) / np.linalg.norm(axis)
        ang_ok = any(abs(abs(float(ax @ a)) - 1.0) < 1e-6 and abs(th - angle) <= tol_deg for ax, th in found)
    flags = []
    if sg != sigma:
        flags.append(f"Σ {sigma} ≠ 계산 {sg}")
    if not ang_ok:
        flags.append(f"축 {axis} · 각 {angle}° 가 180° 회전의 오정렬 목록에 없다")
    return {"plane": key, "sigma_card": sigma, "sigma_calc": sg, "angle_ok": ang_ok,
            "min_disorientation_deg": round(min(th for _, th in found), 3), "ok": not flags, "flags": flags}


# ─────────────────────────────── 벌크 ───────────────────────────────
FCC_T = ((0.0, 0.5, 0.5), (0.5, 0.0, 0.5), (0.5, 0.5, 0.0))


def _match_dev(fa, fb, el, cell):
    """같은 원소끼리 분수좌표 fb 의 각 원자에서 fa 의 가장 가까운 원자까지 최대 거리 (3 축 주기 · Å)."""
    worst = 0.0
    for e in set(el):
        m = np.array([x == e for x in el])
        d = fb[m][:, None, :] - fa[m][None, :, :]
        d -= np.round(d)
        r = np.linalg.norm(d @ cell, axis=2).min(axis=1)
        worst = max(worst, float(r.max()))
    return worst


def bulk_cells(atoms, tol=TOL_EQ):
    """관용 셀 (입방 근처) → fcc 중심 이동으로 자기 자신과 겹치면 원시 fcc 셀 (화학식 1) · 아니면 관용 셀 그대로.
    반환 {conv, prim, basis (원시 셀 안 원자), fcc, fcc_dev_A, n_fu}. 입방에서 3 % · 3° 넘게 비틀리면 SlabError."""
    from ase import Atoms
    C = atoms.cell.array.copy()
    par = atoms.cell.cellpar()
    if max(par[:3]) / min(par[:3]) > 1.03 or max(abs(par[3:] - 90.0)) > 3.0:
        raise SlabError(f"벌크 셀이 입방 관용 셀이 아니다 (cellpar {np.round(par, 3).tolist()}) — (hkl) 은 관용 입방 기저로 센다")
    el = atoms.get_chemical_symbols()
    cnt = {e: el.count(e) for e in set(el)}
    if set(cnt) != set(FU) or len({cnt[e] / FU[e] for e in FU}) != 1:
        raise SlabError(f"벌크 조성 {cnt} 이 Li₆PS₅Cl 의 정수배가 아니다")
    f = atoms.get_scaled_positions(wrap=True)
    devs = [_match_dev(f, (f + np.array(t)) % 1.0, el, C) for t in FCC_T]
    fcc = max(devs) <= tol
    if fcc:
        P = 0.5 * np.array([[0, 1, 1], [1, 0, 1], [1, 1, 0]], float) @ C
        fp = (atoms.positions @ np.linalg.inv(P)) % 1.0
        keep, kept = [], []
        for i, x in enumerate(fp):
            dup = False
            for j in kept:
                if el[j] != el[i]:
                    continue
                d = x - fp[j]
                d -= np.round(d)
                if np.linalg.norm(d @ P) < tol:
                    dup = True
                    break
            if not dup:
                kept.append(i)
                keep.append(x)
        basis = Atoms([el[i] for i in kept], scaled_positions=np.array(keep), cell=P, pbc=True)
    else:
        P = C
        basis = atoms.copy()
    n_fu = basis.get_chemical_symbols().count("P")
    return {"conv": C, "prim": P, "basis": basis, "fcc": bool(fcc), "fcc_dev_A": round(max(devs), 4), "n_fu": n_fu}


def scaled_cubic(atoms, a):
    """입방 관용 셀을 a 로 등방 배율 (시험 · 검산용 — 카드 '격자 = Xie 쌍정 셀과 같은 벌크 격자' 는 사용자 결정)."""
    b = atoms.copy()
    s = a / float(np.cbrt(abs(np.linalg.det(b.cell.array))))
    b.set_cell(b.cell.array * s, scale_atoms=True)
    return b


# ─────────────────────────────── 면 세우기 ───────────────────────────────
def plane_cell(prim, conv, hkl, M=8):
    """(hkl) (관용 입방 기저) 을 법선 z 로 세운 원시 면내 셀 · 쌓기 벡터 · 층 간격 (정수 셈 · 어림 없음).
    반환 {u1, u2, s (실험실 틀 · z ∥ n), d, area, rot (실험실 ← 결정), nhat}."""
    hkl = np.asarray(hkl, float)
    F = prim @ np.linalg.inv(conv)                 # 원시 벡터의 관용 분수좌표 (행)
    q2f = 2.0 * F @ hkl
    q2 = np.round(q2f).astype(int)
    if np.abs(q2f - q2).max() > 1e-6:
        raise SlabError("원시 벡터 · (hkl) 내적이 반정수가 아니다 (격자 · 지수 확인)")
    g = 0
    for x in q2:
        g = math.gcd(g, abs(int(x)))
    G = hkl @ np.linalg.inv(conv).T
    nhat = G / np.linalg.norm(G)
    d = (g / 2.0) / np.linalg.norm(G)
    rng = np.arange(-M, M + 1)
    mm = np.array(list(product(rng, rng, rng)))
    s_idx = mm @ q2
    vec = mm @ prim
    ln = np.linalg.norm(vec, axis=1)
    ip = (s_idx == 0) & (ln > 1e-8)
    A_prim = abs(np.linalg.det(prim)) / d
    order = np.argsort(ln[ip])
    V = vec[ip][order]
    u1 = V[0]
    u2 = None
    for v in V[1:]:
        if abs(np.linalg.norm(np.cross(u1, v)) - A_prim) < 1e-6 * A_prim:
            u2 = v
            break
    if u2 is None:
        raise SlabError("원시 면내 셀을 못 찾았다 (M 을 키운다)")
    for _ in range(20):                            # 가우스 줄이기
        if np.linalg.norm(u2) < np.linalg.norm(u1):
            u1, u2 = u2, u1
        k = round(float(u1 @ u2) / float(u1 @ u1))
        if k == 0:
            break
        u2 = u2 - k * u1
    if np.cross(u1, u2) @ nhat < 0:
        u2 = -u2
    up = vec[s_idx == g]
    off = up - np.outer(up @ nhat, nhat)
    B2 = np.array([u1, u2]).T
    fr = np.linalg.lstsq(B2, off.T, rcond=None)[0].T
    red = off - (np.round(fr) @ np.array([u1, u2]))
    k = int(np.argmin(np.linalg.norm(red, axis=1)))
    s_vec = red[k] + d * nhat
    xh = u1 / np.linalg.norm(u1)
    yh = np.cross(nhat, xh)
    rot = np.array([xh, yh, nhat])
    return {"u1": rot @ u1, "u2": rot @ u2, "s": rot @ s_vec, "d": float(d), "area": float(np.linalg.norm(np.cross(u1, u2))),
            "rot": rot, "nhat": nhat, "hkl": hkl.astype(int).tolist()}


def oriented_bulk(basis, pc):
    from ase import Atoms
    pos = basis.positions @ pc["rot"].T
    cell = np.array([pc["u1"], pc["u2"], pc["s"]])
    fr = (pos @ np.linalg.inv(cell)) % 1.0
    return Atoms(basis.get_chemical_symbols(), scaled_positions=fr, cell=cell, pbc=True)


def _ps4_spans(ob):
    """PS₄ 마다 z 범위 (P 를 기준으로 펼친 S 넷) — 벌크 3 축 주기."""
    units, _ = S.ps4_units(ob)
    pos, cell = ob.positions, ob.cell.array
    spans = []
    for p, lst in units.items():
        zs = [pos[p, 2]] + [pos[j, 2] + (np.asarray(sh) @ cell)[2] for j, sh, _ in lst]
        spans.append((min(zs), max(zs)))
    return spans


def assign_heights(ob):
    """② 배정 높이 (개정 1 ②) — P = 제 z · PS₄ 의 S = 그 S 가 붙은 P 상의 z (z_P − (셀이동 · 셀)_z · se_sym_slab.ps4_units 의 셀이동 =
    S 상 pos[S] + 셀이동 · 셀 이 P 에 붙는다) · 나머지 (Li · Cl · 자유 S) = 제 z. 벌크 3 축 주기 · S 가 P 둘 (또는 같은 P 에 상 둘) 에 붙으면 SlabError.
    반환 (h (원자마다 · Å), PS₄ 목록)."""
    units, _ = S.ps4_units(ob)
    pos, cell = ob.positions, ob.cell.array
    h = pos[:, 2].astype(float).copy()
    owner = {}
    for p, lst in units.items():
        for j, sh, _ in lst:
            if j in owner:
                raise SlabError(f"S{j} 가 P{owner[j]} · P{p} 에 겹쳐 붙는다 — PS₄ 배정이 정의 안 됨")
            owner[j] = p
            h[j] = pos[p, 2] - float((np.asarray(sh) @ cell)[2])
    return h, units


def partition_of(h, z0, d):
    """나눔 표지 — 원자 i 의 알갱이 첫 상 k0_i = (h_i + k d ≥ z0 인 가장 작은 k) · 표지가 같으면 같은 나눔 (원자 배정이 같다)."""
    lo = z0 - 1e-9
    return [int(math.ceil((lo - float(x)) / d)) for x in h]


def terminations(ob, d, tie=H_TIE, h=None):
    """② 평면 아닌 자르기 (개정 1 ②) — 배정 높이 h 를 한 주기 [0, d) 로 접어 정렬 → 이웃 사이 가운데 전부 (끝 → 처음 + d 포함) ·
    이웃 차 ≤ tie (수치 동일) 사이는 안 자른다 (같은 나눔) → 나눔이 다 다르다 · 틈 폭 문턱 없음.
    반환 [{id, z0, h_step_A (이웃 배정 높이 차 · 틈 폭 아님 · 기록), h_pair_A, n_ps4_straddle (그 z0 평면이 자를 PS₄ 수 · 기록만), k0 (나눔 표지)}]."""
    if h is None:
        h, _ = assign_heights(ob)
    hs = np.sort(np.mod(np.asarray(h, float), d))
    spans = _ps4_spans(ob)
    out = []
    N = len(hs)
    for k in range(N):
        lo = float(hs[k])
        hi = float(hs[k + 1]) if k + 1 < N else float(hs[0]) + d
        if hi - lo <= tie:
            continue
        z0 = (0.5 * (lo + hi)) % d
        nstr = sum(1 for a, b in spans if any(a < z0 + m * d < b for m in (-2, -1, 0, 1, 2)))
        out.append({"id": len(out), "z0": float(z0), "h_step_A": float(hi - lo), "h_pair_A": [lo, hi], "n_ps4_straddle": int(nstr),
                    "k0": partition_of(h, z0, d)})
    return out


def make_grain(ob, pc, n, z0, h=None):
    """알갱이 = 배정 높이가 [z0, z0 + n d) 인 벌크 상 (원자마다 꼭 n 개 · PS₄ 는 제 P 와 같은 상 — 개정 1 ②) → z 를 z0 만큼 내리고 면내 감기.
    h = None 이면 assign_heights (PS₄ 통째) · h = 제 z 를 주면 평면 자르기 (시험의 음성 대조만). 원자 순서 = (상 k 오름 · 원자 번호 오름).
    반환 (기호, 위치) — 위치 z 는 PS₄ 의 S 만큼 [0, n d) 밖으로 나올 수 있다 (두 알갱이가 z 로 섞일 수 있다 · z_gap_delta0_A 로 적는다)."""
    d = pc["d"]
    u1, u2, s = pc["u1"], pc["u2"], pc["s"]
    base = ob.positions
    el = ob.get_chemical_symbols()
    if h is None:
        h, _ = assign_heights(ob)
    h = np.asarray(h, float)
    sz = float(s[2])
    lo = z0 - 1e-9
    kmin = int(math.floor((lo - float(h.max())) / sz)) - 1
    kmax = int(math.ceil((lo + n * d - float(h.min())) / sz)) + 1
    syms, pos, cnt = [], [], np.zeros(len(el), int)
    for k in range(kmin, kmax + 1):
        hk = h + k * sz
        m = (hk >= lo) & (hk < lo + n * d)
        for i in np.where(m)[0]:
            syms.append(el[i])
            pos.append(base[i] + k * s - np.array([0.0, 0.0, z0]))
            cnt[i] += 1
    if (cnt != n).any():
        raise SlabError(f"알갱이에 원자마다 상 {n} 개가 아니다 (상 수 {sorted(set(cnt.tolist()))}) — 쌓기 벡터 z ≠ d")
    pos = _wrap2d(np.array(pos), u1, u2)
    return syms, pos


def _wrap2d(pos, u1, u2):
    B = np.array([u1[:2], u2[:2]]).T
    fr = np.linalg.solve(B, pos[:, :2].T).T % 1.0
    out = pos.copy()
    out[:, :2] = fr @ np.array([u1[:2], u2[:2]])
    return out


def n_layers_for(d, grain_min=GRAIN_MIN_A):
    return int(math.ceil(grain_min / d - 1e-9))


# ─────────────────────────────── 쌍결정 ───────────────────────────────
def assemble(syms, pos1, u1, u2, nd, variant, t, delta):
    """알갱이 1 (z ∈ [0, nd)) → 쌍결정 Atoms · 알갱이 표지 (0 · 1). 입계 1 가운데 = z 0 ≡ c · 입계 2 가운데 = c/2."""
    from ase import Atoms
    p1 = np.asarray(pos1, float)
    zmin, zmax = float(p1[:, 2].min()), float(p1[:, 2].max())
    t = np.asarray(t, float)
    p2 = p1.copy()
    if variant == "rot":
        p2[:, :2] = -p1[:, :2] + t[:2]
        p2[:, 2] = p1[:, 2] + nd + delta
    elif variant == "ref":
        p2[:, :2] = p1[:, :2] + t[:2]
        p2[:, 2] = -p1[:, 2] + nd + delta + zmax + zmin
    else:
        raise SlabError(f"모르는 꼴 {variant}")
    c = 2.0 * (nd + delta)
    mid1 = 0.5 * (zmax + zmin - nd - delta)
    P = np.vstack([p1, p2])
    P[:, 2] = (P[:, 2] - mid1) % c
    P = _wrap2d(P, u1, u2)
    cell = np.array([u1, u2, [0.0, 0.0, c]])
    at = Atoms(list(syms) + list(syms), positions=P, cell=cell, pbc=True)
    lab = np.array([0] * len(syms) + [1] * len(syms))
    return at, lab


# ─────────────────────────────── 점검 ───────────────────────────────
def check_stoich(atoms, labels):
    """① 알갱이마다 Li₆PS₅Cl × n · 두 알갱이 n 같음."""
    el = np.array(atoms.get_chemical_symbols())
    ns, flags = [], []
    for g in (0, 1):
        cnt = {e: int(np.sum((el == e) & (labels == g))) for e in FU}
        n = cnt["P"]
        if any(cnt[e] != n * FU[e] for e in FU) or int(np.sum(labels == g)) != n * sum(FU.values()):
            flags.append(f"알갱이 {g + 1} 조성 {cnt} ≠ Li₆PS₅Cl × {n}")
        ns.append(n)
    if ns[0] != ns[1]:
        flags.append(f"두 알갱이 화학식 수 {ns[0]} ≠ {ns[1]}")
    return {"ok": not flags, "n_fu": ns, "flags": flags}


def check_ps4(atoms, labels, units=None):
    """① P 와 S 넷은 같은 알갱이 · S 는 P 하나에만 (3 축 주기 · R_PS 2.5 Å) · units = se_sym_slab.ps4_units 결과 (다시 안 셈)."""
    flags = []
    if units is None:
        try:
            units, _ = S.ps4_units(atoms)
        except SlabError as e:
            return {"ok": False, "flags": [str(e)]}
    owner = {}
    for p, lst in units.items():
        for j, _, _ in lst:
            if j in owner and owner[j] != p:
                flags.append(f"S{j} 가 P{owner[j]} · P{p} 둘에 걸린다")
            owner[j] = p
            if labels[j] != labels[p]:
                flags.append(f"PS₄ (P{p}) 의 S{j} 가 다른 알갱이")
    return {"ok": not flags, "n_units": len(units), "flags": flags[:6]}


def grain_ok(syms, pos, u1, u2):
    """① 알갱이 하나만 (위아래 진공 10 Å · pbc T,T,F) — 화학식 단위째 (stoich_ok) · P 마다 S 넷 · S 는 P 하나에만 (ps4_ok).
    맞붙은 다른 알갱이의 S 를 세지 않는다 · 평면 아닌 자르기의 S 가 0 아래로 나와도 되게 z 를 옮겨 센다 (진공 방향 주기 없음 · 옮겨도 같다)."""
    from ase import Atoms
    p = np.asarray(pos, float).copy()
    p[:, 2] += 10.0 - float(p[:, 2].min())
    g = Atoms(list(syms), positions=p, cell=[u1, u2, [0.0, 0.0, float(p[:, 2].max()) + 10.0]], pbc=(True, True, False))
    cnt = {e: list(syms).count(e) for e in FU}
    n = cnt["P"]
    sto = all(cnt[e] == n * FU[e] for e in FU) and len(syms) == n * sum(FU.values())
    flags = [] if sto else [f"조성 {cnt} ≠ Li₆PS₅Cl × {n}"]
    ps4 = True
    try:
        units, _ = S.ps4_units(g)
        seen = {}
        for pp, lst in units.items():
            for j, _, _ in lst:
                if j in seen:
                    flags.append(f"S{j} 가 P{seen[j]} · P{pp} 둘에 걸린다")
                    ps4 = False
                seen[j] = pp
    except SlabError as e:
        flags.append(str(e))
        ps4 = False
    return {"ok": sto and ps4, "stoich_ok": sto, "ps4_ok": ps4, "n_fu": n, "flags": flags[:4]}


def unwrap_grains(atoms, labels):
    """알갱이 표지로 z 를 펼친다 — 알갱이 1 ∈ [−c/4, 3c/4) · 알갱이 2 ∈ [c/4, 5c/4) (입계 1 = 셀 경계 · 입계 2 = c/2 ·
    gb_theta_uma.unwrap_grains 와 같은 식)."""
    c = float(atoms.cell.array[2, 2])
    z = atoms.positions[:, 2].astype(float).copy()
    lab = np.asarray(labels)
    m1, m2 = lab == 0, lab == 1
    z[m1] = np.mod(z[m1] - c / 4 + c / 2, c) - c / 2 + c / 4
    z[m2] = np.mod(z[m2] - 3 * c / 4 + c / 2, c) - c / 2 + 3 * c / 4
    return z


def dipole_open(atoms, labels=None):
    """③ 열린 상태 (셀 경계 입계를 연 판) 의 형식 전하 쌍극자 p_z / A (e/Å) · 전하 합.
    labels (알갱이 표지) 를 주면 z 를 unwrap_grains 로 펼친다 — 우리가 짓는 쌍결정 (평면 아닌 자르기의 S 가 셀 경계를 넘어도 제 알갱이 쪽 ·
    rot = 알갱이 쌍극자 × 2 · ref = 0) · 없으면 z ∈ [0, c) 데카르트 그대로 (주어진 쌍결정 · Xie — 셀 경계가 깨끗한 틈일 때만 펼친 값과 같다)."""
    q = np.array([FORMAL[e] for e in atoms.get_chemical_symbols()], float)
    c = atoms.cell.array[2, 2]
    z = (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * c if labels is None else unwrap_grains(atoms, labels)
    A = float(np.linalg.norm(np.cross(atoms.cell.array[0], atoms.cell.array[1])))
    return {"pz_per_A_e_A": float((q * z).sum() / A), "charge": float(q.sum()),
            "ok": abs(q.sum()) < 1e-9 and abs((q * z).sum() / A) <= DIPOLE_MAX}


def overlap_min(atoms, labels):
    """⑤ 다른 알갱이 원자쌍 최소 거리 (3 축 주기)."""
    from ase.neighborlist import neighbor_list
    i, j, dd = neighbor_list("ijd", atoms, OVERLAP_MIN + 1.0)
    m = labels[i] != labels[j]
    return float(dd[m].min()) if m.any() else float("inf")


def _plane_ops(u1, u2, tol=1e-4):
    """면내 격자 (u1, u2) 의 점군 — 정수 행렬 (성분 −1 · 0 · 1) 이 거리를 지키는 것만 → 2×2 직교 행렬 목록."""
    B = np.array([u1[:2], u2[:2]]).T
    Bi = np.linalg.inv(B)
    ops = []
    for a, b, c_, d_ in product((-1, 0, 1), repeat=4):
        Mi = np.array([[a, b], [c_, d_]], float)
        if abs(abs(np.linalg.det(Mi)) - 1.0) > 1e-9:
            continue
        W = B @ Mi @ Bi
        if np.abs(W.T @ W - np.eye(2)).max() < tol:
            ops.append(W)
    return ops


def op_class(W2, wz):
    det = float(np.linalg.det(W2))
    ang = math.degrees(math.atan2(W2[1, 0], W2[0, 0])) % 360.0
    ident = np.allclose(W2, np.eye(2), atol=1e-6)
    neg = np.allclose(W2, -np.eye(2), atol=1e-6)
    if wz > 0:
        if ident:
            return "이동 (c/2 + 면내)"
        if det > 0:
            n = int(round(360.0 / ang)) if ang > 1e-6 else 1
            return "2₁ 나사 (법선)" if neg else f"{n} 회 나사 (법선)"
        return "미끄럼 거울 (법선을 품은 면)"
    if ident:
        return "입계면 거울 + 이동"
    if neg:
        return "반전 + 이동"
    if det < 0:
        return "면내 2 회축 + 이동"
    return "회전반전 (법선)"


def equal_gb(atoms, z1=0.0, z2=None, tol=TOL_EQ, tol_plane=TOL_PLANE):
    """④ 입계 1 면 (z1) → 입계 2 면 (z2) 으로 보내고 원자마다 tol 안에서 구조를 자기 자신으로 보내는 (W | τ) 를 찾는다.
    W = W∥ ⊕ (±1) (면내 격자 점군 전부) · τ = 가장 드문 원소의 첫 원자를 같은 원소 원자마다 잇는다 (자리 가정 없음).
    반환 {ok, op (꼴), W, tau, dev_A (성립한 연산의 최대 어긋남), best (안 되면 가장 가까운 것), n_tried}."""
    cell = atoms.cell.array
    c = cell[2, 2]
    z2 = c / 2.0 if z2 is None else z2
    X = atoms.positions.copy()
    el = np.array(atoms.get_chemical_symbols())
    inv = np.linalg.inv(cell)
    groups = {e: np.where(el == e)[0] for e in sorted(set(el))}     # 이름 순 — 수가 같은 원소 (P · Cl) 의 기준 원소가 실행마다 안 바뀐다 (문자열 해시 순서 무관)
    anc_el = min(groups, key=lambda e: len(groups[e]))
    a0 = groups[anc_el][0]

    def dev_of(Y, idx):
        d = Y[:, None, :] - X[idx][None, :, :]
        f = d @ inv
        f -= np.round(f)
        r = np.linalg.norm(f @ cell, axis=2)
        nn = r.argmin(axis=1)
        return float(r.min(axis=1).max()), len(set(nn.tolist())) == len(idx)

    best = None
    tried = 0
    for W2 in _plane_ops(cell[0], cell[1]):
        for wz in (1.0, -1.0):
            W = np.zeros((3, 3))
            W[:2, :2] = W2
            W[2, 2] = wz
            Y = X @ W.T
            for q in groups[anc_el]:
                tau = X[q] - Y[a0]
                img = (wz * z1 + tau[2] - z2) % c
                if min(img, c - img) > tol_plane:
                    continue
                tried += 1
                dv, bij = dev_of(Y[groups[anc_el]] + tau, groups[anc_el])
                if dv > max(tol, 0.5):
                    continue
                worst, allbij = 0.0, True
                for e, idx in groups.items():
                    dv, bij = dev_of(Y[idx] + tau, idx)
                    worst = max(worst, dv)
                    allbij = allbij and bij
                rec = {"op": op_class(W2, wz), "W": W.round(6).tolist(), "tau": tau.round(4).tolist(), "dev_A": round(worst, 4), "bijective": allbij}
                if best is None or worst < best["dev_A"]:
                    best = rec
                if worst <= tol and allbij:
                    return {"ok": True, **rec, "n_tried": tried}
    return {"ok": False, "op": None, "dev_A": None, "best": best, "n_tried": tried}


def rmsd_match(A, B, cell2):
    """⑬ 원소별 대응 (헝가리안) 의 RMSD — 면내 최소상 · z 는 펼친 그대로 (Å)."""
    from scipy.optimize import linear_sum_assignment
    u1, u2 = cell2
    Bm = np.array([u1[:2], u2[:2]]).T
    Bi = np.linalg.inv(Bm)
    ea, eb = np.array(A.get_chemical_symbols()), np.array(B.get_chemical_symbols())
    tot, n = 0.0, 0
    for e in set(ea):
        ia, ib = np.where(ea == e)[0], np.where(eb == e)[0]
        if len(ia) != len(ib):
            return float("inf")
        d = A.positions[ia][:, None, :] - B.positions[ib][None, :, :]
        f = d[..., :2] @ Bi.T
        f -= np.round(f)
        d[..., :2] = f @ Bm.T
        D = (d ** 2).sum(axis=2)
        r, cidx = linear_sum_assignment(D)
        tot += float(D[r, cidx].sum())
        n += len(ia)
    return math.sqrt(tot / n)


# ─────────────────────────────── 주어진 쌍결정 (Xie 등) ───────────────────────────────
def _z_unwrapped(atoms):
    return (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * atoms.cell.array[2, 2]


def find_cuts(atoms, win=4.0):
    """이완된 쌍결정에서 두 입계 자리 찾기 — z ≈ 0 · c/2 둘레 ±win 의 원자 틈 쌍 가운데 두 알갱이가 다 화학량론 · PS₄ 온전한 것.
    반환 [{z1, z2, w1, w2, labels}] (좁은 틈 쪽이 넓은 순 · 없으면 빈 목록)."""
    c = atoms.cell.array[2, 2]
    z = _z_unwrapped(atoms)
    zs = np.sort(z)
    gaps = []
    for k in range(len(zs)):
        lo, hi = zs[k], (zs[k + 1] if k + 1 < len(zs) else zs[0] + c)
        if hi - lo > 0.05:
            gaps.append(((0.5 * (lo + hi)) % c, hi - lo))
    near = lambda g, ref: min(abs(g - ref), c - abs(g - ref)) <= win
    g1 = [g for g in gaps if near(g[0], 0.0)]
    g2 = [g for g in gaps if near(g[0], c / 2.0)]
    try:
        units, _ = S.ps4_units(atoms)
    except SlabError:
        return []
    out = []
    for a, wa in g1:
        for b, wb in g2:
            lab = np.where(((z - a) % c) < ((b - a) % c), 0, 1)
            if check_stoich(atoms, lab)["ok"] and check_ps4(atoms, lab, units)["ok"]:
                out.append({"z1": float(a), "z2": float(b), "w1": float(wa), "w2": float(wb), "labels": lab})
    out.sort(key=lambda r: -min(r["w1"], r["w2"]))
    return out


GIVEN_GATE_RULE = ("주어진 쌍결정 (Xie 셋 · 외부 이완 구조 · V1 · V2 · ⑬ 양성 기준) — ① 화학량론 · PS₄ 만 게이트 · ③ 쌍극자 · ④ 두 입계 같음은 기록만 "
                   "(개정 1 ③④_Xie) · 우리가 짓는 θ 쌍결정은 ①–④ 다 게이트 (enumerate_candidates)")


def check_given(path):
    """주어진 쌍결정 (Xie 셋 등) 의 ① · ③ · ④ — 셀 경계 = 여는 입계 (gb_rigid_separation 관례) · gate = ① 만 (③ · ④ 는 기록 · 개정 1 ③④_Xie)."""
    at = read_structure(path)
    cuts = find_cuts(at)
    rec = {"path": _rel(path), "sha256": _sha(path),
           "n_atoms": len(at), "area_A2": round(float(np.linalg.norm(np.cross(at.cell.array[0], at.cell.array[1]))), 3),
           "c_A": round(float(at.cell.array[2, 2]), 3), "n_cut_pairs": len(cuts)}
    rec["dipole_open_cell_boundary"] = dipole_open(at)
    if not cuts:
        rec.update({"stoich_ps4": {"ok": False, "flags": ["z≈0 · c/2 둘레에 화학량론 · PS₄ 온전한 절단 쌍이 없다"]}, "equal_gb": None})
    else:
        cu = cuts[0]
        rec["cuts"] = {"z1": round(cu["z1"], 3), "z2": round(cu["z2"], 3), "gap1_A": round(cu["w1"], 3), "gap2_A": round(cu["w2"], 3),
                       "n_fu": check_stoich(at, cu["labels"])["n_fu"]}
        rec["stoich_ps4"] = {"ok": True}
        rec["equal_gb"] = equal_gb(at, cu["z1"], cu["z2"])
    rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]), "rule": GIVEN_GATE_RULE, "gated": ["stoich_ps4"],
                   "record_only": ["dipole_open_cell_boundary", "equal_gb"]}
    return rec


# ─────────────────────────────── 후보 (①–⑤ + ④) ───────────────────────────────
def t_grid(u1, u2, step=T_STEP_MAX):
    n1 = int(math.ceil(np.linalg.norm(u1) / step - 1e-9))
    n2 = int(math.ceil(np.linalg.norm(u2) / step - 1e-9))
    return n1, n2, [(i, j, (i / n1) * np.asarray(u1) + (j / n2) * np.asarray(u2)) for i in range(n1) for j in range(n2)]


CUT_RULE = ("평면 아닌 자르기 (개정 1 ②) — 배정 높이 (PS₄ = P 의 z 로 통째 · 나머지 = 제 z) 로 나눈다 · z0 후보 = 한 주기 안 정렬한 배정 높이의 "
            f"이웃 사이 가운데 전부 (차 ≤ {H_TIE:g} Å 는 같은 높이 · 같은 나눔은 하나) · 틈 폭 문턱 없음 (겹침은 ⑤ 1.5 Å) · ① · ③ · ④ 를 넘는 것만 후보")


def count_summary(sets, variant, n_terms, n_grid):
    """(꼴) 의 개수 — 끝면 · 게이트별 통과 · 버린 까닭 · 후보 · 후보가 있는 끝면 · z 로 갈리는 후보 (δ 0 · δ 최대 · 기록만)."""
    rs = [r for r in sets if r["variant"] == variant]
    return {"terms": n_terms, "t_grid_n": n_grid,
            "pass_stoich": sum(1 for r in rs if r["stoich_ok"]),
            "pass_stoich_ps4": sum(1 for r in rs if r["stoich_ok"] and r["ps4_ok"]),
            "pass_stoich_ps4_dipole": sum(1 for r in rs if r["stoich_ok"] and r["ps4_ok"] and r["dipole_ok"]),
            "n_overlap": sum(r["n_overlap"] for r in rs), "n_unequal": sum(r["n_unequal"] for r in rs),
            "candidates": sum(len(r["translations"]) for r in rs),
            "terms_with_candidates": sum(1 for r in rs if r["translations"]),
            "terms_interpenetrating_delta0": sum(1 for r in rs if not r["separable_delta0"]),
            "candidates_separable_delta0": sum(len(r["translations"]) for r in rs if r["separable_delta0"]),
            "candidates_separable_delta_max": sum(len(r["translations"]) for r in rs if r["separable_delta_max"])}


def enumerate_candidates(bulk_atoms, key, variants=VARIANTS, grain_min=GRAIN_MIN_A, progress=None):
    """벌크 · 면 → 꼴 × 끝면 × 이동 후보 (① ② ③ ④ ⑤ 를 넘은 것 · 버린 까닭을 센다 · 0 이면 0). 에너지 없음."""
    bc = bulk_cells(bulk_atoms)
    p = PLANES[key]
    pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
    ob = oriented_bulk(bc["basis"], pc)
    n = n_layers_for(pc["d"], grain_min)
    nd = n * pc["d"]
    h, _ = assign_heights(ob)
    terms = terminations(ob, pc["d"], h=h)
    n1, n2, grid = t_grid(pc["u1"], pc["u2"])
    out = {"plane": key, "csl": csl_check(key), "bulk_fcc": bc["fcc"], "bulk_n_fu_cell": bc["n_fu"], "fcc_dev_A": bc["fcc_dev_A"],
           "u1": pc["u1"].tolist(), "u2": pc["u2"].tolist(), "d_A": pc["d"], "area_A2": pc["area"], "n_layers": n, "nd_A": nd,
           "n_atoms": 2 * n * len(bc["basis"]), "t_grid": [n1, n2], "gaps_A": list(GAPS), "cut_rule": CUT_RULE, "h_tie_A": H_TIE,
           "assign_heights_A": np.round(h, 8).tolist(), "terminations": terms, "sets": [],
           "s": pc["s"].tolist(), "oriented_bulk": {"symbols": ob.get_chemical_symbols(), "positions": ob.positions.round(8).tolist(),
                                                    "cell": ob.cell.array.round(10).tolist()}}
    for v in variants:
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            gk = grain_ok(syms, pos, pc["u1"], pc["u2"])
            at0, lab = assemble(syms, pos, pc["u1"], pc["u2"], nd, v, (0.0, 0.0, 0.0), 0.0)
            dp = dipole_open(at0, lab)                     # 꼴 · 끝면만으로 정해진다 (t · δ 와 무관 — 두 알갱이가 다 중성)
            g0 = float(pos[:, 2].min()) + nd - float(pos[:, 2].max())    # 두 입계의 z 틈 (δ 0 · 두 입계에 같다 · 음수 = 두 알갱이가 z 로 섞인다)
            rec = {"variant": v, "term": tm["id"], "z0_A": tm["z0"], "h_step_A": tm["h_step_A"], "n_ps4_straddle": tm["n_ps4_straddle"],
                   "stoich_ok": gk["stoich_ok"], "ps4_ok": gk["ps4_ok"], "dipole_e_per_A": round(dp["pz_per_A_e_A"], 6), "dipole_ok": dp["ok"],
                   "z_gap_delta0_A": round(g0, 6), "separable_delta0": g0 > SEP_MIN, "separable_delta_max": g0 + max(GAPS) > SEP_MIN,
                   "grain1": {"symbols": syms, "positions": np.round(pos, 6).tolist()},
                   "translations": [], "n_overlap": 0, "n_unequal": 0, "ops": {}}
            if gk["ok"] and dp["ok"]:
                for i, j, t in grid:
                    at, lab = assemble(syms, pos, pc["u1"], pc["u2"], nd, v, t, 0.0)
                    ov = overlap_min(at, lab)
                    if ov < OVERLAP_MIN:
                        rec["n_overlap"] += 1
                        continue
                    eq = equal_gb(at)
                    if not eq["ok"]:
                        rec["n_unequal"] += 1
                        continue
                    rec["ops"][eq["op"]] = rec["ops"].get(eq["op"], 0) + 1
                    rec["translations"].append({"i": i, "j": j, "t_A": np.round(t, 6).tolist(), "overlap_min_A": round(ov, 3),
                                                "equal_op": eq["op"], "equal_dev_A": eq["dev_A"]})
            if progress:
                progress(v, tm["id"], len(rec["translations"]))
            out["sets"].append(rec)
    out["counts"] = {v: count_summary(out["sets"], v, len(terms), n1 * n2) for v in variants}
    return out


# ─────────────────────────────── selftest ───────────────────────────────
def _xie(name):
    return os.path.join(XIE_DIR, name + ".json")


def _xie_reconstruct(name, variant="rot"):
    """⑬ 양성 — Xie 아래 알갱이를 슬랩으로 · 같은 만들기 (꼴 · t 격자 ≤ 0.5 Å · δ 격자 0.25 Å) 의 후보 전부 가운데
    Xie 상태에 가장 가까운 것의 RMSD (원소별 대응). 먼저 P 만으로 후보를 줄이고 (가까운 4 점) 그다음 전 원자.
    슬랩 한 층 두께 d = 알갱이 안 P 층 간격 평균 (이완 구조라 벌크 d 가 없다) · nd = 층 수 × d · Xie c 와 가장 가까운 δ 두 점."""
    at = read_structure(_xie(name))
    cuts = find_cuts(at)
    if not cuts:
        return {"ok": False, "why": "절단 쌍 없음"}
    cu = cuts[0]
    c = at.cell.array[2, 2]
    u1, u2 = at.cell.array[0], at.cell.array[1]
    z = _z_unwrapped(at)
    lab = cu["labels"]
    g1 = np.where(lab == 0)[0]
    el = np.array(at.get_chemical_symbols())
    P1 = at.positions[g1].copy()
    P1[:, 2] = (z[g1] - cu["z1"]) % c
    zP = np.sort(P1[el[g1] == "P", 2])
    cl = [[zP[0]]]
    for x in zP[1:]:                                # P 층 (1 Å 안은 같은 층) — 층마다 P 가 여럿일 수 있다 (111_0.45 = 층마다 2)
        (cl[-1].append(x) if x - cl[-1][-1] < 1.0 else cl.append([x]))
    zc = [float(np.mean(v)) for v in cl]
    d = (zc[-1] - zc[0]) / (len(zc) - 1)
    nd = len(zc) * d
    syms = list(el[g1])
    zmin, zmax = P1[:, 2].min(), P1[:, 2].max()
    ref = at.copy()
    rp = ref.positions.copy()
    rp[:, 2] = (z - cu["z1"]) % c
    ref.positions = rp
    isP = np.array([e == "P" for e in el])
    refP = ref[isP]
    n1, n2, grid = t_grid(u1, u2)
    cand_d = sorted(GAPS, key=lambda g: abs(g - (c / 2.0 - nd)))[:2]

    def build(t, dd):
        bi, _ = assemble(syms, P1, u1, u2, nd, variant, t, dd)
        bp = bi.positions.copy()
        bp[:, 2] = bp[:, 2] + 0.5 * (zmax + zmin - nd - dd)     # 입계 1 가운데 0 → 슬랩 틀 (cut1 = 0) 로 되돌린다
        bi.positions = bp
        return bi
    rough = []
    for i, j, t in grid:
        for dd in cand_d:
            bi = build(t, dd)
            rough.append((rmsd_match(bi[np.array([e == "P" for e in bi.get_chemical_symbols()])], refP, (u1, u2)), i, j, dd))
    rough.sort()
    best = (float("inf"), None)
    for _, i, j, dd in rough[:4]:
        bi = build((i / n1) * u1 + (j / n2) * u2, dd)
        ri = rmsd_match(bi, ref, (u1, u2))
        if ri < best[0]:
            best = (ri, {"t_frac": [i / n1, j / n2], "delta_A": dd})
    return {"ok": best[0] <= RMSD_MAX, "rmsd_A": round(best[0], 4), "at": best[1], "n_layers": len(zc), "d_A": round(d, 4),
            "n_candidates": len(grid) * len(cand_d)}


def _selftest():
    import tempfile
    ok = bad = 0
    npn = {"P": 0, "N": 0}         # 양성 (P…) · 음성 (N…) 시험 수 — 이름 첫 글자
    t0 = time.time()

    def ck(name, cond, info=""):
        nonlocal ok, bad
        npn["N" if name.startswith("N") else "P"] += 1
        if cond:
            ok += 1
        else:
            bad += 1
            print(f"  FAIL {name} {info}", flush=True)
            if os.environ.get("GB_SELFTEST_FAILFAST"):
                raise SystemExit(1)

    # ── 양성 P1: Σ · 각 · 넓이 · 층 간격 · 원자 수 (카드 §1b · a 10.08 Å · Li 24g 시험 고정물로 셈)
    for k in ("111", "112", "210", "110", "100"):
        r = csl_check(k)
        ck(f"P1 Σ·각 {k}", r["ok"], r["flags"])
    bulk = scaled_cubic(read_structure(TEST_BULK), A_REF)
    bc = bulk_cells(bulk)
    ck("P1 시험 벌크 fcc 주기 (화학식 1)", bc["fcc"] and bc["n_fu"] == 1, (bc["fcc"], bc["n_fu"], bc["fcc_dev_A"]))
    for k in ("111", "112", "210", "110", "100"):
        p = PLANES[k]
        pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
        n = n_layers_for(pc["d"])
        ck(f"P1 넓이 {k}", abs(pc["area"] - p["area_A2"]) <= 0.1, round(pc["area"], 3))
        ck(f"P1 층 간격 {k}", abs(pc["d"] - p["d_A"]) <= 0.002, round(pc["d"], 4))
        ck(f"P1 원자 수 {k}", 2 * n * len(bc["basis"]) == p["n_atoms"], 2 * n * len(bc["basis"]))
        ck(f"P1 c ⟂ ab {k}", abs(pc["u1"][2]) < 1e-9 and abs(pc["u2"][2]) < 1e-9 and abs(pc["s"][2] - pc["d"]) < 1e-9)
    # ── 음성 N6: 틀린 Σ · 틀린 각
    ck("N6 틀린 Σ (111 에 5)", not csl_check("111", sigma=5)["ok"])
    ck("N6 틀린 Σ (210 에 3)", not csl_check("210", sigma=3)["ok"])
    ck("N6 틀린 각 (111 에 53.13)", not csl_check("111", angle=53.13)["ok"])
    ck("N6 틀린 축 (210 에 [1-10])", not csl_check("210", axis=(1, -1, 0))["ok"])
    # ── 양성 P2: Xie 셋 — ① 화학량론 · PS₄ (절단 찾기) · ④ (어느 연산 · 얼마) · ③ 쌍극자 — 이완 구조라 0.05 Å 는 111_0.45 만 넘는다 (보고)
    xie = {}
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        r = check_given(_xie(nm))
        xie[nm] = r
        ck(f"P2 Xie {nm} 화학량론 · PS₄ 절단 있음", r["n_cut_pairs"] >= 1, r.get("stoich_ps4"))
    e111 = xie["111_0.45"]["equal_gb"]
    ck("P2 Xie 111_0.45 ④ 통과 = 2₁ 나사 ≤ 0.05 Å", e111["ok"] and e111["op"] == "2₁ 나사 (법선)", e111)
    at10 = read_structure(_xie("010_0.25"))
    cu10 = find_cuts(at10)[0]
    e10 = equal_gb(at10, cu10["z1"], cu10["z2"], tol=0.2)
    ck("P2 Xie 010_0.25 ④ 은 0.2 Å 에서 (이완 구조) · 0.05 Å 에서는 못 넘음", e10["ok"] and not xie["010_0.25"]["equal_gb"]["ok"], (e10, xie["010_0.25"]["equal_gb"]))
    e110 = equal_gb(read_structure(_xie("110_0.47")), tol=1.0)
    ck("P2 Xie 110_0.47 두 입계가 1 Å 안에서도 같지 않다 (보고 · 카드 ⑬ 과 어긋남)", not e110["ok"] and not xie["110_0.47"]["equal_gb"]["ok"], e110)
    for nm in ("010_0.25", "111_0.45"):
        ck(f"P2 Xie {nm} ③ 쌍극자 통과", xie[nm]["dipole_open_cell_boundary"]["ok"], xie[nm]["dipole_open_cell_boundary"])
    ck("P2 Xie 110_0.47 ③ 쌍극자 걸림 (+0.014 e/Å · 보고)", not xie["110_0.47"]["dipole_open_cell_boundary"]["ok"])
    for nm in ("010_0.25", "111_0.45", "110_0.47"):           # 개정 1 ③④_Xie — 주어진 쌍결정은 ① 화학량론 · PS₄ 만 게이트 · ③ · ④ 는 기록만
        g = xie[nm]["gate"]
        ck(f"P2 Xie {nm} 게이트 = ① 만 (통과) · ③ · ④ 는 기록만", g["ok"] and g["gated"] == ["stoich_ps4"]
           and set(g["record_only"]) == {"dipole_open_cell_boundary", "equal_gb"}, g)
    ck("P2 Xie 110_0.47 ③ · ④ 가 걸려도 게이트 통과 (기록만 · 개정 1 ③④_Xie)", xie["110_0.47"]["gate"]["ok"]
       and not xie["110_0.47"]["equal_gb"]["ok"] and not xie["110_0.47"]["dipole_open_cell_boundary"]["ok"])
    # ── 양성 P3: Xie 재현 — 같은 만들기 (rot · t 격자 ≤ 0.5 Å · δ 격자 0.25 Å) 의 가장 가까운 후보 RMSD ≤ 0.4 Å
    rec = {}
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        rec[nm] = _xie_reconstruct(nm, "rot")
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        ck(f"P3 Xie 재현 {nm} (rot · 가장 가까운 후보 RMSD ≤ 0.4)", rec[nm]["ok"], rec[nm])
    # ── 음성 N7: 반사 꼴로는 Xie 010 이 안 나와야 한다 (RMSD > 0.4)
    r = _xie_reconstruct("010_0.25", "ref")
    ck("N7 Xie 010 을 ref 로 재현 못 함", not r["ok"], r)
    # ── 음성 N1–N5 (Xie 010 을 깨뜨린다)
    at = read_structure(_xie("010_0.25"))
    cu = find_cuts(at)[0]
    lab = cu["labels"]
    el = np.array(at.get_chemical_symbols())
    li = int(np.where(el == "Li")[0][0])
    a1 = at.copy()
    del a1[li]
    ck("N1 원자 하나 뺀 셀 → ① 걸림", not check_stoich(a1, np.delete(lab, li))["ok"])
    ck("N1 원자 하나 뺀 셀 → 절단 쌍 없음", not find_cuts(a1))
    with tempfile.TemporaryDirectory() as T:
        pj = os.path.join(T, "xie010_minus_li.json")
        json.dump({"relaxed_structures": structure_dict(a1)}, open(pj, "w", encoding="utf-8"))
        rg = check_given(pj)
        ck("N1 원자 하나 뺀 Xie 010 → 주어진 쌍결정 게이트 (①) 걸림", not rg["gate"]["ok"], rg["gate"])
    units, _ = S.ps4_units(at)
    p0 = next(iter(units))
    lab2 = lab.copy()
    lab2[units[p0][0][0]] = 1 - lab2[units[p0][0][0]]
    ck("N2 PS₄ 를 깬 절단 → ① PS₄ 걸림", not check_ps4(at, lab2)["ok"])
    a3 = at.copy()
    pp = a3.positions.copy()
    k3 = int(np.where((el == "Li") & (lab == 0))[0][0])
    pp[k3, 2] += 3.0
    a3.positions = pp
    ck("N3 극성 (Li 3 Å 옮김) → ③ 걸림", not dipole_open(a3)["ok"], dipole_open(a3))
    ck("N3 양성 대조 Xie 010 → ③ 통과", dipole_open(at)["ok"])
    # N4 겹침: 알갱이 2 원자 하나를 알갱이 1 맨 위 원자 위 1.2 Å 로 (문턱 1.5 와 돌연변이 0.5 사이)
    a4 = at.copy()
    pp = a4.positions.copy()
    g2 = lab == 1
    zr = (_z_unwrapped(at) - cu["z1"]) % at.cell.array[2, 2]
    top1 = int(np.where(lab == 0)[0][np.argmax(zr[lab == 0])])
    bot2 = int(np.where(g2)[0][np.argmin(zr[g2])])
    pp[bot2] = pp[top1] + np.array([0.0, 0.0, 1.2])     # 알갱이 2 원자 하나를 알갱이 1 맨 위 원자 바로 위 1.2 Å 로 (문턱 1.5 와 0.5 사이)
    a4.positions = pp
    ov4 = overlap_min(a4, lab)
    ck("N4 겹친 이동 (1.2 Å) → ⑤ 걸림", abs(ov4 - 1.2) < 1e-6 and ov4 < OVERLAP_MIN, ov4)
    ck("N4 양성 대조 Xie 010 → ⑤ 통과", overlap_min(at, lab) >= OVERLAP_MIN, overlap_min(at, lab))
    # N5 두 입계가 다른 배치 (Xie 111_0.45 = 0.05 Å 에서 나사로 통과하는 쌍결정을 깨뜨린다) → ④ 걸림
    a11 = read_structure(_xie("111_0.45"))
    cu11 = find_cuts(a11)[0]
    l11 = cu11["labels"]
    e11 = np.array(a11.get_chemical_symbols())
    a5 = a11.copy()
    pp = a5.positions.copy()
    pp[l11 == 1, 2] += 0.3
    a5.positions = pp
    ck("N5 두 입계 다름 (알갱이 2 z +0.3 · 틈 −0.3 / +0.3) → ④ 걸림", not equal_gb(a5, cu11["z1"], cu11["z2"])["ok"])
    a5b = a11.copy()
    pp = a5b.positions.copy()
    kk = int(np.where((e11 == "Li") & (l11 == 1))[0][0])
    pp[kk, 0] += 0.3
    a5b.positions = pp
    ck("N5 한 입계 쪽 Li 하나 0.3 Å → ④ 걸림", not equal_gb(a5b, cu11["z1"], cu11["z2"])["ok"])
    # 유도 확인 (조정 에이전트 12-08): rot 쌍정은 알갱이 2 를 면내로 아무만큼 밀어도 2₁ 나사로 같음이 남는다 (양성)
    a5c = a11.copy()
    pp = a5c.positions.copy()
    pp[l11 == 1, :2] += np.array([0.37, -0.81])
    a5c.positions = pp
    a5c.wrap()
    r5c = equal_gb(a5c, cu11["z1"], cu11["z2"])
    ck("P4 알갱이 2 면내 임의 이동 → ④ 그대로 (2₁ 나사)", r5c["ok"] and r5c["op"] == "2₁ 나사 (법선)", r5c)
    # ── 개정 1 ① 벌크 = comp1 V0 — 읽기 (파일 sha256 · 격자 그대로) · 거부 (sha256 다름 · 격자 없음 · 없는 파일 · 옛 시험 벌크)
    cb, cinfo = read_bulk()
    ck("P10 comp1 V0 읽기 = sha256 · 52 원자 · Li₂₄P₄S₂₀Cl₄ · 입방 a 10.0551 Å (파일 격자 그대로)", cinfo["sha256"] == COMP1_SHA256
       and cinfo["n_atoms"] == 52 and cinfo["composition"] == {"Cl": 4, "Li": 24, "P": 4, "S": 20} and abs(cinfo["a_A"] - 10.055096) < 1e-4
       and all(abs(x - 90.0) < 1e-6 for x in cinfo["cellpar"][3:]) and max(cinfo["cellpar"][:3]) - min(cinfo["cellpar"][:3]) < 1e-6, cinfo)
    cbc = bulk_cells(cb)
    ck("P10 comp1 fcc 주기 · 원시 화학식 1 · 바탕 13 원자", cbc["fcc"] and cbc["n_fu"] == 1 and len(cbc["basis"]) == 13,
       (cbc["fcc"], cbc["n_fu"], cbc["fcc_dev_A"]))

    def _refused(f):
        try:
            f()
        except BulkRefuse:
            return True
        return False
    with tempfile.TemporaryDirectory() as T:
        L = open(COMP1_BULK, encoding="utf-8").read().split("\n")
        m = re.search(r"\d(?=\s)", L[2])
        p_edit = os.path.join(T, "comp1_edit.xyz")
        open(p_edit, "w", encoding="utf-8").write("\n".join(L[:2] + [L[2][:m.start()] + str((int(m.group()) + 1) % 10) + L[2][m.end():]] + L[3:]))
        ck("N10 숫자 하나 고친 comp1 → 거부 (sha256)", _refused(lambda: read_bulk(p_edit)))
        ck("N10 대조: 같은 파일 · sha 대조 끔 (want_sha None · 시험만) → 읽힘", not _refused(lambda: read_bulk(p_edit, None)))
        p_nolat = os.path.join(T, "comp1_nolat.xyz")
        open(p_nolat, "w", encoding="utf-8").write("\n".join([L[0], re.sub(r'pbc="[^"]*"\s*', "", re.sub(r'Lattice="[^"]*"\s*', "", L[1]))] + L[2:]))
        ck("N10 격자 지운 comp1 (sha 대조 끔) → 거부 (격자를 어림하지 않는다)", _refused(lambda: read_bulk(p_nolat, None)))
        ck("N10 없는 파일 → 거부", _refused(lambda: read_bulk(os.path.join(T, "none.xyz"))))
    ck("N10 옛 시험 벌크 (cif · Li 24g 이상 모형) → 거부 (카드 벌크 아님)", _refused(lambda: read_bulk(TEST_BULK)))

    # ── 개정 1 ② 평면 아닌 자르기 (comp1 · 다섯 면) — 배정 높이 · 끝면 · 나눔 · 알갱이 ①
    def _heights_brute(ob):
        """배정 높이를 따로 셈 — S 마다 (−3…3)³ 상의 P 를 다 훑어 R_PS 안 P 상 하나 → 그 z · 둘 이상이면 None · 없으면 (자유 S) 제 z."""
        el = np.array(ob.get_chemical_symbols())
        pos, cell = ob.positions, ob.cell.array
        hb = pos[:, 2].astype(float).copy()
        shifts = np.array(list(product(range(-3, 4), repeat=3)), float) @ cell
        for j in np.where(el == "S")[0]:
            hits = [pos[p] + s for p in np.where(el == "P")[0] for s in shifts if np.linalg.norm(pos[p] + s - pos[j]) < S.R_PS]
            if len(hits) > 1:
                return None
            if hits:
                hb[j] = float(hits[0][2])
        return hb

    def _cuts_ok(h, d, z0s):
        """높이 틈 (이웃 배정 높이 차 > H_TIE · 주기 끝 → 처음 포함) 마다 z0 가 꼭 하나 · 그 틈의 가운데 (terminations 와 따로 셈)."""
        v = np.sort(np.mod(np.asarray(h, float), d))
        gaps_ = [(float(v[i]), float(v[i + 1]) if i + 1 < len(v) else float(v[0]) + d) for i in range(len(v))]
        gaps_ = [(a_, b_) for a_, b_ in gaps_ if b_ - a_ > H_TIE]
        hit = [0] * len(gaps_)
        for z in z0s:
            for gi, (a_, b_) in enumerate(gaps_):
                for zc in (float(z) % d, float(z) % d + d):
                    if a_ < zc < b_:
                        if abs(zc - 0.5 * (a_ + b_)) > 1e-9:
                            return False
                        hit[gi] += 1
        return len(z0s) == len(gaps_) and all(x == 1 for x in hit)
    cpcs = {}
    for k in PLANES:
        pc = plane_cell(cbc["prim"], cbc["conv"], PLANES[k]["hkl"])
        ob = oriented_bulk(cbc["basis"], pc)
        n = n_layers_for(pc["d"])
        h, _ = assign_heights(ob)
        cpcs[k] = (pc, ob, h, n)
        hb = _heights_brute(ob)
        ck(f"P11 {k} 배정 높이 = PS₄ 의 S 는 붙은 P 상의 z · 나머지는 제 z (상 전수 훑기와 같다)", hb is not None and np.allclose(h, hb, atol=1e-9))
        terms = terminations(ob, pc["d"], h=h)
        ck(f"P11 {k} 끝면 z0 = 높이 틈마다 하나 · 틈 가운데 (따로 셈)", _cuts_ok(h, pc["d"], [t["z0"] for t in terms]), len(terms))
        ck(f"P11 {k} 나눔 표지가 다 다르다 (같은 나눔은 하나)", len({tuple(t["k0"]) for t in terms}) == len(terms))
        good = len(terms) >= 1
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            g = grain_ok(syms, pos, pc["u1"], pc["u2"])
            good = good and g["stoich_ok"] and g["ps4_ok"] and len(syms) == n * len(ob)
        ck(f"P11 {k} 끝면 ≥ 1 · 모두 알갱이 ① 통과 (화학식째 · PS₄ 통째 · 옛 평면 자르기는 112 · 210 에서 0)", good, len(terms))
    # 음성 N11: 평면 자르기 (h = 제 z) 로 PS₄ 하나의 P 와 맨 위 S 사이를 자르면 PS₄ 가 갈린다 · 같은 z0 를 배정 높이로 자르면 통째
    pc, ob, h, n = cpcs["111"]
    units, _ = S.ps4_units(ob)
    p0 = next(iter(units))
    zbad = 0.5 * (ob.positions[p0, 2] + max(ob.positions[j, 2] + float((np.asarray(sh) @ ob.cell.array)[2]) for j, sh, _ in units[p0]))
    syms, pos = make_grain(ob, pc, n, zbad, h=ob.positions[:, 2])
    gbad = grain_ok(syms, pos, pc["u1"], pc["u2"])
    ck("N11 평면 자르기 (h = 제 z) 가 PS₄ 를 가르면 → ① PS₄ 걸림 (화학량론은 맞음)", gbad["stoich_ok"] and not gbad["ps4_ok"], gbad)
    syms, pos = make_grain(ob, pc, n, zbad, h=h)
    ck("N11 대조: 같은 z0 를 배정 높이로 자르면 → ① 통과 (PS₄ 통째)", grain_ok(syms, pos, pc["u1"], pc["u2"])["ok"])

    # ── ③ 쌍극자 = 알갱이 표지로 펼친 z (rot = 알갱이 쌍극자 × 2 · ref = 0) · 입계 1 z 틈 (펼친 z) — 다섯 면 · 모든 끝면
    #    (셀 경계로 감은 z 는 ref 에서는 거울 짝이라 같고 · rot 에서는 섞인 끝면에서 값이 달라진다 — comp1 에서 rot 은 어느 쪽이든 ③ 이 걸린다)
    gap_ref, dip_ref, mixed, refsame = {}, {}, False, True
    for k in PLANES:
        pc, ob, h, n = cpcs[k]
        nd = n * pc["d"]
        okd = True
        for tm in terminations(ob, pc["d"], h=h):
            syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
            q = np.array([FORMAL[e] for e in syms], float)
            pg = float((q * pos[:, 2]).sum() / pc["area"])                 # 알갱이 하나의 쌍극자 (자른 z 그대로 · 중성이라 원점 무관)
            ar, lr = assemble(syms, pos, pc["u1"], pc["u2"], nd, "rot", (0.0, 0.0, 0.0), 0.0)
            af, lf = assemble(syms, pos, pc["u1"], pc["u2"], nd, "ref", (0.0, 0.0, 0.0), 0.0)
            okd = okd and abs(dipole_open(ar, lr)["pz_per_A_e_A"] - 2.0 * pg) < 1e-8 and abs(dipole_open(af, lf)["pz_per_A_e_A"]) < 1e-8
            zu = unwrap_grains(af, lf)
            gap_ref[(k, tm["id"])] = float(zu[lf == 0].min() + af.cell.array[2, 2] - zu[lf == 1].max())
            dip_ref[(k, tm["id"])] = 2.0 * pg
            mixed = mixed or abs(dipole_open(ar)["pz_per_A_e_A"] - 2.0 * pg) > 1e-6
            refsame = refsame and abs(dipole_open(af)["pz_per_A_e_A"]) < 1e-8
        ck(f"P12 {k} ③ rot = 알갱이 쌍극자 × 2 · ref = 0 (모든 끝면 · 표지로 펼친 z)", okd)
    ck("P12 셀 경계로 감은 z 는 섞인 끝면에서 rot 값이 달라진다 — 표지로 펼치는 까닭이 comp1 에 있다", mixed)
    ck("P12 ref 는 감은 z 로도 0 (입계 1 을 가로지르는 원자가 거울 짝 · 기록)", refsame)
    ck("P12 (111) 에 두 알갱이가 z 로 섞인 끝면이 있다 (입계 1 z 틈 < 0 · 기록만)", any(g < 0 for (k, _), g in gap_ref.items() if k == "111"))
    # comp1 rot ④ = 2₁ 나사 (평면 아닌 끝면에서도) · (111) ref ④ 안 됨 (극성 면)
    for k in ("111", "100"):
        pc, ob, h, n = cpcs[k]
        tm = terminations(ob, pc["d"], h=h)[0]
        syms, pos = make_grain(ob, pc, n, tm["z0"], h=h)
        n1, n2, grid = t_grid(pc["u1"], pc["u2"])
        ck(f"P5 {k} comp1 t 격자 간격 ≤ 0.5 Å", np.linalg.norm(pc["u1"]) / n1 <= T_STEP_MAX + 1e-9 and np.linalg.norm(pc["u2"]) / n2 <= T_STEP_MAX + 1e-9)
        a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "rot", grid[len(grid) // 3][2], 0.5)
        e = equal_gb(a)
        ck(f"P5 {k} comp1 rot ④ = 2₁ 나사 (평면 아닌 끝면)", e["ok"] and e["op"] == "2₁ 나사 (법선)", e)
        if k == "111":
            a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "ref", grid[len(grid) // 3][2], 0.5)
            ck("P5 111 comp1 ref ④ 안 됨 (극성 면)", not equal_gb(a)["ok"])

    # ── 개정 1 후보_0 — comp1 (111) 개수 기록 (구조만) · 0 이면 0 으로 · Σ3 (111) 0 = 판정 못 함 (사용자에게)
    with tempfile.TemporaryDirectory() as T:
        crec = counts_run(T, ("111",))
        s3 = crec.get("sigma3_111") or {}
        n111 = s3.get("candidates")
        ck("P13 Σ3 (111) 후보 0 을 0 으로 적는다 · '판정 못 함 → 사용자' 표지 (개정 1 후보_0)", n111 == 0 and "판정 못 함" in s3.get("note", ""), s3)
        sets = crec["planes"]["111"]["sets"]
        ck("P13 (111) 18 묶음 (2 꼴 × 9 끝면) · rot ③ 다 걸림 · ref ③ 다 통과 (|p| < 1e-9)", len(sets) == 18
           and all(not r["dipole_ok"] for r in sets if r["variant"] == "rot")
           and all(r["dipole_ok"] and abs(r["dipole_e_per_A"]) < 1e-9 for r in sets if r["variant"] == "ref"), len(sets))
        cr = crec["planes"]["111"]["counts"]["ref"]
        ck("P13 (111) ref 버린 까닭 합 = 끝면 × t 격자 (겹침 + 다름 + 후보 = 9 × 225)",
           cr["n_overlap"] + cr["n_unequal"] + cr["candidates"] == cr["terms"] * cr["t_grid_n"] == 9 * 225, cr)
        ck("P13 (111) 기록한 z 틈 (δ 0) = 펼친 입계 1 틈 (끝면마다)", all(abs(r["z_gap_delta0_A"] - gap_ref[("111", r["term"])]) < 2e-6 for r in sets))
        ck("P13 (111) 기록한 rot 쌍극자 = 알갱이 쌍극자 × 2 (표지로 펼친 z · 끝면마다)",
           all(abs(r["dipole_e_per_A"] - dip_ref[("111", r["term"])]) < 2e-6 for r in sets if r["variant"] == "rot"))
        hdr = open(os.path.join(T, "counts.csv"), encoding="ascii").read().splitlines()
        ck("P13 counts.csv ASCII · 머리 = COUNT_CSV_COLS · 18 줄", hdr[0].split(",") == list(COUNT_CSV_COLS) and len(hdr) == 19, len(hdr))
        js = json.load(open(os.path.join(T, "counts.json"), encoding="utf-8"))
        ck("P13 counts.json = 벌크 sha256 · 개정 1 · 도구 sha256 둘 · 에너지 칸 없음", js["bulk"]["sha256"] == COMP1_SHA256 and js["amendment"] == AMEND1
           and len(js["tool_sha256"]) == 2 and "energy" not in json.dumps(js).lower(), js["bulk"])
    ck("P6 ⑥ 간격 격자 −0.5 … +1.5 (0.25 · 9 점)", GAPS == (-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5))
    with tempfile.TemporaryDirectory() as T:   # SHA256SUMS 줄 — 실행기가 이 줄로 후보 파일을 대조한다
        for nm, tx in (("candidates_111.json", "a"), ("candidates_100.json", "b"), ("candidates_111.json", "c")):
            open(os.path.join(T, nm), "w").write(tx)
            _update_sums(T, nm, _sha(os.path.join(T, nm)))
        L = open(os.path.join(T, "SHA256SUMS")).read().splitlines()
        r = subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=T, capture_output=True, text=True)
        ck("P9 SHA256SUMS = 면마다 한 줄 · 다시 만들면 그 줄만 바뀜 · sha256sum -c 통과", len(L) == 2 and r.returncode == 0
           and L[1].split()[0] == _sha(os.path.join(T, "candidates_111.json")), (L, r.stdout))
        open(os.path.join(T, "candidates_100.json"), "a").write("!")
        ck("N9 파일을 바꾸면 sha256sum -c 가 걸린다", subprocess.run(["sha256sum", "-c", "--quiet", "SHA256SUMS"], cwd=T, capture_output=True).returncode != 0)
    print(f"selftest {ok}/{ok + bad} · 양성 {npn['P']} · 음성 {npn['N']} · {time.time() - t0:.0f} s")
    for nm in ("010_0.25", "111_0.45", "110_0.47"):
        r = xie[nm]
        print(f"  Xie {nm}: ④ {(r.get('equal_gb') or {}).get('op')} · 어긋남 {(r.get('equal_gb') or {}).get('dev_A')} Å · "
              f"③ p_z/A {r['dipole_open_cell_boundary']['pz_per_A_e_A']:+.4f} e/Å · 재현 RMSD {rec[nm].get('rmsd_A')} Å")
    print(f"  comp1 V0 Σ3 (111) 후보 {n111} — 0 이면 V3 · V3b 판정 못 함 → 사용자에게 묻는다 (개정 1 후보_0)")
    return 0 if bad == 0 else 1


# ─────────────────────────────── 돌연변이 ───────────────────────────────
def _mutants(names=None):
    """돌연변이마다 tools/wad 를 임시 폴더에 복사해 한 자리를 바꾸고 selftest 가 빨간불 (0 아닌 종료) 인지 (build_a5_vasp_package 꼴)."""
    import tempfile
    todo = [m for m in MUTANTS if not names or any(m[0].startswith(x) for x in names)]
    rows = []
    for name, old, new in todo:
        with tempfile.TemporaryDirectory() as T:
            os.makedirs(os.path.join(T, "tools"))
            shutil.copytree(HERE, os.path.join(T, "tools", "wad"), ignore=shutil.ignore_patterns("__pycache__"))
            os.symlink(os.path.join(REPO, "db"), os.path.join(T, "db"))
            p = os.path.join(T, "tools", "wad", "gb_csl_bicrystal.py")
            src = open(p, encoding="utf-8").read()
            code, sep, table = src.partition("\nMUTANTS = (")
            if code.count(old) != 1:
                rows.append((name, f"무효 (자리 {code.count(old)} 번)", False))
                continue
            open(p, "w", encoding="utf-8").write(code.replace(old, new) + sep + table)
            r = subprocess.run([sys.executable, "-I", p, "--selftest"], capture_output=True, text=True, timeout=3600,
                               env={**os.environ, "GB_SELFTEST_FAILFAST": "1"})
            red = r.returncode != 0
            rows.append((name, "빨강 ✓" if red else "초록 ✗ (시험이 못 잡음)", red))
        print(f"  {rows[-1][1]:<20s} {name}", flush=True)
    caught = sum(1 for r in rows if r[2])
    print(f"{'✅' if caught == len(rows) else '⛔'} 돌연변이 {caught}/{len(rows)} 잡음")
    return 0 if caught == len(rows) else 1


def _update_sums(dirpath, name, sha):
    """<폴더>/SHA256SUMS 의 name 줄만 바꾼다 (다른 면 줄은 그대로 · 이름 순) — 실행기 (run_gb_theta_uma_ibb.sbatch) 가 이 줄로 대조한다."""
    sp = os.path.join(dirpath, "SHA256SUMS")
    rows = {}
    if os.path.exists(sp):
        for ln in open(sp, encoding="utf-8"):
            t = ln.split()
            if len(t) == 2:
                rows[t[1].lstrip("*")] = t[0]
    rows[name] = sha
    with open(sp + ".tmp", "w", encoding="utf-8") as fh:
        fh.write("".join(f"{h}  {n}\n" for n, h in sorted(rows.items())))
    os.replace(sp + ".tmp", sp)


def _provenance(binfo):
    """기록 머리 — 카드 · 개정 · 결정 · 도구 (sha256) · 벌크 · 규칙 (홈 경로 없음)."""
    return {"card": CARD, "amendment": AMEND1, "decision": AMEND1_DECISION, "tool": "tools/wad/gb_csl_bicrystal.py",
            "tool_sha256": {"tools/wad/gb_csl_bicrystal.py": _sha(os.path.abspath(__file__)),
                            "tools/wad/se_sym_slab.py": _sha(os.path.join(HERE, "se_sym_slab.py"))},
            "bulk": binfo,
            "rules": {"cut": CUT_RULE, "h_tie_A": H_TIE, "dipole_max_e_A": DIPOLE_MAX, "dipole_z": "알갱이 표지로 펼친 z (unwrap_grains)",
                      "tol_equal_A": TOL_EQ, "tol_plane_A": TOL_PLANE, "t_step_max_A": T_STEP_MAX, "overlap_min_A": OVERLAP_MIN,
                      "overlap_at": "δ 0 에서만 (개정 1 ⑦)", "grain_min_A": GRAIN_MIN_A, "top_k": TOP_K, "sep_min_A_record_only": SEP_MIN}}


COUNT_CSV_COLS = ("plane", "sigma", "variant", "term", "z0_A", "h_step_A", "n_ps4_straddle", "stoich_ok", "ps4_ok", "dipole_e_per_A",
                  "dipole_ok", "z_gap_delta0_A", "separable_delta0", "n_translations", "n_overlap", "n_unequal", "candidates", "equal_ops")
SUMMARY_CSV_COLS = ("plane", "sigma", "variant", "terms", "pass_stoich_ps4", "pass_stoich_ps4_dipole", "n_overlap", "n_unequal", "candidates",
                    "terms_with_candidates", "terms_interpenetrating_delta0", "candidates_separable_delta0", "candidates_separable_delta_max")


def counts_run(out_dir, planes=tuple(PLANES), bulk_path=COMP1_BULK, want_sha=COMP1_SHA256, progress=None):
    """개정 1 후보_0 — comp1 벌크로 면 · 꼴 · 끝면마다 후보 수 (구조만 · 에너지 0 건) → counts.json · counts.csv · counts_summary.csv.
    0 이면 0 으로 적는다 (대체 규칙 없음). 반환 기록 (dict)."""
    bulk, binfo = read_bulk(bulk_path, want_sha)
    os.makedirs(out_dir, exist_ok=True)
    rec = {"schema": "gb_csl_counts/v1", **_provenance(binfo), "planes": {}, "made_at": time.strftime("%Y-%m-%d %H:%M:%S"),
           "note": "구조만 (에너지 0 건) · 후보 = ① 화학량론 · PS₄ · ③ 쌍극자 · ⑤ 겹침 (δ 0) · ④ 두 입계 같음을 다 넘은 (꼴 × 끝면 × 이동)"}
    rows, srows = [], []
    for key in planes:
        res = enumerate_candidates(bulk, key, progress=(lambda v, t, n, key=key: progress(key, v, t, n)) if progress else None)
        sg = PLANES[key]["sigma"]
        rec["planes"][key] = {"sigma": sg, **{k: res[k] for k in ("csl", "bulk_fcc", "fcc_dev_A", "d_A", "area_A2", "n_layers", "nd_A", "n_atoms",
                                                                   "t_grid", "terminations", "counts")},
                              "sets": [{k: v for k, v in r.items() if k not in ("grain1", "translations")} | {"n_candidates": len(r["translations"])}
                                       for r in res["sets"]]}
        for r in res["sets"]:
            rows.append({"plane": key, "sigma": sg, "variant": r["variant"], "term": r["term"], "z0_A": round(r["z0_A"], 6),
                         "h_step_A": round(r["h_step_A"], 6), "n_ps4_straddle": r["n_ps4_straddle"], "stoich_ok": int(r["stoich_ok"]),
                         "ps4_ok": int(r["ps4_ok"]), "dipole_e_per_A": r["dipole_e_per_A"], "dipole_ok": int(r["dipole_ok"]),
                         "z_gap_delta0_A": r["z_gap_delta0_A"], "separable_delta0": int(r["separable_delta0"]),
                         "n_translations": (res["t_grid"][0] * res["t_grid"][1]) if (r["stoich_ok"] and r["ps4_ok"] and r["dipole_ok"]) else 0,
                         "n_overlap": r["n_overlap"], "n_unequal": r["n_unequal"], "candidates": len(r["translations"]),
                         "equal_ops": ";".join(f"{_ascii_op(k)}:{v}" for k, v in sorted(r["ops"].items()))})
        for v, c in res["counts"].items():
            srows.append({"plane": key, "sigma": sg, "variant": v, **{k: c[k] for k in SUMMARY_CSV_COLS[3:]}})
    s111 = rec["planes"].get("111")
    if s111 is not None:
        n111 = sum(c["candidates"] for c in s111["counts"].values())
        rec["sigma3_111"] = {"candidates": n111, "by_variant": {v: c["candidates"] for v, c in s111["counts"].items()},
                             "note": ("Σ3 (111) 후보 0 — V3 · V3b 를 판정 못 함 → 사용자에게 묻는다 (개정 1 후보_0 · 대체 규칙 없음)" if n111 == 0
                                      else "Σ3 (111) 후보 있음")}
    with open(os.path.join(out_dir, "counts.json"), "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1, default=float)
    for name, cols, data in (("counts.csv", COUNT_CSV_COLS, rows), ("counts_summary.csv", SUMMARY_CSV_COLS, srows)):
        with open(os.path.join(out_dir, name), "w", encoding="ascii", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            w.writerows(data)
    return rec


_OP_ASCII = {"2₁ 나사 (법선)": "screw_2_1_normal", "이동 (c/2 + 면내)": "translation", "미끄럼 거울 (법선을 품은 면)": "glide_normal",
             "입계면 거울 + 이동": "mirror_gb_plane", "반전 + 이동": "inversion", "면내 2 회축 + 이동": "inplane_2fold", "회전반전 (법선)": "rotoinversion_normal"}


def _ascii_op(op):
    """CSV 는 ASCII 만 — ④ 연산 이름 (op_class) → ASCII 표지 (n 회 나사 = screw_n_normal)."""
    if op in _OP_ASCII:
        return _OP_ASCII[op]
    m = re.match(r"(\d+) 회 나사", op or "")
    return f"screw_{m.group(1)}_normal" if m else "other"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=("csl", "check", "bulk-info", "build", "counts"))
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--bulk", default=COMP1_BULK, help="개정 1 ① comp1 V0 만 (sha256 대조 · 다른 파일은 sha256 이 같을 때만)")
    ap.add_argument("--plane", choices=tuple(PLANES))
    ap.add_argument("--planes", default=",".join(PLANES), help="counts: 쉼표로 (기본 다섯 면)")
    ap.add_argument("--variants", default="rot,ref")
    ap.add_argument("--out")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--mutants", nargs="*", metavar="접두어")
    a = ap.parse_args()
    if a.selftest:
        return _selftest()
    if a.mutants is not None:
        return _mutants(a.mutants)
    if a.cmd == "csl":
        for lab_, at in (("카드 a 10.08 Å · 시험 고정물", scaled_cubic(read_structure(TEST_BULK), A_REF)), ("comp1 V0 (개정 1 ①)", read_bulk()[0])):
            bc = bulk_cells(at)
            for k, p in PLANES.items():
                r = csl_check(k)
                pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
                n = n_layers_for(pc["d"])
                print(f"{k}: Σ {r['sigma_calc']} (카드 {r['sigma_card']}) · 축·각 {'맞음' if r['angle_ok'] else '안 맞음'} · "
                      f"|u1| {np.linalg.norm(pc['u1']):.3f} · |u2| {np.linalg.norm(pc['u2']):.3f} Å · 넓이 {pc['area']:.2f} Å² · d {pc['d']:.3f} Å · "
                      f"층 {n} · 원자 {2 * n * len(bc['basis'])} ({lab_} · 화학식 1 원시 벌크)")
        return 0
    if a.cmd == "check":
        for p in a.paths:
            r = check_given(p)
            e = r.get("equal_gb") or {}
            print(f"{r['path']}: 원자 {r['n_atoms']} · 절단 쌍 {r['n_cut_pairs']} · 게이트 (① 만) {'통과' if r['gate']['ok'] else '걸림'} · "
                  f"③ p_z/A {r['dipole_open_cell_boundary']['pz_per_A_e_A']:+.4f} e/Å ({'통과' if r['dipole_open_cell_boundary']['ok'] else '걸림'} · 기록만) · "
                  f"④ {'통과 · ' + str(e.get('op')) + ' · ' + str(e.get('dev_A')) + ' Å' if e.get('ok') else '걸림 · 가장 가까운 ' + str((e.get('best') or {}).get('op')) + ' ' + str((e.get('best') or {}).get('dev_A'))} (기록만)")
        return 0
    if a.cmd == "bulk-info":
        for p in a.paths:
            at = read_structure(p)
            bc = bulk_cells(at)
            print(f"{os.path.basename(p)}: 원자 {len(at)} · fcc 주기 {'예' if bc['fcc'] else '아니오'} (어긋남 {bc['fcc_dev_A']} Å) · 원시 화학식 {bc['n_fu']}")
        return 0
    if a.cmd in ("build", "counts"):
        if not a.out or (a.cmd == "build" and not a.plane):
            ap.error("build 에는 --plane · --out · counts 에는 --out 이 필요하다 (벌크 = comp1 V0 · 개정 1 ①)")
        try:
            if a.cmd == "counts":
                planes = tuple(x for x in a.planes.split(",") if x)
                bad = [x for x in planes if x not in PLANES]
                if bad:
                    ap.error(f"모르는 면 {bad}")
                rec = counts_run(a.out, planes, a.bulk,
                                 progress=lambda k, v, t, n: print(f"[{time.strftime('%H:%M:%S')}] {k} {v} 끝면 {t} · 후보 {n}", flush=True))
                for k, pr in rec["planes"].items():
                    for v, c in pr["counts"].items():
                        print(f"{k} {v}: 끝면 {c['terms']} · ①③ 통과 {c['pass_stoich_ps4_dipole']} · 후보 {c['candidates']}")
                if "sigma3_111" in rec:
                    s3 = rec["sigma3_111"]
                    print(f"⚠ {s3['note']}" if s3["candidates"] == 0 else f"Σ3 (111) 후보 {s3['candidates']} ({s3['by_variant']})")
                print(f"→ {os.path.join(a.out, 'counts.json')} · counts.csv · counts_summary.csv")
                return 0
            bulk, binfo = read_bulk(a.bulk)
        except BulkRefuse as e:
            print(f"⛔ 거부: {e}", flush=True)
            return 2
        os.makedirs(a.out, exist_ok=True)
        res = enumerate_candidates(bulk, a.plane, tuple(a.variants.split(",")),
                                   progress=lambda v, t, n: print(f"[{time.strftime('%H:%M:%S')}] {a.plane} {v} 끝면 {t} · 후보 {n}", flush=True))
        res.update({"schema": "gb_csl_candidates/v1", **_provenance(binfo), "made_at": time.strftime("%Y-%m-%d %H:%M:%S")})
        p = os.path.join(a.out, f"candidates_{a.plane}.json")
        json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, default=float)
        _update_sums(a.out, os.path.basename(p), _sha(p))
        for v, cnt in res["counts"].items():
            print(f"{a.plane} {v}: 끝면 {cnt['terms']} · ①③ 통과 끝면 {cnt['pass_stoich_ps4_dipole']} · 후보 (⑤ ④ 통과) {cnt['candidates']}")
        print(f"→ {p} · sha256 {_sha(p)}")
        return 0
    ap.print_help()
    return 2


MUTANTS = (
    ("m01 ① 화학량론 끔", 'return {"ok": not flags, "n_fu": ns, "flags": flags}', 'return {"ok": True, "n_fu": ns, "flags": flags}'),
    ("m02 ① PS₄ 알갱이 표지 무시", "if labels[j] != labels[p]:", "if False:"),
    ("m03 ③ 쌍극자 문턱 ×100", "DIPOLE_MAX = 1e-3 ", "DIPOLE_MAX = 1e-1 "),
    ("m04 ④ 허용 0.05 → 0.5", "TOL_EQ = 0.05 ", "TOL_EQ = 0.5 "),
    ("m05 ④ 입계 면 교환 조건 뺌", "if min(img, c - img) > tol_plane:", "if False:"),
    ("m06 ⑤ 겹침 1.5 → 0.5", "OVERLAP_MIN = 1.5 ", "OVERLAP_MIN = 0.5 "),
    ("m07 Σ = |n|² (분모 아님)", "    return den\n", "    return nn\n"),
    ("m08 각 검사 끔", "ang_ok = any(", "ang_ok = True or any("),
    ("m09 ⑬ RMSD 0.4 → 4.0", "RMSD_MAX = 0.4 ", "RMSD_MAX = 4.0 "),
    ("m10 ② S 배정 높이 = 제 z (PS₄ 를 P 로 안 묶음)", "h[j] = pos[p, 2] - float((np.asarray(sh) @ cell)[2])", "h[j] = pos[j, 2]"),
    ("m11 ⑤ t 격자 0.5 → 1.0", "def t_grid(u1, u2, step=T_STEP_MAX):", "def t_grid(u1, u2, step=1.0):"),
    ("m12 rot 를 이동으로 (부호)", "p2[:, :2] = -p1[:, :2] + t[:2]", "p2[:, :2] = p1[:, :2] + t[:2]"),
    ("m13 ⑥ 간격 격자 0.5 간격", "GAPS = tuple(round(-0.5 + 0.25 * k, 2) for k in range(9))", "GAPS = tuple(round(-0.5 + 0.5 * k, 2) for k in range(5))"),
    ("m14 SHA256SUMS 옛 줄 지움", "                rows[t[1].lstrip(\"*\")] = t[0]\n", "                pass\n"),
    ("m15 ② z0 = 아래 높이 (틈 가운데 아님)", "z0 = (0.5 * (lo + hi)) % d", "z0 = lo % d"),
    ("m16 ② 같은 높이 사이도 자름 (같은 나눔 둘)", "if hi - lo <= tie:", "if hi - lo < 0:"),
    ("m17 ② 주기 끝 → 처음 틈 안 자름", "    N = len(hs)\n    for k in range(N):", "    N = len(hs)\n    for k in range(N - 1):"),
    ("m18 ③ z 를 알갱이 표지로 안 펼침", "else unwrap_grains(atoms, labels)", "else (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * c"),
    ("m19 ③ 후보 쌍극자에 표지 안 줌", "dp = dipole_open(at0, lab)", "dp = dipole_open(at0)"),
    ("m20 ① 벌크 sha256 대조 끔", "if want_sha is not None and h != want_sha:", "if False:"),
    ("m21 ① 벌크 격자 없음 검사 끔", "if not np.isfinite(C).all() or abs(float(np.linalg.det(C))) < 1e-6:", "if False:"),
    ("m22 ② 알갱이를 제 z 로 자름 (배정 높이 무시)", "hk = h + k * sz", "hk = base[:, 2] + k * sz"),
    ("m23 ③④_Xie 게이트에 ③ 넣음", 'rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]),',
     'rec["gate"] = {"ok": bool(rec["stoich_ps4"]["ok"]) and rec["dipole_open_cell_boundary"]["ok"],'),
    ("m24 ① 카드 벌크 sha256 한 자 바꿈", 'COMP1_SHA256 = "9754', 'COMP1_SHA256 = "8754'),
    ("m25 z 틈 기록에서 nd 빠짐", "g0 = float(pos[:, 2].min()) + nd - float(pos[:, 2].max())", "g0 = float(pos[:, 2].min()) - float(pos[:, 2].max())"),
)

if __name__ == "__main__":
    sys.exit(main())
