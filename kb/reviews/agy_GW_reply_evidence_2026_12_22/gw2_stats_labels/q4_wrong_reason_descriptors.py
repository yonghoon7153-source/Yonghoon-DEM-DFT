import json
import numpy as np
from ase.data import atomic_numbers, atomic_masses, covalent_radii

# Load designs and card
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

# Card's site assignment (§1b): q<=2 -> Li, q=3,4 -> both (Li & P), q>=5 -> P
SITES = {
    'Ag1': ['Li'], 'Mg2': ['Li'], 'Zn2': ['Li'],
    'Al3': ['Li', 'P'], 'Y3': ['Li', 'P'], 'La3': ['Li', 'P'], 'Nd3': ['Li', 'P'], 'In3': ['Li', 'P'], 'Ga3': ['Li', 'P'],
    'Si4': ['Li', 'P'],
    'Sb5': ['P'], 'Ta5': ['P'],
}

# 1. Shannon (1976) effective ionic radii (Angstrom) — exact CN=6 for all 12 + Li+(0.76), P5+(0.38)
R6 = {
    'Ag1': 1.15, 'Mg2': 0.72, 'Si4': 0.40,
    'Zn2': 0.74, 'Y3': 0.90, 'La3': 1.032, 'Nd3': 0.983,
    'In3': 0.80, 'Ga3': 0.62, 'Sb5': 0.60, 'Ta5': 0.64, 'Al3': 0.535,
}
R6_LI, R6_P = 0.76, 0.38

# Shannon (1976) CN=4 where tabulated; for Y3, La3, Nd3, Sb5, Ta5 (not in CN=4 table) use standard tetrahedral bond-valence / r6-0.14 extrapolation (flagged)
R4 = {
    'Ag1': 1.00, 'Mg2': 0.57, 'Si4': 0.26,
    'Zn2': 0.60, 'Y3': 0.76, 'La3': 0.89, 'Nd3': 0.84,
    'In3': 0.62, 'Ga3': 0.47, 'Sb5': 0.46, 'Ta5': 0.50, 'Al3': 0.39,
}
R4_LI, R4_P = 0.59, 0.17

# 2. Electronegativity scales (elemental)
# Pauling (CRC Handbook / Allred 1961)
CHI_PAULING = {'Ag': 1.93, 'Mg': 1.31, 'Si': 1.90, 'Zn': 1.65, 'Y': 1.22, 'La': 1.10, 'Nd': 1.14, 'In': 1.78, 'Ga': 1.81, 'Sb': 2.05, 'Ta': 1.50, 'Al': 1.61}
CHI_LI_P, CHI_P_P, CHI_S_P = 0.98, 2.19, 2.58

# Allen (1989, JACS 111, 9003 / Mann et al. 2000)
CHI_ALLEN = {'Ag': 1.87, 'Mg': 1.293, 'Si': 1.916, 'Zn': 1.588, 'Y': 1.12, 'La': 1.08, 'Nd': 1.09, 'In': 1.656, 'Ga': 1.756, 'Sb': 1.984, 'Ta': 1.34, 'Al': 1.613}

# Allred-Rochow (1958 / Little-Jones)
CHI_AR = {'Ag': 1.42, 'Mg': 1.23, 'Si': 1.74, 'Zn': 1.66, 'Y': 1.11, 'La': 1.08, 'Nd': 1.07, 'In': 1.49, 'Ga': 1.82, 'Sb': 1.82, 'Ta': 1.33, 'Al': 1.47}

# Zhang (1982) ionic electronegativity chi_ion (for M^{q+}) / Li & Xue (2006) ion electronegativity
# Also Sanderson electronegativity
CHI_SANDERSON = {'Ag': 1.83, 'Mg': 1.32, 'Si': 2.14, 'Zn': 2.23, 'Y': 0.65, 'La': 0.88, 'Nd': 0.90, 'In': 2.14, 'Ga': 2.42, 'Sb': 2.46, 'Ta': 1.17, 'Al': 1.71}

