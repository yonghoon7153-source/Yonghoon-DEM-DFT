import json
import numpy as np
from collections import defaultdict

ROOT = '/tmp/gw_review_cd0a03148'
card = json.loads(open(f'{ROOT}/db/properties/space_htcs_estimand_2026_12_22.json').read())
designs = json.loads(open(f'{ROOT}/db/properties/space_htcs_designs.json').read())['designs']
mc = card['machine (도구가 읽는 칸)']
TS = mc['TS_eV_per_M']
controls = {c['id']: c['class'] for c in mc['controls']}

GOOD = ['Ag1', 'Mg2', 'Si4']
POOR = ['Zn2', 'Y3', 'La3', 'Nd3', 'In3', 'Ga3', 'Sb5', 'Ta5']

def grade_single_col(x, good_vals, poor_vals, w8):
    t_sol = max(good_vals)
    t_ins = min(poor_vals)
    if x <= t_sol and x <= t_ins - w8:
        return 'soluble'
    if x >= t_ins and x >= t_sol + w8:
        return 'insoluble'
    return 'undecided'

def grade_two_col(x0, x823, g0, p0, g823, p823, w8):
    c0 = grade_single_col(x0, g0, p0, w8)
    c8 = grade_single_col(x823, g823, p823, w8)
    return c0 if c0 == c8 else 'undecided'

def loo_flagged_single(x, good_vals, poor_vals, w8):
    base = grade_single_col(x, good_vals, poor_vals, w8)
    for i in range(len(good_vals)):
        g_sub = good_vals[:i] + good_vals[i+1:]
        if grade_single_col(x, g_sub, poor_vals, w8) != base:
            return True, f'drop_good_{i}'
    for j in range(len(poor_vals)):
        p_sub = poor_vals[:j] + poor_vals[j+1:]
        if grade_single_col(x, good_vals, p_sub, w8) != base:
            return True, f'drop_poor_{j}'
    return False, None

def loo_flagged_two(x0, x823, g0, p0, g823, p823, w8):
    base = grade_two_col(x0, x823, g0, p0, g823, p823, w8)
    for i in range(len(g0)):
        if grade_two_col(x0, x823, g0[:i]+g0[i+1:], p0, g823[:i]+g823[i+1:], p823, w8) != base:
            return True, f'drop_good_{GOOD[i]}'
    for j in range(len(p0)):
        if grade_two_col(x0, x823, g0, p0[:j]+p0[j+1:], g823, p823[:j]+p823[j+1:], w8) != base:
            return True, f'drop_poor_{POOR[j]}'
    return False, None

print("=== 1. EXACT BOUNDARY ANALYSIS FOR U = 0, 1, 2, 3 INVERSIONS (SINGLE COLUMN, w8=0.10) ===")
examples = [
    ("U=0 (clean separation)",    [0.00, 0.10, 0.20], [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]),
    ("U=1 (1 poor < max sol)",    [0.00, 0.10, 0.30], [0.25, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]),
    ("U=2 (1 poor < 2 sol)",      [0.00, 0.20, 0.30], [0.15, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]),
    ("U=3 (1 poor < ALL 3 sol!)", [0.00, 0.10, 0.20], [-0.20, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]),
    ("U=0 (wide sol spread)",     [-0.40, -0.30, 0.20], [0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 1.10, 1.20]),
]
w8 = 0.10
for label, gv, pv in examples:
    u = sum(1 for g in gv for p in pv if p < g)
    t_sol, t_ins = max(gv), min(pv)
    sol_cut = min(t_sol, t_ins - w8)
    ins_cut = max(t_ins, t_sol + w8)
    # Effective LOO-safe soluble cutoff: must survive dropping max(gv), so <= second_max(gv) AND <= t_ins - w8!
    s2 = sorted(gv)[-2]
    loo_sol_cut = min(s2, t_ins - w8)
    # Check how many of the 3 known soluble controls themselves get graded soluble & LOO-safe!
    n_sol_ctrl_graded = sum(1 for v in gv if v <= sol_cut)
    n_sol_ctrl_pickable = sum(1 for v in gv if v <= loo_sol_cut)
    print(f"\n  [{label}] U={u}/24 | good={gv} | min_poor={t_ins:.2f}")
    print(f"    T_sol={t_sol:.2f}, T_insol={t_ins:.2f} | crossing? {t_sol >= t_ins}")
    print(f"    Soluble region:   x <= {sol_cut:.2f}  | Insoluble region: x >= {ins_cut:.2f} | Dead zone width = {ins_cut - sol_cut:.2f} eV")
    print(f"    LOO-safe soluble: x <= {loo_sol_cut:.2f}  (band ({loo_sol_cut:.2f}, {sol_cut:.2f}] is LOO-flagged & UNPICKABLE!)")
    print(f"    Known sol controls graded 'soluble': {n_sol_ctrl_graded}/3 | LOO-safe: {n_sol_ctrl_pickable}/3")

