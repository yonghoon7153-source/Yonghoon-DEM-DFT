#!/usr/bin/env python3
"""Li₂S 양극 도핑 1 단계 — UMA 거르기 구동기 (새 도펀트 27 + 내부 대조 2 · 배치 33,224 · GPU 한 장).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 카드 db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json §2 · §4 · §12 ·
 상한 D-2026-12-28-li2s-stage1-uma-cap · 부피 규칙 D-2026-12-24-li2s-stage0-volume-guard · 등록 db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json)

  python3 tools/doping/li2s_stage1.py --selftest
  python3 tools/doping/li2s_stage1.py plan   --expect-seal <봉인> [--expect-plan H]              (검사 · CPU)
  python3 tools/doping/li2s_stage1.py init   --expect-seal <봉인> --expect-plan H --run R
  python3 tools/doping/li2s_stage1.py left   --expect-seal <봉인> --run R                        → '<단계> <남은 과제>' (다 끝나면 'END 0')
  python3 tools/doping/li2s_stage1.py work   --expect-seal <봉인> --run R --shard i/n            [GPU · UMA]
  python3 tools/doping/li2s_stage1.py export --expect-seal <봉인> --run R --out DIR
  python3 tools/doping/li2s_stage1.py read   --expect-seal <봉인> --raw DIR --out F              (저장소에서 · 순위까지)

하는 일 (결정은 카드 · 봉인 매니페스트 · 등록에 있다 — 여기서 새로 정하지 않는다). 단계는 앞이 다 끝나야 다음이 열린다:
  U  대조 (무도핑 · 0 단계의 C* 넷을 이상 자리에서 다시 이완) → 기준상 (32 원소 계 · 셀 + 이온) → 배치 전부 (고정 3×3×3 셀 · 작은 묶음부터)
  R  묶음마다 C* (표지 없는 최저) → 공공마다 가장 먼 자리로 풀어낸 상태
  N  경로 — 탈출 (첫 → 둘째 껍질 · 전부) · 첫 껍질 안 (4a · 4b 만 · 기록만) · 먼 (풀어낸 상태에서) — 끝점 이완 → CI-NEB
  B  4×4×4 — Zr (낮은 상태) 의 C* · 풀어낸 상태 · 경로 → G4 문턱을 넘으면 순위 대상 전부에서 그 양을 다시 · 응력 표지 (G3) 가 붙은 상태는 E1 을 다시
  시간: 이 구동기가 GPU 를 쥔 구간의 합집합 (두 조각이 겹치면 한 번) 이 72 시간에 닿으면 새 과제를 시작하지 않고 끝 코드 5 로 나온다 (사용자 결정).
  끝 코드: 0 이번에 할 것을 다 함 · 3 멈춤 (사용자 결정) · 4 메모리 부족으로 미룬 과제가 있다 (한 조각으로 다시) · 5 시간 상한 · 6 잠깐 멈춤 (R/STOP).
  기록은 한 줄씩 (flush · fsync) — 다시 붙으면 있는 기록을 건너뛴다. 미수렴 · 자리 바뀜도 기록이다 (다시 안 돈다 · 그 묶음은 카드대로 보류).

⛔ 이 도구가 못 하는 것
  · UMA 가 맞는지 모른다 (0 단계 G0 가 본 네 셀 밖의 원소는 DFT 로 안 봤다) · 전역 최소를 보증하지 않는다 (E2 > 0 이면 '검색 불완전' 표지).
  · GPU 가 비었는지 보지 않는다 (러너 몫) · 다른 기계에서 쓴 시간을 모른다 (이 계산은 한 기계에서만 돈다).
  · 부피가 비슷한 채 다른 구조로 바뀐 기준상은 못 잡는다 (부피 규칙의 한계 그대로) · 미수렴 상은 아래 한계로만 본다.
  · 협동 이동 · 다른 산화수 · 다른 보상 (Li 침입 · 전자) 은 보지 않는다 (카드 §12 못_하는_것).
  · selftest 는 장난감 계산기 위에서 돈다 — 실제 UMA 수치 · 메모리 · 속도는 못 본다.
"""
from __future__ import annotations

import argparse
import copy
import glob
import gzip
import hashlib
import json
import math
import os
import pickle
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
import li2s_stage0_refs as F  # noqa: E402
import li2s_screen as S  # noqa: E402
import li2s_orbits as O  # noqa: E402

warnings.filterwarnings('ignore', message='logm result may be inaccurate')
Stop = D.Stop
TOOL_SHA16 = S._sha256_file(os.path.abspath(__file__))[:16]


class Cap(RuntimeError):
    """시간 상한 — 새 과제를 시작하지 않는다 (사용자 결정)."""


class Paused(RuntimeError):
    """사용자가 잠깐 멈춤 (R/STOP) 을 눌렀다."""


# ---------------------------------------------------------------- 박아 둔 것 (등록 · 원장과 같은 수)
CAP = {'decision': 'D-2026-12-28-li2s-stage1-uma-cap', 'hours': 72}
SRC = {'S0': F.SRC['S0'], 'MP': F.SRC['MP'],
       'S03': ('db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03', 'dea09f578c2b0362de7c2ab61afc040f690ccc383322983b9ee532a3a59a2778')}
G0_FILE = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/g0/g0_verdict.json', '4c6be99fd3131c99788a0bb51652a60259f4ba1aeaefca08fcab31d5bf13e17f')
G1_FILE = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/g1/g1_verdict.json', 'c29c2d2966cb1eafcb0ecb1a3f32607705ba63aa32468176e696b6b3a8e639e9')
N_NEW = 33224                                  # 카드 §12 배치 합계
REFS = {'Se': 'Se_4a', 'CuI': 'Cu+I_8c+4a', 'Zr8c': 'Zr_8c', 'Zr4b': 'Zr_4b'}   # 0 단계 묶음 이름 → 이 도구의 이름 (<원소>_<자리>)
SAME_EV = D.SP_RELAX_TOL_EV                    # 대조 — 0 단계와 같은 계산기인지 (eV/셀)
KEEP_EV = 0.30                                 # 올릴 때 좌표를 남기는 창 (묶음 최저에서 · eV/셀) — 에너지 · 응력은 전부 올린다
STAGES = ('U', 'R', 'N', 'B')
SCHEMA = {'plan': 'li2s_s1_plan/v1', 'rec': 'li2s_s1_rec/v1', 'meta': 'li2s_s1_run/v1', 'out': 'li2s_s1_rank/v1'}
KINDS = ('escape', 'first_shell', 'far')


def _orbit_xv(oid):
    """정본 궤도 이름 '<묶음>|n<크기>|X<…>|V<…>' → (x, v) 자리 번호."""
    X, V = oid.split('|')[2:4]
    f = lambda t: () if t[1:] == '-' else tuple(int(i) for i in t[1:].split('.'))
    return f(X), f(V)


# ---------------------------------------------------------------- 명단 · 셀
def roster(ctx):
    """봉인 매니페스트의 명단 → {이름: 묶음}. 이름 = <원소>_<자리>."""
    out = {}
    for r in ctx['m']['enumeration']['roster']:
        pair = r['element'] == 'Cu+I'
        out[f"{r['element']}_{r['site']}"] = {'el': r['element'], 'group': r['group'], 'site': r['site'], 'kv': int(r['k_V']), 'n': int(r['n_searched']),
                                              'dopant': 'Cu' if pair else r['element'], 'anion': 'I' if pair else None}
    return out


class Sys:
    """묶음 하나 × 셀 크기 하나 (프리미티브 n×n×n · 봉인 host.uma 격자)."""

    def __init__(self, ctx, key, row, n=3):
        kind = '8c' if row['anion'] else row['site']
        self.ctx, self.key, self.row, self.n = ctx, key, row, n
        self.fam = O.Family(S._cell(n), kind, row['kv'], anion=bool(row['anion']))
        self.comp = {'Li': 2 * n ** 3 - row['kv'] - (kind == '8c'), 'S': n ** 3 - (kind == '4a') - bool(row['anion'])}
        for e in (row['dopant'], row['anion']):
            if e:
                self.comp[e] = self.comp.get(e, 0) + 1

    def build(self, x, v):
        at, smap = O.build_atoms(self.fam, x, v, self.ctx['a_uma'], self.row['dopant'], anion=self.row['anion'])
        if D.composition(at.get_chemical_symbols()) != self.comp:
            raise Stop(f'{self.key}: 만든 셀의 조성이 명단과 다르다')
        if self.n == 3 and not np.allclose(at.cell.array, self.ctx['cell_A'], atol=1e-9, rtol=0):
            raise Stop(f'{self.key}: 만든 셀이 봉인 host.uma 3×3×3 과 다르다')
        return at, [tuple(s) for s in smap]

    def site(self, pos, smap, syms):
        dop = [i for i, s in enumerate(syms) if s not in ('Li', 'S')]
        return S.site_check(np.asarray(pos, float), S._cell(self.n), self.ctx['a_uma'], smap, dop, symbols=syms,
                            cell_A=S._cell(self.n).L * (self.ctx['a_uma'] / 4.0))

    def relax(self, calc, x, v, start=None):
        """고정 셀 이완 → 기록 조각. start = 시작 좌표 (없으면 이상 자리)."""
        at, smap = self.build(x, v)
        if start is not None:
            at.positions = np.asarray(start, float)
        return self.relax_atoms(calc, at, smap)

    def relax_atoms(self, calc, at, smap):
        t0 = time.monotonic()
        rr = S.uma_relax(at, calc, fmax=self.ctx['fmax'], steps=self.ctx['steps'], cell_filter=False)
        pos, syms = D._round_pos(at.positions), at.get_chemical_symbols()
        sc = self.site(pos, smap, syms)
        en = D._clean_tv(S.apply_site_check(rr['energy'], sc))
        return {'state': en['status'], 'energy': en, 'converged': bool(rr['converged']), 'moved': bool(sc['reconstructed']),
                'why': [str(r)[:160] for r in sc.get('reasons', [])][:4], 'n_steps': int(rr['n_steps']), 'fmax_final': D._fin(rr.get('fmax_final')),
                'stress_GPa': D._fin_mat(rr.get('stress_GPa')), 'positions_A': pos, 'wall_s': round(time.monotonic() - t0, 3)}


