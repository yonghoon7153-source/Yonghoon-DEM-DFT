#!/usr/bin/env python3
"""li2s_stage2_read.py — Li₂S 양극 도핑 2 단계의 판독: 작은 셀 (A · kgy) · 큰 셀 (B · gabia) · 장벽 (C · kgy) 의 DFT 로, UMA 가 말한 것 가운데 무엇이 남는지 센다.

규칙 = 비준된 글 (원장 D-2026-12-28-li2s-stage2-dft-check 의 rules_text ㄹ · ㅁ · ㅂ) + 등록의 추가 기록 (db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json). 비용 · 녹이는 에너지의 셈은 A · B 가, 장벽의 셈은 C 가 올라오기 전에 썼다.

  python3 tools/doping/li2s_stage2_read.py --expect-seal <봉인> --a <A 묶음> [--b <B 묶음> [--c <C 묶음>]] --out <판독 JSON>
  python3 tools/doping/li2s_stage2_read.py --selftest

화면에는 에너지를 찍지 않는다 (크기의 갈래만). 값은 --out 에 적고, 그 파일은 원자료 옆 (db/raw/…/read/) 에만 둔다.

못 하는 것: 장벽은 UMA 가 찾은 안장점에서 DFT 로 한 번 센 값이다 — DFT 에 더 낮은 다른 길이 있어도 모른다. 장벽 묶음이 없으면 세는 법 셋 가운데 비용만 말하고 '장벽 전' 이라고 적는다.
  큰 셀의 장벽은 안 셌다 — 작은 셀의 DFT 장벽에 UMA 가 본 셀 크기의 차를 더해 쓴다.
  큰 셀은 UMA 가 고른 배치 하나만 셌다 — DFT 가 다른 배치를 고르면 그 도펀트의 큰 셀은 말하지 않는다. 계산하지 않은 배치가 더 낮은지는 모른다.
  겨루는 상은 UMA 가 고른 것뿐이다 — 다른 상이 이기면 녹이는 에너지는 이보다 크다."""
import argparse
import itertools
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import li2s_stage2 as Z  # noqa: E402

S, D, F, Stop = Z.S, Z.D, Z.F, Z.Stop
UMA = ('db/raw/li2s_cathode_doping_bigcell_2026_12_30/read/read.json', 'e06b351ae367a95ca526b9c9fd33640ae8bfa3170a5a87dbe73a948768e23a60')      # 큰 셀까지 읽은 UMA 값 (세는 법 셋 · 바뀐 배치가 낮아진 폭)
TIE, R3_E1, R3_COST, SIGN_MIN, HOLD_MAX = 0.05, 0.15, 0.10, 0.05, 2      # eV — 갈렸다고 보는 차 · R3 의 두 폭 · 부호를 보는 선 · 이보다 많이 보류되면 멈추고 묻는다
R3_BAR, R2_MAX, R2_L2, FREE, R2_STOP = 0.10, Z.LEDGER['saddle_force_eV_per_A'], Z.LEDGER['saddle_force_l2_eV_per_A'], Z.LEDGER['nonbinding_escape_eV'], 2      # 장벽: R3 의 폭 · R2 의 두 문턱 (eV/Å) · 탈출 항이 이만큼 넘게 낮으면 열쇠를 정하지 않는다 · 열쇠를 정하는 항이 이만큼 걸리면 멈추고 묻는다
WAYS = ('등록한 열쇠', '떼어 내는 비용만', '비용의 절반 + 먼 홉')
SCHEMA = 'li2s_s2_read/v1'


# ---------------------------------------------------------------- 자료
def num(x, what):
    """유한한 실수만 받는다 (참 · 거짓도 수가 아니다)."""
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise Stop(f'{what}: 수가 아니다 ({x!r}) — 손으로 본다')
    return float(x)


def uma_values(root=None, doc=None):
    """UMA 의 값 → {'값': {(셀, 세는 법): {도펀트: eV}}, '낮아진': {도펀트: eV}} (바뀐 배치가 큰 셀에서 앞의 것보다 얼마나 낮나)."""
    if doc is None:
        p = os.path.join(root or S.ROOT, UMA[0])
        if S._sha256_file(p) != UMA[1]:
            raise Stop('큰 셀의 UMA 판독이 박아 둔 것과 다르다')
        doc = D._read_json(p)
    val = {(n, w): {k: num(v, f'UMA {w} {k}') for k, v in doc['ways'][f'{n}×{n}×{n}'][w]['값_eV'].items()} for n in (3, 4) for w in WAYS}
    if any(sorted(v) != sorted(Z.KEYS) for v in val.values()):
        raise Stop('UMA 판독의 도펀트가 비준한 여섯과 다르다')
    return {'값': val, '낮아진': {k: num(d['낮아진_만큼_eV'], f'{k} 낮아진 만큼') for k, d in doc['dopants'].items() if d['바뀌었나']}}


def load(ctx, raw, bundle):
    """올라온 묶음 → (대상, {잡: 기록}). 출력을 다시 읽어 기록과 같은지 본다 (li2s_stage2.reread)."""
    T, plan, meta = Z.load_run(ctx, raw)
    if meta['bundle'] != bundle:
        raise Stop(f"{D._rel(raw)} 은 묶음 {meta['bundle']} 이다 ({bundle} 자리에 왔다)")
    return T, Z.reread(ctx, T, plan, meta, raw)


state = lambda done, j: (done.get(j) or {}).get('state', 'missing')      # noqa: E731
vc = lambda pid: 'VC_' + ''.join(c if c.isalnum() else '_' for c in pid.lower())      # noqa: E731


def relaxed(done, j):
    """이온 이완의 마지막 에너지 (eV)."""
    return num(done[j]['result']['energy']['value'], j)


def first(done, j):
    """이온 이완의 첫 SCF = UMA 좌표의 단일점 (eV)."""
    return num(done[j]['result']['first_scf_eV'], j + ' 첫 SCF')


def single(done, j):
    return num(done[j]['result']['energy_eV'], j)


# ---------------------------------------------------------------- 셈
def bulk(T, done):
    """부피 보정의 B (GPa) → (값 · 없으면 None, 까닭)."""
    n = len(T['eos']['fractions'])
    if any(state(done, f'B0_{i + 1}') != 'ok' for i in range(n)):
        return None, 'B 의 일곱 점이 다 있지 않다'
    v = abs(float(np.linalg.det(np.asarray(T['eos']['prim_cell_A'], float))))
    try:
        return num(S.fit_b0([v * f for f in T['eos']['fractions']], [single(done, f'B0_{i + 1}') for i in range(n)], expected_fractions=T['eos']['fractions'], v_ref=T['eos']['V_ref_A3'])['B0_GPa'], 'B'), None
    except ValueError as e:
        return None, Z.mask(str(e))


def phases(T, t, done):
    """이긴 분해의 상마다 DFT 에너지 (화학식 하나 · 같은 화학식의 꼴 가운데 가장 낮은 것) → (상 목록, 못 잰 것, 낮은 꼴이 바뀐 것)."""
    out, miss, moved = [], [], []
    for d in t['win']:
        pid = d['material_id']
        if pid in T['known_phases']:
            e = num(T['known_phases'][pid], pid)
        else:
            same = [p for p in T['phases'] if p['formula'] == next(q['formula'] for q in T['phases'] if q['id'] == pid)]
            bad = [p['id'] for p in same if state(done, vc(p['id'])) != 'ok']
            miss += bad
            if bad:
                continue
            e, low = min((num(done[vc(p['id'])]['result']['energy_eV_fu'], p['id']), p['id']) for p in same)
            if low != pid:
                moved.append(f"{same[0]['formula']} {pid} → {low}")
        out.append({'name': d['name'], 'counts': T['counts'][pid], 'material_id': pid, 'energy': e})
    return out, miss, moved


def dissolve(ctx, e_cell, comp, ph, stress, v0, b0, scale=1.0):
    """녹이는 에너지 (eV/묶음) → (보정 전, 보정 뒤, 층). scale = 압력 몫을 큰 셀로 옮길 때의 비 (셀 부피에 반비례한다)."""
    r = S.e1_record(S.ok(e_cell, 'eV/cell', source='DFT'), dict(comp), ph, 1, stress_GPa=stress, V0_A3=v0, B0_GPa=b0, only_phases=[p['name'] for p in ph])
    if not S.is_ok(r['E1_raw']) or not S.is_ok(r['E1_corr']):
        return None
    raw = num(r['E1_raw']['value'], '녹이는 에너지'); cor = raw - scale * num(r['pressure_correction_eV_cell'], '압력 몫')
    return raw, cor, S.g2_tier(S.ok(cor, 'eV/cluster', source='DFT'), ctx['dec'])