# 3. NIST Ionization Energies (eV): [I1, I2, I3, I4, I5, I6]
IE = {
    'Ag': [7.576, 21.49, 34.83, 52.0, 70.0, 89.0],
    'Mg': [7.646, 15.035, 80.144, 109.265, 141.27, 186.76],
    'Si': [8.152, 16.346, 33.493, 45.142, 166.767, 205.27],
    'Zn': [9.394, 17.964, 39.723, 59.4, 82.6, 108.0],
    'Y':  [6.217, 12.224, 20.524, 60.597, 77.0, 93.0],
    'La': [5.577, 11.060, 19.177, 49.95, 61.6, 74.0],
    'Nd': [5.525, 10.73, 22.1, 40.41, 60.0, 76.0],
    'In': [5.786, 18.870, 28.03, 54.0, 70.0, 98.0],
    'Ga': [5.999, 20.515, 30.71, 64.0, 87.0, 112.0],
    'Sb': [8.608, 16.63, 25.3, 44.2, 56.0, 108.0],
    'Ta': [7.550, 16.2, 23.1, 35.0, 48.3, 94.0],
    'Al': [5.986, 18.829, 28.448, 119.992, 153.825, 190.49],
}
# Parr & Pearson (1983, JACS 105, 7512; Pearson 1988 Inorg. Chem. 27, 734) absolute hardness of M^{q+}:
# eta(M^{q+}) = (I_{q+1} - I_q) / 2
# Mulliken absolute electronegativity of M^{q+}: chi_M(M^{q+}) = (I_{q+1} + I_q) / 2
ETA_ION = {x: 0.5 * (IE[EL[x]][Q[x]] - IE[EL[x]][Q[x] - 1]) for x in ALL12}
CHI_MULLIKEN_ION = {x: 0.5 * (IE[EL[x]][Q[x]] + IE[EL[x]][Q[x] - 1]) for x in ALL12}
I_1 = {x: IE[EL[x]][0] for x in ALL12}
I_Q = {x: IE[EL[x]][Q[x] - 1] for x in ALL12}
I_QPLUS1 = {x: IE[EL[x]][Q[x]] for x in ALL12}
I_SUM_MEAN = {x: sum(IE[EL[x]][:Q[x]]) / Q[x] for x in ALL12}
I_SUM = {x: sum(IE[EL[x]][:Q[x]]) for x in ALL12}

# 4. Ion electronic polarizability alpha_D (Angstrom^3, Shannon & Fischer 2016 / Pauling-Tessman-Kahn / Fajans-Joos)
# Free/crystal ionic polarizabilities (A^3):
ALPHA_ION = {
    'Ag1': 1.72, 'Mg2': 0.094, 'Si4': 0.0165,
    'Zn2': 0.283, 'Y3': 0.55, 'La3': 1.04, 'Nd3': 0.90,
    'In3': 0.66, 'Ga3': 0.195, 'Sb5': 0.35, 'Ta5': 0.48, 'Al3': 0.052,
}
# Neutral atom dipole polarizability (Schwerdtfeger & Nagle 2019, a.u.)
ALPHA_ATOM = {'Ag': 55.0, 'Mg': 71.2, 'Si': 37.3, 'Zn': 38.67, 'Y': 162.0, 'La': 215.0, 'Nd': 208.0, 'In': 62.0, 'Ga': 50.0, 'Sb': 43.0, 'Ta': 131.0, 'Al': 57.8}

# 5. Standard reduction potential E0(M^{q+}/M) vs SHE (V, CRC Handbook)
# Note: for Si4+ (SiO2/Si -0.86, SiF6^2-/Si -1.24), Ta5+ (Ta2O5/Ta -0.75), Sb5+ (Sb2O5/Sb +0.68 / SbO2+/Sb +0.21)
E0_RED = {
    'Ag1': +0.800, 'Mg2': -2.372, 'Si4': -0.857,
    'Zn2': -0.762, 'Y3': -2.372, 'La3': -2.379, 'Nd3': -2.323,
    'In3': -0.338, 'Ga3': -0.549, 'Sb5': +0.581, 'Ta5': -0.750, 'Al3': -1.662,
}

