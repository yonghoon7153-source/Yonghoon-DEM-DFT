#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MPM 결과를 올린 직후의 상태 줄과 응답 — 쓰지 않기로 한 피복 값을 말하지 않는다 (SELF-279 · 1저자 12-27 "피복 값 고치기" · 시험 먼저).

2026-06-21 에 '보고하지 않는다' 로 정한 값 = 세포-맞닿음 피복 (`coverage_AM_*_mpm_pct` · 격자와 점 밀도에 묶여 수렴하지 않음 ·
`docs/mpm_coverage_plastic_vs_rigid.md` §1).  케이스 표는 변형 뒤 · 강체 두 값을 먼저 보이는데, 올린 직후의 상태 한 줄은 그 값을 표지 없이 찍었다.

  R  실제 앱 (Flask test client) — POST /results/<case>/mpm-upload: 응답 맨 위에 그 값이 없다 · 케이스 표가 쓰는 metrics 는 그대로 온다
  S  상태 줄 (`mpmUploadStatus` 를 템플릿에서 잘라 node 로) — 변형 후 피복 0.13 / 0.26 µm 과 강체 짝
     S1 두 상 · S2 없는 상 (0.0 자리채움 · 강체 None) 은 말하지 않는다 · S3 옛 값만 있는 킷 = 숫자 없이 '없음' · S4 오류 응답 · S5 강체 짝이 없을 때
  T  케이스 표와 상태 줄이 같은 함수 (`mpmCovText`) 를 쓴다 · 표의 옛 값은 '(voxel)' 표지로만

  python3 webapp/test_mpm_upload_status_coverage.py      # 종료코드 0 = PASS
