#!/usr/bin/env python3
"""gb_csl_bicrystal.py — Li₆PS₅Cl (F-43m) CSL 쌍결정 만들기 · 후보 · 점검 (θ UMA 카드 §4 ①–⑦ · ⑬).

카드 db/properties/dem_req03_lpscl_gb_theta_uma_estimand_2026_12_08.json (비준 12-08 · 권고대로) 의 만들기 규칙을 그대로 옮긴다.
    python3 tools/wad/gb_csl_bicrystal.py csl                                  # Σ · 각 · 넓이 · 층 간격 · 원자 수 검산 (a 10.08 Å)
    python3 tools/wad/gb_csl_bicrystal.py check <쌍결정.json|cif|vasp> [...]   # ① 화학량론 · PS₄ · ③ 쌍극자 · ④ 두 입계 같음 (Xie 셋 등)
    python3 tools/wad/gb_csl_bicrystal.py bulk-info <벌크>                      # fcc 주기 · 화학식 단위 · Li 정렬이 주기인지
    python3 tools/wad/gb_csl_bicrystal.py build --bulk <벌크> --plane 111 --out <폴더>   # 후보 (①–⑤ + ④) → candidates_<면>.json + SHA256SUMS 줄
    python3 tools/wad/gb_csl_bicrystal.py --selftest                           # 양성 (Xie 재현 · Σ 검산) + 음성 (⑬ 목록)
    python3 tools/wad/gb_csl_bicrystal.py --mutants                            # 점검 함수마다 한 자리를 바꿔 selftest 가 빨간불인지

만드는 꼴 (카드 §1b): 알갱이 1 = 벌크를 (hkl) 로 세운 슬랩 (화학식 층 n = ceil(20 Å / d)) · 알갱이 2 =
  rot = 법선 둘레 180° (x, y, z) → (−x, −y, z) · ref = 입계면 반사 (x, y, z) → (x, y, −z) — 그다음 면내 이동 t · 법선 간격 δ.
  c = 2 (n d + δ) · 두 입계 틈 = 벌크 틈 + δ (두 입계에 같게) · 셀 경계 (z = 0 ≡ c) = 입계 1 (여는 입계) · z = c/2 = 입계 2.
  셀 = (u1, u2, c ẑ) — u1 ∥ x · u2 는 xy 면 · c ⟂ ab (gb_rigid_separation.load_structure · geometry 가 읽는 꼴).
점검 (카드 §4):
  ① 알갱이마다 화학식 단위째 (Li₆PS₅Cl × n · 두 알갱이 n 같음) · P 와 S 넷은 같은 알갱이 · S 는 P 하나에만
  ② 종결 = 벌크 한 주기 (d) 안 '층 사이 틈' (폭 ≥ se_sym_slab.MIN_GAP 0.25 Å) 가운데 PS₄ 가 걸치지 않는 틈 전부
  ③ 열린 상태 (셀 경계 입계 · 데카르트 z 그대로 · z ∈ [0, c)) 의 형식 전하 쌍극자 |p_z| / A ≤ 1e-3 e/Å (se_sym_slab.FORMAL)
  ④ 두 입계 같음 = 입계 1 의 면을 입계 2 의 면으로 보내는 등거리 변환 (W | τ) 이 원자마다 0.05 Å 안에서 구조를 자기 자신으로 —
     W = W∥ ⊕ (±1) · W∥ = 면내 격자의 점군 전부 · τ = 원소가 가장 적은 원자를 같은 원소마다 잇는 이동 (자리를 가정하지 않고 찾는다).
     찾은 연산의 꼴을 적는다: 2₁ 나사 (법선) · 미끄럼 거울 · 이동 · 입계면 거울 + 이동 · 면내 2 회축 · 반전 · 회전반전.
     (조정 에이전트 12-08: 카드 문구 '면내 2 회축 또는 입계면 거울 + 이동' 은 z → −z 쪽 연산뿐이다 — rot 쌍정은 z → z + c/2 인
      2₁ 나사로 어떤 t 에서도 성립한다 · 그래서 둘 다 찾는다. 극성 면 (111) · (112) 의 ref 쌍정은 어느 쪽도 안 된다.)
  ⑤ 면내 이동 = 면내 원시 셀 격자 (N_k = ceil(|u_k| / 0.5)) · 다른 알갱이 원자쌍 < 1.5 Å 면 버린다 (δ = 0 에서)
  ⑥ 법선 간격 격자 −0.5 … +1.5 Å (0.25) — 단일점은 gb_theta_uma.py sweep 이 한다 (여기서는 격자 · assemble 만)
  ⑬ selftest = Xie 010_0.25 · 111_0.45 · 110_0.47 (db/inputs/dem_req03_gb_sep_2026_12_07/source/) 와 Σ 검산 · 음성 목록.

⛔ 못 하는 것:
  · 벌크를 정하지 않는다 — `--bulk` 는 사용자가 정한 파일만 받는다 (기본값 없음). Xie 저장소 (1497dd208fdd) 에 벌크 파일이 없고,
    Xie 010_0.25 알갱이의 Li 는 층마다 정렬이 달라 (1 · 2 · … 5 층 이동으로 Li 4–5 개만 겹친다) 주기 관용 셀로 뽑을 수 없다 — 카드 §1b 결정 대기.
  · ⑬ 양성 Xie 재현은 Xie 아래 알갱이를 슬랩으로 써서 회전 · 이동 · 간격 · 대응을 본다 — '벌크 → 슬랩' 고리는 벌크가 정해질 때까지 시험되지 않는다.
  · 에너지를 셈하지 않는다 (⑥–⑫ = gb_theta_uma.py) · 이완 구조의 입계 위치는 화학량론 절단 찾기로만 정한다 (틈 가운데) ·
    면내 격자가 비틀린 벌크 (Xie 격자) 에서는 격자 점군이 ±1 로 줄어든다 (그 밖의 연산은 0.05 Å 안에서 성립할 수 없다) ·
    쌍극자는 형식 전하 (이온 전하 아님) · 겹침 1.5 Å 은 δ = 0 에서만 버리고 ⑥ 의 다른 δ 는 sweep 이 건너뛰며 적는다 (카드에 없는 해석).
  · 후보 0 을 고치지 않는다 — 규칙대로 0 이면 0 으로 적는다 (counts). 12-08 시험 벌크 (Li 24g 이상 모형 · 카드 벌크 아님) 로 본 것:
    ② (112) · (210) 은 종결 0 (PS₄ 의 법선 폭 2.90 · 3.18 Å > d 2.058 · 2.254 Å — 한 주기 안에 PS₄ 가 안 걸치는 틈이 없다) ·
    (110) 은 틈 문턱 0.25 Å 에서 종결 0 (카드에 틈 폭 정의 없음) · (111) · (100) 은 후보 0 (rot = ③ 이 종결마다 걸림 ·
    ref = ③ 통과 · ④ 가 이동마다 걸림 — 알갱이 두 면이 다른 층이라 알갱이 쌍극자 ≠ 0 인 꼴: (111) 은 Td 극성 방향이라 늘 그렇고 ·
    (100) 은 극성 방향이 아닌데 ② 를 넘는 종결 2 개가 다 그렇다). 어느 면을 빼거나 규칙을 바꿀지는 카드 결정이다 (여기서 정하지 않는다).
"""
import argparse
import hashlib
import json
import math
import os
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
XIE_DIR = os.path.join(REPO, "db", "inputs", "dem_req03_gb_sep_2026_12_07", "source")
TEST_BULK = os.path.join(REPO, "db", "structures", "lpscl_F43m_24G_canonical.cif")   # 시험 고정물만 (Li 24g 이상 모형) — 카드 벌크 아님
FU = {"Li": 6, "P": 1, "S": 5, "Cl": 1}
FORMAL = S.FORMAL
A_REF = 10.08                      # 카드 §1b 셈 격자 (Å)
GRAIN_MIN_A = 20.0                 # 알갱이 두께 ≥ 20 Å (화학식 층째)
LAYER_TOL = S.MIN_GAP              # ② 이보다 좁은 틈에서는 자르지 않는다 (0.25 Å · se_sym_slab 관례)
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