def small(ctx, T, t, A, b0):
    """도펀트 하나 · 작은 셀 → {'잰_것' · '보류' · '어긋남' · '적어_둠' · 값 …}. 보류 = 순서에 넣지 않는 까닭."""
    g = t['tag'].upper(); hold, off, note, v = [], [], [], {}
    C, R = [f'{g}_C{i + 1}' for i in range(len(t['C']))], [f'{g}_R{i + 1}' for i in range(len(t['R']))]
    out = {'도펀트': t['key'], '보류': hold, '어긋남': off, '적어_둠': note, '값_eV': v}
    ko = {'missing': '없다', 'failed': '실패했다', 'flagged': '이완 뒤에 결함 자리가 바뀌었다', 'skipped': '돌지 않았다'}
    lost = [f'{j} 이 {ko[state(A, j)]}' for j in C + R if state(A, j) != 'ok']
    # R4 — 다른 배치. 단일점이 C 쪽의 가장 낮은 첫 SCF 보다 0.05 eV 넘게 낮으면 그 배치의 이완이 있어야 한다
    N = [f'{g}_N{i + 1}' for i in range(len(t['N']))]
    lost += [f'{j} 이 {ko[state(A, j)]}' for j in N if state(A, j) != 'ok']
    if lost:
        hold += lost
        return out
    ref = min(first(A, j) for j in C); arr = {j: relaxed(A, j) for j in C}; hit = []
    for n in N:
        x = n.replace('_N', '_X'); d = ref - single(A, n)
        if d <= Z.ARR_EV:
            if state(A, x) == 'ok':
                raise Stop(f'{x}: 규칙 R4 가 안 걸리는데 이완한 기록이 있다')
            continue
        hit.append(n)
        if state(A, x) != 'ok':
            hold.append(f'{x} 이 {ko[state(A, x)]} (R4 가 걸렸다)')
        else:
            arr[x] = relaxed(A, x)
    if hold:
        return out
    low = min(arr, key=lambda j: (arr[j], j)); v['배치'] = {j: e - arr[C[0]] for j, e in arr.items()}
    out['가장_낮은_배치'] = {'잡': low, '꼴': (t['N'][int(low.split('_X')[1]) - 1] if '_X' in low else t['C'][int(low.split('_C')[1]) - 1])['orbit']}
    if hit:
        note.append(f"R4 가 {len(hit)} 번 걸려 이완했다 — 가장 낮은 배치는 {'바뀐다' if '_X' in low else '그대로다'}")
    if '_X' in low and t['k_V'] != 1:
        hold.append('가장 낮은 배치가 바뀌고 빈자리가 둘이라 풀어낸 상태를 다시 골라야 한다 (R4)')
        return out
    # 떼어 내는 비용 = 풀어낸 상태 − 가장 낮은 배치
    far = [relaxed(A, R[j]) for j in (t['C'][int(low.split('_C')[1]) - 1]['R'] if '_C' in low else range(len(R)))]
    v['비용'] = min(far) - arr[low]
    if v['비용'] < -Z.ARR_EV:
        hold.append('풀어낸 상태가 가장 낮은 배치보다 낮다 — 가장 낮은 배치를 못 찾았다')
    # R3 — UMA 와 같은 배치 (첫째) 에서
    same = min((relaxed(A, R[j]), j) for j in t['C'][0]['R']); u = min(num(t['R'][j]['uma_dE'], 'UMA') for j in t['C'][0]['R'])
    v['비용_같은_배치'] = same[0] - arr[C[0]]; d = v['비용_같은_배치'] - u; v['비용_차'] = d
    if abs(d) > R3_COST or abs(v['비용_같은_배치']) >= SIGN_MIN and v['비용_같은_배치'] * u < 0:
        off.append('떼어 내는 비용')
    # 녹이는 에너지와 층
    ph, miss, moved = phases(T, t, A)
    hold += [f'기준상 {p} 을 못 쟀다' for p in miss] + ([] if b0 else ['B 가 없어 층을 못 정한다'])
    note += [f'기준상의 낮은 꼴이 바뀐다: {m}' for m in moved]
    if not miss and b0:
        v0 = abs(float(np.linalg.det(np.asarray(T['cells_A']['3'], float))))
        e = {j: dissolve(ctx, arr[j], t['comp'], ph, A[j]['result']['stress_GPa'], v0, b0) for j in {low, C[0]}}
        if any(x is None for x in e.values()):
            hold.append('녹이는 에너지를 못 냈다')
        else:
            v.update({'녹이는_에너지': e[low][1], '녹이는_에너지_차': e[C[0]][0] - num(t['uma']['3']['E1_raw'], 'UMA E1')}); out['층'] = e[low][2]
            if abs(v['녹이는_에너지_차']) > R3_E1:
                off.append('녹이는 에너지')
    return out


def large(ctx, T, t, s, A, B, b0, lower):
    """도펀트 하나 · 큰 셀 → 같은 꼴. s = 작은 셀의 줄 · lower = UMA 의 큰 셀에서 첫째 배치가 둘째보다 낮은 폭."""
    g = t['tag'].upper(); hold, off, note, v = [], [], [], {}
    out = {'도펀트': t['key'], '보류': hold, '어긋남': off, '적어_둠': note, '값_eV': v}
    J = {k: f'{g}_{k}' for k in ('GC', 'GR', 'BC', 'BR')}
    if s['보류']:
        hold.append('작은 셀에서 보류됐다'); return out
    bad = [j for j in J.values() if state(B, j) != 'ok']
    if bad:
        hold.append('못 잰 것: ' + ' · '.join(bad)); return out
    if '_X' in s['가장_낮은_배치']['잡']:
        hold.append('DFT 가 고른 배치가 큰 셀에서 센 배치가 아니다 (R4)'); return out
    c, r = (f'{g}_{k}{i + 1}' for k, i in zip('CR', t['big']['small']))
    if len(t['C']) > 1:          # 작은 셀에서 본 DFT 와 UMA 의 차를 큰 셀로 옮기면 앞의 배치가 이기나
        w = f'{g}_C2'; move = (relaxed(A, w) - relaxed(A, c)) - (num(t['C'][1]['uma_dE'], 'UMA') - num(t['C'][0]['uma_dE'], 'UMA')); v['둘째_배치_어림'] = lower + move
        if v['둘째_배치_어림'] < -Z.ARR_EV:
            hold.append('작은 셀의 어긋남을 옮기면 앞의 배치가 더 낮다 — 큰 셀에서 센 배치가 가장 낮은 것이 아닐 수 있다'); return out
    fine, gam = first(A, r) - first(A, c), single(B, J['GR']) - single(B, J['GC']); v['Γ_어긋남'] = gam - fine
    if abs(v['Γ_어긋남']) > Z.LEDGER['k_check_eV']:
        hold.append('Γ 한 점과 촘촘한 격자가 0.05 eV 넘게 다르다'); return out
    one = single(B, J['BR']) - single(B, J['BC']); share = (relaxed(A, r) - relaxed(A, c)) - fine
    v.update({'비용_단일점': one, '이완의_몫': share, '비용': one + share, '비용_차': one - num(t['big']['uma_cost_eV'], 'UMA')})
    if abs(v['비용_차']) > R3_COST or abs(one) >= SIGN_MIN and one * num(t['big']['uma_cost_eV'], 'UMA') < 0:
        off.append('떼어 내는 비용')
    if v['비용'] < -Z.ARR_EV:
        hold.append('풀어낸 상태가 가장 낮은 배치보다 낮다'); return out
    # 층 — 무도핑 큰 셀로 Γ 한 점의 몫을 지운다
    ph, miss, _ = phases(T, t, A)
    if state(B, 'HOST4') != 'ok' or miss or not b0:
        hold.append('무도핑 큰 셀이나 기준상이 없어 층을 못 정한다'); return out
    li2s = num(T['known_phases'][F.LI2S_ID], 'Li₂S'); n = T['host4']['symbols'].count('S'); vol = {k: abs(float(np.linalg.det(np.asarray(T['cells_A'][k], float)))) for k in '34'}
    cell = single(B, J['BC']) + (relaxed(A, c) - first(A, c)) + (n * li2s - single(B, 'HOST4'))
    e = dissolve(ctx, cell, t['comp4'], ph, A[c]['result']['stress_GPa'], vol['3'], b0, scale=vol['3'] / vol['4'])
    if e is None:
        hold.append('녹이는 에너지를 못 냈다'); return out
    v['녹이는_에너지'], out['층'] = e[1], e[2]
    if e[2] != s['층'] or t['uma']['3']['tier'] != t['uma']['4']['tier']:
        note.append('선에 걸린다 (셀을 키우면 층이 바뀐다)')
    return out


def saddle(C, j, base, other, bad, what):
    """안장점의 단일점 하나 → 떠나는 끝점에서 잰 높이 (eV) · 못 쓰면 None (까닭은 bad 에). other = 다른 끝점의 높이 (떠나는 끝점 = 0). 규칙 R2 의 셋을 다 본다."""
    if state(C, j) != 'ok':
        bad.append(f'{what}: 안장점을 못 쟀다'); return None
    r = C[j]['result']; h = single(C, j) - base
    if not (num(r['max_force_eV_A'], j) <= R2_MAX and num(r['force_l2_eV_A'], j) <= R2_L2):
        bad.append(f'{what}: 안장점에 힘이 크게 남았다 (R2)'); return None
    if not h > max(0.0, other):
        bad.append(f'{what}: 안장점이 끝점보다 높지 않다 (R2)'); return None
    return h


def barrier(T, Tc, A, C, s, g):
    """장벽 묶음 → {도펀트: {'확인_못_함' · '어긋남' · 값 …}}. 값은 두 셀의 먼 홉 (두 끝점의 가운데에서 잰 높이) 과 탈출 홉 (빈자리가 도펀트 곁을 떠나는 높이). 견줌 R1 은 부르는 쪽이 본다."""
    out, by = {}, {t['key']: t for t in T['targets']}
    for q in Tc['targets']:
        k, x, t = q['key'], q['tag'].upper(), by[q['key']]; bad, off, v = [], [], {}
        out[k] = {'확인_못_함': bad, '어긋남': off, '값_eV': v}
        # 먼 홉 — 두 끝점은 DFT 로 이완했다
        u, e0 = q['SF']['uma'], relaxed(A, q['R'])
        if state(C, f'{x}_F') != 'ok':
            bad.append('먼 홉: 끝점을 못 쟀다'); far = None
        else:
            d = relaxed(C, f'{x}_F') - e0; h = saddle(C, f'{x}_SF', e0, d, bad, '먼 홉'); far = None if h is None else h - d / 2
        if far is not None:
            v['먼_홉'] = {3: far, 4: far + num(q['uma4']['KRA_eV'], 'UMA') - num(u['KRA_eV'], 'UMA')}; v['먼_홉_차'] = far - num(u['KRA_eV'], 'UMA')
            if abs(v['먼_홉_차']) > R3_BAR:
                off.append('먼 홉')
        # 탈출 홉 — 배치마다 (작은 셀 = DFT 가 낮다고 한 배치 · 큰 셀 = 거기서 센 첫째 배치). 다른 끝점은 이완하지 않았으므로 UMA 의 차로 견준다
        trap4 = num(t['big']['uma_cost_eV'], 'UMA') + num(q['uma4']['KRA_eV'], 'UMA'); free = q['uma4']['escape_eV'] is None or num(q['uma4']['escape_eV'], 'UMA') < trap4 - FREE
        out[k]['탈출_항이_열쇠를_정하나'] = not free; esc, why = {}, []
        for a in sorted({int(c.split('_C')[1]) - 1 for c in q['C']}):
            js = [j for j, e in enumerate(q['E']) if e['arr'] == a]; base = relaxed(A, f'{x}_C{a + 1}'); miss = []
            hs = [saddle(C, f'{x}_SE{j + 1}', base, num(q['E'][j]['uma']['end_eV'], 'UMA'), miss, '탈출 홉') for j in js]
            why += [m for m in miss if m not in why]
            esc[a] = 'none' if not js else None if miss else min(hs)
            if js and not miss:
                w = esc[a] - min(num(q['E'][j]['uma']['escape_eV'], 'UMA') for j in js); v.setdefault('탈출_홉_차', {})[a + 1] = w
                if abs(w) > R3_BAR and '탈출 홉' not in off:
                    off.append('탈출 홉')
        low = int(q['low'].split('_C')[1]) - 1 if '_C' in q['low'] else None
        u3 = min((num(e['uma']['escape_eV'], 'UMA') for e in q['E'] if e['arr'] == 0), default=None)
        v['탈출_홉'] = {3: None if low is None else esc[low], 4: 'none' if q['uma4']['escape_eV'] is None else None if not isinstance(esc[0], float) or u3 is None else esc[0] + num(q['uma4']['escape_eV'], 'UMA') - u3}
        if low is None:
            why.append('탈출 홉: ' + q['note'])
        bad += [w + (' — 열쇠를 정하지 않는 항이다' if free else '') for w in why]
        out[k]['걸린_수'] = (far is None) + (bool(why) and not free)
        out[k]['홉_수'] = {n: S.hop_line(x_, 300.0) for n, x_ in (('먼 홉', far), ('탈출 홉', v['탈출_홉'][3])) if isinstance(x_, float)}
    return out


