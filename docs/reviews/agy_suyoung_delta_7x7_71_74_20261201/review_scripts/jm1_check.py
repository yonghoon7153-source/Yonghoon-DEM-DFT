"""Independent read-only recomputation of the #71-#74 claims (rule.json J-M1 semantics)."""
import csv
import json
import math
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path

NEW = Path(__file__).resolve().parents[2] / ("moose_49disk_7x7_load_unload_20261201")
OLD = Path(__file__).resolve().parents[2] / ("moose_49disk_7x7_20261201")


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
        raise ValueError("curve must start at x0")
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
    if knots[-1] != end:
        # rule: endpoints included (interpolated)
        knots.append(end)
    refs = [interpolate(x, b, fine) for x in knots]
    diffs = [interpolate(x, a, coarse) - r for x, r in zip(knots, refs)]
    pk = max(range(len(knots)), key=lambda i: abs(refs[i]))
    ek = max(range(len(knots)), key=lambda i: abs(diffs[i]))
    D = abs(refs[pk])
    N = abs(diffs[ek])
    above = sum(1 for d in diffs if 20 * abs(d) > D)
    return {
        "support": [x0, end], "natural_end": natural_end, "coarse_end": a[-1], "fine_end": b[-1],
        "n_knots": len(knots), "N_MPa": N, "D_MPa": D, "ratio_pct": 100 * N / D,
        "within_5pct": 20 * N <= D, "x_worst": knots[ek],
        "coarse_at_worst": refs[ek] + diffs[ek], "fine_at_worst": refs[ek],
        "x_peak_fine": knots[pk], "knots_above_limit": above,
    }


def series(rows, xkey, ykey="P_floor_MPa", phase="load"):
    s = []
    for r in rows:
        if phase is not None and r.get("phase", "load") != phase:
            continue
        s.append((r[xkey], r[ykey]))
    return s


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


