import json
import math
import sys
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from pathlib import Path

import numpy as np
from ase.data import atomic_masses, atomic_numbers, covalent_radii
from scipy.stats import fisher_exact

REPO = Path("/tmp/gx_review_3b889b39f")
sys.path.insert(0, str(REPO / "tools/space"))
import htcs_designs as hd

OUT = Path("/tmp/gx_probe_2")
OUT.mkdir(parents=True, exist_ok=True)

card = json.loads((REPO / hd.CARD).read_text(encoding="utf-8"))
designs_doc = json.loads((REPO / hd.OUT).read_text(encoding="utf-8"))
designs = designs_doc["designs"]
ids = {d["id"]: d for d in designs}
M_OF = {d["id"]: d["M"] for d in designs}
Q_OF = {d["id"]: d["q"] for d in designs}
SITES_OF = {d["id"]: [c["site"] for c in d["cells"]] for d in designs}
Z_OF = {k: hd.atomic_number(m) for k, m in M_OF.items()}

# ============================================================================
# FULL 87-DESCRIPTOR CRC/NIST/SHANNON TABLE (extended cleanly from GW-2)
# ============================================================================
ALL_POOL = [
    "Ag1", "Mg2", "Si4", "Al3", "Ca2", "Zn2", "Y3", "La3", "Nd3", "In3", "Ga3", "Sb5", "Ta5",
    "Sn4", "Zr4", "Ti4", "Sc3", "B3", "Ba2",
]
EL = {x: M_OF[x] for x in ALL_POOL}
Q = {x: Q_OF[x] for x in ALL_POOL}
SITES = {x: SITES_OF[x] for x in ALL_POOL}

R6 = {
    "Ag1": 1.15, "Mg2": 0.72, "Si4": 0.40, "Al3": 0.535, "Ca2": 1.00, "Zn2": 0.74,
    "Y3": 0.90, "La3": 1.032, "Nd3": 0.983, "In3": 0.80, "Ga3": 0.62, "Sb5": 0.60, "Ta5": 0.64,
    "Sn4": 0.69, "Zr4": 0.72, "Ti4": 0.605, "Sc3": 0.745, "B3": 0.27, "Ba2": 1.35,
}
R6_LI, R6_P = 0.76, 0.38
R4 = {
    "Ag1": 1.00, "Mg2": 0.57, "Si4": 0.26, "Al3": 0.39, "Ca2": 0.86, "Zn2": 0.60,
    "Y3": 0.76, "La3": 0.89, "Nd3": 0.84, "In3": 0.62, "Ga3": 0.47, "Sb5": 0.46, "Ta5": 0.50,
    "Sn4": 0.55, "Zr4": 0.59, "Ti4": 0.42, "Sc3": 0.60, "B3": 0.11, "Ba2": 1.21,
}
R4_LI, R4_P = 0.59, 0.17

