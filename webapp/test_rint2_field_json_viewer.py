#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Rint ② 새 모델 JSON 을 웹앱 뷰어가 그림과 같은 값 · 같은 컬러바 규약으로 그리는가 (2026-11-30 · 1저자 11-30 밤
"웹앱 그림 그리는것만 Rint 등 잘 그리는걸로" · 시험 먼저).

합성 침대 넷 — 전자 SBE (F2 · 면 접합) · 전자 DBE (FC · 모서리 접합) · 이온 SBE · DBE (SE · SDCP · 빈 곳 임의 격자 · 같은 모양) — 를
scripts/rint2_current_density_figure.py 로 읽어 payload 꼴 JSON 과 그림 (render_figure) 을 만들고, 뷰어 webapp/static/js/viewer3d.js 의
그리는 문장 (단일 필드 화면 · ⚖ 비교 buildField · 공동 척도 · 컬러바 · 표지) 을 그대로 잘라 node 로 돌린다 (THREE · DOM 없이 색 값 ·
눈금 · 표지만).  두 채널 다 σ 순서와 p99.8 (j_top) 순서가 반대인 짝이다 (09-22 이온 실측 꼴 · SELF-207 = PV3R-P203 을 끝에서 끝까지).

  R0  전제 — 두 채널 짝 모두 σ 큰 침대 ≠ j_top 큰 침대 (옛 σ 규칙이면 기준이 틀린 짝)
  R1  JSON 넷 — 두 화면이 읽는 키 (필드 [x,y,z,v] · step3.field_scale_* · percentile_basis full_field · σ = 읽은 해)
  R2  단일 화면 — 분모 1 (다시 나누지 않음) · 점 t = min(1, v)^1.6 · 천장 침대 점 t = 그림 셀 t (≤ 1.2e-4 = JSON v 4 자리 몫)
  R3  ⚖ 비교 (p998 공동) — 기준 = 그림 천장 침대 · 그 k = 1 · 점 t = 그림 셀 t (천장 ≤ 1.2e-4 · 다른 침대 ≤ 2e-3 = j_top 4 자리
      반올림 몫) · 천장 침대는 단일 = 비교 (비트)
  R4  컬러바 — 비교 cbarSpec = jet · γ 1.6 · 눈금 _focusTicks(fscT) = 그림 눈금 (글자 같음 · 위치 ≤ 1e-12) · 부제 'p99.8-max (case X)'
      (X = 그림 천장 침대) · 단일 화면 범례 fsc = 그 침대 JSON field_scale (자기 focus_top = 막대 끝)
  R5  표지 — 두 화면이 부르는 _fieldSourceNote(JSON field_scale) = 출처 · 셀 |J| 범위 문구 · 단면마다 부호 · 절대 몫 (JSON 값 · 뷰어
      글자 규칙) · 모든 단면 최대 · 출처 블록 (침대 · 킷 · env 덮어쓰기)
  S   자리 (정적) — 단일 화면 색 = jetColor(gam(p[3])) · 비교 색 = jetColor(gam2(p[3] * kS)) (여기서 돌린 t 가 칠하는 그 t)

  python3 webapp/test_rint2_field_json_viewer.py      # 종료코드 0 = PASS
