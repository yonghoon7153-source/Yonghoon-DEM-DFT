#!/usr/bin/env python3
"""Li₂S 양극 도핑 2 단계의 첫 일 — 큰 셀 (프리미티브 4×4×4 · 190 원자 안팎) 에서 가장 낮은 배치를 UMA 로 다시 찾는다 (도펀트 여섯 · 배치 1,034 · GPU 한 장).
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 결정 D-2026-12-28-li2s-stage2-dft-check 의 rules_text ㄴ ·
 등록 db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json 개정 1)

  python3 tools/doping/li2s_bigcell.py --selftest
  python3 tools/doping/li2s_bigcell.py plan   --expect-seal <봉인> [--expect-plan H]              (검사 · CPU)
  python3 tools/doping/li2s_bigcell.py init   --expect-seal <봉인> --expect-plan H --run R
  python3 tools/doping/li2s_bigcell.py left   --expect-seal <봉인> --run R                        → '<단계> <남은 과제>' (다 끝나면 'END 0')
  python3 tools/doping/li2s_bigcell.py work   --expect-seal <봉인> --run R --shard i/n            [GPU · UMA]
  python3 tools/doping/li2s_bigcell.py export --expect-seal <봉인> --run R --out DIR
  python3 tools/doping/li2s_bigcell.py read   --expect-seal <봉인> --raw DIR --out F              (저장소에서 · 화면에는 에너지를 찍지 않는다)

왜: 1 단계는 작은 셀 (3×3×3) 에서 가장 낮은 배치를 큰 셀에 심기만 했다. 큰 셀에서 다른 배치가 더 낮으면 빈자리를 떼어 내는 비용이 달라진다.
단계 (앞이 다 끝나야 다음이 열린다 · 이완 · 경로 · 문턱은 1 단계의 도구 li2s_stage1.py 를 그대로 부른다):
  C  큰 셀의 배치 전부 (고정 셀 · 이상 자리에서). 맨 앞의 여섯 = 1 단계가 심어서 이완한 배치 — 그때의 에너지와 0.01 eV/셀 안에서 같아야 이어 간다
  S  가장 낮은 배치가 바뀐 도펀트만: 같은 꼴을 작은 셀에서 다시 이완한다 (DFT 의 작은 셀 계산에 쓸 좌표 · 1 단계와 같은 에너지여야 한다)
  R  바뀐 도펀트만: 공공마다 가장 먼 자리로 풀어낸 상태 (두 셀)
  N  바뀐 도펀트만: 탈출 홉과 먼 홉의 CI-NEB (두 셀 · 작은 셀은 상의 좌표를 남긴다)
  시간: GPU 를 쥔 구간의 합집합이 4 시간에 닿으면 새 과제를 시작하지 않는다 (어림 1 – 2 시간 · 2 단계 전체의 상한 60 시간 안).
  끝 코드: 0 이번에 할 것을 다 함 · 3 멈춤 · 4 메모리 부족으로 미룬 과제가 있다 · 5 시간 상한 · 6 잠깐 멈춤 (R/STOP) — 1 단계와 같다.

⛔ 이 도구가 못 하는 것
  · UMA 가 맞는지 모른다 (DFT 로 보는 것은 다음 줄이다) · 이상 자리에서 이완해 닿는 가장 가까운 골만 본다 · 더 큰 셀에서 또 바뀌는지는 모른다.
  · 이완이 수렴 못 한 배치가 하나라도 있는 도펀트는 가장 낮은 배치를 정하지 않는다 (1 단계와 같은 규칙 · 보류로 적는다).
  · 큰 셀에서 가장 낮은 배치와 같은 꼴이 작은 셀에 없으면 (빈자리가 작은 셀보다 멀다) 작은 셀의 DFT 로는 그 배치를 못 본다 — 그렇게 적기만 한다.
  · 도펀트의 순위를 새로 매기지 않는다 (대상 여섯은 그대로다). selftest 는 장난감 계산기 위에서 돈다 — 진짜 UMA 의 수치 · 메모리 · 속도는 못 본다.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import hashlib
import itertools
import json
import os
import pickle
import shutil
import sys
import tempfile
import time
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import numpy as np  # noqa: E402
import li2s_stage1 as T  # noqa: E402

D, F, S, O, Stop = T.D, T.F, T.S, T.O, T.Stop
TOOL_SHA16 = S._sha256_file(os.path.abspath(__file__))[:16]

# ---------------------------------------------------------------- 박아 둔 것 (결정 · 1 단계의 기록과 같은 수)
CAP = {'decision': 'D-2026-12-28-li2s-stage2-dft-check', 'hours': 4, 'of_hours': 60}
RAW1 = ('db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0', '3251cf00a4e98822150464acd725aee1de150b08afd281d306139c1531e33d42')
KEYS = {'Zn_8c': 18, 'Al_8c': 491, 'Ga_8c': 491, 'Mg_8c': 18, 'Cl_4a': 8, 'Br_4a': 8}      # 도펀트 → 큰 셀의 배치 수
BIG, N_CAP = 4, 10 ** 7                      # 큰 셀 (4×4×4) · 하나도 빼지 않고 센다
SAME_EV = T.SAME_EV                          # 같은 계산기인가 (eV/셀)
NEAR_EV, TIE_EV = 0.10, 0.05                 # DFT 로 함께 볼 가까운 배치 · 갈렸다고 보는 차 (rules_text ㄷ · ㄹ)
STAGES = ('C', 'S', 'R', 'N')
SCHEMA = {'plan': 'li2s_big_plan/v1', 'rec': 'li2s_big_rec/v1', 'meta': 'li2s_big_run/v1', 'out': 'li2s_big_read/v1'}


# ---------------------------------------------------------------- 1 단계 기록 위의 런
class Big(T.Run):
    """1 단계의 기록 (old) 위에 큰 셀의 배치를 얹은 것. 가장 낮은 배치가 그대로인 도펀트의 값은 1 단계 것을 그대로 쓴다."""

    def __init__(self, old, plan, R=None, recs=None, keys=None):
        self.old, self.plan, self.R, self.keys = old, plan, R, dict(keys or KEYS)
        self.ctx, self.src, self.dec, self.rows, self.fams = old.ctx, old.src, old.dec, old.rows, old.fams
        self.sha, self._sys, self.rec, self._memo = F.canon_sha(plan), {}, {}, {}
        for r in (T.read_recs(R) if recs is None else recs):
            self.add(r)

    def add(self, r):
        if r.get('schema') != SCHEMA['rec']:
            raise Stop(f"기록 {r.get('task')!r} 이 이 도구의 것이 아니다")
        super().add(dict(r, schema=T.SCHEMA['rec']))
        self.rec[r['task']] = r

    def orbits(self, key):
        return S.expected_orbits_for_family(self.rows[key]['site'], self.rows[key]['kv'], n=BIG, n_cap=N_CAP)

    def was(self, key):
        """1 단계가 큰 셀에 심어서 이완한 배치 → 기록 (없으면 멈춘다)."""
        b = self.old.base(key, BIG)
        if b is None:
            raise Stop(f'{key}: 1 단계의 큰 셀 기록이 없다')
        return b

    def pick4(self, key):
        def go():
            pre = f'cfg4:{key}:'
            cfg = [{'orbit_id': o, 'energy': self.rec[pre + o]['energy']} for o in self.orbits(key) if pre + o in self.rec]
            return S.pick_cstar(cfg, family=(self.rows[key]['site'], self.rows[key]['kv']), n=BIG, n_cap=N_CAP)
        return self.memo(('pick4', key), go)

    def changed(self, key):
        """가장 낮은 배치가 1 단계의 것과 다른가 → 참 · 거짓 · None (아직 덜 했거나, 미수렴이 있어 정할 수 없다)."""
        if any(f'cfg4:{key}:{o}' not in self.rec for o in self.orbits(key)):
            return None
        c = self.pick4(key)['cstar']
        return c['orbit_id'] != self.was(key)['orbit'] if c else None

    def small(self, key, big=None):
        """큰 셀의 배치 → 심으면 그 배치가 되는 작은 셀의 배치 (여럿이면 1 단계에서 가장 낮은 것) · 없으면 None."""
        def go():
            fam, out = self.sys(key).fam, {}
            for o in S.expected_orbits_for_family(self.rows[key]['site'], self.rows[key]['kv']):
                info = O.embed(fam, *T._orbit_xv(o), S._cell(BIG), beyond=S.need(self.dec, 'D12'))[3]
                out.setdefault(info['big_orbit'], []).append(o)
            return out
        got = self.old.memo(('small', key), go).get(big or self.pick4(key)['cstar']['orbit_id'], [])
        val = lambda o: (self.old.rec[f'cfg:{key}:{o}']['energy'].get('value') is None, self.old.rec[f'cfg:{key}:{o}']['energy'].get('value') or 0.0, o)
        return min(got, key=val) if got else None

    def base(self, key, n=3):
        ch = self.changed(key)
        if ch is None:
            return None
        if not ch:
            return self.old.base(key, n)
        oid = self.pick4(key)['cstar']['orbit_id'] if n == BIG else self.small(key)
        r = self.rec.get(f'cfg{n}:{key}:{oid}') if oid else None
        if r is None or r['state'] != 'ok':
            return None
        x, v = T._orbit_xv(oid)
        return {'orbit': oid, 'x': x, 'v': v, 'energy': r['energy'], 'stress_GPa': r['stress_GPa'], 'positions_A': r.get('positions_A')}

    # 배치가 그대로인 도펀트는 1 단계의 값 · 바뀐 도펀트만 새 기록으로
    def e1(self, key, n=3):
        return self.old.e1(key, n) if self.changed(key) is False else super().e1(key, n)

    def e2(self, key, n=3):
        return self.old.e2(key, n) if self.changed(key) is False else super().e2(key, n)

    def e3(self, key, n=3):
        return self.old.e3(key, n) if self.changed(key) is False else super().e3(key, n)

    def phase_sets(self):
        return self.old.phase_sets()

    # -- 과제
    def moved(self):
        return [k for k in self.keys if self.changed(k)]

    def tasks_C(self):
        first = [f"cfg4:{k}:{self.was(k)['orbit']}" for k in self.keys]      # 1 단계와 맞대 볼 수 있는 여섯을 먼저
        return list(dict.fromkeys(first + [f'cfg4:{k}:{o}' for k in sorted(self.keys, key=lambda k: len(self.orbits(k))) for o in self.orbits(k)]))

    def tasks_S(self):
        return [f'cfg3:{k}:{self.small(k)}' for k in self.moved() if self.small(k)]

    def tasks_R(self):
        return [f'rel:{k}@{n}:{w}' for k in self.moved() for n in (BIG, 3) if self.base(k, n) for w in self.base(k, n)['v']]

    def tasks_N(self):
        return [p['task'] for k in self.moved() for n in (BIG, 3) if self.base(k, n) for p in self.paths(k, n) if p['kind'] in ('escape', 'far')]

    def left(self):
        for st in STAGES:
            ts = getattr(self, 'tasks_' + st)()
            todo = [t for t in ts if t not in self.rec]
            if todo:
                return st, ts, todo
        return 'END', [], []


# ---------------------------------------------------------------- 계획 · 실행 폴더
def open_old(expect_seal, root=None):
    """봉인 · 0 단계 원자료 · 1 단계 원자료 (지문을 박아 둔 것) → 1 단계의 Run."""
    p = os.path.join(root or S.ROOT, RAW1[0], 'SHA256SUMS')
    if not os.path.isfile(p) or S._sha256_file(p) != RAW1[1]:
        raise Stop('1 단계 원자료의 SHA256SUMS 가 없거나 박아 둔 지문과 다르다')
    ctx = D.load_context(expect_seal)
    src = T.Sources(ctx, root)
    old = T.load_raw(ctx, src, T.make_plan(ctx, src), os.path.join(root or S.ROOT, RAW1[0]))
    if old.left()[0] != 'END':
        raise Stop('1 단계 원자료가 다 끝난 것이 아니다')
    return old


def make_plan(old, keys=None, n_of=None):
    keys, big = dict(keys or KEYS), Big(old, {}, recs=[], keys=keys)
    rows = []
    for k, n in keys.items():
        orb = big.orbits(k)
        if len(orb) != n or len(set(orb)) != n:
            raise Stop(f'{k}: 큰 셀의 배치 {len(orb)} 개 ≠ 결정에 적은 {n} 개')
        if big.was(k)['orbit'] not in orb or big.small(k, big.was(k)['orbit']) is None:
            raise Stop(f'{k}: 1 단계가 심은 배치가 큰 셀의 목록에 없다')
        rows.append({'key': k, 'k_V': old.rows[k]['kv'], 'n': n, 'orbits': hashlib.sha256('\n'.join(orb).encode()).hexdigest()[:16], 'stage1': big.was(k)['orbit']})
    st = D.neb_settings(old.ctx)
    return {'schema': SCHEMA['plan'], 'manifest_sha256': old.ctx['seal'], 'cap': CAP, 'stage1': {'raw': RAW1[0], 'sha256sums': RAW1[1], 'plan': old.sha}, 'cell': BIG, 'dopants': rows,
            'n_configs': sum(r['n'] for r in rows), 'relax': {'fmax_eV_A': str(old.ctx['fmax']), 'steps': old.ctx['steps']},
            'neb': {k: str(st[k]) for k in ('spring_eV_A2', 'fmax_eV_A', 'steps', 'band_fmax_eV_A', 'n_images_total', 'D01', 'D02', 'D03', 'D04')},
            'rules': {'same_eV': str(SAME_EV), 'near_eV': str(NEAR_EV), 'tie_eV': str(TIE_EV)}}


def plan_line(plan):
    return (f"큰 셀 다시 찾기 — 도펀트 {len(plan['dopants'])} · 배치 {plan['n_configs']:,} ({' · '.join(r['key'].split('_')[0] + ' ' + str(r['n']) for r in plan['dopants'])}) · "
            f"상한 {plan['cap']['hours']} 시간 · 계획 {F.canon_sha(plan)[:12]}…")


def init_run(plan, R, log=print):
    for fn in ('run_meta.json', 'neb_meta.json', 'dft_meta.json', 'refs_meta.json', 'gap_meta.json', 'stage1_meta.json', 'stage2_meta.json'):
        if os.path.exists(os.path.join(R, fn)):
            raise Stop(f'{D._rel(R)} 는 다른 단계의 실행 폴더다 ({fn}) — 섞지 않는다')
    want, mp = {'schema': SCHEMA['meta'], 'manifest_sha256': plan['manifest_sha256'], 'plan_sha256': F.canon_sha(plan)}, os.path.join(R, 'bigcell_meta.json')
    for d in ('rec', 'clock', 'log'):
        os.makedirs(os.path.join(R, d), exist_ok=True)
    if os.path.exists(mp):
        if any(D._read_json(mp).get(k) != v for k, v in want.items()):
            raise Stop(f'{D._rel(R)} 는 다른 봉인 · 계획으로 만든 폴더다 — 섞지 않는다')
        T.heal(R, log)
        return 'exists'
    D._write_json(os.path.join(R, 'bigcell_plan.json'), plan)
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


# ---------------------------------------------------------------- 과제 · 조각
def do_task(run, t, calc, cur=None):
    kind, rest = t.split(':', 1)
    if kind not in ('cfg4', 'cfg3'):
        return dict(T.do_task(run, t, calc, cur), schema=SCHEMA['rec'])
    key, oid = rest.split(':', 1)
    r = dict(run.sys(key, int(kind[3])).relax(calc, *T._orbit_xv(oid)), kind=kind)
    ref = run.old.rec[f'cfg:{key}:{oid}'] if kind == 'cfg3' else run.was(key) if oid == run.was(key)['orbit'] else None
    if ref is not None and ref['energy']['status'] == 'ok':
        d = None if r['energy'].get('value') is None else r['energy']['value'] - ref['energy']['value']
        r['delta_eV'] = d
        if r['state'] != 'ok' or d is None or abs(d) > SAME_EV:
            raise Stop(f'{key}: 1 단계가 이미 이완한 배치의 에너지가 {SAME_EV} eV 넘게 다르거나 상태가 다르다 — 같은 계산기가 아니라 이어 가지 않는다')
    return dict({'schema': SCHEMA['rec'], 'plan': run.sha[:16], 'task': t}, **r)


def work(run, i, n, get_calc, log=print):
    """지금 열린 단계의 과제 가운데 i 번째 몫 (번호 % n == i) → (한 것 · 메모리 부족으로 미룬 것)."""
    clock = T.Clock(run.R, f'{i}/{n}')
    st, ts, todo = run.left()
    left = set(todo)
    mine = [t for k, t in enumerate(ts) if k % n == i and t in left]
    cur, oom, done, own = T.Cur(run.R, i), [], 0, os.path.join(run.R, 'rec', f'{st}.s{i}of{n}.jsonl')
    calc = get_calc() if mine else None
    if mine:
        T.door(run.old, calc)
    for k, t in enumerate(mine, 1):
        clock.tick()
        if T.used_s(run.R) >= CAP['hours'] * 3600:
            raise T.Cap(f"GPU 를 쓴 시간이 이 줄의 상한 {CAP['hours']} 시간에 닿았다 — 사용자에게 묻는다")
        if os.path.exists(os.path.join(run.R, 'STOP')):
            raise T.Paused('사용자가 멈춤을 눌렀다')
        cur.set(stage=st, task=t, k=k, n=len(mine), start=int(time.time()), step='', fmax='')
        try:
            r = do_task(run, t, calc, cur)
        except (Stop, T.Cap, T.Paused):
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
def slim(run, r, keep=T.KEEP_EV):
    """큰 셀의 배치는 도펀트마다 최저에서 keep (eV) 안쪽만 좌표를 남긴다."""
    if r['kind'] != 'cfg4':
        return r
    pre = r['task'].rsplit(':', 1)[0] + ':'
    lo = run.memo(('low', pre), lambda: min((q['energy']['value'] for t, q in run.rec.items() if t.startswith(pre) and q['state'] == 'ok'), default=None))
    v = r['energy'].get('value')
    return r if lo is not None and v is not None and v <= lo + keep else {k: x for k, x in r.items() if k != 'positions_A'}


def export(run, out, log=print):
    if os.path.exists(out):
        raise Stop(f'{D._rel(out)} 가 이미 있다 — 덮어쓰지 않는다')
    tmp = out + '.part'
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    st, _, todo = run.left()
    for fn in ('bigcell_meta.json', 'bigcell_plan.json', 'software.json', 'gpumem.csv'):
        if os.path.exists(os.path.join(run.R, fn)):
            shutil.copyfile(os.path.join(run.R, fn), os.path.join(tmp, fn))
    for name, kinds in {'configs': ('cfg4', 'cfg3'), 'released': ('rel',), 'paths': ('neb',)}.items():
        with open(os.path.join(tmp, f'{name}.jsonl.gz'), 'wb') as raw, gzip.GzipFile(fileobj=raw, mode='wb', filename='', mtime=0, compresslevel=6) as gz:
            for t, r in sorted(run.rec.items()):
                if r['kind'] in kinds:
                    gz.write((json.dumps(slim(run, r), ensure_ascii=False, allow_nan=False) + '\n').encode())
    D._write_json(os.path.join(tmp, 'state.json'), {'stage': st, 'left': len(todo), 'n_records': len(run.rec), 'used_h': round(T.used_s(run.R) / 3600, 3), 'segments': T.segments(run.R),
                                                    'cap': CAP, 'tool': TOOL_SHA16, 'exported': datetime.now().isoformat(timespec='seconds')})
    files = sorted(os.listdir(tmp))
    with open(os.path.join(tmp, 'SHA256SUMS'), 'w', encoding='utf-8') as fh:
        fh.write(''.join(f'{S._sha256_file(os.path.join(tmp, p))}  {p}\n' for p in files))
    os.rename(tmp, out)
    log(f'  내보냄 {len(files) + 1} 파일 · 기록 {len(run.rec):,} · 단계 {st} · 남은 과제 {len(todo)}')


def load_raw(old, plan, raw, keys=None):
    for ln in open(os.path.join(raw, 'SHA256SUMS'), encoding='utf-8'):
        h, p = ln.rstrip('\n').split('  ', 1)
        if S._sha256_file(os.path.join(raw, p)) != h:
            raise Stop(f'{p} 가 SHA256SUMS 와 다르다')
    if F.canon_sha(D._read_json(os.path.join(raw, 'bigcell_plan.json'))) != F.canon_sha(plan):
        raise Stop('올라온 계획이 지금 저장소로 만든 계획과 다르다')
    recs = [json.loads(ln) for name in ('configs', 'released', 'paths') for ln in gzip.open(os.path.join(raw, f'{name}.jsonl.gz'), 'rt', encoding='utf-8')]
    return Big(old, plan, recs=recs, keys=keys)


val = lambda q: q.get('value') if isinstance(q, dict) else None


def terms(run, key, n):
    """→ (빈자리를 떼어 내는 비용 −E2 · 먼 홉 · 탈출 홉의 최저 (없으면 None)) · 못 내면 None."""
    e2, e3 = val(run.e2(key, n)['E2']), run.e3(key, n)
    far, esc = val(e3['E3_far_KRA']), val(e3['E3_escape_min']) if e3['escape_present'] else None
    return None if e2 is None or far is None or (e3['escape_present'] and esc is None) else (-e2, far, esc)


WAYS = {'등록한 열쇠': lambda b, f, x: max(b + f, x if x is not None else -np.inf), '떼어 내는 비용만': lambda b, f, x: b, '비용의 절반 + 먼 홉': lambda b, f, x: b / 2 + f}


def ways(vals, first='Zn_8c'):
    """세는 법 셋 → {이름: {차례 · 갈린 짝 · first 가 맨 앞인가}}. 갈렸다 = 차가 0.05 eV 를 넘는다. vals = {도펀트: (비용 · 먼 홉 · 탈출)}."""
    out = {}
    for name, fn in WAYS.items():
        v = {k: fn(*t) for k, t in vals.items()}
        out[name] = {'차례': sorted(v, key=lambda k: (v[k], k)), '갈린_짝': sorted('–'.join(sorted(p, key=lambda k: v[k])) for p in itertools.combinations(v, 2) if abs(v[p[0]] - v[p[1]]) > TIE_EV),
                     '맨_앞': first in v and all(v[k] - v[first] > TIE_EV for k in v if k != first), '값_eV': v}
    return out


def read_out(run):
    st, _, todo = run.left()
    if st != 'END':
        raise Stop(f'{st} 단계의 과제 {len(todo)} 개가 남았다 — 읽지 않는다')
    dop, vals = {}, {3: {}, BIG: {}}
    for k in run.keys:
        p, ch, was = run.pick4(k), run.changed(k), run.was(k)
        d = {'배치': len(run.orbits(k)), '표지': p['n_reconstructed'], '미수렴': len(p['failed_orbits']), '1_단계의_배치': was['orbit'], '바뀌었나': ch}
        if ch is None:
            d['보류'] = '미수렴 배치가 있어 가장 낮은 배치를 정하지 않는다'
        else:
            b = run.base(k, BIG)
            en = {o: val(run.rec[f'cfg4:{k}:{o}']['energy']) for o in run.orbits(k) if run.rec[f'cfg4:{k}:{o}']['state'] == 'ok'}
            d.update({'가장_낮은_배치': b['orbit'], '작은_셀의_같은_꼴': run.small(k), '낮아진_만큼_eV': en[was['orbit']] - en[b['orbit']],
                      '가까운_배치_eV': {o: e - en[b['orbit']] for o, e in sorted(en.items(), key=lambda t: (t[1], t[0])) if o != b['orbit'] and e - en[b['orbit']] <= NEAR_EV},
                      '큰_셀': {'E1_corr': run.e1(k, BIG)['E1_corr'], '층': S.g2_tier(run.e1(k, BIG)['E1_corr'], run.dec), 'E2': run.e2(k, BIG)['E2'], **{q: v for q, v in run.e3(k, BIG).items() if q.startswith('E3')}}})
            for n in vals:
                t = terms(run, k, n) if run.base(k, n) else None
                if t:
                    vals[n][k] = t
        dop[k] = d
    return {'schema': SCHEMA['out'], 'manifest_sha256': run.ctx['seal'], 'plan_sha256': run.sha, 'dopants': dop,
            'ways': {f'{n}×{n}×{n}': dict(ways(vals[n]), 빠진_도펀트=sorted(set(run.keys) - set(vals[n]))) for n in vals}, 'used_records': len(run.rec)}


def say(res):
    """화면 — 에너지는 찍지 않는다."""
    for k, d in res['dopants'].items():
        if '보류' in d:
            print(f"  {k.split('_')[0]:2s} 배치 {d['배치']} · 미수렴 {d['미수렴']} · 보류")
            continue
        print(f"  {k.split('_')[0]:2s} 배치 {d['배치']} · 표지 {d['표지']} · 가장 낮은 배치 {'바뀜 → ' + d['가장_낮은_배치'].split('|', 2)[2] if d['바뀌었나'] else '그대로'} · 0.10 eV 안의 다른 배치 {len(d['가까운_배치_eV'])}"
              + ('' if d['작은_셀의_같은_꼴'] else ' · ⚠ 작은 셀에 같은 꼴이 없다'))
    for n, w in res['ways'].items():
        for name in WAYS:
            print(f"  {n} · {name}: {' < '.join(k.split('_')[0] for k in w[name]['차례'])} · 갈린 짝 {len(w[name]['갈린_짝'])} · Zn 이 맨 앞 {'예' if w[name]['맨_앞'] else '아니오'}"
                  + (f" · 빠진 도펀트 {' '.join(k.split('_')[0] for k in w['빠진_도펀트'])}" if w['빠진_도펀트'] else ''))


# ---------------------------------------------------------------- 시험 (장난감 계산기)
class _Toy4(T._Toy):
    """큰 셀에서만 Mg 곁 (3.4 Å 안) 의 Li 이 여섯이 아니면 0.4 eV 높다 → 작은 셀의 가장 낮은 배치 (첫 껍질의 빈자리) 가 큰 셀에서는 가장 낮지 않다. stuck4 = 이 도펀트의 큰 셀은 수렴 못 함 ·
    oom4 = 이 도펀트의 큰 셀에서 메모리 부족 · shift = 큰 셀의 에너지에 더하는 값."""

    def __init__(self, *a, stuck4=None, oom4=None, shift=0.0, **kw):
        super().__init__(*a, **kw)
        self.stuck4, self.oom4, self.shift = stuck4, oom4, shift

    def calculate(self, atoms=None, properties=('energy',), system_changes=D.all_changes):
        syms, n = atoms.get_chemical_symbols(), self._n(atoms.cell.array)
        if n == BIG and self.oom4 in syms:
            raise RuntimeError('CUDA out of memory (장난감)')
        super().calculate(atoms, properties, system_changes)
        if n != BIG:
            return
        self.results['energy'] += self.shift
        dop = [s for s in syms if s not in ('Li', 'S')]
        if dop[:1] == ['Mg']:
            li = [i for i, s in enumerate(syms) if s == 'Li']
            if (atoms.get_distances(syms.index('Mg'), li, mic=True) < 3.4).sum() != 6:
                self.results['energy'] += 0.4
        if self.stuck4 and dop[:1] == [self.stuck4]:
            self.results['forces'] = self.results['forces'] + self._rng.normal(size=(len(syms), 3)) * 0.5


TOY = {'Mg_8c': 18, 'F_4a': 8}


def _toy_old(seal, keep=''):
    """장난감 1 단계를 끝까지 돈 것 → (Run · 장난감을 만드는 함수). keep 이 있으면 파일에 두고 다시 쓴다."""
    if keep and os.path.exists(keep):
        ctx, src, plan, recs = pickle.load(open(keep, 'rb'))
    else:
        ctx, src, plan, _ = T._toy_open(seal, small=True)
        toy = _Toy4(float(ctx['a_uma'] ** 3 / 4), press={'F': 1.7, 'Na': -1.7})
        with tempfile.TemporaryDirectory(prefix='li2s_big_') as td:
            T.init_run(ctx, plan, td + '/r', lambda *a: None)
            while T.Run(ctx, src, plan, td + '/r').left()[0] != 'END':
                T.work(T.Run(ctx, src, plan, td + '/r'), 0, 1, lambda: toy, log=lambda *a: None)
            recs = T.read_recs(td + '/r')
        if keep:
            pickle.dump((ctx, src, plan, recs), open(keep + '.tmp', 'wb'))
            os.replace(keep + '.tmp', keep)
    return T.Run(ctx, src, plan, recs=recs), lambda **kw: _Toy4(float(ctx['a_uma'] ** 3 / 4), press={'F': 1.7, 'Na': -1.7}, **kw)


def _fake_main(argv):
    """붙이는 줄 시험의 대역 (test_li2s_bigcell_kgy.py) — 작은 명단과 장난감 계산기로 이 도구의 main 을 그대로 돈다.
    FAKE_S1 = door (0 단계와 다른 에너지) · shift (큰 셀만 1 단계와 다른 에너지) · oom1 (조각이 둘일 때만 메모리 부족) · oom2 (늘) · crash (예순 번째 부름에서 한 번 죽는다) · slow (부를 때마다 0.02 초) · half (조각 0 만 에너지가 다르다)."""
    global _open
    how, keep = os.environ.get('FAKE_S1', ''), os.environ.get('FAKE_S1_CACHE', '')
    old, mk = _toy_old(D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256'], keep)
    plan = make_plan(old, TOY)
    toy = mk(shift=0.05 if how == 'shift' else 0.0, bias={'Zr': 0.05} if how == 'door' or (how == 'half' and '0/2' in argv) else None,
             oom4='Mg' if how == 'oom2' or (how == 'oom1' and any(a.endswith('/2') for a in argv)) else None)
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
    _open = lambda a: (F.check_expect(plan, getattr(a, 'expect_plan', None)), (old, plan, TOY))[1]
    D.load_calc_checked = lambda ctx: (toy, {'fake': True})
    return main(argv)


def _selftest():
    seal = D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256']
    res, quiet, t00 = [], lambda *a: None, time.time()

    def chk(c, msg):
        res.append(bool(c))
        print(('  ok   ' if c else '  FAIL ') + msg, flush=True)

    def stops(fn, needle, exc=Stop):
        try:
            fn()
        except exc as e:
            return needle in str(e)
        return False

    # 진짜 원자료 (계산 없음)
    old = open_old(seal)
    plan = make_plan(old)
    b = Big(old, plan, recs=[])
    chk(plan['n_configs'] == 1034 and len(plan['dopants']) == 6, plan_line(plan))
    ts = b.tasks_C()
    chk(len(ts) == len(set(ts)) == 1034 and [t.split(':')[1] for t in ts[:6]] == list(KEYS) and all(t.split(':', 2)[2] == b.was(k)['orbit'] for t, k in zip(ts, KEYS)), '과제 1,034 · 겹침 없음 · 맨 앞 여섯 = 1 단계가 심은 배치')
    chk(all(b.small(k, b.was(k)['orbit']) == old.base(k, 3)['orbit'] for k in KEYS), '1 단계가 심은 배치의 작은 셀 짝 = 1 단계의 가장 낮은 배치')
    led = {d['id']: d for d in D._read_json(os.path.join(S.ROOT, 'db/governance/decisions.json'))['decisions']}[CAP['decision']]
    chk(led['decision_state'] == 'active' and led['machine']['cap_gpu_h'] == CAP['of_hours'] and led['machine']['near_configs_eV'] == NEAR_EV and led['machine']['targets'] == len(KEYS)
        and '모두 1,034 개' in led['rules_text'], '결정이 비준돼 있고 상한 · 가까운 배치 · 대상의 수가 같다')
    chk(stops(lambda: make_plan(old, dict(KEYS, Zn_8c=17)), '개 ≠ 결정에 적은'), '음성: 배치 수가 결정과 다르면 멈춘다')
    keep, RAW = globals()['RAW1'], RAW1
    globals()['RAW1'] = (RAW[0], '0' * 64)
    chk(stops(lambda: open_old(seal), '박아 둔 지문'), '음성: 1 단계 원자료의 지문이 다르면 멈춘다')
    globals()['RAW1'] = keep
    v = {'Zn_8c': (.1, .3, .2), 'Al_8c': (.2, .3, None), 'Mg_8c': (.12, .36, .1)}
    w = ways(v)
    chk(w['등록한 열쇠']['맨_앞'] and not w['떼어 내는 비용만']['맨_앞'] and w['비용의 절반 + 먼 홉']['차례'][0] == 'Zn_8c' and 'Zn_8c–Al_8c' in w['떼어 내는 비용만']['갈린_짝'], '세는 법 셋 — 0.05 eV 를 넘어야 갈린 것이다')
    chk(ways({'Zn_8c': (.1, .3, .9), 'Al_8c': (.2, .3, None)})['등록한 열쇠']['차례'] == ['Al_8c', 'Zn_8c'], '탈출 홉이 더 높으면 그 값이 열쇠다')

    # 작은 명단으로 끝까지
    told, mk = _toy_old(seal, os.environ.get('BIG_TOY', ''))      # 장난감 1 단계 (≈ 100 초) — 파일을 주면 거기 두고 다시 쓴다
    tplan, toy = make_plan(told, TOY), mk()
    with tempfile.TemporaryDirectory(prefix='li2s_big_') as td:
        R = td + '/run'
        chk(init_run(tplan, R, quiet) == 'new' and init_run(tplan, R, quiet) == 'exists', '실행 폴더 만들기 · 다시 붙기')
        chk(stops(lambda: init_run(plan, R, quiet), '다른 봉인'), '음성: 다른 계획의 폴더와 섞지 않는다')
        seen = []
        while (st := Big(told, tplan, R, keys=TOY).left()[0]) != 'END':
            seen.append(st)
            for i in range(2):
                work(Big(told, tplan, R, keys=TOY), i, 2, lambda: toy, log=quiet)
        run = Big(told, tplan, R, keys=TOY)
        chk(seen == ['C', 'S', 'R', 'N'], f"두 조각으로 끝까지 — 단계 {' → '.join(seen)} · 기록 {len(run.rec)}")
        chk(run.changed('Mg_8c') is True and run.changed('F_4a') is False and run.moved() == ['Mg_8c'], '큰 셀에서 가장 낮은 배치가 바뀐 도펀트만 다시 낸다')
        chk(not any('F_4a' in t for t in run.rec if not t.startswith('cfg4')) and run.e2('F_4a', BIG) == told.e2('F_4a', BIG) and run.e3('F_4a', BIG) == told.e3('F_4a', BIG), '그대로인 도펀트의 값은 1 단계 것 그대로다')
        lo = min((run.rec[f'cfg4:Mg_8c:{o}']['energy']['value'], o) for o in run.orbits('Mg_8c') if run.rec[f'cfg4:Mg_8c:{o}']['state'] == 'ok')
        chk(run.base('Mg_8c', BIG)['orbit'] == lo[1] and lo[0] < told.base('Mg_8c', BIG)['energy']['value'], '바뀐 배치 = 큰 셀에서 가장 낮은 것')
        chk(O.embed(run.sys('Mg_8c').fam, *T._orbit_xv(run.small('Mg_8c')), S._cell(BIG), beyond=S.need(run.dec, 'D12'))[3]['big_orbit'] == lo[1], '작은 셀의 짝을 심으면 그 배치가 된다')
        chk({t.split(':')[1] for t in run.rec if t.split(':')[0] in ('rel', 'neb')} == {'Mg_8c@4', 'Mg_8c@3'} and all('positions_A' in (run.rec[t]['neb'] or {'positions_A': 1}) for t in run.rec if t.startswith('neb:Mg_8c@3')),
            '바뀐 도펀트는 두 셀의 풀어낸 상태와 경로를 낸다 · 작은 셀의 경로는 상 좌표를 남긴다')
        e2 = run.e2('Mg_8c', BIG)['E2']['value']
        rel = [r for t, r in run.rec.items() if t.startswith('rel:Mg_8c@4')]
        chk(len(rel) == 1 and abs(e2 - (lo[0] - rel[0]['energy']['value'])) < 1e-9, '떼어 내는 비용 = 새 배치와 풀어낸 상태의 차')
        res1 = read_out(run)
        chk(res1['dopants']['Mg_8c']['바뀌었나'] and res1['dopants']['F_4a']['낮아진_만큼_eV'] == 0 and res1['dopants']['Mg_8c']['낮아진_만큼_eV'] > .1 and set(res1['ways']) == {'3×3×3', '4×4×4'}, '판독 — 바뀐 것과 그대로인 것')
        out = td + '/raw'
        export(run, out, quiet)
        chk(stops(lambda: export(run, out, quiet), '이미 있다'), '음성: 묶음을 덮어쓰지 않는다')
        back = load_raw(told, tplan, out, TOY)
        chk(read_out(back) == res1, '올라온 묶음에서 같은 답')
        chk(any('positions_A' not in r for t, r in back.rec.items() if t.startswith('cfg4')) and 'positions_A' in back.rec['cfg4:Mg_8c:' + lo[1]], '먼 배치의 좌표만 덜어 낸다')
        chk(stops(lambda: load_raw(told, plan, out, TOY), '다르다'), '음성: 다른 계획의 묶음은 읽지 않는다')
        with open(out + '/state.json', 'a') as fh:
            fh.write(' ')
        chk(stops(lambda: load_raw(told, tplan, out, TOY), 'SHA256SUMS'), '음성: 묶음이 바뀌었으면 읽지 않는다')
        part = Big(told, tplan, recs=[r for t, r in run.rec.items() if not t.startswith('neb')], keys=TOY)
        chk(stops(lambda: read_out(part), '남았다'), '음성: 덜 끝난 런은 읽지 않는다')
        chk(stops(lambda: Big(told, tplan, recs=[dict(next(iter(told.rec.values())))], keys=TOY), '이 도구의 것이 아니다'), '음성: 1 단계의 기록은 섞지 않는다')
        cap0 = CAP['hours']
        for name, kw, needle in (('shift', {'shift': .05}, '같은 계산기가 아니라'), ('door', {'bias': {'Zr': .05}}, '문 앞 확인')):
            r2 = f'{td}/{name}'
            init_run(tplan, r2, quiet)
            chk(stops(lambda: work(Big(told, tplan, r2, keys=TOY), 0, 1, lambda: mk(**kw), log=quiet), needle) and not Big(told, tplan, r2, keys=TOY).rec, f'음성: {name} — 1 단계 (0 단계) 와 에너지가 다르면 첫 과제에서 멈춘다')
        r3 = td + '/stuck'
        init_run(tplan, r3, quiet)
        T_ctx = dict(told.ctx, steps=40)
        slow = T.Run(T_ctx, told.src, told.plan, recs=list(told.rec.values()))
        rec3 = [r for t, r in run.rec.items() if t.startswith('cfg4:F_4a')]
        D.append_jsonl(r3 + '/rec/C.s0of1.jsonl', rec3[0])
        for r in rec3[1:]:
            D.append_jsonl(r3 + '/rec/C.s0of1.jsonl', r)
        q = Big(slow, tplan, r3, keys=TOY)
        first = q.tasks_C()[0]
        for t in q.left()[2]:
            if t != first:
                D.append_jsonl(r3 + '/rec/C.s0of1.jsonl', do_task(q, t, mk(stuck4='Mg')))
            else:
                D.append_jsonl(r3 + '/rec/C.s0of1.jsonl', run.rec[t])
        q = Big(slow, tplan, r3, keys=TOY)
        h = read_out(q)
        chk(q.left()[0] == 'END' and q.changed('Mg_8c') is None and '보류' in h['dopants']['Mg_8c'] and h['ways']['4×4×4']['빠진_도펀트'] == ['Mg_8c'], '음성: 수렴 못 한 배치가 있으면 그 도펀트는 보류하고 다음 단계로 안 간다')
        os.makedirs(td + '/capped/clock')
        init_run(tplan, td + '/capped', quiet)
        with open(td + '/capped/clock/1.txt', 'w') as fh:
            fh.write(f'{time.time() - cap0 * 3600 - 100:.0f} {time.time() - 50:.0f}\n')
        chk(stops(lambda: work(Big(told, tplan, td + '/capped', keys=TOY), 0, 1, lambda: toy, log=quiet), '상한 4 시간', T.Cap), '음성: 쓴 시간이 상한이면 새 과제를 시작하지 않는다')
        r4 = td + '/oom'
        init_run(tplan, r4, quiet)
        d_, oom = work(Big(told, tplan, r4, keys=TOY), 0, 1, lambda: mk(oom4='Mg'), quiet)
        chk(len(oom) == TOY['Mg_8c'] and d_ == TOY['F_4a'], '메모리 부족은 적지 않고 미룬다')
    ok = sum(res)
    print(f'selftest: {ok}/{len(res)} · {time.time() - t00:.0f} s')
    return 0 if ok == len(res) else 1


# ---------------------------------------------------------------- CLI
def _open(a):
    old = open_old(a.expect_seal)
    plan = make_plan(old)
    F.check_expect(plan, getattr(a, 'expect_plan', None))
    return old, plan, KEYS


def _open_run(a):
    old, plan, keys = _open(a)
    meta = D._read_json(os.path.join(a.run, 'bigcell_meta.json'))
    if meta.get('plan_sha256') != F.canon_sha(plan) or meta.get('manifest_sha256') != old.ctx['seal']:
        raise Stop('실행 폴더의 봉인 · 계획이 지금 것과 다르다')
    return Big(old, plan, a.run, keys=keys)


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
            print(plan_line(_open(a)[1]))
        elif a.cmd == 'init':
            plan = _open(a)[1]
            print(f'  실행 폴더 {init_run(plan, a.run)} · {plan_line(plan)}')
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
            old, plan, keys = _open(a)
            res = read_out(load_raw(old, plan, a.raw, keys))
            D._write_json(a.out, res)
            say(res)
        else:
            ap.print_help()
            return 2
    except T.Cap as e:
        print(f'⏸ {e}', flush=True)
        return 5
    except T.Paused as e:
        print(f'⏸ {e}', flush=True)
        return 6
    except (Stop, S.GateRefused, S.OpenDecision, O.OpenDecision) as e:
        print(f'⛔ {e}', flush=True)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
