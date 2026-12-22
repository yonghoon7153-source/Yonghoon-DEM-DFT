import json
import numpy as np

ROOT = '/tmp/gw_review_cd0a03148'
card = json.loads(open(f'{ROOT}/db/properties/space_htcs_estimand_2026_12_22.json').read())
designs = json.loads(open(f'{ROOT}/db/properties/space_htcs_designs.json').read())['designs']
mc = card['machine (도구가 읽는 칸)']
g4 = mc['G4']
GOOD = ['Ag1', 'Mg2', 'Si4']
POOR = ['Zn2', 'Y3', 'La3', 'Nd3', 'In3', 'Ga3', 'Sb5', 'Ta5']
PAIR_ONLY = ['Al3']
ALL12 = GOOD + POOR + PAIR_ONLY
SAME_Q = [tuple(p) for p in g4['same_q_pairs']]
HEAVY = [tuple(p) for p in g4['heavy_pairs']]
EL = {x: x[:-1] for x in ALL12}
Q = {x: int(x[-1]) for x in ALL12}

# Import base dicts by re-running or defining targeted new ones
from q4_wrong_reason_descriptors import (
    R6, R4, R6_LI, R6_P, R4_LI, R4_P, SITES, CHI_PAULING, CHI_ALLEN, ETA_ION,
    K_TH, SIGMA_E, DENSITY, CP_MASS, BULK_MOD, TMELT, ECOH, T_DEBYE,
    DHF_SULFIDE_PER_M, DHF_SULFIDE_PER_S, DHF_CHLORIDE_PER_M, DHF_OXIDE_PER_M,
    test_desc,
)
from ase.data import atomic_numbers, atomic_masses

