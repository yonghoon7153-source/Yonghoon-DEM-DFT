import sys, json, math, glob
sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as cm
import coating_mpm_stage3b as s3b
import coating_mpm_stage3b_r2 as r2
import coating_mpm_stage3b0_c0_diag as c0d
R2D = 'docs/data/coating_stage3b0_r2_20261214/return_406840/'
C0D = 'docs/data/coating_stage3b0_c0_diag_20261215/return_412184/'
# (1) R3P-101 · R3A-102: R7 단계표 · s_last 식
bounds, lo = [], 1
for name, n, _dt, _vx, _vy in r2.build_stage3b_r2_phases(0.5 * cm.dt_cfl(36)):
    bounds.append((name, lo, lo + n - 1)); lo += n
print('(1) R7 phases', bounds)
for s_last in (105318, 105319, 91964, 500):
    e = [max(0, min(hi, s_last) - l + 1) for _, l, hi in bounds]
    print('    s_last', s_last, 'per-phase', e, 'total', sum(e))
# (2) R3P-103 · R3A-101 · R3A-303 · R3A-204: 동결 정제기 · 헬퍼 · 동결 함수
print('(2) sanitize', s3b._sanitize_json({'nan': math.nan, '+inf': math.inf, '-inf': -math.inf, 'none': None}))
base = json.load(open(R2D + 'S3B0R2_C18_MU50_DT36_S202/arm_receipt.json'))['ledger_summary']
print('    base pass', s3b._verify_finite_gl(base)['pass'])
for lab, val in (('missing', KeyError), ('None', None), ('NaN', math.nan)):
    d = dict(base)
    if val is KeyError:
        d.pop('sum_pos_subproj')
    else:
        d['sum_pos_subproj'] = val
    print('    sum_pos_subproj', lab, s3b._verify_finite_gl(d)['errors'])
for lab, val in (('False', False), ('0', 0), ('str', 'False')):
    d = dict(base); d['d_pl_sign_ok'] = val
    print('    d_pl_sign_ok', lab, s3b._verify_finite_gl(d)['errors'])
print('    max(nan, 0.0)', max(math.nan, 0.0), '| rel_pair(NaN, 0.0)', r2._rel_pair_strict(math.nan, 0.0)['reason'])
g = r2._eval_gc1_scale_invariant(0.5, 0.45, 0.45)
print('    gc1(0.5,0.45,0.45) R', g['R'], 'ord_ok', g['ord_ok'], '| gc1(0,0,0)', r2._eval_gc1_scale_invariant(0.0, 0.0, 0.0).get('reason'))
# (3) R3P-203: §4-3 경계와 v0.2 의 ms 에서 식
ms = {p.split('/')[-2].split('_')[1]: json.load(open(p))['ms_per_step'] for p in sorted(glob.glob(C0D + 'C0D_*/diag_receipt.json'))}
db = json.load(open(C0D + 'c0d_dry_bench.json'))
VB = 0.017616606585441105; T = [0.145 / VB, 1.0, 0.08 / VB, 2.0]; d36 = float.fromhex('0x1.3a109b750f4b7p-12')
n = lambda c, nu: sum(math.ceil(t / (d36 * 36 / c * nu)) for t in T)
for a, c, nu, m, pc, old in (('R9', 48, .5, ms['D4'], 48, 532.0), ('R6', 36, .25, ms['D3'], 36, 356.6), ('R3', 36, .5, ms['D7'], 36, 644.0)):
    h = m * n(c, nu) / 3.6e6; p0 = db['probe%d' % pc]['ms_per_step']; lim = p0 * 35.75 / (1.5 * h)
    print('(3)', a, 'boundary %.5f ms ratio %.5f | at %.1f ms: 1.5x = %.6f h' % (lim, lim / p0, old, 1.5 * h * old / p0))
# (4) R3P-205 · Codex Q11: S9 최솟값 (s404 분모 · 두 쌍)
s = json.load(open(C0D + 'c0_diag_summary.json'))
t2 = {(r['cells'], r['nu_exact']): r for r in s['table_s202']}
t1 = {(r['cells'], r['nu_exact']): r for r in s['table_s101']}
for q in ('P_bar_W', 'P_dwell'):
    a, b = t2[(36, '1/2')][q], t1[(36, '1/2')][q]
    print('(4) S9 min', q, '%.4f %%' % (100 * abs(a - b) / (a + b)))
