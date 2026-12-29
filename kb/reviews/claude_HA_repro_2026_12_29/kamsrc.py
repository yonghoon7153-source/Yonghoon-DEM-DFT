#!/usr/bin/env python3
"""Kam 2023 의 공개 원고 꾸러미 (arXiv 2307.00878 의 원본 파일) 에 든 저자들의 벡터 그림 셋에서 눈금 값 X · C7 · h · g 를 읽는다 — 출판 SI 의 그림 S7 을 거치지 않는 길.
  그림 '230328_li7ps6_f_curves'      HT-Li7PS6 의 자유 에너지 (배치 있음 · 없음) 0 – 1000 K  → C7
  그림 '230703_li3ps4_tot_vib_free_ens'  β · α-Li3PS4 (배치 있음 · 없음), γ 대비                → h 와 β 의 배치 없는 쪽
  그림 '230703_phase_d_lines'        형성 자유 에너지 (Li2S · P2S5 대비) 0 · 700 · 1000 K         → g 와 X
python3 -I kamsrc.py <arXiv 원본 .tar.gz> [--json out.json]     (pdfplumber · numpy)
부호: 반응 Li3PS4 (β) + 2 Li2S → Li7PS6 · X = 14 f(HT, 배치 없음) − 8 f(β, 배치 없음) · C7 = 14 (HT 있음 − 없음) · h = 8 (α 있음 − β 없음) · g = 8 α(있음) − 14 HT(있음) = h − X − C7"""
import sys, io, json, tarfile, hashlib
import numpy as np, pdfplumber
raw = open(sys.argv[1], 'rb').read(); tar = tarfile.open(fileobj=io.BytesIO(raw))
page = lambda n: pdfplumber.open(io.BytesIO(tar.extractfile('figures/' + n + '.pdf').read())).pages[0]
def ticks(p, side):
    """눈금의 자리 (pt) — 축에 붙은 짧은 선"""
    if side == 'x': return sorted({round(l['x0'], 4) for l in p.lines if abs(l['x1'] - l['x0']) < .01 and 2 < abs(l['bottom'] - l['top']) < 5})
    return sorted({round(l['top'], 4) for l in p.lines if abs(l['bottom'] - l['top']) < .01 and 2 < abs(l['x1'] - l['x0']) < 5})
def axis(pos, val):
    a, b = np.polyfit(pos, val, 1); r = np.abs(np.polyval((a, b), pos) - val).max(); assert r < 1e-3 * abs(val[-1] - val[0]), r
    return lambda u: a * np.asarray(u) + b
def pick(p, color, dashed, n):
    q = [c for c in p.curves if len(c['pts']) >= n and np.allclose(c['stroking_color'], color, atol=.01) and bool(c.get('dash') and c['dash'][0]) == dashed]
    assert len(q) == 1, len(q); return np.array([tuple(z) for z in q[0]['pts']])
at = lambda c, T: float(np.interp(T, *c)); out = {'src_sha256': hashlib.sha256(raw).hexdigest()}

# ── HT-Li7PS6 : eV/원자
p = page('230328_li7ps6_f_curves'); X, Y = ticks(p, 'x'), ticks(p, 'y')
fx, fy = axis(X, np.arange(6) * 200.), axis(Y, [-6.5, -6.6, -6.7, -6.8])
c = lambda dashed: (lambda q: (fx(q[:, 0]), fy(q[:, 1])))(pick(p, (1, .549, 0), dashed, 90))
full, vib = c(False), c(True); C7 = lambda T: 14 * (at(full, T) - at(vib, T))
# ── Li3PS4 : γ 대비 meV/원자
p = page('230703_li3ps4_tot_vib_free_ens'); X, Y = ticks(p, 'x'), ticks(p, 'y')
gx, gy = axis(X, np.arange(9) * 100.), axis(Y, 7. - np.arange(20))
d = lambda col, dashed, n: (lambda q: (gx(q[:, 0]), gy(q[:, 1])))(pick(p, col, dashed, n))
bF, bV = d((0, 0, .545), False, 90), d((0, 0, .545), True, 90); aF, aV = d((1, .549, 0), False, 70), d((1, .549, 0), True, 90)
# ── 상평형 그림의 세 판 : 형성 자유 에너지 meV/원자 (표식의 가운데)
p = page('230703_phase_d_lines'); Y = ticks(p, 'y'); py = axis(Y, [0. - 25 * k for k in range(len(Y))])
frames = sorted({round(l['x0'], 3) for l in p.lines if abs(l['x1'] - l['x0']) < .01 and abs(l['bottom'] - l['top']) > 200})
seg = [l for l in p.lines if l.get('linewidth') == 1.5 and not (l.get('dash') and l['dash'][0]) and abs(l['bottom'] - l['top']) > 20]
panel = {}
for T, x0, x1 in zip((0, 700, 1000), frames[0::2], frames[1::2]):
    pts = sorted({(round(x, 2), round(y, 3)) for l in seg if x0 < l['x0'] < x1 for x, y in l['pts']})
    star = []
    for m in [*p.curves, *p.rects]:
        xs, ys = [q[0] for q in m['pts']], [q[1] for q in m['pts']]
        if x0 < min(xs) and max(xs) < x1 and max(xs) - min(xs) < 9 and max(ys) - min(ys) < 9: star.append(((min(xs) + max(xs)) / 2, ys, m.get('non_stroking_color')))
    panel[T] = (pts, star)
if '--list' in sys.argv:
    for T, (pts, star) in panel.items(): print(T, 'K 선의 점', [(x, round(float(py(y)), 2)) for x, y in pts]); [print('   표식', round(x, 2), [round(float(py(v)), 2) for v in (min(y), max(y))], len(y), col) for x, y, col in star]