# Extra physically motivated & wrong-reason descriptors (20+ more -> ~88 total!)
# 1. Thermal diffusivity alpha = k_th / (rho * Cp) [mm^2/s]
THERM_DIFF = {x: K_TH[EL[x]] / (DENSITY[EL[x]] * CP_MASS[EL[x]] * 1000.0) for x in ALL12}
# 2. Specific bulk modulus B / rho
SPEC_BULK = {x: BULK_MOD[EL[x]] / DENSITY[EL[x]] for x in ALL12}
# 3. Young's modulus E (GPa, CRC)
YOUNG = {'Ag': 83, 'Mg': 45, 'Si': 150, 'Zn': 108, 'Y': 63.5, 'La': 36.6, 'Nd': 41.4, 'In': 11, 'Ga': 9.8, 'Sb': 55, 'Ta': 186, 'Al': 70}
# 4. Shear modulus G (GPa, CRC)
SHEAR = {'Ag': 30, 'Mg': 17, 'Si': 62, 'Zn': 43, 'Y': 25.6, 'La': 14.3, 'Nd': 16.3, 'In': 3.7, 'Ga': 6.6, 'Sb': 20, 'Ta': 69, 'Al': 26}
# 5. Work function (eV, CRC / Michaelson)
WORK_FN = {'Ag': 4.26, 'Mg': 3.66, 'Si': 4.85, 'Zn': 4.33, 'Y': 3.1, 'La': 3.5, 'Nd': 3.2, 'In': 4.12, 'Ga': 4.2, 'Sb': 4.55, 'Ta': 4.25, 'Al': 4.28}
# 6. Electron affinity (eV, CRC)
EA_ATOM = {'Ag': 1.302, 'Mg': -0.40, 'Si': 1.389, 'Zn': -0.60, 'Y': 0.307, 'La': 0.558, 'Nd': 0.16, 'In': 0.384, 'Ga': 0.43, 'Sb': 1.046, 'Ta': 0.322, 'Al': 0.433}
# 7. Bond dissociation energy D0(M-S) diatomic gas (kJ/mol, CRC Luo 2007)
D0_MS = {'Ag': 217, 'Mg': 234, 'Si': 617, 'Zn': 224.8, 'Y': 528.4, 'La': 573, 'Nd': 474, 'In': 289, 'Ga': 398, 'Sb': 379, 'Ta': 600, 'Al': 374}
# 8. Binary sulfide melting point (K) — proxy for refractory competing sulfide stability
TMELT_MS = {'Ag1': 1109, 'Mg2': 2273, 'Si4': 1363, 'Zn2': 2100, 'Y3': 1873, 'La3': 2383, 'Nd3': 2283, 'In3': 1323, 'Ga3': 1363, 'Sb5': 823, 'Ta5': 1573, 'Al3': 1373}
# 9. Quadratic elastic misfit strain energy proxy: min_site ((r_M - r_site)/r_site)^2
STRAIN6 = {x: min(((R6[x] - (R6_LI if s=='Li' else R6_P))/(R6_LI if s=='Li' else R6_P))**2 for s in SITES[x]) for x in ALL12}
# 10. Charge mismatch |q - q_site| + alpha * strain (Hume-Rothery + aliovalent penalty — a "plausible wrong physics" heuristic!)
# Test simple 2-term combinations:
#   A. |q - q_site| (card's charge_gap)
Q_GAP = {x: min(abs(Q[x] - (1 if s=='Li' else 5)) for s in SITES[x]) for x in ALL12}
#   B. |q - q_site| + c * |r6 - r_site|
#   C. Number of vacancies/interstitials created (|Delta N_Li| = q-1 on Li, |5-q| on P)
DN_LI = {x: min((Q[x]-1) if s=='Li' else abs(5-Q[x]) for s in SITES[x]) for x in ALL12}
#   D. Card's own T*S(823K) alone! (min site or max site)
TS_MAP = mc['TS_eV_per_M']
TS_MIN = {x: min(TS_MAP[f'{s}{Q[x]}'] for s in SITES[x]) for x in ALL12}
TS_MAX = {x: max(TS_MAP[f'{s}{Q[x]}'] for s in SITES[x]) for x in ALL12}
#   E. Number of symmetrically distinct basic configs (from card geometry!)
NCONF_MAP = mc['geometry']['서로_다른_배치']
NCONF_MIN = {x: min(NCONF_MAP[f'{s}{Q[x]}'] for s in SITES[x]) for x in ALL12}
#   F. Number of S6 binary compounds in space_htcs_designs.json!
N_S6 = {d['id']: len(d['compounds']) for d in designs if d['id'] in ALL12}
#   G. Binary sulfide stability vs host: dHf(M_a S_b)/M - q/2 * dHf(Li2S = -441 kJ/mol -> -220.5/Li) -> relative to Li2S!
#      Wait: Li2S = -441.4 kJ/mol per S (-220.7 per eq). P2S5 = -215 kJ/mol per P? Actually MP P2S5 ~ -53 kJ/mol per S.
#      Reaction M_S_x + Li_comp -> Li2S-normalized sulfide driving force:
DHF_REL_LI2S = {x: DHF_SULFIDE_PER_S[x] - (-441.4) for x in ALL12}
#   H. Crystal lattice energy proxy (Kapustinskii-like): q * 2 / (r6 + 1.84) for M-S (S^2- radius = 1.84 A)
U_KAP_MS = {x: (Q[x] * 2.0) / (R6[x] + 1.84) for x in ALL12}
#   I. Pure elemental heat of fusion (kJ/mol, CRC)
HFUS = {'Ag': 11.28, 'Mg': 8.48, 'Si': 50.21, 'Zn': 7.32, 'Y': 11.42, 'La': 6.20, 'Nd': 7.14, 'In': 3.28, 'Ga': 5.59, 'Sb': 19.79, 'Ta': 36.57, 'Al': 10.71}
#   J. Heat of vaporization (kJ/mol, CRC)
HVAP = {'Ag': 258, 'Mg': 128, 'Si': 359, 'Zn': 123.6, 'Y': 365, 'La': 402, 'Nd': 289, 'In': 231.8, 'Ga': 254, 'Sb': 193.4, 'Ta': 732.8, 'Al': 294}
#   K. Purely accidental/non-physical: year of discovery / alphabetical / cost ($/kg log10)!
COST_USD_KG = {'Ag': 800, 'Mg': 3.0, 'Si': 2.5, 'Zn': 2.8, 'Y': 35, 'La': 5.0, 'Nd': 80, 'In': 300, 'Ga': 250, 'Sb': 15, 'Ta': 250, 'Al': 2.5}
#   L. Electrical resistivity (nOhm*m) = inverse of sigma_e
#   M. Thermal expansion coefficient alpha_L (10^-6 /K, CRC 298 K)
ALPHA_TH = {'Ag': 18.9, 'Mg': 24.8, 'Si': 2.6, 'Zn': 30.2, 'Y': 10.6, 'La': 12.1, 'Nd': 9.6, 'In': 32.1, 'Ga': 18.0, 'Sb': 11.0, 'Ta': 6.3, 'Al': 23.1}
#   N. Pauling ionic character of M-S bond: 1 - exp(-0.25*(2.58 - chi_M)^2)
IONICITY_MS = {x: 1.0 - np.exp(-0.25 * (2.58 - CHI_PAULING[EL[x]])**2) for x in ALL12}

