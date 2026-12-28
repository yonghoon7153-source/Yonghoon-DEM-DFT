#!/usr/bin/env python3
"""Li₂S 양극 도핑 2 단계 — UMA 순위의 위 다섯을 DFT 로 확인한다 (저장소의 준비 · kgy 구동기 · 저장소의 판독).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 등록 db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json ·
 결정 D-2026-12-28-li2s-stage2-dft-check · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json §2 · §4 · §12)

  python3 tools/doping/li2s_stage2.py --selftest
  python3 tools/doping/li2s_stage2.py targets  --expect-seal <봉인> --src1 <1 단계 회수 폴더> --src1-sums <그 SHA256SUMS 의 지문> --out F      (저장소 · 1 단계를 읽은 뒤)
  python3 tools/doping/li2s_stage2.py check    --expect-seal <봉인> [--qe-out F] [--write-sw F]                             (li2s_stage0_run.py 의 check 그대로)
  python3 tools/doping/li2s_stage2.py dft-plan --expect-seal <봉인> --targets F [--expect-plan H]                           (검사 · CPU · 몇 초)
  python3 tools/doping/li2s_stage2.py dft-init --expect-seal <봉인> --targets F --run R [--pp-tar T] [--expect-plan H]
  python3 tools/doping/li2s_stage2.py dft-next | dft-check --job J | dft-cost | dft-collect | status | export --out D       (러너가 부른다)
  python3 tools/doping/li2s_stage2.py read     --expect-seal <봉인> --targets F --raw <2 단계 회수 폴더> --out F             (회수 뒤 · 저장소에서 · 판정)

하는 일 (정한 것은 등록 파일 R1 – R8 — 여기서 새로 정하지 않는다):
  · targets: 1 단계 순위의 위 다섯 + 안쪽 대조 둘에서 셀 구조를 모아 (UMA 가 이완한 C* · 둘째 배치 · 풀어낸 상태 · 먼 홉의 끝점 · 안장점) DFT 셀로 옮긴 파일을 만든다.
    견줄 UMA 값 · 0 단계에서 끝난 DFT 값도 같이 적는다 — 그 뒤로는 1 단계 자료를 다시 열지 않는다.
  · 잡 차례: 0 단계의 두 홉 견줌 (R1) → 도펀트마다 C* 이완 · 둘째 단일점 · 풀어낸 상태 이완 · 먼 끝점 이완 · 안장점 단일점 → 기준상 vc-relax · B₀ 일곱 점 → 띠틈.
    입력은 build_neb_inputs.neutral_cell_inputs 의 글 그대로 (숫자의 두 번째 사본을 안 둔다). R1 을 못 지나거나 도펀트 둘 이상이 R2 에 걸리면 멈춘다.
  · 새 원소의 PP 는 GBRV 배포 묶음 (지문 고정) 에서 원소마다 하나를 꺼내고 이름 · 지문을 실행 폴더에 적는다.
  · read: 올라온 출력을 다시 읽어 기록을 새로 만들고 (올라온 기록과 같아야 한다) 규칙 R1 – R8 로 판정한다.

⛔ 이 도구가 못 하는 것
  · 에너지 · 장벽 · 띠틈 값을 화면에 찍지 않는다 — 값은 기록 파일에만 있다. 이유 글에 든 소수는 가린다.
  · DFT 로 경로를 다시 찾지 않는다 — 장벽은 UMA 안장점에서 한 번 센 값이다. DFT 에 더 낮은 다른 길이 있어도 모른다.
  · 여섯째 아래 도펀트는 보지 않는다. 큰 셀 (4×4×4) 을 DFT 로 세지 않는다. +U 를 안 얹는다.
  · pw.x 를 돌리지 않고 GPU 가 비었는지 보지 않는다 (러너 run_li2s_stage0_kgy.sh MODE=S2 의 몫).
  · selftest 의 출력은 가짜다 — 실제 수렴 · 시간 · 메모리는 못 본다. 새 원소의 진짜 PP 도 여기서는 못 열어 본다.
"""
from __future__ import annotations

import argparse
import copy
import glob
import gzip
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
import tempfile
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import li2s_stage1 as P  # noqa: E402
import li2s_stage0_gap as G  # noqa: E402
import li2s_stage0_refs as F  # noqa: E402
import li2s_stage0_run as D  # noqa: E402
import li2s_screen as S  # noqa: E402
import li2s_orbits as O  # noqa: E402
import build_neb_inputs as BN  # noqa: E402

Stop = D.Stop
TOOL_SHA16 = S._sha256_file(os.path.abspath(__file__))[:16]
mask = G.mask

# ---------------------------------------------------------------- 박아 둔 것 (등록 파일 · 결정의 수와 같다 — 시험이 견준다)
RULE = 'D-2026-12-28-li2s-stage2-dft-check'
CAP_GPUH, TOP_K, MAX_VC = 60, S.K_STAGE2, 10
CAL_EV = 0.05                       # R1 — UMA 안장점으로 낸 DFT 장벽 ↔ 끝난 DFT 장벽 (eV)
FORCE_MAX = 0.25                    # R2 — 안장점에서 원자 하나에 남은 힘 (eV/Å)
ARR_EV = 0.05                       # R4 — 둘째 배치가 이만큼 넘게 낮으면 '가장 낮은 배치가 바뀐다' (eV/셀)
ESC_WIN_EV, ESC_MAX = 0.05, 3       # ⑤ — UMA 최저 탈출 홉에서 이 안의 홉까지 · 많아야 셋
MAX_NAT, MAX_ELEC = 81, 400         # 기준상 vc-relax 의 크기 상한
CONTROLS = ('Cu_8c', 'I_4a')        # 띠틈만 보는 안쪽 대조 둘 (Cu_Li · I_S + V_Li)
AXES = {'E1_raw': S.THRESH['G0_5_E1_abs'][0], 'E2': S.THRESH['G0_4_E2_abs'][0], 'E3_escape_min': S.THRESH['G0_6_E3_abs'][0], 'E3_far_KRA': S.THRESH['G0_6_E3_abs'][0]}   # R3
SIGN_MIN, TIE_EV, GAP_EV = S.THRESH['G0_4_sign_min'][0], S.THRESH['rank_tie'][0], S.THRESH['G1_dgap'][0]      # R3 부호 · R6 동점 · R8
PP_TAR = {'url': 'https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz', 'sha256': '4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0'}
RAW07 = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s07', '32dee26b4dfa9b786749ea209ca6da95be05cb3af6dec15c2e8924a35989c4c1')      # 0 단계 기준상 DFT (refs_collect/refs_dft.json)
RAW08 = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s08', 'd810fccb18489f52a6e4043b4818fb8d8ae1da9c41135b1089eb2405f6e218ee')      # 0 단계 띠틈 (gap_collect/e4_gap.json · 무도핑 셀)
SCHEMA = {'targets': 'li2s_s2_targets/v1', 'plan': 'li2s_s2_plan/v1', 'meta': 'li2s_s2_run/v1', 'job': 'li2s_s2_job/v1', 'out': 'li2s_s2_collect/v1', 'read': 'li2s_s2_verdict/v1'}
IO = {k: {'input': i + '.in', 'out': i + '.out'} for k, i in (('sp', 'scf'), ('relax', 'relax'), ('vcrelax', 'vcrelax'), ('scf', 'scf'), ('nscf', 'nscf'))}
NO_RHO = 'SCF 가 밀도 파일을 남기지 않았다'
RUN_FILES = ('run_meta.json', 'neb_meta.json', 'dft_meta.json', 'refs_meta.json', 'gap_meta.json', 'stage1_meta.json')


# ---------------------------------------------------------------- 대상 파일 (저장소 · 1 단계를 읽은 뒤)
def pinned_json(root, pin, rel):
    """회수 폴더의 파일 하나 — 폴더의 SHA256SUMS 지문 · 파일 지문을 보고 연다."""
    base, want = pin
    p = os.path.join(root, base, 'SHA256SUMS')
    if not os.path.isfile(p) or S._sha256_file(p) != want:
        raise Stop(f'{base}/SHA256SUMS 가 없거나 박아 둔 지문과 다르다')
    sums = {q[2:] if q.startswith('./') else q: h for h, q in (ln.rstrip('\n').split('  ', 1) for ln in open(p, encoding='utf-8'))}
    f = os.path.join(root, base, rel)
    if sums.get(rel) is None or not os.path.isfile(f) or S._sha256_file(f) != sums[rel]:
        raise Stop(f'{base}/{rel} 가 SHA256SUMS 와 다르다 (또는 없다)')
    return D._read_json(f)


def _val(tv, what):
    if not S.is_ok(tv):
        raise Stop(f"{what}: 값이 ok 가 아니다 ({tv.get('status')})")
    return float(tv['value'])


def cell_row(ctx, sy, x, v, pos, what, moved=None):
    """배치 (x, v) 의 UMA 좌표 → DFT 셀의 구조 줄. moved 가 없으면 자리 검사를 지나야 한다 (안장점은 뛰는 원자가 자리 밖이라 안 본다)."""
    at, smap = sy.build(x, v)
    syms, Q = at.get_chemical_symbols(), D.to_dft_positions(ctx, pos)
    if len(Q) != len(syms):
        raise Stop(f'{what}: 좌표 수가 원자 수와 다르다')
    if moved is None and D.site_check_dft(ctx, Q, smap, syms)['reconstructed']:
        raise Stop(f'{what}: DFT 셀로 옮긴 구조가 자리 검사에서 바뀐다')
    return {'symbols': syms, 'smap': [list(s) for s in smap], 'positions_A': Q}


def saddle_row(ctx, sy, x, v, rec, what):
    """경로 기록 → 가장 높은 안쪽 상의 구조 (DFT 셀)."""
    nb = rec.get('neb') or {}
    E, Q = nb.get('energies_eV') or [], nb.get('positions_A') or []
    if rec.get('state') != 'ok' or not nb.get('converged') or len(E) != len(Q) or len(E) < 3 or any(e is None for e in E):
        raise Stop(f'{what}: 경로 기록이 ok 가 아니거나 상 좌표가 없다')
    i = max(range(1, len(E) - 1), key=lambda k: E[k])
    return dict(cell_row(ctx, sy, x, v, Q[i], what, moved=True), image=i)


def doped(ctx, run, key, tag, full=True):
    """묶음 하나 → 대상 줄 (구조 다섯 가지 · 견줄 UMA 값). full=False 면 C* 만 (안쪽 대조)."""
    b, sy, row = run.base(key), run.sys(key), run.rows[key]
    if b is None:
        raise Stop(f'{key}: C* 가 없다')
    t = {'tag': tag, 'key': key, 'element': row['el'], 'site': row['site'], 'k_V': row['kv'], 'orbit': b['orbit'], 'comp': dict(sy.comp),
         'cstar': cell_row(ctx, sy, b['x'], b['v'], b['positions_A'], f'{key} C*')}
    if not full:
        return t
    # ② 둘째 배치
    p2 = run.pick(key)['second']
    r2 = run.rec[f"cfg:{key}:{p2['orbit_id']}"] if p2 else None
    if r2 is None or not r2.get('positions_A'):
        t['second'] = {'none': 'ok 배치가 하나뿐이다' if r2 is None else f'둘째가 C* 보다 {P.KEEP_EV:g} eV 넘게 높다 (좌표를 안 남기는 창 밖)'}
    else:
        t['second'] = dict(cell_row(ctx, sy, *P._orbit_xv(p2['orbit_id']), r2['positions_A'], f'{key} 둘째'), orbit=p2['orbit_id'])
    # ③ · ④ 풀어낸 상태 · 먼 홉의 끝점
    e2 = run.e2(key)
    w = e2['released_winner']['w']
    rel = run.rec[f'rel:{key}@3:{w}']
    X, V = tuple(rel['X']), tuple(rel['V'])
    t['rel'] = {'self': True, 'w': w} if rel['far']['is_self'] else dict(cell_row(ctx, sy, X, V, rel['positions_A'], f'{key} 풀어낸 상태'), w=w, orbit=rel['orbit'])
    paths = run.paths(key)
    far = [p for p in paths if p['kind'] == 'far']
    if len(far) != 1:
        raise Stop(f'{key}: 먼 경로가 하나가 아니다 ({len(far)})')
    fr = run.rec[far[0]['task']]
    ini, smap = sy.build(X, V)
    ini.positions = np.asarray(fr['initial']['positions_A'], float)
    _, smap_f, k = O.hop_endpoint(ini, smap, sy.fam, far[0]['from'], far[0]['to'], ctx['a_uma'])
    if k != fr['moving']:
        raise Stop(f'{key}: 먼 경로의 뛰는 원자가 기록과 다르다')
    end = {'symbols': ini.get_chemical_symbols(), 'smap': [list(s) for s in smap_f], 'positions_A': D.to_dft_positions(ctx, fr['final']['positions_A'])}
    if D.site_check_dft(ctx, end['positions_A'], end['smap'], end['symbols'])['reconstructed']:
        raise Stop(f'{key}: 먼 홉의 끝점이 자리 검사에서 바뀐다')
    t['farend'] = end
    t['far'] = dict(saddle_row(ctx, sy, X, V, fr, f'{key} 먼 홉'), hop_id=far[0]['hop_id'], moving=int(k))
    # ⑤ 탈출 홉 — UMA 최저와 0.05 eV 안의 홉 (많아야 셋)
    esc = sorted(((_val(run.rec[p['task']]['profile']['escape'], f"{key} 탈출 {p['hop_id']}"), p['hop_id'], p) for p in paths if p['kind'] == 'escape'), key=lambda q: q[:2])
    pick = [q for q in esc if q[0] <= esc[0][0] + ESC_WIN_EV][:ESC_MAX] if esc else []
    t['escape'] = [dict(saddle_row(ctx, sy, b['x'], b['v'], run.rec[p['task']], f"{key} 탈출 {h}"), hop_id=h, moving=int(run.rec[p['task']]['moving']), uma_eV=e) for e, h, p in pick]
    t['n_escape'] = len(esc)
    # 견줄 UMA 값 (3×3×3)
    e1, e3 = run.e1(key), run.e3(key)
    t['uma'] = {'E1_raw': _val(e1['E1_raw'], f'{key} E1'), 'E1_corr': _val(e1['E1_corr'], f'{key} E1_corr'), 'E2': _val(e2['E2'], f'{key} E2'),
                'E3_escape_min': _val(e3['E3_escape_min'], f'{key} E3 탈출') if e3['escape_present'] else None, 'E3_far_KRA': _val(e3['E3_far_KRA'], f'{key} E3 먼')}
    ee = S.e_eff(e2['E2'], e3['E3_escape_min'], e3['E3_far_KRA'], e3['escape_present'])
    t['uma']['E_eff'], t['uma']['tier'] = _val(ee, f'{key} E_eff'), S.g2_tier(e1['E1_corr'], run.dec)
    t['win'] = [{k: d[k] for k in ('name', 'material_id', 'alpha')} for d in e1['decomposition']]
    return t


def calib_rows(ctx, src1, src0):
    """0 단계에서 DFT 로 끝까지 푼 두 홉 → UMA 안장점 (DFT 셀) + 끝난 DFT 값 (시작 끝점 에너지 · 탈출 장벽)."""
    recs = {}
    for ln in gzip.open(src1.path('S03', 'neb/records.jsonl.gz'), 'rt', encoding='utf-8'):
        r = json.loads(ln)
        recs[r['path_id']] = r
    out = []
    for name, p in sorted(src0.e3.items(), reverse=True):          # Zr · CuI
        r = recs.get(p['s03_path_id'])
        e4 = src0.e4['E4_CuI' if name == 'CuI' else 'E4_Zr' + p['zr_state']]
        if r is None or r['state'] != 'ok' or r['symbols'] != p['symbols'] or e4['geometry_hash'] != p['initial']['geometry_hash']:
            raise Stop(f'{name}: 0 단계 경로의 UMA · DFT 기록이 서로 맞지 않는다')
        E = r['neb']['energies_eV']
        i = max(range(1, len(E) - 1), key=lambda k: E[k])
        out.append({'name': name, 'symbols': r['symbols'], 'positions_A': D.to_dft_positions(ctx, r['neb']['positions_A'][i]), 'image': i, 'moving': int(p['moving_atom']),
                    'hop_id': p['hop_id'], 'E_ini_eV': _val(e4['energy'], f'{name} 시작 끝점'), 'escape_eV': _val(p['dft']['escape'], f'{name} 끝난 장벽')})
    return out


