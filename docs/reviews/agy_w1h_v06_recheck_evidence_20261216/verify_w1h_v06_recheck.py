#!/usr/bin/env python3
"""Deterministic independent verification evidence for W1H-V06-RECHECK-1216 (Antigravity).

Read-only CPU checks and small synthetic counterexamples only:
- No compute server access, no job launch/cancel, no GPU/MPM runs, no restricted files read.
- Version-independent deterministic stdout (RUN1 == RUN2, rc=0, stderr=0 B).
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
TOOL = SCRIPTS / "suyoung_3d_wave1h.py"
sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1h as w1h  # noqa: E402
import test_suyoung_3d_wave1h as tw1h  # noqa: E402

ENV_CLEAN = {k: v for k, v in os.environ.items() if k not in ("PYTHONUNBUFFERED", "FORCE_COLOR", "PYTHON_COLORS")}

EXPECTED_SHAS = {
    "scripts/suyoung_3d_wave1h.py": "074ed2ce089fac8edff76bf43c99e48846cba60e9a6ea2de4b08abec3030066b",
    "scripts/test_suyoung_3d_wave1h.py": "bcb4463946058dd644924a8f38c249e53703df9acce42085b368fb57cd6a3afa",
    "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
    "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
    "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
    "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
}


def sha256_file(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def run_broken_stdout(argv: list[str], extra_env: dict[str, str] | None = None) -> tuple[int, str]:
    rd, wr = os.pipe()
    os.close(rd)
    try:
        p = subprocess.run(
            [sys.executable, "-I", str(TOOL), *argv],
            cwd=str(REPO),
            stdout=wr,
            stderr=subprocess.PIPE,
            env={**ENV_CLEAN, **(extra_env or {})},
            check=False,
        )
    finally:
        os.close(wr)
    return p.returncode, p.stderr.decode("utf-8", "replace")


def run_broken_stderr(argv: list[str], extra_env: dict[str, str] | None = None) -> tuple[int, str]:
    rd, wr = os.pipe()
    os.close(rd)
    try:
        p = subprocess.run(
            [sys.executable, "-I", str(TOOL), *argv],
            cwd=str(REPO),
            stdout=subprocess.PIPE,
            stderr=wr,
            env={**ENV_CLEAN, **(extra_env or {})},
            check=False,
        )
    finally:
        os.close(wr)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def run_closed_fd(argv: list[str], close_fd: int) -> tuple[int, str]:
    def _closer() -> None:
        os.close(close_fd)

    if close_fd == 1:
        p = subprocess.run(
            [sys.executable, "-I", str(TOOL), *argv],
            cwd=str(REPO),
            preexec_fn=_closer,
            stderr=subprocess.PIPE,
            env=ENV_CLEAN,
            check=False,
        )
        return p.returncode, p.stderr.decode("utf-8", "replace")
    p = subprocess.run(
        [sys.executable, "-I", str(TOOL), *argv],
        cwd=str(REPO),
        stdout=subprocess.PIPE,
        preexec_fn=_closer,
        env=ENV_CLEAN,
        check=False,
    )
    return p.returncode, p.stdout.decode("utf-8", "replace")


def main() -> None:
    print("W1H-V06-RECHECK-1216 INDEPENDENT VERIFICATION EVIDENCE (Antigravity)")

    # S0: Fingerprints, --check-w1h, allowlist, frozen docs/data
    print("\n[S0. PINS_AND_CHECK_W1H]")
    sha_ok = 0
    for rel, exp in EXPECTED_SHAS.items():
        got = sha256_file(REPO / rel)
        assert got == exp, f"SHA mismatch on {rel}: {got} != {exp}"
        sha_ok += 1
    chk = w1h.run_self_check_w1h()
    assert chk["status"] == "CHECK_W1H_OK"
    assert chk["tool_version"] == "v0.6"
    assert chk["plan_sha256"] == "77b8bf06b609ae9008cd111ed5df73100d71420e4a0bc8805e0d4c25ee6f0bb7"
    print(
        f"PINS: matched={sha_ok}/{len(EXPECTED_SHAS)} check_status={chk['status']} "
        f"version={chk['tool_version']} plan_prefix={chk['plan_sha256'][:16]} "
        f"scopes={len(w1h.WAVE1H_REASON_SCOPES)} codes={len(w1h.WAVE1H_REASON_CODES)}"
    )

    p_data = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--stat", "c969bc0b7", "3dcd5d45f", "--", "docs/data"],
        capture_output=True, text=True, check=True,
    )
    assert p_data.stdout.strip() == ""
    p_a9 = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--numstat", "c969bc0b7", "3dcd5d45f", "--",
         "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md"],
        capture_output=True, text=True, check=True,
    )
    a9_add, a9_del = p_a9.stdout.strip().split("\t")[:2]
    assert (a9_add, a9_del) == ("2", "0")
    p_sc = subprocess.run(
        ["git", "-C", str(REPO), "diff", "--name-only", "c969bc0b7", "3dcd5d45f", "--", "scripts"],
        capture_output=True, text=True, check=True,
    )
    w1h_scripts = sorted(x for x in p_sc.stdout.strip().splitlines() if "suyoung_3d" in x or "additives" in x)
    assert w1h_scripts == ["scripts/suyoung_3d_wave1h.py", "scripts/test_suyoung_3d_wave1h.py"]
    print(f"DIFF_SCOPE: docs_data_bytes=0 prereg_A9=+{a9_add}/-{a9_del} w1h_scripts={w1h_scripts}")

    # S1: Closed agy items (W1HV05-P2-01, W1HV04-P2-03 residual, W1HV05-P3-01)
    print("\n[S1. CLOSED_AGY_ITEMS]")
    for fc in (False, True):
        old_fc, old_pc = os.environ.get("FORCE_COLOR"), os.environ.get("PYTHON_COLORS")
        if fc:
            os.environ["FORCE_COLOR"] = "1"
            os.environ["PYTHON_COLORS"] = "1"
        else:
            os.environ.pop("FORCE_COLOR", None)
            os.environ.pop("PYTHON_COLORS", None)
        try:
            closed, err_buf = io.StringIO(), io.StringIO()
            closed.close()
            with contextlib.redirect_stdout(closed), contextlib.redirect_stderr(err_buf):
                rc = w1h.main(["--check-w1h"])
            obj = json.loads(err_buf.getvalue())
            assert rc == 2 and obj["step"] == "CHECK_W1H" and obj["status"] == "OUTPUT_WRITE_FAILED"
            assert obj["reason_codes"] == ["output_write_failed:ValueError"]
            print(f"W1HV05_P2_01_CLOSED_STRINGIO force_color={fc}: rc={rc} step={obj['step']} codes={obj['reason_codes']}")
        finally:
            if old_fc is None:
                os.environ.pop("FORCE_COLOR", None)
            else:
                os.environ["FORCE_COLOR"] = old_fc
            if old_pc is None:
                os.environ.pop("PYTHON_COLORS", None)
            else:
                os.environ["PYTHON_COLORS"] = old_pc

    p_col = subprocess.run(
        [sys.executable, "-I", str(TOOL), "--help"],
        cwd=str(REPO), capture_output=True, text=True,
        env={**ENV_CLEAN, "FORCE_COLOR": "1", "PYTHON_COLORS": "1"},
        check=False,
    )
    assert p_col.returncode == 0 and ("\x1b" not in p_col.stdout)
    print(f"W1HV05_P2_01_HELP_FORCE_COLOR: rc={p_col.returncode} has_ansi={chr(27) in p_col.stdout}")

    suite = unittest.TestSuite()
    suite.addTest(tw1h.TestV04OutputsAndTools("test_52_output_write_failure_is_a_fixed_code"))
    suite.addTest(tw1h.TestV05OutputsParserRecords("test_58_argument_parser_does_not_touch_a_closed_console"))
    suite.addTest(tw1h.TestV06OutputsAndParser("test_65_help_formatter_never_asks_the_console_about_colour"))
    res_u = unittest.TextTestRunner(stream=io.StringIO(), verbosity=0).run(suite)
    assert res_u.wasSuccessful() and res_u.testsRun == 3
    print(f"TARGETED_OFFICIAL_TESTS(test_52,test_58,test_65): ran={res_u.testsRun} ok={res_u.wasSuccessful()}")

    for argv in (["--help"], ["-h"], ["EVAL_W1H", "-h"], ["RUN_TAU2_16", "--help"], ["VERIFY_REUSE", "-h"], []):
        for label, extra in (("buffered", {}), ("unbuffered", {"PYTHONUNBUFFERED": "1"})):
            rc, err = run_broken_stdout(argv, extra)
            obj = json.loads(err)
            assert rc == 2 and obj["step"] == "CLI" and obj["status"] == "OUTPUT_WRITE_FAILED"
            assert obj["reason_codes"] == ["output_write_failed:BrokenPipeError"]
            assert "Exception ignored" not in err
    print("W1HV05_P3_01_BROKEN_STDOUT_HELP: cases=12/12 rc=2 step=CLI codes=['output_write_failed:BrokenPipeError'] ignored=False")

    # S2: FIX-1, FIX-2, FIX-3 independent spot checks + 133 sealed/producer JSONs
    print("\n[S2. FIX1_FIX2_FIX3_CHECKS]")
    fix1_cases = [
        ("int_1e18+100", 1000000000000000100, None),
        ("dec_1e18+100", Decimal("1000000000000000100.0"), None),
        ("exp_1e18+100", Decimal("10000000000000001e2"), None),
        ("int_1e18+128", 1000000000000000128, "raw_number_not_float64"),
        ("dec_1e18+128", Decimal("1000000000000000128.0"), "raw_number_not_float64"),
        ("int_1e23", 10**23, None),
        ("dec_1e23", Decimal("1e23"), None),
        ("int_2p53", 2**53, None),
        ("int_2p53+1", 2**53 + 1, "raw_number_not_float64"),
        ("int_2p53+2", 2**53 + 2, None),
        ("int_0", 0, None),
        ("dec_-0.0", Decimal("-0.0"), None),
        ("int_1e5000", 10**5000, "raw_number_out_of_range"),
        ("dec_1e-9999999999", Decimal("1e-9999999999"), "raw_number_underflow"),
        ("dec_0e-9999999999", Decimal("0e-9999999999"), None),
    ]
    for name, val, exp in fix1_cases:
        got = w1h.raw_number_code_w1h(val)
        assert got == exp, f"FIX-1 {name}: {got} != {exp}"
    json_files = sorted(p for p in (REPO / "docs" / "data").glob("suyoung_3d_wave1*/**/*.json") if p.is_file())
    refused_cnt = 0
    for jf in json_files:
        _o, twin, err = w1h.load_json_strict_twin_w1h(jf)
        if err is not None or w1h.raw_number_errors_w1h(twin, kind="other"):
            refused_cnt += 1
    assert len(json_files) == 133 and refused_cnt == 0
    print(f"FIX1_NUMBER_RULE: cases={len(fix1_cases)}/{len(fix1_cases)} exact sealed_producer_jsons={len(json_files)} refused={refused_cnt}")

    class _SubF64(np.float64):
        pass

    class _SubDec(Decimal):
        pass

    class _SubInt(int):
        pass

    class _SubFloat(float):
        pass

    refused_types = [
        _SubF64(0.1), _SubDec("1.0"), _SubInt(1), _SubFloat(1.0),
        np.longdouble("-1e-400"), np.array(Decimal("-1e-400")), np.float32(0.0),
        np.int64(0), np.bool_(False), bytearray(b"-1e-400"), memoryview(b"1"), frozenset({1}),
    ]
    for v in refused_types:
        assert w1h.raw_number_code_w1h(v) == "raw_number_type", f"FIX-2 allowed {type(v)}"
    for v in (np.float64(5e-324), np.float64(-0.0), np.float64("nan"), np.float64("inf")):
        assert w1h.raw_number_code_w1h(v) is None
    with np.printoptions(legacy="1.13"):
        assert w1h.raw_number_code_w1h(np.float64(0.12345678901234568)) == "raw_number_type"
    print(f"FIX2_API_TYPES: refused={len(refused_types)}/{len(refused_types)} legacy113_refused=True np_f64_controls=4/4")

    bad_outs = ("marker/.", "marker/", "marker//", "marker/./", "sub/marker/.", "marker/x/..", "", ".", "..", "/")
    for s in bad_outs:
        try:
            w1h._require_output_name_w1h(s)
            raise AssertionError(f"FIX-3 allowed {s!r}")
        except w1h._OutputWriteFailed as exc:
            assert exc.exc_name == "output_path_without_name"
    for s in ("marker", "./marker", "sub/marker.json"):
        w1h._require_output_name_w1h(s)
    print(f"FIX3_OUTPUT_NAMES: refused={len(bad_outs)}/{len(bad_outs)} controls=3/3")

    # S3: New non-blocking findings (P2-01, P2-02, P3-01)
    print("\n[S3. NEW_NONBLOCKING_FINDINGS]")
    # W1HV06-P2-01: broken stderr + open stdout on usage error -> JSON says rc=2, process exits rc=120
    p2_01_rows = []
    for argv in (["EVAL_W1H", "--no-such-option"], ["--no-such-option"], ["RUN_TAU2_16"]):
        for label, extra in (("buffered", {}), ("unbuffered", {"PYTHONUNBUFFERED": "1"})):
            rc, out = run_broken_stderr(argv, extra)
            obj = json.loads(out)
            assert obj["step"] == "CLI" and obj["rc"] == 2 and obj["status"] == "OUTPUT_WRITE_FAILED"
            assert obj["reason_codes"] == ["output_write_failed:BrokenPipeError"]
            assert rc == 120, f"expected rc=120, got {rc}"
            p2_01_rows.append((argv[0], label, rc, obj["rc"]))
    print(f"W1HV06-P2-01 (P2 broken-stderr rc=120): cases={len(p2_01_rows)}/6 all_process_rc=120 all_json_rc=2")

    # W1HV06-P2-02: POSIX 1>&- and 2>&- stream redirection
    for argv, exp_rc in ((["--help"], 0), (["-h"], 0), (["EVAL_W1H", "-h"], 0), ([], 1)):
        rc, err = run_closed_fd(argv, close_fd=1)
        assert rc == exp_rc and err.startswith("usage:") and not err.lstrip().startswith("{")
    rc_chk1, err_chk1 = run_closed_fd(["--check-w1h"], close_fd=1)
    obj_chk1 = json.loads(err_chk1)
    assert rc_chk1 == 2 and obj_chk1["status"] == "OUTPUT_WRITE_FAILED"
    rc_u2, out_u2 = run_closed_fd(["EVAL_W1H", "--no-such-option"], close_fd=2)
    assert rc_u2 == 2 and out_u2.startswith("usage:") and '"OUTPUT_WRITE_FAILED"' in out_u2
    json_ok_u2 = True
    try:
        json.loads(out_u2)
    except json.JSONDecodeError:
        json_ok_u2 = False
    assert not json_ok_u2
    print(
        "W1HV06-P2-02 (P2 closed-fd 1>&-/2>&-): "
        "1>&-_help_rcs=[0,0,0,1] 1>&-_usage_on_stderr=True 1>&-_check_rc=2 "
        f"2>&-_usage_error_rc={rc_u2} 2>&-_stdout_mixed_nonjson={not json_ok_u2}"
    )

    # W1HV06-P3-01: direct API ndarray in status raises ValueError in classify_w1g_arm_completion
    b = {tw1h.G1: {"status": "OK", "run_id": tw1h.TEST_RUN_ID}, tw1h.G3: {"status": "OK", "run_id": tw1h.TEST_RUN_ID}}
    r101, h1, r202, h2 = tw1h._four_receipts(w1h, run_id=tw1h.TEST_RUN_ID)
    h1["status"] = np.array([1, 2])
    raised_name = None
    try:
        w1h.evaluate_w1h_refine_12c_14c(
            r101, h1, r202, h2, reuse_binding=b, reuse_inputs={tw1h.G1: [], tw1h.G3: []}, run_id=tw1h.TEST_RUN_ID,
        )
    except ValueError as exc:
        raised_name = type(exc).__name__
    assert raised_name == "ValueError"
    print(f"W1HV06-P3-01 (P3 API status=ndarray): uncaught_exception={raised_name}")

    # S4: Saved baseline script cross-checks
    print("\n[S4. BASELINE_EVIDENCE_CHECKS]")
    for label, script_rel, saved_rel, exp_diffs in [
        ("count_boundaries",
         "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries.py",
         "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/count_boundaries_output.txt", 1),
        ("trace_gate_reads",
         "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/trace_gate_reads.py",
         "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v05_fix_evidence_20261216/trace_gate_reads_output.txt", 1),
        ("codex_v03_verify",
         "docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py",
         "docs/reviews/codex_w1h_v05_recheck_evidence_20261216/posix/legacy.stdout", 0),
    ]:
        p = subprocess.run([sys.executable, "-B", str(REPO / script_rel)], cwd=str(REPO),
                           capture_output=True, text=True, env=ENV_CLEAN, check=True)
        s_lines = (REPO / saved_rel).read_text(encoding="utf-8").splitlines()
        o_lines = p.stdout.splitlines()
        diffs = sum(1 for i in range(max(len(s_lines), len(o_lines)))
                    if (s_lines[i] if i < len(s_lines) else None) != (o_lines[i] if i < len(o_lines) else None))
        assert p.stderr == "" and diffs == exp_diffs
        print(f"BASELINE {label}: rc=0 stderr=0B lines={len(o_lines)} diff_lines={diffs}")

    p_1g = subprocess.run(
        [sys.executable, "-I", str(SCRIPTS / "test_suyoung_3d_wave1g.py")],
        cwd=str(REPO), capture_output=True, text=True, env=ENV_CLEAN, check=True,
    )
    assert "Ran 20 tests" in p_1g.stderr and "\nOK" in p_1g.stderr
    print("FROZEN_1G_SUITE: rc=0 ran=20 ok=True")
    print("\nSUMMARY: VERDICT=GO NEW_P1=0 NEW_P2=2 NEW_P3=1 ALL_ASSERTIONS_PASSED=True")


if __name__ == "__main__":
    main()
