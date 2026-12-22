import json
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial
import numpy as np

# Load card to verify we match machine block identically
card = json.loads(open('/tmp/gw_review_cd0a03148/db/properties/space_htcs_estimand_2026_12_22.json').read())
mc = card['machine (도구가 읽는 칸)']
g4 = mc['G4']

GOOD = ['Ag1', 'Mg2', 'Si4']
POOR = ['Zn2', 'Y3', 'La3', 'Nd3', 'In3', 'Ga3', 'Sb5', 'Ta5']
PAIR_ONLY = ['Al3']
ALL12 = GOOD + POOR + PAIR_ONLY

SAME_Q = [tuple(p) for p in g4['same_q_pairs']]
HEAVY = [tuple(p) for p in g4['heavy_pairs']]

print("GOOD:", GOOD)
print("POOR:", POOR)
print("SAME_Q:", SAME_Q)
print("HEAVY:", HEAVY)

def exact_gate_prob(good, poor, pairs, u_max):
    names = sorted(set(good) | set(poor) | {x for p in pairs for x in p})
    at = {n: i for i, n in enumerate(names)}
    need = defaultdict(int)
    for g, b in pairs:
        need[at[b]] |= 1 << at[g]
    goods_mask = sum(1 << at[g] for g in set(good))
    poors_set = {at[p] for p in poor}
    state = {0: {0: 1}}
    for _ in names:
        nxt = defaultdict(lambda: defaultdict(int))
        for mask, by_u in state.items():
            for i in range(len(names)):
                if (mask >> i) & 1 or (need[i] & ~mask):
                    continue
                add = bin(goods_mask & ~mask).count('1') if i in poors_set else 0
                for u, k in by_u.items():
                    if u + add <= u_max:
                        nxt[mask | (1 << i)][u + add] += k
        state = nxt
    total_hit = sum(sum(v.values()) for v in state.values())
    return Fraction(total_hit, factorial(len(names))), total_hit, factorial(len(names))

print("\n=== 1. EXACT RANDOM-PERMUTATION PROBABILITIES ===")
p_a, h_a, d_a = exact_gate_prob(GOOD, POOR, [], 3)
p_b, h_b, d_b = exact_gate_prob([], [], SAME_Q, 999)
p_c, h_c, d_c = exact_gate_prob([], [], HEAVY, 999)
p_ab, h_ab, d_ab = exact_gate_prob(GOOD, POOR, SAME_Q, 3)
p_ac, h_ac, d_ac = exact_gate_prob(GOOD, POOR, HEAVY, 3)
p_bc, h_bc, d_bc = exact_gate_prob([], [], SAME_Q + HEAVY, 999)
p_abc, h_abc, d_abc = exact_gate_prob(GOOD, POOR, SAME_Q + HEAVY, 3)

# Also compute WITHOUT Al3 (11 items: just (a), Mg<Zn, (c))
p_no_al, _, _ = exact_gate_prob(GOOD, POOR, [('Mg2', 'Zn2')] + HEAVY, 3)
p_al_cond = p_abc / p_no_al

for lbl, p in [
    ("(a) U <= 3 [11 items]", p_a),
    ("(b) 6 same-q pairs [8 items]", p_b),
    ("(c) 3 anti-Z pairs [4 items]", p_c),
    ("(a)+(b) [12 items]", p_ab),
    ("(a)+(c) [11 items]", p_ac),
    ("(b)+(c) [9 items]", p_bc),
    ("(a)+(b)+(c) [12 items]", p_abc),
    ("(a)+(Mg<Zn)+(c) [11 items, no Al3]", p_no_al),
    ("Conditional P(Al3 < 5 q3 poor | (a), Mg<Zn, (c))", p_al_cond),
]:
    print(f"  {lbl:48s}: {p} = {float(p):.8f}")