def make_targets(ctx, src1, run, res, src0, src1_pin, root=None):
    """1 단계 순위 → 대상 파일 (사전). 순위에 걸린 것이 남아 있거나 기준상이 상한을 넘으면 Stop (사용자 결정)."""
    rk = res['ranking']
    if rk.get('stage2_blocked_reasons'):
        raise Stop(f"1 단계 순위에 막힌 까닭이 남아 있다: {' · '.join(map(str, rk['stage2_blocked_reasons']))[:300]}")
    top = rk['ranked'][:TOP_K]
    if [r['element'] for r in top] != list(rk.get('stage2') or []):
        raise Stop('순위의 위 다섯이 판독기가 낸 2 단계 후보와 다르다')
    if not top:
        raise Stop('순위에 든 도펀트가 없다')
    T = {'schema': SCHEMA['targets'], 'manifest_sha256': ctx['seal'], 'decision': RULE, 'src1': list(src1_pin), 'stage1_plan_sha256': res['plan_sha256'], 'redo_at_444': list(res['redo_at_444']),
         'cell_A': np.asarray(D.dft_host(ctx)['cell_A']).tolist(), 'calib': calib_rows(ctx, src1, src0),
         'targets': [dict(doped(ctx, run, f"{r['element']}_{r['state']}", f't{i}'), rank=i) for i, r in enumerate(top, 1)],
         'controls': [doped(ctx, run, k, f'c{i}', full=False) for i, k in enumerate(CONTROLS, 1) if k in run.rows]}
    # 기준상 — 이긴 분해에 드는 상 가운데 0 단계에 DFT 값이 없는 것
    root = root or S.ROOT
    done = {F.LI2S_ID: src0.li2s_dft['energy_eV_fu']}
    for pid, j in pinned_json(root, RAW07, 'refs_collect/refs_dft.json')['jobs'].items():
        if j['state'] == 'ok':
            done[pid] = float(j['energy_eV_fu'])
    need = {}
    for t in T['targets']:
        for d in t['win']:
            a = need.setdefault(d['material_id'], {'alpha_max': 0.0, 'keys': []})
            a['alpha_max'] = max(a['alpha_max'], float(d['alpha']))
            a['keys'].append(t['key'])
    T['known_phases'] = {p: done[p] for p in sorted(need) if p in done}
    T['counts'] = {p: dict(src1.phases[p]['counts']) for p in sorted(need)}
    T['phases'] = []
    for pid in sorted((p for p in need if p not in done), key=lambda q: (src1.phases[q]['nat'], q)):
        p, at = src1.phases[pid], src1.atoms_of(pid)
        if p['nat'] > MAX_NAT:
            raise Stop(f"기준상 {p['name']} 이 {p['nat']} 원자다 (> {MAX_NAT}) — 사용자 결정")
        T['phases'].append({'id': pid, 'name': p['name'], 'formula': p['formula'], 'counts': dict(p['counts']), 'n_fu': p['n_fu'], 'nat': p['nat'], 'file_sha256': p['file_sha256'],
                            'alpha_max': need[pid]['alpha_max'], 'keys': need[pid]['keys'], 'symbols': at.get_chemical_symbols(),
                            'cell_A': np.asarray(at.cell.array, float).tolist(), 'positions_A': np.asarray(at.positions, float).tolist()})
    if len(T['phases']) > MAX_VC:
        raise Stop(f"새로 이완할 기준상이 {len(T['phases'])} 개다 (> {MAX_VC}) — 사용자 결정")
    # B₀ — DFT 프리미티브 Li₂S 일곱 점 (UMA 와 같은 부피 비)
    h = ctx['m']['host']
    prim = np.asarray(h['uma']['prim_cell_A'], float) * (float(h['dft']['a_conv_A']) / float(ctx['a_uma']))
    if abs(abs(float(np.linalg.det(prim))) - float(h['dft']['V_prim_A3'])) > 1e-3:
        raise Stop('DFT 프리미티브 셀의 부피가 봉인 host.dft 와 다르다')
    T['eos'] = {'fractions': [float(x) for x in S.b0_fractions(ctx['dec'])], 'prim_cell_A': prim.tolist(), 'V_ref_A3': float(h['dft']['V_prim_A3'])}
    gap = pinned_json(root, RAW08, 'gap_collect/e4_gap.json')['cells']['undoped']
    if gap['state'] == 'failed' or not S.is_ok(gap['gap']):
        raise Stop('0 단계 무도핑 셀의 띠틈이 ok 가 아니다')
    T['undoped_gap'] = gap['gap']
    return T


def load_targets(ctx, path):
    T = D._read_json(path)
    if T.get('schema') != SCHEMA['targets'] or T.get('manifest_sha256') != ctx['seal'] or T.get('decision') != RULE:
        raise Stop('대상 파일이 이번 봉인 · 결정의 것이 아니다')
    return T


# ---------------------------------------------------------------- 잡 명단 · 구조 · 입력
def jobs_of(T):
    """대상 파일 → 잡 명단 (도는 차례). 앞 잡 (deps) 이 ok 여야 돈다 · 'R1' 은 두 홉의 견줌을 지나야 한다는 뜻이다 (못 지나면 견줌 다음의 잡은 하나도 안 돈다)."""
    J = []

    def add(name, kind, tag, deps=(), share=None, **kw):
        d = (share or name).lower()
        J.append(dict({'job': name, 'kind': kind, 'tag': tag, 'dir': d, 'prefix': 's2_' + d, 'bin': 'pw', 'deps': list(deps)}, **IO[kind], **kw))

    for i, c in enumerate(T['calib']):
        add('CAL_' + c['name'].upper(), 'sp', 'cal', what=['calib', i])
    for i, t in enumerate(T['targets']):
        g, C = t['tag'].upper(), t['tag'].upper() + '_CSTAR'
        add(C, 'relax', t['tag'], what=['targets', i, 'cstar'])
        if 'none' not in t['second']:
            add(g + '_SECOND', 'sp', t['tag'], [C], what=['targets', i, 'second'])
        rel = C
        if not t['rel'].get('self'):
            rel = g + '_REL'
            add(rel, 'relax', t['tag'], [C], what=['targets', i, 'rel'])
        add(g + '_FAREND', 'relax', t['tag'], [C], what=['targets', i, 'farend'])
        for n in range(len(t['escape'])):
            add(f'{g}_ESC{n + 1}', 'sp', t['tag'], [C, 'R1'], what=['targets', i, 'escape', n])
        add(g + '_FAR', 'sp', t['tag'], sorted({C, rel}) + [g + '_FAREND', 'R1'], what=['targets', i, 'far'])
    for i, p in enumerate(T['phases']):
        add('VC_' + re.sub('[^a-z0-9]', '_', p['id'].lower()), 'vcrelax', 'ref', what=['phases', i])
    for i in range(len(T['eos']['fractions'])):
        add(f'B0_{i + 1}', 'sp', 'b0', what=['eos', i])
    for grp in ('targets', 'controls'):
        for i, t in enumerate(T[grp]):
            g = t['tag'].upper()
            if grp == 'controls':
                add(g + '_CSTAR', 'relax', t['tag'], what=[grp, i, 'cstar'])
            add(g + '_SCF', 'scf', t['tag'], [g + '_CSTAR'], share=g + '_gap', what=[grp, i, 'gap'])
            add(g + '_NSCF', 'nscf', t['tag'], [g + '_SCF'], share=g + '_gap', what=[grp, i, 'gap'])
    if len({j['job'] for j in J}) != len(J):
        raise Stop('잡 이름이 겹친다')
    return J


def struct(ctx, T, job, done):
    """잡 하나의 구조 → {symbols, positions_A, cell_A, smap, orbit, kpts}. 띠틈 잡은 DFT 로 이완한 C* 를 쓴다 (그 기록이 있어야)."""
    w = job['what']
    if w[0] == 'eos':
        A = np.asarray(T['eos']['prim_cell_A'], float)
        frac = np.array([[0.25] * 3, [0.75] * 3, [0.0] * 3])
        B = A * T['eos']['fractions'][w[1]] ** (1 / 3)
        return {'symbols': ['Li', 'Li', 'S'], 'positions_A': D._round_pos(frac @ B), 'cell_A': np.round(B, 8).tolist(), 'smap': None, 'orbit': job['job'].lower(),
                'kpts': BN.kmesh(A, BN.NEUTRAL_KDENS)}          # 일곱 점이 같은 k 점을 쓴다 (부피마다 격자가 바뀌면 곡선이 깨진다)
    if w[0] == 'phases':
        p = T['phases'][w[1]]
        return {'symbols': p['symbols'], 'positions_A': p['positions_A'], 'cell_A': p['cell_A'], 'smap': None, 'orbit': job['prefix'], 'kpts': None}
    if w[0] == 'calib':
        r, orbit = T['calib'][w[1]], T['calib'][w[1]]['hop_id']
    else:
        t = T[w[0]][w[1]]
        orbit = t['orbit']
        if w[2] == 'gap':
            c = done.get(t['tag'].upper() + '_CSTAR')
            if c is None or c['state'] != 'ok':
                raise Stop(f"{job['job']}: 이완한 C* 의 기록이 없다")
            r = {'symbols': t['cstar']['symbols'], 'smap': t['cstar']['smap'], 'positions_A': c['result']['positions_A']}
        else:
            r = t[w[2]] if len(w) == 3 else t[w[2]][w[3]]
            orbit = r.get('orbit') or orbit
    return {'symbols': r['symbols'], 'positions_A': r['positions_A'], 'cell_A': T['cell_A'], 'smap': r.get('smap'), 'orbit': orbit, 'kpts': None}


def render(ctx, T, job, done, pdir=None):
    """잡 하나의 QE 입력 글 → (글, 메타 {nelec, kpts, nbnd}). 생성기 (neutral_cell_inputs · render_vc) 의 글 그대로."""
    s = struct(ctx, T, job, done)
    at = D._atoms(s['symbols'], s['positions_A'], s['cell_A'])
    if job['kind'] == 'vcrelax':
        txt, m = F.render_vc(ctx, at, job['prefix'], pdir)
        return txt, dict(m, nbnd=None)
    with tempfile.TemporaryDirectory(prefix='li2s_s2_') as td:
        m = BN.neutral_cell_inputs(td, job['prefix'], at, dict(ctx['pool']), pdir or ctx['pseudo_dir'], 'scf' if job['kind'] == 'sp' else job['kind'],
                                   target_formula=D.composition(s['symbols']), orbit_id=s['orbit'], manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo', kpts=s['kpts'])
        return open(m['path'], encoding='utf-8').read(), {'nelec': m['nelec'], 'kpts': list(m['kpts']), 'nbnd': m['nbnd']}


def elements(T):
    """입력에 드는 원소 전부 (가나다 말고 abc 차례)."""
    out = {'Li', 'S'}
    for c in T['calib']:
        out |= set(c['symbols'])
    for t in T['targets'] + T['controls']:
        out |= set(t['cstar']['symbols'])
    for p in T['phases']:
        out |= set(p['symbols'])
    return sorted(out)


def make_plan(ctx, T):
    """계획 — 대상 파일의 지문 · 잡 명단 · 새 원소 · 문턱 (실수는 안 넣는다). PP 가 있어야 아는 것 (전자 수 · 입력 지문) 은 dft-init 이 실행 폴더에 적는다."""
    J = jobs_of(T)
    return {'schema': SCHEMA['plan'], 'mode': 'S2', 'manifest_sha256': ctx['seal'], 'decision': RULE, 'targets_sha256': F.canon_sha(T),
            'jobs': [{k: j[k] for k in ('job', 'kind', 'dir', 'deps')} for j in J], 'pp': dict(PP_TAR, new=[e for e in elements(T) if e not in ctx['pool']]),
            'rules': {'CAP_GPUH': CAP_GPUH, 'CAL_EV': str(CAL_EV), 'FORCE_MAX': str(FORCE_MAX), 'ARR_EV': str(ARR_EV), 'AXES': {k: str(v) for k, v in AXES.items()}, 'MAX_NAT': MAX_NAT,
                      'MAX_ELEC': MAX_ELEC, 'MAX_VC': MAX_VC}}


def plan_line(T, plan):
    n = {}
    for j in plan['jobs']:
        n[j['kind']] = n.get(j['kind'], 0) + 1
    return (f"2 단계 — 도펀트 {len(T['targets'])} ({' · '.join(t['key'] for t in T['targets'])}) · 안쪽 대조 {len(T['controls'])} · 잡 {len(plan['jobs'])} "
            f"(이완 {n.get('relax', 0)} · 단일점 {n.get('sp', 0)} · 기준상 {n.get('vcrelax', 0)} · 띠틈 SCF {n.get('scf', 0)} + nscf {n.get('nscf', 0)}) · "
            f"새 원소의 PP {len(plan['pp']['new'])} · 상한 {CAP_GPUH} GPU-h · 계획 {F.canon_sha(plan)[:12]}…")


# ---------------------------------------------------------------- PP (GBRV 배포 묶음 · 원소마다 하나)
def pp_from_tar(tar, els, dest, want=None):
    """묶음에서 원소마다 '<원소>_pbe_v<판>.uspp.F.UPF' 하나를 꺼내 dest 에 둔다 → {원소: {file, sha256}}. 없거나 둘이면 Stop."""
    if not tar or not os.path.isfile(tar) or S._sha256_file(tar) != (want or PP_TAR['sha256']):
        raise Stop('GBRV 묶음이 없거나 지문이 박아 둔 값과 다르다 — 새 원소의 PP 를 못 꺼낸다')
    out = {}
    with tarfile.open(tar) as tf:
        names = [m for m in tf.getmembers() if m.isfile()]
        for el in els:
            hit = [m for m in names if re.fullmatch(re.escape(el) + r'_pbe_v[\d.]+\.uspp\.F\.UPF', os.path.basename(m.name), re.I)]
            if len(hit) != 1:
                raise Stop(f'GBRV 묶음에서 {el} 의 PP 를 하나로 못 골랐다 ({len(hit)} 개) — 사용자 결정')
            fn = os.path.basename(hit[0].name)
            with open(os.path.join(dest, fn), 'wb') as fh:
                fh.write(tf.extractfile(hit[0]).read())
            if BN.zval(os.path.join(dest, fn)) is None:
                raise Stop(f'{fn} 에서 z_valence 를 못 읽었다')
            out[el] = {'file': fn, 'sha256': S._sha256_file(os.path.join(dest, fn)), 'md5': hashlib.md5(open(os.path.join(dest, fn), 'rb').read()).hexdigest()}
    return out


def with_pp(ctx, R):
    """실행 폴더의 PP (봉인 여섯 + 새 원소) 를 쓰는 맥락 — 파일마다 지문을 다시 본다."""
    pdir, extra = os.path.join(R, 'jobs', 'pseudo'), D._read_json(os.path.join(R, 'pp_extra.json'))['elements']
    c = dict(ctx, pool=dict(ctx['pool'], **{e: x['file'] for e, x in extra.items()}), pp_sha=dict(ctx['pp_sha'], **{e: x['sha256'] for e, x in extra.items()}), pseudo_dir=pdir)
    D.verify_pp(c, pdir)
    return c


# ---------------------------------------------------------------- 실행 폴더
def init_run(ctx, T, plan, R, pp_tar=None, want_tar=None, log=print):
    for fn in RUN_FILES:
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{D._rel(R)} 는 다른 단계의 실행 폴더다 ({fn}) — 섞지 않는다')
    want = {'schema': SCHEMA['meta'], 'mode': 'S2', 'manifest_sha256': ctx['seal'], 'plan_sha256': F.canon_sha(plan)}
    mp = os.path.join(R, 's2_meta.json')
    if os.path.exists(mp):
        old = D._read_json(mp)
        bad = [k for k in want if old.get(k) != want[k]]
        if bad:
            raise Stop(f"{D._rel(R)} 의 {' · '.join(bad)} 가 이번 것과 다르다 — 섞지 않는다")
        F.heal_tail(R, log)
        return 'exists'
    pdir = os.path.join(R, 'jobs', 'pseudo')
    D.stage_pseudo(ctx, pdir)
    new = plan['pp']['new']
    extra = pp_from_tar(pp_tar, new, pdir, want_tar) if new else {}
    D._write_json(os.path.join(R, 'pp_extra.json'), {'bundle': PP_TAR['url'], 'tar_sha256': want_tar or PP_TAR['sha256'], 'elements': extra})
    c = with_pp(ctx, R)
    zv = {e: BN.zval(os.path.join(pdir, fn)) for e, fn in c['pool'].items()}
    for p in T['phases']:
        n = sum(zv[s] for s in p['symbols'])
        if n > MAX_ELEC:
            raise Stop(f"기준상 {p['name']} 의 전자가 {n:g} 개다 (> {MAX_ELEC}) — 사용자 결정")
    inputs = {}
    for j in jobs_of(T):
        if j['what'][-1] != 'gap':              # 이완 뒤에 정해지는 띠틈 입력 말고는 지금 다 만들어 본다 (짝수 전자 · PP · 조성이 틀리면 여기서 멈춘다)
            try:
                txt, m = render(c, T, j, {}, pdir)
            except ValueError as e:
                raise Stop(f"{j['job']}: 입력을 못 만든다 ({e}) — 사용자 결정")
            inputs[j['job']] = dict(m, input_sha256=D._sha_txt(txt))
    D._write_json(os.path.join(R, 's2_inputs.json'), {'plan_sha256': want['plan_sha256'], 'jobs': inputs})
    D._write_json(os.path.join(R, 's2_plan.json'), plan)
    D._write_json(os.path.join(R, 's2_targets.json'), T)
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE=S2\nJOBS={len(plan['jobs'])}\nJOB_LIST={' '.join(j['job'] for j in plan['jobs'])}\n"
                 + ''.join(f"NAME_{t['tag'].upper()}={t['key']}\n" for t in T['targets'] + T['controls']))
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


