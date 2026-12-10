"""R2. Read sealed receipts only. No runner, solver, NumPy, network or simulation.
Run: python -B receipt_math.py [replay_root] > receipt_math.json
All ledger sign flags, extrema and medians are receipt-level inputs. No step series
are bundled, so this checks their use, not the raw time histories behind them.
"""
import json
import math
from pathlib import Path
import re
import sys

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
BASE = ROOT / "docs/data/coating_stage3a1_20261210"
SUPP = ROOT / "docs/data/coating_stage3a1_supp_20261210"
END = "theta_react_hold_free_end_deg"
TAIL = "theta_react_hold_free_tail_median_deg"
COMP = "theta_react_hold_free_end_comp_only_deg"
GAP = "theta_gap_hold_free_end_deg"
WIDTHS = ("eps_half", "eps", "eps_double")
VALID = {"SEPARATED", "ATTACHED", "DOMAIN_EXIT"}
ORDER = ["0", "1e-4", "3e-4", "5e-4", "7e-4", "1e-3", "3e-3", "3e-3_DT2", "1e-2"]
NEW = ["5e-4", "7e-4", "3e-3_DT2"]
SWEEP = [k for k in ORDER if k != "3e-3_DT2"]
LJ, LT, LR = "Lambda_jn", "Lambda_theta", "L_c_theta_over_L_c_jn"
RTOL = 2e-13
issues = []
checks = {}


def read(f):
    def reject(s):
        raise ValueError("invalid JSON constant: " + s)
    return json.loads(f.read_text(encoding="utf-8"), parse_constant=reject)


def equal(a, b):
    if type(a) in (float, int) and type(b) in (float, int):
        return math.isclose(a, b, rel_tol=RTOL, abs_tol=0.0)
    return type(a) is type(b) and a == b


def verify(group, key, computed, sealed):
    if isinstance(computed, dict):
        if not isinstance(sealed, dict) or set(computed) != set(sealed):
            issues.append({"group": group, "key": key, "reason": "object key mismatch"})
            return
        for k, v in computed.items():
            verify(group, key + "." + k, v, sealed[k])
    elif isinstance(computed, list):
        if not isinstance(sealed, list) or len(computed) != len(sealed):
            issues.append({"group": group, "key": key, "reason": "array length mismatch"})
            return
        for i, v in enumerate(computed):
            verify(group, key + "." + str(i), v, sealed[i])
    else:
        checks[group] = checks.get(group, 0) + 1
        if not equal(computed, sealed):
            issues.append({"group": group, "key": key, "computed": computed, "sealed": sealed})


def aid(k, cells=36):
    tag = k.split("_")[0].replace("-", "")
    return f"S3A1_C{cells}_MU50_W{tag}_SC05" + ("_DT2" if k.endswith("_DT2") else "")


def receipt(k, cells=36):
    name = aid(k, cells)
    row = read((SUPP if k in NEW and cells == 36 else BASE) / name / "arm_receipt.json")
    verify("receipt", name, name, row["arm_id"])
    return row


def cat(row):
    return row["separation"]["outcome_category"]


def lambdas(row):
    scale = row["w_ad"] / row["e_tot_release_start"]
    return {LJ: scale * row["L_c_jn"], LT: scale * row["L_c_theta"],
            LR: row["L_c_theta"] / row["L_c_jn"], "outcome_category": cat(row),
            **{key: row[key] for key in (END, COMP, GAP, TAIL)}}


# Nondimensional material constants. Integer lattice and four-neighbor boundary.
R, R_AM, SY, SC, NU = .03, .18, .04, .02, .45
CP = math.sqrt((1 - NU) / ((1 + NU) * (1 - 2 * NU)))
DT = .35 / (600 * CP)
U_REF = math.pi * R**2 * SY**2
pts = {(i, j) for i in range(-36, 36) for j in range(-36, 36)
       if (2*i+1)**2 + (2*j+1)**2 < 72**2}
nb = sum(not {(i-1,j), (i+1,j), (i,j-1), (i,j+1)} <= pts for i, j in pts)
area = 2 * math.pi * R / nb
mass = math.pi * R**2 / len(pts)


