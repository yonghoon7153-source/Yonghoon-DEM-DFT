#!/usr/bin/env python3
"""Nam 2026 (Nature Energy) 실측 복합 양극 이온전도도 세 점 — 우리 σ_ionic 의 외부 검증 점 (방향 · 자릿수만).

목적 (1저자 12-06 밤 GO): 실측 σ_eff 를 f = σ_eff / σ_ref 로 정규화해 온도 · SE 고유값 차이를 지우고,
우리 접촉망 f (LHS 배포 v1.2 · Hertz) 와 **방향과 자릿수만** 견준다.  합격 / 불합격 판정이 아니고
적합도 하지 않는다 — 폼 · 계수 · 문턱을 건드리지 않는다.

입력 (읽기만):
  docs/data/nam2026_sigma_eff_20261206.csv            Nam 2026 세 점 (값마다 출처 · 표지는 CSV 의 source · tag 열)
  docs/data/bazzoun2026_sigma_ionic.csv               Bazzoun 2026 실험 EIS 세 점 + 펠릿 σ
  docs/data/lhs_release_20261006_v12/*_v12.csv        우리 DEM 접촉망 f_ion_hertz (130 + 64 침대)
  docs/data/ps45_r45_network_g2_20261007/network_cases.tsv   우리 ps45 다섯 침대 (참고 점)
  docs/data/ps45_r45_union_20260929/r45_union_summary.tsv    ps45 union 기공 (고체 기준 x 환산)
출력:
  표 (stdout) · 그림 docs/figures/nam2026_sigma_ion_external_check_20261206.png (--svg 이면 .svg 도)

x 축 두 가지:
  (a) φ_SE (전체 부피 = 기공 포함) — Nam 은 기공 정의 둘 (SEM 2D void · 전극 밀도) 을 같이 그린다.
      Bazzoun 은 기공이 기록에 없어 고체 기준 값을 상한으로만 둔다.
  (b) SE / 고체 부피 (기공 제외) — 조성만으로 정해져 기공 정의가 빠진다.
띠 = 같은 x 에서 ±HALF_WIDTH 창 안의 LHS 점 (창 너비는 띠 수치를 계산하기 전에 정함 · LHS 점 목록은
본 뒤라 사전 등록은 아니다 · 감도는 --half-width).

⚠ 정의가 다르다: 실측 f 의 σ_ref = SE 펠릿 σ (입자 접촉 · 입계 · 기공 포함) · 우리 f 의 σ_ref = 입자 내부로
  넣는 σ₀ (Holm 접촉 협착은 망이 따로 셈).  모델 쪽 순수 SE 망 기준이 없다 (τ 결정 ④ · G6 보류) —
  그래서 절대 f 가 아니라 방향 · 자릿수 · 조성 사이 비만 본다.
"""
from __future__ import annotations

import argparse
import csv
import math
import os
import re
import statistics
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAM_CSV = 'docs/data/nam2026_sigma_eff_20261206.csv'
BAZ_CSV = 'docs/data/bazzoun2026_sigma_ionic.csv'
LHS_CSVS = (('LHS', 'docs/data/lhs_release_20261006_v12/lhs_release_20261006_v12.csv'),
            ('LHSx', 'docs/data/lhs_release_20261006_v12/lhsx_release_20261006_v12.csv'))
PS45_NET = 'docs/data/ps45_r45_network_g2_20261007/network_cases.tsv'
PS45_UNION = 'docs/data/ps45_r45_union_20260929/r45_union_summary.tsv'
OUT_PNG = 'docs/figures/nam2026_sigma_ion_external_check_20261206.png'

#: σ_ionic 폼의 고정 문턱 φc_S · φc_P (CLAUDE.md "σ_ionic form FINALIZED") — 웹앱 φ_SE 기준
PHI_C_BAND = (0.195, 0.200)
#: 띠 창 반폭 (x 단위) — 띠 수치 계산 전에 정한 값 (사전 등록 아님) · 감도는 --half-width 로
HALF_WIDTH = 0.03
#: Nam 2026 [인쇄] 상수 — CSV 의 같은 열과 대조한다 (SI Note S1 · SI Fig. S8 캡션)
RHO_AM, RHO_SE, SIGMA_SE_30C = 4.8, 1.82, 2.0


