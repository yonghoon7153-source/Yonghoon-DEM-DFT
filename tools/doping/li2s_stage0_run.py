#!/usr/bin/env python3
"""Li₂S 양극 도핑 0 단계 — kgy 첫 계산 구동기 (S0-1 UMA 이완 · 고르기 · E2 · 앞방향 11 구조 + QE scf 입력 / S0-2 QE scf 회수).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json ·
 봉인 매니페스트 db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json · 블록 노트 kb/projects/li2s_stage0_kgy_blocks_2026_12_16.md)

  python3 tools/doping/li2s_stage0_run.py --selftest
  python3 tools/doping/li2s_stage0_run.py plan  --expect-seal <봉인>
  python3 tools/doping/li2s_stage0_run.py check --expect-seal <봉인> [--qe-out <pw.x 머리 출력>] [--uma-load] [--write-sw F]
  python3 tools/doping/li2s_stage0_run.py init  --expect-seal <봉인> --run R
  python3 tools/doping/li2s_stage0_run.py uma   --expect-seal <봉인> --run R --shard i/n      [GPU · UMA]
  python3 tools/doping/li2s_stage0_run.py picks --expect-seal <봉인> --run R                  [GPU · UMA 조금]
  python3 tools/doping/li2s_stage0_run.py qe-check   --expect-seal <봉인> --run R --role ROLE  (0 끝 · 2 끝났는데 나쁨 · 3 없음/덜 끝남)
  python3 tools/doping/li2s_stage0_run.py qe-collect --expect-seal <봉인> --run R
  python3 tools/doping/li2s_stage0_run.py status     --expect-seal <봉인> --run R [--write-verdict]
  python3 tools/doping/li2s_stage0_run.py export     --expect-seal <봉인> --run R --out DIR

하는 일 (결정은 카드 · 봉인 매니페스트 · 블록 노트의 '결과 전 기준' 에 있다 — 여기서 새로 정하지 않는다):
  · 묶음 다섯 (봉인 3×3×3 셀 · host.uma 격자) — CuI = Cu 8c + I 4a + 공공 1 (전수 105) · Zr8c = Zr 8c + 공공 3 (전수 1,248) ·
    Zr4b = Zr 4b + 공공 4 (문법 846) · Se = Se 4a (1) · 무도핑 Li₅₄S₂₇ (1). 배치 목록은 봉인 열거 계획 (expected_orbits_for_family) 에서 낸다.
  · uma: 배치마다 li2s_screen.uma_relax (FIRE · fmax · 걸음 = 매니페스트 uma_relax · 고정 셀) → 자리 검사 → 형식 있는 에너지 ·
    JSONL 한 줄 (바로 flush · fsync) · 다시 돌면 같은 봉인의 기록만 건너뛴다 (덮어쓰지 않는다).
  · picks: pick_cstar 로 C* · 둘째 (빠진 · 실패한 배치가 하나라도 있으면 멈춤 — QE 입력을 안 쓴다) → C* 의 공공마다 far_site 로
    풀어낸 상태 이완 → e2_record → 앞방향 11 구조 (UMA 단일점 힘 · local = D07 · geometry_hash) → PP 해시 확인 → QE scf 입력 11.
  · qe-check · qe-collect: pw.x 출력 (마지막 PWSCF 실행) 을 판정 — 판 = 봉인 · GPU 줄 · 원자 수 · 좌표 = 입력 · 수렴 · '!' 하나 ·
    힘 nat 줄 (Ry/au → eV/Å) · JOB DONE → G0 앞방향 행 (gate_g0 형식) · 벽시계.

⛔ 이 도구가 못 하는 것
  · G0 판정을 내지 않는다 — 역방향 8 (E4 이온 이완 4 · NEB 끝점 4) 은 S0-4 · S0-5 뒤다. qe-collect 는 gate_g0 에 앞방향 행만 넣어
    '구조 검사 통과/거부' 만 남기고 값 · 통과 여부는 버린다.
  · UMA 이완의 물리 (FIRE 가 국소 최소에 머무는지 · 검색이 전역 최소를 찾았는지) 를 보증하지 않는다 — E2 > 0 이면 '검색 불완전' 표지를 남길 뿐.
  · pw.x 를 돌리지 않는다 (러너 run_li2s_stage0_kgy.sh 가 돌린다) · GPU 가 비었는지 보지 않는다 (러너의 몫).
  · 실제 UMA · QE 수치는 selftest 가 못 본다 — selftest 는 장난감 격자 계산기 (_ToyLattice) · 가짜 fairchem 모듈 · 가짜 QE 출력 위에서 돈다.
  · fairchem 이 체크포인트를 hf_hub_download 밖의 길로 열면 '연 파일을 하나로 못 잡았다' 로 멈춘다 (조용히 넘어가지 않는다 — 그 길은 모른다).
  · QE 출력 형식이 7.4.1 과 다르면 (줄 모양이 바뀌면) '덜 끝남/나쁨' 으로 읽고 멈춘다 — 다른 판을 해석하려 하지 않는다.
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


def read_jsonl(ctx, path, tolerate_tail=False):
    """JSONL 기록 → 목록. 잘린 마지막 줄은 멈춤 (tolerate_tail=True 면 그 줄만 건너뜀 — 다른 조각이 쓰는 중일 때)."""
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
        validate_record(ctx, rec, where)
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
    """결과 전 기준 (노트 '결과 전 기준') 과 대조한 한 줄 — 멈춤은 실패가 아니라 미리 정한 멈춤 자리다."""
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
    for p in enum_paths(R) + [os.path.join(R, 'uma', 'released.jsonl')]:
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
        log(f'  {os.path.basename(p)}: 잘린 꼬리 {len(data) - cut} 바이트 → {os.path.basename(p)}.torn (그 배치는 다시 돈다)')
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


# ---------------------------------------------------------------- CLI
def _shard(text):
    mm = re.fullmatch(r'(\d+)/(\d+)', text or '')
    if not mm or int(mm.group(2)) < 1 or int(mm.group(1)) >= int(mm.group(2)):
        raise Stop(f'--shard 는 i/n (0 ≤ i < n) ({text!r})')
    return int(mm.group(1)), int(mm.group(2))


def main(argv=None):
    ap = argparse.ArgumentParser(description='Li₂S 양극 도핑 0 단계 — kgy S0-1 · S0-2 구동기')
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('plan', 'check', 'init', 'uma', 'picks', 'qe-check', 'qe-collect', 'status', 'export', 'fix-tail'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name not in ('plan', 'check'):
            p.add_argument('--run', required=True)
        if name == 'uma':
            p.add_argument('--shard', required=True)
        if name in ('uma', 'picks', 'check'):
            p.add_argument('--device', default='cuda', choices=['cuda'])
        if name == 'check':
            p.add_argument('--qe-out')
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


if __name__ == '__main__':
    sys.exit(main())