def period():
    # Evaluate J0 and J1 independently by power series and bisect the first root.
    def bessel(n, x):
        return math.fsum((-1)**j * (x/2)**(2*j+n) /
                         (math.factorial(j) * math.factorial(j+n)) for j in range(24))
    lo, hi = 2., 2.6
    for _ in range(54):
        x = (lo + hi) / 2
        if x*bessel(0, x) > (1-2*NU)/(1-NU)*bessel(1, x):
            lo = x
        else:
            hi = x
    return 2 * math.pi * R / (CP * ((lo + hi) / 2))


T1 = period()


def spec(k, r):
    w = float(k.split("_")[0])
    wad = w * SY * 2 * R
    nominal = DT / (2 if k.endswith("_DT2") else 1)
    t = 2 * math.pi * math.sqrt(mass * wad / (area * 2.5 * SC**2)) if w else None
    n = max(1, math.ceil(20 * nominal / t)) if t else 1
    dt = nominal / n
    ratio = t / dt if t else None
    nh = math.ceil(2 / dt)
    nt = math.ceil(5 * T1 * nh / 2)
    expected = {"arm_kind": "A", "cells": 36, "grid": 600, "n_particles": len(pts),
                "contact_mode": "legacy_node", "dt_nominal": nominal, "dt_eff": dt,
                "mu": .5, "w_ad": wad, "sigma_c": SC}
    adh = {"enabled": bool(w), "w_ad": wad, "w_star": w, "sigma_c": SC,
           "sigma_c_over_sigma_y": .5, "alpha_b": .2, "n_boundary": nb, "A_p": area,
           "n_sub": n, "dt_eff": dt, "T_coh": t, "T_coh_over_dt_eff": ratio}
    for group, obj, expected_fields in (("spec", r, expected), ("adhesion", r["adhesion"], adh),
                                        ("tail_steps", r["gate_Gtheta"], {"n_hold_free": nh, "n_tail": nt})):
        for key, val in expected_fields.items():
            verify(group, k+"."+key, val, obj[key])
    a = r["adhesion"]
    good = (type(r["cells"]) is int and r["cells"] == 36 and r["contact_mode"] == "legacy_node"
            and type(a["n_sub"]) is int and a["n_sub"] == n
            and all(type(r[f]) in (int, float) and abs(r[f] - expected[f]) <= tol
                    for f, tol in (("mu", 1e-12), ("w_ad", 1e-15), ("sigma_c", 1e-15), ("dt_eff", 1e-15))))
    return {"spec_ok": good, "n_sub": n, "T_coh_over_dt_eff": ratio, "dt_eff": dt,
            "hold_free_steps": nh, "tail_steps": nt}


def ledger(k, r):
    l = r["ledger_summary"]
    m = l["max_w_b"]
    pi_lim, proj_lim = .01*m, 1e-9*m
    coh_lim = -1e-12 * max(U_REF, m)
    flags = {"ga_pi_ok": l["max_Pi"] <= pi_lim, "na_subproj_ok": l["sum_pos_subproj"] <= proj_lim,
             "da_xfer_sign_ok": l["d_xfer_sign_ok"] is True, "ra_dpl_sign_ok": l["d_pl_sign_ok"] is True,
             "ma_dcoh_sign_ok": l["d_coh_sign_ok"] is True and l["cum_D_coh"] >= coh_lim,
             "ba_id_res_ok": l["max_identity_rel_residual"] <= 1e-12}
    gl = {**flags, "pass": all(flags.values()), "tol_pi": pi_lim, "tol_proj": proj_lim,
          **{q: l[q] for q in ("max_Pi", "sum_pos_subproj", "cum_D_coh", "max_identity_rel_residual")}}
    verify("receipt_GL", k, gl, r["gate_GL"])
    verify("cross_fields", k+".D_coh", l["cum_D_coh"], r["adhesion"]["cum_D_coh"])
    verify("cross_fields", k+".sum_pos_subproj",
           sum(l["sum_pos_"+s] for s in ("st1", "st2", "blade", "am_part")), l["sum_pos_subproj"])
    verify("cross_fields", k+".cum_D_xfer", l["cum_d_p2g"] + l["cum_d_g2p"], l["cum_D_xfer"])
    j = r["min_j_bn"]
    j_ok = type(j) in (int, float) and math.isfinite(j) and j >= 0
    status_ok = r["status"] in {"COMPLETE", "DOMAIN_EXIT_PINCH", "DOMAIN_EXIT_DWELL",
                                 "DOMAIN_EXIT_RELEASE", "DOMAIN_EXIT_HOLD_FREE"}
    return {"gate_GL": gl, "min_j_bn_ok": j_ok, "spec_ok": specs[k]["spec_ok"],
            "pass": status_ok and j_ok and specs[k]["spec_ok"] and gl["pass"]}


