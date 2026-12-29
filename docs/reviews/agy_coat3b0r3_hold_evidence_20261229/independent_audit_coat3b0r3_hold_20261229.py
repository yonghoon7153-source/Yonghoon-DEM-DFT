#!/usr/bin/env python3
"""Independent stdlib-only audit script for COAT3B0R3-HOLD-1229.

Strictly read-only:
- Does NOT import scripts/coating_mpm_* or call any MPM/DEM solver.
- Does NOT integrate s404 or any other seed by even one step.
- Reads ONLY docs/data/coating_stage3b0_r3_20261229/ (README, recheck_20261229.json, return_436862/),
  the two pinned replay reference receipts (R7->r2, R8->C-0), and verifies runtime file SHA-256 pins.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

REPO = Path(__file__).resolve().parents[3]
DATA_DIR = REPO / "docs/data/coating_stage3b0_r3_20261229"
RET_DIR = DATA_DIR / "return_436862"
RECHECK_PATH = DATA_DIR / "recheck_20261229.json"
README_PATH = DATA_DIR / "README.md"
TOOL_PATH = REPO / "scripts/coating_mpm_stage3b0_r3.py"

REPLAY_REFS = {
    "R7": (
        "docs/data/coating_stage3b0_r2_20261214/return_406840/S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json",
        "fffdd0ad139c762dbd53df94c43cbbc3194ad072bbfdaabfe62b4445bb76a699",
    ),
    "R8": (
        "docs/data/coating_stage3b0_c0_diag_20261215/return_412184/C0D_D7_C36_DT36H_S101/diag_receipt.json",
        "8024d0543fee122924762ed5b93b59bf23c3d5c68fa50ed81e1576f590362ca8",
    ),
}
REPLAY_EXCLUDE = frozenset({"elapsed_s", "ms_per_step", "arm_id", "registration", "study_scope"})
REPLAY_R8_FIELDS = (
    "P_bar_W",
    "P_bar_W_half",
    "P_bar_W_double",
    "P_dwell",
    "I_pinch",
    "pinched_disk_ids_dwell_end",
    "n_pinched_dwell_end",
    "L_c_jn_corrected_total",
    "theta_react_dwell_end_deg",
    "dwell_second_half_diag",
)

PLAN_STEPS = {
    "R1": 52660,
    "R2": 70213,
    "R3": 105319,
    "R4": 105319,
    "R5": 140425,
    "R6": 210635,
    "R7": 105319,
    "R8": 105319,
    "R9": 140425,
}
T_TOT_REG = 15.772039774
TIME_STEP_FP_TOL = 1e-9
SEVEN_U_REF_REG = 3.166725394818511e-05  # registration §6-1: 7 * U_REF
PAIR_TOL = 0.05 + 1e-12
SAT_FRAC = 0.02
GA_FRAC = 0.05
S10_GA_FRAC = 0.05 / 1.5
D1_CAP = 0.15
R_MIN_24_36_48 = 1.677
R_MIN_18_24_36 = 0.843
R_MAX_24_36_48 = 4.108
R_MAX_18_24_36 = 1.947


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eval_time_pair_indep(x_base: float, x_fine: float) -> dict[str, Any]:
    """Registration §6-3 item 2: |x(c, 1/4) - x(c, 1/2)| / |x(c, 1/4)| <= 0.05 + 1e-12."""
    if not (math.isfinite(x_base) and math.isfinite(x_fine)):
        return {"computable": False, "pass": None, "reason": "NONFINITE"}
    if x_fine == 0.0:
        return {"computable": False, "pass": False, "reason": "ZERO_DENOMINATOR"}
    rel = abs(x_fine - x_base) / abs(x_fine)
    return {
        "computable": True,
        "pass": bool(rel <= PAIR_TOL),
        "rel_diff": rel,
        "base": x_base,
        "fine": x_fine,
    }


def eval_ladder_indep(
    x1: float,
    x2: float,
    x3: float,
    *,
    r_min: float,
    r_max: float | None = None,
    ga_frac: float = GA_FRAC,
    use_ldexp: bool = True,
) -> dict[str, Any]:
    """Registration §6-3 item 3: scale-invariant (ldexp) GC-1 with r3 R_min / R_max / ga_frac overlay."""
    if not all(math.isfinite(v) for v in (x1, x2, x3)):
        return {"computable": False, "pass": None, "reason": "NONFINITE"}
    if use_ldexp:
        s = max(abs(x1), abs(x2), abs(x3))
        if s == 0.0:
            return {"computable": False, "pass": None, "reason": "ZERO_OR_NONFINITE_SCALE"}
        _, exp = math.frexp(s)
        y1 = math.ldexp(x1, -exp)
        y2 = math.ldexp(x2, -exp)
        y3 = math.ldexp(x3, -exp)
    else:
        y1, y2, y3 = x1, x2, x3
    d1 = y2 - y1
    d2 = y3 - y2
    ay3 = abs(y3)
    d1_rel = (abs(d1) / ay3) if ay3 > 0.0 else math.inf
    d2_rel = (abs(d2) / ay3) if ay3 > 0.0 else math.inf
    ga_ok = bool(abs(d2) <= ga_frac * ay3)
    sat_ok = bool((abs(d1) <= SAT_FRAC * ay3) and (abs(d2) <= SAT_FRAC * ay3))
    r_val = (abs(d1) / abs(d2)) if abs(d2) > 1e-30 else (math.inf if abs(d1) > 0.0 else 0.0)
    ord_frozen = bool((d1 * d2 > 0.0) and (r_val >= R_MIN_18_24_36) and (d1_rel <= D1_CAP))
    r_ok = bool((r_val >= r_min) and (r_max is None or r_val <= r_max))
    passed = bool(ga_ok and (sat_ok or (ord_frozen and r_ok)))
    return {
        "computable": True,
        "pass": passed,
        "x": [x1, x2, x3],
        "d1": x2 - x1,
        "d2": x3 - x2,
        "d1_rel": d1_rel,
        "d2_rel": d2_rel,
        "R": None if not math.isfinite(r_val) else r_val,
        "R_infinite": not math.isfinite(r_val),
        "r_min": r_min,
        "r_max": r_max,
        "ga_frac": ga_frac,
        "ga_ok": ga_ok,
        "sat_ok": sat_ok,
        "ord_frozen": ord_frozen,
        "r_ok": r_ok,
    }


def compare_nested_bit_exact(a: Any, b: Any, path: str = "") -> dict[str, Any]:
    mism: list[str] = []
    n = [0]

    def walk(x: Any, y: Any, p: str) -> None:
        if isinstance(x, dict) and isinstance(y, dict):
            if set(x) != set(y):
                mism.append(f"{p}:keys" if p else "keys")
            for k in sorted(set(x) & set(y)):
                walk(x[k], y[k], f"{p}.{k}" if p else str(k))
            return
        if isinstance(x, list) and isinstance(y, list):
            if len(x) != len(y):
                mism.append(f"{p}:len")
            for i, (u, v) in enumerate(zip(x, y)):
                walk(u, v, f"{p}[{i}]")
            return
        n[0] += 1
        if isinstance(x, float) and isinstance(y, float):
            if x.hex() != y.hex():
                mism.append(p)
        elif type(x) is not type(y) or x != y:
            mism.append(p)

    walk(a, b, path)
    return {"n_compared": n[0], "n_mismatches": len(mism), "mismatches": mism[:50]}


def verify_bundle_integrity() -> dict[str, Any]:
    sums_path = RET_DIR / "SHA256SUMS.txt"
    listed: dict[str, str] = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        digest, rel = line.split(None, 1)
        listed[rel.strip()] = digest.strip()

    actual_files = sorted(
        p.relative_to(RET_DIR).as_posix()
        for p in RET_DIR.rglob("*")
        if p.is_file() and p.name != "SHA256SUMS.txt"
    )
    missing = sorted(set(listed) - set(actual_files))
    unlisted = sorted(set(actual_files) - set(listed))
    mismatches = []
    for rel, want in sorted(listed.items()):
        p = RET_DIR / rel
        if p.is_file():
            got = sha256_file(p)
            if got != want:
                mismatches.append({"file": rel, "want": want, "got": got})

    # Verify per-arm record_hashes.json
    rh_results = {}
    for arm_dir in sorted(p for p in RET_DIR.iterdir() if p.is_dir()):
        rh_path = arm_dir / "attempt_1.record_hashes.json"
        rh = json.loads(rh_path.read_text(encoding="utf-8"))
        last_by_file: dict[str, str] = {}
        for w in rh.get("writes", []):
            last_by_file[w["file"]] = w["sha256"]
        checks = {}
        for fname in ("arm_receipt.json", "run_record.json"):
            got = sha256_file(arm_dir / "attempt_1" / fname)
            checks[fname] = (got == last_by_file.get(fname))
        rh_results[arm_dir.name] = {
            "closed": rh.get("closed") is True,
            "file_matches": checks,
            "all_ok": (rh.get("closed") is True) and all(checks.values()),
        }

    tool_sha = sha256_file(TOOL_PATH)
    return {
        "n_listed": len(listed),
        "n_actual_non_sums": len(actual_files),
        "missing": missing,
        "unlisted": unlisted,
        "mismatches": mismatches,
        "all_sha256_ok": not (missing or unlisted or mismatches),
        "record_hashes_all_ok": all(v["all_ok"] for v in rh_results.values()),
        "record_hashes_per_arm": rh_results,
        "tool_sha256": tool_sha,
        "tool_sha256_prefix_matches_readme": tool_sha.startswith("13ac6bc5"),
    }


def load_arm_receipts() -> dict[str, dict[str, Any]]:
    by_tag: dict[str, dict[str, Any]] = {}
    for arm_dir in sorted(p for p in RET_DIR.iterdir() if p.is_dir()):
        rec = json.loads((arm_dir / "attempt_1/arm_receipt.json").read_text(encoding="utf-8"))
        rr = json.loads((arm_dir / "attempt_1/run_record.json").read_text(encoding="utf-8"))
        tag = rec["arm"]["tag"]
        by_tag[tag] = {"arm_dir": arm_dir.name, "receipt": rec, "run_record": rr}
    return by_tag


def audit_gate_L(by_tag: dict[str, dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    all_ok = True
    for tag in sorted(by_tag):
        rec = by_tag[tag]["receipt"]
        rr = by_tag[tag]["run_record"]
        core = rec["core_result_raw"]
        ls = core["ledger_summary"]
        obs = rec["observer"]
        arm = rec["arm"]
        errs: list[str] = []

        # Basic status & schedule
        if rec.get("status") not in ("COMPLETE", "COMPLETE_ALL_EXITED"):
            errs.append(f"status:{rec.get('status')}")
        if rr.get("cause") != "NORMAL":
            errs.append(f"run_record_cause:{rr.get('cause')}")
        if rec.get("nonfinite_records"):
            errs.append("nonfinite_records_nonempty")
        if rec.get("exception") is not None:
            errs.append("exception_nonnull")
        if core.get("pinch_dwell_completed") is not True:
            errs.append("pinch_dwell_not_completed")
        if core.get("steps_done") != PLAN_STEPS[tag]:
            errs.append(f"steps_done:{core.get('steps_done')}!={PLAN_STEPS[tag]}")
        if abs(float(core.get("sim_time")) - T_TOT_REG) > TIME_STEP_FP_TOL:
            errs.append("sim_time_mismatch")

        # L-A (a)
        parts = [ls["sum_pos_se_se"], ls["sum_pos_st1"], ls["sum_pos_blade"], ls["sum_pos_st2"]]
        if not all(isinstance(v, (int, float)) and math.isfinite(v) and v >= 0.0 for v in parts):
            errs.append("part_pos_invalid")
        sum_kern = ((parts[0] + parts[1]) + parts[2]) + parts[3]
        if float(sum_kern).hex() != float(ls["sum_pos_subproj"]).hex():
            errs.append("sum_pos_subproj_bit_mismatch")
        e_ref = max(float(ls["max_w_b"]), SEVEN_U_REF_REG)
        la_a_limit = 1e-12 * e_ref
        if not (float(ls["sum_pos_subproj"]) <= la_a_limit):
            errs.append("LA_A_EXCEEDED")

        # L-A (b) and independent positive_rows re-arithmetic
        if obs.get("n_viol_b") != 0:
            errs.append(f"n_viol_b:{obs.get('n_viol_b')}")
        if float(obs["sum_pos_blade_observed"]).hex() != float(ls["sum_pos_blade"]).hex():
            errs.append("obs_kernel_sum_pos_blade_mismatch")
        if float(obs["e_scale_observed"]).hex() != float(ls["e_scale"]).hex():
            errs.append("e_scale_mismatch")
        phase_vel = {p[0]: (float(p[3]), float(p[4])) for p in arm["phases"]}
        row_sum = 0.0
        for row in obs["positive_rows"]:
            vx, vy = phase_vel[row["phase"]]
            wb_re = row["j_bt"] * vx - row["j_bn"] * vy
            if float(wb_re).hex() != float(row["w_b"]).hex():
                errs.append(f"row_wb_bit_mismatch:step{row['step']}")
            w_re = (row["k_after"] - row["k_before"]) - wb_re
            if float(w_re).hex() != float(row["w_blade"]).hex():
                errs.append(f"row_wblade_bit_mismatch:step{row['step']}")
            lim_b = 1e-12 * max(abs(wb_re), float(ls["e_scale"]))
            if not (w_re <= lim_b):
                errs.append(f"row_exceeds_la_b:step{row['step']}")
            row_sum += w_re
        if float(row_sum).hex() != float(ls["sum_pos_blade"]).hex():
            errs.append("row_sum_vs_kernel_sum_pos_blade_mismatch")

        # GL checks (registration §6-1)
        if not (float(ls["max_w_b"]) > 0.0):
            errs.append("max_w_b_nonpos")
        if not (float(ls["max_Pi"]) <= 0.01 * float(ls["max_w_b"])):
            errs.append("max_Pi_exceeded")
        for rk in (
            "max_identity_rel_residual",
            "max_registered_identity_rel_residual",
            "max_registered_step_identity_rel_residual",
            "max_registered_cum_identity_rel_residual",
        ):
            rv = float(ls[rk])
            if not (0.0 <= rv <= 1e-12):
                errs.append(f"residual_out_of_range:{rk}={rv}")
        for sk in ("d_xfer_sign_ok", "d_pl_sign_ok", "d_coh_sign_ok"):
            if ls.get(sk) is not True:
                errs.append(f"sign_flag:{sk}")
        if float(ls["cum_D_xfer"]) < -1e-10 * e_ref:
            errs.append("cum_D_xfer_neg")
        if float(ls["cum_D_pl"]) < -1e-10 * e_ref:
            errs.append("cum_D_pl_neg")
        if float(ls["cum_D_coh"]) < -1e-12 * e_ref or abs(float(ls["cum_D_coh"])) > 1e-15:
            errs.append("cum_D_coh_bad")
        if float(ls["cum_E_exit"]) < 0.0:
            errs.append("cum_E_exit_neg")
        if float(core["min_j_bn"]) < 0.0:
            errs.append("min_j_bn_neg")
        am_jn = float(core["min_am_jn_node"])
        am_jn_raw = float(core["min_am_jn_node_raw"])
        if am_jn < 0.0 or am_jn_raw < 0.0:
            errs.append("min_am_jn_neg")
        elif not ((am_jn == 0.0 and am_jn_raw == 0.0) or (am_jn > 0.0 and abs(am_jn_raw - am_jn) <= 1e-12 * max(abs(am_jn_raw), abs(am_jn)))):
            errs.append("min_am_jn_raw_mismatch")

        # Observer vs core loads bit-exact check
        lo = obs["loads_observed"]
        for q in ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "I_pinch"):
            if float(lo[q]).hex() != float(core[q]).hex():
                errs.append(f"obs_load_mismatch:{q}")

        ok = not errs
        all_ok = all_ok and ok
        out[tag] = {
            "pass": ok,
            "errors": errs,
            "sum_pos_subproj": ls["sum_pos_subproj"],
            "la_a_limit": la_a_limit,
            "la_a_ratio": ls["sum_pos_subproj"] / la_a_limit,
            "n_positive_rows": len(obs["positive_rows"]),
            "n_viol_b": obs["n_viol_b"],
            "ratio_max_b": obs["ratio_max_b"],
            "sum_pos_subproj_eq_zero": (ls["sum_pos_subproj"] == 0.0),
        }
    return {"pass": all_ok, "per_arm": out}


def audit_gate_NEG(by_tag: dict[str, dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    all_ok = True
    for tag in ("R7", "R8"):
        core = by_tag[tag]["receipt"]["core_result_raw"]
        na = core["n_attached"]
        ns = core["n_separated"]
        ne = core["n_domain_exit"]
        nu = core["n_unobserved"]
        eps = core["bar_theta_react_total_deg"]["eps"]
        tail = core["per_disk_tail_am_jn_max"]
        ok = bool(
            na == 0
            and (ns + ne == 7)
            and nu == 0
            and eps == 0.0
            and isinstance(tail, list)
            and len(tail) == 7
            and all(v == 0.0 for v in tail)
        )
        all_ok = all_ok and ok
        out[tag] = {
            "pass": ok,
            "n_attached": na,
            "n_separated": ns,
            "n_domain_exit": ne,
            "n_unobserved": nu,
            "bar_theta_eps": eps,
            "max_tail_am_jn": max(tail),
        }
    return {"pass": all_ok, "per_arm": out}


def audit_gate_C_and_hypotheticals(by_tag: dict[str, dict[str, Any]], gate_l: dict[str, Any], gate_neg: dict[str, Any]) -> dict[str, Any]:
    vals = {
        tag: {
            q: by_tag[tag]["receipt"]["core_result_raw"][q]
            for q in (
                "P_bar_W",
                "P_bar_W_half",
                "P_bar_W_double",
                "P_dwell",
                "I_pinch",
                "L_c_jn_corrected_total",
                "n_pinched_dwell_end",
            )
        }
        for tag in by_tag
    }

    # 1. Nonzero pinch (9 arms)
    nz_per_arm = {}
    for tag, v in vals.items():
        ok = bool(
            all(v[q] > 0.0 for q in ("P_bar_W", "P_bar_W_half", "P_bar_W_double", "P_dwell", "L_c_jn_corrected_total"))
            and v["n_pinched_dwell_end"] >= 1
            and v["I_pinch"] >= 0.0
        )
        nz_per_arm[tag] = ok
    nonzero_ok = all(nz_per_arm.values())

    # 2. Five registered time pairs
    tp_specs = (
        ("P_bar_W", "R2", "R5"),
        ("P_bar_W", "R3", "R6"),
        ("P_dwell", "R1", "R4"),
        ("P_dwell", "R2", "R5"),
        ("P_dwell", "R3", "R6"),
    )
    time_pairs = {
        f"{q}:{b}->{f}": eval_time_pair_indep(vals[b][q], vals[f][q])
        for q, b, f in tp_specs
    }

    # 3. Two registered grid ladders (both ldexp and direct float64)
    ladders = {
        "P_bar_W": eval_ladder_indep(vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], vals["R9"]["P_bar_W"], r_min=R_MIN_24_36_48, use_ldexp=True),
        "P_dwell": eval_ladder_indep(vals["R1"]["P_dwell"], vals["R2"]["P_dwell"], vals["R3"]["P_dwell"], r_min=R_MIN_18_24_36, use_ldexp=True),
    }
    ladders_no_ldexp = {
        "P_bar_W": eval_ladder_indep(vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], vals["R9"]["P_bar_W"], r_min=R_MIN_24_36_48, use_ldexp=False),
        "P_dwell": eval_ladder_indep(vals["R1"]["P_dwell"], vals["R2"]["P_dwell"], vals["R3"]["P_dwell"], r_min=R_MIN_18_24_36, use_ldexp=False),
    }

    c_ok = bool(nonzero_ok and all(p["pass"] for p in time_pairs.values()) and all(l["pass"] for l in ladders.values()))
    verdict = "3B0_R3_PASS" if (gate_l["pass"] and gate_neg["pass"] and c_ok) else "3B0_R3_HOLD"
    reasons = []
    if not gate_l["pass"]:
        reasons.append("GATE_FAIL_L")
    if not gate_neg["pass"]:
        reasons.append("GATE_FAIL_NEG")
    if not c_ok:
        reasons.append("GATE_FAIL_C")

    # 4. All 13 hypotheticals (S1-S10, L1-L3)
    def full_v(l_ok_v: bool, tp_list: list[dict[str, Any]], lad_list: list[dict[str, Any]], extra_ok: bool = True) -> str:
        c_v = bool(nonzero_ok and extra_ok and all(p["pass"] for p in tp_list) and all(l["pass"] for l in lad_list))
        return "3B0_R3_PASS" if (l_ok_v and gate_neg["pass"] and c_v) else "3B0_R3_HOLD"

    base_tps = list(time_pairs.values())
    base_lads = [ladders["P_bar_W"], ladders["P_dwell"]]
    hyp = []

    p_s1 = eval_time_pair_indep(vals["R1"]["P_bar_W"], vals["R4"]["P_bar_W"])
    hyp.append({"id": "S1", "local": p_s1["pass"], "full": full_v(gate_l["pass"], [*base_tps, p_s1], base_lads), "detail": p_s1})

    l_s2 = eval_ladder_indep(vals["R2"]["P_dwell"], vals["R3"]["P_dwell"], vals["R9"]["P_dwell"], r_min=R_MIN_24_36_48)
    hyp.append({"id": "S2", "local": l_s2["pass"], "full": full_v(gate_l["pass"], base_tps, [*base_lads, l_s2]), "detail": l_s2})

    for rid, q in (("S3", "P_bar_W_double"), ("S4", "P_bar_W_half")):
        lw = eval_ladder_indep(vals["R2"][q], vals["R3"][q], vals["R9"][q], r_min=R_MIN_24_36_48)
        pa = eval_time_pair_indep(vals["R2"][q], vals["R5"][q])
        pb = eval_time_pair_indep(vals["R3"][q], vals["R6"][q])
        loc = bool(lw["pass"] and pa["pass"] and pb["pass"])
        hyp.append({"id": rid, "local": loc, "full": full_v(gate_l["pass"], [*base_tps, pa, pb], [*base_lads, lw]), "detail": {"ladder": lw, "pair_24": pa, "pair_36": pb}})

    l_s5a = eval_ladder_indep(vals["R4"]["P_bar_W"], vals["R5"]["P_bar_W"], vals["R6"]["P_bar_W"], r_min=R_MIN_18_24_36)
    l_s5b = eval_ladder_indep(vals["R4"]["P_dwell"], vals["R5"]["P_dwell"], vals["R6"]["P_dwell"], r_min=R_MIN_18_24_36)
    hyp.append({"id": "S5", "local": bool(l_s5a["pass"] and l_s5b["pass"]), "full": full_v(gate_l["pass"], base_tps, [*base_lads, l_s5a, l_s5b]), "detail": {"P_bar_W": l_s5a, "P_dwell": l_s5b}})

    l_s6a = eval_ladder_indep(vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], vals["R9"]["P_bar_W"], r_min=R_MIN_24_36_48, r_max=R_MAX_24_36_48)
    l_s6b = eval_ladder_indep(vals["R1"]["P_dwell"], vals["R2"]["P_dwell"], vals["R3"]["P_dwell"], r_min=R_MIN_18_24_36, r_max=R_MAX_18_24_36)
    hyp.append({"id": "S6", "local": bool(l_s6a["pass"] and l_s6b["pass"]), "full": full_v(gate_l["pass"], base_tps, [l_s6a, l_s6b]), "detail": {"P_bar_W": l_s6a, "P_dwell": l_s6b}})

    lc_per_arm = {tag: gate_l["per_arm"][tag]["sum_pos_subproj_eq_zero"] for tag in sorted(by_tag)}
    lc_ok = all(lc_per_arm.values())
    hyp.append({"id": "S7", "local": lc_ok, "full": full_v(gate_l["pass"] and lc_ok, base_tps, base_lads), "detail": {"per_arm": lc_per_arm}})

    l_s8 = eval_ladder_indep(vals["R1"]["P_bar_W"], vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], r_min=R_MIN_18_24_36)
    hyp.append({"id": "S8", "local": l_s8["pass"], "full": full_v(gate_l["pass"], base_tps, [*base_lads, l_s8]), "detail": l_s8})

    s9_pairs = []
    for q in ("P_bar_W", "P_dwell"):
        for other, seed in (("R7", 202), ("R8", 101)):
            p = eval_time_pair_indep(vals[other][q], vals["R3"][q])
            s9_pairs.append({"quantity": q, "other_seed": seed, "rel_diff": p["rel_diff"], "pass": p["pass"], "denominator": "s404"})
    s9_ok = all(p["pass"] for p in s9_pairs)
    hyp.append({"id": "S9", "local": s9_ok, "full": full_v(gate_l["pass"], base_tps, base_lads, extra_ok=s9_ok), "detail": {"pairs": s9_pairs}})

    l_s10 = eval_ladder_indep(vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], vals["R9"]["P_bar_W"], r_min=R_MIN_24_36_48, ga_frac=S10_GA_FRAC)
    hyp.append({"id": "S10", "local": l_s10["pass"], "full": full_v(gate_l["pass"], base_tps, [l_s10, ladders["P_dwell"]]), "detail": l_s10})

    l_l1 = eval_ladder_indep(vals["R2"]["P_bar_W"], vals["R3"]["P_bar_W"], vals["R9"]["P_bar_W"], r_min=R_MIN_18_24_36)
    hyp.append({"id": "L1", "local": l_l1["pass"], "full": full_v(gate_l["pass"], base_tps, [l_l1, ladders["P_dwell"]]), "detail": l_l1})

    l2_tps = [v for k, v in time_pairs.items() if k != "P_bar_W:R2->R5"]
    hyp.append({"id": "L2", "local": all(p["pass"] for p in l2_tps), "full": full_v(gate_l["pass"], l2_tps, base_lads)})

    l3_tps = [v for k, v in time_pairs.items() if ":R3->" in k]
    hyp.append({"id": "L3", "local": all(p["pass"] for p in l3_tps), "full": full_v(gate_l["pass"], l3_tps, base_lads)})

    return {
        "nonzero_ok": nonzero_ok,
        "nonzero_per_arm": nz_per_arm,
        "time_pairs": time_pairs,
        "ladders": ladders,
        "ladders_no_ldexp": ladders_no_ldexp,
        "gate_C": c_ok,
        "verdict": verdict,
        "reasons": reasons,
        "hypothetical_table": hyp,
        "values": vals,
    }


def audit_replays(by_tag: dict[str, dict[str, Any]]) -> dict[str, Any]:
    out = {}
    for tag, (rel, want_sha) in REPLAY_REFS.items():
        p = REPO / rel
        got_sha = sha256_file(p)
        ref = json.loads(p.read_text(encoding="utf-8"))
        core = by_tag[tag]["receipt"]["core_result_raw"]
        if tag == "R7":
            a = {k: v for k, v in core.items() if k not in REPLAY_EXCLUDE}
            b = {k: v for k, v in ref.items() if k not in REPLAY_EXCLUDE}
        else:
            a = {k: core.get(k) for k in REPLAY_R8_FIELDS}
            b = {k: ref.get(k) for k in REPLAY_R8_FIELDS}
            a["blade_PINCH_DWELL"] = {k: core["blade_projection_diag"].get(k) for k in ("PINCH", "DWELL")}
            b["blade_PINCH_DWELL"] = {k: ref["blade_projection_diag"].get(k) for k in ("PINCH", "DWELL")}
        cmp = compare_nested_bit_exact(a, b)
        out[tag] = {
            "reference": rel,
            "sha256_ok": got_sha == want_sha,
            **cmp,
        }
    return out


def audit_adjacent_grids_and_seeds(vals: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Audit README §4 claims: ALL adjacent grid pairs across nu=1/2 & nu=1/4 and ALL load metrics."""
    adj_pairs = [
        ("nu=1/2", "18->24c", "R1", "R2"),
        ("nu=1/2", "24->36c", "R2", "R3"),
        ("nu=1/2", "36->48c", "R3", "R9"),
        ("nu=1/4", "18->24c", "R4", "R5"),
        ("nu=1/4", "24->36c", "R5", "R6"),
    ]
    rows = []
    gt_5pct = []
    for nu_lbl, step_lbl, a_tag, b_tag in adj_pairs:
        for q in ("P_bar_W", "P_dwell", "P_bar_W_half", "P_bar_W_double", "I_pinch"):
            xa, xb = vals[a_tag][q], vals[b_tag][q]
            diff = abs(xb - xa)
            rel_fine = diff / abs(xb)
            rel_coarse = diff / abs(xa)
            rel_mean = diff / (0.5 * (abs(xa) + abs(xb)))
            row = {
                "nu": nu_lbl,
                "pair": step_lbl,
                "arms": f"{a_tag}->{b_tag}",
                "metric": q,
                "x_coarse": xa,
                "x_fine": xb,
                "rel_fine_pct": rel_fine * 100.0,
                "rel_coarse_pct": rel_coarse * 100.0,
                "rel_mean_pct": rel_mean * 100.0,
                "exceeds_5pct_fine": rel_fine > 0.05,
                "exceeds_5pct_all_denoms": min(rel_fine, rel_coarse, rel_mean) > 0.05,
            }
            rows.append(row)
            if rel_fine > 0.05 or rel_coarse > 0.05:
                gt_5pct.append(row)

    # Seed contrasts at 36c nu=1/2 (s404=R3, s202=R7, s101=R8)
    seed_pairs = [
        ("s404_vs_s202", "R3", "R7"),
        ("s404_vs_s101", "R3", "R8"),
        ("s202_vs_s101", "R7", "R8"),
    ]
    seed_rows = []
    for lbl, a_tag, b_tag in seed_pairs:
        for q in ("P_bar_W", "P_dwell", "P_bar_W_half", "P_bar_W_double", "I_pinch"):
            xa, xb = vals[a_tag][q], vals[b_tag][q]
            diff = abs(xa - xb)
            seed_rows.append({
                "pair": lbl,
                "metric": q,
                "x_a": xa,
                "x_b": xb,
                "rel_denom_a_pct": diff / abs(xa) * 100.0,
                "rel_denom_b_pct": diff / abs(xb) * 100.0,
                "rel_denom_max_pct": diff / max(abs(xa), abs(xb)) * 100.0,
                "rel_denom_min_pct": diff / min(abs(xa), abs(xb)) * 100.0,
            })

    return {"adjacent_grid_pairs": rows, "adjacent_exceeds_5pct": gt_5pct, "seed_contrasts_36c": seed_rows}


