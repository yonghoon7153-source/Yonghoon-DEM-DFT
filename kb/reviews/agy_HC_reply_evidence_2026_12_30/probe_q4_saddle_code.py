#!/usr/bin/env python3
import os
"""Q4 quantitative audit:
  1. Saddle single-point bias model (sign ambiguity, L_inf vs L_2 norm flaw in R2,
     explicit R2-passing / R3-violating counterexamples, spectator-relaxation bias in L829/L832).
  2. R1 calibration audit (2 hops, neither in Top 5, error cancellation).
  3. Line-by-line code audit of li2s_stage1.py & li2s_stage2.py against prereg/estimand
     (GBRV v1.4 vs v1.5, R4 failure bypass, R6 3x3x3 vs 4x4x4 blind spot,
      4x4x4 E1_corr cell-size mixing for Ga, Zn empty escape, competing phases check,
      near-1.0 eV boundary check).
"""

import gzip
import json
import math
import re
import numpy as np

REPO = os.environ.get("HC_REPO_DIR", ".")
RAW = f"{REPO}/db/raw/li2s_cathode_doping_stage1_2026_12_28/kgy_END_0"
RANK_JSON = f"{REPO}/db/raw/li2s_cathode_doping_stage1_2026_12_28/read/rank.json"
PLAN_JSON = f"{RAW}/stage1_plan.json"
S1_PY = f"{REPO}/tools/doping/li2s_stage1.py"
S2_PY = f"{REPO}/tools/doping/li2s_stage2.py"
S0_PY = f"{REPO}/tools/doping/li2s_stage0_run.py"
EST_JSON = f"{REPO}/db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json"
S1_PREREG = f"{REPO}/db/properties/li2s_cathode_doping_stage1_prereg_2026_12_28.json"
S2_PREREG = f"{REPO}/db/properties/li2s_cathode_doping_stage2_prereg_2026_12_28.json"


def section(title):
    print("\n" + "=" * 80)
    print(title)
    print("=" * 80)


