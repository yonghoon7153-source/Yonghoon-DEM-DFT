#!/usr/bin/env python3
"""probe_hg_rules_and_math.py — Independent audit for Q1 (rules matrix), Q4 (combination count & math), Q8 & Q9 (all-on-hold risk & wrong-but-confident failure modes)."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json
import math
import os
import sys

REPO = _REPO_ROOT
BASE = _BASE_DIR
sys.path.insert(0, os.path.join(REPO, "tools", "sib"))

import red_orca as R
import red_read as M

EV, KT, KTH = M.EV, M.KT, M.KTH

print("=" * 80)
print("PART 1: EXACT RULE / SPEC CONSTANTS AUDIT (Q1)")
print("=" * 80)
decs = json.load(open(os.path.join(BASE, "sib_decisions.json"), encoding="utf-8"))
d0 = next(d for d in decs if d["id"] == "D-2026-12-30-sib-reduction-order")
d1 = next(d for d in decs if d["id"] == "D-2026-12-30-sib-reduction-order-amend1")
card = json.load(open(os.path.join(REPO, "db/properties/sib_reduction_order_estimand_2026_12_30.json"), encoding="utf-8"))
set1 = json.load(open(os.path.join(REPO, "db/inputs/sib_reduction_2026_12_30/SET.json"), encoding="utf-8"))
set2 = json.load(open(os.path.join(REPO, "db/inputs/sib_reduction_more_2026_12_31/SET.json"), encoding="utf-8"))

print("Card rule == R.RULE:", card["machine_checks"] == R.RULE)
print("d0.machine.rule == R.RULE:", d0["machine"]["rule"] == R.RULE)
print("SET1 rule == R.RULE:", set1["rule"] == R.RULE)
print("SET2 rule == R.RULE:", set2["rule"] == R.RULE)
print("d1.machine:", json.dumps(d1["machine"], ensure_ascii=False))
print("M.RULE2:", json.dumps(M.RULE2, ensure_ascii=False))

# Check SET1 & SET2 species properties
print("\nSpecies in SET1 (20) & SET2 (10) — checking 'same', 'bonds', 'core', 'cc':")
for label, sdoc in (("SET1", set1), ("SET2", set2)):
    for s in sdoc["species"]:
        print(f"  [{label}] {s['name']:12s} cat={str(s['cation']):4s} core={str(s['core']):5s} cc={str(s['cc']):5s} carb={bool(s['carbonyl'])} bonds={list(s['bonds'].keys())} same={s['same']}")

# Check na_dmc 'same' asymmetry!
dmc1 = next(s for s in set1["species"] if s["name"] == "na_dmc")
ec1 = next(s for s in set1["species"] if s["name"] == "na_ec")
vc1 = next(s for s in set1["species"] if s["name"] == "na_vc")
print(f"\nNote on symmetric species 'same': na_ec={ec1['same']}, na_vc={vc1['same']}, na_dmc={dmc1['same']}")

print("\n" + "=" * 80)
print("PART 2: COMBINATION COUNT & MATH AUDIT (Q4)")
print("=" * 80)
print(f"len(M.CASES) = {len(M.CASES)}")
print(f"FUN={M.FUN} (2) x EPS={M.EPS} (3) x lam_out={R.RULE['lam_out']} (2) x lam_out={R.RULE['lam_out']} (2) x k0={R.RULE['k0']} (2) = {2*3*2*2*2}")
print(f"E1 keys per pair: 2 FUN x 3 EPS = {len(M.FUN)*len(M.EPS)}")
print(f"B keys per pair:  2 FUN x 3 EPS = {len(M.FUN)*len(M.EPS)}")

# 2(i) Prove lam_in duplication when P['v']['b'] != P['m']['b'] or across functionals/eps/full_basis
S1 = {"name": "na_x", "cation": "Na", "carbonyl": [1, 2, 3, 4],
      "bonds": {"c1": [2, 3, 1.3], "e1": [3, 5, 1.4], "c2": [2, 4, 1.3], "e2": [4, 6, 1.4]},
      "same": {}, "core": True}
T_diff = M.fake_table(E1=-0.3, B={"c1": 0.3, "e1": 0.5, "c2": 0.35, "e2": 0.55}, lam=0.8, wide=0.08)
# Add a second b conformer that is lower in M06-2X (m) with a completely different lam_in (1.6 eV)
b2 = dict(T_diff["b"][0], id="x__b2", m=T_diff["b"][0]["m"] - 0.01, mf=T_diff["b"][0]["mf"] - 0.01,
          v=T_diff["b"][0]["v"] + 0.01, vf=T_diff["b"][0]["vf"] + 0.01, lam=1.6 / EV)
T_diff["b"].append(b2)
num = M.numbers(S1, T_diff)
print("\nQ4(i) lam_in audit with different lowest b conformer in v vs m AND full-basis triggered:")
print(f"  Selected b structure: v={num['구조']['v']['b']}, m={num['구조']['m']['b']}")
print(f"  온전한_기저 (full basis active): {num['온전한_기저']}")
print(f"  num['λ_안'] = {num['λ_안']:.6f} eV (SINGLE scalar; from v 30 core-basis of {num['구조']['v']['b']} ONLY!)")
print(f"  M06-2X's lowest b ({num['구조']['m']['b']}) has lam=1.60 eV, IGNORED; full-basis vf shift (+0.08 eV) IGNORED in λ_안!")
print(f"  Notice also: num['끊긴_뒤'] when 온전한_기저=True -> {num['끊긴_뒤']} (wait: fake_table put vf/mf on o:c1, let's check WITHOUT vf/mf on o:c1!)")
T_no_of = M.fake_table(E1=-0.3, wide=0.08)
T_no_of["o:c1"][0].pop("vf"); T_no_of["o:c1"][0].pop("mf")
num_no_of = M.numbers(S1, T_no_of)
print(f"  When o:c1 lacks vf/mf (as Pool.need() NEVER runs vf/mf for o:) & wide=True: 끊긴_뒤={num_no_of['끊긴_뒤']}, 모자람={num_no_of['모자람']}")

# 2(ii) Redundancy when kc-limited vs asymmetric penalty when k+-limited
print("\nQ4(ii) Redundancy of lam_out=0.5 vs 1.0 across barrier B (E1=0.0 V, lam_in=0.9 eV, 1 bond):")
print(f"  {'B (eV)':>7s} | {'k0=1.0: U(0.5)':>14s} {'U(1.0)':>10s} {'diff(0.5-1.0)':>14s} | {'k0=0.01: U(0.5)':>15s} {'U(1.0)':>10s} {'diff(0.5-1.0)':>14s}")
for B in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.55, 0.6, 0.65, 0.70, 0.74, 0.76, 0.80, 0.85, 0.88):
    u1_a = M.onset(0.0, 0.9 + 0.5, [B], 1.0)
    u1_b = M.onset(0.0, 0.9 + 1.0, [B], 1.0)
    u2_a = M.onset(0.0, 0.9 + 0.5, [B], 0.01)
    u2_b = M.onset(0.0, 0.9 + 1.0, [B], 0.01)
    f = lambda x: "None" if x is None else f"{x:+.4f}"
    d1s = "N/A" if (u1_a is None or u1_b is None) else f"{u1_a - u1_b:+.5f}"
    d2s = "N/A" if (u2_a is None or u2_b is None) else f"{u2_a - u2_b:+.5f}"
    print(f"  {B:7.2f} | {f(u1_a):>14s} {f(u1_b):>10s} {d1s:>14s} | {f(u2_a):>15s} {f(u2_b):>10s} {d2s:>14s}")

# 2(iii) Exact verification of rate(), onset(), inverted-region peak, and M (mean) check
print("\nQ4(iii) Inverted region & onset() peak check:")
for lam in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0, 1.5):
    for B in (0.75, 0.7568, 0.75684, 0.7569, 0.7575):
        kc = KTH * math.exp(-B / KT)
        r_lo = M.rate(-lam, 0.0, lam, kc)
        # Scan slightly below -lam to find true maximum
        best_r, best_g = max((M.rate(-lam - dg, 0.0, lam, kc), -lam - dg) for dg in [i * 0.001 for i in range(200)])
        if r_lo < 1.0 <= best_r or abs(best_r - r_lo) / max(r_lo, 1e-30) > 1e-3:
            print(f"  lam={lam:.2f} B={B:.5f}: rate(lo=-lam)={r_lo:.6f}, max_rate={best_r:.6f} at g={best_g:.4f} (onset returns {M.onset(0.0, lam, [B], 1.0)})")

# Verify k-/k+ formula & negative barrier clamping
print("\nQ4(iii) Check M (mean > 0.15 V) in pair():")
# Construct pair where equal-lam means > 0.15 V, all 48 signs > 0, but asymmetric (1.0, 0.5) mean is tiny (+0.01 V) AND k0=0.01 mean is 0.14 V!
sp2 = {n: {**S1, "name": n, "cation": "Na", "cc": n in ("na_ec", "na_fec", "na_emc")} for n in ("na_ec", "na_fec", "na_emc", "li_ec", "li_fec")}
sp2["li_ec"]["cation"] = "Li"; sp2["li_fec"]["cation"] = "Li"
z_ok = {m: {0: 0.0, -1: -(R.RULE["g0"][m] + R.RULE["g0_ref"]) / EV} for m in M.G0}
# Make na_fec have E1 = +0.35, B = 0.05, lam_in = 0.9; na_ec have E1 = +0.16, B = 0.05, lam_in = 0.9
# Delta E1 = 0.19 V -> equal-lam diff = +0.19 V (>0.15), asym (1.0, 0.5) diff = 0.19 - ~0.16 = +0.03 V (>0)!
tabs_asym = {
    "na_fec": M.fake_table(E1=0.35, B={"c1": 0.05, "e1": 0.5, "c2": 0.5, "e2": 0.5}, lam=0.9, name="na_fec"),
    "na_ec":  M.fake_table(E1=0.16, B={"c1": 0.05, "e1": 0.5, "c2": 0.5, "e2": 0.5}, lam=0.9, name="na_ec"),
    "na_emc": M.fake_table(E1=-0.20, B={"c1": 0.40, "e1": 0.5, "c2": 0.5, "e2": 0.5}, lam=0.9, name="na_emc"),
    "li_ec":  M.fake_table(E1=-0.20, B={"c1": 0.40, "e1": 0.5, "c2": 0.5, "e2": 0.5}, lam=0.9, cat="Li", name="li_ec"),
    "li_fec": M.fake_table(E1=+0.20, B={"c1": 0.40, "e1": 0.5, "c2": 0.5, "e2": 0.5}, lam=0.9, cat="Li", name="li_fec"),
}
V_asym = M.verdicts(sp2, tabs_asym, z_ok)
print("  Test equal-lam mean > 0.15 while asym (1.0, 0.5) mean ~ 0.03 V:")
print("  na_ec ↔ na_fec 점수:", json.dumps(V_asym["짝"]["na_ec ↔ na_fec"]["점수"], ensure_ascii=False))

# Check k0=0.01 vs k0=1.0 mean difference:
# Suppose na_fec has E1=0.10, B=0.20, lam_in=0.9; na_ec has E1=0.10, B=0.65, lam_in=0.9
# At k0=1.0: kc(0.65) limits na_ec strongly -> large diff (>0.15); at k0=0.01: kc(0.65) is enough -> smaller diff (<0.15)!
tabs_k0 = dict(tabs_asym)
tabs_k0["na_fec"] = M.fake_table(E1=0.10, B={"c1": 0.20, "e1": 0.8, "c2": 0.8, "e2": 0.8}, lam=0.9, name="na_fec")
tabs_k0["na_ec"]  = M.fake_table(E1=0.10, B={"c1": 0.65, "e1": 0.8, "c2": 0.8, "e2": 0.8}, lam=0.9, name="na_ec")
V_k0 = M.verdicts(sp2, tabs_k0, z_ok)
u_fec_1  = M.onset(0.10, 1.4, [0.20, 0.8, 0.8, 0.8], 1.0)
u_ec_1   = M.onset(0.10, 1.4, [0.65, 0.8, 0.8, 0.8], 1.0)
u_fec_01 = M.onset(0.10, 1.4, [0.20, 0.8, 0.8, 0.8], 0.01)
u_ec_01  = M.onset(0.10, 1.4, [0.65, 0.8, 0.8, 0.8], 0.01)
print(f"\n  Test k0=1.0 vs k0=0.01 mean (same E1=0.10, B_fec=0.20 vs B_ec=0.65):")
print(f"    k0=1.0  (lam_out=0.5): diff = {u_fec_1 - u_ec_1:+.4f} V")
print(f"    k0=0.01 (lam_out=0.5): diff = {u_fec_01 - u_ec_01:+.4f} V")
print("    na_ec ↔ na_fec 점수:", json.dumps(V_k0["짝"]["na_ec ↔ na_fec"]["점수"], ensure_ascii=False))

print("\n" + "=" * 80)
print("PART 3: Q8 & Q9 — ALL-ON-HOLD RISK & ASYMMETRIC PENALTY QUANTIFICATION")
print("=" * 80)
# Quantify the asymmetric penalty P_asym = U(lam_in + 0.5) - U(lam_in + 1.0) across realistic lam_in and B
print("Asymmetric (λ_X=1.0, λ_Y=0.5) penalty = U(E1, λ_in+0.5, B) - U(E1, λ_in+1.0, B) [V]:")
print(f"  {'lam_in':>6s} | " + " ".join(f"B={b:.2f}" for b in (0.05, 0.20, 0.35, 0.50, 0.60, 0.70)))
for li in (0.5, 0.7, 0.9, 1.1, 1.3, 1.5):
    row = []
    for b in (0.05, 0.20, 0.35, 0.50, 0.60, 0.70):
        u05 = M.onset(0.0, li + 0.5, [b], 1.0)
        u10 = M.onset(0.0, li + 1.0, [b], 1.0)
        row.append(f"{u05 - u10:+.4f}")
    print(f"  {li:6.2f} | " + " ".join(f"{x:>6s}" for x in row))

# Also at k0=0.01 (where the penalty is EVEN LARGER or SMALLER? Let's check!)
print("\nSame asymmetric penalty at k0 = 0.01 s⁻¹ [V]:")
print(f"  {'lam_in':>6s} | " + " ".join(f"B={b:.2f}" for b in (0.05, 0.20, 0.35, 0.50, 0.60, 0.70, 0.80)))
for li in (0.5, 0.7, 0.9, 1.1, 1.3, 1.5):
    row = []
    for b in (0.05, 0.20, 0.35, 0.50, 0.60, 0.70, 0.80):
        u05 = M.onset(0.0, li + 0.5, [b], 0.01)
        u10 = M.onset(0.0, li + 1.0, [b], 0.01)
        row.append(f"{u05 - u10:+.4f}")
    print(f"  {li:6.2f} | " + " ".join(f"{x:>6s}" for x in row))

# Realistic Stage-1 [Na(X)]+ carbonate model (from literature & card §0b / 미리_본_답)
# Note: EC vs FEC E1 diff ~ 0.29 V (card 0b); PC ~ EC (-0.02); VC ~ FEC or -0.05; DMC/EMC ~ EC - 0.15 to -0.35 V.
# Ring-opening barriers in [Na(X)]+:
#   FEC: ~0.08–0.30 eV (Okuno 2016: ~1.8 kcal/mol = 0.08 eV for Li-FEC C-O or F-assisted)
#   EC:  ~0.35–0.55 eV (C-O ring opening)
#   PC:  ~0.40–0.60 eV
#   VC:  ~0.45–0.75 eV (vinyl C=C ring is stiffer, C-O cleavage ~0.55-0.80 eV!)
#   DMC/EMC: ~0.55–0.85 eV (acyclic C-O cleavage barriers are often 15-20 kcal/mol = 0.65-0.87 eV!)
print("\nRealistic 6-carbonate Stage-1 simulation (15 Na pairs) — checking E1, B, and Score verdicts:")
scenarios = {
    "Baseline (reachable barriers)": {
        # (E1, [B_bonds], lam_in)
        "na_fec": ( 0.00, [0.15, 0.45, 0.50, 0.55, 0.30], 0.95),
        "na_vc":  (-0.08, [0.55, 0.70],                   0.85),
        "na_ec":  (-0.29, [0.45, 0.60],                   1.05),
        "na_pc":  (-0.31, [0.48, 0.62, 0.52, 0.65],       1.05),
        "na_emc": (-0.50, [0.65, 0.70, 0.68, 0.72],       1.10),
        "na_dmc": (-0.52, [0.68, 0.70, 0.68, 0.70],       1.10),
    },
    "High acyclic/VC barrier (DMC/EMC/VC ~ 0.78 eV -> 'not reached' at 1 s^-1)": {
        "na_fec": ( 0.00, [0.15, 0.45, 0.50, 0.55, 0.30], 0.95),
        "na_vc":  (-0.08, [0.78, 0.90],                   0.85),
        "na_ec":  (-0.29, [0.45, 0.60],                   1.05),
        "na_pc":  (-0.31, [0.48, 0.62, 0.52, 0.65],       1.05),
        "na_emc": (-0.50, [0.78, 0.82, 0.80, 0.84],       1.10),
        "na_dmc": (-0.52, [0.80, 0.82, 0.80, 0.82],       1.10),
    },
    "Realistic DFT spread (m vs v differ by ±0.08 V, eps 10/65 shift ±0.05 V)": {
        "na_fec": ( 0.00, [0.15, 0.45, 0.50, 0.55, 0.30], 0.95),
        "na_vc":  (-0.08, [0.55, 0.70],                   0.85),
        "na_ec":  (-0.29, [0.45, 0.60],                   1.05),
        "na_pc":  (-0.31, [0.48, 0.62, 0.52, 0.65],       1.05),
        "na_emc": (-0.50, [0.65, 0.70, 0.68, 0.72],       1.10),
        "na_dmc": (-0.52, [0.68, 0.70, 0.68, 0.70],       1.10),
    },
}

mols6 = ["na_fec", "na_vc", "na_ec", "na_pc", "na_emc", "na_dmc"]
for sname, cfg in scenarios.items():
    print(f"\n  Scenario: {sname}")
    sp6 = {}
    tabs6 = {}
    for m in mols6:
        e1, bs, li = cfg[m]
        bdict = {f"b{i}": v for i, v in enumerate(bs)}
        sp6[m] = {"name": m, "cation": "Na", "carbonyl": [1, 2, 3, 4],
                  "bonds": {k: [2, 3, 1.33] for k in bdict}, "same": {}, "core": True,
                  "cc": m in ("na_ec", "na_fec", "na_emc")}
        dv = {}
        if "spread" in sname:
            # realistic functional & eps noise (e.g. +0.06 on m for vc, -0.05 on v10 for fec)
            if m == "na_fec": dv = {("m", "30"): -0.04, ("m", "10"): -0.06, ("m", "65"): -0.02, ("v", "10"): -0.03, ("v", "65"): +0.02}
            if m == "na_vc":  dv = {("m", "30"): +0.06, ("m", "10"): +0.08, ("m", "65"): +0.04}
            if m == "na_ec":  dv = {("m", "30"): +0.03, ("m", "10"): +0.05, ("m", "65"): +0.01}
        tabs6[m] = M.fake_table(E1=e1, B=bdict, lam=li, dv=dv, name=m)
    for lm, e1 in (("li_ec", -0.20), ("li_fec", 0.15)):
        sp6[lm] = {"name": lm, "cation": "Li", "carbonyl": [1, 2, 3, 4],
                   "bonds": {"c1": [2, 3, 1.33]}, "same": {}, "core": True, "cc": False}
        tabs6[lm] = M.fake_table(E1=e1, B={"c1": 0.30}, lam=0.95, cat="Li", name=lm)
    V = M.verdicts(sp6, tabs6, z_ok)
    na_pairs = {k: v for k, v in V["짝"].items() if k.startswith("na_")}
    for metric in ("전자를_받는_전위", "끊기는_장벽", "점수"):
        counts = {}
        winners = []
        for pk, pv in na_pairs.items():
            st = pv[metric]["판정"]
            key = "결정" if st in ("앞이 높다", "뒤가 높다", "앞이 낮다", "뒤가 낮다") else st
            counts[key] = counts.get(key, 0) + 1
            if key == "결정":
                winners.append(f"{pk}:{st}")
        print(f"    {metric:10s}: {counts}  winners({len(winners)})={winners[:4]}{'...' if len(winners)>4 else ''}")
    # Print FEC vs EC details specifically
    fe = na_pairs["na_fec ↔ na_ec"]
    print(f"    [Detail FEC↔EC] E1={fe['전자를_받는_전위']} | B={fe['끊기는_장벽']} | Score={fe['점수']}")

# Check exact threshold for 'not reached' (k0 = 1.0 s^-1 and 0.01 s^-1)
print("\nExact barrier threshold B_max for 'not reached' (onset() is None):")
for n_bonds in (1, 2, 4, 5):
    b_max_1  = KT * math.log(n_bonds * KTH / 1.0)
    b_max_01 = KT * math.log(n_bonds * KTH / 0.01)
    print(f"  {n_bonds} equal bonds: k0=1.0 s^-1 -> B_max = {b_max_1:.4f} eV ({b_max_1*23.0605:.2f} kcal/mol) | k0=0.01 -> {b_max_01:.4f} eV ({b_max_01*23.0605:.2f} kcal/mol)")

# Check Debnath 2023 G2 risk: wB97X-V barrier error +3.74 kcal/mol = +0.1622 eV!
print(f"\nDebnath 2023 card quote: wB97X-V MAE/max = 1.88 / +3.74 kcal/mol = {1.88/23.0605:.3f} / {3.74/23.0605:+.3f} eV!")
print(f"M06-2X-D3 card quote:    M06-2X-D3 MAE/err = 1.48 / -0.63 kcal/mol = {1.48/23.0605:.3f} / {-0.63/23.0605:+.3f} eV!")
print("G2 threshold = 0.10 eV (2.31 kcal/mol) across ALL 6 pairs (3 mols x {b, t}) for BOTH functionals simultaneously.")
print("If EITHER wB97X-V OR M06-2X misses ANY ONE of the 6 gas-phase pairs by > 0.10 eV -> ALL 15 Na pairs + Li pair go to HOLD!")

# Check minimum raw ΔE1 needed for EC-vs-FEC style pair (both fast-cleaving, equal λ_in) to clear 48-combo score test
print("\nMinimum raw ΔE1 needed for Score verdict (same lam_in, both B=0.15 eV, identical across f & eps):")
for li in (0.7, 0.9, 1.0, 1.1, 1.3):
    u05 = M.onset(0.0, li + 0.5, [0.15], 1.0)
    u10 = M.onset(0.0, li + 1.0, [0.15], 1.0)
    u05_01 = M.onset(0.0, li + 0.5, [0.15], 0.01)
    u10_01 = M.onset(0.0, li + 1.0, [0.15], 0.01)
    req = max(0.15, u05 - u10, u05_01 - u10_01)
    print(f"  lam_in={li:.1f} eV: penalty(k0=1)={u05-u10:.4f} V, penalty(k0=0.01)={u05_01-u10_01:.4f} V -> min raw ΔE1 > {req:.4f} V (even with ZERO functional/eps noise!)")

print("\n" + "=" * 80)
print("PART 4: Q9 MONTE CARLO — PROBABILITY OF ALL-ON-HOLD ACROSS REALISTIC UNCERTAINTIES")
print("=" * 80)
import numpy as np
rng = np.random.default_rng(20261231)
N_MC = 20000

# Model global gate pass probabilities under literature-grounded priors:
# 1. G0 (4 molecules, tolerance 0.08 V each):
#    Card states: solvent-opt vs gas-opt + unscaled quasi-RRHO vs Zhang 2022 standard RRHO -> systematic+random error sigma ~ 0.04–0.06 V per mol (with common shift ~ 0.03 V from quasi-RRHO/Eabs)
# 2. G2 (2 functionals x 6 pairs = 12 checks, tolerance 0.10 V each, BOTH functionals must pass ALL 6 pairs!):
#    From Debnath 2023 (card): M06-2X-D3 MAE 0.064 eV (sigma ~ 0.07 eV on state diff, pairwise diff ~ 0.05-0.07 eV),
#    wB97X-V MAE 0.082 eV, max barrier err +0.162 eV (pairwise barrier diff between cyclic EC/FEC and acyclic EMC: sigma ~ 0.06-0.09 eV!).
#    Note: 3 molecules -> 3 pairwise diffs x 2 states (b, t) = 6 checks per functional (not independent: e_ec - e_fec, e_ec - e_emc, e_fec - e_emc!).
#    Even better: draw per-molecule-state errors e_{f, m, k} ~ N(0, sigma_f) (which captures exact correlation of pairwise diffs!)!
for label, sig_g0_com, sig_g0_ind, sig_v_b, sig_v_t, sig_m_b, sig_m_t in [
    ("Optimistic (low DFT/thermo error)",     0.02, 0.03, 0.035, 0.050, 0.035, 0.045),
    ("Moderate (card / Debnath 2023 priors)", 0.03, 0.04, 0.045, 0.075, 0.045, 0.060),
    ("Conservative (cyclic-vs-acyclic G2)",   0.04, 0.05, 0.055, 0.095, 0.055, 0.075),
]:
    # G0: 4 molecules
    g0_err = rng.normal(0, sig_g0_com, (N_MC, 1)) + rng.normal(0, sig_g0_ind, (N_MC, 4))
    g0_pass = np.all(np.abs(g0_err) <= 0.08, axis=1)
    # G2: 3 molecules x 2 states, 2 functionals; pairwise diff max <= 0.10
    def g2_ok(sb, st):
        eb = rng.normal(0, sb, (N_MC, 3))
        et = rng.normal(0, st, (N_MC, 3))
        pb = np.max(eb, axis=1) - np.min(eb, axis=1)   # max |e_i - e_j| across all 3 pairs!
        pt = np.max(et, axis=1) - np.min(et, axis=1)
        return (pb <= 0.10) & (pt <= 0.10)
    g2_v = g2_ok(sig_v_b, sig_v_t)
    g2_m = g2_ok(sig_m_b, sig_m_t)
    g2_both = g2_v & g2_m
    g2_either = g2_v | g2_m
    all_pass = g0_pass & g2_both
    print(f"  [{label}]")
    print(f"    P(G0 pass)={g0_pass.mean():.3f} | P(G2_v pass)={g2_v.mean():.3f} | P(G2_m pass)={g2_m.mean():.3f} | P(G2 BOTH pass)={g2_both.mean():.3f} (vs >=1 pass={g2_either.mean():.3f})")
    print(f"    ==> P(ALL 15 Na pairs HELD by G0 or G2 alone) = {(1 - all_pass.mean()):.3f}  (survival P = {all_pass.mean():.3f})")