# ─────────────────────────────── 읽기 · 쓰기 ───────────────────────────────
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


def terminations(ob, d, layer_tol=LAYER_TOL):
    """② 한 주기 d 안의 '층 사이 틈' (폭 ≥ layer_tol) 가운데 PS₄ 가 걸치지 않는 틈 → [{id, z0 (틈 가운데), width}]."""
    z = np.sort(ob.positions[:, 2] % d)
    layers = [[z[0], z[0]]]
    for x in z[1:]:
        if x - layers[-1][1] < layer_tol:
            layers[-1][1] = x
        else:
            layers.append([x, x])
    if len(layers) > 1 and (layers[0][0] + d) - layers[-1][1] < layer_tol:   # 주기로 이어진 층은 합친다
        layers[0] = [layers[-1][0] - d, layers[0][1]]
        layers.pop()
    spans = _ps4_spans(ob)
    out = []
    for i in range(len(layers)):
        lo = layers[i][1]
        hi = layers[(i + 1) % len(layers)][0] + (d if i + 1 == len(layers) else 0.0)
        zc = 0.5 * (lo + hi)
        cut = any(a < zc + k * d < b for a, b in spans for k in (-2, -1, 0, 1, 2))
        if not cut:
            out.append({"id": len(out), "z0": float(zc % d), "width_A": float(hi - lo)})
    return out


