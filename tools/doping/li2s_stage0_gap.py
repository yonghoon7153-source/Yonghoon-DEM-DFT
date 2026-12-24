#!/usr/bin/env python3
"""Li₂S 양극 도핑 0 단계 — S0-8 구동기 (kgy): 띠틈 (E4) — 다섯 셀마다 SCF → 고정 점유 nscf. 회수 뒤 저장소에서 G1 판정.
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json §2 E4 · §4 G1 ·
 봉인 매니페스트 db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json · 블록 노트 kb/projects/li2s_stage0_s08_kgy_blocks_2026_12_24.md)

  python3 tools/doping/li2s_stage0_gap.py --selftest
  python3 tools/doping/li2s_stage0_gap.py check       --expect-seal <봉인> [--qe-out F] [--write-sw F]      (li2s_stage0_run.py 의 check 그대로)
  python3 tools/doping/li2s_stage0_gap.py dft-plan    --expect-seal <봉인> [--expect-plan H]                (검사 · CPU · 몇 초)
  python3 tools/doping/li2s_stage0_gap.py dft-init    --expect-seal <봉인> --run R [--expect-plan H]
  python3 tools/doping/li2s_stage0_gap.py dft-next | dft-check --job J | dft-cost | dft-collect | status | export --out D   (러너가 부른다)
  python3 tools/doping/li2s_stage0_gap.py g1          --expect-seal <봉인> --raw <회수 폴더> [--out F]      (회수 뒤 · 저장소에서 · 판정)

하는 일 (정한 것은 카드 · 봉인 · 블록 노트 '결과 전 기준' — 여기서 새로 정하지 않는다):
  · 셀 다섯 = 무도핑 81 원자 (S0-2 입력 그대로) + S0-4 에서 DFT 로 이온을 이완한 도핑 셀 넷 (Zr 8c · Zr 4b · Cu/I · Se).
  · SCF (3×3×3 · gaussian 0.005 Ry) 의 밀도로 nscf (4×4×4 Γ 중심 · 고정 점유) 를 돈다. 띠틈은 nscf 의 VBM · CBM 고유값만 쓴다.
    입력은 build_neb_inputs.neutral_cell_inputs 의 scf · nscf 글 그대로 (숫자의 두 번째 사본을 안 둔다) · 전부 미리 렌더해 계획 해시에 넣는다.
  · G0 판정 파일을 지문으로 읽어 통과가 아니면 계획이 안 선다 (카드 — nscf 는 G0 판정 뒤).
  · SCF 가 앞 계산 (무도핑 = S0-2 · 도핑 = S0-4 이완의 마지막) 과 같은 에너지인지, nscf 가 그 SCF 의 밀도를 읽었는지 (저장 경로 · 지문 · Γ 점의 가전자띠 꼭대기 · 전도띠 바닥) 본다.
  · g1 은 회수한 출력을 저장소에서 다시 읽어 띠틈 기록을 새로 만들고 (올라온 기록과 같아야 한다) 봉인 판독기 gate_g1 에 넣는다.

⛔ 이 도구가 못 하는 것
  · 띠틈 · 에너지 값을 화면에 찍지 않는다 — 값은 기록 파일에만 있다. 이유 글에 든 소수는 가린다 (전문은 기록에).
  · PBE 띠틈이다 — 절대값은 실험보다 작고, 여기서 쓰는 것은 같은 셀끼리의 차이다. 무질서 · 유한 농도 · 엑시톤은 모른다.
  · Zr 4d 에 +U 를 안 얹는다 (카드 — '좁아졌다' 를 문장으로 쓸 때만 +U 짝을 따로 잰다).
  · 띠 가장자리가 4×4×4 격자 밖에 있으면 못 본다.
  · pw.x 를 돌리지 않고 GPU 가 비었는지 보지 않는다 (러너 run_li2s_stage0_kgy.sh MODE=S08 의 몫).
  · selftest 의 출력은 가짜다 (k 점 목록만 진짜 QE 가 우리 입력에 쓴 것 · li2s_gap_klists_qe74.json) — 실제 수렴 · 시간 · 메모리는 못 본다.
"""
from __future__ import annotations

import argparse
import copy
import glob
import gzip
import json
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
import li2s_stage0_refs as F  # noqa: E402
import li2s_stage0_run as D  # noqa: E402
import li2s_screen as S  # noqa: E402
import build_neb_inputs as BN  # noqa: E402

Stop = D.Stop
TOOL_SHA16 = S._sha256_file(os.path.abspath(__file__))[:16]

# ---------------------------------------------------------------- 박아 둔 것 (블록 노트와 같은 수)
CELLS = ('undoped', 'Zr8c', 'Zr4b', 'CuI', 'Se')            # 도는 차례 — 기준 셀 먼저 · G1 에 쓰는 셋 · 기록만 하는 Se
SITE = {'Zr8c': '8c', 'Zr4b': '4b'}
G0_FILE = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/g0/g0_verdict.json', '4c6be99fd3131c99788a0bb51652a60259f4ba1aeaefca08fcab31d5bf13e17f')
E_TOL_EV = D.SP_DFT_TOL_EV                                  # SCF ↔ 앞 계산 (같은 구조 · 같은 설정인지 · eV/셀 · S0-4 첫 SCF 대조와 같은 문턱)
GAMMA_TOL_EV = 0.01                                         # Γ 점의 가장 높은 찬 띠 · 가장 낮은 빈 띠 — SCF ↔ nscf (eV)
DENSITY = ('charge-density.dat', 'charge-density.hdf5')     # QE 가 쓰는 밀도 파일 (빌드에 따라 하나)
XML = 'data-file-schema.xml'
SCHEMA = {'plan': 'li2s_s08_plan/v1', 'meta': 'li2s_s08_run/v1', 'job': 'li2s_s08_job/v1', 'out': 'li2s_s08_collect/v1', 'g1': 'li2s_g1_verdict/v1'}
JOBS = tuple({'job': f'{k.upper()}_{c}', 'kind': k, 'cell': c, 'dir': c.lower(), 'prefix': 'e4g_' + c.lower(), 'input': k + '.in', 'out': k + '.out', 'bin': 'pw'}
             for c in CELLS for k in ('scf', 'nscf'))
KLISTS = os.path.join(HERE, 'li2s_gap_klists_qe74.json')


def mask(s):
    """화면에 나가는 이유 글에서 소수를 가린다 (띠틈 · 에너지가 화면에 안 나가게 · 전문은 기록에)."""
    return re.sub(r'-?\d+\.\d+(?:[eEdD][-+]?\d+)?', '…', str(s))


# ---------------------------------------------------------------- 셀 다섯 · 계획
def load_g0(ctx, root=None, pin=None):
    """G0 판정 파일 (지문) → g0. 통과가 아니면 Stop (카드 — E4 의 nscf 는 G0 판정 뒤)."""
    rel, want = pin or G0_FILE
    p = os.path.join(root or S.ROOT, rel)
    if not os.path.isfile(p) or S._sha256_file(p) != want:
        raise Stop(f'{rel} 의 지문이 박아 둔 값과 다르다 (또는 없다) — G0 판정 없이 띠틈을 돌리지 않는다')
    v = D._read_json(p)
    if v.get('schema') != 'li2s_g0_verdict/v1' or v.get('manifest_sha256') != ctx['seal']:
        raise Stop('G0 판정이 다른 봉인의 것이다')
    if (v.get('g0') or {}).get('pass') is not True:
        raise Stop('G0 불통과 — 띠틈 계산을 하지 않는다 (카드 §4)')
    return v['g0']


def cells_of(ctx, src, g0):
    """{셀: 구조 · 앞 계산 에너지 · G1 이 묶는 이름표}. 이름표의 geometry_hash · g0_parent 는 G0 이 묶은 C* (이완 전) 해시다 — gate_g1 이 그 값을 본다."""
    inp = D.parse_scf_in(open(src.path('S0', 'qe/undoped/scf.in'), encoding='utf-8').read())
    fw = src.json('S0', 'picks/forward/undoped.json')
    gh = D.geometry_hash(inp['cell'], inp['symbols'], inp['positions'])
    if gh != fw['geometry_hash'] or src.undoped_dft_eV is None:
        raise Stop('무도핑 S0-2 입력의 구조가 S0 기록과 다르다 (또는 에너지가 없다)')
    out = {'undoped': {'symbols': inp['symbols'], 'positions_A': inp['positions'], 'cell_A': inp['cell'], 'structure_hash': gh, 'energy_ref_eV': src.undoped_dft_eV,
                       'label': {'site': None, 'geometry_hash': gh, 'orbit_id': 'undoped', 'g0_parent': None}}}
    for c in CELLS[1:]:
        r = src.e4['E4_' + c]
        parent = r['source_geometry_hash']
        if c != 'Se' and (g0.get('e4_parents') or {}).get(c) != parent:
            raise Stop(f'{c}: S0-4 셀의 부모 구조가 G0 판정이 묶은 것과 다르다')
        if c in SITE and g0['criteria']['3'].get('geometry_hash_' + SITE[c]) != parent:
            raise Stop(f'{c}: G0 ③ 이 묶은 {SITE[c]} 자리 구조가 아니다')
        e = r['energy']
        if r['state'] != 'ok' or not S.is_ok(e) or e.get('unit') != 'eV/cell':
            raise Stop(f'{c}: S0-4 이완 에너지가 ok 가 아니다')
        out[c] = {'symbols': r['symbols'], 'positions_A': r['positions_A'], 'cell_A': r['cell_A'], 'structure_hash': r['geometry_hash'], 'energy_ref_eV': e['value'],
                  'label': {'site': SITE.get(c), 'geometry_hash': parent, 'orbit_id': r['orbit_id'], 'g0_parent': parent}}
    for c, x in out.items():
        if D.composition(x['symbols']) != S.G0_ROLE_COMPOSITION['undoped' if c == 'undoped' else 'E4_' + c]:
            raise Stop(f'{c}: 조성이 카드의 셀과 다르다')
    return out