print(f"\nCard check: p_exact={g4['p_exact']} vs {p_a}; p_joint={g4['p_joint']} vs {p_abc}")
print(f"Note independence comparison: P(a)*P(b)*P(c) = {float(p_a*p_b*p_c):.8f} vs true P(a,b,c) = {float(p_abc):.8f} (ratio = {float(p_abc/(p_a*p_b*p_c)):.2f}x!)")
print(f"Note Al3 positive correlation: marginal P(Al3 < 5) = 1/6 = {1/6:.6f}, conditional P(Al3 < 5 | rest) = {p_al_cond} = {float(p_al_cond):.6f} ({float(p_al_cond)/(1/6):.2f}x!)")

# Check U distribution under (a)+(b)+(c)
print("\n=== 1b. BREAKDOWN BY EXACT U VALUE ===")
prev = Fraction(0)
for u in range(4):
    pu, _, _ = exact_gate_prob(GOOD, POOR, SAME_Q + HEAVY, u)
    diff = pu - prev
    prev = pu
    print(f"  U = {u}: P(U={u} & b & c) = {diff} = {float(diff):.6f} | cumul <= {u}: {pu} = {float(pu):.6f}")

# 2. EXACT BLOCK-CORRELATED NULL (rho = 1.0: ties within chemistry blocks broken randomly or identical)
print("\n=== 2. CHEMISTRY-BLOCK CORRELATED NULL ===")
# Blocks:
# Good: Ag1 (1), Mg2 (1), Si4 (1)
# Pair-only: Al3 (1)
# Poor: Zn2 (1), RE3={Y3,La3,Nd3} (3), G13={In3,Ga3} (2), Q5={Sb5,Ta5} (2)
# Total 8 independent blocks!
BLOCKS = [
    ('Ag1', ['Ag1']),
    ('Mg2', ['Mg2']),
    ('Si4', ['Si4']),
    ('Al3', ['Al3']),
    ('Zn2', ['Zn2']),
    ('RE3', ['Y3', 'La3', 'Nd3']),
    ('G13', ['In3', 'Ga3']),
    ('Q5',  ['Sb5', 'Ta5']),
]
# Exact over 8! = 40320 block permutations (within-block ties don't affect any pair between distinct blocks!)
def eval_order(rank_map):
    u = 0.0
    for g in GOOD:
        for b in POOR:
            if rank_map[b] < rank_map[g]:
                u += 1.0
            elif rank_map[b] == rank_map[g]:
                u += 0.5
    pa = (u <= 3.0)
    pb = all(rank_map[g] < rank_map[b] for g, b in SAME_Q)
    pc = all(rank_map[g] < rank_map[b] for g, b in HEAVY)
    return pa, pb, pc

cnt = defaultdict(int)
tot_b = factorial(len(BLOCKS))
for perm in permutations(range(len(BLOCKS))):
    rm = {}
    for pos, bidx in enumerate(perm):
        for ion in BLOCKS[bidx][1]:
            rm[ion] = pos
    pa, pb, pc = eval_order(rm)
    cnt['a'] += pa
    cnt['b'] += pb
    cnt['c'] += pc
    cnt['ab'] += (pa and pb)
    cnt['abc'] += (pa and pb and pc)

print(f"Exact rho=1.0 (8 blocks, {tot_b} perms; RE3=[Y,La,Nd], G13=[In,Ga], Q5=[Sb,Ta]):")
for k in ['a', 'b', 'c', 'ab', 'abc']:
    f = Fraction(cnt[k], tot_b)
    print(f"  P({k:3s}) = {f} = {float(f):.6f} ({float(f)/float({'a':p_a,'b':p_b,'c':p_c,'ab':p_ab,'abc':p_abc}[k]):.2f}x IID)")

