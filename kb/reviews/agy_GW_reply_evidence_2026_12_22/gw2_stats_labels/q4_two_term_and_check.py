import json, subprocess
from ase.data import atomic_numbers

ROOT = '/tmp/gw_review_cd0a03148'
# 1. Run htcs_designs.py check (read-only)
res = subprocess.run(['/tmp/venv_agy_theta/bin/python', f'{ROOT}/tools/space/htcs_designs.py', 'check'],
                     capture_output=True, text=True)
print("=== htcs_designs.py check ===")
print("exit:", res.returncode, "stdout:", res.stdout.strip(), "stderr:", res.stderr.strip())

# 2. Check |q - q_site| + c * Z on BOTH 0K and 823K and map on all 76 dopants!
card = json.loads(open(f'{ROOT}/db/properties/space_htcs_estimand_2026_12_22.json').read())
designs = json.loads(open(f'{ROOT}/db/properties/space_htcs_designs.json').read())['designs']
mc = card['machine (도구가 읽는 칸)']
TS = mc['TS_eV_per_M']
g4 = mc['G4']
GOOD = ['Ag1', 'Mg2', 'Si4']
POOR = ['Zn2', 'Y3', 'La3', 'Nd3', 'In3', 'Ga3', 'Sb5', 'Ta5']
ALL12 = GOOD + POOR + ['Al3']
SAME_Q = [tuple(p) for p in g4['same_q_pairs']]
HEAVY = [tuple(p) for p in g4['heavy_pairs']]

def site_info(m, q):
    cells = []
    if q <= 4:
        cells.append(('Li', abs(q - 1), TS[f'Li{q}']))
    if q >= 3:
        cells.append(('P', abs(q - 5), TS[f'P{q}']))
    return cells

# Test model: E0(cell) = A * |q - q_site| + B * Z (in eV, e.g. A = 1.0 eV per charge mismatch, B = 0.04 eV per Z)
# Check pass in BOTH ⑧_0 AND ⑧_823!
def eval_model_two_col(A, B):
    s0, s8 = {}, {}
    for x in ALL12:
        m, q = x[:-1], int(x[-1])
        z = atomic_numbers[m]
        cs = site_info(m, q)
        s0[x] = min(A * qg + B * z for _, qg, _ in cs)
        s8[x] = min(A * qg + B * z - ts for _, qg, ts in cs)
    def ok(s):
        u = sum(1.0 if s[b] < s[g] else 0.5 if s[b] == s[g] else 0.0 for g in GOOD for b in POOR)
        pb = all(s[g] < s[b] for g, b in SAME_Q)
        pc = all(s[g] < s[b] for g, b in HEAVY)
        return u, pb, pc, (u <= 3 and pb and pc)
    return ok(s0), ok(s8), s0, s8

print("\n=== 2-TERM WRONG-REASON MODEL E0 = A*|q-q_site| + B*Z IN BOTH 0K AND 823K ===")
for A, B in [(1.0, 0.03), (1.0, 0.04), (1.5, 0.05), (2.0, 0.06)]:
    r0, r8, s0, s8 = eval_model_two_col(A, B)
    print(f"  A={A:.1f}, B={B:.2f}: 0K(U={r0[0]}, b={r0[1]}, c={r0[2]}, pass={r0[3]}) | 823K(U={r8[0]}, b={r8[1]}, c={r8[2]}, pass={r8[3]})")

# Map A=1.5, B=0.05 (passes BOTH 0K and 823K with U=0, 6/6, 3/3!) onto all 76 dopants!
r0, r8, s0, s8 = eval_model_two_col(1.5, 0.05)
t_sol0 = max(s0[g] for g in GOOD); t_ins0 = min(s0[p] for p in POOR)
t_sol8 = max(s8[g] for g in GOOD); t_ins8 = min(s8[p] for p in POOR)
w8 = 0.10
print(f"\n  Detailed map for E0 = 1.5*|q-q_site| + 0.05*Z (PASSES G4 U=0/24, 6/6, 3/3 in BOTH 0K and 823K!):")
print(f"    0K  : T_sol={t_sol0:.2f} (Ag1={s0['Ag1']:.2f}, Mg2={s0['Mg2']:.2f}, Si4={s0['Si4']:.2f}) | T_ins={t_ins0:.2f} (Sb5={s0['Sb5']:.2f}, Zn2={s0['Zn2']:.2f})")
print(f"    823K: T_sol={t_sol8:.2f} (Ag1={s8['Ag1']:.2f}, Mg2={s8['Mg2']:.2f}, Si4={s8['Si4']:.2f}) | T_ins={t_ins8:.2f} (Zn2={s8['Zn2']:.2f}, Sb5={s8['Sb5']:.2f})")
sol_76 = []
for d in designs:
    m, q = d['M'], d['q']
    z = atomic_numbers[m]
    cs = site_info(m, q)
    e0 = min(1.5 * qg + 0.05 * z for _, qg, _ in cs)
    e8 = min(1.5 * qg + 0.05 * z - ts for _, qg, ts in cs)
    g0_ok = (e0 <= t_sol0) and (e0 <= t_ins0 - w8)
    g8_ok = (e8 <= t_sol8) and (e8 <= t_ins8 - w8)
    if g0_ok and g8_ok:
        sol_76.append((d['id'], round(e0, 2), round(e8, 2), d['shortlist_ok'], q))
print(f"    Graded SOLUBLE ({len(sol_76)}/76): {sorted(sol_76, key=lambda x: (x[4], x[1]))}")
print("    Absurd picks: Na1, K1, Rb1 (1.52 A giant alkali!), V5, Nb5, Ca2, Ti4, Ge4, Cr6, Te4...")
print("    Absurd misses: Sn4 (Z=50, 1.5+2.5=4.0 -> INSOLUBLE!), Sr2 (Z=38 -> INSOLUBLE!), Ba2 (Z=56 -> INSOLUBLE!)")

# 3. Check 10-14 dissolution card brief summary
c1014 = json.loads(open(f'{ROOT}/db/properties/cascade_dissolution_energy_demo_readout_2026_10_14.json').read())
print("\n=== 10-14 demo readout keys & verdict ===")
for k in ['decision', 'status', 'verdict', '결론', 'summary']:
    if k in c1014:
        print(f"  {k}: {str(c1014[k])[:200]}")