rows = {k: receipt(k) for k in ORDER}
specs = {k: spec(k, r) for k, r in rows.items()}
dual = {k: lambdas(r) for k, r in rows.items()}
ledgers = {aid(k): ledger(k, rows[k]) for k in NEW}

base, half = rows["3e-3"], rows["3e-3_DT2"]
dt36 = {"cat_base": cat(base), "cat_dt2": cat(half)}
for key, row in (("base", base), ("dt2", half)):
    dt36["theta_react_"+key+"_eps_deg"] = row[END]["eps"]
    dt36["theta_gap_"+key+"_eps_deg"] = row[GAP]["eps"]
    dt36["comp_only_"+key+"_deg"] = row[COMP]["eps"]
    dt36["cum_D_coh_"+key] = row["ledger_summary"]["cum_D_coh"]
d36 = abs(half[END]["eps"] - base[END]["eps"])
dt36["delta_theta_react_eps_deg"] = d36
dt36["delta_theta_gap_eps_deg"] = abs(half[GAP]["eps"] - base[GAP]["eps"])
d24 = receipt("3e-3_DT2", 24)[END]["eps"] - receipt("3e-3", 24)[END]["eps"]


def diffs(field, width):
    vals = [rows[k][field][width] for k in SWEEP]
    deltas = [b-a for a, b in zip(vals, vals[1:])]
    idx = deltas.index(min(deltas))
    return {"values": vals, "adjacent_deltas": deltas, "min": min(deltas),
            "min_pair": SWEEP[idx:idx+2], "within_minus_1_deg": min(deltas) >= -1.,
            "strictly_nondecreasing": min(deltas) >= 0.}


sweep = {f: {w: diffs(f, w) for w in WIDTHS} for f in (END, TAIL)}
ok_end, ok_tail = ({w: sweep[f][w]["within_minus_1_deg"] for w in WIDTHS} for f in (END, TAIL))
cats = [cat(rows[k]) for k in SWEEP]
valid = set(cats) <= VALID
binary = [c == "ATTACHED" for c in cats]
mono = valid and binary == sorted(binary)
transition = valid and not binary[0] and any(binary[1:])
pair = SWEEP[binary.index(True)-1:binary.index(True)+1] if mono and transition else []
bracket = {"monotonic_by_width": ok_end, "diagnostic_tail_median_monotonic_by_width": ok_tail,
           "diagnostic_min_step_delta_end_eps_deg": sweep[END]["eps"]["min"],
           "diagnostic_min_step_delta_tail_median_eps_deg": sweep[TAIL]["eps"]["min"],
           "category_monotonic": mono, "all_categories_valid": valid, "transition_observed": transition,
           "extended_categories": dict(zip(map(aid, SWEEP), cats)),
           "critical_w_star_bracket": list(map(float, pair)) or None,
           **{"critical_"+key+"_bracket": [dual[k][key] for k in pair] or None for key in (LJ, LT)}}
gates = {"G1-SUPP-LEDGER": all(g["pass"] for g in ledgers.values()),
         "G1-DT36": cat(base) == cat(half) and cat(base) in VALID and d36 <= 3.,
         "G1-BRACKET": mono and transition and all(ok_end.values())}
verdict = "3A1_SUPP_PASS" if all(gates.values()) else "3A1_SUPP_HOLD"
details = {"G1-SUPP-LEDGER": ledgers, "G1-DT36": dt36, "G1-BRACKET": bracket,
           "lambda_dual": {aid(k): dual[k] for k in NEW}}
official = read(SUPP / "stage3a1_supp_summary.json")
raw_file, = SUPP.glob("stage3a1_supp_summary_*_raw.json")
raw = read(raw_file)
for field, val in (("gates", gates), ("verdict", verdict), ("details", details)):
    verify("official", field, val, official[field])
verify("raw", "lambda_dual", {aid(k): {q: x for q, x in dual[k].items() if q != TAIL}
                              for k in NEW}, raw["lambda_dual"])
for label, obj in (("raw", raw), ("official", official)):
    verify(label, "arm_statuses", {aid(k): rows[k]["status"] for k in NEW}, obj["arm_statuses"])

# The data rows in the only Markdown table have 15 cells each. Compare the whole
# formatted string, including combined columns, with only Markdown styling removed.
md = (SUPP / "README.md").read_text(encoding="utf-8")
def clean(s):
    return s.replace(chr(96), "").replace("**", "").strip()