EXTRA = {
    'thermal_diffusivity': THERM_DIFF,
    'specific_bulk_B_over_rho': SPEC_BULK,
    'Young_modulus_GPa': {x: YOUNG[EL[x]] for x in ALL12},
    'Shear_modulus_GPa': {x: SHEAR[EL[x]] for x in ALL12},
    'work_function_eV': {x: WORK_FN[EL[x]] for x in ALL12},
    'electron_affinity_eV': {x: EA_ATOM[EL[x]] for x in ALL12},
    'D0_MS_bond_kJmol': {x: D0_MS[EL[x]] for x in ALL12},
    'Tmelt_sulfide_K': TMELT_MS,
    'misfit_strain_sq_r6': STRAIN6,
    'charge_gap_|q-q_site|': Q_GAP,
    'TS_823K_min_site': TS_MIN,
    'TS_823K_max_site': TS_MAX,
    'n_distinct_configs_min': NCONF_MIN,
    'n_S6_binary_compounds': N_S6,
    'dHf_MS_rel_Li2S': DHF_REL_LI2S,
    'Kapustinskii_MS_proxy': U_KAP_MS,
    'heat_of_fusion_kJmol': {x: HFUS[EL[x]] for x in ALL12},
    'heat_of_vaporization': {x: HVAP[EL[x]] for x in ALL12},
    'commodity_cost_USD_kg': {x: COST_USD_KG[EL[x]] for x in ALL12},
    'thermal_expansion_ppmK': {x: ALPHA_TH[EL[x]] for x in ALL12},
    'Pauling_ionicity_MS': IONICITY_MS,
}

print(f"Extra descriptors tested: {len(EXTRA)} (combined total = {66 + len(EXTRA)} descriptors, {2*(66+len(EXTRA))} directional tests)")
for name, vals in EXTRA.items():
    for sign, dstr in [(+1, 'lower=sol'), (-1, 'higher=sol')]:
        u, bh, ch, pa, pb, pc = test_desc(vals, sign)
        if pa and pb and pc:
            print(f"  *** PASS ALL *** {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")
        elif pa and pb:
            print(f"  (a)+(b) only :   {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")
        elif (u <= 4.0 and bh >= 5) or (pa and pc):
            print(f"  near/partial :   {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")

# Inspect thermal_diffusivity details
print("\n=== thermal_diffusivity values ===")
for k in sorted(ALL12, key=lambda x: -THERM_DIFF[x]):
    tag = 'SOL' if k in GOOD else ('PAIR' if k in PAIR_ONLY else 'INSOL')
    print(f"  {k:4s} [{tag:5s}]: alpha={THERM_DIFF[k]:.4f} (k={K_TH[EL[k]]}, rho={DENSITY[EL[k]]}, Cp={CP_MASS[EL[k]]})")

# Check 2-parameter wrong-reason combinations that have simple physical meaning!
# E.g. score = a * |q - q_site| + b * r_ionic_CN6  OR  score = a * charge_gap + b * Z
print("\n=== 2-PARAMETER WRONG-REASON HEURISTICS ===")
# 1. Charge-gap + ionic radius: |q - q_site| + w * r6
for w in [0.1, 0.5, 1.0, 2.0, 5.0]:
    sc = {x: Q_GAP[x] + w * R6[x] for x in ALL12}
    u, bh, ch, pa, pb, pc = test_desc(sc, +1)
    print(f"  |q-q_site| + {w:.1f}*r6 (lower=sol): U={u:4.1f}, b={bh}/6, c={ch}/3 -> {'PASS' if (pa and pb and pc) else 'fail'}")
# 2. Charge-gap + Z: |q - q_site| + w * (Z/50)
for w in [0.2, 0.5, 1.0, 2.0]:
    sc = {x: Q_GAP[x] + w * (atomic_numbers[EL[x]]/50.0) for x in ALL12}
    u, bh, ch, pa, pb, pc = test_desc(sc, +1)
    print(f"  |q-q_site| + {w:.1f}*(Z/50):         U={u:4.1f}, b={bh}/6, c={ch}/3 -> {'PASS' if (pa and pb and pc) else 'fail'}")
