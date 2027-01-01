#!/usr/bin/env python3
"""Li₂S 양극 도핑 2 단계 — UMA 로 낸 말 가운데 DFT 에서도 남는 말을 본다: 대상 파일 · 잡 차례 · 입력 · 출력 확인 · 회수. 판정은 li2s_stage2_read.py 가 한다.
(트랙 Li₂S 양극 도핑 · 1저자 = 재민 · 계산 쪽 결정 = 사용자 · 규칙 = 결정 D-2026-12-28-li2s-stage2-dft-check 의 rules_text =
 등록 db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json 개정 1)

  python3 tools/doping/li2s_stage2.py --selftest
  python3 tools/doping/li2s_stage2.py targets  --expect-seal <봉인> --out F                               (저장소 · 1 단계와 큰 셀 다시 찾기를 읽은 뒤)
  python3 tools/doping/li2s_stage2.py barriers --expect-seal <봉인> --targets F --read <A · B 의 판독> --out F2   (저장소 · A · B 를 읽은 뒤 → 묶음 C 의 대상)
  python3 tools/doping/li2s_stage2.py check    --expect-seal <봉인> [--qe-out F] [--write-sw F]            (봉인 · pw.x 의 판 — UMA 는 안 쓰므로 그 판은 보지 않고 적기만 한다)
  python3 tools/doping/li2s_stage2.py dft-plan --expect-seal <봉인> --targets F --bundle A|B|C [--expect-plan H]          (검사 · CPU · 몇 초)
  python3 tools/doping/li2s_stage2.py dft-init --expect-seal <봉인> --targets F --bundle A|B|C --run R [--pp-tar T] [--expect-plan H]
  python3 tools/doping/li2s_stage2.py dft-next | dft-check --job J | dft-cost | dft-collect | status | export --out D       (러너가 부른다)
  python3 tools/doping/li2s_stage2.py upload   --expect-seal <봉인> --run R --repo <저장소 폴더> --label kgy|gabia        (묶어서 커밋 하나로 올린다 · GitHub 아이디와 토큰을 묻는다)

묶음 (한 묶음 = 실행 폴더 하나 · 기계 하나):
  A  작은 셀 (3×3×3 · kgy): 도펀트마다 가장 낮은 배치의 이온 이완 (큰 셀에서 다시 찾아 배치가 바뀐 도펀트는 앞의 것과 새것을 둘 다) · 공공을 풀어낸 상태의 이온 이완 ·
     두 셀 가운데 하나에서라도 0.10 eV 안에 든 다른 배치의 단일점 (없으면 둘째 하나) · 그 단일점이 0.05 eV 넘게 낮을 때만 그 배치의 이온 이완 (규칙 R4) · 부피 보정의 B 일곱 점 · 기준상 아홉의 vc-relax
  B  큰 셀 (4×4×4 · Γ 한 점 · gabia): 도펀트마다 가장 낮은 배치와 풀어낸 상태를 UMA 가 이완한 좌표 그대로 단일점 · 무도핑 하나 · 작은 셀의 같은 두 상태를 Γ 한 점으로
  C  장벽 (3×3×3 · kgy · A 와 B 를 읽은 뒤 · 보류되지 않은 도펀트만): 견줌 둘 (0 단계에서 DFT 로 끝까지 푼 Zr · Cu/I 홉의 UMA 안장점 단일점) 이 맨 먼저 — 규칙 R1 을 못 지나면 거기서 멈춘다 →
     도펀트마다 먼 홉의 끝점 이온 이완 · 먼 홉의 안장점 단일점 · 탈출 홉의 안장점 단일점 (UMA 에서 가장 낮은 홉과 그 0.05 eV 안의 홉). 안장점은 UMA 가 찾은 것이고 DFT 로는 한 번씩만 센다.
  띠틈은 이번 차수에 없다.

하는 일:
  · targets: 1 단계 원자료와 큰 셀 다시 찾기의 원자료 (지문 고정) 에서 구조를 모아 DFT 셀로 옮긴 파일을 만든다. 견줄 UMA 값도 같이 적는다 — 그 뒤로는 앞 자료를 다시 열지 않는다.
    입력은 build_neb_inputs.neutral_cell_inputs 의 글 그대로다 (숫자의 두 번째 사본을 안 둔다).
  · 새 원소의 PP 는 GBRV 배포 묶음 (지문 고정) 에서 원소마다 하나를 꺼내고 이름 · 지문을 실행 폴더에 적는다.
  · dft-next: 다음 잡 하나. 기록된 잡은 지나가고, 앞 잡이 안 됐으면 건너뛰고, 끊긴 이완은 이어서 돈다.

⛔ 이 도구가 못 하는 것
  · 에너지를 화면에 찍지 않는다 — 값은 기록 파일에만 있다. 이유 글에 든 소수는 가린다. 판정하지 않는다 (li2s_stage2_read.py).
  · 여섯 밖의 도펀트는 보지 않는다. +U 를 안 얹는다. 큰 셀에서는 이완하지 않는다 (UMA 의 좌표에서 한 번 센다).
  · ZnS 의 쌓임만 다른 꼴 100 가지는 돌리지 않는다 (UMA 로 이긴 꼴과의 차를 대상 파일에 적는다). pw.x 를 돌리지 않고 GPU 가 비었는지 보지 않는다 (러너 run_li2s_stage0_kgy.sh MODE=S2 의 몫).
  · selftest 의 출력은 가짜다 — 실제 수렴 · 시간 · 메모리는 못 본다.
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

# ---------------------------------------------------------------- 박아 둔 것 (결정의 글과 수 — 시험이 견준다)
RULE = 'D-2026-12-28-li2s-stage2-dft-check'
CAP_GPUH, TOP_K, MAX_VC = 60, S.K_STAGE2, 10
CAP = {'A': 30, 'B': 12, 'C': 14}   # 묶음마다의 몫 (GPU-h) — UMA 다시 찾기 4 + A 30 + B 12 + 장벽 C 14 = 60
KEYS = ('Zn_8c', 'Al_8c', 'Ga_8c', 'Mg_8c', 'Cl_4a', 'Br_4a')      # 순위에 든 여섯 (다섯 + 다섯째와 비긴 채 잘린 Br)
ARR_EV, NEAR_EV, ALT_EV = 0.05, 0.10, 0.05      # R4 이만큼 넘게 낮으면 그 배치도 이완 (eV/셀) · 함께 볼 배치의 창 (eV/셀) · 기준상의 다른 꼴 (eV/묶음)
MAX_NAT, MAX_ELEC = 81, 400         # 기준상 vc-relax 의 크기 상한
VC_IDS = {'mp-10695', 'mp-1106183', 'mp-3647', 'mp-1315', 'mp-1185319', 'mp-976280', 'mp-1185942', 'mp-22905', 'mp-13032'}      # 비준된 글의 여덟 (ZnS · LiAlS2 · LiGaS2 · MgS · LiCl · LiBr · MgS · LiCl) +
#   MgS 의 셋째 꼴 (2 원자): 같은 창 (0.05 eV/묶음) 에 드는데 그 글이 빠뜨렸다 — 비준된 상한 (열 잡) 안이라 더했다 (등록의 덧붙임 2026-12-30)
STACK = {'ZnS'}                     # 쌓임만 다른 꼴이 100 가지인 화학식 — 어느 것을 써도 E1 이 거의 같아 이긴 꼴만 돌린다
LEDGER = {'cap_gpu_h': CAP_GPUH, 'top_k': TOP_K, 'max_reference_vc_relax': MAX_VC, 'saddle_calibration_eV': 0.05, 'saddle_force_eV_per_A': 0.25, 'on_exceed': 'stop_and_ask', 'targets': len(KEYS),
          'saddle_force_l2_eV_per_A': 0.41, 'near_configs_eV': NEAR_EV, 'alt_phase_eV': ALT_EV, 'k_check_eV': 0.05, 'nonbinding_escape_eV': 0.2}
PP_TAR = {'url': 'https://www.physics.rutgers.edu/gbrv/all_pbe_UPF_v1.5.tar.gz', 'sha256': '4ebfeaa4c9d916c1ac2da6e89ec888fdffce096714f1956db01fea5ec9c9e4f0'}
RAW07 = ('db/raw/li2s_cathode_doping_stage0_2026_12_24/kgy_s07', '32dee26b4dfa9b786749ea209ca6da95be05cb3af6dec15c2e8924a35989c4c1')      # 0 단계 기준상 DFT (refs_collect/refs_dft.json)
OUTS = 'db/raw/li2s_cathode_doping_stage2_2026_12_30'      # 결과가 올라갈 자리 (안에 <기계>_<묶음>_<날짜_시각>)
RAWB = ('db/raw/li2s_cathode_doping_bigcell_2026_12_30/kgy_END_0', '663fa5b11f3f7a44211a34b987ea054f1714af8c47e5b9f41a657d03cbf0136c')      # 큰 셀 다시 찾기 (1 단계 원자료의 지문은 li2s_bigcell.RAW1)
SCHEMA = {'targets': 'li2s_s2_targets/v2', 'barriers': 'li2s_s2_barriers/v1', 'read': 'li2s_s2_read/v1', 'plan': 'li2s_s2_plan/v2', 'meta': 'li2s_s2_run/v2', 'job': 'li2s_s2_job/v2', 'out': 'li2s_s2_collect/v2'}
IO = {k: {'input': i + '.in', 'out': i + '.out'} for k, i in (('sp', 'scf'), ('relax', 'relax'), ('vcrelax', 'vcrelax'))}
RUN_FILES = ('run_meta.json', 'neb_meta.json', 'dft_meta.json', 'refs_meta.json', 'gap_meta.json', 'stage1_meta.json', 'bigcell_meta.json')
RAW03 = ('db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s03', 'dea09f578c2b0362de7c2ab61afc040f690ccc383322983b9ee532a3a59a2778')      # 0 단계 UMA 경로 (견줌 둘의 안장점)
RAW05 = ('db/raw/li2s_cathode_doping_stage0_2026_12_17/kgy_s05', '696d351db8179af3f27b91138d08219c856de568107f11ff132cb901c3a35d1c')      # 0 단계 DFT NEB (견줌 둘의 끝난 장벽)
CAL, ESC_EV, ESC_MAX = ('Zr', 'CuI'), 0.05, 3      # 견줌 둘 · 가장 낮은 탈출 홉에서 이만큼 (eV) 안의 홉도 함께 센다 · 도펀트의 배치 하나에 많아야 셋
R1_EV = LEDGER['saddle_calibration_eV']            # 규칙 R1 — UMA 안장점으로 낸 DFT 장벽과 끝난 DFT 장벽의 차
GAMMA, K_AUTO = [1, 1, 1], 'K_POINTS automatic\n  1 1 1 0 0 0'


# ---------------------------------------------------------------- 대상 파일 (1 단계 · 큰 셀 다시 찾기 → 구조와 견줄 값)
def pinned_file(root, pin, rel):
    """회수 폴더의 파일 하나 — 폴더의 SHA256SUMS 지문 · 파일 지문이 맞을 때만 그 자리를 준다."""
    base, want = pin
    p = os.path.join(root, base, 'SHA256SUMS')
    if not os.path.isfile(p) or S._sha256_file(p) != want:
        raise Stop(f'{base}/SHA256SUMS 가 없거나 박아 둔 지문과 다르다')
    sums = {q[2:] if q.startswith('./') else q: h for h, q in (ln.rstrip('\n').split('  ', 1) for ln in open(p, encoding='utf-8'))}
    f = os.path.join(root, base, rel)
    if sums.get(rel) is None or not os.path.isfile(f) or S._sha256_file(f) != sums[rel]:
        raise Stop(f'{base}/{rel} 가 SHA256SUMS 와 다르다 (또는 없다)')
    return f


def pinned_json(root, pin, rel):
    return D._read_json(pinned_file(root, pin, rel))


def _val(tv, what):
    if not S.is_ok(tv):
        raise Stop(f"{what}: 값이 ok 가 아니다 ({tv.get('status')})")
    return float(tv['value'])


def cell_dft(ctx, n):
    """DFT 로 이완한 Li₂S 격자의 n×n×n 셀 (행 = 축 · Å)."""
    return S._cell(n).L * (D.dft_host(ctx)['a_conv_A'] / 4.0)


def to_dft(ctx, pos, n):
    """UMA 셀의 좌표 → 같은 분율 좌표의 DFT 셀 (n = 3 이면 li2s_stage0_run.to_dft_positions 와 같다)."""
    return D._round_pos(np.asarray(pos, float) @ np.linalg.inv(S._cell(n).L * (ctx['a_uma'] / 4.0)) @ cell_dft(ctx, n))


def row(ctx, sy, x, v, pos, what):
    """배치 (x, v) 의 UMA 좌표 → DFT 셀의 구조 줄. 자리 검사를 지나야 한다."""
    at, smap = sy.build(x, v)
    syms, Q = at.get_chemical_symbols(), to_dft(ctx, pos, sy.n)
    if len(Q) != len(syms):
        raise Stop(f'{what}: 좌표 수가 원자 수와 다르다')
    dop = [i for i, s in enumerate(syms) if s not in ('Li', 'S')]
    if S.site_check(np.asarray(Q, float), S._cell(sy.n), D.dft_host(ctx)['a_conv_A'], smap, dop, symbols=syms, cell_A=cell_dft(ctx, sy.n))['reconstructed']:
        raise Stop(f'{what}: DFT 셀로 옮긴 구조가 자리 검사에서 바뀐다')
    return {'n': sy.n, 'symbols': syms, 'smap': [list(s) for s in smap], 'positions_A': Q}


def dopant(ctx, old, big, key, tag, rank):
    """도펀트 하나 → 대상 줄: 작은 셀의 배치 C (첫째 = 지금 쓰는 것 · 둘째 = 바뀌기 전 것) · 풀어낸 상태 R · 가까운 배치 N · 큰 셀의 둘 · 견줄 UMA 값 (C 의 첫째에서 잰 차)."""
    ch, sy, sy4, info = big.changed(key), old.sys(key), old.sys(key, 4), old.rows[key]
    if ch is None or big.base(key) is None or big.base(key, 4) is None:
        raise Stop(f'{key}: 큰 셀에서 가장 낮은 배치를 정하지 못했거나 작은 셀에 같은 꼴이 없다 — 사용자 결정')
    E = lambda r: _val(r['energy'], f"{key} {r.get('task') or r.get('orbit')}")
    cfg = {o: old.rec[f'cfg:{key}:{o}'] for o in S.expected_orbits_for_family(info['site'], info['kv'])}
    cfg = {o: r for o, r in cfg.items() if r['state'] == 'ok'}
    big4 = {o: E(big.rec[f'cfg4:{key}:{o}']) for o in big.orbits(key) if big.rec[f'cfg4:{key}:{o}']['state'] == 'ok'}
    used = [(big, big.base(key))] + ([(old, old.base(key))] if ch else [])          # 배치가 그대로인 도펀트의 big.base 는 1 단계의 것이다
    e0 = E(used[0][1])
    t = {'tag': tag, 'key': key, 'rank': rank, 'element': info['el'], 'site': info['site'], 'k_V': info['kv'], 'comp': dict(sy.comp), 'comp4': dict(sy4.comp), 'changed': ch, 'C': [], 'R': [], 'N': []}
    for i, (run, b) in enumerate(used):
        t['C'].append(dict(row(ctx, sy, b['x'], b['v'], b['positions_A'], f"{key} {b['orbit']}"), orbit=b['orbit'], uma_dE=E(b) - e0, R=[]))
        for w in b['v']:
            r = (big if ch and i == 0 else old).rec[f'rel:{key}@3:{w}']
            if r['far']['is_self']:
                raise Stop(f'{key}: 제자리가 가장 멀다 — 풀어낸 상태가 따로 없다 (사용자 결정)')
            j = next((j for j, q in enumerate(t['R']) if q['orbit'] == r['orbit']), None)
            if j is None:
                j = len(t['R'])
                t['R'].append(dict(row(ctx, sy, tuple(r['X']), tuple(r['V']), r['positions_A'], f"{key} 풀어낸 상태 {r['orbit']}"), orbit=r['orbit'], uma_dE=E(r) - e0))
            elif abs(E(r) - e0 - t['R'][j]['uma_dE']) > P.SAME_EV:
                raise Stop(f"{key}: 같은 꼴 {r['orbit']} 의 UMA 값이 두 기록에서 다르다")
            t['C'][i]['R'] = sorted(set(t['C'][i]['R']) | {j})
    # 가까운 배치 — 두 셀 가운데 하나에서라도 0.10 eV 안 (R4)
    main, lo, lo4 = {c['orbit'] for c in t['C']}, min(E(r) for r in cfg.values()), min(big4.values())
    near = {o for o, r in cfg.items() if E(r) - lo <= NEAR_EV} | {big.small(key, o) for o, e in big4.items() if e - lo4 <= NEAR_EV}
    t['no_small_twin'] = sorted(o for o, e in big4.items() if e - lo4 <= NEAR_EV and big.small(key, o) is None)      # 작은 셀에 같은 꼴이 없어 DFT 로 못 보는 것
    near = sorted(near - main - {None}, key=lambda o: (E(cfg[o]), o)) or sorted((o for o in cfg if o not in main), key=lambda o: (E(cfg[o]), o))[:1]
    for o in near:
        if not cfg[o].get('positions_A'):
            raise Stop(f'{key}: 배치 {o} 의 좌표가 올라온 묶음에 없다 (창 밖) — 사용자 결정')
        t['N'].append(dict(row(ctx, sy, *P._orbit_xv(o), cfg[o]['positions_A'], f'{key} {o}'), orbit=o, uma_dE=E(cfg[o]) - e0))
    # 큰 셀의 둘 — 가장 낮은 배치와 거기서 풀어낸 상태 가운데 낮은 것 · 그 작은 셀 짝
    b4, e2 = big.base(key, 4), big.e2(key, 4)
    w4 = e2['released_winner']['w']
    r4 = (big if ch else old).rec[f'rel:{key}@4:{w4}']
    if len(t['C'][0]['R']) != 1:
        raise Stop(f'{key}: 큰 셀에서 풀어낸 상태의 작은 셀 짝이 하나로 정해지지 않는다 — 사용자 결정')
    t['big'] = {'C': dict(row(ctx, sy4, b4['x'], b4['v'], b4['positions_A'], f'{key} 큰 셀 가장 낮은 배치'), orbit=b4['orbit']),
                'R': dict(row(ctx, sy4, tuple(r4['X']), tuple(r4['V']), r4['positions_A'], f'{key} 큰 셀 풀어낸 상태'), orbit=r4['orbit']), 'small': [0, t['C'][0]['R'][0]], 'uma_cost_eV': E(r4) - E(b4)}
    # 견줄 UMA 값
    e1 = {3: big.e1(key, 3), 4: big.e1(key, 4)}
    t['uma'] = {str(n): {'E1_raw': _val(e['E1_raw'], f'{key} E1'), 'E1_corr': _val(e['E1_corr'], f'{key} E1_corr'), 'tier': S.g2_tier(e['E1_corr'], old.dec)} for n, e in e1.items()}
    t['win'] = [{k: d[k] for k in ('name', 'material_id', 'alpha')} for d in e1[3]['decomposition']]
    if [d['material_id'] for d in e1[4]['decomposition']] != [d['material_id'] for d in t['win']]:
        raise Stop(f'{key}: 두 셀에서 이긴 분해가 다르다')
    return t


def make_targets(ctx, old, big, res, src0, pins, root=None):
    """1 단계 · 큰 셀 다시 찾기 → 대상 파일 (사전). 순위에 걸린 것이 남아 있거나 · 여섯이나 기준상이 비준한 것과 다르면 Stop (사용자 결정)."""
    import li2s_bigcell as B
    rk = res['ranking']
    if rk.get('stage2_blocked_reasons'):
        raise Stop(f"1 단계 순위에 막힌 까닭이 남아 있다: {' · '.join(map(str, rk['stage2_blocked_reasons']))[:300]}")
    top = rk['ranked'][:len(KEYS)]
    if [r['element'] for r in top[:TOP_K]] != list(rk.get('stage2') or []) or [f"{r['element']}_{r['state']}" for r in top] != list(KEYS) or len(rk['ranked']) != len(KEYS):
        raise Stop('순위의 여섯이 비준한 여섯과 다르다')
    if big.left()[0] != 'END':
        raise Stop('큰 셀 다시 찾기가 다 끝난 것이 아니다')
    src1 = old.src
    T = {'schema': SCHEMA['targets'], 'manifest_sha256': ctx['seal'], 'decision': RULE, 'src': [list(p) for p in pins], 'stage1_plan_sha256': res['plan_sha256'], 'bigcell_plan_sha256': big.sha,
         'cells_A': {str(n): np.round(cell_dft(ctx, n), 8).tolist() for n in (3, 4)}, 'targets': [dopant(ctx, old, big, k, f't{i}', i) for i, k in enumerate(KEYS, 1)]}
    # 기준상 — 이긴 분해에 드는 상 + 같은 화학식에서 UMA 로 0.05 eV/묶음 안의 다른 꼴 (0 단계에 DFT 값이 있으면 그것을 쓴다)
    root = root or S.ROOT
    done = {F.LI2S_ID: src0.li2s_dft['energy_eV_fu']}
    for pid, j in pinned_json(root, RAW07, 'refs_collect/refs_dft.json')['jobs'].items():
        if j['state'] == 'ok':
            done[pid] = float(j['energy_eV_fu'])
    fu = lambda pid: _val(old.rec[f'phase:{pid}']['energy'], f'기준상 {pid}') / src1.phases[pid]['n_fu']
    need, others = {}, []
    for t in T['targets']:
        for d in t['win']:
            pid = d['material_id']
            cand = [(pid, 0.0)]
            if pid != F.LI2S_ID:          # Li₂S 는 도핑 셀의 바탕이다 (다른 꼴이 더 낮으면 1 단계가 멈췄다)
                form = src1.phases[pid]['formula']
                same = [(q, float(d['alpha']) * (fu(q) - fu(pid))) for q in src1.phases if src1.phases[q]['formula'] == form and q != pid and (old.rec.get(f'phase:{q}') or {}).get('state') == 'ok']
                same = [x for x in same if x[1] <= ALT_EV]
                out = [x for x in same if form in STACK or src1.phases[x[0]]['nat'] > MAX_NAT]
                if out:
                    others.append({'formula': form, 'for': t['key'], 'n': len(out), 'within_0.01_eV': sum(abs(x[1]) <= 0.01 for x in out), 'max_dE_eV': max(x[1] for x in out), 'ids': sorted(x[0] for x in out)})
                cand += [x for x in same if x not in out]
            for q, _ in cand:
                if q not in done and src1.phases[q]['nat'] > MAX_NAT:
                    raise Stop(f"기준상 {src1.phases[q]['name']} 이 {src1.phases[q]['nat']} 원자다 (> {MAX_NAT}) — 사용자 결정")
                a = need.setdefault(q, {'alpha_max': 0.0, 'keys': [], 'win': False})
                a['alpha_max'], a['win'] = max(a['alpha_max'], float(d['alpha'])), a['win'] or q == pid
                a['keys'].append(t['key'])
    T['known_phases'] = {p: done[p] for p in sorted(need) if p in done}
    T['counts'] = {p: dict(src1.phases[p]['counts']) for p in sorted(need)}
    T['other_forms'] = others          # 0.05 eV 안이지만 돌리지 않는 꼴 (쌓임만 다르거나 81 원자를 넘는다)
    T['phases'] = []
    for pid in sorted((p for p in need if p not in done), key=lambda q: (src1.phases[q]['nat'], q)):
        p, at = src1.phases[pid], src1.atoms_of(pid)
        T['phases'].append({'id': pid, 'name': p['name'], 'formula': p['formula'], 'counts': dict(p['counts']), 'n_fu': p['n_fu'], 'nat': p['nat'], 'file_sha256': p['file_sha256'],
                            'alpha_max': need[pid]['alpha_max'], 'win': need[pid]['win'], 'keys': need[pid]['keys'], 'symbols': at.get_chemical_symbols(),
                            'cell_A': np.asarray(at.cell.array, float).tolist(), 'positions_A': np.asarray(at.positions, float).tolist()})
    if {p['id'] for p in T['phases']} != VC_IDS or len(T['phases']) > MAX_VC:
        raise Stop(f"이완할 기준상이 정해 둔 아홉과 다르다 ({', '.join(p['id'] for p in T['phases'])}) — 사용자 결정")
    # B₀ — DFT 프리미티브 Li₂S 일곱 점 (UMA 와 같은 부피 비)
    h = ctx['m']['host']
    prim = np.asarray(h['uma']['prim_cell_A'], float) * (float(h['dft']['a_conv_A']) / float(ctx['a_uma']))
    if abs(abs(float(np.linalg.det(prim))) - float(h['dft']['V_prim_A3'])) > 1e-3:
        raise Stop('DFT 프리미티브 셀의 부피가 봉인 host.dft 와 다르다')
    T['eos'] = {'fractions': [float(x) for x in S.b0_fractions(ctx['dec'])], 'prim_cell_A': prim.tolist(), 'V_ref_A3': float(h['dft']['V_prim_A3'])}
    # 무도핑 큰 셀 (이상 자리 — 대칭이라 힘이 0 이다)
    at, _ = O.build_atoms(O.Family(S._cell(4), '4a', 0), (), (), D.dft_host(ctx)['a_conv_A'], 'S')
    T['host4'] = {'n': 4, 'symbols': at.get_chemical_symbols(), 'smap': None, 'positions_A': D._round_pos(at.positions), 'orbit': 'undoped_n4'}
    return T


def open_sources(seal, root=None):
    """봉인 · 1 단계 · 큰 셀 다시 찾기의 원자료 (지문을 박아 둔 것) → (맥락 · 1 단계의 Run · 큰 셀의 Run · 1 단계의 판독 · 0 단계의 자료 · 지문)."""
    import li2s_bigcell as B
    root = root or S.ROOT
    p = os.path.join(root, RAWB[0], 'SHA256SUMS')
    if not os.path.isfile(p) or S._sha256_file(p) != RAWB[1]:
        raise Stop('큰 셀 다시 찾기 원자료의 SHA256SUMS 가 없거나 박아 둔 지문과 다르다')
    old = B.open_old(seal, root)
    big = B.load_raw(old, B.make_plan(old), os.path.join(root, RAWB[0]))
    res = P.read_out(old, P.pinned_verdict(old.ctx, P.G0_FILE, 'g0'), P.pinned_verdict(old.ctx, P.G1_FILE, 'g1'))
    return old.ctx, old, big, res, F.Sources(old.ctx), (B.RAW1, RAWB)


# ---------------------------------------------------------------- 장벽 묶음 C 의 대상 (A · B 를 읽은 뒤)
def saddle(ctx, neb, syms, smap, k, hop, what):
    """UMA 의 NEB 하나 → DFT 셀로 옮긴 안장점 줄 (가장 높은 상). 끝점이 가장 높거나, 덜 풀렸거나, 뛰는 Li 말고 다른 원자가 제자리를 벗어났으면 Stop."""
    E = [float(e) for e in neb['energies_eV']]
    i = int(np.argmax(E))
    if not (neb['converged'] and neb['ci_ran'] and 0 < i < len(E) - 1):
        raise Stop(f'{what}: UMA 경로가 끝까지 풀리지 않았거나 끝점이 가장 높다 — 사용자 결정')
    Q = to_dft(ctx, neb['positions_A'][i], 3)
    if len(Q) != len(syms):
        raise Stop(f'{what}: 좌표 수가 원자 수와 다르다')
    if smap is not None:
        on = [j for j in range(len(syms)) if j != k]
        s2 = [syms[j] for j in on]
        if S.site_check(np.asarray(Q, float)[on], S._cell(3), D.dft_host(ctx)['a_conv_A'], [smap[j] for j in on], [a for a, s in enumerate(s2) if s not in ('Li', 'S')], symbols=s2, cell_A=cell_dft(ctx, 3))['reconstructed']:
            raise Stop(f'{what}: 뛰는 Li 말고 다른 원자가 제자리를 벗어났다')
    if syms[k] != 'Li':
        raise Stop(f'{what}: 뛰는 원자가 Li 이 아니다')
    return {'n': 3, 'symbols': list(syms), 'smap': None, 'positions_A': Q, 'orbit': hop, 'moving': int(k)}


def calibrations(ctx, root=None):
    """견줌 둘 (규칙 R1) — 0 단계에서 DFT NEB 로 끝까지 푼 두 홉의 UMA 안장점과, 그 DFT 의 떠나는 끝점 에너지 · 탈출 장벽."""
    root, out = root or S.ROOT, []
    recs = {r['path_id']: r for r in map(json.loads, gzip.open(pinned_file(root, RAW03, 'neb/records.jsonl.gz'), 'rt', encoding='utf-8'))}
    plan, e3 = pinned_json(root, RAW05, 'dft_plan.json'), pinned_json(root, RAW05, 'dft_collect/e3_dft.json')
    for name in CAL:
        p, d = plan['paths'][name], e3['paths'][name]
        r = recs[p['s03_path_id']]
        if r['state'] != 'ok' or d['state'] != 'ok' or r['symbols'] != d['symbols'] or r['moving_atom'] != p['moving_atom'] or p['near'] != 'initial' or d['hop_id'] != p['hop_id'] \
                or not np.allclose(plan['dft_cell_A'], cell_dft(ctx, 3), atol=1e-6) or not np.allclose(r['cell_A'], S._cell(3).L * (ctx['a_uma'] / 4.0), atol=1e-6):
            raise Stop(f'견줌 {name}: 0 단계의 두 기록이 서로 안 맞는다')
        out.append(dict(saddle(ctx, r['neb'], r['symbols'], None, p['moving_atom'], p['hop_id'], f'견줌 {name}'), name=name,
                        E_near_eV=_val(d['initial']['energy'], f'견줌 {name} 의 끝점'), escape_eV=_val(d['dft']['escape'], f'견줌 {name} 의 장벽')))
    return out


def hops(ctx, run, t, arr):
    """도펀트 하나 · 배치 하나 (arr = 대상 파일의 C 번호) 의 UMA 경로 (3×3×3) → {'E': 탈출 홉의 안장점들, 'SF': 먼 홉의 안장점, 'F': 먼 홉의 끝점, 'R': 먼 홉이 떠나는 풀어낸 상태의 번호}."""
    key, sy, a = t['key'], run.sys(t['key']), ctx['a_uma']
    b = run.base(key)
    if b is None or b['orbit'] != t['C'][arr]['orbit']:
        raise Stop(f'{key}: UMA 경로가 대상 파일의 배치에서 나온 것이 아니다')
    ps = [p for p in run.paths(key) if p['kind'] != 'first_shell']
    rec = {p['task']: run.rec[p['task']] for p in ps}
    bad = [p['hop_id'] for p in ps if rec[p['task']]['state'] != 'ok']
    if bad or sum(p['kind'] == 'far' for p in ps) != 1:
        raise Stop(f"{key}: UMA 경로가 성하지 않다 ({', '.join(bad) or '먼 홉이 하나가 아니다'}) — 사용자 결정")

    def one(p):
        r, w = rec[p['task']], run.rec[f"rel:{key}@3:{p['w']}"] if p['w'] is not None else None
        x, v = (b['x'], b['v']) if w is None else (tuple(w['X']), tuple(w['V']))
        at, smap = sy.build(x, v)
        at.positions = np.asarray(r['initial']['positions_A'], float)
        _, s_f, k = O.hop_endpoint(at, smap, sy.fam, p['from'], p['to'], a)
        if k != r['moving']:
            raise Stop(f"{key} {p['hop_id']}: 뛰는 원자가 기록과 다르다")
        syms, e = at.get_chemical_symbols(), {q: _val(r[q]['energy'], f"{key} {p['hop_id']}") for q in ('initial', 'final')}
        s = dict(saddle(ctx, r['neb'], syms, smap, k, p['hop_id'], f"{key} {p['hop_id']}"), arr=arr, uma={'escape_eV': _val(r['profile']['escape'], 'UMA 탈출'), 'KRA_eV': _val(r['profile']['KRA'], 'UMA KRA'), 'end_eV': e['final'] - e['initial']})
        return s, (syms, s_f, r['final']['positions_A']), w
    esc = sorted((p for p in ps if p['kind'] == 'escape'), key=lambda p: (_val(rec[p['task']]['profile']['escape'], 'UMA 탈출'), p['hop_id']))
    E = [one(p)[0] for p in esc]
    E = [s for s in E if s['uma']['escape_eV'] - E[0]['uma']['escape_eV'] <= ESC_EV][:ESC_MAX]
    far = next(p for p in ps if p['kind'] == 'far')
    SF, (syms, s_f, pos), w = one(far)
    Q = to_dft(ctx, pos, 3)
    if S.site_check(np.asarray(Q, float), S._cell(3), D.dft_host(ctx)['a_conv_A'], s_f, [i for i, s in enumerate(syms) if s not in ('Li', 'S')], symbols=syms, cell_A=cell_dft(ctx, 3))['reconstructed']:
        raise Stop(f'{key}: 먼 홉의 끝점이 DFT 셀로 옮기면 자리 검사에서 바뀐다')
    j = next((j for j in t['C'][arr]['R'] if t['R'][j]['orbit'] == w['orbit']), None)
    if j is None:
        raise Stop(f'{key}: 먼 홉이 떠나는 상태가 A 에서 이완한 풀어낸 상태에 없다')
    return {'E': E, 'SF': SF, 'F': {'n': 3, 'symbols': syms, 'smap': [list(s) for s in s_f], 'positions_A': Q, 'orbit': far['hop_id'].split('->', 1)[1].split('|', 1)[1]}, 'R': j}


def make_barriers(ctx, old, big, T, rd, pins, root=None):
    """A · B 의 판독 (rd) → 묶음 C 의 대상. 보류된 도펀트는 뺀다. 배치는 DFT 가 작은 셀에서 가장 낮다고 한 것 (큰 셀에서 센 첫째 배치가 그것과 다르면 둘 다 — 큰 셀의 탈출 항에 쓴다)."""
    if rd.get('schema') != SCHEMA['read'] or rd.get('manifest_sha256') != ctx['seal'] or rd.get('큰_셀') is None:
        raise Stop('A · B 를 다 읽은 판독이 아니다 — 장벽은 그 뒤에 센다')
    if rd.get('멈추고_묻는다'):
        raise Stop('보류가 둘을 넘는다 — 멈추고 묻는 자리다 (사용자 결정)')
    out, held = [], []
    for t in T['targets']:
        key, g, s = t['key'], t['tag'].upper(), rd['작은_셀'][t['key']]
        if s['보류']:
            held.append(key)
            continue
        low = s['가장_낮은_배치']['잡']
        runs = [big, old] if t['changed'] else [old]          # C 의 첫째 = 새 배치 (큰 셀 다시 찾기의 기록) · 둘째 = 앞의 배치 (1 단계의 기록)
        m = re.fullmatch(rf'{g}_([CX])(\d+)', low)
        if not m or m[1] == 'C' and int(m[2]) > len(t['C']):
            raise Stop(f'{key}: 판독의 배치 {low!r} 가 대상 파일에 없다')
        use = sorted({0, int(m[2]) - 1}) if m[1] == 'C' else [0]
        H = {i: hops(ctx, runs[i], t, i) for i in use}
        u4 = runs[0].e3(key, 4)
        big4 = {'KRA_eV': _val(u4['E3_far_KRA'], f'{key} 큰 셀 KRA'), 'escape_eV': _val(u4['E3_escape_min'], f'{key} 큰 셀 탈출') if u4['escape_present'] else None}
        out.append({'tag': t['tag'], 'key': key, 'rank': t['rank'], 'element': t['element'], 'low': low, 'C': [f'{g}_C{i + 1}' for i in use], 'R': f"{g}_R{H[0]['R'] + 1}",
                    'F': H[0]['F'], 'SF': H[0]['SF'], 'E': [e for i in use for e in H[i]['E']], 'uma4': big4, 'uma_dE': {'C': [t['C'][i]['uma_dE'] for i in use], 'R': t['R'][H[0]['R']]['uma_dE']},
                    'note': None if m[1] == 'C' else 'DFT 가 고른 배치에서는 UMA 가 탈출 홉을 찾은 적이 없다 — 작은 셀의 탈출 항은 확인 못 함'})
    if not out:
        raise Stop('장벽을 셀 도펀트가 없다')
    return {'schema': SCHEMA['barriers'], 'manifest_sha256': ctx['seal'], 'decision': RULE, 'src': [list(p) for p in pins], 'cells_A': {'3': T['cells_A']['3']}, 'cal': calibrations(ctx, root), 'targets': out, 'held': held}


def r1(T, done):
    """견줌 (규칙 R1) → 못 지난 까닭 (지났으면 None). 두 대조가 다 있고, UMA 안장점으로 낸 DFT 탈출 장벽이 끝난 DFT 장벽과 둘 다 0.05 eV 안이어야 한다."""
    for c in T['cal']:
        q = done.get('CAL_' + c['name'].upper())
        if not q or q['state'] != 'ok':
            return f"견줌 {c['name']} 을 못 쟀다"
        if not abs(q['result']['energy_eV'] - c['E_near_eV'] - c['escape_eV']) <= R1_EV:
            return f"견줌 {c['name']} 이 끝난 DFT 장벽과 문턱 넘게 다르다"
    return None


def load_targets(ctx, path):
    T = D._read_json(path)
    if T.get('schema') not in (SCHEMA['targets'], SCHEMA['barriers']) or T.get('manifest_sha256') != ctx['seal'] or T.get('decision') != RULE:
        raise Stop('대상 파일이 이번 봉인 · 결정의 것이 아니다')
    return T


# ---------------------------------------------------------------- 잡 명단 · 구조 · 입력
def jobs_of(T, bundle):
    """대상 파일 → 묶음의 잡 명단 (도는 차례). 앞 잡 (deps) 이 ok 여야 돈다. when = 규칙 R4 가 걸릴 때만 도는 잡."""
    J = []

    def add(name, kind, tag, what, deps=(), **kw):
        d = name.lower()
        J.append(dict({'job': name, 'kind': kind, 'tag': tag, 'dir': d, 'prefix': 's2_' + d, 'bin': 'pw', 'deps': list(deps), 'what': what}, **IO[kind], **kw))

    if bundle in CAP and ('cal' in T) != (bundle == 'C'):
        raise Stop(f'대상 파일이 묶음 {bundle} 의 것이 아니다')
    if bundle == 'A':
        for i, t in enumerate(T['targets']):          # 비용이 먼저 — 배치와 풀어낸 상태
            g = t['tag'].upper()
            for j in range(len(t['C'])):
                add(f'{g}_C{j + 1}', 'relax', t['tag'], ['targets', i, 'C', j])
            for j in range(len(t['R'])):
                add(f'{g}_R{j + 1}', 'relax', t['tag'], ['targets', i, 'R', j], [f'{g}_C{k + 1}' for k, c in enumerate(t['C']) if j in c['R']][:1])
        for i, t in enumerate(T['targets']):
            g = t['tag'].upper()
            for j in range(len(t['N'])):
                add(f'{g}_N{j + 1}', 'sp', t['tag'], ['targets', i, 'N', j], [f'{g}_C1'])
                add(f'{g}_X{j + 1}', 'relax', t['tag'], ['targets', i, 'N', j], [f'{g}_N{j + 1}', f'{g}_C1'], when='R4')
        for i in range(len(T['eos']['fractions'])):
            add(f'B0_{i + 1}', 'sp', 'b0', ['eos', i])
        for i, p in enumerate(T['phases']):
            add('VC_' + re.sub('[^a-z0-9]', '_', p['id'].lower()), 'vcrelax', 'ref', ['phases', i])
    elif bundle == 'B':
        for i, t in enumerate(T['targets']):          # 작은 셀의 Γ 한 점이 먼저 — 짧고, 큰 셀을 말해도 되는지가 여기서 갈린다
            g = t['tag'].upper()
            for s, j in zip('CR', t['big']['small']):
                add(f'{g}_G{s}', 'sp', t['tag'], ['targets', i, s, j], k=GAMMA)
        add('HOST4', 'sp', 'host', ['host4'], k=GAMMA)
        for i, t in enumerate(T['targets']):
            for s in 'CR':
                add(f"{t['tag'].upper()}_B{s}", 'sp', t['tag'], ['targets', i, 'big', s], k=GAMMA)
    elif bundle == 'C':
        for i, c in enumerate(T['cal']):          # 견줌이 맨 먼저 — 못 지나면 나머지를 돌리지 않는다 (next_job)
            add(f"CAL_{c['name'].upper()}", 'sp', 'cal', ['cal', i])
        for i, t in enumerate(T['targets']):
            g = t['tag'].upper()
            add(f'{g}_F', 'relax', t['tag'], ['targets', i, 'F'])
            add(f'{g}_SF', 'sp', t['tag'], ['targets', i, 'SF'])
            for j in range(len(t['E'])):
                add(f'{g}_SE{j + 1}', 'sp', t['tag'], ['targets', i, 'E', j])
    else:
        raise Stop(f'모르는 묶음 {bundle!r}')
    if len({j['job'] for j in J}) != len(J):
        raise Stop('잡 이름이 겹친다')
    return J


def struct(T, job):
    """잡 하나의 구조 → {symbols, positions_A, cell_A, smap, orbit, kpts}."""
    w = job['what']
    if w[0] == 'eos':
        A = np.asarray(T['eos']['prim_cell_A'], float)
        B = A * T['eos']['fractions'][w[1]] ** (1 / 3)
        return {'symbols': ['Li', 'Li', 'S'], 'positions_A': D._round_pos(np.array([[0.25] * 3, [0.75] * 3, [0.0] * 3]) @ B), 'cell_A': np.round(B, 8).tolist(), 'smap': None, 'orbit': job['job'].lower(),
                'kpts': BN.kmesh(A, BN.NEUTRAL_KDENS)}          # 일곱 점이 같은 k 점을 쓴다 (부피마다 격자가 바뀌면 곡선이 깨진다)
    if w[0] == 'phases':
        p = T['phases'][w[1]]
        return {'symbols': p['symbols'], 'positions_A': p['positions_A'], 'cell_A': p['cell_A'], 'smap': None, 'orbit': job['prefix'], 'kpts': None}
    r = T
    for k in w:
        r = r[k]
    return {'symbols': r['symbols'], 'positions_A': r['positions_A'], 'cell_A': T['cells_A'][str(r['n'])], 'smap': r['smap'], 'orbit': r['orbit'], 'kpts': job.get('k')}


def render(ctx, T, job, pdir=None):
    """잡 하나의 QE 입력 글 → (글, 메타 {nelec, kpts, nbnd}). 생성기 (neutral_cell_inputs · render_vc) 의 글 그대로."""
    s = struct(T, job)
    at = D._atoms(s['symbols'], s['positions_A'], s['cell_A'])
    if job['kind'] == 'vcrelax':
        txt, m = F.render_vc(ctx, at, job['prefix'], pdir)
        return txt, dict(m, nbnd=None)
    with tempfile.TemporaryDirectory(prefix='li2s_s2_') as td:
        m = BN.neutral_cell_inputs(td, job['prefix'], at, dict(ctx['pool']), pdir or ctx['pseudo_dir'], 'scf' if job['kind'] == 'sp' else job['kind'],
                                   target_formula=D.composition(s['symbols']), orbit_id=s['orbit'], manifest_sha256=ctx['seal'], pseudo_dir_run='../pseudo', kpts=s['kpts'])
        txt = open(m['path'], encoding='utf-8').read()
    if s['kpts'] == GAMMA:          # Γ 한 점은 'gamma' 로 적는다 — 파동함수를 실수로 다뤄 메모리와 시간이 반이다 ('automatic 1 1 1' 이면 큰 셀이 48 GB 에 안 들어간다 · 에너지는 같다)
        if txt.count(K_AUTO) != 1:
            raise Stop(f"{job['job']}: k 점 줄을 못 찾았다")
        txt = txt.replace(K_AUTO, 'K_POINTS gamma')
    return txt, {'nelec': m['nelec'], 'kpts': list(m['kpts']), 'nbnd': m['nbnd']}


def make_plan(ctx, T, bundle):
    """계획 — 대상 파일의 지문 · 묶음 · 잡 명단 · 새 원소 · 문턱 (실수는 안 넣는다). PP 가 있어야 아는 것 (전자 수 · 입력 지문) 은 dft-init 이 실행 폴더에 적는다."""
    J = jobs_of(T, bundle)
    els = sorted({s for j in J for s in struct(T, j)['symbols']})
    return {'schema': SCHEMA['plan'], 'mode': 'S2', 'bundle': bundle, 'manifest_sha256': ctx['seal'], 'decision': RULE, 'targets_sha256': F.canon_sha(T),
            'jobs': [{k: j[k] for k in ('job', 'kind', 'dir', 'deps')} | ({'when': j['when']} if 'when' in j else {}) for j in J], 'pp': dict(PP_TAR, new=[e for e in els if e not in ctx['pool']]),
            'rules': {'CAP_GPUH': CAP[bundle], 'R1_EV': str(R1_EV), 'ESC_EV': str(ESC_EV), 'ESC_MAX': ESC_MAX} if bundle == 'C' else
            {'CAP_GPUH': CAP[bundle], 'ARR_EV': str(ARR_EV), 'NEAR_EV': str(NEAR_EV), 'ALT_EV': str(ALT_EV), 'MAX_NAT': MAX_NAT, 'MAX_ELEC': MAX_ELEC, 'MAX_VC': MAX_VC}}


def plan_line(T, plan):
    n = {}
    for j in plan['jobs']:
        k = 'when' if 'when' in j else j['kind']
        n[k] = n.get(k, 0) + 1
    name = {'A': '작은 셀 (이완 · 배치 · 기준상 · B)', 'B': '큰 셀 (Γ 한 점)', 'C': '장벽 (견줌 둘 · 먼 홉 · 탈출 홉)'}[plan['bundle']]
    return (f"2 단계 {plan['bundle']} — {name} · 도펀트 {len(T['targets'])} ({' · '.join(t['element'] for t in T['targets'])}) · 잡 {sum(v for k, v in n.items() if k != 'when')} "
            f"(이온 이완 {n.get('relax', 0)} · 단일점 {n.get('sp', 0)} · 기준상 {n.get('vcrelax', 0)})" + (f" + R4 가 걸릴 때만 {n['when']}" if n.get('when') else '')
            + f" · 새 원소의 PP {len(plan['pp']['new'])} · 상한 {plan['rules']['CAP_GPUH']} GPU-h · 계획 {F.canon_sha(plan)[:12]}…")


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
    want = {'schema': SCHEMA['meta'], 'mode': 'S2', 'bundle': plan['bundle'], 'manifest_sha256': ctx['seal'], 'plan_sha256': F.canon_sha(plan)}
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
    for p in T['phases'] if plan['bundle'] == 'A' else ():
        n = sum(zv[s] for s in p['symbols'])
        if n > MAX_ELEC:
            raise Stop(f"기준상 {p['name']} 의 전자가 {n:g} 개다 (> {MAX_ELEC}) — 사용자 결정")
    inputs = {}
    for j in jobs_of(T, plan['bundle']):          # 지금 다 만들어 본다 (짝수 전자 · PP · 조성이 틀리면 여기서 멈춘다)
        try:
            txt, m = render(c, T, j, pdir)
        except ValueError as e:
            raise Stop(f"{j['job']}: 입력을 못 만든다 ({e}) — 사용자 결정")
        inputs[j['job']] = dict(m, input_sha256=D._sha_txt(txt))
    D._write_json(os.path.join(R, 's2_inputs.json'), {'plan_sha256': want['plan_sha256'], 'jobs': inputs})
    D._write_json(os.path.join(R, 's2_plan.json'), plan)
    D._write_json(os.path.join(R, 's2_targets.json'), T)
    with open(os.path.join(R, 'plan.txt'), 'w', encoding='utf-8') as fh:
        fh.write(f"MODE=S2\nBUNDLE={plan['bundle']}\nJOBS={len(plan['jobs'])}\nJOB_LIST={' '.join(j['job'] for j in plan['jobs'])}\n" + ''.join(f"NAME_{t['tag'].upper()}={t['element']}\n" for t in T['targets']))
    D._write_json(mp, dict(want, tool=TOOL_SHA16, created=datetime.now().isoformat(timespec='seconds')))
    return 'new'


def load_run(ctx, R, expect=None):
    """실행 (또는 회수) 폴더 → (대상 · 계획 · 메타). 봉인 · 계획 · 대상이 init 때와 같아야 한다."""
    mp = os.path.join(R, 's2_meta.json')
    if not os.path.exists(mp):
        raise Stop(f'{D._rel(R)} 에 s2_meta 가 없다 — dft-init 먼저 (러너가 한다)')
    meta, plan, T = D._read_json(mp), D._read_json(os.path.join(R, 's2_plan.json')), load_targets(ctx, os.path.join(R, 's2_targets.json'))
    if meta.get('schema') != SCHEMA['meta'] or meta.get('manifest_sha256') != ctx['seal'] or F.canon_sha(plan) != meta.get('plan_sha256') or F.canon_sha(T) != plan['targets_sha256'] \
            or meta.get('bundle') != plan['bundle'] or F.canon_sha(make_plan(ctx, T, plan['bundle'])) != meta['plan_sha256']:
        raise Stop(f'{D._rel(R)}: 봉인 · 계획 · 대상이 init 때와 다르다')
    F.check_expect(plan, expect)
    return T, plan, meta


def load_jobs(ctx, T, meta, R):
    out, p, names = {}, os.path.join(R, 'jobs.jsonl'), {j['job'] for j in jobs_of(T, meta['bundle'])}
    for r in (F._jsonl(p) if os.path.exists(p) else []):
        if r.get('schema') != SCHEMA['job'] or r.get('manifest_sha256') != ctx['seal'] or r.get('plan_sha256') != meta['plan_sha256'] or r.get('job') not in names \
                or r['job'] in out or r.get('state') not in ('ok', 'flagged', 'failed', 'skipped'):
            raise Stop(f"jobs.jsonl 의 기록 {r.get('job')!r} 이 이번 것이 아니거나 두 번이다")
        out[r['job']] = r
    return out


# ---------------------------------------------------------------- 출력 판독
def judge_sp(ctx, s, segs, l2=False):
    """단일점 조각들 → (코드, 상태, 이유, 잰 것). 구조가 입력 그대로인지 · 수렴 · 에너지 하나 · 힘 전부를 본다. l2 = 모든 원자의 힘을 제곱해 더한 것의 제곱근도 적는다 (안장점 · 규칙 R2)."""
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
    if l2:
        info['force_l2_eV_A'] = round(float(np.sqrt((fo ** 2).sum())), 6)
    return 0, 'ok', None, info


def judge_relax(T, ctx, s, segs, d):
    """이온 이완 조각들 (작은 셀) → (코드, 상태, 표지, 이유, 잰 것) — 판정은 0 단계의 relax_result 그대로 · 첫 SCF 에너지 (UMA 좌표의 단일점) 를 더한다."""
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
    st, fl, why, res = D.relax_result(ctx, {'dft_cell_A': T['cells_A']['3']}, {'symbols': list(s['symbols']), 'start_positions_A': s['positions_A'], 'smap': s['smap']}, segs, d)
    e0 = D._first_bang(segs)
    if st != 'failed' and e0 is None:
        st, why = 'failed', '첫 SCF 의 에너지가 없다'
    return 0, st, list(fl), why, dict(res, first_scf_eV=e0)


def judge_job(ctx, T, job, segs, d):
    """잡 하나의 출력 → (코드, 상태, 표지, 이유, 잰 것)."""
    s = struct(T, job)
    if job['kind'] == 'sp':
        code, st, why, info = judge_sp(ctx, s, segs, l2='cal' in T)
        return code, st, [], why, info
    if job['kind'] == 'relax':
        return judge_relax(T, ctx, s, segs, d)
    p = T['phases'][job['what'][1]]
    return F.judge_job(ctx, {'n_fu': p['n_fu'], 'alpha_max': p['alpha_max']}, segs, D._atoms(s['symbols'], s['positions_A'], s['cell_A']))


# ---------------------------------------------------------------- 규칙 R4 (도는 중에 본다)
def lower_by(T, done, job):
    """다른 배치의 단일점이 C* 쪽 (이온 이완의 첫 SCF — 배치가 바뀐 도펀트는 둘 가운데 낮은 것) 보다 얼마나 낮나 (eV · 양수 = 낮다)."""
    t = T['targets'][job['what'][1]]
    g = t['tag'].upper()
    ref = [r['result']['first_scf_eV'] for r in (done.get(f'{g}_C{k + 1}') for k in range(len(t['C']))) if r and r['state'] in ('ok', 'flagged')]
    return min(ref) - done[f"{g}_N{job['what'][3] + 1}"]['result']['energy_eV']


# ---------------------------------------------------------------- 잡
def record(meta, job, st, fl, why, info, sha=None, segs=()):
    return {'schema': SCHEMA['job'], 'manifest_sha256': meta['manifest_sha256'], 'plan_sha256': meta['plan_sha256'], 'job': job['job'], 'kind': job['kind'], 'tag': job['tag'], 'state': st,
            'flags': list(fl), 'reason': why, 'result': info, 'input_sha256': sha, 'segments': [{'file': n, 'sha256': D._sha_txt(t)} for n, t in segs],
            'tool': TOOL_SHA16, 'finished': datetime.now().isoformat(timespec='seconds')}


def finalize(ctx, T, meta, R, job, log=print):
    """잡의 지금 출력 → (코드, 글). 0 = 기록함 · 3 = 크래시 · QE 오류 · 메모리 (멈춤) · 4 = 깨끗이 멈춤 (이어 돈다)."""
    d = os.path.join(R, 'jobs', job['dir'])
    segs = D._segments(d, job['out'])
    if not segs:
        return 3, '출력 없음'
    txt, _ = render(ctx, T, job, ctx['pseudo_dir'])
    code, st, fl, why, info = judge_job(ctx, T, job, segs, d)
    if code:
        return code, why
    D.append_jsonl(os.path.join(R, 'jobs.jsonl'), record(meta, job, st, fl, why, info, D._sha_txt(txt), segs))
    log(f"  {job['job']}: {'읽음' if st != 'failed' else 'failed'}{(' — ' + mask(why)[:200]) if why else ''}")
    return 0, st


def next_job(ctx, T, meta, R, log=print):
    """다음 잡 → 러너가 읽는 KEY=VALUE. 기록된 잡 (실패 · 건너뜀도 기록) 은 지나가고, 앞 잡이 ok 가 아니면 '건너뜀' 을 적는다.
    끊긴 출력은 조각으로 옮긴다 — 이완은 깨끗이 멈췄으면 이어서, 그 밖은 처음부터. QE 오류 · 메모리로 끝난 잡은 되풀이하지 않는다."""
    D.verify_pp(ctx, ctx['pseudo_dir'])
    put = lambda *a, **k: D.append_jsonl(os.path.join(R, 'jobs.jsonl'), record(meta, *a, **k))
    for job in jobs_of(T, meta['bundle']):
        done = load_jobs(ctx, T, meta, R)
        if job['job'] in done:
            continue
        if meta['bundle'] == 'C' and job['tag'] != 'cal' and r1(T, done):
            return {'STOP_WHY': f'규칙 R1 — {r1(T, done)}. 나머지 장벽을 돌리지 않는다 (사용자 결정)'}
        late = [x for x in job['deps'] if (done.get(x) or {}).get('state') not in ('ok', 'flagged')]
        if late:
            put(job, 'skipped', [], '앞 잡이 ok 가 아니다: ' + ', '.join(late), {})
            log(f"  {job['job']}: 건너뜀 (앞 잡 {', '.join(late)})")
            continue
        if job.get('when') == 'R4' and lower_by(T, done, job) <= ARR_EV:
            put(job, 'skipped', ['not_needed'], 'R4 — 이 배치의 단일점이 문턱 넘게 낮지 않다. 이완할 까닭이 없다', {})
            continue
        d = os.path.join(R, 'jobs', job['dir'])
        os.makedirs(d, exist_ok=True)
        txt, _ = render(ctx, T, job, ctx['pseudo_dir'])
        inp, out, mode, use = os.path.join(d, job['input']), os.path.join(d, job['out']), 'fresh', job['input']
        if D._read_json(os.path.join(R, 's2_inputs.json'))['jobs'][job['job']]['input_sha256'] != D._sha_txt(txt):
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
            code, msg = finalize(ctx, T, meta, R, job, log)
            if code == 0:
                continue
            if code == 3 and msg != D.QE_CRASH:
                return {'STOP_WHY': f"{job['job']}: 앞 조각이 {mask(msg)} 로 끝났다 — 같은 오류를 되풀이하지 않는다 (사용자 결정)"}
            n = D._rotate(d, job['out'])
            if code == 4 and job['kind'] == 'relax' and os.path.isfile(os.path.join(d, 'tmp', job['prefix'] + '.save', G.XML)):
                nb = max((D.parse_qe_relax(t)['bfgs_steps'] or 0 for _, t in D._segments(d, job['out'])), default=0)
                if nb >= D.QE_RELAX_NSTEP:
                    why = f'BFGS {nb} 걸음을 이어 돌기 합으로 다 썼다 — 미수렴'
                    put(job, 'failed', [], why, {'bfgs_steps': nb}, sha=D._sha_txt(txt), segs=D._segments(d, job['out']))
                    log(f"  {job['job']}: failed — {why}")
                    continue
                mode, use = 'restart', 'relax_restart.in'
                with open(os.path.join(d, use), 'w', encoding='utf-8') as fh:
                    fh.write(D.restart_variant(txt, 'relax'))
            log(f"  {job['job']}: 앞 조각 ({mask(msg)}) → {job['out']}.seg{n} · {'이어서' if mode == 'restart' else '처음부터'}")
        if mode == 'fresh':
            D._drop_scratch(d)
        D._clear_exit(d, job['prefix'])
        return {'JOB': job['job'], 'KIND': job['kind'], 'BIN': job['bin'], 'DIR': d, 'INPUT': use, 'OUT': job['out'], 'PREFIX': job['prefix'],
                'SEG': str(len(D._segments(d, job['out'])) + 1), 'MODE': mode, 'SPCHECK': '0'}
    return {'JOB': ''}


# ---------------------------------------------------------------- 회수 · 화면의 한 줄 · 내보내기
def collect(ctx, T, meta, R, log=print):
    """모든 잡에 기록이 있는지 보고 s2_collect/jobs.json 을 쓴다 (판정은 저장소에서 li2s_stage2_read.py 가 한다)."""
    done, J = load_jobs(ctx, T, meta, R), jobs_of(T, meta['bundle'])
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
    c = count(done.values())
    log(f"  회수 — 잡 {len(J)}: 읽음 {c['ok'] + c['flagged']} · 실패 {c['failed']} · 건너뜀 {c['skipped']} · 돌 필요가 없던 것 {c['not_needed']}")


def count(recs):
    """기록의 갈래마다 개수 — '돌 필요가 없던 것' (R4 가 안 걸린 이완) 은 건너뜀과 따로 센다."""
    c = dict.fromkeys(('ok', 'flagged', 'failed', 'skipped', 'not_needed'), 0)
    for r in recs:
        c['not_needed' if 'not_needed' in r['flags'] else r['state']] += 1
    return c


def verdict(R):
    """화면의 한 줄 — 진행 · 멈춘 자리 (값은 안 싣는다)."""
    jp, pl = os.path.join(R, 'jobs.jsonl'), os.path.join(R, 's2_plan.json')
    rs = F._jsonl(jp) if os.path.exists(jp) else []
    plan = D._read_json(pl) if os.path.exists(pl) else {'jobs': [], 'bundle': '?'}
    n, c = len(plan['jobs']), count(rs)
    core = f"묶음 {plan['bundle']} · 잡 {len(rs)}/{n}" + ''.join(f' · {ko} {c[k]}' for k, ko in (('failed', '실패'), ('skipped', '건너뜀'), ('not_needed', '돌 필요 없던 것')) if c[k])
    stop, paused, tail = F._last_line(os.path.join(R, 'STOPPED.txt')), F._last_line(os.path.join(R, 'PAUSED.txt'), 200), ' — 판정은 회수 뒤 저장소에서'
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
    for j in jobs_of(T, meta['bundle']):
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
    D._write_json(os.path.join(tmp, 'export_state.json'), {'mode': 'S2', 'bundle': meta['bundle'], 'jobs': len(done), 'of': len(plan['jobs']), 'outputs': n_out, 'collect': os.path.isdir(os.path.join(tmp, 's2_collect')),
                                                           'verdict': verdict(R)})
    n = len([fn for _, _, fns in os.walk(tmp) for fn in fns])
    D.resum(tmp)
    os.rename(tmp, out)
    log(f'  내보냄 {n + 1} 파일 · 잡 {len(done)}/{len(plan["jobs"])} · 출력 조각 {n_out} · DFT GPU {used / 3600:.2f} h')


def upload(ctx, R, repo, label, say=print, no_push=False):
    """묶기 → 누출 검사 → 가지 끝 판 위에 새 폴더 하나만 더한 커밋 → push (GitHub 아이디 · 토큰을 묻는다). 저장소의 작업 파일 · 색인은 안 건드린다. 그 사이 저장소가 앞으로 갔으면 새 끝 위에 다시 얹어 올린다."""
    import getpass
    import socket
    sys.path.insert(0, os.path.join(S.ROOT, 'tools', 'zn'))
    import zn_collect as C
    who = (os.path.expanduser('~'), getpass.getuser(), socket.gethostname())
    T, plan, meta = load_run(ctx, R)
    end = next((k for k in ('END', 'STOPPED') if os.path.exists(os.path.join(R, k + '.txt'))), None)
    if end is None:
        raise Stop('아직 돌거나 잠깐 멈춤이다 (끝 표시가 없다) — 끝난 뒤에 올린다')
    try:
        with tempfile.TemporaryDirectory(prefix='li2s_s2_') as td:
            d, files, bad = os.path.join(td, 'up'), {}, []
            export(ctx, R, d, say)
            for a, _, fs in os.walk(d):
                for f in fs:
                    k = os.path.relpath(os.path.join(a, f), d)
                    files[k] = open(os.path.join(a, f), 'rb').read()
                    x = gzip.decompress(files[k]) if f.endswith('.gz') else files[k]
                    bad += C.leaks(k, x.decode('utf-8', 'replace'), *who)
        if bad:
            raise Stop('누출 검사에 걸렸다 — ' + ' · '.join(bad[:5]))
        mb = sum(map(len, files.values())) / 1e6
        if mb > 95 or max(map(len, files.values())) > 40e6:
            raise Stop(f'묶음이 너무 크다 ({mb:.0f} MB)')
        say(f'   파일 {len(files)} · {mb:.1f} MB · 누출 0')
        g = C.Git(repo)
        blobs = {k: g.out('hash-object', '-w', '--stdin', inp=x) for k, x in files.items()}
        name = f"{label}_{plan['bundle']}_" + datetime.now().strftime('%m%d_%H%M%S')
        n = len(load_jobs(ctx, T, meta, R))
        for go in range(3):
            g('fetch', '-q', *(['--depth', '1'] if g.out('rev-parse', '--is-shallow-repository') == 'true' else []), 'origin', C.BR)
            tip = g.out('rev-parse', 'FETCH_HEAD')
            for m, p in [x.split('\t', 1) for x in g.out('ls-tree', '-r', tip, OUTS + '/').split('\n') if x]:
                if p.endswith('/SHA256SUMS') and m.split()[2] == blobs['SHA256SUMS']:
                    say(f'✅ 이미 올라가 있다 — {os.path.dirname(p)}')
                    return None
            root = C.graft(g, tip, OUTS.split('/') + [name], C.tree_of(g, blobs))
            c = g.out('commit-tree', root, '-p', tip, '-m', f"li2s cathode doping stage 2: {label} raw (DFT bundle {plan['bundle']}, {'finished' if end == 'END' else 'stopped'}, {n} jobs recorded)")
            diff = [x for x in g.out('diff-tree', '-r', '--name-status', tip, c).split('\n') if x]
            if len(diff) != len(files) or not all(x.startswith(f'A\t{OUTS}/{name}/') for x in diff):
                raise Stop("만든 커밋이 '새 폴더 하나 더하기' 가 아니다 — 올리지 않는다")
            say(f'   {OUTS}/{name} · 커밋 {c[:12]}')
            if no_push:
                return c
            say('== push — GitHub 아이디와 토큰을 묻는다 (토큰은 화면에 안 보인다)')
            sys.stdout.flush()
            p = g('push', 'origin', f'{c}:refs/heads/{C.BR}', tty=True, check=False)
            if not p.returncode:
                say(f'✅ 올렸다 — {c[:12]} · {OUTS}/{name}')
                return c
            x = (p.stdout or b'').decode('utf-8', 'replace')
            if not re.search(r'rejected|fetch first|non-fast-forward', x):
                raise Stop('아이디나 토큰이 안 맞는다 — 같은 줄을 다시 붙인다 (계산 결과는 그대로 있다)' if re.search(r'Authentication failed|Invalid username|could not read|terminal prompts disabled|403', x) else
                           'push 가 안 됐다 — ' + C.redact(x.strip()[-300:], C.masks(*who))[0])
            say('   그 사이 저장소가 앞으로 갔다 — 새 끝 위에 다시 얹어 한 번 더 올린다')
        raise Stop('저장소가 자꾸 앞으로 간다 — 조금 뒤에 같은 줄을 다시 붙인다')
    except C.Stop as e:
        raise Stop(str(e)) from None


def reread(ctx, T, plan, meta, raw, want_tar=None):
    """올라온 출력을 다시 읽어 잡 기록을 새로 만든다 — 올라온 기록과 상태 · 값이 같아야 한다 → {잡: 기록}."""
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
        for job in jobs_of(T, meta['bundle']):
            r = old.get(job['job'])
            if r is None or r['state'] == 'skipped':
                new[job['job']] = r
                continue
            d = os.path.join(td, 'jobs', job['dir'])
            os.makedirs(d, exist_ok=True)
            for s in r['segments']:
                t = gzip.open(os.path.join(raw, 'jobs', job['dir'], s['file'] + '.gz'), 'rt', encoding='utf-8').read()
                if D._sha_txt(t) != s['sha256']:
                    raise Stop(f"{job['job']}: {s['file']} 가 그 기계에서 읽은 출력이 아니다")
                with open(os.path.join(d, s['file']), 'w', encoding='utf-8') as fh:
                    fh.write(t)
            segs = D._segments(d, job['out'])
            txt, _ = render(c, T, job, pdir)
            if D._sha_txt(txt) != r['input_sha256'] or open(os.path.join(raw, 'jobs', job['dir'], job['input']), encoding='utf-8').read() != txt:
                raise Stop(f"{job['job']}: 입력이 여기서 만든 글과 다르다")
            code, st, fl, why, info = judge_job(c, T, job, segs, d)
            if code == 4 and r['state'] == 'failed':          # 이어 돌기 합이 다 찬 이완 — 마지막 조각은 '깨끗이 멈춤' 이다
                new[job['job']] = r
                continue
            if code or st != r['state'] or F.canon_sha(json.loads(json.dumps(info))) != F.canon_sha(r['result']):
                raise Stop(f"{job['job']}: 다시 읽은 기록이 올라온 기록과 다르다 — 판정하지 않는다")
            new[job['job']] = dict(r, result=info)
    for job in jobs_of(T, meta['bundle']):          # 돌 필요가 없다고 적은 이완 — 다시 센 값으로도 그런가
        r = new.get(job['job'])
        if r and 'not_needed' in r['flags'] and lower_by(T, new, job) > ARR_EV:
            raise Stop(f"{job['job']}: 규칙 R4 가 걸리는데 돌 필요가 없다고 적혀 있다 — 판정하지 않는다")
    return new


# ---------------------------------------------------------------- CLI
def ledger_ok(root=None):
    """원장의 결정이 비준돼 있고 그 수가 이 도구의 것과 하나도 안 빠지고 같은가 → (참/거짓, 까닭)."""
    d = [x for x in D._read_json(os.path.join(root or S.ROOT, 'db/governance/decisions.json'))['decisions'] if x['id'] == RULE]
    if len(d) != 1:
        return False, '원장에 결정이 없다'
    m = d[0].get('machine') or {}
    bad = sorted(k for k in set(m) | set(LEDGER) if m.get(k) != LEDGER.get(k))
    if bad:
        return False, f"원장의 수가 도구와 다르다 ({', '.join(bad)})"
    if d[0].get('decision_state') != 'active' or (d[0].get('ratification') or {}).get('state') != 'ratified':
        return False, '아직 비준되지 않았다'
    return True, None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--selftest', action='store_true')
    sub = ap.add_subparsers(dest='cmd')
    for name in ('targets', 'barriers', 'check', 'dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export', 'upload'):
        p = sub.add_parser(name)
        p.add_argument('--expect-seal', required=True)
        if name in ('dft-init', 'dft-next', 'dft-check', 'dft-cost', 'dft-collect', 'status', 'export', 'upload'):
            p.add_argument('--run', required=True)
        if name in ('barriers', 'dft-plan', 'dft-init'):
            p.add_argument('--targets', required=True)
        if name in ('dft-plan', 'dft-init'):
            p.add_argument('--bundle', required=True, choices=sorted(CAP))
        if name == 'barriers':
            p.add_argument('--read', required=True)
        if name in ('dft-plan', 'dft-init', 'dft-next', 'dft-check', 'dft-collect'):
            p.add_argument('--expect-plan')
        if name in ('targets', 'barriers', 'export'):
            p.add_argument('--out', required=True)
        if name == 'dft-init':
            p.add_argument('--pp-tar')
        if name == 'upload':
            p.add_argument('--repo', required=True)
            p.add_argument('--label', required=True, choices=('kgy', 'gabia'))
            p.add_argument('--no-push', action='store_true')
        if name == 'check':
            p.add_argument('--qe-out')
            p.add_argument('--write-sw')
        if name == 'dft-check':
            p.add_argument('--job', required=True)
        if name == 'status':
            p.add_argument('--write-verdict', action='store_true')
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    if not a.cmd:
        ap.print_help()
        return 2
    err = lambda s: print(s, file=sys.stderr, flush=True)
    try:
        if a.cmd == 'targets':
            if os.path.exists(a.out):
                raise Stop(f'{D._rel(a.out)} 이 이미 있다 — 덮어쓰지 않는다')
            ctx, old, big, res, src0, pins = open_sources(a.expect_seal)
            T = make_targets(ctx, old, big, res, src0, pins)
            D._write_json(a.out, T)
            for b in 'AB':
                plan = make_plan(ctx, T, b)
                print(f'  {plan_line(T, plan)}\n  PLAN_SHA_{b}={F.canon_sha(plan)}')
            for t in T['targets']:
                n = lambda q: '|'.join(q['orbit'].split('|')[3:])
                print(f"    {t['element']}: 배치 {' · '.join(map(n, t['C']))}{' (바뀜 — 앞의 것도 본다)' if t['changed'] else ''} · 풀어낸 상태 {' · '.join(map(n, t['R']))} · 다른 배치 {' · '.join(map(n, t['N']))}"
                      + (f" · ⚠ 작은 셀에 같은 꼴이 없는 것 {len(t['no_small_twin'])}" if t['no_small_twin'] else ''))
            print(f"    기준상 {' · '.join(p['name'] for p in T['phases'])} · 돌리지 않는 꼴 {' · '.join(q['formula'] + ' ' + str(q['n']) for q in T['other_forms']) or '없음'}\n  대상 파일 {a.out} · 지문 {S._sha256_file(a.out)}")
            return 0
        if a.cmd == 'barriers':
            if os.path.exists(a.out):
                raise Stop(f'{D._rel(a.out)} 이 이미 있다 — 덮어쓰지 않는다')
            ctx, old, big, res, src0, pins = open_sources(a.expect_seal)
            T, rd = load_targets(ctx, a.targets), D._read_json(a.read)
            if F.canon_sha(T) != F.canon_sha(json.loads(json.dumps(make_targets(ctx, old, big, res, src0, pins)))):
                raise Stop('대상 파일이 원자료에서 다시 만든 것과 다르다')
            C = make_barriers(ctx, old, big, T, rd, [*pins, RAW03, RAW05, ('targets', S._sha256_file(a.targets)), ('read', S._sha256_file(a.read))])
            D._write_json(a.out, C)
            plan = make_plan(ctx, C, 'C')
            print(f"  {plan_line(C, plan)}\n  PLAN_SHA_C={F.canon_sha(plan)}")
            for t in C['targets']:
                print(f"    {t['element']}: 배치 {t['low']} · 탈출 홉 {' · '.join(e['orbit'].split('|')[0] + ' (배치 ' + str(e['arr'] + 1) + ')' for e in t['E']) or '없음'} · 먼 홉 {t['SF']['orbit'].split('|')[0]}" + (f" · ⚠ {t['note']}" if t['note'] else ''))
            print(f"    보류돼서 뺀 것 {' · '.join(k.split('_')[0] for k in C['held']) or '없음'}\n  대상 파일 {a.out} · 지문 {S._sha256_file(a.out)}")
            return 0
        ctx = D.load_context(a.expect_seal)
        if a.cmd == 'check':
            import ase
            sw = {'manifest_sha256': ctx['seal'], 'tool': TOOL_SHA16, 'python': sys.version.split()[0], 'numpy': np.__version__, 'ase': ase.__version__}
            print(f"  봉인 {ctx['seal'][:12]}… 통과 · 구동기 {TOOL_SHA16}")
            if a.qe_out:
                sw['qe'] = D.parse_qe_scf(open(a.qe_out, encoding='utf-8', errors='replace').read())['version']
                if sw['qe'] != ctx['sw']['qe']:
                    raise Stop(f"pw.x 의 판 {sw['qe']!r} ≠ 봉인 {ctx['sw']['qe']}")
                print(f"  pw.x 머리 Program PWSCF v.{sw['qe']} (= 봉인)")
            if a.write_sw:
                D._write_json(a.write_sw, sw)
            return 0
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
        if a.cmd == 'upload':
            upload(ctx, R, a.repo, a.label, no_push=a.no_push)
            return 0
        if a.cmd in ('dft-plan', 'dft-init'):
            good, why = ledger_ok()
            if not good:
                raise Stop(f'{RULE}: {why} — 시작하지 않는다')
            T = load_targets(ctx, a.targets)
            plan = make_plan(ctx, T, a.bundle)
            F.check_expect(plan, a.expect_plan)
            if a.cmd == 'dft-plan':
                print(f'  {plan_line(T, plan)}\n  PLAN_SHA={F.canon_sha(plan)}')
                return 0
            os.makedirs(R, exist_ok=True)
            how = init_run(ctx, T, plan, R, a.pp_tar)
            print(f"  실행 폴더 {D._rel(R)} — {'처음' if how == 'new' else '이어서 (같은 봉인 · 계획)'}")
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
            job = next((j for j in jobs_of(T, meta['bundle']) if j['job'] == a.job), None)
            if job is None:
                raise Stop(f'모르는 잡 {a.job!r}')
            if a.job in load_jobs(ctx, T, meta, R):
                print(f'  {a.job}: 이미 기록됨')
                return 0
            code, msg = finalize(c, T, meta, R, job)
            if code:
                print(f'  {a.job}: {mask(msg)}')
            return code
    except (Stop, S.GateRefused, S.OpenDecision, O.OpenDecision) as e:
        print(f'⛔ {e}', flush=True)
        return 2
    return 2


# ---------------------------------------------------------------- 시험 대역 (가짜 PP 묶음 · 가짜 QE 출력) — 진짜 계산과 무관
FAKE_Z = {'Zn': 20.0, 'Al': 3.0, 'Ga': 19.0, 'Mg': 10.0, 'Cl': 7.0, 'Br': 7.0}
RY_LAST = 0.0015                    # 가짜 이완의 첫 SCF − 마지막 에너지 (Ry · li2s_stage0_run._fake_relax_events 의 네 걸음)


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


def fake_E(T, bundle, shift=None):
    """UMA 의 차가 그대로 나오는 가짜 DFT 에너지 → {잡: eV} (이완은 마지막 값 · 기준상은 화학식 하나). shift = {잡: 더할 값}."""
    E, first = {}, RY_LAST * D.RY_EV
    if bundle == 'C':
        E = {'CAL_' + c['name'].upper(): c['E_near_eV'] + c['escape_eV'] for c in T['cal']}
        for t in T['targets']:
            g, b, u, r = t['tag'].upper(), -15000.0 - 100 * (t['rank'] - 1), t['SF']['uma'], t['uma_dE']['R']
            E.update({f'{g}_F': b + r + u['end_eV'], f'{g}_SF': b + r + u['KRA_eV'] + u['end_eV'] / 2})
            E.update({f'{g}_SE{j + 1}': b + t['uma_dE']['C'][t['C'].index(f"{g}_C{e['arr'] + 1}")] + e['uma']['escape_eV'] for j, e in enumerate(t['E'])})
        return {k: v + (shift or {}).get(k, 0.0) for k, v in E.items()}
    for i, t in enumerate(T['targets']):
        g, b = t['tag'].upper(), -15000.0 - 100 * i
        if bundle == 'A':
            for w in 'CR':
                E.update({f'{g}_{w}{j + 1}': b + q['uma_dE'] for j, q in enumerate(t[w])})
            for j, q in enumerate(t['N']):
                E[f'{g}_N{j + 1}'], E[f'{g}_X{j + 1}'] = b + first + q['uma_dE'], b + q['uma_dE']
        else:
            c, r = t['big']['small']
            E.update({f'{g}_GC': b + 5 + t['C'][c]['uma_dE'], f'{g}_GR': b + 5 + t['R'][r]['uma_dE'], f'{g}_BC': 2 * b, f'{g}_BR': 2 * b + t['big']['uma_cost_eV']})
    if bundle == 'A':
        for i, f in enumerate(T['eos']['fractions']):
            E[f'B0_{i + 1}'] = -500.0 + 40.0 / S.EV_A3_TO_GPA * T['eos']['V_ref_A3'] / 2 * (f - 1.0) ** 2
        for p in T['phases']:
            E['VC_' + re.sub('[^a-z0-9]', '_', p['id'].lower())] = -30.0 * p['nat'] / p['n_fu']
    else:
        E['HOST4'] = -30000.0
    return {k: v + (shift or {}).get(k, 0.0) for k, v in E.items()}


def _fake_out(text, kind, e_eV, mode='conv', force=0.01):
    """입력 글 · 잡의 갈래 → 가짜 출력 글 (mode 는 0 단계 대역의 말 그대로 · force = 단일점에서 원자 하나에 남은 힘 eV/Å)."""
    if kind == 'vcrelax':
        return F._fake_vc_text(text, mode, e_fu=e_eV)
    text = text.replace('K_POINTS gamma', K_AUTO)          # 0 단계의 읽기는 automatic 꼴만 안다
    q, e = D.parse_scf_in(text), e_eV / D.RY_EV
    if kind == 'relax':
        return D._fake_relax_text(q, e_first_Ry=e + RY_LAST, **({'stop_after': 1} if mode == 'stop' else {'mode': mode}))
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
    """시험 대역 — 가짜 pw.x 프로세스 (러너 · 붙이는 줄 시험용 · QE · GPU 없음). 빈 입력은 li2s_stage0_refs, 이온 이완은 li2s_stage0_run 의 대역에 넘기고 단일점 · 기준상은 여기서 낸다.
    FAKE_QE_MODE = 'prefix=mode' · FAKE_QE_SP = {prefix: eV} JSON (이온 이완은 첫 SCF · 기준상은 화학식 하나) · FAKE_QE_LOG = 부를 때마다 한 줄 · FAKE_QE_DT = 토막 사이의 초. <prefix>.EXIT 를 보면 깨끗이 멈춘다 (255)."""
    inp = next((argv[i + 1] for i, a in enumerate(argv[:-1]) if a in ('-in', '-inp', '-input', '-i')), None)
    text = open(inp, encoding='utf-8').read() if inp and os.path.exists(inp) else ''
    q = D.parse_scf_in(text.replace('K_POINTS gamma', K_AUTO)) if text.strip() else None
    if q is None:
        return F._fake_pw_main(argv)
    if q['calculation'] == 'relax':
        return D._fake_qe_main(['pw'] + list(argv))
    pf, kind = q['prefix'], q['calculation']
    mode = D._fake_modes('FAKE_QE_MODE').get(pf, 'conv')
    if os.environ.get('FAKE_QE_LOG'):
        with open(os.environ['FAKE_QE_LOG'], 'a', encoding='utf-8') as fh:
            fh.write(f'pw {pf} {kind} {mode}\n')
    out = lambda L: (sys.stdout.write('\n'.join(L) + '\n'), sys.stdout.flush())
    dt, sv, e = float(os.environ.get('FAKE_QE_DT', '0.05')), os.path.join('tmp', pf + '.save'), json.load(open(os.environ['FAKE_QE_SP'], encoding='utf-8')).get(pf) if os.environ.get('FAKE_QE_SP') else None
    stop = lambda: any(os.path.exists(p) for p in (pf + '.EXIT', os.path.join('tmp', pf + '.EXIT')))
    use = 'conv' if mode == 'hang' else mode
    if kind == 'vc-relax':
        parts, rc = F._fake_vc_parts(text, use, e)          # 화학식 하나의 에너지
    else:
        L = _fake_out(text, 'sp', -15000.0 if e is None else e, use).split('\n')
        k = next((i + 1 for i, x in enumerate(L) if 'number of k points=' in x), len(L) // 2)
        parts, rc = [L[:k], L[k:k + 2], L[k + 2:]], 1 if use in ('crash', 'oom', 'error') else 0
    os.makedirs(sv, exist_ok=True)
    for i, L in enumerate(parts):
        if i == len(parts) - 1 and rc == 0:
            for fn, s in ((G.XML, f'<{kind} {pf}/>\n'), ('wfc1.dat', 'x')):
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

    @contextlib.contextmanager
    def const(**kw):
        """모듈 상수를 잠깐 바꾼다."""
        keep = {k: globals()[k] for k in kw}
        globals().update(kw)
        try:
            yield
        finally:
            globals().update(keep)

    tmp = tempfile.mkdtemp(prefix='li2s_s2_st_')
    try:
        seal = D._read_json(os.path.join(S.ROOT, D.MANIFEST_REL))['seal']['sha256']
        # ① 원장 — 비준된 글과 수가 도구와 같은가
        ent = next(x for x in D._read_json(os.path.join(S.ROOT, 'db/governance/decisions.json'))['decisions'] if x['id'] == RULE)

        def ledger(edit=None, drop=False):
            e = copy.deepcopy(ent)
            if edit:
                edit(e)
            D._write_json(os.path.join(tmp, 'led', 'db/governance/decisions.json'), {'decisions': [] if drop else [e]})
            return ledger_ok(os.path.join(tmp, 'led'))
        chk(ledger_ok() == (True, None) and ledger() == (True, None), '① 원장의 결정이 비준돼 있고 수 열둘이 도구와 같다')
        chk(ledger(lambda e: e.update(decision_state='proposed'))[1] == '아직 비준되지 않았다' and ledger(lambda e: e['ratification'].update(state='x'))[0] is False
            and 'cap_gpu_h' in ledger(lambda e: e['machine'].update(cap_gpu_h=61))[1] and 'near_configs_eV' in ledger(lambda e: e['machine'].pop('near_configs_eV'))[1]
            and 'new' in ledger(lambda e: e['machine'].update(new=1))[1] and ledger(drop=True)[0] is False, '① 음성: 비준 전 · 다른 수 · 빠진 수 · 모르는 수 · 없는 결정')
        rt = ent['rules_text']
        chk(all(x in rt for x in ('(Zn · Al · Ga · Mg · Cl · Br)', 'MgS mp-1185942 · LiCl mp-22905', '원자라 등록한 상한 (81)', '0.10 eV 안에 든 다른 배치의 단일점 전부 (없으면 둘째 하나)', 'Al · Ga 는 두 공공 다', 'k 는 Γ 한 점',
                                 '0.05 eV 넘게 낮으면 그 배치도 이온 이완한다', '많아야 10')) and sum(CAP.values()) + 4 == CAP_GPUH, '① 도구가 하는 일이 비준된 글에 있다 · 묶음의 몫을 더하면 상한 60')
        # ② 대상 파일 — 진짜 원자료에서
        ctx, old, big, rs, src0, pins = open_sources(seal)
        mk = lambda o=old, b=big, r=rs: make_targets(ctx, o, b, r, src0, pins)
        T = json.loads(json.dumps(mk()))
        by = {t['element']: t for t in T['targets']}
        orb = lambda L: [q['orbit'].split('|')[-1] for q in L]
        chk([t['key'] for t in T['targets']] == list(KEYS) and [t['changed'] for t in T['targets']] == [True, True, True, False, False, False], '② 여섯 도펀트 · 큰 셀에서 배치가 바뀐 셋')
        chk(orb(by['Zn']['C']) == ['V28', 'V27'] and orb(by['Al']['C']) == ['V28.39', 'V27.31'] == orb(by['Ga']['C']) and orb(by['Mg']['C']) == ['V28'] and orb(by['Zn']['R']) == ['V53'] and orb(by['Al']['R']) == ['V04.36', 'V04.45']
            and [c['R'] for c in by['Al']['C']] == [[0], [0, 1]] and [c['R'] for c in by['Zn']['C']] == [[0], [0]], '② 배치 둘 (새것 · 앞의 것) 과 풀어낸 상태 — 두 배치가 같은 풀어낸 상태를 나눠 쓴다')
        chk(orb(by['Zn']['N']) == ['V01'] and orb(by['Al']['N']) == ['V27.28', 'V01.33', 'V28.30'] and orb(by['Ga']['N']) == ['V27.28', 'V28.30'] and orb(by['Mg']['N']) == ['V27'] and orb(by['Cl']['N']) == ['V05'] == orb(by['Br']['N']),
            '② 다른 배치 — 두 셀 가운데 하나에서라도 0.10 eV 안에 든 것 (없으면 둘째 하나)')
        import li2s_bigcell as B
        cost = lambda t, c: min(t['R'][j]['uma_dE'] for j in t['C'][c]['R']) - t['C'][c]['uma_dE']
        chk(all(abs(cost(t, 0) - B.terms(big, t['key'], 3)[0]) < 1e-9 and abs(t['big']['uma_cost_eV'] - B.terms(big, t['key'], 4)[0]) < 1e-9 and (not t['changed'] or abs(cost(t, 1) + old.e2(t['key'])['E2']['value']) < 2e-3) for t in T['targets']),
            '② 견줄 UMA 의 떼어 내는 비용이 두 판독기의 값과 같다 (작은 셀의 두 배치 · 큰 셀)')
        chk({p['id'] for p in T['phases']} == VC_IDS and len(VC_IDS) == 9 <= MAX_VC and list(T['known_phases']) == [F.LI2S_ID] and [p['nat'] for p in T['phases']] == sorted(p['nat'] for p in T['phases'])
            and [(q['formula'], q['n']) for q in T['other_forms']] == [('ZnS', 100)] and max(q['max_dE_eV'] for q in T['other_forms']) < ALT_EV, '② 기준상 아홉 · 작은 것부터 · 돌리지 않는 것은 ZnS 의 쌓임만 다른 꼴뿐')
        near = lambda q: np.linalg.norm((lambda d: (d - np.rint(d @ np.linalg.inv(T['cells_A'][str(q['n'])])) @ np.asarray(T['cells_A'][str(q['n'])])))(np.asarray(q['positions_A'])[:, None] - np.asarray(q['positions_A'])[None]) + np.eye(len(q['symbols']))[..., None] * 99, axis=-1).min()
        every = [q for t in T['targets'] for q in t['C'] + t['R'] + t['N'] + [t['big']['C'], t['big']['R']]] + [T['host4']]
        chk(all(near(q) > 1.9 for q in every) and {len(q['symbols']) for q in every} == {79, 80, 190, 191, 192} and all(D.composition(q['symbols']) == (t['comp'] if q['n'] == 3 else t['comp4']) for t in T['targets'] for q in t['C'] + t['R'] + t['N'] + [t['big']['C'], t['big']['R']]),
            '② 구조 — 가장 가까운 두 원자가 1.9 Å 보다 멀고 원자 수와 조성이 맞다')
        P0 = np.asarray(old.rec[f"cfg:Mg_8c:{by['Mg']['C'][0]['orbit']}"]['positions_A'])
        chk(np.allclose(to_dft(ctx, P0, 3), D.to_dft_positions(ctx, P0)) and np.allclose(cell_dft(ctx, 3), D.dft_host(ctx)['cell_A']) and np.allclose(np.asarray(T['cells_A']['4']) * 3, np.asarray(T['cells_A']['3']) * 4, atol=1e-6)
            and abs(near(T['host4']) - D.dft_host(ctx)['a_conv_A'] * 3 ** .5 / 4) < 1e-4, '② 셀을 옮기는 식 — 작은 셀은 0 단계의 식과 같고 큰 셀은 그 4/3 배다')

        def but(run, task, **kw):          # 기록 하나를 바꾼 런
            r = copy.copy(run)
            r.rec, r._memo = dict(run.rec), {}
            r.rec[task] = dict(copy.deepcopy(run.rec[task]), **kw)
            return r
        z = by['Zn']
        far, c4 = np.asarray(old.rec['cfg:Zn_8c:' + z['N'][0]['orbit']]['positions_A']).copy(), 'cfg4:Zn_8c:' + z['big']['C']['orbit']
        far[0] += [1.5, 0, 0]
        chk(stops(lambda: mk(o=but(old, 'cfg:Zn_8c:' + z['N'][0]['orbit'], positions_A=far.tolist())), '자리 검사에서 바뀐다') and stops(lambda: mk(o=but(old, 'cfg:Zn_8c:' + z['N'][0]['orbit'], positions_A=None)), '좌표가 올라온 묶음에 없다')
            and stops(lambda: mk(b=but(big, c4, state='failed', energy=S.failed('x', 'eV/cell'))), '사용자 결정') and stops(lambda: mk(r=dict(rs, ranking=dict(rs['ranking'], stage2_blocked_reasons=['x']))), '막힌 까닭')
            and stops(lambda: mk(r=dict(rs, ranking=dict(rs['ranking'], ranked=rs['ranking']['ranked'][::-1]))), '여섯과 다르다'), '② 음성: 제자리를 벗어난 구조 · 좌표가 없는 배치 · 못 정한 배치 · 막힌 순위 · 다른 여섯이면 멈춤')
        with const(VC_IDS=VC_IDS - {'mp-13032'}):
            a_ = stops(mk, '정해 둔 아홉과 다르다')
        with const(MAX_NAT=10):
            b_ = stops(mk, '사용자 결정')
        with const(RAWB=(RAWB[0], '0' * 64)):
            c_ = stops(lambda: open_sources(seal), '박아 둔 지문과 다르다')
        chk(a_ and b_ and c_ and stops(lambda: pinned_json(S.ROOT, (RAW07[0], '0' * 64), 'x'), '지문과 다르다') and stops(lambda: pinned_json(S.ROOT, RAW07, 'none.json'), 'SHA256SUMS 와 다르다'),
            '② 음성: 기준상이 정해 둔 것과 다르면 · 너무 크면 · 원자료의 지문이 다르면 멈춤')
        tp = os.path.join(tmp, 'T.json')
        D._write_json(tp, T)
        D._write_json(os.path.join(tmp, 'T2.json'), dict(T, manifest_sha256='0' * 64))
        chk(load_targets(ctx, tp) == T and stops(lambda: load_targets(ctx, os.path.join(tmp, 'T2.json')), '이번 봉인'), '② 대상 파일은 JSON 을 거쳐도 같다 · 음성: 다른 봉인')
        # ③ 계획
        plan = {b: make_plan(ctx, T, b) for b in 'AB'}
        J = {b: {j['job']: j for j in jobs_of(T, b)} for b in 'AB'}
        n = lambda b, k: sum(j['kind'] == k and 'when' not in j for j in plan[b]['jobs'])
        chk((n('A', 'relax'), n('A', 'sp'), n('A', 'vcrelax'), sum('when' in j for j in plan['A']['jobs'])) == (17, 16, 9, 9) and n('B', 'sp') == 25 == len(plan['B']['jobs']) and 17 + 16 + 9 <= 39 + 7,
            '③ 잡 수 — 작은 셀 42 (이온 이완 17 · 단일점 16 · 기준상 9 · 비준된 39 + 7 안) + R4 가 걸릴 때만 9 · 큰 셀 25')
        nm = {b: [j['job'] for j in plan[b]['jobs']] for b in 'AB'}
        chk(nm['A'][:8] == ['T1_C1', 'T1_C2', 'T1_R1', 'T2_C1', 'T2_C2', 'T2_R1', 'T2_R2', 'T3_C1'] and nm['A'][-9:] == ['VC_' + p['id'].replace('-', '_') for p in T['phases']] and J['A']['T2_R2']['deps'] == ['T2_C2'] and J['A']['T2_R1']['deps'] == ['T2_C1']
            and J['A']['T2_X3']['deps'] == ['T2_N3', 'T2_C1'] and nm['A'].index('B0_7') < nm['A'].index('VC_mp_10695') and nm['B'][:2] == ['T1_GC', 'T1_GR'] and nm['B'].index('T6_GR') < nm['B'].index('HOST4') < nm['B'].index('T1_BC'),
            '③ 차례 — 비용 (배치 · 풀어낸 상태) 이 먼저, 기준상이 맨 뒤 · 큰 셀 묶음은 작은 셀의 Γ 한 점이 먼저')
        sha = {b: F.canon_sha(plan[b]) for b in 'AB'}
        chk(all(sha[b] == F.canon_sha(json.loads(json.dumps(plan[b]))) == F.canon_sha(make_plan(ctx, json.loads(json.dumps(mk())), b)) for b in 'AB') and sha['A'] != sha['B'] and not re.search(r'\d\.\d{4,}', json.dumps(plan))
            and all(plan[b]['pp']['new'] == ['Al', 'Br', 'Cl', 'Ga', 'Mg', 'Zn'] for b in 'AB') and stops(lambda: F.check_expect(plan['A'], '0' * 64), '블록이 박은') and stops(lambda: jobs_of(T, 'D'), '모르는 묶음') and stops(lambda: jobs_of(T, 'C'), '묶음 C 의 것이 아니다'),
            '③ 계획 — 다시 만들어도 · JSON 을 거쳐도 같은 해시 · 새 원소 여섯 · 음성: 다른 해시 · 모르는 묶음')
        # ④ PP
        tar = os.path.join(tmp, 'gbrv.tar.gz')
        tsha = _fake_tar(tar, FAKE_Z)
        os.makedirs(os.path.join(tmp, 'pp'))
        got = pp_from_tar(tar, ['Al', 'Zn'], os.path.join(tmp, 'pp'), tsha)
        t2 = os.path.join(tmp, 'g2.tar.gz')
        s2 = _fake_tar(t2, FAKE_Z, extra=[('al_pbe_v1.uspp.F.UPF', 3.0), ('sr_pbe_v1.4.uspp.F.UPF', None)])
        chk(got['Al']['file'] == 'al_pbe_v1.4.uspp.F.UPF' and BN.zval(os.path.join(tmp, 'pp', got['Zn']['file'])) == 20.0 and stops(lambda: pp_from_tar(tar, ['Al'], tmp), '지문이 박아 둔 값과')
            and stops(lambda: pp_from_tar(None, ['Al'], tmp), '묶음이 없거나') and stops(lambda: pp_from_tar(tar, ['Sr'], tmp, tsha), '(0 개)') and stops(lambda: pp_from_tar(t2, ['Al'], tmp, s2), '(2 개)')
            and stops(lambda: pp_from_tar(t2, ['Sr'], tmp, s2), 'z_valence'), '④ PP — 원소마다 하나 · 음성: 지문 · 묶음 없음 · 없는 원소 · 두 판 · 전자 수를 못 읽는 파일')
        # ⑤ 실행 폴더
        ini = lambda R_, b='A', plan_=None, t_=tar, s_=tsha, T_=None: init_run(ctx, T_ or T, plan_ or plan[b], R_, t_, s_, quiet)
        R = {b: os.path.join(tmp, 'run' + b) for b in 'AB'}
        chk(all(ini(R[b], b) == 'new' and ini(R[b], b) == 'exists' and load_run(ctx, R[b], sha[b])[1] == plan[b] for b in 'AB') and open(os.path.join(R['A'], 'plan.txt')).read().startswith(f"MODE=S2\nBUNDLE=A\nJOBS={len(nm['A'])}\nJOB_LIST=T1_C1 T1_C2 ")
            and 'NAME_T1=Zn\n' in open(os.path.join(R['A'], 'plan.txt')).read(), '⑤ init — 처음 · 다시 붙이면 이어서')
        inp = {b: D._read_json(os.path.join(R[b], 's2_inputs.json'))['jobs'] for b in 'AB'}
        one = lambda b, j: render(with_pp(ctx, R[b]), T, J[b][j], os.path.join(R[b], 'jobs', 'pseudo'))[0]
        chk(all(list(inp[b]) == nm[b] and all(m['nelec'] % 2 == 0 for m in inp[b].values()) for b in 'AB') and len({tuple(inp['A'][f'B0_{i}']['kpts']) for i in range(1, 8)}) == 1 and {tuple(m['kpts']) for m in inp['B'].values()} == {(1, 1, 1)}
            and {tuple(inp['A'][j]['kpts']) for j in nm['A'] if j[0] == 'T'} == {(3, 3, 3)}, '⑤ 입력을 모두 만들어 본다 — 전자 수 짝수 · 작은 셀 k 3×3×3 · 큰 셀 묶음은 Γ 한 점')
        a_, b_, c_ = one('A', 'T1_C1'), one('B', 'T1_GC'), one('B', 'T1_BC')
        same = lambda x: [ln for ln in x.replace("/\n&IONS\n    ion_dynamics    = 'bfgs'\n", '').split('\n') if not re.search(r'calculation|prefix|forc_conv|verbosity|K_POINTS|\d \d \d 0 0 0', ln)]
        chk(same(a_) == same(b_) and 'K_POINTS gamma' in b_ and 'automatic' not in b_ and '  3 3 3 0 0 0' in a_ and all(x in c_ for x in ('nat             = 191', 'ecutwfc         = 60', 'ecutrho         = 480', "smearing        = 'gaussian'", 'degauss         = 0.005', 'K_POINTS gamma', "calculation     = 'scf'")),
            '⑤ 작은 셀의 Γ 단일점은 이완의 첫 계산과 k 점만 다르다 (좌표 · 셀 · 설정이 같다) · 큰 셀의 설정')
        os.makedirs(os.path.join(tmp, 'other'))
        D._write_json(os.path.join(tmp, 'other', 'bigcell_meta.json'), {})
        with const(MAX_ELEC=20):
            e_ = stops(lambda: ini(os.path.join(tmp, 'r_el')), '전자가')
        odd = _fake_tar(os.path.join(tmp, 'odd.tar.gz'), dict(FAKE_Z, Mg=9.0))
        chk(e_ and stops(lambda: ini(os.path.join(tmp, 'r_odd'), t_=os.path.join(tmp, 'odd.tar.gz'), s_=odd), '입력을 못 만든다') and stops(lambda: ini(R['A'], 'B'), 'plan_sha256') and stops(lambda: ini(os.path.join(tmp, 'other')), '다른 단계')
            and stops(lambda: load_run(ctx, R['A'], '0' * 64), '블록이 박은') and stops(lambda: load_run(ctx, tmp), 'dft-init 먼저'), '⑤ 음성: 전자가 너무 많은 기준상 · 홀수 전자 · 다른 묶음이나 다른 단계의 폴더 · 다른 계획 · 빈 폴더')
        # ⑥ 처음부터 끝까지 (가짜 출력)
        shown = []

        def drive(R_, b='A', modes=None, limit=999, E_=None, hook=None, T_=None, force=None):
            t_ = T_ or T
            c, (_, _, meta), E = with_pp(ctx, R_), load_run(ctx, R_), E_ or fake_E(t_, b)
            nx = None
            for _ in range(limit):
                nx = next_job(c, t_, meta, R_, shown.append)
                if not nx.get('JOB'):
                    return nx
                if hook:
                    hook(nx)
                j, d = J[b][nx['JOB']], nx['DIR']
                txt, mode = open(os.path.join(d, nx['INPUT']), encoding='utf-8').read(), (modes or {}).get(nx['JOB'], 'conv')
                sv = os.path.join(d, 'tmp', nx['PREFIX'] + '.save')
                os.makedirs(sv, exist_ok=True)
                if nx['MODE'] == 'restart':
                    out = D._fake_relax_text(D.parse_scf_in(txt), e_first_Ry=E[nx['JOB']] / D.RY_EV + RY_LAST, start=2, restart=True)
                else:
                    out = _fake_out(txt, j['kind'], E[nx['JOB']], mode, **({'force': force[nx['JOB']]} if (force or {}).get(nx['JOB']) else {}))
                with open(os.path.join(sv, G.XML), 'w') as fh:
                    fh.write(f"<{j['kind']}/>\n")
                with open(os.path.join(d, nx['OUT']), 'w', encoding='utf-8') as fh:
                    fh.write(out)
                code, msg = finalize(c, t_, meta, R_, j, shown.append)
                if code:
                    return dict(nx, code=code, msg=msg)
            return nx
        jobs = lambda R_, T_=None: load_jobs(ctx, T_ or T, load_run(ctx, R_)[2], R_)
        order = []
        end = drive(R['A'], hook=lambda nx: order.append(nx['JOB']))
        rec = jobs(R['A'])
        want = [j['job'] for j in plan['A']['jobs'] if 'when' not in j]
        collect(ctx, T, load_run(ctx, R['A'])[2], R['A'], shown.append)
        chk(end == {'JOB': ''} and order == want and all(rec[j]['state'] == 'ok' for j in want) and all(rec[j]['state'] == 'skipped' and rec[j]['flags'] == ['not_needed'] for j in nm['A'] if j not in want)
            and f"계산 끝 (묶음 A · 잡 {len(nm['A'])}/{len(nm['A'])} · 돌 필요 없던 것 9)" in verdict(R['A']) and '건너뜀' not in verdict(R['A']), '⑥ 작은 셀 묶음 — 42 잡이 차례로 다 돌고, R4 가 안 걸린 아홉은 돌지 않는다')
        endb = drive(R['B'], 'B')
        collect(ctx, T, load_run(ctx, R['B'])[2], R['B'], shown.append)
        chk(endb == {'JOB': ''} and all(r['state'] == 'ok' for r in jobs(R['B']).values()) and '계산 끝 (묶음 B · 잡 25/25)' in verdict(R['B']), '⑥ 큰 셀 묶음 — 25 잡')
        raw = {b: os.path.join(tmp, 'raw' + b) for b in 'AB'}
        for b in 'AB':
            export(ctx, R[b], raw[b], shown.append)
        rd = lambda b='A', p=None, w=tsha: reread(ctx, T, *load_run(ctx, p or raw[b])[1:], p or raw[b], w)
        chk(all({k: (r['state'], r['result']) for k, r in rd(b).items()} == {k: (r['state'], r['result']) for k, r in jobs(R[b]).items()} for b in 'AB'), '⑥ 올라온 출력을 다시 읽은 기록이 그 기계의 기록과 같다')
        E0 = fake_E(T, 'A')
        chk(abs(rec['T1_C1']['result']['first_scf_eV'] - rec['T1_C1']['result']['energy']['value'] - RY_LAST * D.RY_EV) < 1e-6 and abs(rec['T1_N1']['result']['energy_eV'] - E0['T1_N1']) < 1e-6 and rec['T2_C1']['result']['energy']['status'] == 'ok',
            '⑥ 이완의 기록에 첫 단일점과 마지막 에너지가 따로 남는다')
        txts = shown + [verdict(R[b]) for b in 'AB'] + [plan_line(T, plan[b]) for b in 'AB']
        chk(txts and not any(re.search(r'\d\.\d', re.sub(r'DFT GPU \d+\.\d+ h', '', s)) for s in txts), '⑥ 화면에 나간 줄에 에너지가 없다')
        # ⑦ R4 — 다른 배치가 낮으면 그 배치도 이완한다
        Q = lambda k: (ini(os.path.join(tmp, k)), os.path.join(tmp, k))[1]
        up = lambda job, dv: dict(E0, **{job: E0['T4_C1'] + RY_LAST * D.RY_EV + dv})
        r1, r2 = Q('r4a'), Q('r4b')
        drive(r1, E_=up('T4_N1', -0.051))
        drive(r2, E_=up('T4_N1', -0.049))
        chk(jobs(r1)['T4_X1']['state'] == 'ok' and jobs(r2)['T4_X1']['flags'] == ['not_needed'] and jobs(r1)['T1_X1']['flags'] == ['not_needed'], '⑦ R4 — 단일점이 0.05 eV 넘게 낮을 때만 그 배치를 이완한다')
        low = min(E0['T1_C1'], E0['T1_C2']) + RY_LAST * D.RY_EV
        r3, r4 = Q('r4c'), Q('r4d')
        drive(r3, E_=dict(E0, T1_N1=low - 0.051))
        drive(r4, E_=dict(E0, T1_N1=low - 0.049))
        chk(E0['T1_C2'] < E0['T1_C1'] and jobs(r3)['T1_X1']['state'] == 'ok' and jobs(r4)['T1_X1']['flags'] == ['not_needed'], '⑦ R4 — 배치가 바뀐 도펀트는 두 배치 가운데 낮은 것과 견준다')
        # ⑧ 끊김 · 실패 · 멈춤
        R2 = Q('run2')
        nx = drive(R2, modes={'T1_C2': 'crash'})
        chk(nx.get('code') == 3 and nx['JOB'] == 'T1_C2' and '끝 표시 없이' in nx['msg'] and list(jobs(R2)) == ['T1_C1'], '⑧ 크래시는 3 — 기록하지 않는다')
        nx = drive(R2, modes={'T1_R1': 'stop'})
        chk(nx.get('code') == 4 and nx['JOB'] == 'T1_R1' and len(jobs(R2)['T1_C2']['segments']) == 2, '⑧ 끊긴 잡은 처음부터 (조각은 남긴다) · 이완이 깨끗이 멈추면 4')
        got = []
        drive(R2, limit=1, hook=got.append)
        q = jobs(R2)['T1_R1']
        chk(got[0]['MODE'] == 'restart' and got[0]['INPUT'] == 'relax_restart.in' and q['state'] == 'ok' and len(q['segments']) == 2 and abs(q['result']['first_scf_eV'] - q['result']['energy']['value'] - RY_LAST * D.RY_EV) < 1e-6,
            '⑧ 다시 붙이면 이완은 이어서 돈다 — 첫 단일점은 첫 조각의 것')
        nx = drive(R2, modes={'T2_C2': 'bfgs_failed', 'T1_N1': 'oom'})
        q = jobs(R2)
        chk(nx.get('code') == 3 and nx['JOB'] == 'T1_N1' and '메모리' in nx['msg'] and q['T2_C2']['state'] == 'failed' and q['T2_R2']['state'] == 'skipped' and 'T2_C2' in q['T2_R2']['reason'] and q['T2_R1']['state'] == 'ok' and q['T3_C1']['state'] == 'ok',
            '⑧ 이완이 실패하면 거기 기댄 것만 건너뛰고 나머지는 돈다')
        chk('되풀이하지 않는다' in drive(R2).get('STOP_WHY', ''), '⑧ 음성: 메모리 오류로 끝난 잡은 다시 안 돌리고 멈춘다')
        R6, keep_n = Q('run6'), D.QE_RELAX_NSTEP
        try:
            drive(R6, modes={'T1_C1': 'stop'})
            D.QE_RELAX_NSTEP = 1
            nx = next_job(with_pp(ctx, R6), T, load_run(ctx, R6)[2], R6, shown.append)
        finally:
            D.QE_RELAX_NSTEP = keep_n
        q = jobs(R6)
        chk(q['T1_C1']['state'] == 'failed' and '이어 돌기 합' in q['T1_C1']['reason'] and nx['JOB'] == 'T1_C2', '⑧ 이완의 걸음 수는 이어 돌기 합으로 센다 — 다 쓰면 미수렴으로 적고 다음으로 간다')
        drive(R6)
        q = jobs(R6)
        chk(q['T1_R1']['state'] == q['T1_N1']['state'] == q['T1_X1']['state'] == 'skipped' and q['T1_R1']['flags'] == [] and q['T2_C1']['state'] == 'ok' and '실패 1' in verdict(R6) and '건너뜀 3' in verdict(R6), '⑧ 가장 낮은 배치가 안 되면 그 도펀트의 나머지만 건너뛴다')
        R5 = Q('run5')
        drive(R5, limit=1)
        d5 = os.path.join(R5, 'jobs', 't1_c2')
        os.makedirs(d5, exist_ok=True)
        with open(os.path.join(d5, 'relax.in'), 'w') as fh:
            fh.write('&CONTROL\n/\n')
        c1 = stops(lambda: drive(R5), '만든 글과 다르다')
        shutil.rmtree(d5)
        pj = os.path.join(R5, 's2_inputs.json')
        w = D._read_json(pj)
        w['jobs']['T1_C2']['input_sha256'] = '0' * 64
        D._write_json(pj, w)
        c2 = stops(lambda: drive(R5), '적은 지문과 다르다')
        with open(os.path.join(R5, 'jobs', 'pseudo', 'al_pbe_v1.4.uspp.F.UPF'), 'a') as fh:
            fh.write(' ')
        c3 = stops(lambda: with_pp(ctx, R5), '다르다')
        D.append_jsonl(os.path.join(R5, 'jobs.jsonl'), F._jsonl(os.path.join(R5, 'jobs.jsonl'))[0])
        c4 = stops(lambda: jobs(R5), '두 번이다')
        pt = os.path.join(R5, 's2_targets.json')
        w = D._read_json(pt)
        w['targets'][0]['C'][0]['positions_A'][0][0] += 0.01
        D._write_json(pt, w)
        c5 = stops(lambda: load_run(ctx, R5), 'init 때와 다르다')
        chk(c1 and c2 and c3 and c4 and c5 and stops(lambda: collect(ctx, T, load_run(ctx, r1)[2], os.path.join(tmp, 'none'), quiet), '기록이 없는 잡'), '⑧ 음성: 바뀐 입력 · 입력 지문 · PP · 두 번 적힌 기록 · 바뀐 대상 파일 · 안 돈 잡이면 멈춤')
        # ⑨ 단일점 출력 판독의 음성
        cz, tx = with_pp(ctx, R['B']), one('B', 'T1_BR')
        sp = lambda mode: judge_sp(cz, struct(T, J['B']['T1_BR']), [('scf.out', _fake_out(tx, 'sp', -30000.0, mode))])
        for mode, code, needle in (('nogpu', 0, 'GPU 줄 없음'), ('version', 0, '봉인'), ('noconv', 0, '미수렴'), ('moved', 0, '좌표가 입력과'), ('cell', 0, '셀이 입력과'), ('twobang', 0, '에너지 줄 2'), ('dropforce', 0, '힘 줄'),
                                   ('rename', 0, '원자 목록'), ('crash', 3, '끝 표시 없이'), ('oom', 3, '메모리'), ('error', 3, 'QE 오류'), ('stop', 4, '깨끗이 멈춤')):
            r_ = sp(mode)
            chk(r_[:2] == (code, 'failed') and needle in r_[2], f'⑨ 음성: 단일점 {mode} → {code} failed')
        ra = judge_relax(T, cz, struct(T, J['A']['T1_C1']), [('relax.out', _fake_out(one('A', 'T1_C1'), 'relax', E0['T1_C1'], 'nogpu_run'))], tmp)
        chk(ra[1] == 'failed' and 'GPU 줄 없음' in ra[3], '⑨ 음성: 이완이 CPU 로 돌았으면 failed')
        # ⑩ 회수 묶음의 음성

        def broken(edit, needle, resum=True, w=tsha):
            p = os.path.join(tmp, 'raw_bad')
            shutil.rmtree(p, ignore_errors=True)
            shutil.copytree(raw['A'], p)
            edit(p)
            if resum:
                D.resum(p)
            return stops(lambda: rd(p=p, w=w), needle)

        def gz_edit(p, a_, b_):
            t_ = gzip.open(p, 'rt', encoding='utf-8').read()
            assert a_ in t_
            with open(p, 'wb') as fh:
                fh.write(D._gz_bytes(t_.replace(a_, b_, 1).encode('utf-8')))

        def jl(p, job, fn):
            q = os.path.join(p, 'jobs.jsonl')
            rs_ = F._jsonl(q)
            for r in rs_:
                if r['job'] == job:
                    fn(r)
            os.unlink(q)
            for r in rs_:
                D.append_jsonl(q, r)
        chk(broken(lambda p: open(os.path.join(p, 'plan.txt'), 'a').write('x'), 'SHA256SUMS 와 다르다', resum=False)
            and broken(lambda p: gz_edit(os.path.join(p, 'jobs', 't1_n1', 'scf.out.gz'), 'JOB DONE', 'JOB  DONE'), '읽은 출력이 아니다')
            and broken(lambda p: jl(p, 'T1_N1', lambda r: r['result'].update(energy_eV=1.0)), '올라온 기록과 다르다')
            and broken(lambda p: jl(p, 'T1_N1', lambda r: r.update(input_sha256='0' * 64)), '입력이 여기서 만든 글과')
            and broken(lambda p: open(os.path.join(p, 'jobs', 't1_n1', 'scf.in'), 'a').write('\n'), '입력이 여기서 만든 글과')
            and broken(lambda p: gz_edit(os.path.join(p, 'pseudo_new', 'al_pbe_v1.4.uspp.F.UPF.gz'), 'x', 'y'), '다르다') and broken(quiet, 'GBRV 묶음이 박아 둔 것이 아니다', w=None),
            '⑩ 음성: 묶음 지문 · 고친 출력 · 고친 기록 (값 · 입력) · 고친 입력 · 고친 PP · 다른 PP 묶음을 알아챈다')
        rawx = os.path.join(tmp, 'raw_x')
        export(ctx, r1, rawx, quiet)

        def hide(p):                # R4 가 걸린 이완을 '돌 필요 없음' 으로 바꿔 적은 묶음
            jl(p, 'T4_X1', lambda r: r.update(state='skipped', flags=['not_needed'], result={}, segments=[]))
        shutil.copytree(rawx, rawx + '2')
        hide(rawx + '2')
        D.resum(rawx + '2')
        chk(rd(p=rawx)['T4_X1']['state'] == 'ok' and stops(lambda: rd(p=rawx + '2'), 'R4 가 걸리는데'), '⑩ 음성: 규칙 R4 가 걸리는데 돌지 않은 묶음을 알아챈다')
        rawp = os.path.join(tmp, 'raw6')
        export(ctx, R6, rawp, quiet)
        chk(rd(p=rawp)['T1_C1']['state'] == 'failed' and stops(lambda: export(ctx, R6, rawp, quiet), '덮어쓰지'), '⑩ 걸음을 다 쓴 이완의 기록도 그대로 읽는다 · 있는 자리에 덮어쓰지 않는다')
        # ⑪ 명령줄

        def cli(*a_):
            with contextlib.redirect_stdout(io.StringIO()) as b_:
                rc_ = main([a_[0], '--expect-seal', seal] + list(a_[1:]))
            return rc_, b_.getvalue()
        c2, c3 = cli('dft-plan', '--targets', tp, '--bundle', 'A', '--expect-plan', sha['A']), cli('dft-plan', '--targets', tp, '--bundle', 'B', '--expect-plan', sha['A'])
        real = ledger_ok
        try:
            globals()['ledger_ok'] = lambda root=None: (False, '아직 비준되지 않았다')
            c1 = cli('dft-plan', '--targets', tp, '--bundle', 'A')
        finally:
            globals()['ledger_ok'] = real
        c5, c6, c7, c8 = cli('dft-check', '--run', R['A'], '--job', 'T9_X'), cli('dft-check', '--run', R['A'], '--job', 'T1_N1'), cli('status', '--run', R['A'], '--write-verdict'), cli('dft-next', '--run', R['A'])
        chk(c1[0] == 2 and '비준' in c1[1] and c2[0] == 0 and f"PLAN_SHA={sha['A']}" in c2[1] and c3[0] == 2 and c5[0] == 2 and c6[0] == 0 and '이미 기록됨' in c6[1] and c7[0] == 0 and os.path.isfile(os.path.join(R['A'], 'verdict.txt')) and c8 == (0, 'JOB=\n')
            and cli('targets', '--out', tp)[0] == 2, '⑪ 명령줄 — 비준 전에는 시작하지 않는다 · 계획 해시 · 다른 묶음의 해시 · 모르는 잡 · 있는 대상 파일이면 멈춤')
        # ⑫ 장벽 묶음 C — 대상
        def rdg(low=None, held=(), **kw):          # A · B 의 판독 (장벽이 쓰는 칸만)
            return dict({'schema': SCHEMA['read'], 'manifest_sha256': seal, '큰_셀': {}, '멈추고_묻는다': False,
                         '작은_셀': {t['key']: {'보류': ['x'] if t['element'] in held else [], '가장_낮은_배치': {'잡': (low or {}).get(t['element'], t['tag'].upper() + '_C1')}} for t in T['targets']}}, **kw)
        mb = lambda r=None, o=old, b=big, t_=T: json.loads(json.dumps(make_barriers(ctx, o, b, t_, r or rdg(), pins)))
        C = mb()
        cb = {t['element']: t for t in C['targets']}
        e3 = pinned_json(S.ROOT, RAW05, 'dft_collect/e3_dft.json')['paths']
        chk([t['key'] for t in C['targets']] == list(KEYS) and C['held'] == [] and [[e['orbit'].split('|')[0] for e in t['E']] for t in C['targets']] == [['28->6']] * 4 + [['0->31']] * 2 and {t['R'] for t in C['targets']} == {f'T{i}_R1' for i in range(1, 7)}
            and all(t['F']['orbit'] == t['SF']['orbit'].split('->')[1].split('|', 1)[1] for t in C['targets']), '⑫ 장벽의 대상 — 여섯 도펀트마다 탈출 홉 하나 · 먼 홉 하나 · 먼 홉의 끝점')
        chk([c['name'] for c in C['cal']] == list(CAL) and all(c['E_near_eV'] == e3[c['name']]['initial']['energy']['value'] and c['escape_eV'] == e3[c['name']]['dft']['escape']['value'] and c['orbit'] == e3[c['name']]['hop_id'] and c['symbols'] == e3[c['name']]['symbols'] for c in C['cal']),
            '⑫ 견줌 둘 — 0 단계에서 DFT 로 끝까지 푼 두 홉의 값')
        fin3 = lambda k: (lambda q: q['initial']['energy']['value'] + q['dft']['escape']['value'])(e3[k])
        dist = lambda q, P: (lambda d: np.linalg.norm(d - d.mean(0), axis=1))((lambda d: d - np.rint(d @ np.linalg.inv(T['cells_A']['3'])) @ np.asarray(T['cells_A']['3']))(np.asarray(q['positions_A']) - np.asarray(P)))
        mid = {k: (np.asarray(e3[k]['initial']['positions_A']) + np.asarray(e3[k]['final']['positions_A'])) / 2 for k in CAL}
        chk(all(near(q) > 1.9 for t in C['targets'] for q in [t['F'], t['SF'], *t['E']]) and all(near(c) > 1.9 and np.delete(dist(c, mid[c['name']]), c['moving']).max() < 0.35 and c['symbols'][c['moving']] == 'Li' for c in C['cal'])
            and all(D.composition(q['symbols']) == by[t['element']]['comp'] for t in C['targets'] for q in [t['F'], t['SF'], *t['E']]), '⑫ 안장점과 끝점의 구조 — 가장 가까운 두 원자가 1.9 Å 보다 멀고 조성이 맞다 · 견줌의 안장점은 두 끝점 사이다')
        t4 = lambda k: B.terms(big if by[k]['changed'] else old, by[k]['key'], 4)
        t3 = lambda k: B.terms(big if by[k]['changed'] else old, by[k]['key'], 3)
        def peak(el, q):          # 그 도펀트의 기록에서 가장 높은 상 (같은 홉이 두 기록에 다 있다)
            m = next(r['neb'] for r in (big if by[el]['changed'] else old).rec.values() if r['state'] == 'ok' and 'neb' in r and abs(r['profile']['KRA']['value'] - q['uma']['KRA_eV']) < 1e-9)
            return np.asarray(m['positions_A'][int(np.argmax(m['energies_eV']))], float)
        pz = pinned_json(S.ROOT, RAW05, 'dft_plan.json')['paths']['Zr']; rz = next(r for r in map(json.loads, gzip.open(pinned_file(S.ROOT, RAW03, 'neb/records.jsonl.gz'), 'rt', encoding='utf-8')) if r['path_id'] == pz['s03_path_id'])
        at_ = lambda f: np.asarray(saddle({**ctx, 'a_uma': ctx['a_uma'] * f}, rz['neb'], rz['symbols'], None, pz['moving_atom'], 'x', 'x')['positions_A'], float)
        chk(all(np.allclose(np.asarray(q['positions_A'], float), peak(t['element'], q), atol=1e-5) for t in C['targets'] for q in [t['SF'], *t['E']]) and np.allclose(at_(1.01) * 1.01, at_(1.0), atol=2e-5),
            '⑫ 안장점은 길에서 가장 높은 상이고, 분율 좌표 그대로 DFT 의 셀로 옮긴다 (UMA 이완이 DFT 격자에서 한 걸음도 안 움직여 두 셀이 같다 — 1 % 다른 격자를 만들어 본다)')
        chk(stops(lambda: calibrations({**ctx, 'a_uma': ctx['a_uma'] * 1.001}), '서로 안 맞는다'), '⑫ 음성: 견줌의 UMA 셀이 지금 것과 다르면 멈춘다')

        def turned(f):          # Al 의 풀어낸 상태 둘의 차례를 뒤집거나 이름을 바꾼 대상 (만든 것)
            T_ = json.loads(json.dumps(T)); q = next(x for x in T_['targets'] if x['element'] == 'Al'); f(q)
            return T_

        def flip(q):
            q['R'] = q['R'][::-1]
            for c in q['C']:
                c['R'] = [len(q['R']) - 1 - j for j in c['R']]
        chk(len(by['Al']['R']) == 2 and next(t['R'] for t in mb(t_=turned(flip))['targets'] if t['element'] == 'Al') == 'T2_R2' and stops(lambda: mb(t_=turned(lambda q: [r.update(orbit='?') for r in q['R']])), '풀어낸 상태에 없다'),
            '⑫ 먼 홉이 떠나는 상태는 자리의 이름으로 찾는다 (차례가 아니라) · 음성: A 에 없으면 멈춘다')
        ends = [q['uma'] for m in (C, mb(rdg({'Al': 'T2_C2', 'Ga': 'T3_C2'}))) for t in m['targets'] for q in [t['SF'], *t['E']]]
        path = {round(r['profile']['KRA']['value'], 9): r['neb']['energies_eV'] for u_ in (old, big) for r in u_.rec.values() if r['state'] == 'ok' and 'neb' in r}
        chk(len(ends) >= 26 and all(abs(u['end_eV'] - (path[round(u['KRA_eV'], 9)][-1] - path[round(u['KRA_eV'], 9)][0])) < 1e-4 for u in ends) and any(abs(u['end_eV']) > .02 for u in ends), '⑫ 다른 끝점의 높이 = 길의 마지막 상 − 첫 상 (부호까지 · 안장점이 두 끝점보다 높은지 볼 때 쓴다)')
        chk(all(abs(cb[k]['SF']['uma']['KRA_eV'] - t3(k)[1]) < 1e-9 and abs(cb[k]['E'][0]['uma']['escape_eV'] - t3(k)[2]) < 1e-9 and abs(cb[k]['uma4']['KRA_eV'] - t4(k)[1]) < 1e-9 and cb[k]['uma4']['escape_eV'] == t4(k)[2] for k in cb), '⑫ 견줄 UMA 의 장벽이 1 단계 · 큰 셀 판독기의 값과 같다')
        C2 = mb(rdg({'Zn': 'T1_C2', 'Al': 'T2_C2', 'Mg': 'T4_X1'}, held=('Ga',)))
        c2 = {t['element']: t for t in C2['targets']}
        chk(C2['held'] == ['Ga_8c'] and [(e['arr'], e['orbit'].split('|')[0]) for e in c2['Al']['E']] == [(0, '28->6'), (1, '31->19')] and c2['Zn']['C'] == ['T1_C1', 'T1_C2'] and len(c2['Zn']['E']) == 1 and c2['Mg']['C'] == ['T4_C1'] and '확인 못 함' in c2['Mg']['note'] and c2['Al']['note'] is None,
            '⑫ DFT 가 앞의 배치를 고르면 두 배치의 탈출 홉을 다 본다 · 보류된 도펀트는 뺀다 · 다른 배치 (R4) 로 바뀌면 그 까닭을 적는다')
        ptask = next(p['task'] for p in old.paths('Mg_8c') if p['kind'] == 'escape')
        pr = old.rec[ptask]
        nb = lambda **kw: dict(copy.deepcopy(pr['neb']), **kw)
        up_ = [float(i) for i in range(len(pr['neb']['energies_eV']))]
        off_ = copy.deepcopy(pr['neb'])
        k_ = int(np.argmax(off_['energies_eV']))
        off_['positions_A'][k_][0 if pr['moving'] else 1][0] += 1.6
        chk(stops(lambda: mb(rdg(manifest_sha256='0' * 64)), '다 읽은 판독이 아니다') and stops(lambda: mb(rdg(큰_셀=None)), '다 읽은 판독이 아니다') and stops(lambda: mb(rdg(멈추고_묻는다=True)), '보류가 둘을 넘는다') and stops(lambda: mb(rdg({'Zn': 'T2_C1'})), '대상 파일에 없다')
            and stops(lambda: mb(rdg({'Mg': 'T4_C2'})), '대상 파일에 없다') and stops(lambda: mb(rdg(held=('Zn', 'Al', 'Ga', 'Mg', 'Cl', 'Br'))), '장벽을 셀 도펀트가 없다'), '⑫ 음성: 다른 봉인 · 큰 셀을 안 읽은 판독 · 보류가 너무 많은 판독 · 모르는 배치 · 다 보류')
        chk(stops(lambda: mb(o=but(old, ptask, state='flagged')), '성하지 않다') and stops(lambda: mb(o=but(old, ptask, neb=nb(converged=False))), '끝까지 풀리지') and stops(lambda: mb(o=but(old, ptask, neb=nb(energies_eV=up_))), '끝점이 가장 높다')
            and stops(lambda: mb(o=but(old, ptask, neb=off_)), '제자리를 벗어났다') and stops(lambda: mb(o=but(old, ptask, moving=pr['moving'] + 1)), '기록과 다르다'), '⑫ 음성: 표지가 붙은 경로 · 덜 풀린 경로 · 끝점이 가장 높은 경로 · 벗어난 원자 · 다른 뛰는 원자')
        with const(RAW03=(RAW03[0], '0' * 64)):
            a_ = stops(mb, '박아 둔 지문과 다르다')
        with const(ESC_EV=9.0):
            n9 = [len(t['E']) for t in mb(rdg({'Al': 'T2_C2'}))['targets']]
        chk(a_ and n9 == [1, 3, 1, 1, 1, 1], '⑫ 음성: 견줌 자료의 지문 · 창을 넓히면 둘째 탈출 홉이 든다')
        # ⑬ 장벽 묶음의 계획 · 끝까지
        plan['C'] = make_plan(ctx, C, 'C')
        J['C'] = {j['job']: j for j in jobs_of(C, 'C')}
        nm['C'], sha['C'] = [j['job'] for j in plan['C']['jobs']], F.canon_sha(plan['C'])
        chk(nm['C'][:5] == ['CAL_ZR', 'CAL_CUI', 'T1_F', 'T1_SF', 'T1_SE1'] and len(nm['C']) == 20 and sum(j['kind'] == 'relax' for j in plan['C']['jobs']) == 6 and plan['C']['rules'] == {'CAP_GPUH': 14, 'R1_EV': '0.05', 'ESC_EV': '0.05', 'ESC_MAX': 3}
            and stops(lambda: jobs_of(C, 'A'), '묶음 A 의 것이 아니다') and stops(lambda: jobs_of(C, 'B'), '묶음 B 의 것이 아니다') and sha['C'] == F.canon_sha(make_plan(ctx, json.loads(json.dumps(mb())), 'C')), '⑬ 계획 — 견줌이 맨 먼저 · 잡 스물 · 음성: 다른 묶음의 대상 파일')
        line = {b: re.search(r'PLAN=([0-9a-f]{64})', open(os.path.join(S.ROOT, 'tools/doping', f), encoding='utf-8').read())[1] for b, f in (('A', 'li2s_stage2a_kgy.sh'), ('B', 'li2s_stage2b_gabia.sh'))}
        chk(all(line[b] == sha[b] for b in 'AB'), '⑬ 앞의 두 묶음의 계획은 돌고 있는 줄이 박은 해시 그대로다')
        RC = os.path.join(tmp, 'runC')
        chk(ini(RC, 'C', T_=C) == 'new' and ini(RC, 'C', T_=C) == 'exists' and load_run(ctx, RC, sha['C'])[0] == C, '⑬ init — 처음 · 다시 붙이면 이어서')
        order = []
        end = drive(RC, 'C', hook=lambda nx: order.append(nx['JOB']), T_=C)
        qc = jobs(RC, C)
        collect(ctx, C, load_run(ctx, RC)[2], RC, shown.append)
        export(ctx, RC, os.path.join(tmp, 'rawC'), shown.append)
        rr = reread(ctx, *load_run(ctx, os.path.join(tmp, 'rawC')), os.path.join(tmp, 'rawC'), tsha)
        chk(end == {'JOB': ''} and order == nm['C'] and all(r['state'] == 'ok' for r in qc.values()) and '계산 끝 (묶음 C · 잡 20/20)' in verdict(RC) and {k: r['result'] for k, r in rr.items()} == {k: r['result'] for k, r in qc.items()}, '⑬ 장벽 묶음이 차례로 다 돌고, 다시 읽은 기록이 같다')
        n_ = len(C['targets'][0]['SF']['symbols'])
        chk(all(('force_l2_eV_A' in r['result']) == (r['kind'] == 'sp') for r in qc.values()) and abs(qc['T1_SF']['result']['force_l2_eV_A'] ** 2 - (0.01 ** 2 + (n_ - 1) * 3 * (1e-5 * D.RYB_EVA) ** 2)) < 1e-7 and not any('force_l2_eV_A' in r['result'] for r in rec.values()),
            '⑬ 안장점에는 모든 원자의 힘을 더한 길이를 함께 적는다 (앞의 두 묶음의 기록 꼴은 그대로다)')

        def calib(k, shift=None, modes=None):
            r_ = os.path.join(tmp, k)
            ini(r_, 'C', T_=C)
            return drive(r_, 'C', E_=fake_E(C, 'C', shift), modes=modes, T_=C, limit=4), jobs(r_, C)
        g1, g2 = calib('cal1', {'CAL_ZR': 0.049, 'CAL_CUI': -0.049}), calib('cal2', {'CAL_CUI': -0.051})
        g3, g4 = calib('cal3', modes={'CAL_ZR': 'noconv'}), calib('cal4', {'CAL_ZR': 0.051})
        chk('STOP_WHY' not in g1[0] and len(g1[1]) == 4 and all('규칙 R1' in g[0].get('STOP_WHY', '') and list(g[1]) == ['CAL_ZR', 'CAL_CUI'] for g in (g2, g3, g4)) and 'CuI' in g2[0]['STOP_WHY'] and '못 쟀다' in g3[0]['STOP_WHY'] and not re.search(r'\d\.\d', g2[0]['STOP_WHY']),
            '⑬ 규칙 R1 — 두 견줌이 다 있고 0.05 eV 안일 때만 나머지를 돈다 (하나라도 아니면 멈춘다 · 값은 안 찍는다)')
        tq, tr_ = os.path.join(tmp, 'TC.json'), os.path.join(tmp, 'read.json')
        D._write_json(tr_, rdg())
        c1, c2 = cli('barriers', '--targets', tp, '--read', tr_, '--out', tq), cli('barriers', '--targets', tp, '--read', tr_, '--out', tq)
        D._write_json(os.path.join(tmp, 'Tx.json'), dict(T, cells_A=dict(T['cells_A'], extra=[])))
        c3, c4 = cli('dft-plan', '--targets', tq, '--bundle', 'C'), cli('dft-plan', '--targets', tq, '--bundle', 'A')
        c5 = cli('barriers', '--targets', os.path.join(tmp, 'Tx.json'), '--read', tr_, '--out', tq + '2')
        cq = D._read_json(tq)
        chk(c1[0] == 0 and '잡 20' in c1[1] and c2[0] == 2 and '덮어쓰지' in c2[1] and c3[0] == 0 and c4[0] == 2 and c5[0] == 2 and {k: v for k, v in cq.items() if k != 'src'} == {k: v for k, v in C.items() if k != 'src'} and [x[0] for x in cq['src'][-2:]] == ['targets', 'read'] and not re.search(r'\d\.\d{3}', c1[1]),
            '⑬ 명령줄 — 판독에서 장벽의 대상을 만든다 · 음성: 있는 파일 · 다른 묶음 · 원자료와 다른 대상 파일')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'selftest: {res[1]}/{res[0]} · {time.monotonic() - t_start:.0f} s')
    return 0 if res[0] == res[1] else 1


if __name__ == '__main__':
    sys.exit(main())