def render(ctx, cell, job, pdir=None):
    """잡 하나의 QE 입력 글 (neutral_cell_inputs 의 scf · nscf 글 그대로) → (글, 메타)."""
    with tempfile.TemporaryDirectory(prefix='li2s_s08_') as td:
        m = BN.neutral_cell_inputs(td, job['prefix'], D._atoms(cell['symbols'], cell['positions_A'], cell['cell_A']), dict(ctx['pool']), pdir or ctx['pseudo_dir'],
                                   job['kind'], target_formula=D.composition(cell['symbols']), orbit_id=cell['label']['orbit_id'], manifest_sha256=ctx['seal'],
                                   pseudo_dir_run='../pseudo')
        return open(m['path'], encoding='utf-8').read(), m


def make_plan(ctx, src, cells):
    """잡 열 개의 입력 지문 · 이름표 · 기준 → 계획 (실수는 안 넣는다). 해시 하나로 묶는다."""
    jobs = {}
    for j in JOBS:
        txt, m = render(ctx, cells[j['cell']], j)
        jobs[j['job']] = {'input_sha256': D._sha_txt(txt), 'kpts': list(m['kpts']), 'nelec': m['nelec'], 'nbnd': m['nbnd']}
    q = ctx['m']['qe']
    if any(jobs[f'NSCF_{c}']['kpts'] != list(q['e4_nscf_k']) for c in CELLS):
        raise Stop('nscf 격자가 봉인 매니페스트의 e4_nscf_k 가 아니다')
    return {'schema': SCHEMA['plan'], 'mode': 'S08', 'manifest_sha256': ctx['seal'], 'sources': {k: list(v) for k, v in src.src.items()}, 'g0': list(G0_FILE),
            'cells': {c: {'structure_hash': cells[c]['structure_hash'], 'label': cells[c]['label'], 'nat': len(cells[c]['symbols'])} for c in CELLS},
            'jobs': jobs, 'rules': {'E_TOL_EV': str(E_TOL_EV), 'GAMMA_TOL_EV': str(GAMMA_TOL_EV), 'G1_dgap_eV': str(S.THRESH['G1_dgap'][0])}}


def plan_line(plan):
    return (f"S0-8 띠틈 {len(CELLS)} 셀 — SCF {len(CELLS)} (k {'×'.join(map(str, plan['jobs']['SCF_undoped']['kpts']))}) → 고정 점유 nscf {len(CELLS)} "
            f"(k {'×'.join(map(str, plan['jobs']['NSCF_undoped']['kpts']))} · 띠 {plan['jobs']['NSCF_undoped']['nbnd']}–{plan['jobs']['NSCF_CuI']['nbnd']}) · "
            f"차례 {' → '.join(CELLS)} · 계획 {F.canon_sha(plan)[:12]}…")


# ---------------------------------------------------------------- 실행 폴더
def init_run(ctx, cells, plan, R, log=print):
    for fn in ('run_meta.json', 'neb_meta.json', 'dft_meta.json', 'refs_meta.json'):
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{D._rel(R)} 는 다른 단계의 실행 폴더다 ({fn}) — 섞지 않는다')
    want = {'schema': SCHEMA['meta'], 'mode': 'S08', 'manifest_sha256': ctx['seal'], 'plan_sha256': F.canon_sha(plan)}
    mp = os.path.join(R, 'gap_meta.json')
    if os.path.exists(mp):
        old = D._read_json(mp)
        bad = [k for k in want if old.get(k) != want[k]]
        if bad:
            raise Stop(f"{D._rel(R)} 의 {' · '.join(bad)} 가 이번 것과 다르다 — 섞지 않는다")
        F.heal_tail(R, log)
        return 'exists'
    D.stage_pseudo(ctx, os.path.join(R, 'jobs', 'pseudo'))
    for j in JOBS:
        d = os.path.join(R, 'jobs', j['dir'])
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, j['input']), 'w', encoding='utf-8') as fh:
            fh.write(render(ctx, cells[j['cell']], j)[0])
    D._write_json(os.path.join(R, 'gap_plan.json'), plan)
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE=S08\nJOBS={len(JOBS)}\nJOB_LIST={' '.join(j['job'] for j in JOBS)}\n")
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


def load_run(ctx, R, expect=None):
    mp, pp = os.path.join(R, 'gap_meta.json'), os.path.join(R, 'gap_plan.json')
    if not os.path.exists(mp) or not os.path.exists(pp):
        raise Stop(f'{D._rel(R)} 에 gap_meta · gap_plan 이 없다 — dft-init 먼저 (러너가 한다)')
    meta, plan = D._read_json(mp), D._read_json(pp)
    if meta.get('schema') != SCHEMA['meta'] or meta.get('manifest_sha256') != ctx['seal'] or F.canon_sha(plan) != meta.get('plan_sha256'):
        raise Stop(f'{D._rel(R)}: 봉인 · 계획이 init 때와 다르다')
    F.check_expect(plan, expect)
    return meta, plan


def load_jobs(ctx, meta, R):
    out, p, names = {}, os.path.join(R, 'jobs.jsonl'), {j['job'] for j in JOBS}
    for r in (F._jsonl(p) if os.path.exists(p) else []):
        if r.get('schema') != SCHEMA['job'] or r.get('manifest_sha256') != ctx['seal'] or r.get('plan_sha256') != meta['plan_sha256'] or r.get('job') not in names \
                or r['job'] in out or r.get('state') not in ('ok', 'flagged', 'failed'):
            raise Stop(f"jobs.jsonl 의 기록 {r.get('job')!r} 이 이번 것이 아니거나 두 번이다")
        out[r['job']] = r
    return out


# ---------------------------------------------------------------- 출력 판독
def read_out(text):
    """pw.x 출력 한 조각 → 머리 · 수렴 · 멈춤 · 오류 (값 판정은 judge_*)."""
    p, q = D.parse_qe_scf(text), D.parse_qe_relax(text)
    p.update(stopped=q['stopped'], oom=q['oom'], error=q['error'] or p['error'])
    return p


def _early(segs):
    """조각마다 GPU 로 돌았나 · 마지막 조각이 끝났나 → (코드, 이유) 또는 None (끝까지 돈 출력)."""
    nogpu = [n for n, t in segs for q in (read_out(t),) if q['header_done'] and not q['gpu']]
    if nogpu:
        return 0, f"GPU 줄 없음 ({', '.join(nogpu)} — CPU 로 돈 조각)"
    p = read_out(segs[-1][1])
    if p['stopped']:
        return 4, '깨끗이 멈춤 — 다시 붙이면 이 잡을 처음부터 다시 돈다'
    if p['oom']:
        return 3, 'GPU 메모리 오류'
    if p['error']:
        return 3, f"QE 오류 ({p['error']})"
    if p['not_converged']:
        return 0, 'SCF 미수렴'
    return None if p['complete'] else (3, D.QE_CRASH)


def edge_at_gamma(text, nelec):
    """Γ 점 띠 블록 → (가장 높은 찬 띠, 가장 낮은 빈 띠) eV. 못 찾으면 None."""
    for _, k, e in S._parse_pwscf_band_blocks(S._last_pwscf_segment(text)) or ():
        if k is not None and max(abs(x) for x in k) < 1e-6 and len(e) > nelec // 2:
            return e[nelec // 2 - 1], e[nelec // 2]
    return None


def judge_scf(ctx, cell, segs):
    """SCF 조각들 → (코드, 상태, 이유, 잰 것). 코드 0 = 기록 (ok · failed) · 3 = 크래시 · 오류 · 메모리 (멈춤) · 4 = 깨끗이 멈춤."""
    p = read_out(segs[-1][1])
    info = {'n_segments': len(segs), 'n_k': p['n_k'], 'n_iter': p['n_iter_conv'], 'ram': p['ram'], 'wall_s': p['wall_s']}
    e = _early(segs)
    if e:
        return e[0], 'failed', e[1], info
    bad = []
    if not p['converged']:
        bad.append('수렴 줄이 없다')
    if p['version'] != ctx['sw']['qe']:
        bad.append(f"QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
    if p['symbols'] != list(cell['symbols']):
        bad.append('원자 목록이 입력과 다르다')
    elif float(np.abs(np.asarray(p['positions_A']) - np.asarray(cell['positions_A'], float)).max()) > D.QE_POS_TOL_A:
        bad.append('좌표가 입력과 다르다')
    if p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - np.asarray(cell['cell_A'], float)).max()) > D.QE_POS_TOL_A:
        bad.append('셀이 입력과 다르다')
    if p['n_bang'] != 1 or p['energy_Ry'] is None:
        bad.append(f"에너지 줄 {p['n_bang']} 개 (하나여야)")
    else:
        info.update(energy_Ry=p['energy_Ry'], minus_ref_eV=p['energy_Ry'] * D.RY_EV - cell['energy_ref_eV'])
        if abs(info['minus_ref_eV']) > E_TOL_EV:
            bad.append(f'앞 계산 (S0-2 · S0-4) 과 에너지가 {E_TOL_EV:g} eV/셀 넘게 다르다 — 같은 구조 · 같은 설정이 아니다')
    try:
        S._validate_pwscf_gap(segs[-1][1], role='scf', expected_degauss_Ry=float(ctx['m']['qe']['degauss_Ry']))
    except ValueError as x:
        bad.append(f'띠 표를 못 읽는다: {x}')
    return 0, 'failed' if bad else 'ok', ' · '.join(bad) or None, info


