#!/usr/bin/env python3
"""Deterministic independent verification & edge-probe suite for COAT3B0R3-V04-RECHECK-1216.

Pinned to claude/stoic-knuth-NObVQ-backup @ b0cc396bd7c748f9ac20b864c930e886a5fa813c.
Read-only on repository files; zero MPM time-stepping runs; excludes all Request §6 restricted paths.
"""
from __future__ import annotations

import hashlib
import math
import subprocess
import sys
import traceback
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
REVIEW_PIN = "b0cc396bd7c748f9ac20b864c930e886a5fa813c"
PREV_PIN = "7e31387a6"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_git(*args: str) -> str:
    p = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True)
    return p.stdout.strip()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    # ------------------------------------------------------------------
    # S0: Scope, frozen asset pins, target hygiene, doc_refs
    # ------------------------------------------------------------------
    section("S0_SCOPE_AND_FROZEN_PINS")
    frozen_expected = {
        "scripts/coating_mpm_stage3a.py": "4a06dcd79bce0d3c9e1cf6478b5929fcf4e512a493df30660eb155001446e6e2",
        "scripts/coating_mpm_stage3b.py": "b31cb64b7c203875c8120d7838481b19e4878428aa1748cbe194aebffec44a31",
        "scripts/coating_mpm_impact_pilot.py": "793931b45c6ba1d7ec987e4b3ce44228186cd9fed32815ad7b85062ec440a4e8",
        "scripts/coating_mpm_stage3b_r2.py": "ab689901ba368029b46a0361c4f23953e4b2e87e43859efc3e6432331de84c33",
        "scripts/coating_mpm_stage3b0_c0_diag.py": "d3bd6cedc796262d6ee365cca4f9ed2395be06b94a62eb4ff159510a667a83df",
    }
    for rel, want in frozen_expected.items():
        got = sha256_file(REPO / rel)
        assert got == want, (rel, got, want)
        print(f"FROZEN_OK {rel} {got[:12]} bytes={len((REPO / rel).read_bytes())}")

    diff_scope = run_git(
        "diff", "--numstat", PREV_PIN, REVIEW_PIN, "--",
        "scripts/coating_*", "scripts/test_coating_*", "docs/data",
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
    )
    scope_lines = [ln for ln in diff_scope.splitlines() if ln.strip()]
    print("DIFF_SCOPE_LINES:", len(scope_lines))
    for ln in scope_lines:
        print(" ", ln)
    assert scope_lines == ["47\t22\tdocs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"]

    target_rel = "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md"
    target_raw = (REPO / target_rel).read_bytes()
    assert b"\r" not in target_raw and not target_raw.startswith(b"\xef\xbb\xbf")
    print(f"TARGET_HYGIENE_OK {target_rel} cr=0 bom=0 bytes={len(target_raw)}")

    p_doc = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / "check_doc_refs.py"), "--quiet"],
        cwd=REPO,
        capture_output=True,
        text=True,
        check=False,
    )
    assert p_doc.returncode == 0, (p_doc.returncode, p_doc.stdout, p_doc.stderr)
    print(f"CHECK_DOC_REFS rc={p_doc.returncode}")

    # ------------------------------------------------------------------
    # S1: Prior v0.3 evidence regression & v0.4 cited frozen line checks
    # ------------------------------------------------------------------
    section("S1_V03_EVIDENCE_REGRESSION_AND_LINE_CITATIONS")
    v03_ev = REPO / "docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck.py"
    v03_out = REPO / "docs/reviews/agy_coat3b0r3_v03_recheck_evidence_20261216/verify_coat3b0r3_v03_recheck_output.txt"
    p_v03 = subprocess.run([sys.executable, "-I", "-u", str(v03_ev)], cwd=REPO, capture_output=True, check=True)
    assert p_v03.stderr == b""
    got_lines = p_v03.stdout.decode("utf-8").splitlines()
    ref_lines = v03_out.read_text(encoding="utf-8").splitlines()
    assert len(got_lines) == len(ref_lines) and len(p_v03.stdout) == len(v03_out.read_bytes()) == 3338
    diffs = [(i + 1, r, g) for i, (r, g) in enumerate(zip(ref_lines, got_lines)) if r != g]
    assert len(diffs) == 1
    assert diffs[0][1].endswith("bytes=130409") and diffs[0][2].endswith("bytes=150178")
    print(f"V03_EVIDENCE_REPLAY_OK rc=0 bytes={len(p_v03.stdout)} lines_same={len(got_lines)-1}/{len(got_lines)} diff_line={diffs[0][0]} old_bytes=130409 new_bytes=150178")

    line_checks = [
        ("scripts/coating_mpm_stage3b_r2.py", 215, 'raise ValueError(f"non-finite {name}")'),
        ("scripts/coating_mpm_stage3b_r2.py", 271, 'jn_arr = _validate_strict_real_array(jn, ndim=1, name="jn")'),
        ("scripts/coating_mpm_stage3b_r2.py", 347, 'raise ValueError(f"invalid per-disk input at disk {d}")'),
        ("scripts/coating_mpm_stage3b_r2.py", 400, "except Exception as exc:"),
        ("scripts/coating_mpm_stage3b_r2.py", 403, 'raise RuntimeError(f"TECH_HOLD locked upstream hash mismatch: {lock_errs}")'),
        ("scripts/coating_mpm_stage3b_r2.py", 517, "ke_release_sum_consistent = bool("),
        ("scripts/coating_mpm_stage3b_r2.py", 527, "if j_bn_v > 0.0:"),
        ("scripts/coating_mpm_stage3b_r2.py", 581, "lat = compute_lc_jn_corrected_lattice("),
        ("scripts/coating_mpm_stage3b_r2.py", 593, 'u_el_per_disk = [float(v) for v in res.get("u_el_release_start_per_disk"'),
        ("scripts/coating_mpm_stage3b_r2.py", 594, 'lc_theta_total = float(res.get("L_c_theta_total", 0.0))'),
        ("scripts/coating_mpm_stage3b_r2.py", 595, "pin_info = compute_pinched_subset_and_lambdas("),
        ("scripts/coating_mpm_stage3b_r2.py", 611, '"L_c_jn_per_disk_raw": [float(v) for v in res.get("L_c_jn_per_disk"'),
        ("scripts/coating_mpm_stage3b_r2.py", 612, '"L_c_jn_total_raw": float(res.get("L_c_jn_total", 0.0))'),
        ("scripts/coating_mpm_stage3b.py", 156, "return _sanitize_json(obj.tolist())"),
        ("scripts/coating_mpm_stage3b.py", 158, "return {str(k): _sanitize_json(v) for k, v in obj.items()}"),
        ("scripts/coating_mpm_stage3b.py", 160, "return [_sanitize_json(v) for v in obj]"),
        ("scripts/coating_mpm_stage3b.py", 1213, "ke_release_start = kp_cur"),
        ("scripts/coating_mpm_stage3b.py", 1399, "if not np.isfinite(x).all():"),
        ("scripts/coating_mpm_stage3b.py", 1400, "raise ArithmeticError("),
        ("scripts/coating_mpm_stage3b.py", 1671, "pbar_w = s2c._exact_pinch_window_stats("),
        ("scripts/coating_mpm_stage3b.py", 1920, '"ke_release_start_cluster": ke_release_start,'),
        ("scripts/coating_mpm_cluster_stage2c.py", 326, "best_mean = -1.0"),
        ("scripts/coating_mpm_stage3b0_c0_diag.py", 498, "except Exception:"),
        ("scripts/coating_mpm_stage3b0_c0_diag.py", 504, "except Exception:"),
    ]
    for rel, lineno, needle in line_checks:
        lines = (REPO / rel).read_text(encoding="utf-8").splitlines()
        got_line = lines[lineno - 1].strip()
        assert needle in got_line, (rel, lineno, needle, got_line)
    print(f"CITED_FROZEN_LINES_VERIFIED count={len(line_checks)} all_exact=True")

    # ------------------------------------------------------------------
    # S2: Request §4 (1)-(5), R3VA-P101 hook check, R3VC-P203 swap, V04 P3 probes
    # ------------------------------------------------------------------
    section("S2_V04_CHECKS_AND_EDGE_PROBES")

    # (1) R3VC-P301: S10 0.05/1.5 vs 0.0333, S9 zero & negative denominator
    g_s10 = r2._eval_gc1_scale_invariant(1.10332, 1.03332, 1.0)
    lim_x3 = abs(g_s10["x"][2])
    pass_exact = abs(g_s10["d2"]) <= (0.05 / 1.5) * lim_x3
    pass_trunc = abs(g_s10["d2"]) <= 0.0333 * lim_x3
    assert pass_exact is True and pass_trunc is False
    s9_zero = r2._rel_pair_strict(0.4901, 0.0)["reason"]
    s9_neg = r2._rel_pair_strict(0.4901, -1.0)
    assert s9_zero == "ZERO_DENOMINATOR" and s9_neg["pass"] is False and s9_neg["rel_diff"] > 1.0
    print(f"REQ4_1_S10_S9 d2_rel={g_s10['d2_rel']:.6f} exact={pass_exact} trunc={pass_trunc} s9_zero={s9_zero} s9_neg_rel={s9_neg['rel_diff']:.4f}")

    # (2) Codex Q5: ord_ok=False with R=None (normal null)
    for x_t, exp_sat in (((1.01, 1.0, 1.0), True), ((1.03, 1.0, 1.0), False)):
        gg = r2._eval_gc1_scale_invariant(*x_t)
        assert gg["R"] is None and gg["ord_ok"] is False and gg["sat_ok"] is exp_sat and gg["ga_ok"] is True
        print(f"REQ4_2_Q5_NORMAL_NULL x={x_t} R={gg['R']!r} ord={gg['ord_ok']} sat={gg['sat_ok']} ga={gg['ga_ok']}")

    # (3) R3VA-P201: PINCH NaN -> -1.0 when all windows touch NaN, finite positive when earlier window clean
    o_neg = s3b.s2c._exact_pinch_window_stats([0.1, 0.1, 0.1], [0.1, math.nan, 0.2], 0.15)
    o_pos = s3b.s2c._exact_pinch_window_stats([0.1] * 5, [0.1, 0.1, 0.1, 0.1, math.nan], 0.15)
    assert o_neg["max_p_blade_window_mean_over_sy"] == -1.0 and math.isnan(o_neg["p_blade_pinch_tail_mean_over_sy"])
    assert math.isclose(o_pos["max_p_blade_window_mean_over_sy"], 0.1, rel_tol=1e-14) and o_pos["max_p_blade_window_mean_over_sy"] > 0.0
    assert math.isnan(o_pos["p_blade_pinch_tail_mean_over_sy"])
    print(f"REQ4_3_PINCH_NAN neg_case={o_neg['max_p_blade_window_mean_over_sy']!r} pos_case={o_pos['max_p_blade_window_mean_over_sy']!r}")

    # (4) R3VA-P101 Path 2: L517 comparison yields bool False on NaN AND on finite mismatch
    for lab, ks, kp in (("ke_sum_nan", math.nan, 1.0), ("kp_nan", 1.0, math.nan), ("finite_mismatch", 1.0, 2.0)):
        fl = bool(abs(ks - kp) <= 1e-12 * max(1.0, abs(kp)))
        assert fl is False and type(fl) is bool
        print(f"REQ4_4_L517_{lab} flag={fl!r} type={type(fl).__name__}")

    # (5) R3VC-P202 + V04-P3-01: MemoryError/ArithmeticError hierarchy & r2 L403 __cause__/__context__=None
    assert issubclass(MemoryError, Exception) and issubclass(ArithmeticError, Exception)
    spec0 = r2.build_stage3b0_r2_specs()[0]
    with mock.patch.object(r2, "_verify_locked_upstream_hashes", side_effect=MemoryError("oom")):
        caught_403 = None
        try:
            r2.run_stage3b_r2_cluster_arm(None, spec=spec0)
        except Exception as exc:  # noqa: BLE001
            caught_403 = (type(exc).__name__, str(exc), exc.__cause__, exc.__context__)
    assert caught_403 is not None
    assert caught_403[0] == "RuntimeError" and "lock_check_exception:MemoryError" in caught_403[1]
    assert caught_403[2] is None and caught_403[3] is None
    print(f"V04_P3_01_R2_L403_WRAP exc={caught_403[0]} cause={caught_403[2]!r} context={caught_403[3]!r} has_mem_str=True")

    # R3VA-P101 read-only hook feasibility on frozen r2.compute_lc_jn_corrected_lattice & compute_pinched_subset_and_lambdas
    orig_lc_corr = r2.compute_lc_jn_corrected_lattice
    orig_pinched = r2.compute_pinched_subset_and_lambdas
    pre_exc_nonfinite: list[str] = []

    def _peek_lc_corr(xy, jn, *args, **kwargs):
        if not np.all(np.isfinite(np.asarray(xy, dtype=float))) or not np.all(np.isfinite(np.asarray(jn, dtype=float))):
            pre_exc_nonfinite.append("compute_lc_jn_corrected_lattice:nonfinite_input")
        return orig_lc_corr(xy, jn, *args, **kwargs)

    def _peek_pinched(n_dir, lc_corr, u_el, ke_d, lc_th, w_ad):
        if not all(isinstance(v, (int, float)) and math.isfinite(float(v)) for v in ke_d):
            pre_exc_nonfinite.append("compute_pinched_subset_and_lambdas:nonfinite_ke")
        return orig_pinched(n_dir, lc_corr, u_el, ke_d, lc_th, w_ad)

    with mock.patch.object(r2, "compute_lc_jn_corrected_lattice", side_effect=_peek_lc_corr):
        try:
            r2.compute_lc_jn_corrected_lattice(np.array([[0.50, 0.25], [0.51, 0.25]]), np.array([0.01, math.nan]), 300)
        except ValueError as exc:
            tb_last = traceback.extract_tb(exc.__traceback__)[-1]
            assert (Path(tb_last.filename).name, tb_last.lineno) == ("coating_mpm_stage3b_r2.py", 215)
    with mock.patch.object(r2, "compute_pinched_subset_and_lambdas", side_effect=_peek_pinched):
        try:
            r2.compute_pinched_subset_and_lambdas([2] * 7, [0.01] * 7, [0.1] * 7, [0.01, math.nan] + [0.01] * 5, 0.05, 0.0)
        except ValueError as exc:
            tb_last = traceback.extract_tb(exc.__traceback__)[-1]
            assert (Path(tb_last.filename).name, tb_last.lineno) == ("coating_mpm_stage3b_r2.py", 347)
    assert pre_exc_nonfinite == [
        "compute_lc_jn_corrected_lattice:nonfinite_input",
        "compute_pinched_subset_and_lambdas:nonfinite_ke",
    ]
    print(f"R3VA_P101_HOOK_FEASIBILITY captured={len(pre_exc_nonfinite)} innermost_frames_frozen=True")

    # R3VC-P203: Coherent bundle swap preserves row arithmetic, order, count, max, max-step, bit-exact sum
    k0 = 2.0 ** -22  # ulp(2^-22) = 2^-74 -> +2^-74, +2^-73, +2^-72 all exact in float64
    orig_rows = [(1, k0, k0 + 2.0 ** -74, 0.0, 2.0 ** -74), (2, k0, k0 + 2.0 ** -73, 0.0, 2.0 ** -73), (3, k0, k0 + 2.0 ** -72, 0.0, 2.0 ** -72)]
    swap_rows = [(1, k0, k0 + 2.0 ** -73, 0.0, 2.0 ** -73), (2, k0, k0 + 2.0 ** -74, 0.0, 2.0 ** -74), (3, k0, k0 + 2.0 ** -72, 0.0, 2.0 ** -72)]
    for rows in (orig_rows, swap_rows):
        assert [r[0] for r in rows] == [1, 2, 3]
        assert all((r[2] - r[1]) - r[3] == r[4] for r in rows)
    sum_orig = (orig_rows[0][4] + orig_rows[1][4]) + orig_rows[2][4]
    sum_swap = (swap_rows[0][4] + swap_rows[1][4]) + swap_rows[2][4]
    assert sum_orig.hex() == sum_swap.hex() and max(orig_rows, key=lambda r: r[4])[0] == max(swap_rows, key=lambda r: r[4])[0] == 3
    print(f"R3VC_P203_SWAP_VERIFIED bit_eq_sum={sum_orig.hex()==sum_swap.hex()} max_step=3")

    # V04-P3-02: math.fsum behavior (r2 L319 / L626)
    assert math.isnan(math.fsum([0.1, math.nan])) and math.isinf(math.fsum([0.1, math.inf]))
    fsum_ovf = None
    try:
        math.fsum([1e308, 1e308])
    except OverflowError as exc:
        fsum_ovf = type(exc).__name__
    assert fsum_ovf == "OverflowError"
    print(f"V04_P3_02_FSUM nan_prop=True inf_prop=True huge_finite_exc={fsum_ovf}")

    print("\nVERIFY_COAT3B0R3_V04_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
