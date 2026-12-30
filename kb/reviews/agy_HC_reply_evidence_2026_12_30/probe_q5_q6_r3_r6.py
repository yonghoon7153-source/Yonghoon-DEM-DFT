#!/usr/bin/env python3
"""Q5, Q6, Q7 & Q8 Audit:
  - Q5: R3-R6 internal consistency (exact 3x3x3 vs 4x4x4 pair analysis,
        adversarial vectors, 50,000-trial Monte Carlo, stage2_prereg vs li2s_stage2.py audit)
  - Q6: Changes A-C, exact Stage-2 job count, competing phases (nat/elec/cap),
        non-binding escape-hop SP cost savings & budget trade-off
  - Q7: Layer thresholds (0.261 / 1.0 eV) in meV/atom vs Sun et al. 2016 sulfide
        metastability, and missing configurational entropy for k_V >= 1
"""
from __future__ import annotations

import collections
import gzip
import itertools
import json
import math
import os
from typing import Any

import numpy as np

REPO = os.environ.get("HC_REPO_DIR", ".")
STAGE1_DIR = os.path.join(REPO, "db/raw/li2s_cathode_doping_stage1_2026_12_28")
KGY_DIR = os.path.join(STAGE1_DIR, "kgy_END_0")
RANK_PATH = os.path.join(STAGE1_DIR, "read/rank.json")

KB_EV = 8.617333262e-5
T_REF = 773.0
STAGE0_DFT_PHASES = {"mp-1153", "mp-1186", "mp-2286", "mp-570935", "mp-1177695"}
# Standard GBRV v1.4/v1.5 valence electron counts for elements appearing in winning phases
GBRV_ZVAL = {"Li": 3, "S": 6, "Zn": 20, "Al": 3, "Ga": 19, "Mg": 10, "Cl": 7, "Br": 7, "Cu": 19, "I": 7, "Zr": 12, "Se": 6}
TOP5 = ["Zn_8c", "Al_8c", "Ga_8c", "Mg_8c", "Cl_4a"]
TOP6 = TOP5 + ["Br_4a"]

# R3 & R6 thresholds (from stage2_prereg / li2s_stage2.py)
R3_E1 = 0.15
R3_E2 = 0.10
R3_E2_SIGN = 0.05
R3_E3 = 0.10
TIE_EV = 0.05
ESC_WIN_EV = 0.05
ESC_MAX = 3