"""
import io
import json
import os
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from test_closed_param_labels import js_fn, run_node   # noqa: E402  (같은 도구 — 화면 JS 를 잘라 node 로)

_ok, _fail = 0, []
VOX = {'coverage_AM_P_mpm_pct': 26.4, 'coverage_AM_S_mpm_pct': 27.9}
BOTH = dict(VOX, coverage_AM_P_hertz_pct=53.2, coverage_AM_P_tabor_pct=80.6, coverage_AM_P_rigid_hertz_pct=55.1, coverage_AM_P_rigid_tabor_pct=79.8,
            coverage_AM_S_hertz_pct=59.3, coverage_AM_S_tabor_pct=83.2, coverage_AM_S_rigid_hertz_pct=60.4, coverage_AM_S_rigid_tabor_pct=82.7, porosity_mpm_pct=13.7)
ONE = {'coverage_AM_P_mpm_pct': 0.0, 'coverage_AM_S_mpm_pct': 27.9, 'coverage_AM_P_hertz_pct': 0.0, 'coverage_AM_P_tabor_pct': 0.0, 'coverage_AM_P_rigid_hertz_pct': None,
       'coverage_AM_S_hertz_pct': 65.7, 'coverage_AM_S_tabor_pct': 78.1, 'coverage_AM_S_rigid_hertz_pct': 64.2, 'coverage_AM_S_rigid_tabor_pct': 77.0, 'porosity_mpm_pct': 7.9}


def chk(name, cond, why=''):
    global _ok
    if cond:
        _ok += 1
        print(f'  PASS  {name}')
    else:
        _fail.append(name)
        print(f'  FAIL  {name}' + (f'  ({why})' if why else ''))


def main():
    html = open(os.path.join(HERE, 'templates', 'single.html'), encoding='utf-8').read()
    try:
        js = js_fn(html, 'mpmCovText') + '\n' + js_fn(html, 'mpmUploadStatus')
    except ValueError:
        js = None
    chk('T1 상태 줄과 표가 쓰는 함수 둘이 템플릿에 있다 (mpmCovText · mpmUploadStatus)', js is not None)
    if js:
        cases = dict(both=dict(ok=True, mpm_metrics=BOTH, porosity_mpm_pct=13.7, se_surface_tris=290528), one=dict(ok=True, mpm_metrics=ONE, porosity_mpm_pct=7.9, se_surface_tris=238100),
                     old=dict(ok=True, mpm_metrics=dict(VOX, porosity_mpm_pct=15.0), porosity_mpm_pct=15.0, se_surface_tris=10), bad=dict(ok=False, error='not an MPM payload'),
                     bare=dict(ok=True, mpm_metrics=dict(VOX, coverage_AM_P_hertz_pct=51, coverage_AM_P_tabor_pct=73), porosity_mpm_pct=15.0, se_surface_tris=10))
        said = run_node(js + f'\nconst C = {json.dumps(cases)};\nconsole.log(JSON.stringify(Object.fromEntries(Object.entries(C).map(([k, j]) => [k, mpmUploadStatus(j)]))));') or {}
        both, one, old, bad, bare = (said.get(k, '') for k in ('both', 'one', 'old', 'bad', 'bare'))
        chk('★ S1 두 상: 변형 후 피복 0.13 / 0.26 µm 과 강체 짝', '변형 후 피복' in both and 'AM_P 53 / 81 %' in both and 'AM_S 59 / 83 %' in both and '강체 55/80' in both and '강체 60/83' in both, both)
        chk('S1b 기공과 표면 삼각형 수는 그대로 말한다', '13.7' in both and '290528' in both, both)
        chk('★ S2 없는 상 (0.0 자리채움) 은 말하지 않는다', 'AM_S 66 / 78 %' in one and 'AM_P' not in one, one)
        chk('★ S3 옛 값만 있는 킷: 숫자를 내지 않고 없다고 말한다', '26' not in old and '27.9' not in old and '28' not in old and '변형 후 피복 없음' in old, old)
        chk('S4 오류 응답은 그 까닭', bad.startswith('✗') and 'not an MPM payload' in bad, bad)
        chk('S5 강체 짝이 없으면 변형 뒤 값만', 'AM_P 51 / 73 %' in bare and '강체' not in bare, bare)
        chk('★ S6 어느 줄에도 옛 값이 없다', not any(x in both + one + bare for x in ('26.4', '27.9')), both + one + bare)
    up = html[html.index('async function uploadMpm('):]
    up = up[:up.index('\n}\n')]
    chk('T2 올리기 함수는 옛 값의 키를 읽지 않는다', '_mpm_pct}' not in up.replace('porosity_mpm_pct}', '') and 'mpmUploadStatus(' in up)
    table = js_fn(html, 'fillMpmTable')
    chk('T3 케이스 표도 같은 함수를 쓰고, 옛 값은 (voxel) 표지로만', 'mpmCovText(' in table and "% (voxel)" in table)

    tmp = tempfile.mkdtemp(prefix='mpm_up_')
    try:
        for k, v in (('WEBAPP_RESULTS_FOLDER', 'results'), ('WEBAPP_UPLOAD_FOLDER', 'uploads'), ('WEBAPP_ARCHIVE_FOLDER', 'archive'), ('WEBAPP_MPM_LAB_FOLDER', 'mpm_lab')):
            os.makedirs(os.path.join(tmp, v), exist_ok=True)
            os.environ[k] = os.path.join(tmp, v)
        import app as A
        A.app.config.update(RESULTS_FOLDER=os.path.join(tmp, 'results'), UPLOAD_FOLDER=os.path.join(tmp, 'uploads'), TESTING=True)
        body = json.dumps(dict(kind='mpm', particles=[], mpm_metrics=dict(BOTH, se_surface_tris=290528))).encode()
        r = A.app.test_client().post('/results/case_279/mpm-upload', data=dict(payload=(io.BytesIO(body), 'mpm_payload.json')), content_type='multipart/form-data')
        j = r.get_json() or {}
        chk('R1 올리기가 받아들여지고 metrics 가 그대로 온다', r.status_code == 200 and j.get('ok') and (j.get('mpm_metrics') or {}).get('coverage_AM_P_hertz_pct') == 53.2, str(r.status_code))
        chk('★ R2 응답 맨 위에 옛 피복 값이 없다', not [k for k in j if k.startswith('coverage_') and k.endswith('_mpm_pct')], str(sorted(j)))
        chk('R3 기공 · 삼각형 수는 그대로', j.get('porosity_mpm_pct') == 13.7 and j.get('se_surface_tris') == 290528, str(j)[:200])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'\n  {_ok} PASS · {len(_fail)} FAIL')
    return 1 if _fail else 0


if __name__ == '__main__':
    raise SystemExit(main())