def formatted(k):
    r, d, s = rows[k], dual[k], specs[k]
    t = s["T_coh_over_dt_eff"]
    tstr = f"{t:.2f}" if t is not None else "\u221e"
    label = k.replace("_DT2", " (DT2)")
    return ["\ubcf4\uac15" if k in NEW else "\uae30\uc900", aid(k), cat(r), label,
            f"{s['n_sub']} ({tstr})", f"{d[LJ]:.5f}", f"{d[LT]:.5f} ({d[LR]:.4f})",
            *(f"{r[f]['eps']:.3f}" for f in (END, TAIL, COMP, GAP)),
            " / ".join(str(r["adhesion"][x]) for x in ("contacted_particles_max",
                        "active_coh_particles_max", "ruptured_particles_end")),
            f"{r['ledger_summary']['cum_D_coh']:.3e}",
            f"{r['ledger_summary']['max_identity_rel_residual']:.2e}", f"{r['elapsed_s']:,.1f}"]


table = [[clean(c) for c in line.strip().strip("|").split("|")]
         for line in md.splitlines() if line.startswith("|")][2:]
computed_table = [formatted(k) for k in ORDER]
verify("README_data_cells", "rows", computed_table, table)
elapsed = math.fsum(rows[k]["elapsed_s"] for k in NEW)
wall = raw["wall_s"]
cost = {"arm_elapsed_s": {k: rows[k]["elapsed_s"] for k in NEW}, "sum_s": elapsed,
        "wall_s": wall, "minutes": wall/60, "sum_over_wall": elapsed/wall}
line, = [line for line in md.splitlines() if "\ub2e8\ud314 \ud569" in line]
shown = re.findall(r"([0-9][0-9,]*\.[0-9]+)\s*(s|min|\u00d7)", clean(line))
verify("README_cost", "wall_minutes_sum_speedup", [f"{wall:,.1f}s", f"{wall/60:.1f}min",
       f"{elapsed:,.2f}s", f"{elapsed/wall:.2f}\u00d7"], ["".join(x) for x in shown])


def counts(keys):
    return {c: sum(cat(rows[k]) == c for k in keys) for c in sorted(VALID)}


output = {
    "scope": "R2 receipt arithmetic only. No per-step histories, independent node counts or event durations.",
    "comparison": {"summary_and_aux_relative_tol": RTOL, "summary_and_aux_absolute_tol": 0,
                   "spec_abs_mu": 1e-12, "spec_abs_w_ad_sigma_c_dt_eff": 1e-15,
                   "README": "Exact strings at displayed precision after stripping Markdown emphasis/code. Round nearest, ties to even.",
                   "gate_thresholds": "No rounding before comparisons. Only the endpoint gates BRACKET.",
                   "leaf_checks": checks, "mismatches": issues},
    "constants": {"T1": T1, "particles": len(pts), "boundary": nb, "nominal_dt": DT,
                  "one_h_over_R_AM_deg": math.degrees(1/600/R_AM)},
    "specs_and_tail_lengths": specs, "gates": gates, "verdict": verdict,
    "supp_ledger": ledgers, "supp_min_j_bn": {k: rows[k]["min_j_bn"] for k in NEW},
    "DT36": dt36, "DT_diagnostic": {"signed_react_delta24_deg": d24,
         "abs_delta24_over_abs_delta36": abs(d24)/d36,
         "cum_D_coh_DT2_over_base": dt36["cum_D_coh_dt2"]/dt36["cum_D_coh_base"]},
    "sweep_order_W_star": SWEEP, "sweep_diagnostics_deg": sweep, "bracket": bracket,
    "W7e4_end_minus_tail_eps_deg": rows["7e-4"][END]["eps"]-rows["7e-4"][TAIL]["eps"],
    "interval_endpoints": "(lower, upper] for sampled transition; not a fitted critical value",
    "counts": {"supplement": counts(NEW), "sweep": counts(SWEEP)},
    "lambda_ratios": {k: {q: dual[k][q] for q in (LJ, LT, LR)} for k in ORDER},
    "README_recomputed": computed_table, "cost": cost,
    "README_tail_window_note": "5*T1 spans different step counts by dt_eff. 695 is not universal."
}
sys.stdout.buffer.write((json.dumps(output, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("ascii"))
sys.exit(1 if issues else 0)
