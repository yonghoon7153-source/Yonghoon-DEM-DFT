set -eu
export PYTHONDONTWRITEBYTECODE=1
python3 -I -c "import sys,numpy;print(sys.version.split()[0],numpy.__version__)"
# C-0 원자료 — 해시 · 재평가 (넷 다 출력만 · 파일을 쓰지 않는다)
( cd docs/data/coating_stage3b0_c0_diag_20261215/return_412184 && sha256sum -c SHA256SUMS.txt )
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --evaluate-only --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --verify-out --out docs/data/coating_stage3b0_c0_diag_20261215/return_412184 --arm-set with_d4
python3 -I scripts/coating_mpm_stage3b0_c0_diag.py --read-dry-bench docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0d_dry_bench.json

# 동결 코드 지문 · 이 핀의 변경 범위 (scripts · docs/data 는 0 줄이어야)
sha256sum scripts/coating_mpm_stage3a.py scripts/coating_mpm_stage3b.py scripts/coating_mpm_impact_pilot.py scripts/coating_mpm_stage3b_r2.py scripts/coating_mpm_stage3b0_c0_diag.py
# 관문 시드 기하 (MPM 걸음 0 · 파일을 쓰지 않음) — 도구 출력 = 기록 (바이트) · 규칙 4/4
python3 -I -c "
import sys, json; sys.path.insert(0, 'scripts'); import coating_mpm_stage3b0_c0_diag as d
for sd, f in ((404, 'geom_s404_20261216.json'), (303, 'geom_s303_20261215.json')):
    r = d.geom_report(seeds=(sd,), cells=(18, 24, 36, 48))
    t = open('docs/reviews/coating_stage3b0_c0_diag_20261215/' + f, encoding='utf-8').read()
    print(sd, 'byte_equal', json.dumps(r, indent=2, ensure_ascii=False, allow_nan=False) + '\n' == t, 'rule_pass', r['all_registered_grid_rule_pass'])
"

# (f) R(p) 두 간격 — R(0.5) · R(3) · p → 0 극한
python3 -I -c "import math; R=lambda c,p:(c[0]**-p-c[1]**-p)/(c[1]**-p-c[2]**-p); [print(c, 'R(0.5)=%.6f'%R(c,0.5), 'R(3)=%.6f'%R(c,3), 'R(p->0)=%.6f'%(math.log(c[1]/c[0])/math.log(c[2]/c[1]))) for c in ((18,24,36),(24,36,48))]"

# 걸음 수 (네 단계 합 · r2 단계표 식) — 9 팔 + 48c ν 1/4
python3 -I -c "import math; VB=0.017616606585441105; T=[0.145/VB,1.0,0.08/VB,2.0]; d36=float.fromhex('0x1.3a109b750f4b7p-12'); [print(c,nu,sum(math.ceil(t/(d36*36/c*nu)) for t in T)) for c,nu in ((18,.5),(24,.5),(36,.5),(18,.25),(24,.25),(36,.25),(48,.5),(48,.25))]"

# 등록 §5-0 — s202 칸에 r3 규칙 · 대안 대입 (진단 · 판정 아님 · 동결 GC-1 출력에 R 창 덧씌움)
python3 -I - <<'EOF'
import sys, json, glob
sys.path.insert(0, 'scripts')
import coating_mpm_stage3b_r2 as r2
s = json.load(open('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0_diag_summary.json'))
t = {}
for r in s['table_s202']:
    t.setdefault((r['cells'], r['nu_exact']), r)
def lad(q, cells, rmin, rmax=None):
    g = r2._eval_gc1_scale_invariant(*[t[(c, '1/2')][q] for c in cells])   # 동결 GC-1 (R >= 0.843 · d1 <= 15 %)
    ordr = g['ord_ok'] and g['R'] >= rmin and (rmax is None or g['R'] <= rmax)
    ok = g['ga_ok'] and (g['sat_ok'] or ordr)
    return 'd1 %.2f%% d2 %.2f%% R %.2f -> %s' % (100 * g['d1_rel'], 100 * g['d2_rel'], g['R'], ok)
def pair(q, c):
    p = r2._rel_pair_strict(t[(c, '1/2')][q], t[(c, '1/4')][q])
    return '%.2f%% -> %s' % (100 * p['rel_diff'], p['pass'])
