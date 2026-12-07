#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""⚖ 비교 필드 공동 컬러바 기준 케이스 · 새 출처 표지 (2026-11-30 · PV3R-P203 (= SELF-207 관찰) · PV3R-P2-02 · 시험 먼저).

관찰 (SELF-207 · agy RINT2-PV3R-1130 P2-03 같은 결함): ⚖ 비교 je_field · ji_field 의 공동 척도 기준 'p998' (기본) 에서
패널 배율 k 는 두 패널 장 전수 p99.8 (`j_top_A_cm2_per_V`) 의 큰 쪽을 1 로 둔다 (`_met` · `sref = smx`).  그런데 컬러바
눈금 · 부제를 그릴 기준 케이스 (`fscT`) 는 σ_eff 순서로 골랐다 → 두 순서가 다르면 (09-22 실측 이온: σ_ion DBE > SBE ·
p99.8 SBE > DBE) 눈금이 k = 1 이 아닌 패널의 값을 적는다.  부제도 'case p998 (반대쪽 상단 클립 가능)' — p998 은 케이스가
아니고, sref = 두 패널 최대라 클립도 없다.

  J  기준 케이스 — 뷰어의 `_met` · `sref` · `kA2/kB2` · `fscT` 문장을 그대로 잘라 node 로
     J1 p998 · σ_B > σ_A · j_top_A > j_top_B → A
     J2 p998 · σ_A > σ_B · j_top_B > j_top_A → B
     J3 p998 · 두 순서 같음 → 그 쪽 (옛 동작과 같음)
     J4 1C → focus × j_1C 큰 쪽 (옛 동작 그대로)
     J5 max → σ 큰 쪽 (j_top 이 반대여도 · 옛 동작 그대로)
     J6 A · B 고정 → 그 케이스
     J7 불변식 — 공동 척도에서 컬러바 기준 = k = 1 인 패널 (무작위 240 조합 · p998 · 1C · max · A · B)
     J8 p998 · 두 payload 다 j_top 없음 (옛) → σ 순서 (옛 동작)
  S  부제 (`let subT; …` 블록 그대로)
     S1 p998 · A 큼 → 'p99.8-max (case A)' · 'no clipping' · 'case p998' 없음 · 한글 없음
     S2 p998 · B 큼 → 'p99.8-max (case B)'
     S3 p998 부제 top 숫자 = 큰 쪽 j_top (= k = 1 패널)
     S4 A · max 부제 = 영문 논문 문구 ('other panel may clip at top' · '@1V transport')
     S5 모든 컬러바 부제 (비교 p998·1C·max·A·B·비공동 + 단일 화면) 한글 0 자
  N  출처 표지 `_fieldSourceNote(fsc)` (새 함수 · scripts/rint2_current_density_figure.py 의 field_scale 키)
     N0 뷰어에 있다
     N1 옛 field_scale (field_source 없음) · null → '' (표시 없음)
     N2 새 field_scale → 출처 이름 · '셀 |J| 는 복셀 면 및 면-인접 접합만 포함' · 단면마다 부호 · 절대 몫 둘 다 · 모든 단면 최대
     N3 agy 반례 (위 +0.4 · 아래 −0.4) → '부호 0.0%' 와 '절대 80.0%' 가 함께 (부호만이면 숨는다)
     N4 payload 문자열 이스케이프 (<img …>) · 빈 · NaN 몫 = '—' · −0.0 % 안 씀
     N5 출처 블록 (확인 · 표시를 넣은 뒤 추가) — 침대 · 킷 마지막 이름 · env 덮어쓰기 · 이스케이프 · 없으면 그 줄 없음
  P  자리 (정적)
     P1 ⚖ 비교 je/ji 캡션 `cap` 이 _fieldSourceNote(fscX) 를 쓴다
     P2 단일 화면 필드 범례가 _fieldSourceNote(fsc) 를 쓴다
     P3 JS 가 읽는 키가 그림 모듈 field_scale 에 있다 (Python ↔ JS 이름 계약 · 정적)

  python3 webapp/test_field_joint_ref_source.py      # 종료코드 0 = PASS