CHI_PAULING = {
    "Ag": 1.93, "Mg": 1.31, "Si": 1.90, "Al": 1.61, "Ca": 1.00, "Zn": 1.65,
    "Y": 1.22, "La": 1.10, "Nd": 1.14, "In": 1.78, "Ga": 1.81, "Sb": 2.05, "Ta": 1.50,
    "Sn": 1.96, "Zr": 1.33, "Ti": 1.54, "Sc": 1.36, "B": 2.04, "Ba": 0.89,
}
CHI_LI_P, CHI_P_P, CHI_S_P = 0.98, 2.19, 2.58
CHI_ALLEN = {
    "Ag": 1.87, "Mg": 1.293, "Si": 1.916, "Al": 1.613, "Ca": 1.034, "Zn": 1.588,
    "Y": 1.12, "La": 1.08, "Nd": 1.09, "In": 1.656, "Ga": 1.756, "Sb": 1.984, "Ta": 1.34,
    "Sn": 1.824, "Zr": 1.32, "Ti": 1.38, "Sc": 1.19, "B": 2.051, "Ba": 0.881,
}
CHI_AR = {
    "Ag": 1.42, "Mg": 1.23, "Si": 1.74, "Al": 1.47, "Ca": 1.04, "Zn": 1.66,
    "Y": 1.11, "La": 1.08, "Nd": 1.07, "In": 1.49, "Ga": 1.82, "Sb": 1.82, "Ta": 1.33,
    "Sn": 1.72, "Zr": 1.22, "Ti": 1.32, "Sc": 1.20, "B": 2.01, "Ba": 0.97,
}
CHI_SANDERSON = {
    "Ag": 1.83, "Mg": 1.32, "Si": 2.14, "Al": 1.71, "Ca": 0.95, "Zn": 2.23,
    "Y": 0.65, "La": 0.88, "Nd": 0.90, "In": 2.14, "Ga": 2.42, "Sb": 2.46, "Ta": 1.17,
    "Sn": 2.30, "Zr": 0.90, "Ti": 1.50, "Sc": 1.02, "B": 2.28, "Ba": 0.65,
}
IE = {
    "Ag": [7.576, 21.49, 34.83, 52.0, 70.0, 89.0],
    "Mg": [7.646, 15.035, 80.144, 109.265, 141.27, 186.76],
    "Si": [8.152, 16.346, 33.493, 45.142, 166.767, 205.27],
    "Al": [5.986, 18.829, 28.448, 119.992, 153.825, 190.49],
    "Ca": [6.113, 11.872, 50.913, 67.27, 84.50, 108.78],
    "Zn": [9.394, 17.964, 39.723, 59.4, 82.6, 108.0],
    "Y":  [6.217, 12.224, 20.524, 60.597, 77.0, 93.0],
    "La": [5.577, 11.060, 19.177, 49.95, 61.6, 74.0],
    "Nd": [5.525, 10.73, 22.1, 40.41, 60.0, 76.0],
    "In": [5.786, 18.870, 28.03, 54.0, 70.0, 98.0],
    "Ga": [5.999, 20.515, 30.71, 64.0, 87.0, 112.0],
    "Sb": [8.608, 16.63, 25.3, 44.2, 56.0, 108.0],
    "Ta": [7.550, 16.2, 23.1, 35.0, 48.3, 94.0],
    "Sn": [7.344, 14.632, 30.503, 40.735, 72.28, 103.0],
    "Zr": [6.634, 13.13, 22.99, 34.34, 80.35, 95.8],
    "Ti": [6.828, 13.576, 27.492, 43.267, 99.30, 119.53],
    "Sc": [6.561, 12.800, 24.757, 73.489, 91.65, 111.0],
    "B":  [8.298, 25.155, 37.931, 259.375, 340.226, 420.0],
    "Ba": [5.212, 10.004, 35.84, 47.0, 58.0, 71.0],
}
ALPHA_ION = {
    "Ag1": 1.72, "Mg2": 0.094, "Si4": 0.0165, "Al3": 0.052, "Ca2": 0.47, "Zn2": 0.283,
    "Y3": 0.55, "La3": 1.04, "Nd3": 0.90, "In3": 0.66, "Ga3": 0.195, "Sb5": 0.35, "Ta5": 0.48,
    "Sn4": 0.34, "Zr4": 0.37, "Ti4": 0.19, "Sc3": 0.28, "B3": 0.003, "Ba2": 1.55,
}
ALPHA_ATOM = {
    "Ag": 55.0, "Mg": 71.2, "Si": 37.3, "Al": 57.8, "Ca": 160.8, "Zn": 38.67,
    "Y": 162.0, "La": 215.0, "Nd": 208.0, "In": 62.0, "Ga": 50.0, "Sb": 43.0, "Ta": 131.0,
    "Sn": 53.0, "Zr": 112.0, "Ti": 100.0, "Sc": 97.0, "B": 20.5, "Ba": 272.0,
}
E0_RED = {
    "Ag1": 0.800, "Mg2": -2.372, "Si4": -0.857, "Al3": -1.662, "Ca2": -2.868, "Zn2": -0.762,
    "Y3": -2.372, "La3": -2.379, "Nd3": -2.323, "In3": -0.338, "Ga3": -0.549, "Sb5": 0.581, "Ta5": -0.750,
    "Sn4": 0.01, "Zr4": -1.45, "Ti4": -0.86, "Sc3": -2.077, "B3": -0.87, "Ba2": -2.912,
}
TMELT = {
    "Ag": 1234.93, "Mg": 923.0, "Si": 1687.0, "Al": 933.47, "Ca": 1115.0, "Zn": 692.68,
    "Y": 1799.0, "La": 1193.0, "Nd": 1297.0, "In": 429.75, "Ga": 302.91, "Sb": 903.78, "Ta": 3290.0,
    "Sn": 505.08, "Zr": 2128.0, "Ti": 1941.0, "Sc": 1814.0, "B": 2349.0, "Ba": 1000.0,
}
TBOIL = {
    "Ag": 2435.0, "Mg": 1363.0, "Si": 3538.0, "Al": 2743.0, "Ca": 1757.0, "Zn": 1180.0,
    "Y": 3609.0, "La": 3737.0, "Nd": 3347.0, "In": 2345.0, "Ga": 2477.0, "Sb": 1860.0, "Ta": 5731.0,
    "Sn": 2875.0, "Zr": 4682.0, "Ti": 3560.0, "Sc": 3109.0, "B": 4200.0, "Ba": 2170.0,
}
DENSITY = {
    "Ag": 10.49, "Mg": 1.738, "Si": 2.329, "Al": 2.70, "Ca": 1.55, "Zn": 7.14,
    "Y": 4.472, "La": 6.162, "Nd": 7.01, "In": 7.31, "Ga": 5.91, "Sb": 6.697, "Ta": 16.69,
    "Sn": 7.265, "Zr": 6.52, "Ti": 4.506, "Sc": 2.985, "B": 2.34, "Ba": 3.51,
}
ECOH = {
    "Ag": 2.95, "Mg": 1.51, "Si": 4.63, "Al": 3.39, "Ca": 1.84, "Zn": 1.35,
    "Y": 4.37, "La": 4.47, "Nd": 3.40, "In": 2.52, "Ga": 2.81, "Sb": 2.75, "Ta": 8.10,
    "Sn": 3.14, "Zr": 6.25, "Ti": 4.85, "Sc": 3.90, "B": 5.81, "Ba": 1.90,
}
K_TH = {
    "Ag": 429.0, "Mg": 156.0, "Si": 149.0, "Al": 237.0, "Ca": 201.0, "Zn": 116.0,
    "Y": 17.2, "La": 13.4, "Nd": 16.5, "In": 81.8, "Ga": 40.6, "Sb": 24.4, "Ta": 57.5,
    "Sn": 66.8, "Zr": 22.6, "Ti": 21.9, "Sc": 15.8, "B": 27.4, "Ba": 18.4,
}
SIGMA_E = {
    "Ag": 63.0, "Mg": 22.6, "Si": 1e-9, "Al": 37.7, "Ca": 29.8, "Zn": 16.9,
    "Y": 1.68, "La": 1.63, "Nd": 1.57, "In": 12.5, "Ga": 7.1, "Sb": 2.5, "Ta": 7.6,
    "Sn": 9.1, "Zr": 2.36, "Ti": 2.38, "Sc": 1.77, "B": 1e-10, "Ba": 3.0,
}
BULK_MOD = {
    "Ag": 100.0, "Mg": 45.0, "Si": 98.0, "Al": 76.0, "Ca": 17.0, "Zn": 70.0,
    "Y": 41.0, "La": 28.0, "Nd": 32.0, "In": 42.0, "Ga": 56.0, "Sb": 42.0, "Ta": 200.0,
    "Sn": 58.0, "Zr": 91.0, "Ti": 110.0, "Sc": 57.0, "B": 320.0, "Ba": 9.6,
}
R_MET = {
    "Ag": 1.445, "Mg": 1.602, "Si": 1.319, "Al": 1.432, "Ca": 1.974, "Zn": 1.394,
    "Y": 1.801, "La": 1.877, "Nd": 1.821, "In": 1.663, "Ga": 1.534, "Sb": 1.59, "Ta": 1.467,
    "Sn": 1.620, "Zr": 1.602, "Ti": 1.462, "Sc": 1.641, "B": 0.98, "Ba": 2.243,
}
GROUP = {
    "Ag": 11, "Mg": 2, "Si": 14, "Al": 13, "Ca": 2, "Zn": 12,
    "Y": 3, "La": 3, "Nd": 3, "In": 13, "Ga": 13, "Sb": 15, "Ta": 5,
    "Sn": 14, "Zr": 4, "Ti": 4, "Sc": 3, "B": 13, "Ba": 2,
}
PERIOD = {
    "Ag": 5, "Mg": 3, "Si": 3, "Al": 3, "Ca": 4, "Zn": 4,
    "Y": 5, "La": 6, "Nd": 6, "In": 5, "Ga": 4, "Sb": 5, "Ta": 6,
    "Sn": 5, "Zr": 5, "Ti": 4, "Sc": 4, "B": 2, "Ba": 6,
}
PETTIFOR_86 = {
    "Ag": 71, "Mg": 73, "Si": 85, "Al": 80, "Ca": 16, "Zn": 76,
    "Y": 25, "La": 33, "Nd": 30, "In": 79, "Ga": 81, "Sb": 88, "Ta": 54,
    "Sn": 83, "Zr": 49, "Ti": 51, "Sc": 19, "B": 86, "Ba": 14,
}
CRUST_LOG_PPM = {
    "Ag": math.log10(0.075), "Mg": math.log10(23300), "Si": math.log10(282000), "Al": math.log10(82300),
    "Ca": math.log10(41500), "Zn": math.log10(70), "Y": math.log10(33), "La": math.log10(39),
    "Nd": math.log10(41.5), "In": math.log10(0.25), "Ga": math.log10(19), "Sb": math.log10(0.2),
    "Ta": math.log10(2.0), "Sn": math.log10(2.3), "Zr": math.log10(165), "Ti": math.log10(5650),
    "Sc": math.log10(22), "B": math.log10(10), "Ba": math.log10(425),
}
CP_MASS = {
    "Ag": 0.235, "Mg": 1.023, "Si": 0.705, "Al": 0.897, "Ca": 0.647, "Zn": 0.388,
    "Y": 0.298, "La": 0.195, "Nd": 0.190, "In": 0.233, "Ga": 0.371, "Sb": 0.207, "Ta": 0.140,
    "Sn": 0.228, "Zr": 0.278, "Ti": 0.523, "Sc": 0.568, "B": 1.026, "Ba": 0.204,
}
V_SOUND = {
    "Ag": 2680, "Mg": 4940, "Si": 8433, "Al": 5000, "Ca": 3810, "Zn": 3850,
    "Y": 3300, "La": 2475, "Nd": 2330, "In": 1215, "Ga": 2740, "Sb": 3420, "Ta": 3400,
    "Sn": 2730, "Zr": 3800, "Ti": 5090, "Sc": 4600, "B": 16200, "Ba": 1620,
}
T_DEBYE = {
    "Ag": 225, "Mg": 400, "Si": 645, "Al": 428, "Ca": 230, "Zn": 327,
    "Y": 280, "La": 142, "Nd": 163, "In": 108, "Ga": 320, "Sb": 211, "Ta": 240,
    "Sn": 200, "Zr": 291, "Ti": 420, "Sc": 360, "B": 1480, "Ba": 110,
}
N_VAL = {
    "Ag": 11, "Mg": 2, "Si": 4, "Al": 3, "Ca": 2, "Zn": 12,
    "Y": 3, "La": 3, "Nd": 3, "In": 3, "Ga": 3, "Sb": 5, "Ta": 5,
    "Sn": 4, "Zr": 4, "Ti": 4, "Sc": 3, "B": 3, "Ba": 2,
}
DHF_SULFIDE_PER_M = {
    "Ag1": -16.3, "Mg2": -346.0, "Si4": -213.4, "Al3": -362.0, "Ca2": -482.4, "Zn2": -206.0,
    "Y3": -627.5, "La3": -604.5, "Nd3": -562.5, "In3": -177.8, "Ga3": -258.2, "Sb5": -87.5, "Ta5": -353.0,
    "Sn4": -153.6, "Zr4": -566.0, "Ti4": -407.0, "Sc3": -590.0, "B3": -126.2, "Ba2": -460.0,
}
DHF_CHLORIDE_PER_M = {
    "Ag1": -127.0, "Mg2": -641.3, "Si4": -657.0, "Al3": -704.2, "Ca2": -795.4, "Zn2": -415.1,
    "Y3": -1000.0, "La3": -1071.1, "Nd3": -1041.0, "In3": -537.2, "Ga3": -524.7, "Sb5": -440.2, "Ta5": -859.0,
    "Sn4": -511.3, "Zr4": -980.5, "Ti4": -804.2, "Sc3": -925.1, "B3": -403.8, "Ba2": -855.0,
}
DHF_OXIDE_PER_M = {
    "Ag1": -15.5, "Mg2": -601.6, "Si4": -910.7, "Al3": -837.9, "Ca2": -634.9, "Zn2": -350.5,
    "Y3": -952.7, "La3": -896.9, "Nd3": -904.0, "In3": -462.9, "Ga3": -544.6, "Sb5": -486.0, "Ta5": -1023.0,
    "Sn4": -577.6, "Zr4": -1100.6, "Ti4": -944.0, "Sc3": -954.4, "B3": -636.8, "Ba2": -548.0,
}
YOUNG = {
    "Ag": 83, "Mg": 45, "Si": 150, "Al": 70, "Ca": 20, "Zn": 108,
    "Y": 63.5, "La": 36.6, "Nd": 41.4, "In": 11, "Ga": 9.8, "Sb": 55, "Ta": 186,
    "Sn": 50, "Zr": 68, "Ti": 116, "Sc": 74, "B": 400, "Ba": 13,
}
SHEAR = {
    "Ag": 30, "Mg": 17, "Si": 62, "Al": 26, "Ca": 7.4, "Zn": 43,
    "Y": 25.6, "La": 14.3, "Nd": 16.3, "In": 3.7, "Ga": 6.6, "Sb": 20, "Ta": 69,
    "Sn": 18, "Zr": 33, "Ti": 44, "Sc": 29, "B": 170, "Ba": 4.9,
}
WORK_FN = {
    "Ag": 4.26, "Mg": 3.66, "Si": 4.85, "Al": 4.28, "Ca": 2.87, "Zn": 4.33,
    "Y": 3.1, "La": 3.5, "Nd": 3.2, "In": 4.12, "Ga": 4.2, "Sb": 4.55, "Ta": 4.25,
    "Sn": 4.42, "Zr": 4.05, "Ti": 4.33, "Sc": 3.5, "B": 4.45, "Ba": 2.7,
}
EA_ATOM = {
    "Ag": 1.302, "Mg": -0.40, "Si": 1.389, "Al": 0.433, "Ca": 0.025, "Zn": -0.60,
    "Y": 0.307, "La": 0.558, "Nd": 0.16, "In": 0.384, "Ga": 0.43, "Sb": 1.046, "Ta": 0.322,
    "Sn": 1.112, "Zr": 0.426, "Ti": 0.079, "Sc": 0.188, "B": 0.277, "Ba": 0.145,
}
D0_MS = {
    "Ag": 217, "Mg": 234, "Si": 617, "Al": 374, "Ca": 334, "Zn": 224.8,
    "Y": 528.4, "La": 573, "Nd": 474, "In": 289, "Ga": 398, "Sb": 379, "Ta": 600,
    "Sn": 467, "Zr": 575, "Ti": 418, "Sc": 478, "B": 581, "Ba": 400,
}
TMELT_MS = {
    "Ag1": 1109, "Mg2": 2273, "Si4": 1363, "Al3": 1373, "Ca2": 2798, "Zn2": 2100,
    "Y3": 1873, "La3": 2383, "Nd3": 2283, "In3": 1323, "Ga3": 1363, "Sb5": 823, "Ta5": 1573,
    "Sn4": 873, "Zr4": 1823, "Ti4": 1600, "Sc3": 2048, "B3": 836, "Ba2": 2473,
}
HFUS = {
    "Ag": 11.28, "Mg": 8.48, "Si": 50.21, "Al": 10.71, "Ca": 8.54, "Zn": 7.32,
    "Y": 11.42, "La": 6.20, "Nd": 7.14, "In": 3.28, "Ga": 5.59, "Sb": 19.79, "Ta": 36.57,
    "Sn": 7.03, "Zr": 14.0, "Ti": 14.15, "Sc": 14.1, "B": 50.2, "Ba": 7.12,
}
HVAP = {
    "Ag": 258, "Mg": 128, "Si": 359, "Al": 294, "Ca": 154.7, "Zn": 123.6,
    "Y": 365, "La": 402, "Nd": 289, "In": 231.8, "Ga": 254, "Sb": 193.4, "Ta": 732.8,
    "Sn": 296.1, "Zr": 573.0, "Ti": 425.0, "Sc": 332.7, "B": 508.0, "Ba": 140.3,
}
COST_USD_KG = {
    "Ag": 800, "Mg": 3.0, "Si": 2.5, "Al": 2.5, "Ca": 3.5, "Zn": 2.8,
    "Y": 35, "La": 5.0, "Nd": 80, "In": 300, "Ga": 250, "Sb": 15, "Ta": 250,
    "Sn": 25.0, "Zr": 35.0, "Ti": 11.0, "Sc": 3500.0, "B": 5.0, "Ba": 15.0,
}
ALPHA_TH = {
    "Ag": 18.9, "Mg": 24.8, "Si": 2.6, "Al": 23.1, "Ca": 22.3, "Zn": 30.2,
    "Y": 10.6, "La": 12.1, "Nd": 9.6, "In": 32.1, "Ga": 18.0, "Sb": 11.0, "Ta": 6.3,
    "Sn": 22.0, "Zr": 5.7, "Ti": 8.6, "Sc": 10.2, "B": 6.0, "Ba": 20.6,
}