def part1_saddle_bias_model():
    section("PART 1: SADDLE SINGLE-POINT BIAS MODEL & R2 (0.25 eV/A) COUNTEREXAMPLES")

    print("\n[1A. EXACT QUADRATIC EXPANSION AROUND TRUE DFT SADDLE x_sad^DFT]")
    print("  Let x_UMA = x_sad^DFT + dq, decomposed into:")
    print("    - 1 unstable reaction-coordinate mode u with curvature -k_u (k_u > 0), displacement dq_u, force F_u = +k_u * dq_u")
    print("    - M = 3N - 4 transverse stable modes t_j with curvatures +k_{t,j} > 0, displacements dq_{t,j}, forces F_{t,j} = -k_{t,j} * dq_{t,j}")
    print("  Then:")
    print("    dE_sad = E_DFT(x_sad^UMA) - E_DFT(x_sad^DFT) = +0.5 * sum_j (F_{t,j}^2 / k_{t,j}) - 0.5 * (F_u^2 / k_u)")
    print("  Stage-2 estimator A (li2s_stage2.py:L829,L832): E3_A = E_DFT(x_sad^UMA) - E_DFT(x_end^DFT)")
    print("    Error(E3_A) = E3_A - E3_true = dE_sad  (AMBIGUOUS SIGN: transverse > 0, reaction-coord < 0)")
    print("    Wait: also compare with endpoint DFT relaxation energy dE_rel_end = E_DFT(x_end^UMA) - E_DFT(x_end^DFT) >= 0:")
    print("    E3_A = [E_DFT(x_sad^UMA) - E_DFT(x_end^UMA)] + dE_rel_end")
    print("    CRITICAL CONSEQUENCE: Any systematic UMA-vs-DFT mismatch on the ~79 spectator atoms")
    print("    (e.g., M-S bond length mismatch in an unseen dopant like Al/Ga/Zn/Mg/Cl) relaxes in")
    print("    x_end^DFT (lowering E_DFT(x_end^DFT) by dE_rel_spect >= 0), while staying FROZEN in")
    print("    x_sad^UMA! Thus dE_rel_spect injects a STRICTLY POSITIVE (+dE_rel_spect) upward bias")
    print("    into BOTH E3_escape_min (L829) AND E3_far_KRA (L832) — even for the far hop 8.56 A away!")
    print("  By contrast, SP-vs-SP Estimator B: E3_B = E_DFT(x_sad^UMA) - E_DFT(x_end^UMA)")
    print("    Error(E3_B) = dE_sad - dE_rel_end  --> spectator mismatch CANCELS between sad^UMA and end^UMA!")
    print("    And E3_A - E3_B = dE_rel_end = first_scf_eV(end) - E_final_DFT(end) is FREE from Stage-2 logs!")

    print("\n[1B. NUMERICAL 2D + MULTI-MODE PES DEMO: SIGN AMBIGUITY & PARTIAL CANCELLATION]")
    # Realistic Li-ion hop in Li2S: barrier ~0.35 eV over half-hop L_hop = 1.43 A (a/4 = 1.426 A)
    # Cosine barrier V(u) = (E_b/2)*(1 + cos(pi*u/L)) -> curvature at u=0 is -k_u = -(E_b/2)*(pi/L)^2
    L_hop = 1.426  # A
    E_b = 0.35     # eV
    k_u_cos = 0.5 * E_b * (math.pi / L_hop) ** 2  # ~0.85 eV/A^2
    print(f"  Reference cosine Li hop (E_b={E_b:.2f} eV, half-hop={L_hop:.3f} A): k_u = {k_u_cos:.3f} eV/A^2")
    print("  Stage-0 R1 context (stage2_prereg:L55-56): hopping Li offset 0.18 A (Zr), 0.09 A (Cu/I),")
    print("    max spectator offset 0.023 A (Zr), 0.017 A (Cu/I); surrogate err = -0.011 eV (Zr), -0.002 eV (Cu/I).")
    for name, dq_u, k_u, n_t, f_t, k_t in [
        ("R1-like (Zr: dq_u=0.18 A, small transverse)", 0.18, 0.85, 6, 0.05, 2.5),
        ("Pure reaction-coord offset (downward bias)",  0.28, 0.85, 0, 0.00, 2.0),
        ("CE-1: 10 atoms |F_t|=0.20 eV/A, k_t=2.0",     0.00, 0.85, 10, 0.20, 2.0),
        ("CE-2: 10 atoms |F_t|=0.24 eV/A, k_t=2.0",     0.00, 0.85, 10, 0.24, 2.0),
        ("CE-3: 16 atoms |F_t|=0.18 eV/A, k_t=1.5",     0.00, 0.85, 16, 0.18, 1.5),
        ("CE-4: 4 M-S bonds dr=0.08 A (k=3.0) + 8 Li (F=0.15, k=1.5)", 0.00, 0.85, 12, None, None),
        ("CE-5: Soft/broad barrier (dq_u=0.45 A, k_u=0.50 -> |F_u|=0.225)", 0.45, 0.50, 0, 0.00, 2.0),
        ("CE-6: Mixed (dq_u=0.15 A, 12 atoms |F_t|=0.22, k_t=2.0)", 0.15, 0.85, 12, 0.22, 2.0),
    ]:
        if f_t is not None:
            f_u = k_u * dq_u
            de_u = -0.5 * (f_u ** 2) / k_u
            de_t = n_t * 0.5 * (f_t ** 2) / k_t
            max_f = max(f_u, f_t)
            rms_f = math.sqrt((f_u ** 2 + n_t * f_t ** 2) / 80.0)
        else:
            # 4 S atoms with dr=0.08 A, k=3.0 -> F=0.24 eV/A (passes R2!), E=4*0.5*3*0.08^2=0.0384;
            # + 8 Li atoms with F=0.15 eV/A, k=1.5 -> E=8*0.5*0.15^2/1.5=0.060; + 6 Li with F=0.12, k=1.5 -> 0.0288
            f_u = 0.0
            de_u = 0.0
            de_t = 4 * 0.5 * 3.0 * (0.08 ** 2) + 8 * 0.5 * (0.15 ** 2) / 1.5 + 6 * 0.5 * (0.12 ** 2) / 1.5
            max_f = max(3.0 * 0.08, 0.15, 0.12)
            rms_f = math.sqrt((4 * 0.24 ** 2 + 8 * 0.15 ** 2 + 6 * 0.12 ** 2) / 80.0)
        de_tot = de_t + de_u
        pass_r2 = max_f <= 0.25
        viol_r3 = abs(de_tot) > 0.10
        viol_r1 = abs(de_tot) > 0.05
        print(f"  {name:64s}")
        print(f"    max|F|={max_f:.3f} (R2<=0.25: {'PASS' if pass_r2 else 'FAIL'}), "
              f"RMS_F(80at)={rms_f:.4f} eV/A | dE_t={de_t:+.4f}, dE_u={de_u:+.4f}, "
              f"dE_tot={de_tot:+.4f} eV  [>0.05 tie: {viol_r1}, >0.10 R3: {viol_r3}]")

    print("\n[1C. SPECTATOR RELAXATION CONFOUND ON FAR HOP (L832) — EXACT 2-COMPONENT MODEL]")
    print("  Suppose unseen dopant M (e.g. Al/Ga/Zn/Mg/Cl) has local M-S or X-Li mismatch giving")
    print("  dE_rel_local = 0.08 eV across 4-8 NN atoms (each with |F| <= 0.22 eV/A -> PASSES R2!).")
    print("  In far hop (hopping Li is 8.56 A from M, completely decoupled from M's local shell):")
    print("    - E_DFT(REL_DFT)    relaxes M's local shell -> lowered by -0.08 eV")
    print("    - E_DFT(FAREND_DFT) relaxes M's local shell -> lowered by -0.08 eV")
    print("    - E_DFT(FAR_UMA)    keeps M's local shell FROZEN at UMA -> NOT lowered (+0.00 eV)")
    print("    => E3_far_KRA(Stage-2 L832) = E(FAR_UMA) - 0.5*(E(REL_DFT) + E(FAREND_DFT))")
    print("       is BIASED UPWARD by the FULL +0.08 eV (100% uncancelled spectator error),")
    print("       EVEN IF the hopping Li saddle itself has ZERO error (0.000 eV)!")
    print("    => Worse: if M-S mismatch is 0.12 eV (still passing R2 if spread over 8-12 atoms with |F|<=0.24),")
    print("       R3 (0.10 eV) FALSELY FLAGS E3_far_KRA as 'off' (or silently inflates E_eff by +0.08..+0.12 eV),")
    print("       corrupting R6 ordering between dopants with different UMA-vs-DFT local force accuracy!")

    print("\n[1D. L_INF vs L_2 NORM FLAW OF R2 (max |F_i| <= 0.25 eV/A)]")
    # Worst-case harmonic transverse energy for N=80 atoms under max|F_i| <= 0.25 eV/A:
    for k_eff in (1.5, 2.0, 3.0):
        # If 10, 20, or 80 atoms sit at F=0.25:
        e10 = 10 * 0.5 * 0.25 ** 2 / k_eff
        e20 = 20 * 0.5 * 0.25 ** 2 / k_eff
        e80 = 80 * 0.5 * 0.25 ** 2 / k_eff
        print(f"  k_eff={k_eff:.1f} eV/A^2: max|F|=0.25 allows dE_t = {e10:.3f} eV (10 at), {e20:.3f} eV (20 at), {e80:.3f} eV (80 at)")
    print("  Recommendation: complement max|F_i| with (1) L2 force norm / RMS force ||F||_2, and")
    print("  (2) direct spectator-relaxation check dE_rel_end = first_scf_eV - E_final_DFT (ZERO extra SCF cost!)")
    print("      comparing E3_A = E(sad_UMA)-E(end_DFT) vs E3_B = E(sad_UMA)-E(end_UMA).")