def _path(rel: str) -> str:
    return os.path.join(ROOT, rel)


def _die(msg: str) -> None:
    raise SystemExit('⛔ ' + msg)


# ── 입력 ────────────────────────────────────────────────────────────────────

def load_nam(path: str) -> list[dict]:
    """Nam 세 점을 읽고 [계산] 열을 [인쇄] 열에서 다시 계산해 대조한다 (어긋나면 멈춤)."""
    rows = list(csv.DictReader(open(path, encoding='utf-8')))
    if [r['am_wt'] for r in rows] != ['76', '84', '92']:
        _die(f'{path}: 행이 76 · 84 · 92 wt% 세 개가 아니다')
    out = []
    for r in rows:
        am, se, c = float(r['am_wt']), float(r['se_wt']), float(r['c_wt'])
        if abs(am + se + c - 100.0) > 1e-9:
            _die(f'{path}: {am} wt% 행의 조성 합이 100 이 아니다')
        if (float(r['rho_am']), float(r['rho_se']), float(r['sigma_se_mScm'])) != (RHO_AM, RHO_SE, SIGMA_SE_30C):
            _die(f'{path}: {am} wt% 행의 밀도 · σ_SE 가 [인쇄] 상수와 다르다')
        sig = float(r['sigma_eff_mScm'])
        unc = float(r['sigma_eff_read_unc_mScm'])
        rho_el = float(r['electrode_density_gcm3'])
        void = float(r['porosity_sem_void'])
        vol = am / RHO_AM + (se + c) / RHO_SE            # 탄소 밀도 = SE 밀도로 둠 (원문 없음)
        calc = {
            'f': sig / SIGMA_SE_30C,
            'f_lo': (sig - unc) / SIGMA_SE_30C,
            'f_hi': (sig + unc) / SIGMA_SE_30C,
            'se_solid_vol_frac': (se / RHO_SE) / vol,
            'se_c_solid_vol_frac': ((se + c) / RHO_SE) / vol,
            'rho_theory_gcm3': 100.0 / vol,
            'porosity_density': 1.0 - rho_el * vol / 100.0,
            'phi_se_total_semvoid': (se / RHO_SE) / vol * (1.0 - void),
            'phi_se_total_density': (se / 100.0) * rho_el / RHO_SE,   # 탄소 밀도와 무관
        }
        for k, v in calc.items():
            tol = 6e-5 if k == 'rho_theory_gcm3' else 6e-7
            if abs(float(r[k]) - v) > tol:
                _die(f'{path}: {am} wt% 의 {k} = {r[k]} 인데 다시 계산하면 {v:.7g}')
        d = {k: float(r[k]) for k in calc}
        d.update(am_wt=am, se_wt=se, c_wt=c, sigma_eff=sig, unc=unc,
                 phi_se_sem_area=float(r['phi_se_sem_area']),
                 porosity_sem_void=void, rho_el=rho_el)
        out.append(d)
    return out


_VOL_RE = re.compile(r'\((\d+(?:\.\d+)?):(\d+(?:\.\d+)?) vol\)')


def load_bazzoun(path: str) -> tuple[list[dict], float]:
    """실험 EIS 세 점과 펠릿 σ.  고체 기준 SE vol% 는 note 열의 '(CAM:SE vol)' 에서 읽는다."""
    lines = [ln for ln in open(path, encoding='utf-8') if not ln.startswith('#')]
    rows = list(csv.DictReader(lines))
    exp, pellet = [], []
    for r in rows:
        if r['method'] == 'experiment_EIS':
            m = _VOL_RE.search(r['note'])
            if not m:
                _die(f'{path}: f_CAM {r["f_CAM_wt"]} 행 note 에 "(CAM:SE vol)" 가 없다')
            exp.append({'am_wt': float(r['f_CAM_wt']), 'sigma_eff': float(r['sigma_eff_ion_mScm']),
                        'cam_vol': float(m.group(1)) / 100.0, 'se_solid': float(m.group(2)) / 100.0,
                        'pressure': float(r['pressure_MPa'])})
        elif r['method'] == 'experiment_EIS_bulk':
            pellet.append(float(r['sigma_eff_ion_mScm']))
    if len(exp) != 3 or len(pellet) != 1:
        _die(f'{path}: 실험 3 점 + 펠릿 1 점을 기대했는데 {len(exp)} + {len(pellet)}')
    for e in exp:
        e['f'] = e['sigma_eff'] / pellet[0]
    return sorted(exp, key=lambda e: e['am_wt']), pellet[0]


