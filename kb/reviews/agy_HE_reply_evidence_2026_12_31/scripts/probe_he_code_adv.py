#!/usr/bin/env python3
"""Q9 Adversarial Code Audit of neutral_recalc.py, own.py, metal_part.py, neutral_report.py, mp_snapshot.py.
Checks estimand-vs-code alignment, Cr2O3/CrO3 ANOVA collision, Gate G2 coverage gap,
rounding-before-threshold edges, formula_pretty vs composition-key mismatches,
RNG seed sensitivity, charge neutrality of all 91/264 roster rows, and adversarial edge inputs.
"""
import os as _os
_REPO_ROOT = _os.environ.get("REPO_ROOT", ".")
_BASE_DIR = _os.environ.get("BASE_DIR", _REPO_ROOT)
_OUT_DIR = _os.environ.get("OUT_DIR", ".")
import importlib.util
import json
import lzma
import math
import os
import re
import subprocess
import sys
import numpy as np

REPO = _REPO_ROOT
OUT_DIR = _OUT_DIR
TOOLS_DIR = os.path.join(REPO, "tools/cascade")
RAW_DIR = os.path.join(REPO, "db/raw/cascade_neutral_recalc_2026_12_28")
MP_DIR = os.path.join(REPO, "db/raw/mp_snapshot_2026_09_28")
ROSTER_PATH = os.path.join(REPO, "db/properties/cascade_neutral_roster_2026_12_28.json")
ESTIMAND_PATH = os.path.join(REPO, "db/properties/cascade_neutral_recalc_estimand_2026_12_28.json")
RESULT_PATH = os.path.join(REPO, "db/properties/cascade_neutral_recalc_result_2026_12_28.json")

sys.path.insert(0, TOOLS_DIR)
import neutral_recalc as NR


