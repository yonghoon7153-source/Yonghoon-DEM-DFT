#!/usr/bin/env python3
"""Li₂S 양극 도핑 0 단계 — S0-6 · S0-7 구동기 (kgy): G0 에 아직 없는 값만 잰다.
  S0-6 (UMA)  역방향 힘 (DFT 가 이완한 구조 여섯 = 역할 여덟) + E1 기준상 이완 (봉인 MP 껍질 전부 · 셀 + 이온) → 껍질 LP → 이긴 상.
  S0-7 (DFT)  이긴 상만 vc-relax (GPU pw.x · ≤ 6 잡 · DFT Li₂S 는 10-09 것을 쓴다).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json §2 E1 · §4 G0 · G3 ·
 봉인 매니페스트 db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json · 블록 노트 kb/projects/li2s_stage0_s067_kgy_blocks_2026_12_23.md)

  python3 tools/doping/li2s_stage0_refs.py --selftest
  python3 tools/doping/li2s_stage0_refs.py check       --expect-seal <봉인> [--qe-out F] [--uma-load] [--write-sw F]      (li2s_stage0_run.py 의 check 그대로)
  python3 tools/doping/li2s_stage0_refs.py dft-plan    --expect-seal <봉인> [--expect-plan H]                              (검사 · CPU · 몇 초)
  python3 tools/doping/li2s_stage0_refs.py dft-init    --expect-seal <봉인> --run R [--expect-plan H]
  python3 tools/doping/li2s_stage0_refs.py uma         --expect-seal <봉인> --run R --shard i/n                            [GPU · UMA]
  python3 tools/doping/li2s_stage0_refs.py pick        --expect-seal <봉인> --run R                                        (껍질 LP · 이긴 상 · QE 입력)
  python3 tools/doping/li2s_stage0_refs.py dft-next | dft-check --job J | dft-cost | dft-collect | status | export --out D   (러너가 부른다)
  python3 tools/doping/li2s_stage0_refs.py g0          --expect-seal <봉인> --raw <회수 폴더> [--out F]                    (회수 뒤 · 저장소에서 · 판정)
  python3 tools/doping/li2s_stage0_refs.py g0          --expect-seal <봉인> --structure                                    (계산 전 · 묶음 꼴만 · 값 안 봄)

하는 일 (정한 것은 카드 · 봉인 · 결정 원장 · 블록 노트 '결과 전 기준' — 여기서 새로 정하지 않는다):
  · 원자료 넷 (S0 · S0-4 · S0-5 · MP 껍질) 은 SHA256SUMS 의 sha256 을 이 파일에 박아 두고 읽는 파일마다 다시 센다.
  · UMA 기준상 = 봉인 껍질의 상 전부 (원소 계 셋) · MP 구조에서 시작 · FIRE fmax 0.05 · 1500 걸음 · 셀 필터 (li2s_screen.uma_relax).
  · Li₂S 의 UMA 값은 봉인 host.uma 프리미티브 (도핑 셀과 같은 격자 — α ≈ 25 라 1 meV/화학식이 묶음당 25 meV 가 된다).
  · 껍질 LP = tools/cascade/dissolution_energy.py shell_lp (꼭짓점 전수) · 화학식마다 가장 낮은 상만 넣는다 (최솟값은 그대로) · scipy linprog 로 한 번 더.
  · 미수렴 상은 '본 것 중 낮은 에너지 − 20 meV/원자' 로 LP 를 다시 풀어 이긴 상이 그대로면 적고 넘어가고, 바뀌면 멈춘다.
  · 부피 규칙 (VOL_GUARD · 결정 D-2026-12-24-li2s-stage0-volume-guard): UMA 이완 뒤 부피가 MP 부피의 1/1.5–1.5 배 밖이면 MP 구조를 잃은 상으로 보고 LP 에서 뺀다
    (미수렴 상도 · 뺀 상은 이름과 부피 비로 남긴다 · 반형석 Li₂S 가 그러면 빼지 않고 멈춘다). ⚠ '결과 전 기준' 이 아니다 — 12-24 첫 고르기에서 이긴 상의 이름을 본 뒤,
    DFT vc-relax 를 하나도 돌리기 전에 정했다 (사슬끼리 멀어진 요오드 I__mp-639751 이 이겨서 멈췄다). g0 도 같은 규칙으로 다시 고른다.
  · vc-relax 입력 = build_neb_inputs.neutral_cell_inputs 'relax' 글에서 calculation 한 줄을 바꾸고 &CELL 을 붙인 것 (숫자의 두 번째 사본을 안 둔다) ·
    후보 상 전부의 입력을 미리 렌더해 계획 해시에 넣는다 (결과를 보고 입력을 바꾸지 못한다).

⛔ 이 도구가 못 하는 것
  · 에너지 값을 화면에 찍지 않는다 — 값은 기록 파일에만 있다 (이긴 상 이름은 찍는다).
  · 기준상이 진짜 바닥상태인지 모른다 — MP 껍질 (창 0.10 eV/atom + 관측 최저) 안에서만 찾는다 · DFT 는 UMA 가 고른 상만 계산하므로
    G0 ⑤ 는 '고정한 분해 반응에 대한 방법 간 일치' 까지만 말한다 (카드 12-11 문구).
  · UMA 이완이 MP 구조를 지켰는지는 부피 비로만 본다 (부피 규칙) — 부피가 비슷한 채 다른 구조로 바뀐 것은 못 잡고, 뺀 상의 에너지가 정말 틀렸는지도 모른다.
  · 끊긴 vc-relax 를 이어 돌리지 않는다 — 처음부터 다시 돈다 (작은 셀이라 짧다).
  · pw.x 를 돌리지 않고 GPU 가 비었는지 보지 않는다 (러너 run_li2s_stage0_kgy.sh MODE=S06 의 몫).
  · selftest 는 장난감 계산기 · 가짜 QE 출력 위에서 돈다 — 실제 UMA · QE 수치 · 시간 · 메모리는 못 본다.
"""
from __future__ import annotations

import argparse
import copy
import glob
import hashlib
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
import warnings
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import li2s_stage0_run as D  # noqa: E402
import li2s_screen as S  # noqa: E402
import build_neb_inputs as BN  # noqa: E402
import dissolution_energy as DE  # noqa: E402

warnings.filterwarnings('ignore', message='logm result may be inaccurate')   # 셀 필터의 행렬 로그 (오차 ~1e-13) — 로그를 덮지 않게
Stop = D.Stop
TOOL_SHA16 = hashlib.sha256(open(os.path.abspath(__file__), 'rb').read()).hexdigest()[:16]

# ---------------------------------------------------------------- 박아 둔 원자료 (경로 · SHA256SUMS 의 sha256)
SRC = {
    'S0': ('db/raw/li2s_cathode_doping_stage0_2026_12_16/kgy_s0', 'c0017f8d23001b7bdf20ab984f72d256a325bae444caacf7c47433382b458dfa'),
    'S04': ('db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s04', 'bf2619c5aefa4bc6cbf4da2da54ae6be59b8bc457a2194d4200d0878d6e0bcaf'),
    'S05': ('db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05', '696d351db8179af3f27b91138d08219c856de568107f11ff132cb901c3a35d1c'),
    'MP': ('db/raw/li2s_cathode_doping_stage0_2026_12_15/gabia', '16b56cc306abaff58a6ffe347a2f1a112600b3894c57a00f00e358b185a495f9'),
}
LI2S_DFT = ('db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out',
            '0bcb294b19b23c240c1b1a881277cee52d50d843493ac92b0b20388a1ff1f18e')   # DFT Li₂S = 10-09 vc-relax 의 마지막 SCF (카드 §4 G3)
LI2S_ID, LI2S = 'mp-1153', 'Li2S'
RAW_STOPPED = 'db/raw/li2s_cathode_doping_stage0_2026_12_23/kgy_s067'      # 12-24 고르기에서 멈춘 회수 폴더 (부피 규칙의 계기 · 시험이 되짚는다)

# ---------------------------------------------------------------- 결과 전 기준 (블록 노트와 같은 수)
KEYS = ('Se', 'CuI', 'Zr8c', 'Zr4b')                       # E1 을 재는 도핑 셀 넷 (카드 §4 G0 ⑤)
CHEMSYS = {'Se': 'Li-S-Se', 'CuI': 'Cu-I-Li-S', 'Zr8c': 'Li-S-Zr', 'Zr4b': 'Li-S-Zr'}
LI2S_TOL_EV = 0.001                                        # Li₂S 기준 대조 (eV/화학식)
FAIL_MARGIN_EV_ATOM = 0.020                                # 미수렴 상의 아래 한계 = 본 것 중 낮은 값 − 이만큼 (eV/원자)
NEAR_TIE_EV = 0.020                                        # 이 안의 다른 분해는 '거의 같은 분해' 로 기록 (eV/묶음)
LP_TOL_EV = 1e-6                                           # 꼭짓점 전수 ↔ linprog
MAX_WINNERS, MAX_NAT, MAX_NELEC = 6, 81, 400               # 이긴 상 (Li₂S 빼고) 수 · 원자 · 전자 — 넘으면 멈춤 (사용자 결정)
# 부피 규칙만 결과 전 기준이 아니다 — UMA 로 이긴 상의 이름을 본 뒤 · DFT 를 돌리기 전에 정했다 (원장에서 비준돼 있어야 kgy 줄이 시작한다 · 계획 해시 밖이라 pick.json 에 적는다)
VOL_GUARD = {'decision': 'D-2026-12-24-li2s-stage0-volume-guard', 'limits': (1 / 1.5, 1.5)}   # UMA 이완 뒤 부피 ÷ MP 부피의 아래 · 위 끝 (끝은 안쪽)
P_FINAL_KBAR = 5.0                                         # vc-relax 끝 SCF 의 |P| 상한
TS_FLAG_EV = 0.010                                         # 번짐 항 −TS 가 묶음당 이만큼 넘으면 표지
FINAL_MARK = 'Final scf calculation at the relaxed structure.'

SCHEMA = {'plan': 'li2s_s06_plan/v1', 'meta': 'li2s_s06_run/v1', 'uma': 'li2s_s06_uma/v1', 'pick': 'li2s_s06_pick/v1',
          'job': 'li2s_s07_job/v1', 'out': 'li2s_s067_collect/v1'}
REVERSE = (('E4_Se', 'E4_Se', None), ('E4_CuI', 'E4_CuI', None), ('E4_Zr8c', 'E4_Zr8c', None), ('E4_Zr4b', 'E4_Zr4b', None),
           ('NEB_Zr_initial', 'Zr', 'initial'), ('NEB_Zr_final', 'Zr', 'final'),
           ('NEB_CuI_initial', 'CuI', 'initial'), ('NEB_CuI_final', 'CuI', 'final'))
assert tuple(r for r, _, _ in REVERSE) == S.G0_REVERSE_ROLES


def canon_sha(obj):
    return hashlib.sha256(S._canon_json(obj)).hexdigest()


# ---------------------------------------------------------------- 원자료 읽기 (지문 → 파일마다 다시 셈)
class Sources:
    def __init__(self, ctx, root=None, src=None, li2s=None):
        self.ctx, self.root = ctx, root or S.ROOT
        self.src, self.li2s = dict(src or SRC), li2s or LI2S_DFT
        self.sums = {}
        for key, (rel, pin) in self.src.items():
            p = os.path.join(self.root, rel, 'SHA256SUMS')
            if not os.path.isfile(p):
                raise Stop(f'{rel}/SHA256SUMS 가 없다 — 원자료 폴더가 없다')
            if S._sha256_file(p) != pin:
                raise Stop(f'{rel}/SHA256SUMS 지문이 박아 둔 값과 다르다 — 다른 원자료라 쓰지 않는다')
            m = {}
            for ln in open(p, encoding='utf-8'):
                h, q = ln.rstrip('\n').split('  ', 1)
                m[q[2:] if q.startswith('./') else q] = h
            self.sums[key] = m
        self._load()

    def path(self, key, rel):
        p = os.path.join(self.root, self.src[key][0], rel)
        h = self.sums[key].get(rel)
        if h is None or not os.path.isfile(p) or S._sha256_file(p) != h:
            raise Stop(f'{self.src[key][0]}/{rel} 가 SHA256SUMS 와 다르다 (또는 없다)')
        return p

    def json(self, key, rel):
        d = D._read_json(self.path(key, rel))
        if d.get('manifest_sha256') not in (None, self.ctx['seal']):
            raise Stop(f'{rel}: 다른 봉인의 원자료다')
        return d

    def _load(self):
        ctx = self.ctx
        self.doped, self.forward = {}, self.json('S0', 'collect/g0_forward_rows.json')
        for role in [k + '_cstar' for k in KEYS] + ['undoped']:
            r = self.json('S0', f'picks/forward/{role}.json')
            e = (r.get('uma') or {}).get('energy') or {}
            if r.get('role') != role or D.composition(r['symbols']) != S.G0_ROLE_COMPOSITION[role] or not S.is_ok(e) or e.get('unit') != 'eV/cell':
                raise Stop(f'{role}: S0 앞방향 행의 역할 · 조성 · UMA 에너지가 기대와 다르다')
            self.doped[role] = e
        und = (self.json('S0', 'collect/qe_collect.json').get('roles') or {}).get('undoped') or {}
        self.undoped_dft_eV = D._fin(und.get('energy_eV'))
        self.e4 = self.json('S04', 'dft_collect/e4.json')['rows']
        self.e3 = self.json('S05', 'dft_collect/e3_dft.json')['paths']
        self.reverse = self._reverse()
        self.phases = self._phases()
        self.li2s_dft = self._li2s_dft()

    def _reverse(self):
        """역방향 역할 여덟 → 구조 (DFT 가 이완한 좌표) · DFT 힘 · 자리표. NEB 시작 끝점은 E4 와 같은 계산이라 자리표를 거기서 가져온다."""
        by_gh, out = {}, {}
        for role, r in self.e4.items():
            if r.get('state') != 'ok' or r.get('flags'):
                raise Stop(f"{role}: S0-4 상태 {r.get('state')} · 표지 {r.get('flags')} — ok 만 쓴다")
            by_gh[r['geometry_hash']] = r
        for role, src, end in REVERSE:
            if end is None:
                r = dict(self.e4[src])
            else:
                p = self.e3[src]
                if p.get('state') != 'ok' or p.get('flags'):
                    raise Stop(f"{src} 경로: S0-5 상태 {p.get('state')} · 표지 {p.get('flags')} — ok 만 쓴다")
                r = dict(p[end], cell_A=p['cell_A'], a_conv_A=p['a_conv_A'], symbols=p['symbols'], local_mode=p['local_mode'])
                base = by_gh.get(r['geometry_hash']) if end == 'initial' else None
                if end == 'initial':
                    if base is None:
                        raise Stop(f'{role}: 시작 끝점이 S0-4 E4 이완 구조가 아니다')
                    r.update({k: base[k] for k in ('smap', 'dopant_sites', 'vacancy_sites', 'local_idx', 'orbit_id')})
            if D.composition(r['symbols']) != S.G0_ROLE_COMPOSITION[role]:
                raise Stop(f'{role}: 조성이 G0 역할과 다르다')
            if D.geometry_hash(r['cell_A'], r['symbols'], r['positions_A']) != r['geometry_hash']:
                raise Stop(f'{role}: geometry_hash 가 좌표 · 원소 · 셀과 맞지 않는다')
            if np.asarray(r['F_dft'], float).shape != (len(r['symbols']), 3) or r.get('local_mode') != self.ctx['local_mode']:
                raise Stop(f'{role}: DFT 힘 · local 규칙이 기대와 다르다')
            out[role] = {k: r[k] for k in ('geometry_hash', 'cell_A', 'a_conv_A', 'symbols', 'positions_A', 'F_dft', 'smap', 'dopant_sites',
                                           'vacancy_sites', 'local_idx', 'local_mode', 'orbit_id')}
        return out

    def _phases(self):
        """봉인 껍질 (원소 계 셋) 의 상 전부 → {mp-id: 화학식 · 원자 수 · 파일}. 명단은 봉인 매니페스트와 같아야 한다."""
        from ase.io import read
        shell = self.json('MP', 'mp/manifest_shell.json')
        snap = self.ctx['m']['mp_snapshot']
        if S._sha256_file(self.path('MP', 'mp/manifest_shell.json')) != snap['manifest_shell_sha256']:
            raise Stop('MP 껍질 목록이 봉인 매니페스트가 묶은 것과 다르다')
        out = {}
        for cs in sorted(set(CHEMSYS.values())):
            sel = shell['chemsys'][cs]['selected']
            if sorted(x['material_id'] for x in sel) != sorted(snap['entries'][cs]['selected']):
                raise Stop(f'{cs}: 껍질 명단이 봉인 매니페스트와 다르다')
            for x in sel:
                pid = x['material_id']
                if pid in out:
                    out[pid]['chemsys'].append(cs)
                    continue
                counts = S._mp_strict_formula_counts(x['formula_pretty'])
                if not counts or math.gcd(*counts.values()) != 1:
                    raise Stop(f"{pid}: 화학식 {x['formula_pretty']!r} 를 못 센다 (또는 줄인 꼴이 아니다)")
                rel = x['xyz_file']
                at = read(self.path('MP', rel), format='extxyz')
                comp, per = D.composition(at.get_chemical_symbols()), sum(counts.values())
                n = len(at) // per
                if len(at) != n * per or comp != {e: c * n for e, c in counts.items()}:
                    raise Stop(f'{pid}: 구조의 조성이 화학식의 정수 배가 아니다')
                out[pid] = {'id': pid, 'formula': x['formula_pretty'], 'name': f"{x['formula_pretty']}__{pid}", 'counts': counts, 'nat': len(at),
                            'n_fu': n, 'file': rel, 'file_sha256': self.sums['MP'][rel], 'chemsys': [cs]}
        if out.get(LI2S_ID, {}).get('formula') != LI2S:
            raise Stop(f'껍질에 {LI2S} {LI2S_ID} 가 없다')
        return out

    def atoms_of(self, pid):
        from ase.io import read
        at = read(self.path('MP', self.phases[pid]['file']), format='extxyz')
        at.calc, at.info = None, {'material_id': pid}
        return at

    def _li2s_dft(self):
        """DFT Li₂S (10-09 vc-relax · 마지막 SCF) — 무도핑 81 원자 DFT 단일점 (S0-2) 의 화학식당 값과 LI2S_TOL_EV 안이어야 한다."""
        rel, pin = self.li2s
        p = os.path.join(self.root, rel)
        if not os.path.isfile(p) or S._sha256_file(p) != pin:
            raise Stop(f'{rel} 의 sha256 이 박아 둔 값과 다르다 (또는 없다)')
        q = parse_vcrelax(open(p, encoding='utf-8', errors='replace').read())
        e = D._fin(q['final_energy_Ry'])
        if classify_vc(q) != 'conv' or q['version'] != self.ctx['sw']['qe'] or D.composition(q['symbols']) != {'Li': 2, 'S': 1} or e is None:
            raise Stop('10-09 DFT Li₂S 출력이 수렴한 vc-relax (Li₂S 하나) 로 안 읽힌다')
        v = abs(float(np.linalg.det(np.asarray(q['final_cell_A'], float))))
        if abs(v - float(self.ctx['m']['host']['dft']['V_prim_A3'])) > 1e-3:
            raise Stop('10-09 DFT Li₂S 부피가 봉인 host.dft 와 다르다')
        n = S.G0_ROLE_COMPOSITION['undoped']['S']
        if self.undoped_dft_eV is None or abs(self.undoped_dft_eV / n - e * D.RY_EV) > LI2S_TOL_EV:
            raise Stop(f'DFT Li₂S (10-09 프리미티브) 와 S0-2 무도핑 셀의 화학식당 에너지가 {1000 * LI2S_TOL_EV:g} meV 넘게 다르다 — 사용자 결정')
        return {'energy_eV_fu': e * D.RY_EV, 'source': rel, 'sha256': pin}