# 3. Monotone charge-penalty for q=3,5 (e.g. UMA systematic P-site or 3+ defect-cluster bias!) + r6:
#    Suppose UMA simply overestimates high-charge/trivalent formation energies AND prefers smaller ions within same q:
#    sc = q_bias(q) + r6, where q_bias(1,2,4)=0, q_bias(3,5)=+1.0 (pure systematic bias + trivial size trend!)
sc_bias_r6 = {x: (0.0 if Q[x] in (1, 2, 4) else 1.0) + 0.5 * R6[x] for x in ALL12}
u, bh, ch, pa, pb, pc = test_desc(sc_bias_r6, +1)
print(f"  q-bias(3,5)+0.5*r6 (lower=sol):  U={u:4.1f}, b={bh}/6, c={ch}/3 -> {'PASS' if (pa and pb and pc) else 'fail'}")
# 4. PURE ionic-radius-mismatch WITHOUT Ag? No, WITH Ag! Check: what if a model has charge-only bias (q=1<4<2<3<5) + r6?
sc_qorder_r6 = {x: {1:0.0, 4:0.2, 2:0.5, 3:1.0, 5:1.5}[Q[x]] + 0.3 * R6[x] for x in ALL12}
u, bh, ch, pa, pb, pc = test_desc(sc_qorder_r6, +1)
print(f"  q-order(1<4<2<3<5)+0.3*r6:       U={u:4.1f}, b={bh}/6, c={ch}/3 -> {'PASS' if (pa and pb and pc) else 'fail'}")

# Now map thermal_conductivity AND thermal_diffusivity onto ALL 76 dopants (48 eligible)!
# CRC 300 K thermal conductivity (W/mK) for all 58 elements in designs!
K_TH_ALL = {
    'Ag': 429, 'Al': 237, 'Au': 318, 'B': 27.4, 'Ba': 18.4, 'Bi': 7.97, 'Ca': 201,
    'Ce': 11.3, 'Co': 100, 'Cr': 93.9, 'Cs': 35.9, 'Cu': 401, 'Dy': 10.7, 'Er': 14.5,
    'Eu': 13.9, 'Fe': 80.4, 'Ga': 40.6, 'Gd': 10.6, 'Ge': 60.2, 'Hf': 23.0, 'Ho': 16.2,
    'In': 81.8, 'Ir': 147, 'K': 102.5, 'La': 13.4, 'Lu': 16.4, 'Mg': 156, 'Mn': 7.81,
    'Mo': 138, 'Na': 142, 'Nb': 53.7, 'Nd': 16.5, 'Ni': 90.9, 'Os': 87.6, 'Pd': 71.8,
    'Pr': 12.5, 'Pt': 71.6, 'Rb': 58.2, 'Re': 48.0, 'Rh': 150, 'Ru': 117, 'Sb': 24.4,
    'Sc': 15.8, 'Si': 149, 'Sm': 13.3, 'Sn': 66.8, 'Sr': 35.3, 'Ta': 57.5, 'Tb': 11.1,
    'Te': 3.0, 'Ti': 21.9, 'Tm': 16.9, 'V': 30.7, 'W': 173, 'Y': 17.2, 'Yb': 38.5,
    'Zn': 116, 'Zr': 22.6
}
# Check missing
missing = set(d['M'] for d in designs) - set(K_TH_ALL)
assert not missing, f"Missing: {missing}"

# Apply card's EXACT grading rule to -K_TH (lower = more soluble, with w8 = 0 for deterministic table)
# T_sol = max(-K_TH of good) = -149; T_insol = min(-K_TH of poor) = -116
# So soluble: k >= 149; insoluble: k <= 116; undecided: 116 < k < 149!
print("\n=== WHAT MAP DOES thermal_conductivity (PASSING G4 WITH U=0, 6/6, 3/3!) PRODUCE ON ALL 76 DOPANTS? ===")
sol_all, und_all, ins_all = [], [], []
sol_elig = []
for d in designs:
    k = K_TH_ALL[d['M']]
    if k >= 149:
        sol_all.append((d['id'], k, d['shortlist_ok'], d['q']))
        if d['shortlist_ok']:
            sol_elig.append((d['id'], k, d['q']))
    elif k <= 116:
        ins_all.append((d['id'], k, d['shortlist_ok'], d['q']))
    else:
        und_all.append((d['id'], k, d['shortlist_ok'], d['q']))
print(f"  All 76: soluble={len(sol_all)}, undecided={len(und_all)}, insoluble={len(ins_all)}")
print(f"  Soluble (all 76): {[(x[0], x[1], 'elig' if x[2] else 'excl') for x in sorted(sol_all, key=lambda t: -t[1])]}")
print(f"  Undecided (all 76): {[(x[0], x[1], 'elig' if x[2] else 'excl') for x in sorted(und_all, key=lambda t: -t[1])]}")
print(f"  Notable FALSE INSOLUBLES (known soluble/high-solubility dopants!): Ge4(k={K_TH_ALL['Ge']}), Sn4(k={K_TH_ALL['Sn']}), Na1(k={K_TH_ALL['Na']}->undec)")
print(f"  Notable FALSE SOLUBLES (absurd!): W4/W6(k={K_TH_ALL['W']}), Au3(k={K_TH_ALL['Au']}), Rh3(k={K_TH_ALL['Rh']}), Cu1/Cu2(k={K_TH_ALL['Cu']})")