def make_grain(ob, pc, n, z0):
    """알갱이 = 벌크 n 주기 [z0, z0 + n d) → z 를 0 부터 · 면내 감기. 반환 (기호, 위치)."""
    d = pc["d"]
    u1, u2, s = pc["u1"], pc["u2"], pc["s"]
    syms, pos = [], []
    base = ob.positions
    el = ob.get_chemical_symbols()
    lo = z0 - 1e-9
    for k in range(-2, n + 3):
        P = base + k * s
        m = (P[:, 2] >= lo) & (P[:, 2] < lo + n * d)
        for i in np.where(m)[0]:
            syms.append(el[i])
            pos.append(P[i] - np.array([0.0, 0.0, z0]))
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
    """① 알갱이 하나만 (진공 20 Å · pbc T,T,F) — 화학식 단위째 · P 마다 S 넷 · S 는 P 하나에만. 맞붙은 다른 알갱이의 S 를 세지 않는다."""
    from ase import Atoms
    p = np.asarray(pos, float)
    g = Atoms(list(syms), positions=p, cell=[u1, u2, [0.0, 0.0, float(p[:, 2].max()) + 20.0]], pbc=(True, True, False))
    cnt = {e: list(syms).count(e) for e in FU}
    n = cnt["P"]
    flags = [] if all(cnt[e] == n * FU[e] for e in FU) and len(syms) == n * sum(FU.values()) else [f"조성 {cnt} ≠ Li₆PS₅Cl × {n}"]
    try:
        units, _ = S.ps4_units(g)
        seen = {}
        for pp, lst in units.items():
            for j, _, _ in lst:
                if j in seen:
                    flags.append(f"S{j} 가 P{seen[j]} · P{pp} 둘에 걸린다")
                seen[j] = pp
    except SlabError as e:
        flags.append(str(e))
    return {"ok": not flags, "n_fu": n, "flags": flags[:4]}


def dipole_open(atoms):
    """③ 열린 상태 (셀 경계 입계 · z ∈ [0, c) 데카르트 그대로) 의 형식 전하 쌍극자 p_z / A (e/Å) · 전하 합."""
    q = np.array([FORMAL[e] for e in atoms.get_chemical_symbols()], float)
    c = atoms.cell.array[2, 2]
    z = (atoms.get_scaled_positions(wrap=False)[:, 2] % 1.0) * c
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
    groups = {e: np.where(el == e)[0] for e in set(el)}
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


def check_given(path):
    """주어진 쌍결정 (Xie 셋 · 우리가 만든 것) 의 ① · ③ · ④ — 셀 경계 = 여는 입계 (gb_rigid_separation 관례)."""
    at = read_structure(path)
    cuts = find_cuts(at)
    rec = {"path": os.path.relpath(path, REPO) if path.startswith(REPO) else os.path.basename(path), "sha256": _sha(path),
           "n_atoms": len(at), "area_A2": round(float(np.linalg.norm(np.cross(at.cell.array[0], at.cell.array[1]))), 3),
           "c_A": round(float(at.cell.array[2, 2]), 3), "n_cut_pairs": len(cuts)}
    rec["dipole_open_cell_boundary"] = dipole_open(at)
    if not cuts:
        rec.update({"stoich_ps4": {"ok": False, "flags": ["z≈0 · c/2 둘레에 화학량론 · PS₄ 온전한 절단 쌍이 없다"]}, "equal_gb": None})
        return rec
    cu = cuts[0]
    rec["cuts"] = {"z1": round(cu["z1"], 3), "z2": round(cu["z2"], 3), "gap1_A": round(cu["w1"], 3), "gap2_A": round(cu["w2"], 3),
                   "n_fu": check_stoich(at, cu["labels"])["n_fu"]}
    rec["stoich_ps4"] = {"ok": True}
    rec["equal_gb"] = equal_gb(at, cu["z1"], cu["z2"])
    return rec