# Build all 87 1D descriptors
DESCS = {}
DESCS["r_ionic_CN6"] = R6
DESCS["r_ionic_CN4"] = R4
DESCS["|r6 - r6(Li+)|"] = {x: abs(R6[x] - R6_LI) for x in ALL_POOL}
DESCS["|r6 - r6(P5+)|"] = {x: abs(R6[x] - R6_P) for x in ALL_POOL}
DESCS["min(|r6-rLi|,|r6-rP|)"] = {x: min(abs(R6[x] - R6_LI), abs(R6[x] - R6_P)) for x in ALL_POOL}
DESCS["min_|r6-r_site|_card"] = {x: min(abs(R6[x] - (R6_LI if s == "Li" else R6_P)) for s in SITES[x]) for x in ALL_POOL}
DESCS["|r4 - r4(Li+)|"] = {x: abs(R4[x] - R4_LI) for x in ALL_POOL}
DESCS["|r4 - r4(P5+)|"] = {x: abs(R4[x] - R4_P) for x in ALL_POOL}
DESCS["min(|r4-rLi|,|r4-rP|)"] = {x: min(abs(R4[x] - R4_LI), abs(R4[x] - R4_P)) for x in ALL_POOL}
DESCS["min_|r4-r_site|_card"] = {x: min(abs(R4[x] - (R4_LI if s == "Li" else R4_P)) for s in SITES[x]) for x in ALL_POOL}
DESCS["rel_|r6-r_site|/r_site"] = {x: min(abs(R6[x] - (R6_LI if s == "Li" else R6_P)) / (R6_LI if s == "Li" else R6_P) for s in SITES[x]) for x in ALL_POOL}
DESCS["rel_|r4-r_site|/r_site"] = {x: min(abs(R4[x] - (R4_LI if s == "Li" else R4_P)) / (R4_LI if s == "Li" else R4_P) for s in SITES[x]) for x in ALL_POOL}

DESCS["q_formal"] = {x: float(Q[x]) for x in ALL_POOL}
DESCS["q / r6"] = {x: Q[x] / R6[x] for x in ALL_POOL}
DESCS["q / r6^2"] = {x: Q[x] / (R6[x] ** 2) for x in ALL_POOL}
DESCS["q^2 / r6"] = {x: (Q[x] ** 2) / R6[x] for x in ALL_POOL}
DESCS["r6 / q"] = {x: R6[x] / Q[x] for x in ALL_POOL}
DESCS["q / r4"] = {x: Q[x] / R4[x] for x in ALL_POOL}
DESCS["q / r4^2"] = {x: Q[x] / (R4[x] ** 2) for x in ALL_POOL}
DESCS["q^2 / r4"] = {x: (Q[x] ** 2) / R4[x] for x in ALL_POOL}

DESCS["chi_Pauling"] = {x: CHI_PAULING[EL[x]] for x in ALL_POOL}
DESCS["chi_Allen"] = {x: CHI_ALLEN[EL[x]] for x in ALL_POOL}
DESCS["chi_AllredRochow"] = {x: CHI_AR[EL[x]] for x in ALL_POOL}
DESCS["chi_Sanderson"] = {x: CHI_SANDERSON[EL[x]] for x in ALL_POOL}
DESCS["|chi_P - chi_Li|"] = {x: abs(CHI_PAULING[EL[x]] - CHI_LI_P) for x in ALL_POOL}
DESCS["|chi_P - chi_P5|"] = {x: abs(CHI_PAULING[EL[x]] - CHI_P_P) for x in ALL_POOL}
DESCS["|chi_P - chi_S|"] = {x: abs(CHI_PAULING[EL[x]] - CHI_S_P) for x in ALL_POOL}
DESCS["min_|chi_P - chi_site|"] = {x: min(abs(CHI_PAULING[EL[x]] - (CHI_LI_P if s == "Li" else CHI_P_P)) for s in SITES[x]) for x in ALL_POOL}

DESCS["Pearson_hardness_eta"] = {x: 0.5 * (IE[EL[x]][Q[x]] - IE[EL[x]][Q[x] - 1]) for x in ALL_POOL}
DESCS["Mulliken_chi_ion"] = {x: 0.5 * (IE[EL[x]][Q[x]] + IE[EL[x]][Q[x] - 1]) for x in ALL_POOL}
DESCS["I_1"] = {x: IE[EL[x]][0] for x in ALL_POOL}
DESCS["I_q"] = {x: IE[EL[x]][Q[x] - 1] for x in ALL_POOL}
DESCS["I_{q+1}"] = {x: IE[EL[x]][Q[x]] for x in ALL_POOL}
DESCS["mean_IE"] = {x: sum(IE[EL[x]][: Q[x]]) / Q[x] for x in ALL_POOL}
DESCS["sum_IE"] = {x: sum(IE[EL[x]][: Q[x]]) for x in ALL_POOL}
DESCS["alpha_ion"] = ALPHA_ION
DESCS["alpha_atom"] = {x: ALPHA_ATOM[EL[x]] for x in ALL_POOL}
DESCS["E0_reduction"] = E0_RED

DESCS["atomic_number_Z"] = {x: float(atomic_numbers[EL[x]]) for x in ALL_POOL}
DESCS["atomic_mass"] = {x: float(atomic_masses[atomic_numbers[EL[x]]]) for x in ALL_POOL}
DESCS["covalent_radius"] = {x: float(covalent_radii[atomic_numbers[EL[x]]]) for x in ALL_POOL}
DESCS["metallic_radius"] = {x: R_MET[EL[x]] for x in ALL_POOL}
DESCS["Pettifor_Mendeleev_no"] = {x: float(PETTIFOR_86[EL[x]]) for x in ALL_POOL}
DESCS["periodic_group"] = {x: float(GROUP[EL[x]]) for x in ALL_POOL}
DESCS["periodic_period"] = {x: float(PERIOD[EL[x]]) for x in ALL_POOL}
DESCS["valence_electrons"] = {x: float(N_VAL[EL[x]]) for x in ALL_POOL}
DESCS["melting_point_K"] = {x: TMELT[EL[x]] for x in ALL_POOL}
DESCS["boiling_point_K"] = {x: TBOIL[EL[x]] for x in ALL_POOL}
DESCS["density_g_cm3"] = {x: DENSITY[EL[x]] for x in ALL_POOL}
DESCS["molar_volume_cm3"] = {x: float(atomic_masses[atomic_numbers[EL[x]]]) / DENSITY[EL[x]] for x in ALL_POOL}
DESCS["cohesive_energy_eV"] = {x: ECOH[EL[x]] for x in ALL_POOL}
DESCS["thermal_conductivity_W_mK"] = {x: K_TH[EL[x]] for x in ALL_POOL}
DESCS["electrical_conductivity_MSm"] = {x: SIGMA_E[EL[x]] for x in ALL_POOL}
DESCS["bulk_modulus_GPa"] = {x: BULK_MOD[EL[x]] for x in ALL_POOL}
DESCS["specific_heat_Cp"] = {x: CP_MASS[EL[x]] for x in ALL_POOL}
DESCS["speed_of_sound_m_s"] = {x: float(V_SOUND[EL[x]]) for x in ALL_POOL}
DESCS["Debye_temp_K"] = {x: float(T_DEBYE[EL[x]]) for x in ALL_POOL}
DESCS["crustal_abundance_log10ppm"] = {x: CRUST_LOG_PPM[EL[x]] for x in ALL_POOL}

