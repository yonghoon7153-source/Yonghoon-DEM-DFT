#!/usr/bin/env python3
"""GW-1 Audit Script 1: Q1 Thermodynamics, Stoichiometry, Cl-Starvation, Host Geometry & Multi-Valence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from ase.io import read

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/q1_audit.json")

designs_doc = json.loads((ROOT / "db/properties/space_htcs_designs.json").read_text())
card = json.loads((ROOT / "db/properties/space_htcs_estimand_2026_12_22.json").read_text())
cr1014 = json.loads((ROOT / "db/raw/cascade_dissolution_2026_10_14/result/combine_report.json").read_text())

e_h2_atom = cr1014["hosts_eV_per_atom"]["H2_comp1_k444"]
e_h2_cell = 52 * e_h2_atom
e_li3ps4 = cr1014["phases"]["Li3PS4"]["E_fu"]
e_li2s = cr1014["phases"]["Li2S"]["E_fu"]
e_licl = cr1014["phases"]["LiCl"]["E_fu"]
e_lp_host_fu = e_li3ps4 + e_li2s + e_licl
e_lp_host_cell = 4 * e_lp_host_fu
delta_h_cell = e_h2_cell - e_lp_host_cell
delta_h_fu = delta_h_cell / 4.0
delta_h_atom = delta_h_cell / 52.0

print("=== 1. HOST METASTABILITY (UMA 10-14) ===")
print(f"E(H2 52-atom)    = {e_h2_cell:.6f} eV ({e_h2_atom:.6f} eV/atom)")
print(f"E_LP(host 4 f.u.)= {e_lp_host_cell:.6f} eV ({e_lp_host_cell/52:.6f} eV/atom)")
print(f"delta_H(cell)    = +{delta_h_cell:.6f} eV/cell (+{delta_h_fu:.6f} eV/f.u., +{delta_h_atom:.6f} eV/atom)")

classes = [("Li", q) for q in (1, 2, 3, 4)] + [("P", q) for q in (3, 4, 5, 6, 7)]
stoich_report = {}
print("\n=== 2. EXACT STOICHIOMETRY, alpha_max(Li6PS5Cl), AND Cl-STARVATION (N_fu=4 vs N_fu=8) ===")
print(f"{'Class':5s} {'N_at':4s} | {'M2Sq LP (Li3PS4,Li2S,LiCl)':28s} | {'a_max(S)':8s} {'4-a(S)':6s} | {'a_max(MClq)':11s} {'Cl_wall_MCl6(N=4)':17s}")
for site, q in classes:
    row = {}
    for Nfu in (4, 8):
        if site == "Li":
            comp = {"Li": 6*Nfu - q, "M": 1, "P": Nfu, "S": 5*Nfu, "Cl": Nfu}
        else:
            comp = {"Li": 6*Nfu + 5 - q, "M": 1, "P": Nfu - 1, "S": 5*Nfu, "Cl": Nfu}
        n_at = sum(comp.values())
        n_lps, n_licl = comp["P"], comp["Cl"]
        n_li2s = comp["S"] - 4*n_lps - q/2.0
        assert abs(3*n_lps + 2*n_li2s + n_licl - comp["Li"]) < 1e-12
        alpha_max_s = min(n_lps, n_li2s, n_licl)
        if q <= comp["Cl"]:
            n_licl_c = comp["Cl"] - q
            n_li2s_c = comp["S"] - 4*n_lps
            assert abs(3*n_lps + 2*n_li2s_c + n_licl_c - comp["Li"]) < 1e-12
            alpha_max_cl = min(n_lps, n_li2s_c, n_licl_c)
            cl_feasible = True
        else:
            alpha_max_cl, cl_feasible = None, False
        mcl6_max_alpha = min(1.0, comp["Cl"] / 6.0)
        extra = {}
        if q == 3:
            n_li2s_lms2 = comp["S"] - 4*n_lps - 2
            assert 3*n_lps + 2*n_li2s_lms2 + n_licl + 1 == comp["Li"]
            extra["LiMS2_alpha_max"] = min(n_lps, n_li2s_lms2, n_licl)
            extra["LiMS2_host_loss"] = Nfu - extra["LiMS2_alpha_max"]
        if q == 4:
            n_li2s_l4ms4 = comp["S"] - 4*n_lps - 4
            assert 3*n_lps + 2*n_li2s_l4ms4 + n_licl + 4 == comp["Li"]
            extra["Li4MS4_alpha_max"] = min(n_lps, n_li2s_l4ms4, n_licl)
            extra["Li4MS4_feasible"] = (n_li2s_l4ms4 >= 0)
            n_li2s_l2ms3 = comp["S"] - 4*n_lps - 3
            assert 3*n_lps + 2*n_li2s_l2ms3 + n_licl + 2 == comp["Li"]
            extra["Li2MS3_alpha_max"] = min(n_lps, n_li2s_l2ms3, n_licl)
        if q == 5:
            n_li2s_l3ms4 = comp["S"] - 4*n_lps - 4
            assert 3*n_lps + 2*n_li2s_l3ms4 + n_licl + 3 == comp["Li"]
            extra["Li3MS4_alpha_max"] = min(n_lps, n_li2s_l3ms4, n_licl)
        row[f"Nfu{Nfu}"] = {
            "n_atoms": n_at, "comp": comp,
            "M2Sq_LP": {"Li3PS4": n_lps, "Li2S": n_li2s, "LiCl": n_licl, "M2Sq": 0.5},
            "alpha_max_M2Sq": alpha_max_s, "host_loss_M2Sq": Nfu - alpha_max_s,
            "MClq_feasible": cl_feasible, "alpha_max_MClq": alpha_max_cl,
            "host_loss_MClq": (Nfu - alpha_max_cl) if cl_feasible else None,
            "Li6mq_MCl6_max_frac": mcl6_max_alpha, **extra,
        }
    stoich_report[f"{site}{q}"] = row
    r4 = row["Nfu4"]
    print(f"{site}{q:<4d} {r4['n_atoms']:4d} | ({r4['M2Sq_LP']['Li3PS4']:1d}, {r4['M2Sq_LP']['Li2S']:4.1f}, {r4['M2Sq_LP']['LiCl']:1d})                  | {r4['alpha_max_M2Sq']:8.1f} {r4['host_loss_M2Sq']:6.1f} | {str(r4['alpha_max_MClq']):11s} {r4['Li6mq_MCl6_max_frac']:.3f} (N=8: {row['Nfu8']['Li6mq_MCl6_max_frac']:.3f})")

print("\n=== 3. UMA 10-14 CHLORIDE vs SULFIDE EXCHANGE (dE = E(MClq) + (q/2)E(Li2S) - s_coef*E(M2Sq) - q*E(LiCl)) ===")
ph = cr1014["phases"]
pairs_cl_s = [
    ("Mg", 2, "MgCl2", "MgS", 1.0), ("Ca", 2, "CaCl2", "CaS", 1.0),
    ("Al", 3, "AlCl3", "Al2S3", 0.5), ("La", 3, "LaCl3", "La2S3", 0.5),
    ("Y",  3, "YCl3",  "Y2S3",  0.5), ("In", 3, "InCl3", "In2S3", 0.5),
    ("Ga", 3, "GaCl3", "Ga2S3", 0.5), ("Zn", 2, "ZnCl2", "ZnS",   1.0),
    ("Ba", 2, "BaCl2", "BaS",   1.0), ("Sr", 2, "SrCl2", "SrS",   1.0),
    ("Na", 1, "NaCl",  "Na2S",  0.5), ("Ag", 1, "AgCl",  "Ag2S",  0.5),
    ("Cu", 1, "CuCl",  "Cu2S",  0.5), ("Sn", 4, "SnCl4", "SnS2",  1.0),
    ("Ge", 4, "GeCl4", "GeS2",  1.0), ("Zr", 4, "ZrCl4", "ZrS2",  1.0),
    ("Hf", 4, "HfCl4", "HfS2",  1.0),
]
cl_vs_s = {}
for m, q, fcl, fs, s_coef in pairs_cl_s:
    if fcl in ph and fs in ph and ph[fcl].get("E_fu") is not None and ph[fs].get("E_fu") is not None:
        de = ph[fcl]["E_fu"] + (q/2.0)*e_li2s - s_coef*ph[fs]["E_fu"] - q*e_licl
        cl_vs_s[m] = {"q": q, "fcl": fcl, "fs": fs, "dE_Cl_minus_S_eV_per_M": round(de, 4)}
        print(f"  {m}{q} ({fcl} vs {fs}): dE = {de:+.4f} eV/M  -> {'CHLORIDE wins' if de < 0 else 'SULFIDE wins'}")

print("\n=== 4. HOST comp1_V0_k444.cif EXACT S/Cl ORDERING & SITE ENVIRONMENTS ===")
a = read(str(ROOT / "db/structures/comp1_V0_k444.cif"))
sy = np.array(a.get_chemical_symbols())
fr = a.get_scaled_positions() % 1.0
D = a.get_all_distances(mic=True)

p_idx, s_idx, cl_idx, li_idx = (np.where(sy == e)[0] for e in ("P", "S", "Cl", "Li"))
ps4_s = [i for i in s_idx if D[i, p_idx].min() < 2.5]
free_s = [i for i in s_idx if D[i, p_idx].min() >= 2.5]
print(f"Counts: P={len(p_idx)}, PS4-S={len(ps4_s)}, free-S={len(free_s)}, Cl={len(cl_idx)}, Li={len(li_idx)}")
print("P fractional coords:", np.round(fr[p_idx], 4).tolist())
print("free-S fractional coords:", np.round(fr[free_s], 4).tolist())
print("Cl fractional coords:", np.round(fr[cl_idx], 4).tolist())
print("P -> free-S dists (<5.5A):", sorted({round(float(x), 3) for x in D[np.ix_(p_idx, free_s)].ravel() if x < 5.5}))
print("P -> Cl     dists (<5.5A):", sorted({round(float(x), 3) for x in D[np.ix_(p_idx, cl_idx)].ravel() if x < 5.5}))
print("min d(free-S, Cl):", round(float(D[np.ix_(free_s, cl_idx)].min()), 4), "min d(PS4-S, Cl):", round(float(D[np.ix_(ps4_s, cl_idx)].min()), 4))
print("free-S nearest 8 Li dists:", sorted(round(float(x), 3) for x in D[free_s[0], li_idx])[:8])
print("Cl     nearest 8 Li dists:", sorted(round(float(x), 3) for x in D[cl_idx[0], li_idx])[:8])

li_envs = Counter()
li_env_details = {}
for i in li_idx:
    d_ps = sorted(round(float(D[i, j]), 3) for j in ps4_s if D[i, j] < 3.1)
    d_fs = sorted(round(float(D[i, j]), 3) for j in free_s if D[i, j] < 3.1)
    d_cl = sorted(round(float(D[i, j]), 3) for j in cl_idx if D[i, j] < 3.1)
    sig = (len(d_ps), len(d_fs), len(d_cl), round(min(d_cl) if d_cl else 9.9, 2), round(min(d_fs) if d_fs else 9.9, 2))
    li_envs[sig] += 1
    li_env_details.setdefault(str(sig), {"PS4_S": d_ps, "free_S": d_fs, "Cl": d_cl})
print("Li coordination signatures (<3.1 A) (n_PS4S, n_freeS, n_Cl, min_Cl, min_freeS):")
for k, cnt in li_envs.items():
    print(f"  count={cnt:2d}: {k} -> {li_env_details[str(k)]}")

controls_info = card["2-3_대조_라벨 (실험 · 결과 전 봉인)"]["라벨"]
mc_controls = {c["id"]: c["class"] for c in card["machine (도구가 읽는 칸)"]["controls"]}
judge_controls = [c for c in controls_info if mc_controls[c["id"]] != "기록만"]
print(f"\n=== 5. EXPERIMENTAL CONTROLS ({len(judge_controls)} judgement controls) ===")
codoped_O_F = non_lpscl_host = 0
for c in judge_controls:
    txt = c["호스트 · 같이 넣은 것"]
    has_of = any(w in txt for w in ("O 둘", "O 같이", "F 같이", "Y₂O₃"))
    non_std = any(w in txt for w in ("Cl 많은", "Br 호스트", "Cl · Br", "I 를 섞은", "Li₇₋₂"))
    codoped_O_F += int(has_of)
    non_lpscl_host += int(non_std)
    print(f"  {c['id']:4s} ({c['등급']:7s}) O/F={str(has_of):5s} nonStdHost={str(non_std):5s} | {txt}")
print(f"Summary: {codoped_O_F}/{len(judge_controls)} co-doped with O/F; {non_lpscl_host}/{len(judge_controls)} non-Li6PS5Cl host")

by_m = defaultdict(list)
for d in designs_doc["designs"]:
    by_m[d["M"]].append(d)
mv = {m: [{"id": x["id"], "q": x["q"], "shortlist_ok": x["shortlist_ok"], "sites": [c["site"] for c in x["cells"]], "flags": x["flags"]}
          for x in xs] for m, xs in sorted(by_m.items()) if len(xs) > 1}
both_ok = [m for m, xs in mv.items() if sum(x["shortlist_ok"] for x in xs) >= 2]
print(f"\n=== 6. MULTI-VALENCE ELEMENTS ({len(mv)} elements; {len(both_ok)} with >=2 shortlist_ok) ===")
print("Both shortlist_ok:", both_ok)

OUT.write_text(json.dumps({
    "host_metastability_uma": {
        "E_H2_cell_eV": e_h2_cell, "E_LP_host_cell_eV": e_lp_host_cell,
        "delta_H_cell_eV": delta_h_cell, "delta_H_fu_eV": delta_h_fu, "delta_H_atom_eV": delta_h_atom,
    },
    "stoichiometry_by_class": stoich_report,
    "uma_1014_cl_vs_s_exchange": cl_vs_s,
    "host_cif_li_envs": {str(k): v for k, v in li_envs.items()},
    "multi_valence": mv,
    "multi_valence_both_shortlist_ok": both_ok,
}, indent=2, ensure_ascii=False))