def main():
    lines = []

    def log(s=""):
        print(s)
        lines.append(s)

    log("=" * 100)
    log("Q9 ADVERSARIAL CODE AUDIT: neutral_recalc.py, own.py, metal_part.py, neutral_report.py")
    log("=" * 100)

    roster = json.load(open(ROSTER_PATH, encoding="utf-8"))
    rows = roster["rows"]
    reading = json.load(open(os.path.join(RAW_DIR, "reading.json"), encoding="utf-8"))
    values_doc = json.load(open(os.path.join(RAW_DIR, "values.json"), encoding="utf-8"))
    estimand = json.load(open(ESTIMAND_PATH, encoding="utf-8"))
    result_doc = json.load(open(RESULT_PATH, encoding="utf-8"))

    # ------------------------------------------------------------------
    # 1. BUG CHECK #1: Cr2O3 / CrO3 KEY COLLISION IN V2_site.explained (neutral_recalc.py:369)
    # ------------------------------------------------------------------
    log("\n[1] BUG CHECK: neutral_recalc.py:369 — V2_site.explained ANOVA key collision")
    keys_code = [r["metal"] + str(r["k"]) for r in reading["pairs"]]
    from collections import Counter
    dups = {k: v for k, v in Counter(keys_code).items() if v > 1}
    dup_species = [(r["species"], r["metal"] + str(r["k"])) for r in reading["pairs"] if r["metal"] + str(r["k"]) in dups]
    log(f"  Duplicate keys in [r['metal'] + str(r['k'])]: {dups} -> species: {dup_species}")
    anova_compare = {}
    for l in ("half", "li"):
        t_bug = [(r["metal"] + str(r["k"]), s, r[l]["site_" + s]) for r in reading["pairs"] for s in ("P", "Li")]
        t_fix = [(r["species"], s, r[l]["site_" + s]) for r in reading["pairs"] for s in ("P", "Li")]
        e_bug = NR.explained(t_bug)
        e_fix = NR.explained(t_fix)
        # Also compute residual (interaction) SS = 1 - site - metal
        res_bug = round(1.0 - e_bug["site"] - e_bug["metal"], 4)
        res_fix = round(1.0 - e_fix["site"] - e_fix["metal"], 4)
        anova_compare[l] = {"buggy_code": e_bug, "fixed_species_key": e_fix, "resid_bug": res_bug, "resid_fix": res_fix}
        log(f"  {l:<4}: CODE (Cr3 collision) = {e_bug} (resid {res_bug:.3f}) | FIXED (species key) = {e_fix} (resid {res_fix:.3f}) | delta_metal = {e_fix['metal'] - e_bug['metal']:+.3f}")

    # ------------------------------------------------------------------
    # 2. BUG CHECK #2: Gate G2 (cmd_pmg, neutral_recalc.py:561) SKIPS site_swap and old!
    # ------------------------------------------------------------------
    log("\n[2] COVERAGE GAP: neutral_recalc.py:561 — Gate G2 (cmd_pmg) skips site_swap & old rows")
    all_val_formulas = set(values_doc["values"].keys())
    pmg_formulas = {r["formula"] for r in rows if r["kind"] in ("host", "design", "metal_only", "anion_only")}
    skipped_formulas = sorted(all_val_formulas - pmg_formulas)
    skipped_by_kind = {}
    for r in rows:
        if r["formula"] in skipped_formulas:
            skipped_by_kind.setdefault(r["kind"], set()).add(r["formula"])
    log(f"  Total unique formulas in values.json : {len(all_val_formulas)} (x 21 lanes = {len(all_val_formulas)*21} values)")
    log(f"  Checked by cmd_pmg (Gate G2)         : {len(pmg_formulas)} (x 21 lanes = {len(pmg_formulas)*21} values; matches pmg_0..3.log 799+658+565+666={799+658+565+666})")
    log(f"  SKIPPED by cmd_pmg (unverified in G2): {len(skipped_formulas)} unique formulas ({len(skipped_formulas)*21} values)!")
    for k, s in sorted(skipped_by_kind.items()):
        log(f"    kind={k}: {len(s)} unique formulas (e.g. {sorted(s)[:4]})")
    # Note how many V2 swap_metal formulas were skipped!
    P = NR.pairs(rows)
    swap_metal_skipped = sum(p["swap_metal"] in skipped_formulas for p in P)
    log(f"  V2_site swap_metal formulas skipped by Gate G2: {swap_metal_skipped}/36")

    # ------------------------------------------------------------------
    # 3. BUG CHECK #3: Rounding before threshold checks (V5 ratio, V1/V2 signs, old_vs_new 10.0)
    # ------------------------------------------------------------------
    log("\n[3] ROUNDING-BEFORE-COMPARISON AUDIT (neutral_recalc.py:338-344, 362-376, 394)")
    V = values_doc["values"]
    host = NR.text(NR.HOST)
    near_v5 = []
    v5_round_diff = []
    for p in P:
        if p["seen"]:
            continue
        for l in ("half", "li"):
            d_raw = (V[p["oxide"]][l][0] - V[p["metal_only"]][l][0]) * 1000.0
            a_raw = (V[p["oxygen_only"]][l][0] - V[host][l][0]) * 1000.0
            r_raw = d_raw / a_raw
            r_rnd = round(d_raw, 2) / round(a_raw, 2)
            if abs(abs(r_raw - 1.0) - 0.25) < 0.03:
                near_v5.append((p["species"], l, round(r_raw, 5), round(r_rnd, 5), abs(r_raw - 1) <= 0.25, abs(r_rnd - 1) <= 0.25))
            if (abs(r_raw - 1) <= 0.25) != (abs(r_rnd - 1) <= 0.25):
                v5_round_diff.append((p["species"], l, r_raw, r_rnd))
    log(f"  V5 pairs near ±25% boundary (within 0.03 of 0.75 or 1.25): {near_v5}")
    log(f"  V5 pairs flipped by 2-decimal rounding: {v5_round_diff}")

    # Check old_vs_new near LINE=10.0 meV/atom
    near_line = []
    for d in reading["designs"]:
        if d["changed"]:
            for l in ("half", "li"):
                diff = abs(d[l] - d[l + "_old"])
                if abs(diff - 10.0) < 1.5:
                    near_line.append((d["species"], l, round(diff, 3)))
    log(f"  old_vs_new designs within 1.5 meV/atom of 10.0 boundary: {near_line}")

    # Check V3 endpoint x values (closest to 0 or 1)
    min_x_v3, max_x_v3 = 1.0, 0.0
    v3_nones = 0
    for p in P:
        if p["seen"]:
            continue
        for v in NR.VOLTS:
            lv = f"ni@{v:.2f}"
            for f in (p["oxide"], p["metal_only"]):
                x = V[f][lv][1]
                min_x_v3 = min(min_x_v3, x)
                max_x_v3 = max(max_x_v3, x)
            if reading["pairs"][[x["species"] for x in reading["pairs"]].index(p["species"])]["volt"][f"{v:.2f}"] is None:
                v3_nones += 1
    log(f"  V3 (29x8) x range across oxide & metal_only: [{min_x_v3:.4f}, {max_x_v3:.4f}], None cells={v3_nones}")
    log(f"  Note on own.py:72-79 & 122: own.py.grand() does NOT return x or check endpoint x in {{0,1}}; passes only because no oxide hits endpoint here.")

    # ------------------------------------------------------------------
    # 4. BUG CHECK #4: Composition-key round(v,7) collision & formula_pretty mismatch GGA vs r2SCAN
    # ------------------------------------------------------------------
    log("\n[4] MP SNAPSHOT DEDUPLICATION & formula_pretty CONSISTENCY (GGA vs r2SCAN)")
    for fname in ("thermo_GGA_GGA+U.jsonl.xz", "thermo_r2SCAN.jsonl.xz"):
        rows_mp = [json.loads(l) for l in lzma.open(os.path.join(MP_DIR, fname), "rt", encoding="utf-8")]
        exact_to_round = {}
        collisions = []
        for r in rows_mp:
            c = r[2]; s = sum(c.values())
            exact_key = tuple(sorted((k, round(v / s, 12)) for k, v in c.items() if v))
            rnd_key = tuple(sorted((k, round(v / s, 7)) for k, v in c.items() if v))
            if rnd_key in exact_to_round and exact_to_round[rnd_key] != exact_key:
                collisions.append((r[1], exact_to_round[rnd_key], exact_key))
            exact_to_round[rnd_key] = exact_key
        log(f"  {fname}: round(v,7) collisions = {len(collisions)} (sample: {collisions[:3]})")

    # Check if any composition present in BOTH GGA and r2SCAN has DIFFERENT formula_pretty!
    h_gga = NR.snapshot(MP_DIR, "GGA_GGA+U")
    h_r2 = NR.snapshot(MP_DIR, "r2SCAN")
    gga_map = {tuple(sorted((k, round(v, 7)) for k, v in p[0].items())): p[2] for p in h_gga.p}
    r2_map = {tuple(sorted((k, round(v, 7)) for k, v in p[0].items())): p[2] for p in h_r2.p}
    pretty_mismatches = [(gga_map[k], r2_map[k]) for k in set(gga_map) & set(r2_map) if gga_map[k] != r2_map[k]]
    log(f"  Same reduced composition with DIFFERENT formula_pretty between GGA & r2SCAN: {len(pretty_mismatches)} -> {pretty_mismatches[:10]}")
    # Check whether any of the 4 r2scan_missing phases (CoO, Fe2O3, Nb2O5, Sb2O5) were false misses due to formula_pretty!
    r2_names = {p[2] for p in h_r2.p}
    miss_check = {}
    for f, mlist in values_doc["r2scan_missing"].items():
        for ph in mlist:
            c = NR.parse(ph); s = sum(c.values())
            k = tuple(sorted((e, round(v / s, 7)) for e, v in c.items()))
            miss_check[ph] = {"in_r2_by_name": ph in r2_names, "in_r2_by_comp": k in r2_map, "r2_name_if_present": r2_map.get(k)}
    log(f"  r2scan_missing false-miss check (name vs comp key): {miss_check}")

    # ------------------------------------------------------------------
    # 5. CHARGE NEUTRALITY & ROSTER AUDIT (ALL 91 designs + ALL 264 rows)
    # ------------------------------------------------------------------
    log("\n[5] CHARGE NEUTRALITY & ROSTER VERIFICATION (all 264 rows / 91 designs)")
    non_old_unbal = []
    old_unbal = []
    extra_cl = []
    for r in rows:
        c = NR.parse(r["formula"])
        q = NR.charge(c, r.get("metal"), r.get("q") or 0)
        if r["kind"] != "old" and abs(q) > 1e-9:
            non_old_unbal.append((r["name"], r["formula"], q))
        if r["kind"] == "design" and r["changed"]:
            if abs(r["old_charge"]) > 1e-6:
                old_unbal.append((r["species"], r["old_formula"], r["formula"], r["old_charge"]))
            else:
                extra_cl.append((r["species"], r["old_formula"], r["formula"]))
    log(f"  Non-old rows with non-zero charge: {len(non_old_unbal)} (all 238 non-old rows neutral: {len(non_old_unbal)==0})")
    log(f"  Changed designs: {len(old_unbal) + len(extra_cl)} = {len(old_unbal)} charge-unbalanced + {len(extra_cl)} neutral-but-extra-Cl ({[x[0] for x in extra_cl]})")
    # Check if any design has duplicate formula with another design!
    des_formulas = {}
    for r in rows:
        if r["kind"] == "design":
            des_formulas.setdefault(r["formula"], []).append(r["species"])
    dup_designs = {f: sps for f, sps in des_formulas.items() if len(sps) > 1}
    log(f"  Designs sharing IDENTICAL neutralized formula (chlorides/sulfides collapse to metal-only!): {len(dup_designs)} groups:")
    for f, sps in sorted(dup_designs.items(), key=lambda t: -len(t[1]))[:12]:
        log(f"    {f:<22} <- {sps}")

    # ------------------------------------------------------------------
    # 6. RNG SEED SENSITIVITY & N=200 BINOMIAL SAMPLING CHECK
    # ------------------------------------------------------------------
    log("\n[6] SHAKING HOLD DISTRIBUTION & RNG SEED SENSITIVITY (10 alt seeds + N=1000)")
    hold_h_1x = [r["half"]["oxygen_hold"] for r in reading["pairs"] if not r["seen"]]
    hold_l_1x = [r["li"]["oxygen_hold"] for r in reading["pairs"] if not r["seen"]]
    hold_h_2x = [(r["half"]["oxygen_hold_2x"], r["species"]) for r in reading["pairs"] if not r["seen"]]
    hold_l_2x = [(r["li"]["oxygen_hold_2x"], r["species"]) for r in reading["pairs"] if not r["seen"]]
    hold_v3 = [(v[1], r["species"], k) for r in reading["pairs"] if not r["seen"] for k, v in r["volt"].items() if v is not None]
    hold_s_1x = [min(r["half"]["site_hold"], r["li"]["site_hold"]) for r in reading["pairs"]]
    hold_s_2x = [(min(r["half"]["site_hold_2x"], r["li"]["site_hold_2x"]), r["species"]) for r in reading["pairs"]]
    log(f"  V1 1x (24 meV): min half={min(hold_h_1x):.3f}, min li={min(hold_l_1x):.3f} (all 1.000? {min(hold_h_1x)==1 and min(hold_l_1x)==1})")
    log(f"  V1 2x (48 meV): lowest 5 half={sorted(hold_h_2x)[:5]} | lowest 5 li={sorted(hold_l_2x)[:5]}")
    log(f"  V2 1x (24 meV): min={min(hold_s_1x):.3f} | 2x lowest 5={sorted(hold_s_2x)[:5]}")
    log(f"  V3 1x (24 meV, 232 pts): lowest 5={sorted(hold_v3)[:5]}")

    # Check binomial uncertainty at the single tightest 2x case (e.g. MgO/Al2O3 on li or half at 48 meV/at) across 10 seeds x N=200 and N=1000!
    tight_sp = sorted(hold_l_2x)[0][1]
    tight_pair = next(p for p in P if p["species"] == tight_sp)
    c_ox_t, c_no_t = NR.parse(tight_pair["oxide"]), NR.parse(tight_pair["metal_only"])
    seed_holds_200 = []
    for base_seed in range(10):
        ok = 0
        for d in range(200):
            h_gga.noise = np.random.default_rng([100000 + base_seed, d]).normal(0.0, 0.048, len(h_gga.p))
            h_gga._e = {}
            if h_gga.react(c_ox_t, NR.parse("Li"))[0] > h_gga.react(c_no_t, NR.parse("Li"))[0]:
                ok += 1
        seed_holds_200.append(ok / 200.0)
    # Also N=1000 on tightest oxide (li, 48 meV)
    ok_1000 = 0
    for d in range(1000):
        h_gga.noise = np.random.default_rng([777777, d]).normal(0.0, 0.048, len(h_gga.p))
        h_gga._e = {}
        if h_gga.react(c_ox_t, NR.parse("Li"))[0] > h_gga.react(c_no_t, NR.parse("Li"))[0]:
            ok_1000 += 1
    h_gga.shake(None)
    log(f"  Tightest 2x pair ({tight_sp}, Li, 48 meV): 10 seeds x N=200 holds = {[round(x,3) for x in seed_holds_200]} | N=1000 hold = {ok_1000/1000:.4f}")
    log(f"  Note: At true p=0.95 with N=200, binomial SE = {math.sqrt(0.95*0.05/200):.4f} (95% CI +-0.030); N=200 is noisy near 0.95, though V1 1x is 1.000 everywhere.")

    # ------------------------------------------------------------------
    # 7. ADVERSARIAL EDGE-CASE TESTS ON neutral_recalc.py
    # ------------------------------------------------------------------
    log("\n[7] ADVERSARIAL EDGE-CASE TESTS ON neutral_recalc.py")
    # 7a. holds(0.0, [0.0]*10) returns 1.0!
    h_zero = NR.holds(0.0, [0.0] * 10)
    log(f"  holds(0.0, [0.0]*10) = {h_zero} (returns 1.0 on exact zeros; only safe because callers check d > 0)")
    # 7b. holds(1.0, [float('nan')]*10)
    h_nan = NR.holds(1.0, [float("nan")] * 10)
    log(f"  holds(1.0, [nan]*10) = {h_nan} (safely 0.0)")
    # 7c. Hull with NaN energy!
    try:
        h_bad = NR.Hull(NR.toy() + [(NR.parse("LiO"), float("nan"), "LiO", 0.0)])
        e_nan = h_bad.react(NR.parse("Li2S"), NR.parse("NiO"))
        log(f"  Hull with NaN phase energy: DID NOT RAISE -> returned {e_nan}")
    except Exception as ex:
        log(f"  Hull with NaN phase energy: raised {type(ex).__name__}: {ex}")
    # 7d. Hull with -Inf energy!
    try:
        h_inf = NR.Hull(NR.toy() + [(NR.parse("LiO"), float("-inf"), "LiO", 0.0)])
        e_inf = h_inf.react(NR.parse("Li2S"), NR.parse("NiO"))
        log(f"  Hull with -Inf phase energy: DID NOT RAISE -> returned {e_inf}")
    except Exception as ex:
        log(f"  Hull with -Inf phase energy: raised {type(ex).__name__}: {ex}")
    # 7e. parse() edge cases: "Li0", "Li2..3S", "NaCl " (trailing space)
    for badf in ("Li0", "Li2.3.4S", "Li2S ", "Li(O)0", "()2"):
        try:
            res_p = NR.parse(badf)
            log(f"  parse({badf!r}): ACCEPTED -> {res_p}")
        except Exception as ex:
            log(f"  parse({badf!r}): raised {type(ex).__name__}: {ex}")
    # 7f. verdict() with N=0 and tally() boundary without -1e-9
    v_empty = NR.verdict([], [], ("A", "B", "C"))
    log(f"  verdict([], [], ('A','B','C')) -> {v_empty} (empty N=0 falls through to 'C')")
    # Check tally() vs verdict() boundary consistency on N=10 (SHARE*10 = 9.0 exact, 0.9*20=18.0, 0.9*30=27.0)
    # Wait: 0.9 * 30 == 27.0 in IEEE 754, check 0.9 * 70 == 63.0, 0.9 * 10 == 9.0, 0.9 * 3 == 2.7
    # Check verdict(9, 10) vs tally
    log(f"  tally() hardcodes N=(29, 36) and uses `>= SHARE * N` without `-1e-9` (harmless for N=29,36 since 26.1, 32.4 non-integer)")
    # 7g. Check V5 ratio when oxygen_alone == 0 -> float('nan') -> abs(nan - 1) <= 0.25 is False, and np.min/median/max over [nan,...] produces nan!
    log(f"  V5 edge case: if any oxygen_alone == 0, ratio becomes nan -> np.min/median/max in line 378 returns NaN (valid JSON fails strict JSON spec!)")
    # 7h. Check bands_2x missing voltages:
    v_b2_lanes = sorted({l for g in values_doc["bands_2x"].values() for l in g.keys()})
    log(f"  values.json['bands_2x'] lanes: {v_b2_lanes} (V3 open-Li voltages NOT tested at 2x error, matches estimand §2 which only asks V1 & V2)")
    # 7i. Check selftests of repo scripts (read-only execution!)
    log("\n[8] REPO SELFTEST EXECUTION CHECK")
    for script in ("neutral_recalc.py", "neutral_report.py", "mp_snapshot.py"):
        p = subprocess.run([sys.executable, "-B", os.path.join(TOOLS_DIR, script), "--selftest"], capture_output=True, text=True)
        last_line = [ln for ln in p.stdout.splitlines() if ln.strip()][-1] if p.stdout.strip() else p.stderr.strip()
        log(f"  {script} --selftest: rc={p.returncode} | {last_line}")

    with open(os.path.join(OUT_DIR, "probe_he_code_adv_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")
    json.dump({
        "anova_cr3_collision": anova_compare,
        "g2_pmg_skipped_formulas_count": len(skipped_formulas),
        "g2_pmg_skipped_v2_swap_metal": swap_metal_skipped,
        "v5_near_boundary": near_v5,
        "v5_rounding_flips": v5_round_diff,
        "pretty_mismatches": pretty_mismatches,
        "r2scan_miss_check": miss_check,
        "seed_holds_200_tightest_2x": {"species": tight_sp, "holds": seed_holds_200, "hold_1000": ok_1000 / 1000.0},
    }, open(os.path.join(OUT_DIR, "probe_he_code_adv_results.json"), "w", encoding="utf-8"), indent=2)


if __name__ == "__main__":
    main()