def f(T, x, k):
    """판 T 의 조성 x (Li2S 0 → P2S5 1) 에 있는 k 번째로 낮은 표식 (meV/원자). 표식의 가운데 = 점 하나짜리 곡선"""
    pts, star = panel[T]; a = min(z[0] for z in star); b = max(z[0] for z in star)
    v = sorted({round(float(py(z[1][0])), 3) for z in star if len(z[1]) == 1 and abs((z[0] - a) / (b - a) - x) < .02}); return v[k]
a, b = min(z[0] for z in panel[0][1]), max(z[0] for z in panel[0][1])
xs = sorted({round((z[0] - a) / (b - a), 3) for z in panel[0][1]}); xU, xB = xs[1], xs[2]; out['가로축의 자리 (Li2S · Li7PS6 · Li3PS4 · Li7P3S11 · P2S5)'] = xs
P = {T: dict(alpha=f(T, xB, {0: 2, 700: 0, 1000: 0}[T]), beta=f(T, xB, 1), gamma=f(T, xB, {0: 0, 700: 2, 1000: 2}[T]), HT=f(T, xU, {0: 1, 700: 0, 1000: 0}[T]), LT=f(T, xU, {0: 0, 700: 1, 1000: 1}[T])) for T in panel}
out['형성_자유에너지_meV_원자'] = P
rows = {}
for T, q in P.items():
    bv = q['gamma'] + at(bV, T)                                    # β 의 배치 없는 쪽 = γ + (β 없음 − γ)
    r = dict(C7=C7(T), h=8e-3 * (q['alpha'] - bv), g=8e-3 * q['alpha'] - 14e-3 * q['HT'], X=14e-3 * q['HT'] - C7(T) - 8e-3 * bv)
    r['닫힘 g − (h − X − C7)'] = r['g'] - (r['h'] - r['X'] - r['C7'])
    r['β 있음 (판) − (그림 7)'] = (q['beta'] - q['gamma']) - at(bF, T)
    rows[T] = {k: round(v, 4) for k, v in r.items()}
out['세_온도'] = rows
# 723 · 823 K : C7 과 (α 가 그려진 데까지의) h 는 곡선에서 바로. X 는 0 · 700 · 1000 K 의 세 값과 저온에서 평평한 꼴 (0 K 의 기울기 0) 을 지나는 삼차식
xk = np.array([0, 700, 1000.]); A = np.array([[1, t ** 2, t ** 3] for t in xk]); co = np.linalg.solve(A, [rows[int(t)]['X'] for t in xk])
line = lambda T: rows[700]['X'] + (rows[1000]['X'] - rows[700]['X']) * (T - 700) / 300
# α 의 배치 있는 쪽은 그림의 가장자리 (792 K) 까지만 그려져 있다. 100 K 마다 꺾이는 곧은 선이라 800 K 는 마지막 토막을 이어서, 823 K 는 800 과 1000 K (판의 값) 사이로 낸다
Ta, Va = aF; k = Ta > 701; al = np.polyfit(Ta[k], Va[k], 1); out['α 마지막 토막의 곧음 (meV/원자)'] = round(float(np.abs(np.polyval(al, Ta[k]) - Va[k]).max()), 4)
h800 = 8e-3 * (float(np.polyval(al, 800)) - at(bV, 800)); co_h = np.polyfit([700, 800, 1000], [rows[700]['h'], h800, rows[1000]['h']], 2); h_ = lambda T: float(np.polyval(co_h, T)) if T > 800 else 8e-3 * (at(aF, T) - at(bV, T))
out['723_823'] = {T: dict(C7=round(C7(T), 4), h=round(h_(T), 4), X_삼차식=round(float(co @ [1, T ** 2, T ** 3]), 4), X_곧은_금=round(line(T), 4), g=round(h_(T) - C7(T) - line(T), 4)) for T in (723, 823)}
# 출판 SI 그림 S7 의 값 (Codex 가 읽은 좌표 · 700 K 는 그 좌표에서 바로)
s7 = lambda y: (-60 - (y - 123.34592) * 10 / 11.93869) / 1000
Y7 = {11: (209.252178, 237.03508), 22: (209.252178, 234.78127), 23: (205.037694, 243.552806), 46: (124.66865, 165.608498), 57: (124.755033, 143.639652)}
S7 = {T: dict(X=14 * s7(Y7[57][i]) - 8 * s7(Y7[22][i]), C7=14 * (s7(Y7[46][i]) - s7(Y7[57][i])), h=8 * (s7(Y7[23][i]) - s7(Y7[22][i])), g=8 * s7(Y7[23][i]) - 14 * s7(Y7[46][i])) for i, T in enumerate((0, 700))}
out['S7_과의_차'] = {T: {k: round(rows[T][k] - v, 4) for k, v in S7[T].items()} for T in S7}
AM = {0: dict(X=.199), 723: dict(X=.1465, C7=-.2723, h=-.0659, g=.0599), 823: dict(X=.1370, C7=-.3411, h=-.0954, g=.1087)}      # 개정 1 ㄱ 의 표
out['개정1_표와의_차'] = {0: dict(X=round(rows[0]['X'] - .199, 4)), **{T: {k: round(out['723_823'][T][q] - AM[T][k], 4) for k, q in (('X', 'X_삼차식'), ('C7', 'C7'), ('h', 'h'), ('g', 'g'))} for T in (723, 823)}}
out['가장 큰 차 (eV)'] = max(abs(v) for q in (*out['S7_과의_차'].values(), *out['개정1_표와의_차'].values()) for v in q.values())
print(json.dumps(out, ensure_ascii=False, indent=1))
if '--json' in sys.argv: json.dump(out, open(sys.argv[sys.argv.index('--json') + 1], 'w'), ensure_ascii=False, indent=1)