print("\n=== 2. DUAL-COLUMN + LOO TRAP FOR q=1 AND q=5 CANDIDATES (T*S ASYMMETRY!) ===")
# Realistic clean scenario (U=0 in BOTH 0K and 823K!):
# Suppose true 0K values: Ag1=0.00, Mg2=0.10, Si4(P4)=0.15; Poor: Zn2=0.55, Ga3(P3)=0.85, In3(P3)=0.90, Y3(P3)=0.95, La3=1.0, Nd3=1.0, Sb5=0.80, Ta5=0.90
# Check G4 passes in BOTH 0K and 823K!
g0 = [0.00, 0.10, 0.15] # Ag1(Li1:0.29), Mg2(Li2:0.59), Si4(P4:0.47)
p0 = [0.55, 0.95, 1.00, 1.00, 0.90, 0.85, 0.80, 0.90] # Zn2(0.59), Y3..Ga3(P3:0.67), Sb5/Ta5(P5:0.16)
ts_g = [TS['Li1'], TS['Li2'], TS['P4']]
ts_p = [TS['Li2'], TS['P3'], TS['P3'], TS['P3'], TS['P3'], TS['P3'], TS['P5'], TS['P5']]
g823 = [v - t for v, t in zip(g0, ts_g)]
p823 = [v - t for v, t in zip(p0, ts_p)]
print(f"  Scenario (U=0 in BOTH cols!):")
print(f"    0K  : good={[round(x,2) for x in g0]} (T_sol={max(g0):.2f}), min_poor={min(p0):.2f} (Zn2)")
print(f"    823K: good={[round(x,2) for x in g823]} (Ag1={g823[0]:.2f}, Mg2={g823[1]:.2f}, Si4={g823[2]:.2f} -> T_sol={max(g823):.2f} = Ag1!)")
print(f"          min_poor={min(p823):.2f} (Zn2={p823[0]:.2f}, Ga3={p823[5]:.2f})")
# Check U in both cols
u0 = sum(1 for g in g0 for p in p0 if p < g)
u8 = sum(1 for g in g823 for p in p823 if p < g)
print(f"    G4 U(0K)={u0}, U(823K)={u8}; Ag1<Zn2 at 823K? {g823[0] < p823[0]} ({g823[0]:.2f} vs {p823[0]:.2f})")
# Now test a GREAT genuine soluble candidate in each oxidation state with 0K ΔE_sol = 0.00 eV (AS GOOD AS Ag1, BETTER THAN Mg2 & Si4!):
test_cands = [
    ("Na1 (Li1, TS=0.29)", 0.00, TS['Li1']),
    ("Na1 (Li1, TS=0.29)", -0.05, TS['Li1']),
    ("Ca2 (Li2, TS=0.59)", 0.05, TS['Li2']),
    ("Ge4 (P4,  TS=0.47)", 0.05, TS['P4']),
    ("Nb5 (P5,  TS=0.16)", 0.00, TS['P5']),
    ("Nb5 (P5,  TS=0.16)", -0.15, TS['P5']),
    ("Nb5 (P5,  TS=0.16)", -0.20, TS['P5']),
]
for name, e0, ts in test_cands:
    e8 = e0 - ts
    gr = grade_two_col(e0, e8, g0, p0, g823, p823, w8)
    fl, why = loo_flagged_two(e0, e8, g0, p0, g823, p823, w8)
    print(f"    Cand {name:20s} @ 0K={e0:+.2f} (823K={e8:+.2f}) -> grade={gr:9s} | LOO_flagged={str(fl):5s} ({why})")