# 6. Elemental physical & table properties (CRC Handbook / Kittel / Pettifor 1984 / pymatgen)
# Melting point (K)
TMELT = {'Ag': 1234.93, 'Mg': 923.0, 'Si': 1687.0, 'Zn': 692.68, 'Y': 1799.0, 'La': 1193.0, 'Nd': 1297.0, 'In': 429.75, 'Ga': 302.91, 'Sb': 903.78, 'Ta': 3290.0, 'Al': 933.47}
# Boiling point (K)
TBOIL = {'Ag': 2435.0, 'Mg': 1363.0, 'Si': 3538.0, 'Zn': 1180.0, 'Y': 3609.0, 'La': 3737.0, 'Nd': 3347.0, 'In': 2345.0, 'Ga': 2477.0, 'Sb': 1860.0, 'Ta': 5731.0, 'Al': 2743.0}
# Elemental solid density (g/cm^3, 298 K)
DENSITY = {'Ag': 10.49, 'Mg': 1.738, 'Si': 2.329, 'Zn': 7.14, 'Y': 4.472, 'La': 6.162, 'Nd': 7.01, 'In': 7.31, 'Ga': 5.91, 'Sb': 6.697, 'Ta': 16.69, 'Al': 2.70}
# Molar volume (cm^3/mol)
MOL_VOL = {e: atomic_masses[atomic_numbers[e]] / DENSITY[e] for e in DENSITY}
# Cohesive energy (eV/atom, Kittel Table 1.1)
ECOH = {'Ag': 2.95, 'Mg': 1.51, 'Si': 4.63, 'Zn': 1.35, 'Y': 4.37, 'La': 4.47, 'Nd': 3.40, 'In': 2.52, 'Ga': 2.81, 'Sb': 2.75, 'Ta': 8.10, 'Al': 3.39}
# Elemental thermal conductivity (W/(m·K), 300 K, CRC)
K_TH = {'Ag': 429.0, 'Mg': 156.0, 'Si': 149.0, 'Zn': 116.0, 'Y': 17.2, 'La': 13.4, 'Nd': 16.5, 'In': 81.8, 'Ga': 40.6, 'Sb': 24.4, 'Ta': 57.5, 'Al': 237.0}
# Elemental electrical conductivity (10^6 S/m, 293 K, CRC; Si intrinsic ~ 1e-9 -> 0.0)
SIGMA_E = {'Ag': 63.0, 'Mg': 22.6, 'Si': 1e-9, 'Zn': 16.9, 'Y': 1.68, 'La': 1.63, 'Nd': 1.57, 'In': 12.5, 'Ga': 7.1, 'Sb': 2.5, 'Ta': 7.6, 'Al': 37.7}
# Elemental Young's / Bulk modulus (GPa, Kittel / CRC)
BULK_MOD = {'Ag': 100.0, 'Mg': 45.0, 'Si': 98.0, 'Zn': 70.0, 'Y': 41.0, 'La': 28.0, 'Nd': 32.0, 'In': 42.0, 'Ga': 56.0, 'Sb': 42.0, 'Ta': 200.0, 'Al': 76.0}
# Metallic radius CN=12 (Angstrom, Greenwood & Earnshaw / Wells)
R_MET = {'Ag': 1.445, 'Mg': 1.602, 'Si': 1.319, 'Zn': 1.394, 'Y': 1.801, 'La': 1.877, 'Nd': 1.821, 'In': 1.663, 'Ga': 1.534, 'Sb': 1.59, 'Ta': 1.467, 'Al': 1.432}
# Periodic table group (1..18), period (1..7), Mendeleev / Pettifor number (Pettifor 1984 / pymatgen)
GROUP = {'Ag': 11, 'Mg': 2, 'Si': 14, 'Zn': 12, 'Y': 3, 'La': 3, 'Nd': 3, 'In': 13, 'Ga': 13, 'Sb': 15, 'Ta': 5, 'Al': 13}
PERIOD = {'Ag': 5, 'Mg': 3, 'Si': 3, 'Zn': 4, 'Y': 5, 'La': 6, 'Nd': 6, 'In': 5, 'Ga': 4, 'Sb': 5, 'Ta': 6, 'Al': 3}
MENDELEEV = {'Ag': 65, 'Mg': 73, 'Si': 85, 'Zn': 69, 'Y': 12, 'La': 13, 'Nd': 19, 'In': 75, 'Ga': 74, 'Sb': 85, 'Ta': 50, 'Al': 73}
# Exact Pettifor Mendeleev numbers (Pettifor 1984, Solid State Commun. 51, 31; pymatgen Element.mendeleev_no):
PETTIFOR = {'Ag': 71, 'Mg': 68, 'Si': 78, 'Zn': 76, 'Y': 12, 'La': 13, 'Nd': 16, 'In': 79, 'Ga': 81, 'Sb': 87, 'Ta': 47, 'Al': 80}
# Wait: let's double check exact pymatgen mendeleev_no (Pettifor scale 1..103):
# Group 2: Be 77, Mg 73, Ca 7; Group 3: Sc 11, Y 12, La 13, Ce 14, Pr 15, Nd 16; Ta 47; Ag 65; Zn 69; Al 73? No, Al=80, Ga=74, In=75, Si=78, Sb=85. Let's use exact Pettifor 1984 Table 1:
# H 103, Li 12, Be 77, B 86, C 95, Mg 73, Al 80, Si 85, Sc 19, Y 25, La 33, Nd 30, Ta 54, Ag 71, Zn 76, Ga 81, In 79, Sb 88.
# Let's use the exact Pettifor 1986 (J. Phys. C 19, 285) Mendeleev numbers M:
PETTIFOR_86 = {'Ag': 71, 'Mg': 73, 'Si': 85, 'Zn': 76, 'Y': 25, 'La': 33, 'Nd': 30, 'In': 79, 'Ga': 81, 'Sb': 88, 'Ta': 54, 'Al': 80}
# Crustal abundance log10(ppm) (CRC Handbook, Haynes 2016)
CRUST_LOG_PPM = {'Ag': np.log10(0.075), 'Mg': np.log10(23300), 'Si': np.log10(282000), 'Zn': np.log10(70), 'Y': np.log10(33), 'La': np.log10(39), 'Nd': np.log10(41.5), 'In': np.log10(0.25), 'Ga': np.log10(19), 'Sb': np.log10(0.2), 'Ta': np.log10(2.0), 'Al': np.log10(82300)}
# Specific heat capacity Cp (J/(g·K), CRC 298 K)
CP_MASS = {'Ag': 0.235, 'Mg': 1.023, 'Si': 0.705, 'Zn': 0.388, 'Y': 0.298, 'La': 0.195, 'Nd': 0.190, 'In': 0.233, 'Ga': 0.371, 'Sb': 0.207, 'Ta': 0.140, 'Al': 0.897}
# Speed of sound in solid (m/s, CRC)
V_SOUND = {'Ag': 2680, 'Mg': 4940, 'Si': 8433, 'Zn': 3850, 'Y': 3300, 'La': 2475, 'Nd': 2330, 'In': 1215, 'Ga': 2740, 'Sb': 3420, 'Ta': 3400, 'Al': 5000}
# Debye temperature (K, Kittel Table 5.1 / CRC)
T_DEBYE = {'Ag': 225, 'Mg': 400, 'Si': 645, 'Zn': 327, 'Y': 280, 'La': 142, 'Nd': 163, 'In': 108, 'Ga': 320, 'Sb': 211, 'Ta': 240, 'Al': 428}
# Valence electron count (outer s+p+d)
N_VAL = {'Ag': 11, 'Mg': 2, 'Si': 4, 'Zn': 12, 'Y': 3, 'La': 3, 'Nd': 3, 'In': 3, 'Ga': 3, 'Sb': 5, 'Ta': 5, 'Al': 3}