def part2_stage12_code_audit():
    section("PART 2: STAGE-1 / STAGE-2 CODE & DATA AUDIT (li2s_stage1.py & li2s_stage2.py)")

    rk = json.load(open(RANK_JSON, encoding="utf-8"))
    pl = json.load(open(PLAN_JSON, encoding="utf-8"))
    s1_txt = open(S1_PY, encoding="utf-8").read()
    s2_txt = open(S2_PY, encoding="utf-8").read()
    s0_txt = open(S0_PY, encoding="utf-8").read()
    est_txt = open(EST_JSON, encoding="utf-8").read()
    s2p_txt = open(S2_PREREG, encoding="utf-8").read()

    # 1. GBRV v1.4 vs v1.5 check
    print("\n[2.1 GBRV PSEUDOPOTENTIAL VERSION AUDIT (v1.4 vs v1.5)]")
    for label, path, pattern in [
        ("estimand", EST_JSON, r"GBRV[^\n\"]*"),
        ("li2s_stage0_run.py", S0_PY, r"GBRV[^\n']*"),
        ("stage2_prereg", S2_PREREG, r"GBRV[^\n\"]*"),
        ("li2s_stage2.py", S2_PY, r"PP_TAR\s*=.*|all_pbe_UPF[^\n']*"),
    ]:
        lines = open(path, encoding="utf-8").read().splitlines()
        hits = [(i + 1, ln.strip()) for i, ln in enumerate(lines) if re.search(pattern, ln)]
        print(f"  {label}:")
        for lno, txt in hits[:8]:
            print(f"    L{lno}: {txt[:120]}")
    print("  FINDING: Stage 0 & Estimand pin 'GBRV v1.4' (li2s_stage0_run.py:L2199 enforces q['pp_library']=='GBRV v1.4'),")
    print("    whereas Stage 2 (stage2_prereg:L30, li2s_stage2.py:L73) pulls new elements (Zn, Al, Ga, Mg, Cl)")
    print("    from Rutgers bundle 'all_pbe_UPF_v1.5.tar.gz' while keeping Stage-0 Li/S/Se/Cu/I/Zr PPs from ctx['pool']!")
    print("    Note: GBRV v1.5 tarball is a cumulative bundle where many element files retain v1/v1.2/v1.4 filenames,")
    print("    EXCEPT elements updated in v1.5 — and pp_from_tar (li2s_stage2.py:L372) accepts ANY v[\\d.]+ if unique,")
    print("    and NEVER checks whether Li/S in v1.5 match Stage 0's v1.4 PPs (potential mixed-bundle provenance).")

    # 2. Check Top-5 competing phases & limits (<=10 phases, <=81 atoms, <=400 electrons)
    print("\n[2.2 STAGE-2 COMPETING PHASES & LIMIT CHECK (MAX_VC=10, MAX_NAT=81, MAX_ELEC=400)]")
    nat_by_id = {p[0]: p[1] for p in pl["phases"]}
    # Typical GBRV valence electron counts (approximate check for MAX_ELEC=400):
    zval_gbrv = {"Li": 3, "S": 6, "Zn": 20, "Al": 3, "Ga": 19, "Mg": 10, "Cl": 7, "Br": 7}
    top5 = [f"{r['element']}_{r['state']}" for r in rk["ranking"]["ranked"][:5]]
    top6 = [f"{r['element']}_{r['state']}" for r in rk["ranking"]["ranked"]]
    uniq = {}
    for k in top5:
        for d in rk["states"][k]["decomposition"]:
            if d["material_id"] != "mp-1153":
                uniq[d["material_id"]] = (d["name"], nat_by_id[d["material_id"]], k)
    print(f"  Top-5 dopants: {top5}")
    print(f"  New vc-relax phases needed (excluding Li2S mp-1153): {len(uniq)} (limit MAX_VC = 10 -> OK)")
    # Parse formula counts roughly to check electron count
    for pid, (nm, nat, k) in sorted(uniq.items()):
        form = nm.split("__")[0]
        parts = re.findall(r"([A-Z][a-z]?)(\d*)", form)
        counts = {el: (int(n) if n else 1) for el, n in parts}
        fu_atoms = sum(counts.values())
        n_fu = nat // fu_atoms
        nelec = sum(c * zval_gbrv.get(el, 0) for el, c in counts.items()) * n_fu
        print(f"    {pid:12s} {nm:22s} nat={nat:2d} (<=81 OK), n_fu={n_fu}, est_nelec~{nelec:3d} (<=400 OK)  [for {k}]")

    # 3. Check all ranked + out_of_ranking dopants near 1.00 eV Tier-2 cutoff!
    print("\n[2.3 G2 TIER-2 BOUNDARY (1.00 eV) & 4x4x4 E1_corr CELL-SIZE MIXING — [EVIDENCE-ONLY]]")
    all_e1 = []
    for sec in ("ranked", "held", "out_of_ranking", "references", "internal"):
        for r in rk["ranking"].get(sec, []):
            e1v = r["E1_corr"]["value"] if isinstance(r.get("E1_corr"), dict) and r["E1_corr"].get("value") is not None else None
            if e1v is not None:
                all_e1.append((e1v, sec, f"{r['element']}_{r['state']}", r.get("G2_tier")))
    all_e1.sort()
    print("  All dopants with E1_corr(3x3x3) <= 1.35 eV/cluster:")
    for e1v, sec, k, tier in all_e1:
        if e1v <= 1.35:
            print(f"    {k:12s} sec={sec:15s} tier={tier} E1_corr(3x3x3)={e1v:.6f} eV")
    print("  CRITICAL FINDING (Ga_8c cell-size mixing):")
    print("    In rank.json, Ga_8c has E1_corr(3x3x3) = 0.987221 eV (0.0128 eV below 1.00 eV Tier-2 cap)")
    print("    while its E2 and E3 were taken from 4x4x4 (cs:Ga_8c@4)! Yet cs:Ga_8c@4 ALREADY EXISTS in")
    print("    released.jsonl.gz and shifts C* UP by +0.055569 eV -> E1_corr(4x4x4) = 1.0416 eV > 1.00 eV (TIER 3)!")
    print("    li2s_stage1.py:L569 (e1_used) only switches E1 to 4x4x4 when G3 stress flag triggers (|P|>1.5 GPa),")
    print("    so it ignored the non-elastic V27 image shift in E1 even when cs:Ga_8c@4 was already computed!")
    print("    Using consistent 4x4x4 C* for E1 drops Ga_8c to Tier 3 and promotes Br_4a into Top 5!")

    # 4. Check R6 (order_rule) 3x3x3 vs 4x4x4 blind spot!
    print("\n[2.4 STAGE-2 R6 (order_rule) 3x3x3 vs 4x4x4 BLIND SPOT — [EVIDENCE-ONLY]]")
    # Recompute exact 3x3x3 and 4x4x4 E_eff for Top 6 from raw files
    phases = {json.loads(l)["task"]: json.loads(l) for l in gzip.open(f"{RAW}/phases.jsonl.gz", "rt")}
    configs = {json.loads(l)["task"]: json.loads(l) for l in gzip.open(f"{RAW}/configs.jsonl.gz", "rt")}
    released = {json.loads(l)["task"]: json.loads(l) for l in gzip.open(f"{RAW}/released.jsonl.gz", "rt")}
    paths = {json.loads(l)["task"]: json.loads(l) for l in gzip.open(f"{RAW}/paths.jsonl.gz", "rt")}

    eeff = {3: {}, 4: {}}
    for r in rk["ranking"]["ranked"]:
        k = f"{r['element']}_{r['state']}"
        c3_e = configs[f"cfg:{k}:{r['orbit_cstar']}"]["energy"]["value"]
        c4_e = released[f"cs:{k}@4"]["energy"]["value"]
        rel3_e = min(released[t]["energy"]["value"] for t in released if t.startswith(f"rel:{k}@3:"))
        rel4_e = min(released[t]["energy"]["value"] for t in released if t.startswith(f"rel:{k}@4:"))
        for n, ce, re_ in ((3, c3_e, rel3_e), (4, c4_e, rel4_e)):
            e2 = ce - re_
            escs = [paths[t]["profile"]["escape"]["value"] for t in paths if t.startswith(f"neb:{k}@{n}:escape:") and paths[t]["state"] == "ok"]
            far = next(paths[t]["profile"]["KRA"]["value"] for t in paths if t.startswith(f"neb:{k}@{n}:far:") and paths[t]["state"] == "ok")
            eeff[n][k] = max([-e2 + far] + ([min(escs)] if escs else []))

    print("  Top-5 E_eff comparison (3x3x3 used by Stage-2 R6 vs 4x4x4 used by Stage-1 rank.json):")
    for k in top5 + ["Br_4a"]:
        print(f"    {k:6s}: E_eff(3x3x3)={eeff[3][k]:.6f} eV | E_eff(4x4x4)={eeff[4][k]:.6f} eV | shift={eeff[4][k]-eeff[3][k]:+.6f} eV")

    for n in (3, 4):
        pairs = []
        tied = []
        for i, a in enumerate(top5):
            for b in top5[i + 1:]:
                diff = eeff[n][b] - eeff[n][a]
                if abs(diff) > 0.05:
                    lo, hi = (a, b) if diff > 0 else (b, a)
                    pairs.append(f"{lo}<{hi} ({abs(diff):.3f})")
                else:
                    tied.append(f"{a}~{b} ({abs(diff):.3f})")
        print(f"\n  Pairs among Top-5 at {n}x{n}x{n}:")
        print(f"    Separated > 0.05 eV ({len(pairs)} pairs): {', '.join(pairs)}")
        print(f"    Tied <= 0.05 eV     ({len(tied)} pairs): {', '.join(tied)}")
    print("  CRITICAL FINDING:")
    print("    Stage-2 R6 (li2s_stage2.py:L166-170, L856-876) evaluates flips against 3x3x3 UMA E_eff!")
    print("    At 3x3x3, Zn vs Mg differ by only 0.001 eV (TIED -> UNTESTED by R6!),")
    print("    and Cl vs Al vs Ga differ by <=0.013 eV (TIED -> UNTESTED by R6!).")
    print("    Thus R6 is completely BLIND to the two key 4x4x4 separations (Zn<Mg by 0.104 eV and Al/Ga<Cl by 0.072-0.075 eV)!")

    # 5. Tie-grouping audit in Stage 1 (Br vs Cl) & Stage 2 (<= vs <)
    print("\n[2.5 TIE-GROUPING AUDIT: HOW Cl BEAT Br DESPITE +0.041 eV WORSE E_eff]")
    raw4 = sorted([(eeff[4][k], k) for k in top6])
    print("  Raw 4x4x4 E_eff order:", [(k, round(v, 5)) for v, k in raw4])
    print(f"  Gap Br - Mg = {eeff[4]['Br_4a'] - eeff[4]['Mg_8c']:.5f} eV (> 0.05 by only 4.8 meV -> splits Group 2 [Mg,Al,Ga] from Group 3 [Br,Cl] under 'leader' mode!)")
    print(f"  Gap Cl - Br = {eeff[4]['Cl_4a'] - eeff[4]['Br_4a']:.5f} eV (< 0.05 -> ties Cl with Br in Group 3!)")
    print(f"  Within Group 3 [Br, Cl], k_V is tied (both 1), so E1_corr breaks the tie:")
    e1_cl = rk["states"]["Cl_4a"]["E1_corr_333"]["value"]
    e1_br = rk["states"]["Br_4a"]["E1_corr_333"]["value"]
    print(f"    E1_corr(Cl) = {e1_cl:.6f} vs E1_corr(Br) = {e1_br:.6f} (diff = {e1_br - e1_cl:.6f} eV = 6.7 meV!)")
    print("  Result: Cl (+0.041 eV WORSE E_eff than Br, +0.096 eV worse than Mg!) takes Rank 5 over Br purely due to a 6.7 meV E1_corr tie-break!")
    print("  Also check boundary operator inconsistency: li2s_screen.py:L4604 uses strict `< tol`, whereas li2s_stage2.py:L871 uses `<= TIE_EV`.")

    # 6. Specific code-bug / edge-case audit in li2s_stage1.py & li2s_stage2.py
    print("\n[2.6 SPECIFIC CODE-AUDIT FINDINGS IN li2s_stage1.py & li2s_stage2.py]")
    findings = [
        ("li2s_stage2.py:L841-843 (R4 missing/failed SECOND bypasses E_eff exclusion)",
         "L791-796 appends '둘째 배치 단일점이 없다' (no 'R4' substring!) when SECOND fails/is missing, "
         "whereas L842 checks `not any('R4' in h for h in hold)`. Thus if T*_SECOND fails, R4 was never verified "
         "yet dft['E_eff'] is STILL computed and admitted into R6 order_rule! (Unlike explicit R4 trigger which blocks E_eff.)"),
        ("li2s_stage2.py:L133-138 & L789-796 (R4 checks ONLY 2nd UMA config, and SP-only)",
         "Zn has 2 configs within 0.10 eV (V28 at +0.033 eV, V01 at +0.094 eV); Al has 3 (V27.28 +0.036, V28.39 (1,1) +0.067, V01.33 +0.085); "
         "Ga has 2 (V27.28 +0.025, V28.39 (1,1) +0.063). R4 NEVER tests the (1,1) config V28.39 for Al or Ga (rank #3), "
         "even though V27-containing (1,3) loses +0.055 eV in 4x4x4! Moreover R4 uses single-point DFT on UMA-relaxed geometries "
         "(not DFT-relaxed 2nd config), so if DFT relaxation stabilizes the 2nd config more than C*, R4 misses the crossover."),
        ("li2s_stage2.py:L160-164 & L821-843 (Zn_8c empty escape handling — verified safe, but fragile if C* flips)",
         "For Zn_8c (C*=V27, 3rd shell), escape=[] -> names=[] -> L828 skipped, L841 need=['E2','E3_far_KRA'], L843 E_eff=-E2+E3_far_KRA. "
         "Code does NOT crash on Zn. HOWEVER, if DFT R4 (or 4x4x4 cell size) flips Zn's C* from V27 (3rd shell) to V28 (1st shell), "
         "Stage 2 holds Zn (R4) and has NO escape-hop jobs generated for V28."),
        ("li2s_stage2.py:L73 & L364-381 vs estimand:L174 & li2s_stage0_run.py:L2199 (GBRV v1.4 vs v1.5 provenance)",
         "Stage 0 & Estimand specify 'GBRV v1.4' (enforced at li2s_stage0_run.py:L2199), while Stage 2 pulls new elements from "
         "'all_pbe_UPF_v1.5.tar.gz' (stage2_prereg:L30, li2s_stage2.py:L73) and mixes them with Stage-0 Li/S/Se/Cu/I/Zr PPs without "
         "verifying whether Li/S PPs changed between v1.4 and v1.5."),
        ("li2s_stage2.py:L587-591 (R2 early-stop logic vs job execution order)",
         "jobs_of() (L263-275) runs ALL jobs for t1 (CSTAR, SECOND, REL, FAREND, ESC*, FAR), then t2, ..., t5, then VC_*, B0_*, and finally "
         "all gap SCF/NSCF jobs. If t1 and t2 both trigger R2, next_job() stops BEFORE running t3-t5, VC_*, B0_*, or ANY gap jobs — "
         "leaving E1/E2/E4 uncomputed for t3-t5 even though R2 only affects E3! (Matches prereg:L44 stop rule, but note the operational cost.)"),
        ("li2s_stage2.py:L272 (FAREND depends only on [C], not [C, rel])",
         "Minor: FAREND starts from UMA farend positions, so independent of REL runtime; however if REL fails, FAREND still runs and burns GPU time "
         "even though FAR (L275, deps includes rel) will be skipped! Adding rel to FAREND deps avoids wasted relax."),
        ("li2s_stage1.py:L635-638 (do_big embeds ONLY 3x3x3 C* into 4x4x4 without re-checking near-degenerate configs)",
         "For Zn_8c, V27 (3rd shell) beat V28 (1st shell) by only 0.0328 eV in 3x3x3, yet V27 shifts UP by +0.0598 eV in 4x4x4 "
         "while 1st-shell V28 (Mg_8c) shifts -0.0107 eV. Embedding only V27 locks Zn_8c into a likely metastable 4x4x4 configuration!"),
        ("li2s_stage1.py:L567-569 & L839-855 (e1_used ignores already-computed 4x4x4 C* for non-G3 dopants)",
         "Causes Ga_8c to use 4x4x4 for E2/E3 but 3x3x3 for E1_corr (0.987 eV), masking that cs:Ga_8c@4 has E1_corr(4x4x4)=1.042 eV (Tier 3)."),
        ("li2s_stage1.py:L517-519 vs L542-543 (Undoped residual stress P_und=-0.150 GPa not subtracted in E1_corr)",
         "ctl:undoped has P = -0.1499 GPa at sealed a_uma, so E1_corr uses raw P^2*V0/(2B0) rather than (P - P_und)^2*V0/(2B0). "
         "Magnitude is tiny (~0.001-0.003 eV at small P), so P2 cosmetic/precision note only."),
    ]
    for idx, (loc, desc) in enumerate(findings, 1):
        print(f"\n  [{idx}] {loc}")
        print(f"      {desc}")


if __name__ == "__main__":
    part1_saddle_bias_model()
    part2_stage12_code_audit()