print("\n=== 3. MONTE CARLO: LOO DISQUALIFICATION RATE OF GENUINELY SOLUBLE CANDIDATES ===")
rng = np.random.default_rng(20261222)
# Suppose true ΔE_sol(0K): soluble ~ N(0.0, 0.15), insoluble ~ N(0.80, 0.15), new genuinely soluble candidate ~ N(0.0, 0.15)
# Condition on G4 passing in both 0K and 823K!
N = 200_000
g0_mc = rng.normal(0.0, 0.15, (N, 3))
p0_mc = rng.normal(0.80, 0.15, (N, 8))
c0_mc = rng.normal(0.0, 0.15, N) # genuinely soluble candidate drawn from exact same dist as soluble controls!
# Test candidate of each site type
g8_mc = g0_mc - np.array(ts_g)[None, :]
p8_mc = p0_mc - np.array(ts_p)[None, :]

# G4 pass mask (ignore Al3 since independent of grading; just check U<=3, Mg<Zn, Ag<Zn,Y,Ga in BOTH cols)
def g4_ok(gm, pm):
    u = (pm[:, None, :] < gm[:, :, None]).sum(axis=(1, 2))
    return (u <= 3) & (gm[:, 1] < pm[:, 0]) & (gm[:, 0] < pm[:, 0]) & (gm[:, 0] < pm[:, 1]) & (gm[:, 0] < pm[:, 5])

ok = g4_ok(g0_mc, p0_mc) & g4_ok(g8_mc, p8_mc)
print(f"  G4-passing draws (out of {N:,}): {ok.sum():,} ({ok.mean():.3%})")
g0_ok, p0_ok, g8_ok, p8_ok, c0_ok = g0_mc[ok], p0_mc[ok], g8_mc[ok], p8_mc[ok], c0_mc[ok]

for cname, ts_c in [("q=1 Li1 (TS=0.29)", 0.29), ("q=2 Li2 (TS=0.59)", 0.59), ("q=3 P3  (TS=0.67)", 0.67), ("q=4 P4  (TS=0.47)", 0.47), ("q=5 P5  (TS=0.16)", 0.16)]:
    c8_ok = c0_ok - ts_c
    # Base soluble
    t_sol0 = g0_ok.max(axis=1); t_ins0 = p0_ok.min(axis=1)
    t_sol8 = g8_ok.max(axis=1); t_ins8 = p8_ok.min(axis=1)
    is_sol = (c0_ok <= t_sol0) & (c0_ok <= t_ins0 - w8) & (c8_ok <= t_sol8) & (c8_ok <= t_ins8 - w8)
    # Survives LOO (dropping max of g0 and dropping max of g8 -> must beat 2nd-largest of g0 AND 2nd-largest of g8!)
    s2_0 = np.sort(g0_ok, axis=1)[:, 1]
    s2_8 = np.sort(g8_ok, axis=1)[:, 1]
    is_loo_safe = is_sol & (c0_ok <= s2_0) & (c8_ok <= s2_8)
    pct_sol = is_sol.mean()
    pct_safe = is_loo_safe.mean()
    pct_killed = (is_sol & ~is_loo_safe).sum() / max(1, is_sol.sum())
    print(f"  {cname}: graded_soluble={pct_sol:.1%} | LOO-safe pickable={pct_safe:.1%} | LOO kills {pct_killed:.1%} of graded-solubles!")