# ---------------------------------------------------------------- 0 단계 원자료 · 기준상
class Sources:
    """박아 둔 지문으로 여는 0 단계 원자료 — MP 껍질 구조 · 기준 넷의 C* · E2 · E3."""

    def __init__(self, ctx, root=None):
        self.ctx, self.root, self.sums = ctx, root or S.ROOT, {}
        for key, (rel, pin) in SRC.items():
            p = os.path.join(self.root, rel, 'SHA256SUMS')
            if not os.path.isfile(p) or S._sha256_file(p) != pin:
                raise Stop(f'{rel}/SHA256SUMS 가 없거나 박아 둔 지문과 다르다 — 다른 원자료라 쓰지 않는다')
            self.sums[key] = {q[2:] if q.startswith('./') else q: h for h, q in
                              (ln.rstrip('\n').split('  ', 1) for ln in open(p, encoding='utf-8'))}
        self.phases = self._phases()
        self.refs = self._refs()

    def path(self, key, rel):
        p = os.path.join(self.root, SRC[key][0], rel)
        if self.sums[key].get(rel) is None or not os.path.isfile(p) or S._sha256_file(p) != self.sums[key][rel]:
            raise Stop(f'{SRC[key][0]}/{rel} 가 SHA256SUMS 와 다르다 (또는 없다)')
        return p

    def _phases(self):
        """봉인된 원소 계 32 의 껍질 상 전부 → {mp-id: 상}. 명단 · 조성은 매니페스트 · 파일과 맞아야 한다."""
        from ase.io import read
        shell, snap = D._read_json(self.path('MP', 'mp/manifest_shell.json')), self.ctx['m']['mp_snapshot']
        if S._sha256_file(self.path('MP', 'mp/manifest_shell.json')) != snap['manifest_shell_sha256']:
            raise Stop('MP 껍질 목록이 봉인 매니페스트가 묶은 것과 다르다')
        out = {}
        for cs in sorted({chemsys(r) for r in roster(self.ctx).values()}):
            sel = shell['chemsys'][cs]['selected']
            if sorted(x['material_id'] for x in sel) != sorted(snap['entries'][cs]['selected']):
                raise Stop(f'{cs}: 껍질 명단이 봉인 매니페스트와 다르다')
            for x in sel:
                pid = x['material_id']
                if pid in out:
                    out[pid]['chemsys'].append(cs)
                    continue
                counts = S._mp_strict_formula_counts(x['formula_pretty'])
                if not counts:
                    raise Stop(f"{pid}: 화학식 {x['formula_pretty']!r} 를 못 센다")
                g = math.gcd(*counts.values())       # MP 는 Cl2 · Li2O2 처럼 안 줄인 꼴로도 적는다 — 가장 작은 정수비로 센다
                counts = {e: c // g for e, c in counts.items()}
                comp = D.composition(read(self.path('MP', x['xyz_file']), format='extxyz').get_chemical_symbols())
                nat = sum(comp.values())
                n = nat // sum(counts.values())
                if comp != {e: c * n for e, c in counts.items()}:
                    raise Stop(f'{pid}: 구조의 조성이 화학식의 정수 배가 아니다')
                out[pid] = {'id': pid, 'formula': x['formula_pretty'], 'name': f"{x['formula_pretty']}__{pid}", 'counts': counts, 'nat': nat, 'n_fu': n,
                            'file': x['xyz_file'], 'file_sha256': self.sums['MP'][x['xyz_file']], 'chemsys': [cs]}
        if out.get(F.LI2S_ID, {}).get('formula') != F.LI2S:
            raise Stop(f'껍질에 {F.LI2S} {F.LI2S_ID} 가 없다')
        return out

    def atoms_of(self, pid):
        from ase.io import read
        at = read(self.path('MP', self.phases[pid]['file']), format='extxyz')
        at.calc, at.info = None, {'material_id': pid}
        return at

    def _refs(self):
        """0 단계 기준 (Se · Cu/I · Zr 두 상태) 의 3×3×3 값 → {이름: C* 기록 · E2 · E3}. 'undoped' 는 C* 기록만."""
        want, recs = {f: None for f in list(REFS) + ['undoped']}, {}
        for f in want:
            want[f] = D._read_json(self.path('S0', f'picks/forward/{f}_cstar.json' if f != 'undoped' else 'picks/forward/undoped.json'))
        for ln in gzip.open(self.path('S0', 'uma/enum_records.jsonl.gz'), 'rt', encoding='utf-8'):
            r = json.loads(ln)
            if r['family'] in want and r['orbit_id'] == want[r['family']]['orbit_id']:
                recs[r['family']] = r
        e2 = D._read_json(self.path('S0', 'picks/e2.json'))['families']
        e3 = D._read_json(self.path('S03', 'neb_collect/e3.json'))['families']
        out = {}
        for f, row in want.items():
            r = recs.get(f)
            if r is None or r['state'] != 'ok' or r['manifest_sha256'] != self.ctx['seal'] or r['positions_A'] != row['positions_A']:
                raise Stop(f'{f}: 0 단계 배치 기록과 고르기의 C* 가 맞지 않는다')
            d = {'orbit': r['orbit_id'], 'energy': r['energy'], 'stress_GPa': r['stress_GPa'], 'positions_A': r['positions_A']}
            if f in e2:
                if e2[f]['cstar_orbit'] != d['orbit'] or e3[f]['cstar_orbit'] != d['orbit']:
                    raise Stop(f'{f}: 0 단계 E2 · E3 의 C* 가 고르기와 다르다')
                hops = [p['hop_id'] for p in e3[f]['paths'] if p['kind'] == 'escape']
                d.update(E2=e2[f]['E2'], E3_escape_min=e3[f]['E3_escape_min'], E3_far_KRA=e3[f]['E3_far_KRA'], hops=hops)
            out[REFS.get(f, f)] = d
        return out


def chemsys(row):
    return '-'.join(sorted({'Li', 'S', row['dopant']} | ({row['anion']} if row['anion'] else set())))


# ---------------------------------------------------------------- 계획
def make_plan(ctx, src, n_new=N_NEW):
    """과제 U 의 차례 · 상 · 기준 → 계획 (소수 없음). R · N · B 과제는 U 의 기록에서 규칙으로 나온다."""
    rows = roster(ctx)
    new = sorted((k for k in rows if rows[k]['group'] != 'ref'), key=lambda k: (rows[k]['n'], list(rows).index(k)))
    orbits = {}
    for k in new:
        exp = S.expected_orbits_for_family(rows[k]['site'], rows[k]['kv'])
        if len(exp) != rows[k]['n']:
            raise Stop(f"{k}: 열거 {len(exp)} 개 ≠ 봉인 명단 {rows[k]['n']}")
        orbits[k] = hashlib.sha256('\n'.join(exp).encode()).hexdigest()[:16]
    total = sum(rows[k]['n'] for k in new)
    if total != n_new:
        raise Stop(f'배치 합계 {total} ≠ 카드 {n_new}')
    st = D.neb_settings(ctx)
    ph = sorted(src.phases.values(), key=lambda p: (-p['nat'], p['id']))
    return {'schema': SCHEMA['plan'], 'manifest_sha256': ctx['seal'], 'cap': CAP, 'volume_guard': {'decision': F.VOL_GUARD['decision'], 'limits': ['1/1.5', '1.5']},
            'families': [{'key': k, 'group': rows[k]['group'], 'site': rows[k]['site'], 'k_V': rows[k]['kv'], 'n': rows[k]['n'], 'orbits': orbits[k]} for k in new],
            'n_configs': total, 'phases': [[p['id'], p['nat'], p['file_sha256'][:16]] for p in ph], 'controls': ['undoped'] + sorted(REFS.values()),
            'phases_of': {cs: sorted(p['id'] for p in ph if cs in p['chemsys']) for cs in sorted({c for p in ph for c in p['chemsys']})},
            'neb': {k: str(st[k]) for k in ('spring_eV_A2', 'fmax_eV_A', 'steps', 'band_fmax_eV_A', 'n_images_total', 'D01', 'D02', 'D03', 'D04')},
            'relax': {'fmax_eV_A': str(ctx['fmax']), 'steps': ctx['steps']},
            'rules': {'same_eV': str(SAME_EV), 'li2s_tol_eV': str(F.LI2S_TOL_EV), 'fail_margin_eV_atom': str(F.FAIL_MARGIN_EV_ATOM), 'big_cell': 4},
            'sources': {k: list(v) for k, v in SRC.items()}}


def plan_line(plan):
    return (f"1 단계 — 묶음 {len(plan['families'])} · 배치 {plan['n_configs']:,} · 기준상 {len(plan['phases'])} (원자 {sum(p[1] for p in plan['phases']):,}) · "
            f"대조 {len(plan['controls'])} · 상한 {plan['cap']['hours']} 시간 · 계획 {F.canon_sha(plan)[:12]}…")


# ---------------------------------------------------------------- 시간 (GPU 를 쥔 구간의 합집합)
class Clock:
    """프로세스마다 파일 하나 (시작 · 마지막 · 초). tick 은 과제마다 — 갑자기 죽으면 많아야 그 과제의 시간을 놓친다."""

    def __init__(self, R, shard):
        self.R, self.t0 = R, time.time()
        self.p = os.path.join(R, 'clock', f"{int(self.t0)}_{shard.replace('/', 'of')}_{os.getpid()}.txt")
        self.tick()

    def tick(self):
        with open(self.p + '.tmp', 'w', encoding='utf-8') as fh:
            fh.write(f'{self.t0:.0f} {time.time():.0f}\n')
        os.replace(self.p + '.tmp', self.p)


def segments(R):
    return sorted([float(t) for t in open(p, encoding='utf-8').read().split()] for p in glob.glob(os.path.join(R, 'clock', '*.txt')))


def used_s(R):
    """clock/ 의 구간들을 합집합으로 → 초."""
    tot, end = 0.0, -math.inf
    for a, b in segments(R):
        if b > end:
            tot += b - max(a, end)
            end = b
    return tot


# ---------------------------------------------------------------- 실행 폴더 · 기록
def init_run(ctx, plan, R, log=print):
    for fn in ('run_meta.json', 'neb_meta.json', 'dft_meta.json', 'refs_meta.json', 'gap_meta.json'):
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{D._rel(R)} 는 다른 단계의 실행 폴더다 ({fn}) — 섞지 않는다')
    want = {'schema': SCHEMA['meta'], 'manifest_sha256': ctx['seal'], 'plan_sha256': F.canon_sha(plan)}
    mp = os.path.join(R, 'stage1_meta.json')
    for d in ('rec', 'clock', 'log'):
        os.makedirs(os.path.join(R, d), exist_ok=True)
    if os.path.exists(mp):
        old = D._read_json(mp)
        if any(old.get(k) != v for k, v in want.items()):
            raise Stop(f'{D._rel(R)} 는 다른 봉인 · 계획으로 만든 폴더다 — 섞지 않는다')
        heal(R, log)
        return 'exists'
    D._write_json(os.path.join(R, 'stage1_plan.json'), plan)
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


def heal(R, log=print):
    """끊길 때 반쯤 쓰인 마지막 줄만 떼어 .torn 에 남긴다 (러너가 시작할 때 — 도는 조각이 없을 때만)."""
    for p in sorted(glob.glob(os.path.join(R, 'rec', '*.jsonl'))):
        raw = open(p, 'rb').read()
        if raw and not raw.endswith(b'\n'):
            k = raw.rfind(b'\n') + 1
            with open(p + '.torn', 'ab') as fh:
                fh.write(raw[k:] + b'\n')
            with open(p, 'r+b') as fh:
                fh.truncate(k)
            log(f'  {os.path.basename(p)}: 반쯤 쓰인 마지막 줄을 떼었다 — 그 과제는 다시 돈다')


class Run:
    """봉인 · 계획 · 기록 → 다음 과제 · 고르기 · E1 · E2 · E3 · G3 · G4. 기록만 있으면 어디서나 같은 답이 나온다 (기계 · 저장소)."""

    def __init__(self, ctx, src, plan, R=None, recs=None):
        self.ctx, self.src, self.plan, self.R = ctx, src, plan, R
        self.sha, self.rows, self.fams = F.canon_sha(plan), roster(ctx), {f['key']: f for f in plan['families']}
        self._sys, self.rec, self._memo = {}, {}, {}
        self.dec = ctx['dec']
        for r in (read_recs(R) if recs is None else recs):
            self.add(r)

    def add(self, r):
        t = r.get('task')
        if r.get('schema') != SCHEMA['rec'] or r.get('plan') != self.sha[:16] or not isinstance(t, str):
            raise Stop(f'기록 {t!r} 이 이번 봉인 · 계획의 것이 아니다')
        if t in self.rec:
            raise Stop(f'{t} 기록이 두 번 있다 — 섞지 않는다')
        if 'energy' in r:
            try:
                S.check(r['energy'])
            except S.TypedError as e:
                raise Stop(f'{t}: 에너지 형식 — {e}')
            if r['energy']['status'] != r.get('state'):
                raise Stop(f'{t}: 상태와 에너지 표지가 다르다')
        self.rec[t] = r
        self._memo.clear()

    def memo(self, key, fn):
        if key not in self._memo:
            self._memo[key] = fn()
        return self._memo[key]

    def sys(self, key, n=3):
        if (key, n) not in self._sys:
            self._sys[key, n] = Sys(self.ctx, key, self.rows[key], n)
        return self._sys[key, n]

    # -- 과제
    def tasks_U(self):
        out = ['host:' + F.LI2S] + ['ctl:' + c for c in self.plan['controls']] + ['phase:' + p[0] for p in self.plan['phases']]
        for f in self.plan['families']:
            out += [f"cfg:{f['key']}:{o}" for o in S.expected_orbits_for_family(f['site'], f['k_V'])]
        return out

    def vac_keys(self):
        return [k for k, f in self.fams.items() if f['k_V'] >= 1]

    def tasks_R(self, keys=None, n=3):
        return [f'rel:{k}@{n}:{w}' for k in (self.vac_keys() if keys is None else keys) if self.base(k, n) for w in self.base(k, n)['v']]

    def tasks_N(self, keys=None, n=3, kinds=KINDS):
        return [p['task'] for k in (self.vac_keys() if keys is None else keys) if self.base(k, n) for p in self.paths(k, n) if p['kind'] in kinds]

    def tasks_B(self):
        """4×4×4 — 앞의 것이 끝나야 뒤의 것이 정해진다 (끝난 데까지만 준다)."""
        z = self.probe()
        out = [f'cs:{k}@4' for k in dict.fromkeys(([z] if z else []) + self.stressed())]
        if any(t not in self.rec for t in out) or not z:
            return out
        out += self.tasks_R([z], 4)
        if any(t not in self.rec for t in out):
            return out
        out += self.tasks_N([z], 4, ('escape', 'far'))
        if any(t not in self.rec for t in out):
            return out
        redo = set(self.g4()['redo_at_444'])
        if redo:
            keys = self.targets()
            out += [t for t in (f'cs:{k}@4' for k in keys) if t not in out]
            if all(t in self.rec for t in out):
                out += self.tasks_R(keys, 4)
            if redo & {'dE3', 'far_KRA'} and all(t in self.rec for t in out):
                out += self.tasks_N(keys, 4, ('escape', 'far') if 'dE3' in redo else ('far',))
        return out

    def left(self):
        """→ (단계 · 그 단계의 과제 전부 · 아직 기록이 없는 것). 다 끝났으면 ('END', [], [])."""
        for st in STAGES:
            ts = getattr(self, 'tasks_' + st)()
            todo = [t for t in ts if t not in self.rec]
            if todo:
                return st, ts, todo
        return 'END', [], []

    # -- 상태 (C*)
    def pick(self, key):
        """3×3×3 배치 기록 → pick_cstar (봉인 열거와 대조 · 하나라도 빠지거나 미수렴이면 C* 없음 → 그 상태는 보류)."""
        def go():
            pre = f'cfg:{key}:'
            cfg = [{'orbit_id': o, 'energy': self.rec[pre + o]['energy']} for o in S.expected_orbits_for_family(self.rows[key]['site'], self.rows[key]['kv'])
                   if pre + o in self.rec]
            return S.pick_cstar(cfg, family=(self.rows[key]['site'], self.rows[key]['kv']))
        return self.memo(('pick', key), go)

    def base(self, key, n=3):
        """C* (n = 3: 고른 것 · 기준은 0 단계 것 / n = 4: 심어서 이완한 것) → {orbit x v energy stress positions} · 없으면 None."""
        if n == 3:
            if key in self.src.refs:
                r = self.src.refs[key]
                oid = r['orbit']
            else:
                p = self.pick(key)
                if not p['cstar']:
                    return None
                oid = p['cstar']['orbit_id']
                r = self.rec[f'cfg:{key}:{oid}']
            x, v = _orbit_xv(oid)
        else:
            r = self.rec.get(f'cs:{key}@{n}')
            if r is None or r['state'] != 'ok':
                return None
            oid, x, v = r['orbit'], tuple(r['X']), tuple(r['V'])
        return {'orbit': oid, 'x': x, 'v': v, 'energy': r['energy'], 'stress_GPa': r['stress_GPa'], 'positions_A': r.get('positions_A')}

    def embedded(self, key, n):
        """C* 의 배치를 n×n×n 에 심은 자리 (카드 §4 G4 · D12)."""
        b = self.base(key, 3)
        _, x, v, info = O.embed(self.sys(key).fam, b['x'], b['v'], S._cell(n), beyond=S.need(self.dec, 'D12'))
        return tuple(int(i) for i in x), tuple(int(i) for i in v), info

    def far(self, key, n, w):
        b = self.base(key, n)
        return O.far_site(self.sys(key, n).fam, b['x'], b['v'], w, a_conv=self.ctx['a_uma'])

    # -- E2
    def e2(self, key, n=3):
        b, row = self.base(key, n), self.rows[key]
        if row['kv'] == 0:
            return {'E2': S.undefined('공공이 없는 셀 — E2 정의 안 됨', 'eV')}
        if key in self.src.refs and n == 3:
            return {'E2': self.src.refs[key]['E2']}
        if b is None:
            return {'E2': S.failed('C* 가 없다', 'eV')}
        rel = [self.rec.get(f'rel:{key}@{n}:{w}') for w in b['v']]
        if any(r is None for r in rel):
            return {'E2': S.failed('풀어낸 상태가 덜 끝났다', 'eV')}
        return S.e2_record(b['energy'], [{'w': r['w'], 'orbit_id': r['orbit'], 'energy': r['energy']} for r in rel], row['kv'])

    # -- E3
    def paths(self, key, n=3):
        """C* 의 탈출 · 첫 껍질 안 홉 + 풀어낸 승자에서 먼 홉 → 경로 목록 (카드 §2 E3)."""
        def go():
            b, sy = self.base(key, n), self.sys(key, n)
            fam, cu = sy.fam, S.need(self.dec, 'D04') if sy.fam.k_x else None
            esc = O.escape_hops(fam, b['x'], b['v'], cu_i_escape=cu)
            if n == 3:
                exp = S.expected_escape_hops_for_orbit(b['orbit'], self.rows[key]['site'], self.rows[key]['kv'], self.dec)
                if [D._hop_id(h) for h in esc] != exp['hop_ids']:
                    raise Stop(f'{key}: 탈출 홉이 판독기의 홉 목록과 다르다')
            try:
                first = O.first_shell_hops(fam, b['x'], b['v'])
            except O.Undefined:
                first = []
            out = [('escape', h, None, 'initial') for h in esc] + [('first_shell', h, None, 'initial') for h in first]
            win = self.e2(key, n).get('released_winner')
            if win:
                r = self.rec[f"rel:{key}@{n}:{win['w']}"]
                fh = O.far_hop(fam, tuple(r['X']), tuple(r['V']), int(r['to']), a_conv=self.ctx['a_uma'])
                out.append(('far', fh, win['w'], 'final' if fh['d_to_A'] < fh['d_from_A'] - 1e-9 else 'initial'))
            return [{'task': f'neb:{key}@{n}:{kind}:{D._hop_id(h)}', 'kind': kind, 'hop_id': D._hop_id(h), 'from': int(h['from']), 'to': int(h['to']),
                     'w': w, 'near': near, 'multiplicity': int(h.get('multiplicity', 1))} for kind, h, w, near in out]
        return self.memo(('paths', key, n), go)

    def e3(self, key, n=3):
        """→ {'E3_escape_min', 'E3_far_KRA', 'escape_present', 'escape_hop_ids'}."""
        if key in self.src.refs and n == 3:
            r = self.src.refs[key]
            return {'E3_escape_min': r['E3_escape_min'], 'E3_far_KRA': r['E3_far_KRA'], 'escape_present': bool(r['hops']), 'escape_hop_ids': r['hops']}
        if self.base(key, n) is None:
            bad = S.failed('C* 가 없다', 'eV')
            return {'E3_escape_min': bad, 'E3_far_KRA': bad, 'escape_present': None, 'escape_hop_ids': None}
        ps = self.paths(key, n)
        ids = [p['hop_id'] for p in ps if p['kind'] == 'escape']
        prof = {p['task']: self.rec[p['task']]['profile'] for p in ps if p['task'] in self.rec}
        esc = [dict(prof[p['task']], hop_id=p['hop_id']) for p in ps if p['kind'] == 'escape' and p['task'] in prof]
        far = next((prof[p['task']] for p in ps if p['kind'] == 'far' and p['task'] in prof), None)
        if far is None:
            far = {'KRA': S.failed('먼 경로가 없다', 'eV'), 'asym_eV': None}
        s = S.e3_summary(esc, far, bool(ids), self.dec, expected_escape_hops=ids or None)
        return {'E3_escape_min': s['E3_escape_min'], 'E3_far_KRA': s['E3_far_KRA'], 'escape_present': bool(ids), 'escape_hop_ids': ids}

    # -- E1 · G3
    def phase_sets(self):
        """원소 계마다 LP 에 넣을 상 (부피 규칙 뒤 · 화학식마다 최저) → (그대로 · 미수렴 상을 아래 한계로 넣은 것)."""
        def go():
            recs = {t: self.rec[t] for t in ['host:' + F.LI2S] + ['phase:' + p[0] for p in self.plan['phases']]}
            r0, host = recs['phase:' + F.LI2S_ID], recs['host:' + F.LI2S]['energy']['value']
            if r0['state'] == 'ok' and r0['energy']['value'] / self.src.phases[F.LI2S_ID]['n_fu'] < host - F.LI2S_TOL_EV:
                raise Stop('MP 에서 시작한 반형석 Li₂S 가 봉인 host.uma 보다 낮다 — 사용자 결정')
            und = self.rec['ctl:undoped']['energy']['value'] / 27
            if abs(und - host) > 1e-3:
                raise Stop('무도핑 3×3×3 셀과 Li₂S 단일점이 화학식당 1 meV 넘게 다르다 — 사용자 결정')
            sets = F.lp_phases(self.src, self.plan, recs), F.lp_phases(self.src, self.plan, recs, lower=True)
            for ph in sets:
                for cs, ps in ph.items():
                    if [p['material_id'] for p in ps if p['formula'] == F.LI2S] != [F.LI2S_ID]:
                        raise Stop(f'{cs}: 다른 Li₂S 상이 반형석보다 낮다 — 호스트가 달라져 멈춘다 (사용자 결정)')
            return sets
        return self.memo('phases', go)

    def e1(self, key, n=3):
        """E1_raw · E1_corr · 이긴 분해 (카드 §2 E1). 미수렴 상을 아래 한계로 넣었을 때 분해가 바뀌면 failed (그 도펀트 보류)."""
        def go():
            b = self.base(key, n)
            if b is None:
                p = self.pick(key) if n == 3 else {'energy': S.failed('4×4×4 C* 가 없다', 'eV/cell')}
                bad = S.failed(f"C* 없음 — {p['energy'].get('reason')}", 'eV/cluster')
                return {'E1_raw': bad, 'E1_corr': bad, 'decomposition': None}
            ph, lo = (s[chemsys(self.rows[key])] for s in self.phase_sets())
            comp = dict(self.sys(key, n).comp)
            win = F._names(F.solve_lp(comp, ph)['winner'])
            if F._names(F.solve_lp(comp, lo)['winner']) != win:
                bad = S.failed('미수렴 상을 아래 한계로 넣으면 분해가 바뀐다', 'eV/cluster')
                return {'E1_raw': bad, 'E1_corr': bad, 'decomposition': None}
            v0 = abs(float(np.linalg.det(S._cell(n).L * (self.ctx['a_uma'] / 4.0))))
            return S.e1_record(b['energy'], comp, ph, 1, stress_GPa=b['stress_GPa'], V0_A3=v0, B0_GPa=float(self.ctx['m']['uma_li2s_B0']['B0_GPa']))
        return self.memo(('e1', key, n), go)

    def g3(self, key):
        b = self.base(key)
        return None if b is None or b['stress_GPa'] is None else S.g3_stress(b['stress_GPa'], self.dec)

    def stressed(self):
        """응력 표지가 붙은 새 상태 (G3) — E1 을 4×4×4 로 다시 (G4 나)."""
        return [k for k in self.fams if (self.g3(k) or {}).get('flag')]

    # -- G4 · 순위 대상
    def probe(self):
        """G4 탐침 = Zr 두 상태 가운데 UMA E1_corr 이 낮은 쪽."""
        z = {k: {'E1_corr': self.e1(k)['E1_corr']} for k in (REFS['Zr8c'], REFS['Zr4b']) if k in self.rows}
        return S.choose_state(z)[0] if z else None

    def g4_pair(self):
        z = self.probe()
        return tuple({'E2': self.e2(z, n)['E2'], **{k: v for k, v in self.e3(z, n).items() if k.startswith('E3')}} for n in (3, 4))

    def g4(self):
        return S.gate_g4(*self.g4_pair(), self.dec)

    def e1_used(self, key):
        """순위에 쓰는 E1 — 응력 표지가 있으면 4×4×4 값 (다 된 뒤) · 아니면 3×3×3."""
        return self.e1(key, 4) if (self.g3(key) or {}).get('flag') and f'cs:{key}@4' in self.rec else self.e1(key)

    def targets(self):
        """G4 가 넘었을 때 다시 셀 묶음 — 순위에 드는 원소 (k_V ≥ 1 · 내부 대조 아님 · E1_corr 이 층 3 아님) 의 고른 상태."""
        by = {}
        for k in self.vac_keys():
            if self.rows[k]['group'] != 'internal':
                by.setdefault(self.rows[k]['el'], {})[k] = {'E1_corr': self.e1_used(k)['E1_corr']}
        out = []
        for st in by.values():
            k = S.choose_state(st)[0]
            if k and S.g2_tier(st[k]['E1_corr'], self.dec) in (1, 2):
                out.append(k)
        return out


def read_recs(R):
    """rec/*.jsonl (도는 중인 조각의 줄바꿈 없는 마지막 줄은 아직 없는 것으로 본다)."""
    out = []
    for p in sorted(glob.glob(os.path.join(R, 'rec', '*.jsonl'))):
        txt = open(p, encoding='utf-8').read()
        for i, ln in enumerate(txt[:txt.rfind('\n') + 1].splitlines(), 1):
            try:
                out.append(json.loads(ln))
            except ValueError:
                raise Stop(f'{os.path.basename(p)} {i} 번째 줄이 JSON 이 아니다')
    return out


# ---------------------------------------------------------------- 과제 하나
def do_phase(run, pid, calc):
    p, at = run.src.phases[pid], run.src.atoms_of(pid)
    v0, t0 = float(at.get_volume()), time.monotonic()
    e0, _ = F._sp(at, calc)
    rr = S.uma_relax(at, calc, fmax=run.ctx['fmax'], steps=run.ctx['steps'], cell_filter=True)
    return {'kind': 'phase', 'material_id': pid, 'formula': p['formula'], 'n_fu': p['n_fu'], 'state': rr['energy']['status'], 'energy': D._clean_tv(rr['energy']),
            'start_eV': e0, 'n_steps': int(rr['n_steps']), 'fmax_final': D._fin(rr['fmax_final']), 'P_GPa': D._fin(rr.get('P_GPa')),
            'volume_ratio': float(at.get_volume()) / v0, 'symbols': at.get_chemical_symbols(), 'cell_A': np.round(at.cell.array, 6).tolist(),
            'positions_A': D._round_pos(at.positions), 'wall_s': round(time.monotonic() - t0, 3)}


def do_control(run, name, calc):
    """0 단계의 C* (또는 무도핑) 를 이상 자리에서 다시 이완 — 에너지가 0 단계와 SAME_EV 안이어야 이어 간다."""
    ref = run.src.refs[name]
    if name == 'undoped':
        at, smap = D.build(run.ctx, 'undoped', (), ())
        sy = Sys(run.ctx, 'undoped', {'el': 'S', 'group': 'ref', 'site': '4a', 'kv': 0, 'n': 1, 'dopant': 'S', 'anion': None})
        r = sy.relax_atoms(calc, at, smap)
    else:
        r = run.sys(name).relax(calc, *_orbit_xv(ref['orbit']))
    d = None if r['energy'].get('value') is None else r['energy']['value'] - ref['energy']['value']
    r.update(kind='ctl', delta_eV=d, same=bool(r['state'] == 'ok' and d is not None and abs(d) <= SAME_EV))
    if not r['same']:
        raise Stop(f'대조 {name}: 0 단계 값과 {SAME_EV} eV 넘게 다르거나 상태가 다르다 — 같은 계산기가 아니라 시작하지 않는다')
    return r


def do_released(run, key, n, w, calc):
    fs, b = run.far(key, n, w), run.base(key, n)
    info = {'w': int(w), 'to': int(fs['site']), 'orbit': fs['released_orbit'], 'X': [int(i) for i in b['x']], 'V': sorted(int(i) for i in fs['released']['V']),
            'far': {k: fs[k] for k in ('is_self', 'd_min_A', 'n_tied_maxmin', 'n_tied_after_sum')}, 'cstar': b['orbit'], 'kind': 'rel'}
    if fs['is_self']:            # 제자리가 가장 멀다 — 풀어낸 상태 = C* 그대로
        return dict({k: b[k] for k in ('energy', 'stress_GPa', 'positions_A')}, state=b['energy']['status'], n_steps=0, wall_s=0.0, **info)
    return dict(run.sys(key, n).relax(calc, tuple(info['X']), tuple(info['V'])), **info)


def do_big(run, key, n, calc):
    x, v, info = run.embedded(key, n)
    return dict(run.sys(key, n).relax(calc, x, v), kind='cs', orbit=info['big_orbit'], X=list(x), V=list(v), cstar=run.base(key)['orbit'],
                embed={k: info[k] for k in ('beyond_second_shell', 'pair_d2_mismatch', 'n_candidate_liftings')})


def do_path(run, key, n, p, calc, cur=None):
    """경로 하나 — 시작 끝점 (기록 좌표에서 다시 이완 · 에너지가 기록과 같아야) → 끝 끝점 (Li 하나만 옮김) → 자리 검사 → CI-NEB → 곡선 판독.
    끝점 · NEB 미수렴 = failed · 끝점 자리 바뀜 = flagged site_reconstructed (NEB 안 돌림) · 봉우리 둘 이상 · 구경꾼 > 0.8 Å = flagged."""
    ctx, sy, st, t0 = run.ctx, run.sys(key, n), D.neb_settings(run.ctx), time.monotonic()
    b = run.base(key, n) if p['w'] is None else dict(run.rec[f"rel:{key}@{n}:{p['w']}"])
    x, v = (b['x'], b['v']) if p['w'] is None else (tuple(b['X']), tuple(b['V']))
    ini, smap = sy.build(x, v)
    ini.positions = np.asarray(b['positions_A'], float)
    r1 = sy.relax_atoms(calc, ini, smap)
    if r1['energy'].get('value') is None or abs(r1['energy']['value'] - b['energy']['value']) > SAME_EV:
        raise Stop(f'{key}: 시작 끝점의 에너지가 기록과 다르다 — 같은 계산기가 아니다')
    ini.positions = np.asarray(r1['positions_A'], float)
    fin, smap_f, k = O.hop_endpoint(ini, smap, sy.fam, p['from'], p['to'], ctx['a_uma'])
    r2 = sy.relax_atoms(calc, fin, smap_f)
    nb, flags, why, syms = None, [], None, ini.get_chemical_symbols()
    if not (r1['converged'] and r2['converged']):
        why = '끝점 이완 미수렴'
    elif r1['moved'] or r2['moved']:
        why, flags = 'site_reconstructed — 끝점 자리 바뀜 · NEB 안 돌림', ['site_reconstructed']
    else:
        fin.positions = np.asarray(r2['positions_A'], float)
        nl = D._NebLog(os.path.join(run.R, 'log', 'neb_' + hashlib.sha256(p['task'].encode()).hexdigest()[:12] + '.log'), cur, st['D02'] == 'staged')
        kw = {'band_fmax': st['band_fmax_eV_A']} if st['D02'] == 'staged' else {}
        try:
            rn = S.uma_neb(ini, fin, calc, ctx['dec'], spring=st['spring_eV_A2'], fmax=st['fmax_eV_A'], steps=st['steps'], logfile=nl, **kw)
        finally:
            nl.close()
        nb = {'converged': bool(rn['converged']), 'fmax_final': D._fin(rn['fmax_final']), 'n_steps': int(rn['n_steps']), 'ci_ran': nl.ci_ran(),
              'energies_eV': [D._fin(e) for e in rn['energies_eV']], 'positions_A': [D._round_pos(q) for q in rn['positions']]}
        if len(nb['energies_eV']) != st['n_images_total']:
            raise Stop('NEB 상 수가 봉인 설정과 다르다')
    prof = D._clean_profile(D.path_profile(nb, k, S._cell(n).L * (ctx['a_uma'] / 4.0), p['near'], syms, r1['positions_A'], r2['positions_A'], why))
    state = ('flagged' if flags else 'failed') if nb is None else prof['KRA']['status']
    if nb is not None and state != 'ok':
        flags, why = list(prof['flags']), ('NEB 미수렴' if not nb['converged'] else '; '.join(prof['reasons']))
    if nb is not None:
        nb.pop('positions_A') if n != 3 else None        # 4×4×4 의 상 좌표는 안 남긴다 (끝점은 남는다)
    return {'kind': 'neb', 'state': state, 'flags': flags, 'why': why, 'path': {q: p[q] for q in ('kind', 'hop_id', 'from', 'to', 'w', 'near', 'multiplicity')},
            'moving': int(k), 'profile': prof, 'initial': {q: r1[q] for q in ('energy', 'n_steps', 'positions_A')},
            'final': {q: r2[q] for q in ('energy', 'n_steps', 'why', 'positions_A')}, 'neb': nb, 'wall_s': round(time.monotonic() - t0, 3)}


def do_task(run, t, calc, cur=None):
    kind, rest = t.split(':', 1)
    if kind == 'host':
        e, fo = F._sp(F.host_prim(run.ctx), calc)
        r = {'kind': 'host', 'state': 'ok', 'energy': S.ok(e, 'eV/cell'), 'fmax_final': float(np.linalg.norm(fo, axis=1).max()), 'wall_s': 0.0}
    elif kind == 'ctl':
        r = do_control(run, rest, calc)
    elif kind == 'phase':
        r = do_phase(run, rest, calc)
    elif kind == 'cfg':
        key, oid = rest.split(':', 1)
        r = dict(run.sys(key).relax(calc, *_orbit_xv(oid)), kind='cfg')
    else:
        name, _, tail = rest.partition(':')
        key, n = name.rsplit('@', 1)
        if kind == 'cs':
            r = do_big(run, key, int(n), calc)
        elif kind == 'rel':
            r = do_released(run, key, int(n), int(tail), calc)
        else:
            r = do_path(run, key, int(n), next(p for p in run.paths(key, int(n)) if p['task'] == t), calc, cur)
    return dict({'schema': SCHEMA['rec'], 'plan': run.sha[:16], 'task': t}, **r)


def door(run, calc):
    """조각이 뜰 때마다 — 0 단계가 저장한 구조 다섯의 단일점이 0 단계 에너지와 SAME_EV 안인가 (다시 켠 뒤 환경이 달라진 것을 과제 전에 잡는다)."""
    for name in run.plan['controls']:
        ref = run.src.refs[name]
        at = D.build(run.ctx, 'undoped', (), ())[0] if name == 'undoped' else run.sys(name).build(*_orbit_xv(ref['orbit']))[0]
        at.positions = np.asarray(ref['positions_A'], float)
        d = F._sp(at, calc)[0] - ref['energy']['value']
        if not abs(d) <= SAME_EV:
            raise Stop(f'문 앞 확인 {name}: 저장된 구조의 에너지가 0 단계와 {SAME_EV} eV 넘게 다르다 — 같은 계산기가 아니다')


# ---------------------------------------------------------------- 조각 하나 돌리기
class Cur:
    """지금 하는 것 — cur.s<i>.txt (watch 가 읽는다 · 판정에 안 쓴다)."""

    def __init__(self, R, i):
        self.p, self.d = os.path.join(R, f'cur.s{i}.txt'), {}

    def set(self, **kw):
        self.d.update(kw)
        with open(self.p + '.tmp', 'w', encoding='utf-8') as fh:
            fh.write(''.join(f'{k.upper()}={v}\n' for k, v in self.d.items()))
        os.replace(self.p + '.tmp', self.p)


def work(run, i, n, get_calc, log=print):
    """지금 열린 단계의 과제 가운데 i 번째 몫 (번호 % n == i) → (한 것 · 메모리 부족으로 미룬 것)."""
    clock = Clock(run.R, f'{i}/{n}')
    st, ts, todo = run.left()
    left = set(todo)
    mine = [t for k, t in enumerate(ts) if k % n == i and t in left]
    cur, oom, done, own = Cur(run.R, i), [], 0, os.path.join(run.R, 'rec', f'{st}.s{i}of{n}.jsonl')
    calc = get_calc() if mine else None
    if mine:
        door(run, calc)
    for k, t in enumerate(mine, 1):
        clock.tick()
        if used_s(run.R) >= CAP['hours'] * 3600:
            raise Cap(f"GPU 를 쓴 시간이 상한 {CAP['hours']} 시간에 닿았다 ({CAP['decision']}) — 사용자 결정")
        if os.path.exists(os.path.join(run.R, 'STOP')):
            raise Paused('사용자가 멈춤을 눌렀다')
        cur.set(stage=st, task=t, k=k, n=len(mine), start=int(time.time()), step='', fmax='')
        try:
            r = do_task(run, t, calc, cur)
        except (Stop, Cap, Paused):
            raise
        except Exception as e:        # 메모리 부족만 넘어간다 — 다른 오류는 그대로 올려 멈춘다
            if not F._is_oom(e):
                raise
            oom.append(t)
            log(f'[{i}/{n}] {k}/{len(mine)} {t} 메모리 부족 — 적지 않고 미룬다')
            try:
                import torch
                torch.cuda.empty_cache()
            except Exception:         # torch 가 없는 시험 환경
                pass
            continue
        r.update(shard=f'{i}/{n}', tool=TOOL_SHA16, finished=datetime.now().isoformat(timespec='seconds'))
        D.append_jsonl(own, r)
        run.add(json.loads(json.dumps(r)))
        done += 1
        log(f"[{i}/{n}] {st} {k}/{len(mine)} {t} {r['state']}{' 자리바뀜' if r.get('moved') else ''} 걸음 {r.get('n_steps', '—')} {r['wall_s']:.1f} s")
    clock.tick()
    return done, oom


# ---------------------------------------------------------------- 묶기 · 판독
def slim(run, r, keep=KEEP_EV):
    """배치 기록은 묶음 최저에서 keep (eV) 안쪽만 좌표를 남긴다 (나머지는 이상 자리에서 다시 만들 수 있다)."""
    if r.get('kind') != 'cfg':
        return r
    key = r['task'].split(':')[1]
    lo = run.memo(('low', key), lambda: min((q['energy']['value'] for t, q in run.rec.items() if t.startswith(f'cfg:{key}:') and q['state'] == 'ok'), default=None))
    if lo is not None and r['energy'].get('value') is not None and r['energy']['value'] <= lo + keep:
        return r
    return {k: v for k, v in r.items() if k != 'positions_A'}


def export(run, out, log=print, keep=KEEP_EV):
    if os.path.exists(out):
        raise Stop(f'{D._rel(out)} 가 이미 있다 — 덮어쓰지 않는다')
    tmp = out + '.part'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    st, _, todo = run.left()
    for fn in ('stage1_meta.json', 'stage1_plan.json', 'software.json', 'gpumem.csv'):
        if os.path.exists(os.path.join(run.R, fn)):
            shutil.copyfile(os.path.join(run.R, fn), os.path.join(tmp, fn))
    groups = {'phases': ('host', 'ctl', 'phase'), 'configs': ('cfg',), 'released': ('rel', 'cs'), 'paths': ('neb',)}
    for name, kinds in groups.items():
        rs = [slim(run, r, keep) for t, r in sorted(run.rec.items()) if r['kind'] in kinds]
        with open(os.path.join(tmp, f'{name}.jsonl.gz'), 'wb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0, compresslevel=6) as gz:
            for r in rs:
                gz.write((json.dumps(r, ensure_ascii=False, allow_nan=False) + '\n').encode())
    D._write_json(os.path.join(tmp, 'state.json'), {'stage': st, 'left': len(todo), 'n_records': len(run.rec), 'used_h': round(used_s(run.R) / 3600, 3), 'segments': segments(run.R),
                                                    'cap': CAP, 'tool': TOOL_SHA16, 'exported': datetime.now().isoformat(timespec='seconds')})
    files = sorted(os.listdir(tmp))
    with open(os.path.join(tmp, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(tmp, p))}  {p}\n' for p in files))
    os.rename(tmp, out)
    log(f'  내보냄 {len(files) + 1} 파일 · 기록 {len(run.rec):,} · 단계 {st} · 남은 과제 {len(todo)}')


def load_raw(ctx, src, plan, raw):
    """올라온 묶음 → Run (지문 · 계획을 다시 보고 기록을 읽는다)."""
    for ln in open(os.path.join(raw, 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        if S._sha256_file(os.path.join(raw, p)) != h:
            raise Stop(f'{p} 가 SHA256SUMS 와 다르다')
    if F.canon_sha(D._read_json(os.path.join(raw, 'stage1_plan.json'))) != F.canon_sha(plan):
        raise Stop('올라온 계획이 지금 저장소로 만든 계획과 다르다')
    recs = []
    for name in ('phases', 'configs', 'released', 'paths'):
        recs += [json.loads(ln) for ln in gzip.open(os.path.join(raw, f'{name}.jsonl.gz'), 'rt', encoding='utf-8')]
    return Run(ctx, src, plan, recs=recs)


def pinned_verdict(ctx, pin, key, root=None):
    p = os.path.join(root or S.ROOT, pin[0])
    if not os.path.isfile(p) or S._sha256_file(p) != pin[1]:
        raise Stop(f'{pin[0]} 의 지문이 박아 둔 값과 다르다 (또는 없다)')
    v = D._read_json(p)
    if v.get('manifest_sha256') != ctx['seal']:
        raise Stop(f'{pin[0]}: 다른 봉인의 판정이다')
    return v[key]


def entries(run):
    """원소마다 순위 입력 (rank 의 꼴) + 자세한 것 (E1 의 분해 · 두 셀 크기의 값)."""
    redo = set(run.g4()['redo_at_444']) if run.probe() else set()
    tg, out, detail = set(run.targets()) if redo else set(), {}, {}
    for key, row in run.rows.items():
        b, g3 = run.base(key), run.g3(key)
        e1, big = run.e1_used(key), (g3 or {}).get('flag') and f'cs:{key}@4' in run.rec
        s = {'k_V': row['kv'], 'orbit_cstar': b['orbit'] if b else None, 'E1_corr': e1['E1_corr'], 'stress_GPa': b['stress_GPa'] if b else None, 'g3': g3,
             'g3_444_verified': bool(big and e1['E1_corr']['status'] == 'ok')}
        e2, e3 = run.e2(key), run.e3(key) if row['kv'] else None
        s['E2'] = e2['E2']
        if e3:
            s.update(e3)
            if key in tg:
                e2b, e3b = run.e2(key, 4)['E2'], run.e3(key, 4)
                if 'E2' in redo:
                    s['E2'] = e2b
                if 'dE3' in redo:
                    s.update(E3_escape_min=e3b['E3_escape_min'], E3_far_KRA=e3b['E3_far_KRA'])
                elif 'far_KRA' in redo:
                    s['E3_far_KRA'] = e3b['E3_far_KRA']
        e = out.setdefault(row['el'], {'element': row['el'], 'group': row['group'], 'states': {}})
        e['states'][row['site']] = s
        detail[key] = {'E1_raw': e1['E1_raw'], 'E1_corr_333': run.e1(key)['E1_corr'], 'decomposition': e1.get('decomposition'), 'E1_cell': 4 if big else 3,
                       'n_flagged': None if key in run.src.refs else run.pick(key)['n_reconstructed'],
                       'n_failed': None if key in run.src.refs else len(run.pick(key)['failed_orbits']), 'released_winner': e2.get('released_winner')}
    return list(out.values()), detail, sorted(redo)


def read_out(run, g0, g1):
    """기록 → 카드 §12 순위 (li2s_screen.rank 그대로)."""
    st, _, todo = run.left()
    if st != 'END':
        raise Stop(f'{st} 단계의 과제 {len(todo)} 개가 남았다 — 순위를 내지 않는다')
    ent, detail, redo = entries(run)
    se = run.e1(REFS['Se'])['E1_corr']
    small, big = run.g4_pair()
    gates = {'g0': g0, 'g1': g1, 'g2_mode': S.g2_mode(se, run.dec), 'g4': {'small': small, 'big': big}, 'g4_redo_completed': True, 'g4_redo_items': redo}
    return {'schema': SCHEMA['out'], 'manifest_sha256': run.ctx['seal'], 'plan_sha256': run.sha, 'probe': run.probe(), 'g4': run.g4(), 'redo_at_444': redo,
            'volume_dropped': sorted(F.volume_dropped({t: r for t, r in run.rec.items() if r['kind'] == 'phase'})),
            'failed_phases': sorted(r['material_id'] for r in run.rec.values() if r['kind'] == 'phase' and r['state'] != 'ok'),
            'ranking': S.rank(ent, gates, run.dec, manifest=run.ctx['m']), 'states': detail}


# ---------------------------------------------------------------- 시험 (장난감 계산기)
class _Toy(D._ToyHop):
    """프리미티브 n×n×n (n ≥ 2) 셀 = _ToyHop 우물 · 그 밖의 셀 (기준상 · 프리미티브) = 원자마다 상수 (힘 · 응력 0). press = {도펀트: 응력 GPa} · oom = 메모리 부족을 낼 원자 수 ·
    stuck = 이 도펀트의 셀은 수렴 못 함 · bias = 도펀트마다 더하는 에너지."""

    def __init__(self, v_prim, press=None, oom=0, stuck=None, bias=None, **kw):
        super().__init__(**kw)
        self.v_prim, self.press, self.oom, self.stuck, self.bias = v_prim, press or {}, oom, stuck, {'Se': -0.6, **(bias or {})}

    def _n(self, cell):
        n = round((abs(np.linalg.det(cell)) / self.v_prim) ** (1 / 3))
        return n if n >= 2 and np.allclose(cell, S._cell(n).L * ((4 * self.v_prim) ** (1 / 3) / 4), atol=1e-3) else 0

    def _setup(self, cell):
        key = np.round(cell, 9).tobytes()
        if key != self._key:
            cl = S._cell(self._n(cell))
            to = np.linalg.inv(cl.L.astype(float)) @ cell
            self._s8c, self._s4a = cl.Li.astype(float) @ to, cl.S.astype(float) @ to
            self._sites, self._mids = np.vstack([cl.Li, cl.S, cl.B4]).astype(float) @ to, np.zeros((0, 3))
            self._inv, self._key = np.linalg.inv(cell), key

    def calculate(self, atoms=None, properties=('energy',), system_changes=D.all_changes):
        syms = atoms.get_chemical_symbols()
        if self.oom and len(syms) == self.oom:
            raise RuntimeError('CUDA out of memory (장난감)')
        dop = [s for s in syms if s not in ('Li', 'S')]
        if self._n(atoms.cell.array):
            super().calculate(atoms, properties, system_changes)
            p = self.press.get(dop[0], 0.0) if dop else 0.0
            self.results['stress'] = np.array([-p] * 3 + [0.0] * 3) / S.EV_A3_TO_GPA
            self.results['energy'] += self.bias.get(dop[0], 0.0) if dop else 0.0
            self.results['energy'] -= 0.15 * syms.count('S')
            if self.stuck and dop and dop[0] == self.stuck:
                self.results['forces'] = self.results['forces'] + self._rng.normal(size=(len(syms), 3)) * 0.5
        else:
            D.Calculator.calculate(self, atoms, properties, system_changes)
            c, n = D.composition(syms), len(syms)
            e = -float(n)
            if set(c) == {'Li', 'S'} and c['Li'] == 2 * c['S']:
                e -= 0.05 * n - (0.0 if n == 3 else 0.003 * n)
            elif len(c) > 1:              # 화학식 · 다형마다 조금씩 다르게 (비김 없이)
                e -= 0.01 * n * (1 + (sum(ord(ch) * k for s, k in c.items() for ch in s) * 7 + n * 13) % 10 / 20) - 1e-4 * atoms.get_volume()
            self.results = {'energy': e, 'free_energy': e, 'forces': np.zeros((n, 3)), 'stress': np.zeros(6)}


def _toy_open(seal, small=False):
    """시험용 — 봉인 매니페스트에서 명단만 작게 바꾸고, 0 단계 값을 장난감 계산기의 것으로 바꾼다 → (ctx · src · 계획 · 장난감을 만드는 함수)."""
    ctx = D.load_context(seal)
    m = copy.deepcopy(ctx['m'])
    n4b = len(S.expected_orbits_for_family('4b', 1))
    new = [('Na', 'iso', '8c', 0, 1), ('Mg', 'M2+', '8c', 1, 9), ('F', 'X-', '4a', 1, 5), ('Al', 'M3+', '8c', 1, 9), ('Al', 'M3+', '4b', 1, n4b),
           ('Cu', 'internal', '8c', 0, 1), ('I', 'internal', '4a', 1, 5)][:3 if small else 7]
    m['enumeration']['roster'] = [{'element': e, 'group': g, 'site': s, 'k_V': k, 'n_searched': n} for e, g, s, k, n in new] \
        + [r for r in m['enumeration']['roster'] if r['group'] == 'ref']
    ctx = dict(ctx, m=m)
    press = {'F': 1.7, 'Na': -1.7}
    mk = lambda **kw: _Toy(float(ctx['a_uma'] ** 3 / 4), press=press, **kw)
    src, toy = Sources(ctx), mk()
    for name, r in src.refs.items():
        if name == 'undoped':
            at, smap = D.build(ctx, 'undoped', (), ())
            d = Sys(ctx, 'undoped', {'el': 'S', 'group': 'ref', 'site': '4a', 'kv': 0, 'n': 1, 'dopant': 'S', 'anion': None}).relax_atoms(toy, at, smap)
        else:
            d = Sys(ctx, name, roster(ctx)[name]).relax(toy, *_orbit_xv(r['orbit']))
        r.update(energy=d['energy'], stress_GPa=d['stress_GPa'], positions_A=d['positions_A'])
        if 'E2' in r:
            r.update(E2=S.ok(-0.3, 'eV'), E3_escape_min=S.ok(0.6, 'eV'), E3_far_KRA=S.ok(0.35, 'eV'))
    return ctx, src, make_plan(ctx, src, sum(x[4] for x in new)), mk


def _fake_main(argv):
    """붙이는 줄 시험의 대역 (tools/doping/test_li2s_stage1_kgy.py) — 작은 명단과 장난감 계산기로 이 도구의 main 을 그대로 돈다.
    FAKE_S1 = door (0 단계와 다른 에너지) · oom1 (조각이 둘일 때만 메모리 부족) · oom2 (늘) · crash (예순 번째 부름에서 한 번 죽는다) · slow (부를 때마다 0.02 초) · half (조각 0 만 에너지가 다르고 조각 1 은 느리다)."""
    how, keep = os.environ.get('FAKE_S1', ''), os.environ.get('FAKE_S1_CACHE', '')      # 장난감 상태 값은 한 번만 내고 파일에 둔다
    if keep and os.path.exists(keep):
        got = pickle.load(open(keep, 'rb'))
    else:
        got = _toy_open(D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256'], small=True)[:3]
        if keep:
            pickle.dump(got, open(keep, 'wb'))
    big = max(p[1] for p in got[2]['phases'])
    toy = _Toy(float(got[0]['a_uma'] ** 3 / 4), press={'F': 1.7, 'Na': -1.7}, bias={'Zr': 0.05} if how == 'door' or (how == 'half' and '0/2' in argv) else None,
               oom=big if how == 'oom2' or (how == 'oom1' and any(a.endswith('/2') for a in argv)) else 0)
    calls, real, mark = [0], toy.calculate, os.path.join(os.path.dirname(argv[argv.index('--run') + 1]), 'crashed') if '--run' in argv else ''

    def calculate(*a, **kw):
        calls[0] += 1
        if how in ('slow', 'half'):
            time.sleep(0.02)
        if how == 'crash' and calls[0] == 60 and not os.path.exists(mark):
            open(mark, 'w').close()
            os.kill(os.getpid(), 9)
        return real(*a, **kw)
    toy.calculate = calculate
    global _open
    _open = lambda a, root=None: (F.check_expect(got[2], getattr(a, 'expect_plan', None)), got)[1]
    D.load_calc_checked = lambda ctx: (toy, {'fake': True})
    return main(argv)


def _selftest():
    seal = D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256']
    res, quiet = [], lambda *a: None

    def chk(c, msg):
        res.append(bool(c))
        print(('  ok   ' if c else '  FAIL ') + msg, flush=True)

    def stops(fn, needle, exc=Stop):
        try:
            fn()
        except exc as e:
            return needle in str(e)
        return False

    def drive(ctx, src, plan, R, calc, shards=2, limit=40):
        seen = []
        for _ in range(limit):
            st = Run(ctx, src, plan, R).left()[0]
            if st == 'END':
                break
            seen.append(st)
            for i in range(shards):
                work(Run(ctx, src, plan, R), i, shards, lambda: calc, log=quiet)
        return Run(ctx, src, plan, R), seen

    # 진짜 원자료 · 진짜 명단
    real = D.load_context(seal)
    rsrc = Sources(real)
    rp = make_plan(real, rsrc)
    chk(rp['n_configs'] == N_NEW and len(rp['families']) == 44 and len(rp['phases']) == 930 and rp['cap'] == CAP, plan_line(rp))
    chk(rsrc.phases['mp-22848']['counts'] == {'Cl': 1} and rsrc.phases['mp-841']['counts'] == {'Li': 1, 'O': 1} and rsrc.phases['mp-841']['n_fu'] * 2 == rsrc.phases['mp-841']['nat'],
        'MP 가 안 줄인 화학식 (Cl2 · Li2O2) 은 가장 작은 정수비로 센다')
    rr = Run(real, rsrc, rp, recs=[])
    ts = rr.tasks_U()
    chk(len(ts) == len(set(ts)) == 1 + 5 + 930 + N_NEW and rr.left()[0] == 'U', 'U 과제 = Li₂S 1 + 대조 5 + 상 930 + 배치 33,224 · 겹침 없음')
    led = {d['id']: d for d in D._read_json(os.path.join(S.ROOT, 'db/governance/decisions.json'))['decisions']}
    chk(led[CAP['decision']]['machine']['cap_wall_h_one_gpu'] == CAP['hours'] and led[CAP['decision']]['decision_state'] == 'active', '상한 = 원장의 비준된 결정과 같은 수')
    chk(pinned_verdict(real, G0_FILE, 'g0')['pass'] is True and pinned_verdict(real, G1_FILE, 'g1')['state'] == 'pass', '0 단계 판정 G0 · G1 통과 (박아 둔 지문)')
    chk(stops(lambda: pinned_verdict(real, (G0_FILE[0], '0' * 64), 'g0'), '지문'), '음성: 판정 파일 지문이 다르면 멈춘다')
    chk(stops(lambda: make_plan(real, rsrc, n_new=1), '배치 합계'), '음성: 배치 합계가 카드와 다르면 멈춘다')
    chk(rr.probe.__name__ == 'probe' and _orbit_xv('8c+4a+1V|n3|X05|V07') == ((5,), (7,)) and _orbit_xv('8c+0V|n3|X-|V-') == ((), ()), '궤도 이름 → 자리 번호')

    # 작은 명단으로 끝까지
    ctx, src, plan, mk = _toy_open(seal)
    toy = mk()
    with tempfile.TemporaryDirectory(prefix='li2s_s1_') as td:
        R = os.path.join(td, 'run')
        chk(init_run(ctx, plan, R, quiet) == 'new' and init_run(ctx, plan, R, quiet) == 'exists', '실행 폴더 만들기 · 다시 붙기')
        chk(stops(lambda: init_run(ctx, rp, R, quiet), '다른 봉인'), '음성: 다른 계획의 폴더와 섞지 않는다')
        t0 = time.time()
        run, seen = drive(ctx, src, plan, R, toy)
        chk(run.left()[0] == 'END' and seen[:3] == ['U', 'R', 'N'] and set(seen[3:]) == {'B'}, f'두 조각으로 끝까지 — 단계 {" → ".join(seen)} · 기록 {len(run.rec)} · {time.time() - t0:.0f} s')
        chk(all(run.rec['ctl:' + c]['same'] for c in plan['controls']), '대조 다섯이 0 단계 값과 같다')
        z = run.probe()
        chk(z in (REFS['Zr8c'], REFS['Zr4b']) and run.e1(z)['E1_corr']['value'] == min(run.e1(k)['E1_corr']['value'] for k in (REFS['Zr8c'], REFS['Zr4b'])),
            'G4 탐침 = UMA E1_corr 이 낮은 Zr 상태')
        chk(run.stressed() == ['Na_8c', 'F_4a'] and all(f'cs:{k}@4' in run.rec and run.e1_used(k) is run.e1(k, 4) for k in run.stressed()) and run.e1_used('Mg_8c') is run.e1('Mg_8c'),
            '응력 표지 (G3) 는 F · Na 둘 (당김 · 밀림) → 그 둘만 E1 을 4×4×4 값으로')
        g = run.g4()
        tg = run.targets()
        chk(set(g['redo_at_444']) == {'E2', 'dE3', 'far_KRA'} and all(f'cs:{k}@4' in run.rec for k in tg) and all(t in run.rec for t in run.tasks_R(tg, 4) + run.tasks_N(tg, 4, ('escape', 'far'))),
            f'G4 가 넘으면 순위 대상 {len(tg)} 묶음의 E2 · 경로를 4×4×4 로 다시')
        chk(not any(k.startswith(('I_', 'Cu_', 'Na_')) for k in tg) and len({k.split('_')[0] for k in tg}) == len(tg), '다시 셈 대상 = 내부 대조 · 등전자 빼고 원소마다 한 상태')
        w = {r['w'] for r in run.rec.values() if r['kind'] == 'rel' and r['task'].startswith('rel:Mg_8c@3')}
        chk(w == set(run.base('Mg_8c')['v']) and run.e2('Mg_8c')['E2']['status'] in ('ok', 'flagged'), '풀어낸 상태 = C* 의 공공마다 하나')
        nk = {p['kind'] for p in run.paths('F_4a')}
        chk(nk == {'escape', 'first_shell', 'far'} and {p['kind'] for p in run.paths('Mg_8c')} == {'escape', 'far'}, '경로 — 4a 는 첫 껍질 안도 · 8c 는 탈출과 먼 것만')
        r_n = next(r for r in run.rec.values() if r['kind'] == 'neb' and r['state'] == 'ok')
        chk(len(r_n['neb']['energies_eV']) == 9 and r_n['neb']['ci_ran'] and r_n['profile']['KRA']['value'] > 0, 'NEB — 끝점 둘 + 안쪽 상 7 · CI 를 켰다')
        e = run.e3('Mg_8c')
        chk(e['escape_present'] is True and e['E3_escape_min']['status'] == 'ok' and e['E3_far_KRA']['status'] == 'ok', 'E3 — 탈출 최소 · 먼 KRA')

        # 묶기 → 저장소에서 다시 읽기 → 순위
        out = os.path.join(td, 'raw')
        export(run, out, quiet, keep=0.03)
        chk(stops(lambda: export(run, out, quiet), '이미 있다'), '음성: 있는 묶음을 덮어쓰지 않는다')
        run2 = load_raw(ctx, src, plan, out)
        g0, g1 = {'pass': True}, {'state': 'pass'}
        r1, r2 = read_out(run, g0, g1), read_out(run2, g0, g1)
        chk(json.dumps(r1, sort_keys=True, default=str) == json.dumps(r2, sort_keys=True, default=str), '기계의 기록과 올라온 묶음이 같은 순위를 준다')
        rk = r1['ranking']
        els = [x['element'] for x in rk['ranked'] + rk['held'] + rk['out_of_ranking']]
        chk(sorted(els) == ['Al', 'F', 'Mg'] and {x['element'] for x in rk['references']} == {'Se', 'Cu+I', 'Zr'} and [x['element'] for x in rk['internal']] == ['I']
            and {x['element'] for x in rk['isoelectronic']} == {'Na', 'Cu', 'Se'}, f"순위표 — 순위 {len(rk['ranked'])} · 보류 {len(rk['held'])} · 순위 밖 {len(rk['out_of_ranking'])} · 기준 3 · 내부 대조 1 · 등전자 3")
        chk(rk['g2_mode'] == 'active' and rk['stage2'] and not rk.get('stage2_blocked_reasons'), '막힌 까닭 없이 2 단계 후보가 나온다')
        chk(sum('positions_A' in r for r in run2.rec.values() if r['kind'] == 'cfg') < sum(r['kind'] == 'cfg' for r in run2.rec.values()) and 'positions_A' in run2.base('Mg_8c')
            and run2.base('Mg_8c')['positions_A'], '묶을 때 최저에서 먼 배치만 좌표를 뺀다 (C* 좌표는 남는다)')
        p = os.path.join(out, 'released.jsonl.gz')
        keep = open(p, 'rb').read()
        with open(p, 'ab') as fh:
            fh.write(b'x')
        chk(stops(lambda: load_raw(ctx, src, plan, out), 'SHA256SUMS'), '음성: 올라온 파일이 바뀌면 멈춘다')
        open(p, 'wb').write(keep)

        # 기록을 고쳐 가며 (다시 안 돌리고)
        recs = list(run.rec.values())

        def alt(fn, drop=()):
            out_ = [copy.deepcopy(r) if fn and fn(r) is not None else r for r in recs if r['task'] not in drop]
            for r in out_:
                if fn:
                    fn(r, True) if fn(r) is not None else None
            return Run(ctx, src, plan, recs=out_)

        def fail(task):
            def f(r, do=False):
                if r['task'] != task:
                    return None
                if do:
                    r.update(state='failed', energy=S.failed('미수렴 (시험)', 'eV/cell', last_eV=(r['energy'].get('value') or 0.0) - 1.0), start_eV=0.0)
                return True
            return f
        one = f"cfg:Mg_8c:{S.expected_orbits_for_family('8c', 1)[0]}"
        chk(alt(None, drop=(one,)).left() == ('U', run.tasks_U(), [one]), '배치 하나가 빠지면 U 가 안 끝난 것이다')
        chk(stops(lambda: read_out(alt(None, drop=(one,)), g0, g1), '남았다'), '음성: 과제가 남으면 순위를 내지 않는다')
        b = alt(fail(one))
        chk(b.base('Mg_8c') is None and b.e1('Mg_8c')['E1_corr']['status'] == 'failed' and not any('Mg_8c@3' in t for t in b.tasks_R()) and 'Mg_8c' not in b.targets(),
            '음성: 배치 하나가 미수렴이면 그 묶음은 C* 없이 보류 (다른 묶음은 이어 간다)')
        hl = {x['element'] for x in read_out(b, g0, g1)['ranking']['held']}
        chk('Mg' in hl, '음성: 그 원소는 순위 보류 줄로 간다')
        chk(stops(lambda: Run(ctx, src, plan, recs=recs + [recs[0]]), '두 번'), '음성: 같은 과제의 기록이 둘이면 멈춘다')
        chk(stops(lambda: Run(ctx, src, plan, recs=[dict(recs[0], plan='0' * 16)]), '이번 봉인'), '음성: 다른 계획의 기록은 안 쓴다')
        chk(stops(lambda: Run(ctx, src, plan, recs=[dict(recs[0], state='flagged')]), '표지가 다르다'), '음성: 상태와 에너지 표지가 다르면 멈춘다')

        win = [d['material_id'] for d in run.e1('Mg_8c')['decomposition'] if d['material_id'] != F.LI2S_ID][0]

        def swell(r, do=False):
            if r['task'] != 'phase:' + win:
                return None
            if do:
                r['volume_ratio'] = 1.51
            return True
        b = alt(swell)
        chk(win not in [d['material_id'] for d in b.e1('Mg_8c')['decomposition']] and b.e1('Mg_8c')['E1_raw']['value'] < run.e1('Mg_8c')['E1_raw']['value'],
            '부피가 1.5 배를 넘은 상은 LP 에서 빠진다 (D-2026-12-24)')
        lose = next(p for p in plan['phases_of'][chemsys(run.rows['Mg_8c'])] if 'Mg' in src.phases[p]['counts'] and p != win)
        b = alt(fail('phase:' + lose))
        b2 = alt(fail('phase:' + win))
        chk(b2.e1('Mg_8c')['E1_corr']['status'] == 'failed' and '아래 한계' in b2.e1('Mg_8c')['E1_corr']['reason'], '음성: 이긴 상이 미수렴이면 아래 한계 시험에서 갈려 E1 없음')
        chk(b.e1('F_4a')['E1_corr'] == run.e1('F_4a')['E1_corr'], '다른 원소 계의 미수렴 상은 E1 을 안 바꾼다')

        def low(r, do=False):
            if r['task'] != 'phase:' + F.LI2S_ID:
                return None
            if do:
                r['energy']['value'] -= 0.5
            return True
        chk(stops(lambda: alt(low).e1('Mg_8c'), 'host.uma'), '음성: MP 에서 시작한 Li₂S 가 호스트보다 낮으면 멈춘다')

        # G4 가 안 넘으면 다시 셈이 없다
        s2 = copy.copy(src)
        s2.refs = copy.deepcopy(src.refs)
        big = run.g4_pair()[1]
        s2.refs[z].update({k: S.ok(big[k]['value'] + 0.01, 'eV') for k in ('E2', 'E3_far_KRA')}, E3_escape_min=S.ok(big['E3_escape_min']['value'] + 0.02, 'eV'))
        b = Run(ctx, s2, plan, recs=recs)
        chk(b.g4()['redo_at_444'] == [] and len(b.tasks_B()) < len(run.tasks_B()) and not any('Mg_8c@4' in t for t in b.tasks_B()) and b.left()[0] == 'END',
            'G4 가 문턱 안이면 탐침과 응력 표지 상태만 4×4×4 로 돈다')
        s2.refs[z]['E3_far_KRA'] = S.ok(big['E3_far_KRA']['value'] + 0.05, 'eV')
        s2.refs[z]['E3_escape_min'] = S.ok(big['E3_escape_min']['value'] + 0.05, 'eV')
        b = Run(ctx, s2, plan, recs=recs)
        kinds = {b.rec[t]['path']['kind'] for t in b.tasks_B() if t.startswith('neb:') and z not in t}
        chk(b.g4()['redo_at_444'] == ['far_KRA'] and kinds == {'far'}, '먼 KRA 만 넘으면 먼 경로만 다시')
        ent = {x['element']: x for x in entries(b)[0]}
        chk(ent['Mg']['states']['8c']['E2'] == b.e2('Mg_8c')['E2'] and ent['Mg']['states']['8c']['E3_far_KRA'] == b.e3('Mg_8c', 4)['E3_far_KRA'], '순위에는 넘은 양만 4×4×4 값으로 바꾼다')

        # 시간 · 멈춤 · 메모리 · 끊김
        R2 = os.path.join(td, 'clock_only')
        os.makedirs(os.path.join(R2, 'clock'))
        for k, (x, y) in enumerate(((0, 3600), (1800, 5400), (7200, 9000), (7300, 7400))):
            open(os.path.join(R2, 'clock', f'{k}.txt'), 'w').write(f'{x} {y}\n')
        chk(used_s(R2) == 7200, '시간 = 구간의 합집합 (겹친 조각은 한 번 · 빈 틈은 안 센다)')
        R3 = os.path.join(td, 'r3')
        init_run(ctx, plan, R3, quiet)
        now = time.time()
        open(os.path.join(R3, 'clock', '1.txt'), 'w').write(f'{now - 72 * 3600 - 10:.0f} {now - 5:.0f}\n')
        chk(stops(lambda: work(Run(ctx, src, plan, R3), 0, 1, lambda: toy, quiet), '72 시간', Cap) and not read_recs(R3), '음성: 72 시간에 닿으면 새 과제를 시작하지 않는다')
        os.unlink(os.path.join(R3, 'clock', '1.txt'))
        open(os.path.join(R3, 'STOP'), 'w').close()
        chk(stops(lambda: work(Run(ctx, src, plan, R3), 0, 1, lambda: toy, quiet), '멈춤', Paused), '멈춤 파일이 있으면 과제 사이에서 멈춘다')
        os.unlink(os.path.join(R3, 'STOP'))
        chk(stops(lambda: work(Run(ctx, src, plan, R3), 0, 1, lambda: mk(bias={'Zr': 0.05}), quiet), '문 앞 확인') and not read_recs(R3),
            '음성: 저장된 구조의 에너지가 0 단계와 다르면 과제를 하나도 안 하고 멈춘다')
        s3 = copy.copy(src)
        s3.refs = copy.deepcopy(src.refs)
        s3.refs[REFS['Se']]['energy']['value'] += 0.05
        chk(stops(lambda: do_control(Run(ctx, s3, plan, R3), REFS['Se'], toy), '대조'), '음성: 이상 자리에서 다시 이완한 값이 0 단계와 다르면 멈춘다')
        n0 = len(read_recs(R3))
        big_n = max(p[1] for p in plan['phases'])
        d_, oom = work(Run(ctx, src, plan, R3), 1, 2, lambda: mk(oom=big_n), quiet)
        d2_, oom2 = work(Run(ctx, src, plan, R3), 0, 2, lambda: mk(oom=big_n), quiet)
        want = {'phase:' + p[0] for p in plan['phases'] if p[1] == big_n}
        chk(set(oom + oom2) == want and set(Run(ctx, src, plan, R3).left()[2]) == want and n0 < len(read_recs(R3)), '메모리 부족은 적지 않고 미룬다 (나머지는 다 한다)')
        with open(glob.glob(os.path.join(R3, 'rec', 'U.s0of2.jsonl'))[0], 'ab') as fh:
            fh.write(b'{"task": "cfg')
        n1 = len(read_recs(R3))
        heal(R3, quiet)
        chk(len(read_recs(R3)) == n1 and work(Run(ctx, src, plan, R3), 0, 1, lambda: toy, quiet) == (len(want), []) and Run(ctx, src, plan, R3).left()[0] == 'R',
            '반쯤 쓰인 줄을 떼고 한 조각으로 마저 돈다')
        R4 = os.path.join(td, 'r4')
        init_run(ctx, plan, R4, quiet)
        os.makedirs(os.path.join(R4, 'rec'), exist_ok=True)
        with open(os.path.join(R4, 'rec', 'U.s0of1.jsonl'), 'w', encoding='utf-8') as fh:
            fh.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in recs if r['kind'] in ('host', 'ctl', 'phase') or (r['kind'] == 'cfg' and ':Al' not in r['task']))
        work(Run(dict(ctx, steps=40), src, plan, R4), 0, 1, lambda: mk(stuck='Al'), quiet)
        b = Run(ctx, src, plan, R4)
        chk(b.left()[0] == 'R' and b.pick('Al_8c')['failed_orbits'] and not any('Al' in t for t in b.left()[1]), '음성: 이완이 수렴 못 한 묶음은 기록만 남고 다음 단계로 안 간다')
    ok = sum(res)
    print(f'selftest: {ok}/{len(res)}')
    return 0 if ok == len(res) else 1


# ---------------------------------------------------------------- CLI
def _open(a, root=None):
    ctx = D.load_context(a.expect_seal)
    src = Sources(ctx, root)
    plan = make_plan(ctx, src)
    F.check_expect(plan, getattr(a, 'expect_plan', None))
    return ctx, src, plan


def _open_run(a):
    ctx, src, plan = _open(a)
    meta = D._read_json(os.path.join(a.run, 'stage1_meta.json'))
    if meta.get('plan_sha256') != F.canon_sha(plan) or meta.get('manifest_sha256') != ctx['seal']:
        raise Stop('실행 폴더의 봉인 · 계획이 지금 것과 다르다')
    return Run(ctx, src, plan, a.run)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('plan', 'init', 'left', 'work', 'export', 'read'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name in ('plan', 'init'):
            p.add_argument('--expect-plan')
        if name in ('init', 'left', 'work', 'export'):
            p.add_argument('--run', required=True)
        if name in ('export', 'read'):
            p.add_argument('--out', required=True)
        if name == 'work':
            p.add_argument('--shard', default='0/1')
        if name == 'read':
            p.add_argument('--raw', required=True)
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    try:
        if a.cmd == 'plan':
            print(plan_line(_open(a)[2]))
        elif a.cmd == 'init':
            ctx, src, plan = _open(a)
            print(f'  실행 폴더 {init_run(ctx, plan, a.run)} · {plan_line(plan)}')
        elif a.cmd == 'left':
            st, _, todo = _open_run(a).left()
            print(st, len(todo))
        elif a.cmd == 'work':
            i, n = (int(t) for t in a.shard.split('/'))
            if not 0 <= i < n <= 4:
                raise Stop('--shard 는 i/n (0 ≤ i < n ≤ 4)')
            run = _open_run(a)

            def get():
                calc, info = D.load_calc_checked(run.ctx)
                if i == 0:
                    D._write_json(os.path.join(a.run, 'software.json'), dict(info, manifest_sha256=run.ctx['seal']))
                return calc
            done, oom = work(run, i, n, get, log=lambda s: print(s, flush=True))
            print(f'  이번에 {done} 과제 · 미룬 것 {len(oom)}', flush=True)
            return 4 if oom else 0
        elif a.cmd == 'export':
            export(_open_run(a), a.out)
        elif a.cmd == 'read':
            ctx, src, plan = _open(a)
            res = read_out(load_raw(ctx, src, plan, a.raw), pinned_verdict(ctx, G0_FILE, 'g0'), pinned_verdict(ctx, G1_FILE, 'g1'))
            D._write_json(a.out, res)
            r = res['ranking']
            print(f"순위 {len(r['ranked'])} · 보류 {len(r['held'])} · 순위 밖 {len(r['out_of_ranking'])} · 등전자 {len(r['isoelectronic'])} → {a.out}")
        else:
            ap.print_help()
            return 2
    except Cap as e:
        print(f'⏸ {e}', flush=True)
        return 5
    except Paused as e:
        print(f'⏸ {e}', flush=True)
        return 6
    except (Stop, S.GateRefused, S.OpenDecision, O.OpenDecision) as e:
        print(f'⛔ {e}', flush=True)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