DESCS["dHf_sulfide_per_M"] = DHF_SULFIDE_PER_M
DESCS["dHf_sulfide_per_S"] = {x: DHF_SULFIDE_PER_M[x] / (Q[x] / 2.0) for x in ALL_POOL}
DESCS["dHf_chloride_per_M"] = DHF_CHLORIDE_PER_M
DESCS["dHf_chloride_per_Cl"] = {x: DHF_CHLORIDE_PER_M[x] / Q[x] for x in ALL_POOL}
DESCS["dHf_oxide_per_M"] = DHF_OXIDE_PER_M
DESCS["dHf_oxide_per_O"] = {x: DHF_OXIDE_PER_M[x] / (Q[x] / 2.0) for x in ALL_POOL}
DESCS["dHf_S_minus_Cl_eq"] = {x: DESCS["dHf_sulfide_per_S"][x] / 2.0 - DESCS["dHf_chloride_per_Cl"][x] for x in ALL_POOL}
DESCS["dHf_O_minus_S_eq"] = {x: DESCS["dHf_oxide_per_O"][x] - DESCS["dHf_sulfide_per_S"][x] for x in ALL_POOL}

# Extended 21 descriptors (total = 87!)
mc = card[hd.MACHINE]
TS_FULL = mc["TS_eV_per_M"]["다 퍼짐"]
TS_PAIR = mc["TS_eV_per_M"]["자리 짝마다 하나"]
NCONF_MAP = mc["geometry"]["서로_다른_배치"]
N_S6 = {d["id"]: len(d["compounds"]) for d in designs if d["id"] in ALL_POOL}

DESCS["thermal_diffusivity"] = {x: K_TH[EL[x]] / (DENSITY[EL[x]] * CP_MASS[EL[x]] * 1000.0) for x in ALL_POOL}
DESCS["specific_bulk_B_over_rho"] = {x: BULK_MOD[EL[x]] / DENSITY[EL[x]] for x in ALL_POOL}
DESCS["Young_modulus_GPa"] = {x: float(YOUNG[EL[x]]) for x in ALL_POOL}
DESCS["Shear_modulus_GPa"] = {x: float(SHEAR[EL[x]]) for x in ALL_POOL}
DESCS["work_function_eV"] = {x: WORK_FN[EL[x]] for x in ALL_POOL}
DESCS["electron_affinity_eV"] = {x: EA_ATOM[EL[x]] for x in ALL_POOL}
DESCS["D0_MS_bond_kJmol"] = {x: float(D0_MS[EL[x]]) for x in ALL_POOL}
DESCS["Tmelt_sulfide_K"] = {x: float(TMELT_MS[x]) for x in ALL_POOL}
DESCS["misfit_strain_sq_r6"] = {x: min(((R6[x] - (R6_LI if s == "Li" else R6_P)) / (R6_LI if s == "Li" else R6_P)) ** 2 for s in SITES[x]) for x in ALL_POOL}
DESCS["charge_gap_|q-q_site|"] = {x: float(hd.charge_gap(Q[x])) for x in ALL_POOL}
DESCS["TS_full_min_site"] = {x: min(TS_FULL[f"{s}{Q[x]}"] for s in SITES[x]) for x in ALL_POOL}
DESCS["TS_pair_max_site"] = {x: max(TS_PAIR[f"{s}{Q[x]}"] for s in SITES[x]) for x in ALL_POOL}
DESCS["n_distinct_configs_min"] = {x: float(min(NCONF_MAP[f"{s}{Q[x]}"] for s in SITES[x])) for x in ALL_POOL}
DESCS["n_S6_binary_compounds"] = {x: float(N_S6[x]) for x in ALL_POOL}
DESCS["dHf_MS_rel_Li2S"] = {x: DESCS["dHf_sulfide_per_S"][x] - (-441.4) for x in ALL_POOL}
DESCS["Kapustinskii_MS_proxy"] = {x: (Q[x] * 2.0) / (R6[x] + 1.84) for x in ALL_POOL}
DESCS["heat_of_fusion_kJmol"] = {x: HFUS[EL[x]] for x in ALL_POOL}
DESCS["heat_of_vaporization"] = {x: HVAP[EL[x]] for x in ALL_POOL}
DESCS["commodity_cost_USD_kg"] = {x: COST_USD_KG[EL[x]] for x in ALL_POOL}
DESCS["thermal_expansion_ppmK"] = {x: ALPHA_TH[EL[x]] for x in ALL_POOL}
DESCS["Pauling_ionicity_MS"] = {x: 1.0 - math.exp(-0.25 * (2.58 - CHI_PAULING[EL[x]]) ** 2) for x in ALL_POOL}

assert len(DESCS) == 87, f"Expected 87 descriptors, got {len(DESCS)}"

# Composite trivial rulers (tested alongside the 87 1D descriptors)
COMPOSITES = {
    "q * Z": {x: float(Q[x] * Z_OF[x]) for x in ALL_POOL},
    "q * mass": {x: float(Q[x] * atomic_masses[Z_OF[x]]) for x in ALL_POOL},
    "q^2 * Z": {x: float((Q[x] ** 2) * Z_OF[x]) for x in ALL_POOL},
    "1.5*charge_gap + 0.05*Z": {x: 1.5 * hd.charge_gap(Q[x]) + 0.05 * Z_OF[x] for x in ALL_POOL},
    "q + 0.05*Z": {x: float(Q[x]) + 0.05 * Z_OF[x] for x in ALL_POOL},
    "q * r6": {x: float(Q[x]) * R6[x] for x in ALL_POOL},
    "q * R_met": {x: float(Q[x]) * R_MET[EL[x]] for x in ALL_POOL},
    "Z / k_th": {x: Z_OF[x] / K_TH[EL[x]] for x in ALL_POOL},
    "q / chi_P": {x: Q[x] / CHI_PAULING[EL[x]] for x in ALL_POOL},
}

results = {"n_1d_descriptors": len(DESCS)}

# ============================================================================
# 1. Q2: ALL 6+ ROWS OF §2 TABLE + CONFOUNDING MATRICES
# ============================================================================
scenarios = {
    "rev2_pooled_5v5": (["Ag1", "Mg2", "Si4", "Al3", "Ca2"], ["Y3", "La3", "Nd3", "Sb5", "Ta5"]),
    "ga_as_010_poor_5v6": (["Ag1", "Mg2", "Si4", "Al3", "Ca2"], ["Y3", "La3", "Nd3", "Sb5", "Ta5", "Ga3"]),
    "ca_undecided_4v5": (["Ag1", "Mg2", "Si4", "Al3"], ["Y3", "La3", "Nd3", "Sb5", "Ta5"]),
    "m_only_priority_6v5": (["Ag1", "Mg2", "Al3", "Ca2", "Zn2", "Ga3"], ["Y3", "La3", "Nd3", "Sb5", "Ta5"]),
    "m_in_second_phase_only_5v2": (["Ag1", "Mg2", "Si4", "Al3", "Ca2"], ["Y3", "Sb5"]),
    "drop_weak_labels_4v3": (["Ag1", "Si4", "Al3", "Ca2"], ["Y3", "La3", "Ta5"]),
    "ca_undec_and_ga_poor_4v6": (["Ag1", "Mg2", "Si4", "Al3"], ["Y3", "La3", "Nd3", "Sb5", "Ta5", "Ga3"]),
}

M_ONLY_LPSCL = {
    "Ag1": True, "Mg2": False, "Si4": False, "Al3": True, "Ca2": True,
    "Zn2": True, "Ga3": True,
    "Y3": False, "La3": False, "Nd3": False, "Sb5": False, "Ta5": False,
}
EXP_SITE = {
    "Ag1": "Li", "Mg2": "Li", "Al3": "Li", "Ca2": "Li", "Zn2": "Li", "Ga3": "Li",
    "Si4": "P", "Y3": "P", "La3": "P", "Nd3": "P", "Sb5": "P", "Ta5": "P",
}

