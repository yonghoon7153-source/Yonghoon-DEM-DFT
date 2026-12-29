#!/usr/bin/env python3
"""Kam 2023 공개 원고 (arXiv 2307.00878) 의 벡터 그림에서 '배치' 몫을 직접 읽는다: 그림 13 (HT-Li7PS6 · 실선 − 점선), 그림 7 (α · β-Li3PS4 · 실선 − 점선), 그림 15 (배치 엔트로피의 적분).
python3 -I kamfig.py <preprint.pdf> [--json out.json]   (pdfplumber · numpy)"""
import sys, json, hashlib
import numpy as np, pdfplumber
pdf = pdfplumber.open(sys.argv[1])
H = lambda c: [tuple(p) for p in c['pts']]
def curve(pg, i, ax):
    x0, dx, y0, dy = ax
    P = np.array(H(pdf.pages[pg].curves[i])); T = (P[:, 0] - x0) / dx * 100; V = (y0 - P[:, 1]) / dy
    o = np.argsort(T, kind='stable'); return T[o], V[o]
# 축: (0 K 의 x, 100 K 의 폭, 0 의 y, 1 단위의 높이) — 눈금 선에서
A13 = (222.48, 34.56, 106.26, (226.01 - 86.30) / 14)     # meV/atom · 눈금 86.30 = +2, 226.01 = −12
A7 = (157.05, (406.41 - 157.05) / 8, 146.28, (263.32 - 87.77) / 18)   # 87.77 = +6, 263.32 = −12
A15 = (218.06, (439.13 - 218.06) / 10, 241.79, (241.79 - 90.07) / 0.10)  # meV/K/Li · 90.07 = 0.10
out = {'pdf_sha256': hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest()}
def dump(pg):
    for i, c in enumerate(pdf.pages[pg].curves):
        if len(c['pts']) >= 6: print('  ', pg + 1, i, len(c['pts']), c.get('stroking_color'), c.get('dash'), round(c.get('linewidth') or 0, 2))
if '--list' in sys.argv: [dump(pg) for pg in (24, 17, 26)]

# ── 배치 몫: (실선 − 점선) × 원자 수 (그림 13 · 7) 대 −n ∫ S dT (그림 15) ──
def at(c, T): return np.interp(T, *c)
hd, hs = curve(24, 0, A13), curve(24, 1, A13)
bs, bv = curve(17, 3, A7), curve(17, 4, A7); as_, av = curve(17, 5, A7), curve(17, 6, A7)   # 0 K 에서 γ 보다 3.12 meV/원자 위 (남색) = β · 6.64 위 (주황) = α
S15 = {n: curve(26, i, A15) for n, i in (('α-Li3PS4', 14), ('β-Li3PS4', 0), ('HT-Li7PS6', 27), ('Li7P3S11', 42))}   # 엔트로피가 큰 쪽 = α
def FS(name, T, n):
    t, s = S15[name]; t = np.r_[0, t]; s = np.r_[0 if t[1] > 5 else s[0], s]; g = np.linspace(0, T, 6001); return -n * np.trapezoid(np.interp(g, t, s), g)
print('그림 13 의 0 K 점: 점선 %.2f · 실선 %.2f meV/원자 (LT 대비) · 끝 온도 %.0f K'%(hd[1][0], hs[1][0], hs[0][-1]))
print('HT-Li7PS6 배치 자유 에너지 (meV/식)'); rows = []
for T in (200, 300, 400, 483, 500, 550, 600, 640):
    d13 = 14 * (at(hs, T) - at(hd, T)); d15 = FS('HT-Li7PS6', T, 7); rows.append((T, d13, d15)); print('  %4d K  그림 13 %.0f · 그림 15 적분 %.0f · 차 %.0f' % (T, d13, d15, d13 - d15))
print('0 K 에서 γ 대비 (meV/원자): β %.2f · α %.2f' % (bv[1][0], av[1][0]))
print('β · α-Li3PS4 의 배치 몫, 그리고 h = α 전체 − β (배치 없는 쪽) (meV/식)'); r2 = []
for T in (300, 500, 600, 723, 773, 800, 823, 1000):
    ok = T <= as_[0][-1] + .5; b7, a7 = 8 * (at(bs, T) - at(bv, T)), 8 * (at(as_, T) - at(av, T)) if ok else None
    h = 8 * (at(as_, T) - at(bv, T)) if ok else 8 * (at(av, T) - at(bv, T)) + FS('α-Li3PS4', T, 3)      # 실선이 끝난 뒤에는 점선 + 엔트로피 적분
    r2.append(dict(T=T, C_beta_fig7=b7, C_beta_fig15=FS('β-Li3PS4', T, 3), C_alpha_fig7=a7, C_alpha_fig15=FS('α-Li3PS4', T, 3), h=h, h_from='그림 7 실선' if ok else '점선 + 그림 15'))
    print('  %4d K  β 그림 7 %4.0f · 적분 %4.0f | α 그림 7 %s · 적분 %4.0f | h %4.0f (%s)' % (T, b7, FS('β-Li3PS4', T, 3), '%4.0f' % a7 if ok else '   —', FS('α-Li3PS4', T, 3), h, r2[-1]['h_from']))
out.update(Li3PS4=[{k: round(v, 1) if isinstance(v, float) else v for k, v in r.items()} for r in r2])
out.update(HT_Li7PS6_config_meV_fu=[dict(T=T, fig13=round(a, 1), fig15=round(b, 1)) for T, a, b in rows])
if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False, indent=1)
