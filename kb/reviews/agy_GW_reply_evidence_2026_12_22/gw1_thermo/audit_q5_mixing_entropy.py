#!/usr/bin/env python3
"""GW-1 Audit Script 2: Q5 Two Columns (0 K vs 823 K Ideal Mixing Entropy)."""
import json
import math
from math import log
from pathlib import Path

ROOT = Path("/tmp/gw_review_cd0a03148")
OUT = Path("/tmp/gw_probe_1/q5_audit.json")

K_B, T = 8.617333e-5, 823.0
KT = K_B * T
N_LI, N_P, N_EMPTY = 24, 4, 28
N_LI_TOT = N_LI + N_EMPTY  # 52

def s_stirling(n, *parts):
    assert sum(parts) == n and min(parts) >= 0
    return n * log(n) - sum(p * log(p) for p in parts if p > 0)

def s_exact_comb(n, *parts):
    assert sum(parts) == n and min(parts) >= 0
    return math.lgamma(n + 1) - sum(math.lgamma(p + 1) for p in parts)

classes = [("Li", q) for q in (1, 2, 3, 4)] + [("P", q) for q in (3, 4, 5, 6, 7)]
card = json.loads((ROOT / "db/properties/space_htcs_estimand_2026_12_22.json").read_text())
card_ts = card["machine (도구가 읽는 칸)"]["TS_eV_per_M"]

print(f"k_B * T(823 K) = {KT:.6f} eV\n")
print(f"{'Cls':4s} {'Card':6s} {'Stir':7s} {'Exact':7s} {'St/Ex':6s} | {'52Li_St':8s} {'52Li_Ex':8s} {'Card-52':9s} | {'Bound':7s} | {'x=.125':7s} {'x=.05':7s}")
rows = {}
s_host_52_st = s_stirling(N_LI_TOT, N_LI, N_EMPTY)
s_host_52_ex = s_exact_comb(N_LI_TOT, N_LI, N_EMPTY)

for site, q in classes:
    key = f"{site}{q}"
    if site == "Li":
        k_st = s_stirling(N_LI, 1, q - 1, N_LI - q)
        k_ex = s_exact_comb(N_LI, 1, q - 1, N_LI - q)
        k_52_st = s_stirling(N_LI_TOT, 1, N_LI - q, N_EMPTY + q - 1) - s_host_52_st
        k_52_ex = s_exact_comb(N_LI_TOT, 1, N_LI - q, N_EMPTY + q - 1) - s_host_52_ex
        k_bound_ex = log(N_LI)
        k_x125 = s_stirling(48, 1, q - 1, 48 - q)
        k_x005 = s_stirling(120, 1, q - 1, 120 - q)
    else:
        add = 5 - q
        k_st = s_stirling(N_P, 1, N_P - 1)
        k_ex = s_exact_comb(N_P, 1, N_P - 1)
        if add >= 0:
            k_st += s_stirling(N_EMPTY, add, N_EMPTY - add)
            k_ex += s_exact_comb(N_EMPTY, add, N_EMPTY - add)
            k_x125 = s_stirling(8, 1, 7) + s_stirling(56, add, 56 - add)
            k_x005 = s_stirling(20, 1, 19) + s_stirling(140, add, 140 - add)
        else:
            k_st += s_stirling(N_LI, -add, N_LI + add)
            k_ex += s_exact_comb(N_LI, -add, N_LI + add)
            k_x125 = s_stirling(8, 1, 7) + s_stirling(48, -add, 48 + add)
            k_x005 = s_stirling(20, 1, 19) + s_stirling(120, -add, 120 + add)
        k_52_st = s_stirling(N_P, 1, N_P - 1) + (s_stirling(N_LI_TOT, N_LI + add, N_EMPTY - add) - s_host_52_st)
        k_52_ex = s_exact_comb(N_P, 1, N_P - 1) + (s_exact_comb(N_LI_TOT, N_LI + add, N_EMPTY - add) - s_host_52_ex)
        k_bound_ex = log(N_P)

    ts_st, ts_ex = KT * k_st, KT * k_ex
    ts_52_st, ts_52_ex = KT * k_52_st, KT * k_52_ex
    ts_bd, ts_125, ts_005 = KT * k_bound_ex, KT * k_x125, KT * k_x005
    assert round(ts_st, 2) == card_ts[key]
    rows[key] = {
        "card_rounded": card_ts[key], "stirling_eV": round(ts_st, 5), "exact_comb_eV": round(ts_ex, 5),
        "stirling_over_exact_pct": round(100*(ts_st/ts_ex - 1), 1),
        "disordered52_stirling_eV": round(ts_52_st, 5), "disordered52_exact_eV": round(ts_52_ex, 5),
        "phantom_entropy_eV": round(ts_st - ts_52_st, 5), "bound_cluster_exact_eV": round(ts_bd, 5),
        "card_stirling_x0125_eV": round(ts_125, 5), "card_stirling_x005_eV": round(ts_005, 5),
    }
    print(f"{key:4s} {card_ts[key]:6.2f} {ts_st:7.4f} {ts_ex:7.4f} {ts_st/ts_ex:6.3f} | {ts_52_st:8.4f} {ts_52_ex:8.4f} {ts_st-ts_52_st:+9.4f} | {ts_bd:7.4f} | {ts_125:7.4f} {ts_005:7.4f}")