q2_table = {}
for name, (good, poor) in scenarios.items():
    cls = {k: hd.GOOD for k in good} | {k: hd.POOR for k in poor}
    tbl = hd.g4_table(cls, M_OF, Q_OF)
    p_frac = Fraction(*tbl["p_joint"])
    p_u = Fraction(*tbl["p_pairs_only"])
    g_mo = sum(M_ONLY_LPSCL[k] for k in good)
    p_mo = sum(M_ONLY_LPSCL[k] for k in poor)
    _, fisher_mo = fisher_exact([[g_mo, len(good) - g_mo], [p_mo, len(poor) - p_mo]])
    g_li = sum(EXP_SITE[k] == "Li" for k in good)
    p_li = sum(EXP_SITE[k] == "Li" for k in poor)
    _, fisher_site = fisher_exact([[g_li, len(good) - g_li], [p_li, len(poor) - p_li]])
    q2_table[name] = {
        "n_good": len(good), "n_poor": len(poor), "n_pairs": len(good) * len(poor),
        "u_max": tbl["u_max"],
        "n_same_q": len(tbl["same_q_pairs"]), "same_q_pairs": tbl["same_q_pairs"],
        "n_heavy": len(tbl["heavy_pairs"]), "heavy_pairs": tbl["heavy_pairs"],
        "p_pairs_only": f"{p_u.numerator}/{p_u.denominator} = {float(p_u):.6f}",
        "p_joint": f"{p_frac.numerator}/{p_frac.denominator} = {float(p_frac):.6f}",
        "u_Z": tbl["u_Z"], "u_best_charge_only": tbl["u_best_charge_only"], "u_charge_gap": tbl["u_charge_gap"],
        "simple_rulers": tbl["simple_rulers"],
        "m_only_confound": f"good {g_mo}/{len(good)} vs poor {p_mo}/{len(poor)} (Fisher p={fisher_mo:.4f})",
        "site_confound": f"good Li-site {g_li}/{len(good)} vs poor Li-site {p_li}/{len(poor)} (Fisher p={fisher_site:.4f})",
        "meets_open_cond": (
            len(good) >= hd.TH["G4_min_good"]
            and len(poor) >= hd.TH["G4_min_poor"]
            and len(tbl["same_q_pairs"]) >= hd.TH["G4_min_same_q"]
            and p_frac <= Fraction(str(hd.TH["G4_p_max"]))
        ),
    }
results["Q2_scenarios"] = q2_table

# ============================================================================
# 2. Q3-A: Exact Correlated-Block Nulls + Charge-Order Null + Gaussian MC
# ============================================================================
def exact_block_null(good, poor, blocks, pairs, u_max):
    good_set, poor_set = set(good), set(poor)
    elem_to_block = {}
    for bi, blk in enumerate(blocks):
        types = {("G" if x in good_set else "P") for x in blk}
        assert len(types) == 1, f"Mixed block: {blk}"
        for x in blk:
            elem_to_block[x] = bi
    b_pairs = sorted({(elem_to_block[g], elem_to_block[b]) for g, b in pairs})
    assert all(bg != bb for bg, bb in b_pairs)
    b_type = ["G" if blocks[bi][0] in good_set else "P" for bi in range(len(blocks))]
    b_size = [len(blk) for blk in blocks]
    B = len(blocks)
    hits = 0
    total = math.factorial(B)
    for perm in permutations(range(B)):
        pos = {bi: idx for idx, bi in enumerate(perm)}
        if any(pos[bg] > pos[bb] for bg, bb in b_pairs):
            continue
        u = 0
        rem_good = len(good)
        for bi in perm:
            if b_type[bi] == "G":
                rem_good -= b_size[bi]
            else:
                u += b_size[bi] * rem_good
        if u <= u_max:
            hits += 1
    return Fraction(hits, total)

def exact_charge_order_plus_noise(good, poor, pairs, u_max):
    all_els = good + poor
    by_q = defaultdict(list)
    for x in all_els:
        by_q[Q_OF[x]].append(x)
    qs = sorted(by_q)
    within_perms = {q: list(permutations(by_q[q])) for q in qs}
    total_within = math.prod(len(v) for v in within_perms.values())
    total_all = math.factorial(len(qs)) * total_within
    hits_total = 0
    passing_q_orders = []
    for q_ord in permutations(qs):
        q_pos = {q: i for i, q in enumerate(q_ord)}
        if any(q_pos[Q_OF[g]] > q_pos[Q_OF[b]] for g, b in pairs):
            continue
        def gen(idx, acc):
            if idx == len(q_ord):
                yield acc
                return
            for wp in within_perms[q_ord[idx]]:
                yield from gen(idx + 1, acc + list(wp))
        q_hits = 0
        for order in gen(0, []):
            pos = {x: i for i, x in enumerate(order)}
            if any(pos[g] > pos[b] for g, b in pairs):
                continue
            u = sum(1 for g in good for b in poor if pos[b] < pos[g])
            if u <= u_max:
                q_hits += 1
        if q_hits > 0:
            hits_total += q_hits
            passing_q_orders.append((list(q_ord), f"{q_hits}/{total_within} = {q_hits/total_within:.4f}"))
    return Fraction(hits_total, total_all), passing_q_orders

block_nulls = {}
for sc_name, blks_spec in [
    ("rev2_pooled_5v5", {
        "8_blocks_RE3": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5"], ["Ta5"]],
        "7_blocks_RE3_Q5": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]],
        "6_blocks_RE3_Q5_AE2": [["Ag1"], ["Mg2", "Ca2"], ["Si4"], ["Al3"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]],
    }),
    ("ga_as_010_poor_5v6", {
        "9_blocks_RE3": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5"], ["Ta5"], ["Ga3"]],
        "8_blocks_RE3_Q5": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Ga3"]],
        "7_blocks_RE3_Q5_AE2": [["Ag1"], ["Mg2", "Ca2"], ["Si4"], ["Al3"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Ga3"]],
    }),
    ("ca_undecided_4v5", {
        "7_blocks_RE3": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Y3", "La3", "Nd3"], ["Sb5"], ["Ta5"]],
        "6_blocks_RE3_Q5": [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]],
    }),
    ("m_only_priority_6v5", {
        "9_blocks_RE3": [["Ag1"], ["Mg2"], ["Al3"], ["Ca2"], ["Zn2"], ["Ga3"], ["Y3", "La3", "Nd3"], ["Sb5"], ["Ta5"]],
        "8_blocks_RE3_Q5": [["Ag1"], ["Mg2"], ["Al3"], ["Ca2"], ["Zn2"], ["Ga3"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]],
        "6_blocks_RE3_Q5_AE2_G13": [["Ag1"], ["Mg2", "Ca2"], ["Zn2"], ["Al3", "Ga3"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]],
    }),
]:
    good, poor = scenarios[sc_name]
    cls = {k: hd.GOOD for k in good} | {k: hd.POOR for k in poor}
    same, heavy = hd.must_pairs(cls, M_OF, Q_OF)
    u_max = hd.u_limit(len(good), len(poor))
    iid_p = hd.gate_chance(good, poor, same + heavy, u_max)
    entry = {"IID": f"{iid_p.numerator}/{iid_p.denominator} = {float(iid_p):.6f}"}
    for bname, blks in blks_spec.items():
        bp = exact_block_null(good, poor, blks, same + heavy, u_max)
        entry[bname] = f"{bp.numerator}/{bp.denominator} = {float(bp):.6f} ({float(bp)/float(iid_p):.2f}x)"
    cp, q_ords = exact_charge_order_plus_noise(good, poor, same + heavy, u_max)
    entry["random_charge_order_plus_noise"] = f"{cp.numerator}/{cp.denominator} = {float(cp):.6f} ({float(cp)/float(iid_p):.2f}x)"
    entry["n_passing_q_orders"] = len(q_ords)
    entry["passing_q_orders"] = q_ords
    block_nulls[sc_name] = entry
results["Q3_exact_block_and_charge_nulls"] = block_nulls

# Gaussian correlated MC (N=500,000) on Rev-2 5/5
rng = np.random.default_rng(20261222)
N_MC = 500_000
good5, poor5 = scenarios["rev2_pooled_5v5"]
iid_5v5 = 49 / 2400

def gaussian_mc_5v5(rho, mode, n_trials=N_MC):
    if mode == "chem_families_RE3_Q5":
        blocks = [[5, 6, 7], [8, 9]]
    elif mode == "chem_families_RE3_Q5_AE2":
        blocks = [[5, 6, 7], [8, 9], [1, 4]]
    elif mode == "same_charge_blocks":
        blocks = [[1, 4], [3, 5, 6, 7], [8, 9]]
    else:
        raise ValueError(mode)
    X = rng.standard_normal((n_trials, 10))
    if rho > 0:
        sr, s1r = math.sqrt(rho), math.sqrt(1.0 - rho)
        for blk in blocks:
            z = rng.standard_normal((n_trials, 1))
            X[:, blk] = sr * z + s1r * X[:, blk]
    ok_mp = (X[:, 3] < X[:, 5]) & (X[:, 3] < X[:, 6]) & (X[:, 3] < X[:, 7]) & (X[:, 0] < X[:, 5])
    U = (X[:, 5:][:, None, :] < X[:, :5][:, :, None]).sum(axis=(1, 2))
    passed = ok_mp & (U <= 3)
    p_hat = float(passed.mean())
    se = math.sqrt(p_hat * (1.0 - p_hat) / n_trials)
    return p_hat, se

mc_gauss = {}
for mode in ("chem_families_RE3_Q5", "chem_families_RE3_Q5_AE2", "same_charge_blocks"):
    mc_gauss[mode] = {}
    for rho in (0.0, 0.3, 0.5, 0.7, 0.85):
        p_hat, se = gaussian_mc_5v5(rho, mode)
        mc_gauss[mode][str(rho)] = f"{p_hat:.5f} ± {se:.5f} ({p_hat/iid_5v5:.2f}x IID)"
results["Q3_gaussian_mc_5v5"] = mc_gauss

