#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rint ② SBE · DBE 전류밀도 그림 (j_e · j_ion) — 원장 읽기 · 포착 · 그림 · 웹앱 payload — 시험 먼저 (규율 ② · 2026-11-30).

정본 = docs/reviews/rint2_current_density_figure_design_20261129.md 개정 1 §3 (a)–(g) · 수정 계획 docs/reviews/rint2_pv3_fix_plan_20261130.md §7 +
agy 재확인 RINT2-PV3R-1130 (PV3R-P2-01 포착 4중 가드 · PV3R-P2-02 면 아닌 접합 몫 부호 · 절대 둘 다).  기대값은 **모듈 밖에서** 손으로 세운
회로 (직렬 사슬 · 조밀 풀이) · 유리수 (agy Part A · B) · 옛 `step3_sigma._voxel_jmag` 로 만든다.  결과 0 건 — 합성 격자만 (실제 σ · R_j · 침대 없음).
⚠ 이 시험의 PASS 는 읽기 · 포착 · 그림 계약의 증거이지 그림 값 · 해석의 증거가 아니다.

  python3 scripts/test_rint2_current_density_figure.py     # 종료코드 0 = PASS

묶음:
  A   (a) 전자 F2 (접합 간선 = 면 관계 · 옛 융합 면 절단) — 손 사슬 전류 · 단면 전류 · 셀 |J| = 손 값 (1e-12)
  AI  (a) 이온 face_alpha (α = 0 면 하나 · α 부분 면 셋) — 독립 조립 (조밀 풀이) 의 셀 |J| = 읽기 (1e-12) · α = 0 면 = 전류 0
  B   (b) 옛 조화평균 읽기 (`_voxel_jmag`) 는 끊긴 면 · 막힌 면에 전류를 넣는다 (고치기 전 = 옛 읽기 실패 확인 · 시연)
  C   (c) face_alpha · 접합 없는 해 = 옛 `_voxel_jmag` 와 셀 |J| 비트 같음 · face_alpha 해 = `_voxel_jmag(iface_ctx = 원장)` 비트 같음 ·
      점군 · 장 통계 = `field_point_cloud` + payload 규약 비트 같음
  D   (d) 검사 1–5 변이 (G 하나 · φ 하나 · 판 g · 원장 지문 · 다른 sid · face_alpha 원장 g · φ 격자) → 거부 · 실패 검사 이름
  E   (e) dof → 셀 대응 — 고치기 전 설계 (cond C 순서) = 사례 1 모양 불일치 · 사례 2 조용한 오배치 (시연) · 래퍼 대응 = 교차 셀 dof 둘
      (섬유 둘) · 판 결합 셀 · 끝 셀 sid 맞음 · R_j = 0 축약 = 거부
  F   (f) 래퍼 켬 ↔ 끔 비트 같음 (접합 + face_alpha · return_field=False) · 고치기 전 설계 (접합에 return_field=True) = CG 전 거부 (시연) ·
      포착 4중 가드 (PV3R-P2-01): 조기 사유 반환 · 예외 · 반사실 중첩 · 다른 조립기 · 앞 프로파일러 복원 · 가드 뺀 변이 = 2 회 → 거부 · 붙잡은
      값 변조 = 거부
  G   (g) 단면 보존 일반화 키르히호프 — agy Part A · B 유리수 (옛 검사 = 정확한 해에서 거짓 · 시연) · 위 판 항 부호 + (두 열 기둥 · 손 7/12 ·
      − 꼴 −1/12) · 정확한 해 오차 ≤ 반올림 한계 · 근사 해 = 잔차 회계로 닫힘 · 변이 (간선 전류 · z 뒤집기 · 접합 간선 빼기) = 잡음 ·
      모서리 접합 (FC · 판 3.5 를 접합만 건넘)
  H   PV3R-P2-02 면 아닌 접합 몫 — 부호 합 · 절대 합 둘 다 (+0.4 · −0.4 → 0.0 · 0.8)
  O   출력 — payload JSON (웹앱 키 · percentile_basis full_field · 출처 · 범위 문구 · 두 몫) · mpm_lab 등록 (app.py 무변경 · py ≥ 3.10) ·
      그림 PNG · SVG · 컬러바 (공동 천장 = 두 침대 p99.8 max · jet γ 1.6 = 뷰어 jetColor · 눈금 = 뷰어 _focusTicks — node 대조)
  P   payload 실행 포착 (가짜 payload 모듈 · --out 바꿈 · 원 --out 안 건드림 · 자격 시험 = σ 비트 · 다르면 거부) · CLI capture → figure