def load_lhs() -> tuple[list[dict], dict]:
    pts, skipped = [], {}
    for tag, rel in LHS_CSVS:
        for r in csv.DictReader(open(_path(rel), encoding='utf-8')):
            st = r['ion_net_status_hertz']
            f = float(r['f_ion_hertz']) if r['f_ion_hertz'] != '' else None
            if st == 'OK':
                if f is None or not (f > 0) or not math.isfinite(f):
                    _die(f'{rel}: {r["case_id"]} 상태 OK 인데 f = {r["f_ion_hertz"]!r}')
            elif st == 'NOT_PERCOLATING':
                if f != 0.0:
                    _die(f'{rel}: {r["case_id"]} 비관통인데 f = {r["f_ion_hertz"]!r} (0 이어야 함)')
            else:                       # BAND_FALLBACK · NOT_COMPUTED · MODEL_BELOW_… = 띠에 넣지 않는다
                skipped[st] = skipped.get(st, 0) + 1
                continue
            pts.append({'set': tag, 'case_id': r['case_id'], 'am_pct': float(r['am_pct']),
                        'phi': float(r['phi_se_mass_conserving']), 'solid': float(r['se_of_solid_vol']),
                        'f': f, 'status': st, 'target': r['physical_target_status']})
    return pts, skipped


def load_ps45() -> list[dict]:
    union = {r['case']: float(r['porosity_union_exact_pct'])
             for r in csv.DictReader(open(_path(PS45_UNION), encoding='utf-8'), delimiter='\t')}
    out = []
    for r in csv.DictReader(open(_path(PS45_NET), encoding='utf-8'), delimiter='\t'):
        if r['ion_net_status_hertz'] != 'OK':
            _die(f'{PS45_NET}: {r["bed"]} 이온 상태가 OK 가 아니다')
        if r['bed'] not in union:
            _die(f'{PS45_UNION}: {r["bed"]} 의 union 기공이 없다')
        phi = float(r['phi_se_mass_conserving'])
        out.append({'ps': r['P_S'], 'bed': r['bed'], 'phi': phi,
                    'f': phi / float(r['tau2_ion_hertz']),        # f_mc = φ_mc / tau2 (LHS 와 같은 장부)
                    'solid': phi / (1.0 - union[r['bed']] / 100.0)})
    if len(out) != 5:
        _die(f'{PS45_NET}: 다섯 침대를 기대했는데 {len(out)}')
    return out


# ── 띠 ─────────────────────────────────────────────────────────────────────

def band(x0: float, pts: list[dict], key: str, hw: float) -> dict:
    sel = [p for p in pts if abs(p[key] - x0) <= hw]
    pos = sorted(p['f'] for p in sel if p['f'] > 0)
    return {'x': x0, 'n': len(sel), 'n0': len(sel) - len(pos),
            'min': pos[0] if pos else None, 'med': statistics.median(pos) if pos else None,
            'max': pos[-1] if pos else None}


def place(f: float, b: dict) -> str:
    if b['med'] is None:
        return '띠 없음'
    if f < b['min']:
        return f'아래 (최소의 {f / b["min"]:.2f} 배)'
    if f > b['max']:
        return f'위 (최대의 {f / b["max"]:.2f} 배)'
    return '안'


def _fmt(v, nd=4):
    return '—' if v is None else f'{v:.{nd}g}'