# ============================================================================
# 3. Q3-B: FULL 87-DESCRIPTOR + COMPOSITE BATTERY ON 5/5, 5/6, 4/5, 6/5
# ============================================================================
def eval_battery(good, poor):
    cls = {k: hd.GOOD for k in good} | {k: hd.POOR for k in poor}
    keys = good + poor
    passing_1d = []
    near_1d = []
    for dname, dmap in DESCS.items():
        for sign, dir_str in ((+1, "lower=sol"), (-1, "higher=sol")):
            sv = {k: sign * dmap[k] for k in keys}
            g4 = hd.gate4(sv, cls, M_OF, Q_OF)
            if g4["통과"]:
                passing_1d.append({
                    "descriptor": dname, "dir": dir_str,
                    "U": g4["뒤집힌_짝"], "u_max": g4["한도"],
                    "values": {k: round(dmap[k], 4) for k in keys},
                })
            elif g4["뒤집힌_짝"] <= g4["한도"] and len(g4["어긋난_꼭_짝"]) == 1:
                near_1d.append((dname, dir_str, g4["뒤집힌_짝"], g4["어긋난_꼭_짝"]))

    passing_comp = {}
    for cname, cmap in COMPOSITES.items():
        r_pos = hd.gate4({k: cmap[k] for k in keys}, cls, M_OF, Q_OF)
        r_neg = hd.gate4({k: -cmap[k] for k in keys}, cls, M_OF, Q_OF)
        passing_comp[cname] = {
            "lower=sol": {"U": r_pos["뒤집힌_짝"], "wrong": r_pos["어긋난_꼭_짝"], "pass": r_pos["통과"]},
            "higher=sol": {"U": r_neg["뒤집힌_짝"], "wrong": r_neg["어긋난_꼭_짝"], "pass": r_neg["통과"]},
        }

    # Exact passing c interval for |q - q_site| + c*Z (c >= 0) and q + c*Z (c >= 0)
    def find_c_intervals(base_fn):
        crits = {0.0, 1e-6, 100.0}
        for a, b in combinations(keys, 2):
            dz = Z_OF[a] - Z_OF[b]
            if dz != 0:
                c = -(base_fn(a) - base_fn(b)) / dz
                if c > 0:
                    crits.add(c)
        sc = sorted(crits)
        ivs = []
        for i in range(len(sc) - 1):
            mid = 0.5 * (sc[i] + sc[i + 1])
            g4 = hd.gate4({k: base_fn(k) + mid * Z_OF[k] for k in keys}, cls, M_OF, Q_OF)
            if g4["통과"]:
                ivs.append((round(sc[i], 6), round(sc[i + 1], 6), g4["뒤집힌_짝"]))
        return ivs

    # Random linear combinations of standardized (q, Z, r6, chi_P)
    feats = np.column_stack([
        [(Q[x] - np.mean([Q[y] for y in keys])) / (np.std([Q[y] for y in keys]) + 1e-12) for x in keys],
        [(Z_OF[x] - np.mean([Z_OF[y] for y in keys])) / (np.std([Z_OF[y] for y in keys]) + 1e-12) for x in keys],
        [(R6[x] - np.mean([R6[y] for y in keys])) / (np.std([R6[y] for y in keys]) + 1e-12) for x in keys],
        [(CHI_PAULING[EL[x]] - np.mean([CHI_PAULING[EL[y]] for y in keys])) / (np.std([CHI_PAULING[EL[y]] for y in keys]) + 1e-12) for x in keys],
    ])
    W = rng.standard_normal((200_000, 4))
    sc_m = W @ feats.T
    same, heavy = hd.must_pairs(cls, M_OF, Q_OF)
    imap = {x: i for i, x in enumerate(keys)}
    gi = [imap[x] for x in good]
    pi = [imap[x] for x in poor]
    u_lim = hd.u_limit(len(good), len(poor))
    u_arr = (sc_m[:, pi][:, None, :] < sc_m[:, gi][:, :, None]).sum(axis=(1, 2))
    mp = same + heavy
    ok_mp = np.all(sc_m[:, [imap[a] for a, _ in mp]] < sc_m[:, [imap[b] for _, b in mp]], axis=1) if mp else np.ones(200_000, dtype=bool)
    p_rand4d = float(((u_arr <= u_lim) & ok_mp).mean())

    return {
        "n_1d_tested": len(DESCS),
        "n_1d_passing": len(passing_1d),
        "passing_1d": passing_1d,
        "near_1d_count": len(near_1d),
        "composites": passing_comp,
        "passing_c_gap_plus_cZ": find_c_intervals(lambda k: float(hd.charge_gap(Q_OF[k]))),
        "passing_c_q_plus_cZ": find_c_intervals(lambda k: float(Q_OF[k])),
        "p_random_linear_q_Z_r6_chiP": round(p_rand4d, 5),
    }

desc_results = {}
for sc in ("rev2_pooled_5v5", "ga_as_010_poor_5v6", "ca_undecided_4v5", "m_only_priority_6v5"):
    desc_results[sc] = eval_battery(*scenarios[sc])
results["Q3_descriptors"] = desc_results

# Check what passing trivial rulers produce on the 76-list (27 pick-eligible) via hd.judge()!
cls5 = {c["id"]: c["class"] for c in mc["controls"]}
pick_pool = [d["id"] for d in designs if d["shortlist_ok"] and cls5.get(d["id"]) not in (hd.GOOD, hd.POOR, hd.NOTE)]
K_TH_ALL = {
    "Ag": 429, "Al": 237, "Au": 318, "B": 27.4, "Ba": 18.4, "Bi": 7.97, "Ca": 201,
    "Ce": 11.3, "Co": 100, "Cr": 93.9, "Cs": 35.9, "Cu": 401, "Dy": 10.7, "Er": 14.5,
    "Eu": 13.9, "Fe": 80.4, "Ga": 40.6, "Gd": 10.6, "Ge": 60.2, "Hf": 23.0, "Ho": 16.2,
    "In": 81.8, "Ir": 147, "K": 102.5, "La": 13.4, "Lu": 16.4, "Mg": 156, "Mn": 7.81,
    "Mo": 138, "Na": 142, "Nb": 53.7, "Nd": 16.5, "Ni": 90.9, "Os": 87.6, "Pd": 71.8,
    "Pr": 12.5, "Pt": 71.6, "Rb": 58.2, "Re": 48.0, "Rh": 150, "Ru": 117, "Sb": 24.4,
    "Sc": 15.8, "Si": 149, "Sm": 13.3, "Sn": 66.8, "Sr": 35.3, "Ta": 57.5, "Tb": 11.1,
    "Te": 3.0, "Ti": 21.9, "Tm": 16.9, "V": 30.7, "W": 173, "Y": 17.2, "Yb": 38.5,
    "Zn": 116, "Zr": 22.6,
}

ruler_maps = {}
for rname, rfn in [
    ("q * Z (scaled 0.01)", lambda m, q: 0.01 * q * hd.atomic_number(m)),
    ("1.5*gap + 0.05*Z", lambda m, q: 1.5 * hd.charge_gap(q) + 0.05 * hd.atomic_number(m)),
    ("-k_th (scaled 0.01)", lambda m, q: -0.01 * K_TH_ALL[m]),
]:
    vals_j = {}
    for d in designs:
        k = d["id"]
        v = rfn(d["M"], d["q"])
        n_b = 2 if cls5.get(k) in (hd.GOOD, hd.POOR) else 1
        vals_j[k] = {c["site"]: [v] * n_b for c in d["cells"]}
    jr = hd.judge(vals_j, cls5, designs, 28)
    if "멈춤" in jr:
        ruler_maps[rname] = {"stopped": jr["멈춤"], "reason": jr.get("까닭"), "G6": jr.get("G6")}
    else:
        by_grade = defaultdict(list)
        for k in pick_pool:
            by_grade[jr["등급"][k]["등급"]].append(k)
        ruler_maps[rname] = {
            "G4_mean": jr["G4"]["평균"],
            "G6": jr["G6"],
            "cuts": jr["기준"]["평균"],
            "pick_pool_grades": dict(by_grade),
            "picks": jr["후보"],
            "n_pick_elements": jr["후보_원소_수"],
            "picks_confirmed": jr["후보_확정"],
        }
results["Q3_trivial_ruler_76_map"] = ruler_maps