def audit_q3_diagnostics(by_tag: dict[str, dict[str, Any]]) -> dict[str, Any]:
    tags_order = ["R1", "R4", "R2", "R5", "R3", "R6", "R9", "R7", "R8"]
    arms_diag = {}
    ke_dwell_all = []
    ke_dwell_s404 = []
    ke_rel_all = []
    for tag in tags_order:
        rec = by_tag[tag]["receipt"]
        core = rec["core_result_raw"]
        obs = rec["observer"]
        ls = core["ledger_summary"]
        ds = obs["dwell_series"]["mean"]
        half = len(ds) // 2
        d2 = ds[half:]
        span = max(d2) - min(d2)
        pw = obs["pinch_window"]
        ke_dw = obs["ke_over_e_tot_dwell_last_step_start"]
        ke_rel = core["ke_over_e_tot_release_start"]
        ke_dwell_all.append((tag, ke_dw))
        ke_rel_all.append((tag, ke_rel))
        if rec["arm"]["seed"] == 404:
            ke_dwell_s404.append((tag, ke_dw))
        u_el = core["u_el_release_start_per_disk"]
        ke_d = core["ke_apic_release_start_per_disk"]
        pinched = core["pinched_disk_ids_dwell_end"]
        arms_diag[tag] = {
            "cells": rec["arm"]["cells"],
            "nu": rec["arm"]["nu_exact"],
            "seed": rec["arm"]["seed"],
            "pinched_disk_ids": pinched,
            "ke_over_e_tot_dwell_last_step_start_pct": ke_dw * 100.0,
            "ke_over_e_tot_release_start_pct": ke_rel * 100.0,
            "ke_over_e_tot_pinched_release_start_pct": core["ke_over_e_tot_pinched_release_start"] * 100.0,
            "ke_disks_3_6_over_e_tot_3_6_pct": (ke_d[3] + ke_d[6]) / (ke_d[3] + ke_d[6] + u_el[3] + u_el[6]) * 100.0,
            "u_el_disks_3_6_sum": u_el[3] + u_el[6],
            "L_c_jn_corrected_total": core["L_c_jn_corrected_total"],
            "cum_w_b": ls["cum_w_b"],
            "cum_D_pl": ls["cum_D_pl"],
            "cum_D_xfer": ls["cum_D_xfer"],
            "cum_D_c": ls["cum_D_c"],
            "dwell_2nd_half_min": min(d2),
            "dwell_2nd_half_max": max(d2),
            "dwell_2nd_half_span_pct_of_P_dwell": span / core["P_dwell"] * 100.0,
            "pinch_window_end_times": {k: pw[k]["end_time"] for k in ("W", "W_half", "W_double")},
            "pinch_first_pos_bin": next((i for i, x in enumerate(obs["pinch_series"]["max"]) if x > 0.0), None),
        }
    return {
        "ke_dwell_all_min": min(ke_dwell_all, key=lambda t: t[1]),
        "ke_dwell_all_max": max(ke_dwell_all, key=lambda t: t[1]),
        "ke_dwell_s404_min": min(ke_dwell_s404, key=lambda t: t[1]),
        "ke_dwell_s404_max": max(ke_dwell_s404, key=lambda t: t[1]),
        "ke_rel_all_min": min(ke_rel_all, key=lambda t: t[1]),
        "ke_rel_all_max": max(ke_rel_all, key=lambda t: t[1]),
        "arms": arms_diag,
    }