def judge_nscf(ctx, plan, name, scf_text, segs):
    """nscf 조각들 + 그 SCF 출력 → (코드, 상태, 표지, 이유, 잰 것, 띠틈 기록). 띠틈은 봉인 판독기 e4_gap_record 가 읽는다."""
    p, pj, lab = read_out(segs[-1][1]), plan['jobs'][f'NSCF_{name}'], plan['cells'][name]['label']
    info = {'n_segments': len(segs), 'n_k': p['n_k'], 'ram': p['ram'], 'wall_s': p['wall_s']}
    e = _early(segs)
    if e:
        return e[0], 'failed', [], e[1], info, None
    if p['version'] != ctx['sw']['qe']:
        return 0, 'failed', [], f"QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}", info, None
    g = S.e4_gap_record(scf_text, segs[-1][1], ctx['m'], expected_nbnd_nscf=pj['nbnd'], **lab)
    if g['status'] not in ('ok', 'flagged'):
        return 0, 'failed', [], str(g.get('reason') or g.get('why') or g), info, None
    a, b = edge_at_gamma(scf_text, pj['nelec']), edge_at_gamma(segs[-1][1], pj['nelec'])
    if a is None or b is None:
        return 0, 'failed', [], 'Γ 점의 띠를 못 읽었다 (SCF 또는 nscf)', info, g
    info['gamma_shift_eV'] = [b[0] - a[0], b[1] - a[1]]
    if max(abs(x) for x in info['gamma_shift_eV']) > GAMMA_TOL_EV:
        return 0, 'failed', [], f'Γ 점의 띠 가장자리가 SCF 와 nscf 에서 {GAMMA_TOL_EV:g} eV 넘게 다르다 — 다른 밀도를 읽었거나 덜 풀렸다', info, g
    return 0, g['status'], list(g.get('flags') or ()), None, info, g


# ---------------------------------------------------------------- 밀도 (SCF → nscf)
def save_dir(d, job):
    return os.path.join(d, 'tmp', job['prefix'] + '.save')


def keep_density(d, job):
    """SCF 가 남긴 밀도 파일의 지문 · 구조 글 (xml) 사본 → 기록. nscf 가 끊겨도 같은 밀도에서 다시 시작하게 한다."""
    sv = save_dir(d, job)
    have = [f for f in DENSITY if os.path.isfile(os.path.join(sv, f))]
    if len(have) != 1 or not os.path.isfile(os.path.join(sv, XML)):
        return None
    shutil.copyfile(os.path.join(sv, XML), os.path.join(d, 'scf_' + XML))
    return {'file': have[0], 'sha256': S._sha256_file(os.path.join(sv, have[0])), 'xml_sha256': S._sha256_file(os.path.join(d, 'scf_' + XML))}


def ready_density(d, job, rec):
    """nscf 앞 — 밀도가 SCF 가 남긴 그것인지 보고, 구조 글 (끊긴 nscf 가 고쳐 썼을 수 있다) 을 SCF 때 것으로 되돌린다."""
    sv, x = save_dir(d, job), os.path.join(d, 'scf_' + XML)
    p = os.path.join(sv, rec['file'])
    if not os.path.isfile(p) or S._sha256_file(p) != rec['sha256'] or not os.path.isfile(x) or S._sha256_file(x) != rec['xml_sha256']:
        raise Stop(f"{job['job']}: SCF 가 남긴 밀도 파일이 없거나 달라졌다 — nscf 를 돌리지 않는다 (사용자 결정 · 그 셀의 SCF 부터 다시)")
    shutil.copyfile(x, os.path.join(sv, XML))


# ---------------------------------------------------------------- 잡
def finalize(ctx, cells, meta, plan, R, job, log=print):
    d = os.path.join(R, 'jobs', job['dir'])
    segs = D._segments(d, job['out'])
    if not segs:
        return 3, '출력 없음'
    fl, gap, dens = [], None, None
    if job['kind'] == 'scf':
        code, st, why, info = judge_scf(ctx, cells[job['cell']], segs)
        if code == 0 and st == 'ok':
            dens = keep_density(d, job)
            if dens is None:
                st, why = 'failed', 'SCF 가 밀도 파일을 남기지 않았다'
    else:
        code, st, fl, why, info, gap = judge_nscf(ctx, plan, job['cell'], D._segments(d, 'scf.out')[-1][1], segs)
    if code:
        return code, why
    rec = {'schema': SCHEMA['job'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'job': job['job'], 'kind': job['kind'], 'cell': job['cell'],
           'state': st, 'flags': fl, 'reason': why, 'result': info, 'gap': gap, 'density': dens, 'input_sha256': plan['jobs'][job['job']]['input_sha256'],
           'segments': [{'file': n, 'sha256': D._sha_txt(t)} for n, t in segs], 'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')}
    D.append_jsonl(os.path.join(R, 'jobs.jsonl'), rec)
    log(f"  {job['job']}: {'읽음' if st != 'failed' else 'failed'}{(' — ' + mask(why)[:200]) if why else ''}")     # 표지 (metallic) 는 값에 가까워 화면에 안 낸다
    return 0, st


def next_job(ctx, cells, meta, plan, R, log=print):
    """다음 잡 → 러너가 읽는 KEY=VALUE. 기록된 잡 (실패도 기록) 은 건너뛰고, SCF 가 ok 가 아닌 셀의 nscf 도 건너뛴다. 끊긴 출력은 조각으로 옮기고 그 잡만 처음부터.
    QE 오류 · 메모리로 끝난 잡은 되풀이하지 않는다."""
    D.verify_pp(ctx, os.path.join(R, 'jobs', 'pseudo'))
    for job in JOBS:
        done = load_jobs(ctx, meta, R)
        if job['job'] in done:
            continue
        scf = done.get(f"SCF_{job['cell']}")
        if job['kind'] == 'nscf' and scf['state'] != 'ok':
            continue
        d = os.path.join(R, 'jobs', job['dir'])
        inp, out = os.path.join(d, job['input']), os.path.join(d, job['out'])
        if not os.path.isfile(inp) or S._sha256_file(inp) != plan['jobs'][job['job']]['input_sha256']:
            raise Stop(f"{job['job']}: {job['input']} 이 계획과 다르다 — 돌리지 않는다")
        if os.path.exists(out) and os.path.getsize(out) == 0:
            os.unlink(out)
        if os.path.exists(out):
            code, msg = finalize(ctx, cells, meta, plan, R, job, log)
            if code == 0:
                continue
            if code == 3 and msg != D.QE_CRASH:
                return {'STOP_WHY': f"{job['job']}: 앞 조각이 {mask(msg)} 로 끝났다 — 같은 오류를 되풀이하지 않는다 (사용자 결정)"}
            log(f"  {job['job']}: 앞 조각 ({mask(msg)}) → {job['out']}.seg{D._rotate(d, job['out'])} · 처음부터")
        if job['kind'] == 'scf':
            D._drop_scratch(d)
        else:
            ready_density(d, job, scf['density'])
        D._clear_exit(d, job['prefix'])
        return {'JOB': job['job'], 'KIND': job['kind'], 'BIN': job['bin'], 'DIR': d, 'INPUT': job['input'], 'OUT': job['out'], 'PREFIX': job['prefix'],
                'SEG': str(len(D._segments(d, job['out'])) + 1), 'MODE': 'fresh', 'SPCHECK': '0'}
    return {'JOB': ''}