def ways(cost, bar, n):
    """세는 법 셋의 DFT 값 (n = 3 작은 셀 · 4 큰 셀) → {세는 법: {도펀트: eV}}. 확인 못 한 항이 드는 값은 넣지 않는다."""
    out = {w: {} for w in WAYS}
    for k, c in cost.items():
        out[WAYS[1]][k] = c
        b = bar.get(k)
        if not b or '먼_홉' not in b['값_eV']:
            continue
        far, esc = b['값_eV']['먼_홉'][n], b['값_eV']['탈출_홉'][n]
        out[WAYS[2]][k] = c / 2 + far
        if isinstance(esc, float) or esc == 'none' or not b['탈출_항이_열쇠를_정하나']:
            out[WAYS[0]][k] = max(c + far, esc) if isinstance(esc, float) else c + far
    return out


def cross(rows):
    """큰 셀 · 도펀트 짝마다 Γ 의 어긋남의 차가 0.05 eV 를 넘는 짝 — 그 짝은 큰 셀에서 말하지 않는다."""
    g = {k: r['값_eV']['Γ_어긋남'] for k, r in rows.items() if not r['보류']}
    return {tuple(sorted(p)) for p in itertools.combinations(g, 2) if abs(g[p[0]] - g[p[1]]) > Z.LEDGER['k_check_eV']}


def pairs(uma, rows, val, block=()):
    """짝 열다섯 → {'a–b': 갈래}. a = UMA 에서 앞 (작은 쪽). val = {도펀트: DFT 값}. 갈래 = 같은 쪽 · 비김 · 뒤집힘 · 보류 · 층에서 빠짐 — UMA 에서 비긴 짝은 앞에 'UMA 비김 · ' 을 붙인다."""
    out = {}
    for p in itertools.combinations(Z.KEYS, 2):
        a, b = sorted(p, key=lambda k: (uma[k], k)); tied = uma[b] - uma[a] <= TIE
        if any(rows[k]['보류'] or k not in val for k in p) or tuple(sorted(p)) in block:
            w = '보류'
        elif any(rows[k].get('층') == 3 for k in p):
            w = '층에서 빠짐'
        else:
            d = val[b] - val[a]; w = '비김' if abs(d) <= TIE else ('갈림' if tied else '같은 쪽' if d > 0 else '뒤집힘')
        out[f'{a}–{b}'] = ('UMA 비김 · ' if tied else '') + w
    return out


def apart(val, keys=None):
    """0.05 eV 넘게 갈린 짝 → {(앞, 뒤)}. keys = 이 도펀트만 (빈 목록이면 하나도 없다)."""
    return {(a, b) for a, b in itertools.permutations(val if keys is None else keys, 2) if val[b] - val[a] > TIE}


def judge(ctx, T, A, uma, B=None, bar=None):
    """기록 → 판독. A · B = {잡: 기록}. B 가 없으면 큰 셀은 '아직' 이다. bar = (장벽의 대상 · {잡: 기록}) — A · B 를 다 읽은 뒤에만."""
    if [t['key'] for t in T['targets']] != list(Z.KEYS):
        raise Stop('대상이 비준한 여섯과 다르다')
    for name, done in (('A', A), ('B', B)):
        if done is not None and set(done) != {j['job'] for j in Z.jobs_of(T, name)}:
            raise Stop(f'묶음 {name} 의 잡 이름이 대상 파일의 것과 다르다')
    b0, why = bulk(T, A)
    s = {t['key']: small(ctx, T, t, A, b0) for t in T['targets']}
    g = {t['key']: large(ctx, T, t, s[t['key']], A, B, b0, uma['낮아진'].get(t['key'], 0.0)) for t in T['targets']} if B is not None else None
    cost = {3: {k: r['값_eV']['비용'] for k, r in s.items() if not r['보류']}, 4: {k: r['값_eV']['비용'] for k, r in (g or {}).items() if not r['보류']}}
    block = cross(g) if g else set()
    order = {'작은 셀': pairs(uma['값'][3, '떼어 내는 비용만'], s, cost[3])}
    if g:
        order['큰 셀'] = pairs(uma['값'][4, '떼어 내는 비용만'], g, cost[4], block)
    # 끝까지 남는 말 — UMA 의 두 셀 · 세는 법 셋과 DFT 의 두 셀에서 다 같은 쪽으로 갈린 짝
    stay = None
    if g:
        in3, in4 = ([k for k in Z.KEYS if not x[k]['보류'] and x[k].get('층') != 3] for x in (s, g))
        stay = apart(cost[3], in3) & {p for p in apart(cost[4], in4) if tuple(sorted(p)) not in block}
        for v in uma['값'].values():
            stay &= apart(v)
    held = [k for k in Z.KEYS if s[k]['보류']]
    # 장벽 — 규칙 R1 을 지나야 쓴다. 세는 법 셋을 두 셀에서 다시 세고, 끝까지 남는 말은 셋에서 다 성립하는 것만
    W, dopant, r1 = None, None, None
    if bar is not None:
        Tc, C = bar
        if g is None:
            raise Stop('장벽은 A · B 를 다 읽은 뒤에 읽는다')
        if set(C) != {j['job'] for j in Z.jobs_of(Tc, 'C')} or Tc['held'] != held or {q['key']: q['low'] for q in Tc['targets']} != {k: s[k]['가장_낮은_배치']['잡'] for k in Z.KEYS if k not in held}:
            raise Stop('장벽 묶음이 이 판독에서 나온 대상을 돈 것이 아니다')
        r1 = Z.r1(Tc, C)
        if r1 is None:
            dopant = barrier(T, Tc, A, C, s, g); W = {n: ways(cost[n], dopant, n) for n in (3, 4)}
            for i, w in enumerate(WAYS):
                order_ = {'작은 셀': pairs(uma['값'][3, w], s, W[3][w]), '큰 셀': pairs(uma['값'][4, w], g, W[4][w], block)}
                if i != 1:
                    order[w] = order_
                stay &= apart(W[3][w]) & apart(W[4][w])          # 보류 · 층 3 · Γ 에서 막힌 짝은 위에서 이미 빠졌다
    ok3 = lambda k: '확인' if not s[k]['보류'] and not s[k]['어긋남'] and s[k].get('층') != 3 and (g is None or not g[k]['보류'] and not g[k]['어긋남']) else '확인 못 함' if s[k]['보류'] else '큰 셀에서 못 잼' if g and g[k]['보류'] else '층 3' if s[k].get('층') == 3 else '어긋남'      # noqa: E731

    def word(k):
        """도펀트마다의 말 (규칙 R5). 장벽 묶음을 읽었으면 '확인' 은 장벽까지 재고 맞아야 한다."""
        w, b = ok3(k), (dopant or {}).get(k)
        return w if bar is None or w != '확인' else '어긋남' if b and b['어긋남'] else '장벽을 못 잼' if not b or b['걸린_수'] else w
    first4 = lambda v: all(v[k] - v['Zn_8c'] > TIE for k in v if k != 'Zn_8c')      # noqa: E731
    zn = bool(g) and not g['Zn_8c']['보류'] and s['Zn_8c'].get('층') != 3 and all(first4(uma['값'][4, w]) for w in WAYS) and first4({k: cost[4][k] for k in cost[4] if s[k].get('층') != 3})
    if zn and bar is not None:          # 장벽까지 — 자격이 남은 도펀트가 하나라도 값이 없으면 맨 앞이라고 못 쓴다
        left = [k for k in in4 if s[k].get('층') != 3]
        zn = W is not None and all(set(left) <= set(W[4][w]) and first4({k: W[4][w][k] for k in left}) for w in WAYS)
    n2 = sum(b['걸린_수'] for b in (dopant or {}).values())
    return {'schema': SCHEMA, 'manifest_sha256': T['manifest_sha256'], 'B_GPa': b0, 'B_까닭': why, '작은_셀': s, '큰_셀': g, '도펀트': {k: word(k) for k in Z.KEYS}, '짝 (떼어 내는 비용만)': {c: order[c] for c in ('작은 셀', '큰 셀') if c in order}, '짝_장벽': {w: order[w] for w in WAYS if w in order},
            '큰_셀에서_말하지_않는_짝 (Γ)': sorted('–'.join(p) for p in block), '끝까지_남는_짝': None if stay is None else sorted(f'{a} < {b}' for a, b in stay),
            "Zn 이 맨 앞 (규칙 ㅁ)": zn, '보류': held, '멈추고_묻는다': len(held) > HOLD_MAX or bool(r1) or n2 >= R2_STOP,
            '장벽': '아직 — 세는 법 셋 가운데 장벽이 드는 둘은 장벽 묶음 뒤에 센다' if bar is None else {'견줌 (R1)': r1 or '지났다', '도펀트': dopant, '열쇠를_정하는_항에서_걸린_수': n2,
                                                                                            '세는_법': None if W is None else {{3: '작은 셀', 4: '큰 셀'}[n]: W[n] for n in W}}}