# Also test coarser 6-block model: combine ALL q=3 poor into 1 block {Y,La,Nd,In,Ga} (size 5)
BLOCKS6 = [
    ('Ag1', ['Ag1']), ('Mg2', ['Mg2']), ('Si4', ['Si4']), ('Al3', ['Al3']),
    ('Zn2', ['Zn2']), ('Q3P', ['Y3', 'La3', 'Nd3', 'In3', 'Ga3']), ('Q5', ['Sb5', 'Ta5'])
]
cnt6 = defaultdict(int)
tot6 = factorial(len(BLOCKS6))
for perm in permutations(range(len(BLOCKS6))):
    rm = {}
    for pos, bidx in enumerate(perm):
        for ion in BLOCKS6[bidx][1]:
            rm[ion] = pos
    pa, pb, pc = eval_order(rm)
    cnt6['a'] += pa; cnt6['b'] += pb; cnt6['c'] += pc; cnt6['abc'] += (pa and pb and pc)
print(f"\nExact 7-block model (all 5 q=3 poor in 1 block + Q5=[Sb,Ta], {tot6} perms):")
for k in ['a', 'b', 'c', 'abc']:
    f = Fraction(cnt6[k], tot6)
    print(f"  P({k:3s}) = {f} = {float(f):.6f} ({float(f)/float({'a':p_a,'b':p_b,'c':p_c,'abc':p_abc}[k]):.2f}x IID)")

# Monte Carlo for continuous Gaussian block-correlation rho in [0, 0.3, 0.5, 0.7, 0.85, 0.95]
rng = np.random.default_rng(20261222)
N_MC = 400_000
ion_to_blk = {}
for bi, (_, ions) in enumerate(BLOCKS):
    for ion in ions:
        ion_to_blk[ion] = bi
idx_map = {ion: i for i, ion in enumerate(ALL12)}
good_idx = np.array([idx_map[x] for x in GOOD])
poor_idx = np.array([idx_map[x] for x in POOR])
sq_g = np.array([idx_map[g] for g, _ in SAME_Q])
sq_b = np.array([idx_map[b] for _, b in SAME_Q])
hv_g = np.array([idx_map[g] for g, _ in HEAVY])
hv_b = np.array([idx_map[b] for _, b in HEAVY])
blk_arr = np.array([ion_to_blk[ion] for ion in ALL12])

def eval_mc(scores):
    # scores: (N, 12)
    g_s = scores[:, good_idx] # (N, 3)
    p_s = scores[:, poor_idx] # (N, 8)
    u = (p_s[:, None, :] < g_s[:, :, None]).sum(axis=(1, 2))
    pa = u <= 3
    pb = np.all(scores[:, sq_g] < scores[:, sq_b], axis=1)
    pc = np.all(scores[:, hv_g] < scores[:, hv_b], axis=1)
    return pa.mean(), pb.mean(), pc.mean(), (pa & pb).mean(), (pa & pb & pc).mean()

print(f"\nMonte Carlo Gaussian block-correlated null (8 chem blocks, N={N_MC:,}):")
for rho in [0.0, 0.3, 0.5, 0.7, 0.85, 0.95]:
    z_blk = rng.standard_normal((N_MC, len(BLOCKS)))
    eps = rng.standard_normal((N_MC, len(ALL12)))
    sc = np.sqrt(rho) * z_blk[:, blk_arr] + np.sqrt(1.0 - rho) * eps
    ma, mb, mc_, mab, mabc = eval_mc(sc)
    print(f"  rho={rho:.2f}: P(a)={ma:.5f}, P(b)={mb:.5f}, P(c)={mc_:.5f}, P(a+b+c)={mabc:.5f} ({mabc/float(p_abc):.2f}x IID)")