def _pad(s: str, w: int) -> str:
    """표 칸 맞춤 — 한글 (동아시아 넓은 글자) 은 두 칸으로 센다."""
    import unicodedata
    n = sum(2 if unicodedata.east_asian_width(ch) in ('W', 'F') else 1 for ch in s)
    return s + ' ' * max(0, w - n)


def report(nam, baz, pellet, lhs, skipped, ps45, hw) -> list[str]:
    L = []
    p = L.append
    n_set = {t: sum(1 for q in lhs if q['set'] == t) for t, _ in LHS_CSVS}
    p(f'LHS v1.2 점: ' + ' · '.join(f'{t} {n}' for t, n in n_set.items())
      + f' · 비관통 (f = 0) {sum(1 for q in lhs if q["f"] == 0)} · 띠에서 뺀 상태 {skipped or "없음"}')
    p(f'창 반폭 = ±{hw:g} (x 단위) · 띠 = 창 안 관통 점 f 의 최소 / 중앙 / 최대')
    p('')
    p('[1] Nam 2026 세 점 (30 °C · DC 분극 · σ_SE = 2.0 mS/cm)')
    p('  AM wt% | σ_eff mS/cm | f (±판독)            | SE/고체 | φ_SE SEM void | φ_SE 밀도 | φ_SE SEM 면적')
    for d in nam:
        p(f'  {d["am_wt"]:>6.0f} | {d["sigma_eff"]:>11.3f} | {d["f"]:.4f} ({d["f_lo"]:.4f}–{d["f_hi"]:.4f}) |'
          f' {d["se_solid_vol_frac"]:.3f}   | {d["phi_se_total_semvoid"]:.3f}         | {d["phi_se_total_density"]:.3f}     |'
          f' {d["phi_se_sem_area"]:.3f}')
    p('')
    p(f'[2] Bazzoun 2026 세 점 (EIS · 400 MPa · 펠릿 σ = {pellet:g} mS/cm · 기공 기록 없음 → 전체 부피 x = 상한)')
    for e in baz:
        p(f'  {e["am_wt"]:>6.0f} | σ_eff {e["sigma_eff"]:.3f} | f {e["f"]:.4f} | SE/고체 {e["se_solid"]:.3f}')
    p('')
    p('[3] 같은 x 의 우리 띠 (LHS v1.2 · Hertz · 130 + 64)')
    hdr = '  점                     | x 정의          |   x   | n (f=0) | 띠 최소 · 중앙 · 최대        | 실측 f | 중앙 대비 | 위치'
    p(hdr)
    rows = []
    for d in nam:
        for lab, key, x in (('SEM void', 'phi', d['phi_se_total_semvoid']),
                            ('전극 밀도', 'phi', d['phi_se_total_density']),
                            ('SEM 면적', 'phi', d['phi_se_sem_area']),
                            ('SE/고체', 'solid', d['se_solid_vol_frac'])):
            b = band(x, lhs, key, hw)
            rows.append((f'Nam {d["am_wt"]:.0f} wt%', lab, d['f'], b))
    for e in baz:
        b = band(e['se_solid'], lhs, 'solid', hw)
        rows.append((f'Bazzoun {e["am_wt"]:.0f} wt%', 'SE/고체', e['f'], b))
    for name, lab, f, b in rows:
        ratio = '—' if b['med'] is None else f'{f / b["med"]:.2f}'
        p(f'  {name:<22} | {_pad(lab, 14)} | {b["x"]:.3f} | {b["n"]:>2} ({b["n0"]:>2}) |'
          f' {_fmt(b["min"])} · {_fmt(b["med"])} · {_fmt(b["max"])} | {f:.4f} | {ratio:>9} | {place(f, b)}')
    p('')
    p('[4] 정규화와 무관한 비 (같은 SE 로 나눈 값끼리 — σ_ref 가 약분된다)')
    f76 = nam[0]['f']
    for key_lab, key, xkey in (('SEM void', 'phi', 'phi_se_total_semvoid'),
                               ('전극 밀도', 'phi', 'phi_se_total_density'),
                               ('SE/고체', 'solid', 'se_solid_vol_frac')):
        b76 = band(nam[0][xkey], lhs, key, hw)['med']
        parts = []
        for d in nam[1:]:
            bm = band(d[xkey], lhs, key, hw)['med']
            mod = '—' if (bm is None or b76 is None) else f'{bm / b76:.3f}'
            parts.append(f'{d["am_wt"]:.0f}/76: 실측 {d["f"] / f76:.3f} · 띠 중앙 {mod}')
        p(f'  Nam · x = {_pad(key_lab, 10)}: ' + ' | '.join(parts))
    bz70 = band(baz[0]['se_solid'], lhs, 'solid', hw)['med']
    parts = []
    for e in baz[1:]:
        bm = band(e['se_solid'], lhs, 'solid', hw)['med']
        parts.append(f'{e["am_wt"]:.0f}/70: 실측 {e["f"] / baz[0]["f"]:.3f} · 띠 중앙 {bm / bz70:.3f}')
    p(f'  Bazzoun · x = {_pad("SE/고체", 6)}: ' + ' | '.join(parts))
    p('')
    p('[5] 방향 — 우리 LHS 130 의 AM wt% 층별 (f 중앙은 관통 점만)')
    for am in sorted({q['am_pct'] for q in lhs if q['set'] == 'LHS'}):
        g = [q for q in lhs if q['set'] == 'LHS' and q['am_pct'] == am]
        pos = [q['f'] for q in g if q['f'] > 0]
        p(f'  AM {am:>4.0f} wt% | n {len(g):>2} | f = 0 {len(g) - len(pos):>2} | φ_mc {min(q["phi"] for q in g):.3f}–'
          f'{max(q["phi"] for q in g):.3f} | f 중앙 {_fmt(statistics.median(pos) if pos else None)}'
          f' (최소 {_fmt(min(pos) if pos else None)} · 최대 {_fmt(max(pos) if pos else None)})')
    gx = [q for q in lhs if q['set'] == 'LHSx']
    p(f'  LHSx (SE-rich, AM {min(q["am_pct"] for q in gx):.0f}–{max(q["am_pct"] for q in gx):.0f} wt%) |'
      f' n {len(gx)} | φ_mc {min(q["phi"] for q in gx):.3f}–{max(q["phi"] for q in gx):.3f} |'
      f' f {min(q["f"] for q in gx):.3f}–{max(q["f"] for q in gx):.3f}')
    mono = all(nam[i]['f'] > nam[i + 1]['f'] for i in range(2)) and all(baz[i]['f'] > baz[i + 1]['f'] for i in range(2))
    p(f'  실측 f 가 AM 증가에 따라 단조 감소: {"예" if mono else "아니오"} (Nam 3 점 · Bazzoun 3 점)')
    p('')
    p('[6] Nam 92 wt% 와 폼 φc (0.195–0.200 · 웹앱 φ 기준)')
    d92 = nam[2]
    for lab, x in (('SEM void', d92['phi_se_total_semvoid']), ('전극 밀도', d92['phi_se_total_density']),
                   ('SEM 면적', d92['phi_se_sem_area'])):
        p(f'  x({lab}) = {x:.3f} → φc 아래 {PHI_C_BAND[0] - x:.3f}–{PHI_C_BAND[1] - x:.3f}')
    b = band(d92['phi_se_total_semvoid'], lhs, 'phi', hw)
    p(f'  같은 창 (SEM void x) 의 LHS: {b["n"]} 점 중 비관통 {b["n0"]} · 관통 {b["n"] - b["n0"]}')
    lo = [q for q in lhs if q['f'] > 0 and q['phi'] < PHI_C_BAND[0]]
    p(f'  LHS 에서 φ_mc < 0.195 인데 관통한 침대: {len(lo)} 개 (φ_mc {min(q["phi"] for q in lo):.3f}–'
      f'{max(q["phi"] for q in lo):.3f})')
    p('')
    p('[7] 참고 — ps45 (우리 DEM · AM 81.6 wt% · AM 9 / 4 µm · SE 1 µm · 300 MPa)')
    for q in ps45:
        p(f'  P:S {q["ps"]:>4} | φ_mc {q["phi"]:.4f} | SE/고체 {q["solid"]:.4f} | f {q["f"]:.4f}')
    q010 = next(q for q in ps45 if q['ps'] == '0:10')
    d84 = nam[1]
    p(f'  Nam 84 wt% (AM-4 4.3 µm · SE-1 1.0 µm) f {d84["f"]:.4f} ↔ ps45 0:10 (AM 4 µm · SE 1 µm) f {q010["f"]:.4f}'
      f' → 비 {d84["f"] / q010["f"]:.2f} (x: Nam 0.251–0.287 · ps45 {q010["phi"]:.3f})')
    return L


