#!/usr/bin/env python3
"""Deterministic read-only verification and counterexample suite for COAT3B0R3-PREREG-1216.

Runs zero MPM simulations, writes zero files, and uses only repository-relative paths.
Pins review commit a360abd40d009f1641c008b53633dc2d60e81ecd for git queries so output is
identical before and after committing this evidence directory.
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

REVIEW_PIN = "a360abd40d009f1641c008b53633dc2d60e81ecd"
DRAFT_COMMIT = "6fc4be09c"

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402
import coating_mpm_stage3b0_c0_diag as c0d  # noqa: E402


def _run(cmd: list[str], cwd: Path = REPO) -> tuple[int, str, str]:
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr


def _sha256_bytes(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _eval_r3_gc1(x1: float, x2: float, x3: float, rmin: float, rmax: float | None = None) -> dict[str, object]:
    g = r2._eval_gc1_scale_invariant(x1, x2, x3)
    r_val = g.get("R")
    ordr = bool(
        g.get("ord_ok")
        and (r_val is not None)
        and (float(r_val) >= rmin)
        and (rmax is None or float(r_val) <= rmax)
    )
    ok = bool(g.get("ga_ok") and (g.get("sat_ok") or ordr))
    return {**g, "r3_ord_ok": ordr, "r3_pass": ok}


def _solve_p(cells: tuple[int, int, int], target: float, lo: float = -5.0, hi: float = 10.0) -> float:
    def r_fn(p: float) -> float:
        if abs(p) < 1e-12:
            return math.log(cells[1] / cells[0]) / math.log(cells[2] / cells[1])
        return (cells[0] ** (-p) - cells[1] ** (-p)) / (cells[1] ** (-p) - cells[2] ** (-p))

    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if r_fn(mid) < target:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main() -> int:
    c0_dir = REPO / "docs/data/coating_stage3b0_c0_diag_20261215/return_412184"
    r2_dir = REPO / "docs/data/coating_stage3b0_r2_20261214/return_406840"
    geom_dir = REPO / "docs/reviews/coating_stage3b0_c0_diag_20261215"

    print("COAT3B0R3-PREREG-1216 INDEPENDENT VERIFICATION SUITE (AGY)")
    print(f"env: python={sys.version.split()[0]} numpy={np.__version__}")
    print(f"review_pin: {REVIEW_PIN}")

    # 1. C-0 return_412184 SHA256SUMS + tree integrity
    print("\n[1] C-0 RETURN_412184 INTEGRITY & RE-EVALUATION")
    rc_sha, out_sha, _ = _run(["sha256sum", "-c", "SHA256SUMS.txt"], cwd=c0_dir)
    ok_lines = [ln for ln in out_sha.splitlines() if ln.endswith(": OK")]
    disk_files = sorted(
        p.relative_to(c0_dir).as_posix()
        for p in c0_dir.rglob("*")
        if p.is_file()
    )
    symlinks = [p.relative_to(c0_dir).as_posix() for p in c0_dir.rglob("*") if p.is_symlink()]
    sha_entries = sorted(
        ln.split(None, 1)[1].lstrip("*")
        for ln in (c0_dir / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip()
    )
    extra_files = sorted(set(disk_files) - set(sha_entries))
    missing_files = sorted(set(sha_entries) - set(disk_files))
    print(f"  sha256sum_rc={rc_sha} ok={len(ok_lines)}/{len(sha_entries)} symlinks={len(symlinks)} extra={extra_files} missing={missing_files}")

    rc_ev, out_ev, _ = _run([
        sys.executable, "-I", "scripts/coating_mpm_stage3b0_c0_diag.py",
        "--evaluate-only", "--out", "docs/data/coating_stage3b0_c0_diag_20261215/return_412184",
        "--arm-set", "with_d4",
    ])
    ev_obj = json.loads(out_ev)
    stored_sum = json.loads((c0_dir / "c0_diag_summary.json").read_text(encoding="utf-8"))
    common_keys = sorted(set(ev_obj) & set(stored_sum))
    eval_diffs = [k for k in common_keys if ev_obj[k] != stored_sum[k]]
    extra_sum_keys = sorted(set(stored_sum) - set(ev_obj))
    print(f"  evaluate_only_rc={rc_ev} matched_keys={len(common_keys) - len(eval_diffs)}/{len(common_keys)} diffs={eval_diffs} summary_only={extra_sum_keys}")

    rc_vo, out_vo, _ = _run([
        sys.executable, "-I", "scripts/coating_mpm_stage3b0_c0_diag.py",
        "--verify-out", "--out", "docs/data/coating_stage3b0_c0_diag_20261215/return_412184",
        "--arm-set", "with_d4",
    ])
    vo_obj = json.loads(out_vo)
    rc_db, out_db, _ = _run([
        sys.executable, "-I", "scripts/coating_mpm_stage3b0_c0_diag.py",
        "--read-dry-bench", "docs/data/coating_stage3b0_c0_diag_20261215/return_412184/c0d_dry_bench.json",
    ])
    q4 = ev_obj["q4_rule"]
    print(f"  verify_out_rc={rc_vo} pass={vo_obj.get('pass')} read_dry_bench_rc={rc_db} decision={out_db.strip()}")
    print(f"  q4_rule: outcome={q4['outcome']} rel_diff_P_bar_W={q4['rel_diff_P_bar_W_36_to_48']:.16f} rel_diff_P_dwell_info={q4['rel_diff_P_dwell_36_to_48_info']:.16f}")
    print(f"  d0_replay: primary_bit_equal={ev_obj['d0_replay']['primary_bit_equal']} secondary_bit_equal={ev_obj['d0_replay']['secondary_bit_equal']} r2_cells_mixable={ev_obj['r2_cells_mixable']}")

    # 2. Frozen pins, pin diffs, plan timestamps, R2_REF 77/77 (63 numeric) check
    print("\n[2] FROZEN CODE PINS, GIT DIFF SCOPE, PLAN TIMESTAMPS, R2_REF CHECK")
    code_files = stored_sum["code_sha256"]["files"]
    pin_mism = [
        relp for relp, exp_h in sorted(code_files.items())
        if _sha256_bytes(REPO / relp) != exp_h
    ]
    print(f"  code_sha256_pins_matched={len(code_files) - len(pin_mism)}/{len(code_files)} frozen_pins_ok={stored_sum['code_sha256']['frozen_pins_ok']} mismatches={pin_mism}")
    for sp in (
        "scripts/coating_mpm_stage3a.py",
        "scripts/coating_mpm_stage3b.py",
        "scripts/coating_mpm_impact_pilot.py",
        "scripts/coating_mpm_stage3b_r2.py",
        "scripts/coating_mpm_stage3b0_c0_diag.py",
    ):
        print(f"  sha256_prefix {sp}={_sha256_bytes(REPO / sp)[:12]}")

    for commit in (DRAFT_COMMIT, REVIEW_PIN):
        _, out_sd, _ = _run(["git", "diff", "--stat", f"{commit}^", commit, "--", "scripts", "docs/data"])
        print(f"  diff_scripts_data({commit[:9]})={'EMPTY' if not out_sd.strip() else out_sd.strip()}")

    _, out_plan, _ = _run(["git", "show", "658818e74:docs/reviews/coating_3b0r2_hold_disposition_plan_20261215.md"])
    plan_hits = [
        f"L{idx}" for idx, ln in enumerate(out_plan.splitlines(), 1)
        if any(k in ln for k in ("격자마다 시간쌍", "시간 검사는 36c 쌍으로", "P_dwell 은 C-1 그대로"))
    ]
    print(f"  pre_c0_plan_658818e74_key_lines={plan_hits}")

    r2_ref_total = 0
    r2_ref_nonmeta = 0
    r2_ref_mism: list[str] = []
    r2_sha_mism: list[str] = []
    for aid, ref in sorted(c0d.R2_REF.items()):
        p = r2_dir / aid / "arm_receipt.json"
        rec = json.loads(p.read_text(encoding="utf-8"))
        if _sha256_bytes(p) != c0d.R2_RECEIPT_SHA256[aid]:
            r2_sha_mism.append(aid)
        for k, want in ref.items():
            if k in ("nu_exact", "dt_hex"):
                continue
            r2_ref_total += 1
            if k not in ("cells", "seed"):
                r2_ref_nonmeta += 1
            got = rec.get(k)
            if isinstance(want, float):
                if not (isinstance(got, (int, float)) and float(got).hex() == want.hex()):
                    r2_ref_mism.append(f"{aid}:{k}")
            elif got != want:
                r2_ref_mism.append(f"{aid}:{k}")
    print(f"  R2_REF_bit_check: total={r2_ref_total} nonmeta={r2_ref_nonmeta} mismatches={r2_ref_mism} sha_mismatches={r2_sha_mism}")

    # 3. Geometry s404 & s303 + s404 coating trace grep + y_top0 / pinch depth
    print("\n[3] GEOMETRY s404 & s303 + COATING TRACE CHECK")
    for sd, fn in ((404, "geom_s404_20261216.json"), (303, "geom_s303_20261215.json")):
        rep = c0d.geom_report(seeds=(sd,), cells=(18, 24, 36, 48))
        gen = json.dumps(rep, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
        stored = (geom_dir / fn).read_text(encoding="utf-8")
        print(f"  geom seed={sd}: byte_equal={gen == stored} rule_pass={rep['all_registered_grid_rule_pass']} sha12={hashlib.sha256(gen.encode()).hexdigest()[:12]}")
    for sd in (101, 202, 303, 404):
        e = c0d.geom_report(seeds=(sd,), cells=(18,))["entries"][0]
        depth = e["y_top0"] - 0.44
        print(f"  seed={sd}: y_top0={e['y_top0']:.10f} (5dp={e['y_top0']:.5f}) pinch_depth={depth:.10f} (4dp={depth:.4f})")

    _, out_grep, _ = _run([
        "git", "grep", "-lE", r"_S404\b|seed[\"']?[ =:]+404\b|\bs404\b",
        REVIEW_PIN, "--", "scripts", "docs/data/coating_*", "docs/collab",
        "docs/reviews/*coat*", ":!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*",
    ])
    grep_files = [ln.split(":", 1)[1] for ln in out_grep.splitlines() if ":" in ln]
    print(f"  git_grep_s404_coating_files={grep_files}")

    # 4. C-0 8-arm audit: 10x8 cross checks, ULP - W_b (4/4), env_host vs compute env, L-A margins
    print("\n[4] C-0 8 ARMS, ULP - W_b (4/4), ENV DISCREPANCY, L-A MARGINS")
    u_ref7 = 7.0 * cm.U_REF
    c0_ms: dict[str, float] = {}
    c0_dt_hex: dict[str, str] = {}
    cc_total = 0
    cc_pass = 0
    ulp_checks = 0
    ulp_pass = 0
    for ad in sorted(c0_dir.glob("C0D_*")):
        rec = json.loads((ad / "diag_receipt.json").read_text(encoding="utf-8"))
        tag = ad.name.split("_")[1]
        c0_ms[tag] = rec["ms_per_step"]
        c0_dt_hex[tag] = rec["arm"]["dt_hex"]
        cc = rec["observer"]["consistency"]
        cc_total += len(cc)
        cc_pass += sum(1 for v in cc.values() if v is True)
        bp = rec["observer"]["blade_positive_work_by_phase"]
        lp = rec["ledger_pinch_dwell"]
        e_ref = max(lp["max_w_b"], u_ref7)
        lim_a = 1e-12 * e_ref
        if bp["PINCH"]["n_w_blade_positive"] > 0:
            p = bp["PINCH"]
            ulp_kb = math.ulp(p["k_ga_at_max"])
            expected_dp = ulp_kb - p["w_b_at_max"]
            bit_ok = p["max_w_blade_positive"].hex() == expected_dp.hex()
            ulp_checks += 1
            if bit_ok:
                ulp_pass += 1
            lim_b = 1e-12 * max(abs(p["w_b_at_max"]), u_ref7)
            rem_2nd = p["sum_w_blade_positive"] - p["max_w_blade_positive"]
            print(
                f"  {tag}: n_pos={p['n_w_blade_positive']} max_dp={p['max_w_blade_positive']:.6e} "
                f"ulp_minus_Wb_bit_eq={bit_ok} margin_b={lim_b / p['max_w_blade_positive']:.2e} "
                f"margin_a={lim_a / lp['sum_pos_subproj']:.2e} rem_other_events={rem_2nd:.3e}"
            )
    env_host = json.loads((c0_dir / "env_host.json").read_text(encoding="utf-8"))
    d0_env = json.loads((c0_dir / "C0D_D0_C18_DT36_S202/diag_receipt.json").read_text(encoding="utf-8"))["env"]
    r2_36h = json.loads((r2_dir / "S3B0R2_C36_MU50_DT36H_S202/arm_receipt.json").read_text(encoding="utf-8"))
    print(f"  cross_checks={cc_pass}/{cc_total} ulp_minus_Wb_bit_equal={ulp_pass}/{ulp_checks}")
    print(
        f"  env_compare: env_host_cpus={env_host['os_cpu_count']} compute_d0_cpus={d0_env['os_cpu_count']} "
        f"d0_has_cpu_model={'cpu_model' in d0_env} d0_blas_keys={sorted(d0_env['blas_lapack']['blas'].keys())} "
        f"r2_receipt_has_env={'env' in r2_36h}"
    )

    r2_min_margin = math.inf
    r2_min_arm = ""
    for ad in sorted(r2_dir.glob("S3B0R2_*")):
        rec = json.loads((ad / "arm_receipt.json").read_text(encoding="utf-8"))
        ls = rec["ledger_summary"]
        sp = ls["sum_pos_subproj"]
        if sp > 0.0:
            m = (1e-12 * max(ls["max_w_b"], u_ref7)) / sp
            if m < r2_min_margin:
                r2_min_margin = m
                r2_min_arm = ad.name
    print(f"  r2_tightest_LA_margin: arm={r2_min_arm} margin={r2_min_margin:.3e} r2_R7_wall_h={r2_36h['elapsed_s'] / 3600.0:.4f}")

    # 5. Steps, dt hex, R(p), Richardson ratios, pre-launch probe thresholds, §5-0 table
    print("\n[5] ARITHMETIC REPRODUCTION: STEPS, DT HEX, R(p), PROBE FORMULA, §5-0 TABLE")
    d36 = float.fromhex("0x1.3a109b750f4b7p-12")
    t_ph = [0.145 / cm.V_B, 1.0, 0.08 / cm.V_B, 2.0]
    n_steps = lambda c, nu: sum(math.ceil(t / (d36 * 36.0 / c * nu)) for t in t_ph)
    step_list = []
    dt_matches = []
    for c, nu, ref_tag in (
        (18, 0.5, "D0"), (24, 0.5, "D6"), (36, 0.5, "D7"),
        (18, 0.25, "D1"), (24, 0.25, "D2"), (36, 0.25, "D3"),
        (48, 0.5, "D4"), (48, 0.25, None),
    ):
        dt = d36 * 36.0 / c * nu
        st_f = n_steps(c, nu)
        st_r2 = sum(p[1] for p in r2.build_stage3b_r2_phases(dt))
        assert st_f == st_r2
        step_list.append(st_f)
        if ref_tag is not None:
            dt_matches.append(dt.hex() == c0_dt_hex[ref_tag])
    print(f"  steps_8_configs={step_list} dt_hex_all_7_match={all(dt_matches)}")

    for c in ((18, 24, 36), (24, 36, 48)):
        r05 = (c[0] ** -0.5 - c[1] ** -0.5) / (c[1] ** -0.5 - c[2] ** -0.5)
        r3 = (c[0] ** -3 - c[1] ** -3) / (c[1] ** -3 - c[2] ** -3)
        r0 = math.log(c[1] / c[0]) / math.log(c[2] / c[1])
        print(f"  R{c}: R(0.5)={r05:.6f} R(3)={r3:.6f} R(0+)={r0:.6f}")
    print(
        f"  p_inverses: p(24-36-48,1.677)={_solve_p((24,36,48),1.677):.6f} "
        f"p(18-24-36,0.843)={_solve_p((18,24,36),0.843):.6f} "
        f"p(24-36-48,0.843)={_solve_p((24,36,48),0.843):.6f} "
        f"p(24-36-48,6.97)={_solve_p((24,36,48),6.97):.6f}"
    )
    rich_05 = (1.0 / ((4 / 3) ** 0.5 - 1.0)) / (1.0 / ((3 / 2) ** 0.5 - 1.0))
    rich_10 = (1.0 / ((4 / 3) ** 1.0 - 1.0)) / (1.0 / ((3 / 2) ** 1.0 - 1.0))
    print(f"  richardson_36to48_over_24to36: p=0.5->{rich_05:.6f} p=1.0->{rich_10:.6f}")

    db = json.loads((c0_dir / "c0d_dry_bench.json").read_text(encoding="utf-8"))
    r3_arms = [
        ("R1", 18, 0.5, max(c0_ms["D0"], c0_ms["D5"]), 36),
        ("R2", 24, 0.5, c0_ms["D6"], 36),
        ("R3", 36, 0.5, c0_ms["D7"], 36),
        ("R4", 18, 0.25, c0_ms["D1"], 36),
        ("R5", 24, 0.25, c0_ms["D2"], 36),
        ("R6", 36, 0.25, c0_ms["D3"], 36),
        ("R7", 36, 0.5, c0_ms["D7"], 36),
        ("R8", 36, 0.5, c0_ms["D7"], 36),
        ("R9", 48, 0.5, c0_ms["D4"], 48),
    ]
    sum_h = 0.0
    for aid, c, nu, ms, pc in r3_arms:
        h = ms * n_steps(c, nu) / 3.6e6
        sum_h += h
        p0 = db[f"probe{pc}"]["ms_per_step"]
        lim_p = p0 * 35.75 / (1.5 * h)
        if aid in ("R3", "R6", "R9"):
            print(f"  probe_{aid}: h={h:.4f} x1.5={1.5*h:.4f} max_probe{pc}={lim_p:.2f}ms ({lim_p/p0:.4f}x)")
    r9_anc = db["ratio_48_over_36"] * db["anchor_ms_per_step_36c"] * n_steps(48, 0.5) / 3.6e6
    rss_sum = db["probe48"]["peak_rss_gb"] + 8.0 * db["probe36"]["peak_rss_gb"]
    print(f"  sum_core_h={sum_h:.4f} C0_anchor_R9_x1.5={1.5*r9_anc:.4f}h rss_9w={rss_sum:.4f}GB")

    t202: dict[tuple[int, str], dict] = {}
    for row in stored_sum["table_s202"]:
        t202.setdefault((row["cells"], row["nu_exact"]), row)
    t101 = {(row["cells"], row["nu_exact"]): row for row in stored_sum["table_s101"]}
    s50_checks = [
        ("gate_PbarW_24_36_48_f2", _eval_r3_gc1(*(t202[(c, "1/2")]["P_bar_W"] for c in (24, 36, 48)), 1.677)["r3_pass"]),
        ("f3_PbarW_24_36_48_cap", _eval_r3_gc1(*(t202[(c, "1/2")]["P_bar_W"] for c in (24, 36, 48)), 1.677, 4.108)["r3_pass"]),
        ("gate_Pdwell_18_24_36", _eval_r3_gc1(*(t202[(c, "1/2")]["P_dwell"] for c in (18, 24, 36)), 0.843)["r3_pass"]),
        ("a3_Pdwell_24_36_48", _eval_r3_gc1(*(t202[(c, "1/2")]["P_dwell"] for c in (24, 36, 48)), 1.677)["r3_pass"]),
        ("c2_2W_24_36_48", _eval_r3_gc1(*(t202[(c, "1/2")]["P_bar_W_double"] for c in (24, 36, 48)), 1.677)["r3_pass"]),
        ("c3_Whalf_24_36_48", _eval_r3_gc1(*(t202[(c, "1/2")]["P_bar_W_half"] for c in (24, 36, 48)), 1.677)["r3_pass"]),
        ("C1_PbarW_18_24_36", _eval_r3_gc1(*(t202[(c, "1/2")]["P_bar_W"] for c in (18, 24, 36)), 0.843)["r3_pass"]),
        ("pair_18c_PbarW", r2._rel_pair_strict(t202[(18, "1/2")]["P_bar_W"], t202[(18, "1/4")]["P_bar_W"])["pass"]),
        ("pair_24c_PbarW", r2._rel_pair_strict(t202[(24, "1/2")]["P_bar_W"], t202[(24, "1/4")]["P_bar_W"])["pass"]),
        ("pair_36c_PbarW", r2._rel_pair_strict(t202[(36, "1/2")]["P_bar_W"], t202[(36, "1/4")]["P_bar_W"])["pass"]),
        ("nu14_PbarW_18_24_36", r2._eval_gc1_scale_invariant(*(t202[(c, "1/4")]["P_bar_W"] for c in (18, 24, 36)))["pass"]),
        ("nu14_Pdwell_18_24_36", r2._eval_gc1_scale_invariant(*(t202[(c, "1/4")]["P_dwell"] for c in (18, 24, 36)))["pass"]),
        ("s101_Pdwell_18_24_36", r2._eval_gc1_scale_invariant(*(t101[(c, "1/2")]["P_dwell"] for c in (18, 24, 36)))["pass"]),
    ]
    print("  s50_verdicts=" + ", ".join(f"{k}:{v}" for k, v in s50_checks))

    # 6. Counterexamples for P1-01, P1-02, P2-02, P2-04, P2-05, Q4
    print("\n[6] ADVERSARIAL COUNTEREXAMPLES")
    # P1-01: NaN/inf erasure by frozen _sanitize_json + conflated NONFINITE_OR_MISSING + TECH-tool > TECH-arm hijack
    w_nan = float("nan")
    sp_blade = 0.0 + max(w_nan, 0.0)
    sp_sub = ((0.0 + 0.0) + sp_blade) + 0.0
    san = s3b._sanitize_json({"sum_pos_blade": sp_blade, "sum_pos_subproj": sp_sub, "pos_inf": float("inf"), "neg_inf": float("-inf")})
    base_gl = {
        "max_w_b": 1e-4, "max_Pi": 0.0, "cum_D_xfer": 0.0, "cum_D_pl": 0.0, "cum_D_coh": 0.0,
        "cum_E_exit": 0.0, "max_identity_rel_residual": 0.0,
        "max_registered_identity_rel_residual": 0.0, "max_registered_step_identity_rel_residual": 0.0,
        "max_registered_cum_identity_rel_residual": 0.0,
        "d_xfer_sign_ok": True, "d_pl_sign_ok": True, "d_coh_sign_ok": True,
    }
    err_miss = s3b._verify_finite_gl(dict(base_gl))["errors"]
    err_nan = s3b._verify_finite_gl({**base_gl, "sum_pos_subproj": w_nan})["errors"]
    err_none = s3b._verify_finite_gl({**base_gl, "sum_pos_subproj": None})["errors"]
    print(
        f"  P1-01: max(nan,0.0)={sp_blade} sanitize_all_none={all(v is None for v in san.values())} "
        f"bit_eq(nan,nan)={c0d._bit_eq(w_nan, w_nan)} bit_eq(nan,None)={c0d._bit_eq(w_nan, None)} "
        f"gl_err_identical={err_miss == err_nan == err_none} err={err_miss}"
    )

    # P1-02: COMPLETE_ALL_EXITED & DOMAIN_EXIT_PINCH hijack to TECH-tool
    phases_36h = r2.build_stage3b_r2_phases(d36 * 0.5)
    b36 = {}
    s_acc = 0
    for pn, n_ph, dt_ph, _, _ in phases_36h:
        b36[pn] = (s_acc + 1, s_acc + n_ph, n_ph, dt_ph)
        s_acc += n_ph
    exit_step = 80000
    obs_calls_all_exit = exit_step
    obs_rel_calls = exit_step - b36["RELEASE"][0] + 1
    print(
        f"  P1-02A(COMPLETE_ALL_EXITED@step={exit_step}): planned={s_acc} obs_calls={obs_calls_all_exit} "
        f"obs_REL={obs_rel_calls}/{b36['RELEASE'][2]} obs_HF=0/{b36['HOLD_FREE'][2]} -> violates_sec6_1_L259=True"
    )
    print(
        f"  P1-02B(DOMAIN_EXIT_PINCH@step=500): steps_done=500/{s_acc} n_unobserved=6 P_dwell=None "
        f"obs_PINCH=500/{b36['PINCH'][2]} -> triggers_TECH_tool_over_FAIL=True"
    )

    # Q1 (L-A): sub-threshold sum, non-blade single step, step-swap
    lim_b = 1e-12 * u_ref7
    lim_a = 1e-12 * 1.0e-4
    print(
        f"  Q1_LA: lim_b={lim_b:.3e} lim_a={lim_a:.3e} "
        f"4x2.6e-17_caught_by_a={(2.6e-17 <= lim_b) and (4*2.6e-17 > lim_a)} "
        f"SE_SE_5e-17_passes={(5e-17 > lim_b) and (5e-17 <= lim_a)} "
        f"swap_5e-17_onto_Wb1e-4_passes={(5e-17 <= 1e-12*1e-4)}"
    )

    # P2-04: _eval_gc1_scale_invariant R=inf -> None & _rel_pair_strict(nan, 0.0) -> ZERO_DENOMINATOR
    g_eq23 = r2._eval_gc1_scale_invariant(0.5, 0.45, 0.45)
    rp_nan0 = r2._rel_pair_strict(float("nan"), 0.0)
    print(f"  P2-04: gc1(0.5,0.45,0.45).R={g_eq23['R']!r} rel_pair(nan,0.0).reason={rp_nan0['reason']!r}")

    # Q4 (GC-1 f2): step-plateau pass, honest p=0.45 reject, honest p=2.5 d1>15% reject, truncation p=0.4995
    c_plat = _eval_r3_gc1(0.55, 0.49, 0.4899, 1.677)
    c_plat_f3 = _eval_r3_gc1(0.55, 0.49, 0.4899, 1.677, 4.108)
    x_p045 = [0.5 + 0.4 * (c ** -0.45) for c in (24, 36, 48)]
    c_p045 = _eval_r3_gc1(*x_p045, 1.677)
    p_h = 2.5
    a_h = 0.045 * 0.5 / (36 ** (-p_h) - 48 ** (-p_h) - 0.045 * 48 ** (-p_h))
    x_p25 = [0.5 + a_h * (c ** (-p_h)) for c in (24, 36, 48)]
    c_p25 = _eval_r3_gc1(*x_p25, 1.677)
    x_tr = [0.5 + 0.3 * (c ** -0.4995) for c in (24, 36, 48)]
    c_tr_1677 = _eval_r3_gc1(*x_tr, 1.677)
    c_tr_exact = _eval_r3_gc1(*x_tr, (6 ** 0.5 - 2.0) / (2.0 - 3 ** 0.5))
    print(
        f"  Q4_GC1: step_plateau(R={c_plat['R']:.1f}) f2={c_plat['r3_pass']} f3={c_plat_f3['r3_pass']} | "
        f"honest_p045(R={c_p045['R']:.4f}) f2={c_p045['r3_pass']} | "
        f"honest_p25(d1={100*c_p25['d1_rel']:.2f}%,R={c_p25['R']:.2f}) f2={c_p25['r3_pass']} | "
        f"trunc_p04995(R={c_tr_1677['R']:.6f}) R>=1.677:{c_tr_1677['r3_pass']} R>=R(0.5):{c_tr_exact['r3_pass']}"
    )

    # P2-05 (Q5): dt confounding bidirectional counterexamples
    x_sp_a = {24: 0.500, 36: 0.489, 48: 0.478}
    f_a = lambda c, nu: x_sp_a[c] + 0.060 * (((36.0 / c) * nu) ** 3)
    gs_a = _eval_r3_gc1(x_sp_a[24], x_sp_a[36], x_sp_a[48], 1.677)
    gn_a = _eval_r3_gc1(f_a(24, 0.5), f_a(36, 0.5), f_a(48, 0.5), 1.677)
    tp_a = [r2._rel_pair_strict(f_a(c, 0.5), f_a(c, 0.25))["pass"] for c in (24, 36, 48)]

    x_sp_b = {c: 0.50 + 3.0 / c for c in (24, 36, 48)}
    f_b = lambda c, nu: x_sp_b[c] - 0.060 * (((36.0 / c) * nu) ** 2)
    gs_b = _eval_r3_gc1(x_sp_b[24], x_sp_b[36], x_sp_b[48], 1.677)
    gn_b = _eval_r3_gc1(f_b(24, 0.5), f_b(36, 0.5), f_b(48, 0.5), 1.677)
    tp_b = [r2._rel_pair_strict(f_b(c, 0.5), f_b(c, 0.25))["pass"] for c in (24, 36, 48)]
    print(
        f"  P2-05A(false_pass): sp_f2={gs_a['r3_pass']}(R={gs_a['R']:.3f}) tp_all={all(tp_a)} "
        f"nu05_f2={gn_a['r3_pass']}(R={gn_a['R']:.3f},d2={100*gn_a['d2_rel']:.2f}%)"
    )
    print(
        f"  P2-05B(false_fail): sp_f2={gs_b['r3_pass']}(R={gs_b['R']:.3f}) tp_all={all(tp_b)} "
        f"nu05_f2={gn_b['r3_pass']}(R={gn_b['R']:.3f},d2={100*gn_b['d2_rel']:.2f}%)"
    )

    # 7. Target file hygiene
    print("\n[7] TARGET FILE HYGIENE")
    for relp in (
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
        "docs/reviews/coating_stage3b0_c0_diag_20261215/geom_s404_20261216.json",
        "docs/data/coating_stage3b0_c0_diag_20261215/README.md",
    ):
        raw = (REPO / relp).read_bytes()
        txt = raw.decode("utf-8")
        cr = raw.count(b"\r")
        bom = raw.startswith(b"\xef\xbb\xbf")
        leaks = (
            len(re.findall(r"(?<![0-9.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])", txt))
            + len(re.findall(r"/(?:home|Users)/[A-Za-z0-9_]|[A-Za-z]:\\+Users\\+", txt))
            + len(re.findall(r"[A-Za-z0-9._+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+", txt))
        )
        print(f"  {relp}: bytes={len(raw)} cr={cr} bom={bom} leaks={leaks}")

    print("\nALL_CHECKS_COMPLETED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