# 3. CHARGE-ONLY + SMALL NOISE NULL
print("\n=== 3. CHARGE-ONLY + SMALL NOISE NULL ===")
Q_MAP = {'Ag1':1, 'Mg2':2, 'Zn2':2, 'Al3':3, 'Y3':3, 'La3':3, 'Nd3':3, 'In3':3, 'Ga3':3, 'Si4':4, 'Sb5':5, 'Ta5':5}
# (i) Adversarial/best charge ordering: q=1 < q=4 < q=2 < q=3 < q=5 (or any of the charge orders that achieve U<=3)
# Exact over all 5! = 120 random permutations of charge levels q in {1,2,3,4,5}, with random tie-breaking within same q
# Within q=2: {Mg2, Zn2} -> 2! orders
# Within q=3: {Al3, Y3, La3, Nd3, In3, Ga3} -> 6! orders
# Within q=5: {Sb5, Ta5} -> 2! orders (irrelevant to G4!)
# Actually, given a permutation of charges (1..5):
# - Mg2 < Zn2 happens with prob 1/2 (independent of charge order)
# - Al3 < min(5 q3 poor) happens with prob 1/6 (independent of charge order)
# - Wait: U depends on whether Mg2 < Zn2! If Mg2 < Zn2, pair (Mg2, Zn2) adds 0 to U; else adds 1!
# So conditioned on (b) passing (which fixes Mg2 < Zn2, prob 1/12), U is DETERMINISTIC for a given charge order!
q_pass_abc = 0
q_pass_a = 0
q_pass_ac = 0
best_q_orders = []
for qperm in permutations([1, 2, 3, 4, 5]):
    qrank = {q: i for i, q in enumerate(qperm)}
    # Under (b), Mg2 < Zn2 always -> U_given_b
    u_given_b = 0
    for g in GOOD:
        for b in POOR:
            if qrank[Q_MAP[b]] < qrank[Q_MAP[g]]:
                u_given_b += 1
            elif Q_MAP[b] == Q_MAP[g]: # Mg2 vs Zn2 -> Mg2 < Zn2 under (b), so 0!
                pass
    # Under (c): Ag1 < Zn2, Y3, Ga3 => qrank[1] < min(qrank[2], qrank[3])
    c_ok = (qrank[1] < qrank[2]) and (qrank[1] < qrank[3])
    if u_given_b <= 3 and c_ok:
        q_pass_abc += 1
        best_q_orders.append((qperm, u_given_b))
    # For P(a) marginalized over Mg2 vs Zn2 (50/50):
    u_mg_gt_zn = u_given_b + 1
    q_pass_a += (0.5 if u_given_b <= 3 else 0) + (0.5 if u_mg_gt_zn <= 3 else 0)

p_charge_rand_abc = Fraction(q_pass_abc, 120) * Fraction(1, 12)
print(f"Random charge-level ordering (5!=120) + infinitesimal noise:")
print(f"  Charge orders passing (a)+(c) given (b): {q_pass_abc}/120 = {Fraction(q_pass_abc, 120)} ({float(q_pass_abc/120):.4f})")
print(f"  Exact P(a+b+c | random q-order + tiny noise) = {p_charge_rand_abc} = {float(p_charge_rand_abc):.6f} ({float(p_charge_rand_abc)/float(p_abc):.2f}x IID)")
print(f"  Adversarial/favorable q-order (e.g. 1<4<2<3<5) + tiny noise: P(a+b+c) = 1/12 = {1/12:.6f} ({(1/12)/float(p_abc):.2f}x IID!)")
print(f"  List of {len(best_q_orders)} favorable charge orders (q_order, U_given_Mg<Zn): {best_q_orders[:10]}")