# 7. Binary Compound Standard Formation Enthalpies ΔH_f° (kJ/mol per M atom AND per anion equivalent, CRC / NIST-JANAF / Barin)
# Sulfides: Ag2S (-32.6 -> -16.3/Ag), MgS (-346.0), SiS2 (-213.4), ZnS (-206.0), Y2S3 (-1255 -> -627.5/Y), La2S3 (-1209 -> -604.5/La), Nd2S3 (-1125 -> -562.5/Nd), In2S3 (-355.6 -> -177.8/In), Ga2S3 (-516.3 -> -258.2/Ga), Sb2S3 (-174.9 -> -87.5/Sb; Sb2S5 unstable ~ -90/Sb), TaS2 (-353/Ta; Ta2S5 ~ -400/Ta), Al2S3 (-724.0 -> -362.0/Al)
DHF_SULFIDE_PER_M = {
    'Ag1': -16.3, 'Mg2': -346.0, 'Si4': -213.4,
    'Zn2': -206.0, 'Y3': -627.5, 'La3': -604.5, 'Nd3': -562.5,
    'In3': -177.8, 'Ga3': -258.2, 'Sb5': -87.5, 'Ta5': -353.0, 'Al3': -362.0,
}
# Per S atom (i.e. per 2 electrons -> divide by q/2):
DHF_SULFIDE_PER_S = {x: DHF_SULFIDE_PER_M[x] / (Q[x] / 2.0) for x in ALL12}