def main():
    r71 = load(NEW / "curve_run71_7x7_m20_load_unload.csv")
    r71u = load(NEW / "curve_run71U_7x7_m20_unload_hht30.csv")
    r72 = load(NEW / "curve_run72_7x7_m26_c1e6.csv")
    r73 = load(NEW / "curve_run73_7x7_m26_c1e5_nl35.csv")
    r74 = load(NEW / "curve_run74_7x7_m26_hht30_trim1.csv")
    r55 = load(OLD / "curve_run55_2x2_m26_v001.csv")
    r66 = load(OLD / "curve_run66_7x7_m20_v001_trim1.csv")
    for r in r55 + r66:
        r["phase"] = "load"
    res = {}

    # --- Claim 1: #71 peak and target pressures vs #55
    load71 = [r for r in r71 if r["phase"] == "load"]
    unl71 = [r for r in r71 if r["phase"] == "unload"]
    pk = max(load71, key=lambda r: r["u_m"])
    res["c1_peak71"] = {"u_mm": pk["u_m"] * 1e3, "phi": pk["phi_m"], "P_floor": pk["P_floor_MPa"],
                        "P_lid": pk["P_lid_MPa"], "TB": pk["TB_asym_pct"], "LR": pk["LR_asym_pct"],
                        "max_pen": pk["max_pen_um"], "n_load": len(load71), "n_unload": len(unl71)}
    c1 = {}
    for t in (0.84, 0.90, 0.95):
        a = first_reach(r71, t)
        b = first_reach(r55, t)
        c1[str(t)] = {"P71": a, "P55": b, "diff_pct_rel55": 100 * (a[0] - b[0]) / b[0]}
    res["c1_targets"] = c1

    # --- Claim 2: cross-size J-M1 on phi axis
    s71p = series(r71, "phi_m")
    s55p = series(r55, "phi_m")
    res["c2_full"] = compare(s71p, s55p, x0=0.78)
    res["c2_078_084"] = compare(s71p, s55p, x0=0.78, end=0.84)
    # also #71 vs #55 on u-axis (rule.json coordinate) for information
    # --- Claim 3: #71 vs #66 on u
    s71u = series(r71, "u_m")
    s66u = series(r66, "u_m")
    res["c3_71_vs_66"] = compare(s71u, s66u, x0=0.0)
    # u-grid identity check
    u71 = [x for x, _ in s71u]
    u66 = [x for x, _ in s66u]
    common = sorted(set(u71) & set(u66))
    res["c3_u_grid"] = {"n71_load": len(u71), "n66": len(u66), "n_shared_exact_u": len(common)}
    # pointwise comparison at shared u
    diffs = []
    d66 = dict(s66u)
    d71 = dict(s71u)
    for x in common:
        diffs.append((abs(d71[x] - d66[x]), x, d71[x], d66[x]))
    diffs.sort(reverse=True)
    res["c3_shared_top"] = diffs[:3]
    # first index where u grids diverge
    first_div = None
    for i, (x, y) in enumerate(zip(u71, u66)):
        if x != y:
            first_div = (i, x, y)
            break
    res["c3_first_u_divergence"] = first_div

    # --- Claim 4: unload
    last71 = r71[-1]
    last71u = r71u[-1]
    res["c4"] = {
        "71_end": {k: last71[k] for k in ("time_s", "u_m", "phi_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct", "LR_asym_pct", "max_pen_um")},
        "71_prev": {k: r71[-2][k] for k in ("time_s", "u_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct")},
        "71U_end": {k: last71u[k] for k in ("time_s", "u_m", "phi_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct", "LR_asym_pct", "max_pen_um")},
        "71U_prev": {k: r71u[-2][k] for k in ("time_s", "u_m", "P_floor_MPa", "P_lid_MPa", "TB_asym_pct")},
        "delta_u_mm": (pk["u_m"] - last71["u_m"]) * 1e3,
        "dt_last": last71["time_s"] - r71[-2]["time_s"],
        "dt_prev": r71[-2]["time_s"] - r71[-3]["time_s"],
    }
    same = 0
    for a, b in zip(r71, r71u):
        if a == b:
            same += 1
        else:
            break
    res["c4_identical_leading_rows"] = {"identical_rows": same, "total_rows": len(r71)}
    # unload min P_floor, unload monotonic?
    res["c4_unload_rows"] = [(r["time_s"], r["u_m"] * 1e3, r["P_floor_MPa"], r["P_lid_MPa"], r["TB_asym_pct"], r["LR_asym_pct"], r["max_pen_um"]) for r in unl71]

    # --- Claim 5: #72-#74 ends
    c5 = {}
    for name, rr in (("72", r72), ("73", r73), ("74", r74)):
        lr = [r for r in rr if r["phase"] == "load"]
        m = max(lr, key=lambda r: r["u_m"])
        pmax = max(lr, key=lambda r: r["P_floor_MPa"])
        c5[name] = {"u_max_mm": m["u_m"] * 1e3, "phi_max": m["phi_m"], "P_floor_end": m["P_floor_MPa"],
                    "P_floor_max": pmax["P_floor_MPa"], "u_at_Pmax_mm": pmax["u_m"] * 1e3,
                    "TB_end": m["TB_asym_pct"], "LR_end": m["LR_asym_pct"], "pen_end": m["max_pen_um"],
                    "n": len(lr), "t_end": m["time_s"],
                    "max_pen_all": max(r["max_pen_um"] for r in lr),
                    "max_LR_all": max(r["LR_asym_pct"] for r in lr if r["u_m"] > 0.002),
                    }
    res["c5"] = c5

    # --- Claim 6: #71 vs #72 etc on u
    s72 = series(r72, "u_m")
    s73 = series(r73, "u_m")
    s74 = series(r74, "u_m")
    res["c6_71v72_full"] = compare(s71u, s72)
    res["c6_71v72_27132"] = compare(s71u, s72, end=0.027132)
    # find native #72 samples around 27.13 / 27.5 mm
    u72 = [x for x, _ in s72]
    j = bisect_right(u72, 0.0275)
    res["c6_72_samples_near_27p5"] = u72[max(0, j - 3): j + 2]
    res["c6_71v72_at_27p5_interp"] = compare(s71u, s72, end=0.0275)
    res["c6_71v73"] = compare(s71u, s73)
    res["c6_71v74"] = compare(s71u, s74)
    res["c6_74v72"] = compare(s74, s72)
    res["c6_72v74_swap"] = compare(s72, s74)

    # --- Claim 7: diagnostics TB, LR, max_pen over #71 loading branch
    def maxof(rows, key, umin=0.0):
        vals = [(r[key], r["u_m"]) for r in rows if r["u_m"] > umin and r[key] is not None]
        return max(vals)
    res["c7_load71"] = {
        "max_pen_load": maxof(load71, "max_pen_um"),
        "max_TB_load_u>2mm": maxof(load71, "TB_asym_pct", 0.002),
        "max_LR_load_u>2mm": maxof(load71, "LR_asym_pct", 0.002),
        "at_peak": (pk["TB_asym_pct"], pk["LR_asym_pct"], pk["max_pen_um"]),
    }
    for t in (0.84, 0.90, 0.95):
        res["c7_load71"]["at_phi_%s" % t] = [first_reach(r71, t, key=k) for k in ("TB_asym_pct", "LR_asym_pct", "max_pen_um")]
    res["c7_unload71_maxpen"] = max(r["max_pen_um"] for r in unl71)
    # where is max_pen 0.364?
    near = sorted(((abs(r["max_pen_um"] - 0.364), r["u_m"] * 1e3, r["phi_m"], r["max_pen_um"], r["phase"]) for r in r71))[:3]
    res["c7_rows_with_pen_near_0p364"] = near
    # count of rows with max_pen > 0.1 um (1e-6 D) on loading branch
    res["c7_rows_pen_gt_0p1um_load"] = sum(1 for r in load71 if r["max_pen_um"] > 0.1)
    # TB/LR over loading branch excluding the very beginning where both ~0
    res["c7_TB_rows_gt_1pct_load_u>2mm"] = sum(1 for r in load71 if r["u_m"] > 0.002 and r["TB_asym_pct"] > 1.0)

    json.dump(res, sys.stdout, indent=1, default=str)


if __name__ == "__main__":
    main()
