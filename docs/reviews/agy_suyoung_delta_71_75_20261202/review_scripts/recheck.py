"""Independent read-only re-check of c2a7cce96 / 6455cb13d (suyoung #71-#75).

Run: python3 -I recheck.py <dir_new_curves> <dir_old_curves>
Writes JSON to stdout.  No repo writes.
"""
import csv
import json
import math
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path


def load(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        d = {}
        for k, v in r.items():
            if k == "phase":
                d[k] = v
            elif v is None or v == "":
                d[k] = None
            else:
                d[k] = float(v)
        d.setdefault("phase", "load")
        out.append(d)
    return out


def interpolate(x, axis, samples):
    j = bisect_left(axis, x)
    if j < len(axis) and axis[j] == x:
        return samples[j][1]
    if j == 0 or j == len(axis):
        raise ValueError("extrapolation forbidden")
    x0, y0 = samples[j - 1]
    x1, y1 = samples[j]
    return y0 + (y1 - y0) * ((x - x0) / (x1 - x0))


def validate(samples, x0):
    if len(samples) < 2 or samples[0][0] != x0:
        raise ValueError("curve must start at x0 (%r vs %r)" % (samples[0][0], x0))
    prev = -math.inf
    for x, p in samples:
        if not (math.isfinite(x) and x > prev and math.isfinite(p) and p >= 0):
            raise ValueError(f"invalid sample x={x!r} p={p!r} prev={prev!r}")
        prev = x


def compare(coarse, fine, x0=0.0, end=None):
    validate(coarse, x0)
    validate(fine, x0)
    a = [x for x, _ in coarse]
    b = [x for x, _ in fine]
    natural_end = min(a[-1], b[-1])
    if end is None:
        end = natural_end
    if end > natural_end:
        raise ValueError("window beyond common support")
    ac, bc = bisect_right(a, end), bisect_right(b, end)
    knots = sorted(set(a[:ac]).union(b[:bc]))
    end_native = knots[-1] == end
    if not end_native:
        knots.append(end)
    refs = [interpolate(x, b, fine) for x in knots]
    diffs = [interpolate(x, a, coarse) - r for x, r in zip(knots, refs)]
    pk = max(range(len(knots)), key=lambda i: abs(refs[i]))
    ek = max(range(len(knots)), key=lambda i: abs(diffs[i]))
    D = abs(refs[pk])
    N = abs(diffs[ek])
    above = sum(1 for d in diffs if 20 * abs(d) > D)
    return {
        "support": [x0, end], "end_native": end_native, "natural_end": natural_end,
        "coarse_end": a[-1], "fine_end": b[-1],
        "n_knots": len(knots), "N_MPa": N, "D_MPa": D, "ratio_pct": 100 * N / D,
        "within_5pct": 20 * N <= D, "x_worst": knots[ek],
        "coarse_at_worst": refs[ek] + diffs[ek], "fine_at_worst": refs[ek],
        "x_peak_fine": knots[pk], "knots_above_limit": above,
    }


def series(rows, xkey, ykey="P_floor_MPa", phase="load"):
    return [(r[xkey], r[ykey]) for r in rows if phase is None or r.get("phase", "load") == phase]


def first_reach(rows, phi_t, key="P_floor_MPa", phase="load"):
    prev = None
    for r in rows:
        if phase is not None and r.get("phase", "load") != phase:
            continue
        if r["phi_m"] >= phi_t:
            if r["phi_m"] == phi_t or prev is None:
                return r[key], r["u_m"], "exact"
            f = (phi_t - prev["phi_m"]) / (r["phi_m"] - prev["phi_m"])
            return prev[key] + f * (r[key] - prev[key]), prev["u_m"] + f * (r["u_m"] - prev["u_m"]), "interp"
        prev = r
    return None, None, "not_reached"


def phi_at_u(rows, u):
    s = [(r["u_m"], r["phi_m"]) for r in rows if r.get("phase", "load") == "load"]
    ax = [x for x, _ in s]
    return interpolate(u, ax, s)


def main():
    NEW = Path(sys.argv[1])
    OLD = Path(sys.argv[2])
    r71 = load(NEW / "curve_run71_7x7_m20_load_unload.csv")
    r71u = load(NEW / "curve_run71U_7x7_m20_unload_hht30.csv")
    r72 = load(NEW / "curve_run72_7x7_m26_c1e6.csv")
    r73 = load(NEW / "curve_run73_7x7_m26_c1e5_nl35.csv")
    r74 = load(NEW / "curve_run74_7x7_m26_hht30_trim1.csv")
    r55 = load(OLD / "curve_run55_2x2_m26_v001.csv")
    r66 = load(OLD / "curve_run66_7x7_m20_v001_trim1.csv")
    r61 = load(OLD / "curve_run61_7x7_m13_qs.csv")
    for rr in (r55, r66, r61):
        for r in rr:
            r["phase"] = "load"
            if r["u_m"] == 0.0:
                r["u_m"] = 0.0  # normalise -0.0
    for rr in (r71, r71u, r72, r73, r74):
        for r in rr:
            if r["u_m"] == 0.0:
                r["u_m"] = 0.0
    res = {}
    load71 = [r for r in r71 if r["phase"] == "load"]
    unl71 = [r for r in r71 if r["phase"] == "unload"]
    load71u = [r for r in r71u if r["phase"] == "load"]
    unl71u = [r for r in r71u if r["phase"] == "unload"]
    pk = max(load71, key=lambda r: r["u_m"])

    # ---- P1-1 diagnostics
    res["P1_1"] = {
        "peak_row": {k: pk[k] for k in ("time_s", "u_m", "phi_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct", "LR_asym_pct", "max_pen_um")},
        "n_load": len(load71), "n_unload": len(unl71),
        "max_pen_load": max(r["max_pen_um"] for r in load71),
        "u_at_max_pen_load_mm": 1e3 * max(load71, key=lambda r: r["max_pen_um"])["u_m"],
        "n_load_pen_gt_0p1": sum(1 for r in load71 if r["max_pen_um"] > 0.1),
        "n_load_pen_ge_0p1": sum(1 for r in load71 if r["max_pen_um"] >= 0.1),
        "max_pen_unload": max(r["max_pen_um"] for r in unl71),
        "max_TB_load_phi_ge_0p90": max(r["TB_asym_pct"] for r in load71 if r["phi_m"] >= 0.90),
        "max_LR_load_u_gt_2mm": max(r["LR_asym_pct"] for r in load71 if r["u_m"] > 0.002),
    }
    # ---- P1-2 P_floor max / end per run (load branch)
    p12 = {}
    for name, rr in (("71", r71), ("71U", r71u), ("72", r72), ("73", r73), ("74", r74)):
        lr = [r for r in rr if r["phase"] == "load"]
        m = max(lr, key=lambda r: r["u_m"])
        pm = max(lr, key=lambda r: r["P_floor_MPa"])
        p12[name] = {"u_peak_mm": 1e3 * m["u_m"], "phi_peak": m["phi_m"], "P_end_load": m["P_floor_MPa"],
                     "P_max_load": pm["P_floor_MPa"], "u_at_Pmax_mm": 1e3 * pm["u_m"],
                     "idx_Pmax_from_end": len(lr) - 1 - lr.index(pm),
                     "TB_at_Pmax": pm["TB_asym_pct"], "LR_at_Pmax": pm["LR_asym_pct"],
                     "n_load": len(lr), "last_row": {k: lr[-1][k] for k in ("time_s", "u_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct", "LR_asym_pct", "max_pen_um")}}
    res["P1_2"] = p12
    # ---- P1-3 #71U inheritance
    same = 0
    for a, b in zip(r71, r71u):
        if a == b:
            same += 1
        else:
            break
    res["P1_3"] = {"identical_leading_rows": same, "rows71": len(r71), "rows71U": len(r71u),
                   "first_diff_row_71": r71[same] if same < len(r71) else None,
                   "first_diff_row_71U": r71u[same] if same < len(r71u) else None,
                   "load_rows_identical": all(a == b for a, b in zip(load71, load71u)) and len(load71) == len(load71u),
                   "71U_last": r71u[-1], "71_last": r71[-1], "71_prev": r71[-2]}
    # ---- P2-1 unload TB trajectory
    res["P2_1"] = {
        "unload71": [(round(r["time_s"], 10), round(1e3 * r["u_m"], 5), r["P_floor_MPa"], r["P_lid_MPa"], r["TB_asym_pct"], r["LR_asym_pct"]) for r in unl71],
        "unload71U": [(round(r["time_s"], 10), round(1e3 * r["u_m"], 5), r["P_floor_MPa"], r["P_lid_MPa"], r["TB_asym_pct"], r["LR_asym_pct"]) for r in unl71u],
        "delta_u_mm": 1e3 * (pk["u_m"] - r71[-1]["u_m"]),
    }
    # ---- P2-2 LR patterns end of #72-#74
    tails = {}
    for name, rr in (("72", r72), ("73", r73), ("74", r74)):
        lr = [r for r in rr if r["phase"] == "load"]
        tails[name] = [(round(r["time_s"], 10), round(1e3 * r["u_m"], 6), r["P_floor_MPa"], r["TB_asym_pct"], r["LR_asym_pct"]) for r in lr[-30:]]
    res["P2_2_tails"] = tails
    # ---- P2-3 windows #71 vs #72 + pointwise rel diff
    s71u = series(r71, "u_m")
    s72 = series(r72, "u_m")
    s73 = series(r73, "u_m")
    s74 = series(r74, "u_m")
    win = {}
    for e in (0.020, 0.021, 0.021879, 0.022, 0.027132, None):
        c = compare(s71u, s72, end=e)
        win[str(e)] = {k: c[k] for k in ("n_knots", "N_MPa", "D_MPa", "ratio_pct", "x_worst", "end_native")}
    res["P2_3_71v72_windows"] = win
    c = compare(s72, s73, end=0.022)
    res["P2_3_72v73_0_22"] = {k: c[k] for k in ("n_knots", "N_MPa", "D_MPa", "ratio_pct", "x_worst")}
    c = compare(s72, s73, end=0.021879)
    res["P2_3_72v73_0_21879"] = {k: c[k] for k in ("n_knots", "N_MPa", "D_MPa", "ratio_pct", "x_worst")}
    # pointwise relative (P72 - P71)/P71 on u in [18, 25] mm using union knots
    a = [x for x, _ in s71u]
    b = [x for x, _ in s72]
    knots = sorted(set(x for x in a if 0.018 <= x <= 0.025) | set(x for x in b if 0.018 <= x <= 0.025))
    rel = [(1e3 * x, 100 * (interpolate(x, b, s72) / interpolate(x, a, s71u) - 1)) for x in knots]
    res["P2_3_pointwise_18_25"] = {"min": min(rel, key=lambda t: t[1]), "max": max(rel, key=lambda t: t[1]), "n": len(rel)}
    # where is 22.0 vs 21.879 native?
    res["P2_3_native_near_22"] = {"71": [1e3 * x for x in a if 0.0215 <= x <= 0.0225], "72": [1e3 * x for x in b if 0.0215 <= x <= 0.0225]}
    # ---- full pair recount (n_samples)
    pairs = {}
    s71p = series(r71, "phi_m")
    s55p = series(r55, "phi_m")
    s66u = series(r66, "u_m")
    pairs["71v55_phi_full"] = compare(s71p, s55p, x0=0.78)
    pairs["71v55_phi_078_084"] = compare(s71p, s55p, x0=0.78, end=0.84)
    pairs["71v66"] = compare(s71u, s66u)
    pairs["71v72_full"] = compare(s71u, s72)
    pairs["71v72_27132"] = compare(s71u, s72, end=0.027132)
    pairs["71v72_21879"] = compare(s71u, s72, end=0.021879)
    pairs["71v73"] = compare(s71u, s73)
    pairs["71v74"] = compare(s71u, s74)
    pairs["74v72"] = compare(s74, s72)
    pairs["72v74_swap"] = compare(s72, s74)
    res["pairs"] = {k: {kk: v[kk] for kk in ("support", "n_knots", "N_MPa", "D_MPa", "ratio_pct", "within_5pct", "x_worst", "coarse_at_worst", "fine_at_worst", "end_native", "knots_above_limit")} for k, v in pairs.items()}
    # duplicate u check per curve on load branch
    dups = {}
    for name, rr in (("71", r71), ("71U", r71u), ("72", r72), ("73", r73), ("74", r74), ("55", r55), ("66", r66)):
        lr = [r["u_m"] for r in rr if r["phase"] == "load"]
        dups[name] = {"n": len(lr), "n_unique": len(set(lr)), "strictly_increasing": all(y > x for x, y in zip(lr, lr[1:]))}
    res["dup_check"] = dups
    # ---- targets
    tg = {}
    for t in (0.84, 0.90, 0.95):
        tg[str(t)] = {"71": first_reach(r71, t), "71U": first_reach(r71u, t), "55": first_reach(r55, t)}
    res["targets"] = tg
    # ---- #75 consistency
    v = 0.0005 / 0.0250432152
    res["n75"] = {
        "v_m_per_s_from_curve": v,
        "u_from_t_0p355572_mm": 1e3 * v * 0.355572,
        "phi_at_u_7p0992_from72": phi_at_u(r72, 0.0070992),
        "phi_at_u_7p0992_from71": phi_at_u(r71, 0.0070992),
        "phi_at_u_7p137_from71": phi_at_u(r71, 0.007137),
        "u_at_phi_0p84_from71_mm": 1e3 * first_reach(r71, 0.84, key="u_m")[0],
        "phi_same_u_71_vs_72_first40": all(abs(x["phi_m"] - y["phi_m"]) < 1e-12 for x, y in zip(r71[:30], r72[:30]) if x["u_m"] == y["u_m"]),
        "P72_at_7p0992": interpolate(0.0070992, b, s72),
        "P71_at_7p0992": interpolate(0.0070992, a, s71u),
    }
    # phi(u) consistency: compare phi at equal u between 71 and 72 / 74 all rows
    def phi_map(rr):
        return {r["u_m"]: r["phi_m"] for r in rr if r["phase"] == "load"}
    m71, m72, m74, m73 = phi_map(r71), phi_map(r72), phi_map(r74), phi_map(r73)
    common = set(m71) & set(m72)
    res["n75"]["phi_equal_at_common_u_71_72"] = {"n_common": len(common), "max_abs": max(abs(m71[u] - m72[u]) for u in common)}
    # Is phi a smooth geometric function of u? check phi from 72 vs 74 at native u of 74 via interpolation
    res["n75"]["phi_interp_diff_74_vs_72"] = max(abs(phi_at_u(r72, u) - m74[u]) for u in m74 if 0 < u < 0.0223)
    # #61 QS time relation is not available (no time column).
    json.dump(res, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main()