# ---------------------------------------------------------------- 화면
def size(x):
    a = abs(x)
    return '0.02 안' if a <= .02 else '0.05 안' if a <= .05 else '0.05–0.10' if a <= .10 else '0.10–0.15' if a <= .15 else '0.15 넘음'


def say(r):
    """값 없이 — 갈래만."""
    el, L = (lambda k: k.split('_')[0]), []
    for k in Z.KEYS:
        s, g = r['작은_셀'][k], (r['큰_셀'] or {}).get(k); v = s['값_eV']
        L.append(f"  {el(k):2s} {r['도펀트'][k]}" + (f" — {'; '.join(s['보류'])}" if s['보류'] else f" · 배치 {s['가장_낮은_배치']['꼴'].split('|')[-1]} · 층 {s.get('층')} · UMA 와의 차: 비용 {size(v['비용_차'])} · 녹이는 에너지 {size(v['녹이는_에너지_차'])}"))
        if g and not s['보류']:
            L.append('     큰 셀: ' + ('; '.join(g['보류']) if g['보류'] else f"층 {g['층']} · UMA 와의 차 {size(g['값_eV']['비용_차'])} · Γ 어긋남 {size(g['값_eV']['Γ_어긋남'])}"))
        L += [f'     {n}' for n in s['적어_둠'] + (g['적어_둠'] if g else [])]
        b = (r['장벽'].get('도펀트') or {}).get(k) if isinstance(r['장벽'], dict) else None
        if b:
            u, d = b['값_eV'], []
            if '먼_홉_차' in u:
                d.append(f"먼 홉 {size(u['먼_홉_차'])}")
            if u.get('탈출_홉_차'):
                d.append(f"탈출 홉 {size(max(u['탈출_홉_차'].values(), key=abs))}")
            L.append('     장벽: ' + ('UMA 와의 차 ' + ' · '.join(d) if d else '못 쟀다') + (' · 어긋남 ' + ' · '.join(b['어긋남']) if b['어긋남'] else ''))
            L += [f'       확인 못 함 — {w}' for w in b['확인_못_함']]
    for way in ('짝 (떼어 내는 비용만)', *(w for w in WAYS if w in r.get('짝_장벽', {}))):
        for cell, p in (r[way] if way in r else r['짝_장벽'][way]).items():
            c = {}
            for w in p.values():
                c[w] = c.get(w, 0) + 1
            L.append(f"  {cell} · {'' if way in r else way + ' · '}짝 {len(p)}: " + ' · '.join(f'{w} {n}' for w, n in sorted(c.items())))
            L += [f'     뒤집힘: {q}' for q, w in p.items() if w.endswith('뒤집힘')]
    L.append('  끝까지 남는 말: ' + ('큰 셀이 아직이다' if r['끝까지_남는_짝'] is None else ' · '.join(r['끝까지_남는_짝']) or '없다') + ('' if isinstance(r['장벽'], dict) and r['장벽']['도펀트'] is not None else ' (장벽 전)'))
    L.append(f"  'Zn 이 맨 앞': {'쓸 수 있다' if r['Zn 이 맨 앞 (규칙 ㅁ)'] else '못 쓴다'}" + (' · ⛔ 보류가 둘을 넘는다 — 멈추고 묻는다' if len(r['보류']) > HOLD_MAX else ''))
    if isinstance(r['장벽'], dict) and r['멈추고_묻는다'] and len(r['보류']) <= HOLD_MAX:
        L.append('  ⛔ ' + (f"견줌 R1 을 못 지났다 ({r['장벽']['견줌 (R1)']})" if r['장벽']['도펀트'] is None else f"열쇠를 정하는 항이 {r['장벽']['열쇠를_정하는_항에서_걸린_수']} 개 걸렸다 (R2)") + ' — 멈추고 묻는다')
    return L


# ---------------------------------------------------------------- 명령줄
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--selftest', action='store_true')
    for x in ('--expect-seal', '--a', '--b', '--c', '--out'):
        ap.add_argument(x)
    a = ap.parse_args(argv)
    if a.selftest:
        return _selftest()
    try:
        if not (a.expect_seal and a.a and a.out):
            raise Stop('--expect-seal · --a · --out 이 있어야 한다')
        if os.path.exists(a.out):
            raise Stop(f'{a.out} 이 이미 있다 — 덮어쓰지 않는다')
        ctx = D.load_context(a.expect_seal); T, A = load(ctx, a.a, 'A'); B = None
        if a.b:
            T2, B = load(ctx, a.b, 'B')
            if F.canon_sha(T2) != F.canon_sha(T):
                raise Stop('두 묶음의 대상 파일이 다르다')
        bar = None
        if a.c:
            if B is None:
                raise Stop('--c 는 --b 와 함께 준다 (장벽은 A · B 를 다 읽은 뒤에 읽는다)')
            bar = load(ctx, a.c, 'C')
        r = judge(ctx, T, A, uma_values(), B, bar)
        print('\n'.join(say(r)))
        with open(a.out, 'w', encoding='utf-8') as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1); fh.write('\n')
        return 0
    except (Stop, ValueError, KeyError) as e:
        print(f'⛔ {Z.mask(str(e))}', file=sys.stderr)
        return 1


# ---------------------------------------------------------------- 시험 (수는 모두 만든 것이다)
TOY = {'Zn_8c': (.10, .18), 'Al_8c': (.39, .52), 'Ga_8c': (.38, .46), 'Mg_8c': (.13, .21), 'Cl_4a': (.45, .55), 'Br_4a': (.30, .36)}      # 떼어 내는 비용 (작은 셀 · 큰 셀)
HOP, E1, RELAX = .30, .50, -.40          # 먼 홉 · 녹이는 에너지 · 이완으로 내려가는 양


def _toy(T):
    """대상 파일의 구조는 그대로 두고 견줄 값만 만든 수로 바꾼다 → (대상, UMA 의 값)."""
    T = json.loads(json.dumps(T))
    for t in T['targets']:
        a, b = TOY[t['key']]
        for i, c in enumerate(t['C']):
            c['uma_dE'] = -.03 * i
        for i, r in enumerate(t['R']):
            r['uma_dE'] = a + .05 * i
        for i, n in enumerate(t['N']):
            n['uma_dE'] = .08 + .01 * i
        t['big']['uma_cost_eV'] = b
        t['uma'] = {n: {'E1_raw': E1, 'E1_corr': E1, 'tier': 2} for n in '34'}
    val = {(n, w): {k: v[i] * (.5 if w == WAYS[2] else 1) + (0 if w == WAYS[1] else HOP) for k, v in TOY.items()} for i, n in enumerate((3, 4)) for w in WAYS}
    return T, {'값': val, '낮아진': {t['key']: .04 for t in T['targets'] if t['changed']}}


def _fake(T, move=(), state_=(), stress=None):
    """UMA 의 차가 그대로 나오는 가짜 DFT 기록 둘 → (A, B). move = {잡: 더할 값} (첫 SCF 를 따로 옮기려면 '잡·첫') · state_ = {잡: 상태} · stress = {잡: 등방 압력 GPa}."""
    mv, st, pr = dict(move), dict(state_), dict(stress or {})
    A, B, e0, kerr = {}, {}, num(T['known_phases'][F.LI2S_ID], 'x'), 1.5
    sp = lambda j, e: {'state': st.get(j, 'ok'), 'result': {'energy_eV': e + mv.get(j, 0.)}}      # noqa: E731

    def rx(j, e):
        p = pr.get(j, 0.)
        return {'state': st.get(j, 'ok'), 'result': {'energy': S.ok(e + RELAX + mv.get(j, 0.), 'eV/cell', source='시험'), 'first_scf_eV': e + mv.get(j + '·첫', 0.), 'stress_GPa': (-p * np.eye(3)).tolist()}}
    for i, t in enumerate(T['targets']):
        g, b = t['tag'].upper(), -15000. - 100 * i
        for w in 'CR':
            for j, q in enumerate(t[w]):
                A[f'{g}_{w}{j + 1}'] = rx(f'{g}_{w}{j + 1}', b + q['uma_dE'])
        ref = min(A[f'{g}_C{j + 1}']['result']['first_scf_eV'] for j in range(len(t['C'])))
        for j, q in enumerate(t['N']):
            n, x = f'{g}_N{j + 1}', f'{g}_X{j + 1}'; A[n] = sp(n, b + q['uma_dE'])
            A[x] = rx(x, b + q['uma_dE']) if ref - A[n]['result']['energy_eV'] > .05 else {'state': st.get(x, 'skipped'), 'result': {}, 'flags': ['not_needed']}
        win = next(d for d in t['win'] if d['material_id'] != F.LI2S_ID); li = next(d for d in t['win'] if d['material_id'] == F.LI2S_ID)
        ex = (b + RELAX - E1 - li['alpha'] * e0) / win['alpha']; form = next(p['formula'] for p in T['phases'] if p['id'] == win['material_id'])
        for p in T['phases']:
            if p['formula'] == form:
                A[vc(p['id'])] = {'state': st.get(vc(p['id']), 'ok'), 'result': {'energy_eV_fu': ex + (0. if p['id'] == win['material_id'] else .02) + mv.get(vc(p['id']), 0.)}}
        c, r = t['big']['small']; extra = t['comp4']['S'] - t['comp']['S']          # 큰 셀이 더 가진 Li₂S 의 수
        big = E1 + (li['alpha'] + extra) * e0 + win['alpha'] * ex + kerr - RELAX
        for j, e in (('GC', b + 5 + t['C'][c]['uma_dE']), ('GR', b + 5 + t['R'][r]['uma_dE']), ('BC', big), ('BR', big + t['big']['uma_cost_eV'])):
            B[f'{g}_{j}'] = sp(f'{g}_{j}', e)
    B['HOST4'] = sp('HOST4', T['host4']['symbols'].count('S') * e0 + kerr)
    for i, f in enumerate(T['eos']['fractions']):
        A[f'B0_{i + 1}'] = sp(f'B0_{i + 1}', -500. + 40. / S.EV_A3_TO_GPA * T['eos']['V_ref_A3'] / 2 * (f - 1.) ** 2)
    return A, B


LEAVE = {'Zn_8c': (.36, .40), 'Al_8c': (.40, .44), 'Ga_8c': (.41, .45), 'Mg_8c': (.20, .22), 'Cl_4a': (.50, .53), 'Br_4a': (.55, .60)}      # 탈출 홉 (작은 셀 · 큰 셀) — 열쇠를 정하는 것은 Zn 과 Br 뿐이다 (비용 + 먼 홉에서 0.20 안)


