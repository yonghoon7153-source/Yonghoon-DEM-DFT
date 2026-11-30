#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""필드 그림 색 분모 — SELF-45 뒤 payload 의 점 값을 뷰어가 **다시 나누지 않는다** (2026-11-30 · `SELF-206` · 시험 먼저).

관찰 (1저자 11-30 WSL 실측 · SELF45_rerun payload): payload 는 점 값을 장 전수 p99.8 로 나눠 싣는다
(`scripts/mpm_webapp_payload.py` 전자 L2608–2612 · 이온 L3066–3068 · 열류 L3302–3304 · Joule L2625–2626 ·
`field_scale_*.percentile_basis = 'full_field'`).  그런데 뷰어 (⚖ 비교 `buildField` · 단일 화면 필드 모드) 가 그 값을
다시 점군 p99.8 로 나눴다 → 실측 점군 p99.8 = SBE 전자 3.326 · DBE 전자 3.163 · SBE 이온 2.305 · DBE 이온 2.277
(= SELF-45 비 1447/435.1 · 1189/375.8 · 26.75/11.61 · 25.86/11.35) → 칠한 색 꼭대기가 눈금 꼭대기 (×focus_top =
장 p99.8) 의 그 배수 위에 놓였다 (원고 S14 · S15 = 지금 판 S16 · S17).  1저자 11-30 Q5 (가) = 고친다.

  D  분모 함수 `_fieldColorDenom(vals, basis)` (뷰어에서 잘라 node 로)
     D1 basis 'full_field' → 1 (점군이 뜨거운 쪽으로 치우쳐 p99.8 이 3.3 이어도)
     D2 basis 없음 (SELF-45 이전 payload = 점군 p99.8 로 나뉜 값) → 점군 p99.8 (옛 동작 그대로)
     D3 basis 없음 · 빈 값 · 0 → 하한 1e-9 (옛 동작의 하한 그대로)
     D4 full_field 에서 장 p99.8 점 (v = 1) 은 색 막대 꼭대기 (t = 1) 와 같은 곳 · v = 0.5 는 t = 0.5
  B  자리 (정적) — ⚖ 비교 `buildField` 와 단일 화면 필드 모드가 이 함수를 쓰고, 점군 p99.8 을 직접 재지 않는다
     B1 buildField 안에 `_fieldColorDenom(` · 옛 `s2[Math.floor(0.998` 없음
     B2 buildField 의 basis = 그 채널의 field_scale (전자 = field_scale_e · 이온 = field_scale_ion)
     B3 단일 화면 je_field · ji_field · kt_field · jt_field 블록이 `_fieldColorDenom(` 을 쓴다
     B4 단일 화면 블록의 열류 · Joule 은 payload 세대 표지 (field_scale_e 또는 field_scale_ion 의 basis) 를 쓴다

  python3 webapp/test_field_color_denominator.py      # 종료코드 0 = PASS
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWER_JS = os.path.join(HERE, 'static', 'js', 'viewer3d.js')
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


def main():
    src = open(VIEWER_JS, encoding='utf-8').read()

    # ── D: 분모 함수 ──
    try:
        fn = js_fn(src, '_fieldColorDenom')
    except ValueError:
        fn = None
    if chk('D0 _fieldColorDenom 이 뷰어에 있다', fn is not None, 'function _fieldColorDenom( 없음'):
        hot = [0.1 * i for i in range(1, 11)] * 60 + [3.3] * 3 + [3.4] * 2     # 점군 p99.8 ≈ 3.3 (뜨거운 쪽 치우침)
        legacy = [i / 1000.0 for i in range(1, 1001)]                           # p99.8 ≈ 0.998
        script = fn + '\n' + (
            'const hot = %s, legacy = %s;\n'
            'const out = {\n'
            '  d1: _fieldColorDenom(hot, "full_field"),\n'
            '  d2h: _fieldColorDenom(hot, null), d2l: _fieldColorDenom(legacy, undefined),\n'
            '  d3a: _fieldColorDenom([], null), d3b: _fieldColorDenom([0, 0, 0], null),\n'
            '  d4a: 1 / _fieldColorDenom(hot, "full_field"), d4b: 0.5 / _fieldColorDenom(hot, "full_field"),\n'
            '};\n'
            'console.log(JSON.stringify(out));\n') % (json.dumps(hot), json.dumps(legacy))
        r = run_node(script)
        s = sorted(hot)
        cloud998 = s[int((0.998 * (len(s) - 1)) // 1)]
        sl = sorted(legacy)
        leg998 = sl[int((0.998 * (len(sl) - 1)) // 1)]
        chk('D1 full_field → 1', r is not None and r['d1'] == 1, r)
        chk('D2 basis 없음 → 점군 p99.8 (옛 동작)', r is not None and abs(r['d2h'] - cloud998) < 1e-12
            and abs(r['d2l'] - leg998) < 1e-12, (r, cloud998, leg998))
        chk('D3 빈 값 · 0 → 하한 1e-9', r is not None and r['d3a'] == 1e-9 and r['d3b'] == 1e-9, r)
        chk('D4 full_field: v=1 → t=1 · v=0.5 → t=0.5', r is not None and r['d4a'] == 1 and r['d4b'] == 0.5, r)

    # ── B: 자리 (정적) ──
    bf = block(src, 'function buildField(', 'const gg = new THREE.BufferGeometry();')
    chk('B1 buildField 가 _fieldColorDenom 을 쓴다 · 옛 점군 p99.8 줄 없음',
        '_fieldColorDenom(' in bf and 's2[Math.floor(0.998' not in bf)
    chk('B2 buildField basis = 그 채널 field_scale',
        "field_scale_ion" in bf and "field_scale_e" in bf and 'percentile_basis' in bf)
    sv = block(src, "if (mode === 'je_field' || mode === 'ji_field' || mode === 'kt_field' || mode === 'jt_field') {",
               'const g = new THREE.BufferGeometry();')
    chk('B3 단일 화면 필드 모드가 _fieldColorDenom 을 쓴다 · 옛 점군 p99.8 줄 없음',
        '_fieldColorDenom(' in sv and 'sorted[Math.floor(0.998' not in sv)
    chk('B4 단일 화면 열류 · Joule = payload 세대 표지 (field_scale_e | field_scale_ion basis)',
        'field_scale_e' in sv and 'field_scale_ion' in sv and 'percentile_basis' in sv)

    print(f'\n{_ok} PASS · {len(_fail)} FAIL' + (f' — {", ".join(_fail)}' if _fail else ''))
    return 1 if _fail else 0


if __name__ == '__main__':
    sys.exit(main())