# Also check monotone charge ordering: q=1 < 2 < 3 < 4 < 5 (i.e. score = +q + tiny noise)
# Here Si4 (q=4) > Zn2, Y3, La3, Nd3, In3, Ga3 -> 6 inversions, fails (a).
# What about |q - q_site| + noise? Let's check!
# Li site q=1, P site q=5:
# Ag1: 0, Mg2: 1, Zn2: 1, Al3..Ga3: 2, Si4: 1, Sb5: 0, Ta5: 0 -> Sb5, Ta5 beat Mg2, Si4 (4 inversions -> fails (a)).
# What about T*S entropy bias? Let's inspect EXACT T*S values on the 12 controls!
print("\n=== 4. T*S (823 K) MIXING ENTROPY ASYMMETRY ON THE 12 CONTROLS ===")
TS = mc['TS_eV_per_M']
ctrl_sites = {
    'Ag1': ['Li1'], 'Mg2': ['Li2'], 'Si4': ['Li4', 'P4'],
    'Zn2': ['Li2'], 'Y3': ['Li3', 'P3'], 'La3': ['Li3', 'P3'], 'Nd3': ['Li3', 'P3'],
    'In3': ['Li3', 'P3'], 'Ga3': ['Li3', 'P3'], 'Sb5': ['P5'], 'Ta5': ['P5'], 'Al3': ['Li3', 'P3']
}
for ion in ALL12:
    vals = {s: TS[s] for s in ctrl_sites[ion]}
    print(f"  {ion:4s}: {vals}")
print("\nKey T*S shifts in column ⑧_823 = ⑧_0 - T*S (negative shift = favors first ion, positive = HURTS first ion!):")
for g, b in HEAVY + [('Ag1', 'In3'), ('Ag1', 'La3'), ('Ag1', 'Nd3'), ('Si4', 'Y3'), ('Mg2', 'Y3'), ('Si4', 'Sb5')]:
    for sg in ctrl_sites[g]:
        for sb in ctrl_sites[b]:
            shift = TS[sb] - TS[sg] # added to (⑧_823(g) - ⑧_823(b)) relative to ⑧_0!
            print(f"  {g}({sg}) - {b}({sb}): Δ(⑧_823 - ⑧_0) = {shift:+.2f} eV  ({'HURTS ' + g if shift > 0 else 'helps ' + g})")

# 5. POWER & SINGLE-LABEL SENSITIVITY SIMULATION
print("\n=== 5. POWER & SENSITIVITY TO NOISE / SINGLE-LABEL ERRORS ===")
# Suppose true ΔE_sol (0 K):
# Good (Ag, Mg, Si) ~ mu_good = 0.0 eV, except Mg vs Zn separation = delta_mg_zn
# Poor (Zn, Y, La, Nd, In, Ga, Sb, Ta) ~ mu_poor = +0.5 or +0.8 eV, except Zn near Mg
# Al3: either truly soluble (mu_Al = 0.0) OR thermodynamically unfavorable as in muy2025 (mu_Al = +0.5 or +0.8)
for sigma in [0.10, 0.20, 0.30]:
    for mu_Al, d_mg_zn, desc in [
        (0.0, 0.50, "Ideal (all good=0, poor=0.5, Al=0)"),
        (0.0, 0.05, "Realistic Mg-Zn close (d_MgZn=0.05 eV, poor=0.5, Al=0)"),
        (0.5, 0.50, "Al3 unfavorable (Al=0.5 like muy2025, poor=0.5)"),
        (0.0, 0.20, "Moderate Mg-Zn (d_MgZn=0.20 eV, poor=0.5, Al=0) + 823K T*S!"),
    ]:
        N = 100_000
        mu = np.zeros(12)
        for ion in POOR:
            mu[idx_map[ion]] = 0.50
        mu[idx_map['Zn2']] = d_mg_zn
        mu[idx_map['Al3']] = mu_Al
        s0 = mu[None, :] + sigma * rng.standard_normal((N, 12))
        # Apply T*S shift assuming typical sites (Ag=Li1, Mg/Zn=Li2, Si=P4, q3=P3, q5=P5)
        ts_vec = np.array([TS['Li1'] if x=='Ag1' else TS['Li2'] if x in ('Mg2','Zn2') else TS['P4'] if x=='Si4' else TS['P5'] if x in ('Sb5','Ta5') else TS['P3'] for x in ALL12])
        s823 = s0 - ts_vec[None, :]
        # Check pass in s0 only vs BOTH s0 and s823
        def pass_mask(sc):
            g_s = sc[:, good_idx]; p_s = sc[:, poor_idx]
            u = (p_s[:, None, :] < g_s[:, :, None]).sum(axis=(1, 2))
            return (u <= 3) & np.all(sc[:, sq_g] < sc[:, sq_b], axis=1) & np.all(sc[:, hv_g] < sc[:, hv_b], axis=1)
        p0 = pass_mask(s0)
        p2 = p0 & pass_mask(s823)
        print(f"  sigma={sigma:.2f} | {desc:58s} | P(pass 0K)={p0.mean():.3f} | P(pass BOTH 0K&823K)={p2.mean():.3f}")