def load_run(ctx, R, expect=None):
    """실행 (또는 회수) 폴더 → (맥락 + PP · 대상 · 계획 · 메타). 봉인 · 계획 · 대상이 init 때와 같아야 한다."""
    mp = os.path.join(R, 's2_meta.json')
    if not os.path.exists(mp):
        raise Stop(f'{D._rel(R)} 에 s2_meta 가 없다 — dft-init 먼저 (러너가 한다)')
    meta, plan, T = D._read_json(mp), D._read_json(os.path.join(R, 's2_plan.json')), load_targets(ctx, os.path.join(R, 's2_targets.json'))
    if meta.get('schema') != SCHEMA['meta'] or meta.get('manifest_sha256') != ctx['seal'] or F.canon_sha(plan) != meta.get('plan_sha256') or F.canon_sha(T) != plan['targets_sha256']:
        raise Stop(f'{D._rel(R)}: 봉인 · 계획 · 대상이 init 때와 다르다')
    F.check_expect(plan, expect)
    return T, plan, meta


def load_jobs(ctx, T, meta, R):
    out, p, names = {}, os.path.join(R, 'jobs.jsonl'), {j['job'] for j in jobs_of(T)}
    for r in (F._jsonl(p) if os.path.exists(p) else []):
        if r.get('schema') != SCHEMA['job'] or r.get('manifest_sha256') != ctx['seal'] or r.get('plan_sha256') != meta['plan_sha256'] or r.get('job') not in names \
                or r['job'] in out or r.get('state') not in ('ok', 'flagged', 'failed', 'skipped'):
            raise Stop(f"jobs.jsonl 의 기록 {r.get('job')!r} 이 이번 것이 아니거나 두 번이다")
        out[r['job']] = r
    return out


# ---------------------------------------------------------------- 출력 판독
def judge_sp(ctx, s, segs):
    """단일점 조각들 → (코드, 상태, 이유, 잰 것). 구조가 입력 그대로인지 · 수렴 · 에너지 하나 · 힘 전부를 본다."""
    p = G.read_out(segs[-1][1])
    info = {'n_segments': len(segs), 'n_k': p['n_k'], 'n_iter': p['n_iter_conv'], 'ram': p['ram'], 'wall_s': p['wall_s']}
    e = G._early(segs)
    if e:
        return e[0], 'failed', e[1], info
    bad = []
    if not p['converged']:
        bad.append('수렴 줄이 없다')
    if p['version'] != ctx['sw']['qe']:
        bad.append(f"QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
    if p['symbols'] != list(s['symbols']):
        bad.append('원자 목록이 입력과 다르다')
    elif float(np.abs(np.asarray(p['positions_A']) - np.asarray(s['positions_A'], float)).max()) > D.QE_POS_TOL_A:
        bad.append('좌표가 입력과 다르다')
    if p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - np.asarray(s['cell_A'], float)).max()) > D.QE_POS_TOL_A:
        bad.append('셀이 입력과 다르다')
    if p['n_bang'] != 1 or p['energy_Ry'] is None:
        bad.append(f"에너지 줄 {p['n_bang']} 개 (하나여야)")
    if p['force_idx'] != list(range(1, len(s['symbols']) + 1)):
        bad.append(f"힘 줄 {len(p['force_idx'])} 개 (원자마다 하나여야)")
    if bad:
        return 0, 'failed', ' · '.join(bad), info
    fo = np.linalg.norm(np.asarray(p['forces_Ry_bohr'], float) * D.RYB_EVA, axis=1)
    info.update(energy_eV=p['energy_Ry'] * D.RY_EV, max_force_eV_A=round(float(fo.max()), 6), max_force_atom=int(fo.argmax()))
    return 0, 'ok', None, info


def judge_relax(ctx, T, s, segs, d):
    """이온 이완 조각들 → (코드, 상태, 표지, 이유, 잰 것) — 판정은 0 단계의 relax_result 그대로 · 첫 SCF 에너지 (단일점) 를 더한다."""
    ps = [D.parse_qe_relax(t) for _, t in segs]
    p = ps[-1]
    nogpu = [n for (n, _), q in zip(segs, ps) if q['header_done'] and not q['gpu']]
    if nogpu:
        return 0, 'failed', [], f"GPU 줄 없음 ({', '.join(nogpu)} — CPU 로 돈 조각)", {'n_segments': len(segs)}
    c = D.classify_relax(p)
    if c == 'stopped':
        return 4, None, [], '깨끗이 멈춤 — 다시 붙이면 이어 돈다', {}
    if c in D.RELAX_FAIL:
        return 0, 'failed', [], D.RELAX_FAIL[c], {'n_segments': len(segs), 'bfgs_steps': p['bfgs_steps'], 'wall_s': round(sum(q['wall_s'] or 0.0 for q in ps), 2)}
    if c != 'conv':
        return 3, None, [], {'oom': 'GPU 메모리 오류', 'error': f"QE 오류 ({p['error']})", 'none': D.QE_CRASH}[c], {}
    st, fl, why, res = D.relax_result(ctx, {'dft_cell_A': T['cell_A']}, {'symbols': list(s['symbols']), 'start_positions_A': s['positions_A'], 'smap': s['smap']}, segs, d)
    e0 = D._first_bang(segs)
    if st != 'failed' and e0 is None:
        st, why = 'failed', '첫 SCF 의 에너지가 없다'
    return 0, st, list(fl), why, dict(res, first_scf_eV=e0)


def judge_job(ctx, T, job, done, segs, d, m):
    """잡 하나의 출력 → (코드, 상태, 표지, 이유, 잰 것, 띠틈 기록)."""
    s = struct(ctx, T, job, done)
    if job['kind'] == 'sp':
        code, st, why, info = judge_sp(ctx, s, segs)
        return code, st, [], why, info, None
    if job['kind'] == 'relax':
        return judge_relax(ctx, T, s, segs, d) + (None,)
    if job['kind'] == 'vcrelax':
        p = T['phases'][job['what'][1]]
        return F.judge_job(ctx, {'n_fu': p['n_fu'], 'alpha_max': p['alpha_max']}, segs, D._atoms(s['symbols'], s['positions_A'], s['cell_A'])) + (None,)
    c = done[job['tag'].upper() + '_CSTAR']['result']
    if job['kind'] == 'scf':
        code, st, why, info = G.judge_scf(ctx, dict(s, energy_ref_eV=c['energy']['value']), segs)
        return code, st, [], why, info, None
    t = next(x for x in T['targets'] + T['controls'] if x['tag'] == job['tag'])
    lab = {'site': t['site'], 'geometry_hash': c['geometry_hash'], 'orbit_id': t['orbit'], 'g0_parent': None}
    shim = {'jobs': {'NSCF_x': m}, 'cells': {'x': {'label': lab}}}
    return G.judge_nscf(ctx, shim, 'x', D._segments(d, 'scf.out')[-1][1], segs)


# ---------------------------------------------------------------- 규칙 R1 · R2 (도는 중에도 본다)
def rule1(T, done):
    """R1 — 두 홉의 견줌 → None (아직) · [] (지남) · [걸린 홉]."""
    bad = []
    for c in T['calib']:
        r = done.get('CAL_' + c['name'].upper())
        if r is None:
            return None
        if r['state'] != 'ok' or abs(r['result']['energy_eV'] - c['E_ini_eV'] - c['escape_eV']) > CAL_EV:
            bad.append(c['name'])
    return bad


def rule2(T, done):
    """R2 — 안장점에 남은 힘이 문턱을 넘은 도펀트 (기록이 있는 것만) → [tag]."""
    return [t['tag'] for t in T['targets'] if any(r['state'] == 'ok' and r['result']['max_force_eV_A'] > FORCE_MAX for n, r in done.items() if re.fullmatch(t['tag'].upper() + r'_(ESC\d|FAR)', n))]


# ---------------------------------------------------------------- 잡
def record(meta, job, st, fl, why, info, gap=None, dens=None, sha=None, segs=()):
    return {'schema': SCHEMA['job'], 'manifest_sha256': meta['manifest_sha256'], 'plan_sha256': meta['plan_sha256'], 'job': job['job'], 'kind': job['kind'], 'tag': job['tag'], 'state': st,
            'flags': list(fl), 'reason': why, 'result': info, 'gap': gap, 'density': dens, 'input_sha256': sha, 'segments': [{'file': n, 'sha256': D._sha_txt(t)} for n, t in segs],
            'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')}


def finalize(ctx, T, meta, R, job, done, log=print):
    """잡의 지금 출력 → (코드, 글). 0 = 기록함 · 3 = 크래시 · QE 오류 · 메모리 (멈춤) · 4 = 깨끗이 멈춤 (이어 돈다)."""
    d = os.path.join(R, 'jobs', job['dir'])
    segs = D._segments(d, job['out'])
    if not segs:
        return 3, '출력 없음'
    txt, m = render(ctx, T, job, done, ctx['pseudo_dir'])
    code, st, fl, why, info, gap = judge_job(ctx, T, job, done, segs, d, m)
    if code:
        return code, why
    dens = None
    if job['kind'] == 'scf' and st == 'ok':
        dens = G.keep_density(d, job)
        if dens is None:
            st, why = 'failed', NO_RHO
    D.append_jsonl(os.path.join(R, 'jobs.jsonl'), record(meta, job, st, fl, why, info, gap, dens, D._sha_txt(txt), segs))
    log(f"  {job['job']}: {'읽음' if st != 'failed' else 'failed'}{(' — ' + mask(why)[:200]) if why else ''}")
    return 0, st


def next_job(ctx, T, meta, R, log=print):
    """다음 잡 → 러너가 읽는 KEY=VALUE. 기록된 잡 (실패 · 건너뜀도 기록) 은 지나가고, 앞 잡이 ok 가 아니면 '건너뜀' 을 적는다.
    끊긴 출력은 조각으로 옮긴다 — 이완은 깨끗이 멈췄으면 이어서, 그 밖은 처음부터. QE 오류 · 메모리로 끝난 잡은 되풀이하지 않는다."""
    D.verify_pp(ctx, ctx['pseudo_dir'])
    for job in jobs_of(T):
        done = load_jobs(ctx, T, meta, R)
        if job['job'] in done:
            continue
        late = [x for x in job['deps'] if x != 'R1' and (done.get(x) or {}).get('state') != 'ok']
        if late:
            D.append_jsonl(os.path.join(R, 'jobs.jsonl'), record(meta, job, 'skipped', [], '앞 잡이 ok 가 아니다: ' + ', '.join(late), {}))
            log(f"  {job['job']}: 건너뜀 (앞 잡 {', '.join(late)})")
            continue
        if job['tag'] != 'cal' and rule1(T, done) != []:
            return {'STOP_WHY': f"R1 — 0 단계의 홉 {', '.join(rule1(T, done) or ['기록 없음'])} 에서 단일점 장벽이 끝난 DFT 장벽과 문턱 넘게 다르다 (또는 못 읽었다). 나머지 잡을 돌리지 않는다 (사용자 결정)"}
        r2 = rule2(T, done)
        if len(r2) >= 2:
            return {'STOP_WHY': f"R2 — 안장점에 남은 힘이 문턱을 넘은 도펀트가 {len(r2)} 개다 ({', '.join(r2)}). 그 길을 DFT NEB 로 풀지는 사용자 결정"}
        d = os.path.join(R, 'jobs', job['dir'])
        os.makedirs(d, exist_ok=True)
        txt, _ = render(ctx, T, job, done, ctx['pseudo_dir'])
        inp, out, mode, use = os.path.join(d, job['input']), os.path.join(d, job['out']), 'fresh', job['input']
        want = D._read_json(os.path.join(R, 's2_inputs.json'))['jobs'].get(job['job'])
        if want is not None and want['input_sha256'] != D._sha_txt(txt):
            raise Stop(f"{job['job']}: 지금 만든 입력이 시작할 때 적은 지문과 다르다 — 돌리지 않는다")
        if os.path.exists(inp):
            if open(inp, encoding='utf-8').read() != txt:
                raise Stop(f"{job['job']}: {job['input']} 이 만든 글과 다르다 — 돌리지 않는다")
        else:
            with open(inp, 'w', encoding='utf-8') as fh:
                fh.write(txt)
        if os.path.exists(out) and os.path.getsize(out) == 0:
            os.unlink(out)
        if os.path.exists(out):
            code, msg = finalize(ctx, T, meta, R, job, done, log)
            if code == 0:
                continue
            if code == 3 and msg != D.QE_CRASH:
                return {'STOP_WHY': f"{job['job']}: 앞 조각이 {mask(msg)} 로 끝났다 — 같은 오류를 되풀이하지 않는다 (사용자 결정)"}
            n = D._rotate(d, job['out'])
            if code == 4 and job['kind'] == 'relax' and os.path.isfile(os.path.join(d, 'tmp', job['prefix'] + '.save', G.XML)):
                nb = max((D.parse_qe_relax(t)['bfgs_steps'] or 0 for _, t in D._segments(d, job['out'])), default=0)
                if nb >= D.QE_RELAX_NSTEP:
                    why = f'BFGS {nb} 걸음을 이어 돌기 합으로 다 썼다 — 미수렴'
                    D.append_jsonl(os.path.join(R, 'jobs.jsonl'), record(meta, job, 'failed', [], why, {'bfgs_steps': nb}, sha=D._sha_txt(txt), segs=D._segments(d, job['out'])))
                    log(f"  {job['job']}: failed — {why}")
                    continue
                mode, use = 'restart', 'relax_restart.in'
                with open(os.path.join(d, use), 'w', encoding='utf-8') as fh:
                    fh.write(D.restart_variant(txt, 'relax'))
            log(f"  {job['job']}: 앞 조각 ({mask(msg)}) → {job['out']}.seg{n} · {'이어서' if mode == 'restart' else '처음부터'}")
        if job['kind'] == 'nscf':
            G.ready_density(d, job, done[job['tag'].upper() + '_SCF']['density'])
        elif mode == 'fresh':
            D._drop_scratch(d)
        D._clear_exit(d, job['prefix'])
        return {'JOB': job['job'], 'KIND': job['kind'], 'BIN': job['bin'], 'DIR': d, 'INPUT': use, 'OUT': job['out'], 'PREFIX': job['prefix'],
                'SEG': str(len(D._segments(d, job['out'])) + 1), 'MODE': mode, 'SPCHECK': '0'}
    return {'JOB': ''}