# (5) R3P-302: R(0.5) (6:4:3)
print('(5) R(0.5) 6:4:3 = %.15f' % ((6 ** .5 - 4 ** .5) / (4 ** .5 - 3 ** .5)))
# (6) R3P-301: dt hex
for c, mult in ((24, .75), (48, .375)):
    print('(6)', c, 'dt_CFL/2', (0.5 * cm.dt_cfl(c)).hex(), '| dt36 x', mult, (mult * cm.dt_cfl(36)).hex())
# (7) R3P-202: 양자화 (W_b = 0)
L = 1e-12 * 7 * cm.U_REF
for K in (2.0 ** -18, 0.0):
    print('(7) K', K, [repr((K + L * f) - K) for f in (1 + 1e-9, 1 - 1e-9)], 'limit', repr(L))
# (8) R3A-301: 압착 깊이 (기하만 · MPM 걸음 0)
for sd in (101, 202, 404):
    y = c0d.geom_report(seeds=(sd,), cells=(18,))['entries'][0]['y_top0']
    print('(8) s%d y_top0 %.10f depth %.10f' % (sd, y, y - 0.44))
# (9) R3A-205: S10 (s202) · agy 반례 둘
g = r2._eval_gc1_scale_invariant(*[t2[(c, '1/2')]['P_bar_W'] for c in (24, 36, 48)])
print('(9) S10 s202 d2 %.4f %% ga3.33 %s' % (100 * g['d2_rel'], abs(g['d2']) <= (0.05 / 1.5) * abs(g['x'][2])))
for name, sp, amp, pw in (('A', (0.500, 0.489, 0.478), 0.06, 3), ('B', (0.625, 0.583333, 0.5625), -0.06, 2)):
    half = [sp[i] + amp * ((36 / c) * 0.5) ** pw for i, c in enumerate((24, 36, 48))]
    quart = [sp[i] + amp * ((36 / c) * 0.25) ** pw for i, c in enumerate((24, 36, 48))]
    gg = r2._eval_gc1_scale_invariant(*half)
    f2 = gg['ga_ok'] and (gg['sat_ok'] or (gg['ord_ok'] and (gg['R'] is None or gg['R'] >= 1.677)))
    print('    ', name, 'pairs %', ['%.2f' % (100 * abs(quart[i] - half[i]) / abs(quart[i])) for i in range(3)], 'ladder R %.3f d2 %.2f %% f2 %s' % (gg['R'], 100 * gg['d2_rel'], f2))
# (10) R3A-302: 63 칸 · 기계 칸 · 둘째 건
tot = nonmeta = bad = 0
for aid, ref in c0d.R2_REF.items():
    rec = json.load(open(R2D + aid + '/arm_receipt.json'))
    for k, want in ref.items():
        if k in ('nu_exact', 'dt_hex'):
            continue
        tot += 1; nonmeta += k not in ('cells', 'seed')
        got = rec.get(k)
        bad += not ((isinstance(want, float) and isinstance(got, float) and got.hex() == want.hex()) or (not isinstance(want, float) and got == want))
print('(10) R2_REF cells', tot, 'non-meta', nonmeta, 'mismatch', bad)
print('     env_host cpus', json.load(open(C0D + 'env_host.json'))['os_cpu_count'], '| arm cpus', sorted({json.load(open(p))['env']['os_cpu_count'] for p in glob.glob(C0D + 'C0D_*/diag_receipt.json')}))
print('     probes observer_consistent', db['probe36']['observer_consistent'], db['probe48']['observer_consistent'])
for p in sorted(glob.glob(C0D + 'C0D_*/diag_receipt.json')):
    b = json.load(open(p))['observer']['blade_positive_work_by_phase']['PINCH']
    if b['n_w_blade_positive'] > 1:
        print('     second event', p.split('/')[-2].split('_')[1], 'n', b['n_w_blade_positive'], 'sum-max %.3e' % (b['sum_w_blade_positive'] - b['max_w_blade_positive']))
# (11) Codex Q10: (a) 여유
for lab, paths, key in (('r2', R2D + 'S3B0R2_*/arm_receipt.json', 'ledger_summary'), ('C-0', C0D + 'C0D_*/diag_receipt.json', 'ledger_pinch_dwell')):
    best = None
    for p in sorted(glob.glob(paths)):
        lp = json.load(open(p))[key]
        if lp['sum_pos_subproj'] > 0:
            mg = 1e-12 * max(lp['max_w_b'], 7 * cm.U_REF) / lp['sum_pos_subproj']
            cand = (mg, p.split('/')[-2])
            best = cand if best is None else min(best, cand)
    print('(11)', lab, 'tightest (a) margin %.0f' % best[0], best[1])