# 6. IMPROVED G4 CANDIDATE RULES (EXACT PROBABILITIES)
print("\n=== 6. IMPROVED G4 RULES — EXACT RANDOM-ORDER & BLOCK-NULL PROBABILITIES ===")
# Suppose we add Sn4 (soluble, Z=50, q=4) and Ca2 (soluble, Z=20, q=2) and verify Al3 (or drop Al3 if unverified)
# Option A (current labels, no new papers yet, replace Al3 fragile 5/5 with margin/rank rule? Wait: what if Al3 verified vs dropped?)
# Option B (after reading Adeli 2021 + Kang 2023 + Zhang 2020 -> add Ca2 and Sn4 to good, verify Al3):
# Let's compute exact probabilities for several concrete rules!

def block_exact_eval(good, poor, pairs, u_max, blocks):
    tot = factorial(len(blocks))
    hits = 0
    for perm in permutations(range(len(blocks))):
        rm = {}
        for pos, bi in enumerate(perm):
            for ion in blocks[bi][1]:
                rm[ion] = pos
        u = sum(1.0 if rm[b] < rm[g] else 0.5 if rm[b] == rm[g] else 0.0 for g in good for b in poor)
        if u <= u_max and all(rm[g] < rm[b] for g, b in pairs):
            hits += 1
    return Fraction(hits, tot)

# Current 11/12 labels:
# Rule 0 (Current): U <= 3, Mg<Zn, Al < 5 q3, Ag < Zn,Y,Ga
# Rule 1 (Current labels, stricter U <= 2, drop Al3 dependency if Zhang 2020 fails, keep Mg<Zn + Ag<Zn,Y,Ga):
p_r1, _, _ = exact_gate_prob(GOOD, POOR, [('Mg2','Zn2')] + HEAVY, 2)
b_r1 = block_exact_eval(GOOD, POOR, [('Mg2','Zn2')] + HEAVY, 2, [b for b in BLOCKS if b[0]!='Al3'])
print(f"  Rule R1 (no Al3, U<=2, Mg<Zn, Ag<Zn,Y,Ga):         IID={p_r1} ({float(p_r1):.5f}) | 7-chem-block={b_r1} ({float(b_r1):.5f})")

# Rule R2 (Current labels + Al3 verified, U <= 2, all 6 same-q + 3 anti-Z):
p_r2, _, _ = exact_gate_prob(GOOD, POOR, SAME_Q + HEAVY, 2)
b_r2 = block_exact_eval(GOOD, POOR, SAME_Q + HEAVY, 2, BLOCKS)
print(f"  Rule R2 (current + U<=2, all 9 pairs):             IID={p_r2} ({float(p_r2):.5f}) | 8-chem-block={b_r2} ({float(b_r2):.5f})")