def _toy_c(T, held=(), low=None, end=None):
    """만든 수로 지은 장벽의 대상 — 바뀐 셋은 작은 셀에서 앞의 배치 (둘째) 가 낮다. Zn 의 앞의 배치에는 탈출 홉이 없다 (빈자리가 도펀트에서 떨어져 있다)."""
    out = []
    for t in T['targets']:
        k, g = t['key'], t['tag'].upper(); a, b = LEAVE[k]
        if k in held:
            continue
        E = [{'arr': i, 'uma': {'escape_eV': a + .01 * i, 'KRA_eV': 0., 'end_eV': (end or {}).get(k, .05)}} for i in range(len(t['C'])) if not (k == 'Zn_8c' and i == 1)]
        if k == 'Al_8c':
            E.append({'arr': 1, 'uma': {'escape_eV': a + .04, 'KRA_eV': 0., 'end_eV': .05}})          # 0.05 eV 안의 둘째 홉
        out.append({'tag': t['tag'], 'key': k, 'low': (low or {}).get(k, f"{g}_C{len(t['C'])}"), 'C': [f'{g}_C{i + 1}' for i in range(len(t['C']))], 'R': f'{g}_R1', 'E': E, 'note': '다른 배치' if '_X' in (low or {}).get(k, '') else None,
                    'SF': {'uma': {'escape_eV': HOP, 'KRA_eV': HOP, 'end_eV': .02}}, 'uma4': {'KRA_eV': HOP + .01, 'escape_eV': b}})
    return {'cal': [{'name': n, 'E_near_eV': -100., 'escape_eV': .4} for n in Z.CAL], 'held': list(held), 'targets': out}


def _fake_c(Tc, A, move=(), state_=(), force=None):
    """UMA 의 장벽이 그대로 나오는 가짜 DFT 기록 → {잡: 기록}. force = {잡: (최대 · 길이)}."""
    mv, st, fo, C = dict(move), dict(state_), dict(force or {}), {}

    def sp(j, e):
        f = fo.get(j, (.1, .2)); C[j] = {'state': st.get(j, 'ok'), 'result': {'energy_eV': e + mv.get(j, 0.), 'max_force_eV_A': f[0], 'force_l2_eV_A': f[1]}}
    for c in Tc['cal']:
        sp('CAL_' + c['name'].upper(), c['E_near_eV'] + c['escape_eV'])
    for q in Tc['targets']:
        x, u, e0 = q['tag'].upper(), q['SF']['uma'], relaxed(A, q['R'])
        C[f'{x}_F'] = {'state': st.get(f'{x}_F', 'ok'), 'result': {'energy': S.ok(e0 + u['end_eV'] + mv.get(f'{x}_F', 0.), 'eV/cell', source='시험')}}
        sp(f'{x}_SF', e0 + u['end_eV'] / 2 + u['KRA_eV'])
        for j, e in enumerate(q['E']):
            sp(f'{x}_SE{j + 1}', relaxed(A, f"{x}_C{e['arr'] + 1}") + e['uma']['escape_eV'])
    return C


