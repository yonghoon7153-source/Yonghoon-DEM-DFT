#!/usr/bin/env python3
"""Independent adversarial verification suite for W23B-1207 (W23-02b + refinalize-preserved).

Pure Python (0 LAMMPS runs, 0 server/network calls, strictly blinded to real 7C/6C results).
Uses scripts/wad_followup_test_standins.py ONLY when external s6/s7 modules are absent.
"""
from __future__ import annotations

import ast
import contextlib
import csv
import hashlib
import inspect
import io
import json
import re
import shutil
import sys
import tempfile
import time
from decimal import Decimal
from pathlib import Path
from typing import Any
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parents[3]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import wad_followup_test_standins as _standins  # noqa: E402

_standins.install_if_missing()

import carbon_peel_followup_23run_pack as pack  # noqa: E402
import carbon_peel_stage2_run as s2  # noqa: E402
import carbon_peel_stage5_p1_closure_run as s5  # noqa: E402
import test_wad_followup_23run_pack as base  # noqa: E402
import test_wad_w2302b_refinalize as refin_t  # noqa: E402

_standins.patch_pack_code_hashes(pack)

EXPECTED_PACK_V8_SHA256 = "66af516f69344e55021743add689c9652d639aa54bcc4299b90cfce8794d7f72"
EXPECTED_PACK_V7_SHA256 = "7c44fc9f09dc59bdde347a3fdaab9ebeb674fa17a95f8c2a16c2a54cf8333747"


def _sha_tree(root: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    for fp in sorted(root.rglob("*"), key=lambda x: x.relative_to(root).as_posix()):
        if fp.is_file():
            out[fp.relative_to(root).as_posix()] = hashlib.sha256(fp.read_bytes()).hexdigest()
    return out


def _quiet_main(argv: list[str]) -> tuple[int, str, str]:
    buf_out, buf_err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(buf_out), contextlib.redirect_stderr(buf_err):
        rc = pack.main(argv)
    return rc, buf_out.getvalue(), buf_err.getvalue()


def _make_v7_source_out_dir(tp: Path) -> tuple[Path, Path]:
    """Create a realistic v7-stamped 395821-like source out-dir (pack_version=v7, v7 pack sha256, W23-02)."""
    nw_dir = tp / "nw_v7"
    base._write_fake_nw_caches(nw_dir, lmp_bin_sha=base.MOCK_SHA_A)
    orig = tp / "out_wad_followup_23run"
    calls: list[str] = []

    orig_collect = pack.collect_code_hashes

    def _collect_v7() -> dict[str, str]:
        d = dict(orig_collect())
        d["carbon_peel_followup_23run_pack.py"] = EXPECTED_PACK_V7_SHA256
        return d

    with (
        mock.patch.object(pack, "PACK_VERSION", "wad_followup_23run_v7"),
        mock.patch.object(pack, "PULL_TRACE_DUP_RULE", "W23-02"),
        mock.patch.object(pack, "collect_code_hashes", side_effect=_collect_v7),
        mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=refin_t._near_equal_mock_runner(calls)),
    ):
        rc, _, _ = _quiet_main(
            [
                "--mode",
                "run-all",
                "--out-dir",
                str(orig),
                "--nw-cache-dir",
                str(nw_dir),
                "--workers",
                "4",
                "--skip-lmp-qualify",
                "--mock-lmp-sha256",
                base.MOCK_SHA_A,
                "--confirm-design-go",
            ]
        )
    assert rc == 1, f"expected v7 395821-like rc=1, got {rc}"
    assert len(calls) == 23
    return orig, nw_dir


def check_0_sha_and_standins() -> None:
    print("=== CHECK 0: PACK SHA256 & STANDIN STATUS ===")
    pack_sha = pack._sha256_file(SCRIPTS_DIR / "carbon_peel_followup_23run_pack.py")
    print(f"pack_v8_sha256={pack_sha}")
    print(f"pack_v8_sha256_matches_expected={pack_sha == EXPECTED_PACK_V8_SHA256}")
    print(f"default_source_pack_sha256_matches_v7={pack.REFINALIZE_DEFAULT_SOURCE_PACK_SHA256 == EXPECTED_PACK_V7_SHA256}")
    print(f"standins_active={dict(_standins.STANDINS_ACTIVE)}")
    assert pack_sha == EXPECTED_PACK_V8_SHA256
    assert pack.REFINALIZE_DEFAULT_SOURCE_PACK_SHA256 == EXPECTED_PACK_V7_SHA256