# ---------------------------------------------------------------- 회수 · 판정 줄 · 내보내기
def collect(ctx, meta, plan, R, log=print):
    """gap_collect/e4_gap.json — 셀마다 띠틈 기록. 쓴 뒤에 다 읽히지 않은 셀이 있으면 Stop."""
    jobs = load_jobs(ctx, meta, R)
    rows = {}
    for c in CELLS:
        s, n = jobs.get(f'SCF_{c}'), jobs.get(f'NSCF_{c}')
        if s is None or (s['state'] == 'ok' and n is None):
            raise Stop(f'{c}: 아직 안 돈 잡이 있다')
        last = n or s
        rows[c] = {'state': last['state'], 'flags': last['flags'], 'reason': last['reason'], 'gap': last['gap'] if last['state'] != 'failed' else None}
    tmp, final = os.path.join(R, 'gap_collect.tmp'), os.path.join(R, 'gap_collect')
    for p in (tmp, final):
        if os.path.isdir(p):
            shutil.rmtree(p)
    D._write_json(os.path.join(tmp, 'e4_gap.json'), {'schema': SCHEMA['out'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'tool': TOOL_SHA16, 'cells': rows})
    os.rename(tmp, final)
    bad = [c for c in CELLS if rows[c]['state'] == 'failed']
    log(f'  회수 — 띠틈을 읽은 셀 {len(CELLS) - len(bad)}/{len(CELLS)}')
    if bad:
        raise Stop(f"띠틈을 못 읽은 셀 {', '.join(bad)} — G1 의 재료가 모자란다 (사용자 결정)")


def verdict(R):
    """결과 전 기준과 대조한 한 줄 (값은 안 싣는다)."""
    st = {'scf': 0, 'nscf': 0, 'failed': 0}
    jp = os.path.join(R, 'jobs.jsonl')
    for r in (F._jsonl(jp) if os.path.exists(jp) else []):
        st['failed' if r['state'] == 'failed' else r['kind']] += 1
    n = len(CELLS)
    core = f"SCF {st['scf']}/{n} · nscf {st['nscf']}/{n}" + (f" · 실패 {st['failed']}" if st['failed'] else '')
    stop, paused = F._last_line(os.path.join(R, 'STOPPED.txt')), F._last_line(os.path.join(R, 'PAUSED.txt'), 200)
    tail = ' — G1 판정은 회수 뒤 저장소에서 (도구 g1 · 문턱은 카드 §4)'
    if stop:
        return f'판정 S0-8 멈춤 (사용자 결정) ({core}){tail} · 멈춘 자리: {stop}'
    if paused:
        return f'판정 S0-8 잠깐 멈춤 (다시 붙이면 이어 돈다) ({core}){tail} · {paused}'
    if os.path.isdir(os.path.join(R, 'gap_collect')) and st['nscf'] == n and not st['failed']:
        return f'판정 S0-8 기준 채움 ({core}){tail}'
    return f'판정 S0-8 진행 중 ({core}){tail}'


def export(ctx, R, out, log=print):
    """회수 묶음 — 계획 · 잡 기록 · 입력 (평문) · 출력 (gz) · 회수 표 · 판 · 벽시계 · GPU 표본 · SHA256SUMS. 이미 있으면 Stop."""
    if os.path.lexists(os.path.abspath(out)):
        raise Stop(f'{D._rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    meta, _ = load_run(ctx, R)
    jobs, tmp, n_out = load_jobs(ctx, meta, R), out + '.tmp', 0
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    for fn in ('gap_meta.json', 'gap_plan.json', 'plan.txt', 'software.json', 'STOPPED.txt', 'PAUSED.txt', 'run.mode', 'gpu_gate.txt', 'cap.txt', 'segments.tsv',
               'jobs.jsonl', 'gpumem.csv'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    for j in JOBS:
        d, od = os.path.join(R, 'jobs', j['dir']), os.path.join(tmp, 'jobs', j['dir'])
        os.makedirs(od, exist_ok=True)
        shutil.copyfile(os.path.join(d, j['input']), os.path.join(od, j['input']))
        for name, txt in D._segments(d, j['out']):
            with open(os.path.join(od, name + '.gz'), 'wb') as fh:
                fh.write(D._gz_bytes(txt.encode('utf-8')))
            n_out += 1
    if os.path.isdir(os.path.join(R, 'gap_collect')):
        shutil.copytree(os.path.join(R, 'gap_collect'), os.path.join(tmp, 'gap_collect'))
    used = D.dft_cost(R)
    D._write_json(os.path.join(tmp, 'timings.json'), {'jobs': [{'job': r['job'], 'state': 'failed' if r['state'] == 'failed' else 'read', 'n_k': r['result'].get('n_k'),
                                                                'wall_s': r['result'].get('wall_s'), 'ram': r['result'].get('ram')} for r in jobs.values()],
                                                      'dft_used_s': used, 'gpu': D._gpu_samples(R)})
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    D._write_json(os.path.join(tmp, 'export_state.json'), {'mode': 'S08', 'jobs': len(jobs), 'of': len(JOBS), 'outputs': n_out,
                                                           'collect': os.path.isdir(os.path.join(tmp, 'gap_collect')), 'verdict': verdict(R)})
    n = len([fn for _, _, fns in os.walk(tmp) for fn in fns])
    D.resum(tmp)
    os.rename(tmp, out)
    log(f'  내보냄 {n + 1} 파일 · 잡 {len(jobs)}/{len(JOBS)} · 출력 조각 {n_out} · DFT GPU {used / 3600:.2f} h')


# ---------------------------------------------------------------- G1 (회수 뒤 · 저장소에서)
def gate_from_gaps(ctx, g0, gaps):
    """셀마다의 띠틈 기록 → Δgap (도핑 − 무도핑) → 봉인 판독기 gate_g1."""
    dg = {c: S.dgap_record(gaps[c], gaps['undoped']) for c in CELLS[1:]}
    return S.gate_g1(g0, dgap_cui=dg['CuI'], dgap_zr_8c=dg['Zr8c'], dgap_zr_4b=dg['Zr4b'], manifest=ctx['m']), dg


def run_g1(ctx, src, g0, raw):
    """회수 폴더 → G1. SHA256SUMS 를 다시 세고 · 계획이 지금 저장소로 만든 것과 같은지 보고 · 출력을 다시 읽어 띠틈 기록을 새로 만든 뒤 (올라온 것과 같아야) 판정한다."""
    for ln in open(os.path.join(raw, 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        if S._sha256_file(os.path.join(raw, p)) != h:
            raise Stop(f'{p} 가 SHA256SUMS 와 다르다')
    cells = cells_of(ctx, src, g0)
    meta, plan = load_run(ctx, raw)
    if F.canon_sha(plan) != F.canon_sha(make_plan(ctx, src, cells)):
        raise Stop('회수한 계획이 지금 저장소로 다시 만든 계획과 다르다')
    doc, jobs, gaps = D._read_json(os.path.join(raw, 'gap_collect', 'e4_gap.json')), load_jobs(ctx, meta, raw), {}
    if doc.get('schema') != SCHEMA['out'] or doc.get('manifest_sha256') != ctx['seal'] or doc.get('plan_sha256') != meta['plan_sha256']:
        raise Stop('gap_collect/e4_gap.json 이 다른 봉인 · 계획의 것이다')
    for c in CELLS:
        segs = {}
        for k in ('scf', 'nscf'):
            segs[k] = []
            for s in (jobs.get(f'{k.upper()}_{c}') or {}).get('segments') or []:
                p = os.path.join(raw, 'jobs', c.lower(), s['file'] + '.gz')
                t = gzip.open(p, 'rt', encoding='utf-8').read() if os.path.isfile(p) else ''
                if D._sha_txt(t) != s['sha256']:
                    raise Stop(f"{c}: {s['file']} 가 kgy 에서 읽은 출력이 아니다")
                segs[k].append((s['file'], t))
        if not segs['scf'] or not segs['nscf']:
            raise Stop(f'{c}: SCF · nscf 출력이 다 있지 않다 — 판정하지 않는다')
        r1, r2 = judge_scf(ctx, cells[c], segs['scf']), judge_nscf(ctx, plan, c, segs['scf'][-1][1], segs['nscf'])
        if r1[:2] != (0, 'ok') or r2[0] != 0 or r2[1] not in ('ok', 'flagged'):
            raise Stop(f'{c}: 다시 읽으니 기준을 못 채운다 ({mask(r1[2] or r2[3])}) — 판정하지 않는다')
        if F.canon_sha(r2[5]) != F.canon_sha(doc['cells'][c]['gap']):
            raise Stop(f'{c}: 다시 읽은 띠틈 기록이 올라온 기록과 다르다 — 판정하지 않는다')
        gaps[c] = r2[5]
    g1, dg = gate_from_gaps(ctx, g0, gaps)
    return g1, dg, gaps


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description='Li₂S 양극 도핑 0 단계 — kgy S0-8 구동기 (띠틈)')
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('check', 'dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export', 'g1'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name not in ('check', 'dft-plan', 'g1'):
            p.add_argument('--run', required=True)
        if name in ('dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-collect'):
            p.add_argument('--expect-plan')
        if name == 'check':
            p.add_argument('--qe-out')
            p.add_argument('--write-sw')
        if name == 'dft-check':
            p.add_argument('--job', required=True)
        if name == 'status':
            p.add_argument('--write-verdict', action='store_true')
        if name in ('export', 'g1'):
            p.add_argument('--out', required=name == 'export')
        if name == 'g1':
            p.add_argument('--raw', required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    if not a.cmd:
        ap.print_help()
        return 2
    if a.cmd == 'check':
        return D.main(['check', '--expect-seal', a.expect_seal] + [x for k, v in (('--qe-out', a.qe_out), ('--write-sw', a.write_sw)) if v for x in (k, v)])
    err = lambda s: print(s, file=sys.stderr, flush=True)
    try:
        ctx = D.load_context(a.expect_seal)
        R = os.path.abspath(a.run) if getattr(a, 'run', None) else None
        if a.cmd == 'status':
            line = verdict(R)
            print(line)
            if a.write_verdict:
                with open(os.path.join(R, 'verdict.txt'), 'w', encoding='utf-8') as fh:
                    fh.write(line + '\n')
            return 0
        if a.cmd == 'dft-cost':
            print(f'USED_S={D.dft_cost(R)}')
            return 0
        if a.cmd == 'export':
            export(ctx, R, os.path.abspath(a.out))
            return 0
        src = F.Sources(ctx)
        g0 = load_g0(ctx)
        if a.cmd == 'g1':
            g1, dg, gaps = run_g1(ctx, src, g0, a.raw)
            if a.out:
                D._write_json(a.out, {'schema': SCHEMA['g1'], 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'g1': g1, 'dgap': dg, 'gaps': gaps})
            print(f"  G1: {g1['state']} — {mask(g1.get('next') or g1.get('why'))}")
            return 0 if g1['state'] in ('pass', 'close', 'user_decision') else 1
        cells = cells_of(ctx, src, g0)
        if a.cmd in ('dft-plan', 'dft-init'):
            plan = make_plan(ctx, src, cells)
            F.check_expect(plan, a.expect_plan)
            if a.cmd == 'dft-plan':
                print(f'  {plan_line(plan)}\n  G0 판정 = 통과 (지문 맞음)\n  PLAN_SHA={F.canon_sha(plan)}')
                return 0
            os.makedirs(R, exist_ok=True)
            print(f"  실행 폴더 {D._rel(R)} — {'처음' if init_run(ctx, cells, plan, R) == 'new' else '이어서 (같은 봉인 · 계획)'}")
            return 0
        meta, plan = load_run(ctx, R, a.expect_plan)
        if a.cmd == 'dft-collect':
            collect(ctx, meta, plan, R)
            return 0
        if a.cmd == 'dft-next':
            print(''.join(f"{k}={str(v).replace(chr(10), ' ')}\n" for k, v in next_job(ctx, cells, meta, plan, R, err).items()), end='')
            return 0
        if a.cmd == 'dft-check':
            job = next((j for j in JOBS if j['job'] == a.job), None)
            if job is None:
                raise Stop(f'모르는 잡 {a.job!r}')
            if a.job in load_jobs(ctx, meta, R):
                print(f'  {a.job}: 이미 기록됨')
                return 0
            code, msg = finalize(ctx, cells, meta, plan, R, job)
            if code:
                print(f'  {a.job}: {mask(msg)}')
            return code
    except Stop as e:
        print(f'⛔ {e}', flush=True)
        return 2
    return 2


# ---------------------------------------------------------------- 시험 대역 (가짜 QE 출력) — 진짜 계산과 무관 · k 점 목록만 진짜
FAKE_GAP = {'undoped': 5.0, 'Zr8c': 5.05, 'Zr4b': 4.7, 'CuI': 4.6, 'Se': 4.9}      # 꾸민 띠틈 (eV)
FAKE_NOCOLON = {'crash', 'oom', 'error'}


def _fake_parts(text, pdir, cell, e_Ry, gap, mode='conv'):
    """scf · nscf 입력 글 → (가짜 출력 토막들, 종료 코드). 같이 쓰는 mode: conv · crash · oom · error · nogpu · version · badk (k 가중치 하나 바꿈) ·
    scf: noconv · off (에너지 0.02 eV 어긋남) · moved (좌표 어긋남) · twobang — nscf: metal · smear (번짐 점유) · few (띠 수 모자람) · gshift (Γ 띠 0.05 eV 어긋남) · otherdir (다른 폴더의 밀도)."""
    inp = D.parse_scf_in(text)
    kind, syms, A, pos = inp['calculation'], inp['symbols'], np.asarray(inp['cell'], float), np.asarray(inp['positions'], float)
    alat = float(np.linalg.norm(A[0])) / S.BOHR_TO_A
    pp = dict(re.findall(r'^\s+([A-Z][a-z]?)\s+[\d.]+\s+(\S+\.UPF)\s*$', text, re.M | re.I))
    nel = int(round(sum(BN.zval(os.path.join(pdir, pp[s])) for s in syms)))
    mb = re.search(r'nbnd\s*=\s*(\d+)', text)
    nb, nocc = (int(mb.group(1)) if mb else int(round(1.2 * nel / 2))), nel // 2
    if mode == 'few':
        nb -= 10
    ks = [list(r) for r in json.load(open(KLISTS, encoding='utf-8'))['cells'][cell][str(inp['kpts'][0])]]
    head = D._fake_pw_head('PWSCF', A, syms, pos + (0.01 if mode == 'moved' else 0.0), version='7.3' if mode == 'version' else '7.4.1', gpu=mode != 'nogpu',
                           nstep=None, ram='12.61 GB', nk=len(ks))
    if mode == 'badk':
        ks[1][3] *= 2.0
    smear = kind == 'scf' or mode == 'smear'
    kt = [f'     number of k points= {len(ks):5d}' + ('  gaussian smearing, width (Ry)=  0.0050' if smear else ''), '                       cart. coord. in units 2pi/alat']
    fmt = lambda i, v, w: f'        k({i + 1:5d}) = ({v[0]:12.7f}{v[1]:12.7f}{v[2]:12.7f}), wk ={w:12.7f}'
    kt += [fmt(i, k[:3], k[3]) for i, k in enumerate(ks)] + ['', '                       cryst. coord.']
    kt += [fmt(i, np.asarray(k[:3]) @ (A / (alat * S.BOHR_TO_A)).T, k[3]) for i, k in enumerate(ks)] + ['']
    L = []
    for ln in head:
        L += kt if ln.startswith('     number of k points=') else [ln]
        if ln.startswith('     number of atoms/cell'):
            L += [f'     unit-cell volume          = {abs(np.linalg.det(A)) / S.BOHR_TO_A ** 3:12.4f} (a.u.)^3', f'     number of electrons       = {nel:12.2f}',
                  f'     number of Kohn-Sham states= {nb:12d}']
    sv = f"./tmp/{'other' if mode == 'otherdir' else inp['prefix']}.save/"
    if kind == 'nscf':
        L += ['     The potential is recalculated from file :', f'     {sv}charge-density', '']
    parts = [L]
    if mode in FAKE_NOCOLON:
        return parts + [{'crash': ['     iteration #  1     ecut=    60.00 Ry'], 'oom': ['     Error in routine cegterg (1):', '     CUDA_ERROR_OUT_OF_MEMORY'],
                         'error': ['     Error in routine davcio (1):', '     error reading file']}[mode]], 1
    if mode == 'noconv':
        return parts + [['     End of self-consistent calculation', '', '     convergence NOT achieved after 200 iterations: stopping', '', '   JOB DONE.']], 0
    if kind == 'scf':
        parts += [[f'     iteration #{i:3d}     ecut=    60.00 Ry     beta= 0.30', '     total cpu time spent up to now is      100.0 secs'] for i in (1, 2)]
    else:
        parts += [[f'     Computing kpt #: {i + 1:5d}  of {len(ks):5d}', '     total cpu time spent up to now is      100.0 secs'] for i in range(0, len(ks), max(1, len(ks) // 3))]
    ev = []
    for i in range(len(ks)):
        top, low = -0.05 * i, gap + 0.03 * i
        if mode == 'metal' or gap <= 0:
            top, low = (0.0, 2.0) if i == 0 else (-1.0 - 0.05 * i, -0.2)
        if mode == 'gshift' and i == 0:
            top, low = top + 0.05, low + 0.05
        ev.append([top - 0.08 * (nocc - 1 - j) for j in range(nocc)] + [low + 0.03 * j for j in range(nb - nocc)])
    B = ['', '     End of self-consistent calculation' if kind == 'scf' else '     End of band structure calculation']
    for k, e in zip(ks, ev):
        B += ['', f'          k ={k[0]:7.4f}{k[1]:7.4f}{k[2]:7.4f} (  2445 PWs)   bands (ev):', ''] + [''.join(f'{x:10.4f}' for x in e[q:q + 8]) for q in range(0, len(e), 8)]
        B += ['', '     occupation numbers '] + [''.join(f'{float(q + r < nocc):9.4f}' for r in range(min(8, len(e) - q))) for q in range(0, len(e), 8)]
    vb, cb = max(e[nocc - 1] for e in ev), min(e[nocc] for e in ev)
    if smear:
        B += ['', f'     the Fermi energy is {(vb + cb) / 2:10.4f} ev', '']
    else:
        B += [f'     highest occupied, lowest unoccupied level (ev): {vb:10.4f}{cb:10.4f}', '']
    if kind == 'scf':
        bang = [f'!    total energy              = {e_Ry + (0.02 / D.RY_EV if mode == "off" else 0.0):17.8f} Ry', '     estimated scf accuracy    <          8.0E-09 Ry', '']
        B += bang * (2 if mode == 'twobang' else 1) + ['     convergence has been achieved in  14 iterations', ''] + D._fake_force_stress(syms)
    B += [f'     Writing all to output data dir ./tmp/{inp["prefix"]}.save/ :', '     XML data file, pseudopotentials, collected wavefunctions', '',
          '     PWSCF        :   9m 6.06s CPU   9m 6.72s WALL', '', '   JOB DONE.']
    return parts + [B], 0


def _fake_text(*a, **k):
    return '\n'.join('\n'.join(p) for p in _fake_parts(*a, **k)[0]) + '\n'


def _fake_refs(ctx):
    """가짜 pw.x 가 낼 SCF 에너지 (앞 계산과 같게) — {prefix: Ry}."""
    src = F.Sources(ctx)
    return {'e4g_' + c.lower(): x['energy_ref_eV'] / D.RY_EV for c, x in cells_of(ctx, src, load_g0(ctx)).items()}


def _fake_pw_main(argv):
    """시험 대역 — 가짜 pw.x 프로세스 (러너 · 블록 시험용 · QE · GPU 없음). 토막 사이에 FAKE_QE_DT 초 쉬고 <prefix>.EXIT 를 보면 깨끗이 멈춘다 (255).
    FAKE_QE_MODE = 'prefix.scf=mode,prefix.nscf=mode' · FAKE_QE_SP = {prefix: Ry} JSON 파일 · FAKE_QE_GAP = {prefix: eV} JSON 파일 · FAKE_QE_LOG = 부를 때마다 한 줄.
    SCF 는 tmp/<prefix>.save 에 밀도 · xml · 파동함수를 남기고, nscf 는 그 밀도가 없으면 QE 처럼 오류로 끝나며 xml 을 고쳐 쓴다. 빈 입력이면 머리만 내고 1."""
    inp = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ('-in', '-inp', '-input', '-i')), None)
    text = open(inp, encoding='utf-8').read() if inp and os.path.exists(inp) else ''
    out = lambda L: (sys.stdout.write('\n'.join(L) + '\n'), sys.stdout.flush())
    if not text.strip():
        out(['', '     Program PWSCF v.7.4.1 starts on 24Dec2026 at 10: 0: 0 ', '', '     Error in routine read_namelists (1):', '     empty input'])
        return 1
    q = D.parse_scf_in(text)
    pf, kind, js = q['prefix'], q['calculation'], lambda v: json.load(open(os.environ[v], encoding='utf-8')) if os.environ.get(v) else {}
    cell = next(c for c in CELLS if 'e4g_' + c.lower() == pf)
    mode = D._fake_modes('FAKE_QE_MODE').get(f'{pf}.{kind}', 'conv')
    if os.environ.get('FAKE_QE_LOG'):
        with open(os.environ['FAKE_QE_LOG'], 'a', encoding='utf-8') as fh:
            fh.write(f'pw {pf} {kind} {mode}\n')
    dt, sv = float(os.environ.get('FAKE_QE_DT', '0.05')), os.path.join('tmp', pf + '.save')
    stop = lambda: any(os.path.exists(p) for p in (pf + '.EXIT', os.path.join('tmp', pf + '.EXIT')))
    if kind == 'nscf':
        if not os.path.isfile(os.path.join(sv, DENSITY[0])) or open(os.path.join(sv, XML)).read() != f'<scf {pf}/>\n':
            out(['     Program PWSCF v.7.4.1 starts on 24Dec2026 at 10: 0: 0 ', '     Error in routine read_rhog (1):', '     error opening file'])
            return 1
        with open(os.path.join(sv, XML), 'w') as fh:
            fh.write(f'<nscf {pf}/>\n')
    parts, rc = _fake_parts(text, q['pseudo_dir'], cell, js('FAKE_QE_SP').get(pf, -2500.0), js('FAKE_QE_GAP').get(pf, FAKE_GAP[cell]), 'conv' if mode in ('hang', 'nodens') else mode)
    os.makedirs(sv, exist_ok=True)
    for i, L in enumerate(parts):
        if i == len(parts) - 1 and kind == 'scf' and rc == 0:
            for fn, s in ((XML, f'<scf {pf}/>\n'), ('wfc1.dat', 'x')) + (() if mode == 'nodens' else ((DENSITY[0], f'rho {pf}\n'),)):
                with open(os.path.join(sv, fn), 'w') as fh:
                    fh.write(s)
        out(L)
        time.sleep(dt)
        while mode == 'hang' and i == 1 and not stop():
            time.sleep(dt)
        if stop():
            out(['', '     Program stopped by user request', '', '   JOB DONE.'])
            return 255
    return rc


def _selftest():
    import contextlib
    import io
    res, t_start = [0, 0], time.monotonic()
    quiet = lambda s: None

    def chk(c, msg):
        res[0] += 1
        res[1] += bool(c)
        print(('  ✓ ' if c else '  ✗ ') + msg, flush=True)

    def stops(fn, needle, exc=Stop):
        try:
            fn()
        except exc as e:
            if needle in str(e):
                return True
            print(f'    (다른 이유로 멈춤: {str(e)[:200]})', flush=True)
        except Exception as e:   # 기대한 멈춤이 아니다 — 시험 실패로 세고 이어 간다
            print(f'    (다른 예외 {type(e).__name__}: {str(e)[:200]})', flush=True)
        return False

    tmp, env0 = tempfile.mkdtemp(prefix='li2s_gap_st_'), dict(os.environ)
    try:
        ctx = D.load_context(S._load(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256'])
        src, g0 = F.Sources(ctx), load_g0(ctx)
        # ① G0 판정 · 셀 다섯
        cells = cells_of(ctx, src, g0)
        chk(g0['pass'] is True and tuple(cells) == CELLS and all(len(x['symbols']) in (78, 79, 80, 81) for x in cells.values()) and cells['Se']['label']['site'] is None
            and [cells[c]['label']['site'] for c in ('Zr8c', 'Zr4b')] == ['8c', '4b'], '① G0 통과 판정 + 셀 다섯 (무도핑 = S0-2 · 도핑 넷 = S0-4 이완 구조)')
        chk(stops(lambda: load_g0(ctx, pin=(G0_FILE[0], '0' * 64)), '지문이 박아 둔 값과 다르다') and stops(lambda: load_g0(ctx, pin=('db/raw/none.json', '0' * 64)), '없다'), '① 음성: G0 판정 파일이 다르거나 없으면 멈춤')
        v = D._read_json(os.path.join(S.ROOT, G0_FILE[0]))

        def g0_file(edit):
            w = copy.deepcopy(v)
            edit(w)
            p = os.path.join(tmp, 'g0.json')
            D._write_json(p, w)
            return lambda: load_g0(ctx, root=tmp, pin=('g0.json', S._sha256_file(p)))
        chk(stops(g0_file(lambda w: w['g0'].update({'pass': False})), 'G0 불통과') and stops(g0_file(lambda w: w['g0'].update({'pass': 'true'})), 'G0 불통과')
            and stops(g0_file(lambda w: w.update(manifest_sha256='0' * 64)), '다른 봉인'), '① 음성: G0 불통과 (참이 아닌 값 포함) · 다른 봉인의 판정이면 멈춤')

        def twist(edit, needle):
            s, g = copy.copy(src), copy.deepcopy(g0)
            s.e4 = copy.deepcopy(src.e4)
            edit(s, g)
            return stops(lambda: cells_of(ctx, s, g), needle)
        chk(twist(lambda s, g: g['e4_parents'].update(CuI='0' * 64), '부모 구조') and twist(lambda s, g: g['criteria']['3'].update(geometry_hash_4b='0' * 64), '4b 자리 구조가 아니다')
            and twist(lambda s, g: s.e4['E4_Se'].update(state='flagged'), 'ok 가 아니다') and twist(lambda s, g: setattr(s, 'undoped_dft_eV', None), '무도핑')
            and twist(lambda s, g: s.e4['E4_Se'].update(symbols=s.e4['E4_CuI']['symbols']), '조성이'), '① 음성: 부모 구조 · Zr 자리 · 이완 상태 · 무도핑 에너지 · 조성이 어긋나면 멈춤')
        # ② 계획 · 입력
        plan = make_plan(ctx, src, cells)
        sha = F.canon_sha(plan)
        chk(len(plan['jobs']) == 10 and sha == F.canon_sha(json.loads(json.dumps(plan))) == F.canon_sha(make_plan(ctx, src, cells)) and not re.search(r'\d\.\d{4,}', json.dumps(plan))
            and [j['job'] for j in JOBS][:3] == ['SCF_undoped', 'NSCF_undoped', 'SCF_Zr8c'] and plan['jobs']['NSCF_CuI']['nbnd'] == 236 and plan['jobs']['NSCF_undoped']['nbnd'] == 226,
            '② 계획 — 잡 열 · 다시 만들어도 · JSON 을 거쳐도 같은 해시 · 긴 실수 없음 · 무도핑 먼저')
        chk(stops(lambda: F.check_expect(plan, '0' * 64), '블록이 박은'), '② 음성: 계획 해시가 블록과 다르면 멈춤')
        j = {x['job']: x for x in JOBS}
        s0 = open(src.path('S0', 'qe/undoped/scf.in'), encoding='utf-8').read()
        txt = {n: render(ctx, cells[x['cell']], x)[0] for n, x in j.items()}
        chk(txt['SCF_undoped'].rstrip('\n') == s0.replace("'undoped'", "'e4g_undoped'").rstrip('\n'), '② 무도핑 SCF 입력 = S0-2 입력 (이름만 다르다) — 에너지를 그대로 견줄 수 있다')
        a, b = txt['SCF_CuI'].splitlines(), txt['NSCF_CuI'].splitlines()
        chk([x.strip() for x in b if x not in a] == ["calculation     = 'nscf'", 'nbnd            = 236', "occupations     = 'fixed'", '4 4 4 0 0 0']
            and [x.strip() for x in a if x not in b] == ["calculation     = 'scf'", 'tstress         = .true.', "occupations     = 'smearing'", "smearing        = 'gaussian'",
                                                        'degauss         = 0.005', '3 3 3 0 0 0'], '② nscf 입력 = SCF 입력에서 점유 · 띠 수 · 격자만 다르다 (구조 · 컷오프 · PP 같음)')
        keep = dict(ctx['m']['qe'])
        try:
            ctx['m']['qe']['e4_nscf_k'] = [6, 6, 6]
            chk(stops(lambda: make_plan(ctx, src, cells), 'e4_nscf_k'), '② 음성: 봉인의 nscf 격자와 다르면 계획이 안 선다')
        finally:
            ctx['m']['qe'].clear()
            ctx['m']['qe'].update(keep)
        # ③ 출력 판독
        ref = {c: x['energy_ref_eV'] / D.RY_EV for c, x in cells.items()}
        mk = lambda n, mode='conv', gap=None: _fake_text(txt[n], ctx['pseudo_dir'], j[n]['cell'], ref[j[n]['cell']], FAKE_GAP[j[n]['cell']] if gap is None else gap, mode)
        good = {n: mk(n) for n in txt}
        chk(all(judge_scf(ctx, cells[c], [('scf.out', good['SCF_' + c])])[:3] == (0, 'ok', None) for c in CELLS), '③ SCF 다섯 — 진짜 k 목록 · 입력 구조 · 앞 계산 에너지로 ok')
        got = {c: judge_nscf(ctx, plan, c, good['SCF_' + c], [('nscf.out', good['NSCF_' + c])]) for c in CELLS}
        chk(all(r[:4] == (0, 'ok', [], None) and abs(r[5]['value'] - FAKE_GAP[c]) < 1e-9 and r[5]['nk_nscf'] == {'undoped': 8, 'Zr8c': 24, 'Zr4b': 14, 'CuI': 36, 'Se': 8}[c]
                for c, r in got.items()), '③ nscf 다섯 — 봉인 판독기가 넣은 띠틈을 그대로 읽는다 (k 8 · 24 · 14 · 36 · 8)')
        for mode, want, needle in (('nogpu', (0, 'failed'), 'GPU 줄 없음'), ('noconv', (0, 'failed'), 'SCF 미수렴'), ('version', (0, 'failed'), '봉인'), ('moved', (0, 'failed'), '좌표가 입력과'),
                                   ('off', (0, 'failed'), '앞 계산'), ('twobang', (0, 'failed'), '에너지 줄 2'), ('badk', (0, 'failed'), '띠 표'), ('crash', (3, 'failed'), '끝 표시 없이'),
                                   ('oom', (3, 'failed'), '메모리'), ('error', (3, 'failed'), 'QE 오류')):
            r = judge_scf(ctx, cells['Zr4b'], [('scf.out', mk('SCF_Zr4b', mode))])
            chk(r[:2] == want and needle in r[2], f'③ 음성: SCF {mode} → {want[0]} {want[1]}')
        chk(judge_scf(ctx, cells['Zr4b'], [('scf.out', mk('SCF_Zr4b', 'noconv'))])[2] == 'SCF 미수렴'
            and judge_scf(ctx, cells['undoped'], [('scf.out', good['SCF_Se'])])[2].startswith('원자 목록이 입력과 다르다')
            and judge_scf(ctx, dict(cells['Zr4b'], cell_A=np.asarray(cells['Zr4b']['cell_A'], float) * 1.001), [('scf.out', good['SCF_Zr4b'])])[2] == '셀이 입력과 다르다',
            '③ 음성: 미수렴 · 다른 원자 목록 (원자 수는 같다) · 0.1 % 다른 셀은 저마다 그 이유로 걸린다')
        e = edge_at_gamma(good['SCF_undoped'], plan['jobs']['SCF_undoped']['nelec'])
        chk(abs(e[0]) < 1e-9 and abs(e[1] - FAKE_GAP['undoped']) < 1e-9, '③ Γ 점에서 찬 띠의 꼭대기와 빈 띠의 바닥을 집는다')
        for mode, want, needle in (('nogpu', (0, 'failed'), 'GPU 줄 없음'), ('version', (0, 'failed'), '봉인'), ('smear', (0, 'failed'), '고정 점유'), ('few', (0, 'failed'), 'nbnd'),
                                   ('gshift', (0, 'failed'), 'Γ 점의 띠'), ('otherdir', (0, 'failed'), '계보'), ('badk', (0, 'failed'), 'k점'), ('crash', (3, 'failed'), '끝 표시 없이'),
                                   ('oom', (3, 'failed'), '메모리'), ('error', (3, 'failed'), 'QE 오류')):
            r = judge_nscf(ctx, plan, 'Zr4b', good['SCF_Zr4b'], [('nscf.out', mk('NSCF_Zr4b', mode))])
            chk(r[:2] == want and needle in r[3], f'③ 음성: nscf {mode} → {want[0]} {want[1]}')
        r = judge_nscf(ctx, plan, 'CuI', mk('SCF_CuI', gap=-1.0), [('nscf.out', mk('NSCF_CuI', 'metal'))])
        chk(r[:4] == (0, 'flagged', ['metallic'], None) and r[5]['value'] == 0.0, '③ 띠가 겹치면 metallic 표지 (실패가 아니다 · 띠틈 0)')
        r = judge_nscf(ctx, plan, 'CuI', good['SCF_CuI'], [('nscf.out.seg1', mk('NSCF_CuI', 'nogpu')), ('nscf.out', good['NSCF_CuI'])])
        chk(r[1] == 'failed' and 'seg1' in r[3], '③ 음성: 앞 조각이 CPU 로 돌았으면 뒤가 멀쩡해도 failed')
        chk(judge_nscf(ctx, plan, 'Zr4b', good['SCF_Zr8c'], [('nscf.out', good['NSCF_Zr4b'])])[1] == 'failed', '③ 음성: 다른 셀의 SCF 와 짝지으면 failed')
        stopped = good['NSCF_Se'].replace('     End of band structure calculation', '     Program stopped by user request\n     End of band structure calculation')
        chk(judge_nscf(ctx, plan, 'Se', good['SCF_Se'], [('nscf.out', stopped)])[0] == 4 and judge_scf(ctx, cells['Se'], [('scf.out', stopped)])[0] == 4, '③ 사용자 요청으로 멈춘 출력은 4 (기록하지 않고 다시 돈다)')
        chk(mask('띠 3.4021 대 -1.5 eV · 24 점 · 1.2E-04') == '띠 … 대 … eV · 24 점 · …', '③ 화면에 나가는 이유 글은 소수를 가린다')
        # ④ G1 — 꾸민 띠틈으로 네 갈래
        gaps = lambda **g: {c: judge_nscf(ctx, plan, c, mk('SCF_' + c, gap=g.get(c)), [('nscf.out', mk('NSCF_' + c, gap=g.get(c)))])[5] for c in CELLS}
        state = lambda **g: gate_from_gaps(ctx, g0, gaps(**g))[0]
        low = '8c' if g0['criteria']['3']['dft_delta_eV_per_cell'] <= 0 else '4b'
        zl, zh = ('Zr8c', 'Zr4b') if low == '8c' else ('Zr4b', 'Zr8c')
        chk(state(**{'CuI': 4.0, zl: 5.05, zh: 6.0})['state'] == 'pass' and state(**{'CuI': 5.2, zl: 5.2})['state'] == 'close'
            and state(**{'CuI': 4.0, zl: 5.2})['state'] == 'user_decision' and state(**{'CuI': 5.2, zl: 4.0})['state'] == 'user_decision',
            '④ G1 — 둘 다 안 넓어짐 pass · 둘 다 넓어짐 close · 하나만 user_decision (Zr 은 G0 에서 낮은 자리로)')
        m = state(**{'CuI': -1.0, zl: 5.0})
        chk(m['state'] == 'pass' and 'metallic' in m['per']['CuI'] and state(**{'CuI': 5.0999, zl: 5.0})['state'] == 'pass' and state(**{'CuI': 5.1, zl: 5.1})['state'] == 'close',
            '④ G1 — metallic 은 통과 쪽 · 문턱 +0.10 eV 는 넓어진 쪽에 든다 (경계 포함)')
        g = gaps()
        g['Zr4b'] = copy.deepcopy(g['Zr8c'])
        chk(gate_from_gaps(ctx, g0, g)[0]['state'] == 'incomplete', '④ 음성: 한 셀의 기록을 다른 셀 자리에 넣으면 판정하지 않는다')
        # ⑤ 실행 폴더 · 잡 순서 (가짜 pw.x 를 이 프로세스에서)
        shown = []

        def drive(R, modes='', limit=99, hook=None):
            os.environ.update(FAKE_QE_MODE=modes, FAKE_QE_DT='0', FAKE_QE_SP=os.path.join(tmp, 'sp.json'))
            meta, pl = load_run(ctx, R, sha)
            for _ in range(limit):
                nx = next_job(ctx, cells, meta, pl, R, shown.append)
                if not nx.get('JOB'):
                    return nx
                if hook:
                    hook(nx)
                cwd, buf = os.getcwd(), io.StringIO()
                try:
                    os.chdir(nx['DIR'])
                    with contextlib.redirect_stdout(buf):
                        _fake_pw_main(['-in', nx['INPUT']])
                finally:
                    os.chdir(cwd)
                with open(os.path.join(nx['DIR'], nx['OUT']), 'w', encoding='utf-8') as fh:
                    fh.write(buf.getvalue())
                code, msg = finalize(ctx, cells, meta, pl, R, j[nx['JOB']], shown.append)
                if code:
                    return dict(nx, code=code, msg=msg)
                for p in glob.glob(os.path.join(nx['DIR'], 'tmp', '*.save', 'wfc*.dat')):     # 러너가 잡마다 하는 치우기
                    os.unlink(p)
            return nx
        D._write_json(os.path.join(tmp, 'sp.json'), {'e4g_' + c.lower(): e for c, e in ref.items()})
        R = os.path.join(tmp, 'run')
        chk(init_run(ctx, cells, plan, R) == 'new' and init_run(ctx, cells, plan, R, quiet) == 'exists' and all(os.path.isfile(os.path.join(R, 'jobs', x['dir'], x['input'])) for x in JOBS), '⑤ init — 처음 · 다시 붙이면 이어서 · 입력 열 개')
        chk(stops(lambda: init_run(ctx, cells, dict(plan, mode='S09'), R), 'plan_sha256') and stops(lambda: load_run(ctx, R, '0' * 64), '블록이 박은') and stops(lambda: load_run(ctx, tmp), 'dft-init 먼저'), '⑤ 음성: 다른 계획의 폴더 · 다른 계획 해시 · init 안 한 폴더')
        os.makedirs(os.path.join(tmp, 'old'))
        D._write_json(os.path.join(tmp, 'old', 'refs_meta.json'), {})
        chk(stops(lambda: init_run(ctx, cells, plan, os.path.join(tmp, 'old')), '다른 단계'), '⑤ 음성: S0-6 · S0-7 실행 폴더에는 안 쓴다')
        order = []
        end = drive(R, hook=lambda nx: order.append(nx['JOB']))
        meta, pl = load_run(ctx, R, sha)
        collect(ctx, meta, pl, R, shown.append)
        chk(end == {'JOB': ''} and order == [x['job'] for x in JOBS] and '기준 채움 (SCF 5/5 · nscf 5/5)' in verdict(R), '⑤ 열 잡이 차례로 — SCF 마다 바로 그 nscf · 회수 · 판정 줄')
        raw = os.path.join(tmp, 'raw')
        export(ctx, R, raw, shown.append)
        chk(stops(lambda: export(ctx, R, raw, quiet), '덮어쓰지') and run_g1(ctx, src, g0, raw)[0]['state'] == gate_from_gaps(ctx, g0, {c: r[5] for c, r in got.items()})[0]['state'],
            '⑤ 내보내기 → g1 이 출력을 다시 읽어 판정한다 · 음성: 있는 자리에 덮어쓰지 않는다')
        chk(shown and not any(re.search(r'\d\.\d', re.sub(r'DFT GPU \d+\.\d+ h', '', s)) for s in shown + [verdict(R)]), '⑤ 화면에 나간 줄에 띠틈 · 에너지 수가 없다')

        def broken(edit, needle, resum=True):
            r2 = os.path.join(tmp, 'raw_bad')
            shutil.rmtree(r2, ignore_errors=True)
            shutil.copytree(raw, r2)
            edit(r2)
            if resum:
                D.resum(r2)
            return stops(lambda: run_g1(ctx, src, g0, r2), needle)

        def gz_edit(p, a_, b_):
            t = gzip.open(p, 'rt', encoding='utf-8').read()
            assert a_ in t
            open(p, 'wb').write(D._gz_bytes(t.replace(a_, b_, 1).encode('utf-8')))

        def js_edit(p, fn):
            d_ = D._read_json(p)
            fn(d_)
            D._write_json(p, d_)
        gp = lambda r_: os.path.join(r_, 'gap_collect', 'e4_gap.json')
        chk(broken(lambda r_: open(os.path.join(r_, 'plan.txt'), 'a').write('x'), 'SHA256SUMS 와 다르다', resum=False), '⑥ 음성: 묶음 파일이 SHA256SUMS 와 다르면 멈춤')
        chk(broken(lambda r_: gz_edit(os.path.join(r_, 'jobs', 'cui', 'nscf.out.gz'), 'JOB DONE', 'JOB  DONE'), '읽은 출력이 아니다'), '⑥ 음성: 출력을 한 글자 고치면 (지문을 다시 내도) 멈춤')
        chk(broken(lambda r_: js_edit(gp(r_), lambda d_: d_['cells']['CuI']['gap'].update(value=9.0)), '올라온 기록과 다르다')
            and broken(lambda r_: js_edit(gp(r_), lambda d_: d_.update(plan_sha256='0' * 64)), '다른 봉인 · 계획') and broken(lambda r_: os.unlink(os.path.join(r_, 'jobs', 'se', 'scf.out.gz')), '읽은 출력이 아니다'),
            '⑥ 음성: 올라온 띠틈 기록 · 계획 해시 · 빠진 출력을 알아챈다')

        def other_plan(r_):     # 스스로는 앞뒤가 맞는데 저장소의 계획이 아닌 묶음
            js_edit(os.path.join(r_, 'gap_plan.json'), lambda d_: d_['rules'].update(E_TOL_EV='1.0'))
            h_ = F.canon_sha(D._read_json(os.path.join(r_, 'gap_plan.json')))
            js_edit(os.path.join(r_, 'gap_meta.json'), lambda d_: d_.update(plan_sha256=h_))
            js_edit(gp(r_), lambda d_: d_.update(plan_sha256=h_))
            jl = os.path.join(r_, 'jobs.jsonl')
            open(jl + '.n', 'w', encoding='utf-8').write(open(jl, encoding='utf-8').read().replace(sha, h_))
            os.replace(jl + '.n', jl)

        def cpu_out(r_):        # 기록 (지문까지) 은 ok 라는데 출력은 CPU 로 돈 것
            f_ = os.path.join(r_, 'jobs', 'se', 'scf.out.gz')
            h0 = D._sha_txt(gzip.open(f_, 'rt', encoding='utf-8').read())
            gz_edit(f_, 'GPU acceleration is ACTIVE', 'GPU acceleration is off')
            jl = os.path.join(r_, 'jobs.jsonl')
            s_ = open(jl, encoding='utf-8').read()
            assert h0 in s_
            open(jl, 'w', encoding='utf-8').write(s_.replace(h0, D._sha_txt(gzip.open(f_, 'rt', encoding='utf-8').read())))
        chk(broken(other_plan, '다시 만든 계획과 다르다') and broken(cpu_out, '기준을 못 채운다'), '⑥ 음성: 저장소의 것이 아닌 계획 · 기록은 ok 인데 다시 읽으면 기준 밖인 출력')
        # ⑦ 밀도 · 끊김 · 실패
        R3 = os.path.join(tmp, 'run3')
        init_run(ctx, cells, plan, R3)
        nx = drive(R3, 'e4g_undoped.nscf=crash', limit=3)
        chk(nx.get('code') == 3 and nx['JOB'] == 'NSCF_undoped' and open(os.path.join(R3, 'jobs', 'undoped', 'tmp', 'e4g_undoped.save', XML)).read().startswith('<nscf'), '⑦ nscf 가 끊기면 3 (기록 안 함) — xml 은 nscf 가 고쳐 쓴 상태')
        nx = drive(R3, limit=1)
        d = os.path.join(R3, 'jobs', 'undoped')
        chk(os.path.isfile(os.path.join(d, 'nscf.out.seg1')) and 'NSCF_undoped' in load_jobs(ctx, meta, R3) and load_jobs(ctx, meta, R3)['NSCF_undoped']['result']['n_segments'] == 2,
            '⑦ 다시 붙이면 SCF 는 그대로 두고 nscf 만 처음부터 (xml 을 SCF 때 것으로 되돌려 같은 밀도에서)')
        nx = drive(R3, 'e4g_zr8c.nscf=oom')
        chk(nx.get('code') == 3 and '메모리' in nx['msg'] and '되풀이하지 않는다' in drive(R3).get('STOP_WHY', ''), '⑦ 음성: 메모리 오류로 끝난 잡은 다시 돌리지 않고 멈춘다')
        os.unlink(os.path.join(R3, 'jobs', 'zr8c', 'nscf.out'))
        p = os.path.join(R3, 'jobs', 'zr8c', 'tmp', 'e4g_zr8c.save', DENSITY[0])
        old = open(p).read()
        open(p, 'w').write('other\n')
        chk(stops(lambda: drive(R3), '밀도 파일이 없거나 달라졌다'), '⑦ 음성: 밀도 파일이 SCF 때와 다르면 nscf 를 안 돌린다')
        open(p, 'w').write(old)
        end = drive(R3, 'e4g_zr4b.scf=off,e4g_cui.scf=nodens')
        jb = load_jobs(ctx, meta, R3)
        chk(end == {'JOB': ''} and jb['SCF_Zr4b']['state'] == jb['SCF_CuI']['state'] == 'failed' and '밀도 파일을 남기지' in jb['SCF_CuI']['reason'] and 'NSCF_Zr4b' not in jb and 'NSCF_Se' in jb
            and stops(lambda: collect(ctx, meta, pl, R3, quiet), '못 읽은 셀 Zr4b, CuI') and os.path.isfile(os.path.join(R3, 'gap_collect', 'e4_gap.json')) and '실패 2' in verdict(R3)
            and '기준 채움' not in verdict(R3),
            '⑦ SCF 가 실패한 셀은 nscf 를 건너뛰고 나머지는 돈다 · 회수 묶음을 쓴 뒤 멈춘다')
        R4 = os.path.join(tmp, 'run4')
        init_run(ctx, cells, plan, R4)
        chk(stops(lambda: collect(ctx, load_run(ctx, R4)[0], pl, R4, quiet), '아직 안 돈'), '⑦ 음성: 안 돈 잡이 있으면 회수하지 않는다')
        pp = sorted(glob.glob(os.path.join(R4, 'jobs', 'pseudo', '*')))[0]
        keep_pp, keep_pl = open(pp, 'rb').read(), open(os.path.join(R4, 'gap_plan.json'), encoding='utf-8').read()
        os.unlink(pp)
        open(pp, 'wb').write(keep_pp + b' ')
        c1 = stops(lambda: drive(R4), '봉인과 다르다')
        open(pp, 'wb').write(keep_pp)
        js_edit(os.path.join(R4, 'gap_plan.json'), lambda d_: d_['rules'].update(E_TOL_EV='1.0'))
        c2 = stops(lambda: load_run(ctx, R4), 'init 때와 다르다')
        open(os.path.join(R4, 'gap_plan.json'), 'w', encoding='utf-8').write(keep_pl)
        os.makedirs(os.path.join(tmp, 'run5'))
        D.append_jsonl(os.path.join(tmp, 'run5', 'jobs.jsonl'), dict(load_jobs(ctx, meta, R)['SCF_undoped'], plan_sha256='0' * 64))
        c3 = stops(lambda: load_jobs(ctx, meta, os.path.join(tmp, 'run5')), '이번 것이 아니거나')
        chk(c1 and c2 and c3, '⑦ 음성: 바뀐 PP 파일 · 바뀐 폴더 계획 · 다른 계획의 잡 기록이면 멈춤')
        open(os.path.join(R4, 'jobs', 'undoped', 'scf.in'), 'a').write('\n')
        chk(stops(lambda: drive(R4), '계획과 다르다'), '⑦ 음성: 실행 폴더의 입력이 계획과 다르면 안 돌린다')
        rec = load_jobs(ctx, meta, R)['SCF_undoped']
        D.append_jsonl(os.path.join(R4, 'jobs.jsonl'), rec)
        D.append_jsonl(os.path.join(R4, 'jobs.jsonl'), rec)
        chk(stops(lambda: load_jobs(ctx, meta, R4), '두 번이다'), '⑦ 음성: 같은 잡의 기록이 두 번이면 멈춤')
        # ⑧ 명령줄
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            rc = [main(['dft-plan', '--expect-seal', ctx['seal'], '--expect-plan', sha]), main(['dft-plan', '--expect-seal', ctx['seal'], '--expect-plan', '0' * 64]),
                  main(['g1', '--expect-seal', ctx['seal'], '--raw', raw, '--out', os.path.join(tmp, 'g1.json')]), main(['dft-check', '--expect-seal', ctx['seal'], '--run', R, '--job', 'SCF_X'])]
        w = D._read_json(os.path.join(tmp, 'g1.json'))
        chk(rc == [0, 2, 0, 2] and f'PLAN_SHA={sha}' in buf.getvalue() and w['schema'] == SCHEMA['g1'] and set(w['dgap']) == set(CELLS[1:]) and not re.search(r'\d\.\d', buf.getvalue()),
            '⑧ 명령줄 — 계획 · 다른 해시 2 · g1 판정 파일 · 모르는 잡 2 · 화면에 수 없음')
        real = globals()['run_g1']
        try:
            globals()['run_g1'] = lambda *a_: ({'state': 'incomplete', 'why': '재료 없음'}, {}, {})
            with contextlib.redirect_stdout(io.StringIO()):
                rc = main(['g1', '--expect-seal', ctx['seal'], '--raw', raw])
        finally:
            globals()['run_g1'] = real
        chk(rc == 1, '⑧ 음성: G1 이 판정에 못 이르면 종료 1')
    finally:
        os.environ.clear()
        os.environ.update(env0)
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'selftest: {res[1]}/{res[0]} · {time.monotonic() - t_start:.0f} s')
    return 0 if res[0] == res[1] else 1


if __name__ == '__main__':
    sys.exit(main())
