"""Independent audit for B (14-bed areas_read.json statistics & sample-size calculation)
and C (release registration v0.4 selection rule bias & Schubert 2026 experimental mismatch).
DEVELOPMENT_DATA_ONLY. Runs with NumPy + SciPy only; does not modify any target file.
"""
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

REPO = Path(__file__).resolve().parents[3]
AREAS_JSON = REPO / "docs" / "data" / "suyoung_3d_stage4_20261231" / "areas" / "areas_read.json"


def run_b_audit():
    print("=" * 72)
    print("B. STAGE 4 (14 BEDS) RECOMPUTATION & STATISTICAL AUDIT")
    print("=" * 72)
    data = json.loads(AREAS_JSON.read_text(encoding="utf-8"))
    print(f"Loaded {len(data)} beds: {list(data.keys())}\n")

    # B1. Recompute README table & 8c vs 12c ratios (BOTH boundary=0 and boundary=1.5!)
    print("[B1] Exact recomputation of 8c vs 12c (same shift [0,0] AND shift-averaged):")
    for seed in ("s101", "s202"):
        r8, r12 = data[f"{seed}_c8"], data[f"{seed}_c12"]
        dcov = (r12["coverage"] / r8["coverage"] - 1.0) * 100.0
        damse = (r12["area_um2"]["AM-SE"] / r8["area_um2"]["AM-SE"] - 1.0) * 100.0
        dsese = (r12["area_um2"]["SE-SE"] / r8["area_um2"]["SE-SE"] - 1.0) * 100.0
        damam = (r12["area_um2"]["AM-AM"] / r8["area_um2"]["AM-AM"] - 1.0) * 100.0
        print(f"  {seed} (c8 -> c12): cov={dcov:+.2f}%, AM-SE={damse:+.2f}%, SE-SE={dsese:+.2f}%, AM-AM={damam:+.2f}%")
        if r8["flow"] and r12["flow"]:
            for b_idx, b_lbl in ((0, "gb=0"), (1, "gb=1.5")):
                f8 = r8["flow"]["SE"][b_idx]
                f12 = r12["flow"]["SE"][b_idx]
                print(f"    SE ({b_lbl}): f_z {(f12['f_z']/f8['f_z']-1)*100:+.2f}%, f_z_inside {(f12['f_z_inside']/f8['f_z_inside']-1)*100:+.2f}%, f_z_inner {(f12['f_z_inner']/f8['f_z_inner']-1)*100:+.2f}%, f_x {(f12['f_x']/f8['f_x']-1)*100:+.2f}%, f_y {(f12['f_y']/f8['f_y']-1)*100:+.2f}%")

    # Also check s101_c8_xy vs s101_c12 AND s202_c8_xy vs s202_c12_xy AND c12 vs c14!
    print("\n  Check s202_c8_xy -> s202_c12_xy (same xy shift!) and s202_c12 -> s202_c14:")
    for a, b in [("s202_c8_xy", "s202_c12_xy"), ("s202_c8", "s202_c14"), ("s202_c12", "s202_c14"), ("s101_c8_xy", "s101_c12")]:
        ra, rb = data[a], data[b]
        f0a, f0b = ra["flow"]["SE"][0], rb["flow"]["SE"][0]
        f1a, f1b = ra["flow"]["SE"][1], rb["flow"]["SE"][1]
        print(f"  {a:12s} -> {b:12s}: cov={(rb['coverage']/ra['coverage']-1)*100:+.2f}%, f_z(0)={(f0b['f_z']/f0a['f_z']-1)*100:+.2f}%, f_z_in(0)={(f0b['f_z_inside']/f0a['f_z_inside']-1)*100:+.2f}%, f_z(1.5)={(f1b['f_z']/f1a['f_z']-1)*100:+.2f}%")

    # Check friction ratios and left_behind jump across grids
    print("\n  Check left_behind jump across grids & friction ratios:")
    for k in ("s101_c8", "s101_c8_xy", "s101_c12", "s101_c14", "s202_c8", "s202_c12", "s202_c14", "s202_c8_mu00", "s202_c8_am025", "s202_c8_slow"):
        r = data[k]
        print(f"    {k:14s}: left_behind={r['left_behind']:4d}, height={r['height_um']:.4f} um, cov={100*r['coverage']:.2f}%")
    r_base = data["s202_c8"]
    for alt in ("s202_c8_mu00", "s202_c8_am025", "s202_c8_slow"):
        ra = data[alt]
        print(f"  {alt} / s202_c8: f_z(0)={ra['flow']['SE'][0]['f_z']/r_base['flow']['SE'][0]['f_z']:.3f}x, f_z_in(0)={ra['flow']['SE'][0]['f_z_inside']/r_base['flow']['SE'][0]['f_z_inside']:.3f}x, f_z(1.5)={ra['flow']['SE'][1]['f_z']/r_base['flow']['SE'][1]['f_z']:.3f}x, SE-SE={ra['area_um2']['SE-SE']/r_base['area_um2']['SE-SE']:.3f}x")

    # Check s101 vs s202 ratios (same grid & shift!)
    print("\n  Check s101 vs s202 packing differences (same grid & shift):")
    for k1, k2 in [("s101_c8_xy", "s202_c8_xy"), ("s101_c12", "s202_c12")]:
        r1, r2 = data[k1], data[k2]
        for b_idx, b_lbl in ((0, "gb=0"), (1, "gb=1.5")):
            f1, f2 = r1["flow"]["SE"][b_idx], r2["flow"]["SE"][b_idx]
            mean1 = (f1["f_z"] + f1["f_x"] + f1["f_y"]) / 3.0
            mean2 = (f2["f_z"] + f2["f_x"] + f2["f_y"]) / 3.0
            print(f"    {k1} / {k2} ({b_lbl}): f_z={f1['f_z']/f2['f_z']:.3f}x, f_z_in={f1['f_z_inside']/f2['f_z_inside']:.3f}x, f_x={f1['f_x']/f2['f_x']:.3f}x, f_y={f1['f_y']/f2['f_y']:.3f}x, mean3={mean1/mean2:.3f}x, SE-SE(202/101)={r2['area_um2']['SE-SE']/r1['area_um2']['SE-SE']:.3f}x")

    # B2. Statistical audit of the claim: "이온 전도도 +10.8% 는 격자의 몫이라고 말하지 못한다"
    print("\n[B2] Statistical audit of 8c (4 shifts) vs 12c (2 shifts) on s202:")
    s8_keys = ["s202_c8", "s202_c8_x", "s202_c8_y", "s202_c8_xy"]
    s12_keys = ["s202_c12", "s202_c12_xy"]
    for b_idx, b_lbl in ((0, "gb=0.0"), (1, "gb=1.5")):
        for metric in ("f_z", "f_z_inside", "f_x", "f_y", "mean3"):
            def get_v(k):
                d = data[k]["flow"]["SE"][b_idx]
                return (d["f_z"] + d["f_x"] + d["f_y"]) / 3.0 if metric == "mean3" else d[metric]
            v8 = np.array([get_v(k) for k in s8_keys])
            v12 = np.array([get_v(k) for k in s12_keys])
            m8, sd8_s, sd8_p = v8.mean(), v8.std(ddof=1), v8.std(ddof=0)
            m12, sd12_s = v12.mean(), v12.std(ddof=1)
            rel_diff = (m12 / m8 - 1.0) * 100.0
            # Two-sample Welch t-test & pooled t-test (df = 4)
            t_pool, p_pool = stats.ttest_ind(v12, v8, equal_var=True)
            t_welch, p_welch = stats.ttest_ind(v12, v8, equal_var=False)
            # 95% CI on (m12 - m8) / m8 using pooled SE (df=4, t_crit=2.776)
            sp = math.sqrt(((len(v8) - 1) * v8.var(ddof=1) + (len(v12) - 1) * v12.var(ddof=1)) / (len(v8) + len(v12) - 2))
            se_diff = sp * math.sqrt(1.0 / len(v8) + 1.0 / len(v12))
            ci_half = stats.t.ppf(0.975, df=len(v8) + len(v12) - 2) * se_diff / m8 * 100.0
            # Paired comparison on the TWO matched shifts ([0,0] and [0.5,0.5]):
            d_pair = np.array([get_v("s202_c12") / get_v("s202_c8") - 1.0, get_v("s202_c12_xy") / get_v("s202_c8_xy") - 1.0]) * 100.0
            print(f"  {b_lbl} {metric:10s}: 8c mean={m8:.5f} (sd_n-1={sd8_s/m8*100:.2f}%, sd_n={sd8_p/m8*100:.2f}%), 12c mean={m12:.5f} (sd_n-1={sd12_s/m12*100:.2f}%)")
            print(f"     mean diff={rel_diff:+.2f}% +/- {ci_half:.2f}% (95% CI, df=4; p_pool={p_pool:.3f}), paired(00,xy)=({d_pair[0]:+.2f}%, {d_pair[1]:+.2f}%), c14={get_v('s202_c14'):.5f} ({(get_v('s202_c14')/m8-1)*100:+.2f}%)")

    # B3. Sample size calculation for +-10% precision on composition mean ionic conductivity!
    print("\n[B3] Packing sample-size N needed for +/-10% precision on composition mean f_z (95% CI & 80% CI):")
    # Two packings (s101 vs s202) differ by 1.18x (8c_xy) to 1.33x (12c) on f_z (gb=0),
    # and on gb=1.5: 1.13x (8c_xy) to 1.37x (12c)!
    # Estimate between-packing CV from 2 observations (x1, x2):
    # Sample SD = |x1 - x2| / sqrt(2), mean = (x1 + x2)/2, CV_sample = sqrt(2) * |r - 1| / (r + 1)
    # Note: for n=2, E[s] = sqrt(2/pi) * sigma = 0.7979 * sigma, so unbiased sigma_hat = s / 0.7979 = |x1 - x2| * sqrt(pi)/2 / sqrt(2) = 0.8862 * |x1 - x2|!
    print("  Ratio r = s101/s202 | CV_raw(ddof=1) | CV_unbiased(c4) | N(95% CI +/-10%) | N(90% CI +/-10%) | N(SE <= 5%) | N(SE <= 10%)")
    for label, r in [("8c_xy f_z (gb=0)", data["s101_c8_xy"]["flow"]["SE"][0]["f_z"] / data["s202_c8_xy"]["flow"]["SE"][0]["f_z"]),
                     ("12c   f_z (gb=0)", data["s101_c12"]["flow"]["SE"][0]["f_z"] / data["s202_c12"]["flow"]["SE"][0]["f_z"]),
                     ("12c   f_z_in (gb=0)", data["s101_c12"]["flow"]["SE"][0]["f_z_inside"] / data["s202_c12"]["flow"]["SE"][0]["f_z_inside"]),
                     ("12c   f_z (gb=1.5)", data["s101_c12"]["flow"]["SE"][1]["f_z"] / data["s202_c12"]["flow"]["SE"][1]["f_z"]),
                     ("12c   mean3 (gb=0)", ((data["s101_c12"]["flow"]["SE"][0]["f_z"]+data["s101_c12"]["flow"]["SE"][0]["f_x"]+data["s101_c12"]["flow"]["SE"][0]["f_y"]) /
                                             (data["s202_c12"]["flow"]["SE"][0]["f_z"]+data["s202_c12"]["flow"]["SE"][0]["f_x"]+data["s202_c12"]["flow"]["SE"][0]["f_y"])) ),
                     ("conservative CV=15%", None), ("conservative CV=20%", None)]:
        if r is not None:
            cv_raw = math.sqrt(2.0) * abs(r - 1.0) / (r + 1.0)
            cv_unb = cv_raw / math.sqrt(2.0 / math.pi)
        else:
            cv_raw = float(label.split("=")[1].rstrip("%)")) / 100.0
            cv_unb = cv_raw
        # Solve smallest integer N such that t_{0.975, N-1} * cv / sqrt(N) <= 0.10
        def min_n(cv, alpha, half=0.10):
            for N in range(2, 500):
                if stats.t.ppf(1.0 - alpha / 2.0, df=N - 1) * cv / math.sqrt(N) <= half:
                    return N
            return 500
        n95 = min_n(cv_unb, 0.05, 0.10)
        n90 = min_n(cv_unb, 0.10, 0.10)
        nse5 = math.ceil((cv_unb / 0.05) ** 2)
        nse10 = math.ceil((cv_unb / 0.10) ** 2)
        r_str = f"{r:.3f}x" if r is not None else "  —   "
        print(f"  {label:20s} {r_str} | {cv_raw*100:6.2f}%        | {cv_unb*100:6.2f}%         | {n95:16d} | {n90:16d} | {nse5:11d} | {nse10:12d}")
    # Also compute what 95% CI half-width N=8 packings actually gives!
    print("\n  With Stage 4's N=8 packings (t_{0.975,7} = 2.365), 95% CI half-width:")
    for cv in (0.12, 0.15, 0.18, 0.20, 0.25):
        hw = stats.t.ppf(0.975, df=7) * cv / math.sqrt(8) * 100.0
        print(f"    CV = {cv*100:4.1f}% -> 95% CI half-width at N=8 is +/-{hw:.1f}% (1-SE = +/-{cv/math.sqrt(8)*100:.1f}%)")


