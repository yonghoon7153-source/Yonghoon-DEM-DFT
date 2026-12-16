#!/usr/bin/env python3
"""Deterministic independent verification & counterexample suite for W1H-V04-RECHECK-1216.

Pinned to claude/stoic-knuth-NObVQ-backup @ e61f54f08163829ade7f54cc5fb549c69eee6746.
Read-only on repository files; writes temporary fixtures only inside tempfile.TemporaryDirectory().
"""
from __future__ import annotations

import contextlib
import copy
from decimal import Decimal
from fractions import Fraction
import hashlib
import io
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
SCRIPTS = REPO / "scripts"
TOOL = SCRIPTS / "suyoung_3d_wave1h.py"
REVIEW_PIN = "e61f54f08163829ade7f54cc5fb549c69eee6746"
PREV_PIN = "5c14c273d"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

import suyoung_3d_wave1g as w1g  # noqa: E402
import suyoung_3d_wave1h as w1h  # noqa: E402
import test_suyoung_3d_wave1h as tw  # noqa: E402


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_git(*args: str) -> str:
    p = subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True, check=True)
    return p.stdout.strip()


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def main() -> int:
    # ------------------------------------------------------------------
    # S0: Baseline fingerprints, self-check, diffs, allowlist, frozen 1G & legacy verify
    # ------------------------------------------------------------------
    section("S0_BASELINE_AND_FINGERPRINTS")
    expected_shas = {
        "scripts/suyoung_3d_wave1h.py": "7979f812668d450f91f5f2a7f501f5d9f11db04851f6d65adda868bf40fdd474",
        "scripts/test_suyoung_3d_wave1h.py": "2916b45752b3dc9f3db89ee916a6c7921d249b5aa3aee64ce666e1dfdf209e5f",
        "scripts/suyoung_3d_wave1g.py": "2ed364ecbaee3732373e64ae283130e6281e882570ca55ecbe4faeeacee8ba4a",
        "scripts/suyoung_3d_am_benchmark.py": "76d0cf3a794732de3f2e462abf5de375d2b1dffe00398b3cb883fcb662c553de",
        "scripts/suyoung_3d_stage4_dev.py": "3556aa8f3ecc807a261fa2ca0f22aacd27c9a0998045e73ae8001a85bbe03f22",
        "scripts/additives.py": "e22782501ddb0d2bd5ac8cce381c48ff3b0c1bbb570489f4f6345612dc79d84a",
    }
    for rel, want in expected_shas.items():
        got = sha256_file(REPO / rel)
        assert got == want, (rel, got, want)
        print(f"SHA_OK {rel} {got[:12]} bytes={len((REPO / rel).read_bytes())}")

    chk = w1h.run_self_check_w1h()
    assert chk["status"] == "CHECK_W1H_OK"
    assert chk["tool_version"] == "v0.4"
    assert chk["producer_pins_ok"] is True
    assert chk["plan_sha256"] == "1e015cefaa0867b24faaff6dc261e0d680275d5e6ffeb4e7c9940b50da3e7142"
    print(f"CHECK_W1H status={chk['status']} version={chk['tool_version']} plan={chk['plan_sha256'][:12]}")
    print(f"ALLOWLIST scopes={len(w1h.WAVE1H_REASON_SCOPES)} codes={len(w1h.WAVE1H_REASON_CODES)}")
    assert len(w1h.WAVE1H_REASON_SCOPES) == 17
    assert len(w1h.WAVE1H_REASON_CODES) == 702

    diff_sd = run_git("diff", "--name-status", PREV_PIN, REVIEW_PIN, "--", "scripts", "docs/data")
    print("DIFF_SCRIPTS_DATA:", diff_sd.replace("\n", " | "))
    assert sorted(diff_sd.splitlines()) == [
        "M\tscripts/suyoung_3d_wave1h.py",
        "M\tscripts/test_suyoung_3d_wave1h.py",
    ]
    diff_prereg = run_git(
        "diff", "--numstat", PREV_PIN, REVIEW_PIN, "--",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
    )
    print("DIFF_PREREG_NUMSTAT:", diff_prereg)
    assert diff_prereg.startswith("2\t0\t")

    p_1g = subprocess.run([sys.executable, "-I", str(SCRIPTS / "test_suyoung_3d_wave1g.py")],
                          cwd=REPO, capture_output=True, text=True, check=False)
    assert p_1g.returncode == 0 and "Ran 20 tests" in p_1g.stderr and "OK" in p_1g.stderr
    print(f"TEST_1G rc={p_1g.returncode} ok=True tests=20")

    p_leg = subprocess.run(
        [sys.executable, "-I", str(REPO / "docs/reviews/codex_w1h_fix_recheck_evidence_20261215/verify.py")],
        cwd=REPO, capture_output=True, text=True, check=False,
    )
    ref_leg = (REPO / "docs/reviews/codex_w1h_fix2_recheck_evidence_20261216/posix/legacy.stdout").read_text(encoding="utf-8")
    assert p_leg.returncode == 0 and p_leg.stdout == ref_leg
    print(f"CODEX_LEGACY rc={p_leg.returncode} lines={len(p_leg.stdout.splitlines())} exact_match=True")

    # ------------------------------------------------------------------
    # S1: G1-G4 closure verification + sealed raw-decimal check
    # ------------------------------------------------------------------
    section("S1_G1_G4_CLOSURE_VERIFICATION")
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        argv, patched, paths = tw._cli_full_setup(w1h, tdp)
        t16_p, rec_p, rc_p = paths["h1_t16"], tdp / "h1_rec.json", paths["r101_recomputed_t16"]
        t16_bytes, rec_bytes, rc_bytes = t16_p.read_bytes(), rec_p.read_bytes(), rc_p.read_bytes()

        def eval_recipe(token: str = "4.59", **kw):
            t16_text, rec_text = tw._recipe_h1_texts(t16_bytes, rec_bytes, token=token, **kw)
            t16_p.write_text(t16_text, encoding="utf-8")
            rec_p.write_text(rec_text, encoding="utf-8")
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                 mock.patch.object(w1g, "probe_live_ram_budget", return_value=tw.RAM):
                rc, _out, _err, esc = tw._run_main_both(w1h, argv)
            assert esc is None
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            det = json.loads((tdp / "eval.detail.json").read_text(encoding="utf-8"))
            return rc, ev, det

        for tok, exp in (("4.59", ("GO", "GO")), ("4.5900", ("GO", "GO")), ("459e-2", ("GO", "GO")),
                         ("4.59000000", ("GO", "GO")), ("4.5899", ("GO", "SCIENTIFIC_HOLD"))):
            rc, ev, _det = eval_recipe(tok)
            assert (rc, ev["mechanical_verdict"], ev["transport_verdict"], ev["tech_reasons"]) == (0, *exp, [])
            print(f"G1_CLI_VALID token={tok} rc={rc} M={ev['mechanical_verdict']} T={ev['transport_verdict']}")

        for tok in ("4.5899999999999998", "4.5899999999999990", "4.589999999999999999999999999999998"):
            rc, ev, det = eval_recipe(tok)
            assert rc == 2 and ev["mechanical_verdict"] == "TECH_ERROR" and ev["transport_verdict"] == "TECH_ERROR"
            assert "s101_14c:t16:row_storage_raw_off_precision:t16_offset" in ev["tech_reasons"]
            assert det["seeds"]["s101"]["rel_tau2_geom16"] is None
            print(f"G1_CLI_REFUSED token={tok} rc={rc} M={ev['mechanical_verdict']} det_rel={det['seeds']['s101']['rel_tau2_geom16']}")

        rc, ev, det = eval_recipe("4.59", vl_token="4.5900000000000001")
        assert rc == 2 and "s101_14c:receipt:row_storage_raw_off_precision:voxel_load" in ev["tech_reasons"]
        assert det["seeds"]["s101"]["rel_tau2_geom16"] is None
        print(f"G1_CLI_VL_REFUSED rc={rc} code_present=True det_rel={det['seeds']['s101']['rel_tau2_geom16']}")

        rc, ev, det = eval_recipe("4.59", c1r_token="0e-99999999999999999999")
        assert rc == 2 and "s101_14c:t16:json_decimal_out_of_range" in ev["tech_reasons"]
        assert det["seeds"]["s101"]["rel_tau2_geom16"] is None
        print(f"G1_CLI_OOR_REFUSED rc={rc} code_present=True det_rel={det['seeds']['s101']['rel_tau2_geom16']}")

        rcd = json.loads(rc_bytes)
        v1 = rcd["offsets"][1]["tau2_bulk_fv"]
        tok_rc = repr(v1) + "00000000000001"
        assert float(tok_rc) == v1
        rcd["offsets"][1]["tau2_bulk_fv"] = "TOK_RC"
        rc_p.write_text(json.dumps(rcd).replace('"TOK_RC"', tok_rc), encoding="utf-8")
        rc, ev, _det = eval_recipe("4.59")
        assert rc == 2 and "s101_12c:recomputed_t16:row_storage_raw_off_precision:t16_offset" in ev["tech_reasons"]
        assert "s101_12c:reuse_binding_not_ok" in ev["tech_reasons"]
        rc_p.write_bytes(rc_bytes)
        print(f"G1_CLI_RECOMP_REFUSED rc={rc} binding_not_ok=True")

        # 5000 trailing zeros & big 4dp precision-loss control
        rc, ev, _det = eval_recipe("4.59" + "0" * 5000)
        assert rc == 0 and ev["both_go"] is True
        rc_b, ev_b, _det_b = eval_recipe("123456789012345678.1234")
        assert rc_b == 2 and "s101_14c:row_storage_inconsistent:t16_offset" in ev_b["tech_reasons"]
        print(f"G1_CLI_EXTREME z5000_go={ev['both_go']} big4dp_tech={ev_b['mechanical_verdict']}")

    # High-digit (>28) & extreme exponent Decimal check (no context rounding / no DoS)
    assert w1h._decimal_places_w1h(Decimal("4.589999999999999999999999999999998")) == 33
    assert w1h._decimal_places_w1h(Decimal("1E-999999999999999999")) == 999999999999999999
    print("G1_DECIMAL_PLACES_EXACT dp33=True exp1e18=True")

    # API G1 checks (valid Decimal across offset0/offset1/voxel_load; invalid Decimal/Fraction/str/NaN/sNaN)
    b_ok = {tw.G1: {"status": "OK", "run_id": tw.TEST_RUN_ID}, tw.G3: {"status": "OK", "run_id": tw.TEST_RUN_ID}}
    for label, fn in [
        ("offset0_Dec", lambda h1: h1["tau2_geom16"]["offsets"][0].__setitem__("tau2_bulk_fv", Decimal("4.59"))),
        ("offset1_Dec", lambda h1: h1["tau2_geom16"]["offsets"][1].__setitem__("tau2_bulk_fv", Decimal("4.59"))),
        ("voxel_load_Dec", lambda h1: h1["voxel_load"].__setitem__("tau2_bulk_fv", Decimal("4.59"))),
    ]:
        r101, h1, r202, h2 = tw._four_receipts(w1h, t_h1=4.59, run_id=tw.TEST_RUN_ID)
        fn(h1)
        res = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b_ok, reuse_inputs={tw.G1: [], tw.G3: []}, run_id=tw.TEST_RUN_ID)
        assert (res["mechanical_verdict"], res["transport_verdict"], res["tech_reasons"]) == ("GO", "SCIENTIFIC_HOLD", [])
        print(f"G1_API_VALID {label} M={res['mechanical_verdict']} T={res['transport_verdict']}")
    for bad in (Decimal("4.5900000000000001"), Decimal("NaN"), Decimal("sNaN"), Decimal("Infinity"), Fraction(459, 100), "4.59", True):
        r101, h1, r202, h2 = tw._four_receipts(w1h, t_h1=4.59, run_id=tw.TEST_RUN_ID)
        h1["tau2_geom16"]["offsets"][1]["tau2_bulk_fv"] = bad
        sink: dict = {}
        res = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b_ok, reuse_inputs={tw.G1: [], tw.G3: []},
                                              run_id=tw.TEST_RUN_ID, detail_sink=sink)
        assert res["mechanical_verdict"] == "TECH_ERROR" and sink["seeds"]["s101"]["rel_tau2_geom16"] is None
    print("G1_API_INVALID_ALL_REFUSED count=7 det_rel_none=True")

    # Sealed Wave 1F (128 rows) + Wave 1G Stage 1 (54 rows) under raw Decimal twin
    _, twin_1f, err_1f = w1h.load_json_strict_twin_w1h(REPO / "docs/data/suyoung_3d_wave1f_20261211/tau2_geom16_all8.json")
    assert err_1f is None
    n_1f, bad_1f = 0, 0
    for arm_obj in twin_1f.get("results", []):
        tb = arm_obj.get("tau2_geom16", {})
        bad_1f += len(w1h.raw_rows_off_precision_w1h(tb, kind="t16"))
        for row in tb.get("offsets", []):
            if row.get("se_percolating") is True and row.get("fv_converged") is True:
                n_1f += 1
    n_1g, bad_1g = 0, 0
    s1_dir = REPO / "docs/data/suyoung_3d_wave1g_stage1_20261214/return_406783"
    for p in sorted((s1_dir / "post_stage1").glob("t16_*.json")):
        _, twg, err_g = w1h.load_json_strict_twin_w1h(p)
        assert err_g is None
        bad_1g += len(w1h.raw_rows_off_precision_w1h(twg, kind="t16"))
        n_1g += sum(1 for r in twg["offsets"] if r.get("se_percolating") is True and r.get("fv_converged") is True)
    for p in sorted((s1_dir / "out_wave1g").glob("w1g_*.json")):
        _, twg, err_g = w1h.load_json_strict_twin_w1h(p)
        assert err_g is None
        bad_1g += len(w1h.raw_rows_off_precision_w1h(twg, kind="receipt"))
        for k in ("voxel_load", "voxel_unload"):
            vl = twg.get(k)
            if isinstance(vl, dict) and vl.get("se_percolating") is True and vl.get("fv_converged") is True:
                n_1g += 1
                if w1h.row_storage_off_precision_w1h(vl):
                    bad_1g += 1
    assert n_1f == 128 and bad_1f == 0 and n_1g == 54 and bad_1g == 0
    print(f"G1_SEALED_RAW_TWIN w1f_rows={n_1f} w1f_bad={bad_1f} w1g_rows={n_1g} w1g_bad={bad_1g}")

    # G3 closure check
    live = tw._tool_fingerprints()
    rotated = live["wave1h_tool_sha256"][1:] + live["wave1h_tool_sha256"][:1]
    assert w1h.adopted_tools_errors_w1h(live) == []
    assert w1h.adopted_tools_errors_w1h({**live, "wave1h_tool_sha256": "0" * 64}) == ["adopted_tools_not_running_tool:wave1h_tool_sha256"]
    assert w1h.adopted_tools_errors_w1h({**live, "wave1h_tool_sha256": rotated}) == ["adopted_tools_not_running_tool:wave1h_tool_sha256"]
    assert w1h.adopted_tools_errors_w1h({**live, "wave1h_tool_sha256": live["wave1h_tool_sha256"].upper()}) == ["adopted_tools_not_hex:wave1h_tool_sha256"]
    print("G3_API_ADOPTED_TOOLS_CLOSED live_ok=True zero64_refused=True rotated_refused=True upper_refused=True")

    # G4 closure check
    for bad_rule in ("intersect", "", None, "own_window_each_arm ", "OWN_WINDOW_EACH_ARM"):
        r101, h1, r202, h2 = tw._four_receipts(w1h)
        h1["tau2_geom16"]["w1h_window"]["rule"] = bad_rule
        res = tw._eval4(w1h, r101, h1, r202, h2)
        assert res["mechanical_verdict"] == "TECH_ERROR" and "s101_14c:window_chain:w1h_window_rule_not_own" in res["tech_reasons"]
    print("G4_14C_WINDOW_RULE_CLOSED bad_rules_refused=5")

    # G2 core paths (parent=ordinary file + POSIX closed fd 1)
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "FILE_PARENT").write_text("x\n", encoding="utf-8")
        eval_args = []
        for role in ("r101", "r202", "h1", "h2"):
            for flag in (("receipt", "npz", "t16", "recomputed-t16") if role[0] == "r" else ("receipt", "npz", "t16")):
                eval_args += [f"--{role}-{flag}", "absent"]
        for cmd, args in (
            ("RUN_TAU2_16", ["--arm", tw.H1, "--npz", "absent.npz"]),
            ("EVAL_W1H", eval_args + ["--run-id", tw.TEST_RUN_ID]),
            ("VERIFY_REUSE", ["--arm", tw.G1, "--receipt", "absent", "--t16", "absent"]),
        ):
            r = subprocess.run([sys.executable, "-I", str(TOOL), cmd, *args, "--out", "FILE_PARENT/out.json"],
                               cwd=root, capture_output=True, text=True, check=False)
            assert r.returncode == 2 and r.stderr == "" and json.loads(r.stdout)["status"] == "OUTPUT_WRITE_FAILED"
        r_fd = subprocess.run(
            ["bash", "-c", f"{sys.executable} -I {TOOL} EVAL_W1H " + " ".join(eval_args) + " --run-id r1 --out ev.json 1>&-"],
            cwd=root, capture_output=True, text=True, check=False,
        )
        assert r_fd.returncode == 2 and json.loads(r_fd.stderr)["status"] == "OUTPUT_WRITE_FAILED" and "Traceback" not in r_fd.stderr
        print("G2_CORE_PATHS_CLOSED parent_file_3cmds=OK posix_closed_fd1=OK")

    # ------------------------------------------------------------------
    # S2: New findings (direct counterexamples)
    # ------------------------------------------------------------------
    section("S2_NEW_FINDINGS_COUNTEREXAMPLES")

    # W1HV04-P2-01: Q2 non-row raw-JSON vs float64 verdict flips
    # Part A: verify all 44 strict-< mechanical boundaries on real s101/s202 (0 HOLD->GO, 44 GO->HOLD)
    n_strict_bounds, n_hold_to_go, n_go_to_hold = 0, 0, 0
    for arm in (tw.G1, tw.G3):
        rec_d = json.loads((REPO / w1h.WAVE1H_REUSE_12C[arm]["sealed_receipt_relpath"]).read_text(), parse_float=Decimal)
        tgt = rec_d["target_gpa"]
        bounds = [
            (rec_d["phi_deformed_j_load"] + Decimal("0.01"), "lt"),
            (rec_d["phi_deformed_j_load"] - Decimal("0.01"), "gt"),
            (rec_d["f_am_top_hold_end"] + Decimal("0.05"), "lt"),
            (rec_d["f_am_top_hold_end"] - Decimal("0.05"), "gt"),
            (Decimal("0.01"), "lt"),  # ke_am upper
            (Decimal("0.01"), "lt"),  # ke_se upper
            (tgt * Decimal("1.15"), "lt"), (tgt * Decimal("0.85"), "gt"),  # p_top_at_target
            (tgt * Decimal("1.15"), "lt"), (tgt * Decimal("0.85"), "gt"),  # p_bot_at_target
            (tgt * Decimal("1.15"), "lt"), (tgt * Decimal("0.85"), "gt"),  # p_top_hold
            (tgt * Decimal("1.15"), "lt"), (tgt * Decimal("0.85"), "gt"),  # p_bot_hold
        ]
        for pk in ("p_top_at_target_gpa", "p_bot_at_target_gpa", "p_top_hold_last25_gpa", "p_bot_hold_last25_gpa"):
            bounds.append((rec_d[pk] + Decimal("0.10") * tgt, "lt"))
            bounds.append((rec_d[pk] - Decimal("0.10") * tgt, "gt"))
        for B, side in bounds:
            n_strict_bounds += 1
            f0 = float(B)
            cands = (math.nextafter(f0, -math.inf), f0, math.nextafter(f0, math.inf))
            h2g = g2h = False
            for fc in cands:
                dc = Decimal(str(fc))
                mid_lo = (Decimal(math.nextafter(fc, -math.inf)) + Decimal(fc)) / 2
                mid_hi = (Decimal(fc) + Decimal(math.nextafter(fc, math.inf))) / 2
                passes = (dc < B) if side == "lt" else (dc > B)
                if passes and ((side == "lt" and mid_hi >= B) or (side == "gt" and mid_lo <= B)):
                    h2g = True
                if (not passes) and ((side == "lt" and mid_lo < B) or (side == "gt" and mid_hi > B)):
                    g2h = True
            n_hold_to_go += int(h2g)
            n_go_to_hold += int(g2h)
    assert n_strict_bounds == 44 and n_hold_to_go == 0 and n_go_to_hold == 44
    print(f"W1HV04_P2_01_STRICT_44 bounds={n_strict_bounds} hold_to_go={n_hold_to_go} go_to_hold={n_go_to_hold}")

    # Part B: LIVE CLI + API repro of inclusive-boundary HOLD->GO and TECH->GO flips!
    with tempfile.TemporaryDirectory() as td:
        tdp = Path(td)
        argv, patched, paths = tw._cli_full_setup(w1h, tdp)
        h1_rec_p, h1_t16_p = tdp / "h1_rec.json", paths["h1_t16"]
        orig_rec = h1_rec_p.read_text(encoding="utf-8")
        orig_t16 = h1_t16_p.read_text(encoding="utf-8")

        def run_cli_raw(rec_txt: str, t16_txt: str):
            h1_rec_p.write_text(rec_txt, encoding="utf-8")
            h1_t16_p.write_text(t16_txt, encoding="utf-8")
            with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
                 mock.patch.object(w1g, "probe_live_ram_budget", return_value=tw.RAM):
                rc, _out, _err, esc = tw._run_main_both(w1h, argv)
            assert esc is None
            ev = json.loads((tdp / "eval.json").read_text(encoding="utf-8"))
            return rc, ev["mechanical_verdict"], ev["transport_verdict"], ev["both_go"]

        # Control: ke_am = -1e-300 -> SCIENTIFIC_HOLD
        rd = json.loads(orig_rec)
        rd["ke_am_over_wext_target"] = "TOK"
        c_ctrl = run_cli_raw(json.dumps(rd).replace('"TOK"', "-1e-300"), orig_t16)
        c_ke_am = run_cli_raw(json.dumps(rd).replace('"TOK"', "-1e-400"), orig_t16)
        assert c_ctrl == (0, "SCIENTIFIC_HOLD", "GO", False)
        assert c_ke_am == (0, "GO", "GO", True)
        print(f"W1HV04_P2_01_KE_AM ctrl_-1e-300={c_ctrl} attack_-1e-400={c_ke_am}")

        rd = json.loads(orig_rec)
        rd["ke_se_over_wext_target"] = "TOK"
        c_ke_se = run_cli_raw(json.dumps(rd).replace('"TOK"', "-1e-400"), orig_t16)
        assert c_ke_se == (0, "GO", "GO", True)
        print(f"W1HV04_P2_01_KE_SE attack_-1e-400={c_ke_se}")

        td16 = json.loads(orig_t16)
        td16["r_gb"] = "TOK"
        c_rgb = run_cli_raw(orig_rec, json.dumps(td16).replace('"TOK"', "1e-400"))
        assert c_rgb == (0, "GO", "GO", True)
        print(f"W1HV04_P2_01_RGB attack_1e-400={c_rgb}")

        td16 = json.loads(orig_t16)
        td16["c1r_roll"]["status"] = "EXACT_FULL_F64"
        td16["c1r_roll"]["rel_tau2_raw"] = "TOK"
        td16["c1r_roll"]["abs_phi_raw"] = 0.0
        c_c1r_ex = run_cli_raw(orig_rec, json.dumps(td16).replace('"TOK"', "1e-400"))
        assert c_c1r_ex == (0, "GO", "GO", True)
        print(f"W1HV04_P2_01_C1R_EXACT attack_1e-400={c_c1r_ex}")

        td16 = json.loads(orig_t16)
        td16["c1r_roll"]["status"] = "WITHIN_TOL_FULL_F64"
        td16["c1r_roll"]["rel_tau2_raw"] = "TOK"
        td16["c1r_roll"]["abs_phi_raw"] = 0.0
        c_c1r_wt = run_cli_raw(orig_rec, json.dumps(td16).replace('"TOK"', "0.00000100000000000000005"))
        assert c_c1r_wt == (0, "GO", "GO", True)
        print(f"W1HV04_P2_01_C1R_WITHIN_TOL attack_1e-6+5e-23={c_c1r_wt}")

        # Reverse GO -> HOLD on strict-< mechanical boundary
        rd = json.loads(orig_rec)
        rd["phi_deformed_j_load"] = "TOK"
        c_rev_phi = run_cli_raw(json.dumps(rd).replace('"TOK"', "0.75860999999999999"), orig_t16)
        assert c_rev_phi == (0, "SCIENTIFIC_HOLD", "GO", False)
        print(f"W1HV04_P2_01_REV_PHI exact_GO_token_0.75860999999999999={c_rev_phi}")

    # API also flips ke_am = Decimal("-1e-400") -> GO/GO because w1g._dec calls float()
    r101, h1, r202, h2 = tw._four_receipts(w1h, run_id=tw.TEST_RUN_ID)
    h1["ke_am_over_wext_target"] = Decimal("-1e-400")
    res_api_ke = w1h.evaluate_w1h_refine_12c_14c(r101, h1, r202, h2, reuse_binding=b_ok, reuse_inputs={tw.G1: [], tw.G3: []}, run_id=tw.TEST_RUN_ID)
    assert res_api_ke["both_go"] is True
    print(f"W1HV04_P2_01_API_KE_AM Decimal(-1e-400)_both_go={res_api_ke['both_go']}")

    # W1HV04-P2-02: G2 residual — empty-name --out . and --out / escape main() with ValueError traceback rc=1
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        eval_args = []
        for role in ("r101", "r202", "h1", "h2"):
            for flag in (("receipt", "npz", "t16", "recomputed-t16") if role[0] == "r" else ("receipt", "npz", "t16")):
                eval_args += [f"--{role}-{flag}", "absent"]
        for label, cmd in (
            ("EVAL_dot", [sys.executable, "-I", str(TOOL), "EVAL_W1H", *eval_args, "--run-id", "r1", "--out", "."]),
            ("EVAL_root", [sys.executable, "-I", str(TOOL), "EVAL_W1H", *eval_args, "--run-id", "r1", "--out", "/"]),
            ("T16_refusal_dot", [sys.executable, "-I", str(TOOL), "RUN_TAU2_16", "--arm", tw.H1, "--npz", "absent.npz", "--out", "."]),
            ("T16_refusal_root", [sys.executable, "-I", str(TOOL), "RUN_TAU2_16", "--arm", tw.H1, "--npz", "absent.npz", "--out", "/"]),
        ):
            r = subprocess.run(cmd, cwd=root, capture_output=True, text=True, check=False)
            last = r.stderr.strip().splitlines()[-1] if r.stderr.strip() else ""
            assert r.returncode == 1 and r.stdout == "" and "Traceback" in r.stderr and "empty name" in last
            print(f"W1HV04_P2_02_{label} rc={r.returncode} stdout_len={len(r.stdout)} traceback=True err={last}")
        r_ctl = subprocess.run([sys.executable, "-I", str(TOOL), "VERIFY_REUSE", "--arm", tw.G1, "--receipt", "absent", "--t16", "absent", "--out", "."],
                               cwd=root, capture_output=True, text=True, check=False)
        assert r_ctl.returncode == 2 and r_ctl.stderr == "" and json.loads(r_ctl.stdout)["status"] == "OUTPUT_WRITE_FAILED"
        print(f"W1HV04_P2_02_VERIFY_REUSE_dot_ctrl rc={r_ctl.returncode} status=OUTPUT_WRITE_FAILED stderr_len=0")

    # W1HV04-P2-03: Python 3.14 argparse color check fails on closed io.StringIO (test_52 L2551-2561)
    with tempfile.TemporaryDirectory() as td:
        full = Path(td) / "full"
        full.mkdir()
        argv, patched, _ = tw._cli_full_setup(w1h, full)
        closed, err_buf = io.StringIO(), io.StringIO()
        closed.close()
        escaped = None
        with mock.patch.object(w1h, "WAVE1H_REUSE_12C", patched), \
             mock.patch.object(w1g, "probe_live_ram_budget", return_value=tw.RAM), \
             contextlib.redirect_stdout(closed), contextlib.redirect_stderr(err_buf):
            try:
                rc_c = w1h.main([str(x) for x in argv])
            except Exception as exc:  # noqa: BLE001
                rc_c, escaped = None, type(exc).__name__
        py314 = sys.version_info >= (3, 14)
        print(f"W1HV04_P2_03_CLOSED_STRINGIO py314={py314} rc={rc_c} escaped={escaped}")
        if py314:
            assert escaped == "ValueError" and rc_c is None
        else:
            assert escaped is None and rc_c == 2

    # W1HV04-P3-01: _json_safe drops Decimal value to type name "Decimal"
    js_dec = w1h._json_safe(Decimal("4.59"))
    assert js_dec == "Decimal"
    print(f"W1HV04_P3_01_JSON_SAFE_DECIMAL got={js_dec!r}")

    # W1HV04-P3-02: check_reuse_binding_w1h does not check recomputed_t16 w1h_window.rule
    sealed_g1 = json.loads((s1_dir / "post_stage1" / f"t16_{tw.G1}.json").read_text(encoding="utf-8"))
    pin1 = w1h.WAVE1H_REUSE_12C[tw.G1]
    recomp = copy.deepcopy(sealed_g1)
    recomp["w1h_provenance"] = tw._full_provenance(f"{tw.G1}.npz", pin1["npz_sha256"], pin1["npz_bytes"])
    recomp["w1h_test_only"] = False
    recomp["w1h_run"] = {"run_id": tw.TEST_RUN_ID, "wave1h_tool_sha256": live["wave1h_tool_sha256"]}
    recomp["w1h_window"] = {"rule": "intersect", "window_box": recomp["window_box"], "nx": recomp["vox_nx"], "nz_used": 127}
    bnd = w1h.check_reuse_binding_w1h(sealed_g1, recomp, arm_name=tw.G1, adopted_tools=live, run_id=tw.TEST_RUN_ID)
    assert bnd["status"] == "OK" and bnd["reasons"] == []
    print(f"W1HV04_P3_02_RECOMP_WINDOW_RULE status={bnd['status']} reasons={bnd['reasons']}")

    # ------------------------------------------------------------------
    # S3: Target files LF / BOM hygiene check
    # ------------------------------------------------------------------
    section("S3_TARGET_FILES_HYGIENE")
    targets = [
        "scripts/suyoung_3d_wave1h.py",
        "scripts/test_suyoung_3d_wave1h.py",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/preregistration_draft.md",
        "docs/reviews/suyoung_3d_wave1h_12c14c_conv_20261215/v04_fix_evidence_20261216/README.md",
    ]
    for rel in targets:
        raw = (REPO / rel).read_bytes()
        assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")
        print(f"HYGIENE_OK {rel} cr=0 bom=0 bytes={len(raw)}")

    print("\nVERIFY_W1H_V04_RECHECK_ALL_OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
