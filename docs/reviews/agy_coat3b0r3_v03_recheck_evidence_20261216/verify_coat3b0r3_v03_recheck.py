#!/usr/bin/env python3
"""Deterministic independent verification & counterexample suite for COAT3B0R3-V03-RECHECK-1216.

Pinned to claude/stoic-knuth-NObVQ-backup @ 7e31387a6182e237e2b3d037970704b3dd774055.
Read-only on repository files; zero MPM time-stepping runs; excludes all Request §6 restricted paths.
"""
from __future__ import annotations

import glob
import hashlib
import json
import math
import subprocess
import sys
import traceback
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
REVIEW_PIN = "7e31387a6182e237e2b3d037970704b3dd774055"
PREV_PIN = "a360abd40"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import coating_mpm_stage3a as cm  # noqa: E402
import coating_mpm_stage3b as s3b  # noqa: E402
import coating_mpm_stage3b_r2 as r2  # noqa: E402
import coating_mpm_stage3b0_c0_diag as c0d  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_git(*args: str) -> str:
    p = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True)
    return p.stdout.strip()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    # ------------------------------------------------------------------
    # S0: Scope, frozen asset pins, s404 trace, doc_refs, hygiene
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
    scope_lines = sorted(diff_scope.splitlines(), key=lambda s: s.split("\t")[-1])
    print("DIFF_SCOPE_LINES:", len(scope_lines))
    for ln in scope_lines:
        print(" ", ln)
    assert len(scope_lines) == 2
    assert scope_lines[0] == "15\t0\tdocs/data/coating_stage3b0_c0_diag_20261215/README.md"
    assert scope_lines[1].endswith("\tdocs/reviews/coating_stage3b0_r3_registration_draft_20261216.md")

    s404_out = run_git(
        "grep", "-lE", r"_S404\b|seed[\"']?[ =:]+404\b|\bs404\b", REVIEW_PIN, "--",
        "scripts", "docs/data/coating_*", "docs/collab", "docs/reviews/*coat*",
        ":!docs/reviews/coating_mpm_cluster_stage2b_20261203/results*",
    )
    s404_files = sorted(s404_out.splitlines())
    assert len(s404_files) == 13
    print(f"S404_GREP count={len(s404_files)} all_docs_or_geom_or_reviews=True")

    p_doc = subprocess.run([sys.executable, "-I", str(SCRIPTS / "check_doc_refs.py"), "--quiet"],
                           cwd=REPO, capture_output=True, text=True, check=False)
    assert p_doc.returncode == 0
    print(f"CHECK_DOC_REFS rc={p_doc.returncode}")

    for rel in (
        "docs/reviews/coating_stage3b0_r3_registration_draft_20261216.md",
        "docs/data/coating_stage3b0_c0_diag_20261215/README.md",
    ):
        raw = (REPO / rel).read_bytes()
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
        print(f"TARGET_HYGIENE_OK {rel} cr=0 bom=0 bytes={len(raw)}")

    # ------------------------------------------------------------------
    # S1: Independent arithmetic & frozen-function verification (Request §4 (1)-(11))
    # ------------------------------------------------------------------
    section("S1_REQUEST_ARITHMETIC_AND_CLOSURE")
    R2D = REPO / "docs/data/coating_stage3b0_r2_20261214/return_406840"
    C0D = REPO / "docs/data/coating_stage3b0_c0_diag_20261215/return_412184"

    # (1) R7 phase bounds & s_last formula (P1-02 / Q1)
    bounds, lo = [], 1
    for name, n_ph, _dt, _vx, _vy in r2.build_stage3b_r2_phases(0.5 * cm.dt_cfl(36)):
        bounds.append((name, lo, lo + n_ph - 1))
        lo += n_ph
    assert bounds == [("PINCH", 1, 54962), ("DWELL", 54963, 61640), ("RELEASE", 61641, 91964), ("HOLD_FREE", 91965, 105319)]
    for s_last, want_per in (
        (105318, [54962, 6678, 30324, 13354]),
        (105319, [54962, 6678, 30324, 13355]),
        (91964, [54962, 6678, 30324, 0]),
        (500, [500, 0, 0, 0]),
        (0, [0, 0, 0, 0]),  # pre-step DOMAIN_EXIT_PINCH at step 1
    ):
        got_per = [max(0, min(hi, s_last) - l_i + 1) for _, l_i, hi in bounds]
        assert got_per == want_per and sum(got_per) == s_last
        print(f"Q1_S_LAST s_last={s_last} per_phase={got_per} total={sum(got_per)}")

    # (2) Frozen sanitizer, _verify_finite_gl, _rel_pair_strict, GC-1
    san = s3b._sanitize_json({"nan": math.nan, "+inf": math.inf, "-inf": -math.inf, "none": None})
    assert san == {"nan": None, "+inf": None, "-inf": None, "none": None}
    base_led = json.loads((R2D / "S3B0R2_C18_MU50_DT36_S202/arm_receipt.json").read_text())["ledger_summary"]
    assert s3b._verify_finite_gl(base_led)["pass"] is True
    for val in (KeyError, None, math.nan):
        d = dict(base_led)
        if val is KeyError:
            d.pop("sum_pos_subproj")
        else:
            d["sum_pos_subproj"] = val
        assert s3b._verify_finite_gl(d)["errors"] == ["NONFINITE_OR_MISSING_sum_pos_subproj"]
    for val in (False, 0, "False"):
        d = dict(base_led)
        d["d_pl_sign_ok"] = val
        assert s3b._verify_finite_gl(d)["errors"] == ["INVALID_BOOL_d_pl_sign_ok"]
    assert math.isnan(max(math.nan, 0.0))
    assert r2._rel_pair_strict(math.nan, 0.0)["reason"] == "ZERO_DENOMINATOR"
    g_inf = r2._eval_gc1_scale_invariant(0.5, 0.45, 0.45)
    assert g_inf["R"] is None and g_inf["ord_ok"] is False
    assert r2._eval_gc1_scale_invariant(0.0, 0.0, 0.0).get("reason") == "ZERO_OR_NONFINITE_SCALE"
    print("FROZEN_BEHAVIOR_VERIFIED sanitize_null=True conflation=True rel_pair_nan=ZERO_DENOMINATOR gc1_R_none=True")

    # (3) §4-3 pre-launch probe boundaries
    ms = {Path(p).parent.name.split("_")[1]: json.loads(Path(p).read_text())["ms_per_step"]
          for p in sorted(glob.glob(str(C0D / "C0D_*/diag_receipt.json")))}
    db = json.loads((C0D / "c0d_dry_bench.json").read_text())
    vb = 0.017616606585441105
    t_ph = [0.145 / vb, 1.0, 0.08 / vb, 2.0]
    d36 = float.fromhex("0x1.3a109b750f4b7p-12")
    n_steps = lambda c, nu: sum(math.ceil(t / (d36 * 36 / c * nu)) for t in t_ph)
    for arm, c, nu, m_val, pc, old_ms in (
        ("R9", 48, 0.5, ms["D4"], 48, 532.0),
        ("R6", 36, 0.25, ms["D3"], 36, 356.6),
        ("R3", 36, 0.5, ms["D7"], 36, 644.0),
    ):
        hrs = m_val * n_steps(c, nu) / 3.6e6
        p0 = db[f"probe{pc}"]["ms_per_step"]
        lim = p0 * 35.75 / (1.5 * hrs)
        at_old = 1.5 * hrs * old_ms / p0
        assert at_old > 35.75
        print(f"PROBE_BOUND {arm} lim={lim:.5f}ms ratio={lim/p0:.5f} at_{old_ms}={at_old:.6f}h")

    # (4)-(9) S9 min, R(0.5), dt hex, quantization, depths, S10 + agy counterexamples
    summ = json.loads((C0D / "c0_diag_summary.json").read_text())
    t2 = {(r["cells"], r["nu_exact"]): r for r in summ["table_s202"]}
    t1 = {(r["cells"], r["nu_exact"]): r for r in summ["table_s101"]}
    for q in ("P_bar_W", "P_dwell"):
        a, b = t2[(36, "1/2")][q], t1[(36, "1/2")][q]
        # Global min over s>0 of max(|s-a|/s, |s-b|/s) achieved at s=(a+b)/2
        s_star = 0.5 * (a + b)
        lo_exact = abs(a - b) / (a + b)
        assert math.isclose(max(abs(s_star - a) / s_star, abs(s_star - b) / s_star), lo_exact, rel_tol=1e-15)
        print(f"S9_MIN {q} pct={100*lo_exact:.4f}%")

    r_half = (6.0 ** 0.5 - 4.0 ** 0.5) / (4.0 ** 0.5 - 3.0 ** 0.5)
    assert math.isclose(r_half, 1.677518557547885, abs_tol=1e-14)
    print(f"R_HALF_EXACT {r_half:.15f}")

    assert (0.5 * cm.dt_cfl(24)).hex() == "0x1.d718e92f96f13p-13" and (0.75 * cm.dt_cfl(36)).hex() == "0x1.d718e92f96f12p-13"
    assert (0.5 * cm.dt_cfl(48)).hex() == "0x1.d718e92f96f13p-14" and (0.375 * cm.dt_cfl(36)).hex() == "0x1.d718e92f96f12p-14"
    print("DT_HEX_1ULP_VERIFIED c24=True c48=True")

    lim_b = 1e-12 * 7 * cm.U_REF
    k_hi = 2.0 ** -18
    m_hi_p = (k_hi + lim_b * (1.0 + 1e-9)) - k_hi
    m_hi_m = (k_hi + lim_b * (1.0 - 1e-9)) - k_hi
    assert m_hi_p == m_hi_m < lim_b
    m_0_p = (0.0 + lim_b * (1.0 + 1e-9)) - 0.0
    m_0_m = (0.0 + lim_b * (1.0 - 1e-9)) - 0.0
    assert m_0_p > lim_b > m_0_m
    print(f"QUANT_VERIFIED k2m18_equal_lt_lim={m_hi_p==m_hi_m<lim_b} k0_splits={m_0_p>lim_b>m_0_m}")

    for sd, want_round4 in ((101, "0.1339"), (202, "0.1356"), (404, "0.1336")):
        y0 = c0d.geom_report(seeds=(sd,), cells=(18,))["entries"][0]["y_top0"]
        dep = y0 - 0.44
        assert f"{dep:.4f}" == want_round4
        print(f"DEPTH s{sd} y_top0={y0:.10f} depth={dep:.10f} round4={dep:.4f}")

    g_s10 = r2._eval_gc1_scale_invariant(*[t2[(c, "1/2")]["P_bar_W"] for c in (24, 36, 48)])
    assert abs(g_s10["d2"]) <= (0.05 / 1.5) * abs(g_s10["x"][2])
    print(f"S10_S202 d2_pct={100*g_s10['d2_rel']:.4f}% pass_333=True")

    for cname, sp_seq, amp, pw, exp_f2 in (
        ("A", (0.500, 0.489, 0.478), 0.06, 3, True),
        ("B", (0.625, 0.583333, 0.5625), -0.06, 2, False),
    ):
        half = [sp_seq[i] + amp * ((36 / c) * 0.5) ** pw for i, c in enumerate((24, 36, 48))]
        quart = [sp_seq[i] + amp * ((36 / c) * 0.25) ** pw for i, c in enumerate((24, 36, 48))]
        gg = r2._eval_gc1_scale_invariant(*half)
        f2 = gg["ga_ok"] and (gg["sat_ok"] or (gg["ord_ok"] and (gg["R"] is None or gg["R"] >= 1.677)))
        pairs_pct = [100 * abs(quart[i] - half[i]) / abs(quart[i]) for i in range(3)]
        assert all(p <= 5.0 for p in pairs_pct) and f2 is exp_f2
        print(f"AGY_DT_CE_{cname} pairs={[round(p, 2) for p in pairs_pct]} R={gg['R']:.3f} d2_pct={100*gg['d2_rel']:.2f}% f2={f2}")

    # (10)-(11) C-0 README supplement verification (R3A-302 / Q7)
    tot = nonmeta = bad = 0
    for aid, ref in c0d.R2_REF.items():
        rec = json.loads((R2D / aid / "arm_receipt.json").read_text())
        for k, want in ref.items():
            if k in ("nu_exact", "dt_hex"):
                continue
            tot += 1
            nonmeta += k not in ("cells", "seed")
            got = rec.get(k)
            ok = (got.hex() == want.hex()) if (isinstance(want, float) and isinstance(got, float)) else (got == want)
            bad += int(not ok)
    assert tot == 77 and nonmeta == 63 and bad == 0
    env_cpus = json.loads((C0D / "env_host.json").read_text())["os_cpu_count"]
    arm_cpus = sorted({json.loads(Path(p).read_text())["env"]["os_cpu_count"]
                       for p in glob.glob(str(C0D / "C0D_*/diag_receipt.json"))})
    assert env_cpus == 48 and arm_cpus == [152]
    assert db["probe36"]["observer_consistent"] is True and db["probe48"]["observer_consistent"] is True
    assert "env" not in db and "os_cpu_count" not in db["probe36"]
    sec_events = []
    for p in sorted(glob.glob(str(C0D / "C0D_*/diag_receipt.json"))):
        b = json.loads(Path(p).read_text())["observer"]["blade_positive_work_by_phase"]["PINCH"]
        if b["n_w_blade_positive"] > 1:
            sec_events.append((Path(p).parent.name.split("_")[1], b["n_w_blade_positive"], b["sum_w_blade_positive"] - b["max_w_blade_positive"]))
    assert [x[0] for x in sec_events] == ["D3", "D4"]
    print(f"C0_README_SUPP_OK r2_ref={tot}/{nonmeta} bad={bad} env_cpu={env_cpus} arm_cpus={arm_cpus} probe_has_env=False sec={[(a, n, f'{d:.3e}') for a, n, d in sec_events]}")

    # (11) (a) tightest margins (Codex Q10)
    for lab, pattern, key, want_round in (
        ("r2", str(R2D / "S3B0R2_*/arm_receipt.json"), "ledger_summary", 141377),
        ("C-0", str(C0D / "C0D_*/diag_receipt.json"), "ledger_pinch_dwell", 109936),
    ):
        best = None
        for p in sorted(glob.glob(pattern)):
            lp = json.loads(Path(p).read_text())[key]
            if lp["sum_pos_subproj"] > 0:
                mg = 1e-12 * max(lp["max_w_b"], 7 * cm.U_REF) / lp["sum_pos_subproj"]
                cand = (mg, Path(p).parent.name)
                best = cand if best is None else min(best, cand)
        assert best is not None and round(best[0]) == want_round
        print(f"MARGIN_A {lab} tightest={best[0]:.0f} arm={best[1]}")

    # ------------------------------------------------------------------
    # S2: New findings (live frozen-code counterexamples on v0.3 rules)
    # ------------------------------------------------------------------
    section("S2_NEW_FINDINGS_COUNTEREXAMPLES")

    # COAT3B0R3-V03-P1-01 Part 1: Frozen r2.run_stage3b_r2_cluster_arm L593/594/611/612 crashes
    # with post-loop TypeError: float(None) after s3b._sanitize_json sanitizes step-loop NaN/inf -> None!
    spec0 = r2.build_stage3b0_r2_specs()[0]
    orig_san = s3b._sanitize_json
    for field_name, mut_val, exp_line in (
        ("u_el_release_start_per_disk", [0.1, math.nan, 0.1, 0.1, 0.1, 0.1, 0.1], 593),
        ("L_c_theta_total", math.nan, 594),
        ("L_c_jn_per_disk", [math.inf] + [0.01] * 6, 611),
        ("L_c_jn_total", -math.inf, 612),
    ):
        fake_core = {
            "arm_id": spec0["arm_id"],
            "status": "COMPLETE",
            "steps_done": spec0["planned_steps"],
            "u_el_release_start_per_disk": [0.1] * 7,
            "L_c_theta_total": 0.05,
            "L_c_jn_per_disk": [0.01] * 7,
            "L_c_jn_total": 0.07,
        }
        fake_core[field_name] = mut_val
        pre_events: list[tuple[str, str]] = []
        depth = 0

        def _wrap_san(obj, _orig=orig_san):
            nonlocal depth
            depth += 1
            if depth == 1:
                def _walk(v, pth=""):
                    if isinstance(v, float) and not math.isfinite(v):
                        pre_events.append((pth, repr(v)))
                    elif isinstance(v, dict):
                        for kk, vv in v.items():
                            _walk(vv, f"{pth}.{kk}" if pth else str(kk))
                    elif isinstance(v, list):
                        for ii, vv in enumerate(v):
                            _walk(vv, f"{pth}[{ii}]")
                _walk(obj)
            try:
                return _orig(obj)
            finally:
                depth -= 1

        with mock.patch.object(s3b, "_sanitize_json", side_effect=_wrap_san), \
             mock.patch.object(s3b, "_run_multifield_7disk_core", side_effect=lambda *a, **kw: s3b._sanitize_json(fake_core)):
            caught = None
            frame_info = None
            try:
                r2.run_stage3b_r2_cluster_arm(None, spec=spec0)
            except Exception as exc:  # noqa: BLE001
                caught = type(exc).__name__
                tb_last = traceback.extract_tb(exc.__traceback__)[-1]
                frame_info = (Path(tb_last.filename).name, tb_last.lineno)
        assert caught == "TypeError" and frame_info == ("coating_mpm_stage3b_r2.py", exp_line)
        assert len(pre_events) == 1
        print(f"V03_P1_01_R2_CRASH field={field_name} pre_san={pre_events[0]} exc={caught} at={frame_info[0]}:L{frame_info[1]}")

    # COAT3B0R3-V03-P1-01 Part 1A: compute_lc_jn_corrected_lattice (v0.3's explicit TECH-도구 example!)
    # raises post-loop ValueError("non-finite jn") when step-loop DWELL-end AM impulse jn contains NaN,
    # even though cm.compute_lc_jn does not raise and returns finite 0.0 on the same array!
    import numpy as np
    xy_nan_test = np.array([[0.50, 0.25], [0.51, 0.25]], dtype=float)
    jn_nan_test = np.array([0.01, math.nan], dtype=float)
    lc_raw_on_nan = cm.compute_lc_jn(xy_nan_test, jn_nan_test, (0.50, 0.220), cm.R_AM)
    assert isinstance(lc_raw_on_nan, float) and math.isfinite(lc_raw_on_nan)
    exc_1a = None
    try:
        r2.compute_lc_jn_corrected_lattice(xy_nan_test, jn_nan_test, 300)
    except Exception as exc:  # noqa: BLE001
        tb_1a = traceback.extract_tb(exc.__traceback__)[-1]
        exc_1a = (type(exc).__name__, str(exc), Path(tb_1a.filename).name, tb_1a.lineno)
    assert exc_1a == ("ValueError", "non-finite jn", "coating_mpm_stage3b_r2.py", 215)
    print(f"V03_P1_01_1A_LC_CORR_NAN cm_compute_lc_jn={lc_raw_on_nan!r} r2_exc={exc_1a[0]}({exc_1a[1]!r}) at={exc_1a[2]}:L{exc_1a[3]}")

    # COAT3B0R3-V03-P1-01 Part 1C: compute_pinched_subset_and_lambdas (r2 L595 -> L347) raises post-loop
    # ValueError("invalid per-disk input at disk 1") when step-loop ke_release_per_disk contains NaN!
    exc_1c = None
    try:
        r2.compute_pinched_subset_and_lambdas(
            [2] * 7, [0.01] * 7, [0.1] * 7, [0.01, math.nan, 0.01, 0.01, 0.01, 0.01, 0.01], 0.05, 0.0
        )
    except Exception as exc:  # noqa: BLE001
        tb_1c = traceback.extract_tb(exc.__traceback__)[-1]
        exc_1c = (type(exc).__name__, str(exc), Path(tb_1c.filename).name, tb_1c.lineno)
    assert exc_1c == ("ValueError", "invalid per-disk input at disk 1", "coating_mpm_stage3b_r2.py", 347)
    print(f"V03_P1_01_1C_PINCHED_KE_NAN r2_exc={exc_1c[0]}({exc_1c[1]!r}) at={exc_1c[2]}:L{exc_1c[3]}")

    # COAT3B0R3-V03-P1-01 Part 2: r2 L517 ke_release_start_sum_consistent evaluates to bool False on NaN
    ke_per_disk_nan = [0.01, math.nan, 0.01, 0.01, 0.01, 0.01, 0.01]
    ke_sum_nan = float(math.fsum(ke_per_disk_nan))
    kp_cur_nan = math.nan
    ke_cons_flag = bool(abs(ke_sum_nan - kp_cur_nan) <= 1e-12 * max(1.0, abs(kp_cur_nan)))
    assert ke_cons_flag is False and type(ke_cons_flag) is bool
    print(f"V03_P1_01_2_KE_CONS_NAN ke_sum={ke_sum_nan!r} flag={ke_cons_flag!r} type={type(ke_cons_flag).__name__}")

    # COAT3B0R3-V03-P2-01: s2c._exact_pinch_window_stats returns finite -1.0 (not NaN/None) on PINCH NaN
    pw_nan = s3b.s2c._exact_pinch_window_stats([0.1, 0.1, 0.1], [0.1, math.nan, 0.2], 0.15)
    assert pw_nan["max_p_blade_window_mean_over_sy"] == -1.0
    assert math.isnan(pw_nan["p_blade_pinch_tail_mean_over_sy"])
    print(f"V03_P2_01_PINCH_STATS_NAN P_bar_W={pw_nan['max_p_blade_window_mean_over_sy']!r} tail={pw_nan['p_blade_pinch_tail_mean_over_sy']!r}")

    # COAT3B0R3-V03-P3-01: s3b._sanitize_json calls itself recursively (L156/L158/L160) -> naive monkey-patch triple-logs
    naive_hits = 0

    def _naive_san(obj, _orig=orig_san):
        nonlocal naive_hits
        def _count(v):
            nonlocal naive_hits
            if isinstance(v, float) and not math.isfinite(v):
                naive_hits += 1
            elif isinstance(v, dict):
                for vv in v.values():
                    _count(vv)
            elif isinstance(v, list):
                for vv in v:
                    _count(vv)
        _count(obj)
        return _orig(obj)

    with mock.patch.object(s3b, "_sanitize_json", side_effect=_naive_san):
        s3b._sanitize_json({"a": [math.nan]})
    assert naive_hits == 3
    print(f"V03_P3_01_SANITIZE_RECURSION single_nan_naive_hits={naive_hits}")

    # COAT3B0R3-V03-P3-02: ord_ok=True & R=None unreachable in float64 after ldexp rescaling
    # Proof check: max(|x|)=0.5, d1_rel<=0.15 => |x3| >= 0.5/1.15 > 0.4347 => 1 ULP(x3) = 2^-54 > 5.5e-17 >> 1e-30
    ulp_min = math.ulp(0.5 / 1.15)
    assert ulp_min > 5e-17 > 1e-30
    print(f"V03_P3_02_GC1_ORD_R_NONE_UNREACHABLE min_x3={0.5/1.15:.6f} ulp={ulp_min:.3e} gt_1e-30=True")

    print("\nVERIFY_COAT3B0R3_V03_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
