#!/usr/bin/env python3
"""Li₂S 양극 도핑 0 단계 — kgy 계산 구동기 (S0-1 UMA 이완 · 고르기 · E2 · 앞방향 11 구조 + QE scf 입력 / S0-2 QE scf 회수 /
S0-3 UMA NEB — 탈출 · 첫 껍질 · 먼 경로 · E3 줄 · G0 ⑥ 고르기).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json ·
 봉인 매니페스트 db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json · 블록 노트 kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md ·
 S0-3 블록 노트 kb/projects/li2s_stage0_s03_kgy_blocks_2026_12_17.md)

  python3 tools/doping/li2s_stage0_run.py --selftest
  python3 tools/doping/li2s_stage0_run.py plan  --expect-seal <봉인>
  python3 tools/doping/li2s_stage0_run.py check --expect-seal <봉인> [--qe-out <pw.x 머리 출력>] [--uma-load] [--write-sw F]
  python3 tools/doping/li2s_stage0_run.py init  --expect-seal <봉인> --run R
  python3 tools/doping/li2s_stage0_run.py uma   --expect-seal <봉인> --run R --shard i/n      [GPU · UMA]
  python3 tools/doping/li2s_stage0_run.py picks --expect-seal <봉인> --run R                  [GPU · UMA 조금]
  python3 tools/doping/li2s_stage0_run.py qe-check   --expect-seal <봉인> --run R --role ROLE  (0 끝 · 2 끝났는데 나쁨 · 3 없음/덜 끝남)
  python3 tools/doping/li2s_stage0_run.py qe-collect --expect-seal <봉인> --run R
  python3 tools/doping/li2s_stage0_run.py status     --expect-seal <봉인> --run R [--write-verdict]   (S0-3 폴더면 S0-3 판정 줄)
  python3 tools/doping/li2s_stage0_run.py export     --expect-seal <봉인> --run R --out DIR           (S0-3 폴더면 S0-3 묶음)
  S0-3 (원자료 K = 회수된 S0 묶음 · H = 그 SHA256SUMS 의 sha256 — 블록이 박는다):
  python3 tools/doping/li2s_stage0_run.py neb-plan    --expect-seal <봉인> --src K --src-sums H [--expect-plan SPEC]   (검사 · CPU)
  python3 tools/doping/li2s_stage0_run.py neb-init    --expect-seal <봉인> --src K --src-sums H --run R [--expect-plan SPEC]
  python3 tools/doping/li2s_stage0_run.py neb         --expect-seal <봉인> --src K --src-sums H --run R --shard i/n   [GPU · UMA]
  python3 tools/doping/li2s_stage0_run.py neb-collect --expect-seal <봉인> --src K --src-sums H --run R

하는 일 (결정은 카드 · 봉인 매니페스트 · 블록 노트의 '결과 전 기준' 에 있다 — 여기서 새로 정하지 않는다):
  · 묶음 다섯 (봉인 3×3×3 셀 · host.uma 격자) — CuI = Cu 8c + I 4a + 공공 1 (전수 105) · Zr8c = Zr 8c + 공공 3 (전수 1,248) ·
    Zr4b = Zr 4b + 공공 4 (문법 846) · Se = Se 4a (1) · 무도핑 Li₅₄S₂₇ (1). 배치 목록은 봉인 열거 계획 (expected_orbits_for_family) 에서 낸다.
  · uma: 배치마다 li2s_screen.uma_relax (FIRE · fmax · 걸음 = 매니페스트 uma_relax · 고정 셀) → 자리 검사 → 형식 있는 에너지 ·
    JSONL 한 줄 (바로 flush · fsync) · 다시 돌면 같은 봉인의 기록만 건너뛴다 (덮어쓰지 않는다).
  · picks: pick_cstar 로 C* · 둘째 (빠진 · 실패한 배치가 하나라도 있으면 멈춤 — QE 입력을 안 쓴다) → C* 의 공공마다 far_site 로
    풀어낸 상태 이완 → e2_record → 앞방향 11 구조 (UMA 단일점 힘 · local = D07 · geometry_hash) → PP 해시 확인 → QE scf 입력 11.
  · qe-check · qe-collect: pw.x 출력 (마지막 PWSCF 실행) 을 판정 — 판 = 봉인 · GPU 줄 · 원자 수 · 좌표 = 입력 · 수렴 · '!' 하나 ·
    힘 nat 줄 (Ry/au → eV/Å) · JOB DONE → G0 앞방향 행 (gate_g0 형식) · 벽시계.
  · S0-3 (카드 §2 E3 · §4 G0 ⑥ · §11 UMA_NEB): 회수된 S0 묶음 (지문 = 블록) 의 C* · 풀어낸 상태를 출발점으로 —
    경로 계획 = (나) 탈출 li2s_orbits.escape_hops (D04) · li2s_screen.expected_escape_hops_for_orbit 와 대조 /
    (가) 첫 껍질 first_shell_hops (8c 만 있는 묶음은 정의 안 됨 · 기록만) / (다) 먼 far_hop (풀어낸 상태에서 옮긴 공공) ·
    경로마다 끝점 이완 (매니페스트 uma_relax · 이미 이완된 시작 구조는 FIRE 0 걸음) → 자리 검사 → li2s_screen.uma_neb
    (매니페스트 uma_neb · D01–D03 · D02 띠 fmax 는 봉인된 D02 글에서) → neb_profile → JSONL 한 줄 (바로 flush · fsync) ·
    다시 돌면 같은 봉인 · 원자료 · 계획의 기록은 건너뛴다 (failed 기록도 기록이다 — 다시 안 돈다) ·
    실패 경로 (끝점 이완 미수렴 · NEB 미수렴 · 판독 실패) 는 failed 로 적고 다음 경로로 간다 (S0-1 U 단계와 같은 꼴 · 12-17) ·
    neb-collect = 기록으로 곡선 판독을 다시 셈 → e3_summary (묶음마다 · failed 는 그대로 번진다) · G0 ⑥ 고르기 (Zr 상태 = 원자료
    qe_collect 의 DFT 단일점 · pick_lower_state · 홉 = lowest_escape — 그 상태 · Cu/I 의 탈출 홉이 다 ok 일 때만) → neb_collect/ 를 쓰고,
    실패 경로가 있거나 고르기가 안 되면 그 뒤에 멈춘다 (멈춤 자리 C — 사용자 결정 · 다시 붙여도 같은 자리).

⛔ 이 도구가 못 하는 것
  · G0 판정을 내지 않는다 — 역방향 8 (E4 이온 이완 4 · NEB 끝점 4) 은 S0-4 · S0-5 뒤다. qe-collect 는 gate_g0 에 앞방향 행만 넣어
    '구조 검사 통과/거부' 만 남기고 값 · 통과 여부는 버린다.
  · UMA 이완의 물리 (FIRE 가 국소 최소에 머무는지 · 검색이 전역 최소를 찾았는지) 를 보증하지 않는다 — E2 > 0 이면 '검색 불완전' 표지를 남길 뿐.
  · pw.x 를 돌리지 않는다 (러너 run_li2s_stage0_kgy.sh 가 돌린다) · GPU 가 비었는지 보지 않는다 (러너의 몫).
  · 실제 UMA · QE 수치는 selftest 가 못 본다 — selftest 는 장난감 격자 계산기 (_ToyLattice) · 가짜 fairchem 모듈 · 가짜 QE 출력 위에서 돈다.
  · fairchem 이 체크포인트를 hf_hub_download 밖의 길로 열면 '연 파일을 하나로 못 잡았다' 로 멈춘다 (조용히 넘어가지 않는다 — 그 길은 모른다).
  · QE 출력 형식이 7.4.1 과 다르면 (줄 모양이 바뀌면) '덜 끝남/나쁨' 으로 읽고 멈춘다 — 다른 판을 해석하려 하지 않는다.
  · S0-3: NEB 가 수렴한 곡선이 진짜 최소 에너지 경로인지 · 끝점 이완이 가장 깊은 분지에 들었는지 보증하지 않는다 (안장점 하나 ·
    구경꾼 0.8 Å 검사와 자리 검사만) · 장벽의 크기를 판정하지 않는다 (G0 ⑥ 숫자 판정은 S0-5 DFT NEB 뒤 · 문턱은 판독기 gate_g0) ·
    협동 이동 (Li 여럿이 같이 뛰는 길) 을 찾지 않는다 · 상 수 · CI 차례 · 접선은 li2s_screen.uma_neb 가 정하므로 매니페스트가
    그와 다르면 멈출 뿐 다른 꼴을 돌리지 않는다 · watch 의 걸음 · fmax · CI 표시는 FIRE 로그 줄을 읽은 것이다 (기록 값은 uma_neb 가 준다).
"""
from __future__ import annotations

import argparse
import copy
import glob
import gzip
import hashlib
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import li2s_screen as S  # noqa: E402  (tools/cascade · tools/sei 경로도 여기서 잡힌다)
import li2s_orbits as O  # noqa: E402
import build_neb_inputs as BN  # noqa: E402
from ase.calculators.calculator import Calculator, all_changes  # noqa: E402

ROOT = S.ROOT
MANIFEST_REL = 'db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json'
PSEUDO_REL = 'db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo'
SHELL_REL = 'db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia/mp/manifest_shell.json'
SCHEMA_RUN = 'li2s_s0_run/v1'
SCHEMA_REC = 'li2s_s0_uma/v1'
SCHEMA_FWD = 'li2s_s0_forward/v1'
RY_EV = 13.605693122994
RYB_EVA = RY_EV / S.BOHR_TO_A          # 1 Ry/bohr → eV/Å
SP_RELAX_TOL_EV = 0.01                 # 앞방향 UMA 단일점 ↔ 이완 기록 에너지 (같은 구조인지 보는 문턱)
QE_POS_TOL_A = 1e-4                    # pw.x 가 읽은 좌표 · 축 ↔ 입력 (QE 는 alat 단위 7 자리로 찍는다)
POS_DEC = 6                            # 좌표 기록 자리 (Å)
CK_NAME = 'uma-s-1p1'
TOOL_SHA16 = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16]

FAMILIES = {
    'undoped': dict(site='4a', k_v=0, dopant='S', anion=None, state='undoped', roster=None, comp_role='undoped'),
    'Se': dict(site='4a', k_v=0, dopant='Se', anion=None, state='Se', roster=('Se', '4a', 0), comp_role='Se_cstar'),
    'CuI': dict(site='8c+4a', k_v=1, dopant='Cu', anion='I', state='CuI', roster=('Cu+I', '8c+4a', 1), comp_role='CuI_cstar'),
    'Zr8c': dict(site='8c', k_v=3, dopant='Zr', anion=None, state='8c', roster=('Zr', '8c', 3), comp_role='Zr8c_cstar'),
    'Zr4b': dict(site='4b', k_v=4, dopant='Zr', anion=None, state='4b', roster=('Zr', '4b', 4), comp_role='Zr4b_cstar'),
}
FAMILY_ORDER = ('undoped', 'Se', 'CuI', 'Zr8c', 'Zr4b')
VAC_FAMILIES = ('CuI', 'Zr8c', 'Zr4b')
EXPECTED_N = {'undoped': 1, 'Se': 1, 'CuI': 105, 'Zr8c': 1248, 'Zr4b': 846}
REL_TOTAL = sum(FAMILIES[f]['k_v'] for f in VAC_FAMILIES)
FORWARD = (('CuI_cstar', 'CuI', 'cstar'), ('CuI_second', 'CuI', 'second'), ('CuI_released', 'CuI', 'released'),
           ('Zr8c_cstar', 'Zr8c', 'cstar'), ('Zr8c_second', 'Zr8c', 'second'), ('Zr8c_released', 'Zr8c', 'released'),
           ('Zr4b_cstar', 'Zr4b', 'cstar'), ('Zr4b_second', 'Zr4b', 'second'), ('Zr4b_released', 'Zr4b', 'released'),
           ('Se_cstar', 'Se', 'cstar'), ('undoped', 'undoped', 'cstar'))
assert tuple(r for r, _, _ in FORWARD) == S.G0_FORWARD_ROLES


class Stop(RuntimeError):
    """멈춤 — 사용자 결정이 필요한 자리 (계속 가지 않는다)."""


# ---------------------------------------------------------------- 작은 도구
def _fin(x):
    """유한한 숫자면 float · 아니면 None (없는 값을 0 으로 두지 않는다)."""
    if x is None or isinstance(x, bool):
        return None
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def _f3(x):
    return '—' if _fin(x) is None else f'{x:.3f}'


def _fin_mat(m):
    if m is None:
        return None
    a = np.asarray(m, float)
    return a.tolist() if a.size and np.isfinite(a).all() else None


def _round_pos(P):
    return [[float(round(float(c), POS_DEC)) + 0.0 for c in row] for row in np.asarray(P, float)]


def _clean_tv(tv):
    out = {}
    for k, v in tv.items():
        out[k] = _fin(v) if isinstance(v, float) else v
    return out


def composition(symbols):
    out = {}
    for s in symbols:
        out[s] = out.get(s, 0) + 1
    return out


def geometry_hash(cell, symbols, positions):
    """같은 기하 = 같은 해시 (셀 · 원소 순서 · 좌표 1e-6 Å 반올림) — UMA 행 · DFT 행 · 에너지 행을 묶는 열쇠."""
    payload = {'cell_A': [[float(round(float(c), POS_DEC)) + 0.0 for c in r] for r in np.asarray(cell, float)],
               'symbols': [str(s) for s in symbols],
               'positions_A': [[float(round(float(c), POS_DEC)) + 0.0 for c in r] for r in np.asarray(positions, float)]}
    return hashlib.sha256(S._canon_json(payload)).hexdigest()


def _rel(p):
    """화면용 — 홈을 ~ 로 줄인다 (주소 · 계정은 찍지 않는다)."""
    home = os.path.expanduser('~')
    p = os.path.abspath(str(p))
    return '~' + p[len(home):] if home and p.startswith(home + os.sep) else p


def append_jsonl(path, rec):
    line = json.dumps(rec, ensure_ascii=False, allow_nan=False)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'a', encoding='utf-8') as fh:
        fh.write(line + '\n')
        fh.flush()
        os.fsync(fh.fileno())


def _write_json(path, obj):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=1, allow_nan=False)
        fh.write('\n')


def _read_json(path):
    try:
        return S._load(path)
    except (OSError, ValueError) as e:
        raise Stop(f'{_rel(path)} 를 못 읽었다 ({e})')


# ---------------------------------------------------------------- 봉인 · 계획
def load_context(expect_seal, manifest_path=None, shell_path=None, pseudo_dir=None):
    """봉인 매니페스트 → 실행에 쓰는 값. 봉인이 없거나 · 블록이 기대한 봉인과 다르거나 · 검증이 실패하면 Stop."""
    if not isinstance(expect_seal, str) or not re.fullmatch(r'[0-9a-f]{64}', expect_seal):
        raise Stop(f'--expect-seal 은 64 자리 소문자 16진 (sha256) 이어야 한다 ({expect_seal!r})')
    mp = manifest_path or os.path.join(ROOT, MANIFEST_REL)
    sp = shell_path or os.path.join(ROOT, SHELL_REL)
    pd = pseudo_dir or os.path.join(ROOT, PSEUDO_REL)
    m = _read_json(mp)
    seal = (m.get('seal') or {}).get('sha256')
    if not seal:
        raise Stop('봉인 안 된 매니페스트 — 0 단계 계산을 돌리지 않는다 (봉인 뒤에만)')
    if seal != expect_seal:
        raise Stop(f'매니페스트 봉인 {str(seal)[:12]}… ≠ 블록이 기대한 봉인 {expect_seal[:12]}… — 다른 판이라 돌리지 않는다')
    try:
        got = S.verify_official_seal(m, sp, pd, root=ROOT)
    except (S.ReadoutRefused, ValueError, KeyError, TypeError, OSError) as e:
        raise Stop(f'봉인 검증 실패 — {e}')
    if got != expect_seal:
        raise Stop(f'봉인 검증 해시 {got[:12]}… ≠ 기대 {expect_seal[:12]}…')
    ur = m.get('uma_relax') or {}
    if ur.get('optimizer') != 'FIRE':
        raise Stop(f"uma_relax.optimizer {ur.get('optimizer')!r} — 이 구동기는 FIRE 만 안다 (li2s_screen.uma_relax)")
    dec = S.decisions_from_manifest(m)
    local_mode = S.need(dec, 'D07')['local']
    if (m.get('enumeration') or {}).get('n_cap') != O.N_CAP:
        raise Stop(f"enumeration.n_cap {(m.get('enumeration') or {}).get('n_cap')!r} ≠ 도구 N_CAP {O.N_CAP}")
    sw = m['software']
    ck = sw['uma_checkpoint']
    if ck.get('name') != CK_NAME or ck.get('task') != 'omat':
        raise Stop(f"체크포인트 {ck.get('name')!r}/{ck.get('task')!r} — 카드는 uma-s-1p1/omat")
    files = (m.get('pseudopotentials') or {}).get('files') or {}
    pool = {el: info['file'] for el, info in files.items()}
    pp_sha = {el: info['sha256'] for el, info in files.items()}
    if sorted(pool) != sorted(['Li', 'S', 'Zr', 'Cu', 'I', 'Se']):
        raise Stop(f'PP 원소 {sorted(pool)} — 여섯 (Li S Zr Cu I Se) 이어야')
    host = S._sealed_uma_host_3x3x3(m['host']['uma'])
    return {'m': m, 'seal': seal, 'fmax': float(ur['fmax_eV_A']), 'steps': int(ur['steps']), 'dec': dec,
            'local_mode': local_mode, 'sw': {'fairchem': sw['fairchem'], 'ase': sw['ase'], 'qe': sw['qe']},
            'ck_sha': ck['sha256'], 'ck_file': ck['file'], 'pool': pool, 'pp_sha': pp_sha, 'pseudo_dir': pd,
            'a_uma': float(host['a_conv_A']), 'cell_A': np.asarray(host['cell_A'], float)}


_EXP_CACHE = {}
_FAM_CACHE = {}


def expected_orbits(name):
    if name not in _EXP_CACHE:
        f = FAMILIES[name]
        _EXP_CACHE[name] = ['undoped'] if name == 'undoped' else S.expected_orbits_for_family(f['site'], f['k_v'])
    return list(_EXP_CACHE[name])


def family_obj(name):
    if name not in _FAM_CACHE:
        f = FAMILIES[name]
        kind = '8c' if f['site'] == '8c+4a' else f['site']
        _FAM_CACHE[name] = O.Family(S._cell(3), kind, f['k_v'], anion=bool(f['anion']))
    return _FAM_CACHE[name]


def family_plan(ctx):
    """봉인 열거 계획 → 묶음별 배치 목록. 매니페스트 roster 의 n_searched · 카드 수 (EXPECTED_N) 와 다르면 Stop."""
    roster = (ctx['m'].get('enumeration') or {}).get('roster') or []
    out = {}
    for name in FAMILY_ORDER:
        f = FAMILIES[name]
        exp = expected_orbits(name)
        if f['roster']:
            el, site, kv = f['roster']
            rows = [r for r in roster if r.get('group') == 'ref' and r.get('element') == el and r.get('site') == site and r.get('k_V') == kv]
            if len(rows) != 1:
                raise Stop(f'{name}: 매니페스트 roster 에 기준 묶음 ({el} {site} k_V={kv}) 이 {len(rows)} 개')
            if rows[0].get('n_searched') != len(exp):
                raise Stop(f"{name}: roster n_searched {rows[0].get('n_searched')} ≠ 열거 계획 {len(exp)}")
        if len(exp) != EXPECTED_N[name]:
            raise Stop(f'{name}: 열거 계획 {len(exp)} 개 ≠ 카드 {EXPECTED_N[name]} 개')
        out[name] = exp
    return out


def orbit_xv(name, oid):
    if name == 'undoped':
        if oid != 'undoped':
            raise Stop(f'무도핑 배치 이름은 undoped ({oid!r})')
        return (), ()
    f = FAMILIES[name]
    try:
        _, x, v = S.parse_and_verify_orbit_id(oid, f['site'], f['k_v'])
    except ValueError as e:
        raise Stop(f'{name}: orbit_id {oid!r} — {e}')
    return tuple(int(i) for i in x), tuple(int(i) for i in v)


def build(ctx, name, x, v):
    """배치 → (Atoms · 자리표). 셀은 봉인 host.uma 3×3×3 그대로 (다르면 Stop)."""
    f = FAMILIES[name]
    at, smap = O.build_atoms(family_obj(name), x, v, ctx['a_uma'], f['dopant'], anion=f['anion'])
    if not np.allclose(at.cell.array, ctx['cell_A'], atol=1e-9, rtol=0):
        raise Stop(f'{name}: 만든 셀이 봉인 host.uma 3×3×3 셀과 다르다')
    return at, [tuple(s) for s in smap]


def defect_sites(smap, symbols, v):
    dop = [i for i, s in enumerate(symbols) if s not in ('Li', 'S')]
    return [[smap[i][0], int(smap[i][1])] for i in dop], [['8c', int(i)] for i in sorted(v)]


def site_check_pos(ctx, pos, smap, syms):
    dop = [i for i, s in enumerate(syms) if s not in ('Li', 'S')]
    return S.site_check(np.asarray(pos, float), S._cell(3), ctx['a_uma'], smap, dop, symbols=syms, cell_A=ctx['cell_A'])


# ---------------------------------------------------------------- UMA (체크포인트 · 판)
_SEEN = []


def _spy(fn):
    if getattr(fn, '_li2s_spy', False):
        return fn

    def g(*a, **k):
        p = fn(*a, **k)
        _SEEN.append(os.path.abspath(str(p)))
        return p
    g._li2s_spy = True
    return g


def check_versions(ctx, version_fn=None):
    """fairchem-core · ase 판 = 봉인 software (설치된 배포판 메타데이터로 본다)."""
    if version_fn is None:
        from importlib.metadata import version as version_fn
    got = {}
    for dist, key in (('fairchem-core', 'fairchem'), ('ase', 'ase')):
        try:
            got[key] = version_fn(dist)
        except Exception as e:  # PackageNotFoundError 등
            raise Stop(f'{dist} 판을 못 읽었다 ({type(e).__name__}) — 봉인 {ctx["sw"][key]}')
        if got[key] != ctx['sw'][key]:
            raise Stop(f'{dist} {got[key]} ≠ 봉인 {ctx["sw"][key]} — 판이 달라 돌리지 않는다')
    return got


def load_calc_checked(ctx, device='cuda', version_fn=None):
    """UMA 계산기 — 판 · HF_HUB_OFFLINE · fairchem 이 실제로 연 체크포인트 (.pt 하나 · 해시 = 봉인) 를 본 뒤에만 준다."""
    got = check_versions(ctx, version_fn)
    if os.environ.get('HF_HUB_OFFLINE') != '1':
        raise Stop('HF_HUB_OFFLINE=1 이 아니다 — 체크포인트를 새로 받지 않게 끄고 돈다')
    if device == 'cuda':
        import torch
        if not torch.cuda.is_available():
            raise Stop('CUDA 가 안 보인다 — UMA 를 CPU 로 돌리지 않는다')
    import huggingface_hub as hh
    hh.hf_hub_download = _spy(hh.hf_hub_download)
    try:
        import huggingface_hub.file_download as fd
        fd.hf_hub_download = _spy(fd.hf_hub_download)
    except ImportError:
        pass
    del _SEEN[:]
    calc = S.load_uma(device, 'omat')
    pts = sorted({p for p in _SEEN if p.endswith('.pt')})
    if len(pts) != 1:
        raise Stop(f'fairchem 이 연 체크포인트 파일을 하나로 못 잡았다 ({len(pts)} 개) — 어느 가중치인지 몰라 멈춘다')
    if S._sha256_file(pts[0]) != ctx['ck_sha']:
        raise Stop('fairchem 이 연 체크포인트 해시가 봉인과 다르다 — 돌리지 않는다')
    home = os.path.expanduser('~')
    rel = os.path.relpath(pts[0], home)
    info = {'fairchem': got['fairchem'], 'ase': got['ase'], 'checkpoint_sha256': ctx['ck_sha'],
            'checkpoint_rel_home': None if rel.startswith('..') else rel,
            'checkpoint_matches_sealed_path': ('~/' + rel) == ctx['ck_file']}
    return calc, info


# ---------------------------------------------------------------- 기록 (JSONL)
def make_record(ctx, name, role, oid, x, v, syms, pos, rr, sc, energy, wall, shard, extra=None):
    rec = {'schema': SCHEMA_REC, 'manifest_sha256': ctx['seal'], 'family': name, 'role': role, 'orbit_id': oid,
           'X': [int(i) for i in x], 'V': [int(i) for i in v], 'state': energy['status'],
           'reconstructed': bool(sc['reconstructed']), 'energy': _clean_tv(energy),
           'converged': bool(rr['converged']), 'n_steps': int(rr['n_steps']), 'fmax_final': _fin(rr.get('fmax_final')),
           'P_GPa': _fin(rr.get('P_GPa')), 'stress_GPa': _fin_mat(rr.get('stress_GPa')), 'wall_s': round(float(wall), 3),
           'site': {'reasons': [str(r)[:300] for r in sc.get('reasons', [])][:10], 'max_disp_A': _fin(sc.get('max_disp_A')),
                    'dopant_disp_A': {str(k): _fin(d) for k, d in (sc.get('dopant_disp_A') or {}).items()}},
           'nat': len(syms), 'symbols': [str(s) for s in syms], 'positions_A': _round_pos(pos),
           'shard': shard, 'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')}
    if extra:
        rec.update(extra)
    validate_record(ctx, rec, 'new')
    return rec


def relax_one(ctx, calc, name, oid, x, v, role, shard, extra=None):
    atoms, smap = build(ctx, name, x, v)
    t0 = time.monotonic()
    rr = S.uma_relax(atoms, calc, fmax=ctx['fmax'], steps=ctx['steps'], cell_filter=False)
    wall = time.monotonic() - t0
    syms = atoms.get_chemical_symbols()
    pos = _round_pos(atoms.positions)
    sc = site_check_pos(ctx, pos, smap, syms)
    energy = S.apply_site_check(rr['energy'], sc)
    return make_record(ctx, name, role, oid, x, v, syms, pos, rr, sc, energy, wall, shard, extra)


def validate_record(ctx, rec, where):
    """기록 한 줄 — 형식 · 봉인 · 묶음 · 배치 이름 정규형 · 에너지 형식 · 조성 · 좌표."""
    if not isinstance(rec, dict) or rec.get('schema') != SCHEMA_REC:
        raise Stop(f'{where}: 기록 형식이 아니다')
    if rec.get('manifest_sha256') != ctx['seal']:
        raise Stop(f"{where}: 다른 봉인의 기록 ({str(rec.get('manifest_sha256'))[:12]}…) — 섞지 않는다 (사용자 결정)")
    name, role, oid = rec.get('family'), rec.get('role'), rec.get('orbit_id')
    if name not in FAMILIES or role not in ('enum', 'released') or (role == 'released' and name not in VAC_FAMILIES):
        raise Stop(f'{where}: 묶음/역할 {name!r}/{role!r}')
    try:
        x, v = tuple(int(i) for i in rec['X']), tuple(int(i) for i in rec['V'])
        if name == 'undoped':
            if oid != 'undoped' or x or v:
                raise ValueError('무도핑은 undoped · X · V 없음')
        elif family_obj(name).orbit_id(x, v) != oid:
            raise ValueError('X · V 의 정규 궤도가 orbit_id 와 다르다')
    except (KeyError, TypeError, ValueError) as e:
        raise Stop(f'{where}: 배치 {oid!r} — {e}')
    if role == 'enum' and oid not in _expected_set(name):
        raise Stop(f'{where}: {name} 열거 계획에 없는 배치 {oid!r}')
    try:
        S.check(rec['energy'])
    except (KeyError, S.TypedError) as e:
        raise Stop(f'{where}: 에너지 형식 — {e}')
    if rec['energy'].get('unit') != 'eV/cell' or rec.get('state') != rec['energy']['status']:
        raise Stop(f'{where}: 에너지 단위 · 상태 불일치')
    if not isinstance(rec.get('reconstructed'), bool):
        raise Stop(f'{where}: reconstructed 가 참/거짓이 아니다')
    if rec['reconstructed'] and rec['state'] == 'ok':
        raise Stop(f'{where}: 자리가 바뀌었는데 상태가 ok')
    if rec['state'] == 'flagged' and not rec['reconstructed']:
        raise Stop(f'{where}: 표지가 있는데 자리 바뀜이 아니다 (이 단계의 표지는 site_reconstructed 뿐)')
    syms, pos = rec.get('symbols'), rec.get('positions_A')
    if not isinstance(syms, list) or not isinstance(pos, list) or rec.get('nat') != len(syms) or len(pos) != len(syms):
        raise Stop(f'{where}: 원자 수 · 기호 · 좌표 길이 불일치')
    if composition(syms) != S.G0_ROLE_COMPOSITION[FAMILIES[name]['comp_role']]:
        raise Stop(f"{where}: 조성 {composition(syms)} ≠ {name} 기대 {S.G0_ROLE_COMPOSITION[FAMILIES[name]['comp_role']]}")
    P = np.asarray(pos, float)
    if P.shape != (len(syms), 3) or not np.isfinite(P).all():
        raise Stop(f'{where}: 좌표가 (nat, 3) 유한 배열이 아니다')
    if _fin(rec.get('wall_s')) is None or rec['wall_s'] < 0:
        raise Stop(f'{where}: wall_s')


_EXP_SETS = {}


def _expected_set(name):
    if name not in _EXP_SETS:
        _EXP_SETS[name] = frozenset(expected_orbits(name))
    return _EXP_SETS[name]


def read_jsonl(ctx, path, tolerate_tail=False, validate=None):
    """JSONL 기록 → 목록. 잘린 마지막 줄은 멈춤 (tolerate_tail=True 면 그 줄만 건너뜀 — 다른 조각이 쓰는 중일 때).
    validate = 줄마다 검사 (기본 validate_record — S0-3 경로 기록은 validate_neb_record 를 묶어 준다)."""
    if not os.path.exists(path):
        return []
    with open(path, 'rb') as fh:
        data = fh.read()
    if not data:
        return []
    lines = data.split(b'\n')
    tail = lines.pop()
    if tail:
        if not tolerate_tail:
            raise Stop(f'{_rel(path)}: 마지막 줄이 잘렸다 (줄바꿈 없음 · {len(tail)} 바이트) — 노트 \'다시 붙는 법\' 의 잘린 줄 옮기기')
    out = []
    for n, raw in enumerate(lines, 1):
        where = f'{os.path.basename(path)}:{n}'
        try:
            rec = json.loads(raw.decode('utf-8'), object_pairs_hook=S._no_duplicate_keys)
        except ValueError as e:
            raise Stop(f'{where}: JSON 오류 ({e})')
        (validate or validate_record)(ctx, rec, where)
        out.append(rec)
    return out


def enum_paths(R):
    return sorted(glob.glob(os.path.join(R, 'uma', 'enum.s*of*.jsonl')))


def load_enum(ctx, R, own=None):
    recs = []
    for p in enum_paths(R):
        recs += read_jsonl(ctx, p, tolerate_tail=(own is not None and os.path.abspath(p) != os.path.abspath(own)))
    return recs


def plan_items(ctx):
    plan = family_plan(ctx)
    return [(f, oid) for f in FAMILY_ORDER for oid in plan[f]]


def uma_todo(ctx, R, shard_i, shard_n, only=None):
    """조각 i/n 이 맡은 배치 중 아직 기록이 없는 것 (같은 봉인 기록만 건너뛴다 · 다른 봉인 기록이 있으면 Stop)."""
    items = plan_items(ctx)
    if only is not None:
        items = [it for it in items if it in only]
    mine = items[shard_i::shard_n]
    own = os.path.join(R, 'uma', f'enum.s{shard_i}of{shard_n}.jsonl')
    done = {(r['family'], r['orbit_id']) for r in load_enum(ctx, R, own=own)}
    return mine, [it for it in mine if it not in done], own


def run_uma(ctx, R, calc, shard_i, shard_n, todo, own, log=print):
    for k, (f, oid) in enumerate(todo, 1):
        x, v = orbit_xv(f, oid)
        rec = relax_one(ctx, calc, f, oid, x, v, 'enum', f'{shard_i}/{shard_n}')
        append_jsonl(own, rec)
        log(f"[{shard_i}/{shard_n}] {k}/{len(todo)} {f} {oid} {rec['state']}{' 자리바뀜' if rec['reconstructed'] else ''} "
            f"걸음 {rec['n_steps']} fmax {_f3(rec['fmax_final'])} {rec['wall_s']:.1f} s")
    return len(todo)


# ---------------------------------------------------------------- 고르기 · 풀어낸 상태 · E2
def select_picks(ctx, recs):
    """기록 → 묶음별 C* · 둘째 (+ Se · 무도핑 하나). 빠진 · 실패한 배치 · 둘째 없음 · 중복은 problems (멈춤)."""
    by = {f: [] for f in FAMILY_ORDER}
    for r in recs:
        by[r['family']].append(r)
    problems, out = [], {}
    for f in VAC_FAMILIES:
        fs = FAMILIES[f]
        idx = {r['orbit_id']: r for r in by[f]}
        cfg = [{'orbit_id': r['orbit_id'], 'energy': r['energy']} for r in by[f]]
        try:
            p = S.pick_cstar(cfg, family=(fs['site'], fs['k_v']))
        except (ValueError, S.TypedError, S.UnitMismatch) as e:
            problems.append(f'{f}: {e}')
            continue
        if p['missing_orbits']:
            problems.append(f"{f}: 기록 없는 배치 {len(p['missing_orbits'])} 개 (예 {p['missing_orbits'][:3]})")
        if p['failed_orbits']:
            problems.append(f"{f}: 미수렴 · 실패 {len(p['failed_orbits'])} 개 (예 {p['failed_orbits'][:3]})")
        if not p['missing_orbits'] and not p['failed_orbits']:
            if p['cstar'] is None:
                problems.append(f"{f}: C* 없음 ({p['energy'].get('reason')})")
            elif p['second'] is None:
                problems.append(f'{f}: UMA 둘째 없음 (ok 배치가 하나뿐)')
        out[f] = {'n_configs': p['n_configs'], 'n_ok': p['n_ok'], 'n_reconstructed': p['n_reconstructed'],
                  'reconstructed_orbits': p['reconstructed_orbits'], 'failed_orbits': p['failed_orbits'],
                  'missing_orbits': p['missing_orbits'], 'complete': p['complete'],
                  'global_min_orbit': p['global_min_orbit'], 'global_min_is_flagged': p['global_min_is_flagged'],
                  'cstar_rec': idx.get(p['cstar']['orbit_id']) if p['cstar'] else None,
                  'second_rec': idx.get(p['second']['orbit_id']) if p['second'] else None}
    for f in ('Se', 'undoped'):
        rs = by[f]
        if len(rs) != 1 or rs[0]['orbit_id'] != expected_orbits(f)[0]:
            problems.append(f'{f}: 기록 {len(rs)} 개 (기대 1)')
        elif rs[0]['state'] != 'ok':
            problems.append(f"{f}: 상태 {rs[0]['state']} (ok 여야 — 자리 바뀜 · 미수렴이면 멈춤)")
        else:
            out[f] = {'n_configs': 1, 'cstar_rec': rs[0]}
    return out, problems


def reuse_record(ctx, c, f, fs, info):
    """far_site 가 제자리 (is_self) — 풀어낸 상태 = C* 그대로 (다시 이완하지 않는다 · 같은 에너지 · 같은 기하)."""
    r = copy.deepcopy(c)
    r.update({'role': 'released', 'orbit_id': fs['released_orbit'], 'V': sorted(int(i) for i in fs['released']['V']),
              'w': int(fs['w']), 'cstar_orbit': c['orbit_id'], 'far_site': info, 'reused_cstar': True, 'wall_s': 0.0,
              'shard': 'picks', 'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')})
    validate_record(ctx, r, 'reuse')
    return r


def run_released(ctx, R, calc, sel, log=print):
    """C* 의 공공 w 마다 far_site → 풀어낸 상태 이완 (기록 = uma/released.jsonl · 다시 돌면 같은 (묶음 · C* · w) 는 건너뛴다)."""
    path = os.path.join(R, 'uma', 'released.jsonl')
    have = {}
    for r in read_jsonl(ctx, path):
        key = (r['family'], r.get('cstar_orbit'), r.get('w'))
        if r['role'] != 'released' or key in have:
            raise Stop(f'released.jsonl: 역할 · 중복 ({key})')
        have[key] = r
    out = {}
    for f in VAC_FAMILIES:
        c = sel[f]['cstar_rec']
        x, v = tuple(c['X']), tuple(c['V'])
        lst = []
        for w in v:
            fs = O.far_site(family_obj(f), x, v, w, a_conv=ctx['a_uma'])
            info = {k: fs[k] for k in ('site', 'is_self', 'd_min_A', 'd_sum_A', 'n_tied_maxmin', 'n_tied_after_sum')}
            key = (f, c['orbit_id'], int(w))
            if key in have:
                r = have[key]
                if r['orbit_id'] != fs['released_orbit'] or r['V'] != sorted(int(i) for i in fs['released']['V']):
                    raise Stop(f'{f} w={w}: 기록된 풀어낸 상태가 far_site 와 다르다')
            elif fs['is_self']:
                r = reuse_record(ctx, c, f, fs, info)
                append_jsonl(path, r)
            else:
                r = relax_one(ctx, calc, f, fs['released_orbit'], x, tuple(sorted(fs['released']['V'])), 'released', 'picks',
                              extra={'w': int(w), 'cstar_orbit': c['orbit_id'], 'far_site': info, 'reused_cstar': False})
                append_jsonl(path, r)
            log(f"  풀어낸 {f} w={w} → {fs['site']} ({fs['released_orbit']}) {r['state']}{' (C* 그대로)' if r.get('reused_cstar') else ''}")
            lst.append(r)
        out[f] = lst
    return out


def e2_all(sel, rel):
    out, problems = {}, []
    for f in VAC_FAMILIES:
        c = sel[f]['cstar_rec']
        released = [{'w': r['w'], 'orbit_id': r['orbit_id'], 'energy': r['energy']} for r in rel[f]]
        e = S.e2_record(c['energy'], released, FAMILIES[f]['k_v'])
        win = e.get('released_winner')
        if not win:
            problems.append(f"{f}: E2 {e['E2']['status']} — {e['E2'].get('reason')} (풀어낸 상태를 못 고른다)")
        out[f] = {'E2': e['E2'], 'released_winner': win, 'n_excluded': e.get('n_excluded', 0),
                  'excluded': e.get('excluded', []), 'search_incomplete': '검색 불완전' in (e['E2'].get('flags') or []),
                  'cstar_orbit': c['orbit_id'],
                  'released': [{'w': r['w'], 'orbit_id': r['orbit_id'], 'state': r['state'], 'energy': r['energy'],
                                'reused_cstar': r.get('reused_cstar'), 'far_site': r.get('far_site')} for r in rel[f]]}
    return out, problems


# ---------------------------------------------------------------- 앞방향 11 · QE 입력
def forward_row(ctx, calc, role, f, kind, rec):
    x, v = tuple(rec['X']), tuple(rec['V'])
    atoms, smap = build(ctx, f, x, v)
    syms = atoms.get_chemical_symbols()
    if syms != rec['symbols']:
        raise Stop(f'{role}: 기록 원자 순서가 배치 ({rec["orbit_id"]}) 로 다시 만든 순서와 다르다')
    if composition(syms) != S.G0_ROLE_COMPOSITION[role]:
        raise Stop(f'{role}: 조성 {composition(syms)} ≠ G0 역할 {S.G0_ROLE_COMPOSITION[role]}')
    if rec['state'] != 'ok':
        raise Stop(f"{role}: 기록 상태 {rec['state']} — 앞방향 구조는 ok 만")
    pos = rec['positions_A']
    sc = site_check_pos(ctx, pos, smap, syms)
    if sc['reconstructed']:
        raise Stop(f'{role}: 자리 검사에서 바뀜 — {sc["reasons"][:2]}')
    atoms.positions = np.asarray(pos, float)
    atoms.calc = calc
    e_sp = float(atoms.get_potential_energy())
    F = np.asarray(atoms.get_forces(), float)
    if not math.isfinite(e_sp) or F.shape != (len(syms), 3) or not np.isfinite(F).all():
        raise Stop(f'{role}: UMA 단일점이 유한하지 않다')
    if abs(e_sp - rec['energy']['value']) > SP_RELAX_TOL_EV:
        raise Stop(f"{role}: UMA 단일점 {e_sp:.6f} ≠ 이완 기록 {rec['energy']['value']:.6f} eV (> {SP_RELAX_TOL_EV}) — 같은 구조 · 계산기가 아니다")
    dop_sites, vac_sites = defect_sites(smap, syms, v)
    li = S.local_atoms(S._cell(3), smap, [tuple(d) for d in dop_sites], [tuple(q) for q in vac_sites], ctx['local_mode'])
    cell = np.asarray(ctx['cell_A'], float)
    return {'schema': SCHEMA_FWD, 'manifest_sha256': ctx['seal'], 'role': role, 'g0_set': 'forward', 'family': f, 'kind': kind,
            'state': FAMILIES[f]['state'], 'orbit_id': rec['orbit_id'], 'X': list(x), 'V': list(v),
            'label': f"{role}:{rec['orbit_id']}", 'nat': len(syms), 'symbols': syms, 'positions_A': pos,
            'cell_A': cell.tolist(), 'a_conv_A': ctx['a_uma'], 'smap': [list(s) for s in smap],
            'dopant_sites': dop_sites, 'vacancy_sites': vac_sites, 'local_mode': ctx['local_mode'], 'local_idx': li,
            'geometry_hash': geometry_hash(cell, syms, pos), 'composition': composition(syms),
            'uma': {'energy': rec['energy'], 'energy_sp_eV': e_sp, 'forces_eV_A': np.round(F, 6).tolist(), 'unit_forces': 'eV/Å'},
            'source': {'record_role': rec['role'], 'w': rec.get('w'), 'reused_cstar': rec.get('reused_cstar'),
                       'n_steps': rec['n_steps'], 'fmax_final': rec['fmax_final'], 'wall_s': rec['wall_s']}}


def stage_pseudo(ctx, dest):
    """봉인 PP 여섯을 qe/pseudo 로 — 원본 · 사본 해시 = 매니페스트 (다르면 Stop)."""
    os.makedirs(dest, exist_ok=True)
    for el in sorted(ctx['pool']):
        fn = ctx['pool'][el]
        src = os.path.join(ctx['pseudo_dir'], fn)
        if not os.path.isfile(src) or S._sha256_file(src) != ctx['pp_sha'][el]:
            raise Stop(f'PP {fn} ({el}) 해시가 봉인과 다르다 (또는 파일 없음) — QE 입력을 쓰지 않는다')
        shutil.copyfile(src, os.path.join(dest, fn))
        if S._sha256_file(os.path.join(dest, fn)) != ctx['pp_sha'][el]:
            raise Stop(f'PP {fn} 사본 해시가 다르다')


_KV = r"^\s*{}\s*=\s*'?([^'\n,]*?)'?\s*,?\s*$"


def parse_scf_in(text):
    def kv(name):
        mm = re.search(_KV.format(name), text, re.M)
        return mm.group(1).strip() if mm else None
    nat = int(kv('nat'))
    lines = text.splitlines()
    i = next(k for k, ln in enumerate(lines) if ln.strip() == 'CELL_PARAMETERS angstrom')
    cell = [[float(t) for t in lines[i + 1 + j].split()] for j in range(3)]
    i = next(k for k, ln in enumerate(lines) if ln.strip() == 'ATOMIC_POSITIONS angstrom')
    syms, pos = [], []
    for ln in lines[i + 1:i + 1 + nat]:
        t = ln.split()
        syms.append(t[0])
        pos.append([float(c) for c in t[1:4]])
    i = next(k for k, ln in enumerate(lines) if ln.strip() == 'K_POINTS automatic')
    return {'calculation': kv('calculation'), 'prefix': kv('prefix'), 'pseudo_dir': kv('pseudo_dir'), 'outdir': kv('outdir'),
            'tprnfor': kv('tprnfor'), 'nat': nat, 'cell': cell, 'symbols': syms, 'positions': pos,
            'kpts': [int(t) for t in lines[i + 1].split()[:3]]}


def write_qe_input(ctx, qe_dir, row):
    from ase import Atoms
    role = row['role']
    comp_t = S.G0_ROLE_COMPOSITION[role]
    if composition(row['symbols']) != comp_t:
        raise Stop(f'{role}: QE 입력 조성 {composition(row["symbols"])} ≠ {comp_t}')
    at = Atoms(symbols=row['symbols'], positions=row['positions_A'], cell=row['cell_A'], pbc=True)
    meta = BN.neutral_cell_inputs(os.path.join(qe_dir, role), role, at, dict(ctx['pool']), os.path.join(qe_dir, 'pseudo'), 'scf',
                                  target_formula=dict(comp_t), orbit_id=row['orbit_id'], manifest_sha256=ctx['seal'],
                                  pseudo_dir_run='../pseudo')
    inp = parse_scf_in(open(meta['path'], encoding='utf-8').read())
    bad = []
    if inp['calculation'] != 'scf' or inp['pseudo_dir'] != '../pseudo' or inp['tprnfor'] != '.true.' or inp['prefix'] != role:
        bad.append('calculation · pseudo_dir · tprnfor · prefix')
    if inp['symbols'] != row['symbols'] or not np.allclose(inp['positions'], row['positions_A'], atol=1e-8, rtol=0):
        bad.append('원자 · 좌표')
    if not np.allclose(inp['cell'], row['cell_A'], atol=1e-8, rtol=0):
        bad.append('셀')
    if bad:
        raise Stop(f'{role}: 쓴 scf.in 을 다시 읽으니 다르다 ({" · ".join(bad)})')
    return {'kpts': inp['kpts'], 'nelec': meta['nelec'], 'path': os.path.relpath(meta['path'], qe_dir)}


def write_picks(ctx, R, sel, rel, e2, rows, calc_info, log=print):
    pdir = os.path.join(R, 'picks')
    tmp = pdir + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(os.path.join(tmp, 'forward'))
    qe = os.path.join(tmp, 'qe')
    stage_pseudo(ctx, os.path.join(qe, 'pseudo'))
    from ase import Atoms
    from ase.io import write as ase_write
    index = []
    for row in rows:
        role = row['role']
        fj = os.path.join(tmp, 'forward', role + '.json')
        _write_json(fj, row)
        at = Atoms(symbols=row['symbols'], positions=row['positions_A'], cell=row['cell_A'], pbc=True)
        at.info.update({'role': role, 'orbit_id': row['orbit_id'], 'geometry_hash': row['geometry_hash'],
                        'uma_energy_eV': row['uma']['energy']['value'], 'manifest_sha256': ctx['seal']})
        ase_write(os.path.join(tmp, 'forward', role + '.extxyz'), at, format='extxyz')
        q = write_qe_input(ctx, qe, row)
        index.append({'role': role, 'geometry_hash': row['geometry_hash'], 'kpts': q['kpts'], 'nelec': q['nelec'],
                      'forward_json_sha256': S._sha256_file(fj),
                      'scf_in_sha256': S._sha256_file(os.path.join(qe, role, 'scf.in'))})
    with open(os.path.join(qe, 'roles.txt'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(r['role'] + '\n' for r in rows))
    sums = sorted([f"{r['role']}/scf.in" for r in rows] + [f'pseudo/{fn}' for fn in ctx['pool'].values()])
    with open(os.path.join(qe, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(qe, p))}  {p}\n' for p in sums))
    picks = {'schema': 'li2s_s0_picks/v1', 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16,
             'families': {f: {k: v for k, v in sel[f].items() if not k.endswith('_rec')} for f in FAMILY_ORDER},
             'cstar': {f: sel[f]['cstar_rec']['orbit_id'] for f in FAMILY_ORDER},
             'second': {f: sel[f]['second_rec']['orbit_id'] for f in VAC_FAMILIES},
             'cstar_energy': {f: sel[f]['cstar_rec']['energy'] for f in FAMILY_ORDER},
             'second_energy': {f: sel[f]['second_rec']['energy'] for f in VAC_FAMILIES},
             'uma_checkpoint': calc_info}
    _write_json(os.path.join(tmp, 'picks.json'), picks)
    _write_json(os.path.join(tmp, 'e2.json'), {'schema': 'li2s_s0_e2/v1', 'manifest_sha256': ctx['seal'], 'families': e2})
    _write_json(os.path.join(tmp, 'index.json'), {'schema': 'li2s_s0_index/v1', 'manifest_sha256': ctx['seal'], 'roles': index})
    os.rename(tmp, pdir)
    log(f'  고르기 끝 — 앞방향 {len(rows)} · QE scf 입력 {len(rows)} · PP {len(ctx["pool"])} ({_rel(pdir)})')


def verify_picks(ctx, R):
    pdir = os.path.join(R, 'picks')
    pk = _read_json(os.path.join(pdir, 'picks.json'))
    ix = _read_json(os.path.join(pdir, 'index.json'))
    if pk.get('manifest_sha256') != ctx['seal'] or ix.get('manifest_sha256') != ctx['seal']:
        raise Stop('picks/ 가 다른 봉인으로 만들어졌다 — 섞지 않는다 (사용자 결정)')
    roles = read_roles(R)
    if [r['role'] for r in ix['roles']] != roles:
        raise Stop('picks/index.json 역할 ≠ roles.txt')
    sums = read_sums(R)
    for p, h in sums.items():
        if S._sha256_file(os.path.join(pdir, 'qe', p)) != h:
            raise Stop(f'picks/qe/{p} 가 고르기 때와 다르다 (SHA256SUMS)')
    for r in ix['roles']:
        if S._sha256_file(os.path.join(pdir, 'forward', r['role'] + '.json')) != r['forward_json_sha256']:
            raise Stop(f"picks/forward/{r['role']}.json 이 고르기 때와 다르다")
    return roles


def read_roles(R):
    p = os.path.join(R, 'picks', 'qe', 'roles.txt')
    roles = [ln.strip() for ln in open(p, encoding='utf-8') if ln.strip()]
    if tuple(roles) != S.G0_FORWARD_ROLES:
        raise Stop(f'roles.txt {roles} ≠ G0 앞방향 11 역할')
    return roles


def read_sums(R):
    out = {}
    for ln in open(os.path.join(R, 'picks', 'qe', 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        out[p] = h
    return out


def do_picks(ctx, R, get_calc, log=print):
    """고르기 → 풀어낸 상태 → E2 → 앞방향 11 → QE 입력. 멈춤 자리에서는 picks/ 를 만들지 않는다 (QE 입력 없음)."""
    pdir = os.path.join(R, 'picks')
    if os.path.isdir(pdir):
        verify_picks(ctx, R)
        log('  고르기 · 풀어낸 상태 · QE 입력 — 이미 끝 (지문 확인만)')
        return 'exists'
    recs = load_enum(ctx, R)
    sel, problems = select_picks(ctx, recs)
    if problems:
        raise Stop('고르기 멈춤 (S0-1 기준: 빠짐 · 실패가 하나라도 있으면 DFT 로 안 간다 · 사용자 결정) — ' + ' / '.join(problems))
    calc, calc_info = get_calc()
    rel = run_released(ctx, R, calc, sel, log)
    e2, problems = e2_all(sel, rel)
    if problems:
        raise Stop('E2 멈춤 — ' + ' / '.join(problems))
    winners = {f: next(r for r in rel[f] if r['w'] == e2[f]['released_winner']['w']) for f in VAC_FAMILIES}
    src = {'Se_cstar': sel['Se']['cstar_rec'], 'undoped': sel['undoped']['cstar_rec']}
    for f in VAC_FAMILIES:
        src.update({f'{f}_cstar': sel[f]['cstar_rec'], f'{f}_second': sel[f]['second_rec'], f'{f}_released': winners[f]})
    rows = [forward_row(ctx, calc, role, f, kind, src[role]) for role, f, kind in FORWARD]
    for f in VAC_FAMILIES:
        e = e2[f]['E2']
        log(f"  {f}: C* {sel[f]['cstar_rec']['orbit_id']} · 둘째 {sel[f]['second_rec']['orbit_id']} · 풀어낸 {winners[f]['orbit_id']}"
            f" · E2 {e['status']}{' (검색 불완전 — 기록만)' if e2[f]['search_incomplete'] else ''} · 자리바뀜 {sel[f]['n_reconstructed']}")
    write_picks(ctx, R, sel, rel, e2, rows, calc_info, log)
    return 'done'


# ---------------------------------------------------------------- QE 출력
def parse_qe_scf(text):
    """pw.x scf 출력 (마지막 PWSCF 실행) → 읽은 값. 판정은 qe_check_role 이 한다."""
    seg = BN._last_pwscf_segment(text)
    r = {'complete': 'JOB DONE' in seg, 'gpu': 'GPU acceleration is ACTIVE' in seg,
         'not_converged': 'convergence NOT achieved' in seg, 'error': None}
    mm = re.search(r'Program PWSCF v\.(\S+) starts', seg)
    r['version'] = mm.group(1) if mm else None
    mm = re.search(r'Error in routine\s+(\S+)', seg)
    if mm:
        r['error'] = mm.group(1)
    r['header_done'] = bool(re.search(r'number of k points=', seg))
    mm = re.search(r'number of k points=\s*(\d+)', seg)
    r['n_k'] = int(mm.group(1)) if mm else None
    mm = re.search(r'number of atoms/cell\s*=\s*(\d+)', seg)
    r['nat'] = int(mm.group(1)) if mm else None
    mm = re.search(r'celldm\(1\)=\s*([-\d.]+)', seg)
    alat = float(mm.group(1)) if mm else None
    r['alat_bohr'] = alat
    mm = re.search(r'Estimated max dynamical RAM per process >\s*([\d.]+)\s*(\w+)', seg)
    r['ram'] = f'{mm.group(1)} {mm.group(2)}' if mm else None
    r['n_iter'] = len(re.findall(r'iteration #\s*\d+', seg))
    mm = re.search(r'convergence has been achieved in\s+(\d+)\s+iterations', seg)
    r['converged'] = bool(mm) and not r['not_converged']
    r['n_iter_conv'] = int(mm.group(1)) if mm else None
    bang = re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', seg, re.M)
    r['n_bang'] = len(bang)
    r['energy_Ry'] = float(bang[-1]) if bang else None
    ax = re.findall(r'^\s*a\((\d)\) = \(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)', seg, re.M)
    r['axes_A'] = ([[float(c) * alat * S.BOHR_TO_A for c in a[1:]] for a in ax[:3]] if (alat and len(ax) >= 3) else None)
    syms, pos = [], []
    k = seg.find('positions (alat units)')
    if k >= 0 and alat and r['nat']:
        for ln in seg[k:].splitlines()[1:]:
            mm = re.match(r'^\s*(\d+)\s+(\S+)\s+tau\(\s*(\d+)\)\s*=\s*\(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)', ln)
            if not mm:
                break
            syms.append(mm.group(2))
            pos.append([float(mm.group(j)) * alat * S.BOHR_TO_A for j in (4, 5, 6)])
    r['symbols'], r['positions_A'] = syms, pos
    F, idx = [], []
    k = seg.find('Forces acting on atoms (cartesian axes, Ry/au):')
    if k >= 0 and r['nat']:
        for ln in seg[k:].splitlines()[1:]:
            mm = re.match(r'^\s*atom\s+(\d+)\s+type\s+\d+\s+force =\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)', ln)
            if mm:
                idx.append(int(mm.group(1)))
                F.append([float(mm.group(j)) for j in (2, 3, 4)])
                if len(F) == r['nat']:
                    break
            elif F:
                break
    r['force_idx'], r['forces_Ry_bohr'] = idx, F
    mm = re.search(r'Total force =\s+([\d.]+)', seg)
    r['total_force_Ry_bohr'] = float(mm.group(1)) if mm else None
    mm = re.search(r'total\s+stress.*P=\s*([-\d.]+)', seg)
    r['P_kbar'] = float(mm.group(1)) if mm else None
    mm = re.search(r'PWSCF\s+:(.*?)CPU(.*?)WALL', seg)
    r['wall_s'] = _qe_time(mm.group(2)) if mm else None
    return r


def _qe_time(s):
    tok = re.findall(r'([\d.]+)\s*([dhms])', s)
    if not tok:
        return None
    mult = {'d': 86400.0, 'h': 3600.0, 'm': 60.0, 's': 1.0}
    return round(sum(float(v) * mult[u] for v, u in tok), 2)


def load_forward(ctx, R, role):
    row = _read_json(os.path.join(R, 'picks', 'forward', role + '.json'))
    if row.get('manifest_sha256') != ctx['seal'] or row.get('role') != role:
        raise Stop(f'{role}: forward 행이 다른 봉인 · 역할이다')
    if geometry_hash(row['cell_A'], row['symbols'], row['positions_A']) != row.get('geometry_hash'):
        raise Stop(f'{role}: forward 행의 geometry_hash 가 좌표 · 원소 · 셀과 맞지 않는다 (행이 바뀌었다)')
    return row


def qe_check_role(ctx, R, role):
    """→ (코드, 정보). 0 = 끝 (판정 통과) · 2 = 끝났는데 나쁨 (멈춤 · 다시 돌리지 않는다) · 3 = 출력 없음/덜 끝남 (다시 돌려도 됨)."""
    d = os.path.join(R, 'picks', 'qe', role)
    row = load_forward(ctx, R, role)
    sums = read_sums(R)
    sin = os.path.join(d, 'scf.in')
    if S._sha256_file(sin) != sums.get(f'{role}/scf.in'):
        return 2, {'role': role, 'why': 'scf.in 이 고르기 때와 다르다 (SHA256SUMS)'}
    inp = parse_scf_in(open(sin, encoding='utf-8').read())
    if inp['symbols'] != row['symbols'] or not np.allclose(inp['positions'], row['positions_A'], atol=1e-8, rtol=0):
        return 2, {'role': role, 'why': 'scf.in 좌표 · 원자가 forward 행과 다르다'}
    out = os.path.join(d, 'scf.out')
    if not os.path.exists(out):
        return 3, {'role': role, 'why': '출력 없음'}
    p = parse_qe_scf(open(out, encoding='utf-8', errors='replace').read())
    info = {'role': role, 'parsed': {k: p[k] for k in ('version', 'gpu', 'n_k', 'nat', 'ram', 'n_iter', 'n_iter_conv',
                                                         'converged', 'n_bang', 'wall_s', 'P_kbar', 'total_force_Ry_bohr')}}
    bad = []
    if p['version'] is not None and p['version'] != ctx['sw']['qe']:
        bad.append(f"QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
    if p['header_done'] and not p['gpu']:
        bad.append('GPU 줄 없음 (CPU 빌드로 돈 것 — QE run 은 GPU 로만)')
    if p['not_converged']:
        bad.append('SCF 미수렴 (convergence NOT achieved)')
    if p['error']:
        bad.append(f"QE 오류 ({p['error']})")
    if bad:
        return 2, dict(info, why=' · '.join(bad))
    if not p['complete']:
        return 3, dict(info, why='덜 끝남 (JOB DONE 없음)')
    nat = row['nat']
    if p['nat'] != nat:
        bad.append(f"원자 수 {p['nat']} ≠ {nat}")
    if not p['converged']:
        bad.append('수렴 표지 없음')
    if p['n_bang'] != 1:
        bad.append(f"'!' 총에너지 줄 {p['n_bang']} 개 (하나여야)")
    if p['symbols'] != row['symbols'] or len(p['positions_A']) != nat:
        bad.append('pw.x 가 읽은 원자 목록이 입력과 다르다')
    elif float(np.abs(np.asarray(p['positions_A']) - np.asarray(row['positions_A'])).max()) > QE_POS_TOL_A:
        bad.append('pw.x 가 읽은 좌표가 입력과 다르다')
    if p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - np.asarray(row['cell_A'])).max()) > QE_POS_TOL_A:
        bad.append('pw.x 가 읽은 셀이 입력과 다르다')
    if p['force_idx'] != list(range(1, nat + 1)):
        bad.append(f"힘 줄 {len(p['force_idx'])} 개 (atom 1…{nat} 이어야)")
    if bad:
        return 2, dict(info, why=' · '.join(bad))
    F = np.asarray(p['forces_Ry_bohr'], float) * RYB_EVA
    info.update({'energy_Ry': p['energy_Ry'], 'energy_eV': p['energy_Ry'] * RY_EV, 'forces_eV_A': np.round(F, 8).tolist(),
                 'symbols': p['symbols'], 'positions_A': [[round(c, 7) for c in q] for q in p['positions_A']],
                 'geometry_hash': row['geometry_hash'], 'scf_out_sha256': S._sha256_file(out)})
    return 0, info


def g0_rows(ctx, R, roles, res):
    forces, groups = [], {'CuI': [], 'Zr': []}
    for role in roles:
        row = load_forward(ctx, R, role)
        r = res[role]
        forces.append({'set': 'forward', 'role': role, 'label': row['label'], 'geometry_hash': row['geometry_hash'],
                       'nat': row['nat'], 'a_conv_A': row['a_conv_A'], 'cell_A': row['cell_A'],
                       'symbols_uma': row['symbols'], 'symbols_dft': r['symbols'],
                       'positions_uma': row['positions_A'], 'positions_dft': r['positions_A'],
                       'smap': row['smap'], 'dopant_sites': row['dopant_sites'], 'vacancy_sites': row['vacancy_sites'],
                       'unit': 'eV/Å', 'F_uma': row['uma']['forces_eV_A'], 'F_dft': r['forces_eV_A'],
                       'local_idx': row['local_idx'], 'local_mode': row['local_mode']})
        if row['family'] in VAC_FAMILIES:
            groups['CuI' if row['family'] == 'CuI' else 'Zr'].append({
                'label': row['label'], 'state': row['state'], 'role': row['kind'], 'geometry_hash': row['geometry_hash'],
                'uma': row['uma']['energy'], 'dft': S.ok(r['energy_eV'], 'eV/cell', source='QE scf (!) × 13.605693122994')})
    return {'rel_energy_groups': groups, 'forces': forces}


def g0_structure_check(ctx, rows):
    """gate_g0 에 앞방향 행만 넣어 ① · ② 의 구조 검사만 본다 — 값 · 통과 여부는 버린다 (G0 판정은 역방향 8 뒤)."""
    dec = dict(ctx['dec'])
    parts = dict(p.split('=', 1) for p in dec['D07'].split(';'))
    parts['structures'] = 'forward'
    dec['D07'] = ';'.join(f'{k}={v}' for k, v in parts.items())
    crit = S.gate_g0(copy.deepcopy(rows), dec, manifest=ctx['m'])['criteria']
    out = {}
    for k in ('1', '2'):
        c = crit.get(k)
        if not isinstance(c, dict):
            out[k] = '구조 거부 — 판독기가 이 기준을 안 냈다'
        elif 'why' in c:
            out[k] = f"구조 거부 — {c['why']}"
        else:
            out[k] = '구조 통과'
    return out


def qe_collect(ctx, R, log=print):
    roles = verify_picks(ctx, R)
    res, bad = {}, []
    for role in roles:
        code, info = qe_check_role(ctx, R, role)
        if code:
            bad.append(f"{role} ({'없음/덜 끝남' if code == 3 else '나쁨'}: {info.get('why')})")
        res[role] = info
    if bad:
        raise Stop('회수 멈춤 — ' + ' / '.join(bad))
    rows = g0_rows(ctx, R, roles, res)
    sc = g0_structure_check(ctx, rows)
    if any(not v.startswith('구조 통과') for v in sc.values()):
        raise Stop(f'gate_g0 구조 검사 거부 — {sc} (앞방향 행 형식이 판독기와 맞지 않는다)')
    cdir = os.path.join(R, 'collect')
    tmp = cdir + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    walls = [res[r]['parsed']['wall_s'] for r in roles]
    _write_json(os.path.join(tmp, 'g0_forward_rows.json'), dict(
        rows, schema='li2s_s0_g0_forward/v1', manifest_sha256=ctx['seal'], structures='forward',
        note='앞방향 11 만 — 역방향 8 (E4 이온 이완 4 · NEB 끝점 4) 은 S0-4 · S0-5 뒤에 더한다. 이것만으로 G0 판정을 내지 않는다.',
        g0_structure_check=sc))
    _write_json(os.path.join(tmp, 'qe_collect.json'), {
        'schema': 'li2s_s0_qe_collect/v1', 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16,
        'roles': {r: {k: v for k, v in res[r].items() if k not in ('forces_eV_A', 'positions_A', 'symbols')} for r in roles},
        'first_sp_role': roles[0], 'first_sp_wall_s': walls[0], 'sum_wall_s': round(sum(w for w in walls if w), 2)})
    with open(os.path.join(tmp, 'summary.txt'), 'w', encoding='utf-8') as fh:
        for r in roles:
            p = res[r]['parsed']
            fh.write(f"{r}\t수렴 {p['n_iter_conv']} 반복\tk {p['n_k']}\t{p['ram']}\t벽시계 {p['wall_s']} s\n")
    if os.path.isdir(cdir):   # 앞 회수가 있으면 (러너가 C 뒤에 끊겨 다시 붙음) — 다시 만든 것과 바이트까지 같을 때만 그대로 둔다
        def _files(d):
            return {os.path.relpath(os.path.join(dp, fn), d): open(os.path.join(dp, fn), 'rb').read()
                    for dp, _, fns in os.walk(d) for fn in fns}
        if _files(cdir) != _files(tmp):
            raise Stop(f'{_rel(cdir)} 가 이미 있고 다시 만든 것과 다르다 — 섞지 않는다 (사용자 결정 · 다시 만든 것은 collect.tmp)')
        shutil.rmtree(tmp)
        log(f'  회수 — 앞 회수 {_rel(cdir)} 와 같다 (그대로 둔다)')
        return
    os.rename(tmp, cdir)
    log(f'  회수 끝 — scf 11/11 · 첫 단일점 {walls[0]} s · 합 {sum(w for w in walls if w):.0f} s ({_rel(cdir)})')


# ---------------------------------------------------------------- 상태 · 판정 · 내보내기
def _count_states(R):
    n = {f: {'ok': 0, 'flagged': 0, 'failed': 0, 'other': 0} for f in FAMILY_ORDER}
    walls = []
    for p in enum_paths(R):
        for raw in open(p, 'rb').read().split(b'\n'):
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            st = rec.get('state')
            n.setdefault(rec.get('family'), {}).setdefault(st if st in ('ok', 'flagged', 'failed') else 'other', 0)
            n[rec['family']][st if st in ('ok', 'flagged', 'failed') else 'other'] += 1
            if _fin(rec.get('wall_s')) is not None:
                walls.append(rec['wall_s'])
    return n, walls


def verdict(R):
    """결과 전 기준 (노트 '결과 전 기준') 과 대조한 한 줄 — 멈춤은 실패가 아니라 미리 정한 멈춤 자리다. S0-3 폴더면 verdict_s03."""
    if is_s045_run(R):
        return verdict_s045(R)
    if is_s03_run(R):
        return verdict_s03(R)
    n, _ = _count_states(R)
    total = sum(sum(v.values()) for v in n.values())
    plan = sum(EXPECTED_N.values())
    failed = sum(v['failed'] + v['other'] for v in n.values())
    flagged = sum(v['flagged'] for v in n.values())
    stop = ''
    sp = os.path.join(R, 'STOPPED.txt')
    if os.path.exists(sp):
        stop = open(sp, encoding='utf-8', errors='replace').read().strip().splitlines()[-1][:300]
    has_picks = os.path.isdir(os.path.join(R, 'picks'))
    has_collect = os.path.isdir(os.path.join(R, 'collect'))
    s01 = f'U {total}/{plan} · 실패 {failed} · 자리바뀜 표지 {flagged}'
    if has_picks:
        e2 = json.load(open(os.path.join(R, 'picks', 'e2.json'), encoding='utf-8'))['families']
        inc = [f for f in VAC_FAMILIES if e2[f]['search_incomplete']]
        s01 = f'S0-1 기준 채움 ({s01} · 고르기 3 묶음 · 풀어낸 {REL_TOTAL}/{REL_TOTAL} · 앞방향 11 · 입력 11 · E2 검색 불완전 {inc or "없음"} — 기록만)'
    else:
        s01 = f'S0-1 {"멈춤 (사용자 결정)" if stop else "진행 중"} ({s01})'
    if has_collect:
        qc = json.load(open(os.path.join(R, 'collect', 'qe_collect.json'), encoding='utf-8'))
        s02 = f"S0-2 기준 채움 (scf 11/11 수렴 + 힘 · 첫 단일점 {qc['first_sp_wall_s'] / 3600:.2f} h · 합 {qc['sum_wall_s'] / 3600:.2f} h)"
    elif has_picks:
        s02 = f'S0-2 {"멈춤 (사용자 결정)" if stop else "진행 중"}'
    else:
        s02 = 'S0-2 안 감'
    tail = f' · 멈춘 자리: {stop}' if stop else ''
    return f'판정 {s01} · {s02} — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤){tail}'


def _run_meta(ctx):
    plan = family_plan(ctx)
    return plan, {'schema': SCHEMA_RUN, 'manifest_sha256': ctx['seal'], 'plan': {f: len(plan[f]) for f in FAMILY_ORDER},
            'released_total': REL_TOTAL, 'uma_relax': {'fmax_eV_A': ctx['fmax'], 'steps': ctx['steps'], 'optimizer': 'FIRE', 'cell': 'fixed'},
            'local_mode': ctx['local_mode'], 'a_conv_A': ctx['a_uma'], 'forward_roles': list(S.G0_FORWARD_ROLES)}


def require_run(ctx, R):
    """실행 폴더가 이 봉인 · 계획 · 설정으로 init 됐는지 (아니면 Stop — 다른 런과 섞지 않는다)."""
    p = os.path.join(R, 'run_meta.json')
    if not os.path.exists(p):
        raise Stop(f'{_rel(p)} 이 없다 — init 먼저 (러너가 한다)')
    old = _read_json(p)
    if {k: v for k, v in old.items() if k != 'created'} != _run_meta(ctx)[1]:
        raise Stop(f'{_rel(p)} 이 이번 봉인 · 계획 · 설정과 다르다 — 섞지 않는다 (다른 폴더를 쓰거나 사용자 결정)')


def init_run(ctx, R):
    plan, meta = _run_meta(ctx)
    p = os.path.join(R, 'run_meta.json')
    os.makedirs(os.path.join(R, 'uma'), exist_ok=True)
    if os.path.exists(p):
        old = _read_json(p)
        if {k: v for k, v in old.items() if k != 'created'} != meta:
            raise Stop(f'{_rel(p)} 이 이번 봉인 · 계획 · 설정과 다르다 — 섞지 않는다 (다른 폴더를 쓰거나 사용자 결정)')
        return 'exists'
    fd, tmp = tempfile.mkstemp(dir=R, prefix='.run_meta.')
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        json.dump(dict(meta, created=datetime.now().isoformat(timespec='seconds')), fh, ensure_ascii=False, indent=1)
    try:
        os.link(tmp, p)
    except FileExistsError:
        raise Stop(f'{_rel(p)} 을 다른 쪽이 먼저 만들었다')
    finally:
        os.unlink(tmp)
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f'TOTAL={sum(len(v) for v in plan.values())}\n' + ''.join(f'N_{f}={len(plan[f])}\n' for f in FAMILY_ORDER)
                 + f'REL_TOTAL={REL_TOTAL}\n')
    return 'new'


def fix_tail(R, log=print):
    """잘린 마지막 줄 (줄바꿈 없음) 을 <파일>.torn 으로 옮기고 파일을 마지막 줄바꿈까지 줄인다 — 사용자가 직접 부르는 명령 (러너가 살아 있으면 Stop)."""
    rp = os.path.join(R, 'runner.pid')
    if os.path.exists(rp):
        try:
            pid = int(open(rp).read().strip())
            os.kill(pid, 0)
            raise Stop(f'러너 (PID {pid}) 가 살아 있다 — 끝난 뒤에')
        except (ValueError, ProcessLookupError):
            pass
        except PermissionError:
            raise Stop('러너 PID 를 확인하지 못했다 — 끝난 뒤에')
    moved = []
    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')] + neb_rec_paths(R) + dft_rec_paths(R):
        if not os.path.exists(p):
            continue
        data = open(p, 'rb').read()
        if not data or data.endswith(b'\n'):
            continue
        cut = data.rfind(b'\n') + 1
        with open(p + '.torn', 'ab') as fh:
            fh.write(data[cut:] + b'\n')
        with open(p, 'r+b') as fh:
            fh.truncate(cut)
        moved.append((os.path.basename(p), len(data) - cut))
        log(f'  {os.path.basename(p)}: 잘린 꼬리 {len(data) - cut} 바이트 → {os.path.basename(p)}.torn (그 배치 · 경로는 다시 돈다)')
    if not moved:
        log('  잘린 줄 없음')
    return moved


def _gz_bytes(data):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0) as gz:
        gz.write(data)
    return buf.getvalue()


def export_run(ctx, R, out, log=print):
    """회수 묶음 — 기록 · 고르기 · 앞방향 · QE 입력/출력 (wfc · save 없음) · 벽시계 · SHA256SUMS. 이미 있으면 Stop."""
    if os.path.exists(out):
        raise Stop(f'{_rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    require_run(ctx, R)
    tmp = out + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    shutil.copyfile(os.path.join(R, 'run_meta.json'), os.path.join(tmp, 'run_meta.json'))
    recs = load_enum(ctx, R)
    order = {it: k for k, it in enumerate(plan_items(ctx))}
    recs.sort(key=lambda r: order[(r['family'], r['orbit_id'])])
    rel = read_jsonl(ctx, os.path.join(R, 'uma', 'released.jsonl'))
    os.makedirs(os.path.join(tmp, 'uma'))
    body = ''.join(json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n' for r in recs).encode('utf-8')
    open(os.path.join(tmp, 'uma', 'enum_records.jsonl.gz'), 'wb').write(_gz_bytes(body))
    if rel:
        open(os.path.join(tmp, 'uma', 'released_records.jsonl'), 'w', encoding='utf-8').write(
            ''.join(json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n' for r in rel))
    from ase import Atoms
    from ase.io import write as ase_write
    sio = io.StringIO()
    for r in recs + rel:
        at = Atoms(symbols=r['symbols'], positions=r['positions_A'], cell=ctx['cell_A'], pbc=True)
        at.info.update({'family': r['family'], 'role': r['role'], 'orbit_id': r['orbit_id'], 'state': r['state'],
                        'reconstructed': r['reconstructed'], 'uma_energy_eV': r['energy'].get('value')
                        if r['energy'].get('value') is not None else 'none'})
        ase_write(sio, at, format='extxyz')
    open(os.path.join(tmp, 'structures_all.extxyz.gz'), 'wb').write(_gz_bytes(sio.getvalue().encode('utf-8')))
    state = {'records_enum': len(recs), 'records_released': len(rel), 'picks': False, 'qe_outputs': 0, 'collect': False}
    pdir = os.path.join(R, 'picks')
    if os.path.isdir(pdir):
        verify_picks(ctx, R)
        state['picks'] = True
        shutil.copytree(os.path.join(pdir, 'forward'), os.path.join(tmp, 'picks', 'forward'))
        for fn in ('picks.json', 'e2.json', 'index.json'):
            shutil.copyfile(os.path.join(pdir, fn), os.path.join(tmp, 'picks', fn))
        os.makedirs(os.path.join(tmp, 'qe'))
        for fn in ('roles.txt', 'SHA256SUMS'):
            shutil.copyfile(os.path.join(pdir, 'qe', fn), os.path.join(tmp, 'qe', fn))
        for role in read_roles(R):
            d = os.path.join(tmp, 'qe', role)
            os.makedirs(d)
            for fn in ('scf.in', 'meta_scf.json', 'scf.out'):
                src = os.path.join(pdir, 'qe', role, fn)
                if os.path.exists(src):
                    shutil.copyfile(src, os.path.join(d, fn))
                    if fn == 'scf.out':
                        state['qe_outputs'] += 1
    cdir = os.path.join(R, 'collect')
    if os.path.isdir(cdir):
        qc = _read_json(os.path.join(cdir, 'qe_collect.json'))
        if qc.get('manifest_sha256') != ctx['seal']:
            raise Stop('collect/ 가 다른 봉인으로 만들어졌다')
        for role, info in qc['roles'].items():
            if S._sha256_file(os.path.join(tmp, 'qe', role, 'scf.out')) != info.get('scf_out_sha256'):
                raise Stop(f'{role}: scf.out 이 회수 판정 때와 다르다 (판정한 출력만 올린다)')
        state['collect'] = True
        shutil.copytree(cdir, os.path.join(tmp, 'collect'))
    walls = {}
    for f in FAMILY_ORDER:
        w = sorted(r['wall_s'] for r in recs if r['family'] == f)
        walls[f] = {'n': len(w), 'median_s': w[len(w) // 2] if w else None, 'sum_s': round(sum(w), 1)}
    tim = {'uma_relax_wall_by_family': walls, 'released_wall_s': [r['wall_s'] for r in rel]}
    qw = os.path.join(R, 'qe_wall.tsv')
    if os.path.exists(qw):
        tim['qe_wall_tsv'] = [ln.rstrip('\n').split('\t') for ln in open(qw, encoding='utf-8') if ln.strip()]
    gm = os.path.join(R, 'gpumem.csv')
    if os.path.exists(gm):
        vals = [int(x) for x in re.findall(r',\s*(\d+)\s*$', open(gm, encoding='utf-8').read(), re.M)]
        tim['gpu_mem_used_MiB_max'] = max(vals) if vals else None
    _write_json(os.path.join(tmp, 'timings.json'), tim)
    for fn in ('STOPPED.txt', 'software.json'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    state['verdict'] = verdict(R)
    _write_json(os.path.join(tmp, 'export_state.json'), state)
    files = sorted(os.path.relpath(os.path.join(dp, fn), tmp) for dp, _, fns in os.walk(tmp) for fn in fns)
    with open(os.path.join(tmp, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(tmp, p))}  {p}\n' for p in files))
    os.rename(tmp, out)
    log(f"  내보냄 {len(files) + 1} 파일 · 기록 {len(recs)} + 풀어낸 {len(rel)} · picks {state['picks']} · scf.out {state['qe_outputs']} · 회수 {state['collect']}")
    return state


# ---------------------------------------------------------------- S0-3 (UMA NEB · 카드 §2 E3 · §4 G0 ⑥ · §11 UMA_NEB)
SCHEMA_S03_RUN = 'li2s_s03_run/v1'
SCHEMA_S03_PLAN = 'li2s_s03_plan/v1'
SCHEMA_S03_REC = 'li2s_s03_neb/v1'
SCHEMA_S03_E3 = 'li2s_s03_e3/v1'
NEB_KINDS = ('escape', 'first_shell', 'far')
NEB_KIND_KO = {'escape': '탈출', 'first_shell': '첫 껍질', 'far': '먼'}
NEB_FLAGS = ('site_reconstructed', '안장점 하나 아님')
HOP_KEYS = ('from', 'to', 'multiplicity', 'final_orbit', 'hop_id')
SRC_ROLES = tuple(f'{f}_{k}' for f in VAC_FAMILIES for k in ('cstar', 'released'))
SRC_FILES = (('run_meta.json', 'software.json', 'export_state.json', 'picks/picks.json', 'picks/e2.json', 'picks/index.json',
              'collect/qe_collect.json') + tuple(f'picks/forward/{r}.json' for r in SRC_ROLES))
SRC_QE_ROLES = ('CuI_cstar', 'Zr8c_cstar', 'Zr4b_cstar')
D02_STAGED_RE = re.compile(r'CI 없는 띠 \(fmax ([0-9]+(?:\.[0-9]+)?)\) → CI \(fmax ([0-9]+(?:\.[0-9]+)?)\) · 합계 ([0-9]+) 걸음')
HOP_T_K = 300.0          # 홉 수 검산 한 줄의 온도 (D-2026-09-27 · 기록용 — 문장에 쓸 때는 T 를 그 자리에서 다시 적는다)


def is_s03_run(R):
    """S0-3 실행 폴더인가 — neb_meta.json (neb-init 뒤) 또는 러너가 처음에 쓰는 run.mode = S03 (CHECK 에서 멈춰도 S0-3 판정 줄)."""
    if os.path.exists(os.path.join(R, 'neb_meta.json')):
        return True
    try:
        return open(os.path.join(R, 'run.mode'), encoding='utf-8').read().strip() == 'S03'
    except OSError:
        return False


def neb_settings(ctx):
    """봉인 매니페스트 uma_neb · uma_relax · D01–D04 → NEB 설정 (여기 두 번째 사본을 두지 않는다 — 매니페스트에서 읽는다).
    상 수 · CI · IDPP · FIRE 는 li2s_screen.uma_neb 가 쓰는 꼴과 같아야 한다 (다르면 Stop — 다른 꼴을 돌리지 않는다).
    D02 staged 의 띠 fmax 는 봉인된 D02 선택지 글 ('CI 없는 띠 (fmax …) → CI (fmax …) · 합계 … 걸음') 에서 읽고
    그 글의 CI fmax · 걸음이 uma_neb 와 같은지 본다."""
    m = ctx['m']
    un = m.get('uma_neb')
    if not isinstance(un, dict):
        raise Stop('매니페스트에 uma_neb 가 없다')
    bad = []
    if un.get('images') != S.UMA_NEB['images']:
        bad.append(f"상 {un.get('images')!r} ≠ li2s_screen.uma_neb 가 세는 {S.UMA_NEB['images']}")
    if un.get('climb') is not True:
        bad.append(f"climb {un.get('climb')!r} (카드 §11 CI)")
    if un.get('initial_path') != 'idpp':
        bad.append(f"첫 경로 {un.get('initial_path')!r} (idpp 만)")
    if un.get('optimizer') != 'FIRE':
        bad.append(f"최적화기 {un.get('optimizer')!r} (FIRE 만)")
    spring, fmax, steps = _fin(un.get('spring_eV_A2')), _fin(un.get('fmax_eV_A')), un.get('steps')
    if spring is None or spring <= 0 or fmax is None or fmax <= 0:
        bad.append(f'스프링 · fmax {spring!r} · {fmax!r}')
    if not isinstance(steps, int) or isinstance(steps, bool) or steps < 1:
        bad.append(f'걸음 {steps!r}')
    if bad:
        raise Stop('매니페스트 uma_neb — ' + ' · '.join(bad) + ' — 이 구동기는 그 꼴을 돌리지 않는다')
    try:
        d01, d02, d03, d04 = (S.need(ctx['dec'], k) for k in ('D01', 'D02', 'D03', 'D04'))
    except ValueError as e:
        raise Stop(f'D01–D04 결정 — {e}')
    band = None
    if d02 == 'staged':
        txt = next((((d.get('options') or {}).get('staged')) for d in m.get('open_decisions') or [] if d.get('id') == 'D02'), None)
        mm = D02_STAGED_RE.search(txt or '')
        if not mm:
            raise Stop('D02 staged 글에서 띠 fmax · CI fmax · 걸음을 못 읽었다 (봉인 글의 꼴이 다르다)')
        band, ci_f, tot = float(mm.group(1)), float(mm.group(2)), int(mm.group(3))
        if ci_f != fmax or tot != steps or not band > fmax:
            raise Stop(f'D02 글 (띠 {band} → CI {ci_f} · 합계 {tot} 걸음) 이 uma_neb (fmax {fmax} · {steps} 걸음) 와 맞지 않는다')
    return {'spring_eV_A2': spring, 'fmax_eV_A': fmax, 'steps': steps, 'band_fmax_eV_A': band, 'images': un['images'],
            'n_images_total': un['images'] + 2 if d01 == 'interior' else un['images'], 'D01': d01, 'D02': d02, 'D03': d03, 'D04': d04,
            'relax': {'fmax_eV_A': ctx['fmax'], 'steps': ctx['steps'], 'optimizer': 'FIRE', 'cell': 'fixed'}}


def _src_row(ctx, rel, role, f, kind, row, fsha, ixe):
    """원자료 앞방향 행 하나 — 형식 · index 지문 · 좌표 · geometry_hash · 셀 · 배치 이름 · 원자 순서 · 조성 · UMA 값 · 자리."""
    where = f'{rel}: {role}'
    if row.get('schema') != SCHEMA_FWD or row.get('role') != role or row.get('family') != f or row.get('kind') != kind:
        raise Stop(f'{where} — 앞방향 행 형식 · 역할이 아니다')
    if not isinstance(ixe, dict) or ixe.get('forward_json_sha256') != fsha or ixe.get('geometry_hash') != row.get('geometry_hash'):
        raise Stop(f'{where} — picks/index.json 의 지문 · geometry_hash 와 다르다')
    syms, pos = row.get('symbols'), row.get('positions_A')
    try:
        P = np.asarray(pos, float)
    except (TypeError, ValueError):
        P = np.zeros((0, 3))
    if not isinstance(syms, list) or P.shape != (len(syms), 3) or not np.isfinite(P).all():
        raise Stop(f'{where} — 좌표가 (nat, 3) 유한 배열이 아니다')
    gh = geometry_hash(row.get('cell_A'), syms, pos)
    if gh != row.get('geometry_hash'):
        raise Stop(f'{where} — geometry_hash 가 좌표 · 원소 · 셀과 맞지 않는다 (행이 바뀌었다)')
    if not np.allclose(np.asarray(row['cell_A'], float), ctx['cell_A'], atol=1e-9, rtol=0) or _fin(row.get('a_conv_A')) != ctx['a_uma']:
        raise Stop(f'{where} — 셀 · 격자상수가 봉인 host.uma 3×3×3 과 다르다')
    try:
        x, v = tuple(int(i) for i in row['X']), tuple(int(i) for i in row['V'])
        oid_ok = family_obj(f).orbit_id(x, v) == row.get('orbit_id')
    except (KeyError, TypeError, ValueError):
        oid_ok = False
    if not oid_ok:
        raise Stop(f'{where} — X · V 의 정규 궤도가 orbit_id 와 다르다')
    at, smap = build(ctx, f, x, v)
    if at.get_chemical_symbols() != syms or [list(s) for s in smap] != row.get('smap'):
        raise Stop(f'{where} — 원자 순서 · 자리표가 배치로 다시 만든 것과 다르다')
    if composition(syms) != S.G0_ROLE_COMPOSITION[role]:
        raise Stop(f'{where} — 조성 {composition(syms)} ≠ {S.G0_ROLE_COMPOSITION[role]}')
    u = row.get('uma') or {}
    try:
        u_ok = S.check(u.get('energy'))['status'] == 'ok' and _fin(u.get('energy_sp_eV')) is not None
    except S.TypedError:
        u_ok = False
    if not u_ok:
        raise Stop(f'{where} — UMA 이완 에너지 (ok) · 단일점이 없다')
    if site_check_pos(ctx, pos, [tuple(s) for s in smap], syms)['reconstructed']:
        raise Stop(f'{where} — 원자료 좌표가 자리 검사에서 바뀜 (S0-1 은 ok 로 골랐다)')
    return row


def load_src(ctx, src, src_sums):
    """S0 원자료 (회수 묶음 db/raw/…/kgy_s0) → S0-3 가 쓰는 것. 블록 지문 (그 폴더 SHA256SUMS 의 sha256) → SHA256SUMS →
    쓰는 파일 열셋의 sha256 → 봉인 · S0-1 계획 · 판 · 서로 맞물림 (picks ↔ 행 · e2 승자 ↔ 풀어낸 행 · far_site · qe_collect ↔ 행) 차례로 본다.
    하나라도 다르면 Stop (다른 원자료로 돌리지 않는다)."""
    if not isinstance(src_sums, str) or not re.fullmatch(r'[0-9a-f]{64}', src_sums):
        raise Stop(f'--src-sums 는 64 자리 소문자 16진 (원자료 SHA256SUMS 의 sha256) ({src_sums!r})')
    d = os.path.abspath(src)
    rel = os.path.relpath(d, ROOT)
    if rel == '.' or rel.startswith('..') or os.path.isabs(rel):   # 저장소 밖 (시험 대역) — 기록에 절대 경로 (홈) 를 남기지 않는다
        rel = 'outside-root/' + os.path.basename(d)
    sp = os.path.join(d, 'SHA256SUMS')
    if not os.path.isfile(sp):
        raise Stop(f'{rel}/SHA256SUMS 가 없다')
    if S._sha256_file(sp) != src_sums:
        raise Stop(f'{rel}/SHA256SUMS 지문 ≠ 블록 지문 {src_sums[:12]}… — 다른 원자료라 쓰지 않는다')
    sums = {}
    for n, ln in enumerate(open(sp, encoding='utf-8').read().splitlines(), 1):
        mm = re.fullmatch(r'([0-9a-f]{64})  (\S.*)', ln)
        if not mm or mm.group(2) in sums:
            raise Stop(f'{rel}/SHA256SUMS {n} 번째 줄 형식 · 중복')
        sums[mm.group(2)] = mm.group(1)
    for fn in SRC_FILES:
        p = os.path.join(d, fn)
        if fn not in sums:
            raise Stop(f'{rel}: {fn} 가 SHA256SUMS 에 없다')
        if not os.path.isfile(p) or S._sha256_file(p) != sums[fn]:
            raise Stop(f'{rel}: {fn} 의 sha256 ≠ SHA256SUMS (원자료가 바뀌었다)')
    J = {fn: _read_json(os.path.join(d, fn)) for fn in SRC_FILES}
    other = [fn for fn in SRC_FILES if fn != 'export_state.json' and J[fn].get('manifest_sha256') != ctx['seal']]
    if other:
        raise Stop(f'{rel}: {other[0]} 이 다른 봉인으로 만들어졌다 — 섞지 않는다 (사용자 결정)')
    if {k: v for k, v in J['run_meta.json'].items() if k != 'created'} != _run_meta(ctx)[1]:
        raise Stop(f'{rel}: run_meta 가 이번 봉인의 S0-1 계획 · 설정과 다르다')
    es = J['export_state.json']
    vd = str(es.get('verdict') or '')
    if not (es.get('picks') is True and es.get('collect') is True and vd.startswith('판정 S0-1 기준 채움') and 'S0-2 기준 채움' in vd):
        raise Stop(f'{rel}: S0-1 · S0-2 기준을 채운 회수 묶음이 아니다 (export_state 판정 줄)')
    sw = J['software.json']
    if sw.get('fairchem') != ctx['sw']['fairchem'] or sw.get('ase') != ctx['sw']['ase'] or sw.get('checkpoint_sha256') != ctx['ck_sha']:
        raise Stop(f'{rel}: S0 의 fairchem · ase 판 · 체크포인트가 봉인과 다르다 (software.json)')
    pk, e2, ix, qc = J['picks/picks.json'], J['picks/e2.json'], J['picks/index.json'], J['collect/qe_collect.json']
    if (pk.get('schema'), e2.get('schema'), ix.get('schema'), qc.get('schema')) != (
            'li2s_s0_picks/v1', 'li2s_s0_e2/v1', 'li2s_s0_index/v1', 'li2s_s0_qe_collect/v1'):
        raise Stop(f'{rel}: picks · e2 · index · qe_collect 형식이 아니다')
    ixr = {r.get('role'): r for r in ix.get('roles') or [] if isinstance(r, dict)}
    rows, far, ws = {}, {}, {}
    for f in VAC_FAMILIES:
        for kind in ('cstar', 'released'):
            role = f'{f}_{kind}'
            fn = f'picks/forward/{role}.json'
            rows[role] = _src_row(ctx, rel, role, f, kind, J[fn], sums[fn], ixr.get(role))
        c, r = rows[f + '_cstar'], rows[f + '_released']
        if (pk.get('cstar') or {}).get(f) != c['orbit_id']:
            raise Stop(f'{rel}: picks.json 의 C* ({f}) ≠ {f}_cstar 행')
        fe = (e2.get('families') or {}).get(f) or {}
        win = fe.get('released_winner') or {}
        w = win.get('w')
        if (fe.get('cstar_orbit') != c['orbit_id'] or win.get('orbit_id') != r['orbit_id'] or (r.get('source') or {}).get('w') != w
                or isinstance(w, bool) or not isinstance(w, int) or w not in c['V'] or list(r['X']) != list(c['X'])):
            raise Stop(f'{rel}: e2.json 승자 ({f}) ≠ {f}_released 행 (C* · w · 배치)')
        fs = O.far_site(family_obj(f), tuple(c['X']), tuple(c['V']), int(w), a_conv=ctx['a_uma'])
        if fs['released_orbit'] != r['orbit_id'] or sorted(fs['released']['V']) != sorted(int(i) for i in r['V']):
            raise Stop(f'{rel}: {f}_released 가 far_site (w={w}) 가 고른 자리와 다르다')
        far[f], ws[f] = fs, int(w)
    qe = {}
    for role in SRC_QE_ROLES:
        q = (qc.get('roles') or {}).get(role) or {}
        e = _fin(q.get('energy_eV'))
        if e is None or q.get('geometry_hash') != rows[role]['geometry_hash']:
            raise Stop(f'{rel}: qe_collect {role} — DFT 단일점 에너지가 없거나 geometry_hash ≠ 앞방향 행')
        qe[role] = e
    return {'dir': d, 'rel': rel, 'sums': src_sums, 'rows': rows, 'far': far, 'w': ws, 'qe': qe, 'sums_map': sums, 'json': J}


def _hop_id(h):
    """li2s_screen.expected_escape_hops_for_orbit 의 hop_id 꼴 그대로 ('<from>-><to>|<끝 궤도>')."""
    return f"{int(h['from'])}->{int(h['to'])}|{h['final_orbit']}"


def neb_plan(ctx, st, src):
    """C* · 풀어낸 상태 → 경로 계획 (카드 §2 E3). (나) 탈출 = li2s_orbits.escape_hops (Cu/I 는 D04) — li2s_screen.expected_escape_hops_for_orbit
    가 C* 이름에서 따로 낸 hop_id 목록과 같아야 한다 (다르면 Stop) · (가) 첫 껍질 = first_shell_hops (8c 만 있는 묶음은 정의 안 됨 —
    경로 없음 · 이유 기록 · 순위에 안 쓴다) · (다) 먼 = far_hop (풀어낸 상태에서 옮긴 공공 · near = 남은 결함에 가까운 끝)."""
    fams, paths = {}, []
    for f in VAC_FAMILIES:
        fs, fam = FAMILIES[f], family_obj(f)
        c, r = src['rows'][f + '_cstar'], src['rows'][f + '_released']
        x, v = tuple(int(i) for i in c['X']), tuple(int(i) for i in c['V'])
        esc = O.escape_hops(fam, x, v, cu_i_escape=(st['D04'] if fam.k_x else None))
        try:
            exp = S.expected_escape_hops_for_orbit(c['orbit_id'], fs['site'], fs['k_v'], ctx['dec'])
        except ValueError as e:
            raise Stop(f'{f}: expected_escape_hops_for_orbit 거부 — {e}')
        ids = [_hop_id(h) for h in esc]
        if ids != exp['hop_ids'] or bool(esc) is not exp['has_first_shell_vacancy']:
            raise Stop(f"{f}: 계획한 탈출 홉 {len(ids)} 개 ≠ expected_escape_hops_for_orbit {len(exp['hop_ids'])} 개 "
                       f"(C* {c['orbit_id']}) — 수가 달라 돌리지 않는다")
        try:
            first, first_note = O.first_shell_hops(fam, x, v), None
        except O.Undefined as e:
            first, first_note = [], str(e)
        xr, vr = tuple(int(i) for i in r['X']), tuple(int(i) for i in r['V'])
        fh = O.far_hop(fam, xr, vr, int(src['far'][f]['site']), a_conv=ctx['a_uma'])
        near_far = 'final' if fh['d_to_A'] < fh['d_from_A'] - 1e-9 else 'initial'
        fams[f] = {'cstar_orbit': c['orbit_id'], 'cstar_geometry_hash': c['geometry_hash'], 'X': list(x), 'V': list(v),
                   'released_orbit': r['orbit_id'], 'released_geometry_hash': r['geometry_hash'], 'released_V': list(vr),
                   'w': int(src['w'][f]), 'far_site': int(src['far'][f]['site']), 'has_first_shell_vacancy': bool(esc),
                   'escape_hop_ids': ids, 'first_shell_note': first_note, 'near_sets': O.vacancy_near_sets(fam, x, v),
                   'far_hop': {k: fh[k] for k in ('from', 'to', 'd_from_A', 'd_to_A', 'n_tied', 'n_tied_after_sum', 'final_orbit')},
                   'far_near': near_far}
        for kind, hops, role, near in (('escape', esc, f + '_cstar', 'initial'), ('first_shell', first, f + '_cstar', 'initial'),
                                       ('far', [fh], f + '_released', near_far)):
            for h in hops:
                hid = _hop_id(h)
                paths.append({'idx': len(paths) + 1, 'path_id': f'{f}:{kind}:{hid}', 'family': f, 'kind': kind, 'source_role': role,
                              'from': int(h['from']), 'to': int(h['to']), 'multiplicity': int(h.get('multiplicity', 1)),
                              'final_orbit': h['final_orbit'], 'hop_id': hid, 'near': near})
    cnt = {(f, k): sum(p['family'] == f and p['kind'] == k for p in paths) for f in VAC_FAMILIES for k in NEB_KINDS}
    spec = ';'.join(f"{f}={cnt[f, 'escape']},{'-' if fams[f]['first_shell_note'] else cnt[f, 'first_shell']},{cnt[f, 'far']}"
                    for f in VAC_FAMILIES)
    return {'schema': SCHEMA_S03_PLAN, 'manifest_sha256': ctx['seal'], 'src_rel': src['rel'], 'src_sums': src['sums'],
            'decisions': {k: st[k] for k in ('D01', 'D02', 'D03', 'D04')}, 'families': fams, 'paths': paths, 'spec': spec,
            'n_paths': len(paths)}


def plan_line(plan, st):
    parts = []
    for f in VAC_FAMILIES:
        n = {k: sum(p['family'] == f and p['kind'] == k for p in plan['paths']) for k in NEB_KINDS}
        fst = '— (정의 안 됨 · 8c 만)' if plan['families'][f]['first_shell_note'] else str(n['first_shell'])
        parts.append(f"{f} 탈출 {n['escape']} · 첫 껍질 {fst} · 먼 {n['far']}")
    return (f"경로 계획 — {' | '.join(parts)} = {plan['n_paths']} 경로 ({plan['spec']}) · 상 {st['n_images_total']} · "
            f"{'CI 단계 (띠 → CI)' if st['D02'] == 'staged' else 'CI 처음부터'} · {st['D03']} · Cu/I {st['D04']} · "
            f"원자료 {plan['src_sums'][:12]}… · 봉인 {plan['manifest_sha256'][:12]}…")


def check_expect_plan(plan, spec):
    """블록이 박은 경로 수 (예 'CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,1' — 묶음마다 탈출 · 첫 껍질 · 먼) 와 계획이 같아야 한다."""
    if spec is None:
        return
    if str(spec).strip() != plan['spec']:
        raise Stop(f"경로 계획 {plan['spec']} ≠ 블록이 기대한 {spec!r} — 경로 수가 달라 돌리지 않는다 (사용자 결정)")


def _plan_sha(plan):
    return hashlib.sha256(S._canon_json(plan)).hexdigest()


def _neb_meta(ctx, st, plan):
    return {'schema': SCHEMA_S03_RUN, 'manifest_sha256': ctx['seal'], 'src_rel': plan['src_rel'], 'src_sums': plan['src_sums'],
            'plan_sha256': _plan_sha(plan), 'spec': plan['spec'], 'n_paths': plan['n_paths'], 'settings': st, 'a_conv_A': ctx['a_uma']}


def _same_neb_meta(R, meta, plan):
    mp = os.path.join(R, 'neb_meta.json')
    if not os.path.exists(mp):
        raise Stop(f'{_rel(mp)} 이 없다 — neb-init 먼저 (러너가 한다)')
    old = _read_json(mp)
    if meta != {k: v for k, v in old.items() if k != 'created'}:
        raise Stop(f'{_rel(mp)} 이 이번 봉인 · 원자료 · 계획 · 설정과 다르다 — 섞지 않는다 (다른 폴더를 쓰거나 사용자 결정)')
    if _read_json(os.path.join(R, 'neb_plan.json')) != plan:
        raise Stop(f'{_rel(R)}/neb_plan.json 이 이번 계획과 다르다 — 섞지 않는다')


def neb_init(ctx, st, plan, R):
    """S0-3 실행 폴더 — neb_meta.json (봉인 · 원자료 지문 · 계획 해시 · 설정) · neb_plan.json · plan.txt (watch 용). 있으면 같아야 이어 돈다."""
    if os.path.exists(os.path.join(R, 'run_meta.json')):
        raise Stop(f'{_rel(R)} 는 S0-1 실행 폴더다 (run_meta.json) — S0-3 은 다른 폴더에서 (섞지 않는다)')
    meta = _neb_meta(ctx, st, plan)
    mp, pp = os.path.join(R, 'neb_meta.json'), os.path.join(R, 'neb_plan.json')
    os.makedirs(os.path.join(R, 'neb', 'log'), exist_ok=True)
    if os.path.exists(mp):
        _same_neb_meta(R, meta, plan)
        return 'exists'
    _write_json(pp + '.tmp', plan)
    os.replace(pp + '.tmp', pp)
    cnt = {k: sum(p['kind'] == k for p in plan['paths']) for k in NEB_KINDS}
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE=S03\nPATHS={plan['n_paths']}\n" + ''.join(f"N_{f}={sum(p['family'] == f for p in plan['paths'])}\n" for f in VAC_FAMILIES)
                 + f"ESC={cnt['escape']}\nFIRST={cnt['first_shell']}\nFAR={cnt['far']}\nSPEC={plan['spec']}\n")
    fd, tmp = tempfile.mkstemp(dir=R, prefix='.neb_meta.')
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        json.dump(dict(meta, created=datetime.now().isoformat(timespec='seconds')), fh, ensure_ascii=False, indent=1)
    try:
        os.link(tmp, mp)
    except FileExistsError:
        raise Stop(f'{_rel(mp)} 을 다른 쪽이 먼저 만들었다')
    finally:
        os.unlink(tmp)
    return 'new'


def require_neb_run(ctx, st, plan, R):
    meta = _neb_meta(ctx, st, plan)
    _same_neb_meta(R, meta, plan)
    return meta


class _Cur:
    """조각의 지금 상태 — neb/cur.s<i>of<n>.txt 를 통째로 바꿔 쓴다 (PATH · STAGE · STEP · FMAX · TIME · watch 가 읽는다 · 판정에 안 쓴다)."""

    def __init__(self, R, i, n):
        self.p = os.path.join(R, 'neb', f'cur.s{i}of{n}.txt')
        self.d = {'path': '—', 'stage': '시작', 'step': '', 'fmax': '', 'time': ''}

    def set(self, **kw):
        self.d.update(kw)
        self.d['time'] = datetime.now().strftime('%H:%M:%S')
        os.makedirs(os.path.dirname(self.p), exist_ok=True)
        with open(self.p + '.tmp', 'w', encoding='utf-8') as fh:
            fh.write(''.join(f'{k.upper()}={v}\n' for k, v in self.d.items()))
        os.replace(self.p + '.tmp', self.p)


class _NebLog:
    """ASE 최적화기 로그 줄 (머리 'Step Time Energy fmax' + 'FIRE: 걸음 시각 에너지 fmax') → 파일 + 지금 상태 (_Cur).
    머리는 최적화기마다 한 번 — D02 staged 면 둘째 머리부터 CI. 줄을 못 읽으면 상태만 안 바꾼다 (NEB 를 멈추지 않는다 ·
    기록 값 (수렴 · 걸음 · fmax · climb) 은 li2s_screen.uma_neb 가 준다 · 이것은 watch 표시와 'ci_ran' 기록용)."""

    def __init__(self, path, cur, staged):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.fh = open(path, 'w', encoding='utf-8')
        self.cur, self.staged, self.segments = cur, staged, []

    def write(self, s):
        self.fh.write(s)
        self.fh.flush()
        for ln in str(s).splitlines():
            t = ln.split()
            if t[:1] == ['Step']:
                self.segments.append(0)
            elif len(t) >= 5 and t[0].endswith(':') and self.segments:
                try:
                    step, fm = int(t[1]), float(t[-1])
                except ValueError:
                    continue
                self.segments[-1] = step
                if self.cur is not None:
                    self.cur.set(stage='NEB CI 켬' if self.ci_ran() else 'NEB 띠 (CI 끔)', step=sum(self.segments), fmax=f'{fm:.4f}')
        return len(s)

    def flush(self):
        self.fh.flush()

    def close(self):
        if not self.fh.closed:
            self.fh.close()

    def ci_ran(self):
        return len(self.segments) >= 2 if self.staged else bool(self.segments)


def path_profile(neb, moving, cell, near, symbols, pos_i, pos_f, why=None):
    """경로 곡선 판독 (li2s_screen.neb_profile — 봉우리 수 · 구경꾼 0.8 Å · 끝점 · 뛰는 원자). NEB 를 안 돌린 경로 (끝점 이완 미수렴 ·
    끝점 자리 바뀜) 는 KRA · 탈출 · 포획 = undefined (값 없음 · 0 아님 — e3_summary 가 그 묶음 탈출 최소를 failed 로 둔다)."""
    if neb is None:
        u = S.undefined(f'NEB 안 돌림 — {why}', 'eV')
        return {'KRA': u, 'escape': u, 'capture': u, 'flags': [], 'reasons': [str(why)]}
    return S.neb_profile(neb['energies_eV'], bool(neb['converged']), neb['positions_A'], moving=moving, cellA=cell, near=near,
                         symbols=symbols, moving_symbol='Li', expected_endpoints=(pos_i, pos_f))


def _clean_typed(tv):
    S.check(tv)
    return {k: ([_fin(x) for x in v] if k == 'curve_eV' else (_fin(v) if isinstance(v, float) else v)) for k, v in tv.items()}


def _clean_profile(pr):
    out = {k: _clean_typed(pr[k]) for k in ('KRA', 'escape', 'capture')}
    for k in ('E_saddle_eV', 'spectator_max_A', 'moving_disp_A', 'asym_eV'):
        out[k] = _fin(pr.get(k))
    out['n_peaks'] = None if pr.get('n_peaks') is None else int(pr['n_peaks'])
    out['flags'] = sorted(str(x) for x in pr.get('flags') or [])
    out['reasons'] = [str(x)[:300] for x in pr.get('reasons') or []]
    return out


def _endpoint_rec(rr, sc, pos, cell, syms, extra=None):
    out = {'converged': bool(rr['converged']), 'n_steps': int(rr['n_steps']), 'fmax_final': _fin(rr.get('fmax_final')),
           'energy': _clean_tv(S.apply_site_check(rr['energy'], sc)),
           'site': {'reconstructed': bool(sc['reconstructed']), 'reasons': [str(x)[:300] for x in sc.get('reasons', [])][:10],
                    'max_disp_A': _fin(sc.get('max_disp_A')), 'empty_8c_expected': [int(i) for i in sc.get('empty_8c_before') or []],
                    'empty_8c_after': [int(i) for i in sc.get('empty_8c_after') or []]},
           'geometry_hash': geometry_hash(cell, syms, pos), 'positions_A': pos}
    if extra:
        out.update(extra)
    return out


def run_path(ctx, st, src, meta, path, calc, R, shard, cache, cur=None):
    """경로 하나 — 시작 끝점 (원자료 좌표 · UMA 단일점 = 원자료 단일점 0.01 eV 안 · 매니페스트 uma_relax — 이미 이완됐으면 0 걸음) →
    끝 끝점 (hop_endpoint 로 Li 하나만 옮김 · 이완) → 자리 검사 둘 → 끝점이 멀쩡하면 li2s_screen.uma_neb → 곡선 판독 → 기록 한 줄.
    끝점 이완 미수렴 · NEB 미수렴 · 곡선 판독 실패 = failed (값 없음 · 기록하고 다음 경로 · 멈춤은 회수 C) · 끝점 자리 바뀜 = flagged site_reconstructed (NEB 안 돌림) ·
    봉우리 둘 이상 · 구경꾼 > 0.8 Å = flagged '안장점 하나 아님'."""
    f = path['family']
    fam = family_obj(f)
    row = src['rows'][path['source_role']]
    syms = [str(s) for s in row['symbols']]
    smap = [tuple(s) for s in row['smap']]
    cell = np.asarray(ctx['cell_A'], float)
    X, V = tuple(row['X']), tuple(row['V'])
    t0 = time.monotonic()
    if cur is not None:
        cur.set(path=f"{path['idx']} {path['path_id']}", stage='끝점 이완', step='', fmax='')
    key = path['source_role']
    if key not in cache:
        at, _ = build(ctx, f, X, V)
        at.positions = np.asarray(row['positions_A'], float)
        at.calc = calc
        e_sp = float(at.get_potential_energy())
        ref = float(row['uma']['energy_sp_eV'])
        if not math.isfinite(e_sp) or abs(e_sp - ref) > SP_RELAX_TOL_EV:
            raise Stop(f'{key}: UMA 단일점 {e_sp:.6f} ≠ 원자료 단일점 {ref:.6f} eV (> {SP_RELAX_TOL_EV}) — 같은 구조 · 같은 계산기가 아니다')
        ri = S.uma_relax(at, calc, fmax=ctx['fmax'], steps=ctx['steps'], cell_filter=False)
        pi = _round_pos(at.positions)
        cache[key] = (pi, ri, site_check_pos(ctx, pi, smap, syms), e_sp, ref)
    pi, ri, sci, e_sp, ref = cache[key]
    ini, _ = build(ctx, f, X, V)
    ini.positions = np.asarray(pi, float)
    fin, smap_f, k = O.hop_endpoint(ini, smap, fam, path['from'], path['to'], ctx['a_uma'])
    rf = S.uma_relax(fin, calc, fmax=ctx['fmax'], steps=ctx['steps'], cell_filter=False)
    pf = _round_pos(fin.positions)
    scf = site_check_pos(ctx, pf, smap_f, syms)
    eps = {'initial': _endpoint_rec(ri, sci, pi, cell, syms, {'e_sp_eV': e_sp, 'src_energy_sp_eV': ref}),
           'final': _endpoint_rec(rf, scf, pf, cell, syms)}
    t_end = time.monotonic() - t0
    nb, flags, why = None, [], None
    if not (ri['converged'] and rf['converged']):
        bad = [s for s, r in (('시작', ri), ('끝', rf)) if not r['converged']]
        why = f"끝점 이완 미수렴 ({' · '.join(bad)} · FIRE fmax {ctx['fmax']} · {ctx['steps']} 걸음)"
    elif sci['reconstructed'] or scf['reconstructed']:
        bad = [s for s, c in (('시작', sci), ('끝', scf)) if c['reconstructed']]
        why = f"site_reconstructed — 끝점 자리 바뀜 ({' · '.join(bad)}) · NEB 안 돌림 · 에너지는 기록 (카드 §2 E2 · E3 끝점에서 뺀다)"
        flags = ['site_reconstructed']
    else:
        fin.positions = np.asarray(pf, float)
        if cur is not None:
            cur.set(stage='NEB 띠 (CI 끔)' if st['D02'] == 'staged' else 'NEB CI 켬')
        nl = _NebLog(os.path.join(R, 'neb', 'log', f"p{path['idx']:02d}.log"), cur, st['D02'] == 'staged')
        kw = {'band_fmax': st['band_fmax_eV_A']} if st['D02'] == 'staged' else {}
        t1 = time.monotonic()
        try:
            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=st['fmax_eV_A'], steps=st['steps'], logfile=nl, **kw)
        finally:
            nl.close()
        if rn['n_images_total'] != st['n_images_total']:
            raise Stop(f"uma_neb 상 {rn['n_images_total']} ≠ 설정 {st['n_images_total']} (D01) — 구동기와 판독기가 어긋났다")
        nb = {'converged': bool(rn['converged']), 'fmax_final': _fin(rn['fmax_final']), 'n_steps': int(rn['n_steps']),
              'n_images_total': int(rn['n_images_total']), 'tangent': str(rn['tangent']), 'ci': str(rn['ci']), 'climb': bool(rn['climb']),
              'ci_ran': nl.ci_ran(), 'segments': list(nl.segments), 'wall_s': round(time.monotonic() - t1, 3),
              'energies_eV': [_fin(e) for e in rn['energies_eV']], 'positions_A': [_round_pos(p) for p in rn['positions']]}
    prof = _clean_profile(path_profile(nb, k, cell, path['near'], syms, pi, pf, why))
    if nb is None:
        state = 'flagged' if flags else 'failed'
    else:
        state = prof['KRA']['status']
        if state == 'failed':
            why = (f"NEB 미수렴 (fmax {_f3(nb['fmax_final'])} > {st['fmax_eV_A']} · {nb['n_steps']} 걸음)" if not nb['converged']
                   else 'NEB 곡선 판독 실패 — ' + '; '.join(prof['reasons']))
        elif state == 'flagged':
            flags, why = list(prof['flags']), '; '.join(prof['reasons'])
    rec = {'schema': SCHEMA_S03_REC, 'path_id': path['path_id'], 'idx': path['idx'], 'family': f, 'kind': path['kind'], 'state': state,
           'flags': flags, 'reason': why, 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'src_sums': meta['src_sums'],
           'hop': {kk: path[kk] for kk in HOP_KEYS}, 'source_role': path['source_role'], 'near': path['near'],
           'moving_atom': int(k), 'moving_symbol': syms[k], 'wall_s': round(time.monotonic() - t0, 3), 'endpoint_wall_s': round(t_end, 3),
           'shard': shard, 'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds'), 'profile': prof,
           'endpoints': eps, 'neb': nb, 'symbols': syms, 'cell_A': cell.tolist()}
    validate_neb_record(ctx, meta, {path['path_id']: path}, rec, 'new')
    return rec


def _pos_ok(pos, nat):
    try:
        P = np.asarray(pos, float)
    except (TypeError, ValueError):
        return False
    return P.shape == (nat, 3) and bool(np.isfinite(P).all())


def validate_neb_record(ctx, meta, idx, rec, where):
    """경로 기록 한 줄 — 형식 · 봉인 · 원자료 · 계획 · 이름표 · 상태 ↔ 표지 · 끝점 (수렴 · 자리) ↔ NEB 유무 · 곡선 · 판독 · 좌표."""
    if not isinstance(rec, dict) or rec.get('schema') != SCHEMA_S03_REC:
        raise Stop(f'{where}: 경로 기록 형식이 아니다')
    if ctx['seal'] != rec.get('manifest_sha256'):
        raise Stop(f"{where}: 다른 봉인의 경로 기록 ({str(rec.get('manifest_sha256'))[:12]}…) — 섞지 않는다 (사용자 결정)")
    if rec.get('plan_sha256') != meta['plan_sha256'] or rec.get('src_sums') != meta['src_sums']:
        raise Stop(f'{where}: 다른 계획 · 원자료의 경로 기록 — 섞지 않는다 (사용자 결정)')
    p = idx.get(rec.get('path_id'))
    if p is None:
        raise Stop(f"{where}: 계획에 없는 경로 {rec.get('path_id')!r}")
    if any(rec.get(kk) != p[kk] for kk in ('idx', 'family', 'kind', 'source_role', 'near')) or rec.get('hop') != {kk: p[kk] for kk in HOP_KEYS}:
        raise Stop(f"{where}: {p['path_id']} 의 이름표 (번호 · 묶음 · 종류 · 출발 · 홉) 가 계획과 다르다")
    state, flags, why = rec.get('state'), rec.get('flags'), rec.get('reason')
    if state not in ('ok', 'flagged', 'failed') or not isinstance(flags, list) or any(x not in NEB_FLAGS for x in flags):
        raise Stop(f'{where}: 상태 · 표지 {state!r} · {flags!r}')
    if (state == 'ok' and flags) or (state == 'flagged' and not flags) or (state == 'failed' and (flags or not why)):
        raise Stop(f'{where}: 상태 {state} 와 표지 {flags} · 이유가 맞지 않는다')
    syms = rec.get('symbols')
    if not isinstance(syms, list) or composition(syms) != S.G0_ROLE_COMPOSITION[p['source_role']]:
        raise Stop(f"{where}: 원소 목록 · 조성이 출발 구조 ({p['source_role']}) 와 다르다")
    nat = len(syms)
    if not _pos_ok(rec.get('cell_A'), 3) or not np.allclose(np.asarray(rec['cell_A'], float), ctx['cell_A'], atol=1e-9, rtol=0):
        raise Stop(f'{where}: 셀 ≠ 봉인 host.uma 3×3×3')
    k = rec.get('moving_atom')
    if isinstance(k, bool) or not isinstance(k, int) or not 0 <= k < nat or syms[k] != 'Li' or rec.get('moving_symbol') != 'Li':
        raise Stop(f'{where}: 뛰는 원자 {k!r} 가 Li 가 아니다')
    eps = rec.get('endpoints') or {}
    for side in ('initial', 'final'):
        e = eps.get(side) if isinstance(eps.get(side), dict) else {}
        try:
            S.check(e.get('energy'))
        except S.TypedError as x:
            raise Stop(f'{where}: {side} 끝점 에너지 형식 — {x}')
        if (not _pos_ok(e.get('positions_A'), nat) or not isinstance(e.get('converged'), bool)
                or not isinstance((e.get('site') or {}).get('reconstructed'), bool)):
            raise Stop(f'{where}: {side} 끝점 (좌표 · 수렴 · 자리 검사) 이 없다')
        if e.get('geometry_hash') != geometry_hash(rec['cell_A'], syms, e['positions_A']):
            raise Stop(f'{where}: {side} 끝점 geometry_hash 가 좌표와 맞지 않는다')
    conv = eps['initial']['converged'] and eps['final']['converged']
    moved = eps['initial']['site']['reconstructed'] or eps['final']['site']['reconstructed']
    nb = rec.get('neb')
    if not conv:
        if state != 'failed' or nb is not None:
            raise Stop(f'{where}: 끝점 이완이 미수렴인데 failed 가 아니거나 NEB 기록이 있다')
    elif moved:
        if state != 'flagged' or flags != ['site_reconstructed'] or nb is not None:
            raise Stop(f'{where}: 끝점 자리가 바뀌었는데 site_reconstructed 표지 · NEB 없음이 아니다')
    elif not isinstance(nb, dict) or 'site_reconstructed' in flags:
        raise Stop(f'{where}: 끝점이 멀쩡한데 NEB 기록이 없다 (또는 site 표지가 있다)')
    prof = rec.get('profile') if isinstance(rec.get('profile'), dict) else {}
    try:
        kra = S.check(prof.get('KRA'))['status']
        for kk in ('escape', 'capture'):
            S.check(prof.get(kk))
    except S.TypedError as x:
        raise Stop(f'{where}: 곡선 판독 값 형식 — {x}')
    if nb is None:
        if kra != 'undefined':
            raise Stop(f'{where}: NEB 를 안 돌렸는데 장벽 값이 있다')
    else:
        E, P = nb.get('energies_eV'), nb.get('positions_A')
        n_img = meta['settings']['n_images_total']
        if (not isinstance(E, list) or len(E) != n_img or not isinstance(P, list) or len(P) != n_img
                or not all(_pos_ok(q, nat) for q in P) or not isinstance(nb.get('converged'), bool)):
            raise Stop(f'{where}: NEB 상 {n_img} 개의 에너지 · 좌표가 아니다')
        if kra != state or sorted(prof.get('flags') or []) != sorted(flags):
            raise Stop(f'{where}: 곡선 판독 ({kra} {prof.get("flags")}) 과 기록 상태 ({state} {flags}) 가 다르다')
        if state != 'failed' and (not nb['converged'] or any(_fin(x) is None for x in E)):
            raise Stop(f'{where}: NEB 미수렴 · 값 없는 상인데 상태가 {state}')
    w_s = _fin(rec.get('wall_s'))
    if w_s is None or w_s < 0:
        raise Stop(f'{where}: 벽시계 wall_s')


def neb_rec_paths(R):
    return sorted(glob.glob(os.path.join(R, 'neb', 'paths.s*of*.jsonl')))


def neb_load(ctx, R, meta, plan, own=None):
    """조각 파일 전부의 경로 기록 (검사 · 같은 경로 두 줄이면 Stop). own (지금 쓰는 조각 파일) 밖의 잘린 꼬리만 건너뛴다."""
    idx = {p['path_id']: p for p in plan['paths']}
    recs, seen = [], {}
    for p in neb_rec_paths(R):
        torn_ok = own is not None and os.path.abspath(own) != os.path.abspath(p)
        for r in read_jsonl(ctx, p, tolerate_tail=torn_ok, validate=lambda c, rec, w: validate_neb_record(c, meta, idx, rec, w)):
            if r['path_id'] in seen:
                raise Stop(f"경로 {r['path_id']} 기록이 두 줄 ({seen[r['path_id']]} · {os.path.basename(p)}) — 섞지 않는다")
            seen[r['path_id']] = os.path.basename(p)
            recs.append(r)
    return recs


def failed_brief(failed, n_reason=90):
    """실패 경로 목록 → 'idx · path_id · 이유; …' (계획 순 · 이유는 n_reason 글자까지 — 판정 줄 · 멈춤 줄용 · 전체는 e3.json)."""
    return '; '.join(f"{r['idx']} · {r['path_id']} · {str(r.get('reason') or '')[:n_reason]}" for r in sorted(failed, key=lambda r: r['idx']))


def neb_todo(ctx, R, meta, plan, i, n):
    """조각 i/n 이 맡은 경로 (계획 순 i 번째부터 n 개마다) 중 기록이 없는 것 — failed 기록도 기록이다 (다시 붙여도 다시 안 돈다 ·
    설정이 봉인이라 같은 설정으로 다시 돌려도 같은 곡선 · 멈춤은 회수 C 에서 — 사용자 결정)."""
    mine = plan['paths'][i::n]
    own = os.path.join(R, 'neb', f'paths.s{i}of{n}.jsonl')
    recs = neb_load(ctx, R, meta, plan, own=own)
    done = {r['path_id'] for r in recs}
    return mine, [p for p in mine if p['path_id'] not in done], own


def run_neb(ctx, st, src, meta, plan, R, calc, i, n, todo, own, cur=None, log=print):
    """맡은 경로를 차례로 — 경로마다 기록 한 줄 (바로 flush · fsync). failed (끝점 이완 미수렴 · NEB 미수렴 · 곡선 판독 실패) 도
    적고 다음 경로로 간다 (S0-1 U 단계와 같은 꼴 · 사용자 12-17 — 멈춤은 회수 C 에서). 예외 · 단일점 대조 실패 (Stop) 는 기록 없이
    그 자리에서 멈춘다. → 이 조각이 이번에 적은 failed 수."""
    cache, nfail = {}, 0
    for k, p in enumerate(todo, 1):
        recs = neb_load(ctx, R, meta, plan, own=own)
        if p['path_id'] in {r['path_id'] for r in recs}:
            continue
        rec = run_path(ctx, st, src, meta, p, calc, R, f'{i}/{n}', cache, cur)
        append_jsonl(own, rec)
        nb = rec['neb'] or {}
        log(f"[{i}/{n}] {k}/{len(todo)} 경로 {p['idx']}/{plan['n_paths']} {p['path_id']} {rec['state']}"
            f"{(' ' + ','.join(rec['flags'])) if rec['flags'] else ''} · NEB 걸음 {nb.get('n_steps', '—')} · CI {nb.get('ci_ran', '—')} · "
            f"{rec['wall_s']:.1f} s")
        nfail += rec['state'] == 'failed'
    return nfail


def _records_digest(recs):
    return hashlib.sha256(b''.join(S._canon_json(r) + b'\n' for r in sorted(recs, key=lambda r: r['idx']))).hexdigest()


def _tree_bytes(d):
    return {os.path.relpath(os.path.join(dp, fn), d): open(os.path.join(dp, fn), 'rb').read() for dp, _, fns in os.walk(d) for fn in fns}


def g0_6_pick(src, plan, by, prof):
    """카드 §4 G0 ⑥ — S0-5 DFT NEB 두 경로: Zr 탈출 (0 단계 DFT 단일점에서 낮은 Zr 상태의 C* · UMA 탈출 장벽이 가장 낮은 홉) +
    Cu/I 탈출 (같은 규칙). 낮은 상태 = li2s_screen.pick_lower_state (원자료 qe_collect 의 Zr8c_cstar · Zr4b_cstar · D08) ·
    홉 = li2s_screen.lowest_escape. 그 묶음의 탈출 홉이 하나라도 ok 가 아니면 (표지 · 값 없음) 가장 낮은 홉을 못 정한다 →
    'impossible' (판독기 gate_g0 ⑥ 도 탈출 홉 전부의 ok 값을 요구한다)."""
    try:
        state, delta = S.pick_lower_state(S.ok(src['qe']['Zr8c_cstar'], 'eV/cell'), S.ok(src['qe']['Zr4b_cstar'], 'eV/cell'))
    except (ValueError, S.TypedError) as e:
        return {'status': 'impossible', 'reason': f'Zr 두 상태의 DFT 단일점으로 낮은 상태를 못 고른다 — {e}'}
    zf = 'Zr8c' if state == '8c' else 'Zr4b'
    out = {'status': 'ok', 'rule': '카드 §4 G0 ⑥ · Zr = 0 단계 DFT 단일점에서 낮은 상태 (D08) 의 C* · 홉 = UMA 탈출 장벽이 가장 낮은 것 · Cu/I 같은 규칙',
           'zr_state': state, 'zr_family': zf, 'zr_dft_delta_8c_minus_4b_eV_per_cell': delta,
           'zr_state_source': f"{plan['src_rel']}/collect/qe_collect.json (Zr8c_cstar · Zr4b_cstar · li2s_screen.pick_lower_state)", 'hops': {}}
    why = []
    for key, f in (('Zr', zf), ('CuI', 'CuI')):
        esc = [p for p in plan['paths'] if p['family'] == f and p['kind'] == 'escape']
        if not esc:
            why.append(f'{key} ({f}): C* 에 첫 껍질 공공이 없어 탈출 홉이 없다')
            continue
        bad = [f"{p['idx']} {prof[p['path_id']]['escape']['status']} {','.join(by[p['path_id']]['flags'])}".strip()
               for p in esc if prof[p['path_id']]['escape']['status'] != 'ok']
        if bad:
            why.append(f'{key} ({f}): 탈출 홉 {len(bad)}/{len(esc)} 이 ok 가 아니다 ({"; ".join(bad)}) — 가장 낮은 홉을 못 정한다')
            continue
        j = S.lowest_escape([prof[p['path_id']] for p in esc])
        p = esc[j]
        r = by[p['path_id']]
        out['hops'][key] = {'family': f, 'path_id': p['path_id'], 'idx': p['idx'], **{kk: p[kk] for kk in HOP_KEYS},
                            'n_escape_hops': len(esc), 'escape': prof[p['path_id']]['escape'], 'cstar_orbit': plan['families'][f]['cstar_orbit'],
                            'cstar_geometry_hash': plan['families'][f]['cstar_geometry_hash'],
                            'initial_geometry_hash': r['endpoints']['initial']['geometry_hash'],
                            'final_geometry_hash': r['endpoints']['final']['geometry_hash'],
                            'uma_escape_hops': [{'path_id': q['path_id'], 'from': q['from'], 'to': q['to'], 'hop_id': q['hop_id'],
                                                 'uma': prof[q['path_id']]['escape'],
                                                 'initial_geometry_hash': by[q['path_id']]['endpoints']['initial']['geometry_hash'],
                                                 'final_geometry_hash': by[q['path_id']]['endpoints']['final']['geometry_hash']} for q in esc]}
    if why:
        return {'status': 'impossible', 'reason': ' / '.join(why), 'zr_state': state, 'zr_family': zf,
                'zr_dft_delta_8c_minus_4b_eV_per_cell': delta, 'hops': out['hops']}
    return out


def neb_collect(ctx, st, src, plan, meta, R, log=print):
    """기록 → 곡선 판독 다시 셈 (기록 값으로 · 기록된 판독과 같아야) → 묶음마다 li2s_screen.e3_summary → G0 ⑥ 고르기 → neb_collect/.
    기록 없는 경로가 있으면 쓰지 않고 Stop · 실패 경로가 있거나 고르기가 안 되면 neb_collect/ 를 쓴 뒤 (E3 줄 · 고르기 시도 ·
    실패 목록은 남긴다 — failed 는 e3_summary 대로 번진다) Stop (멈춤 자리 C · 다시 불러도 같은 Stop)."""
    recs = neb_load(ctx, R, meta, plan)
    by = {r['path_id']: r for r in recs}
    miss = [p['path_id'] for p in plan['paths'] if p['path_id'] not in by]
    if miss:
        raise Stop(f"기록 없는 경로 {len(miss)}/{plan['n_paths']} (예 {miss[:2]}) — 기록 수 ≠ 계획 (블록을 다시 붙이면 남은 경로만 돈다)")
    failed = sorted((r for r in recs if r['state'] == 'failed'), key=lambda r: r['idx'])
    prof = {}
    for p in plan['paths']:
        r = by[p['path_id']]
        pr = _clean_profile(path_profile(r['neb'], r['moving_atom'], r['cell_A'], r['near'], r['symbols'],
                                         r['endpoints']['initial']['positions_A'], r['endpoints']['final']['positions_A'], r['reason']))
        if S._canon_json(pr) != S._canon_json(r['profile']):
            raise Stop(f"{p['path_id']}: 기록된 곡선 판독 ≠ 기록 값으로 다시 셈 — 기록이 바뀌었다 (섞지 않는다)")
        prof[p['path_id']] = pr
    rows, n_asym = {}, 0
    for f in VAC_FAMILIES:
        pf, fs = plan['families'][f], FAMILIES[f]
        ps = [p for p in plan['paths'] if p['family'] == f]
        esc = [{'hop_id': p['hop_id'], 'escape': prof[p['path_id']]['escape']} for p in ps if p['kind'] == 'escape']
        farp = next(p for p in ps if p['kind'] == 'far')
        try:
            summ = S.e3_summary(esc, prof[farp['path_id']], bool(pf['has_first_shell_vacancy']), ctx['dec'],
                                cstar_orbit=pf['cstar_orbit'], site=fs['site'], k_v=fs['k_v'])
        except (ValueError, KeyError, S.TypedError) as e:
            raise Stop(f'{f}: e3_summary 거부 — {e}')
        asym = '비대칭' in ' '.join(summ['E3_far_KRA'].get('notes') or []) or '비대칭' in (summ['E3_far_KRA'].get('flags') or [])
        n_asym += asym
        hop = {kk: (S.hop_line(summ[kk]['value'], HOP_T_K) if summ[kk].get('value') is not None else None)
               for kk in ('E3_escape_min', 'E3_far_KRA')}
        rows[f] = {'cstar_orbit': pf['cstar_orbit'], 'released_orbit': pf['released_orbit'], 'E3_escape_min': summ['E3_escape_min'],
                   'E3_far_KRA': summ['E3_far_KRA'], 'missing_escape_hops': summ['missing_escape_hops'], 'far_asymmetric': asym,
                   'hop_check_line': hop, 'hop_check_T_K': HOP_T_K,
                   'first_shell': ('정의 안 됨 — ' + pf['first_shell_note']) if pf['first_shell_note'] else '기록만 (덫 안 맴돌기 · 순위에 안 쓴다)',
                   'paths': [{'idx': p['idx'], 'path_id': p['path_id'], 'kind': p['kind'], 'hop_id': p['hop_id'], 'multiplicity': p['multiplicity'],
                              'state': by[p['path_id']]['state'], 'flags': by[p['path_id']]['flags'],
                              **{kk: prof[p['path_id']][kk] for kk in ('KRA', 'escape', 'capture', 'n_peaks', 'spectator_max_A', 'asym_eV')}}
                             for p in ps]}
    pick = g0_6_pick(src, plan, by, prof)
    nflag = {x: sum(x in r['flags'] for r in recs) for x in NEB_FLAGS}
    e3 = {'schema': SCHEMA_S03_E3, 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'src_sums': meta['src_sums'],
          'tool': TOOL_SHA16, 'records_sha256': _records_digest(recs), 'n_paths': plan['n_paths'], 'flags': nflag, 'far_asymmetric': n_asym,
          'families': rows, 'g0_6_pick': pick,
          'failed_paths': [{'idx': r['idx'], 'path_id': r['path_id'], 'reason': r['reason']} for r in failed],
          'note': 'E3 줄 (UMA) — 순위 · G1 · G4 판정은 여기서 안 한다 · G0 ⑥ 숫자 판정은 S0-5 DFT NEB 뒤 (gate_g0) · 값은 절대값으로 인용하지 않는다'}
    cdir = os.path.join(R, 'neb_collect')
    tmp = cdir + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    _write_json(os.path.join(tmp, 'e3.json'), e3)
    with open(os.path.join(tmp, 'summary.txt'), 'w', encoding='utf-8') as fh:
        for p in plan['paths']:
            r = by[p['path_id']]
            nb = r['neb'] or {}
            fh.write(f"{p['idx']}\t{p['path_id']}\t{r['state']}\t{','.join(r['flags']) or '—'}\t끝점 걸음 "
                     f"{r['endpoints']['initial']['n_steps']}/{r['endpoints']['final']['n_steps']}\tNEB 걸음 {nb.get('n_steps', '—')}"
                     f"\tCI {nb.get('ci_ran', '—')}\t벽시계 {r['wall_s']} s\n")
    if os.path.isdir(cdir):   # 앞 회수가 있으면 — 다시 만든 것과 바이트까지 같을 때만 그대로 둔다
        if _tree_bytes(cdir) != _tree_bytes(tmp):
            raise Stop(f'{_rel(cdir)} 가 이미 있고 다시 만든 것과 다르다 — 섞지 않는다 (사용자 결정 · 다시 만든 것은 neb_collect.tmp)')
        shutil.rmtree(tmp)
        log(f'  회수 — 앞 회수 {_rel(cdir)} 와 같다 (그대로 둔다)')
    else:
        os.rename(tmp, cdir)
        log(f"  회수 끝 — 경로 {len(recs)}/{plan['n_paths']} · 실패 {len(failed)} · 표지 {sum(nflag.values())} · E3 줄 3 묶음 · G0 ⑥ "
            f"{'고르기 됨 (Zr · CuI 홉 하나씩)' if pick['status'] == 'ok' else '고르기 불가'} ({_rel(cdir)})")
    if failed:
        raise Stop(f"실패 경로 {len(failed)} ({failed_brief(failed)}) · G0 ⑥ {'고르기 됨' if pick['status'] == 'ok' else '고르기 불가'} "
                   f"(사용자 결정 · E3 줄 · 실패 목록은 neb_collect/e3.json 에 남았다)")
    if pick['status'] != 'ok':
        raise Stop(f"G0 ⑥ 고르기 불가 — {pick['reason']} (사용자 결정 · E3 줄은 neb_collect/e3.json 에 남았다)")
    return e3


def _neb_counts(R):
    """판정 줄 · watch 용 셈 — 줄마다 느슨히 읽는다 (잘린 줄 · 다른 형식은 건너뜀 · 판정은 neb-collect 가 한다)."""
    n = {'total': 0, 'failed': 0, 'flagged': 0, 'site_reconstructed': 0, '안장점 하나 아님': 0, 'failed_list': []}
    for p in neb_rec_paths(R):
        for raw in open(p, 'rb').read().split(b'\n'):
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(rec, dict) or rec.get('schema') != SCHEMA_S03_REC:
                continue
            n['total'] += 1
            n['failed'] += rec.get('state') == 'failed'
            if rec.get('state') == 'failed':
                n['failed_list'].append({'idx': rec.get('idx', 0), 'path_id': rec.get('path_id', '?'), 'reason': rec.get('reason')})
            n['flagged'] += rec.get('state') == 'flagged'
            for x in ('site_reconstructed', '안장점 하나 아님'):
                n[x] += x in (rec.get('flags') or [])
    return n


def verdict_s03(R):
    """S0-3 결과 전 기준 (S0-3 블록 노트) 과 대조한 한 줄 — 멈춤은 실패가 아니라 미리 정한 멈춤 자리다."""
    c = _neb_counts(R)
    N = '?'
    try:
        N = re.search(r'^PATHS=(\d+)$', open(os.path.join(R, 'plan.txt'), encoding='utf-8').read(), re.M).group(1)
    except (OSError, AttributeError):
        pass
    stop = ''
    sp = os.path.join(R, 'STOPPED.txt')
    if os.path.exists(sp):
        stop = open(sp, encoding='utf-8', errors='replace').read().strip().splitlines()[-1][:300]
    e3 = None
    try:
        e3 = json.load(open(os.path.join(R, 'neb_collect', 'e3.json'), encoding='utf-8'))
    except (OSError, ValueError):
        pass
    core = (f"경로 {c['total']}/{N} · 실패 {c['failed']} · 표지 {c['flagged']} (안장점 하나 아님 {c['안장점 하나 아님']} · "
            f"site_reconstructed {c['site_reconstructed']})")
    picked = e3 is not None and (e3.get('g0_6_pick') or {}).get('status') == 'ok'
    fl = f" · 실패 경로 {c['failed']} ({failed_brief(c['failed_list'], 60)})" if c['failed'] else ''
    gp = '' if e3 is None else (' · G0 ⑥ 고르기 됨' if picked else ' · G0 ⑥ 고르기 불가')
    if picked and not stop and not c['failed']:
        s = f"S0-3 기준 채움 ({core} · 먼 경로 비대칭 {e3.get('far_asymmetric')} — 기록만) · G0 ⑥ 고르기 됨 (Zr · Cu/I 탈출 홉 하나씩 → S0-5)"
    elif stop or e3 is not None:   # 회수 (C) 가 실패 경로 · 고르기 불가로 끝났으면 멈춤 줄이 아직 없어도 멈춤 자리다
        s = f"S0-3 멈춤 (사용자 결정) ({core}){fl}{gp}"
    else:
        s = f'S0-3 진행 중 ({core}){fl}'
    tail = f' · 멈춘 자리: {stop}' if stop else ''
    return f'판정 {s} — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤){tail}'


def export_s03(ctx, R, out, log=print):
    """S0-3 회수 묶음 — neb_meta · 계획 · 경로 기록 (gz) · 상 구조 (extxyz gz) · FIRE 로그 · neb_collect · 판 · 벽시계 · 멈춤 · SHA256SUMS.
    이미 있으면 Stop · 회수 판정 (neb_collect) 뒤에 기록이 바뀌었으면 Stop (판정한 기록만 올린다)."""
    if os.path.lexists(out):
        raise Stop(f'{_rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    mp = os.path.join(R, 'neb_meta.json')
    if not os.path.exists(mp):
        raise Stop(f'{_rel(mp)} 이 없다 — CHECK 에서 멈춘 S0-3 런은 올릴 기록이 없다 (STOPPED.txt 를 보고 블록을 다시)')
    meta, plan = _read_json(mp), _read_json(os.path.join(R, 'neb_plan.json'))
    if ctx['seal'] != meta.get('manifest_sha256') or meta.get('plan_sha256') != _plan_sha(plan):
        raise Stop('neb_meta · neb_plan 이 이번 봉인 · 계획 해시와 맞지 않는다')
    recs = sorted(neb_load(ctx, R, meta, plan), key=lambda r: r['idx'])
    tmp = out + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(os.path.join(tmp, 'neb', 'logs'))
    for fn in ('neb_meta.json', 'neb_plan.json', 'plan.txt', 'software.json', 'STOPPED.txt', 'run.mode', 'gpu_gate.txt'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    body = ''.join(json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n' for r in recs).encode('utf-8')
    open(os.path.join(tmp, 'neb', 'records.jsonl.gz'), 'wb').write(_gz_bytes(body))
    from ase import Atoms
    from ase.io import write as ase_write
    sio = io.StringIO()
    for r in recs:
        imgs = r['neb']['positions_A'] if r['neb'] else [r['endpoints']['initial']['positions_A'], r['endpoints']['final']['positions_A']]
        ens = r['neb']['energies_eV'] if r['neb'] else [r['endpoints'][s]['energy'].get('value') for s in ('initial', 'final')]
        for j, (pos, e) in enumerate(zip(imgs, ens)):
            at = Atoms(symbols=r['symbols'], positions=pos, cell=r['cell_A'], pbc=True)
            at.info.update({'path_id': r['path_id'], 'idx': r['idx'], 'image': j, 'state': r['state'],
                            'uma_energy_eV': e if e is not None else 'none'})
            ase_write(sio, at, format='extxyz')
    open(os.path.join(tmp, 'neb', 'images.extxyz.gz'), 'wb').write(_gz_bytes(sio.getvalue().encode('utf-8')))
    for p in plan['paths']:
        lg = os.path.join(R, 'neb', 'log', f"p{p['idx']:02d}.log")
        if os.path.exists(lg):
            shutil.copyfile(lg, os.path.join(tmp, 'neb', 'logs', os.path.basename(lg)))
    state = {'mode': 'S03', 'records': len(recs), 'plan': plan['n_paths'], 'collect': False, 'g0_6_pick': None}
    cdir = os.path.join(R, 'neb_collect')
    if os.path.isdir(cdir):
        e3 = _read_json(os.path.join(cdir, 'e3.json'))
        if e3.get('records_sha256') != _records_digest(recs) or e3.get('plan_sha256') != meta['plan_sha256']:
            raise Stop('neb_collect 판정 뒤에 경로 기록이 바뀌었다 — 판정한 기록만 올린다 (사용자 결정)')
        shutil.copytree(cdir, os.path.join(tmp, 'neb_collect'))
        state.update(collect=True, g0_6_pick=(e3.get('g0_6_pick') or {}).get('status'))
    tim = {'paths': [{'idx': r['idx'], 'path_id': r['path_id'], 'wall_s': r['wall_s'], 'endpoint_wall_s': r.get('endpoint_wall_s'),
                      'endpoint_steps': [r['endpoints']['initial']['n_steps'], r['endpoints']['final']['n_steps']],
                      'neb_steps': (r['neb'] or {}).get('n_steps'), 'neb_wall_s': (r['neb'] or {}).get('wall_s')} for r in recs]}
    gm = os.path.join(R, 'gpumem.csv')
    if os.path.exists(gm):
        vals = [int(x) for x in re.findall(r',\s*(\d+)\s*$', open(gm, encoding='utf-8').read(), re.M)]
        tim['gpu_mem_used_MiB_max'] = max(vals) if vals else None
    _write_json(os.path.join(tmp, 'timings.json'), tim)
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    state['verdict'] = verdict_s03(R)
    _write_json(os.path.join(tmp, 'export_state.json'), state)
    files = sorted(os.path.relpath(os.path.join(dp, fn), tmp) for dp, _, fns in os.walk(tmp) for fn in fns)
    with open(os.path.join(tmp, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(tmp, p))}  {p}\n' for p in files))
    os.rename(tmp, out)
    log(f"  내보냄 {len(files) + 1} 파일 · 경로 기록 {len(recs)}/{plan['n_paths']} · 회수 {state['collect']} · G0 ⑥ {state['g0_6_pick']}")
    return state


# ---------------------------------------------------------------- S0-4 · S0-5 (DFT — E4 이온 이완 4 · NEB 두 경로 · 카드 §2 E3 · E4 · §4 G0 ⑥ · 비용_상한)
# 블록 노트 kb/projects/li2s_stage0_s045_kgy_blocks_2026_12_17.md · 러너 MODE=S04 · S05 · 결과 전 기준은 그 노트 '결과 전 기준'.
# 이 절이 못 하는 것: G0 판정 (판독기 gate_g0 — S0-6 역방향 UMA 단일점 · S0-7 기준상 vc-relax 뒤) · E4 nscf (G0 판정 뒤) ·
#   QE 를 돌리지 않는다 (러너가 GPU pw.x · neb.x 를 띄운다 · 여기는 입력 · 판독 · 기록 · 회수만) · 실패한 잡을 다시 돌리지 않는다 (사용자 결정).
SCHEMA_DFT_RUN = 'li2s_s045_run/v1'
SCHEMA_DFT_PLAN = 'li2s_s045_plan/v1'
SCHEMA_DFT_REC = 'li2s_s045_job/v1'
SCHEMA_DFT_E4 = 'li2s_s04_e4/v1'
SCHEMA_DFT_E3 = 'li2s_s05_e3_dft/v1'
DFT_STAGES = ('S04', 'S05')
E4_JOBS = (('E4_Se', 'Se', 'Se_cstar'), ('E4_CuI', 'CuI', 'CuI_cstar'), ('E4_Zr8c', 'Zr8c', 'Zr8c_cstar'),
           ('E4_Zr4b', 'Zr4b', 'Zr4b_cstar'))
NEB_KEYS = ('Zr', 'CuI')
BN_NEB_NSTEP = 100       # neutral_cell_inputs 기본 nstep (= nstep_path) — QE 는 다시 붙여도 .path 의 반복 번호를 잇는다 (no-CI + CI 합)
QE_RELAX_NSTEP = 50      # QE 기본 nstep (neutral_cell_inputs 'relax' 가 nstep 을 안 쓴다 · 출력 머리 'nstep = 50' 으로 본다) — BFGS 걸음 상한 (이어 돌기 합)
SP_DFT_TOL_EV = 0.01     # E4 첫 SCF ↔ S0-2 단일점 (같은 구조 · 같은 설정인지 · UMA 쪽 SP_RELAX_TOL_EV 와 같은 값)
HA_EV = 27.211386245988
NEB_E_TOL_EV = 1e-4      # .path 에너지 (Ha) ↔ neb 출력 마지막 표 (eV · 7 자리)
NEB_CONT_TOL_A = 1.0     # NEB 끝점 둘 — 뛰는 Li 밖 원자는 (감싸지 않은 좌표로) 이만큼 안이어야 (주기 경계로 감긴 끝점을 막는다)
DFT_STATES = ('ok', 'failed', 'flagged', 'skipped')
DFT_FLAGS = ('site_reconstructed', '안장점 하나 아님')
S03_FILES = ('neb_meta.json', 'neb_plan.json', 'export_state.json', 'software.json', 'neb/records.jsonl.gz', 'neb_collect/e3.json')
NEB_HEAD_RE = re.compile(r'^\s*image\s+energy \(eV\)\s+error \(eV/A\)\s+frozen\s*$', re.M)
RELAX_FAIL = {'exhaust': f'BFGS {QE_RELAX_NSTEP} 걸음 안에 미수렴 (The maximum number of steps has been reached)',
              'bfgs_failed': 'BFGS 실패 (bfgs failed)', 'scf_noconv': 'SCF 미수렴 (convergence NOT achieved)'}
QE_CRASH = '끝 표시 없이 끝남 (크래시 · 끊김)'


def is_s045_run(R):
    """S0-4 · S0-5 실행 폴더인가 — run.mode = S04 · S05 (러너가 처음에 쓴다 · CHECK 에서 멈춰도 그 판정 줄) 또는 dft_meta.json."""
    return _s045_mode(R) is not None


def _s045_mode(R):
    try:
        m = open(os.path.join(R, 'run.mode'), encoding='utf-8').read().strip()
    except OSError:
        m = None
    if m in DFT_STAGES:
        return m
    try:
        st = json.load(open(os.path.join(R, 'dft_meta.json'), encoding='utf-8')).get('stage')
    except (OSError, ValueError, AttributeError):
        return None
    return st if st in DFT_STAGES else None


def dft_settings(ctx):
    """봉인 매니페스트 qe → DFT 설정. 입력 생성기 (build_neb_inputs.neutral_cell_inputs · SEI NEB 절연체 갈래) 의 숫자와 같아야 한다 —
    다르면 Stop (다른 꼴을 돌리지 않는다 · 숫자의 두 번째 사본을 여기 두지 않는다)."""
    q = ctx['m'].get('qe') or {}
    bad = []
    if (_fin(q.get('ecutwfc_Ry')), _fin(q.get('ecutrho_Ry'))) != (BN.ECUTWFC, BN.ECUTRHO):
        bad.append(f"ecut {q.get('ecutwfc_Ry')!r}/{q.get('ecutrho_Ry')!r} ≠ 생성기 {BN.ECUTWFC}/{BN.ECUTRHO}")
    if q.get('smearing') != 'gaussian' or _fin(q.get('degauss_Ry')) != 0.005:
        bad.append(f"번짐 {q.get('smearing')!r} {q.get('degauss_Ry')!r} (생성기 gaussian 0.005)")
    if q.get('tot_charge') != 0.0 or q.get('jellium') is not False:
        bad.append('중성 셀 · jellium 없음이 아니다')
    if q.get('num_of_images') != 7:
        bad.append(f"상 수 {q.get('num_of_images')!r} (끝 포함 7)")
    pt = _fin(q.get('path_thr'))
    if pt is None or pt <= 0:
        bad.append(f"path_thr {q.get('path_thr')!r}")
    if q.get('neb_stages') != 'no-CI → CI auto (restart)':
        bad.append(f"NEB 단계 {q.get('neb_stages')!r}")
    if q.get('pp_library') != 'GBRV v1.4':
        bad.append(f"PP {q.get('pp_library')!r}")
    if bad:
        raise Stop('매니페스트 qe — ' + ' · '.join(bad) + ' — 이 구동기는 그 꼴을 돌리지 않는다')
    return {'ecut_Ry': [BN.ECUTWFC, BN.ECUTRHO], 'smearing': 'gaussian', 'degauss_Ry': 0.005, 'kdens': BN.NEUTRAL_KDENS,
            'relax': 'ions only (bfgs) · fixed cell host.dft 3×3×3 · forc_conv_thr 1e-3 Ry/bohr · tstress', 'relax_nstep': QE_RELAX_NSTEP,
            'images': 7, 'path_thr': pt, 'nstep_path': BN_NEB_NSTEP, 'neb_stages': q['neb_stages']}



def dft_host(ctx):
    """봉인 host.dft (DFT 이완 Li₂S 격자) × 3 — DFT 이온 이완 · NEB 의 고정 셀 (카드 §4 G3 '각 방법의 무도핑 Li₂S 이완 격자를 3×3×3 으로')."""
    h = S._sealed_dft_host_3x3x3((ctx['m'].get('host') or {}).get('dft'))
    return {'a_conv_A': float(h['a_conv_A']), 'cell_A': np.asarray(h['cell_A'], float)}


def to_dft_positions(ctx, pos):
    """UMA 셀 (봉인 host.uma 3×3×3) 좌표 → 같은 분율 좌표의 DFT 셀 (host.dft 3×3×3) 좌표 (감싸지 않음 · 1e-6 Å 반올림)."""
    frac = np.asarray(pos, float) @ np.linalg.inv(np.asarray(ctx['cell_A'], float))
    return _round_pos(frac @ dft_host(ctx)['cell_A'])


def site_check_dft(ctx, pos, smap, syms):
    h = dft_host(ctx)
    dop = [i for i, s in enumerate(syms) if s not in ('Li', 'S')]
    return S.site_check(np.asarray(pos, float), S._cell(3), h['a_conv_A'], [tuple(s) for s in smap], dop, symbols=list(syms),
                        cell_A=h['cell_A'])


def verify_pp(ctx, pdir=None):
    """PP 파일마다 sha256 = 봉인 (실행 폴더 jobs/pseudo 사본 · 없으면 저장소 원본) — 다르면 Stop (지문 · 바로 멈춤)."""
    for el, fn in sorted(ctx['pool'].items()):
        p = os.path.join(pdir or ctx['pseudo_dir'], fn)
        if not os.path.isfile(p) or S._sha256_file(p) != ctx['pp_sha'][el]:
            raise Stop(f'PP {fn} ({el}) 의 sha256 이 봉인과 다르다 (또는 파일 없음) — QE 를 돌리지 않는다')


def _sha_txt(txt):
    return hashlib.sha256(txt.encode('utf-8')).hexdigest()


def _atoms(syms, pos, cell):
    from ase import Atoms
    return Atoms(symbols=list(syms), positions=np.asarray(pos, float), cell=np.asarray(cell, float), pbc=True)


def render_relax(ctx, at, prefix, role, orbit_id, out_dir=None, pdir=None):
    """relax 입력 (이온만 · 고정 셀 · neutral_cell_inputs 'relax') → (글, meta). out_dir 이 없으면 임시 폴더에 써서 읽는다 (계획 지문용)."""
    verify_pp(ctx, pdir)
    kw = dict(target_formula=dict(S.G0_ROLE_COMPOSITION[role]), orbit_id=orbit_id, manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo')
    if out_dir is not None:
        meta = BN.neutral_cell_inputs(out_dir, prefix, at, dict(ctx['pool']), pdir or ctx['pseudo_dir'], 'relax', **kw)
        return open(meta['path'], encoding='utf-8').read(), meta
    with tempfile.TemporaryDirectory(prefix='li2s_s045_') as td:
        meta = BN.neutral_cell_inputs(td, prefix, at, dict(ctx['pool']), ctx['pseudo_dir'], 'relax', **kw)
        return open(meta['path'], encoding='utf-8').read(), meta


def load_src_e4(ctx, src, src_sums):
    """S0 원자료 — load_src (S0-3 와 같은 검사) + Se_cstar 앞방향 행 + qe_collect 의 C* 넷 DFT 단일점 (E4 첫 SCF 대조용)."""
    s = load_src(ctx, src, src_sums)
    rel, sums, J = s['rel'], s['sums_map'], s['json']
    fn = 'picks/forward/Se_cstar.json'
    p = os.path.join(s['dir'], fn)
    if fn not in sums or not os.path.isfile(p) or S._sha256_file(p) != sums[fn]:
        raise Stop(f'{rel}: {fn} 가 SHA256SUMS 와 맞지 않는다 (없거나 바뀌었다)')
    ixr = {r.get('role'): r for r in J['picks/index.json'].get('roles') or [] if isinstance(r, dict)}
    row = _read_json(p)
    if row.get('manifest_sha256') != ctx['seal']:
        raise Stop(f'{rel}: {fn} 이 다른 봉인으로 만들어졌다 — 섞지 않는다')
    s['rows']['Se_cstar'] = _src_row(ctx, rel, 'Se_cstar', 'Se', 'cstar', row, sums[fn], ixr.get('Se_cstar'))
    if (J['picks/picks.json'].get('cstar') or {}).get('Se') != row['orbit_id']:
        raise Stop(f'{rel}: picks.json 의 C* (Se) ≠ Se_cstar 행')
    qc = J['collect/qe_collect.json'].get('roles') or {}
    for _, _, role in E4_JOBS:
        q = qc.get(role) or {}
        e = _fin(q.get('energy_eV'))
        if e is None or q.get('geometry_hash') != s['rows'][role]['geometry_hash']:
            raise Stop(f'{rel}: qe_collect {role} — DFT 단일점 에너지가 없거나 geometry_hash ≠ 앞방향 행')
        s['qe'][role] = e
    return s


def dft_plan_s04(ctx, ds, src):
    """S0-4 계획 — 카드 §2 E4 '기준 넷의 C* (0 단계 DFT 단일점 기준) 를 DFT 이온 이완 (G3)' · 판독기 gate_g0 가 E4 행의 궤도를
    앞방향 C* 궤도와 대조한다 → 시작 구조 = 원자료 앞방향 C* 넷 (S0-2 가 단일점을 낸 바로 그 구조) 을 DFT 셀 (host.dft) 로 옮긴 것."""
    h = dft_host(ctx)
    jobs = []
    for job, fam, role in E4_JOBS:
        row = src['rows'][role]
        syms = [str(x) for x in row['symbols']]
        P = to_dft_positions(ctx, row['positions_A'])
        sc = site_check_dft(ctx, P, row['smap'], syms)
        if sc['reconstructed']:
            raise Stop(f"{job}: DFT 셀로 옮긴 시작 구조가 자리 검사에서 바뀜 — {sc['reasons'][:2]}")
        txt, mj = render_relax(ctx, _atoms(syms, P, h['cell_A']), job.lower(), job, row['orbit_id'])
        jobs.append({'job': job, 'kind': 'relax', 'bin': 'pw', 'dir': job, 'prefix': job.lower(), 'input': 'relax.in', 'out': 'relax.out',
                     'role': job, 'family': fam, 'source_role': role, 'orbit_id': row['orbit_id'], 'X': list(row['X']), 'V': list(row['V']),
                     'symbols': syms, 'smap': [list(x) for x in row['smap']], 'dopant_sites': row['dopant_sites'],
                     'vacancy_sites': row['vacancy_sites'], 'local_idx': row['local_idx'], 'start_positions_A': P,
                     'source_geometry_hash': row['geometry_hash'], 'start_geometry_hash': geometry_hash(h['cell_A'], syms, P),
                     'input_sha256': _sha_txt(txt), 'kpts': list(mj['kpts']), 'nelec': mj['nelec'], 'sp_dft_eV': src['qe'][role], 'deps': []})
    return {'schema': SCHEMA_DFT_PLAN, 'stage': 'S04', 'manifest_sha256': ctx['seal'], 'src_rel': src['rel'], 'src_sums': src['sums'],
            'dft_cell_A': h['cell_A'].tolist(), 'a_conv_A': h['a_conv_A'], 'settings': ds, 'jobs': jobs, 'n_jobs': len(jobs)}


def load_s03_raw(ctx, src, s03, s03_sums):
    """S0-3 원자료 (회수 묶음 db/raw/…/kgy_s03) — 블록 지문 (SHA256SUMS 의 sha256) → 파일 sha256 → 봉인 · S0 원자료 지문 (src_sums) ·
    계획 해시 → 계획을 S0 원자료에서 다시 세어 같은지 → 경로 기록 전부 검사 (validate_neb_record) · 기록 지문 = e3 → 곡선 판독을 다시 셈 →
    G0 ⑥ 고르기를 다시 셈 (g0_6_pick) = e3.json 의 것. 하나라도 다르면 Stop (바로 멈춤)."""
    if not isinstance(s03_sums, str) or not re.fullmatch(r'[0-9a-f]{64}', s03_sums):
        raise Stop(f'--s03-sums 는 64 자리 소문자 16진 (S0-3 원자료 SHA256SUMS 의 sha256) ({s03_sums!r})')
    d = os.path.abspath(s03)
    rel = os.path.relpath(d, ROOT)
    if rel == '.' or rel.startswith('..') or os.path.isabs(rel):
        rel = 'outside-root/' + os.path.basename(d)
    sp = os.path.join(d, 'SHA256SUMS')
    if not os.path.isfile(sp) or S._sha256_file(sp) != s03_sums:
        raise Stop(f'{rel}/SHA256SUMS 지문 ≠ 블록 지문 {s03_sums[:12]}… (또는 없음) — 다른 S0-3 원자료라 쓰지 않는다')
    sums = {}
    for ln in open(sp, encoding='utf-8').read().splitlines():
        mm = re.fullmatch(r'([0-9a-f]{64})  (\S.*)', ln)
        if not mm or mm.group(2) in sums:
            raise Stop(f'{rel}/SHA256SUMS 줄 형식 · 중복')
        sums[mm.group(2)] = mm.group(1)
    for fn in S03_FILES:
        p = os.path.join(d, fn)
        if fn not in sums or not os.path.isfile(p) or S._sha256_file(p) != sums[fn]:
            raise Stop(f'{rel}: {fn} 의 sha256 ≠ SHA256SUMS (없거나 바뀌었다)')
    meta, plan, e3 = (_read_json(os.path.join(d, fn)) for fn in ('neb_meta.json', 'neb_plan.json', 'neb_collect/e3.json'))
    es, sw = _read_json(os.path.join(d, 'export_state.json')), _read_json(os.path.join(d, 'software.json'))
    if meta.get('manifest_sha256') != ctx['seal'] or e3.get('manifest_sha256') != ctx['seal'] or plan.get('manifest_sha256') != ctx['seal']:
        raise Stop(f'{rel}: S0-3 원자료가 다른 봉인으로 만들어졌다 — 섞지 않는다')
    if meta.get('src_sums') != src['sums'] or e3.get('src_sums') != src['sums'] or plan.get('src_sums') != src['sums']:
        raise Stop(f'{rel}: S0-3 이 쓴 S0 원자료 지문 ≠ 이번 S0 원자료 {src["sums"][:12]}… — 사슬이 끊겼다')
    if _plan_sha(plan) != meta.get('plan_sha256') or e3.get('plan_sha256') != meta.get('plan_sha256'):
        raise Stop(f'{rel}: neb_plan · neb_meta · e3 의 계획 해시가 서로 맞지 않는다')
    st = neb_settings(ctx)
    if neb_plan(ctx, st, src) != plan:
        raise Stop(f'{rel}: S0-3 경로 계획을 S0 원자료에서 다시 세니 다르다 — 섞지 않는다')
    vd = str(es.get('verdict') or '')
    if not (es.get('collect') is True and es.get('g0_6_pick') == 'ok' and vd.startswith('판정 S0-3 기준 채움')):
        raise Stop(f'{rel}: S0-3 기준을 채운 회수 묶음이 아니다 (export_state — 회수 · G0 ⑥ 고르기 · 판정 줄)')
    if (sw.get('fairchem'), sw.get('ase'), sw.get('checkpoint_sha256')) != (ctx['sw']['fairchem'], ctx['sw']['ase'], ctx['ck_sha']):
        raise Stop(f'{rel}: S0-3 의 fairchem · ase 판 · 체크포인트가 봉인과 다르다 (software.json)')
    idx = {p['path_id']: p for p in plan['paths']}
    with gzip.open(os.path.join(d, 'neb', 'records.jsonl.gz'), 'rt', encoding='utf-8') as fh:
        lines = fh.read().splitlines()
    by = {}
    for n, raw in enumerate(lines, 1):
        try:
            rec = json.loads(raw, object_pairs_hook=S._no_duplicate_keys)
        except ValueError as e:
            raise Stop(f'{rel}: records.jsonl.gz {n} 번째 줄 JSON 오류 ({e})')
        validate_neb_record(ctx, meta, idx, rec, f'{rel}: records {n}')
        if rec['path_id'] in by:
            raise Stop(f"{rel}: 경로 {rec['path_id']} 기록이 두 줄")
        by[rec['path_id']] = rec
    if len(by) != plan['n_paths'] or _records_digest(list(by.values())) != e3.get('records_sha256'):
        raise Stop(f'{rel}: 경로 기록 {len(by)}/{plan["n_paths"]} · 기록 지문 ≠ e3.json (records_sha256)')
    prof = {}
    for pid, r in by.items():
        pr = _clean_profile(path_profile(r['neb'], r['moving_atom'], r['cell_A'], r['near'], r['symbols'],
                                         r['endpoints']['initial']['positions_A'], r['endpoints']['final']['positions_A'], r['reason']))
        if S._canon_json(r['profile']) != S._canon_json(pr):
            raise Stop(f'{rel}: {pid} 기록된 곡선 판독 ≠ 기록 값으로 다시 셈')
        prof[pid] = pr
    pick = g0_6_pick(src, plan, by, prof)
    if pick.get('status') != 'ok' or S._canon_json(pick) != S._canon_json(e3.get('g0_6_pick')):
        raise Stop(f"{rel}: G0 ⑥ 고르기를 다시 세니 e3.json 과 다르다 (또는 ok 아님 · {pick.get('status')})")
    return {'dir': d, 'rel': rel, 'sums': s03_sums, 'meta': meta, 'plan': plan, 'pick': pick, 'by': by}


def dft_plan_s05(ctx, ds, src, s3, plan4_sha):
    """S0-5 계획 — 카드 §4 G0 ⑥ 'E3 두 경로: Zr 탈출 + Cu/I 탈출 · DFT NEB 2 경로 · 끝점 이완 포함' = S0-3 의 g0_6_pick 두 홉.
    시작 끝점 = C* (탈출 홉은 C* 의 첫 껍질 공공에서) — 그 DFT 이온 이완은 S0-4 의 E4 이완과 같은 계산이다 (같은 시작 구조 · 같은 입력)
    → 새로 돌리지 않고 S0-4 결과를 쓴다 (판독기 gate_g0 의 '정당한 역할 공유' — E4 행과 NEB 시작 끝점 행이 같은 geometry_hash).
    끝 끝점 = S0-3 의 UMA 이완 끝 끝점 (geometry_hash = g0_6_pick final_geometry_hash) 을 DFT 셀로 옮겨 DFT 이온 이완 (잡 EP_<열쇠>_final).
    NEB = no-CI → CI auto (restart) · 상 7 (끝 포함) · path_thr · nstep_path 100 (매니페스트 qe · 생성기 neutral_cell_inputs).
    S0-4 계획을 S0 원자료에서 다시 세어 블록이 박은 해시 (plan4_sha) 와 같아야 한다 (공유 끝점이 그 계획의 E4 잡이다)."""
    plan4 = dft_plan_s04(ctx, ds, src)
    if _plan_sha(plan4) != plan4_sha:
        raise Stop(f'S0-4 계획 해시 {_plan_sha(plan4)[:16]}… ≠ 블록이 박은 {str(plan4_sha)[:16]}… — 공유 끝점의 계획이 다르다')
    j4 = {j['job']: j for j in plan4['jobs']}
    h = dft_host(ctx)
    pick = s3['pick']
    paths, jobs = {}, []
    for key in NEB_KEYS:
        hp = pick['hops'][key]
        fam = hp['family']
        rec = s3['by'][hp['path_id']]
        row = src['rows'][fam + '_cstar']
        eps = rec['endpoints']
        if not (eps['initial']['geometry_hash'] == hp['initial_geometry_hash'] == hp['cstar_geometry_hash'] == row['geometry_hash']):
            raise Stop(f'{key}: S0-3 시작 끝점 geometry_hash ≠ g0_6_pick · C* 앞방향 행 — 끝점 기하가 고른 홉과 다르다')
        if eps['final']['geometry_hash'] != hp['final_geometry_hash']:
            raise Stop(f'{key}: S0-3 끝 끝점 geometry_hash ≠ g0_6_pick final_geometry_hash — 끝점 기하가 고른 홉과 다르다')
        if rec['state'] != 'ok' or rec['hop'] != {kk: hp[kk] for kk in HOP_KEYS}:
            raise Stop(f"{key}: S0-3 경로 기록 ({hp['path_id']}) 이 ok 가 아니거나 홉이 g0_6_pick 와 다르다")
        e4 = j4.get('E4_' + fam)
        if e4 is None or e4['source_geometry_hash'] != row['geometry_hash']:
            raise Stop(f'{key}: 공유 끝점 E4_{fam} 이 S0-4 계획에 없거나 시작 구조가 C* 가 아니다')
        fam_o = family_obj(fam)
        X, V = tuple(int(i) for i in row['X']), tuple(int(i) for i in row['V'])
        ini, smap = build(ctx, fam, X, V)
        ini.positions = np.asarray(row['positions_A'], float)
        fin, smap_f, k = O.hop_endpoint(ini, [tuple(x) for x in smap], fam_o, int(hp['from']), int(hp['to']), ctx['a_uma'])
        syms = [str(x) for x in row['symbols']]
        if k != rec['moving_atom'] or fin.get_chemical_symbols() != syms or rec['symbols'] != syms:
            raise Stop(f'{key}: 홉 끝점을 다시 만들면 뛰는 원자 · 원자 순서가 S0-3 기록과 다르다')
        Vf = tuple(sorted(int(hp['to']) if v == int(hp['from']) else v for v in V))
        if fam_o.orbit_id(X, Vf) != hp['final_orbit']:
            raise Stop(f"{key}: 끝 끝점 공공 배치의 궤도 ≠ g0_6_pick final_orbit ({hp['final_orbit']})")
        Pf = to_dft_positions(ctx, eps['final']['positions_A'])
        sc = site_check_dft(ctx, Pf, smap_f, syms)
        if sc['reconstructed']:
            raise Stop(f"{key}: DFT 셀로 옮긴 끝 끝점이 자리 검사에서 바뀜 — {sc['reasons'][:2]}")
        dop, vac = defect_sites(smap_f, syms, Vf)
        li = S.local_atoms(S._cell(3), [tuple(x) for x in smap_f], [tuple(x) for x in dop], [tuple(x) for x in vac], ctx['local_mode'])
        ep = f'EP_{key}_final'
        txt, mj = render_relax(ctx, _atoms(syms, Pf, h['cell_A']), ep.lower(), f'NEB_{key}_final', hp['final_orbit'])
        jobs.append({'job': ep, 'kind': 'relax', 'bin': 'pw', 'dir': ep, 'prefix': ep.lower(), 'input': 'relax.in', 'out': 'relax.out',
                     'role': f'NEB_{key}_final', 'family': fam, 'source_role': f"S0-3 {hp['path_id']} final", 'orbit_id': hp['final_orbit'],
                     'X': list(X), 'V': list(Vf), 'symbols': syms, 'smap': [list(x) for x in smap_f], 'dopant_sites': dop, 'vacancy_sites': vac,
                     'local_idx': li, 'start_positions_A': Pf, 'source_geometry_hash': hp['final_geometry_hash'],
                     'start_geometry_hash': geometry_hash(h['cell_A'], syms, Pf), 'input_sha256': _sha_txt(txt), 'kpts': list(mj['kpts']),
                     'nelec': mj['nelec'], 'sp_dft_eV': None, 'deps': []})
        paths[key] = {'key': key, 'family': fam, 'zr_state': pick.get('zr_state') if key == 'Zr' else None, 's03_path_id': hp['path_id'],
                      'hop_id': hp['hop_id'], 'from': int(hp['from']), 'to': int(hp['to']), 'final_orbit': hp['final_orbit'],
                      'cstar_orbit': hp['cstar_orbit'], 'moving_atom': int(k), 'near': 'initial', 'initial_job': 'E4_' + fam,
                      'initial_role': f'NEB_{key}_initial', 'final_job': ep, 'uma_escape': hp['escape'], 'uma_escape_hops': hp['uma_escape_hops'],
                      'uma_cstar_geometry_hash': hp['cstar_geometry_hash'], 'uma_final_geometry_hash': hp['final_geometry_hash']}
    for key in NEB_KEYS:
        d = f'NEB_{key}'
        jobs.append({'job': f'NEB_{key}_noCI', 'kind': 'neb_noci', 'bin': 'neb', 'dir': d, 'prefix': d.lower(), 'input': 'neb.in',
                     'out': 'neb.out', 'path_key': key, 'deps': [f'EP_{key}_final']})
        jobs.append({'job': f'NEB_{key}_CI', 'kind': 'neb_ci', 'bin': 'neb', 'dir': d, 'prefix': d.lower(), 'input': 'neb_ci.in',
                     'out': 'neb_ci.out', 'path_key': key, 'deps': [f'NEB_{key}_noCI']})
    return {'schema': SCHEMA_DFT_PLAN, 'stage': 'S05', 'manifest_sha256': ctx['seal'], 'src_rel': src['rel'], 'src_sums': src['sums'],
            's03_rel': s3['rel'], 's03_sums': s3['sums'], 'plan4_sha256': plan4_sha, 'dft_cell_A': h['cell_A'].tolist(),
            'a_conv_A': h['a_conv_A'], 'settings': ds, 'paths': paths, 'jobs': jobs, 'n_jobs': len(jobs)}


def dft_plan_line(plan):
    if plan['stage'] == 'S04':
        js = ' · '.join(f"{j['job']} (k {'×'.join(str(x) for x in j['kpts'])} · 입력 {j['input_sha256'][:8]})" for j in plan['jobs'])
        return (f"S0-4 입력 계획 — 이온 이완 {plan['n_jobs']}: {js} · 셀 host.dft 3×3×3 고정 · 원자료 {plan['src_sums'][:12]}… · "
                f"봉인 {plan['manifest_sha256'][:12]}… · 계획 {_plan_sha(plan)[:16]}…")
    ps = ' | '.join(f"{k} = {p['family']} 탈출 {p['hop_id'].split('|')[0]} (시작 끝점 = S0-4 {p['initial_job']} 공유 · 끝 끝점 이완 {p['final_job']})"
                    for k, p in plan['paths'].items())
    return (f"S0-5 입력 계획 — NEB 두 경로: {ps} · 잡 {plan['n_jobs']} (끝점 이완 2 · NEB no-CI 2 · CI 2) · 상 {plan['settings']['images']} · "
            f"path_thr {plan['settings']['path_thr']} · S0-3 원자료 {plan['s03_sums'][:12]}… · S0-4 계획 {plan['plan4_sha256'][:16]}… · "
            f"계획 {_plan_sha(plan)[:16]}…")


def check_dft_expect(plan, expect):
    if expect is None:
        return
    if not isinstance(expect, str) or not re.fullmatch(r'[0-9a-f]{64}', expect):
        raise Stop(f'--expect-plan 은 64 자리 소문자 16진 (계획 해시) ({expect!r})')
    if _plan_sha(plan) != expect:
        raise Stop(f'입력 계획 해시 {_plan_sha(plan)[:16]}… ≠ 블록이 박은 {expect[:16]}… — 입력이 달라 돌리지 않는다 (사용자 결정)')


def _pid_alive(pid_file):
    """pid 파일의 프로세스가 사나 — 없거나 못 읽으면 False · 권한으로 못 보면 True (안전한 쪽)."""
    try:
        pid = int(open(pid_file).read().strip())
    except (OSError, ValueError):
        return False
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def bind_s04(ctx, plan5, R4):
    """S0-5 의 공유 시작 끝점 — S0-4 실행 폴더의 E4 이완 (계획 해시 = plan5 의 plan4) 이 ok 로 기록됐고 그 출력 · 마지막 좌표가 기록과 같아야.
    S0-4 러너가 살아 있으면 Stop (한 GPU 에 둘을 띄우지 않는다). → {열쇠: {'e4_job', 'record', 'relax_out' (글), 'positions_A', 'geometry_hash'}}."""
    R4 = os.path.abspath(R4)
    mp = os.path.join(R4, 'dft_meta.json')
    if not os.path.isfile(mp):
        raise Stop(f'S0-4 실행 폴더 {_rel(R4)} 에 dft_meta.json 이 없다 — S0-4 를 먼저 (S0-5 를 시작하지 않는다)')
    if _pid_alive(os.path.join(R4, 'runner.pid')):
        raise Stop(f'S0-4 러너가 아직 돈다 ({_rel(R4)}/runner.pid) — 끝난 뒤에 S0-5 (한 GPU 에 둘을 띄우지 않는다)')
    m4, p4 = load_run_plan(ctx, R4)
    if m4['stage'] != 'S04' or m4['plan_sha256'] != plan5['plan4_sha256']:
        raise Stop(f'S0-4 실행 폴더 {_rel(R4)} 의 단계 · 계획 해시가 S0-5 가 기대한 S0-4 계획과 다르다')
    recs = {r['job']: r for r in dft_load(ctx, m4, p4, R4)}
    out = {}
    for key, pth in plan5['paths'].items():
        jn = pth['initial_job']
        r = recs.get(jn)
        if r is None or r['state'] != 'ok':
            raise Stop(f"S0-4 의 {jn} 이 ok 로 기록되지 않았다 ({r['state'] if r else '기록 없음'}) — 공유 끝점이 없어 S0-5 를 시작하지 않는다 (사용자 결정)")
        job4 = _job(p4, jn)
        po = os.path.join(R4, 'jobs', job4['dir'], job4['out'])
        if not os.path.isfile(po) or S._sha256_file(po) != r['out_sha256']:
            raise Stop(f'S0-4 {jn}: relax.out 이 기록 (out_sha256) 과 다르다 — 기록 뒤에 바뀌었다')
        try:
            rows = BN.relaxed_rows(po, job4['symbols'])
        except ValueError as e:
            raise Stop(f'S0-4 {jn}: 마지막 좌표를 다시 못 읽었다 — {e}')
        P = _round_pos(rows)
        if geometry_hash(plan5['dft_cell_A'], job4['symbols'], P) != r['result']['geometry_hash']:
            raise Stop(f'S0-4 {jn}: 마지막 좌표의 geometry_hash ≠ 기록')
        out[key] = {'e4_job': jn, 'record': r, 'relax_out': open(po, encoding='utf-8', errors='replace').read(),
                    'positions_A': P, 'geometry_hash': r['result']['geometry_hash']}
    return out


def _dft_meta(ctx, plan, shared=None):
    m = {'schema': SCHEMA_DFT_RUN, 'stage': plan['stage'], 'manifest_sha256': ctx['seal'], 'src_sums': plan['src_sums'],
         'plan_sha256': _plan_sha(plan), 'n_jobs': plan['n_jobs'], 'settings': plan['settings']}
    if plan['stage'] == 'S05':
        m.update({'s03_sums': plan['s03_sums'], 'plan4_sha256': plan['plan4_sha256'],
                  'shared': {k: {'e4_job': v['e4_job'], 'record_sha256': hashlib.sha256(S._canon_json(v['record'])).hexdigest(),
                                 'relax_out_sha256': _sha_txt(v['relax_out']), 'geometry_hash': v['geometry_hash']}
                             for k, v in (shared or {}).items()}})
    return m


def _job(plan, name):
    j = next((x for x in plan['jobs'] if x['job'] == name), None)
    if j is None:
        raise Stop(f'계획에 없는 잡 {name!r}')
    return j


def _jdir(R, job):
    return os.path.join(R, 'jobs', job['dir'])


def dft_rec_paths(R):
    p = os.path.join(R, 'jobs.jsonl')
    return [p] if os.path.exists(p) else []


def dft_init(ctx, plan, R, shared=None):
    """S0-4 · S0-5 실행 폴더 — dft_plan.json · plan.txt (watch) · jobs/pseudo (봉인 PP 사본) · 잡마다 계획 입력 (지문 = 계획) ·
    S0-5 는 공유 끝점 (S0-4 E4 이완 출력 · 기록) 사본 shared/ · 마지막에 dft_meta.json. 있으면 같아야 이어 돈다."""
    for fn, what in (('run_meta.json', 'S0-1'), ('neb_meta.json', 'S0-3')):
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{_rel(R)} 는 {what} 실행 폴더다 ({fn}) — S0-4 · S0-5 는 다른 폴더에서 (섞지 않는다)')
    mp = os.path.join(R, 'dft_meta.json')
    if os.path.exists(mp):
        old = _read_json(mp)
        if old.get('stage') != plan['stage']:
            raise Stop(f"{_rel(R)} 는 {old.get('stage')} 실행 폴더다 — {plan['stage']} 를 섞지 않는다")
        dft_require(ctx, plan, R, _dft_meta(ctx, plan, shared) if (plan['stage'] == 'S04' or shared is not None) else None)
        return 'exists'
    if plan['stage'] == 'S05' and not shared:
        raise Stop('S0-5 처음 init 에는 S0-4 공유 끝점 (--s04-run) 이 있어야 한다')
    meta = _dft_meta(ctx, plan, shared)
    os.makedirs(os.path.join(R, 'jobs'), exist_ok=True)
    pdir = os.path.join(R, 'jobs', 'pseudo')
    stage_pseudo(ctx, pdir)
    h = np.asarray(plan['dft_cell_A'], float)
    for j in plan['jobs']:
        if j['kind'] != 'relax':
            os.makedirs(_jdir(R, j), exist_ok=True)
            continue
        txt, _ = render_relax(ctx, _atoms(j['symbols'], j['start_positions_A'], h), j['prefix'], j['role'], j['orbit_id'],
                              out_dir=_jdir(R, j), pdir=pdir)
        if _sha_txt(txt) != j['input_sha256']:
            raise Stop(f"{j['job']}: 실행 폴더에 쓴 relax.in 의 sha256 ≠ 계획 — 입력이 달라 돌리지 않는다")
    if plan['stage'] == 'S05':
        for key, v in shared.items():
            d = os.path.join(R, 'shared', v['e4_job'])
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, 'relax.out'), 'w', encoding='utf-8').write(v['relax_out'])
            _write_json(os.path.join(d, 'record.json'), v['record'])
    _write_json(os.path.join(R, 'dft_plan.json'), plan)
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE={plan['stage']}\nJOBS={plan['n_jobs']}\nJOB_LIST={' '.join(j['job'] for j in plan['jobs'])}\n"
                 + ''.join(f"OUT_{j['job']}={j['dir']}/{j['out']}\n" for j in plan['jobs']))
    fd, tmp = tempfile.mkstemp(dir=R, prefix='.dft_meta.')
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        json.dump(dict(meta, created=datetime.now().isoformat(timespec='seconds')), fh, ensure_ascii=False, indent=1)
    try:
        os.link(tmp, mp)
    except FileExistsError:
        raise Stop(f'{_rel(mp)} 을 다른 쪽이 먼저 만들었다')
    finally:
        os.unlink(tmp)
    return 'new'


def dft_require(ctx, plan, R, meta=None):
    """실행 폴더가 이 봉인 · 계획 (· S0-5 공유 끝점) 으로 init 됐는지 — 아니면 Stop (섞지 않는다). meta 가 없으면 폴더의 공유 끝점 묶음을 그대로 두고 대조."""
    mp = os.path.join(R, 'dft_meta.json')
    if not os.path.exists(mp):
        raise Stop(f'{_rel(mp)} 이 없다 — dft-init 먼저 (러너가 한다)')
    old = {k: v for k, v in _read_json(mp).items() if k != 'created'}
    want = meta if meta is not None else dict(_dft_meta(ctx, plan), **({'shared': old.get('shared')} if plan['stage'] == 'S05' else {}))
    if old != want:
        raise Stop(f'{_rel(mp)} 이 이번 봉인 · 계획 · 공유 끝점과 다르다 — 섞지 않는다 (다른 폴더를 쓰거나 사용자 결정)')
    if _read_json(os.path.join(R, 'dft_plan.json')) != plan:
        raise Stop(f'{_rel(R)}/dft_plan.json 이 이번 계획과 다르다 — 섞지 않는다')
    if plan['stage'] == 'S05':
        sh = old.get('shared') or {}
        if sorted(sh) != sorted(plan['paths']):
            raise Stop('공유 끝점 묶음이 두 경로 (Zr · CuI) 가 아니다 — 섞지 않는다')
        for key, b in sh.items():
            d = os.path.join(R, 'shared', b['e4_job'])
            po, pr = os.path.join(d, 'relax.out'), os.path.join(d, 'record.json')
            if (b['e4_job'] != plan['paths'][key]['initial_job'] or not os.path.isfile(po) or S._sha256_file(po) != b['relax_out_sha256']
                    or not os.path.isfile(pr) or hashlib.sha256(S._canon_json(_read_json(pr))).hexdigest() != b['record_sha256']):
                raise Stop(f"공유 끝점 사본 shared/{b['e4_job']} 이 init 때와 다르다 — 섞지 않는다")
    return old


def load_run_plan(ctx, R, expect=None):
    """실행 폴더의 계획 · meta — 계획 해시 = meta = 블록 (expect) · 봉인 = 이번 봉인. (다시 세지 않고 init 때 쓴 것을 지문으로 본다)"""
    mp, pp = os.path.join(R, 'dft_meta.json'), os.path.join(R, 'dft_plan.json')
    if not os.path.exists(mp) or not os.path.exists(pp):
        raise Stop(f'{_rel(R)} 에 dft_meta · dft_plan 이 없다 — dft-init 먼저 (러너가 한다)')
    meta, plan = _read_json(mp), _read_json(pp)
    if meta.get('schema') != SCHEMA_DFT_RUN or plan.get('schema') != SCHEMA_DFT_PLAN or meta.get('stage') not in DFT_STAGES \
            or plan.get('stage') != meta.get('stage'):
        raise Stop(f'{_rel(R)}: dft_meta · dft_plan 형식 · 단계가 아니다')
    if meta.get('manifest_sha256') != ctx['seal'] or plan.get('manifest_sha256') != ctx['seal']:
        raise Stop(f'{_rel(R)}: 다른 봉인으로 init 된 폴더 — 섞지 않는다')
    if _plan_sha(plan) != meta.get('plan_sha256'):
        raise Stop(f'{_rel(R)}: dft_plan.json 이 init 때 계획 해시와 다르다 (계획이 바뀌었다)')
    check_dft_expect(plan, expect)
    dft_require(ctx, plan, R, {k: v for k, v in meta.items() if k != 'created'})
    return {k: v for k, v in meta.items() if k != 'created'}, plan


# ---- QE 출력 판독 (relax · neb · .path · 상 PW.out)
def parse_qe_relax(text):
    """pw.x relax 출력 한 조각 (한 번 실행) → 읽은 값. 판정은 classify_relax · relax_result 가 한다."""
    seg = BN._last_pwscf_segment(text)
    r = {'gpu': 'GPU acceleration is ACTIVE' in seg, 'header_done': bool(re.search(r'number of k points=', seg)),
         'job_done': 'JOB DONE' in seg, 'n_iter': len(re.findall(r'iteration #\s*\d+', seg)),
         'restart_read': 'Atomic positions and unit cell read from directory' in seg}
    mm = re.search(r'Program PWSCF v\.(\S+) starts', seg)
    r['version'] = mm.group(1) if mm else None
    mm = re.search(r'number of k points=\s*(\d+)', seg)
    r['n_k'] = int(mm.group(1)) if mm else None
    mm = re.search(r'number of atoms/cell\s*=\s*(\d+)', seg)
    r['nat'] = int(mm.group(1)) if mm else None
    mm = re.search(r'^\s*nstep\s*=\s*(\d+)\s*$', seg, re.M)
    r['nstep'] = int(mm.group(1)) if mm else None
    mm = re.search(r'celldm\(1\)=\s*([-\d.]+)', seg)
    alat = float(mm.group(1)) if mm else None
    mm = re.search(r'Estimated max dynamical RAM per process >\s*([\d.]+)\s*(\w+)', seg)
    r['ram'] = f'{mm.group(1)} {mm.group(2)}' if mm else None
    ax = re.findall(r'^\s*a\((\d)\) = \(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)', seg, re.M)
    r['axes_A'] = ([[float(c) * alat * S.BOHR_TO_A for c in a[1:]] for a in ax[:3]] if (alat and len(ax) >= 3) else None)
    syms, pos = [], []
    k = seg.find('positions (alat units)')
    if k >= 0 and alat and r['nat']:
        for ln in seg[k:].splitlines()[1:]:
            mm = re.match(r'^\s*(\d+)\s+(\S+)\s+tau\(\s*(\d+)\)\s*=\s*\(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)', ln)
            if not mm:
                break
            syms.append(mm.group(2))
            pos.append([float(mm.group(j)) * alat * S.BOHR_TO_A for j in (4, 5, 6)])
    r['symbols'], r['positions_A'] = syms, pos
    r['bang_Ry'] = [float(x) for x in re.findall(r'^!\s+total energy\s+=\s+([-\d.]+)\s+Ry', seg, re.M)]
    sc = re.findall(r'number of scf cycles\s*=\s*(\d+)', seg)
    bf = re.findall(r'number of bfgs steps\s*=\s*(\d+)', seg)
    r['scf_cycles'] = int(sc[-1]) if sc else None
    r['bfgs_steps'] = int(bf[-1]) if bf else None
    mm = re.search(r'bfgs converged in\s+(\d+)\s+scf cycles and\s+(\d+)\s+bfgs steps', seg)
    r['conv'] = (int(mm.group(1)), int(mm.group(2))) if mm else None
    mm = re.search(r'Final energy\s+=\s+([-\d.]+)\s+Ry', seg)
    r['final_energy_Ry'] = float(mm.group(1)) if mm else None
    r['final_block'] = bool(re.search(r'Begin final coordinates.*?End final coordinates', seg, re.S))
    r['exhaust'] = 'The maximum number of steps has been reached' in seg
    r['bfgs_failed'] = bool(re.search(r'bfgs failed', seg, re.I))
    r['scf_noconv'] = 'convergence NOT achieved' in seg
    r['stopped'] = bool(re.search(r'Program stopped by user request|Maximum CPU time exceeded', seg))
    mm = re.search(r'Error in routine\s+(\S+)', seg)
    r['error'] = mm.group(1) if mm else None
    r['oom'] = bool(re.search(r'out of memory|cudaErrorMemoryAllocation|CUDA_ERROR_OUT_OF_MEMORY|cannot allocate', seg, re.I))
    F, idx = [], []
    lb = max(seg.rfind('\n!'), 0)   # 힘 · 응력은 마지막 '!' (마지막 기하) 뒤의 것만 — 앞 걸음의 블록을 마지막 것으로 읽지 않는다
    k = seg.rfind('Forces acting on atoms (cartesian axes, Ry/au):')
    if k >= lb and r['nat']:
        for ln in seg[k:].splitlines()[1:]:
            mm = re.match(r'^\s*atom\s+(\d+)\s+type\s+\d+\s+force =\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)', ln)
            if mm:
                idx.append(int(mm.group(1)))
                F.append([float(mm.group(j)) for j in (2, 3, 4)])
                if len(F) == r['nat']:
                    break
            elif F:
                break
    r['force_idx'], r['forces_Ry_bohr'] = idx, F
    tf = re.findall(r'Total force =\s+([\d.]+)', seg)
    r['total_force_Ry_bohr'] = float(tf[-1]) if tf else None
    r['stress_kbar'], r['P_kbar'] = None, None
    k = seg.rfind('total   stress  (Ry/bohr**3)')
    if k >= lb:
        mm = re.match(r'total   stress  \(Ry/bohr\*\*3\)\s+\(kbar\)\s+P=\s*([-\d.]+)', seg[k:])
        rows = []
        for ln in seg[k:].splitlines()[1:4]:
            t = ln.split()
            if len(t) == 6:
                try:
                    rows.append([float(x) for x in t[3:]])
                except ValueError:
                    break
        if mm and len(rows) == 3:
            r['P_kbar'], r['stress_kbar'] = float(mm.group(1)), rows
    mm = re.search(r'PWSCF\s+:(.*?)CPU(.*?)WALL', seg)
    r['wall_s'] = _qe_time(mm.group(2)) if mm else None
    return r


def classify_relax(p):
    """→ conv (끝까지 수렴) · stopped (사용자 · 시간 — 이어 돈다) · exhaust · bfgs_failed · scf_noconv (failed) · oom · error · none (멈춤)."""
    if p['conv'] and p['final_block'] and p['job_done']:
        return 'conv'
    for k in ('stopped', 'exhaust', 'bfgs_failed', 'scf_noconv', 'oom'):
        if p[k]:
            return k
    return 'error' if p['error'] else 'none'


def parse_neb_out(text):
    """neb.x 출력 한 조각 (마지막 'Program NEB' 실행) → 읽은 값 (반복 · 마지막 표 · 수렴 · CI · 표지)."""
    i = text.rfind('Program NEB')
    seg = text[i:] if i >= 0 else text
    r = {'job_done': 'JOB DONE' in seg}
    mm = re.search(r'Program NEB v\.(\S+) starts', seg)
    r['version'] = mm.group(1) if mm else None
    mm = re.search(r'CI_scheme\s*=\s*(\S+)', seg)
    r['ci_scheme'] = mm.group(1).strip("'") if mm else None
    mm = re.search(r'restart_mode\s*=\s*(\S+)', seg)
    r['restart_mode'] = mm.group(1).strip("'") if mm else None
    mm = re.search(r'nstep_path\s*=\s*(\d+)', seg)
    r['nstep_path'] = int(mm.group(1)) if mm else None
    mm = re.search(r'num_of_images\s*=\s*(\d+)', seg)
    r['num_of_images'] = int(mm.group(1)) if mm else None
    its = [int(x) for x in re.findall(r'-{5,}\s*iteration\s+(\d+)\s*-{5,}', seg)]
    r['iterations'] = its
    r['last_iter'] = its[-1] if its else None
    r['n_act'] = len(re.findall(r'activation energy \(->\)', seg))
    tabs = []
    for mm in NEB_HEAD_RE.finditer(seg):
        rows = []
        for ln in seg[mm.end():].splitlines()[1:]:
            t = ln.split()
            if len(t) == 4 and t[0].isdigit() and t[3] in ('T', 'F'):
                try:
                    rows.append((int(t[0]), float(t[1]), float(t[2])))
                except ValueError:
                    break
            elif rows:
                break
        tabs.append(rows)
    r['tables'] = tabs
    last = tabs[-1] if tabs else []
    r['energies_eV'] = [e for _, e, _ in last]
    r['max_error'] = max((er for _, _, er in last), default=None)
    ci = re.findall(r'climbing image\s*=\s*(\d+)', seg)
    r['climbing_image'] = int(ci[-1]) if ci else None
    mm = re.search(r'convergence achieved in\s+(\d+)\s+iterations', seg)
    r['converged'] = bool(mm)
    r['conv_iter'] = int(mm.group(1)) if mm else None
    r['maxsteps'] = bool(re.search(r'maximum number of steps', seg, re.I))
    r['stopped'] = bool(re.search(r'Program stopped by user request|Maximum CPU time exceeded', seg))
    mm = re.search(r'Error in routine\s+(\S+)', seg)
    r['error'] = mm.group(1) if mm else None
    r['oom'] = bool(re.search(r'out of memory|cudaErrorMemoryAllocation|CUDA_ERROR_OUT_OF_MEMORY|cannot allocate', seg, re.I))
    mm = re.search(r'NEB\s+:(.*?)CPU(.*?)WALL', seg)
    r['wall_s'] = _qe_time(mm.group(2)) if mm else None
    return r


def classify_neb(p, nstep_path):
    """→ conv · stopped (이어 돈다) · maxsteps (failed — nstep_path 소진) · oom · error · none (멈춤)."""
    if p['converged']:
        return 'conv'
    if p['stopped']:
        return 'stopped'
    if p['maxsteps'] or (p['job_done'] and p['last_iter'] is not None and p['last_iter'] >= nstep_path):
        return 'maxsteps'
    if p['oom']:
        return 'oom'
    return 'error' if p['error'] else 'none'


def parse_neb_path(text):
    """<prefix>.path (QE NEB 재시작 파일) → 반복 번호 · 상 수 · 상마다 에너지 (Ha → eV) · 좌표 (bohr → Å)."""
    L = text.splitlines()
    try:
        i = L.index('RESTART INFORMATION')
        istep, nstep = int(L[i + 1].split()[0]), int(L[i + 2].split()[0])
        j = L.index('NUMBER OF IMAGES')
        nimg = int(L[j + 1].split()[0])
        k = L.index('ENERGIES, POSITIONS AND GRADIENTS')
    except (ValueError, IndexError) as e:
        raise ValueError(f'.path 머리를 못 읽었다 ({e})')
    E, P, cur = [], [], None
    for ln in L[k + 1:]:
        t = ln.split()
        if not t:
            continue
        if t[0] == 'Image:':
            cur = []
            P.append(cur)
            E.append(None)
            continue
        if cur is None:
            raise ValueError('.path: Image: 앞에 줄이 있다')
        if E[-1] is None and len(t) == 1:
            E[-1] = float(t[0]) * HA_EV
            continue
        if len(t) not in (6, 9):
            raise ValueError(f'.path 좌표 줄 꼴이 아니다 ({ln.strip()[:60]})')
        cur.append([float(x) * S.BOHR_TO_A for x in t[:3]])
    if len(P) != nimg or any(e is None for e in E):
        raise ValueError(f'.path 상 {len(P)} ≠ {nimg} (또는 에너지 없음)')
    return {'istep': istep, 'nstep': nstep, 'n_images': nimg, 'energies_eV': E, 'positions_A': P}


def image_outputs(D):
    """NEB 상마다의 pw 출력 (QE 7.4.1 neb.x — <outdir>/<prefix>_<상>/PW.out) → [(상대 경로, 글)]."""
    out = []
    for dp, _, fns in os.walk(os.path.join(D, 'tmp')):
        for fn in fns:
            if fn == 'PW.out':
                p = os.path.join(dp, fn)
                out.append((os.path.relpath(p, D), open(p, encoding='utf-8', errors='replace').read()))
    return sorted(out)


def neb_gpu_check(D, version):
    """상 PW.out 마다: 판 = 봉인 · k 점 줄을 찍은 출력은 GPU 줄이 있어야. → (상 출력 수, 나쁜 것 목록, GPU 줄 없는 것 목록, 메모리 어림 첫 값)."""
    bad, nogpu, ram = [], [], None
    outs = image_outputs(D)
    for rel, txt in outs:
        mm = re.search(r'Program PWSCF v\.(\S+) starts', txt)
        if mm and mm.group(1) != version:
            bad.append(f'{rel}: QE {mm.group(1)} ≠ 봉인 {version}')
        if 'number of k points=' in txt and 'GPU acceleration is ACTIVE' not in txt:
            nogpu.append(rel)
        mm = re.search(r'Estimated max dynamical RAM per process >\s*([\d.]+)\s*(\w+)', txt)
        if mm and ram is None:
            ram = f'{mm.group(1)} {mm.group(2)}'
    return len(outs), bad, nogpu, ram


def _segments(D, out):
    """잡 출력 조각 — <out>.seg1 … (앞 조각 · 다시 붙기 전) + <out> (지금 · 있으면) → [(이름, 글)]."""
    segs, n = [], 1
    while os.path.exists(os.path.join(D, f'{out}.seg{n}')):
        segs.append((f'{out}.seg{n}', open(os.path.join(D, f'{out}.seg{n}'), encoding='utf-8', errors='replace').read()))
        n += 1
    if os.path.exists(os.path.join(D, out)):
        segs.append((out, open(os.path.join(D, out), encoding='utf-8', errors='replace').read()))
    return segs


# ---- 기록 (jobs.jsonl · 잡마다 끝난 상태 한 줄)
def validate_dft_record(ctx, meta, plan, rec, where):
    """잡 기록 한 줄 — 형식 · 봉인 · 계획 · 잡 이름 · 상태 ↔ 표지 · 이유 · (ok · flagged) 결과 좌표 · 해시 · 에너지 · 힘 · 곡선."""
    if not isinstance(rec, dict) or rec.get('schema') != SCHEMA_DFT_REC:
        raise Stop(f'{where}: 잡 기록 형식이 아니다')
    if str(rec.get('manifest_sha256')) != ctx['seal']:
        raise Stop(f"{where}: 다른 봉인의 잡 기록 ({str(rec.get('manifest_sha256'))[:12]}…) — 섞지 않는다 (사용자 결정)")
    if rec.get('plan_sha256') != meta['plan_sha256'] or rec.get('stage') != meta['stage'] or rec.get('src_sums') != meta['src_sums']:
        raise Stop(f'{where}: 다른 계획 · 단계 · 원자료의 잡 기록 — 섞지 않는다 (사용자 결정)')
    j = next((x for x in plan['jobs'] if x['job'] == rec.get('job')), None)
    if j is None or rec.get('kind') != j['kind']:
        raise Stop(f"{where}: 계획에 없는 잡 · 종류 {rec.get('job')!r} · {rec.get('kind')!r}")
    state, flags, why = rec.get('state'), rec.get('flags'), rec.get('reason')
    if state not in DFT_STATES or not isinstance(flags, list) or any(x not in DFT_FLAGS for x in flags):
        raise Stop(f'{where}: 상태 · 표지 {state!r} · {flags!r}')
    if ((state == 'ok' and (flags or why)) or (state == 'flagged' and (not flags or not why))
            or (state in ('failed', 'skipped') and (flags or not why))):
        raise Stop(f'{where}: 상태 {state} 와 표지 {flags} · 이유가 맞지 않는다')
    res = rec.get('result')
    if state == 'skipped':
        if res is not None or rec.get('segments'):
            raise Stop(f'{where}: 안 돌린 잡 (skipped) 에 결과 · 출력이 있다')
        return
    segs = rec.get('segments')
    if not isinstance(segs, list) or not segs or not all(isinstance(s, dict) and re.fullmatch(r'[0-9a-f]{64}', str(s.get('sha256')))
                                                        for s in segs):
        raise Stop(f'{where}: 출력 조각 지문이 없다')
    if rec.get('out_sha256') != segs[-1]['sha256']:
        raise Stop(f'{where}: out_sha256 ≠ 마지막 조각 지문')
    if not isinstance(res, dict):
        raise Stop(f'{where}: 결과가 없다')
    if state == 'failed':
        return
    if j['kind'] == 'relax':
        syms, P = j['symbols'], res.get('positions_A')
        if not _pos_ok(P, len(syms)) or not _pos_ok(res.get('forces_eV_A'), len(syms)):
            raise Stop(f'{where}: 이완 결과 좌표 · 힘이 (nat, 3) 유한 배열이 아니다')
        if res.get('geometry_hash') != geometry_hash(plan['dft_cell_A'], syms, P):
            raise Stop(f'{where}: 결과 geometry_hash 가 좌표 · 셀과 맞지 않는다')
        try:
            en = S.check(res.get('energy'))
        except S.TypedError as e:
            raise Stop(f'{where}: 에너지 형식 — {e}')
        if en['status'] != state or en.get('unit') != 'eV/cell' or sorted(en.get('flags') or []) != sorted(flags):
            raise Stop(f'{where}: 에너지 상태 · 단위 · 표지 ≠ 기록 상태')
        if (state == 'flagged') != bool((res.get('site') or {}).get('reconstructed')):
            raise Stop(f'{where}: 자리 검사 결과 ↔ site_reconstructed 표지가 맞지 않는다')
        bs = res.get('bfgs_steps')
        if isinstance(bs, bool) or not isinstance(bs, int) or not 0 <= bs <= QE_RELAX_NSTEP:
            raise Stop(f'{where}: BFGS 걸음 {bs!r} (0…{QE_RELAX_NSTEP})')
        return
    E, P = res.get('energies_eV'), res.get('positions_A')
    n_img = plan['settings']['images']
    nat = len(_job(plan, plan['paths'][j['path_key']]['final_job'])['symbols'])
    if (not isinstance(E, list) or len(E) != n_img or any(_fin(x) is None for x in E) or not isinstance(P, list) or len(P) != n_img
            or not all(_pos_ok(q, nat) for q in P) or res.get('converged') is not True):
        raise Stop(f'{where}: NEB 결과 — 상 {n_img} 개의 에너지 · 좌표 · 수렴이 아니다')
    if j['kind'] == 'neb_ci':
        pr = res.get('profile') if isinstance(res.get('profile'), dict) else {}
        try:
            st_e = S.check(pr.get('escape'))['status']
            for kk in ('KRA', 'capture'):
                S.check(pr.get(kk))
        except S.TypedError as e:
            raise Stop(f'{where}: 곡선 판독 값 형식 — {e}')
        if st_e != state or sorted(pr.get('flags') or []) != sorted(flags) or res.get('ci_ran') is not True:
            raise Stop(f'{where}: 곡선 판독 ({st_e} {pr.get("flags")}) · CI 가 기록 상태 ({state} {flags}) 와 맞지 않는다')
    elif state != 'ok':
        raise Stop(f'{where}: no-CI 단계는 ok · failed 뿐 (표지는 CI 곡선에서)')


def dft_load(ctx, meta, plan, R):
    """jobs.jsonl 의 잡 기록 전부 (검사 · 같은 잡 두 줄이면 Stop)."""
    recs, seen = [], set()
    for p in dft_rec_paths(R):
        for r in read_jsonl(ctx, p, validate=lambda c, rec, w: validate_dft_record(c, meta, plan, rec, w)):
            if r['job'] in seen:
                raise Stop(f"잡 {r['job']} 기록이 두 줄 — 섞지 않는다")
            seen.add(r['job'])
            recs.append(r)
    return recs


def _dft_rec(ctx, meta, job, state, flags, reason, segs, result, input_sha):
    return {'schema': SCHEMA_DFT_REC, 'stage': meta['stage'], 'job': job['job'], 'kind': job['kind'], 'state': state, 'flags': list(flags),
            'reason': reason, 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'src_sums': meta['src_sums'],
            'input_sha256': input_sha, 'segments': [{'name': n, 'sha256': _sha_txt(t)} for n, t in segs],
            'out_sha256': _sha_txt(segs[-1][1]) if segs else None, 'result': result, 'tool': TOOL_SHA16,
            'finished': datetime.now().isoformat(timespec='seconds')}


def _append_rec(ctx, meta, plan, R, rec):
    validate_dft_record(ctx, meta, plan, rec, 'new')
    append_jsonl(os.path.join(R, 'jobs.jsonl'), rec)
    return rec


# ---- 잡 판정 (relax · neb) → 기록
def _first_bang(segs):
    for _, t in segs:
        b = parse_qe_relax(t)['bang_Ry']
        if b:
            return b[0] * RY_EV
    return None


def _sp_check(job, segs):
    """E4 첫 SCF ↔ S0-2 단일점 → (기록, 나쁨 글 · 없으면 None) · 계획에 S0-2 값이 없으면 (None, None)."""
    if job.get('sp_dft_eV') is None:
        return None, None
    e = _first_bang(segs)
    sp = {'s02_sp_eV': job['sp_dft_eV'], 'first_scf_eV': e, 'delta_eV': None if e is None else round(e - job['sp_dft_eV'], 6),
          'tol_eV': SP_DFT_TOL_EV}
    if e is not None and abs(e - job['sp_dft_eV']) > SP_DFT_TOL_EV:
        return sp, f'첫 SCF ≠ S0-2 단일점 (|Δ| > {SP_DFT_TOL_EV} eV — 같은 구조 · 같은 설정이 아니다)'
    return sp, None


def relax_result(ctx, plan, job, segs, D):
    """수렴한 relax → (상태, 표지, 이유, 결과). 판 · GPU 줄 (SCF 를 돈 조각마다) · pw.x 가 읽은 시작 좌표 · 셀 = 계획 · BFGS 걸음 ≤ 상한
    (이어 돌기 합 — QE 가 bfgs 이력을 잇는다) · nstep 머리 · 마지막 좌표 (relaxed_rows) · '!' = Final energy · 힘 · 응력 · 자리 검사 ·
    (E4) 첫 SCF = S0-2 단일점. 하나라도 틀리면 failed (이유)."""
    ps = [parse_qe_relax(t) for _, t in segs]
    last = ps[-1]
    syms, nat = job['symbols'], len(job['symbols'])
    cell = np.asarray(plan['dft_cell_A'], float)
    bad = []
    for (n, _), p in zip(segs, ps):
        if p['version'] not in (None, ctx['sw']['qe']):
            bad.append(f"{n}: QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
        if p['n_iter'] and not p['gpu']:
            bad.append(f'{n}: SCF 를 돌았는데 GPU 줄 없음 (CPU 로 돈 조각)')
        if p['header_done'] and p['nstep'] != QE_RELAX_NSTEP:
            bad.append(f"{n}: nstep {p['nstep']} ≠ {QE_RELAX_NSTEP} (QE 기본 — 입력 생성기가 nstep 을 안 쓴다)")
        if p['header_done'] and (p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - cell).max()) > QE_POS_TOL_A):
            bad.append(f'{n}: pw.x 가 읽은 셀이 host.dft 3×3×3 과 다르다')
    p0 = next((p for p in ps if p['header_done']), None)
    if p0 is None or p0['symbols'] != syms or len(p0['positions_A']) != nat:
        bad.append('pw.x 가 읽은 원자 목록이 입력과 다르다')
    elif float(np.abs(np.asarray(p0['positions_A']) - np.asarray(job['start_positions_A'])).max()) > QE_POS_TOL_A:
        bad.append('pw.x 가 읽은 시작 좌표가 입력과 다르다')
    nb = last['conv'][1]
    if nb > QE_RELAX_NSTEP:
        bad.append(f'BFGS {nb} 걸음 > {QE_RELAX_NSTEP} (이어 돌기 합)')
    try:
        P = _round_pos(BN.relaxed_rows(os.path.join(D, segs[-1][0]), syms))
    except ValueError as e:
        P = None
        bad.append(f'마지막 좌표를 못 읽었다 ({str(e)[:120]})')
    if not last['bang_Ry'] or last['final_energy_Ry'] is None or abs(last['bang_Ry'][-1] - last['final_energy_Ry']) > 1e-6:
        bad.append("마지막 '!' 총에너지 ≠ Final energy (또는 없음)")
    if last['force_idx'] != list(range(1, nat + 1)):
        bad.append(f"마지막 힘 줄 {len(last['force_idx'])} 개 (atom 1…{nat} 이어야)")
    if last['stress_kbar'] is None:
        bad.append('마지막 응력 줄 없음 (tstress)')
    sp, sp_bad = _sp_check(job, segs)
    if sp is not None and sp['first_scf_eV'] is None:
        sp_bad = "첫 SCF '!' 가 없다 (S0-2 단일점과 못 견준다)"
    if sp_bad:
        bad.append(sp_bad)
    base = {'bfgs_steps': nb, 'scf_cycles': last['conv'][0], 'n_segments': len(segs), 'n_k': p0['n_k'] if p0 else None,
            'ram': p0['ram'] if p0 else None, 'wall_s': round(sum(p['wall_s'] or 0.0 for p in ps), 2),
            'total_force_Ry_bohr': last['total_force_Ry_bohr'], 'sp_check': sp}
    if bad:
        return 'failed', [], ' · '.join(bad)[:600], dict(base, energy=S.failed('판정 실패', 'eV/cell'))
    F = np.asarray(last['forces_Ry_bohr'], float) * RYB_EVA
    sig = np.asarray(last['stress_kbar'], float) / 10.0
    sc = site_check_dft(ctx, P, job['smap'], syms)
    E = S.ok(last['bang_Ry'][-1] * RY_EV, 'eV/cell', source="QE relax (마지막 '!') × 13.605693122994")
    flags = ['site_reconstructed'] if sc['reconstructed'] else []
    if flags:
        E = S.with_flags(E, 'site_reconstructed')
    res = dict(base, energy=E, positions_A=P, geometry_hash=geometry_hash(cell, syms, P), forces_eV_A=np.round(F, 8).tolist(),
               max_force_eV_A=round(float(np.linalg.norm(F, axis=1).max()), 6), stress_GPa=np.round(sig, 6).tolist(),
               P_GPa=round(last['P_kbar'] / 10.0, 6),
               site={'reconstructed': bool(sc['reconstructed']), 'reasons': [str(x)[:300] for x in sc['reasons']][:10],
                     'max_disp_A': _fin(sc.get('max_disp_A')), 'dopant_disp_A': {str(k): _fin(v) for k, v in (sc.get('dopant_disp_A') or {}).items()}})
    if flags:
        return 'flagged', flags, 'site_reconstructed — DFT 이완 뒤 결함 자리가 바뀜 (카드 §2 E2 · E3 · 판독기 gate_g0 가 거부)', res
    return 'ok', [], None, res


def _neb_endpoints(ctx, meta, plan, R, key):
    """NEB 끝점 둘 (DFT 이완 좌표) — 시작 = 공유 S0-4 E4 이완 (shared/ 사본의 마지막 좌표 · 해시 = init 때 묶은 것) · 끝 = EP_<열쇠>_final 기록 (ok)."""
    pth = plan['paths'][key]
    jf = _job(plan, pth['final_job'])
    syms = jf['symbols']
    try:
        pi = _round_pos(BN.relaxed_rows(os.path.join(R, 'shared', pth['initial_job'], 'relax.out'), syms))
    except (OSError, ValueError) as e:
        raise Stop(f"{key}: 공유 시작 끝점 shared/{pth['initial_job']} 의 마지막 좌표를 못 읽었다 — {str(e)[:120]}")
    b = (meta.get('shared') or {}).get(key) or {}
    if geometry_hash(plan['dft_cell_A'], syms, pi) != b.get('geometry_hash'):
        raise Stop(f"{key}: 공유 시작 끝점 (shared/{pth['initial_job']}) 의 geometry_hash ≠ init 때 묶은 값")
    rf = next((r for r in dft_load(ctx, meta, plan, R) if r['job'] == pth['final_job']), None)
    if rf is None or rf['state'] != 'ok':
        raise Stop(f"{key}: 끝 끝점 {pth['final_job']} 이 ok 가 아니다")
    return syms, pi, rf['result']['positions_A'], b['geometry_hash'], rf['result']['geometry_hash']


def neb_result(ctx, meta, plan, job, segs, D, R):
    """끝난 NEB 단계 → (상태, 표지, 이유, 결과). 판 · CI 차례 (no-CI · auto) · 상 PW.out 마다 GPU 줄 · .path 의 반복 번호 = 출력 ·
    .path 에너지 = 마지막 표 · (CI) 기어오른 상 줄 · 곡선 판독 (li2s_screen.neb_profile — 봉우리 수 · 구경꾼 0.8 Å · 끝점 = 입력 끝점)."""
    key = job['path_key']
    pth = plan['paths'][key]
    p = parse_neb_out(segs[-1][1])
    bad = []
    if p['version'] != ctx['sw']['qe']:
        bad.append(f"NEB 판 {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
    want_ci = 'auto' if job['kind'] == 'neb_ci' else 'no-CI'
    if p['ci_scheme'] != want_ci:
        bad.append(f"CI_scheme {p['ci_scheme']!r} ≠ {want_ci}")
    if job['kind'] == 'neb_ci' and p['climbing_image'] is None:
        bad.append('CI 단계인데 climbing image 줄이 없다')
    n_img_out, gbad, nogpu, ram = neb_gpu_check(D, ctx['sw']['qe'])
    if n_img_out == 0:
        bad.append('상 PW.out 이 없다 (GPU 줄을 못 봤다)')
    bad += gbad + [f'{x}: GPU 줄 없음' for x in nogpu]
    try:
        pf = parse_neb_path(open(os.path.join(D, job['prefix'] + '.path'), encoding='utf-8').read())
    except (OSError, ValueError) as e:
        pf = None
        bad.append(f'.path 를 못 읽었다 ({str(e)[:120]})')
    syms, pi, pfin, _, _ = _neb_endpoints(ctx, meta, plan, R, key)
    nat = len(syms)
    if pf is not None:
        if pf['n_images'] != plan['settings']['images'] or pf['istep'] != p['last_iter']:
            bad.append(f".path 상 {pf['n_images']} · 반복 {pf['istep']} ≠ 출력 ({plan['settings']['images']} · {p['last_iter']})")
        elif len(p['energies_eV']) != pf['n_images'] or max(abs(a - b) for a, b in zip(pf['energies_eV'], p['energies_eV'])) > NEB_E_TOL_EV:
            bad.append('.path 에너지 ≠ 출력 마지막 표')
        if any(np.asarray(q).shape != (nat, 3) for q in pf['positions_A']):
            bad.append('.path 좌표가 (nat, 3) 이 아니다')
    res = {'iterations': p['last_iter'], 'conv_iter': p['conv_iter'], 'ci_scheme': p['ci_scheme'], 'climbing_image': p['climbing_image'],
           'max_error_eV_A': p['max_error'], 'path_thr': plan['settings']['path_thr'], 'n_image_outputs': n_img_out, 'ram': ram,
           'wall_s': round(sum(parse_neb_out(t)['wall_s'] or 0.0 for _, t in segs), 2), 'n_segments': len(segs), 'converged': True,
           'ci_ran': job['kind'] == 'neb_ci'}
    if bad:
        return 'failed', [], ' · '.join(bad)[:600], dict(res, converged=None)
    E, P = [round(e, 8) for e in pf['energies_eV']], [_round_pos(q) for q in pf['positions_A']]
    res.update(energies_eV=E, positions_A=P)
    if job['kind'] == 'neb_noci':
        return 'ok', [], None, res
    cell = np.asarray(plan['dft_cell_A'], float)
    pr = _clean_profile(S.neb_profile(E, True, P, moving=pth['moving_atom'], cellA=cell, near='initial', symbols=syms,
                                      moving_symbol='Li', expected_endpoints=(pi, pfin)))
    res['profile'] = pr
    res['hop_check_line'] = S.hop_line(pr['escape']['value'], HOP_T_K) if pr['escape'].get('value') is not None else None
    st_e = pr['escape']['status']
    if st_e == 'ok':
        return 'ok', [], None, res
    if st_e == 'flagged':
        return 'flagged', list(pr['flags']), '; '.join(pr['reasons'])[:600] or '안장점 하나 아님', res
    return 'failed', [], 'NEB 곡선 판독 실패 — ' + '; '.join(pr['reasons'])[:500], dict(res, converged=None)


def _input_sha(R, job):
    if job['kind'] == 'relax':
        return job['input_sha256']
    pp = os.path.join(_jdir(R, job), f"prep_{job['kind']}.json")
    return _read_json(pp)['input_sha256'] if os.path.exists(pp) else None


def finalize_job(ctx, meta, plan, R, job, log=print):
    """잡의 지금 출력 → (코드, 글). 0 = 끝난 상태를 기록함 (ok · flagged · failed) · 4 = 깨끗이 멈춤 (이어 돈다 · 기록 없음) ·
    3 = 덜 끝남 · 크래시 · QE 오류 · 메모리 (기록 없음 · 멈춤 — 사용자 결정).
    GPU 줄 없는 조각 · (E4) 첫 SCF ≠ S0-2 단일점은 출력이 끝났든 끊겼든 failed 로 적는다 (러너가 보자마자 끊는다 · 결과 전 기준)."""
    D = _jdir(R, job)
    segs = _segments(D, job['out'])
    if not segs:
        return 3, '출력 없음'
    res = None
    if job['kind'] == 'relax':
        ps = [parse_qe_relax(t) for _, t in segs]
        p = ps[-1]
        nogpu = [n for (n, _), q in zip(segs, ps) if q['header_done'] and not q['gpu']]
        sp, sp_bad = _sp_check(job, segs)
        c = classify_relax(p)
        if nogpu or sp_bad:
            st, fl = 'failed', []
            why = ' · '.join(([f"GPU 줄 없음 ({', '.join(nogpu)} — CPU 로 돈 조각 · 끊음)"] if nogpu else []) + ([sp_bad] if sp_bad else []))
            res = {'bfgs_steps': p['bfgs_steps'], 'n_segments': len(segs), 'sp_check': sp, 'energy': S.failed(why[:200], 'eV/cell')}
        elif c == 'conv':
            st, fl, why, res = relax_result(ctx, plan, job, segs, D)
        elif c in RELAX_FAIL:
            tf = p['total_force_Ry_bohr']
            st, fl, why = 'failed', [], RELAX_FAIL[c] + (f" · 걸음 {p['bfgs_steps']} · 마지막 Total force {tf}" if tf is not None else '')
            res = {'bfgs_steps': p['bfgs_steps'], 'scf_cycles': p['scf_cycles'], 'n_segments': len(segs), 'total_force_Ry_bohr': tf,
                   'sp_check': sp, 'energy': S.failed(RELAX_FAIL[c], 'eV/cell'),
                   'wall_s': round(sum(q['wall_s'] or 0.0 for q in ps), 2)}
        elif c == 'stopped':
            return 4, '깨끗이 멈춤 (사용자 · 시간) — 다시 붙이면 outdir 에서 이어 돈다'
        else:
            return 3, {'oom': 'GPU 메모리 오류', 'error': f"QE 오류 ({p['error']})", 'none': QE_CRASH}[c]
    else:
        p = parse_neb_out(segs[-1][1])
        n_img, _, nogpu, _ = neb_gpu_check(D, ctx['sw']['qe'])
        c = classify_neb(p, plan['settings']['nstep_path'])
        if nogpu:
            st, fl, why = 'failed', [], f"GPU 줄 없음 ({', '.join(nogpu[:3])} — CPU 로 돈 상 · 끊음)"
            res = {'iterations': p['last_iter'], 'converged': False, 'n_segments': len(segs), 'n_image_outputs': n_img}
        elif c == 'conv':
            st, fl, why, res = neb_result(ctx, meta, plan, job, segs, D, R)
        elif c == 'maxsteps':
            st, fl, why = 'failed', [], (f"NEB 미수렴 (nstep_path {plan['settings']['nstep_path']} 소진 · 마지막 반복 {p['last_iter']} · "
                                         f"경로 최대 힘 {p['max_error']} eV/Å > {plan['settings']['path_thr']})")
            res = {'iterations': p['last_iter'], 'max_error_eV_A': p['max_error'], 'converged': False, 'n_segments': len(segs)}
        elif c == 'stopped':
            return 4, '깨끗이 멈춤 (사용자 · 시간) — 다시 붙이면 .path 에서 이어 돈다'
        else:
            return 3, {'oom': 'GPU 메모리 오류', 'error': f"QE 오류 ({p['error']})", 'none': QE_CRASH}[c]
    rec = _append_rec(ctx, meta, plan, R, _dft_rec(ctx, meta, job, st, fl, why, segs, res, _input_sha(R, job)))
    log(f"  {job['job']}: {rec['state']}{(' ' + ','.join(fl)) if fl else ''}{(' — ' + why[:160]) if why else ''}")
    return 0, rec['state']


def early_sp(job, R):
    """E4 잡의 첫 '!' (첫 SCF) ↔ S0-2 단일점 — 0 = 같음 · 5 = 다름 (|Δ| > SP_DFT_TOL_EV) · 7 = 아직 '!' 없음 · 계획에 S0-2 값이 없으면 0."""
    if job.get('sp_dft_eV') is None:
        return 0, '대조할 S0-2 단일점 없음'
    sp, bad = _sp_check(job, _segments(_jdir(R, job), job['out']))
    if sp['first_scf_eV'] is None:
        return 7, "아직 '!' 줄 없음"
    if bad:
        return 5, bad
    return 0, f'첫 SCF = S0-2 단일점 (|Δ| ≤ {SP_DFT_TOL_EV} eV)'


# ---- 다음 잡 (끝난 출력 기록 · 막힌 잡 안 돌림 · 이어 돌기 입력 · NEB 입력 만들기)
RESTART_LINE = "    restart_mode    = 'restart'"
NEB_PREFIX_FILES = ('.path', '.dat', '.int', '.xyz', '.crd', '.axsf')


def restart_variant(text, kind):
    """이어 돌기 입력 — 계획 입력과 restart_mode 한 줄만 다르다 (relax: &CONTROL 밑에 'restart' 를 넣음 · NEB no-CI: from_scratch → restart).
    다른 데가 다르면 ValueError (조용히 다른 입력을 쓰지 않는다)."""
    L = text.splitlines()
    if kind == 'relax':
        if any('restart_mode' in ln for ln in L) or L.count('&CONTROL') != 1:
            raise ValueError('relax 입력에 restart_mode 가 이미 있거나 &CONTROL 이 하나가 아니다')
        i = L.index('&CONTROL')
        new = L[:i + 1] + [RESTART_LINE] + L[i + 1:]
    elif kind == 'neb_noci':
        hits = [i for i, ln in enumerate(L) if ln.strip() == "restart_mode    = 'from_scratch'"]
        if len(hits) != 1:
            raise ValueError("NEB 입력에 restart_mode = 'from_scratch' 줄이 하나가 아니다")
        new = list(L)
        new[hits[0]] = "  restart_mode    = 'restart'"
        if sum(a != b for a, b in zip(L, new)) != 1:
            raise ValueError('NEB 이어 돌기 입력이 한 줄 바꾸기와 다르다')
    else:
        raise ValueError(f'이어 돌기 입력이 없는 종류 {kind!r}')
    return '\n'.join(new) + ('\n' if text.endswith('\n') else '')


def prepare_neb(ctx, meta, plan, R, job):
    """NEB 입력 — no-CI: 끝점 둘 (DFT 이완) 로 neb.in (neutral_cell_inputs 'neb_noci' · 상 7 · path_thr · nstep_path 100) ·
    CI: no-CI 가 남긴 <prefix>.path 위에서 neb_ci.in ('neb_ci' · CI auto · restart). 한 번 쓰면 prep_<종류>.json 에 지문 · 끝점 해시를 남기고
    다시 붙을 때는 그 지문과 같아야 한다. 끝점 연속성 (뛰는 Li 밖 원자가 1.0 Å 안 · 뛰는 Li 가 a/2 의 0.5–1.5 배) 을 본다 (감긴 끝점 막기)."""
    D = _jdir(R, job)
    key = job['path_key']
    pth = plan['paths'][key]
    pp = os.path.join(D, f"prep_{job['kind']}.json")
    syms, pi, pf, ghi, ghf = _neb_endpoints(ctx, meta, plan, R, key)
    k = pth['moving_atom']
    disp = np.linalg.norm(np.asarray(pf, float) - np.asarray(pi, float), axis=1)
    other = float(np.delete(disp, k).max())
    hop = float(plan['a_conv_A']) / 2.0
    if other > NEB_CONT_TOL_A or not 0.5 * hop < float(disp[k]) < 1.5 * hop:
        raise Stop(f'{key}: NEB 끝점이 이어지지 않는다 (뛰는 Li {float(disp[k]):.3f} Å · 그 밖 최대 {other:.3f} Å) — 감긴 좌표 · 자리 바뀜?')
    h = np.asarray(plan['dft_cell_A'], float)
    stage = job['kind']
    inp = os.path.join(D, job['input'])
    if os.path.exists(pp):
        pr = _read_json(pp)
        if not os.path.isfile(inp) or S._sha256_file(inp) != pr.get('input_sha256') or (pr.get('initial_geometry_hash'), pr.get('final_geometry_hash')) != (ghi, ghf):
            raise Stop(f"{job['job']}: {job['input']} · 끝점이 처음 만든 때 (prep) 와 다르다 — 섞지 않는다")
        return pr
    if stage == 'neb_ci' and not os.path.isfile(os.path.join(D, job['prefix'] + '.path')):
        raise Stop(f"{job['job']}: no-CI 가 남긴 {job['prefix']}.path 가 없다 — CI 를 시작하지 않는다")
    verify_pp(ctx, os.path.join(R, 'jobs', 'pseudo'))
    try:
        mt = BN.neutral_cell_inputs(D, job['prefix'], _atoms(syms, pi, h), dict(ctx['pool']), os.path.join(R, 'jobs', 'pseudo'), stage,
                                    final_atoms=_atoms(syms, pf, h), nstep=plan['settings']['nstep_path'], images=plan['settings']['images'],
                                    path_thr=plan['settings']['path_thr'], target_formula=dict(S.G0_ROLE_COMPOSITION[pth['initial_role']]),
                                    orbit_id=pth['cstar_orbit'], manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo')
    except ValueError as e:
        raise Stop(f"{job['job']}: NEB 입력을 못 만들었다 — {e}")
    if os.path.basename(mt['path']) != job['input']:
        raise Stop(f"{job['job']}: 생성기가 쓴 입력 이름 {os.path.basename(mt['path'])} ≠ 계획 {job['input']}")
    txt = open(inp, encoding='utf-8').read()
    if stage == 'neb_ci':
        base = open(os.path.join(D, 'neb.in'), encoding='utf-8').read().splitlines()
        cur = txt.splitlines()
        dif = [(a.strip(), b.strip()) for a, b in zip(base, cur) if a != b]
        if len(base) != len(cur) or sorted(dif) != sorted([("CI_scheme       = 'no-CI'", "CI_scheme       = 'auto'"),
                                                           ("restart_mode    = 'from_scratch'", "restart_mode    = 'restart'")]):
            raise Stop(f"{job['job']}: neb_ci.in 이 neb.in 과 CI_scheme · restart_mode 두 줄 밖에서도 다르다")
    pr = {'job': job['job'], 'input': job['input'], 'input_sha256': _sha_txt(txt), 'initial_geometry_hash': ghi, 'final_geometry_hash': ghf,
          'initial_source': f"S0-4 {pth['initial_job']} (shared/)", 'final_source': pth['final_job'], 'moving_atom': k,
          'moving_disp_A': round(float(disp[k]), 6), 'other_max_disp_A': round(other, 6)}
    _write_json(pp, pr)
    return pr


def _rotate(D, out):
    """지금 출력 → <out>.seg<n> (다음 빈 번호) · 그 stderr 도 같이."""
    n = 1
    while os.path.exists(os.path.join(D, f'{out}.seg{n}')):
        n += 1
    os.rename(os.path.join(D, out), os.path.join(D, f'{out}.seg{n}'))
    err = os.path.join(D, out[:-4] + '.err') if out.endswith('.out') else None
    if err and os.path.exists(err):
        os.rename(err, f'{err}.seg{n}')
    return n


def _clear_exit(D, prefix):
    for p in (os.path.join(D, prefix + '.EXIT'), os.path.join(D, 'tmp', prefix + '.EXIT')):
        if os.path.exists(p):
            os.unlink(p)


def _drop_scratch(D):
    """잡 폴더의 QE 스크래치 (tmp/ — 파동함수 · 상마다 폴더) 를 지운다 — 처음부터 다시 돌 때 · 크래시 뒤 (출력 · .path · 입력은 둔다)."""
    t = os.path.join(D, 'tmp')
    if os.path.isdir(t):
        shutil.rmtree(t)


def dft_next(ctx, meta, plan, R, log=print):
    """다음에 돌 잡 → dict (러너가 읽는 KEY=VALUE) · 다 끝났으면 {'JOB': ''} · 사용자 결정 자리면 {'STOP_WHY': …}.
    · 기록이 있는 잡은 건너뛴다 (failed · skipped 도 기록 — 다시 안 돈다 · 조용히 다시 돌리지 않는다).
    · 앞 잡 (deps) 이 ok 가 아니면 skipped 를 적는다.
    · PP 사본 sha256 = 봉인 · relax.in = 계획 지문 — 다르면 Stop (바로 멈춤).
    · 출력이 이미 있으면: 끝난 출력이면 판정해 적고 다음 잡으로 (러너가 판정 전에 끊겼다) · QE 오류 · 메모리로 끝났으면 STOP_WHY
      (같은 오류를 되풀이하지 않는다) · 그 밖 (깨끗한 멈춤 · 끊김) 은 출력을 조각 <out>.seg<n> 로 옮기고 다시 돈다:
        relax — 깨끗이 멈춤 (EXIT · 'Program stopped by user request') 이고 outdir 의 <prefix>.save/data-file-schema.xml 이 있으면 restart
                (이어 돌기 합 BFGS 가 이미 50 이면 failed 로 적는다) · 끊김 (끝 표시 없음) 은 tmp/ 를 지우고 처음부터 (SEI 선례
                restart_qe_relax.sh — 마커 없이 죽은 잡의 save 는 못 믿는다).
        NEB no-CI — .path 가 읽히고 앞 조각에 끝난 반복이 있으면 restart (끊김이면 상 스크래치 tmp/ 만 지운다 · .path 는 반복마다 쓰인 재시작 파일) ·
                아니면 tmp/ · <prefix>.path 등을 지우고 처음부터.
        NEB CI — 입력이 늘 restart (.path 에서) · 끊김이면 상 스크래치 tmp/ 를 지운다."""
    done = {r['job']: r for r in dft_load(ctx, meta, plan, R)}
    verify_pp(ctx, os.path.join(R, 'jobs', 'pseudo'))
    for job in plan['jobs']:
        if job['job'] in done:
            continue
        bad = [d for d in job['deps'] if (done.get(d) or {}).get('state') != 'ok']
        if bad:
            why = ' · '.join(f"앞 잡 {d} 이 {(done.get(d) or {}).get('state', '기록 없음')}" for d in bad) + ' — 안 돌림'
            done[job['job']] = _append_rec(ctx, meta, plan, R, _dft_rec(ctx, meta, job, 'skipped', [], why, [], None, None))
            log(f"  {job['job']}: skipped — {why}")
            continue
        D = _jdir(R, job)
        os.makedirs(D, exist_ok=True)
        if job['kind'] != 'relax':
            prepare_neb(ctx, meta, plan, R, job)
        inp = os.path.join(D, job['input'])
        if job['kind'] == 'relax' and (not os.path.isfile(inp) or S._sha256_file(inp) != job['input_sha256']):
            raise Stop(f"{job['job']}: relax.in 이 계획 (input_sha256) 과 다르다 — 입력이 달라 돌리지 않는다")
        out = os.path.join(D, job['out'])
        mode, use = 'fresh', job['input']
        if os.path.exists(out) and os.path.getsize(out) == 0:
            os.unlink(out)
            if job['kind'] != 'neb_ci':
                _drop_scratch(D)
        if os.path.exists(out):
            code, msg = finalize_job(ctx, meta, plan, R, job, log)
            if code == 0:
                done = {r['job']: r for r in dft_load(ctx, meta, plan, R)}
                continue
            if code == 3 and msg != QE_CRASH:
                return {'STOP_WHY': f"{job['job']}: 앞 조각이 {msg} 로 끝났다 — 사용자 결정 (노트 '다시 붙는 법' · 같은 오류를 되풀이하지 않는다)"}
            stopped = code == 4
            nseg = _rotate(D, job['out'])
            segs = _segments(D, job['out'])
            if job['kind'] == 'relax':
                if stopped and os.path.isfile(os.path.join(D, 'tmp', job['prefix'] + '.save', 'data-file-schema.xml')):
                    nb = max((parse_qe_relax(t)['bfgs_steps'] or 0 for _, t in segs), default=0)
                    if nb >= QE_RELAX_NSTEP:
                        why = f'BFGS {nb} 걸음을 이어 돌기 합으로 다 썼다 (상한 {QE_RELAX_NSTEP}) — 미수렴'
                        res = {'bfgs_steps': nb, 'n_segments': len(segs), 'energy': S.failed(why, 'eV/cell')}
                        _append_rec(ctx, meta, plan, R, _dft_rec(ctx, meta, job, 'failed', [], why, segs, res, _input_sha(R, job)))
                        log(f"  {job['job']}: failed — {why}")
                        done = {r['job']: r for r in dft_load(ctx, meta, plan, R)}
                        continue
                    mode = 'restart'
                else:
                    _drop_scratch(D)
            elif job['kind'] == 'neb_noci':
                try:
                    okp = parse_neb_path(open(os.path.join(D, job['prefix'] + '.path'), encoding='utf-8').read())['istep'] >= 1
                except (OSError, ValueError):
                    okp = False
                if okp and any(parse_neb_out(t)['n_act'] for _, t in segs):
                    mode = 'restart'
                    if not stopped:
                        _drop_scratch(D)
                else:
                    _drop_scratch(D)
                    for ext in NEB_PREFIX_FILES:
                        if os.path.exists(os.path.join(D, job['prefix'] + ext)):
                            os.unlink(os.path.join(D, job['prefix'] + ext))
            elif not stopped:
                _drop_scratch(D)
            log(f"  {job['job']}: 앞 조각 ({'깨끗이 멈춤 · EXIT' if stopped else msg}) → {job['out']}.seg{nseg} · "
                + ('이어서 (restart)' if (mode == 'restart' or job['kind'] == 'neb_ci') else
                   '처음부터 (tmp/ 지움' + (' · .path 지움' if job['kind'] == 'neb_noci' else '') + ' — 마커 없이 끊긴 save 는 안 믿는다)'))
        if job['kind'] == 'neb_ci':
            mode = 'restart'
        elif mode == 'restart':
            base = open(inp, encoding='utf-8').read()
            use = 'relax_restart.in' if job['kind'] == 'relax' else 'neb_resume.in'
            try:
                rtxt = restart_variant(base, job['kind'])
            except ValueError as e:
                raise Stop(f"{job['job']}: 이어 돌기 입력을 못 만들었다 — {e}")
            rp = os.path.join(D, use)
            if os.path.exists(rp) and open(rp, encoding='utf-8').read() != rtxt:
                raise Stop(f"{job['job']}: {use} 이 이어 돌기 꼴과 다르다 — 섞지 않는다")
            open(rp, 'w', encoding='utf-8').write(rtxt)
        _clear_exit(D, job['prefix'])
        segs = _segments(D, job['out'])
        sp = 1 if (job.get('sp_dft_eV') is not None and _first_bang(segs) is None) else 0
        return {'JOB': job['job'], 'KIND': job['kind'], 'BIN': job['bin'], 'DIR': D, 'INPUT': use, 'OUT': job['out'], 'PREFIX': job['prefix'],
                'SEG': str(len(segs) + 1), 'MODE': mode, 'SPCHECK': str(sp)}
    return {'JOB': ''}


# ---- 비용 (GPU-h — 이 실행 폴더의 QE 조각 벽시계 합 · 카드 §4 비용_상한)
def dft_cost(R):
    """segments.tsv (러너가 조각마다 시작 줄 · 끝 줄 — 잡 · 폴더 · 조각 · 시작 · 끝 · 어떻게) → 쓴 초. 끝 줄이 없는 조각 (크래시 · 재부팅 ·
    지금 도는 것) 은 그 조각의 마지막 심장 박동 (jobs/<잡 폴더>/hb_<잡>.seg<n> — 러너가 QE_POLL 마다) 까지만 센다. GPU 한 장 = 벽시계 = GPU-h."""
    p = os.path.join(R, 'segments.tsv')
    starts, ends = set(), {}
    if os.path.exists(p):
        for ln in open(p, encoding='utf-8').read().splitlines():
            t = ln.split('\t')
            if len(t) != 6:
                continue
            job, d, seg, t0, t1, how = t
            try:
                key = (job, d, int(seg), int(t0))
            except ValueError:
                continue
            if t1 == '':
                starts.add(key)
            else:
                try:
                    ends[key] = int(t1)
                except ValueError:
                    continue
    used = 0
    for key in starts | set(ends):
        job, d, seg, t0 = key
        if key in ends:
            used += max(0, ends[key] - t0)
            continue
        try:
            hb = int(open(os.path.join(R, 'jobs', d, f'hb_{job}.seg{seg}'), encoding='utf-8').read().split()[0])
        except (OSError, ValueError, IndexError):
            hb = t0
        used += max(0, hb - t0)
    return used


# ---- 회수 (S0-4 → e4.json · S0-5 → e3_dft.json)
def dft_collect(ctx, meta, plan, R, log=print):
    """기록 → 회수 묶음 dft_collect/. 기록 없는 잡이 있으면 쓰지 않고 Stop · 잡이 하나라도 ok 가 아니면 쓴 뒤 Stop (멈춤 자리 C — 사용자 결정)."""
    recs = dft_load(ctx, meta, plan, R)
    by = {r['job']: r for r in recs}
    miss = [j['job'] for j in plan['jobs'] if j['job'] not in by]
    if miss:
        raise Stop(f"기록 없는 잡 {len(miss)}/{plan['n_jobs']} ({' · '.join(miss[:3])}) — 블록을 다시 붙이면 남은 잡만 돈다")
    dig = _records_digest_dft(recs)
    cell = plan['dft_cell_A']
    if plan['stage'] == 'S04':
        rows = {}
        for j in plan['jobs']:
            r = by[j['job']]
            res = r['result'] or {}
            rows[j['job']] = {'role': j['role'], 'set': 'reverse', 'state': r['state'], 'flags': r['flags'], 'reason': r['reason'],
                              'family': j['family'], 'orbit_id': j['orbit_id'], 'source_role': j['source_role'],
                              'source_geometry_hash': j['source_geometry_hash'], 'geometry_hash': res.get('geometry_hash'),
                              'cell_A': cell, 'a_conv_A': plan['a_conv_A'], 'symbols': j['symbols'], 'positions_A': res.get('positions_A'),
                              'smap': j['smap'], 'dopant_sites': j['dopant_sites'], 'vacancy_sites': j['vacancy_sites'], 'local_idx': j['local_idx'],
                              'local_mode': ctx['local_mode'], 'energy': res.get('energy'), 'unit_forces': 'eV/Å', 'F_dft': res.get('forces_eV_A'),
                              'stress_GPa': res.get('stress_GPa'), 'P_GPa': res.get('P_GPa'), 'bfgs_steps': res.get('bfgs_steps'),
                              'site': res.get('site'), 'sp_check': res.get('sp_check')}
        body = {'schema': SCHEMA_DFT_E4, 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'src_sums': meta['src_sums'],
                'records_sha256': dig, 'tool': TOOL_SHA16, 'rows': rows,
                'note': '역방향 행 (E4 이온 이완 4 · DFT 셀 host.dft) — F_uma 는 S0-6 (UMA 단일점) 이 더한다 · G0 판정은 S0-5 · S0-6 · S0-7 뒤 · '
                        'E4 고정 점유 nscf 는 G0 판정 뒤 (카드 §2 E4) · 값은 절대값으로 인용하지 않는다'}
        fname = 'e4.json'
    else:
        paths = {}
        for key, pth in plan['paths'].items():
            rci, rno, rep = by[f'NEB_{key}_CI'], by[f'NEB_{key}_noCI'], by[pth['final_job']]
            ji, jf = pth['initial_job'], _job(plan, pth['final_job'])
            b = meta['shared'][key]
            rec4 = _read_json(os.path.join(R, 'shared', ji, 'record.json'))
            res = rci['result'] or {}
            pr = res.get('profile') or {}
            paths[key] = {'family': pth['family'], 'zr_state': pth['zr_state'], 's03_path_id': pth['s03_path_id'], 'hop_id': pth['hop_id'],
                          'from': pth['from'], 'to': pth['to'], 'moving_atom': pth['moving_atom'], 'state': rci['state'], 'flags': rci['flags'],
                          'reason': rci['reason'], 'jobs': {kk: by[kk]['state'] for kk in (pth['final_job'], f'NEB_{key}_noCI', f'NEB_{key}_CI')},
                          'uma': {'escape': pth['uma_escape'], 'uma_escape_hops': pth['uma_escape_hops'],
                                  'cstar_geometry_hash': pth['uma_cstar_geometry_hash'], 'final_geometry_hash': pth['uma_final_geometry_hash']},
                          'dft': {'escape': pr.get('escape'), 'KRA': pr.get('KRA'), 'capture': pr.get('capture'), 'n_peaks': pr.get('n_peaks'),
                                  'spectator_max_A': pr.get('spectator_max_A'), 'flags': pr.get('flags'), 'energies_eV': res.get('energies_eV'),
                                  'iterations_total': res.get('iterations'), 'iterations_noCI': (rno['result'] or {}).get('iterations'),
                                  'climbing_image': res.get('climbing_image'), 'hop_check_line': res.get('hop_check_line')},
                          'initial': {'role': pth['initial_role'], 'source': f'S0-4 {ji} (공유 — 같은 계산)', 'geometry_hash': b['geometry_hash'],
                                      'energy': (rec4.get('result') or {}).get('energy'), 'positions_A': (rec4.get('result') or {}).get('positions_A'),
                                      'F_dft': (rec4.get('result') or {}).get('forces_eV_A')},
                          'final': {'role': f'NEB_{key}_final', 'source': pth['final_job'], 'geometry_hash': (rep['result'] or {}).get('geometry_hash'),
                                    'energy': (rep['result'] or {}).get('energy'), 'positions_A': (rep['result'] or {}).get('positions_A'),
                                    'F_dft': (rep['result'] or {}).get('forces_eV_A'), 'smap': jf['smap'], 'dopant_sites': jf['dopant_sites'],
                                    'vacancy_sites': jf['vacancy_sites'], 'local_idx': jf['local_idx'], 'orbit_id': jf['orbit_id']},
                          'cell_A': cell, 'a_conv_A': plan['a_conv_A'], 'symbols': jf['symbols'], 'local_mode': ctx['local_mode']}
        body = {'schema': SCHEMA_DFT_E3, 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'src_sums': meta['src_sums'],
                's03_sums': meta['s03_sums'], 'plan4_sha256': meta['plan4_sha256'], 'records_sha256': dig, 'tool': TOOL_SHA16, 'paths': paths,
                'note': 'DFT NEB 두 경로 (G0 ⑥) — 시작 끝점 = S0-4 E4 이완 (같은 계산 · 판독기의 정당한 역할 공유) · 끝 끝점 = EP 잡 · '
                        'F_uma 는 S0-6 이 더한다 · G0 ⑥ 숫자 판정은 판독기 gate_g0 (S0-6 · S0-7 뒤) · 값은 절대값으로 인용하지 않는다'}
        fname = 'e3_dft.json'
    cdir = os.path.join(R, 'dft_collect')
    tmp = cdir + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    _write_json(os.path.join(tmp, fname), body)
    with open(os.path.join(tmp, 'summary.txt'), 'w', encoding='utf-8') as fh:
        for j in plan['jobs']:
            r = by[j['job']]
            res = r['result'] or {}
            fh.write(f"{j['job']}\t{r['state']}\t{','.join(r['flags']) or '—'}\t"
                     + (f"BFGS {res.get('bfgs_steps', '—')}\tk {res.get('n_k', '—')}\t{res.get('ram', '—')}" if j['kind'] == 'relax'
                        else f"반복 {res.get('iterations', '—')}\t상 출력 {res.get('n_image_outputs', '—')}\t{res.get('ram', '—')}")
                     + f"\t조각 {len(r['segments'] or [])}\t벽시계 {res.get('wall_s', '—')} s\t{(r['reason'] or '')[:120]}\n")
    if os.path.isdir(cdir):
        if _tree_bytes(tmp) != _tree_bytes(cdir):
            raise Stop(f'{_rel(cdir)} 가 이미 있고 다시 만든 것과 다르다 — 섞지 않는다 (사용자 결정 · 다시 만든 것은 dft_collect.tmp)')
        shutil.rmtree(tmp)
        log(f'  회수 — 앞 회수 {_rel(cdir)} 와 같다 (그대로 둔다)')
    else:
        os.rename(tmp, cdir)
        log(f"  회수 끝 — 잡 {len(recs)}/{plan['n_jobs']} ({_rel(cdir)})")
    notok = [r for r in recs if r['state'] != 'ok']
    if notok:
        raise Stop(f"ok 아닌 잡 {len(notok)} ({'; '.join(r['job'] + ' ' + r['state'] + ' · ' + str(r['reason'])[:70] for r in notok)}) "
                   f"(사용자 결정 · 회수 묶음은 dft_collect/ 에 남았다)")
    return body


def _records_digest_dft(recs):
    return hashlib.sha256(b''.join(S._canon_json(r) + b'\n' for r in sorted(recs, key=lambda r: r['job']))).hexdigest()


def _dft_counts(R):
    """판정 줄용 셈 (검사 없이 읽는다 — 검사는 dft_load · 회수가 한다)."""
    n = {'total': 0, 'ok': 0, 'failed': 0, 'flagged': 0, 'skipped': 0, 'bad': []}
    for p in dft_rec_paths(R):
        for raw in open(p, 'rb').read().split(b'\n'):
            try:
                rec = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(rec, dict) or rec.get('schema') != SCHEMA_DFT_REC:
                continue
            n['total'] += 1
            s = rec.get('state')
            if s in ('ok', 'failed', 'flagged', 'skipped'):
                n[s] += 1
            if s != 'ok':
                n['bad'].append(f"{rec.get('job')} {s} · {str(rec.get('reason') or ','.join(rec.get('flags') or []))[:70]}")
    return n


def verdict_s045(R):
    """S0-4 · S0-5 결과 전 기준 (블록 노트 '결과 전 기준') 과 대조한 한 줄 — 멈춤은 실패가 아니라 미리 정한 멈춤 자리다."""
    mode = _s045_mode(R) or 'S04'
    name = f'S0-{mode[2]}'
    c = _dft_counts(R)
    N = '?'
    try:
        N = re.search(r'^JOBS=(\d+)$', open(os.path.join(R, 'plan.txt'), encoding='utf-8').read(), re.M).group(1)
    except (OSError, AttributeError):
        pass
    stop = paused = ''
    sp = os.path.join(R, 'STOPPED.txt')
    if os.path.exists(sp):
        stop = (open(sp, encoding='utf-8', errors='replace').read().strip().splitlines() or [''])[-1][:300]
    pp = os.path.join(R, 'PAUSED.txt')
    if os.path.exists(pp):
        paused = (open(pp, encoding='utf-8', errors='replace').read().strip().splitlines() or [''])[-1][:200]
    coll = os.path.isdir(os.path.join(R, 'dft_collect'))
    what = '이온 이완' if mode == 'S04' else '잡'
    core = (f"{what} {c['total']}/{N} 기록 · ok {c['ok']} · 실패 {c['failed']} · 표지 {c['flagged']}"
            + (f" · 안 돌림 {c['skipped']}" if mode == 'S05' else ''))
    bad = f" · ok 아닌 잡 ({'; '.join(c['bad'][:4])})" if c['bad'] else ''
    if coll and not stop and not paused and not c['bad'] and str(c['ok']) == N:
        s = (f'S0-4 기준 채움 (이온 이완 {N}/{N} ok · 실패 0 · 표지 0)' if mode == 'S04' else
             f'S0-5 기준 채움 (잡 {N}/{N} ok — 끝점 이완 2 (+ S0-4 E4 공유 2) · NEB no-CI → CI 2 경로 수렴 · 안장점 하나 · 구경꾼 ≤ 0.8 Å)')
    elif paused and not stop:
        s = f'{name} 잠깐 멈춤 (사용자 요청 · 다시 붙이면 이어 돈다) ({core}){bad}'
    elif stop or coll:
        s = f'{name} 멈춤 (사용자 결정) ({core}){bad}'
    else:
        s = f'{name} 진행 중 ({core}){bad}'
    tail = (' — G0 숫자 판정은 아직 (S0-5 · S0-6 · S0-7 뒤) · E4 nscf 는 G0 판정 뒤' if mode == 'S04'
            else ' — G0 ⑥ 숫자 판정은 아직 (S0-6 · S0-7 뒤 · 판독기 gate_g0)')
    return f"판정 {s}{tail}{(' · 멈춘 자리: ' + stop) if stop else ''}{(' · 잠깐 멈춘 자리: ' + paused) if (paused and not stop) else ''}"


def _gpu_samples(R):
    """gpumem.csv (러너 표본 30 초 — '시각, 메모리, 사용률, 상태' · 상태 ok 아니면 실패 표본) → (메모리 최대 · 표본 수 · 실패 표본 수 · 실패 상태 목록)."""
    mx, n, bad, kinds = None, 0, 0, []
    p = os.path.join(R, 'gpumem.csv')
    if not os.path.exists(p):
        return {'mem_used_MiB_max': None, 'samples': 0, 'failed_samples': 0, 'failed_states': []}
    for ln in open(p, encoding='utf-8', errors='replace').read().splitlines():
        t = [x.strip() for x in ln.split(',')]
        if not t or not t[0]:
            continue
        n += 1
        if len(t) >= 4 and t[3] == 'ok' and re.fullmatch(r'\d{1,6}', t[1]):
            mx = max(mx or 0, int(t[1]))
        else:
            bad += 1
            st = t[3] if len(t) >= 4 else '형식 아님'
            if st not in kinds:
                kinds.append(st[:80])
    return {'mem_used_MiB_max': mx, 'samples': n, 'failed_samples': bad, 'failed_states': kinds[:10]}


def export_s045(ctx, R, out, log=print):
    """S0-4 · S0-5 회수 묶음 — dft_meta · 계획 · 잡 기록 · 잡마다 입력 (평문) · 출력 조각 (gz · stderr 는 안 올린다 — 기계 이름이 섞일 수 있다) ·
    NEB .path · .dat · .xyz · 상 PW.out (gz) · S0-5 공유 끝점 사본 · dft_collect · 판 · 벽시계 (조각 · 쓴 GPU-h) · GPU 표본 · 멈춤 · SHA256SUMS.
    이미 있으면 Stop · dft_collect 판정 뒤에 기록이 바뀌었으면 Stop (판정한 기록만 올린다)."""
    if os.path.lexists(os.path.abspath(out)):
        raise Stop(f'{_rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    if not os.path.exists(os.path.join(R, 'dft_meta.json')):
        raise Stop('dft_meta.json 이 없다 — CHECK 에서 멈춘 런은 올릴 기록이 없다 (STOPPED.txt 를 보고 블록을 다시)')
    meta, plan = load_run_plan(ctx, R)
    recs = sorted(dft_load(ctx, meta, plan, R), key=lambda r: r['job'])
    tmp = out + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    for fn in ('dft_meta.json', 'dft_plan.json', 'plan.txt', 'software.json', 'STOPPED.txt', 'PAUSED.txt', 'run.mode', 'gpu_gate.txt',
               'cap.txt', 'segments.tsv', 'jobs.jsonl', 'gpumem.csv'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    n_out = 0
    for j in plan['jobs']:
        D = _jdir(R, j)
        if not os.path.isdir(D):
            continue
        od = os.path.join(tmp, 'jobs', j['dir'])
        os.makedirs(od, exist_ok=True)
        for fn in ('relax.in', 'relax_restart.in', 'neb.in', 'neb_ci.in', 'neb_resume.in', 'meta_relax.json', 'meta_neb_noci.json',
                   'meta_neb_ci.json', 'prep_neb_noci.json', 'prep_neb_ci.json'):
            if os.path.exists(os.path.join(D, fn)) and not os.path.exists(os.path.join(od, fn)):
                shutil.copyfile(os.path.join(D, fn), os.path.join(od, fn))
        for name, txt in _segments(D, j['out']):
            open(os.path.join(od, name + '.gz'), 'wb').write(_gz_bytes(txt.encode('utf-8')))
            n_out += 1
        if j['kind'] != 'relax':
            for ext in ('.path', '.dat', '.xyz'):
                p = os.path.join(D, j['prefix'] + ext)
                if os.path.exists(p) and not os.path.exists(os.path.join(od, j['prefix'] + ext)):
                    shutil.copyfile(p, os.path.join(od, j['prefix'] + ext))
            for rel, txt in image_outputs(D):
                q = os.path.join(od, 'images', rel.replace(os.sep, '__') + '.gz')
                os.makedirs(os.path.dirname(q), exist_ok=True)
                if not os.path.exists(q):
                    open(q, 'wb').write(_gz_bytes(txt.encode('utf-8')))
    if plan['stage'] == 'S05':
        for key, b in (meta.get('shared') or {}).items():
            d = os.path.join(R, 'shared', b['e4_job'])
            od = os.path.join(tmp, 'shared', b['e4_job'])
            os.makedirs(od, exist_ok=True)
            open(os.path.join(od, 'relax.out.gz'), 'wb').write(_gz_bytes(open(os.path.join(d, 'relax.out'), 'rb').read()))
            shutil.copyfile(os.path.join(d, 'record.json'), os.path.join(od, 'record.json'))
    state = {'mode': plan['stage'], 'records': len(recs), 'jobs': plan['n_jobs'], 'outputs': n_out, 'collect': False}
    cdir = os.path.join(R, 'dft_collect')
    if os.path.isdir(cdir):
        fn = 'e4.json' if plan['stage'] == 'S04' else 'e3_dft.json'
        body = _read_json(os.path.join(cdir, fn))
        if body.get('records_sha256') != _records_digest_dft(recs) or body.get('plan_sha256') != meta['plan_sha256']:
            raise Stop('dft_collect 판정 뒤에 잡 기록이 바뀌었다 — 판정한 기록만 올린다 (사용자 결정)')
        shutil.copytree(cdir, os.path.join(tmp, 'dft_collect'))
        state['collect'] = True
    used = dft_cost(R)
    tim = {'jobs': [{'job': r['job'], 'state': r['state'], 'n_segments': len(r['segments'] or []),
                     'wall_s': (r['result'] or {}).get('wall_s'), 'bfgs_steps': (r['result'] or {}).get('bfgs_steps'),
                     'iterations': (r['result'] or {}).get('iterations'), 'ram': (r['result'] or {}).get('ram')} for r in recs],
           'used_s': used, 'used_gpu_h': round(used / 3600.0, 3), 'gpu': _gpu_samples(R)}
    _write_json(os.path.join(tmp, 'timings.json'), tim)
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    state['verdict'] = verdict_s045(R)
    _write_json(os.path.join(tmp, 'export_state.json'), state)
    files = sorted(os.path.relpath(os.path.join(dp, fn), tmp) for dp, _, fns in os.walk(tmp) for fn in fns)
    with open(os.path.join(tmp, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(tmp, p))}  {p}\n' for p in files))
    os.rename(tmp, out)
    log(f"  내보냄 {len(files) + 1} 파일 · 잡 기록 {len(recs)}/{plan['n_jobs']} · 출력 조각 {n_out} · 회수 {state['collect']} · "
        f"쓴 GPU {tim['used_gpu_h']} h")
    return state


# ---------------------------------------------------------------- 장난감 계산기 (selftest · 시험 대역)
class _ToyLattice(Calculator):
    """장난감: 원자마다 가장 가까운 이상 자리 (8c · 4a · 4b = a/4 단위 짝수 · 홀수 격자점) 로 조화 (k) +
    도펀트 (Li · S 아닌 원자) ↔ Li 밀어냄 φ(r) = B·exp(−r/λ)·(1 − (r/r_c)²)² (r < r_c · 매끈한 끊김).
    r_c 는 셀 가장 짧은 격자 벡터의 절반보다 작아야 한다 (그래야 상이 하나뿐 — 같은 거리의 두 상이 힘을 엇갈리게 하지 않는다).
    diverge=True 면 0 번 원자에 일정한 힘만 (다른 항과 상쇄 못 함 → 끝까지 미수렴)."""
    implemented_properties = ['energy', 'free_energy', 'forces', 'stress']

    def __init__(self, k=10.0, B=5.0, lam=1.0, rc=5.0, diverge=False, **kw):
        super().__init__(**kw)
        self.k, self.B, self.lam, self.rc, self.diverge = k, B, lam, rc, diverge

    def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        a = self.atoms
        cell = a.cell.array
        if self.rc >= 0.5 * float(np.linalg.norm(cell, axis=1).min()):
            raise ValueError('장난감 r_c 가 셀 격자 벡터 절반보다 크다')
        s = (4.0 * abs(np.linalg.det(cell)) / 27.0) ** (1.0 / 3.0) / 4.0
        P = a.get_positions()
        u = P / s
        de = u - 2.0 * np.round(u / 2.0)
        do = u - (2.0 * np.round((u - 1.0) / 2.0) + 1.0)
        d = np.where(((de * de).sum(1) <= (do * do).sum(1))[:, None], de, do) * s
        if self.diverge:
            d[0] = 0.0
        E = 0.5 * self.k * float((d * d).sum())
        F = -self.k * d
        syms = a.get_chemical_symbols()
        li = np.array([i for i, x in enumerate(syms) if x == 'Li'], int)
        inv = np.linalg.inv(cell)
        shifts = np.array([[i, j, k] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], float) @ cell
        for i in [i for i, x in enumerate(syms) if x not in ('Li', 'S')]:
            if not len(li):
                break
            fr = (P[li] - P[i]) @ inv
            cand = ((fr - np.round(fr)) @ cell)[:, None, :] + shifts[None, :, :]
            rr = np.linalg.norm(cand, axis=2)
            pick = rr.argmin(axis=1)
            vec = cand[np.arange(len(li)), pick]
            r = rr[np.arange(len(li)), pick]
            w = r < self.rc
            vec, r = vec[w], r[w]
            g = (1.0 - (r / self.rc) ** 2) ** 2
            dg = -4.0 * r / self.rc ** 2 * (1.0 - (r / self.rc) ** 2)
            ex = self.B * np.exp(-r / self.lam)
            E += float((ex * g).sum())
            dphi = ex * (dg - g / self.lam)                       # dφ/dr (< 0 — 밀어냄)
            fv = (-dphi / r)[:, None] * vec
            F[li[w]] += fv
            F[i] -= fv.sum(0)
        if self.diverge:
            E -= 0.5 * float(P[0, 0])
            F[0] = np.array([0.5, 0.0, 0.0])
        self.results = {'energy': E, 'free_energy': E, 'forces': F, 'stress': np.zeros(6)}


class _ToyHop(Calculator):
    """장난감 (S0-3 NEB 시험 대역 · 매끈): 가우스 우물 −A·Σ exp(−d²/2σ²) — Li 는 8c 자리 · S 는 4a 자리 · 도펀트는 이상 자리 전부
    (8c · 4a · 4b) + 도펀트 ↔ Li 밀어냄 (_ToyLattice 와 같은 꼴 · B 2). Li 의 <100> 홉에 안장점이 하나다 — _ToyLattice 의
    '가장 가까운 자리' 조화는 자리 경계에서 힘이 끊겨 CI 가 못 선다 (그래서 NEB 시험은 이것을 쓴다 · Li 에게 빈 4b 우물을 주면
    8c → 4b → 8c 샛길이 더 낮아 봉우리 둘이 된다 — 그래서 Li 는 8c 우물만 본다).
    시험 대역 선택지 (selftest · 블록 시험의 가짜 fairchem 이 켠다 — 진짜 계산과 무관):
      mid=깊이     <100> 8c–8c 변 가운데에 우물 (σ 0.3 Å) → 곡선 가운데 골 · 봉우리 둘 ('안장점 하나 아님')
      noise=크기   가장 가까운 자리에서 ~0.5 Å 넘게 떨어진 원자에 부를 때마다 바뀌는 힘 (보존력 아님) → 끝점 이완은 되고 NEB 는 수렴 못 함
      push=(점, 힘) 그 점 1 Å 안 Li 에 일정한 힘 → 그 자리로 뛰어든 Li 의 끝점 이완이 수렴 못 함
      bump=점      Li 를 그 점에서 밀어내는 혹 (높이 3 eV · σ 1 Å · 2 Å 에서 매끈히 끊김) → 그 자리로 뛰어든 Li 가 밀려나 자리 바뀜
      slow=초      부를 때마다 쉰다 (도는 중에 끊는 시험)."""
    implemented_properties = ['energy', 'free_energy', 'forces', 'stress']

    def __init__(self, A=1.0, sig=0.6, B=2.0, lam=1.0, rc=5.0, mid=0.0, noise=0.0, push=None, bump=None, slow=0.0, **kw):
        super().__init__(**kw)
        self.A, self.sig, self.B, self.lam, self.rc = A, sig, B, lam, rc
        self.mid, self.noise, self.push, self.bump, self.slow = mid, noise, push, bump, slow
        self._key, self._rng = None, np.random.default_rng(11)

    def _setup(self, cell):
        key = np.round(cell, 9).tobytes()
        if key == self._key:
            return
        cl = S._cell(3)
        to_cart = np.linalg.inv(cl.L.astype(float)) @ cell
        self._s8c, self._s4a = cl.Li.astype(float) @ to_cart, cl.S.astype(float) @ to_cart
        self._sites = np.vstack([cl.Li, cl.S, cl.B4]).astype(float) @ to_cart
        mids = []
        if self.mid:
            for i in range(cl.n_li):
                for j in O._li_nbrs(cl, i):
                    if j > i:
                        mids.append(cl.Li[i] + cl.mic_vec(cl.Li[j] - cl.Li[i])[0][0] / 2.0)
        self._mids = np.asarray(mids, float).reshape(-1, 3) @ to_cart
        self._inv, self._key = np.linalg.inv(cell), key

    def _mic(self, d, cell):
        f = d @ self._inv
        return (f - np.round(f)) @ cell

    def calculate(self, atoms=None, properties=('energy',), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        if self.slow:
            time.sleep(self.slow)
        a = self.atoms
        cell = a.cell.array
        self._setup(cell)
        P = a.get_positions()
        syms = a.get_chemical_symbols()
        E, F = 0.0, np.zeros_like(P)
        li = np.array([i for i, x in enumerate(syms) if x == 'Li'], int)
        su = np.array([i for i, x in enumerate(syms) if x == 'S'], int)
        dop = np.array([i for i, x in enumerate(syms) if x not in ('Li', 'S')], int)
        for idx, pts, depth, sg in ((li, self._s8c, self.A, self.sig), (su, self._s4a, self.A, self.sig),
                                    (dop, self._sites, self.A, self.sig), (li, self._mids, self.mid, 0.3)):
            if depth and len(pts) and len(idx):
                d = self._mic(P[idx][:, None, :] - pts[None, :, :], cell)
                g = np.exp(-(d * d).sum(-1) / (2.0 * sg * sg))
                E -= depth * float(g.sum())
                F[idx] -= depth * (g[:, :, None] * d).sum(1) / (sg * sg)
        shifts = np.array([[i, j, k] for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1)], float) @ cell
        for i in [i for i, x in enumerate(syms) if x not in ('Li', 'S')]:
            fr = (P[li] - P[i]) @ self._inv
            cand = ((fr - np.round(fr)) @ cell)[:, None, :] + shifts[None, :, :]
            rr = np.linalg.norm(cand, axis=2)
            pick = rr.argmin(axis=1)
            vec, r = cand[np.arange(len(li)), pick], rr[np.arange(len(li)), pick]
            w = r < self.rc
            vec, r = vec[w], r[w]
            g = (1.0 - (r / self.rc) ** 2) ** 2
            dg = -4.0 * r / self.rc ** 2 * (1.0 - (r / self.rc) ** 2)
            ex = self.B * np.exp(-r / self.lam)
            E += float((ex * g).sum())
            fv = (-(ex * (dg - g / self.lam)) / r)[:, None] * vec
            F[li[w]] += fv
            F[i] -= fv.sum(0)
        if self.noise:
            d = self._mic(P[:, None, :] - self._sites[None, :, :], cell)
            dmin = np.sqrt((d * d).sum(-1).min(1))
            F += self.noise * (1.0 - np.exp(-(dmin / 0.5) ** 4))[:, None] * self._rng.normal(size=F.shape)
        if self.push is not None:
            pt, fv = np.asarray(self.push[0], float), np.asarray(self.push[1], float)
            for i in li:
                if float(np.linalg.norm(self._mic(P[i] - pt, cell))) < 1.0:
                    F[i] += fv
        if self.bump is not None:
            pt, H, sb, rcb = np.asarray(self.bump, float), 3.0, 1.0, 2.0
            for i in li:
                d = self._mic(P[i] - pt, cell)
                r = float(np.linalg.norm(d))
                if 1e-12 < r < rcb:
                    g, c = math.exp(-r * r / (2.0 * sb * sb)), (1.0 - (r / rcb) ** 2) ** 2
                    E += H * g * c
                    F[i] -= H * g * (-r / (sb * sb) * c - 4.0 * r / rcb ** 2 * (1.0 - (r / rcb) ** 2)) * d / r
        self.results = {'energy': E, 'free_energy': E, 'forces': F, 'stress': np.zeros(6)}


# ---------------------------------------------------------------- CLI
def _shard(text):
    mm = re.fullmatch(r'(\d+)/(\d+)', text or '')
    if not mm or int(mm.group(2)) < 1 or int(mm.group(1)) >= int(mm.group(2)):
        raise Stop(f'--shard 는 i/n (0 ≤ i < n) ({text!r})')
    return int(mm.group(1)), int(mm.group(2))


def main(argv=None):
    ap = argparse.ArgumentParser(description='Li₂S 양극 도핑 0 단계 — kgy S0-1 · S0-2 · S0-3 · S0-4 · S0-5 구동기')
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('plan', 'check', 'init', 'uma', 'picks', 'qe-check', 'qe-collect', 'status', 'export', 'fix-tail',
                 'neb-plan', 'neb-init', 'neb', 'neb-collect', 'dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name not in ('plan', 'check', 'neb-plan', 'dft-plan'):
            p.add_argument('--run', required=True)
        if name in ('dft-plan', 'dft-init'):
            p.add_argument('--stage', required=True, choices=list(DFT_STAGES))
            p.add_argument('--src', required=True)
            p.add_argument('--src-sums', required=True)
            for opt in ('--s03', '--s03-sums', '--plan4', '--s04-run'):
                p.add_argument(opt)
        if name.startswith('dft-') and name != 'dft-cost':
            p.add_argument('--expect-plan')
        if name == 'dft-check':
            p.add_argument('--job', required=True)
            p.add_argument('--early', action='store_true')
        if name in ('uma', 'neb'):
            p.add_argument('--shard', required=True)
        if name in ('uma', 'picks', 'check', 'neb'):
            p.add_argument('--device', default='cuda', choices=['cuda'])
        if name.startswith('neb'):
            p.add_argument('--src', required=True)
            p.add_argument('--src-sums', required=True)
        if name in ('neb-plan', 'neb-init'):
            p.add_argument('--expect-plan')
        if name == 'check':
            p.add_argument('--qe-out')
            p.add_argument('--neb-out')
            p.add_argument('--uma-load', action='store_true')
            p.add_argument('--write-sw')
        if name == 'qe-check':
            p.add_argument('--role', required=True, choices=list(S.G0_FORWARD_ROLES))
        if name == 'status':
            p.add_argument('--write-verdict', action='store_true')
        if name == 'export':
            p.add_argument('--out', required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    if not a.cmd:
        ap.print_help()
        return 2
    try:
        ctx = load_context(a.expect_seal)
        R = os.path.abspath(a.run) if getattr(a, 'run', None) else None
        if a.cmd == 'plan':
            plan = family_plan(ctx)
            n = sum(len(v) for v in plan.values())
            print(f"묶음 다섯 — 이완 {n} 배치 (" + ' · '.join(f'{f} {len(plan[f])}' for f in FAMILY_ORDER)
                  + f') + 풀어낸 상태 {REL_TOTAL} · UMA 앞방향 11 단일점 · QE scf 11 (봉인 {ctx["seal"][:12]}…)')
            return 0
        if a.cmd == 'check':
            sw = {'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16}
            sw.update(check_versions(ctx))
            print(f"  봉인 {ctx['seal'][:12]}… 통과 · fairchem-core {sw['fairchem']} · ase {sw['ase']} (= 봉인)")
            if a.qe_out:
                p = parse_qe_scf(open(a.qe_out, encoding='utf-8', errors='replace').read())
                if p['version'] != ctx['sw']['qe']:
                    raise Stop(f"pw.x 머리 판 {p['version']!r} ≠ 봉인 {ctx['sw']['qe']}")
                sw['qe'] = p['version']
                print(f"  pw.x 머리 Program PWSCF v.{p['version']} (= 봉인)")
            if a.neb_out:
                nv = parse_neb_out(open(a.neb_out, encoding='utf-8', errors='replace').read())['version']
                if nv != ctx['sw']['qe']:
                    raise Stop(f"neb.x 머리 판 {nv!r} ≠ 봉인 {ctx['sw']['qe']}")
                sw['neb'] = nv
                print(f"  neb.x 머리 Program NEB v.{nv} (= 봉인)")
            if a.uma_load:
                calc, info = load_calc_checked(ctx, a.device)
                at, _ = build(ctx, 'undoped', (), ())
                at.calc = calc
                e = float(at.get_potential_energy())
                F = np.asarray(at.get_forces())
                if not math.isfinite(e) or not np.isfinite(F).all():
                    raise Stop('UMA 단일점이 유한하지 않다')
                sw.update(info)
                print(f"  UMA 올림 · 체크포인트 = 봉인 해시 ({ctx['ck_sha'][:12]}…) · 경로 ~/{info['checkpoint_rel_home']}"
                      f" (봉인 경로와 {'같음' if info['checkpoint_matches_sealed_path'] else '다름 — 해시는 같다'}) · 단일점 1 번 유한")
            if a.write_sw:
                _write_json(a.write_sw, sw)
            return 0
        if a.cmd == 'init':
            os.makedirs(R, exist_ok=True)
            st = init_run(ctx, R)
            print(f"  실행 폴더 {_rel(R)} — {'처음' if st == 'new' else '이어서 (같은 봉인 · 계획)'}")
            return 0
        if a.cmd == 'uma':
            i, n = _shard(a.shard)
            require_run(ctx, R)
            mine, todo, own = uma_todo(ctx, R, i, n)
            print(f'[{i}/{n}] 맡은 배치 {len(mine)} · 이미 기록 {len(mine) - len(todo)} · 남은 {len(todo)}', flush=True)
            if todo:
                calc, info = load_calc_checked(ctx, a.device)
                run_uma(ctx, R, calc, i, n, todo, own, log=lambda s: print(s, flush=True))
            print(f'[{i}/{n}] 끝', flush=True)
            return 0
        if a.cmd == 'fix-tail':
            fix_tail(R)
            return 0
        if a.cmd in ('dft-plan', 'dft-init'):
            ds = dft_settings(ctx)
            src = load_src_e4(ctx, a.src, a.src_sums)
            if a.stage == 'S04':
                plan = dft_plan_s04(ctx, ds, src)
            else:
                if not (a.s03 and a.s03_sums and a.plan4):
                    raise Stop('S0-5 는 --s03 · --s03-sums · --plan4 (S0-4 계획 해시) 가 있어야 한다')
                plan = dft_plan_s05(ctx, ds, src, load_s03_raw(ctx, src, a.s03, a.s03_sums), a.plan4)
            check_dft_expect(plan, a.expect_plan)
            shared = bind_s04(ctx, plan, a.s04_run) if (a.stage == 'S05' and a.s04_run) else None
            if a.cmd == 'dft-plan':
                print('  ' + dft_plan_line(plan))
                if shared:
                    print('  공유 끝점 (S0-4 E4 이완 · ok · 출력 지문 = 기록) — ' + ' · '.join(f"{k} ← {v['e4_job']}" for k, v in shared.items()))
                print(f'  PLAN_SHA={_plan_sha(plan)}')
                return 0
            os.makedirs(R, exist_ok=True)
            s0 = dft_init(ctx, plan, R, shared)
            print(f"  실행 폴더 {_rel(R)} — {'처음' if s0 == 'new' else '이어서 (같은 봉인 · 원자료 · 계획)'} · {plan['stage']} 잡 {plan['n_jobs']}")
            return 0
        if a.cmd == 'dft-cost':
            print(f'USED_S={dft_cost(R)}')
            return 0
        if a.cmd in ('dft-next', 'dft-check', 'dft-collect'):
            meta, plan = load_run_plan(ctx, R, a.expect_plan)
            if a.cmd == 'dft-next':
                nx = dft_next(ctx, meta, plan, R, log=lambda s: print(s, file=sys.stderr, flush=True))
                print(''.join(f"{k}={str(v).replace(chr(10), ' ')}\n" for k, v in nx.items()), end='')
                return 0
            if a.cmd == 'dft-check':
                job = _job(plan, a.job)
                if a.early:
                    code, msg = early_sp(job, R)
                    print(f'  {a.job}: {msg}')
                    return code
                if any(r['job'] == a.job for r in dft_load(ctx, meta, plan, R)):
                    print(f'  {a.job}: 이미 기록됨')
                    return 0
                code, msg = finalize_job(ctx, meta, plan, R, job)
                if code != 0:
                    print(f'  {a.job}: {msg}')
                return code
            dft_collect(ctx, meta, plan, R)
            return 0
        if a.cmd in ('neb-plan', 'neb-init', 'neb', 'neb-collect'):
            st = neb_settings(ctx)
            src = load_src(ctx, a.src, a.src_sums)
            plan = neb_plan(ctx, st, src)
            if a.cmd in ('neb-plan', 'neb-init'):
                check_expect_plan(plan, a.expect_plan)
            if a.cmd == 'neb-plan':
                print('  ' + plan_line(plan, st))
                return 0
            if a.cmd == 'neb-init':
                os.makedirs(R, exist_ok=True)
                s0 = neb_init(ctx, st, plan, R)
                print(f"  실행 폴더 {_rel(R)} — {'처음' if s0 == 'new' else '이어서 (같은 봉인 · 원자료 · 계획)'} · 경로 {plan['n_paths']}")
                return 0
            meta = require_neb_run(ctx, st, plan, R)
            if a.cmd == 'neb-collect':
                neb_collect(ctx, st, src, plan, meta, R)
                return 0
            i, n = _shard(a.shard)
            mine, todo, own = neb_todo(ctx, R, meta, plan, i, n)
            print(f'[{i}/{n}] 맡은 경로 {len(mine)} · 이미 기록 {len(mine) - len(todo)} · 남은 {len(todo)}', flush=True)
            cur = _Cur(R, i, n)
            nf = 0
            if todo:
                calc, info = load_calc_checked(ctx, a.device)
                try:
                    nf = run_neb(ctx, st, src, meta, plan, R, calc, i, n, todo, own, cur, log=lambda s: print(s, flush=True))
                except Stop:
                    cur.set(stage='멈춤')
                    raise
            cur.set(path='—', stage='끝', step='', fmax='')
            print(f'[{i}/{n}] 끝' + (f' — 이번에 failed {nf} (적고 넘어감 · 회수 C 에서 멈춘다)' if nf else ''), flush=True)
            return 0
        if a.cmd in ('picks', 'qe-check', 'qe-collect'):
            require_run(ctx, R)
        if a.cmd == 'picks':
            do_picks(ctx, R, lambda: load_calc_checked(ctx, a.device), log=lambda s: print(s, flush=True))
            return 0
        if a.cmd == 'qe-check':
            code, info = qe_check_role(ctx, R, a.role)
            print(f"  {a.role}: {'끝' if code == 0 else ('없음/덜 끝남' if code == 3 else '나쁨')}"
                  + (f" — {info.get('why')}" if code else f" · 수렴 {info['parsed']['n_iter_conv']} 반복 · 벽시계 {info['parsed']['wall_s']} s"))
            return code
        if a.cmd == 'qe-collect':
            qe_collect(ctx, R)
            return 0
        if a.cmd == 'status':
            line = verdict(R)
            print(line)
            if a.write_verdict:
                with open(os.path.join(R, 'verdict.txt'), 'w', encoding='utf-8') as fh:
                    fh.write(line + '\n')
            return 0
        if a.cmd == 'export':
            if is_s045_run(R):
                export_s045(ctx, R, os.path.abspath(a.out))
            elif is_s03_run(R):
                export_s03(ctx, R, os.path.abspath(a.out))
            else:
                export_run(ctx, R, os.path.abspath(a.out))
            return 0
    except Stop as e:
        print(f'⛔ {e}', flush=True)
        return 2
    return 2


# ---------------------------------------------------------------- selftest
def _fake_qe_out(scf_in, *, energy_Ry=-2500.123456, converged=True, gpu=True, version='7.4.1', job_done=True,
                 extra_blocks=True, shift=None, n_bang=1, forces=None, wall='1h 2m 3.40s', drop_force=False,
                 axes_shift=False, rename_first=None):
    """QE 7.4.1 scf 출력 꼴 (실제 출력 줄 모양 — db/raw 의 GPU scf.out 에서 옮김) · 선택지로 나쁜 출력을 만든다."""
    inp = parse_scf_in(scf_in)
    cell = np.asarray(inp['cell'], float)
    alat = float(np.linalg.norm(cell[0])) / S.BOHR_TO_A
    nat = inp['nat']
    pos = np.asarray(inp['positions'], float)
    if shift is not None:
        pos = pos.copy()
        pos[shift] += 0.01
    types = {s: k + 1 for k, s in enumerate(sorted(set(inp['symbols'])))}
    L = ['', f'     Program PWSCF v.{version} starts on 16Dec2026 at 10: 0: 0 ', '',
         '     This program is part of the open-source Quantum ESPRESSO suite', '',
         '     bravais-lattice index     =            0', f'     lattice parameter (alat)  = {alat:12.4f}  a.u.',
         f'     number of atoms/cell      = {nat:12d}', '     kinetic-energy cutoff     =      60.0000  Ry', '']
    if gpu:
        L += ['     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank', '']
    L += [f'     celldm(1)={alat:11.6f}  celldm(2)=   0.000000  celldm(3)=   0.000000', '',
          '     crystal axes: (cart. coord. in units of alat)']
    for i in range(3):
        v = cell[i] / (alat * S.BOHR_TO_A)
        if axes_shift and i == 0:
            v = v + np.array([0.001, 0.0, 0.0])
        L.append(f'               a({i + 1}) = ( {v[0]:10.6f} {v[1]:10.6f} {v[2]:10.6f} )  ')
    L += ['', '     reciprocal axes: (cart. coord. in units 2 pi/alat)',
          '               b(1) = (  1.000000 -0.577350  0.000000 )  ', '   Cartesian axes', '',
          '     site n.     atom                  positions (alat units)']
    for i, (s, p) in enumerate(zip(inp['symbols'], pos)):
        s = rename_first if (rename_first and i == 0) else s
        t = p / (alat * S.BOHR_TO_A)
        L.append(f'     {i + 1:5d}           {s:2s}  tau({i + 1:4d}) = ( {t[0]:11.7f}  {t[1]:11.7f}  {t[2]:11.7f}  )')
    L += ['', '     number of k points=    14  gaussian smearing, width (Ry)=  0.0050', '',
          '     Estimated max dynamical RAM per process >       6.10 GB', '']
    for it in range(1, 13):
        L += [f'     iteration #{it:3d}     ecut=    60.00 Ry     beta= 0.30', '',
              f'     total energy              = {energy_Ry + 0.1 / it:17.8f} Ry',
              f'     estimated scf accuracy    < {0.1 / it ** 3:17.8f} Ry', '']
    if converged:
        L += ['     End of self-consistent calculation', '', '     the Fermi energy is     2.0000 ev', '']
        for _ in range(n_bang):
            L += [f'!    total energy              = {energy_Ry:17.8f} Ry', '     estimated scf accuracy    <          8.0E-09 Ry']
        L += ['', '     convergence has been achieved in  12 iterations', '',
              '     Forces acting on atoms (cartesian axes, Ry/au):', '']
        Fv = np.asarray(forces, float) if forces is not None else np.full((nat, 3), 0.001)
        rows = range(nat - 1) if drop_force else range(nat)
        for i in rows:
            L.append(f'     atom {i + 1:4d} type {types[inp["symbols"][i]]:2d}   force = {Fv[i][0]:14.8f}{Fv[i][1]:14.8f}{Fv[i][2]:14.8f}')
        if extra_blocks:
            L += ['     The non-local contrib.  to forces']
            for i in range(nat):
                L.append(f'     atom {i + 1:4d} type {types[inp["symbols"][i]]:2d}   force = {0.5:14.8f}{-0.5:14.8f}{0.25:14.8f}')
        L += ['', '     Total force =     0.010000     Total SCF correction =     0.000010', '',
              '     Computing stress (Cartesian axis) and pressure', '',
              '          total   stress  (Ry/bohr**3)                   (kbar)     P=       -1.23', '']
    else:
        L += ['     convergence NOT achieved after 200 iterations: stopping', '']
    L += [f'     PWSCF        :  {wall} CPU  {wall} WALL', '']
    if job_done:
        L += ['=------------------------------------------------------------------------------=', '   JOB DONE.',
              '=------------------------------------------------------------------------------=']
    return '\n'.join(L) + '\n'


def _fake_modules(pt_files, calc_factory, record):
    """가짜 huggingface_hub · fairchem (fairchem 이 hf_hub_download 로 체크포인트를 여는 꼴)."""
    import types
    hh = types.ModuleType('huggingface_hub')
    fd = types.ModuleType('huggingface_hub.file_download')

    def hf_hub_download(repo_id=None, filename=None, subfolder=None, **kw):
        return pt_files[filename]
    hh.hf_hub_download = hf_hub_download
    fd.hf_hub_download = hf_hub_download
    hh.file_download = fd
    fc = types.ModuleType('fairchem')
    core = types.ModuleType('fairchem.core')

    class _PM:
        @staticmethod
        def get_predict_unit(name, device=None, **kw):
            import huggingface_hub as h
            record.append((name, device))
            for fn in pt_files:
                h.hf_hub_download(repo_id='facebook/UMA', filename=fn, subfolder='checkpoints')
            return object()
    core.pretrained_mlip = _PM()
    core.FAIRChemCalculator = lambda predictor, task_name=None: calc_factory(task_name)
    fc.core = core
    return {'huggingface_hub': hh, 'huggingface_hub.file_download': fd, 'fairchem': fc, 'fairchem.core': core}


FAKE_CSTAR = {'CuI': '8c+4a+1V|n3|X00|V28', 'Zr8c': '8c+3V|n3|X-|V28.30.37', 'Zr4b': '4b+4V|n3|X-|V00.01.31.37'}


def resum(d):
    """시험 대역 — 폴더의 SHA256SUMS 를 다시 쓰고 그 sha256 (블록 지문 꼴) 을 돌려준다."""
    files = sorted(os.path.relpath(os.path.join(dp, fn), d) for dp, _, fns in os.walk(d) for fn in fns if fn != 'SHA256SUMS')
    with open(os.path.join(d, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(d, p))}  {p}\n' for p in files))
    return S._sha256_file(os.path.join(d, 'SHA256SUMS'))


def _fake_s0_src(ctx, out, calc, *, zr_lower='4b', cstar=None):
    """시험 대역 — S0 원자료 (회수 묶음 꼴 · load_src 가 읽는 파일만) 를 장난감 계산기로 만든다 → SHA256SUMS 의 sha256.
    C* = 12-16 kgy 와 같은 배치 이름 (기하만 — 값은 장난감) · 풀어낸 상태 = far_site 로 이완 · 승자 = e2_record ·
    앞방향 행 6 = forward_row (장난감 단일점) · qe_collect = 장난감 단일점 − 1000 eV (Zr 두 상태 중 zr_lower 를 0.5 eV 낮게)."""
    if zr_lower not in ('8c', '4b'):
        raise ValueError('zr_lower 는 8c · 4b')
    cstar = dict(FAKE_CSTAR, **(cstar or {}))
    os.makedirs(os.path.join(out, 'picks', 'forward'))
    os.makedirs(os.path.join(out, 'collect'))
    rows, e2f, fams = {}, {}, {}
    for f in VAC_FAMILIES:
        x, v = orbit_xv(f, cstar[f])
        c = relax_one(ctx, calc, f, cstar[f], x, v, 'enum', 'fake')
        rel = []
        for w in v:
            fs = O.far_site(family_obj(f), x, v, w, a_conv=ctx['a_uma'])
            info = {k: fs[k] for k in ('site', 'is_self', 'd_min_A', 'd_sum_A', 'n_tied_maxmin', 'n_tied_after_sum')}
            if fs['is_self']:
                rel.append(reuse_record(ctx, c, f, fs, info))
            else:
                rel.append(relax_one(ctx, calc, f, fs['released_orbit'], x, tuple(sorted(fs['released']['V'])), 'released', 'fake',
                                     extra={'w': int(w), 'cstar_orbit': c['orbit_id'], 'far_site': info, 'reused_cstar': False}))
        e = S.e2_record(c['energy'], [{'w': r['w'], 'orbit_id': r['orbit_id'], 'energy': r['energy']} for r in rel], FAMILIES[f]['k_v'])
        win = e['released_winner']
        rows[f + '_cstar'] = forward_row(ctx, calc, f + '_cstar', f, 'cstar', c)
        rows[f + '_released'] = forward_row(ctx, calc, f + '_released', f, 'released', next(r for r in rel if r['w'] == win['w']))
        e2f[f] = {'E2': e['E2'], 'released_winner': win, 'n_excluded': e.get('n_excluded', 0), 'excluded': e.get('excluded', []),
                  'search_incomplete': '검색 불완전' in (e['E2'].get('flags') or []), 'cstar_orbit': c['orbit_id'],
                  'released': [{'w': r['w'], 'orbit_id': r['orbit_id'], 'state': r['state'], 'energy': r['energy']} for r in rel]}
        fams[f] = {'n_configs': EXPECTED_N[f], 'complete': True, 'fake': True}
    ix = []
    for role, row in rows.items():
        fj = os.path.join(out, 'picks', 'forward', role + '.json')
        _write_json(fj, row)
        ix.append({'role': role, 'geometry_hash': row['geometry_hash'], 'forward_json_sha256': S._sha256_file(fj)})
    _write_json(os.path.join(out, 'picks', 'picks.json'), {
        'schema': 'li2s_s0_picks/v1', 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'families': fams,
        'cstar': {f: cstar[f] for f in VAC_FAMILIES}, 'second': {}, 'uma_checkpoint': {'checkpoint_sha256': ctx['ck_sha']}})
    _write_json(os.path.join(out, 'picks', 'e2.json'), {'schema': 'li2s_s0_e2/v1', 'manifest_sha256': ctx['seal'], 'families': e2f})
    _write_json(os.path.join(out, 'picks', 'index.json'), {'schema': 'li2s_s0_index/v1', 'manifest_sha256': ctx['seal'], 'roles': ix})
    u = {r: rows[r]['uma']['energy_sp_eV'] - 1000.0 for r in SRC_QE_ROLES}
    lo, hi = min(u['Zr8c_cstar'], u['Zr4b_cstar']) - 0.5, max(u['Zr8c_cstar'], u['Zr4b_cstar'])
    u['Zr8c_cstar'], u['Zr4b_cstar'] = (lo, hi) if zr_lower == '8c' else (hi, lo)
    _write_json(os.path.join(out, 'collect', 'qe_collect.json'), {
        'schema': 'li2s_s0_qe_collect/v1', 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16,
        'roles': {r: {'role': r, 'energy_Ry': u[r] / RY_EV, 'energy_eV': u[r], 'geometry_hash': rows[r]['geometry_hash'],
                      'scf_out_sha256': '0' * 64} for r in SRC_QE_ROLES}})
    _write_json(os.path.join(out, 'run_meta.json'), dict(_run_meta(ctx)[1], created='2026-12-16T00:00:00'))
    _write_json(os.path.join(out, 'software.json'), {'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'fairchem': ctx['sw']['fairchem'],
                                                    'ase': ctx['sw']['ase'], 'qe': ctx['sw']['qe'], 'checkpoint_sha256': ctx['ck_sha']})
    _write_json(os.path.join(out, 'export_state.json'), {
        'records_enum': sum(EXPECTED_N.values()), 'records_released': REL_TOTAL, 'picks': True, 'qe_outputs': 11, 'collect': True,
        'verdict': '판정 S0-1 기준 채움 (시험 대역) · S0-2 기준 채움 (시험 대역) — G0 숫자 판정은 아직 (S0-4 · S0-5 뒤)'})
    return resum(out)


def _selftest():
    res = [0, 0]
    t_start = time.time()

    def chk(c, msg):
        res[0] += 1
        res[1] += bool(c)
        print(('  ✓ ' if c else '  ✗ ') + msg, flush=True)

    def stops(fn, needle=None):
        try:
            fn()
        except Stop as e:
            return needle is None or needle in str(e)
        except Exception as e:  # Stop 이 아닌 예외 = 기대한 멈춤이 아니다 (시험 실패로 세고 이어 간다)
            print(f'    (Stop 아닌 예외 {type(e).__name__}: {str(e)[:120]})', flush=True)
            return False
        return False

    tmp = tempfile.mkdtemp(prefix='li2s_s0_st_')
    keep_mods = {k: sys.modules.get(k) for k in ('huggingface_hub', 'huggingface_hub.file_download', 'fairchem', 'fairchem.core', 'torch')}
    keep_env = os.environ.get('HF_HUB_OFFLINE')
    try:
        m0 = S._load(os.path.join(ROOT, MANIFEST_REL))
        seal = m0['seal']['sha256']
        # ① 봉인
        ctx = load_context(seal)
        chk(ctx['seal'] == seal and ctx['local_mode'] == 'union' and ctx['fmax'] == 0.05 and ctx['steps'] == 1500,
            '① 봉인 매니페스트 통과 · D07 local = union · FIRE fmax 0.05 · 1500 걸음')
        mu = copy.deepcopy(m0)
        mu.pop('seal')
        pu = os.path.join(tmp, 'm_unsealed.json')
        _write_json(pu, mu)
        chk(stops(lambda: load_context(seal, manifest_path=pu), '봉인 안 된'), '① 음성: 봉인 없는 매니페스트 거부')
        mt = copy.deepcopy(m0)
        mt['uma_relax']['steps'] = 1499
        pt = os.path.join(tmp, 'm_tamper.json')
        _write_json(pt, mt)
        chk(stops(lambda: load_context(seal, manifest_path=pt), '봉인 검증 실패'), '① 음성: 봉인 뒤 고친 매니페스트 거부 (해시)')
        chk(stops(lambda: load_context('0' * 64), '기대한 봉인'), '① 음성: 블록이 기대한 봉인과 다르면 거부')
        chk(stops(lambda: load_context('abc'), '64 자리'), '① 음성: 봉인 형식 (64 자리 16진) 거부')
        # ② 계획
        plan = family_plan(ctx)
        chk({f: len(plan[f]) for f in FAMILY_ORDER} == EXPECTED_N and REL_TOTAL == 8, '② 계획: 1 · 1 · 105 · 1248 · 846 · 풀어낸 8')
        m2 = copy.deepcopy(ctx['m'])
        next(r for r in m2['enumeration']['roster'] if r.get('group') == 'ref' and r.get('element') == 'Zr' and r.get('site') == '4b')['n_searched'] = 845
        chk(stops(lambda: family_plan(dict(ctx, m=m2)), 'n_searched'), '② 음성: roster n_searched 가 열거 계획과 다르면 멈춤')
        # ③ 만들기 · 조성
        ok3 = True
        for f in FAMILY_ORDER:
            x, v = orbit_xv(f, expected_orbits(f)[0])
            at, smap = build(ctx, f, x, v)
            ok3 &= composition(at.get_chemical_symbols()) == S.G0_ROLE_COMPOSITION[FAMILIES[f]['comp_role']]
            ok3 &= np.allclose(at.cell.array, ctx['cell_A'])
        chk(ok3, '③ 묶음 다섯 첫 배치 — 조성 = G0 역할 조성 · 셀 = 봉인 host.uma 3×3×3')
        chk(stops(lambda: orbit_xv('Zr4b', '4b+4V|n3|X-|V00.01.03.47'), 'orbit_id'), '③ 음성: 문법 밖 (먼 공공) 배치 이름 거부')
        # ④ 판
        vf_ok = {'fairchem-core': ctx['sw']['fairchem'], 'ase': ctx['sw']['ase']}.__getitem__
        chk(check_versions(ctx, vf_ok) == {'fairchem': ctx['sw']['fairchem'], 'ase': ctx['sw']['ase']}, '④ 판 = 봉인 (fairchem-core · ase)')
        vf_bad = {'fairchem-core': '2.19.0', 'ase': ctx['sw']['ase']}.__getitem__
        chk(stops(lambda: check_versions(ctx, vf_bad), '2.19.0'), '④ 음성: fairchem 판이 봉인과 다르면 거부')

        def vf_missing(d):
            raise LookupError(d)
        chk(stops(lambda: check_versions(ctx, vf_missing), '판을 못 읽었다'), '④ 음성: 판을 못 읽으면 거부')
        # ⑤ 체크포인트
        ptf = os.path.join(tmp, 'uma-s-1p1.pt')
        open(ptf, 'wb').write(b'fake checkpoint for li2s stage0 selftest')
        yml = os.path.join(tmp, 'iso_atom_elem_refs.yaml')
        open(yml, 'w').write('x: 1\n')
        ctx_f = dict(ctx, ck_sha=S._sha256_file(ptf))
        calls = []
        sys.modules.update(_fake_modules({'uma-s-1p1.pt': ptf, 'iso_atom_elem_refs.yaml': yml}, lambda t: _ToyLattice(), calls))
        os.environ['HF_HUB_OFFLINE'] = '1'
        calc, info = load_calc_checked(ctx_f, 'cpu', vf_ok)
        chk(isinstance(calc, _ToyLattice) and calls and info['checkpoint_sha256'] == ctx_f['ck_sha'],
            '⑤ 체크포인트: fairchem 이 연 .pt 하나 · 해시 = 봉인 → 계산기')
        sys.modules.update(_fake_modules({'uma-s-1p1.pt': ptf, 'iso_atom_elem_refs.yaml': yml}, lambda t: _ToyLattice(), calls))
        chk(stops(lambda: load_calc_checked(ctx, 'cpu', vf_ok), '해시가 봉인과 다르다'), '⑤ 음성: 연 체크포인트 해시가 봉인과 다르면 거부')
        os.environ.pop('HF_HUB_OFFLINE')
        sys.modules.update(_fake_modules({'uma-s-1p1.pt': ptf}, lambda t: _ToyLattice(), calls))
        chk(stops(lambda: load_calc_checked(ctx_f, 'cpu', vf_ok), 'HF_HUB_OFFLINE'), '⑤ 음성: HF_HUB_OFFLINE=1 이 아니면 거부')
        os.environ['HF_HUB_OFFLINE'] = '1'

        class _NoCuda:   # torch 대역 — CUDA 가 안 보이는 기계
            class cuda:
                @staticmethod
                def is_available():
                    return False
        sys.modules['torch'] = _NoCuda
        chk(stops(lambda: load_calc_checked(ctx_f, 'cuda', vf_ok), 'CUDA'), '⑤ 음성: CUDA 가 안 보이면 (torch) UMA 를 CPU 로 돌리지 않는다')
        pt2 = os.path.join(tmp, 'other.pt')
        open(pt2, 'wb').write(b'other')
        sys.modules.update(_fake_modules({'uma-s-1p1.pt': ptf, 'other.pt': pt2}, lambda t: _ToyLattice(), calls))
        chk(stops(lambda: load_calc_checked(ctx_f, 'cpu', vf_ok), '하나로 못 잡았다'), '⑤ 음성: .pt 를 둘 열면 거부')
        sys.modules.update(_fake_modules({'iso_atom_elem_refs.yaml': yml}, lambda t: _ToyLattice(), calls))
        chk(stops(lambda: load_calc_checked(ctx_f, 'cpu', vf_ok), '하나로 못 잡았다'), '⑤ 음성: .pt 를 안 열면 (다른 길) 거부')
        # ⑥ 이완 · 기록 · 이어 돌기
        R = os.path.join(tmp, 'run')
        os.makedirs(R)
        chk(init_run(ctx, R) == 'new' and init_run(ctx, R) == 'exists', '⑥ init — 처음 · 같은 봉인이면 이어서')
        mrm = _read_json(os.path.join(R, 'run_meta.json'))
        mrm['uma_relax']['steps'] = 10
        R_bad = os.path.join(tmp, 'run_bad')
        os.makedirs(R_bad)
        _write_json(os.path.join(R_bad, 'run_meta.json'), mrm)
        chk(stops(lambda: init_run(ctx, R_bad), '섞지 않는다'), '⑥ 음성: run_meta 설정이 다르면 이어 돌지 않는다')
        toy = _ToyLattice()
        small = {('undoped', 'undoped'), ('Se', expected_orbits('Se')[0])} | {('CuI', o) for o in expected_orbits('CuI')[:3]}
        mine, todo, own = uma_todo(ctx, R, 0, 1, only=small)
        h0, h1 = uma_todo(ctx, R, 0, 2, only=small)[0], uma_todo(ctx, R, 1, 2, only=small)[0]
        chk(len(h0) == 3 and len(h1) == 2 and not set(h0) & set(h1) and set(h0) | set(h1) == small,
            '⑥ 조각 0/2 · 1/2 — 겹치지 않고 합치면 전부 (3 + 2)')
        n_done = run_uma(ctx, R, toy, 0, 1, todo, own, log=lambda s: None)
        recs = load_enum(ctx, R)
        chk(n_done == 5 and len(recs) == 5 and all(r['state'] == 'ok' and r['converged'] for r in recs),
            '⑥ 장난감 이완 5 (무도핑 · Se · CuI 3) — 수렴 · ok · 기록 5 줄')
        _, todo2, _ = uma_todo(ctx, R, 0, 1, only=small)
        chk(todo2 == [], '⑥ 이어 돌기: 같은 봉인 기록은 건너뜀 (남은 0)')
        r_other = dict(recs[0], manifest_sha256='f' * 64)
        po = os.path.join(R, 'uma', 'enum.s1of2.jsonl')
        open(po, 'w').write(json.dumps(r_other, ensure_ascii=False) + '\n')
        chk(stops(lambda: load_enum(ctx, R), '다른 봉인'), '⑥ 음성: 다른 봉인 기록이 섞이면 멈춤')
        open(po, 'w').write(json.dumps(recs[1], ensure_ascii=False)[:200])
        chk(stops(lambda: load_enum(ctx, R), '잘렸다'), '⑥ 음성: 잘린 마지막 줄 → 멈춤')
        chk(len(load_enum(ctx, R, own=own)) == 5, '⑥ 다른 조각이 쓰는 중인 마지막 줄은 그 조각 파일에서만 건너뜀')
        os.unlink(po)
        with open(own, 'a') as fh:
            fh.write(json.dumps(recs[3], ensure_ascii=False)[:300])
        chk(stops(lambda: load_enum(ctx, R, own=own), '잘렸다'), '⑥ 음성: 자기 조각 파일의 잘린 줄은 건너뛰지 않는다 (멈춤 — 그 뒤에 덧붙이지 않는다)')
        open(os.path.join(R, 'runner.pid'), 'w').write(str(os.getpid()))
        chk(stops(lambda: fix_tail(R, log=lambda s: None), '살아 있다'), '⑥ 음성: 러너가 살아 있으면 잘린 줄을 안 옮긴다')
        os.unlink(os.path.join(R, 'runner.pid'))
        mv = fix_tail(R, log=lambda s: None)
        chk(mv == [(os.path.basename(own), 300)] and len(load_enum(ctx, R)) == 5 and os.path.getsize(own + '.torn') == 301
            and fix_tail(R, log=lambda s: None) == [],
            '⑥ fix-tail: 잘린 꼬리를 .torn 으로 옮기고 기록 5 줄은 그대로 · 다시 부르면 옮길 것 없음')
        chk(stops(lambda: require_run(ctx, os.path.join(tmp, 'no_run')), 'init 먼저'), '⑥ 음성: init 안 된 폴더에서 조각을 안 돌린다')
        chk(stops(lambda: require_run(ctx, R_bad), '섞지 않는다'), '⑥ 음성: run_meta 설정이 다른 폴더에서 조각 · 회수를 안 돌린다 (require_run)')
        bad_c = dict(recs[2], symbols=['S'] + recs[2]['symbols'][1:])
        chk(stops(lambda: validate_record(ctx, bad_c, 't'), '조성'), '⑥ 음성: 조성이 묶음과 다른 기록 거부')
        bad_s = dict(recs[2], reconstructed=True)
        chk(stops(lambda: validate_record(ctx, bad_s, 't'), 'ok'), '⑥ 음성: 자리가 바뀌었는데 ok 인 기록 거부')
        e_r2 = recs[2]['energy']['value']
        for needle, bad_r, what in (
                ('표지가 있는데', dict(recs[2], state='flagged', energy=S.flagged(e_r2, 'eV/cell', ['site_reconstructed'])), '표지가 있는데 자리 바뀜이 아닌'),
                ('단위 · 상태', dict(recs[2], state='failed'), '상태가 에너지 상태와 다른'),
                ('wall_s', dict(recs[2], wall_s=None), '벽시계가 없는'),
                ('유한', dict(recs[2], positions_A=[[float('nan'), 0.0, 0.0]] + recs[2]['positions_A'][1:]), '좌표가 유한하지 않은')):
            chk(stops(lambda: validate_record(ctx, bad_r, 't'), needle), f'⑥ 음성: {what} 기록 거부')
        div = _ToyLattice(diverge=True)
        x, v = orbit_xv('CuI', expected_orbits('CuI')[5])
        rd = relax_one(ctx, div, 'CuI', expected_orbits('CuI')[5], x, v, 'enum', 't')
        chk(rd['state'] == 'failed' and not rd['converged'] and rd['energy']['value'] is None, '⑥ 미수렴 이완 → failed (값 None · 0 아님)')
        # ⑦ 고르기 (가짜 완결 기록 — 이상 자리 좌표 · 장난감 에너지)
        R2 = os.path.join(tmp, 'run2')
        os.makedirs(R2)
        init_run(ctx, R2)
        fab = []
        rr0 = {'converged': True, 'n_steps': 0, 'fmax_final': 0.0, 'stress_GPa': None}
        sc0 = {'reconstructed': False, 'reasons': [], 'max_disp_A': 0.0, 'dopant_disp_A': {}}
        for f in FAMILY_ORDER:
            for oid in plan[f]:
                x, v = orbit_xv(f, oid)
                at, smap = build(ctx, f, x, v)
                at.calc = toy
                e = float(at.get_potential_energy())
                fab.append(make_record(ctx, f, 'enum', oid, x, v, at.get_chemical_symbols(), at.positions, rr0, sc0,
                                       S.ok(e, 'eV/cell'), 0.01, '0/1'))
        cu = sorted((r for r in fab if r['family'] == 'CuI'), key=lambda r: (r['energy']['value'], r['orbit_id']))
        flag_oid = cu[0]['orbit_id']
        cu[0].update({'state': 'flagged', 'reconstructed': True, 'energy': S.flagged(cu[0]['energy']['value'], 'eV/cell', ['site_reconstructed'])})
        body = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in fab)
        open(os.path.join(R2, 'uma', 'enum.s0of1.jsonl'), 'w').write(body)
        sel, probs = select_picks(ctx, load_enum(ctx, R2))
        chk(not probs and sel['CuI']['cstar_rec']['orbit_id'] == cu[1]['orbit_id'] and sel['CuI']['global_min_is_flagged']
            and sel['CuI']['n_reconstructed'] == 1, '⑦ 고르기: 표지 (site_reconstructed) 배치는 C* 에서 빠지고 센다 · 다음 것이 C*')
        chk(all(sel[f]['second_rec'] is not None and sel[f]['second_rec']['energy']['value'] >= sel[f]['cstar_rec']['energy']['value']
                for f in VAC_FAMILIES), '⑦ 둘째 ≥ C* (세 묶음)')
        miss = [r for r in fab if not (r['family'] == 'Zr8c' and r['orbit_id'] == plan['Zr8c'][7])]
        chk(any('기록 없는 배치' in p for p in select_picks(ctx, miss)[1]), '⑦ 음성: 빠진 배치 → 멈춤 문제')
        failed_one = [dict(r, state='failed', energy=S.failed('미수렴 (시험)', 'eV/cell')) if (r['family'] == 'Zr4b' and r['orbit_id'] == plan['Zr4b'][3]) else r
                      for r in fab]
        chk(any('미수렴' in p for p in select_picks(ctx, failed_one)[1]), '⑦ 음성: 실패 배치 → 멈춤 문제')
        dup = fab + [fab[-1]]
        chk(any('중복' in p for p in select_picks(ctx, dup)[1]), '⑦ 음성: 같은 배치 두 줄 → 멈춤 문제')
        se_bad = [dict(r, state='flagged', reconstructed=True, energy=S.flagged(r['energy']['value'], 'eV/cell', ['site_reconstructed']))
                  if r['family'] == 'Se' else r for r in fab]
        chk(any(p.startswith('Se:') for p in select_picks(ctx, se_bad)[1]), '⑦ 음성: Se 자리가 바뀌면 멈춤 문제')
        R3 = os.path.join(tmp, 'run3')
        os.makedirs(os.path.join(R3, 'uma'))
        open(os.path.join(R3, 'uma', 'enum.s0of1.jsonl'), 'w').write(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in failed_one))
        loader = []
        chk(stops(lambda: do_picks(ctx, R3, lambda: loader.append(1) or (toy, {}), log=lambda s: None), '고르기 멈춤')
            and not loader and not os.path.exists(os.path.join(R3, 'picks')) and not os.path.exists(os.path.join(R3, 'picks.tmp')),
            '⑦ 음성: 실패 배치가 있으면 UMA 도 안 올리고 picks/ (QE 입력) 를 만들지 않는다')
        # ⑧ 풀어낸 상태 · E2 · 앞방향 · QE 입력
        st = do_picks(ctx, R2, lambda: (toy, {'checkpoint_sha256': 'toy'}), log=lambda s: None)
        P2 = os.path.join(R2, 'picks')
        rel_recs = read_jsonl(ctx, os.path.join(R2, 'uma', 'released.jsonl'))
        e2 = json.load(open(os.path.join(P2, 'e2.json')))['families']
        chk(st == 'done' and len(rel_recs) == REL_TOTAL and all(e2[f]['released_winner'] for f in VAC_FAMILIES),
            '⑧ 풀어낸 상태 8 이완 · 묶음마다 E2 · 승자')
        exp_rel = set()
        for f in VAC_FAMILIES:
            c = sel[f]['cstar_rec']
            for w in c['V']:
                exp_rel.add((f, O.far_site(family_obj(f), tuple(c['X']), tuple(c['V']), w)['released_orbit']))
        chk({(r['family'], r['orbit_id']) for r in rel_recs} == exp_rel, '⑧ 풀어낸 배치 = far_site 가 고른 자리 (C* 공공마다)')
        oop = [r for r in rel_recs if r['orbit_id'] not in _expected_set(r['family'])]
        chk(bool(oop) and stops(lambda: validate_record(ctx, dict(oop[0], role='enum'), 't'), '열거 계획에 없는'),
            f'⑧ 음성: 열거 계획 밖 배치 (풀어낸 상태 {len(oop)} 개) 를 enum 기록으로 들이면 거부')
        R4 = os.path.join(tmp, 'run4')
        shutil.copytree(os.path.join(R2, 'uma'), os.path.join(R4, 'uma'))
        shutil.copyfile(os.path.join(R2, 'run_meta.json'), os.path.join(R4, 'run_meta.json'))
        rl4 = os.path.join(R4, 'uma', 'released.jsonl')
        lines4 = open(rl4, encoding='utf-8').read().splitlines(True)
        open(rl4, 'w', encoding='utf-8').write(''.join(lines4 + lines4[:1]))
        chk(stops(lambda: run_released(ctx, R4, toy, sel, log=lambda s: None), '중복'), '⑧ 음성: released.jsonl 에 같은 (묶음 · C* · w) 두 줄 → 멈춤')
        r4 = [json.loads(x) for x in lines4]
        k4 = next((i for i, x in enumerate(r4) if x['orbit_id'] != x['cstar_orbit']), None)
        if k4 is not None:   # 그 줄을 C* 배치 그대로 (공공을 안 옮긴 배치) 로 바꿔 둔다 — 형식은 맞고 자리만 far_site 와 다르다
            c4 = sel[r4[k4]['family']]['cstar_rec']
            r4[k4].update({'orbit_id': c4['orbit_id'], 'V': list(c4['V'])})
        open(rl4, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in r4))
        chk(k4 is not None and stops(lambda: run_released(ctx, R4, toy, sel, log=lambda s: None), 'far_site 와 다르다'),
            '⑧ 음성: 기록된 풀어낸 상태가 far_site 가 고른 자리와 다르면 (공공 안 옮긴 배치) 멈춤')
        open(rl4, 'w', encoding='utf-8').write(''.join(lines4))
        rel4 = run_released(ctx, R4, toy, sel, log=lambda s: None)
        rel_bad = {f: [dict(r, state='failed', energy=S.failed('시험', 'eV/cell')) for r in rel4[f]] for f in VAC_FAMILIES}
        chk(len(e2_all(sel, rel_bad)[1]) == len(VAC_FAMILIES), '⑧ 음성: 풀어낸 상태가 다 실패면 묶음마다 E2 문제')
        g_ = globals()
        keep_e2 = g_['e2_all']
        g_['e2_all'] = lambda s_, r_: (keep_e2(s_, r_)[0], ['시험 문제'])
        try:
            chk(stops(lambda: do_picks(ctx, R4, lambda: (toy, {}), log=lambda s: None), 'E2 멈춤')
                and not os.path.exists(os.path.join(R4, 'picks')) and not os.path.exists(os.path.join(R4, 'picks.tmp')),
                '⑧ 음성: E2 문제가 있으면 멈춤 · picks/ (QE 입력) 를 만들지 않는다')
        finally:
            g_['e2_all'] = keep_e2
        roles = read_roles(R2)
        rows = [load_forward(ctx, R2, r) for r in roles]
        chk(tuple(roles) == S.G0_FORWARD_ROLES and all(composition(rw['symbols']) == S.G0_ROLE_COMPOSITION[rw['role']] for rw in rows),
            '⑧ 앞방향 11 — 역할 순서 · 조성 = G0 역할 조성')
        chk(all(rw['local_idx'] == S.local_atoms(S._cell(3), [tuple(s) for s in rw['smap']], [tuple(d) for d in rw['dopant_sites']],
                                                [tuple(q) for q in rw['vacancy_sites']], 'union') for rw in rows)
            and rows[-1]['local_idx'] == [], '⑧ local_idx = D07 union 다시 셈 · 무도핑은 빈 목록')
        sums = read_sums(R2)
        chk(len(sums) == 17 and all(S._sha256_file(os.path.join(P2, 'qe', p)) == h for p, h in sums.items()),
            '⑧ QE 입력 11 + PP 6 — SHA256SUMS 맞음')
        inp0 = parse_scf_in(open(os.path.join(P2, 'qe', 'Zr4b_cstar', 'scf.in')).read())
        chk(inp0['calculation'] == 'scf' and inp0['pseudo_dir'] == '../pseudo' and inp0['kpts'] == [3, 3, 3]
            and inp0['symbols'] == rows[6]['symbols'], '⑧ scf.in — scf · pseudo_dir ../pseudo · k 3×3×3 · 원자 순서 = 앞방향 행')
        meta0 = json.load(open(os.path.join(P2, 'qe', 'Zr4b_cstar', 'meta_scf.json')))
        chk(meta0['manifest_sha256'] == seal and meta0['orbit_id'] == rows[6]['orbit_id'] and meta0['target_composition'] == {'Li': 50, 'S': 27, 'Zr': 1},
            '⑧ meta_scf — 봉인 · orbit_id · 목표 조성')
        chk(do_picks(ctx, R2, lambda: (_ for _ in ()).throw(AssertionError('UMA 를 다시 올렸다')), log=lambda s: None) == 'exists',
            '⑧ picks/ 가 있으면 다시 만들지 않는다 (UMA 안 올림)')
        fjx = os.path.join(P2, 'forward', 'CuI_second.json')
        jx = open(fjx).read()
        open(fjx, 'w').write(jx + ' ')
        chk(stops(lambda: do_picks(ctx, R2, lambda: (_ for _ in ()).throw(AssertionError('UMA 를 다시 올렸다')), log=lambda s: None),
                  '고르기 때와 다르다'), '⑧ 음성: picks/ 가 있어도 지문이 다르면 (forward 행 바뀜) 멈춤')
        open(fjx, 'w').write(jx)
        sx = os.path.join(P2, 'qe', 'CuI_second', 'scf.in')
        sx0 = open(sx).read()
        open(sx, 'a').write('\n')
        chk(stops(lambda: verify_picks(ctx, R2), 'SHA256SUMS'), '⑧ 음성: QE 입력이 고르기 뒤에 바뀌면 (SHA256SUMS) 멈춤')
        open(sx, 'w').write(sx0)
        pjx = os.path.join(P2, 'picks.json')
        pj0 = open(pjx).read()
        open(pjx, 'w').write(pj0.replace(seal, 'f' * 64))
        chk(stops(lambda: verify_picks(ctx, R2), '다른 봉인'), '⑧ 음성: picks/ 가 다른 봉인으로 만들어졌으면 멈춤')
        open(pjx, 'w').write(pj0)
        # PP · 조성 · 단일점 음성
        bad_pp = os.path.join(tmp, 'pp_bad')
        shutil.copytree(ctx['pseudo_dir'], bad_pp)
        with open(os.path.join(bad_pp, ctx['pool']['Zr']), 'a') as fh:
            fh.write('\n<!-- changed -->\n')
        chk(stops(lambda: stage_pseudo(dict(ctx, pseudo_dir=bad_pp), os.path.join(tmp, 'pp_out')), '해시가 봉인과 다르다'),
            '⑧ 음성: PP 해시가 봉인과 다르면 QE 입력을 쓰지 않는다')
        wrong = dict(rows[3], symbols=['Li'] + rows[3]['symbols'][1:])
        chk(stops(lambda: write_qe_input(ctx, os.path.join(tmp, 'qe_wrong'), wrong), '조성'), '⑧ 음성: 조성이 역할과 다르면 입력을 쓰지 않는다')
        moved = dict(sel['Zr8c']['cstar_rec'], positions_A=[[c + (0.3 if j == 0 and i == 30 else 0.0) for j, c in enumerate(p)]
                                                           for i, p in enumerate(sel['Zr8c']['cstar_rec']['positions_A'])])
        chk(stops(lambda: forward_row(ctx, toy, 'Zr8c_cstar', 'Zr8c', 'cstar', moved), '단일점'),
            '⑧ 음성: 기록 에너지와 단일점이 다르면 (다른 구조) 멈춤')
        # ⑨ gate_g0 형식
        res_fake = {}
        rng = np.random.default_rng(7)
        for rw in rows:
            res_fake[rw['role']] = {'symbols': rw['symbols'], 'positions_A': rw['positions_A'],
                                    'forces_eV_A': (np.asarray(rw['uma']['forces_eV_A']) + rng.normal(0, 0.01, (rw['nat'], 3))).tolist(),
                                    'energy_eV': rw['uma']['energy']['value'] - 1000.0 + rng.normal(0, 0.005)}
        g0 = g0_rows(ctx, R2, roles, res_fake)
        sc = g0_structure_check(ctx, g0)
        chk(all(v == '구조 통과' for v in sc.values()), f'⑨ gate_g0 (앞방향 행만) — ① · ② 구조 검사 통과 {sc if any(v != "구조 통과" for v in sc.values()) else ""}')
        g0b = copy.deepcopy(g0)
        g0b['forces'][4]['positions_dft'][10][1] += 0.01
        chk('구조 거부' in g0_structure_check(ctx, g0b)['2'], '⑨ 음성: DFT 좌표가 UMA 와 다르면 판독기가 거부')
        g0c = copy.deepcopy(g0)
        g0c['forces'][0]['geometry_hash'] = '0' * 64
        chk('구조 거부' in g0_structure_check(ctx, g0c)['2'], '⑨ 음성: 힘 행 · 에너지 행 geometry_hash 가 다르면 판독기가 거부')
        # ⑩ QE 출력
        sin = open(os.path.join(P2, 'qe', 'CuI_cstar', 'scf.in')).read()
        F_ry = np.full((rows[0]['nat'], 3), 0.001)
        F_ry[0] = [0.002, -0.001, 0.0005]
        p_ok = parse_qe_scf(_fake_qe_out(sin, forces=F_ry))
        chk(p_ok['converged'] and p_ok['gpu'] and p_ok['n_bang'] == 1 and len(p_ok['forces_Ry_bohr']) == rows[0]['nat']
            and p_ok['forces_Ry_bohr'][0] == [0.002, -0.001, 0.0005] and p_ok['wall_s'] == 3723.4,
            '⑩ QE 출력 읽기: 수렴 · GPU · ! 하나 · 첫 힘 블록만 (기여 블록 무시) · 벽시계 1h 2m 3.40s = 3723.4 s')
        chk(abs(RYB_EVA - 25.711033738162943) < 1e-9 and abs(0.002 * RYB_EVA - 0.0514220675) < 1e-9,
            '⑩ 단위: 1 Ry/bohr = 25.711034 eV/Å (CODATA 2018 · 0.002 → 0.0514221)')
        qd = os.path.join(P2, 'qe')

        def put(role, text):
            open(os.path.join(qd, role, 'scf.out'), 'w').write(text)
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 3, '⑩ 출력 없음 → 3 (돌려도 됨)')
        put('CuI_cstar', _fake_qe_out(sin, job_done=False, converged=False).replace('convergence NOT achieved after 200 iterations: stopping', ''))
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 3, '⑩ 덜 끝남 (JOB DONE 없음) → 3')
        cases = [('미수렴', dict(converged=False)), ('GPU 줄 없음', dict(gpu=False)), ('판 다름', dict(version='7.3.1')),
                 ('좌표 다름', dict(shift=5)), ("'!' 둘", dict(n_bang=2)), ('힘 줄 모자람', dict(drop_force=True)),
                 ('셀 다름', dict(axes_shift=True)), ('원자 이름 다름', dict(rename_first='Na'))]
        for name_, kw in cases:
            put('CuI_cstar', _fake_qe_out(sin, **kw))
            chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 2, f'⑩ 음성: {name_} → 2 (멈춤 · 다시 안 돌림)')
        put('CuI_cstar', _fake_qe_out(sin, converged=False, job_done=False))
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 2, '⑩ 음성: 미수렴 줄이 JOB DONE 전에 나와도 → 2 (다시 안 돌림)')
        put('CuI_cstar', _fake_qe_out(sin, converged=False, job_done=False).replace('convergence NOT achieved after 200 iterations: stopping', '')
            + ' %%%%%%%%\n     Error in routine cdiaghg (1):\n     S matrix not positive definite\n %%%%%%%%\n')
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 2, '⑩ 음성: QE 오류 (Error in routine) → 2 (다시 안 돌림)')
        put('CuI_cstar', _fake_qe_out(sin).replace('convergence has been achieved', 'convergence was reached'))
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 2, '⑩ 음성: 끝났는데 수렴 표지가 없으면 → 2')
        put('CuI_cstar', _fake_qe_out(sin, job_done=False, gpu=False))
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 2, '⑩ 음성: 도는 중이라도 GPU 줄 없이 k 점 줄이 나오면 → 2 (CPU 빌드)')
        put('CuI_cstar', _fake_qe_out(sin) + _fake_qe_out(sin, job_done=False, converged=False).replace('convergence NOT achieved after 200 iterations: stopping', ''))
        chk(qe_check_role(ctx, R2, 'CuI_cstar')[0] == 3, '⑩ 앞 실행이 끝났어도 마지막 실행이 덜 끝났으면 → 3 (마지막 PWSCF 만)')
        # ⑪ 회수 (11 개 출력) · 판정 · 내보내기
        chk(stops(lambda: qe_collect(ctx, R2, log=lambda s: None), '회수 멈춤') and not os.path.exists(os.path.join(R2, 'collect')),
            '⑪ 음성: scf 출력이 빠진 · 나쁜 역할이 있으면 회수하지 않는다 (collect/ 없음)')
        for rw in rows:
            s_in = open(os.path.join(qd, rw['role'], 'scf.in')).read()
            put(rw['role'], _fake_qe_out(s_in, energy_Ry=rw['uma']['energy']['value'] / RY_EV - 70.0,
                                         forces=np.asarray(rw['uma']['forces_eV_A']) / RYB_EVA))
        f_ok = os.path.join(qd, 'Se_cstar', 'scf.in')
        txt0 = open(f_ok).read()
        open(f_ok, 'w').write(txt0.replace('60.0', '61.0', 1))
        chk(qe_check_role(ctx, R2, 'Se_cstar')[0] == 2, '⑪ 음성: scf.in 이 고르기 뒤에 바뀌면 → 2 (SHA256SUMS)')
        open(f_ok, 'w').write(txt0)
        fj = os.path.join(P2, 'forward', 'Zr8c_second.json')
        j0 = open(fj).read()
        jj = json.loads(j0)
        jj['positions_A'][3][0] += 0.001
        open(fj, 'w').write(json.dumps(jj, ensure_ascii=False))
        chk(stops(lambda: qe_check_role(ctx, R2, 'Zr8c_second'), 'geometry_hash'), '⑪ 음성: forward 행 좌표가 바뀌면 (해시 다름) 멈춤')
        open(fj, 'w').write(j0)
        fr = os.path.join(P2, 'forward', 'Se_cstar.json')
        fr0 = open(fr).read()
        open(fr, 'w').write(json.dumps(dict(json.loads(fr0), role='undoped'), ensure_ascii=False))
        chk(stops(lambda: load_forward(ctx, R2, 'Se_cstar'), '다른 봉인 · 역할'), '⑪ 음성: forward 행의 역할 (또는 봉인) 이 다르면 멈춤')
        open(fr, 'w').write(fr0)
        qe_collect(ctx, R2, log=lambda s: None)
        g0f = json.load(open(os.path.join(R2, 'collect', 'g0_forward_rows.json')))
        qc = json.load(open(os.path.join(R2, 'collect', 'qe_collect.json')))
        f0 = next(x for x in g0f['forces'] if x['role'] == 'Zr4b_released')
        rw4 = next(x for x in rows if x['role'] == 'Zr4b_released')
        chk(len(g0f['forces']) == 11 and np.allclose(f0['F_dft'], rw4['uma']['forces_eV_A'], atol=2e-6)
            and abs(qc['roles']['Zr4b_released']['energy_eV'] - (rw4['uma']['energy']['value'] - 70.0 * RY_EV)) < 1e-5
            and all(v == '구조 통과' for v in g0f['g0_structure_check'].values()) and qc['first_sp_wall_s'] == 3723.4,
            '⑪ 회수: 힘 11 행 (Ry/au → eV/Å 되돌림 맞음) · 에너지 Ry → eV · 판독기 구조 통과 · 첫 단일점 벽시계')
        line = verdict(R2)
        chk(line.startswith('판정 S0-1 기준 채움') and 'S0-2 기준 채움' in line and 'G0 숫자 판정은 아직' in line, '⑪ 판정 줄 — S0-1 · S0-2 기준 채움 · G0 는 아직')
        said = []
        qe_collect(ctx, R2, log=said.append)
        sm = os.path.join(R2, 'collect', 'summary.txt')
        sm0 = open(sm).read()
        open(sm, 'a').write('x\n')
        chk(any('같다' in x for x in said) and not os.path.exists(os.path.join(R2, 'collect.tmp'))
            and stops(lambda: qe_collect(ctx, R2, log=lambda s: None), '다시 만든 것과 다르다'),
            '⑪ 회수 다시 — 앞 회수와 바이트까지 같으면 그대로 · 음성: 다르면 멈춤 (섞지 않는다)')
        open(sm, 'w').write(sm0)
        shutil.rmtree(os.path.join(R2, 'collect.tmp'), ignore_errors=True)
        so = os.path.join(qd, 'Se_cstar', 'scf.out')
        so0 = open(so).read()
        open(so, 'a').write('     (changed after collect)\n')
        chk(stops(lambda: export_run(ctx, R2, os.path.join(tmp, 'export_bad'), log=lambda s: None), '회수 판정 때와 다르다')
            and not os.path.exists(os.path.join(tmp, 'export_bad')), '⑪ 음성: 회수 뒤에 scf.out 이 바뀌면 내보내지 않는다 (판정한 출력만)')
        open(so, 'w').write(so0)
        open(f_ok, 'w').write(txt0 + '\n')
        chk(stops(lambda: export_run(ctx, R2, os.path.join(tmp, 'export_bad2'), log=lambda s: None), 'SHA256SUMS')
            and not os.path.exists(os.path.join(tmp, 'export_bad2')), '⑪ 음성: 회수 뒤에 QE 입력이 바뀌면 내보내지 않는다 (SHA256SUMS)')
        open(f_ok, 'w').write(txt0)
        os.makedirs(os.path.join(R2, 'logs'), exist_ok=True)
        open(os.path.join(R2, 'logs', 'snap_20261216_000000.sha256'), 'w').write('0' * 64 + '  ./tools/doping/li2s_stage0_run.py\n')
        out = os.path.join(tmp, 'export')
        stx = export_run(ctx, R2, out, log=lambda s: None)
        allf = [os.path.join(dp, fn) for dp, _, fns in os.walk(out) for fn in fns]
        leak = [p for p in allf if not p.endswith('.gz') and (tmp in open(p, encoding='utf-8', errors='replace').read()
                                                           or os.path.expanduser('~') + os.sep in open(p, encoding='utf-8', errors='replace').read())]
        chk(stx['collect'] and stx['qe_outputs'] == 11 and not any(('/tmp/' in p.split(out)[1]) or p.endswith('.UPF') for p in allf) and not leak
            and os.path.exists(os.path.join(out, 'tool_snapshots', 'snap_20261216_000000.sha256')),
            '⑪ 내보내기 — 기록 · 고르기 · QE 입출력 11 · 회수 · 도구 사본 해시 · SHA256SUMS · 홈 경로 없음 · PP · tmp 없음')
        chk(stops(lambda: export_run(ctx, R2, out, log=lambda s: None), '덮어쓰지 않는다'), '⑪ 음성: 내보낼 폴더가 있으면 덮어쓰지 않는다')
        # ⑫ 판정 줄 — 멈춤
        open(os.path.join(R3, 'STOPPED.txt'), 'w').write('PHASE=P\n고르기 멈춤 (시험)\n')
        chk('S0-1 멈춤 (사용자 결정)' in verdict(R3) and '고르기 멈춤 (시험)' in verdict(R3), '⑫ 판정 줄 — 고르기에서 멈추면 S0-1 멈춤 · 멈춘 자리')
        _selftest_s03(ctx, seal, tmp, chk, stops)
        _selftest_s045(ctx, seal, tmp, chk, stops)
    finally:
        for k, v in keep_mods.items():
            if v is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = v
        if keep_env is None:
            os.environ.pop('HF_HUB_OFFLINE', None)
        else:
            os.environ['HF_HUB_OFFLINE'] = keep_env
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'  ({time.time() - t_start:.1f} s)')
    print(f'selftest: {res[1]}/{res[0]}')
    return 0 if res[0] == res[1] else 1


def _selftest_s03(ctx, seal, tmp, chk, stops):
    """S0-3 (UMA NEB) — 장난감 _ToyHop · 장난감 원자료 (_fake_s0_src) 위에서 설정 · 원자료 · 계획 · 이어 돌기 · 경로 · 회수 · 내보내기 (음성 포함)."""
    T = os.path.join(tmp, 's03')
    os.makedirs(T)
    # ⑬ NEB 설정 = 매니페스트
    st = neb_settings(ctx)
    chk(st['spring_eV_A2'] == 0.1 and st['fmax_eV_A'] == 0.03 and st['steps'] == 1500 and st['band_fmax_eV_A'] == 0.05
        and st['n_images_total'] == 9 and (st['D01'], st['D02'], st['D03'], st['D04']) == ('interior', 'staged', 'improvedtangent', 'union'),
        '⑬ NEB 설정 = 매니페스트 uma_neb (스프링 0.1 · fmax 0.03 · 1500 걸음) · D02 글의 띠 fmax 0.05 · 상 9 (D01 안쪽 7) · D03 · D04')
    m1 = copy.deepcopy(ctx['m'])
    m1['uma_neb']['images'] = 5
    chk(stops(lambda: neb_settings(dict(ctx, m=m1)), '상 5'), '⑬ 음성: 매니페스트 상 수가 li2s_screen.uma_neb 가 세는 수와 다르면 멈춤')
    d02 = lambda mm: next(d for d in mm['open_decisions'] if d['id'] == 'D02')['options']
    m2 = copy.deepcopy(ctx['m'])
    d02(m2)['staged'] = 'CI 없는 띠 → CI · 합계 1500 걸음'
    chk(stops(lambda: neb_settings(dict(ctx, m=m2)), 'D02 staged 글'), '⑬ 음성: D02 글에서 띠 fmax 를 못 읽으면 멈춤 (기본값으로 돌지 않는다)')
    m3 = copy.deepcopy(ctx['m'])
    d02(m3)['staged'] = d02(m3)['staged'].replace('CI (fmax 0.03)', 'CI (fmax 0.04)')
    chk(stops(lambda: neb_settings(dict(ctx, m=m3)), '맞지 않는다'), '⑬ 음성: D02 글의 CI fmax 가 uma_neb fmax 와 다르면 멈춤')
    m4 = copy.deepcopy(ctx['m'])
    m4['uma_neb']['initial_path'] = 'linear'
    chk(stops(lambda: neb_settings(dict(ctx, m=m4)), 'idpp'), '⑬ 음성: 첫 경로가 idpp 가 아니면 멈춤 (uma_neb 는 idpp 만)')
    # ⑭ 원자료
    toy = _ToyHop()
    K = os.path.join(T, 'k0', 'kgy_s0')
    ks = _fake_s0_src(ctx, K, toy)
    src = load_src(ctx, K, ks)
    chk(sorted(src['rows']) == sorted(SRC_ROLES) and set(src['qe']) == set(SRC_QE_ROLES) and src['rel'] == 'outside-root/kgy_s0'
        and all(src['w'][f] in src['rows'][f + '_cstar']['V'] for f in VAC_FAMILIES),
        '⑭ 원자료 — 지문 · SHA256SUMS · 행 6 · qe 3 · 승자 w = C* 공공 · 저장소 밖이면 절대 경로를 안 남긴다')
    chk(stops(lambda: load_src(ctx, K, '0' * 64), '지문'), '⑭ 음성: 블록 지문 ≠ 원자료 SHA256SUMS → 멈춤')
    chk(stops(lambda: load_src(ctx, K, 'abc'), '64 자리'), '⑭ 음성: 지문 형식 (64 자리 16진) 거부')

    def kc(name, edit=None, sums=True):
        d = os.path.join(T, name, 'kgy_s0')
        shutil.copytree(K, d)
        if edit:
            edit(d)
        return d, (resum(d) if sums else ks)

    def jedit(d, fn, fun):
        p = os.path.join(d, fn)
        j = json.load(open(p, encoding='utf-8'))
        fun(j)
        _write_json(p, j)

    k1, _ = kc('k1', lambda d: open(os.path.join(d, 'picks/forward/Zr8c_cstar.json'), 'a').write(' '), sums=False)
    chk(stops(lambda: load_src(ctx, k1, ks), 'sha256 ≠ SHA256SUMS'), '⑭ 음성: 원자료 파일이 SHA256SUMS 와 다르면 멈춤')

    def geo(d):
        jedit(d, 'picks/forward/Zr4b_released.json', lambda j: j['positions_A'][5].__setitem__(0, j['positions_A'][5][0] + 0.01))
        jedit(d, 'picks/index.json', lambda j: [r.update(forward_json_sha256=S._sha256_file(os.path.join(d, 'picks/forward/Zr4b_released.json')))
                                                for r in j['roles'] if r['role'] == 'Zr4b_released'])
    k2, s2 = kc('k2', geo)
    chk(stops(lambda: load_src(ctx, k2, s2), 'geometry_hash'), '⑭ 음성: 앞방향 행 좌표가 바뀌면 (지문 · index 다시 맞춰도) geometry_hash 로 멈춤')
    k3, s3 = kc('k3', lambda d: jedit(d, 'picks/picks.json', lambda j: j.update(manifest_sha256='f' * 64)))
    chk(stops(lambda: load_src(ctx, k3, s3), '다른 봉인'), '⑭ 음성: 원자료 picks 가 다른 봉인이면 멈춤')
    wz = src['w']['Zr8c']
    w_other = next(i for i in src['rows']['Zr8c_cstar']['V'] if i != wz)
    k4, s4 = kc('k4', lambda d: jedit(d, 'picks/e2.json', lambda j: j['families']['Zr8c']['released_winner'].update(w=w_other)))
    chk(stops(lambda: load_src(ctx, k4, s4), 'e2.json 승자'), '⑭ 음성: e2 승자 w ≠ 풀어낸 행의 w 면 멈춤')
    k5, s5 = kc('k5', lambda d: jedit(d, 'collect/qe_collect.json', lambda j: j['roles']['Zr4b_cstar'].update(energy_eV=None)))
    chk(stops(lambda: load_src(ctx, k5, s5), 'qe_collect Zr4b_cstar'), '⑭ 음성: qe_collect 의 Zr DFT 단일점이 없으면 멈춤 (0 으로 두지 않는다)')
    k6, s6 = kc('k6', lambda d: jedit(d, 'export_state.json', lambda j: j.update(verdict='판정 S0-1 멈춤 (사용자 결정) · S0-2 안 감')))
    chk(stops(lambda: load_src(ctx, k6, s6), 'S0-1 · S0-2 기준'), '⑭ 음성: S0-1 · S0-2 기준을 못 채운 회수 묶음이면 멈춤')
    k7, s7 = kc('k7', lambda d: jedit(d, 'software.json', lambda j: j.update(checkpoint_sha256='0' * 64)))
    chk(stops(lambda: load_src(ctx, k7, s7), 'software.json'), '⑭ 음성: S0 의 체크포인트 해시가 봉인과 다르면 멈춤')

    def moved_far(d):   # 풀어낸 행을 far_site 가 안 고른 (형식은 맞는) 배치로 — 좌표 · 해시 · index · e2 승자까지 맞춘다
        c = src['rows']['Zr8c_cstar']
        rv = sorted(i for i in c['V'] if i != wz)
        alt = next(i for i in range(1, 54) if i not in c['V'] and i != src['far']['Zr8c']['site'])
        vv = tuple(sorted(rv + [alt]))
        at, smap = build(ctx, 'Zr8c', (), vv)
        pos = _round_pos(at.positions)

        def fix(j):
            j.update(V=list(vv), orbit_id=family_obj('Zr8c').orbit_id((), vv), positions_A=pos, smap=[list(s) for s in smap],
                     symbols=at.get_chemical_symbols(), geometry_hash=geometry_hash(ctx['cell_A'], at.get_chemical_symbols(), pos))
        jedit(d, 'picks/forward/Zr8c_released.json', fix)
        nr = json.load(open(os.path.join(d, 'picks/forward/Zr8c_released.json'), encoding='utf-8'))
        jedit(d, 'picks/index.json', lambda j: [r.update(forward_json_sha256=S._sha256_file(os.path.join(d, 'picks/forward/Zr8c_released.json')),
                                                         geometry_hash=nr['geometry_hash']) for r in j['roles'] if r['role'] == 'Zr8c_released'])
        jedit(d, 'picks/e2.json', lambda j: j['families']['Zr8c']['released_winner'].update(orbit_id=nr['orbit_id']))
    k8, s8 = kc('k8', moved_far)
    chk(stops(lambda: load_src(ctx, k8, s8), 'far_site'), '⑭ 음성: 풀어낸 행이 far_site 가 고른 자리가 아니면 (형식 · 지문은 맞아도) 멈춤')
    k9, s9 = kc('k9', lambda d: jedit(d, 'run_meta.json', lambda j: j['plan'].update(Zr4b=845)))
    chk(stops(lambda: load_src(ctx, k9, s9), 'run_meta'), '⑭ 음성: 원자료 run_meta 가 이번 봉인의 S0-1 계획과 다르면 멈춤')
    k10, s10 = kc('k10', lambda d: jedit(d, 'picks/index.json', lambda j: j['roles'][0].update(forward_json_sha256='0' * 64)))
    chk(stops(lambda: load_src(ctx, k10, s10), 'picks/index.json'), '⑭ 음성: picks/index.json 의 행 지문이 다르면 멈춤')

    def row_edit(name, role, fun, rehash=True):   # 앞방향 행을 고치고 geometry_hash (고를 때) · index 지문을 다시 맞춘다
        def ed(d):
            def f2(j):
                fun(j)
                if rehash:
                    j['geometry_hash'] = geometry_hash(j['cell_A'], j['symbols'], j['positions_A'])
            jedit(d, f'picks/forward/{role}.json', f2)
            nr = json.load(open(os.path.join(d, f'picks/forward/{role}.json'), encoding='utf-8'))
            jedit(d, 'picks/index.json', lambda j: [r.update(forward_json_sha256=S._sha256_file(os.path.join(d, f'picks/forward/{role}.json')),
                                                             geometry_hash=nr['geometry_hash']) for r in j['roles'] if r['role'] == role])
            if role in SRC_QE_ROLES:
                jedit(d, 'collect/qe_collect.json', lambda j: j['roles'][role].update(geometry_hash=nr['geometry_hash']))
        return kc(name, ed)
    k11, s11 = row_edit('k11', 'CuI_released', lambda j: j['cell_A'][0].__setitem__(0, j['cell_A'][0][0] + 0.01))
    chk(stops(lambda: load_src(ctx, k11, s11), '셀 · 격자상수'), '⑭ 음성: 앞방향 행의 셀이 봉인 host.uma 와 다르면 멈춤')
    k12, s12 = row_edit('k12', 'Zr4b_released', lambda j: j['smap'].__setitem__(slice(0, 2), [j['smap'][1], j['smap'][0]]))
    chk(stops(lambda: load_src(ctx, k12, s12), '자리표'), '⑭ 음성: 앞방향 행의 자리표가 배치로 다시 만든 것과 다르면 멈춤')
    k13, s13 = row_edit('k13', 'Zr8c_released', lambda j: j['uma'].update(energy_sp_eV=None))
    chk(stops(lambda: load_src(ctx, k13, s13), 'UMA 이완 에너지'), '⑭ 음성: 앞방향 행에 UMA 단일점이 없으면 멈춤 (0 으로 두지 않는다)')
    k14, s14 = row_edit('k14', 'CuI_cstar', lambda j: j['positions_A'][40].__setitem__(0, j['positions_A'][40][0] + 1.6))
    chk(stops(lambda: load_src(ctx, k14, s14), '자리 검사'), '⑭ 음성: 원자료 좌표가 자리 검사에서 바뀌면 멈춤')
    k15, s15 = kc('k15', lambda d: jedit(d, 'picks/picks.json', lambda j: j['cstar'].update(Zr8c='8c+3V|n3|X-|V28.30.31')))
    chk(stops(lambda: load_src(ctx, k15, s15), 'picks.json 의 C*'), '⑭ 음성: picks.json 의 C* 이름 ≠ C* 행이면 멈춤')
    # ⑮ 계획
    plan = neb_plan(ctx, st, src)
    exp_ids = {f: S.expected_escape_hops_for_orbit(src['rows'][f + '_cstar']['orbit_id'], FAMILIES[f]['site'], FAMILIES[f]['k_v'], ctx['dec'])['hop_ids']
               for f in VAC_FAMILIES}
    chk(plan['spec'] == 'CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,1' and plan['n_paths'] == 15
        and all([p['hop_id'] for p in plan['paths'] if p['family'] == f and p['kind'] == 'escape'] == exp_ids[f] for f in VAC_FAMILIES)
        and '정의 안 됨' in (plan['families']['Zr8c']['first_shell_note'] or '') and all(plan['families'][f]['far_near'] == 'final' for f in VAC_FAMILIES)
        and [p['idx'] for p in plan['paths']] == list(range(1, 16)) and _plan_sha(neb_plan(ctx, st, src)) == _plan_sha(plan),
        '⑮ 경로 계획 — CuI 2·1·1 · Zr8c 6·—·1 · Zr4b 2·1·1 = 15 · 탈출 hop_id = expected_escape_hops_for_orbit · 8c 첫 껍질 정의 안 됨 · 먼 경로 near = 끝 · 같은 입력 → 같은 해시')
    chk(stops(lambda: check_expect_plan(plan, 'CuI=2,1,1;Zr8c=6,-,1;Zr4b=2,1,2'), '경로 수가 달라'), '⑮ 음성: 블록이 기대한 경로 수와 다르면 멈춤')
    # Cu/I 탈출 = D04 (union) — 실제 C* (V28 이 N₁(Cu) ∩ N₁(I)) 에서는 union = per_defect 라 못 가른다 → 둘이 갈리는 C* (X17|V28 · 3 대 2) 로 계획
    alt = '8c+4a+1V|n3|X17|V28'
    src_alt = dict(src, rows=dict(src['rows'], CuI_cstar=dict(src['rows']['CuI_cstar'], orbit_id=alt, X=[17], V=[28])))
    fam_cu, x_alt, v_alt = S.parse_and_verify_orbit_id(alt, '8c+4a', 1)
    by = {o: [_hop_id(h) for h in O.escape_hops(fam_cu, x_alt, v_alt, cu_i_escape=o)] for o in ('union', 'per_defect')}
    try:
        alt_ids = neb_plan(ctx, st, src_alt)['families']['CuI']['escape_hop_ids']
    except Stop:
        alt_ids = None
    chk(by['union'] != by['per_defect'] and alt_ids == by['union'] and len(by['union']) == 3,
        '⑮ Cu/I 탈출 홉 = D04 union (union 3 · per_defect 2 로 갈리는 C* 에서 union 을 따른다)')
    keep_exp = S.expected_escape_hops_for_orbit
    S.expected_escape_hops_for_orbit = lambda *a, **k: dict(keep_exp(*a, **k), hop_ids=keep_exp(*a, **k)['hop_ids'][:-1])
    try:
        chk(stops(lambda: neb_plan(ctx, st, src), 'expected_escape_hops_for_orbit'), '⑮ 음성: 계획한 탈출 홉 ≠ expected_escape_hops_for_orbit 면 멈춤')
    finally:
        S.expected_escape_hops_for_orbit = keep_exp
    chk(main(['neb-plan', '--expect-seal', seal, '--src', K, '--src-sums', ks, '--expect-plan', plan['spec']]) == 0
        and main(['neb-plan', '--expect-seal', seal, '--src', K, '--src-sums', ks, '--expect-plan', 'CuI=1,1,1']) == 2,
        '⑮ CLI neb-plan — 맞는 계획 0 · 다른 경로 수 2 (멈춤)')
    # ⑯ 실행 폴더
    R = os.path.join(T, 'run')
    os.makedirs(R)
    chk(neb_init(ctx, st, plan, R) == 'new' and neb_init(ctx, st, plan, R) == 'exists'
        and 'MODE=S03' in open(os.path.join(R, 'plan.txt')).read() and is_s03_run(R), '⑯ neb-init — 처음 · 같으면 이어서 · plan.txt MODE=S03')
    chk(stops(lambda: neb_init(ctx, st, dict(plan, spec='x'), R), '섞지 않는다'), '⑯ 음성: 계획이 다르면 이어 돌지 않는다')
    chk(stops(lambda: require_neb_run(ctx, dict(st, steps=10), plan, R), '섞지 않는다'), '⑯ 음성: 설정이 다르면 돌지 않는다 (require_neb_run)')
    Rx = os.path.join(T, 'run_s01')
    os.makedirs(Rx)
    open(os.path.join(Rx, 'run_meta.json'), 'w').write('{}')
    chk(stops(lambda: neb_init(ctx, st, plan, Rx), 'S0-1 실행 폴더'), '⑯ 음성: S0-1 실행 폴더에 S0-3 을 섞지 않는다')
    chk(stops(lambda: require_neb_run(ctx, st, plan, os.path.join(T, 'none')), 'neb-init 먼저'), '⑯ 음성: neb-init 안 된 폴더에서 안 돈다')
    Rp = os.path.join(T, 'run_plan')
    shutil.copytree(R, Rp)
    jp = json.load(open(os.path.join(Rp, 'neb_plan.json'), encoding='utf-8'))
    jp['paths'][0]['near'] = 'final'
    _write_json(os.path.join(Rp, 'neb_plan.json'), jp)
    chk(stops(lambda: require_neb_run(ctx, st, plan, Rp), '이번 계획과 다르다'), '⑯ 음성: 실행 폴더의 neb_plan.json 만 바뀌어도 (meta 는 같아도) 멈춤')
    meta = require_neb_run(ctx, st, plan, R)
    curt = os.path.join(T, 'cur_t')
    nlt = _NebLog(os.path.join(curt, 'p.log'), _Cur(curt, 0, 1), True)
    nlt.write('      Step     Time          Energy          fmax\n')
    nlt.write('FIRE:    0 10:00:00     -100.000000        0.300000\n')
    band_cur = open(os.path.join(curt, 'neb', 'cur.s0of1.txt'), encoding='utf-8').read()
    nlt.write('      Step     Time          Energy          fmax\n')
    nlt.write('FIRE:    0 10:00:01      -99.900000        0.040000\nFIRE:    1 10:00:01      -99.910000        0.020000\n')
    nlt.write('FIRE: 이상한 줄 x y z\n')
    nlt.close()
    ci_cur = open(os.path.join(curt, 'neb', 'cur.s0of1.txt'), encoding='utf-8').read()
    chk('STAGE=NEB 띠 (CI 끔)' in band_cur and 'STAGE=NEB CI 켬' in ci_cur and 'STEP=1' in ci_cur and 'FMAX=0.0200' in ci_cur
        and nlt.ci_ran() and nlt.segments == [0, 1], '⑰ FIRE 로그 읽기 — 첫 머리 = 띠 (CI 끔) · 둘째 머리부터 CI 켬 · 걸음 · fmax · 못 읽는 줄은 건너뜀')
    # ⑰ 경로 (장난감 · 조각 0/1)
    h0, h1 = neb_todo(ctx, R, meta, plan, 0, 2)[0], neb_todo(ctx, R, meta, plan, 1, 2)[0]
    chk(len(h0) == 8 and len(h1) == 7 and not {p['path_id'] for p in h0} & {p['path_id'] for p in h1}
        and len({p['path_id'] for p in h0 + h1}) == 15, '⑰ 조각 0/2 · 1/2 — 겹치지 않고 합치면 15')
    mine, todo, own = neb_todo(ctx, R, meta, plan, 0, 1)
    cur = _Cur(R, 0, 1)
    run_neb(ctx, st, src, meta, plan, R, toy, 0, 1, todo, own, cur, log=lambda s: None)
    recs = neb_load(ctx, R, meta, plan)
    nbs = [r['neb'] for r in recs]
    chk(len(recs) == 15 and all(r['state'] == 'ok' for r in recs) and all(nb and nb['converged'] and nb['climb'] and nb['ci_ran']
                                                                          and nb['n_images_total'] == 9 and len(nb['segments']) == 2
                                                                          and nb['fmax_final'] <= st['fmax_eV_A'] for nb in nbs)
        and all(r['endpoints']['initial']['n_steps'] == 0 for r in recs) and all(r['profile']['n_peaks'] == 1 for r in recs),
        '⑰ 장난감 NEB 15 — 다 ok · 수렴 (fmax ≤ 0.03) · CI 단계 (로그 머리 둘) · 상 9 · 봉우리 하나 · 시작 끝점은 이미 이완 (0 걸음)')
    lg = open(os.path.join(R, 'neb', 'log', 'p01.log'), encoding='utf-8').read()
    cu = open(os.path.join(R, 'neb', 'cur.s0of1.txt'), encoding='utf-8').read()
    chk(sum(ln.split()[:1] == ['Step'] for ln in lg.splitlines()) == 2 and 'STAGE=NEB CI 켬' in cu and 'PATH=15 ' in cu,
        '⑰ FIRE 로그 (띠 · CI 머리 둘) · 조각 상태 파일 (지금 경로 · CI 켬)')
    chk(neb_todo(ctx, R, meta, plan, 0, 1)[1] == [], '⑰ 이어 돌기 — 같은 봉인 · 원자료 · 계획의 기록은 건너뜀 (남은 0)')
    po = os.path.join(R, 'neb', 'paths.s1of2.jsonl')
    open(po, 'w').write(json.dumps(dict(recs[0], manifest_sha256='f' * 64), ensure_ascii=False) + '\n')
    chk(stops(lambda: neb_load(ctx, R, meta, plan), '다른 봉인'), '⑰ 음성: 다른 봉인 경로 기록이 섞이면 멈춤')
    open(po, 'w').write(json.dumps(dict(recs[0], src_sums='0' * 64), ensure_ascii=False) + '\n')
    chk(stops(lambda: neb_load(ctx, R, meta, plan), '다른 계획 · 원자료'), '⑰ 음성: 다른 원자료의 경로 기록이 섞이면 멈춤')
    open(po, 'w').write(json.dumps(recs[0], ensure_ascii=False) + '\n')
    chk(stops(lambda: neb_load(ctx, R, meta, plan), '두 줄'), '⑰ 음성: 같은 경로 기록이 두 조각에 있으면 멈춤')
    open(po, 'w').write(json.dumps(recs[1], ensure_ascii=False)[:300])
    chk(len(neb_load(ctx, R, meta, plan, own=own)) == 15 and stops(lambda: neb_load(ctx, R, meta, plan), '잘렸다'),
        '⑰ 다른 조각의 잘린 마지막 줄은 그 파일에서만 건너뜀 · 음성: 회수 (own 없음) 는 멈춤')
    os.unlink(po)
    r0 = recs[0]
    for needle, bad, what in (
            ('상태 ok 와 표지', dict(r0, flags=['안장점 하나 아님']), 'ok 인데 표지가 있는'),
            ('이름표', dict(r0, hop=dict(r0['hop'], to=r0['hop']['to'] + 1)), '홉이 계획과 다른'),
            ('NEB 상 9', dict(r0, neb=dict(r0['neb'], energies_eV=r0['neb']['energies_eV'][:8])), '상 에너지가 8 개인'),
            ('곡선 판독', dict(r0, state='flagged', flags=['안장점 하나 아님'], reason='x'), '곡선 판독과 상태가 다른'),
            ('Li 가 아니다', dict(r0, moving_atom=0), '뛰는 원자가 Li 가 아닌'),
            ('geometry_hash', dict(r0, endpoints=dict(r0['endpoints'], final=dict(r0['endpoints']['final'], geometry_hash='0' * 64))),
             '끝점 해시가 좌표와 다른'),
            ('NEB 기록이 없다', dict(r0, neb=None), '끝점이 멀쩡한데 NEB 가 없는'),
            ('계획에 없는 경로', dict(r0, path_id='CuI:escape:0->1|x'), '계획에 없는 경로의'),
            ('셀 ≠ 봉인', dict(r0, cell_A=[[c + 0.01 for c in row] for row in r0['cell_A']]), '셀이 봉인과 다른'),
            ('끝점 이완이 미수렴인데', dict(r0, endpoints=dict(r0['endpoints'], final=dict(r0['endpoints']['final'], converged=False))),
             '끝점 이완 미수렴인데 ok 인'),
            ('site_reconstructed 표지', dict(r0, endpoints=dict(r0['endpoints'], final=dict(r0['endpoints']['final'],
                                                                                             site=dict(r0['endpoints']['final']['site'], reconstructed=True)))),
             '끝점 자리가 바뀌었는데 NEB 를 돌린'),
            ('NEB 미수렴 · 값 없는 상인데', dict(r0, neb=dict(r0['neb'], converged=False)), 'NEB 미수렴인데 ok 인'),
            ('벽시계', dict(r0, wall_s=None), '벽시계가 없는')):
        chk(stops(lambda: validate_neb_record(ctx, meta, {p['path_id']: p for p in plan['paths']}, bad, 't'), needle), f'⑰ 음성: {what} 기록 거부')
    # ⑱ 경로 하나 — 음성 (장난감 선택지)
    pz = next(p for p in plan['paths'] if p['family'] == 'Zr8c' and p['kind'] == 'escape'
              and p['from'] not in [src['w']['Zr8c']])
    ideal = lambda site: S._cell(3).Li[site].astype(float) @ np.linalg.inv(S._cell(3).L.astype(float)) @ ctx['cell_A']
    R2 = os.path.join(T, 'run2')
    os.makedirs(R2)
    chk(stops(lambda: run_path(ctx, st, src, meta, pz, _ToyHop(A=1.1), R2, '0/1', {}), '원자료 단일점'),
        '⑱ 음성: UMA 단일점 ≠ 원자료 단일점 (다른 계산기 · 구조) → 멈춤 (기록 없음)')
    st_short = dict(st, steps=40)

    def rp_try(*a):   # 경로 하나 — 기록 자체 검사 (Stop) 가 막으면 None (단언으로 빨강 · 예외 종료로 끝나지 않게)
        try:
            return run_path(*a)
        except Stop:
            return None
    rn = rp_try(ctx, st_short, src, meta, pz, _ToyHop(noise=0.3), R2, '0/1', {}) or {}
    chk(rn.get('state') == 'failed' and 'NEB 미수렴' in rn['reason'] and rn['neb'] and not rn['neb']['converged'] and rn['neb']['n_steps'] == 40
        and rn['profile']['KRA']['status'] == 'failed' and rn['profile']['KRA']['value'] is None,
        '⑱ NEB 미수렴 (장난감 noise · 걸음 40 = 설정이 준 걸음) → failed · 장벽 값 None (0 아님) · 곡선은 기록')
    rwide = run_path(ctx, dict(st, band_fmax_eV_A=0.5), src, meta, pz, toy, R2, '0/1', {})
    rnorm = next(r for r in recs if r['path_id'] == pz['path_id'])
    chk(rwide['state'] == 'ok' and rwide['neb']['segments'][0] < rnorm['neb']['segments'][0],
        '⑱ 띠 fmax 는 설정 (매니페스트 D02 글) 에서 넘긴다 — 0.5 로 주면 띠 단계가 짧아진다 (uma_neb 기본값에 기대지 않는다)')
    to_a = ideal(pz['from'])
    rp = rp_try(dict(ctx, steps=60), st, src, meta, pz, _ToyHop(push=(to_a, [2.0, 0.0, 0.0])), R2, '0/1', {}) or {}
    chk(rp.get('state') == 'failed' and '끝점 이완 미수렴 (끝' in rp['reason'] and rp['neb'] is None and not rp['endpoints']['final']['converged'],
        '⑱ 끝점 이완 미수렴 (장난감 push — 뛰어든 자리에 일정한 힘 · 이완 걸음 60) → failed · NEB 안 돌림')
    b = pz['to']
    vec = S._cell(3).mic_vec(S._cell(3).Li[pz['from']] - S._cell(3).Li[b])[0][0].astype(float)
    u = vec @ np.linalg.inv(S._cell(3).L.astype(float)) @ ctx['cell_A']
    rb = rp_try(ctx, st, src, meta, pz, _ToyHop(bump=to_a + 0.3 * u / np.linalg.norm(u)), R2, '0/1', {}) or {}
    chk(rb.get('state') == 'flagged' and rb['flags'] == ['site_reconstructed'] and rb['neb'] is None
        and rb['endpoints']['final']['site']['reconstructed'] and rb['endpoints']['final']['energy']['status'] == 'flagged'
        and rb['profile']['KRA']['status'] == 'undefined',
        '⑱ 뛰어든 Li 가 되밀림 (장난감 bump) → site_reconstructed 표지 · NEB 안 돌림 · 끝점 에너지는 기록 (표지) · 장벽 undefined')
    rb_bad = dict(rb, profile=dict(rb.get('profile') or {}, KRA=S.ok(1.0, 'eV')))
    chk(stops(lambda: validate_neb_record(ctx, meta, {pz['path_id']: pz}, rb_bad, 't'), 'NEB 를 안 돌렸는데'),
        '⑱ 음성: NEB 를 안 돌린 (자리 바뀜) 기록에 장벽 값이 있으면 거부')
    rm_ = rp_try(ctx, st, src, meta, pz, _ToyHop(mid=0.5), R2, '0/1', {}) or {}
    chk(rm_.get('state') == 'flagged' and rm_['flags'] == ['안장점 하나 아님'] and rm_['profile']['n_peaks'] == 2 and rm_['neb']['converged']
        and rm_['profile']['escape']['status'] == 'flagged', "⑱ 곡선 봉우리 둘 (장난감 mid) → '안장점 하나 아님' 표지 (값은 기록 · ok 아님)")
    # 실패 경로 — 적고 다음 경로로 (S0-1 U 단계와 같은 꼴 · 사용자 12-17) → 회수 C 가 E3 줄 · 고르기를 쓴 뒤 멈춘다
    R4 = os.path.join(T, 'run4')
    os.makedirs(os.path.join(R4, 'neb'))
    shutil.copyfile(os.path.join(R, 'neb_meta.json'), os.path.join(R4, 'neb_meta.json'))
    shutil.copyfile(os.path.join(R, 'neb_plan.json'), os.path.join(R4, 'neb_plan.json'))
    keep_rp = globals()['run_path']
    todo4 = [p for p in plan['paths'] if p['family'] == 'CuI']

    def rp_first_fails(ctx_, st_, src_, meta_, path_, calc_, *a, **k):   # 첫 경로만 NEB 미수렴 (장난감 noise · 40 걸음) · 나머지는 그대로
        if path_['idx'] == todo4[0]['idx']:
            return keep_rp(ctx_, st_short, src_, meta_, path_, _ToyHop(noise=0.3), *a, **k)
        return keep_rp(ctx_, st_, src_, meta_, path_, calc_, *a, **k)
    globals()['run_path'] = rp_first_fails
    try:
        try:
            nf4 = run_neb(ctx, st, src, meta, plan, R4, toy, 0, 1, todo4, os.path.join(R4, 'neb', 'paths.s0of1.jsonl'), log=lambda s: None)
        except Stop:
            nf4 = None
    finally:
        globals()['run_path'] = keep_rp
    L4 = [json.loads(x) for x in open(os.path.join(R4, 'neb', 'paths.s0of1.jsonl'), encoding='utf-8').read().splitlines()]
    chk(nf4 == 1 and [x['idx'] for x in L4] == [p['idx'] for p in todo4] and L4[0]['state'] == 'failed' and 'NEB 미수렴' in L4[0]['reason']
        and all(x['state'] == 'ok' for x in L4[1:]),
        '⑱ 경로가 failed (NEB 미수렴) 여도 그 줄을 적고 다음 경로로 간다 — 4 경로 다 기록 (failed 1 · ok 3)')
    R7 = os.path.join(T, 'run7')
    os.makedirs(os.path.join(R7, 'neb'))
    for fn in ('neb_meta.json', 'neb_plan.json'):
        shutil.copyfile(os.path.join(R, fn), os.path.join(R7, fn))
    open(os.path.join(R7, 'neb', 'paths.s1of2.jsonl'), 'w', encoding='utf-8').write(json.dumps(rn, ensure_ascii=False) + '\n')
    todo7 = [p for p in plan['paths'] if p['path_id'] != pz['path_id']][:2]
    try:
        nf7 = run_neb(ctx, st, src, meta, plan, R7, toy, 0, 2, todo7, os.path.join(R7, 'neb', 'paths.s0of2.jsonl'), log=lambda s: None)
    except Stop:
        nf7 = None
    chk(nf7 == 0 and len(open(os.path.join(R7, 'neb', 'paths.s0of2.jsonl'), encoding='utf-8').read().splitlines()) == 2,
        '⑱ 다른 조각의 failed 기록이 있어도 이 조각은 맡은 경로를 다 돈다 (멈추지 않는다)')
    R3 = os.path.join(T, 'run3')
    shutil.copytree(R, R3, ignore=shutil.ignore_patterns('neb_collect*'))
    p3 = os.path.join(R3, 'neb', 'paths.s0of1.jsonl')
    L3 = open(p3, encoding='utf-8').read().splitlines()
    L3 = [json.dumps(rn, ensure_ascii=False) if json.loads(x)['path_id'] == pz['path_id'] else x for x in L3]
    open(p3, 'w', encoding='utf-8').write('\n'.join(L3) + '\n')
    msg3 = []

    def col3():
        try:
            neb_collect(ctx, st, src, plan, meta, R3, log=lambda s: None)
        except Stop as e:
            msg3.append(str(e))
            raise
    e3p = os.path.join(R3, 'neb_collect', 'e3.json')
    chk(neb_todo(ctx, R3, meta, plan, 0, 1)[1] == [] and stops(col3, '실패 경로 1 (') and os.path.exists(e3p)
        and f"{pz['idx']} · {pz['path_id']} · NEB 미수렴" in msg3[0] and 'G0 ⑥ 고르기 됨' in msg3[0]
        and json.load(open(e3p))['failed_paths'] == [{'idx': pz['idx'], 'path_id': pz['path_id'], 'reason': rn['reason']}]
        and json.load(open(e3p))['families']['Zr8c']['E3_escape_min']['status'] == 'failed'
        and json.load(open(e3p))['g0_6_pick']['status'] == 'ok',
        '⑱ failed 기록은 다시 안 돈다 · 회수 C 는 E3 줄 (그 묶음 탈출 최소 = failed) · 고르기 (Zr = 4b · 됨) · 실패 목록을 쓴 뒤 멈춤 (경로 · 이유 · 고르기 됨)')
    tb3 = _tree_bytes(os.path.join(R3, 'neb_collect'))
    v3a = verdict(R3)
    chk(stops(col3, '실패 경로 1 (') and msg3[1] == msg3[0] and _tree_bytes(os.path.join(R3, 'neb_collect')) == tb3
        and v3a.startswith('판정 S0-3 멈춤 (사용자 결정) (경로 15/15 · 실패 1 ') and f"실패 경로 1 ({pz['idx']} · {pz['path_id']} · NEB 미수렴" in v3a
        and ' · G0 ⑥ 고르기 됨' in v3a and '기준 채움' not in v3a,
        '⑱ 다시 붙여도 같은 C 멈춤 (회수 그대로) · 판정 줄 = 멈춤 · 실패 경로 목록 · G0 ⑥ 고르기 됨 (멈춤 줄이 아직 없어도 기준 채움이 아니다)')
    open(os.path.join(R3, 'STOPPED.txt'), 'w').write(f'PHASE=C\n회수 — ⛔ {msg3[0]}\n')
    out3 = os.path.join(T, 'export3')
    st3 = export_s03(ctx, R3, out3, log=lambda s: None)
    chk(verdict(R3).startswith('판정 S0-3 멈춤 (사용자 결정) (경로 15/15 · 실패 1 ') and st3['collect'] and st3['g0_6_pick'] == 'ok'
        and os.path.exists(os.path.join(out3, 'STOPPED.txt')) and os.path.exists(os.path.join(out3, 'neb_collect', 'e3.json')),
        '⑱ C 에서 멈춘 런도 회수 묶음이 된다 (STOPPED · e3.json · 실패 기록이 같이 간다)')
    # ⑲ 회수
    e3 = neb_collect(ctx, st, src, plan, meta, R, log=lambda s: None)
    fam_esc = lambda f: [r for r in recs if r['family'] == f and r['kind'] == 'escape']
    zmin = min(fam_esc('Zr4b'), key=lambda r: (r['profile']['escape']['value'], r['idx']))
    cmin = min(fam_esc('CuI'), key=lambda r: (r['profile']['escape']['value'], r['idx']))
    pk = e3['g0_6_pick']
    chk(all(e3['families'][f]['E3_escape_min']['status'] == 'ok' and e3['families'][f]['E3_far_KRA']['status'] == 'ok' for f in VAC_FAMILIES)
        and pk['status'] == 'ok' and pk['zr_state'] == '4b' and pk['hops']['Zr']['path_id'] == zmin['path_id']
        and pk['hops']['CuI']['path_id'] == cmin['path_id'] and len(pk['hops']['Zr']['uma_escape_hops']) == 2
        and str(e3['families']['CuI']['hop_check_line']['E3_escape_min']).startswith('홉 수 검산'),
        '⑲ 회수 — E3 줄 3 묶음 ok · G0 ⑥ Zr = DFT 에서 낮은 상태 (장난감 4b) 의 가장 낮은 탈출 홉 · Cu/I 도 · 홉 수 검산 줄')
    by = {r['path_id']: r for r in recs}
    prof = {r['path_id']: r['profile'] for r in recs}
    p8 = g0_6_pick(dict(src, qe=dict(src['qe'], Zr8c_cstar=src['qe']['Zr4b_cstar'] - 1.0)), plan, by, prof)
    z8 = min(fam_esc('Zr8c'), key=lambda r: (r['profile']['escape']['value'], r['idx']))
    chk(p8['status'] == 'ok' and p8['zr_state'] == '8c' and p8['hops']['Zr']['path_id'] == z8['path_id'],
        '⑲ G0 ⑥ — DFT 에서 8c 가 낮으면 Zr8c 의 가장 낮은 탈출 홉 (상태를 DFT 단일점이 고른다)')
    said = []
    neb_collect(ctx, st, src, plan, meta, R, log=said.append)
    sm = os.path.join(R, 'neb_collect', 'summary.txt')
    sm0 = open(sm).read()
    open(sm, 'a').write('x\n')
    chk(any('같다' in x for x in said) and stops(lambda: neb_collect(ctx, st, src, plan, meta, R, log=lambda s: None), '다시 만든 것과 다르다'),
        '⑲ 회수 다시 — 같으면 그대로 · 음성: 다르면 멈춤 (섞지 않는다)')
    open(sm, 'w').write(sm0)
    shutil.rmtree(os.path.join(R, 'neb_collect.tmp'), ignore_errors=True)
    R5 = os.path.join(T, 'run5')
    shutil.copytree(R, R5, ignore=shutil.ignore_patterns('neb_collect*'))
    p5 = os.path.join(R5, 'neb', 'paths.s0of1.jsonl')
    L5 = [json.loads(x) for x in open(p5, encoding='utf-8').read().splitlines()]
    t5 = next(x for x in L5 if x['path_id'] == zmin['path_id'])
    E5 = list(t5['neb']['energies_eV'])
    E5[4] = E5[0] + 0.05                       # 가운데 골 → 봉우리 둘 (기록과 판독을 같이 맞춘다)
    t5['neb']['energies_eV'] = E5
    t5['profile'] = _clean_profile(path_profile(t5['neb'], t5['moving_atom'], t5['cell_A'], t5['near'], t5['symbols'],
                                                t5['endpoints']['initial']['positions_A'], t5['endpoints']['final']['positions_A']))
    t5.update(state='flagged', flags=['안장점 하나 아님'], reason='; '.join(t5['profile']['reasons']))
    open(p5, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in L5))
    chk(stops(lambda: neb_collect(ctx, st, src, plan, meta, R5, log=lambda s: None), 'G0 ⑥ 고르기 불가')
        and json.load(open(os.path.join(R5, 'neb_collect', 'e3.json')))['g0_6_pick']['status'] == 'impossible'
        and json.load(open(os.path.join(R5, 'neb_collect', 'e3.json')))['families']['Zr4b']['E3_escape_min']['status'] == 'flagged',
        "⑲ 음성: 고른 Zr 상태의 탈출 홉에 '안장점 하나 아님' → G0 ⑥ 고르기 불가 · 멈춤 (E3 줄은 남김 · 탈출 최소 = 표지)")
    open(os.path.join(R5, 'STOPPED.txt'), 'w').write('PHASE=C\n회수 — G0 ⑥ 고르기 불가 (시험)\n')
    chk('S0-3 멈춤 (사용자 결정)' in verdict(R5) and 'G0 ⑥ 고르기 불가' in verdict(R5) and '안장점 하나 아님 1' in verdict(R5),
        '⑲ 판정 줄 — 고르기 불가로 멈추면 S0-3 멈춤 · 표지 셈 · 멈춘 자리')
    R9 = os.path.join(T, 'run9')
    shutil.copytree(R, R9, ignore=shutil.ignore_patterns('neb_collect*'))
    rz = rp_try(ctx, st_short, src, meta, next(p for p in plan['paths'] if p['path_id'] == zmin['path_id']), _ToyHop(noise=0.3), R2, '0/1', {}) or {}
    p9 = os.path.join(R9, 'neb', 'paths.s0of1.jsonl')
    L9 = [json.dumps(rz, ensure_ascii=False) if json.loads(x)['path_id'] == zmin['path_id'] else x for x in open(p9, encoding='utf-8').read().splitlines()]
    open(p9, 'w', encoding='utf-8').write('\n'.join(L9) + '\n')
    msg9 = []
    try:
        neb_collect(ctx, st, src, plan, meta, R9, log=lambda s: None)
    except Stop as e:
        msg9.append(str(e))
    e39 = os.path.join(R9, 'neb_collect', 'e3.json')
    chk(rz.get('state') == 'failed' and msg9 and msg9[0].startswith('실패 경로 1 (') and 'G0 ⑥ 고르기 불가' in msg9[0] and os.path.exists(e39)
        and json.load(open(e39))['g0_6_pick']['status'] == 'impossible' and ' · G0 ⑥ 고르기 불가' in verdict(R9),
        '⑲ 고른 Zr 상태 (4b) 의 탈출 홉이 failed → 회수는 쓰고 멈춤 · 멈춤 줄 · 판정 줄에 G0 ⑥ 고르기 불가')
    R6 = os.path.join(T, 'run6')
    shutil.copytree(R, R6, ignore=shutil.ignore_patterns('neb_collect*'))
    p6 = os.path.join(R6, 'neb', 'paths.s0of1.jsonl')
    L6 = open(p6, encoding='utf-8').read().splitlines()
    open(p6, 'w', encoding='utf-8').write('\n'.join(L6[:-1]) + '\n')
    chk(stops(lambda: neb_collect(ctx, st, src, plan, meta, R6, log=lambda s: None), '기록 없는 경로 1/15'),
        '⑲ 음성: 기록 수 ≠ 계획 (14/15) → 회수 멈춤')
    L6b = [json.loads(x) for x in L6]
    L6b[2]['profile']['KRA']['value'] += 0.01
    open(p6, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in L6b))
    chk(stops(lambda: neb_collect(ctx, st, src, plan, meta, R6, log=lambda s: None), '다시 셈'),
        '⑲ 음성: 기록된 곡선 판독이 기록 값으로 다시 센 것과 다르면 멈춤')
    chk(verdict(R).startswith('판정 S0-3 기준 채움 (경로 15/15 · 실패 0 · 표지 0') and 'G0 ⑥ 고르기 됨' in verdict(R),
        '⑲ 판정 줄 — S0-3 기준 채움 · G0 ⑥ 고르기 됨 · G0 숫자 판정은 아직')
    R8 = os.path.join(T, 'run8')
    shutil.copytree(R, R8)
    open(os.path.join(R8, 'STOPPED.txt'), 'w').write('PHASE=CHECK\nGPU 가 비지 않았다 (시험 — 앞 런의 회수는 그대로)\n')
    v7 = verdict(R8)
    chk(v7.startswith('판정 S0-3 멈춤 (사용자 결정) (경로 15/15') and '기준 채움' not in v7 and '고르기 불가' not in v7 and v7.endswith('(시험 — 앞 런의 회수는 그대로)'),
        '⑲ 판정 줄 — 앞 런의 회수 (고르기 됨) 가 있어도 이번 런이 멈췄으면 S0-3 멈춤 (멈춤이 이긴다)')
    # ⑳ 내보내기 · 잘린 줄
    out = os.path.join(T, 'export')
    gate_line = "2026-12-17 10:00:00\tCHECK\tGPU 프로세스별 조회 막힘 → 합계 3817 MiB · 사용률 18/20/13 % 로 판단 (사용자 12-17 '합계와 사용률')\n"
    open(os.path.join(R, 'gpu_gate.txt'), 'w', encoding='utf-8').write(gate_line)
    stx = export_s03(ctx, R, out, log=lambda s: None)
    allf = [os.path.join(dp, fn) for dp, _, fns in os.walk(out) for fn in fns]
    leak = [p for p in allf if not p.endswith('.gz') and (tmp in open(p, encoding='utf-8', errors='replace').read()
                                                       or os.path.expanduser('~') + os.sep in open(p, encoding='utf-8', errors='replace').read())]
    with gzip.open(os.path.join(out, 'neb', 'records.jsonl.gz'), 'rt', encoding='utf-8') as fh:
        n_gz = len(fh.read().splitlines())
    chk(stx['collect'] and stx['g0_6_pick'] == 'ok' and n_gz == 15 and not leak
        and all(S._sha256_file(os.path.join(out, ln.split('  ', 1)[1])) == ln.split('  ', 1)[0] for ln in open(os.path.join(out, 'SHA256SUMS')).read().splitlines())
        and os.path.exists(os.path.join(out, 'neb', 'images.extxyz.gz')) and os.path.exists(os.path.join(out, 'neb_collect', 'e3.json'))
        and len(glob.glob(os.path.join(out, 'neb', 'logs', 'p*.log'))) == 15
        and open(os.path.join(out, 'gpu_gate.txt'), encoding='utf-8').read() == gate_line,
        '⑳ 내보내기 — 경로 기록 15 (gz) · 상 구조 · FIRE 로그 15 · neb_collect · GPU 문 기록 (막힌 갈래 한 줄) · SHA256SUMS 맞음 · 홈 · tmp 경로 없음')
    chk(stops(lambda: export_s03(ctx, R, out, log=lambda s: None), '덮어쓰지 않는다'), '⑳ 음성: 내보낼 폴더가 있으면 덮어쓰지 않는다')
    pr = os.path.join(R, 'neb', 'paths.s0of1.jsonl')
    pr0 = open(pr, encoding='utf-8').read()
    Lr = [json.loads(x) for x in pr0.splitlines()]
    Lr[0]['wall_s'] += 1.0
    open(pr, 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in Lr))
    chk(stops(lambda: export_s03(ctx, R, os.path.join(T, 'export_bad'), log=lambda s: None), '판정 뒤에')
        and not os.path.exists(os.path.join(T, 'export_bad')), '⑳ 음성: 회수 판정 뒤에 경로 기록이 바뀌면 내보내지 않는다')
    open(pr, 'w', encoding='utf-8').write(pr0)
    with open(pr, 'a', encoding='utf-8') as fh:
        fh.write(json.dumps(recs[3], ensure_ascii=False)[:250])
    chk(stops(lambda: neb_todo(ctx, R, meta, plan, 0, 1), '잘렸다'), '⑳ 음성: 자기 조각 파일의 잘린 줄 → 멈춤 (그 뒤에 덧붙이지 않는다)')
    mv = fix_tail(R, log=lambda s: None)
    chk(mv == [('paths.s0of1.jsonl', 250)] and len(neb_load(ctx, R, meta, plan)) == 15, '⑳ fix-tail — 경로 기록의 잘린 꼬리도 .torn 으로 (15 줄은 그대로)')
    chk(stops(lambda: export_s03(ctx, os.path.join(T, 'none2'), os.path.join(T, 'export_none'), log=lambda s: None), 'CHECK 에서 멈춘'),
        '⑳ 음성: neb_meta 없는 (CHECK 에서 멈춘) 폴더는 내보내지 않는다')
    Rm = os.path.join(T, 'run_mode')
    os.makedirs(Rm)
    open(os.path.join(Rm, 'run.mode'), 'w').write('S03\n')
    open(os.path.join(Rm, 'STOPPED.txt'), 'w').write('PHASE=CHECK\n구동기 check — 시험\n')
    chk(is_s03_run(Rm) and verdict(Rm).startswith('판정 S0-3 멈춤 (사용자 결정) (경로 0/?') and not is_s03_run(T),
        '⑳ 판정 줄 — CHECK 에서 멈춘 S0-3 폴더 (run.mode 만) 도 S0-3 판정 줄 · 다른 폴더는 S0-3 아님')



# ---------------------------------------------------------------- S0-4 · S0-5 시험 대역 (가짜 pw.x relax · neb.x · S0-3 원자료 — selftest · 블록 시험)
def _neb_in(text):
    """neb.in (neutral_cell_inputs 'neb_noci' · 'neb_ci' 꼴) → prefix · CI · restart · nstep_path · 상 수 · 원자 · 두 끝 좌표 · 셀."""
    L = text.splitlines()

    def kv(name):
        mm = re.search(rf"^\s*{name}\s*=\s*'?([^'\s]+)'?\s*$", text, re.M)
        return mm.group(1) if mm else None
    nat = int(kv('nat'))

    def block(tag):
        i = L.index(tag)
        j = next(k for k in range(i, len(L)) if L[k].strip() == 'ATOMIC_POSITIONS angstrom')
        rows = [ln.split() for ln in L[j + 1:j + 1 + nat]]
        return [r[0] for r in rows], [[float(x) for x in r[1:4]] for r in rows]
    syms, P0 = block('FIRST_IMAGE')
    _, P1 = block('LAST_IMAGE')
    i = L.index('CELL_PARAMETERS angstrom')
    cell = [[float(t) for t in L[i + 1 + k].split()] for k in range(3)]
    return {'prefix': kv('prefix'), 'ci': kv('CI_scheme'), 'restart': kv('restart_mode'), 'nstep_path': int(kv('nstep_path')),
            'n_images': int(kv('num_of_images')), 'path_thr': float(kv('path_thr')), 'nat': nat, 'symbols': syms,
            'first': P0, 'last': P1, 'cell': cell}


def _fake_pw_head(prog, cell, syms, pos, *, version='7.4.1', gpu=True, nstep=50, restart_prefix=None, ram='11.20 GB', nk=14, cell_shift=False):
    cell = np.asarray(cell, float)
    alat = float(np.linalg.norm(cell[0])) / S.BOHR_TO_A
    L = ['', f'     Program {prog} v.{version} starts on 17Dec2026 at 10: 0: 0 ', '',
         '     This program is part of the open-source Quantum ESPRESSO suite', '',
         '     bravais-lattice index     =            0', f'     lattice parameter (alat)  = {alat:12.4f}  a.u.',
         f'     number of atoms/cell      = {len(syms):12d}', '     kinetic-energy cutoff     =      60.0000  Ry']
    if nstep is not None:
        L.append(f'     nstep                     = {nstep:12d}')
    L.append('')
    if gpu:
        L += ['', '     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank', '']
    L += [f'     celldm(1)={alat:11.6f}  celldm(2)=   0.000000  celldm(3)=   0.000000', '',
          '     crystal axes: (cart. coord. in units of alat)']
    for i in range(3):
        v = cell[i] / (alat * S.BOHR_TO_A) + (np.array([0.001, 0.0, 0.0]) if (cell_shift and i == 0) else 0.0)
        L.append(f'               a({i + 1}) = ( {v[0]:10.6f} {v[1]:10.6f} {v[2]:10.6f} )  ')
    L += ['', '     site n.     atom                  positions (alat units)']
    for i, (s, p) in enumerate(zip(syms, np.asarray(pos, float))):
        t = p / (alat * S.BOHR_TO_A)
        L.append(f'     {i + 1:5d}           {s:2s}  tau({i + 1:4d}) = ( {t[0]:11.7f}  {t[1]:11.7f}  {t[2]:11.7f}  )')
    L += ['', f'     number of k points= {nk:5d}  gaussian smearing, width (Ry)=  0.0050', '',
          f'     Estimated max dynamical RAM per process >      {ram}', '']
    if restart_prefix:
        L += ['     Atomic positions and unit cell read from directory:', f'     ./tmp/{restart_prefix}.save/', '']
    return L


def _fake_force_stress(syms, P_kbar=-1.23, drop_force=False, no_stress=False):
    types = {s: k + 1 for k, s in enumerate(sorted(set(syms)))}
    L = ['', '     Forces acting on atoms (cartesian axes, Ry/au):', '']
    for i, s in enumerate(syms[:-1] if drop_force else syms):
        f = 0.0004 * ((i % 3) - 1)
        L.append(f'     atom {i + 1:4d} type {types[s]:2d}   force = {f:14.8f}{-f:14.8f}{0.0:14.8f}')
    L += ['', '     Total force =     0.000900     Total SCF correction =     0.000010', '']
    if no_stress:
        return L
    L += ['     Computing stress (Cartesian axis) and pressure', '',
          f'          total   stress  (Ry/bohr**3)                   (kbar)     P= {P_kbar:12.2f}',
          f'  -0.00000836   0.00000000   0.00000000 {P_kbar:15.2f} {0.0:11.2f} {0.0:11.2f}',
          f'   0.00000000  -0.00000836   0.00000000 {0.0:15.2f} {P_kbar:11.2f} {0.0:11.2f}',
          f'   0.00000000   0.00000000  -0.00000836 {0.0:15.2f} {0.0:11.2f} {P_kbar:11.2f}', '']
    return L


def _fake_relax_plan(inp, mode='conv', n_scf=4, disp=0.002):
    """가짜 relax 의 걸음마다 좌표 · 마지막 좌표 (시작 + 작은 변위 · mode 'site' 면 도펀트를 1.6 Å 옮김)."""
    P0 = np.asarray(inp['positions'], float)
    d = np.zeros_like(P0)
    d[:, 0] = disp * np.array([(i % 3) - 1 for i in range(len(P0))], float)
    if mode == 'site':
        k = next(i for i, s in enumerate(inp['symbols']) if s not in ('Li', 'S'))
        d[k] = [1.6, 0.0, 0.0]
    return [P0 + d * (s / max(1, n_scf - 1)) for s in range(n_scf)]


def _fake_relax_events(inp, *, e_first_Ry=-2500.0, mode='conv', n_scf=4, start=0, restart=False, version='7.4.1', gpu=True,
                       nstep=50, final_mismatch=False, scf_noconv_at=1, cell_shift=False, drop_force=False, no_stress=False, no_jobdone=False):
    """가짜 pw.x relax 출력 — ('text', 줄들) · ('step', s) (이온 걸음 s 의 끝 · 저장 · EXIT 볼 자리) · ('crash',) 를 차례로 낸다.
    mode: conv · exhaust · scf_noconv · bfgs_failed · nogpu (머리 뒤 바로 끊김) · nogpu_run (CPU 빌드처럼 GPU 줄 없이 계속 돈다 — 러너가 보고 끊는지 보는 블록 시험용) ·
    crash · oom · site · sp_off (첫 SCF 를 0.01 Ry 옮김)."""
    syms, cell, pf = inp['symbols'], inp['cell'], inp['prefix']
    path = _fake_relax_plan(inp, mode, n_scf)
    e0 = e_first_Ry + (0.01 if mode == 'sp_off' else 0.0)
    yield ('text', _fake_pw_head('PWSCF', cell, syms, path[start], version=version, gpu=gpu and mode not in ('nogpu', 'nogpu_run'), nstep=nstep,
                                 restart_prefix=pf if restart else None, cell_shift=cell_shift))
    if mode == 'nogpu':
        yield ('step', start)
        yield ('crash',)
        return
    for s in range(start, n_scf):
        L = [f'     iteration #{it:3d}     ecut=    60.00 Ry     beta= 0.30' for it in (1, 2, 3)]
        if mode == 'scf_noconv' and s == scf_noconv_at:
            yield ('text', L + ['', '     convergence NOT achieved after 200 iterations: stopping', '',
                                '     PWSCF        :  0h 1m 2.00s CPU  0h 1m 2.00s WALL', '', '   JOB DONE.'])
            yield ('end',)
            return
        if mode == 'crash' and s == start + 1:
            yield ('text', L)
            yield ('crash',)
            return
        if mode == 'oom' and s == start + 1:
            yield ('text', L + ['', ' %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%',
                                '     Error in routine cdiaghg (1):', '     CUDA_ERROR_OUT_OF_MEMORY',
                                ' %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%'])
            yield ('crash',)
            return
        e = e0 - 0.0005 * s
        L += ['', f'!    total energy              = {e:17.8f} Ry', '     estimated scf accuracy    <          8.0E-09 Ry', '',
              '     convergence has been achieved in   3 iterations']
        last = s == n_scf - 1
        L += _fake_force_stress(syms, drop_force=drop_force and last, no_stress=no_stress and last)
        if mode == 'exhaust' and s == min(n_scf - 1, start + 2):
            yield ('text', L + ['     The maximum number of steps has been reached.', '', '     End of BFGS Geometry Optimization', '',
                                '     PWSCF        :  0h 1m 2.00s CPU  0h 1m 2.00s WALL', '', '   JOB DONE.'])
            yield ('end',)
            return
        if mode == 'bfgs_failed' and s == min(n_scf - 1, start + 2):
            yield ('text', L + ['     bfgs failed after   2 scf cycles and   1 bfgs steps', '', '   JOB DONE.'])
            yield ('end',)
            return
        if not last or mode in ('exhaust', 'bfgs_failed'):
            L += ['     BFGS Geometry Optimization', f'     number of scf cycles    = {s + 1:3d}', f'     number of bfgs steps    = {s:3d}', '',
                  'ATOMIC_POSITIONS (angstrom)']
            L += [f'{sy:2s} {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}' for sy, p in zip(syms, path[min(s + 1, n_scf - 1)])]
            L += ['', '', f'     Writing config-only to output data dir ./tmp/{pf}.save/ :', '']
            yield ('text', L)
            yield ('step', s)
            continue
        fe = e + (0.001 if final_mismatch else 0.0)
        L += [f'     bfgs converged in {s + 1:3d} scf cycles and {s:3d} bfgs steps', '     (criteria: energy <  1.0E-04 Ry, force <  1.0E-03 Ry/Bohr)',
              '', '     End of BFGS Geometry Optimization', '', f'     Final energy             = {fe:18.10f} Ry', '',
              f'     File ./tmp/{pf}.bfgs deleted, as requested', 'Begin final coordinates', '', 'ATOMIC_POSITIONS (angstrom)']
        L += [f'{sy:2s} {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}' for sy, p in zip(syms, path[-1])]
        L += ['End final coordinates', '', '', '', f'     Writing all to output data dir ./tmp/{pf}.save/ :', '',
              '     PWSCF        :  0h 3m 4.00s CPU  0h 3m 5.00s WALL', '']
        if not no_jobdone:
            L += ['=------------------------------------------------------------------------------=', '   JOB DONE.',
                  '=------------------------------------------------------------------------------=']
        yield ('text', L)
        yield ('end',)
        return


def _fake_relax_text(inp, stop_after=None, **kw):
    """가짜 relax 출력 한 조각 (글) — stop_after = 그 걸음 끝에서 EXIT 로 깨끗이 멈춤."""
    out = []
    for ev in _fake_relax_events(inp, **kw):
        if ev[0] == 'text':
            out += ev[1]
        elif ev[0] == 'step' and stop_after is not None and ev[1] == stop_after:
            out += ['', '     Program stopped by user request', '', '   JOB DONE.']
            break
    return '\n'.join(out) + '\n'


def _neb_energies(pf, n, mode, base=-5600.0):
    t = np.linspace(0.0, 1.0, n)
    ea = 0.40 if 'zr' in pf else 0.30
    E = base + ea * np.sin(np.pi * t) ** 2 + 0.02 * t
    if mode == 'twopeak':
        E = E - 0.7 * ea * np.exp(-((t - 0.5) / 0.12) ** 2)
    return [float(x) for x in E]


def _fake_neb_path_text(it, nstep, P, E):
    L = ['RESTART INFORMATION', f'{it:8d}', f'{nstep:8d}', '       0', 'NUMBER OF IMAGES', f'{len(P):4d}', 'APPLY CONSTANT BIAS', 'F',
         'ENERGIES, POSITIONS AND GRADIENTS']
    for i, (p, e) in enumerate(zip(P, E)):
        L += [f'Image: {i + 1:4d}', f'{e / HA_EV:20.10f}']
        for x in np.asarray(p, float) / S.BOHR_TO_A:
            L.append(f'{x[0]:20.12f}{x[1]:20.12f}{x[2]:20.12f}{0.0:20.12f}{0.0:20.12f}{0.0:20.12f}' + ('  1  1  1' if i == 0 else ''))
    return '\n'.join(L) + '\n'


def _fake_neb_head(cfg, version='7.4.1'):
    return ['', f'     Program NEB v.{version} starts on 17Dec2026 at 10: 0: 0 ', '', '     Parsing file: neb.in', '',
            '     string_method                 =    neb',
            f"     restart_mode                  =    {cfg['restart']}", '     opt_scheme                    =    broyden',
            f"     num_of_images                 =    {cfg['n_images']}", f"     nstep_path                    =    {cfg['nstep_path']}",
            f"     CI_scheme                     =    {cfg['ci']}", '     first_last_opt                =    F',
            f"     path_thr                      =    {cfg['path_thr']:.4f} eV / A", '']


def _fake_neb_iter(cfg, it, E, mode, converged):
    """neb.x 반복 하나의 출력 줄 (이미지 표 · CI · 수렴)."""
    n = cfg['n_images']
    L = [f'     ------------------------------ iteration {it:3d} ------------------------------', '']
    for i in range(1 if it == 1 else 2, n + 1 if it == 1 else n):
        L.append(f'     tcpu = {10.0 * i:8.1f}    self-consistency for image {i:3d}')
    err = (0.5 * cfg['path_thr']) if converged else (2.0 * cfg['path_thr'])
    L += ['', f'     activation energy (->) = {max(E) - E[0]:10.6f} eV', f'     activation energy (<-) = {max(E) - E[-1]:10.6f} eV', '',
          '     image        energy (eV)        error (eV/A)        frozen', '']
    for i, e in enumerate(E):
        L.append(f'     {i + 1:5d} {e:18.7f} {err:19.6f}            {"T" if i in (0, n - 1) else "F"}')
    if cfg['ci'] == 'auto':
        L += ['', f'     climbing image = {int(np.argmax(E)) + 1:2d}']
    L += ['', '     path length          =  5.156 bohr', '     inter-image distance =  0.859 bohr', '']
    if converged:
        L += ['     ---------------------------------------------------------------------------', '',
              f'     neb: convergence achieved in {it:3d} iterations', '']
    return L


def _fake_neb_images(cfg):
    a, b = np.asarray(cfg['first'], float), np.asarray(cfg['last'], float)
    n = cfg['n_images']
    return [a + (b - a) * (i / (n - 1)) for i in range(n)]


def _fake_image_out(D, pf, i, cfg, P, e, gpu=True):
    d = os.path.join(D, 'tmp', f'{pf}_{i}')
    os.makedirs(d, exist_ok=True)
    L = _fake_pw_head('PWSCF', cfg['cell'], cfg['symbols'], P, gpu=gpu, nstep=None)
    L += [f'!    total energy              = {e / RY_EV:17.8f} Ry', '']
    open(os.path.join(d, 'PW.out'), 'w', encoding='utf-8').write('\n'.join(L) + '\n')


def _fake_neb_files(D, text, *, mode='conv', iters=3, stop=None, write=print, version='7.4.1'):
    """가짜 neb.x 한 번 (no-CI 또는 CI · restart 면 .path 의 반복에서 잇는다) — 상 PW.out · .path 를 쓰고 출력 줄을 write 로 낸다.
    → 끝 꼴 'conv' · 'maxsteps' · 'stopped' · 'crash'. mode: conv · twopeak · maxsteps · nogpu · crash."""
    cfg = _neb_in(text)
    pf = cfg['prefix']
    write('\n'.join(_fake_neb_head(cfg, version)))
    it0 = 0
    if cfg['restart'] == 'restart':
        try:
            it0 = parse_neb_path(open(os.path.join(D, pf + '.path'), encoding='utf-8').read())['istep']
        except (OSError, ValueError):
            write('     Error in routine read_restart (1):\n     restart file not found\n')
            return 'error'
    P = _fake_neb_images(cfg)
    E = _neb_energies(pf, cfg['n_images'], mode)
    for it in range(it0 + 1, cfg['nstep_path'] + 1):
        for i in (range(1, cfg['n_images'] + 1) if it == 1 else range(2, cfg['n_images'])):
            _fake_image_out(D, pf, i, cfg, P[i - 1], E[i - 1], gpu=mode != 'nogpu')
        if mode == 'nogpu':
            return 'crash'
        if mode == 'crash' and it == it0 + 2:
            return 'crash'
        conv = mode != 'maxsteps' and ((cfg['ci'] == 'auto' and it >= it0 + 1) or (cfg['ci'] != 'auto' and it >= iters))
        write('\n'.join(_fake_neb_iter(cfg, it, E, mode, conv)))
        open(os.path.join(D, pf + '.path'), 'w', encoding='utf-8').write(_fake_neb_path_text(it, cfg['nstep_path'], P, E))
        if conv:
            write('     NEB          :  0h 5m 1.00s CPU  0h 5m 2.00s WALL\n\n   JOB DONE.\n')
            return 'conv'
        if stop is not None and stop(it):
            write('\n     Program stopped by user request\n\n   JOB DONE.\n')
            return 'stopped'
    write('     NEB          :  0h 5m 1.00s CPU  0h 5m 2.00s WALL\n\n   JOB DONE.\n')
    return 'maxsteps'


def _fake_modes(var):
    """FAKE_QE_MODE='prefix=mode,…' → {prefix: mode}."""
    out = {}
    for t in (os.environ.get(var) or '').split(','):
        if '=' in t:
            k, v = t.split('=', 1)
            out[k.strip()] = v.strip()
    return out


def _fake_qe_main(argv):
    """시험 대역 — 가짜 pw.x · neb.x 프로세스 (블록 · 러너 시험용 · QE · GPU 없음). argv = ['pw'|'neb', QE 인자 …].
    표준 출력에 QE 꼴 줄을 걸음마다 내고 (FAKE_QE_DT 초 쉼) · 걸음 사이에 <prefix>.EXIT (작업 폴더 · tmp/) 를 보면 깨끗이 멈춘다 (종료 255) ·
    relax 는 걸음마다 tmp/<prefix>.save/data-file-schema.xml · tmp/<prefix>.fake (걸음) 를 쓰고 restart 면 거기서 잇는다.
    FAKE_QE_MODE · FAKE_NEB_MODE = 'prefix=mode,…' · FAKE_QE_SP = {prefix: 첫 SCF eV} JSON 파일 · FAKE_QE_NSCF · FAKE_NEB_ITERS ·
    FAKE_QE_LOG = 부를 때마다 한 줄 (종류 · prefix · mode · restart) 을 덧붙일 파일."""
    kind, args = argv[0], argv[1:]
    inp = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ('-in', '-inp', '-input', '-i')), None)
    text = open(inp, encoding='utf-8').read() if inp and os.path.exists(inp) else ''
    dt = float(os.environ.get('FAKE_QE_DT', '0.05'))

    def out(s):
        sys.stdout.write(s + ('' if s.endswith('\n') else '\n'))
        sys.stdout.flush()

    def exit_req(pf):
        return any(os.path.exists(p) for p in (pf + '.EXIT', os.path.join('tmp', pf + '.EXIT')))
    if not text.strip():
        out(f"\n     Program {'NEB' if kind == 'neb' else 'PWSCF'} v.7.4.1 starts on 17Dec2026 at 10: 0: 0 \n")
        out('     Error in routine read_namelists (1):\n     empty input\n')
        return 1
    log = os.environ.get('FAKE_QE_LOG')
    if kind == 'neb':
        cfg = _neb_in(text)
        mode = _fake_modes('FAKE_NEB_MODE').get(cfg['prefix'], 'conv')
        if log:
            open(log, 'a').write(f"neb {cfg['prefix']} {cfg['ci']} {cfg['restart']} {mode}\n")
        if mode == 'hang':
            out('\n'.join(_fake_neb_head(cfg)))
            while not exit_req(cfg['prefix']):
                time.sleep(dt)
            out('\n     Program stopped by user request\n\n   JOB DONE.\n')
            return 255
        def w(s):
            out(s)
            time.sleep(dt)
        how = _fake_neb_files('.', text, mode=mode, iters=int(os.environ.get('FAKE_NEB_ITERS', '3')), write=w,
                              stop=lambda it: exit_req(cfg['prefix']))
        return {'conv': 0, 'maxsteps': 0, 'stopped': 255, 'crash': 1, 'error': 1}[how]
    inp_d = parse_scf_in(text)
    pf = inp_d['prefix']
    mode = _fake_modes('FAKE_QE_MODE').get(pf, 'conv')
    restart = bool(re.search(r"restart_mode\s*=\s*'restart'", text))
    if log:
        open(log, 'a').write(f"pw {pf} {mode} {'restart' if restart else 'fresh'}\n")
    sp = {}
    if os.environ.get('FAKE_QE_SP'):
        sp = json.load(open(os.environ['FAKE_QE_SP'], encoding='utf-8'))
    e1 = (sp.get(pf, -2500.0 * RY_EV)) / RY_EV
    n_scf = int(os.environ.get('FAKE_QE_NSCF', '4'))
    state = os.path.join('tmp', pf + '.fake')
    start = 0
    if restart:
        try:
            start = int(open(state).read().split()[0]) + 1
        except (OSError, ValueError, IndexError):
            out('     Error in routine read_file (1):\n     restart: no save\n')
            return 1
    if mode == 'hang':
        out('\n'.join(_fake_pw_head('PWSCF', inp_d['cell'], inp_d['symbols'], inp_d['positions'])))
        while not exit_req(pf):
            time.sleep(dt)
        out('\n     Program stopped by user request\n\n   JOB DONE.\n')
        return 255
    for ev in _fake_relax_events(inp_d, e_first_Ry=e1, mode=mode, n_scf=n_scf, start=start, restart=restart):
        if ev[0] == 'text':
            out('\n'.join(ev[1]))
            time.sleep(dt)
        elif ev[0] == 'step':
            os.makedirs(os.path.join('tmp', pf + '.save'), exist_ok=True)
            open(os.path.join('tmp', pf + '.save', 'data-file-schema.xml'), 'w').write('<fake/>\n')
            open(state, 'w').write(f'{ev[1]}\n')
            time.sleep(dt)
            if exit_req(pf):
                out('\n     Program stopped by user request\n\n   JOB DONE.\n')
                return 255
        elif ev[0] == 'crash':
            return 1
    return 0


def _fake_s0_se(ctx, out, calc):
    """시험 대역 — _fake_s0_src 묶음에 Se_cstar 앞방향 행 + qe_collect Se_cstar 를 더한다 (S0-4 E4_Se 용) → 새 SHA256SUMS 의 sha256."""
    oid = expected_orbits('Se')[0]
    x, v = orbit_xv('Se', oid)
    rec = relax_one(ctx, calc, 'Se', oid, x, v, 'enum', 'fake')
    row = forward_row(ctx, calc, 'Se_cstar', 'Se', 'cstar', rec)
    fj = os.path.join(out, 'picks', 'forward', 'Se_cstar.json')
    _write_json(fj, row)
    ix = _read_json(os.path.join(out, 'picks', 'index.json'))
    ix['roles'].append({'role': 'Se_cstar', 'geometry_hash': row['geometry_hash'], 'forward_json_sha256': S._sha256_file(fj)})
    _write_json(os.path.join(out, 'picks', 'index.json'), ix)
    pk = _read_json(os.path.join(out, 'picks', 'picks.json'))
    pk['cstar']['Se'] = oid
    _write_json(os.path.join(out, 'picks', 'picks.json'), pk)
    qc = _read_json(os.path.join(out, 'collect', 'qe_collect.json'))
    e = row['uma']['energy_sp_eV'] - 1000.0
    qc['roles']['Se_cstar'] = {'role': 'Se_cstar', 'energy_Ry': e / RY_EV, 'energy_eV': e, 'geometry_hash': row['geometry_hash'],
                               'scf_out_sha256': '0' * 64}
    _write_json(os.path.join(out, 'collect', 'qe_collect.json'), qc)
    return resum(out)


def _fake_s03_raw(ctx, src_dir, src_sums, out, calc):
    """시험 대역 — 장난감 계산기로 S0-3 을 끝까지 (계획 15 · NEB · 회수 · 내보내기) 돌려 S0-3 원자료 묶음을 만든다 → SHA256SUMS 의 sha256."""
    st = neb_settings(ctx)
    src = load_src(ctx, src_dir, src_sums)
    plan = neb_plan(ctx, st, src)
    R = out + '.run'
    neb_init(ctx, st, plan, R)
    meta = require_neb_run(ctx, st, plan, R)
    _, todo, own = neb_todo(ctx, R, meta, plan, 0, 1)
    run_neb(ctx, st, src, meta, plan, R, calc, 0, 1, todo, own, None, log=lambda s: None)
    neb_collect(ctx, st, src, plan, meta, R, log=lambda s: None)
    _write_json(os.path.join(R, 'software.json'), {'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'fairchem': ctx['sw']['fairchem'],
                                                   'ase': ctx['sw']['ase'], 'checkpoint_sha256': ctx['ck_sha']})
    export_s03(ctx, R, out, log=lambda s: None)
    shutil.rmtree(R)
    return S._sha256_file(os.path.join(out, 'SHA256SUMS'))


def _selftest_s045(ctx, seal, tmp, chk, stops):
    """S0-4 · S0-5 (DFT E4 이완 · NEB 두 경로) — 장난감 원자료 (_fake_s0_src + Se · _fake_s03_raw) · 가짜 QE 출력 위에서
    설정 · 계획 · init · 다음 잡 (이어 돌기 · 처음부터) · 판정 (ok · failed · flagged · 멈춤) · 기록 · 회수 · 내보내기 · 비용 (음성 포함)."""
    T = os.path.join(tmp, 's045')
    os.makedirs(T)
    quiet = lambda s: None  # noqa: E731
    toy = _ToyHop()
    # ㉑ DFT 설정 = 매니페스트 qe = 생성기 숫자
    ds = dft_settings(ctx)
    chk(ds['ecut_Ry'] == [60.0, 480.0] and ds['images'] == 7 and ds['path_thr'] == 0.05 and ds['nstep_path'] == 100
        and ds['relax_nstep'] == QE_RELAX_NSTEP == 50 and ds['kdens'] == BN.NEUTRAL_KDENS,
        '㉑ DFT 설정 = 매니페스트 qe (ecut 60/480 · 상 7 · path_thr 0.05) = 생성기 숫자 · nstep_path 100 · relax nstep 50 (QE 기본)')
    for what, edit, needle in (('ecut', lambda q: q.update(ecutwfc_Ry=70), 'ecut'), ('NEB 단계', lambda q: q.update(neb_stages='CI'), 'NEB 단계'),
                               ('번짐', lambda q: q.update(degauss_Ry=0.01), '번짐'), ('상 수', lambda q: q.update(num_of_images=9), '상 수')):
        mq = copy.deepcopy(ctx['m'])
        edit(mq['qe'])
        chk(stops(lambda: dft_settings(dict(ctx, m=mq)), needle), f'㉑ 음성: 매니페스트 qe 의 {what} 가 생성기와 다르면 멈춤')
    # ㉒ 원자료 (+ Se) · S0-4 계획
    K = os.path.join(T, 'k', 'kgy_s0')
    _fake_s0_src(ctx, K, toy)
    ks = _fake_s0_se(ctx, K, toy)
    src = load_src_e4(ctx, K, ks)
    plan4 = dft_plan_s04(ctx, ds, src)
    P4 = _plan_sha(plan4)
    h = dft_host(ctx)
    chk([j['job'] for j in plan4['jobs']] == ['E4_Se', 'E4_CuI', 'E4_Zr8c', 'E4_Zr4b']
        and all(j['orbit_id'] == src['rows'][j['source_role']]['orbit_id'] and j['source_geometry_hash'] == src['rows'][j['source_role']]['geometry_hash']
                and j['sp_dft_eV'] == src['qe'][j['source_role']] and j['kpts'] == [3, 3, 3] and j['deps'] == [] for j in plan4['jobs'])
        and np.allclose(plan4['dft_cell_A'], h['cell_A']) and plan4['a_conv_A'] == h['a_conv_A'],
        '㉒ S0-4 계획 — E4 넷 = 원자료 앞방향 C* (궤도 · 해시 · S0-2 단일점) · 셀 host.dft 3×3×3 · k 3×3×3')
    chk(stops(lambda: check_dft_expect(plan4, '0' * 64), '블록이 박은') and stops(lambda: check_dft_expect(plan4, 'xyz'), '64 자리'),
        '㉒ 음성: 계획 해시 ≠ 블록 · 형식 거부')

    def kcopy(name, edit):
        d = os.path.join(T, name, 'kgy_s0')
        shutil.copytree(K, d)
        edit(d)
        return d, resum(d)

    def jed(d, fn, fun):
        p = os.path.join(d, fn)
        j = json.load(open(p, encoding='utf-8'))
        fun(j)
        _write_json(p, j)
    k1 = kcopy('k1', lambda d: jed(d, 'collect/qe_collect.json', lambda j: j['roles'].pop('Se_cstar')))
    chk(stops(lambda: load_src_e4(ctx, *k1), 'qe_collect Se_cstar'), '㉒ 음성: 원자료에 Se_cstar DFT 단일점이 없으면 멈춤')
    k2 = kcopy('k2', lambda d: jed(d, 'picks/picks.json', lambda j: j['cstar'].update(Se='4a+0V|n3|X-|V-x')))
    chk(stops(lambda: load_src_e4(ctx, *k2), 'picks.json 의 C* (Se)'), '㉒ 음성: picks.json 의 Se C* ≠ Se_cstar 행이면 멈춤')
    k3 = kcopy('k3', lambda d: open(os.path.join(d, 'picks/forward/Se_cstar.json'), 'a').write(' '))
    chk(stops(lambda: load_src_e4(ctx, k3[0], ks), '지문'), '㉒ 음성: Se_cstar 행이 바뀌면 (원자료 지문) 멈춤')
    srcz = copy.deepcopy(src)
    rz8 = srcz['rows']['Zr8c_cstar']
    Pz = np.asarray(rz8['positions_A'], float)
    Pz[rz8['symbols'].index('Zr')] += [1.6, 0.0, 0.0]
    rz8['positions_A'] = Pz.tolist()
    chk(stops(lambda: dft_plan_s04(ctx, ds, srcz), '자리 검사'), '㉒ 음성: DFT 셀로 옮긴 시작 구조가 자리 검사에서 바뀌면 계획을 안 만든다')
    # ㉓ init (S0-4)
    R4 = os.path.join(T, 'r4')
    chk(dft_init(ctx, plan4, R4) == 'new' and dft_init(ctx, plan4, R4) == 'exists'
        and all(S._sha256_file(os.path.join(R4, 'jobs', j['dir'], 'relax.in')) == j['input_sha256'] for j in plan4['jobs'])
        and 'JOBS=4' in open(os.path.join(R4, 'plan.txt'), encoding='utf-8').read() and is_s045_run(R4) and _s045_mode(R4) == 'S04',
        '㉓ init — relax.in 넷 (지문 = 계획) · PP 사본 · plan.txt · dft_meta · 다시 init 은 이어서')
    R4i = os.path.join(T, 'r4_init')
    shutil.copytree(R4, R4i)
    meta4, p4 = load_run_plan(ctx, R4, P4)
    chk(stops(lambda: load_run_plan(ctx, R4, '0' * 64), '블록이 박은'), '㉓ 음성: 실행 폴더 계획 ≠ 블록 계획 해시 → 멈춤')
    chk(stops(lambda: dft_init(ctx, dict(plan4, n_jobs=3), R4), '섞지 않는다'), '㉓ 음성: 다른 계획으로 같은 폴더 → 멈춤')
    Rmt = os.path.join(T, 'r4_mt')
    shutil.copytree(R4, Rmt)
    jed(Rmt, 'dft_meta.json', lambda j: j.update(n_jobs=5))
    chk(stops(lambda: dft_init(ctx, plan4, Rmt), '이번 봉인 · 계획 · 공유 끝점과 다르다'),
        '㉓ 음성: 계획은 같아도 dft_meta.json 이 init 뒤에 바뀌면 다시 init 이 멈춤')
    Rpl = os.path.join(T, 'r4_pl')
    shutil.copytree(R4, Rpl)
    jed(Rpl, 'dft_plan.json', lambda j: j.update(n_jobs=3))
    chk(stops(lambda: load_run_plan(ctx, Rpl), 'init 때 계획 해시'), '㉓ 음성: dft_plan.json 이 init 뒤에 바뀌면 멈춤')
    Rx = os.path.join(T, 'rx')
    os.makedirs(Rx)
    open(os.path.join(Rx, 'neb_meta.json'), 'w').write('{}')
    chk(stops(lambda: dft_init(ctx, plan4, Rx), 'S0-3 실행 폴더'), '㉓ 음성: S0-3 실행 폴더에 S0-4 를 섞지 않는다')

    def run_copy(name, base=R4i):
        d = os.path.join(T, name)
        shutil.copytree(base, d)
        return d

    def put_relax(R, plan, name, out='relax.out', **kw):
        j = _job(plan, name)
        D = _jdir(R, j)
        inp = parse_scf_in(open(os.path.join(D, 'relax.in'), encoding='utf-8').read())
        if kw.pop('shift', False):
            inp['positions'] = (np.asarray(inp['positions']) + np.array([0.01, 0, 0])).tolist()
        e1 = (j['sp_dft_eV'] / RY_EV) if j.get('sp_dft_eV') is not None else -2500.0
        open(os.path.join(D, out), 'w', encoding='utf-8').write(_fake_relax_text(inp, e_first_Ry=e1, **kw))
        return j
    nx = dft_next(ctx, meta4, p4, R4, log=quiet)
    chk(nx == {'JOB': 'E4_Se', 'KIND': 'relax', 'BIN': 'pw', 'DIR': os.path.join(R4, 'jobs', 'E4_Se'), 'INPUT': 'relax.in', 'OUT': 'relax.out',
               'PREFIX': 'e4_se', 'SEG': '1', 'MODE': 'fresh', 'SPCHECK': '1'}, '㉓ 다음 잡 — E4_Se · 처음 · 첫 조각 · S0-2 단일점 대조 켬')
    Rp = run_copy('r4_pp')
    open(os.path.join(Rp, 'jobs', 'pseudo', ctx['pool']['Li']), 'a').write('x')
    chk(stops(lambda: dft_next(ctx, *load_run_plan(ctx, Rp), Rp, log=quiet), 'PP'), '㉓ 음성: PP 사본이 봉인과 다르면 다음 잡을 안 낸다 (바로 멈춤)')
    Ri = run_copy('r4_in')
    open(os.path.join(Ri, 'jobs', 'E4_Se', 'relax.in'), 'a').write('\n')
    chk(stops(lambda: dft_next(ctx, *load_run_plan(ctx, Ri), Ri, log=quiet), 'relax.in 이 계획'), '㉓ 음성: relax.in 이 계획 지문과 다르면 멈춤')
    # ㉔ relax 판정 (가짜 pw.x 출력)
    jse = _job(p4, 'E4_Se')
    chk(early_sp(jse, R4)[0] == 7, "㉔ 첫 SCF 대조 — 아직 '!' 가 없으면 7 (다음 표본에)")
    put_relax(R4, p4, 'E4_Se')
    chk(early_sp(jse, R4)[0] == 0, '㉔ 첫 SCF = S0-2 단일점 → 0')
    code, st_ = finalize_job(ctx, meta4, p4, R4, jse, log=quiet)
    r0 = dft_load(ctx, meta4, p4, R4)[0]
    res0 = r0['result']
    chk(code == 0 and st_ == 'ok' and r0['state'] == 'ok' and res0['bfgs_steps'] == 3 and abs(res0['sp_check']['delta_eV']) < 1e-6
        and len(res0['forces_eV_A']) == len(jse['symbols']) and res0['site']['reconstructed'] is False and res0['n_k'] == 14
        and res0['ram'] == '11.20 GB' and res0['P_GPa'] == -0.123 and res0['energy']['status'] == 'ok' and len(r0['segments']) == 1
        and res0['geometry_hash'] != jse['start_geometry_hash'],
        '㉔ 수렴한 relax → ok (BFGS 3 · 첫 SCF = S0-2 · 힘 nat · 응력 · 자리 검사 · k · 메모리 어림 · 결과 해시 = 마지막 좌표)')
    bad_cases = (('exhaust', dict(mode='exhaust'), 'BFGS 50 걸음 안에 미수렴'), ('scf', dict(mode='scf_noconv'), 'SCF 미수렴'),
                 ('bfgs', dict(mode='bfgs_failed'), 'BFGS 실패'), ('nogpu', dict(mode='nogpu'), 'GPU 줄 없음'),
                 ('sp', dict(mode='sp_off'), '첫 SCF ≠ S0-2'), ('ver', dict(version='7.3'), 'QE 7.3'), ('nstep', dict(nstep=100), 'nstep 100'),
                 ('fin', dict(final_mismatch=True), "'!' 총에너지 ≠ Final"), ('shift', dict(shift=True), '읽은 시작 좌표'),
                 ('b51', dict(n_scf=52), 'BFGS 51 걸음 > 50'), ('cell', dict(cell_shift=True), '셀이 host.dft'),
                 ('force', dict(drop_force=True), '마지막 힘 줄'), ('stress', dict(no_stress=True), '응력 줄 없음'))
    for tag, kw, needle in bad_cases:
        Rb = run_copy(f'r4_{tag}')
        mb, pb = load_run_plan(ctx, Rb)
        jb = put_relax(Rb, pb, 'E4_Se', **kw)
        code, st_ = finalize_job(ctx, mb, pb, Rb, jb, log=quiet)
        rb = dft_load(ctx, mb, pb, Rb)
        chk(code == 0 and st_ == 'failed' and len(rb) == 1 and needle in rb[0]['reason'] and rb[0]['result']['energy']['status'] == 'failed',
            f'㉔ 음성: {needle} → failed 로 적는다 (값 없음 · 다음 잡으로)')
    Rs = run_copy('r4_site')
    ms_, ps_ = load_run_plan(ctx, Rs)
    jsi = put_relax(Rs, ps_, 'E4_CuI', mode='site')
    code, st_ = finalize_job(ctx, ms_, ps_, Rs, jsi, log=quiet)
    rs_ = dft_load(ctx, ms_, ps_, Rs)
    chk(st_ == 'flagged' and rs_[0]['flags'] == ['site_reconstructed'] and rs_[0]['result']['site']['reconstructed'] is True
        and 'site_reconstructed' in rs_[0]['result']['energy']['flags'],
        '㉔ 도펀트가 자리를 떠난 relax → flagged (site_reconstructed · 값은 표지와 함께 기록)')
    chk(early_sp(_job(p4, 'E4_CuI'), run_copy('r4_sp5', Rs))[0] == 0, '㉔ 첫 SCF 대조 — 다른 잡 (E4_CuI) 도 같은 길')
    Rq = run_copy('r4_spq')
    mq, pq = load_run_plan(ctx, Rq)
    put_relax(Rq, pq, 'E4_Se', mode='sp_off')
    chk(early_sp(_job(pq, 'E4_Se'), Rq)[0] == 5, '㉔ 음성: 첫 SCF ≠ S0-2 단일점 → 5 (러너가 끊고 failed 로 적는다)')
    for tag, kw, want in (('crash', dict(mode='crash'), (3, QE_CRASH)), ('oom', dict(mode='oom'), (3, 'GPU 메모리 오류')),
                          ('stop', dict(stop_after=1), (4, None)), ('nojd', dict(no_jobdone=True), (3, QE_CRASH))):
        Rc = run_copy(f'r4_{tag}')
        mc, pc = load_run_plan(ctx, Rc)
        jc = put_relax(Rc, pc, 'E4_Se', **kw)
        code, msg = finalize_job(ctx, mc, pc, Rc, jc, log=quiet)
        chk(code == want[0] and (want[1] is None or msg == want[1]) and dft_load(ctx, mc, pc, Rc) == [],
            f'㉔ {tag} — 기록 없이 코드 {want[0]} ({msg[:30]})')
    # ㉕ 다음 잡 — 이어 돌기 · 처음부터 · 사용자 결정
    Rk = run_copy('r4_k')
    mk, pk_ = load_run_plan(ctx, Rk)
    put_relax(Rk, pk_, 'E4_Se', mode='crash')
    os.makedirs(os.path.join(Rk, 'jobs', 'E4_Se', 'tmp', 'e4_se.save'))
    open(os.path.join(Rk, 'jobs', 'E4_Se', 'tmp', 'e4_se.save', 'data-file-schema.xml'), 'w').write('x')
    nk = dft_next(ctx, mk, pk_, Rk, log=quiet)
    chk(nk['JOB'] == 'E4_Se' and nk['MODE'] == 'fresh' and nk['SEG'] == '2' and nk['SPCHECK'] == '0'
        and os.path.exists(os.path.join(Rk, 'jobs', 'E4_Se', 'relax.out.seg1')) and not os.path.exists(os.path.join(Rk, 'jobs', 'E4_Se', 'tmp')),
        '㉕ 끊긴 relax (끝 표시 없음) → 출력은 조각 seg1 로 · tmp/ 를 지우고 처음부터 (save 가 있어도 — SEI 선례 · 첫 SCF 는 seg1 에 있다)')
    Rr = run_copy('r4_r')
    mr, pr_ = load_run_plan(ctx, Rr)
    jr = put_relax(Rr, pr_, 'E4_Se', stop_after=1)
    os.makedirs(os.path.join(Rr, 'jobs', 'E4_Se', 'tmp', 'e4_se.save'))
    open(os.path.join(Rr, 'jobs', 'E4_Se', 'tmp', 'e4_se.save', 'data-file-schema.xml'), 'w').write('x')
    nr = dft_next(ctx, mr, pr_, Rr, log=quiet)
    base_in = open(os.path.join(Rr, 'jobs', 'E4_Se', 'relax.in'), encoding='utf-8').read()
    rin = open(os.path.join(Rr, 'jobs', 'E4_Se', 'relax_restart.in'), encoding='utf-8').read()
    chk(nr['MODE'] == 'restart' and nr['INPUT'] == 'relax_restart.in' and nr['SEG'] == '2' and nr['SPCHECK'] == '0'
        and rin == restart_variant(base_in, 'relax') and rin.replace(RESTART_LINE + '\n', '') == base_in,
        '㉕ 깨끗이 멈춘 relax (EXIT) + save → restart (계획 입력에 restart_mode 한 줄만 · 첫 SCF 는 앞 조각에서 봤다)')
    inp_r = parse_scf_in(base_in)
    open(os.path.join(Rr, 'jobs', 'E4_Se', 'relax.out'), 'w', encoding='utf-8').write(
        _fake_relax_text(inp_r, e_first_Ry=jr['sp_dft_eV'] / RY_EV, start=2, restart=True))
    code, st_ = finalize_job(ctx, mr, pr_, Rr, jr, log=quiet)
    rr_ = dft_load(ctx, mr, pr_, Rr)[0]
    chk(st_ == 'ok' and rr_['result']['n_segments'] == 2 and [s['name'] for s in rr_['segments']] == ['relax.out.seg1', 'relax.out']
        and abs(rr_['result']['sp_check']['delta_eV']) < 1e-6,
        '㉕ 이어 돈 relax → ok (조각 둘 · 첫 SCF 는 첫 조각 · BFGS 이력 승계)')
    Rrx = run_copy('r4_rx')
    mrx, prx = load_run_plan(ctx, Rrx)
    put_relax(Rrx, prx, 'E4_Se', stop_after=1)
    os.makedirs(os.path.join(Rrx, 'jobs', 'E4_Se', 'tmp', 'e4_se.save'))
    open(os.path.join(Rrx, 'jobs', 'E4_Se', 'tmp', 'e4_se.save', 'data-file-schema.xml'), 'w').write('x')
    open(os.path.join(Rrx, 'jobs', 'E4_Se', 'relax_restart.in'), 'w').write('junk\n')
    chk(stops(lambda: dft_next(ctx, mrx, prx, Rrx, log=quiet), '이어 돌기 꼴과 다르다'), '㉕ 음성: 남아 있는 이어 돌기 입력이 그 꼴과 다르면 멈춤 (섞지 않는다)')
    Rb5 = run_copy('r4_b50')
    mb5, pb5 = load_run_plan(ctx, Rb5)
    put_relax(Rb5, pb5, 'E4_Se', n_scf=60, stop_after=50)
    os.makedirs(os.path.join(Rb5, 'jobs', 'E4_Se', 'tmp', 'e4_se.save'))
    open(os.path.join(Rb5, 'jobs', 'E4_Se', 'tmp', 'e4_se.save', 'data-file-schema.xml'), 'w').write('x')
    nb5 = dft_next(ctx, mb5, pb5, Rb5, log=quiet)
    rb5 = dft_load(ctx, mb5, pb5, Rb5)
    chk(nb5['JOB'] == 'E4_CuI' and rb5[0]['job'] == 'E4_Se' and rb5[0]['state'] == 'failed' and '이어 돌기 합으로 다 썼다' in rb5[0]['reason'],
        '㉕ 음성: 멈춘 relax 의 BFGS 가 이미 50 → 이어 돌지 않고 failed 로 적고 다음 잡')
    Ro = run_copy('r4_o')
    mo, po = load_run_plan(ctx, Ro)
    put_relax(Ro, po, 'E4_Se', mode='oom')
    no = dft_next(ctx, mo, po, Ro, log=quiet)
    chk(set(no) == {'STOP_WHY'} and 'GPU 메모리 오류' in no['STOP_WHY'] and dft_load(ctx, mo, po, Ro) == [],
        '㉕ 음성: QE 메모리 오류로 끝난 출력 → 다음 잡 대신 멈춤 (사용자 결정 · 같은 오류를 되풀이하지 않는다)')
    Rz = run_copy('r4_z')
    mz, pz_ = load_run_plan(ctx, Rz)
    open(os.path.join(Rz, 'jobs', 'E4_Se', 'relax.out'), 'w').write('')
    nz = dft_next(ctx, mz, pz_, Rz, log=quiet)
    chk(nz['JOB'] == 'E4_Se' and nz['MODE'] == 'fresh' and nz['SEG'] == '1' and not os.path.exists(os.path.join(Rz, 'jobs', 'E4_Se', 'relax.out')),
        '㉕ 빈 출력 (시작하자마자 끊김) → 지우고 처음부터 (조각으로 안 남김)')
    chk(restart_variant("&CONTROL\n    calculation     = 'relax'\n/\n", 'relax').splitlines()[1] == RESTART_LINE
        and isinstance(_try(lambda: restart_variant(RESTART_LINE + "\n&CONTROL\n/\n", 'relax')), ValueError)
        and isinstance(_try(lambda: restart_variant("&CONTROL\n/\n&CONTROL\n/\n", 'relax')), ValueError)
        and isinstance(_try(lambda: restart_variant("  restart_mode    = 'from_scratch'\n  restart_mode    = 'from_scratch'\n", 'neb_noci')), ValueError)
        and isinstance(_try(lambda: restart_variant('x', 'neb_ci')), ValueError),
        '㉕ 이어 돌기 입력 — relax 는 &CONTROL 밑 한 줄 · 음성: 이미 restart_mode · &CONTROL 둘 · from_scratch 둘 · CI 종류 → 거부 (ValueError)')
    # 나머지 E4 셋을 끝까지 → ㉖ 기록 · ㉗ 회수 · 내보내기
    for name in ('E4_CuI', 'E4_Zr8c', 'E4_Zr4b'):
        nxx = dft_next(ctx, meta4, p4, R4, log=quiet)
        chk(nxx['JOB'] == name, f'㉖ 다음 잡 = {name} (기록된 잡은 건너뜀)') if name == 'E4_CuI' else None
        finalize_job(ctx, meta4, p4, R4, put_relax(R4, p4, name), log=quiet)
    recs4 = dft_load(ctx, meta4, p4, R4)
    chk(len(recs4) == 4 and all(r['state'] == 'ok' for r in recs4) and dft_next(ctx, meta4, p4, R4, log=quiet) == {'JOB': ''},
        '㉖ E4 넷 다 ok · 다음 잡 없음')
    rv = copy.deepcopy(recs4[0])

    def vbad(edit, needle):
        r = copy.deepcopy(rv)
        edit(r)
        return stops(lambda: validate_dft_record(ctx, meta4, p4, r, 't'), needle)
    chk(vbad(lambda r: r.update(manifest_sha256='f' * 64), '다른 봉인') and vbad(lambda r: r.update(plan_sha256='0' * 64), '다른 계획')
        and vbad(lambda r: r.update(job='E4_X'), '계획에 없는') and vbad(lambda r: r.update(kind='neb_ci'), '계획에 없는')
        and vbad(lambda r: r.update(flags=['site_reconstructed']), '맞지 않는다')
        and vbad(lambda r: r.update(state='skipped'), '맞지 않는다') and vbad(lambda r: r['result'].update(bfgs_steps=51), 'BFGS 걸음')
        and vbad(lambda r: r['result']['positions_A'][0].__setitem__(0, 9.0), 'geometry_hash')
        and vbad(lambda r: r.update(out_sha256='0' * 64), 'out_sha256'),
        '㉖ 음성: 잡 기록 — 다른 봉인 · 계획 · 없는 잡 · 종류 · ok 인데 표지 · 상태 ↔ 이유 · BFGS > 50 · 해시 · 출력 지문 → 멈춤')
    Rd = run_copy('r4_dup', R4)
    open(os.path.join(Rd, 'jobs.jsonl'), 'a').write(json.dumps(recs4[0], ensure_ascii=False) + '\n')
    chk(stops(lambda: dft_load(ctx, meta4, p4, Rd), '두 줄'), '㉖ 음성: 같은 잡 기록이 두 줄이면 멈춤')
    chk(verdict(R4).startswith('판정 S0-4 진행 중 (이온 이완 4/4 기록 · ok 4'), '㉗ 판정 줄 — 회수 전은 진행 중')
    body = dft_collect(ctx, meta4, p4, R4, log=quiet)
    rows = body['rows']
    chk(sorted(rows) == ['E4_CuI', 'E4_Se', 'E4_Zr4b', 'E4_Zr8c'] and all(r['set'] == 'reverse' and r['state'] == 'ok' and r['F_dft'] for r in rows.values())
        and body['records_sha256'] == _records_digest_dft(recs4) and rows['E4_CuI']['orbit_id'] == src['rows']['CuI_cstar']['orbit_id']
        and verdict(R4).startswith('판정 S0-4 기준 채움 (이온 이완 4/4 ok · 실패 0 · 표지 0)'),
        '㉗ 회수 — e4.json 역방향 행 넷 (궤도 = 앞방향 C* · 힘 · 기록 지문) · 판정 줄 S0-4 기준 채움')
    logs = []
    dft_collect(ctx, meta4, p4, R4, log=logs.append)
    chk(any('같다' in x for x in logs), '㉗ 회수를 다시 해도 같으면 그대로 둔다')
    Rf = run_copy('r4_f', R4)
    shutil.rmtree(os.path.join(Rf, 'dft_collect'))
    L = open(os.path.join(Rf, 'jobs.jsonl'), encoding='utf-8').read().splitlines()
    open(os.path.join(Rf, 'jobs.jsonl'), 'w', encoding='utf-8').write('\n'.join(L[:-1]) + '\n')
    chk(stops(lambda: dft_collect(ctx, meta4, p4, Rf, log=quiet), '기록 없는 잡 1/4'), '㉗ 음성: 기록 없는 잡이 있으면 회수하지 않는다')
    Rg = run_copy('r4_g', R4i)
    mg, pg = load_run_plan(ctx, Rg)
    for name, kw in (('E4_Se', {}), ('E4_CuI', dict(mode='exhaust')), ('E4_Zr8c', {}), ('E4_Zr4b', dict(mode='site'))):
        finalize_job(ctx, mg, pg, Rg, put_relax(Rg, pg, name, **kw), log=quiet)
    chk(stops(lambda: dft_collect(ctx, mg, pg, Rg, log=quiet), 'ok 아닌 잡 2') and os.path.exists(os.path.join(Rg, 'dft_collect', 'e4.json'))
        and verdict(Rg).startswith('판정 S0-4 멈춤 (사용자 결정) (이온 이완 4/4 기록 · ok 2 · 실패 1 · 표지 1)'),
        '㉗ 실패 · 표지가 있으면 회수는 쓰고 멈춤 · 판정 줄 S0-4 멈춤 (ok 아닌 잡 목록)')
    open(os.path.join(Rg, 'PAUSED.txt'), 'w').write('PHASE=J\n잠깐 멈춤 (시험)\n')
    shutil.rmtree(os.path.join(Rg, 'dft_collect'))
    chk(verdict(Rg).startswith('판정 S0-4 잠깐 멈춤 (사용자 요청'), '㉗ 판정 줄 — 잠깐 멈춤 (PAUSED.txt) 은 멈춤과 다른 말')
    out4 = os.path.join(T, 'exp4')
    stx = export_s045(ctx, R4, out4, log=quiet)
    allf = [os.path.join(dp, fn) for dp, _, fns in os.walk(out4) for fn in fns]
    leak = any(R4.encode() in (gzip.decompress(open(p, 'rb').read()) if p.endswith('.gz') else open(p, 'rb').read()) for p in allf)
    sums_ok = all(S._sha256_file(os.path.join(out4, ln[66:])) == ln[:64] for ln in open(os.path.join(out4, 'SHA256SUMS')).read().splitlines())
    chk(stx['collect'] and stx['records'] == 4 and stx['outputs'] == 4 and os.path.exists(os.path.join(out4, 'jobs', 'E4_Se', 'relax.out.gz'))
        and os.path.exists(os.path.join(out4, 'dft_collect', 'e4.json')) and sums_ok and not leak and not any(p.endswith('.UPF') for p in allf)
        and stx['verdict'].startswith('판정 S0-4 기준 채움'),
        '㉗ 내보내기 — 입력 · 출력 (gz) · 기록 · e4.json · SHA256SUMS · 실행 폴더 경로 · PP 없음')
    chk(stops(lambda: export_s045(ctx, R4, out4, log=quiet), '덮어쓰지 않는다'), '㉗ 음성: 내보낼 폴더가 있으면 덮어쓰지 않는다')
    Re = run_copy('r4_e', R4)
    rr = [json.loads(x) for x in open(os.path.join(Re, 'jobs.jsonl'), encoding='utf-8').read().splitlines()]
    rr[0]['finished'] = '2000-01-01T00:00:00'
    open(os.path.join(Re, 'jobs.jsonl'), 'w', encoding='utf-8').write(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in rr))
    chk(stops(lambda: export_s045(ctx, Re, os.path.join(T, 'exp4e'), log=quiet), '판정 뒤에'), '㉗ 음성: 회수 판정 뒤에 기록이 바뀌면 안 올린다')
    Rcd = run_copy('r4_cd', R4)
    jed(Rcd, 'dft_collect/e4.json', lambda j: j.update(note='x'))
    chk(stops(lambda: dft_collect(ctx, meta4, p4, Rcd, log=quiet), '다시 만든 것과 다르다'), '㉗ 음성: 앞 회수가 다시 만든 것과 다르면 섞지 않는다')
    Rnm = os.path.join(T, 'r_nometa')
    os.makedirs(Rnm)
    open(os.path.join(Rnm, 'run.mode'), 'w').write('S04\n')
    chk(stops(lambda: export_s045(ctx, Rnm, os.path.join(T, 'exp_nm'), log=quiet), 'dft_meta.json 이 없다') and is_s045_run(Rnm)
        and verdict(Rnm).startswith('판정 S0-4 진행 중 (이온 이완 0/? 기록'),
        '㉗ CHECK 에서 멈춘 S0-4 폴더 (run.mode 만) — 판정 줄은 S0-4 · 내보내기는 멈춤 (올릴 기록 없음)')
    Rft = run_copy('r4_ft', R4)
    open(os.path.join(Rft, 'jobs.jsonl'), 'a').write('{"schema": "li2s_s045_job/v1", "job": "E4')
    moved = fix_tail(Rft, log=quiet)
    chk(moved == [('jobs.jsonl', len('{"schema": "li2s_s045_job/v1", "job": "E4'))] and len(dft_load(ctx, meta4, p4, Rft)) == 4,
        '㉗ fix-tail — 잡 기록 (jobs.jsonl) 의 잘린 꼬리도 .torn 으로 옮긴다')
    # ㉘ 비용 (segments.tsv · 심장 박동) · GPU 표본
    Rt = os.path.join(T, 'cost')
    os.makedirs(os.path.join(Rt, 'jobs', 'E4_Se'))
    open(os.path.join(Rt, 'segments.tsv'), 'w').write('E4_Se\tE4_Se\t1\t1000\t\tstart\nE4_Se\tE4_Se\t1\t1000\t1600\tend rc=0\n'
                                                      'E4_CuI\tE4_CuI\t1\t2000\t\tstart\nE4_Se\tE4_Se\t2\t5000\t\tstart\nbad line\n')
    os.makedirs(os.path.join(Rt, 'jobs', 'E4_CuI'))
    open(os.path.join(Rt, 'jobs', 'E4_CuI', 'hb_E4_CuI.seg1'), 'w').write('2300\n')
    chk(dft_cost(Rt) == 600 + 300 + 0, '㉘ 비용 — 끝난 조각 (끝 − 시작) + 끊긴 조각은 마지막 심장 박동까지 + 박동 없는 조각 0 · 못 읽는 줄은 건너뜀')
    open(os.path.join(Rt, 'gpumem.csv'), 'w').write('1700000000, 3800, 18, ok\n1700000030, 17900, 95, ok\n1700000060, -, -, 조회 실패 (종료 124)\n'
                                                    '1700000090, 2 1, 5, 정수 아님\n1700000120, 20000, 5, 표본 실패\n')
    gs = _gpu_samples(Rt)
    chk(gs == {'mem_used_MiB_max': 17900, 'samples': 5, 'failed_samples': 3, 'failed_states': ['조회 실패 (종료 124)', '정수 아님', '표본 실패']},
        '㉘ GPU 표본 — 최대 메모리 (ok 줄만) · 실패 표본은 시각과 상태 그대로 센다 (버리지 않는다)')
    # ㉙ S0-3 원자료 (장난감으로 끝까지 돈 묶음)
    K3 = os.path.join(T, 'k3', 'kgy_s03')
    ks3 = _fake_s03_raw(ctx, K, ks, K3, toy)
    s3 = load_s03_raw(ctx, src, K3, ks3)
    pick = s3['pick']
    chk(pick['status'] == 'ok' and sorted(pick['hops']) == ['CuI', 'Zr'] and len(s3['by']) == s3['plan']['n_paths'] == 15,
        '㉙ S0-3 원자료 — 지문 · 경로 기록 15 다시 검사 · 곡선 판독 다시 셈 · G0 ⑥ 고르기 다시 셈 = e3.json')
    chk(stops(lambda: load_s03_raw(ctx, src, K3, '0' * 64), '블록 지문'), '㉙ 음성: S0-3 원자료 지문 ≠ 블록 → 멈춤')

    def k3copy(name, edit):
        d = os.path.join(T, name, 'kgy_s03')
        shutil.copytree(K3, d)
        edit(d)
        return d, resum(d)
    k3a = k3copy('k3a', lambda d: jed(d, 'neb_collect/e3.json', lambda j: j['g0_6_pick'].update(zr_state='8c' if j['g0_6_pick']['zr_state'] == '4b' else '4b')))
    chk(stops(lambda: load_s03_raw(ctx, src, *k3a), 'G0 ⑥ 고르기를 다시 세니'), '㉙ 음성: e3.json 의 G0 ⑥ 고르기를 고치면 (다시 센 것과 다름) 멈춤')
    k3b = k3copy('k3b', lambda d: jed(d, 'export_state.json', lambda j: j.update(verdict='판정 S0-3 멈춤 (사용자 결정)')))
    chk(stops(lambda: load_s03_raw(ctx, src, *k3b), '기준을 채운'), '㉙ 음성: S0-3 기준을 못 채운 묶음이면 멈춤')

    def tamper_rec(d):
        p = os.path.join(d, 'neb', 'records.jsonl.gz')
        L3 = [json.loads(x) for x in gzip.decompress(open(p, 'rb').read()).decode().splitlines()]
        L3[0]['endpoints']['final']['positions_A'][0][0] += 0.1
        open(p, 'wb').write(_gz_bytes(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in L3).encode()))
    k3c = k3copy('k3c', tamper_rec)
    chk(stops(lambda: load_s03_raw(ctx, src, *k3c)), '㉙ 음성: 경로 기록 좌표를 고치면 (해시 · 판독 · 지문) 멈춤')

    def replan(d):
        jed(d, 'neb_plan.json', lambda j: j['paths'][0].update(multiplicity=j['paths'][0]['multiplicity'] + 1))
        ps_ = _plan_sha(_read_json(os.path.join(d, 'neb_plan.json')))
        jed(d, 'neb_meta.json', lambda j: j.update(plan_sha256=ps_))
        jed(d, 'neb_collect/e3.json', lambda j: j.update(plan_sha256=ps_))
    k3d = k3copy('k3d', replan)
    chk(stops(lambda: load_s03_raw(ctx, src, *k3d), '다시 세니 다르다'), '㉙ 음성: S0-3 경로 계획을 고치면 (해시까지 맞춰도) S0 원자료에서 다시 센 것과 달라 멈춤')
    k3f = k3copy('k3f', lambda d: jed(d, 'software.json', lambda j: j.update(fairchem='2.19.0')))
    chk(stops(lambda: load_s03_raw(ctx, src, *k3f), 'software.json'), '㉙ 음성: S0-3 의 fairchem 판이 봉인과 다르면 멈춤')

    def reprof(d):
        pg = os.path.join(d, 'neb', 'records.jsonl.gz')
        L3 = [json.loads(x) for x in gzip.decompress(open(pg, 'rb').read()).decode().splitlines()]
        L3[0]['profile']['KRA']['value'] += 0.01
        open(pg, 'wb').write(_gz_bytes(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in L3).encode()))
        jed(d, 'neb_collect/e3.json', lambda j: j.update(records_sha256=_records_digest(L3)))
    k3g = k3copy('k3g', reprof)
    chk(stops(lambda: load_s03_raw(ctx, src, *k3g), '기록 값으로 다시 셈'), '㉙ 음성: 기록된 곡선 판독을 고치면 (지문까지 맞춰도) 다시 센 것과 달라 멈춤')
    k3e = os.path.join(T, 'k3e', 'kgy_s03')
    shutil.copytree(K3, k3e)
    jed(k3e, 'neb_collect/e3.json', lambda j: j.update(note='x'))
    chk(stops(lambda: load_s03_raw(ctx, src, k3e, ks3), 'SHA256SUMS'), '㉙ 음성: S0-3 원자료 파일이 SHA256SUMS 와 다르면 멈춤')
    k0b = kcopy('k0b', lambda d: jed(d, 'collect/qe_collect.json', lambda j: j['roles']['CuI_cstar'].update(scf_out_sha256='1' * 64)))
    src_b = load_src_e4(ctx, *k0b)
    chk(stops(lambda: load_s03_raw(ctx, src_b, K3, ks3), '사슬이 끊겼다'), '㉙ 음성: S0-3 이 쓴 S0 원자료 지문 ≠ 이번 원자료 → 멈춤')
    # ㉚ S0-5 계획 · 공유 끝점
    plan5 = dft_plan_s05(ctx, ds, src, s3, P4)
    P5 = _plan_sha(plan5)
    zf = pick['hops']['Zr']['family']
    chk([j['job'] for j in plan5['jobs']] == ['EP_Zr_final', 'EP_CuI_final', 'NEB_Zr_noCI', 'NEB_Zr_CI', 'NEB_CuI_noCI', 'NEB_CuI_CI']
        and plan5['paths']['Zr']['initial_job'] == f'E4_{zf}' and plan5['paths']['CuI']['initial_job'] == 'E4_CuI'
        and all(plan5['paths'][k]['uma_final_geometry_hash'] == pick['hops'][k]['final_geometry_hash'] for k in NEB_KEYS)
        and all(_job(plan5, f'EP_{k}_final')['source_geometry_hash'] == pick['hops'][k]['final_geometry_hash'] for k in NEB_KEYS),
        '㉚ S0-5 계획 — 끝 끝점 이완 2 (출발 = g0_6_pick 끝 끝점 해시) · NEB no-CI · CI 둘씩 · 시작 끝점 = S0-4 E4 (공유)')
    chk(stops(lambda: dft_plan_s05(ctx, ds, src, s3, '0' * 64), 'S0-4 계획 해시'), '㉚ 음성: S0-4 계획 해시 ≠ 블록 → 멈춤')
    s3x = copy.deepcopy(s3)
    s3x['pick']['hops']['CuI']['final_geometry_hash'] = '0' * 64
    chk(stops(lambda: dft_plan_s05(ctx, ds, src, s3x, P4), '끝 끝점 geometry_hash'), '㉚ 음성: 끝점 기하 (해시) ≠ g0_6_pick → 바로 멈춤')
    for tag, edit, needle in (('initial', lambda s_: s_['pick']['hops']['Zr'].update(cstar_geometry_hash='0' * 64), '시작 끝점 geometry_hash'),
                              ('state', lambda s_: s_['by'][s_['pick']['hops']['Zr']['path_id']].update(state='flagged'), 'ok 가 아니거나'),
                              ('site', lambda s_: s_['by'][s_['pick']['hops']['CuI']['path_id']]['endpoints']['final']['positions_A'][
                                  s_['by'][s_['pick']['hops']['CuI']['path_id']]['symbols'].index('Cu')].__setitem__(0, 9.9), '자리 검사')):
        s3t = copy.deepcopy(s3)
        edit(s3t)
        chk(stops(lambda: dft_plan_s05(ctx, ds, src, s3t, P4), needle), f'㉚ 음성: S0-3 {tag} 이 고른 홉과 다르면 → 계획을 안 만든다 ({needle})')
    shared = bind_s04(ctx, plan5, R4)
    chk(sorted(shared) == ['CuI', 'Zr'] and shared['CuI']['e4_job'] == 'E4_CuI' and shared['Zr']['e4_job'] == f'E4_{zf}',
        '㉚ 공유 끝점 — S0-4 의 E4 (ok · 출력 지문 = 기록 · 마지막 좌표 해시 = 기록)')
    Rpid = run_copy('r4_pid', R4)
    open(os.path.join(Rpid, 'runner.pid'), 'w').write(f'{os.getpid()}\n')
    chk(stops(lambda: bind_s04(ctx, plan5, Rpid), '아직 돈다'), '㉚ 음성: S0-4 러너가 살아 있으면 S0-5 를 시작하지 않는다')
    Rto = run_copy('r4_to', R4)
    open(os.path.join(Rto, 'jobs', 'E4_CuI', 'relax.out'), 'a').write('\n')
    chk(stops(lambda: bind_s04(ctx, plan5, Rto), 'out_sha256'), '㉚ 음성: S0-4 출력이 기록 뒤에 바뀌면 멈춤')
    chk(stops(lambda: bind_s04(ctx, plan5, Rg), 'ok 로 기록되지'), '㉚ 음성: 공유 E4 가 ok 가 아니면 S0-5 를 시작하지 않는다')
    R5 = os.path.join(T, 'r5')
    chk(stops(lambda: dft_init(ctx, plan5, R5, None), '공유 끝점') and dft_init(ctx, plan5, R5, shared) == 'new'
        and dft_init(ctx, plan5, R5, None) == 'exists' and dft_init(ctx, plan5, R5, shared) == 'exists'
        and os.path.exists(os.path.join(R5, 'shared', 'E4_CuI', 'relax.out')),
        '㉚ S0-5 init — 공유 끝점 사본 shared/ (지문은 dft_meta) · 처음엔 --s04-run 필수 · 다시 붙을 때는 없어도 됨')
    chk(stops(lambda: dft_init(ctx, plan5, R4, shared), '는 S04 실행 폴더다') and stops(lambda: bind_s04(ctx, plan5, R5), '단계 · 계획 해시'),
        '㉚ 음성: S0-4 폴더에 S0-5 를 섞지 않는다 · S0-5 폴더를 S0-4 로 묶지 않는다')
    R5i = os.path.join(T, 'r5_init')
    shutil.copytree(R5, R5i)
    R5t = run_copy('r5_t', R5i)
    open(os.path.join(R5t, 'shared', 'E4_CuI', 'relax.out'), 'a').write(' ')
    chk(stops(lambda: load_run_plan(ctx, R5t), 'shared/E4_CuI'), '㉚ 음성: 공유 끝점 사본이 바뀌면 멈춤')
    m5, p5 = load_run_plan(ctx, R5, P5)
    for k in NEB_KEYS:
        nx5 = dft_next(ctx, m5, p5, R5, log=quiet)
        chk(nx5['JOB'] == f'EP_{k}_final' and nx5['SPCHECK'] == '0', f'㉚ 다음 잡 EP_{k}_final (첫 SCF 대조 없음)') if k == 'Zr' else None
        finalize_job(ctx, m5, p5, R5, put_relax(R5, p5, f'EP_{k}_final'), log=quiet)
    # ㉛ NEB
    nn = dft_next(ctx, m5, p5, R5, log=quiet)
    D5 = os.path.join(R5, 'jobs', 'NEB_Zr')
    prep = _read_json(os.path.join(D5, 'prep_neb_noci.json'))
    chk(nn['JOB'] == 'NEB_Zr_noCI' and nn['BIN'] == 'neb' and nn['MODE'] == 'fresh' and os.path.exists(os.path.join(D5, 'neb.in'))
        and prep['input_sha256'] == S._sha256_file(os.path.join(D5, 'neb.in')) and 0.5 < prep['moving_disp_A'] / (p5['a_conv_A'] / 2) < 1.5,
        '㉛ NEB no-CI 입력 — 끝점 둘 (공유 E4 · EP 기록) · 지문 prep · 뛰는 Li ≈ a/2')
    keep_ep = globals()['_neb_endpoints']

    def ep_moved(*a):
        sy, pi, pf_, gi, gf = keep_ep(*a)
        pf_ = copy.deepcopy(pf_)
        pf_[0 if p5['paths']['Zr']['moving_atom'] != 0 else 1][2] += 1.2
        return sy, pi, pf_, gi, gf
    globals()['_neb_endpoints'] = ep_moved
    try:
        Rm = run_copy('r5_m', R5)
        os.unlink(os.path.join(Rm, 'jobs', 'NEB_Zr', 'prep_neb_noci.json'))
        chk(stops(lambda: prepare_neb(ctx, m5, p5, Rm, _job(p5, 'NEB_Zr_noCI')), '이어지지 않는다'),
            '㉛ 음성: 끝점 둘에서 뛰는 Li 밖 원자가 1.0 Å 넘게 다르면 (감긴 좌표) NEB 를 만들지 않는다')
    finally:
        globals()['_neb_endpoints'] = keep_ep

    def put_neb(R, name, out, inp=None, **kw):
        D = os.path.join(R, 'jobs', name)
        txt = []
        how = _fake_neb_files(D, open(os.path.join(D, inp or ('neb.in' if out == 'neb.out' else 'neb_ci.in')), encoding='utf-8').read(),
                              write=txt.append, **kw)
        open(os.path.join(D, out), 'w', encoding='utf-8').write('\n'.join(txt) + '\n')
        return how
    Rtn = run_copy('r5_tn', R5)
    open(os.path.join(Rtn, 'jobs', 'NEB_Zr', 'neb.in'), 'a').write('\n')
    chk(stops(lambda: dft_next(ctx, *load_run_plan(ctx, Rtn), Rtn, log=quiet), '처음 만든 때'), '㉛ 음성: neb.in 이 처음 만든 때 (prep 지문) 와 다르면 멈춤')
    Rn = {tag: run_copy(f'r5_{tag}', R5) for tag in ('two', 'max', 'gpu', 'stop', 'crash', 'nver', 'ci', 'noimg', 'istep', 'nopath')}
    for tag, needle in (('nver', 'NEB 판 7.3'), ('ci', 'CI_scheme'), ('noimg', '상 PW.out 이 없다'), ('istep', '.path 상')):
        Rq_ = Rn[tag]
        mq_, pq_ = load_run_plan(ctx, Rq_)
        Dq = os.path.join(Rq_, 'jobs', 'NEB_Zr')
        if tag == 'ci':
            open(os.path.join(Dq, 'neb_x.in'), 'w').write(open(os.path.join(Dq, 'neb.in')).read().replace("CI_scheme       = 'no-CI'", "CI_scheme       = 'auto'"))
        put_neb(Rq_, 'NEB_Zr', 'neb.out', inp='neb_x.in' if tag == 'ci' else None, **({'version': '7.3'} if tag == 'nver' else {}))
        if tag == 'noimg':
            shutil.rmtree(os.path.join(Dq, 'tmp'))
        if tag == 'istep':
            pth_ = parse_neb_path(open(os.path.join(Dq, 'neb_zr.path')).read())
            open(os.path.join(Dq, 'neb_zr.path'), 'w').write(_fake_neb_path_text(pth_['istep'] + 1, pth_['nstep'], pth_['positions_A'], pth_['energies_eV']))
        code, st_ = finalize_job(ctx, mq_, pq_, Rq_, _job(pq_, 'NEB_Zr_noCI'), log=quiet)
        rq_ = next(r for r in dft_load(ctx, mq_, pq_, Rq_) if r['job'] == 'NEB_Zr_noCI')
        chk(st_ == 'failed' and needle in rq_['reason'], f'㉛ 음성: NEB {needle} → failed')
    chk(put_neb(R5, 'NEB_Zr', 'neb.out') == 'conv' and finalize_job(ctx, m5, p5, R5, _job(p5, 'NEB_Zr_noCI'), log=quiet) == (0, 'ok'),
        '㉛ NEB no-CI 수렴 → ok (판 · CI 차례 · 상 PW.out GPU 줄 · .path 반복 = 출력 · .path 에너지 = 표)')
    Rnp = Rn['nopath']
    mnp, pnp = load_run_plan(ctx, Rnp)
    put_neb(Rnp, 'NEB_Zr', 'neb.out')
    finalize_job(ctx, mnp, pnp, Rnp, _job(pnp, 'NEB_Zr_noCI'), log=quiet)
    os.unlink(os.path.join(Rnp, 'jobs', 'NEB_Zr', 'neb_zr.path'))
    chk(stops(lambda: dft_next(ctx, mnp, pnp, Rnp, log=quiet), '.path 가 없다'), '㉛ 음성: no-CI 가 남긴 .path 가 없으면 CI 를 시작하지 않는다')
    nci = dft_next(ctx, m5, p5, R5, log=quiet)
    cin = open(os.path.join(D5, 'neb_ci.in'), encoding='utf-8').read()
    chk(nci['JOB'] == 'NEB_Zr_CI' and nci['MODE'] == 'restart' and nci['INPUT'] == 'neb_ci.in' and "CI_scheme       = 'auto'" in cin,
        '㉛ 다음 잡 NEB CI — neb_ci.in (CI auto · restart · no-CI 의 .path 위) · neb.in 과 두 줄만 다름')
    put_neb(R5, 'NEB_Zr', 'neb_ci.out')
    code, st_ = finalize_job(ctx, m5, p5, R5, _job(p5, 'NEB_Zr_CI'), log=quiet)
    rci = next(r for r in dft_load(ctx, m5, p5, R5) if r['job'] == 'NEB_Zr_CI')
    prc = rci['result']['profile']
    chk(st_ == 'ok' and prc['n_peaks'] == 1 and prc['escape']['status'] == 'ok' and rci['result']['ci_ran'] and rci['result']['climbing_image'] == 4
        and rci['result']['iterations'] == 4 and rci['result']['hop_check_line'],
        '㉛ NEB CI 수렴 → ok (봉우리 하나 · 구경꾼 · 끝점 = 입력 끝점 · 기어오른 상 · 반복 합 · 홉 수 검산 한 줄)')
    for tag, kw, want, needle in (('two', dict(mode='twopeak'), 'flagged', '안장점 하나 아님'), ('max', dict(mode='maxsteps'), 'failed', 'NEB 미수렴'),
                                  ('gpu', dict(mode='nogpu'), 'failed', 'GPU 줄 없음')):
        Rq_ = Rn[tag]
        mq_, pq_ = load_run_plan(ctx, Rq_)
        dft_next(ctx, mq_, pq_, Rq_, log=quiet)
        if tag == 'two':
            put_neb(Rq_, 'NEB_Zr', 'neb.out')
            finalize_job(ctx, mq_, pq_, Rq_, _job(pq_, 'NEB_Zr_noCI'), log=quiet)
            dft_next(ctx, mq_, pq_, Rq_, log=quiet)
            put_neb(Rq_, 'NEB_Zr', 'neb_ci.out', **kw)
            jn = 'NEB_Zr_CI'
        else:
            put_neb(Rq_, 'NEB_Zr', 'neb.out', **kw)
            jn = 'NEB_Zr_noCI'
        code, st_ = finalize_job(ctx, mq_, pq_, Rq_, _job(pq_, jn), log=quiet)
        rq_ = next(r for r in dft_load(ctx, mq_, pq_, Rq_) if r['job'] == jn)
        chk(st_ == want and (needle in (rq_['reason'] or '') or needle in rq_['flags']), f'㉛ 음성: {needle} → {want}')
    nmx = dft_next(ctx, *load_run_plan(ctx, Rn['max']), Rn['max'], log=quiet)
    rmx = {r['job']: r for r in dft_load(ctx, *load_run_plan(ctx, Rn['max']), Rn['max'])}
    chk(nmx['JOB'] == 'NEB_CuI_noCI' and rmx['NEB_Zr_CI']['state'] == 'skipped' and '앞 잡 NEB_Zr_noCI 이 failed' in rmx['NEB_Zr_CI']['reason'],
        '㉛ 앞 잡 (no-CI) 이 failed → CI 는 skipped 로 적고 다른 경로 (CuI) 로 간다')
    Rs5 = Rn['stop']
    ms5, ps5 = load_run_plan(ctx, Rs5)
    dft_next(ctx, ms5, ps5, Rs5, log=quiet)
    put_neb(Rs5, 'NEB_Zr', 'neb.out', stop=lambda it: it >= 2)
    ns5 = dft_next(ctx, ms5, ps5, Rs5, log=quiet)
    rres = open(os.path.join(Rs5, 'jobs', 'NEB_Zr', 'neb_resume.in'), encoding='utf-8').read()
    chk(ns5['JOB'] == 'NEB_Zr_noCI' and ns5['MODE'] == 'restart' and ns5['INPUT'] == 'neb_resume.in' and ns5['SEG'] == '2'
        and rres == restart_variant(open(os.path.join(Rs5, 'jobs', 'NEB_Zr', 'neb.in'), encoding='utf-8').read(), 'neb_noci')
        and os.path.isdir(os.path.join(Rs5, 'jobs', 'NEB_Zr', 'tmp')),
        '㉛ 깨끗이 멈춘 NEB no-CI → .path 에서 restart (from_scratch → restart 한 줄 · 상 스크래치는 둔다)')
    put_neb(Rs5, 'NEB_Zr', 'neb.out', inp='neb_resume.in')
    ld = open(os.path.join(Rs5, 'jobs', 'NEB_Zr', 'neb.out'), encoding='utf-8').read()
    chk(finalize_job(ctx, ms5, ps5, Rs5, _job(ps5, 'NEB_Zr_noCI'), log=quiet) == (0, 'ok') and 'iteration   3' in ld,
        '㉛ 이어 돈 NEB no-CI → 반복 번호를 이어 수렴 → ok (조각 둘)')
    Rc5 = Rn['crash']
    mc5, pc5 = load_run_plan(ctx, Rc5)
    dft_next(ctx, mc5, pc5, Rc5, log=quiet)
    put_neb(Rc5, 'NEB_Zr', 'neb.out', mode='crash')
    nc5 = dft_next(ctx, mc5, pc5, Rc5, log=quiet)
    chk(nc5['MODE'] == 'restart' and not os.path.isdir(os.path.join(Rc5, 'jobs', 'NEB_Zr', 'tmp'))
        and os.path.exists(os.path.join(Rc5, 'jobs', 'NEB_Zr', 'neb_zr.path')),
        '㉛ 끊긴 NEB no-CI (반복 하나 끝남) → 상 스크래치만 지우고 .path 에서 restart')
    for tag in ('CuI',):
        nq = dft_next(ctx, m5, p5, R5, log=quiet)
        put_neb(R5, f'NEB_{tag}', 'neb.out')
        finalize_job(ctx, m5, p5, R5, _job(p5, nq['JOB']), log=quiet)
        nq = dft_next(ctx, m5, p5, R5, log=quiet)
        put_neb(R5, f'NEB_{tag}', 'neb_ci.out')
        finalize_job(ctx, m5, p5, R5, _job(p5, nq['JOB']), log=quiet)
    body5 = dft_collect(ctx, m5, p5, R5, log=quiet)
    chk(sorted(body5['paths']) == ['CuI', 'Zr'] and all(v['state'] == 'ok' and v['dft']['escape']['status'] == 'ok' for v in body5['paths'].values())
        and body5['paths']['CuI']['initial']['geometry_hash'] == m5['shared']['CuI']['geometry_hash']
        and verdict(R5).startswith('판정 S0-5 기준 채움 (잡 6/6 ok'),
        '㉛ 회수 — e3_dft.json 두 경로 (DFT 탈출 · UMA 쪽 · 시작 = 공유 E4 · 끝 = EP) · 판정 줄 S0-5 기준 채움')
    out5 = os.path.join(T, 'exp5')
    st5 = export_s045(ctx, R5, out5, log=quiet)
    chk(st5['collect'] and os.path.exists(os.path.join(out5, 'shared', 'E4_CuI', 'relax.out.gz'))
        and os.path.exists(os.path.join(out5, 'jobs', 'NEB_Zr', 'neb_zr.path')) and os.path.exists(os.path.join(out5, 'jobs', 'NEB_Zr', 'neb_ci.out.gz'))
        and any(fn.endswith('PW.out.gz') for fn in os.listdir(os.path.join(out5, 'jobs', 'NEB_Zr', 'images'))),
        '㉛ 내보내기 S0-5 — 공유 끝점 사본 · .path · NEB 출력 (gz) · 상 PW.out (gz)')


def _try(fn):
    try:
        return fn()
    except Exception as e:
        return e


if __name__ == '__main__':
    sys.exit(main())