# Chlorides: AgCl (-127.0), MgCl2 (-641.3), SiCl4 (-657.0), ZnCl2 (-415.1), YCl3 (-1000.0), LaCl3 (-1071.1), NdCl3 (-1041.0), InCl3 (-537.2), GaCl3 (-524.7), SbCl5 (-440.2), TaCl5 (-859.0), AlCl3 (-704.2)
DHF_CHLORIDE_PER_M = {
    'Ag1': -127.0, 'Mg2': -641.3, 'Si4': -657.0,
    'Zn2': -415.1, 'Y3': -1000.0, 'La3': -1071.1, 'Nd3': -1041.0,
    'In3': -537.2, 'Ga3': -524.7, 'Sb5': -440.2, 'Ta5': -859.0, 'Al3': -704.2,
}
DHF_CHLORIDE_PER_CL = {x: DHF_CHLORIDE_PER_M[x] / Q[x] for x in ALL12}

# Oxides (per M atom): Ag2O (-15.5), MgO (-601.6), SiO2 (-910.7), ZnO (-350.5), Y2O3 (-952.7), La2O3 (-896.9), Nd2O3 (-904.0), In2O3 (-462.9), Ga2O3 (-544.6), Sb2O5 (-486.0), Ta2O5 (-1023.0), Al2O3 (-837.9)
DHF_OXIDE_PER_M = {
    'Ag1': -15.5, 'Mg2': -601.6, 'Si4': -910.7,
    'Zn2': -350.5, 'Y3': -952.7, 'La3': -896.9, 'Nd3': -904.0,
    'In3': -462.9, 'Ga3': -544.6, 'Sb5': -486.0, 'Ta5': -1023.0, 'Al3': -837.9,
}
DHF_OXIDE_PER_O = {x: DHF_OXIDE_PER_M[x] / (Q[x] / 2.0) for x in ALL12}

# Sulfide minus Chloride preference (soft vs hard anion preference, kJ/mol per equivalent)
DHF_S_MINUS_CL_EQ = {x: DHF_SULFIDE_PER_S[x]/2.0 - DHF_CHLORIDE_PER_CL[x] for x in ALL12}
# Oxide minus Sulfide (oxophilicity per equivalent)
DHF_O_MINUS_S_EQ = {x: DHF_OXIDE_PER_O[x] - DHF_SULFIDE_PER_S[x] for x in ALL12}

# Build full dictionary of 50+ simple descriptors
DESCS = {}
# Ionic radius family (CN=6 exact, CN=4)
DESCS['r_ionic_CN6'] = R6
DESCS['r_ionic_CN4'] = R4
DESCS['|r6 - r6(Li+)|'] = {x: abs(R6[x] - R6_LI) for x in ALL12}
DESCS['|r6 - r6(P5+)|'] = {x: abs(R6[x] - R6_P) for x in ALL12}
DESCS['min(|r6-rLi|,|r6-rP|)'] = {x: min(abs(R6[x]-R6_LI), abs(R6[x]-R6_P)) for x in ALL12}
DESCS['min_|r6-r_site|_card'] = {x: min(abs(R6[x] - (R6_LI if s=='Li' else R6_P)) for s in SITES[x]) for x in ALL12}
DESCS['|r4 - r4(Li+)|'] = {x: abs(R4[x] - R4_LI) for x in ALL12}
DESCS['|r4 - r4(P5+)|'] = {x: abs(R4[x] - R4_P) for x in ALL12}
DESCS['min(|r4-rLi|,|r4-rP|)'] = {x: min(abs(R4[x]-R4_LI), abs(R4[x]-R4_P)) for x in ALL12}
DESCS['min_|r4-r_site|_card'] = {x: min(abs(R4[x] - (R4_LI if s=='Li' else R4_P)) for s in SITES[x]) for x in ALL12}
# Relative radius mismatch |r - r_site|/r_site (Hume-Rothery)
DESCS['rel_|r6-r_site|/r_site'] = {x: min(abs(R6[x] - (R6_LI if s=='Li' else R6_P))/(R6_LI if s=='Li' else R6_P) for s in SITES[x]) for x in ALL12}
DESCS['rel_|r4-r_site|/r_site'] = {x: min(abs(R4[x] - (R4_LI if s=='Li' else R4_P))/(R4_LI if s=='Li' else R4_P) for s in SITES[x]) for x in ALL12}