def run_c_audit():
    print("\n" + "=" * 72)
    print("C. RELEASE ADHESION SELECTION RULE (v0.4) & SCHUBERT 2026 MISMATCH AUDIT")
    print("=" * 72)

    # C1. Exact decision-surface audit of v0.4 selection rule (HOLD #4 test!)
    # Rule v0.4:
    #   Arms in order of parsimony: 0 = none, 1 = se_only, 2 = all_tied
    #   Step 1: candidates = {arm : 0.90 <= f50[arm] <= 1.15}
    #   Step 2: for each cand, d(arm) = distance of f3[arm] from [0.58, 0.86] (0 if inside)
    #   Step 3: pick arm with smallest d; if another candidate is within 0.10 of d_min, pick fewest assumptions (none -> se_only -> all_tied)
    def pick_v04(f50, f3):
        names = ["none", "se_only", "all_tied"]
        cands = [i for i in range(3) if 0.90 <= f50[i] <= 1.15]
        if not cands:
            return "NONE_IN_50MPa_BAND"
        if len(cands) == 1:
            return names[cands[0]]
        def dist(v):
            if v < 0.58:
                return 0.58 - v
            if v > 0.86:
                return v - 0.86
            return 0.0
        ds = {i: dist(f3[i]) for i in cands}
        d_min = min(ds.values())
        tied = [i for i in cands if ds[i] <= d_min + 0.10 + 1e-12]
        return names[min(tied)]

    print("\n[C1] Decision-surface audit of v0.4 rule:")
    # Crucial check 1: Suppose ALL THREE pass 50 MPa (0.90..1.15), AND suppose `se_only` and `all_tied` are unbreakable
    # so f3[se_only] >= 0.95 (actually 0.98 in 4.6-layer bed, 1.07 in 2-layer bed) and f3[all_tied] >= 0.95.
    # When can `se_only` or `all_tied` EVER beat `none`?!
    print("  Case A: All 3 pass 50 MPa (0.90..1.15); physical domain f3[se_only] in [0.95, 1.10], f3[all_tied] in [0.95, 1.05]:")
    # If f3[se_only] = 0.98 -> d(se_only) = 0.98 - 0.86 = 0.12!
    # Then `none` wins whenever d(none) <= d(se_only) + 0.10 = 0.22 -> i.e. whenever f3[none] in [0.58 - 0.22, 0.86 + 0.22] = [0.36, 1.08]!!
    for f3_se in (0.95, 0.98, 1.00, 1.05):
        d_se = max(0.0, f3_se - 0.86)
        lo_win = 0.58 - (d_se + 0.10)
        hi_win = 0.86 + (d_se + 0.10)
        # Check extreme outcomes where se_only CAN win!
        wins_se_lo = pick_v04([0.97, 1.01, 1.00], [lo_win - 0.01, f3_se, 1.00])
        wins_none_at_edge = pick_v04([0.97, 1.01, 1.00], [lo_win + 0.01, f3_se, 1.00])
        print(f"    If f3[se_only]={f3_se:.2f} (d={d_se:.2f}): `none` wins for ALL f3[none] in [{lo_win:.2f}, {hi_win:.2f}]! (at {lo_win-0.01:.2f} -> {wins_se_lo}, at {lo_win+0.01:.2f} -> {wins_none_at_edge})")

    # Crucial check 2: What if f50[none] < 0.90 (like in the 2-layer bed where f50[none] ~ 0.65!)?
    print("\n  Case B: Does the rule pick `none` REGARDLESS of outcome (HOLD #4 strict test)?")
    test_outcomes = [
        ("2-layer small-bed-like (none drops at 50 MPa)", [0.65, 1.01, 1.00], [0.50, 1.07, 0.98]),
        ("4.6-layer-like + moderate drop of none at 3 MPa", [0.97, 1.01, 1.00], [0.65, 0.98, 0.98]),
        ("4.6-layer-like + severe collapse of none at 3 MPa (0.30)", [0.97, 1.01, 1.00], [0.30, 0.98, 0.98]),
        ("4.6-layer-like + severe collapse of none at 3 MPa (0.40, BELOW exp 0.58 by 0.18!)", [0.97, 1.01, 1.00], [0.40, 0.98, 0.98]),
        ("4.6-layer-like + none stays high (1.05 > se_only 0.98)", [0.97, 1.01, 1.00], [1.05, 0.98, 0.98]),
        ("none=0.90, se_only=1.01, all=1.00; f3=(0.50, 0.95, 0.95)", [0.90, 1.01, 1.00], [0.50, 0.95, 0.95]),
        ("f3[se_only]=0.86 (in band!), f3[none]=0.50 (OUTSIDE band by 0.08!)", [0.97, 1.01, 1.00], [0.50, 0.86, 0.98]),
    ]
    for desc, f50, f3 in test_outcomes:
        print(f"    {desc:76s} -> {pick_v04(f50, f3)}")

    # Crucial check 3: Look at the HUGE effective acceptance window of `none`:
    # Even if `se_only` hits the EXACT experimental range (d=0), `none` still beats it for any f3[none] in [0.48, 0.96] (a 0.48-wide window!).
    # And because `se_only` is UNBREAKABLE (f3[se_only] ~ 0.98 -> d = 0.12), `none` beats `se_only` for ALL f3[none] in [0.36, 1.08] (a 0.72-wide window!!)!
    # Even when f3[none] = 0.40 (far BELOW experiment 0.58-0.86, worse error d=0.18 than se_only's d=0.12!), the +0.10 tie-break gives it to `none`!
    print("\n  Summary of effective winning band for `none` (when f50[none] in [0.90, 1.15]):")
    print("    - Even if se_only hits exp band (d=0): `none` wins for f3[none] in [0.48, 0.96] (width 0.48)")
    print("    - For realistic unbreakable se_only (f3=0.98, d=0.12): `none` wins for f3[none] in [0.36, 1.08] (width 0.72!)")
    print("    - Even when `none` is STRICTLY WORSE than `se_only` (e.g. f3[none]=0.40, d=0.18 > d[se_only]=0.12), `none` STILL wins!")

    # C2. Quantify Schubert 2026 constant-thickness bias!
    print("\n[C2] Quantifying Schubert 2026 constant-thickness bias on unloading ratio (375 -> 2 MPa):")
    # In Schubert 2026 (litdb L36): sigma_app = L_const / (R * A), while true sigma = L(P) / (R * A).
    # Therefore: sigma_true(2 MPa) / sigma_true(375 MPa) = [sigma_app(2 MPa) / sigma_app(375 MPa)] * [L(2 MPa) / L(375 MPa)]!
    # Unloading springback L(2)/L(375) > 1 (in our simulation: 2.3% for se_tied to 7% for none; in Schubert 2->375 MPa reload thickness changed by 10-21%, mean 16%, so L(2)/L(375) ~ 1.03..1.19!)
    for sb in (0.02, 0.05, 0.10, 0.16):
        lo_true = 0.58 * (1.0 + sb)
        hi_true = 0.86 * (1.0 + sb)
        print(f"    If unloading springback L(2)/L(375) = +{sb*100:4.1f}%: true conductivity band = [{lo_true:.3f}, {hi_true:.3f}] (vs apparent [0.580, 0.860])")
    # Also note: Schubert 2026 L188-190 range 0.58-0.86 spans 4 SE particle sizes (SE-L, SE-M, SE-S, SE-WM), where SE-S (closest to 1 um!) is 0.86 and SE-WM (wet-milled) is 0.58!


if __name__ == "__main__":
    run_b_audit()
    run_c_audit()