print('관문 P_bar_W 24-36-48 R>=1.677       ', lad('P_bar_W', (24, 36, 48), 1.677))
print('f1    P_bar_W 24-36-48 R>=0.843       ', lad('P_bar_W', (24, 36, 48), 0.843))
print('f3    P_bar_W 24-36-48 R in [1.677,4.108]', lad('P_bar_W', (24, 36, 48), 1.677, 4.108))
print('관문 P_dwell 18-24-36 R>=0.843        ', lad('P_dwell', (18, 24, 36), 0.843))
for c in (18, 24, 36):
    print('pair', c, 'P_bar_W', pair('P_bar_W', c), '| P_dwell', pair('P_dwell', c),
          '| W/2', pair('P_bar_W_half', c), '| 2W', pair('P_bar_W_double', c))
print('a3    P_dwell 24-36-48 R>=1.677       ', lad('P_dwell', (24, 36, 48), 1.677))
print('c2    2W 24-36-48 R>=1.677            ', lad('P_bar_W_double', (24, 36, 48), 1.677))
print('c3    W/2 24-36-48 R>=1.677           ', lad('P_bar_W_half', (24, 36, 48), 1.677))
print('C-1   P_bar_W 18-24-36 R>=0.843       ', lad('P_bar_W', (18, 24, 36), 0.843))
for q in ('P_bar_W', 'P_dwell'):
    g = r2._eval_gc1_scale_invariant(*[t[(c, '1/4')][q] for c in (18, 24, 36)])
    print('nu1/4', q, '18-24-36 d2 %.2f%% -> %s' % (100 * g['d2_rel'], g['pass']))
pos = lambda paths, key: [p.split('/')[-2] for p in sorted(glob.glob(paths)) if json.load(open(p))[key]['sum_pos_subproj'] > 0.0]
print('L-C r2 양수 팔 ', pos('docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_*/arm_receipt.json', 'ledger_summary'))
print('L-C C-0 양수 팔', pos('docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_*/diag_receipt.json', 'ledger_pinch_dwell'))
EOF

# 등록 §4-3 — 사전 측정식의 숫자 (새 probe 비 = 1 일 때 · 산술)
python3 -I - <<'EOF'
import json, math
b = 'docs/data/coating_stage3b0_c0_diag_20261215/return_412184/'
ms = {d.split('_')[1]: json.load(open(b + d + '/diag_receipt.json'))['ms_per_step'] for d in (
    'C0D_D0_C18_DT36_S202', 'C0D_D1_C18_DT36H_S202', 'C0D_D2_C24_DT24Q_S202', 'C0D_D3_C36_DT36Q_S202',
    'C0D_D4_C48_DT48H_S202', 'C0D_D5_C18_DT36_S101', 'C0D_D6_C24_DT24H_S101', 'C0D_D7_C36_DT36H_S101')}
db = json.load(open(b + 'c0d_dry_bench.json'))
VB = 0.017616606585441105; T = [0.145 / VB, 1.0, 0.08 / VB, 2.0]; d36 = float.fromhex('0x1.3a109b750f4b7p-12')
n = lambda c, nu: sum(math.ceil(t / (d36 * 36 / c * nu)) for t in T)
arms = [('R1', 18, .5, max(ms['D0'], ms['D5']), 36), ('R2', 24, .5, ms['D6'], 36), ('R3', 36, .5, ms['D7'], 36),
        ('R4', 18, .25, ms['D1'], 36), ('R5', 24, .25, ms['D2'], 36), ('R6', 36, .25, ms['D3'], 36),
        ('R7', 36, .5, ms['D7'], 36), ('R8', 36, .5, ms['D7'], 36), ('R9', 48, .5, ms['D4'], 48)]
for a, c, nu, m, pc in arms:
    h = m * n(c, nu) / 3.6e6
    p0 = db['probe%d' % pc]['ms_per_step']
    print(a, n(c, nu), 'ratio1 %.2f h  x1.5 %.2f h  launch if probe%d <= %.1f ms (C-0 probe %.1f ms)' % (h, 1.5 * h, pc, p0 * 35.75 / (1.5 * h), p0))
r9 = db['ratio_48_over_36'] * db['anchor_ms_per_step_36c'] * n(48, .5) / 3.6e6
print('C-0 anchor form R9: %.2f h  x1.5 %.2f h' % (r9, 1.5 * r9))
EOF