def host_prim(ctx):
    """봉인 host.uma 프리미티브 Li₂S (반형석 · Li ¼ · ¾ · S 0)."""
    from ase import Atoms
    return Atoms('Li2S', cell=np.asarray(ctx['m']['host']['uma']['prim_cell_A'], float), pbc=True,
                 scaled_positions=[[0.25] * 3, [0.75] * 3, [0.0] * 3])


# ---------------------------------------------------------------- vc-relax 입력 · 출력
CALC_LINE, IONS_BLOCK = "    calculation     = 'relax'", "&IONS\n    ion_dynamics    = 'bfgs'\n/"


def job_names(pid):
    t = re.sub('[^a-z0-9]', '_', pid.lower())
    return {'job': 'VC_' + t, 'dir': t, 'prefix': 'vc_' + t}


def render_vc(ctx, at, prefix, pdir=None):
    """vc-relax 입력 글 — neutral_cell_inputs 'relax' 의 글에서 calculation 한 줄 + &CELL 만 다르다 (그 밖이 다르면 ValueError)."""
    comp = D.composition(at.get_chemical_symbols())
    with tempfile.TemporaryDirectory(prefix='li2s_s07_') as td:
        meta = BN.neutral_cell_inputs(td, prefix, at, dict(ctx['pool']), pdir or ctx['pseudo_dir'], 'relax', target_formula=dict(comp),
                                      orbit_id=prefix, manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo')
        txt = open(meta['path'], encoding='utf-8').read()
    if txt.count(CALC_LINE) != 1 or txt.count(IONS_BLOCK) != 1:
        raise ValueError('이완 입력 꼴이 달라졌다 (calculation · &IONS) — vc-relax 로 못 바꾼다')
    out = txt.replace(CALC_LINE, "    calculation     = 'vc-relax'").replace(IONS_BLOCK, IONS_BLOCK + "\n&CELL\n    cell_dofree     = 'all'\n/")
    return out, {'nelec': meta['nelec'], 'kpts': list(meta['kpts'])}


def parse_vcrelax(text):
    """pw.x vc-relax 출력 (마지막 실행) → 머리 (시작 셀 · 좌표) · BFGS · 마지막 좌표 블록 · 끝 SCF (이완한 셀에서 다시 푼 것)."""
    seg = BN._last_pwscf_segment(text)
    i = seg.find(FINAL_MARK)
    head, tail = (seg, '') if i < 0 else (seg[:i], seg[i:])
    p, q = D.parse_qe_relax(head), D.parse_qe_relax(tail)
    r = {k: p[k] for k in ('version', 'gpu', 'header_done', 'n_k', 'nat', 'ram', 'axes_A', 'symbols', 'positions_A', 'conv', 'bfgs_steps',
                           'final_block', 'exhaust', 'bfgs_failed')}
    r.update(job_done='JOB DONE' in seg, stopped=p['stopped'] or q['stopped'], error=q['error'] or p['error'], oom=p['oom'] or q['oom'],
             scf_noconv='convergence NOT achieved' in seg, final_scf=i >= 0, final_bangs=len(q['bang_Ry']),
             final_energy_Ry=q['bang_Ry'][-1] if q['bang_Ry'] else None, final_P_kbar=q['P_kbar'], final_axes_A=q['axes_A'],
             final_gpu=q['gpu'] if i >= 0 else None, final_scf_conv='convergence has been achieved in' in tail, final_cell_A=None, final_positions_A=None)
    ts = re.findall(r'smearing contrib\. \(-TS\)\s+=\s+([-\d.]+)\s+Ry', tail)
    r['final_minus_TS_Ry'] = float(ts[-1]) if ts else None
    mm = re.search(r'PWSCF\s+:(.*?)CPU(.*?)WALL', seg)
    r['wall_s'] = D._qe_time(mm.group(2)) if mm else None
    b = re.search(r'Begin final coordinates(.*?)End final coordinates', head, re.S)
    if b:
        L = b.group(1).splitlines()
        try:
            c = next(k for k, ln in enumerate(L) if ln.strip() == 'CELL_PARAMETERS (angstrom)')
            a = next(k for k, ln in enumerate(L) if ln.strip() == 'ATOMIC_POSITIONS (angstrom)')
            r['final_cell_A'] = [[float(x) for x in L[c + 1 + k].split()] for k in range(3)]
            rows = [ln.split() for ln in L[a + 1:] if ln.strip()]
            r['final_symbols'] = [t[0] for t in rows]
            r['final_positions_A'] = [[float(x) for x in t[1:4]] for t in rows]
        except (StopIteration, ValueError, IndexError):
            r['final_cell_A'] = r['final_positions_A'] = None
    return r


def classify_vc(p):
    """→ conv (이완 + 끝 SCF 까지) · stopped · exhaust · bfgs_failed · scf_noconv (failed 로 적는다) · oom · error · none (멈춤)."""
    if p['conv'] and p['final_block'] and p['final_scf'] and p['final_scf_conv'] and p['job_done'] and not p['scf_noconv']:
        return 'conv'
    for k in ('stopped', 'exhaust', 'bfgs_failed', 'scf_noconv', 'oom'):
        if p[k]:
            return k
    return 'error' if p['error'] else 'none'


VC_FAIL = {'exhaust': 'BFGS 걸음을 다 썼다 (미수렴)', 'bfgs_failed': 'BFGS 실패', 'scf_noconv': 'SCF 미수렴'}


# ---------------------------------------------------------------- 계획
def make_plan(ctx, src):
    """UMA 과제 · 상마다 vc-relax 입력 지문 · 기준 → 계획 (실수는 안 넣는다 — 기계마다 끝자리가 달라질 수 있다). 해시 하나로 묶는다."""
    revs = {}
    for role, r in src.reverse.items():
        revs.setdefault(r['geometry_hash'], []).append(role)
    tasks = [{'task': 'rev:' + gh[:12], 'kind': 'reverse', 'geometry_hash': gh, 'roles': roles, 'nat': len(src.reverse[roles[0]]['symbols'])}
             for gh, roles in revs.items()]
    if len({t['task'] for t in tasks}) != len(tasks):
        raise Stop('역방향 구조의 과제 이름이 겹친다')
    tasks.append({'task': 'host:' + LI2S, 'kind': 'host', 'nat': 3})
    ph = sorted(src.phases.values(), key=lambda p: (-p['nat'], p['id']))
    tasks += [{'task': 'phase:' + p['id'], 'kind': 'phase', 'nat': p['nat'], 'formula': p['formula'], 'n_fu': p['n_fu'],
               'file_sha256': p['file_sha256']} for p in ph]
    dft = {}
    for p in ph:
        if p['formula'] == LI2S:
            dft[p['id']] = {'why': 'DFT Li₂S 는 10-09 것을 쓴다'}
            continue
        try:
            txt, info = render_vc(ctx, src.atoms_of(p['id']), job_names(p['id'])['prefix'])
        except ValueError as e:
            dft[p['id']] = {'why': str(e)[:160]}
            continue
        big = [f"원자 {p['nat']} > {MAX_NAT}"] * (p['nat'] > MAX_NAT) + [f"전자 {info['nelec']} > {MAX_NELEC}"] * (info['nelec'] > MAX_NELEC)
        dft[p['id']] = dict(info, input_sha256=D._sha_txt(txt), **({'why': ' · '.join(big)} if big else {}))
    return {'schema': SCHEMA['plan'], 'mode': 'S06', 'manifest_sha256': ctx['seal'],
            'sources': {k: list(v) for k, v in src.src.items()}, 'li2s_dft': {'source': src.li2s[0], 'sha256': src.li2s[1]},
            'uma': {'fmax_eV_A': str(ctx['fmax']), 'steps': ctx['steps'], 'cell_filter': 'FrechetCellFilter (상) · 역방향 · 호스트는 단일점'},
            'tasks': tasks, 'targets': {k: S.G0_ROLE_COMPOSITION[k + '_cstar'] for k in KEYS}, 'chemsys': CHEMSYS,
            'phases_of': {cs: sorted(p['id'] for p in ph if cs in p['chemsys']) for cs in sorted(set(CHEMSYS.values()))}, 'dft_inputs': dft,
            'rules': {k: str(v) for k, v in (('LI2S_TOL_EV', LI2S_TOL_EV), ('FAIL_MARGIN_EV_ATOM', FAIL_MARGIN_EV_ATOM), ('NEAR_TIE_EV', NEAR_TIE_EV),
                                             ('MAX_WINNERS', MAX_WINNERS), ('MAX_NAT', MAX_NAT), ('MAX_NELEC', MAX_NELEC),
                                             ('P_FINAL_KBAR', P_FINAL_KBAR), ('TS_FLAG_EV', TS_FLAG_EV))}}


def plan_line(plan):
    k = [t['kind'] for t in plan['tasks']]
    n_in = sum('input_sha256' in v and 'why' not in v for v in plan['dft_inputs'].values())
    return (f"S0-6 UMA {len(k)} 과제 — 역방향 구조 {k.count('reverse')} (역할 {sum(len(t.get('roles', [])) for t in plan['tasks'])}) · Li₂S 1 · "
            f"기준상 {k.count('phase')} (원자 {sum(t['nat'] for t in plan['tasks'] if t['kind'] == 'phase')}) · 껍질 LP {len(plan['targets'])} · "
            f"S0-7 이긴 상만 vc-relax ≤ {MAX_WINNERS} (입력을 미리 만든 상 {n_in}) · 계획 {canon_sha(plan)[:12]}…")


def check_expect(plan, want):
    if want and canon_sha(plan) != want:
        raise Stop(f'계획 해시 {canon_sha(plan)[:12]}… ≠ 블록이 박은 {want[:12]}… — 다른 계획이라 돌리지 않는다')


# ---------------------------------------------------------------- 실행 폴더
def heal_tail(R, log=print):
    """끊길 때 반쯤 쓰인 마지막 줄 (줄바꿈 없음 · JSON 아님) 만 떼어 <파일>.torn 에 남긴다 — 그 앞 기록은 그대로 (러너가 시작할 때 · 잠금 안)."""
    for p in sorted(glob.glob(os.path.join(R, 'uma', '*.jsonl'))) + [os.path.join(R, 'jobs.jsonl')]:
        if not os.path.exists(p):
            continue
        raw = open(p, 'rb').read()
        if not raw or raw.endswith(b'\n'):
            continue
        k = raw.rfind(b'\n') + 1
        with open(p + '.torn', 'ab') as fh:
            fh.write(raw[k:] + b'\n')
        with open(p, 'r+b') as fh:
            fh.truncate(k)
        log(f'  {os.path.basename(p)}: 반쯤 쓰인 마지막 줄을 떼었다 (.torn 에 남김) — 그 과제는 다시 돈다')


def init_run(ctx, plan, R, log=print):
    for fn in ('run_meta.json', 'neb_meta.json', 'dft_meta.json'):
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{D._rel(R)} 는 다른 단계의 실행 폴더다 ({fn}) — 섞지 않는다')
    want = {'schema': SCHEMA['meta'], 'mode': 'S06', 'manifest_sha256': ctx['seal'], 'plan_sha256': canon_sha(plan)}
    mp = os.path.join(R, 'refs_meta.json')
    if os.path.exists(mp):
        old = D._read_json(mp)
        bad = [k for k in want if old.get(k) != want[k]]
        if bad:
            raise Stop(f"{D._rel(R)} 의 {' · '.join(bad)} 가 이번 것과 다르다 — 섞지 않는다")
        heal_tail(R, log)
        return 'exists'
    os.makedirs(os.path.join(R, 'uma'), exist_ok=True)
    D.stage_pseudo(ctx, os.path.join(R, 'jobs', 'pseudo'))
    D._write_json(os.path.join(R, 'refs_plan.json'), plan)
    kinds = [t['kind'] for t in plan['tasks']]
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE=S06\nTASKS={len(kinds)}\nN_REV={kinds.count('reverse')}\nN_PHASE={kinds.count('phase')}\n")
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


def load_run(ctx, R, expect=None):
    mp, pp = os.path.join(R, 'refs_meta.json'), os.path.join(R, 'refs_plan.json')
    if not os.path.exists(mp) or not os.path.exists(pp):
        raise Stop(f'{D._rel(R)} 에 refs_meta · refs_plan 이 없다 — dft-init 먼저 (러너가 한다)')
    meta, plan = D._read_json(mp), D._read_json(pp)
    if meta.get('schema') != SCHEMA['meta'] or meta.get('manifest_sha256') != ctx['seal'] or canon_sha(plan) != meta.get('plan_sha256'):
        raise Stop(f'{D._rel(R)}: 봉인 · 계획이 init 때와 다르다')
    check_expect(plan, expect)
    return meta, plan


def _jsonl(path, live=False):
    """줄마다 JSON. live = 다른 조각이 지금 쓰는 중일 수 있는 파일 — 줄바꿈 없는 마지막 줄은 아직 없는 것으로 본다."""
    txt, out = open(path, encoding='utf-8').read(), []
    if live and not txt.endswith('\n'):
        txt = txt[:txt.rfind('\n') + 1]
    for i, ln in enumerate(txt.splitlines(), 1):
        try:
            out.append(json.loads(ln))
        except ValueError:
            raise Stop(f'{os.path.basename(path)} {i} 번째 줄이 JSON 이 아니다 — 러너를 다시 붙이면 마지막 줄만 고친다')
    return out


def load_uma(ctx, meta, plan, R, live=False):
    """UMA 기록 전부 → {과제: 기록}. 봉인 · 계획 · 과제 이름을 보고, 같은 과제가 두 번이면 Stop."""
    known, out = {t['task']: t for t in plan['tasks']}, {}
    for p in sorted(glob.glob(os.path.join(R, 'uma', '*.jsonl'))):
        for r in _jsonl(p, live):
            t = r.get('task')
            if r.get('schema') != SCHEMA['uma'] or r.get('manifest_sha256') != ctx['seal'] or r.get('plan_sha256') != meta['plan_sha256'] \
                    or t not in known or r.get('kind') != known[t]['kind'] or (r.get('energy') or {}).get('status') != r.get('state'):
                raise Stop(f'{os.path.basename(p)}: 기록 {t!r} 이 이번 봉인 · 계획의 것이 아니다')
            if t in out:
                raise Stop(f'{t} 기록이 두 번 있다 — 섞지 않는다 (사용자 결정)')
            out[t] = r
    return out


# ---------------------------------------------------------------- UMA
def _is_oom(e):
    return type(e).__name__ == 'OutOfMemoryError' or 'out of memory' in str(e).lower()


def _sp(at, calc):
    at.calc = calc
    e, F = float(at.get_potential_energy()), np.asarray(at.get_forces(), float)
    if not math.isfinite(e) or F.shape != (len(at), 3) or not np.isfinite(F).all():
        raise Stop('UMA 단일점이 유한하지 않다')
    return e, F


def do_task(ctx, src, meta, t, calc, shard):
    """과제 하나 → 기록. 역방향 · 호스트 = 단일점 · 상 = 셀 + 이온 이완 (미수렴이면 state failed · 시작 · 마지막 에너지를 남긴다)."""
    rec = {'schema': SCHEMA['uma'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'task': t['task'], 'kind': t['kind']}
    t0 = time.monotonic()
    if t['kind'] == 'reverse':
        g = src.reverse[t['roles'][0]]
        e, F = _sp(D._atoms(g['symbols'], g['positions_A'], g['cell_A']), calc)
        rec.update(roles=t['roles'], geometry_hash=t['geometry_hash'], energy=S.ok(e, 'eV/cell'), F_uma=np.round(F, 6).tolist(), unit_forces='eV/Å')
    elif t['kind'] == 'host':
        e, F = _sp(host_prim(ctx), calc)
        rec.update(formula=LI2S, n_fu=1, energy=S.ok(e, 'eV/cell'), fmax=float(np.linalg.norm(F, axis=1).max()))
    else:
        pid = t['task'].split(':', 1)[1]
        at = src.atoms_of(pid)
        v0 = float(at.get_volume())
        e0, _ = _sp(at, calc)
        rr = S.uma_relax(at, calc, fmax=ctx['fmax'], steps=ctx['steps'], cell_filter=True)
        rec.update(material_id=pid, formula=t['formula'], n_fu=t['n_fu'], nat=t['nat'], energy=D._clean_tv(rr['energy']), start_eV=e0,
                   n_steps=rr['n_steps'], fmax_final=D._fin(rr['fmax_final']), P_GPa=D._fin(rr.get('P_GPa')), volume_ratio=float(at.get_volume()) / v0,
                   symbols=at.get_chemical_symbols(), cell_A=np.round(at.cell.array, 6).tolist(), positions_A=np.round(at.positions, 6).tolist())
    rec.update(state=rec['energy']['status'], wall_s=round(time.monotonic() - t0, 3), shard=shard, tool=TOOL_SHA16,
               finished=datetime.now().isoformat(timespec='seconds'))
    return rec


def run_uma(ctx, src, meta, plan, R, calc, i, n, log=print):
    """조각 i/n — 기록이 없는 과제만. 메모리 부족은 적지 않고 다음 과제로 간다 → (한 것 · 메모리 부족)."""
    have = load_uma(ctx, meta, plan, R, live=True)
    todo = [t for k, t in enumerate(plan['tasks']) if k % n == i and t['task'] not in have]
    own, cur, oom, done = os.path.join(R, 'uma', f'tasks.s{i}of{n}.jsonl'), os.path.join(R, 'uma', f'cur_s{i}.txt'), [], 0
    for k, t in enumerate(todo, 1):
        with open(cur + '.tmp', 'w', encoding='utf-8') as fh:
            fh.write(f"TASK={t['task']}\nWHAT={t.get('formula') or ' '.join(t.get('roles', [])) or LI2S}\nNAT={t['nat']}\nK={k}\nN={len(todo)}\nSTART={int(time.time())}\n")
        os.replace(cur + '.tmp', cur)
        try:
            rec = do_task(ctx, src, meta, t, calc, f'{i}/{n}')
        except Stop:
            raise
        except Exception as e:   # 메모리 부족만 넘어간다 — 다른 오류는 그대로 올려 멈춘다
            if not _is_oom(e):
                raise
            oom.append(t['task'])
            log(f"[{i}/{n}] {k}/{len(todo)} {t['task']} 메모리 부족 — 적지 않고 넘어감 (한 조각으로 다시)")
            try:
                import torch
                torch.cuda.empty_cache()
            except Exception:   # torch 가 없는 시험 환경
                pass
            continue
        D.append_jsonl(own, rec)
        done += 1
        log(f"[{i}/{n}] {k}/{len(todo)} {t['task']} {t.get('formula') or ''} {rec['state']}"
            + (f" 걸음 {rec['n_steps']} fmax {D._f3(rec['fmax_final'])} 부피비 {rec['volume_ratio']:.3f}" if t['kind'] == 'phase' else '')
            + f" {rec['wall_s']:.1f} s")
    if os.path.exists(cur):
        os.unlink(cur)
    return done, oom


# ---------------------------------------------------------------- 껍질 LP · 이긴 상
def _lowest(phases):
    """화학식마다 가장 낮은 상 하나 (LP 최솟값은 그대로 · 같은 화학식의 높은 상은 이길 수 없다)."""
    best = {}
    for p in sorted(phases, key=lambda p: (p['energy'], p['name'])):
        best.setdefault(p['formula'], p)
    return sorted(best.values(), key=lambda p: p['name'])


def solve_lp(target, phases, tie_eV=1e-6):
    """껍질 LP (꼭짓점 전수) + scipy linprog 로 최솟값 대조 — 다르면 Stop."""
    from scipy.optimize import linprog
    lp = DE.shell_lp(target, phases, tie_eV=tie_eV)
    use = [p for p in phases if all(e in target for e in p['counts'])]
    els = sorted(target)
    res = linprog([p['energy'] for p in use], A_eq=[[p['counts'].get(e, 0) for p in use] for e in els], b_eq=[target[e] for e in els],
                  bounds=[(0, None)] * len(use), method='highs')
    if res.status != 0 or abs(res.fun - lp['E_min_eV']) > LP_TOL_EV:
        raise Stop(f'껍질 LP 두 풀이가 다르다 (linprog 상태 {res.status}) — 이긴 상을 정하지 않는다')
    return lp


def _names(dec):
    return sorted(w['name'] for w in dec)


def volume_dropped(recs):
    """부피 규칙이 LP 에서 빼는 상 → {id: 부피 비} (미수렴 상도). 반형석 Li₂S 가 벗어나면 빼지 않고 Stop."""
    lo, hi = VOL_GUARD['limits']
    out = {r['material_id']: r['volume_ratio'] for r in recs.values() if r['kind'] == 'phase' and not lo <= r['volume_ratio'] <= hi}
    if LI2S_ID in out:
        raise Stop(f'반형석 Li₂S ({LI2S_ID}) 의 부피 비 {out[LI2S_ID]:.2f} 가 부피 규칙 {lo:.2f}–{hi:.2f} 밖이다 — 호스트는 빼지 않고 멈춘다 (사용자 결정)')
    return out


def lp_phases(src, plan, recs, lower=False):
    """원소 계마다 LP 에 넣을 상 (eV/화학식) — 부피 규칙이 뺀 상은 안 넣는다. lower=True 면 미수렴 상을 아래 한계 (본 것 중 낮은 값 − 20 meV/원자) 로 넣는다."""
    host, gone = recs['host:' + LI2S]['energy']['value'], volume_dropped(recs)
    out = {}
    for cs, ids in plan['phases_of'].items():
        ph = []
        for pid in ids:
            p, r = src.phases[pid], recs['phase:' + pid]
            if pid == LI2S_ID:
                ph.append({'name': LI2S + '__host_uma', 'formula': LI2S, 'counts': p['counts'], 'energy': host, 'material_id': pid})
                continue
            if pid in gone:
                continue
            if r['state'] == 'ok':
                e = r['energy']['value'] / p['n_fu']
            elif lower:
                seen = [x for x in (r['start_eV'], r['energy'].get('last_eV')) if D._fin(x) is not None]
                e = min(seen) / p['n_fu'] - FAIL_MARGIN_EV_ATOM * sum(p['counts'].values())
            else:
                continue
            ph.append({'name': p['name'], 'formula': p['formula'], 'counts': p['counts'], 'energy': e, 'material_id': pid})
        out[cs] = _lowest(ph)
    return out


def make_pick(ctx, src, meta, plan, recs):
    """기록 → 껍질 LP 셋 · 이긴 상 · 잡 목록. 기준 (모듈 머리) 을 하나라도 어기면 Stop (사용자 결정)."""
    left = [t['task'] for t in plan['tasks'] if t['task'] not in recs]
    if left:
        raise Stop(f"UMA 기록 {len(left)} 개가 아직 없다 ({', '.join(left[:3])} …) — 고르기를 안 한다")
    host = recs['host:' + LI2S]['energy']['value']
    n = S.G0_ROLE_COMPOSITION['undoped']['S']
    if abs(src.doped['undoped']['value'] / n - host) > LI2S_TOL_EV:
        raise Stop(f'UMA Li₂S 프리미티브와 S0-1 무도핑 셀의 화학식당 에너지가 {1000 * LI2S_TOL_EV:g} meV 넘게 다르다 — 사용자 결정')
    failed = sorted(t for t, r in recs.items() if r['kind'] == 'phase' and r['state'] != 'ok')
    r0 = recs['phase:' + LI2S_ID]
    if r0['state'] == 'ok' and r0['energy']['value'] / src.phases[LI2S_ID]['n_fu'] < host - LI2S_TOL_EV:
        raise Stop(f'MP 에서 시작한 {LI2S_ID} 가 봉인 host.uma 보다 {1000 * LI2S_TOL_EV:g} meV/화학식 넘게 낮다 — host.uma 가 UMA 최소가 아니다 (사용자 결정)')
    ph, lo = lp_phases(src, plan, recs), lp_phases(src, plan, recs, lower=True) if failed else None
    lps, win = {}, {}
    for key, target in plan['targets'].items():
        cs = plan['chemsys'][key]
        for tag, group in (('', ph), ('아래 한계 ', lo)):
            if group is None:
                continue
            li = [p for p in group[cs] if p['formula'] == LI2S]
            if [p['material_id'] for p in li] != [LI2S_ID]:
                raise Stop(f"{cs}: {tag}다른 Li₂S 상 ({li[0]['name'] if li else '없음'}) 이 반형석보다 낮다 — 호스트가 달라져 멈춘다 (사용자 결정)")
        lp = solve_lp(target, ph[cs])
        names = _names(lp['winner'])
        if lo is not None and _names(solve_lp(target, lo[cs])['winner']) != names:
            raise Stop(f"{key}: 미수렴 상 ({', '.join(failed[:4])}) 을 아래 한계로 넣으면 이긴 상이 바뀐다 — 사용자 결정")
        near = [_names(d) for d in DE.shell_lp(target, ph[cs], tie_eV=NEAR_TIE_EV)['ties']]
        e1 = S.e1_record(src.doped[key + '_cstar'], dict(target), ph[cs], 1)
        if _names(e1['decomposition']) != names:
            raise Stop(f'{key}: E1 식의 분해가 LP 와 다르다')
        lps[key] = {'chemsys': cs, 'target': dict(target), 'winner': lp['winner'], 'near_ties': [x for x in near if x != names],
                    'E_min_eV': lp['E_min_eV'], 'n_vertices': lp['n_vertices'], 'E1_raw_uma': e1['E1_raw'], 'n_formulas': len(ph[cs])}
        for w in lp['winner']:
            if w['material_id'] != LI2S_ID:
                a = win.setdefault(w['material_id'], {'alpha_max': 0.0, 'keys': []})
                a['alpha_max'] = max(a['alpha_max'], w['alpha'])
                a['keys'].append(key)
    if len(win) > MAX_WINNERS:
        raise Stop(f'이긴 상이 {len(win)} 개 (> {MAX_WINNERS}) — 카드 상한을 넘어 멈춘다 (사용자 결정)')
    jobs = []
    for pid in sorted(win, key=lambda q: (src.phases[q]['nat'], q)):
        inp, p = plan['dft_inputs'][pid], src.phases[pid]
        if 'why' in inp:
            raise Stop(f"이긴 상 {p['name']} 은 vc-relax 입력을 안 만든다 ({inp['why']}) — 사용자 결정")
        jobs.append(dict(job_names(pid), kind='vcrelax', bin='pw', input='vcrelax.in', out='vcrelax.out', material_id=pid, name=p['name'],
                         formula=p['formula'], n_fu=p['n_fu'], nat=p['nat'], nelec=inp['nelec'], kpts=inp['kpts'], input_sha256=inp['input_sha256'],
                         alpha_max=win[pid]['alpha_max'], used_by=win[pid]['keys']))
    gone = volume_dropped(recs)
    return {'schema': SCHEMA['pick'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'tool': TOOL_SHA16,
            'uma_records_sha256': canon_sha([recs[t] for t in sorted(recs)]), 'failed_phases': failed,
            'volume_guard': {'decision': VOL_GUARD['decision'], 'limits': list(VOL_GUARD['limits']),
                             'dropped': [{'name': src.phases[i]['name'], 'material_id': i, 'volume_ratio': gone[i]} for i in sorted(gone)]},
            'lp': lps, 'jobs': jobs}


def _pick_names(pk):
    """기계가 달라도 같아야 하는 것 — UMA 기록 지문 · 이긴 상 · 뺀 상 · 미수렴 상 · 잡 입력 지문 (소수 끝자리는 안 본다)."""
    return (pk['uma_records_sha256'], {k: _names(v['winner']) for k, v in pk['lp'].items()}, _names(pk['volume_guard']['dropped']),
            pk['failed_phases'], [(j['job'], j['input_sha256']) for j in pk['jobs']])


def write_pick(ctx, src, meta, plan, R, log=print):
    recs = load_uma(ctx, meta, plan, R)
    pk = make_pick(ctx, src, meta, plan, recs)
    pp = os.path.join(R, 'pick.json')
    if os.path.exists(pp):
        if load_pick(ctx, meta, plan, R)['jobs'] != json.loads(json.dumps(pk['jobs'])):
            raise Stop('pick.json 이 지금 기록으로 다시 고른 것과 다르다 — 섞지 않는다 (사용자 결정)')
        log('  껍질 LP · 이긴 상 — 이미 끝 (다시 풀어 같은지 확인)')
        return pk
    pdir = os.path.join(R, 'jobs', 'pseudo')
    for j in pk['jobs']:
        txt, _ = render_vc(ctx, src.atoms_of(j['material_id']), j['prefix'], pdir)
        if D._sha_txt(txt) != j['input_sha256']:
            raise Stop(f"{j['job']}: 쓴 입력의 sha256 ≠ 계획 — 돌리지 않는다")
        os.makedirs(os.path.join(R, 'jobs', j['dir']), exist_ok=True)
        with open(os.path.join(R, 'jobs', j['dir'], j['input']), 'w', encoding='utf-8') as fh:
            fh.write(txt)
    D._write_json(pp + '.tmp', pk)
    os.replace(pp + '.tmp', pp)
    gone, (lo, hi) = ', '.join(f"{d['name']} ({d['volume_ratio']:.2f})" for d in pk['volume_guard']['dropped']), VOL_GUARD['limits']
    with open(os.path.join(R, 'pick.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"JOBS={len(pk['jobs'])}\nJOB_LIST={' '.join(j['job'] for j in pk['jobs'])}\nFAILED={len(pk['failed_phases'])}\nDROPPED={gone}\n")
        fh.writelines(f"LP_{k}={' + '.join(_names(v['winner']))}\n" for k, v in pk['lp'].items())
    log(f"  부피 규칙 (이완 뒤 부피 ÷ MP 부피가 {lo:.2f}–{hi:.2f} 밖이면 뺀다 · {VOL_GUARD['decision']}) — 뺀 상 {gone or '없음'}")
    for k, v in pk['lp'].items():
        log(f"  {k}: 이긴 분해 {' + '.join(_names(v['winner']))} · 꼭짓점 {v['n_vertices']} · {1000 * NEAR_TIE_EV:g} meV 안의 다른 분해 {len(v['near_ties'])}")
    log(f"  vc-relax {len(pk['jobs'])} 잡 — " + (' · '.join(f"{j['name']} ({j['nat']} 원자 · k {'×'.join(map(str, j['kpts']))})" for j in pk['jobs']) or '없음')
        + f" · 미수렴 상 {len(pk['failed_phases'])}")
    return pk


def load_pick(ctx, meta, plan, R):
    pk = D._read_json(os.path.join(R, 'pick.json'))
    if pk.get('schema') != SCHEMA['pick'] or pk.get('manifest_sha256') != ctx['seal'] or pk.get('plan_sha256') != meta['plan_sha256']:
        raise Stop('pick.json 이 다른 봉인 · 계획의 것이다')
    if {k: (pk.get('volume_guard') or {}).get(k) for k in VOL_GUARD} != {'decision': VOL_GUARD['decision'], 'limits': list(VOL_GUARD['limits'])}:
        raise Stop('pick.json 이 다른 부피 규칙으로 (또는 규칙 없이) 고른 것이다 — 섞지 않는다')
    for j in pk['jobs']:
        if j['input_sha256'] != plan['dft_inputs'][j['material_id']].get('input_sha256'):
            raise Stop(f"{j['job']}: 고른 입력 지문이 계획과 다르다")
    return pk


# ---------------------------------------------------------------- DFT vc-relax
def load_jobs(ctx, meta, pk, R):
    out, p = {}, os.path.join(R, 'jobs.jsonl')
    names = {j['job'] for j in pk['jobs']}
    for r in (_jsonl(p) if os.path.exists(p) else []):
        if r.get('schema') != SCHEMA['job'] or r.get('manifest_sha256') != ctx['seal'] or r.get('plan_sha256') != meta['plan_sha256'] \
                or r.get('job') not in names or r['job'] in out or (r.get('energy') or {}).get('status') != ('failed' if r.get('state') == 'failed' else 'ok'):
            raise Stop(f"jobs.jsonl 의 기록 {r.get('job')!r} 이 이번 것이 아니거나 두 번이다")
        out[r['job']] = r
    return out


def judge_job(ctx, job, segs, at):
    """vc-relax 출력 조각들 → (코드, 상태, 표지, 이유, 결과). 코드 0 = 끝남 (기록) · 3 = 크래시 · 오류 · 메모리 (멈춤) · 4 = 깨끗이 멈춤."""
    p = parse_vcrelax(segs[-1][1])
    nogpu = [n for n, t in segs for q in (parse_vcrelax(t),) if (q['header_done'] and not q['gpu']) or q['final_gpu'] is False]
    info = {'bfgs_steps': p['bfgs_steps'], 'n_segments': len(segs), 'ram': p['ram'], 'n_k': p['n_k'], 'wall_s': p['wall_s']}
    if nogpu:
        return 0, 'failed', [], f"GPU 줄 없음 ({', '.join(nogpu)} — CPU 로 돈 조각)", info
    c = classify_vc(p)
    if c == 'stopped':
        return 4, None, [], '깨끗이 멈춤 — 다시 붙이면 처음부터 다시 돈다', info
    if c in VC_FAIL:
        return 0, 'failed', [], VC_FAIL[c], info
    if c != 'conv':
        return 3, None, [], {'oom': 'GPU 메모리 오류', 'error': f"QE 오류 ({p['error']})", 'none': D.QE_CRASH}[c], info
    bad, syms = [], at.get_chemical_symbols()
    if p['version'] != ctx['sw']['qe']:
        bad.append(f"QE {p['version']} ≠ 봉인 {ctx['sw']['qe']}")
    if p['nat'] != len(at) or p['symbols'] != syms:
        bad.append('원자 목록이 입력과 다르다')
    elif float(np.abs(np.asarray(p['positions_A']) - at.positions).max()) > D.QE_POS_TOL_A:
        bad.append('시작 좌표가 입력과 다르다')
    if p['axes_A'] is None or float(np.abs(np.asarray(p['axes_A']) - at.cell.array).max()) > D.QE_POS_TOL_A:
        bad.append('시작 셀이 입력과 다르다')
    if p['final_bangs'] != 1:
        bad.append(f"끝 SCF 의 '!' 줄 {p['final_bangs']} 개 (하나여야)")
    if p['final_cell_A'] is None or p.get('final_symbols') != syms:
        bad.append('마지막 좌표 블록을 못 읽었다')
    elif p['final_axes_A'] is None or float(np.abs(np.asarray(p['final_axes_A']) - np.asarray(p['final_cell_A'])).max()) > D.QE_POS_TOL_A:
        bad.append('끝 SCF 의 셀이 이완한 셀이 아니다')
    if p['final_P_kbar'] is None or abs(p['final_P_kbar']) > P_FINAL_KBAR:
        bad.append(f'끝 SCF 압력을 못 읽었거나 |P| > {P_FINAL_KBAR:g} kbar')
    if p['final_minus_TS_Ry'] is None:
        bad.append('번짐 항 (−TS) 줄이 없다')
    if bad:
        return 0, 'failed', [], ' · '.join(bad), info
    vol = abs(float(np.linalg.det(np.asarray(p['final_cell_A'], float))))
    ts = p['final_minus_TS_Ry'] * D.RY_EV / job['n_fu']
    fl = ['smearing_TS'] if abs(ts) * job['alpha_max'] > TS_FLAG_EV else []
    info.update(energy_eV_fu=p['final_energy_Ry'] * D.RY_EV / job['n_fu'], energy_Ry_cell=p['final_energy_Ry'], minus_TS_eV_fu=ts,
                P_kbar=p['final_P_kbar'], volume_ratio=vol / float(at.get_volume()), final_cell_A=p['final_cell_A'],
                final_positions_A=p['final_positions_A'], symbols=syms)
    return 0, 'flagged' if fl else 'ok', fl, None, info


def finalize(ctx, src, meta, pk, R, job, log=print):
    segs = D._segments(os.path.join(R, 'jobs', job['dir']), job['out'])
    if not segs:
        return 3, '출력 없음'
    code, st, fl, why, res = judge_job(ctx, job, segs, src.atoms_of(job['material_id']))
    if code:
        return code, why
    e = S.failed(why[:200], 'eV/cell') if st == 'failed' else S.ok(res['energy_Ry_cell'] * D.RY_EV, 'eV/cell')
    rec = {'schema': SCHEMA['job'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'job': job['job'], 'kind': job['kind'],
           'material_id': job['material_id'], 'name': job['name'], 'n_fu': job['n_fu'], 'state': st, 'flags': fl, 'reason': why, 'energy': e,
           'result': res, 'input_sha256': job['input_sha256'], 'segments': [{'file': n, 'sha256': D._sha_txt(t)} for n, t in segs],
           'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')}
    D.append_jsonl(os.path.join(R, 'jobs.jsonl'), rec)
    log(f"  {job['job']} ({job['name']}): {st}{(' ' + ','.join(fl)) if fl else ''}{(' — ' + why[:160]) if why else ''}")
    return 0, st


def next_job(ctx, src, meta, plan, pk, R, log=print):
    """다음 잡 → 러너가 읽는 KEY=VALUE. 기록된 잡 (실패도 기록) 은 건너뛰고, 끊긴 출력은 조각으로 옮기고 처음부터. QE 오류 · 메모리로 끝난 잡은 되풀이하지 않는다."""
    D.verify_pp(ctx, os.path.join(R, 'jobs', 'pseudo'))
    for job in pk['jobs']:
        if job['job'] in load_jobs(ctx, meta, pk, R):
            continue
        d = os.path.join(R, 'jobs', job['dir'])
        inp, out = os.path.join(d, job['input']), os.path.join(d, job['out'])
        if not os.path.isfile(inp) or S._sha256_file(inp) != job['input_sha256']:
            raise Stop(f"{job['job']}: {job['input']} 이 계획과 다르다 — 돌리지 않는다")
        if os.path.exists(out) and os.path.getsize(out) == 0:
            os.unlink(out)
        if os.path.exists(out):
            code, msg = finalize(ctx, src, meta, pk, R, job, log)
            if code == 0:
                continue
            if code == 3 and msg != D.QE_CRASH:
                return {'STOP_WHY': f"{job['job']}: 앞 조각이 {msg} 로 끝났다 — 같은 오류를 되풀이하지 않는다 (사용자 결정)"}
            log(f"  {job['job']}: 앞 조각 ({msg}) → {job['out']}.seg{D._rotate(d, job['out'])} · 처음부터")
        D._drop_scratch(d)
        D._clear_exit(d, job['prefix'])
        return {'JOB': job['job'], 'KIND': job['kind'], 'BIN': job['bin'], 'DIR': d, 'INPUT': job['input'], 'OUT': job['out'], 'PREFIX': job['prefix'],
                'SEG': str(len(D._segments(d, job['out'])) + 1), 'MODE': 'fresh', 'SPCHECK': '0'}
    return {'JOB': ''}


# ---------------------------------------------------------------- 회수 · 판정 줄 · 내보내기
def collect(ctx, src, meta, plan, R, log=print):
    """refs_collect/ — 역방향 UMA 행 · 기준상 UMA 에너지 · 기준상 DFT 에너지 · LP. 쓴 뒤에 ok 아닌 잡이 있으면 Stop."""
    pk, recs = load_pick(ctx, meta, plan, R), load_uma(ctx, meta, plan, R)
    jobs = load_jobs(ctx, meta, pk, R)
    if pk['uma_records_sha256'] != canon_sha([recs[t] for t in sorted(recs)]):
        raise Stop('고르기 뒤에 UMA 기록이 바뀌었다 — 회수하지 않는다')
    left = [j['job'] for j in pk['jobs'] if j['job'] not in jobs]
    if left:
        raise Stop(f"vc-relax 기록이 없는 잡 {', '.join(left)}")
    head = {'schema': SCHEMA['out'], 'manifest_sha256': ctx['seal'], 'plan_sha256': meta['plan_sha256'], 'tool': TOOL_SHA16}
    tmp = os.path.join(R, 'refs_collect.tmp')
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(tmp)
    rows = {role: r for t, r in recs.items() if r['kind'] == 'reverse' for role in r['roles']}
    D._write_json(os.path.join(tmp, 'reverse_uma.json'), dict(head, rows={role: {k: rows[role][k] for k in ('geometry_hash', 'energy', 'F_uma', 'unit_forces')}
                                                                             for role, _, _ in REVERSE}))
    D._write_json(os.path.join(tmp, 'refs_uma.json'), dict(head, lp=pk['lp'], failed_phases=pk['failed_phases'], volume_guard=pk['volume_guard'], host=recs['host:' + LI2S]['energy'],
                                                           phases={r['material_id']: {k: r[k] for k in ('formula', 'n_fu', 'nat', 'state', 'energy', 'start_eV',
                                                                                                         'n_steps', 'fmax_final', 'volume_ratio')}
                                                                   for r in recs.values() if r['kind'] == 'phase'}))
    D._write_json(os.path.join(tmp, 'refs_dft.json'), dict(head, li2s=dict(src.li2s_dft), jobs={r['material_id']: {k: r[k] for k in (
        'job', 'name', 'n_fu', 'state', 'flags', 'reason', 'energy')} | {'energy_eV_fu': r['result'].get('energy_eV_fu')} for r in jobs.values()}))
    final = os.path.join(R, 'refs_collect')
    if os.path.isdir(final):
        shutil.rmtree(final)
    os.rename(tmp, final)
    bad = [f"{r['name']} {r['state']}" for r in jobs.values() if r['state'] != 'ok']
    log(f"  회수 — 역방향 {len(REVERSE)} 행 · 기준상 UMA {len(plan['tasks'])} 과제 · vc-relax {len(jobs)} 잡 (ok {len(jobs) - len(bad)})")
    if bad:
        raise Stop(f"ok 가 아닌 기준상 vc-relax ({' · '.join(bad)}) — E1 의 DFT 쪽을 못 만든다 (사용자 결정)")


def _last_line(p, n=300):
    if not os.path.exists(p):
        return ''
    return (open(p, encoding='utf-8', errors='replace').read().strip().splitlines() or [''])[-1][:n]


def verdict(R):
    """결과 전 기준과 대조한 한 줄 (값은 안 싣는다) — 멈춤은 실패가 아니라 미리 정한 멈춤 자리다."""
    def n_lines(pat):
        return sum(sum(1 for ln in open(p, encoding='utf-8') if ln.strip()) for p in glob.glob(os.path.join(R, pat)))
    kv = {}
    for fn in ('plan.txt', 'pick.txt'):
        if os.path.exists(os.path.join(R, fn)):
            kv.update(ln.rstrip('\n').split('=', 1) for ln in open(os.path.join(R, fn), encoding='utf-8') if '=' in ln)
    st = {}
    jp = os.path.join(R, 'jobs.jsonl')
    for r in (_jsonl(jp) if os.path.exists(jp) else []):
        st[r['state']] = st.get(r['state'], 0) + 1
    nj = kv.get('JOBS')
    core = f"UMA {n_lines('uma/*.jsonl')}/{kv.get('TASKS', '?')} · 미수렴 상 {kv.get('FAILED', '—')} · vc-relax ok {st.get('ok', 0)}/{nj or '—'}" \
           + (f" · 실패 {st['failed']}" if st.get('failed') else '') + (f" · 표지 {st['flagged']}" if st.get('flagged') else '') \
           + (f" · 부피 규칙으로 뺀 상 {kv['DROPPED']}" if kv.get('DROPPED') else '')
    stop, paused = _last_line(os.path.join(R, 'STOPPED.txt')), _last_line(os.path.join(R, 'PAUSED.txt'), 200)
    done = os.path.isdir(os.path.join(R, 'refs_collect')) and nj is not None and st.get('ok', 0) == int(nj)
    tail = ' — G0 판정은 회수 뒤 저장소에서 (도구 g0 · 문턱은 카드 §4)'
    if done and not stop and not paused:
        return f'판정 S0-6 · S0-7 기준 채움 ({core}){tail}'
    if stop:
        return f'판정 S0-6 · S0-7 멈춤 (사용자 결정) ({core}){tail} · 멈춘 자리: {stop}'
    if paused:
        return f'판정 S0-6 · S0-7 잠깐 멈춤 (다시 붙이면 이어 돈다) ({core}){tail} · {paused}'
    return f'판정 S0-6 · S0-7 진행 중 ({core}){tail}'


def export(ctx, R, out, log=print):
    """회수 묶음 — 계획 · UMA 기록 · 고르기 · 잡 입력 (평문) · 출력 (gz) · 회수 표 · 판 · 벽시계 · GPU 표본 · SHA256SUMS. 이미 있으면 Stop."""
    if os.path.lexists(os.path.abspath(out)):
        raise Stop(f'{D._rel(out)} 이 이미 있다 — 덮어쓰지 않는다')
    meta, plan = load_run(ctx, R)
    recs = load_uma(ctx, meta, plan, R)
    tmp = out + '.tmp'
    if os.path.exists(tmp):
        shutil.rmtree(tmp)
    os.makedirs(os.path.join(tmp, 'uma'))
    for fn in ('refs_meta.json', 'refs_plan.json', 'plan.txt', 'pick.json', 'pick.txt', 'software.json', 'STOPPED.txt', 'PAUSED.txt', 'run.mode',
               'gpu_gate.txt', 'cap.txt', 'segments.tsv', 'jobs.jsonl', 'gpumem.csv'):
        if os.path.exists(os.path.join(R, fn)):
            shutil.copyfile(os.path.join(R, fn), os.path.join(tmp, fn))
    for p in sorted(glob.glob(os.path.join(R, 'uma', '*.jsonl'))):
        shutil.copyfile(p, os.path.join(tmp, 'uma', os.path.basename(p)))
    jobs, n_out = {}, 0
    if os.path.exists(os.path.join(R, 'pick.json')):
        pk = load_pick(ctx, meta, plan, R)
        jobs = load_jobs(ctx, meta, pk, R)
        for j in pk['jobs']:
            d, od = os.path.join(R, 'jobs', j['dir']), os.path.join(tmp, 'jobs', j['dir'])
            os.makedirs(od)
            if os.path.exists(os.path.join(d, j['input'])):
                shutil.copyfile(os.path.join(d, j['input']), os.path.join(od, j['input']))
            for name, txt in D._segments(d, j['out']):
                with open(os.path.join(od, name + '.gz'), 'wb') as fh:
                    fh.write(D._gz_bytes(txt.encode('utf-8')))
                n_out += 1
    if os.path.isdir(os.path.join(R, 'refs_collect')):
        shutil.copytree(os.path.join(R, 'refs_collect'), os.path.join(tmp, 'refs_collect'))
    used = D.dft_cost(R)
    D._write_json(os.path.join(tmp, 'timings.json'), {
        'uma': {'tasks': len(recs), 'wall_s_sum': round(sum(r['wall_s'] for r in recs.values()), 1),
                'slowest': sorted(([r['task'], r['wall_s']] for r in recs.values()), key=lambda x: -x[1])[:10]},
        'jobs': [{'job': r['job'], 'state': r['state'], 'wall_s': r['result'].get('wall_s'), 'ram': r['result'].get('ram')} for r in jobs.values()],
        'dft_used_s': used, 'gpu': D._gpu_samples(R)})
    snaps = sorted(glob.glob(os.path.join(R, 'logs', 'snap_*.sha256')))
    if snaps:
        os.makedirs(os.path.join(tmp, 'tool_snapshots'))
        for sp in snaps:
            shutil.copyfile(sp, os.path.join(tmp, 'tool_snapshots', os.path.basename(sp)))
    D._write_json(os.path.join(tmp, 'export_state.json'), {'mode': 'S06', 'uma_records': len(recs), 'uma_tasks': len(plan['tasks']), 'jobs': len(jobs),
                                                           'outputs': n_out, 'collect': os.path.isdir(os.path.join(tmp, 'refs_collect')), 'verdict': verdict(R)})
    n = len([fn for _, _, fns in os.walk(tmp) for fn in fns])
    D.resum(tmp)
    os.rename(tmp, out)
    log(f'  내보냄 {n + 1} 파일 · UMA 기록 {len(recs)}/{len(plan["tasks"])} · 잡 {len(jobs)} · 출력 조각 {n_out} · DFT GPU {used / 3600:.2f} h')


# ---------------------------------------------------------------- G0 묶기 (회수 뒤 · 저장소에서)
def assemble_g0(ctx, src, reverse_uma, lp, refs_dft):
    """앞방향 (S0-2) + 역방향 (S0-4 · S0-5 의 DFT + 이번 UMA) + E1 (UMA · DFT) + E3 → 봉인 판독기 gate_g0 의 입력.
    ⑤ 의 DFT 쪽 = E4 이온 이완 에너지 − (UMA 가 이긴 상만으로 푼 DFT LP) · ⑥ 의 고른 홉에는 DFT NEB 끝점 해시를 붙인다
    (판독기가 구조를 묶는 열쇠 — UMA 끝점의 해시는 uma_*_geometry_hash 로 남긴다)."""
    forces = copy.deepcopy(src.forward['forces'])
    for role, _, _ in REVERSE:
        g, u = src.reverse[role], reverse_uma[role]
        if u['geometry_hash'] != g['geometry_hash'] or u.get('unit_forces') != 'eV/Å':
            raise Stop(f'{role}: UMA 힘이 다른 구조 · 단위의 것이다')
        forces.append({'set': 'reverse', 'role': role, 'label': f"{role}:{g['orbit_id']}", 'geometry_hash': g['geometry_hash'], 'nat': len(g['symbols']),
                       'a_conv_A': g['a_conv_A'], 'cell_A': g['cell_A'], 'symbols_uma': g['symbols'], 'symbols_dft': g['symbols'],
                       'positions_uma': g['positions_A'], 'positions_dft': g['positions_A'], 'smap': g['smap'], 'dopant_sites': g['dopant_sites'],
                       'vacancy_sites': g['vacancy_sites'], 'unit': 'eV/Å', 'F_uma': u['F_uma'], 'F_dft': g['F_dft'], 'local_idx': g['local_idx'],
                       'local_mode': g['local_mode']})
    e1 = {}
    for key in KEYS:
        win = lp[key]['winner']
        ph = [{'name': w['name'], 'counts': src.phases[w['material_id']]['counts'], 'material_id': w['material_id'],
               'energy': src.li2s_dft['energy_eV_fu'] if w['material_id'] == LI2S_ID else refs_dft[w['material_id']]['energy_eV_fu']} for w in win]
        bad = [w['name'] for w in win if w['material_id'] != LI2S_ID and refs_dft[w['material_id']]['state'] != 'ok']
        if bad:
            raise Stop(f'{key}: DFT 기준상 {bad} 이 ok 가 아니다')
        target = S.G0_ROLE_COMPOSITION[key + '_cstar']
        e1[key] = {'uma': lp[key]['E1_raw_uma'],
                   'dft': S.e1_record(src.e4['E4_' + key]['energy'], dict(target), ph, 1, only_phases=[w['name'] for w in win])['E1_raw']}
    e3 = {}
    for key, p in src.e3.items():
        gi, gf = p['initial']['geometry_hash'], p['final']['geometry_hash']
        hops = copy.deepcopy(p['uma']['uma_escape_hops'])
        mine = [h for h in hops if (h.get('from'), h.get('to')) == (p['from'], p['to'])]
        if len(mine) != 1:
            raise Stop(f'{key}: UMA 탈출 홉 목록에서 DFT NEB 홉을 하나로 못 찾았다')
        for h in hops:   # 판독기의 hop_id 는 '28->6' 꼴이다 — S0-3 의 긴 이름 (결함 묶음 · 끝점 궤도까지) 은 hop_label 로 둔다
            h['hop_label'], h['hop_id'] = h.get('hop_id'), f"{h['from']}->{h['to']}"
        for h in mine:
            h['uma_initial_geometry_hash'], h['uma_final_geometry_hash'] = h.get('initial_geometry_hash'), h.get('final_geometry_hash')
            h['initial_geometry_hash'], h['final_geometry_hash'] = gi, gf
        e3[key] = {'uma': p['uma']['escape'], 'dft': p['dft']['escape'], 'initial_geometry_hash': gi, 'final_geometry_hash': gf,
                   'cstar_geometry_hash': p['uma']['cstar_geometry_hash'], 'uma_escape_hops': hops, 'from': p['from'], 'to': p['to']}
        if key == 'Zr':
            e3[key]['site'] = p['zr_state']
    return {'rel_energy_groups': copy.deepcopy(src.forward['rel_energy_groups']), 'forces': forces, 'E1_raw': e1, 'E3_escape': e3}


def g0_structure(ctx, src):
    """계산 전 — 역방향 UMA 힘 = DFT 힘 · 기준상 = 원소 (어떤 조성이든 닫힌다 · 에너지는 임의 수) 로 자리만 채워 gate_g0 에 넣고
    '구조 거부' 이유만 본다 (통과 여부 · 값은 버린다)."""
    rev = {role: {'geometry_hash': g['geometry_hash'], 'unit_forces': 'eV/Å', 'F_uma': g['F_dft']} for role, g in src.reverse.items()}
    el = {}
    for pid, p in sorted(src.phases.items()):
        if len(p['counts']) == 1:
            el.setdefault(next(iter(p['counts'])), pid)
    lp = {}
    for k, key in enumerate(KEYS):
        target = S.G0_ROLE_COMPOSITION[key + '_cstar']
        lp[key] = {'winner': [{'name': src.phases[el[e]]['name'], 'material_id': el[e], 'alpha': float(n)} for e, n in sorted(target.items())],
                   'E1_raw_uma': S.ok(0.1 * k, 'eV/cluster')}
    crit = S.gate_g0(assemble_g0(ctx, src, rev, lp, {pid: {'state': 'ok', 'energy_eV_fu': -1.0} for pid in el.values()}),
                     dict(ctx['dec']), manifest=ctx['m'])['criteria']
    return {k: '구조 통과' if k in crit and 'why' not in crit[k] else f"구조 거부 — {crit.get(k, {}).get('why', '기준을 안 냈다')}" for k in '123456'}


def run_g0(ctx, src, raw):
    """회수 폴더 → gate_g0. SHA256SUMS 를 다시 세고 계획 · 봉인이 같은지 본 뒤, 회수한 UMA 기록에서 같은 부피 규칙으로 다시 골라 그 LP 를 쓴다."""
    sums = {}
    for ln in open(os.path.join(raw, 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        sums[p] = h
        if S._sha256_file(os.path.join(raw, p)) != h:
            raise Stop(f'{p} 가 SHA256SUMS 와 다르다')
    plan = D._read_json(os.path.join(raw, 'refs_plan.json'))
    if canon_sha(plan) != canon_sha(make_plan(ctx, src)):
        raise Stop('회수한 계획이 지금 저장소로 다시 만든 계획과 다르다')
    doc = {n: D._read_json(os.path.join(raw, 'refs_collect', n + '.json')) for n in ('reverse_uma', 'refs_uma', 'refs_dft')}
    for n, d in doc.items():
        if d.get('schema') != SCHEMA['out'] or d.get('manifest_sha256') != ctx['seal'] or d.get('plan_sha256') != canon_sha(plan):
            raise Stop(f'refs_collect/{n}.json 이 다른 봉인 · 계획의 것이다')
    meta = {'plan_sha256': canon_sha(plan)}
    pk, again = load_pick(ctx, meta, plan, raw), make_pick(ctx, src, meta, plan, load_uma(ctx, meta, plan, raw))
    if _pick_names(again) != _pick_names(pk) or _pick_names(again) != _pick_names(dict(pk, lp=doc['refs_uma']['lp'])):
        raise Stop('회수한 고르기가 같은 기록 · 같은 규칙으로 다시 고른 것과 다르다 — 판정하지 않는다')
    inp = assemble_g0(ctx, src, doc['reverse_uma']['rows'], again['lp'], doc['refs_dft']['jobs'])
    return S.gate_g0(inp, dict(ctx['dec']), manifest=ctx['m']), inp


# ---------------------------------------------------------------- CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description='Li₂S 양극 도핑 0 단계 — kgy S0-6 · S0-7 구동기')
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('check', 'dft-plan', 'dft-init', 'uma', 'pick', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export', 'g0'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name not in ('check', 'dft-plan', 'g0'):
            p.add_argument('--run', required=True)
        if name in ('dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-collect'):
            p.add_argument('--expect-plan')
        if name == 'check':
            p.add_argument('--qe-out')
            p.add_argument('--write-sw')
            p.add_argument('--uma-load', action='store_true')
        if name in ('check', 'uma'):
            p.add_argument('--device', default='cuda')
        if name == 'uma':
            p.add_argument('--shard', required=True)
        if name == 'dft-check':
            p.add_argument('--job', required=True)
        if name == 'status':
            p.add_argument('--write-verdict', action='store_true')
        if name == 'export':
            p.add_argument('--out', required=True)
        if name == 'g0':
            p.add_argument('--raw')
            p.add_argument('--out')
            p.add_argument('--structure', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    if not a.cmd:
        ap.print_help()
        return 2
    if a.cmd == 'check':
        rest = [x for k, v in (('--qe-out', a.qe_out), ('--write-sw', a.write_sw)) if v for x in (k, v)] + (['--uma-load'] if a.uma_load else [])
        return D.main(['check', '--expect-seal', a.expect_seal, '--device', a.device] + rest)
    out = lambda s: print(s, flush=True)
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
        src = Sources(ctx)
        if a.cmd in ('dft-plan', 'dft-init'):
            plan = make_plan(ctx, src)
            check_expect(plan, a.expect_plan)
            if a.cmd == 'dft-plan':
                print('  ' + plan_line(plan))
                print(f'  DFT Li₂S (10-09) = S0-2 무도핑 셀 (화학식당 {1000 * LI2S_TOL_EV:g} meV 안)\n  PLAN_SHA={canon_sha(plan)}')
                return 0
            os.makedirs(R, exist_ok=True)
            print(f"  실행 폴더 {D._rel(R)} — {'처음' if init_run(ctx, plan, R) == 'new' else '이어서 (같은 봉인 · 계획)'}")
            return 0
        if a.cmd == 'g0':
            if a.structure:
                res = g0_structure(ctx, src)
                print('\n'.join(f'  G0 {k}: {v}' for k, v in res.items()))
                return 0 if all(v == '구조 통과' for v in res.values()) else 1
            if not a.raw:
                raise Stop('--raw (회수 폴더) 가 있어야 한다')
            g, inp = run_g0(ctx, src, a.raw)
            if a.out:
                D._write_json(a.out, {'schema': 'li2s_g0_verdict/v1', 'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'g0': g, 'E1_raw': inp['E1_raw']})
            print('\n'.join(f"  G0 {k}: {'통과' if c['passed'] is True else ('못 봄 — ' + str(c.get('why')) if c['passed'] is None else '불통과')}"
                            for k, c in sorted(g['criteria'].items())))
            print(f"  G0 전체: {g['next']}")
            return 0
        meta, plan = load_run(ctx, R, getattr(a, 'expect_plan', None))
        if a.cmd == 'uma':
            i, n = D._shard(a.shard)
            calc, _ = D.load_calc_checked(ctx, a.device)
            done, oom = run_uma(ctx, src, meta, plan, R, calc, i, n, out)
            print(f'[{i}/{n}] 끝 — 이번에 {done} · 메모리 부족 {len(oom)}', flush=True)
            return 6 if oom else 0
        if a.cmd == 'pick':
            write_pick(ctx, src, meta, plan, R)
            return 0
        if a.cmd == 'dft-collect':
            collect(ctx, src, meta, plan, R)
            return 0
        pk = load_pick(ctx, meta, plan, R)
        if a.cmd == 'dft-next':
            print(''.join(f"{k}={str(v).replace(chr(10), ' ')}\n" for k, v in next_job(ctx, src, meta, plan, pk, R, err).items()), end='')
            return 0
        if a.cmd == 'dft-check':
            job = next((j for j in pk['jobs'] if j['job'] == a.job), None)
            if job is None:
                raise Stop(f'모르는 잡 {a.job!r}')
            if a.job in load_jobs(ctx, meta, pk, R):
                print(f'  {a.job}: 이미 기록됨')
                return 0
            code, msg = finalize(ctx, src, meta, pk, R, job)
            if code:
                print(f'  {a.job}: {msg}')
            return code
    except Stop as e:
        print(f'⛔ {e}', flush=True)
        return 2
    return 2


# ---------------------------------------------------------------- 시험 대역 (장난감 계산기 · 가짜 QE) — 진짜 계산과 무관
TOY_WIN = {'Li2S': 'mp-1153', 'Li2Se': 'mp-2286', 'ZrS2': 'mp-1186', 'Li3CuS2': 'mp-1177695', 'LiI': 'mp-570935'}
TOY_EL = {'Li': -1.9, 'S': -4.0, 'Se': -3.5, 'Cu': -3.7, 'I': -1.5, 'Zr': -8.5}
TOY_EF = {'Li2S': -4.2, 'Li2Se': -3.9, 'ZrS2': -5.4, 'Li3CuS2': -7.5, 'LiI': -2.7}      # eV/화학식 · 나머지 상은 0 (원소로 풀린 값)


class _ToyRefs(D.Calculator):
    """장난감: E = Σ 원소 값 + 생성 에너지 (TOY_EF) + 같은 화학식의 다른 상 +0.05 eV/원자 + K(V−V₀)²/2V₀ (V₀ = 처음 부피 × 1.01 — 셀 필터가 푼다).
    호스트 Li₂S 는 그대로 · 도핑 셀 (원자 > 60 · Li 가 많음) 은 작은 힘. bad = 끝까지 미수렴인 상 (일정한 힘) · oom = 메모리 오류를 내는 상 · slow = 부를 때마다 쉼."""
    implemented_properties = ['energy', 'free_energy', 'forces', 'stress']
    K = 2.0

    def __init__(self, bad=(), oom=(), slow=0.0, **kw):
        super().__init__(**kw)
        self.bad, self.oom, self.slow, self.v0 = set(bad), set(oom), slow, {}

    def calculate(self, atoms=None, properties=('energy',), system_changes=D.all_changes):
        super().calculate(atoms, properties, system_changes)
        a = self.atoms
        if self.slow:
            time.sleep(self.slow)
        pid, comp = a.info.get('material_id'), D.composition(a.get_chemical_symbols())
        if pid in self.oom:
            raise RuntimeError('CUDA out of memory. Tried to allocate 2.00 GiB')
        n = math.gcd(*comp.values())
        name = next((k for k in TOY_EF if S._mp_strict_formula_counts(k) == {e: c // n for e, c in comp.items()}), None)
        E = sum(TOY_EL[e] * c for e, c in comp.items()) + (TOY_EF[name] * n if name else 0.0)
        F, V, sig = np.zeros((len(a), 3)), float(a.get_volume()), 0.0
        if pid is not None:
            if not (name and TOY_WIN[name] == pid):
                E += 0.05 * len(a) if name else 0.002 * len(a)
            v0 = self.v0.setdefault(pid, 1.01 * V)
            E, sig = E + 0.5 * self.K * (V - v0) ** 2 / v0, self.K * (V - v0) / v0
            if pid in self.bad:
                F[0] = [0.5, 0.0, 0.0]
                E -= 0.5 * float(a.positions[0, 0])
        elif len(a) > 3:
            F[:, 0] = 0.01 * (np.arange(len(a)) % 3 - 1)
        self.results = {'energy': E, 'free_energy': E, 'forces': F, 'stress': np.array([sig] * 3 + [0.0] * 3)}


def _fake_vc_parts(text, mode='conv', e_fu=None):
    """vc-relax 입력 글 → 가짜 출력 토막들 (걸음마다 하나). mode: conv · nogpu · nogpu_final · crash · oom · error · exhaust · bfgs_failed · noconv ·
    nofinal (끝 SCF 앞에서 끊김) · bigP · ts (번짐 항 큼) · version · moved (시작 좌표가 다름) · twobang (끝 '!' 둘)."""
    inp = D.parse_scf_in(text)
    syms, cell, pos = inp['symbols'], np.asarray(inp['cell'], float), np.asarray(inp['positions'], float)
    comp = D.composition(syms)
    n = math.gcd(*comp.values())
    name = next((k for k in TOY_EF if S._mp_strict_formula_counts(k) == {e: c // n for e, c in comp.items()}), None)
    E = ((sum(TOY_EL[e] * c for e, c in comp.items()) + (TOY_EF[name] * n if name else 0.0)) if e_fu is None else e_fu * n) / D.RY_EV
    head = dict(version='7.3' if mode == 'version' else '7.4.1', gpu=mode != 'nogpu', ram='2.10 GB', nk=40)
    scf = lambda e, ts=0.0: ['', f'!    total energy              = {e:17.8f} Ry', '     estimated scf accuracy    <          8.0E-09 Ry',
                             f'     smearing contrib. (-TS)   = {ts:16.8f} Ry', '', '     convergence has been achieved in   7 iterations']
    parts = [D._fake_pw_head('PWSCF', cell, syms, pos + (0.01 if mode == 'moved' else 0.0), **head)]
    if mode in ('crash', 'oom', 'error'):
        parts.append({'crash': [], 'oom': ['     Error in routine cdiaghg (1):', '     CUDA_ERROR_OUT_OF_MEMORY'],
                      'error': ['     Error in routine electrons (1):', '     charge is wrong']}[mode])
        return parts, 1
    if mode == 'noconv':
        return parts + [['     convergence NOT achieved after 200 iterations: stopping', '', '   JOB DONE.']], 0
    for s in range(3):
        parts.append(scf(E - 0.001 * s) + D._fake_force_stress(syms, 5.0 - 2 * s) + ['     BFGS Geometry Optimization', f'     number of scf cycles    = {s + 1:3d}',
                                                                                    f'     number of bfgs steps    = {s:3d}', ''])
    if mode == 'exhaust':
        return parts + [['     The maximum number of steps has been reached.', '', '     End of BFGS Geometry Optimization', '', '   JOB DONE.']], 0
    if mode == 'bfgs_failed':
        return parts + [['     bfgs failed after   3 scf cycles and   2 bfgs steps', '', '   JOB DONE.']], 0
    c1, p1 = cell * 1.004, pos * 1.004
    parts.append(['     bfgs converged in   4 scf cycles and   3 bfgs steps', '     (criteria: energy <  1.0E-04 Ry, force <  1.0E-03 Ry/Bohr, cell <  5.0E-01 kbar)', '',
                  '     End of BFGS Geometry Optimization', '', f'     Final enthalpy           = {E - 0.0025:18.10f} Ry', '', 'Begin final coordinates',
                  '     new unit-cell volume =    100.00000 a.u.^3 (    14.81847 Ang^3 )', '', 'CELL_PARAMETERS (angstrom)']
                 + [''.join(f'{x:14.9f}' for x in v) for v in c1] + ['', 'ATOMIC_POSITIONS (angstrom)']
                 + [f'{sy:2s} {p[0]:20.10f}{p[1]:20.10f}{p[2]:20.10f}' for sy, p in zip(syms, p1)] + ['End final coordinates', ''])
    if mode == 'nofinal':
        return parts, 1
    tail = D._fake_pw_head('PWSCF', c1, syms, p1, gpu=mode not in ('nogpu', 'nogpu_final'), ram='2.10 GB', nk=40)[4:]     # 'Program PWSCF' 줄은 한 번뿐이다
    parts.append(['     ' + FINAL_MARK, '     The G-vectors are recalculated for the final unit cell'] + tail)
    parts.append(scf(E, -0.002 * len(syms) if mode == 'ts' else 0.0) * (2 if mode == 'twobang' else 1) + D._fake_force_stress(syms, 9.0 if mode == 'bigP' else -1.2)
                 + ['     PWSCF        :   1m 6.06s CPU   1m 6.72s WALL', '', '   JOB DONE.'])
    return parts, 0


def _fake_vc_text(text, mode='conv', **kw):
    return '\n'.join('\n'.join(p) for p in _fake_vc_parts(text, mode, **kw)[0]) + '\n'


def _fake_pw_main(argv):
    """시험 대역 — 가짜 pw.x 프로세스 (러너 · 블록 시험용 · QE · GPU 없음). 토막 사이에 FAKE_QE_DT 초 쉬고 <prefix>.EXIT 를 보면 깨끗이 멈춘다 (255).
    FAKE_QE_MODE = 'prefix=mode,…' · FAKE_QE_LOG = 부를 때마다 한 줄. 빈 입력이면 머리만 내고 1 (러너의 머리 확인)."""
    inp = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ('-in', '-inp', '-input', '-i')), None)
    text = open(inp, encoding='utf-8').read() if inp and os.path.exists(inp) else ''
    out = lambda L: (sys.stdout.write('\n'.join(L) + '\n'), sys.stdout.flush())
    if not text.strip():
        out(['', '     Program PWSCF v.7.4.1 starts on 23Dec2026 at 10: 0: 0 ', '', '     Error in routine read_namelists (1):', '     empty input'])
        return 1
    pf = D.parse_scf_in(text)['prefix']
    mode = D._fake_modes('FAKE_QE_MODE').get(pf, 'conv')
    if os.environ.get('FAKE_QE_LOG'):
        with open(os.environ['FAKE_QE_LOG'], 'a', encoding='utf-8') as fh:
            fh.write(f'pw {pf} {mode}\n')
    dt = float(os.environ.get('FAKE_QE_DT', '0.05'))
    stop = lambda: any(os.path.exists(p) for p in (pf + '.EXIT', os.path.join('tmp', pf + '.EXIT')))
    parts, rc = _fake_vc_parts(text, 'conv' if mode == 'hang' else mode)
    os.makedirs('tmp', exist_ok=True)
    for i, L in enumerate(parts):
        out(L)
        time.sleep(dt)
        while mode == 'hang' and i == 1 and not stop():
            time.sleep(dt)
        if stop():
            out(['', '     Program stopped by user request', '', '   JOB DONE.'])
            return 255
    return rc


def _selftest():
    res, t_start, quiet = [0, 0], time.monotonic(), (lambda s: None)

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
            print(f'    (다른 이유로 멈춤: {str(e)[:160]})', flush=True)
        except Exception as e:   # 기대한 멈춤이 아니다 — 시험 실패로 세고 이어 간다
            print(f'    (다른 예외 {type(e).__name__}: {str(e)[:160]})', flush=True)
        return False

    tmp = tempfile.mkdtemp(prefix='li2s_refs_st_')
    try:
        ctx = D.load_context(S._load(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256'])
        # ① 원자료
        src = Sources(ctx)
        chk(len(src.phases) == 148 and set(src.reverse) == set(S.G0_REVERSE_ROLES) and len({g['geometry_hash'] for g in src.reverse.values()}) == 6
            and src.reverse['NEB_Zr_initial']['geometry_hash'] == src.reverse['E4_Zr8c']['geometry_hash'], '① 원자료 넷 — 껍질 상 148 · 역방향 역할 8 = 구조 6 (NEB 시작 = E4)')
        chk(stops(lambda: Sources(ctx, src=dict(SRC, S05=(SRC['S05'][0], '0' * 64))), '지문이 박아 둔 값과 다르다'), '① 음성: SHA256SUMS 지문이 다르면 멈춤')
        chk(stops(lambda: Sources(ctx, li2s=(LI2S_DFT[0], '0' * 64)), 'sha256 이 박아 둔 값과 다르다'), '① 음성: 10-09 DFT Li₂S 출력이 다르면 멈춤')
        chk(stops(lambda: Sources(ctx, src=dict(SRC, MP=('db/raw/none', '0' * 64))), 'SHA256SUMS 가 없다'), '① 음성: 원자료 폴더가 없으면 멈춤')

        def tweak(edit, call):
            s = copy.copy(src)
            for k in ('sums', 'e4', 'e3', 'phases', 'doped'):
                setattr(s, k, copy.deepcopy(getattr(src, k)))
            edit(s)
            return lambda: call(s)
        chk(stops(tweak(lambda s: s.sums['S04'].update({'dft_collect/e4.json': '0' * 64}), lambda s: s.path('S04', 'dft_collect/e4.json')), 'SHA256SUMS 와 다르다'), '① 음성: 읽는 파일의 sha256 이 다르면 멈춤')
        chk(stops(tweak(lambda s: s.e4['E4_Se'].update(state='flagged', flags=['x']), lambda s: s._reverse()), 'ok 만 쓴다'), '① 음성: S0-4 구조가 ok 가 아니면 멈춤')
        chk(stops(tweak(lambda s: s.e3['Zr'].update(state='flagged'), lambda s: s._reverse()), 'ok 만 쓴다'), '① 음성: S0-5 경로가 ok 가 아니면 멈춤')
        chk(stops(tweak(lambda s: s.e3['Zr']['initial'].update(geometry_hash='0' * 64), lambda s: s._reverse()), '시작 끝점이 S0-4 E4'), '① 음성: NEB 시작 끝점이 E4 구조가 아니면 멈춤')
        chk(stops(tweak(lambda s: s.e3['CuI']['final']['positions_A'][5].__setitem__(0, 9.9), lambda s: s._reverse()), 'geometry_hash 가 좌표'), '① 음성: 좌표와 해시가 안 맞으면 멈춤')
        chk(stops(tweak(lambda s: setattr(s, 'undoped_dft_eV', src.undoped_dft_eV + 27 * 1.5 * LI2S_TOL_EV), lambda s: s._li2s_dft()), '무도핑 셀의 화학식당 에너지'), '① 음성: DFT Li₂S 와 무도핑 셀이 1 meV 넘게 다르면 멈춤')
        m2 = copy.deepcopy(ctx['m'])
        m2['mp_snapshot']['entries']['Li-S-Se']['selected'].pop()
        chk(stops(tweak(lambda s: setattr(s, 'ctx', dict(ctx, m=m2)), lambda s: s._phases()), '껍질 명단이 봉인'), '① 음성: 껍질 명단이 봉인 매니페스트와 다르면 멈춤')
        # ② 계획 · 입력
        plan = make_plan(ctx, src)
        kinds = [t['kind'] for t in plan['tasks']]
        chk((kinds.count('reverse'), kinds.count('host'), kinds.count('phase')) == (6, 1, 148) and canon_sha(plan) == canon_sha(json.loads(json.dumps(plan)))
            and canon_sha(make_plan(ctx, src)) == canon_sha(plan) and not re.search(r'\d\.\d{4,}', json.dumps(plan)), '② 계획 155 과제 · 다시 만들어도 · JSON 을 거쳐도 같은 해시 · 긴 실수 없음')
        chk(stops(lambda: check_expect(plan, '0' * 64), '블록이 박은'), '② 음성: 계획 해시가 블록과 다르면 멈춤')
        chk(all(src.phases[TOY_WIN[f]]['formula'] == f and 'why' not in plan['dft_inputs'][TOY_WIN[f]] for f in TOY_WIN if f != LI2S)
            and '10-09' in plan['dft_inputs'][LI2S_ID]['why'], '② 시험이 쓰는 이긴 상 넷은 입력이 있고 Li₂S 는 입력을 안 만든다')
        whys = [v['why'] for v in plan['dft_inputs'].values() if 'why' in v]
        chk(any('전자' in w and '원자' in w for w in whys) and any('홀수' in w or 'odd' in w or '짝수' in w for w in whys), '② 전자 홀수 · 원자 81 · 전자 400 을 넘는 상은 입력 대신 이유')
        at = src.atoms_of(TOY_WIN['ZrS2'])
        vc, info = render_vc(ctx, at, 'vc_t')
        with tempfile.TemporaryDirectory() as td:
            mt = BN.neutral_cell_inputs(td, 'vc_t', at, dict(ctx['pool']), ctx['pseudo_dir'], 'relax', target_formula=D.composition(at.get_chemical_symbols()),
                                        orbit_id='vc_t', manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo')
            rl = open(mt['path'], encoding='utf-8').read().splitlines()
        a, b = vc.splitlines(), rl
        extra = [ln for ln in a if ln not in b]
        chk([ln for ln in b if ln not in a] == [CALC_LINE] and extra == ["    calculation     = 'vc-relax'", '&CELL', "    cell_dofree     = 'all'"] and len(a) == len(b) + 3
            and a.index('&CELL') == a.index("    ion_dynamics    = 'bfgs'") + 2, '② vc-relax 입력 = relax 입력 + calculation 한 줄 + &CELL (그 밖은 같음)')
        keep = BN.neutral_cell_inputs
        try:
            def other(*x, **k):
                r = keep(*x, **k)
                open(r['path'], 'a', encoding='utf-8').write(CALC_LINE + '\n')
                return r
            BN.neutral_cell_inputs = other
            chk(stops(lambda: render_vc(ctx, at, 'vc_t'), '꼴이 달라졌다', ValueError), '② 음성: 생성기의 입력 꼴이 달라지면 멈춤')
        finally:
            BN.neutral_cell_inputs = keep
        # ③ 출력 판독 — 진짜 출력 (10-09 Li₂S) + 가짜
        real = open(os.path.join(S.ROOT, LI2S_DFT[0]), encoding='utf-8', errors='replace').read()
        q = parse_vcrelax(real)
        chk(classify_vc(q) == 'conv' and tuple(q['conv']) == (5, 4) and q['final_bangs'] == 1 and q['gpu'] and q['final_gpu'] and q['final_minus_TS_Ry'] == 0.0
            and abs(q['final_P_kbar']) < P_FINAL_KBAR and np.allclose(q['final_axes_A'], q['final_cell_A'], atol=1e-4), '③ 진짜 vc-relax 출력 — 수렴 · 끝 SCF 하나 · 이완한 셀에서 다시 푼 것')
        chk(classify_vc(parse_vcrelax(real[:real.index(FINAL_MARK)])) == 'none' and classify_vc(parse_vcrelax(real.replace('JOB DONE', 'JOB'))) == 'none', '③ 음성: 끝 SCF 앞에서 · 끝나기 전에 끊긴 출력은 수렴이 아니다')
        chk(classify_vc(parse_vcrelax(real.replace('convergence has been achieved in  13', 'convergence NOT achieved after 13', 9))) == 'scf_noconv', '③ 음성: 어느 SCF 라도 수렴 못 하면 scf_noconv')
        k0, k1 = real.index(FINAL_MARK), 'convergence has been achieved in'
        chk(classify_vc(parse_vcrelax(real.replace(k1 + '  13', 'convergence NOT achieved after 13', 1))) == 'scf_noconv' and real[:k0].count(k1 + '  13') > 0, '③ 음성: 가운데 SCF 하나만 수렴 못 해도 scf_noconv (끝 SCF 는 멀쩡)')
        chk(classify_vc(parse_vcrelax(real[:k0] + '\n   JOB DONE.\n')) == 'none' and classify_vc(parse_vcrelax(real[:k0] + real[k0:].replace(k1, 'x'))) == 'none'
            and classify_vc(parse_vcrelax(real.replace('Begin final coordinates', 'x'))) == 'none', '③ 음성: 끝났다는 줄이 있어도 끝 SCF · 그 수렴 줄 · 마지막 좌표 블록이 없으면 수렴이 아니다')
        jb = {'n_fu': 1, 'alpha_max': 1.0}
        for mode, want, needle in (('conv', 'ok', None), ('nogpu', 'failed', 'GPU 줄 없음'), ('nogpu_final', 'failed', 'GPU 줄 없음'), ('exhaust', 'failed', '걸음을 다 썼다'),
                                   ('bfgs_failed', 'failed', 'BFGS 실패'), ('noconv', 'failed', 'SCF 미수렴'), ('bigP', 'failed', 'kbar'), ('version', 'failed', '봉인'),
                                   ('moved', 'failed', '시작 좌표'), ('twobang', 'failed', "'!' 줄 2"), ('ts', 'flagged', None), ('crash', 3, None), ('nofinal', 3, None),
                                   ('oom', 3, '메모리'), ('error', 3, 'QE 오류')):
            code, st, fl, why, r = judge_job(ctx, jb, [('vcrelax.out', _fake_vc_text(vc, mode))], at)
            chk((st if code == 0 else code) == want and (needle is None or needle in why) and (mode != 'ts' or fl == ['smearing_TS']), f"③ {'음성: ' if want not in ('ok',) else ''}가짜 출력 {mode} → {want}")
        code, _, _, why, _ = judge_job(ctx, jb, [('vcrelax.out.seg1', _fake_vc_text(vc, 'nogpu')), ('vcrelax.out', _fake_vc_text(vc))], at)
        chk(code == 0 and 'seg1' in why, '③ 음성: 앞 조각이 CPU 로 돌았으면 뒤가 멀쩡해도 failed')
        big = at.copy()
        big.set_cell(big.cell.array * 1.01, scale_atoms=False)
        chk('시작 셀' in judge_job(ctx, jb, [('o', _fake_vc_text(vc))], big)[3], '③ 음성: 시작 셀이 입력과 다르면 failed')
        # ④ 실행 폴더
        R = os.path.join(tmp, 'run')
        chk(init_run(ctx, plan, R) == 'new' and init_run(ctx, plan, R, quiet) == 'exists' and D._read_json(os.path.join(R, 'refs_plan.json')) == json.loads(json.dumps(plan)), '④ init — 처음 · 다시 붙이면 이어서')
        chk(stops(lambda: init_run(ctx, dict(plan, mode='S07'), R), 'plan_sha256'), '④ 음성: 다른 계획의 실행 폴더는 섞지 않는다')
        os.makedirs(os.path.join(tmp, 'old'))
        D._write_json(os.path.join(tmp, 'old', 'dft_meta.json'), {})
        chk(stops(lambda: init_run(ctx, plan, os.path.join(tmp, 'old')), '다른 단계'), '④ 음성: S0-4 · S0-5 실행 폴더에는 안 쓴다')
        meta, pl = load_run(ctx, R, canon_sha(plan))
        chk(stops(lambda: load_run(ctx, R, '0' * 64), '블록이 박은') and stops(lambda: load_run(ctx, tmp), 'dft-init 먼저'), '④ 음성: 다른 계획 해시 · init 안 한 폴더')
        # ⑤ UMA (장난감) — 조각 둘 · 메모리 부족 · 이어 돌기
        fast = dict(ctx, steps=60)
        hard = 'mp-1186'
        d0, o0 = run_uma(fast, src, meta, pl, R, _ToyRefs(oom=[hard]), 0, 2, quiet)
        d1, o1 = run_uma(fast, src, meta, pl, R, _ToyRefs(oom=[hard]), 1, 2, quiet)
        chk(d0 + d1 == 154 and o0 + o1 == ['phase:' + hard] and len(load_uma(ctx, meta, pl, R)) == 154, '⑤ 조각 둘 — 154 과제 기록 · 메모리 부족 하나는 적지 않고 남긴다')
        chk(stops(lambda: make_pick(ctx, src, meta, pl, load_uma(ctx, meta, pl, R)), '아직 없다'), '⑤ 음성: 기록이 다 없으면 고르지 않는다')
        p1 = os.path.join(R, 'uma', 'tasks.s1of2.jsonl')
        with open(p1, 'a', encoding='utf-8') as fh:
            fh.write('{"schema": "li2s_s06')
        chk(stops(lambda: load_uma(ctx, meta, pl, R), 'JSON 이 아니다') and len(load_uma(ctx, meta, pl, R, live=True)) == 154, '⑤ 반쯤 쓰인 마지막 줄 — 고르기는 멈추고 · 도는 조각은 아직 없는 것으로 본다')
        init_run(ctx, plan, R, quiet)
        chk(len(load_uma(ctx, meta, pl, R)) == 154 and os.path.exists(p1 + '.torn'), '⑤ 다시 붙이면 그 줄만 떼어 .torn 에 남긴다')
        chk(run_uma(fast, src, meta, pl, R, _ToyRefs(), 0, 1, quiet) == (1, []) and run_uma(fast, src, meta, pl, R, _ToyRefs(), 0, 1, quiet) == (0, []), '⑤ 한 조각으로 다시 — 남은 하나만 돌고 · 또 부르면 할 일 없음')
        recs = load_uma(ctx, meta, pl, R)
        r = recs['phase:' + TOY_WIN['Li2Se']]
        chk(len(recs) == 155 and all(x['state'] == 'ok' for x in recs.values()) and abs(r['volume_ratio'] - 1.01) < 4e-3 and r['energy']['value'] < r['start_eV'] and r['n_steps'] > 0, '⑤ 상 이완이 셀까지 풀었다 (부피 비 ≈ 1.01 · 에너지 내려감)')
        cp = os.path.join(R, 'uma', 'copy.jsonl')
        for edit, needle in (({}, '두 번'), ({'manifest_sha256': '0' * 64}, '이번 봉인'), ({'task': 'phase:mp-0'}, '이번 봉인'), ({'state': 'failed'}, '이번 봉인')):
            with open(cp, 'w', encoding='utf-8') as fh:
                fh.write(json.dumps(dict(r, **edit)) + '\n')
            chk(stops(lambda: load_uma(ctx, meta, pl, R), needle), f"⑤ 음성: 기록이 {'같은 과제 두 번' if not edit else '이번 것이 아니면 (' + next(iter(edit)) + ')'} 멈춤")
        os.unlink(cp)

        class _Nan(_ToyRefs):
            def calculate(self, *x, **k):
                super().calculate(*x, **k)
                self.results['energy'] = float('nan')
        chk(stops(lambda: do_task(fast, src, meta, pl['tasks'][0], _Nan(), 'x'), '유한하지 않다'), '⑤ 음성: UMA 가 유한하지 않으면 멈춤')
        chk(do_task(dict(ctx, steps=3), src, meta, next(t for t in pl['tasks'] if t['task'] == 'phase:' + hard), _ToyRefs(bad=[hard]), 'x')['state'] == 'failed', '⑤ 끝까지 미수렴인 상 → failed (값은 last_eV 로만)')
        # ⑥ 고르기
        host = recs['host:' + LI2S]['energy']['value']
        toy_src = copy.copy(src)
        toy_src.doped = copy.deepcopy(src.doped)
        toy_src.doped['undoped']['value'] = 27 * host
        chk(stops(lambda: make_pick(ctx, src, meta, pl, recs), 'S0-1 무도핑 셀'), '⑥ 음성: UMA Li₂S 가 S0-1 무도핑 셀과 1 meV 넘게 다르면 멈춤')
        pk = write_pick(ctx, toy_src, meta, pl, R, quiet)
        nm = lambda f: f"{src.phases[TOY_WIN[f]]['formula']}__{TOY_WIN[f]}"
        chk(_names(pk['lp']['Se']['winner']) == sorted([LI2S + '__host_uma', nm('Li2Se')]) and _names(pk['lp']['CuI']['winner']) == sorted([LI2S + '__host_uma', nm('Li3CuS2'), nm('LiI')])
            and _names(pk['lp']['Zr8c']['winner']) == _names(pk['lp']['Zr4b']['winner']) == sorted([LI2S + '__host_uma', nm('ZrS2')]), '⑥ 이긴 분해 = 장난감이 정한 상 (26 Li₂S + Li₂Se · 24 Li₂S + Li₃CuS₂ + LiI · 25 Li₂S + ZrS₂)')
        al = {w['name']: w['alpha'] for w in pk['lp']['CuI']['winner']}
        chk(al[LI2S + '__host_uma'] == 24 and al[nm('LiI')] == 1 and [j['material_id'] for j in pk['jobs']] == [j for _, j in sorted((src.phases[TOY_WIN[f]]['nat'], TOY_WIN[f]) for f in TOY_WIN if f != LI2S)]
            and all(S._sha256_file(os.path.join(R, 'jobs', j['dir'], j['input'])) == pl['dft_inputs'][j['material_id']]['input_sha256'] for j in pk['jobs']), '⑥ 잡 넷 (작은 셀부터 · Li₂S 빼고) · 쓴 입력 = 계획 지문')
        e_hand = toy_src.doped['Zr8c_cstar']['value'] - (25 * host + recs['phase:' + hard]['energy']['value'] / src.phases[hard]['n_fu'])
        chk(abs(pk['lp']['Zr8c']['E1_raw_uma']['value'] - e_hand) < 1e-9, '⑥ E1 (UMA) = 도핑 셀 − 25 Li₂S − ZrS₂ (손 계산)')
        chk(write_pick(ctx, toy_src, meta, pl, R, quiet)['jobs'] == pk['jobs'], '⑥ 다시 부르면 다시 풀어 같은지 확인')
        keep_ids = {cs: [i for i in ids if i in set(TOY_WIN.values()) | {'mp-135', 'mp-77', 'mp-14', 'mp-131', 'mp-30', 'mp-23153'} or len(src.phases[i]['counts']) == 1] for cs, ids in pl['phases_of'].items()}
        small = dict(pl, phases_of=keep_ids)                 # 음성 시험은 상 몇 개로 (LP 가 빠르다)

        def pick_with(edit, plan_=small, s=toy_src):
            rr = copy.deepcopy(recs)
            edit(rr)
            return lambda: make_pick(ctx, s, meta, plan_, rr)

        def fail(rr, pid, last):
            rr['phase:' + pid].update(state='failed', energy=S.failed('미수렴 (시험)', 'eV/cell', last_eV=last), start_eV=last + 1.0)
        chk([j['job'] for j in pick_with(lambda rr: None)()['jobs']] == [j['job'] for j in pk['jobs']], '⑥ (줄인 묶음도 같은 이긴 상)')
        rich = next(i for i in keep_ids['Li-S-Se'] if src.phases[i]['formula'] == 'S')
        got = pick_with(lambda rr: fail(rr, rich, rr['phase:' + rich]['energy']['value']))()
        chk(got['failed_phases'] == ['phase:' + rich] and len(got['jobs']) == 4, '⑥ 이길 수 없는 상이 미수렴 → 아래 한계로도 그대로 → 적고 넘어간다')
        chk(stops(pick_with(lambda rr: fail(rr, hard, rr['phase:' + hard]['energy']['value'] + 8.0)), '아래 한계로 넣으면 이긴 상이 바뀐다') is False
            and stops(pick_with(lambda rr: fail(rr, hard, rr['phase:' + hard]['energy']['value'])), '아래 한계로 넣으면 이긴 상이 바뀐다'), '⑥ 음성: 미수렴 상이 이길 수 있으면 멈춤 (이길 수 없게 높으면 넘어간다)')
        # 부피 규칙 — 12-24 진짜 고르기의 흉내: 요오드 상 하나가 벌어지면서 (부피 2.4 배) 에너지가 아주 낮아진다
        blown, (v_lo, v_hi), keep_vg = 'mp-639751', VOL_GUARD['limits'], dict(VOL_GUARD)
        nm_b, e_b = src.phases[blown]['name'], -9.0 * src.phases[blown]['nat']

        def swell(rr, ratio):
            rr['phase:' + blown]['energy'].update(value=e_b)
            rr['phase:' + blown].update(volume_ratio=ratio)

        def same(g):
            return [j['job'] for j in g['jobs']] == [j['job'] for j in pk['jobs']] and all(_names(g['lp'][k]['winner']) == _names(pk['lp'][k]['winner']) for k in KEYS)
        got = pick_with(lambda rr: swell(rr, 2.4))()
        never = pick_with(lambda rr: None, dict(small, phases_of={cs: [i for i in ids if i != blown] for cs, ids in keep_ids.items()}))()
        chk(blown in keep_ids['Cu-I-Li-S'] and same(got) and same(never) and pk['volume_guard']['dropped'] == [] and got['volume_guard']
            == {'decision': 'D-2026-12-24-li2s-stage0-volume-guard', 'limits': [1 / 1.5, 1.5], 'dropped': [{'name': nm_b, 'material_id': blown, 'volume_ratio': 2.4}]},
            '⑥ 부피 규칙 — 2.4 배로 벌어진 상이 이기지 못하고 그 상이 없을 때와 같은 분해 · 결정 id · 한계 · 이름 · 부피 비를 남긴다')
        chk(stops(pick_with(lambda rr: swell(rr, v_hi)), '입력을 안 만든다') and stops(pick_with(lambda rr: swell(rr, v_lo)), '입력을 안 만든다'), '⑥ 음성: 부피 비가 딱 1.5 · 1/1.5 면 안 뺀다 → 그 상이 이겨 12-24 와 같은 꼴로 멈춤')
        chk(all(same(g) and _names(g['volume_guard']['dropped']) == [nm_b] for g in (pick_with(lambda rr, x=float(x): swell(rr, x))() for x in (np.nextafter(v_hi, 9), np.nextafter(v_lo, 0), 0.5))),
            '⑥ 끝값을 조금이라도 넘은 상 · 찌그러진 상 (0.5 배) 도 뺀다')
        got = pick_with(lambda rr: (fail(rr, blown, e_b), rr['phase:' + blown].update(volume_ratio=2.4)))()
        chk(same(got) and got['failed_phases'] == ['phase:' + blown] and _names(got['volume_guard']['dropped']) == [nm_b]
            and stops(pick_with(lambda rr: fail(rr, blown, e_b)), '아래 한계로 넣으면 이긴 상이 바뀐다'), '⑥ 미수렴인 채 벌어진 상도 뺀다 (미수렴 목록에는 남는다 · 부피가 멀쩡하면 앞의 아래 한계 규칙대로 멈춤)')
        chk(stops(pick_with(lambda rr: rr['phase:' + LI2S_ID].update(volume_ratio=1.6)), '호스트는 빼지 않고 멈춘다'), '⑥ 음성: 반형석 Li₂S 의 부피가 벗어나면 빼지 않고 멈춤')
        try:
            VOL_GUARD['limits'] = (0.0, math.inf)
            chk(stops(pick_with(lambda rr: swell(rr, 2.4)), '입력을 안 만든다') and stops(lambda: load_pick(ctx, meta, pl, R), '다른 부피 규칙'), '⑥ 음성: 규칙을 풀면 벌어진 상이 이겨 멈춤 · 다른 한계로 고른 pick.json 은 안 읽는다')
        finally:
            VOL_GUARD.update(keep_vg)
        Rv, lines, rr = os.path.join(tmp, 'run_v'), [], copy.deepcopy(recs)
        swell(rr, 2.4)
        init_run(ctx, plan, Rv, quiet)
        os.makedirs(os.path.join(Rv, 'uma'), exist_ok=True)
        with open(os.path.join(Rv, 'uma', 'a.jsonl'), 'w', encoding='utf-8') as fh:
            fh.write(''.join(json.dumps(x) + '\n' for x in rr.values()))
        got, ptxt = write_pick(ctx, toy_src, meta, pl, Rv, lines.append), [open(os.path.join(x, 'pick.txt'), encoding='utf-8').read() for x in (Rv, R)]
        chk(same(got) and f'\nDROPPED={nm_b} (2.40)\n' in ptxt[0] and f'뺀 상 {nm_b} (2.40)' in lines[0] and f' · 부피 규칙으로 뺀 상 {nm_b} (2.40))' in verdict(Rv)
            and '\nDROPPED=\n' in ptxt[1] and '부피 규칙' not in verdict(R), '⑥ 고르기 화면 · pick.txt · 판정 줄에 뺀 상의 이름과 부피 비 (없으면 판정 줄은 그대로)')
        polym = next(i for i in pl['phases_of']['Li-S-Se'] if src.phases[i]['formula'] == LI2S and i != LI2S_ID)
        with_p = dict(small, phases_of={cs: ids + [polym] for cs, ids in keep_ids.items()})
        chk(stops(pick_with(lambda rr: rr['phase:' + polym]['energy'].update(value=(host - 0.01) * src.phases[polym]['n_fu']), with_p), '다른 Li₂S 상'), '⑥ 음성: 다른 Li₂S 상이 반형석보다 낮으면 멈춤')
        chk(stops(pick_with(lambda rr: fail(rr, polym, (host + 0.03) * src.phases[polym]['n_fu']), with_p), '아래 한계 다른 Li₂S 상'), '⑥ 음성: 미수렴 Li₂S 상의 아래 한계가 반형석보다 낮아도 멈춤')
        chk(stops(pick_with(lambda rr: rr['phase:' + LI2S_ID]['energy'].update(value=host - 0.002)), 'host.uma 가 UMA 최소가 아니다'), '⑥ 음성: MP 에서 시작한 mp-1153 이 호스트보다 1 meV 넘게 낮으면 멈춤')
        noin = dict(small, dft_inputs=dict(pl['dft_inputs'], **{hard: {'why': '원자 144 > 81'}}))
        chk(stops(pick_with(lambda rr: None, noin), '입력을 안 만든다 (원자 144'), '⑥ 음성: 이긴 상이 너무 크거나 전자가 홀수면 멈춤 (사용자 결정)')
        keep_max = globals()['MAX_WINNERS']
        try:
            globals()['MAX_WINNERS'] = 3
            chk(stops(pick_with(lambda rr: None), '카드 상한을 넘어'), '⑥ 음성: 이긴 상이 상한보다 많으면 멈춤')
        finally:
            globals()['MAX_WINNERS'] = keep_max
        near = pick_with(lambda rr: rr['phase:' + 'mp-570935']['energy'].update(value=rr['phase:' + 'mp-570935']['energy']['value']))()
        chk(all(isinstance(v['near_ties'], list) for v in near['lp'].values()), '⑥ 20 meV 안의 다른 분해는 이름으로 남긴다')
        keep_lp = DE.shell_lp
        try:
            DE.shell_lp = lambda *a, **k: dict(keep_lp(*a, **k), E_min_eV=keep_lp(*a, **k)['E_min_eV'] + 1e-3)
            chk(stops(pick_with(lambda rr: None), '두 풀이가 다르다'), '⑥ 음성: 꼭짓점 전수와 linprog 의 최솟값이 다르면 멈춤')
        finally:
            DE.shell_lp = keep_lp
        r2 = copy.deepcopy(recs)
        r2['phase:' + 'mp-2286']['energy']['value'] += 50.0
        os.rename(os.path.join(R, 'uma'), os.path.join(R, 'uma_keep'))
        os.makedirs(os.path.join(R, 'uma'))
        with open(os.path.join(R, 'uma', 'a.jsonl'), 'w', encoding='utf-8') as fh:
            fh.write(''.join(json.dumps(x) + '\n' for x in r2.values()))
        chk(stops(lambda: write_pick(ctx, toy_src, meta, pl, R, quiet), '다시 고른 것과 다르다'), '⑥ 음성: 기록이 바뀌어 다른 상이 이기면 멈춤')
        chk(stops(lambda: collect(ctx, toy_src, meta, pl, R, quiet), '고르기 뒤에 UMA 기록이 바뀌었다'), '⑥ 음성: 고른 뒤 기록이 바뀌면 회수하지 않는다')
        shutil.rmtree(os.path.join(R, 'uma'))
        os.rename(os.path.join(R, 'uma_keep'), os.path.join(R, 'uma'))
        # ⑦ 잡 고리
        pk = load_pick(ctx, meta, pl, R)
        jd = lambda j: os.path.join(R, 'jobs', j['dir'])
        def put(j, mode='conv'):
            txt = open(os.path.join(jd(j), j['input']), encoding='utf-8').read()
            with open(os.path.join(jd(j), j['out']), 'w', encoding='utf-8') as fh:
                fh.write(_fake_vc_text(txt, mode))
        nx = lambda: next_job(ctx, toy_src, meta, pl, pk, R, quiet)
        chk(stops(lambda: collect(ctx, toy_src, meta, pl, R, quiet), '기록이 없는 잡'), '⑦ 음성: 잡 기록이 없으면 회수하지 않는다')
        J = pk['jobs']
        n0 = nx()
        chk(n0['JOB'] == J[0]['job'] and n0['SEG'] == '1' and n0['BIN'] == 'pw' and re.fullmatch('[a-z0-9_]+', n0['PREFIX']) and re.fullmatch('[A-Za-z0-9_]+', n0['JOB']), '⑦ 첫 잡 — 가장 작은 셀 · 러너가 받는 이름 꼴')
        put(J[0], 'crash')
        os.makedirs(os.path.join(jd(J[0]), 'tmp'))
        n1 = nx()
        chk(n1['JOB'] == J[0]['job'] and n1['SEG'] == '2' and os.path.exists(os.path.join(jd(J[0]), 'vcrelax.out.seg1')) and not os.path.exists(os.path.join(jd(J[0]), 'tmp')), '⑦ 끊긴 조각은 .seg1 로 옮기고 스크래치를 지워 처음부터')
        put(J[0], 'oom')
        chk('메모리' in nx().get('STOP_WHY', ''), '⑦ 음성: 메모리 오류로 끝난 잡은 되풀이하지 않는다 (사용자 결정)')
        for j in J:
            put(j)
            chk(finalize(ctx, toy_src, meta, pk, R, j, quiet) == (0, 'ok'), f"⑦ {j['name']} ok")
        chk(nx() == {'JOB': ''} and len(load_jobs(ctx, meta, pk, R)) == 4, '⑦ 다 끝나면 다음 잡 없음')
        with open(os.path.join(jd(J[1]), J[1]['input']), 'a', encoding='utf-8') as fh:
            fh.write('\n')
        os.rename(os.path.join(R, 'jobs.jsonl'), os.path.join(R, 'jobs.keep'))
        chk(stops(lambda: [nx(), nx()], '계획과 다르다'), '⑦ 음성: 입력이 계획과 다르면 돌리지 않는다')
        open(os.path.join(jd(J[1]), J[1]['input']), 'w', encoding='utf-8').write(render_vc(ctx, src.atoms_of(J[1]['material_id']), J[1]['prefix'], os.path.join(R, 'jobs', 'pseudo'))[0])
        os.unlink(os.path.join(R, 'jobs.jsonl')) if os.path.exists(os.path.join(R, 'jobs.jsonl')) else None
        os.rename(os.path.join(R, 'jobs.keep'), os.path.join(R, 'jobs.jsonl'))
        # ⑧ 회수 · 판정 줄 · 내보내기 · G0 묶기
        chk('진행 중' in verdict(R), '⑧ 회수 전 — 진행 중')
        jl = open(os.path.join(R, 'jobs.jsonl'), encoding='utf-8').read()
        with open(os.path.join(R, 'jobs.jsonl'), 'w', encoding='utf-8') as fh:
            L = [json.loads(x) for x in jl.splitlines()]
            L[0].update(state='failed', energy=S.failed('시험', 'eV/cell'), result={})
            fh.write(''.join(json.dumps(x) + '\n' for x in L))
        chk(stops(lambda: collect(ctx, toy_src, meta, pl, R, quiet), 'ok 가 아닌 기준상') and '진행 중' in verdict(R), '⑧ 음성: 실패한 기준상이 있으면 회수표는 쓰되 멈춤 · 기준 채움이라 하지 않는다')
        open(os.path.join(R, 'jobs.jsonl'), 'w', encoding='utf-8').write(jl)
        collect(ctx, toy_src, meta, pl, R, quiet)
        v = verdict(R)
        chk(v.startswith('판정 S0-6 · S0-7 기준 채움 (UMA 155/155 · 미수렴 상 0 · vc-relax ok 4/4)'), '⑧ 판정 줄 — 기준 채움')
        open(os.path.join(R, 'STOPPED.txt'), 'w', encoding='utf-8').write('2026-12-23 시험 멈춤\n')
        chk('멈춤 (사용자 결정)' in verdict(R) and '시험 멈춤' in verdict(R), '⑧ 음성: STOPPED 가 있으면 멈춤이라 한다')
        os.unlink(os.path.join(R, 'STOPPED.txt'))
        X = os.path.join(tmp, 'out')
        export(ctx, R, X, quiet)
        chk(os.path.exists(os.path.join(X, 'jobs', J[0]['dir'], 'vcrelax.out.seg1.gz')) and not glob.glob(os.path.join(X, '**', '*.UPF'), recursive=True) and stops(lambda: export(ctx, R, X, quiet), '이미 있다'), '⑧ 내보내기 — 조각까지 gz · PP 안 실음 · 이미 있으면 멈춤')
        g, inp = run_g0(ctx, toy_src, X)
        de = {w['material_id']: w['alpha'] for w in pk['lp']['CuI']['winner']}
        dj = D._read_json(os.path.join(X, 'refs_collect', 'refs_dft.json'))['jobs']
        hand = src.e4['E4_CuI']['energy']['value'] - sum(a_ * (src.li2s_dft['energy_eV_fu'] if p_ == LI2S_ID else dj[p_]['energy_eV_fu']) for p_, a_ in de.items())
        chk(all('why' not in g['criteria'][k] for k in '123456') and abs(inp['E1_raw']['CuI']['dft']['value'] - hand) < 1e-8, '⑧ 회수 폴더 → gate_g0 — 여섯 기준 다 판독됨 · E1 (DFT) = 손 계산')
        chk(D._read_json(os.path.join(X, 'refs_collect', 'refs_uma.json'))['volume_guard'] == pk['volume_guard'], '⑧ 회수표에도 부피 규칙 (결정 id · 한계 · 뺀 상)')

        def g0_after(rel, edit):   # 회수 묶음의 JSON 하나를 고치고 지문까지 맞춘 뒤 g0 — 끝나면 되돌린다
            f_ = os.path.join(X, rel)
            was_ = open(f_, encoding='utf-8').read()
            d_ = json.loads(was_)
            edit(d_)
            D._write_json(f_, d_)
            D.resum(X)

            def back():
                open(f_, 'w', encoding='utf-8').write(was_)
                D.resum(X)
            return back
        for rel, edit, needle, what in (
                ('pick.json', lambda d: d.pop('volume_guard'), '다른 부피 규칙', '규칙 없이 고른 묶음'),
                ('pick.json', lambda d: d['volume_guard'].update(limits=[0.5, 2.0]), '다른 부피 규칙', '다른 한계로 고른 묶음'),
                ('pick.json', lambda d: d['volume_guard']['dropped'].append({'name': nm_b}), '다시 고른 것과 다르다', '뺀 상 목록이 기록과 다른 묶음'),
                ('pick.json', lambda d: d['lp']['Se']['winner'].pop(), '다시 고른 것과 다르다', '이긴 상이 기록과 다른 묶음'),
                ('refs_collect/refs_uma.json', lambda d: d['lp']['Se']['winner'].pop(), '다시 고른 것과 다르다', '회수표의 이긴 상이 다른 묶음')):
            back = g0_after(rel, edit)
            chk(stops(lambda: run_g0(ctx, toy_src, X), needle), f'⑧ 음성: {what}이면 판정하지 않는다 (g0 은 기록에서 같은 규칙으로 다시 고른다)')
            back()
        chk(run_g0(ctx, toy_src, X)[1]['E1_raw'] == inp['E1_raw'], '⑧ 되돌리면 다시 같은 판정 재료')
        chk(all(v_ == '구조 통과' for v_ in g0_structure(ctx, src).values()), '⑧ 계산 전 구조 검사 — 여섯 기준 통과')
        rv = {role: {'geometry_hash': x['geometry_hash'], 'unit_forces': 'eV/Å', 'F_uma': x['F_dft']} for role, x in src.reverse.items()}
        rv['E4_Se'] = dict(rv['E4_Se'], geometry_hash='0' * 64)
        chk(stops(lambda: assemble_g0(ctx, src, rv, {}, {}), '다른 구조'), '⑧ 음성: 다른 구조의 UMA 힘은 묶지 않는다')
        dj2 = copy.deepcopy(dj)
        dj2[hard]['state'] = 'flagged'
        rv['E4_Se'] = dict(rv['E4_Se'], geometry_hash=src.reverse['E4_Se']['geometry_hash'])
        chk(stops(lambda: assemble_g0(ctx, src, rv, pk['lp'], dj2), 'ok 가 아니다'), '⑧ 음성: 표지가 붙은 DFT 기준상으로 E1 을 만들지 않는다')
        s3 = copy.copy(src)
        s3.e3 = copy.deepcopy(src.e3)
        z = s3.e3['Zr']
        z['uma']['uma_escape_hops'] = [h for h in z['uma']['uma_escape_hops'] if (h['from'], h['to']) != (z['from'], z['to'])]
        chk(stops(lambda: assemble_g0(ctx, s3, rv, pk['lp'], dj), '하나로 못 찾았다'), '⑧ 음성: UMA 탈출 홉 목록에 DFT NEB 홉이 없으면 묶지 않는다')
        pp = os.path.join(X, 'refs_plan.json')
        was = open(pp, encoding='utf-8').read()
        D._write_json(pp, dict(json.loads(was), note='x'))
        D.resum(X)
        chk(stops(lambda: run_g0(ctx, toy_src, X), '다시 만든 계획과 다르다'), '⑧ 음성: 지문은 맞아도 다른 계획의 회수 폴더면 판정하지 않는다')
        open(pp, 'w', encoding='utf-8').write(was)
        D.resum(X)
        with open(os.path.join(X, 'refs_collect', 'refs_dft.json'), 'a', encoding='utf-8') as fh:
            fh.write(' ')
        chk(stops(lambda: run_g0(ctx, toy_src, X), 'SHA256SUMS 와 다르다'), '⑧ 음성: 회수 폴더의 파일이 바뀌면 판정하지 않는다')
        # ⑨ CLI
        import contextlib
        import io
        def cli(*a):
            b = io.StringIO()
            with contextlib.redirect_stdout(b), contextlib.redirect_stderr(b):
                rc = main(list(a))
            return rc, b.getvalue()
        sl, ph = ['--expect-seal', ctx['seal']], canon_sha(plan)
        rc, o = cli('dft-plan', *sl, '--expect-plan', ph)
        chk(rc == 0 and ph in o and cli('dft-plan', *sl, '--expect-plan', '0' * 64)[0] == 2 and cli('dft-plan', '--expect-seal', '0' * 64)[0] == 2, '⑨ dft-plan — 해시를 찍고 · 다른 해시 · 다른 봉인은 rc 2')
        rc, o = cli('dft-next', *sl, '--run', R, '--expect-plan', ph)
        chk(rc == 0 and o.strip() == 'JOB=' and cli('dft-check', *sl, '--run', R, '--job', J[0]['job'])[0] == 0 and cli('dft-check', *sl, '--run', R, '--job', 'VC_x')[0] == 2, '⑨ dft-next · dft-check 종료 코드')
        rc, o = cli('status', *sl, '--run', R, '--write-verdict')
        chk(rc == 0 and open(os.path.join(R, 'verdict.txt'), encoding='utf-8').read() == o and not re.search(r'eV|-\d+\.\d{3}', o), '⑨ status — 판정 줄에 에너지 값이 없다')
        chk(cli('g0', *sl, '--structure')[0] == 0 and cli('g0', *sl)[0] == 2 and cli('dft-cost', *sl, '--run', R)[1].strip() == 'USED_S=0', '⑨ g0 --structure · 회수 폴더 없이 g0 은 거부 · dft-cost')
        # ⑩ 진짜 기록 (12-24 kgy 에서 멈춘 회수 폴더) — 이름만 본다 · 규칙이 없으면 그날 멈춘 자리가 그대로 나온다
        raw = os.path.join(S.ROOT, RAW_STOPPED)
        m1, p1 = load_run(ctx, raw, canon_sha(plan))
        r1 = load_uma(ctx, m1, p1, raw)
        got = make_pick(ctx, src, m1, p1, r1)
        chk(len(r1) == 155 and [j['name'] for j in got['jobs']] == ['ZrS2__mp-1186', 'Li2Se__mp-2286', 'LiI__mp-570935', 'Li3CuS2__mp-1177695'] and _names(got['volume_guard']['dropped']) == ['I__mp-639751'],
            '⑩ 진짜 UMA 기록 155 — 벌어진 요오드 하나를 빼고 vc-relax 넷 (ZrS₂ · Li₂Se · LiI · Li₃CuS₂)')
        try:
            VOL_GUARD['limits'] = (0.0, math.inf)
            chk(stops(lambda: make_pick(ctx, src, m1, p1, r1), 'Cu__mp-30 은 vc-relax 입력을 안 만든다'), '⑩ 음성: 규칙을 풀면 12-24 kgy 와 같은 자리에서 멈춘다')
        finally:
            VOL_GUARD.update(keep_vg)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"selftest {res[1]}/{res[0]} {'통과' if res[0] == res[1] else '실패'} ({time.monotonic() - t_start:.0f} s)")
    return 0 if res[0] == res[1] else 1


if __name__ == '__main__':
    sys.exit(main())
