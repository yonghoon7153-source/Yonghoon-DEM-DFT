#!/usr/bin/env python3
"""Arithmetic check of the R1_B3 readout (job 436522) and the r = 0.10 row of the map.  Reads files only; opens no dump.

DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT
1. every share is a whole number of SE (99,158) summed over 100 frames; every per-AM number a whole number of contacts over 134 or 708 AM
2. attached to AM_P or AM_S <= sum of the two; contacts per AM x AM count >= SE that touch that AM kind
3. the C - U and U - N0 numbers and their coordinate ranges follow from the arm numbers
4. N0 is the N0 receipt; the earlier two cells are the pointed-to files (sha256), their numbers copied, nothing recomputed from frames
"""
import hashlib, json, sys
from fractions import Fraction as F
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else HERE.parents[2]
N_SE, N_P, N_S, FR = 99158, 134, 708, 100
POINT = {'R1_B1': ('docs/reviews/mixer_b1_pair_return_20261122/readback.json',
                   '8bf55ecd594a82bf916db9d5a8ec0a38e240167397ae6494d98cd8cbb5d7454a'),
         'R1_B2': ('docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json',
                   'a352e873f55a3b1f2e7904a12dbbcb3eaf87ca36fa71b98748a1e6d2b0b8d032')}
bad = []


def check(name, ok, more=''):
    print(('ok   ' if ok else 'BAD  ') + name + (' · ' + more if more else ''))
    if not ok:
        bad.append(name)


def whole(x, n):
    y = F(x) * n
    return abs(y - round(y)) < F(1, 10 ** 4)


r = json.loads((HERE / 'out' / 'readout.json').read_text(encoding='utf-8'))
ind = {k: v for g in r['indicators'].values() for k, v in g.items()}
check('status', r['status'] == 'OK' and all(r['arms'][a]['status'] == 'OK' for a in 'UC'))
for k, n in (('se_frac_in_clusters', N_SE), ('se_attached_any_frac', N_SE), ('se_attached_frac_AM_P', N_SE),
             ('se_attached_frac_AM_S', N_SE), ('largest_frac', N_SE), ('se_per_am_AM_P', N_P), ('se_per_am_AM_S', N_S)):
    v = [ind[k][a][q] for a in ('U', 'C', 'N0') for q in ('bin1_mean', 'bin1_mean_lo', 'bin1_mean_hi')]
    check('whole numerators ' + k, all(whole(x, n * FR) for x in v))
for a in ('U', 'C', 'N0'):
    g = lambda k: ind[k][a]['bin1_mean']
    P, S, A = g('se_attached_frac_AM_P'), g('se_attached_frac_AM_S'), g('se_attached_any_frac')
    check('union of the two AM kinds ' + a, max(P, S) <= A <= P + S, 'SE touching both kinds %.3f %%' % (100 * (P + S - A)))
    check('contacts >= touching SE ' + a, g('se_per_am_AM_P') * N_P >= P * N_SE - 1e-6 and g('se_per_am_AM_S') * N_S >= S * N_SE - 1e-6)
for k, v in ind.items():
    for name, a, b in (('C_minus_U', 'C', 'U'), ('U_minus_N0', 'U', 'N0')):
        x, y, d = v[a], v[b], v[name]
        want = (x['bin1_mean'] - y['bin1_mean'], x['bin1_mean_lo'] - y['bin1_mean_hi'], x['bin1_mean_hi'] - y['bin1_mean_lo'])
        have = (d['bin1_mean'],) + tuple(d['rounding_range'])
        check('%s %s' % (name, k), max(abs(p - q) for p, q in zip(want, have)) < 1e-9)
n0 = ROOT / r['n0']['path']
raw = n0.read_bytes()
check('N0 receipt sha256', hashlib.sha256(raw).hexdigest() == r['n0']['sha256'])
txt = raw.decode('utf-8')
check('N0 numbers stand in the receipt', all(repr(ind[k]['N0']['bin1_mean']) in txt for k in ('se_frac_in_clusters', 'se_attached_any_frac', 'largest_frac')))
b1, b2 = (json.loads((ROOT / POINT[p][0]).read_text(encoding='utf-8')) for p in ('R1_B1', 'R1_B2'))
for p, (path, sha) in POINT.items():
    check('pointed-to file ' + p, hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == sha)
w = r['bin1']
check('same window as B1', all(b1['bin1'][k] == w[k] for k in ('first', 'last', 'spacing', 'count')))
rows = {}
for k in ('se_frac_in_clusters', 'se_attached_any_frac'):
    c1 = {a: b1['arms'][a]['contact'][k] for a in 'UC'}
    m2 = b2['metrics'][k]
    rows[k] = {
        'N0': ind[k]['N0']['bin1_mean'],
        'B1': (c1['U']['bin1_mean'], c1['C']['bin1_mean'], c1['C']['bin1_mean_lo'] - c1['U']['bin1_mean_hi'], c1['C']['bin1_mean_hi'] - c1['U']['bin1_mean_lo']),
        'B2': (m2['B2_U']['mean'], m2['B2_C']['mean'], m2['B2_C_minus_U_coordinate_precision_lo'], m2['B2_C_minus_U_coordinate_precision_hi']),
        'B3': (ind[k]['U']['bin1_mean'], ind[k]['C']['bin1_mean']) + tuple(ind[k]['C_minus_U']['rounding_range'])}
print('\nthe r = 0.10 row of the map (one seed 32452843, second turn, 100 frames; per cent; description only)')
for k, v in rows.items():
    print(k, '| N0 %.2f' % (100 * v['N0']))
    for b, bo in (('B1', 0.21244), ('B2', 21.244), ('B3', 212.44)):
        u, c, lo, hi = v[b]
        print('  Bo_code %-8g U %.2f  C %.2f  C-U %+.2f  coordinate range [%+.2f, %+.2f]%s' % (
            bo, 100 * u, 100 * c, 100 * (c - u), 100 * lo, 100 * hi, '  cannot tell apart' if lo <= 0 <= hi else ''))
for k in ('se_attached_frac_AM_P', 'se_attached_frac_AM_S', 'se_per_am_AM_P', 'se_per_am_AM_S', 'largest_frac', 'mean_size_number'):
    f = 100 if 'frac' in k else 1
    c1 = {a: b1['arms'][a]['contact'][k]['bin1_mean'] for a in 'UC'}
    print('%-22s N0 %.2f | B1 U %.2f C %.2f | B2 (not in the pointed-to file) | B3 U %.2f C %.2f' % (
        k, f * ind[k]['N0']['bin1_mean'], f * c1['U'], f * c1['C'], f * ind[k]['U']['bin1_mean'], f * ind[k]['C']['bin1_mean']))
m1 = {tuple(g['grid']): g['M'] for g in b1['grid_comparison']}
for g in r['mixing_M']['grids']:
    q = m1[tuple(g['grid'])]
    print('M %-12s N0 %.3f | B1 U %.3f C %.3f | B3 U %.3f C %.3f' % ('x'.join(map(str, g['grid'])), g['N0']['M_mean'], q['U'], q['C'], g['U']['M_mean'], g['C']['M_mean']))
    check('M N0 as in the B1 file ' + str(g['grid']), abs(q['N0'] - g['N0']['M_mean']) < 1e-12)
print('\nproblems: %d' % len(bad))
sys.exit(1 if bad else 0)