# Rule R3 (Block-balanced U: collapse RE3={Y,La,Nd}, G13={In,Ga}, Q5={Sb,Ta} -> 4 poor blocks vs 3 good = 12 block-pairs, U_blk <= 1 + same-q + anti-Z)
# Wait: let's compute exact IID prob of block-mean rule or max-per-block rule!
# Even simpler: Rule R4 (with Sn4 added to good -> 4 good {Ag1,Mg2,Si4,Sn4} vs 8 poor = 32 pairs, U<=4, plus Sn4<Zn,Y,Ga,In anti-Z!):
GOOD_SN = ['Ag1', 'Mg2', 'Si4', 'Sn4']
HEAVY_SN = HEAVY + [('Sn4', 'Zn2'), ('Sn4', 'Y3'), ('Sn4', 'Ga3'), ('Sn4', 'In3')]
# Note Z(Sn)=50 > Z(Zn)=30, Z(Ga)=31, Z(Y)=39, Z(In)=49!
p_r4_noAl, _, _ = exact_gate_prob(GOOD_SN, POOR, [('Mg2','Zn2')] + HEAVY_SN, 4)
p_r4_withAl, _, _ = exact_gate_prob(GOOD_SN, POOR, SAME_Q + HEAVY_SN, 4)
BLOCKS_SN = BLOCKS + [('Sn4', ['Sn4'])]
b_r4_withAl = block_exact_eval(GOOD_SN, POOR, SAME_Q + HEAVY_SN, 4, BLOCKS_SN)
print(f"  Rule R4a (+Sn4 sol, no Al3, U<=4/32, 8 pairs):     IID={p_r4_noAl} ({float(p_r4_noAl):.5f})")
print(f"  Rule R4b (+Sn4 sol, +Al3, U<=4/32, 13 pairs):      IID={p_r4_withAl} ({float(p_r4_withAl):.5f}) | 9-chem-block={b_r4_withAl} ({float(b_r4_withAl):.5f})")

# Rule R5 (Relax fragile 100% hard-AND on Mg<Zn and Al<5 to allow <=1 near-tie/flip among same-q? Or require Al < median(q3) and block-level U!)
# Wait: check exact IID prob if we require:
#   (a') 0-inversion or <=1 block inversion on the 4 poor chemistry families: (Mg/Ag/Si) vs (Zn, RE3_med, G13_med, Q5_med),
#   PLUS (b') same-q: Mg<Zn & Al<4/5 q3 (allow 1/5 flip in q3?),
#   PLUS (c') Ag < Zn, Y, Ga
# Let's compute exact IID prob for U<=3 + (Mg<Zn) + (>=4 of 5 Al<q3) + (Ag<Zn,Y,Ga):
def exact_soft_al(u_max, al_min_wins):
    # Brute force over 12! is too big, use DP over 12 items tracking mask, u, al_wins!
    names = ALL12
    at = {n: i for i, n in enumerate(names)}
    q3p = {at[x] for x in ['Y3','La3','Nd3','In3','Ga3']}
    al_i = at['Al3']
    need = defaultdict(int)
    for g, b in [('Mg2','Zn2')] + HEAVY:
        need[at[b]] |= 1 << at[g]
    goods_mask = sum(1 << at[g] for g in GOOD)
    poors_set = {at[p] for p in POOR}
    # state[(mask, u, al_wins)] = count; al_wins = number of q3p placed AFTER Al3 (i.e., when Al3 is placed, how many q3p are NOT yet in mask)
    state = {(0, 0, -1): 1}
    for _ in names:
        nxt = defaultdict(int)
        for (mask, u, aw), k in state.items():
            for i in range(len(names)):
                if (mask >> i) & 1 or (need[i] & ~mask):
                    continue
                add = bin(goods_mask & ~mask).count('1') if i in poors_set else 0
                if u + add > u_max:
                    continue
                if i == al_i:
                    rem_q3 = sum(1 for j in q3p if not ((mask >> j) & 1))
                    if rem_q3 < al_min_wins:
                        continue
                    naw = rem_q3
                else:
                    naw = aw
                nxt[(mask | (1 << i), u + add, naw)] += k
        state = nxt
    hit = sum(state.values())
    return Fraction(hit, factorial(len(names)))

for u_m in [2, 3]:
    for al_w in [4, 5]:
        pr = exact_soft_al(u_m, al_w)
        print(f"  Rule soft-Al (U<={u_m}, Mg<Zn, Al beats >={al_w}/5 q3, Ag<3): IID={pr} = {float(pr):.6f}")