def compare_against_recheck(q1_c: dict[str, Any], gate_l: dict[str, Any], gate_neg: dict[str, Any], replays: dict[str, Any]) -> dict[str, Any]:
    rc = json.loads(RECHECK_PATH.read_text(encoding="utf-8"))
    sm = json.loads((RET_DIR / "r3_summary.json").read_text(encoding="utf-8"))
    diffs = []
    if q1_c["verdict"] != rc["verdict"] or q1_c["verdict"] != sm["verdict"]:
        diffs.append("verdict")
    if q1_c["reasons"] != rc["reasons"] or q1_c["reasons"] != sm["reasons"]:
        diffs.append("reasons")
    want_gates = {"G3B0-R3-L": gate_l["pass"], "G3B0-R3-NEG": gate_neg["pass"], "G3B0-R3-C": q1_c["gate_C"]}
    if want_gates != rc["gates"] or want_gates != sm["gates"]:
        diffs.append("gates")

    tp_diffs = {}
    for k, v in q1_c["time_pairs"].items():
        rc_v = rc["C"]["time_pairs"][k]
        sm_v = sm["details"]["C"]["time_pairs"][k]
        same_bool = (v["pass"] == rc_v["pass"] == sm_v["pass"])
        max_abs = max(abs(v["rel_diff"] - rc_v["rel_diff"]), abs(v["rel_diff"] - sm_v["rel_diff"]))
        bit_eq = (v["rel_diff"].hex() == rc_v["rel_diff"].hex() == sm_v["rel_diff"].hex())
        tp_diffs[k] = {"same_bool": same_bool, "bit_eq": bit_eq, "max_abs_diff": max_abs}
        if not same_bool or max_abs > 1e-15:
            diffs.append(f"time_pair:{k}")

    lad_diffs = {}
    for k, v in q1_c["ladders"].items():
        rc_v = rc["C"]["ladders"][k]
        sm_v = sm["details"]["C"]["ladders"][k]
        same_bool = (
            v["pass"] == rc_v["pass"] == sm_v["pass"]
            and v["ga_ok"] == rc_v["ga_ok"] == sm_v["ga_ok"]
            and v["sat_ok"] == rc_v["sat_ok"] == sm_v["sat_ok"]
            and v["ord_frozen"] == rc_v["ord_ok"] == sm_v["ord_ok"]
        )
        fld_max = {}
        fld_bit = {}
        for f in ("d1_rel", "d2_rel", "R"):
            fld_max[f] = max(abs(v[f] - rc_v[f]), abs(v[f] - sm_v[f]))
            fld_bit[f] = (v[f].hex() == rc_v[f].hex() == sm_v[f].hex())
        lad_diffs[k] = {"same_bool": same_bool, "bit_eq": fld_bit, "max_abs_diff": fld_max}
        if not same_bool or max(fld_max.values()) > 1e-15:
            diffs.append(f"ladder:{k}")

    # Check ldexp vs no-ldexp agreement
    ldexp_vs_raw = {}
    for k in ("P_bar_W", "P_dwell"):
        a, b = q1_c["ladders"][k], q1_c["ladders_no_ldexp"][k]
        ldexp_vs_raw[k] = {
            "same_bool": (a["pass"] == b["pass"] and a["ga_ok"] == b["ga_ok"] and a["sat_ok"] == b["sat_ok"] and a["ord_frozen"] == b["ord_frozen"]),
            "d1_rel_diff": abs(a["d1_rel"] - b["d1_rel"]),
            "d2_rel_diff": abs(a["d2_rel"] - b["d2_rel"]),
            "R_diff": abs(a["R"] - b["R"]),
        }

    # Hypothetical 13/13 comparison
    hyp_diffs = []
    for ind, rcv, smv in zip(q1_c["hypothetical_table"], rc["hypothetical_table"], sm["hypothetical_table"]):
        if not (ind["id"] == rcv["id"] == smv["id"] and ind["local"] == rcv["local"] == smv["local"] and ind["full"] == rcv["full"] == smv["full"]):
            hyp_diffs.append(ind["id"])
    if hyp_diffs:
        diffs.append(f"hypothetical:{hyp_diffs}")

    # Replay 2/2 comparison
    for tag in ("R7", "R8"):
        if replays[tag]["n_compared"] != rc["replay"][tag]["n_compared"] or replays[tag]["n_mismatches"] != rc["replay"][tag]["n_mismatches"]:
            diffs.append(f"replay:{tag}")

    return {
        "all_exact_match": not diffs,
        "diffs": diffs,
        "time_pair_comparisons": tp_diffs,
        "ladder_comparisons": lad_diffs,
        "ldexp_vs_no_ldexp": ldexp_vs_raw,
        "hypothetical_13_match": not hyp_diffs,
    }


