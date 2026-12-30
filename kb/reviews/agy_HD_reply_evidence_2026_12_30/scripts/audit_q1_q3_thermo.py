#!/usr/bin/env python3
"""audit_q1_q3_thermo.py — Quantitative audit for Q1 (exchange & 6 conditions) and Q3 (0.38 eV anchor, standard states, pKa, SO4 competition, Born scaling)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
import json, math

EV = 27.211386245988
R_EV = 8.617333262e-5  # eV / K
T = 298.15
RT = R_EV * T
RT_LN10 = RT * math.log(10.0)

print("=== 1. EXACT THERMOCHEMICAL CONSTANTS AT 298.15 K ===")
print(f"RT           = {RT:.6f} eV ({RT*23.060548:.4f} kcal/mol)")
print(f"RT ln(10)    = {RT_LN10:.6f} eV/decade")
c_1atm = 101325.0 / (8.314462618 * T) / 1000.0  # mol/L
std_1M = RT * math.log(1.0 / c_1atm)
c_water = 997.0479 / 18.01528  # mol/L at 25 C (density 0.9970479 g/cm3)
std_w_5534 = RT * math.log(55.34)
std_w_5550 = RT * math.log(55.50)
print(f"1 atm -> 1 M: V_m = {1/c_1atm:.5f} L/mol -> RT ln(24.4654) = +{std_1M:.6f} eV (code: 0.0820)")
print(f"Liquid H2O at 25 C: {c_water:.4f} M -> RT ln(55.34) = +{std_w_5534:.6f} eV (code: 0.1031); RT ln(55.5) = +{std_w_5550:.6f} eV")
print(f"Combined (1 M + 55.34 M) = +{std_1M + std_w_5534:.6f} eV (code: 0.1851)")

print("\n=== 2. Q1: THERMAL / ENTROPIC SHIFT Δ(G - E) FROM STEP 4 (zn_step4_reading_2026_12_30.json) ===")
s4 = json.load(open(f"{_REPO_ROOT}/db/properties/zn_step4_reading_2026_12_30.json"))
print("Far desolvation (Δn = +1, includes +0.1851 eV std state):")
for r in s4["표"]["먼"]:
    dge = r["물속G"] - r["물속E"]
    dge_raw = dge - 0.1851
    drad = r["반지름E"] - r["물속E"]
    print(f"  {r['줄']:10s} {r['물'][0]}->{r['물'][1]} (O_carb={r['토막_산소']}): dE={r['물속E']:+.3f}, dG={r['물속G']:+.3f}, d(G-E)={dge:+.3f} (raw_1atm={dge_raw:+.3f}), dRad(1.39-2.10)={drad:+.3f}")

print("Near (outer-shell, Δn = 0, std state = 0):")
for r in s4["표"]["곁"]:
    dge = r["물속G"] - r["물속E"]
    drad = r["반지름E"] - r["물속E"]
    print(f"  {r['줄']:10s} out={r['밖의_물']} (O_carb={r['토막_산소']}): dE={r['물속E']:+.3f}, dG={r['물속G']:+.3f}, d(G-E)={dge:+.3f}, dRad(1.39-2.10)={drad:+.3f}")

# Differential thermal/entropy shift in Step 4 first step:
diff_far = s4["표"]["첫_단계의_차 (–COO⁻ 있음 − 없음)"]["먼"]
diff_near = s4["표"]["첫_단계의_차 (–COO⁻ 있음 − 없음)"]["곁"]
print(f"Step 4 1st-step differential ΔΔ(G-E): far = {diff_far['물속G'] - diff_far['물속E']:+.4f} eV, near = {diff_near['물속G'] - diff_near['물속E']:+.4f} eV")

# Monodentate vs bidentate thermal/entropy shift in Step 4:
print("Bidentate minus monodentate thermal/entropy shift Δ(G-E) within SAME stoichiometry:")
for sp in s4["종"]:
    if "붙은_꼴마다" in sp and "1" in sp["붙은_꼴마다"] and "2" in sp["붙은_꼴마다"]:
        m1, m2 = sp["붙은_꼴마다"]["1"], sp["붙은_꼴마다"]["2"]
        dE = (m2["E"] - m1["E"]) * EV
        dG = (m2["G"] - m1["G"]) * EV
        print(f"  {sp['종']:12s}: dE(bi-mono)={dE:+.4f} eV, dG(bi-mono)={dG:+.4f} eV, d(G-E)={dG-dE:+.4f} eV")

print("\n=== 3. Q1: PAA DEPROTONATION FREE ENERGY COST & SPECIATION IN 2 M ZnSO4 ===")
# Hydrolysis of 2 M ZnSO4: Zn(H2O)6^2+ <-> Zn(H2O)5(OH)+ + H+, pKa1 ~ 8.96 (Baes & Mesmer)
pH_hyd = 0.5 * (8.96 - math.log10(2.0))
print(f"Ideal Zn2+ hydrolysis pH at 2 M (pKa1=8.96): {pH_hyd:.2f} (literature measured 2 M ZnSO4 pH ~ 4.2-4.5; card uses 4.3)")
for pH in (4.2, 4.3, 4.5, 5.1):
    print(f"  At pH = {pH:.1f}:")
    for label, pKa in [("intrinsic PAA pKa0=4.25", 4.25), ("intrinsic PAA pKa0=4.50", 4.50),
                       ("polyelectrolyte high-I pKa_app=5.0", 5.0), ("polyelectrolyte mid-I pKa_app=5.5", 5.5),
                       ("polyelectrolyte low-I pKa_app=6.2", 6.2)]:
        dg = (pKa - pH) * RT_LN10
        alpha = 1.0 / (1.0 + 10.0**(pKa - pH))
        print(f"    {label:35s}: ΔG_deprot = {dg:+.4f} eV, ionized fraction α = {100*alpha:5.1f}%")

print("\n=== 4. Q1 & Q3: Zn-ACETATE ANCHOR, IONIC STRENGTH, SYMMETRY & SO4^2- COMPETITION ===")
# Acetate experimental benchmarks
for name, logK in [
    ("Krężel & Maret 2016 (I=0.1 M, 25 C)", 0.93),
    ("NIST/IUPAC zero ionic strength (I=0, 25 C)", 1.57),
    ("Mendes de Oliveira 2020 Raman CIP K=4.5 M^-1", math.log10(4.5)),
    ("Mendes de Oliveira 2020 Raman K=4.5-1.3=3.2", math.log10(3.2)),
    ("Mendes de Oliveira 2020 Raman K=4.5+1.3=5.8", math.log10(5.8)),
    ("ZnSO4(aq) I=0 (log K0 = 2.34)", 2.34),
    ("ZnSO4(aq) I=0.1 M (log K ~ 1.35)", 1.35),
]:
    dg = -RT_LN10 * logK
    print(f"  {name:46s}: logK = {logK:.3f}, ΔG_exp = {dg:+.4f} eV")

# Davies equation check for I=0.1 M -> I=0 for Zn2+ + OAc- -> ZnOAc+ (z_Zn=+2, z_OAc=-1, z_c=+1)
# log10(gamma_i) = -A * z_i^2 * (sqrt(I)/(1+sqrt(I)) - b*I), A=0.509 at 25 C
# log K(I) = log K0 + log(gamma_Zn * gamma_OAc / gamma_ZnOAc)
# sum(z^2_react) - z^2_prod = 4 + 1 - 1 = 4!
A_DH = 0.509
I = 0.1
f_I_03 = math.sqrt(I)/(1 + math.sqrt(I)) - 0.3 * I
f_I_02 = math.sqrt(I)/(1 + math.sqrt(I)) - 0.2 * I
dlogK_03 = 4 * A_DH * f_I_03
dlogK_02 = 4 * A_DH * f_I_02
print(f"\nDavies I=0.1 -> 0 M for Zn2+ + OAc- -> ZnOAc+ (ΔΣz^2 = -4):")
print(f"  b=0.3: ΔlogK = +{dlogK_03:.3f} (logK0 = {0.93+dlogK_03:.3f}, ΔG0 = {-RT_LN10*(0.93+dlogK_03):+.4f} eV, shift = {-RT_LN10*dlogK_03:+.4f} eV)")
print(f"  b=0.2: ΔlogK = +{dlogK_02:.3f} (logK0 = {0.93+dlogK_02:.3f}, ΔG0 = {-RT_LN10*(0.93+dlogK_02):+.4f} eV, shift = {-RT_LN10*dlogK_02:+.4f} eV)")
print(f"  Hub doc line 239 reports Davies I=0 -> -0.080 eV (matches b=0.3: {-RT_LN10*(0.93+dlogK_03):.3f} eV!)")

# Exact δ arithmetic for acetate (calc ΔG = -0.437 eV with σ=1 and +0.1031 eV water std state)
dG_calc_sig1 = -0.437
dG_exp_01 = -RT_LN10 * 0.93
dG_exp_00 = -RT_LN10 * 1.57
dG_exp_raman = -RT_LN10 * math.log10(4.5)
stat_6 = -RT * math.log(6.0)
stat_12 = -RT * math.log(12.0)
print(f"\nAcetate δ = ΔG_calc - ΔG_exp (calc ΔG[σ=1, 55.34M] = {dG_calc_sig1:+.3f} eV):")
print(f"  Using σ=1 vs I=0.1 M (-0.055 eV):                 δ = {dG_calc_sig1 - dG_exp_01:+.4f} eV  [author's 0.38 eV]")
print(f"  With -RT ln(6) = {stat_6:+.4f} vs I=0.1 M:          δ = {dG_calc_sig1 + stat_6 - dG_exp_01:+.4f} eV  [hub line 235: -0.43 eV!]")
print(f"  With -RT ln(12) = {stat_12:+.4f} (6 H2O x 2 O):    δ = {dG_calc_sig1 + stat_12 - dG_exp_01:+.4f} eV")
print(f"  Using σ=1 vs I=0 NIST (-0.093 eV):                δ = {dG_calc_sig1 - dG_exp_00:+.4f} eV")
print(f"  With -RT ln(6) vs I=0 NIST (-0.093 eV):           δ = {dG_calc_sig1 + stat_6 - dG_exp_00:+.4f} eV")
print(f"  Using σ=1 vs Raman CIP (-0.039 eV):               δ = {dG_calc_sig1 - dG_exp_raman:+.4f} eV")
print(f"  With -RT ln(6) vs Raman CIP (-0.039 eV):          δ = {dG_calc_sig1 + stat_6 - dG_exp_raman:+.4f} eV")
print(f"  IF water 55.34 M (+0.103 eV) had been omitted:    ΔG_calc would be {dG_calc_sig1 - 0.1031:+.3f} -> δ = {dG_calc_sig1 - 0.1031 - dG_exp_01:+.3f} eV (authors DID include +0.1031 eV correctly!)")

# Born q^2 scaling comparison
print("\n=== 5. BORN q^2 SOLVATION SCALING & SO4^2- COMPETITION ===")
rxns = [
    ("Zn2+ + OAc- -> ZnOAc+ (exchange)", 1**2 - (2**2 + (-1)**2), (-1)**2),
    ("Zn2+ + SO4^2- -> ZnSO4 (separated)", 0**2 - (2**2 + (-2)**2), (-2)**2),
    ("SSIP [Zn(H2O)6]·SO4 -> CIP [Zn(H2O)5(SO4)]·H2O", 0**2 - 0**2, 0),
    ("PAA-COO- + I2 -> [PAA-COO-·I2]-", (-1)**2 - ((-1)**2 + 0**2), (-1)**2),
    ("PAA-COO- + I3- -> [PAA-COO-·I3-]2-", (-2)**2 - ((-1)**2 + (-1)**2), (-1)**2),
    ("PAA-COO-Zn+ + I3- -> [PAA-COO-Zn·I3]0", 0**2 - ((+1)**2 + (-1)**2), (-1)**2),
]
for name, dq2, q2_bare in rxns:
    print(f"  {name:48s}: Δ(Σq^2) = {dq2:+2d}, bare anion q^2 = {q2_bare}")

# Mass-action competition in 2 M ZnSO4
# Compare ZnSO4 CIP fraction (44% in sat ~3.3 M; estimate at 2 M) and ZnOAc+ vs ZnSO4
K_so4_sat_cip = 44.0 / 56.0
dg_so4_cip = -RT * math.log(K_so4_sat_cip)
print(f"\nSulfate Raman CIP:SSIP = 44:56 -> ΔG(SSIP->CIP) = {dg_so4_cip:+.4f} eV (code B.EXP = 0.0062 eV)")
print(f"In 2 M ZnSO4, [SO4^2-]_tot = 2.0 M -> RT ln(2.0) = +{RT*math.log(2.0):.4f} eV driving force for SO4^2- coordination.")
print(f"Relative stability at I=0: log K0(ZnSO4) - log K0(ZnOAc+) = 2.34 - 1.57 = +0.77 -> ΔΔG° = {-RT_LN10*0.77:+.4f} eV (SO4^2- binds STRONGER than OAc- by 0.046 eV at I=0!)")
print(f"In 2 M ZnSO4, effective competition penalty if replacing SO4^2- instead of H2O: depends on [SO4^2-] free activity and CIP fraction (~30-44% of Zn2+ already has SO4^2- in 1st shell).")

# Debye length in 2 M ZnSO4
for label, I_M in [("Ideal 2 M ZnSO4 (2:2 salt, I=8 M)", 8.0), ("50% ion-paired (I_eff=4 M)", 4.0), ("I=0.1 M (acetate ref)", 0.1)]:
    # λ_D = 3.04 / sqrt(I) Å in water at 25 C
    lD = 3.04 / math.sqrt(I_M)
    print(f"  Debye length {label:36s}: λ_D = {lD:.2f} Å")