def _selftest():
    ok = []

    def chk(c, what):
        ok.append(bool(c)); print(f"  {'✓' if c else '✗'} {what}")

    def stops(fn, needle):
        try:
            fn()
        except Stop as e:
            return needle in str(e)
        return False
    seal = '0ddb3b2d082617f65425d173951ce8c6ef6261108b0e1bf46ed8776ebd260dfe'; ctx = D.load_context(seal)
    T0 = Z.load_targets(ctx, os.path.join(S.ROOT, 'db/properties/li2s_cathode_doping_stage2_targets_2026_12_30.json')); T, U = _toy(T0); led = Z.LEDGER

    def run(move=(), state_=(), stress=None, b=True, u=None, T_=None):
        A, B = _fake(T_ or T, move, state_, stress)
        return judge(ctx, T_ or T, A, u or U, B if b else None)
    near = lambda x, y, t=1e-6: abs(x - y) < t      # noqa: E731
    low = {t['key']: .03 * t['changed'] for t in T['targets']}          # 바뀐 셋은 작은 셀에서 앞의 배치 (둘째) 가 0.03 eV 낮게 지었다
    r = run(); s, g = r['작은_셀'], r['큰_셀']
    chk(set(r['도펀트'].values()) == {'확인'} and all(near(s[k]['값_eV']['비용'], TOY[k][0] + low[k]) and near(g[k]['값_eV']['비용'], TOY[k][1]) for k in Z.KEYS) and all(near(s[k]['값_eV']['녹이는_에너지'], E1 - low[k]) and near(g[k]['값_eV']['녹이는_에너지'], E1) and s[k]['층'] == g[k]['층'] == 2 for k in Z.KEYS),
        '① 바탕 — UMA 와 같은 DFT 면 여섯이 다 확인이고, 비용 · 녹이는 에너지가 두 셀에서 넣은 값 그대로 나온다 (Γ 한 점의 몫은 무도핑 셀로 지워진다)')
    want = {f'Zn_8c < {k}' for k in ('Al_8c', 'Ga_8c', 'Br_4a', 'Cl_4a')} | {f'Mg_8c < {k}' for k in ('Al_8c', 'Ga_8c', 'Br_4a', 'Cl_4a')} | {f'Br_4a < {k}' for k in ('Cl_4a',)}
    chk(set(r['끝까지_남는_짝']) == want and not r['Zn 이 맨 앞 (규칙 ㅁ)'] and not r['멈추고_묻는다'], '① 끝까지 남는 짝 = 두 셀 · 세는 법 셋에서 다 0.05 eV 넘게 갈린 짝 · Zn 과 Mg 가 비기면 맨 앞이라고 못 쓴다')
    c = r['짝 (떼어 내는 비용만)']['큰 셀']; chk(len(c) == 15 and c['Zn_8c–Mg_8c'] == 'UMA 비김 · 비김' and c['Zn_8c–Al_8c'] == '같은 쪽', '② 짝 열다섯 · UMA 에서 비긴 짝은 따로 적는다')
    r = run({'T1_R1': .36, 'T1_BR': .40}); chk(r['짝 (떼어 내는 비용만)']['큰 셀']['Zn_8c–Al_8c'] == '뒤집힘' and r['짝 (떼어 내는 비용만)']['작은 셀']['Zn_8c–Br_4a'] == '뒤집힘' and 'Zn_8c < Al_8c' not in r['끝까지_남는_짝']
        and r['도펀트']['Zn_8c'] == '어긋남' and not r['작은_셀']['Zn_8c']['보류'], '② UMA 와 어긋난 도펀트도 값이 성하면 뒤집힘의 증거로 센다 (빼지 않는다)')
    r = run({'T1_R1': .25, 'T1_BR': .0}); chk(r['짝 (떼어 내는 비용만)']['작은 셀']['Zn_8c–Ga_8c'] == '비김', '② 차가 0.05 eV 안이면 비김')
    u = json.loads(json.dumps({'낮아진': U['낮아진']})); u['값'] = {q: dict(v, Mg_8c=v['Mg_8c'] + .2) for q, v in U['값'].items()}; T2, _ = _toy(T0); m = T2['targets'][3]; m['R'][0]['uma_dE'] += .2; m['big']['uma_cost_eV'] += .2
    chk(run(u=u, T_=T2)['Zn 이 맨 앞 (규칙 ㅁ)'] and not run(u=u, T_=T2, move={'T4_BR': -.2})['Zn 이 맨 앞 (규칙 ㅁ)'] and not run(u=u, T_=T2, b=False)['Zn 이 맨 앞 (규칙 ㅁ)'] and not run({'T4_BR': .1})['Zn 이 맨 앞 (규칙 ㅁ)'], "③ 'Zn 이 맨 앞' — UMA 의 큰 셀 셋과 DFT 의 큰 셀에서 다 갈려야 쓴다 · 큰 셀이 없으면 못 쓴다")
    for j, w in (('T1_C1', 'missing'), ('T1_C2', 'failed'), ('T1_R1', 'flagged'), ('T1_N1', 'failed'), ('B0_3', 'failed'), (vc('mp-10695'), 'failed')):
        x = run(state_={j: w}); chk(x['작은_셀']['Zn_8c']['보류'] and x['도펀트']['Zn_8c'] == '확인 못 함' and all('Zn' not in p for p in x['끝까지_남는_짝']) and x['짝 (떼어 내는 비용만)']['작은 셀']['Zn_8c–Al_8c'] == '보류', f'④ ⛔음성: {j} 이 {w} 이면 그 도펀트는 보류 — 순서에 안 들어간다')
    x = run(state_={vc('mp-22905'): 'failed'}); chk(x['작은_셀']['Cl_4a']['보류'] and not x['작은_셀']['Br_4a']['보류'], '④ ⛔음성: 같은 화학식의 다른 꼴을 못 재도 보류 (그 도펀트만)')
    x = run({vc('mp-22905'): -.05}); chk(near(x['작은_셀']['Cl_4a']['값_eV']['녹이는_에너지'], E1 + .03) and any('바뀐다' in n for n in x['작은_셀']['Cl_4a']['적어_둠']), '④ 기준상은 DFT 로 낮은 꼴을 쓰고, 바뀌면 적는다')
    x = run({'T4_N1': -.15, 'T4_X1': -.15}); v = x['작은_셀']['Mg_8c']; chk(near(v['값_eV']['비용'], TOY['Mg_8c'][0] + .07) and '_X' in v['가장_낮은_배치']['잡'] and not v['보류'] and x['큰_셀']['Mg_8c']['보류'] and near(v['값_eV']['녹이는_에너지'], E1 - .07) and near(v['값_eV']['비용_차'], 0),
        '⑤ R4 — 빈자리가 하나면 새 배치로 비용과 녹이는 에너지를 다시 내고, 큰 셀은 말하지 않는다 (UMA 와의 견줌은 같은 배치끼리)')
    x = run({'T4_N1': -.15, 'T4_X1': .10}); chk('_C' in x['작은_셀']['Mg_8c']['가장_낮은_배치']['잡'] and near(x['작은_셀']['Mg_8c']['값_eV']['비용'], TOY['Mg_8c'][0]) and not x['큰_셀']['Mg_8c']['보류'], '⑤ 이완하고 나서 더 높으면 배치는 그대로다')
    x = run({'T2_N1': -.20, 'T2_X1': -.20}); chk(any('빈자리가 둘' in h for h in x['작은_셀']['Al_8c']['보류']), '⑤ ⛔음성: 빈자리가 둘인 도펀트의 배치가 바뀌면 보류')
    x = run({'T1_N1': -.15}); chk(not x['작은_셀']['Zn_8c']['보류'] and not x['작은_셀']['Zn_8c']['적어_둠'], '⑤ R4 는 두 배치 가운데 낮은 쪽의 단일점과 견준다 (앞의 배치보다 0.04 eV 낮은 것은 안 걸린다)')
    A, B = _fake(T, {'T4_N1': -.15}); A['T4_X1'] = {'state': 'failed', 'result': {}}; chk(judge(ctx, T, A, U, B)['작은_셀']['Mg_8c']['보류'], '⑤ ⛔음성: R4 가 걸렸는데 이완이 없으면 보류')
    A, B = _fake(T); A['T4_X1'] = dict(A['T4_C1']); chk(stops(lambda: judge(ctx, T, A, U, B), 'R4 가 안 걸리는데'), '⑤ ⛔음성: R4 가 안 걸렸는데 이완한 기록이 있으면 멈춘다')
    x = run({'T2_R2': -.10}); chk(near(x['작은_셀']['Al_8c']['값_eV']['비용'], .39 - .05 + .03) and near(x['작은_셀']['Al_8c']['값_eV']['비용_같은_배치'], .39), '⑥ 풀어낸 상태가 둘이면 낮은 쪽 · UMA 와는 같은 배치의 것끼리')
    x = run({'T6_R1': -.40, 'T6_BR': -.5}); chk(any('풀어낸 상태가' in h for h in x['작은_셀']['Br_4a']['보류']), '⑥ ⛔음성: 풀어낸 상태가 0.05 eV 넘게 더 낮으면 보류')
    x = run({'T6_BR': -.45}); chk(not x['작은_셀']['Br_4a']['보류'] and x['큰_셀']['Br_4a']['보류'] and all('Br' not in p for p in x['끝까지_남는_짝']), '⑥ ⛔음성: 큰 셀에서만 그러면 큰 셀에서 보류')
    x = run({'T1_R1': .11}); y = run({'T1_R1': .09}); chk(x['작은_셀']['Zn_8c']['어긋남'] == ['떼어 내는 비용'] and not y['작은_셀']['Zn_8c']['어긋남'] and x['도펀트']['Zn_8c'] == '어긋남' and near(x['작은_셀']['Zn_8c']['값_eV']['비용_차'], .11), '⑦ R3 — 비용이 0.10 eV 넘게 다르면 어긋남 (작은 셀에서만 그래도)')
    x = run({'T1_R1': -.14 + .02}); chk(x['작은_셀']['Zn_8c']['어긋남'] == ['떼어 내는 비용'], '⑦ R3 — 0.10 을 넘으면 부호와 상관없이 어긋남')
    T3, U3 = _toy(T0); T3['targets'][0]['R'][0]['uma_dE'] = .03; x = judge(ctx, T3, _fake(T3, {'T1_R1': -.09})[0], U3); chk(near(x['작은_셀']['Zn_8c']['값_eV']['비용'], -.03 + 0, .05) and x['작은_셀']['Zn_8c']['어긋남'] == ['떼어 내는 비용'], '⑦ R3 — 차가 0.10 안이어도 부호가 바뀌면 어긋남 (|DFT| ≥ 0.05)')
    x = run({'T1_BR': .11}); chk(x['큰_셀']['Zn_8c']['어긋남'] == ['떼어 내는 비용'] and x['도펀트']['Zn_8c'] == '어긋남', '⑦ R3 — 큰 셀은 같은 좌표의 단일점끼리 견준다')
    x = run({vc('mp-10695'): -.16}); chk(x['작은_셀']['Zn_8c']['어긋남'] == ['녹이는 에너지'], '⑦ R3 — 녹이는 에너지가 0.15 eV 넘게 다르면 어긋남')
    x = run({vc('mp-10695'): -.60}); chk(x['작은_셀']['Zn_8c']['층'] == 3 and x['짝 (떼어 내는 비용만)']['작은 셀']['Zn_8c–Al_8c'] == '층에서 빠짐' and all('Zn' not in p for p in x['끝까지_남는_짝']), '⑧ R7 — DFT 의 층이 3 이면 순서에서 뺀다')
    x = run({vc(d['material_id']): -.60 for t in T['targets'] for d in t['win'] if d['material_id'] != F.LI2S_ID}); chk(all(x['작은_셀'][k]['층'] == 3 for k in Z.KEYS) and x['끝까지_남는_짝'] == [] and set(x['짝 (떼어 내는 비용만)']['작은 셀'].values()) <= {'층에서 빠짐', 'UMA 비김 · 층에서 빠짐'}, '⑧ ⛔음성: 여섯이 다 층 3 이면 남는 말은 하나도 없다')
    p = 1.0; vol = abs(float(np.linalg.det(np.asarray(T['cells_A']['3'])))); x = run(stress={'T1_C1': p, 'T1_C2': p}); want_ = E1 - p * p * vol / (2 * x['B_GPa']) * S.GPA_A3_TO_EV; big_ = E1 - p * p * vol / (2 * x['B_GPa']) * S.GPA_A3_TO_EV * 27 / 64
    chk(near(x['B_GPa'], 40, .5) and near(x['작은_셀']['Zn_8c']['값_eV']['녹이는_에너지'], want_ - .03) and near(x['큰_셀']['Zn_8c']['값_eV']['녹이는_에너지'], big_), '⑧ 압력 몫 — P²V/2B 를 빼고, 큰 셀에는 부피의 비 (27/64) 만큼만 뺀다')
    x = run({'T1_GR': .06}); y = run({'T1_GR': .04}); z = run({'T1_GR': .04, 'T2_GR': -.04})
    chk(x['큰_셀']['Zn_8c']['보류'] and not y['큰_셀']['Zn_8c']['보류'] and not y['큰_셀에서_말하지_않는_짝 (Γ)'] and z['큰_셀에서_말하지_않는_짝 (Γ)'] == ['Al_8c–Zn_8c'] and 'Zn_8c < Al_8c' not in z['끝까지_남는_짝'] and 'Zn_8c < Ga_8c' in z['끝까지_남는_짝']
        and z['짝 (떼어 내는 비용만)']['큰 셀']['Zn_8c–Al_8c'] == '보류', '⑨ Γ 한 점의 확인 — 도펀트마다 0.05 eV · 짝마다 어긋남의 차도 0.05 eV')
    x = run({'T1_R1': .03, 'T1_R1·첫': .0}); chk(near(x['큰_셀']['Zn_8c']['값_eV']['비용'], TOY['Zn_8c'][1] + .03) and near(x['큰_셀']['Zn_8c']['값_eV']['이완의_몫'], .03), '⑨ 큰 셀의 비용 = 큰 셀 단일점의 차 + 작은 셀에서 잰 이완의 몫')
    x = run({'T1_C2': -.10}); chk(any('옮기면 앞의 배치가' in h for h in x['큰_셀']['Zn_8c']['보류']) and '_C2' in x['작은_셀']['Zn_8c']['가장_낮은_배치']['잡'], '⑩ ⛔음성: 작은 셀의 어긋남을 옮기면 앞의 배치가 이기는 도펀트는 큰 셀에서 말하지 않는다')
    x = run(); chk(near(x['작은_셀']['Al_8c']['값_eV']['비용'], .39 + .03), '⑩ 작은 셀의 비용은 두 배치 가운데 DFT 가 낮다고 한 것에서 센다 (풀어낸 상태는 그 배치의 것 가운데 낮은 것)')
    x = run(state_={'T1_BC': 'failed'}); chk(x['큰_셀']['Zn_8c']['보류'] and not x['작은_셀']['Zn_8c']['보류'] and x['도펀트']['Zn_8c'] == '큰 셀에서 못 잼', '⑪ ⛔음성: 큰 셀의 단일점이 없으면 큰 셀에서만 보류')
    x = run(state_={'HOST4': 'failed'}); chk(all(x['큰_셀'][k]['보류'] for k in Z.KEYS) and x['끝까지_남는_짝'] == [], '⑪ ⛔음성: 무도핑 큰 셀이 없으면 층을 못 정해 큰 셀은 말하지 않는다')
    x = run(b=False); chk(x['큰_셀'] is None and x['끝까지_남는_짝'] is None and '큰 셀' not in x['짝 (떼어 내는 비용만)'], '⑪ 큰 셀이 아직이면 끝까지 남는 말을 내지 않는다')
    x = run(state_={'T1_C1': 'failed', 'T2_C1': 'failed', 'T3_C1': 'failed'}); y = run(state_={'T1_C1': 'failed', 'T2_C1': 'failed'}); chk(x['멈추고_묻는다'] and not y['멈추고_묻는다'], '⑫ 보류가 둘을 넘으면 멈추고 묻는다')
    for j, f in (('T1_C1', 'energy'), ('T1_R1', 'first_scf_eV'), ('T1_N1', 'energy_eV'), ('T1_BC', 'energy_eV'), ('HOST4', 'energy_eV'), ('B0_2', 'energy_eV'), (vc('mp-10695'), 'energy_eV_fu')):
        for z in (float('nan'), None, True):
            A, B = _fake(T); (A if j in A else B)[j]['result'][f] = {'status': 'ok', 'value': z, 'unit': 'eV/cell'} if f == 'energy' else z
            chk(stops(lambda: judge(ctx, T, A, U, B), '수가 아니다'), f'⑬ ⛔음성: {j} 의 {f} 가 {z} 이면 멈춘다')
    A, B = _fake(T); A['T9_C1'] = A['T1_C1']; chk(stops(lambda: judge(ctx, T, A, U, B), '잡 이름이'), '⑬ ⛔음성: 모르는 잡이 섞이면 멈춘다')
    A, B = _fake(T); del B['T1_BC']; chk(stops(lambda: judge(ctx, T, A, U, B), '잡 이름이'), '⑬ ⛔음성: 잡이 빠진 묶음이면 멈춘다 (안 끝난 잡은 None 으로 온다)')
    T4 = dict(T, targets=T['targets'][:5]); chk(stops(lambda: judge(ctx, T4, *_fake(T4)[:1], U), '비준한 여섯'), '⑬ ⛔음성: 대상이 여섯이 아니면 멈춘다')
    # 장벽 묶음 (C)
    def bar(move=(), state_=(), force=None, held=(), low=None, ab=(), ab_st=(), u=None, T_=None, say_=False, end=None):
        A, B = _fake(T_ or T, ab, ab_st); Tc = _toy_c(T_ or T, held, low, end); r_ = judge(ctx, T_ or T, A, u or U, B, (Tc, _fake_c(Tc, A, move, state_, force)))
        return (r_, '\n'.join(say(r_))) if say_ else r_
    UE = {q: dict(v) for q, v in U['값'].items()}          # 탈출 항까지 든 UMA 의 등록한 열쇠
    for i, n in enumerate((3, 4)):
        UE[n, WAYS[0]] = {k: max(TOY[k][i] + HOP + .01 * i, LEAVE[k][i]) for k in Z.KEYS}; UE[n, WAYS[2]] = {k: TOY[k][i] / 2 + HOP + .01 * i for k in Z.KEYS}
    U = {'값': UE, '낮아진': U['낮아진']}
    x = bar(); b = x['장벽']; d = b['도펀트']; w = b['세는_법']
    chk(b['견줌 (R1)'] == '지났다' and all(not d[k]['확인_못_함'] and not d[k]['어긋남'] and near(d[k]['값_eV']['먼_홉'][3], HOP) and near(d[k]['값_eV']['먼_홉'][4], HOP + .01) for k in Z.KEYS) and not x['멈추고_묻는다'], '⑰ 장벽 — UMA 와 같은 DFT 면 먼 홉이 넣은 값 그대로 나온다 (두 끝점의 가운데에서 잰다 · 큰 셀은 UMA 의 셀 차를 더한다)')
    chk([d[k]['값_eV']['탈출_홉'][3] for k in ('Zn_8c',)] == ['none'] and near(d['Al_8c']['값_eV']['탈출_홉'][3], .41) and near(d['Mg_8c']['값_eV']['탈출_홉'][3], .20) and near(d['Al_8c']['값_eV']['탈출_홉'][4], .44) and near(d['Zn_8c']['값_eV']['탈출_홉'][4], .40)
        and [k for k in Z.KEYS if d[k]['탈출_항이_열쇠를_정하나']] == ['Zn_8c', 'Br_4a'], '⑰ 탈출 홉 — 작은 셀은 DFT 가 낮다고 한 배치에서, 큰 셀은 거기서 센 배치에서 · 탈출 홉이 없는 배치도 받는다 · 열쇠를 정하는 항을 가린다')
    c3, c4 = ({k: x[c][k]['값_eV']['비용'] for k in Z.KEYS} for c in ('작은_셀', '큰_셀'))
    chk(all(near(w['작은 셀'][WAYS[2]][k], c3[k] / 2 + HOP) and near(w['큰 셀'][WAYS[2]][k], c4[k] / 2 + HOP + .01) and near(w['작은 셀'][WAYS[1]][k], c3[k]) for k in Z.KEYS) and near(w['작은 셀'][WAYS[0]]['Zn_8c'], c3['Zn_8c'] + HOP)
        and near(w['큰 셀'][WAYS[0]]['Br_4a'], max(c4['Br_4a'] + HOP + .01, .60)), '⑰ 세는 법 셋 — 등록한 열쇠 · 비용만 · 비용의 절반 + 먼 홉')
    x0 = run(u=U); chk(set(x['끝까지_남는_짝']) <= set(x0['끝까지_남는_짝']) and 'Zn_8c < Al_8c' in x['끝까지_남는_짝'] and sorted(x['짝_장벽']) == sorted((WAYS[0], WAYS[2])) and all(len(x['짝_장벽'][q]['큰 셀']) == 15 for q in x['짝_장벽']) and x0['짝_장벽'] == {},
        '⑰ 끝까지 남는 말은 장벽 뒤에 줄기만 한다 · 장벽이 드는 두 가지로도 짝 열다섯을 센다')
    y = bar({'T1_SF': .30}); chk('Zn_8c < Br_4a' in x['끝까지_남는_짝'] and 'Zn_8c < Br_4a' not in y['끝까지_남는_짝'] and y['장벽']['도펀트']['Zn_8c']['어긋남'] == ['먼 홉'] and '뒤집힘' in y['짝_장벽'][WAYS[2]]['큰 셀']['Zn_8c–Br_4a'], '⑱ 먼 홉이 크게 다르면 어긋남 · 비용만으로 갈린 짝도 장벽에서 안 갈리면 빠진다')
    chk(not bar({'T1_SF': .09})['장벽']['도펀트']['Zn_8c']['어긋남'] and bar({'T1_SF': -.11})['장벽']['도펀트']['Zn_8c']['어긋남'] == ['먼 홉'] and near(bar({'T1_F': .10})['장벽']['도펀트']['Zn_8c']['값_eV']['먼_홉'][3], HOP - .05), '⑱ R3 — 장벽의 폭은 0.10 eV · 먼 홉은 두 끝점의 가운데에서 잰다')
    z = {n: bar(m, q_)['도펀트'] for n, (m, q_) in {'맞음': ((), ()), '먼 홉': ({'T1_SF': .11}, ()), '못 잼': ((), {'T1_F': 'failed'}), '안 정함': ((), {'T4_SE1': 'failed'}), '견줌': ({'CAL_CUI': .06}, ())}.items()}; same = lambda w_, **o_: {**dict.fromkeys(Z.KEYS, w_), **o_}      # noqa: E731
    chk(z == {'맞음': same('확인'), '먼 홉': same('확인', Zn_8c='어긋남'), '못 잼': same('확인', Zn_8c='장벽을 못 잼'), '안 정함': same('확인'), '견줌': same('장벽을 못 잼')} and bar({'T1_SF': .11}, ab_st={'T1_BC': 'failed'})['도펀트']['Zn_8c'] == '큰 셀에서 못 잼',
        '⑱ R5 — 장벽을 읽은 뒤의 확인은 장벽까지 재고 맞아야 한다 (열쇠를 정하지 않는 항은 막지 않는다)')
    y = bar({'T6_SE1': .11}); chk(y['장벽']['도펀트']['Br_4a']['어긋남'] == ['탈출 홉'] and near(y['장벽']['도펀트']['Br_4a']['값_eV']['탈출_홉'][4], .71), '⑱ R3 — 탈출 홉도 0.10 eV')
    y = bar({'T2_SE2': .10}); chk(near(y['장벽']['도펀트']['Al_8c']['값_eV']['탈출_홉'][3], .44), '⑱ 가까운 탈출 홉이 둘이면 DFT 로 낮은 쪽')
    for j, f, word in (('T1_SF', (.2501, .3), '힘이 크게'), ('T1_SF', (.1, .4101), '힘이 크게')):
        y = bar(force={j: f}); chk(any(word in q for q in y['장벽']['도펀트']['Zn_8c']['확인_못_함']) and 'Zn_8c' not in y['장벽']['세는_법']['큰 셀'][WAYS[2]] and 'Zn_8c' not in y['장벽']['세는_법']['큰 셀'][WAYS[0]] and all('Zn' not in p for p in y['끝까지_남는_짝']) and not y['멈추고_묻는다']
            and y['장벽']['열쇠를_정하는_항에서_걸린_수'] == 1, f'⑲ ⛔음성: R2 — 힘의 문턱 ({f[0]} · {f[1]}) 을 넘으면 그 항은 확인 못 함이고 그 도펀트는 장벽이 드는 말에서 빠진다')
    chk(not bar(force={'T1_SF': (.25, .41)})['장벽']['도펀트']['Zn_8c']['확인_못_함'], '⑲ 문턱 위의 값은 지난다')
    y = bar({'T1_SF': -.32}); chk(any('높지 않다' in q for q in y['장벽']['도펀트']['Zn_8c']['확인_못_함']), '⑲ ⛔음성: R2 — 안장점이 끝점보다 낮으면 확인 못 함'); y = bar({'T1_F': .40}); chk(any('높지 않다' in q for q in y['장벽']['도펀트']['Zn_8c']['확인_못_함']), '⑲ ⛔음성: R2 — 다른 끝점보다 낮아도 확인 못 함')
    y = bar({'T6_SE1': -.65}, end={'Br_4a': -.30}); chk(any('높지 않다' in q for q in y['장벽']['도펀트']['Br_4a']['확인_못_함']), '⑲ ⛔음성: R2 — 다른 끝점보다 높아도 떠나는 끝점보다 낮으면 확인 못 함')
    y = bar(state_={'T2_SE3': 'failed'})['장벽']['도펀트']['Al_8c']; chk(y['값_eV']['탈출_홉'][3] is None and near(y['값_eV']['탈출_홉'][4], .44) and any('못 쟀다' in q for q in y['확인_못_함']), '⑲ ⛔음성: 가까운 탈출 홉이 둘일 때 하나라도 못 재면 낮은 쪽을 모른다')
    y = bar({'T6_SE1': .30}); chk(near(y['장벽']['세는_법']['큰 셀'][WAYS[0]]['Br_4a'], .90) and near(y['장벽']['세는_법']['작은 셀'][WAYS[0]]['Br_4a'], .85), '⑲ 등록한 열쇠 — 탈출 홉이 더 높으면 그것이 열쇠다')
    y = bar(ab={'T6_R1': -.10, 'T6_R1·첫': -.10, 'T6_GR': -.10}); z = bar(ab={'T6_BR': -.095})
    chk(all('Zn_8c < Br_4a' not in q['끝까지_남는_짝'] and 'Zn_8c < Br_4a' in run(ab_, u=U)['끝까지_남는_짝'] for q, ab_ in ((y, {'T6_R1': -.10, 'T6_R1·첫': -.10, 'T6_GR': -.10}), (z, {'T6_BR': -.095}))) and near(y['큰_셀']['Br_4a']['값_eV']['비용'], .36) and near(z['작은_셀']['Br_4a']['값_eV']['비용'], .30),
        '⑲ 한 셀에서만 · 세는 법 하나에서만 안 갈려도 끝까지 남는 말에서 빠진다')
    y = bar(ab={'T1_GR': .04, 'T2_GR': -.04}); chk(all(y['짝_장벽'][q]['큰 셀']['Zn_8c–Al_8c'] == '보류' and y['짝_장벽'][q]['작은 셀']['Zn_8c–Al_8c'] != '보류' for q in (WAYS[0], WAYS[2])) and 'Zn_8c < Al_8c' not in y['끝까지_남는_짝'], '⑲ Γ 의 어긋남으로 막힌 짝은 장벽이 드는 세는 법에서도 큰 셀에서 막는다')
    y = bar({'T6_SE1': -.51}); chk(any('높지 않다' in q for q in y['장벽']['도펀트']['Br_4a']['확인_못_함']) and 'Br_4a' in y['장벽']['세는_법']['큰 셀'][WAYS[2]] and 'Br_4a' not in y['장벽']['세는_법']['큰 셀'][WAYS[0]], '⑲ ⛔음성: 탈출 홉의 다른 끝점은 UMA 의 차로 견준다 · 열쇠를 정하는 탈출 항이 없으면 등록한 열쇠만 못 센다')
    y = bar(state_={'T4_SE1': 'failed'}); m = y['장벽']; chk('Mg_8c' in m['세는_법']['큰 셀'][WAYS[0]] and any('정하지 않는 항' in q for q in m['도펀트']['Mg_8c']['확인_못_함']) and m['열쇠를_정하는_항에서_걸린_수'] == 0 and not y['멈추고_묻는다'], '⑲ 열쇠를 정하지 않는 탈출 항은 못 재도 막지 않고 세지도 않는다')
    y = bar(state_={'T1_F': 'flagged', 'T6_SE1': 'failed'}); chk(y['장벽']['열쇠를_정하는_항에서_걸린_수'] == 2 and y['멈추고_묻는다'] and not bar(state_={'T1_F': 'flagged'})['멈추고_묻는다'], '⑲ 열쇠를 정하는 항이 둘 걸리면 멈추고 묻는다')
    y = bar({'CAL_CUI': .051}); z = bar(state_={'CAL_ZR': 'missing'}); chk(all(q['장벽']['도펀트'] is None and q['장벽']['세는_법'] is None and q['멈추고_묻는다'] and q['짝_장벽'] == {} and q['끝까지_남는_짝'] == x0['끝까지_남는_짝'] for q in (y, z)) and bar({'CAL_CUI': .049})['장벽']['도펀트'] is not None, '⑳ ⛔음성: 견줌 R1 을 못 지나거나 하나가 비면 장벽을 쓰지 않고 멈추고 묻는다')
    u2 = {'값': {q: dict(v, Mg_8c=v['Mg_8c'] + .3) for q, v in U['값'].items()}, '낮아진': U['낮아진']}; T5, _ = _toy(T0); m = T5['targets'][3]; m['R'][0]['uma_dE'] += .3; m['big']['uma_cost_eV'] += .3; zz = lambda **kw: bar(u=u2, T_=T5, **kw)['Zn 이 맨 앞 (규칙 ㅁ)']      # noqa: E731
    chk(run(u=u2, T_=T5)['Zn 이 맨 앞 (규칙 ㅁ)'] and zz() and not zz(move={'T1_SF': .30}) and not zz(state_={'T2_SF': 'failed'}) and not zz(move={'CAL_ZR': 1.}) and zz(state_={'T2_SE1': 'failed'}), '⑳ 규칙 ㅁ — 큰 셀에서 세는 법 셋 모두 앞이어야 하고, 남은 도펀트의 값이 하나라도 비면 못 쓴다')
    y = bar(held=('Ga_8c',), ab_st={'T3_C1': 'failed'}); chk('Ga_8c' not in y['장벽']['도펀트'] and y['짝_장벽'][WAYS[0]]['큰 셀']['Zn_8c–Ga_8c'] == '보류' and len(y['장벽']['도펀트']) == 5, '⑳ 보류된 도펀트는 장벽에서도 빠진다')
    y = bar(ab={'T4_N1': -.15, 'T4_X1': -.15}, low={'Mg_8c': 'T4_X1'}); m = y['장벽']; chk('Mg_8c' in m['세는_법']['작은 셀'][WAYS[0]] and any('다른 배치' in q for q in m['도펀트']['Mg_8c']['확인_못_함']), '⑳ 다른 배치 (R4) 로 바뀐 도펀트는 탈출 항을 확인 못 함으로 적는다')
    A, B = _fake(T); Tc = _toy_c(T); C_ = _fake_c(Tc, A); mis = 'A · B 를 다 읽은' if False else '대상을 돈 것이 아니다'
    chk(stops(lambda: judge(ctx, T, A, U, None, (Tc, C_)), '다 읽은 뒤에') and stops(lambda: judge(ctx, T, A, U, B, (dict(Tc, held=['Zn_8c']), C_)), mis) and stops(lambda: judge(ctx, T, A, U, B, (Tc, {k: v for k, v in C_.items() if k != 'T1_SF'})), mis)
        and stops(lambda: bar(low={'Zn_8c': 'T1_C1'}), mis), '⑳ ⛔음성: 큰 셀이 없거나 · 보류 명단이 다르거나 · 잡이 빠졌거나 · 다른 배치에서 만든 장벽 묶음이면 멈춘다')
    for f in ('max_force_eV_A', 'force_l2_eV_A', 'energy_eV'):
        C2 = json.loads(json.dumps(C_)); C2['T1_SF']['result'][f] = float('nan'); chk(stops(lambda: judge(ctx, T, A, U, B, (Tc, C2)), '수가 아니다'), f'⑳ ⛔음성: 안장점의 {f} 가 수가 아니면 멈춘다')
    h = x['장벽']['도펀트']['Al_8c']['홉_수']; chk(set(h) == {'먼 홉', '탈출 홉'} and all(isinstance(q, str) and 's' in q for q in h.values()) and set(x['장벽']['도펀트']['Zn_8c']['홉_수']) == {'먼 홉'}, '⑳ 장벽마다 홉 수를 검산한 한 줄을 같이 적는다')
    _, t1 = bar({'T1_SF': .30}, {'T6_SE1': 'failed'}, say_=True); _, t2 = bar({'CAL_CUI': .06}, say_=True); _, t3 = bar(state_={'T1_F': 'failed', 'T2_F': 'failed'}, say_=True); import re as re_
    chk(all(not re_.search(r'-?\d+\.\d{3,}', q) for q in (t1, t2, t3)) and '장벽 전' not in t1 and '어긋남 먼 홉' in t1 and '확인 못 함 — 탈출 홉' in t1 and '장벽 전' in t2 and '견줌 R1 을 못 지났다' in t2 and '2 개 걸렸다' in t3, '㉑ 화면 — 장벽의 갈래와 멈춘 까닭만 찍고 값은 안 찍는다')
    import tempfile as tf_
    keep, seen, done_ = (load, judge), [], run(u=U)
    try:
        globals()['load'] = lambda c_, r_, b_: (seen.append((r_, b_)), (T, {}))[1]; globals()['judge'] = lambda *a_: (seen.append(len(a_)), done_)[1]
        with tf_.TemporaryDirectory() as td:
            o_ = os.path.join(td, 'o.json'); q1 = main(['--expect-seal', seal, '--a', 'x', '--c', 'z', '--out', o_]); s1 = list(seen); seen.clear(); q2 = main(['--expect-seal', seal, '--a', 'x', '--b', 'y', '--c', 'z', '--out', o_])
    finally:
        globals()['load'], globals()['judge'] = keep
    chk(q1 == 1 and s1 == [('x', 'A')] and q2 == 0 and seen == [('x', 'A'), ('y', 'B'), ('z', 'C'), 6], '㉑ 명령줄 — 세 묶음을 제자리에서 읽는다 · ⛔음성: 큰 셀 없이 장벽만 주면 멈춘다')
    U = _toy(T0)[1]
    real = uma_values(); old = D._read_json(os.path.join(S.ROOT, UMA[0])); chk(sorted(real['낮아진']) == ['Al_8c', 'Ga_8c', 'Zn_8c'] and {k for k, v in real['낮아진'].items() if v > 0} == set(real['낮아진']) and all((first_ := sorted(real['값'][4, w], key=real['값'][4, w].get)[0]) == 'Zn_8c' for w in WAYS), '⑭ 진짜 UMA 판독을 읽는다 (바뀐 배치 셋 · 큰 셀에서 Zn 이 가장 작다)')
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        os.makedirs(os.path.dirname(os.path.join(td, UMA[0]))); open(os.path.join(td, UMA[0]), 'w', encoding='utf-8').write(json.dumps(old)); chk(stops(lambda: uma_values(td), '박아 둔 것과'), '⑭ ⛔음성: UMA 판독 파일이 박아 둔 것과 다르면 멈춘다')
    keep = Z.load_run; Z.load_run = lambda c_, r_: (T, None, {'bundle': 'B'}); chk(stops(lambda: load(ctx, '/x/y', 'A'), '자리에 왔다'), '⑭ ⛔음성: 두 묶음을 바꿔 넣으면 멈춘다'); Z.load_run = keep
    bad = json.loads(json.dumps(old)); bad['ways']['4×4×4'][WAYS[0]]['값_eV']['Zn_8c'] = None; chk(stops(lambda: uma_values(doc=bad), '수가 아니다'), '⑭ ⛔음성: UMA 판독의 값이 비면 멈춘다')
    chk({'k_check_eV': .05, 'targets': 6, 'near_configs_eV': .10}.items() <= led.items() and (TIE, R3_COST, R3_E1) == (S.TIE_EV if hasattr(S, 'TIE_EV') else .05, .10, .15), '⑮ 문턱은 비준한 수 그대로다')
    txt = '\n'.join(say(run({'T1_R1': .11, 'T4_N1': -.15, 'T4_X1': -.15}, {'T2_C1': 'failed'})) + say(run(b=False))); import re
    chk(not re.search(r'-?\d+\.\d{3,}', txt) and '확인 못 함' in txt and '큰 셀이 아직이다' in txt and all(k in txt for k in ('Zn', 'Al', 'Ga', 'Mg', 'Cl', 'Br')), '⑯ 화면에 에너지를 안 찍는다')
    n = sum(ok); print(f'selftest: {n}/{len(ok)}')
    return 0 if n == len(ok) else 1

if __name__ == '__main__':
    sys.exit(main())
