#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rint ② SBE · DBE 전류밀도 그림 (j_e · j_ion) — 원장 읽기 · 그림 · 웹앱 payload (2026-11-30 · 결과 0 건 · 실행 = 12-05 주 판정 뒤 · 1저자 GO).

정본 설계 = docs/reviews/rint2_current_density_figure_design_20261129.md 개정 1 (§2 설계 · §3 시험 먼저 · §4 그림 규약 = 결과 전 고정) ·
수정 계획 docs/reviews/rint2_pv3_fix_plan_20261130.md §7 (1저자 11-30 Q1 권고대로 · Q2 = 예전 원고 S14 · S15 컬러바 규약) ·
agy 재확인 RINT2-PV3R-1130 (GO · PV3R-P2-01 포착 4중 가드 · PV3R-P2-02 면 아닌 접합 몫 = 부호 합 · 절대 합 둘 다).
시험 = scripts/test_rint2_current_density_figure.py (먼저 · 합성 격자만).

봉인 파일 무변경 (새 파일만) — 생산 경로를 그대로 돌리고 해를 **붙잡기만** 한다:
  · 전자 (탄소 접합) = 생산 payload 와 같은 `return_field=False` 풀이 (접합 풀이는 return_field=True 를 CG 전에 거부 ·
    `carbon_junction.cjunc_require_quantitative`) 의 `out['_cjunc']` (풀이한 간선 원장 sys · φ_dof) + 이 모듈이
    `carbon_junction.CjuncAssembler.build` 를 감싸 그 호출 동안만 `sys.setprofile` 을 켜고 `_assemble` **정상 반환**의 지역 변수
    (rep · kept · new · Ab2 · At2 · U · V) 를 복사 → 원 dof → 셀 (lin) · 섬유 (fid) 대응 (설계 §2-1 (ㄱ)).  붙잡은 값으로 sys 의
    Ab · At · n · u · v 를 다시 만들어 **비트 같음**을 확인하고, 다르거나 0 회 · 2 회 이상 붙잡히면 거부.
    포착 4중 가드 (PV3R-P2-01): ① 코드 객체 = `CjuncAssembler._assemble` ② self = 그 build 의 조립기 ③ counterfactual 아님
    (반사실 조립이 같은 함수를 또 부른다) ④ 정상 반환 (2-튜플 · 사유 없음 — CPython 은 예외 언와인드에도 'return' · arg None 을 낸다 ·
    조기 사유 반환에는 new 가 아직 없다 → 지역 변수는 .get 으로만) · try/finally 로 앞 프로파일러 복원.
  · 이온 (face_alpha · 접합 없음) = `return_field=True` 풀이의 φ · cond + face_alpha 간선 원장 (`_face_alpha` · α · g).

읽기 (설계 §2-2):
  · 간선 전류 I_e = G_e (φ_u − φ_v) — 전자 = sys 전부 (풀이한 행렬과 같은 간선) · 이온 = 조화평균 면 + face_alpha 원장 g 로 덮어쓰기
    (α = 0 면 = 0 · `step3_sigma._iface_override_g` 꼴 — face_alpha 없는 해는 옛 `_voxel_jmag` 와 셀 |J| 비트 같음).
  · 셀 |J| = 면마다 그 면을 건너는 간선 전류를 부호째 더함 (교차 셀 = dof 여럿 · 면-인접 접합 간선 포함) → 옛 규약 꼴 (축마다 두 면
    |전류| 반씩 → √ΣJ²).  **셀 |J| 는 복셀 면 및 면-인접 접합만 포함** — 면 아닌 접합 간선 (edge · corner · apart) 은 셀 그림 밖이고
    단면마다 몫으로만 보고 (부호 합 ÷ I_bot · 절대 합 ÷ I_bot — 위 · 아래 반대 방향이 상쇄되면 부호 합이 0 근처로 숨는다 · PV3R-P2-02).
  · R_j = 0 축약 (rep 이 자기 아닌 dof) 이 하나라도 있으면 읽기 거부.

검사 (설계 §2-3 · 하나라도 실패면 그림 없음 · 모아서 한 번에 거부 — 실패 검사 이름을 낸다):
  map    대응 — 판 결합 dof 의 셀 = 해의 판 간선 원장 셀 · 접합 아닌 간선 끝 셀 sid = 원장 IA · IB · 접합 끝 = VGCF · 접합 아닌 간선 = 면 관계
  check1 마디 — 다시 만든 L · b 의 잔차 ‖Lφ − b‖/‖b‖ = 해의 resid (비트) · 마디마다 발산 − (판 입 − 판 출) + r = 0 (반올림 한계 안)
  check2 단면 (일반화 키르히호프) — 모든 k + ½ 에서 I_plane + Σ_{아래 판, k_e > k} I_bot,e + Σ_{위 판, k_e ≤ k} I_top,e = I_bot − Σ_{z_i ≤ k} r_i
         (반공간 잔차 회계 — 문턱을 짐작하지 않는다 · 남는 차 = 부동소수 합의 반올림 몫 ≤ 4 γ_N M_k · γ_N = N u/(1 − N u) ·
         M_k = 그 식에 든 항 절대값 합 + 반공간 마디의 |b| + |L||φ| — 내 유도 · 시험 G)
  check3 판 전류 — I_bot (= Σ g_b (1 − φ)) = 해의 기록 (전자 `cjunc.I_bot_code` · 증서 `conv_cert.I_bot`) 비트 · σ_eff 재계산 = 해 비트
  check4 소산 — P = Σ G Δφ² + 판 몫 = 전자 기록 `P_total_code` (비트) · 에너지 항등식 P − I_bot = −φ·r (반올림 한계 안)
  check5 지문 (E5) — 포착 때 지문 (sys · φ · 대응 · 판 · sid · σ · vox · 판 평면) = 읽을 때 · 읽기에 넘긴 sid = 원장 fp_sid ·
         σ 표 = 증서 fp_sig (있으면) · 이온 = `ptfe_face_alpha.edges_ctx_from` (sid · σ · φ · 간선 지문)

그림 규약 (설계 §4 · 결과 전 고정 · 1저자 11-30 = 예전 원고 S14 · S15 컬러바 규약에만 맞춤):
  · 값 = ΔV = 1 V 선형 풀이의 셀 |J| 그대로 (A cm⁻² @ ΔV = 1 V · 침대마다 나누지 않는다).
  · 공동 천장 = 두 패널 (SBE · DBE) p99.8 중 큰 쪽 · 모집단 = 그 채널 선택 상 ∩ 판에 닿는 도체 셀 **3 차원 전수** (점군 · 단면 아님 ·
    `SELF-45`) · 선택 상 = 전자 (1, 2, 3, 4, 5, 7, 8) · 이온 (5, 6, 8) (`scripts/mpm_webapp_payload.py` L2598 · L3058) · '판에 닿는 도체 셀' =
    이온 = 풀이의 cond · 전자 = 남은 dof (kept) 를 하나라도 가진 셀.
  · 선형 눈금 · 색 = jet(t^1.6) · t = |J| / 천장 (0–1 에서 자름 · jet = 뷰어 `jetColor` 와 같은 정수) · 표지 = 천장 침대의 J_app 배수
    (×focus_top · 1-2-5 사다리 = 뷰어 `_focusTicks`) + 절대값 부제.
  · 단면 = z = 두께 (판 평면 z_bot → z_top) 의 1/4 · 1/2 · 3/4 xy + y = 상자 가운데 (⌊ny/2⌋ 열) xz — 위치는 결과 전 고정.
  · 문장 한정: 판 사이에 전위차를 건 수송 시험 조건 (반응 없음) 의 모형 전류 분포 — 충방전 전류 · 반응 분포가 아니다.

출력: (1) 웹앱 payload JSON (`electronic_field` / `ionic_field` [x, y, z, v] · v = |J| / 장 전수 p99.8 · `mpm_metrics.step3.field_scale_e` ·
`field_scale_ion` = payload 와 같은 키 (percentile_basis 'full_field') + 새 출처 키 — /mpm-lab 올리기 · ⚖ 비교가 app.py 수정 없이 읽는다)
(2) 그림 PNG · SVG + 컬러바 PNG · SVG + 캡션 · CSV.

  python3 scripts/rint2_current_density_figure.py capture --bed SBE --channel electronic --run-dir RUN --out-dir OUT \\
      --expect-arm-json ARM0.json -- <봉인 R 단위 arm 0 의 payload 인자 그대로>
  python3 scripts/rint2_current_density_figure.py figure --a OUT/SBE_electronic --b OUT/DBE_electronic --out OUT/fig_je_P0