def main() -> None:
    integrity = verify_bundle_integrity()
    by_tag = load_arm_receipts()
    gate_l = audit_gate_L(by_tag)
    gate_neg = audit_gate_NEG(by_tag)
    q1_c = audit_gate_C_and_hypotheticals(by_tag, gate_l, gate_neg)
    replays = audit_replays(by_tag)
    cmp_rc = compare_against_recheck(q1_c, gate_l, gate_neg, replays)
    adj_seed = audit_adjacent_grids_and_seeds(q1_c["values"])
    q3 = audit_q3_diagnostics(by_tag)

    report = {
        "request_id": "COAT3B0R3-HOLD-1229",
        "method": "independent_stdlib_only_no_tool_import_no_integration",
        "integrity": integrity,
        "gate_L": gate_l,
        "gate_NEG": gate_neg,
        "gate_C_and_hypotheticals": q1_c,
        "replays": replays,
        "comparison_vs_recheck_and_summary": cmp_rc,
        "q2_adjacent_grids_and_seeds": adj_seed,
        "q3_diagnostics": q3,
    }

    out_dir = Path(__file__).resolve().parent
    (out_dir / "independent_audit_result.json").write_text(
        json.dumps(report, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # Concise human-readable stdout summary
    print("=== [INTEGRITY] ===")
    print(f"SHA256SUMS: {integrity['n_listed']}/{integrity['n_actual_non_sums']} all_ok={integrity['all_sha256_ok']}")
    print(f"record_hashes 9/9 all_ok={integrity['record_hashes_all_ok']}")
    print(f"tool_sha256={integrity['tool_sha256']} prefix_13ac6bc5={integrity['tool_sha256_prefix_matches_readme']}")

    print("\n=== [Q1: INDEPENDENT GATES & RECHECK MATCH] ===")
    print(f"G3B0-R3-L={gate_l['pass']} G3B0-R3-NEG={gate_neg['pass']} G3B0-R3-C={q1_c['gate_C']} => {q1_c['verdict']} {q1_c['reasons']}")
    print(f"comparison_vs_recheck_and_summary all_exact_match={cmp_rc['all_exact_match']} diffs={cmp_rc['diffs']}")
    for k, v in q1_c["time_pairs"].items():
        c = cmp_rc["time_pair_comparisons"][k]
        print(f"  TP {k:14s}: {v['base']:.10f} -> {v['fine']:.10f} | rel={v['rel_diff']*100:.6f}% pass={v['pass']} | bit_eq={c['bit_eq']} max_diff={c['max_abs_diff']:.2e}")
    for k, v in q1_c["ladders"].items():
        c = cmp_rc["ladder_comparisons"][k]
        print(f"  LD {k:7s}: x={[round(z, 6) for z in v['x']]} | d1_rel={v['d1_rel']*100:.6f}% d2_rel={v['d2_rel']*100:.6f}% R={v['R']:.6f} ga={v['ga_ok']} sat={v['sat_ok']} ord={v['ord_frozen']} pass={v['pass']} | bit_eq={c['bit_eq']}")
    print("  Hypotheticals 13/13:", [(h["id"], h["local"], h["full"]) for h in q1_c["hypothetical_table"]])
    print("  Replays:", {t: (r["sha256_ok"], r["n_compared"], r["n_mismatches"]) for t, r in replays.items()})

    print("\n=== [Q2: ADJACENT GRID PAIRS EXCEEDING 5% (IN return_436862)] ===")
    for row in adj_seed["adjacent_exceeds_5pct"]:
        print(f"  {row['nu']:6s} {row['pair']:7s} ({row['arms']}) {row['metric']:14s}: {row['x_coarse']:.6f} -> {row['x_fine']:.6f} | "
              f"rel_fine={row['rel_fine_pct']:.4f}% rel_coarse={row['rel_coarse_pct']:.4f}% rel_mean={row['rel_mean_pct']:.4f}%")

    print("\n=== [Q2: ALL nu=1/2 & nu=1/4 P_bar_W / P_dwell ADJACENT PAIRS] ===")
    for row in adj_seed["adjacent_grid_pairs"]:
        if row["metric"] in ("P_bar_W", "P_dwell"):
            print(f"  {row['nu']:6s} {row['pair']:7s} ({row['arms']}) {row['metric']:7s}: "
                  f"rel_fine={row['rel_fine_pct']:.4f}% rel_coarse={row['rel_coarse_pct']:.4f}% (>5%={row['exceeds_5pct_fine']})")

    print("\n=== [Q2: 36c SEED CONTRASTS] ===")
    for row in adj_seed["seed_contrasts_36c"]:
        if row["metric"] in ("P_bar_W", "P_dwell"):
            print(f"  {row['pair']:12s} {row['metric']:7s}: {row['x_a']:.6f} vs {row['x_b']:.6f} | "
                  f"/a={row['rel_denom_a_pct']:.4f}% /b={row['rel_denom_b_pct']:.4f}%")

    print("\n=== [Q3: KE SHARE & DWELL OSCILLATION & U_EL] ===")
    print(f"  ke_dwell_last (all 9): min={q3['ke_dwell_all_min'][0]} {q3['ke_dwell_all_min'][1]*100:.4f}% .. max={q3['ke_dwell_all_max'][0]} {q3['ke_dwell_all_max'][1]*100:.4f}%")
    print(f"  ke_dwell_last (s404 7): min={q3['ke_dwell_s404_min'][0]} {q3['ke_dwell_s404_min'][1]*100:.4f}% .. max={q3['ke_dwell_s404_max'][0]} {q3['ke_dwell_s404_max'][1]*100:.4f}%")
    print(f"  ke_rel_start (all 9):  min={q3['ke_rel_all_min'][0]} {q3['ke_rel_all_min'][1]*100:.4f}% .. max={q3['ke_rel_all_max'][0]} {q3['ke_rel_all_max'][1]*100:.4f}%")
    for tag, d in q3["arms"].items():
        print(f"  {tag:2s} ({d['cells']:2d}c nu={d['nu']:3s} s{d['seed']}): pinched={str(d['pinched_disk_ids']):9s} "
              f"ke_tot={d['ke_over_e_tot_dwell_last_step_start_pct']:5.2f}% ke_pinched={d['ke_over_e_tot_pinched_release_start_pct']:6.3f}% "
              f"ke_3_6={d['ke_disks_3_6_over_e_tot_3_6_pct']:5.3f}% dwell_span={d['dwell_2nd_half_span_pct_of_P_dwell']:5.2f}% "
              f"u_el_3_6={d['u_el_disks_3_6_sum']:.3e} L_c={d['L_c_jn_corrected_total']:.4f}")


if __name__ == "__main__":
    main()