# ============================================================================
# 4. Q3-C: POWER & PER-BATCH RULE + GRADING DEAD-ZONE + LOO / 보류
# ============================================================================
def sim_stage2_power(
    delta_good_poor=0.50,
    sigma_model=0.15,
    sigma_batch_sampled=0.08,
    sigma_batch_exact=0.01,
    ca_bias=0.0,
    al_bias=0.0,
    n_trials=100_000,
):
    mu = np.array([0.0] * 5 + [delta_good_poor] * 5)
    mu[4] += ca_bias  # Ca2
    mu[3] += al_bias  # Al3
    e_model = rng.normal(0.0, sigma_model, size=(n_trials, 10))
    sb = np.array([
        sigma_batch_exact,    # Ag1
        sigma_batch_exact,    # Mg2
        sigma_batch_exact,    # Si4 (P4 exact)
        sigma_batch_sampled,  # Al3 (Li3/P3 sampled)
        sigma_batch_exact,    # Ca2
        sigma_batch_sampled,  # Y3
        sigma_batch_sampled,  # La3
        sigma_batch_sampled,  # Nd3
        sigma_batch_exact,    # Sb5
        sigma_batch_exact,    # Ta5
    ])
    b1 = mu + e_model + rng.normal(0.0, sb, size=(n_trials, 10))
    b2 = mu + e_model + rng.normal(0.0, sb, size=(n_trials, 10))
    bm = 0.5 * (b1 + b2)

    def check_g4(X):
        ok_mp = (X[:, 3] < X[:, 5]) & (X[:, 3] < X[:, 6]) & (X[:, 3] < X[:, 7]) & (X[:, 0] < X[:, 5])
        U = (X[:, 5:][:, None, :] < X[:, :5][:, :, None]).sum(axis=(1, 2))
        return ok_mp & (U <= 3), U

    p_m, u_m = check_g4(bm)
    p_1, _ = check_g4(b1)
    p_2, _ = check_g4(b2)
    p_all3 = p_m & p_1 & p_2

    gaps9 = np.abs(rng.normal(0.0, math.sqrt(2) * sigma_batch_sampled, size=(n_trials, 9)))
    med_gap = np.median(gaps9, axis=1)
    max_gap = np.max(gaps9, axis=1)
    p_g1 = med_gap <= 0.10

    idx = np.where(p_all3)[0]
    grade_stats = {}
    if len(idx) > 200:
        bm_ok, b1_ok, b2_ok = bm[idx], b1[idx], b2[idx]
        w_ok = np.maximum(0.10, 2.0 * med_gap[idx])
        t_sol_m = bm_ok[:, :5].max(axis=1)
        t_ins_m = np.sort(bm_ok[:, 5:], axis=1)[:, 1]
        t_sol_1 = b1_ok[:, :5].max(axis=1)
        t_ins_1 = np.sort(b1_ok[:, 5:], axis=1)[:, 1]
        t_sol_2 = b2_ok[:, :5].max(axis=1)
        t_ins_2 = np.sort(b2_ok[:, 5:], axis=1)[:, 1]

        v_good = rng.normal(0.0, math.hypot(sigma_model, sigma_batch_exact), size=len(idx))
        def gfn(v, ts, ti, w):
            return np.where((v <= ts) & (v <= ti - w), 1, np.where((v >= ti) & (v >= ts + w), -1, 0))
        g_m = gfn(v_good, t_sol_m, t_ins_m, w_ok)
        g_1 = gfn(v_good, t_sol_1, t_ins_1, w_ok)
        g_2 = gfn(v_good, t_sol_2, t_ins_2, w_ok)
        moved = (g_1 != g_m) | (g_2 != g_m)
        t_sol_loo = np.sort(bm_ok[:, :5], axis=1)[:, 3]
        t_ins_loo = np.sort(bm_ok[:, 5:], axis=1)[:, 2]
        loo_flag = (gfn(v_good, t_sol_loo, t_ins_m, w_ok) != g_m) | (gfn(v_good, t_sol_m, t_ins_loo, w_ok) != g_m)

        v_poor = rng.normal(delta_good_poor, math.hypot(sigma_model, sigma_batch_exact), size=len(idx))
        gp_m = gfn(v_poor, t_sol_m, t_ins_m, w_ok)
        gp_1 = gfn(v_poor, t_sol_1, t_ins_1, w_ok)
        gp_2 = gfn(v_poor, t_sol_2, t_ins_2, w_ok)
        p_moved = (gp_1 != gp_m) | (gp_2 != gp_m)
        grade_stats = {
            "P(T_sol >= T_insol | pass)": round(float((t_sol_m >= t_ins_m).mean()), 4),
            "good_sol_before_hold": round(float((g_m == 1).mean()), 4),
            "good_sol_after_hold": round(float(((g_m == 1) & (~moved)).mean()), 4),
            "good_hold_rate": round(float(moved.mean()), 4),
            "good_LOO_flag_rate": round(float(loo_flag.mean()), 4),
            "good_sol_AND_LOO_clean": round(float(((g_m == 1) & (~moved) & (~loo_flag)).mean()), 4),
            "poor_insol_after_hold": round(float(((gp_m == -1) & (~p_moved)).mean()), 4),
            "poor_hold_rate": round(float(p_moved.mean()), 4),
        }

    return {
        "P_G4_mean": round(float(p_m.mean()), 4),
        "P_G4_all3": round(float(p_all3.mean()), 4),
        "per_batch_penalty": round(float(p_m.mean() - p_all3.mean()), 4),
        "P_G1": round(float(p_g1.mean()), 4),
        "P_G1_and_G4_all3": round(float((p_g1 & p_all3).mean()), 4),
        "G1_max_gt_0.25_given_pass": round(float((max_gap[p_g1] > 0.25).mean()), 4) if p_g1.any() else None,
        "grade_stats": grade_stats,
    }

power_grid = {}
for label, kw in [
    ("ideal_d0.50_sm0.10_sb0.05", dict(delta_good_poor=0.50, sigma_model=0.10, sigma_batch_sampled=0.05)),
    ("ideal_d0.50_sm0.15_sb0.05", dict(delta_good_poor=0.50, sigma_model=0.15, sigma_batch_sampled=0.05)),
    ("real_d0.50_sm0.15_sb0.08", dict(delta_good_poor=0.50, sigma_model=0.15, sigma_batch_sampled=0.08)),
    ("real_d0.50_sm0.20_sb0.08", dict(delta_good_poor=0.50, sigma_model=0.20, sigma_batch_sampled=0.08)),
    ("noisy_d0.50_sm0.20_sb0.12", dict(delta_good_poor=0.50, sigma_model=0.20, sigma_batch_sampled=0.12)),
    ("mod_d0.30_sm0.15_sb0.08", dict(delta_good_poor=0.30, sigma_model=0.15, sigma_batch_sampled=0.08)),
    ("muy2025_Ca(+0.40)_sm0.15_sb0.05", dict(delta_good_poor=0.50, sigma_model=0.15, sigma_batch_sampled=0.05, ca_bias=0.40)),
    ("muy2025_Al(+0.30)_sm0.15_sb0.05", dict(delta_good_poor=0.50, sigma_model=0.15, sigma_batch_sampled=0.05, al_bias=0.30)),
    ("muy2025_Al(+0.50)_sm0.15_sb0.05", dict(delta_good_poor=0.50, sigma_model=0.15, sigma_batch_sampled=0.05, al_bias=0.50)),
]:
    power_grid[label] = sim_stage2_power(**kw)
results["Q3_power_and_grades"] = power_grid

# Concrete deterministic U=3 cases on Rev-2 5/5
cls5_only = {k: hd.GOOD for k in good5} | {k: hd.POOR for k in poor5}
det_cases = {}
for cname, ex in [
    ("1_bad_poor_Sb5_U3", {"Ag1": 0.0, "Mg2": 0.05, "Si4": 0.15, "Al3": 0.20, "Ca2": 0.25, "Sb5": 0.08, "Y3": 0.60, "La3": 0.70, "Nd3": 0.80, "Ta5": 0.90}),
    ("1_bad_good_Ca2_U3", {"Ag1": 0.0, "Mg2": 0.05, "Si4": 0.15, "Al3": 0.20, "Ca2": 0.85, "Y3": 0.50, "La3": 0.60, "Nd3": 0.70, "Sb5": 0.90, "Ta5": 1.00}),
    ("2_bad_poors_Sb5_Ta5_U3", {"Ag1": 0.0, "Mg2": 0.05, "Si4": 0.15, "Al3": 0.20, "Ca2": 0.25, "Sb5": 0.18, "Ta5": 0.22, "Y3": 0.60, "La3": 0.70, "Nd3": 0.80}),
]:
    g4 = hd.gate4(ex, cls5_only, M_OF, Q_OF)
    ts, ti = hd.cuts(ex, cls5_only)
    det_cases[cname] = {
        "G4": g4, "T_sol": ts, "T_insol": ti,
        "sol_cut": round(min(ts, ti - 0.10), 3), "insol_cut": round(max(ti, ts + 0.10), 3),
        "good_grades": {k: hd.grade(ex[k], True, (ts, ti), 0.10) for k in good5},
        "poor_grades": {k: hd.grade(ex[k], True, (ts, ti), 0.10) for k in poor5},
    }
results["Q3_deterministic_U3_cases"] = det_cases

# ============================================================================
# 5. Q3-D: MINIMAL NEW LABELS NEEDED
# ============================================================================
def test_aug(good, poor, blocks_spec):
    cls = {k: hd.GOOD for k in good} | {k: hd.POOR for k in poor}
    tbl = hd.g4_table(cls, M_OF, Q_OF)
    p_iid = Fraction(*tbl["p_joint"])
    same, heavy = hd.must_pairs(cls, M_OF, Q_OF)
    u_max = tbl["u_max"]
    bp = exact_block_null(good, poor, blocks_spec, same + heavy, u_max)
    keys = good + poor
    # Check |q - q_site| + c*Z (c >= 0)
    crits = {0.0, 1e-6, 100.0}
    for a, b in combinations(keys, 2):
        dz = Z_OF[a] - Z_OF[b]
        if dz != 0:
            c = -(hd.charge_gap(Q_OF[a]) - hd.charge_gap(Q_OF[b])) / dz
            if c > 0:
                crits.add(c)
    sc = sorted(crits)
    gap_cZ_pass = any(
        hd.gate4({k: hd.charge_gap(Q_OF[k]) + 0.5 * (sc[i] + sc[i + 1]) * Z_OF[k] for k in keys}, cls, M_OF, Q_OF)["통과"]
        for i in range(len(sc) - 1)
    )
    qZ_res = hd.gate4({k: Q_OF[k] * Z_OF[k] for k in keys}, cls, M_OF, Q_OF)
    pass_1d = []
    for dname, dmap in DESCS.items():
        for sign, ds in ((+1, "+"), (-1, "-")):
            if hd.gate4({k: sign * dmap[k] for k in keys}, cls, M_OF, Q_OF)["통과"]:
                pass_1d.append(f"{ds}{dname}")
    return {
        "shape": f"{len(good)}/{len(poor)}",
        "u_max": u_max, "n_same_q": len(same), "n_heavy": len(heavy),
        "p_IID": f"{p_iid.numerator}/{p_iid.denominator} = {float(p_iid):.5f}",
        "p_block": f"{bp.numerator}/{bp.denominator} = {float(bp):.5f}",
        "qZ_pass": qZ_res["통과"], "qZ_U": qZ_res["뒤집힌_짝"], "qZ_wrong": qZ_res["어긋난_꼭_짝"],
        "gap_cZ_pass": gap_cZ_pass,
        "n_1d_pass": len(pass_1d), "pass_1d": pass_1d,
    }