print("\n=== PAIRWISE BIAS OF 823 K COLUMN (Delta(TS) = TS(poor) - TS(good); >0 biases AGAINST good!) ===")
pairs_check = [
    ("G4(c) Ag1(Li1) vs Zn2(Li2)", "Li1", "Li2"),
    ("G4(c) Ag1(Li1) vs Y3/Ga3(Li3)", "Li1", "Li3"),
    ("G4(c) Ag1(Li1) vs Y3/Ga3(P3)", "Li1", "P3"),
    ("G4(b) Al3(P3)  vs Y3/La3/Nd3(Li3)", "P3", "Li3"),
    ("G4(a) Si4(P4)  vs Y3/La3/Nd3(Li3)", "P4", "Li3"),
    ("G4(a) Si4(P4)  vs Zn2(Li2)", "P4", "Li2"),
    ("G4(a) Mg2(Li2) vs Y3/In3/Ga3(Li3)", "Li2", "Li3"),
    ("Site flip Si4(P4 vs Li4)", "P4", "Li4"),
    ("Site flip q=3 (P3 vs Li3)", "P3", "Li3"),
    ("Max spread P5 vs Li4", "P5", "Li4"),
]
bias_report = {}
for label, good_k, poor_k in pairs_check:
    d_card = rows[poor_k]["stirling_eV"] - rows[good_k]["stirling_eV"]
    d_ex = rows[poor_k]["exact_comb_eV"] - rows[good_k]["exact_comb_eV"]
    d_52 = rows[poor_k]["disordered52_stirling_eV"] - rows[good_k]["disordered52_stirling_eV"]
    d_52ex = rows[poor_k]["disordered52_exact_eV"] - rows[good_k]["disordered52_exact_eV"]
    bias_report[label] = {
        "card_stirling_bias_eV": round(d_card, 4), "exact_comb_bias_eV": round(d_ex, 4),
        "disordered52_stirling_bias_eV": round(d_52, 4), "disordered52_exact_bias_eV": round(d_52ex, 4),
    }
    print(f"  {label:35s}: card={d_card:+.4f} eV | exact={d_ex:+.4f} | 52-site(St)={d_52:+.4f} | 52-site(Ex)={d_52ex:+.4f}")

print("\n=== BONUS: 48-site F-43m half-filled Li sublattice (24 Li + 24 vac = 48) ===")
s48_h = s_stirling(48, 24, 24)
ts48 = {}
for site, q in classes:
    if site == "Li":
        d48 = KT * (s_stirling(48, 1, 24 - q, 24 + q - 1) - s48_h)
    else:
        add = 5 - q
        d48 = KT * (s_stirling(4, 1, 3) + s_stirling(48, 24 + add, 24 - add) - s48_h)
    ts48[f"{site}{q}"] = round(d48, 5)
    print(f"  {site}{q}: T*dS(48-site) = {d48:+.4f} eV (vs card {rows[f'{site}{q}']['stirling_eV']:.4f} eV)")

OUT.write_text(json.dumps({"rows": rows, "pairwise_biases": bias_report, "ts_48site_stirling": ts48}, indent=2, ensure_ascii=False))
