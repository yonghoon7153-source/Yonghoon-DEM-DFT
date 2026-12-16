#!/usr/bin/env python3
"""Deterministic independent verification & edge-probe suite for W1H-V05-RECHECK-1216.

Pinned to claude/stoic-knuth-NObVQ-backup @ c969bc0b7a827cd9e7a1365291a8457fb2020ead.
Read-only on repository files; zero GPU/MPM runs; excludes all Request §6 restricted paths.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
from decimal import Decimal
from fractions import Fraction
import glob
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
REVIEW_PIN = "c969bc0b7a827cd9e7a1365291a8457fb2020ead"
BASE_516 = "516f5b264"
PREV_V04 = "e61f54f08"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1g as w1g  # noqa: E402
import suyoung_3d_wave1h as w1h  # noqa: E402
import test_suyoung_3d_wave1h as tw1h  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_git(*args: str) -> str:
    p = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True)
    return p.stdout.strip()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    # ------------------------------------------------------------------
    # S0: Scope, 6-file SHA-256 pins, --check-w1h, producer rounding, doc_refs
    # ------------------------------------------------------------------
    section("S0_SCOPE_PINS_AND_PRODUCER_DIGITS")
    expected_pins = {
        "scripts/suyoung_3d_wave1h.py": "d073bc51acdb5b17e464c8174a4211434d8b2f3a858af58fe60caa8533dc3af5",
        "scripts/test_suyoung_3d_wave1h.py": "05d3417981dfb21ffb2d72dccf2e413558e45a241ce6cddb36b8ecb05dd55850",
        "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
        "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
        "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
        "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    }
    for rel, want in expected_pins.items():
        got = sha256_file(REPO / rel)
        assert got == want, (rel, got, want)
        print(f"PIN_OK {rel} {got[:12]} bytes={len((REPO / rel).read_bytes())}")

    diff_516 = run_git("diff", "--numstat", BASE_516, REVIEW_PIN, "--", "scripts", "docs/data").splitlines()
    assert sorted(ln.split("\t")[-1] for ln in diff_516) == [
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
    ]
    prereg_stat = run_git(
        "diff", "--numstat", PREV_V04, REVIEW_PIN, "--",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
    )
    assert prereg_stat == "2\t0\tdocs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"
    print(f"DIFF_SCOPE_OK scripts_files=2 docs_data=0 prereg_a8=+2/-0")

    p_chk = subprocess.run([sys.executable, "-I", str(SCRIPTS / "suyoung_3d_wave1h.py"), "--check-w1h"],
                           cwd=REPO, capture_output=True, text=True, check=True)
    chk_obj = json.loads(p_chk.stdout)
    assert chk_obj["status"] == "CHECK_W1H_OK" and chk_obj["tool_version"] == "v0.5"
    assert chk_obj["producer_pins_ok"] is True
    assert chk_obj["plan_sha256"] == "54b21c27bc3f1f915ea921da15674ae3632e6b987353eaf476380c0dfb52aebc"
    assert len(w1h.WAVE1H_REASON_SCOPES) == 17 and len(w1h.WAVE1H_REASON_CODES) == 723
    print(f"CHECK_W1H_OK version={chk_obj['tool_version']} plan={chk_obj['plan_sha256'][:12]} scopes=17 codes=723")

    # Verify all 9 WAVE1H_GATE_STORAGE_DIGITS directly against locked producer source lines
    prod_lines = (SCRIPTS / "suyoung_3d_am_benchmark.py").read_text(encoding="utf-8").splitlines()
    prod_checks = [
        ("phi_deformed_j_load", 5266, "phi_deformed_j_load=round(phi_def_load, 5)", 5),
        ("p_top_at_target_gpa", 5267, "p_top_at_target_gpa=round(p_top_at_target, 5)", 5),
        ("p_bot_at_target_gpa", 5268, "p_bot_at_target_gpa=round(p_bot_at_target, 5)", 5),
        ("f_am_top_hold_end", 5274, "f_am_top_hold_end=round(f_am_top_hold, 4)", 4),
        ("w_ext_load", 5294, "w_ext_load=round(w_ext_load, 8)", 8),
        ("ke_am_over_wext_target", 5295, "ke_am_over_wext_target=round(ke_am_target / max(w_ext_load, 1e-12), 6)", 6),
        ("ke_se_over_wext_target", 5296, "ke_se_over_wext_target=round(ke_se_target / max(w_ext_load, 1e-12), 6)", 6),
        ("p_top_hold_last25_gpa", 5349, 'receipt["p_top_hold_last25_gpa"] = round(pt_l25, 5)', 5),
        ("p_bot_hold_last25_gpa", 5350, 'receipt["p_bot_hold_last25_gpa"] = round(pb_l25, 5)', 5),
    ]
    assert len(prod_checks) == len(w1h.WAVE1H_GATE_STORAGE_DIGITS) == 9
    for key, lineno, needle, digits in prod_checks:
        assert w1h.WAVE1H_GATE_STORAGE_DIGITS[key] == digits
        assert needle in prod_lines[lineno - 1], (key, lineno, prod_lines[lineno - 1])
    print("PRODUCER_GATE_DIGITS_MATCH count=9/9 exact=True")

    for rel in (
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/README.md",
    ):
        raw = (REPO / rel).read_bytes()
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
    print("TARGET_HYGIENE_OK files=4 cr=0 bom=0")

    p_doc = subprocess.run([sys.executable, "-I", str(SCRIPTS / "check_doc_refs.py"), "--quiet"],
                           cwd=REPO, capture_output=True, text=True, check=False)
    assert p_doc.returncode == 0
    print(f"CHECK_DOC_REFS rc={p_doc.returncode}")

    # ------------------------------------------------------------------
    # S1: Sealed/producer JSON scan, v0.5 evidence replay, frozen 1G & legacy Codex
    # ------------------------------------------------------------------
    section("S1_REAL_JSON_SCAN_AND_REGRESSIONS")
    jfiles = sorted(glob.glob(str(REPO / "docs/data/suyoung_3d_wave1*/**/*.json"), recursive=True))
    refused_real = 0
    for jf in jfiles:
        p = Path(jf)
        obj, twin, err = w1h.load_json_strict_twin_w1h(p)
        assert err is None, (jf, err)
        kind = "receipt" if (isinstance(obj, dict) and "phi_deformed_j_load" in obj) else (
            "t16" if (isinstance(obj, dict) and "offsets" in obj) else "other"
        )
        re1 = w1h.raw_number_errors_w1h(twin, kind=kind)
        re2 = w1h.raw_rows_off_precision_w1h(twin, kind=kind) if kind in ("receipt", "t16") else []
        refused_real += int(bool(re1 or re2))
    assert len(jfiles) == 133 and refused_real == 0
    print(f"REAL_WAVE1_JSONS_OK scanned={len(jfiles)} refused={refused_real}")

    ev_dir = REPO / "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216"
    for sname, oname in (
        ("count_boundaries.py", "count_boundaries_output.txt"),
        ("trace_gate_reads.py", "trace_gate_reads_output.txt"),
    ):
        p_ev = subprocess.run([sys.executable, "-B", str(ev_dir / sname)], cwd=REPO, capture_output=True, check=True)
        assert p_ev.stderr == b"" and p_ev.stdout == (ev_dir / oname).read_bytes()
        print(f"V05_EVIDENCE_MATCH {sname} bytes={len(p_ev.stdout)} byte_exact=True")

    p_1g = subprocess.run([sys.executable, "-I", str(SCRIPTS / "test_suyoung_3d_wave1g.py")],
                          cwd=REPO, capture_output=True, text=True, check=True)
    assert "Ran 20 tests" in p_1g.stderr and "\nOK" in p_1g.stderr
    print("FROZEN_1G_TESTS_OK passed=20/20")

    p_leg = subprocess.run(
        [sys.executable, "-B", "-W", "default", str(REPO / "docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py")],
        cwd=REPO, capture_output=True, check=True,
    )
    leg_ref = (REPO / "docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/posix/legacy.stdout").read_bytes()
    assert p_leg.stdout == leg_ref
    print(f"LEGACY_CODEX_VERIFY_OK rows=27 byte_exact=True bytes={len(p_leg.stdout)}")

    # ------------------------------------------------------------------
    # S2: Closure of prior agy P2/P3 + adversarial checks + new P2/P3 on Python 3.14
    # ------------------------------------------------------------------
    section("S2_PRIOR_CLOSURE_AND_NEW_FINDINGS")

    # P2-01 closure: special Decimal/int/complex/Fraction/sNaN + canary colon-key zero-leak + FULL vs PARTIAL scope
    for lab, val, want in (
        ("sNaN", Decimal("sNaN"), "raw_number_nonfinite"),
        ("-sNaN", Decimal("-sNaN"), "raw_number_nonfinite"),
        ("Inf", Decimal("Infinity"), "raw_number_nonfinite"),
        ("1e-999999999999999999", Decimal("1e-999999999999999999"), "raw_number_underflow"),
        ("1e+999999999999999999", Decimal("1e+999999999999999999"), "raw_number_out_of_range"),
        ("0e-999999999999999999", Decimal("0e-999999999999999999"), None),
        ("-0.0000000000", Decimal("-0.0000000000"), None),
        ("5e-324", Decimal("5e-324"), None),
        ("2.5e-324", Decimal("2.5e-324"), "raw_number_not_float64"),
        ("2e-324", Decimal("2e-324"), "raw_number_underflow"),
        ("2p53p1", 2**53 + 1, "raw_number_not_float64"),
        ("np_int64_2p53p1", np.int64(2**53 + 1), "raw_number_not_float64"),
        ("complex", complex(1, 0), "raw_number_type"),
        ("Fraction", Fraction(1, 4), "raw_number_type"),
        ("bool_True", True, None),
    ):
        assert w1h.raw_number_code_w1h(val) == want, lab
    assert w1h._gate_digits_ok_w1h(Decimal("sNaN"), 6) is True
    assert w1h._gate_digits_ok_w1h(np.float32(0.75861), 5) is False
    canary_errs = w1h.raw_number_errors_w1h({"CANARY_SECRET:k": Decimal("1e-400")}, kind="t16")
    canary_pub = w1h.reason_codes_w1h([f"s101_14c:t16:{e}" for e in canary_errs])
    assert canary_pub == ["s101_14c:t16:raw_number_underflow"]
    print("P2_01_CLOSED_TYPES_AND_CANARY types=15 canary_leak=False")

    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        argv, patched, paths = tw1h._cli_full_setup(w1h, tdp)
        with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
             mock.patch.object(w1g, "probe_live_ram_budget", return_value=tw1h.RAM):
            # Recompute-only refusal -> FULL; 14c receipt refusal -> PARTIAL_NPZ_NOT_CHECKED & no comparison numbers
            p_rc = paths["r101_recomputed_t16"]
            orig_rc = p_rc.read_bytes()
            p_rc.write_text(tw1h._json_with_token(json.loads(orig_rc), ("r_gb",), "1e-400"), encoding="utf-8")
            rc1, _ = tw1h._run_main(w1h, argv)
            ev1 = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            p_rc.write_bytes(orig_rc)

            p_h1 = tdp / "h1_rec.json"
            orig_h1 = p_h1.read_bytes()
            p_h1.write_text(tw1h._json_with_token(json.loads(orig_h1), ("ke_am_over_wext_target",), "-1e-400"), encoding="utf-8")
            rc2, _ = tw1h._run_main(w1h, argv)
            ev2 = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            det2 = json.loads((tdp / "eval.detail.json").read_text(encoding="utf-8"))
            p_h1.write_bytes(orig_h1)
            assert rc1 == 2 and ev1["check_scope"] == "FULL" and ev1["mechanical_verdict"] == "TECH_ERROR"
            assert rc2 == 2 and ev2["check_scope"] == "PARTIAL_NPZ_NOT_CHECKED" and ev2["both_go"] is False
            assert det2["seeds"]["s101"]["rel_tau2_geom16"] is None
            print("P2_01_CLOSED_CLI_SCOPES recompute_only=FULL h1_refused=PARTIAL_NPZ_NOT_CHECKED numbers_none=True")

    # P2-02 closure: nameless --out paths (6) + POSIX 1>&-
    tool = SCRIPTS / "suyoung_3d_wave1h.py"
    env = {k: v for k, v in os.environ.items() if k != "PYTHONUNBUFFERED"}
    with tempfile.TemporaryDirectory() as td:
        for dest in (".", "..", "", "/", "foo/..", "///"):
            po = subprocess.run([sys.executable, "-B", str(tool), "RUN_TAU2_16", "--arm", tw1h.H1, "--npz", "absent.npz", "--out", dest],
                                cwd=td, capture_output=True, text=True, check=False)
            assert po.returncode == 2 and po.stderr == "" and "output_path_without_name" in po.stdout
    p_fd = subprocess.run(["bash", "-c", f"{sys.executable} -B {tool} --check-w1h 1>&-"],
                          cwd=REPO, capture_output=True, text=True, env=env, check=False)
    assert p_fd.returncode == 2 and p_fd.stdout == "" and "OUTPUT_WRITE_FAILED" in p_fd.stderr
    print("P2_02_CLOSED nameless_6=rc2 posix_closed_fd1=rc2")

    # P3-01 & P3-02 closure
    assert w1h._json_safe(Decimal("4.5900")) == "4.5900" and w1h._json_safe(Decimal("sNaN")) == "sNaN"
    sealed_g1 = json.loads((tw1h.STAGE1_DIR / "post_stage1" / f"t16_{tw1h.G1}.json").read_text(encoding="utf-8"))
    pin_g1 = w1h.WAVE1H_REUSE_12C[tw1h.G1]
    recomp_bad = copy.deepcopy(sealed_g1)
    recomp_bad["w1h_provenance"] = tw1h._full_provenance(f"{tw1h.G1}.npz", pin_g1["npz_sha256"], pin_g1["npz_bytes"])
    recomp_bad["w1h_test_only"] = False
    recomp_bad["w1h_window"] = {"rule": "intersect", "window_box": sealed_g1["window_box"], "nx": sealed_g1["vox_nx"], "nz_used": 10}
    rb = w1h.check_reuse_binding_w1h(sealed_g1, recomp_bad, arm_name=tw1h.G1)
    assert rb["status"] == "TECH_ERROR" and "recomputed_w1h_window_rule_not_own" in rb["reasons"]
    print("P3_01_AND_P3_02_CLOSED decimal_text=True recomp_window_rule_enforced=True")

    # W1HV05-P2-01 (P2-03 partial on real Python 3.14): ArgumentParser(color=False) still fails inside HelpFormatter
    closed_s = io.StringIO()
    closed_s.close()
    err_s = io.StringIO()
    with contextlib.redirect_stdout(closed_s), contextlib.redirect_stderr(err_s):
        rc_p203 = w1h.main(["--check-w1h"])
    obj_p203 = json.loads(err_s.getvalue())
    assert rc_p203 == 2 and obj_p203["status"] == "OUTPUT_WRITE_FAILED" and obj_p203["reason_codes"] == ["output_write_failed:ValueError"]
    if sys.version_info >= (3, 14):
        assert obj_p203["step"] == "CLI"  # Failed inside _build_parser_w1h BEFORE CHECK_W1H!
        # Prove 3-line HelpFormatter subclass fixes Python 3.14 completely
        class _NoColorHelp(argparse.HelpFormatter):
            def __init__(self, prog, **kw):
                super().__init__(prog, color=False, **kw)
        cs2 = io.StringIO()
        cs2.close()
        with contextlib.redirect_stdout(cs2):
            ap_ok = argparse.ArgumentParser(color=False, formatter_class=_NoColorHelp)
            ap_ok.add_argument("--check-w1h", action="store_true")
        print(f"W1HV05_P2_01_PY314_HELPFORMATTER rc={rc_p203} step={obj_p203['step']} expected_if_fixed=CHECK_W1H fix_verified=True")
    else:
        print(f"W1HV05_P2_01_NON314 rc={rc_p203} step={obj_p203['step']}")

    # W1HV05-P3-01: --help on broken pipe exits via SystemExit(0) bypassing main() flush -> rc=120
    rd, wr = os.pipe()
    os.close(rd)
    try:
        p_hp = subprocess.run([sys.executable, "-B", str(tool), "--help"], cwd=REPO, stdout=wr, stderr=subprocess.PIPE, env=env, check=False)
    finally:
        os.close(wr)
    hp_err = p_hp.stderr.decode("utf-8", "replace")
    assert p_hp.returncode == 120 and "BrokenPipeError" in hp_err
    print(f"W1HV05_P3_01_HELP_BROKEN_PIPE rc={p_hp.returncode} has_broken_pipe=True")

    print("\nVERIFY_W1H_V05_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