aug_tests = {
    "baseline_5v5": test_aug(good5, poor5, [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]]),
    "+1_Zr4_poor_(5v6)": test_aug(good5, poor5 + ["Zr4"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Zr4"]]),
    "+1_Ti4_poor_(5v6)": test_aug(good5, poor5 + ["Ti4"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Ti4"]]),
    "+1_Sc3_poor_(5v6)": test_aug(good5, poor5 + ["Sc3"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Sc3"]]),
    "+1_B3_poor_(5v6)": test_aug(good5, poor5 + ["B3"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["B3"]]),
    "+1_Sn4_good_(6v5)": test_aug(good5 + ["Sn4"], poor5, [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Sn4"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]]),
    "+1_Ba2_good_(6v5)": test_aug(good5 + ["Ba2"], poor5, [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Ba2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"]]),
    "+2_Sn4_good+Zr4_poor_(6v6)": test_aug(good5 + ["Sn4"], poor5 + ["Zr4"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Sn4"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Zr4"]]),
    "+2_Sn4_good+Ti4_poor_(6v6)": test_aug(good5 + ["Sn4"], poor5 + ["Ti4"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Sn4"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Ti4"]]),
    "+2_Sn4_good+Sc3_poor_(6v6)": test_aug(good5 + ["Sn4"], poor5 + ["Sc3"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Sn4"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Sc3"]]),
    "+2_Ba2_good+Zr4_poor_(6v6)": test_aug(good5 + ["Ba2"], poor5 + ["Zr4"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Ba2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Zr4"]]),
    "+2_Zr4+Sc3_poor_(5v7)": test_aug(good5, poor5 + ["Zr4", "Sc3"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Zr4"], ["Sc3"]]),
    "+3_Sn4_good+Zr4+Sc3_poor_(6v7)": test_aug(good5 + ["Sn4"], poor5 + ["Zr4", "Sc3"], [["Ag1"], ["Mg2"], ["Si4"], ["Al3"], ["Ca2"], ["Sn4"], ["Y3", "La3", "Nd3"], ["Sb5", "Ta5"], ["Zr4"], ["Sc3"]]),
    "pure_Monly_4v4(Ag,Al,Ca,Zn_vs_Sc,Y,Zr,Ta)": test_aug(["Ag1", "Al3", "Ca2", "Zn2"], ["Sc3", "Y3", "Zr4", "Ta5"], [["Ag1"], ["Al3"], ["Ca2"], ["Zn2"], ["Sc3", "Y3"], ["Zr4"], ["Ta5"]]),
}
results["Q3_minimal_new_labels"] = aug_tests

# ============================================================================
# 6. Q5: MILLING-ONLY IMPACT CHECK
# ============================================================================
cur_ctrl = {c["id"]: (c.get("x_single_max"), c.get("x_second_min"), c["class"]) for c in mc["controls"]}
milling_check = {}
for k, add_xs, add_x2, note in [
    ("Y3", 0.10, 0.10, "Toan 2024 x_s=0.10 (NOT >0.10); Hikima 2020 YCl3 at x=0.10 (NOT <0.10) -> Y3 stays poor"),
    ("Ca2", 0.11, 0.20, "Hikima 2020 x_s=0.11/fu, x_2=0.20; Toan 2024 x_s=0.10 -> Ca2 stays good"),
    ("Mg2", 0.10, None, "Toan 2024 x_s=0.10 -> Mg2 stays good"),
    ("Al3", 0.10, None, "Toan 2024 x_s=0.10 -> Al3 stays good"),
    ("Zn2", 0.10, None, "Toan 2024 x_s=0.10 -> Zn2 stays undecided"),
    ("Ba2", 0.10, None, "Toan 2024 x_s=0.10 (NOT >0.10); Hikima 2020 BaS -> Ba2 stays undecided"),
]:
    old_xs, old_x2, old_cls = cur_ctrl.get(k, (None, None, "not_in_table"))
    new_xs = max([v for v in (old_xs, add_xs) if v is not None], default=None)
    new_x2 = min([v for v in (old_x2, add_x2) if v is not None], default=None)
    new_cls = hd.label_class(new_xs, new_x2)
    milling_check[k] = {
        "old": (old_xs, old_x2, old_cls),
        "new": (new_xs, new_x2, new_cls),
        "changed": (new_cls != old_cls) if old_cls != "not_in_table" else (new_cls != hd.OPEN),
        "note": note,
    }
results["Q5_milling_label_impact"] = milling_check

(OUT / "gx2_quant_results.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

# Concise structured printout
print("=== Q2 SCENARIOS ===")
for k, v in q2_table.items():
    print(f"  {k:28s} | {v['n_good']}/{v['n_poor']} u={v['u_max']} sq={v['n_same_q']} hv={v['n_heavy']} | p_U={v['p_pairs_only']} | p_joint={v['p_joint']} | open={v['meets_open_cond']}")
    print(f"      u_Z={v['u_Z']} u_best_q={v['u_best_charge_only']} rulers={v['simple_rulers']} | {v['m_only_confound']} | {v['site_confound']}")

print("\n=== Q3 EXACT BLOCK & CHARGE NULLS ===")
for k, v in block_nulls.items():
    print(f"  [{k}]")
    for bk, bv in v.items():
        if bk != "passing_q_orders":
            print(f"    {bk:32s}: {bv}")

print("\n=== Q3 GAUSSIAN MC (Rev-2 5/5, N=500k) ===")
for mode, d in mc_gauss.items():
    print(f"  {mode}:")
    for r, v in d.items():
        print(f"    rho={r}: {v}")

print("\n=== Q3 87-DESCRIPTOR + COMPOSITE BATTERY ===")
for sc, d in desc_results.items():
    p1 = [f"{x['descriptor']}({x['dir']},U={x['U']})" for x in d["passing_1d"]]
    print(f"  [{sc}] 1D tested={d['n_1d_tested']} -> PASSING 1D ({len(p1)}): {p1}")
    print(f"      |q-q_site|+cZ pass intervals: {d['passing_c_gap_plus_cZ']}")
    print(f"      q+cZ pass intervals:          {d['passing_c_q_plus_cZ']}")
    print(f"      P(rand linear q,Z,r6,chiP):   {d['p_random_linear_q_Z_r6_chiP']}")
    cpass = [f"{cn}({dr},U={cv[dr]['U']})" for cn, cv in d["composites"].items() for dr in ("lower=sol", "higher=sol") if cv[dr]["pass"]]
    print(f"      PASSING COMPOSITES ({len(cpass)}): {cpass}")

print("\n=== Q3 TRIVIAL RULERS ON 76-MAP (27 pick-eligible) ===")
for rn, rv in ruler_maps.items():
    if "stopped" in rv:
        print(f"  {rn}: STOPPED at {rv['stopped']} ({rv['reason']})")
    else:
        print(f"  {rn}: G4_U={rv['G4_mean']['뒤집힌_짝']} G6_pass={rv['G6']['통과']} (IQR={rv['G6']['사분위_범위']:.3f}, SD={rv['G6']['묶음_안_SD']:.3f}) cuts={rv['cuts']}")
        print(f"      grades={rv['pick_pool_grades']}")
        print(f"      picks={rv['picks']} (n_el={rv['n_pick_elements']}, confirmed={rv['picks_confirmed']})")

print("\n=== Q3 POWER & GRADES (Rev-2 5/5, N=100k) ===")
for k, v in power_grid.items():
    print(f"  {k:34s}: mean={v['P_G4_mean']:.4f} all3={v['P_G4_all3']:.4f} (pen={v['per_batch_penalty']:+.4f}) G1={v['P_G1']:.4f} G1&all3={v['P_G1_and_G4_all3']:.4f} G1_max>0.25={v['G1_max_gt_0.25_given_pass']}")
    if v["grade_stats"]:
        gs = v["grade_stats"]
        print(f"      T_sol>=T_ins={gs['P(T_sol >= T_insol | pass)']} good_sol={gs['good_sol_before_hold']}->{gs['good_sol_after_hold']}(hold={gs['good_hold_rate']},LOO_flag={gs['good_LOO_flag_rate']},clean={gs['good_sol_AND_LOO_clean']}) poor_insol={gs['poor_insol_after_hold']}(hold={gs['poor_hold_rate']})")

print("\n=== Q3 DETERMINISTIC U=3 CASES ===")
for k, v in det_cases.items():
    print(f"  {k}: pass={v['G4']['통과']} U={v['G4']['뒤집힌_짝']} cuts=({v['T_sol']},{v['T_insol']}) sol_cut={v['sol_cut']} ins_cut={v['insol_cut']}")
    print(f"      good={v['good_grades']}")
    print(f"      poor={v['poor_grades']}")

print("\n=== Q3 MINIMAL NEW LABELS ===")
for k, v in aug_tests.items():
    print(f"  {k:42s}: {v['shape']} u={v['u_max']} sq={v['n_same_q']} hv={v['n_heavy']} | IID={v['p_IID']} | BLK={v['p_block']} | qZ={v['qZ_pass']}(U={v['qZ_U']}) | gap+cZ={v['gap_cZ_pass']} | 1D={v['n_1d_pass']} {v['pass_1d']}")

print("\n=== Q5 MILLING IMPACT ===")
for k, v in milling_check.items():
    print(f"  {k}: old={v['old']} -> new={v['new']} changed={v['changed']}")