"""
import json
import os
import re
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWER_JS = os.path.join(HERE, 'static', 'js', 'viewer3d.js')
FIG_PY = os.path.join(os.path.dirname(HERE), 'scripts', 'rint2_current_density_figure.py')
sys.path.insert(0, HERE)
from test_closed_param_labels import js_fn, run_node   # noqa: E402  (같은 도구 — 뷰어 JS 를 잘라 node 로)

_ok, _fail = 0, []


def chk(name, cond, why=''):
    global _ok
    if cond:
        _ok += 1
        print(f'  PASS  {name}')
    else:
        _fail.append(name)
        print(f'  FAIL  {name}' + (f'  ({why})' if why else ''))
    return cond


def block(src, start_marker, end_marker):
    i = src.index(start_marker)
    j = src.index(end_marker, i)
    return src[i:j]


def stmt(src, start):
    """`start` 로 시작하는 문장 하나 — 깊이 0 · 문자열 밖의 첫 ';' 까지 (그 ';' 포함)."""
    i = src.index(start)
    depth, j, n = 0, i, len(src)
    while j < n:
        ch = src[j]
        if ch in '\'"`':
            q = ch
            j += 1
            while j < n and src[j] != q:
                j += 2 if src[j] == '\\' else 1
        elif ch in '([{':
            depth += 1
        elif ch in ')]}':
            depth -= 1
        elif ch == ';' and depth == 0:
            return src[i:j + 1]
        j += 1
    raise ValueError(f'문장 끝 없음: {start}')


#: 뷰어 ⚖ 비교 je/ji 블록에서 잘라 오는 문장 (순서 = 뷰어 순서)
_STMTS = ('const is1C = ', 'const isP = ', 'const _met = ', 'const mA2 = ', 'const smx = ', 'const sref = ', 'const kA2 = ',
          'const fscT = ')


def joint_harness(src):
    """node 함수 `run(c)` — c = {refSel, jointOn, sgA, sgB, fA, fB} → {ref, kA2, kB2, subT, mA2, mB2}."""
    cmp_blk = block(src, "} else if (mode === 'je_field' || mode === 'ji_field') {", "} else if (mode === 'je') {")
    body = '\n'.join(stmt(cmp_blk, s) for s in _STMTS)
    sub = block(cmp_blk, 'let subT;', 'cbarSpec = {')
    return ('function run(c) {\n'
            '  const jointOn = c.jointOn, refSel = c.refSel, sgA = c.sgA, sgB = c.sgB;\n'
            '  const _fjA = c.fA, _fjB = c.fB, fA3 = c.fA, fB3 = c.fB;\n'
            + body + '\n' + sub + '\n'
            '  const ref = (fscT && fscT === fA3) ? "A" : (fscT && fscT === fB3) ? "B" : null;\n'
            '  return { ref, kA2, kB2, mA2, mB2, subT: subT || null };\n'
            '}\n')


def scale(jtop=None, focus=None, j1c=None):
    d = {}
    if jtop is not None:
        d['j_top_A_cm2_per_V'] = jtop
    if focus is not None:
        d['focus_top'] = focus
    if j1c is not None:
        d['j_1C_mA_cm2'] = j1c
    return d


def main():
    src = open(VIEWER_JS, encoding='utf-8').read()

    # ── J · S: 기준 케이스 · 부제 ──
    harness = joint_harness(src)
    cases = {
        'J1': dict(refSel='p998', jointOn=True, sgA=5.534e-4, sgB=5.580e-4, fA=scale(0.886, 120.0, 2.0), fB=scale(0.873, 110.0, 2.0)),
        'J2': dict(refSel='p998', jointOn=True, sgA=3.70e3 * 1e-6, sgB=3.27e3 * 1e-6, fA=scale(1.10, 300.0, 2.0), fB=scale(1.40, 380.0, 2.0)),
        'J3': dict(refSel='p998', jointOn=True, sgA=1e-3, sgB=2e-3, fA=scale(0.5, 50.0, 2.0), fB=scale(0.9, 60.0, 2.0)),
        'J4': dict(refSel='1C', jointOn=True, sgA=1e-3, sgB=2e-3, fA=scale(0.5, 400.0, 2.0), fB=scale(0.9, 100.0, 2.0)),
        'J5': dict(refSel='max', jointOn=True, sgA=5.534e-4, sgB=5.580e-4, fA=scale(0.886, 120.0, 2.0), fB=scale(0.873, 110.0, 2.0)),
        'J6a': dict(refSel='A', jointOn=True, sgA=1e-3, sgB=2e-3, fA=scale(0.5, 50.0, 2.0), fB=scale(0.9, 60.0, 2.0)),
        'J6b': dict(refSel='B', jointOn=True, sgA=2e-3, sgB=1e-3, fA=scale(0.9, 60.0, 2.0), fB=scale(0.5, 50.0, 2.0)),
        'J8': dict(refSel='p998', jointOn=True, sgA=3e-3, sgB=2e-3, fA=scale(None, 50.0, 2.0), fB=scale(None, 60.0, 2.0)),
        'S2': dict(refSel='p998', jointOn=True, sgA=2e-3, sgB=1e-3, fA=scale(0.4, 50.0, 2.0), fB=scale(0.9, 60.0, 2.0)),
        'S5nj': dict(refSel='p998', jointOn=False, sgA=2e-3, sgB=1e-3, fA=scale(0.4, 50.0, 2.0), fB=scale(0.9, 60.0, 2.0)),
    }
    rng = random.Random(20261130)
    rand = []
    for i in range(240):
        rs = ('p998', '1C', 'max', 'A', 'B')[i % 5]
        lg = lambda a, b: 10 ** rng.uniform(a, b)                                  # noqa: E731
        rand.append(dict(refSel=rs, jointOn=True, sgA=lg(-5, -1), sgB=lg(-5, -1),
                         fA=scale(lg(-2, 3), lg(0, 3), lg(-1, 1)), fB=scale(lg(-2, 3), lg(0, 3), lg(-1, 1))))
    script = harness + ('const C = %s, R = %s;\n'
                        'const out = {}; for (const k of Object.keys(C)) out[k] = run(C[k]);\n'
                        'out._rand = R.map(run);\n'
                        'out._fmt = { j1a: Number(0.886).toPrecision(3), s2b: Number(0.9).toPrecision(3) };\n'
                        'console.log(JSON.stringify(out));\n') % (json.dumps(cases), json.dumps(rand))
    r = run_node(script)
    g = (lambda k: (r or {}).get(k) or {})
    chk('J1 p998 · σ_B > σ_A · j_top_A > j_top_B → 기준 A (09-22 이온 실측 꼴)', g('J1').get('ref') == 'A', g('J1'))
    chk('J2 p998 · σ_A > σ_B · j_top_B > j_top_A → 기준 B', g('J2').get('ref') == 'B', g('J2'))
    chk('J3 p998 · 두 순서 같음 → 그 쪽 (B)', g('J3').get('ref') == 'B', g('J3'))
    chk('J4 1C → focus × j_1C 큰 쪽 (A)', g('J4').get('ref') == 'A', g('J4'))
    chk('J5 max → σ 큰 쪽 (B · j_top 이 반대여도)', g('J5').get('ref') == 'B', g('J5'))
    chk('J6 A · B 고정 → 그 케이스', g('J6a').get('ref') == 'A' and g('J6b').get('ref') == 'B', (g('J6a'), g('J6b')))
    bad = []
    for c, o in zip(rand, (r or {}).get('_rand') or []):
        k_ref = o.get('kA2') if o.get('ref') == 'A' else o.get('kB2') if o.get('ref') == 'B' else None
        if k_ref != 1:
            bad.append((c['refSel'], o.get('ref'), o.get('kA2'), o.get('kB2')))
    chk('J7 불변식 — 공동 척도 컬러바 기준 = k = 1 패널 (무작위 240 · p998 · 1C · max · A · B)',
        r is not None and len((r or {}).get('_rand') or []) == len(rand) and not bad, f'{len(bad)} 어긋남 · 앞 3 {bad[:3]}')
    chk('J8 p998 · 둘 다 j_top 없음 (옛 payload) → σ 순서 (A · 옛 동작)', g('J8').get('ref') == 'A', g('J8'))
    s1 = g('J1').get('subT') or ''
    chk("S1 p998 부제 (A 큼) = 'p99.8-max (case A)' · 'no clipping' · 'case p998' 없음",
        'p99.8-max (case A)' in s1 and 'no clipping' in s1 and 'case p998' not in s1, s1)
    s2 = g('S2').get('subT') or ''
    chk("S2 p998 부제 (B 큼) = 'p99.8-max (case B)'", 'p99.8-max (case B)' in s2 and 'case p998' not in s2, s2)
    fm = (r or {}).get('_fmt') or {}
    chk('S3 p998 부제 top 숫자 = 큰 쪽 j_top (k = 1 패널) — J1 0.886 · S2 0.9',
        ('top(p99.8) = ' + str(fm.get('j1a'))) in s1 and ('top(p99.8) = ' + str(fm.get('s2b'))) in s2, (s1, s2))
    sa, sm = g('J6a').get('subT') or '', g('J5').get('subT') or ''
    chk('S4 A · max 부제 = 영문 논문 문구', 'case A (other panel may clip at top)' in sa and 'σ-max case (@1V transport)' in sm, (sa, sm))
    _hangul = re.compile(r'[가-힣]')
    _all_subs = [g(k).get('subT') or '' for k in ('J1', 'J2', 'J3', 'J4', 'J5', 'J6a', 'J6b', 'S2', 'S5nj')]
    _single_blk = block(src, 'state.cbarSpec = fsc', 'state.cbarSpecMode = mode;')
    _bad_ko = [s for s in _all_subs if _hangul.search(s)] + ([_single_blk] if _hangul.search(_single_blk) else [])
    chk('S5 모든 컬러바 부제 (비교 p998·1C·max·A·B·비공동 + 단일 화면) 한글 0 자', not _bad_ko, _bad_ko[:2])

    # ── N: 출처 표지 ──
    try:
        fn = js_fn(src, '_fieldSourceNote')
    except ValueError:
        fn = None
    n_names = ('N1 옛 field_scale · null → 빈 문자열', 'N2 새 field_scale → 출처 · 셀 |J| 범위 문구 · 단면마다 부호 · 절대 둘 다 · 모든 단면 최대',
               "N3 agy 반례 (+0.4 · −0.4) → '부호 0.0%' 와 '절대 80.0%' 함께",
               'N4 이스케이프 (<img …>) · 빈 · NaN 몫 = — · −0.0 % 안 씀')
    if not chk('N0 _fieldSourceNote 가 뷰어에 있다', fn is not None, 'function _fieldSourceNote( 없음'):
        for nm in n_names:
            chk(nm, False, '함수 없음')
    else:
        scope = '셀 |J| 는 복셀 면 및 면-인접 접합만 포함 (면 아닌 접합 간선 = 셀 그림 밖)'
        new = {'j_top_A_cm2_per_V': 1.2, 'focus_top': 300.0, 'percentile_basis': 'full_field',
               'field_source': 'rint2-ledger-cell-J-v1', 'cell_j_scope': scope,
               'nonface_junction_share': {'sections': [{'label': '0.25T', 'signed': 0.0, 'abs': 0.0},
                                                       {'label': '0.5T', 'signed': 0.125, 'abs': 0.25},
                                                       {'label': '0.75T', 'signed': -0.03, 'abs': 0.05}],
                                          'max_abs_signed_all_planes': 0.2, 'max_abs_all_planes': 0.3,
                                          'n_nonface_junction_edges': 7}}
        agy = dict(new, nonface_junction_share={'sections': [{'label': '0.5T', 'signed': 0.4 - 0.4, 'abs': 0.4 + 0.4}],
                                                 'max_abs_signed_all_planes': 0.0, 'max_abs_all_planes': 0.8,
                                                 'n_nonface_junction_edges': 2})
        evil = dict(new, field_source='<img src=x onerror=alert(1)>', cell_j_scope='<b>x</b>',
                    nonface_junction_share={'sections': [{'label': '<i>z</i>', 'signed': None, 'abs': None},   # abs → NaN (node 에서)
                                                         {'label': '0.5T', 'signed': -1e-17, 'abs': 1e-17}],
                                            'n_nonface_junction_edges': 0})
        old = {'j_top_A_cm2_per_V': 1.2, 'focus_top': 300.0, 'percentile_basis': 'full_field'}
        script = js_fn(src, 'jeEscH') + '\n' + fn + '\n' + (
            'const NEW = %s, AGY = %s, EVIL = %s, OLD = %s;\n'
            'EVIL.nonface_junction_share.sections[0].abs = NaN;\n'
            'console.log(JSON.stringify({ old: _fieldSourceNote(OLD), nul: _fieldSourceNote(null), und: _fieldSourceNote(undefined),\n'
            '  nw: _fieldSourceNote(NEW), agy: _fieldSourceNote(AGY), evil: _fieldSourceNote(EVIL) }));\n') % (
            json.dumps(new, ensure_ascii=False), json.dumps(agy, ensure_ascii=False), json.dumps(evil, ensure_ascii=False),
            json.dumps(old))
        o = run_node(script) or {}
        chk(n_names[0], o.get('old') == '' and o.get('nul') == '' and o.get('und') == '', o)
        nw = o.get('nw') or ''
        chk(n_names[1], 'rint2-ledger-cell-J-v1' in nw and '셀 |J| 는 복셀 면 및 면-인접 접합만 포함' in nw
            and '0.5T 부호 +12.5% · 절대 25.0%' in nw and '0.75T 부호 -3.0% · 절대 5.0%' in nw and '0.25T 부호 0.0% · 절대 0.0%' in nw
            and '20.0%' in nw and '30.0%' in nw and '간선 7' in nw, nw)
        ag = o.get('agy') or ''
        chk(n_names[2], '부호 0.0%' in ag and '절대 80.0%' in ag, ag)
        ev = o.get('evil') or ''
        chk(n_names[3], '<img' not in ev and '&lt;img' in ev and '<b>x' not in ev and '<i>z' not in ev and 'NaN' not in ev
            and '부호 — · 절대 —' in ev and '-0.0%' not in ev and '0.5T 부호 0.0% · 절대 0.0%' in ev, ev)
        #  N5 (확인 · 출처 블록 표시 뒤 추가) — 침대 · 킷 (마지막 이름) · env 덮어쓰기 · 문자열 이스케이프 · 없으면 표시 없음
        pv_ok = dict(new, provenance={'bed': 'arm1', 'kit': '/data/kits/kit_arm1/', 'env_overrides': {'SIGMA_SDCP_OVERRIDE': '0'}})
        pv_bad = dict(new, provenance={'bed': '<script>x</script>', 'kit': '/k/<b>k</b>', 'env_overrides': {'A': '<img src=y>'}})
        s5 = js_fn(src, 'jeEscH') + '\n' + fn + '\n' + (
            'const G = %s, B = %s;\nconsole.log(JSON.stringify({ g: _fieldSourceNote(G), b: _fieldSourceNote(B) }));\n') % (
            json.dumps(pv_ok, ensure_ascii=False), json.dumps(pv_bad, ensure_ascii=False))
        o5 = run_node(s5) or {}
        g5, b5 = o5.get('g') or '', o5.get('b') or ''
        chk('N5 출처 블록 — 침대 arm1 · 킷 마지막 이름 (끝 / 건너뜀) · env SIGMA_SDCP_OVERRIDE=0 · 이스케이프 · 없으면 침대 줄 없음',
            '침대 <b>arm1</b> · 킷 kit_arm1 · env SIGMA_SDCP_OVERRIDE=0' in g5 and '<script' not in b5 and '&lt;script&gt;' in b5
            and '<img' not in b5 and '<b>k' not in b5 and '침대' not in (o.get('nw') or ''), (g5, b5))

    # ── P: 자리 (정적) ──
    cmp_blk = block(src, "} else if (mode === 'je_field' || mode === 'ji_field') {", "} else if (mode === 'je') {")
    capf = block(cmp_blk, 'const cap = (r, s3x, k2) => {', "$('cmp-leg-a').innerHTML = cap(")
    chk('P1 ⚖ 비교 je/ji 캡션 cap 이 _fieldSourceNote(fscX) 를 쓴다', '_fieldSourceNote(fscX)' in capf)
    sv = block(src, 'const fsc = (joule || thermal) ? null', 'id="fld-backbone"')
    chk('P2 단일 화면 필드 범례가 _fieldSourceNote(fsc) 를 쓴다', '_fieldSourceNote(fsc)' in sv)
    py = open(FIG_PY, encoding='utf-8').read() if os.path.exists(FIG_PY) else ''
    keys = ('field_source', 'cell_j_scope', 'nonface_junction_share', 'sections', 'label', 'signed', 'abs',
            'n_nonface_junction_edges', 'max_abs_signed_all_planes', 'max_abs_all_planes')
    miss = [k for k in keys if f"'{k}'" not in py]
    chk('P3 JS 가 읽는 키 = 그림 모듈 field_scale 의 키 (이름 계약 · 정적)', bool(py) and not miss, f'없음 {miss}')

    print(f'\n{_ok} PASS · {len(_fail)} FAIL' + (f' — {", ".join(_fail)}' if _fail else ''))
    return 1 if _fail else 0


if __name__ == '__main__':
    sys.exit(main())
