#!/usr/bin/env python3
"""Q2 Physics Audit: Card E_eff vs Kroger-Vink, Mass-Action, Solubility-Coupled,
and High-Doping/Trap-Overlap Keys on Existing Stage-1 Data (kgy_END_0).
"""
from __future__ import annotations

import gzip
import json
import math
import os
from typing import Any

import numpy as np
from scipy.stats import kendalltau, spearmanr

REPO = os.environ.get("HC_REPO_DIR", ".")
STAGE1_DIR = os.path.join(REPO, "db/raw/li2s_cathode_doping_stage1_2026_12_28")
KGY_DIR = os.path.join(STAGE1_DIR, "kgy_END_0")
RANK_PATH = os.path.join(STAGE1_DIR, "read/rank.json")

KB_EV = 8.617333262e-5
TOP6 = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a", "Br_4a"]
# Antifluorite Li2S (a_uma = 5.70517 A)
A_UMA = 5.705170
V_FU = A_UMA**3 / 4.0      # 1 Li2S formula unit = 2 Li + 1 S
V_LI = A_UMA**3 / 8.0      # per Li (8c) site


def load_stage1_summary() -> tuple[dict[str, dict[str, Any]], dict[str, Any]]:
    rk = json.load(open(RANK_PATH, encoding="utf-8"))
    cfg_by_fam: dict[str, list[dict[str, Any]]] = {k: [] for k in TOP6}
    with gzip.open(os.path.join(KGY_DIR, "configs.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            fam = r["task"].split(":")[1]
            if fam in cfg_by_fam:
                cfg_by_fam[fam].append(r)

    cs_recs, rel_recs, path_recs = {}, {}, {}
    with gzip.open(os.path.join(KGY_DIR, "released.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            if r["kind"] == "cs":
                cs_recs[r["task"]] = r
            elif r["kind"] == "rel":
                rel_recs[r["task"]] = r
    with gzip.open(os.path.join(KGY_DIR, "paths.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            path_recs[r["task"]] = r

    # Extract E1_corr (3x3x3 from rank.json), plus 3x3x3 and 4x4x4 E2, E3_esc, E3_far, E_eff
    ranked_map = {f"{r['element']}_{r['state']}": r for r in rk["ranking"]["ranked"]}
    data: dict[str, dict[str, Any]] = {}
    for k in TOP6:
        r = ranked_map[k]
        rec: dict[str, Any] = {
            "key": k,
            "el": r["element"],
            "site": r["state"],
            "k_V": int(r["k_V"]),
            "rank_card": int(r["rank"]),
            "E1_corr_333": float(r["E1_corr"]["value"]),
            "orbit_cstar": r["orbit_cstar"],
        }
        # Recompute 3x3x3 and 4x4x4 E2, E3
        for n in (3, 4):
            if n == 3:
                oks = sorted([x for x in cfg_by_fam[k] if x["state"] == "ok"], key=lambda x: x["energy"]["value"])
                e0 = float(oks[0]["energy"]["value"])
            else:
                e0 = float(cs_recs[f"cs:{k}@4"]["energy"]["value"])
            rels = sorted([v for t, v in rel_recs.items() if t.startswith(f"rel:{k}@{n}:")], key=lambda x: (x["energy"]["value"], x["w"]))
            e2 = e0 - float(rels[0]["energy"]["value"])
            escs = [v for t, v in path_recs.items() if t.startswith(f"neb:{k}@{n}:escape:")]
            fars = [v for t, v in path_recs.items() if t.startswith(f"neb:{k}@{n}:far:")]
            e3_esc = min(float(v["profile"]["escape"]["value"]) for v in escs) if escs else None
            e3_far = float(fars[0]["profile"]["KRA"]["value"])
            trap = -e2 + e3_far
            e_eff = max(e3_esc, trap) if e3_esc is not None else trap
            rec[f"E2_{n}"] = e2
            rec[f"E3_esc_{n}"] = e3_esc
            rec[f"E3_far_{n}"] = e3_far
            rec[f"E_eff_{n}"] = e_eff
        data[k] = rec
    return data, rk


def solve_kv_free_vacancy(x_li: float, e2_ev: float, t_k: float, z_eff: float, kv: int = 1) -> float:
    """Exact mass-action solution for free vacancy fraction f_V = [V'_Li] per Li site.

    For k_V = 1: (M• V')^x <-> M• + V'
      [M•][V'] / [(MV)^x] = (1/z_eff) * exp(E2 / kT) = K
      With [M•] = [V'] = f_V and [(MV)^x] = x_li - f_V:
      f_V^2 + K * f_V - K * x_li = 0
    For k_V = 2 (first vacancy dissociation, assuming E_b2 >> E_b1 so 2nd V remains bound):
      (M•• 2V')^x <-> (M•• V')• + V'
      [(MV)•][V'] / [(M2V)^x] = (g_1 / g_2) * exp(E2 / kT) = K_1
      With [(MV)•] = [V'] = f_V and [(M2V)^x] = x_li - f_V:
      same quadratic f_V^2 + K_1 * f_V - K_1 * x_li = 0, where z_eff = g_2 / g_1.
    """
    k_eq = (1.0 / z_eff) * math.exp(e2_ev / (KB_EV * t_k))
    # Numerically stable quadratic root: 2*K*x / (K + sqrt(K^2 + 4*K*x))
    disc = math.sqrt(k_eq * k_eq + 4.0 * k_eq * x_li)
    return (2.0 * k_eq * x_li) / (k_eq + disc)


def tie_groups_leader(vals: dict[str, float], tol: float = 0.05) -> list[list[str]]:
    order = sorted(vals.keys(), key=lambda el: (vals[el], el))
    groups: list[list[str]] = []
    for el in order:
        if groups and (vals[el] - vals[groups[-1][0]] < tol):
            groups[-1].append(el)
        else:
            groups.append([el])
    return groups


def main() -> None:
    print("=" * 78)
    print("Q2 PHYSICS AUDIT: E_eff vs KROGER-VINK, MASS-ACTION, SOLUBILITY & OVERLAP")
    print("=" * 78)
    data, _ = load_stage1_summary()

    # ------------------------------------------------------------------ 1. Decomposition of E_eff
    print("\n[1] DECOMPOSITION OF CARD E_eff (4x4x4): WHY E_eff REDUCES TO const + (-E2)")
    e3_fars = [data[k]["E3_far_4"] for k in TOP6]
    e2s = [-data[k]["E2_4"] for k in TOP6]
    print(f"  4x4x4 E3_far_KRA range across all 6 ranked dopants: [{min(e3_fars):.5f}, {max(e3_fars):.5f}] eV (spread = {(max(e3_fars)-min(e3_fars))*1000:.2f} meV!)")
    print(f"  4x4x4 (-E2)      range across all 6 ranked dopants: [{min(e2s):.5f}, {max(e2s):.5f}] eV (spread = {(max(e2s)-min(e2s))*1000:.2f} meV)")
    print(f"  Fraction of E_eff variance driven by (-E2) alone  : {np.var(e2s)/np.var([data[k]['E_eff_4'] for k in TOP6]):.4f}")
    print(f"  {'El':4s} {'kV':2s} {'E1_corr':>8s} {'-E2(4)':>8s} {'E3_esc(4)':>10s} {'E3_far(4)':>10s} {'E_eff(4)':>9s} {'KV(-0.5E2+far)':>15s} {'max(esc,KV)':>12s}")
    for k in sorted(TOP6, key=lambda x: data[x]["E_eff_4"]):
        d = data[k]
        kv_act = -0.5 * d["E2_4"] + d["E3_far_4"]
        kv_max = max(d["E3_esc_4"], kv_act) if d["E3_esc_4"] is not None else kv_act
        esc_s = f"{d['E3_esc_4']:10.5f}" if d["E3_esc_4"] is not None else "    absent"
        print(
            f"  {d['el']:4s} {d['k_V']:2d} {d['E1_corr_333']:8.4f} {-d['E2_4']:8.5f} {esc_s} "
            f"{d['E3_far_4']:10.5f} {d['E_eff_4']:9.5f} {kv_act:15.5f} {kv_max:12.5f}"
        )

    # ------------------------------------------------------------------ 2. Kroger-Vink 0.5 factor & tie collapse
    print("\n[2] KROGER-VINK DILUTE ACTIVATION ENERGY E_act_KV = -0.5*E2 + E3_far")
    for n in (4, 3):
        kv_map = {data[k]["el"]: -0.5 * data[k][f"E2_{n}"] + data[k][f"E3_far_{n}"] for k in TOP6}
        ee_map = {data[k]["el"]: data[k][f"E_eff_{n}"] for k in TOP6}
        s_kv = sorted(kv_map.items(), key=lambda x: x[1])
        print(f"\n  --- Cell {n}x{n}x{n} ---")
        print("  E_act_KV raw order:", " < ".join(f"{el}({v:.5f})" for el, v in s_kv))
        print(f"  Total spread (max - min): E_eff = {max(ee_map.values())-min(ee_map.values()):.5f} eV -> E_act_KV = {max(kv_map.values())-min(kv_map.values()):.5f} eV")
        sp_nonzn = kv_map['Cl'] - kv_map['Mg']
        flag_s = " (< 0.05 eV tie threshold!)" if sp_nonzn < 0.05 else " (> 0.05 eV)"
        print(f"  Spread among non-Zn 5 (Mg..Cl): E_eff = {ee_map['Cl']-ee_map['Mg']:.5f} eV -> E_act_KV = {sp_nonzn:.5f} eV{flag_s}")
        print(f"  Gap Mg - Zn: E_eff = {ee_map['Mg']-ee_map['Zn']:+.5f} eV -> E_act_KV = {kv_map['Mg']-kv_map['Zn']:+.5f} eV")
        g_kv = tie_groups_leader(kv_map, 0.05)
        print(f"  Leader tie-groups (tol=0.05 eV) under E_act_KV: {g_kv}")
        # Tie-broken order under card's exact rule (-kV, E1_corr)
        by_el = {data[k]["el"]: data[k] for k in TOP6}
        ord_kv_tb = [el for g in g_kv for el in sorted(g, key=lambda e: (-by_el[e]["k_V"], by_el[e]["E1_corr_333"], e))]
        print(f"  Card tie-broken order under E_act_KV (tol=0.05): {ord_kv_tb}")
        # Check whether escape barrier ever exceeds E_act_KV
        esc_gt_kv = [data[k]["el"] for k in TOP6 if data[k][f"E3_esc_{n}"] is not None and data[k][f"E3_esc_{n}"] > kv_map[data[k]["el"]]]
        print(f"  Dopants where E3_escape_min > E_act_KV: {esc_gt_kv or 'none (still non-binding, margin shrinks to 0.06-0.14 eV)'}")

    # ------------------------------------------------------------------ 3. Exact mass-action mobility indices
    print("\n[3] ALTERNATIVE PHYSICALLY GROUNDED KEYS ON EXISTING 4x4x4 DATA")
    # Site coordination z for C* bound state (antifluorite Li2S):
    #   Zn_8c: C* is 2nd shell V27 (12 Li sites)
    #   Mg_8c: C* is 1st shell V28 (6 Li sites)
    #   Cl_4a, Br_4a: C* is 1st shell V00 (8 Li sites around 4a S-site; per Li site x_Li = x_S / 2, so z_eff = 8/2 = 4 per Li or use per-f.u. basis consistently!)
    # Let's work strictly per formula unit (f.u. = Li2S = 2 Li sites, 1 S site):
    #   x_fu = dopant concentration per Li2S f.u. (so x_fu = 0.02 means 2 mol% dopant in Li2S, i.e., 1% of Li sites or 2% of S sites)
    #   Let n_V = free vacancies per f.u. (concentration on Li sublattice = n_V / 2).
    #   Mass-action law per f.u.:
    #     (n_V / 2) * (n_M / N_sub) / (n_pair / N_pair_sites) = exp(E2 / kT)
    #     where N_sub = 2 (for 8c) or 1 (for 4a), and N_pair_sites = N_sub * z_1!
    #     Wait: N_sub cancels identically! (n_V / 2) * n_M / n_pair = (1 / z_1) * exp(E2 / kT)
    #     => n_V * n_M / n_pair = (2 / z_1) * exp(E2 / kT) = K_fu!
    #   CHECK THAT! For 8c (Mg: z_1=6): K_fu = (2/6)*exp(E2/kT) = (1/3)*exp(E2/kT)
    #               For 8c (Zn: z_1=12, 2nd shell): K_fu = (2/12)*exp(E2/kT) = (1/6)*exp(E2/kT)
    #               For 4a (Cl, Br: z_1=8): K_fu = (2/8)*exp(E2/kT) = (1/4)*exp(E2/kT)
    #               For Al, Ga (8c+2V, C*=V27.31 = one 1st-shell + one 2nd-shell adjacent):
    #                 dimer orientations g_dimer = 24 (6*4) per 8c site; monomer (M+1V in 1st shell) g_mono = 6 per 8c site => z_eff = g_dimer/g_mono = 4 => K_fu = (2/4)*exp(E2/kT) = 0.5*exp(E2/kT).
    #   We compute BOTH uniform z_eff=1 (pure energetic mass-action) AND geometric z_eff to confirm robustness!
    Z_GEOM = {"Zn": 12.0, "Mg": 6.0, "Cl": 8.0, "Br": 8.0, "Al": 4.0, "Ga": 4.0}
    by_el = {data[k]["el"]: data[k] for k in TOP6}
    els = ["Zn", "Al", "Ga", "Mg", "Cl", "Br"]

    def mobility_fixed_x(el: str, x_fu: float, t_k: float, use_geom_z: bool = True) -> tuple[float, float]:
        d = by_el[el]
        z_eff = Z_GEOM[el] / 2.0 if use_geom_z else 1.0  # K_fu = (1/z_eff)*exp(E2/kT)
        n_v = solve_kv_free_vacancy(x_fu, d["E2_4"], t_k, z_eff=z_eff, kv=d["k_V"])
        mob = n_v * math.exp(-d["E3_far_4"] / (KB_EV * t_k))
        return n_v, mob

    def mobility_solubility(el: str, t_op: float, t_synth: float, use_geom_z: bool = True) -> tuple[float, float, float]:
        d = by_el[el]
        # Equilibrium solubility of neutral complex x_eq = min(0.10, g_complex * exp(-E1_corr / kT_synth))
        # Using associated-cluster entropy (order unity prefactor) so we don't inflate k_V=2 arbitrarily; also check dissociated limit below
        x_eq = min(0.10, math.exp(-d["E1_corr_333"] / (KB_EV * t_synth)))
        z_eff = Z_GEOM[el] / 2.0 if use_geom_z else 1.0
        n_v = solve_kv_free_vacancy(x_eq, d["E2_4"], t_op, z_eff=z_eff, kv=d["k_V"])
        mob = n_v * math.exp(-d["E3_far_4"] / (KB_EV * t_op))
        return x_eq, n_v, mob

    # Compute keys
    keys_scores: dict[str, dict[str, float]] = {}  # lower is better (or -log10(M) so lower = better!)
    keys_scores["Card_E_eff_444_raw"] = {el: by_el[el]["E_eff_4"] for el in els}
    keys_scores["Card_E_eff_444_ranked"] = {el: float(by_el[el]["rank_card"]) for el in els}
    keys_scores["Card_E_eff_333_raw"] = {el: by_el[el]["E_eff_3"] for el in els}
    keys_scores["KV_E_act_444"] = {el: -0.5 * by_el[el]["E2_4"] + by_el[el]["E3_far_4"] for el in els}
    keys_scores["KV_E_act_333"] = {el: -0.5 * by_el[el]["E2_3"] + by_el[el]["E3_far_3"] for el in els}

    for t_op in (300.0, 333.0):
        # Fixed x = 0.02 (geom z & uniform z)
        m_g = {el: mobility_fixed_x(el, 0.02, t_op, True)[1] for el in els}
        m_u = {el: mobility_fixed_x(el, 0.02, t_op, False)[1] for el in els}
        keys_scores[f"M_fixed_x002_{int(t_op)}K_geomZ (-log10M)"] = {el: -math.log10(v) for el, v in m_g.items()}
        keys_scores[f"M_fixed_x002_{int(t_op)}K_unifZ (-log10M)"] = {el: -math.log10(v) for el, v in m_u.items()}

        # Solubility-weighted (T_synth = 773 K, 1000 K, 1500 K)
        for t_syn in (773.0, 1000.0, 1500.0):
            ms = {el: mobility_solubility(el, t_op, t_syn, True)[2] for el in els}
            keys_scores[f"M_sol_Ts{int(t_syn)}_Top{int(t_op)} (-log10M)"] = {el: -math.log10(v) for el, v in ms.items()}

    # High-doping / shell-overlap escape-barrier key (for Zn with no 1st-shell trap, use E3_far since already outside 1st shell!)
    keys_scores["HighX_E3_esc_444 (Zn=E3_far)"] = {
        el: (by_el[el]["E3_esc_4"] if by_el[el]["E3_esc_4"] is not None else by_el[el]["E3_far_4"]) for el in els
    }
    # High-x supply-weighted escape rate at 300 K: k_V * exp(-E3_esc/kT) (neg log10)
    keys_scores["HighX_kV_escRate_300K (-log10)"] = {
        el: -math.log10(by_el[el]["k_V"] * math.exp(-(by_el[el]["E3_esc_4"] if by_el[el]["E3_esc_4"] is not None else by_el[el]["E3_far_4"]) / (KB_EV * 300.0)))
        for el in els
    }

    print(f"\n  Detailed Fixed-x (x=0.02, T=300 K) & Solubility-Weighted (T_synth=773 K, T_op=300 K) Indices:")
    print(f"  {'El':4s} {'fV(x=.02)':>10s} {'M_fix(300K)':>12s} {'rel_Zn':>8s} | {'x_eq(773K)':>10s} {'fV_sol':>10s} {'M_sol(300K)':>12s} {'rel_Zn':>9s}")
    m_fix_zn = mobility_fixed_x("Zn", 0.02, 300.0, True)[1]
    m_sol_zn = mobility_solubility("Zn", 300.0, 773.0, True)[2]
    for el in ["Zn", "Mg", "Al", "Ga", "Br", "Cl"]:
        nv_f, mf = mobility_fixed_x(el, 0.02, 300.0, True)
        xeq, nv_s, ms = mobility_solubility(el, 300.0, 773.0, True)
        print(f"  {el:4s} {nv_f:10.3e} {mf:12.3e} {mf/m_fix_zn:8.4f} | {xeq:10.3e} {nv_s:10.3e} {ms:12.3e} {ms/m_sol_zn:9.5f}")

    # Rank comparison table & correlation against Card ranked order
    card_rank_vec = [by_el[el]["rank_card"] for el in els]
    print("\n  RANKING COMPARISON ACROSS ALL KEYS (1 = best .. 6 = worst; Kendall tau vs Card ranked):")
    print(f"  {'Key Name':40s} {'Order (1 -> 6)':32s} {'Top-5 drops':12s} {'tau':>6s} {'rho':>6s}")
    for kname, smap in keys_scores.items():
        ord_k = sorted(els, key=lambda e: (smap[e], e))
        rk_vec = [ord_k.index(e) + 1 for e in els]
        tau = kendalltau(card_rank_vec, rk_vec).statistic
        rho = spearmanr(card_rank_vec, rk_vec).statistic
        print(f"  {kname:40s} {' > '.join(ord_k):32s} {ord_k[5]:12s} {tau:+6.3f} {rho:+6.3f}")

    # ------------------------------------------------------------------ 4. Trap-overlap / percolation geometry in Li2S
    print("\n[4] ANTIFLUORITE Li2S TRAP-OVERLAP & HIGH-DOPING GEOMETRY (a_uma = 5.70517 A)")
    r1_8c = A_UMA / 2.0
    r2_8c = A_UMA / math.sqrt(2.0)
    r3_8c = A_UMA * math.sqrt(3.0) / 2.0
    r1_4a = A_UMA * math.sqrt(3.0) / 4.0
    r2_4a = A_UMA * math.sqrt(11.0) / 4.0
    print(f"  V_fu = {V_FU:.3f} A^3 (1 Li2S = 2 Li + 1 S), V_Li = {V_LI:.3f} A^3")
    print(f"  8c dopant Li-shells: r1 = {r1_8c:.3f} A (6 Li), r2 = {r2_8c:.3f} A (12 Li), r3 = {r3_8c:.3f} A (8 Li)")
    print(f"  4a dopant Li-shells: r1 = {r1_4a:.3f} A (8 Li), r2 = {r2_4a:.3f} A (24 Li)")
    print(f"  Shell-overlap thresholds (d_dop <= 2*r_shell):")
    print(f"    1st-shell overlap (8c, d <= {2*r1_8c:.2f} A): mean x_fu >= {V_FU/(2*r1_8c)**3*100:.2f}% | Poisson <r_NN> <= 2*r1 at x_fu >= {V_FU/((2*r1_8c/0.554)**3)*100:.2f}%")
    print(f"    2nd-shell overlap (8c, d <= {2*r2_8c:.2f} A): mean x_fu >= {V_FU/(2*r2_8c)**3*100:.2f}% | Poisson <r_NN> <= 2*r2 at x_fu >= {V_FU/((2*r2_8c/0.554)**3)*100:.2f}%")
    print(f"    2nd-shell overlap (4a, d <= {2*r2_4a:.2f} A): mean x_fu >= {V_FU/(2*r2_4a)**3*100:.2f}% | Poisson <r_NN> <= 2*r2 at x_fu >= {V_FU/((2*r2_4a/0.554)**3)*100:.2f}%")
    print(f"\n  {'x (per f.u.)':>12s} {'x_Li (8c)':>10s} {'d_dop(A)':>9s} {'<r_NN>(A)':>10s} {'f_Li_in_S1(8c)':>15s} {'f_Li_in_S1+2(8c)':>17s} {'f_Li_in_S1(4a)':>15s} {'f_Li_in_S1+2(4a)':>17s}")
    for x_fu in (0.005, 0.01, 0.02, 0.037, 0.05, 0.10, 0.15):
        x_li = x_fu / 2.0
        d_dop = (V_FU / x_fu) ** (1.0 / 3.0)
        r_nn = 0.554 * d_dop
        # Fraction of Li sites within 1st / 1st+2nd shell of >=1 dopant (random substitutional)
        f1_8c = 1.0 - (1.0 - x_li) ** 6
        f12_8c = 1.0 - (1.0 - x_li) ** 18
        f1_4a = 1.0 - (1.0 - x_fu) ** 4    # each Li has 4 nearest S (4a) neighbors
        f12_4a = 1.0 - (1.0 - x_fu) ** 16  # each Li has 4+12=16 S neighbors in 1st+2nd shell
        print(f"  {x_fu*100:11.2f}% {x_li*100:9.2f}% {d_dop:9.3f} {r_nn:10.3f} {f1_8c*100:14.1f}% {f12_8c*100:16.1f}% {f1_4a*100:14.1f}% {f12_4a*100:16.1f}%")

    # Note: 3x3x3 supercell has x_fu = 1/27 = 3.70%! And 4x4x4 has x_fu = 1/64 = 1.56%!
    print("\n  Cell-concentration note:")
    print(f"    3x3x3 cell (1 dopant / 27 f.u.): x_fu = {1/27*100:.2f}%, lattice L = {3*A_UMA/math.sqrt(2):.2f} A (min periodic dopant-dopant image = {3*A_UMA/math.sqrt(2):.2f} A)")
    print(f"    4x4x4 cell (1 dopant / 64 f.u.): x_fu = {1/64*100:.2f}%, lattice L = {4*A_UMA/math.sqrt(2):.2f} A (min periodic dopant-dopant image = {4*A_UMA/math.sqrt(2):.2f} A)")


if __name__ == "__main__":
    main()