def check_1_q1_w2302b_counterexamples() -> None:
    print("\n=== CHECK 1: Q1 W23-02b ADVERSARIAL COUNTEREXAMPLES ===")
    specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
    sp_7c = specs_by_id["S7C_plam30_B_s101_p95"]
    sp_6c = specs_by_id["S6C_fcr2x_all_mold20_s202"]
    params_7c = pack.get_peel_stop_params(sp_7c, A_app_um2=4.0)
    params_6c = pack.get_peel_stop_params(sp_6c, A_app_um2=4.0)

    with tempfile.TemporaryDirectory(prefix="w23b_q1_") as td:
        tp = Path(td)

        # 1a: Tail-force / truncation / early-stop flip inside 1e-2 * curve |max|
        # Peak = 1520.56 nN -> 0.01 * peak = 15.2056 nN (> f_stop = 5.0/10.0 nN and == truncation threshold!)
        txt = refin_t._make_real_shape_trace(26)
        lines = txt.splitlines()
        last_idxs = [i for i, ln in enumerate(lines) if ln.startswith("520000 ")]
        assert len(last_idxs) == 2
        p_l2 = lines[last_idxs[1]].split()
        p_l2[4] = "17.0"  # |17.0 - 2.44| / 1520.56 = 0.009575 < 0.01; 17.0 > 15.2056 (1% peak) & > f_stop
        lines[last_idxs[1]] = " ".join(p_l2)
        fp_1a = tp / "tail_flip.txt"
        fp_1a.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
        rows_f, st_f, ok_f, rsn_f = pack.parse_pull_trace_strict(fp_1a, peel_stop_params=params_7c, keep_boundary_dup="first")
        rows_l, st_l, ok_l, rsn_l = pack.parse_pull_trace_strict(fp_1a, peel_stop_params=params_7c, keep_boundary_dup="last")
        assert ok_f and rows_f is not None and st_f is not None
        cm_f = pack._peel_trace_curve_metrics(rows_f, 4.0)
        # Also evaluate cm on line-2 rows (without early-stop gate)
        rows_l_free, _, ok_lf, _ = pack.parse_pull_trace_strict(fp_1a, peel_stop_params=None, keep_boundary_dup="last")
        assert ok_lf and rows_l_free is not None
        cm_l = pack._peel_trace_curve_metrics(rows_l_free, 4.0)
        print(
            f"1a_tail_flip: w2302b_first_ok={ok_f} mode_first={st_f['peel_completion_mode']} "
            f"trunc_first={cm_f['truncated']} | last_early_stop_ok={ok_l} rsn_last={rsn_l} trunc_last={cm_l['truncated']}"
        )
        assert ok_f is True and cm_f["truncated"] is False
        assert ok_l is False and "peel_premature_stop_without_predicate" in rsn_l
        assert cm_l["truncated"] is True

        # 1b: Boundary-peak 0.99% shift flips strict >2.0x scoring (vs historical s101 1.990141x, margin 0.49%)
        f_pouch = Decimal("1083.772")
        f_mold_l1 = Decimal("2156.860")  # ratio = 1.9901418... < 2.0
        f_mold_l2 = f_mold_l1 * Decimal("1.0099")  # +0.99% (< 1e-2) -> ratio = 2.009844... > 2.0
        gt1, r1 = pack._score_strict_gt_2x_raw(f_mold_l1, Decimal("4.0"), f_pouch, Decimal("4.0"))
        gt2, r2 = pack._score_strict_gt_2x_raw(f_mold_l2, Decimal("4.0"), f_pouch, Decimal("4.0"))
        print(f"1b_gt2x_flip_within_1pct: l1_ratio={r1:.6f} gt2x={gt1} | l2_ratio={r2:.6f} gt2x={gt2}")
        assert gt1 is False and gt2 is True

        # 1c: Order-swap asymmetry in (b) when curve maximum lies on a duplicated chunk boundary
        base_txt, _ = base._make_pull_trace_text(0.20, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        blines = base_txt.splitlines()
        i20 = [i for i, ln in enumerate(blines) if ln.startswith("20000 ")]
        assert len(i20) == 2
        pa = blines[i20[0]].split()
        pb = blines[i20[1]].split()
        pa[4] = "1000.0"   # strictly above all other rows (0.20 MPa * 4000 = 800 nN)
        pb[4] = "1010.05"  # diff = 10.05: 10.05/1000 = 0.01005 > 0.01; 10.05/1010.05 = 0.009950 <= 0.01
        res_orders = []
        for tag, r_first, r_second in (("a_then_b", pa, pb), ("b_then_a", pb, pa)):
            mod = list(blines)
            mod[i20[0]] = " ".join(r_first)
            mod[i20[1]] = " ".join(r_second)
            fp = tp / f"asym_{tag}.txt"
            fp.write_text("\n".join(mod) + "\n", encoding="utf-8", newline="\n")
            _, _, ok_x, rsn_x = pack.parse_pull_trace_strict(fp, peel_stop_params=params_6c)
            res_orders.append((tag, ok_x, rsn_x))
        print(f"1c_order_asymmetry: {res_orders[0][0]}={res_orders[0][1]} ({res_orders[0][2]}) | {res_orders[1][0]}={res_orders[1][1]} ({res_orders[1][2]})")
        assert res_orders[0][1] is False and res_orders[1][1] is True

        # 1d: step=0 zero-kinematic blind spot + strict rejections (zero-max, overflow, sNaN, underscore)
        btxt2, _ = base._make_pull_trace_text(0.56, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        bl2 = btxt2.splitlines()
        # Insert duplicate at step 0 with 0 kinematic diff and +10 nN F_top (0.446% of 2240 nN)
        row0 = bl2[1].split()
        row0_b = list(row0)
        row0_b[4] = "10.0"
        mod_s0 = [bl2[0], bl2[1], " ".join(row0_b)] + bl2[2:]
        fp_s0 = tp / "step0_splice.txt"
        fp_s0.write_text("\n".join(mod_s0) + "\n", encoding="utf-8", newline="\n")
        _, st_s0, ok_s0, rsn_s0 = pack.parse_pull_trace_strict(fp_s0, peel_stop_params=params_6c)
        print(f"1d_step0_force_diff_10nN: ok={ok_s0} rsn={rsn_s0} kin_max_db={st_s0['boundary_dup_stats']['kinematic_max_rel_diff']['disp_band_um']['max'] if st_s0 else None}")
        assert ok_s0 is True

        # step=0 disp_band_um 0 vs 1e-30 -> REJECT
        row0_kin = list(row0)
        row0_kin[2] = "1e-30"
        fp_s0k = tp / "step0_kin.txt"
        fp_s0k.write_text("\n".join([bl2[0], bl2[1], " ".join(row0_kin)] + bl2[2:]) + "\n", encoding="utf-8", newline="\n")
        _, _, ok_s0k, rsn_s0k = pack.parse_pull_trace_strict(fp_s0k, peel_stop_params=params_6c)
        assert ok_s0k is False

        # zero-max other_col with Line 1 = 1e-30, Line 2 = 0 -> REJECT
        bl_z = [bl2[0] + " zc"] + [ln + " 0" for ln in bl2[1:]]
        iz = [i for i, ln in enumerate(bl_z) if ln.startswith("20000 ")]
        pz = bl_z[iz[0]].split()
        pz[-1] = "1e-30"
        bl_z[iz[0]] = " ".join(pz)
        fp_z = tp / "zmax_l1.txt"
        fp_z.write_text("\n".join(bl_z) + "\n", encoding="utf-8", newline="\n")
        _, _, ok_z, rsn_z = pack.parse_pull_trace_strict(fp_z, peel_stop_params=params_6c)
        assert ok_z is False

        # overflow 1e309, sNaN, Infinity, underscore 1_000 -> ALL REJECT
        bad_tok_res = {}
        for tok in ("1e309", "sNaN", "Infinity", "1_000"):
            mod_t = list(bl2)
            i20_2 = [i for i, ln in enumerate(mod_t) if ln.startswith("20000 ")][1]
            pt = mod_t[i20_2].split()
            pt[5] = tok
            mod_t[i20_2] = " ".join(pt)
            fp_t = tp / f"bad_{tok}.txt"
            fp_t.write_text("\n".join(mod_t) + "\n", encoding="utf-8", newline="\n")
            _, _, ok_t, rsn_t = pack.parse_pull_trace_strict(fp_t, peel_stop_params=params_6c)
            bad_tok_res[tok] = (ok_t, rsn_t)
            assert ok_t is False
        print(
            f"1d_strict_rejects: step0_kin_1e-30_ok={ok_s0k} zmax_l1_1e-30_ok={ok_z} "
            f"bad_tokens={ {k: v[0] for k, v in bad_tok_res.items()} }"
        )

        # 1e: Post-boundary disp_band_um discontinuity (step 20200 jumped by +0.5 um, step 20000 dup exact)
        mod_jump = list(bl2)
        i_20200 = next(i for i, ln in enumerate(mod_jump) if ln.startswith("20200 "))
        pj = mod_jump[i_20200].split()
        pj[2] = f"{float(pj[2]) + 0.5:.7f}"
        mod_jump[i_20200] = " ".join(pj)
        fp_j = tp / "db_jump.txt"
        fp_j.write_text("\n".join(mod_jump) + "\n", encoding="utf-8", newline="\n")
        _, _, ok_j, rsn_j = pack.parse_pull_trace_strict(fp_j, peel_stop_params=params_6c)
        print(f"1e_post_boundary_disp_band_jump_0p5um: ok={ok_j} rsn={rsn_j}")
        assert ok_j is True


def check_2_q2_deck_and_dedup() -> None:
    print("\n=== CHECK 2: Q2 6C DECK TIMING & S5 DEDUP ===")
    s6b_src = (SCRIPTS_DIR / "carbon_peel_stage6b_fcr_sweep_run.py").read_text(encoding="utf-8")
    has_fix_ftrace = "fix ftrace all print" in s6b_src
    has_unfix_ftrace = "unfix ftrace" in s6b_src
    has_run0_before_loop = bool(re.search(r"fix ftrace all print.*?run 0.*?label pull_loop", s6b_src, re.S))
    has_immediate_after_run = bool(
        re.search(
            r"label pull_loop\s+run \{n_chunk_steps\}\s+variable dg_now equal \$\(v_disp_grip\)\s+variable ft_now equal \$\(v_F_top\)",
            s6b_src,
            re.S,
        )
    )
    has_end_peel_run0 = bool(
        re.search(r"label pull_done\s+\{_bond_snapshot_block\(\"end_peel\"\)\}", s6b_src, re.S)
    ) and bool(re.search(r"def _bond_snapshot_block.*?run 0", s6b_src, re.S))
    s5_src = inspect.getsource(s5.parse_trace_dedup)
    s5_keeps_first = "if st in seen_steps:\n                continue" in s5_src
    print(
        f"6c_deck: fix_ftrace={has_fix_ftrace} unfix_ftrace={has_unfix_ftrace} "
        f"run0_before_loop={has_run0_before_loop} immediate_ft_now_after_run={has_immediate_after_run} "
        f"end_peel_run0_while_ftrace_active={has_end_peel_run0} s5_dedup_keeps_first={s5_keeps_first}"
    )
    assert has_fix_ftrace and not has_unfix_ftrace and has_run0_before_loop
    assert has_immediate_after_run and has_end_peel_run0 and s5_keeps_first


def check_3_cross_version_v7_to_v8_and_analyze_only_bug() -> None:
    print("\n=== CHECK 3: CROSS-VERSION v7->v8 REFINALIZE + P2-01 ANALYZE-ONLY 0/23 ===")
    with tempfile.TemporaryDirectory(prefix="w23b_c3_") as td:
        tp = Path(td)
        orig, nw_dir = _make_v7_source_out_dir(tp)
        src_sum = json.loads((orig / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))
        assert src_sum["pack_version"] == "wad_followup_23run_v7"
        assert src_sum["n_verified_arms"] == 3
        assert len(src_sum["error_arms"]) == 20

        # Control: fresh v8 run-all with W23-02b on same mock data
        ctrl = tp / "out_ctrl_v8"
        calls_c: list[str] = []
        with mock.patch.object(pack, "_run_lammps_with_deadline", side_effect=refin_t._near_equal_mock_runner(calls_c)):
            rc_c, _, _ = _quiet_main(
                [
                    "--mode",
                    "run-all",
                    "--out-dir",
                    str(ctrl),
                    "--nw-cache-dir",
                    str(nw_dir),
                    "--workers",
                    "4",
                    "--skip-lmp-qualify",
                    "--mock-lmp-sha256",
                    base.MOCK_SHA_A,
                    "--confirm-design-go",
                ]
            )
        assert rc_c == 0
        ctrl_sum = json.loads((ctrl / pack.CANONICAL_SUMMARY_NAME).read_text(encoding="utf-8"))

        # Refinalize v7 -> v8 using DEFAULT --source-pack-sha256!
        amend = tp / "registration.md"
        amend.write_text("# W23-02b amendment test\n", encoding="utf-8", newline="\n")
        refin_out = tp / "out_refin_v7_to_v8"
        before_tree = _sha_tree(orig)
        rc_r, _, _ = _quiet_main(
            [
                "--mode",
                "refinalize-preserved",
                "--from-out-dir",
                str(orig),
                "--out-dir",
                str(refin_out),
                "--amendment-doc",
                str(amend),
                "--source-job-id",
                "395821",
            ]
        )
        after_tree = _sha_tree(orig)
        rsum = json.loads((refin_out / pack.REFINALIZE_SUMMARY_NAME).read_text(encoding="utf-8"))
        eval_equal = rsum["evaluation"] == ctrl_sum["evaluation"]
        regen_all_ok = all(
            v["bed_data_sha256_match"] and v["deck_sha256_match"]
            for v in rsum["regeneration_crosscheck_copied_arms"].values()
        )
        null_ok = all(
            all(rec.get(k) is None for k in pack.REFINALIZE_UNRECOVERABLE_FIELDS)
            for rec in rsum["verified_arm_receipts"]
            if rec["case_id"] in rsum["arms_refinalized"]
        )
        print(
            f"v7_to_v8_refinalize: rc={rc_r} status={rsum['status']} verified={rsum['n_verified_arms']}/23 "
            f"source_unchanged={before_tree == after_tree} eval_eq_ctrl={eval_equal} "
            f"regen_copied_all_ok={regen_all_ok} all_6_null_ok={null_ok}"
        )
        assert rc_r == 0 and rsum["status"] == "REFINALIZED_W23_02B" and rsum["n_verified_arms"] == 23
        assert before_tree == after_tree and eval_equal and regen_all_ok and null_ok

        # P2-01 COUNTEREXAMPLE: run v8 --mode analyze-only on the refinalized output directory!
        rc_an, _, _ = _quiet_main(["--mode", "analyze-only", "--out-dir", str(refin_out)])
        an = json.loads((refin_out / pack.OFFLINE_ANALYSIS_NAME).read_text(encoding="utf-8"))
        sample_reasons = sorted({tuple(v["reasons"]) for v in an["unverified_diagnostics"].values()})
        print(
            f"P2-01_analyze_only_on_refinalized: rc={rc_an} verified={an['n_verified_arms']}/23 "
            f"unverified={len(an['unverified_diagnostics'])} distinct_reason_sets={sample_reasons}"
        )
        assert rc_an == 0 and an["n_verified_arms"] == 0 and len(an["unverified_diagnostics"]) == 23
        assert sample_reasons == [("pack_version_mismatch", "spec_sha256_mismatch")]


def check_4_p202_preserved_substitution_no_replay() -> None:
    print("\n=== CHECK 4: P2-02 SUBSTITUTED PRESERVED DIR + FUTURE UTC + 0 DUPS ACCEPTED ===")
    with tempfile.TemporaryDirectory(prefix="w23b_c4_") as td:
        tp = Path(td)
        orig, _ = _make_v7_source_out_dir(tp)
        cid = "S7C_plam25_B_s202_p95"
        pdir_old = next(p for p in (orig / "_preserved_incomplete").iterdir() if p.name.startswith(cid + "_"))
        # Rename to a 2099 future UTC timestamp and replace pull_trace/peel_curve/dumps with a DIFFERENT
        # valid run that has ZERO boundary duplicates and a shifted peak sigma_max (0.91 MPa)!
        pdir_new = pdir_old.parent / f"{cid}_20991231T235959Z_deadbe_exception"
        pdir_old.rename(pdir_new)
        clean_trace, _ = base._make_pull_trace_text(0.91, 0.0004, n_chunks=26, include_exact_chunk_dup=False)
        # Preserve original engine_state_markers.txt and pairs_peak_comp
        markers_bak = (pdir_new / "engine_state_markers.txt").read_text(encoding="utf-8")
        peak_comp_bak = (pdir_new / "contacts_raw" / f"pairs_peak_comp_{cid}.dump").read_text(encoding="utf-8")
        refin_t._write_synthetic_arm(pdir_new, cid, clean_trace, pack.EXPECTED_ATOM_COUNTS_7C)
        (pdir_new / "engine_state_markers.txt").write_text(markers_bak, encoding="utf-8", newline="\n")
        (pdir_new / "contacts_raw" / f"pairs_peak_comp_{cid}.dump").write_text(peak_comp_bak, encoding="utf-8", newline="\n")

        # Also place an extra non-_exception quarantine folder for the same cid to prove it is ignored
        extra_q = pdir_old.parent / f"{cid}_20261206T000001Z_112233_self_verify_fail_other"
        extra_q.mkdir()
        (extra_q / "note.txt").write_text("prior_other_failure\n", encoding="utf-8", newline="\n")

        amend = tp / "registration.md"
        amend.write_text("# W23-02b amendment test\n", encoding="utf-8", newline="\n")
        dst = tp / "out_sub"
        rc, _, _ = _quiet_main(
            [
                "--mode",
                "refinalize-preserved",
                "--from-out-dir",
                str(orig),
                "--out-dir",
                str(dst),
                "--amendment-doc",
                str(amend),
                "--source-job-id",
                "395821",
            ]
        )
        rsum = json.loads((dst / pack.REFINALIZE_SUMMARY_NAME).read_text(encoding="utf-8"))
        rec = json.loads((dst / "arms" / cid / "receipt.json").read_text(encoding="utf-8"))
        print(
            f"P2-02_substituted_arm: rc={rc} status={rsum['status']} verified={rsum['n_verified_arms']}/23 "
            f"source_quarantine_utc={rec['refinalization']['source_quarantine_utc']} "
            f"extra_non_exception_dir_ignored=True "
            f"exact_dups={rec['raw_trace_exact_dup_steps']} tol_dups={rec['raw_trace_tolerant_dup_steps']} "
            f"published_sigma_max={rec['sigma_max_MPa']}"
        )
        assert rc == 0 and rsum["status"] == "REFINALIZED_W23_02B" and rsum["n_verified_arms"] == 23
        assert rec["refinalization"]["source_quarantine_utc"] == "20991231T235959Z"
        assert rec["raw_trace_exact_dup_steps"] == 0 and rec["raw_trace_tolerant_dup_steps"] == 0
        assert abs(rec["sigma_max_MPa"] - 0.91) < 1e-4


def check_5_p203_source_changed_publishes_full_results() -> None:
    print("\n=== CHECK 5: P2-03 REFINALIZE_ABORTED_SOURCE_CHANGED STILL PUBLISHES 23 ARMS + FULL EVAL ===")
    with tempfile.TemporaryDirectory(prefix="w23b_c5_") as td:
        tp = Path(td)
        orig, _ = _make_v7_source_out_dir(tp)
        amend = tp / "registration.md"
        amend.write_text("# W23-02b amendment test\n", encoding="utf-8", newline="\n")
        dst = tp / "out_mut"
        real_build = pack._refinalize_build_peel_arm
        mutated = {"done": False}

        def _mutating_hook(*a: Any, **k: Any) -> dict[str, Any]:
            if not mutated["done"]:
                (orig / "mid_run_intruder.txt").write_text("mutated_during_refinalize\n", encoding="utf-8")
                mutated["done"] = True
            return real_build(*a, **k)

        with mock.patch.object(pack, "_refinalize_build_peel_arm", side_effect=_mutating_hook):
            rc, _, _ = _quiet_main(
                [
                    "--mode",
                    "refinalize-preserved",
                    "--from-out-dir",
                    str(orig),
                    "--out-dir",
                    str(dst),
                    "--amendment-doc",
                    str(amend),
                    "--source-job-id",
                    "395821",
                ]
            )
        rsum = json.loads((dst / pack.REFINALIZE_SUMMARY_NAME).read_text(encoding="utf-8"))
        rrec = json.loads((dst / pack.REFINALIZE_RECEIPT_NAME).read_text(encoding="utf-8"))
        n_arms_on_disk = len(list((dst / "arms").iterdir()))
        env_7c = rsum["evaluation"]["track_7c_bridge"]["three_seed_bracket_envelope_nominal_MPa"]
        print(
            f"P2-03_source_changed: rc={rc} status={rsum['status']} tree_unchanged={rsum['source_run']['tree_unchanged']} "
            f"arms_on_disk={n_arms_on_disk} summary_verified={rsum['n_verified_arms']} "
            f"receipt_spec_count={len(rrec['verified_arm_spec_sha256'])} published_7c_envelope={env_7c}"
        )
        assert rc == 1 and rsum["status"] == "REFINALIZE_ABORTED_SOURCE_CHANGED"
        assert rsum["source_run"]["tree_unchanged"] is False
        assert n_arms_on_disk == 23 and rsum["n_verified_arms"] == 23
        assert len(rrec["verified_arm_spec_sha256"]) == 23 and env_7c is not None


def check_6_q8_sensitivity_blind_spot_and_subulp() -> None:
    print("\n=== CHECK 6: Q8 SENSITIVITY REPORT BLIND SPOT (P2-04) & SUB-ULP n_diff (P3-01) ===")
    specs_by_id = {sp["case_id"]: sp for sp in pack.build_followup_23run_specs()}
    cid = "S7C_plam30_B_s101_p95"
    sp = specs_by_id[cid]
    ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)

    with tempfile.TemporaryDirectory(prefix="w23b_c6_") as td:
        tp = Path(td)
        # 6a: Penultimate chunk 500000 Line 2 F_top = 12.0 nN (> f_stop=5.0 nN, < 0.01*1520.56=15.21 nN);
        # last chunk 520000 stays untruncated on both lines -> mode_l is None, yet eval categorical diff == 0!
        txt = refin_t._make_real_shape_trace(26)
        lines = txt.splitlines()
        i500 = [i for i, ln in enumerate(lines) if ln.startswith("500000 ")]
        assert len(i500) == 2
        p2 = lines[i500[1]].split()
        p2[4] = "12.0"
        lines[i500[1]] = " ".join(p2)
        arm = tp / "arm_6a"
        refin_t._write_synthetic_arm(arm, cid, "\n".join(lines) + "\n", pack.EXPECTED_ATOM_COUNTS_7C)
        sens = pack.compute_w2302b_peel_sensitivity(arm, sp, ptbl, A_app_um2=4.0)
        # Build minimal official vs variant record pair for classify_7c_arm_c01 + _summarize_eval_diff
        base_rec = {
            "case_id": cid,
            "seed": 101,
            "P_fab_target_MPa": 30.0,
            "P_fab_actual_MPa": 30.0,
            "Pbot_after_unload_MPa": 0.0,
            "grip_method": "z_p95_binary_search",
            "n_top_grip": 350,
            "dup_steps": 0,
            "nonfinite_count": 0,
            "lammps_bin_sha256": base.MOCK_SHA_A,
            "exact_dR_step0": {"A_real_over_A_app_exact_dR": 0.03},
            "exact_dR_peak_comp": {"p95_delta_over_R_all": 0.05, "max_delta_over_R_all": 0.09},
        }
        rec_f = pack._sensitivity_variant_record(base_rec, sens["metrics_first"])
        rec_l = pack._sensitivity_variant_record(base_rec, sens["metrics_last"])
        ev_f = pack.evaluate_track_7c({cid: rec_f})
        ev_l = pack.evaluate_track_7c({cid: rec_l})
        diff = pack._summarize_eval_diff(ev_f, ev_l)
        print(
            f"6a_P2-04_sens_blind_spot: cat_same_completion_mode={sens['categorical_same']['peel_completion_mode']} "
            f"last_replay={sens['last_variant_early_stop_replay']} "
            f"eval_n_categorical_diffs={diff['n_categorical_diffs']}"
        )
        assert sens["categorical_same"]["peel_completion_mode"] is False
        assert sens["last_variant_early_stop_replay"]["mode"] is None
        assert diff["n_categorical_diffs"] == 0

        # 6b: Sub-float64-ULP Decimal diff on F_top_nN -> raw_trace_tolerant_dup_steps=1 vs n_diff=0 (P3-01)
        btxt, _ = base._make_pull_trace_text(0.56, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        bl = btxt.splitlines()
        i20 = [i for i, ln in enumerate(bl) if ln.startswith("20000 ")]
        pa, pb = bl[i20[0]].split(), bl[i20[1]].split()
        pa[4] = "1000.0"
        pb[4] = "1000.00000000000000001"  # distinct in Decimal, equal in IEEE-754 float64!
        bl[i20[0]] = " ".join(pa)
        bl[i20[1]] = " ".join(pb)
        arm2 = tp / "arm_6b"
        refin_t._write_synthetic_arm(arm2, cid, "\n".join(bl) + "\n", pack.EXPECTED_ATOM_COUNTS_7C)
        _, st_u, ok_u, _ = pack.parse_pull_trace_strict(arm2 / f"pull_trace_{cid}.txt")
        sens_u = pack.compute_w2302b_peel_sensitivity(arm2, sp, ptbl, A_app_um2=4.0)
        assert ok_u and st_u is not None
        print(
            f"6b_P3-01_sub_ulp_mismatch: float_equal={float(pa[4]) == float(pb[4])} "
            f"dec_equal={Decimal(pa[4]) == Decimal(pb[4])} "
            f"parser_tolerant_dups={st_u['raw_trace_tolerant_dup_steps']} "
            f"sens_n_dups_with_diff={sens_u['n_boundary_dups_with_difference']}"
        )
        assert st_u["raw_trace_tolerant_dup_steps"] == 1
        assert sens_u["n_boundary_dups_with_difference"] == 0


def check_7_q5_null_fields_and_pairs_newline() -> None:
    print("\n=== CHECK 7: Q5 NULL-FIELD AST AUDIT & P3-02 PAIRS CONCAT NEWLINE ===")
    pack_src = (SCRIPTS_DIR / "carbon_peel_followup_23run_pack.py").read_text(encoding="utf-8")
    tree = ast.parse(pack_src)
    target_fns = {
        "verify_arm_bundle",
        "classify_7c_arm_c01",
        "evaluate_track_7c",
        "evaluate_track_6c",
        "evaluate_track_8b1_ext",
        "build_pack_evaluation",
        "render_markdown_report",
    }
    null_keys = set(pack.REFINALIZE_UNRECOVERABLE_FIELDS.keys())
    hits: dict[str, list[str]] = {fn: [] for fn in sorted(target_fns)}
    bed_deck_hits: dict[str, list[str]] = {fn: [] for fn in sorted(target_fns)}
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name in target_fns:
            for sub in ast.walk(node):
                if isinstance(sub, ast.Constant) and isinstance(sub.value, str):
                    if sub.value in null_keys:
                        hits[node.name].append(sub.value)
                    if sub.value in ("bed_data_sha256", "deck_sha256"):
                        bed_deck_hits[node.name].append(sub.value)
    print(f"7a_null_field_refs_in_verify_eval_report={hits}")
    print(f"7a_bed_deck_sha_refs_in_verify_eval_report={bed_deck_hits}")
    assert all(len(v) == 0 for v in hits.values())
    assert all(len(v) == 0 for v in bed_deck_hits.values())

    # 7b: pairs_step0 missing trailing '\n' + pairs_end -> s2.parse_pairs_dump_custom crashes with ValueError ('4.0ITEM:')
    ptbl = s2.build_pair_table_custom(W_cc=0.332, W_agc=0.493, E_cb_gpa=5.0, E_cnf_gpa=20.0)
    with tempfile.TemporaryDirectory(prefix="w23b_c7_") as td:
        tp = Path(td)
        p0 = base._make_pairs_dump_text(0, 28, 0.192).rstrip("\n")  # no trailing newline
        p1 = base._make_pairs_dump_text(520000, 20, 0.193)
        cat_fp = tp / "pairs_concat.dump"
        cat_fp.write_text(p0 + p1, encoding="utf-8", newline="\n")
        bad_err: str | None = None
        try:
            s2.parse_pairs_dump_custom(cat_fp, 4.0, ptbl)
        except ValueError as exc:
            bad_err = f"{type(exc).__name__}:{exc}"
        fix_fp = tp / "pairs_fixed.dump"
        fix_fp.write_text(p0 + "\n" + p1, encoding="utf-8", newline="\n")
        snaps_ok, _ = s2.parse_pairs_dump_custom(fix_fp, 4.0, ptbl)
        print(f"7b_P3-02_pairs_concat_no_nl: without_nl_error={bad_err!r} frames_with_nl={sorted(snaps_ok.keys())}")
        assert bad_err is not None and "ITEM:" in bad_err
        assert sorted(snaps_ok.keys()) == [0, 520000]


def check_8_q6_defaults_and_timing(run_bench: bool = False) -> None:
    print("\n=== CHECK 8: Q6 DEFAULT ARGS PARITY ===")
    specs = pack.build_followup_23run_specs()
    ch = pack.collect_code_hashes()
    all_eq = all(
        pack.compute_arm_spec_sha256(sp, ch) == pack.compute_arm_spec_sha256(sp, ch, pack_version=pack.PACK_VERSION)
        for sp in specs
    )
    print(f"8a_spec_sha_default_eq_explicit={all_eq}")
    assert all_eq

    if run_bench:
        sp = {s["case_id"]: s for s in specs}["S6C_fcr2x_all_mold20_s202"]
        params = pack.get_peel_stop_params(sp, A_app_um2=4.0)
        btxt, _ = base._make_pull_trace_text(0.56, 0.0005, n_chunks=26, include_exact_chunk_dup=True)
        with tempfile.TemporaryDirectory(prefix="w23b_c8_") as td:
            fp = Path(td) / "bench.txt"
            fp.write_text(btxt, encoding="utf-8", newline="\n")
            n_rep = 50
            t0 = time.perf_counter()
            for _ in range(n_rep):
                _, _, ok1, _ = pack.parse_pull_trace_strict(fp, peel_stop_params=params, dup_rule="W23-02")
                assert ok1
            dt_old_ms = 1000.0 * (time.perf_counter() - t0) / n_rep
            t1 = time.perf_counter()
            for _ in range(n_rep):
                _, _, ok2, _ = pack.parse_pull_trace_strict(fp, peel_stop_params=params, dup_rule="W23-02b")
                assert ok2
            dt_new_ms = 1000.0 * (time.perf_counter() - t1) / n_rep
        print(
            f"8b_bench_parser_ms_per_26chunk_trace: W23-02={dt_old_ms:.2f}ms "
            f"W23-02b={dt_new_ms:.2f}ms delta={dt_new_ms - dt_old_ms:+.2f}ms"
        )


def main() -> int:
    run_bench = "--bench" in sys.argv[1:]
    check_0_sha_and_standins()
    check_1_q1_w2302b_counterexamples()
    check_2_q2_deck_and_dedup()
    check_3_cross_version_v7_to_v8_and_analyze_only_bug()
    check_4_p202_preserved_substitution_no_replay()
    check_5_p203_source_changed_publishes_full_results()
    check_6_q8_sensitivity_blind_spot_and_subulp()
    check_7_q5_null_fields_and_pairs_newline()
    check_8_q6_defaults_and_timing(run_bench=run_bench)
    print("\nALL_W23B_ADVERSARIAL_CHECKS_PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