print("\n=== 4. TWO-SITE (q=3, 4) SITE-SWITCHING AMBIGUITY BETWEEN ⑧_0 AND ⑧_823 ===")
print(f"  q=3: TS(Li3)={TS['Li3']:.2f} vs TS(P3)={TS['P3']:.2f} -> diff = {TS['Li3']-TS['P3']:+.2f} eV")
print(f"  q=4: TS(Li4)={TS['Li4']:.2f} vs TS(P4)={TS['P4']:.2f} -> diff = {TS['Li4']-TS['P4']:+.2f} eV (HUGE!)")
print("  Example Ge4: ⑧_0(P4)=0.10, ⑧_0(Li4)=0.30 -> at 0K P4 wins by 0.20 eV; at 823K Li4=-0.63 beats P4=-0.37 by 0.26 eV!")

print("\n=== 5. AUDIT OF ELIGIBLE 48 BY OXIDATION STATE & PICK SLOT ASYMMETRY ===")
for q in range(1, 6):
    all_q = [d for d in designs if d['q'] == q]
    elig = [d for d in all_q if d['shortlist_ok']]
    excl_ctrl_card = [d for d in elig if d['id'] not in ('Ag1', 'Mg2', 'Si4')]
    excl_all_g4_ctrl = [d for d in elig if controls.get(d['id']) not in ('녹음', '거의 안 녹음', '짝 시험만')]
    print(f"  q={q}: total={len(all_q):2d} | shortlist_ok={len(elig):2d} | card non-(Ag,Mg,Si)={len(excl_ctrl_card):2d} | true non-G4-control={len(excl_all_g4_ctrl):2d}")
    print(f"        non-G4-control eligible: {[d['id'] for d in excl_all_g4_ctrl]}")
    if any(controls.get(d['id']) == '짝 시험만' for d in elig):
        print(f"        ⚠ BUG: Al3 is shortlist_ok=True and NOT excluded by §2-5 'Ag·Mg·Si' rule, even though Al3 is a G4(b) control!")

# Verify D_GROUP / open_d across ALL 76 designs (check if any element missed or wrong!)
print("\n=== 6. VERIFY open_d / shortlist_ok ACROSS ALL 76 DESIGNS ===")
for d in designs:
    m, q, flags, ok = d['M'], d['q'], d['flags'], d['shortlist_ok']
    # Check lanthanides with 4f electrons (not flagged open_d, flagged 4f)
    if m in ('La', 'Ce', 'Pr', 'Nd', 'Sm', 'Eu', 'Gd', 'Tb', 'Dy', 'Ho', 'Er', 'Tm', 'Yb', 'Lu', 'Cu', 'Ag', 'Zn', 'Bi', 'Sb', 'Te', 'Sn', 'Ge'):
        pass
# Specifically check: are any d-block elements missing from D_GROUP in htcs_designs.py?
# Transition metals in 76: Sc, Ti, V, Cr, Mn, Fe, Co, Ni, Cu, Zn, Y, Zr, Nb, Mo, Ru, Rh, Pd, Ag, Hf, Ta, W, Re, Os, Ir, Pt, Au (26 TMs)
# Check Cd, Hg, Tc, La? None of Cd/Hg/Tc in 76. La is group 3 (d0 for La3+).
# Check Ce4 (f0), Eu2 (f7), etc.
non_short = [d['id'] for d in designs if not d['shortlist_ok']]
print(f"  Excluded from shortlist (28): {non_short}")
print(f"  Note: 4f multi-valence ions ({[d['id'] for d in designs if '4f 산화수 여럿' in d['flags']]}) ARE kept shortlist_ok=True!")
