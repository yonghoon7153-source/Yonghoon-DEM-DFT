#!/usr/bin/env python3
"""단계 ③ 누름 곡선의 모양 — loading_shape.md 의 '읽는 법' 그대로.  python3 loading_shape.py [curves.csv] · --check = 지어낸 곡선으로 셈을 확인"""
import csv, sys, os, math
P = (50, 100, 150, 200, 250, 300)                      # MPa
HELD = {'Faka 40 µm': (77.8, 83.2, 87.1), 'Faka 20 µm': (75.0, 81.0, 84.0), 'Faka 11 µm': (69.2, 74.0, 77.5), 'Faka 4 µm': (61.9, 68.5, 73.7),
        'Miss': (100 - 15.79, 100 - 9.92, 100 - 7.55), 'Lee': (71.0, 79.0, 85.1)}    # 누른 채 · 상대 밀도 % (100 · 200 · 300 MPa)
BAND = {100: (min(a / c for a, b, c in HELD.values()), max(a / c for a, b, c in HELD.values())),
        200: (min(b / c for a, b, c in HELD.values()), max(b / c for a, b, c in HELD.values()))}

def mean11(v):
    n = len(v); return [sum(v[max(0, i - 5):i + 6]) / len(v[max(0, i - 5):i + 6]) for i in range(n)]

def read(rows):
    """rows = 한 런의 줄 (걸음 차례).  → {압력: 밀도}, 유지 끝의 밀도, 300 MPa 를 넘은 줄의 단계"""
    p = mean11([500 * (float(r['p_lid_gpa']) + float(r['p_floor_gpa'])) for r in rows]); d = [1 - share(r['porosity']) for r in rows]
    got = {}
    for x in P:
        i = next((k for k, v in enumerate(p) if v >= x), None)
        got[x] = None if i is None else d[i]
    if got[300] is None:                                # 이동 평균은 300 에 못 미칠 수 있다 (유지는 300 언저리) → 유지의 첫 줄
        got[300] = next(d[k] for k, r in enumerate(rows) if r['phase'] == 'hold')
    return got, d[-1]

def share(x):                                          # 기공이 % 로 적혔으면 몫으로
    x = float(x); return x / 100 if x > 1 else x

def verdict(lo_hi):
    out = {}
    for x, (a, b) in lo_hi.items():
        lo, hi = BAND[x]; out[x] = '안' if b >= lo and a <= hi else ('너무 성김' if b < lo else '너무 촘촘함')
    return out

def table(path):
    runs = {}
    for r in csv.DictReader(open(path)): runs.setdefault(r['run'], []).append(r)
    res = {}
    for k, rows in runs.items():
        got, end = read(rows); res[k] = dict(density={x: got[x] for x in P}, end=end, over_end={x: got[x] / end for x in P}, over_first={x: got[x] / got[300] for x in P}, rows=len(rows))
    return res

def check():
    rows = []                                          # 밀도 = 0.6 + 0.001·P (P MPa 까지 곧게) → R(100) = 0.70/0.90
    for i in range(601): rows.append(dict(p_lid_gpa=i * .5 / 1000, p_floor_gpa=i * .5 / 1000, porosity=1 - (.6 + .001 * i * .5), phase='press'))
    for i in range(50): rows.append(dict(p_lid_gpa=.3, p_floor_gpa=.3, porosity=1 - (.9 + .02 * (i + 1) / 50), phase='hold'))
    got, end = read(rows); assert abs(got[100] - .70) < 1e-9 and abs(got[200] - .80) < 1e-9 and abs(end - .92) < 1e-12, (got, end)
    assert abs(got[300] - .90) < 3e-3
    assert verdict({100: (.80, .82), 200: (.95, .96)}) == {100: '너무 성김', 200: '안'} and verdict({100: (.95, .96), 200: (.98, .99)}) == {100: '너무 촘촘함', 200: '너무 촘촘함'}
    assert [round(v, 3) for v in BAND[100] + BAND[200]] == [.834, .911, .928, .974]
    assert share('22.4') == .22399999999999998 or abs(share('22.4') - .224) < 1e-12
    print('셈 확인 끝')

if __name__ == '__main__':
    if '--check' in sys.argv: check(); sys.exit()
    here = os.path.dirname(os.path.abspath(__file__)); res = table(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, 'curves_thinned.csv'))
    print('밀도 (1 − 전체 기공) · 압력 MPa'); print('런'.ljust(12), *[f'{x:>7}' for x in P], '  유지 끝')
    for k, r in res.items(): print(k.ljust(12), *[f"{r['density'][x]:7.4f}" for x in P], f"  {r['end']:.4f}")
    lh = {}
    for x in (100, 200):
        a = [r['over_end'][x] for r in res.values()]; b = [r['over_first'][x] for r in res.values()]; ma, mb = sum(a) / len(a), sum(b) / len(b); lh[x] = (ma, mb)
        print(f'R({x}) = {ma:.3f} (유지 끝으로 나눔 · 침대마다 {min(a):.3f}–{max(a):.3f}) … {mb:.3f} (300 을 처음 넘은 때로 나눔 · {min(b):.3f}–{max(b):.3f}) · 문헌 {BAND[x][0]:.3f}–{BAND[x][1]:.3f}')
    print('판정', verdict(lh))