"""
import json
import math
import os
import shutil
import sys
import tempfile
from decimal import ROUND_HALF_UP, Decimal

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, 'scripts')
VIEWER_JS = os.path.join(HERE, 'static', 'js', 'viewer3d.js')
sys.path.insert(0, HERE)
sys.path.insert(0, SCRIPTS)
from test_closed_param_labels import js_fn, run_node                   # noqa: E402
from test_field_joint_ref_source import block, stmt                    # noqa: E402  (같은 자르기 도구)
import test_rint2_current_density_figure as T                          # noqa: E402  (합성 침대 픽스처 · 같은 생산 풀이)

M = T.M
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


def js_tofixed1(x):
    """JS Number.prototype.toFixed(1) — 정확한 이진 값의 반 올림 (음수 = 크기)."""
    return str(Decimal(float(x)).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def js_pct(v, signed):
    """뷰어 _fieldSourceNote 의 몫 글자 규칙 (없음 · 비유한 = — · |100 v| < 0.05 = 0 · 부호 몫 양수 = +)."""
    if v is None or not math.isfinite(float(v)):
        return '—'
    y = 100.0 * float(v)
    if abs(y) < 0.05:
        y = 0.0
    return ('+' if signed and y > 0 else '') + js_tofixed1(y) + '%'


ION_SHAPE, ION_H = (8, 8, 12), 0.25


def ion_bed(seed):
    rng = np.random.default_rng(seed)
    r = rng.random(ION_SHAPE)
    sid = np.full(ION_SHAPE, 6, np.int8)
    sid[r < 0.20] = 5
    sid[r > 0.88] = 0
    return sid


def make_beds(tmp):
    """→ {채널: {침대: (reading, JSON, 출처)}} · 그림 {채널: render_figure 반환}."""
    beds = {'electronic': {}, 'ionic': {}}
    _, beds_e_sbe, _ = T.e_read(T.TCJ.F2, T.TCJ.F2_N)
    _, beds_e_dbe, _ = T.e_read(T.FC, T.FC_N)
    tab = T.S3.ionic_sigma_table(0.001, 0.003)
    rd_i = {}
    for bed, seed in (('SBE', 12), ('DBE', 13)):
        sid = ion_bed(seed)
        rd_i[bed] = T.quiet(M.read_ionic, T.i_cap(sid, tab, ION_H, T.i_solve(sid, tab, ION_H)))
    envs = {'SBE': [], 'DBE': ['SIGMA_SDCP_OVERRIDE=256.6']}
    figs = {}
    for ch, pair in (('electronic', {'SBE': beds_e_sbe, 'DBE': beds_e_dbe}), ('ionic', rd_i)):
        bundles = []
        for bed in ('SBE', 'DBE'):
            kit = os.path.join(tmp, f'kit_{bed}')
            os.makedirs(kit, exist_ok=True)
            prov = M.parse_provenance(bed, ch, kit, envs[bed], ['--rj', '2000'], tmp)
            rd = pair[bed]
            data = json.loads(json.dumps(M.payload_json(rd, base=None, label=bed, provenance=prov)))
            beds[ch][bed] = (rd, data, prov)
            bundles.append(M.section_bundle(rd, bed, provenance=prov))
        figs[ch] = M.render_figure(bundles[0], bundles[1], os.path.join(tmp, f'fig_{ch}'))
    return beds, figs


_SINGLE_START = "if (mode === 'je_field' || mode === 'ji_field' || mode === 'kt_field' || mode === 'jt_field') {"
_SINGLE_STMTS = ('const ionic = ', 'const thermal = ', 'const joule = ', 'const fld = ', 'const mm = ', 'const s3 = ', 'const jv = ',
                 'const _fsv = ', 'const _genv = ', 'const hi = ', 'const gam = ')
_LEGEND_STMTS = ('const fsc = (joule || thermal) ? null', 'const fmtP = ')
_CMP_START = "} else if (mode === 'je_field' || mode === 'ji_field') {"
_CMP_STMTS = ('const sgA = ', 'const sgB = ', 'const _fjA = ', 'const _fjB = ', 'const is1C = ', 'const isP = ', 'const _met = ',
              'const mA2 = ', 'const smx = ', 'const sref = ', 'const kA2 = ', 'const fA3 = ', 'const fB3 = ', 'const fscT = ')
_BF_STMTS = ('const kS = ', 'const fldp = ', 'const jv2 = ', 'const _s3f = ', 'const _fsf = ', 'const hi2 = ', 'const gam2 = ')


def harness(src):
    sv_full = block(src, _SINGLE_START, 'id="fld-backbone"')
    sv = block(src, _SINGLE_START, 'const g = new THREE.BufferGeometry();')
    modal = src[src.index('export async function showLabCompareModal('):]
    cmp_blk = block(src, _CMP_START, "} else if (mode === 'je') {")
    bf = block(src, 'function buildField(', 'const gg = new THREE.BufferGeometry();')
    tops = '\n'.join([js_fn(src, 'jetColor'), 'const FOCUS_MAX_TICKS = 8;', js_fn(src, '_focusTicks'), js_fn(src, '_fieldColorDenom'),
                      js_fn(src, 'jeEscH')] + ([js_fn(src, '_fieldSourceNote')] if 'function _fieldSourceNote(' in src else
                                                ['function _fieldSourceNote(fsc) { return ""; }']))
    single = ('function single(data, mode) {\n  const state = { data };\n'
              + '\n'.join(stmt(sv, s) for s in _SINGLE_STMTS) + '\n'
              + '\n'.join(stmt(sv_full, s) for s in _LEGEND_STMTS) + '\n'
              '  return { hi, t: fld.map(p => gam(p[3])), fsc, top: fsc ? "×" + fmtP(fsc.focus_top) : null,\n'
              '           note: _fieldSourceNote(fsc) };\n}\n')
    bfun = ('function bfT(payload, ionic, scaleK) {\n' + '\n'.join(stmt(bf, s) for s in _BF_STMTS) + '\n'
            '  return { hi2, t: fldp.map(p => gam2(p[3] * kS)) };\n}\n')
    compare = ('function compare(A, B, ionic, refSel) {\n  const jointOn = true;\n  let cbarSpec = null;\n'
               + stmt(modal, 'const mmA = ') + '\n' + stmt(modal, 'const sA = ') + '\n'
               + '\n'.join(stmt(cmp_blk, s) for s in _CMP_STMTS) + '\n'
               + block(cmp_blk, 'let subT;', 'cbarSpec = {') + '\n' + stmt(cmp_blk, 'cbarSpec = {') + '\n'
               '  const ref = (fscT && fscT === fA3) ? "A" : (fscT && fscT === fB3) ? "B" : null;\n'
               '  const a = bfT(A, ionic, kA2), b = bfT(B, ionic, kB2);\n'
               '  return { ref, kA2, kB2, tA: a.t, tB: b.t, hiA: a.hi2, hiB: b.hi2, cbar: cbarSpec, subT: subT || null,\n'
               '           noteA: _fieldSourceNote(fA3), noteB: _fieldSourceNote(fB3) };\n}\n')
    return tops + '\n' + single + bfun + compare, sv_full, bf


def fig_t(rd, data, ch, ceiling):
    """그림이 같은 셀에 칠하는 t = min(1, J / 천장)^1.6 (J = 셀 |J| A cm⁻² @ ΔV 1 V)."""
    vox = rd['vox']
    voxcm = vox * 1e-4
    pts = data['electronic_field' if ch == 'electronic' else 'ionic_field']
    out = []
    for p in pts:
        i, j, k = (int(math.floor(c / vox)) for c in p[:3])
        J = float(rd['jmag'][i, j, k]) / voxcm
        out.append(min(1.0, J / ceiling) ** 1.6)
    return out


def main():
    src = open(VIEWER_JS, encoding='utf-8').read()
    tmp = tempfile.mkdtemp(prefix='r2fv_')
    try:
        beds, figs = T.quiet(make_beds, tmp)
        code, sv_full, bf = harness(src)
        payload = {ch: {bed: beds[ch][bed][1] for bed in ('SBE', 'DBE')} for ch in beds}
        script = code + ('const P = %s;\nconst out = {};\n'
                         'for (const ch of ["electronic", "ionic"]) {\n'
                         '  const mode = ch === "ionic" ? "ji_field" : "je_field";\n'
                         '  out[ch] = { SBE: single(P[ch].SBE, mode), DBE: single(P[ch].DBE, mode),\n'
                         '              cmp: compare(P[ch].SBE, P[ch].DBE, ch === "ionic", "p998") };\n'
                         '}\nconsole.log(JSON.stringify(out));\n') % json.dumps(payload, ensure_ascii=False)
        r = run_node(script) or {}

        # ── R0 전제 ──
        inv = {}
        for ch in ('electronic', 'ionic'):
            sg = {bed: beds[ch][bed][0]['sigma_eff'] for bed in ('SBE', 'DBE')}
            jt = {bed: beds[ch][bed][1]['mpm_metrics']['step3'][M_FS[ch]]['j_top_A_cm2_per_V'] for bed in ('SBE', 'DBE')}
            inv[ch] = (max(sg, key=sg.get) != max(jt, key=jt.get), sg, jt)
        chk('R0 전제 — 두 채널 짝 모두 σ 큰 침대 ≠ j_top 큰 침대 (옛 σ 규칙이면 기준이 틀린 짝)', all(v[0] for v in inv.values()), f'{inv}')

        # ── R1 JSON 키 ──
        bad = []
        for ch in ('electronic', 'ionic'):
            for bed in ('SBE', 'DBE'):
                rd, data, _p = beds[ch][bed]
                fld = data.get(M_FLD[ch]) or []
                s3d = (data.get('mpm_metrics') or {}).get('step3') or {}
                fs = s3d.get(M_FS[ch]) or {}
                ok = (data.get('kind') == 'mpm' and len(fld) > 0 and all(len(p) == 4 for p in fld)
                      and fs.get('percentile_basis') == 'full_field' and s3d.get(M_SG[ch]) == rd['sigma_eff'])
                if not ok:
                    bad.append((ch, bed))
        chk('R1 JSON 넷 — 필드 [x,y,z,v] · step3.field_scale_* (percentile_basis full_field) · σ = 읽은 해', not bad, f'{bad}')

        # ── R2 단일 화면 ──
        bad, worst = [], 0.0
        for ch in ('electronic', 'ionic'):
            fig = figs[ch]
            for bed in ('SBE', 'DBE'):
                o = (r.get(ch) or {}).get(bed) or {}
                rd, data, _p = beds[ch][bed]
                vs = [p[3] for p in data[M_FLD[ch]]]
                t = o.get('t') or []
                if o.get('hi') != 1 or len(t) != len(vs) or any(abs(a - min(1.0, v) ** 1.6) > 1e-15 for a, v in zip(t, vs)):
                    bad.append((ch, bed, 'denom', o.get('hi')))
                if bed == fig['ref_label'] and t:
                    ft = fig_t(rd, data, ch, fig['ceiling_A_cm2'])
                    d = max(abs(a - b) for a, b in zip(t, ft))
                    worst = max(worst, d)
                    if d > 1.2e-4:
                        bad.append((ch, bed, 'fig', d))
        chk('R2 단일 화면 — 분모 1 · 점 t = min(1, v)^1.6 · 천장 침대 점 t = 그림 셀 t (≤ 1.2e-4)', not bad and r != {},
            f'{bad} 최대 차 {worst:.2e}')

        # ── R3 ⚖ 비교 ──
        bad, worst = [], {}
        for ch in ('electronic', 'ionic'):
            fig = figs[ch]
            c = (r.get(ch) or {}).get('cmp') or {}
            refAB = 'A' if fig['ref_label'] == 'SBE' else 'B'
            if c.get('ref') != refAB or c.get('k' + refAB + '2') != 1:
                bad.append((ch, 'ref', c.get('ref'), refAB, c.get('kA2'), c.get('kB2')))
            for side, bed in (('A', 'SBE'), ('B', 'DBE')):
                rd, data, _p = beds[ch][bed]
                t = c.get('t' + side) or []
                ft = fig_t(rd, data, ch, fig['ceiling_A_cm2'])
                if len(t) != len(ft) or not t:
                    bad.append((ch, bed, 'len'))
                    continue
                d = max(abs(a - b) for a, b in zip(t, ft))
                worst[(ch, bed)] = d
                if d > (1.2e-4 if bed == fig['ref_label'] else 2e-3):
                    bad.append((ch, bed, 'fig', d))
                if bed == fig['ref_label'] and t != ((r.get(ch) or {}).get(bed) or {}).get('t'):
                    bad.append((ch, bed, 'single≠cmp'))
        chk('R3 ⚖ 비교 p998 — 기준 = 그림 천장 침대 · k = 1 · 점 t = 그림 셀 t (천장 ≤ 1.2e-4 · 다른 침대 ≤ 2e-3) · 천장 단일 = 비교',
            not bad and r != {}, f"{bad} 최대 차 {({k: f'{v:.1e}' for k, v in worst.items()})}")

        # ── R4 컬러바 ──
        bad = []
        for ch in ('electronic', 'ionic'):
            fig = figs[ch]
            c = (r.get(ch) or {}).get('cmp') or {}
            cb = c.get('cbar') or {}
            ticks = cb.get('ticks') or []
            ft = fig['ticks'] or []
            same = (len(ticks) == len(ft) and all(a.get('label') == b['label'] and abs(a.get('p', -9) - b['p']) <= 1e-12
                                                  for a, b in zip(ticks, ft)))
            refAB = 'A' if fig['ref_label'] == 'SBE' else 'B'
            if not (cb.get('map') == 'jet' and cb.get('gamma') == 1.6 and same and f'p99.8-max (case {refAB})' in (c.get('subT') or '')):
                bad.append((ch, cb.get('map'), cb.get('gamma'), ticks[-1:] if ticks else None, ft[-1:], c.get('subT')))
            for bed in ('SBE', 'DBE'):
                o = (r.get(ch) or {}).get(bed) or {}
                fs = beds[ch][bed][1]['mpm_metrics']['step3'][M_FS[ch]]
                if (o.get('fsc') or {}).get('focus_top') != fs['focus_top'] or not str(o.get('top') or '').startswith('×'):
                    bad.append((ch, bed, 'single fsc', o.get('top')))
        chk('R4 컬러바 — 비교 = jet · γ 1.6 · 눈금 _focusTicks(fscT) = 그림 눈금 (글자 · 위치) · 부제 p99.8-max (그림 천장 침대) · '
            '단일 범례 fsc = 그 침대 JSON', not bad and r != {}, f'{bad}')

        # ── R5 표지 ──
        bad = []
        for ch in ('electronic', 'ionic'):
            c = (r.get(ch) or {}).get('cmp') or {}
            for side, bed in (('A', 'SBE'), ('B', 'DBE')):
                rd, data, prov = beds[ch][bed]
                fs = data['mpm_metrics']['step3'][M_FS[ch]]
                nj = fs.get('nonface_junction_share') or {}
                want = [fs['field_source'], '셀 |J| 는 복셀 면 및 면-인접 접합만 포함']
                want += [f"{s['label']} 부호 {js_pct(s['signed'], True)} · 절대 {js_pct(s['abs'], False)}" for s in nj.get('sections') or []]
                want += [f"모든 단면 최대 |부호| {js_pct(nj.get('max_abs_signed_all_planes'), False)} · 절대 "
                         f"{js_pct(nj.get('max_abs_all_planes'), False)}"]
                want += [f'침대 <b>{bed}</b>', f"킷 kit_{bed}",
                         ('env SIGMA_SDCP_OVERRIDE=256.6' if prov['env_overrides'] else 'env 덮어쓰기 없음')]
                for nm, note in (('단일', ((r.get(ch) or {}).get(bed) or {}).get('note') or ''), ('비교', c.get('note' + side) or '')):
                    miss = [w for w in want if w not in note]
                    if miss:
                        bad.append((ch, bed, nm, miss[:3]))
        chk('R5 표지 — 두 화면 _fieldSourceNote = 출처 · 셀 |J| 범위 문구 · 단면마다 부호 · 절대 몫 (JSON 값) · 모든 단면 최대 · '
            '출처 블록 (침대 · 킷 · env)', not bad and r != {}, f'{bad[:4]}')

        # ── S 자리 ──
        chk('S1 단일 화면 색 = jetColor(gam(p[3])) · 비교 색 = jetColor(gam2(p[3] * kS))',
            'c.setHex(jetColor(gam(p[3])));' in sv_full and 'c.setHex(jetColor(gam2(p[3] * kS)));' in bf)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f'\n{_ok} PASS · {len(_fail)} FAIL' + (f' — {", ".join(_fail)}' if _fail else ''))
    return 1 if _fail else 0


M_FLD = {'electronic': 'electronic_field', 'ionic': 'ionic_field'}
M_FS = {'electronic': 'field_scale_e', 'ionic': 'field_scale_ion'}
M_SG = {'electronic': 'sigma_e_eff_S_cm', 'ionic': 'sigma_ion_eff_S_cm'}

if __name__ == '__main__':
    sys.exit(main())