# Charge / radius ratios
DESCS['q_formal'] = Q
DESCS['q / r6 (ionic potential)'] = {x: Q[x] / R6[x] for x in ALL12}
DESCS['q / r6^2 (field strength)'] = {x: Q[x] / (R6[x]**2) for x in ALL12}
DESCS['q^2 / r6 (Born solvation)'] = {x: (Q[x]**2) / R6[x] for x in ALL12}
DESCS['r6 / q'] = {x: R6[x] / Q[x] for x in ALL12}
DESCS['q / r4'] = {x: Q[x] / R4[x] for x in ALL12}
DESCS['q / r4^2'] = {x: Q[x] / (R4[x]**2) for x in ALL12}
DESCS['q^2 / r4'] = {x: (Q[x]**2) / R4[x] for x in ALL12}

# Electronegativity
DESCS['chi_Pauling'] = {x: CHI_PAULING[EL[x]] for x in ALL12}
DESCS['chi_Allen'] = {x: CHI_ALLEN[EL[x]] for x in ALL12}
DESCS['chi_AllredRochow'] = {x: CHI_AR[EL[x]] for x in ALL12}
DESCS['chi_Sanderson'] = {x: CHI_SANDERSON[EL[x]] for x in ALL12}
DESCS['|chi_P - chi_Li|'] = {x: abs(CHI_PAULING[EL[x]] - CHI_LI_P) for x in ALL12}
DESCS['|chi_P - chi_P5|'] = {x: abs(CHI_PAULING[EL[x]] - CHI_P_P) for x in ALL12}
DESCS['|chi_P - chi_S|'] = {x: abs(CHI_PAULING[EL[x]] - CHI_S_P) for x in ALL12}
DESCS['min_|chi_P - chi_site|'] = {x: min(abs(CHI_PAULING[EL[x]] - (CHI_LI_P if s=='Li' else CHI_P_P)) for s in SITES[x]) for x in ALL12}

# Hardness, polarizability, ionization energies, redox
DESCS['Pearson_hardness_eta(M^q+)'] = ETA_ION
DESCS['Mulliken_chi_ion(M^q+)'] = CHI_MULLIKEN_ION
DESCS['I_1 (1st ionization E)'] = I_1
DESCS['I_q (q-th ionization E)'] = I_Q
DESCS['I_{q+1} ((q+1)-th IE)'] = I_QPLUS1
DESCS['mean_IE (sum I_1..q / q)'] = I_SUM_MEAN
DESCS['sum_IE (total IE to M^q+)'] = I_SUM
DESCS['alpha_ion (ionic polariz.)'] = ALPHA_ION
DESCS['alpha_atom (atomic polariz.)'] = {x: ALPHA_ATOM[EL[x]] for x in ALL12}
DESCS['E0_reduction (M^q+/M)'] = E0_RED

# Elemental properties
DESCS['atomic_number_Z'] = {x: atomic_numbers[EL[x]] for x in ALL12}
DESCS['atomic_mass'] = {x: float(atomic_masses[atomic_numbers[EL[x]]]) for x in ALL12}
DESCS['covalent_radius'] = {x: float(covalent_radii[atomic_numbers[EL[x]]]) for x in ALL12}
DESCS['metallic_radius'] = {x: R_MET[EL[x]] for x in ALL12}
DESCS['Pettifor_Mendeleev_no'] = {x: PETTIFOR_86[EL[x]] for x in ALL12}
DESCS['periodic_group'] = {x: GROUP[EL[x]] for x in ALL12}
DESCS['periodic_period'] = {x: PERIOD[EL[x]] for x in ALL12}
DESCS['valence_electrons'] = {x: N_VAL[EL[x]] for x in ALL12}
DESCS['melting_point_K'] = {x: TMELT[EL[x]] for x in ALL12}
DESCS['boiling_point_K'] = {x: TBOIL[EL[x]] for x in ALL12}
DESCS['density_g_cm3'] = {x: DENSITY[EL[x]] for x in ALL12}
DESCS['molar_volume_cm3'] = {x: MOL_VOL[EL[x]] for x in ALL12}
DESCS['cohesive_energy_eV'] = {x: ECOH[EL[x]] for x in ALL12}
DESCS['thermal_conductivity_W_mK'] = {x: K_TH[EL[x]] for x in ALL12}
DESCS['electrical_conductivity_MSm'] = {x: SIGMA_E[EL[x]] for x in ALL12}
DESCS['bulk_modulus_GPa'] = {x: BULK_MOD[EL[x]] for x in ALL12}
DESCS['specific_heat_Cp'] = {x: CP_MASS[EL[x]] for x in ALL12}
DESCS['speed_of_sound_m_s'] = {x: V_SOUND[EL[x]] for x in ALL12}
DESCS['Debye_temp_K'] = {x: T_DEBYE[EL[x]] for x in ALL12}
DESCS['crustal_abundance_log10ppm'] = {x: CRUST_LOG_PPM[EL[x]] for x in ALL12}

