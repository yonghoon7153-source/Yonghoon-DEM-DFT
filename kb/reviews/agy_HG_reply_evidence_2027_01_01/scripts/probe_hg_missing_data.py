#!/usr/bin/env python3
"""probe_hg_missing_data.py — Systematic end-to-end missing-data tests (Q3 a–e + deadlock tests) using fake_red.py / red_read.py."""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
_WORK_DIR = _os.environ.get("WORK_DIR", _OUT_DIR)
import json
import os
import shutil
import sys
import tempfile

REPO = _REPO_ROOT
sys.path.insert(0, os.path.join(REPO, "tools", "sib"))

import red_orca as R
import red_read as M
import red_list as L
import test_red_read as TR

EV = M.EV
OUT_ROOT = _WORK_DIR
shutil.rmtree(OUT_ROOT, ignore_errors=True)
os.makedirs(OUT_ROOT, exist_ok=True)


def run_all_tests():
    # =========================================================================
    # TEST 3(a): CRITICAL — Missing easiest bond in Score vs B (AND G3 lithium!)
    # =========================================================================
    print("=" * 80)
    print("TEST 3(a): MISSING EASIEST BOND — B vs SCORE vs G3 (LITHIUM)")
    print("=" * 80)
    S1 = {"name": "na_x", "cation": "Na", "carbonyl": [1, 2, 3, 4],
          "bonds": {"c1": [2, 3, 1.3], "e1": [3, 5, 1.4], "c2": [2, 4, 1.3], "e2": [4, 6, 1.4]},
          "same": {}, "core": True}
    sp = {n: {**S1, "name": n, "cation": n[:2].title(), "cc": n in ("na_ec", "na_fec", "na_emc")}
          for n in ("na_ec", "na_fec", "na_emc", "li_ec", "li_fec")}
    z_ok = {m: {0: 0.0, -1: -(R.RULE["g0"][m] + R.RULE["g0_ref"]) / EV} for m in M.G0}

    # Case 3a-1: Y = na_ec truly has E1=0.00, easiest bond c1=0.10 (MISSING!), found bond e1=0.70 (still reachable at 1 s^-1!)
    #            X = na_fec has E1=-0.05, all 4 bonds found with easiest c1=0.35.
    # True physics: Y (na_ec) has HIGHER E1 AND LOWER barrier -> Y's true score is MUCH HIGHER than X!
    true_y = M.onset(0.00, 1.0 + 0.5, [0.10, 0.70, 0.72, 0.74], 1.0)
    true_x = M.onset(-0.05, 1.0 + 0.5, [0.35, 0.55, 0.60, 0.65], 1.0)
    obs_y  = M.onset(0.00, 1.0 + 0.5, [0.70, 0.72, 0.74], 1.0)
    print(f"  True physics (lam_out=0.5, k0=1): score(Y=na_ec)={true_y:+.4f} V > score(X=na_fec)={true_x:+.4f} V (true diff Y-X = {true_y-true_x:+.4f} V)")
    print(f"  With c1=0.10 MISSING from Y:      score(Y=na_ec)={obs_y:+.4f} V < score(X=na_fec)={true_x:+.4f} V (apparent diff X-Y = {true_x-obs_y:+.4f} V)")

    tabs_3a = {
        "na_ec":  M.fake_table(E1=0.00, B={"e1": 0.70, "c2": 0.72, "e2": 0.74}, lam=1.0, name="na_ec"),  # c1 MISSING!
        "na_fec": M.fake_table(E1=-0.05, B={"c1": 0.35, "e1": 0.55, "c2": 0.60, "e2": 0.65}, lam=1.0, name="na_fec"),
        "na_emc": M.fake_table(E1=-0.40, B={"c1": 0.50, "e1": 0.60, "c2": 0.55, "e2": 0.65}, lam=1.0, name="na_emc"),
        "li_ec":  M.fake_table(E1=-0.20, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}, lam=1.0, cat="Li", name="li_ec"),
        "li_fec": M.fake_table(E1=+0.20, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}, lam=1.0, cat="Li", name="li_fec"),
    }
    V_3a = M.verdicts(sp, tabs_3a, z_ok)
    p_3a = V_3a["짝"]["na_ec ↔ na_fec"]
    print("  Result na_ec(Y) ↔ na_fec(X):")
    print("    E1:   ", p_3a["전자를_받는_전위"])
    print("    B:    ", p_3a["끊기는_장벽"])
    print("    Score:", p_3a["점수"])
    print("    >>> BUG VERIFIED?" , p_3a["끊기는_장벽"]["판정"] == "보류" and p_3a["점수"]["판정"] == "뒤가 높다")

    # Case 3a-2: What if Y's ONLY found bond is 0.80 eV (unreachable at k0=1.0 s^-1) and easiest 0.10 eV is missing?
    tabs_3a2 = dict(tabs_3a)
    tabs_3a2["na_ec"] = M.fake_table(E1=0.00, B={"e1": 0.80}, lam=1.0, name="na_ec")
    V_3a2 = M.verdicts(sp, tabs_3a2, z_ok)
    print("  Case 3a-2 (found bond 0.80 eV unreachable at 1 s^-1, easiest 0.10 missing):")
    print("    Score:", V_3a2["짝"]["na_ec ↔ na_fec"]["점수"])

    # Case 3a-3: G3 (lithium) FALSE PASS when li_ec is missing its easiest bond!
    # True physics: li_ec (E1=+0.15, B_c1=0.10) > li_fec (E1=0.00, B_c1=0.40) -> G3 SHOULD FAIL!
    # Missing c1 on li_ec (only e1=0.72 found) -> li_ec score drops below li_fec -> G3 FALSELY PASSES!
    tabs_g3_true = dict(tabs_3a)
    tabs_g3_true["li_ec"]  = M.fake_table(E1=0.15, B={"c1": 0.10, "e1": 0.72, "c2": 0.74, "e2": 0.76}, lam=1.0, cat="Li", name="li_ec")
    tabs_g3_true["li_fec"] = M.fake_table(E1=0.00, B={"c1": 0.40, "e1": 0.50, "c2": 0.55, "e2": 0.60}, lam=1.0, cat="Li", name="li_fec")
    tabs_g3_miss = dict(tabs_g3_true)
    tabs_g3_miss["li_ec"]  = M.fake_table(E1=0.15, B={"e1": 0.72, "c2": 0.74, "e2": 0.76}, lam=1.0, cat="Li", name="li_ec")
    g3_true = M.verdicts(sp, tabs_g3_true, z_ok)["대조"]["Li⁺ 의 FEC ↔ EC"]
    g3_miss = M.verdicts(sp, tabs_g3_miss, z_ok)["대조"]["Li⁺ 의 FEC ↔ EC"]
    print(f"  Case 3a-3 (G3 lithium): TRUE (all bonds found) -> ok={g3_true['ok']} val={[round(x,3) for x in g3_true['값']]}")
    print(f"                          MISSING c1 on li_ec    -> ok={g3_miss['ok']} val={[round(x,3) for x in g3_miss['값']]} (FALSE PASS!)")

    # =========================================================================
    # TEST 3(b): ONE FUNCTIONAL GONE (G2 fail, missing SP, state-flip deadlock)
    # =========================================================================
    print("\n" + "=" * 80)
    print("TEST 3(b): ONE FUNCTIONAL GONE (G2 FAIL / MISSING SP / STATE-FLIP DEADLOCK)")
    print("=" * 80)
    base_ok = lambda: {
        "na_ec":  M.fake_table(E1=-0.30, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}, lam=1.0, name="na_ec"),
        "na_fec": M.fake_table(E1=+0.15, B={"c1": 0.20, "e1": 0.50, "c2": 0.25, "e2": 0.55}, lam=1.0, name="na_fec"),
        "na_emc": M.fake_table(E1=-0.50, B={"c1": 0.55, "e1": 0.65, "c2": 0.60, "e2": 0.70}, lam=1.0, name="na_emc"),
        "li_ec":  M.fake_table(E1=-0.20, B={"c1": 0.40, "e1": 0.60, "c2": 0.45, "e2": 0.65}, lam=1.0, cat="Li", name="li_ec"),
        "li_fec": M.fake_table(E1=+0.20, B={"c1": 0.20, "e1": 0.50, "c2": 0.25, "e2": 0.55}, lam=1.0, cat="Li", name="li_fec"),
    }
    # 3b-1: M06-2X fails G2 (error +0.15 eV on na_fec b), wB97X-V passes G2
    t_b1 = base_ok()
    t_b1["na_fec"]["b"][0]["mg"] += 0.15 / EV
    V_b1 = M.verdicts(sp, t_b1, z_ok)
    print("  3b-1 (M06-2X fails G2 by +0.15 eV, wB97X-V passes):")
    print(f"    G2 ok: v={V_b1['대조']['기준 계산']['방법']['v']['ok']}, m={V_b1['대조']['기준 계산']['방법']['m']['ok']}")
    print(f"    막는_까닭: {V_b1['막는_까닭']}")
    print(f"    All pairs held?: {all(pv[q]['판정'] == '보류' for pv in V_b1['짝'].values() for q in pv)}")
    print(f"    Are failed-functional 'm' numbers STILL emitted unflagged in V['종']['na_fec']['E1']?: {'m 30' in V_b1['종']['na_fec']['E1']} ({V_b1['종']['na_fec']['E1']['m 30']:.3f} V)")

    # 3b-2: M06-2X single points completely missing on na_fec
    t_b2 = base_ok()
    for k in t_b2["na_fec"]:
        for d in t_b2["na_fec"][k]:
            for lv in ("m", "m10", "m65", "mf", "mg"):
                d.pop(lv, None)
    V_b2 = M.verdicts(sp, t_b2, z_ok)
    print("  3b-2 (M06-2X SPs missing on na_fec):")
    print(f"    G2 ok: v={V_b2['대조']['기준 계산']['방법']['v']['ok']}, m={V_b2['대조']['기준 계산']['방법']['m']['ok']}")
    print(f"    na_fec 모자람: {V_b2['종']['na_fec']['모자람']}")
    print(f"    All pairs held?: {all(pv[q]['판정'] == '보류' for pv in V_b2['짝'].values() for q in pv)}")

    # 3b-3: M06-2X SP missing on NON-CC species (na_pc) — does it hold only pairs with na_pc?
    sp_pc = {**sp, "na_pc": {**S1, "name": "na_pc", "cation": "Na", "cc": False}}
    t_b3 = {**base_ok(), "na_pc": M.fake_table(E1=-0.32, B={"c1": 0.45, "e1": 0.60, "c2": 0.50, "e2": 0.65}, lam=1.0, name="na_pc")}
    t_b3["na_pc"]["b"][0].pop("m65")
    V_b3 = M.verdicts(sp_pc, t_b3, z_ok)
    print("  3b-3 (m65 missing on non-CC species na_pc):")
    print(f"    na_ec ↔ na_pc:  {[V_b3['짝']['na_ec ↔ na_pc'][q]['판정'] for q in ('전자를_받는_전위', '끊기는_장벽', '점수')]}")
    print(f"    na_ec ↔ na_fec: {[V_b3['짝']['na_ec ↔ na_fec'][q]['판정'] for q in ('전자를_받는_전위', '끊기는_장벽', '점수')]}")

    # =========================================================================
    # TEST 3(c): FAILED REFERENCE JOBS
    # =========================================================================
    print("\n" + "=" * 80)
    print("TEST 3(c): FAILED REFERENCE JOBS (G2)")
    print("=" * 80)
    three = ("na_ec", "na_fec", "na_emc")
    # 3c-1: 1 of 6 pairs missing (na_emc t:c1 missing c3)
    t_c1 = base_ok(); t_c1["na_emc"]["t:c1"][0].pop("c3")
    V_c1 = M.verdicts(sp, t_c1, z_ok)
    print(f"  3c-1 (1 of 6 missing: na_emc t c3): G2 v={V_c1['대조']['기준 계산']['방법']['v']['ok']} m={V_c1['대조']['기준 계산']['방법']['m']['ok']} all_held={all(pv[q]['판정']=='보류' for pv in V_c1['짝'].values() for q in pv)}")
    # 3c-2: HF diff > 2e-4 Eh (3e-4 Eh on na_fec b x3_hf)
    t_c2 = base_ok(); t_c2["na_fec"]["b"][0]["x3_hf"] += 3e-4
    V_c2 = M.verdicts(sp, t_c2, z_ok)
    print(f"  3c-2 (HF diff 3e-4 > 2e-4 Eh):      G2 v={V_c2['대조']['기준 계산']['방법']['v']['ok']} m={V_c2['대조']['기준 계산']['방법']['m']['ok']} why={V_c2['대조']['기준 계산']['방법']['v']['까닭']}")
    # 3c-3: (T1) missing on 1 state (even when other states have (T)-(T1)=0)
    t_c3 = base_ok(); t_c3["na_ec"]["b"][0].pop("c3t")
    V_c3 = M.verdicts(sp, t_c3, z_ok)
    print(f"  3c-3 ((T1) missing on na_ec b):     G2 v={V_c3['대조']['기준 계산']['방법']['v']['ok']} m={V_c3['대조']['기준 계산']['방법']['m']['ok']} all_held={all(pv[q]['판정']=='보류' for pv in V_c3['짝'].values() for q in pv)}")
    # 3c-4: (T1) differs by 0.06 eV on na_fec b AND c3t_hf differs from c3_hf by 3e-4 Eh
    t_c4 = base_ok(); t_c4["na_fec"]["b"][0]["c3t"] += 0.06 / EV; t_c4["na_fec"]["b"][0]["c3t_hf"] += 3e-4
    V_c4 = M.verdicts(sp, t_c4, z_ok)
    print(f"  3c-4 ((T1) HF diff 3e-4 Eh):        G2 v={V_c4['대조']['기준 계산']['방법']['v']['ok']} m={V_c4['대조']['기준 계산']['방법']['m']['ok']} why={V_c4['대조']['기준 계산']['방법']['v']['까닭']}")
    # 3c-5: (T1) differs by 0.06 eV on na_fec b AND flips M06-2X into failing G2
    t_c5 = base_ok(); t_c5["na_fec"]["b"][0]["c3t"] += 0.12 / EV
    V_c5 = M.verdicts(sp, t_c5, z_ok)
    print(f"  3c-5 ((T1) shifts by 0.12 eV):      used={V_c5['대조']['기준 계산']['쓴_기준']} G2 v={V_c5['대조']['기준 계산']['방법']['v']['ok']} m={V_c5['대조']['기준 계산']['방법']['m']['ok']}")

    # =========================================================================
    # TEST 3(d): SPECIES NEVER FINISHED
    # =========================================================================
    print("\n" + "=" * 80)
    print("TEST 3(d): SPECIES NEVER FINISHED (p, b, o, vf/mf, li_ec/li_fec, g0_*, eps)")
    print("=" * 80)
    cases_3d = {}
    t = base_ok(); t["na_ec"].pop("p"); cases_3d["p missing on na_ec"] = (t, z_ok)
    t = base_ok(); t["na_ec"].pop("b"); cases_3d["b missing on na_ec"] = (t, z_ok)
    t = base_ok(); t["na_ec"].pop("o:c1"); cases_3d["o missing on na_ec"] = (t, z_ok)
    t = base_ok(); t["na_ec"]["b"][0].pop("vf"); cases_3d["vf missing on na_ec"] = (t, z_ok)
    t = base_ok(); t["na_ec"] = M.fake_table(E1=-0.30, wide=0.08, name="na_ec"); t["na_ec"]["b"][0].pop("mf"); cases_3d["mf missing when wide=True"] = (t, z_ok)
    t = base_ok(); t.pop("li_ec"); cases_3d["li_ec missing"] = (t, z_ok)
    t = base_ok(); t.pop("li_fec"); cases_3d["li_fec missing"] = (t, z_ok)
    z_m1 = {k: v for k, v in z_ok.items() if k != "tfdmc"}; cases_3d["1 of 4 g0 missing (tfdmc)"] = (base_ok(), z_m1)
    t = base_ok(); t["na_fec"]["b"][0].pop("v10"); cases_3d["1 of 3 eps missing (v10)"] = (t, z_ok)
    for label, (tt, zz) in cases_3d.items():
        V = M.verdicts(sp, tt, zz)
        ef = V["짝"]["na_ec ↔ na_fec"]
        em = V["짝"]["na_fec ↔ na_emc"]
        print(f"  {label:30s} -> ec↔fec={[ef[q]['판정'] for q in ('전자를_받는_전위','끊기는_장벽','점수')]} | fec↔emc={[em[q]['판정'] for q in ('전자를_받는_전위','끊기는_장벽','점수')]}")

    # =========================================================================
    # TEST 3(e) & END-TO-END fake_red.py TESTS:
    #   (1) All TS starts for a bond dropped by push -> B holds, Score FALSELY declares winner!
    #   (2) Pool.need() vs tabulate() DEADLOCK when rank-1 b passes v but fails m (code='state')!
    #   (3) Push fails with SCF -> Pool.need() == [] yet analyse() HOLDS!
    #   (4) End-to-end bare_* unfinished refuses need --build!
    # =========================================================================
    print("\n" + "=" * 80)
    print("TEST 3(e) & END-TO-END fake_red.py TESTS")
    print("=" * 80)
    keep = dict(os.environ); led = R.Z.LEDGER
    try:
        # Build a clean World using test_red_read.World
        T1 = os.path.join(OUT_ROOT, "e2e_push")
        os.makedirs(T1, exist_ok=True)
        w = TR.World(T1)
        # Modify E1 and BAR so that:
        #   na_ec:  E1 = -0.05 (wait: make na_ec slightly higher E1=0.00, t2_c1=0.10, t1_e1=0.70)
        #   na_fec: E1 = -0.05, t2_c1=0.35, t1_e1=0.50 (plus nt1_c1=0.35 in S2)
        # Then make na_ec__t2_c1.fm fail push (go to o instead of b) -> c1 dropped!
        # Wait: in World, na_ec has same={"c2":"c1","e2":"e1"}, bonds c1,e1,c2,e2.
        # Only t2_c1 is for c1, only t1_e1 is for e1.
        # Let's adjust w.Q directly before running!
        for k_id, h_eV in [
            ("na_ec__b1", -(0.00 + 1.73)),
            ("na_ec__b2", -(0.00 + 1.73) + 0.02),   # within 1 kcal/mol of b1!
            ("na_ec__t2_c1", -(0.00 + 1.73) + 0.10),
            ("na_ec__t1_e1", -(0.00 + 1.73) + 0.68),
            ("na_fec__b1", -(-0.05 + 1.73)),
            ("na_fec__t2_c1", -(-0.05 + 1.73) + 0.35),
            ("na_fec__nt1_c1", -(-0.05 + 1.73) + 0.35),
            ("na_fec__t1_e1", -(-0.05 + 1.73) + 0.50),
        ]:
            w.Q[k_id]["E"] = h_eV / EV
            if k_id.endswith(("b1", "b2")):
                w.Q[k_id]["수준"] = {"lam": (1.0 - h_eV) / EV}
            if k_id.startswith(("na_ec__t", "na_fec__t", "na_fec__nt")):
                for lv in ("fp", "fm"):
                    w.Q[f"{k_id}.{lv}"]["E"] = h_eV / EV
        # Break na_ec__t2_c1.fm so BOTH fp and fm go to broken -> c1 dropped by push!
        w.Q["na_ec__t2_c1.fm"]["꼴"] = os.path.join(T1, "oc_Na.xyz")
        w.Q["na_ec__t2_c1.fm"]["스핀"] = [1.0 if j == 4 else 0.0 for j in range(11)]
        w.save()

        W1, W2 = os.path.join(T1, "w1"), os.path.join(T1, "w2")
        TR.quiet(lambda: w.run(w.S1, W1), T1)
        TR.quiet(lambda: w.run(w.S2, W2), T1)
        P0 = [(w.S1, W1), (w.S2, W2)]
        # Round 1 list (includes push of na_ec__t2_c1 -> fails push!)
        D1 = os.path.join(T1, "list1"); M.build(M.Pool(P0), D1)
        V1 = os.path.join(T1, "v1"); TR.quiet(lambda: w.list(D1, V1), T1)
        # Round 2 list (after t2_c1 rejected by push, na_ec__t1_e1 becomes rank-1 -> needs push & REF!)
        pool1 = M.Pool(P0, [V1])
        print("  3e-1 After Round 1 push fails on na_ec__t2_c1:")
        print("    na_ec table keys:", list(pool1.table(pool1.sp["na_ec"]).keys()))
        print("    na_ec remaining need:", [(x["id"], lv) for x, lv in pool1.need(pool1.sp["na_ec"])])
        D2 = os.path.join(T1, "list2"); M.build(pool1, D2)
        V2 = os.path.join(T1, "v2"); TR.quiet(lambda: w.list(D2, V2), T1)
        pool2 = M.Pool(P0, [V1, V2])
        X2 = M.analyse(pool2)
        print("  3e-1 After Round 2 (all need == []):", {k: v for k, v in X2["남은_잡"].items() if v})
        print("    na_ec 결합:", X2["종"]["na_ec"]["결합"])
        p_e2e = X2["짝"]["na_ec ↔ na_fec"]
        print("    na_ec ↔ na_fec E1:   ", p_e2e["전자를_받는_전위"])
        print("    na_ec ↔ na_fec B:    ", p_e2e["끊기는_장벽"])
        print("    na_ec ↔ na_fec Score:", p_e2e["점수"])
        print("    >>> E2E CONFIRMED: push-dropped bond c1 holds B, does NOT hold Score (FALSE WINNER!):",
              p_e2e["끊기는_장벽"]["판정"] == "보류" and p_e2e["점수"]["판정"] == "뒤가 높다")

        # E2E TEST 2: Pool.need() vs tabulate() DEADLOCK (b1 ok in v, state-flip in m; b2 ok in both, within 1 kcal/mol!)
        T2 = os.path.join(OUT_ROOT, "e2e_deadlock")
        os.makedirs(T2, exist_ok=True)
        w2 = TR.World(T2)
        # Put b2 within 0.02 eV (~0.46 kcal/mol < 1 kcal/mol) of b1 so BOTH are in pool.near(v)!
        b1_h = -(TR.E1["na_ec"] + 1.73)
        w2.Q["na_ec__b2"]["E"] = (b1_h + 0.02) / EV
        w2.Q["na_ec__b2"]["수준"] = {"lam": (0.9 - (b1_h + 0.02)) / EV}
        # In M06-2X (m), b1 flips electron to Na! In wB97X-V (v), b1 stays on molecule!
        w2.Q["na_ec__b1.m"] = {**w2.Q["na_ec__b1"], "스핀": [1.0] + [0.0] * 10}
        w2.save()
        W21, W22 = os.path.join(T2, "w1"), os.path.join(T2, "w2")
        TR.quiet(lambda: w2.run(w2.S1, W21), T2)
        TR.quiet(lambda: w2.run(w2.S2, W22), T2)
        P20 = [(w2.S1, W21), (w2.S2, W22)]
        D21 = os.path.join(T2, "list1"); M.build(M.Pool(P20), D21)
        V21 = os.path.join(T2, "v1"); TR.quiet(lambda: w2.list(D21, V21), T2)
        p_dl = M.Pool(P20, [V21])
        X_dl = M.analyse(p_dl)
        print("\n  3b-4 E2E DEADLOCK TEST (b1 ok in v, electron->Na in m; b2 ok in both within 1 kcal/mol):")
        print("    Pool.need(na_ec):", p_dl.need(p_dl.sp["na_ec"]))
        print("    Pool.best(near(b), 'v'):", p_dl.best(p_dl.near(p_dl.table(p_dl.sp["na_ec"])["b"]), "v")["id"])
        print("    Pool.best(near(b), 'm'):", p_dl.best(p_dl.near(p_dl.table(p_dl.sp["na_ec"])["b"]), "m")["id"])
        print("    tabulate(na_ec)['b'] ids:", [d["id"] for d in X_dl["표"]["na_ec"]["b"]])
        print("    na_ec 모자람:", X_dl["종"]["na_ec"]["모자람"])
        print("    na_ec ↔ na_fec E1:", X_dl["짝"]["na_ec ↔ na_fec"]["전자를_받는_전위"])
        print("    >>> DEADLOCK VERIFIED (need == [] YET permanent HOLD!):",
              p_dl.need(p_dl.sp["na_ec"]) == [] and len(X_dl["종"]["na_ec"]["모자람"]) > 0)

        # E2E TEST 3: Push job fails with SCF -> Pool.need() == [] YET analyse() HOLDS!
        T3 = os.path.join(OUT_ROOT, "e2e_push_scf")
        os.makedirs(T3, exist_ok=True)
        w3 = TR.World(T3)
        w3.Q["na_ec__t2_c1.fp"]["모드"] = "scf"
        w3.save()
        W31, W32 = os.path.join(T3, "w1"), os.path.join(T3, "w2")
        TR.quiet(lambda: w3.run(w3.S1, W31), T3)
        TR.quiet(lambda: w3.run(w3.S2, W32), T3)
        P30 = [(w3.S1, W31), (w3.S2, W32)]
        D31 = os.path.join(T3, "list1"); M.build(M.Pool(P30), D31)
        V31 = os.path.join(T3, "v1"); rc_scf, _ = TR.quiet(lambda: w3.list(D31, V31), T3)
        p_scf = M.Pool(P30, [V31])
        X_scf = M.analyse(p_scf)
        print("\n  3e-2 E2E PUSH SCF-FAILURE TEST:")
        print(f"    red_list rc={rc_scf}, Pool.need(na_ec)={p_scf.need(p_scf.sp['na_ec'])}, linked={p_scf.linked(next(x for x in p_scf.starts['na_ec'] if x['id']=='na_ec__t2_c1'), 't:c1')}")
        print(f"    na_ec 모자람={X_scf['종']['na_ec']['모자람']}")
        print(f"    na_ec ↔ na_fec E1={X_scf['짝']['na_ec ↔ na_fec']['전자를_받는_전위']['판정']} (SAFE HOLD, though need==[]!)")
    finally:
        R.Z.LEDGER = led
        os.environ.clear(); os.environ.update(keep)


if __name__ == "__main__":
    run_all_tests()
