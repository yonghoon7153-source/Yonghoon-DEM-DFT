import sys, math
sys.path.insert(0, 'scripts')
import coating_mpm_stage3a as cm
import coating_mpm_stage3b as s3b
import coating_mpm_stage3b_r2 as r2
# (1) R3VC-P301: S10 문턱 0.05/1.5 ↔ 인쇄값 0.0333 · S9 분모 0
g = r2._eval_gc1_scale_invariant(1.10332, 1.03332, 1.0)
lim = abs(g['x'][2])
print('(1) S10 d2_rel %.6f | 0.05/1.5 %s | 0.0333 %s' % (g['d2_rel'], abs(g['d2']) <= (0.05 / 1.5) * lim, abs(g['d2']) <= 0.0333 * lim))
print('    S9 s404=0 denominator', r2._rel_pair_strict(0.4901, 0.0)['reason'])
# (2) Codex Q5: ord_ok 거짓인 R null (정상 null)
for x in ((1.01, 1.0, 1.0), (1.03, 1.0, 1.0)):
    g = r2._eval_gc1_scale_invariant(*x)
    print('(2)', x, 'R', g['R'], 'ord_ok', g['ord_ok'], 'sat_ok', g['sat_ok'], 'ga_ok', g['ga_ok'])
# (3) R3VA-P201: PINCH 하중 NaN → 창 최대 평균은 NaN 이 아님
for ps in ([0.1, math.nan, 0.2], [0.1, 0.1, 0.1, 0.1, math.nan]):
    o = s3b.s2c._exact_pinch_window_stats([0.1] * len(ps), ps, 0.15)
    print('(3)', ps, 'P_bar_W', o['max_p_blade_window_mean_over_sy'], 'tail', o['p_blade_pinch_tail_mean_over_sy'])
# (4) R3VA-P101 갈래 2: L517 꼴 비교는 비유한에서 bool False (None 아님)
ke_sum, kp = math.nan, 1.0
flag = bool(abs(ke_sum - kp) <= 1e-12 * max(1.0, abs(kp)))
print('(4) L517-form', flag, type(flag).__name__)
# (5) R3VC-P202: C-0 관측기의 except Exception 은 MemoryError 도 잡는다
print('(5) MemoryError is Exception', issubclass(MemoryError, Exception), '| ArithmeticError is Exception', issubclass(ArithmeticError, Exception))