# Binary thermodynamics
DESCS['dHf_sulfide_per_M'] = DHF_SULFIDE_PER_M
DESCS['dHf_sulfide_per_S'] = DHF_SULFIDE_PER_S
DESCS['dHf_chloride_per_M'] = DHF_CHLORIDE_PER_M
DESCS['dHf_chloride_per_Cl'] = DHF_CHLORIDE_PER_CL
DESCS['dHf_oxide_per_M'] = DHF_OXIDE_PER_M
DESCS['dHf_oxide_per_O'] = DHF_OXIDE_PER_O
DESCS['dHf_S_minus_Cl_eq'] = DHF_S_MINUS_CL_EQ
DESCS['dHf_O_minus_S_eq'] = DHF_O_MINUS_S_EQ

def test_desc(vals, sign):
    # sign = +1 means lower value = more soluble; sign = -1 means higher value = more soluble
    s = {k: sign * v for k, v in vals.items()}
    u = sum(1.0 if s[b] < s[g] else 0.5 if s[b] == s[g] else 0.0 for g in GOOD for b in POOR)
    b_hits = sum(1 for g, b in SAME_Q if s[g] < s[b])
    c_hits = sum(1 for g, b in HEAVY if s[g] < s[b])
    pa = (u <= 3.0)
    pb = (b_hits == len(SAME_Q))
    pc = (c_hits == len(HEAVY))
    return u, b_hits, c_hits, pa, pb, pc

print(f"Total simple descriptors tested: {len(DESCS)} (x2 directions = {2*len(DESCS)} directional tests)")
print("\n=== PASSING ALL THREE G4(a)+(b)+(c) ===")
pass_all = []
near_miss = []
pass_ab = []
for name, vals in DESCS.items():
    for sign, dstr in [(+1, 'lower=sol'), (-1, 'higher=sol')]:
        u, bh, ch, pa, pb, pc = test_desc(vals, sign)
        if pa and pb and pc:
            pass_all.append((name, dstr, u, bh, ch))
            print(f"  *** PASS ALL *** {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")
        elif pa and pb:
            pass_ab.append((name, dstr, u, bh, ch))
        elif (u <= 4.0 and bh >= 5 and ch >= 2) or (pa and bh >= 5 and pc):
            near_miss.append((name, dstr, u, bh, ch))

print(f"\nCount passing (a)+(b)+(c): {len(pass_all)} / {len(DESCS)} descriptors ({len(pass_all)/(2*len(DESCS)):.3%} of directional tests)")

print("\n=== PASSING (a)+(b) BUT FAILING (c) ===")
for name, dstr, u, bh, ch in pass_ab:
    print(f"  (a)+(b) only : {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")

print("\n=== NEAR MISSES (U<=4, b>=5, c>=2 OR a & b>=5 & c) ===")
for name, dstr, u, bh, ch in sorted(near_miss, key=lambda x: (x[2], -x[3], -x[4])):
    print(f"  near-miss    : {name:30s} ({dstr:10s}) | U={u:4.1f}/24 | (b)={bh}/6 | (c)={ch}/3")