⚠ [미확인 — 실침대 실행 전] 실침대 (dof 4e7 급) 메모리 · 시간 · 래퍼 프로파일 훅 부담은 재지 않았다 (합성 격자만).
"""
import argparse
import contextlib
import copy
import csv
import hashlib
import importlib.util
import inspect
import json
import math
import os
import re
import sys
import uuid
from decimal import ROUND_HALF_UP, Decimal

import numpy as np
from scipy import sparse

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import step3_sigma as s3                  # noqa: E402  (생산 솔버 · _voxel_jmag · _iface_override_g · sigma_field · _grid_fp)
import carbon_junction as cj              # noqa: E402  (CjuncAssembler · _CAT)
import ptfe_face_alpha as pfa             # noqa: E402  (edges_ctx_from)

FIGURE_VERSION = 'rint2-current-density-figure-v1'
FIELD_SOURCE_E = 'rint2-ledger-cell-J-v1'            # 전자 = 접합 원장 sys + 래퍼 대응 (dof → 셀)
FIELD_SOURCE_ION = 'rint2-face-alpha-cell-J-v1'      # 이온 = 조화평균 면 + face_alpha 원장 g
CELL_J_SCOPE = ('셀 |J| 는 복셀 면 및 면-인접 접합만 포함 (면 아닌 접합 간선 = 셀 그림 밖 · 단면마다 부호 합 · 절대 합 몫으로만 · '
                '판 결합 면 제외 = 옛 규약)')
CELL_J_SCOPE_EN = ('cell |J| includes voxel faces and face-adjacent junction edges only (non-face junction edges are outside the cell '
                   'map and are reported per plane as signed and absolute shares of I_bot; plate couplings excluded as before)')
MODEL_QUALIFIER = ('판 사이에 전위차를 건 수송 시험 조건 (반응 없음) 의 모형 전류 분포 — 충방전 전류 · 반응 분포가 아니다 · '
                   '이온 = CONTACT_FREE 상한 · 전자 = 접합 R_j,0 보정 하나 · 침대마다 한 실현 · 뭉침 · 감쌈 없음')
SEL_SIDS_E = (1, 2, 3, 4, 5, 7, 8)
SEL_SIDS_ION = (5, 6, 8)
SECTION_Z_FRACS = (0.25, 0.5, 0.75)
GAMMA = 1.6
PCT = 99.8
FIELD_MAX_POINTS = 90000
HOT_BUDGET_FRAC = 0.35
REL_NAMES = ('same_cell', 'face', 'edge', 'corner', 'apart')
_CAPTURE_KEYS = ('rep', 'kept', 'new', 'Ab2', 'At2', 'U', 'V')
_U = 2.0 ** -53
_SID_NAME = {0: 'void', 1: 'AM_S', 2: 'AM_P', 3: 'VGCF', 4: 'SuperP', 5: 'SDCP', 6: 'SE', 7: 'PTFE', 8: 'SWCNT', 9: 'SE_blk'}
_CAT = dict(cj._CAT)
_CAT_NAME = {v: k for k, v in _CAT.items()}
_QVOL_mAh_cm3 = 96485.0 * 63104.0 * abs(0.853974674630047 - 0.2638452245913298) / 3600.0 / 1000.0   # payload L2694 같은 식


class FigureRefused(Exception):
    """그림을 만들지 않는다 (fail-closed) — code = 사유 · failed = 실패 검사 이름 목록 (검사 거부일 때)."""

    def __init__(self, code, msg, failed=None):
        super().__init__(f'{code}: {msg}')
        self.code = code
        self.failed = list(failed or [])


def _gamma(n):
    """재귀 합 반올림 한계 γ_n = n u / (1 − n u) (Higham) — n u ≥ 1 이면 inf."""
    x = float(n) * _U
    return x / (1.0 - x) if x < 1.0 else math.inf


def _same(a, b):
    a = np.asarray(a)
    b = np.asarray(b)
    return a.dtype == b.dtype and a.shape == b.shape and bool(np.array_equal(a, b))


def _h(*parts):
    """내용 지문 (sha256) — 배열 = dtype · 모양 · C 순서 바이트 · 그 밖 = repr."""
    h = hashlib.sha256()
    for p in parts:
        if isinstance(p, np.ndarray):
            a = np.ascontiguousarray(p)
            h.update(f'nd|{a.dtype.str}|{a.shape}|'.encode())
            h.update(a.tobytes())
        elif isinstance(p, (list, tuple)):
            h.update(f'seq{len(p)}|'.encode())
            for q in p:
                h.update(_h(q).encode())
        else:
            h.update(f'py|{type(p).__name__}|{p!r}|'.encode())
    return h.hexdigest()


# ═════════════════════════ 포착 (설계 §2-1 (ㄱ) · PV3R-P2-01) ═════════════════════════
def is_main_assemble_return(frame, event, arg, asm):
    """PV3R-P2-01 4중 가드 — 이 build 의 **주 계** `_assemble` **정상 반환**일 때만 참."""
    if event != 'return':
        return False
    if frame.f_code is not cj.CjuncAssembler._assemble.__code__:                         # ①
        return False
    loc = frame.f_locals
    if loc.get('self') is not asm:                                                       # ②
        return False
    if loc.get('counterfactual', False):                                                 # ③
        return False
    return (isinstance(arg, tuple) and len(arg) == 2 and isinstance(arg[0], dict)       # ④
            and 'reason' not in arg[0])


@contextlib.contextmanager
def capture_assembler_maps(build_hook=None):
    """`CjuncAssembler.build` 를 감싼다 (봉인 파일 무변경 · 원래 build 를 부르는 동안만 `sys.setprofile`) → 기록 목록.

    기록 = {'asm': 조립기 · 'hits': [붙잡은 지역 변수 dict] · 'n_assemble_returns': 그 창의 `_assemble` 반환 사건 수 (가드 전) ·
    'reason': build 가 돌려준 사유 · 'error': 예외}.  build_hook (시험용) = 원래 build 대신 부를 함수 (self, *a, **k)."""
    cls = cj.CjuncAssembler
    orig = cls.build

    def build(self, *a, **k):
        rec = {'asm': self, 'hits': [], 'n_assemble_returns': 0, 'reason': None, 'error': None}
        code = cls._assemble.__code__

        def prof(frame, event, arg):
            if event == 'return' and frame.f_code is code:
                rec['n_assemble_returns'] += 1
                if is_main_assemble_return(frame, event, arg, self):     # 모듈 전역을 부를 때마다 찾는다 (변이 시험이 바꿔 끼운다)
                    loc = frame.f_locals
                    rec['hits'].append({key: loc.get(key) for key in _CAPTURE_KEYS})
        prev = sys.getprofile()
        sys.setprofile(prof)
        try:
            out = (build_hook or orig)(self, *a, **k)
        except BaseException as e:
            rec['error'] = f'{type(e).__name__}: {e}'
            records.append(rec)
            raise
        finally:
            sys.setprofile(prev)
        rec['reason'] = out.get('reason') if isinstance(out, dict) else None
        records.append(rec)
        return out
    records = []
    cls.build = build
    try:
        yield records
    finally:
        cls.build = orig


_SOLVE_SIG = inspect.signature(s3.solve_sigma_z)


@contextlib.contextmanager
def capture_solves(build_hook=None):
    """`step3_sigma.solve_sigma_z` (모듈 속성 · 생산 payload 가 부르는 그 함수) 를 감싸 호출마다 (인자 · 해) 를 모으고 조립기 대응을 붙잡는다
    → (calls, maps).  calls = [{'kw': 묶인 인자 전부 (sid · sigma_of_sid · vox · z_top_um …) · 'res': 해}]."""
    orig = s3.solve_sigma_z
    calls = []

    def solve(*a, **k):
        res = orig(*a, **k)
        b = _SOLVE_SIG.bind(*a, **k)
        b.apply_defaults()
        calls.append({'kw': dict(b.arguments), 'res': res})
        return res
    s3.solve_sigma_z = solve
    try:
        with capture_assembler_maps(build_hook) as maps:
            yield calls, maps
    finally:
        s3.solve_sigma_z = orig


def assembler_dof_map(rec):
    """붙잡은 `_assemble` 지역 변수 → 푼 dof 마다 셀 (선형 번호) · 섬유 (fid · VGCF 아니면 −1) 대응.  sys 를 다시 만들어 비트 대조 ·
    R_j = 0 축약 = 거부 (설계 §2-2)."""
    if rec.get('error'):
        raise FigureRefused('MAP_BUILD_ERROR', f"build 가 예외로 끝났다 — {rec['error']}")
    hits = rec.get('hits') or []
    if len(hits) != 1:
        raise FigureRefused('MAP_CAPTURE_COUNT', f'_assemble 정상 반환 포착 {len(hits)} 회 (1 회여야 · 반환 사건 '
                                                 f"{rec.get('n_assemble_returns')} · build 사유 {rec.get('reason')!r})")
    h = hits[0]
    miss = [k for k in _CAPTURE_KEYS if h.get(k) is None]
    if miss:
        raise FigureRefused('MAP_LOCALS_MISSING', f'붙잡은 지역 변수 없음 {miss}')
    asm = rec['asm']
    sys_ = getattr(asm, 'sys', None)
    if not isinstance(sys_, dict):
        raise FigureRefused('MAP_NO_SYS', '조립기에 풀이한 계 (sys) 가 없다')
    rep = np.asarray(h['rep'])
    kept = np.asarray(h['kept'])
    new = np.asarray(h['new'])
    Ab2, At2, U, V = (np.asarray(h[k]) for k in ('Ab2', 'At2', 'U', 'V'))
    n_total, n_cells = int(asm.n_total), int(asm.n_cells)
    if kept.dtype != bool or not (len(rep) == len(kept) == len(new) == n_total):
        raise FigureRefused('MAP_SHAPE', f'rep · kept · new 길이 {len(rep)} · {len(kept)} · {len(new)} ≠ 조립기 dof {n_total}')
    n_kept = int(kept.sum())
    try:
        bk, tk = kept[Ab2], kept[At2]
        ok = (int(sys_['n']) == n_kept and _same(new[Ab2[bk]], sys_['Ab']) and _same(new[At2[tk]], sys_['At'])
              and _same(new[U], sys_['u']) and _same(new[V], sys_['v']))
    except (IndexError, ValueError, TypeError) as e:
        raise FigureRefused('MAP_REBUILD_MISMATCH', f'붙잡은 값으로 sys 를 못 만든다 ({type(e).__name__}: {e})')
    if not ok:
        raise FigureRefused('MAP_REBUILD_MISMATCH', '붙잡은 rep · kept · new 로 다시 만든 Ab · At · n · u · v ≠ 풀이한 sys (비트)')
    n_con = int(np.sum(rep != np.arange(n_total)))
    if n_con:
        raise FigureRefused('MAP_CONTRACTED', f'R_j = 0 축약 dof {n_con} — 주 그림 = 보정 R_j,0 > 0 (축약 셀 대응을 만들지 않는다)')
    kidx = np.flatnonzero(kept)
    if not np.array_equal(new[kidx], np.arange(n_kept)):
        raise FigureRefused('MAP_NUMBERING', '남은 dof 의 새 번호가 원 dof 순서가 아니다')
    cells_lin = np.asarray(asm.cells_lin, np.int64)
    if len(cells_lin) != n_cells:
        raise FigureRefused('MAP_SHAPE', f'cells_lin {len(cells_lin)} ≠ n_cells {n_cells}')
    cell = np.full(n_total, -1, np.int64)
    cell[:n_cells] = cells_lin
    pos = asm.reg['positions']
    pd = np.asarray(asm.pos_dof, np.int64)
    plin = np.asarray(pos['lin'], np.int64)
    pfid = np.asarray(pos['fid'], np.int64)
    live = pd >= 0
    mc = live & (pd < n_cells)
    if mc.any() and (plin[mc] != cells_lin[pd[mc]]).any():
        raise FigureRefused('MAP_POSITION_CELL', '셀 dof 를 가리키는 위치의 셀 ≠ 그 dof 의 셀')
    me = live & (pd >= n_cells)
    if me.any():
        cell[pd[me]] = plin[me]
        if (cell[pd[me]] != plin[me]).any():
            raise FigureRefused('MAP_POSITION_CONFLICT', '같은 추가 dof 에 다른 셀의 위치')
    if (cell[n_cells:] < 0).any():
        raise FigureRefused('MAP_EXTRA_UNMAPPED', '셀을 모르는 추가 dof')
    fid = np.full(n_total, -1, np.int64)
    if live.any():
        fid[pd[live]] = pfid[live]
        if (fid[pd[live]] != pfid[live]).any():
            raise FigureRefused('MAP_FIBRE_CONFLICT', '같은 dof 에 다른 섬유의 위치')
    return {'dof_cell': cell[kidx], 'dof_fid': fid[kidx], 'n_total': n_total, 'n_cells': n_cells,
            'n_extra': n_total - n_cells, 'n_kept': n_kept, 'n_floating': n_total - n_kept}


def _cap_base(kw, res, channel):
    for k in ('sid', 'sigma_of_sid', 'vox'):
        if kw.get(k) is None:
            raise FigureRefused('CAPTURE_ARGS', f'풀이 인자 {k} 없음')
    return {'channel': channel, 'res': res, 'sid': np.asarray(kw['sid']), 'sigma_of_sid': kw['sigma_of_sid'], 'vox': float(kw['vox']),
            'z_top_um': (None if kw.get('z_top_um') is None else float(kw['z_top_um'])),
            'z_bot_um': (None if kw.get('z_bot_um') is None else float(kw['z_bot_um'])),
            'area_um2': (None if not kw.get('area_um2') else float(kw['area_um2'])), 'figure_version': FIGURE_VERSION}


def capture_fp(cap):
    """포착 지문 (check5) — 읽기 입력 전부 (sys · φ · 대응 · 판 간선 셀 · sid · σ · vox · 판 평면)."""
    res = cap['res']
    pe = res.get('plate_edges') or {}
    plates = []
    for side in ('bot', 'top'):
        e = pe.get(side)
        if e is not None:
            plates += [np.asarray(x) for x in e[0]] + [np.asarray(e[1])]
    head = (cap['channel'], cap['vox'], cap['z_top_um'], cap['z_bot_um'], cap['area_um2'], s3._grid_fp(np.asarray(cap['sid'])),
            s3._grid_fp(np.asarray(cap['sigma_of_sid'], np.float64)))
    if cap['channel'] == 'electronic':
        cjx = res['_cjunc']
        S = cjx['sys']
        arrs = [np.asarray(S[k]) for k in ('u', 'v', 'G', 'CAT', 'IA', 'IB', 'Ab', 'gb', 'At', 'gt')] + [int(S['n'])]
        dm = cap['dmap']
        return _h(*head, *arrs, np.asarray(cjx['phi_dof']), np.asarray(dm['dof_cell']), np.asarray(dm['dof_fid']), *plates)
    fx = res.get('_face_alpha')
    led = []
    if isinstance(fx, dict):
        for a in fx.get('axes') or ():
            led += [np.asarray(a.get('lin')), np.asarray(a.get('alpha')), np.asarray(a.get('g'))]
    return _h(*head, np.asarray(res['phi']), np.asarray(res['cond']), *led, *plates)


def electronic_capture(kw, res, dmap):
    if not isinstance(res, dict) or not isinstance(res.get('_cjunc'), dict):
        raise FigureRefused('NOT_CJUNC', '접합 원장 (_cjunc) 이 없는 해')
    cap = _cap_base(kw, res, 'electronic')
    cap['dmap'] = dmap
    cap['fp'] = capture_fp(cap)
    return cap


def ionic_capture(kw, res):
    if not isinstance(res, dict) or 'phi' not in res or 'cond' not in res:
        raise FigureRefused('ION_NO_FIELD', '이온 해에 φ · cond 가 없다 (return_field=True 풀이여야)')
    cap = _cap_base(kw, res, 'ionic')
    cap['fp'] = capture_fp(cap)
    return cap


def pick_electronic(calls, maps):
    """주 전자 접합 풀이 하나 (cjunc · 조립만 아님 · 집전체 마스크 없음 · 접합 원장 있음) + 그 조립기 대응 → 포착."""
    cand = [c for c in calls if c['kw'].get('cjunc') is not None and not c['kw'].get('cjunc_graph_only')
            and c['kw'].get('bot_allowed') is None and isinstance(c['res'], dict) and isinstance(c['res'].get('_cjunc'), dict)]
    if len(cand) != 1:
        raise FigureRefused('PICK_ELECTRONIC', f'주 전자 접합 풀이 {len(cand)} 개 (1 개여야 · 조기 반환 해 = 접합 원장 없음)')
    c = cand[0]
    sys_ = c['res']['_cjunc']['sys']
    recs = [r for r in maps if getattr(r.get('asm'), 'sys', None) is sys_]
    if len(recs) != 1:
        raise FigureRefused('PICK_MAP', f'그 풀이의 조립기 기록 {len(recs)} 개 (1 개여야)')
    return electronic_capture(c['kw'], c['res'], assembler_dof_map(recs[0]))


def pick_ionic(calls):
    """이온 face_alpha 풀이 하나 (return_field=True · 계획 채널 ionic · 접합 없음) → 포착."""
    cand = []
    for c in calls:
        fa = c['kw'].get('face_alpha')
        if (fa is not None and isinstance(fa, dict) and fa.get('channel') == 'ionic' and c['kw'].get('return_field')
                and c['kw'].get('cjunc') is None and isinstance(c['res'], dict) and 'phi' in c['res']):
            cand.append(c)
    if len(cand) != 1:
        raise FigureRefused('PICK_IONIC', f'이온 face_alpha 풀이 {len(cand)} 개 (1 개여야)')
    return ionic_capture(cand[0]['kw'], cand[0]['res'])


#: 그림 런에서 받지 않는 payload 인자 — 조립만 (풀이 없음) · 인자 경로에 파일을 쓰는 것 (`--out` 은 이 모듈이 바꿔 준다).
_REFUSED_PAYLOAD_FLAGS = ('--step3-cjunc-graph-only', '--save-step4-grid', '--step3-rasterize-only')


def run_payload_capture(argv, run_dir, *, out_json, log_path=None, scripts_dir=None):
    """생산 payload `main()` 을 이 프로세스에서 돌리며 풀이 · 조립기를 붙잡는다 (S0 `ca_s0_census.capture_raster_inputs` 와 같은 꼴) →
    (calls, maps).  `--out` 은 out_json (절대 경로) 로 바꾼다 (봉인 팔 파일을 덮지 않는다 · 없으면 붙인다)."""
    argv = [str(x) for x in argv]
    out_json = os.path.abspath(out_json)
    bad = sorted({f for f in _REFUSED_PAYLOAD_FLAGS for x in argv if x == f or x.startswith(f + '=')})
    if bad:
        raise FigureRefused('PAYLOAD_ARGV', f'{bad} — 조립만 (그림 런 아님) · 인자가 준 경로에 파일을 쓰는 선택 (봉인 팔 폴더를 덮을 수 있다) '
                                            '은 그림 런에서 받지 않는다')
    new_argv, i, seen = [], 0, False
    while i < len(argv):
        a = argv[i]
        if a == '--out':
            if i + 1 >= len(argv):
                raise FigureRefused('PAYLOAD_ARGV', '--out 뒤 값 없음')
            new_argv += ['--out', out_json]
            i += 2
            seen = True
            continue
        if a.startswith('--out='):
            new_argv.append('--out=' + out_json)
            seen = True
        else:
            new_argv.append(a)
        i += 1
    if not seen:
        new_argv += ['--out', out_json]
    sd = scripts_dir or SCRIPTS
    spec = importlib.util.spec_from_file_location(f'_r2cd_payload_{uuid.uuid4().hex}', os.path.join(sd, 'mpm_webapp_payload.py'))
    pay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(pay)
    old_argv, old_cwd = sys.argv, os.getcwd()
    logf = open(log_path, 'w', encoding='utf-8') if log_path else None
    try:
        with capture_solves() as (calls, maps):
            os.chdir(run_dir)
            sys.argv = ['mpm_webapp_payload.py'] + new_argv
            cm_o = contextlib.redirect_stdout(logf) if logf else contextlib.nullcontext()
            cm_e = contextlib.redirect_stderr(logf) if logf else contextlib.nullcontext()
            with cm_o, cm_e:
                try:
                    pay.main()
                except SystemExit as e:
                    if e.code not in (0, None):
                        raise FigureRefused('PAYLOAD_EXIT', f'payload 가 SystemExit {e.code!r} 로 끝났다 — 로그 {log_path}')
    finally:
        sys.argv = old_argv
        os.chdir(old_cwd)
        if logf:
            logf.close()
    return calls, maps


def qualify(cap, arm_json_path):
    """자격 시험 (설계 §2-1) — 붙잡은 σ = 같은 칸 원 런 팔 JSON 의 σ (비트).  다르면 그림을 만들지 않는다."""
    key = 'sigma_e_eff_S_cm' if cap['channel'] == 'electronic' else 'sigma_ion_eff_S_cm'
    with open(arm_json_path, encoding='utf-8') as f:
        arm = json.load(f)
    v = ((arm.get('mpm_metrics') or {}).get('step3') or {}).get(key)
    if v is None:
        v = (arm.get('step3') or {}).get(key)
    if not isinstance(v, (int, float)) or isinstance(v, bool):
        raise FigureRefused('QUALIFY_NO_VALUE', f'팔 JSON 에 {key} 없음 ({arm_json_path})')
    got = float(cap['res']['sigma_eff'])
    if np.float64(got).tobytes() != np.float64(float(v)).tobytes():
        raise FigureRefused('QUALIFY_MISMATCH', f'붙잡은 {key} ≠ 원 런 팔 (비트) — 같은 기계 · 같은 env · 같은 칸인지 확인 (값은 찍지 않는다)')
    return {'ok': True, 'status': 'bitwise_equal', 'key': key, 'arm_json': os.path.abspath(arm_json_path)}


# ═════════════════════════ 읽기 공용 (설계 §2-2 · §2-3) ═════════════════════════
def nonface_plane_shares(nz, z_u, z_v, I_uv, nonface, I_bot):
    """면 아닌 접합 간선이 단면 k + ½ (k = 0 … nz − 2) 을 건너는 몫 — (부호 합 ÷ I_bot, 절대 합 ÷ I_bot) · 건너는 단면마다 센다
    (PV3R-P2-02: 위 · 아래 반대 방향이 상쇄되면 부호 합이 0 근처로 숨으므로 둘 다)."""
    z_u = np.asarray(z_u, np.int64)
    z_v = np.asarray(z_v, np.int64)
    I_uv = np.asarray(I_uv, np.float64)
    m = np.asarray(nonface, bool) & (z_u != z_v)
    lo = np.minimum(z_u, z_v)[m]
    hi = np.maximum(z_u, z_v)[m]
    up = np.where(z_v[m] > z_u[m], 1.0, -1.0) * I_uv[m]
    K = max(int(nz) - 1, 0)
    sg = np.cumsum(np.bincount(lo, up, nz + 1) - np.bincount(hi, up, nz + 1))[:K]
    ab = np.cumsum(np.bincount(lo, np.abs(up), nz + 1) - np.bincount(hi, np.abs(up), nz + 1))[:K]
    d = float(I_bot) if I_bot else math.nan
    return sg / d, ab / d


def plane_balance(nz, z_u, z_v, I_uv, Ab_z, Ib_e, At_z, It_e, node_z, r, rowabs, nonface=None, n_terms=None, classes=None):
    """check2 — 단면 보존 = 일반화 키르히호프 + 반공간 잔차 회계 (설계 §2-3 검사 2 · 위 판 항 부호 +).

    모든 k + ½ (k = 0 … nz − 2): I_plane(k) + Σ_{아래 판 결합, z_e > k} I_bot,e + Σ_{위 판 결합, z_e ≤ k} I_top,e − I_bot + Σ_{z_i ≤ k} r_i = 0.
    I_plane = 건너는 **모든** 간선 (2 층 넘는 것 = 건너는 단면마다) 의 위로 가는 전류 합 · r = b − Lφ (풀이가 쓴 L · b).
    허용 = 4 γ_N M_k (M_k = 그 식 항 절대값 합 + 반공간 마디 |b| + |L||φ| · N = 항 수) — 남는 차는 반올림 몫뿐 (내 유도 · 시험 G).
    → dict (단면 배열 · ok · 면 아닌 접합 몫 · 부류 몫)."""
    nz = int(nz)
    K = max(nz - 1, 0)
    z_u = np.asarray(z_u, np.int64)
    z_v = np.asarray(z_v, np.int64)
    I_uv = np.asarray(I_uv, np.float64)
    up = np.where(z_v > z_u, 1.0, -1.0) * I_uv
    cr = z_u != z_v
    lo = np.minimum(z_u, z_v)[cr]
    hi = np.maximum(z_u, z_v)[cr]
    upc = up[cr]
    I_plane = np.cumsum(np.bincount(lo, upc, nz + 1) - np.bincount(hi, upc, nz + 1))[:K]
    M_cross = np.cumsum(np.bincount(lo, np.abs(upc), nz + 1) - np.bincount(hi, np.abs(upc), nz + 1))[:K]
    Ib_e = np.asarray(Ib_e, np.float64)
    It_e = np.asarray(It_e, np.float64)
    Bz = np.bincount(np.asarray(Ab_z, np.int64), Ib_e, nz)
    Tz = np.bincount(np.asarray(At_z, np.int64), It_e, nz)
    suf = np.cumsum(Bz[::-1])[::-1]
    bot_above = np.append(suf[1:], 0.0)[:K]
    top_below = np.cumsum(Tz)[:K]
    I_bot = float(np.sum(Ib_e))
    R = np.cumsum(np.bincount(np.asarray(node_z, np.int64), np.asarray(r, np.float64), nz))[:K]
    RA = np.cumsum(np.bincount(np.asarray(node_z, np.int64), np.asarray(rowabs, np.float64), nz))[:K]
    lhs = I_plane + bot_above + top_below
    err = lhs - I_bot + R
    N = int(n_terms) if n_terms is not None else (len(I_uv) + len(np.asarray(r)) + len(Ib_e) + len(It_e) + 8)
    M = M_cross + float(np.sum(np.abs(Ib_e))) + float(np.sum(np.abs(It_e))) + RA + abs(I_bot)
    tol = 4.0 * _gamma(N) * M + 1e-300
    ok = bool(np.all(np.isfinite(err)) and np.all(np.abs(err) <= tol))
    out = {'I_plane': I_plane, 'bot_above': bot_above, 'top_below': top_below, 'I_bot': I_bot, 'R': R, 'err': err, 'tol': tol,
           'ok': ok, 'n_terms': N}
    if nonface is not None:
        out['nonface_signed'], out['nonface_abs'] = nonface_plane_shares(nz, z_u, z_v, I_uv, nonface, I_bot)
    if classes is not None:
        names, cid = classes
        cid = np.asarray(cid, np.int64)[cr]
        sh = {}
        for j, nm in enumerate(names):
            mj = cid == j
            if not mj.any():
                continue
            s_ = np.cumsum(np.bincount(lo[mj], upc[mj], nz + 1) - np.bincount(hi[mj], upc[mj], nz + 1))[:K]
            sh[nm] = s_ / I_bot if I_bot else s_ * math.nan
        out['class_share'] = sh
    return out


def _interior_planes(Ab_z, At_z, nz):
    """판 결합 항이 없는 단면 (모든 아래 판 결합 층 ≤ k < 모든 위 판 결합 층) — 없으면 빈 목록."""
    K = max(int(nz) - 1, 0)
    lo = int(np.max(Ab_z)) if len(Ab_z) else 0
    hi = int(np.min(At_z)) if len(At_z) else K
    return [k for k in range(K) if lo <= k < hi]


def _summ(a, ks):
    a = np.asarray(a, np.float64)
    v = a[ks] if len(ks) else a
    if not len(v):
        return {'mean': None, 'min': None, 'max': None}
    return {'mean': float(np.mean(v)), 'min': float(np.min(v)), 'max': float(np.max(v))}


def _node_check(n, u, v, I, Ab, Ib_e, At, It_e, r, rowabs):
    """check1 (b) — 마디마다 발산 − (판 입 − 판 출) + r = 0 (반올림 한계 안) · 최대 |r| ÷ I_bot."""
    div = np.bincount(u, I, n) - np.bincount(v, I, n)
    adiv = np.bincount(u, np.abs(I), n) + np.bincount(v, np.abs(I), n)
    src = np.bincount(Ab, Ib_e, n) - np.bincount(At, It_e, n)
    asrc = np.bincount(Ab, np.abs(Ib_e), n) + np.bincount(At, np.abs(It_e), n)
    deg = np.bincount(u, minlength=n) + np.bincount(v, minlength=n) + np.bincount(Ab, minlength=n) + np.bincount(At, minlength=n)
    err = div - src + r
    tol = 4.0 * _gamma(int(deg.max(initial=0)) + 8) * (rowabs + adiv + asrc) + 1e-300
    return bool(np.all(np.isfinite(err)) and np.all(np.abs(err) <= tol)), float(np.max(np.abs(err) / tol, initial=0.0))


def _stats(jmag, pop):
    vals = jmag[np.where(pop)]
    if not len(vals):
        raise FigureRefused('EMPTY_POPULATION', '선택 상 ∩ 판에 닿는 도체 셀이 없다')
    return {'n_total': int(vals.size), 'mean': float(vals.mean()), 'p99_8': float(np.percentile(vals, PCT)),
            'max': float(vals.max())}


def _finish(cap, checks):
    failed = sorted(k for k, v in checks.items() if not v.get('ok'))
    if failed:
        raise FigureRefused('CHECKS_FAILED', f'검사 실패 {failed} — 그림 없음', failed=failed)


def _sigma_re(cap, I_bot):
    """해의 σ_eff 재계산 (solve_sigma_z 와 같은 식 · 판 평면 = 풀이 인자) — 평면을 모르면 None."""
    nx, ny, nz = cap['sid'].shape
    vox = cap['vox']
    if cap['z_top_um'] is None or cap['z_bot_um'] is None:
        return None
    zp = min(cap['z_top_um'], nz * vox)
    A = cap['area_um2'] if cap['area_um2'] else (nx * ny * vox * vox)
    return float(max(0.0, I_bot * (zp - cap['z_bot_um']) / A))


def _junction_distribution(jI, I_bot):
    a = np.abs(np.asarray(jI, np.float64))
    a = a[np.isfinite(a)]
    if not len(a) or not I_bot:
        return {'n_instances': int(len(a)), 'quantiles_over_I_bot': None, 'top1pct_share': None}
    q = a / I_bot
    k = max(1, int(math.ceil(0.01 * len(a))))
    tot = float(a.sum())
    return {'n_instances': int(len(a)),
            'quantiles_over_I_bot': {'p50': float(np.percentile(q, 50)), 'p90': float(np.percentile(q, 90)),
                                     'p99': float(np.percentile(q, 99)), 'max': float(q.max())},
            'top1pct_share': (float(np.sort(a)[::-1][:k].sum()) / tot) if tot > 0 else None}


def _concentration(jmag, pop):
    v = np.sort(jmag[np.where(pop)])[::-1]
    k = max(1, int(math.ceil(0.01 * len(v))))
    tot = float(v.sum())
    return {'top1pct_cells': k, 'top1pct_current_share': (float(v[:k].sum()) / tot) if tot > 0 else None}


def _sections_for(shape, vox, z_bot, z_top):
    nx, ny, nz = shape
    zb = 0.0 if z_bot is None else z_bot
    zt = nz * vox if z_top is None else z_top
    out = []
    for f in SECTION_Z_FRACS:
        z = zb + f * (zt - zb)
        k = int(min(max(int(math.floor(z / vox)), 0), nz - 1))
        out.append({'name': f'z{int(round(f * 100)):02d}', 'frac': f, 'z_um': z, 'layer': k,
                    'plane': int(min(max(int(math.floor(z / vox - 0.5)), 0), max(nz - 2, 0)))})
    return out, int(min(max(ny // 2, 0), ny - 1))


def _nonface_sections(planes, shape, vox, z_bot, z_top):
    secs, _j = _sections_for(shape, vox, z_bot, z_top)
    sg = np.asarray(planes.get('nonface_signed', []), np.float64)
    ab = np.asarray(planes.get('nonface_abs', []), np.float64)
    rows = []
    for s in secs:
        p = s['plane']
        rows.append({'label': f"{s['frac']:g}T", 'z_frac': s['frac'], 'plane_k': p,
                     'signed': (float(sg[p]) if p < len(sg) else None), 'abs': (float(ab[p]) if p < len(ab) else None)})
    return rows


# ═════════════════════════ 읽기 — 전자 (접합 원장) ═════════════════════════
def read_electronic(cap, *, sel_sids=SEL_SIDS_E):
    """전자 접합 해 + 래퍼 대응 → 셀 |J| (σ 단위 = 옛 jmag) · 단면 · 표 · 검사 (실패 = FigureRefused · 실패 검사 이름)."""
    res = cap['res']
    cjx = res.get('_cjunc')
    if not isinstance(cjx, dict) or cjx.get('kind') != 'cjunc_edges':
        raise FigureRefused('NOT_CJUNC', '접합 원장 (_cjunc) 이 없는 해')
    sid = np.asarray(cap['sid'])
    sig_tab = cap['sigma_of_sid']
    vox = float(cap['vox'])
    shape = tuple(int(x) for x in sid.shape)
    nx, ny, nz = shape
    S = cjx['sys']
    phi = np.asarray(cjx['phi_dof'], np.float64)
    dm = cap['dmap']
    dc = np.asarray(dm['dof_cell'], np.int64)
    n = int(S['n'])
    if len(phi) != n or len(dc) != n:
        raise FigureRefused('SHAPE', f'φ {len(phi)} · 대응 {len(dc)} ≠ 풀이 dof {n}')
    u, v = np.asarray(S['u'], np.int64), np.asarray(S['v'], np.int64)
    G = np.asarray(S['G'], np.float64)
    CAT = np.asarray(S['CAT'], np.int64)
    IA, IB = np.asarray(S['IA']), np.asarray(S['IB'])
    Ab, At = np.asarray(S['Ab'], np.int64), np.asarray(S['At'], np.int64)
    gb, gt = np.asarray(S['gb'], np.float64), np.asarray(S['gt'], np.float64)
    checks = {}
    # ── check5 지문 ──
    c5 = {'fp_capture': cap.get('fp') == capture_fp(cap), 'fp_sid_ledger': s3._grid_fp(sid) == cjx.get('fp_sid')}
    cert = res.get('conv_cert') if isinstance(res.get('conv_cert'), dict) else {}
    if cert.get('fp_sig') is not None:
        c5['fp_sig_cert'] = cert['fp_sig'] == s3._grid_fp(np.asarray(sig_tab, np.float64))
    if cert.get('fp_sid') is not None:
        c5['fp_sid_cert'] = cert['fp_sid'] == s3._grid_fp(sid)
    checks['check5_fp'] = dict(c5, ok=all(c5.values()))
    # ── 대응 검사 (판 결합 셀 · 끝 셀 sid · 면 관계) ──
    if (dc < 0).any() or (dc >= nx * ny * nz).any():
        raise FigureRefused('MAP_RANGE', '대응 셀 번호가 격자 밖')
    dk = dc % nz
    dj = (dc // nz) % ny
    di = dc // (ny * nz)
    pe = res.get('plate_edges') or {}
    plate_ok = True
    for side, A_ in (('bot', Ab), ('top', At)):
        e = pe.get(side)
        if e is None:
            plate_ok = False
            continue
        lin = np.ravel_multi_index(tuple(np.asarray(c, np.int64) for c in e[0]), shape) if len(e[0][0]) else np.zeros(0, np.int64)
        plate_ok &= bool(len(lin) == len(A_) and np.array_equal(dc[A_], lin))
    sidf = sid.reshape(-1)
    jun = CAT == _CAT['vv_junction']
    sa, sb = sidf[dc[u]], sidf[dc[v]]
    end_ok = bool(np.all(sa[~jun] == IA[~jun]) and np.all(sb[~jun] == IB[~jun]) and np.all(sa[jun] == 3) and np.all(sb[jun] == 3))
    ddi, ddj, ddk = np.abs(di[u] - di[v]), np.abs(dj[u] - dj[v]), np.abs(dk[u] - dk[v])
    ssum = ddi + ddj + ddk
    smax = np.maximum(np.maximum(ddi, ddj), ddk)
    rel = np.where(ssum == 0, 0, np.where(smax > 1, 4, np.where(ssum == 1, 1, np.where(ssum == 2, 2, 3))))
    face_ok = bool(np.all(rel[~jun] == 1))
    checks['map'] = {'ok': plate_ok and end_ok and face_ok, 'plate_cells': plate_ok, 'endpoint_sid': end_ok, 'nonjunction_face': face_ok}
    # ── 간선 전류 · 계 다시 만들기 (`_assemble` 과 같은 조립) ──
    dphi = phi[u] - phi[v]
    I = G * dphi
    diag = np.zeros(n)
    np.add.at(diag, u, G)
    np.add.at(diag, v, G)
    np.add.at(diag, Ab, gb)
    np.add.at(diag, At, gt)
    b = np.zeros(n)
    np.add.at(b, Ab, gb)
    L = sparse.coo_matrix((np.concatenate([-G, -G, diag]), (np.concatenate([u, v, np.arange(n)]), np.concatenate([v, u, np.arange(n)]))),
                          shape=(n, n)).tocsr()
    Lphi = L @ phi
    resid_re = float(np.linalg.norm(Lphi - b) / max(np.linalg.norm(b), 1e-30))
    r = b - Lphi
    rowabs = np.abs(b) + abs(L) @ np.abs(phi)
    del L
    Ib_e = gb * (1.0 - phi[Ab])
    It_e = gt * phi[At]
    I_bot = float(np.sum(gb * (1.0 - phi[Ab])))
    I_top = float(np.sum(gt * phi[At]))
    # ── check1 ──
    node_ok, node_ratio = _node_check(n, u, v, I, Ab, Ib_e, At, It_e, r, rowabs)
    r1 = np.float64(resid_re).tobytes() == np.float64(float(res.get('resid', math.nan))).tobytes()
    checks['check1_node'] = {'ok': bool(r1 and node_ok), 'resid_bitwise': bool(r1), 'node_identity': node_ok,
                             'node_err_over_tol_max': node_ratio,
                             'max_abs_r_over_I_bot': (float(np.max(np.abs(r))) / I_bot) if I_bot else None}
    # ── check3 ──
    rec = res.get('cjunc') if isinstance(res.get('cjunc'), dict) else {}
    c3 = {'I_bot_record': np.float64(I_bot).tobytes() == np.float64(float(rec.get('I_bot_code', math.nan))).tobytes()}
    if cert.get('I_bot') is not None:
        c3['I_bot_cert'] = np.float64(I_bot).tobytes() == np.float64(float(cert['I_bot'])).tobytes()
    sre = _sigma_re(cap, I_bot)
    if sre is not None:
        c3['sigma_eff'] = np.float64(sre).tobytes() == np.float64(float(res['sigma_eff'])).tobytes()
    c3['I_bot_positive'] = I_bot > 0.0
    checks['check3_plate'] = dict(c3, ok=all(c3.values()), imbalance=((I_bot - I_top) / I_bot) if I_bot else None)
    # ── check4 ──
    P = G * dphi * dphi
    Pb = gb * (phi[Ab] - 1.0) ** 2
    Pt = gt * (phi[At]) ** 2
    P_total = float(P.sum() + Pb.sum() + Pt.sum())
    e_err = P_total - I_bot + float(phi @ r)
    e_tol = 4.0 * _gamma(len(G) + n + len(gb) + len(gt) + 8) * (float(P.sum() + Pb.sum() + Pt.sum()) + abs(I_bot)
                                                                + float(np.abs(phi) @ rowabs) + float(np.sum(gb))) + 1e-300
    c4 = {'P_total_record': np.float64(P_total).tobytes() == np.float64(float(rec.get('P_total_code', math.nan))).tobytes(),
          'energy_identity': bool(math.isfinite(e_err) and abs(e_err) <= e_tol)}
    checks['check4_energy'] = dict(c4, ok=all(c4.values()), energy_err_over_tol=abs(e_err) / e_tol)
    # ── check2 단면 ──
    nonface = jun & (rel != 1) & (rel != 0)
    cls_names = ['vgcf_body', 'junction_face', 'junction_nonface', 'sv_face', 'va_face', 'sdcp_cell', 'am', 'am_sdcp', 'other']
    cid = np.full(len(G), cls_names.index('other'), np.int64)
    body = np.isin(CAT, (_CAT['vv_axial'], _CAT['vv_unreg_fused'], _CAT['vv_self_fused']))
    ob = CAT == _CAT['other_bulk']
    pa, pb_ = np.minimum(sa, sb), np.maximum(sa, sb)
    cid[body | (ob & (pa == 3) & (pb_ == 3))] = cls_names.index('vgcf_body')
    cid[jun & (rel == 1)] = cls_names.index('junction_face')
    cid[jun & (rel != 1)] = cls_names.index('junction_nonface')
    cid[CAT == _CAT['sv_face']] = cls_names.index('sv_face')
    cid[CAT == _CAT['va_face']] = cls_names.index('va_face')
    cid[ob & (pa == 5) & (pb_ == 5)] = cls_names.index('sdcp_cell')
    cid[ob & np.isin(pa, (1, 2)) & np.isin(pb_, (1, 2))] = cls_names.index('am')
    cid[ob & np.isin(pa, (1, 2)) & (pb_ == 5)] = cls_names.index('am_sdcp')
    planes = plane_balance(nz, dk[u], dk[v], I, dk[Ab], Ib_e, dk[At], It_e, dk, r, rowabs, nonface=nonface,
                           classes=(cls_names, cid))
    checks['check2_plane'] = {'ok': planes['ok'], 'err_over_tol_max': float(np.max(np.abs(planes['err']) / planes['tol'], initial=0.0)),
                              'max_abs_R_over_I_bot': (float(np.max(np.abs(planes['R']), initial=0.0)) / I_bot) if I_bot else None}
    # ── 셀 |J| (면 관계 간선만 · 면마다 부호 합 → 옛 규약 꼴) ──
    N = nx * ny * nz
    stride = (ny * nz, nz, 1)
    fm = rel == 1
    fu, fv = u[fm], v[fm]
    cu, cv = dc[fu], dc[fv]
    ax = np.where(ddi[fm] == 1, 0, np.where(ddj[fm] == 1, 1, 2))
    lower_u = cu < cv
    low = np.where(lower_u, cu, cv)
    Isig = (G[fm] * (1.0 / vox)) * dphi[fm] * np.where(lower_u, 1.0, -1.0)     # 아래 → 위 · σ 단위 (= 옛 jmag 면 전류)
    face_sigma = []
    jm = np.zeros(N)
    for a in range(3):
        m_ = ax == a
        net = np.bincount(low[m_], Isig[m_], N)
        f = np.abs(net)
        comp = 0.5 * f
        s_ = stride[a]
        comp[s_:] += 0.5 * f[:-s_]
        jm += comp * comp
        fs_shape = list(shape)
        fs_shape[a] -= 1
        sl = [slice(None)] * 3
        sl[a] = slice(0, shape[a] - 1)
        face_sigma.append(net.reshape(shape)[tuple(sl)].reshape(fs_shape))
    jmag = np.sqrt(jm).reshape(shape)
    has = np.zeros(N, bool)
    has[dc] = True
    pop = np.isin(sid, np.asarray(sel_sids, np.int64)) & has.reshape(shape)
    _finish(cap, checks)
    stats = _stats(jmag, pop)
    ks = _interior_planes(dk[Ab], dk[At], nz)
    tables = {'class_share_interior_planes': {k: _summ(vv, ks) for k, vv in planes.get('class_share', {}).items()},
              'n_interior_planes': len(ks),
              'junction_distribution': _junction_distribution(cjx.get('junction_current_code', ()), I_bot),
              'cell_J_concentration': _concentration(jmag, pop),
              'n_edges_by_relation': {REL_NAMES[i]: int(np.sum(rel == i)) for i in range(5)},
              'n_junction_edges_by_relation': {REL_NAMES[i]: int(np.sum(jun & (rel == i))) for i in range(5)},
              'dof_map': {k: dm[k] for k in ('n_total', 'n_cells', 'n_extra', 'n_kept', 'n_floating')},
              'n_fibres_kept': int(len(np.unique(dm['dof_fid'][dm['dof_fid'] >= 0])))}
    return {'channel': 'electronic', 'field_source': FIELD_SOURCE_E, 'jmag': jmag, 'pop': pop, 'face_sigma': face_sigma,
            'stats': stats, 'I_bot': I_bot, 'I_top': I_top, 'checks': checks, 'planes': planes, 'tables': tables,
            'sigma_eff': float(res['sigma_eff']), 'vox': vox, 'shape': shape, 'sid': sid, 'z_top_um': cap['z_top_um'],
            'z_bot_um': cap['z_bot_um'], 'sel_sids': tuple(sel_sids), 'fp': cap.get('fp')}


# ═════════════════════════ 읽기 — 이온 (face_alpha 원장) ═════════════════════════
def read_ionic(cap, *, sel_sids=SEL_SIDS_ION):
    """이온 해 (판 · face_alpha · 접합 없음) → 셀 |J| (= `_voxel_jmag` 꼴 · face_alpha 원장 g 덮어쓰기) · 단면 · 검사."""
    res = cap['res']
    if any(res.get(k) is not None for k in ('_cjunc', '_iface', '_rint')):
        raise FigureRefused('ION_SCOPE', 'v1 이온 읽기 = 판 · face_alpha 만 (접합 · ①′ · r1 계면 해는 받지 않는다)')
    if res.get('periodic_xy'):
        raise FigureRefused('ION_PERIODIC', '주기 xy 해는 v1 밖 (face_alpha 는 주기를 받지 않는다)')
    if 'phi' not in res or 'cond' not in res:
        raise FigureRefused('ION_NO_FIELD', 'φ · cond 없음')
    sid = np.asarray(cap['sid'])
    sig_tab = cap['sigma_of_sid']
    vox = float(cap['vox'])
    shape = tuple(int(x) for x in sid.shape)
    nx, ny, nz = shape
    Pg = np.asarray(res['phi'], np.float64)
    cond = np.asarray(res['cond'], bool)
    checks = {}
    fa_err = None
    try:
        fa = pfa.edges_ctx_from(res, sid, sig_tab)
    except ValueError as e:
        fa, fa_err = None, str(e)
    c5 = {'fp_capture': cap.get('fp') == capture_fp(cap), 'face_alpha_ledger': fa_err is None}
    cert = res.get('conv_cert') if isinstance(res.get('conv_cert'), dict) else {}
    if cert.get('fp_sig') is not None:
        c5['fp_sig_cert'] = cert['fp_sig'] == s3._grid_fp(np.asarray(sig_tab, np.float64))
    if cert.get('fp_sid') is not None:
        c5['fp_sid_cert'] = cert['fp_sid'] == s3._grid_fp(sid)
    checks['check5_fp'] = dict(c5, ok=all(c5.values()), why=fa_err)
    if fa_err is not None:
        _finish(cap, checks)
    sig = s3.sigma_field(sig_tab, sid)
    # ── 셀 |J| = `_voxel_jmag` 와 같은 식 · 같은 순서 (비트) + face_alpha 원장 덮어쓰기 ──
    jm = np.zeros(sig.shape, np.float64)
    face_sigma = []
    for axis in (0, 1, 2):
        sa_sl = [slice(None)] * 3
        sb_sl = [slice(None)] * 3
        sa_sl[axis] = slice(0, -1)
        sb_sl[axis] = slice(1, None)
        a_, b_ = tuple(sa_sl), tuple(sb_sl)
        comp = np.zeros(sig.shape, np.float64)
        both = cond[a_] & cond[b_]
        sa, sb = sig[a_], sig[b_]
        g = np.where(both, 2.0 * sa * sb / np.maximum(sa + sb, 1e-30), 0.0)
        if fa is not None:
            g = s3._iface_override_g(g, axis, fa, 1.0 / fa['vox_um'])
        F = g * (Pg[a_] - Pg[b_])
        f = np.abs(F)
        comp[a_] += f * 0.5
        comp[b_] += f * 0.5
        jm += comp * comp
        face_sigma.append(F)
    jmag = np.sqrt(jm)
    # ── 계 다시 만들기 (solve_sigma_z couple · _plate_couple 과 같은 순서) ──
    ncond = int(cond.sum())
    idx = -np.ones(shape, np.int64)
    idx[cond] = np.arange(ncond)
    sigc = np.where(cond, sig, 0.0)
    phi = Pg[cond]
    rows, cols, vals = [], [], []
    diag = np.zeros(ncond)
    b = np.zeros(ncond)
    eu, ev, eG, ez = [], [], [], []
    ledger_ok = True
    for axis in (0, 1, 2):
        sl_a = [slice(None)] * 3
        sl_b = [slice(None)] * 3
        sl_a[axis] = slice(None, -1)
        sl_b[axis] = slice(1, None)
        A_, B_ = idx[tuple(sl_a)], idx[tuple(sl_b)]
        sa, sb = sigc[tuple(sl_a)], sigc[tuple(sl_b)]
        m = (A_ >= 0) & (B_ >= 0)
        if not m.any():
            continue
        g = (2.0 * sa[m] * sb[m] / (sa[m] + sb[m])) * vox
        a2, b2 = A_[m], B_[m]
        if fa is not None:
            rw = fa['axes'][axis]
            lin = np.asarray(rw.get('lin', ()), np.int64)
            if len(lin):
                shp = list(shape)
                shp[axis] -= 1
                posn = np.ravel_multi_index(np.unravel_index(lin, shape), tuple(shp))
                mf = np.flatnonzero(m)
                loc = np.searchsorted(mf, posn)
                ok = loc < len(mf)
                ok[ok] = mf[loc[ok]] == posn[ok]
                if not ok.all():
                    ledger_ok = False
                g = np.array(g, np.float64, copy=True)
                g[loc[ok]] = np.asarray(rw['g'], np.float64)[ok]
                keep = np.ones(len(g), bool)
                keep[loc[ok][np.asarray(rw['alpha'], np.float64)[ok] == 0.0]] = False
                g, a2, b2 = g[keep], a2[keep], b2[keep]
        rows += [a2, b2]
        cols += [b2, a2]
        vals += [-g, -g]
        np.add.at(diag, a2, g)
        np.add.at(diag, b2, g)
        eu.append(a2)
        ev.append(b2)
        eG.append(g)
        ez.append(np.full(len(g), axis))
    pe = res.get('plate_edges') or {}
    try:
        cb, gb, _pb = pe['bot']
        ct, gt, _pt = pe['top']
    except (KeyError, TypeError, ValueError):
        raise FigureRefused('ION_PLATES', '해에 판 간선 원장 (plate_edges) 이 없다')
    Ab = idx[tuple(np.asarray(x, np.int64) for x in cb)] if len(cb[0]) else np.zeros(0, np.int64)
    At = idx[tuple(np.asarray(x, np.int64) for x in ct)] if len(ct[0]) else np.zeros(0, np.int64)
    gb = np.asarray(gb, np.float64)
    gt = np.asarray(gt, np.float64)
    plate_ok = bool((Ab >= 0).all() and (At >= 0).all())
    np.add.at(diag, Ab, gb)
    np.add.at(b, Ab, gb * 1.0)
    np.add.at(diag, At, gt)
    L = sparse.coo_matrix((np.concatenate(vals + [diag]), (np.concatenate(rows + [np.arange(ncond)]),
                                                          np.concatenate(cols + [np.arange(ncond)]))),
                          shape=(ncond, ncond)).tocsr()
    Lphi = L @ phi
    resid_re = float(np.linalg.norm(Lphi - b) / max(np.linalg.norm(b), 1e-30))
    r = b - Lphi
    rowabs = np.abs(b) + abs(L) @ np.abs(phi)
    del L
    u = np.concatenate(eu) if eu else np.zeros(0, np.int64)
    v = np.concatenate(ev) if ev else np.zeros(0, np.int64)
    G = np.concatenate(eG) if eG else np.zeros(0)
    eax = np.concatenate(ez) if ez else np.zeros(0, np.int64)
    dphi = phi[u] - phi[v]
    I = G * dphi
    Ib_e = gb * (1.0 - phi[Ab])
    It_e = gt * phi[At]
    I_bot = float(np.sum(gb * (1.0 - phi[Ab])))
    I_top = float(np.sum(gt * phi[At]))
    node_ok, node_ratio = _node_check(ncond, u, v, I, Ab, Ib_e, At, It_e, r, rowabs)
    r1 = np.float64(resid_re).tobytes() == np.float64(float(res.get('resid', math.nan))).tobytes()
    checks['check1_node'] = {'ok': bool(r1 and node_ok and ledger_ok and plate_ok), 'resid_bitwise': bool(r1), 'node_identity': node_ok,
                             'ledger_rows_in_matrix': ledger_ok, 'plate_cells_conducting': plate_ok, 'node_err_over_tol_max': node_ratio,
                             'max_abs_r_over_I_bot': (float(np.max(np.abs(r), initial=0.0)) / I_bot) if I_bot else None}
    c3 = {'I_bot_positive': I_bot > 0.0}
    if cert.get('I_bot') is not None:
        c3['I_bot_cert'] = np.float64(I_bot).tobytes() == np.float64(float(cert['I_bot'])).tobytes()
    sre = _sigma_re(cap, I_bot)
    if sre is not None:
        c3['sigma_eff'] = np.float64(sre).tobytes() == np.float64(float(res['sigma_eff'])).tobytes()
    checks['check3_plate'] = dict(c3, ok=all(c3.values()), imbalance=((I_bot - I_top) / I_bot) if I_bot else None)
    P = G * dphi * dphi
    Pb = gb * (phi[Ab] - 1.0) ** 2
    Pt = gt * (phi[At]) ** 2
    P_total = float(P.sum() + Pb.sum() + Pt.sum())
    e_err = P_total - I_bot + float(phi @ r)
    e_tol = 4.0 * _gamma(len(G) + ncond + len(gb) + len(gt) + 8) * (P_total + abs(I_bot) + float(np.abs(phi) @ rowabs)
                                                                    + float(np.sum(gb))) + 1e-300
    checks['check4_energy'] = {'ok': bool(math.isfinite(e_err) and abs(e_err) <= e_tol), 'energy_err_over_tol': abs(e_err) / e_tol,
                               'P_total_code': P_total}
    nodez = np.nonzero(cond)[2]
    zf = eax == 2
    cls_names = ['SE|SE', 'SDCP|SE', 'SDCP|SDCP', 'alpha_lt1', 'other']
    sidf = sid.reshape(-1)
    clin = np.flatnonzero(cond.reshape(-1))
    pa_ = np.minimum(sidf[clin[u]], sidf[clin[v]])
    pb_ = np.maximum(sidf[clin[u]], sidf[clin[v]])
    cid = np.full(len(G), cls_names.index('other'), np.int64)
    cid[(pa_ == 6) & (pb_ == 6)] = 0
    cid[(pa_ == 5) & (pb_ == 6)] = 1
    cid[(pa_ == 5) & (pb_ == 5)] = 2
    if fa is not None:
        lowl = clin[u]
        for axis in (0, 1, 2):
            lin = np.asarray(fa['axes'][axis].get('lin', ()), np.int64)
            if len(lin):
                cid[(eax == axis) & np.isin(lowl, lin)] = 3
    planes = plane_balance(nz, nodez[u], nodez[v], I, nodez[Ab], Ib_e, nodez[At], It_e, nodez, r, rowabs,
                           nonface=np.zeros(len(G), bool), classes=(cls_names, cid))
    checks['check2_plane'] = {'ok': planes['ok'], 'err_over_tol_max': float(np.max(np.abs(planes['err']) / planes['tol'], initial=0.0)),
                              'max_abs_R_over_I_bot': (float(np.max(np.abs(planes['R']), initial=0.0)) / I_bot) if I_bot else None,
                              'n_z_faces': int(zf.sum())}
    pop = np.isin(sid, np.asarray(sel_sids, np.int64)) & cond
    _finish(cap, checks)
    stats = _stats(jmag, pop)
    ks = _interior_planes(nodez[Ab], nodez[At], nz)
    tables = {'class_share_interior_planes': {k: _summ(vv, ks) for k, vv in planes.get('class_share', {}).items()},
              'n_interior_planes': len(ks), 'cell_J_concentration': _concentration(jmag, pop),
              'face_alpha': (res.get('face_alpha') or None), 'junction_distribution': None}
    return {'channel': 'ionic', 'field_source': FIELD_SOURCE_ION, 'jmag': jmag, 'pop': pop, 'face_sigma': face_sigma,
            'stats': stats, 'I_bot': I_bot, 'I_top': I_top, 'checks': checks, 'planes': planes, 'tables': tables,
            'sigma_eff': float(res['sigma_eff']), 'vox': vox, 'shape': shape, 'sid': sid, 'z_top_um': cap['z_top_um'],
            'z_bot_um': cap['z_bot_um'], 'sel_sids': tuple(sel_sids), 'fp': cap.get('fp')}


# ═════════════════════════ 출력 — 웹앱 payload ═════════════════════════
def field_points(reading, max_points=FIELD_MAX_POINTS, seed=1, hot_budget_frac=HOT_BUDGET_FRAC):
    """payload 와 같은 점군 [x, y, z, v] (`step3_sigma.field_point_cloud` 의 부분추출 · payload 의 장-p99.8 정규화 · 반올림 그대로)."""
    jmag, pop, vox = reading['jmag'], reading['pop'], reading['vox']
    ii, jj, kk = np.where(pop)
    vals = jmag[ii, jj, kk]
    if len(ii) > max_points:
        rng = np.random.default_rng(seed)
        order = np.argsort(vals)[::-1]
        n_hot = int(max_points * hot_budget_frac)
        hot = order[:n_hot]
        rest = rng.choice(order[n_hot:], size=max_points - n_hot, replace=False)
        pick = np.concatenate([hot, rest])
        ii, jj, kk, vals = ii[pick], jj[pick], kk[pick], vals[pick]
    pts = np.stack([(ii + 0.5) * vox, (jj + 0.5) * vox, (kk + 0.5) * vox], axis=1).astype(np.float32)
    v32 = np.nan_to_num(vals.astype(np.float32), nan=0.0, posinf=0.0, neginf=0.0)
    p998 = max(float(reading['stats']['p99_8']), 1e-30)
    vn = v32 / p998
    return [[round(float(pts[i, 0]), 2), round(float(pts[i, 1]), 2), round(float(pts[i, 2]), 2), round(float(vn[i]), 4)]
            for i in range(len(pts))]


def _thickness_um(reading):
    if reading['z_top_um'] is None or reading['z_bot_um'] is None:
        raise FigureRefused('NO_PLATES', '판 평면 (z_top_um · z_bot_um) 을 모른다')
    return reading['z_top_um'] - reading['z_bot_um']


def field_scale(reading, max_points=FIELD_MAX_POINTS):
    """payload `field_scale_e` · `field_scale_ion` 과 같은 키 (j_top · focus_top · basis = full_field …) + 새 출처 키.
    부분추출 표지 (`cloud_subsampled`) = 이 점 예산에서 장 전수가 예산보다 큰가 (점 예산의 성질 · 장 통계 아님)."""
    import mpm_webapp_payload as pay                     # noqa: E402  (`_field_basis` = payload 그 함수 · 사본 없음)
    vox = reading['vox']
    voxcm = vox * 1e-4
    Lcm = max(_thickness_um(reading), 1e-9) * 1e-4
    jm = reading['sigma_eff'] / Lcm
    st = dict(reading['stats'], subsampled=bool(reading['stats']['n_total'] > max_points))
    p998 = max(float(st['p99_8']), 1e-30)
    sid = reading['sid']
    n_am = int(np.count_nonzero((sid == 1) | (sid == 2)))
    A_um2 = sid.shape[0] * sid.shape[1] * (vox ** 2)
    areal = _QVOL_mAh_cm3 * (n_am * vox ** 3 / A_um2) * 1e-4
    secs = _nonface_sections(reading['planes'], reading['shape'], vox, reading['z_bot_um'], reading['z_top_um'])
    ns = np.asarray(reading['planes'].get('nonface_signed', []), np.float64)
    na = np.asarray(reading['planes'].get('nonface_abs', []), np.float64)
    out = {'j_top_A_cm2_per_V': float(f'{p998 / voxcm:.4g}'), 'j_mean_z_A_cm2_per_V': float(f'{jm:.4g}'),
           'focus_top': float(f'{(p998 / voxcm) / max(jm, 1e-30):.4g}'), 'dV_V': 1.0,
           'areal_capacity_mAh_cm2': float(f'{areal:.4g}'), 'j_1C_mA_cm2': float(f'{areal:.4g}'),
           **pay._field_basis(st, voxcm, jm),
           'note': ('v(0..1): ×j_top→A/cm²@ΔV=1V; ×focus_top→|J|/⟨J_z⟩(바이어스 무관); '
                    '국소 mA/cm²@C-rate = focus×j_1C×C (j_1C=면적용량, Chen2020 창)'),
           'field_source': reading['field_source'], 'figure_version': FIGURE_VERSION,
           'cell_j_scope': CELL_J_SCOPE, 'cell_j_scope_en': CELL_J_SCOPE_EN, 'model_qualifier': MODEL_QUALIFIER,
           'nonface_junction_share': {'basis': 'per z-plane k+1/2: sum of non-face junction edge currents crossing it / I_bot '
                                               '(signed = upward net · abs = sum of magnitudes)',
                                      'sections': secs,
                                      # 모든 단면 k + ½ (k = 0 … nz − 2) — 접합 간선은 판 결합과 따로라 interior 로 좁히지 않는다
                                      'max_abs_signed_all_planes': (float(np.max(np.abs(ns))) if len(ns) else None),
                                      'max_abs_all_planes': (float(np.max(na)) if len(na) else None),
                                      'n_nonface_junction_edges': int(sum((reading['tables'].get('n_junction_edges_by_relation')
                                                                          or {}).get(k, 0) for k in ('edge', 'corner', 'apart')))}}
    return out


def payload_json(reading, base=None, label=None, max_points=FIELD_MAX_POINTS, qualification=None, provenance=None):
    """웹앱 payload (/mpm-lab 올리기 · ⚖ 비교) — base (같은 침대 payload JSON · 없으면 뼈대) 에 그 채널 필드 · 스케일 · 기록을 붙인다
    (base 는 바꾸지 않는다).  provenance (출처 블록 — 침대 · 킷 · env 덮어쓰기 · payload 인자) 는 기록과 field_scale 에 그대로."""
    data = copy.deepcopy(base) if base is not None else {'kind': 'mpm', 'case': label or 'rint2_current_density',
                                                         'particles': [], 'mpm_metrics': {'step3': {}}}
    if data.get('kind') != 'mpm' or 'particles' not in data:
        raise FigureRefused('BASE_PAYLOAD', 'base 가 MPM payload 가 아니다 (kind mpm · particles)')
    s3d = data.setdefault('mpm_metrics', {}).setdefault('step3', {})
    ch = reading['channel']
    fkey, skey = ('electronic_field', 'field_scale_e') if ch == 'electronic' else ('ionic_field', 'field_scale_ion')
    sgk = 'sigma_e_eff_S_cm' if ch == 'electronic' else 'sigma_ion_eff_S_cm'
    if s3d.get(sgk) is not None and np.float64(float(s3d[sgk])).tobytes() != np.float64(reading['sigma_eff']).tobytes():
        raise FigureRefused('BASE_SIGMA_MISMATCH', f'base payload 의 {sgk} ≠ 읽은 해 (다른 런 · 다른 칸)')
    if s3d.get(sgk) is None:
        s3d[sgk] = reading['sigma_eff']
    s3d.setdefault('vox_um', reading['vox'])
    data[fkey] = field_points(reading, max_points=max_points)
    s3d[skey] = field_scale(reading, max_points=max_points)
    if provenance is not None:
        s3d[skey]['provenance'] = _jsonable(provenance)
    rec = data.setdefault('rint2_current_density', {})
    rec[ch] = {'version': FIGURE_VERSION, 'field_source': reading['field_source'], 'label': label,
               'checks': _jsonable(reading['checks']), 'tables': _jsonable(reading['tables']),
               'qualification': qualification, 'cell_j_scope': CELL_J_SCOPE, 'model_qualifier': MODEL_QUALIFIER,
               'provenance': _jsonable(provenance)}
    return data


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return [_jsonable(v) for v in x.tolist()]
    if isinstance(x, (np.bool_,)):
        return bool(x)
    if isinstance(x, (np.integer,)):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return v if math.isfinite(v) else None
    return x


# ═════════════════════════ 출력 — 단면 묶음 · 그림 ═════════════════════════
def section_bundle(reading, label, provenance=None):
    """그림 입력 — 단면 넷 (|J| A cm⁻² @ ΔV 1 V · 모집단 · sid) + 장 전수 통계 (천장) + 면 아닌 접합 몫 · 표 + 출처 블록 (그대로)."""
    vox = reading['vox']
    voxcm = vox * 1e-4
    J = reading['jmag'] / voxcm
    pop = reading['pop']
    sid = reading['sid']
    secs, jmid = _sections_for(reading['shape'], vox, reading['z_bot_um'], reading['z_top_um'])
    sections = {}
    for s in secs:
        k = s['layer']
        sections[s['name']] = {'J': J[:, :, k].astype(np.float32), 'pop': pop[:, :, k].copy(), 'sid': sid[:, :, k].astype(np.int8),
                               'axes': 'xy', 'index': k, 'frac': s['frac'], 'z_um': s['z_um']}
    sections['ymid'] = {'J': J[:, jmid, :].astype(np.float32), 'pop': pop[:, jmid, :].copy(), 'sid': sid[:, jmid, :].astype(np.int8),
                        'axes': 'xz', 'index': jmid, 'frac': None, 'z_um': None}
    p998 = float(reading['stats']['p99_8']) / voxcm
    jm = reading['sigma_eff'] / (max(_thickness_um(reading), 1e-9) * 1e-4)
    return {'label': label, 'channel': reading['channel'], 'field_source': reading['field_source'], 'vox': vox,
            'shape': list(reading['shape']), 'z_top_um': reading['z_top_um'], 'z_bot_um': reading['z_bot_um'],
            'p998_A_cm2': p998, 'j_mean_z_A_cm2': jm, 'focus_exact': p998 / max(jm, 1e-300), 'n_population': reading['stats']['n_total'],
            'nonface_sections': _nonface_sections(reading['planes'], reading['shape'], vox, reading['z_bot_um'], reading['z_top_um']),
            'tables': _jsonable(reading['tables']), 'provenance': _jsonable(provenance), 'sections': sections}


def save_bundle(bundle, prefix):
    arrays = {}
    meta = {k: v for k, v in bundle.items() if k != 'sections'}
    meta['section_meta'] = {}
    for nm, s in bundle['sections'].items():
        for k in ('J', 'pop', 'sid'):
            arrays[f'{nm}__{k}'] = s[k]
        meta['section_meta'][nm] = {k: s[k] for k in ('axes', 'index', 'frac', 'z_um')}
    np.savez_compressed(prefix + '_cellJ.npz', meta=np.array(json.dumps(_jsonable(meta), ensure_ascii=False)), **arrays)
    return prefix + '_cellJ.npz'


def load_bundle(prefix):
    with np.load(prefix + '_cellJ.npz', allow_pickle=False) as z:
        meta = json.loads(str(z['meta']))
        secs = {}
        for nm, sm in meta.pop('section_meta').items():
            secs[nm] = dict(sm, J=z[f'{nm}__J'], pop=z[f'{nm}__pop'], sid=z[f'{nm}__sid'])
    meta['sections'] = secs
    return meta


def _js_round(x):
    return int(math.floor(x + 0.5))


def jet_rgb(t):
    """뷰어 `jetColor(t)` (webapp/static/js/viewer3d.js) 와 같은 정수 0xRRGGBB (Math.round = 반 올림)."""
    t = float(t)
    r = max(0.0, min(1.0, 1.5 - abs(4 * t - 3)))
    g = max(0.0, min(1.0, 1.5 - abs(4 * t - 2)))
    b = max(0.0, min(1.0, 1.5 - abs(4 * t - 1)))
    return (_js_round(r * 255) << 16) | (_js_round(g * 255) << 8) | _js_round(b * 255)


def _js_num(x):
    """JS Number → 문자열 (최단 왕복 · 정수는 소수점 없음)."""
    x = float(x)
    if x == int(x) and abs(x) < 1e21:
        return str(int(x))
    return repr(x)


def _js_tofixed(x, dec):
    return float(Decimal(float(x)).quantize(Decimal(1).scaleb(-int(dec)), rounding=ROUND_HALF_UP))


def _js_toprecision(x, p):
    d = Decimal(float(x))
    if d == 0:
        return 0.0
    return float(d.quantize(Decimal(1).scaleb(d.adjusted() - int(p) + 1), rounding=ROUND_HALF_UP))


def focus_ticks(top):
    """뷰어 `_focusTicks({focus_top: top})` 와 같은 눈금 (1-2-5 사다리 · 8 개 이하 · 위치 p = v/top · 글자 '×v' · 끝 '×top J_app')."""
    top = float(top)
    if not (top > 0) or not math.isfinite(top):
        return None
    raw = top / 8
    mag = math.pow(10, math.floor(math.log10(raw)))
    nn = raw / mag
    step = (1 if nn <= 1 else 2 if nn <= 2 else 5 if nn <= 5 else 10) * mag
    if not (step > 0) or not math.isfinite(step):
        return None
    dec = max(0, -math.floor(math.log10(step)))
    t = [{'p': 0, 'label': '0'}]
    v = step
    while v < top * 0.86:
        t.append({'p': v / top, 'label': '×' + _js_num(_js_tofixed(v, dec))})
        v += step
    t.append({'p': 1, 'label': '×' + _js_num(_js_toprecision(top, 3)) + ' J_app'})
    return t


def _rgb_image(J, pop, sid, ceiling):
    t = np.clip(np.asarray(J, np.float64) / ceiling, 0.0, 1.0) ** GAMMA
    r = np.clip(1.5 - np.abs(4 * t - 3), 0, 1)
    g = np.clip(1.5 - np.abs(4 * t - 2), 0, 1)
    b = np.clip(1.5 - np.abs(4 * t - 1), 0, 1)
    rgb = np.floor(np.stack([r, g, b], -1) * 255 + 0.5) / 255.0                 # 뷰어 jetColor 의 8 비트 반올림
    img = np.ones(J.shape + (3,))
    solid = (np.asarray(sid) != 0) & ~np.asarray(pop, bool)
    img[solid] = (0.82, 0.82, 0.82)                                            # 모집단 밖 고체 (절연 · 판에 안 닿음) = 연회색 · 빈 곳 = 흰색
    img[np.asarray(pop, bool)] = rgb[np.asarray(pop, bool)]
    return img


def _font():
    from matplotlib import font_manager
    for fam in ('Aptos', 'Arial', 'Liberation Sans', 'DejaVu Sans'):
        try:
            font_manager.findfont(fam, fallback_to_default=False)
            return fam
        except Exception:                                   # noqa: BLE001 — 없으면 다음 후보
            continue
    return 'DejaVu Sans'


def _draw_colorbar(ax, ticks, title):
    n = 512
    t = np.linspace(0.0, 1.0, n)
    col = np.array([[((c >> 16) & 255) / 255.0, ((c >> 8) & 255) / 255.0, (c & 255) / 255.0]
                    for c in (jet_rgb(x ** GAMMA) for x in t)])
    ax.imshow(col[None, :, :], aspect='auto', extent=(0, 1, 0, 1))
    ax.set_yticks([])
    ax.set_xticks([tk['p'] for tk in ticks])
    ax.set_xticklabels([tk['label'] for tk in ticks])
    ax.set_xlim(0, 1)
    for s_ in ('top', 'right', 'left'):
        ax.spines[s_].set_visible(False)
    ax.set_title(title, fontsize=8.5, loc='left')


_COL_TITLE = {'z25': 'z = T/4', 'z50': 'z = T/2', 'z75': 'z = 3T/4', 'ymid': 'y = mid (xz)'}


def _tick_formatter():
    """축 눈금 글자 — '0.0' → '0' · '5.0' → '5' (보고자료 원칙) · 천 단위 콤마 없음."""
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda x, _pos: f'{x:g}')


def render_figure(bundle_a, bundle_b, out_prefix, *, dpi=300):
    """설계 §4 그림 — 두 침대 (행) × 단면 넷 (열 · z ¼ · ½ · ¾ xy + y 가운데 xz) · 공동 천장 = 두 p99.8 max · 선형 · jet γ 1.6 ·
    컬러바 = 천장 침대 J_app 배수 눈금 + 절대값 부제 → PNG · SVG · 컬러바 PNG · SVG · 캡션 · CSV.
    배치 = 참 기하 (xy 정사각 · xz 폭/높이 = nx/nz · 같은 행 높이) · 열 제목 = 단면 (위 행) · 행 이름 = 침대 (왼쪽) · 모집단 밖 고체 =
    연회색 · 빈 곳 = 흰색 · 위 · 오른쪽 축선 없음 (보고자료 원칙)."""
    if bundle_a['channel'] != bundle_b['channel']:
        raise FigureRefused('FIG_CHANNEL', '두 침대의 채널이 다르다')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ceiling = max(bundle_a['p998_A_cm2'], bundle_b['p998_A_cm2'])
    ref = bundle_a if bundle_a['p998_A_cm2'] >= bundle_b['p998_A_cm2'] else bundle_b
    #  눈금 = 웹앱 컬러바와 같은 수 — 뷰어 `_focusTicks` 는 JSON field_scale.focus_top (field_scale 의 4 자리 반올림) 을 쓴다
    #  (옛 원고 S14 · S15 규약 · 같은 식 (p99.8 / vox_cm) / J_app → 같은 4 자리 값 · 위치 차이 = 반올림 몫뿐)
    ticks = focus_ticks(float(f"{ref['focus_exact']:.4g}"))
    fam = _font()
    plt.rcParams.update({'font.family': fam, 'font.size': 8, 'axes.spines.top': False, 'axes.spines.right': False,
                         'svg.fonttype': 'none'})
    names = ['z25', 'z50', 'z75', 'ymid']
    nx0, ny0, nz0 = (int(x) for x in bundle_a['shape'])
    r_xy, r_xz = nx0 / max(ny0, 1), nx0 / max(nz0, 1)
    fig = plt.figure(figsize=(7.4, 5.0))
    gs = fig.add_gridspec(2, 4, width_ratios=[r_xy, r_xy, r_xy, r_xz], hspace=0.18, wspace=0.30,
                          left=0.10, right=0.98, top=0.92, bottom=0.30)
    sym = r'J_\mathrm{e}' if ref['channel'] == 'electronic' else r'J_\mathrm{ion}'
    for row, bd in enumerate((bundle_a, bundle_b)):
        for col, nm in enumerate(names):
            sec = bd['sections'][nm]
            ax = fig.add_subplot(gs[row, col])
            img = _rgb_image(sec['J'], sec['pop'], sec['sid'], ceiling)
            vox = bd['vox']
            n0, n1 = sec['J'].shape[0], sec['J'].shape[1]
            ax.imshow(np.transpose(img, (1, 0, 2)), origin='lower', interpolation='nearest', extent=(0, n0 * vox, 0, n1 * vox))
            ax.locator_params(nbins=4)
            ax.xaxis.set_major_formatter(_tick_formatter())
            ax.yaxis.set_major_formatter(_tick_formatter())
            if row == 0:
                ax.set_title(_COL_TITLE[nm], fontsize=8.5)
            if row == 1:
                ax.set_xlabel('x (µm)')
            if col == 0:
                ax.set_ylabel(bd['label'] + '\ny (µm)')
            elif sec['axes'] == 'xz':
                ax.set_ylabel('z (µm)')
    cax = fig.add_axes([0.10, 0.15, 0.88, 0.035])
    title = ('$|' + sym + '|$ / $J_\\mathrm{app}$   (linear · jet γ ' + f'{GAMMA:g}' + ' · joint ceiling = p99.8 of '
             + ref['label'] + ')')
    sub = (f'ceiling = {ceiling:.3g} A cm$^{{-2}}$ at ΔV = 1 V (= ×{ref["focus_exact"]:.3g} J_app of {ref["label"]}) · '
           f'cell |J| = voxel faces + face-adjacent junctions only · transport test (no reaction)')
    _draw_colorbar(cax, ticks, title)
    fig.text(0.10, 0.06, sub, fontsize=7, color='#444444')
    png, svg = out_prefix + '.png', out_prefix + '.svg'
    fig.savefig(png, dpi=dpi, bbox_inches='tight', facecolor='white')
    fig.savefig(svg, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    cf = plt.figure(figsize=(5.6, 1.15))
    cax2 = cf.add_axes([0.03, 0.48, 0.94, 0.20])
    _draw_colorbar(cax2, ticks, title)
    cf.text(0.03, 0.02, sub, fontsize=6, color='#444444')
    cpng, csvg = out_prefix + '_colorbar.png', out_prefix + '_colorbar.svg'
    cf.savefig(cpng, dpi=dpi, bbox_inches='tight', facecolor='white')
    cf.savefig(csvg, bbox_inches='tight', facecolor='white')
    plt.close(cf)
    cap = out_prefix + '_caption.txt'
    with open(cap, 'w', encoding='utf-8') as f:
        f.write(f'# {FIGURE_VERSION} · {ref["channel"]} · 출처 {ref["field_source"]}\n')
        f.write(f'{MODEL_QUALIFIER}\n{CELL_J_SCOPE}\n')
        f.write(f'공동 천장 = 두 침대 p99.8 의 큰 쪽 = {ref["label"]} ({ceiling:.4g} A cm⁻² @ ΔV = 1 V · ×{ref["focus_exact"]:.4g} J_app) · '
                f'모집단 = 선택 상 ∩ 판에 닿는 도체 셀 3 차원 전수 · 선형 · jet γ {GAMMA:g} · 다른 침대 = 같은 천장 (≤ 1 · 클립 없음)\n')
        f.write('면 아닌 접합 간선 몫 (단면 k + ½ 을 건너는 전류 ÷ I_bot · 부호 합 / 절대 합):\n')
        for bd in (bundle_a, bundle_b):
            parts = [f"z {s['label']} (판 {s['plane_k']}): 부호 {_pct(s['signed'])} · 절대 {_pct(s['abs'])}" for s in bd['nonface_sections']]
            f.write(f"  {bd['label']}: " + ' / '.join(parts) + '\n')
        f.write('출처 블록 (침대 · 킷 · env 덮어쓰기 · payload 인자 · 실행 폴더 — capture 가 받은 그대로):\n')
        for bd in (bundle_a, bundle_b):
            f.write(f"  {bd['label']}: {_provenance_line(bd.get('provenance'))}\n")
        f.write('⚠ 공동 선형 천장은 한 침대의 좁은 꼬리가 다른 침대의 대비를 눌러 보이게 할 수 있다 (설계 §6 알려진 한계).\n')
    csvp = out_prefix + '_table.csv'
    with open(csvp, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['bed', 'channel', 'section', 'z_frac', 'plane_k', 'nonface_signed_over_I_bot', 'nonface_abs_over_I_bot',
                    'p998_A_cm2_per_V', 'J_app_A_cm2_per_V', 'focus_exact', 'ceiling_A_cm2_per_V', 'ceiling_bed'])
        for bd in (bundle_a, bundle_b):
            for s in bd['nonface_sections']:
                w.writerow([bd['label'], bd['channel'], s['label'], s['z_frac'], s['plane_k'], s['signed'], s['abs'],
                            bd['p998_A_cm2'], bd['j_mean_z_A_cm2'], bd['focus_exact'], ceiling, ref['label']])
        for bd in (bundle_a, bundle_b):
            for k, vv in (bd['tables'].get('class_share_interior_planes') or {}).items():
                w.writerow([bd['label'], bd['channel'], f'class_share:{k}', '', '', vv.get('mean'), '', '', '', '', '', ''])
    return {'png': png, 'svg': svg, 'colorbar_png': cpng, 'colorbar_svg': csvg, 'caption': cap, 'csv': csvp,
            'ceiling_A_cm2': ceiling, 'ref_label': ref['label'], 'ticks': ticks,
            'provenance': {bd['label']: bd.get('provenance') for bd in (bundle_a, bundle_b)}}


def _pct(x):
    return '—' if x is None else f'{100.0 * x:.2f} %'


def _provenance_line(p):
    """출처 블록 한 줄 — 킷 (준 그대로) · env K=V (준 순서) · payload 인자 · 실행 폴더.  없으면 표지."""
    if not isinstance(p, dict):
        return '출처 블록 없음 (capture 밖에서 만든 묶음)'
    env = p.get('env_overrides') or {}
    return (f"킷 {p.get('kit') if p.get('kit') is not None else '—'} · env "
            + (' · '.join(f'{k}={v}' for k, v in env.items()) if env else '덮어쓰기 없음')
            + f" · payload 인자 {' '.join(p.get('payload_argv') or []) or '—'} · 실행 폴더 {p.get('run_dir') or '—'}")


_ENV_NAME = re.compile(r'[A-Za-z_][A-Za-z0-9_]*\Z')


def parse_provenance(bed, channel, kit, env_items, payload_argv, run_dir):
    """capture 출처 블록 — 침대 이름 · 킷 경로 (준 그대로 + 절대 · 있어야 한다) · env 덮어쓰기 (K=V · 이름 규칙 · 같은 키 두 번 = 거부 ·
    값은 빈 글자도 그대로) · payload 인자 · 실행 폴더.  env 는 킷 러너가 payload 인자로 바꾸는 값이라 **기록만** 한다
    (같은 칸인지 = 자격 시험 · σ 비트)."""
    env = {}
    for it in env_items or ():
        if '=' not in it:
            raise FigureRefused('PROVENANCE_ENV', f'--env {it!r} — KEY=VALUE 꼴이 아니다')
        k, v = it.split('=', 1)
        if not _ENV_NAME.match(k):
            raise FigureRefused('PROVENANCE_ENV', f'--env {it!r} — 이름 {k!r} 이 환경 변수 이름 규칙 밖')
        if k in env:
            raise FigureRefused('PROVENANCE_ENV', f'--env {k} 가 두 번 (덮어쓰기 값이 하나여야 한다)')
        env[k] = v
    if kit is not None and not os.path.exists(kit):
        raise FigureRefused('PROVENANCE_KIT', f'--kit {kit!r} 없음')
    return {'bed': bed, 'channel': channel, 'kit': kit, 'kit_abs': (os.path.abspath(kit) if kit is not None else None),
            'env_overrides': env, 'payload_argv': [str(x) for x in payload_argv], 'run_dir': os.path.abspath(run_dir)}


# ═════════════════════════ CLI ═════════════════════════
def _summary_line(rd):
    ch = rd['checks']
    return ' · '.join(f"{k} {'통과' if v.get('ok') else '실패'}" for k, v in sorted(ch.items()))


def cmd_capture(a, payload_argv):
    prov = parse_provenance(a.bed, a.channel, a.kit, a.env, payload_argv, a.run_dir)    # payload 를 돌리기 전에 (거부 = 아무것도 안 씀)
    os.makedirs(a.out_dir, exist_ok=True)
    prefix = os.path.join(a.out_dir, f'{a.bed}_{a.channel}')
    raw = prefix + '_payload_raw.json'
    log = a.log or (prefix + '_payload.log')
    calls, maps = run_payload_capture(payload_argv, a.run_dir, out_json=raw, log_path=log, scripts_dir=a.payload_scripts_dir)
    cap = pick_electronic(calls, maps) if a.channel == 'electronic' else pick_ionic(calls)
    del calls, maps
    if a.no_qualify:
        qual = {'ok': None, 'status': 'not_run', 'why': '--no-qualify — 자격 시험 없음 = 개발 자료 (판정 · 원고 그림 아님)'}
    else:
        if not a.expect_arm_json:
            raise FigureRefused('QUALIFY_REQUIRED', '--expect-arm-json (같은 칸 원 런 팔 JSON) 또는 --no-qualify (개발 자료) 를 준다')
        qual = qualify(cap, a.expect_arm_json)
    rd = read_electronic(cap) if a.channel == 'electronic' else read_ionic(cap)
    base = None
    if a.base_payload:
        with open(a.base_payload, encoding='utf-8') as f:
            base = json.load(f)
    elif os.path.isfile(raw):
        with open(raw, encoding='utf-8') as f:
            base = json.load(f)
    data = payload_json(rd, base=base, label=a.bed, max_points=a.field_max_points, qualification=qual, provenance=prov)
    with open(prefix + '_payload.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False)
    save_bundle(section_bundle(rd, a.bed, provenance=prov), prefix)
    with open(prefix + '_read.json', 'w', encoding='utf-8') as f:
        json.dump(_jsonable({'version': FIGURE_VERSION, 'bed': a.bed, 'channel': a.channel, 'field_source': rd['field_source'],
                             'provenance': prov,
                             'qualification': qual, 'checks': rd['checks'], 'tables': rd['tables'],
                             'planes': {k: rd['planes'][k] for k in ('I_plane', 'bot_above', 'top_below', 'R', 'err', 'tol',
                                                                     'nonface_signed', 'nonface_abs') if k in rd['planes']},
                             'nonface_sections': _nonface_sections(rd['planes'], rd['shape'], rd['vox'], rd['z_bot_um'],
                                                                   rd['z_top_um']),
                             'cell_j_scope': CELL_J_SCOPE, 'model_qualifier': MODEL_QUALIFIER,
                             'payload_argv': list(payload_argv), 'run_dir': os.path.abspath(a.run_dir)}),
                  f, ensure_ascii=False, indent=1)
    print(f'[{a.bed} · {a.channel}] 자격 {qual["status"]} · {_summary_line(rd)} → {prefix}_payload.json · _cellJ.npz · _read.json')
    return 0


def cmd_figure(a):
    ba, bb = load_bundle(a.a), load_bundle(a.b)
    out = render_figure(ba, bb, a.out, dpi=a.dpi)
    print(f"그림 → {out['png']} · {out['svg']} · 컬러바 · 캡션 · 표 (천장 침대 = {out['ref_label']})")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    payload_argv = []
    if '--' in argv:
        i = argv.index('--')
        argv, payload_argv = argv[:i], argv[i + 1:]
    ap = argparse.ArgumentParser(description='Rint ② 전류밀도 그림 — 원장 읽기 · 그림 · 웹앱 payload (설계 rint2_current_density_figure_design_20261129)')
    sp = ap.add_subparsers(dest='cmd', required=True)
    c = sp.add_parser('capture', help='payload 를 이 프로세스에서 돌려 해를 붙잡고 읽는다 (인자 = -- 뒤 payload 인자 그대로)')
    c.add_argument('--bed', required=True, help='침대 이름 (SBE · DBE · arm1 · arm2 …) — 산출물 이름 앞머리 · 그림 행 이름 · 출처 블록')
    c.add_argument('--channel', required=True, choices=('electronic', 'ionic'))
    c.add_argument('--run-dir', required=True, help='payload 를 돌릴 폴더 (봉인 R 단위 팔과 같은 입력 · 상대 경로 기준)')
    c.add_argument('--kit', default=None, help='킷 경로 (출처 블록에 준 그대로 + 절대 경로 · 있어야 한다 · 예: 부록 팔 arm2 = 새 킷)')
    c.add_argument('--env', action='append', default=[], metavar='KEY=VALUE',
                   help='킷 러너 env 덮어쓰기 (출처 블록에 그대로 · 여러 번 · 예: arm1 = SIGMA_SDCP_OVERRIDE=0) — 기록만 '
                        '(payload 인자로의 변환은 -- 뒤 인자 · 같은 칸 확인 = 자격 시험)')
    c.add_argument('--out-dir', required=True)
    c.add_argument('--expect-arm-json', help='같은 칸 원 런 팔 JSON (자격 시험 = σ 비트 같음 · 다르면 그림 없음)')
    c.add_argument('--no-qualify', action='store_true', help='자격 시험 없이 (개발 자료 표지 · 판정 · 원고 그림 아님)')
    c.add_argument('--base-payload', help='필드를 붙일 payload JSON (이온을 전자 payload 에 붙일 때) · 없으면 이 런의 payload')
    c.add_argument('--field-max-points', type=int, default=FIELD_MAX_POINTS)
    c.add_argument('--log')
    c.add_argument('--payload-scripts-dir', default=None, help='payload 모듈 폴더 (시험용 · 기본 = 이 리포 scripts)')
    f = sp.add_parser('figure', help='두 침대 단면 묶음 → 그림 (설계 §4 규약)')
    f.add_argument('--a', required=True, help='첫 침대 묶음 앞머리 (OUT/SBE_electronic)')
    f.add_argument('--b', required=True, help='둘째 침대 묶음 앞머리 (OUT/DBE_electronic)')
    f.add_argument('--out', required=True, help='그림 앞머리')
    f.add_argument('--dpi', type=int, default=300)
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'capture':
            return cmd_capture(a, payload_argv)
        return cmd_figure(a)
    except FigureRefused as e:
        print(f'거부 — {e}' + (f' (실패 검사 {e.failed})' if e.failed else ''), file=sys.stderr)
        return 3


if __name__ == '__main__':
    sys.exit(main())