"""
import contextlib
import copy
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, 'scripts')
WEBAPP = os.path.join(ROOT, 'webapp')
sys.path.insert(0, SCRIPTS)

import step3_sigma as S3                   # noqa: E402
import carbon_junction as CJ               # noqa: E402
import ptfe_face_alpha as FA               # noqa: E402
import test_carbon_junction as TCJ         # noqa: E402  (픽스처 도구 — 같은 손 회로 · 같은 생산 스탬프)
TCJ.S3, TCJ.CJ = S3, CJ

try:
    import rint2_current_density_figure as M      # noqa: E402
    M_ERR = None
except Exception as _e:                             # noqa: BLE001 — 고치기 전 = 모듈 없음 (시험이 각자 FAIL 로 센다)
    M, M_ERR = None, _e

_ok, _fail = 0, []
CASES = []


def chk(name, cond, why=''):
    global _ok
    if cond:
        _ok += 1
        print(f'  PASS  {name}')
    else:
        _fail.append(name)
        print(f'  FAIL  {name}' + (f'  ({why})' if why else ''))
    return bool(cond)


def case(tag):
    def deco(fn):
        CASES.append((tag, fn))
        return fn
    return deco


def need_m(name):
    """모듈이 없으면 (고치기 전) 이 묶음의 첫 검사를 FAIL 로 세고 건너뛴다."""
    if M is None:
        chk(name, False, f'모듈 없음 — {type(M_ERR).__name__}: {M_ERR}')
        return False
    return True


def quiet(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def rel(a, b):
    return abs(a - b) / max(abs(b), 1e-300)


def refused(fn, code=None):
    """M.FigureRefused 를 내면 (그 코드) → (True, 예외) · 아니면 (False, 예외 또는 None)."""
    try:
        quiet(fn)
    except Exception as e:                                       # noqa: BLE001
        if M is not None and isinstance(e, M.FigureRefused) and (code is None or e.code == code):
            return True, e
        return False, e
    return False, None


# ═════════════════════════ 픽스처 ═════════════════════════
H = TCJ.H
RJ = 2.0e3
#  FC 모서리 접합: A (1,1,0..3) 아래 판 · B (2,2,4..7) 위 판 — 끝끼리 거리 √(0.1² + 0.1² + 1²) = 1.00995 ≤ D (1.1) → instance 하나 ·
#     포트 (1,1,3) ↔ (2,2,4) = 'corner' (판 3.5 를 접합 간선만 건넌다) · 손 사슬 = 판 + A 3 면 + R_j + B 3 면 + 판
FC = [[(1.95, 1.95, 0.5), (1.95, 1.95, 3.5)], [(2.05, 2.05, 4.5), (2.05, 2.05, 7.5)]]
FC_N = (4, 4, 8)
#  이온 face_alpha (AI): SE 두 기둥 (2,1,4) · h 0.125 · rope 캡슐 (y 방향) 이 z = 2h 를 x = h/2 에서 지난다 → 기둥 0 의 z 면 α = 0 (끊김) ·
#     기둥 1 의 z 면 α 0.5 · 두 기둥 사이 x 면 k 1 · 2 = α 0.125 (계획이 낸 값 그대로 손 회로에 쓴다)
AI_H = 0.125
AI_SHAPE = (2, 1, 4)


def e_bed(polys, n):
    P = TCJ.rows(polys)
    sid, pid = TCJ.bed(P, n)
    return sid, pid, P


def e_solve_capture(sid, sig, n, cj, build_hook=None, **kw):
    """접합 해를 포착 안에서 푼다 (직접 풀이) → (res, calls, maps)."""
    with TCJ.direct_solver():
        with M.capture_solves(build_hook=build_hook) as (calls, maps):
            res = quiet(S3.solve_sigma_z, sid, sig, H, z_top_um=float(n[2]) * H, z_bot_um=0.0, cjunc=cj, **kw)
    return res, calls, maps


def e_read(polys, n, rj=RJ, sid_edit=None):
    sid, pid, P = e_bed(polys, n)
    if sid_edit is not None:
        sid_edit(sid)
    reg = TCJ.registry(sid, P)
    res, calls, maps = e_solve_capture(sid, TCJ.sig_e(), n, TCJ.plan(reg, rj))
    cap = M.pick_electronic(calls, maps)
    return cap, quiet(M.read_electronic, cap), res


def ai_fixture():
    h = AI_H
    sid = np.full(AI_SHAPE, 6, np.int8)
    a0 = np.array((0.5 * h, -h, 2 * h))
    a1 = np.array((0.5 * h, 2 * h, 2 * h))
    pts = a0 + (a1 - a0) * np.linspace(0.0, 1.0, 13)[:, None]
    caps = FA.build_capsules(pts, np.zeros(len(pts), np.int64), np.ones(len(pts), np.int8))
    tab = S3.ionic_sigma_table(0.001, 0.003)
    plan = FA.build_plan(sid, tab, caps, lo=(0.0, 0.0, 0.0), vox=h, channel='ionic')
    return sid, tab, plan


def i_solve(sid, tab, h, plan=None):
    kw = dict(return_field=True, z_top_um=sid.shape[2] * h, z_bot_um=0.0)
    if plan is not None:
        kw['face_alpha'] = plan
    with TCJ.direct_solver():
        return quiet(S3.solve_sigma_z, sid, tab, h, **kw)


def i_cap(sid, tab, h, res):
    return M.ionic_capture({'sid': sid, 'sigma_of_sid': tab, 'vox': h, 'z_top_um': sid.shape[2] * h, 'z_bot_um': 0.0,
                            'area_um2': None}, res)


def rand_ion_grid(shape, seed):
    rng = np.random.default_rng(seed)
    return np.where(rng.random(shape) < 0.25, 5, 6).astype(np.int8)


def hand_grid_currents(sid, sig_cell, h, alpha):
    """독립 조립 (모듈 · 솔버와 다른 코드 · 조밀 풀이) — 직육면체 격자 · 모든 셀 도체 · 판 = k=0 층 (φ 1) · k=nz−1 층 (φ 0) ·
    면 g = 조화평균 σ·h × α (alpha = {(축, 아래 셀 선형번호): α} · α = 0 = 간선 없음) · 판 g = σ·h²/(h/2) → (φ 격자, I_bot, 면 전류 σ 단위
    {(축, 아래 선형): 위로 가는 전류}, 셀 |J| 격자 (옛 규약 — 축마다 두 면 |전류| 반씩 → √ΣJ²))."""
    shape = sid.shape
    N = int(np.prod(shape))
    st = (shape[1] * shape[2], shape[2], 1)
    sig = sig_cell.reshape(-1)
    L = np.zeros((N, N))
    b = np.zeros(N)
    faces = []
    for lin in range(N):
        ijk = np.unravel_index(lin, shape)
        for ax in range(3):
            if ijk[ax] + 1 >= shape[ax]:
                continue
            up = lin + st[ax]
            a = alpha.get((ax, lin), 1.0)
            if a == 0.0:
                faces.append((ax, lin, up, 0.0))
                continue
            g = 2.0 * sig[lin] * sig[up] / (sig[lin] + sig[up]) * h * a
            L[lin, lin] += g; L[up, up] += g; L[lin, up] -= g; L[up, lin] -= g
            faces.append((ax, lin, up, g))
    gpl = []
    for lin in range(N):
        k = np.unravel_index(lin, shape)[2]
        if k == 0:
            g = sig[lin] * h * h / (0.5 * h)
            L[lin, lin] += g; b[lin] += g; gpl.append((lin, g))
        if k == shape[2] - 1:
            g = sig[lin] * h * h / (0.5 * h)
            L[lin, lin] += g
    phi = np.linalg.solve(L, b)
    Ib = sum(g * (1.0 - phi[i]) for i, g in gpl)
    F = {}
    comp = np.zeros((3, N))
    for ax, lo, up, g in faces:
        f_sig = (g / h) * (phi[lo] - phi[up])
        F[(ax, lo)] = f_sig
        comp[ax, lo] += 0.5 * abs(f_sig)
        comp[ax, up] += 0.5 * abs(f_sig)
    jm = np.sqrt((comp ** 2).sum(0)).reshape(shape)
    return phi.reshape(shape), Ib, F, jm


def clone_cap(cap):
    """포착을 깊게 복사 (변이 시험이 원본을 건드리지 않게)."""
    new = dict(cap)
    res = dict(cap['res'])
    if isinstance(res.get('_cjunc'), dict):
        cjx = dict(res['_cjunc'])
        cjx['sys'] = {k: (np.array(v, copy=True) if isinstance(v, np.ndarray) else v) for k, v in cjx['sys'].items()}
        cjx['phi_dof'] = np.array(cjx['phi_dof'], copy=True)
        res['_cjunc'] = cjx
    if isinstance(res.get('cjunc'), dict):
        res['cjunc'] = dict(res['cjunc'])
    if isinstance(res.get('_face_alpha'), dict):
        fx = dict(res['_face_alpha'])
        fx['axes'] = tuple({k: np.array(v, copy=True) for k, v in a.items()} for a in fx['axes'])
        res['_face_alpha'] = fx
    if 'phi' in res:
        res['phi'] = np.array(res['phi'], copy=True)
    new['res'] = res
    if isinstance(cap.get('dmap'), dict):
        new['dmap'] = {k: (np.array(v, copy=True) if isinstance(v, np.ndarray) else v) for k, v in cap['dmap'].items()}
    return new


# ═════════════════════════ A — (a) 전자 F2 손 사슬 ═════════════════════════
@case('A')
def t_a_electronic_f2():
    if not need_m('A0 모듈 (rint2_current_density_figure) 있음'):
        return
    cap, rd, res = e_read(TCJ.F2, TCJ.F2_N)
    I = TCJ.chain_I([TCJ.G_PL] + [TCJ.G_AX] * 3 + [1e4 / RJ] + [TCJ.G_AX] * 4 + [TCJ.G_PL])
    chk('A1 판 전류 = 손 사슬 (판 + A 3 면 + 접합 + B 4 면 + 판 · 1e-12)', rel(rd['I_bot'], I) < 1e-12, f"{rd['I_bot']} ↔ {I}")
    ip = np.asarray(rd['planes']['I_plane'])
    chk('A2 모든 단면 전류 = I (직렬 사슬 · 판 결합은 맨 아래 · 맨 위 층뿐 · 1e-12)', np.all(np.abs(ip - I) < 1e-12 * I), f'{ip}')
    jm = rd['jmag']
    exp = {(1, 1, 0): I / 2, (1, 1, 1): I, (1, 1, 2): I, (1, 1, 3): math.sqrt(2) * I / 2, (2, 1, 3): math.sqrt(2) * I / 2,
           (2, 1, 5): I, (2, 1, 7): I / 2}
    bad = {c: (float(jm[c]), v) for c, v in exp.items() if rel(float(jm[c]), v) > 1e-12}
    chk('A3 셀 |J| = 손 값 — 접합 (면 관계) 이 끊긴 x 면 자리의 전류 · 판 결합 면 제외 (옛 규약) · 1e-12', not bad, f'{bad}')
    chk('A4 그림 밖 셀 = 0 (빈 셀 · 판에 안 닿는 셀)', float(jm[0, 0, 0]) == 0.0 and float(jm[4, 2, 7]) == 0.0)
    nf = rd['planes']
    chk('A5 면 아닌 접합 몫 = 0 (부호 · 절대 · 모든 단면)', np.all(np.asarray(nf['nonface_signed']) == 0.0)
        and np.all(np.asarray(nf['nonface_abs']) == 0.0))
    chk('A6 검사 1–5 전부 통과 (손 사슬 해)', all(v.get('ok') for v in rd['checks'].values()), f"{rd['checks']}")


# ═════════════════════════ AI — (a) 이온 face_alpha 독립 조립 ═════════════════════════
@case('AI')
def t_ai_ionic_alpha():
    if not need_m('AI0 모듈 있음'):
        return
    sid, tab, plan = ai_fixture()
    alpha = {}
    for ax, a in enumerate(plan['axes']):
        for lin, al in zip(a['lin'].tolist(), a['alpha'].tolist()):
            alpha[(ax, lin)] = al
    chk('AI1 계획 = α 0 면 하나 (기둥 0 z 면) · 부분 면 셋 (기둥 1 z 면 0.5 · x 면 두 개 0.125)',
        alpha.get((2, 1)) == 0.0 and alpha.get((2, 5)) == 0.5 and alpha.get((0, 1)) == 0.125 and alpha.get((0, 2)) == 0.125
        and len(alpha) == 4, f'{alpha}')
    res = i_solve(sid, tab, AI_H, plan)
    rd = quiet(M.read_ionic, i_cap(sid, tab, AI_H, res))
    sig_cell = S3.sigma_field(tab, sid)
    _phi, Ib, F, jm_hand = hand_grid_currents(sid, sig_cell, AI_H, alpha)
    chk('AI2 판 전류 = 독립 조립 (1e-12)', rel(rd['I_bot'], Ib) < 1e-12, f"{rd['I_bot']} ↔ {Ib}")
    d = float(np.max(np.abs(rd['jmag'] - jm_hand)) / max(float(np.max(jm_hand)), 1e-300))
    chk('AI3 셀 |J| = 독립 조립 (α 면 · 옛 규약 꼴 · 1e-12)', d < 1e-12, f'{d}')
    fz = rd.get('face_sigma')
    chk('AI4 α = 0 면 (기둥 0 · k 1|2) 전류 = 정확히 0', fz is not None and float(fz[2][0, 0, 1]) == 0.0,
        f'{None if fz is None else fz[2][0, 0, 1]}')
    chk('AI5 검사 1–5 전부 통과', all(v.get('ok') for v in rd['checks'].values()), f"{rd['checks']}")


# ═════════════════════════ B — (b) 옛 조화평균 읽기는 끊긴 · 막힌 면에 전류를 넣는다 (시연) ═════════════════════════
@case('B')
def t_b_old_reader_wrong():
    #  전자 F2 — 끊긴 x 면 (1,1,3)|(2,1,3) 의 참 전류 = 접합 전류 I · 옛 읽기 = 조화평균 g (σ_VGCF h = 100) × 접합 양쪽 Δφ
    sid, pid, P = e_bed(TCJ.F2, TCJ.F2_N)
    reg = TCJ.registry(sid, P)
    with TCJ.direct_solver():
        res = quiet(S3.solve_sigma_z, sid, TCJ.sig_e(), H, z_top_um=8.0, z_bot_um=0.0, cjunc=TCJ.plan(reg, RJ))
    I = TCJ.chain_I([TCJ.G_PL] + [TCJ.G_AX] * 3 + [1e4 / RJ] + [TCJ.G_AX] * 4 + [TCJ.G_PL])
    #  셀마다 dof 하나 (교차 셀 없음) — 전위를 셀에 놓고 옛 읽기를 돌린다 (모듈 무관 · 손 대응: 이 침대의 dof 는 cond C 순서 그대로)
    cond = S3.sigma_field(TCJ.sig_e(), sid) > 0
    Pg = np.zeros(sid.shape)
    Pg[cond] = res['_cjunc']['phi_dof']
    jm_old = S3._voxel_jmag(Pg, cond, S3.sigma_field(TCJ.sig_e(), sid))
    want = math.sqrt(2) * I / 2
    chk('B1 옛 읽기 (1,1,3) ≫ 참 값 (끊긴 면에 조화평균 전류 · 5 배 넘게 큼 — 고치기 전 = 옛 읽기 실패)',
        float(jm_old[1, 1, 3]) > 5.0 * want, f'{float(jm_old[1, 1, 3])} vs {want}')
    #  이온 AI — α = 0 면의 옛 읽기 전류 ≠ 0
    sid2, tab, plan = ai_fixture()
    r2 = i_solve(sid2, tab, AI_H, plan)
    sig2 = S3.sigma_field(tab, sid2)
    P2 = r2['phi']
    f_old = abs(2 * sig2[0, 0, 1] * sig2[0, 0, 2] / (sig2[0, 0, 1] + sig2[0, 0, 2]) * (P2[0, 0, 1] - P2[0, 0, 2]))
    chk('B2 옛 읽기 = 막힌 면 (α 0) 에 전류를 넣는다 (≠ 0)', f_old > 0.0, f'{f_old}')
    jm_old2 = S3._voxel_jmag(P2, r2['cond'], sig2)
    _p, _Ib, _F, jm_hand = hand_grid_currents(sid2, sig2, AI_H, {(0, 1): 0.125, (0, 2): 0.125, (2, 1): 0.0, (2, 5): 0.5})
    chk('B3 옛 읽기 셀 |J| ≠ 참 (독립 조립)', float(np.max(np.abs(jm_old2 - jm_hand))) > 1e-6 * float(np.max(jm_hand)))


# ═════════════════════════ C — (c) 옛 규약 비트 같음 ═════════════════════════
@case('C')
def t_c_bitid():
    if not need_m('C0 모듈 있음'):
        return
    h = 0.25
    sid = rand_ion_grid((3, 3, 4), 11)
    tab = S3.ionic_sigma_table(0.001, 0.003)
    res = i_solve(sid, tab, h)
    rd = quiet(M.read_ionic, i_cap(sid, tab, h, res))
    old = S3._voxel_jmag(res['phi'], res['cond'], S3.sigma_field(tab, sid))
    chk('C1 face_alpha · 접합 없는 해 → 셀 |J| = 옛 _voxel_jmag 비트 같음', rd['jmag'].dtype == old.dtype
        and rd['jmag'].tobytes() == old.tobytes())
    sid2, tab2, plan = ai_fixture()
    r2 = i_solve(sid2, tab2, AI_H, plan)
    rd2 = quiet(M.read_ionic, i_cap(sid2, tab2, AI_H, r2))
    old2 = S3._voxel_jmag(r2['phi'], r2['cond'], S3.sigma_field(tab2, sid2), iface_ctx=r2['_face_alpha'])
    chk('C2 face_alpha 해 → 셀 |J| = _voxel_jmag(iface_ctx = face_alpha 원장) 비트 같음 (같은 덮어쓰기 꼴 `_iface_override_g`)',
        rd2['jmag'].tobytes() == old2.tobytes())
    #  점군 · 통계 = field_point_cloud + payload 규약 (`scripts/mpm_webapp_payload.py` 이온 L3061–3068) — 부분추출 걸리게 예산 10
    pts, vals, st = S3.field_point_cloud(res, sid, tab, h, (5, 6, 8), max_points=10)
    p998 = max(float(st['p99_8']), 1e-30)
    vn = vals / p998
    ref = [[round(float(pts[i, 0]), 2), round(float(pts[i, 1]), 2), round(float(pts[i, 2]), 2), round(float(vn[i]), 4)]
           for i in range(len(pts))]
    got = M.field_points(rd, max_points=10)
    chk('C3 점군 (부분추출 · 좌표 · 장-p99.8 정규화 값) = field_point_cloud + payload 규약 같음', got == ref,
        f'{got[:2]} ↔ {ref[:2]}')
    s = rd['stats']
    #  ⚠ 부분추출 표지 (`subsampled`) 는 점 예산의 성질이라 장 통계가 아니라 스케일 (payload `cloud_subsampled`) 에서 본다
    #    (구현 중 고침 · 11-30 — 첫 판은 장 통계에 예산을 묶었다)
    fsc = M.field_scale(rd, max_points=10)
    chk('C4 장 전수 통계 (n · 평균 · p99.8 · 최대) = field_point_cloud stats 같음 · 부분추출 표지 = 같은 예산의 payload cloud_subsampled',
        all(s[k] == st[k] for k in ('n_total', 'mean', 'p99_8', 'max')) and fsc.get('cloud_subsampled') == bool(st['subsampled'])
        if len(got) else False, f'{s} ↔ {st} · {fsc.get("cloud_subsampled")}')


# ═════════════════════════ D — (d) 검사 1–5 변이 ═════════════════════════
def _fails(fn):
    ok, e = refused(fn, 'CHECKS_FAILED')
    return (set(getattr(e, 'failed', []) or []) if ok else None), e


@case('D')
def t_d_mutations():
    if not need_m('D0 모듈 있음'):
        return
    cap, rd, _res = e_read(TCJ.F2, TCJ.F2_N)
    chk('D1 변이 없음 = 통과', all(v.get('ok') for v in rd['checks'].values()))
    S = cap['res']['_cjunc']['sys']
    k_face = int(np.flatnonzero(S['CAT'] == 1)[1])                  # 축방향 VGCF 면 (판 결합 아님)
    m = clone_cap(cap); m['res']['_cjunc']['sys']['G'][k_face] *= 1.5
    f, e = _fails(lambda: M.read_electronic(m))
    chk('D2 G 하나 바꿈 → 검사 1 (잔차) · 4 (소산 = record) · 5 (지문) 실패 · 3 (판 전류) 그대로',
        f is not None and {'check1_node', 'check4_energy', 'check5_fp'} <= f and 'check3_plate' not in f, f'{f} {e}')
    m = clone_cap(cap)
    j = int(m['res']['_cjunc']['sys']['u'][k_face])
    m['res']['_cjunc']['phi_dof'][j] += 1.0e-3
    f, e = _fails(lambda: M.read_electronic(m))
    chk('D3 φ 하나 바꿈 → 검사 1 · 4 · 5 실패', f is not None and {'check1_node', 'check4_energy', 'check5_fp'} <= f, f'{f} {e}')
    m = clone_cap(cap); m['res']['_cjunc']['sys']['gb'][0] *= 1.5
    f, e = _fails(lambda: M.read_electronic(m))
    chk('D4 판 결합 g 바꿈 → 검사 1 · 3 (I_bot = record) · 4 · 5 실패',
        f is not None and {'check1_node', 'check3_plate', 'check4_energy', 'check5_fp'} <= f, f'{f} {e}')
    m = clone_cap(cap); m['fp'] = 'deadbeef' * 8
    f, e = _fails(lambda: M.read_electronic(m))
    chk('D5 원장 지문만 바꿈 → 검사 5 만 실패', f == {'check5_fp'}, f'{f} {e}')
    m = clone_cap(cap); sid2 = np.array(m['sid'], copy=True); sid2[4, 0, 0] = 6; m['sid'] = sid2
    f, e = _fails(lambda: M.read_electronic(m))
    chk('D6 다른 sid 를 읽기에 넘김 → 검사 5 (fp_sid) 실패', f is not None and 'check5_fp' in f, f'{f} {e}')
    #  이온 — face_alpha 원장 g · φ 격자
    sid3, tab, plan = ai_fixture()
    r3 = i_solve(sid3, tab, AI_H, plan)
    c3 = i_cap(sid3, tab, AI_H, r3)
    m = clone_cap(c3); m['res']['_face_alpha']['axes'][2]['g'][1] *= 2.0
    f, e = _fails(lambda: M.read_ionic(m))
    chk('D7 face_alpha 원장 g 바꿈 → 검사 5 실패 (원장 지문)', f is not None and 'check5_fp' in f, f'{f} {e}')
    m = clone_cap(c3); m['res']['phi'][1, 0, 2] += 1.0e-3
    f, e = _fails(lambda: M.read_ionic(m))
    chk('D8 φ 격자 바꿈 → 검사 5 (φ 지문) 실패', f is not None and 'check5_fp' in f, f'{f} {e}')


# ═════════════════════════ E — (e) dof → 셀 대응 ═════════════════════════
def _naive_ok(res, sid, sig):
    """고치기 전 설계 (cond C 순서 = dof 순서) 의 대응 · 일관성 (모듈 무관) → (길이 같음, 판 결합 셀 맞음, 끝 셀 sid 맞음)."""
    S = res['_cjunc']['sys']
    n = int(S['n'])
    cells = np.flatnonzero((S3.sigma_field(sig, sid) > 0).reshape(-1))
    if len(cells) != n:
        return False, None, None
    pe = res['plate_edges']
    plate_ok = True
    for side, A in (('bot', S['Ab']), ('top', S['At'])):
        lin = np.ravel_multi_index(tuple(np.asarray(c, np.int64) for c in pe[side][0]), sid.shape)
        plate_ok &= bool(np.array_equal(cells[A], lin))
    flat = sid.reshape(-1)
    nonj = S['CAT'] != 6
    end_ok = bool(np.all(flat[cells[S['u'][nonj]]] == S['IA'][nonj]) and np.all(flat[cells[S['v'][nonj]]] == S['IB'][nonj])
                  and np.all(flat[cells[S['u'][~nonj]]] == 3) and np.all(flat[cells[S['v'][~nonj]]] == 3))
    return True, plate_ok, end_ok


@case('E')
def t_e_mapping():
    def add_floating(sid):
        sid[5, 0, 4] = 1                                           # 고립 AM 셀 (판에도 · 다른 셀에도 안 닿음) = 부유
    #  고치기 전 설계 시연 (모듈 무관)
    sid, pid, P = e_bed(TCJ.F1, TCJ.F1_N)
    reg = TCJ.registry(sid, P)
    with TCJ.direct_solver():
        res1 = quiet(S3.solve_sigma_z, sid, TCJ.sig_e(), H, z_top_um=8.0, z_bot_um=0.0, cjunc=TCJ.plan(reg, RJ))
    same_len, _p, _e = _naive_ok(res1, sid, TCJ.sig_e())
    chk('E1 사례 1 (교차 셀 · 부유 0) — cond C 순서 대응 = 모양 불일치 (푼 dof = 도체 셀 + 1)', not same_len,
        f"n {res1['_cjunc']['sys']['n']}")
    sid2, pid2, P2 = e_bed(TCJ.F1, TCJ.F1_N)
    add_floating(sid2)
    reg2 = TCJ.registry(sid2, P2)
    with TCJ.direct_solver():
        res2 = quiet(S3.solve_sigma_z, sid2, TCJ.sig_e(), H, z_top_um=8.0, z_bot_um=0.0, cjunc=TCJ.plan(reg2, RJ))
    same_len2, plate2, end2 = _naive_ok(res2, sid2, TCJ.sig_e())
    chk('E2 사례 2 (교차 셀 + 부유 셀) — 길이는 같다 (조용함)', same_len2, f"n {res2['_cjunc']['sys']['n']}")
    chk('E3 사례 2 — cond C 순서 대응은 섬유 B 의 dof 를 부유 AM 셀 자리에 놓는다 (끝 셀 sid 불일치 = 조용한 오배치)',
        same_len2 and end2 is False, f'plate {plate2} end {end2}')
    if not need_m('E4 모듈 있음'):
        return
    cap, rd, res = e_read(TCJ.F1, TCJ.F1_N)
    dm = cap['dmap']
    cross = int(np.ravel_multi_index((1, 1, 3), TCJ.F1_N))
    at = np.flatnonzero(dm['dof_cell'] == cross)
    chk('E4 래퍼 대응 — 교차 셀 (1,1,3) = dof 둘 · 섬유 둘 (fid 10 · 20)', len(at) == 2
        and sorted(dm['dof_fid'][at].tolist()) == [10, 20], f"{at} {dm['dof_fid'][at] if len(at) else None}")
    chk('E5 래퍼 대응 검사 통과 (판 결합 셀 · 끝 셀 sid · 면 관계)', rd['checks']['map']['ok'], f"{rd['checks']['map']}")
    cap2, rd2, _r2 = e_read(TCJ.F1, TCJ.F1_N, sid_edit=add_floating)
    dm2 = cap2['dmap']
    flo = int(np.ravel_multi_index((5, 0, 4), TCJ.F1_N))
    chk('E6 사례 2 — 래퍼 대응: 부유 셀은 어느 dof 에도 없다 · 교차 셀 dof 둘 그대로 · 검사 통과',
        flo not in set(dm2['dof_cell'].tolist()) and int(np.sum(dm2['dof_cell'] == cross)) == 2 and rd2['checks']['map']['ok'])
    #  R_j = 0 축약 (S3 c = 1 · SDCP 근접 instance 축약) → 읽기 거부
    sid3, reg3, allr = TCJ._s3_fixture()
    p1 = TCJ.plan(reg3, 1e3, sdcp_mod={'c': 1.0})
    _res3, calls3, maps3 = e_solve_capture(sid3, TCJ.sig_e(), TCJ.F1_N, p1)
    ok, e = refused(lambda: M.pick_electronic(calls3, maps3), 'MAP_CONTRACTED')
    chk('E7 R_j = 0 축약 (c = 1) 이 하나라도 있으면 읽기 거부 (MAP_CONTRACTED)', ok, f'{e!r}')


# ═════════════════════════ F — (f) 래퍼 켬 ↔ 끔 · 포착 4중 가드 ═════════════════════════
def _fa_cj_fixture():
    P = TCJ.rows(TCJ.F1)
    sd = TCJ.rows([[(1.5, 2.5, 3.5)]], phase=5, kind=0, fid0=700)
    pt = TCJ.rows([[(1.5, 0.5, 3.5), (1.5, 2.5, 3.5)]], phase=4, fid0=900)
    allr = TCJ.cat_rows(P, sd, pt)
    sid, pid = TCJ.bed(allr, TCJ.F1_N, stamp=allr[1] != 4)
    sig = TCJ.sig_e()
    cj = TCJ.plan(TCJ.registry(sid, allr), 1e3, ptfe_stamp='face_alpha', ptfe_jlaw='P0')
    m4 = allr[1] == 4
    fa = FA.build_plan(sid, sig, FA.build_capsules(allr[0][m4], allr[2][m4], allr[3][m4]), lo=(0.0, 0.0, 0.0), vox=H,
                       channel='electronic', pid=pid)
    return sid, pid, sig, cj, fa


def _same_res(a, b):
    if np.float64(a['sigma_eff']).tobytes() != np.float64(b['sigma_eff']).tobytes():
        return False
    if a['n_dof'] != b['n_dof'] or a['cg_info'] != b['cg_info'] or np.float64(a['resid']).tobytes() != np.float64(b['resid']).tobytes():
        return False
    sa, sb = a['_cjunc']['sys'], b['_cjunc']['sys']
    for k in sa:
        if isinstance(sa[k], np.ndarray):
            if sa[k].dtype != sb[k].dtype or sa[k].tobytes() != sb[k].tobytes():
                return False
        elif sa[k] != sb[k]:
            return False
    return a['_cjunc']['phi_dof'].tobytes() == b['_cjunc']['phi_dof'].tobytes()


@case('F')
def t_f_wrapper():
    sid, pid, sig, cj, fa = _fa_cj_fixture()
    before = TCJ._CG_CALLS[0]
    err = None
    try:
        with TCJ.direct_solver():
            quiet(S3.solve_sigma_z, sid, sig, H, return_field=True, z_top_um=8.0, z_bot_um=0.0, cjunc=cj, face_alpha=fa, pid=pid)
    except ValueError as e:
        err = e
    chk('F1 고치기 전 설계 (접합 풀이에 return_field=True) = CG 전 거부 (시연 · cjunc_require_quantitative)',
        err is not None and TCJ._CG_CALLS[0] == before, f'{err!r} CG {TCJ._CG_CALLS[0] - before}')
    if not need_m('F2 모듈 있음'):
        return
    with TCJ.direct_solver():
        r_off = quiet(S3.solve_sigma_z, sid, sig, H, z_top_um=8.0, z_bot_um=0.0, cjunc=cj, face_alpha=fa, pid=pid)
    sentinel_hits = []

    def sentinel(frame, event, arg):
        sentinel_hits.append(event)
    sys.setprofile(sentinel)
    try:
        r_on, calls, maps = e_solve_capture(sid, sig, TCJ.F1_N, cj, face_alpha=fa, pid=pid)
        restored = sys.getprofile() is sentinel
    finally:
        sys.setprofile(None)
    chk('F2 래퍼 켬 ↔ 끔 — σ · resid · n_dof · cg_info · 간선 원장 sys · φ_dof 비트 같음 (접합 + face_alpha · return_field=False)',
        _same_res(r_on, r_off))
    chk('F3 build 뒤 앞 프로파일러 복원 (sys.getprofile)', restored)
    rec = maps[0] if maps else {}
    chk('F4 정상 반환 포착 = 1 회 (조립기 하나)', len(maps) == 1 and len(rec.get('hits', [])) == 1, f'{len(maps)} {rec.get("hits") and len(rec["hits"])}')
    cap = M.pick_electronic(calls, maps)
    rd = quiet(M.read_electronic, cap)
    chk('F5 접합 + face_alpha 해 읽기 = 검사 전부 통과', all(v.get('ok') for v in rd['checks'].values()), f"{rd['checks']}")
    #  ① 조기 사유 반환 (R_j = ∞ → 관통 없음 · `_assemble` 이 {'reason'} 로 반환 · new 없음)
    sidF, pidF, PF = e_bed(TCJ.F1, TCJ.F1_N)
    regF = TCJ.registry(sidF, PF)
    r_inf, calls_i, maps_i = e_solve_capture(sidF, TCJ.sig_e(), TCJ.F1_N, TCJ.plan(regF, math.inf, allow_rj_limits=True))
    chk('F6 조기 사유 반환 — 포착 0 회 · 사유 기록 · 예외 없음', len(maps_i) == 1 and len(maps_i[0]['hits']) == 0
        and maps_i[0].get('reason') == 'no_through_component', f"{[(len(r['hits']), r.get('reason')) for r in maps_i]}")
    ok, e = refused(lambda: M.assembler_dof_map(maps_i[0]), 'MAP_CAPTURE_COUNT')
    chk('F7 조기 사유 반환 기록 → 대응 거부 (MAP_CAPTURE_COUNT)', ok, f'{e!r}')
    ok, e = refused(lambda: M.pick_electronic(calls_i, maps_i), 'PICK_ELECTRONIC')
    chk('F8 조기 반환 해 (접합 원장 없음) → 고르기 거부 (PICK_ELECTRONIC)', ok, f'{e!r}')
    #  ② 예외 언와인드 ('return' · arg None) — build 안에서 IndexError · 앞 프로파일러 복원 · 포착 0
    asm = maps[0]['asm']
    sys.setprofile(sentinel)
    raised = None
    try:
        with M.capture_assembler_maps() as recs:
            try:
                asm.build(np.array([10 ** 9]), np.array([1.0]), np.zeros(0, np.int64), np.zeros(0), None, None)
            except IndexError as ex:
                raised = ex
        restored2 = sys.getprofile() is sentinel
    finally:
        sys.setprofile(None)
    chk('F9 예외 — 그대로 전파 · 포착 0 · 오류 기록 · 앞 프로파일러 복원', raised is not None and restored2 and len(recs) == 1
        and len(recs[0]['hits']) == 0 and recs[0].get('error'), f'{raised!r} {restored2} {recs}')
    ok, e = refused(lambda: M.assembler_dof_map(recs[0]), 'MAP_BUILD_ERROR')
    chk('F10 예외 기록 → 대응 거부 (MAP_BUILD_ERROR)', ok, f'{e!r}')
    #  ③ 반사실 중첩 — 같은 창에서 counterfactual=True 조립이 먼저 반환 (반환 사건 2 회) → 주 계만 1 회
    ORIG = CJ.CjuncAssembler.build
    sid2, pid2, P2 = e_bed(TCJ.F2, TCJ.F2_N)
    reg2 = TCJ.registry(sid2, P2)
    cj2 = TCJ.plan(reg2, RJ)

    def cf_hook(self, *a, **k):
        self._assemble(*a, counterfactual=True, **k)
        return ORIG(self, *a, **k)
    _r, calls_c, maps_c = e_solve_capture(sid2, TCJ.sig_e(), TCJ.F2_N, cj2, build_hook=cf_hook)
    chk('F11 반사실 중첩 — _assemble 반환 사건 2 회 · 포착 1 회 (가드 ③)', len(maps_c) == 1 and maps_c[0]['n_assemble_returns'] == 2
        and len(maps_c[0]['hits']) == 1, f"{[(r['n_assemble_returns'], len(r['hits'])) for r in maps_c]}")
    chk('F12 반사실 중첩 → 대응 · 읽기 통과', all(v.get('ok') for v in quiet(M.read_electronic, M.pick_electronic(calls_c, maps_c))['checks'].values()))
    real = M.is_main_assemble_return

    def no_g3(frame, event, arg, asm_):
        if event != 'return' or frame.f_code is not CJ.CjuncAssembler._assemble.__code__:
            return False
        loc = frame.f_locals
        return loc.get('self') is asm_ and isinstance(arg, tuple) and len(arg) == 2 and 'reason' not in arg[0]
    M.is_main_assemble_return = no_g3
    try:
        _r, calls_m, maps_m = e_solve_capture(sid2, TCJ.sig_e(), TCJ.F2_N, cj2, build_hook=cf_hook)
    finally:
        M.is_main_assemble_return = real
    ok, e = refused(lambda: M.pick_electronic(calls_m, maps_m), 'MAP_CAPTURE_COUNT')
    chk('F13 변이 — 가드 ③ 뺌 → 2 회 포착 → 거부 (가드가 옳은 이유로 일한다)', ok and len(maps_m[0]['hits']) == 2, f'{e!r}')
    #  ④ 다른 조립기 — 같은 창에서 얕은 복사본의 _assemble (self ≠ 이 build 의 조립기)
    def other_hook(self, *a, **k):
        copy.copy(self)._assemble(*a, **k)
        return ORIG(self, *a, **k)
    _r, calls_o, maps_o = e_solve_capture(sid2, TCJ.sig_e(), TCJ.F2_N, cj2, build_hook=other_hook)
    chk('F14 다른 조립기 _assemble — 포착 1 회 (가드 ②)', len(maps_o) == 1 and maps_o[0]['n_assemble_returns'] == 2
        and len(maps_o[0]['hits']) == 1)

    def no_g2(frame, event, arg, asm_):
        if event != 'return' or frame.f_code is not CJ.CjuncAssembler._assemble.__code__:
            return False
        loc = frame.f_locals
        return (not loc.get('counterfactual', False)) and isinstance(arg, tuple) and len(arg) == 2 and 'reason' not in arg[0]
    M.is_main_assemble_return = no_g2
    try:
        _r, calls_m2, maps_m2 = e_solve_capture(sid2, TCJ.sig_e(), TCJ.F2_N, cj2, build_hook=other_hook)
    finally:
        M.is_main_assemble_return = real
    ok, e = refused(lambda: M.pick_electronic(calls_m2, maps_m2), 'MAP_CAPTURE_COUNT')
    chk('F15 변이 — 가드 ② 뺌 → 2 회 포착 → 거부', ok, f'{e!r}')
    #  ⑤ 붙잡은 값 변조 → sys 재구성 불일치
    _r, calls_v, maps_v = e_solve_capture(sid2, TCJ.sig_e(), TCJ.F2_N, cj2)
    h0 = maps_v[0]['hits'][0]
    new = np.array(h0['new'], copy=True)
    kk = np.flatnonzero(new >= 0)
    new[kk[0]], new[kk[1]] = new[kk[1]], new[kk[0]]
    h0['new'] = new
    ok, e = refused(lambda: M.pick_electronic(calls_v, maps_v), 'MAP_REBUILD_MISMATCH')
    chk('F16 붙잡은 new 변조 (두 dof 번호 바꿈) → 재구성 불일치 거부 (MAP_REBUILD_MISMATCH)', ok, f'{e!r}')


# ═════════════════════════ G — (g) 단면 보존 일반화 키르히호프 ═════════════════════════
def frac_solve(n, edges, bot, top):
    """유리수 조밀 풀이 (모듈 무관) → φ (Fraction 목록)."""
    A = [[Fraction(0)] * n for _ in range(n)]
    b = [Fraction(0)] * n
    for u, v, g in edges:
        g = Fraction(g)
        A[u][u] += g; A[v][v] += g; A[u][v] -= g; A[v][u] -= g
    for i, g in bot:
        A[i][i] += Fraction(g); b[i] += Fraction(g)
    for i, g in top:
        A[i][i] += Fraction(g)
    for c in range(n):
        p = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[p] = A[p], A[c]; b[c], b[p] = b[p], b[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
                b[r] -= f * b[c]
    return [b[i] / A[i][i] for i in range(n)]


def frac_planes(nz, node_z, edges, bot, top, phi, idx_skip=(), top_sign=+1):
    Ib = sum(Fraction(g) * (1 - phi[i]) for i, g in bot)
    out = []
    for k in range(nz - 1):
        Ip = Fraction(0)
        for j, (u, v, g) in enumerate(edges):
            if j in idx_skip:
                continue
            zu, zv = node_z[u], node_z[v]
            if min(zu, zv) <= k < max(zu, zv):
                Ip += (1 if zv > zu else -1) * Fraction(g) * (phi[u] - phi[v])
        ba = sum(Fraction(g) * (1 - phi[i]) for i, g in bot if node_z[i] > k)
        tb = sum(Fraction(g) * phi[i] for i, g in top if node_z[i] <= k)
        out.append((Ip, Ip + ba + top_sign * tb))
    return Ib, out


AGY_Z = {0: 0, 1: 1, 2: 2, 3: 3, 4: 1, 5: 2, 6: 3}
AGY_FACE = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (4, 5, 1), (5, 6, 1)]
AGY_BOT = [(0, 2), (4, 2)]
AGY_TOP = [(3, 2), (6, 2)]
#  위 판 부호 손 계산 (설계 §2-3) — 두 열이 따로인 기둥 · 열 0 = k 0..3 · 열 1 = k 0..2 (위 판 결합 k = 2)
SGN_Z = {0: 0, 1: 1, 2: 2, 3: 3, 4: 0, 5: 1, 6: 2}
SGN_EDGES = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (4, 5, 1), (5, 6, 1)]
SGN_BOT = [(0, 2), (4, 2)]
SGN_TOP = [(3, 2), (6, 2)]


def float_system(n, node_z, edges, bot, top, phi=None):
    """같은 회로의 부동소수 배열 (모듈 plane_balance 입력) — φ 없으면 직접 풀이."""
    u = np.array([e[0] for e in edges], np.int64); v = np.array([e[1] for e in edges], np.int64)
    G = np.array([float(e[2]) for e in edges])
    Ab = np.array([i for i, _ in bot], np.int64); gb = np.array([float(g) for _, g in bot])
    At = np.array([i for i, _ in top], np.int64); gt = np.array([float(g) for _, g in top])
    L = np.zeros((n, n)); b = np.zeros(n)
    for a_, b_, g in zip(u, v, G):
        L[a_, a_] += g; L[b_, b_] += g; L[a_, b_] -= g; L[b_, a_] -= g
    for i, g in zip(Ab, gb):
        L[i, i] += g; b[i] += g
    for i, g in zip(At, gt):
        L[i, i] += g
    if phi is None:
        phi = np.linalg.solve(L, b)
    r = b - L @ phi
    rowabs = np.abs(b) + np.abs(L) @ np.abs(phi)
    z = np.array([node_z[i] for i in range(n)], np.int64)
    I = G * (phi[u] - phi[v])
    Ib_e = gb * (1.0 - phi[Ab]); It_e = gt * phi[At]
    return dict(z_u=z[u], z_v=z[v], I_uv=I, Ab_z=z[Ab], Ib_e=Ib_e, At_z=z[At], It_e=It_e, node_z=z, r=r, rowabs=rowabs, phi=phi)


def pb(nz, fs, nonface=None, **over):
    kw = dict(fs)
    kw.pop('phi', None)
    kw.update(over)
    return M.plane_balance(nz, kw['z_u'], kw['z_v'], kw['I_uv'], kw['Ab_z'], kw['Ib_e'], kw['At_z'], kw['It_e'], kw['node_z'],
                           kw['r'], kw['rowabs'], nonface=nonface)


@case('G')
def t_g_planes():
    #  agy Part A · B 유리수 — 옛 검사 (모든 단면 합 = I_bot) 는 정확한 해에서 거짓 (시연 · 모듈 무관)
    phiA = frac_solve(7, AGY_FACE, AGY_BOT, AGY_TOP)
    IbA, plA = frac_planes(4, AGY_Z, AGY_FACE, AGY_BOT, AGY_TOP, phiA)
    chk('G1 Part A — I_bot 7/12 · z = 0.5 모든 간선 합 1/4 ≠ I_bot (옛 검사 = 정확한 해에서 거짓)',
        IbA == Fraction(7, 12) and plA[0][0] == Fraction(1, 4))
    edB = AGY_FACE + [(0, 5, 1)]
    phiB = frac_solve(7, edB, AGY_BOT, AGY_TOP)
    IbB, plB = frac_planes(4, AGY_Z, edB, AGY_BOT, AGY_TOP, phiB)
    _IbF, plBf = frac_planes(4, AGY_Z, edB, AGY_BOT, AGY_TOP, phiB, idx_skip=(5,))
    chk('G2 Part B — I_bot 68/105 · z = 1.5 면 간선만 10/21 · z = 0.5 모든 간선 2/5 (둘 다 ≠ I_bot)',
        IbB == Fraction(68, 105) and plBf[1][0] == Fraction(10, 21) and plB[0][0] == Fraction(2, 5))
    chk('G3 일반화 키르히호프 (위 판 항 +) — Part A · B 의 모든 단면 = I_bot (유리수 정확)',
        all(x[1] == IbA for x in plA) and all(x[1] == IbB for x in plB))
    phiS = frac_solve(7, SGN_EDGES, SGN_BOT, SGN_TOP)
    IbS, plS = frac_planes(4, SGN_Z, SGN_EDGES, SGN_BOT, SGN_TOP, phiS)
    _IbS, plSm = frac_planes(4, SGN_Z, SGN_EDGES, SGN_BOT, SGN_TOP, phiS, top_sign=-1)
    chk('G4 위 판 부호 손 계산 (위 판 결합 k 2 인 열) — I_bot 7/12 · z 2.5 단면 1/4 · + 꼴 7/12 · − 꼴 −1/12',
        IbS == Fraction(7, 12) and plS[2][0] == Fraction(1, 4) and plS[2][1] == Fraction(7, 12) and plSm[2][1] == Fraction(-1, 12))
    if not need_m('G5 모듈 있음'):
        return
    for nm, n_, zz, ed, bo, to in (('A', 7, AGY_Z, AGY_FACE, AGY_BOT, AGY_TOP), ('B', 7, AGY_Z, edB, AGY_BOT, AGY_TOP),
                                   ('부호', 7, SGN_Z, SGN_EDGES, SGN_BOT, SGN_TOP)):
        fs = float_system(n_, zz, ed, bo, to)
        out = pb(4, fs)
        err = np.abs(np.asarray(out['err']))
        chk(f'G5 모듈 plane_balance {nm} — 정확한 해 오차 ≤ 반올림 한계 · 통과', out['ok'] and np.all(err <= np.asarray(out['tol'])),
            f"{out['err']} tol {out['tol']}")
    fs = float_system(7, AGY_Z, edB, AGY_BOT, AGY_TOP)
    out = pb(4, fs)
    want = [float(Fraction(2, 5)), float(Fraction(68, 105)), float(Fraction(68, 105))]
    chk('G6 모듈 I_plane (모든 간선 · 부호 · 2 층 점프 간선 = 건너는 단면마다) = 유리수 값 (1e-12)',
        all(rel(a, b) < 1e-12 for a, b in zip(out['I_plane'], want)), f"{out['I_plane']} ↔ {want}")
    #  근사 해 — φ 를 흔들어도 잔차 회계로 닫힌다 (오차 = −Σ r 이 항등식) · 잔차 몫은 보고 (0 아님)
    rng = np.random.default_rng(5)
    phi_ap = fs['phi'] + 1e-3 * rng.standard_normal(7)
    fa_ = float_system(7, AGY_Z, edB, AGY_BOT, AGY_TOP, phi=phi_ap)
    oa = pb(4, fa_)
    chk('G7 근사 해 — 반공간 잔차 합으로 닫힘 (통과) · 잔차 몫 ≠ 0 (보고)', oa['ok'] and np.max(np.abs(np.asarray(oa['R']))) > 1e-6,
        f"{oa['err']} R {oa['R']}")
    #  변이 — 간선 전류 하나 · z 하나 뒤집기 · 접합 간선 빼기 (잔차는 원 계)
    I2 = np.array(fs['I_uv'], copy=True); I2[1] *= 1.1
    o1 = pb(4, fs, I_uv=I2)
    zu2 = np.array(fs['z_u'], copy=True); zv2 = np.array(fs['z_v'], copy=True)
    zu2[1], zv2[1] = zv2[1], zu2[1]
    o2 = pb(4, fs, z_u=zu2, z_v=zv2)
    keep = np.arange(len(fs['I_uv'])) != 5
    o3 = pb(4, fs, z_u=fs['z_u'][keep], z_v=fs['z_v'][keep], I_uv=fs['I_uv'][keep])
    chk('G8 변이 (간선 전류 ×1.1 · z 뒤집기 · 2 층 점프 접합 간선 빼기) = 셋 다 잡음 (오차 > 1e3 × 한계)',
        all((not o['ok']) and np.max(np.abs(o['err']) / np.maximum(o['tol'], 1e-300)) > 1e3 for o in (o1, o2, o3)),
        f"{[o['ok'] for o in (o1, o2, o3)]}")
    #  모서리 접합 (FC · 실 접합 원장) — 판 3.5 를 접합 간선만 건넌다
    cap, rd, _r = e_read(FC, FC_N)
    I = TCJ.chain_I([TCJ.G_PL] + [TCJ.G_AX] * 3 + [1e4 / RJ] + [TCJ.G_AX] * 3 + [TCJ.G_PL])
    pl = rd['planes']
    chk('G9 FC 손 사슬 · 검사 2 통과 · 판 3 (z 3.5) 면 아닌 접합 몫 부호 = 절대 = 1 · 다른 판 0',
        rel(rd['I_bot'], I) < 1e-12 and rd['checks']['check2_plane']['ok'] and rel(pl['nonface_signed'][3], 1.0) < 1e-12
        and rel(pl['nonface_abs'][3], 1.0) < 1e-12 and all(pl['nonface_abs'][k] == 0.0 for k in (0, 1, 2, 4, 5, 6)),
        f"{pl['nonface_signed']} {pl['nonface_abs']}")
    jm = rd['jmag']
    chk('G10 FC 셀 |J| — 모서리 접합은 셀 그림 밖: (1,1,3) = 아래 면 전류의 반 · (2,2,4) = 위 면 전류의 반',
        rel(float(jm[1, 1, 3]), I / 2) < 1e-12 and rel(float(jm[2, 2, 4]), I / 2) < 1e-12, f'{jm[1, 1, 3]} {jm[2, 2, 4]} I {I}')
    #  JSON 몫 최대 = 모든 단면 k + ½ (설계 §2 '단면마다' · 판 결합 회계와 무관 → interior 로 좁히지 않음 · 키 이름이 그 뜻)
    nj = M.field_scale(rd).get('nonface_junction_share') or {}
    sec = {s.get('label'): s for s in nj.get('sections') or []}
    chk('G11 FC field_scale 몫 최대 키 = 모든 단면 (max_abs_signed_all_planes · max_abs_all_planes = 1 · 옛 interior 키 없음) · '
        '간선 1 · 0.5T 단면 부호 = 절대 = 1',
        rel(nj.get('max_abs_signed_all_planes') or 0.0, 1.0) < 1e-12 and rel(nj.get('max_abs_all_planes') or 0.0, 1.0) < 1e-12
        and 'max_signed_interior' not in nj and 'max_abs_interior' not in nj and nj.get('n_nonface_junction_edges') == 1
        and rel((sec.get('0.5T') or {}).get('signed') or 0.0, 1.0) < 1e-12 and rel((sec.get('0.5T') or {}).get('abs') or 0.0, 1.0) < 1e-12,
        f'{nj}')


# ═════════════════════════ H — PV3R-P2-02 면 아닌 접합 몫 부호 · 절대 ═════════════════════════
@case('H')
def t_h_nonface_shares():
    if not need_m('H0 모듈 있음'):
        return
    z_u = np.array([0, 2, 0], np.int64); z_v = np.array([2, 0, 1], np.int64)
    I = np.array([0.4, 0.4, 1.0])              # 간선 1 은 위 (2) → 아래 (0) 로 0.4 (위로 = −0.4)
    nonface = np.array([True, True, False])
    s, a = M.nonface_plane_shares(3, z_u, z_v, I, nonface, 1.0)
    chk('H1 위 · 아래 반대 방향 두 접합 (+0.4 · −0.4) → 부호 합 0.0 · 절대 합 0.8 (단면 0 · 1 모두)',
        np.allclose(s, [0.0, 0.0], atol=1e-15) and np.allclose(a, [0.8, 0.8], atol=1e-15), f'{s} {a}')


# ═════════════════════════ O — 출력 (payload JSON · 등록 · 그림 · 뷰어 색 · 눈금) ═════════════════════════
def _node(script):
    try:
        r = subprocess.run(['node', '-e', script], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError) as e:
        return None, str(e)
    if r.returncode:
        return None, r.stderr[-400:]
    return json.loads(r.stdout.strip().splitlines()[-1]), None


def _js_fn(src, name):
    sys.path.insert(0, WEBAPP)
    from test_closed_param_labels import js_fn          # noqa: E402  (뷰어 JS 를 잘라 node 로 — 같은 도구)
    return js_fn(src, name)


@case('O')
def t_o_outputs():
    if not need_m('O0 모듈 있음'):
        return
    cap, rd, res = e_read(TCJ.F2, TCJ.F2_N)
    data = M.payload_json(rd, base=None, label='SBE_test')
    s3d = (data.get('mpm_metrics') or {}).get('step3') or {}
    fs = s3d.get('field_scale_e') or {}
    chk('O1 payload — kind mpm · particles · electronic_field [x,y,z,v] · field_scale_e (percentile_basis full_field)',
        data.get('kind') == 'mpm' and isinstance(data.get('particles'), list) and len(data.get('electronic_field') or []) > 0
        and all(len(p) == 4 for p in data['electronic_field']) and fs.get('percentile_basis') == 'full_field', f'{list(data)} {fs}')
    chk('O2 field_scale_e — 출처 · 범위 문구 ("복셀 면 및 면-인접 접합만") · 면 아닌 접합 몫 (단면마다 부호 · 절대)',
        fs.get('field_source') == M.FIELD_SOURCE_E and '복셀 면 및 면-인접 접합만' in str(fs.get('cell_j_scope'))
        and all({'signed', 'abs'} <= set(s_) for s_ in ((fs.get('nonface_junction_share') or {}).get('sections') or [{}]))
        and len((fs.get('nonface_junction_share') or {}).get('sections') or []) == 3, f'{fs}')
    voxcm = H * 1e-4
    p998 = rd['stats']['p99_8']
    jm = rd['sigma_eff'] / (8.0 * 1e-4)
    chk('O3 field_scale_e 수 = payload 규약 (j_top = p99.8/vox_cm · focus = j_top/J_app · 4 자리)',
        fs.get('j_top_A_cm2_per_V') == float(f'{p998 / voxcm:.4g}') and fs.get('focus_top') == float(f'{(p998 / voxcm) / jm:.4g}')
        and fs.get('j_mean_z_A_cm2_per_V') == float(f'{jm:.4g}') and 'focus_basis' in fs, f'{fs}')
    vmax = max(p[3] for p in data['electronic_field'])
    chk('O4 점 값 = |J| / 장 p99.8 (최대 = max/p99.8 · 4 자리)', abs(vmax - round(rd['stats']['max'] / p998, 4)) < 1e-12, f'{vmax}')
    ion = M.payload_json(quiet(M.read_ionic, i_cap(*ai_fixture()[:2], AI_H, i_solve(*ai_fixture()[:2], AI_H, ai_fixture()[2]))),
                         base=data, label='SBE_test')
    fsi = ion['mpm_metrics']['step3'].get('field_scale_ion') or {}
    chk('O5 이온을 같은 payload 에 붙임 — ionic_field · field_scale_ion (출처 이온) · 전자 칸 그대로',
        len(ion.get('ionic_field') or []) > 0 and fsi.get('field_source') == M.FIELD_SOURCE_ION
        and ion['electronic_field'] == data['electronic_field'], f'{fsi}')
    if sys.version_info >= (3, 10):
        sys.path.insert(0, WEBAPP)
        import mpm_lab_register as reg                      # noqa: E402
        tmp = tempfile.mkdtemp(prefix='r2cd_')
        try:
            pid, d, meta = reg.register_local(json.loads(json.dumps(ion)), 'r2cd test', tmp)
            ok = os.path.isfile(os.path.join(d, 'payload.json'))
        except Exception as e:                              # noqa: BLE001
            ok, meta = False, e
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
        chk('O6 mpm_lab 등록 (register_local · app.py 무변경) = 받음', ok, f'{meta}')
    else:
        print('  N/A   O6 mpm_lab 등록 (webapp 모듈 = Python ≥ 3.10 문법 · 이 인터프리터에선 건너뜀)')
    #  그림 — 두 침대 (F2 = A · FC = B) · 공동 천장 = p99.8 max
    capB, rdB, _ = e_read(FC, FC_N)
    tmp = tempfile.mkdtemp(prefix='r2cd_fig_')
    try:
        bA = M.section_bundle(rd, 'A')
        bB = M.section_bundle(rdB, 'B')
        M.save_bundle(bA, os.path.join(tmp, 'A'))
        bA2 = M.load_bundle(os.path.join(tmp, 'A'))
        out = M.render_figure(bA2, bB, os.path.join(tmp, 'fig'))
        files = [out['png'], out['svg'], out['colorbar_png'], out['colorbar_svg'], out['caption'], out['csv']]
        ceil_want = max(bA['p998_A_cm2'], bB['p998_A_cm2'])
        chk('O7 그림 PNG · SVG · 컬러바 PNG · SVG · 캡션 · CSV 생성 · 공동 천장 = 두 침대 p99.8 max · 천장 침대 표지',
            all(os.path.isfile(f) and os.path.getsize(f) > 0 for f in files) and out['ceiling_A_cm2'] == ceil_want
            and out['ref_label'] == ('A' if bA['p998_A_cm2'] >= bB['p998_A_cm2'] else 'B'), f'{out}')
        cap_txt = open(out['caption'], encoding='utf-8').read()
        chk('O8 캡션 — 범위 문구 · 두 몫 (부호 · 절대) · 수송 시험 한정 문장', '복셀 면 및 면-인접 접합만' in cap_txt
            and '부호' in cap_txt and '절대' in cap_txt and '반응 없음' in cap_txt)
        chk('O9 저장 · 다시 읽기 = 단면 값 같음', all(np.array_equal(bA['sections'][k]['J'], bA2['sections'][k]['J'])
                                              for k in bA['sections']))
        #  눈금 = 웹앱 컬러바와 같은 수 (옛 원고 S14 · S15 규약 — 뷰어 _focusTicks 는 JSON field_scale.focus_top (4 자리) 을 쓴다)
        ft = M.field_scale(rd if bA['p998_A_cm2'] >= bB['p998_A_cm2'] else rdB)['focus_top']
        want_t = M.focus_ticks(ft)
        chk('O12 그림 눈금 = 천장 침대 field_scale.focus_top (4 자리 · 웹앱 컬러바와 같은 수) 의 눈금 — 글자 · 위치 같음',
            out['ticks'] == want_t, f"{out['ticks'][-1]} ↔ {want_t[-1]} (focus_top {ft})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    #  색 · 눈금 = 뷰어 (node 대조)
    src = open(os.path.join(WEBAPP, 'static', 'js', 'viewer3d.js'), encoding='utf-8').read()
    ts = [0.0, 0.05, 0.1, 0.2, 0.25, 0.33, 0.5, 0.62, 0.75, 0.9, 1.0]
    js, why = _node(_js_fn(src, 'jetColor') + f'\nconsole.log(JSON.stringify({json.dumps(ts)}.map(jetColor)));')
    chk('O10 jet 색 = 뷰어 jetColor (같은 정수 · 11 점)', js is not None and js == [M.jet_rgb(t) for t in ts], f'{js} {why}')
    tops = [0.7, 3.2, 12.0, 52.9, 435.1, 1189.0]
    jt, why = _node('const FOCUS_MAX_TICKS = 8;\n' + _js_fn(src, '_focusTicks')
                    + f'\nconsole.log(JSON.stringify({json.dumps(tops)}.map(t => _focusTicks({{focus_top: t}}))));')
    py = [M.focus_ticks(t) for t in tops]
    same = jt is not None and all(len(a) == len(b) and all(abs(x['p'] - y['p']) < 1e-12 and x['label'] == y['label']
                                                           for x, y in zip(a, b)) for a, b in zip(jt, py))
    chk('O11 컬러바 눈금 = 뷰어 _focusTicks (1-2-5 · 위치 · 글자 · 6 천장)', same, f'{jt and jt[3]} ↔ {py[3]} {why}')


# ═════════════════════════ P — payload 실행 포착 · 자격 · CLI ═════════════════════════
FAKE_PAYLOAD = r'''
import argparse, json, sys
sys.path.insert(0, %(scripts)r)
import numpy as np
import step3_sigma as s3
import carbon_junction as cj
import test_carbon_junction as T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='mpm_payload.json')
    ap.add_argument('--rj', type=float, default=2.0e3)
    ap.add_argument('--fixture', default='F2')
    a = ap.parse_args()
    T.S3, T.CJ = s3, cj
    polys, n = (T.F2, T.F2_N) if a.fixture == 'F2' else (%(fc)r, %(fcn)r)
    P = T.rows(polys)
    sid, _ = T.bed(P, n)
    reg = T.registry(sid, P)
    with T.direct_solver():
        res = s3.solve_sigma_z(sid, T.sig_e(), T.H, z_top_um=float(n[2]) * T.H, z_bot_um=0.0, cjunc=T.plan(reg, a.rj))
    with open(a.out, 'w') as f:
        json.dump({'kind': 'mpm', 'case': 'fake', 'particles': [],
                   'mpm_metrics': {'step3': {'sigma_e_eff_S_cm': float(res['sigma_eff']), 'vox_um': T.H}}}, f)
'''


@case('P')
def t_p_payload_capture():
    if not need_m('P0 모듈 있음'):
        return
    tmp = tempfile.mkdtemp(prefix='r2cd_pay_')
    try:
        sdir = os.path.join(tmp, 'scripts')
        run = os.path.join(tmp, 'run')
        out = os.path.join(tmp, 'out')
        for d in (sdir, run, out):
            os.makedirs(d)
        with open(os.path.join(sdir, 'mpm_webapp_payload.py'), 'w', encoding='utf-8') as f:
            f.write(FAKE_PAYLOAD % {'scripts': SCRIPTS, 'fc': FC, 'fcn': FC_N})
        raw = os.path.join(out, 'raw.json')
        calls, maps = M.run_payload_capture(['--out', 'orig.json', '--rj', '2000'], run, out_json=raw,
                                            log_path=os.path.join(out, 'log.txt'), scripts_dir=sdir)
        chk('P1 in-process 실행 — 원 --out 안 만듦 · 바꾼 --out 에 씀 · 솔브 1 · 조립기 1 포착',
            not os.path.exists(os.path.join(run, 'orig.json')) and os.path.isfile(raw) and len(calls) == 1 and len(maps) == 1,
            f'{os.listdir(run)} {len(calls)} {len(maps)}')
        cap = M.pick_electronic(calls, maps)
        rd = quiet(M.read_electronic, cap)
        chk('P2 포착 → 읽기 검사 통과', all(v.get('ok') for v in rd['checks'].values()))
        arm = os.path.join(out, 'arm.json')
        sig = json.load(open(raw))['mpm_metrics']['step3']['sigma_e_eff_S_cm']
        json.dump({'mpm_metrics': {'step3': {'sigma_e_eff_S_cm': sig}}}, open(arm, 'w'))
        q = M.qualify(cap, arm)
        chk('P3 자격 시험 — 원 런 팔 σ_e 와 비트 같음 → 통과', bool(q.get('ok')), f'{q}')
        json.dump({'mpm_metrics': {'step3': {'sigma_e_eff_S_cm': float(np.nextafter(sig, 1.0))}}}, open(arm, 'w'))
        ok, e = refused(lambda: M.qualify(cap, arm), 'QUALIFY_MISMATCH')
        chk('P4 자격 시험 — 한 ulp 다름 → 거부 (그림 없음)', ok, f'{e!r}')
        #  CLI — capture (A = F2 · B = FC) → figure
        env = dict(os.environ)
        arm_a = os.path.join(out, 'armA.json')
        json.dump({'mpm_metrics': {'step3': {'sigma_e_eff_S_cm': sig}}}, open(arm_a, 'w'))
        tool = os.path.join(SCRIPTS, 'rint2_current_density_figure.py')
        ca = subprocess.run([sys.executable, tool, 'capture', '--bed', 'SBE', '--channel', 'electronic', '--run-dir', run,
                             '--out-dir', out, '--payload-scripts-dir', sdir, '--expect-arm-json', arm_a, '--',
                             '--rj', '2000'], capture_output=True, text=True, timeout=600, env=env)
        cb = subprocess.run([sys.executable, tool, 'capture', '--bed', 'DBE', '--channel', 'electronic', '--run-dir', run,
                             '--out-dir', out, '--payload-scripts-dir', sdir, '--no-qualify', '--',
                             '--rj', '2000', '--fixture', 'FC'], capture_output=True, text=True, timeout=600, env=env)
        cf = subprocess.run([sys.executable, tool, 'figure', '--a', os.path.join(out, 'SBE_electronic'),
                             '--b', os.path.join(out, 'DBE_electronic'), '--out', os.path.join(out, 'fig_je')],
                            capture_output=True, text=True, timeout=600, env=env)
        made = [os.path.join(out, x) for x in ('SBE_electronic_payload.json', 'SBE_electronic_cellJ.npz', 'SBE_electronic_read.json',
                                               'fig_je.png', 'fig_je.svg')]
        chk('P5 CLI capture (자격 통과) · capture (--no-qualify 표지) · figure = rc 0 · 산출물 있음',
            ca.returncode == 0 and cb.returncode == 0 and cf.returncode == 0 and all(os.path.isfile(x) for x in made),
            f'{ca.returncode} {cb.returncode} {cf.returncode} {ca.stderr[-300:]} {cb.stderr[-300:]} {cf.stderr[-300:]}')
        rdj = json.load(open(os.path.join(out, 'DBE_electronic_read.json'), encoding='utf-8'))
        chk('P6 --no-qualify 런 = 기록에 자격 미시험 표지 (그림 = 개발 자료)', (rdj.get('qualification') or {}).get('status') == 'not_run',
            f"{rdj.get('qualification')}")
        cx = subprocess.run([sys.executable, tool, 'capture', '--bed', 'X', '--channel', 'electronic', '--run-dir', run,
                             '--out-dir', out, '--payload-scripts-dir', sdir, '--expect-arm-json', arm, '--', '--rj', '2000'],
                            capture_output=True, text=True, timeout=600, env=env)
        chk('P7 CLI 자격 실패 → rc ≠ 0 · 산출물 없음', cx.returncode != 0
            and not os.path.exists(os.path.join(out, 'X_electronic_payload.json')), f'{cx.returncode}')
        #  인자가 준 경로에 파일을 쓰는 payload 선택 (봉인 팔 폴더를 덮을 수 있다) · 조립만 = 거부 (payload 를 돌리기 전)
        bad = []
        for extra in (['--save-step4-grid', os.path.join(run, 'g.npz')], ['--step3-rasterize-only', os.path.join(run, 'r.json')],
                      ['--step3-cjunc-graph-only']):
            ok, e = refused(lambda: M.run_payload_capture(['--rj', '2000'] + extra, run, out_json=raw, scripts_dir=sdir),
                            'PAYLOAD_ARGV')
            if not ok:
                bad.append((extra[0], repr(e)))
        chk('P8 payload 인자 거부 — --save-step4-grid · --step3-rasterize-only (인자 경로에 씀) · --step3-cjunc-graph-only (조립만)',
            not bad and not os.path.exists(os.path.join(run, 'g.npz')), f'{bad}')
        #  출처 블록 (1저자 11-30 밤 — 12-05 뒤 부록 팔도 같은 코드): 침대 이름 · 킷 경로 · env 덮어쓰기 · payload 인자를 **그대로** 적는다
        #  (SBE · DBE 이름을 박지 않는다 · env 는 킷 러너가 payload 인자로 바꾸는 값 — 기록만 · 같은 칸 확인 = 자격 시험)
        kit2 = os.path.join(tmp, 'kits', 'kit_arm2_new')
        os.makedirs(kit2)
        e1 = subprocess.run([sys.executable, tool, 'capture', '--bed', 'arm1', '--channel', 'electronic', '--run-dir', run,
                             '--out-dir', out, '--payload-scripts-dir', sdir, '--no-qualify', '--kit', run,
                             '--env', 'SIGMA_SDCP_OVERRIDE=0', '--', '--rj', '2000'], capture_output=True, text=True, timeout=600, env=env)
        e2 = subprocess.run([sys.executable, tool, 'capture', '--bed', 'arm2', '--channel', 'electronic', '--run-dir', run,
                             '--out-dir', out, '--payload-scripts-dir', sdir, '--no-qualify', '--kit', kit2,
                             '--env', 'KITS=kit_arm2_new', '--env', 'CJUNC_SV_CF=', '--', '--rj', '2000', '--fixture', 'FC'],
                            capture_output=True, text=True, timeout=600, env=env)
        e3 = subprocess.run([sys.executable, tool, 'figure', '--a', os.path.join(out, 'arm1_electronic'),
                             '--b', os.path.join(out, 'arm2_electronic'), '--out', os.path.join(out, 'fig_arm')],
                            capture_output=True, text=True, timeout=600, env=env)

        def _prov(bed):
            try:
                pj = json.load(open(os.path.join(out, f'{bed}_electronic_payload.json'), encoding='utf-8'))
                rj_ = json.load(open(os.path.join(out, f'{bed}_electronic_read.json'), encoding='utf-8'))
                return [pj['rint2_current_density']['electronic'].get('provenance'), rj_.get('provenance'),
                        pj['mpm_metrics']['step3']['field_scale_e'].get('provenance'),
                        M.load_bundle(os.path.join(out, f'{bed}_electronic')).get('provenance')]
            except Exception as ex:                                  # noqa: BLE001
                return [repr(ex)]
        w1 = {'bed': 'arm1', 'channel': 'electronic', 'kit': run, 'kit_abs': os.path.abspath(run),
              'env_overrides': {'SIGMA_SDCP_OVERRIDE': '0'}, 'payload_argv': ['--rj', '2000'], 'run_dir': os.path.abspath(run)}
        w2 = {'bed': 'arm2', 'channel': 'electronic', 'kit': kit2, 'kit_abs': os.path.abspath(kit2),
              'env_overrides': {'KITS': 'kit_arm2_new', 'CJUNC_SV_CF': ''}, 'payload_argv': ['--rj', '2000', '--fixture', 'FC']}
        p1, p2 = _prov('arm1'), _prov('arm2')
        has = (lambda ps, w: len(ps) == 4 and all(isinstance(p, dict) and all(p.get(k) == v for k, v in w.items()) for p in ps))
        cap2 = os.path.join(out, 'fig_arm_caption.txt')
        ctxt = open(cap2, encoding='utf-8').read() if os.path.isfile(cap2) else ''
        svg2 = os.path.join(out, 'fig_arm.svg')
        stxt = open(svg2, encoding='utf-8').read() if os.path.isfile(svg2) else ''
        chk('P9 출처 블록 — 침대 이름 · 킷 경로 (준 그대로 + 절대) · env 덮어쓰기 · payload 인자 = payload 기록 · read · field_scale · '
            '단면 묶음 넷 다 · 그림 캡션에 킷 · env 그대로 · 캡션 · SVG 에 SBE · DBE 글자 없음 (침대 이름 = 인자)',
            e1.returncode == 0 and e2.returncode == 0 and e3.returncode == 0 and has(p1, w1) and has(p2, w2)
            and 'arm1' in ctxt and 'arm2' in ctxt and 'SIGMA_SDCP_OVERRIDE=0' in ctxt and 'KITS=kit_arm2_new' in ctxt
            and kit2 in ctxt and 'SBE' not in ctxt and 'DBE' not in ctxt and 'arm1' in stxt and 'SBE' not in stxt and 'DBE' not in stxt,
            f'{e1.returncode} {e2.returncode} {e3.returncode} {e1.stderr[-200:]} {p1} {p2}')
        bad2 = []
        for extra in (['--env', 'NOEQ'], ['--env', '1BAD=2'], ['--env', 'A=1', '--env', 'A=2'],
                      ['--kit', os.path.join(tmp, 'no_such_kit')]):
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    rc = quiet(M.main, ['capture', '--bed', 'bad', '--channel', 'electronic', '--run-dir', run, '--out-dir', out,
                                        '--payload-scripts-dir', sdir, '--no-qualify'] + extra + ['--', '--rj', '2000'])
            except SystemExit as ex:
                rc = ex.code
            if rc != 3 or any(os.path.exists(os.path.join(out, f'bad_electronic{x}')) for x in ('_payload.json', '_payload_raw.json')):
                bad2.append((extra, rc))
        chk('P10 출처 거부 — env 꼴 (= 없음 · 이름 규칙 밖) · 같은 키 두 번 · 없는 킷 = rc 3 (FigureRefused) · payload 안 돌림 (raw 없음)',
            not bad2, f'{bad2}')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    print(f'rint2_current_density_figure 시험 — 모듈 {"있음" if M is not None else "없음 (" + str(M_ERR) + ")"}')
    for tag, fn in CASES:
        print(f'── {tag} ──')
        try:
            fn()
        except Exception as e:                                       # noqa: BLE001 — 묶음 안 예외 = 그 묶음 실패
            import traceback
            traceback.print_exc()
            chk(f'{tag} 묶음 예외 없음', False, f'{type(e).__name__}: {e}')
    print(f'\n{_ok} PASS · {len(_fail)} FAIL' + (f' — {", ".join(_fail)}' if _fail else ''))
    return 1 if _fail else 0


if __name__ == '__main__':
    sys.exit(main())