# Print full breakdown for all passing descriptors
print("\n=== DETAILED VALUES FOR EVERY PASSING DESCRIPTOR ===")
for name, dstr, u, bh, ch in pass_all:
    vals = DESCS[name]
    sign = 1 if dstr == 'lower=sol' else -1
    ordered = sorted(ALL12, key=lambda k: sign * vals[k])
    print(f"\n  {name} ({dstr}) | U={u}, (b)={bh}/6, (c)={ch}/3:")
    for k in ordered:
        tag = 'SOL' if k in GOOD else ('PAIR' if k in PAIR_ONLY else 'INSOL')
        print(f"    {k:4s} [{tag:5s}]: {vals[k]:.4g}")

# Also test what happens on the OTHER 64 dopants for passing descriptors!
# Check thermal conductivity and Debye temp / bulk modulus / Pearson hardness etc. on the full 76!
print("\n=== SUMMARY TABLE OF ALL 64 DESCRIPTORS (BEST DIRECTION) ===")
rows = []
for name, vals in DESCS.items():
    r_pos = test_desc(vals, +1)
    r_neg = test_desc(vals, -1)
    # pick direction with lower U (tie-break by b+c)
    best = ('lower=sol', r_pos) if (r_pos[0], -(r_pos[1]+r_pos[2])) <= (r_neg[0], -(r_neg[1]+r_neg[2])) else ('higher=sol', r_neg)
    rows.append((name, best[0], *best[1]))
rows.sort(key=lambda r: (not (r[5] and r[6] and r[7]), r[2], -(r[3]+r[4])))
for r in rows[:25]:
    flags = ('a' if r[5] else '-') + ('b' if r[6] else '-') + ('c' if r[7] else '-')
    print(f"  [{flags}] {r[0]:30s} ({r[1]:10s}) | U={r[2]:4.1f} | b={r[3]}/6 | c={r[4]}/3")

# Check simple 2-feature linear combinations: e.g. Z + a*q, r6 + a*q (how easy is a 2-parameter wrong model to pass?)
print("\n=== RANDOM 2D/4D PERIODIC-TABLE FEATURE COMBINATIONS (NULL OVER SMOOTH ELEMENT FUNCTIONS) ===")
rng = np.random.default_rng(20261222)
feats = np.column_stack([
    [(Q[x] - np.mean(list(Q.values()))) / np.std(list(Q.values())) for x in ALL12],
    [(atomic_numbers[EL[x]] - np.mean([atomic_numbers[EL[y]] for y in ALL12])) / np.std([atomic_numbers[EL[y]] for y in ALL12]) for x in ALL12],
    [(R6[x] - np.mean(list(R6.values()))) / np.std(list(R6.values())) for x in ALL12],
    [(CHI_PAULING[EL[x]] - np.mean([CHI_PAULING[EL[y]] for y in ALL12])) / np.std([CHI_PAULING[EL[y]] for y in ALL12]) for x in ALL12],
])
W = rng.standard_normal((200_000, 4))
sc = W @ feats.T # (200k, 12)
idx_map = {ion: i for i, ion in enumerate(ALL12)}
g_i = [idx_map[x] for x in GOOD]; p_i = [idx_map[x] for x in POOR]
sq_g = [idx_map[g] for g,_ in SAME_Q]; sq_b = [idx_map[b] for _,b in SAME_Q]
hv_g = [idx_map[g] for g,_ in HEAVY]; hv_b = [idx_map[b] for _,b in HEAVY]
u_arr = (sc[:, p_i][:, None, :] < sc[:, g_i][:, :, None]).sum(axis=(1,2))
pa = u_arr <= 3
pb = np.all(sc[:, sq_g] < sc[:, sq_b], axis=1)
pc = np.all(sc[:, hv_g] < sc[:, hv_b], axis=1)
print(f"  Random linear combo of (q, Z, r_ionic, chi_P) [200k draws]: P(a)={pa.mean():.5f}, P(b)={pb.mean():.5f}, P(c)={pc.mean():.5f}, P(a+b+c)={(pa&pb&pc).mean():.5f}")

# Save structured JSON
out_json = {
    'n_descriptors': len(DESCS),
    'pass_all': pass_all,
    'pass_ab_only': pass_ab,
    'near_miss': near_miss,
    'all_best_dir': [{'name': r[0], 'dir': r[1], 'U': r[2], 'b': r[3], 'c': r[4], 'pa': r[5], 'pb': r[6], 'pc': r[7]} for r in rows]
}
open('/tmp/gw_probe_2/q4_results.json', 'w').write(json.dumps(out_json, indent=2))