# ─────────────────────────────── 후보 (①–⑤ + ④) ───────────────────────────────
def t_grid(u1, u2, step=T_STEP_MAX):
    n1 = int(math.ceil(np.linalg.norm(u1) / step - 1e-9))
    n2 = int(math.ceil(np.linalg.norm(u2) / step - 1e-9))
    return n1, n2, [(i, j, (i / n1) * np.asarray(u1) + (j / n2) * np.asarray(u2)) for i in range(n1) for j in range(n2)]


def enumerate_candidates(bulk_atoms, key, variants=VARIANTS, grain_min=GRAIN_MIN_A, progress=None):
    """벌크 · 면 → 꼴 × 종결 × 이동 후보 (① ② ③ ④ ⑤ 를 넘은 것 · 버린 까닭을 센다). 에너지 없음."""
    bc = bulk_cells(bulk_atoms)
    p = PLANES[key]
    pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
    ob = oriented_bulk(bc["basis"], pc)
    n = n_layers_for(pc["d"], grain_min)
    nd = n * pc["d"]
    terms = terminations(ob, pc["d"])
    n1, n2, grid = t_grid(pc["u1"], pc["u2"])
    out = {"plane": key, "csl": csl_check(key), "bulk_fcc": bc["fcc"], "bulk_n_fu_cell": bc["n_fu"], "fcc_dev_A": bc["fcc_dev_A"],
           "u1": pc["u1"].tolist(), "u2": pc["u2"].tolist(), "d_A": pc["d"], "area_A2": pc["area"], "n_layers": n, "nd_A": nd,
           "n_atoms": 2 * n * len(bc["basis"]), "t_grid": [n1, n2], "gaps_A": list(GAPS), "terminations": terms, "sets": [],
           "s": pc["s"].tolist(), "oriented_bulk": {"symbols": ob.get_chemical_symbols(), "positions": ob.positions.round(8).tolist(),
                                                    "cell": ob.cell.array.round(10).tolist()}}
    for v in variants:
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"])
            gk = grain_ok(syms, pos, pc["u1"], pc["u2"])
            at0, lab = assemble(syms, pos, pc["u1"], pc["u2"], nd, v, (0.0, 0.0, 0.0), 0.0)
            dp = dipole_open(at0)                          # 꼴 · 종결만으로 정해진다 (t · δ 와 무관 — 두 알갱이가 다 중성)
            rec = {"variant": v, "term": tm["id"], "z0_A": tm["z0"], "gap_width_A": tm["width_A"], "stoich_ok": gk["ok"], "ps4_ok": gk["ok"],
                   "dipole_e_per_A": round(dp["pz_per_A_e_A"], 6), "dipole_ok": dp["ok"], "grain1": {"symbols": syms, "positions": np.round(pos, 6).tolist()},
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
    out["counts"] = {v: {"terms": len(terms),
                         "pass_stoich_ps4_dipole": sum(1 for r in out["sets"] if r["variant"] == v and r["stoich_ok"] and r["ps4_ok"] and r["dipole_ok"]),
                         "candidates": sum(len(r["translations"]) for r in out["sets"] if r["variant"] == v)} for v in variants}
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
    # ── 시험 벌크 (Li 24g · Td) 로 만들기 길: ② 종결 · 알갱이 화학량론 · PS₄ · rot ④ = 나사 · 극성 면 ref ④ 0
    for k in ("111", "100"):
        pc = plane_cell(bc["prim"], bc["conv"], PLANES[k]["hkl"])
        ob = oriented_bulk(bc["basis"], pc)
        terms = terminations(ob, pc["d"])
        ck(f"P5 {k} 종결 ≥ 1", len(terms) >= 1, len(terms))
        n = n_layers_for(pc["d"])
        allgood = True
        for tm in terms:
            syms, pos = make_grain(ob, pc, n, tm["z0"])
            allgood = allgood and grain_ok(syms, pos, pc["u1"], pc["u2"])["ok"] and len(syms) == n * len(bc["basis"])
        ck(f"P5 {k} 모든 종결이 ① 통과 (PS₄ 를 안 깬다)", allgood)
        # 음성: PS₄ 범위 안의 높이로 자르면 걸려야 한다
        sp = _ps4_spans(ob)
        zbad = 0.5 * (sp[0][0] + sp[0][1])
        syms, pos = make_grain(ob, pc, n, zbad)
        ck(f"N2 {k} PS₄ 가운데 절단 → ① 걸림", not grain_ok(syms, pos, pc["u1"], pc["u2"])["ok"])
        tm = terms[0]
        syms, pos = make_grain(ob, pc, n, tm["z0"])
        n1, n2, grid = t_grid(pc["u1"], pc["u2"])
        ck(f"P5 {k} t 격자 간격 ≤ 0.5 Å", np.linalg.norm(pc["u1"]) / n1 <= T_STEP_MAX + 1e-9 and np.linalg.norm(pc["u2"]) / n2 <= T_STEP_MAX + 1e-9)
        a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "rot", grid[len(grid) // 3][2], 0.5)
        e = equal_gb(a)
        ck(f"P5 {k} rot ④ = 2₁ 나사", e["ok"] and e["op"] == "2₁ 나사 (법선)", e)
        a, lb = assemble(syms, pos, pc["u1"], pc["u2"], n * pc["d"], "ref", grid[len(grid) // 3][2], 0.5)
        ck(f"P5 {k} ref 쌍극자 0 (머리–머리 · 꼬리–꼬리 상쇄)", abs(dipole_open(a)["pz_per_A_e_A"]) < 1e-9, dipole_open(a))
        e = equal_gb(a)
        if k == "111":
            ck("P5 111 ref ④ 안 됨 (극성 면)", not e["ok"], e)
    # ── 기록 P7: (112) · (210) 은 평면 절단 종결이 0 (PS₄ 의 법선 방향 폭 > 화학식 한 층 d · 벌크 정렬과 무관) — 카드 ② 와 어긋남 (보고)
    for k in ("112", "210"):
        pc = plane_cell(bc["prim"], bc["conv"], PLANES[k]["hkl"])
        ob = oriented_bulk(bc["basis"], pc)
        sp = _ps4_spans(ob)
        ck(f"P7 {k} PS₄ 법선 폭 > d · 종결 0", max(b - a for a, b in sp) > pc["d"] and len(terminations(ob, pc["d"])) == 0,
           (round(max(b - a for a, b in sp), 3), round(pc["d"], 3)))
    # ── 기록 P8: 시험 벌크 (111) — rot 은 ③ 이 다 걸리고 ref 는 ④ 가 다 걸린다 → 후보 0 (조정 에이전트 예상과 같음 · 보고)
    res = enumerate_candidates(bulk, "111")
    ck("P8 111 rot ③ 모두 걸림 · ref ③ 모두 통과 (상쇄)", all(not r["dipole_ok"] for r in res["sets"] if r["variant"] == "rot")
       and all(r["dipole_ok"] for r in res["sets"] if r["variant"] == "ref"))
    ck("P8 111 후보 0 (rot · ref)", res["counts"]["rot"]["candidates"] == 0 and res["counts"]["ref"]["candidates"] == 0, res["counts"])
    ck("P6 ⑥ 간격 격자 −0.5 … +1.5 (0.25 · 9 점)", GAPS == (-0.5, -0.25, 0.0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5))
    import tempfile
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


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", nargs="?", choices=("csl", "check", "bulk-info", "build"))
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--bulk")
    ap.add_argument("--plane", choices=tuple(PLANES))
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
        bc = bulk_cells(scaled_cubic(read_structure(TEST_BULK), A_REF))
        for k, p in PLANES.items():
            r = csl_check(k)
            pc = plane_cell(bc["prim"], bc["conv"], p["hkl"])
            n = n_layers_for(pc["d"])
            print(f"{k}: Σ {r['sigma_calc']} (카드 {r['sigma_card']}) · 축·각 {'맞음' if r['angle_ok'] else '안 맞음'} · "
                  f"|u1| {np.linalg.norm(pc['u1']):.3f} · |u2| {np.linalg.norm(pc['u2']):.3f} Å · 넓이 {pc['area']:.2f} Å² · d {pc['d']:.3f} Å · "
                  f"층 {n} · 원자 {2 * n * 13} (a {A_REF} Å · 화학식 1 원시 벌크)")
        return 0
    if a.cmd == "check":
        for p in a.paths:
            r = check_given(p)
            e = r.get("equal_gb") or {}
            print(f"{r['path']}: 원자 {r['n_atoms']} · 절단 쌍 {r['n_cut_pairs']} · ①PS₄ {'통과' if r['stoich_ps4']['ok'] else '걸림'} · "
                  f"③ p_z/A {r['dipole_open_cell_boundary']['pz_per_A_e_A']:+.4f} e/Å ({'통과' if r['dipole_open_cell_boundary']['ok'] else '걸림'}) · "
                  f"④ {'통과 · ' + str(e.get('op')) + ' · ' + str(e.get('dev_A')) + ' Å' if e.get('ok') else '걸림 · 가장 가까운 ' + str((e.get('best') or {}).get('op')) + ' ' + str((e.get('best') or {}).get('dev_A'))}")
        return 0
    if a.cmd == "bulk-info":
        for p in a.paths:
            at = read_structure(p)
            bc = bulk_cells(at)
            print(f"{os.path.basename(p)}: 원자 {len(at)} · fcc 주기 {'예' if bc['fcc'] else '아니오'} (어긋남 {bc['fcc_dev_A']} Å) · 원시 화학식 {bc['n_fu']}")
        return 0
    if a.cmd == "build":
        if not (a.bulk and a.plane and a.out):
            ap.error("build 에는 --bulk · --plane · --out 이 다 필요하다 (벌크 기본값 없음 — 카드 §1b 결정)")
        os.makedirs(a.out, exist_ok=True)
        bulk = read_structure(a.bulk)
        res = enumerate_candidates(bulk, a.plane, tuple(a.variants.split(",")),
                                   progress=lambda v, t, n: print(f"[{time.strftime('%H:%M:%S')}] {a.plane} {v} 종결 {t} · 후보 {n}", flush=True))
        res.update({"schema": "gb_csl_candidates/v1", "card": CARD, "tool": "tools/wad/gb_csl_bicrystal.py",
                    "bulk": {"path": os.path.relpath(os.path.abspath(a.bulk), REPO), "sha256": _sha(a.bulk), "n_atoms": len(bulk)},
                    "rules": {"layer_tol_A": LAYER_TOL, "dipole_max_e_A": DIPOLE_MAX, "tol_equal_A": TOL_EQ, "tol_plane_A": TOL_PLANE,
                              "t_step_max_A": T_STEP_MAX, "overlap_min_A": OVERLAP_MIN, "grain_min_A": GRAIN_MIN_A, "top_k": TOP_K},
                    "made_at": time.strftime("%Y-%m-%d %H:%M:%S")})
        p = os.path.join(a.out, f"candidates_{a.plane}.json")
        json.dump(res, open(p, "w", encoding="utf-8"), ensure_ascii=False, default=float)
        _update_sums(a.out, os.path.basename(p), _sha(p))
        for v, cnt in res["counts"].items():
            print(f"{a.plane} {v}: 종결 {cnt['terms']} · ①③ 통과 종결 {cnt['pass_stoich_ps4_dipole']} · 후보 (⑤ ④ 통과) {cnt['candidates']}")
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
    ("m10 ② PS₄ 걸침 검사 끔", "cut = any(a < zc + k * d < b", "cut = False and any(a < zc + k * d < b"),
    ("m11 ⑤ t 격자 0.5 → 1.0", "def t_grid(u1, u2, step=T_STEP_MAX):", "def t_grid(u1, u2, step=1.0):"),
    ("m12 rot 를 이동으로 (부호)", "p2[:, :2] = -p1[:, :2] + t[:2]", "p2[:, :2] = p1[:, :2] + t[:2]"),
    ("m13 ⑥ 간격 격자 0.5 간격", "GAPS = tuple(round(-0.5 + 0.25 * k, 2) for k in range(9))", "GAPS = tuple(round(-0.5 + 0.5 * k, 2) for k in range(5))"),
    ("m14 SHA256SUMS 옛 줄 지움", "                rows[t[1].lstrip(\"*\")] = t[0]\n", "                pass\n"),
)

if __name__ == "__main__":
    sys.exit(main())