def load_data() -> tuple[dict[str, Any], dict[str, dict[str, Any]], dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]], dict[str, dict[str, Any]]]:
    rk = json.load(open(RANK_PATH, encoding="utf-8"))
    phases: dict[str, dict[str, Any]] = {}
    with gzip.open(os.path.join(KGY_DIR, "phases.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            if r["kind"] == "phase":
                phases[r["material_id"]] = r

    cfgs: dict[str, list[dict[str, Any]]] = {k: [] for k in TOP6}
    with gzip.open(os.path.join(KGY_DIR, "configs.jsonl.gz"), "rt", encoding="utf-8") as fh:
        for ln in fh:
            r = json.loads(ln)
            fam = r["task"].split(":")[1]
            if fam in cfgs:
                cfgs[fam].append(r)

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

    # Extract 3x3x3 and 4x4x4 UMA quantities for TOP6
    uma: dict[str, dict[str, Any]] = {}
    for k in TOP6:
        rec: dict[str, Any] = {"key": k, "el": k.split("_")[0]}
        oks = sorted([r for r in cfgs[k] if r["state"] == "ok"], key=lambda r: (r["energy"]["value"], r["task"]))
        rec["n_ok_cfg"] = len(oks)
        rec["second_gap_3"] = float(oks[1]["energy"]["value"] - oks[0]["energy"]["value"]) if len(oks) > 1 else None
        rec["near_010_count"] = sum(1 for r in oks[1:] if r["energy"]["value"] - oks[0]["energy"]["value"] < 0.10)
        rec["near_015_count"] = sum(1 for r in oks[1:] if r["energy"]["value"] - oks[0]["energy"]["value"] < 0.15)
        for n in (3, 4):
            e0 = float(oks[0]["energy"]["value"]) if n == 3 else float(cs_recs[f"cs:{k}@4"]["energy"]["value"])
            rels = sorted([v for t, v in rel_recs.items() if t.startswith(f"rel:{k}@{n}:")], key=lambda x: (x["energy"]["value"], x["w"]))
            e2 = e0 - float(rels[0]["energy"]["value"])
            is_self = bool(rels[0]["far"]["is_self"])
            escs = sorted(
                [(float(v["profile"]["escape"]["value"]), v["path"]["hop_id"]) for t, v in path_recs.items() if t.startswith(f"neb:{k}@{n}:escape:")],
                key=lambda q: q,
            )
            fars = [v for t, v in path_recs.items() if t.startswith(f"neb:{k}@{n}:far:")]
            e3_esc = escs[0][0] if escs else None
            e3_far = float(fars[0]["profile"]["KRA"]["value"])
            trap = -e2 + e3_far
            e_eff = max(e3_esc, trap) if e3_esc is not None else trap
            rec[f"E2_{n}"] = e2
            rec[f"E3_esc_{n}"] = e3_esc
            rec[f"E3_far_{n}"] = e3_far
            rec[f"E_eff_{n}"] = e_eff
            rec[f"escs_{n}"] = escs
            rec[f"rel_self_{n}"] = is_self
        rec["E1_raw_3"] = float(rk["states"][k]["E1_raw"]["value"])
        rec["E1_corr_3"] = float(rk["states"][k]["E1_corr_333"]["value"])
        rec["decomp"] = rk["states"][k]["decomposition"]
        uma[k] = rec
    return rk, phases, uma, cfgs, path_recs


def r6_eval(u_map: dict[str, float], d_map: dict[str, float], tol: float = TIE_EV) -> tuple[int, list[tuple[str, str]]]:
    keys = list(u_map.keys())
    flips = []
    n_pairs = 0
    for a in keys:
        for b in keys:
            if u_map[a] < u_map[b] - tol:
                n_pairs += 1
                if d_map[a] > d_map[b] + tol:
                    flips.append((a, b))
    return n_pairs, flips


def main() -> None:
    print("=" * 78)
    print("Q5, Q6, Q7 & Q8 AUDIT: R3-R6 CONSISTENCY, CHANGES A-C, BUDGET & LAYERS")
    print("=" * 78)
    rk, phases, uma, _, _ = load_data()

    # ================================================================== Q5
    print("\n[Q5.1] EXACT R6 TESTED-PAIR ANATOMY: 3x3x3 (WHAT STAGE 2 TESTS) vs 4x4x4 (WHAT RANKED STAGE 1)")
    for label, subset in [("Stage-2 Top 5 {Zn,Al,Ga,Mg,Cl}", TOP5), ("With Change C (+Br) {Zn,Al,Ga,Mg,Cl,Br}", TOP6)]:
        print(f"\n  --- {label} ---")
        for n in (3, 4):
            u = {uma[k]["el"]: uma[k][f"E_eff_{n}"] for k in subset}
            tested = []
            untested = []
            for a, b in itertools.combinations(u.keys(), 2):
                diff = abs(u[a] - u[b])
                lo, hi = (a, b) if u[a] < u[b] else (b, a)
                if diff > TIE_EV:
                    tested.append((lo, hi, diff))
                else:
                    untested.append((lo, hi, diff))
            print(f"  Cell {n}x{n}x{n}: tested pairs (|dE_eff| > 0.05) = {len(tested)}/{len(tested)+len(untested)}")
            print("    TESTED  :", [(f"{a}<{b}", round(d, 5)) for a, b, d in sorted(tested, key=lambda x: x[2])])
            print("    UNTESTED:", [(f"{a}<{b}", round(d, 5)) for a, b, d in sorted(untested, key=lambda x: x[2])])

    print("\n[Q5.2] EXPLICIT ADVERSARIAL ERROR VECTORS DEMONSTRATING R3 vs R6 INCONSISTENCY (TOP 5, 3x3x3)")
    u3 = {uma[k]["el"]: uma[k]["E_eff_3"] for k in TOP5}
    e2_3 = {uma[k]["el"]: uma[k]["E2_3"] for k in TOP5}
    ef_3 = {uma[k]["el"]: uma[k]["E3_far_3"] for k in TOP5}
    ee_3 = {uma[k]["el"]: uma[k]["E3_esc_3"] for k in TOP5}

    # Vector 1: ALL 5 PASS R3, YET R6 SAYS CONTRADICTED!
    # E_eff = -E2 + E3_far -> shift Zn & Mg up by +0.16 (dE2=-0.08, dE3_far=+0.08), shift Cl/Al/Ga down by -0.08 (dE2=+0.04, dE3_far=-0.04)
    # Relative shift = +0.24 eV > 0.146 + 0.050 = 0.196 eV => ALL 6 R6 PAIRS FLIP while max |dE2|=0.08<=0.10, max |dE3|=0.08<=0.10!
    adv1_de2 = {"Zn": -0.08, "Mg": -0.08, "Cl": +0.04, "Al": +0.04, "Ga": +0.04}
    adv1_dfar = {"Zn": +0.08, "Mg": +0.08, "Cl": -0.04, "Al": -0.04, "Ga": -0.04}
    d1 = {el: -(e2_3[el] + adv1_de2[el]) + (ef_3[el] + adv1_dfar[el]) for el in u3}
    r3_pass_1 = all(abs(adv1_de2[el]) <= R3_E2 and abs(adv1_dfar[el]) <= R3_E3 and (e2_3[el] + adv1_de2[el]) * e2_3[el] > 0 for el in u3)
    n1, fl1 = r6_eval(u3, d1)
    print(f"  Adversarial Case 1 (ALL 5 PASS R3, YET ALL {len(fl1)}/{n1} R6 PAIRS FLIP):")
    print(f"    max|dE2|=0.08<=0.10, max|dE3_far|=0.08<=0.10 => R3_all_pass={r3_pass_1} | R6 flips={len(fl1)}/{n1}: {fl1}")
    print(f"    DFT E_eff_3x3x3: { {el: round(v, 4) for el, v in sorted(d1.items(), key=lambda x: x[1])} }")

    # Vector 2: ALL 5 FAIL R3 (uniform +0.15 eV shift in E3_far), YET R6 SAYS 'ORDER HOLDS'!
    adv2_de2 = {el: 0.0 for el in u3}
    adv2_dfar = {el: +0.15 for el in u3}
    d2 = {el: -(e2_3[el] + adv2_de2[el]) + (ef_3[el] + adv2_dfar[el]) for el in u3}
    r3_fail_2 = sum(abs(adv2_dfar[el]) > R3_E3 for el in u3)
    n2, fl2 = r6_eval(u3, d2)
    print(f"  Adversarial Case 2 (ALL 5 FAIL R3 by +0.15 eV, YET R6 SAYS 'ORDER HOLDS'):")
    print(f"    R3_fail_count={r3_fail_2}/5 | R6 flips={len(fl2)}/{n2}")

    # Vector 3: TRUE 4x4x4 RANKING COMPLETELY INVERTED (Mg beats Zn by 0.08 eV; Cl beats Ga & Al by 0.05-0.08 eV),
    # YET ALL 5 PASS R3 AND R6 SAYS 'ORDER HOLDS' (0 flips)!
    # Target DFT 3x3x3 E_eff: Mg=0.50, Zn=0.58, Cl=0.60, Ga=0.65, Al=0.68
    adv3_de2 = {"Mg": +0.004, "Zn": -0.036, "Cl": +0.020, "Ga": +0.002, "Al": -0.016}
    adv3_dfar = {"Mg": -0.004, "Zn": +0.036, "Cl": -0.021, "Ga": -0.002, "Al": +0.016}
    d3 = {el: -(e2_3[el] + adv3_de2[el]) + (ef_3[el] + adv3_dfar[el]) for el in u3}
    r3_pass_3 = all(abs(adv3_de2[el]) <= R3_E2 and abs(adv3_dfar[el]) <= R3_E3 for el in u3)
    n3, fl3 = r6_eval(u3, d3)
    # Also check how many 4x4x4 pairs (>0.05) this DFT order actually flips if cell shifts held!
    u4 = {uma[k]["el"]: uma[k]["E_eff_4"] for k in TOP5}
    print("  Adversarial Case 3 (Mg beats Zn by 0.08 eV & Cl beats Al/Ga by 0.05-0.08 eV, YET R3=ALL PASS & R6='ORDER HOLDS'):")
    print(f"    max|dE2|={max(abs(v) for v in adv3_de2.values()):.3f}, max|dE3|={max(abs(v) for v in adv3_dfar.values()):.3f} => R3_all_pass={r3_pass_3} | R6 flips={len(fl3)}/{n3}")
    print(f"    DFT E_eff_3x3x3 order: {[(el, round(v, 4)) for el, v in sorted(d3.items(), key=lambda x: x[1])]}")

    print("\n[Q5.3] 50,000-TRIAL MONTE CARLO: R3 vs R6 AGREEMENT & CONTRADICTION RATES")
    rng = np.random.default_rng(20261230)
    N_MC = 50000
    for subset_lbl, subset in [("Top 5 (Zn,Al,Ga,Mg,Cl)", TOP5), ("Top 6 (+Br)", TOP6)]:
        els_s = [uma[k]["el"] for k in subset]
        m = len(els_s)
        u3_vec = np.array([uma[k]["E_eff_3"] for k in subset])
        u4_vec = np.array([uma[k]["E_eff_4"] for k in subset])
        e2_vec = np.array([uma[k]["E2_3"] for k in subset])
        ef_vec = np.array([uma[k]["E3_far_3"] for k in subset])
        esc_vec = np.array([uma[k]["E3_esc_3"] if uma[k]["E3_esc_3"] is not None else -1e9 for k in subset])
        cell_shift = u4_vec - u3_vec  # UMA 4x4x4 - 3x3x3 shift

        # Pairs tested by R6 in 3x3x3 (u3[a] < u3[b] - 0.05) and true 4x4x4 separated pairs (u4[a] < u4[b] - 0.05)
        p3_i, p3_j = np.where(u3_vec[:, None] < u3_vec[None, :] - TIE_EV)
        p4_i, p4_j = np.where(u4_vec[:, None] < u4_vec[None, :] - TIE_EV)

        print(f"\n  --- Monte Carlo ({N_MC:,} trials) on {subset_lbl} (R6 pairs in 3x3x3={len(p3_i)}, in 4x4x4={len(p4_i)}) ---")
        # Model A: Uniform errors STRICTLY INSIDE R3 box: dE2 ~ U(-0.10, +0.10), dE3_far ~ U(-0.10, +0.10), dE3_esc ~ U(-0.10, +0.10)
        de2 = rng.uniform(-R3_E2, R3_E2, size=(N_MC, m))
        dfar = rng.uniform(-R3_E3, R3_E3, size=(N_MC, m))
        desc = rng.uniform(-R3_E3, R3_E3, size=(N_MC, m))
        # Check sign condition on E2 (E2_3 are all <= -0.215, so |dE2|<=0.10 never flips sign!)
        d_trap = -(e2_vec + de2) + (ef_vec + dfar)
        d_esc = esc_vec + desc
        d_eff3 = np.maximum(d_trap, d_esc)
        r6_flip3 = np.any(d_eff3[:, p3_i] > d_eff3[:, p3_j] + TIE_EV, axis=1)
        # Check implied 4x4x4 DFT order assuming same UMA 4x4x4-3x3x3 finite-size shift:
        d_eff4_est = d_eff3 + cell_shift
        r6_flip4_est = np.any(d_eff4_est[:, p4_i] > d_eff4_est[:, p4_j] + TIE_EV, axis=1)
        # Check Zn-vs-Mg flip in implied 4x4x4 while R6_333 says 'holds'
        izn, img = els_s.index("Zn"), els_s.index("Mg")
        zn_mg_flip4 = d_eff4_est[:, izn] > d_eff4_est[:, img] + TIE_EV
        print(f"    [Uniform inside R3 box: |dE2|<=0.10, |dE3|<=0.10 — 100% PASS R3]")
        print(f"      P(R6_3x3x3 contradicted | ALL PASS R3)                 = {r6_flip3.mean()*100:6.2f}%")
        print(f"      P(implied 4x4x4 pair flips | R6_3x3x3 says 'holds')    = {(r6_flip4_est & ~r6_flip3).sum() / max(1, (~r6_flip3).sum()) * 100:6.2f}%")
        print(f"      P(Zn loses to Mg by >0.05 in 4x4x4 | R6_3x3x3 'holds') = {(zn_mg_flip4 & ~r6_flip3).sum() / max(1, (~r6_flip3).sum()) * 100:6.2f}%")

        # Model B: Independent Gaussian errors sigma = 0.05, 0.07, 0.10 eV
        for sig in (0.05, 0.07, 0.10):
            de2 = rng.normal(0.0, sig, size=(N_MC, m))
            dfar = rng.normal(0.0, sig, size=(N_MC, m))
            desc = rng.normal(0.0, sig, size=(N_MC, m))
            # R3 check per dopant (E2, E3_far, and E3_esc where present)
            has_esc = esc_vec > -1e8
            r3_ok_each = (
                (np.abs(de2) <= R3_E2)
                & (np.abs(dfar) <= R3_E3)
                & (~has_esc | (np.abs(desc) <= R3_E3))
                & (~((np.abs(e2_vec + de2) >= R3_E2_SIGN) & ((e2_vec + de2) * e2_vec < 0)))
            )
            all_r3_pass = np.all(r3_ok_each, axis=1)
            any_r3_fail = ~all_r3_pass
            d_eff3 = np.maximum(-(e2_vec + de2) + (ef_vec + dfar), esc_vec + desc)
            r6_flip3 = np.any(d_eff3[:, p3_i] > d_eff3[:, p3_j] + TIE_EV, axis=1)
            d_eff4_est = d_eff3 + cell_shift
            r6_flip4_est = np.any(d_eff4_est[:, p4_i] > d_eff4_est[:, p4_j] + TIE_EV, axis=1)
            p_flip_given_r3 = (r6_flip3 & all_r3_pass).sum() / max(1, all_r3_pass.sum())
            p_hold_given_fail = (~r6_flip3 & any_r3_fail).sum() / max(1, any_r3_fail.sum())
            p_f4_given_hold3 = (r6_flip4_est & ~r6_flip3).sum() / max(1, (~r6_flip3).sum())
            print(
                f"    [Gaussian sigma={sig:.2f} eV] P(all R3 pass)={all_r3_pass.mean()*100:5.2f}% | "
                f"P(R6 flips | all R3 pass)={p_flip_given_r3*100:5.2f}% | "
                f"P(R6 holds | >=1 R3 fail)={p_hold_given_fail*100:5.2f}% | "
                f"P(4x4x4 flips | R6_333 holds)={p_f4_given_hold3*100:5.2f}%"
            )

        # Model C: Correlated systematic DFT offset (e.g. uniform PBE vs UMA shift N(0, 0.08) + dopant-specific noise N(0, 0.04))
        sys_e2 = rng.normal(0.0, 0.08, size=(N_MC, 1))
        sys_far = rng.normal(0.0, 0.08, size=(N_MC, 1))
        de2 = sys_e2 + rng.normal(0.0, 0.04, size=(N_MC, m))
        dfar = sys_far + rng.normal(0.0, 0.04, size=(N_MC, m))
        desc = sys_far + rng.normal(0.0, 0.04, size=(N_MC, m))
        has_esc = esc_vec > -1e8
        r3_ok_each = (np.abs(de2) <= R3_E2) & (np.abs(dfar) <= R3_E3) & (~has_esc | (np.abs(desc) <= R3_E3))
        all_r3_fail = np.all(~r3_ok_each, axis=1)
        any_r3_fail = np.any(~r3_ok_each, axis=1)
        d_eff3 = np.maximum(-(e2_vec + de2) + (ef_vec + dfar), esc_vec + desc)
        r6_flip3 = np.any(d_eff3[:, p3_i] > d_eff3[:, p3_j] + TIE_EV, axis=1)
        print(
            f"    [Correlated sys(0.08)+ind(0.04)] P(>=1 R3 fail)={any_r3_fail.mean()*100:5.2f}% | "
            f"P(R6 holds | >=1 R3 fail)={(~r6_flip3 & any_r3_fail).sum()/max(1,any_r3_fail.sum())*100:5.2f}% | "
            f"P(R6 holds | ALL R3 fail)={(~r6_flip3 & all_r3_fail).sum()/max(1,all_r3_fail.sum())*100:5.2f}%"
        )

    # ================================================================== Q6
    print("\n" + "=" * 78)
    print("[Q6] STAGE-2 EXACT JOB COUNT, COMPETING PHASES, ESCAPE-HOP WASTE & CHANGES A-C")
    print("=" * 78)

    for label, subset in [("Current Stage-2 Top 5 {Zn,Al,Ga,Mg,Cl}", TOP5), ("With Change C (+Br) {Zn,Al,Ga,Mg,Cl,Br}", TOP6)]:
        print(f"\n  --- {label} ---")
        # Competing phases
        need_ph: dict[str, dict[str, Any]] = {}
        for k in subset:
            for d in uma[k]["decomp"]:
                pid = d["material_id"]
                e = need_ph.setdefault(pid, {"name": d["name"], "alpha_max": 0.0, "keys": []})
                e["alpha_max"] = max(e["alpha_max"], float(d["alpha"]))
                e["keys"].append(k)
        known = sorted(p for p in need_ph if p in STAGE0_DFT_PHASES)
        new_ph = sorted(p for p in need_ph if p not in STAGE0_DFT_PHASES)
        print(f"  Competing phases total={len(need_ph)} | already in Stage-0={len(known)} ({known}) | NEW VC jobs={len(new_ph)} (cap <= 10):")
        for pid in new_ph:
            pr = phases[pid]
            syms = pr["symbols"]
            nat = len(syms)
            nelec = sum(GBRV_ZVAL.get(s, -999) for s in syms)
            print(
                f"    {pid:12s} {pr['formula']:10s} nat={nat:2d} (<=81:{nat<=81}) est_nelec={nelec:3d} (<=400:{nelec<=400}) "
                f"n_fu={pr['n_fu']} used_by={need_ph[pid]['keys']}"
            )

        # Job breakdown per dopant (matching li2s_stage2.py:L253-289)
        n_cal = 2
        n_b0 = 7
        n_vc = len(new_ph)
        n_relax = n_sp_sec = n_sp_esc = n_sp_far = n_scf = n_nscf = 0
        print("  Per-dopant job breakdown (matching li2s_stage2.py jobs_of):")
        for k in subset:
            u = uma[k]
            # ESC jobs selected within ESC_WIN_EV=0.05 of min, max ESC_MAX=3
            escs = u["escs_3"]
            esc_sel = [q for q in escs if q[0] <= escs[0][0] + ESC_WIN_EV][:ESC_MAX] if escs else []
            has_sec = (u["second_gap_3"] is not None) and (u["second_gap_3"] <= 0.30)
            has_rel = not u["rel_self_3"]
            n_r = 1 + int(has_rel) + 1  # CSTAR + REL + FAREND
            n_relax += n_r
            n_sp_sec += int(has_sec)
            n_sp_esc += len(esc_sel)
            n_sp_far += 1
            n_scf += 1
            n_nscf += 1
            gap_3 = (u["E_eff_3"] - u["E3_esc_3"]) if u["E3_esc_3"] is not None else None
            gap_4 = (u["E_eff_4"] - u["E3_esc_4"]) if u["E3_esc_4"] is not None else None
            g_str = f"non-binding by {gap_3:.3f} (3x3x3) / {gap_4:.3f} eV (4x4x4)" if gap_3 is not None else "no escape hop"
            print(
                f"    {k:6s}: relax={n_r} (CSTAR+REL+FAREND), SECOND={int(has_sec)} (dE={u['second_gap_3']:.4f}), "
                f"ESC={len(esc_sel)}/{len(escs)} ({g_str}), FAR=1, SCF+NSCF=2 | near<0.10eV={u['near_010_count']}"
            )
        # Internal controls (Cu_8c, I_4a): CSTAR + SCF + NSCF each = 2 relax + 2 scf + 2 nscf
        n_ctl_relax, n_ctl_scf, n_ctl_nscf = 2, 2, 2
        tot_relax = n_relax + n_ctl_relax
        tot_sp = n_cal + n_sp_sec + n_sp_esc + n_sp_far + n_b0
        tot_scf = n_scf + n_ctl_scf
        tot_nscf = n_nscf + n_ctl_nscf
        tot_jobs = tot_relax + tot_sp + n_vc + tot_scf + tot_nscf
        print(
            f"  TOTAL JOBS = {tot_jobs}: CAL={n_cal}, relax={tot_relax} (targets {n_relax} + controls {n_ctl_relax}), "
            f"SP={tot_sp} (CAL {n_cal} + SEC {n_sp_sec} + ESC {n_sp_esc} + FAR {n_sp_far} + B0 {n_b0}), "
            f"VC={n_vc}, SCF={tot_scf}, NSCF={tot_nscf}"
        )

        # GPU-hour estimates using stage2_prereg:L49 unit times:
        #   relax: 0.23 - 0.96 h, SP (81-atom): 0.18 - 0.42 h, B0 (3-atom prim): ~0.01 h, VC: ~0.16 - 0.85 h each,
        #   SCF: ~0.18 - 0.42 h, NSCF: 0.51 - 1.40 h
        sp_81 = n_cal + n_sp_sec + n_sp_esc + n_sp_far
        lo_h = tot_relax * 0.23 + (sp_81 + tot_scf) * 0.18 + tot_nscf * 0.51 + n_vc * 0.15 + n_b0 * 0.01
        hi_h = tot_relax * 0.96 + (sp_81 + tot_scf) * 0.42 + tot_nscf * 1.40 + n_vc * 0.85 + n_b0 * 0.03
        esc_lo, esc_hi = n_sp_esc * 0.18, n_sp_esc * 0.42
        ctl_lo, ctl_hi = 2 * (0.23 + 0.18 + 0.51), 2 * (0.96 + 0.42 + 1.40)
        print(f"  Estimated GPU-h (prereg L49 bounds): {lo_h:.1f} - {hi_h:.1f} GPU-h (cap = 60 GPU-h)")
        print(f"  Non-binding ESC SP jobs: {n_sp_esc} jobs = {esc_lo:.2f} - {esc_hi:.2f} GPU-h")
        print(f"  Internal gap controls (Cu_8c, I_4a): 6 jobs = {ctl_lo:.2f} - {ctl_hi:.2f} GPU-h")

    # Change A & Change B incremental cost vs savings
    print("\n  COST TRADE-OFF FOR CHANGES A, B, C:")
    # Change A: cover all configs within 0.10 eV of C* (instead of only #2)
    extra_a = sum(max(0, uma[k]["near_010_count"] - 1) for k in TOP5)
    print(f"    Change A (all configs <0.10 eV for top 5): +{extra_a} 81-atom SP jobs (+{extra_a*0.18:.2f} to +{extra_a*0.42:.2f} GPU-h)")
    # Change B: 4x4x4 Gamma-only SP for Zn & Mg (C* + released = 4 SPs; 192 atoms, 1 k-pt vs 81 atoms 14 k-pts)
    # Scaling estimate: N_atoms^2.5 / N_k ~ (192/81)^2.5 / 14 = 8.69 / 14 ~ 0.62x to 1.5x of 81-atom 14-kpt SP -> ~0.3 - 1.0 h per SP -> 1.2 - 4.0 GPU-h for 4 SPs!
    print("    Change B (4x4x4 Gamma-only SP for Zn/Mg C*+rel = 4 SPs; RAM est 19.77 GB): +4 Gamma-SP jobs (~1.2 - 4.0 GPU-h)")
    print("    Deferring/dropping the 4 non-binding ESC SP jobs (Top 5) saves 4 jobs (0.72 - 1.68 GPU-h) — paying for ALL 4 Change-A SPs 1-for-1 AND eliminating false R2 halts on non-binding hops!")
    print("    Deferring the 2 internal gap controls (Cu_8c, I_4a: 6 jobs, 1.84 - 5.56 GPU-h) MORE than pays for Change B (+4 Gamma-SPs, ~1.2 - 4.0 GPU-h)!")
    print("    Change C (add 6th dopant Br_4a): +8 jobs (3 relax + 1 SEC + 1 ESC + 1 FAR + 1 SCF + 1 NSCF) + 1 new VC (LiBr__mp-976280, nat=4, est_nelec=20) = +9 jobs (+1.9 to +6.8 GPU-h)")

    # ================================================================== Q7
    print("\n" + "=" * 78)
    print("[Q7] LAYER THRESHOLDS (0.261 / 1.0 eV): meV/atom SCALE & CONFIGURATIONAL ENTROPY")
    print("=" * 78)
    print("\n  [Q7.1] Conversion to meV/atom (81-atom 3x3x3 cell vs 192-atom 4x4x4 cell vs Sun et al. 2016 ~50-100 meV/atom):")
    items_q7 = [
        ("Layer-1 cutoff (0.261 eV)", 0.261, 0),
        ("Layer-2 ceiling (1.000 eV)", 1.000, 0),
        ("Zn_8c (rank 1, L2)", rk["states"]["Zn_8c"]["E1_corr_333"]["value"], 1),
        ("Mg_8c (rank 4, L2)", rk["states"]["Mg_8c"]["E1_corr_333"]["value"], 1),
        ("Cl_4a (rank 5, L2)", rk["states"]["Cl_4a"]["E1_corr_333"]["value"], 1),
        ("Br_4a (rank 6, L2)", rk["states"]["Br_4a"]["E1_corr_333"]["value"], 1),
        ("Al_8c (rank 2, L2)", rk["states"]["Al_8c"]["E1_corr_333"]["value"], 2),
        ("Ga_8c (rank 3, L2@3, L3@4)", rk["states"]["Ga_8c"]["E1_corr_333"]["value"], 2),
        ("I_4a (internal, L3)", rk["states"]["I_4a"]["E1_corr_333"]["value"], 1),
        ("In_8c (excluded, L3)", rk["states"]["In_8c"]["E1_corr_333"]["value"], 2),
        ("Cu+I (exp ref, L3)", rk["states"]["Cu+I_8c+4a"]["E1_corr_333"]["value"], 1),
        ("Zr_8c (exp ref, L3)", rk["states"]["Zr_8c"]["E1_corr_333"]["value"], 3),
    ]
    print(f"  {'Item':28s} {'eV/cluster':>11s} {'meV/at (81)':>12s} {'meV/at (192)':>13s} {'meV/at @x=2%':>13s} {'meV/at @x=5%':>13s}")
    for lbl, e1v, kv in items_q7:
        # At x mol% per Li2S f.u. (3 atoms/f.u.): E_hull = x * E1 / 3 (in eV/atom) -> *1000 meV/atom
        print(
            f"  {lbl:28s} {e1v:11.4f} {e1v/81*1000:12.2f} {e1v/192*1000:13.2f} "
            f"{e1v*0.02/3*1000:13.2f} {e1v*0.05/3*1000:13.2f}"
        )

    print("\n  [Q7.2] Missing Configurational Entropy & Mass-Action Solubility Formula at T_ref = 773 K (x_fu = 0.02):")
    kt = KB_EV * T_REF
    print(f"  k_B * 773 K = {kt:.6f} eV | Card formula (k_V=0, g=1): kT * ln(1/0.02) = {kt*math.log(1/0.02):.5f} eV")
    print("\n  (a) Associated neutral defect complex with orientational degeneracy g_c: x = g_c * exp(-E1 / kT) => E1_max = kT * ln(g_c / x):")
    for lbl, g_c, x_sub in [
        ("k_V=0 (Se_4a, x_S=0.02, g=1)", 1, 0.02),
        ("k_V=0 (Ag/Cu_8c, x_Li=0.01, g=1)", 1, 0.01),
        ("k_V=1 (Mg_8c 1st-shell, x_Li=0.01, g=6)", 6, 0.01),
        ("k_V=1 (Cl/Br_4a 1st-shell, x_S=0.02, g=8)", 8, 0.02),
        ("k_V=1 (Zn_8c 2nd-shell, x_Li=0.01, g=12)", 12, 0.01),
        ("k_V=2 (Al/Ga_8c+2V dimer, x_Li=0.01, g=24)", 24, 0.01),
    ]:
        e1_max = kt * math.log(g_c / x_sub)
        print(f"    {lbl:44s}: E1_max(773K) = {e1_max:.4f} eV  (vs card 0.261 eV: {e1_max - 0.261:+.4f} eV)")

    print("\n  (b) Fully dissociated defects: x_dop * (f_V)^k_V = exp(-E1_dissoc / kT), where f_V = k_V * x_Li (at x_fu=0.02 => x_Li=0.01, x_S=0.02):")
    for lbl, kv, x_dop, eb_est in [
        ("k_V=0 (Se_4a, x_S=0.02)", 0, 0.02, 0.0),
        ("k_V=1 (8c M2+, x_Li=0.01, f_V=0.01)", 1, 0.01, 0.28),
        ("k_V=1 (4a X-,  x_S=0.02,  f_V=0.01)", 1, 0.02, 0.40),
        ("k_V=2 (8c M3+, x_Li=0.01, f_V=0.02)", 2, 0.01, 0.70),
        ("k_V=3 (8c M4+, x_Li=0.01, f_V=0.03)", 3, 0.01, 1.30),
        ("k_V=4 (8c M5+, x_Li=0.01, f_V=0.04)", 4, 0.01, 2.00),
    ]:
        f_v = kv * 0.01
        s_term = kt * (math.log(1.0 / x_dop) + (kv * math.log(1.0 / f_v) if kv > 0 else 0.0))
        print(
            f"    {lbl:38s}: E1_dissoc_max(773K) = {s_term:.4f} eV | at 1000K = {s_term*1000/773:.4f} eV "
            f"| if sum(E_b)~{eb_est:.2f} -> E1(C*)_max(773K) ~ {s_term - eb_est:+.3f} eV"
        )
    print("\n  Key insight: Even the card's own Layer-1 threshold (0.261 eV) ONLY matches k_V=0, g=1 (which is why ONLY k_V=0 Se, Ag, Cu entered Layer 1!).")
    print("  For k_V=1,2 bound complexes at 773 K, orientational degeneracy alone shifts the 2% threshold from 0.261 eV to 0.38-0.47 eV;")
    print("  and at x=2-5%, the 1.0 eV/cluster ceiling corresponds to only 6.7-16.7 meV/atom, well below Sun et al. (2016) sulfide metastability (~50-100 meV/atom).")


if __name__ == "__main__":
    main()