# ── 그림 ────────────────────────────────────────────────────────────────────

def make_figure(nam, baz, lhs, ps45, out_png: str, svg: bool) -> None:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    from matplotlib.patches import Patch, Rectangle
    from matplotlib.ticker import FixedLocator, FuncFormatter, LogLocator, NullFormatter

    plt.rcParams.update({
        'font.family': 'sans-serif',
        'font.sans-serif': ['Aptos', 'Arial', 'Liberation Sans', 'DejaVu Sans'],
        'mathtext.fontset': 'dejavusans',
        'font.size': 11,
        'axes.linewidth': 1.2,
        'xtick.major.width': 1.2, 'ytick.major.width': 1.2,
        'xtick.minor.width': 0.8, 'ytick.minor.width': 0.8,
        'xtick.direction': 'out', 'ytick.direction': 'out',
        'svg.fonttype': 'none',
        'svg.hashsalt': 'nam2026',
    })
    C_NAM, C_BAZ, C_PS45 = '#257de0', '#f47230', '#00b894'      # dataviz 기본 1–3 칸 (all-pairs 통과)
    C_LHS, INK, MUTE, C_PHIC = '#9a9a9a', '#191919', '#5f5f5f', '#d4d4d4'
    XMAX, YMIN, YMAX = 0.85, 2e-5, 1.5

    fig = plt.figure(figsize=(11.0, 6.6), dpi=100)
    gs = fig.add_gridspec(2, 2, height_ratios=[7.2, 0.8], hspace=0.07, wspace=0.17,
                          left=0.075, right=0.985, top=0.935, bottom=0.335)
    for col, (key, xlabel, tag) in enumerate(
            (('phi', 'SE volume fraction of electrode, $\\phi_{SE}$ (pores included)', '(a)'),
             ('solid', 'SE share of solid volume (pores excluded)', '(b)'))):
        ax = fig.add_subplot(gs[0, col])
        st = fig.add_subplot(gs[1, col], sharex=ax)
        for a in (ax, st):
            a.spines['top'].set_visible(False)
            a.spines['right'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.tick_params(axis='x', which='both', bottom=False, labelbottom=False)
        ax.set_yscale('log')
        ax.set_ylim(YMIN, YMAX)
        ax.yaxis.set_major_locator(LogLocator(base=10, numticks=8))
        ax.yaxis.set_minor_locator(LogLocator(base=10, subs=(2, 3, 4, 5, 6, 7, 8, 9), numticks=12))
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_xlim(0, XMAX)
        st.set_ylim(0, 1)
        st.set_yticks([])
        st.set_xlim(0, XMAX)
        st.xaxis.set_major_locator(FixedLocator([0, 0.2, 0.4, 0.6, 0.8]))
        st.xaxis.set_major_formatter(FuncFormatter(lambda v, _p: '0' if abs(v) < 1e-12 else f'{v:g}'))
        st.set_xlabel(xlabel, fontsize=12)
        st.set_ylabel('f = 0', rotation=0, ha='right', va='center', fontsize=10.5, labelpad=6)
        # 끊긴 축 표시 — 왼쪽만
        kw = dict(color=INK, lw=1.2, clip_on=False)
        ax.plot((-0.012, 0.012), (-0.010, 0.010), transform=ax.transAxes, **kw)
        r = 7.2 / 0.8
        st.plot((-0.012, 0.012), (1 - 0.010 * r, 1 + 0.010 * r), transform=st.transAxes, **kw)
        ax.text(-0.075, 1.035, tag, transform=ax.transAxes, fontsize=13, fontweight='bold',
                ha='left', va='bottom', color=INK)
        if col == 0:
            ax.set_ylabel('$f = \\sigma_{eff} / \\sigma_{ref}$', fontsize=12.5)
            for a in (ax, st):
                a.axvspan(*PHI_C_BAND, color=C_PHIC, lw=0, zorder=0)

        # 우리 LHS (회색)
        for setname, face in (('LHS', C_LHS), ('LHSx', 'none')):
            g = [q for q in lhs if q['set'] == setname and q['f'] > 0]
            ax.scatter([q[key] for q in g], [q['f'] for q in g], s=16, marker='o',
                       facecolors=face, edgecolors=C_LHS, linewidths=0.9, zorder=2)
        z = [q for q in lhs if q['f'] == 0]
        st.scatter([q[key] for q in z], [0.5] * len(z), s=22, marker='v', facecolors=C_LHS,
                   edgecolors='none', zorder=2)
        # ps45 (참고)
        ax.scatter([q[key] for q in ps45], [q['f'] for q in ps45], s=34, marker='D', facecolors=C_PS45,
                   edgecolors='white', linewidths=0.7, zorder=4)

        # Bazzoun 2026
        bx = [e['se_solid'] for e in baz]
        by = [e['f'] for e in baz]
        if key == 'phi':
            for x, y in zip(bx, by):
                ax.annotate('', xy=(x - 0.032, y), xytext=(x - 0.004, y),
                            arrowprops=dict(arrowstyle='-|>', lw=1.1, color=C_BAZ, mutation_scale=9), zorder=3)
            ax.scatter(bx, by, s=40, marker='s', facecolors='white', edgecolors=C_BAZ, linewidths=1.5, zorder=5)
        else:
            ax.scatter(bx, by, s=40, marker='s', facecolors=C_BAZ, edgecolors='white', linewidths=0.7, zorder=5)

        # Nam 2026
        for d in nam:
            if key == 'phi':
                x1, x2 = d['phi_se_total_density'], d['phi_se_total_semvoid']
                ax.add_patch(Rectangle((x1, d['f_lo']), x2 - x1, d['f_hi'] - d['f_lo'], facecolor=C_NAM,
                                       alpha=0.16, lw=0, zorder=3))
                ax.plot([x1, x2], [d['f'], d['f']], color=C_NAM, lw=1.6, zorder=6)
                ax.scatter([x2], [d['f']], s=46, marker='o', facecolors=C_NAM, edgecolors='white',
                           linewidths=0.8, zorder=7)
                ax.scatter([x1], [d['f']], s=46, marker='o', facecolors='white', edgecolors=C_NAM,
                           linewidths=1.6, zorder=7)
                xr, xlft = x2, x1
            else:
                x = d['se_solid_vol_frac']
                ax.errorbar([x], [d['f']], yerr=[[d['f'] - d['f_lo']], [d['f_hi'] - d['f']]], fmt='o', ms=7,
                            mfc=C_NAM, mec='white', mew=0.8, ecolor=C_NAM, elinewidth=1.4, capsize=3, zorder=7)
                xr = xlft = x
            if d['am_wt'] == 92:      # 왼쪽이 비어 있다 (AM 95 wt% 층은 f ≈ 5e-5)
                ax.text(xlft - 0.014, d['f'], '92 wt%', fontsize=10, color=INK, ha='right', va='center', zorder=8)
            else:                     # 오른쪽 아래가 비어 있다 (같은 x 의 LHS f 최소보다 아래)
                ax.text(xr + 0.012, d['f'] * 0.5, f'{d["am_wt"]:.0f} wt%', fontsize=10, color=INK,
                        ha='left', va='center', zorder=8)

    # 범례 · 각주 (그림 밖)
    h = [
        Line2D([], [], marker='o', ls='-', color=C_NAM, mfc=C_NAM, mec='white', ms=7, lw=1.6,
               label='Nam 2026 exp. (DC polarization, 30 °C): filled = x from SEM 2D void'),
        Line2D([], [], marker='o', ls='-', color=C_NAM, mfc='white', mec=C_NAM, mew=1.6, ms=7, lw=1.6,
               label='Nam 2026 exp.: open = x from electrode density; box = x range × $\\sigma_{eff}$ read ±0.003 mS cm$^{-1}$'),
        Line2D([], [], marker='s', ls='none', mfc=C_BAZ, mec='white', ms=7,
               label='Bazzoun 2026 exp. (EIS, 400 MPa; AM 80 · 75 · 70 wt% left to right); in (a) x = upper bound'),
        Line2D([], [], marker='D', ls='none', mfc=C_PS45, mec='white', ms=6.5,
               label='Our DEM network, ps45 (AM 81.6 wt%; AM 9 / 4 µm, SE 1 µm); lowest = 0:10 (AM 4 µm only)'),
        Line2D([], [], marker='o', ls='none', mfc=C_LHS, mec=C_LHS, ms=5,
               label='Our DEM network (Hertz), LHS v1.2: 130 beds, AM 70–95 wt%'),
        Line2D([], [], marker='o', ls='none', mfc='none', mec=C_LHS, mew=0.9, ms=5,
               label='Our DEM network (Hertz), LHS v1.2: 64 SE-rich beds, AM 30–69 wt%'),
        Line2D([], [], marker='v', ls='none', mfc=C_LHS, mec='none', ms=6,
               label='LHS beds with no spanning SE path (f = 0, lower strip)'),
        Patch(facecolor=C_PHIC, edgecolor='none', label='$\\phi_c$ of our $\\sigma_{ionic}$ form, 0.195–0.200 (webapp $\\phi$ basis)'),
    ]
    fig.legend(handles=h, loc='lower left', bbox_to_anchor=(0.012, 0.088), ncol=2, frameon=False,
               fontsize=9.6, handlelength=2.2, columnspacing=1.6, labelspacing=0.55)
    fig.text(0.012, 0.018,
             '$\\sigma_{ref}$: SE pellet $\\sigma$ for experiments (Nam: 2.0 mS cm$^{-1}$ at 30 °C; Bazzoun: 1.02 mS cm$^{-1}$); '
             'SE particle $\\sigma_0$ for our network (contact constriction counted by the network).\n'
             'The two normalizations differ, so read direction and order of magnitude only (not a pass/fail test, no fit). '
             'Bazzoun (a): porosity not given, arrow = true x is lower.',
             fontsize=9.0, color=MUTE, ha='left', va='bottom', linespacing=1.45)

    os.makedirs(os.path.dirname(out_png), exist_ok=True)
    fig.savefig(out_png, dpi=200, metadata={'Software': None})
    if svg:
        fig.savefig(os.path.splitext(out_png)[0] + '.svg', metadata={'Date': None, 'Creator': None})
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Nam 2026 실측 f 를 우리 LHS 접촉망 f 띠와 견준다 (방향 · 자릿수만).')
    ap.add_argument('--half-width', type=float, default=HALF_WIDTH,
                    help='띠 창 반폭 (x 단위 · 기본 0.03 · 띠 계산 전에 정함 · 사전 등록 아님)')
    ap.add_argument('--out', default=OUT_PNG, help='그림 PNG 경로 (리포 기준 상대 경로 가능)')
    ap.add_argument('--svg', action='store_true', help='같은 이름의 SVG 도 쓴다')
    ap.add_argument('--no-fig', action='store_true', help='표만 찍고 그림은 그리지 않는다')
    a = ap.parse_args(argv)
    if not (0 < a.half_width < 0.2):
        _die('--half-width 는 0 과 0.2 사이')
    nam = load_nam(_path(NAM_CSV))
    baz, pellet = load_bazzoun(_path(BAZ_CSV))
    lhs, skipped = load_lhs()
    ps45 = load_ps45()
    print('\n'.join(report(nam, baz, pellet, lhs, skipped, ps45, a.half_width)))
    if not a.no_fig:
        out = a.out if os.path.isabs(a.out) else _path(a.out)
        make_figure(nam, baz, lhs, ps45, out, a.svg)
        print(f'\n그림: {os.path.relpath(out, ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