# ---------------------------------------------------------------- 회수 · 판정 줄 · 내보내기
def collect(ctx, T, meta, R, log=print):
    """모든 잡에 기록이 있는지 보고 s2_collect/jobs.json 을 쓴다 (판정은 저장소에서 read 가 한다)."""
    done, J = load_jobs(ctx, T, meta, R), jobs_of(T)
    left = [j['job'] for j in J if j['job'] not in done]
    if left:
        raise Stop(f"기록이 없는 잡 {len(left)} 개 ({', '.join(left[:4])}) — 회수하지 않는다")
    tmp, final = os.path.join(R, 's2_collect.tmp'), os.path.join(R, 's2_collect')
    for p in (tmp, final):
        if os.path.isdir(p):
            shutil.rmtree(p)
    D._write_json(os.path.join(tmp, 'jobs.json'), {'schema': SCHEMA['out'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'tool': TOOL_SHA16,
                                                   'states': {j['job']: done[j['job']]['state'] for j in J}})
    os.rename(tmp, final)
    n = {s: sum(r['state'] == s for r in done.values()) for s in ('ok', 'flagged', 'failed', 'skipped')}
    log(f"  회수 — 잡 {len(J)}: 읽음 {n['ok'] + n['flagged']} · 실패 {n['failed']} · 건너뜀 {n['skipped']}")


def verdict(R):
    """화면의 한 줄 — 진행 · 멈춘 자리 (값은 안 싣는다)."""
    jp, pl = os.path.join(R, 'jobs.jsonl'), os.path.join(R, 's2_plan.json')
    rs = F._jsonl(jp) if os.path.exists(jp) else []
    n = len(D._read_json(pl)['jobs']) if os.path.exists(pl) else 0
    c = {s: sum(r['state'] == s for r in rs) for s in ('failed', 'skipped')}
    core = f"잡 {len(rs)}/{n}" + ''.join(f" · {ko} {c[k]}" for k, ko in (('failed', '실패'), ('skipped', '건너뜀')) if c[k])
    stop, paused, tail = F._last_line(os.path.join(R, 'STOPPED.txt')), F._last_line(os.path.join(R, 'PAUSED.txt'), 200), ' — 도펀트마다의 판정은 회수 뒤 저장소에서 (도구 read)'
    if stop:
        return f'판정 2 단계 멈춤 (사용자 결정) ({core}){tail} · 멈춘 자리: {mask(stop)}'
    if paused:
        return f'판정 2 단계 잠깐 멈춤 (다시 붙이면 이어 돈다) ({core}){tail} · {paused}'
    if os.path.isdir(os.path.join(R, 's2_collect')) and rs and len(rs) == n:
        return f'판정 2 단계 계산 끝 ({core}){tail}'
    return f'판정 2 단계 진행 중 ({core}){tail}'


def export(ctx, R, out, log=print):
    """회수 묶음 — 대상 · 계획 · 잡 기록 · 입력 (평문) · 출력 (gz) · 새 원소의 PP (gz) · 판 · 벽시계 · GPU 표본 · SHA256SUMS. 이미 있으면 Stop."""
    if os.path.lexists(os.path.abspath(out)):
        raise Stop(f'{D._rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    T, plan, meta = load_run(ctx, R)
    done, tmp, n_out = load_jobs(ctx, T, meta, R), out + '.tmp', 0
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    for fn in ('s2_meta.json', 's2_plan.json', 's2_targets.json', 's2_inputs.json', 'pp_extra.json', 'plan.txt', 'software.json', 'STOPPED.txt', 'PAUSED.txt', 'run.mode', 'gpu_gate.txt', 'cap.txt',
               'segments.tsv', 'jobs.jsonl', 'gpumem.csv'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    os.makedirs(os.path.join(tmp, 'pseudo_new'))
    for x in D._read_json(os.path.join(R, 'pp_extra.json'))['elements'].values():
        with open(os.path.join(tmp, 'pseudo_new', x['file'] + '.gz'), 'wb') as fh:
            fh.write(D._gz_bytes(open(os.path.join(R, 'jobs', 'pseudo', x['file']), 'rb').read()))
    for j in jobs_of(T):
        d, od = os.path.join(R, 'jobs', j['dir']), os.path.join(tmp, 'jobs', j['dir'])
        if not os.path.exists(os.path.join(d, j['input'])):
            continue
        os.makedirs(od, exist_ok=True)
        shutil.copyfile(os.path.join(d, j['input']), os.path.join(od, j['input']))
        for name, txt in D._segments(d, j['out']):
            with open(os.path.join(od, name + '.gz'), 'wb') as fh:
                fh.write(D._gz_bytes(txt.encode('utf-8')))
            n_out += 1
    if os.path.isdir(os.path.join(R, 's2_collect')):
        shutil.copytree(os.path.join(R, 's2_collect'), os.path.join(tmp, 's2_collect'))
    used = D.dft_cost(R)
    D._write_json(os.path.join(tmp, 'timings.json'), {'jobs': [{'job': r['job'], 'state': r['state'], **{k: r['result'].get(k) for k in ('n_k', 'wall_s', 'ram')}} for r in done.values()],
                                                      'dft_used_s': used, 'gpu': D._gpu_samples(R)})
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    D._write_json(os.path.join(tmp, 'export_state.json'), {'mode': 'S2', 'jobs': len(done), 'of': len(plan['jobs']), 'outputs': n_out, 'collect': os.path.isdir(os.path.join(tmp, 's2_collect')),
                                                           'verdict': verdict(R)})
    n = len([fn for _, _, fns in os.walk(tmp) for fn in fns])
    D.resum(tmp)
    os.rename(tmp, out)
    log(f'  내보냄 {n + 1} 파일 · 잡 {len(done)}/{len(plan["jobs"])} · 출력 조각 {n_out} · DFT GPU {used / 3600:.2f} h')


# ---------------------------------------------------------------- 판독 (회수 뒤 · 저장소에서 · R1 – R8)
def reread(ctx, T, plan, meta, raw, want_tar=None):
    """올라온 출력을 다시 읽어 잡 기록을 새로 만든다 — 올라온 기록과 상태 · 값이 같아야 한다."""
    for ln in open(os.path.join(raw, 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        if S._sha256_file(os.path.join(raw, p)) != h:
            raise Stop(f'{p} 가 SHA256SUMS 와 다르다')
    old, new = load_jobs(ctx, T, meta, raw), {}
    with tempfile.TemporaryDirectory(prefix='li2s_s2_') as td:
        pdir = os.path.join(td, 'pseudo')
        D.stage_pseudo(ctx, pdir)
        px = D._read_json(os.path.join(raw, 'pp_extra.json'))
        extra = px['elements']
        if sorted(extra) != plan['pp']['new']:
            raise Stop('새 원소의 PP 명단이 계획과 다르다')
        if px['tar_sha256'] != (want_tar or PP_TAR['sha256']):
            raise Stop('새 원소의 PP 를 꺼낸 GBRV 묶음이 박아 둔 것이 아니다')
        for x in extra.values():
            with open(os.path.join(pdir, x['file']), 'wb') as fh:
                fh.write(gzip.open(os.path.join(raw, 'pseudo_new', x['file'] + '.gz')).read())
        c = dict(ctx, pool=dict(ctx['pool'], **{e: x['file'] for e, x in extra.items()}), pp_sha=dict(ctx['pp_sha'], **{e: x['sha256'] for e, x in extra.items()}), pseudo_dir=pdir)
        D.verify_pp(c, pdir)
        for job in jobs_of(T):
            r = old.get(job['job'])
            if r is None or r['state'] == 'skipped':
                new[job['job']] = r
                continue
            d = os.path.join(td, 'jobs', job['dir'])
            os.makedirs(d, exist_ok=True)
            for s in r['segments']:
                t = gzip.open(os.path.join(raw, 'jobs', job['dir'], s['file'] + '.gz'), 'rt', encoding='utf-8').read()
                if D._sha_txt(t) != s['sha256']:
                    raise Stop(f"{job['job']}: {s['file']} 가 kgy 에서 읽은 출력이 아니다")
                with open(os.path.join(d, s['file']), 'w', encoding='utf-8') as fh:
                    fh.write(t)
            segs = D._segments(d, job['out'])
            txt, m = render(c, T, job, new, pdir)
            if D._sha_txt(txt) != r['input_sha256'] or open(os.path.join(raw, 'jobs', job['dir'], job['input']), encoding='utf-8').read() != txt:
                raise Stop(f"{job['job']}: 입력이 여기서 만든 글과 다르다")
            code, st, fl, why, info, gap = judge_job(c, T, job, new, segs, d, m)
            if code == 4 and r['state'] == 'failed':          # 이어 돌기 합이 다 찬 이완 — 마지막 조각은 '깨끗이 멈춤' 이다
                new[job['job']] = r
                continue
            if st == 'ok' and r['state'] == 'failed' and r['reason'] == NO_RHO:      # 출력은 멀쩡하고 밀도 파일만 없던 SCF — 파일은 여기서 못 본다
                st = 'failed'
            if code or st != r['state'] or F.canon_sha(json.loads(json.dumps([info, gap]))) != F.canon_sha([r['result'], r['gap']]):
                raise Stop(f"{job['job']}: 다시 읽은 기록이 올라온 기록과 다르다 — 판정하지 않는다")
            new[job['job']] = dict(r, result=info, gap=gap)
    return new


def fit_b0(T, done):
    """B₀ (GPa) — 일곱 점이 다 있어야 한다. 없으면 (None, 까닭)."""
    A = np.asarray(T['eos']['prim_cell_A'], float)
    rs = [done.get(f'B0_{i + 1}') for i in range(len(T['eos']['fractions']))]
    if any(r is None or r['state'] != 'ok' for r in rs):
        return None, 'B₀ 의 일곱 점이 다 있지 않다'
    V = [abs(float(np.linalg.det(A))) * f for f in T['eos']['fractions']]
    try:
        return S.fit_b0(V, [r['result']['energy_eV'] for r in rs], expected_fractions=T['eos']['fractions'], v_ref=T['eos']['V_ref_A3'])['B0_GPa'], None
    except ValueError as e:
        return None, mask(e)


def judge_target(ctx, T, t, done, r1_ok, b0):
    """도펀트 하나 → DFT 값 · 축마다의 차 · 판정 (R2 – R5 · R7 · R8)."""
    g, hold, off, dft = t['tag'].upper(), [], [], {}
    get = lambda n: done.get(f'{g}_{n}') or {'state': 'missing'}
    ok = lambda n: get(n)['state'] == 'ok'
    c = get('CSTAR')
    if c['state'] != 'ok':
        return {'key': t['key'], 'rank': t['rank'], 'verdict': '확인 못 함', 'why': [f"C* 이완이 {c['state']}"], 'dft': {}, 'diff': {}, 'off': [], 'notes': []}
    Ec, notes = c['result']['energy'], []
    # R4 — 가장 낮은 배치
    if 'none' in t['second']:
        notes.append('R4: ' + t['second']['none'])
    elif not ok('SECOND'):
        hold.append('둘째 배치 단일점이 없다')
    else:
        dft['second_minus_cstar_eV'] = get('SECOND')['result']['energy_eV'] - c['result']['first_scf_eV']
        if dft['second_minus_cstar_eV'] < -ARR_EV:
            hold.append('가장 낮은 배치가 바뀐다 (R4)')
    # E1
    ph = [{'name': d['name'], 'counts': T['counts'][d['material_id']], 'material_id': d['material_id'], 'energy': None} for d in t['win']]
    for p in ph:
        r = done.get('VC_' + re.sub('[^a-z0-9]', '_', p['material_id'].lower()))
        p['energy'] = T['known_phases'].get(p['material_id'], r['result'].get('energy_eV_fu') if r and r['state'] == 'ok' else None)
    if any(p['energy'] is None for p in ph):
        hold.append('기준상의 DFT 에너지가 없다 (E1)')
    else:
        e1 = S.e1_record(Ec, dict(t['comp']), ph, 1, stress_GPa=c['result']['stress_GPa'], V0_A3=abs(float(np.linalg.det(np.asarray(T['cell_A'], float)))), B0_GPa=b0, only_phases=[p['name'] for p in ph])
        dft['E1_raw'] = e1['E1_raw']['value']
        if S.is_ok(e1['E1_corr']):
            dft['E1_corr'], dft['tier'] = e1['E1_corr']['value'], S.g2_tier(e1['E1_corr'], ctx['dec'])
            if dft['tier'] != t['uma']['tier']:
                notes.append(f"R7: 층이 다르다 (UMA {t['uma']['tier']} · DFT {dft['tier']}) — DFT 의 층을 쓴다")
        else:
            hold.append('B₀ 가 없어 E1 의 층을 못 정한다')
    # E2
    rel = c if t['rel'].get('self') else get('REL')
    if rel['state'] != 'ok':
        hold.append('풀어낸 상태의 이완이 없다 (E2)')
    else:
        dft['E2'] = Ec['value'] - rel['result']['energy']['value']
    # E3 (R1 · R2)
    sad = lambda n: ('없음' if not ok(n) else '힘' if get(n)['result']['max_force_eV_A'] > FORCE_MAX else None)
    names = [f'ESC{i + 1}' for i in range(len(t['escape']))]
    if not r1_ok:
        hold.append('R1 을 못 지나 E3 을 안 쓴다')
    else:
        bad = {n: sad(n) for n in names + ['FAR'] if sad(n)}
        for n, w in bad.items():
            hold.append(f"{'먼 홉' if n == 'FAR' else '탈출 홉 ' + n[3:]} 안장점: " + ('계산이 없다' if w == '없음' else '남은 힘이 문턱을 넘는다 (R2)'))
        if names and not any(n in bad for n in names):
            dft['E3_escape_min'] = min(get(n)['result']['energy_eV'] - Ec['value'] for n in names)
        if 'FAR' not in bad and rel['state'] == 'ok':
            if ok('FAREND'):
                dft['E3_far_KRA'] = get('FAR')['result']['energy_eV'] - 0.5 * (rel['result']['energy']['value'] + get('FAREND')['result']['energy']['value'])
            else:
                hold.append('먼 홉의 끝점 이완이 없다')
    # R3 — 축마다
    diff = {k: dft[k] - t['uma'][k] for k in AXES if k in dft and t['uma'][k] is not None}
    off = [k for k, d in diff.items() if abs(d) > AXES[k]]
    if 'E2' in diff and abs(dft['E2']) >= SIGN_MIN and dft['E2'] * t['uma']['E2'] < 0 and 'E2' not in off:
        off.append('E2')
    # E_eff
    need = ['E2', 'E3_far_KRA'] + (['E3_escape_min'] if names else [])
    if all(k in dft for k in need) and not any('R4' in h for h in hold):
        dft['E_eff'] = max([-dft['E2'] + dft['E3_far_KRA']] + ([dft['E3_escape_min']] if names else []))
    # E4 (R8)
    n = get('NSCF')
    if n['state'] in ('ok', 'flagged') and n['gap']['status'] in ('ok', 'flagged'):
        dg = S.dgap_record(n['gap'], T['undoped_gap'])
        dft['dgap_eV'] = dg['value']
        notes.append('R8: 띠틈의 변화가 문턱 안이다' if abs(dg['value']) < GAP_EV else 'R8: 띠틈이 넓어진다' if dg['value'] > 0 else 'R8: 띠틈에 문턱을 넘는 변화가 있다 (방향은 +U 를 봐야 한다)')
    else:
        notes.append('R8: 띠틈을 못 읽었다')
    v = '확인 못 함' if hold else '어긋남' if off else '확인'
    return {'key': t['key'], 'rank': t['rank'], 'verdict': v, 'why': hold, 'off': off, 'dft': dft, 'diff': diff, 'notes': notes}


def order_rule(rows, T):
    """R6 — UMA 에서 0.05 eV 넘게 갈린 쌍 가운데 DFT 에서 0.05 eV 넘게 뒤집힌 것."""
    u = {t['key']: t['uma']['E_eff'] for t in T['targets']}
    have = [r['key'] for r in rows if 'E_eff' in r['dft']]
    e = {r['key']: r['dft']['E_eff'] for r in rows if 'E_eff' in r['dft']}
    flips, n = [], 0
    for a in have:
        for b in have:
            if u[a] < u[b] - TIE_EV:
                n += 1
                if e[a] > e[b] + TIE_EV:
                    flips.append([a, b])
    order = sorted(have, key=lambda k: (e[k], k))
    groups = []
    for k in order:                 # 앞 묶음의 첫째에서 0.05 eV 안이면 같은 묶음
        if groups and e[k] <= e[groups[-1][0]] + TIE_EV:
            groups[-1].append(k)
        else:
            groups.append([k])
    say = '말하지 않는다 (셀 수 있는 도펀트가 둘보다 적다)' if len(have) < 2 else '순서를 말하지 못한다 (UMA 에서 갈린 쌍이 없다)' if n == 0 else '순서가 뒤집힌 쌍이 있다' if flips else '순서가 유지된다'
    return {'say': say, 'pairs': n, 'flips': flips, 'dft_groups': groups, 'left_out': [r['key'] for r in rows if 'E_eff' not in r['dft']]}


def read_out(ctx, T, done):
    """잡 기록 → 판정 (등록 파일 R1 – R8)."""
    r1 = rule1(T, done)
    b0, why = fit_b0(T, done)
    rows = [judge_target(ctx, T, t, done, r1 == [], b0) for t in T['targets']]
    ctl = []
    for t in T['controls']:
        n = done.get(t['tag'].upper() + '_NSCF') or {'state': 'missing'}
        ctl.append({'key': t['key'], 'state': n['state'], 'dgap_eV': S.dgap_record(n['gap'], T['undoped_gap'])['value'] if n['state'] in ('ok', 'flagged') else None})
    cal = [{'name': c['name'], 'diff_eV': (done['CAL_' + c['name'].upper()]['result']['energy_eV'] - c['E_ini_eV'] - c['escape_eV']) if (done.get('CAL_' + c['name'].upper()) or {}).get('state') == 'ok' else None,
            'max_force_eV_A': ((done.get('CAL_' + c['name'].upper()) or {}).get('result') or {}).get('max_force_eV_A')} for c in T['calib']]
    return {'R1': {'pass': r1 == [], 'failed': r1, 'hops': cal}, 'B0_GPa': b0, 'B0_why': why, 'targets': rows, 'order': order_rule(rows, T), 'controls': ctl, 'redo_at_444': T['redo_at_444'],
            'n_confirmed': sum(r['verdict'] == '확인' for r in rows)}


def read_lines(res):
    """화면에 찍는 판정 (값 없이)."""
    L = [f"  R1 견줌: {'지남' if res['R1']['pass'] else '걸림 — ' + ', '.join(res['R1']['failed'] or ['기록 없음'])}"]
    for r in res['targets']:
        L.append(f"  {r['rank']}. {r['key']}: {r['verdict']}" + (f" ({', '.join(r['off'])})" if r['verdict'] == '어긋남' else f" ({'; '.join(r['why'])})" if r['why'] else ''))
        L += [f'       {mask(n)}' for n in r['notes']]
    L.append(f"  R6 순서: {res['order']['say']} (견준 쌍 {res['order']['pairs']} · 뒤집힌 쌍 {len(res['order']['flips'])} · E_eff 를 못 센 도펀트 {', '.join(res['order']['left_out']) or '없음'})")
    if res['redo_at_444']:
        L.append(f"  1 단계가 큰 셀로 다시 센 항목: {', '.join(res['redo_at_444'])} — 여기서는 3×3×3 끼리 견줬다")
    return L


# ---------------------------------------------------------------- CLI
def ledger_ok(root=None):
    """원장의 결정이 비준돼 있고 이 도구의 수와 같은가 → (참/거짓, 까닭)."""
    d = [x for x in D._read_json(os.path.join(root or S.ROOT, 'db/governance/decisions.json'))['decisions'] if x['id'] == RULE]
    if len(d) != 1:
        return False, '원장에 결정이 없다'
    m = d[0].get('machine') or {}
    want = {'cap_gpu_h': CAP_GPUH, 'top_k': TOP_K, 'max_reference_vc_relax': MAX_VC, 'saddle_calibration_eV': CAL_EV, 'saddle_force_eV_per_A': FORCE_MAX}
    bad = [k for k, v in want.items() if m.get(k) != v]
    if bad:
        return False, f"원장의 수가 도구와 다르다 ({', '.join(bad)})"
    if d[0].get('decision_state') != 'active':
        return False, '아직 비준되지 않았다'
    return True, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('targets', 'check', 'dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export', 'read'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name in ('dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export'):
            p.add_argument('--run', required=True)
        if name in ('dft-plan', 'dft-init', 'read'):
            p.add_argument('--targets', required=True)
        if name in ('dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-collect'):
            p.add_argument('--expect-plan')
        if name in ('targets', 'export', 'read'):
            p.add_argument('--out', required=True)
        if name == 'targets':
            p.add_argument('--src1', required=True)
            p.add_argument('--src1-sums', required=True)
        if name == 'dft-init':
            p.add_argument('--pp-tar')
        if name == 'check':
            p.add_argument('--qe-out')
            p.add_argument('--write-sw')
        if name == 'dft-check':
            p.add_argument('--job', required=True)
        if name == 'status':
            p.add_argument('--write-verdict', action='store_true')
        if name == 'read':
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
        if a.cmd == 'targets':
            if os.path.exists(a.out):
                raise Stop(f'{D._rel(a.out)} 이 이미 있다 — 덮어쓰지 않는다')
            if S._sha256_file(os.path.join(S.ROOT, a.src1, 'SHA256SUMS')) != a.src1_sums:
                raise Stop('1 단계 회수 폴더의 지문이 다르다')
            src1 = P.Sources(ctx)
            run = P.load_raw(ctx, src1, P.make_plan(ctx, src1), os.path.join(S.ROOT, a.src1))
            res = P.read_out(run, P.pinned_verdict(ctx, P.G0_FILE, 'g0'), P.pinned_verdict(ctx, P.G1_FILE, 'g1'))
            T = make_targets(ctx, src1, run, res, F.Sources(ctx), (a.src1, a.src1_sums))
            D._write_json(a.out, T)
            print(f'  {plan_line(T, make_plan(ctx, T))}\n  대상 파일 {a.out} · 지문 {S._sha256_file(a.out)}\n  PLAN_SHA={F.canon_sha(make_plan(ctx, T))}')
            return 0
        if a.cmd in ('dft-plan', 'dft-init'):
            good, why = ledger_ok()
            if not good:
                raise Stop(f'{RULE}: {why} — 시작하지 않는다')
            T = load_targets(ctx, a.targets)
            plan = make_plan(ctx, T)
            F.check_expect(plan, a.expect_plan)
            if a.cmd == 'dft-plan':
                print(f'  {plan_line(T, plan)}\n  PLAN_SHA={F.canon_sha(plan)}')
                return 0
            os.makedirs(R, exist_ok=True)
            how = init_run(ctx, T, plan, R, a.pp_tar)
            print(f"  실행 폴더 {D._rel(R)} — {'처음' if how == 'new' else '이어서 (같은 봉인 · 계획)'}")
            return 0
        if a.cmd == 'read':
            T, plan, meta = load_run(ctx, a.raw)
            if F.canon_sha(T) != F.canon_sha(load_targets(ctx, a.targets)):
                raise Stop('회수한 대상 파일이 저장소의 것과 다르다')
            res = read_out(ctx, T, reread(ctx, T, plan, meta, a.raw))
            D._write_json(a.out, dict({'schema': SCHEMA['read'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'tool': TOOL_SHA16}, **res))
            print('\n'.join(read_lines(res)) + f'\n  → {a.out}')
            return 0
        T, plan, meta = load_run(ctx, R, a.expect_plan)
        if a.cmd == 'dft-collect':
            collect(ctx, T, meta, R)
            return 0
        c = with_pp(ctx, R)
        if a.cmd == 'dft-next':
            print(''.join(f"{k}={str(v).replace(chr(10), ' ')}\n" for k, v in next_job(c, T, meta, R, err).items()), end='')
            return 0
        if a.cmd == 'dft-check':
            job = next((j for j in jobs_of(T) if j['job'] == a.job), None)
            if job is None:
                raise Stop(f'모르는 잡 {a.job!r}')
            done = load_jobs(ctx, T, meta, R)
            if a.job in done:
                print(f'  {a.job}: 이미 기록됨')
                return 0
            code, msg = finalize(c, T, meta, R, job, done)
            if code:
                print(f'  {a.job}: {mask(msg)}')
            return code
    except (Stop, S.GateRefused, S.OpenDecision, O.OpenDecision) as e:
        print(f'⛔ {e}', flush=True)
        return 2
    return 2


# ---------------------------------------------------------------- 시험 대역 (장난감 1 단계 런 · 가짜 PP 묶음 · 가짜 QE 출력) — 진짜 계산과 무관
FAKE_Z = {'Na': 9.0, 'Mg': 10.0, 'F': 7.0, 'Al': 4.0}      # Al 은 장난감 명단이 공공 하나짜리라 짝수로 꾸민다
RY_LAST = 0.0015                    # 가짜 이완의 첫 SCF − 마지막 에너지 (Ry · li2s_stage0_run._fake_relax_events 의 네 걸음)


def _toy_run(seal, small=False, keep=None):
    """1 단계 도구의 장난감 런을 끝까지 돌린다 → (ctx · src · run). keep = 저장해 두고 다시 쓸 파일 (되풀이 시험용)."""
    import pickle
    if keep and os.path.exists(keep):
        ctx, src, plan, recs = pickle.load(open(keep, 'rb'))
        return ctx, src, P.Run(ctx, src, plan, recs=recs)
    ctx, src, plan, mk = P._toy_open(seal, small=small)
    toy, R = mk(), tempfile.mkdtemp(prefix='li2s_s2_toy_')
    try:
        P.init_run(ctx, plan, R, lambda *a: None)
        for _ in range(60):
            if P.Run(ctx, src, plan, R).left()[0] == 'END':
                break
            P.work(P.Run(ctx, src, plan, R), 0, 1, lambda: toy, log=lambda *a: None)
        recs = [P.slim(P.Run(ctx, src, plan, R), r) for r in P.Run(ctx, src, plan, R).rec.values()]
    finally:
        shutil.rmtree(R, ignore_errors=True)
    if keep:
        pickle.dump((ctx, src, plan, recs), open(keep, 'wb'))
    return ctx, src, P.Run(ctx, src, plan, recs=recs)


def _fake_tar(path, z, extra=()):
    """시험용 GBRV 묶음 — 원소마다 고를 파일 하나 + 고르면 안 되는 이름들 → sha256."""
    import io
    names = [(f'{e.lower()}_pbe_v1.4.uspp.F.UPF', v) for e, v in z.items()] + [(f'{e.lower()}_pbe_plus4_v1.uspp.F.UPF', v) for e, v in z.items()] \
        + [(f'{e.lower()}_pbe_v1.4.uspp.F.UPF.bak', v) for e, v in z.items()] + list(extra)
    with tarfile.open(path, 'w:gz') as tf:
        for n, v in names:
            b = (f'<UPF version="2.0.1">\n<PP_HEADER element="x" {f"z_valence={chr(34)}{v:.2f}{chr(34)}" if v else ""}/>\n{n}\n').encode()
            m = tarfile.TarInfo('all_pbe/' + n)
            m.size = len(b)
            tf.addfile(m, io.BytesIO(b))
    return S._sha256_file(path)


def _fake_E(ctx, T, shift=None):
    """대상 파일의 UMA 값 그대로 나오는 가짜 DFT 에너지 → {잡: eV} (기준상은 화학식당 · 이완은 마지막 값). shift = {잡 또는 't1:E1': 더할 값}."""
    s, E = shift or {}, {}
    for c in T['calib']:
        E['CAL_' + c['name'].upper()] = c['E_ini_eV'] + c['escape_eV']
    vc = lambda pid: 'VC_' + re.sub('[^a-z0-9]', '_', pid.lower())
    for p in T['phases']:
        E[vc(p['id'])] = -30.0 * p['nat'] / p['n_fu']
    for t in T['targets']:
        g, u = t['tag'].upper(), t['uma']
        ph = [{'name': d['name'], 'counts': T['counts'][d['material_id']], 'material_id': d['material_id'], 'energy': T['known_phases'].get(d['material_id'], E.get(vc(d['material_id'])))} for d in t['win']]
        e1 = lambda e: S.e1_record(S.ok(e, 'eV/cell'), dict(t['comp']), ph, 1, only_phases=[p['name'] for p in ph])['E1_raw']['value']
        E[g + '_CSTAR'] = u['E1_raw'] + s.get(t['tag'] + ':E1', 0.0) - e1(0.0)
        E[g + '_REL'] = E[g + '_CSTAR'] - u['E2'] - s.get(t['tag'] + ':E2', 0.0)
        E[g + '_FAREND'] = E[g + '_REL'] + 0.02
        E[g + '_SECOND'] = E[g + '_CSTAR'] + RY_LAST * D.RY_EV + 0.03
        for i in range(len(t['escape'])):
            E[f'{g}_ESC{i + 1}'] = E[g + '_CSTAR'] + u['E3_escape_min'] + 0.01 * i
        E[g + '_FAR'] = 0.5 * ((E[g + '_CSTAR'] if t['rel'].get('self') else E[g + '_REL']) + E[g + '_FAREND']) + u['E3_far_KRA']
    for i, f in enumerate(T['eos']['fractions']):
        E[f'B0_{i + 1}'] = -500.0 + 40.0 / S.EV_A3_TO_GPA * T['eos']['V_ref_A3'] / 2 * (f - 1.0) ** 2
    for t in T['targets'] + T['controls']:
        E.setdefault(t['tag'].upper() + '_CSTAR', -15000.0)
        E[t['tag'].upper() + '_SCF'] = E[t['tag'].upper() + '_CSTAR']
    return {k: v + s.get(k, 0.0) for k, v in E.items()}


def _fake_out(text, job, pdir, e_eV, gap_eV, mode='conv', force=0.01, n_fu=1):
    """입력 글 · 잡 → 가짜 출력 글 (mode 는 0 단계 대역의 말 그대로 · force = 단일점에서 원자 하나에 남은 힘 eV/Å)."""
    kind, e = job['kind'], None if e_eV is None else e_eV / D.RY_EV
    if kind == 'vcrelax':
        return F._fake_vc_text(text, mode, e_fu=e_eV)
    q = D.parse_scf_in(text)
    if kind == 'relax':
        return D._fake_relax_text(q, e_first_Ry=e + RY_LAST, **({'stop_after': 1} if mode == 'stop' else {'mode': mode}))
    if kind in ('scf', 'nscf'):
        return G._fake_text(text, pdir, 'CuI', e if e is not None else 0.0, gap_eV, mode)
    if mode in ('crash', 'oom', 'error', 'stop'):
        head = '\n'.join(D._fake_pw_head('PWSCF', q['cell'], q['symbols'], q['positions'], nstep=None)) + '\n'
        return head + {'crash': '     iteration #  1     ecut=    60.00 Ry\n', 'oom': '     Error in routine cegterg (1):\n     CUDA_ERROR_OUT_OF_MEMORY\n',
                       'error': '     Error in routine davcio (1):\n     error reading file\n', 'stop': '     Program stopped by user request\n\n   JOB DONE.\n'}[mode]
    fo = np.full((len(q['symbols']), 3), 1e-5)
    fo[-1] = [force / D.RYB_EVA, 0.0, 0.0]
    kw = {'conv': {}, 'nogpu': {'gpu': False}, 'version': {'version': '7.3'}, 'noconv': {'converged': False}, 'moved': {'shift': 2}, 'cell': {'axes_shift': True}, 'twobang': {'n_bang': 2},
          'dropforce': {'drop_force': True}, 'rename': {'rename_first': 'X'}}[mode]
    return D._fake_qe_out(text, energy_Ry=e, forces=fo, **kw)


def _fake_pw_main(argv):
    """시험 대역 — 가짜 pw.x 프로세스 (러너 · 붙이는 줄 시험용 · QE · GPU 없음). 빈 입력은 li2s_stage0_refs, 이온 이완은 li2s_stage0_run 의 대역에 넘기고 단일점 · 기준상 · 띠틈 셀은 여기서 낸다.
    FAKE_QE_MODE = 'prefix=mode' (단일점 · 이완 · 기준상) · 'prefix.scf=mode' · 'prefix.nscf=mode' (띠틈) · FAKE_QE_SP = {prefix: eV} JSON (이온 이완은 첫 SCF · 기준상은 화학식 하나) · FAKE_QE_GAP = {prefix: eV} JSON ·
    FAKE_QE_FORCE = {prefix: eV/Å} JSON · FAKE_QE_LOG = 부를 때마다 한 줄 · FAKE_QE_DT = 토막 사이의 초. <prefix>.EXIT 를 보면 깨끗이 멈춘다 (255)."""
    inp = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ('-in', '-inp', '-input', '-i')), None)
    text = open(inp, encoding='utf-8').read() if inp and os.path.exists(inp) else ''
    q = D.parse_scf_in(text) if text.strip() else None
    if q is None:
        return F._fake_pw_main(argv)
    if q['calculation'] == 'relax':
        return D._fake_qe_main(['pw'] + list(argv))
    pf, kind, js = q['prefix'], q['calculation'], lambda v: json.load(open(os.environ[v], encoding='utf-8')) if os.environ.get(v) else {}
    gap = pf.endswith('_gap')
    mode = D._fake_modes('FAKE_QE_MODE').get(f'{pf}.{kind}' if gap else pf, 'conv')
    if os.environ.get('FAKE_QE_LOG'):
        with open(os.environ['FAKE_QE_LOG'], 'a', encoding='utf-8') as fh:
            fh.write(f'pw {pf} {kind} {mode}\n')
    out = lambda L: (sys.stdout.write('\n'.join(L) + '\n'), sys.stdout.flush())
    dt, sv, e = float(os.environ.get('FAKE_QE_DT', '0.05')), os.path.join('tmp', pf + '.save'), js('FAKE_QE_SP').get(pf, -15000.0)
    stop = lambda: any(os.path.exists(p) for p in (pf + '.EXIT', os.path.join('tmp', pf + '.EXIT')))
    if kind == 'nscf' and not os.path.isfile(os.path.join(sv, G.DENSITY[0])):
        out(['     Program PWSCF v.7.4.1 starts on 28Dec2026 at 10: 0: 0 ', '     Error in routine read_rhog (1):', '     error opening file'])
        return 1
    use = 'conv' if mode in ('hang', 'nodens') else mode
    if gap:
        parts, rc = G._fake_parts(text, q['pseudo_dir'], 'CuI', e / D.RY_EV, js('FAKE_QE_GAP').get(pf, 3.0), use)
    elif kind == 'vc-relax':
        parts, rc = F._fake_vc_parts(text, use, js('FAKE_QE_SP').get(pf))          # 화학식 하나의 에너지
    else:
        L = _fake_out(text, {'kind': 'sp'}, None, e, None, use, js('FAKE_QE_FORCE').get(pf, 0.01)).split('\n')
        k = next((i + 1 for i, x in enumerate(L) if 'number of k points=' in x), len(L) // 2)
        parts, rc = [L[:k], L[k:k + 2], L[k + 2:]], 1 if use in ('crash', 'oom', 'error') else 0
    os.makedirs(sv, exist_ok=True)
    for i, L in enumerate(parts):
        if i == len(parts) - 1 and rc == 0:
            for fn, s in ((G.XML, f'<{kind} {pf}/>\n'), ('wfc1.dat', 'x')) + (((G.DENSITY[0], f'rho {pf}\n'),) if kind == 'scf' and mode != 'nodens' else ()):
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
    res, t_start, quiet = [0, 0], time.monotonic(), (lambda *a: None)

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

    def const(**kw):
        """모듈 상수를 잠깐 바꾼다."""
        @contextlib.contextmanager
        def cm():
            old = {k: globals()[k] for k in kw}
            globals().update(kw)
            try:
                yield
            finally:
                globals().update(old)
        return cm()

    tmp = tempfile.mkdtemp(prefix='li2s_s2_st_')
    try:
        seal = D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256']
        # ① 등록과 도구의 수 · 원장
        led = D._read_json(os.path.join(S.ROOT, 'db/governance/decisions.json'))
        ent = next(x for x in led['decisions'] if x['id'] == RULE)

        def ledger(state='active', drop=False, **kw):
            e = dict(copy.deepcopy(ent), decision_state=state)
            e['machine'] = dict(e['machine'], **kw)
            D._write_json(os.path.join(tmp, 'led', 'db/governance/decisions.json'), {'decisions': [] if drop else [e]})
            return ledger_ok(os.path.join(tmp, 'led'))
        chk(ledger() == (True, None) and ledger('proposed') == (False, '아직 비준되지 않았다') and ledger(cap_gpu_h=61)[0] is False and 'cap_gpu_h' in ledger(cap_gpu_h=61)[1]
            and ledger(drop=True)[0] is False, '① 원장 — 비준 + 같은 수일 때만 참 · 음성: 비준 전 · 다른 수 · 없는 결정')
        reg = D._read_json(os.path.join(S.ROOT, 'db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json'))
        rt = json.dumps(reg['2_결과_전에_정한_규칙'], ensure_ascii=False) + json.dumps(reg['1_무엇을_하나'], ensure_ascii=False) + json.dumps(reg['3_멈추고_사용자에게_묻는_때'], ensure_ascii=False)
        chk(all(k in rt for k in ('0.05', '0.25', '0.15', '0.10', '60', '81', '400')) and AXES == {'E1_raw': 0.15, 'E2': 0.10, 'E3_escape_min': 0.10, 'E3_far_KRA': 0.10} and (SIGN_MIN, TIE_EV, GAP_EV) == (0.05, 0.05, 0.10)
            and TOP_K == 5, '① 도구의 문턱 = 등록 · 0 단계 문턱 (0.15 · 0.10 · 0.05 · 0.25)')
        # ② 대상 파일
        toy, src1, run = _toy_run(seal, keep=os.environ.get('S2_TOY'))
        ctx = D.load_context(seal)                  # DFT 쪽은 진짜 봉인으로 (장난감 맥락은 명단만 줄인 것이다)
        res1 = P.read_out(run, {'pass': True}, {'state': 'pass'})
        src0 = F.Sources(ctx)
        mk = lambda r=run, q=res1, s=src1: make_targets(toy, s, r, q, src0, ('toy', '0' * 64))
        T = json.loads(json.dumps(mk()))
        t1 = T['targets'][0]
        chk([t['key'] for t in T['targets']] == [f"{r['element']}_{r['state']}" for r in res1['ranking']['ranked']] and [t['tag'] for t in T['targets']] == ['t1', 't2', 't3']
            and [t['key'] for t in T['controls']] == ['Cu_8c', 'I_4a'] and [c['name'] for c in T['calib']] == ['Zr', 'CuI'], '② 대상 — 순위의 위 도펀트 차례 · 안쪽 대조 둘 · 견줌 홉 둘')
        far = next(p for p in run.paths(t1['key']) if p['kind'] == 'far')
        nb = run.rec[far['task']]['neb']
        i = max(range(1, len(nb['energies_eV']) - 1), key=lambda k: nb['energies_eV'][k])
        chk(t1['far']['image'] == i and np.allclose(t1['far']['positions_A'], D.to_dft_positions(ctx, nb['positions_A'][i])) and t1['uma']['E3_far_KRA'] == run.e3(t1['key'])['E3_far_KRA']['value']
            and t1['uma']['E1_raw'] == run.e1(t1['key'])['E1_raw']['value'], '② 안장점 = 가장 높은 안쪽 상 · 견줄 UMA 값 = 3×3×3 의 값')
        chk(T['phases'] and [p['nat'] for p in T['phases']] == sorted(p['nat'] for p in T['phases']) and F.LI2S_ID in T['known_phases'] and not set(T['known_phases']) & {p['id'] for p in T['phases']}
            and len(T['eos']['fractions']) == 7 and abs(abs(np.linalg.det(np.array(T['eos']['prim_cell_A']))) - T['eos']['V_ref_A3']) < 1e-3, '② 기준상 — 0 단계에서 끝난 것은 다시 안 돈다 · 작은 셀부터 · B₀ 일곱 점')
        chk([len(t['escape']) for t in T['targets']] == [len([1 for e in [run.rec[p['task']]['profile']['escape']['value'] for p in run.paths(t['key']) if p['kind'] == 'escape']
                                                               if e <= t['uma']['E3_escape_min'] + ESC_WIN_EV][:ESC_MAX]) for t in T['targets']], '② 탈출 홉 — UMA 최저 + 0.05 eV 안 · 많아야 셋')
        blocked, short = copy.deepcopy(res1), copy.deepcopy(res1)
        blocked['ranking']['stage2_blocked_reasons'] = ['G4 재검이 남았다']
        short['ranking']['ranked'] = []
        short['ranking']['stage2'] = []
        other = copy.deepcopy(res1)
        other['ranking']['stage2'] = other['ranking']['stage2'][::-1]
        chk(stops(lambda: mk(q=blocked), '막힌 까닭') and stops(lambda: mk(q=short), '순위에 든 도펀트가 없다') and stops(lambda: mk(q=other), '후보와 다르다'), '② 음성: 막힌 순위 · 빈 순위 · 어긋난 명단이면 멈춤')

        def big(n):
            s = copy.copy(src1)
            s.phases = {k: dict(v, nat=n) if k == T['phases'][-1]['id'] else v for k, v in src1.phases.items()}
            return s
        with const(MAX_VC=len(T['phases']) - 1):
            c1 = stops(mk, '기준상이')
        chk(c1 and stops(lambda: mk(s=big(MAX_NAT + 1)), '사용자 결정') and stops(lambda: pinned_json(S.ROOT, (RAW08[0], '0' * 64), 'gap_collect/e4_gap.json'), '지문과 다르다')
            and stops(lambda: pinned_json(S.ROOT, RAW08, 'none.json'), 'SHA256SUMS 와 다르다'), '② 음성: 기준상이 많거나 크면 · 0 단계 자료의 지문이 다르면 멈춤')

        def alone(edit):
            r2 = P.Run(toy, src1, run.plan, recs=copy.deepcopy(list(run.rec.values())))
            edit(r2)
            return doped(toy, r2, t1['key'], 't1')
        k2 = f"cfg:{t1['key']}:{t1['second']['orbit']}"
        chk('0.3 eV' in alone(lambda r: r.rec[k2].pop('positions_A'))['second']['none'], '② 둘째 배치가 0.30 eV 창 밖이면 (좌표가 없으면) 그렇게 적는다')
        chk(stops(lambda: alone(lambda r: r.rec[far['task']]['neb'].update(converged=False)), 'ok 가 아니거나') and stops(lambda: alone(lambda r: r.rec[far['task']].update(moving=0)), '뛰는 원자가'),
            '② 음성: 수렴 안 한 경로 · 뛰는 원자가 다른 기록이면 멈춤')

        def shove(q):               # 원자 하나를 이웃 자리 쪽으로 옮긴 좌표
            q[0] = [q[0][0] + 1.5] + list(q[0][1:])
        k1 = f"cfg:{t1['key']}:{t1['orbit']}"
        chk(stops(lambda: alone(lambda r: shove(r.rec[k1]['positions_A'])), 'C*: DFT 셀로 옮긴 구조가 자리 검사에서') and stops(lambda: alone(lambda r: shove(r.rec[far['task']]['final']['positions_A'])), '먼 홉의 끝점이 자리 검사에서'),
            '② 음성: C* 나 먼 홉의 끝점에서 원자가 다른 자리로 갔으면 멈춤')

        def many(*vals):            # 탈출 홉이 여럿인 도펀트로 꾸민다
            def f(r):
                old, p0, more = r.paths, next(p for p in r.paths(t1['key']) if p['kind'] == 'escape'), []
                for i_, v_ in enumerate(vals):
                    more.append(dict(p0, task=f'x{i_}', hop_id=f'h{i_}'))
                    r.rec[f'x{i_}'] = copy.deepcopy(r.rec[p0['task']])
                    r.rec[f'x{i_}']['profile']['escape']['value'] = v_
                r.paths = lambda key_, *a_: [p for p in old(key_, *a_) if p['kind'] != 'escape'] + more
            return f
        m1, m2_ = alone(many(0.93, 0.90, 0.96, 0.92, 0.91)), alone(many(0.90, 0.96))
        chk([e['hop_id'] for e in m1['escape']] == ['h1', 'h4', 'h3'] and m1['n_escape'] == 5 and m1['uma']['E3_escape_min'] == 0.90 and [e['hop_id'] for e in m2_['escape']] == ['h0'],
            '② 탈출 홉이 여럿이면 낮은 것부터 · 0.05 eV 안에서만 · 많아야 셋')
        pf = os.path.join(tmp, 'pin', 'x')
        D._write_json(os.path.join(pf, 'a.json'), {'v': 1})
        with open(os.path.join(pf, 'SHA256SUMS'), 'w') as fh:
            fh.write(f"{S._sha256_file(os.path.join(pf, 'a.json'))}  ./a.json\n")
        pin = ('x', S._sha256_file(os.path.join(pf, 'SHA256SUMS')))
        c1 = pinned_json(os.path.join(tmp, 'pin'), pin, 'a.json') == {'v': 1}
        D._write_json(os.path.join(pf, 'a.json'), {'v': 2})
        chk(c1 and stops(lambda: pinned_json(os.path.join(tmp, 'pin'), pin, 'a.json'), 'SHA256SUMS 와 다르다'), '② 음성: 회수 폴더의 파일 하나가 바뀌었으면 멈춤')
        tp = os.path.join(tmp, 'T.json')
        D._write_json(tp, T)
        D._write_json(os.path.join(tmp, 'T2.json'), dict(T, manifest_sha256='0' * 64))
        chk(load_targets(ctx, tp) == T and stops(lambda: load_targets(ctx, os.path.join(tmp, 'T2.json')), '이번 봉인'), '② 대상 파일은 JSON 을 거쳐도 같다 · 음성: 다른 봉인')
        # ③ 계획
        plan, J = make_plan(ctx, T), {j['job']: j for j in jobs_of(T)}
        sha, names = F.canon_sha(plan), [j['job'] for j in jobs_of(T)]
        chk(sha == F.canon_sha(json.loads(json.dumps(plan))) == F.canon_sha(make_plan(ctx, mk())) and not re.search(r'\d\.\d{4,}', json.dumps(plan)) and names[:3] == ['CAL_ZR', 'CAL_CUI', 'T1_CSTAR']
            and plan['pp']['new'] == ['Al', 'F', 'Mg'] and stops(lambda: F.check_expect(plan, '0' * 64), '블록이 박은'), '③ 계획 — 다시 만들어도 · JSON 을 거쳐도 같은 해시 · 견줌 먼저 · 새 원소 셋 · 음성: 다른 해시')
        chk('R1' in J['T1_ESC1']['deps'] and 'R1' in J['T1_FAR']['deps'] and {'T1_CSTAR', 'T1_FAREND'} <= set(J['T1_FAR']['deps']) and J['T1_NSCF']['deps'] == ['T1_SCF'] and J['T1_NSCF']['dir'] == J['T1_SCF']['dir']
            and names.index('B0_7') < names.index('T1_SCF') and names[-1] == 'C2_NSCF', '③ 앞뒤 — 장벽 단일점은 R1 뒤 · 띠틈은 맨 뒤 · nscf 는 SCF 와 같은 폴더')
        pos = (np.asarray(T['targets'][0]['cstar']['positions_A'], float) + 0.01).tolist()
        chk(np.allclose(struct(ctx, T, J['T1_SCF'], {'T1_CSTAR': {'state': 'ok', 'result': {'positions_A': pos}}})['positions_A'], pos) and stops(lambda: struct(ctx, T, J['T1_SCF'], {}), '이완한 C* 의 기록이 없다')
            and all(list(struct(ctx, T, J[f'B0_{i_}'], {})['kpts'] or []) == list(BN.kmesh(np.asarray(T['eos']['prim_cell_A'], float), BN.NEUTRAL_KDENS)) for i_ in range(1, 8)),
            '③ 띠틈은 DFT 로 이완한 구조에서 잰다 · B₀ 일곱 점은 기준 셀의 k 점을 같이 쓴다')
        # ④ PP
        tar = os.path.join(tmp, 'gbrv.tar.gz')
        tsha = _fake_tar(tar, FAKE_Z)
        os.makedirs(os.path.join(tmp, 'pp'))
        got = pp_from_tar(tar, ['Al', 'F'], os.path.join(tmp, 'pp'), tsha)
        t2 = os.path.join(tmp, 'g2.tar.gz')
        s2 = _fake_tar(t2, FAKE_Z, extra=[('al_pbe_v1.uspp.F.UPF', 3.0), ('ga_pbe_v1.4.uspp.F.UPF', None)])
        chk(got['Al']['file'] == 'al_pbe_v1.4.uspp.F.UPF' and BN.zval(os.path.join(tmp, 'pp', got['F']['file'])) == 7.0 and stops(lambda: pp_from_tar(tar, ['Al'], tmp), '지문이 박아 둔 값과')
            and stops(lambda: pp_from_tar(None, ['Al'], tmp), '묶음이 없거나') and stops(lambda: pp_from_tar(tar, ['Sr'], tmp, tsha), '(0 개)') and stops(lambda: pp_from_tar(t2, ['Al'], tmp, s2), '(2 개)')
            and stops(lambda: pp_from_tar(t2, ['Ga'], tmp, s2), 'z_valence'), '④ PP — 원소마다 하나 · 음성: 지문 · 묶음 없음 · 없는 원소 · 두 판 · 전자 수를 못 읽는 파일')
        # ⑤ 실행 폴더
        R = os.path.join(tmp, 'run')
        ini = lambda R_, T_=T, plan_=plan: init_run(ctx, T_, plan_, R_, tar, tsha, quiet)
        chk(ini(R) == 'new' and ini(R) == 'exists' and load_run(ctx, R, sha)[1] == plan and open(os.path.join(R, 'plan.txt')).read().startswith(f'MODE=S2\nJOBS={len(names)}\nJOB_LIST=CAL_ZR CAL_CUI'),
            '⑤ init — 처음 · 다시 붙이면 이어서')
        inp0 = D._read_json(os.path.join(R, 's2_inputs.json'))['jobs']
        chk(len(inp0) == len(names) - 2 * len(T['targets'] + T['controls']) and all(m['nelec'] % 2 == 0 for m in inp0.values()) and len({tuple(inp0[f'B0_{i}']['kpts']) for i in range(1, 8)}) == 1,
            '⑤ 띠틈 말고는 입력을 다 만들어 본다 · 전자 수 짝수 · B₀ 일곱 점의 k 격자가 같다')
        os.makedirs(os.path.join(tmp, 'old'))
        D._write_json(os.path.join(tmp, 'old', 'gap_meta.json'), {})
        with const(MAX_ELEC=20):
            c1 = stops(lambda: ini(os.path.join(tmp, 'r_el')), '전자가')
        odd = _fake_tar(os.path.join(tmp, 'odd.tar.gz'), dict(FAKE_Z, F=8.0))
        c2 = stops(lambda: init_run(ctx, T, plan, os.path.join(tmp, 'r_odd'), os.path.join(tmp, 'odd.tar.gz'), odd, quiet), '입력을 못 만든다')
        chk(stops(lambda: ini(R, plan_=dict(plan, mode='X')), 'plan_sha256') and stops(lambda: ini(os.path.join(tmp, 'old')), '다른 단계') and stops(lambda: load_run(ctx, R, '0' * 64), '블록이 박은')
            and stops(lambda: load_run(ctx, tmp), 'dft-init 먼저') and c1 and c2, '⑤ 음성: 다른 계획 · 다른 단계의 폴더 · 빈 폴더 · 전자가 너무 많은 기준상 · 홀수 전자')
        # ⑥ 처음부터 끝까지 (가짜 출력)
        E, shown, GAP0 = _fake_E(ctx, T), [], T['undoped_gap']['value']

        def drive(R_, modes=None, limit=999, force=None, E_=None, gap=0.05, T_=T, hook=None):
            c, (_, _, meta), md = with_pp(ctx, R_), load_run(ctx, R_, None), modes or {}
            for _ in range(limit):
                nx = next_job(c, T_, meta, R_, shown.append)
                if not nx.get('JOB'):
                    return nx
                if hook:
                    hook(nx)
                j, d = J[nx['JOB']], nx['DIR']
                txt = open(os.path.join(d, nx['INPUT']), encoding='utf-8').read()
                mode = md.get(nx['JOB'], 'conv')
                nodens, mode = mode == 'nodens', 'conv' if mode == 'nodens' else mode
                sv = os.path.join(d, 'tmp', nx['PREFIX'] + '.save')
                os.makedirs(sv, exist_ok=True)
                q = D.parse_scf_in(txt)
                if nx['MODE'] == 'restart':
                    out = D._fake_relax_text(q, e_first_Ry=(E_ or E)[nx['JOB']] / D.RY_EV + RY_LAST, start=2, restart=True)
                else:
                    out = _fake_out(txt, j, c['pseudo_dir'], (E_ or E).get(nx['JOB']), GAP0 + gap, mode, (force or {}).get(nx['JOB'], 0.01))
                with open(os.path.join(sv, G.XML), 'w') as fh:
                    fh.write(f"<{j['kind']}/>\n")
                if j['kind'] == 'scf' and not nodens:
                    with open(os.path.join(sv, G.DENSITY[0]), 'w') as fh:
                        fh.write(f"rho {nx['JOB']}\n")
                with open(os.path.join(d, nx['OUT']), 'w', encoding='utf-8') as fh:
                    fh.write(out)
                code, msg = finalize(c, T_, meta, R_, j, load_jobs(ctx, T_, meta, R_), shown.append)
                if code:
                    return dict(nx, code=code, msg=msg)
            return nx
        order = []
        end = drive(R, hook=lambda nx: order.append(nx['JOB']))
        meta = load_run(ctx, R)[2]
        done = load_jobs(ctx, T, meta, R)
        collect(ctx, T, meta, R, shown.append)
        chk(end == {'JOB': ''} and order == names and all(r['state'] == 'ok' for r in done.values()) and f'계산 끝 (잡 {len(names)}/{len(names)})' in verdict(R), f'⑥ 잡 {len(names)} 개가 차례로 다 돈다 · 회수 · 판정 줄')
        raw = os.path.join(tmp, 'raw')
        export(ctx, R, raw, shown.append)
        Tr, planr, metar = load_run(ctx, raw)
        rd = lambda p=raw, w=tsha: reread(ctx, T, planr, metar, p, w)
        full = read_out(ctx, T, rd())
        chk([r['verdict'] for r in full['targets']] == ['확인'] * 3 and full['R1']['pass'] and full['n_confirmed'] == 3 and all(abs(v) < 1e-6 for r in full['targets'] for v in r['diff'].values())
            and set(full['targets'][0]['diff']) == set(AXES) and abs(full['B0_GPa'] - 40.0) < 0.5 and all(abs(c['dgap_eV'] - 0.05) < 1e-6 for c in full['controls']),
            '⑥ 출력을 다시 읽어 판정 — 넣은 값 (UMA 와 같게 꾸민 DFT) 이 네 축 다 그대로 나온다 · B₀ · 띠틈')
        chk(all(abs(r['dft']['E_eff'] - t['uma']['E_eff']) < 1e-6 for r, t in zip(full['targets'], T['targets'])) and all(any('문턱 안' in n for n in r['notes']) for r in full['targets']),
            '⑥ E_eff = max(탈출, −E2 + 먼 KRA) · 띠틈의 변화 0.05 eV 는 말하지 않는다')
        cz, pz = with_pp(ctx, R), os.path.join(R, 'jobs', 'pseudo')
        oz = _fake_out(render(cz, T, J['CAL_ZR'], {}, pz)[0], J['CAL_ZR'], pz, E['CAL_ZR'], None)
        jz = lambda t_: judge_sp(cz, struct(cz, T, J['CAL_ZR'], {}), [('scf.out', t_)])
        chk(jz(oz)[1] == 'ok' and jz('\n'.join(x for x in oz.split('\n') if 'convergence has been achieved' not in x))[1:3] == ('failed', '수렴 줄이 없다'), '⑥ 음성: 에너지는 있어도 수렴 줄이 없는 단일점은 안 쓴다')
        txts = shown + [verdict(R)] + read_lines(full)
        chk(txts and not any(re.search(r'\d\.\d', re.sub(r'DFT GPU \d+\.\d+ h', '', s)) for s in txts), '⑥ 화면에 나간 줄에 에너지 · 장벽 · 띠틈 수가 없다')
        # ⑦ 판정 규칙 — 기록의 값을 바꿔 가며
        base = json.loads(json.dumps(done))

        def rule(edit=None, T_=T):
            d_ = copy.deepcopy(base)
            if edit:
                edit(d_)
            return read_out(ctx, T_, d_)

        def add(job, dv, key='energy_eV'):
            def f(d_):
                r_ = d_[job]['result']
                if key == 'final':
                    r_['energy']['value'] += dv
                    if 'first_scf_eV' in r_:
                        r_['first_scf_eV'] += dv
                else:
                    r_[key] += dv
            return f

        def both(*fs):
            return lambda d_: [f(d_) for f in fs]

        def whole(tag, dv):         # 도펀트 하나의 모든 셀을 같이 옮긴다 → E1 만 바뀐다
            g_ = tag.upper() + '_'
            return both(*[add(n, dv, 'final' if J[n]['kind'] == 'relax' else 'energy_eV') for n in names if n.startswith(g_) and J[n]['kind'] in ('relax', 'sp')])
        one = lambda r_, i=0: r_['targets'][i]
        a, b = one(rule(whole('t1', 0.14))), one(rule(whole('t1', 0.16)))
        chk(a['verdict'] == '확인' and b['verdict'] == '어긋남' and b['off'] == ['E1_raw'] and one(rule(whole('t1', -0.16)))['off'] == ['E1_raw'], '⑦ R3 — E1 은 0.15 eV/묶음 밖이면 어긋남 (안이면 확인 · 부호 상관없이)')
        lo = both(add('T1_REL', 0.12, 'final'), add('T1_FAREND', 0.12, 'final'), add('T1_FAR', 0.12)) if 'T1_REL' in base else None
        b = one(rule(lo))
        chk(b['off'] == ['E2'] and b['verdict'] == '어긋남' and one(rule(both(*[add(n, 0.08, k) for n, k in (('T1_REL', 'final'), ('T1_FAREND', 'final'), ('T1_FAR', 'energy_eV'))])))['verdict'] == '확인',
            '⑦ R3 — E2 는 0.10 eV 밖이면 어긋남')
        T2 = copy.deepcopy(T)
        T2['targets'][0]['uma']['E2'] = 0.03
        flip = lambda dv: both(*[add(n, T['targets'][0]['uma']['E2'] - dv, k) for n, k in (('T1_REL', 'final'), ('T1_FAREND', 'final'), ('T1_FAR', 'energy_eV'))])      # DFT 의 E2 를 dv 로
        chk(one(rule(flip(-0.06), T2))['off'] == ['E2'] and one(rule(flip(-0.04), T2))['off'] == [] and one(rule(flip(0.06), T2))['off'] == [], '⑦ R3 — E2 의 부호는 |DFT| ≥ 0.05 일 때만 본다')
        chk(one(rule(add('T1_ESC1', 0.11)))['off'] == ['E3_escape_min'] and one(rule(add('T1_ESC1', 0.09)))['off'] == [] and one(rule(add('T1_FAR', -0.11)))['off'] == ['E3_far_KRA'], '⑦ R3 — 탈출 · 먼 홉은 0.10 eV')
        f2 = one(rule(lambda d_: d_['T1_FAR']['result'].update(max_force_eV_A=0.26)))
        chk(f2['verdict'] == '확인 못 함' and any('먼 홉' in w and 'R2' in w for w in f2['why']) and 'E3_far_KRA' not in f2['dft'] and 'E_eff' not in f2['dft'] and 'E2' in f2['dft']
            and one(rule(lambda d_: d_['T1_FAR']['result'].update(max_force_eV_A=0.25)))['verdict'] == '확인', '⑦ R2 — 남은 힘 0.25 eV/Å 까지 · 넘으면 그 장벽을 안 쓴다 (나머지 축은 적는다)')
        e3 = one(rule(lambda d_: d_['T1_ESC1']['result'].update(max_force_eV_A=0.3)))
        chk(e3['verdict'] == '확인 못 함' and any('탈출 홉 1' in w for w in e3['why']) and 'E3_escape_min' not in e3['dft'], '⑦ R2 — 탈출 홉에도 같은 규칙')
        T6 = copy.deepcopy(T)
        T6['targets'][0]['escape'].append(dict(T6['targets'][0]['escape'][0], hop_id='x'))
        two = lambda dv: one(rule(lambda d_: (d_.update(T1_ESC2=copy.deepcopy(d_['T1_ESC1'])), add('T1_ESC2', dv)(d_)), T6))['dft']['E3_escape_min'] - one(full)['dft']['E3_escape_min']
        chk(abs(two(0.05)) < 1e-9 and abs(two(-0.07) + 0.07) < 1e-9, '⑦ 탈출 장벽은 여러 홉 가운데 가장 낮은 것')
        h1 = one(rule(both(whole('t1', 0.16), lambda d_: d_['T1_FAR']['result'].update(max_force_eV_A=0.3))))
        chk(h1['verdict'] == '확인 못 함' and h1['off'] == ['E1_raw'], '⑦ R5 — 못 센 것이 있으면 다른 축이 어긋나도 확인 못 함 (어긋난 축은 적는다)')
        r4 = one(rule(add('T1_SECOND', -0.09)))
        chk(r4['verdict'] == '확인 못 함' and any('가장 낮은 배치가 바뀐다' in w for w in r4['why']) and 'E_eff' not in r4['dft'] and one(rule(add('T1_SECOND', -0.07)))['verdict'] == '확인',
            '⑦ R4 — 둘째 배치가 0.05 eV 넘게 낮으면 보류 (견줌은 이완의 첫 SCF 와)')
        T3 = copy.deepcopy(T)
        T3['targets'][0]['second'] = {'none': '둘째가 창 밖이다'}
        chk(any(n.startswith('R4: 둘째가 창 밖') for n in one(rule(lambda d_: d_.pop('T1_SECOND'), T3))['notes']) and one(rule(lambda d_: d_.pop('T1_SECOND')))['verdict'] == '확인 못 함', '⑦ R4 — 셀 둘째가 없으면 그렇게 적고 · 계산이 빠졌으면 확인 못 함')
        bad = lambda job, st='failed': (lambda d_: d_[job].update(state=st))
        g1 = one(rule(bad('T1_CSTAR')))
        chk(g1['verdict'] == '확인 못 함' and g1['dft'] == {} and all(one(rule(bad(n)))['verdict'] == '확인 못 함' for n in ('T1_REL', 'T1_FAREND', 'T1_FAR', 'T1_ESC1', 'T1_SECOND')), '⑦ R5 — 어느 계산이든 실패하면 확인 못 함 (확인이라고 하지 않는다)')
        vcj = next(n for n in names if n.startswith('VC_') and any(p['keys'] == [t1['key']] and n.endswith(re.sub('[^a-z0-9]', '_', p['id'].lower())) for p in T['phases']))
        g2, g3 = one(rule(bad(vcj))), one(rule(bad('B0_3')))
        chk(any('기준상' in w for w in g2['why']) and 'E1_raw' not in g2['dft'] and 'E2' in g2['dft'] and any('B₀' in w for w in g3['why']) and 'E1_raw' in g3['dft'] and 'tier' not in g3['dft'], '⑦ R5 — 기준상이 없으면 E1 없음 · B₀ 가 없으면 층 없음')
        c1 = rule(add('CAL_ZR', 0.06))
        chk(c1['R1']['pass'] is False and c1['R1']['failed'] == ['Zr'] and all(r['verdict'] == '확인 못 함' and 'E3_far_KRA' not in r['dft'] for r in c1['targets']) and rule(add('CAL_ZR', 0.04))['R1']['pass']
            and rule(add('CAL_CUI', -0.06))['R1']['failed'] == ['CuI'] and rule(lambda d_: d_.pop('CAL_ZR'))['R1']['pass'] is False and rule(bad('CAL_CUI'))['R1']['failed'] == ['CuI'],
            '⑦ R1 — 두 홉이 다 0.05 eV 안이어야 장벽을 쓴다 (기록이 없어도 못 지난다)')
        u = [t['uma']['E_eff'] for t in T['targets']]
        T4 = copy.deepcopy(T)
        for i, (t, v) in enumerate(zip(T4['targets'], (0.40, 0.44, 0.60))):
            t['uma']['E_eff'] = v
        eff = lambda *v: [{'key': t['key'], 'dft': {} if x is None else {'E_eff': x}} for t, x in zip(T4['targets'], v)]
        o = lambda *v: order_rule(eff(*v), T4)
        chk(o(0.4, 0.5, 0.6)['say'] == '순서가 유지된다' and o(0.4, 0.5, 0.6)['pairs'] == 2 and o(0.7, 0.4, 0.6)['say'] == '순서가 뒤집힌 쌍이 있다' and o(0.64, 0.4, 0.6)['say'] == '순서가 유지된다'
            and o(None, 0.7, 0.6)['flips'] == [[T4['targets'][1]['key'], T4['targets'][2]['key']]] and o(None, None, 0.6)['say'].startswith('말하지 않는다') and o(0.4, 0.9, None)['say'].startswith('순서를 말하지 못한다')
            and o(0.4, 0.44, 0.6)['dft_groups'] == [[T4['targets'][0]['key'], T4['targets'][1]['key']], [T4['targets'][2]['key']]] and o(None, 0.4, 0.6)['left_out'] == [T4['targets'][0]['key']],
            '⑦ R6 — UMA 에서 0.05 eV 넘게 갈린 쌍만 · 0.05 eV 넘게 뒤집혀야 뒤집힘 · 셀 수 없는 도펀트는 빼고 적는다')
        T5 = copy.deepcopy(T)
        T5['targets'][0]['uma']['tier'] = 3 if T['targets'][0]['uma']['tier'] != 3 else 1
        chk(any(n.startswith('R7') for n in one(rule(None, T5))['notes']) and not any(n.startswith('R7') for n in one(full)['notes']), '⑦ R7 — 층이 다르면 DFT 의 층을 쓴다고 적는다')
        gp = lambda v_: (lambda d_: d_['T1_NSCF']['gap'].update(value=GAP0 + v_))
        nt = lambda f_: next(n for n in one(rule(f_))['notes'] if n.startswith('R8'))
        chk('넓어진다' in nt(gp(0.10)) and '문턱 안' in nt(gp(0.09)) and '방향은 +U' in nt(gp(-0.2)) and '좁' not in nt(gp(-0.2)) and '못 읽었다' in nt(bad('T1_NSCF')) and one(rule(bad('T1_NSCF')))['verdict'] == '확인',
            '⑦ R8 — 0.10 eV 부터 방향을 말한다 · 좁아졌다고는 쓰지 않는다 · 띠틈은 판정에 안 든다')
        # ⑧ 끊김 · 실패 · 멈춤
        R2 = os.path.join(tmp, 'run2')
        ini(R2)
        nx = drive(R2, {'CAL_CUI': 'crash'})
        chk(nx.get('code') == 3 and nx['JOB'] == 'CAL_CUI' and '끝 표시 없이' in nx['msg'], '⑧ 크래시는 3 — 기록하지 않는다')
        nx = drive(R2, {'T1_CSTAR': 'stop'})
        m2 = load_run(ctx, R2)[2]
        chk(nx.get('code') == 4 and nx['JOB'] == 'T1_CSTAR' and len(load_jobs(ctx, T, m2, R2)['CAL_CUI']['segments']) == 2, '⑧ 끊긴 단일점은 처음부터 (조각은 남긴다) · 이완이 깨끗이 멈추면 4')
        got = []
        nx = drive(R2, limit=1, hook=got.append)
        rec = load_jobs(ctx, T, m2, R2)['T1_CSTAR']
        chk(got[0]['MODE'] == 'restart' and got[0]['INPUT'] == 'relax_restart.in' and rec['state'] == 'ok' and len(rec['segments']) == 2 and abs(rec['result']['first_scf_eV'] - rec['result']['energy']['value'] - RY_LAST * D.RY_EV) < 1e-6,
            '⑧ 다시 붙이면 이완은 이어서 돈다 — 첫 SCF 는 첫 조각의 것 (R4 의 견줌)')
        nx = drive(R2, {'T1_SECOND': 'oom'})
        chk(nx.get('code') == 3 and '메모리' in nx['msg'] and '되풀이하지 않는다' in drive(R2).get('STOP_WHY', ''), '⑧ 음성: 메모리 오류로 끝난 잡은 다시 안 돌리고 멈춘다')
        os.unlink(os.path.join(R2, 'jobs', 't1_second', 'scf.out'))
        nx = drive(R2, {'T1_REL': 'bfgs_failed'}, limit=2)
        nx = drive(R2, limit=3)
        jb = load_jobs(ctx, T, m2, R2)
        chk(jb['T1_REL']['state'] == 'failed' and jb['T1_FAREND']['state'] == 'ok' and jb['T1_ESC1']['state'] == 'ok' and jb['T1_FAR']['state'] == 'skipped' and 'T1_REL' in jb['T1_FAR']['reason'],
            '⑧ 이완이 실패하면 거기 기댄 단일점만 건너뛰고 나머지는 돈다')
        end = drive(R2, {'T2_SCF': 'nodens'})
        jb = load_jobs(ctx, T, m2, R2)
        chk(end == {'JOB': ''} and jb['T2_SCF']['state'] == 'failed' and '밀도 파일을 남기지' in jb['T2_SCF']['reason'] and jb['T2_NSCF']['state'] == 'skipped' and '건너뜀 2' in verdict(R2), '⑧ SCF 가 밀도를 안 남기면 nscf 는 건너뛴다')
        r_ = read_out(ctx, T, jb)
        chk([x['verdict'] for x in r_['targets']] == ['확인 못 함', '확인', '확인'], '⑧ 못 돈 계산이 있는 도펀트만 확인 못 함')
        R3 = os.path.join(tmp, 'run3')
        ini(R3)
        nx = drive(R3, E_=dict(E, CAL_ZR=E['CAL_ZR'] + 0.06))
        chk('R1' in nx.get('STOP_WHY', '') and 'Zr' in nx['STOP_WHY'] and sorted(load_jobs(ctx, T, load_run(ctx, R3)[2], R3)) == ['CAL_CUI', 'CAL_ZR'],
            '⑧ R1 을 못 지나면 견줌 둘만 돌고 멈춘다')
        R4 = os.path.join(tmp, 'run4')
        ini(R4)
        nx = drive(R4, force={'T1_ESC1': 0.4, 'T2_FAR': 0.4})
        jb = load_jobs(ctx, T, load_run(ctx, R4)[2], R4)
        chk('R2' in nx.get('STOP_WHY', '') and 't1, t2' in nx['STOP_WHY'] and 'T2_FAR' in jb and 'T3_CSTAR' not in jb and abs(jb['T1_ESC1']['result']['max_force_eV_A'] - 0.4) < 1e-3, '⑧ R2 에 둘이 걸리면 멈춘다 (하나로는 안 멈춘다)')
        R6, keep_n = os.path.join(tmp, 'run6'), D.QE_RELAX_NSTEP
        ini(R6)
        try:
            nx = drive(R6, {'T1_CSTAR': 'stop'})
            D.QE_RELAX_NSTEP = 1
            nx = next_job(with_pp(ctx, R6), T, load_run(ctx, R6)[2], R6, shown.append)
        finally:
            D.QE_RELAX_NSTEP = keep_n
        drive(R6, limit=1)
        jb = load_jobs(ctx, T, load_run(ctx, R6)[2], R6)
        chk(jb['T1_CSTAR']['state'] == 'failed' and '이어 돌기 합' in jb['T1_CSTAR']['reason'] and jb['T1_SECOND']['state'] == 'skipped' and nx['JOB'] == 'T2_CSTAR', '⑧ 이완의 걸음 수는 이어 돌기 합으로 센다 — 다 쓰면 미수렴으로 적고 그 도펀트의 나머지를 건너뛴다')
        R5 = os.path.join(tmp, 'run5')
        ini(R5)
        with open(os.path.join(R5, 'jobs', 'cal_zr.x'), 'w'):
            pass
        drive(R5, limit=1)
        d5 = os.path.join(R5, 'jobs', 'cal_cui')
        os.makedirs(d5, exist_ok=True)
        with open(os.path.join(d5, 'scf.in'), 'w') as fh:
            fh.write('&CONTROL\n/\n')
        c1 = stops(lambda: drive(R5), '만든 글과 다르다')
        shutil.rmtree(d5)
        pj = os.path.join(R5, 's2_inputs.json')
        w = D._read_json(pj)
        w['jobs']['CAL_CUI']['input_sha256'] = '0' * 64
        D._write_json(pj, w)
        c2 = stops(lambda: drive(R5), '적은 지문과 다르다')
        pp = os.path.join(R5, 'jobs', 'pseudo', 'al_pbe_v1.4.uspp.F.UPF')
        with open(pp, 'a') as fh:
            fh.write(' ')
        c3 = stops(lambda: with_pp(ctx, R5), '다르다')
        D.append_jsonl(os.path.join(R5, 'jobs.jsonl'), F._jsonl(os.path.join(R5, 'jobs.jsonl'))[0])
        c4 = stops(lambda: load_jobs(ctx, T, load_run(ctx, R5)[2], R5), '두 번이다')
        pt = os.path.join(R5, 's2_targets.json')
        w = D._read_json(pt)
        w['targets'][0]['uma']['E2'] += 1.0
        D._write_json(pt, w)
        c5 = stops(lambda: load_run(ctx, R5), 'init 때와 다르다')
        chk(c1 and c2 and c3 and c4 and c5 and stops(lambda: collect(ctx, T, meta, os.path.join(tmp, 'none'), quiet), '기록이 없는 잡'), '⑧ 음성: 바뀐 입력 · 입력 지문 · PP · 두 번 적힌 기록 · 바뀐 대상 파일 · 안 돈 잡이면 멈춤')
        # ⑨ 단일점 출력 판독의 음성
        c = with_pp(ctx, R)
        s_ = struct(ctx, T, J['T1_FAR'], {})
        tx = render(c, T, J['T1_FAR'], {}, c['pseudo_dir'])[0]
        sp = lambda mode: judge_sp(ctx, s_, [('scf.out', _fake_out(tx, J['T1_FAR'], c['pseudo_dir'], E['T1_FAR'], 0.0, mode))])
        for mode, want, needle in (('nogpu', (0, 'failed'), 'GPU 줄 없음'), ('version', (0, 'failed'), '봉인'), ('noconv', (0, 'failed'), '미수렴'), ('moved', (0, 'failed'), '좌표가 입력과'), ('cell', (0, 'failed'), '셀이 입력과'),
                                   ('twobang', (0, 'failed'), '에너지 줄 2'), ('dropforce', (0, 'failed'), '힘 줄'), ('rename', (0, 'failed'), '원자 목록'), ('crash', (3, 'failed'), '끝 표시 없이'), ('oom', (3, 'failed'), '메모리'),
                                   ('error', (3, 'failed'), 'QE 오류'), ('stop', (4, 'failed'), '깨끗이 멈춤')):
            r_ = sp(mode)
            chk(r_[:2] == want and needle in r_[2], f'⑨ 음성: 단일점 {mode} → {want[0]} {want[1]}')
        g_ = judge_sp(ctx, s_, [('scf.out.seg1', _fake_out(tx, J['T1_FAR'], c['pseudo_dir'], 0.0, 0.0, 'nogpu')), ('scf.out', _fake_out(tx, J['T1_FAR'], c['pseudo_dir'], E['T1_FAR'], 0.0))])
        ra = judge_relax(ctx, T, struct(ctx, T, J['T1_CSTAR'], {}), [('relax.out', _fake_out(render(c, T, J['T1_CSTAR'], {}, c['pseudo_dir'])[0], J['T1_CSTAR'], '', E['T1_CSTAR'], 0.0, 'nogpu_run'))], tmp)
        chk(g_[1] == 'failed' and 'seg1' in g_[2] and ra[1] == 'failed' and 'GPU 줄 없음' in ra[3], '⑨ 음성: 앞 조각이 CPU 로 돌았으면 failed · 이완도 같다')
        # ⑩ 회수 묶음의 음성

        def broken(edit, needle, resum=True, w=tsha):
            r2 = os.path.join(tmp, 'raw_bad')
            shutil.rmtree(r2, ignore_errors=True)
            shutil.copytree(raw, r2)
            edit(r2)
            if resum:
                D.resum(r2)
            return stops(lambda: rd(r2, w), needle)

        def gz_edit(p, a_, b_):
            t_ = gzip.open(p, 'rt', encoding='utf-8').read()
            assert a_ in t_
            with open(p, 'wb') as fh:
                fh.write(D._gz_bytes(t_.replace(a_, b_, 1).encode('utf-8')))

        def jl_edit(r2, job, fn):
            p = os.path.join(r2, 'jobs.jsonl')
            rs = F._jsonl(p)
            for r in rs:
                if r['job'] == job:
                    fn(r)
            os.unlink(p)
            for r in rs:
                D.append_jsonl(p, r)
        chk(broken(lambda r2: open(os.path.join(r2, 'plan.txt'), 'a').write('x'), 'SHA256SUMS 와 다르다', resum=False)
            and broken(lambda r2: gz_edit(os.path.join(r2, 'jobs', 't1_far', 'scf.out.gz'), 'JOB DONE', 'JOB  DONE'), '읽은 출력이 아니다')
            and broken(lambda r2: jl_edit(r2, 'T1_FAR', lambda r: r['result'].update(energy_eV=1.0)), '올라온 기록과 다르다')
            and broken(lambda r2: jl_edit(r2, 'T1_NSCF', lambda r: r['gap'].update(value=9.0)), '올라온 기록과 다르다')
            and broken(lambda r2: jl_edit(r2, 'T1_FAR', lambda r: r.update(input_sha256='0' * 64)), '입력이 여기서 만든 글과')
            and broken(lambda r2: open(os.path.join(r2, 'jobs', 't1_far', 'scf.in'), 'a').write('\n'), '입력이 여기서 만든 글과')
            and broken(lambda r2: gz_edit(os.path.join(r2, 'pseudo_new', 'al_pbe_v1.4.uspp.F.UPF.gz'), 'x', 'y'), '다르다') and broken(quiet, 'GBRV 묶음이 박아 둔 것이 아니다', w=None),
            '⑩ 음성: 묶음 지문 · 고친 출력 · 고친 기록 (값 · 띠틈 · 입력) · 고친 입력 · 고친 PP · 다른 PP 묶음을 알아챈다')
        ex = lambda: export(ctx, R, raw, quiet)
        raw2 = os.path.join(tmp, 'raw2')
        export(ctx, R2, raw2, quiet)
        part = reread(ctx, T, *load_run(ctx, raw2)[1:], raw2, tsha)
        raw6 = os.path.join(tmp, 'raw6')
        export(ctx, R6, raw6, quiet)
        chk(reread(ctx, T, *load_run(ctx, raw6)[1:], raw6, tsha)['T1_CSTAR']['state'] == 'failed' and part['T2_SCF']['state'] == 'failed', '⑩ 걸음을 다 쓴 이완 · 밀도 파일이 없던 SCF 의 기록도 그대로 읽는다')
        chk(stops(ex, '덮어쓰지') and part['T1_FAR']['state'] == 'skipped' and [x['verdict'] for x in read_out(ctx, T, part)['targets']] == ['확인 못 함', '확인', '확인'], '⑩ 있는 자리에 덮어쓰지 않는다 · 조각이 여럿인 런과 건너뛴 잡도 다시 읽는다')
        # ⑪ 명령줄
        real = {k: globals()[k] for k in ('ledger_ok', 'reread')}

        def cli(*a_):
            with contextlib.redirect_stdout(io.StringIO()) as b_:
                rc_ = main([a_[0], '--expect-seal', seal] + list(a_[1:]))
            return rc_, b_.getvalue()
        keep_load = D.load_context
        try:
            D.load_context = lambda s: ctx
            c1 = cli('dft-plan', '--targets', tp)
            globals()['ledger_ok'] = lambda root=None: (True, None)
            globals()['reread'] = lambda *a_: real['reread'](*a_, tsha)
            c2, c3 = cli('dft-plan', '--targets', tp, '--expect-plan', sha), cli('dft-plan', '--targets', tp, '--expect-plan', '0' * 64)
            c4 = cli('read', '--targets', tp, '--raw', raw, '--out', os.path.join(tmp, 'v.json'))
            c5, c6 = cli('dft-check', '--run', R, '--job', 'T9_X'), cli('dft-check', '--run', R, '--job', 'T1_FAR')
            c7, c8 = cli('status', '--run', R, '--write-verdict'), cli('dft-next', '--run', R)
            D._write_json(os.path.join(tmp, 'T6.json'), dict(T, redo_at_444=['E2', 'x']))
            c9 = cli('read', '--targets', os.path.join(tmp, 'T6.json'), '--raw', raw, '--out', os.path.join(tmp, 'v2.json'))
        finally:
            globals().update(real)
            D.load_context = keep_load
        v = D._read_json(os.path.join(tmp, 'v.json'))
        chk(c1[0] == 2 and '비준' in c1[1] and c2[0] == 0 and f'PLAN_SHA={sha}' in c2[1] and c3[0] == 2 and c4[0] == 0 and v['schema'] == SCHEMA['read'] and [r['verdict'] for r in v['targets']] == ['확인'] * 3
            and not re.search(r'\d\.\d', c4[1].replace(os.path.join(tmp, 'v.json'), '')) and c5[0] == 2 and c6[0] == 0 and '이미 기록됨' in c6[1] and c7[0] == 0 and os.path.isfile(os.path.join(R, 'verdict.txt'))
            and c8 == (0, 'JOB=\n') and c9[0] == 2, '⑪ 명령줄 — 비준 전에는 시작하지 않는다 · 계획 해시 · 판독 파일 (화면에 수 없음) · 모르는 잡 · 다른 대상 파일이면 멈춤')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'selftest: {res[1]}/{res[0]} · {time.monotonic() - t_start:.0f} s')
    return 0 if res[0] == res[1] else 1


if __name__ == '__main__':
    sys.exit(main())
